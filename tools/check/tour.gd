extends "res://tools/check/film.gd"
## A calm walk of the camera through rooms, without monsters: python tools/film.py GODOT OUT.mp4 --tour=FILE.json
## FILE: [{"level": 4, "name": "...", "seconds": 5, "way": [[x, z, degrees], ...]}, ...]; the camera stands 1.62 m above the floor there.


func _initialize() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tour="):
			file = a.trim_prefix("--tour=")
	var stops: Array = JSON.parse_string(FileAccess.get_file_as_string(file))
	seed(1)
	g = load("res://scenes/main.tscn").instantiate()
	g.curtained = false
	root.add_child(g)
	await process_frame
	g.files = "user://tour_"
	g.playing = false
	var over := CanvasLayer.new()
	over.layer = 50
	var said := Label.new()
	said.add_theme_font_size_override("font_size", 30)
	said.add_theme_color_override("font_outline_color", Color.BLACK)
	said.add_theme_constant_override("outline_size", 10)
	said.position = Vector2(36, 28)
	over.add_child(said)
	root.add_child(over)
	for s: Dictionary in stops:
		if b == null or g.level_no != int(s["level"]) - 1:
			g.level_no = int(s["level"]) - 1
			g.carry = {}
			g.begin()
			b = g.battle
			p = b.player
			g.menu.close()
			g.set_process(false)
			for e in b.enemies:
				e.queue_free()
			b.enemies.clear()
			b.ambushes.list.clear()
		g.hud.visible = false
		g.arms.visible = false
		said.text = s["name"]
		var way: Array = s["way"]
		var count := int(float(s["seconds"]) * 60.0)
		for i in count:
			var k := float(i) / count * (way.size() - 1)
			var n := mini(int(k), way.size() - 2)
			var t := smoothstep(0.0, 1.0, k - n) if way.size() > 2 else k - n
			var x := lerpf(way[n][0], way[n + 1][0], t)
			var z := lerpf(way[n][1], way[n + 1][1], t)
			p.pos = Vector3(x, b.level.ground(Vector3(x, float(s.get("y", b.level.floor_h[b.level.cell(x, z)])), z), 0.2, 1.8, 0.6), z)
			p.angle = deg_to_rad(lerpf(way[n][2], way[n + 1][2], t))
			var to := p.pos
			p.vel = Vector2.ZERO
			g.tick(1.0 / 60.0, Vector2.ZERO, 0.0, false)  # doors, lamps and fires go on
			p.pos = to
			p.hp = 100.0
			b.view._process(1.0 / 60.0)
			await process_frame
	quit()
