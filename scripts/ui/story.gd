class_name Story
extends Control
## What is told: the pages of the terminals, and the ride in the cage from one level to the next. The game stands
## still meanwhile. The words come letter by letter; a key shows the rest of them, the next one goes on.

signal closed

const SPEED := 34.0  # letters a second
const LINE := 13.0  # from one to the next, in pixels of `k`
const W := 160  # the ride is drawn in so many large pixels
const H := 90

static var _all := {}

var _page := {}
var _scene := {}
var _t := 0.0
var _k := 2


static func _read() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/story.json"))
	return _all


static func has_log(id: String) -> bool:
	return _read()["logs"].has(id)


static func has_scene(id: String) -> bool:
	return _read()["scenes"].has(id)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open_log(id: String) -> void:
	_page = _read()["logs"][id]
	_scene = {}
	_open()


func open_scene(id: String) -> void:
	_scene = _read()["scenes"][id]
	_page = {}
	_open()


func _open() -> void:
	_t = 0.0
	visible = true
	queue_redraw()


func _lines() -> Array:
	return (_page if _scene.is_empty() else _scene)["lines"]


func _letters() -> int:
	var n := 0
	for l: String in _lines():
		n += l.length()
	return n


func all_said() -> bool:
	return _said() >= _letters()


func _said() -> int:
	return int(maxf(0.0, _t - (0.7 if not _scene.is_empty() else 0.15)) * SPEED)


## A key: first the rest of the words, then on.
func press() -> void:
	if _t < 0.25:
		return
	if not all_said():
		_t = _letters() / SPEED + 1.0
		queue_redraw()
		return
	visible = false
	closed.emit()


func _process(dt: float) -> void:
	if visible:
		_t += dt
		queue_redraw()


func _draw() -> void:
	_k = clampi(int(size.x / Hud.WIDTH), 1, maxi(1, roundi(size.y / 250.0)))
	if _scene.is_empty():
		_draw_page()
	else:
		_draw_ride()


func _say(text: String, at: Vector2, color: Color, middle := false) -> void:
	var px := 8 * _k
	if middle:
		at.x -= Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2
	at = at.round() + Vector2(0, px)
	draw_string(Hud.FONT, at + Vector2(_k, _k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.8))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


## The lines so far as they are said, from `at` down.
func _tell(at: Vector2, color: Color, middle: bool) -> void:
	var left := _said()
	for l: String in _lines():
		if left <= 0 and l != "":
			return
		_say(l.left(left), at, color, middle)
		left -= l.length()
		at.y += LINE * _k


func _draw_page() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.02, 0.015, 0.72))
	var wide := minf(size.x - 12.0 * _k, 350.0 * _k)
	var high := (_lines().size() * LINE + 62.0) * _k
	var box := Rect2(((size - Vector2(wide, high)) / 2).round(), Vector2(wide, high))
	draw_rect(box.grow(4 * _k), Color("0b0d0f"))
	draw_rect(box.grow(3 * _k), Color("59646b"))
	draw_rect(box.grow(2 * _k), Color("22282b"))
	draw_rect(box, Color("04140d"))
	for i in int(high / (3 * _k)):  # the lines of the tube
		draw_rect(Rect2(box.position + Vector2(0, i * 3 * _k), Vector2(wide, _k)), Color(0.1, 0.9, 0.5, 0.025))
	draw_rect(Rect2(box.position, Vector2(wide, 18 * _k)), Color("0c3a26"))
	_say(_page["title"], box.position + Vector2(12, 5) * _k, Color("c8ffe0"))
	_tell(box.position + Vector2(12, 28) * _k, Color("63e6a0"), false)
	if fmod(_t, 0.9) < 0.6:
		_say("ДАЛЬШЕ" if not all_said() else "ЗАКРЫТЬ", box.position + Vector2(wide / _k - 72, high / _k - 15) * _k, Color("ffb84a"))


func _bit(x: float, y: float, w: float, h: float, color: Color) -> void:
	var one := maxf(size.x / W, size.y / H)
	var off := (size - Vector2(W, H) * one) / 2
	draw_rect(Rect2(off + Vector2(floorf(x), floorf(y)) * one, Vector2(w, h) * one).grow(0.5), color)


static func _chance(i: int) -> float:
	return fposmod(sin(i * 127.1) * 43758.5, 1.0)


## A cage in its shaft, seen from the side: the beams and lamps of the shaft pass by.
func _draw_ride() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK)
	var far := Color(_scene["far"])
	var near := Color(_scene["near"])
	var light := Color(_scene["light"])
	var way := float(_scene["way"])
	_bit(0, 0, W, H, far)
	var deep := _t * 9.0 * way
	for i in range(-1, 8):  # the rock behind, slowly
		var y := fposmod(i * 14.0 + deep, 126.0) - 18.0
		var n := i * 7
		_bit(34 + _chance(n) * 70, y, 8 + _chance(n + 1) * 18, 3, far.lightened(0.06))
		_bit(40 + _chance(n + 2) * 66, y + 7, 5 + _chance(n + 3) * 12, 2, far.darkened(0.3))
	deep = _t * 30.0 * way
	for side: float in [0.0, 1.0]:  # the walls, near and fast
		var x := 0.0 if side == 0.0 else W - 34.0
		_bit(x, 0, 34, H, near.darkened(0.45))
		for i in 5:
			var y := fposmod(i * 30.0 + deep, 150.0) - 30.0
			_bit(x, y, 34, 28, near.darkened(0.3))
			_bit(x, y, 34, 1, near)
			_bit(x + 4 + _chance(i + int(side) * 9) * 20, y + 8, 6, 9, near.darkened(0.55))
			_bit(x + 2, y + 3, 1, 1, near.lightened(0.3))
			_bit(x + 31, y + 3, 1, 1, near.lightened(0.3))
			if (i + int(side)) % 2 == 0:  # a lamp at the wall
				var lx := x + (31 if side == 0.0 else 1)
				_bit(lx - 5, y + 11, 12, 10, Color(light, 0.10))
				_bit(lx - 2, y + 13, 6, 6, Color(light, 0.22))
				_bit(lx, y + 14, 2, 4, light)
		_bit(33 if side == 0.0 else W - 35.0, 0, 2, H, near.lightened(0.12))
	for i in 5:  # the beams across
		var y := fposmod(i * 30.0 + deep, 150.0) - 30.0
		_bit(34, y, W - 68, 2, near.darkened(0.5))
	var sway := roundf(sin(_t * 1.7) * 1.2)
	var x0 := 60.0 + sway
	var y0 := 17.0 + roundf(sin(_t * 6.0) * 0.6)
	var dark := Color("08090b")
	_bit(x0 + 19, 0, 1, y0, dark)  # its cables
	_bit(x0 + 22, 0, 1, y0, dark)
	_bit(x0 + 2, y0 + 4, 36, 34, Color(light, 0.12))
	_bit(x0 + 8, y0 + 4, 24, 34, Color(light, 0.10))
	_soldier(x0 + 15, y0 + 14, light)
	_bit(x0 - 1, y0, 44, 4, dark)
	_bit(x0 + 1, y0, 40, 1, near.lightened(0.25))
	_bit(x0 + 17, y0 + 4, 8, 2, light)
	_bit(x0 - 2, y0 + 38, 46, 5, dark)
	_bit(x0 - 2, y0 + 38, 46, 1, near.lightened(0.3))
	for i in 7:
		_bit(x0 + i * 7 - 1, y0 + 41, 3, 2, Color("b08a24"))
	for i in 8:  # bars
		if i in [0, 7]:
			_bit(x0 + i * 6 - 1, y0 + 4, 2, 34, dark)
		else:
			_bit(x0 + i * 6, y0 + 27, 1, 11, dark)
	_bit(x0, y0 + 27, 42, 1, dark)
	_draw_air(way, light)
	_bit(0, 66, W, 24, Color(0, 0, 0, 0.72))
	var one := maxf(size.x / W, size.y / H)
	var top := size.y / 2 + (66 - H / 2.0) * one
	_tell(Vector2(size.x / 2, top + (size.y - top - LINE * _k * _lines().size()) / 2 - 3 * _k), Color("e8dcc4"), true)
	var veil := maxf(1.0 - _t * 1.6, 0.0)
	if veil > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, veil))
	if all_said() and fmod(_t, 1.0) < 0.65:
		_say(">", Vector2(size.x - 18 * _k, size.y - 14 * _k), Color("ffb84a"))


## He stands with his back half to us, the shotgun in his hands.
func _soldier(x: float, y: float, light: Color) -> void:
	var coat := Color("20261c")
	var rim := Color("20261c").lerp(light, 0.45)
	_bit(x + 3, y, 7, 5, Color("38481f"))  # helmet
	_bit(x + 3, y, 7, 1, Color("38481f").lerp(light, 0.5))
	_bit(x + 4, y + 5, 5, 2, Color("6c3c30"))
	_bit(x + 1, y + 7, 11, 9, coat)
	_bit(x + 1, y + 7, 11, 1, rim)
	_bit(x + 1, y + 8, 1, 7, rim)
	_bit(x + 4, y + 8, 5, 6, Color("2c3420"))  # pack
	_bit(x + 2, y + 16, 9, 1, Color("0c0e08"))
	_bit(x + 2, y + 17, 4, 7, Color("1a1e18"))
	_bit(x + 7, y + 17, 4, 7, Color("1a1e18"))
	_bit(x + 10, y + 11, 8, 2, Color("14181a"))  # the barrel
	_bit(x + 10, y + 11, 8, 1, Color("5f6a71"))
	_bit(x + 9, y + 12, 3, 2, Color("7c4c2a"))


func _draw_air(way: float, light: Color) -> void:
	var kind: String = _scene.get("air", "")
	for i in 46 if kind != "" else 0:
		var fast := 14.0 + _chance(i) * 26.0
		var x := _chance(i + 60) * W
		var y := _chance(i + 120) * (H + 10)
		match kind:
			"snow":
				_bit(fposmod(x + _t * 9.0 + sin(_t + i) * 3.0, W), fposmod(y + _t * fast, H + 4) - 2, 1, 1, Color(0.9, 0.97, 1.0, 0.75))
			"sand":
				_bit(fposmod(x + _t * fast * 3.0, W + 6) - 6, fposmod(y + _t * 5.0 * way, H), 4, 1, Color(light, 0.28))
			"ember":
				_bit(fposmod(x + sin(_t * 1.4 + i) * 4.0, W), H - fposmod(y + _t * fast, H + 4), 1, 1, Color(light, 0.4 + 0.5 * _chance(i + int(_t * 8.0))))
