class_name Rubble
extends RefCounted
## Shapes that no model has: jags of rock on the walls that nature made, broken bits at the foot of the others, conduits with
## boxes and slack cables under the ceiling. All of it is worked out from the map, for each cell always the same, and lies so
## close to the walls that nobody can walk into it. How much: "rubble" in "look" of data/config.json, for each kind of level.

const DUG := ["wall_rock", "wall_basalt", "wall_ice", "wall_hell"]
const BITS := {"dock": "floor_slab", "lab": "floor_slab", "plateau": "wall_rock", "forge": "wall_basalt", "ice": "wall_ice", "hell": "wall_basalt"}
const FACES := [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]  # of an octahedron
const TIPS := [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD, Vector3.UP, Vector3.DOWN]

var _d: Dressing
var _level: Level
var _dice := RandomNumberGenerator.new()
var _much: Dictionary


static func fill(dressing: Dressing) -> void:
	var r := Rubble.new()
	r._d = dressing
	r._level = dressing.level
	r._much = Config.of("look")["rubble"].get(r._level.music, {})
	for run: Dressing.Run in dressing._runs():
		r._along(run)
	for c in r._level.region.size():  # under the open sky nobody else dresses the walls
		if r._level.region[c] < 0 or not r._level.sky_over(c) or r._level.cut[c] >= 0 or dressing.view._mover(c):
			continue
		for d in 4:
			var n := dressing.view._next(c, d)
			if n >= 0 and (r._level.region[n] >= 0 or dressing.view._switch(n)) or not dressing._picture(c, d) in DUG:
				continue
			var one := Dressing.Run.new()
			one.cells.append(c)
			one.closed.append(false)
			one.side = d
			one.lo = r._level.floor_h[c]
			one.hi = r._level.ceil_h[c]
			one.picture = dressing._picture(c, d)
			one.own = dressing.view._own(c)
			r._along(one)


func _along(run: Dressing.Run) -> void:
	_dice.seed = hash(Vector3i(run.cells[0], run.side, 77))
	var t := _d._on_wall(run.cells[0], run.side)
	var long := run.cells.size()
	var tall := run.hi - run.lo
	var natural: bool = run.picture in DUG
	if run.picture == "wall_flesh":
		return
	for i in long:
		if run.closed[i] or _level.legend[_level.kind[run.cells[i]]].has("hurt") or _d.cuts.has(Vector2i(run.cells[i], run.side)):
			continue
		if natural:
			for k in 3:
				if _dice.randf() < float(_much.get("jags", 0.0)):
					var up := _dice.randf_range(0.0, 1.0)
					up = up * up * up * tall
					var big := _dice.randf_range(0.25, 0.6) * (1.0 if up > 2.1 else 0.75)
					_stone(t * Transform3D(Basis.IDENTITY, Vector3(i + _dice.randf(), run.lo + up, 0.0)), Vector3(big * 1.3, big * 0.7, 0.16 if up < 2.1 else 0.26), run.picture, run.own)
		elif _dice.randf() < float(_much.get("bits", 0.0)):
			for k in _dice.randi_range(2, 5):
				var big := _dice.randf_range(0.03, 0.1)
				_stone(t * Transform3D(Basis(Vector3.UP, _dice.randf() * TAU), Vector3(i + _dice.randf(), run.lo + big * 0.3, _dice.randf_range(0.1, 0.32))), Vector3(big, big * 0.6, big * 0.8),
						BITS.get(_level.music, "floor_slab"), run.own)
	if not natural and long >= 4 and tall >= 2.6 and not true in run.closed and _dice.randf() < float(_much.get("lines", 0.0)):
		_lines(t, run, float(long))


## A lump with eight flat faces cut twice, its corners moved about.
func _stone(t: Transform3D, size: Vector3, tex: String, own: Vector2i) -> void:
	var at := {}
	for f: Array in FACES:
		var a: Vector3 = TIPS[f[0]]
		var b: Vector3 = TIPS[f[1]]
		var c: Vector3 = TIPS[f[2]]
		var ab := (a + b).normalized()
		var bc := (b + c).normalized()
		var ca := (c + a).normalized()
		for tri: Array in [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]:
			var p: Array[Vector3] = []
			for q: Vector3 in tri:
				var key := Vector3i((q * 100.0).round())
				if not at.has(key):
					at[key] = q * size * _dice.randf_range(0.72, 1.2)
				p.append(at[key])
			var n := (p[1] - p[0]).cross(p[2] - p[0]).normalized()
			if n.dot(p[0] + p[1] + p[2]) < 0.0:
				n = -n
			var right := (p[1] - p[0]).normalized()
			_d._face(t, [p[0], p[1], p[2], p[0]], n, right, n.cross(right), tex, own, 0.95, 0.8)


## A conduit under the ceiling with boxes on it, and a slack cable from box to box.
func _lines(t: Transform3D, run: Dressing.Run, long: float) -> void:
	var y := run.hi - 0.42
	var out := 0.36 if run.hi - run.lo >= Dressing.ARCHED else 0.2
	_d._tube(t, [Vector3(0.1, y, out), Vector3(long - 0.1, y, out)], 0.035, 6, "pipe", run.own)
	var last := -1.0
	var u := _dice.randf_range(0.7, 1.6)
	while u < long - 0.5:
		_d._box(t, Vector3(u - 0.13, y - 0.12, out - 0.1), Vector3(u + 0.13, y + 0.12, out + 0.07), "trim", run.own)
		if last >= 0.0:
			var sag := _dice.randf_range(0.1, 0.3)
			var path: Array[Vector3] = []
			for i in 7:
				var k := i / 6.0
				path.append(Vector3(lerpf(last, u, k), y - 0.12 - 4.0 * k * (1.0 - k) * sag, out + 0.02))
			_d._tube(t, path, 0.014, 5, "cable", run.own)
		last = u
		u += _dice.randf_range(2.2, 3.8)
