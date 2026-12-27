class_name Wound
extends Entry
## The end of the laboratories, with his own eyes: barrels go up beside him, he gets to a table, badly hurt and without a
## weapon, and takes the injector (the film of tools/scenes/dose.py). It heals him, and from now on there is cyrite in him.
## The fight stands still meanwhile, only smoke, fire and splinters go on.

const BARRELS := Vector3(86.9, 0.0, 78.0)
const PATH := [  # [seconds, x, z, looks (degrees), up (degrees), how far down the eyes are, leaning (degrees)]
	[1.7, 90.0, 76.4, 95, 0, 0.0, 0], [2.6, 89.8, 76.9, 148, -10, 0.0, 0],
	[3.1, 92.4, 77.0, 172, 22, 0.5, 24], [3.6, 93.6, 77.4, 190, 48, 1.22, 52], [7.0, 93.6, 77.4, 176, 40, 1.22, 48],
	[8.6, 93.7, 77.6, 130, -24, 0.95, 22], [10.4, 93.8, 78.0, 62, -30, 0.5, 10], [12.0, 94.0, 78.6, 8, -6, 0.12, -4],
	[14.0, 95.2, 79.0, 4, -14, 0.16, 7], [16.2, 96.8, 79.0, -6, -4, 0.08, -6], [17.4, 97.0, 79.0, -4, -26, 0.3, 9], [19.6, 99.2, 79.0, 3, -10, 0.12, -5],
	[21.6, 101.4, 79.0, -3, -14, 0.14, 7], [23.4, 103.5, 79.0, 0, -22, 0.1, 0], [24.6, 103.6, 79.0, 0, -44, 0.16, 0],
]
const BLAST := 2.75
const FILM := 24.8
const STAND := Vector3(104.46, 0.852, 79.0)  # its foot on the table: the hands are painted for this place
const BENDS := 1.9  # seconds until he bends over it, and back
const PUSHED := 6.9  # seconds of the film: it goes in, and it works
const LIDS := [[3.7, 5.0, 0.35], [5.9, 6.5, 0.25], [17.2, 17.6, 0.2]]  # his eyes close: from, to, how long that takes
const KNOCKS := [2.6, 3.6]  # seconds after the film
const FIRST := 4.6  # the echo
const AFTER := 9.0
const SAYS := [
	[9.0, 12.2, "ДИСПЕТЧЕР", "Капрал?.. Ты ранен. Рядом лаборатория, там инъектор."],
	[FILM + 2.6, FILM + 5.8, "ДИСПЕТЧЕР", "Цирит безопасен. Мы проверяли."],
]
const HP := 9.0
const FIGURES := ["shooter", "hunter", "crawler", "shooter", "brute", "hunter", "shooter", "crawler", "hunter"]

static var _film: Film

var low := 0.0  # how far his eyes are down
var red := 0.0  # over all that he sees
var runs := -1.0  # seconds since blood runs over it
var lids := 0.0
var blue := 0.0
var rises := 0.0  # at the end the hands go down, 1: they are gone
var _wide := 0.0  # what the eye sees otherwise, degrees
var film: Texture2D
var _b: Battle
var _from: Array
var _said := {}
var _breath := 5.2


static func begin(b: Battle) -> Wound:
	var w := Wound.new()
	w._b = b
	w._p = b.player
	w._from = [0.0, b.player.pos.x, b.player.pos.z, rad_to_deg(b.player.angle), rad_to_deg(b.player.pitch), 0.0, 0.0]
	w._from[3] = 95.0 + rad_to_deg(angle_difference(deg_to_rad(95.0), b.player.angle))
	if not _film:
		_film = Film.of("res://assets/scenes/dose.bin")
	return w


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
	var over_at := FILM + _film.long
	var healed := smoothstep(FILM + PUSHED, FILM + PUSHED + 2.2, _t)
	_walk(over_at)
	if _once("fuse", 1.9):
		_b.sounds.play("leak", 1.0, 1.0, -0.6)
	if _once("blast", BLAST):
		_go_up()
	lids = 0.0
	for l: Array in LIDS:
		lids = maxf(lids, minf(smoothstep(l[0], l[0] + l[2], _t), 1.0 - smoothstep(l[1], l[1] + l[2], _t)))
	var hurt := smoothstep(BLAST, BLAST + 0.1, _t) * (1.0 - healed)
	var beat := pow(maxf(0.0, sin(_t * TAU * 0.8)), 6.0)
	red = hurt * (0.5 + 0.14 * beat + 0.4 * (1.0 - smoothstep(BLAST, BLAST + 0.8, _t)))
	runs = _t - BLAST - 1.4 if hurt > 0.0 and _t > BLAST + 1.4 else -1.0
	if hurt > 0.3 and _said.has("blast"):
		_once_each("pulse", BLAST + 1.2, 1.9)
	if hurt > 0.3 and _t > _breath and _t < FILM + PUSHED:
		_breath = _t + 2.75
		_b.sounds.play("breath")
	if _once("downed", 3.5):
		_b.sounds.play("downed")
	if _once("clang", 17.2):  # he holds on to the door
		_b.sounds.play("thud", 0.0, 0.8)
	film = _film.at(_t - FILM) if _t >= FILM and _t < over_at else null
	rises = smoothstep(over_at - 0.4, over_at, _t)
	if _once("held", FILM):  # from now on it is on the film
		_shows_empty()
	if _once("take", FILM + 2.9):
		_b.sounds.play("click", 0.0, 0.9)
	if _once("prick", FILM + PUSHED - 0.35):
		_b.sounds.play("jab")
		_b.sounds.play("heal", 0.0, 0.8)
	var since := _t - over_at
	for at: float in KNOCKS:
		if _once("knock%.1f" % at, over_at + at):
			_b.sounds.play("far_clank", 1.0, 0.7)
			_b.sounds.play("pulse")
	blue = smoothstep(FILM + PUSHED, FILM + PUSHED + 2.0, _t) * (1.0 - smoothstep(AFTER - 1.0, AFTER, since)) * 0.75
	if _once("echo", over_at + FIRST):
		_b.echo.figures(FIGURES, _p.pos)
		_b.sounds.play("pulse", 0.0, 0.8)
	if _said.has("echo"):
		_b.echo.fade(minf(since - FIRST, AFTER - 0.4 - since))
	if since >= AFTER:
		stop()


func _walk(over_at: float) -> void:
	var way := [_from] + PATH
	var i := 0
	while i < way.size() - 2 and _t >= way[i + 1][0]:
		i += 1
	var a: Array = way[i]
	var b: Array = way[i + 1]
	var u := clampf(inverse_lerp(a[0], b[0], _t), 0.0, 1.0)
	var k := smoothstep(0.0, 1.0, u) if _t < BLAST or _t > 3.6 else u
	var hurt := smoothstep(BLAST, BLAST + 0.3, _t) * (1.0 - smoothstep(FILM + PUSHED, FILM + PUSHED + 2.0, _t))
	var sway := sin(_t * 1.9) * 1.6 * hurt + sin(_t * 1.7) * 0.5
	_stand(Vector2(lerpf(a[1], b[1], k), lerpf(a[2], b[2], k)), lerpf(a[3], b[3], k) + sway, lerpf(a[4], b[4], k) + sin(_t * 2.5) * 1.3 * hurt)
	low = lerpf(a[5], b[5], k)
	_p.lean = deg_to_rad(lerpf(a[6], b[6], k) + sin(_t * 1.3) * 1.5 * hurt)
	if _t >= over_at:  # he looks at the room again, then back at the door
		var up := smoothstep(0.2, 2.2, _t - over_at)
		var turned := smoothstep(2.4, 4.4, _t - over_at)
		_stand(Vector2(lerpf(103.6, 102.6, up), 79.0), 180.0 * turned + sway, lerpf(-40.0, 0.0, up))
		low = 0.0
		_p.lean = 0.0


## The eye: down on the floor, and over the table just where the film was painted from, so that the hands lie on it.
func place(camera: Camera3D) -> void:
	if _wide == 0.0:
		_wide = camera.fov
	camera.position.y -= low
	var over_at := FILM + _film.long
	var k := 0.0 if over else smoothstep(FILM - BENDS, FILM, _t) * (1.0 - smoothstep(over_at, over_at + BENDS, _t))
	camera.fov = _wide
	if k <= 0.0:
		return
	var e := _film.eye(_t - FILM)
	var there := STAND + Vector3(e[0], e[1], e[2])
	var turn := Basis.from_euler(Vector3(deg_to_rad(e[4]), -deg_to_rad(e[3]) - PI / 2, -deg_to_rad(e[5])))
	camera.position = camera.position.lerp(there, k)
	camera.basis = Basis(camera.basis.get_rotation_quaternion().slerp(turn.get_rotation_quaternion(), k))
	var size := camera.get_viewport().get_visible_rect().size
	var seen := size.y / maxf(size.x * 9.0 / 16.0, size.y)  # of the height of the film
	camera.fov = lerpf(_wide, rad_to_deg(2.0 * atan(tan(deg_to_rad(36.0)) * 9.0 / 16.0 * seen)), k)


func _go_up() -> void:
	_p.hp = 100.0  # it must not kill him
	_p.armor = 0.0
	for c: Canister in _b.canisters.duplicate():
		if Vector2(c.position.x - BARRELS.x, c.position.z - BARRELS.z).length() < 2.5 and c is Thing and (c as Thing).def.has("blast"):
			_b._blow_up(c)
			_p.hp = 100.0
	_b._blast(BARRELS + Vector3(0, 0.6, 0), 60.0, 4.6)
	_b._burn(BARRELS, 40.0)
	_p.alive = true
	_p.hp = HP
	_p.vel = Vector2.ZERO
	_b.sounds.play("blast")
	_b.sounds.play("ringing", 0.0, 1.0)
	_b.sounds.play("hurt", 0.0, 0.85)


func _shows_empty() -> void:
	for c: Canister in _b.canisters:
		if c is Thing and (c as Thing).id == "injection":
			(c as Thing).show_frame(1)


## Also when the player does not want to see it: all of it has happened.
func stop() -> void:
	if over:
		return
	over = true
	if not _said.has("blast"):
		_go_up()
	_b.echo.hide_all()
	_shows_empty()
	low = 0.0
	red = 0.0
	runs = -1.0
	blue = 0.0
	lids = 0.0
	film = null
	_stand(Vector2(102.6, 79.0), 180.0, 0.0)
	_p.lean = 0.0
	_p.vel = Vector2.ZERO
	_p.hp = 100.0
	_p.cyrite.open = true
	_p.cyrite.add(Dose.DOSE)
	_b.dose_due = false


func words() -> Array:
	for s: Array in SAYS:
		if _t >= s[0] and _t < s[1]:
			return [s[2], s[3], Color("8fdcff")]
	if _t >= FILM + _film.long + FIRST + 1.6:
		return ["", "%s: ЭХО" % Keys.title("echo"), Color("8ea4ff")]
	return []


func _once(what: String, at: float) -> bool:
	if _t < at or _said.has(what):
		return false
	_said[what] = true
	return true


func _once_each(what: String, from: float, every: float) -> void:
	if _t >= from and _once("%s%d" % [what, int((_t - from) / every)], from):
		_b.sounds.play(what, 0.0, 0.8)
