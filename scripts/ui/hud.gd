class_name Hud
extends Control
## The crosshair and what the player has: two plates of dark steel with gilt edges, health and armour at the
## lower left, ammunition and the weapon at the lower right. Drawn in whole pixels of `k`, the plates of `_z`.

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const EDGE := Color("59646b")
const DARK := Color("0c0e10")
const AMBER := Color("ffb84a")
const RED := Color("ff5a36")
const DIM := Color("7f8b8e")
const INK := Color("aab4b6")
const WIDTH := 316.0  # hud pixels the longest lines need

const PLATES := preload("res://assets/ui/plates.png")  # left, right; below them the blood that gathers on them, three stages
const DIGITS := preload("res://assets/ui/digits.png")  # 0 to 9, 16 pixels each, grey: they take a colour
const FACE := preload("res://assets/ui/face.png")  # 92 x 68 each: across what it does, down how badly it is hurt, the last one is dead
const FRAME := preload("res://assets/ui/frame.png")
enum { AHEAD, LEFT, RIGHT, PAIN, GRIN }  # the columns of the face
const SIGNS := preload("res://assets/ui/signs.png")  # cross, shield, endless, shells, bullets, cells, grenades, fuel: 12 pixels each
const DROPS := preload("res://assets/ui/drops.png")  # six splashes on the glass
const ICONS := preload("res://assets/ui/weapons.png")
const PLATE := Vector2(136, 46)

const AMMO_NAMES := {"": "ПАТРОНЫ", "shells": "ДРОБЬ", "bullets": "ПАТРОНЫ", "cells": "ЭНЕРГИЯ", "grenades": "ГРАНАТЫ", "fuel": "ГОРЮЧЕЕ"}
const AIMS := [["БЕЛЫЙ", "fff4d8"], ["ЗЕЛЁНЫЙ", "4aff6a"], ["ГОЛУБОЙ", "4ae0ff"], ["ЖЁЛТЫЙ", "ffe23c"], ["РОЗОВЫЙ", "ff5ad0"]]  # colours of the crosshair
const KEY_COLORS := {"red": Color("ff4a2a"), "blue": Color("4a90ff"), "pass": Color("ffc046"), "handle": Color("c8d4d6"), "plan": Color("e8dcc4"), "journal": Color("e8dcc4")}

var battle: Battle
var player: Player
var k := 2
var level_no := 0
var levels := 1
var record := 0  # the best time in this level before, in seconds
var best := 0  # the record of the arena
var best_points := 0
var _rim: GradientTexture2D
var blue := 0.0  # the edges of the view in that, see Dose
var wound: Wound  # he is badly hurt, see there
var scene := false  # the level begins by itself, see Entry
var goal := ""  # what is to be done, see Goals
var goal_way := 0.0  # where that is from where the player looks
var _goal_for := 0.0  # how long it has been known
var words: Array = []  # what somebody says: [who, what, colour], see Voices
var deeds: Array = []  # the challenges of the level just done: [what, done, for the first time]
var lesson: Array = []  # what a new player is told now, a line of Lessons.ALL
var _praise: Array = []  # achievements still to be shown: [name, what for, seconds left]

var _cross_size := 1.0
var _cross_color := 0
var _points: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/guns.json"))  # weapon -> {muzzle, and in the moment of the shot: flash, window}
var _pain := 0.0
var _beat := 0.0
var _met := ""  # what the last shot did, see Battle.struck
var _met_for := 0.0
var _blows: Array = []  # [where it came from, seconds left]
var _lag := Vector2.ZERO  # the gun comes after the view
var _held := ""  # the weapon seen last
var _look := AHEAD  # what the face does
var _look_for := 1.0
var _had := 0  # weapons
var _slots_for := 0.0  # how long the numbers of the weapons are still shown
var _own := Config.of("hud")
var _message := ""
var _z := 3  # pixels of the screen to one of the plates
var _shown := 100.0  # the health its bar still shows: what a blow took fades after it
var _drops: Array = []  # blood on the glass: [where, 0..1; which; size; angle]
var _was_wet := 0.0
var _jump := 0.0  # the plates jerk after a blow
var _message_for := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST


func setup(b: Battle) -> void:
	battle = b
	player = b.player
	_pain = 0.0
	_met_for = 0.0
	_blows.clear()
	_lag = Vector2.ZERO
	_held = b.arsenal.current.id
	_look = AHEAD
	_look_for = 1.0
	_had = b.arsenal.weapons.size()
	_slots_for = 0.0


func praise(title: String, text: String) -> void:
	_praise.append([title, text, 4.0])


func say(text: String, seconds := 2.5) -> void:
	_message = text
	_message_for = seconds


func show_wound(w: Wound) -> void:
	wound = null if w.over else w
	words = w.words()
	blue = w.blue
	queue_redraw()


## The film of the hands, red over all of it, blood that runs down the glass, his lids.
func _draw_wound() -> void:
	if wound.film:
		var by := maxf(size.x / wound.film.get_width(), size.y / wound.film.get_height())
		var all := wound.film.get_size() * by
		draw_texture_rect(wound.film, Rect2((size - all) / 2 + Vector2(0, all.y * 0.62 * wound.rises), all), false)
	var there := wound.red
	if there > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.42, 0.0, 0.01, there * 0.55))
		draw_texture_rect(_edges(), Rect2(Vector2.ZERO, size), false, Color(0.35, 0.0, 0.0, minf(1.0, there * 1.7)))
	if wound.runs >= 0.0 and Litter.blood != 0:
		var see := minf(1.0, there * 2.0)
		var px := 2.0 * k
		for i in 17:
			var n := fmod(absf(sin(i * 12.9898 + 4.1) * 43758.5453), 1.0)
			var m := fmod(absf(sin(i * 78.233 + 1.7) * 12543.853), 1.0)
			var since := wound.runs - m * 12.0
			if since <= 0.0:
				continue
			var x := roundf((n * 0.36 if i % 2 else 1.0 - n * 0.36) * size.x / px) * px  # hardly any in the middle
			var goes := (0.12 + 0.62 * m * (1.0 - n * 0.5)) * (1.0 - exp(-since * (0.07 + 0.12 * n)))
			var far := roundf(size.y * (0.1 + goes) / px) * px
			var head := px * (3 + i % 3)
			var at := x - roundf((head / px - 2) / 2) * px
			draw_rect(Rect2(x, 0, px * 2, far), Color("6e080a", see * 0.62))  # the trail it leaves
			draw_rect(Rect2(x - px, 0, px * 4, far * 0.35), Color("5a0608", see * 0.6))
			draw_rect(Rect2(at, far - px * 5, head, px * 6), Color("7a0a0c", see * 0.9))
			draw_rect(Rect2(at + px, far + px, head - 2 * px, px), Color("5a0608", see * 0.9))
			draw_rect(Rect2(at + px, far - px * 4, px, px * 2), Color("d6302a", see * 0.8))
	if wound.black > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.0, 0.0, wound.black))
	if wound.lids > 0.0:
		_draw_lid(wound.lids * 1.12, Color(0.05, 0.0, 0.005, 0.55))
		_draw_lid(wound.lids * 1.04, Color(0.02, 0.0, 0.002, 0.8))
		_draw_lid(wound.lids, Color.BLACK)


## His lids, 0 open to 1 shut: two bows that meet in the middle.
func _draw_lid(shut: float, colour: Color) -> void:
	if shut >= 0.995:
		draw_rect(Rect2(Vector2.ZERO, size), colour)
		return
	var open := size.y * 0.95 * (1.0 - shut)
	for side: float in [-1.0, 1.0]:
		var edge := PackedVector2Array([Vector2(size.x, size.y / 2 + side * size.y), Vector2(0, size.y / 2 + side * size.y)])
		for i in 33:
			var x := i / 32.0
			edge.append(Vector2(size.x * x, size.y / 2 + side * open * (1.0 - 0.45 * (2.0 * x - 1.0) * (2.0 * x - 1.0))))
		draw_colored_polygon(edge, colour)


## How far the weapon hangs behind the view.
func lag() -> Vector2:
	return _lag


func _make_face(look: int, seconds: float) -> void:
	_look = look
	_look_for = seconds


func struck(what: String) -> void:
	if what == "kill" and _look != PAIN:
		_make_face(GRIN, 0.7)
	if _met == "kill" and what != "kill" and _met_for > 0.1:
		return
	_met = what
	_met_for = 0.3 if what == "kill" else 0.16


func turned(by: float, tilt: float) -> void:
	_lag = (_lag + Vector2(-by, tilt) * 55.0).clamp(Vector2(-14, -6), Vector2(14, 8))


func pain(amount: int, from := Vector3.INF) -> void:
	_make_face(PAIN, 0.55)
	if from.is_finite():
		_blows.append([from, 1.0])
		if _blows.size() > 5:
			_blows.pop_front()
	_jump = 1.0
	_pain = clampf(_pain + 0.2 + amount * 0.02, 0.0, 1.0)


func tick(dt: float) -> void:
	k = clampi(int(size.x / WIDTH), 1, maxi(1, roundi(size.y / 250.0)))
	_pain = maxf(0.0, _pain - dt * 1.6)
	_message_for -= dt
	_goal_for += dt
	if goal != battle.goals.now():
		goal = battle.goals.now()
		_goal_for = 0.0
		if goal != "" and battle.time > 1.0:
			battle.sounds.play("switch")
	var there := battle.goals.place()
	if there.is_finite():
		goal_way = angle_difference(player.angle, (there - Vector2(player.pos.x, player.pos.z)).angle())
	if not _praise.is_empty():
		_praise[0][2] -= dt
		if _praise[0][2] <= 0.0:
			_praise.pop_front()
	_met_for -= dt
	_slots_for -= dt
	_look_for -= dt
	if battle.arsenal.weapons.size() > _had:  # glad of a new weapon
		_make_face(GRIN, 1.6)
	_had = battle.arsenal.weapons.size()
	if _look_for <= 0.0:
		if _look == PAIN and not _blows.is_empty():  # then to where it came from
			var d: Vector3 = _blows[-1][0] - player.pos
			var side := wrapf(Vector2(d.x, d.z).angle() - player.angle, -PI, PI)
			_make_face(AHEAD if absf(side) < 0.4 else (RIGHT if side > 0.0 else LEFT), 0.8)
		else:
			_make_face([AHEAD, AHEAD, LEFT, RIGHT][randi() % 4], randf_range(0.6, 1.8))
	if battle.arsenal.current.id != _held:
		_held = battle.arsenal.current.id
		_slots_for = float(_own["slots_seconds"])
	_z = maxi(1, roundi(minf(size.y * float(_own["height"]), size.x * float(_own["height_by_width"])) / PLATE.y))
	_shown = maxf(player.hp, move_toward(_shown, player.hp, dt * 45.0)) if _shown > player.hp else player.hp
	_jump = maxf(0.0, _jump - dt * 5.0)
	_bleed()
	_lag *= exp(-10.0 * dt)
	for b: Array in _blows:
		b[1] -= dt * 1.1
	_blows = _blows.filter(func(b: Array) -> bool: return b[1] > 0.0)
	_beat += dt * lerpf(2.6, 0.85, player.hp / 100.0)
	queue_redraw()


func _draw() -> void:
	if not player:
		return
	var top := size.y
	if scene:
		if wound:
			_draw_wound()
		if blue > 0.0:
			draw_texture_rect(_edges(), Rect2(Vector2.ZERO, size), false, Color(0.08, 0.16, 1.0, 0.62 * blue))
		var bar := roundf(size.y * 0.1)
		draw_rect(Rect2(0, 0, size.x, bar), Color.BLACK)
		draw_rect(Rect2(0, size.y - bar, size.x, bar), Color.BLACK)
		_line("ПРОБЕЛ - ПРОПУСТИТЬ", Vector2(size.x - _width("ПРОБЕЛ - ПРОПУСТИТЬ", 5 * k) - 6 * k, bar / 2 - 3 * k), 5 * k, DIM)
		_draw_words()
		return
	if player.cyrite.echo > 0.0:
		draw_texture_rect(_edges(), Rect2(Vector2.ZERO, size), false, Color(Color("3f63ff"), 0.4 * minf(1.0, player.cyrite.echo)))
	if battle.finished:
		_draw_results()
		_draw_praise()
		return
	if player.alive:
		var c := Vector2(size.x / 2, size.y / 2).floor()
		_draw_cross(c)
		_draw_met(c)
		_draw_edge(top)
		_draw_streak()
		if battle.ripe():
			_text(Keys.title("bash") + "  -  ДОБИТЬ", Vector2(size.x / 2, size.y * 0.58), 1, Color("ffb84a"), 0)
	if _pain > 0.0:
		draw_rect(Rect2(0, 0, size.x, top), Color(0.75, 0.05, 0.02, _pain * 0.42))
	if player.alive:
		_draw_blows(Vector2(size.x / 2, size.y / 2).floor())
	_draw_drops()
	_draw_plates()
	_draw_powers()
	_draw_praise()
	if _boss_shown():
		_draw_boss()
	if battle.waves and battle.waves.no > 0 and not _boss_shown():
		var open := battle.waves.rest > 0.0
		_text("МАГАЗИН ОТКРЫТ: %d" % ceili(battle.waves.rest) if open else "ВОЛНА %d   ОСТАЛОСЬ %d" % [battle.waves.no, battle.waves.left()], Vector2(size.x / 2, 6 * k), 1, AMBER if open else INK, 0)
	if battle.waves and player.alive:
		_text("КРЕДИТЫ %d" % battle.money, Vector2(8, 6) * k, 1, AMBER, 1)
	if _message_for > 0.0:
		_text(_message, Vector2(size.x / 2, (34 if _boss_shown() or goal != "" else 16) * k), 1, Color(1, 0.86, 0.55, minf(1.0, _message_for * 2.0)), 0)
	if player.alive:
		_draw_goal()
		_draw_lesson()
		_draw_words()
	if not player.alive:
		draw_rect(Rect2(0, 0, size.x, top), Color(0.2, 0.0, 0.0, 0.45))
		_text("СИГНАЛ ПОТЕРЯН", Vector2(size.x / 2, size.y * 0.36), 2, Color("ff4a2a"), 0)
		if battle.waves:
			var n := battle.waves.no
			_text("ВОЛНА %d, %s" % [n, "ЭТО РЕКОРД!" if n > best else "РЕКОРД %d" % best], Vector2(size.x / 2, size.y * 0.36 + 44 * k), 1, Color("f0b64a"), 0)
			_text("ОЧКИ %d, %s" % [battle.points, "ЭТО РЕКОРД!" if battle.points > best_points else "РЕКОРД %d" % best_points], Vector2(size.x / 2, size.y * 0.36 + 58 * k), 1, Color("f0b64a"), 0)
		_text("нажми, чтобы начать заново" if battle.reached.is_empty() else "нажми, чтобы вернуться к бою", Vector2(size.x / 2, size.y * 0.36 + 26 * k), 1, INK, 0)


const STREAKS := ["ДВОЙНОЕ УБИЙСТВО", "ТРОЙНОЕ УБИЙСТВО", "МЯСОРУБКА", "БОЙНЯ", "НЕУДЕРЖИМЫЙ"]


## Kills one after the other: what that is called, how many, and how long one has for the next.
func _draw_streak() -> void:
	var n := battle.streak
	if n < 2:
		return
	var left := battle.streak_for / Battle.STREAK
	var color := AMBER.lerp(Color("ff4a2a"), clampf((n - 2) / 4.0, 0.0, 1.0))
	color.a = minf(1.0, left * 4.0)
	var y := size.y * 0.25
	var new := battle.streak_for > Battle.STREAK - 0.12
	_text("%s  X%d" % [STREAKS[mini(n - 2, STREAKS.size() - 1)], n], Vector2(size.x / 2, y - (3 * k if new else 0)), 1, Color(Color.WHITE if new else color, color.a), 0)
	var wide := 60.0 * k
	draw_rect(Rect2(size.x / 2 - wide / 2 - k, y + 13 * k, wide + 2 * k, 4 * k), Color(DARK, color.a * 0.8))
	draw_rect(Rect2(roundf(size.x / 2 - wide * left / 2), y + 14 * k, roundf(wide * left), 2 * k), color)


## Four light strokes, each with a dark edge: they are seen before a flash and before a dark wall.
func _draw_cross(c: Vector2) -> void:
	cross(self, c, k, _cross_size, _cross_color)


## How large the crosshair is and which of AIMS it has.
func aim(big: float, colour: float) -> void:
	_cross_size = clampf(big, 0.5, 2.5)
	_cross_color = clampi(roundi(colour), 0, AIMS.size() - 1)
	queue_redraw()


static func cross(on: CanvasItem, c: Vector2, scale: float, big: float, colour: int) -> void:
	var q := Config.of("crosshair")
	var k := maxf(1.0, roundf(scale * big))
	var edge := maxf(1.0, roundf(float(q["edge"]) * k))
	var gap := (float(q["gap"]) - 0.5) * k
	var arm := float(q["arm"]) * k
	var strokes: Array[Rect2] = [Rect2(-k / 2.0, -gap - arm, k, arm), Rect2(-k / 2.0, gap, k, arm), Rect2(-gap - arm, -k / 2.0, arm, k), Rect2(gap, -k / 2.0, arm, k)]
	for r in strokes:
		on.draw_rect(Rect2(c + r.position, r.size).grow(edge), Color(q["edge_color"]))
	for r in strokes:
		on.draw_rect(Rect2(c + r.position, r.size), Color(AIMS[colour][1] if colour else q["color"]))


## A cross at the crosshair: white for a hit, amber for the head, red for a kill.
func _draw_met(c: Vector2) -> void:
	if _met_for <= 0.0:
		return
	var color: Color = {"hit": Color("ffffff"), "head": Color("ffc23c"), "kill": Color("ff4a2a")}[_met]
	color.a = minf(1.0, _met_for * 9.0)
	for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
		for i in range(3, 7 if _met == "kill" else 6):
			draw_rect(Rect2(c + d * i * k - Vector2(k, k) * 0.5, Vector2(k, k)), color)


## Red arcs that point to where the blows came from.
func _draw_blows(c: Vector2) -> void:
	for b: Array in _blows:
		var d: Vector3 = b[0] - player.pos
		var a := Vector2(d.x, d.z).angle() - player.angle - PI / 2
		for i in range(-7, 8):
			var at := c + Vector2.from_angle(a + i * 0.055) * 54 * k
			var wide := (3 - absi(i) / 3) * k
			draw_rect(Rect2((at / k).round() * k, Vector2(wide, wide)), Color(1.0, 0.42, 0.24, minf(0.85, float(b[1]))))


## Little health left: the edges of the view beat red.
func _draw_edge(top: float) -> void:
	if player.hp >= float(_own["low_health"]):
		return
	var a := (1.0 - player.hp / 30.0) * 0.16 + 0.05 + 0.05 * sin(_beat * TAU)
	for i in 6:
		var w := (6 - i) * 7.0 * k
		draw_rect(Rect2(0, 0, w, top), Color(0.7, 0.02, 0.0, a))
		draw_rect(Rect2(size.x - w, 0, w, top), Color(0.7, 0.02, 0.0, a))


## The mark for a level, S to D.
static func rank(kills: float, secrets: float, quick: bool) -> String:
	var points := kills * 50.0 + secrets * 30.0 + (20.0 if quick else 0.0)
	return "S" if points > 99.0 else ("A" if points >= 80.0 else ("B" if points >= 60.0 else ("C" if points >= 35.0 else "D")))


func mark() -> String:
	return rank(float(battle.kills) / maxi(1, battle.enemies.size()), float(battle.secrets) / maxi(1, battle.all_secrets), int(battle.time) <= battle.level.par)


## An achievement slides in at the upper right and out again.
func _draw_praise() -> void:
	if _praise.is_empty():
		return
	var left: float = _praise[0][2]
	var out := clampf(minf(left, 4.0 - left) * 5.0, 0.0, 1.0)
	var wide := maxf(_width(_praise[0][0], 8 * k), maxf(_width(_praise[0][1], 5 * k), 90.0 * k)) + 18 * k
	var at := Vector2(size.x - (wide + 6 * k) * out, 24 * k).round()
	draw_rect(Rect2(at, Vector2(wide, 34 * k)).grow(k), DARK)
	draw_rect(Rect2(at, Vector2(wide, 34 * k)), Color("3a2810"))
	draw_rect(Rect2(at, Vector2(3 * k, 34 * k)), AMBER)
	_line("ДОСТИЖЕНИЕ", at + Vector2(9, 4) * k, 5 * k, AMBER)
	_line(_praise[0][0], at + Vector2(9, 12) * k, 8 * k, Color("fff0b8"))
	_line(_praise[0][1], at + Vector2(9, 24) * k, 5 * k, Color("d8b48a"))


func _clock(t: int) -> String:
	return "%d:%02d" % [t / 60, t % 60]


const RANKS := {"S": Color("ffe27a"), "A": Color("9fe06a"), "B": Color("7ac8ff"), "C": Color("d8b48a"), "D": Color("b0a8a0")}


## The end of a level: what was done on the left, the mark in the middle of the right half, the challenges below.
func _draw_results() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.01, 0.02, 0.02, 0.84))
	var mid := size.x / 2
	var y := size.y * 0.035
	var last := level_no + 1 >= levels
	_text("ШАХТА ПРОЙДЕНА" if last else "СЕКТОР ЗАЧИЩЕН", Vector2(mid, y), 2, Color("7dffb0"), 0)
	y += 20 * k
	if not last:
		_text("УРОВЕНЬ %d ИЗ %d, %s" % [level_no + 1, levels, Battle.SKILLS[battle.skill]], Vector2(mid, y), 1, INK, 0)
		y += 13 * k
	for line: String in (["Сектор Ноль замолчал.", "Клеть везёт тебя наверх, к свету."] if last else battle.level.after):
		_text(line, Vector2(mid, y), 1, Color("d8b48a"), 0)
		y += 11 * k
	y += 7 * k
	var t := int(battle.time)
	var rows := [["ПРОТИВНИКИ", "%d/%d" % [battle.kills, battle.enemies.size()]], ["СЕКРЕТЫ", "%d/%d" % [battle.secrets, battle.all_secrets]],
			["ВРЕМЯ", _clock(t) + ("  РЕКОРД" if record == 0 or t < record else "  БЫЛО " + _clock(record))],
			["В ГОЛОВУ", str(int(battle.tally.get("heads", 0)))], ["РАСПИЛЕНО", str(int(battle.tally.get("saws", 0)))], ["СЕРИЯ", str(battle.best_streak)],
			["РАНЕНИЯ", str(int(battle.tally.get("taken", 0)))], ["СМЕРТЕЙ", str(battle.falls)], ["ЛОМ", "+%d" % battle.gained]]
	var left := mid - 170 * k
	var high := rows.size() * 11 * k + 8 * k
	draw_rect(Rect2(left - 8 * k, y, 236 * k, high), Color(0.06, 0.08, 0.085, 0.9))
	draw_rect(Rect2(left - 8 * k, y, 2 * k, high), AMBER)
	for i in rows.size():
		_text(rows[i][0], Vector2(left, y + (5 + i * 11) * k), 1, INK, 1)
		_text(rows[i][1], Vector2(left + 92 * k, y + (5 + i * 11) * k), 1, Color("f0b64a"), 1)
	var won := mark()
	draw_rect(Rect2(mid + 64 * k, y, 114 * k, high), Color(0.06, 0.08, 0.085, 0.9))
	_text("РАНГ", Vector2(mid + 121 * k, y + 8 * k), 1, INK, 0)
	_text(won, Vector2(mid + 124 * k, y + 26 * k), 8, RANKS[won], 0)
	y += high + 7 * k
	for d: Array in deeds:
		var color := Color("9fe06a") if d[1] else Color("8a8480")
		draw_rect(Rect2(left, y + k, 7 * k, 7 * k), color)
		draw_rect(Rect2(left + k, y + 2 * k, 5 * k, 5 * k), color if d[1] else DARK)
		_text(d[0], Vector2(left + 14 * k, y), 1, color, 1)
		if d[2]:
			_text("+%d ЛОМА" % Challenges.reward, Vector2(mid + 112 * k, y), 1, Color("f0b64a"), 1)
		y += 11 * k
	_text("нажми, чтобы вернуться в меню" if last else "нажми, чтобы идти дальше", Vector2(mid, y + 5 * k), 1, INK, 0)


## The key and what it does, over the lower edge.
func _draw_lesson() -> void:
	if lesson.is_empty() or _message_for > 0.0:
		return
	var px := 8 * k
	var cap := _width(lesson[1], px) + 10 * k
	var wide := cap + 8 * k + _width(lesson[2], px)
	var at := Vector2((size.x - wide) / 2, size.y * 0.7).round()
	draw_rect(Rect2(at - Vector2(6, 5) * k, Vector2(wide + 12 * k, 24 * k)), Color(DARK, 0.72))
	draw_rect(Rect2(at, Vector2(cap, 14 * k)), Color("d8c8a0"))
	draw_rect(Rect2(at + Vector2(0, 12) * k, Vector2(cap, 2 * k)), Color("8a7a58"))
	draw_string(FONT, at + Vector2(5, 10) * k, lesson[1], HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color("1a1610"))
	_text(lesson[2], at + Vector2(cap + 8 * k, 2 * k), 1, Color("ffe6b0"), 1)


## What is to be done, at the upper left: bright while it is new. The arrow points there, as the crow flies.
func _draw_goal() -> void:
	if goal == "":
		return
	var new := clampf(4.0 - _goal_for, 0.0, 1.0)
	var px := 6 * k
	var at := Vector2(5, 5) * k
	draw_rect(Rect2(at, Vector2(_width(goal, px) + 24 * k, 18 * k)), Color(DARK, lerpf(0.45, 0.8, new)))
	draw_rect(Rect2(at, Vector2(k, 18 * k)), AMBER)
	_line("НОВОЕ ЗАДАНИЕ" if new > 0.0 else "ЗАДАНИЕ", at + Vector2(18, 2) * k, 4 * k, AMBER)
	_line(goal, at + Vector2(18, 9) * k, px, INK.lerp(Color("fff0b8"), 0.35 + 0.65 * new))
	var c := at + Vector2(9, 9) * k
	var f := Vector2.from_angle(goal_way - PI / 2) * 5 * k
	var s := Vector2(-f.y, f.x) * 0.62
	draw_colored_polygon(PackedVector2Array([c + f, c - f * 0.8 + s, c - f * 0.35, c - f * 0.8 - s]), AMBER)


## What is said, low between the plates, who says it above; over them where the picture is too narrow.
func _draw_words() -> void:
	if words.is_empty():
		return
	var px := 6 * k
	var room := size.x - 2.0 * (size.y * float(_own["margin"]) + (PLATE.x + PLATE.y + 8.0) * _z)  # the face and its plate on the left are the wider ones
	var low := size.y - 5 * k
	if room < 150 * k:
		room = size.x - 24 * k
		low = size.y - (PLATE.y + 8.0) * _z
	var most := mini(46, int((room - 10 * k) / px))
	var rows: Array[String] = [""]
	for w: String in str(words[1]).split(" "):
		if rows[-1] != "" and rows[-1].length() + w.length() + 1 > most:
			rows.append("")
		rows[-1] += ("" if rows[-1] == "" else " ") + w
	var wide := _width(words[0], 4 * k)
	for r in rows:
		wide = maxf(wide, _width(r, px))
	var high := (7.0 + 9.0 * rows.size()) * k
	var at := Vector2((size.x - wide) / 2, low - high - 3 * k).round()
	draw_rect(Rect2(at - Vector2(5, 3) * k, Vector2(wide + 10 * k, high + 5 * k)), Color(DARK, 0.66))
	_line(words[0], at + Vector2(roundf((wide - _width(words[0], 4 * k)) / 2), 0), 4 * k, words[2])
	for i in rows.size():
		_line(rows[i], at + Vector2(roundf((wide - _width(rows[i], px)) / 2), (7 + 9 * i) * k), px, (words[2] as Color).lerp(Color.WHITE, 0.45))


func _boss_shown() -> bool:
	return battle.boss != null and battle.boss.awake()


## The part of its health that is left: the bar never leaves its frame.
static func boss_share(b: Boss) -> float:
	return clampf(b.hp / b.full, 0.0, 1.0)


func _width(text: String, px: int) -> float:
	return FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x


## Letters `px` high, from their upper left corner.
func _line(text: String, at: Vector2, px: int, color: Color) -> void:
	at = (at + Vector2(0, px)).round()
	var off := Vector2.ONE * maxf(1.0, px / 8.0)
	draw_string(FONT, at + off, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.85))
	draw_string(FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


## A card that was found, in a clip above the panel, `k` pixels to one of its own.
func _draw_key(at: Vector2, color: Color, k: int) -> void:
	draw_rect(Rect2(at, Vector2(13, 21) * k), DARK)
	draw_rect(Rect2(at + Vector2(k, k), Vector2(11, 20) * k), EDGE)
	draw_rect(Rect2(at + Vector2(2, 2) * k, Vector2(9, 15) * k), Color("9fabaf"))
	draw_rect(Rect2(at + Vector2(3, 3) * k, Vector2(7, 6) * k), color)
	draw_rect(Rect2(at + Vector2(3, 3) * k, Vector2(7, 1) * k), color.lightened(0.5))
	for i in 3:
		draw_rect(Rect2(at + Vector2(3, 11 + i * 2) * k, Vector2([7, 5, 6][i], 1) * k), Color("3a4549"))


## `side`: 1 starts at `at`, 0 is centred on it.
func _text(text: String, at: Vector2, zoom: int, color: Color, side: int) -> void:
	var px := 8 * zoom * k
	if side == 0:
		at.x -= FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2
	at = at.round() + Vector2(0, px)
	draw_string(FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.8))
	draw_string(FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


## Fresh blood on the glass: a new splash whenever there is a good deal more of it.
func _bleed() -> void:
	var wet := battle.wet()
	var saw := battle.sawing()
	if wet > _was_wet + (0.07 if saw else 0.12):
		_was_wet = wet
		if _drops.size() < (13 if saw else 7):
			var side := randf_range(0.0, 0.26) if randf() < 0.5 else randf_range(0.74, 1.0)  # never before the crosshair
			_drops.append([Vector2(side, randf_range(0.05, 0.8)), randi() % 6, randi_range(2, 6 if saw else 4), randi() % 4])
	elif wet < _was_wet:
		_was_wet = wet
	if wet <= 0.0:
		_drops.clear()


func _draw_drops() -> void:
	if Litter.blood == 0:
		return
	var see := minf(0.8, battle.wet() * 1.6)
	for d: Array in _drops:
		var wide: float = 64.0 * d[2] * k * 0.5
		var at: Vector2 = (d[0] * size + Vector2(0, (1.0 - battle.wet()) * 14.0 * k)).round()
		draw_texture_rect_region(DROPS, Rect2(at - Vector2.ONE * wide / 2, Vector2(wide if d[3] & 1 else -wide, wide)), Rect2(int(d[1]) * 64, 0, 64, 64), Color(1, 1, 1, see))


## `n` in digits of the plates; ends at `right`.
func _digits(n: int, right: Vector2, zoom: float, color: Color, step := 15.0) -> void:
	var text := str(maxi(0, n))
	for i in text.length():
		var at := right - Vector2((text.length() - i) * step * zoom, 0)
		draw_texture_rect_region(DIGITS, Rect2(at.round(), Vector2.ONE * 16 * zoom), Rect2(int(text[i]) * 16, 0, 16, 16), color)


func _sign(which: int, at: Vector2, color: Color) -> void:
	draw_texture_rect_region(SIGNS, Rect2(at, Vector2(12, 12) * _z), Rect2(which * 12, 0, 12, 12), color)


## A row of lit fields; those that a blow has just put out glow on for a moment.
func _fields(at: Vector2, count: int, wide: float, high: float, part: float, was: float, color: Color) -> void:
	var one := wide / count
	for i in count:
		var r := Rect2(at + Vector2(roundf(i * one), 0) * _z, Vector2(roundf(one) - 1.0, high) * _z)
		var on := part * count > i
		draw_rect(r, color if on else (Color("fff0c8") if was * count > i else Color("15191b")))
		if on:
			draw_rect(Rect2(r.position, Vector2(r.size.x, _z)), color.lightened(0.4))


func _draw_plates() -> void:
	var z := float(_z)
	var edge := roundf(size.y * float(_own["margin"]))
	var shake := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * roundf(_jump * 1.6) * z if _jump > 0.2 else Vector2.ZERO
	var a := battle.arsenal
	var w := a.current
	# health and armour
	var at := Vector2(edge, size.y - edge - PLATE.y * z) + shake.round()
	var low := player.hp < float(_own["low_health"])
	var health := RED if low else (AMBER if player.hp < 60.0 else Color("9fe06a"))
	# the soldier himself, left of it
	var box := Rect2(at, Vector2(PLATE.y, PLATE.y) * z)
	draw_texture_rect(FRAME, box, false)
	if _look == PAIN and player.alive:
		draw_rect(box.grow(-4 * z), Color(0.6, 0.06, 0.02, 0.5 * minf(1.0, _look_for * 3.0)))
	var stage := clampi(int((100.0 - player.hp) / 20.0), 0, 4) if player.alive else 5
	draw_texture_rect_region(FACE, box.grow(-4 * z), Rect2((_look if player.alive else AHEAD) * 92 + 14, stage * 68, 64, 64))
	at.x += (PLATE.y + 2) * z
	draw_texture_rect_region(PLATES, Rect2(at, PLATE * z), Rect2(Vector2.ZERO, PLATE))
	var hurt := clampi(int((100.0 - player.hp) / 24.0), 0, 3)
	if hurt > 0:
		draw_texture_rect_region(PLATES, Rect2(at, PLATE * z), Rect2(Vector2(0, PLATE.y * hurt), PLATE))
	var beat := 0.75 + 0.25 * absf(sin(_beat * PI)) if low else 1.0
	_sign(0, at + Vector2(9, 9) * z, health * Color(beat, beat, beat))
	_digits(ceili(player.hp), at + Vector2(71, 7) * z, z, health)
	_fields(at + Vector2(9, 28) * z, 14, 118, 5, player.hp / 100.0, _shown / 100.0, health)
	var steel := Color("7fc4e6")
	_sign(1, at + Vector2(78, 9) * z, steel if player.armor > 0.0 else Color("39444a"))
	_digits(ceili(player.armor), at + Vector2(128, 7) * z, z, steel if player.armor > 0.0 else Color("39444a"), 13.0 if player.armor > 99.0 else 15.0)  # three of them stand closer, else they cover the shield
	_fields(at + Vector2(9, 36) * z, 14, 118, 3, player.armor / 100.0, 0.0, steel)
	var blue := player.cyrite.open or player.cyrite.amount > 0.0
	if blue:
		_draw_cyrite(at + Vector2(0, -12) * z)
	var cards := a.keys.filter(func(id: String) -> bool: return not id in ["plan", "journal"])  # papers open nothing
	for i in cards.size():
		_draw_key(at + Vector2(6 + i * 16, -38 if blue else -24) * z, KEY_COLORS[cards[i]], _z)
	# ammunition and the weapon
	at = Vector2(size.x - edge - PLATE.x * z, size.y - edge - PLATE.y * z) + shake.round()
	draw_texture_rect_region(PLATES, Rect2(at, PLATE * z), Rect2(Vector2(PLATE.x, 0), PLATE))
	draw_texture_rect_region(ICONS, Rect2(at + Vector2(7, 8) * z, Vector2(64, 20) * z), Rect2((w.slot - 1) * 192, 0, 192, 60))
	var left := a.left(w)
	var color := AMBER if w.ammo == "" or left >= w.cost * (3 if w.lobs else 5) else RED
	_sign(["", "shells", "bullets", "cells", "grenades", "fuel"].find(w.ammo) + 2, at + Vector2(74, 9) * z, color)
	if w.ammo != "":
		_digits(left, at + Vector2(129, 7) * z, z, color)
	var see := lerpf(0.45, 1.0, clampf(_slots_for / float(_own["slots_fade"]), 0.0, 1.0))
	for slot in range(1, 7):
		var own: Array = a.weapons.filter(func(o: Weapon) -> bool: return o.slot == slot)
		var r := Rect2(at + Vector2(9 + (slot - 1) * 20, 31) * z, Vector2(18, 9) * z)
		var now: bool = not own.is_empty() and own[0] == w
		var has: bool = not own.is_empty() and (own[0].ammo == "" or a.left(own[0]) >= own[0].cost)
		draw_rect(r, AMBER if now else Color("22282b") if own else Color("121517"))
		if now:
			draw_rect(Rect2(r.position, Vector2(r.size.x, z)), Color("fff0b8"))
		for i in (own[0].parts if not own.is_empty() else 0):  # the parts on it
			draw_rect(Rect2(r.position + Vector2(2, 2 + i * 3) * z, Vector2(3, 2) * z), DARK if now else AMBER)
		_line(str(slot), r.position + Vector2(7, 1) * z, int(8 * z), DARK if now else Color(INK if has else (Color("b0492f") if own else Color("333b3f")), see))


## White, clear in the middle and thick at the edges.
func _edges() -> Texture2D:
	if _rim == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.35, 0.7, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.35), Color(1, 1, 1, 1)])
		_rim = GradientTexture2D.new()
		_rim.gradient = g
		_rim.width = 256
		_rim.height = 256
		_rim.fill = GradientTexture2D.FILL_RADIAL
		_rim.fill_from = Vector2(0.5, 0.5)
		_rim.fill_to = Vector2(1.1, 0.9)
	return _rim


## How much of it is in him, a mark where each stage begins.
func _draw_cyrite(at: Vector2) -> void:
	var c := player.cyrite
	var z := float(_z)
	var deep := Color("3f63ff")
	var own := _width("ЦИРИТ", int(7 * z)) + 5 * z
	draw_rect(Rect2(at, Vector2(own, 9 * z)), Color("0a0e1e"))
	_line("ЦИРИТ", at + Vector2(2, 1) * z, int(7 * z), Color("8ea4ff"))
	var bar := Rect2(at + Vector2(own, 0), Vector2(PLATE.x * z - own, 9 * z))
	draw_rect(bar, Color("0a0e1e"))
	var beat := 0.75 + 0.25 * sin(_beat * TAU) if c.stage() == 3 else 1.0
	draw_rect(Rect2(bar.position + Vector2(z, z), Vector2((bar.size.x - 2 * z) * c.amount / 100.0, bar.size.y - 2 * z)), deep * Color(beat, beat, beat))
	for i in [25, 50, 75]:
		draw_rect(Rect2(bar.position + Vector2(roundf(bar.size.x * i / 100.0), 0), Vector2(z, bar.size.y)), Color("8ea4ff", 0.8))


const POWERS := {"rage": ["ЯРОСТЬ", Color("ff4a2a")], "shield": ["ЩИТ", Color("6ad8ff")], "double": ["УРОН X2", Color("c77dff")]}


## What lasts for a while: a bar for each over the plate of the weapon, and its colour at the edges of the view.
func _draw_powers() -> void:
	var n := 0
	if battle.arsenal.parts > 0 and player.alive:
		var more := battle.arsenal.lacks(battle.arsenal.current) > 0
		var gap := roundf(size.y * float(_own["margin"]))
		_line("%s: ДЕТАЛЬ %d" % [Keys.title("improve"), battle.arsenal.parts], Vector2(size.x - gap - PLATE.x * _z, size.y - gap - (PLATE.y + 12) * _z), int(8 * _z), AMBER if more else DIM)
		n = 1
	for id: String in POWERS:
		var left := float(player.powers.get(id, 0.0))
		if left <= 0.0 or not player.alive:
			continue
		var color: Color = POWERS[id][1]
		var wide := PLATE.x * _z
		var at := Vector2(size.x - roundf(size.y * float(_own["margin"])) - wide, size.y - roundf(size.y * float(_own["margin"])) - (PLATE.y + 16 + n * 17) * _z)
		var on := left > 3.0 or fmod(left, 0.5) > 0.2
		_line(POWERS[id][0], at, int(8 * _z), color if on else DIM)
		draw_rect(Rect2(at + Vector2(0, 9) * _z, Vector2(wide, 4 * _z)), DARK)
		draw_rect(Rect2(at + Vector2(1, 10) * _z, Vector2((wide - 2 * _z) * minf(1.0, left / float(Pickup.seconds_of(id))), 2 * _z)), color)
		for i in 3:
			var w := (3 - i) * 5.0 * k
			var c := Color(color, 0.09 if on else 0.03)
			draw_rect(Rect2(0, 0, size.x, w), c)
			draw_rect(Rect2(0, 0, w, size.y), c)
			draw_rect(Rect2(size.x - w, 0, w, size.y), c)
		n += 1


func _draw_boss() -> void:
	var w := 200.0 * k
	var at := Vector2(size.x / 2 - w / 2, 18 * k)
	_text(str(battle.boss.def.get("title", "СТРАЖ ЯДРА")), Vector2(size.x / 2, 6 * k), 1, Color("ffd27a"), 0)
	draw_rect(Rect2(at - Vector2(3, 3) * k, Vector2(w + 6 * k, 12 * k)), Color("0b0d0f"))
	draw_rect(Rect2(at - Vector2(2, 2) * k, Vector2(w + 4 * k, 10 * k)), Color("a8742c"))
	draw_rect(Rect2(at - Vector2(1, 1) * k, Vector2(w + 2 * k, 8 * k)), DARK)
	var left := boss_share(battle.boss)
	draw_rect(Rect2(at, Vector2(roundf(w * left / k) * k, 6 * k)), Color("b81c10"))
	draw_rect(Rect2(at, Vector2(roundf(w * left / k) * k, 2 * k)), Color("ff6a3a"))
	for s in Boss.STAGES:
		draw_rect(Rect2(at + Vector2(w * s, 0), Vector2(k, 6 * k)), DARK)
	for s in [-1.0, 1.0]:  # gilt points at its ends
		for i in 4:
			draw_rect(Rect2(Vector2(size.x / 2 + s * (w / 2 + (4 + i) * k) - k / 2.0, at.y + (i - 1) * k), Vector2(k, (8 - i * 2) * k)), Color("d9a24a"))
