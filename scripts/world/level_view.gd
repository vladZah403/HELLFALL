class_name LevelView
extends Node3D
## The level as meshes: one for everything that stays, one for each lift and door.

const WALL_DIRS: Array[Vector2i] = [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
const SHADE: Array[float] = [0.86, 1.0, 0.86, 1.0]  # walls along x a little darker: corners read better
const M_PER_TEX := 2.0
const MAX_FLASHES := 4

var level: Level
var time := 0.0
var _mats := {}  # texture name -> ShaderMaterial
var _moving := {}  # Mover -> MeshInstance3D
var _still: MeshInstance3D
var _lights: Image
var _lights_tex: ImageTexture
var _flashes: Array = []  # [position, radius, colour, life, full life]
var _muzzle := 0.0


func setup(l: Level) -> void:
	level = l
	_lights = Image.create(Level.MAX_REGIONS, 1, false, Image.FORMAT_RGBA8)
	_lights_tex = ImageTexture.create_from_image(_lights)
	_still = _add(_still_faces())
	for m in level.movers:
		_moving[m] = _add(_mover_faces(m))
	_update_lights()


## The walls look different now: a switch was pressed.
func rebuild() -> void:
	_still.mesh = _mesh(_still_faces())


func _still_faces() -> Dictionary:
	var faces := {}
	for c in level.w * level.h:
		if level.region[c] >= 0 and not _mover(c):
			_flat(faces, c)
			for d in 4:
				var n := _next(c, d)
				if n < 0 or not _mover(n):
					_wall(faces, c, n, d)
	return faces


func _process(dt: float) -> void:
	time += dt
	for m in level.movers:
		if m.moved:
			(_moving[m] as MeshInstance3D).mesh = _mesh(_mover_faces(m))
	_muzzle = move_toward(_muzzle, 0.0, dt * 7.0)
	for f: Array in _flashes:
		f[3] -= dt
	_flashes = _flashes.filter(func(f: Array) -> bool: return f[3] > 0)
	_update_lights()


## A shot lights everything near the player for a moment.
func muzzle_flash(power: float) -> void:
	_muzzle = maxf(_muzzle, power)


func flash(at: Vector3, radius: float, color: Color, life: float) -> void:
	_flashes.append([at, radius, color, life, life])
	if _flashes.size() > MAX_FLASHES:
		_flashes.pop_front()


## Light for a sprite that stands at `p`.
func light_at(p: Vector3) -> Color:
	var l := level.light_at(p, time)
	for f: Array in _flashes:
		var k := maxf(0.0, 1.0 - p.distance_to(f[0]) / float(f[1])) * float(f[3]) / float(f[4])
		l += (f[2] as Color) * k
	return l


func muzzle() -> float:
	return _muzzle


func _update_lights() -> void:
	for i in level.regions.size():
		var c := level.light_of(level.regions[i], time) * 0.5  # 0..2 kept in 0..1
		_lights.set_pixel(i, 0, Color(minf(c.r, 1), minf(c.g, 1), minf(c.b, 1)))
	_lights_tex.update(_lights)
	var at := PackedVector4Array()
	var color := PackedVector3Array()
	for i in MAX_FLASHES:
		if i < _flashes.size():
			var f: Array = _flashes[i]
			var p: Vector3 = f[0]
			var k := float(f[3]) / float(f[4])
			var c: Color = f[2]
			at.append(Vector4(p.x, p.y, p.z, f[1]))
			color.append(Vector3(c.r, c.g, c.b) * k)
		else:
			at.append(Vector4(0, 0, 0, 0.001))
			color.append(Vector3.ZERO)
	for m: ShaderMaterial in _mats.values():
		m.set_shader_parameter("muzzle", _muzzle)
		m.set_shader_parameter("flash_at", at)
		m.set_shader_parameter("flash_color", color)


# ---------- building ----------

func _mover(c: int) -> bool:
	return level.region[c] >= 0 and level.regions[level.region[c]].mover != null


func _next(c: int, d: int) -> int:
	var x := c % level.w + WALL_DIRS[d].x
	var z := c / level.w + WALL_DIRS[d].y
	return z * level.w + x if x >= 0 and z >= 0 and x < level.w and z < level.h else -1


func _mover_faces(m: Level.Mover) -> Dictionary:
	var faces := {}
	for c in level.regions[m.region].cells:
		_flat(faces, c)
		for d in 4:
			var n := _next(c, d)
			_wall(faces, c, n, d)
			if n >= 0 and level.region[n] >= 0 and level.region[n] != m.region:
				_wall(faces, n, c, (d + 2) % 4)
	return faces


func _tex(c: int, part: String, or_else: String) -> String:
	return level.legend[level.kind[c]].get(part, or_else)


func _flat(faces: Dictionary, c: int) -> void:
	var x := float(c % level.w)
	var z := float(c / level.w)
	var y := level.floor_h[c]
	var top := level.ceil_h[c]
	var r := level.region[c]
	var sq := [Vector2(x, z), Vector2(x + 1, z), Vector2(x + 1, z + 1), Vector2(x, z + 1)]
	var fl: Array[Vector3] = []
	var ce: Array[Vector3] = []
	var uv: Array[Vector2] = []
	for p: Vector2 in sq:
		fl.append(Vector3(p.x, y, p.y))
		ce.append(Vector3(p.x, top, p.y))
		uv.append(p / M_PER_TEX)
	_quad(faces, _tex(c, "floor_tex", "floor_slab"), fl, uv, r, 1.0)
	_quad(faces, _tex(c, "ceil_tex", "ceil_panel"), ce, uv, r, 1.0)


## What is seen of the border between open cell `c` and its neighbour `n` from inside `c`.
func _wall(faces: Dictionary, c: int, n: int, d: int) -> void:
	var lo := level.floor_h[c]
	var hi := level.ceil_h[c]
	if hi - lo < 0.001:
		return
	var wall := _tex(c, "wall", "wall_block")
	if n < 0 or level.region[n] < 0:
		if n >= 0:
			wall = _tex(n, "wall", wall)  # a wall letter with its own look
		_strip(faces, wall, c, d, lo, hi, lo if n >= 0 and level.legend[level.kind[n]].has("switch") else 0.0)
		return
	var fl := level.floor_h[n]
	var ce := level.ceil_h[n]
	var m := level.regions[level.region[n]].mover
	if fl > lo:
		var peg := fl if m and not m.door else 0.0  # the side of a lift moves with it
		_strip(faces, _tex(n, "riser", wall), c, d, lo, minf(fl, hi), peg)
	if ce < hi:
		var from := maxf(ce, lo)
		if m and m.door:  # one picture for the whole door, the wall goes on above it
			var top := minf(m.far, hi)
			_strip(faces, _tex(n, "header", wall), c, d, from, top, ce, _edge(m.region, d), m.far - m.home)
			_strip(faces, _tex(n, "header", wall) if m.secret or m.trap != "" else wall, c, d, maxf(top, lo), hi, 0.0)
		else:
			_strip(faces, _tex(n, "header", wall), c, d, from, hi, 0.0)


## Where a door begins along its wall: its picture starts there, not at a whole metre of the map.
func _edge(r: int, d: int) -> float:
	var least := INF
	for c in level.regions[r].cells:
		least = minf(least, float(c % level.w if d % 2 == 0 else c / level.w))
	return least


func _strip(faces: Dictionary, tex: String, c: int, d: int, y0: float, y1: float, peg: float, from := 0.0, tall := M_PER_TEX) -> void:
	if y1 - y0 < 0.001:
		return
	var x := float(c % level.w)
	var z := float(c / level.w)
	var a := Vector2(x, z)
	var b := Vector2(x + 1, z)
	match d:
		1:
			a = Vector2(x + 1, z)
			b = Vector2(x + 1, z + 1)
		2:
			a = Vector2(x + 1, z + 1)
			b = Vector2(x, z + 1)
		3:
			a = Vector2(x, z + 1)
			b = Vector2(x, z)
	var ua := (a.x if d % 2 == 0 else a.y) - from
	var ub := (b.x if d % 2 == 0 else b.y) - from
	if d >= 2:  # so that pictures on the wall are not mirrored
		ua = -ua
		ub = -ub
	var t0 := (peg - y0) / tall
	var t1 := (peg - y1) / tall
	var at: Array[Vector3] = [Vector3(a.x, y1, a.y), Vector3(b.x, y1, b.y), Vector3(b.x, y0, b.y), Vector3(a.x, y0, a.y)]
	var uv: Array[Vector2] = [Vector2(ua / M_PER_TEX, t1), Vector2(ub / M_PER_TEX, t1),
			Vector2(ub / M_PER_TEX, t0), Vector2(ua / M_PER_TEX, t0)]
	_quad(faces, tex, at, uv, level.region[c], SHADE[d])


func _quad(faces: Dictionary, tex: String, at: Array[Vector3], uv: Array[Vector2], r: int, shade: float) -> void:
	if not faces.has(tex):
		faces[tex] = [PackedVector3Array(), PackedVector2Array(), PackedVector2Array()]
	var f: Array = faces[tex]
	for i: int in [0, 1, 2, 0, 2, 3]:
		f[0].append(at[i])
		f[1].append(uv[i])
		f[2].append(Vector2(r, shade))


func _mesh(faces: Dictionary) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for tex: String in faces:
		var f: Array = faces[tex]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = f[0]
		arrays[Mesh.ARRAY_TEX_UV] = f[1]
		arrays[Mesh.ARRAY_TEX_UV2] = f[2]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(mesh.get_surface_count() - 1, _material(tex))
	return mesh


func _add(faces: Dictionary) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = _mesh(faces)
	add_child(node)
	return node


func _material(tex: String) -> ShaderMaterial:
	if not _mats.has(tex):
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/world.gdshader")
		m.set_shader_parameter("tex", load("res://assets/textures/%s.png" % tex))
		m.set_shader_parameter("lights", _lights_tex)
		m.set_shader_parameter("glow", {"ceil_lamp": 1.0, "acid": 0.75, "wall_tech": 0.45, "exit_pad": 1.0,
				"wall_door_red": 0.6, "wall_door_blue": 0.6,
				"wall_lab_dark": 0.7, "wall_cryo": 0.5, "wall_rack": 0.7, "wall_switch": 0.8, "wall_switch_on": 0.8,
				"wall_basalt": 0.9, "wall_furnace": 1.0, "ceil_lab_lamp": 1.0, "coolant": 0.6, "slag": 1.0}.get(tex, 0.0))
		m.set_shader_parameter("flow", 1.0 if tex in ["acid", "coolant", "slag"] else 0.0)
		_mats[tex] = m
	return _mats[tex]
