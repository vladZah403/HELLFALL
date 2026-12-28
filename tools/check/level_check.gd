extends SceneTree
## Looks through the maps of all levels, then walks, rides and shoots through the
## dock without a window:
## godot --headless --path . -s res://tools/check/level_check.gd [-- --part=1..3]

const DT := 1.0 / 60.0
const GROUND := "res://tools/check/ground.json"  # the old, small dock: here it walks, rides and shoots

var bad := 0
var dashes := false


func _init() -> void:
	var part := 0  # they do not depend on each other and can run side by side
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			part = int(a.trim_prefix("--part="))
	if part in [0, 1]:
		for id: String in ["dock", "lab", "lab_old", "plateau", "forge", "cathedral", "mine", "hell", "arena", "arena_ice", "arena_flesh"]:
			_map(id)
		_jump()
		_stairs()
		_pit()
		_lift()
		_door()
		_far_lift()
		_rays()
		_walls_hold()
	if part in [0, 2]:
		_order()
		_order_lab()
		_order_plateau()
		_order_arena()
		_order_forge()
		_order_cathedral()
		_order_hell()
	if part in [0, 3]:
		dashes = true  # the same order holds for whoever jumps out of a dash
		_known.clear()
		_order()
		_order_lab()
		_order_plateau()
		_order_forge()
		_order_cathedral()
		_order_hell()
		dashes = false
	print("level_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	quit(1 if bad else 0)


func check(ok: bool, what: String) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	if not ok:
		bad += 1


func fresh(x: float, z: float, degrees: float) -> Player:
	var p := Player.new()
	p.spawn(Level.load_file(GROUND))
	p.pos = Vector3(x, p.level.floor_h[p.level.cell(x, z)], z)
	p.angle = deg_to_rad(degrees)
	return p


func run(p: Player, seconds: float, go := Vector2(0, 1)) -> void:
	for i in int(seconds / DT):
		p.level.move(DT, [[p.pos, Player.RADIUS, Player.TALL]])
		p.tick(DT, go, false, [])


func _map(id: String) -> void:
	var l := Level.load_file("res://data/levels/%s.json" % id)
	check(l.region_at(l.start) != null, "%s: the start is inside a room" % id)
	var secret := l.movers.filter(func(m: Level.Mover) -> bool: return m.secret).size()
	check(secret == (0 if id.begins_with("arena") else 5), "%s: secrets: %d" % [id, secret])
	for m in l.movers:
		check(m.trap == "" or m.trap == "boss_1" or m.trap == "boss_2" or m.trap == "boss_dead" or m.trap == "floor" or _has(l, m.trap), "%s: something opens the trap %s" % [id, m.trap])
	for t: Array in l.things:
		var at := Vector3(t[1], 0, t[2])
		var r := l.region_at(at)
		check(r != null and (r.mover == null or r.mover.trap == "floor"), "%s at %s, %s stands in a room" % t.slice(0, 3))
		if Enemy.knows(t[0]):
			var y := l.floor_h[l.cell(at.x, at.z)]
			var free := l.slide(Vector3(at.x, y, at.z), Vector2.ZERO, 0.55, 0.5, 0.56)
			check(Vector2(free.x - at.x, free.z - at.z).length() < 0.3, "%s at %s, %s is not in a wall" % t.slice(0, 3))


func _has(l: Level, id: String) -> bool:
	return l.things.any(func(t: Array) -> bool: return t[0] == id) or l.legend.any(func(d: Dictionary) -> bool: return d.has("switch") and d["switch"]["id"] == id)


## Which cells one can get to with these cards; lifts count at both ends.
## `sprung`: the traps that are open, null for all.
func _reach(l: Level, keys: Array, secrets: bool, c0 := -1, sprung: Variant = null, known := {}) -> Dictionary:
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
			if mb and mb.door and mb.trap != "" and sprung != null and not mb.trap in sprung:
				continue
			var rides: bool = ma and not ma.door and (ma.trap == "" or sprung == null or ma.trap in sprung)
			var lands: bool = mb and not mb.door and (mb.trap == "" or sprung == null or mb.trap in sprung)
			var from := maxf(ma.home, ma.far) if rides else l.floor_h[a]
			var to := minf(mb.home, mb.far) if lands and mb.trap == "" else (mb.far if lands else l.floor_h[n])
			if to <= from + Player.STEP:
				seen[n] = true
				if known.has(n):
					return seen
				todo.append(n)
		for n in _leaps(l, a):
			if seen.has(n):
				continue
			var m := l.regions[l.region[n]].mover
			if m and (m.trap != "" and sprung != null and not m.trap in sprung):
				continue
			seen[n] = true
			if known.has(n):
				return seen
			todo.append(n)
	return seen


## Cells one can jump to from the edge of cell a, at full speed.
var _known := {}  # level -> cell -> where one can jump from it


func _leaps(l: Level, a: int) -> Array:
	if not _known.has(l):
		_known[l] = {}
	if not _known[l].has(a):
		_known[l][a] = _look_for_leaps(l, a)
	return _known[l][a]


func _look_for_leaps(l: Level, a: int) -> Array:
	var out := []
	var y0 := l.floor_h[a]
	var x := a % l.w
	var z := a / l.w
	var power: float = l.legend[l.kind[a]].get("throw", 0.0)
	var edge := power > 0.0
	var push := maxf(Player.JUMP, power)
	for n: int in [a - 1, a + 1, a - l.w, a + l.w]:
		edge = edge or (l.region[n] >= 0 and absf(l.floor_h[n] - y0) > Player.STEP)
	if not edge:
		return out
	var most := 10 if dashes else 7
	for dz in range(-most, most + 1):
		for dx in range(-most, most + 1):
			var n := (z + dz) * l.w + x + dx
			if x + dx < 0 or z + dz < 0 or x + dx >= l.w or z + dz >= l.h or l.region[n] < 0:
				continue
			var far := maxf(0.0, Vector2(dx, dz).length() - 1.0 - Player.RADIUS * 1.9)  # from edge to edge
			var up := l.floor_h[n] - y0
			var under := push * push - 2.0 * Player.GRAVITY * (up - 0.1)
			if up <= Player.STEP - 8.0 or under < 0.0 or far > Player.LEAP * (push + sqrt(under)) / Player.GRAVITY + ((Player.DASH - Player.LEAP) * Player.DASHES if dashes else 0.0):
				continue
			var free := true
			var steps := int(Vector2(dx, dz).length() * 3.0)
			for i in range(1, steps + 1):
				var c := l.cell(x + 0.5 + dx * float(i) / steps, z + 0.5 + dz * float(i) / steps)
				var top := y0 + 0.1 + push * push / 2.0 / Player.GRAVITY
				if l.region[c] < 0 or l.floor_h[c] > top or l.ceil_h[c] < maxf(l.floor_h[c], minf(y0, l.floor_h[n])) + Player.TALL:
					free = false
					break
				if dx != 0 and dz != 0:  # he is not a point: nobody slips through where two corners meet
					var side := Vector2(-dz, dx).normalized() * 0.2
					for q: Vector2 in [side, -side]:
						var e := l.cell(x + 0.5 + dx * float(i) / steps + q.x, z + 0.5 + dz * float(i) / steps + q.y)
						free = free and l.region[e] >= 0 and l.floor_h[e] <= top
					if not free:
						break
			if free:
				out.append(n)
	return out


func _jump() -> void:
	var p := fresh(20.5, 27.0, 0)
	var high := 0.0
	p.jump()
	for i in 60:
		p.tick(DT, Vector2.ZERO, false, [])
		high = maxf(high, p.pos.y)
	check(high > 0.7 and high < 0.85 and p.on_floor and absf(p.pos.y) < 0.01, "a jump goes up and comes down again: %.2f" % high)
	p.fall = 0.0
	var ups := [0]
	p.jumped.connect(func() -> void: ups[0] += 1)
	p.jump()
	for i in 20:
		p.tick(DT, Vector2.ZERO, false, [])
		if i == 8:
			p.jump()
	check(ups[0] == 1, "there is no second jump in the air")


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
	var foot := Vector3(38.5, -0.5, 77.4)
	var bait := Vector3(38.5, -0.6, 87.4)
	check(not l.sees(foot, bait), "the last hall is not seen from the steps")
	_nobody_stuck(l, exit)
	_everything(l)
	var all := _reach(l, ["red", "blue"], true)
	_nobody_stuck(l, at["gun_shotgun"])
	for t: Array in l.things:
		check(Enemy.knows(t[0]) or t[0] == "canister" or Thing.knows(t[0]) or all.has(l.cell(t[1], t[2])), "%s at %s, %s can be taken" % t.slice(0, 3))


## From every place one can get to there is a way on to `goal`.
func _nobody_stuck(l: Level, goal: int) -> void:
	var all := _reach(l, ["red", "blue"], true)
	var stuck := 0
	var good := {goal: true}  # from here there is a way on: whoever gets to one of these gets on too
	for c: int in all:
		if good.has(c):
			continue
		var there := _reach(l, ["red", "blue"], true, c, null, good)
		if there.keys().any(func(n: int) -> bool: return good.has(n)):
			good[c] = true
		else:
			stuck += 1
			if stuck <= 3:
				print("    stuck at %d, %d" % [c % l.w, c / l.w])
	check(stuck == 0, "nobody gets stuck anywhere: %d" % stuck)


func _spots(l: Level) -> Dictionary:
	var at := {}
	for t: Array in l.things:
		if not Enemy.knows(t[0]) and not t[0] in at:
			at[t[0]] = l.cell(t[1], t[2])
	for c in l.region.size():
		if l.region[c] >= 0 and l.legend[l.kind[c]].has("exit"):
			at["exit"] = c
	return at


func _everything(l: Level) -> void:
	var all := _reach(l, ["red", "blue"], true)
	for t: Array in l.things:
		check(Enemy.knows(t[0]) or t[0] == "canister" or Thing.knows(t[0]) or all.has(l.cell(t[1], t[2])), "%s at %s, %s can be taken" % t.slice(0, 3))


## Blue card, the switch on the balcony, the bridge, red card, the second switch, the lift.
func _order_lab() -> void:  # the old ones; those of the game: tiers_check.gd
	var l := Level.load_file("res://data/levels/lab_old.json")
	var at := _spots(l)
	var first := l.cell(46.5, 12.5)
	var second := l.cell(87.5, 13.5)
	var r := _reach(l, [], false, -1, [])
	check(r.has(at["key_blue"]) and not r.has(at["key_red"]) and not r.has(first), "lab: at first only the blue card")
	r = _reach(l, ["blue"], false, -1, ["key_blue"])
	check(r.has(first) and not r.has(at["key_red"]), "lab: it leads to the switch, the island is still cut off")
	r = _reach(l, ["blue"], false, -1, ["key_blue", "bridge"])
	check(r.has(at["key_red"]) and not r.has(second), "lab: the bridge leads to the red card")
	r = _reach(l, ["blue", "red"], false, -1, ["key_blue", "bridge"])
	check(r.has(second) and not r.has(at["exit"]), "lab: the red door leads to the second switch")
	r = _reach(l, ["blue", "red"], false, -1, ["key_blue", "bridge", "lift"])
	check(r.has(at["exit"]), "lab: which opens the lift")
	check(l.sees(Vector3(27.0, 1.5, 43.5), Vector3(47.5, 1.5, 45.5)), "lab: the red card is seen on coming in")
	_nobody_stuck(l, at["exit"])
	_everything(l)


## The red card, the armoury, the warden, the way out.
## Where a step to the side of the wall proves nothing: the thin tip where two slanting pieces meet, the rim of a pool.
func _at_joint(l: Level, hit: Dictionary) -> bool:
	var pos: Vector3 = hit["pos"]
	var c := l.cell(pos.x + hit["normal"].x * 0.01, pos.z + hit["normal"].z * 0.01)
	if c >= 0 and l.rim[c] >= 0 and pos.y <= l.floor_h[c] + 0.01:
		return true
	var cut: int = l.cut[hit["cell"]]
	if cut < 0:
		return false
	var at := Vector2(pos.x, pos.z)
	return minf(at.distance_to(l.slants[cut].a), at.distance_to(l.slants[cut].b)) < 0.1


## Walls that run aslant: nobody gets into them, no shot goes through, no gap is left between two pieces.
func _slants() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for id: String in ["dock", "lab_old", "plateau", "forge", "cathedral", "mine", "hell"]:
		var l := Level.load_file("res://data/levels/%s.json" % id)
		if l.slants.is_empty():
			continue
		var through := 0
		var inside := 0
		var shots := 0
		for n in 6000:
			var s := l.slants[dice.randi() % l.slants.size()]
			var mid := (s.a + s.b) / 2 + s.out * dice.randf_range(0.36, 1.6)
			var c := l.cell(mid.x, mid.y)
			if c < 0 or l.region[c] < 0:
				continue
			var from := Vector3(mid.x, l.floor_h[c] + 0.9, mid.y)
			if not l.is_open(from):
				continue
			var hit := l.ray(from, Vector3(-s.out.x + dice.randf_range(-0.9, 0.9), dice.randf_range(-0.2, 0.2), -s.out.y + dice.randf_range(-0.9, 0.9)).normalized(), 90.0)
			shots += 1
			if hit.is_empty() or (not _at_joint(l, hit) and (not l.is_open(hit["pos"] + hit["normal"] * 0.01) or l.is_open(hit["pos"] - hit["normal"] * 0.01))):
				through += 1
			var p := l.slide(Vector3(from.x, l.floor_h[c], from.z), Vector2.ZERO, 0.35, 1.7, 0.56)
			if not l.is_open(p + Vector3(0, 0.1, 0)):
				continue
			for k in 12:  # straight at the wall, along it as chance has it
				p = l.slide(p, (-s.out + Vector2(dice.randf_range(-1.2, 1.2), dice.randf_range(-1.2, 1.2))) * 0.12, 0.35, 1.7, 0.56)
				inside += 1 if l.in_slant(p.x, p.z) else 0
		check(shots > 3000 and through <= shots / 1000, "%s: of %d shots at slanting walls %d went wrong" % [id, shots, through])
		check(inside == 0, "%s: nobody walks into them: %d" % [id, inside])


func _order_forge() -> void:
	_slants()
	var l := Level.load_file("res://data/levels/forge.json")
	var at := _spots(l)
	var hall := l.cell(62.5, 78.0)
	var r := _reach(l, [], false, -1, [])
	check(r.has(at["key_red"]) and not r.has(hall), "forge: the red card comes first")
	check(not _reach(l, ["red"], false, -1, ["key_red"]).has(hall), "forge: the winch lets the cage go")
	r = _reach(l, ["red"], false, -1, ["key_red", "crane"])
	check(r.has(hall) and not r.has(at["exit"]), "forge: then the warden's hall")
	r = _reach(l, ["red"], false, -1, ["key_red", "crane", "boss_dead"])
	check(r.has(at["exit"]), "forge: the way out opens when it is dead")
	check(not l.sees(Vector3(62.9, -1.0, 68.5), Vector3(62.5, -4.5, 91.6)), "forge: the warden is not seen from the armoury")
	_nobody_stuck(l, at["exit"])
	_everything(l)


## Both cards in any order, then the bishop, then the way out.
func _order_cathedral() -> void:
	var l := Level.load_file("res://data/levels/cathedral.json")
	var at := _spots(l)
	var hall := l.cell(84.0, 39.5)
	var r := _reach(l, [], false, -1, [])
	check(not r.has(at["key_blue"]), "cathedral: the lever of the choir opens the way to the blue card")
	r = _reach(l, [], false, -1, ["choir"])
	check(r.has(at["key_red"]) and r.has(at["key_blue"]) and not r.has(hall), "cathedral: both cards lie before the doors")
	check(not _reach(l, ["blue"], false, -1, ["choir"]).has(hall) and not _reach(l, ["red"], false, -1, ["choir"]).has(hall), "cathedral: one card is not enough")
	r = _reach(l, ["red", "blue"], false, -1, ["key_red", "key_blue", "choir"])
	check(r.has(hall) and not r.has(at["exit"]), "cathedral: then the bishop's hall")
	r = _reach(l, ["red", "blue"], false, -1, ["key_red", "key_blue", "choir", "boss_dead"])
	check(r.has(at["exit"]), "cathedral: the way out opens when it is dead")
	_nobody_stuck(l, at["exit"])
	_everything(l)


## The same in Hell. When the floor has sunk into the fire one still gets everywhere on foot.
func _order_hell() -> void:
	var l := Level.load_file("res://data/levels/hell.json")
	var at := _spots(l)
	var hall := l.cell(64.0, 33.0)
	var r := _reach(l, [], false, -1, [])
	check(not r.has(at["key_blue"]), "hell: the lever opens the pit")
	r = _reach(l, [], false, -1, ["pit"])
	check(r.has(at["key_red"]) and r.has(at["key_blue"]) and not r.has(hall), "hell: both cards lie before the gates")
	check(not _reach(l, ["blue"], false, -1, ["pit"]).has(hall) and not _reach(l, ["red"], false, -1, ["pit"]).has(hall), "hell: one card is not enough")
	r = _reach(l, ["red", "blue"], false, -1, ["key_red", "pit", "key_blue"])
	check(r.has(hall) and not r.has(at["exit"]), "hell: then the throne")
	r = _reach(l, ["red", "blue"], false, -1, ["key_red", "pit", "key_blue", "boss_dead"])
	check(r.has(at["exit"]), "hell: the way out opens when it is dead")
	_nobody_stuck(l, at["exit"])
	_everything(l)


## The blue card, the switch in the bunker, the gate, the second switch, the shaft.
func _order_plateau() -> void:
	var l := Level.load_file("res://data/levels/plateau.json")
	var at := _spots(l)
	var first := l.cell(48.5, 92.5)
	var second := l.cell(112.5, 32.5)
	var r := _reach(l, [], false, -1, [])
	check(r.has(at["key_blue"]) and r.has(at["gun_rifle"]) and not r.has(first), "plateau: the card can be reached, the bunker not without it")
	r = _reach(l, ["blue"], false, -1, ["key_blue"])
	check(r.has(first) and not r.has(l.cell(74.5, 63.5)), "plateau: the card leads to the switch, the gate is shut")
	r = _reach(l, ["blue"], false, -1, ["key_blue", "gate"])
	check(r.has(second) and not r.has(at["exit"]), "plateau: the gate leads to the second switch, the shaft is shut")
	r = _reach(l, ["blue"], false, -1, ["key_blue", "gate", "shaft"])
	check(r.has(at["exit"]), "plateau: then to the way out")
	_nobody_stuck(l, at["exit"])
	_everything(l)


func _order_arena() -> void:
	for id: String in ["arena", "arena_ice", "arena_flesh"]:
		var l := Level.load_file("res://data/levels/%s.json" % id)
		var all := _reach(l, [], false)
		for t: Array in l.things:
			check(all.has(l.cell(t[1], t[2])), id + ": one can get to %s at %s, %s" % t.slice(0, 3))
		_ways_out(l, all)


## From everything that burns one can walk out again.
func _ways_out(l: Level, all: Dictionary) -> void:
	var stuck := 0
	for c: int in all:
		if l.legend[l.kind[c]].has("hurt"):
			var out := _reach(l, [], false, c)
			stuck += 0 if out.keys().any(func(n: int) -> bool: return not l.legend[l.kind[n]].has("hurt") and l.floor_h[n] >= 0.0) else 1
	check(stuck == 0, "%s: no trap without a way out: %d cells" % [l.title, stuck])


func _there(l: Level, cells: Dictionary, id: String) -> bool:
	return l.things.any(func(t: Array) -> bool: return t[0] == id and cells.has(l.cell(t[1], t[2])))


func _stairs() -> void:
	var p := fresh(36.5, 23.0, -90)
	run(p, 2.5)
	check(absf(p.pos.y - 3.2) < 0.01 and p.pos.z < 14, "stairs lead up to the gallery: y %.2f z %.1f" % [p.pos.y, p.pos.z])
	p.angle = deg_to_rad(90)
	run(p, 2.5)
	check(absf(p.pos.y) < 0.01, "and back down: y %.2f" % p.pos.y)
	p = fresh(25.0, 12.0, 90)
	run(p, 2.0)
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
	var l := Level.load_file(GROUND)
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
