class_name Vision
extends Node3D
## What he sees while he lies on the floor, the cyrite in him (after Vlad's draft): down a vessel, the blue overtakes him with its
## blades, then the heart, which turns blue, grows spikes and threads, stands still, and beats once more.

const LONG := 14.6
const HEART := 6.0  # seconds: he is out of the vessel
const TURNS := 8.3  # the blue has reached it
const STILL := 12.7
const LAST := 13.8
const BEATS := [0.5, 1.6, 2.7, 3.7, 4.6, 5.4, 6.7, 7.6, 8.5, 9.3, 10.0, 10.6, 11.15, 11.65, 12.1, 12.45, LAST]
const INLET := Vector3(-1.62, 1.9, 0.22)  # of assets/scenes/heart.glb
const WIDE := 1.7  # half of the vessel, metres
const SIDES := 11
const RING := 0.55
const LENGTH := 70.0
const SPEED := 7.0

var _wall: ShaderMaterial
var _heart: ShaderMaterial
var _cords: ShaderMaterial
var _threads: ShaderMaterial
var _tube: Node3D
var _body: Node3D
var _cells: MultiMesh
var _blades: MultiMesh
var _floating: MultiMesh
var _coming: MultiMesh
var _spikes: MultiMesh
var _cell_at: Array = []
var _blade_at: Array = []
var _float_at: Array = []
var _spike_at: Array = []
var _dice := RandomNumberGenerator.new()


func _init() -> void:
	_dice.seed = 7
	_tube = Node3D.new()
	add_child(_tube)
	_body = Node3D.new()
	add_child(_body)
	_vessel()
	_beating()
	var sky := SphereMesh.new()  # dark flesh all round
	sky.radius = 13.0
	sky.height = 26.0
	sky.radial_segments = 14
	sky.rings = 8
	sky.flip_faces = true
	_show(sky, _paint({"shine": 0.25, "far": 60.0, "full": Color(0.17, 0.008, 0.02), "deep": Color(0.05, 0.001, 0.006)}), _body, false)


static func _way(s: float) -> Vector3:
	return Vector3(sin(s * 0.16) * 1.5 + sin(s * 0.07 + 1.0) * 2.0, cos(s * 0.13) * 1.1 + sin(s * 0.05) * 1.6, -s)


func _paint(values := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/vision.gdshader")
	for k: String in values:
		m.set_shader_parameter(k, values[k])
	return m


func _line() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/beast_line.gdshader")
	return m


func _show(mesh: Mesh, mat: Material, under: Node3D, lined := true) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = mat
	n.custom_aabb = AABB(Vector3(-90, -90, -90), Vector3(180, 180, 180))
	under.add_child(n)
	if lined:
		var o := MeshInstance3D.new()
		o.mesh = mesh
		o.material_override = _line()
		o.custom_aabb = n.custom_aabb
		n.add_child(o)
	return n


func _many(mesh: Mesh, count: int, mat: Material, under: Node3D) -> MultiMesh:
	var all := MultiMesh.new()
	all.transform_format = MultiMesh.TRANSFORM_3D
	all.mesh = mesh
	all.instance_count = count
	for m: Material in [mat, _line()]:
		var n := MultiMeshInstance3D.new()
		n.multimesh = all
		n.material_override = m
		n.custom_aabb = AABB(Vector3(-90, -90, -90), Vector3(180, 180, 180))
		under.add_child(n)
	for i in count:
		all.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 0.0001), Vector3(0, -80, 0)))
	return all


## Rings of points, closed at both ends where a ring is small. One corner for all faces that meet there: the line needs that.
static func _lathe(rings: Array, sides: int) -> ArrayMesh:  # rings: [height, radius]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for r: Array in rings:
		for i in sides:
			var a := TAU * i / sides
			st.add_vertex(Vector3(cos(a) * r[1], r[0], sin(a) * r[1]))
	for j in rings.size() - 1:
		for i in sides:
			var a := j * sides + i
			var b := j * sides + (i + 1) % sides
			for v: int in [a, b, a + sides, b, b + sides, a + sides]:
				st.add_index(v)
	st.generate_normals()
	return st.commit()


static func _cell_mesh() -> ArrayMesh:  # a red blood cell: a disc, hollow in the middle of both sides
	return _lathe([[-0.03, 0.001], [-0.06, 0.13], [-0.13, 0.26], [-0.07, 0.4], [0.07, 0.4], [0.13, 0.26], [0.06, 0.13], [0.03, 0.001]], 9)


static func _blade_mesh() -> ArrayMesh:
	return _lathe([[-0.5, 0.001], [-0.2, 0.1], [0.12, 0.085], [1.0, 0.001]], 5)


func _vessel() -> void:
	_wall = _paint({"along": 1.0, "seams": 1.0, "ragged": 1.3, "far": 24.0, "shine": 0.42, "full": Color(0.62, 0.03, 0.025), "deep": Color(0.07, 0.002, 0.004), "full_blue": Color(0.025, 0.16, 0.66)})
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings := int(LENGTH / RING)
	for j in rings + 1:
		var s := j * RING - 4.0
		for i in SIDES + 1:
			var a := TAU * i / SIDES
			var wide := WIDE * (1.0 + 0.07 * sin(s * 1.7 + 3.0 * a) + 0.08 * sin(s * 0.6))
			var out := Vector3(cos(a), sin(a), 0)
			st.set_normal(-out)
			st.set_uv(Vector2(i, j * 0.34))
			st.add_vertex(_way(s) + out * wide)
	for j in rings:
		for i in SIDES:
			var a := j * (SIDES + 1) + i
			var b := a + SIDES + 1
			for v: int in [a, a + 1, b, a + 1, b + 1, b]:
				st.add_index(v)
	_show(st.commit(), _wall, _tube, false)
	_wall.shader = _wall.shader.duplicate()
	_wall.shader.code = _wall.shader.code.replace("cull_back", "cull_disabled")
	var red := _paint({"along": 1.0, "ragged": 0.6, "far": 26.0, "full": Color(0.95, 0.09, 0.05), "deep": Color(0.2, 0.01, 0.01), "full_blue": Color(0.33, 0.28, 0.75), "deep_blue": Color(0.05, 0.03, 0.2)})
	_wall.set_meta("cells", red)
	_cells = _many(_cell_mesh(), 120, red, _tube)
	for i in 120:
		var a := _dice.randf() * TAU
		_cell_at.append([_dice.randf_range(2.0, 62.0), Vector3(cos(a), sin(a), 0) * _dice.randf_range(0.7, 1.3), Basis.from_euler(Vector3(_dice.randf(), _dice.randf(), _dice.randf()) * TAU),
			Vector3(_dice.randf() - 0.5, _dice.randf() - 0.5, _dice.randf() - 0.5).normalized(), _dice.randf_range(0.5, 0.95), _dice.randf_range(1.0, 2.6)])
	_blades = _many(_blade_mesh(), 150, _paint({"spread": 9999.0, "ragged": 0.0, "far": 30.0, "full_blue": Color(0.45, 0.88, 1.0), "deep_blue": Color(0.02, 0.14, 0.6)}), _tube)
	for i in 150:
		var a := _dice.randf() * TAU
		var on_wall := i % 3 == 0
		var far := _dice.randf_range(0.5, 1.3) if not on_wall else WIDE * 0.98
		_blade_at.append([_dice.randf_range(-3.0, 26.0) if not on_wall else _dice.randf_range(14.0, 62.0), Vector3(cos(a), sin(a), 0) * far, _dice.randf_range(0.5, 1.5), _dice.randf_range(9.0, 14.0), on_wall, _dice.randf_range(-0.12, 0.12)])


func _beating() -> void:
	var glb: Node = (load("res://assets/scenes/heart.glb") as PackedScene).instantiate()
	var paints := {
		"heart": {"full": Color(0.72, 0.05, 0.03), "deep": Color(0.09, 0.002, 0.005), "full_blue": Color(0.03, 0.2, 0.72)},
		"veins": {"full": Color(0.2, 0.006, 0.01), "deep": Color(0.05, 0.0, 0.002), "full_blue": Color(0.5, 0.95, 1.0), "deep_blue": Color(0.1, 0.5, 1.0)},
	}
	var corners := PackedVector3Array()
	var normals := PackedVector3Array()
	for n: MeshInstance3D in glb.find_children("*", "MeshInstance3D", true, false):
		var which := "heart" if n.name.begins_with("heart") else "veins"
		var m := _paint(paints[which])
		m.set_shader_parameter("ragged", 0.28)
		m.set_shader_parameter("far", 22.0)
		var one := Solid._joined(n.mesh)
		_show(one, m, _body, which == "heart")
		if which == "heart":
			_heart = m
			corners = one.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			normals = one.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
		else:
			_cords = m
	glb.free()
	var red := _paint({"far": 24.0, "full": Color(0.7, 0.05, 0.03), "deep": Color(0.1, 0.004, 0.006)})
	_floating = _many(_cell_mesh(), 70, red, _body)
	for i in 70:
		var a := _dice.randf() * TAU
		_float_at.append([Vector3(cos(a) * _dice.randf_range(3.0, 8.0), _dice.randf_range(-4.0, 4.0), -absf(sin(a)) * _dice.randf_range(1.5, 8.0) + 1.5), Basis.from_euler(Vector3(_dice.randf(), _dice.randf(), _dice.randf()) * TAU), _dice.randf_range(0.25, 0.6)])
	var ice := _paint({"spread": 9999.0, "ragged": 0.0, "far": 24.0, "full_blue": Color(0.5, 0.92, 1.0), "deep_blue": Color(0.02, 0.16, 0.7)})
	_coming = _many(_blade_mesh(), 26, ice, _body)
	_spikes = _many(_blade_mesh(), 44, ice, _body)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var tries := 0
	while _spike_at.size() < 44 and tries < 4000:
		tries += 1
		var i := _dice.randi() % corners.size()
		var p := corners[i]
		var n := normals[i]
		if p.y > 1.2 or n.dot(Vector3(0, 0, 1)) < -0.3 or _spike_at.any(func(s: Array) -> bool: return s[0].distance_to(p) < 0.3):
			continue
		_spike_at.append([p, (n + Vector3(_dice.randf() - 0.5, _dice.randf() - 0.5, _dice.randf() - 0.5) * 0.7).normalized(), _dice.randf_range(0.3, 0.6) * (1.7 if _spike_at.size() % 5 == 0 else 1.0)])
	for i in 15:
		var k := _dice.randi() % corners.size()
		var n := normals[k]
		n.z *= 0.45
		_thread(st, corners[k], n.normalized(), 0.0, 0.05, 0)
	_threads = _paint({"spread": 9999.0, "ragged": 0.0, "far": 22.0, "full_blue": Color(0.12, 0.62, 1.0), "deep_blue": Color(0.01, 0.1, 0.5), "grown": -1.0})
	st.generate_normals()
	_show(st.commit(), _threads, _body, false)


## A thread of cyrite: short straight bits, each a little thinner, that part now and then.
func _thread(st: SurfaceTool, at: Vector3, way: Vector3, gone: float, wide: float, depth: int) -> void:
	for i in _dice.randi_range(3, 6):
		var to := at + way * _dice.randf_range(0.2, 0.42)
		var x := way.cross(Vector3(0.3, 0.9, 0.2)).normalized()
		var y := way.cross(x).normalized()
		var next := gone + at.distance_to(to)
		var thin := wide * 0.84
		for k in 4:
			var a := TAU * k / 4
			var b := TAU * (k + 1) / 4
			var u := x * cos(a) + y * sin(a)
			var v := x * cos(b) + y * sin(b)
			for c: Array in [[at + u * wide, gone], [at + v * wide, gone], [to + u * thin, next], [at + v * wide, gone], [to + v * thin, next], [to + u * thin, next]]:
				st.set_uv(Vector2(c[1], 0))
				st.add_vertex(c[0])
		if depth < 2 and _dice.randf() < 0.55:
			var side := (way + (x * (_dice.randf() - 0.5) + y * (_dice.randf() - 0.5)) * 2.4).normalized()
			_thread(st, to, side, next, thin * 0.75, depth + 1)
		way = (way + (x * (_dice.randf() - 0.5) + y * (_dice.randf() - 0.5)) * 0.9 + Vector3(0, -0.05, 0)).normalized()
		at = to
		gone = next
		wide = thin


static func _pulse(t: float) -> float:  # two knocks, as a heart has
	var all := 0.0
	for b: float in BEATS:
		var s := t - b
		if s > 0.0 and s < 0.7:
			all += exp(-pow((s - 0.07) * 17.0, 2.0)) + 0.6 * exp(-pow((s - 0.27) * 15.0, 2.0))
	return all


## `t`: seconds since it began.
func show_at(t: float) -> void:
	var p := global_position
	var knock := _pulse(t)
	_tube.visible = t < HEART
	_body.visible = not _tube.visible
	if _tube.visible:
		var here := _along(t)
		var front := -6.0 + 2.0 * t if t < 2.0 else -2.0 + (t - 2.0) * 18.0
		for m: ShaderMaterial in [_wall, _wall.get_meta("cells")]:
			m.set_shader_parameter("from", p)
			m.set_shader_parameter("spread", front)
			m.set_shader_parameter("swell", 0.0)
		_wall.set_shader_parameter("wave", here + fmod(t, 1.1) * 26.0 - 4.0)
		_wall.set_shader_parameter("swell", 0.38)
		for i in _cell_at.size():
			var c: Array = _cell_at[i]
			var s: float = c[0] + t * c[5]
			_cells.set_instance_transform(i, Transform3D((Basis(c[3], t * c[5] * 0.7) * c[2] as Basis).scaled(Vector3.ONE * c[4]), _way(s) + c[1]))
		for i in _blade_at.size():
			var c: Array = _blade_at[i]
			var s: float = c[0] if c[4] else c[0] - 24.0 + maxf(0.0, t - 1.5) * c[3]
			var ahead := (_way(s + 0.5) - _way(s)).normalized()
			var size: float = c[2]
			var up := ahead
			if c[4]:  # it grows out of the wall when the blue is there
				size *= 1.3 * smoothstep(0.0, 6.0, front - s)
				up = (-(c[1] as Vector3).normalized() + ahead * 0.5).normalized()
			_blades.set_instance_transform(i, Transform3D(_upright(up, c[5] * 9.0 + t * (0.0 if c[4] else 2.0)).scaled(Vector3.ONE * maxf(size, 0.0001)), _way(s) + c[1]))
		return
	var u := t - HEART
	var spread := maxf(0.0, t - TURNS) * 1.25 + 0.7 * smoothstep(TURNS, TURNS + 3.0, t) if t > TURNS else -1.0
	for m: ShaderMaterial in [_heart, _cords]:
		m.set_shader_parameter("from", p + INLET)
		m.set_shader_parameter("spread", spread)
		m.set_shader_parameter("beat", -0.055 * knock)
	for i in _float_at.size():
		var c: Array = _float_at[i]
		var stands := minf(t, STILL)
		_floating.set_instance_transform(i, Transform3D((Basis(Vector3(0.3, 0.8, 0.5).normalized(), stands * 0.8 + i) * c[1] as Basis).scaled(Vector3.ONE * c[2]), c[0] + Vector3(sin(stands * 0.5 + i) * 0.3, stands * 0.12, 0)))
	for i in _coming.instance_count:  # in a row into the vessel
		var s := (u - 0.7 - i * 0.12) / 1.7
		var a := Vector3(-6.5, 4.4, 2.6) + Vector3(sin(i * 2.4), cos(i * 1.7), sin(i * 3.1)) * 0.5
		var there := a.lerp(INLET, clampf(s, 0.0, 1.0))
		_coming.set_instance_transform(i, Transform3D(_upright((INLET - a).normalized(), i).scaled(Vector3.ONE * (0.42 if s > 0.0 and s < 1.0 else 0.0001)), there))
	var by := 1.0 - 0.055 * knock
	for i in _spike_at.size():
		var c: Array = _spike_at[i]
		var since: float = spread - (c[0] as Vector3).distance_to(INLET) - 0.35
		var grown := smoothstep(0.0, 0.9, since)
		grown *= 1.0 + 0.35 * smoothstep(LAST, LAST + 0.12, t)
		_spikes.set_instance_transform(i, Transform3D(_upright(c[1], i).scaled(Vector3(1.9, 1.0, 1.9) * maxf(c[2] * grown, 0.0001)), (c[0] as Vector3) * by + (c[1] as Vector3) * 0.25 * c[2] * grown))
	_threads.set_shader_parameter("grown", maxf(0.0, minf(t, STILL) - TURNS - 1.7) * 1.5 + 1.2 * smoothstep(LAST, LAST + 0.2, t) if t > TURNS + 1.7 else -1.0)


static func _upright(up: Vector3, turn: float) -> Basis:
	var x := up.cross(Vector3(0.21, 0.13, 0.97)).normalized()
	return Basis(x, up, x.cross(up)) * Basis(Vector3.UP, turn)


static func _along(t: float) -> float:
	return SPEED * t + 0.5 * sin(t * 5.7)


## From where he sees it.
func place(camera: Camera3D, t: float) -> void:
	if t < HEART:
		var s := _along(t)
		var here := _way(s)
		camera.look_at_from_position(global_position + here, global_position + _way(s + 4.0), Vector3(sin(t * 0.7) * 0.5, 1, 0).normalized())
		camera.fov = 78.0 - 3.0 * _pulse(t)
		return
	var u := clampf((t - HEART) / (STILL - HEART), 0.0, 1.0)
	var near := lerpf(9.0, 4.5, 1.0 - pow(1.0 - u, 2.4)) - 0.9 * smoothstep(LAST, LAST + 0.7, t)
	var a := lerpf(0.5, -0.16, u)
	var mid := Vector3(-0.1, 0.12, 0)
	camera.look_at_from_position(global_position + mid + Vector3(sin(a) * near, 0.35, cos(a) * near), global_position + mid, Vector3(0.06 * sin(t * 0.8), 1, 0).normalized())
	camera.fov = 50.0


## How bright all of it is: dark between the vessel and the heart, a flash at the last beat.
static func dark(t: float) -> float:
	return maxf(maxf(1.0 - smoothstep(0.0, 0.7, t), smoothstep(HEART - 0.3, HEART - 0.05, t) * (1.0 - smoothstep(HEART, HEART + 0.6, t))), smoothstep(LAST + 0.35, LONG - 0.1, t))
