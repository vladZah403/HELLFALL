class_name Player
extends RefCounted
## The player's body and eyes. Fast, jumps, steps up stairs by itself.

signal hurt(amount: int, from: Vector3)
signal landed(speed: float)
signal stepped
signal thrown
signal jumped
signal dashed

const RADIUS := 0.35
const TALL := 1.7
const EYE := 1.48
const STEP := 0.56  # the highest step taken without a lift
const SPEED := 6.3
const LEAP := 7.6  # in a jump, so that it carries as far as the levels are built for
const SLOW := 3.4
const GRAVITY := 22.0
const JUMP := 5.9  # metres a second upwards: 0.79 m high
const EARLY := 0.12  # seconds a jump is remembered before the floor is reached
const LATE := 0.09  # and is still allowed after an edge
const DASH := 21.0  # metres a second of a dash
const DASHES := 0.17  # and how long it takes
const AGAIN := 0.9  # seconds until the next
const LOOK := 1.25  # how far up or down the mouse can look

var level: Level
var pos := Vector3.ZERO
var angle := 0.0  # 0 looks along +x, grows clockwise seen from above
var pitch := 0.0  # up is more; only the mouse moves it
var vel := Vector2.ZERO
var fall := 0.0
var on_floor := true
var hp := 100.0
var armor := 0.0
var alive := true
var toughness := 1.0  # times every blow
var powers := {}  # "rage", "shield", "double" -> seconds left
var cyrite := Cyrite.new()  # how much of the gas is in him
var immortal := false  # of the test panel, see Tester
var guarded := false  # while the cutter works most of a blow goes past

var recoil := 0.0  # the view jumps up after a shot
var lean := 0.0  # and tilts when stepping sideways

var _lag := 0.0  # the eyes follow a step smoothly
var _dip := 0.0  # the knees bend after a fall
var _bob := 0.0
var _stride := 0.0
var _burn := 0.0
var _wants := 0.0  # to jump, for so long
var _off := 0.0  # seconds since the floor was left
var _leapt := false  # in the air by a jump of his own
var _dash := Vector2.ZERO
var _dash_for := 0.0
var _rested := 0.0  # until it can dash again


func spawn(l: Level) -> void:
	level = l
	pos = l.start
	angle = l.start_angle
	pitch = 0.0
	vel = Vector2.ZERO
	fall = 0.0
	hp = 100.0
	armor = 0.0
	alive = true
	_lag = 0.0
	_dip = 0.0
	_wants = 0.0
	_dash_for = 0.0
	_rested = 0.0
	powers.clear()
	on_floor = true
	_leapt = false


func jump() -> void:
	_wants = EARLY


func has_power(id: String) -> bool:
	return float(powers.get(id, 0.0)) > 0.0


## Aside, ahead or back, as the keys are held; ahead if none is.
func dash(go: Vector2) -> void:
	if not alive or _rested > 0.0:
		return
	var f := forward()
	_dash = (f * go.y + Vector2(-f.y, f.x) * go.x).normalized() if go.length() > 0.1 else f
	_dash_for = DASHES
	_rested = AGAIN
	dashed.emit()


func dashing() -> bool:
	return _dash_for > 0.0


func forward() -> Vector2:
	return Vector2(cos(angle), sin(angle))


## Where the eyes look: -z is straight ahead, as for the camera.
func view() -> Basis:
	return Basis.from_euler(Vector3(pitch, -angle - PI / 2, 0))


## `go`: x to the right, y ahead, length up to 1.
func tick(dt: float, go: Vector2, slow: bool, solids: Array) -> void:
	if not alive:
		go = Vector2.ZERO
	var f := forward()
	var wish := (f * go.y + Vector2(-f.y, f.x) * go.x).limit_length(1.0) * (SLOW if slow else LEAP if _leapt else SPEED) * (1.2 if has_power("rage") else 1.0) * cyrite.times("speed")
	if on_floor and _in_liquid():  # it holds fast: nobody strolls through
		wish *= float(level.def_at(pos).get("slows", 1.0))
	var grip := 11.0 if on_floor else 2.5
	vel = vel.lerp(wish, 1.0 - exp(-grip * dt))
	for id: String in powers:
		powers[id] = maxf(0.0, float(powers[id]) - dt)
	_rested -= dt
	if _dash_for > 0.0:
		_dash_for -= dt
		vel = _dash * DASH if _dash_for > 0.0 else _dash * SPEED
	var was := pos
	pos = level.slide(pos, vel * dt, RADIUS, TALL, STEP if on_floor else 0.1)
	if on_floor:
		pos = level.behind_rails(was, pos)
	for s: Array in solids:  # [position, radius, height] of things that stand in the way
		var at: Vector3 = s[0]
		var d := Vector2(pos.x - at.x, pos.z - at.z)
		var gap: float = d.length() - RADIUS - float(s[1])
		if gap < 0.0 and d.length() > 0.001 and pos.y < at.y + float(s[2]) and pos.y + TALL > at.y:
			pos = level.slide(pos, -d.normalized() * gap, RADIUS, TALL, STEP)
	var real := Vector2(pos.x - was.x, pos.z - was.z) / maxf(dt, 0.0001)
	if real.length() < vel.length():
		vel = real  # a wall took the rest
	recoil *= exp(-13.0 * dt)
	lean = lerpf(lean, go.x * 0.022, 1.0 - exp(-8.0 * dt))
	_leap(dt)
	_thrown()
	_gravity(dt)
	_leapt = _leapt and not on_floor
	_walk(dt, real.length())
	_floor_hurts(dt)


func jolt(power: float) -> void:
	recoil = minf(recoil + power, 0.09)


func _leap(dt: float) -> void:
	_off = 0.0 if on_floor else _off + dt
	_wants -= dt
	if _wants <= 0.0 or _off > LATE or fall < 0.0 or not alive:
		return
	_wants = 0.0
	on_floor = false
	fall = -JUMP
	_leapt = true
	if vel.length() <= SPEED * 1.2 + 0.1:  # not out of a dash
		vel *= LEAP / SPEED
	jumped.emit()


## A plate in the floor throws whoever steps on it.
func _thrown() -> void:
	var power: float = level.def_at(pos).get("throw", 0.0)
	if power > 0.0 and on_floor and alive and pos.y < level.floor_h[level.cell_at(pos)] + 0.05:
		on_floor = false
		_off = LATE + 1.0
		fall = -power
		thrown.emit()


func _gravity(dt: float) -> void:
	var g := level.ground(pos, RADIUS, TALL, STEP if on_floor else 0.12)
	if on_floor and pos.y - g <= STEP + 0.001:
		_lag += pos.y - g
		_lag = clampf(_lag, -STEP * 1.5, STEP * 1.5)
		pos.y = g
		fall = 0.0
		return
	on_floor = false
	fall += GRAVITY * dt
	pos.y -= fall * dt
	if fall < 0.0:  # upwards, until the head meets the ceiling
		var top := level.roof(pos, RADIUS) - TALL
		if pos.y > top:
			pos.y = maxf(top, g)
			fall = 0.0
		return
	if pos.y <= g:
		pos.y = g
		on_floor = true
		if fall > 4.0:
			_dip = minf(fall * 0.045, 0.55)
			landed.emit(fall)
		fall = 0.0


func _walk(dt: float, speed: float) -> void:
	_lag = lerpf(_lag, 0.0, 1.0 - exp(-13.0 * dt))
	_dip = lerpf(_dip, 0.0, 1.0 - exp(-8.0 * dt))
	var pace := clampf(speed / SPEED, 0.0, 1.0) if on_floor else 0.0
	_bob = lerpf(_bob, pace, 1.0 - exp(-9.0 * dt))
	var was := _stride
	_stride += speed * dt * 1.35
	if on_floor and speed > 2.0 and floori(_stride / PI) != floori(was / PI):
		stepped.emit()


## With the feet down in what is on the floor here, not over it.
func _in_liquid() -> bool:
	var c := level.cell_at(pos)
	return c >= 0 and level.region[c] >= 0 and pos.y <= (level.pools[level.rim[c]].floor_h if level.pool_at(pos.x, pos.z, pos.y) else level.floor_h[c]) + 0.05


func _floor_hurts(dt: float) -> void:
	var rate: float = level.def_at(pos).get("hurt", 0.0)
	if level.broken_ice(pos):
		rate = level.def_at(pos).get("cold", 0.0)
	if rate <= 0.0 or not alive or not _in_liquid():
		_burn = 0.3  # the first bite comes soon
		return
	_burn -= dt
	if _burn <= 0.0:
		_burn = 0.5
		damage(rate * 0.5)


## `from`: where the blow came from, if it came from somewhere.
func damage(amount: float, from := Vector3.INF) -> void:
	if not alive or immortal or has_power("shield") or dashing():
		return
	amount *= toughness * (0.35 if guarded else 1.0)
	var kept := minf(armor, amount * 0.4)
	armor -= kept
	hp = maxf(0.0, hp - (amount - kept))
	alive = hp > 0.0
	hurt.emit(int(amount), from)


func eye() -> Vector3:
	var up := EYE - _dip + _lag + sin(_stride * 2.0) * 0.035 * _bob
	var c := level.cell_at(pos)
	var top := level.ceil_h[c] - 0.12 if c >= 0 and level.region[c] >= 0 else INF
	return Vector3(pos.x, minf(pos.y + up, maxf(top, pos.y + 0.4)), pos.z)


## How the weapon swings in the hand, in pixels of its picture.
func sway() -> Vector2:
	return Vector2(sin(_stride) * 7.0, absf(cos(_stride)) * 5.0) * _bob + Vector2(0, _dip * 40.0)
