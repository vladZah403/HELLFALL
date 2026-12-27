extends SceneTree
## Where the pillars stand before the walls of the laboratories, for tools/furnish.py: writes tools/lab_posts.json. Run it when the rooms change.
func _initialize() -> void:
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://perf_"
	g.playing = false
	g.level_no = 1
	g.carry = {}
	g.begin()
	var out := []
	for p: Array in g.battle.view.dressing.posts:
		out.append([snappedf(p[0].x, 0.01), snappedf(p[0].y, 0.01), snappedf(p[0].z, 0.01), snappedf(float(p[1]), 0.01)])
	var f := FileAccess.open("res://tools/lab_posts.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out) + "\n")
	f.close()
	print("posts: ", out.size())
	g.free(); quit()
