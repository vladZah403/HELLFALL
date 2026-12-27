class_name Canister
extends Target
## An energy cell: a few hits, then it blows up and sets off its neighbours.

const BLAST := 4.2
const POWER := 80.0

const SHINE := Color(0.3, 0.8, 1.0)

var placed := false  # it has its light and its lamp
var quiet := false  # nothing about it moves or changes by itself
var fuse := -1.0  # seconds to the blast once it is broken
var _lamp: Lamps.Lamp


func place(at: Vector3) -> Canister:
	setup("res://assets/sprites/canister.png", 2, Pickup.FINE)
	embody("canister", fmod(at.x * 7.3 + at.z * 3.1, TAU))
	glowing(0.75)
	radius = 0.28
	height = 1.05
	hp = 22.0
	position = at
	return self


func hit(damage: float, delay := 0.0) -> void:
	hp -= damage
	flash_white()
	if hp <= 0.0 and fuse < 0.0:
		fuse = delay


## True: it is time to blow up.
func tick(dt: float, view: LevelView) -> bool:
	placed = true
	position.y = view.level.floor_h[view.level.cell_at(position)]
	show_frame(1 if fmod(view.time + position.x, 1.6) < 0.25 or fuse >= 0.0 else 0)
	if not _lamp:
		_lamp = view.lamps.small(position + Vector3.UP * 0.6, SHINE, 1.1, 2.6, "pulse", view.level.room[view.level.cell_at(position)])
	_lamp.node.position.y = position.y + 0.6
	view.shine_on(self, position + Vector3.UP * 0.5)
	fade_white(dt)
	if fuse >= 0.0:
		fuse -= dt
		return fuse <= 0.0
	return false


func put_out(view: LevelView) -> void:
	if _lamp:
		view.lamps.put_out(_lamp)
		_lamp = null
