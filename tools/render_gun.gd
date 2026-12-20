extends SceneTree
## Draws the shotgun from its model: the frames in hand, with the left hand on
## the pump, and the side view for the floor.
##   godot --path . --position -4000,-4000 -s res://tools/render_gun.gd
## Writes tools/models/shotgun_gun.png and gun_shotgun_side.png;
## `make_weapons.py shotgun gun_shotgun` adds the outline and the flash.

const MODEL := "res://assets/models/shotgun02.fbx"
const SKIN := "res://assets/models/shotgun02_texture.png"
const PUMP_SKIN := "res://assets/models/recharge02_texture.png"
const W := 144  # one frame, as for the other weapons
const H := 104
const F := 205.0  # pixels per unit at one metre, as in clay.in_hand
## The model points along +x. In hand its muzzle is here, and its barrel
## comes from the lower right, as if from the right shoulder.
const MUZZLE := Vector3(0.0, -0.13, -0.95)
const ALONG := Vector3(-0.3, 0.08, -0.62)  # the way the barrel points
const ROLL := 55.0  # degrees; the top leans to the right, the pump turns to the eye
const AXIS := 0.565  # the height of the barrel's middle in the model
const TILT := 12.0  # degrees: the model's barrel rises along +x
const STROKE := 0.11  # how far the pump goes back
## The pump in the model's own frame, turned by TILT: half its length, height, width
const FOREND := Vector3(0.092, 0.037, 0.0425)
const GLOVE := ["56432f", "5c4836", "5c4836", "5c4836", "634d3a"]
const KNUCKLE := ["2a221b", "352b22", "3e3228"]
const SLEEVE := ["3b422c", "3f4630", "3f4630", "3f4630", "444b34"]
const CUFF := ["22251a", "2c2f22", "34382a"]
## (kick, pump) of each frame; make_weapons.py lists the same frames
const FRAMES := [[0, 0], [1.4, 0], [2.4, 0], [1.4, 0.15], [0.8, 0.55], [0.5, 1.0], [0.3, 0.6], [0.1, 0.15]]

var _view := SubViewport.new()
var _gun: Node3D
var _pump: MeshInstance3D
var _pump_at := Vector3.ZERO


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
	_gun = (load(MODEL) as PackedScene).instantiate()
	_view.add_child(_gun)
	for mi: MeshInstance3D in _gun.find_children("*", "MeshInstance3D", true, false):
		var mat := StandardMaterial3D.new()
		var pump := String(mi.name).begins_with("recharge")
		mat.albedo_texture = load(PUMP_SKIN if pump else SKIN)
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		mat.roughness = 1.0
		mi.material_override = mat
		if pump:
			_pump = mi
			_pump_at = mi.position
	await process_frame
	await _held()
	await _side()
	quit()


func _held() -> void:
	_view.size = Vector2i(W, 224)
	var cam := Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = rad_to_deg(2.0 * atan(112.0 / F))
	cam.near = 0.02
	_view.add_child(cam)
	cam.current = true
	var tip := _box().end.x
	var strip := Image.create(W * FRAMES.size(), H, false, Image.FORMAT_RGBA8)
	_gun.transform = _hold(tip, Vector3.ZERO)
	var hand := _hand()
	for i in FRAMES.size():
		var kick: float = FRAMES[i][0]
		var pump: float = FRAMES[i][1]
		_gun.transform = _hold(tip, Vector3(0, -0.006 * kick, 0.035 * kick))
		_pump.position = _pump_at - Vector3(cos(deg_to_rad(TILT)), sin(deg_to_rad(TILT)), 0) * STROKE * pump
		var shot := await _picture()
		strip.blit_rect(shot, Rect2i(0, 119, W, H), Vector2i(W * i, 0))
	print("muzzle at %s in a frame" % (cam.unproject_position(MUZZLE) - Vector2(0, 119)).round())
	strip.save_png(ProjectSettings.globalize_path("res://tools/models/shotgun_gun.png"))
	hand.free()
	cam.queue_free()


## The left hand from below the pump: the palm under it, the fingers round its
## far side, the thumb along the near one, a gloved wrist and a sleeve.
## It hangs on the pump, so it goes back and forth with it.
func _hand() -> Node3D:
	var grip := Node3D.new()
	_pump.add_child(grip)
	grip.position = _pump.get_aabb().get_center()
	grip.rotation_degrees = Vector3(0, 0, TILT)
	var glove := _stuff(GLOVE, 1)
	var bottom := -FOREND.y
	_lump(grip, Vector3(0.004, bottom - 0.017, -0.006), Vector3(0.088, 0.03, 0.104), glove)  # the palm
	_lump(grip, Vector3(0.026, bottom - 0.016, -0.04), Vector3(0.05, 0.034, 0.05), glove)  # the ball of the thumb
	var fingers := [[0.031, [0.042, 0.025, 0.021], 0.0095], [0.01, [0.046, 0.028, 0.022], 0.0098],
			[-0.012, [0.043, 0.027, 0.021], 0.0093], [-0.032, [0.034, 0.021, 0.018], 0.0083]]
	for f: Array in fingers:  # forefinger in front, nearest the muzzle
		var at := Vector3(f[0], bottom - 0.012, 0.03)
		var lengths: Array = f[1]
		for k in 3:
			var turn := deg_to_rad([58.0, 100.0, 135.0][k])  # round the corner, up the side, over the top
			var to := at + Vector3(0, sin(turn), cos(turn)) * float(lengths[k])
			_bone(grip, at, to, float(f[2]) * [1.0, 0.95, 0.88][k], glove)
			at = to
		_lump(grip, Vector3(f[0], bottom - 0.012, 0.03), Vector3(0.021, 0.022, 0.022), _stuff(KNUCKLE, 2))
	var thumb := [Vector3(0.018, bottom - 0.008, -0.05), Vector3(0.05, bottom + 0.02, -0.054), Vector3(0.082, bottom + 0.036, -0.052)]
	_bone(grip, thumb[0], thumb[1], 0.0118, glove)
	_bone(grip, thumb[1], thumb[2], 0.0105, glove)
	var wrist := Vector3(-0.012, bottom - 0.024, -0.058)
	var eye := grip.global_transform  # the elbow is low and to the left, as the eye sees it
	var elbow := eye.affine_inverse() * (eye * wrist + Vector3(-0.1, -0.3, 0.2))
	var along := (elbow - wrist).normalized()
	_bone(grip, wrist - along * 0.01, wrist + along * 0.04, 0.031, glove, 0.034)  # the wrist of the glove
	_bone(grip, wrist + along * 0.035, wrist + along * 0.065, 0.037, _stuff(CUFF, 3), 0.038)  # the cuff
	_bone(grip, wrist + along * 0.06, elbow, 0.039, _stuff(SLEEVE, 4), 0.05)  # the sleeve
	return grip


## A material with a little pixel grain, from a few colours.
func _stuff(colors: Array, seed_no: int) -> StandardMaterial3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_no
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	for y in 16:
		for x in 16:
			img.set_pixel(x, y, Color(colors[rng.randi_range(0, colors.size() - 1)]))
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = ImageTexture.create_from_image(img)
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	mat.roughness = 1.0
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
	var y := (b - a).normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	mi.transform = Transform3D(Basis(x, y, x.cross(y)), (a + b) / 2.0)
	parent.add_child(mi)


## A soft lump: a squashed ball of the given size.
func _lump(parent: Node3D, at: Vector3, size: Vector3, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 0.5
	m.height = 1.0
	m.radial_segments = 12
	m.rings = 6
	mi.mesh = m
	mi.material_override = mat
	mi.transform = Transform3D(Basis.from_scale(size), at)
	parent.add_child(mi)


## Lying on the floor: from the side and a little above, 62 pixels a metre.
func _side() -> void:
	_view.size = Vector2i(64, 26)
	_gun.rotation_degrees = Vector3(0, 0, -TILT)  # the barrel level with the floor
	_pump.position = _pump_at
	await process_frame
	var box := _box()
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = 26.0 / 62.0
	_view.add_child(cam)
	cam.current = true
	var mid := _gun.transform * box.get_center()
	cam.look_at_from_position(mid + Vector3(0, sin(deg_to_rad(14.0)), cos(deg_to_rad(14.0))) * 2.0, mid)
	var shot := await _picture()
	shot.save_png(ProjectSettings.globalize_path("res://tools/models/gun_shotgun_side.png"))


## Puts the model's muzzle at MUZZLE, its barrel along ALONG.
func _hold(tip: float, shift: Vector3) -> Transform3D:
	var x := ALONG.normalized()
	var z := x.cross(Vector3.UP).normalized()
	var b := Basis(x, z.cross(x), z).rotated(x, deg_to_rad(ROLL))
	return Transform3D(b, MUZZLE + shift - b * Vector3(tip, AXIS, 0))


func _picture() -> Image:
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := _view.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	return img


func _box() -> AABB:
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in _gun.find_children("*", "MeshInstance3D", true, false):
		var b := _gun.global_transform.affine_inverse() * mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box
