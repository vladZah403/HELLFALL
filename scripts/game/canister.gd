class_name Canister
extends Billboard
## An energy cell: a few hits, then it blows up and sets off its neighbours.

const RADIUS := 0.28
const HEIGHT := 1.05
const BLAST := 4.2
const POWER := 70.0

var hp := 22.0
var fuse := -1.0  # seconds to the blast once it is broken


func place(at: Vector3) -> Canister:
	setup("res://assets/sprites/canister.png", 2, 0.75).glowing(0.8)
	position = at
	return self


func hit(damage: float, delay := 0.0) -> void:
	hp -= damage
	mat.set_shader_parameter("white", 0.65)
	if hp <= 0.0 and fuse < 0.0:
		fuse = delay


## True: it is time to blow up.
func tick(dt: float, view: LevelView) -> bool:
	position.y = view.level.floor_h[view.level.cell(position.x, position.z)]
	show_frame(1 if fmod(view.time + position.x, 1.6) < 0.25 or fuse >= 0.0 else 0)
	lit(view.light_at(position + Vector3.UP * 0.5), view.muzzle())
	mat.set_shader_parameter("white", maxf(0.0, float(mat.get_shader_parameter("white")) - dt * 6.0))
	if fuse >= 0.0:
		fuse -= dt
		return fuse <= 0.0
	return false


## Where a ray meets it, or -1.
func ray_hit(from: Vector3, dir: Vector3) -> float:
	var d := Vector2(dir.x, dir.z)
	var o := Vector2(from.x - position.x, from.z - position.z)
	var a := d.length_squared()
	if a < 1e-6:
		return -1.0
	var b := o.dot(d)
	var disc := b * b - a * (o.length_squared() - RADIUS * RADIUS)
	if disc < 0.0:
		return -1.0
	var t := (-b - sqrt(disc)) / a
	var y := from.y + dir.y * t - position.y
	return t if t > 0.0 and y >= -0.05 and y <= HEIGHT + 0.05 else -1.0
