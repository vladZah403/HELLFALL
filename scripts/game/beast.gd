class_name Beast
extends Node3D
## The body of a monster in three dimensions, from tools/bodies: it does what its Enemy does and stands in for its picture.

const FADE := 0.22  # seconds from one movement into the next
const FADES := {"strike": 0.09, "throw": 0.09, "wind": 0.14, "pain": 0.07, "death": 0.1}
const AWAY := 100000.0

const LOOKS := [preload("res://shaders/beast.gdshader"), preload("res://shaders/beast_cut.gdshader"), preload("res://shaders/beast_veil.gdshader")]

static var _scenes := {}
static var _insides := {}  # Remains of each
static var _facts := {}  # of each: the middle of what flies when it is cut in two, how far its back is behind that

var _mat := ShaderMaterial.new()
var _line := ShaderMaterial.new()  # the dark line round it
var _skins: Array[MeshInstance3D] = []
var _player: AnimationPlayer
var _which := ""
var _now := ""
var _zoom := 1.0
var _inner: Node3D
var _rate := -1.0
var _bones: Skeleton3D
var _left := 0.0  # seconds until the last pose is forgotten, of so many
var _takes := FADE
var _was_at: Array[Vector3] = []
var _was_turned: Array[Quaternion] = []
var _was_wide: Array[Vector3] = []
var _low := 0.0  # it lies so high above its place
var _flesh: ShaderMaterial = null  # what one sees where it is cut


static func remains(which: String) -> Remains:
	if not which in _insides:
		var path := "res://assets/gore/%s.res" % which
		_insides[which] = load(path) if ResourceLoader.exists(path) else null
	return _insides[which]


func zoom() -> float:
	return _zoom


## For its pieces: the skin with wounds, the flesh.
func torn_looks() -> Array:
	var skin := _mat.duplicate() as ShaderMaterial
	skin.shader = LOOKS[0]
	skin.next_pass = null
	skin.set_shader_parameter("tex", load("res://assets/bodies/%s_w.png" % _which))
	for what: String in ["fire", "white", "dazed", "part"]:
		skin.set_shader_parameter(what, 0.0)
	skin.set_shader_parameter("aura", Vector3.ZERO)
	skin.set_shader_parameter("slit", 9.0)  # the cutter was in it: else the whole piece glows as its cut did
	return [skin, _meat()]


func _meat() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/flesh.gdshader")
	m.set_shader_parameter("faint", _mat.get_shader_parameter("faint"))
	m.set_shader_parameter("char", _mat.get_shader_parameter("char"))
	return m


static func knows(which: String) -> bool:
	return ResourceLoader.exists("res://assets/bodies/%s.glb" % which) and not ("--flat" in OS.get_cmdline_user_args() and ResourceLoader.exists("res://assets/sprites/%s.png" % which))


static func make(which: String, zoom := 1.0) -> Beast:
	var b := Beast.new()
	b._which = which
	b._zoom = zoom
	if not which in _scenes:
		_scenes[which] = load("res://assets/bodies/%s.glb" % which)
	var body: Node3D = (_scenes[which] as PackedScene).instantiate()
	b.add_child(body)
	b._inner = body
	body.scale = Vector3.ONE * zoom
	b._player = body.find_children("*", "AnimationPlayer", true, false)[0]
	b._bones = body.find_children("*", "Skeleton3D", true, false)[0]
	b._player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for title: String in ["idle", "walk"]:
		b._player.get_animation(title).loop_mode = Animation.LOOP_LINEAR
	b._mat.shader = LOOKS[0]
	b._mat.set_shader_parameter("tex", load("res://assets/bodies/%s.png" % which))
	b._mat.set_shader_parameter("relief", load("res://assets/bodies/%s_n.png" % which))
	b._line.shader = preload("res://shaders/beast_line.gdshader")
	b._mat.next_pass = b._line
	for m: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		m.material_override = b._mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # it has its round shadow, as the pictures have
		m.extra_cull_margin = 0.6
		b._skins.append(m)
	return b


## What the picture is told goes for the body, too.
func tell(what: StringName, value: Variant) -> void:
	if what in [&"faint", &"glow", &"white", &"aura", &"dazed", &"char", &"orbs", &"slit"]:
		_mat.set_shader_parameter(what, value)
		_line.set_shader_parameter(what, value)
		if _flesh:
			_flesh.set_shader_parameter(what, value)
	elif what == &"shift":
		position = Vector3(value.x, position.y, value.z)
	elif what == &"sunk":  # the floor hides what has gone down
		position.y = _low - 0.75 * float(value)
	elif what == &"tall":
		scale = Vector3(1.0 / value, value, 1.0 / value)


## Its skin with holes in it.
func hurt() -> void:
	_mat.set_shader_parameter("tex", load("res://assets/bodies/%s_w.png" % _which))


## Cut in two: only the lower part stays.
func halve() -> void:
	_part(-1.0)


## The part that flies: it turns round its own middle.
func upper(turned: float) -> Beast:
	var b := Beast.make(_which, _zoom)
	b._part(1.0)
	b.hurt()
	b.fire(0.0)
	b.act("pain_1", 0.0, 0.0, 0.0)
	b._inner.position = -b.middle()
	b.rotation.y = turned
	return b


func _part(side: float) -> void:
	tell(&"slit", 9.0)
	_mat.shader = LOOKS[1]
	_mat.set_shader_parameter("part", side)
	_line.set_shader_parameter("part", side)
	for what: String in ["aura", "dazed"]:  # nobody shines who is cut in two
		tell(StringName(what), Vector3.ZERO if what == "aura" else 0.0)
	var inside := remains(_which)
	if not inside or _flesh:
		return
	_flesh = _meat()
	var cap := MeshInstance3D.new()
	cap.mesh = inside.upper if side > 0.0 else inside.lower
	cap.material_override = _flesh
	cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cap.extra_cull_margin = 0.6
	cap.layers = _skins[0].layers
	_skins[0].get_parent().add_child(cap)
	cap.transform = _skins[0].transform
	cap.skin = _skins[0].skin
	cap.skeleton = _skins[0].skeleton
	_skins.append(cap)


func middle() -> Vector3:
	var at: Array = _fact("middle")
	return Vector3(at[0], at[1], at[2]) * _zoom


## How high it is cut in two, about.
func cut_at() -> float:
	var inside := remains(_which)
	return inside.lower.get_aabb().get_center().y * _zoom if inside else middle().y


func _fact(what: String) -> Variant:
	if _facts.is_empty():
		_facts = JSON.parse_string(FileAccess.get_file_as_string("res://data/bodies.json"))
	return _facts[_which][what]


## It turns over in the air, and at last lies on its back.
func tumble(turned: float, over: float) -> void:
	basis = Basis(Vector3.UP, turned) * Basis(Vector3.RIGHT, over)


func lie(turned: float) -> void:
	tumble(turned, -PI / 2.0)
	_low = float(_fact("behind")) * _zoom
	position.y = _low


func veiled(k: float) -> void:
	if _mat.shader == LOOKS[1]:
		return
	var look: Shader = LOOKS[2] if k > 0.01 else LOOKS[0]
	if _mat.shader != look:
		_mat.shader = look
	_mat.set_shader_parameter("veil", k)
	_line.set_shader_parameter("veil", k)


func on_layer(layer: int) -> void:
	for m in _skins:
		m.layers = layer


## `move` goes on at `rate` (1: a second takes a second of it); with `at` >= 0 it is brought just there. The next movement
## begins with the pose it is seen in, whatever that is: the engine's own blending jumps when a third one comes in between.
func act(move: String, rate: float, dt: float, at := -1.0) -> void:
	if at >= 0.0:
		rate = 0.0
	if move != _now or rate != _rate:
		if move != _now and _now != "":
			_hold_pose()
			_takes = FADES.get(move.get_slice("_", 0), FADE)
			_left = _takes
		_player.play(move, 0.0, rate)
		if at < 0.0 and move != _now:
			_player.seek(0.0)
		_now = move
		_rate = rate
	if at >= 0.0:
		_player.seek(minf(at, 0.999))
	var fades := _left > 0.0
	if fades:
		_bones.reset_bone_poses()  # what this movement does not touch
	_player.advance(dt)
	if fades:
		_left -= dt
		if _left > 0.0:
			_come_from(1.0 - smoothstep(0.0, 1.0, 1.0 - _left / _takes))


func _hold_pose() -> void:
	_was_at.clear()
	_was_turned.clear()
	_was_wide.clear()
	for i in _bones.get_bone_count():
		_was_at.append(_bones.get_bone_pose_position(i))
		_was_turned.append(_bones.get_bone_pose_rotation(i))
		_was_wide.append(_bones.get_bone_pose_scale(i))


## So much is left of the pose it had.
func _come_from(k: float) -> void:
	for i in _was_at.size():
		_bones.set_bone_pose_position(i, _bones.get_bone_pose_position(i).lerp(_was_at[i], k))
		_bones.set_bone_pose_rotation(i, _bones.get_bone_pose_rotation(i).slerp(_was_turned[i], k))
		_bones.set_bone_pose_scale(i, _bones.get_bone_pose_scale(i).lerp(_was_wide[i], k))


## It is seen beside its place, and leans: forwards, to its right.
func drift(by: Vector3, lean: Vector2) -> void:
	_inner.position = basis.inverse() * by
	_inner.rotation = Vector3(lean.x, 0.0, lean.y)


func turn_to(angle: float) -> void:
	rotation.y = PI / 2.0 - angle


func fire(k: float) -> void:
	_mat.set_shader_parameter("fire", k)
