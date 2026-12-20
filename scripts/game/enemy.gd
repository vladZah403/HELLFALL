class_name Enemy
extends Target
## A monster. Sleeps until it sees or hears the player, then comes: it winds up
## before every blow, so that one can see it and get away.

enum { SLEEP, ALERT, CHASE, WIND, STRIKE, PAIN, DYING, DEAD }

const COLUMNS := 12
const F_WIND := 4
const F_STRIKE := 5
const F_PAIN := 6
const F_DEATH := 7
const STEP := 0.56

static var _all := {}

var id := ""
var def := {}
var state := SLEEP
var angle := 0.0
var speed := 4.0

var foe: Enemy = null  # another monster that hurt it; otherwise it is after the player

var _battle: Battle
var _foe_for := 0.0
var _t := 0.0
var _rest := 0.0  # until the next blow
var _walk := randf() * 4.0
var _fall := 0.0
var _push := Vector2.ZERO  # thrown by a blast or its own leap
var _side := 1.0 if randf() < 0.5 else -1.0
var _side_for := 1.0
var _look := randf() * 0.2


static func knows(which: String) -> bool:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json"))
	return _all.has(which)


static func make(which: String, at: Vector3, degrees: float, battle: Battle) -> Enemy:
	assert(knows(which), "no such monster: " + which)
	var e := Enemy.new()
	e.id = which
	e.def = _all[which]
	e.setup("res://assets/sprites/%s.png" % which, COLUMNS, 1.0, false, 8).glowing(0.75)
	e.hp = float(e.def["hp"])
	e.radius = float(e.def["radius"])
	e.height = float(e.def["height"])
	e.speed = float(e.def["speed"]) * randf_range(0.92, 1.08)
	e.position = at
	e.angle = deg_to_rad(degrees)
	e._battle = battle
	return e


func alive() -> bool:
	return state < DYING


func awake() -> bool:
	return alive() and state != SLEEP


func chest() -> Vector3:
	return position + Vector3(0, height * 0.65, 0)


func _set_state(s: int) -> void:
	state = s
	_t = 0.0


func wake() -> void:
	if state == SLEEP:
		_set_state(ALERT)
		_rest = randf_range(0.1, 0.6)
		_battle.voice(self, "wake")


func hit(damage: float, _delay := 0.0) -> void:
	if not alive():
		return
	hp -= damage
	flash_white(0.5)
	if hp <= 0.0:
		_set_state(DYING)
		_battle.voice(self, "death")
		_battle.enemy_died(self)
		return
	if state == SLEEP:
		wake()
	if state != STRIKE and randf() < float(def["pain"]):
		_set_state(PAIN)
		_battle.voice(self, "pain")


## Hurt by another monster: turns on it, unless it is of the same kind.
func provoke(by: Enemy) -> void:
	if alive() and by.alive() and by.id != id:
		foe = by
		_foe_for = 9.0
		if state == SLEEP:
			wake()


## Where the one it is after stands.
func prey() -> Vector3:
	return foe.position if foe else _battle.player.pos


func _prey_alive() -> bool:
	return foe != null or _battle.player.alive


func throw(by: Vector2) -> void:
	_push += by


func tick(dt: float) -> void:
	_t += dt
	_rest -= dt
	if foe:
		_foe_for -= dt
		if not foe.alive() or _foe_for <= 0.0:
			foe = null
	var at := prey()
	var to := Vector2(at.x - position.x, at.z - position.z)
	var far := to.length()
	match state:
		SLEEP:
			_look -= dt
			if _look <= 0.0 and _battle.player.alive:
				_look = 0.15
				if far < float(def["sight"]) and (far < 3.0 or Vector2(cos(angle), sin(angle)).dot(to / far) > -0.1) and _sees():
					wake()
		ALERT:
			_face(to.angle(), dt)
			if _t > 0.3:
				_set_state(CHASE)
		CHASE:
			if _prey_alive():
				_chase(to, far, dt)
		WIND:
			_face(to.angle(), dt)
			if _t > float(def["wind"]):
				_set_state(STRIKE)
				_strike(to, far)
		STRIKE:
			if _t > float(def["strike"]):
				_set_state(CHASE)
				_rest = float(def["rest"]) * randf_range(0.8, 1.3)
		PAIN:
			if _t > 0.22:
				_set_state(CHASE)
		DYING:
			if _t > 0.5:
				_set_state(DEAD)
	_settle(dt)
	_show()
	fade_white(dt)


func _sees() -> bool:
	return _battle.level.sees(chest(), foe.chest() if foe else _battle.player.eye())


func _face(to: float, dt: float) -> void:
	angle = rotate_toward(angle, to, dt * 9.0)


func _chase(to: Vector2, far: float, dt: float) -> void:
	_look -= dt
	var up := absf(prey().y - position.y)
	var ranged := def.has("bolt")
	var reach := float(def["reach"])
	if _rest <= 0.0 and far < reach and (ranged or up < 1.3) and _look <= 0.0:
		_look = 0.1
		if _sees():
			_set_state(WIND)
			_battle.voice(self, "attack")
			return
	_side_for -= dt
	if _side_for <= 0.0:
		_side_for = randf_range(0.7, 2.0)
		_side = -_side
	var ahead := to / maxf(far, 0.01)
	var across := Vector2(-ahead.y, ahead.x) * _side
	if ranged and far < 13.0 and _sees():
		# keeps its distance and steps from side to side between shots
		var back := -1.0 if far < float(def["keep"]) else 0.0
		_go((across + ahead * back).normalized(), speed * 0.6, dt, false)
		_face(to.angle(), dt)
		return
	if not ranged and far < reach * 0.6 and up < 1.0:
		_face(to.angle(), dt)
		return
	var way := _battle.flow.way(position)
	if foe:
		if _sees():
			_go(ahead, speed, dt, false)
		else:
			foe = null  # lost it: back to the player
	elif far < 2.6 and up < 0.5 and _sees():
		_go(ahead, speed, dt, false)
	elif way.is_empty():
		_face(to.angle(), dt)  # no way there: waits below
	else:
		var level := _battle.level
		var next: int = way["next"]
		var m := level.regions[level.region[next]].mover
		if m and m.door and m.pos < m.far - 0.2:
			if m.state != Level.Mover.GOING:
				level.launch(m)
			_face((way["dir"] as Vector2).angle(), dt)
			return
		var dir: Vector2 = way["dir"]
		if far > 4.0 and _side_for > 0.5 and _sees():
			dir = (dir + Vector2(-dir.y, dir.x) * _side * float(def["weave"])).normalized()
		_go(dir, speed, dt, level.floor_h[next] < position.y - STEP)


## Walks; will not step off a ledge unless its way leads down there.
func _go(dir: Vector2, fast: float, dt: float, down: bool) -> void:
	var level := _battle.level
	var to := level.slide(position, dir * fast * dt, radius, height, STEP)
	if not down and _is_ledge(to):
		_side = -_side
		return
	_walk += Vector2(to.x - position.x, to.z - position.z).length() * 2.6 / maxf(height, 1.0)
	position = to
	_face(dir.angle(), dt)


func _is_ledge(to: Vector3) -> bool:
	var level := _battle.level
	var c := level.cell(to.x, to.z)
	return level.floor_h[c] < position.y - STEP - 0.1 or (level.legend[level.kind[c]].has("hurt") and not level.def_at(position).has("hurt"))


func _settle(dt: float) -> void:
	var level := _battle.level
	if alive():
		var apart := Vector2.ZERO
		for e in _battle.enemies:  # they do not stand in each other
			if e != self and e.alive():
				var d := Vector2(position.x - e.position.x, position.z - e.position.z)
				var gap := d.length() - radius - e.radius
				if gap < 0.0 and d.length() > 0.001 and absf(e.position.y - position.y) < 1.5:
					apart -= d.normalized() * gap * 0.4
		apart = apart.limit_length(4.0 * dt)
		var p := _battle.player
		var off := Vector2(position.x - p.pos.x, position.z - p.pos.z)
		var room := off.length() - radius - Player.RADIUS
		if room < 0.0 and absf(p.pos.y - position.y) < 1.5:  # nor inside the player
			off = off.normalized() if off.length() > 0.01 else Vector2.from_angle(randf() * TAU)
			apart += (off * -room).limit_length(9.0 * dt)
		if apart != Vector2.ZERO:
			var to := level.slide(position, apart, radius, height, STEP)
			if not _is_ledge(to):
				position = to
	if _push.length() > 0.05:
		position = level.slide(position, _push * dt, radius, height, 0.1 if alive() else STEP)
		_push *= exp(-7.0 * dt)
	var g := level.ground(position, radius * 0.6, height, STEP)
	if position.y - g > STEP:
		_fall += 22.0 * dt
		position.y = maxf(g, position.y - _fall * dt)
	else:
		_fall = 0.0
		position.y = move_toward(position.y, g, dt * 8.0)


func _strike(to: Vector2, far: float) -> void:
	if def.has("bolt"):
		_battle.enemy_fires(self)
		return
	_push += to.normalized() * float(def.get("lunge", 0.0))
	if far < float(def["reach"]) + 0.35 and absf(prey().y - position.y) < 1.5 and _sees():
		var d := float(def["damage"]) * randf_range(0.8, 1.2)
		if foe:
			foe.provoke(self)
			foe.hit(d * 1.5)
		else:
			_battle.player.damage(d)


func _show() -> void:
	var view := _battle.view
	var eye := _battle.player.pos  # the picture is turned to the viewer, whoever it fights
	var to := Vector2(eye.x - position.x, eye.z - position.z)
	lit(view.light_at(position + Vector3.UP), view.muzzle())
	var f := 0
	match state:
		CHASE, ALERT:
			f = int(_walk) % 4
		WIND:
			f = F_WIND
		STRIKE:
			f = F_STRIKE
		PAIN:
			f = F_PAIN
		DYING:
			f = F_DEATH + mini(4, int(_t / 0.1))
		DEAD:
			f = F_DEATH + 4
	show_frame(f)
	var r := roundi((to.angle() - angle) / (PI / 4)) if alive() else 0
	mat.set_shader_parameter("row", float(posmod(r, 8)))
