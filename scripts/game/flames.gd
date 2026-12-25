class_name Flames
extends Node3D
## Burning oil out of the flamethrower: gouts that fly, spread and set alight what they meet. One mesh shows them
## and the flames on whoever burns.

const MOST := 220
const SPEED := 15.0
const DRAG := 1.5  # how fast a gout loses its way

var _b: Battle
var _pile: MultiMesh
var _gouts: Array = []  # [where, metres a second, age, seconds, damage, whom it has met, where it is seen to come from, cloud, turned, is it blue, how long it burns on someone, on the floor]
var _tongues: Array = []  # [where, metres a second, age, seconds, size, cloud, turned, turning], only to be seen
var _lit := 0.0


func setup(battle: Battle) -> void:
	_b = battle
	_pile = MultiMesh.new()
	_pile.transform_format = MultiMesh.TRANSFORM_3D
	_pile.use_custom_data = true
	_pile.mesh = QuadMesh.new()
	_pile.instance_count = MOST
	_pile.visible_instance_count = 0
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/flame.gdshader")
	mat.set_shader_parameter("tex", preload("res://assets/sprites/smoke.png"))
	var node := MultiMeshInstance3D.new()
	node.multimesh = _pile
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-10, -40, -10), Vector3(_b.level.w + 20, 80, _b.level.h + 20))
	add_child(node)


func count() -> int:
	return _gouts.size() + _tongues.size()


## `reach`: about how many metres it flies; `offset`: from its true way to the barrel in the picture.
func spit(from: Vector3, dir: Vector3, reach: float, damage: float, offset: Vector3, blue := false, burning := 4.0, clings := 0.0) -> void:
	_gouts.append([from, dir * SPEED + Vector3(0, 0.4, 0), 0.0, -log(1.0 - minf(0.93, reach * DRAG / SPEED)) / DRAG, damage, [], offset, randi() % 4, randf() * TAU, blue, burning, clings])


## A tongue of fire at a place, for a moment.
func tongue(at: Vector3, v: Vector3, seconds: float, size: float) -> void:
	if _tongues.size() < MOST / 2.0:
		_tongues.append([at, v, 0.0, seconds, size, randi() % 4, randf() * TAU, randf_range(-3.0, 3.0)])


func tick(dt: float) -> void:
	for g: Array in _gouts.duplicate():
		if not _fly(g, dt):
			_gouts.erase(g)
	for t: Array in _tongues:
		t[2] += dt
		t[0] += t[1] * dt
		t[6] += t[7] * dt
	_tongues = _tongues.filter(func(t: Array) -> bool: return t[2] < t[3])
	_lit -= dt
	if _lit <= 0.0 and not _gouts.is_empty():
		_lit = 0.07
		var last: Array = _gouts[0]
		_b.view.flash(last[0], 7.0, (Color(0.3, 0.7, 1.5) if last[9] else Color(1.5, 0.62, 0.16)) * randf_range(0.7, 1.0), 0.12)
	_draw()


func _fly(g: Array, dt: float) -> bool:
	g[2] += dt
	if g[2] >= g[3]:
		return false
	var v: Vector3 = g[1]
	v = v * exp(-DRAG * dt) + Vector3(0, 1.2 * dt, 0)
	g[1] = v
	var step := v.length() * dt
	var wall := _b.level.ray(g[0], v / maxf(v.length(), 0.01), step + 0.12)
	if not wall.is_empty():
		if not _b.level.is_sky(wall):
			_b.scorch(wall, g[11])
			tongue(wall["pos"] + wall["normal"] * 0.15, v.slide(wall["normal"]) * 0.25 + Vector3(0, 0.8, 0), 0.3, 0.8)
		return false
	g[0] += v * dt
	var wide := 0.18 + 0.5 * float(g[2]) / float(g[3])
	for t in _b.targets():
		var met: Array = g[5]
		if t in met or absf(t.position.x - g[0].x) > 2.0 or absf(t.position.z - g[0].z) > 2.0:
			continue
		if Vector2(t.position.x - g[0].x, t.position.z - g[0].z).length() < t.radius + wide and g[0].y > t.position.y - wide and g[0].y < t.position.y + t.height + wide:
			met.append(t)
			if not _b.sear(t, v.normalized(), float(g[4]), g[10]):
				return false  # a shield stops it
			g[4] *= 0.8
			g[1] = v * 0.7
	return true


func _draw() -> void:
	var n := 0
	for g: Array in _gouts:
		if n >= MOST:
			break
		var k: float = g[2] / g[3]
		var at: Vector3 = g[0] + g[6] * maxf(0.0, 1.0 - float(g[2]) / 0.3)
		_pile.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * lerpf(0.16, 0.55 if g[9] else 1.35, sqrt(k))), at))
		_pile.set_instance_custom_data(n, Color(g[7], k * k, float(g[8]) + float(g[2]) * 3.0, 3.35 if g[9] else 1.25))
		n += 1
	for t: Array in _tongues:
		if n >= MOST:
			break
		var k: float = t[2] / t[3]
		_pile.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * float(t[4]) * (0.55 + 0.45 * sin(k * PI))), t[0]))
		_pile.set_instance_custom_data(n, Color(t[5], k, t[6], 1.05))
		n += 1
	_pile.visible_instance_count = n
