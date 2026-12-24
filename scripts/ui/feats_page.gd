class_name FeatsPage
extends Control
## Two pages over the main menu: the achievements, and what has been counted in all games.

signal closed

const NUMBERS := [["kills", "УБИТО ВРАГОВ"], ["heads", "ПОПАДАНИЙ В ГОЛОВУ"], ["saws", "РАСПИЛЕНО"], ["finishers", "ДОБИТО ШАТАЮЩИХСЯ"], ["elites", "УБИТО ЭЛИТНЫХ"], ["streak", "ЛУЧШАЯ СЕРИЯ"],
		["levels", "УРОВНЕЙ ПРОЙДЕНО"], ["deaths", "СМЕРТЕЙ"], ["secrets", "СЕКРЕТОВ НАЙДЕНО"], ["pages", "ТЕРМИНАЛОВ ПРОЧИТАНО"], ["broken", "ПРЕДМЕТОВ СЛОМАНО"], ["wave", "ЛУЧШАЯ ВОЛНА АРЕНЫ"], ["credits", "КРЕДИТОВ ЗАРАБОТАНО"], ["seconds", "ВРЕМЯ В ИГРЕ"]]

var feats: Feats
var _numbers := false


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open(of: Feats) -> void:
	feats = of
	_numbers = false
	visible = true
	queue_redraw()


## Escape, E or the right button close it, everything else turns the page.
func handle(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo() or not (e is InputEventKey or e is InputEventMouseButton or e is InputEventScreenTouch):
		return
	if (e is InputEventKey and e.physical_keycode in [KEY_ESCAPE, KEY_E, KEY_BACKSPACE]) or (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT):
		visible = false
		closed.emit()
		return
	if e is InputEventScreenTouch and _numbers:
		visible = false
		closed.emit()
		return
	_numbers = not _numbers
	queue_redraw()


func _say(text: String, at: Vector2, px: int, color: Color, side := 1) -> void:
	var wide := Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	at.x -= wide if side == -1 else (wide / 2 if side == 0 else 0.0)
	at = at.round() + Vector2(0, px)
	var off := Vector2.ONE * maxf(1.0, px / 8.0)
	draw_string(Hud.FONT, at + off, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.8))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


func _draw() -> void:
	if not feats:
		return
	var k := clampi(int(size.x / 460.0), 1, maxi(1, roundi(size.y / 262.0)))
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.01, 0.01, 0.015, 0.9))
	var box := Rect2(((size - Vector2(452, 250) * k) / 2).round(), Vector2(452, 250) * k)
	_say("СТАТИСТИКА" if _numbers else "ДОСТИЖЕНИЯ  %d/%d" % [feats.held(), Feats.all.size()], box.position + Vector2(226, 4) * k, 16 * k, Color("f6b64a"), 0)
	if _numbers:
		for i in NUMBERS.size():
			var n := feats.count(NUMBERS[i][0])
			var y := 34 + i * 14
			_say(NUMBERS[i][1], box.position + Vector2(76, y) * k, 8 * k, Color("aab4b6"))
			_say("%d:%02d:%02d" % [n / 3600, n / 60 % 60, n % 60] if NUMBERS[i][0] == "seconds" else str(n), box.position + Vector2(376, y) * k, 8 * k, Color("f0b64a"), -1)
	else:
		for i in Feats.all.size():
			var a: Array = Feats.all[i]
			var at := box.position + Vector2(2 + 226 * (i % 2), 28 + 20.4 * (i / 2)) * k
			var has := feats.has(a)
			draw_rect(Rect2(at, Vector2(222, 18.4) * k), Color("3a2810") if has else Color("14181b"))
			draw_rect(Rect2(at, Vector2(2, 18.4) * k), Color("ffb84a") if has else Color("39444a"))
			_say(a[1], at + Vector2(7, 2) * k, 8 * k, Color("fff0b8") if has else Color("7f8b8e"))
			_say(a[2], at + Vector2(7, 11.4) * k, 5 * k, Color("d8b48a") if has else Color("5e686c"))
			if not has and int(a[4]) > 1:
				_say("%d/%d" % [feats.count(a[3]), a[4]], at + Vector2(218, 11.4) * k, 5 * k, Color("7f8b8e"), -1)
	if _numbers:  # their licence asks for it (CC BY 4.0, see CREDITS.md)
		_say("МОДЕЛИ: ЛЮРКЕР - VASIAN-DIGITAL3D, РУКИ - DJMAESEN (SKETCHFAB.COM, CC BY 4.0)", box.position + Vector2(226, 253) * k, 5 * k, Color("7f8b8e"), 0)
	_say("ESC НАЗАД   ЛЮБАЯ КЛАВИША: " + ("ДОСТИЖЕНИЯ" if _numbers else "СТАТИСТИКА"), box.position + Vector2(226, 239) * k, 8 * k, Color("7f8b8e"), 0)
