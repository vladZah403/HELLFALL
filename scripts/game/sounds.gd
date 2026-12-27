class_name Sounds
extends Node
## Plays short sounds from assets/sounds; several at once, each from its side, with the echo of the room. A free
## recording in assets/free (tools/free_sounds.py) goes before the sound of the same name, one of assets/own
## (tools/cut_sounds.py) before both. All may have takes:
## NAME_1, NAME_2 ...

const VOICES := 18
const SIDES := 4  # buses to the left and as many to the right
const WIDEST := 0.8
const ROOM := &"Room"
const DRY := ["click", "pickup", "key", "secret", "denied", "locked", "hurt", "heart", "pulse", "knock", "gasp", "ringing", "breath", "jab", "heal", "ammo", "armor", "arm", "craft"]  # not a sound of the room

var volume := 0.8
var echo: AudioEffectReverb
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _takes := {}  # the streams of a sound, the last played one at the end


func _ready() -> void:
	if AudioServer.get_bus_effect_count(0) == 0:  # shots, monsters and music together are too much for one channel
		var limit := AudioEffectHardLimiter.new()
		limit.ceiling_db = -0.5
		AudioServer.add_bus_effect(0, limit)
	if AudioServer.get_bus_index(ROOM) < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, ROOM)
		var e := AudioEffectReverb.new()
		e.predelay_msec = 24.0
		e.predelay_feedback = 0.1
		e.damping = 0.55
		e.hipass = 0.12
		e.wet = 0.0
		AudioServer.add_bus_effect(AudioServer.bus_count - 1, e)
	echo = AudioServer.get_bus_effect(AudioServer.get_bus_index(ROOM), 0)
	for i in range(-SIDES, SIDES + 1):
		if i == 0 or AudioServer.get_bus_index(_bus(i)) >= 0:
			continue
		var n := AudioServer.bus_count
		AudioServer.add_bus(n)
		AudioServer.set_bus_name(n, _bus(i))
		AudioServer.set_bus_send(n, ROOM)
		var p := AudioEffectPanner.new()
		p.pan = WIDEST * i / SIDES
		AudioServer.add_bus_effect(n, p)
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)


func _bus(i: int) -> StringName:
	return ROOM if i == 0 else StringName("Side%d" % i)


## `far`: metres to the player; quieter with the distance. `side`: -1 left, 1 right.
func play(id: String, far := 0.0, pitch := 1.0, side := 0.0) -> void:
	var loud := volume / (1.0 + far * 0.11)
	if loud < 0.02:
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _take(id)
	v.bus = &"Master" if id in DRY else _bus(roundi(clampf(side, -1.0, 1.0) * SIDES))
	v.volume_db = linear_to_db(loud)
	v.pitch_scale = pitch * randf_range(0.96, 1.05)
	v.play()


## Silence at once.
func hush() -> void:
	for v in _voices:
		v.stop()


## A recording that goes on and on, after its end from `back` seconds. It ends two samples early: the engine
## blends the last ones with what lies behind the end of the file, which is silence, and that clicks.
static func loop(path: String, back := 0.0) -> AudioStreamWAV:
	var s: AudioStreamWAV = load(path)
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_begin = roundi(back * s.mix_rate)
	s.loop_end = roundi(s.get_length() * s.mix_rate) - 2
	return s


## Never the same take twice in a row.
func _take(id: String) -> AudioStream:
	if not _takes.has(id):
		var found := []
		for folder: String in ["own", "free", "sounds"]:
			if found.is_empty():
				found = range(9).map(func(n: int) -> String: return "res://assets/%s/%s%s.wav" % [folder, id, "_%d" % n if n else ""])
				found = found.filter(func(path: String) -> bool: return ResourceLoader.exists(path))
		_takes[id] = found.map(func(path: String) -> AudioStream: return load(path))
	var all: Array = _takes[id]
	all.append(all.pop_at(randi() % maxi(1, all.size() - 1)))
	return all.back()
