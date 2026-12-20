class_name TouchPad
extends Control
## Two thumbs: the left half walks (a stick under the finger), the right half
## turns; FIRE also turns while held. Shown after the first touch.

var stick := Vector2.ZERO  # x to the right, y ahead
var firing := false
var sensitivity := 1.0

var _turn := 0.0
var _use := false
var _pause := false
var _swap := false
var _map := false
var _fingers := {}  # index -> "stick", "look", "fire", "use", "pause"
var _home := Vector2.ZERO  # where the stick's finger went down
var _at := Vector2.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false


func unit() -> float:
	return minf(size.y, size.x * 0.9) / 100.0  # upright, the width decides


func _fire_at() -> Vector2:
	return Vector2(size.x - unit() * 24.0, size.y - unit() * 40.0)


func _use_at() -> Vector2:
	return Vector2(size.x - unit() * 50.0, size.y - unit() * 27.0)


func _swap_at() -> Vector2:
	return Vector2(size.x - unit() * 50.0, size.y - unit() * 49.0)


func _pause_at() -> Vector2:
	return Vector2(size.x - unit() * 12.0, unit() * 12.0)


func _map_at() -> Vector2:
	return Vector2(size.x - unit() * 32.0, unit() * 12.0)


func _home_at() -> Vector2:
	return Vector2(unit() * 30.0, size.y - unit() * 40.0)


func take_turn() -> float:
	var t := _turn
	_turn = 0.0
	return t


func take_use() -> bool:
	var u := _use
	_use = false
	return u


func take_swap() -> bool:
	var s := _swap
	_swap = false
	return s


func take_map() -> bool:
	var m := _map
	_map = false
	return m


func take_pause() -> bool:
	var p := _pause
	_pause = false
	return p


func release_all() -> void:
	_fingers.clear()
	stick = Vector2.ZERO
	firing = false
	_turn = 0.0
	queue_redraw()


func handle(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		visible = true
		if e.pressed:
			_down(e.index, e.position)
		else:
			_up(e.index)
		queue_redraw()
	elif e is InputEventScreenDrag and _fingers.has(e.index):
		match _fingers[e.index]:
			"stick":
				_at = e.position
				var v := (_at - _home) / (unit() * 14.0)
				if v.length() > 1.0:
					_home = _at - v.normalized() * unit() * 14.0  # the stick follows a long drag
					v = v.normalized()
				stick = Vector2(v.x, -v.y) if v.length() > 0.15 else Vector2.ZERO
				queue_redraw()
			"look", "fire":
				_turn += e.relative.x / unit() * 0.034 * sensitivity


func _down(i: int, p: Vector2) -> void:
	if p.distance_to(_pause_at()) < unit() * 11.0:
		_pause = true
		_fingers[i] = "pause"
	elif p.distance_to(_map_at()) < unit() * 9.5:
		_map = true
		_fingers[i] = "map"
	elif p.distance_to(_fire_at()) < unit() * 17.0:
		firing = true
		_fingers[i] = "fire"
	elif p.distance_to(_use_at()) < unit() * 11.5:
		_use = true
		_fingers[i] = "use"
	elif p.distance_to(_swap_at()) < unit() * 10.0:
		_swap = true
		_fingers[i] = "swap"
	elif p.x < size.x * 0.45:
		_fingers[i] = "stick"
		_home = p
		_at = p
	else:
		_fingers[i] = "look"


func _up(i: int) -> void:
	match _fingers.get(i, ""):
		"stick":
			stick = Vector2.ZERO
		"fire":
			firing = false
	_fingers.erase(i)


func _ring(at: Vector2, r: float, color: Color, held: bool) -> void:
	draw_circle(at, r, Color(color, 0.34 if held else 0.14))
	draw_arc(at, r, 0, TAU, 40, Color(color, 0.75 if held else 0.42), unit() * 0.7)


func _draw() -> void:
	var u := unit()
	var walking := _fingers.values().has("stick")
	var base := _home if walking else _home_at()
	_ring(base, u * 14.0, Color(0.85, 0.88, 0.9), false)
	draw_circle(_at if walking else base, u * 6.0, Color(0.85, 0.88, 0.9, 0.5 if walking else 0.28))
	_ring(_fire_at(), u * 14.0, Color(1.0, 0.36, 0.2), firing)
	for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		draw_line(_fire_at() + d * u * 3.0, _fire_at() + d * u * 7.5, Color(1, 0.8, 0.7, 0.9), u)
	_ring(_use_at(), u * 9.0, Color(0.4, 0.9, 0.9), _fingers.values().has("use"))
	var c := _use_at()
	draw_rect(Rect2(c - Vector2(u * 3.0, u * 4.2), Vector2(u * 6.0, u * 8.4)), Color(0.8, 1, 1, 0.9), false, u * 0.7)
	draw_circle(c + Vector2(u * 1.5, 0), u * 0.7, Color(0.8, 1, 1, 0.9))
	_ring(_swap_at(), u * 8.0, Color(1.0, 0.75, 0.3), _fingers.values().has("swap"))
	for s: float in [-1.0, 1.0]:  # two arrows past each other
		var a := _swap_at() + Vector2(-s * u * 4.0, s * u * 1.8)
		var b := _swap_at() + Vector2(s * u * 4.0, s * u * 1.8)
		draw_line(a, b, Color(1, 0.9, 0.7, 0.9), u * 0.8)
		draw_line(b, b + Vector2(-s * u * 2.2, -u * 1.8), Color(1, 0.9, 0.7, 0.9), u * 0.8)
		draw_line(b, b + Vector2(-s * u * 2.2, u * 1.8), Color(1, 0.9, 0.7, 0.9), u * 0.8)
	var p := _pause_at()
	for x: float in [-2.2, 0.8]:
		draw_rect(Rect2(p + Vector2(u * x, -u * 3.0), Vector2(u * 1.5, u * 6.0)), Color(1, 1, 1, 0.6))
	var m := _map_at()
	draw_rect(Rect2(m - Vector2(u * 4.0, u * 3.0), Vector2(u * 8.0, u * 6.0)), Color(1, 1, 1, 0.6), false, u * 0.8)
	for x: float in [-1.4, 1.4]:  # a folded sheet
		draw_line(m + Vector2(u * x, -u * 3.0), m + Vector2(u * x, u * 3.0), Color(1, 1, 1, 0.6), u * 0.7)
