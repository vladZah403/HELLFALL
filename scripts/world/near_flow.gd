class_name NearFlow
extends Flow
## For monsters that cannot get to the player, who stands on a high place or behind a locked door: the way to
## where they are nearest. A cell counts twice its distance from the player, as the crow flies, and every step
## on the way there one more; everybody walks down this slope.

const PIT := 45.0  # so many steps one walks to stand a metre higher, instead of waiting in a pit below the player

var _at := Vector2.ZERO
var _high := 0.0  # the floor under the player
var _by_count: Array[Array] = []  # count -> the cells that may have it
var _pools := PackedInt32Array()  # the cells that hurt
var _row := 0
var _out := false  # the second part of the work
var _count := 0


func update(p: Vector3, dt: float) -> void:
	_age += dt
	if _new_from < 0:
		var c := level.cell_at(p)
		if c < 0 or level.region[c] < 0 or (not steps.is_empty() and _age < (0.4 if c != _from else 2.0)):
			return
		_age = 0.0
		_new_from = c
		_at = Vector2(p.x, p.z)
		_high = level.floor_h[c]
		_look_at_ways()
		if _pools.is_empty():
			for a in _wet.size():
				if _wet[a] == 1 and level.region[a] >= 0:
					_pools.append(a)
		_new.resize(level.region.size())
		_new.fill(FAR)
		_by_count = []
		_row = 0
		_out = false
		_count = 0
		_i = 0
	_work(1 << 30 if dt >= 1.0 else AT_ONCE)
	if dt >= 1.0 and _new_from >= 0:
		_work(1 << 30)


func _work(most: int) -> void:
	var w := level.w
	var rows := level.region.size() / w
	while _row < rows:
		if most <= 0:
			return
		for x in w:
			var c := _row * w + x
			if level.region[c] >= 0 and not _hurts(c) and level.tight[c] == 0:
				_put(c, int(2.0 * _at.distance_to(Vector2(x + 0.5, _row % level.h + 0.5))) + int(PIT * maxf(0.0, _high - level.floor_h[c] - 0.2)))
		_row += 1
		most -= w / 3
	while _count < _by_count.size():
		while _i < _by_count[_count].size():
			if most <= 0:
				return
			most -= 1
			var a: int = _by_count[_count][_i]
			_i += 1
			if _new[a] < _count or (_new[a] == _count and not _out):
				continue
			_new[a] = _count
			if level.tight[a] == 1:
				continue
			var ways := _ways[a]
			var bit := 1
			for b: int in [a - 1, a + 1, a - w, a + w]:
				if ways & (bit * 17) and _new[b] > _count + 1 and (_wet[b] == 1) == _out and (ways & bit or passes(b, a)):
					if _out:
						_new[b] = _count + 1
					_put(b, _count + 1)
				bit *= 2
			if _edge[a] == 1:
				for b: int in _over[a]:
					if _new[b] > _count + 1 and (_wet[b] == 1) == _out and passes(b, a):
						if _out:
							_new[b] = _count + 1
						_put(b, _count + 1)
		_count += 1
		_i = 0
	if not _out:  # who is in what hurts finds the way out of it: on from every shore
		_out = true
		_by_count = []
		_count = 0
		for a in _pools:
			for b: int in [a - 1, a + 1, a - w, a + w]:
				if _new[b] != FAR and _wet[b] == 0:
					_put(b, _new[b])
		return
	var old := steps
	steps = _new
	_new = old
	_from = _new_from
	_new_from = -1


func _put(c: int, count: int) -> void:
	while _by_count.size() <= count:
		_by_count.append([])
	_by_count[count].append(c)
