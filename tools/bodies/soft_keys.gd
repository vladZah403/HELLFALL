@tool
extends EditorScenePostImport
## Rounds the movements of a body when it is imported (import_script/path of assets/bodies/*.glb): their poses were joined
## with a stop in each of them, and the keys lie on straight lines. The first and the last pose stay as they are.

const EVERY := 1.0 / 60.0
const WIDE := {"walk": 0.018, "idle": 0.1, "wind": 0.085, "strike": 0.05, "open": 0.07, "throw": 0.05, "pain": 0.04, "death": 0.045}  # seconds of the movement as it is in the file


func _post_import(scene: Node) -> Object:
	for p: AnimationPlayer in scene.find_children("*", "AnimationPlayer", true, false):
		for title in p.get_animation_list():
			var way := title.get_slice("_", 0)
			if WIDE.has(way):
				_soften(p.get_animation(title), WIDE[way], way in ["walk", "idle"])
	return scene


func _soften(a: Animation, wide: float, round_and_round: bool) -> void:
	var n := roundi(a.length / EVERY)
	for t in a.get_track_count():
		var kind := a.track_get_type(t)
		if a.track_get_key_count(t) < 2 or not kind in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]:
			continue
		var was: Array[Vector4] = []
		for i in n + 1:
			var q := _at(a, t, kind, a.length * i / n)
			if not was.is_empty() and kind == Animation.TYPE_ROTATION_3D and was[-1].dot(q) < 0.0:
				q = -q
			was.append(q)
		for i in range(a.track_get_key_count(t) - 1, -1, -1):
			a.track_remove_key(t, i)
		for i in n + 1:
			var near := minf(i, n - i) * EVERY
			var w := wide if round_and_round else minf(wide, near * 0.5)
			var sum := was[i]
			if w > 0.001:
				var far := ceili(w * 2.5 / EVERY)
				sum = Vector4.ZERO
				var all := 0.0
				for j in range(-far, far + 1):
					var k := posmod(i + j, n) if round_and_round else clampi(i + j, 0, n)
					var much := exp(-0.5 * pow(j * EVERY / w, 2.0))
					var q := was[k]
					sum += (-q if kind == Animation.TYPE_ROTATION_3D and q.dot(was[i]) < 0.0 else q) * much
					all += much
				sum /= all
			_put(a, t, kind, a.length * i / n, sum)


func _at(a: Animation, t: int, kind: int, when: float) -> Vector4:
	if kind == Animation.TYPE_ROTATION_3D:
		var q := a.rotation_track_interpolate(t, when)
		return Vector4(q.x, q.y, q.z, q.w)
	var v := a.position_track_interpolate(t, when) if kind == Animation.TYPE_POSITION_3D else a.scale_track_interpolate(t, when)
	return Vector4(v.x, v.y, v.z, 0.0)


func _put(a: Animation, t: int, kind: int, when: float, q: Vector4) -> void:
	if kind == Animation.TYPE_ROTATION_3D:
		q = q.normalized()
		a.rotation_track_insert_key(t, when, Quaternion(q.x, q.y, q.z, q.w))
	elif kind == Animation.TYPE_POSITION_3D:
		a.position_track_insert_key(t, when, Vector3(q.x, q.y, q.z))
	else:
		a.scale_track_insert_key(t, when, Vector3(q.x, q.y, q.z))
