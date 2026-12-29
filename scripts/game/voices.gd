class_name Voices
extends Node
## Who speaks: the dispatcher in the helmet, the loudspeakers of the station, and the tapes that lie about. One at a time.
## data/voices.json has the words with their seconds and, for each level, what is said when. The recordings are in
## assets/own/voice, which is not in the repository: without them only the words are shown.
##
## A line of a level waits for all of these: `box` [x0, z0, x1, z1] the player has been in it (for a loudspeaker: is in it),
## `pressed` a lever, `after` another line, `wait` seconds since then, `kills`, `quiet` seconds without a fight. `unless`: not
## any more when this lever is pressed or this thing taken. `heard`: a tape to its end. `dark`: there is no current. `torch`: his
## lamp is on. `urgent`: also in a fight. `again`: so many times more. `sees`: this thing that can be taken is before his eyes.
## `late`: he may have left the box again. A fight that begins breaks the dispatcher off; he says it once more afterwards, if it
## still fits. A line with `file` is the beginning of that other recording. Whoever lurks waits until he has spoken, see Ambushes.

signal found(tape: String)  # for the first time

const BUS := &"Horn"
const APART := 40.0  # seconds from one announcement to the next voice before it
const AGAIN := 75.0  # until the same one comes again
const BACK := 0.8  # a tape goes on so long after the dispatcher has spoken
const LATER := ["box", "pressed", "heard", "dark"]  # what comes in its own time, not at the start of a level
const TOLD := 0.65  # with so much of it said he comes to the end also in a fight
const BREATH := 1.2  # seconds after his words before anybody jumps out
const SIGHT := 30.0  # metres
const CALM := 4.0  # seconds without a fight before a tape plays, or goes on

static var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/voices.json"))

var loudness := 1.0
var tapes: Array = []  # those that were ever found
var said: Array = []  # in this level

var line := ""  # what is heard now
var _t := 0.0
var _b: Battle
var _list: Array = []
var _ago := {}  # line -> seconds since it ended
var _met := {}  # number in the list -> it has been in the box
var _waited := {}  # number in the list -> seconds since it could be said
var _times := {}  # line -> how often
var _broken := []  # lines that were broken off once
var _spoke := BREATH  # seconds since the dispatcher
var _quiet := 0.0
var _silent := APART
var _level := ""
var _tape := []  # one that was broken off: [line, seconds]
var _posts: Array[Vector3] = []
var _held := false
var _dull: AudioEffectLowPassFilter
var torch := false  # it is on
var alone := false  # in a scene: only what speak() says
var _player := AudioStreamPlayer.new()


static func tape_ids() -> Array:
	return all["lines"].keys().filter(func(id: String) -> bool: return all["lines"][id]["kind"] == "tape")


func _ready() -> void:
	if AudioServer.get_bus_index(BUS) < 0:
		var n := AudioServer.bus_count
		AudioServer.add_bus(n)
		AudioServer.set_bus_name(n, BUS)
		if AudioServer.get_bus_index(Sounds.ROOM) >= 0:
			AudioServer.set_bus_send(n, Sounds.ROOM)
		AudioServer.add_bus_effect(n, AudioEffectLowPassFilter.new())
	_dull = AudioServer.get_bus_effect(AudioServer.get_bus_index(BUS), 0)
	add_child(_player)


## A level begins. `carry`: what was kept at its checkpoint; `once_more`: the player fell here.
func take(b: Battle, level: String, carry: Dictionary, once_more: bool) -> void:
	hush()
	_b = b
	_list = all["levels"].get(level, [])
	if carry.has("at"):  # nobody is greeted again in the middle of a level
		said = carry.get("voices", [])
		said = said.duplicate()
		for one: Dictionary in _list:
			if not LATER.any(func(q: String) -> bool: return one.has(q)) and not one["say"] in said:
				said.append(one["say"])
	elif not (once_more and level == _level):
		said = []
	_level = level
	_ago.clear()
	for id: String in said:
		_ago[id] = 0.0
	_met.clear()
	_waited.clear()
	_times.clear()
	_broken.clear()
	_spoke = BREATH
	_quiet = 0.0
	_silent = APART
	_posts.clear()
	for t in b.scenery + b.canisters.filter(func(c: Canister) -> bool: return c is Thing):
		if t.id == "loudspeaker":
			_posts.append(t.position + Vector3(0, 2.2, 0))


## A tape waits for the end of the fight.
func waits() -> bool:
	return not _tape.is_empty() and _quiet < CALM


## The player presses the key of a recorder, or finds a tape. The same once more: it stops.
func play_tape(id: String) -> void:
	if not all["lines"].has(id):
		return
	if not id in tapes:
		tapes.append(id)
		found.emit(id)
	if line == id:
		hush()
		return
	if (line != "" and all["lines"][line]["kind"] == "radio") or (_b and _b.in_danger()):
		_tape = [id, 0.0]  # after him, after the fight
		return
	_tape = []
	_begin(id)


func hush() -> void:
	line = ""
	_tape = []
	_player.stop()


## In a scene: this line now.
func speak(id: String) -> void:
	hush()
	_begin(id)
	if not id in said:
		said.append(id)


## The game stands still.
func hold(still: bool) -> void:
	if still != _held:
		_held = still
		_player.stream_paused = still


## [who, what, colour] for the lower edge of the picture, or [].
func words() -> Array:
	if line == "":
		return []
	var one: Dictionary = all["lines"][line]
	var kind: Dictionary = all["kinds"][one["kind"]]
	var text := ""
	for part: Array in one["says"]:
		if _t >= float(part[0]):
			text = part[1]
	return [one.get("who", kind["name"]), text, Color(kind["color"])] if text != "" else []


## Some more of the time; `fight`: monsters are after the player.
func tick(dt: float, fight: bool) -> void:
	_quiet = 0.0 if fight else _quiet + dt
	for id: String in _ago:
		_ago[id] += dt
	if fight and line != "" and all["lines"][line]["kind"] == "tape":  # nobody could listen now
		_tape = [line, maxf(0.0, _t - 1.0)]
		_end()
	if fight and not alone and _breaks():
		var was := line
		_broken.append(was)
		_end()
		said.erase(was)
		_ago.erase(was)
	var radio: bool = line != "" and all["lines"][line]["kind"] == "radio"
	_spoke = 0.0 if radio else _spoke + dt
	if _b:
		_b.talking = _spoke < BREATH
	if line != "":
		_t += dt
		if _t >= float(all["lines"][line]["long"]):
			_end()
	else:
		_silent += dt
		if not _tape.is_empty() and _silent > BACK and _quiet > CALM:
			var was := _tape
			_tape = []
			_begin(was[0], was[1])
	if alone:
		pass
	elif _b and _b.player.alive and not _b.finished:
		_look(dt, fight)
	elif _b and line != "" and all["lines"][line]["kind"] != "tape":
		hush()
	_set_loud()


## Only what was found, in the menu: nothing else happens.
func tick_alone(dt: float) -> void:
	if line != "":
		_t += dt
		if _t >= float(all["lines"][line]["long"]):
			hush()
	_player.volume_db = linear_to_db(maxf(0.0001, loudness))


func _look(dt: float, fight: bool) -> void:
	for i in _list.size():
		var one: Dictionary = _list[i]
		var id: String = one["say"]
		var horn: bool = all["lines"][id]["kind"] == "speaker"
		if id in said and not (horn and int(_times.get(id, 0)) in range(1, int(one.get("again", 0)) + 1) and float(_ago.get(id, 0.0)) > AGAIN):
			continue
		if one.has("unless") and _done(one["unless"]):
			said.append(id)
			_ago[id] = 0.0
			continue
		if horn and _b.goals.out:
			continue  # they have no current
		if not _may(i, one, horn):
			_waited[i] = 0.0
			continue
		_waited[i] = float(_waited.get(i, 0.0)) + dt
		if float(_waited[i]) < float(one.get("wait", 0.0)) or _quiet < float(one.get("quiet", 0.0)) or (fight and not one.has("urgent")):
			continue
		if not horn and not one.has("urgent") and _b.ambushes.busy():
			continue
		if line != "":
			var now: String = all["lines"][line]["kind"]
			if horn or now == "radio" or (now == "speaker" and not one.has("urgent")):
				continue
			if now == "tape":
				_tape = [line, maxf(0.0, _t - 1.0)]
		elif horn and (_silent < APART or not _tape.is_empty()):
			continue
		if not id in said:
			said.append(id)
		_times[id] = int(_times.get(id, 0)) + 1
		_begin(id)
		return


## The dispatcher stops when a fight begins, unless he is nearly through or it is about the fight.
func _breaks() -> bool:
	if line == "" or line in _broken or all["lines"][line]["kind"] != "radio" or _t > TOLD * float(all["lines"][line]["long"]):
		return false
	return _list.any(func(one: Dictionary) -> bool: return one["say"] == line and not one.has("urgent"))


## A thing that can be taken is before the eyes of the player.
func _in_sight(what: String) -> bool:
	var eye := _b.player.eye()
	var f := _b.player.forward()
	for i: Pickup in _b.pickups:
		var d := i.position - eye
		if i.id == what and d.length() < SIGHT and f.dot(Vector2(d.x, d.z).normalized()) > 0.75 and _b.level.sees(eye, i.position + Vector3(0, 0.5, 0)):
			return true
	return false


func _may(i: int, one: Dictionary, horn: bool) -> bool:
	if one.has("box"):
		var box: Array = one["box"]
		var p := _b.player.pos
		if p.x > box[0] and p.x < box[2] and p.z > box[1] and p.z < box[3]:
			_met[i] = true
		elif not one.has("late") or not _met.has(i):
			return false
	if one.has("sees") and not _in_sight(one["sees"]):
		return false
	if one.has("pressed") and not one["pressed"] in _b.level.pressed:
		return false
	if one.has("after") and not (one["after"] in said and line != one["after"]):
		return false
	if one.has("heard") and not (_ago.has(one["heard"]) and line != one["heard"]):
		return false
	if (one.has("dark") and not _b.goals.out) or (one.has("torch") and not torch):
		return false
	return _b.kills >= int(one.get("kills", 0))


## A lever that is pressed or a thing that is taken.
func _done(what: String) -> bool:
	return what in _b.level.pressed or what.trim_prefix("key_") in _b.arsenal.keys


func _begin(id: String, from := 0.0) -> void:
	line = id
	_t = from
	_silent = 0.0
	var path := "res://assets/own/voice/%s.ogg" % all["lines"][id].get("file", id)
	_player.stop()
	_player.stream = load(path) if ResourceLoader.exists(path) else null
	_player.bus = BUS if all["lines"][id]["kind"] == "speaker" else &"Master"
	if _player.stream:
		_player.play(from)
		_player.stream_paused = _held


func _end() -> void:
	_ago[line] = 0.0
	line = ""
	_silent = 0.0
	_player.stop()


func _set_loud() -> void:
	if line == "":
		return
	var loud := loudness
	match all["lines"][line]["kind"]:
		"speaker":  # from the nearest post; dull behind walls
			var near := 30.0
			var seen := false
			for at in _posts:
				var d := _b.far(at)
				if d < near:
					near = d
					seen = _b.level.sees(_b.player.eye(), at)
			loud *= 1.0 / (1.0 + near * 0.045)
			_dull.cutoff_hz = move_toward(_dull.cutoff_hz, 9000.0 if seen else 1500.0, 400.0)
	_player.volume_db = linear_to_db(maxf(0.0001, loud))
