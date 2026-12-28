extends SceneTree
## How much of the picture is burnt out: looks round from places all over a level and prints the worst of them.

const EVERY := 4  # metres
const LIMIT := 0.82  # brighter is white to the eye

var g: Variant


func _initialize() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://light_"
	g.playing = false
	g.set_process(false)
	g.menu.close()
	g.hud.visible = false
	var only := 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--level="):
			only = int(a.trim_prefix("--level="))
	for no: int in g.LEVELS.size():
		if only == 0 or only == no + 1:
			await _level(no)
	quit()


func _level(no: int) -> void:
	g.level_no = no
	g.carry = {}
	g.begin()
	var b: Battle = g.battle
	b.view.set_process(false)
	for e in b.enemies:
		e.visible = false
	var level := b.level
	var worst := []
	for c in level.w * level.h:
		if c % level.w % EVERY != 1 or c / level.w % EVERY != 1 or level.region[c] < 0 or level.room[c] < 0 or level.regions[level.region[c]].mover:
			continue
		var at := Vector3(c % level.w + 0.5, level.floor_h[c] + 1.55, c / level.w + 0.5)
		for turn in 4:
			g.camera.position = at
			g.camera.rotation = Vector3(-0.1, turn * PI / 2 + 0.4, 0)
			b.time += 0.37
			b.view._process(0.016)
			await process_frame
			await RenderingServer.frame_post_draw
			var im: Image = root.get_texture().get_image()
			im.resize(96, 54, Image.INTERPOLATE_BILINEAR)
			var n := 0
			for i in 96 * 54:
				var p := im.get_pixel(i % 96, i / 96)
				n += 1 if p.r * 0.3 + p.g * 0.55 + p.b * 0.15 > LIMIT else 0
			worst.append([n / 5184.0, at.x, at.z, roundi(fposmod(-90.0 - rad_to_deg(g.camera.rotation.y), 360.0))])
	worst.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	var over := worst.filter(func(x: Array) -> bool: return x[0] > 0.06).size()
	print("BLOWN level %d: %d of %d views over 6 %%; worst: %s" % [no + 1, over, worst.size(), " | ".join(worst.slice(0, 8).map(func(x: Array) -> String: return "%.0f%% at %.1f;%.1f;%d" % [x[0] * 100, x[1], x[2], x[3]]))])
