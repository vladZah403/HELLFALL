class_name Shop
extends Control
## The terminal of the arena, between two waves: what one may buy there. The game stands still meanwhile.

signal closed
signal bought(text: String)

const GOODS := [  # [what, name, price]
	["medkit", "АПТЕЧКА  +35", 30], ["armor", "БРОНЯ  +50", 40], ["ammo", "ПАТРОНЫ КО ВСЕМУ", 45], ["part", "ДЕТАЛЬ ДЛЯ ОРУЖИЯ", 140],
	["gun_shotgun", "ДРОБОВИК", 60], ["gun_rifle", "АВТОМАТ", 120], ["gun_lance", "РАЗРЯДНИК", 180], ["gun_launcher", "ГРАНАТОМЁТ", 240], ["gun_burner", "ОГНЕМЁТ", 260],
	["rage", "ЯРОСТЬ", 90], ["double", "ДВОЙНОЙ УРОН", 110],
]
const ROW := 15.0

var _b: Battle
var _at := 0
var _t := 0.0
var _said := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open(b: Battle) -> void:
	_b = b
	_at = 0
	_t = 0.0
	_said = ""
	visible = true


func close() -> void:
	visible = false
	closed.emit()


## The goods, without the weapons one has already; the last row begins the next wave.
func rows() -> Array:
	return GOODS.filter(func(g: Array) -> bool: return not (str(g[0]).begins_with("gun_") and _b.arsenal.has(str(g[0]).trim_prefix("gun_")))) + [["next", "НАЧАТЬ ВОЛНУ", 0]]


## Why it is not sold now, or "".
func refuses(what: String, price: int) -> String:
	if price > _b.money:
		return "НЕ ХВАТАЕТ КРЕДИТОВ"
	match what:
		"medkit":
			return "ЗДОРОВЬЕ УЖЕ ПОЛНОЕ" if _b.player.hp >= 100.0 else ""
		"armor":
			return "БРОНЯ УЖЕ ПОЛНАЯ" if _b.player.armor >= 100.0 else ""
		"ammo":
			return "" if _b.arsenal.weapons.any(func(w: Weapon) -> bool: return w.ammo != "" and _b.arsenal.ammo[w.ammo] < _b.arsenal.most(w.ammo)) else "БОЕПРИПАСОВ УЖЕ ПОЛНО"
	return ""


func buy(what: String) -> bool:
	for g: Array in rows():
		if g[0] != what:
			continue
		_said = refuses(what, g[2])
		if _said != "":
			return false
		_b.money -= int(g[2])
		match what:
			"next":
				_b.waves.rest = minf(_b.waves.rest, 0.5)
				close()
				return true
			"ammo":
				for w: Weapon in _b.arsenal.weapons:
					if w.ammo != "":
						_b.arsenal.take_ammo(w.ammo, ceili(_b.arsenal.most(w.ammo) * 0.35))
			_:
				_b.hand(what)
		_said = "КУПЛЕНО: %s" % g[1]
		_at = mini(_at, rows().size() - 1)
		bought.emit(_said)
		return true
	return false


## A key, the wheel or a button of the mouse.
func handle(e: InputEvent) -> void:
	if not e.is_pressed() or _t < 0.15:
		return
	var n := rows().size()
	if e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_at = posmod(_at - 1, n)
			MOUSE_BUTTON_WHEEL_DOWN:
				_at = posmod(_at + 1, n)
			MOUSE_BUTTON_LEFT:
				buy(rows()[_at][0])
			MOUSE_BUTTON_RIGHT:
				close()
	elif e is InputEventScreenTouch:
		var row := int((e.position.y - _box().position.y - 34 * _k()) / (ROW * _k()))
		if row >= 0 and row < n and _box().has_point(e.position):
			_at = row
			buy(rows()[row][0])
		elif not _box().has_point(e.position):
			close()
	elif e is InputEventKey and Keys.meaning(Keys.pressed(e)) == "use":  # as it was opened
		close()
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_UP, KEY_W:
				_at = posmod(_at - 1, n)
			KEY_DOWN, KEY_S:
				_at = posmod(_at + 1, n)
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
				if not e.echo:
					buy(rows()[_at][0])
			KEY_E, KEY_ESCAPE:
				if not e.echo:
					close()
	queue_redraw()


func _process(dt: float) -> void:
	if visible:
		_t += dt
		queue_redraw()


func _k() -> int:
	return clampi(int(size.x / Hud.WIDTH), 1, maxi(1, roundi(size.y / 260.0)))


func _box() -> Rect2:
	var wide := Vector2(280, 70 + rows().size() * ROW) * _k()
	return Rect2(((size - wide) / 2).round(), wide)


func _say(text: String, at: Vector2, color: Color, right := false) -> void:
	var k := _k()
	if right:
		at.x -= Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k).x
	at += Vector2(0, 8 * k)
	draw_string(Hud.FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, Color(0, 0, 0, 0.8))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * k, color)


func _draw() -> void:
	if not _b:
		return
	var k := _k()
	var box := _box()
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.015, 0.0, 0.7))
	draw_rect(box.grow(4 * k), Color("0b0d0f"))
	draw_rect(box.grow(3 * k), Color("59646b"))
	draw_rect(box.grow(2 * k), Color("22282b"))
	draw_rect(box, Color("140d04"))
	draw_rect(Rect2(box.position, Vector2(box.size.x, 20 * k)), Color("4a2e0a"))
	_say("МАГАЗИН", box.position + Vector2(12, 6) * k, Color("ffe6b0"))
	_say("КРЕДИТЫ %d" % _b.money, box.position + Vector2(box.size.x / k - 12, 6) * k, Color("ffb84a"), true)
	var all := rows()
	for i in all.size():
		var g: Array = all[i]
		var y := 30.0 + i * ROW
		var can := refuses(g[0], g[2]) == ""
		if i == _at:
			draw_rect(Rect2(box.position + Vector2(6, y - 3) * k, Vector2(box.size.x - 12 * k, 13 * k)), Color("7a4c12") if can else Color("4a1c12"))
		var color := Color("fff0b8") if i == _at else (Color("e0b070") if can else Color("6e5a42"))
		_say(g[1], box.position + Vector2(14, y) * k, color)
		if g[2] > 0:
			_say(str(g[2]), box.position + Vector2(box.size.x / k - 14, y) * k, color, true)
	var y := box.size.y / k - 30
	_say(_said, box.position + Vector2(14, y) * k, Color("ff8a4a") if not _said.begins_with("КУПЛЕНО") else Color("9fe06a"))
	_say("КОЛЕСО, КЛИК КУПИТЬ, %s ВЫЙТИ" % Keys.title("use"), box.position + Vector2(14, y + 15) * k, Color("8a7a62"))
