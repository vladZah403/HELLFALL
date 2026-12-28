extends "res://tools/check/film.gd"
## Films how the monsters move: the player walks slowly backwards through the cathedral, looks at the nearest ones and does not shoot.
## python tools/film.py GODOT OUT.mp4 --enemies [--from=0] [--seconds=14] [--seed=1]


func _initialize() -> void:
	beat = 1.0 / 60.0
	seed(_arg("seed", 1))
	g = load("res://scenes/main.tscn").instantiate()
	g.curtained = false  # it is only so by itself when there are arguments
	root.add_child(g)
	await process_frame
	g.files = "user://enemies_"
	g.playing = false
	g.menu.values["skill"] = 1.0
	g.level_no = 4
	g.carry = GEAR3
	g.begin()
	_take_over()
	b.arsenal.hold("pistol")
	g.menu.close()
	g.hud.visible = true
	g.sounds.volume = 0.0
	g.set_process(false)
	p.pos = Vector3(18.0, b.level.floor_h[b.level.cell(18.0, 39.0)], 39.0)
	p.angle = 0.0
	for f: Array in [["hunter", 27.0, 38.0], ["hunter", 30.0, 41.0], ["shooter", 32.0, 37.0], ["crawler", 26.0, 41.0], ["crawler", 29.0, 36.5], ["brute", 33.0, 39.5], ["lurker", 35.0, 38.5]]:
		var e: Enemy = b.add_enemy(f[0], Vector3(f[1], b.level.floor_h[b.level.cell(f[1], f[2])], f[2]), 180.0)
		e.wake()
	for i in (_arg("from", 0) + _arg("seconds", 14)) * 60:
		p.hp = 100.0
		var some := b.living.filter(func(e: Enemy) -> bool: return e.awake() and b.far(e.position) < 16.0)
		some.sort_custom(func(x: Enemy, y: Enemy) -> bool: return b.far(x.position) < b.far(y.position))
		var turn := 0.0
		if not some.is_empty():
			var at := Vector3.ZERO
			for e: Enemy in some.slice(0, 4):
				at += e.position / minf(4, some.size())
			turn = _turn_to(Vector2(at.x - p.pos.x, at.z - p.pos.z).angle())
		g.tick(beat, Vector2(0.2, -0.45 if not some.is_empty() and b.far(some[0].position) < 4.0 else 0.0), turn, false)
		if i >= _arg("from", 0) * 60:
			b.view._process(beat)
			await process_frame
	quit()
