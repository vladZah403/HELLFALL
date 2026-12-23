class_name Caller
extends Enemy
## Keeps away from the player and calls the dead back, one at a time. When it falls, they fall with it.

var _body: Enemy = null  # whom it calls just now
var _call_in := 2.0  # until it may call again


func tick(dt: float) -> void:
	_call_in -= dt
	super(dt)


func _chase(to: Vector2, far: float, dt: float) -> void:
	if _call_in <= 0.0 and not foe:
		_call_in = 0.5
		_body = _find()
		if _body:
			_set_state(WIND)
			_battle.voice(self, "attack")
			return
	super(to, far, dt)


## The nearest dead one it can see.
func _find() -> Enemy:
	var best: Enemy = null
	var near := float(def["calls"])
	for e in _battle.enemies:
		var d := e.position.distance_to(position)
		if e.can_rise() and d < near and _battle.level.sees(chest(), e.position + Vector3(0, 0.5, 0)):
			near = d
			best = e
	return best


func _strike(to: Vector2, far: float) -> void:
	var body := _body
	_body = null
	if not body:
		super(to, far)
		return
	_call_in = float(def["call_rest"])
	if body.can_rise():
		_battle.raised(body, self)


func _flinch() -> void:
	_body = null  # a hit breaks it off
	super()


func calling() -> Enemy:
	return _body if state == WIND else null
