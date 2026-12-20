class_name Battle
extends RefCounted
## Everything that happens in a level: monsters, shots, blasts, things to take,
## doors, secrets and the way out. One call of tick() is one step of the game.

signal said(text: String, seconds: float)
signal shook(power: float)
signal remembered  # the checkpoint is reached, see `reached`

const AIM := 0.075  # how far beside the crosshair a shot still finds its height
const SKILLS := ["НОВОБРАНЕЦ", "БОЕЦ", "ВЕТЕРАН"]
const HURTS := [0.6, 1.0, 1.15]  # how much of a blow the player feels
const KEY_NAMES := {"red": "КРАСНАЯ", "blue": "СИНЯЯ"}

var level: Level
var view := LevelView.new()
var flow: Flow
var player := Player.new()
var arsenal := Arsenal.new()
var sounds: Sounds
var canisters: Array[Canister] = []
var enemies: Array[Enemy] = []
var pickups: Array[Pickup] = []
var kills := 0
var secrets := 0
var all_secrets := 0
var time := 0.0
var finished := false
var skill := 1
var boss: Boss = null
var reached := {}  # the run as it was at the checkpoint of this level

var _world: Node
var _bolts: Array = []  # [Billboard, direction, speed, damage, age, who fired]
var _effects: Array = []  # [Billboard, age, seconds per frame]
var _waves: Array = []  # [middle, radius, speed, damage, until the next sparks]
var _later: Array = []  # blasts to come: [seconds, where]
var _mark: Array = []  # the checkpoint: [where, angle]


func _init(path: String, world: Node, s: Sounds, how_hard := 1, carry := {}) -> void:
	skill = how_hard
	level = Level.load_file(path)
	flow = Flow.new(level)
	sounds = s
	_world = world
	world.add_child(view)
	view.setup(level)
	player.spawn(level)
	player.toughness = HURTS[skill]
	if not carry.is_empty():
		unpack(carry)
	for m in level.movers:
		all_secrets += 1 if m.secret else 0
	for t: Array in level.things:
		# the last word: "23" only for the second and third skill, "a" an ambush
		var mark: String = t[-1] if t[-1] is String and t.size() > 1 else ""
		if mark.trim_suffix("a") != "" and not str(skill + 1) in mark:
			continue
		var at := Vector3(float(t[1]), 0, float(t[2]))
		at.y = level.floor_h[level.cell(at.x, at.z)]
		if t[0] == "checkpoint":
			_mark = [at, deg_to_rad(float(t[3]))]
		elif t[0] == "canister":
			canisters.append(Canister.new().place(at))
			world.add_child(canisters[-1])
		elif Enemy.knows(t[0]):
			enemies.append(Enemy.make(t[0], at, float(t[3]), self))
			enemies[-1].waits = mark.ends_with("a")
			world.add_child(enemies[-1])
			if enemies[-1] is Boss:
				boss = enemies[-1]
		else:
			_put(t[0], at)
	if carry.get("at") is Vector3:
		_take_up(carry)


func _put(id: String, at: Vector3) -> void:
	pickups.append(Pickup.make(id, at))
	_world.add_child(pickups[-1])


func free_nodes() -> void:
	view.queue_free()
	for list: Array in [canisters, enemies, pickups]:
		for n: Node in list:
			n.queue_free()
		list.clear()
	for list: Array in [_bolts, _effects]:
		for e: Array in list:
			(e[0] as Node).queue_free()
		list.clear()


## What the player takes along to the next level. Cards stay behind.
func pack() -> Dictionary:
	return {"hp": maxf(player.hp, 50.0), "armor": player.armor, "ammo": arsenal.ammo.duplicate(),
			"weapons": arsenal.weapons.map(func(w: Weapon) -> String: return w.id), "current": arsenal.current.id}


func unpack(d: Dictionary) -> void:
	player.hp = clampf(float(d.get("hp", 100.0)), 1.0, 100.0)
	player.armor = clampf(float(d.get("armor", 0.0)), 0.0, 100.0)
	for id: String in d.get("weapons", []):
		arsenal.take_weapon(id)
	for kind: String in arsenal.ammo:
		arsenal.ammo[kind] = clampi(int(d.get("ammo", {}).get(kind, 0)), 0, Arsenal.MOST[kind])
	arsenal.hold(d.get("current", "pistol"))


## At the checkpoint: what the player has, who is dead, what is left to take.
func _remember() -> void:
	reached = pack()
	reached.merge({"at": _mark[0], "angle": _mark[1], "keys": arsenal.keys.duplicate(), "time": time, "secrets": secrets,
			"found": [], "dead": [], "left": pickups.map(func(i: Pickup) -> Array: return [i.id, i.position])})
	reached["hp"] = 100.0  # a new try begins in good health
	reached["armor"] = maxf(player.armor, 50.0)
	for i in level.movers.size():
		if level.movers[i].found:
			reached["found"].append(i)
	for i in enemies.size():
		if not enemies[i].alive():
			reached["dead"].append([i, enemies[i].position])
	said.emit("ПРОГРЕСС ЗАПИСАН", 2.5)
	remembered.emit()


## The level as it was when the checkpoint was reached.
func _take_up(d: Dictionary) -> void:
	reached = d
	player.pos = d["at"]
	player.angle = d["angle"]
	time = d["time"]
	secrets = d["secrets"]
	for k: String in d["keys"]:
		arsenal.keys.append(k)
	for i: int in d["found"]:
		level.movers[i].found = true
	for e: Array in d["dead"]:
		enemies[e[0]].lie_dead(e[1])
	kills = d["dead"].size()
	for i in pickups:
		i.queue_free()
	pickups.clear()
	for i: Array in d["left"]:
		_put(i[0], i[1])


func far(p: Vector3) -> float:
	return p.distance_to(player.pos)


func tick(dt: float, go: Vector2, firing: bool, slow: bool) -> void:
	time += dt
	var solids := []
	var bodies := [[player.pos, Player.RADIUS, Player.TALL]]
	for c in canisters:
		solids.append([c.position, c.radius, c.height])
	for e in enemies:
		if e.alive():
			solids.append([e.position, e.radius, e.height])
			if e.state != Enemy.SLEEP:
				bodies.append([e.position, e.radius, e.height])
	for n: Array in level.move(dt, bodies):
		sounds.play("mover_" + n[1], far(_middle(n[0])))
	player.tick(dt, go, slow, solids)
	flow.update(player.pos, dt)
	arsenal.tick(dt)
	if firing and player.alive:
		if arsenal.can_fire():
			_shoot(arsenal.current)
		elif arsenal.dry():
			sounds.play("denied")
			arsenal.select_best()
	for e in enemies:
		e.tick(dt)
	_tick_bolts(dt)
	_tick_waves(dt)
	for c: Canister in canisters.duplicate():
		if c.tick(dt, view):
			_blow_up(c)
	_tick_pickups(dt)
	_tick_effects(dt)
	if reached.is_empty() and not _mark.is_empty() and player.alive and player.on_floor \
			and absf(player.pos.y - _mark[0].y) < 0.3 and far(_mark[0]) < 3.0:
		_remember()
	if player.alive and level.def_at(player.pos).has("exit") and player.on_floor:
		finished = true


func _middle(m: Level.Mover) -> Vector3:
	var c := level.regions[m.region].cells[0]
	return Vector3(c % level.w + 0.5, player.pos.y, c / level.w + 0.5)


# ---------- doors and things to take ----------

func use() -> void:
	if not player.alive:
		return
	var m := level.facing(player.pos, player.angle)
	var lever := {} if m else level.switch_ahead(player.pos, player.angle)
	if not lever.is_empty() and not lever["id"] in level.pressed:
		level.press(lever["id"])
		view.rebuild()
		sounds.play("switch")
		said.emit(lever["say"], 2.5)
		_spring(lever["id"])
		return
	if m and m.key != "" and not m.key in arsenal.keys:
		sounds.play("locked")
		said.emit("НУЖНА %s КАРТА" % KEY_NAMES[m.key], 2.0)
	elif not m or m.trap != "" or not level.launch(m):
		sounds.play("denied")
	elif m.secret and not m.found:
		m.found = true
		secrets += 1
		sounds.play("secret")
		said.emit("СЕКРЕТ НАЙДЕН!", 2.5)


func _tick_pickups(dt: float) -> void:
	for p: Pickup in pickups.duplicate():
		p.tick(dt, view)
		var d := p.position - player.pos
		if player.alive and Vector2(d.x, d.z).length() < 0.85 and absf(d.y) < 1.2 and p.give(player, arsenal):
			sounds.play("key" if p.data.has("key") or p.data.has("weapon") else "pickup")
			said.emit(p.data["say"], 1.8)
			_spring(p.id)
			pickups.erase(p)
			p.queue_free()


## Taking a thing, pressing a switch or hurting the warden can move walls and bridges.
func _spring(id: String, alarm := true) -> void:
	for m in level.movers:
		if m.trap != id or m.state != Level.Mover.REST:
			continue
		level.launch(m)
		sounds.play("alarm" if alarm else "mover_start")
		shook.emit(0.35)
		var here := level.region_at(player.pos)
		if here and alarm:
			here.fx = "strobe"
		for e in enemies:
			if e.state == Enemy.SLEEP and e.position.distance_to(_middle(m)) < 7.0:
				e.wake()


## Somebody awake and after the player: the music follows this.
func in_danger() -> bool:
	return player.alive and ((boss and boss.awake()) or enemies.any(func(e: Enemy) -> bool: return e.awake() and far(e.position) < 26.0))


# ---------- the player's shots ----------

func _shoot(w: Weapon) -> void:
	arsenal.spend()
	sounds.play(w.id)
	view.muzzle_flash(w.light)
	player.vel -= player.forward() * w.kick
	for e in enemies:
		if e.state == Enemy.SLEEP and not e.waits and flow.steps_from(e.position) < w.noise:
			e.wake()
	var from := player.eye() - Vector3(0, 0.12, 0)
	var f := player.forward()
	var aim := Vector3(f.x, _find_height(from, f), f.y).normalized()
	for i in w.pellets:
		var dir := aim.rotated(Vector3.UP, randf_range(-1, 1) * w.spread)
		dir.y += randf_range(-1, 1) * w.spread * 0.6
		_trace(w, from, dir.normalized())


func _targets() -> Array[Target]:
	var all: Array[Target] = []
	all.assign(canisters)
	for e in enemies:
		if e.alive():
			all.append(e)
	return all


func _trace(w: Weapon, from: Vector3, dir: Vector3) -> void:
	var wall := level.ray(from, dir, w.reach)
	var end: float = wall.get("t", w.reach)
	var met := []
	for t in _targets():
		var at := t.ray_hit(from, dir)
		if at > 0.0 and at < end:
			met.append([at, t])
	met.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if not w.pierce and met.size() > 1:
		met.resize(1)
	for m: Array in met:
		var t: Target = m[1]
		t.hit(w.roll_damage())
		var at := from + dir * (float(m[0]) - 0.05)
		if t is Enemy:
			_effect("blood", 4, at, 0.9, 0.06, 0.0)
		else:
			_effect("puff", 4, at, 0.8, 0.055)
	if w.pierce:
		for i in mini(16, int(end / 1.1)):
			_effect("spark", 4, from + dir * (1.4 + i * 1.1), 0.5, 0.045 + i * 0.002)
	if not wall.is_empty() and (met.is_empty() or w.pierce):
		_effect("spark" if w.pierce else "puff", 4, wall["pos"] + wall["normal"] * 0.06, 0.8, 0.055)
		if randf() < 0.35 / w.pellets:
			sounds.play("ricochet", end)


## There is no looking up or down: a shot finds the height of what is ahead.
func _find_height(from: Vector3, f: Vector2) -> float:
	var best := INF
	var slope := 0.0
	for t in _targets():
		var d := Vector2(t.position.x - from.x, t.position.z - from.z)
		var ahead := d.dot(f)
		if ahead < 0.3 or ahead > best or absf(d.cross(f)) > t.radius + ahead * AIM:
			continue
		for part: float in [0.6, 0.9]:  # the middle, or the top above a ledge
			var mark := t.position + Vector3(0, t.height * part, 0)
			var up := (mark.y - from.y) / ahead
			if (absf(up) < 0.85 or ahead < 1.6) and level.sees(from, mark):
				best = ahead
				slope = up
				break
	return slope


# ---------- monsters ----------

func voice(e: Enemy, what: String) -> void:
	sounds.play("%s_%s" % [e.def["voice"], what], far(e.position) * 0.7)


func enemy_died(e: Enemy) -> void:
	kills += 1
	if e.def["drop"] != "" and randf() < 0.6:
		_put(e.def["drop"], e.position)


func enemy_fires(e: Enemy) -> void:
	var to := e.foe.chest() if e.foe else player.pos + Vector3(0, 1.0, 0)
	var from := e.position + Vector3(0, e.height * 0.7, 0)
	var dir := (to - from).normalized()
	bolt(e, from + dir * 0.5, dir, float(e.def["bolt"]), float(e.def["damage"]), "bolt", 0.75)
	view.flash(from, 4.0, Color(0.3, 0.9, 1.0), 0.18)
	sounds.play("bolt", far(from) * 0.7)


func bolt(e: Enemy, from: Vector3, dir: Vector3, speed: float, damage: float, picture: String, zoom: float) -> void:
	var b := Billboard.new().setup("res://assets/sprites/%s.png" % picture, 2, zoom, true).glowing(1.0)
	b.position = from
	_world.add_child(b)
	_bolts.append([b, dir, speed, damage, 0.0, e])


func _tick_bolts(dt: float) -> void:
	for b: Array in _bolts.duplicate():
		var s: Billboard = b[0]
		var dir: Vector3 = b[1]
		var step: float = b[2] * dt
		b[4] += dt
		var wall := level.ray(s.position, dir, step)
		var gone: bool = not wall.is_empty() or b[4] > 6.0
		s.position += dir * float(wall.get("t", step))
		s.show_frame(int(float(b[4]) * 14.0) % 2)
		s.lit(Color.WHITE)
		var d := s.position - player.pos
		if not gone and player.alive and Vector2(d.x, d.z).length() < Player.RADIUS + 0.18 and d.y > -0.1 and d.y < Player.TALL + 0.1:
			player.damage(float(b[3]) * randf_range(0.8, 1.2))
			gone = true
		for t in _targets():
			var e := s.position - t.position
			if gone or t == b[5] or Vector2(e.x, e.z).length() > t.radius + 0.12 or e.y < 0.0 or e.y > t.height:
				continue
			gone = true
			if t is Canister:
				t.hit(float(b[3]))
			elif (t as Enemy).id != (b[5] as Enemy).id:  # its own kind does not mind
				(t as Enemy).provoke(b[5])
				t.hit(float(b[3]) * 1.5)
		if gone:
			_effect("spark", 4, s.position - dir * 0.1, 0.9, 0.05)
			_bolts.erase(b)
			s.queue_free()


# ---------- the warden ----------

## A ring of fire that runs along the floor. Walls, pillars and anything half a
## metre higher keep it off.
func shockwave(at: Vector3, damage: float, speed: float) -> void:
	_waves.append([at, 1.0, speed, damage, 0.0])
	sounds.play("slam", far(at) * 0.3)
	shook.emit(1.0 - far(at) / 30.0)
	view.flash(at + Vector3.UP * 0.4, 7.0, Color(1.1, 0.55, 0.2), 0.35)


func _tick_waves(dt: float) -> void:
	for w: Array in _waves.duplicate():
		var mid: Vector3 = w[0]
		var was: float = w[1]
		w[1] = was + float(w[2]) * dt
		w[4] -= dt
		var low := mid + Vector3(0, 0.3, 0)
		if w[4] <= 0.0:
			w[4] = 0.085
			var n := 6 + int(was * 1.7)
			for i in n:
				var at := low + Vector3.RIGHT.rotated(Vector3.UP, (i + randf() * 0.6) * TAU / n) * float(w[1])
				if level.sees(low, at):
					_effect("explosion", 6, at, 0.42, 0.04)
		var d := Vector2(player.pos.x - mid.x, player.pos.z - mid.z).length()
		if w[3] > 0.0 and player.alive and d > was - 0.35 and d < float(w[1]) + 0.35 and absf(player.pos.y - mid.y) < 0.5 \
				and level.sees(low, player.pos + Vector3(0, 0.3, 0)):
			player.damage(w[3])
			player.vel += Vector2(player.pos.x - mid.x, player.pos.z - mid.z).normalized() * 9.0
			w[3] = 0.0
		if w[1] > 15.0:
			_waves.erase(w)


func boss_stage(n: int) -> void:
	_spring("boss_%d" % n)


## It burns out, and everything it called falls with it.
func boss_died(b: Boss) -> void:
	for i in 9:
		_later.append([i * 0.22, b.position + Vector3(randf_range(-1.2, 1.2), randf_range(0.5, 3.0), randf_range(-1.2, 1.2))])
	_waves.clear()
	said.emit("СТРАЖ ПОВЕРЖЕН", 4.0)
	for e in enemies:
		if e != b and e.awake():
			e.hit(9999.0)
	_spring("boss_dead", false)


# ---------- blasts and other pictures ----------

func _blow_up(c: Canister) -> void:
	canisters.erase(c)
	var mid := c.position + Vector3(0, 0.6, 0)
	c.queue_free()
	var near := mid.distance_to(player.pos + Vector3(0, 0.9, 0))
	sounds.play("boom", near * 0.6)
	_effect("explosion", 6, mid, 1.5, 0.075)
	view.flash(mid, 9.0, Color(1.9, 1.05, 0.45), 0.5)
	shook.emit(1.0 - near / 14.0)
	for t in _targets():
		var at := t.position + Vector3(0, minf(0.9, t.height * 0.6), 0)
		var d := at.distance_to(mid)
		if d < Canister.BLAST and level.sees(mid, at):
			var k := 1.0 - d / Canister.BLAST
			if t is Enemy:
				(t as Enemy).throw(Vector2(at.x - mid.x, at.z - mid.z).normalized() * 14.0 * k)
				k = minf(1.0, k * 1.5)
			t.hit(Canister.POWER * k, 0.06 + d * 0.06)
	if near < Canister.BLAST and level.sees(mid, player.pos + Vector3(0, 0.9, 0)):
		var k := 1.0 - near / Canister.BLAST
		player.damage(Canister.POWER * 0.85 * k)
		player.vel += Vector2(player.pos.x - mid.x, player.pos.z - mid.z).normalized() * 16.0 * k


func _effect(id: String, frames: int, at: Vector3, zoom: float, each: float, glow := 1.0) -> void:
	var b := Billboard.new().setup("res://assets/sprites/%s.png" % id, frames, zoom, true).glowing(glow)
	b.position = at
	b.lit(view.light_at(at), view.muzzle())
	_world.add_child(b)
	_effects.append([b, 0.0, each])


func _tick_effects(dt: float) -> void:
	for l: Array in _later.duplicate():
		l[0] -= dt
		if l[0] <= 0.0:
			_later.erase(l)
			_effect("explosion", 6, l[1], 1.3, 0.075)
			view.flash(l[1], 9.0, Color(1.9, 1.05, 0.45), 0.4)
			sounds.play("boom", far(l[1]) * 0.6)
			shook.emit(0.5)
	for e: Array in _effects:
		var b: Billboard = e[0]
		e[1] += dt
		var i := int(float(e[1]) / float(e[2]))
		if i >= b.frames:
			b.queue_free()
		else:
			b.show_frame(i)
			b.lit(view.light_at(b.position), view.muzzle())
	_effects = _effects.filter(func(e: Array) -> bool: return not (e[0] as Node).is_queued_for_deletion())
