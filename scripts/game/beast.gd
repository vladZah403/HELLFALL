class_name Beast
extends Node3D
## The body of a monster in three dimensions, from tools/bodies: it does what its Enemy does and stands in for its picture.

const FADE := 0.12  # seconds from one movement into the next
const AWAY := 100000.0

static var _scenes := {}

var _mat := ShaderMaterial.new()
var _line := ShaderMaterial.new()  # the dark line round it
var _skins: Array[MeshInstance3D] = []
var _player: AnimationPlayer
var _of: Enemy
var _now := ""
var _steps := 0.0


static func knows(which: String) -> bool:
	return ResourceLoader.exists("res://assets/bodies/%s.glb" % which) and not "--flat" in OS.get_cmdline_user_args()


static func make(which: String, of: Enemy) -> Beast:
	var b := Beast.new()
	if not which in _scenes:
		_scenes[which] = load("res://assets/bodies/%s.glb" % which)
	var body: Node3D = (_scenes[which] as PackedScene).instantiate()
	b.add_child(body)
	b._of = of
	b._player = body.find_children("*", "AnimationPlayer", true, false)[0]
	b._player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for title: String in ["idle", "walk"]:
		b._player.get_animation(title).loop_mode = Animation.LOOP_LINEAR
	b._mat.shader = preload("res://shaders/beast.gdshader")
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
	if what in [&"faint", &"glow", &"white", &"aura", &"dazed", &"char"]:
		_mat.set_shader_parameter(what, value)
		_line.set_shader_parameter(what, value)
	elif what == &"shift":
		position = Vector3(value.x, position.y, value.z)
	elif what == &"sunk":  # the floor hides what has gone down
		position.y = -0.75 * float(value)
	elif what == &"tall":
		scale = Vector3(1.0 / value, value, 1.0 / value)


func on_layer(layer: int) -> void:
	for m in _skins:
		m.layers = layer


## `move` goes on at `rate` (1: a second takes a second of it); with `at` >= 0 it is brought just there.
func act(move: String, rate: float, dt: float, at := -1.0) -> void:
	if move != _now:
		_now = move
		_player.play(move, FADE if move != "strike" else 0.04)
		if at < 0.0:
			_player.seek(0.0)
	if at >= 0.0:
		_player.seek(minf(at, 0.999))
	_player.speed_scale = 1.0
	_player.play(move, -1, rate if at < 0.0 else 0.0)
	_player.advance(dt)


func turn_to(angle: float) -> void:
	rotation.y = PI / 2.0 - angle


func fire(k: float) -> void:
	_mat.set_shader_parameter("fire", k)
