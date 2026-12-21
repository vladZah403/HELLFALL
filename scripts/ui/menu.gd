class_name GameMenu
extends Control
## The main menu, the choice of skill, the options and the pause: pages of one
## column. Works with the mouse, the arrow keys and touch.

signal chosen(action: String)  # "play", "arena", "continue", "resume", "restart", "leave", "screen", "quit"
signal changed(id: String, value: float)

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const RED := Color("ff4a2a")
const INK := Color("aab4b6")

var values := {"skill": 1.0, "turn": 1.0, "sound": 0.8, "music": 0.6, "view": 1.0, "bright": 1.0, "sharp": 1.0, "shake": 1.0}
var page := ""
var keyboard := true  # tell which keys there are
var saved := 0  # the level of the saved run, 0 if there is none
var best := [0, 0, 0]  # waves held in the arena, for each skill

var _mode := "play"  # what the choice of skill begins

var _shade := ColorRect.new()
var _box := VBoxContainer.new()
var _first: Button  # takes the focus when the page opens
var _sized: Array = []  # [control, what it is]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_shade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_shade)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(centre)
	centre.add_child(_box)
	resized.connect(_fit)
	visible = false


func close() -> void:
	visible = false
	page = ""


## Escape: one page back; false on a page that has none.
func back() -> bool:
	match page:
		"skill":
			open("main")
		"options":
			open("main")
		"pause_options":
			open("pause")
		"screen":
			open("options")
		"pause_screen":
			open("pause_options")
		"pause":
			chosen.emit("resume")
		_:
			return false
	return true


func open(which: String) -> void:
	page = which
	visible = true
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_sized.clear()
	_shade.color = Color(0.01, 0.01, 0.02, 0.35 if which in ["main", "screen", "pause_screen"] else 0.78)
	match which:
		"main":
			_label("HELLFALL", RED, "title")
			_label("СЕКТОР НОЛЬ", INK, "text")
			if saved > 0:
				_button("ПРОДОЛЖИТЬ: УРОВЕНЬ %d" % saved, func() -> void: chosen.emit("continue"))
			_button("НОВАЯ ИГРА" if saved > 0 else "ИГРАТЬ", func() -> void: _choose("play"))
			_button("АРЕНА", func() -> void: _choose("arena"))
			_button("ПАРАМЕТРЫ", func() -> void: open("options"))
			if not OS.has_feature("web") and not OS.has_feature("mobile"):
				_button("ВЫХОД", func() -> void: chosen.emit("quit"))
		"skill":
			_label("СЛОЖНОСТЬ" if _mode == "play" else "АРЕНА", RED, "head")
			for i in Battle.SKILLS.size():
				var held := "   ВОЛНА %d" % best[i] if _mode == "arena" and int(best[i]) > 0 else ""
				_button(Battle.SKILLS[i] + held, func() -> void:
					_store("skill", i)
					chosen.emit(_mode))
			_button("НАЗАД", back)
			_keys()
		"pause":
			_label("ПАУЗА", RED, "head")
			_button("ПРОДОЛЖИТЬ", func() -> void: chosen.emit("resume"))
			_button("ЗАНОВО", func() -> void: chosen.emit("restart"))
			_button("ПАРАМЕТРЫ", func() -> void: open("pause_options"))
			_button("В МЕНЮ", func() -> void: chosen.emit("leave"))
			_keys()
		"screen", "pause_screen":
			_label("ЭКРАН", RED, "head")
			_slider("ШИРИНА ОБЗОРА", "view", 0.85, 1.45)
			_slider("ЯРКОСТЬ", "bright", 0.7, 1.8)
			_slider("ЧЁТКОСТЬ", "sharp", 0.7, 2.5)
			_slider("ТРЯСКА ЭКРАНА", "shake", 0.0, 1.0)
			if not OS.has_feature("web") and not OS.has_feature("mobile"):
				_button("ВО ВЕСЬ ЭКРАН / ОКНО", func() -> void: chosen.emit("screen"))
			_button("НАЗАД", back)
		_:
			_label("ПАРАМЕТРЫ", RED, "head")
			_slider("СКОРОСТЬ ПОВОРОТА", "turn", 0.3, 2.5)
			_slider("ЗВУКИ", "sound", 0.0, 1.0)
			_slider("МУЗЫКА", "music", 0.0, 1.0)
			_button("ЭКРАН", func() -> void: open("pause_screen" if which == "pause_options" else "screen"))
			_button("НАЗАД", back)
	_fit()
	var at := 1 if which == "skill" else 0
	var buttons := _box.get_children().filter(func(c: Node) -> bool: return c is Button)
	_first = buttons[at]
	_focus.call_deferred()


func _choose(mode: String) -> void:
	_mode = mode
	open("skill")


func _keys() -> void:
	if keyboard:
		for line: String in ["WASD ХОДИТЬ   МЫШЬ СТРЕЛЯТЬ", "E ДВЕРИ, РЫЧАГИ   F УДАР", "1-5 ОРУЖИЕ   TAB КАРТА"]:
			_label(line, INK, "text")


func _focus() -> void:
	if is_instance_valid(_first) and _first.is_inside_tree():
		_first.grab_focus()


func _store(id: String, value: float) -> void:
	values[id] = value
	changed.emit(id, value)


func _label(text: String, color: Color, kind: String) -> void:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", FONT)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	_box.add_child(l)
	_sized.append([l, kind])


func _button(text: String, action: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", FONT)
	b.add_theme_color_override("font_focus_color", Color("ffe9a0"))
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var s := StyleBoxFlat.new()
		s.bg_color = {"normal": Color("1b2024"), "hover": Color("2c353b"), "pressed": Color("5a1f14"), "focus": Color(0, 0, 0, 0)}[state]
		s.border_color = Color("f0b64a") if state == "focus" else Color("59646b")
		s.set_border_width_all(2)
		b.add_theme_stylebox_override(state, s)
	b.mouse_entered.connect(b.grab_focus)
	b.pressed.connect(action)
	_box.add_child(b)
	_sized.append([b, "button"])


func _slider(text: String, id: String, least: float, most: float) -> void:
	_label(text, INK, "text")
	var s := HSlider.new()
	s.min_value = least
	s.max_value = most
	s.step = 0.05
	s.set_value_no_signal(values[id])
	s.value_changed.connect(func(v: float) -> void: _store(id, v))
	for part: String in ["slider", "grabber_area", "grabber_area_highlight"]:
		var box := StyleBoxFlat.new()
		box.bg_color = Color("1b2024") if part == "slider" else Color("8a3018")
		box.border_color = Color("59646b")
		box.set_border_width_all(2)
		s.add_theme_stylebox_override(part, box)
	_box.add_child(s)
	_sized.append([s, "slider"])


func _fit() -> void:
	var k := clampi(int(size.x / 264.0), 1, maxi(1, roundi(size.y / 250.0)))
	_box.add_theme_constant_override("separation", 7 * k)
	for e: Array in _sized:
		var c: Control = e[0]
		match e[1]:
			"title":
				c.add_theme_font_size_override("font_size", 32 * k)
			"head":
				c.add_theme_font_size_override("font_size", 16 * k)
			"text":
				c.add_theme_font_size_override("font_size", 8 * k)
			"button":
				c.add_theme_font_size_override("font_size", 8 * k)
				c.custom_minimum_size = Vector2(180 * k, 26 * k)
			"slider":
				c.custom_minimum_size = Vector2(180 * k, 12 * k)
				for part: String in ["slider", "grabber_area", "grabber_area_highlight"]:
					var box: StyleBoxFlat = c.get_theme_stylebox(part)
					box.content_margin_top = 4 * k
					box.content_margin_bottom = 4 * k
				var knob := Image.create(5 * k, 12 * k, false, Image.FORMAT_RGBA8)
				knob.fill(Color("f0b64a"))
				for icon: String in ["grabber", "grabber_highlight"]:
					c.add_theme_icon_override(icon, ImageTexture.create_from_image(knob))
		if c is Label:
			c.add_theme_constant_override("shadow_offset_x", k)
			c.add_theme_constant_override("shadow_offset_y", k)
