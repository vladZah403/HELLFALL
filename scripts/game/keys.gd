class_name Keys
extends RefCounted
## Which key does what; the player changes it in the options. A key is its place on the keyboard (physical_keycode),
## a button of the mouse is less than 0. The arrows, Escape and 1-6 always do the same, if nothing else was put on them.

const ALL := [  # what it is for, its name in the options, the key at first
	["forward", "ВПЕРЁД", KEY_W], ["back", "НАЗАД", KEY_S], ["left", "ВЛЕВО", KEY_A], ["right", "ВПРАВО", KEY_D],
	["fire", "ОГОНЬ", -MOUSE_BUTTON_LEFT], ["second", "ВТОРОЙ ОГОНЬ", -MOUSE_BUTTON_RIGHT], ["bash", "УДАР, ПИЛА", KEY_F], ["use", "ДЕЙСТВИЕ", KEY_E],
	["jump", "ПРЫЖОК", KEY_SPACE], ["dash", "РЫВОК", KEY_SHIFT], ["slow", "МЕДЛЕННО", KEY_C], ["next", "СМЕНА ОРУЖИЯ", KEY_Q],
	["improve", "ДЕТАЛЬ", KEY_T], ["inspect", "ОСМОТР", KEY_R], ["map", "КАРТА", KEY_TAB], ["torch", "ФОНАРЬ", KEY_L], ["echo", "ЭХО", KEY_G],
]
const NAMES := {KEY_SPACE: "ПРОБЕЛ", KEY_SHIFT: "SHIFT", KEY_CTRL: "CTRL", KEY_ALT: "ALT", KEY_TAB: "TAB", KEY_ENTER: "ENTER", KEY_BACKSPACE: "BACKSP", KEY_CAPSLOCK: "CAPS",
	KEY_UP: "ВВЕРХ", KEY_DOWN: "ВНИЗ", KEY_LEFT: "СТР ВЛ", KEY_RIGHT: "СТР ВПР", -MOUSE_BUTTON_LEFT: "ЛКМ", -MOUSE_BUTTON_RIGHT: "ПКМ", -MOUSE_BUTTON_MIDDLE: "СКМ",
	-MOUSE_BUTTON_XBUTTON1: "МЫШЬ 4", -MOUSE_BUTTON_XBUTTON2: "МЫШЬ 5", KEY_QUOTELEFT: "Ё", KEY_COMMA: ",", KEY_PERIOD: ".", KEY_SLASH: "/", KEY_MINUS: "-", KEY_EQUAL: "=",
	KEY_BRACKETLEFT: "[", KEY_BRACKETRIGHT: "]", KEY_SEMICOLON: ";", KEY_APOSTROPHE: "'", KEY_BACKSLASH: "\\"}
const TAKEN := [KEY_ESCAPE, KEY_F11, KEY_META, KEY_PRINT]  # these cannot be given away

static var _of := {}


static func code(what: String) -> int:
	if _of.is_empty():
		reset()
	return _of[what]


static func reset() -> void:
	for one: Array in ALL:
		_of[one[0]] = one[2]


static func title(what: String) -> String:
	var c := code(what)
	return NAMES[c] if NAMES.has(c) else OS.get_keycode_string(c).to_upper() if c > 0 else "МЫШЬ %d" % -c


## The key or the button that this is, 0 for anything else.
static func pressed(e: InputEvent) -> int:
	if e is InputEventKey and e.pressed and not e.echo:
		return e.physical_keycode if e.physical_keycode else e.keycode
	if e is InputEventMouseButton and e.pressed and not e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT]:
		return -e.button_index
	return 0


## What this key is for, "" if it has nothing to do.
static func meaning(c: int) -> String:
	for one: Array in ALL:
		if c != 0 and code(one[0]) == c:
			return one[0]
	return ""


static func held(what: String) -> bool:
	var c := code(what)
	return Input.is_physical_key_pressed(c) if c > 0 else Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and Input.is_mouse_button_pressed(-c)


## One of those that always do the same.
static func spare(c: Key) -> bool:
	return Input.is_physical_key_pressed(c) and meaning(c) == ""


## Who had this key gets the old one of `what`.
static func put(what: String, c: int) -> bool:
	if c == 0 or c in TAKEN:
		return false
	var other := meaning(c)
	if other and other != what:
		_of[other] = code(what)
	_of[what] = c
	return true


static func pack() -> Dictionary:
	code("fire")
	return _of.duplicate()


static func unpack(had: Variant) -> void:
	reset()
	if had is Dictionary:
		for one: Array in ALL:
			var c: Variant = had.get(one[0])
			if c is int and c != 0 and not c in TAKEN:
				_of[one[0]] = c
		var codes := _of.values()
		if codes.any(func(c: int) -> bool: return codes.count(c) > 1):  # a file somebody has written in
			reset()
