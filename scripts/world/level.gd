class_name Level
extends RefCounted
## A level: a grid of 1 m cells, each with its own floor and ceiling height.
## Cells of one letter that touch form a region (one light, one lift or door).
## Walking, falling and shots are worked out on this grid, without physics.

## A second floor may lie over the first ("upper" in the file): then every list has the cells twice, the upper ones
## `deck` further on. Over its slab the upper cell is open to the old ceiling, under it the lower cell ends.

const SOLID := -1
const THICK := 0.3  # of a slab
const LOW := 0.5  # with less room than this over its feet nobody is under a slab, but on it
const MAX_REGIONS := 512

var w := 0
var h := 0
var deck := 0  # cells of one storey if there are two, else 0
var legend: Array[Dictionary] = []  # what a letter of the map means
var kind := PackedInt32Array()  # legend index of a cell
var region := PackedInt32Array()  # region of a cell, SOLID in a wall
var floor_h := PackedFloat32Array()
var ceil_h := PackedFloat32Array()
var regions: Array[Region] = []
var movers: Array[Mover] = []
var start := Vector3.ZERO
var start_angle := 0.0
var things: Array = []
var origin: Array = []  # the things as the file has them, line by line; `lines`: as they are with the edits, null: taken away
var lines: Array = []
var line_of := PackedInt32Array()  # thing -> its line
var gone := {}  # thing -> the lines before it that were taken away
var astray: Array = []  # edits of what is not in the file
var aloft := {}  # the numbers of those on the second floor: "^shooter" in the file
var lights: Array = []  # see Lamps
var lamp_gap := 0.0  # metres: of the lamps that hang by themselves none is nearer to another, for a level that is one big room
var props: Array = []  # what stands or hangs there for the eye only, see Dressing
var room := PackedInt32Array()  # cells that the same lamps reach have the same number, doors have -1
var title := ""
var music := "dock"
var place := ""  # which level it is: the name of its file
var par := 0  # seconds a quick player needs
var after: Array = []  # the lines shown when it is done
var haze := "dust"  # what hangs in the air
var pressed: Array[String] = []  # switches
var seen := PackedByteArray()  # cells the player has seen, for the map
var slants: Array[Slant] = []  # walls that run aslant through open cells: cut corners, round halls, columns
var cut := PackedInt32Array()  # the slant of a cell or -1
var pools: Array[Pool] = []  # round pits with a liquid
var rim := PackedInt32Array()  # the pool whose edge runs through a cell or -1
var rails := PackedByteArray()  # for each cell on which of its four sides a railing stands: 1 2 4 8, see SIDES; empty: none in this level
var tight := PackedByteArray()  # cells with too much wall in them to walk through


## A straight piece of wall from `a` to `b` through one cell, from its floor to its ceiling. Neighbouring pieces meet
## at the borders of the cells, see Map.carve in tools/level_kit.py.
class Slant:
	var cell := 0
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var out := Vector2.ZERO  # away from the wall
	var na := Vector2.ZERO  # the same at each end, for the light on something round
	var nb := Vector2.ZERO
	var ua := 0.0  # metres along the whole wall
	var ub := 0.0
	var wall := ""  # a look of its own
	var solid := PackedVector2Array()  # the part of the cell inside the wall

	func holds(p: Vector2) -> bool:
		return out.dot(p - a) < 0.0

	## From the nearest point of the wall to `p`; inside it the way out.
	func away(p: Vector2) -> Vector2:
		var best := Vector2(INF, INF)
		for i in solid.size():
			var d := p - Geometry2D.get_closest_point_to_segment(p, solid[i], solid[(i + 1) % solid.size()])
			if d.length_squared() < best.length_squared():
				best = d
		return best


## A round hole in the floor. The cells wholly inside are of the liquid, those at its edge of the floor around.
class Pool:
	var at := Vector2.ZERO
	var r := 1.0
	var floor_h := 0.0
	var region := 0
	var kind := 0
	var ring := PackedVector2Array()  # its edge as it is drawn

	func holds(x: float, z: float) -> bool:
		return Vector2(x, z).distance_squared_to(at) < r * r


class Region:
	var kind := 0
	var cells := PackedInt32Array()
	var light := Color(1, 1, 1)
	var fx := ""  # flicker, pulse, strobe
	var phase := 0.0
	var mover: Mover = null


## A lift (its floor moves) or a door (its ceiling moves).
class Mover:
	enum { REST, GOING, AWAY, BACK }
	var region := 0
	var door := false
	var home := 0.0
	var far := 0.0
	var pos := 0.0
	var speed := 2.5
	var wait := 3.0
	var delay := 0.0  # before it leaves with someone who stepped on
	var state := REST
	var timer := 0.0
	var armed := true  # a lift takes a passenger again only after they stepped off
	var moved := false
	var key := ""  # the card that opens it
	var secret := false
	var found := false
	var shown := false  # a gate that is no secret: the wall goes on above it
	var trap := ""  # opens by itself when this thing is taken
	var box := Rect2()  # of a door on the map, see before()
	var along_x := false
	var crack := false  # thin ice: it goes down under whoever stands on it, and freezes again


static var edits := ""  # a folder with what the player changed in the test mode, see Editor


## A monster that was taken away for good: the others keep their places in the list, on them hangs who is an elite one.
static func _gap(l: Level, before: int, line: Array) -> void:
	if not l.gone.has(before):
		l.gone[before] = []
	l.gone[before].append(line)


static func load_file(path: String) -> Level:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(data is Dictionary, "bad level file " + path)
	var l := Level.new()
	l.place = path.get_file().get_basename()
	l.origin = data.get("things", []).duplicate(true)
	l.lines = l.origin.duplicate(true)
	if edits != "":
		Editor.amend(l, data)
	var kept := []
	for i in l.lines.size():
		var line: Variant = l.lines[i]
		if line != null and not String(line[0]).begins_with("-"):
			l.line_of.append(i)
			kept.append(line.duplicate())
		elif i < l.origin.size():
			var was: Array = l.origin[i].duplicate()
			was[0] = String(was[0]).trim_prefix("-").trim_prefix("^")
			_gap(l, kept.size(), was)
	data["things"] = kept
	l._parse(data)
	return l


func _parse(data: Dictionary) -> void:
	title = data.get("title", "")
	music = data.get("music", "dock")
	par = int(data.get("par", 0))
	after = data.get("after", [])
	haze = data.get("air", {"lab": "flakes", "forge": "embers"}.get(music, "dust"))
	var rows: Array = data["rows"]
	h = rows.size()
	w = String(rows[0]).length()
	var index := {}
	for letter: String in data["legend"]:
		index[letter] = legend.size()
		legend.append(data["legend"][letter])
	var n := w * h
	kind.resize(n)
	region.resize(n)
	floor_h.resize(n)
	ceil_h.resize(n)
	seen.resize(n)
	for z in h:
		var row: String = rows[z]
		assert(row.length() == w, "row %d is %d long, not %d" % [z, row.length(), w])
		for x in w:
			var k: int = index[row[x]]
			var c := z * w + x
			kind[c] = k
			region[c] = SOLID if legend[k].get("solid", false) else -2
	if data.has("upper"):
		_lay_deck(data["upper"], index)
	_find_regions()
	if deck > 0:
		_part_storeys()
	_find_rooms()
	_find_slants(data.get("slants", []))
	_find_pools(data.get("pools", []), index)
	if deck > 0:  # slanting walls and columns go through both storeys
		for c in deck:
			cut[c + deck] = cut[c]
			tight[c + deck] = tight[c]
	lights = data.get("lights", [])
	lamp_gap = float(data.get("lamp_gap", 0.0))
	props = data.get("props", [])
	var s: Array = data["start"]
	start_angle = deg_to_rad(float(s[2]))
	start = Vector3(float(s[0]), 0, float(s[1]))
	start.y = floor_h[cell(start.x, start.z)]
	things = data.get("things", [])
	if data.get("railed", false):
		_put_rails()
	for i in things.size():
		if String(things[i][0]).begins_with("^"):
			things[i][0] = String(things[i][0]).substr(1)
			assert(region[cell(things[i][1], things[i][2]) + deck] >= 0, "nothing to stand on: %s" % [things[i]])
			aloft[i] = true


const SIDES: Array[Vector2i] = [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]  # as LevelView.WALL_DIRS
const DEEP := 1.5  # a railing stands where it goes down farther than this
const GAP := 4  # and not where one is to jump across: so many cells
const HOLDS := 0.3  # so far from the edge it keeps whoever walks


## What lies beside a cell on this side, of the storey one would step on; -1 outside.
func beside(c: int, d: int) -> int:
	var x := c % w + SIDES[d].x
	var z := row(c) + SIDES[d].y
	if x < 0 or z < 0 or x >= w or z >= h:
		return -1
	return _storey(z * w + x, floor_h[c], 0.56)


func _falls_off(c: int, n: int) -> bool:
	return n >= 0 and region[n] >= 0 and regions[region[n]].mover == null and floor_h[n] < floor_h[c] - DEEP and ceil_h[n] > floor_h[c] + 1.0


## Along every edge over a drop, but for lifts, plates that throw and gaps to jump.
func _put_rails() -> void:
	rails.resize(region.size())
	for c in region.size():
		if region[c] < 0 or regions[region[c]].mover or legend[kind[c]].has("throw"):
			continue
		for d in 4:
			if not _falls_off(c, beside(c, d)):
				continue
			var over := false
			for i in range(2, GAP + 2):
				var x := c % w + SIDES[d].x * i
				var z := row(c) + SIDES[d].y * i
				if x < 0 or z < 0 or x >= w or z >= h:
					break
				var n := _storey(z * w + x, floor_h[c], 0.56)
				if region[n] < 0:
					break
				if absf(floor_h[n] - floor_h[c]) < 0.6:
					over = true
					break
			if not over:
				rails[c] |= 1 << d


## Who walks is held by a railing; who jumps gets over it.
func behind_rails(was: Vector3, to: Vector3) -> Vector3:
	if rails.is_empty():
		return to
	var c := cell_at(was)
	if c < 0 or rails[c] == 0:
		return to
	var x := float(c % w)
	var z := float(row(c))
	if rails[c] & 1:
		to.z = maxf(to.z, minf(was.z, z + HOLDS))
	if rails[c] & 2:
		to.x = minf(to.x, maxf(was.x, x + 1.0 - HOLDS))
	if rails[c] & 4:
		to.z = minf(to.z, maxf(was.z, z + 1.0 - HOLDS))
	if rails[c] & 8:
		to.x = maxf(to.x, minf(was.x, x + HOLDS))
	return to


## The rows of the upper floor; a space is where there is none.
func _lay_deck(rows: Array, index: Dictionary) -> void:
	assert(rows.size() == h, "the upper floor has other rows")
	deck = w * h
	kind.resize(deck * 2)
	region.resize(deck * 2)
	floor_h.resize(deck * 2)
	ceil_h.resize(deck * 2)
	seen.resize(deck * 2)
	for z in h:
		var row: String = rows[z]
		assert(row.length() == w, "upper row %d is %d long, not %d" % [z, row.length(), w])
		for x in w:
			var c := z * w + x
			kind[c + deck] = kind[c]
			region[c + deck] = SOLID
			if row[x] != " ":
				assert(region[c] != SOLID and x > 0 and z > 0 and x < w - 1 and z < h - 1, "a slab in a wall: %d, %d" % [x, z])
				kind[c + deck] = index[row[x]]
				region[c + deck] = -2


## The room of a cell is cut in two by its slab.
func _part_storeys() -> void:
	for c in deck:
		var up := c + deck
		if region[up] < 0:
			continue
		assert(regions[region[c]].mover == null and regions[region[up]].mover == null, "a slab and a lift or a door in one place")
		ceil_h[up] = ceil_h[c]
		ceil_h[c] = floor_h[up] - THICK
		assert(ceil_h[c] - floor_h[c] > 0.0 and ceil_h[up] - floor_h[up] > 0.0, "no room at a slab")


func _find_regions() -> void:
	for c0 in region.size():
		if region[c0] != -2:
			continue
		var r := Region.new()
		var id := regions.size()
		r.kind = kind[c0]
		region[c0] = id
		var todo := PackedInt32Array([c0])
		while not todo.is_empty():
			var c := todo[todo.size() - 1]
			todo.remove_at(todo.size() - 1)
			r.cells.append(c)
			for n: int in [c - 1, c + 1, c - w, c + w]:
				if n >= 0 and n < region.size() and region[n] == -2 and kind[n] == r.kind:
					region[n] = id
					todo.append(n)
		regions.append(r)
		_set_up(r, id)
	assert(regions.size() <= MAX_REGIONS, "too many regions")


func _find_slants(list: Array) -> void:
	cut.resize(region.size())
	cut.fill(-1)
	tight.resize(region.size())
	for d: Array in list:
		var s := Slant.new()
		s.cell = int(d[1]) * w + int(d[0])
		s.a = Vector2(d[2], d[3])
		s.b = Vector2(d[4], d[5])
		s.na = Vector2(d[6], d[7])
		s.nb = Vector2(d[8], d[9])
		s.ua = d[10]
		s.ub = d[11]
		s.wall = d[12]
		s.out = (s.b - s.a).orthogonal().normalized()
		s.out *= signf(s.out.dot(s.na + s.nb))
		var corner := Vector2(d[0], d[1])
		var box := [corner, corner + Vector2(1, 0), corner + Vector2(1, 1), corner + Vector2(0, 1)]
		for i in 4:  # the cell without its open side
			var p: Vector2 = box[i]
			var q: Vector2 = box[(i + 1) % 4]
			var hp := s.out.dot(p - s.a)
			var hq := s.out.dot(q - s.a)
			if hp <= 0.0:
				s.solid.append(p)
			if hp * hq < 0.0:
				s.solid.append(p.lerp(q, hp / (hp - hq)))
		cut[s.cell] = slants.size()
		tight[s.cell] = 1 if s.out.dot(corner + Vector2(0.5, 0.5) - s.a) < 0.3 else 0
		slants.append(s)


func _find_pools(list: Array, index: Dictionary) -> void:
	rim.resize(region.size())
	rim.fill(-1)
	for d: Array in list:
		var p := Pool.new()
		p.at = Vector2(d[0], d[1])
		p.r = d[2]
		p.kind = index[d[3]]
		var inside := cell(p.at.x + float(d[5]), p.at.y + float(d[6]))
		p.region = region[inside]
		p.floor_h = floor_h[inside]
		var n := ceili(p.r * TAU / 0.45)
		for i in n:
			p.ring.append(p.at + Vector2.from_angle(TAU * i / n) * p.r)
		for c: Array in d[4]:
			rim[int(c[1]) * w + int(c[0])] = pools.size()
		pools.append(p)


## The pool that lies under this place, though its cell is of dry floor.
func pool_at(x: float, z: float, y := -INF) -> Pool:
	var c := cell_at(Vector3(x, y, z))  # a slab over it is dry
	if c < 0 or rim[c] < 0 or not pools[rim[c]].holds(x, z):
		return null
	return pools[rim[c]]


func in_slant(x: float, z: float) -> bool:
	var c := cell(x, z)
	return c >= 0 and cut[c] >= 0 and slants[cut[c]].holds(Vector2(x, z))


## This side of a cell lies wholly inside its slanting wall: nobody sees it.
func buried(c: int, d: int) -> bool:
	if cut[c] < 0:
		return false
	var s := slants[cut[c]]
	var p := Vector2(c % w, c / w)
	var a: Vector2 = p + [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)][d]
	var b: Vector2 = p + [Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(0, 0)][d]
	return s.out.dot(a - s.a) < 0.002 and s.out.dot(b - s.a) < 0.002


## The level between its doors, also cut where the ceiling comes down.
func _find_rooms() -> void:
	room.resize(region.size())
	room.fill(-1)
	var id := 0
	for c0 in region.size():
		if room[c0] >= 0 or _between(c0):
			continue
		room[c0] = id
		var todo := PackedInt32Array([c0])
		while not todo.is_empty():
			var c := todo[todo.size() - 1]
			todo.remove_at(todo.size() - 1)
			for n: int in [c - 1, c + 1, c - w, c + w] if deck == 0 else open_to(c):
				if n >= 0 and n < room.size() and room[n] < 0 and not _between(n) and (absf(ceil_h[n] - ceil_h[c]) <= 2.0 or (deck > 0 and under_deck(n) != under_deck(c))):
					room[n] = id
					todo.append(n)
		id += 1


func _between(c: int) -> bool:
	return region[c] < 0 or (regions[region[c]].mover != null and regions[region[c]].mover.door)


func _set_up(r: Region, id: int) -> void:
	var def := legend[r.kind]
	var fl := float(def.get("floor", 0))
	var ce := float(def.get("ceil", 4))
	for c in r.cells:
		floor_h[c] = fl
		ceil_h[c] = ce
	if def.has("stairs"):
		_stairs(r, def["stairs"])
	var l: Variant = def.get("light", 0.8)
	r.light = Color(l[0], l[1], l[2]) if l is Array else Color(l, l, l)
	r.fx = def.get("fx", "")
	r.phase = float(id) * 1.7
	if def.has("lift") or def.has("door"):
		var m := Mover.new()
		m.door = def.has("door")
		var d: Dictionary = def["door"] if m.door else def["lift"]
		m.region = id
		m.home = fl  # a closed door: its ceiling on the floor
		m.far = float(d["to"])
		m.pos = m.home
		m.speed = float(d.get("speed", 2.5))
		m.wait = float(d.get("wait", 3.0))
		m.key = d.get("key", "")
		m.secret = d.get("secret", false)
		m.trap = d.get("trap", "")
		m.crack = d.get("crack", false)
		m.shown = d.get("shown", false)
		r.mover = m
		movers.append(m)
		_apply(m)


## Steps of one cell each: "stairs": {"dir": "x+", "from": 0, "to": 3}
func _stairs(r: Region, d: Dictionary) -> void:
	var dir: String = d["dir"]
	var lo := 1 << 30
	var hi := -1
	for c in r.cells:
		var v := c % w if dir[0] == "x" else c / w
		lo = mini(lo, v)
		hi = maxi(hi, v)
	var steps := hi - lo + 1
	for c in r.cells:
		var v := c % w if dir[0] == "x" else c / w
		var i := v - lo if dir[1] == "+" else hi - v
		floor_h[c] = lerpf(float(d["from"]), float(d["to"]), float(i + 1) / float(steps))


func cell(x: float, z: float) -> int:
	var ix := floori(x)
	var iz := floori(z)
	return iz * w + ix if ix >= 0 and iz >= 0 and ix < w and iz < h else -1


## The cell of the storey on which someone is, by their feet.
func cell_at(p: Vector3) -> int:
	var c := cell(p.x, p.z)
	return c + deck if deck > 0 and c >= 0 and region[c + deck] >= 0 and ceil_h[c] - p.y < LOW else c


## Where thing number `i` stands.
func place_of(i: int) -> Vector3:
	var at := Vector3(float(things[i][1]), 0, float(things[i][2]))
	at.y = floor_h[cell(at.x, at.z) + (deck if aloft.has(i) else 0)]
	return at


## Its row on the map, of either storey.
func row(c: int) -> int:
	return (c - deck if deck > 0 and c >= deck else c) / w


## The middle of a cell on the map, of either storey.
func mid(c: int) -> Vector2:
	if deck > 0:
		c %= deck
	return Vector2(c % w + 0.5, c / w + 0.5)


func under_deck(c: int) -> bool:
	return deck > 0 and c < deck and region[c + deck] >= 0


## All cells beside this one that its air reaches, of both storeys.
func open_to(c: int) -> Array[int]:
	var out: Array[int] = []
	for n: int in [c - 1, c + 1, c - w, c + w]:
		if n >= 0 and n < region.size() and region[n] >= 0:
			out.append(n)
		if deck > 0:
			var o := n - deck if n >= deck else n + deck
			if o >= 0 and o < region.size() and region[o] >= 0 and minf(ceil_h[o], ceil_h[c]) - maxf(floor_h[o], floor_h[c]) > 0.01:
				out.append(o)
	return out


func note(x: float, z: float, y := -INF) -> void:
	var c := cell_at(Vector3(x, y, z))
	if c >= 0 and region[c] >= 0:
		seen[c] = 1


## In the air of the level: not in a wall, under a floor or above a ceiling.
func is_open(p: Vector3) -> bool:
	var c := cell(p.x, p.z)
	if deck > 0 and c >= 0 and region[c + deck] >= 0 and p.y >= ceil_h[c]:
		c += deck
	return c >= 0 and region[c] >= 0 and p.y > floor_h[c] and p.y < ceil_h[c] and not (cut[c] >= 0 and slants[cut[c]].holds(Vector2(p.x, p.z)))


func sky_over(c: int) -> bool:
	return c >= 0 and region[c] >= 0 and legend[kind[c]].get("ceil_tex", "") == "sky"


## A shot that went off into the sky: `hit` as from ray().
func is_sky(hit: Dictionary) -> bool:
	if hit["what"] == "ceil":
		return sky_over(hit["cell"])
	if hit["what"] == "wall" and sky_over(hit["cell"]):  # over a lower piece of sky
		return (hit["pos"] as Vector3).y > ceil_h[hit["cell"]]
	return false


func region_at(p: Vector3) -> Region:
	var c := cell_at(p)
	return regions[region[c]] if c >= 0 and region[c] >= 0 else null


func def_at(p: Vector3) -> Dictionary:
	var wet := pool_at(p.x, p.z, p.y)
	if wet:
		return legend[wet.kind]
	var r := region_at(p)
	return legend[r.kind] if r else {}


# ---------- walking ----------

func _blocks(ix: int, iz: int, feet: float, tall: float, step: float) -> bool:
	if ix < 0 or iz < 0 or ix >= w or iz >= h:
		return true
	var c := iz * w + ix
	if region[c] < 0:
		return true
	if deck > 0 and region[c + deck] >= 0 and floor_h[c + deck] <= feet + step:
		c += deck
	return floor_h[c] > feet + step or ceil_h[c] - maxf(floor_h[c], feet) < tall


## Of a cell of the map the storey whose floor is under these feet.
func _storey(c: int, feet: float, step: float) -> int:
	return c + deck if deck > 0 and region[c + deck] >= 0 and floor_h[c + deck] <= feet + step else c


## Moves a body by `by` (x, z), sliding along whatever it can't step over.
func slide(p: Vector3, by: Vector2, radius: float, tall: float, step: float) -> Vector3:
	var parts := maxi(1, ceili(by.length() / (radius * 0.5)))
	for i in parts:
		var was := p
		p.x += by.x / parts
		p.z += by.y / parts
		p = _push_out(p, radius, tall, step)
		if _blocks(floori(p.x), floori(p.z), p.y, tall, step) and not _blocks(floori(was.x), floori(was.z), was.y, tall, step):
			return was
		if in_slant(p.x, p.z) and not in_slant(was.x, was.z):
			return was
	return p


func _push_out(p: Vector3, radius: float, tall: float, step: float) -> Vector3:
	for pass_i in 4:
		var deepest := 0.0001
		var push := Vector2.ZERO
		for iz in range(floori(p.z - radius), floori(p.z + radius) + 1):
			for ix in range(floori(p.x - radius), floori(p.x + radius) + 1):
				if not _blocks(ix, iz, p.y, tall, step):
					if cut[iz * w + ix] >= 0:
						var s := slants[cut[iz * w + ix]]
						var at := Vector2(p.x, p.z)
						var off := s.away(at)
						var near := off.length()
						if floori(p.x) == ix and floori(p.z) == iz and s.holds(at):  # inside: straight out
							near = s.out.dot(at - s.a)
							off = s.out * near
						if radius - near > deepest and absf(near) > 0.00001:
							deepest = radius - near
							push = off / near * deepest
					continue
				var d := Vector2(p.x - clampf(p.x, ix, ix + 1), p.z - clampf(p.z, iz, iz + 1))
				var far := d.length()
				if far < 0.00001:
					continue  # inside the cell: slide() takes the step back
				if radius - far > deepest:
					deepest = radius - far
					push = d / far * deepest
		if push == Vector2.ZERO:
			break
		p.x += push.x
		p.z += push.y
	return p


## The floor under a body: the highest one it stands on with any part.
func ground(p: Vector3, radius: float, tall: float, step: float) -> float:
	var c := cell(p.x, p.z)
	var best := floor_h[_storey(c, p.y, step)] if c >= 0 and region[c] >= 0 else p.y
	var wet := pool_at(p.x, p.z, p.y)
	if wet:
		best = wet.floor_h
	var r := radius * 0.95
	for iz in range(floori(p.z - r), floori(p.z + r) + 1):
		for ix in range(floori(p.x - r), floori(p.x + r) + 1):
			if _blocks(ix, iz, p.y, tall, step):
				continue
			var d := Vector2(p.x - clampf(p.x, ix, ix + 1), p.z - clampf(p.z, iz, iz + 1))
			var far := d.length()
			var on := rim[_storey(iz * w + ix, p.y, step)]
			if on >= 0:  # only what is left of the floor holds
				far = maxf(far, pools[on].r - Vector2(p.x, p.z).distance_to(pools[on].at))
			if far < r:
				best = maxf(best, floor_h[_storey(iz * w + ix, p.y, step)])
	return best


## The lowest ceiling over a body.
func roof(p: Vector3, radius: float) -> float:
	var low := INF
	for iz in range(floori(p.z - radius * 0.95), floori(p.z + radius * 0.95) + 1):
		for ix in range(floori(p.x - radius * 0.95), floori(p.x + radius * 0.95) + 1):
			var c := cell_at(Vector3(ix, p.y, iz))
			if c >= 0 and region[c] >= 0 and floor_h[c] < p.y + 0.5:
				low = minf(low, ceil_h[c])
	return low


# ---------- shots and sight ----------

## The first thing of the level a ray meets: {t, pos, normal, what} or {}.
func ray(from: Vector3, dir: Vector3, reach: float) -> Dictionary:
	var ix := floori(from.x)
	var iz := floori(from.z)
	var sx := 1 if dir.x > 0 else -1
	var sz := 1 if dir.z > 0 else -1
	var dtx := absf(1.0 / dir.x) if absf(dir.x) > 1e-6 else INF
	var dtz := absf(1.0 / dir.z) if absf(dir.z) > 1e-6 else INF
	var tx := (ix + (1 if sx > 0 else 0) - from.x) / dir.x if dtx < INF else INF
	var tz := (iz + (1 if sz > 0 else 0) - from.z) / dir.z if dtz < INF else INF
	var enter := 0.0
	var up := 0  # `deck` while the ray is over a slab
	var c0 := cell(from.x, from.z)
	if deck > 0 and c0 >= 0 and region[c0 + deck] >= 0 and from.y >= ceil_h[c0]:
		up = deck
	while true:
		if ix < 0 or iz < 0 or ix >= w or iz >= h:
			return {}
		var c := iz * w + ix + up
		if region[c] < 0:
			return {}
		var leave := minf(minf(tx, tz), reach)
		var y := from.y + dir.y * leave
		if cut[c] >= 0:
			var s := slants[cut[c]]
			var toward := s.out.x * dir.x + s.out.y * dir.z
			var off := s.out.x * (from.x - s.a.x) + s.out.y * (from.z - s.a.y)
			var t := enter if off + toward * enter < -0.0005 else (-off / toward if toward < -1e-7 else INF)
			if t <= leave:
				var there := from.y + dir.y * t
				if there >= floor_h[c] and there <= ceil_h[c]:
					return _hit(from, dir, t, Vector3(s.out.x, 0, s.out.y), "wall", c)
		if y < floor_h[c] and dir.y < 0:
			var t := (floor_h[c] - from.y) / dir.y
			var wet: Pool = pool_at(from.x + dir.x * t, from.z + dir.z * t) if rim[c] >= 0 else null
			if not wet:
				return _hit(from, dir, t, Vector3.UP, "floor", c)
			t = (wet.floor_h - from.y) / dir.y
			if t <= leave:
				return _hit(from, dir, t, Vector3.UP, "floor", c)
		if y > ceil_h[c] and dir.y > 0:
			var t := (ceil_h[c] - from.y) / dir.y
			return _hit(from, dir, t, Vector3.DOWN, "ceil", c)
		if leave >= reach:
			return {}
		var normal := Vector3.ZERO
		if tx < tz:
			ix += sx
			tx += dtx
			normal.x = -sx
		else:
			iz += sz
			tz += dtz
			normal.z = -sz
		enter = leave
		var n := iz * w + ix
		if deck > 0:
			up = deck if n >= 0 and n < deck and region[n + deck] >= 0 and y > ceil_h[n] else 0
			n += up  # the edge of a slab is a wall of the upper cell
		if ix < 0 or iz < 0 or ix >= w or iz >= h or region[n] < 0 or y < floor_h[n] or y > ceil_h[n]:
			return _hit(from, dir, leave, normal, "wall", n)
	return {}


func _hit(from: Vector3, dir: Vector3, t: float, normal: Vector3, what: String, c: int) -> Dictionary:
	return {"t": t, "pos": from + dir * t, "normal": normal, "what": what, "cell": c}


func sees(a: Vector3, b: Vector3) -> bool:
	var d := b - a
	var far := d.length()
	return far < 0.01 or ray(a, d / far, far - 0.01).is_empty()


# ---------- lifts, doors, light ----------

## The player presses "use": starts the first lift or door in front of them.
func use(p: Vector3, angle: float, keys: Array = []) -> Mover:
	var m := facing(p, angle)
	return m if m and m.trap == "" and not m.crack and (m.key == "" or m.key in keys) and launch(m) else null


## The first lift or door in front of someone.
func facing(p: Vector3, angle: float) -> Mover:
	var dir := Vector2(cos(angle), sin(angle))
	for i in range(0, 9):
		var at := Vector2(p.x, p.z) + dir * (i * 0.2)
		var c := cell(at.x, at.y)
		if c < 0 or region[c] < 0:
			return null
		if regions[region[c]].mover:
			return regions[region[c]].mover
	return null


## An ordinary door: neither a secret nor a trap. It opens for whoever comes near.
static func opens(m: Mover) -> bool:
	return m.door and not m.secret and m.trap == ""


## Whether someone stands before this door or in it, not only on the other side of a wall.
func before(m: Mover, p: Vector3, far: float) -> bool:
	var cells := regions[m.region].cells
	if not m.box.has_area():
		m.box = Rect2(cells[0] % w, cells[0] / w, 1, 1)
		for c: int in cells:
			m.box = m.box.expand(Vector2(c % w, c / w)).expand(Vector2(c % w + 1, c / w + 1))
		m.along_x = region[cells[0] - 1] >= 0 and region[cells[0] - 1] != m.region  # one walks through it along x
	var off := Vector2(maxf(m.box.position.x - p.x, p.x - m.box.end.x), maxf(m.box.position.y - p.z, p.z - m.box.end.y))
	return absf(p.y - m.home) < 1.2 and (off.x < far and off.y < 0.3 if m.along_x else off.y < far and off.x < 0.3)


## The ice has given way here: cold water.
func broken_ice(p: Vector3) -> bool:
	var r := region_at(p)
	return r != null and r.mover != null and r.mover.crack and r.mover.pos < r.mover.home - 0.15


## The switch in front of someone: {"id", "say"} or {}. Its letter stands for one switch.
func switch_ahead(p: Vector3, angle: float) -> Dictionary:
	var dir := Vector2(cos(angle), sin(angle))
	for i in range(0, 9):
		var at := Vector2(p.x, p.z) + dir * (i * 0.2)
		var c := cell(at.x, at.y)
		if c >= 0 and region[c] < 0:
			return legend[kind[c]].get("switch", {})
	return {}


func press(id: String) -> void:
	pressed.append(id)
	for def in legend:
		if def.has("switch") and def["switch"]["id"] == id:
			def["wall"] = "wall_switch_on"


func launch(m: Mover) -> bool:
	if m.state == Mover.GOING or (m.state == Mover.AWAY and not m.door):
		return false
	m.state = Mover.BACK if m.door and m.state == Mover.AWAY else Mover.GOING
	m.delay = 0.0
	return true


## `bodies`: [position, radius, height] of everyone a lift carries or a door spares.
## Returns the movers whose sound changes: [mover, "start" or "stop"].
func move(dt: float, bodies: Array) -> Array:
	var news := []
	var near := {}
	var on := {}
	_touched(bodies, near, on)
	for m in movers:
		var was := m.state
		var here := _anyone(m, near, on)
		m.moved = false
		match m.state:
			Mover.REST:
				if not m.door and m.trap == "":
					if not here:
						m.armed = true
						m.delay = 0.0
					elif m.armed:
						if m.crack and m.delay == 0.0:
							news.append([m, "crack"])
						m.delay += dt
						if m.delay > 0.45:
							m.armed = false
							launch(m)
			Mover.GOING:
				_step(m, m.far, dt)
				if is_equal_approx(m.pos, m.far):
					m.state = Mover.AWAY
					m.timer = m.wait
			Mover.AWAY:
				m.timer -= dt
				if m.timer <= 0.0 and not (m.door and here):
					m.state = Mover.BACK
			Mover.BACK:
				if m.door and here:
					m.state = Mover.GOING
				else:
					_step(m, m.home, dt)
					if is_equal_approx(m.pos, m.home):
						m.state = Mover.REST
						m.armed = not here
		if m.state != was:
			if m.state == Mover.GOING or m.state == Mover.BACK:
				news.append([m, "start"])
			else:
				news.append([m, "stop"])
	return news


func _step(m: Mover, to: float, dt: float) -> void:
	m.pos = move_toward(m.pos, to, m.speed * dt)
	m.moved = true
	_apply(m)


func _apply(m: Mover) -> void:
	for c in regions[m.region].cells:
		if m.door:
			ceil_h[c] = m.pos
		else:
			floor_h[c] = m.pos


func _anyone(m: Mover, near: Dictionary, on: Dictionary) -> bool:
	return near.has(m.region) if m.door else on.get(m.region, INF) < m.pos + 0.1


## Looked up once for all doors and lifts. `near`: the regions somebody touches, `on`: how low the lowest stands who is on one.
func _touched(bodies: Array, near: Dictionary, on: Dictionary) -> void:
	for b: Array in bodies:
		var p: Vector3 = b[0]
		var r: float = b[1]
		for iz in range(maxi(0, floori(p.z - r)), mini(h - 1, floori(p.z + r)) + 1):
			for ix in range(maxi(0, floori(p.x - r)), mini(w - 1, floori(p.x + r)) + 1):
				near[region[iz * w + ix]] = true
		var c := cell(p.x, p.z)
		if c >= 0:
			on[region[c]] = minf(on.get(region[c], INF), p.y)


const STORM := 11.0  # seconds from one lightning to the next


## 0 dark, 1 the brightest moment of a lightning.
static func lightning(time: float) -> float:
	var t := fmod(time, STORM) - 4.0
	if t < 0.0 or t > 0.62:
		return 0.0
	return 1.0 - t / 0.1 if t < 0.1 else (0.8 * (1.0 - (t - 0.2) / 0.42) if t > 0.2 else 0.0)


const HEAT := 22.0  # seconds from one glow of the plates over the furnaces to the next


## 0 cold, up to 0.5 the warning, 1 it burns.
static func heat(time: float) -> float:
	var t := fmod(time, HEAT) - 12.0
	if t < 2.0:
		return 0.5 * smoothstep(0.0, 2.0, t)
	return 1.0 if t < 7.0 else 1.0 - smoothstep(7.0, 9.0, t)


## What a plate does to whoever stands on it now, in health a second.
func glows(p: Vector3, time: float) -> float:
	var c := cell(p.x, p.z)
	if c < 0 or region[c] < 0 or p.y > floor_h[c] + 0.05 or heat(time) < 0.95:
		return 0.0
	return legend[kind[c]].get("heat", 0.0)


const SQUALL := 34.0  # seconds from one squall to the next
const BLIND := 11.0  # metres one sees while the sand flies


## 0 the usual storm, 1 the sand flies so thick that nobody sees far.
static func squall(time: float) -> float:
	var t := fmod(time, SQUALL) - 18.0
	return smoothstep(0.0, 2.0, t) * (1.0 - smoothstep(9.0, 11.0, t))


## Whether the sand hides `b` from `a` now.
func veiled(a: Vector3, b: Vector3, time: float) -> bool:
	return haze == "sand" and a.distance_to(b) > BLIND and squall(time) > 0.6 and (sky_over(cell(b.x, b.z)) or sky_over(cell(a.x, a.z)))


## How bright a lamp with this effect is now.
static func beat(fx: String, phase: float, time: float) -> float:
	var k := 1.0
	match fx:
		"flicker":  # a failing lamp: mostly on, short drops
			var n := sin(time * 11.0 + phase) + sin(time * 27.0 + phase * 3.0) + sin(time * 5.3)
			k = 0.35 if n > 1.25 else (0.7 if n > 0.9 else 1.0)
		"pulse":
			k = 0.72 + 0.28 * sin(time * 2.4 + phase)
		"storm":  # under the open sky
			k = 1.0 + lightning(time) * 1.3
		"heat":  # plates over a furnace
			k = 0.45 + 3.6 * heat(time) * (0.92 + 0.08 * sin(time * 17.0 + phase))
		"fire":
			k = 0.84 + 0.1 * sin(time * 7.3 + phase) + 0.08 * sin(time * 13.7 + phase * 2.0)
		"blink":  # an alarm; all of them together
			k = 0.03 + 0.97 * smoothstep(0.0, 0.5, sin(time * 3.6))
		"strobe":
			k = 1.0 if fmod(time + phase, 1.1) < 0.16 else 0.4
	return k
