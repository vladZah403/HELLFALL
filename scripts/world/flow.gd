class_name Flow
extends RefCounted
## The way to the player from every cell of the level: how many steps it takes.

const FAR := 1 << 20
const STEP := 0.56
const HEAD := 1.8  # so high must be a way from one storey to the other

const AT_ONCE := 260  # cells looked at in one step of the game: a big level takes a few steps

var level: Level
var steps := PackedInt32Array()
var _from := -1
var _age := 0.0
var _wet := PackedByteArray()  # cells that hurt
var _ways := PackedByteArray()  # for each cell which of its four neighbours can walk into it: 1 2 4 8, and 16 32 64 128 where a door or a lift decides
var _shore := PackedInt32Array()  # cells beside those that hurt, found on the way
var _over := {}  # cell -> the cells of the other storey one can walk or drop into from it
var _edge := PackedByteArray()  # 1: it is in _over
var _lifts := {}  # cell -> [lowest, highest]: where a lift takes who stands on it
# the work that goes on: `steps` stays as it was until it is done
var _new := PackedInt32Array()
var _new_from := -1
var _todo := PackedInt32Array()
var _i := 0
var _wade := false  # through what hurts, too


func _init(l: Level) -> void:
	level = l
	_wet.resize(l.region.size())
	for c in _wet.size():
		_wet[c] = 1 if level.legend[level.kind[c]].has("hurt") else 0
	for m in l.movers:
		if not m.door and m.trap == "":
			for c in l.regions[m.region].cells:
				_lifts[c] = [minf(m.home, m.far), maxf(m.home, m.far)]


## Worked out again when the player changes the cell, and now and then for doors and
## lifts. The first time, or after a second without a look, all in one go.
func update(p: Vector3, dt: float) -> void:
	_age += dt
	if _new_from < 0:
		var c := level.cell_at(p)
		if c < 0 or level.region[c] < 0 or (_age < 0.5 and (c == _from or _age < 0.12)):
			return
		_age = 0.0
		_new_from = c
		_wade = _hurts(c)  # the player stands in acid: then they follow there too
		_look_at_ways()
		_new.resize(level.region.size())
		_new.fill(FAR)
		_shore.clear()
		_new[c] = 0
		_todo = PackedInt32Array([c])
		_i = 0
	_spread(1 << 30 if steps.is_empty() or dt >= 1.0 else AT_ONCE)


func _spread(most: int) -> void:
	var w := level.w
	while true:
		while _i < _todo.size():
			if most <= 0:
				return
			most -= 1
			var a := _todo[_i]
			_i += 1
			var far := _new[a] + 1
			var ways := _ways[a]
			var bit := 1
			for b: int in [a - 1, a + 1, a - w, a + w]:
				if ways & (bit * 17) and _new[b] == FAR:
					if _wet[b] == 1 and not _wade:
						_shore.append(a)
					elif ways & bit or passes(b, a):
						_new[b] = far
						if level.tight[b] == 0:  # one may stand there, but not walk through
							_todo.append(b)
				bit *= 2
			if _edge[a] == 1:
				for b: int in _over[a]:
					if _new[b] == FAR and passes(b, a):
						if _wet[b] == 1 and not _wade:
							_shore.append(a)
						else:
							_new[b] = far
							if level.tight[b] == 0:
								_todo.append(b)
		if _wade:
			break
		_wade = true  # whoever fell into the acid finds the way out
		_todo = _shore.duplicate()
		_i = 0
	var old := steps
	steps = _new
	_new = old
	_from = _new_from
	_new_from = -1


## What never changes is asked once.
func _look_at_ways() -> void:
	if not _ways.is_empty():
		return
	var w := level.w
	_ways.resize(level.region.size())
	_edge.resize(_ways.size())
	if level.deck > 0:
		_look_over()
	for a in _ways.size():
		if level.region[a] < 0:
			continue
		var bit := 1
		for b: int in [a - 1, a + 1, a - w, a + w]:
			if b >= 0 and b < _ways.size() and level.region[b] >= 0:
				if level.regions[level.region[a]].mover or level.regions[level.region[b]].mover:
					_ways[a] |= bit * 16
				elif passes(b, a):
					_ways[a] |= bit
			bit *= 2


## Where one storey meets the other: stairs that end at a slab, an edge to drop from.
func _look_over() -> void:
	for a in level.region.size():
		if level.region[a] < 0:
			continue
		for b in level.open_to(a):
			if (a < level.deck) != (b < level.deck) and minf(level.ceil_h[a], level.ceil_h[b]) - maxf(level.floor_h[a], level.floor_h[b]) >= HEAD:
				if not _over.has(a):
					_over[a] = []
				_over[a].append(b)
				_edge[a] = 1


func _hurts(c: int) -> bool:
	return _wet[c] == 1


## Is b below a slab that ends at the floor of a? Then there is a wall between them, no edge to drop from.
func under(a: int, b: int) -> bool:
	return level.under_deck(b) and level.ceil_h[b] < level.floor_h[a] + HEAD - 0.1 and not level.regions[level.region[a]].mover


## Can one walk from cell a to its neighbour b?
func passes(a: int, b: int) -> bool:
	if level.region[a] < 0 or level.region[b] < 0 or under(a, b):
		return false
	if level.floor_h[b] > level.floor_h[a] + STEP:
		if not (_lifts.has(a) or _lifts.has(b)):
			return false
		var from: float = _lifts[a][1] if _lifts.has(a) else level.floor_h[a]
		if (_lifts[b][0] if _lifts.has(b) else level.floor_h[b]) > from + STEP:
			return false
	for c: int in [a, b]:
		var m := level.regions[level.region[c]].mover
		if m and m.door and (m.key != "" or m.secret or m.trap != "") and m.pos < m.far - 0.5:
			return false  # only the player opens those
	return true


## Which way to go from `p`: {dir, next} or {} if there is no way.
## `falls`: false for those that fly.
func way(p: Vector3, falls := true) -> Dictionary:
	var c := level.cell_at(p)
	if c < 0 or steps.is_empty() or steps[c] == FAR:
		return {}
	if falls and _edge[c] == 1 and c < level.deck and p.y > level.floor_h[c] + STEP:  # over the edge of a slab: down first, not back onto it
		for b: int in _over[c]:
			if absf(level.floor_h[b] - p.y) < STEP + 0.1:
				return {"dir": (level.mid(c) - Vector2(p.x, p.z)).normalized(), "next": c}
	var next := _next(c, _hurts(c) or _hurts(_from))
	if next < 0 and steps[c] > 0:  # a dry spot with nothing but acid round it: a bridge that is down
		next = _next(c, true)
	if next < 0:
		return {}
	var to := level.mid(next) - Vector2(p.x, p.z)
	return {"dir": to.normalized(), "next": next}


func _next(c: int, wet: bool) -> int:
	var best := steps[c]
	var next := -1
	for dz in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			var n: int = c + dx + dz * level.w
			if n < 0 or n >= steps.size() or steps[n] >= best or (_hurts(n) and not wet) or (level.tight[n] == 1 and n != _from):
				continue
			if dx == 0 or dz == 0:
				if not passes(c, n):
					continue
			elif level.tight[c + dx] + level.tight[c + dz * level.w] > 0:
				continue
			elif not (passes(c, c + dx) and passes(c, c + dz * level.w) and passes(c + dx, n) and passes(c + dz * level.w, n)):
				continue
			best = steps[n]
			next = n
	if _edge[c] == 1:
		for n: int in _over[c]:
			if steps[n] < best and (wet or not _hurts(n)) and (level.tight[n] == 0 or n == _from) and passes(c, n):
				best = steps[n]
				next = n
	return next


func steps_from(p: Vector3) -> int:
	var c := level.cell_at(p)
	return steps[c] if c >= 0 and not steps.is_empty() else FAR
