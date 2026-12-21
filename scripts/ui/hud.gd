class_name Hud
extends Control
## The weapon in hand, the crosshair and the panel below: health with a
## heartbeat line, armour, ammunition. Drawn in whole pixels of `k`.

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const EDGE := Color("59646b")
const DARK := Color("0c0e10")
const AMBER := Color("ffb84a")
const RED := Color("ff5a36")
const DIM := Color("7f8b8e")
const INK := Color("aab4b6")
const PANEL := 40  # height in hud pixels
const GUN_ROWS := 156  # of a weapon's picture, from the crosshair down
const WIDTH := 316.0  # and the width its boxes need

const PLATE := preload("res://assets/ui/panel.png")  # two pixels to one of the hud's
const PLATE_SIDE := preload("res://assets/ui/panel_side.png")
const FACE := preload("res://assets/ui/face.png")
const ICONS := preload("res://assets/ui/weapons.png")
enum { AHEAD, LEFT, RIGHT, PAIN, GRIN }  # the columns of the face

const AMMO_NAMES := {"": "ЗАРЯД", "shells": "ДРОБЬ", "bullets": "ПАТРОНЫ", "cells": "ЭНЕРГИЯ", "grenades": "ГРАНАТЫ"}
const KEY_COLORS := {"red": Color("ff4a2a"), "blue": Color("4a90ff")}

var battle: Battle
var player: Player
var k := 2
var level_no := 0
var levels := 1
var record := 0  # the best time in this level before, in seconds
var best := 0  # the record of the arena

var _guns := {}  # weapon -> its picture
var _pain := 0.0
var _beat := 0.0
var _met := ""  # what the last shot did, see Battle.struck
var _met_for := 0.0
var _blows: Array = []  # [where it came from, seconds left]
var _lag := Vector2.ZERO  # the gun comes after the view
var _look := AHEAD  # what the face does
var _look_for := 1.0
var _had := 0  # weapons
var _message := ""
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
	_look = AHEAD
	_had = b.arsenal.weapons.size()


func say(text: String, seconds := 2.5) -> void:
	_message = text
	_message_for = seconds


func struck(what: String) -> void:
	if _met == "kill" and what != "kill" and _met_for > 0.1:
		return
	_met = what
	_met_for = 0.3 if what == "kill" else 0.16
	if what == "kill" and _look != PAIN:
		_make_face(GRIN, 0.7)


func turned(by: float, tilt: float) -> void:
	_lag = (_lag + Vector2(-by, tilt) * 55.0).clamp(Vector2(-14, -6), Vector2(14, 8))


func _make_face(look: int, seconds: float) -> void:
	_look = look
	_look_for = seconds


func pain(amount: int, from := Vector3.INF) -> void:
	_make_face(PAIN, 0.55)
	if from.is_finite():
		_blows.append([from, 1.0])
		if _blows.size() > 5:
			_blows.pop_front()
	_pain = clampf(_pain + 0.2 + amount * 0.02, 0.0, 1.0)


func tick(dt: float) -> void:
	k = clampi(int(size.x / WIDTH), 1, maxi(1, roundi(size.y / 250.0)))
	_pain = maxf(0.0, _pain - dt * 1.6)
	_message_for -= dt
	_met_for -= dt
	_look_for -= dt
	if battle.arsenal.weapons.size() > _had:
		_had = battle.arsenal.weapons.size()
		_make_face(GRIN, 1.6)
	if _look_for <= 0.0:
		if _look == PAIN and not _blows.is_empty():  # then to where it came from
			var d: Vector3 = _blows[-1][0] - player.pos
			var side := wrapf(Vector2(d.x, d.z).angle() - player.angle, -PI, PI)
			_make_face(AHEAD if absf(side) < 0.4 else (RIGHT if side > 0.0 else LEFT), 0.8)
		else:
			_make_face([AHEAD, AHEAD, LEFT, RIGHT][randi() % 4], randf_range(0.6, 1.8))
	_lag *= exp(-10.0 * dt)
	for b: Array in _blows:
		b[1] -= dt * 1.1
	_blows = _blows.filter(func(b: Array) -> bool: return b[1] > 0.0)
	_beat += dt * lerpf(2.6, 0.85, player.hp / 100.0)
	queue_redraw()


func _draw() -> void:
	if not player:
		return
	var top := size.y - PANEL * k
	if battle.finished:
		_draw_results()
		return
	_draw_gun(top)
	if player.alive:
		var c := Vector2(size.x / 2, size.y / 2).floor()
		for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			for i: int in [3, 4]:
				draw_rect(Rect2(c + d * i * k - Vector2(k, k) * 0.5, Vector2(k, k)), Color(1, 0.93, 0.75, 0.9))
		_draw_met(c)
		_draw_edge(top)
	if _pain > 0.0:
		draw_rect(Rect2(0, 0, size.x, top), Color(0.75, 0.05, 0.02, _pain * 0.42))
	if player.alive:
		_draw_blows(Vector2(size.x / 2, size.y / 2).floor())
	_draw_panel(top)
	if _boss_shown():
		_draw_boss()
	if battle.waves and battle.waves.no > 0 and not _boss_shown():
		_text("ВОЛНА %d   ОСТАЛОСЬ %d" % [battle.waves.no, battle.waves.left()], Vector2(size.x / 2, 6 * k), 1, INK, 0)
	if _message_for > 0.0:
		_text(_message, Vector2(size.x / 2, (34 if _boss_shown() else 16) * k), 1, Color(1, 0.86, 0.55, minf(1.0, _message_for * 2.0)), 0)
	if not player.alive:
		draw_rect(Rect2(0, 0, size.x, top), Color(0.2, 0.0, 0.0, 0.45))
		_text("СИГНАЛ ПОТЕРЯН", Vector2(size.x / 2, size.y * 0.36), 2, Color("ff4a2a"), 0)
		if battle.waves:
			var n := battle.waves.no
			_text("ВОЛНА %d, %s" % [n, "ЭТО РЕКОРД!" if n > best else "РЕКОРД %d" % best], Vector2(size.x / 2, size.y * 0.36 + 44 * k), 1, Color("f0b64a"), 0)
		_text("нажми, чтобы начать заново" if battle.reached.is_empty() else "нажми, чтобы вернуться к бою", Vector2(size.x / 2, size.y * 0.36 + 26 * k), 1, INK, 0)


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
	if player.hp >= 30.0:
		return
	var a := (1.0 - player.hp / 30.0) * 0.16 + 0.05 + 0.05 * sin(_beat * TAU)
	for i in 6:
		var w := (6 - i) * 7.0 * k
		draw_rect(Rect2(0, 0, w, top), Color(0.7, 0.02, 0.0, a))
		draw_rect(Rect2(size.x - w, 0, w, top), Color(0.7, 0.02, 0.0, a))


func _draw_gun(top: float) -> void:
	if not player.alive:
		return
	var weapon := battle.arsenal.current
	var view := battle.view
	if not _guns.has(weapon.id):
		_guns[weapon.id] = load("res://assets/weapons/%s.png" % weapon.id)
	var gun: Texture2D = _guns[weapon.id]
	var f := weapon.frame()
	var w := gun.get_width() / weapon.frames()
	var h := gun.get_height()
	var above := maxi(0, h - GUN_ROWS)  # room for the flash, over the crosshair
	var room := top - size.y / 2 - 3 * k  # from the crosshair down to the panel; the flash may reach over the crosshair
	var zoom := maxf(1.0, roundf(room / (h - above) + (0.35 if size.x > size.y else 0.0)))  # rather a little cut off below than small
	var at := Vector2(size.x / 2 - w * zoom / 2, maxf(size.y / 2 + 3 * k - 14 * zoom, top - (h - above) * zoom) - above * zoom)
	var push := battle.arsenal.thrust()  # a blow: the gun comes up big and to the left
	at -= Vector2(w * 0.4, h * 0.34) * push * zoom
	zoom *= 1.0 + 0.34 * push
	var lag := Vector2(_lag.x, maxf(_lag.y, 0.0))
	at += (player.sway() + lag) * 1.5 * zoom + Vector2(0, battle.arsenal.lowered() * h * zoom + player.recoil * 180.0 * zoom)
	var l := view.light_at(player.pos)
	l = l.lerp(Color(l.v, l.v, l.v), 0.6)  # only a hint of the room's colour
	var m := view.muzzle()
	var tint := Color(clampf(l.r + m, 0.3, 1.0), clampf(l.g + m * 0.85, 0.3, 1.0), clampf(l.b + m * 0.6, 0.3, 1.0))
	var shown := minf(h, (top - at.y) / zoom)  # the part behind the panel is cut off
	if shown > 0.0:
		draw_texture_rect_region(gun, Rect2(at.round(), Vector2(w, shown) * zoom), Rect2(f * w, 0, w, shown), tint)


## The mark for a level, S to D.
static func rank(kills: float, secrets: float, quick: bool) -> String:
	var points := kills * 50.0 + secrets * 30.0 + (20.0 if quick else 0.0)
	return "S" if points > 99.0 else ("A" if points >= 80.0 else ("B" if points >= 60.0 else ("C" if points >= 35.0 else "D")))


func _clock(t: int) -> String:
	return "%d:%02d" % [t / 60, t % 60]


func _draw_results() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.01, 0.02, 0.02, 0.8))
	var y := size.y * 0.14
	var last := level_no + 1 >= levels
	_text("ЯДРО ПОГАШЕНО" if last else "СЕКТОР ЗАЧИЩЕН", Vector2(size.x / 2, y), 2, Color("7dffb0"), 0)
	if last:
		for line: String in ["Сектор Ноль замолчал.", "Клеть везёт тебя наверх, к свету."]:
			y += 14 * k
			_text(line, Vector2(size.x / 2, y + 10 * k), 1, INK, 0)
	else:
		_text("УРОВЕНЬ %d ИЗ %d" % [level_no + 1, levels], Vector2(size.x / 2, y + 22 * k), 1, INK, 0)
		y += 18 * k
		for line: String in battle.level.after:
			y += 12 * k
			_text(line, Vector2(size.x / 2, y + 8 * k), 1, Color("d8b48a"), 0)
	var t := int(battle.time)
	var rows := [["ПРОТИВНИКИ", "%d/%d" % [battle.kills, battle.enemies.size()]],
			["СЕКРЕТЫ", "%d/%d" % [battle.secrets, battle.all_secrets]], ["ВРЕМЯ", _clock(t) + ("  РЕКОРД" if record == 0 or t < record else "  ЛУЧШЕЕ " + _clock(record))],
			["СЛОЖНОСТЬ", Battle.SKILLS[battle.skill]],
			["РАНГ", rank(float(battle.kills) / maxi(1, battle.enemies.size()), float(battle.secrets) / maxi(1, battle.all_secrets), t <= battle.level.par)]]
	for i in rows.size():
		y += (18 if last else 16) * k
		_text(rows[i][0], Vector2(size.x / 2 - 96 * k, y + 14 * k), 1, INK, 1)
		_text(rows[i][1], Vector2(size.x / 2 + 20 * k, y + 14 * k), 1, Color("f0b64a"), 1)
	_text("нажми, чтобы вернуться в меню" if last else "нажми, чтобы идти дальше", Vector2(size.x / 2, y + 34 * k), 1, INK, 0)


func _boss_shown() -> bool:
	return battle.boss != null and battle.boss.awake()


func _draw_boss() -> void:
	var w := 200.0 * k
	var at := Vector2(size.x / 2 - w / 2, 18 * k)
	_text("СТРАЖ ЯДРА", Vector2(size.x / 2, 6 * k), 1, Color("ffd27a"), 0)
	draw_rect(Rect2(at - Vector2(k, k), Vector2(w + 2 * k, 8 * k)), EDGE)
	draw_rect(Rect2(at, Vector2(w, 6 * k)), DARK)
	var left := battle.boss.hp / battle.boss.full
	draw_rect(Rect2(at, Vector2(roundf(w * left / k) * k, 6 * k)), Color("d8341c"))
	draw_rect(Rect2(at, Vector2(roundf(w * left / k) * k, 2 * k)), Color("ff7a4a"))
	for s in Boss.STAGES:
		draw_rect(Rect2(at + Vector2(w * s, 0), Vector2(k, 6 * k)), DARK)


func _draw_panel(top: float) -> void:
	var mid := roundf(size.x / 2)
	var side := Vector2(32, PANEL) * k
	var x := mid - 160 * k
	while x > 0.0:
		x -= side.x
		draw_texture_rect(PLATE_SIDE, Rect2(Vector2(x, top), side), false)
	x = mid + 160 * k
	while x < size.x:
		draw_texture_rect(PLATE_SIDE, Rect2(Vector2(x, top), side), false)
		x += side.x
	draw_texture_rect(PLATE, Rect2(mid - 160 * k, top, 320 * k, PANEL * k), false)
	var low := player.hp < 30.0
	var health := RED if low else (AMBER if player.hp < 60.0 else Color("8fe06a"))
	_heart(Rect2(mid - 154 * k, top + 16 * k, 64 * k, 18 * k), Color(health, 0.42))
	_number(ceili(player.hp), "ЗДОРОВЬЕ", mid - 122 * k, top, health)
	_number(ceili(player.armor), "БРОНЯ", mid - 56 * k, top, Color("62c8da") if player.armor > 0.0 else Color("37474b"))
	_bar(mid - 82 * k, top, player.armor / 100.0, Color("62c8da"))
	_draw_face(Rect2(mid - 23 * k, top + 3 * k, 46 * k, 34 * k))
	var a := battle.arsenal
	var w := a.current
	if w.ammo == "":  # the sidearm never runs dry
		_text(AMMO_NAMES[""], Vector2(mid + 56 * k, top + 6 * k), 1, DIM, 0)
		for off: float in [-5.5, 5.5]:
			draw_arc(Vector2(mid + (56 + off) * k, top + 24 * k), 5 * k, 0, TAU, 16, AMBER, 2 * k)
	else:
		var left := a.left(w)
		_number(left, AMMO_NAMES[w.ammo], mid + 56 * k, top, RED if left < w.cost * (3 if w.lobs else 5) else AMBER)
	draw_texture_rect_region(ICONS, Rect2(mid + 90 * k, top + 5 * k, 64 * k, 20 * k), Rect2((w.slot - 1) * 128, 0, 128, 40))
	for slot in range(1, 6):  # the numbers of the weapons: lit, ready, empty, not found
		var at := Vector2(mid + (90 + (slot - 1) * 13) * k, top + 26 * k)
		var own: Array = a.weapons.filter(func(o: Weapon) -> bool: return o.slot == slot)
		var color := Color("2c3437")
		if own:
			var o: Weapon = own[0]
			color = DARK if o == w else (INK if o.ammo == "" or a.left(o) >= o.cost else Color("8a3a28"))
			draw_rect(Rect2(at, Vector2(12, 10) * k), AMBER if o == w else Color("262e32"))
		draw_string(FONT, (at + Vector2(2, 9.5) * k).round(), str(slot), HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, color)
	for i in a.keys.size():
		_draw_key(Vector2(mid + (142 - i * 16) * k, top - 21 * k), KEY_COLORS[a.keys[i]])


## A big number in the middle of its box, its name above.
func _number(n: int, what: String, x: float, top: float, color: Color) -> void:
	_text(what, Vector2(x, top + 6 * k), 1, DIM, 0)
	_text(str(n), Vector2(x + k, top + 17 * k), 2, color, 0)


func _bar(x: float, top: float, part: float, color: Color) -> void:
	for i in 10:
		draw_rect(Rect2(x + i * 5.3 * k, top + 35 * k, 4 * k, k), color if part * 10.0 > i else Color("1c2427"))


func _draw_face(at: Rect2) -> void:
	var stage := clampi(int((100.0 - player.hp) / 20.0), 0, 4) if player.alive else 5
	var look := _look if player.alive else AHEAD
	draw_rect(at, [Color("16302c"), Color("22301c"), Color("3a3012"), Color("44200e"), Color("4c100c"), Color("1a0c0c")][stage])  # greener or redder, as he feels
	if _look == PAIN and player.alive:
		draw_rect(at, Color(0.6, 0.06, 0.02, 0.5 * minf(1.0, _look_for * 3.0)))
	draw_texture_rect_region(FACE, at, Rect2(look * 92, stage * 68, 92, 68))


## A card that was found, in a clip above the panel.
func _draw_key(at: Vector2, color: Color) -> void:
	draw_rect(Rect2(at, Vector2(13, 21) * k), DARK)
	draw_rect(Rect2(at + Vector2(k, k), Vector2(11, 20) * k), EDGE)
	draw_rect(Rect2(at + Vector2(2, 2) * k, Vector2(9, 15) * k), Color("9fabaf"))
	draw_rect(Rect2(at + Vector2(3, 3) * k, Vector2(7, 6) * k), color)
	draw_rect(Rect2(at + Vector2(3, 3) * k, Vector2(7, 1) * k), color.lightened(0.5))
	for i in 3:
		draw_rect(Rect2(at + Vector2(3, 11 + i * 2) * k, Vector2([7, 5, 6][i], 1) * k), Color("3a4549"))


## The heartbeat: quicker and redder as the health goes down.
func _heart(r: Rect2, color: Color) -> void:
	var n := int(r.size.x / k)
	var head := fposmod(_beat * 30.0, float(n))
	for i in n:
		var phase := fposmod(float(i) / 26.0, 1.0)
		var v := 0.0
		if player.alive:
			if phase > 0.4 and phase < 0.48:
				v = (phase - 0.4) / 0.08
			elif phase >= 0.48 and phase < 0.6:
				v = 1.0 - (phase - 0.48) / 0.12 * 1.6
			elif phase >= 0.6 and phase < 0.68:
				v = -0.6 + (phase - 0.6) / 0.08 * 0.6
		var age := fposmod(head - i, float(n)) / n
		var y := r.position.y + r.size.y * 0.55 - v * r.size.y * 0.45
		draw_rect(Rect2(r.position.x + i * k, roundf(y / k) * k, k, k), Color(color, color.a * maxf(0.1, 1.0 - age * 1.15)))


## `side`: 1 starts at `at`, 0 is centred on it.
func _text(text: String, at: Vector2, zoom: int, color: Color, side: int) -> void:
	var px := 8 * zoom * k
	if side == 0:
		at.x -= FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2
	at = at.round() + Vector2(0, px)
	draw_string(FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.8))
	draw_string(FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)
