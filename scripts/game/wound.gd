class_name Wound
extends Entry
## The end of the laboratories, with his own eyes: a cable comes down, the fuel burns, barrels go up beside him; he gets to a table,
## badly hurt and without a weapon, and takes the injector (the film of tools/scenes/dose.py). He falls, sees what it does in him
## (Vision), and wakes up whole. From now on there is cyrite in him; its echo he calls himself.
## The fight stands still meanwhile, only smoke, fire and splinters go on.

const BARRELS := Vector3(86.9, 0.0, 78.0)
const CABLE := Vector3(88.0, 4.3, 80.7)  # where it hangs from the ceiling
const PATH := [  # [seconds, x, z, looks (degrees), up (degrees), how far down the eyes are, leaning (degrees)]
	[1.0, 90.3, 75.5, 106, 13, 0.0, 0], [2.0, 90.1, 76.1, 124, -11, 0.0, 0], [3.2, 89.8, 76.7, 146, -12, 0.0, 0],
	[3.8, 91.8, 77.0, 168, 14, 0.45, 20], [4.5, 93.6, 77.4, 186, 44, 1.2, 50], [5.9, 93.6, 77.4, 176, 38, 1.22, 47],
	[7.3, 93.7, 77.7, 112, -20, 0.85, 20], [9.0, 94.4, 78.7, 8, -8, 0.16, 0],
	[10.6, 97.0, 79.0, -3, -7, 0.12, -4], [12.2, 100.2, 79.0, 2, -10, 0.14, 4], [14.3, 103.6, 79.0, 0, -44, 0.14, 0],
]
const SNAPS := 0.65
const LANDS := 1.2
const BURNS := 1.35  # from the end of the cable to the barrels
const BLAST := 3.35
const FILM := 14.4
const HANDS := [8.4, 13.7]  # on the way there, from, to
const STAND := Vector3(104.46, 0.852, 79.0)  # its foot on the table: the hands are painted for this place
const BENDS := 2.2  # seconds until he bends over it
const PUSHED := 6.9  # seconds of the film: it goes in, and it works
const DROPS := 9.34  # he has let go of it, it falls out of the film
const LONG := 9.75
const OUT := FILM + LONG  # he staggers back
const FALLS := [  # as PATH, seconds from OUT
	[0.0, 103.6, 79.0, 0, -36, 0.02, 0], [1.1, 102.4, 79.0, 3, -10, 0.12, -4], [1.9, 101.7, 79.1, 0, -9, 0.6, 14],
	[2.7, 101.4, 79.2, 6, -7, 1.29, 65], [4.0, 101.4, 79.2, 8, -8, 1.31, 67],
]
const DREAM := OUT + 4.0
const WAKES := DREAM + Vision.LONG
const RISES := [  # seconds from WAKES
	[0.0, 101.4, 79.2, 8, -8, 1.31, 67], [2.0, 101.4, 79.2, 8, -8, 1.31, 66], [3.6, 101.6, 79.1, 40, -18, 0.75, 20], [5.6, 102.2, 79.0, 178, -2, 0.0, 0], [6.2, 102.2, 79.0, 180, 0, 0.0, 0],
]
const LIDS := [  # his eyes close: from, to, how long that takes
	[4.4, 5.1, 0.3], [5.6, 5.95, 0.2], [10.75, 11.0, 0.16], [OUT + 1.2, OUT + 1.4, 0.2], [OUT + 3.3, DREAM - 0.02, 0.45], [WAKES - 0.6, WAKES + 0.45, 0.55], [WAKES + 1.5, WAKES + 1.65, 0.18],
]
const SAYS := [
	[6.4, 9.6, "ДИСПЕТЧЕР", "Капрал?.. Ты ранен. Рядом лаборатория, там инъектор."],
	[FILM + 2.6, FILM + 5.8, "ДИСПЕТЧЕР", "Цирит безопасен. Мы проверяли."],
]
const HP := 9.0
const FIGURES := ["shooter", "hunter", "crawler", "shooter", "brute", "hunter", "shooter", "crawler", "hunter"]
const RESTS := Vector3(102.12, 0.02, 79.12)  # where the injector comes to lie

static var _film: Film
static var _hands: Film

var low := 0.0  # how far his eyes are down
var red := 0.0  # over all that he sees
var runs := -1.0  # seconds since blood runs over it
var lids := 0.0
var black := 0.0
var quiet := false  # neither music nor the sounds of the place
var blue := 0.0
var rises := 0.0  # the hands are so far below, 1: gone
var _wide := 0.0  # what the eye sees otherwise, degrees
var film: Texture2D
var _b: Battle
var _from: Array
var _keys: Array = []
var _slopes: Array = []
var _said := {}
var _breath := 5.2
var _burnt := 0
var _tool: Solid
var _wire: MeshInstance3D
var _dream: Vision


static func begin(b: Battle) -> Wound:
	var w := Wound.new()
	w._b = b
	w._p = b.player
	w._from = [0.0, b.player.pos.x, b.player.pos.z, rad_to_deg(b.player.angle), rad_to_deg(b.player.pitch), 0.0, 0.0]
	w._from[3] = 95.0 + rad_to_deg(angle_difference(deg_to_rad(95.0), b.player.angle))
	if not _film:
		_film = Film.of("res://assets/scenes/dose.bin")
		_hands = Film.of("res://assets/scenes/walk.bin")
	w._tool = Solid.make("injector")
	w._tool.mat.set_shader_parameter("glow", 0.55)
	w._tool.mat.set_shader_parameter("faint", Vector3.ONE * 0.16)
	b._world.add_child(w._tool)
	w._wire = MeshInstance3D.new()
	w._wire.mesh = ImmediateMesh.new()
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	dark.albedo_color = Color(0.012, 0.012, 0.016)
	w._wire.material_override = dark
	b._world.add_child(w._wire)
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
	var healed := smoothstep(FILM + PUSHED, FILM + PUSHED + 2.2, _t)
	_walk()
	_cable()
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
	if _once("downed", 4.3):
		_b.sounds.play("downed")
	if _once("clang", 10.9):  # he holds on to the door
		_b.sounds.play("thud", 0.0, 0.8)
	film = null
	rises = 0.0
	if _t >= HANDS[0] and _t < HANDS[1]:
		film = _hands.at(fmod(_t - HANDS[0], _hands.long))
		rises = maxf(1.0 - smoothstep(HANDS[0], HANDS[0] + 0.7, _t), smoothstep(HANDS[1] - 0.6, HANDS[1], _t))
	elif _t >= FILM and _t < OUT:
		film = _film.at(_t - FILM)
		rises = smoothstep(OUT - 0.45, OUT, _t)
	_carry()
	if _once("take", FILM + 2.9):
		_b.sounds.play("click", 0.0, 0.9)
	if _once("prick", FILM + PUSHED - 0.35):
		_b.sounds.play("jab")
	for at: float in [0.4, 1.3, 2.0, 2.5]:  # his heart, out of step
		if _once("beats%.1f" % at, OUT - 1.4 + at):
			_b.sounds.play("pulse", 0.0, 0.9 + at * 0.12)
	if _once("falls", OUT + 2.5):
		_b.sounds.play("downed", 0.0, 0.9)
	blue = smoothstep(FILM + PUSHED, FILM + PUSHED + 2.0, _t) * (1.0 - smoothstep(WAKES + 3.0, WAKES + 5.0, _t)) * 0.75
	black = 0.0
	quiet = false
	_see()
	blue *= 1.0 - lids
	if _t >= WAKES + RISES[-1][0]:
		stop()


## The cable: it snaps, swings down and throws sparks; what ran out of the barrels burns up to them.
func _cable() -> void:
	var fallen := smoothstep(0.0, 1.0, clampf((_t - SNAPS) / (LANDS - SNAPS), 0.0, 1.0) ** 2.0)
	var swing := sin((_t - LANDS) * 6.0) * 0.5 * exp(-maxf(0.0, _t - LANDS) * 1.1) if _t > LANDS else 0.0
	var end := (CABLE + Vector3(3.2, 0.0, -0.6)).lerp(Vector3(CABLE.x + 0.35 + swing, 0.12 + absf(swing) * 0.3, CABLE.z - 0.35), fallen)
	var m := _wire.mesh as ImmediateMesh
	m.clear_surfaces()
	m.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var was := CABLE
	for i in range(1, 15):
		var u := i / 14.0
		var at := CABLE.lerp(end, u) - Vector3(0, sin(u * PI) * lerpf(0.55, 0.0, fallen), 0) + Vector3(sin(u * PI) * lerpf(0.0, 0.35, fallen), 0, 0)
		for k in 5:
			var p := Vector3(cos(TAU * k / 5), 0.3, sin(TAU * k / 5)) * 0.028
			var q := Vector3(cos(TAU * (k + 1) / 5), 0.3, sin(TAU * (k + 1) / 5)) * 0.028
			for v: Vector3 in [was + p, was + q, at + p, was + q, at + q, at + p]:
				m.surface_add_vertex(v)
		was = at
	m.surface_end()
	if _once("stain", 0.0):
		for i in 7:
			_b.litter.stain(Litter.SOOT, _trail(i / 6.0) + Vector3(0, 0.1, 0), 0.75)
	if _once("snap", SNAPS):
		_b.sounds.play("ricochet", 2.0, 0.6)
		_spark(CABLE + Vector3(3.0, -0.1, -0.5), 1.4)
	for i in 9:
		var at := LANDS + i * 0.23 + 0.06 * sin(i * 5.0)
		if at < BLAST and _once("spark%d" % i, at):
			_spark(end, 1.0 + 0.4 * sin(i * 3.0))
			_b.sounds.play("crack", 1.0, 1.7 + 0.2 * sin(i * 2.0))
	if _once("leak", BURNS):
		_b.sounds.play("burner", 0.5, 0.8)
		_b.sounds.play("leak", 1.0, 1.0, -0.6)
	while _burnt < 9 and _t >= BURNS + _burnt * (BLAST - BURNS - 0.25) / 8.0:
		_b._flame(_trail(_burnt / 8.0), 9.0, 0.75 + 0.1 * (_burnt % 3))
		_burnt += 1
	if _once("blast", BLAST):
		_go_up()


func _trail(u: float) -> Vector3:
	return Vector3(CABLE.x + 0.35, 0, CABLE.z - 0.35).lerp(BARRELS + Vector3(0.3, 0, 0.55), u) + Vector3(sin(u * 7.0) * 0.18, 0, 0)


func _spark(at: Vector3, size: float) -> void:
	_b._effect("spark", at, size, 0.05)
	_b.litter.burst([Litter.EMBER], 5, at, 3.0, 0.7, 1.0, 1.0)
	_b.view.flash(at, 5.0, Color(0.7, 1.0, 1.6), 0.18)


## The injector is one and the same thing, on the table, in his hand and on the floor. The film has a hole where one sees it.
func _carry() -> void:
	var since := _t - FILM
	var e := _film.eye(clampf(since, 0.0, DROPS))
	var up := Vector3(e[9], e[10], e[11]).normalized()
	var side := Vector3(e[12], e[13], e[14]).normalized()
	var turn := Basis(side, up, side.cross(up))
	var mid := STAND + Vector3(e[6], e[7], e[8])
	if since > DROPS:
		var u := clampf((since - DROPS) / 0.62, 0.0, 1.0)
		var bounce := absf(sin(clampf((since - DROPS - 0.62) / 0.34, 0.0, 1.0) * PI)) * 0.09
		mid = Vector3(lerpf(mid.x, RESTS.x, u), lerpf(mid.y + 0.25 * u * (1.0 - u), RESTS.y, u * u) + bounce, lerpf(mid.z, RESTS.z, u))
		var flat := Basis(Vector3(0.35, 0, -0.94), Vector3(0.94, 0, 0.35), Vector3(0, -1, 0)).orthonormalized()
		var roll := Basis(Vector3(0.94, 0, 0.35).normalized(), (1.0 - smoothstep(0.0, 1.5, since - DROPS)) * 6.0)
		turn = Basis(turn.get_rotation_quaternion().slerp((roll * flat).get_rotation_quaternion(), u))
		if _once("lands", FILM + DROPS + 0.62):
			_b.sounds.play("casing", 0.0, 0.5)
			_b.sounds.play("click", 0.0, 0.7)
	_tool.transform = Transform3D(turn, mid - turn.y * 0.125)
	_tool.show_frame(clampi(ceili((since - 6.75) / 1.45 * 3.0), 0, 3))


## While he lies there.
func _see() -> void:
	var t := _t - DREAM
	if t < 0.0 or _t >= WAKES:
		if _dream and _t >= WAKES:
			_dream.queue_free()
			_dream = null
		return
	if not _dream:
		_dream = Vision.new()
		_b._world.add_child(_dream)
		_dream.position = Vector3(90, -400, 80)
	_dream.show_at(t)
	lids = 0.0 if t < Vision.CUT else 1.0
	quiet = t > Vision.HEART - 0.4
	black = Vision.dark(t)
	blue = 0.0
	red = 0.0
	for i in Vision.BEATS.size():
		var b: Array = Vision.BEATS[i]
		if _once("dream%d" % i, DREAM + b[0]):
			_b.sounds.play("knock", 0.0 if b[1] >= 1.0 else 14.0, 1.0 if b[1] >= 1.0 else 0.82)
	if _once("ice0", DREAM + 2.4):
		_b.sounds.play("ice", 1.0, 0.7)
	if _once("ice1", DREAM + 4.2):
		_b.sounds.play("ice", 0.0, 0.55)
	for i in 5:
		if _once("ice_%d" % i, DREAM + Vision.GROWS + i * 0.42):
			_b.sounds.play("ice", 4.0, 0.8 + 0.12 * i)
	if _once("silence", DREAM + Vision.CUT):  # the sound breaks off with the picture
		_b.sounds.hush()
	if _once("gasp", WAKES - 0.12):
		_b.sounds.play("gasp")


func _walk() -> void:
	var at := _line_at(_t)
	var hurt := smoothstep(BLAST, BLAST + 0.3, _t) * (1.0 - smoothstep(FILM + PUSHED, FILM + PUSHED + 2.0, _t))
	var lies := smoothstep(OUT + 2.0, OUT + 2.4, _t) * (1.0 - smoothstep(WAKES + 2.2, WAKES + 3.0, _t))
	var sway := (sin(_t * 1.9) * 1.6 * hurt + sin(_t * 1.7) * 0.5) * (1.0 - lies) * (1.0 - smoothstep(WAKES + 4.6, WAKES + 6.2, _t))
	_stand(Vector2(at[1], at[2]), at[3] + sway, at[4] + sin(_t * 2.5) * 1.3 * hurt)
	low = at[5] + sin(_t * 1.6) * 0.012 * lies
	_p.lean = deg_to_rad(at[6] + sin(_t * 1.3) * 1.5 * hurt)


## One smooth line through all points of the way: he does not stop at any, and nothing swings past one (Fritsch and Carlson).
func _line_at(t: float) -> Array:
	if _keys.is_empty():
		_keys = [_from] + PATH
		for part: Array in [[OUT, FALLS], [WAKES, RISES]]:
			for p: Array in part[1]:
				var key := p.duplicate()
				key[0] += part[0]
				_keys.append(key)
		for i in _keys.size():
			var m := [0.0]
			for c in range(1, 7):
				var slope := 0.0
				if i > 0 and i < _keys.size() - 1:
					var h: float = _keys[i][0] - _keys[i - 1][0]
					var h2: float = _keys[i + 1][0] - _keys[i][0]
					var d: float = (_keys[i][c] - _keys[i - 1][c]) / h
					var d2: float = (_keys[i + 1][c] - _keys[i][c]) / h2
					if d * d2 > 0.0:
						slope = 3.0 * (h + h2) / ((2.0 * h2 + h) / d + (h2 + 2.0 * h) / d2)
				m.append(slope)
			_slopes.append(m)
	var i := 0
	while i < _keys.size() - 2 and t >= _keys[i + 1][0]:
		i += 1
	var h: float = _keys[i + 1][0] - _keys[i][0]
	var u := clampf((t - _keys[i][0]) / h, 0.0, 1.0)
	var out := [t]
	for c in range(1, 7):
		out.append((1.0 + 2.0 * u) * (1.0 - u) * (1.0 - u) * _keys[i][c] + u * (1.0 - u) * (1.0 - u) * h * _slopes[i][c] + u * u * (3.0 - 2.0 * u) * _keys[i + 1][c] + u * u * (u - 1.0) * h * _slopes[i + 1][c])
	return out


## The eye: down on the floor, over the table just where the film was painted from, so that the hands lie on it, or in the vision.
func place(camera: Camera3D) -> void:
	if _wide == 0.0:
		_wide = camera.fov
	camera.position.y -= low
	camera.fov = _wide
	if over:
		return
	if _dream:
		_dream.place(camera, _t - DREAM)
		return
	var k := smoothstep(FILM - BENDS, FILM, _t) * (1.0 - smoothstep(OUT - 0.3, OUT + 1.3, _t))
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


## Also when the player does not want to see it: all of it has happened.
func stop() -> void:
	if over:
		return
	over = true
	if not _said.has("blast"):
		_go_up()
	if _dream:
		_dream.queue_free()
		_dream = null
	_t = WAKES + 10.0
	_carry()  # it lies on the floor, empty
	_cable()
	low = 0.0
	red = 0.0
	runs = -1.0
	blue = 0.0
	black = 0.0
	quiet = false
	lids = 0.0
	film = null
	_stand(Vector2(102.2, 79.0), 180.0, 0.0)
	_p.lean = 0.0
	_p.vel = Vector2.ZERO
	_p.hp = 100.0
	_p.cyrite.open = true
	_p.cyrite.add(Dose.DOSE)
	_b.dose_due = false
	_b.first_echo = true


func words() -> Array:
	for s: Array in SAYS:
		if _t >= s[0] and _t < s[1]:
			return [s[2], s[3], Color("8fdcff")]
	return []


func _once(what: String, at: float) -> bool:
	if _t < at or _said.has(what):
		return false
	_said[what] = true
	return true


func _once_each(what: String, from: float, every: float) -> void:
	if _t >= from and _once("%s%d" % [what, int((_t - from) / every)], from):
		_b.sounds.play(what, 0.0, 0.8)
