class_name Flyer
extends Enemy
## Hangs in the air out of reach of claws, circles the player and dives through
## them. Ledges and slag do not stop it, walls and pillars do.

const HOVER := 1.9  # how far above the player's floor it hangs
const NEAR := 5.5  # it circles about this far away

var _beat := randf() * 4.0  # of the wings
var _dive := Vector3.ZERO
var _struck := false
var _placed := false


func paths() -> Flow:
	return _battle.air


func tick(dt: float) -> void:
	_beat += dt * (8.0 if state == SLEEP else 15.0)
	super(dt)
	if state == STRIKE:
		_fly_on(dt)


func _chase(to: Vector2, far: float, dt: float) -> void:
	_look -= dt
	if _rest <= 0.0 and _look <= 0.0 and far < float(def["reach"]) and _may_strike():
		_look = 0.1
		if _sees():
			_wind_up()
			return
	_walk_to(to, far, dt)


func _walk_to(to: Vector2, far: float, dt: float) -> void:
	if foe or far > 12.0 or not _sees():
		super(to, far, dt)
		return
	_side_for -= dt
	if _side_for <= 0.0:
		_side_for = randf_range(1.2, 3.0)
		_side = -_side
	var ahead := to / maxf(far, 0.01)
	var was := position
	_go((Vector2(-ahead.y, ahead.x) * _side + ahead * clampf((far - NEAR) * 0.5, -1.0, 1.0)).normalized(), speed, dt, true)
	if Vector2(position.x - was.x, position.z - was.z).length() < speed * dt * 0.25:
		_side = -_side  # a wall: round the other way
	_face(to.angle(), dt)


func _is_ledge(_to: Vector3) -> bool:
	return false


## Aims at where its prey is now: a step aside is enough to get out of the way.
func _strike(_to: Vector2, _far: float) -> void:
	var mark := prey() + Vector3(0, 0.75, 0)
	_dive = (mark - position - Vector3(0, height * 0.5, 0)).normalized() * float(def["dive"])
	_struck = false


func _fly_on(dt: float) -> void:
	var level := _battle.level
	var was := position
	position = level.slide(position, Vector2(_dive.x, _dive.z) * dt, radius, height, 0.1)
	var c := level.cell(position.x, position.z)
	position.y = clampf(position.y + _dive.y * dt, level.floor_h[c] + 0.15, maxf(level.floor_h[c] + 0.15, level.ceil_h[c] - height - 0.1))
	var at := prey()
	var d := Vector2(at.x - position.x, at.z - position.z)
	var wide := foe.radius if foe else Player.RADIUS
	var tall := foe.height if foe else Player.TALL
	if not _struck and d.length() < radius + wide + 0.2 and position.y < at.y + tall and position.y + height > at.y:
		_struck = true
		var hurt := float(def["damage"]) * randf_range(0.8, 1.2)
		if foe:
			foe.provoke(self)
			foe.hit(hurt * 1.5)
		else:
			_battle.player.damage(hurt, position)
	if d.dot(Vector2(_dive.x, _dive.z)) < 0.0:
		_dive.y = move_toward(_dive.y, 4.0, 30.0 * dt)  # past it and up again
	if Vector2(position.x - was.x, position.z - was.z).length() < Vector2(_dive.x, _dive.z).length() * dt * 0.4:
		_set_state(CHASE)  # into a wall
		_rest = _part("rest")


func _keep_apart(dt: float) -> void:
	if state != STRIKE:
		super(dt)


func _rest_on_floor(dt: float) -> void:
	if not alive():
		super(dt)
		return
	if state == STRIKE and not held:
		return
	var level := _battle.level
	var c := level.cell(position.x, position.z)
	var low := level.floor_h[c]
	var high := level.ceil_h[c]
	var aim := low + 1.3
	if state != SLEEP:
		aim = prey().y + HOVER
		var next: int = paths().way(position).get("next", -1)
		if next >= 0 and not _sees():  # over the ledge or under the lintel that comes next
			low = maxf(low, level.floor_h[next])
			if level.ceil_h[next] > level.floor_h[next] + height:
				high = minf(high, level.ceil_h[next])
			aim = low + 1.2
	if held:  # drawn down to the cutter
		aim = prey().y + 0.55
	aim = maxf(minf(aim + sin(_beat * 0.35) * 0.14, high - height - 0.12), low + 0.2)
	position.y = maxf(move_toward(position.y, aim, dt * 4.0) if _placed else aim, level.floor_h[c] + 0.02)  # a step came up under it
	_placed = true


func _frame() -> int:
	return int(_beat) % 4 if state in [SLEEP, ALERT, CHASE] else super()


func _step() -> float:
	return fposmod(_beat / 4.0, 1.0)


func _rest_body(dt: float) -> void:
	beast.act("walk", 0.0, dt, _step())
