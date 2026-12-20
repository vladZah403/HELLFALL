class_name PauseMenu
extends Control
## The pause: go on, start again, how fast the view turns.

signal resumed
signal restarted
signal sensitivity_changed(value: float)

const FONT := preload("res://assets/fonts/pressstart2p.ttf")

var _box: VBoxContainer
var _slider: HSlider
var _buttons: Array[Button] = []
var _labels: Array[Label] = []


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.01, 0.01, 0.02, 0.78)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(centre)
	_box = VBoxContainer.new()
	centre.add_child(_box)
	_label("HELLFALL", Color("ff4a2a"))
	_button("ПРОДОЛЖИТЬ", func() -> void: resumed.emit())
	_button("ЗАНОВО", func() -> void: restarted.emit())
	_label("СКОРОСТЬ ПОВОРОТА", Color("aab4b6"))
	_slider = HSlider.new()
	_slider.min_value = 0.3
	_slider.max_value = 2.5
	_slider.step = 0.05
	_slider.value_changed.connect(func(v: float) -> void: sensitivity_changed.emit(v))
	_box.add_child(_slider)
	resized.connect(_fit)
	visible = false


func open(sensitivity: float) -> void:
	_slider.set_value_no_signal(sensitivity)
	visible = true
	_fit()


func _label(text: String, color: Color) -> void:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", FONT)
	l.add_theme_color_override("font_color", color)
	_box.add_child(l)
	_labels.append(l)


func _button(text: String, action: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", FONT)
	for state: String in ["normal", "hover", "pressed"]:
		var s := StyleBoxFlat.new()
		s.bg_color = {"normal": Color("1b2024"), "hover": Color("2c353b"), "pressed": Color("5a1f14")}[state]
		s.border_color = Color("59646b")
		s.set_border_width_all(2)
		b.add_theme_stylebox_override(state, s)
	b.pressed.connect(action)
	_box.add_child(b)
	_buttons.append(b)


func _fit() -> void:
	var k := clampi(int(size.x / 220.0), 1, maxi(1, roundi(size.y / 250.0)))
	_box.add_theme_constant_override("separation", 9 * k)
	for i in _labels.size():
		_labels[i].add_theme_font_size_override("font_size", (24 if i == 0 else 8) * k)
	for b in _buttons:
		b.add_theme_font_size_override("font_size", 8 * k)
		b.custom_minimum_size = Vector2(170 * k, 28 * k)
	_slider.custom_minimum_size = Vector2(170 * k, 20 * k)
