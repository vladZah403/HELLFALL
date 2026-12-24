class_name Workshop
extends Control
## The bench at the start of a level: what was collected in the last one goes into the weapons. The game stands still meanwhile.

signal closed
signal built(text: String)

const WIDE := 372.0
const TALL := 214.0
const LEFT := 104.0  # the list of the weapons
const ROW := 30.0
const INK := Color("e0b070")
const HOT := Color("fff0b8")
const DIM := Color("6e5a42")

var _b: Battle
var _gun := 0
var _at := 0  # the row on the right; after the last one the button that begins the level
var _t := 0.0
var _said := ""
var _good := false


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open(b: Battle) -> void:
	_b = b
	_gun = b.arsenal.weapons.find(b.arsenal.current)
	_at = 0
	_t = 0.0
	_said = ""
	visible = true
	queue_redraw()


func close() -> void:
	visible = false
	closed.emit()


## Whether anything can be had for what the player brought.
static func worth_a_look(b: Battle) -> bool:
	for w: Weapon in b.arsenal.weapons:
		if w.parts < w.up.size() and (b.arsenal.parts > 0 or b.arsenal.scrap >= int(Config.shop()["part"])):
			return true
		for kind: String in Config.shop()["weapons"][w.id]:
			var n := b.arsenal.level_of(w.id, kind)
			if n < _prices().size() and b.arsenal.scrap >= int(_prices()[n]):
				return true
	return false


static func _prices() -> Array:
	return Config.shop()["prices"]


func gun() -> Weapon:
	return _b.arsenal.weapons[_gun]


## The rows on the right: the ways to tune it, then its part (the second barrel and so on): one from the secrets costs nothing, else it is paid with scrap.
func rows() -> Array:
	var out: Array = (Config.shop()["weapons"][gun().id] as Array).duplicate()
	if not gun().up.is_empty():
		out.append("part")
	return out


func price(kind: String) -> int:
	if kind == "part":
		return 0 if _b.arsenal.parts > 0 else int(Config.shop()["part"])
	var n := _b.arsenal.level_of(gun().id, kind)
	return int(_prices()[n]) if n < _prices().size() else 0


## Why it can't be built now, or "".
func refuses(kind: String) -> String:
	if kind == "part":
		return "УЖЕ СТОИТ" if gun().parts >= gun().up.size() else ("НЕ ХВАТАЕТ ЛОМА, ИЩИ ТАЙНИКИ" if _b.arsenal.scrap < price(kind) else "")
	if price(kind) == 0:
		return "ЛУЧШЕ УЖЕ НЕ СДЕЛАТЬ"
	return "НЕ ХВАТАЕТ ЛОМА" if _b.arsenal.scrap < price(kind) else ""


func build(kind: String) -> bool:
	_said = refuses(kind)
	_good = _said == ""
	if not _good:
		return false
	var a := _b.arsenal
	if kind == "part":
		a.scrap -= price(kind)
		a.parts = maxi(0, a.parts - 1)
		a.rebuild(gun().id, gun().parts + 1)
		_said = gun().up[gun().parts - 1]["name"]
	else:
		a.scrap -= price(kind)
		a.raise(gun().id, kind)
		_said = "%s: %s, СТУПЕНЬ %d" % [gun().title, Config.shop()["kinds"][kind]["title"], a.level_of(gun().id, kind)]
	built.emit(_said)
	return true


func _press() -> void:
	var all := rows()
	if _at >= all.size():
		close()
	else:
		build(all[_at])


func handle(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		_point(e.position)
		return
	if not e.is_pressed() or _t < 0.25:
		return
	var n := rows().size() + 1
	if e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_turn(-1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_turn(1)
			MOUSE_BUTTON_LEFT:
				if _point(e.position):
					_press()
	elif e is InputEventScreenTouch:
		if _point(e.position):
			_press()
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_UP, KEY_W:
				_at = posmod(_at - 1, n)
			KEY_DOWN, KEY_S:
				_at = posmod(_at + 1, n)
			KEY_LEFT, KEY_A, KEY_Q:
				_turn(-1)
			KEY_RIGHT, KEY_D, KEY_TAB:
				_turn(1)
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
				for i in _b.arsenal.weapons.size():
					if _b.arsenal.weapons[i].slot == e.physical_keycode - KEY_0:
						_turn(i - _gun)
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
				if not e.echo:
					_press()
			KEY_E, KEY_ESCAPE:
				if not e.echo:
					close()
	queue_redraw()


func _turn(by: int) -> void:
	_gun = posmod(_gun + by, _b.arsenal.weapons.size())
	_at = mini(_at, rows().size())
	_said = ""


## Takes what is under the mouse. True: a click there does something on the right side.
func _point(at: Vector2) -> bool:
	var p := (at - _box().position) / _k()
	queue_redraw()
	if Rect2(Vector2.ZERO, Vector2(WIDE, TALL)).has_point(p):
		if p.x < LEFT:
			var i := int((p.y - 26.0) / 27.0)
			if p.y > 26.0 and i < _b.arsenal.weapons.size() and i != _gun:
				_turn(i - _gun)
			return false
		var row := int((p.y - 26.0) / ROW)
		if p.y > 26.0 and row < rows().size():
			_at = row
			return true
		if _button().has_point(p):
			_at = rows().size()
			return true
	return false


func _button() -> Rect2:
	return Rect2(WIDE - 96, TALL - 25, 88, 17)


func _process(dt: float) -> void:
	if visible:
		_t += dt


func _k() -> int:
	return maxi(1, int(minf(size.x / (WIDE + 14.0), size.y / (TALL + 14.0))))


func _box() -> Rect2:
	var wide := Vector2(WIDE, TALL) * _k()
	return Rect2(((size - wide) / 2).round(), wide)


func _say(text: String, x: float, y: float, color: Color, right := false) -> void:
	var k := _k()
	var at := _box().position + Vector2(x, y) * k
	if right:
		at.x -= Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k).x
	at += Vector2(0, 8 * k)
	draw_string(Hud.FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, Color(0, 0, 0, 0.8))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, color)


func _plate(r: Rect2, color: Color) -> void:
	draw_rect(Rect2(_box().position + r.position * _k(), r.size * _k()), color)


## What a step changes, in per cent of how the weapon was made.
static func change(kind: String, n: int) -> String:
	var how: Dictionary = Config.shop()["kinds"][kind]
	var much := (float(how["each"]) * n if how.has("plus") or float(how["each"]) > 0.0 else pow(1.0 + float(how["each"]), n) - 1.0)
	return "%+d%%" % roundi(much * 100.0) if n > 0 else "0%"


func _draw() -> void:
	if not _b:
		return
	var k := _k()
	var box := _box()
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.015, 0.0, 0.78))
	draw_rect(box.grow(4 * k), Color("0b0d0f"))
	draw_rect(box.grow(3 * k), Color("59646b"))
	draw_rect(box.grow(2 * k), Color("22282b"))
	draw_rect(box, Color("140d04"))
	_plate(Rect2(0, 0, WIDE, 20), Color("4a2e0a"))
	_say("МАСТЕРСКАЯ", 12, 6, Color("ffe6b0"))
	_say("ЛОМ %d" % _b.arsenal.scrap, WIDE - 12, 6, Color("ffb84a"), true)
	_plate(Rect2(LEFT - 2, 20, 1, TALL - 20), Color("4a2e0a"))
	for i in _b.arsenal.weapons.size():
		var w: Weapon = _b.arsenal.weapons[i]
		var y := 26.0 + i * 27.0
		_plate(Rect2(5, y, LEFT - 13, 24), Color("7a4c12") if i == _gun else Color("24180a"))
		draw_texture_rect_region(Hud.ICONS, Rect2(box.position + Vector2(18, y + 2) * k, Vector2(64, 20) * k), Rect2((w.slot - 1) * 192, 0, 192, 60), Color.WHITE if i == _gun else Color(0.62, 0.58, 0.52))
		_say(str(w.slot), 8, y + 8, HOT if i == _gun else DIM)
	var all := rows()
	for i in all.size():
		var kind: String = all[i]
		var y := 26.0 + i * ROW
		var can := refuses(kind) == ""
		var on := i == _at
		if on:
			_plate(Rect2(LEFT + 3, y, WIDE - LEFT - 9, ROW - 3), Color("5e3a0e") if can else Color("3a1c12"))
		var color := HOT if on else (INK if can else DIM)
		if kind == "part":
			var stands := gun().parts >= gun().up.size()
			_say("ДЕТАЛЬ" if _b.arsenal.parts <= 0 or stands else "ДЕТАЛЬ ИЗ ТАЙНИКА", LEFT + 10, y + 3, color)
			_say(gun().up[0]["name"], LEFT + 10, y + 15, Color("a08a68"))
			_say("СТОИТ" if stands else ("ЕСТЬ %d" % _b.arsenal.parts if _b.arsenal.parts > 0 else str(price(kind))), WIDE - 12, y + 3, color, true)
			continue
		var how: Dictionary = Config.shop()["kinds"][kind]
		var n := _b.arsenal.level_of(gun().id, kind)
		_say(how["title"], LEFT + 10, y + 3, color)
		_say(how["says"], LEFT + 10, y + 15, Color("a08a68"))
		for s in _prices().size():
			_plate(Rect2(LEFT + 106 + s * 13, y + 4, 11, 6), Color("0b0d0f"))
			_plate(Rect2(LEFT + 107 + s * 13, y + 5, 9, 4), Color("ffb84a") if s < n else (Color("7dffb0", 0.55) if s == n and on and can else Color("33291a")))
		if n < _prices().size():
			_say(str(price(kind)), WIDE - 12, y + 3, color, true)
			_say("%s > %s" % [change(kind, n), change(kind, n + 1)], WIDE - 12, y + 15, Color("9fe06a") if can else DIM, true)
		else:
			_say("ПРЕДЕЛ", WIDE - 12, y + 3, color, true)
			_say(change(kind, n), WIDE - 12, y + 15, Color("9fe06a"), true)
	var go := _button()
	_plate(go, Color("7a4c12") if _at >= all.size() else Color("3a260c"))
	_say("В БОЙ", go.position.x + 24, go.position.y + 5, HOT if _at >= all.size() else INK)
	if _said != "":
		_say(_said, LEFT + 8, TALL - 38, Color("9fe06a") if _good else Color("ff8a4a"))
	_say("КЛИК: ПОСТАВИТЬ", LEFT + 8, TALL - 20, Color("8a7a62"))
