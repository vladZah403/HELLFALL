extends SceneTree
## The main menu with a mouse of its own (the real one is left alone).
## --film: through all the corners, a rest, a new game; tools/film.py menu writes it down.
## --holes=DIR: pictures at the corners, and whether anything is seen behind the layers.

const HOLE := Color(1, 0, 1)

var g: Node
var scene: MenuScene
var mouse := Vector2.ZERO
var arrow := Polygon2D.new()


func _initialize() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	for i in 4:  # before that the window does not listen
		await process_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--size="):  # beside the desktop, it may be larger there
			var wanted := a.trim_prefix("--size=").split("x")
			root.borderless = true
			root.size = Vector2i(int(wanted[0]), int(wanted[1]))
			root.position = Vector2i(DisplayServer.screen_get_size().x - 2, 0)
	for i in 4:
		await process_frame
	g.files = "user://menu_film_"
	scene = g.menu._scene
	scene.set_process(false)
	var holes := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--holes="):
			holes = a.trim_prefix("--holes=")
	if holes:
		await _holes(holes)
	else:
		await _film()
	quit()


func _holes(dir: String) -> void:
	var back := ColorRect.new()
	back.color = HOLE
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	g.menu.add_child(back)
	g.menu.move_child(back, 0)
	g.menu.saved = 2
	g.menu.open("main")
	var size := scene.size
	var bad := 0
	for at: Vector2 in [Vector2(0.5, 0.5), Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
		for i in 120:
			scene.step(1.0 / 60.0, size * at + Vector2(0, i % 2 * 1.5))
		await process_frame
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image()
		img.save_png("%s/%dx%d_%d%d.png" % [dir, int(size.x), int(size.y), int(at.x * 2), int(at.y * 2)])
		img.convert(Image.FORMAT_RGB8)
		var d := img.get_data()
		for i in range(0, d.size(), 3):
			bad += 1 if d[i] > 200 and d[i + 1] < 40 and d[i + 2] > 200 else 0
	print("menu %s: %s, %d pixels of what is behind" % [size, "OK" if bad == 0 else "FAIL", bad])


func _film() -> void:
	g.telling = true
	g.curtained = true
	arrow.polygon = [Vector2(0, 0), Vector2(0, 24), Vector2(6, 18), Vector2(11, 28), Vector2(15, 26), Vector2(10, 16), Vector2(18, 16)]
	var top := CanvasLayer.new()
	top.layer = 100
	root.add_child(top)
	top.add_child(arrow)
	var size := scene.size
	mouse = size / 2.0
	g.menu.saved = 2
	g.menu.open("main")
	await _wait(1.8)
	for at: Vector2 in [Vector2(0.01, 0.01), Vector2(0.98, 0.01), Vector2(0.98, 0.96), Vector2(0.01, 0.96)]:
		await _to(size * at, 0.75)
		await _wait(0.3)
	await _to(size * Vector2(0.62, 0.45), 0.5)
	await _wait(4.6)
	await _press("НОВАЯ ИГРА")
	await _wait(0.4)
	await _press("БОЕЦ")
	await _wait(2.6)


func _press(words: String) -> void:
	var b: Button
	for c in g.menu._box.get_children():
		if c is Button and c.text == words:
			b = c
	await _to(b.get_global_rect().get_center(), 0.5)
	await _wait(0.15)
	b.pressed.emit()


func _to(where: Vector2, seconds: float) -> void:
	var from := mouse
	var n := int(seconds * 60)
	for i in n:
		mouse = from.lerp(where, smoothstep(0.0, 1.0, (i + 1.0) / n))
		var e := InputEventMouseMotion.new()
		e.position = mouse
		e.global_position = mouse
		root.push_input(e, true)
		await _frame()


func _wait(seconds: float) -> void:
	for i in int(seconds * 60):
		await _frame()


func _frame() -> void:
	arrow.position = mouse
	arrow.visible = g.menu.visible
	if scene.is_visible_in_tree():
		scene.step(1.0 / 60.0, mouse)
	await process_frame
