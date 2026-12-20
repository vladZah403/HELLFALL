class_name Sounds
extends Node
## Plays short sounds from assets/sounds; several at once.

const VOICES := 10

var volume := 0.8
var _voices: Array[AudioStreamPlayer] = []
var _next := 0


func _ready() -> void:
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)


## `far`: metres to the player; quieter with the distance.
func play(id: String, far := 0.0, pitch := 1.0) -> void:
	var loud := volume / (1.0 + far * 0.11)
	if loud < 0.02:
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = load("res://assets/sounds/%s.wav" % id)
	v.volume_db = linear_to_db(loud)
	v.pitch_scale = pitch * randf_range(0.96, 1.05)
	v.play()
