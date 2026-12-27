extends SceneTree
## Does everything in the levels stand where it can? godot --headless --path . -s res://tools/check/places.gd [-- --level=5]
## Tells of what stands in a pillar or a wall, hangs from nothing, sits against nothing, stands before a door, and of walls
## behind which one looks out of the level.

const FAR_WALL := 0.75

var l: Level
var id := ""
var found := 0


func _initialize() -> void:
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.playing = false
	var draft := ""  # --draft=lab_tiers: only this one, which is not in the game yet
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--draft="):
			draft = a.trim_prefix("--draft=")
	for no in 1 if draft != "" else g.LEVELS.size():
		if draft == "" and OS.get_cmdline_user_args().size() > 0 and OS.get_cmdline_user_args()[0] != "--level=%d" % (no + 1):
			continue
		g.level_no = no
		g.ground = "res://data/levels/%s.json" % draft if draft != "" else ""
		g.carry = {}
		g.begin()
		id = draft if draft != "" else g.LEVELS[no]
		l = g.battle.level
		for t in g.battle.canisters:
			if t is Thing:
				_thing(t, g.battle)
		_sitters()
		_leaks()
	print("places: %s" % ("OK" if found == 0 else "%d FOUND" % found))
	quit(mini(found, 1))


func _say(what: String) -> void:
	found += 1
	print("  %s: %s" % [id, what])


func _thing(t: Thing, b: Battle) -> void:
	var at := Vector2(t.position.x, t.position.z)
	var name_at := "%s at %.1f, %.1f" % [t.id, at.x, at.y]
	var nailed := t.id == "doctor_nailed"
	for p: Array in b.view.dressing.posts:
		var into := Vector2(p[0].x, p[0].z).distance_to(at) - (0.95 if nailed else t.radius * 0.75) - float(p[1])
		if into < (-0.02 if nailed else -0.28) and (nailed or t.radius > 0.0) and not t.def.has("hangs"):
			_say("%s stands in a pillar, %.2f m deep" % [name_at, -into])
			break
	if t.def.has("hangs") or t.def.has("body") or t.radius <= 0.0:
		return
	for i in 12:
		var q := at + Vector2.from_angle(TAU * i / 12) * t.radius * 0.7
		if not l.is_open(Vector3(q.x, t.position.y + 0.3, q.y)):
			_say("%s stands in a wall" % name_at)
			break
	for m in l.movers:
		if not m.door or m.secret:
			continue
		for c in l.regions[m.region].cells:
			var d := at - Vector2(c % l.w + 0.5, c / l.w + 0.5)
			var before := absf(d.x) < 0.45 + t.radius and absf(d.y) < 1.4 + t.radius or absf(d.y) < 0.45 + t.radius and absf(d.x) < 1.4 + t.radius
			var way := Vector2(0, signf(d.y)) if absf(d.y) > absf(d.x) else Vector2(signf(d.x), 0)
			var out := l.cell(c % l.w + 0.5 + way.x, c / l.w + 0.5 + way.y)
			if before and l.region[out] >= 0 and l.room[out] == l.room[l.cell(at.x, at.y)]:
				_say("%s stands before the door at %d, %d" % [name_at, c % l.w, c / l.w])
				return


func _sitters() -> void:
	for t: Array in l.things:
		if not String(t[0]).ends_with("sits") and not String(t[0]).ends_with("dying"):
			continue
		var at := Vector3(t[1], l.floor_h[l.cell(t[1], t[2])] + 0.45, t[2])
		var back := -Vector3(sin(deg_to_rad(t[-1])), 0, cos(deg_to_rad(t[-1])))
		var hit := l.ray(at, back, 12.0)
		var held: bool = not hit.is_empty() and at.distance_to(hit["pos"]) < FAR_WALL
		for o: Array in l.things:
			var d := Vector2(o[1] - at.x, o[2] - at.z)
			held = held or (o != t and Thing.knows(o[0]) and d.length() < 1.3 and d.normalized().dot(Vector2(back.x, back.z)) > 0.75)
		if not held:
			_say("%s at %.1f, %.1f leans on nothing" % [t[0], at.x, at.z])


## A round wall may not cut a way that is open: from there one sees behind it.
func _leaks() -> void:
	var cut := {}
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels/%s.json" % id))
	for s: Array in data.get("slants", []):
		cut[Vector2i(s[0], s[1])] = s
	var start := Vector2i(floori(l.start.x), floori(l.start.z))
	var seen := {start: true}
	var next: Array[Vector2i] = [start]
	while not next.is_empty():
		var a: Vector2i = next.pop_back()
		for d: Vector2i in [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.UP, Vector2i.DOWN]:
			var n := a + d
			if not seen.has(n) and l.region[n.y * l.w + n.x] >= 0 and _hidden(cut, a, n) < 0.75:
				seen[n] = true
				next.append(n)
	for a: Vector2i in cut:
		for d: Vector2i in [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.UP, Vector2i.DOWN]:
			if seen.has(a + d) and not cut.has(a + d) and _hidden(cut, a, a + d) > 0.1:
				_say("the round wall at %d, %d cuts the way in from %d, %d" % [a.x, a.y, a.x + d.x, a.y + d.y])


func _hidden(cut: Dictionary, a: Vector2i, b: Vector2i) -> float:
	var n := 0
	for k in range(1, 20):
		var p := Vector2(a.x + (1.0 if b.x > a.x else 0.0 if b.x < a.x else k / 20.0), a.y + (1.0 if b.y > a.y else 0.0 if b.y < a.y else k / 20.0))
		for c in [a, b]:
			if cut.has(c):
				var s: Array = cut[c]
				if (s[3] - s[5]) * (p.x - s[2]) + (s[4] - s[2]) * (p.y - s[3]) < -0.001:
					n += 1
					break
	return n / 19.0
