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
const FAR := 6.4
const NEAR := 1.15
const PACE := 1.0  # metres a second
const LOOKS := COMES + (FAR - NEAR) / PACE + 0.7  # up at him
const FIRST := LOOKS + 3.8
const SILENCE := 5.5
const HOLD := 1.0

var veins := 0.0
var beat := 0.0
var skips := 0.0  # how long the key is held, 0..1
var he: Dispatcher
var _second: float
var _reach: float
var _strike: float
var _falls_at: float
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
	f._second = FIRST + long_of("di_end_1") + SILENCE
	f._reach = f._second + long_of("di_end_2") + 0.4
	f._strike = f._reach + 0.75
	f._falls_at = f._strike + 7.4
	f._end = f._falls_at + 9.4
	f._find_place()
	f.he = Dispatcher.make()
	f.he.visible = false
	b._world.add_child(f.he)
	b.player.vel = Vector2.ZERO
	return f


## Where he can kneel with so much even ground before him: here, or as near as there is any.
func _find_place() -> void:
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
				if off < best and _open(Vector3(at.x, floor_, at.z), yaw):
					best = off
					_at = Vector3(at.x, floor_, at.z)
					_yaw = yaw
		if best < INF:
			_jumps = _at.distance_to(_start) > 0.6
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


func _open(at: Vector3, yaw: float) -> bool:
	var way := Vector3(cos(yaw), 0, sin(yaw))
	var side := Vector3(-way.z, 0, way.x)
	for i in 16:
		for s: float in [-0.7, 0.0, 0.7]:
			var q := at + way * (i * 0.5 - 0.5) + side * s
			if absf(_ground(q) - at.y) > 0.02:
				return false
	var from := Vector2(at.x, at.z)
	var to := from + Vector2(way.x, way.z) * 7.0
	for c: Canister in _b.canisters + _b.scenery:
		var on := Vector2(c.position.x, c.position.z)
		if absf(c.position.y - at.y) < 2.0 and on.distance_to(Geometry2D.get_closest_point_to_segment(on, from, to)) < 0.9:
			return false
	for e in _b.enemies:
		var on := Vector2(e.position.x, e.position.z)
		if on.distance_to(Geometry2D.get_closest_point_to_segment(on, from, to)) < (2.6 if e is Boss else 0.9):
			return false
	return true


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
	if _once("one", FIRST):
		speaks = "di_end_1"
	if _once("two", _second):
		speaks = "di_end_2"
	if _t >= _end:
		stop()


## His heart: it is all one hears. In the hand of the other it beats on, and stops.
func _beats(dt: float) -> void:
	_slow = 1.0 + 0.35 * smoothstep(FIRST, _second, _t) + 1.5 * smoothstep(_falls_at, _falls_at + 6.0, _t)
	_pulse -= dt
	_since += dt
	if _pulse <= 0.0 and _t < _falls_at + 7.2 and not (_t > _strike - 0.1 and _t < _strike + 1.5):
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
	var gone := clampf((_t - COMES) * PACE, 0.0, FAR - NEAR)
	he.gone = gone
	he.walks = smoothstep(COMES, COMES + 0.2, _t) * (1.0 - smoothstep(FAR - NEAR - 0.35, FAR - NEAR, gone))
	var closer := 0.16 * smoothstep(_reach, _strike, _t) * (1.0 - smoothstep(_strike + 0.9, _strike + 2.2, _t))
	var turns := smoothstep(_falls_at + 1.9, _falls_at + 2.9, _t)  # he has what he came for
	var leaves := clampf((_t - _falls_at - 2.7) * PACE, 0.0, FAR - NEAR)
	if turns > 0.0:
		he.gone = gone + leaves
		he.walks = 0.5 * sin(turns * PI) + smoothstep(_falls_at + 2.6, _falls_at + 2.9, _t)
	he.position = _at + way * (FAR - gone - closer + leaves)
	he.rotation.y = atan2(-way.x, -way.z) + PI * turns
	if gone + leaves > (_steps + 0.5) * Dispatcher.STRIDE / 2.0 and (gone < FAR - NEAR or leaves > 0.0):
		_steps += 1
		_b.sounds.play("step", (FAR - gone) * 0.8 + leaves * 2.0, 0.72)
	var back := smoothstep(_reach, _reach + 0.5, _t)
	var hit := smoothstep(_strike - 0.16, _strike, _t)
	var shows := smoothstep(_strike + 1.0, _strike + 2.4, _t)
	he.elbow = (Dispatcher.RIGHT[1] as Vector3).lerp(Vector3(-0.36, 1.25, -0.2), back).lerp(Vector3(-0.2, 1.26, 0.2), hit).lerp(Vector3(-0.27, 1.19, 0.08), shows)
	he.wrist = (Dispatcher.RIGHT[2] as Vector3).lerp(Vector3(-0.34, 1.12, 0.02), back).lerp(Vector3(-0.06, 1.05, 0.48), hit).lerp(Vector3(-0.15, 1.2, 0.33), shows)
	he.lean = 0.03 + 0.3 * hit * (1.0 - shows)
	he.nod = 0.06 + 0.26 * smoothstep(FAR - NEAR - 1.0, FAR - NEAR, gone) - 0.1 * shows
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
	var still := FIRST + long_of("di_end_1")
	veins = 0.55 * smoothstep(still, _second + 0.5, _t) + 0.2 * smoothstep(_second, _reach, _t) + 0.25 * smoothstep(_strike, _strike + 0.3, _t)
	var struck := smoothstep(_strike - 0.02, _strike + 0.03, _t) * (1.0 - smoothstep(_strike + 0.2, _strike + 2.6, _t))
	blue = maxf(blue, struck)
	lids = 0.0
	for l: Array in [[DOWN + 1.4, DOWN + 1.55, 0.14], [LOOKS - 0.5, LOOKS - 0.3, 0.2], [still + 2.6, still + 2.75, 0.14], [_strike + 0.12, _strike + 0.3, 0.12], [_falls_at + 1.15, _falls_at + 1.35, 0.2], [_falls_at + 3.4, _falls_at + 3.9, 0.5]]:
		lids = maxf(lids, minf(smoothstep(l[0], l[0] + l[2], _t), 1.0 - smoothstep(l[1], l[1] + l[2] * 1.6, _t)))
	lids = maxf(lids, smoothstep(_falls_at + 5.0, _falls_at + 6.6, _t))
	black = 1.0 - smoothstep(0.0, 0.12, absf(_t - KNEELS - 0.4) - 0.25) if _jumps else 0.0
	if _t > _falls_at + 6.6:
		black = 1.0
		blue = 0.0
	blue *= 1.0 - lids


## Degrees he looks up.
func _pitch() -> float:
	var p := lerpf(rad_to_deg(_tilt0), TILT + 5.0, smoothstep(KNEELS, DOWN - 0.1, _t))
	p = lerpf(p, -41.0, smoothstep(COMES + 2.4, COMES + 4.6, _t))
	p = lerpf(p, 28.0, smoothstep(LOOKS, LOOKS + 3.0, _t))
	p += 7.0 * (smoothstep(_strike, _strike + 0.12, _t) - smoothstep(_strike + 0.5, _strike + 1.8, _t)) * -1.0
	return lerpf(p, 9.0, smoothstep(_falls_at, _falls_at + 1.3, _t))


func place(camera: Camera3D) -> void:
	if _wide == 0.0:
		_wide = camera.fov
	if over:
		camera.fov = _wide
		return
	var down := smoothstep(KNEELS, DOWN - 0.1, _t)
	var up := smoothstep(LOOKS, LOOKS + 3.0, _t)
	var lies := smoothstep(_falls_at, _falls_at + 1.2, _t) ** 1.6
	var high := lerpf(lerpf(lerpf(_p.eye().y - _p.pos.y, EYE, down), 0.95, up), 0.24, lies)
	var at := _start.lerp(_at, down) if not _jumps else _p.pos
	at.y = _p.pos.y if _jumps else lerpf(_start.y, _at.y, down)
	var yaw := lerp_angle(_turn0, _yaw, down) if not _jumps else (_yaw if _t > KNEELS + 0.4 else _turn0)
	var tremble := Vector2(sin(_t * 9.0) + sin(_t * 13.7), cos(_t * 11.0)) * 0.0016 * down
	var shook := camera.position - _p.eye()  # what main.gd has given it
	camera.position = at + Vector3(0, high + sin(_t * 1.7) * 0.006 + tremble.y, 0) + shook.limit_length(0.12)
	var side := Vector3(-sin(yaw), 0, cos(yaw))
	camera.position += side * 0.35 * lies
	camera.rotation = Vector3(deg_to_rad(_pitch()) + tremble.x, -yaw - PI / 2, -deg_to_rad(74.0) * lies)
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
