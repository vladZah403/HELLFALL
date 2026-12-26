extends "res://tools/check/film.gd"
## How even the pictures come: the bot plays in a real window and every picture is timed.
## godot --path . --resolution 1920x1080 --disable-vsync -s res://tools/check/pace_check.gd -- --level=1 [--from=0] [--seconds=40] [--gun=rifle]
## Prints pictures a second, the slowest hundredth of them, and the longest waits with what was new just then.

const WARM := 7.0  # seconds
const LONG := 25.0  # ms; everybody sees that


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gun="):
			gun = a.trim_prefix("--gun=")
	seed(_arg("seed", 1))
	var t0 := Time.get_ticks_usec()
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	no = _arg("level", 1) - 1
	await process_frame
	var t1 := Time.get_ticks_usec()
	g.files = "user://pace_"
	g.playing = false
	g.menu.values["skill"] = 1.0
	g.level_no = no
	g.arena = _arg("arena", 0) > 0
	g.arena_no = maxi(0, _arg("arena", 1) - 1)
	g.carry = GEAR3
	g.curtained = true
	_draft()
	g.begin()
	var t2 := Time.get_ticks_usec()
	_take_over()
	b.arsenal.hold(gun)
	g.menu.close()
	g.hud.visible = true
	g.sounds.volume = 0.0
	beat = 1.0 / 60.0
	if g.arena:
		b.waves.no = 6  # one with many monsters
	for i in _arg("from", 0) * 60:
		_beat_on()
	await process_frame
	await process_frame
	var ready := Time.get_ticks_usec()
	while Time.get_ticks_usec() - ready < WARM * 1e6 or g._behind():  # a laptop needs some seconds to come up to speed; in the game that passes in the menu
		b.view._process(1.0 / 60.0)
		await process_frame
	print("start of the game %d ms, of the level %d ms, its first pictures %d ms" % [(t1 - t0) / 1000, (t2 - t1) / 1000, (Time.get_ticks_usec() - t2) / 1000])
	var ports: Array[RID] = [root.get_viewport_rid(), (g._world as SubViewport).get_viewport_rid()]
	for r in ports:
		RenderingServer.viewport_set_measure_render_time(r, true)
	var cpu := 0.0
	var gpu := 0.0
	var calls := 0.0
	var tris := 0.0
	var times: Array[float] = []
	var long: Array[String] = []
	var was := Time.get_ticks_usec()
	var begun := was
	var played := 0.0
	var busy := 0.0
	while played < _arg("seconds", 40):
		_beat_on()
		b.view._process(beat)
		busy += (Time.get_ticks_usec() - was) / 1000.0
		await process_frame
		for r in ports:
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(r)
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(r)
		calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		tris += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		var now := Time.get_ticks_usec()
		var ms := (now - was) / 1000.0
		was = now
		beat = clampf(ms / 1000.0, 0.001, 0.05)
		played += beat
		times.append(ms)
		if ms > LONG:
			long.append("%.1f s: %d ms (%s)" % [(now - begun) / 1e6, ms, _busy_with()])
	times.sort()
	var sum := 0.0
	for t in times:
		sum += t
	var last := times.slice(int(times.size() * 0.99))
	var slow := 0.0
	for t in last:
		slow += t
	print("%s %d with the %s: %d pictures, %.0f a second, the slowest hundredth %.0f a second, the game itself %.1f ms, the longest %.0f ms" % [
			"arena" if g.arena else "level", g.arena_no + 1 if g.arena else no + 1, gun, times.size(), 1000.0 * times.size() / sum, 1000.0 * last.size() / slow, busy / times.size(), times[-1]])
	var n := float(times.size())
	print("  drawing: processor %.1f ms, graphics card %.1f ms, %d calls, %d thousand triangles, %d MB of pictures" % [cpu / n, gpu / n, int(calls / n), int(tris / n / 1000.0),
			int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)])
	print("  longer than %d ms: %d%s" % [LONG, long.size(), "" if long.is_empty() else "\n    " + "\n    ".join(long.slice(0, 14))])
	quit()


func _busy_with() -> String:
	return "%d bolts, %d effects, %d marks, %d bits, %d awake" % [b._bolts.size(), b._effects.size(), b.litter.marks(), b.litter.bits(),
			b.enemies.filter(func(e: Enemy) -> bool: return e.awake()).size()]


## In the arena nobody has a way to go: it turns round in the middle and shoots.
func _beat_on() -> void:
	if not g.arena:
		_on()
		return
	p.hp = 100.0
	b.arsenal.ammo["bullets"] = 200
	g.tick(beat, Vector2(0.3, 0.2), beat * 0.9, true)
