class_name NearFlow
extends Flow
## For monsters that cannot get to the player, who stands on a high place or behind a locked door: the way to
## where they are nearest. A cell counts twice its distance from the player, as the crow flies, and every step
## on the way there one more; everybody walks down this slope.

var _at := Vector2.ZERO
var _by_count: Array[Array] = []  # count -> the cells that may have it
var _row := 0
var _count := 0


func update(p: Vector3, dt: float) -> void:
	_age += dt
	if _new_from < 0:
		var c := level.cell(p.x, p.z)
		if c < 0 or level.region[c] < 0 or (not steps.is_empty() and _age < (0.4 if c != _from else 2.0)):
			return
		_age = 0.0
		_new_from = c
		_at = Vector2(p.x, p.z)
		_new.resize(level.w * level.h)
		_new.fill(FAR)
		_by_count = []
		_row = 0
		_count = 0
		_i = 0
	_work(1 << 30 if dt >= 1.0 else AT_ONCE)


func _work(most: int) -> void:
	var w := level.w
	while _row < level.h:
		if most <= 0:
			return
		for x in w:
			var c := _row * w + x
			if level.region[c] >= 0 and not _hurts(c):
				_put(c, int(2.0 * _at.distance_to(Vector2(x + 0.5, _row + 0.5))))
		_row += 1
		most -= w / 3
	while _count < _by_count.size():
		while _i < _by_count[_count].size():
			if most <= 0:
				return
			most -= 1
			var a: int = _by_count[_count][_i]
			_i += 1
			if _new[a] <= _count:
				continue
			_new[a] = _count
			for b: int in [a - 1, a + 1, a - w, a + w]:
				if b >= 0 and b < _new.size() and _new[b] > _count + 1 and level.region[b] >= 0 and not _hurts(b) and passes(b, a):
					_put(b, _count + 1)
		_count += 1
		_i = 0
	var old := steps
	steps = _new
	_new = old
	_from = _new_from
	_new_from = -1


func _put(c: int, count: int) -> void:
	while _by_count.size() <= count:
		_by_count.append([])
	_by_count[count].append(c)
