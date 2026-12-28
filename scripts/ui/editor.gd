class_name Editor
extends Control
## F8 in the test mode: the game stands still, one flies through the level and moves, turns, copies, removes or adds what
## stands there. What was changed goes into a folder beside the game, as pairs: [the line of the level's file, the new one].
## Level.load_file puts it on again; tools/edits.py takes it over for good.

signal closed

const REACH := 14.0  # metres; farther away nothing is put down
const FLY := 6.0
const ROW := 8  # pictures beside each other in the list
const SHOWN := 4  # and rows
const KINDS := ["ВЕЩИ", "ТЕЛА", "ПРИПАСЫ", "ВРАГИ"]
const BOUND := ["reads", "plays", "starts", "vents", "sells"]  # these need more than a place

var folder := ""
var _b: Battle
var _camera: Camera3D
var _torch: Torch
var _marks: Array = []  # [was, now], either can be null
var _undo: Array = []  # [was, now, who it is]
var _aim: Billboard = null  # under the crosshair
var _held: Billboard = null
var _from: Variant = null  # the line of the held one, null: it is new
var _turn := 0.0  # of the held one, degrees
var _spot := Vector3.INF  # where it would stand
var _wrong := ""
var _said := ""
var _said_for := 0.0
var _yaw := 0.0
var _tilt := 0.0
var _list := false
var _kind := 0
var _at := 0
var _top := 0
var _all: Array = [[], [], [], []]
var _shade_in := 0.0
var _icons := {}  # what is in the list -> its first picture alone
var _loads := 0  # in this picture: a sheet of a monster takes a while


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false
	if folder == "":
		folder = Marker.beside("edits")
	Level.edits = folder
	Thing.knows("")
	Enemy.knows("")
	for id: String in Thing._all:
		if not BOUND.any(func(k: String) -> bool: return Thing._all[id].has(k)):
			_all[1 if Thing._all[id].has("body") or id.begins_with("gore_") else 0].append(id)
	_all[0].append("canister")
	var items: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	for id: String in items:
		if id != "tape" and not items[id].has("key") and ResourceLoader.exists("res://assets/sprites/%s.png" % id):
			_all[2].append(id)
	for id: String in Enemy._all:
		if not Enemy._all[id].has("attacks"):
			_all[3].append(id)


# ---------- what is kept ----------

static func _path(dir: String, level: String) -> String:
	return dir.path_join(level + ".json")


static func _load(dir: String, level: String) -> Array:
	if not FileAccess.file_exists(_path(dir, level)):
		return []
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(_path(dir, level)))
	return data["edits"] if data is Dictionary and data.get("edits") is Array else []


static func same(a: Variant, b: Variant) -> bool:
	return a is Array and b is Array and a[0] == b[0] and absf(a[1] - b[1]) < 0.02 and absf(a[2] - b[2]) < 0.02


## The changes of the player, put on a level as its file has it. What is in the file already is not put on twice.
static func amend(data: Dictionary, dir: String, level: String) -> void:
	for one: Array in _load(dir, level):
		var things: Array = data["things"]
		var no := -1
		for i in things.size():
			if same(things[i], one[0]):
				no = i
				break
		if no >= 0:
			if one[1] == null:
				things.remove_at(no)
			else:
				things[no] = one[1].duplicate()
		elif one[0] == null and not things.any(func(t: Array) -> bool: return same(t, one[1])):
			things.append(one[1].duplicate())


func _write() -> bool:
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	var f := FileAccess.open(_path(folder, _b.level.place), FileAccess.WRITE)
	if not f:
		return false
	f.store_string(JSON.stringify({"level": _b.level.place, "edits": _marks}, "  ", false))
	return true


## One more change, joined with what was done to the same thing before.
static func note(marks: Array, was: Variant, now: Variant) -> void:
	for one: Array in marks:
		if was != null and same(one[1], was):
			one[1] = now
			if one[0] == null and now == null or one[0] != null and now != null and str(one[0]) == str(now):
				marks.erase(one)
			return
	if was == null:  # it is put back where it was taken away
		for one: Array in marks:
			if one[1] == null and same(one[0], now):
				one[1] = now
				if str(one[0]) == str(now):
					marks.erase(one)
				return
	marks.append([was, now])


## The line of the level's file for one that stands there, or null: it came during the game.
func _line(one: Billboard) -> Variant:
	if one.has_meta("line"):
		return one.get_meta("line")
	if not one.has_meta("no"):
		return null
	var no: int = one.get_meta("no")
	var t: Array = _b.level.things[no].duplicate()
	if _b.level.aloft.has(no):
		t[0] = "^" + t[0]
	return t


## Why it has to stay as it is, or "".
func _bound(one: Billboard) -> String:
	var line: Variant = _line(one)
	if line == null:
		return "ЭТОГО НЕТ В ФАЙЛЕ УРОВНЯ"
	if one is Enemy:
		if one is Boss:
			return "БОССА НЕ ТРОГАЕМ"
		if line.size() > 4 and line[4] is String and line[4].rstrip("avrdc") != line[4]:
			return "ОН ИЗ ЗАСАДЫ, НЕ ТРОГАЕМ"
	if one is Pickup and (one as Pickup).data.has("key"):
		return "КАРТА НУЖНА ДЛЯ ПРОХОЖДЕНИЯ"
	if one is Thing and (one as Thing).def.has("starts"):
		return "НУЖНО ДЛЯ ПРОХОЖДЕНИЯ"
	if one is Canister and (one as Canister).hp <= 0.0 or one is Enemy and not (one as Enemy).alive() or one is Thing and (one as Thing).spent:
		return "УЖЕ СЛОМАНО: НАЧНИ УРОВЕНЬ ЗАНОВО"
	return ""


# ---------- in and out ----------

func open(b: Battle, camera: Camera3D, torch: Torch) -> void:
	if _b != b:
		_undo.clear()
	_b = b
	_camera = camera
	_torch = torch
	_marks = _load(folder, b.level.place)
	_yaw = camera.rotation.y
	_tilt = clampf(camera.rotation.x, -1.5, 1.5)
	_list = false
	_held = null
	_aim = null
	_said_for = 0.0
	visible = true


func close() -> void:
	_cancel()
	_b._about = Vector4(INF, 0, 0, 0)  # the things round the player are looked up anew
	_aim = null
	visible = false
	closed.emit()


func _say(what: String) -> void:
	_said = what
	_said_for = 2.5


# ---------- things ----------

func _make(line: Array, like := []) -> Billboard:
	var up := String(line[0]).begins_with("^")
	var id := String(line[0]).trim_prefix("^")
	var l := _b.level
	var at := Vector3(line[1], 0, line[2])
	at.y = l.floor_h[l.cell(at.x, at.z) + (l.deck if up else 0)]
	var one: Billboard
	if Enemy.knows(id):
		var e := Enemy.make(like[0] if like else id, at, float(line[3]) if line.size() > 3 else 0.0, _b, like[1] if like else "").harden(_b.plus)
		_b.enemies.append(e)
		_b._world.add_child(e)
		one = e
	else:
		one = _b.stand([id] + line.slice(1), at)
	one.set_meta("line", line)
	if one is Canister and not one in _b.scenery:
		(one as Canister).tick(0.0, _b.view)
	elif one is Pickup:
		(one as Pickup).tick(0.0, _b.view)
	else:
		_b.view.shine_on(one, one.position + Vector3.UP * 0.5)
	return one


func _drop(one: Billboard) -> void:
	if one is Canister:
		(one as Canister).put_out(_b.view)
	for list: Array in [_b.canisters, _b.scenery, _b.pickups, _b.enemies, _b.living, _b.around, _b._close]:
		for i in range(list.size() - 1, -1, -1):  # erase() complains of what is of another sort
			if is_same(list[i], one):
				list.remove_at(i)
	one.queue_free()


func _all_there() -> Array[Billboard]:
	var all: Array[Billboard] = []
	all.append_array(_b.canisters)
	all.append_array(_b.scenery)
	all.append_array(_b.enemies)
	all.append_array(_b.pickups)
	return all


func _who(one: Billboard) -> Array:
	return [(one as Enemy).id, (one as Enemy).elite] if one is Enemy else []


## From one line to another: the thing itself, the list and the file.
func _change(one: Billboard, was: Variant, now: Variant, like: Array, undoing := false) -> Billboard:
	if one:
		_drop(one)
	var new: Billboard = _make(now, like) if now != null else null
	note(_marks, was, now)
	if not undoing:
		_undo.append([was, now, like])
	if not _write():
		_say("НЕ ЗАПИСАНО В ФАЙЛ")
	return new


func undo() -> void:
	if _held:
		_cancel()
		return
	if _undo.is_empty():
		_say("ОТМЕНЯТЬ НЕЧЕГО")
		return
	var last: Array = _undo.pop_back()
	var one: Billboard = null
	if last[1] != null:
		for it in _all_there():
			if same(_line(it), last[1]):
				one = it
				break
	_change(one, last[1], last[0], last[2], true)
	_say("ОТМЕНЕНО")


static func turn_of(line: Array) -> float:
	for q: Variant in line.slice(3, 5):
		if q is float or q is int:
			return q
	return NAN


## The same line at another place, turned otherwise.
static func moved(line: Array, x: float, z: float, up: bool, degrees: float) -> Array:
	var id := String(line[0]).trim_prefix("^")
	var t := line.duplicate()
	t[0] = ("^" if up else "") + id
	t[1] = snappedf(x, 0.01)
	t[2] = snappedf(z, 0.01)
	if is_nan(degrees) or not (Thing.knows(id) or Enemy.knows(id)):
		return t
	var turn := snappedf(fposmod(degrees, 360.0), 1.0)
	if Thing.knows(id) and t.size() > 3 and t[3] is String:  # what it holds comes first
		t.resize(4)
		t.append(turn)
	elif t.size() > 3:
		t[3] = turn
	else:
		t.append(turn)
	return t


func _hold(one: Billboard, line: Variant, degrees: float) -> void:
	_held = one
	_from = line
	_turn = degrees
	_aim = null


func _degrees(one: Billboard) -> float:
	var t := turn_of(_line(one))
	return t if not is_nan(t) else rad_to_deg(one.solid.rotation.y) if one.solid else 0.0


func _take() -> void:
	var why := _bound(_aim)
	if why != "":
		_say(why)
		return
	_hold(_aim, _line(_aim), _degrees(_aim))


## A new one in the hand: it is no part of the level before it is put down.
func _fresh(line: Array, like := []) -> void:
	var here := _camera.position
	var l := _b.level
	if l.cell(here.x, here.z) < 0 or l.region[l.cell(here.x, here.z)] < 0:
		_say("СНАЧАЛА ВЕРНИСЬ В КОМНАТУ")
		return
	var degrees := turn_of(line)
	_hold(_make(moved(line, here.x, here.z, false, degrees), like), null, 0.0 if is_nan(degrees) else degrees)


func _cancel() -> void:
	if not _held:
		return
	var one := _held
	_held = null
	if _from == null:
		_drop(one)
	else:  # back to its place
		var line: Array = _from
		var like := _who(one)
		_drop(one)
		_make(line, like)


func _put() -> void:
	if not _spot.is_finite():
		_say("СЮДА НЕЛЬЗЯ")
		return
	var l := _b.level
	var up := l.deck > 0 and l.cell_at(_spot) >= l.deck
	var line: Array = _from if _from != null else _held.get_meta("line")
	var now := moved(line, _spot.x, _spot.z, up, _turn)
	for it in _all_there():  # two of a kind at one spot could not be told apart
		if it != _held and same(_line(it), now):
			_say("ЗДЕСЬ УЖЕ СТОИТ ТАКОЙ ЖЕ")
			return
	var one := _held
	_held = null
	if _from != null and str(_from) == str(now):
		_from = now
		_drop(one)
		_make(now, _who(one))
		return
	_change(one, _from, now, _who(one))
	_say("ПОСТАВЛЕНО")


func _remove() -> void:
	if _held:
		if _from == null:
			_cancel()
			return
		var one := _held
		_held = null
		_change(one, _from, null, _who(one))
	elif _aim:
		var why := _bound(_aim)
		if why != "":
			_say(why)
			return
		_change(_aim, _line(_aim), null, _who(_aim))
		_aim = null
	else:
		return
	_say("УБРАНО. Z ВЕРНЁТ")


func _copy() -> void:
	if not _aim or _held:
		return
	var why := _bound(_aim)
	if why != "":
		_say(why)
		return
	var line: Array = _line(_aim).duplicate()
	if is_nan(turn_of(line)):
		line = moved(line, line[1], line[2], false, _degrees(_aim))
	_fresh(line, _who(_aim))


## By a few centimetres, as seen from here.
func _nudge(way: Vector2) -> void:
	if _held or not _aim:
		return
	var why := _bound(_aim)
	if why != "":
		_say(why)
		return
	var yaw := snappedf(_yaw, PI / 2)
	var by := Vector2(way.x * cos(yaw) + way.y * sin(yaw), -way.x * sin(yaw) + way.y * cos(yaw)) * 0.05
	var line: Array = _line(_aim)
	var now := moved(line, line[1] + by.x, line[2] + by.y, String(line[0]).begins_with("^"), _degrees(_aim))
	if _b.level.region[_b.level.cell(now[1], now[2])] < 0:
		return
	_aim = _change(_aim, line, now, _who(_aim))


# ---------- each picture ----------

func tick(dt: float) -> void:
	var go := Vector3.ZERO
	if not _list:
		for k: Array in [[KEY_W, Vector3.FORWARD], [KEY_S, Vector3.BACK], [KEY_A, Vector3.LEFT], [KEY_D, Vector3.RIGHT]]:
			if Input.is_physical_key_pressed(k[0]):
				go += k[1]
	_camera.rotation = Vector3(_tilt, _yaw, 0)
	go = _camera.basis * go
	if not _list:
		go.y += float(Input.is_physical_key_pressed(KEY_SPACE)) - float(Input.is_physical_key_pressed(KEY_CTRL))
	fly(go * dt * FLY * (3.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0))
	_torch.tick(dt, false, 1.0)
	_said_for -= dt
	_look()
	_shade_in -= dt
	if _shade_in <= 0.0:
		_shade_in = 0.1
		_b.litter.shade(_all_there().map(func(one: Billboard) -> Array: return [one.position, one.get("radius") if one is Target else 0.2]), _camera.position)
	queue_redraw()


func fly(by: Vector3) -> void:
	_camera.position = (_camera.position + by).clamp(Vector3(1, -30, 1), Vector3(_b.level.w - 1, 40, _b.level.h - 1))


func _look() -> void:
	if _held:
		_spot = _find_spot()
		if _spot.is_finite():
			_held.position = _spot
			if _held.solid:
				_held.solid.rotation.y = deg_to_rad(_turn)
			elif _held is Enemy:
				(_held as Enemy).angle = deg_to_rad(_turn)
			if _held is Canister and (_held as Canister)._lamp:
				(_held as Canister)._lamp.node.position = _spot + Vector3.UP
		_wrong = _fault() if _spot.is_finite() else "СЮДА НЕЛЬЗЯ"
	elif not _list:
		_aim = Marker.under(_b, _camera)[1]


## On the floor under the crosshair; before a wall if that is looked at.
func _find_spot() -> Vector3:
	var l := _b.level
	var from := _camera.position
	var dir := -_camera.basis.z
	var wide := maxf(0.15, _held.get("radius") if _held is Target else 0.2)
	var hit := l.ray(from, dir, REACH)
	var at: Vector3 = from + dir * REACH if hit.is_empty() else hit["pos"]
	if not hit.is_empty() and hit["what"] == "wall":
		at += (hit["normal"] as Vector3) * (wide + 0.03)
	var c := l.cell_at(at + Vector3.UP * 0.05)
	if c < 0 or l.region[c] < 0:
		return Vector3.INF
	return Vector3(at.x, l.floor_h[c], at.z)


func _fault() -> String:
	var wide: float = _held.get("radius") if _held is Target else 0.2
	for i in 12:
		var q := _spot + Vector3(cos(TAU * i / 12), 0, sin(TAU * i / 12)) * wide * 0.7
		if not _b.level.is_open(q + Vector3.UP * 0.3):
			return "СТОИТ В СТЕНЕ"
		if absf(_b.level.floor_h[_b.level.cell_at(q + Vector3.UP * 0.05)] - _spot.y) > 0.05:
			return "СТОИТ НА КРАЮ"
	if wide > 0.0:
		for one in _all_there():
			if one != _held and one is Target and one.radius > 0.0 and absf(one.position.y - _spot.y) < 1.0 and Vector2(one.position.x - _spot.x, one.position.z - _spot.z).length() < (wide + one.radius) * 0.72:
				return "СТОИТ В ДРУГОМ ПРЕДМЕТЕ"
	return ""


# ---------- keys ----------

func handle(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if not _list and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_yaw -= e.relative.x * 0.0024
			_tilt = clampf(_tilt - e.relative.y * 0.0024, -1.5, 1.5)
		return
	if not e.is_pressed():
		return
	if _list:
		_choose(e)
		return
	if e is InputEventMouseButton:
		var step := 5.0 if e.shift_pressed else 15.0
		match e.button_index:
			MOUSE_BUTTON_LEFT:
				if _held:
					_put()
				elif _aim:
					_take()
			MOUSE_BUTTON_RIGHT:
				_cancel()
			MOUSE_BUTTON_WHEEL_UP:
				_rotate(step)
			MOUSE_BUTTON_WHEEL_DOWN:
				_rotate(-step)
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_UP:
				_nudge(Vector2(0, -1))
			KEY_DOWN:
				_nudge(Vector2(0, 1))
			KEY_LEFT:
				_nudge(Vector2(-1, 0))
			KEY_RIGHT:
				_nudge(Vector2(1, 0))
			_:
				if not e.echo:
					_key(e.physical_keycode)


func _key(code: int) -> void:
	match code:
		KEY_X, KEY_DELETE:
			_remove()
		KEY_C:
			_copy()
		KEY_Z:
			undo()
		KEY_F:
			_torch.switch()
		KEY_TAB, KEY_E:
			if not _held:
				_list = true
		KEY_ESCAPE:
			if _held:
				_cancel()
			else:
				close()


func _rotate(by: float) -> void:
	if _held:
		_turn += by
	elif _aim and not _aim is Pickup:
		var why := _bound(_aim)
		if why != "":
			_say(why)
			return
		var line: Array = _line(_aim)
		_aim = _change(_aim, line, moved(line, line[1], line[2], String(line[0]).begins_with("^"), _degrees(_aim) + by), _who(_aim))


func _choose(e: InputEvent) -> void:
	var n: int = _all[_kind].size()
	var to := _at
	if e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				to -= 1
			MOUSE_BUTTON_WHEEL_DOWN:
				to += 1
			MOUSE_BUTTON_LEFT:
				_pick()
				return
			MOUSE_BUTTON_RIGHT:
				_list = false
	elif e is InputEventKey:
		match e.physical_keycode:
			KEY_LEFT, KEY_A:
				to -= 1
			KEY_RIGHT, KEY_D:
				to += 1
			KEY_UP, KEY_W:
				to -= ROW
			KEY_DOWN, KEY_S:
				to += ROW
			KEY_TAB:
				_kind = (_kind + 1) % KINDS.size()
				_at = 0
				_top = 0
				return
			KEY_ENTER, KEY_KP_ENTER, KEY_E:
				if not e.echo:
					_pick()
				return
			KEY_ESCAPE:
				_list = false
	if to >= 0 and to < n:
		_at = to
	_top = clampi(_top, _at / ROW - SHOWN + 1, _at / ROW)


func _pick() -> void:
	_list = false
	_fresh([_all[_kind][_at], 0.0, 0.0] + ([] if _kind == 2 else [0.0]))


# ---------- the picture ----------

func _k() -> int:
	return clampi(int(size.x / Hud.WIDTH), 1, maxi(1, floori(size.y / 260.0)))


func _words(text: String, at: Vector2, color: Color, middle := false) -> void:
	var px := 8 * _k()
	if middle:
		at.x -= Hud.FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2
	draw_string(Hud.FONT, at + Vector2(_k(), _k()), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, 0.85))
	draw_string(Hud.FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


static func name_of(id: String) -> String:
	var said := String(Thing._all[id].get("name", "")).trim_prefix("ОБЫСКАТЬ: ") if Thing._all.has(id) else ""
	return id.to_upper().replace("_", " ") + ("" if said == "" else " (%s)" % said)


func _draw() -> void:
	if not _b:
		return
	var k := _k()
	var mid := size / 2
	if _list:
		_draw_list()
		return
	for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		draw_line(mid + d * 3 * k, mid + d * 7 * k, Color("c8f2ff"), k)
	var one := _held if _held else _aim
	if one:
		var bad := _held and _wrong != ""
		var why := "" if _held else _bound(one)
		var color := Color("ff6a4a") if bad else Color("9fe06a") if _held else Color("6a8791") if why != "" else Color("ffd08a")
		_frame(one, color)
		var id: Variant = one.get("id")
		_words(name_of(id if id else "canister"), mid + Vector2(0, 28) * k, color, true)
		if bad or why != "":
			_words(_wrong if bad else why, mid + Vector2(0, 40) * k, color, true)
	if _said_for > 0.0:
		_words(_said, Vector2(mid.x, 60 * k), Color("ffffff"), true)
	draw_rect(Rect2(0, 0, size.x, 16 * k), Color("0a1216"))
	_words("РЕДАКТОР  %s  ПРАВОК: %d" % [_b.level.place.to_upper(), _marks.size()], Vector2(8, 12) * k, Color("c8f2ff"))
	draw_rect(Rect2(0, size.y - 28 * k, size.x, 28 * k), Color("0a1216"))
	var help := ["ЛКМ ПОСТАВИТЬ  КОЛЕСО КРУТИТЬ  ПКМ ОТМЕНА", "X УБРАТЬ"] if _held else ["ЛКМ ВЗЯТЬ  КОЛЕСО КРУТИТЬ  СТРЕЛКИ СДВИНУТЬ  X УБРАТЬ", "C КОПИЯ  E НОВЫЙ  Z НАЗАД  F ФОНАРЬ  F8 ВЫХОД"]
	for i in 2:
		_words(help[i], Vector2(8 * k, size.y - (16 - 11 * i) * k), Color("9fc4ce"))


## A box round it as it is seen.
func _frame(one: Billboard, color: Color) -> void:
	var way := one.solid.global_transform if one.solid else Transform3D(Basis(), one.global_position)
	var box := one.solid.mesh.get_aabb() if one.solid else _room_of(one)
	var seen := Rect2()
	var whole := size / Vector2(_camera.get_viewport().get_visible_rect().size)
	for i in 8:
		var p := way * box.get_endpoint(i)
		if _camera.is_position_behind(p):
			return
		var at := _camera.unproject_position(p) * whole
		seen = Rect2(at, Vector2.ZERO) if i == 0 else seen.expand(at)
	draw_rect(seen.grow(2 * _k()), color, false, _k())


static func _room_of(one: Billboard) -> AABB:
	var wide: float = maxf(0.2, one.get("radius")) if one is Target else 0.25
	var tall: float = maxf(0.3, one.get("height")) if one is Target else 0.5
	return AABB(Vector3(-wide, 0, -wide), Vector3(wide * 2, tall, wide * 2))


func _draw_list() -> void:
	var k := _k()
	var cell := 44.0 * k
	var wide := Vector2(ROW * cell + 16 * k, SHOWN * cell + 58 * k)
	var from := ((size - wide) / 2).round()
	draw_rect(Rect2(from, wide).grow(2 * k), Color("59646b"))
	draw_rect(Rect2(from, wide), Color("0a1216"))
	var x := 8.0
	for i in KINDS.size():
		_words(KINDS[i], from + Vector2(x, 15) * k, Color("ffd08a") if i == _kind else Color("6a8791"))
		x += Hud.FONT.get_string_size(KINDS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x + 16
	var ids: Array = _all[_kind]
	_loads = 0
	for n in range(_top * ROW, mini(ids.size(), (_top + SHOWN) * ROW)):
		var box := Rect2(from + Vector2(8 * k + (n % ROW) * cell, 24 * k + (n / ROW - _top) * cell), Vector2(cell, cell)).grow(-k)
		draw_rect(box, Color("1d5c70") if n == _at else Color("142026"))
		_icon(ids[n], box.grow(-3 * k))
	_words(name_of(ids[_at]), from + Vector2(8 * k, wide.y - 20 * k), Color("ffffff"))
	_words("E ВЗЯТЬ  TAB РАЗДЕЛ  ESC НАЗАД   %d ИЗ %d" % [_at + 1, ids.size()], from + Vector2(8 * k, wide.y - 6 * k), Color("6a8791"))


func _icon(id: String, box: Rect2) -> void:
	if not _icons.has(id):
		if _loads >= 3:
			return  # in the next one
		_loads += 1
		_icons[id] = _first(id)
	var tex: Texture2D = _icons[id]
	if not tex:
		_words("?", box.get_center(), Color("6a8791"), true)
		return
	var part := tex.get_size()
	var zoom := minf(box.size.x / part.x, box.size.y / part.y)
	draw_texture_rect(tex, Rect2(box.get_center() - part * zoom / 2, part * zoom), false)


static func _first(id: String) -> Texture2D:
	var way := "res://assets/sprites/%s.png" % (Thing._all[id].get("looks", id) if Thing._all.has(id) else id)
	if not ResourceLoader.exists(way):
		return null
	var sheet := (load(way) as Texture2D).get_image()
	var part := sheet.get_size()
	if Enemy._all.has(id):
		var many: bool = Enemy._all[id].has("stride")
		part /= Vector2i(int(Enemy._all[id].get("columns", 30 if many else 16)), 9 if many else 8)
	else:
		part.x /= 2 if id == "canister" else int(Thing._all[id].get("frames", 1)) if Thing._all.has(id) else 1
	return ImageTexture.create_from_image(sheet.get_region(Rect2i(Vector2i.ZERO, part)))
