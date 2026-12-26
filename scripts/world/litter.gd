class_name Litter
extends Node3D
## What a fight leaves behind: holes, blood and soot on the walls, cartridge
## cases and pieces that fly and fall; also the shadows under everything that
## stands. The shadows are one mesh, the pieces one for every kind, however much there is; every
## mark is one of its own, for the lamps.

signal fell(kind: int, at: Vector3)

enum { HOLE, HOLE2, SPLAT, SPLAT2, SPLAT3, POOL, SOOT, SHADOW, CASE, SHELL, MEAT, MEAT2, BONE, EMBER, SCRAP, DROP,
		DRAG, HAND, STEPS }

const MARKS := 600
const BITS := 520
const SHADOWS := 96
const RUNS := 160  # threads of blood on the walls
const NEAR := 24.0  # shadows farther away are not drawn
const PULL := 17.0

static var blood := 2  # of a fight: 2 all of it, 1 little, 0 none; what lay there before stays

var level: Level
var _ready_made := false

var _view: LevelView
var _marks: Array[MeshInstance3D] = []
var _next_mark := 0
var _grows: Array = []  # pools that spread: [mark, its whole basis, seconds, of how many]
var _runs: Array[MeshInstance3D] = []
var _next_run := 0
var _flows: Array = []  # those that still run: [thread, seconds, of how many]
var _drips: Array = []  # [where on the ceiling, seconds until the next drop, drops left]
var _marked := 0
var _shadows: MultiMesh
var _pieces: Array[MultiMesh] = []  # one for every kind, from CASE on
var _dice := RandomNumberGenerator.new()  # its own: what only looks different must not change the fight
var _bits: Array = []  # [where, velocity, seconds left, frame, size, glow, lies still, its light, seconds until that is looked up again, turned about which axis, how far, how fast]


func setup(view: LevelView) -> void:
	level = view.level
	_view = view
	_shadows = _pile(SHADOWS, _look(preload("res://shaders/shadow.gdshader")))
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/bit.gdshader")
	paint.set_shader_parameter("tex", preload("res://assets/things/bits.png"))
	for one: Mesh in Solid.kept("bits"):
		_pieces.append(_pile(BITS, paint, one))
	var flat := _look(preload("res://shaders/mark.gdshader"))
	flat.set_shader_parameter("faint", view.faint_map())
	var square := QuadMesh.new()
	var old := level.props.filter(func(p: Dictionary) -> bool: return p["what"] == "stain")
	for i in MARKS + old.size():
		var node := MeshInstance3D.new()
		node.mesh = square
		node.material_override = flat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visible = false
		add_child(node)
		_marks.append(node)
	var wet := ShaderMaterial.new()
	wet.shader = preload("res://shaders/run.gdshader")
	wet.set_shader_parameter("faint", view.faint_map())
	var strip := QuadMesh.new()
	strip.size = Vector2(0.14, 1.0)
	strip.center_offset = Vector3(0, -0.5, 0)
	for i in RUNS:
		var node := MeshInstance3D.new()
		node.mesh = strip
		node.material_override = wet
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visible = false
		add_child(node)
		_runs.append(node)
	for p: Dictionary in old:  # what was there before the player came
		var out: Array = p.get("out", [0, 1, 0])
		mark(int(p["frame"]), Vector3(p["at"][0], p["at"][1], p["at"][2]), Vector3(out[0], out[1], out[2]), p["size"], 1.0, deg_to_rad(float(p["turn"])) if p.has("turn") else randf() * TAU)
	for p: Dictionary in level.props:
		if p["what"] == "words":
			write(p, flat)
	_ready_made = true
	for i in old.size():  # these are not used again
		_marks.pop_front()
	_next_mark = 0
	_marked = 0


func _look(shader: Shader) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("tex", preload("res://assets/sprites/litter.png"))
	return m


func _pile(most: int, mat: Material, body: Mesh = QuadMesh.new()) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.use_colors = true
	m.mesh = body
	m.instance_count = most
	m.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-10, -40, -10), Vector3(level.w + 20, 80, level.h + 20))
	add_child(node)
	return m


# ---------- marks ----------

func marks() -> int:
	return _marked


## A mark on the surface at `at`; made smaller or left out where it would stick out over an edge.
func mark(frame: int, at: Vector3, normal: Vector3, size: float, opaque := 1.0, turn := randf() * TAU) -> bool:
	if _ready_made and blood < 2 and frame in [SPLAT, SPLAT2, SPLAT3, POOL, DRAG, HAND, STEPS]:
		if blood == 0 or (frame != POOL and randf() < 0.6):
			return false
		size *= 0.6
	var side := Vector3.UP.cross(normal) if absf(normal.y) < 0.5 else Vector3.RIGHT
	side = side.rotated(normal, turn)
	var up := normal.cross(side)
	for attempt in 3:
		if _fits(at, normal, side * size * 0.4, up * size * 0.4):
			var lift := 0.012 + 0.0004 * (_next_mark % 12)
			var c := level.cell(at.x + normal.x * 0.1, at.z + normal.z * 0.1)
			var node := _marks[_next_mark]
			node.transform = Transform3D(Basis(side * size, up * size, normal), at + normal * lift)
			node.set_instance_shader_parameter("frame", float(frame))
			node.set_instance_shader_parameter("region", float(level.region[c]))
			node.set_instance_shader_parameter("opaque", opaque)
			node.visible = false  # an old mark goes to another room: see Billboard.lit()
			node.layers = _view.layer_of(c)
			node.visible = true
			_grows = _grows.filter(func(g: Array) -> bool: return g[0] != node)
			_next_mark = (_next_mark + 1) % MARKS
			_marked = mini(_marked + 1, MARKS)
			if frame >= SPLAT and frame <= SPLAT3 and absf(normal.y) < 0.1 and size > 0.4:
				for i in randi_range(1, 3):
					_run_down(at + side.rotated(normal, -turn) * randf_range(-0.28, 0.28) * size, normal, randf_range(0.5, 1.7) * size)
			return true
		size *= 0.6
	return false


## Somebody wrote on the wall (or on the floor): the picture assets/words/ID.png, 64 pixels to the metre. False: there is no room for it.
func write(p: Dictionary, like: ShaderMaterial) -> bool:
	var tex: Texture2D = load("res://assets/words/%s.png" % p["id"])
	var out: Array = p.get("out", [0, 1, 0])
	var normal := Vector3(out[0], out[1], out[2])
	var at := Vector3(p["at"][0], p["at"][1], p["at"][2])
	var side := (Vector3.UP.cross(normal) if absf(normal.y) < 0.5 else Vector3.RIGHT).rotated(normal, deg_to_rad(float(p.get("turn", 0.0))))
	var up := normal.cross(side)
	var size := Vector2(tex.get_size()) / 64.0 * float(p.get("size", 1.0))
	var room := _clear_of_posts(at, normal, side, up, size)
	at = room[0]
	size *= float(room[1])
	if float(room[1]) == 0.0:
		push_warning("no room for the words %s at %s" % [p["id"], p["at"]])
		return false
	var m: ShaderMaterial = like.duplicate()
	m.set_shader_parameter("tex", tex)
	m.set_shader_parameter("cells", Vector2.ONE)
	m.set_shader_parameter("bloody", 1.0)
	var node := MeshInstance3D.new()
	node.mesh = QuadMesh.new()
	node.material_override = m
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = Transform3D(Basis(side * size.x, up * size.y, normal), at + normal * 0.011)
	var c := level.cell(at.x + normal.x * 0.1, at.z + normal.z * 0.1)
	add_child(node)
	node.set_instance_shader_parameter("region", float(level.region[c]))
	node.layers = _view.layer_of(c)
	node.set_meta("words", p["id"])
	return true


## The nearest place along the wall where no pillar hides a letter, a little smaller if need be: [where, how large], 0: none.
func _clear_of_posts(at: Vector3, normal: Vector3, side: Vector3, up: Vector3, size: Vector2) -> Array:
	for k: float in [1.0, 0.88, 0.76]:
		var half := size * k * 0.47
		for i in 33:
			var here := at + side * (ceilf(i / 2.0) * 0.125 * (1 if i % 2 else -1))
			if _fits(here, normal, side * half.x, up * half.y) and _fits(here, normal, side * half.x * 0.4, up * half.y * 0.4) and not _hidden(here, normal, half):
				return [here, k]
		if absf(normal.y) > 0.5:
			break
	return [at, 0.0]


func _hidden(at: Vector3, normal: Vector3, half: Vector2) -> bool:
	if absf(normal.y) > 0.5:
		return false
	var side := Vector3.UP.cross(normal)
	for p: Array in _view.dressing.posts:
		var d: Vector3 = p[0] - at
		if absf(d.dot(normal)) < 0.2 and absf(d.dot(side)) < half.x + float(p[1]) and at.y - half.y < float(p[2]) and at.y + half.y > p[0].y:
			return true
	return false


func runs() -> int:
	return _flows.size()


## A thread of blood starts at `at` and comes so far down, not past the end of its wall.
func _run_down(at: Vector3, normal: Vector3, far: float) -> void:
	var side := Vector3.UP.cross(normal) * 0.06
	var long := 0.0
	while long < far and _fits(at + Vector3.DOWN * (long + 0.08), normal, side, Vector3.UP * 0.05):
		long += 0.1
	if long < 0.2:
		return
	var node := _runs[_next_run]
	_next_run = (_next_run + 1) % RUNS
	_flows = _flows.filter(func(f: Array) -> bool: return f[0] != node)
	var c := level.cell(at.x + normal.x * 0.1, at.z + normal.z * 0.1)
	node.transform = Transform3D(Basis(Vector3.UP.cross(normal), Vector3.UP * long, normal), at + normal * (0.018 + 0.0004 * (_next_run % 8)))
	node.set_instance_shader_parameter("region", float(level.region[c]))
	node.set_instance_shader_parameter("size", long)
	node.set_instance_shader_parameter("seed", randf() * 9.0)
	node.set_instance_shader_parameter("grown", 0.0)
	node.visible = false
	node.layers = _view.layer_of(c)
	node.visible = true
	_flows.append([node, 0.0, long * randf_range(3.0, 6.0)])


func _fits(at: Vector3, normal: Vector3, side: Vector3, up: Vector3) -> bool:
	for p: Vector3 in [at + side + up, at + side - up, at - side + up, at - side - up]:
		if not level.is_open(p + normal * 0.05) or level.is_open(p - normal * 0.05):
			return false
		for q: Vector3 in [p + normal * 0.05, p - normal * 0.05]:  # doors and lifts move away from under it
			var r := level.region_at(q)
			if r and (r.mover or level.legend[r.kind].has("hurt")):
				return false
	return true


## A pool that spreads slowly.
func pool(at: Vector3, size: float, seconds := 2.6) -> void:
	var before := _next_mark
	stain(POOL, at, size)
	if _next_mark != before:
		var node := _marks[before]
		_grows.append([node, node.basis, 0.0, seconds])
		node.basis = node.basis.scaled_local(Vector3(0.25, 0.25, 1.0))


func _spread(dt: float) -> void:
	for g: Array in _grows:
		g[2] += dt
		var k: float = lerpf(0.25, 1.0, sqrt(clampf(float(g[2]) / float(g[3]), 0.0, 1.0)))
		(g[0] as Node3D).basis = (g[1] as Basis).scaled_local(Vector3(k, k, 1.0))
	_grows = _grows.filter(func(g: Array) -> bool: return g[2] < g[3])
	for f: Array in _flows:
		f[1] += dt
		(f[0] as MeshInstance3D).set_instance_shader_parameter("grown", 1.0 - pow(1.0 - clampf(float(f[1]) / float(f[2]), 0.0, 1.0), 2.0))
	_flows = _flows.filter(func(f: Array) -> bool: return f[1] < f[2])
	for d: Array in _drips:
		d[1] -= dt
		if d[1] <= 0.0:
			d[1] = randf_range(0.25, 1.1)
			d[2] -= 1
			toss(DROP, d[0], Vector3.ZERO, 2.5, 0.8)
	_drips = _drips.filter(func(d: Array) -> bool: return d[2] > 0)


## Blood on the ceiling over `at`, if that is near enough; it drips.
func above(at: Vector3) -> void:
	var wall := level.ray(at, Vector3(randf_range(-0.3, 0.3), 1.0, randf_range(-0.3, 0.3)).normalized(), 3.4)
	if not wall.is_empty() and wall["what"] == "ceil" and not level.is_sky(wall):
		if mark(SPLAT + randi() % 3, wall["pos"], wall["normal"], randf_range(0.7, 1.3)):
			_drips.append([wall["pos"] + Vector3(0, -0.06, 0), 0.6, randi_range(5, 12)])


## Blood that flies on past what was hit.
func splash(at: Vector3, dir: Vector3, reach := 3.2) -> void:
	var wall := level.ray(at, (dir + Vector3(randf_range(-0.2, 0.2), randf_range(-0.35, 0.05), randf_range(-0.2, 0.2))).normalized(), reach)
	if not wall.is_empty() and not level.is_sky(wall):
		mark(SPLAT + randi() % 3, wall["pos"], wall["normal"], randf_range(0.45, 0.95))


## On the floor under `at`.
func stain(frame: int, at: Vector3, size: float) -> void:
	var floor_hit := level.ray(at + Vector3(0, 0.2, 0), Vector3.DOWN, 3.5)
	if not floor_hit.is_empty():
		mark(frame, floor_hit["pos"], Vector3.UP, size)


# ---------- pieces ----------

func bits() -> int:
	return _bits.size()


func toss(frame: int, at: Vector3, v: Vector3, seconds: float, size := 1.0, glow := 0.0) -> void:
	if frame == DROP and blood < 2 and (blood == 0 or randf() < 0.6):
		return
	if _bits.size() >= BITS:
		_bits.pop_front()
	_bits.append([at, v, seconds, frame, size, glow, false, Color.BLACK, 0.0,
			Vector3(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1), _dice.randf_range(0.01, 1)).normalized(), _dice.randf() * TAU, _dice.randf_range(6.0, 16.0)])


func burst(frames: Array, count: int, at: Vector3, speed: float, seconds: float, size := 1.0, glow := 0.0) -> void:
	for i in count:
		var v := Vector3(randf_range(-1, 1), randf_range(0.1, 1.3), randf_range(-1, 1)) * speed
		toss(frames[randi() % frames.size()], at, v, seconds * randf_range(0.6, 1.2), size * randf_range(0.8, 1.2), glow)


func tick(dt: float) -> void:
	_spread(dt)
	for b: Array in _bits:
		b[2] -= dt
		b[8] -= dt
		if b[8] <= 0.0:
			b[8] = 0.4
			b[7] = _view.lamps.sum(b[0], _view.time)
		if b[6]:
			continue
		var v: Vector3 = b[1]
		v.y -= PULL * dt
		var step := v.length() * dt
		if step < 0.00001:
			continue
		var wall := level.ray(b[0], v / (step / dt), step)
		if wall.is_empty():
			b[0] += v * dt
		else:
			b[0] = wall["pos"] + wall["normal"] * 0.03
			if b[3] == DROP:
				b[2] = 0.0
				if randf() < 0.4 and not level.is_sky(wall):
					mark(SPLAT + randi() % 3, wall["pos"], wall["normal"], randf_range(0.18, 0.4))
			elif b[3] == EMBER:
				b[2] = minf(b[2], 0.25)
			elif v.length() > 1.5:
				fell.emit(b[3], b[0])
			v = v.bounce(wall["normal"]) * 0.36
			if wall["what"] == "floor" and v.length() < 1.0:
				b[6] = true
		b[1] = v
		b[10] += b[11] * dt
	_bits = _bits.filter(func(b: Array) -> bool: return b[2] > 0.0)
	var many: Array[int] = []
	many.resize(_pieces.size())
	many.fill(0)
	for b: Array in _bits:
		var at: Vector3 = b[0]
		var c := level.cell(at.x, at.z)
		var r := level.region[c] if c >= 0 else 0
		if b[6] and r >= 0:
			at.y = level.floor_h[c] + 0.03  # it rides on lifts
		var kind: int = b[3] - CASE
		var v: Vector3 = b[1]
		var turned := Basis(Quaternion(Vector3.DOWN, v.normalized())) if kind == DROP - CASE and v.length_squared() > 0.01 else Basis(b[9], b[10])
		var i := many[kind]
		many[kind] = i + 1
		_pieces[kind].set_instance_transform(i, Transform3D(turned * float(b[4]), at))
		_pieces[kind].set_instance_custom_data(i, Color(b[3], b[5], 0))
		_pieces[kind].set_instance_color(i, b[7])
	for k in many.size():
		_pieces[k].visible_instance_count = many[k]


# ---------- shadows ----------

## `bodies`: [position, radius] of everything that stands or hangs somewhere.
func shade(bodies: Array, eye: Vector3) -> void:
	var n := 0
	for b: Array in bodies:
		var p: Vector3 = b[0]
		if n >= SHADOWS or p.distance_to(eye) > NEAR:
			continue
		var c := level.cell(p.x, p.z)
		if c < 0 or level.region[c] < 0 or level.legend[level.kind[c]].has("hurt"):
			continue
		var y := level.floor_h[c]
		var high := clampf((p.y - y) / 4.0, 0.0, 0.75)
		var size := float(b[1]) * 2.9 * (1.0 - high * 0.5)
		_shadows.set_instance_transform(n, Transform3D(Basis(Vector3.RIGHT * size, Vector3.FORWARD * size, Vector3.UP), Vector3(p.x, y + 0.01, p.z)))
		_shadows.set_instance_custom_data(n, Color(SHADOW, 1.0 - high, 0))
		n += 1
	_shadows.visible_instance_count = n
