extends SceneTree
## How a level begins, seen by the player: a picture of its opening scene every 0.8 s.
## run.sh entry DIR 6

var g: Variant


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://film_scene_"  # never the player's own save
	g.playing = false
	g.level_no = int(words[1]) - 1
	g.telling = true
	g.begin()
	g.playing = true
	g.menu.close()
	g.hud.visible = true
	var t := 0.0
	var n := 0
	while g.entry and t < 20.0:  # --fixed-fps 30: the doors go with the pictures, not with the clock
		await RenderingServer.frame_post_draw
		t += 1.0 / 30.0
		n += 1
		if n % 24 == 0:
			root.get_texture().get_image().save_png("%s/%02d.png" % [words[0], n / 24])
	print("the scene took %.1f s" % t)
	quit()
