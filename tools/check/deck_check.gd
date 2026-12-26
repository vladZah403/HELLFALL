extends SceneTree
## A small map with a second floor: a bridge over a pit, a gallery with stairs, a slab with a room under it.
##   godot --headless --path . -s res://tools/check/deck_check.gd

const DT := 1.0 / 60.0
var _bad := 0
var l: Level


func check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FAIL ") + what)
	_bad += 0 if ok else 1


static func map() -> Dictionary:
	var rows: Array[String] = []
	var upper: Array[String] = []
	for z in 16:
		var a := ""
		var b := ""
		for x in 30:
			var wall := x == 0 or z == 0 or x == 29 or z == 15
			var pit := x >= 12 and x <= 17 and not wall
			var stairs := x >= 4 and x <= 11 and z >= 12 and not wall  # up along x to the slab at 12
			a += "#" if wall else "S" if stairs else "p" if pit else "."
			b += "B" if not wall and pit and z >= 6 and z <= 8 else "G" if not wall and x >= 12 and z >= 12 else " "
		rows.append(a)
		upper.append(b)
	return {"title": "deck", "start": [3.5, 7.5, 0], "rows": rows, "upper": upper, "things": [],
		"legend": {"#": {"solid": true}, ".": {"floor": 0, "ceil": 9}, "p": {"floor": -4, "ceil": 9, "hurt": 10}, "S": {"ceil": 9, "stairs": {"dir": "x+", "from": 0, "to": 4}},
			"B": {"floor": 0}, "G": {"floor": 4}}}


func _walk(p: Player, seconds: float) -> void:
	for i in int(seconds / DT):
		p.tick(DT, Vector2(0, 1), false, [])


func _at(x: float, y: float, z: float, degrees: float) -> Player:
	var p := Player.new()
	p.spawn(l)
	p.pos = Vector3(x, y, z)
	p.angle = deg_to_rad(degrees)
	return p


func _initialize() -> void:
	l = Level.new()
	l._parse(map())
	var p := _at(9.0, 0, 7.5, 0)
	_walk(p, 2.0)
	check(p.pos.x > 18.0 and absf(p.pos.y) < 0.01 and p.hp == 100.0, "one walks over the bridge: %s, %d" % [p.pos, p.hp])
	p = _at(14.5, -4, 2.0, 90)
	_walk(p, 1.4)
	check(p.pos.z > 9.0 and absf(p.pos.y + 4.0) < 0.01 and p.hp < 100.0, "and under it, where it hurts: %s, %d" % [p.pos, p.hp])
	p = _at(3.0, 0, 13.5, 0)
	_walk(p, 3.5)
	check(p.pos.x > 20.0 and absf(p.pos.y - 4.0) < 0.01, "the stairs lead onto the gallery: %s" % p.pos)
	p.angle = -PI / 2
	_walk(p, 1.2)
	check(p.pos.z < 11.0 and absf(p.pos.y) < 0.01, "from its edge one falls to the floor: %s" % p.pos)
	p = _at(22.0, 0, 9.0, 90)
	_walk(p, 1.5)
	check(p.pos.z > 14.0 and absf(p.pos.y) < 0.01, "and walks in under the gallery: %s" % p.pos)
	p.jump()
	var high := 0.0
	p.pos.y = 2.4
	p.on_floor = false
	p.fall = -9.0
	for i in 60:
		p.tick(DT, Vector2.ZERO, false, [])
		high = maxf(high, p.pos.y)
	check(high < 2.01 + 0.41 and absf(p.pos.y) < 0.01, "the head meets the slab: %.2f" % high)
	p = _at(22.0, 8.0, 13.5, 0)
	p.on_floor = false
	p.fall = 30.0
	for i in 60:
		p.tick(DT, Vector2.ZERO, false, [])
	check(absf(p.pos.y - 4.0) < 0.01, "a fast fall ends on the slab: %.2f" % p.pos.y)

	var hit := l.ray(Vector3(22, 6, 13.5), Vector3.DOWN, 20)
	check(hit.what == "floor" and absf(hit.pos.y - 4.0) < 0.001 and hit.cell >= l.deck, "a shot down stops on the slab")
	hit = l.ray(Vector3(22, 1, 13.5), Vector3.UP, 20)
	check(hit.what == "ceil" and absf(hit.pos.y - 3.7) < 0.001, "a shot up at its underside")
	hit = l.ray(Vector3(22, 3.85, 5), Vector3(0, 0, 1), 20)
	check(hit.what == "wall" and absf(hit.pos.z - 12.0) < 0.001 and hit.cell >= l.deck, "one at its edge")
	hit = l.ray(Vector3(22, 5, 5), Vector3(0, 0, 1), 20)
	check(hit.what == "wall" and absf(hit.pos.z - 15.0) < 0.001, "one over it flies on to the wall")
	hit = l.ray(Vector3(22, 2, 5), Vector3(0, 0, 1), 20)
	check(hit.what == "wall" and absf(hit.pos.z - 15.0) < 0.001, "and one under it")
	check(not l.sees(Vector3(22, 5.5, 14), Vector3(22, 1.5, 14)), "nobody sees through it")
	check(l.sees(Vector3(22, 5.5, 12.2), Vector3(22, 1.5, 4)), "but down past its edge")
	check(l.is_open(Vector3(22, 5, 13)) and l.is_open(Vector3(22, 2, 13)) and not l.is_open(Vector3(22, 3.85, 13)), "air is over and under it, none in it")
	check(l.def_at(Vector3(14.5, 0, 7.5)).get("hurt", 0) == 0 and l.def_at(Vector3(14.5, -4, 7.5)).get("hurt", 0) == 10, "the bridge does not hurt, the pit does")

	for flow: Flow in [Flow.new(l), NearFlow.new(l)]:
		var called := "near" if flow is NearFlow else "flow"
		var on := Vector3(24, 4, 13.5)
		flow.update(on, 1.0)
		check(_follow(flow, Vector3(24, 0, 13.5), on), called + ": from under the gallery up the stairs to who is on it")
		check(_follow(flow, Vector3(3, 0, 3), on), called + ": from the far corner too")
		on = Vector3(25, 0, 13.5)
		flow.update(on, 1.0)
		if not flow is NearFlow:
			check(_follow(flow, Vector3(25, 4, 13.5), on), called + ": down from it to who is under it")
		on = Vector3(24, 0, 7.5)
		flow.update(on, 1.0)
		check(_follow(flow, Vector3(4, 0, 2.5), on), called + ": over the bridge, not through the pit")
	print("deck_check: " + ("OK" if _bad == 0 else "%d FAILED" % _bad))
	quit(1 if _bad else 0)


## Walks along the way as a monster does; false if it takes too long or steps into what hurts.
func _follow(flow: Flow, from: Vector3, to: Vector3) -> bool:
	var p := from
	for i in 1500:
		if p.distance_to(to) < 1.6:
			return true
		var way := flow.way(p)
		if way.is_empty():
			print("no way at ", p)
			return false
		p = l.slide(p, way["dir"] * 5.0 * DT, 0.4, 1.8, Flow.STEP)
		var g := l.ground(p, 0.24, 1.8, Flow.STEP)
		p.y = maxf(g, p.y - 8.0 * DT) if p.y > g else g
		if l.def_at(p).has("hurt") and p.y < -3.9:
			print("in the pit at ", p)
			return false
	print("still at ", p)
	return false
