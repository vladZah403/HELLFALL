class_name Goals
extends RefCounted
## What the player is to do now, one thing after the other, and the current of the level: when this thing is taken it
## `fails`, until the generator `back` runs again; meanwhile `doors` of these colours stay shut. See data/goals.json.
## `alone`: [x, z, x, z], where the player hears it start without him.
## A goal is done with: `key` in hand, `pressed` lever or generator, `door` opened, `boss` dead, the player in `box`.
## Who does a later one first has done those before it too.

const FAILS := 0.9  # seconds the light takes to go, and to come back

static var _all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/goals.json"))

var list: Array = []
var no := 0
var out := false  # there is no current
var light := 1.0  # what is left of the lamps
var _b: Battle
var _power: Dictionary
var _found := {}  # goal -> its place
var _since := 99.0  # the current went or came back


func _init(battle: Battle, id: String) -> void:
	_b = battle
	var own: Dictionary = _all.get(id, {})
	list = own.get("goals", [])
	_power = own.get("power", {})


## What is to be done now, "" if nothing.
func now() -> String:
	return list[no]["say"] if no < list.size() else ""


func tick(dt: float) -> void:
	for i in range(list.size() - 1, no - 1, -1):
		if _done(list[i]):
			no = i + 1
			break
	_since += dt
	if _power.is_empty():
		return
	if out and _power.has("alone") and _inside(_power["alone"]):
		_b.level.press(_power["back"])
	var gone := _gone()
	if gone != out:
		out = gone
		_since = 0.0
		_b.sounds.play("mover_stop" if out else "mover_start", 2.0, 0.5)
		_b.shook.emit(0.3)
		_b.said.emit("ПИТАНИЕ ОТКЛЮЧЕНО" if out else str(_power.get("say", "ПИТАНИЕ ВОССТАНОВЛЕНО")), 3.0)
		_show()
	var left := 1.0 if _since < FAILS and fmod(_since * 9.0, 1.0) < absf(float(not out) - _since / FAILS) else 0.0
	light = left if _since < FAILS else float(not out)


## At a checkpoint: as it was then, before anything moves.
func take_up(n: int) -> void:
	no = n
	if not _power.is_empty() and _gone():
		out = true
		light = 0.0
		_show()


func _gone() -> bool:
	return (_has(_power["fails"]) or _power["fails"] in _b.level.pressed) and not _power["back"] in _b.level.pressed


func _show() -> void:
	for c in _b.canisters:
		if c is Thing and (c as Thing).inside == _power["back"]:
			c.show_frame(1 if out else 0)


## This door has no current.
func shut(key: String) -> bool:
	return out and key in _power["doors"]


## The generator that stands still.
func waits(t: Thing) -> bool:
	return out and t.inside == _power["back"]


func _has(what: String) -> bool:
	return what.trim_prefix("key_") in _b.arsenal.keys


func _done(one: Dictionary) -> bool:
	if one.has("key"):
		return one["key"] in _b.arsenal.keys
	if one.has("pressed"):
		return one["pressed"] in _b.level.pressed
	if one.has("door"):
		return _b.level.movers.any(func(m: Level.Mover) -> bool: return m.key == one["door"] and m.state != Level.Mover.REST)
	if one.has("boss"):
		return _b.boss != null and not _b.boss.alive()
	if one.has("box"):
		return _inside(one["box"])
	return false


func _inside(box: Array) -> bool:
	var p := _b.player.pos
	return p.x > box[0] and p.z > box[1] and p.x < box[2] and p.z < box[3]


## Where that is on the map, or INF.
func place() -> Vector2:
	if no >= list.size():
		return Vector2.INF
	var one: Dictionary = list[no]
	if one.has("at"):
		return Vector2(one["at"][0], one["at"][1])
	if one.has("key"):
		for i in _b.pickups:
			if i.id in ["key_" + str(one["key"]), one["key"]]:
				return Vector2(i.position.x, i.position.z)
	if one.has("boss") and _b.boss:
		return Vector2(_b.boss.position.x, _b.boss.position.z)
	if _found.has(no):  # doors and the way out stay where they are
		return _found[no]
	for r in _b.level.regions:
		if (one.has("exit") and _b.level.legend[r.kind].has("exit")) or (one.has("door") and r.mover and r.mover.key == one["door"]):
			var sum := Vector2.ZERO
			for c in r.cells:
				sum += Vector2(c % _b.level.w + 0.5, _b.level.row(c) + 0.5)
			_found[no] = sum / r.cells.size()
			return _found[no]
	return Vector2.INF
