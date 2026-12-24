extends SceneTree
## Makes what is inside the monsters: godot --headless --path . -s res://tools/bodies/gore.gd [-- hunter ...]
## Reads assets/bodies/NAME.glb, writes assets/gore/NAME.res (see Remains). To be run again after tools/bodies/sculpt.py.

const PIECES := {"crawler": 7, "moth": 6, "burster": 8, "brute": 10, "warden": 12, "bishop": 11, "lord": 13}
const TRUNK := 0.1  # metres: a hole wider than that shows guts and ribs, a narrower one a bone
const MEAT := [Color(0.44, 0.035, 0.03), Color(0.34, 0.018, 0.02), Color(0.55, 0.075, 0.05)]
const FAT := Color(0.72, 0.47, 0.2)
const SKIN := Color(0.15, 0.006, 0.008)
const BONE := Color(0.82, 0.72, 0.5)
const MARROW := Color(0.36, 0.03, 0.02)
const GUT := [Color(0.72, 0.3, 0.24), Color(0.6, 0.18, 0.17), Color(0.78, 0.4, 0.29)]

var _v: PackedVector3Array  # of the body: corners, triangles, how far above the cut, bones
var _n: PackedVector3Array
var _uv: PackedVector2Array
var _tan: PackedFloat32Array
var _tri: PackedInt32Array
var _side: PackedVector2Array
var _bones: PackedInt32Array
var _weights: PackedFloat32Array
var _same: PackedInt32Array  # corners at one place have one number
var _turn := 1.0  # which way round a triangle is seen from outside

var _out: Dictionary  # the flesh being made: points, normals, colours, bones, weights
var _dice := RandomNumberGenerator.new()


func _init() -> void:
	var names: Array = Array(OS.get_cmdline_user_args())
	if names.is_empty():
		for f in DirAccess.get_files_at("res://assets/bodies"):
			if f.ends_with(".glb"):
				names.append(f.get_basename())
	for id: String in names:
		_make(id)
	quit()


func _make(id: String) -> void:
	var body: Node = (load("res://assets/bodies/%s.glb" % id) as PackedScene).instantiate()
	var a := (body.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.surface_get_arrays(0)
	body.free()
	_v = a[Mesh.ARRAY_VERTEX]
	_n = a[Mesh.ARRAY_NORMAL]
	_uv = a[Mesh.ARRAY_TEX_UV]
	_tan = a[Mesh.ARRAY_TANGENT]
	_tri = a[Mesh.ARRAY_INDEX]
	_side = a[Mesh.ARRAY_TEX_UV2]
	_bones = a[Mesh.ARRAY_BONES]
	_weights = a[Mesh.ARRAY_WEIGHTS]
	_dice.seed = hash(id)
	_same.resize(_v.size())
	var known := {}
	for i in _v.size():
		var key := Vector3i((_v[i] * 5000.0).round())
		if not known.has(key):
			known[key] = known.size()
		_same[i] = known[key]
	var sum := 0.0
	for t in range(0, _tri.size(), 3):
		var p := _v[_tri[t]]
		sum += signf((_v[_tri[t + 1]] - p).cross(_v[_tri[t + 2]] - p).dot(_n[_tri[t]]))
	_turn = signf(sum)
	var r := Remains.new()
	r.upper = _half(1.0)
	r.lower = _half(-1.0)
	_pieces(r, int(PIECES.get(id, 9)))
	DirAccess.make_dir_recursive_absolute("res://assets/gore")
	var err := ResourceSaver.save(r, "res://assets/gore/%s.res" % id, ResourceSaver.FLAG_COMPRESS)
	print("%s: %d triangles, bones to a corner %d, the cut %d + %d corners, %d pieces, %s" % [id, _tri.size() / 3, _bones.size() / _v.size(), _corners(r.upper), _corners(r.lower), r.pieces.size(), error_string(err)])


func _corners(m: ArrayMesh) -> int:
	return m.surface_get_array_len(0) if m and m.get_surface_count() > 0 else 0


# ---------- the cut ----------

## The flesh that closes the part above (1) or below (-1) the cut.
func _half(which: float) -> ArrayMesh:
	var spots := {}  # an edge of the body that is cut -> [place, corner next to it]
	var follows := {}
	for t in range(0, _tri.size(), 3):
		var goes := []  # the edge along which this triangle was cut, in the direction of its outline
		for k in 3:
			var i := _tri[t + k]
			var j := _tri[t + (k + 1) % 3]
			var si := _side[i].x * which
			var sj := _side[j].x * which
			if (si > 0.0) == (sj > 0.0):
				continue
			var key := Vector2i(mini(_same[i], _same[j]), maxi(_same[i], _same[j]))
			if not spots.has(key):
				spots[key] = [_v[i].lerp(_v[j], si / (si - sj)), i if absf(si) < absf(sj) else j]
			if si > 0.0:
				goes.push_front(key)  # here the outline leaves the part
			else:
				goes.push_back(key)
		if goes.size() == 2:
			follows[goes[0]] = goes[1]
	_begin(true)
	for loop: Array in _loops(follows):
		_cap(loop.map(func(k: Vector2i) -> Array: return spots[k]))
	return _flesh()


## Rings of keys out of pairs of them.
func _loops(follows: Dictionary) -> Array:
	var out := []
	while not follows.is_empty():
		var at: Variant = follows.keys()[0]
		var ring := []
		while follows.has(at):
			ring.append(at)
			var next: Variant = follows[at]
			follows.erase(at)
			at = next
		if ring.size() > 2:
			out.append(ring)
	return out


# ---------- the pieces ----------

func _pieces(r: Remains, count: int) -> void:
	var mids := PackedVector3Array()
	for t in range(0, _tri.size(), 3):
		mids.append((_v[_tri[t]] + _v[_tri[t + 1]] + _v[_tri[t + 2]]) / 3.0)
	var seeds := PackedVector3Array([mids[0]])  # as far from each other as can be, then moved into the middle
	while seeds.size() < count:
		var best := 0
		var most := -1.0
		for i in range(0, mids.size(), 3):
			var d := 1e9
			for s in seeds:
				d = minf(d, s.distance_squared_to(mids[i]))
			if d > most:
				most = d
				best = i
		seeds.append(mids[best])
	var own := PackedInt32Array()
	own.resize(mids.size())
	for turn in 7:
		var sums := PackedVector3Array()
		var many := PackedInt32Array()
		sums.resize(count)
		many.resize(count)
		for i in mids.size():
			var least := 1e9
			for s in count:
				var d := seeds[s].distance_squared_to(mids[i])
				if d < least:
					least = d
					own[i] = s
			sums[own[i]] += mids[i]
			many[own[i]] += 1
		for s in count:
			if many[s] > 0:
				seeds[s] = sums[s] / many[s]
	for s in count:
		_piece(r, own, s)


func _piece(r: Remains, own: PackedInt32Array, which: int) -> void:
	var st := {}
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var tan := PackedFloat32Array()
	var index := PackedInt32Array()
	var edges := {}
	for i in own.size():
		if own[i] != which:
			continue
		for k in 3:
			var c := _tri[i * 3 + k]
			if not st.has(c):
				st[c] = v.size()
				v.append(_v[c])
				n.append(_n[c])
				uv.append(_uv[c])
				tan.append_array(_tan.slice(c * 4, c * 4 + 4))
			index.append(st[c])
			edges[Vector2i(_same[c], _same[_tri[i * 3 + (k + 1) % 3]])] = c
	if v.size() < 12:
		return
	var follows := {}
	var corner := {}
	for e: Vector2i in edges:
		if not edges.has(Vector2i(e.y, e.x)):
			follows[e.x] = e.y
			corner[e.x] = edges[e]
	var box := AABB(v[0], Vector3.ZERO)
	for p in v:
		box = box.expand(p)
	var mid := box.get_center()
	_begin(false)
	for loop: Array in _loops(follows):
		_cap(loop.map(func(k: int) -> Array: return [_v[corner[k]], corner[k]]))
	for i in v.size():
		v[i] -= mid
	for i in (_out["v"] as PackedVector3Array).size():
		_out["v"][i] -= mid
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TANGENT] = tan
	a[Mesh.ARRAY_INDEX] = index
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_flesh(m)
	r.pieces.append(m)
	r.places.append(mid)
	r.sizes.append(box.size[box.size.min_axis_index()] * 0.42)


# ---------- flesh ----------

func _begin(moves: bool) -> void:
	_out = {"v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "b": PackedInt32Array(), "w": PackedFloat32Array(), "moves": moves}


func _flesh(m := ArrayMesh.new()) -> ArrayMesh:
	if (_out["v"] as PackedVector3Array).is_empty():
		return m
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _out["v"]
	a[Mesh.ARRAY_NORMAL] = _out["n"]
	a[Mesh.ARRAY_COLOR] = _out["c"]
	var flags := 0
	if _out["moves"]:
		a[Mesh.ARRAY_BONES] = _out["b"]
		a[Mesh.ARRAY_WEIGHTS] = _out["w"]
		if _bones.size() / _v.size() == 8:
			flags = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, flags)
	return m


## A triangle, seen from where `out` points; each corner: [place, colour, normal, whose bones].
func _face(a: Array, b: Array, c: Array, out: Vector3) -> void:
	var up: Vector3 = (b[0] - a[0]).cross(c[0] - a[0]) * _turn
	for q: Array in ([a, b, c] if up.dot(out) >= 0.0 else [a, c, b]):
		_out["v"].append(q[0])
		_out["c"].append(q[1])
		_out["n"].append(q[2])
		if _out["moves"]:
			var many := _bones.size() / _v.size()
			_out["b"].append_array(_bones.slice(q[3] * many, q[3] * many + many))
			_out["w"].append_array(_weights.slice(q[3] * many, q[3] * many + many))


func _any(colours: Array) -> Color:
	return colours[_dice.randi() % colours.size()]


## Closes a hole. `ring`: [place, corner next to it] along the outline of what is left of the body.
func _cap(ring: Array) -> void:
	var count := ring.size()
	var mid := Vector3.ZERO
	for q: Array in ring:
		mid += q[0]
	mid /= count
	var out := Vector3.ZERO
	var wide := 0.0
	for i in count:
		out -= (ring[i][0] - mid).cross(ring[(i + 1) % count][0] - mid)
		wide += mid.distance_to(ring[i][0]) / count
	out = (out * _turn).normalized()
	if out == Vector3.ZERO or wide < 0.004:
		return
	var heart: int = ring[0][1]  # the bones of what sticks in the middle
	for q: Array in ring:
		if _v[q[1]].distance_squared_to(mid) < _v[heart].distance_squared_to(mid):
			heart = q[1]
	var rows := []  # rim, fat, then flesh that swells
	for k: Array in [[1.0, 0.0, 0], [0.9, 0.03, 1], [0.82, -0.05, 2], [0.62, 0.1, 2], [0.4, 0.02, 2], [0.18, 0.08, 2]]:
		var row := []
		for i in count:
			var p: Vector3 = mid + (ring[i][0] - mid) * float(k[0])
			if k[0] < 1.0:
				p += out * wide * (float(k[1]) + _dice.randf_range(-0.09, 0.09) * float(k[2]) * 0.5)
			var tone: Color = [SKIN, FAT.lerp(MEAT[0], _dice.randf() * 0.8), _any(MEAT)][k[2]]
			row.append([p, tone, out, ring[i][1] if k[0] > 0.7 else heart])
		rows.append(row)
	var core := [mid + out * wide * 0.1, MEAT[1], out, heart]
	for r in rows.size():
		for i in count:
			var j := (i + 1) % count
			if r == rows.size() - 1:
				_lit(rows[r][i], rows[r][j], core, out)
			else:
				_lit(rows[r][i], rows[r][j], rows[r + 1][j], out)
				_lit(rows[r][i], rows[r + 1][j], rows[r + 1][i], out)
	if wide < 0.014:
		return
	var side := (ring[0][0] - mid as Vector3).slide(out).normalized()
	var up := out.cross(side)
	if wide < TRUNK:
		_bone(mid, out, wide * 0.32, wide * _dice.randf_range(0.6, 1.1), heart)
		for i in 3:  # sinews
			var way := (out + (side * _dice.randf_range(-1, 1) + up * _dice.randf_range(-1, 1)) * 0.9).normalized()
			var from := mid + (way - out * way.dot(out)) * wide * 0.7
			_rope([from, from + way * wide * 0.7, from + way * wide * 1.2 + Vector3.DOWN * wide * 0.3], wide * 0.09, _any(MEAT), heart)
		return
	var back := (Vector3.BACK * -1.0).slide(out).normalized()  # they look along +z
	_bone(mid + back * wide * 0.5, out, wide * 0.17, wide * 0.5, heart)
	for s: float in [-1.0, 1.0]:  # ribs along the rim
		for i in 3:
			var turn := s * (0.7 + i * 0.62)
			var way := back.rotated(out, turn)
			var foot := mid + way * _reach(ring, mid, way) * 0.76
			var ahead := (out * 0.9 - way * 0.35).normalized()
			_rope([foot - out * wide * 0.1, foot + ahead * wide * 0.22, foot + ahead * wide * 0.4 - way * wide * 0.12], wide * 0.06, BONE, heart, 0.35)
	for g in 3:  # guts: they lie in coils, the last of them hangs out
		var line := []
		var at := _dice.randf() * TAU
		var r := wide * _dice.randf_range(0.2, 0.4)
		for i in 15:
			at += _dice.randf_range(0.4, 0.95)
			r = clampf(r + wide * _dice.randf_range(-0.14, 0.14), wide * 0.08, wide * 0.52)
			var p := mid + (side * cos(at) + up * sin(at)) * r - back * wide * 0.12
			line.append(p + out * wide * (0.14 + 0.1 * g + _dice.randf_range(-0.05, 0.07)))
		if g == 2:
			var way := (-back * 0.8 + side * _dice.randf_range(-0.7, 0.7)).normalized()
			for i in 6:
				line.append(mid + way * wide * (0.6 + 0.16 * i) + out * wide * (0.32 + 0.06 * i) + side.rotated(out, i * 1.3) * wide * 0.12)
		_rope(line, wide * _dice.randf_range(0.085, 0.115), GUT[g], heart, 0.9)
	for i in 3:  # lumps
		var p := mid + (side * _dice.randf_range(-0.5, 0.5) + up * _dice.randf_range(-0.5, 0.5)) * wide + out * wide * 0.12
		_lump(p, wide * _dice.randf_range(0.14, 0.22), _any([Color(0.3, 0.02, 0.05), Color(0.42, 0.05, 0.03), Color(0.24, 0.02, 0.02)]), heart)


## How far the rim is in that direction.
func _reach(ring: Array, mid: Vector3, way: Vector3) -> float:
	var best := -2.0
	var far := 0.0
	for q: Array in ring:
		var d: Vector3 = q[0] - mid
		if d.normalized().dot(way) > best:
			best = d.normalized().dot(way)
			far = d.length()
	return far


## A triangle with its own normal, so that the flesh looks torn.
func _lit(a: Array, b: Array, c: Array, out: Vector3) -> void:
	var n: Vector3 = ((b[0] - a[0]).cross(c[0] - a[0]) * _turn).normalized()
	if n.dot(out) < 0.0:
		n = -n
	n = (n + out * 0.35).normalized()
	_face([a[0], a[1], n, a[3]], [b[0], b[1], n, b[3]], [c[0], c[1], n, c[3]], out)


## A broken bone with marrow in it.
func _bone(at: Vector3, way: Vector3, r: float, long: float, heart: int) -> void:
	var side := way.cross(Vector3.UP if absf(way.y) < 0.8 else Vector3.RIGHT).normalized()
	var up := way.cross(side)
	var top := []
	var low := []
	var hole := []
	for i in 8:
		var d := side * cos(i * TAU / 8) + up * sin(i * TAU / 8)
		var high := long * _dice.randf_range(0.7, 1.15)
		low.append([at + d * r * 0.9 - way * r * 0.5, BONE.darkened(0.45).lerp(MEAT[1], 0.5), d, heart])
		top.append([at + d * r * 1.08 + way * high, BONE, d, heart])
		hole.append([at + d * r * 0.55 + way * (high - r * 0.2), MARROW, way, heart])
	var core := [at + way * long * 0.6, MARROW.darkened(0.4), way, heart]
	for i in 8:
		var j := (i + 1) % 8
		var d: Vector3 = low[i][2] + low[j][2]
		_face(low[i], low[j], top[j], d)
		_face(low[i], top[j], top[i], d)
		_face([top[i][0], BONE.lightened(0.2), way, heart], [top[j][0], BONE.lightened(0.2), way, heart], hole[j], way)
		_face([top[i][0], BONE.lightened(0.2), way, heart], hole[j], hole[i], way)
		_face(hole[i], hole[j], core, way)


## A round thread along `line`; `thins`: how thick its end still is.
func _rope(line: Array, r: float, tone: Color, heart: int, thins := 0.5) -> void:
	var rows := []
	var side := Vector3.ZERO
	for i in line.size():
		var way: Vector3 = (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
		if side == Vector3.ZERO:
			side = way.cross(Vector3.UP if absf(way.y) < 0.8 else Vector3.RIGHT)
		side = side.slide(way).normalized()
		var up := way.cross(side)
		var k := lerpf(1.0, thins, float(i) / (line.size() - 1)) * (1.0 + 0.14 * (i % 2))
		var row := []
		for a in 6:
			var d := side * cos(a * TAU / 6) + up * sin(a * TAU / 6)
			row.append([line[i] + d * r * k, tone.darkened(0.22 * (i % 2)), d, heart])
		rows.append(row)
	for i in rows.size() - 1:
		for a in 6:
			var b := (a + 1) % 6
			var d: Vector3 = rows[i][a][2] + rows[i][b][2]
			_face(rows[i][a], rows[i][b], rows[i + 1][b], d)
			_face(rows[i][a], rows[i + 1][b], rows[i + 1][a], d)
	var way: Vector3 = (line[-1] - line[-2]).normalized()
	var tip := [line[-1] + way * r * thins * 0.6, tone, way, heart]
	for a in 6:
		_face(rows[-1][a], rows[-1][(a + 1) % 6], tip, way)


func _lump(at: Vector3, r: float, tone: Color, heart: int) -> void:
	var spot := func(i: int, j: int) -> Array:
		var d := Vector3(sin(j * PI / 4) * cos(i * TAU / 7), cos(j * PI / 4), sin(j * PI / 4) * sin(i * TAU / 7))
		return [at + d * Vector3(1.2, 0.8, 1.0) * r, tone, d, heart]
	for i in 7:
		for j in 4:
			var a: Array = spot.call(i, j)
			var b: Array = spot.call(i + 1, j)
			var c: Array = spot.call(i + 1, j + 1)
			var d: Array = spot.call(i, j + 1)
			var out: Vector3 = a[2] + b[2] + c[2] + d[2]
			if j > 0:
				_face(a, b, c, out)
			if j < 3:
				_face(a, c, d, out)
