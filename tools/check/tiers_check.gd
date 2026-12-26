extends SceneTree
## The drafts on two storeys: can they be finished, only in the right order, and does nobody get stuck.
## godot --headless --path . -s res://tools/check/tiers_check.gd [-- --map]

var bad := 0
var l: Level
var dash := false


func _init() -> void:
	l = Level.load_file("res://data/levels/lab_tiers.json")
	for d: bool in [false, true]:
		dash = d
		_lab("with dashes: " if d else "")
	print("tiers_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	quit(1 if bad else 0)


func check(ok: bool, what: String) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	bad += 0 if ok else 1


func _spot(id: String) -> int:
	for i in l.things.size():
		if l.things[i][0] == id:
			return l.cell_at(l.place_of(i) + Vector3(0, 0.1, 0))
	return -1


func _lab(how: String) -> void:
	var first := l.cell(66.5, 53.5)
	var second := l.cell(90.5, 26.5)
	var canals := l.cell(45.5, 47.5)
	var generator := l.cell(95.5, 95.5)
	var way_out := -1
	for r in l.regions:
		if l.legend[r.kind].has("exit"):
			way_out = r.cells[0]
	var r := _reach([], [])
	check(["plan", "journal", "pass"].all(func(id: String) -> bool: return r.has(_spot(id))), how + "at first the plan, the journal and the pass")
	check(not r.has(_spot("handle")) and not r.has(_spot("key_red")) and not r.has(first), how + "but neither the handle, the switch nor the red card")
	check(r.has(canals) and r.has(generator), how + "the canals and the way to the generator are open")
	r = _reach(["pass"], ["handle"])
	check(r.has(_spot("handle")) and r.has(first) and not r.has(_spot("key_red")), how + "the pass leads to the handle and the switch, the island is cut off")
	r = _reach(["pass"], ["handle", "bridge"])
	check(r.has(_spot("key_red")) and not r.has(second), how + "the bridge leads to the red card, not into the last hall")
	r = _reach(["pass", "red"], ["handle", "bridge"])
	check(r.has(second) and not r.has(way_out), how + "the red door leads to the second switch")
	var all := ["handle", "bridge", "lift", "gallery"]
	r = _reach(["pass", "red"], all)
	check(r.has(way_out), how + "which opens the cage")
	var lost := 0
	for i in l.things.size():
		if not r.has(l.cell_at(l.place_of(i) + Vector3(0, 0.1, 0))):
			lost += 1
			print("    nobody gets to ", l.things[i])
	check(lost == 0, how + "everything can be reached")
	var stuck := {}  # from where there is no way back, with what one has by then
	for stage: Array in [[[], [], _spot("pass")], [["pass"], [], _spot("handle")], [["pass"], ["handle"], first], [["pass"], ["handle", "bridge"], generator], [["pass"], ["handle", "bridge"], _spot("key_red")], [["pass", "red"], ["handle", "bridge"], second], [["pass", "red"], ["handle", "bridge", "lift"], way_out]]:
		var here := _reach(stage[0], stage[1])
		var back := _back(stage[2], here)
		for c: int in here:
			if not back.has(c):
				stuck[c] = true
	for c: int in stuck.keys().slice(0, 5):
		print("    stuck at ", l.mid(c), " height ", l.floor_h[c])
	check(stuck.is_empty(), how + "nobody gets stuck: %d" % stuck.size())


var _on := {}  # cell -> where it leads, for the stage looked at


func _reach(keys: Array, sprung: Array) -> Dictionary:
	_on = {}
	var c0 := l.cell_at(l.start)
	var seen := {c0: true}
	var todo := [c0]
	while not todo.is_empty():
		var a: int = todo.pop_back()
		_on[a] = _next(a, keys, sprung)
		for n: int in _on[a]:
			if not seen.has(n):
				seen[n] = true
				todo.append(n)
	return seen


func _back(goal: int, here: Dictionary) -> Dictionary:
	var into := {}
	for a: int in here:
		for n: int in _on[a]:
			if not into.has(n):
				into[n] = []
			into[n].append(a)
	var seen := {goal: true}
	var todo := [goal]
	while not todo.is_empty():
		for a: int in into.get(todo.pop_back(), []):
			if not seen.has(a):
				seen[a] = true
				todo.append(a)
	return seen


## The storey of a place on the map for whoever comes at this height.
func _storey(c: int, feet: float) -> int:
	return c + l.deck if l.region[c + l.deck] >= 0 and l.floor_h[c + l.deck] <= feet else c


func _opens(c: int, keys: Array, sprung: Array) -> bool:
	var m := l.regions[l.region[c]].mover
	return not m or not m.door or ((m.key == "" or m.key in keys) and (m.trap == "" or m.trap in sprung))


func _next(a: int, keys: Array, sprung: Array) -> Array:
	var out := []
	var x := a % l.w
	var z := l.row(a)
	var heights := [l.floor_h[a]]
	var m := l.regions[l.region[a]].mover
	if m and not m.door:
		heights = [m.home, m.far] if m.trap == "" else [m.far if m.trap in sprung else m.home]
	for y0: float in heights:
		var edge := false
		for d: Vector2i in [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]:
			var n := _storey((z + d.y) * l.w + x + d.x, y0 + Player.STEP)
			if l.region[n] < 0:
				continue
			var mn := l.regions[l.region[n]].mover
			var fl := l.floor_h[n]
			if mn and not mn.door:
				fl = minf(mn.home, mn.far) if mn.trap == "" else (mn.far if mn.trap in sprung else mn.home)
			edge = edge or absf(fl - y0) > Player.STEP
			if fl > y0 + Player.STEP or not _opens(n, keys, sprung) or (not (mn and mn.door) and l.ceil_h[n] - maxf(fl, y0) < Player.TALL):
				continue
			out.append(n)
		var power: float = l.legend[l.kind[a]].get("throw", 0.0)
		if edge or power > 0.0:
			out.append_array(_leaps(a, y0, maxf(Player.JUMP, power), keys, sprung))
	return out


func _leaps(a: int, y0: float, push: float, keys: Array, sprung: Array) -> Array:
	var out := []
	var x := a % l.w
	var z := l.row(a)
	var top := y0 + push * push / 2.0 / Player.GRAVITY
	var most := 13 if push > 10.0 or dash else 9
	for dz in range(-most, most + 1):
		for dx in range(-most, most + 1):
			if x + dx < 0 or z + dz < 0 or x + dx >= l.w or z + dz >= l.h or (absi(dx) + absi(dz) < 2):
				continue
			var n := _storey((z + dz) * l.w + x + dx, top + 0.1)
			if l.region[n] < 0 or not _opens(n, keys, sprung):
				continue
			var fl := l.floor_h[n]
			var mn := l.regions[l.region[n]].mover
			if mn and mn.trap in sprung and not mn.door:
				fl = mn.far
			var under := push * push - 2.0 * Player.GRAVITY * (fl - y0 - 0.1)
			var far := maxf(0.0, Vector2(dx, dz).length() - 1.0 - Player.RADIUS * 1.9)
			if under < 0.0 or far > Player.LEAP * (push + sqrt(under)) / Player.GRAVITY + ((Player.DASH - Player.LEAP) * Player.DASHES if dash else 0.0):
				continue
			var free := true
			var steps := int(Vector2(dx, dz).length() * 3.0)
			for i in range(1, steps + 1):
				var c := _storey(l.cell(x + 0.5 + dx * float(i) / steps, z + 0.5 + dz * float(i) / steps), top + 0.1)
				if l.region[c] < 0 or l.floor_h[c] > top + 0.1 or l.ceil_h[c] < maxf(l.floor_h[c], minf(y0, fl)) + Player.TALL:
					free = false
					break
			if free:
				out.append(n)
	return out
