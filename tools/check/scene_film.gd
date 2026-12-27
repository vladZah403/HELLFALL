extends SceneTree
## Films the scene at the end of the great laboratories as the player sees it: python tools/film.py GODOT OUT.mp4 --scene

const BEAT := 1.0 / 60.0

var g: Variant


func _initialize() -> void:
	seed(3)
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://film_scene_"  # never the player's own save
	g.playing = false
	g.level_no = 1
	g.ground = "res://data/levels/lab_tiers.json"
	g.begin()
	var b: Battle = g.battle
	b.dose_due = true
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	b.arsenal.take_weapon("shotgun")
	b.arsenal.hold("shotgun")
	for id: String in ["handle", "bridge", "lab_power", "lift"]:
		b.level.press(id)
	g.menu.close()
	g.hud.visible = true
	g.set_process(false)
	b.player.pos = Vector3(90.5, 0.0, 68.0)
	b.player.angle = PI / 2
	var loud: float = g.sounds.volume
	g.sounds.volume = 0.0
	for i in 260:  # the door opens, what the level says at first is over
		g.tick(BEAT, Vector2.ZERO, 0.0, false)
	g.sounds.volume = loud
	for m in b.level.movers:  # as the lever does
		if m.trap == "lift":
			b.level.launch(m)
	var after := 0
	var seen := false
	var frames := 0
	while after < 200 and frames < 3900:
		frames += 1
		if g.entry:
			g.playing = true
			seen = true
			g._process(BEAT)
		else:
			g.playing = false
			g.hud.scene = false  # as the game does in its next picture
			g.hud.words = []
			after += 1 if seen else 0
			g.tick(BEAT, Vector2.ZERO if seen else Vector2(0, 0.75), 0.0, false)
		b.view._process(BEAT)
		g.music.follow(false, BEAT, 0.0)
		g.air.follow(true, b.player.pos, 0.0, BEAT)
		await process_frame
	print("scene_film: %d pictures, the scene %s" % [frames, "is over" if after >= 200 else "HANGS"])
	quit()
