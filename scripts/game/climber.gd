class_name Climber
extends Enemy
## The spider. After the player it runs up the nearest wall, goes on under the ceiling with its head down and drops on him.
## Who hits it up there brings it down, and it lies on its back for a moment. Not under a slab of the upper storey and not
## under the open sky.

enum { FLOOR, WALL, ROOF, DROP }

const FROM := 4.0  # it begins no nearer to the player, in metres
const TO := 15.0  # and no farther
const SEEKS := 4.5  # so far away may the wall be
const LOW := 2.4  # ceilings it uses
const HIGH := 9.0
const UP := 4.2  # metres a second on the wall
const OVER := 1.5  # so near over him it lets go
const HISSES := 0.3  # seconds before that, to be heard
const TIRED := [4.0, 8.0]  # seconds until it climbs again
const LIES := 0.9  # seconds on its back

var _on := FLOOR
var _wall := Vector2.ZERO  # from it into the room
var _seek := Vector2.ZERO
var _roof := 0.0
var _tired := randf_range(0.3, 3.0)
var _tries := 0.0  # seconds it has been at it
var _still := 0.0  # seconds without getting on
var _hiss := -1.0
var _shot_down := false
var _turned := Quaternion.IDENTITY
var _shown := 0.0
var _off := false  # its body is not as on the floor


func lurk(how: String) -> Enemy:
	if how == "c":
		if _fits(position.x, position.z, true):
			lurks = how
			_on = ROOF
			position.y = _roof - height
			_turned = _pose().get_rotation_quaternion()
			return self
		how = "d"
	return super(how)


func climbing() -> bool:
	return _on == WALL or _on == ROOF


func _way_up() -> bool:
	return _on == FLOOR and super()


func _run_out(dt: float) -> void:
	if _on == FLOOR:
		super(dt)
	else:
		_vel = Vector2.ZERO


func tick(dt: float) -> void:
	_tired -= dt
	if climbing() and (not alive() or held or burning > 0.0 or dazed > 0.0):
		_let_go()
	super(dt)


func hit(damage: float, delay := 0.0) -> void:
	var up := climbing()
	if up:
		lurks = ""
	super(damage, delay)
	if up:
		_let_go()
		_shot_down = alive()


func _walk_to(to: Vector2, far: float, dt: float) -> void:
	match _on:
		WALL:
			_go_up(to, dt)
		ROOF:
			_go_over(to, far, dt)
		DROP:
			pass
		_:
			if _seek != Vector2.ZERO:
				_go_to_wall(dt)
			elif _tired <= 0.0 and not foe and far > FROM and far < TO and _sees():
				_tired = 0.8  # until it looks again
				_find_wall(to / far)
			if _seek == Vector2.ZERO and _on == FLOOR:
				super(to, far, dt)


## A cell it can hang in: open, no slab over it, nothing that moves; `first`: its ceiling is the one from now on.
func _fits(x: float, z: float, first := false) -> bool:
	var l := _battle.level
	var c := l.cell(x, z)
	if c < 0:
		return false
	if l.deck > 0 and l.region[c + l.deck] >= 0:
		if position.y < l.floor_h[c + l.deck] - 0.5:
			return false
		c += l.deck
	if l.region[c] < 0 or l.regions[l.region[c]].mover or l.sky_over(c):
		return false
	if first:
		_roof = l.ceil_h[c]
		return _roof - l.floor_h[c] > LOW and _roof - l.floor_h[c] < HIGH
	return absf(l.ceil_h[c] - _roof) < 0.05


func _room(x: float, z: float) -> bool:
	var r := radius * 0.9
	return _fits(x - r, z - r) and _fits(x + r, z - r) and _fits(x - r, z + r) and _fits(x + r, z + r)


func _solid(x: float, z: float) -> bool:
	var l := _battle.level
	var c := l.cell(x, z)
	return c >= 0 and l.region[c] < 0 and (l.deck == 0 or l.region[c + l.deck] < 0)


func _find_wall(ahead: Vector2) -> void:
	if not _fits(position.x, position.z, true):
		return
	var best := SEEKS
	for d: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
		if d.dot(ahead) < -0.4:
			continue
		var gone := 0.4
		while gone < best and _fits(position.x + d.x * gone, position.z + d.y * gone):
			gone += 0.3
		if gone < best and _solid(position.x + d.x * gone, position.z + d.y * gone):
			best = gone
			_seek = d
	_tries = 0.0


func _go_to_wall(dt: float) -> void:
	_tries += dt
	if _tries > 1.6:  # something is in the way
		_seek = Vector2.ZERO
		_tired = randf_range(TIRED[0], TIRED[1])
		return
	var by := radius + 0.12
	if _solid(position.x + _seek.x * by, position.z + _seek.y * by) and _fits(position.x, position.z, true):
		_on = WALL
		_wall = -_seek
		_seek = Vector2.ZERO
		_tries = 0.0
		return
	_go(_seek, speed, dt, false)


func _go_up(to: Vector2, dt: float) -> void:
	_tries += dt
	var by := Vector2(-_wall.y, _wall.x)
	by *= signf(by.dot(to))
	var x := position.x + by.x * speed * 0.5 * dt
	var z := position.z + by.y * speed * 0.5 * dt
	var back := radius + 0.15
	if _fits(x + by.x * radius, z + by.y * radius) and _solid(x - _wall.x * back, z - _wall.y * back):  # along the wall, too
		position.x = x
		position.z = z
	position.y = minf(position.y + UP * dt, _roof - height)
	_crawled(UP * dt)
	if position.y >= _roof - height - 0.01:
		_on = ROOF
		_still = 0.0
	elif _tries > 4.0:
		_let_go()


func _go_over(to: Vector2, far: float, dt: float) -> void:
	if _hiss >= 0.0:
		_hiss -= dt
		if _hiss < 0.0:
			_let_go()
			_push = to.limit_length(1.0) * 4.0
			_rest = 0.35
		return
	if far < OVER:
		_hiss = HISSES
		_battle.voice(self, "wake")
		return
	var dir := to / maxf(far, 0.01)
	var gone := 0.0
	for way: Vector2 in [dir, Vector2(dir.x, 0), Vector2(0, dir.y)]:
		var by := way * speed * dt
		if by.length() > 0.2 * speed * dt and _room(position.x + by.x, position.z + by.y):
			position.x += by.x
			position.z += by.y
			gone = by.length()
			break
	_face(dir.angle(), dt)
	_crawled(gone)
	_still = 0.0 if gone > 0.0 else _still + dt
	if _still > 0.25:  # another ceiling, a beam, a wall: on along the floor
		_let_go()


func _crawled(gone: float) -> void:
	if gone > 0.0:
		_stood = 0.0
	_walk += gone * _pace


func _let_go() -> void:
	if not climbing():
		return
	_on = DROP
	_hiss = -1.0
	_fall = 0.0
	_seek = Vector2.ZERO
	_tired = randf_range(TIRED[0], TIRED[1])


func _rest_on_floor(dt: float) -> void:
	if climbing() and alive():
		_fall = 0.0
		return
	super(dt)
	if _on == DROP and _fall == 0.0:
		_on = FLOOR
		if _shot_down and alive():
			dazed = maxf(dazed, LIES)
		_shot_down = false


## How its body is turned: its back away from what it holds on to.
func _pose() -> Basis:
	var ahead := Vector3(cos(angle), 0, sin(angle))
	var back := Vector3.UP
	if _on == WALL:
		back = Vector3(_wall.x, 0, _wall.y)
		ahead = Vector3.UP
	elif _on == ROOF or (_on == DROP and _shot_down):
		back = Vector3.DOWN
	return Basis(back.cross(ahead), back, ahead)


func _move_body() -> void:
	super()
	var dt := clampf(_age - _shown, 0.0, 0.1)
	_shown = _age
	var lies := _shot_down or (dazed > 0.0 and _off)
	if _on == FLOOR and not _off:
		return
	var aim := _pose().get_rotation_quaternion()
	var flat := Vector3(0, beast._low, 0)
	var rest := flat
	if _on == WALL:
		rest = Vector3(-_wall.x, 0, -_wall.y) * radius + Vector3(0, height * 0.5, 0)
	elif _on == ROOF:
		rest = Vector3(0, height, 0)
	elif lies and alive():  # on its back, with its legs in the air
		aim = Basis(Vector3(-sin(angle), 0, cos(angle)), PI).get_rotation_quaternion() * Basis(Vector3.UP, PI / 2.0 - angle).get_rotation_quaternion()
		rest = Vector3(0, height * 0.8, 0)
	_off = true
	var k := 1.0 - exp(-14.0 * dt)
	_turned = _turned.slerp(aim, k).normalized()
	beast.basis = Basis(_turned)
	beast.position = beast.position.lerp(rest, k)
	if _on == FLOOR and not lies and _turned.angle_to(aim) < 0.08:
		_off = false
		beast.position = flat
		beast.rotation = Vector3(0, PI / 2.0 - _yaw, 0)
