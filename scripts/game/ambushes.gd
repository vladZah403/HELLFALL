class_name Ambushes
extends RefCounted
## What waits for the player on his way: he comes into a `box`, the light goes out for `dark` seconds and `foes` come in at `near`,
## behind his back. `after`: only when this thing has been taken. Once in each level, see data/ambushes.json.
## And the single ones that lurk in the rooms (the last letter of an enemy in a level): one after the other, never while the
## dispatcher speaks.

const DIM := 0.1  # what is left of the lamps
const FAILS := 0.7  # seconds the light takes to go, and to come back
const APART := 0.55  # between two that come in
const HARDER := [-1, 0, 1]  # how many more or fewer come, for each skill

const HATCH := 1.1  # metres
const WARNS := 0.5  # seconds the hatch rattles before it falls
const REACH := {"v": [2.0, 9.0], "r": [0.0, 5.5], "d": [0.0, 13.0], "c": [0.0, 8.0]}  # so near must the player be, in metres
const STEPS := 18  # that far one runs to him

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
var _lurking: Array = []
var _lids := {}  # enemy -> the hatch over it
var _coming: Enemy = null
var _warns := 0.0
var _pause := 0.0


func _init(battle: Battle, id: String) -> void:
	_b = battle
	list = _all.get(id, [])


func hide(e: Enemy, how: String) -> void:
	e.lurk(how)
	_lurking.append(e)
	if how != "v":
		return
	var c := _b.level.cell_at(e.position)
	var lid := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(HATCH, 0.07, HATCH)
	lid.mesh = box
	var look := StandardMaterial3D.new()
	look.albedo_texture = preload("res://assets/textures/floor_grate.png")
	look.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	look.uv1_scale = Vector3(1.5, 1.0, 1.0)
	lid.material_override = look
	e.add_sibling(lid)
	lid.position = Vector3(e.position.x, _b.level.ceil_h[c] - 0.03, e.position.z)
	_lids[e] = lid


## Somebody is about to come out: the dispatcher waits.
func busy() -> bool:
	return _coming != null or not _queue.is_empty()


func _lurk(dt: float) -> void:
	_pause -= dt
	if _coming:
		_warns -= dt
		if _warns <= 0.0:
			_come_out(_coming)
			_coming = null
			_pause = randf_range(0.5, 1.3)
		return
	if _pause > 0.0 or _b.talking or not _b.player.alive:
		return
	_pause = 0.1
	_lurking = _lurking.filter(func(e: Enemy) -> bool: return e.lurks != "")
	for e: Enemy in _lurking:
		if _near(e):
			_coming = e
			_warns = WARNS if e.lurks == "v" else 0.0
			if e.lurks == "v":
				_b.noise("clang", _lids[e].position, 0.8, 0.8)
				_b.litter.burst([Litter.SCRAP], 5, _lids[e].position - Vector3(0, 0.1, 0), 0.8, 0.5)
			return


func _near(e: Enemy) -> bool:
	var d := _b.far(e.position)
	var reach: Array = REACH[e.lurks]
	if d < reach[0] or d > reach[1] or absf(e.position.y - _b.player.pos.y) > (9.0 if e.lurks == "c" else 2.5):
		return false
	if e.lurks == "d":  # out of the next room, not across the level
		var steps := e.paths().steps_from(e.position)
		return steps >= 0 and steps < STEPS
	return _b.level.sees(_b.player.eye(), e.position + Vector3(0, 0.6, 0))


func _come_out(e: Enemy) -> void:
	if e.lurks == "v":
		var lid: MeshInstance3D = _lids[e]
		var at := lid.position
		(lid.material_override as StandardMaterial3D).albedo_color = Color(0.0, 0.0, 0.0)  # a black hole is left
		(lid.material_override as StandardMaterial3D).albedo_texture = null
		_lids.erase(e)
		_b.litter.burst([Litter.SCRAP], 12, at - Vector3(0, 0.2, 0), 2.4, 1.4)
		_b.noise("slam", at, 0.7, 1.2)
		e.come(at.y - e.height - 0.1)
	else:
		e.come(0.0)


func tick(dt: float) -> void:
	_lurk(dt)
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
	if _b.talking:
		return
	for i in list.size():
		if not i in done and _meets(list[i]):
			_spring(i)


func _meets(a: Dictionary) -> bool:
	var box: Array = a["box"]
	var p := _b.player.pos
	if p.x < box[0] or p.x > box[2] or p.z < box[1] or p.z > box[3]:
		return false
	if a.has("pressed") and not a["pressed"] in _b.level.pressed:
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
