class_name Tester
extends Control
## A panel to try the game: every level at once, and help on the way. Only with --test (TEST.bat), F10 opens it.
## What is played so has its own saves, see Main._ready().

signal closed
signal chosen(what: String)

const NAMES := ["ДОКИ", "ЛАБОРАТОРИЯ", "ПЛАТО", "КУЗНЯ", "СОБОР", "ЛЕДЯНАЯ ШАХТА", "АД"]
const ARENAS := ["АРЕНА", "АРЕНА ВО ЛЬДУ", "АРЕНА ПЛОТИ"]
const SKILLS := ["НОВИЧОК", "БОЕЦ", "ВЕТЕРАН"]
const SWITCHES := [["god", "БЕССМЕРТИЕ"], ["ammo", "БЕСКОНЕЧНЫЕ ПАТРОНЫ"]]
const DEEDS := [["guns", "ВСЁ ОРУЖИЕ"], ["keys", "ВСЕ КАРТЫ"], ["heal", "ВЫЛЕЧИТЬ, БРОНЯ 100"], ["mark", "К СЛЕДУЮЩЕЙ ТОЧКЕ СОХРАНЕНИЯ"], ["boss", "К БОССУ"], ["clear", "УБРАТЬ ВРАГОВ, КРОМЕ БОССА"]]
const ROW := 11.0
## What one usually has by then.
const GUNS := [[], ["shotgun", "rifle", "lance"], ["shotgun", "rifle", "lance", "launcher"]]
const AMMO := {"shells": 40, "bullets": 160, "cells": 50, "grenades": 8, "fuel": 60}

var on := {"god": false, "ammo": false}
var skill := 1
var _b: Battle
var _at := 0
var _said := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open(b: Battle, how_hard: int) -> void:
	_b = b
	skill = how_hard
	_said = ""
	visible = true
	queue_redraw()


func close() -> void:
	visible = false
	closed.emit()


## [what it does, what it says, its value]
func rows() -> Array:
	var all := []
	for i in NAMES.size():
		all.append(["level%d" % i, "%d  %s" % [i + 1, NAMES[i]], ""])
	for i in ARENAS.size():
		all.append(["arena%d" % i, "   " + ARENAS[i], ""])
	all.append(["skill", "СЛОЖНОСТЬ", SKILLS[skill]])
	for s: Array in SWITCHES:
		all.append([s[0], s[1], "ВКЛ" if on[s[0]] else "ВЫКЛ"])
	for d: Array in DEEDS:
		all.append([d[0], d[1], ""])
	return all


## What stays on while one plays.
func tick(b: Battle) -> void:
	b.player.immortal = on["god"]
	if on["ammo"]:
		for kind: String in b.arsenal.ammo:
			b.arsenal.ammo[kind] = b.arsenal.most(kind)


## At the start of a level: as if one had come all the way.
static func equip(b: Battle, no: int) -> void:
	if no == 0:
		return
	for id: String in GUNS[mini(no, 2)]:
		b.arsenal.take_weapon(id)
	for kind: String in AMMO:
		b.arsenal.ammo[kind] = AMMO[kind] if b.arsenal.weapons.any(func(w: Weapon) -> bool: return w.ammo == kind) else 0
	b.arsenal.hold("shotgun")
	b.player.armor = 30.0
	b.player.cyrite.open = no > 1  # he had the syringe in the laboratories


## Does one of the DEEDS; what to say about it.
static func help(b: Battle, what: String) -> String:
	if b.finished or not b.player.alive:
		return "СНАЧАЛА НАЧНИ УРОВЕНЬ"
	match what:
		"guns":
			for id: String in Config.shop()["weapons"]:
				b.arsenal.take_weapon(id)
			for kind: String in b.arsenal.ammo:
				b.arsenal.ammo[kind] = b.arsenal.most(kind)
			b.geared.emit()
			return "ВСЁ ОРУЖИЕ У ТЕБЯ"
		"keys":
			for m: Level.Mover in b.level.movers:
				if m.key != "" and not m.key in b.arsenal.keys:
					b.arsenal.keys.append(m.key)
			return "ДВЕРИ С КАРТАМИ ОТКРЫВАЮТСЯ"
		"heal":
			b.player.hp = 100.0
			b.player.armor = 100.0
			return "ЗДОРОВ"
		"mark":
			var marks := b.marks_ahead()
			if marks.is_empty():
				return "ТОЧЕК БОЛЬШЕ НЕТ"
			_put(b, marks[0][0])
			b.player.angle = marks[0][1]
			return "ТЫ У ТОЧКИ СОХРАНЕНИЯ"
		"boss":
			if not b.boss or not b.boss.alive():
				return "ЗДЕСЬ НЕТ БОССА"
			_put(b, b.free_spot(b.boss.position, 7.0, 11.0))
			var way := b.boss.position - b.player.pos
			b.player.angle = atan2(way.z, way.x)
			return "БОСС ПЕРЕД ТОБОЙ"
		"clear":
			var n := 0
			for e in b.enemies:
				if e != b.boss and e.hp > 0.0:
					e.lurks = ""
					e.visible = true
					e.lie_dead(e.position)
					n += 1
			return "УБРАНО ВРАГОВ: %d" % n
	return ""


static func _put(b: Battle, at: Vector3) -> void:
	b.player.pos = at
	b.player.vel = Vector2.ZERO
	b.player.fall = 0.0


func _press(row: int) -> void:
	var what: String = rows()[row][0]
	if what == "skill":
		skill = (skill + 1) % SKILLS.size()
	elif on.has(what):
		on[what] = not on[what]
	elif what.begins_with("level") or what.begins_with("arena"):
		visible = false
		chosen.emit(what)
		return
	else:
		_said = help(_b, what)
	chosen.emit(what)


## A key, the wheel, a click; where the mouse is free it points at a row.
func handle(e: InputEvent) -> void:
	var n := rows().size()
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE:
		var row := _row(e.position)
		if row >= 0:
			_at = row
	elif not e.is_pressed():
		return
	elif e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_at = posmod(_at - 1, n)
			MOUSE_BUTTON_WHEEL_DOWN:
				_at = posmod(_at + 1, n)
			MOUSE_BUTTON_LEFT:
				if Input.mouse_mode != Input.MOUSE_MODE_VISIBLE or _row(e.position) >= 0:
					_press(_at)
			MOUSE_BUTTON_RIGHT:
				close()
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_UP, KEY_W:
				_at = posmod(_at - 1, n)
			KEY_DOWN, KEY_S:
				_at = posmod(_at + 1, n)
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_E:
				if not e.echo:
					_press(_at)
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7:
				if not e.echo:
					_press(e.physical_keycode - KEY_1)
			KEY_ESCAPE:
				if not e.echo:
					close()
	queue_redraw()


func _row(at: Vector2) -> int:
	var box := _box()
	var row := floori((at.y - box.position.y - 23 * _k()) / (ROW * _k()))
	return row if box.has_point(at) and row >= 0 and row < rows().size() else -1


func _k() -> int:
	return clampi(int(size.x / Hud.WIDTH), 1, maxi(1, floori(size.y / 260.0)))


func _box() -> Rect2:
	var wide := Vector2(300, 54 + rows().size() * ROW) * _k()
	return Rect2(((size - wide) / 2).round(), wide)


func _say(text: String, at: Vector2, color: Color, right := false) -> void:
	var k := _k()
	if right:
		at.x -= Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k).x
	at += Vector2(0, 8 * k)
	draw_string(Hud.FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, Color(0, 0, 0, 0.8))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, color)


func _draw() -> void:
	var k := _k()
	var box := _box()
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.01, 0.02, 0.7))
	draw_rect(box.grow(3 * k), Color("59646b"))
	draw_rect(box.grow(2 * k), Color("0b0d0f"))
	draw_rect(box, Color("0a1216"))
	draw_rect(Rect2(box.position, Vector2(box.size.x, 18 * k)), Color("123a48"))
	_say("ТЕСТ", box.position + Vector2(12, 5) * k, Color("c8f2ff"))
	_say("F10 ЗАКРЫТЬ", box.position + Vector2(box.size.x / k - 12, 5) * k, Color("7fb4c4"), true)
	var all := rows()
	for i in all.size():
		var y := 23.0 + i * ROW
		if i == _at:
			draw_rect(Rect2(box.position + Vector2(6, y) * k, Vector2(box.size.x - 12 * k, ROW * k)), Color("1d5c70"))
		var color := Color("ffffff") if i == _at else (Color("ffd08a") if i < NAMES.size() + ARENAS.size() else Color("9fc4ce"))
		_say(all[i][1], box.position + Vector2(14, y + 1) * k, color)
		if all[i][2] != "":
			_say(all[i][2], box.position + Vector2(box.size.x / k - 14, y + 1) * k, Color("9fe06a") if all[i][2] == "ВКЛ" else color, true)
	var y := box.size.y / k - 28
	_say(_said, box.position + Vector2(14, y) * k, Color("9fe06a"))
	_say("КОЛЕСО, КЛИК, ЦИФРЫ 1-7 УРОВЕНЬ", box.position + Vector2(14, y + 14) * k, Color("6a8791"))
