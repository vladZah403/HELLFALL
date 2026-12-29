class_name Story
extends Control
## What is told: the pages of the terminals, and the ride in the cage from one level to the next (see Ride): over its
## picture the corporal says what he thinks, then the level begins by itself. The game stands still meanwhile. The words come letter by letter; a key shows the rest of them, the next one goes on. After the end of
## the game there is no ride: in the dark the radio calls, as it did in the beginning, then the names come on black.

signal closed
signal called  # now the radio

const NAME := 3.6  # seconds of each piece of the names
const DARK := 1.4  # and of nothing before the radio
const CALL := 5.2
const BEFORE := 1.5  # seconds of the ride before he speaks
const AFTER := 1.6
const AGAIN := 2.5  # so long a second key goes on
const SPEED := 34.0  # letters a second
const LINE := 13.0  # from one to the next, in pixels of `k`

static var _all := {}

var _page := {}
var _scene := {}
var _t := 0.0
var _k := 2
var _ride: Ride  # the picture of the ride, only while there is one
var radio := false  # it calls, or he speaks
var _asked := -9.0  # when a key was pressed while he spoke
var words := []  # what it says, see Voices.words()
var grade: Material  # the same as over the game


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
	if not names():
		_ride = Ride.make(_scene, grade)
		add_child(_ride)
	_open()


## What is heard in this scene, see Voices.
func voice() -> String:
	return "di_end_call" if names() else _scene.get("voice", "")


func _spoken() -> float:
	return BEFORE + float(Voices.all["lines"][voice()]["long"])


func names() -> bool:
	return _scene.has("names")


## When the last of the names has gone.
func _out() -> float:
	return DARK + CALL + NAME * _scene["names"].size()


func _open() -> void:
	radio = false
	_asked = -9.0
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
	if names():
		return _t > _out()
	if voice() != "":
		return _t > _spoken()
	return _said() >= _letters()


func _said() -> int:
	return int(maxf(0.0, _t - (0.7 if not _scene.is_empty() else 0.15)) * SPEED)


## A key: first the rest of the words, then on.
func press() -> void:
	if _t < 0.25 or names() and _t < DARK + CALL:  # nobody misses the radio by a key
		return
	if voice() != "" and not names() and not all_said() and _t > _asked + AGAIN:  # a shot that came too late does not cut him short
		_asked = _t
		return
	if not all_said() and (names() or voice() == ""):
		_t = _out() if names() else _letters() / SPEED + 1.0
		queue_redraw()
		return
	visible = false
	closed.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not visible and _ride:
		_ride.queue_free()
		_ride = null


func _process(dt: float) -> void:
	if visible:
		_t += dt
		if names():
			var now := _t > DARK and _t < DARK + CALL
			if now and not radio:
				called.emit()
			radio = now
			if _t > _out() + 1.0:
				visible = false
				closed.emit()
		elif voice() != "":
			var now := _t > BEFORE and _t < _spoken()
			if now and not radio:
				called.emit()
			radio = now
			if _t > _spoken() + AFTER:
				visible = false
				closed.emit()
		if _ride:
			_ride.at(_t, dt)
		queue_redraw()


func _draw() -> void:
	_k = clampi(int(size.x / Hud.WIDTH), 1, maxi(1, roundi(size.y / 250.0)))
	if names():
		_draw_names()
	elif _scene.is_empty():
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


## One after the other on black; the first line of each is small.
func _draw_names() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK)
	if radio and not words.is_empty():
		_say(words[0], Vector2(size.x / 2, size.y * 0.8 - 14 * _k), Color(words[2], 0.6), true)
		_say(words[1], Vector2(size.x / 2, size.y * 0.8), Color("e8dcc4"), true)
	var now := _t - DARK - CALL
	if now < 0.0 or _t >= _out():
		return
	var part: Array = _scene["names"][int(now / NAME)]
	var u := fmod(now, NAME)
	var seen := smoothstep(0.0, 0.6, u) * (1.0 - smoothstep(NAME - 0.7, NAME - 0.1, u))
	var at := Vector2(size.x / 2, (size.y - part.size() * (LINE + 3.0) * _k) / 2)
	for i in part.size():
		_say(part[i], at, Color(Color("8fdcff") if i == 0 and part.size() > 1 else Color("e8dcc4"), seen * (0.75 if i == 0 else 1.0)), true)
		at.y += (LINE + 3.0) * _k


## The picture is made by Ride; here are the bars above and below it and the words.
func _draw_ride() -> void:
	var spoken := voice() != ""
	var said := _wrapped(words[1]) if spoken and radio and not words.is_empty() else PackedStringArray()
	var low := maxf(size.y * 0.24, (LINE * (2 if spoken else _lines().size()) + 14.0) * _k)
	var top := size.y - low
	draw_rect(Rect2(0, 0, size.x, size.y * 0.07), Color.BLACK)
	for i in 12:  # it gets dark softly above the words
		draw_rect(Rect2(0, top - (12 - i) * 2.0 * _k, size.x, 2.0 * _k), Color(0, 0, 0, (i + 1) / 12.0 * 0.8))
	draw_rect(Rect2(0, top, size.x, low), Color(0, 0, 0, 0.88))
	if spoken:
		for i in said.size():
			_say(said[i], Vector2(size.x / 2, top + (low - LINE * _k * said.size()) / 2 + LINE * _k * i), Color("e8dcc4"), true)
		if _t < _asked + AGAIN:
			var hint := "ЕЩЁ РАЗ: ДАЛЬШЕ"
			_say(hint, Vector2(size.x - (hint.length() * 8 + 10) * _k, size.y - 14 * _k), Color("ffb84a"))
		_veil(top)
		return
	_tell(Vector2(size.x / 2, top + (low - LINE * _k * _lines().size()) / 2), Color("e8dcc4"), true)
	_veil(top)
	if all_said() and fmod(_t, 1.0) < 0.65:
		_say(">", Vector2(size.x - 18 * _k, size.y - 14 * _k), Color("ffb84a"))


## So that no line is wider than the picture.
func _wrapped(text: String) -> PackedStringArray:
	var rows := PackedStringArray([""])
	for w in text.split(" "):
		if rows[-1] != "" and Hud.FONT.get_string_size(rows[-1] + " " + w, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * _k).x > size.x * 0.8:
			rows.append(w)
		else:
			rows[-1] += (" " if rows[-1] != "" else "") + w
	return rows


## Dark at first, between two views, and when he has spoken.
func _veil(top: float) -> void:
	var veil := maxf(maxf(1.0 - _t * 1.6, 0.0), Ride.blink(_t))
	if voice() != "":
		veil = maxf(veil, smoothstep(_spoken() + 0.4, _spoken() + AFTER - 0.1, _t))
	if veil > 0.0:
		draw_rect(Rect2(Vector2.ZERO, Vector2(size.x, top)), Color(0, 0, 0, veil))
