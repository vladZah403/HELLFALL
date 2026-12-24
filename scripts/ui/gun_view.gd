class_name GunView
extends SubViewport
## A weapon as a body that can be turned round, in pixels as large as those of the game (tools/make_models.py, gun_NAME_3d).

const SMALL := Vector2i(368, 208)
const IDLE := 0.35  # radians a second, when nobody turns it

var turn := 3.6
var tilt := 0.22
var near := 1.0  # how far it is drawn up to the eye
var _held := 0.0  # seconds it stays as the player has left it
var _which := ""
var _part := -1
var _pivot := Node3D.new()
var _body := MeshInstance3D.new()
var _mat := ShaderMaterial.new()
var _camera := Camera3D.new()
var _shown := 0.0
var _swap := 0.0  # it jerks when something is put on


func _ready() -> void:
	size = SMALL
	own_world_3d = true
	transparent_bg = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_mat.shader = preload("res://shaders/model.gdshader")
	_mat.set_shader_parameter("faint", Vector3(0.1, 0.1, 0.11))
	_mat.set_shader_parameter("glow", 0.8)
	_body.material_override = _mat
	_pivot.add_child(_body)
	add_child(_pivot)
	_camera.fov = 26.0
	_camera.position = Vector3(0, 0, 2.6)
	add_child(_camera)
	for l: Array in [[Vector3(-1.3, 1.5, 1.6), Color(1.0, 0.9, 0.76), 2.6], [Vector3(1.6, 0.5, 0.9), Color(0.62, 0.76, 1.0), 1.1], [Vector3(0.2, -1.2, 1.2), Color(1.0, 0.7, 0.45), 0.5]]:
		var lamp := OmniLight3D.new()
		lamp.position = l[0]
		lamp.light_color = l[1]
		lamp.light_energy = l[2]
		lamp.omni_range = 6.0
		add_child(lamp)


func show_gun(which: String, part: int) -> void:
	if which == _which and part == _part:
		return
	var title := "gun_%s_3d" % which
	if which != _which:
		_mat.set_shader_parameter("tex", load("res://assets/things/%s.png" % title))
		_mat.set_shader_parameter("relief", load("res://assets/things/%s_n.png" % title))
		near = 1.0
	else:
		_swap = 1.0
	_which = which
	_part = part
	var all := Solid.kept(title)
	_body.mesh = all[mini(part, all.size() - 1)]
	var plain: AABB = (all[0] as Mesh).get_aabb()  # so that it stays in its place when a part goes on
	_body.position = -plain.get_center()
	_shown = 1.9 / maxf(plain.size.z, 0.48)


func grab(by: Vector2) -> void:
	turn += by.x * 0.012
	tilt = clampf(tilt + by.y * 0.012, -1.4, 1.4)
	_held = 2.5


func closer(by: float) -> void:
	near = clampf(near * by, 0.8, 2.4)
	_held = maxf(_held, 1.0)


func tick(dt: float) -> void:
	render_target_update_mode = SubViewport.UPDATE_ALWAYS if dt > 0.0 else SubViewport.UPDATE_DISABLED
	if _held > 0.0:
		_held -= dt
	else:
		turn += IDLE * dt
	_swap = maxf(0.0, _swap - dt * 3.5)
	var jerk := sin(_swap * PI * 3.0) * _swap * 0.12
	_pivot.basis = Basis(Vector3.RIGHT, tilt) * Basis(Vector3.UP, turn - PI / 2 + jerk)
	_pivot.scale = Vector3.ONE * _shown * near * (1.0 + 0.05 * _swap)
