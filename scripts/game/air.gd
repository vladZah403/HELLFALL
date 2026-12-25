class_name Air
extends Node
## What is heard in a place: the hum of its halls, the wind under the open sky, what boils near the player, now and
## then something far away, and the echo of the room. Loudness and sizes: data/config.json, "air".

const BEDS := {"dock": "hall", "lab": "machines", "plateau": "hall", "forge": "fire", "ice": "vault", "hell": "abyss"}
const LIQUIDS := {"acid": "brew", "slag": "brew", "ichor": "brew", "coolant": "flow"}
const FAR := {"dock": ["far_groan", "far_clank", "far_drip"], "lab": ["far_beeps", "far_drip", "far_clank"],
		"plateau": ["far_groan", "horn"], "forge": ["far_groan", "far_clank", "ladle", "gears"], "ice": ["far_groan", "far_drip", "ice", "horn"],
		"hell": ["far_groan", "scream", "horn"], "flesh": ["far_groan", "toll", "scream"]}
const STEPS := {"floor_grate": "step_metal", "floor_iron": "step_metal", "floor_lift": "step_metal", "floor_sand": "step_sand", "floor_snow": "step_sand",
		"crate": "step_wood", "acid": "step_wet", "slag": "step_wet", "ichor": "step_wet", "coolant": "step_wet"}
const REACH := 14  # metres a liquid is heard

var _conf := Config.of("air")
var _sounds: Sounds
var _level: Level
var _bed := AudioStreamPlayer.new()
var _wind := AudioStreamPlayer.new()
var _boil := AudioStreamPlayer.new()
var _steps_to := PackedByteArray()  # from a cell to the nearest liquid, on foot
var _sizes := PackedFloat32Array()  # of the rooms, cubic metres
var _flesh := false  # a place that lives
var gale := 0.0  # 0 the usual wind, 1 a squall
var _all := 0.0  # 0 silent, 1 as in the game
var _open := 0.0  # 1 under the sky
var _close := 0.0  # to a liquid
var _big := 0.0  # the room
var _next := 6.0  # seconds to the next sound from far away


func _init(sounds: Sounds) -> void:
	_sounds = sounds
	for p: AudioStreamPlayer in [_bed, _wind, _boil]:
		p.volume_db = -80.0
		add_child(p)


func take(level: Level) -> void:
	_level = level
	_put(_bed, BEDS[level.music])
	_put(_wind, "wind")
	_flesh = level.music == "forge" and level.legend.any(func(d: Dictionary) -> bool: return d.get("floor_tex", "") == "ichor")
	_sizes.resize(level.w * level.h)
	_sizes.fill(0.0)
	_steps_to.resize(level.w * level.h)
	_steps_to.fill(REACH)
	var todo := PackedInt32Array()
	for c in level.w * level.h:
		if level.region[c] < 0:
			continue
		if level.room[c] >= 0:
			_sizes[level.room[c]] += level.ceil_h[c] - level.floor_h[c]
		var liquid: String = LIQUIDS.get(level.legend[level.kind[c]].get("floor_tex", ""), "")
		if liquid:
			_put(_boil, liquid)
			_boil.pitch_scale = 0.62 if level.music in ["forge", "hell"] else 1.0
			_steps_to[c] = 0
			todo.append(c)
	var i := 0
	while i < todo.size():
		var c := todo[i]
		i += 1
		for n: int in [c - 1, c + 1, c - level.w, c + level.w]:
			if n >= 0 and n < _steps_to.size() and level.region[n] >= 0 and _steps_to[n] > _steps_to[c] + 1:
				_steps_to[n] = _steps_to[c] + 1
				todo.append(n)


## `fight`: how loud the music of a fight is, 0 to 1. Without a player (a menu) it all fades out.
func follow(on: bool, p: Vector3, fight: float, dt: float) -> void:
	_all = move_toward(_all, 1.0 if on else 0.0, dt * (0.7 if on else 1.6))
	var c := _level.cell(p.x, p.z)
	if c >= 0 and _level.region[c] >= 0:
		var out := _level.sky_over(c)
		_open = move_toward(_open, 1.0 if out else 0.0, dt * 0.9)
		_close = move_toward(_close, 1.0 - float(_steps_to[c]) / REACH, dt * 0.9)
		if _level.room[c] >= 0:
			var size := clampf(log(maxf(1.0, _sizes[_level.room[c]] / _conf["small"])) / log(_conf["huge"] / _conf["small"]), 0.0, 1.0)
			_big = move_toward(_big, size, dt * 1.5)
			_echo(_big, 1.0 - _open)
	var loud := _sounds.volume * _all * (1.0 - fight * float(_conf["give_way"]))
	_say(_bed, "bed", loud * cos(_open * PI / 2))
	_wind.pitch_scale = 1.0 + 0.22 * gale
	_say(_wind, "wind", loud * sin(_open * PI / 2) * (1.0 + 1.2 * gale))
	_say(_boil, "liquid", loud * _close * _close)
	if on:
		_next -= dt
		if _next <= 0.0:
			_next = randf_range(_conf["every"][0], _conf["every"][1])
			if fight < 0.1:
				var some: Array = FAR["flesh" if _flesh else _level.music]
				_sounds.play(some.pick_random(), _conf["far"], randf_range(0.75, 1.15), randf_range(-1.0, 1.0))


## What a step sounds like at this place.
func step(p: Vector3) -> String:
	var c := _level.cell(p.x, p.z)
	if c < 0 or p.y > _level.floor_h[c] + 0.05:
		return "step"
	return STEPS.get(_level.def_at(p).get("floor_tex", ""), "step")


func _echo(size: float, walls: float) -> void:
	var e := _sounds.echo
	if e:
		e.room_size = lerpf(_conf["room"][0], _conf["room"][1], size)
		e.wet = lerpf(_conf["echo"][0], _conf["echo"][1], size) * walls


func _put(p: AudioStreamPlayer, id: String) -> void:
	var free := "res://assets/free/air_%s.wav" % id
	var s := Sounds.loop(free if ResourceLoader.exists(free) else "res://assets/sounds/air_%s.wav" % id)
	if p.stream != s:
		p.stream = s


func _say(p: AudioStreamPlayer, id: String, loud: float) -> void:
	loud *= float(_conf[id])
	if loud > 0.002 and p.stream:
		p.volume_db = linear_to_db(loud)
		if not p.playing:
			p.play(randf() * p.stream.get_length())
	elif p.playing:
		p.stop()
