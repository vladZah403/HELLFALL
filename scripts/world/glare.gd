class_name Glare
extends Node3D
## Light that is seen in the air: a soft shine round the lamps, cones of light in the dust.

const RIM := 20  # corners of a cone

var _halos: Array[Lamps.Lamp] = []
var _shine: MultiMesh
var _beams: Array = []  # [material, lamp]
var thin := 1.0  # of the cones: less where the air itself shows the light
var _own := Config.of("look")


func setup(lamps: Array[Lamps.Lamp]) -> void:
	_halos = lamps.filter(func(l: Lamps.Lamp) -> bool: return l.halo > 0.0)
	_shine = MultiMesh.new()
	_shine.transform_format = MultiMesh.TRANSFORM_3D
	_shine.use_custom_data = true
	_shine.mesh = QuadMesh.new()
	_shine.instance_count = _halos.size()
	for i in _halos.size():
		_shine.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * _halos[i].halo), _halos[i].at))
	var node := MultiMeshInstance3D.new()
	node.multimesh = _shine
	node.material_override = ShaderMaterial.new()
	node.material_override.shader = preload("res://shaders/halo.gdshader")
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	for lamp in lamps:
		if not lamp.beam.is_empty():
			_cone(lamp)


## `beam`: radius at the lamp and at the end, how thick the light is, metres long, metres from the lamp to its start.
func _cone(lamp: Lamps.Lamp) -> void:
	var b := lamp.beam
	var long: float = b[3]
	var mesh := CylinderMesh.new()
	mesh.top_radius = b[1]  # its outside is only the place where the walk through it ends
	mesh.bottom_radius = b[1]
	mesh.height = long
	mesh.radial_segments = RIM
	mesh.rings = 0
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/beam.gdshader")
	mat.set_shader_parameter("near_r", b[0])
	mat.set_shader_parameter("far_r", b[1])
	mat.set_shader_parameter("reach", long)
	mat.set_shader_parameter("strength", b[2])
	mat.set_shader_parameter("blades", float(lamp.blades))
	var way := -lamp.node.basis.z
	var right := lamp.node.basis.x
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = Transform3D(Basis(right, -way, right.cross(-way)), lamp.at + way * (float(b[4]) + long / 2.0))
	add_child(node)
	_beams.append([mat, lamp])


## `turn`: how far the fans have turned.
func tick(turn: float) -> void:
	for i in _halos.size():
		var l := _halos[i]
		var k := l.node.light_energy / maxf(l.power, 0.01) * float(_own["halo"]) if l.node.visible else 0.0
		_shine.set_instance_custom_data(i, Color(l.color.r * k, l.color.g * k, l.color.b * k))
	for b: Array in _beams:
		var l: Lamps.Lamp = b[1]
		var k := l.node.light_energy / maxf(l.power, 0.01) * float(_own["beam"]) * thin if l.node.visible else 0.0
		(b[0] as ShaderMaterial).set_shader_parameter("color", Vector3(l.color.r, l.color.g, l.color.b) * k)
		if l.blades > 0:
			(b[0] as ShaderMaterial).set_shader_parameter("turn", turn)
