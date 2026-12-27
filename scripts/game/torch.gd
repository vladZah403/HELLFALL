class_name Torch
extends SpotLight3D
## The lamp on the helmet: it lights a room, not a hall. A key switches it; when the current comes back it goes out by itself.

const POWER := 13.0
const WARMS := 6.0  # how fast it comes on

var on := false
var _out := false  # the current was gone a moment ago


func _init() -> void:
	spot_range = 18.0
	spot_angle = 33.0
	spot_angle_attenuation = 0.8
	spot_attenuation = 0.9
	light_color = Color("ffe9c4")
	light_energy = 0.0
	light_volumetric_fog_energy = 0.12
	position = Vector3(0.12, 0.1, 0.0)
	visible = false


func switch() -> void:
	on = not on


## `gone`: there is no current.
func tick(dt: float, gone: bool, time: float) -> void:
	if gone != _out:
		_out = gone
		if not gone:
			on = false
	var weak := 0.35 if fmod(time, 7.3) < 0.09 else 1.0
	light_energy = lerpf(light_energy, POWER * weak if on else 0.0, minf(1.0, dt * WARMS))
	visible = light_energy > 0.02
