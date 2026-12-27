extends SceneTree
## Pictures of the vision alone: -s res://tools/check/vision_shots.gd -- FOLDER seconds,seconds,…

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(800, 450)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.02, 0.0, 0.004)
	root.add_child(env)
	var v := Vision.new()
	root.add_child(v)
	v.position = Vector3(0, -400, 0)
	var c := Camera3D.new()
	root.add_child(c)
	c.make_current()
	await process_frame
	for t in args[1].split(","):
		v.show_at(float(t))
		v.place(c, float(t))
		await process_frame
		await process_frame
		root.get_texture().get_image().save_png("%s/v_%05.2f.png" % [args[0], float(t)])
	quit()
