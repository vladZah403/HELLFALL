class_name Ambushes
extends RefCounted
## What waits for the player on his way: he comes into a `box`, the light goes out for `dark` seconds and `foes` come in at `near`,
## behind his back. `after`: only when this thing has been taken. Once in each level, see data/ambushes.json.

const DIM := 0.1  # what is left of the lamps
const FAILS := 0.7  # seconds the light takes to go, and to come back
const APART := 0.55  # between two that come in
const HARDER := [-1, 0, 1]  # how many more or fewer come, for each skill

static var _all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/ambushes.json"))

var list: Array
var done: Array = []  # their numbers
var _b: Battle
var _queue: Array = []  # [who, where he comes in]
var _next := 0.0
var dim := 1.0  # what is left of the lamps
var gloom := 1.0  # and what the bishop leaves of them
var _dark := -1.0  # seconds since the light went
var _long := 0.0


func _init(battle: Battle, id: String) -> void:
	_b = battle
	list = _all.get(id, [])


func tick(dt: float) -> void:
	if _dark >= 0.0:
		_dark += dt
		dim = _shine()
		if _dark > _long + FAILS * 2.0:
			_dark = -1.0
			dim = 1.0
	_b.view.lamps.dark = minf(minf(dim, gloom), _b.goals.light)
	_b.view.lamps.night = move_toward(_b.view.lamps.night, float(_b.goals.out), dt * 2.0)
	if not _queue.is_empty():
		_next -= dt
		if _next <= 0.0:
			_next = APART
			_let_in(_queue.pop_front())
	if not _b.player.alive:
		return
	for i in list.size():
		if not i in done and _meets(list[i]):
			_spring(i)


func _meets(a: Dictionary) -> bool:
	var box: Array = a["box"]
	var p := _b.player.pos
	if p.x < box[0] or p.x > box[2] or p.z < box[1] or p.z > box[3]:
		return false
	return not a.has("after") or not _b.pickups.any(func(i: Pickup) -> bool: return i.id == a["after"])


func _spring(i: int) -> void:
	done.append(i)
	var a: Dictionary = list[i]
	_b.said.emit(a["say"], 2.6)
	_b.sounds.play("alarm")
	_b.shook.emit(0.3)
	if a.has("dark"):
		_dark = 0.0
		_long = float(a["dark"])
	var foes: Array = a["foes"].duplicate()
	var more: int = HARDER[_b.skill]
	if more < 0 and foes.size() > 1:
		foes.pop_back()
	elif more > 0:
		foes.append("crawler")
	for id: String in foes:
		_queue.append([id, a["near"]])
	_next = 0.9


func _let_in(one: Array) -> void:
	var c := _b.level.cell(one[1][0], one[1][1])
	var at := _b.free_spot(Vector3(one[1][0], _b.level.floor_h[c], one[1][1]), 0.2, 4.0)
	if not at.is_finite():
		return
	var to := _b.player.pos - at
	var e := _b.add_enemy(one[0], at, rad_to_deg(Vector2(to.x, to.z).angle()))
	e.wake()
	_b.risen_from(at)


## How much of the light is left: it fails with a flicker, and comes back so.
func _shine() -> float:
	var edge := minf(_dark, _long + FAILS * 2.0 - _dark)
	if edge < FAILS:
		return 1.0 if fmod(edge * 9.0, 1.0) < 1.0 - edge / FAILS else DIM
	return DIM if fmod(_dark, 2.7) > 0.09 else 0.6
