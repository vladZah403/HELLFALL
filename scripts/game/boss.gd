class_name Boss
extends Enemy
## The warden of the core. Three attacks, each with its own wind-up: a blow of
## the claws, a fan of fire, and a stamp that sends a wave along the floor
## (pillars and raised plates keep it off). Gets quicker in three stages.

const F_OPEN := 12
const F_THROW := 13
const STAGES: Array[float] = [0.66, 0.33]  # shares of health at which the next one begins

var stage := 0

var _attack := "claws"
var _more := 0  # volleys still to come
var _halo: Billboard  # it turns behind its head
var _turned := 0.0

static var _rings: Array = []  # where that is in each of its pictures, metres of the figure: right, up, ahead


func hit(damage: float, delay := 0.0) -> void:
	if not alive():
		return
	super(damage, delay)
	if not alive():
		if _halo:
			_battle.litter.burst([Litter.EMBER], 24, _halo.position, 5.0, 1.0, 1.0, 1.0)
			_halo.queue_free()
			_halo = null
		_battle.boss_died(self)
		return
	while stage < STAGES.size() and hp < full * STAGES[stage]:
		stage += 1
		_more = 0
		_set_state(PAIN)
		_battle.voice(self, "pain")
		_battle.boss_stage(stage)
		if def.has("blinks"):
			_battle.blink(self)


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
		if _attack == "halo":
			_round(0.5 * (_more % 2))
		else:
			_fan(0.5)
	if alive() and def.has("ring"):
		_turn_ring(dt)


## Its body is cleared away: the ring does not stay in the air.
func _exit_tree() -> void:
	if is_instance_valid(_halo):
		_halo.queue_free()


## Gold and fire behind its head: the angrier it is, the faster it turns; before it throws its fire all round it races.
func _turn_ring(dt: float) -> void:
	if _rings.is_empty():
		_rings = JSON.parse_string(FileAccess.get_file_as_string("res://data/halo.json"))
	var zoom := 64.0 / float(def["pixels"])  # of the figure
	if not _halo:
		_halo = Billboard.new().setup("res://assets/sprites/halo.png", 12, 32.0 / float(def["pixels"]), true)
		get_parent().add_child(_halo)
	var busy := _attack == "halo" and (state == WIND or state == STRIKE)
	_turned += dt * (5.0 + 5.0 * stage + (22.0 if busy else 0.0))
	var at: Array = _rings[clampi(_frame(), 0, _rings.size() - 1)]
	var f := Vector2.from_angle(angle)
	_halo.position = position + Vector3(f.y * at[0] + f.x * at[2], at[1], -f.x * at[0] + f.y * at[2]) * zoom
	var eye := _battle.player.pos
	var to := Vector2(eye.x - position.x, eye.z - position.z).normalized()
	var faces := to.dot(f)
	_halo.tell("slim", maxf(0.12, absf(faces)))
	# the picture of the body is flat and its head leans out of it: the ring is behind that picture, or before it when one stands at its back
	var ahead := (_halo.position - position).dot(Vector3(to.x, 0.0, to.y))
	_halo.moved(Vector3(to.x, 0.0, to.y) * ((0.2 if faces < -0.2 else -0.2) - ahead))
	_halo.show_frame(int(_turned) % 12)
	_halo.glowing(0.75 + 0.35 * stage + (0.8 if busy else 0.0))
	_battle.view.shine_on(_halo, position + Vector3.UP)
	_halo.visible = visible


func _part(what: String) -> float:
	var own: Dictionary = def["attacks"].get(_attack, {})
	return float(own.get(what, def[what])) / (1.0 + stage * 0.12)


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
	if def.has("odds"):
		var some := (def["odds"] as Dictionary).duplicate()
		for id: String in some.keys():
			if int((def["attacks"].get(id, {}) as Dictionary).get("stage", 0)) > stage:
				some.erase(id)
		return _throw_dice(some)
	var odds := {"claws": 0.0, "fan": 0.6, "stamp": 0.4}
	if far < 3.8:
		odds = {"claws": 0.65, "fan": 0.0, "stamp": 0.35}
	elif far > 13.0:
		odds = {"claws": 0.0, "fan": 0.85, "stamp": 0.15}
	if _attack == "stamp":
		odds["stamp"] = 0.0  # never twice in a row
	if stage >= int((def["attacks"].get("rain", {}) as Dictionary).get("stage", 9)) and _attack != "rain":
		odds["rain"] = 0.35
	return _throw_dice(odds)


func _throw_dice(odds: Dictionary) -> String:
	if def.has("odds") and _attack != "fan":
		odds.erase(_attack)  # never twice in a row
	var sum := 0.0
	for id: String in odds:
		sum += float(odds[id])
	var dice := randf() * sum
	for id: String in odds:
		dice -= float(odds[id])
		if dice <= 0.0 and float(odds[id]) > 0.0:
			return id
	return "fan"


func _strike(to: Vector2, far: float) -> void:
	var own: Dictionary = def["attacks"][_attack]
	match _attack:
		"claws":
			_push += to.normalized() * 6.0
			if far < float(own["reach"]) and absf(prey().y - position.y) < 1.5 and _sees():
				_battle.player.damage(float(own["damage"]) * randf_range(0.85, 1.15), position)
		"fan":
			_more = stage
			_fan(0.0)
		"halo":
			_more = int(own["volleys"]) + stage - 1
			_round(0.0)
		"rain":
			_battle.rain(int(own["count"]) + stage * 2, float(own["damage"]))
		"call":
			_battle.summon(self, int(own["count"]) + stage)
		"stamp":
			_battle.shockwave(position, float(own["damage"]), float(own["speed"]))


## Fire from the ring to all sides, the gaps move from volley to volley.
func _round(shift: float) -> void:
	var own: Dictionary = def["attacks"]["halo"]
	var from := position + Vector3(0, 1.2, 0)  # so low that a pillar or a jump helps
	var n := int(own["count"])
	for i in n:
		var d := Vector3.RIGHT.rotated(Vector3.UP, (i + shift) * TAU / n + angle)
		_battle.bolt(self, from + d * 0.9, d, float(own["speed"]), float(own["damage"]), "fireball", float(own["wide"]))
	_battle.view.flash(position + Vector3(0, height, 0), 7.0, Color(1.0, 0.55, 0.16), 0.25)
	_battle.noise("fire", position, 0.4)


func _fan(shift: float) -> void:
	var own: Dictionary = def["attacks"]["fan"]
	var from := position + Vector3(0, height * 0.6, 0)
	var dir := (_battle.player.pos + Vector3(0, 1.0, 0) - from).normalized()
	var n := int(own["count"])
	for i in n:
		var d := dir.rotated(Vector3.UP, (i - (n - 1) / 2.0 + shift) * float(own["gap"]))
		_battle.bolt(self, from + d * 0.9, d, float(own["speed"]), float(own["damage"]), "fireball", float(own["wide"]))
	_battle.view.flash(from, 5.0, Color(0.9, 0.45, 0.16), 0.2)
	_battle.noise("fire", position, 0.5)


func _frame() -> int:
	if _moves == MANY:
		return super()
	if _attack == "fan" and state == WIND:
		return F_OPEN
	if _attack == "fan" and state == STRIKE:
		return F_THROW
	return super()
