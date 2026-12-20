class_name Flow
extends RefCounted
## The way to the player from every cell of the level: how many steps it takes.

const FAR := 1 << 20
const STEP := 0.56

var level: Level
var steps := PackedInt32Array()
var _from := -1
var _age := 0.0


func _init(l: Level) -> void:
	level = l


## Worked out again when the player changes the cell, and now and then for doors and lifts.
func update(p: Vector3, dt: float) -> void:
	_age += dt
	var c := level.cell(p.x, p.z)
	if c < 0 or level.region[c] < 0 or (_age < 0.5 and (c == _from or _age < 0.12)):
		return
	_from = c
	_age = 0.0
	var wet := _hurts(c)  # the player stands in acid: then they follow there too
	steps.resize(level.w * level.h)
	steps.fill(FAR)
	steps[c] = 0
	_spread(PackedInt32Array([c]), wet)
	if not wet:  # whoever fell into the acid finds the way out
		var dry := PackedInt32Array()
		for a in steps.size():
			if steps[a] != FAR and level.region[a] >= 0:
				dry.append(a)
		_spread(dry, true)


func _spread(todo: PackedInt32Array, wet: bool) -> void:
	var i := 0
	while i < todo.size():
		var a := todo[i]
		i += 1
		for b: int in [a - 1, a + 1, a - level.w, a + level.w]:
			if b < 0 or b >= steps.size() or steps[b] != FAR or not passes(b, a) or (_hurts(b) and not wet):
				continue
			steps[b] = steps[a] + 1
			todo.append(b)


func _hurts(c: int) -> bool:
	return level.legend[level.kind[c]].has("hurt")


## Can one walk from cell a to its neighbour b?
func passes(a: int, b: int) -> bool:
	if level.region[a] < 0 or level.region[b] < 0 or level.floor_h[b] > level.floor_h[a] + STEP:
		return false
	for c: int in [a, b]:
		var m := level.regions[level.region[c]].mover
		if m and m.door and (m.key != "" or m.secret or m.trap != "") and m.pos < m.far - 0.5:
			return false  # only the player opens those
	return true


## Which way to go from `p`: {dir, next} or {} if there is no way.
func way(p: Vector3) -> Dictionary:
	var c := level.cell(p.x, p.z)
	if c < 0 or steps.is_empty() or steps[c] == FAR:
		return {}
	var best := steps[c]
	var next := -1
	var wet := _hurts(c) or _hurts(_from)
	for dz in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			var n: int = c + dx + dz * level.w
			if n < 0 or n >= steps.size() or steps[n] >= best or (_hurts(n) and not wet):
				continue
			if dx == 0 or dz == 0:
				if not passes(c, n):
					continue
			elif not (passes(c, c + dx) and passes(c, c + dz * level.w) and passes(c + dx, n) and passes(c + dz * level.w, n)):
				continue
			best = steps[n]
			next = n
	if next < 0:
		return {}
	var to := Vector2(next % level.w + 0.5 - p.x, next / level.w + 0.5 - p.z)
	return {"dir": to.normalized(), "next": next}


func steps_from(p: Vector3) -> int:
	var c := level.cell(p.x, p.z)
	return steps[c] if c >= 0 and not steps.is_empty() else FAR
