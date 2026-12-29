extends SceneTree
## The end of the game for a film, from the fall of the last one to the radio in the dark: python tools/film.py GODOT OUT.mp4 --ending


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var g: Variant = load("res://scenes/main.tscn").instantiate()  # main.gd sees --ending
	root.add_child(g)
	while not g.menu.visible:
		await process_frame
	quit()
