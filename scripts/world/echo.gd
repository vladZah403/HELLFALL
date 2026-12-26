class_name Echo
extends Node3D
## While the echo lasts, everybody near is seen through the walls, and the doors of caches if there is enough of it in him.

var _mat := ShaderMaterial.new()
var _on: Array[MeshInstance3D] = []


func _init() -> void:
	_mat.shader = preload("res://shaders/echo.gdshader")


func show_all(enemies: Array[Enemy], from: Vector3, level: Level, caches: bool) -> void:
	hide_all()
	var reach := float(Cyrite.numbers["echo"]["reach"])
	for e in enemies:
		if e.alive() and e.beast and e.position.distance_to(from) < reach:
			for m in e.beast._skins:
				m.material_overlay = _mat
				_on.append(m)
	if not caches:
		return
	for m in level.movers:
		if not m.secret or m.found:
			continue
		var box := Rect2(level.mid(level.regions[m.region].cells[0]), Vector2.ZERO)
		for c in level.regions[m.region].cells:
			box = box.expand(level.mid(c))
		var middle := box.get_center()
		if Vector3(middle.x, m.home, middle.y).distance_to(from) > reach:
			continue
		var node := MeshInstance3D.new()
		var cube := BoxMesh.new()
		var tall := absf(m.far - m.home)
		cube.size = Vector3(box.size.x + 1.02, tall, box.size.y + 1.02)
		node.mesh = cube
		node.material_override = _mat
		node.position = Vector3(middle.x, minf(m.home, m.far) + tall / 2.0, middle.y)
		add_child(node)


## The first time: `who` stands in a ring in the walls round `at`, still, and all look at him.
func figures(who: Array, at: Vector3) -> void:
	hide_all()
	for i in who.size():
		var a := TAU * i / who.size() - PI / 2.0
		var far := 6.5 + 2.5 * (i % 3)
		var b := Beast.make(who[i])
		add_child(b)
		b.position = at + Vector3(cos(a), 0, sin(a)) * far
		b.rotation.y = atan2(-cos(a), -sin(a))  # their faces are to +z
		b.act("idle", 0.0, 0.0)
		for m in b._skins:
			m.material_override = _mat


func hide_all() -> void:
	for m in _on:
		if is_instance_valid(m):
			m.material_overlay = null
	_on.clear()
	for c in get_children():
		c.queue_free()


## `left`: seconds.
func fade(left: float) -> void:
	_mat.set_shader_parameter("power", clampf(left / 0.6, 0.0, 1.0))
