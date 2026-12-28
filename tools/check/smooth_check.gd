extends "res://tools/check/film.gd"
## Do the monsters move without jerks? A fight in the arena at 60 steps a second, without a window; for every monster one
## can see: how much its speed, its turning and the speed of its bones change from one step to the next while it walks.
## godot --headless --path . -s res://tools/check/smooth_check.gd [-- --seconds=30] [--seed=1]

const DT := 1.0 / 60.0
const LIMITS := {"walk": 1.6, "turn": 3.0, "bones": 2.2}  # metres, radians, metres a second: more in one step is seen as a jerk

var _seen_at := {}  # monster -> what it was a step before
var _all := {"walk": [], "turn": [], "bones": []}
var _by := {}


func _initialize() -> void:
	seed(_arg("seed", 1))
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://smooth_"
	g.playing = false
	g.menu.values["skill"] = 1.0
	g.level_no = 0
	g.arena = true
	g.arena_no = 0
	g.carry = GEAR3
	g.begin()
	_take_over()
	b.arsenal.hold("shotgun")
	g.menu.close()
	g.sounds.volume = 0.0
	b.waves.no = 6
	for i in _arg("seconds", 30) * 60:
		p.hp = 100.0
		# round in a circle, shooting now and then: they have to turn, to follow and to give way
		g.tick(DT, Vector2(0.6, 0.35 if i % 240 < 150 else -0.4), DT * (0.8 if i % 600 < 300 else -0.8), i % 200 < 40)
		for e: Enemy in b.enemies:
			_watch(e)
		if i % 240 == 0:
			await process_frame
	var bad := 0
	for what: String in _all:
		var some: Array = _all[what]
		some.sort()
		var n := some.size()
		var over := some.filter(func(q: float) -> bool: return q > LIMITS[what]).size()
		var share := 1000.0 * over / maxf(1.0, n)
		bad += int(share > (10.0 if what == "bones" else 3.0))
		print("%s: %d steps, half below %.2f, 95%% below %.2f, 99%% below %.2f, most %.1f; jerks %.1f of a thousand steps" % [what, n, some[n / 2], some[int(n * 0.95)], some[int(n * 0.99)], some[-1], share])
	for id: String in _by:
		print("  %s: %s" % [id, _by[id]])
	print("smooth_check: ", "OK" if bad == 0 else "%d of 3 JERKY" % bad)
	quit(mini(bad, 1))


func _watch(e: Enemy) -> void:
	var key := e.get_instance_id()
	if not e.alive() or not e.awake() or not e.beast or e._moved_at != e._age or e.held:
		_seen_at.erase(key)
		return
	var now := {"age": e._age, "at": e.position + e.beast.position + e.beast.basis * e.beast._inner.position, "yaw": e.beast.rotation.y, "state": e.state, "bones": _bones(e)}
	var was: Dictionary = _seen_at.get(key, {})
	if not was.is_empty() and now["age"] > was["age"]:
		var dt: float = now["age"] - was["age"]  # one that is far away takes two steps at once
		var v: Vector3 = (now["at"] - was["at"]) / dt
		v.y = 0.0
		now["v"] = v
		now["w"] = angle_difference(was["yaw"], now["yaw"]) / dt
		var speeds := PackedVector3Array()
		for i in now["bones"].size():
			speeds.append((now["bones"][i] - was["bones"][i]) / dt)
		now["speeds"] = speeds
		if was.has("v") and not e is Flyer:
			var far := 0.0
			for i in speeds.size():
				far += speeds[i].distance_to(was["speeds"][i])
			if not e.state in [Enemy.STRIKE, Enemy.PAIN] and not was["state"] in [Enemy.STRIKE, Enemy.PAIN]:  # a blow and a hit are sudden
				_note(e, "bones", far / speeds.size())
			if e.state == Enemy.CHASE and was["state"] == Enemy.CHASE and e._push == Vector2.ZERO and e._sway == Vector2.ZERO:
				_note(e, "walk", v.distance_to(was["v"]))
				_note(e, "turn", absf(now["w"] - was["w"]))
	_seen_at[key] = now


func _note(e: Enemy, what: String, much: float) -> void:
	_all[what].append(much)
	if much > LIMITS[what]:
		if not _by.has(e.id):
			_by[e.id] = {}
		_by[e.id][what] = _by[e.id].get(what, 0) + 1


func _bones(e: Enemy) -> PackedVector3Array:
	var out := PackedVector3Array()
	var s: Skeleton3D = e.beast._player.get_parent().find_children("*", "Skeleton3D", true, false)[0]
	for i in s.get_bone_count():
		out.append(s.get_bone_global_pose(i) * Vector3.ZERO)
	return out
