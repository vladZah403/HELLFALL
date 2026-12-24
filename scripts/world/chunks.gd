class_name Chunks
extends Node3D
## The pieces of monsters that flew apart: they fly, strike walls, leave blood and come to lie. The oldest go first.

const MOST := 64
const PULL := 15.0

var _view: LevelView
var _litter: Litter
var _all: Array = []  # [node, velocity, axis, turns a second, how high it lies, lies, seconds, materials]
var _turn := 0


func setup(view: LevelView, litter: Litter) -> Chunks:
	_view = view
	_litter = litter
	return self


func count() -> int:
	return _all.size()


## `e` flies to pieces, on the whole along `way`. False: it has no body to do that.
func fly(e: Enemy, way: Vector3) -> bool:
	if not e.beast:
		return false
	var what := Beast.remains(e.id)
	if not what:
		return false
	var turned := Basis(Vector3.UP, e.beast.rotation.y)
	var zoom := e.beast.zoom()
	var looks := e.beast.torn_looks()
	var tall := 0.0
	for p in what.places:
		tall = maxf(tall, p.y)
	for i in what.pieces.size():
		if _all.size() >= MOST:
			(_all.pop_front()[0] as Node).queue_free()
		var node := MeshInstance3D.new()
		node.mesh = what.pieces[i]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.set_surface_override_material(0, looks[0])
		if node.mesh.get_surface_count() > 1:
			node.set_surface_override_material(1, looks[1])
		add_child(node)
		var off := turned * what.places[i] * zoom
		node.position = _inside(e.position + Vector3(0, 0.05, 0), e.position + off)
		node.basis = turned.scaled(Vector3.ONE * zoom)
		var out := Vector3(off.x, 0, off.z) + Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3))
		var v := out.normalized() * randf_range(1.2, 3.4) + way * randf_range(0.5, 1.2) + Vector3.UP * randf_range(1.6, 3.6 + 1.6 * what.places[i].y / tall)
		_all.append([node, v, Vector3(randf_range(-1, 1), randf_range(-0.4, 0.4), randf_range(-1, 1)).normalized(), randf_range(4.0, 13.0), what.sizes[i] * zoom, false, 0.0, looks])
		_shine(node, looks)
	return true


## `to`, or the last place before a wall on the way there.
func _inside(from: Vector3, to: Vector3) -> Vector3:
	var up := Vector3(from.x, to.y, from.z)
	var way := to - up
	if way.length() < 0.01:
		return to
	var wall := _view.level.ray(up, way.normalized(), way.length() + 0.1)
	return to if wall.is_empty() else up


func _shine(node: Node3D, looks: Array) -> void:
	var level := _view.level
	var r := level.region_at(node.position)
	var c := _view.lamps.faint(r, _view.time) if r else Color(0.02, 0.02, 0.03)
	for m: ShaderMaterial in looks:
		m.set_shader_parameter("faint", Vector3(c.r, c.g, c.b))
	(node as MeshInstance3D).layers = _view.layer_of(level.cell(node.position.x, node.position.z)) if r else 1


func tick(dt: float) -> void:
	_turn += 1
	var level := _view.level
	for i in _all.size():
		var b: Array = _all[i]
		var node: MeshInstance3D = b[0]
		if b[5]:
			if (_turn + i) % 12 == 0:  # it rides on lifts and sinks in what burns
				var c := level.cell(node.position.x, node.position.z)
				if c >= 0 and level.region[c] >= 0:
					node.position.y = level.floor_h[c] + (float(b[4]) if not level.legend[level.kind[c]].has("hurt") else -1.0)
				_shine(node, b[7])
			continue
		b[6] += dt
		var v: Vector3 = b[1]
		v.y -= PULL * dt
		var step := v.length() * dt
		var wall := level.ray(node.position, v.normalized(), step + float(b[4])) if step > 0.00001 else {}
		if wall.is_empty():
			node.position += v * dt
			node.basis = node.basis.rotated(b[2], float(b[3]) * dt)
		else:
			var out: Vector3 = wall["normal"]
			var hard := v.length()
			if hard > 2.5:
				_litter.mark(Litter.SPLAT + randi() % 3, wall["pos"], out, clampf(hard * 0.11, 0.35, 0.95))
				_litter.fell.emit(Litter.MEAT, node.position)
			v = v.bounce(out) * 0.32
			b[3] = float(b[3]) * 0.5
			if out.y > 0.5 and v.length() < 1.3 or float(b[6]) > 6.0:
				b[5] = true
				var under := level.cell(node.position.x, node.position.z)
				if under >= 0 and level.region[under] >= 0:
					node.position.y = level.floor_h[under] + float(b[4])
				_litter.pool(node.position, randf_range(0.5, 0.95), 2.0)
		b[1] = v
		if (_turn + i) % 4 == 0 and float(b[6]) < 1.2:
			_litter.toss(Litter.DROP, node.position, v * 0.35, 1.5)
		if (_turn + i) % 5 == 0:
			_shine(node, b[7])
