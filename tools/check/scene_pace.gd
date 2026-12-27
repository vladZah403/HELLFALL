extends SceneTree
## How long the pictures of the scene at the end of the great laboratories take, and what the player is told after it:
## -s res://tools/check/scene_pace.gd, alone, with a window.

func _initialize() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://scene_pace_"  # never the player's own save
	g.level_no = 1
	g.ground = "res://data/levels/lab_tiers.json"
	g.begin()
	var b: Battle = g.battle
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	b.dose_due = true
	g.menu.close()
	g.playing = true
	g.hud.visible = true
	b.player.pos = Vector3(90.5, 0.0, 74.6)
	var parts := {"blast": [0.0, Wound.HANDS[0]], "way": [Wound.HANDS[0], Wound.FILM], "table": [Wound.FILM, Wound.OUT], "falls": [Wound.OUT, Wound.DREAM], "vessel": [Wound.DREAM, Wound.DREAM + Vision.HEART], "heart": [Wound.DREAM + Vision.HEART, Wound.WAKES], "wakes": [Wound.WAKES, 999.0]}
	var took := {}
	var began := Time.get_ticks_msec()
	var seen := false
	while Time.get_ticks_msec() - began < 90000:
		var was := Time.get_ticks_usec()
		await process_frame
		var ms := (Time.get_ticks_usec() - was) / 1000.0
		if g.entry is Wound:
			seen = true
			for n: String in parts:
				if g.entry._t >= parts[n][0] and g.entry._t < parts[n][1]:
					took.get_or_add(n, []).append(ms)
		elif seen:
			break
	for n: String in took:
		var a: Array = took[n]
		a.sort()
		print("%-7s %5d pictures, middle %.1f ms, slowest hundredth %.1f, worst %.1f" % [n, a.size(), a[a.size() / 2], a[int(a.size() * 0.99)], a[-1]])
	for i in 30:
		await process_frame
	print("then he is told: ", g.hud.words)
	g.battle.call_echo()
	for i in 5:
		await process_frame
	print("and after it: ", g.hud.words)
	quit()
