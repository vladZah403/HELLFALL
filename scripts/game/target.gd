class_name Target
extends Billboard
## Something a shot can hit: an upright cylinder with health.

var radius := 0.3
var height := 1.0
var hp := 1.0

var _pale_for := 0.0
var _fight := Config.of("fight")


func hit(_damage: float, _delay := 0.0) -> void:
	pass


## Struck: it is pale for a moment, its outline stays dark.
func flash_white() -> void:
	_pale_for = float(_fight["pale_seconds"])
	mat.set_shader_parameter("white", float(_fight["pale"]))


func fade_white(dt: float) -> void:
	if _pale_for > 0.0:
		_pale_for -= dt
		if _pale_for <= 0.0:
			mat.set_shader_parameter("white", 0.0)


## Where a ray meets it, or -1.
func ray_hit(from: Vector3, dir: Vector3) -> float:
	var d := Vector2(dir.x, dir.z)
	var o := Vector2(from.x - position.x, from.z - position.z)
	var a := d.length_squared()
	if a < 1e-6:
		return -1.0
	if o.length() < radius:  # right up against it: nothing to aim past
		var y0 := from.y + dir.y * 0.1 - position.y
		return 0.1 if y0 >= -0.3 and y0 <= height + 1.0 else -1.0
	var b := o.dot(d)
	var disc := b * b - a * (o.length_squared() - radius * radius)
	if disc < 0.0:
		return -1.0
	var t := (-b - sqrt(disc)) / a
	var y := from.y + dir.y * t - position.y
	if t > 0.0 and y > height + 0.05 and dir.y < 0.0:  # over the edge and down onto its back
		t = (position.y + height - from.y) / dir.y
		return t if (o + d * t).length() < radius else -1.0
	return t if t > 0.0 and y >= -0.05 and y <= height + 0.05 else -1.0
