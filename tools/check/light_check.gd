extends SceneTree
## How bright a level is all over: too dark a place hides the monsters, too bright a one looks flat.
## godot --path . --resolution 480x270 --disable-vsync -s res://tools/check/light_check.gd [-- --level=4]
## Looks round from places all over the level; for every room: the brightness of the pictures (the strongest
## colour of a pixel, 0 to 1) and how much of them is almost black. Then the darkest places in rooms that are light enough.

const EVERY := 4  # metres
const SEEN := 0.12  # darker is lost on most screens
const TOO_DARK := 0.17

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
	var rooms := {}  # room -> [brightness of all pictures, almost black, pictures, sum of the places]
	var dark := []  # [brightness, room, x, z]
	for c in level.w * level.h:
		if c % level.w % EVERY != 1 or c / level.w % EVERY != 1 or level.region[c] < 0 or level.room[c] < 0:
			continue
		if level.regions[level.region[c]].mover:
			continue
		var at := Vector3(c % level.w + 0.5, level.floor_h[c] + 1.55, c / level.w + 0.5)
		if not rooms.has(level.room[c]):
			rooms[level.room[c]] = [0.0, 0.0, 0, Vector2.ZERO, 0.0]
		var before: float = rooms[level.room[c]][0]
		for turn in 4:
			g.camera.position = at
			g.camera.rotation = Vector3(-0.05, turn * PI / 2 + 0.4, 0)
			b.time += 0.37  # lamps that flicker are seen in all their moments
			b.view._process(0.016)
			await process_frame
			await RenderingServer.frame_post_draw
			var im: Image = root.get_texture().get_image()
			im.resize(48, 27, Image.INTERPOLATE_TRILINEAR)
			var sum := 0.0
			var black := 0
			for i in 48 * 27:
				var p := im.get_pixel(i % 48, i / 48)
				var top := maxf(p.r, maxf(p.g, p.b))
				sum += top
				black += 1 if top < SEEN else 0
			var r: Array = rooms[level.room[c]]
			r[0] += sum / (48 * 27)
			r[1] += float(black) / (48 * 27)
			r[2] += 1
			r[3] += Vector2(at.x, at.z)
			var given := b.view.lamps.sum(at, b.time)
			r[4] += maxf(given.r, maxf(given.g, given.b))
		dark.append([(rooms[level.room[c]][0] - before) / 4.0, level.room[c], at.x, at.z])
	var ids := rooms.keys()
	ids.sort_custom(func(x: int, y: int) -> bool: return rooms[x][0] / rooms[x][2] < rooms[y][0] / rooms[y][2])
	var whole := 0.0
	var n := 0
	for id: int in ids:
		whole += rooms[id][0]
		n += rooms[id][2]
	print("level %d %s: brightness %.2f" % [no + 1, level.music, whole / n])
	for id: int in ids:
		var r: Array = rooms[id]
		var middle: Vector2 = r[3] / r[2]
		print("  room %2d round %4.0f,%4.0f: %.2f, almost black %2d%%, lamps give %.2f%s" % [id, middle.x, middle.y, r[0] / r[2], roundi(r[1] / r[2] * 100.0), r[4] / r[2], "  TOO DARK" if r[0] / r[2] < TOO_DARK else ""])
	dark.sort()
	for d: Array in dark:
		if d[0] < TOO_DARK and rooms[d[1]][0] / rooms[d[1]][2] >= TOO_DARK:
			print("  a dark place in room %d: %.1f, %.1f has only %.2f" % [d[1], d[2], d[3], d[0]])
