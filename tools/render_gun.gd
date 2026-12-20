extends SceneTree
## Draws the shotgun from its model: the frames in hand (without the arms,
## `make_weapons.py` adds them) and the side view for the floor.
##   godot --path . --position -4000,-4000 -s res://tools/render_gun.gd
## Writes tools/models/shotgun_gun.png, shotgun_hands.json (where the left hand
## holds the pump in each frame, and the muzzle) and gun_shotgun_side.png.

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
	var hands := []
	for i in FRAMES.size():
		var kick: float = FRAMES[i][0]
		var pump: float = FRAMES[i][1]
		_gun.transform = _hold(tip, Vector3(0, -0.006 * kick, 0.035 * kick))
		_pump.position = _pump_at - _pump.get_parent_node_3d().global_basis.inverse() * _gun.global_basis.x * STROKE * pump
		var shot := await _picture()
		strip.blit_rect(shot, Rect2i(0, 119, W, H), Vector2i(W * i, 0))
		var p := _pump.get_aabb()  # in the model: the pump's underside and its side towards the eye
		var mid := p.get_center()
		var t := _pump.global_transform
		hands.append({"palm": _v(t * Vector3(mid.x, p.position.y - 0.035, mid.z)),
				"side": _v(t * Vector3(mid.x, mid.y, p.position.z - 0.012)), "along": _v(_gun.transform.basis.x)})
	var muzzle := cam.unproject_position(MUZZLE)
	muzzle = (muzzle - Vector2(0, 119)).round()
	print("muzzle at %s in a frame" % muzzle)
	var f := FileAccess.open("res://tools/models/shotgun_hands.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"muzzle": [muzzle.x, muzzle.y], "frames": hands}, "  "))
	strip.save_png(ProjectSettings.globalize_path("res://tools/models/shotgun_gun.png"))
	cam.queue_free()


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


func _v(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]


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
