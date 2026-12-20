class_name Music
extends AudioStreamPlayer
## Two loops that run side by side; a fight fades in over the calm one.

const CALM := 0
const FIGHT := 1
const HOLD := 4.0  # seconds the fight goes on after the last monster

var loudness := 0.6
var title := ""

var _heat := 0.0  # 0 calm, 1 fight
var _hold := 0.0
var _both := AudioStreamSynchronized.new()


func _ready() -> void:
	_both.stream_count = 2
	stream = _both


## Every level has its own pair: assets/music/NAME_calm.wav and NAME_fight.wav
func take(which: String) -> void:
	if which == title:
		return
	title = which
	stop()
	for i in 2:
		var s: AudioStreamWAV = load("res://assets/music/%s_%s.wav" % [which, ["calm", "fight"][i]])
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_begin = 0
		s.loop_end = int(round(s.get_length() * s.mix_rate))
		_both.set_sync_stream(i, s)
	_heat = 0.0
	_hold = 0.0
	_mix()
	play()


func follow(danger: bool, dt: float) -> void:
	_hold = HOLD if danger else _hold - dt
	_heat = move_toward(_heat, 1.0 if _hold > 0.0 else 0.0, dt * (1.6 if _hold > 0.0 else 0.4))
	_mix()


func _mix() -> void:
	volume_db = linear_to_db(maxf(0.0001, loudness * 0.8))
	_both.set_sync_stream_volume(CALM, linear_to_db(maxf(0.0001, cos(_heat * PI / 2))))
	_both.set_sync_stream_volume(FIGHT, linear_to_db(maxf(0.0001, sin(_heat * PI / 2))))
