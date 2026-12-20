class_name Canister
extends Target
## An energy cell: a few hits, then it blows up and sets off its neighbours.

const BLAST := 4.2
const POWER := 80.0

var fuse := -1.0  # seconds to the blast once it is broken


func place(at: Vector3) -> Canister:
	setup("res://assets/sprites/canister.png", 2, 0.75).glowing(0.8)
	radius = 0.28
	height = 1.05
	hp = 22.0
	position = at
	return self


func hit(damage: float, delay := 0.0) -> void:
	hp -= damage
	flash_white(0.65)
	if hp <= 0.0 and fuse < 0.0:
		fuse = delay


## True: it is time to blow up.
func tick(dt: float, view: LevelView) -> bool:
	position.y = view.level.floor_h[view.level.cell(position.x, position.z)]
	show_frame(1 if fmod(view.time + position.x, 1.6) < 0.25 or fuse >= 0.0 else 0)
	lit(view.light_at(position + Vector3.UP * 0.5), view.muzzle())
	fade_white(dt)
	if fuse >= 0.0:
		fuse -= dt
		return fuse <= 0.0
	return false
