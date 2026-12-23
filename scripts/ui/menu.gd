class_name GameMenu
extends Control
## The main menu, the choice of skill, the options and the pause: pages of one
## column. Works with the mouse, the arrow keys and touch.

signal chosen(action: String)  # "play", "arena", "continue", "resume", "restart", "leave", "feats", "screen", "quit"
signal changed(id: String, value: float)

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const SPLASH := preload("res://assets/ui/splash.png")
const BOSS := preload("res://assets/ui/splash_boss.png")  # four pictures: it breathes in
const FRONT := preload("res://assets/ui/splash_front.png")
const GLOW := preload("res://assets/ui/splash_glow.png")
const LOGO := preload("res://assets/ui/logo.png")
const PLATE := preload("res://assets/ui/button.png")
const PLATE_LIT := preload("res://assets/ui/button_lit.png")
const RED := Color("f6b64a")
const INK := Color("aab4b6")

var values := {"skill": 1.0, "turn": 1.0, "sound": 0.8, "music": 0.6, "view": 1.0, "bright": 1.0, "sharp": 1.0, "shake": 1.0}
var page := ""
var keyboard := true  # tell which keys there are
var saved := 0  # the level of the saved run, 0 if there is none
var bests := [[0, 0, 0], [0, 0, 0], [0, 0, 0]]  # waves held in each arena, for each skill
var map := 0  # the arena chosen

const MAPS := ["ЯМА", "МЁРТВОЕ ОЗЕРО", "АЛТАРЬ"]
var _mode := "play"  # what the choice of skill begins

var _shade := ColorRect.new()
var _splash := TextureRect.new()
var _glow := Control.new()  # the light behind the boss
var _figures := Control.new()
var _sparks := Control.new()  # they rise before the picture
var _embers: Array = []  # [where, 0..1 of the view; speed; size; phase]
var _centre := CenterContainer.new()
var _time := 0.0
var _box := VBoxContainer.new()
var _first: Button  # takes the focus when the page opens
var _sized: Array = []  # [control, what it is]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	texture_filter = TEXTURE_FILTER_NEAREST
	_splash.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_splash.texture = SPLASH
	_splash.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_splash.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_splash.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_splash)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = add
	_glow.draw.connect(_draw_glow)
	_figures.draw.connect(_draw_figures)
	_sparks.draw.connect(_draw_sparks)
	for layer: Control in [_glow, _figures, _sparks]:
		layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		layer.mouse_filter = MOUSE_FILTER_IGNORE
		_splash.add_child(layer)
	for i in 70:
		_embers.append([Vector2(randf(), randf()), randf_range(0.03, 0.12), randi_range(1, 2), randf() * TAU])
	_shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_shade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_shade)
	_centre.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_centre)
	_centre.add_child(_box)
	resized.connect(_fit)
	visible = false


func _process(dt: float) -> void:
	if not visible or not _splash.visible:
		return
	_time += dt
	for e: Array in _embers:
		e[0].y -= e[1] * dt
		e[0].x += (0.02 + 0.03 * sin(_time * 0.7 + e[3])) * dt
		if e[0].y < 0.0:
			e[0] = Vector2(randf(), 1.02)
	for layer: Control in [_glow, _figures, _sparks]:
		layer.queue_redraw()


## Where the layers of the picture go: as the picture itself, it covers the whole view.
func _cover() -> Rect2:
	var full := SPLASH.get_size() * maxf(size.x / SPLASH.get_width(), size.y / SPLASH.get_height())
	return Rect2((size - full) / 2, full)


## The light trembles: slow waves, a quick shiver, now and then a drop.
func _draw_glow() -> void:
	var k := 0.5 + 0.16 * sin(_time * 1.7) + 0.1 * sin(_time * 7.3 + 2.0 * sin(_time * 2.1)) + 0.06 * sin(_time * 23.0)
	if fmod(_time, 5.3) < 0.12:
		k *= 0.35
	_glow.draw_texture_rect(GLOW, _cover(), false, Color(k, k, k))


func _draw_figures() -> void:
	var breath := 0.5 - 0.5 * cos(_time * 1.6)
	var whole := SPLASH.get_size()
	_figures.draw_texture_rect_region(BOSS, _cover(), Rect2(Vector2(0, whole.y * clampi(int(breath * 4.0), 0, 3)), whole))
	_figures.draw_texture_rect(FRONT, _cover(), false)


func _draw_sparks() -> void:
	var px := maxf(1.0, roundf(size.y / 360.0))
	for e: Array in _embers:
		var a := (0.55 + 0.45 * sin(_time * 5.0 + e[3])) * minf(1.0, e[0].y * 2.0)
		_sparks.draw_rect(Rect2((e[0] * size / px).round() * px, Vector2.ONE * px * e[2]), Color(1.0, 0.62, 0.22, a))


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
	page = which
	visible = true
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_sized.clear()
	_splash.visible = which in ["main", "maps", "skill", "options"]  # the brightness is set by the look of the game itself
	_shade.color = Color(0.01, 0.01, 0.02, 0.0 if which == "main" else (0.35 if which in ["maps", "skill", "options", "screen", "pause_screen"] else 0.72))
	match which:
		"main":
			var logo := TextureRect.new()
			logo.texture = LOGO
			logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			logo.size_flags_horizontal = SIZE_SHRINK_CENTER
			_box.add_child(logo)
			_sized.append([logo, "logo"])
			_label("СЕКТОР НОЛЬ", INK, "text")
			if saved > 0:
				_button("ПРОДОЛЖИТЬ: УРОВЕНЬ %d" % saved, func() -> void: chosen.emit("continue"))
			_button("НОВАЯ ИГРА" if saved > 0 else "ИГРАТЬ", func() -> void: _choose("play"))
			_button("АРЕНА", func() -> void: open("maps"))
			_button("ДОСТИЖЕНИЯ", func() -> void: chosen.emit("feats"))
			_button("ПАРАМЕТРЫ", func() -> void: open("options"))
			if not OS.has_feature("web") and not OS.has_feature("mobile"):
				_button("ВЫХОД", func() -> void: chosen.emit("quit"))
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
	var at := 1 if which in ["skill", "maps"] else 0
	var buttons := _box.get_children().filter(func(c: Node) -> bool: return c is Button)
	_first = buttons[at]
	_focus.call_deferred()


func _choose(mode: String) -> void:
	_mode = mode
	open("skill")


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


func _button(text: String, action: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", FONT)
	b.add_theme_color_override("font_color", Color("c4ced0"))
	for lit: String in ["font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(lit, Color("fff0b8"))
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var s := StyleBoxTexture.new()
		s.texture = PLATE if state == "normal" else PLATE_LIT
		s.set_texture_margin_all(7)
		b.add_theme_stylebox_override(state, s)
	b.size_flags_horizontal = SIZE_SHRINK_CENTER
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


func _fit() -> void:
	var k := clampi(int(size.x / 264.0), 1, maxi(1, roundi(size.y / 250.0)))
	_box.add_theme_constant_override("separation", 5 * k)
	_centre.anchor_right = 0.5 if _splash.visible and size.x > size.y * 1.3 else 1.0  # beside the soldier, not over them
	for e: Array in _sized:
		var c: Control = e[0]
		match e[1]:
			"logo":
				c.custom_minimum_size = LOGO.get_size() * 0.5 * k
			"head":
				c.add_theme_font_size_override("font_size", 16 * k)
			"text":
				c.add_theme_font_size_override("font_size", 8 * k)
			"button":
				c.add_theme_font_size_override("font_size", 8 * k)
				c.add_theme_constant_override("outline_size", 2 * k)
				c.custom_minimum_size = Vector2(172 * k, 24 * k)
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
	var over := _box.get_combined_minimum_size().y - size.y * 0.96
	if over > 0.0:  # a long page: the rows move closer
		_box.add_theme_constant_override("separation", maxi(0, 5 * k - ceili(over / maxi(1, _box.get_child_count() - 1))))
