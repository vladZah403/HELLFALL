class_name Boss
extends Enemy
## The warden of the core. Three attacks, each with its own wind-up: a blow of
## the claws, a fan of fire, and a stamp that sends a wave along the floor
## (pillars and raised plates keep it off). Gets quicker in three stages.

const F_OPEN := 12
const F_THROW := 13
const STAGES: Array[float] = [0.66, 0.33]  # shares of health at which the next one begins

var full := 1.0
var stage := 0

var _attack := "claws"
var _more := 0  # volleys still to come


func hit(damage: float, delay := 0.0) -> void:
	if not alive():
		return
	super(damage, delay)
	if not alive():
		_battle.boss_died(self)
		return
	while stage < STAGES.size() and hp < full * STAGES[stage]:
		stage += 1
		_more = 0
		_set_state(PAIN)
		_battle.voice(self, "pain")
		_battle.boss_stage(stage)


## Nothing distracts it from the player.
func provoke(_by: Enemy) -> void:
	wake()


func throw(by: Vector2) -> void:
	super(by * 0.15)


func tick(dt: float) -> void:
	super(dt)
	if state == STRIKE and _more > 0 and _t > 0.3:
		_more -= 1
		_t = 0.0
		_fan(0.5)


func _part(what: String) -> float:
	var own: Dictionary = def["attacks"][_attack]
	return float(own.get(what, def[what])) / (1.0 + stage * 0.18)


func _chase(to: Vector2, far: float, dt: float) -> void:
	_look -= dt
	if _rest <= 0.0 and _look <= 0.0:
		_look = 0.1
		if _sees():
			_attack = _choose(far)
			_set_state(WIND)
			_battle.voice(self, "attack")
			return
	_walk_to(to, far, dt)


func _choose(far: float) -> String:
	var odds := {"claws": 0.0, "fan": 0.6, "stamp": 0.4}
	if far < 3.8:
		odds = {"claws": 0.65, "fan": 0.0, "stamp": 0.35}
	elif far > 13.0:
		odds = {"claws": 0.0, "fan": 0.85, "stamp": 0.15}
	if _attack == "stamp":
		odds["stamp"] = 0.0  # never twice in a row
	var dice := randf() * (float(odds["claws"]) + float(odds["fan"]) + float(odds["stamp"]))
	for id: String in odds:
		dice -= float(odds[id])
		if dice <= 0.0 and float(odds[id]) > 0.0:
			return id
	return "claws" if far < 3.8 else "fan"


func _strike(to: Vector2, far: float) -> void:
	var own: Dictionary = def["attacks"][_attack]
	match _attack:
		"claws":
			_push += to.normalized() * 6.0
			if far < float(own["reach"]) and absf(prey().y - position.y) < 1.5 and _sees():
				_battle.player.damage(float(own["damage"]) * randf_range(0.85, 1.15))
		"fan":
			_more = stage
			_fan(0.0)
		"stamp":
			_battle.shockwave(position, float(own["damage"]), float(own["speed"]))


func _fan(shift: float) -> void:
	var own: Dictionary = def["attacks"]["fan"]
	var from := position + Vector3(0, height * 0.6, 0)
	var dir := (_battle.player.pos + Vector3(0, 1.0, 0) - from).normalized()
	var n := int(own["count"])
	for i in n:
		var d := dir.rotated(Vector3.UP, (i - (n - 1) / 2.0 + shift) * float(own["gap"]))
		_battle.bolt(self, from + d * 0.9, d, float(own["speed"]), float(own["damage"]), "fireball", 1.0)
	_battle.view.flash(from, 5.0, Color(0.9, 0.45, 0.16), 0.2)
	_battle.sounds.play("fire", _battle.far(position) * 0.5)


func _frame() -> int:
	if _attack == "fan" and state == WIND:
		return F_OPEN
	if _attack == "fan" and state == STRIKE:
		return F_THROW
	return super()
