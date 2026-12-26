class_name Rat
extends Billboard
## Small life along the walls: sits, runs a bit, flees from whoever comes near.

const SPEED := 3.2

var _level: Level
var _way := Vector2.ZERO
var _for := 0.0  # seconds this goes on
var _t := randf() * 5.0


static func make(level: Level, at: Vector3) -> Rat:
	var r := Rat.new()
	r.setup("res://assets/sprites/rat.png", 4, 0.5)
	r.embody("rat", randf() * TAU)
	r.position = at
	r._level = level
	return r


func tick(dt: float, view: LevelView, eye: Vector3) -> void:
	_t += dt
	_for -= dt
	var from := Vector2(position.x - eye.x, position.z - eye.z)
	var afraid := from.length() < 3.6
	if _for <= 0.0 or afraid and _way == Vector2.ZERO:
		_for = randf_range(0.4, 1.4)
		_way = Vector2.ZERO
		if afraid:
			_way = from.normalized().rotated(randf_range(-0.7, 0.7))
		elif randf() < 0.5:
			_way = Vector2.from_angle(randf() * TAU)
	if _way != Vector2.ZERO:
		var next := position + Vector3(_way.x, 0, _way.y) * SPEED * dt
		var ahead := next + Vector3(_way.x, 0, _way.y) * 0.25
		var c := _level.cell(ahead.x, ahead.z)
		if c < 0 or _level.region[c] < 0 or absf(_level.floor_h[c] - position.y) > 0.1 or _level.legend[_level.kind[c]].has("hurt") or _level.regions[_level.region[c]].mover:
			_way = _way.rotated(PI * 0.5 if randf() < 0.5 else -PI * 0.5)  # along the wall
		else:
			position = next
	var side := Vector2(-from.y, from.x).dot(_way)
	if side != 0.0:
		tell("mirror", float(side > 0.0))
	if solid and _way != Vector2.ZERO:
		solid.rotation.y = lerp_angle(solid.rotation.y, atan2(_way.x, _way.y), minf(1.0, dt * 14.0))
	show_frame(2 + int(_t * 14.0) % 2 if _way != Vector2.ZERO else int(_t * 1.5) % 2)
	view.shine_on(self, position + Vector3(0, 0.15, 0))
