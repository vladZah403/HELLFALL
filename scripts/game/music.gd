class_name Music
extends AudioStreamPlayer
## Two loops that run side by side; a fight fades in over the calm one. A level may have a song for its
## fights (data/config.json, "music"): it breaks in at once, stops after the fight and goes on in the next one.
## The music of a fight is as strong as the fight: against one monster it is dull and holds back, against many it opens up.

const CALM := 0
const FIGHT := 1
const BUS := &"Fight"
const HOLD := 4.0  # seconds the fight goes on after the last monster

var loudness := 0.6
var _under := 1.0  # it steps back while somebody speaks
var title := ""
var song := AudioStreamPlayer.new()

var _heat := 0.0  # 0 calm, 1 fight
var _song_heat := 0.0
var _hold := 0.0
var quiet := 0.0  # 1: not to be heard, see Wound
var force := 1.0  # how strong the fight is, see Battle.heat
var _dull: AudioEffectLowPassFilter
var _both := AudioStreamSynchronized.new()
var _conf := Config.of("music")
var _phrase := 0.0
var _at := 0.0  # where the song stopped


func _ready() -> void:
	_both.stream_count = 2
	stream = _both
	if AudioServer.get_bus_index(BUS) < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, BUS)
		AudioServer.add_bus_effect(AudioServer.bus_count - 1, AudioEffectLowPassFilter.new())
	_dull = AudioServer.get_bus_effect(AudioServer.get_bus_index(BUS), 0)
	song.bus = BUS
	add_child(song)


## Every level has its own pair: assets/music/NAME_calm.wav and NAME_fight.wav
func take(which: String) -> void:
	if which == title:
		return
	title = which
	stop()
	for i in 2:
		_both.set_sync_stream(i, Sounds.loop("res://assets/music/%s_%s.wav" % [which, ["calm", "fight"][i]]))
	song.stop()
	song.stream = null
	var own: String = _conf["songs"].get(which, "")
	if own and ResourceLoader.exists("res://assets/own/%s.wav" % own):
		song.stream = Sounds.loop("res://assets/own/%s.wav" % own, _conf[own]["back"])
		_phrase = _conf[own]["phrase"]
		_at = 0.0
	_heat = 0.0
	_song_heat = 0.0
	_hold = 0.0
	_mix()
	play()


func follow(danger: bool, dt: float, strong := 1.0) -> void:
	if danger:  # up in a second, down in four: it does not flutter
		force = strong if _hold <= 0.0 else move_toward(force, strong, dt * (1.0 if strong > force else 0.25))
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


func under(speaks: bool, dt: float) -> void:
	_under = move_toward(_under, 0.5 if speaks else 1.0, dt * 1.2)


## How loud the music of the fight is now, 0 to 1.
func fight() -> float:
	return sin((_song_heat if song.stream else _heat) * PI / 2)


func _next_phrase() -> float:
	var next := ceilf(_at / _phrase - 0.05) * _phrase
	return next if next < song.stream.get_length() - 0.5 * _phrase else _conf[_conf["songs"][title]]["back"]


func _mix() -> void:
	volume_db = _db(loudness * 0.8 * _under * (1.0 - quiet))
	var open := sqrt(force)
	_dull.cutoff_hz = 1500.0 * pow(13.0, open)  # up to 19500: all of it
	song.volume_db = _db(loudness * 0.8 * _under * (1.0 - quiet) * fight() * lerpf(0.6, 1.0, open))
	_both.set_sync_stream_volume(CALM, _db(cos(_heat * PI / 2)))
	_both.set_sync_stream_volume(FIGHT, _db(0.0 if song.stream else fight() * lerpf(0.6, 1.0, open)))


func _db(loud: float) -> float:
	return linear_to_db(maxf(0.0001, loud))
