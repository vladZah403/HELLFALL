class_name Weapon
extends RefCounted
## One weapon: its numbers from data/weapons.json and what its picture shows now.

static var _all := {}

var id := ""
var slot := 1
var title := ""
var damage := 1.0
var pellets := 1
var spread := 0.0
var pause := 0.3
var reach := 60.0
var ammo := ""  # empty: never runs dry
var cost := 1
var crit := 0.0
var crit_damage := 1.0
var pierce := false
var lobs := false  # throws a charge that flies in an arc and blows up
var blast := 0.0  # how far that reaches
var times: Array = []  # seconds each frame after the shot is shown
var light := 0.7
var kick := 0.0
var noise := 20.0
var jolt := 0.0  # how far the view jumps, radians
var case := false  # throws out a cartridge case
var case_from: Array = [0.16, -0.16, -0.45]  # where it appears in the world: metres right, up and back from the eye

var _since := 9.0


static func make(which: String) -> Weapon:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/weapons.json"))
	var w := Weapon.new()
	w.id = which
	var d: Dictionary = _all[which]
	for k: String in d:
		w.set(k, d[k])
	return w


func tick(dt: float) -> void:
	_since += dt


## Seconds since the last shot.
func since() -> float:
	return _since


func ready_to_fire() -> bool:
	return _since >= pause


func fire() -> void:
	_since = 0.0


func frame() -> int:
	var t := _since
	for i in times.size():
		t -= float(times[i])
		if t < 0.0:
			return i + 1
	return 0


func frames() -> int:
	return times.size() + 1


func roll_damage() -> float:
	return damage * randf_range(0.85, 1.15) * (crit_damage if randf() < crit else 1.0)
