class_name Billboard
extends MeshInstance3D
## A flat pixel picture in the 3D world. Its feet are at the node's origin.

const PX_PER_M := 32.0

var mat := ShaderMaterial.new()
var frames := 1
var solid: Solid  # its body, for who is near; not all have one
var beast: Beast  # a monster's body: then the picture is not seen at all
var lit_in := 0  # steps until it is told its light again, see LevelView.shine_on
var _told := {}  # what the shader knows already: telling it again costs as much as the news


func setup(path: String, frame_count := 1, zoom := 1.0, centred := false, rows := 1) -> Billboard:
	var tex: Texture2D = load(path)
	frames = frame_count
	var q := QuadMesh.new()
	q.size = Vector2(float(tex.get_width()) / frame_count, float(tex.get_height()) / rows) / PX_PER_M * zoom
	if not centred:
		q.center_offset = Vector3(0, q.size.y / 2, 0)
	mesh = q
	extra_cull_margin = q.size.x
	mat.shader = preload("res://shaders/sprite.gdshader")
	mat.set_shader_parameter("tex", tex)
	mat.set_shader_parameter("frames", float(frame_count))
	mat.set_shader_parameter("rows", float(rows))
	mat.set_shader_parameter("white", 0.0)
	var relief := path.trim_suffix(".png") + "_n.png"
	if ResourceLoader.exists(relief):
		mat.set_shader_parameter("relief", load(relief))
		mat.set_shader_parameter("solid", 1.0)
	material_override = mat
	return self


## It gets a body to walk round, turned by `turned`; the picture stays for those far away.
func embody(which: String, turned: float) -> void:
	if not Solid.knows(which):
		return
	solid = Solid.make(which)
	solid.rotation.y = turned
	add_child(solid)
	visibility_range_begin = Solid.NEAR


## Another sheet for the same thing, with pixels as large as before.
func wear(tex: Texture2D, relief: Texture2D, frame_count: int, rows: int) -> void:
	var was: Texture2D = mat.get_shader_parameter("tex")
	var q := mesh as QuadMesh
	var pixel := q.size.x / (float(was.get_width()) / frames)
	q.size = Vector2(float(tex.get_width()) / frame_count, float(tex.get_height()) / rows) * pixel
	q.center_offset.y = q.size.y / 2 if q.center_offset.y > 0.0 else 0.0
	extra_cull_margin = q.size.x
	frames = frame_count
	mat.set_shader_parameter("tex", tex)
	mat.set_shader_parameter("relief", relief)
	mat.set_shader_parameter("frames", float(frame_count))
	mat.set_shader_parameter("rows", float(rows))


## A picture `metres` wide, whatever its pixels.
func as_wide(metres: float) -> Billboard:
	var q := mesh as QuadMesh
	q.center_offset *= metres / q.size.x
	q.size *= metres / q.size.x
	extra_cull_margin = metres
	return self


## A film of models: fire, a blast, blood. `metres` wide, without a line round it; `turned`: where it looks.
func filmed(which: String, metres: float, turned := 0.0) -> Billboard:
	as_wide(metres)
	if Solid.knows(which):
		solid = Solid.make(which, false)
		solid.mat.set_shader_parameter("burns", 1.0)
		solid.rotation.y = turned
		solid.scale = Vector3.ONE * metres
		add_child(solid)
		visibility_range_begin = Solid.NEAR
	return self


## It is seen beside the place where it is.
func moved(by: Vector3) -> void:
	tell("shift", by)
	if solid:
		solid.position = by


func show_frame(i: int) -> void:
	if solid:
		solid.show_frame(i)
	tell("frame", float(clampi(i, 0, frames - 1)))


func tell(what: StringName, value: Variant) -> void:
	if _told.get(what) != value:
		_told[what] = value
		mat.set_shader_parameter(what, value)
		if solid and what in [&"faint", &"glow", &"white"]:
			solid.mat.set_shader_parameter(what, value)
		if beast:
			beast.tell(what, value)


## The light that is everywhere around it, and the layer of the lamps that reach it.
func lit(faint: Color, layer := 1) -> void:
	tell("faint", Vector3(faint.r, faint.g, faint.b).snappedf(0.004))
	if layers != layer:  # out of sight for the change: else the engine keeps it tied to the lamps of its last room
		var seen := visible
		visible = false
		layers = layer
		if solid:
			solid.layers = layer
		if beast:
			beast.on_layer(layer)
		visible = seen


func glowing(k: float) -> Billboard:
	tell("glow", k)
	return self
