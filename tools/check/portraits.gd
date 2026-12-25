extends SceneTree
## Pictures of the monsters without a background, for the site: godot --path . -s res://tools/check/portraits.gd -- --into=DIR [--only=hunter,lord]


func _initialize() -> void:
	var into := ""
	var only: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--into="):
			into = a.trim_prefix("--into=")
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",")
	var view := SubViewport.new()
	view.own_world_3d = true
	view.transparent_bg = true
	view.size = Vector2i(900, 900)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var camera := Camera3D.new()
	camera.fov = 26.0
	view.add_child(camera)
	for l: Array in [[Vector3(-2.4, 3.2, 3.0), Color(1.0, 0.66, 0.42), 9.0], [Vector3(2.6, 2.6, -2.2), Color(1.0, 0.22, 0.08), 16.0], [Vector3(3.0, 1.2, 2.6), Color(0.4, 0.5, 1.0), 4.0], [Vector3(-2.6, 2.4, -2.0), Color(1.0, 0.3, 0.1), 9.0]]:
		var lamp := OmniLight3D.new()
		lamp.position = l[0]
		lamp.light_color = l[1]
		lamp.light_energy = l[2]
		lamp.omni_range = 12.0
		view.add_child(lamp)
	Enemy.knows("hunter")
	camera.look_at_from_position(Vector3(0, 1.15, 5.6), Vector3(0, 0.95, 0))
	for id: String in Enemy._all.keys() + ["rider"]:
		if not only.is_empty() and not id in only:
			continue
		var one: Node3D
		var k := 0.45  # so large it is in the picture, against its true size
		if id == "rider":
			var man := Solid.make(id)
			man.visibility_range_end = 0.0
			man.mat.set_shader_parameter("faint", Vector3.ONE * 0.16)
			one = man
		else:
			var beast := Beast.make(id, float(Enemy._all[id].get("bulk", 64.0 / float(Enemy._all[id].get("pixels", 64)))))
			beast.tell(&"faint", Vector3.ONE * 0.16)
			beast.tell(&"glow", 0.8)
			beast.act("idle", 1.0, 0.5)
			one = beast
		one.rotation.y = -0.5
		view.add_child(one)
		var seen := Rect2i()
		for turn in 3:  # until it fills the picture
			one.scale = Vector3.ONE * k
			for i in 5:
				await process_frame
			seen = view.get_texture().get_image().get_used_rect()
			if turn < 2:
				k *= minf(800.0 / seen.size.y, 800.0 / seen.size.x)
				one.position -= Vector3((seen.get_center().x - 450) / 900.0 * 2.6, 0.0, 0.0)
		view.get_texture().get_image().get_region(seen.grow(4).intersection(Rect2i(0, 0, 900, 900))).save_png("%s/%s.png" % [into, id])
		print("%s high %.3f" % [id, seen.size.y / k])  # one against the other
		one.free()
	quit()
