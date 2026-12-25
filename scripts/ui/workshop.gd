class_name Workshop
extends Control
## The menu of the workbench at the start of a level: the weapons as bodies one can turn round, the parts that change them
## (all of them can be had, one is on), and their tuning, paid with scrap. A click chooses, only the button buys. The game
## stands still meanwhile.

signal closed
signal built(text: String)

const WIDE := 440.0
const TALL := 234.0
const LIST := 80.0  # the weapons
const SHOW := Rect2(84, 25, 184, 104)  # the one that is chosen
const MODS := Rect2(84, 134, 184, 23)  # under it its parts, one below the other
const TUNE := Rect2(273, 25, 162, 33)  # at the right its tuning
const TELL := Rect2(273, 160, 162, 43)  # and what the chosen line does
const INK := Color("e0b070")
const HOT := Color("fff0b8")
const DIM := Color("6e5a42")

var _b: Battle
var _gun := 0
var _at := 0  # the chosen line; after the last one the button that begins the level
var _over := Rect2()  # what is under the mouse, only outlined
var _t := 0.0
var _said := ""
var _good := false
var _view := GunView.new()
var _drags := false
var _spin := -1.0  # for pictures: it stands so


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false
	add_child(_view)


func open(b: Battle) -> void:
	_b = b
	_gun = b.arsenal.weapons.find(b.arsenal.current)
	_at = 0
	_t = 0.0
	_said = ""
	_over = Rect2()
	visible = true
	queue_redraw()


func close() -> void:
	visible = false
	_drags = false
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	closed.emit()


## Whether anything can be had for what the player brought.
static func worth_a_look(b: Battle) -> bool:
	for w: Weapon in b.arsenal.weapons:
		if b.arsenal.lacks(w) > 0 and (b.arsenal.parts > 0 or b.arsenal.scrap >= int(Config.shop()["part"])):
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


## The lines one can choose: the ways to tune it, then its parts ("part1" the first): one from the secrets costs nothing,
## else it is paid with scrap; those one has are put on and taken off.
func rows() -> Array:
	var out: Array = (Config.shop()["weapons"][gun().id] as Array).duplicate()
	for n in gun().up.size():
		out.append("part%d" % (n + 1))
	return out


static func part_of(kind: String) -> int:
	return int(kind.trim_prefix("part")) if kind.begins_with("part") else 0


func price(kind: String) -> int:
	if part_of(kind) > 0:
		return 0 if _b.arsenal.owns(gun().id, part_of(kind)) or _b.arsenal.parts > 0 else int(Config.shop()["part"])
	var n := _b.arsenal.level_of(gun().id, kind)
	return int(_prices()[n]) if n < _prices().size() else 0


## Why it can't be built now, or "".
func refuses(kind: String) -> String:
	if part_of(kind) > 0:
		return "НЕ ХВАТАЕТ ЛОМА, ИЩИ ТАЙНИКИ" if _b.arsenal.scrap < price(kind) else ""
	if price(kind) == 0:
		return "ЛУЧШЕ УЖЕ НЕ СДЕЛАТЬ"
	return "НЕ ХВАТАЕТ ЛОМА" if _b.arsenal.scrap < price(kind) else ""


func build(kind: String) -> bool:
	_said = refuses(kind)
	_good = _said == ""
	if not _good:
		return false
	var a := _b.arsenal
	var part := part_of(kind)
	if part > 0 and a.owns(gun().id, part):
		a.rebuild(gun().id, 0 if gun().parts == part else part)
		_said = "%s: %s" % [gun().up[part - 1]["title"], "СТОИТ" if gun().parts == part else "СНЯТ"]
	elif part > 0:
		a.scrap -= price(kind)
		a.parts = maxi(0, a.parts - 1)
		a.own(gun().id, part)
		a.rebuild(gun().id, part)
		_said = gun().up[part - 1]["name"]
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
	if e is InputEventMouseMotion or e is InputEventScreenDrag:
		if _drags:
			_view.grab(e.relative / (_k() / 2.0))
		elif e is InputEventMouseMotion:
			_over = _under(_local(e.position))
			queue_redraw()
		return
	if (e is InputEventMouseButton or e is InputEventScreenTouch) and not e.is_pressed():
		_drags = false
	if not e.is_pressed() or _t < 0.25:
		return
	var n := rows().size() + 1
	if e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				var up: bool = e.button_index == MOUSE_BUTTON_WHEEL_UP
				if SHOW.has_point(_local(e.position)):
					_view.closer(1.12 if up else 1.0 / 1.12)
				else:
					_turn(-1 if up else 1)
			MOUSE_BUTTON_LEFT:
				_drags = SHOW.has_point(_local(e.position))
				_click(_local(e.position))
	elif e is InputEventScreenTouch:
		_drags = SHOW.has_point(_local(e.position))
		_click(_local(e.position))
	elif e is InputEventKey and Keys.meaning(Keys.pressed(e)) == "use":  # as it was opened
		close()
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_UP, KEY_W:
				_at = posmod(_at - 1, n)
				_said = ""
			KEY_DOWN, KEY_S:
				_at = posmod(_at + 1, n)
				_said = ""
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


func _local(at: Vector2) -> Vector2:
	return (at - _box().position) / _k()


## Where a line stands: the tuning at the right, the parts under the weapon.
func _place(i: int) -> Rect2:
	var kind: String = rows()[i]
	var one := MODS if part_of(kind) > 0 else TUNE
	return Rect2(one.position + Vector2(0, one.size.y * (part_of(kind) - 1 if part_of(kind) > 0 else i)), one.size - Vector2(0, 2))


func _weapon(i: int) -> Rect2:
	return Rect2(5, 26.0 + i * 27.0, LIST - 9, 24)


## The place of what can be clicked at `p`, or nothing.
func _under(p: Vector2) -> Rect2:
	var places: Array[Rect2] = [_buy(), _button()]
	for i in _b.arsenal.weapons.size():
		places.append(_weapon(i))
	for i in rows().size():
		places.append(_place(i))
	for r in places:
		if r.has_point(p):
			return r
	return Rect2()


## A weapon or a line is chosen, the two buttons do something.
func _click(p: Vector2) -> void:
	if _buy().has_point(p):
		if _at < rows().size():
			build(rows()[_at])
	elif _button().has_point(p):
		close()
	else:
		for i in _b.arsenal.weapons.size():
			if _weapon(i).has_point(p) and i != _gun:
				_turn(i - _gun)
				return
		for i in rows().size():
			if _place(i).has_point(p):
				_at = i
				_said = ""


func _buy() -> Rect2:
	return Rect2(192, TALL - 23, 150, 17)


## What the button that buys says, and whether it does anything.
func offer() -> Array:
	if _at >= rows().size():
		return ["ВЫБЕРИ УЛУЧШЕНИЕ", false]
	var kind: String = rows()[_at]
	var part := part_of(kind)
	if part > 0 and _b.arsenal.owns(gun().id, part):
		return ["СНЯТЬ" if gun().parts == part else "ПОСТАВИТЬ", true]
	if part > 0 and _b.arsenal.parts > 0:
		return ["ПОСТАВИТЬ ДЕТАЛЬ", true]
	if price(kind) == 0:
		return ["ПРЕДЕЛ", false]
	if _b.arsenal.scrap < price(kind):
		return ["НЕ ХВАТАЕТ %d" % (price(kind) - _b.arsenal.scrap), false]
	return ["КУПИТЬ ЗА %d" % price(kind), true]


func _button() -> Rect2:
	return Rect2(WIDE - 93, TALL - 23, 88, 17)


func _process(dt: float) -> void:
	if visible:
		_t += dt
		if _spin >= 0.0:
			_view.turn = _spin
		var all := rows()
		var wanted := part_of(all[_at]) if _at < all.size() else 0  # a part is shown before it is bought
		_view.show_gun(gun().id, wanted if wanted > 0 else gun().parts)
		_view.tick(dt)
		queue_redraw()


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
	if _b.arsenal.parts > 0:
		_say("ДЕТАЛЕЙ %d" % _b.arsenal.parts, SHOW.end.x, 6, Color("9fe06a"), true)
	_say("ЛОМ %d" % _b.arsenal.scrap, WIDE - 12, 6, Color("ffb84a"), true)
	for i in _b.arsenal.weapons.size():
		var w: Weapon = _b.arsenal.weapons[i]
		var y := 26.0 + i * 27.0
		_plate(Rect2(5, y, LIST - 9, 24), Color("7a4c12") if i == _gun else Color("24180a"))
		draw_texture_rect_region(Hud.ICONS, Rect2(box.position + Vector2(13, y + 2) * k, Vector2(62, 20) * k), Rect2((w.slot - 1) * 192, 0, 192, 60), Color.WHITE if i == _gun else Color(0.62, 0.58, 0.52))
		_say(str(w.slot), 8, y + 14, HOT if i == _gun else DIM)
	_draw_gun()
	var all := rows()
	for i in all.size():
		if part_of(all[i]) > 0:
			_draw_part(all[i], _place(i), i == _at)
		else:
			_draw_tuning(all[i], _place(i), i == _at)
	if _at < all.size():
		_plate(TELL, Color("0d0a05"))
		var part := part_of(all[_at])
		var tells: String = gun().up[part - 1]["says"] if part > 0 else Config.shop()["kinds"][all[_at]]["says"]
		if _said != "":  # what has just been done
			tells = _said
		draw_multiline_string(Hud.FONT, box.position + (TELL.position + Vector2(6, 14)) * k, tells, HORIZONTAL_ALIGNMENT_LEFT, (TELL.size.x - 10) * k, 8 * k, 3, Color("c8ab7c") if _said == "" else (Color("9fe06a") if _good else Color("ff8a4a")))
	var go := _button()
	_plate(go, Color("7a4c12") if _at >= all.size() else Color("3a260c"))
	_say("В БОЙ", go.position.x + 24, go.position.y + 5, HOT if _at >= all.size() else INK)
	var buy := _buy()
	var what := offer()
	_plate(buy, Color("2f5a1c") if what[1] else Color("21190f"))
	_say(what[0], buy.get_center().x - 4.0 * String(what[0]).length(), buy.position.y + 5, Color("d8ffb0") if what[1] else DIM)
	_say("ТЯНИ МЫШКОЙ: ПОВЕРНУТЬ", 8, TALL - 18, Color("8a7a62"))
	if _over.has_area():
		draw_rect(Rect2(box.position + _over.position * k, _over.size * k).grow(-0.5 * k), Color("e0b070", 0.7), false, k)


func _draw_gun() -> void:
	var k := _k()
	var at := _box().position
	_plate(SHOW, Color("3b2a12"))
	_plate(SHOW.grow(-1), Color("0f1214"))
	for i in range(1, 12):
		_plate(Rect2(SHOW.position + Vector2(i * 16 - 4, 1), Vector2(1, SHOW.size.y - 2)), Color("171c1f"))
	for i in range(1, 7):
		_plate(Rect2(SHOW.position + Vector2(1, i * 16 - 4), Vector2(SHOW.size.x - 2, 1)), Color("171c1f"))
	draw_texture_rect(_view.get_texture(), Rect2(at + SHOW.position * k, SHOW.size * k), false)
	_say(gun().title, SHOW.position.x + 5, SHOW.position.y + 5, HOT)


func _draw_part(kind: String, r: Rect2, on: bool) -> void:
	var part := part_of(kind)
	var own := _b.arsenal.owns(gun().id, part)
	var stands := gun().parts == part
	var can := refuses(kind) == ""
	_plate(r, (Color("5e3a0e") if can else Color("3a1c12")) if on else (Color("2c3a1c") if stands else Color("24180a")))
	_plate(Rect2(r.position + Vector2(5, 7), Vector2(7, 7)), Color("0b0d0f"))
	if own:
		_plate(Rect2(r.position + Vector2(6, 8), Vector2(5, 5)), Color("9fe06a") if stands else Color("5c5138"))
	_say(gun().up[part - 1]["title"], r.position.x + 17, r.position.y + 7, HOT if on else (INK if can or own else DIM))
	_say("СТОИТ" if stands else ("ЕСТЬ" if own else ("ДЕТАЛЬ" if _b.arsenal.parts > 0 else str(price(kind)))), r.end.x - 5, r.position.y + 7,
			Color("9fe06a") if stands or (not own and _b.arsenal.parts > 0) else (HOT if on else (INK if can else DIM)), true)


func _draw_tuning(kind: String, r: Rect2, on: bool) -> void:
	var can := refuses(kind) == ""
	var n := _b.arsenal.level_of(gun().id, kind)
	var last := n >= _prices().size()
	_plate(r, (Color("5e3a0e") if can else Color("3a1c12")) if on else Color("24180a"))
	var color := HOT if on else (INK if can else DIM)
	_say(Config.shop()["kinds"][kind]["title"], r.position.x + 6, r.position.y + 5, color)
	_say("ПРЕДЕЛ" if last else str(price(kind)), r.end.x - 5, r.position.y + 5, color, true)
	for s in _prices().size():
		_plate(Rect2(r.position + Vector2(6 + s * 13, 19), Vector2(11, 6)), Color("0b0d0f"))
		_plate(Rect2(r.position + Vector2(7 + s * 13, 20), Vector2(9, 4)), Color("ffb84a") if s < n else (Color("7dffb0", 0.55) if s == n and on and can else Color("33291a")))
	_say(change(kind, n) if last else "%s > %s" % [change(kind, n), change(kind, n + 1)], r.end.x - 5, r.position.y + 18, Color("9fe06a") if can or last else DIM, true)
