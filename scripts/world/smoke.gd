class_name Smoke
extends Node3D
## What hangs in the air for a moment: smoke, dust and steam, and the streaks of the shots; a mesh for each.

const PUFFS := 90
const STREAKS := 72
const SPEED := 170.0  # metres a second of a shot, as far as it is seen
const ARC := 0.16  # seconds a lightning stands in the air
const GREY := Color(0.5, 0.5, 0.52)
const SOOT := Color(0.2, 0.18, 0.18)
const DUST := Color(0.44, 0.4, 0.36)
const STEAM := Color(0.75, 0.8, 0.85)

var _view: LevelView
var _cloud: MultiMesh
var _line: MultiMesh
var _puffs: Array = []  # [where, metres a second, age, seconds, size at first, size at last, how thick, its light, which picture, turned by, turning]
var _streaks: Array = []  # [from, direction, metres to go, metres gone, length, colour]
var _arcs: Array = []  # [the points of a lightning, age, width]
var _vents: Array = []  # [the prop, blows, seconds until that changes, seconds until the next puff]
var _own := Config.of("look")


func setup(view: LevelView) -> void:
	_view = view
	_cloud = _pile(PUFFS, preload("res://shaders/smoke.gdshader"))
	_line = _pile(STREAKS, preload("res://shaders/streak.gdshader"))
	for p: Dictionary in view.level.props:
		if p["what"] == "steam":
			_vents.append([p, false, randf_range(0.0, float(p["off"])), 0.0])


func _pile(most: int, shader: Shader) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.use_colors = true
	m.mesh = QuadMesh.new()
	m.instance_count = most
	m.visible_instance_count = 0
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("tex", preload("res://assets/sprites/smoke.png"))
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-10, -40, -10), Vector3(_view.level.w + 20, 80, _view.level.h + 20))
	add_child(node)
	return m


func count() -> int:
	return _puffs.size() + _streaks.size() + _arcs.size()


## `tone`: its own colour; `shine`: light of its own while it is young, a fire under it.
func puff(at: Vector3, v: Vector3, seconds: float, small: float, big: float, thick: float, tone := GREY, shine := Color.BLACK) -> void:
	if _puffs.size() >= PUFFS:
		_puffs.pop_front()
	var light := _view.lamps.sum(at, _view.time) * 0.6 + shine
	_puffs.append([at, v, 0.0, seconds, small, big, thick * float(_own["smoke"]), Color(light.r * tone.r, light.g * tone.g, light.b * tone.b),
			randi() % 4, randf() * TAU, randf_range(-0.5, 0.5)])


## A shot that is seen on its way from `from` to `to`.
func streak(from: Vector3, to: Vector3, long: float, color: Color) -> void:
	var way := to - from
	if _streaks.size() >= STREAKS or way.length() < 1.5:
		return
	_streaks.append([from, way.normalized(), way.length(), randf() * 2.0, long, color])


## A lightning from `from` to `to`: one thick line and two thin ones that part from it.
func lightning(from: Vector3, to: Vector3) -> void:
	var way := to - from
	var n := clampi(int(way.length() / 1.3), 3, 16)
	var side := way.cross(Vector3.UP).normalized()
	var up := side.cross(way).normalized()
	for k in 3:
		var points: Array[Vector3] = [from]
		var last := n if k == 0 else randi_range(2, n)
		for i in range(1, last + 1):
			var wide := (0.0 if i == n else (0.09 if k == 0 else 0.22)) * minf(1.0, i / 2.0)
			points.append(from + way * i / n + side * randf_range(-wide, wide) + up * randf_range(-wide, wide))
		_arcs.append([points, 0.0, 0.075 if k == 0 else 0.03])
	while _arcs.size() > 6:
		_arcs.pop_front()


## The cloud of a blast rolls out and rises.
func roll(at: Vector3, reach: float) -> void:
	for i in 8:
		var way := Vector3(randf_range(-1, 1), randf_range(-0.1, 0.9), randf_range(-1, 1)).normalized()
		puff(at + way * reach * 0.12, way * reach * randf_range(0.6, 1.3) + Vector3(0, 0.7, 0), randf_range(1.0, 2.1), reach * 0.2, reach * randf_range(0.5, 0.75), 0.6,
				SOOT, Color(1.6, 0.6, 0.15))


func tick(dt: float) -> void:
	for v: Array in _vents:
		_blow(v, dt)
	for p: Array in _puffs:
		p[2] += dt
		p[1] = p[1] * exp(-2.4 * dt) + Vector3(0, 0.5 * dt, 0)
		p[0] += p[1] * dt
		p[9] += p[10] * dt
	_puffs = _puffs.filter(func(p: Array) -> bool: return p[2] < p[3])
	for i in _puffs.size():
		var p: Array = _puffs[i]
		var k: float = p[2] / p[3]
		var size := lerpf(p[4], p[5], 1.0 - (1.0 - k) * (1.0 - k))
		_cloud.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * size), p[0]))
		_cloud.set_instance_custom_data(i, Color(p[8], float(p[6]) * minf(1.0, k * 9.0 + 0.3) * (1.0 - k), p[9]))
		_cloud.set_instance_color(i, p[7])
	_cloud.visible_instance_count = _puffs.size()
	for s: Array in _streaks:
		s[3] += SPEED * dt
	_streaks = _streaks.filter(func(s: Array) -> bool: return s[3] - float(s[4]) < s[2])
	for i in _streaks.size():
		var s: Array = _streaks[i]
		var head := minf(s[3], s[2])
		var tail := maxf(0.0, float(s[3]) - float(s[4]))
		var way: Vector3 = s[1] * maxf(0.05, head - tail)
		_line.set_instance_transform(i, Transform3D(Basis(way, Vector3(0, 0.022, 0), Vector3.BACK), s[0] + s[1] * (head + tail) / 2.0))
		_line.set_instance_color(i, s[5])
		_line.set_instance_custom_data(i, Color(0, 0, 0))
	var n := _streaks.size()
	for a: Array in _arcs:
		a[1] += dt
		var left := 1.0 - float(a[1]) / ARC
		var points: Array[Vector3] = a[0]
		for i in points.size() - 1:
			if n >= STREAKS or left <= 0.0:
				break
			var way := points[i + 1] - points[i]
			_line.set_instance_transform(n, Transform3D(Basis(way, Vector3(0, float(a[2]) * (0.4 + 0.6 * left), 0), Vector3.BACK), (points[i] + points[i + 1]) / 2.0))
			_line.set_instance_color(n, Color(0.5, 2.6, 3.4) * left * randf_range(0.6, 1.2))
			_line.set_instance_custom_data(n, Color(1, 0, 0))
			n += 1
	_arcs = _arcs.filter(func(a: Array) -> bool: return a[1] < ARC)
	_line.visible_instance_count = n


## Steam comes in gusts: `on` seconds of it, then `off` without.
func _blow(v: Array, dt: float) -> void:
	var p: Dictionary = v[0]
	v[2] -= dt
	if v[2] <= 0.0:
		v[1] = not v[1]
		v[2] = float(p["on" if v[1] else "off"]) * randf_range(0.7, 1.4)
	v[3] -= dt
	if v[1] and v[3] <= 0.0:
		v[3] = 0.07
		var at := Vector3(p["at"][0], p["at"][1], p["at"][2])
		var way := Vector3(p["way"][0], p["way"][1], p["way"][2]).normalized()
		puff(at, (way + Vector3(randf_range(-0.1, 0.1), randf_range(-0.1, 0.1), randf_range(-0.1, 0.1))) * float(p.get("power", 3.0)), 0.9, 0.12, 1.0, 0.45, STEAM)
