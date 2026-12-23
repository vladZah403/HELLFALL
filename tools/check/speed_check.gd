extends SceneTree
## How long one step of the game takes with every monster awake:
## godot --headless --path . -s res://tools/check/speed_check.gd


func _initialize() -> void:
	seed(1)
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://perf_"
	g.playing = false
	for no: int in g.LEVELS.size():
		g.level_no = no
		g.carry = {}
		g.begin()
		for e in g.battle.enemies:
			e.wake()
		g.battle.arsenal.take_weapon("rifle")
		var worst := 0
		var t0 := Time.get_ticks_usec()
		var tv := 0
		for i in 600:
			g.battle.player.hp = 100.0
			g.battle.arsenal.ammo["bullets"] = 100
			var a := Time.get_ticks_usec()
			g.tick(1.0 / 60, Vector2.ZERO, 0.01, true)
			var b := Time.get_ticks_usec()
			g.battle.view._process(1.0 / 60)
			tv += Time.get_ticks_usec() - b
			worst = maxi(worst, Time.get_ticks_usec() - a)
		print("level %d: %d monsters awake, tick %.2f ms, view %.2f ms, worst %.1f ms" % [no + 1, g.battle.enemies.size(), (Time.get_ticks_usec() - t0 - tv) / 600000.0, tv / 600000.0, worst / 1000.0])
	g.free()
	quit()
