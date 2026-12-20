class_name Weapon
extends RefCounted
## The weapon in hand: how often it fires and which frame it shows.

var id := "pistol"
var title := "ПИСТОЛЕТ"
var damage := 14.0
var crit := 0.15
var crit_damage := 2.2
var pause := 0.28
var reach := 60.0
var spread := 0.012
var frame_times: Array[float] = [0.05, 0.11, 0.2]  # flash, smaller flash, back in place

var _since := 9.0


func tick(dt: float) -> void:
	_since += dt


func fire() -> bool:
	if _since < pause:
		return false
	_since = 0.0
	return true


func frame() -> int:
	for i in frame_times.size():
		if _since < frame_times[i]:
			return i + 1
	return 0


func roll_damage() -> float:
	return damage * randf_range(0.85, 1.15) * (crit_damage if randf() < crit else 1.0)
