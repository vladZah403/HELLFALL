class_name Dressing
extends RefCounted
## Makes rooms out of bare walls: pillars, arches, beams, plinths, door frames, pipes. All of it stands so close to
## the walls or hangs so high that nobody can walk into it: the grid of the level knows nothing about it.
## A level can ask for more under "props" (see tools/make_dock.py): {what: "fan", "truss", "pipe", "cable", "bulb"...}.
##
## Everything on a wall is built in its own frame: u to the right as seen from the room, v up, w out of the wall.

const ARCHED := 6.0  # rooms of this height get arches
const NATURAL := ["wall_rock", "wall_basalt", "wall_ice"]
const STONE := ["wall_block", "wall_bunker"]  # their pillars are of concrete
const BUSY := ["wall_tech", "wall_furnace", "wall_cryo"]  # screens and what shines: no place for a lamp

var view: LevelView
var level: Level
var faces: Faces
var cuts := {}  # Vector2i(cell, side) -> Vector2(from, to): here a wall has an opening
var fans: Array[Node3D] = []
var swings: Array[Node3D] = []  # what hangs and moves in the draught
var posts: Array = []  # what stands before the walls, [its foot, half its width, its top]: nobody writes there
var door_lamps: Array = []  # [where, colour, how it shines, room]
var domes: Array[Dictionary] = []  # {at, r, spring, ring}: here the ceiling is open
var spots: Array = []  # where a lamp can hang on a wall: [its frame, own]


class Run:  # a straight piece of wall
	var cells: Array[int] = []
	var side := 0
	var lo := 0.0
	var hi := 0.0
	var picture := ""
	var closed: Array[bool] = []  # these cells are a secret door: nothing may stand before them
	var own := Vector2i.ZERO


func _init(v: LevelView) -> void:
	view = v
	level = v.level
	for p: Dictionary in level.props:
		if p["what"] == "dome":
			var ring := PackedVector2Array()
			var n := int(p.get("ribs", 12)) * 3
			for i in n:
				ring.append(Vector2(p["at"][0], p["at"][2]) + Vector2.from_angle(TAU * i / n) * float(p["r"]))
			domes.append({"at": Vector2(p["at"][0], p["at"][2]), "r": float(p["r"]), "spring": float(p["spring"]), "ring": ring})
		if p["what"] == "fan":
			var at := Vector3(p["at"][0], p["at"][1], p["at"][2])
			var d: int = p["side"]
			for i in range(-2, 2):
				var along := LevelView.WALL_DIRS[(d + 1) % 4]
				var into := LevelView.WALL_DIRS[d]
				var c := level.cell(at.x - into.x * 0.5 + along.x * (i + 0.5), at.z - into.y * 0.5 + along.y * (i + 0.5))
				cuts[Vector2i(c, d)] = Vector2(at.y - 2.0, at.y + 2.0)


func build() -> Faces:
	faces = Faces.new()
	for run in _runs():
		_dress(run)
	for t: Array in level.things:
		if t[0] == "doctor_nailed":
			_nail(t)
	_pillars()
	for s in level.slants:
		_bands(s)
	_beams()
	for m in level.movers:
		if m.door and not _hidden(m):
			_frame(m)
	_edges()
	for p: Dictionary in level.props:
		call("_" + p["what"], p)
	for d: Dictionary in level.lights:
		_holder(d)
	for t: Array in level.things:
		if t[0] == "hung" and not dome_over(t[1], t[2], 0.0).is_empty():  # it hangs from the height of the flat ceiling
			_hanger(Vector3(t[1], level.ceil_h[level.cell(t[1], t[2])] - 0.05, t[2]))
		elif t[0] == "hung" and level.sky_over(level.cell(t[1], t[2])):
			_gallows(Vector3(t[1], level.floor_h[level.cell(t[1], t[2])], t[2]))
	return faces


## Who is nailed to a wall hangs between two of its pillars, not in one; no lamp hangs in his face.
func _nail(t: Array) -> void:
	const ARMS := 0.98
	var out := Vector3(sin(deg_to_rad(t[-1])), 0, cos(deg_to_rad(t[-1]))).round()
	var side := Vector3.UP.cross(out)
	var from := Vector3(t[1], 0, t[2])
	for i in 60:
		var at := from + side * (ceilf(i / 2.0) * 0.1 * (1 if i % 2 else -1))
		var good := true
		for k: float in [-ARMS, 0.0, ARMS]:
			var before := at + side * k + out * 0.2
			var c := level.cell(before.x, before.z)
			var wall := level.cell(before.x - out.x, before.z - out.z)
			good = good and c >= 0 and level.region[c] >= 0 and (wall < 0 or level.region[wall] < 0)
		for p: Array in posts:
			var d: Vector3 = p[0] - at
			good = good and (absf(d.dot(out)) > 0.8 or absf(d.dot(side)) > ARMS + float(p[1]))
		for o: Array in level.things:
			good = good and (o == t or not o[0] in ["pallet", "rack", "console", "terminal", "locker", "jars", "vendor", "box", "barrel"] or Vector2(o[1] - at.x, o[2] - at.z).length() > 0.95)
		if good:
			t[1] = at.x
			t[2] = at.z
			break
	spots = spots.filter(func(one: Array) -> bool: return Vector2(one[0].origin.x - t[1], one[0].origin.z - t[2]).length() > 1.3)


# ---------- the walls ----------

func _hidden(m: Level.Mover) -> bool:
	return m.secret or (m.trap != "" and not m.shown)


## A wall from the floor to the ceiling on this side of a cell; a hidden door looks like one.
func _bare(c: int, d: int) -> bool:
	if c < 0 or level.region[c] < 0 or view._mover(c) or level.sky_over(c) or level.cut[c] >= 0:
		return false
	var n := view._next(c, d)
	if n < 0 or level.region[n] < 0:
		return not view._switch(n)
	return _secret(n)


func _secret(n: int) -> bool:
	return n >= 0 and view._mover(n) and level.regions[level.region[n]].mover.door and _hidden(level.regions[level.region[n]].mover)


func _picture(c: int, d: int) -> String:
	var n := view._next(c, d)
	var wall := view._tex(c, "wall", "wall_block")
	return wall if n < 0 else view._tex(n, "header" if _secret(n) else "wall", wall)


func _runs() -> Array[Run]:
	var out: Array[Run] = []
	var seen := {}
	for c0 in level.w * level.h:
		for d in 4:
			if seen.has(c0 * 4 + d) or not _bare(c0, d):
				continue
			var c := c0
			while _goes_on(c, view._next(c, (d + 3) % 4), d):
				c = view._next(c, (d + 3) % 4)
			var run := Run.new()
			run.side = d
			run.lo = level.floor_h[c]
			run.hi = level.ceil_h[c]
			run.picture = _picture(c, d)
			run.own = view._own(c)
			while true:
				seen[c * 4 + d] = true
				run.cells.append(c)
				run.closed.append(_secret(view._next(c, d)))
				var n := view._next(c, (d + 1) % 4)
				if not _goes_on(c, n, d):
					break
				c = n
			out.append(run)
	return out


func _goes_on(c: int, n: int, d: int) -> bool:
	return n >= 0 and _bare(n, d) and absf(level.floor_h[n] - level.floor_h[c]) < 0.01 and absf(level.ceil_h[n] - level.ceil_h[c]) < 0.01 \
			and _picture(n, d) == _picture(c, d)


## The frame of a wall: its lower left corner at height 0.
func _on_wall(c: int, d: int) -> Transform3D:
	var x := float(c % level.w)
	var z := float(c / level.w)
	var corner: Vector2 = [Vector2(x, z), Vector2(x + 1, z), Vector2(x + 1, z + 1), Vector2(x, z + 1)][d]
	var u := LevelView.WALL_DIRS[(d + 1) % 4]
	var w := LevelView.WALL_DIRS[d]
	return Transform3D(Basis(Vector3(u.x, 0, u.y), Vector3.UP, Vector3(-w.x, 0, -w.y)), Vector3(corner.x, 0, corner.y))


func _dress(run: Run) -> void:
	var long := float(run.cells.size())
	var tall := run.hi - run.lo
	if run.picture in NATURAL or tall < 2.0:
		return
	var t := _on_wall(run.cells[0], run.side)
	var tex := "wall_pipes" if run.picture in STONE else "trim"
	var arched := tall >= ARCHED
	var wide := 0.62 if arched else 0.4
	var deep := 0.3 if arched else 0.15
	# plinth and belt, not before a hidden door
	var from := 0
	for i in run.cells.size() + 1:
		if i == run.cells.size() or run.closed[i]:
			if i > from:
				_box(t, Vector3(from, run.lo, 0), Vector3(i, run.lo + (0.42 if arched else 0.22), deep * 0.45), tex, run.own, 0.55)
			from = i + 1
	if arched:
		_box(t, Vector3(0, run.lo + 3.2, 0), Vector3(long, run.lo + 3.45, deep * 0.5), "trim", run.own)
	else:
		_box(t, Vector3(0, run.hi - 0.24, 0), Vector3(long, run.hi, deep * 0.8), tex, run.own)
	if long < 1.5:
		return
	var places := _places(run, long, 4.0 if arched else 3.0, wide)
	for u in places:
		_pilaster(t, u, wide, deep, run.lo, run.hi, tex, run.own, 0.5 if arched else 0.3)
		posts.append([t * Vector3(u, run.lo, 0), wide / 2 + 0.07, run.hi])
	if arched:
		for i in places.size() - 1:
			if places[i + 1] - places[i] > 1.6:
				_arch(t, places[i] + wide / 2, places[i + 1] - wide / 2, run.hi, deep * 0.8, tex, run)
	if run.picture == "wall_pipes":
		_pipes_on(t, 0.0, long, run.lo, run.hi, run.own, run)
	for i in places.size() - 1:
		var u := (places[i] + places[i + 1]) / 2
		var c := clampi(floori(u), 0, run.cells.size() - 1)
		var at := t * Transform3D(Basis.IDENTITY, Vector3(u, run.lo + (2.55 if arched else minf(1.92, tall - 0.5)), 0))
		if places[i + 1] - places[i] > 1.2 and not run.closed[c] and not run.picture in BUSY and _free(at.origin):
			spots.append([at, view._own(run.cells[c])])


## Nothing else hangs there.
func _free(at: Vector3) -> bool:
	for p: Dictionary in level.props:
		if p.has("at") and _v(p["at"]).distance_to(at) < 1.1:
			return false
	for key: Vector2i in cuts:
		if Vector2(key.x % level.w + 0.5, key.x / level.w + 0.5).distance_to(Vector2(at.x, at.z)) < 1.6:
			return false
	return true


## Lamps on walls: [frame, own, colour and how it shines].
func bulbs(at: Array) -> Faces:
	faces = Faces.new()
	for b: Array in at:
		_cage(b[0], "#" + String(b[2]), b[1])
	return faces


## Where the pillars of a wall stand: at its ends and evenly between.
func _places(run: Run, long: float, every: float, wide: float) -> Array[float]:
	var out: Array[float] = []
	var bays := maxi(1, roundi(long / every))
	for i in bays + 1:
		var u := long * i / bays
		if i == 0 or i == bays:
			var c: int = run.cells[0 if i == 0 else -1]
			var beside := view._next(c, (run.side + (3 if i == 0 else 1)) % 4)
			if beside >= 0 and level.region[beside] >= 0:  # an outer corner or a door: it stays on its wall
				var ahead := view._next(beside, run.side)
				if ahead >= 0 and view._mover(ahead) and not _secret(ahead):
					continue  # the frame of the door stands there
				u += (wide / 2 + 0.02) * (1 if i == 0 else -1)
		var on := clampi(floori(u), 0, run.cells.size() - 1)
		if run.closed[on] or run.closed[clampi(floori(u - wide / 2), 0, run.cells.size() - 1)] or run.closed[clampi(floori(u + wide / 2), 0, run.cells.size() - 1)]:
			continue
		if cuts.has(Vector2i(run.cells[on], run.side)) and i != 0 and i != bays:
			var cut: Vector2 = cuts[Vector2i(run.cells[on], run.side)]
			if fposmod(u, 4.0) > 0.5 and cut.y > cut.x:
				continue
		out.append(u)
	return out


func _pilaster(t: Transform3D, u: float, wide: float, deep: float, lo: float, hi: float, tex: String, own: Vector2i, foot: float) -> void:
	var h := wide / 2
	var c := deep * 0.35
	_prism(t, [Vector2(u - h, 0), Vector2(u - h, deep - c), Vector2(u - h + c, deep), Vector2(u + h - c, deep), Vector2(u + h, deep - c), Vector2(u + h, 0)],
			lo, hi, tex, own)
	_box(t, Vector3(u - h - 0.07, lo, 0), Vector3(u + h + 0.07, lo + foot, deep + 0.07), tex, own, 0.6)
	_box(t, Vector3(u - h - 0.05, hi - foot * 0.7, 0), Vector3(u + h + 0.05, hi, deep + 0.05), tex, own)


## The wall over a bay comes forward and ends in an arch.
func _arch(t: Transform3D, u0: float, u1: float, hi: float, deep: float, tex: String, run: Run) -> void:
	var middle := (u0 + u1) / 2
	var half := (u1 - u0) / 2
	var rise := minf(half * 0.85, 1.5)
	var foot := hi - 0.55 - rise
	var cut: Variant = cuts.get(Vector2i(run.cells[clampi(floori(middle), 0, run.cells.size() - 1)], run.side))
	if cut != null and cut.y > foot:  # an opening of its own is there
		return
	var before := Vector2(u0, foot)
	for i in range(1, 15):
		var a := PI * (1.0 - i / 14.0)
		var now := Vector2(middle + cos(a) * half, foot + sin(a) * rise)
		_face(t, [Vector3(before.x, hi, deep), Vector3(now.x, hi, deep), Vector3(now.x, now.y, deep), Vector3(before.x, before.y, deep)],
				Vector3.BACK, Vector3.RIGHT, Vector3.UP, run.picture, run.own, 0.8, 1.0)
		var way := (now - before).normalized()
		_face(t, [Vector3(before.x, before.y, deep + 0.06), Vector3(now.x, now.y, deep + 0.06), Vector3(now.x, now.y, 0), Vector3(before.x, before.y, 0)],
				Vector3(way.y, -way.x, 0), Vector3(way.x, way.y, 0), Vector3.BACK, "trim", run.own, 1.0, 0.5)
		# a rib along the arch
		var off := Vector2(-way.y, way.x) * 0.22
		_face(t, [Vector3(before.x + off.x, before.y + off.y, deep + 0.06), Vector3(now.x + off.x, now.y + off.y, deep + 0.06), Vector3(now.x, now.y, deep + 0.06), Vector3(before.x, before.y, deep + 0.06)],
				Vector3.BACK, Vector3(way.x, way.y, 0), Vector3(off.x, off.y, 0).normalized(), "trim", run.own)
		_face(t, [Vector3(before.x + off.x, before.y + off.y, deep), Vector3(now.x + off.x, now.y + off.y, deep), Vector3(now.x + off.x, now.y + off.y, deep + 0.06), Vector3(before.x + off.x, before.y + off.y, deep + 0.06)],
				Vector3(off.x, off.y, 0).normalized(), Vector3(way.x, way.y, 0), Vector3.BACK, "trim", run.own)
		before = now


func _pipes_on(t: Transform3D, u0: float, u1: float, lo: float, hi: float, own: Vector2i, run: Run = null) -> void:
	for p: Array in [[0.62, 0.11], [1.0, 0.17], [1.5, 0.075], [2.35, 0.13]]:
		if lo + p[0] + p[1] > hi - 0.3:
			continue
		var from := u0
		for i in range(floori(u0), ceili(u1) + 1):
			var closed := run != null and i < run.cells.size() and run.closed[i]
			if i == ceili(u1) or closed:
				if i > from:
					_tube(t, [Vector3(from, lo + p[0], p[1] + 0.05), Vector3(i, lo + p[0], p[1] + 0.05)], p[1], 10, "pipe", own)
				from = i + 1.0
			if i < ceili(u1) and i % 2 == 0 and not closed:
				_tube(t, [Vector3(i + 0.45, lo + p[0], p[1] + 0.05), Vector3(i + 0.55, lo + p[0], p[1] + 0.05)], p[1] * 1.35, 10, "trim", own, true)


## The pipes before a hidden door go up with it.
func on_door(into: Faces, m: Level.Mover) -> void:
	var c0 := level.regions[m.region].cells[0]
	if not _hidden(m) or view._tex(c0, "header", "") != "wall_pipes":
		return
	faces = into
	for c in level.regions[m.region].cells:
		for d in 4:
			var n := view._next(c, d)
			if n >= 0 and level.region[n] >= 0 and not view._mover(n) and level.room[n] >= 0 and level.cell(level.start.x, level.start.z) >= 0:
				var back := (d + 2) % 4
				if _bare(n, back) and view._tex(n, "wall", "") != "wall_tech":
					_pipes_on(_on_wall(n, back), 0.0, 1.0, m.pos, m.pos + 4.0, view._own(n))


## Plinth, belt and cornice of a wall that runs aslant, as high and as deep as on the straight ones; a furnace gets hoops.
func _bands(s: Level.Slant) -> void:
	var c := s.cell
	var picture := s.wall if s.wall != "" else view._tex(c, "wall", "wall_block")
	var lo := level.floor_h[c]
	var hi := level.ceil_h[c]
	if picture in NATURAL or level.sky_over(c) or hi - lo < 2.0:
		return
	var tex := "wall_pipes" if picture in STONE else "trim"
	if s.wall != "":
		for band: Array in [[lo, lo + 0.45, 0.2], [lo + 2.1, lo + 2.32, 0.1], [lo + 4.3, lo + 4.52, 0.1], [lo + 6.5, lo + 6.72, 0.1], [hi - 0.6, hi, 0.24]]:
			if band[1] <= hi and (band[1] == hi or band[1] < hi - 0.7):
				_band(s, band[0], band[1], band[2], "trim")
	elif hi - lo >= ARCHED:
		_band(s, lo, lo + 0.42, 0.135, tex)
		_band(s, lo + 3.2, lo + 3.45, 0.15, "trim")
		_band(s, hi - 0.55, hi, 0.24, tex)
	else:
		_band(s, lo, lo + 0.22, 0.0675, tex)
		_band(s, hi - 0.24, hi, 0.12, tex)


func _band(s: Level.Slant, lo: float, hi: float, deep: float, tex: String) -> void:
	var na := Vector3(s.na.x, 0, s.na.y)
	var nb := Vector3(s.nb.x, 0, s.nb.y)
	var a := Vector3(s.a.x, 0, s.a.y)
	var b := Vector3(s.b.x, 0, s.b.y)
	var way := (b - a).normalized() * signf(s.ub - s.ua)
	var fa := a + na * deep
	var fb := b + nb * deep
	var up := Vector3.UP
	var own := view._own(s.cell)
	var uv := func(y0: float, y1: float) -> Array[Vector2]:
		return [Vector2(s.ua, -y1) / 2, Vector2(s.ub, -y1) / 2, Vector2(s.ub, -y0) / 2, Vector2(s.ua, -y0) / 2] as Array[Vector2]
	faces.bent(tex, [fa + up * hi, fb + up * hi, fb + up * lo, fa + up * lo], uv.call(lo, hi), [na, nb, nb, na], way, own, [1.0, 1.0, 0.8, 0.8])
	faces.quad(tex, [a + up * hi, b + up * hi, fb + up * hi, fa + up * hi], uv.call(0.0, deep), Vector3.UP, way, own, [0.7, 0.7, 1.0, 1.0])
	faces.quad(tex, [fa + up * lo, fb + up * lo, b + up * lo, a + up * lo], uv.call(0.0, deep), Vector3.DOWN, way, own, [1.0, 1.0, 0.7, 0.7])


# ---------- columns, beams, doors, edges ----------

## A block of the map that stands alone is a column: it gets a foot, a head and bands.
func _pillars() -> void:
	for c in level.w * level.h:
		if level.region[c] >= 0:
			continue
		var alone := true
		for d in 4:
			var n := view._next(c, d)
			alone = alone and n >= 0 and level.region[n] >= 0 and not view._mover(n) and not level.sky_over(n) and level.cut[n] < 0
		if not alone:
			continue
		var n := view._next(c, 0)
		var own := view._own(n)
		var t := Transform3D(Basis.IDENTITY, Vector3(c % level.w + 0.5, 0, c / level.w + 0.5))
		var lo := level.floor_h[n]
		var hi := level.ceil_h[n]
		_ring(t, 0.5, 0.68, lo, lo + 0.32, "trim", own, 0.6)
		_ring(t, 0.5, 0.6, lo + 0.32, lo + 0.62, "trim", own)
		_ring(t, 0.5, 0.57, lo + 2.05, lo + 2.3, "trim", own)
		if hi - lo > 5.0:
			_ring(t, 0.5, 0.57, lo + 4.4, lo + 4.6, "trim", own)
			_ring(t, 0.5, 0.62, hi - 1.0, hi - 0.6, "trim", own)
		_ring(t, 0.5, 0.74, hi - 0.6, hi, "trim", own)


## A square collar round a column.
func _ring(t: Transform3D, inner: float, outer: float, lo: float, hi: float, tex: String, own: Vector2i, low := 1.0) -> void:
	for k in 4:
		var side := t * Transform3D(Basis(Vector3.UP, k * PI / 2), Vector3.ZERO)
		_face(side, [Vector3(-outer, hi, outer), Vector3(outer, hi, outer), Vector3(outer, lo, outer), Vector3(-outer, lo, outer)],
				Vector3.BACK, Vector3.RIGHT, Vector3.UP, tex, own, 1.0, low)
		for y: Array in [[hi, Vector3.UP], [lo, Vector3.DOWN]]:
			_face(side, [Vector3(-inner, y[0], inner), Vector3(inner, y[0], inner), Vector3(outer, y[0], outer), Vector3(-outer, y[0], outer)],
					y[1], Vector3.RIGHT, Vector3.FORWARD, tex, own)


## Girders under the ceiling, across the shorter side of a room, where its pillars stand.
func _beams() -> void:
	var done := {}
	for r in level.regions:
		var c0 := r.cells[0]
		var key := Vector2i(level.room[c0], roundi(level.ceil_h[c0] * 100.0))
		if level.room[c0] < 0 or done.has(key) or level.sky_over(c0) or view._tex(c0, "wall", "wall_block") in NATURAL:
			continue
		done[key] = true
		var box := Rect2i()
		var cells := {}
		for c in level.w * level.h:
			if level.region[c] >= 0 and level.room[c] == key.x and roundi(level.ceil_h[c] * 100.0) == key.y and not level.sky_over(c):
				cells[c] = true
				var p := Rect2i(c % level.w, c / level.w, 1, 1)
				box = p if box.size == Vector2i.ZERO else box.merge(p)
		var hi := level.ceil_h[c0]
		var tall := hi - level.floor_h[c0]
		if tall < 2.4 or cells.size() < 6 or _vaulted(c0 % level.w + 0.5, c0 / level.w + 0.5):  # a vault hides them
			continue
		var arched := tall >= ARCHED
		var along := box.size.x >= box.size.y  # the long side goes along x
		var long := box.size.x if along else box.size.y
		var bays := maxi(1, roundi(long / (4.0 if arched else 3.0)))
		for i in range(1, bays):
			var at := (box.position.x if along else box.position.y) + float(long) * i / bays
			var from := -1
			var across := box.size.y if along else box.size.x
			for k in across + 1:
				var x := floori(at) if along else box.position.x + k
				var z := box.position.y + k if along else floori(at)
				var open := k < across and cells.has(z * level.w + x) and dome_over(at if along else x + 0.5, z + 0.5 if along else at, 0.0).is_empty()
				if open and from < 0:
					from = k
				elif not open and from >= 0:
					var side := float(box.position.y if along else box.position.x)
					var lo := _to_rim(at, side + from, -1.0, along) - side
					var end := _to_rim(at, side + k, 1.0, along) - side
					var a := Vector3(at, 0, side + lo) if along else Vector3(side + lo, 0, at)
					var c := level.cell(at if along else side + from + 0.5, side + from + 0.5 if along else at)
					_girder(a, Vector3.BACK if along else Vector3.RIGHT, end - lo, hi, 0.62 if arched else 0.24, view._own(c), lo != from, end != k)
					from = -1


## The end of a girder at a dome: not at the last whole cell but at the ring of the dome. `way`: where the girder would go on.
func _to_rim(at: float, end: float, way: float, along: bool) -> float:
	var next := end + way * 0.5
	var dome := dome_over(at if along else next, next if along else at, 0.75)
	if dome.is_empty():
		return end
	var middle: Vector2 = dome["at"]
	var off := at - (middle.x if along else middle.y)
	var rim := (middle.y if along else middle.x) - way * sqrt(maxf(0.0, dome["r"] * dome["r"] - off * off))
	return rim if absf(rim - end) < 2.5 and absf(off) < dome["r"] else end


func _girder(at: Vector3, way: Vector3, long: float, hi: float, high: float, own: Vector2i, open_start := false, open_end := false) -> void:
	var t := Transform3D(Basis(way, Vector3.UP, way.cross(Vector3.UP)), at)
	var half := high * 0.32
	for i in ceili(long / 4.0):  # in pieces, so that each belongs to its part of the room
		var a := i * 4.0
		var b := minf(long, a + 4.0)
		var ends := int(not (open_start and a == 0.0)) + 2 * int(not (open_end and b == long))  # at a dome its end would shine alone in the dark
		_box(t, Vector3(a, hi - high, -half), Vector3(b, hi - high + 0.07, half), "trim", own, 1.0, false, ends)
		_box(t, Vector3(a, hi - high + 0.07, -0.05), Vector3(b, hi, 0.05), "trim", own, 1.0, true, ends)


## A frame round a door on both sides, over it a lamp in the colour of its card.
func _frame(m: Level.Mover) -> void:
	var cells := level.regions[m.region].cells
	for d in 4:
		var first := -1
		var count := 0
		for c in cells:
			var n := view._next(c, d)
			if n < 0 or level.region[n] < 0 or level.region[n] == m.region or level.sky_over(n):
				continue
			count += 1
			var before := view._next(n, (d + 1) % 4)  # seen from the room the wall runs the other way
			if before < 0 or not view._next(before, (d + 2) % 4) in cells:
				first = n
		if first < 0:
			continue
		var back := (d + 2) % 4
		var t := _on_wall(first, back)
		var own := view._own(first)
		var lo := maxf(m.home, level.floor_h[first])
		var top := minf(m.far, level.ceil_h[first])
		var room := level.ceil_h[first] - top
		var gate := count >= LevelView.GATE
		for u: Array in [[-0.46 if gate else -0.34, 0.0], [float(count), count + (0.46 if gate else 0.34)]]:
			_box(t, Vector3(u[0], lo, 0), Vector3(u[1], top, 0.32 if gate else 0.24), "trim", own, 0.6)
			if gate:  # a bar of light on each post
				var on: float = (u[0] + u[1]) / 2
				_box(t, Vector3(on - 0.05, lo + 0.9, 0.32), Vector3(on + 0.05, minf(top - 0.3, lo + 2.1), 0.35), "#" + String(view._tex(cells[0], "lamp", {"red": "ff2a10", "blue": "2f6cff"}.get(m.key, "ffa040"))), own)
			_box(t, Vector3(u[0] - 0.05, lo, 0), Vector3(u[1] + 0.05, lo + 0.3, 0.38 if gate else 0.3), "trim", own, 0.6)
		if room > 0.1:
			var high := minf(0.42, room)
			_box(t, Vector3(-0.54 if gate else -0.42, top, 0), Vector3(count + (0.54 if gate else 0.42), top + high, 0.4 if gate else 0.32), "trim", own)
			var lamp: String = view._tex(cells[0], "lamp", {"red": "ff2a10", "blue": "2f6cff"}.get(m.key, "ffa040"))
			var how := lamp.get_slice("~", 1) if "~" in lamp else ""
			var mid := Vector3(count / 2.0, top + high / 2, 0.4 if gate else 0.32)
			if how == "":
				_box(t, mid - Vector3(0.2, high * 0.22, 0), mid + Vector3(0.2, high * 0.22, 0.04), "#" + lamp, own)
			else:
				_beacon(t * Transform3D(Basis.IDENTITY, mid), "#" + lamp, own)
			door_lamps.append([t * (mid + Vector3(0, 0, 0.3)), Color(lamp.get_slice("~", 0)), how, own.y])


## A lamp that warns: a dome in a cage that sticks out of the wall.
func _beacon(t: Transform3D, tex: String, own: Vector2i) -> void:
	_tube(t, [Vector3(0, 0, -0.02), Vector3(0, 0, 0.05)], 0.19, 12, "trim", own, true)
	_tube(t, [Vector3(0, 0, 0.05), Vector3(0, 0, 0.2)], 0.125, 12, tex, own, true)
	for k in 4:
		var side := t * Transform3D(Basis(Vector3.BACK, k * PI / 2 + PI / 4), Vector3.ZERO)
		_box(side, Vector3(0.14, -0.012, 0.04), Vector3(0.165, 0.012, 0.25), "trim", own, 1.0, true)
		_box(side, Vector3(0, -0.012, 0.225), Vector3(0.165, 0.012, 0.25), "trim", own, 1.0, true)


## A worn steel lip where the floor breaks off.
func _edges() -> void:
	for c in level.w * level.h:
		if level.region[c] < 0 or view._mover(c) or view._tex(c, "wall", "wall_block") in NATURAL or level.sky_over(c):
			continue
		for d in 4:
			var n := view._next(c, d)
			if n >= 0 and level.region[n] >= 0 and not view._mover(n) and level.floor_h[n] < level.floor_h[c] - 0.4:
				var y := level.floor_h[c]
				_box(_on_wall(c, d), Vector3(0, y - 0.1, -0.06), Vector3(1, y + 0.025, 0.13), "trim", view._own(c), 1.0, true)


# ---------- what a level asks for ----------

func _inside(p: Dictionary) -> Vector2i:
	var at: Array = p.get("in", p.get("at", p.get("from", [0, 0, 0])))
	var out: Array = p.get("out", [0, 0, 0]) if not p.has("in") else [0, 0, 0]  # what hangs on a wall belongs to the room before it
	var c := level.cell(at[0] + out[0] * 0.3, at[-1] + out[2] * 0.3)
	return view._own(c)


static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## A round opening of 4 x 4 m in a wall with a turning fan and a fire behind it.
func _fan(p: Dictionary) -> void:
	var at := _v(p["at"])
	var d: int = p["side"]
	var into := LevelView.WALL_DIRS[d]
	var own := view._own(level.cell(at.x - into.x * 0.5, at.z - into.y * 0.5))
	var u := LevelView.WALL_DIRS[(d + 1) % 4]
	var t := Transform3D(Basis(Vector3(u.x, 0, u.y), Vector3.UP, Vector3(-into.x, 0, -into.y)), at)
	var r: float = p["r"]
	var deep := 1.7
	for i in 32:
		var a := TAU * i / 32
		var b := TAU * (i + 1) / 32
		var pa := Vector2(cos(a), sin(a))
		var pb := Vector2(cos(b), sin(b))
		var oa := pa * 2.0 / maxf(absf(pa.x), absf(pa.y))
		var ob := pb * 2.0 / maxf(absf(pb.x), absf(pb.y))
		_face(t, [Vector3(oa.x, oa.y, 0), Vector3(ob.x, ob.y, 0), Vector3(pb.x * r, pb.y * r, 0), Vector3(pa.x * r, pa.y * r, 0)],
				Vector3.BACK, Vector3.RIGHT, Vector3.UP, "wall_metal", own)
		_curve(t, pa * r, pb * r, 0.16, -deep, true, "trim", own)
		_curve(t, pa * (r + 0.2), pb * (r + 0.2), 0.0, 0.16, false, "trim", own)
		_face(t, [Vector3(pa.x * (r + 0.2), pa.y * (r + 0.2), 0.16), Vector3(pb.x * (r + 0.2), pb.y * (r + 0.2), 0.16), Vector3(pb.x * r, pb.y * r, 0.16), Vector3(pa.x * r, pa.y * r, 0.16)],
				Vector3.BACK, Vector3(pb.x - pa.x, pb.y - pa.y, 0).normalized(), Vector3(pa.x, pa.y, 0), "trim", own)
		_face(t, [Vector3(0, 0, -deep), Vector3(pa.x * r, pa.y * r, -deep), Vector3(pb.x * r, pb.y * r, -deep), Vector3(0, 0, -deep)],
				Vector3.BACK, Vector3.RIGHT, Vector3.UP, "#ff7a1c", own)
	for k in 2:  # bars before it
		var side := t * Transform3D(Basis(Vector3.BACK, k * PI / 2), Vector3.ZERO)
		_box(side, Vector3(-r, -0.07, -0.2), Vector3(r, 0.07, -0.08), "trim", own)
	_tube(t, [Vector3(0, 0, -0.75), Vector3(0, 0, -0.02)], 0.3, 14, "trim", own, true)
	# the blades
	var was := faces
	faces = Faces.new(true)
	for k in 5:
		var blade := Transform3D(Basis(Vector3.BACK, TAU * k / 5) * Basis(Vector3.RIGHT, 0.5), Vector3.ZERO)
		_box(blade, Vector3(0.2, -0.36, -0.02), Vector3(r - 0.06, 0.36, 0.02), "trim", own, 1.0, true)
	var node := MeshInstance3D.new()
	node.mesh = faces.meshes(view._material)[0][0]
	node.transform = t * Transform3D(Basis.IDENTITY, Vector3(0, 0, -0.65))
	node.layers = LevelView.layer(own.y)
	node.set_meta("at", node.transform)
	view.add_child(node)
	fans.append(node)
	faces = was


## What `build` makes round the point it hangs from becomes a thing of its own that swings by `much`.
func _hangs(from: Vector3, own: Vector2i, much: float, build: Callable) -> void:
	var was := faces
	faces = Faces.new(true)
	build.call()
	for part: Array in faces.meshes(view._material):
		var node := MeshInstance3D.new()
		node.mesh = part[0]
		node.position = from
		node.layers = LevelView.layer(own.y)
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # else every lamp near it draws its shadows anew in every picture
		node.set_meta("much", much)
		node.set_meta("phase", from.x * 1.7 + from.z * 2.3)
		view.add_child(node)
		swings.append(node)
	faces = was


## A pointed vault under the flat ceiling, along x: "box" [x0, z0, x1, z1], from "spring" at its sides up to "top";
## "ribs": at these x a rib goes across, between two of them two more go slantwise.
func _vault(p: Dictionary) -> void:
	var x0: float = p["box"][0]
	var z0: float = p["box"][1]
	var x1: float = p["box"][2]
	var z1: float = p["box"][3]
	var spring: float = p["spring"]
	var rise: float = float(p["top"]) - spring
	var on := func(x: float, k: float, lower := 0.0) -> Vector3:  # k: 0 at one side .. 1 at the other
		var t := 1.0 - absf(k * 2.0 - 1.0)
		return Vector3(x, spring + rise * (0.72 * sqrt(1.0 - (1.0 - t) * (1.0 - t)) + 0.28 * t) - lower, lerpf(z0, z1, k))
	var parts := maxi(8, 2 * ceili((z1 - z0) / 2.6))
	var bays := ceili((x1 - x0) / 4.0)
	var tex: String = p.get("tex", "wall_nave")
	for i in bays:
		var a := lerpf(x0, x1, float(i) / bays)
		var b := lerpf(x0, x1, float(i + 1) / bays)
		var gone := 0.0
		for j in parts:
			var k := float(j) / parts
			var l := float(j + 1) / parts
			var at: Array[Vector3] = [on.call(a, k), on.call(b, k), on.call(b, l), on.call(a, l)]
			var way := (at[3] - at[0]).normalized()
			var long := at[0].distance_to(at[3])
			var uv: Array[Vector2] = [Vector2(a, gone) / 4.0, Vector2(b, gone) / 4.0, Vector2(b, gone + long) / 4.0, Vector2(a, gone + long) / 4.0]
			gone += long
			var normal := way.cross(Vector3.RIGHT)
			normal = -normal if normal.y > 0.0 else normal
			var low := [1.0 if j > 0 else 0.6, 1.0 if j < parts - 1 else 0.6]
			faces.quad(tex, at, uv, normal, Vector3.RIGHT, _under((a + b) / 2, lerpf(z0, z1, (k + l) / 2)), [low[0], low[0], low[1], low[1]])
	var ribs: Array = p["ribs"]
	for x: float in ribs:
		_rib(func(k: float) -> Vector3: return on.call(x, k, 0.04), 0.3)
	for i in ribs.size() - 1:
		var a: float = ribs[i]
		var b: float = ribs[i + 1]
		_rib(func(k: float) -> Vector3: return on.call(lerpf(a, b, k), k, 0.02), 0.17)
		_rib(func(k: float) -> Vector3: return on.call(lerpf(b, a, k), k, 0.02), 0.17)
		var mid: Vector3 = on.call((a + b) / 2, 0.5, 0.3)  # a boss where they meet
		_tube(Transform3D.IDENTITY, [mid, mid + Vector3(0, 0.3, 0)], 0.42, 8, "trim", _under(mid.x, mid.z), true)
	_rib(func(k: float) -> Vector3: return on.call(lerpf(x0, x1, k), 0.5, 0.02), 0.15)


## The dome whose edge or inside is over this cell.
func dome_over(x: float, z: float, more := 0.75) -> Dictionary:
	for d in domes:
		if d["at"].distance_to(Vector2(x, z)) < d["r"] + more and absf(level.ceil_h[level.cell(x, z)] - d["spring"]) < 0.01:
			return d
	return {}


## A round dome over a hole in the ceiling: "at" [x, z], "r", from "spring" (the ceiling) to "top"; coffers between
## "ribs", in its crown a fan before a light ("sky": its colour).
func _dome(p: Dictionary) -> void:
	var middle := Vector2(p["at"][0], p["at"][2])
	var r: float = p["r"]
	var spring: float = p["spring"]
	var rise: float = float(p["top"]) - spring
	var ribs := int(p.get("ribs", 12))
	var tex: String = p.get("tex", "wall_basalt")
	var crown := 0.2  # of its width is open
	var last := acos(crown)
	var on := func(a: float, k: float, lower := 0.0) -> Vector3:
		var f := last * k
		var way := Vector2.from_angle(a)
		return Vector3(middle.x + way.x * (r * cos(f) - lower * cos(f)), spring + rise * sin(f) / sin(last) - lower * sin(f), middle.y + way.y * (r * cos(f) - lower * cos(f)))
	var n := ribs * 3
	var rows := 7
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		for j in rows:
			var k := float(j) / rows
			var l := float(j + 1) / rows
			var deep := -0.22 if i % 3 == 1 and j % 2 == 1 else 0.0  # a coffer goes in
			var at: Array[Vector3] = [on.call(a, l, deep), on.call(b, l, deep), on.call(b, k, deep), on.call(a, k, deep)]
			var normals: Array[Vector3] = []
			for q in at:
				normals.append(Vector3((middle.x - q.x) / (r * r), (spring - q.y) / (rise * rise) - 0.02, (middle.y - q.z) / (r * r)).normalized())
			var u := r * TAU / n / 2.0
			var uv: Array[Vector2] = [Vector2(i * u, -l * r * 0.7), Vector2((i + 1) * u, -l * r * 0.7), Vector2((i + 1) * u, -k * r * 0.7), Vector2(i * u, -k * r * 0.7)]
			var mid := (at[0] + at[2]) / 2
			var low := 0.6 if j == 0 else 1.0
			var own := _under(mid.x, mid.z)
			faces.bent(tex if deep == 0.0 else "wall_metal", at, uv, normals, (at[1] - at[0]).normalized(), own, [1.0, 1.0, low, low])
			if deep != 0.0:
				var rim: Array[Vector3] = [on.call(a, l), on.call(b, l), on.call(b, k), on.call(a, k)]
				for e in 4:
					var g := (e + 1) % 4
					var inner := (at[e] + at[g]) / 2
					faces.quad("trim", [rim[e], rim[g], at[g], at[e]], [Vector2(0, 0), Vector2(0.5, 0), Vector2(0.5, 0.11), Vector2(0, 0.11)], (mid - inner).normalized(), (rim[g] - rim[e]).normalized(), own, [1.0, 1.0, 0.6, 0.6])
	for i in ribs:
		_rib(func(k: float) -> Vector3: return on.call(TAU * i / ribs, k, 0.05), 0.2)
	for ring: Array in [[0.0, 0.3], [0.43, 0.13], [1.0, 0.26]]:
		for i in ribs:
			var path := []
			for j in 4:
				path.append(on.call(TAU * (i + j / 3.0) / ribs, ring[0], 0.05))
			_tube(Transform3D.IDENTITY, path, ring[1], 7, "trim", _under(path[1].x, path[1].z))
	# the crown: a light, before it a fan that turns
	var hole := r * crown
	var up := Vector3(middle.x, p["top"], middle.y)
	var own := _under(up.x, up.z)
	for i in 24:
		var a := Vector2.from_angle(TAU * i / 24) * hole
		var b := Vector2.from_angle(TAU * (i + 1) / 24) * hole
		_face(Transform3D.IDENTITY, [up + Vector3(a.x, 0, a.y), up + Vector3(b.x, 0, b.y), up + Vector3(b.x, 0.9, b.y), up + Vector3(a.x, 0.9, a.y)], Vector3(-a.x, 0, -a.y).normalized(), Vector3(b.x - a.x, 0, b.y - a.y).normalized(), Vector3.UP, "trim", own)
		_face(Transform3D.IDENTITY, [up + Vector3(0, 0.9, 0), up + Vector3(a.x, 0.9, a.y), up + Vector3(b.x, 0.9, b.y), up + Vector3(0, 0.9, 0)], Vector3.DOWN, Vector3.RIGHT, Vector3.FORWARD, String(p.get("sky", "#ff8a34")), own)
	var was := faces
	faces = Faces.new(true)
	for k in 5:
		var blade := Transform3D(Basis(Vector3.BACK, TAU * k / 5) * Basis(Vector3.RIGHT, 0.4), Vector3.ZERO)
		_box(blade, Vector3(0.14, -hole * 0.2, -0.02), Vector3(hole - 0.05, hole * 0.2, 0.02), "trim", own, 1.0, true)
	_tube(Transform3D.IDENTITY, [Vector3(0, 0, -0.2), Vector3(0, 0, 0.2)], 0.24, 12, "trim", own, true)
	var node := MeshInstance3D.new()
	node.mesh = faces.meshes(view._material)[0][0]
	node.transform = Transform3D(Basis(Vector3.RIGHT, PI / 2), up + Vector3(0, 0.35, 0))
	node.layers = LevelView.layer(own.y)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("at", node.transform)
	view.add_child(node)
	fans.append(node)
	faces = was


## A kerb of iron round a pool, broken where another liquid or a wall meets it.
func _kerb(p: Dictionary) -> void:
	for pool in level.pools:
		if pool.at.distance_to(Vector2(p["at"][0], p["at"][2])) > 0.1:
			continue
		var n := pool.ring.size()
		for i in n:
			var a := pool.ring[i]
			var b := pool.ring[(i + 1) % n]
			var c := level.cell((a.x + b.x) / 2, (a.y + b.y) / 2)
			if c < 0 or level.rim[c] < 0:
				continue
			var y := level.floor_h[c] + 0.02
			_tube(Transform3D.IDENTITY, [Vector3(a.x, y, a.y), Vector3(b.x, y, b.y)], 0.12, 6, "trim", view._own(c))
			if i % 4 == 0:  # bolts
				var out := (a - pool.at).normalized() * 0.2
				_tube(Transform3D.IDENTITY, [Vector3(a.x + out.x, y - 0.02, a.y + out.y), Vector3(a.x + out.x, y + 0.05, a.y + out.y)], 0.06, 6, "trim", view._own(c), true)


func _under(x: float, z: float) -> Vector2i:
	var c := level.cell(x, z)
	for d: Vector2 in [Vector2.ZERO, Vector2(1.6, 0), Vector2(-1.6, 0), Vector2(0, 1.6), Vector2(0, -1.6), Vector2(1.6, 1.6), Vector2(-1.6, -1.6)]:  # over a pillar: as beside it
		var n := level.cell(x + d.x, z + d.y)
		if n >= 0 and level.region[n] >= 0 and not view._mover(n):
			return view._own(n)
	return view._own(c)


## In short pieces, so that each belongs to its part of the room.
func _rib(on: Callable, r: float) -> void:
	for i in 8:
		var path := [on.call(i / 8.0), on.call((i + 0.5) / 8.0), on.call((i + 1) / 8.0)]
		var mid: Vector3 = path[1]
		_tube(Transform3D.IDENTITY, path, r, 6, "trim", _under(mid.x, mid.z))


func _vaulted(x: float, z: float) -> bool:
	for p: Dictionary in level.props:
		if p["what"] == "vault" and Rect2(p["box"][0], p["box"][1], p["box"][2] - p["box"][0], p["box"][3] - p["box"][1]).has_point(Vector2(x, z)):
			return true
	return false


## How high what is over a place really is: the dome, the vault or the flat ceiling; -INF under the open sky.
func roof(x: float, z: float) -> float:
	var c := level.cell(x, z)
	if c < 0 or level.region[c] < 0 or level.sky_over(c):
		return -INF
	for p: Dictionary in level.props:
		if p["what"] == "dome":
			var far := Vector2(x, z).distance_to(Vector2(p["at"][0], p["at"][2])) / float(p["r"])
			if far < 1.0:
				return lerpf(p["spring"], p["top"], minf(1.0, sqrt(1.0 - far * far) / sqrt(0.96)))  # its crown, 0.2 of the width, is flat
		elif p["what"] == "vault":
			var k := inverse_lerp(p["box"][1], p["box"][3], z)
			if k > 0.0 and k < 1.0 and x > p["box"][0] and x < p["box"][2]:
				var t := 1.0 - absf(k * 2.0 - 1.0)
				return lerpf(p["spring"], p["top"], 0.72 * sqrt(1.0 - (1.0 - t) * (1.0 - t)) + 0.28 * t)
	return level.ceil_h[c]


## Light that shines in the air has a lamp to come from: a bulb in a cage, or a shade if it shines down, on a rod from what is
## over it. Not where there is one already, nor for fire, what glows near the floor, the panels of a ceiling and the crown of a dome.
func _holder(d: Dictionary) -> void:
	var at := _v(d["at"])
	var how: String = d.get("fx", "")
	if not d.has("halo") or d.has("in") or how in ["fire", "heat"]:
		return
	var top := roof(at.x, at.z)
	var c := level.cell(at.x, at.z)
	if top < at.y + 0.1 or at.y < level.floor_h[c] + 2.2 or (how == "pulse" and top - at.y > 3.0) or String(level.legend[level.kind[c]].get("ceil_tex", "")) in Lamps.CEILINGS and dome_over(at.x, at.z, 0.0).is_empty():
		return
	for dome in domes:
		if dome["at"].distance_to(Vector2(at.x, at.z)) < dome["r"] * 0.2 and at.y > dome["spring"]:
			return
	for p: Dictionary in level.props:
		if p["what"] in ["shade", "bulb", "alarm"] and _v(p["at"]).distance_to(at) < 0.9:
			return
	for t: Array in level.things:
		if t[0] in ["brazier", "candles"] and Vector2(t[1], t[2]).distance_to(Vector2(at.x, at.z)) < 0.9:
			return
	var color := String(d["color"]) + ("~" + how if how != "" else "")
	if d.has("to") and absf(d["to"][0] - at.x) + absf(d["to"][2] - at.z) < 1.5:
		_shade({"at": [at.x, at.y + 0.2, at.z], "rod": maxf(0.1, top - at.y - 0.5), "color": color})
		return
	var up := top - at.y
	var own := _under(at.x, at.z)
	_hangs(Vector3(at.x, top, at.z), own, 0.03 / maxf(1.0, up), func() -> void:
		var t := Transform3D(Basis.IDENTITY, Vector3(0, -up, 0))
		_tube(t, [Vector3(0, 0.2, 0), Vector3(0, up, 0)], 0.022, 6, "trim", own)
		_tube(t, [Vector3(0, 0.13, 0), Vector3(0, 0.24, 0)], 0.13, 10, "trim", own, true)
		_tube(t, [Vector3(0, -0.13, 0), Vector3(0, 0.13, 0)], 0.075, 8, "#" + color, own, true)
		_tube(t, [Vector3(0, -0.2, 0), Vector3(0, -0.17, 0)], 0.09, 10, "trim", own, true)
		for i in 5:
			var way := Vector2.from_angle(TAU * i / 5) * 0.115
			_box(t, Vector3(way.x - 0.01, -0.19, way.y - 0.01), Vector3(way.x + 0.01, 0.14, way.y + 0.01), "trim", own, 1.0, true))


## Under the open sky there is no ceiling to hang from: a post with an arm, Thing knows how high.
func _gallows(foot: Vector3) -> void:
	var way := Vector3.RIGHT
	var most := -1.0
	for d: Vector2 in LevelView.WALL_DIRS:
		var at := foot + Vector3(d.x, 0, d.y) * 0.62
		var c := level.cell(at.x, at.z)
		if c < 0 or level.region[c] < 0 or absf(level.floor_h[c] - foot.y) > 0.01:
			continue
		var room := 9.0
		for o: Array in level.things:
			if o[0] != "hung" or o[1] != foot.x or o[2] != foot.z:
				room = minf(room, Vector2(o[1] - at.x, o[2] - at.z).length())
		if room > most:
			most = room
			way = Vector3(d.x, 0, d.y)
	var own := _under(foot.x, foot.z)
	var t := Transform3D(Basis(way, Vector3.UP, way.cross(Vector3.UP)), foot)
	var top := Thing.GALLOWS
	_box(t, Vector3(0.53, 0, -0.09), Vector3(0.71, top + 0.32, 0.09), "trim", own, 0.7, true)
	_box(t, Vector3(0.38, 0, -0.24), Vector3(0.86, 0.12, 0.24), "trim", own, 0.7, true)
	_box(t, Vector3(-0.22, top, -0.07), Vector3(0.9, top + 0.15, 0.07), "trim", own, 1.0, true)
	_bar(t, Vector3(0.6, top - 0.55, 0), Vector3(0.1, top + 0.02, 0), 0.05, own)


## A rope from the dome down to what was hung from the height of the flat ceiling.
func _hanger(to: Vector3) -> void:
	var top := roof(to.x, to.z)
	if top > to.y + 0.1:
		_tube(Transform3D.IDENTITY, [Vector3(to.x, top + 0.1, to.z), to], 0.035, 6, "cable", view._own(level.cell(to.x, to.z)))


## A chain from the ceiling, `long` metres below "at", a hook at its end if wanted.
func _chain(p: Dictionary) -> void:
	var from := _v(p["at"])
	from.y = maxf(from.y, roof(from.x, from.z))
	var long: float = p["long"] + from.y - float(p["at"][1])
	var own := _inside(p)
	_hangs(from, own, 0.09 * float(p["long"]) / long, func() -> void:
		var n := int(long / 0.13)
		for i in n:
			var t := Transform3D(Basis(Vector3.UP, PI / 2 * (i % 2)), Vector3(0, -i * 0.13, 0))
			for x: float in [-0.035, 0.035]:
				_box(t, Vector3(x - 0.012, -0.15, -0.012), Vector3(x + 0.012, 0.0, 0.012), "trim", own, 1.0, true)
			for y: float in [-0.15, 0.0]:
				_box(t, Vector3(-0.047, y - 0.012, -0.012), Vector3(0.047, y + 0.012, 0.012), "trim", own, 1.0, true)
		if p.get("hook", false):
			var path := []
			for k in 9:
				var a := PI * 0.5 - k * PI * 1.35 / 8.0
				path.append(Vector3(cos(a) * 0.13, -n * 0.13 - 0.16 + sin(a) * 0.13, 0))
			_tube(Transform3D.IDENTITY, path, 0.022, 6, "trim", own, true))


## A cog on a wall that turns; "at": its middle, "out": away from the wall, "speed": whole, against its neighbour the other way,
## "phase": in teeth.
func _gear(p: Dictionary) -> void:
	var out := _v(p["out"])
	var own := _inside(p)
	var r: float = p["r"]
	var teeth: int = p["teeth"]
	var t := Transform3D(Basis(Vector3.UP.cross(out), Vector3.UP, out), _v(p["at"]))
	_tube(t, [Vector3(0, 0, -0.6), Vector3(0, 0, 0.34)], 0.2, 12, "trim", own, true)
	var was := faces
	faces = Faces.new(true)
	var tip := r + 1.1 * PI * r / teeth * 0.5
	var root := r - 1.1 * PI * r / teeth * 0.5
	var inner := root * 0.8
	var deep := 0.13
	for k in teeth:
		var at: Array[Vector2] = []  # the outline of a tooth and the gap after it
		for q: Array in [[0.0, root], [0.14, tip], [0.38, tip], [0.52, root], [1.0, root]]:
			at.append(Vector2.from_angle(TAU * (k + float(q[0]) - 0.26) / teeth) * float(q[1]))
		for i in 4:
			var a := at[i]
			var b := at[i + 1]
			var ia := a.normalized() * inner
			var ib := b.normalized() * inner
			var side := (b - a).normalized()
			_face(Transform3D.IDENTITY, [Vector3(a.x, a.y, deep), Vector3(b.x, b.y, deep), Vector3(ib.x, ib.y, deep), Vector3(ia.x, ia.y, deep)], Vector3.BACK, Vector3.RIGHT, Vector3.UP, "trim", own)
			_face(Transform3D.IDENTITY, [Vector3(a.x, a.y, -deep), Vector3(b.x, b.y, -deep), Vector3(b.x, b.y, deep), Vector3(a.x, a.y, deep)], Vector3(side.y, -side.x, 0), Vector3(side.x, side.y, 0), Vector3.BACK, "trim", own)
			_curve(Transform3D.IDENTITY, ia, ib, deep, -deep, true, "trim", own)
	for k in 5:
		_box(Transform3D(Basis(Vector3.BACK, TAU * k / 5), Vector3.ZERO), Vector3(0.2, -r * 0.07, -0.07), Vector3(inner + 0.03, r * 0.07, 0.07), "trim", own, 1.0, true)
	_tube(Transform3D.IDENTITY, [Vector3(0, 0, -0.16), Vector3(0, 0, 0.2)], r * 0.2, 14, "trim", own, true)
	var node := MeshInstance3D.new()
	node.mesh = faces.meshes(view._material)[0][0]
	node.layers = LevelView.layer(own.y)
	node.set_meta("at", t)
	node.set_meta("speed", int(p.get("speed", 1)))
	node.set_meta("phase", float(p.get("phase", 0.0)) * TAU / teeth)
	node.transform = t
	view.add_child(node)
	fans.append(node)
	faces = was


## Something turned: `outline` goes from its foot to its top, [radius, height] each.
func _lathe(t: Transform3D, outline: Array, sides: int, tex: String, own: Vector2i, inward := false) -> void:
	var k := -1.0 if inward else 1.0
	for i in outline.size() - 1:
		var p: Vector2 = outline[i]
		var q: Vector2 = outline[i + 1]
		var n := Vector2(q.y - p.y, p.x - q.x).normalized() * k
		for j in sides:
			var a := Vector2.from_angle(TAU * j / sides)
			var b := Vector2.from_angle(TAU * (j + 1) / sides)
			var na := Vector3(a.x * n.x, n.y, a.y * n.x)
			var nb := Vector3(b.x * n.x, n.y, b.y * n.x)
			var wide := maxf(p.x, q.x) * TAU / sides
			var long := p.distance_to(q)
			var at: Array[Vector3] = [t * Vector3(a.x * q.x, q.y, a.y * q.x), t * Vector3(b.x * q.x, q.y, b.y * q.x), t * Vector3(b.x * p.x, p.y, b.y * p.x), t * Vector3(a.x * p.x, p.y, a.y * p.x)]
			var uv: Array[Vector2] = [Vector2(j * wide, -long) / 2, Vector2((j + 1) * wide, -long) / 2, Vector2((j + 1) * wide, 0) / 2, Vector2(j * wide, 0) / 2]
			faces.bent(tex, at, uv, [t.basis * na, t.basis * nb, t.basis * nb, t.basis * na], (t.basis * Vector3(b.x - a.x, 0, b.y - a.y)).normalized(), own, [1.0, 1.0, 1.0, 1.0])


## A ladle on a crane, tipped, that pours; "at": the middle of its foot, "top": where its chains end, "down": the slag below it.
func _ladle(p: Dictionary) -> void:
	var own := _inside(p)
	var r: float = p.get("r", 1.5)
	var foot := _v(p["at"])
	var high := r * 1.9
	var turned := Basis(Vector3.UP, deg_to_rad(float(p.get("turn", 0.0))))
	var axis := foot + Vector3(0, high * 0.6, 0)
	var t := Transform3D(turned * Basis(Vector3.BACK, -0.42), axis) * Transform3D(Basis.IDENTITY, Vector3(0, -high * 0.6, 0))
	_lathe(t, [Vector2(0.0, 0), Vector2(r * 0.62, 0), Vector2(r * 0.78, 0.18), Vector2(r * 0.97, high * 0.55)], 24, "wall_furnace", own)
	_lathe(t, [Vector2(r * 0.97, high * 0.55), Vector2(r * 1.1, high * 0.56), Vector2(r * 1.1, high * 0.68), Vector2(r * 0.99, high * 0.7), Vector2(r * 1.04, high * 0.94), Vector2(r * 1.13, high * 0.95), Vector2(r * 1.13, high), Vector2(r * 0.94, high)], 24, "trim", own)
	_lathe(t, [Vector2(r * 0.94, high), Vector2(r * 0.9, high * 0.7)], 24, "trim", own, true)
	_lathe(t, [Vector2(r * 0.93, high * 0.86), Vector2(0.0, high * 0.86)], 24, "#ff8a24~fire", own)
	var side := turned * Vector3.BACK
	for k: float in [-1.0, 1.0]:  # the arms it hangs by
		_tube(Transform3D.IDENTITY, [axis + side * k * r * 0.95, axis + side * k * (r * 1.32)], 0.16, 10, "trim", own, true)
		_bar(Transform3D.IDENTITY, axis + side * k * r * 1.25, axis + side * k * r * 1.25 + Vector3(0, high * 0.75, 0), 0.09, own)
		_bar(Transform3D.IDENTITY, axis + side * k * r * 1.25 + Vector3(0, high * 0.75, 0), Vector3(axis.x, maxf(p["top"], roof(axis.x, axis.z)), axis.z), 0.04, own)
	_bar(Transform3D.IDENTITY, axis - side * r * 1.35 + Vector3(0, high * 0.75, 0), axis + side * r * 1.35 + Vector3(0, high * 0.75, 0), 0.13, own)
	var lip := t * Vector3(r * 1.1, high * 0.98, 0)
	var ahead := turned * Vector3.RIGHT
	var path := []
	for i in 9:  # it falls in a bow
		var fall := i / 8.0
		path.append(Vector3(lip.x, lerpf(lip.y, p["down"], fall * fall), lip.z) + ahead * (fall * 0.7 - 0.12))
	_tube(Transform3D.IDENTITY, path, 0.17, 10, "#ffa038~fire", own)


func _curve(t: Transform3D, a: Vector2, b: Vector2, w0: float, w1: float, inward: bool, tex: String, own: Vector2i) -> void:
	var k := -1.0 if inward else 1.0
	var na := Vector3(a.x, a.y, 0).normalized() * k
	var nb := Vector3(b.x, b.y, 0).normalized() * k
	var way := Vector3(b.x - a.x, b.y - a.y, 0)
	_bent(t, [Vector3(a.x, a.y, w0), Vector3(b.x, b.y, w0), Vector3(b.x, b.y, w1), Vector3(a.x, a.y, w1)], [na, nb, nb, na], way.normalized(), Vector3.BACK, tex, own)


## The end of a pipe that blows steam, see Smoke.
func _steam(p: Dictionary) -> void:
	var at := _v(p["at"])
	var way := _v(p["way"]).normalized()
	_tube(Transform3D.IDENTITY, [at - way * 0.4, at], 0.07, 8, "pipe", _inside(p))
	_tube(Transform3D.IDENTITY, [at - way * 0.1, at + way * 0.02], 0.1, 8, "trim", _inside(p), true)


## Blood on the floor, see Litter; a torn cable, see Battle.
func _stain(_p: Dictionary) -> void:
	pass


func _words(_p: Dictionary) -> void:
	pass


func _sparks(_p: Dictionary) -> void:
	pass


## A bridge of girders from wall to wall with pipes on it.
func _truss(p: Dictionary) -> void:
	var from := _v(p["from"])
	var to := _v(p["to"])
	var way := (to - from).normalized()
	var long := from.distance_to(to)
	var t := Transform3D(Basis(way, Vector3.UP, way.cross(Vector3.UP)), from)
	var half: float = p.get("wide", 1.4) / 2
	var high: float = p.get("high", 0.9)
	var step := 1.5
	for i in ceili(long / step):
		var a := i * step
		var b := minf(long, a + step)
		var mid := t * Vector3((a + b) / 2, 0, 0)
		var c := level.cell(mid.x, mid.z)
		var own := view._own(c) if c >= 0 and level.region[c] >= 0 else _inside(p)
		for w: float in [-half, half]:
			for y: float in [0.0, high]:
				_bar(t, Vector3(a, y, w), Vector3(b, y, w), 0.055, own)
			_bar(t, Vector3(a, 0, w), Vector3(a, high, w), 0.04, own)
			_bar(t, Vector3(a, 0, w) if i % 2 == 0 else Vector3(a, high, w), Vector3(b, high, w) if i % 2 == 0 else Vector3(b, 0, w), 0.03, own)
		_bar(t, Vector3(a, 0, -half), Vector3(a, 0, half), 0.045, own)
		_box(t, Vector3(a, 0.05, -half + 0.05), Vector3(b, 0.08, half - 0.05), "floor_grate", own, 1.0, true)
		_tube(t, [Vector3(a, 0.3, -half * 0.45), Vector3(b, 0.3, -half * 0.45)], 0.2, 10, "pipe", own)
		_tube(t, [Vector3(a, 0.24, half * 0.2), Vector3(b, 0.24, half * 0.2)], 0.13, 8, "pipe", own)
		_tube(t, [Vector3(a, 0.2, half * 0.62), Vector3(b, 0.2, half * 0.62)], 0.08, 8, "pipe", own)


func _bar(t: Transform3D, a: Vector3, b: Vector3, r: float, own: Vector2i) -> void:
	var way := b - a
	var long := way.length()
	way /= long
	var side := (Vector3.UP if absf(way.y) < 0.9 else Vector3.BACK).cross(way).normalized()
	_box(t * Transform3D(Basis(way, side.cross(way) * -1.0, side), a), Vector3(0, -r, -r), Vector3(long, r, r), "trim", own, 1.0, true)


func _beam(a: Vector3, b: Vector3, r: float, tex: String, own: Vector2i) -> void:
	var way := b - a
	var long := way.length()
	way /= long
	var side := (Vector3.UP if absf(way.y) < 0.9 else Vector3.BACK).cross(way).normalized()
	_box(Transform3D(Basis(way, side.cross(way) * -1.0, side), a), Vector3(0, -r, -r), Vector3(long, r, r), tex, own, 1.0, true)


## Props of a drift: two posts and a beam across it. "at": the middle of the floor, "along": the way one goes, "x" or "z".
func _timber(p: Dictionary) -> void:
	var at := _v(p["at"])
	var side := Vector3.BACK if p["along"] == "x" else Vector3.RIGHT
	var half: float = p["wide"] / 2.0
	var high: float = p["high"]
	var own := _inside(p)
	for s: float in [-1.0, 1.0]:
		var foot := at + side * s * (half - 0.15)
		_beam(foot, foot + Vector3(0, high - 0.3, 0), 0.14, "timber", own)
		_beam(foot + Vector3(0, high - 1.0, 0), at + side * s * (half - minf(0.95, half * 0.6)) + Vector3(0, high - 0.3, 0), 0.08, "timber", own)
		posts.append([foot, 0.2, at.y + high])
	_beam(at - side * half + Vector3(0, high - 0.16, 0), at + side * half + Vector3(0, high - 0.16, 0), 0.16, "timber", own)


## Rails on sleepers: "way" [[x, z], ...] on the height of "at".
func _rails(p: Dictionary) -> void:
	var y: float = p["at"][1]
	var way: Array = p["way"]
	for i in way.size() - 1:
		var a := Vector3(way[i][0], y, way[i][1])
		var b := Vector3(way[i + 1][0], y, way[i + 1][1])
		var on := (b - a).normalized()
		var side := on.cross(Vector3.UP)
		var n := maxi(1, roundi(a.distance_to(b) / 0.75))
		for j in n:
			var here := a.lerp(b, (j + 0.5) / n)
			var own := _under(here.x, here.z)
			_beam(here - side * 0.52 + Vector3(0, 0.0, 0), here + side * 0.52, 0.055, "timber", own)
			for s: float in [-0.3, 0.3]:
				_beam(a.lerp(b, float(j) / n) + side * s + Vector3(0, 0.085, 0), a.lerp(b, float(j + 1) / n) + side * s + Vector3(0, 0.085, 0), 0.03, "trim", own)


## Icicles under the roof: "at" one of them, "all": [[x, z, how long], ...].
func _icicles(p: Dictionary) -> void:
	for q: Array in p["all"]:
		var top := roof(q[0], q[1])
		if top == -INF:
			continue
		var long: float = q[2]
		_lathe(Transform3D(Basis.IDENTITY, Vector3(q[0], top + 0.1, q[1])), [Vector2(0.01, -long), Vector2(long * 0.045, -long * 0.6), Vector2(long * 0.11, 0.0)], 6, "wall_ice", _under(q[0], q[1]))


## The tower over the shaft: four legs "r" from its middle, a wheel at the top, the rope down to the cage.
func _headframe(p: Dictionary) -> void:
	var at := _v(p["at"])
	var r: float = p["r"]
	var high: float = p["high"]
	var own := _inside(p)
	var on := func(x: int, z: int, k: float) -> Vector3: return at + Vector3(x * lerpf(r, 0.62, k), lerpf(0.55, high, k), z * lerpf(r, 0.62, k))
	var round_ := [[1, 1], [1, -1], [-1, -1], [-1, 1]]
	for i in 4:
		var u: Array = round_[i]
		var v: Array = round_[(i + 1) % 4]
		_beam(on.call(u[0], u[1], 0.0), on.call(u[0], u[1], 1.0), 0.13, "trim", own)
		for k: float in [0.42, 0.66, 0.86]:
			_beam(on.call(u[0], u[1], k), on.call(v[0], v[1], k), 0.07, "trim", own)
		for q: Array in [[0.42, 0.66], [0.66, 0.86]]:
			_beam(on.call(u[0], u[1], q[0]), on.call(v[0], v[1], q[1]), 0.045, "trim", own)
	_box(Transform3D(Basis.IDENTITY, at + Vector3(0, high, 0)), Vector3(-1.0, 0, -0.85), Vector3(1.0, 0.12, 0.85), "floor_grate", own, 1.0, true)
	var hub := at + Vector3(0, high + 0.95, 0)
	for s: float in [-0.35, 0.35]:
		_beam(at + Vector3(-0.7, high + 0.1, s), hub + Vector3(0, 0, s), 0.06, "trim", own)
		_beam(at + Vector3(0.7, high + 0.1, s), hub + Vector3(0, 0, s), 0.06, "trim", own)
	_beam(hub - Vector3(0, 0, 0.45), hub + Vector3(0, 0, 0.45), 0.07, "trim", own)
	var ring: Array = []
	for i in 18:
		ring.append(hub + Vector3(cos(TAU * i / 18), sin(TAU * i / 18), 0) * 0.8)
	for i in 18:
		_tube(Transform3D.IDENTITY, [ring[i], ring[(i + 1) % 18]], 0.075, 6, "trim", own)
		if i % 3 == 0:
			_beam(hub, ring[i], 0.03, "trim", own)
	_tube(Transform3D.IDENTITY, [at + Vector3(0, 2.0, 0), at + Vector3(0, high + 0.2, 0)], 0.035, 6, "cable", own)


## A container that hangs on a crane; "at": the middle of its lower side.
func _cargo(p: Dictionary) -> void:
	var own := _inside(p)
	var t := Transform3D(Basis(Vector3.UP, deg_to_rad(float(p.get("turn", 0.0)))), _v(p["at"]))
	var tex := "container_%s" % p["paint"]
	var far := Vector3(3.0, 2.4, 1.2)
	_box(t, Vector3(-far.x, 0.06, -far.z), Vector3(far.x, far.y - 0.06, far.z), tex, own, 1.0, true)
	for y: float in [0.0, far.y - 0.16]:
		for z: float in [-far.z, far.z]:
			_box(t, Vector3(-far.x - 0.05, y, z - 0.07), Vector3(far.x + 0.05, y + 0.16, z + 0.07), "trim", own, 1.0, true)
		for x: float in [-far.x, far.x]:
			_box(t, Vector3(x - 0.07, y, -far.z - 0.05), Vector3(x + 0.07, y + 0.16, far.z + 0.05), "trim", own, 1.0, true)
	var high: float = float(p["top"]) - t.origin.y
	var knot := Vector3(0, minf(high - 0.3, far.y + 1.5), 0)
	for x: float in [-far.x, far.x]:
		for z: float in [-far.z, far.z]:
			_box(t, Vector3(x - 0.08, 0.0, z - 0.08), Vector3(x + 0.08, far.y, z + 0.08), "trim", own, 1.0, true)
			_bar(t, Vector3(x, far.y, z), knot, 0.025, own)
	_box(t, knot - Vector3(0.22, 0.16, 0.22), knot + Vector3(0.22, 0.2, 0.22), "trim", own, 1.0, true)
	_bar(t, knot, Vector3(0, high, 0), 0.05, own)


func _pipe(p: Dictionary) -> void:
	var path: Array[Vector3] = []
	for a: Array in p["path"]:
		path.append(_v(a))
	_tube(Transform3D.IDENTITY, path, p["r"], 10, p.get("tex", "pipe"), _inside(p))


## Hangs between two points; `sag`: how deep.
func _cable(p: Dictionary) -> void:
	var a := _v(p["from"])
	var b := _v(p["to"])
	var path: Array[Vector3] = []
	for i in 9:
		var k := i / 8.0
		path.append(a.lerp(b, k) - Vector3(0, 4.0 * k * (1.0 - k) * float(p.get("sag", 0.5)), 0))
	_tube(Transform3D.IDENTITY, path, p.get("r", 0.035), 6, "cable", _inside(p))
	for end: Vector3 in [a, b]:
		var dome := dome_over(end.x, end.z, 0.0)
		if not dome.is_empty() and end.y > dome["spring"] - 1.2:
			_hanger(end)


## A lamp in a cage on a wall; `out`: away from it; its colour can end in "~" and how it shines.
func _bulb(p: Dictionary) -> void:
	var out := _v(p["out"])
	_cage(Transform3D(Basis(Vector3.UP.cross(out), Vector3.UP, out), _v(p["at"])), "#" + String(p["color"]), _inside(p))


func _cage(t: Transform3D, tex: String, own: Vector2i) -> void:
	_box(t, Vector3(-0.13, -0.2, 0), Vector3(0.13, 0.2, 0.05), "trim", own)
	_tube(t, [Vector3(0, -0.13, 0.13), Vector3(0, 0.13, 0.13)], 0.06, 8, tex, own, true)
	for y: float in [-0.16, 0.0, 0.16]:
		_box(t, Vector3(-0.1, y - 0.012, 0.05), Vector3(0.1, y + 0.012, 0.22), "trim", own)
	for x: float in [-0.1, 0.1]:
		_box(t, Vector3(x - 0.012, -0.16, 0.2), Vector3(x + 0.012, 0.16, 0.22), "trim", own)


## A warning lamp on a wall or on the floor.
func _alarm(p: Dictionary) -> void:
	var out := _v(p["out"])
	var right := Vector3.RIGHT if absf(out.y) > 0.9 else Vector3.UP.cross(out)
	_beacon(Transform3D(Basis(right, out.cross(right), out), _v(p["at"])), "#" + String(p["color"]), _inside(p))


## A lamp under a shade on a rod from the ceiling.
func _shade(p: Dictionary) -> void:
	var own := _inside(p)
	var at := _v(p["at"])
	var short := float(p.get("rod", 1.0)) + 0.3
	var up := maxf(short, roof(at.x, at.z) - at.y)
	_hangs(at + Vector3(0, up, 0), own, (0.035 + 0.05 * float(p.get("swing", 0.0))) * short / up, _shade_at.bind(p, own, Transform3D(Basis.IDENTITY, Vector3(0, -up, 0)), up))


func _shade_at(p: Dictionary, own: Vector2i, t: Transform3D, up: float) -> void:
	_tube(t, [Vector3(0, 0.3, 0), Vector3(0, up, 0)], 0.03, 6, "trim", own)
	var r0 := 0.12
	var r1 := 0.42
	for i in 14:
		var a := Vector2.from_angle(TAU * i / 14)
		var b := Vector2.from_angle(TAU * (i + 1) / 14)
		for k: Array in [[1.0, "trim"], [-1.0, "#" + String(p["color"])]]:
			var n0 := Vector3(a.x, 0.9, a.y).normalized() * float(k[0])
			var n1 := Vector3(b.x, 0.9, b.y).normalized() * float(k[0])
			_bent(t, [Vector3(a.x * r0, 0.3, a.y * r0), Vector3(b.x * r0, 0.3, b.y * r0), Vector3(b.x * r1, 0, b.y * r1), Vector3(a.x * r1, 0, a.y * r1)],
					[n0, n1, n1, n0], Vector3(b.x - a.x, 0, b.y - a.y).normalized(), Vector3.UP, k[1], own)


# ---------- the shapes ----------

## `ends`: 1 with its side at a.x, 2 with the one at b.x, 3 both.
func _box(t: Transform3D, a: Vector3, b: Vector3, tex: String, own: Vector2i, low := 1.0, back := false, ends := 3) -> void:
	var s := [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, b.y, a.z), Vector3(a.x, b.y, a.z),
			Vector3(a.x, a.y, b.z), Vector3(b.x, a.y, b.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
	_face(t, [s[7], s[6], s[5], s[4]], Vector3.BACK, Vector3.RIGHT, Vector3.UP, tex, own, 1.0, low)
	if ends & 2:
		_face(t, [s[6], s[2], s[1], s[5]], Vector3.RIGHT, Vector3.FORWARD, Vector3.UP, tex, own, 1.0, low)
	if ends & 1:
		_face(t, [s[3], s[7], s[4], s[0]], Vector3.LEFT, Vector3.BACK, Vector3.UP, tex, own, 1.0, low)
	_face(t, [s[3], s[2], s[6], s[7]], Vector3.UP, Vector3.RIGHT, Vector3.FORWARD, tex, own)
	_face(t, [s[4], s[5], s[1], s[0]], Vector3.DOWN, Vector3.RIGHT, Vector3.BACK, tex, own)
	if back:
		_face(t, [s[2], s[3], s[0], s[1]], Vector3.FORWARD, Vector3.LEFT, Vector3.UP, tex, own, 1.0, low)


## The outline (u, w) of an upright from its left end on the wall to its right end.
func _prism(t: Transform3D, outline: Array, lo: float, hi: float, tex: String, own: Vector2i) -> void:
	for i in outline.size() - 1:
		var a: Vector2 = outline[i]
		var b: Vector2 = outline[i + 1]
		var way := (b - a).normalized()
		_face(t, [Vector3(a.x, hi, a.y), Vector3(b.x, hi, b.y), Vector3(b.x, lo, b.y), Vector3(a.x, lo, a.y)],
				Vector3(-way.y, 0, way.x), Vector3(way.x, 0, way.y), Vector3.UP, tex, own)


## Round, along a path; `closed`: with flat ends.
func _tube(t: Transform3D, path: Array, r: float, sides: int, tex: String, own: Vector2i, closed := false) -> void:
	var rings := []
	var side := Vector3.ZERO
	for i in path.size():
		var way := ((path[mini(i + 1, path.size() - 1)] as Vector3) - (path[maxi(i - 1, 0)] as Vector3)).normalized()
		if side == Vector3.ZERO:
			side = (Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT).cross(way).normalized()
		side = (side - way * side.dot(way)).normalized()
		var up := way.cross(side)
		var ring: Array[Vector3] = []
		for k in sides:
			var a := TAU * k / sides
			ring.append(side * cos(a) + up * sin(a))
		rings.append(ring)
	var gone := 0.0
	for i in path.size() - 1:
		var a: Vector3 = path[i]
		var b: Vector3 = path[i + 1]
		var long := a.distance_to(b)
		var way := (b - a) / long
		for k in sides:
			var m := (k + 1) % sides
			var n := [rings[i][k], rings[i + 1][k], rings[i + 1][m], rings[i][m]]
			var v0 := TAU * r * k / sides
			var v1 := TAU * r * (k + 1) / sides
			var at: Array[Vector3] = [t * (a + n[0] * r), t * (b + n[1] * r), t * (b + n[2] * r), t * (a + n[3] * r)]
			var uv: Array[Vector2] = [Vector2(gone, v0) / 2, Vector2(gone + long, v0) / 2, Vector2(gone + long, v1) / 2, Vector2(gone, v1) / 2]
			var normals: Array[Vector3] = [t.basis * n[0], t.basis * n[1], t.basis * n[2], t.basis * n[3]]
			faces.bent(tex, at, uv, normals, t.basis * way, own, [1.0, 1.0, 1.0, 1.0])
		gone += long
	if closed:
		for e: Array in [[0, -1.0], [path.size() - 1, 1.0]]:
			var middle: Vector3 = path[e[0]]
			var ring: Array = rings[e[0]]
			var way: Vector3 = (ring[0] as Vector3).cross(ring[1]).normalized() * float(e[1])
			for k in sides:
				_face(t, [middle, middle + ring[k] * r, middle + ring[(k + 1) % sides] * r, middle], way, ring[0], way.cross(ring[0]), tex, own)


func _face(t: Transform3D, p: Array, normal: Vector3, right: Vector3, up: Vector3, tex: String, own: Vector2i, high := 1.0, low := 1.0) -> void:
	_bent(t, p, [normal, normal, normal, normal], right, up, tex, own, high, low)


## `p`: upper left, upper right, lower right, lower left; the picture is laid on by metres along `right` and `up`.
func _bent(t: Transform3D, p: Array, n: Array, right: Vector3, up: Vector3, tex: String, own: Vector2i, high := 1.0, low := 1.0) -> void:
	var at: Array[Vector3] = []
	var uv: Array[Vector2] = []
	var normals: Array[Vector3] = []
	for i in 4:
		at.append(t * (p[i] as Vector3))
		uv.append(Vector2((p[i] as Vector3).dot(right), -(p[i] as Vector3).dot(up)) / LevelView.M_PER_TEX)
		normals.append((t.basis * (n[i] as Vector3)).normalized())
	faces.bent(tex, at, uv, normals, (t.basis * right).normalized(), own, [high, high, low, low])
