extends SceneTree
## Walks, rides and shoots through the dock without a window:
## godot --headless --path . -s res://tools/check/level_check.gd

const DT := 1.0 / 60.0

var bad := 0


func _init() -> void:
	_map()
	_order()
	_stairs()
	_pit()
	_lift()
	_door()
	_far_lift()
	_rays()
	_walls_hold()
	print("level_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	quit(1 if bad else 0)


func check(ok: bool, what: String) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	if not ok:
		bad += 1


func fresh(x: float, z: float, degrees: float) -> Player:
	var p := Player.new()
	p.spawn(Level.load_file("res://data/levels/dock.json"))
	p.pos = Vector3(x, p.level.floor_h[p.level.cell(x, z)], z)
	p.angle = deg_to_rad(degrees)
	return p


func run(p: Player, seconds: float, go := Vector2(0, 1)) -> void:
	for i in int(seconds / DT):
		p.level.move(DT, [[p.pos, Player.RADIUS, Player.TALL]])
		p.tick(DT, go, false, [])


func _map() -> void:
	var l := Level.load_file("res://data/levels/dock.json")
	check(l.region_at(l.start) != null, "the start is inside a room")
	check(l.movers.size() == 14, "4 doors, 4 secret ones, 4 traps and 2 lifts: %d" % l.movers.size())
	for t: Array in l.things:
		var at := Vector3(t[1], 0, t[2])
		var r := l.region_at(at)
		check(r != null and r.mover == null, "%s at %s, %s stands in a room" % t.slice(0, 3))
		if Enemy.knows(t[0]):
			var y := l.floor_h[l.cell(at.x, at.z)]
			var free := l.slide(Vector3(at.x, y, at.z), Vector2.ZERO, 0.55, 0.5, 0.56)
			check(Vector2(free.x - at.x, free.z - at.z).length() < 0.3, "%s at %s, %s is not in a wall" % t.slice(0, 3))


## Which cells one can get to with these cards; lifts count at both ends.
func _reach(l: Level, keys: Array, secrets: bool, c0 := -1) -> Dictionary:
	if c0 < 0:
		c0 = l.cell(l.start.x, l.start.z)
	var seen := {c0: true}
	var todo := [c0]
	while not todo.is_empty():
		var a: int = todo.pop_back()
		for n: int in [a - 1, a + 1, a - l.w, a + l.w]:
			if n < 0 or n >= l.region.size() or l.region[n] < 0 or seen.has(n):
				continue
			var ma := l.regions[l.region[a]].mover
			var mb := l.regions[l.region[n]].mover
			if mb and mb.door and ((mb.key != "" and not mb.key in keys) or (mb.secret and not secrets)):
				continue
			var from := maxf(ma.home, ma.far) if ma and not ma.door else l.floor_h[a]
			var to := minf(mb.home, mb.far) if mb and not mb.door else l.floor_h[n]
			if to <= from + Player.STEP:
				seen[n] = true
				todo.append(n)
	return seen


## The level can be finished, and only in the right order.
func _order() -> void:
	var l := Level.load_file("res://data/levels/dock.json")
	var at := {}
	for t: Array in l.things:
		if not Enemy.knows(t[0]) and not t[0] in at:
			at[t[0]] = l.cell(t[1], t[2])
	var exit := -1
	for c in l.region.size():
		if l.region[c] >= 0 and l.legend[l.kind[c]].has("exit"):
			exit = c
	var none := _reach(l, [], false)
	var red := _reach(l, ["red"], false)
	var both := _reach(l, ["red", "blue"], false)
	for id: String in ["key_red", "gun_shotgun", "gun_rifle"]:
		check(none.has(at[id]), "%s can be reached without cards" % id)
	check(not none.has(at["key_blue"]) and red.has(at["key_blue"]) and red.has(at["gun_lance"]), "the blue card and the lance are behind the red door")
	check(not red.has(exit) and both.has(exit), "the way out is behind the blue door")
	var foot := Vector3(25.0, -0.5, 37.4)
	var bait := Vector3(25.5, -0.6, 43.4)
	check(not l.sees(foot, bait), "the last hall is not seen from the steps")
	var all := _reach(l, ["red", "blue"], true)
	var stuck := 0
	for c: int in all:
		if l.legend[l.kind[c]].has("hurt") or l.regions[l.region[c]].cells[0] == c:
			stuck += 0 if _reach(l, ["red", "blue"], true, c).has(at["gun_shotgun"]) else 1
	check(stuck == 0, "nobody gets stuck anywhere: %d" % stuck)
	for t: Array in l.things:
		check(Enemy.knows(t[0]) or t[0] == "canister" or all.has(l.cell(t[1], t[2])), "%s at %s, %s can be taken" % t.slice(0, 3))


func _stairs() -> void:
	var p := fresh(36.5, 23.0, -90)
	run(p, 2.5)
	check(absf(p.pos.y - 3.2) < 0.01 and p.pos.z < 14, "stairs lead up to the gallery: y %.2f z %.1f" % [p.pos.y, p.pos.z])
	p.angle = deg_to_rad(90)
	run(p, 2.5)
	check(absf(p.pos.y) < 0.01, "and back down: y %.2f" % p.pos.y)
	p = fresh(25.0, 12.0, 90)
	run(p, 1.6)
	check(p.pos.y < 0.01 and p.on_floor, "one can jump off the gallery: y %.2f" % p.pos.y)
	p = fresh(25.0, 16.5, -90)
	run(p, 1.5)
	check(p.pos.z > 14.3, "but not climb it from below: z %.2f" % p.pos.z)


func _pit() -> void:
	var p := fresh(26.5, 18.0, 90)
	run(p, 0.8)
	check(p.pos.y < -2.1, "the pit is deep: y %.2f" % p.pos.y)
	run(p, 1.2, Vector2.ZERO)
	check(p.hp < 100.0 and p.hp > 60.0, "the acid burns: hp %.0f" % p.hp)
	p = fresh(24.0, 25.5, 0)
	p.angle = deg_to_rad(8)
	run(p, 2.2)
	check(absf(p.pos.y) < 0.01 and p.pos.x > 31.0, "steps lead out of the pit: x %.1f y %.2f" % [p.pos.x, p.pos.y])
	p = fresh(20.5, 23.0, 0)
	run(p, 2.0)
	check(p.hp == 100.0 and p.pos.x > 32.0, "the bridge is safe: x %.1f hp %.0f" % [p.pos.x, p.hp])


func _lift() -> void:
	var p := fresh(19.0, 17.0, -90)
	run(p, 0.35)
	check(p.level.def_at(p.pos).has("lift"), "standing on the lift")
	run(p, 2.6, Vector2.ZERO)
	check(absf(p.pos.y - 3.2) < 0.01, "the lift carries up: y %.2f" % p.pos.y)
	run(p, 0.8)
	check(absf(p.pos.y - 3.2) < 0.01 and p.pos.z < 14.0, "and lets off at the gallery: z %.1f" % p.pos.z)
	run(p, 6.0, Vector2.ZERO)
	check(p.level.movers.all(func(m: Level.Mover) -> bool: return m.state == Level.Mover.REST), "then it goes home")
	p = fresh(19.0, 15.0, -90)
	run(p, 9.0, Vector2.ZERO)
	var m := p.level.region_at(p.pos).mover
	check(m.state == Level.Mover.REST and absf(p.pos.y) < 0.01, "with a passenger who stays it makes one trip: y %.2f" % p.pos.y)


func _door() -> void:
	var p := fresh(8.5, 26.0, 0)
	run(p, 1.0)
	check(p.pos.x < 10.0, "a closed door stops: x %.2f" % p.pos.x)
	check(p.level.use(p.pos, p.angle) != null, "it opens when used")
	run(p, 0.7, Vector2.ZERO)
	run(p, 0.6)
	check(p.pos.x > 11.0, "and lets through: x %.2f" % p.pos.x)
	p.pos.x = 10.5
	p.vel = Vector2.ZERO
	run(p, 6.0, Vector2.ZERO)
	var m := p.level.region_at(p.pos).mover
	check(m.pos > 2.5, "it does not close on the player: %.2f" % m.pos)
	p.pos.x = 13.0
	run(p, 4.0, Vector2.ZERO)
	check(m.pos < 0.01, "and closes behind them: %.2f" % m.pos)


func _far_lift() -> void:
	var p := fresh(13.0, 17.0, -90)
	run(p, 0.5)
	check(p.pos.z > 16.0, "a raised lift is a wall: z %.2f" % p.pos.z)
	check(p.level.use(p.pos, p.angle) != null, "it can be called from below")
	run(p, 1.7, Vector2.ZERO)
	run(p, 0.3)
	run(p, 5.5, Vector2.ZERO)
	check(absf(p.pos.y - 3.2) < 0.01, "and brings up to the alarm room: y %.2f" % p.pos.y)


func _rays() -> void:
	var l := Level.load_file("res://data/levels/dock.json")
	var eye := Vector3(20.5, 1.5, 22.5)
	var r := l.ray(eye, Vector3(1, 0, 0), 60)
	check(r["what"] == "wall" and absf(r["pos"].x - 38.0) < 0.01, "a level shot reaches the far wall: %.2f" % r["pos"].x)
	r = l.ray(Vector3(25.0, 1.5, 18.0), Vector3(0, -1, 1).normalized(), 60)
	check(r["what"] == "floor" and absf(r["pos"].y + 2.2) < 0.01, "a shot down lands in the pit: %.2f" % r["pos"].y)
	r = l.ray(Vector3(25.0, 1.5, 18.0), Vector3(0, 0, -1), 60)
	check(absf(r["pos"].z - 14.0) < 0.01, "the gallery's edge stops a shot: %.2f" % r["pos"].z)
	check(l.sees(Vector3(25, 1.5, 30), Vector3(25, 4.5, 13.5)), "the gallery can be seen from the hall")
	check(not l.sees(Vector3(5, 1.5, 26), Vector3(20, 1.5, 26)), "a closed door hides the hall")


## A walk at random angles never leaves the level or ends up in a wall.
func _walls_hold() -> void:
	seed(5)
	var p := fresh(24.0, 17.0, 0)
	var lost := 0
	for i in 400:
		p.angle = randf() * TAU
		if i % 7 == 0:
			p.level.use(p.pos, p.angle)
		p.hp = 100.0
		run(p, 0.4, Vector2(randf_range(-1, 1), 1))
		var c := p.level.cell(p.pos.x, p.pos.z)
		if c < 0 or p.level.region[c] < 0 or p.pos.y < p.level.floor_h[c] - 0.01:
			lost += 1
	check(lost == 0, "160 s of wandering stay inside: %d lost" % lost)
