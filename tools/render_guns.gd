extends SceneTree
## Draws the weapons in hand from 3D models, as in the old shooters: in the
## middle of the view, the barrel pointing at the crosshair far away, so the gun
## narrows into the distance, with a bare hand on it; and the side views of the
## ones that lie on the floor.
##   godot --path . --position -4000,-4000 -s res://tools/render_guns.gd [-- name ...]
## Writes tools/models/<name>_gun.png (the frames in a row) and
## gun_<name>_side.png; `make_weapons.py` adds the outline and the flash.
## The shotgun is a model from assets/models; the others are built here from
## simple shapes after the old clay sculptures, and shaded in steps of their
## palettes as the clay was.

const H := 104  # one frame is as tall as the other weapon pictures
const F := 205.0  # pixels per unit at one metre, as in clay.in_hand
const AIM := Vector3(0, 0, -25)  # the barrel points here, far behind the crosshair

## name: [frame width, where the muzzle is, frames of (kick, pump, hot, roll, lean)];
## roll turns the gun about its barrel, lean tips it to the left (degrees).
## make_weapons.py lists the same frames with their flashes.
const GUNS := {
	"pistol": [120, Vector3(0, -0.12, -0.84), [[0, 0, 0, 0, 0], [1, 0, 0, 0, 0], [1.6, 0, 0, 0, 0], [0.6, 0, 0, 0, 0]]],
	"shotgun": [144, Vector3(0, -0.11, -0.8), [[0, 0, 0, 0, 0], [1.4, 0, 0, 0, 0], [2.4, 0, 0, 0, 0], [1.2, 0.1, 0, -12, 6],
			[0.6, 0.5, 0, -28, 12], [0.4, 1.0, 0, -34, 14], [0.2, 0.6, 0, -26, 10], [0.1, 0.15, 0, -10, 4]]],
	"rifle": [144, Vector3(0, -0.16, -1.0), [[0, 0, 0, 0, 0], [0.5, 0, 0, 0, 0], [0.9, 0, 0, 0, 0]]],
	"lance": [144, Vector3(0, -0.16, -1.05), [[0, 0, 0, 0, 0], [0.8, 0, 1, 0, 0], [1.6, 0, 1, 0, 0], [0.8, 0, 2, 0, 0],
			[0.2, 0, 2, 0, 0]]],
	"launcher": [144, Vector3(0, -0.11, -0.9), [[0, 0, 0, 0, 0], [1.6, 0, 0, 0, 0], [2.8, 0, 0, 0, 0], [1.6, 0.35, 0, 0, 0],
			[0.7, 0.75, 0, 0, 0]]],
}
## The clay palettes of make_weapons.py, dark to light
const PAINT := {
	"gun": "08090b 191d21 2c3237 434c52 5f6a71 828f95 a9b5b8", "dark": "050506 0e1012 1a1d20 2a2e32 3e4449",
	"brass": "2c1a06 5f3c0e 96661a c8942a f0c860", "olive": "0b0f06 1f2912 38481f 566a2e 7a8f46 a3b56c",
	"red": "200606 4c100c 821f16 b8382a e0694a", "wood": "140a06 301a0e 55301a 7c4c2a a06c40",
	"cyan": "0f6f80 2fc0cc 9af6f6 f0ffff", "amber": "a05010 ffb02e ffe9a0",
}
const GLOWS := ["cyan", "amber"]

## The shotgun model
const MODEL := "res://assets/models/shotgun02.fbx"
const SKIN := "res://assets/models/shotgun02_texture.png"
const PUMP_SKIN := "res://assets/models/recharge02_texture.png"
const AXIS := 0.565  # the height of the barrel's middle in the model
const TILT := 12.0  # degrees: the model's barrel rises along +x
const STROKE := 0.11  # how far the pump goes back
## The pump in the model's own frame, turned by TILT: half its length, height, width
const FOREND := Vector3(0.092, 0.037, 0.0425)

const FLESH := ["8a5d40", "966648", "966648", "966648", "a06e4e"]
const SLEEVE := ["3b422c", "3f4630", "3f4630", "3f4630", "444b34"]
const CUFF := ["2c3121", "343a28", "394029"]  # the rolled-up edge of the sleeve
const NAIL := ["b48670", "c0927a", "c0927a"]
## A hand under a bar: x along it to the muzzle, y up, z to the right
const SUPPORT := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))

var _view := SubViewport.new()
var _gun: Node3D
var _fix := Transform3D.IDENTITY  # from the gun's own frame to the one with the muzzle at 0 and the barrel along -z
var _pump: MeshInstance3D
var _pump_at := Vector3.ZERO
var _paints := {}
var _skin: Material
var _nail: Material
var _ramp: Shader


func _initialize() -> void:
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_DISABLED
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_CLEAR_COLOR
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(1.0, 1.0, 1.02)
	_view.add_child(env)
	var sun := DirectionalLight3D.new()  # from above, behind and to the left, as the clay is lit
	sun.light_energy = 1.0
	_view.add_child(sun)
	sun.look_at_from_position(Vector3(-0.45, 0.85, 0.5), Vector3.ZERO)
	_skin = _stuff(FLESH, 1)
	_nail = _stuff(NAIL, 5)
	var names := Array(OS.get_cmdline_user_args())
	if names.is_empty():
		names = GUNS.keys()
	await process_frame
	for name: String in names:
		await _held(name)
	for name: String in names:
		if name != "pistol":  # the first gun is never found on the floor
			await _side(name)
	quit()


func _held(name: String) -> void:
	var spec: Array = GUNS[name]
	var w: int = spec[0]
	var muzzle: Vector3 = spec[1]
	var frames: Array = spec[2]
	_view.size = Vector2i(w, 224)
	var cam := Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = rad_to_deg(2.0 * atan(112.0 / F))
	cam.near = 0.02
	_view.add_child(cam)
	cam.current = true
	var strip := Image.create(w * frames.size(), H, false, Image.FORMAT_RGBA8)
	for i in frames.size():
		var f: Array = frames[i]
		_build(name, f[1], f[2], true)
		_gun.transform = _aim(muzzle, f[0], f[3], f[4]) * _fix
		var shell := _shell(i) if name == "shotgun" else null
		var shot := await _picture(_aim(muzzle, 0.0, 0.0, 0.0) * _fix)
		strip.blit_rect(shot, Rect2i(0, 119, w, H), Vector2i(w * i, 0))
		if shell:
			shell.free()
	print("%s: muzzle at %s in a frame" % [name, (cam.unproject_position(muzzle) - Vector2(0, 119)).round()])
	strip.save_png(ProjectSettings.globalize_path("res://tools/models/%s_gun.png" % name))
	cam.free()


## The gun at rest, then its hand, which hangs on the gun (or on the pump) and
## so follows it.
func _build(name: String, pump: float, hot: int, hands: bool) -> void:
	if _gun:
		_gun.free()
	_fix = Transform3D.IDENTITY
	if name == "shotgun":
		_shotgun(pump)
	else:
		_gun = Node3D.new()
		_view.add_child(_gun)
		call("_" + name, pump, hot)
	if not hands:
		return
	var spec: Array = GUNS[name]
	_gun.transform = _aim(spec[1], 0.0, 0.0, 0.0) * _fix
	match name:
		"shotgun":
			var grip := Node3D.new()
			_pump.add_child(grip)
			grip.position = _pump.get_aabb().get_center()
			grip.rotation_degrees = Vector3(0, 0, TILT)
			_hand(grip, FOREND, 1.0, Vector3(0.04, -0.32, 0.22))
		"pistol":  # the right hand round the grip: the palm on its right, the thumb along the left of the frame
			var up := Basis(Vector3.RIGHT, deg_to_rad(-14.0)) * Basis(Vector3.BACK, deg_to_rad(90.0))
			_hand(_grip(Vector3(0, -0.07, 0.35), up), Vector3(0.06, 0.022, 0.035), -1.0, Vector3(0.12, -0.3, 0.2),
					[Vector3(0.045, 0.0, 0.03), Vector3(0.07, 0.03, 0.0), Vector3(0.075, 0.034, -0.045)])
		"rifle":
			_handle(Vector3(0.078, -0.072, 0.4), true)
		"lance":
			_handle(Vector3(-0.104, -0.07, 0.58), false)
		"launcher":
			_handle(Vector3(-0.078, -0.07, 0.2), false)


## A hand round an upright handle on the side of a big gun, as round a pistol's
## grip: the palm on the outer side, the fingers round the front, the thumb over
## the top. The gun's builder puts the handle there.
func _handle(at: Vector3, right: bool) -> void:
	var half := Vector3(0.045, 0.014, 0.019)
	var turned := Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1)) if right else Basis(Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1))
	var back := -1.0 if right else 1.0  # which way z points along the gun, in the grip's frame
	var thumb := [Vector3(0.034, 0.0, 0.016 * -back), Vector3(0.052, half.y + 0.008, 0.0), Vector3(0.056, half.y + 0.012, 0.032 * back)]
	var elbow := Vector3(0.12 if right else -0.12, -0.3, 0.2)
	_hand(_grip(at, Basis(Vector3.RIGHT, deg_to_rad(-10.0)) * turned), half, back, elbow, thumb)


func _grip(at: Vector3, basis: Basis) -> Node3D:
	var grip := Node3D.new()
	_gun.add_child(grip)
	grip.transform = Transform3D(basis, at)
	return grip


# ---------- the guns, in their own frame: the muzzle at 0, the barrel along -z ----------

func _shotgun(pump: float) -> void:
	_gun = (load(MODEL) as PackedScene).instantiate()
	_view.add_child(_gun)
	var sh := Shader.new()  # its texture made a little lighter, so its parts show
	sh.code = """shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2D tex : source_color, filter_nearest;
void fragment() {
	ALBEDO = texture(tex, UV).rgb * 1.6;
	ROUGHNESS = 1.0;
}"""
	for mi: MeshInstance3D in _gun.find_children("*", "MeshInstance3D", true, false):
		var mat := ShaderMaterial.new()
		mat.shader = sh
		var moving := String(mi.name).begins_with("recharge")
		mat.set_shader_parameter("tex", load(PUMP_SKIN if moving else SKIN))
		mi.material_override = mat
		if moving:
			_pump = mi
			_pump_at = mi.position
	var along := Vector3(cos(deg_to_rad(TILT)), sin(deg_to_rad(TILT)), 0)
	_pump.position = _pump_at - along * STROKE * pump
	var b := Basis(Vector3.UP, deg_to_rad(90.0)) * Basis(Vector3.BACK, -deg_to_rad(TILT))
	_fix = Transform3D(b, -(b * Vector3(_box().end.x, AXIS, 0)))


func _pistol(_pump_by: float, _hot: int) -> void:
	_block(Vector3(0, 0, 0.22), Vector3(0.027, 0.026, 0.2), "gun")  # the slide
	_block(Vector3(0, 0.027, 0.22), Vector3(0.014, 0.004, 0.2), "dark")
	_block(Vector3(0, 0.036, 0.04), Vector3(0.005, 0.012, 0.012), "amber")  # the front sight
	for s: float in [-1.0, 1.0]:
		_block(Vector3(s * 0.016, 0.034, 0.4), Vector3(0.007, 0.012, 0.012), "dark")  # the rear sight
		_knob(Vector3(s * 0.016, 0.037, 0.414), 0.0045, "amber")
		for i in 5:  # the grooves to pull the slide by
			_block(Vector3(s * 0.029, 0, 0.32 + i * 0.018), Vector3(0.004, 0.02, 0.004), "dark")
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.03), 0.016, "dark")
	_block(Vector3(0, -0.004, 0.42), Vector3(0.02, 0.018, 0.006), "dark")
	_block(Vector3(0, -0.003, 0.427), Vector3(0.013, 0.009, 0.003), "cyan")
	_block(Vector3(0, -0.033, 0.29), Vector3(0.006, 0.01, 0.03), "dark")  # the trigger guard
	_block(Vector3(0, -0.07, 0.35), Vector3(0.022, 0.06, 0.035), "dark", -14.0)  # the grip


## A stubby automatic with a coil shroud, a drum on its left and a counter on its back.
func _rifle(_pump_by: float, _hot: int) -> void:
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.36), 0.014, "dark")
	_pipe(Vector3(0, 0, 0.03), Vector3(0, 0, 0.34), 0.026, "gun")
	for i in 6:
		_pipe(Vector3(0, 0, 0.05 + i * 0.05), Vector3(0, 0, 0.067 + i * 0.05), 0.0315, "dark")
	_block(Vector3(0, -0.028, 0.51), Vector3(0.042, 0.044, 0.17), "gun")
	_block(Vector3(0, 0.024, 0.5), Vector3(0.012, 0.012, 0.13), "dark")  # the rail
	_block(Vector3(0, 0.03, 0.63), Vector3(0.03, 0.02, 0.006), "dark", -55.0)  # the counter, turned to the eye
	_block(Vector3(0, 0.031, 0.634), Vector3(0.022, 0.013, 0.003), "amber", -55.0)
	for s: float in [-1.0, 1.0]:
		_block(Vector3(s * 0.043, -0.016, 0.48), Vector3(0.006, 0.012, 0.12), "dark")
		_block(Vector3(s * 0.046, -0.046, 0.52), Vector3(0.005, 0.006, 0.09), "amber")
	_block(Vector3(0, 0.04, 0.04), Vector3(0.004, 0.01, 0.008), "amber")  # the front sight
	_block(Vector3(0, 0.002, 0.685), Vector3(0.032, 0.026, 0.006), "dark")
	_block(Vector3(0, 0.006, 0.694), Vector3(0.024, 0.015, 0.003), "amber")  # the counter
	_block(Vector3(-0.066, -0.03, 0.49), Vector3(0.035, 0.03, 0.045), "brass")  # the drum
	_block(Vector3(0, -0.054, 0.3), Vector3(0.03, 0.016, 0.08), "dark")  # the fore-end
	_block(Vector3(0, -0.084, 0.6), Vector3(0.02, 0.05, 0.028), "dark", -14.0)
	_block(Vector3(0.056, -0.04, 0.4), Vector3(0.016, 0.01, 0.016), "dark")  # the side handle
	_block(Vector3(0.078, -0.072, 0.4), Vector3(0.014, 0.045, 0.019), "dark", -10.0)


## The volt lance: two prongs with a caged discharge between them; `hot` is
## idle, charged or spent.
func _lance(_pump_by: float, hot: int) -> void:
	for s: float in [-1.0, 1.0]:
		var bend := Vector3(s * 0.068, 0, 0.24)
		_rod(Vector3(s * 0.05, -0.012, 0.52), bend, 0.02, 0.017, "gun")
		_rod(bend, Vector3(s * 0.03, 0.008, 0), 0.017, 0.006, "gun")
		for i in 4:
			_knob(Vector3(s * (0.054 + i * 0.004), -0.008, 0.46 - i * 0.06), 0.0255, "brass")
		_rod(Vector3(s * 0.078, -0.022, 0.52), Vector3(s * 0.084, -0.032, 0.7), 0.014, 0.014, "red")  # the tanks
	var r: float = [0.02, 0.034, 0.014][hot]
	for i in 4:
		_knob(Vector3(0, 0, 0.12 + i * 0.1), r * (0.7 + 0.15 * i), "cyan")
	_rod(Vector3(0, 0, 0.12), Vector3(0, 0, 0.5), r * 0.4, r * 0.5, "cyan")
	_block(Vector3(0, -0.016, 0.62), Vector3(0.07, 0.046, 0.12), "gun")
	_block(Vector3(0, 0.028, 0.62), Vector3(0.034, 0.012, 0.1), "dark")
	for i in 3:
		_block(Vector3(0, 0.038, 0.56 + i * 0.06), Vector3(0.026, 0.006, 0.016), "cyan")
	_block(Vector3(0, -0.012, 0.74), Vector3(0.05, 0.034, 0.012), "dark")
	_pipe(Vector3(0, -0.012, 0.745), Vector3(0, -0.012, 0.756), 0.024, "cyan")
	_block(Vector3(-0.078, -0.03, 0.58), Vector3(0.012, 0.01, 0.016), "dark")  # the side handle
	_block(Vector3(-0.104, -0.07, 0.58), Vector3(0.014, 0.045, 0.019), "dark", -10.0)


## A short wide barrel over a drum of five charges; pumping turns the drum.
func _launcher(pump: float, _hot: int) -> void:
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.4), 0.054, "gun")
	_pipe(Vector3(0, 0, 0.4), Vector3(0, 0, 0.402), 0.04, "dark")  # the bore, seen from behind
	for zz: float in [-0.005, 0.16, 0.32]:
		_pipe(Vector3(0, 0, zz), Vector3(0, 0, zz + 0.035), 0.06, "dark")
	_pipe(Vector3(0, 0, 0.24), Vector3(0, 0, 0.265), 0.0545, "olive")
	_block(Vector3(0, 0.064, 0.02), Vector3(0.005, 0.014, 0.008), "amber")
	for s: float in [-1.0, 1.0]:
		_block(Vector3(s * 0.02, 0.022, 0.5), Vector3(0.006, 0.016, 0.012), "dark")
	_pipe(Vector3(0, -0.082, 0.37), Vector3(0, -0.082, 0.51), 0.084, "olive")
	for i in 5:
		var a := deg_to_rad(i * 72.0 + 90.0 + pump * 72.0)
		var x := cos(a) * 0.056
		var y := -0.082 + sin(a) * 0.056
		_pipe(Vector3(x, y, 0.5), Vector3(x, y, 0.522), 0.023, "brass")
		_knob(Vector3(x, y, 0.522), 0.011, "amber")
		_pipe(Vector3(x * 1.62, -0.082 + (y + 0.082) * 1.62, 0.38), Vector3(x * 1.62, -0.082 + (y + 0.082) * 1.62, 0.5), 0.012, "dark")
	_block(Vector3(0, -0.088, 0.58), Vector3(0.04, 0.04, 0.055), "gun")
	_block(Vector3(0, -0.046, 0.58), Vector3(0.018, 0.005, 0.045), "dark")
	_block(Vector3(-0.05, -0.03, 0.2), Vector3(0.016, 0.012, 0.016), "dark")  # the side handle
	_block(Vector3(-0.078, -0.07, 0.2), Vector3(0.014, 0.045, 0.019), "wood", -10.0)
	_block(Vector3(0, -0.138, 0.6), Vector3(0.02, 0.05, 0.028), "dark", -14.0)


## The spent shell flying out of the shotgun to the right while it is pumped.
func _shell(frame: int) -> Node3D:
	var path := {4: [Vector3(0.03, 0.025, 0.0), 60.0], 5: [Vector3(0.075, 0.045, 0.01), 80.0], 6: [Vector3(0.14, 0.06, 0.03), 140.0]}
	if not path.has(frame):
		return null
	var port := _gun.global_transform * (_fix.affine_inverse() * Vector3(0.03, 0.0, 0.5))
	var step: Array = path[frame]
	var shell := Node3D.new()
	_view.add_child(shell)
	shell.position = port + (step[0] as Vector3)
	shell.rotation_degrees = Vector3(0, 70, -float(step[1]))
	_pipe(Vector3(0, -0.022, 0), Vector3(0, 0.014, 0), 0.0105, "red", shell)
	_pipe(Vector3(0, 0.014, 0), Vector3(0, 0.026, 0), 0.0112, "brass", shell)
	return shell


# ---------- the hand ----------

## A bare hand round a bar: the palm on the bar's -y face, four fingers up its
## `side` face (+z for 1, -z for -1) and over the top, the thumb on the far face,
## then a bare wrist and a rolled-up sleeve going down to the elbow (an offset
## from the wrist in the eye's space). `grip` sits in the bar's middle with x
## along it towards the forefinger; `half` is the bar's half size.
func _hand(grip: Node3D, half: Vector3, side: float, elbow_by: Vector3, thumb := []) -> void:
	var top := half.y
	var w := half.z * side
	_lump(grip, Vector3(0.0, -top - 0.016, side * 0.004), Vector3(0.09, 0.034, 2.0 * half.z + 0.019), _skin)  # the palm
	var fingers := [[0.031, [0.042, 0.025, 0.021], 0.0098], [0.01, [0.046, 0.028, 0.022], 0.0102],
			[-0.012, [0.043, 0.027, 0.021], 0.0097], [-0.032, [0.034, 0.021, 0.018], 0.0088]]
	for f: Array in fingers:  # forefinger in front, nearest the muzzle
		var at := Vector3(f[0], -top - 0.012, w + side * 0.012)
		var lengths: Array = f[1]
		_lump(grip, at, Vector3(0.024, 0.026, 0.024), _skin)  # the knuckle
		for k in 3:
			var turn := deg_to_rad([-12.0, 28.0, 62.0][k])  # up the side, then in over it
			var dir := Vector3(0, cos(turn), -sin(turn) * side)
			var to := at + dir * float(lengths[k])
			var r: float = float(f[2]) * [1.0, 0.95, 0.88][k]
			_bone(grip, at, to, r, _skin)
			if k < 2:
				_lump(grip, to, Vector3.ONE * r * 2.3, _skin)  # the joint
			else:  # the nail, on the back of the tip
				var out := Vector3(0, sin(turn), cos(turn) * side)
				_lump(grip, to - dir * 0.003 + out * r * 0.72, Vector3(r * 1.5, r * 0.5, r * 1.8), _nail,
						Basis(Vector3.RIGHT, out, Vector3.RIGHT.cross(out)))
			at = to
	if thumb.is_empty():
		thumb = [Vector3(0.02, -top - 0.006, -w), Vector3(0.05, -top + 0.014, -w - side * 0.004), Vector3(0.078, -top + 0.03, -w)]
	for k in thumb.size() - 1:
		_bone(grip, thumb[k], thumb[k + 1], [0.0118, 0.0105][k], _skin)
	var wrist := Vector3(-0.02, -top - 0.035, -side * 0.01)
	var eye := grip.global_transform  # the elbow is low and close
	var elbow := eye.affine_inverse() * (eye * wrist + elbow_by)
	var along := (elbow - wrist).normalized()
	_bone(grip, wrist - along * 0.02, wrist + along * 0.1, 0.029, _skin, 0.034)  # the forearm
	_bone(grip, wrist + along * 0.09, wrist + along * 0.13, 0.04, _stuff(CUFF, 3), 0.042)  # the rolled edge
	_bone(grip, wrist + along * 0.12, elbow, 0.039, _stuff(SLEEVE, 4), 0.05)  # the sleeve


## A material with a little pixel grain, from a few colours. Its edges turn
## dark, so fingers lying side by side still read as fingers.
func _stuff(colors: Array, seed_no: int) -> ShaderMaterial:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_no
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	for y in 16:
		for x in 16:
			img.set_pixel(x, y, Color(colors[rng.randi_range(0, colors.size() - 1)]))
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2D tex : filter_nearest;
void fragment() {
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = texture(tex, UV).rgb * mix(1.0, 0.6, smoothstep(0.6, 0.98, edge));
	ROUGHNESS = 1.0;
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mat.set_shader_parameter("tex", ImageTexture.create_from_image(img))
	return mat


## A rounded piece from a to b: a capsule, or a cone of a sleeve if `far` is given.
func _bone(parent: Node3D, a: Vector3, b: Vector3, r: float, mat: Material, far := 0.0) -> void:
	var mi := MeshInstance3D.new()
	var length := a.distance_to(b)
	if far > 0.0:
		var m := CylinderMesh.new()
		m.bottom_radius = r
		m.top_radius = far
		m.height = length
		m.radial_segments = 12
		m.rings = 1
		mi.mesh = m
	else:
		var m := CapsuleMesh.new()
		m.radius = r
		m.height = length + 2.0 * r
		m.radial_segments = 10
		m.rings = 3
		mi.mesh = m
	mi.material_override = mat
	mi.transform = Transform3D(_along(b - a), (a + b) / 2.0)
	parent.add_child(mi)


## A soft lump: a squashed ball of the given size.
func _lump(parent: Node3D, at: Vector3, size: Vector3, mat: Material, turned := Basis.IDENTITY) -> void:
	var mi := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 0.5
	m.height = 1.0
	m.radial_segments = 12
	m.rings = 6
	mi.mesh = m
	mi.material_override = mat
	mi.transform = Transform3D(turned * Basis.from_scale(size), at)
	parent.add_child(mi)


# ---------- the shapes the guns are built from ----------

## A block of `half` size, tipped about x by `tip` degrees.
func _block(at: Vector3, half: Vector3, paint: String, tip := 0.0) -> void:
	_put(_rounded(half, minf(0.01, half[half.min_axis_index()] * 0.7)), Transform3D(Basis(Vector3.RIGHT, deg_to_rad(tip)), at), paint, _gun)


## A box with its edges rounded by `r`, as the clay's boxes are.
func _rounded(half: Vector3, r: float) -> ArrayMesh:
	var box := BoxMesh.new()
	box.size = half * 2.0
	box.subdivide_width = 5
	box.subdivide_height = 5
	box.subdivide_depth = 5
	var arrays := box.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var inner := half - Vector3.ONE * r
	for i in points.size():
		var p := points[i]
		var core := p.clamp(-inner, inner)
		var n := (p - core).normalized() if p.distance_to(core) > 1e-6 else normals[i]
		points[i] = core + n * r
		normals[i] = n
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TANGENT] = null
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


## A cylinder from a to b.
func _pipe(a: Vector3, b: Vector3, r: float, paint: String, parent: Node3D = null) -> void:
	_rod(a, b, r, r, paint, parent)


## A cone from a (radius ra) to b (radius rb), rounded at both ends.
func _rod(a: Vector3, b: Vector3, ra: float, rb: float, paint: String, parent: Node3D = null) -> void:
	var m := CylinderMesh.new()
	m.bottom_radius = ra
	m.top_radius = rb
	m.height = a.distance_to(b)
	m.radial_segments = 16
	m.rings = 1
	_put(m, Transform3D(_along(b - a), (a + b) / 2.0), paint, parent if parent else _gun)


func _knob(at: Vector3, r: float, paint: String) -> void:
	var m := SphereMesh.new()
	m.radius = r
	m.height = 2.0 * r
	m.radial_segments = 14
	m.rings = 7
	_put(m, Transform3D(Basis.IDENTITY, at), paint, _gun)


func _put(mesh: Mesh, t: Transform3D, paint: String, parent: Node3D) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _paint(paint)
	mi.transform = t
	parent.add_child(mi)


## A basis whose y runs along `dir`.
func _along(dir: Vector3) -> Basis:
	var y := dir.normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	return Basis(x, y, x.cross(y))


## Shading in steps of a palette, with the clay's light, grain and dither;
## a glowing paint never goes dark.
func _paint(name: String) -> ShaderMaterial:
	if _paints.has(name):
		return _paints[name]
	if not _ramp:
		_ramp = Shader.new()
		_ramp.code = """shader_type spatial;
render_mode unshaded;
uniform sampler2D ramp : source_color, filter_nearest;
uniform float steps = 5.0;
uniform bool glow = false;
uniform mat4 to_gun;  // from the eye's space to the gun's own frame
uniform mat4 rest;  // from the gun's own frame to the eye's space, as the gun is at rest
uniform bool held;
const float BAYER[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
void fragment() {
	vec3 n = normalize(NORMAL);
	vec3 p = (to_gun * INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// lit and seen as at rest, so a kick does not change the shading
	vec3 w = normalize(mat3(rest) * mat3(to_gun) * (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 seen = held ? normalize(-(rest * vec4(p, 1.0)).xyz) : (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	float facing = clamp(dot(w, seen), 0.0, 1.0);
	float shade = 0.1 + 0.72 * clamp(dot(w, normalize(vec3(-0.45, 0.85, 0.5))), 0.0, 1.0) + 0.14 * facing + 0.1 * clamp(w.y, 0.0, 1.0);
	shade += 0.04 * sin(p.x * 41.0 + 2.0 * sin(p.y * 23.0)) * sin(p.y * 37.0 + 2.0 * sin(p.z * 29.0)) * sin(p.z * 43.0 + p.x * 17.0);
	shade -= 0.12 * smoothstep(0.6, 0.95, 1.0 - facing);
	ivec2 q = ivec2(FRAGCOORD.xy) % 4;
	float d = (BAYER[q.y * 4 + q.x] + 0.5) / 16.0 - 0.5;
	if (glow) {
		shade = max(shade, 0.62);
	}
	float s = clamp(floor(shade * steps + d * 0.55), 0.0, steps - 1.0);
	ALBEDO = texture(ramp, vec2((s + 0.5) / steps, 0.5)).rgb;
}"""
	var colors: PackedStringArray = (PAINT[name] as String).split(" ")
	var img := Image.create(colors.size(), 1, false, Image.FORMAT_RGBA8)
	for i in colors.size():
		img.set_pixel(i, 0, Color(colors[i]))
	var mat := ShaderMaterial.new()
	mat.shader = _ramp
	mat.set_shader_parameter("ramp", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("steps", float(colors.size()))
	mat.set_shader_parameter("glow", name in GLOWS)
	_paints[name] = mat
	return mat


# ---------- placing and taking pictures ----------

## Where the gun's own frame goes for a frame: the muzzle at `muzzle`, the
## barrel towards AIM, turned about it by `roll`; a kick pushes it back and lifts
## the muzzle, `lean` tips it over to the left about the shoulder.
func _aim(muzzle: Vector3, kick: float, roll: float, lean: float) -> Transform3D:
	var fwd := (AIM - muzzle).normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var b := Basis(right, right.cross(fwd), -fwd).rotated(fwd, deg_to_rad(roll))
	var t := Transform3D(b, muzzle)
	var pivot := muzzle - fwd * 0.7 + Vector3(0.06, -0.12, 0)  # the shoulder
	var turn := Basis(Vector3.RIGHT, deg_to_rad(1.6 * kick)) * Basis(Vector3.BACK, deg_to_rad(lean))
	t = Transform3D(turn, Vector3.ZERO) * t.translated(-pivot)
	return t.translated(pivot + Vector3(0, -0.004 * kick, 0.03 * kick))


## Lying on the floor: from the right side and a little above, the muzzle to
## the right, 62 pixels a metre.
func _side(name: String) -> void:
	_build(name, 0.0, 0, false)
	_view.size = Vector2i(64, 26)
	_gun.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3.ZERO) * _fix
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = 26.0 / 62.0
	_view.add_child(cam)
	cam.current = true
	var mid := _gun.transform * _box().get_center()
	cam.look_at_from_position(mid + Vector3(0, sin(deg_to_rad(14.0)), cos(deg_to_rad(14.0))) * 2.0, mid)
	var shot := await _picture()
	shot.save_png(ProjectSettings.globalize_path("res://tools/models/gun_%s_side.png" % name))
	cam.free()


## The guns are shaded as they are at `rest` (in the eye's space), so their
## light does not flicker between frames; the side view has no rest pose.
func _picture(rest = null) -> Image:
	var to_gun := Projection(_gun.global_transform.affine_inverse())
	for mat: ShaderMaterial in _paints.values():
		mat.set_shader_parameter("to_gun", to_gun)
		mat.set_shader_parameter("rest", Projection(rest if rest is Transform3D else _gun.global_transform))
		mat.set_shader_parameter("held", rest is Transform3D)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := _view.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	return img


## The gun's size in its own frame.
func _box() -> AABB:
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in _gun.find_children("*", "MeshInstance3D", true, false):
		var b := _gun.global_transform.affine_inverse() * mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box
