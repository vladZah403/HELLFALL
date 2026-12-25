extends SceneTree
## The rides between the levels: how fast they are drawn, or a film of them.
##
## godot --path . -s res://tools/check/ride_check.gd -- [--only=forge,hell] [--seconds=19]
## With --write-movie FILE.avi --fixed-fps 30 before the "--" it is a film.


func _initialize() -> void:
	var only: PackedStringArray = []
	var seconds := 6.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",")
		if a.begins_with("--seconds="):
			seconds = float(a.trim_prefix("--seconds="))
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://ride_"
	g.telling = true
	if "--silent" in OS.get_cmdline_user_args():  # for a film every pixel is one of the picture
		g.menu.values["sharp"] = 2.0
		g._fit()
	for id: String in g.LEVELS + (["end"] as Array[String]):
		if not only.is_empty() and not id in only:
			continue
		var began := Time.get_ticks_msec()
		g._tell(id)
		g._riding = false  # only looked at
		if "--silent" in OS.get_cmdline_user_args():  # without the words and the bars
			g.story.self_modulate.a = 0.0
		await process_frame
		await process_frame
		var opened := Time.get_ticks_msec() - began
		var times: Array[int] = []
		while g.story._t < seconds:
			var was := Time.get_ticks_usec()
			await process_frame
			times.append(Time.get_ticks_usec() - was)
		times.sort()
		var sum := 0
		for t in times:
			sum += t
		print("ride %s: open after %d ms, %.0f a second, the slowest hundredth %.0f ms, the longest %.0f ms" % [id, opened, 1e6 * times.size() / maxf(1.0, sum), times[int(times.size() * 0.99)] / 1000.0, times[-1] / 1000.0])
		g.story.visible = false
	g.playing = false
	quit()
