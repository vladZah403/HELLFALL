class_name Sounds
extends Node
## Plays short sounds from assets/sounds; several at once, each from its side.

const VOICES := 18
const SIDES := 4  # buses to the left and as many to the right
const WIDEST := 0.8

var volume := 0.8
var _voices: Array[AudioStreamPlayer] = []
var _next := 0


func _ready() -> void:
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
	v.stream = load("res://assets/sounds/%s.wav" % id)
	v.bus = _bus(roundi(clampf(side, -1.0, 1.0) * SIDES))
	v.volume_db = linear_to_db(loud)
	v.pitch_scale = pitch * randf_range(0.96, 1.05)
	v.play()
