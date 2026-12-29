class_name Finale
extends Wound
## The end of the game, with his own eyes, as Vlad told it: the last of them has fallen, the corporal goes down on his knees, his hands on the
## ground turn blue and cyrite breaks out of them. The Dispatcher comes, speaks to him, and takes the heart that never was his.
## Nothing the player presses does anything; only who holds the key of `use` for a second goes on to the names.
## What the hands do is a film (tools/scenes/end.py), all else happens where the last one fell.

const KNEELS := 0.7
const DOWN := 2.2  # his hands are on the ground
const EYE := 0.57  # metres above it, as the film was painted
const TILT := -59.0
const COMES := 8.4
const FARS := [12.5, 11.0, 9.0, 6.4]  # metres from which he comes, as far as there is even ground
const NEAR := 1.15
const LEAVES := 0.8  # metres a second
const HAILS := COMES + 0.8  # he speaks while he comes, and is there when he asks
const SILENCE := 3.0
const EYES := 0.6  # metres: his face is so much higher than that of one who kneels
const HOLD := 1.0
const TOPPLES := 2.1  # seconds, from the first swaying until he lies
const SETS_OFF := 0.6  # the other: until he is at his pace
const STOPS := 0.8

var veins := 0.0
var beat := 0.0
var skips := 0.0  # how long the key is held, 0..1
var he: Dispatcher
var _says := {}  # line -> when
var _far: float = FARS[-1]
var _pace := 1.0  # metres a second, so slow that he is there when he has said it
var _looks: float  # the corporal looks up at him
var _there: float  # he stands before him
var _still: float  # he has asked, nobody answers
var _second: float  # what he says after that
var _reach: float
var _strike: float
var _falls_at: float
var _lies: float  # all that is after the fall is counted from here
var _soft := {}  # what follows its aim like a thing with weight: name -> [where, how fast]
var _end: float
var _at := Vector3.ZERO  # where he kneels
var _yaw := 0.0
var _start := Vector3.ZERO
var _turn0 := 0.0
var _tilt0 := 0.0
var _jumps := false  # the place is another one: it goes there in the dark
var _own: Film
var _pulse := 0.4
var _since := 9.0  # the last beat
var _slow := 1.0
var _steps := 0


static func long_of(id: String) -> float:
	return float(Voices.all["lines"][id]["long"])


static func close(b: Battle) -> Finale:
	var f := Finale.new()
	f._b = b
	f._p = b.player
	f._start = b.player.pos
	f._turn0 = b.player.angle
	f._tilt0 = b.player.pitch
	f._own = Film.of("res://assets/scenes/end.bin")
	f._says["di_end_0"] = HAILS
	f._says["di_end_1"] = HAILS + long_of("di_end_0") + 0.6
	f._looks = f._says["di_end_1"] - 2.6
	f._there = f._says["di_end_1"] + long_of("di_end_1") + 0.2
	f._says["di_end_2"] = f._there + 0.3
	f._still = f._says["di_end_2"] + long_of("di_end_2")
	f._second = f._still + SILENCE
	f._says["di_end_3"] = f._second
	f._reach = f._second + long_of("di_end_3") + 0.4
	f._strike = f._reach + 0.75
	f._falls_at = f._strike + 6.2
	f._lies = f._falls_at + TOPPLES
	f._end = f._lies + 8.2
	f._find_place()
	f._pace = (f._far - NEAR) / (f._there - COMES - (SETS_OFF + STOPS) / 2.0)
	f.he = Dispatcher.make()
	f.he.visible = false
	b._world.add_child(f.he)
	b.player.vel = Vector2.ZERO
	return f


## Where he can kneel with so much even ground before him: here, or as near as there is any.
func _find_place() -> void:
	for far: float in FARS:
		for ring in 16:
			var best := INF
			for i in (1 if ring == 0 else 16):
				var at := _start + (Vector3.ZERO if ring == 0 else Vector3(cos(TAU * i / 16), 0, sin(TAU * i / 16)) * ring * 0.9)
				var floor_ := _ground(at)
				if floor_ == INF:
					continue
				for q in 24:
					var yaw := _turn0 + TAU * q / 24
					var off := absf(angle_difference(yaw, _turn0))
					if off < best and _open(Vector3(at.x, floor_, at.z), yaw, far + 0.6):
						best = off
						_at = Vector3(at.x, floor_, at.z)
						_yaw = yaw
			if best < INF:
				_jumps = _at.distance_to(_start) > 0.6
				_far = far
				return
	_at = Vector3(_start.x, _ground(_start) if _ground(_start) < INF else _start.y, _start.z)  # there is none: then as it is
	_yaw = _turn0


## How high the ground is, INF where nobody can stand.
func _ground(at: Vector3) -> float:
	var l := _b.level
	var c := l.cell(at.x, at.z)
	if c < 0 or c >= l.region.size() or l.region[c] < 0:
		return INF
	var here := Vector3(at.x, l.floor_h[c] + 0.1, at.z)
	return INF if l.def_at(here).has("hurt") or l.def_at(here).has("exit") else l.floor_h[c]


func _open(at: Vector3, yaw: float, far: float) -> bool:
	var way := Vector3(cos(yaw), 0, sin(yaw))
	var side := Vector3(-way.z, 0, way.x)
	for i in int(far * 2.0) + 2:
		for s: float in [-0.7, 0.0, 0.7]:
			var q := at + way * (i * 0.5 - 0.5) + side * s
			if absf(_ground(q) - at.y) > 0.02:
				return false
	var from := Vector2(at.x, at.z)
	var to := from + Vector2(way.x, way.z) * far
	for c: Canister in _b.canisters + _b.scenery:
		var on := Vector2(c.position.x, c.position.z)
		if absf(c.position.y - at.y) < 2.0 and on.distance_to(Geometry2D.get_closest_point_to_segment(on, from, to)) < 0.9:
			return false
	for e in _b.enemies:
		var on := Vector2(e.position.x, e.position.z)
		if on.distance_to(Geometry2D.get_closest_point_to_segment(on, from, to)) < (2.6 if e is Boss else 0.9):
			return false
	return true


## From 0 to 1 between two moments, without a jerk at either end.
static func _ease(from: float, to: float, t: float) -> float:
	var u := clampf((t - from) / (to - from), 0.0, 1.0)
	return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


## The same for what falls: slow at first, then faster and faster, softly at the ground.
static func _drop(from: float, to: float, t: float) -> float:
	var u := clampf((t - from) / (to - from), 0.0, 1.0) ** 1.7
	return u * u * (3.0 - 2.0 * u)


## What is left of a blow: it swings out.
static func _swings(since: float) -> float:
	return exp(-since * 4.5) * sin(since * 9.0) * (1.0 - exp(-since * 14.0)) * 1.3 if since > 0.0 else 0.0


## Metres somebody has walked after `t` seconds: he sets off and stops, he does not jump.
static func _walked(t: float, all: float, pace: float) -> float:
	var ramp := func(u: float) -> float: return u * u * u - u * u * u * u / 2.0
	var long := all / pace + (SETS_OFF + STOPS) / 2.0
	t = clampf(t, 0.0, long)
	if t < SETS_OFF:
		return pace * SETS_OFF * ramp.call(t / SETS_OFF)
	if t > long - STOPS:
		return all - pace * STOPS * ramp.call((long - t) / STOPS)
	return pace * (t - SETS_OFF / 2.0)


## Follows `aim` as a spring that does not swing over; the bigger `quick`, the closer.
func _follow(name: String, aim: Vector3, quick: float, dt: float) -> Vector3:
	if not _soft.has(name):
		_soft[name] = [aim, Vector3.ZERO]
	var one: Array = _soft[name]
	var off: Vector3 = one[0] - aim
	var go: Vector3 = (one[1] + off * quick) * dt
	var fade := exp(-quick * dt)
	one[0] = aim + (off + go) * fade
	one[1] = (one[1] - go * quick) * fade
	return one[0]


func hold(held: bool, dt: float) -> void:
	skips = skips + dt / HOLD if held else 0.0
	if skips >= 1.0:
		stop()


func tick(dt: float) -> void:
	_t += dt
	_b.time += dt
	_b._tick_effects(dt)
	_b._tick_fires(dt)
	_b.chunks.tick(dt)
	_b.litter.tick(dt)
	_b.flames.tick(dt)
	if _b.smoke:
		_b.smoke.tick(dt)
	quiet = true
	_p.pos = _at if _t > KNEELS + 0.4 or not _jumps else _start
	_beats(dt)
	_his_hands()
	_him(dt)
	_eyes()
	for id: String in _says:
		if _once(id, _says[id]):
			speaks = id
	if _t >= _end:
		stop()


## His heart: it is all one hears. In the hand of the other it beats on, and stops.
func _beats(dt: float) -> void:
	_slow = 1.0 + 0.35 * smoothstep(_there, _second, _t) + 1.5 * smoothstep(_falls_at, _lies + 4.8, _t)
	_pulse -= dt
	_since += dt
	if _pulse <= 0.0 and _t < _lies + 6.0 and not (_t > _strike - 0.1 and _t < _strike + 1.5):
		_pulse = 1.15 * _slow
		_since = 0.0
		_b.sounds.play("knock", 3.0 if _t < _strike else 1.0, 0.95)
	beat = exp(-_since * 4.5)


func _his_hands() -> void:
	film = null
	if _t < DOWN - 0.75:
		return
	var tilt := deg_to_rad(_pitch() - TILT)
	rises = tan(clampf(tilt, 0.0, 1.2)) / (2.0 * tan(deg_to_rad(18.0))) / 0.62 + 1.5 * (1.0 - smoothstep(DOWN - 0.75, DOWN - 0.1, _t))
	if rises < 1.65:
		film = _own.at(clampf(_t - DOWN, 0.0, _own.long - 0.01))
	if _once("falls", KNEELS + 0.85):
		_b.sounds.play("downed", 0.0, 0.9)
	if _once("lies", _lies - 0.3):
		_b.sounds.play("downed", 0.0, 0.8)
		_b.sounds.play("thud", 1.0, 0.75)
		_b.shook.emit(0.3)
	if _once("head", _lies + 0.05):
		_b.sounds.play("thud", 4.0, 1.15)
	if _once("hands", DOWN - 0.1):
		_b.sounds.play("thud", 1.0, 0.9)
		_b.shook.emit(0.35)
	if _once("breath", DOWN + 0.7):
		_b.sounds.play("breath", 0.0, 0.85)
	for i in 6:
		if _once("ice%d" % i, DOWN + 3.3 + i * 0.6):
			_b.sounds.play("ice", 1.0 + i * 0.4, 0.8 + 0.09 * i)


func _him(dt: float) -> void:
	var way := Vector3(cos(_yaw), 0, sin(_yaw))
	he.visible = _t >= COMES - 0.1
	var gone := _walked(_t - COMES, _far - NEAR, _pace)
	var closer := 0.16 * _ease(_reach - 0.1, _strike, _t) * (1.0 - _ease(_strike + 0.8, _strike + 2.4, _t))
	var turns := _ease(_lies + 0.6, _lies + 2.1, _t)  # he has what he came for
	var leaves := _walked(_t - _lies - 1.7, 40.0, LEAVES)
	var before := _walked(_t - 0.02 - COMES, _far - NEAR, _pace) if leaves == 0.0 else _walked(_t - 0.02 - _lies - 1.7, 40.0, LEAVES)
	var pace := ((gone if leaves == 0.0 else leaves) - before) / 0.02 / (_pace if leaves == 0.0 else LEAVES)
	he.walks = 1.0 - (1.0 - smoothstep(0.0, 1.0, pace)) * (1.0 - 0.45 * sin(turns * PI))
	he.gone = gone + leaves + Dispatcher.STRIDE / 2.0 * turns
	he.look = 0.7 * tanh((_ease(_lies + 0.4, _lies + 1.6, _t) - turns) * PI / 0.7)
	he.lives += dt
	he.position = _at + way * (_far - gone - closer + leaves)
	he.rotation.y = atan2(-way.x, -way.z) + PI * turns
	if gone + leaves > (_steps + 0.5) * Dispatcher.STRIDE / 2.0 and (gone < _far - NEAR or leaves > 0.0):
		_steps += 1
		_b.sounds.play("step", (_far - gone) * 0.8 + leaves * 2.0, 0.72)
	var back := _ease(_reach - 0.1, _reach + 0.55, _t)
	var hit := smoothstep(_strike - 0.2, _strike, _t)
	var shows := _ease(_strike + 0.8, _strike + 2.6, _t)
	var quick := 60.0 if _t > _strike - 0.25 and _t < _strike + 0.5 else 9.0
	var speaking := 0.0
	for id: String in _says:
		var until: float = _says[id] + long_of(id)
		speaking = maxf(speaking, _ease(_says[id] - 0.3, _says[id] + 0.5, _t) * (1.0 - _ease(until - 0.6, until + 0.4, _t)))
	var asks := _ease(_still - 3.6, _still - 2.4, _t) * (1.0 - _ease(_second - 1.6, _second - 0.2, _t))
	he.elbow = _follow("elbow", (Dispatcher.RIGHT[1] as Vector3).lerp(Vector3(-0.36, 1.25, -0.2), back).lerp(Vector3(-0.2, 1.26, 0.2), hit).lerp(Vector3(-0.27, 1.19, 0.08), shows), quick * 1.3, dt)
	he.wrist = _follow("wrist", (Dispatcher.RIGHT[2] as Vector3).lerp(Vector3(-0.34, 1.12, 0.02), back).lerp(Vector3(-0.06, 1.05, 0.48), hit).lerp(Vector3(-0.15, 1.2, 0.33), shows), quick, dt)
	var bent := _follow("bent", Vector3(0.03 - 0.05 * back * (1.0 - hit) + 0.3 * hit * (1.0 - shows),
			0.06 + 0.26 * (1.0 - _ease(NEAR, 4.0, _far - gone)) - 0.1 * shows + 0.025 * sin(_t * 2.3) * speaking, 0.13 * asks - 0.07 * shows), quick, dt)
	he.lean = bent.x
	he.nod = bent.y
	he.aside = bent.z
	he.takes = _t > _strike + 0.5
	he.beat = beat if he.takes else 0.0
	he.stand()
	if _once("arm", _strike - 0.3):
		_b.sounds.play("swing", 0.0, 0.7)
	if _once("in", _strike):
		_b.sounds.play("jab")
		_b.sounds.play("gib", 0.0, 0.7)
		_b.sounds.play("thud", 0.0, 0.7)
		_b.shook.emit(1.0)
	if _once("tears", _strike + 0.75):
		_b.sounds.play("splat", 0.0, 0.7)
		_b.sounds.play("ice", 0.0, 0.6)
		_b.shook.emit(0.6)
	if _once("last breath", _strike + 1.5):
		_b.sounds.play("gasp", 0.0, 0.8)


func _eyes() -> void:
	red = 0.0
	blue = 0.25 * smoothstep(DOWN + 1.0, DOWN + 4.0, _t) * (0.6 + 0.4 * beat)
	var still := _still
	veins = 0.55 * smoothstep(still, _second + 0.5, _t) + 0.2 * smoothstep(_second, _reach, _t) + 0.25 * smoothstep(_strike, _strike + 0.3, _t)
	var struck := smoothstep(_strike - 0.02, _strike + 0.03, _t) * (1.0 - smoothstep(_strike + 0.2, _strike + 2.6, _t))
	blue = maxf(blue, struck)
	lids = 0.0
	for l: Array in [[DOWN + 1.4, DOWN + 1.55, 0.14], [_looks, _looks + 0.2, 0.2], [_there - 1.2, _there - 1.05, 0.14], [still + 1.4, still + 1.55, 0.14], [_strike + 0.12, _strike + 0.3, 0.12], [_lies - 0.1, _lies + 0.15, 0.25], [_lies + 2.2, _lies + 2.7, 0.5]]:
		lids = maxf(lids, minf(_ease(l[0], l[0] + l[2], _t), 1.0 - _ease(l[1], l[1] + l[2] * 1.6, _t)))
	lids = maxf(lids, _ease(_lies + 3.6, _lies + 5.4, _t))
	black = 1.0 - smoothstep(0.0, 0.12, absf(_t - KNEELS - 0.4) - 0.25) if _jumps else 0.0
	if _t > _lies + 5.4:
		black = 1.0
		blue = 0.0
	blue *= 1.0 - lids


## Degrees he looks up.
func _pitch() -> float:
	var p := lerpf(rad_to_deg(_tilt0), -24.0, _drop(KNEELS - 0.2, KNEELS + 0.95, _t))
	p = lerpf(p, TILT + 5.0, _ease(KNEELS + 0.65, DOWN + 0.05, _t))
	var off := _far - _walked(_t - COMES, _far - NEAR, _pace)  # his eyes follow the face of him who comes
	p = lerpf(p, rad_to_deg(atan2(EYES, off)), _ease(_looks, _looks + 3.6, _t))
	p -= 7.0 * (smoothstep(_strike, _strike + 0.12, _t) - _ease(_strike + 0.4, _strike + 2.0, _t))
	p -= 1.6 * _swings(_t - KNEELS - 0.85) + 1.2 * _swings(_t - _lies + 0.2)
	p += 5.0 * _ease(_falls_at, _falls_at + 0.8, _t)  # his head sinks back first
	return lerpf(p, 9.0, _drop(_falls_at + 0.5, _lies, _t))


func place(camera: Camera3D) -> void:
	if _wide == 0.0:
		_wide = camera.fov
	if over:
		camera.fov = _wide
		return
	var knees := _drop(KNEELS - 0.1, KNEELS + 0.9, _t)
	var down := _ease(KNEELS + 0.65, DOWN, _t)  # from his knees on his hands
	var up := _ease(_looks, _looks + 3.6, _t)
	var lies := _drop(_falls_at + 0.45, _lies - 0.15, _t)  # his shoulder is on the ground, then his head falls too
	var head := _drop(_lies - 0.5, _lies + 0.15, _t)
	var high := lerpf(lerpf(lerpf(_p.eye().y - _p.pos.y, 1.0, knees), EYE, down), 0.95, up)
	high -= 0.24 * _ease(_falls_at, _falls_at + 1.2, _t)  # he sinks down on his heels
	high = 0.36 + (high - 0.36) * cos(lies * PI / 2) - 0.12 * head - 0.035 * _swings(_t - KNEELS - 0.85) - 0.012 * _swings(_t - _lies + 0.2)
	down = _ease(KNEELS, DOWN, _t)
	var sways := _ease(_falls_at, _falls_at + 0.7, _t) * (1.0 - lies)  # to the other side, before he goes over
	var at := _start.lerp(_at, down) if not _jumps else _p.pos
	at.y = _p.pos.y if _jumps else lerpf(_start.y, _at.y, down)
	var yaw := lerp_angle(_turn0, _yaw, down) if not _jumps else (_yaw if _t > KNEELS + 0.4 else _turn0)
	var tremble := Vector2(sin(_t * 9.0) + sin(_t * 13.7), cos(_t * 11.0)) * 0.0016 * down * (0.25 + 0.75 * up)  # while one sees the hands they lie on the ground
	var shook := camera.position - _p.eye()  # what main.gd has given it
	camera.position = at + Vector3(0, high + sin(_t * 1.7) * 0.006 * (0.2 + 0.8 * up) + tremble.y, 0) + shook.limit_length(0.12)
	var side := Vector3(-sin(yaw), 0, cos(yaw))
	camera.position += side * (0.35 * sin(lies * PI / 2) - 0.05 * sways)
	camera.rotation = Vector3(deg_to_rad(_pitch()) + tremble.x, -yaw - PI / 2, -deg_to_rad(54.0 * lies + 20.0 * head - 5.0 * sways + 3.0 * _swings(_t - _lies + 0.2) + 1.5 * _swings(_t - KNEELS - 0.85)))
	var size := camera.get_viewport().get_visible_rect().size
	var seen := size.y / maxf(size.x * 9.0 / 16.0, size.y)
	var painted := rad_to_deg(2.0 * atan(tan(deg_to_rad(30.0)) * 9.0 / 16.0 * seen))
	camera.fov = lerpf(lerpf(_wide, painted, down), 47.0, up)


func stop() -> void:
	if over:
		return
	over = true
	film = null
	he.queue_free()
	_b.sounds.hush()
	_b.finished = true
