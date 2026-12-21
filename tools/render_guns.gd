extends SceneTree
## Draws the weapons in hand from 3D models, as in the old shooters: in the
## middle of the view, the barrel pointing at the crosshair far away, so the gun
## narrows into the distance, with a bare hand on it; and the side views of the
## ones that lie on the floor.
##   godot --path . --position -4000,-4000 -s res://tools/render_guns.gd [-- name ...]
## Writes tools/models/<name>_gun.png (the frames in a row) and
## gun_<name>_side.png; `make_weapons.py` adds the outline and the flash.
## The guns are built here from simple shapes and shaded in steps of their palettes.

const H := 156  # one frame is as tall as the other weapon pictures
const F := 307.5  # pixels per unit at one metre
const VIEW := 336  # the whole picture the frame is cut from
const TOP := 178  # and where the cut begins
const AIM := Vector3(0, 0, -25)  # the barrel points here, far behind the crosshair

## name: [frame width, where the muzzle is, frames of (kick, pump, hot, roll, lean)];
## roll turns the gun about its barrel, lean tips it to the left (degrees).
## make_weapons.py lists the same frames with their flashes.
const GUNS := {
	"pistol": [180, Vector3(0, -0.12, -0.84), [[0, 0, 0, 0, 0], [1, 0.8, 0, 0, 0], [1.6, 1, 0, 0, 0], [0.6, 0.3, 0, 0, 0]]],
	"shotgun": [216, Vector3(0, -0.11, -0.8), [[0, 0, 0, 0, 0], [1.4, 0, 0, 0, 0], [2.4, 0, 0, 0, 0], [1.2, 0.1, 0, -12, 6],
			[0.6, 0.5, 0, -28, 12], [0.4, 1.0, 0, -34, 14], [0.2, 0.6, 0, -26, 10], [0.1, 0.15, 0, -10, 4]]],
	"rifle": [216, Vector3(0, -0.16, -1.0), [[0, 0, 0, 0, 0], [0.5, 1, 0, 0, 0], [0.9, 0.5, 0, 0, 0]]],
	"lance": [216, Vector3(0, -0.16, -1.05), [[0, 0, 0, 0, 0], [0.8, 0, 1, 0, 0], [1.6, 0, 1, 0, 0], [0.8, 0, 2, 0, 0],
			[0.2, 0, 2, 0, 0]]],
	"launcher": [216, Vector3(0, -0.11, -0.9), [[0, 0, 0, 0, 0], [1.6, 0, 0, 0, 0], [2.8, 0, 0, 0, 0], [1.6, 0.35, 0, 0, 0],
			[0.7, 0.75, 0, 0, 0]]],
}
## The clay palettes of make_weapons.py, dark to light
const PAINT := {
	"gun": "07080a 13161a 20262b 303940 434e56 5a6770 76858e 98a6ac c4d0d2", "dark": "040405 0a0c0e 121518 1c2024 292e33 3a4147 535c62",
	"steel": "16191c 2b3135 454e54 65727a 8a989e b2bfc2 dfe8e6",
	"brass": "241404 4a2e0a 7a5216 aa7a22 d4a236 f2cc62 fff0a8", "olive": "080b05 161e0d 27321a 3a4a22 52662e 6d843e 8ea356 b4c47c",
	"red": "1a0404 3c0a08 641410 902219 ba3a28 dc6444 f29a74", "wood": "140904 2a150a 452412 63371c 83502a a46e3e c4925c",
	"walnut": "0c0502 1a0c05 2c160a 432411 5c3519", "bone": "3c362c 6c6250 9c907a c8bca2 ece4cc",
	"rubber": "050506 0d0e10 17191c 24272b 343940", "skin": "3a1a12 5c2e1f 7e4631 9e6146 ba7d5d d29b78 e8bd9c", "nail": "7c4a3a a87460 cc9c86 ecc8b4",
	"cloth": "0c0f08 191e12 282f1c 384228 4b5736 616e48", "cuff": "0a0d06 151a0e 222816 313a20",
	"cyan": "0f6f80 2fc0cc 9af6f6 f0ffff", "amber": "a05010 ffb02e ffe9a0", "lime": "3c8a10 8ae02c e4ffa0",
}
const GLOWS := ["cyan", "amber", "lime"]
const METAL := ["gun", "dark", "steel", "brass", "olive", "red"]  # these shine and are worn at the edges

const STROKE := 0.11  # how far the pump goes back
## The pump: half its length, height, width
const FOREND := Vector3(0.085, 0.036, 0.036)

## A hand under a bar: x along it to the muzzle, y up, z to the right
const SUPPORT := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))

var _view := SubViewport.new()
var _gun: Node3D
var _fix := Transform3D.IDENTITY  # from the gun's own frame to the one with the muzzle at 0 and the barrel along -z
var _pump: Node3D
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
	_skin = _paint("skin")
	_nail = _paint("nail")
	var names := Array(OS.get_cmdline_user_args())
	if names.is_empty():
		names = GUNS.keys()
	await process_frame
	for name: String in names:
		await _held(name)
	for name: String in names:
		if name != "pistol":  # the first gun is never found on the floor
			await _side(name, Vector2i(64, 26), 62.0, "gun_%s_side")
		await _side(name, Vector2i(128, 40), 190.0 if name == "pistol" else 138.0, "%s_icon")
	quit()


func _held(name: String) -> void:
	var spec: Array = GUNS[name]
	var w: int = spec[0]
	var muzzle: Vector3 = spec[1]
	var frames: Array = spec[2]
	_view.size = Vector2i(w, VIEW)
	var cam := Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = rad_to_deg(2.0 * atan(VIEW / 2.0 / F))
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
		strip.blit_rect(shot, Rect2i(0, TOP, w, H), Vector2i(w * i, 0))
		if shell:
			shell.free()
	print("%s: muzzle at %s in a frame" % [name, (cam.unproject_position(muzzle) - Vector2(0, TOP)).round()])
	strip.save_png(ProjectSettings.globalize_path("res://tools/models/%s_gun.png" % name))
	cam.free()


## The gun at rest, then its hand, which hangs on the gun (or on the pump) and
## so follows it.
func _build(name: String, pump: float, hot: int, hands: bool) -> void:
	if _gun:
		_gun.free()
	_fix = Transform3D.IDENTITY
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
			grip.basis = SUPPORT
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

## A pump gun: a barrel in a shield with holes, a tube under it, shells on its side.
func _shotgun(pump: float, _hot: int) -> void:
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.5), 0.021, "gun")
	_pipe(Vector3(0, 0, -0.004), Vector3(0, 0, 0.034), 0.025, "steel")
	_pipe(Vector3(0, 0, 0.07), Vector3(0, 0, 0.47), 0.0285, "gun")  # the shield
	for zz: float in [0.066, 0.45]:
		_pipe(Vector3(0, 0, zz), Vector3(0, 0, zz + 0.018), 0.031, "steel")
	for i in 7:
		for sd: float in [-1.0, 1.0]:
			_oval(Vector3(sd * 0.0175, 0.0205, 0.115 + i * 0.05), Vector3(0.0085, 0.0085, 0.016), "dark")
	_block(Vector3(0, 0.0315, 0.26), Vector3(0.0048, 0.0045, 0.2), "dark")  # the rib
	_knob(Vector3(0, 0.038, 0.02), 0.0075, "amber")
	_block(Vector3(0, 0.029, 0.02), Vector3(0.0045, 0.008, 0.012), "dark")
	_pipe(Vector3(0, -0.05, 0.02), Vector3(0, -0.05, 0.5), 0.019, "dark")  # the tube
	_pipe(Vector3(0, -0.05, 0.005), Vector3(0, -0.05, 0.04), 0.0225, "steel")
	_block(Vector3(0, -0.026, 0.085), Vector3(0.012, 0.03, 0.011), "steel")
	_pump = Node3D.new()
	_gun.add_child(_pump)
	_pump.position = Vector3(0, -0.05, 0.26 + STROKE * pump)
	_pipe(Vector3(0, 0, -0.088), Vector3(0, 0, 0.088), 0.035, "wood", _pump)
	for i in 8:
		_pipe(Vector3(0, 0, -0.074 + i * 0.02), Vector3(0, 0, -0.066 + i * 0.02), 0.0372, "walnut", _pump)
	_block(Vector3(0, -0.018, 0.59), Vector3(0.036, 0.047, 0.105), "gun")  # the receiver
	_block(Vector3(0, 0.03, 0.59), Vector3(0.024, 0.006, 0.1), "steel")
	_block(Vector3(0, 0.036, 0.6), Vector3(0.011, 0.005, 0.085), "dark")
	for i in 8:
		_block(Vector3(0, 0.042, 0.525 + i * 0.021), Vector3(0.0125, 0.003, 0.006), "gun")
	_block(Vector3(0.0345, 0.008, 0.575), Vector3(0.004, 0.018, 0.045), "dark")  # where the shells fly out
	_pipe(Vector3(0.034, 0.008, 0.54 + 0.05 * pump), Vector3(0.034, 0.008, 0.59 + 0.05 * pump), 0.0125, "steel")
	_block(Vector3(-0.039, -0.012, 0.585), Vector3(0.005, 0.03, 0.085), "rubber")  # the spare shells
	for i in 5:
		var z := 0.519 + i * 0.033
		_pipe(Vector3(-0.052, -0.048, z), Vector3(-0.052, 0.012, z), 0.0125, "red")
		_pipe(Vector3(-0.052, 0.012, z), Vector3(-0.052, 0.026, z), 0.0135, "brass")
		_pipe(Vector3(-0.052, 0.026, z), Vector3(-0.052, 0.0275, z), 0.005, "steel")
	_block(Vector3(-0.056, -0.012, 0.585), Vector3(0.011, 0.007, 0.086), "rubber")
	for sd: float in [-1.0, 1.0]:
		for z: float in [0.51, 0.67]:
			_knob(Vector3(sd * 0.018, 0.0365, z), 0.0042, "dark")
	_rod(Vector3(0, -0.03, 0.69), Vector3(0, -0.075, 0.86), 0.031, 0.036, "wood")


func _pistol(pump: float, _hot: int) -> void:
	var back := pump * 0.055
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.2), 0.0145, "steel")
	_pipe(Vector3(0, 0, -0.002), Vector3(0, 0, 0.0), 0.009, "dark")
	_block(Vector3(0, -0.026, 0.22), Vector3(0.0215, 0.012, 0.19), "dark")  # the frame
	_block(Vector3(0, -0.04, 0.1), Vector3(0.015, 0.009, 0.05), "rubber")
	_block(Vector3(0, 0, 0.225 + back), Vector3(0.027, 0.024, 0.2), "gun")  # the slide
	_block(Vector3(0, 0.0225, 0.215 + back), Vector3(0.0165, 0.0055, 0.19), "steel")
	for i in 3:  # windows in the slide: the barrel shows
		_block(Vector3(0, 0.0275, 0.075 + i * 0.034 + back), Vector3(0.0085, 0.0015, 0.011), "dark")
		_block(Vector3(0, 0.0282, 0.075 + i * 0.034 + back), Vector3(0.0045, 0.0014, 0.009), "brass")
	_block(Vector3(0.0125, 0.0225, 0.225 + back), Vector3(0.0125, 0.0065, 0.036), "dark")
	_pipe(Vector3(0.011, 0.0235, 0.198), Vector3(0.011, 0.0235, 0.25), 0.0062, "brass")
	for i in 7:  # the grooves to pull it by
		_block(Vector3(0, 0.0005, 0.315 + i * 0.0135 + back), Vector3(0.0283, 0.0245, 0.0028), "dark")
	for sd: float in [-1.0, 1.0]:
		_block(Vector3(sd * 0.0275, 0.004, 0.15 + back), Vector3(0.0015, 0.004, 0.08), "red")
		_block(Vector3(sd * 0.0155, 0.034, 0.405 + back), Vector3(0.0075, 0.011, 0.012), "dark")  # the rear sight
		_knob(Vector3(sd * 0.0155, 0.0375, 0.4175 + back), 0.0042, "lime")
		_block(Vector3(sd * 0.0215, -0.078, 0.353), Vector3(0.0045, 0.045, 0.028), "wood", -14.0)
		_knob(Vector3(sd * 0.0265, -0.05, 0.345), 0.0042, "steel")
	_block(Vector3(0, 0.034, 0.035 + back), Vector3(0.0045, 0.011, 0.012), "dark")
	_knob(Vector3(0, 0.0405, 0.0455 + back), 0.0042, "lime")
	_block(Vector3(0, -0.002, 0.426 + back), Vector3(0.021, 0.0185, 0.004), "dark")  # the back with its charge meter
	_block(Vector3(0, -0.005, 0.431 + back), Vector3(0.0145, 0.0105, 0.0025), "cyan")
	for i in 3:
		_block(Vector3(-0.0072 + i * 0.0072, -0.005, 0.434 + back), Vector3(0.0007, 0.0105, 0.001), "dark")
	_block(Vector3(0, 0.016, 0.438), Vector3(0.0055, 0.0085, 0.007), "steel", 20.0)  # the hammer
	_block(Vector3(0, -0.037, 0.4), Vector3(0.017, 0.006, 0.028), "dark", 12.0)
	_block(Vector3(0, -0.033, 0.29), Vector3(0.006, 0.01, 0.03), "dark")
	_block(Vector3(0, -0.076, 0.352), Vector3(0.0205, 0.062, 0.035), "rubber", -14.0)  # the grip
	_block(Vector3(0, -0.142, 0.37), Vector3(0.025, 0.009, 0.04), "steel", -14.0)


## A stubby automatic: a brake at the muzzle, a shroud with slots, a drum on
## its left, a counter on its back.
func _rifle(pump: float, _hot: int) -> void:
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.36), 0.013, "steel")
	_block(Vector3(0, 0, 0.028), Vector3(0.021, 0.019, 0.03), "dark")  # the brake
	for i in 3:
		_block(Vector3(0, 0.001, 0.01 + i * 0.017), Vector3(0.0218, 0.0125, 0.0035), "steel")
	_pipe(Vector3(0, 0, 0.075), Vector3(0, 0, 0.35), 0.0265, "gun")
	for i in 6:
		for sd: float in [-1.0, 1.0]:
			_block(Vector3(sd * 0.0155, 0.02, 0.105 + i * 0.041), Vector3(0.006, 0.006, 0.013), "dark")
			_block(Vector3(sd * 0.026, 0.0, 0.105 + i * 0.041), Vector3(0.003, 0.008, 0.013), "brass")  # the coils inside
	_pipe(Vector3(0, 0, 0.07), Vector3(0, 0, 0.086), 0.0305, "steel")
	_pipe(Vector3(0, 0, 0.33), Vector3(0, 0, 0.352), 0.034, "dark")
	_block(Vector3(0, -0.028, 0.51), Vector3(0.043, 0.041, 0.165), "gun")
	_block(Vector3(0, 0.0125, 0.43), Vector3(0.031, 0.007, 0.075), "steel")
	_block(Vector3(0, 0.021, 0.49), Vector3(0.0125, 0.008, 0.135), "dark")  # the rail
	for i in 9:
		_block(Vector3(0, 0.03, 0.37 + i * 0.022), Vector3(0.0145, 0.003, 0.0065), "gun")
	for sd: float in [-1.0, 1.0]:
		_block(Vector3(sd * 0.0435, -0.012, 0.46), Vector3(0.0045, 0.012, 0.1), "dark")
		for i in 5:
			_block(Vector3(sd * 0.045, -0.012, 0.385 + i * 0.026), Vector3(0.0045, 0.0085, 0.005), "steel")
		_block(Vector3(sd * 0.046, -0.044, 0.52), Vector3(0.0045, 0.0045, 0.09), "amber")
		for z: float in [0.36, 0.6]:
			_knob(Vector3(sd * 0.034, 0.0135, z), 0.0048, "steel")
		_block(Vector3(sd * 0.0145, 0.05, 0.585), Vector3(0.003, 0.014, 0.008), "dark")  # the rear sight
	_block(Vector3(0, 0.03, 0.04), Vector3(0.004, 0.014, 0.008), "dark")  # the front sight
	_knob(Vector3(0, 0.044, 0.045), 0.005, "amber")
	_block(Vector3(0.05, 0.004, 0.41 + pump * 0.055), Vector3(0.016, 0.0055, 0.007), "steel")  # the bolt
	_block(Vector3(0, 0.032, 0.635), Vector3(0.033, 0.021, 0.006), "dark", -55.0)  # the counter, turned to the eye
	_block(Vector3(0, 0.034, 0.639), Vector3(0.024, 0.0135, 0.003), "amber", -55.0)
	for i in 4:
		_block(Vector3(-0.0145 + i * 0.0097, 0.0355, 0.6405), Vector3(0.0018, 0.0095, 0.002), "dark", -55.0)
	_pipe(Vector3(-0.078, -0.045, 0.435), Vector3(-0.078, -0.045, 0.535), 0.05, "olive")  # the drum
	for z: float in [0.43, 0.48, 0.525]:
		_pipe(Vector3(-0.078, -0.045, z), Vector3(-0.078, -0.045, z + 0.012), 0.053, "dark")
	_pipe(Vector3(-0.078, -0.045, 0.537), Vector3(-0.078, -0.045, 0.545), 0.032, "steel")
	_knob(Vector3(-0.078, -0.045, 0.546), 0.011, "brass")
	for i in 6:
		var a := i * TAU / 6.0
		_knob(Vector3(-0.078 + cos(a) * 0.041, -0.045 + sin(a) * 0.041, 0.537), 0.0062, "brass")
	for i in 4:  # rounds on their way in
		_pipe(Vector3(-0.05 + i * 0.008, 0.004 - i * 0.001, 0.45), Vector3(-0.05 + i * 0.008, 0.004 - i * 0.001, 0.505), 0.0068, "brass")
	_rod(Vector3(0.03, 0.006, 0.36), Vector3(0.036, 0.012, 0.58), 0.0052, 0.0052, "red")  # a cable
	_block(Vector3(0, -0.054, 0.3), Vector3(0.03, 0.016, 0.08), "rubber")
	_block(Vector3(0, -0.004, 0.685), Vector3(0.036, 0.024, 0.006), "dark")
	for i in 4:
		_block(Vector3(0, 0.012 - i * 0.01, 0.691), Vector3(0.026, 0.0026, 0.002), "steel")
	_block(Vector3(0, -0.084, 0.6), Vector3(0.02, 0.05, 0.028), "rubber", -14.0)
	_block(Vector3(0.056, -0.04, 0.4), Vector3(0.016, 0.01, 0.016), "dark")  # the side handle
	_block(Vector3(0.078, -0.072, 0.4), Vector3(0.014, 0.045, 0.019), "rubber", -10.0)


## The volt lance: two prongs with a caged discharge between them; `hot` is
## idle, charged or spent.
func _lance(_pump_by: float, hot: int) -> void:
	for sd: float in [-1.0, 1.0]:
		var bend := Vector3(sd * 0.068, 0, 0.24)
		_rod(Vector3(sd * 0.05, -0.012, 0.52), bend, 0.02, 0.0165, "steel")
		_rod(bend, Vector3(sd * 0.03, 0.008, 0), 0.0165, 0.0045, "steel")
		_knob(bend, 0.019, "gun")
		_knob(Vector3(sd * 0.03, 0.008, 0), 0.0075, "cyan")
		for i in 9:  # the windings
			_pipe(Vector3(sd * (0.0545 + i * 0.0014), -0.0085 + i * 0.0006, 0.462 - i * 0.021), Vector3(sd * (0.0552 + i * 0.0014), -0.008 + i * 0.0006, 0.451 - i * 0.021),
					0.0262, "brass" if i % 3 != 2 else "dark")
		_rod(Vector3(sd * 0.08, -0.022, 0.5), Vector3(sd * 0.085, -0.03, 0.7), 0.0165, 0.0165, "red")  # the tanks
		_knob(Vector3(sd * 0.08, -0.022, 0.5), 0.017, "steel")
		for z: float in [0.54, 0.62]:
			_pipe(Vector3(sd * 0.0815, -0.0245, z), Vector3(sd * 0.082, -0.025, z + 0.014), 0.019, "dark")
		_rod(Vector3(sd * 0.078, -0.008, 0.49), Vector3(sd * 0.05, 0.02, 0.44), 0.0055, 0.0055, "rubber")  # hoses
		_rod(Vector3(sd * 0.05, 0.02, 0.44), Vector3(sd * 0.034, 0.03, 0.53), 0.0055, 0.0055, "rubber")
		_block(Vector3(sd * 0.052, 0.0265, 0.62), Vector3(0.011, 0.0045, 0.09), "steel")
		for z: float in [0.545, 0.62, 0.695]:
			_knob(Vector3(sd * 0.052, 0.032, z), 0.0052, "dark")
	var glow: float = [0.02, 0.034, 0.013][hot]
	for i in 4:
		_knob(Vector3(0, 0, 0.12 + i * 0.1), glow * (0.7 + 0.15 * i), "cyan")
	_rod(Vector3(0, 0, 0.12), Vector3(0, 0, 0.5), glow * 0.4, glow * 0.5, "cyan")
	for i in 3:  # the cage
		_block(Vector3(0, -0.006, 0.27 + i * 0.075), Vector3(0.058, 0.0045, 0.0045), "dark")
	_block(Vector3(0, -0.018, 0.62), Vector3(0.07, 0.044, 0.12), "gun")
	_block(Vector3(0, 0.028, 0.61), Vector3(0.036, 0.01, 0.1), "dark")
	for i in 5:
		_block(Vector3(0, 0.0365, 0.533 + i * 0.03), Vector3(0.0265, 0.005, 0.0085), "cyan")
	_block(Vector3(0, 0.036, 0.692), Vector3(0.03, 0.004, 0.012), "steel")
	_knob(Vector3(-0.016, 0.041, 0.692), 0.0055, "red")
	_knob(Vector3(0.0, 0.041, 0.692), 0.0055, "lime")
	_knob(Vector3(0.016, 0.041, 0.692), 0.0055, "amber")
	_block(Vector3(0, -0.012, 0.74), Vector3(0.05, 0.034, 0.012), "dark")
	_pipe(Vector3(0, -0.012, 0.745), Vector3(0, -0.012, 0.756), 0.024, "cyan")
	_block(Vector3(-0.078, -0.03, 0.58), Vector3(0.012, 0.01, 0.016), "dark")  # the side handle
	_block(Vector3(-0.104, -0.07, 0.58), Vector3(0.014, 0.045, 0.019), "rubber", -10.0)


## A short wide barrel over a drum of five charges; pumping turns the drum.
func _launcher(pump: float, _hot: int) -> void:
	_pipe(Vector3.ZERO, Vector3(0, 0, 0.4), 0.052, "gun")
	_pipe(Vector3(0, 0, 0.4), Vector3(0, 0, 0.402), 0.04, "dark")
	for zz: float in [-0.005, 0.15, 0.33]:
		_pipe(Vector3(0, 0, zz), Vector3(0, 0, zz + 0.03), 0.059, "steel")
		_pipe(Vector3(0, 0, zz + 0.01), Vector3(0, 0, zz + 0.02), 0.0605, "dark")
	_pipe(Vector3(0, 0, 0.05), Vector3(0, 0, 0.125), 0.0545, "olive")
	_pipe(Vector3(0, 0, 0.2), Vector3(0, 0, 0.31), 0.0545, "olive")
	for i in 5:  # a stripe of warning round the barrel
		var a := deg_to_rad(30.0 + i * 30.0)
		_block(Vector3(cos(a) * 0.0525, sin(a) * 0.0525, 0.255), Vector3(0.006, 0.006, 0.02), "amber" if i % 2 == 0 else "dark")
	_block(Vector3(0, 0.057, 0.24), Vector3(0.007, 0.006, 0.13), "dark")  # the rib
	_block(Vector3(0, 0.064, 0.02), Vector3(0.004, 0.012, 0.008), "dark")
	_knob(Vector3(0, 0.076, 0.024), 0.006, "amber")
	for sd: float in [-1.0, 1.0]:  # the ladder of the rear sight
		_block(Vector3(sd * 0.0215, 0.066, 0.37), Vector3(0.004, 0.022, 0.005), "steel")
		for z: float in [0.045, 0.135, 0.32]:
			_knob(Vector3(sd * 0.03, 0.0475, z), 0.0052, "steel")
	_block(Vector3(0, 0.0465, 0.37), Vector3(0.024, 0.0035, 0.007), "dark")
	_pipe(Vector3(0, -0.082, 0.37), Vector3(0, -0.082, 0.51), 0.084, "olive")
	for z: float in [0.366, 0.492]:
		_pipe(Vector3(0, -0.082, z), Vector3(0, -0.082, z + 0.014), 0.0865, "gun")
	for i in 5:
		var a := deg_to_rad(i * 72.0 + 90.0 + pump * 72.0)
		var x := cos(a) * 0.056
		var y := -0.082 + sin(a) * 0.056
		_pipe(Vector3(x, y, 0.5), Vector3(x, y, 0.518), 0.0245, "dark")
		_pipe(Vector3(x, y, 0.5), Vector3(x, y, 0.523), 0.021, "brass")
		_pipe(Vector3(x, y, 0.523), Vector3(x, y, 0.5245), 0.0125, "red")
		_knob(Vector3(x, y, 0.5245), 0.0062, "steel")
		var m := a + deg_to_rad(36.0)
		_pipe(Vector3(cos(m) * 0.082, -0.082 + sin(m) * 0.082, 0.385), Vector3(cos(m) * 0.082, -0.082 + sin(m) * 0.082, 0.488), 0.0105, "dark")
		_knob(Vector3(cos(m) * 0.07, -0.082 + sin(m) * 0.07, 0.507), 0.0052, "steel")
	_pipe(Vector3(0, -0.082, 0.5), Vector3(0, -0.082, 0.535), 0.017, "steel")
	_block(Vector3(0, -0.095, 0.58), Vector3(0.036, 0.034, 0.05), "gun")
	_block(Vector3(0, -0.06, 0.58), Vector3(0.016, 0.005, 0.042), "dark")
	_block(Vector3(-0.05, -0.03, 0.2), Vector3(0.016, 0.012, 0.016), "steel")  # the side handle
	_block(Vector3(-0.078, -0.07, 0.2), Vector3(0.014, 0.045, 0.019), "wood", -10.0)
	_block(Vector3(0, -0.138, 0.6), Vector3(0.02, 0.05, 0.028), "rubber", -14.0)


## The spent shell flying out of the shotgun to the right while it is pumped.
func _shell(frame: int) -> Node3D:
	var path := {4: [Vector3(0.03, 0.025, 0.0), 60.0], 5: [Vector3(0.075, 0.045, 0.01), 80.0], 6: [Vector3(0.14, 0.06, 0.03), 140.0]}
	if not path.has(frame):
		return null
	var port := _gun.global_transform * (_fix.affine_inverse() * Vector3(0.036, 0.008, 0.56))
	var step: Array = path[frame]
	var shell := Node3D.new()
	_view.add_child(shell)
	shell.position = port + (step[0] as Vector3) + Vector3(0, 0, -0.12)
	shell.scale = Vector3.ONE * 0.8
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
	_bone(grip, wrist + along * 0.09, wrist + along * 0.13, 0.04, _paint("cuff"), 0.042)  # the rolled edge
	_bone(grip, wrist + along * 0.12, elbow, 0.039, _paint("cloth"), 0.05)  # the sleeve


## A rounded piece from a to b: a capsule, or a cone of a sleeve if `far` is given.
func _bone(parent: Node3D, a: Vector3, b: Vector3, r: float, mat: Material, far := 0.0) -> void:
	var mi := MeshInstance3D.new()
	var length := a.distance_to(b)
	if far > 0.0:
		var m := CylinderMesh.new()
		m.bottom_radius = r
		m.top_radius = far
		m.height = length
		m.radial_segments = 18
		m.rings = 1
		mi.mesh = m
	else:
		var m := CapsuleMesh.new()
		m.radius = r
		m.height = length + 2.0 * r
		m.radial_segments = 16
		m.rings = 5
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
	m.radial_segments = 18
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
	m.radial_segments = 28
	m.rings = 1
	_put(m, Transform3D(_along(b - a), (a + b) / 2.0), paint, parent if parent else _gun)


func _knob(at: Vector3, r: float, paint: String) -> void:
	var m := SphereMesh.new()
	m.radius = r
	m.height = 2.0 * r
	m.radial_segments = 18
	m.rings = 9
	_put(m, Transform3D(Basis.IDENTITY, at), paint, _gun)


## A ball drawn out: `half` its size each way.
func _oval(at: Vector3, half: Vector3, paint: String) -> void:
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	m.radial_segments = 14
	m.rings = 7
	_put(m, Transform3D(Basis.from_scale(half), at), paint, _gun)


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
uniform bool metal = false;
uniform bool wood = false;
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
	shade += 0.24 * clamp(dot(w, normalize(vec3(0.85, 0.05, 0.4))), 0.0, 1.0);  // a weak light from the right
	shade += 0.04 * sin(p.x * 41.0 + 2.0 * sin(p.y * 23.0)) * sin(p.y * 37.0 + 2.0 * sin(p.z * 29.0)) * sin(p.z * 43.0 + p.x * 17.0);
	shade -= 0.12 * smoothstep(0.6, 0.95, 1.0 - facing);
	if (metal) {  // a shine, and scratches along the gun
		vec3 sun = normalize(vec3(-0.45, 0.85, 0.5));
		shade += 0.42 * pow(max(dot(w, normalize(sun + seen)), 0.0), 26.0);
		float line = fract(sin(dot(floor(vec2(p.x + p.y * 0.7, p.z * 0.09) * 520.0), vec2(12.9898, 78.233))) * 43758.5453);
		shade += (line > 0.93 ? 0.1 : 0.0) - (line < 0.06 ? 0.07 : 0.0);
	}
	if (wood) {
		shade += 0.09 * sin((p.x * 1.3 + p.y) * 420.0 + 3.0 * sin(p.z * 31.0) + 2.0 * sin(p.z * 77.0 + p.x * 90.0));
	}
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
	mat.set_shader_parameter("metal", name in METAL)
	mat.set_shader_parameter("wood", name in ["wood", "walnut"])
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
## the right, `scale` pixels a metre.
func _side(name: String, size: Vector2i, scale: float, file: String) -> void:
	_build(name, 0.0, 0, false)
	_view.size = size
	_gun.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3.ZERO) * _fix
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = size.y / scale
	_view.add_child(cam)
	cam.current = true
	var mid := _gun.transform * _box().get_center()
	cam.look_at_from_position(mid + Vector3(0, sin(deg_to_rad(14.0)), cos(deg_to_rad(14.0))) * 2.0, mid)
	var shot := await _picture()
	shot.save_png(ProjectSettings.globalize_path("res://tools/models/" + file % name + ".png"))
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
