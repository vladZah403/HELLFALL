class_name Faces
extends RefCounted
## Collects the faces of a level and makes meshes of them. A mesh is lit by eight lamps at most,
## so every room gets one for each 8 x 8 metres.

const CHUNK := 8.0

var whole := false  # one mesh for everything: a door, a lift
var _parts := {}  # Vector3i(x, z, room) -> {picture -> [points, normals, tangents, places on the picture, region and shade]}


func _init(in_one := false) -> void:
	whole = in_one


## Four corners in a row, a flat face. `along`: where the picture runs to the right; `own`: region and room;
## `shade`: how open to the light each corner is.
func quad(tex: String, at: Array[Vector3], uv: Array[Vector2], normal: Vector3, along: Vector3, own: Vector2i, shade: Array[float]) -> void:
	bent(tex, at, uv, [normal, normal, normal, normal], along, own, shade)


## The same with a normal for each corner: a piece of something round.
func bent(tex: String, at: Array[Vector3], uv: Array[Vector2], normals: Array[Vector3], along: Vector3, own: Vector2i, shade: Array[float]) -> void:
	var middle := (at[0] + at[2]) / 2
	var key := Vector3i.ZERO if whole else Vector3i(floori(middle.x / CHUNK), floori(middle.z / CHUNK), own.y)
	if not _parts.has(key):
		_parts[key] = {}
	var part: Dictionary = _parts[key]
	if not part.has(tex):
		part[tex] = [PackedVector3Array(), PackedVector3Array(), PackedFloat32Array(), PackedVector2Array(), PackedVector2Array()]
	var f: Array = part[tex]
	# cut along the lighter diagonal: a dark corner stays in its corner
	var order: Array = [0, 1, 2, 0, 2, 3] if shade[0] + shade[2] >= shade[1] + shade[3] else [1, 2, 3, 1, 3, 0]
	var turn := (at[1] - at[0]).cross(at[2] - at[0])
	if turn.length_squared() < 1e-12:
		turn = (at[2] - at[0]).cross(at[3] - at[0])
	if turn.dot(normals[0] + normals[2]) > 0.0:  # seen from the front the corners go round like a clock
		order.reverse()
	# the picture's upper edge: against the way its rows are counted
	var a := at[1] - at[0]
	var b := at[3] - at[0]
	var ua := uv[1] - uv[0]
	var ub := uv[3] - uv[0]
	var det := ua.x * ub.y - ua.y * ub.x
	var up := Vector3.UP if absf(det) < 1e-9 else -(b * ua.x - a * ub.x) / det
	for i: int in order:
		var hand := 1.0 if normals[i].cross(along).dot(up) >= 0.0 else -1.0
		f[0].append(at[i])
		f[1].append(normals[i])
		f[2].append(along.x)
		f[2].append(along.y)
		f[2].append(along.z)
		f[2].append(hand)
		f[3].append(uv[i])
		f[4].append(Vector2(own.x, shade[i]))


## [mesh, room] for every piece; `material` gives the material of a picture.
func meshes(material: Callable) -> Array:
	var out := []
	for key: Vector3i in _parts:
		var mesh := ArrayMesh.new()
		for tex: String in _parts[key]:
			var f: Array = _parts[key][tex]
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = f[0]
			arrays[Mesh.ARRAY_NORMAL] = f[1]
			arrays[Mesh.ARRAY_TANGENT] = f[2]
			arrays[Mesh.ARRAY_TEX_UV] = f[3]
			arrays[Mesh.ARRAY_TEX_UV2] = f[4]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			mesh.surface_set_material(mesh.get_surface_count() - 1, material.call(tex))
		out.append([mesh, key.z])
	return out
