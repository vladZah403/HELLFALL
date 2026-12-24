class_name GameMenu
extends Control
## The main menu, the choice of skill, the options and the pause: pages of one
## column. Works with the mouse, the arrow keys and touch.

signal chosen(action: String)  # "play", "arena", "continue", "resume", "restart", "leave", "feats", "screen", "quit"
signal changed(id: String, value: float)

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const PLATE := preload("res://assets/menu/plate.png")
const PLATE_LIT := preload("res://assets/menu/plate_lit.png")
const SIGNS := preload("res://assets/menu/signs.png")  # see SIGN
const SIGN := {"play": 0, "gear": 1, "map": 2, "bars": 3, "door": 4, "new": 5}
const CAP := 46.0  # pixels of a plate that are not stretched, and how far its light goes beyond it
const LIGHT := Vector2(20.5, 12.5)
const RED := Color("f6b64a")
const INK := Color("aab4b6")

var values := {"skill": 1.0, "turn": 1.0, "sound": 0.8, "music": 0.6, "view": 1.0, "bright": 1.0, "sharp": 1.0, "shake": 1.0, "motion": 1.0}
var page := ""
var keyboard := true  # tell which keys there are
var saved := 0  # the level of the saved run, 0 if there is none
var bests := [[0, 0, 0], [0, 0, 0], [0, 0, 0]]  # waves held in each arena, for each skill
var map := 0  # the arena chosen

const MAPS := ["ЯМА", "МЁРТВОЕ ОЗЕРО", "АЛТАРЬ"]
var _mode := "play"  # what the choice of skill begins

var _shade := ColorRect.new()
var _scene := MenuScene.new()
var _centre := CenterContainer.new()
var _plates := {}  # height -> [at rest, chosen]
var _box := VBoxContainer.new()
var _first: Button  # takes the focus when the page opens
var _sized: Array = []  # [control, what it is]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	texture_filter = TEXTURE_FILTER_NEAREST
	add_child(_scene)
	_shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_shade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_shade)
	_centre.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_centre)
	_centre.add_child(_box)
	_scene.cover = _shade
	resized.connect(_fit)
	visible = false


func close() -> void:
	visible = false
	page = ""


## Escape: one page back; false on a page that has none.
func back() -> bool:
	match page:
		"maps":
			open("main")
		"skill":
			open("maps" if _mode == "arena" else "main")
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
	var from := page
	page = which
	visible = true
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_sized.clear()
	_scene.visible = which in ["main", "maps", "skill", "options"]  # the brightness is set by the look of the game itself
	_scene.logo = which == "main"
	_scene.motion = values["motion"] > 0.5
	if which == "main" and not from in ["maps", "skill", "options", "screen"]:
		_scene.enter()
	_shade.color = Color(0.01, 0.01, 0.02, 0.0 if which == "main" else (0.35 if which in ["maps", "skill", "options", "screen", "pause_screen"] else 0.72))
	match which:
		"main":
			_label("СЕКТОР НОЛЬ", INK, "text")
			if saved > 0:
				_button("ПРОДОЛЖИТЬ: УР. %d" % saved, func() -> void: _leave("continue"), "play")
			_button("НОВАЯ ИГРА" if saved > 0 else "ИГРАТЬ", func() -> void: _choose("play"), "new" if saved > 0 else "play")
			_button("АРЕНА", func() -> void: open("maps"), "map")
			_button("ДОСТИЖЕНИЯ", func() -> void: chosen.emit("feats"), "bars")
			_button("ПАРАМЕТРЫ", func() -> void: open("options"), "gear")
			if not OS.has_feature("web") and not OS.has_feature("mobile"):
				_button("ВЫХОД", func() -> void: chosen.emit("quit"), "door")
		"maps":
			_label("АРЕНА", RED, "head")
			for i in MAPS.size():
				var top: int = bests[i].max()
				_button(MAPS[i] + ("   ВОЛНА %d" % top if top > 0 else ""), func() -> void:
					map = i
					_choose("arena"))
			_button("НАЗАД", back)
		"skill":
			_label("СЛОЖНОСТЬ" if _mode == "play" else MAPS[map], RED, "head")
			for i in Battle.SKILLS.size():
				var held := "   ВОЛНА %d" % bests[map][i] if _mode == "arena" and int(bests[map][i]) > 0 else ""
				_button(Battle.SKILLS[i] + held, func() -> void:
					_store("skill", i)
					_leave(_mode))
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
			_button("ДВИЖЕНИЕ В МЕНЮ: " + ("ЕСТЬ" if values["motion"] > 0.5 else "НЕТ"), func() -> void:
				_store("motion", 0.0 if values["motion"] > 0.5 else 1.0)
				open(page))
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
	var at := 1 if which in ["skill", "maps"] else 0
	var buttons := _box.get_children().filter(func(c: Node) -> bool: return c is Button)
	_first = buttons[at]
	_focus.call_deferred()


func _choose(mode: String) -> void:
	_mode = mode
	open("skill")


## The view flies to the planet and it gets dark, then the game begins.
func _leave(action: String) -> void:
	if _scene.leaving():
		return
	for c in _box.get_children():
		if c is Button:
			c.disabled = true
	_centre.visible = false
	_scene.leave(func() -> void:
		_centre.visible = true
		chosen.emit(action))


func _keys() -> void:
	if keyboard:
		for line: String in ["WASD ХОДИТЬ  ПРОБЕЛ ПРЫЖОК", "МЫШЬ СТРЕЛЯТЬ  F УДАР, ПИЛА", "E ДВЕРИ, РЫЧАГИ", "1-5 ОРУЖИЕ  TAB КАРТА"]:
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


func _button(text: String, action: Callable, sign := "") -> void:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", FONT)
	b.add_theme_color_override("font_color", Color("c4ced0"))
	for lit: String in ["font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(lit, Color("fff0b8"))
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	if sign:
		var part := AtlasTexture.new()
		part.atlas = SIGNS
		part.region = Rect2(48 * int(SIGN[sign]), 0, 48, 48)
		b.icon = part
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.expand_icon = true
		b.add_theme_color_override("icon_normal_color", Color("a4aebb"))
		for lit: String in ["icon_focus_color", "icon_hover_color", "icon_pressed_color", "icon_hover_pressed_color"]:
			b.add_theme_color_override(lit, Color("ffd24a"))
	b.add_theme_color_override("font_disabled_color", Color("c4ced0"))
	b.size_flags_horizontal = SIZE_FILL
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
		box.bg_color = Color("1b2024") if part == "slider" else Color("b4742a")
		box.border_color = Color("7a561e")
		box.set_border_width_all(2)
		s.add_theme_stylebox_override(part, box)
	_box.add_child(s)
	_sized.append([s, "slider"])


## The plates for buttons so high; what is chosen has its light round it.
func _boxes(high: int) -> Array:
	if not _plates.has(high):
		_plates[high] = [PLATE, PLATE_LIT].map(func(t: Texture2D) -> StyleBoxTexture:
			var k := high / float(PLATE.get_height())
			var img := t.get_image()
			img.resize(roundi(img.get_width() * k), roundi(img.get_height() * k), Image.INTERPOLATE_LANCZOS)
			var s := StyleBoxTexture.new()
			s.texture = ImageTexture.create_from_image(img)
			var out := LIGHT * k if t == PLATE_LIT else Vector2.ZERO
			for side: int in [SIDE_LEFT, SIDE_RIGHT]:
				s.set_texture_margin(side, floorf(CAP * k + out.x))
				s.set_expand_margin(side, out.x)
				s.set_content_margin(side, 26.0 * k)
			for side: int in [SIDE_TOP, SIDE_BOTTOM]:
				s.set_texture_margin(side, floorf(24.0 * k + out.y))
				s.set_expand_margin(side, out.y)
				s.set_content_margin(side, 0.0)
			return s)
	return _plates[high]


func _fit() -> void:
	var k := clampi(int(size.x / 264.0), 1, maxi(1, roundi(size.y / 250.0)))
	_box.add_theme_constant_override("separation", 3 * k)
	var beside := _scene.visible and size.x > size.y * 1.3  # beside the soldier, not over them
	_centre.anchor_right = 0.537 if beside else 1.0
	_scene.column = _centre.anchor_right / 2.0
	_centre.offset_top = _scene.below_logo() if page == "main" else 0.0
	for e: Array in _sized:
		var c: Control = e[0]
		match e[1]:
			"head":
				c.add_theme_font_size_override("font_size", 16 * k)
			"text":
				c.add_theme_font_size_override("font_size", 8 * k)
			"button":
				c.add_theme_font_size_override("font_size", 6 * k)
				c.add_theme_constant_override("outline_size", k)
				c.add_theme_constant_override("icon_max_width", 11 * k)
				c.add_theme_constant_override("h_separation", 7 * k)
				c.custom_minimum_size = Vector2(134 * k, 20 * k)
				var both := _boxes(20 * k)
				for state: String in ["normal", "disabled", "hover", "pressed", "focus"]:
					c.add_theme_stylebox_override(state, both[0 if state in ["normal", "disabled"] else 1])
			"slider":
				c.custom_minimum_size = Vector2(180 * k, 12 * k)
				for part: String in ["slider", "grabber_area", "grabber_area_highlight"]:
					var box: StyleBoxFlat = c.get_theme_stylebox(part)
					box.content_margin_top = 4 * k
					box.content_margin_bottom = 4 * k
				var knob := Image.create(5 * k, 12 * k, false, Image.FORMAT_RGBA8)
				knob.fill(Color("ffe08a"))
				for icon: String in ["grabber", "grabber_highlight"]:
					c.add_theme_icon_override(icon, ImageTexture.create_from_image(knob))
		if c is Label:
			c.add_theme_constant_override("shadow_offset_x", k)
			c.add_theme_constant_override("shadow_offset_y", k)
	var over := _box.get_combined_minimum_size().y - (size.y - _centre.offset_top) * 0.96
	if over > 0.0:  # a long page: the rows move closer
		_box.add_theme_constant_override("separation", maxi(0, 3 * k - ceili(over / maxi(1, _box.get_child_count() - 1))))
