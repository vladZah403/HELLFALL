class_name Blinds
extends RefCounted
## What the walls hide need not be drawn: a plain copy of them for the engine, a little inside the stone, so that nothing
## that stands before a wall is ever taken for hidden. Doors and lifts are left out: they move.

const INTO := 0.25  # metres into the wall

var _points := PackedVector3Array()
var _order := PackedInt32Array()


static func of(level: Level) -> OccluderInstance3D:
	var b := Blinds.new()
	for c in level.region.size():
		if level.region[c] < 0 or level.regions[level.region[c]].mover:
			continue
		for d: Vector2i in LevelView.WALL_DIRS:
			b._wall(level, c, d)
		if level.deck > 0 and c < level.deck:
			b._slab(level, c)
	var shape := ArrayOccluder3D.new()
	shape.set_arrays(b._points, b._order)
	var node := OccluderInstance3D.new()
	node.occluder = shape
	return node


## The wall on this side of the cell; the first cell of a straight piece draws all of it.
func _wall(level: Level, c: int, d: Vector2i) -> void:
	if not _stone(level, c, d):
		return
	var along := Vector2i(absi(d.y), absi(d.x))
	var step := along.x + along.y * level.w
	if _goes_on(level, c, c - step, d):
		return
	var n := 1
	while _goes_on(level, c, c + step * n, d):
		n += 1
	var mid := Vector2(c % level.w + 0.5, level.row(c) + 0.5) + Vector2(d) * (0.5 + INTO)
	var a := mid - Vector2(along) * 0.5
	var z := a + Vector2(along) * n
	_quad(Vector3(a.x, level.floor_h[c], a.y), Vector3(z.x, level.floor_h[c], z.y), Vector3(z.x, level.ceil_h[c], z.y), Vector3(a.x, level.ceil_h[c], a.y))


func _goes_on(level: Level, c: int, n: int, d: Vector2i) -> bool:
	if n < 0 or n >= level.region.size() or level.region[n] < 0 or level.regions[level.region[n]].mover or (level.deck > 0 and (n < level.deck) != (c < level.deck)):
		return false
	if absi(n - c) < level.w and level.row(n) != level.row(c):
		return false
	return level.floor_h[n] == level.floor_h[c] and level.ceil_h[n] == level.ceil_h[c] and _stone(level, n, d)


## Solid from the bottom to the top there, on both storeys?
func _stone(level: Level, c: int, d: Vector2i) -> bool:
	var x := c % level.w + d.x
	var z := level.row(c) + d.y
	if x < 0 or z < 0 or x >= level.w or z >= level.h:
		return false
	var n := z * level.w + x
	return level.region[n] < 0 and level.cut[n] < 0 and level.cut[c] < 0 and (level.deck == 0 or level.region[n + level.deck] < 0)


## Between two storeys; one sees through a grating.
func _slab(level: Level, c: int) -> void:
	if not _thick(level, c) or (c % level.w > 0 and _thick(level, c - 1) and _height(level, c - 1) == _height(level, c)):
		return
	var n := 1
	while c % level.w + n < level.w and _thick(level, c + n) and _height(level, c + n) == _height(level, c):
		n += 1
	var x := float(c % level.w)
	var z := float(level.row(c))
	var y := _height(level, c)
	_quad(Vector3(x, y, z), Vector3(x + n, y, z), Vector3(x + n, y, z + 1.0), Vector3(x, y, z + 1.0))


func _thick(level: Level, c: int) -> bool:
	var over := c + level.deck
	return level.region[c] >= 0 and level.region[over] >= 0 and not level.regions[level.region[over]].mover and not level.regions[level.region[c]].mover \
			and not "grate" in str(level.legend[level.kind[over]].get("floor_tex", ""))


func _height(level: Level, c: int) -> float:
	return (level.ceil_h[c] + level.floor_h[c + level.deck]) / 2.0


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	var i := _points.size()
	_points.append_array([a, b, c, d])
	_order.append_array([i, i + 1, i + 2, i, i + 2, i + 3])
