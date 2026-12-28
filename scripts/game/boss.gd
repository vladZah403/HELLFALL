class_name Boss
extends Enemy
## A boss: the warden of the core, the bishop, the one under the ice. The warden has three attacks, each with its own wind-up: a blow of
## the claws, a fan of fire, and a stamp that sends a wave along the floor
## (pillars and raised plates keep it off). Gets quicker in three stages.
## Each has a trick of its own that can be turned against it. The warden runs at the player: who leads it into a pillar or a wall
## has it reeling and soft. The bishop puts out the light: hits on its ring bring it back. The one under the ice breaks the floor the player stands on.

const F_OPEN := 12
const F_THROW := 13
const STAGES: Array[float] = [0.66, 0.33]  # shares of health at which the next one begins

var _round_it := 0.0  # seconds it still goes round what is in its way
var stage := 0

var _attack := "claws"
var _more := 0  # volleys still to come
var _beam: MeshInstance3D  # what the eye in its chest looks with
var _gaze := 0.0  # where to, an angle
var _burns := 0.0
var _halo: Billboard  # it turns behind its head
var _turned := 0.0

var stunned := 0.0  # seconds it reels
var night := 0.0  # seconds the light stays out
var _way_to := Vector2.ZERO  # where it runs
var _met := false  # the player has been run over
var _owes := 0.0  # damage until the light is back
var _dusk := 0.0  # until it can put the light out again
var _hops := 0.0

const SOFT := 1.7  # so much more hurts it while it reels

static var _rings: Array = []  # where that is in each of its pictures, metres of the figure: right, up, ahead


func hit(damage: float, delay := 0.0) -> void:
	if not alive():
		return
	if stunned > 0.0:
		damage *= SOFT
	super(damage, delay)
	if night > 0.0:
		_owes -= damage
		if _owes <= 0.0 or not alive():
			_dawn(alive())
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
	if stunned > 0.0 and alive():
		stunned -= dt
		_t = 0.0
		if state != PAIN:
			_set_state(PAIN)
		_way = int(_breath * 1.6) % 2
		_sway = Vector2(sin(_breath * 3.1), cos(_breath * 2.3)) * 0.09
		tell("dazed", 0.0 if stunned <= 0.0 else 0.6 + 0.4 * sin(_breath * 9.0))
	super(dt)
	_dusk -= dt
	if night > 0.0:
		_darken(dt)
	if alive() and _attack == "charge":
		_run(dt)
	if state == STRIKE and _more > 0 and _t > 0.3:
		_more -= 1
		_t = 0.0
		if _attack == "halo":
			_round(0.5 * (_more % 2))
		else:
			_fan(0.5)
	if alive() and def.has("ring"):
		_turn_ring(dt)
	_look_hard(dt)


## Its body is cleared away: the ring does not stay in the air.
func _exit_tree() -> void:
	if night > 0.0 and _battle.view:
		_battle.ambushes.gloom = 1.0
	if is_instance_valid(_halo):
		_halo.queue_free()


## Gold and fire behind its head: the angrier it is, the faster it turns; before it throws its fire all round it races.
func _turn_ring(dt: float) -> void:
	if _rings.is_empty():
		_rings = JSON.parse_string(FileAccess.get_file_as_string("res://data/halo.json"))
	var zoom := 64.0 / float(def["pixels"])  # of the figure
	if not _halo:
		_halo = Billboard.new().setup("res://assets/sprites/halo.png", 1, 32.0 / float(def["pixels"]), true)
		_halo.embody("halo", 0.0)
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
	if not beast:
		_halo.moved(Vector3(to.x, 0.0, to.y) * ((0.2 if faces < -0.2 else -0.2) - ahead))
	if _halo.solid:
		_halo.solid.basis = Basis(Vector3.UP, atan2(f.x, f.y)) * Basis(Vector3.BACK, _turned / 12.0 * TAU / 6.0) * Basis.from_scale(Vector3.ONE * zoom)
	_halo.glowing(0.75 + 0.35 * stage + (0.8 if busy else 0.0) + (1.6 if night > 0.0 else 0.0))
	_battle.view.shine_on(_halo, position + Vector3.UP)
	_halo.visible = visible


## Head down, straight on, until something stops it.
func _run(dt: float) -> void:
	var foot := position + Vector3(0, 0.2, 0)
	if state == WIND:
		if randf() < dt * 30.0:
			_battle.litter.burst([Litter.EMBER], 2, foot, 3.0, 0.6, 1.0, 1.0)
		return
	if state != STRIKE:
		return
	var own: Dictionary = def["attacks"]["charge"]
	var was := position
	var step := float(own["speed"]) * dt
	for c: Canister in _battle.canisters.duplicate():
		var gap := Vector2(c.position.x - position.x, c.position.z - position.z)
		if gap.length() > radius + c.radius + step or gap.dot(_way_to) < 0.0 or absf(c.position.y - position.y) > 1.5:
			continue
		var t := c as Thing
		if t and t.def.has("falls") and not t.spent:
			_battle.fell(t)
			_crash(float(own["reels"][1]))
			return
		c.hit(500.0)
	for e in _battle.enemies:
		if e != self and e.alive() and Vector2(e.position.x - position.x, e.position.z - position.z).length() < radius + e.radius + 0.2 and absf(e.position.y - position.y) < 1.5:
			e.hit(200.0)
	_go(_way_to, float(own["speed"]), dt, false)
	if randf() < dt * 40.0:
		_battle.litter.burst([Litter.EMBER], 2, foot, 3.0, 0.6, 1.0, 1.0)
	var p := _battle.player
	if not _met and p.alive and Vector2(p.pos.x - position.x, p.pos.z - position.z).length() < radius + Player.RADIUS + 0.35 and absf(p.pos.y - position.y) < 1.6:
		_met = true
		p.damage(float(own["damage"]), position)
		p.vel += (_way_to + _way_to.orthogonal() * (1.0 if randf() < 0.5 else -1.0)).normalized() * 13.0
		_battle.shook.emit(0.8)
	if Vector2(position.x - was.x, position.z - was.z).length() < step * 0.4:
		var wall: Dictionary = _battle.level.ray(position + Vector3(0, 1.2, 0), Vector3(_way_to.x, 0, _way_to.y), radius + 1.2)
		if wall.is_empty():  # an edge: it stops in time
			_set_state(CHASE)
			_rest = 0.4
		else:
			_crash(float(own["reels"][0]))


func _crash(seconds: float) -> void:
	_battle.noise("slam", position, 0.1, 0.8)
	_battle.voice(self, "pain")
	_battle.shook.emit(maxf(0.3, 1.0 - _battle.far(position) / 26.0))
	_battle.litter.burst([Litter.SCRAP], 14, position + Vector3(_way_to.x, 2.0, _way_to.y), 4.0, 4.0, 1.3)
	_reels(seconds, "ОН ОГЛУШЁН: БЕЙ!")


func _reels(seconds: float, says: String) -> void:
	stunned = seconds
	_attack = ""
	_more = 0
	_rest = seconds + 0.5
	_set_state(PAIN)
	_battle.said.emit(says, 2.0)


## Only its ring shines, now here, now there.
func _darken(dt: float) -> void:
	var own: Dictionary = def["attacks"]["night"]
	night -= dt
	_battle.ambushes.gloom = move_toward(_battle.ambushes.gloom, 0.1, dt * 1.8)
	_hops -= dt
	if _hops <= 0.0 and state == CHASE and stunned <= 0.0:
		_hops = float(own["blinks"])
		_battle.blink(self)
	if night <= 0.0:
		_dawn(false)


func _dawn(won: bool) -> void:
	night = 0.0
	_battle.ambushes.gloom = 1.0
	_battle.view.flash(position + Vector3(0, height, 0), 16.0, Color(1.5, 1.2, 0.8), 0.6)
	if won:
		_battle.noise("crack", position, 0.3, 0.6)
		_reels(float(def["attacks"]["night"]["reels"]), "СВЕТ ВЕРНУЛСЯ: БЕЙ!")


func _move_body() -> void:
	if _attack == "charge" and state == STRIKE and beast:
		var dt := clampf(_age - _moved_at, 0.0, 0.1)
		_moved_at = _age
		_look_round(dt)
		beast.turn_to(_yaw)
		beast.act("walk", 0.0, dt, _step())
		return
	super()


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
	if _stood > 2.0 and not _sees():  # too wide for a corner on its way
		_stood = 0.0
		if def.has("blinks"):
			_battle.blink(self)
			return
		_round_it = 0.8
		_side = -_side
	if _round_it > 0.0:
		_round_it -= dt
		_go(to.normalized().rotated(PI / 2.0 * _side), speed, dt, false)
		return
	_walk_to(to, far, dt)


func _choose(far: float) -> String:
	if def.has("odds"):
		var some := (def["odds"] as Dictionary).duplicate()
		if far > float(def.get("near", 0.0)):
			some.erase("claws")
		for id: String in some.keys():
			if int((def["attacks"].get(id, {}) as Dictionary).get("stage", 0)) > stage:
				some.erase(id)
		if night > 0.0 or _dusk > 0.0:
			some.erase("night")
		if some.has("break") and not _battle.loose_floor():
			some.erase("break")
		return _throw_dice(some)
	var odds := {"claws": 0.0, "fan": 0.6, "stamp": 0.4}
	if far < 3.8:
		odds = {"claws": 0.65, "fan": 0.0, "stamp": 0.35}
	elif far > 13.0:
		odds = {"claws": 0.0, "fan": 0.85, "stamp": 0.15}
	if _attack == "stamp":
		odds["stamp"] = 0.0  # never twice in a row
	if far > 5.0 and _attack != "charge" and _dusk <= 0.0 and absf(prey().y - position.y) < 0.8:
		odds["charge"] = 0.7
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
		"charge":
			_way_to = to.normalized()
			_met = false
			_dusk = 7.0
			_battle.noise("slam", position, 0.6, 1.3)
		"night":
			night = float(own["seconds"])
			_owes = float(own["owes"])
			_dusk = float(own["again"])
			_hops = float(own["blinks"])
			_battle.noise("steam", position, 0.2, 0.5)
			_battle.said.emit("СВЕТ ПОГАС: СТРЕЛЯЙ В НИМБ", 3.0)
		"break":
			_battle.crumble(float(own["warns"]))
		"gaze":
			_battle.noise("lance", position, 0.7, 0.45)
		"stamp":
			_battle.shockwave(position, float(own["damage"]), float(own["speed"]))


## The eye looks at the player: first a thin ray that keeps on him, then a broad one that burns and turns after him
## slower than he runs. Walls and pillars stop it.
func _look_hard(dt: float) -> void:
	var on := alive() and _attack == "gaze" and (state == WIND or state == STRIKE)
	if not on:
		if _beam:
			_beam.visible = false
		return
	var own: Dictionary = def["attacks"]["gaze"]
	var broad := state == STRIKE
	var from := position + Vector3(0, height * 0.62, 0)
	var at := _battle.player.pos + Vector3(0, 0.9, 0)
	var want := Vector2(at.x - from.x, at.z - from.z).angle()
	var flat := maxf(1.0, Vector2(at.x - from.x, at.z - from.z).length())
	if not broad and _t < _part("wind") * 0.75:
		_gaze = want
	elif broad:
		_gaze = rotate_toward(_gaze, want, dt * minf(float(own["turn"]), (float(own["runs"]) + 0.4 * stage) / flat))  # who runs is faster at any distance
	angle = _gaze
	var dir := Vector3(cos(_gaze), (at.y - from.y) / flat, sin(_gaze)).normalized()
	from += Vector3(dir.x, 0, dir.z) * 0.9
	var wall: Dictionary = _battle.level.ray(from, dir, 80.0)
	var far := float(wall.get("t", 80.0))
	if not _beam:
		_beam = MeshInstance3D.new()
		_beam.mesh = QuadMesh.new()
		(_beam.mesh as QuadMesh).center_offset = Vector3(0.5, 0, 0)
		_beam.material_override = ShaderMaterial.new()
		(_beam.material_override as ShaderMaterial).shader = preload("res://shaders/ray.gdshader")
		_beam.top_level = true
		_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_beam.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(3, 2, 2))
		add_child(_beam)
	var across := dir.cross(Vector3.UP).normalized()
	_beam.global_transform = Transform3D(Basis(dir * far, across.cross(dir) * ((0.3 + 0.05 * sin(_t * 40.0)) if broad else 0.04), across), from)
	(_beam.material_override as ShaderMaterial).set_shader_parameter("light", Color(3.2, 1.7, 0.5) if broad else Color(1.6, 0.4, 0.05) * (0.4 + 0.6 * wound()))
	_beam.visible = visible
	if not broad:
		return
	_burns -= dt
	if _burns > 0.0:
		return
	_burns = 0.1
	var end := from + dir * far
	_battle.litter.burst([Litter.EMBER], 3, end - dir * 0.1, 3.0, 0.7, 1.0, 1.0)
	_battle.view.flash(end - dir * 0.4, 4.0, Color(1.1, 0.5, 0.15), 0.15)
	var to := _battle.player.pos - from
	var t := to.dot(dir) / 1.0
	var by := from + dir * t - _battle.player.pos
	if t > 0.0 and t < far + 0.3 and Vector2(by.x, by.z).length() < Player.RADIUS + 0.2 and by.y > -0.1 and by.y < Player.TALL + 0.2:
		_battle.player.damage(float(own["damage"]) * 0.1, position)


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


func _blow(what: String) -> String:
	return ("open" if what == "wind" else "throw") if _attack == "fan" and _moves == FEW else what


func _frame() -> int:
	if _moves == MANY:
		return super()
	if _attack == "fan" and state == WIND:
		return F_OPEN
	if _attack == "fan" and state == STRIKE:
		return F_THROW
	return super()
