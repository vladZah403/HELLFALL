class_name Music
extends AudioStreamPlayer
## Two loops that run side by side; a fight fades in over the calm one. A level may have a song for its
## fights (data/config.json, "music"): it breaks in at once, stops after the fight and goes on in the next one.

const CALM := 0
const FIGHT := 1
const HOLD := 4.0  # seconds the fight goes on after the last monster

var loudness := 0.6
var title := ""
var song := AudioStreamPlayer.new()

var _heat := 0.0  # 0 calm, 1 fight
var _song_heat := 0.0
var _hold := 0.0
var _both := AudioStreamSynchronized.new()
var _conf := Config.of("music")
var _phrase := 0.0
var _at := 0.0  # where the song stopped


func _ready() -> void:
	_both.stream_count = 2
	stream = _both
	add_child(song)


## Every level has its own pair: assets/music/NAME_calm.wav and NAME_fight.wav
func take(which: String) -> void:
	if which == title:
		return
	title = which
	stop()
	for i in 2:
		_both.set_sync_stream(i, _loop("res://assets/music/%s_%s.wav" % [which, ["calm", "fight"][i]]))
	song.stop()
	song.stream = null
	var own: String = _conf["songs"].get(which, "")
	if own and ResourceLoader.exists("res://assets/own/%s.wav" % own):
		song.stream = _loop("res://assets/own/%s.wav" % own, _conf[own]["back"])
		_phrase = _conf[own]["phrase"]
		_at = 0.0
	_heat = 0.0
	_song_heat = 0.0
	_hold = 0.0
	_mix()
	play()


func follow(danger: bool, dt: float) -> void:
	_hold = HOLD if danger else _hold - dt
	var hot := _hold > 0.0
	_heat = move_toward(_heat, 1.0 if hot else 0.0, dt * (1.6 if hot else 0.4))
	_song_heat = move_toward(_song_heat, 1.0 if hot else 0.0, dt * (14.0 if hot else 0.4))
	if song.stream:
		if hot and not song.playing:
			song.play(_next_phrase())
		elif song.playing and _song_heat <= 0.0:
			_at = song.get_playback_position()
			song.stop()
	_mix()


## How loud the music of the fight is now, 0 to 1.
func fight() -> float:
	return sin((_song_heat if song.stream else _heat) * PI / 2)


func _loop(path: String, back := 0.0) -> AudioStreamWAV:
	var s: AudioStreamWAV = load(path)
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_begin = roundi(back * s.mix_rate)
	s.loop_end = roundi(s.get_length() * s.mix_rate)
	return s


func _next_phrase() -> float:
	var next := ceilf(_at / _phrase - 0.05) * _phrase
	return next if next < song.stream.get_length() - 0.5 * _phrase else _conf[_conf["songs"][title]]["back"]


func _mix() -> void:
	volume_db = _db(loudness * 0.8)
	song.volume_db = _db(loudness * 0.8 * fight())
	_both.set_sync_stream_volume(CALM, _db(cos(_heat * PI / 2)))
	_both.set_sync_stream_volume(FIGHT, _db(0.0 if song.stream else fight()))


func _db(loud: float) -> float:
	return linear_to_db(maxf(0.0001, loud))
