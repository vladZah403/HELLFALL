class_name Solid
extends MeshInstance3D
## The body of a thing near the player: a model from tools/make_models.py, or small cubes from tools/make_solids.py for
## what has none yet. Far away the flat picture is enough.

const GUN := 1.45
const NEAR := 45.0  # metres; beyond them the picture: so far that nobody sees one become the other

const LINE := 26.0  # metres; so near a thing has a dark line round it, as the monsters do

static var _made := {}  # name -> the meshes of its frames
static var _rims := {}  # the same with all corners joined: what the line is made of

var mat := ShaderMaterial.new()
var _frames: Array
var _rim: MeshInstance3D
var _lines: Array


static func knows(which: String) -> bool:
	return which in _made or _modelled(which) or FileAccess.file_exists("res://data/solids/%s.bin" % which)


static func _modelled(which: String) -> bool:
	return ResourceLoader.exists("res://assets/things/%s.glb" % _file(which)) and not "--cubes" in OS.get_cmdline_user_args()


## A weapon on the floor is the one of the workshop.
static func _file(which: String) -> String:
	return which + "_3d" if which.begins_with("gun_") and not which.ends_with("_3d") else which


static func make(which: String) -> Solid:
	var s := Solid.new()
	if not which in _made:
		_made[which] = (_laid(which) if which.begins_with("gun_") else meshes(which)) if _modelled(which) else _load(which)
	s._frames = _made[which]
	s.mesh = s._frames[0]
	if _modelled(which):
		s.mat.shader = preload("res://shaders/model.gdshader")
		s.mat.set_shader_parameter("tex", load("res://assets/things/%s.png" % _file(which)))
		s.mat.set_shader_parameter("relief", load("res://assets/things/%s_n.png" % _file(which)))
	else:
		s.mat.shader = preload("res://shaders/solid.gdshader")
	s.material_override = s.mat
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # it has its round shadow, see Litter
	s.visibility_range_end = NEAR
	if _modelled(which):
		if not which in _rims:
			_rims[which] = s._frames.map(_joined)
		s._rim = MeshInstance3D.new()
		s._lines = _rims[which]
		s._rim.mesh = s._lines[0]
		s._rim.material_override = ShaderMaterial.new()
		s._rim.material_override.shader = preload("res://shaders/beast_line.gdshader")
		s._rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		s._rim.visibility_range_end = LINE
		s.add_child(s._rim)
	return s


## Its corners without what tells them apart, so that each has one way out.
static func _joined(one: Mesh) -> Mesh:
	var from := one.surface_get_arrays(0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for i: int in from[Mesh.ARRAY_INDEX]:
		st.add_vertex(from[Mesh.ARRAY_VERTEX][i])
	st.index()
	st.generate_normals()
	return st.commit()


static var _palette := {}


## A thing that is not at home in this level is painted over in its colours. What glows keeps its own.
func suit(which: String, place: String) -> void:
	if _palette.is_empty():
		_palette = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	if not _palette["tones"].has(place) or not which in _palette["tinted"] or which in _palette["at_home"][place]:
		return
	var tone: Dictionary = _palette["tones"][place]
	mat.set_shader_parameter("deep", Color(tone["deep"]))
	mat.set_shader_parameter("pale", Color(tone["pale"]))
	mat.set_shader_parameter("much", float(tone["much"]) * float(_palette["less"].get(which, 1.0)))


func show_frame(i: int) -> void:
	var one: Mesh = _frames[clampi(i, 0, _frames.size() - 1)]
	if mesh != one:
		mesh = one
		if _rim:
			_rim.mesh = _lines[_frames.find(one)]


## The same, loaded only once.
static func kept(which: String) -> Array:
	if not which in _made:
		_made[which] = meshes(which)
	return _made[which]


## Without parts, larger than in the hand so that one sees it from far, its lowest point on the floor.
static func _laid(which: String) -> Array:
	var one: Mesh = kept(_file(which))[0]
	var box := one.get_aabb()
	var st := SurfaceTool.new()
	st.append_from(one, 0, Transform3D(Basis.from_scale(Vector3.ONE * GUN), -Vector3(box.get_center().x, box.position.y, box.get_center().z) * GUN))
	return [st.commit()]


## The meshes f0, f1 ... of its scene.
static func meshes(which: String) -> Array:
	var scene: Node = (load("res://assets/things/%s.glb" % which) as PackedScene).instantiate()
	var done := []
	while scene.find_child("f%d" % done.size(), true, false):
		done.append((scene.find_child("f%d" % done.size(), true, false) as MeshInstance3D).mesh)
	scene.free()
	return done


static func _load(which: String) -> Array:
	var packed := FileAccess.get_file_as_bytes("res://data/solids/%s.bin" % which)
	var raw := packed.slice(4).decompress(packed.decode_s32(0), FileAccess.COMPRESSION_DEFLATE)
	var at := 4
	var done := []
	for i in raw.decode_s32(0):
		var n := raw.decode_s32(at)
		at += 4
		var parts := []
		parts.resize(Mesh.ARRAY_MAX)
		parts[Mesh.ARRAY_VERTEX] = raw.slice(at, at + n * 12).to_vector3_array()
		parts[Mesh.ARRAY_CUSTOM0] = raw.slice(at + n * 12, at + n * 16)
		parts[Mesh.ARRAY_CUSTOM1] = raw.slice(at + n * 16, at + n * 20)
		at += n * 20
		var order := PackedInt32Array()
		order.resize(n / 4 * 6)
		for f in n / 4:
			for k in 6:
				order[f * 6 + k] = f * 4 + ORDER[k]
		parts[Mesh.ARRAY_INDEX] = order
		var one := ArrayMesh.new()
		var how := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
		one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts, [], {}, how)
		done.append(one)
	return done


const ORDER: Array[int] = [0, 1, 2, 0, 2, 3]
