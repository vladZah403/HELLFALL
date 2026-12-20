extends SceneTree
## A bot plays the whole level by the same rules as the player: finds the cards,
## opens the doors, fights, heals and leaves. Shows that the level can be
## finished and where it hurts most.
## godot --headless --path . -s res://tools/check/play_check.gd -- --skill=1 [--seed=1]

const DT := 1.0 / 40.0
const LIMIT := 600.0  # seconds of the game
const LIVES := 8

## The bot's plan: what to walk to, in this order.
const PLAN := ["gun_shotgun", "key_red", "gun_rifle", "gun_lance", "key_blue", "armor_big", "exit"]


class BotFlow extends Flow:
	var keys: Array[String] = []

	func passes(a: int, b: int) -> bool:
		if super(a, b):
			return true
		for c: int in [a, b]:
			if level.region[c] < 0:
				return false
			var m := level.regions[level.region[c]].mover
			if m and m.door and m.key != "" and not m.key in keys:
				return false
			if m and (m.secret or m.trap != ""):
				return false
		return level.floor_h[b] <= level.floor_h[a] + STEP


var g: Variant
var b: Battle
var p: Player
var flow: BotFlow
var deaths: Array[String] = []
var taken := 0.0
var rooms := {}  # where the health went
var _last_hp := 100.0
var _side := 1.0
var _side_for := 0.0
var _stuck := 0.0
var _was := Vector3.ZERO
var _dodge := 0.0
var _foe: Enemy = null
var _detour := 0.0
var _seen_for := 0.0  # it takes a moment to notice a monster


func _arg(key: String, or_else: int) -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return int(a.get_slice("=", 1))
	return or_else


func _initialize() -> void:
	var skill := _arg("skill", 1)
	seed(_arg("seed", 1))
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.playing = false
	g.menu.values["skill"] = float(skill)
	g.begin()
	b = g.battle
	p = b.player
	flow = BotFlow.new(b.level)
	var step := 0
	while step < PLAN.size() and b.time < LIMIT and deaths.size() < LIVES and not b.finished:
		var goal := _goal(PLAN[step])
		if goal == Vector3.INF:
			step += 1
			continue
		_play(goal)
	var ok := b.finished
	print("play_check %s: %s in %d:%02d, killed %d of %d, deaths %d %s, health lost %d, by place %s" % [Battle.SKILLS[skill],
			"OK" if ok else "FAILED at " + PLAN[mini(step, PLAN.size() - 1)], int(b.time) / 60, int(b.time) % 60,
			b.kills, b.enemies.size(), deaths.size(), deaths, taken, rooms])
	if not ok:
		print("  stands at %s, hp %.0f, way %s, in hand %s %s" % [p.pos, p.hp, flow.way(p.pos), b.arsenal.current.id, b.arsenal.ammo])
		for e in b.enemies:
			if e.alive():
				print("  left: %s at %s, hp %.0f, state %d, seen %s, steps %d" % [e.id, e.position, e.hp, e.state,
						b.level.sees(p.eye(), e.chest()), b.flow.steps_from(e.position)])
	g.free()
	quit(0 if ok else 1)


## Where to go for this point of the plan; INF when it is done.
func _goal(what: String) -> Vector3:
	if what == "exit":
		return Vector3(25.5, -1.5, 48.6)
	for i in b.pickups:
		if i.id == what:
			return i.position
	return Vector3.INF


func _medkit() -> Vector3:
	var best := Vector3.INF
	var near := 24.0
	for i in b.pickups:
		if i.data.has("hp") and flow.steps_from(i.position) < Flow.FAR and i.position.distance_to(p.pos) < near:
			near = i.position.distance_to(p.pos)
			best = i.position
	return best


func _play(goal: Vector3) -> void:
	flow.keys = b.arsenal.keys
	if p.hp < 45.0:
		var m := _medkit()
		goal = m if m != Vector3.INF else goal
	elif not _foe:
		for i in b.pickups:  # what lies near the way
			if i.data.has("ammo") and i.position.distance_to(p.pos) < 7.0 and flow.steps_from(i.position) < Flow.FAR \
					and int(b.arsenal.ammo[i.data["ammo"]]) < int(Arsenal.MOST[i.data["ammo"]]) and _detour < 6.0:
				goal = i.position
				_detour += DT
				break
	_detour = maxf(0.0, _detour - DT * 0.3)
	flow.update(goal, DT)
	var foe := _visible_foe()
	_seen_for = _seen_for + DT if foe and foe == _foe else 0.0
	_foe = foe
	var go := Vector2.ZERO
	var fire := false
	var look := p.angle
	_side_for -= DT
	if _side_for <= 0.0:
		_side_for = randf_range(0.5, 1.3)
		_side = -_side
	var way := flow.way(p.pos)
	var dir: Vector2 = way.get("dir", Vector2(goal.x - p.pos.x, goal.z - p.pos.z).normalized())
	if foe:
		var to := Vector2(foe.position.x - p.pos.x, foe.position.z - p.pos.z)
		look = to.angle() + (sin(b.time * 2.3) + sin(b.time * 5.1)) * 0.06  # an unsteady hand
		var ahead := to.normalized()
		var far := to.length()
		go = Vector2(-ahead.y, ahead.x) * _side + ahead * (-1.0 if far < 4.5 else (0.5 if far > 12.0 else 0.0))
		if _falls(go):
			go = dir * 0.5
		fire = _seen_for > 0.35 and absf(angle_difference(p.angle, to.angle())) < 0.14
		_choose(far)
	else:
		look = dir.angle()
		go = dir
		if way.has("next"):
			var m := b.level.regions[b.level.region[way["next"]]].mover
			if m and m.door and m.pos < m.far - 0.3:
				if m.state != Level.Mover.GOING and absf(angle_difference(p.angle, look)) < 0.2:
					b.use()
				go = Vector2.ZERO
	_stuck += DT
	if _stuck > 1.0:
		if not foe and p.pos.distance_to(_was) < 0.3:
			_dodge = 0.5
		_stuck = 0.0
		_was = p.pos
	if _dodge > 0.0:  # something is in the way: shoot it and step aside
		_dodge -= DT
		go = Vector2(-dir.y, dir.x) * _side - dir * 0.3
		fire = fire or _dodge > 0.4
	var turn := clampf(angle_difference(p.angle, look), -4.0 * DT, 4.0 * DT)
	var f := p.forward()
	go = go.limit_length(1.0)
	g.tick(DT, Vector2(go.dot(Vector2(-f.y, f.x)), go.dot(f)), turn, fire)
	if p.hp < _last_hp:
		taken += _last_hp - p.hp
		var at := _place()
		rooms[at] = int(rooms.get(at, 0)) + int(_last_hp - p.hp)
	_last_hp = p.hp
	if not p.alive:  # counts and goes on, to see the rest
		deaths.append(_place())
		p.alive = true
		p.hp = 100.0
		_last_hp = 100.0
		g._over_for = 0.0


func _place() -> String:
	var x := p.pos.x
	var z := p.pos.z
	if z > 32.5 and x < 42:
		return "last hall"
	if x > 42:
		return "store"
	if x < 17 and z < 16:
		return "red card"
	return "gallery" if p.pos.y > 2.5 else ("hall" if x > 17.5 else "start")


func _falls(go: Vector2) -> bool:
	var at := p.pos + Vector3(go.x, 0, go.y).normalized() * 0.9
	var r := b.level.region_at(at)
	return r == null or b.level.floor_h[b.level.cell(at.x, at.z)] < p.pos.y - 0.7


func _visible_foe() -> Enemy:
	var best: Enemy = null
	var near := 24.0
	for e in b.enemies:
		var far := e.position.distance_to(p.pos)
		if e.alive() and far < near and b.level.sees(p.eye(), e.chest()):
			near = far
			best = e
	return best


func _choose(far: float) -> void:
	var a := b.arsenal
	for id: String in (["shotgun", "lance", "rifle", "pistol"] if far < 8.0 else ["rifle", "lance", "shotgun", "pistol"]):
		for w in a.weapons:
			if w.id == id and (w.ammo == "" or a.left(w) >= w.cost):
				a.select(id)
				return
