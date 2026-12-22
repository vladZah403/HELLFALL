class_name Sounds
extends Node
## Plays short sounds from assets/sounds; several at once, each from its side. A recording in assets/own
## (tools/cut_sounds.py) goes before the sound of the same name, it may have takes: NAME_1, NAME_2 ...

const VOICES := 18
const SIDES := 4  # buses to the left and as many to the right
const WIDEST := 0.8

var volume := 0.8
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _takes := {}  # the streams of a sound, the last played one at the end


func _ready() -> void:
	if AudioServer.get_bus_effect_count(0) == 0:  # shots, monsters and music together are too much for one channel
		var limit := AudioEffectHardLimiter.new()
		limit.ceiling_db = -0.5
		AudioServer.add_bus_effect(0, limit)
	for i in range(-SIDES, SIDES + 1):
		if i == 0 or AudioServer.get_bus_index(_bus(i)) >= 0:
			continue
		var n := AudioServer.bus_count
		AudioServer.add_bus(n)
		AudioServer.set_bus_name(n, _bus(i))
		var p := AudioEffectPanner.new()
		p.pan = WIDEST * i / SIDES
		AudioServer.add_bus_effect(n, p)
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)


func _bus(i: int) -> StringName:
	return &"Master" if i == 0 else StringName("Side%d" % i)


## `far`: metres to the player; quieter with the distance. `side`: -1 left, 1 right.
func play(id: String, far := 0.0, pitch := 1.0, side := 0.0) -> void:
	var loud := volume / (1.0 + far * 0.11)
	if loud < 0.02:
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _take(id)
	v.bus = _bus(roundi(clampf(side, -1.0, 1.0) * SIDES))
	v.volume_db = linear_to_db(loud)
	v.pitch_scale = pitch * randf_range(0.96, 1.05)
	v.play()


## Never the same take twice in a row.
func _take(id: String) -> AudioStream:
	if not _takes.has(id):
		var own := range(9).map(func(n: int) -> String: return "res://assets/own/%s%s.wav" % [id, "_%d" % n if n else ""])
		var found := own.filter(func(path: String) -> bool: return ResourceLoader.exists(path))
		_takes[id] = (found if found else ["res://assets/sounds/%s.wav" % id]).map(func(path: String) -> AudioStream: return load(path))
	var all: Array = _takes[id]
	all.append(all.pop_at(randi() % maxi(1, all.size() - 1)))
	return all.back()
