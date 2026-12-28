class_name Enemy
extends Target
## A monster. Sleeps until it sees or hears the player, then comes: it winds up
## before every blow, so that one can see it and get away.

const GETS_UP := 1.0  # seconds from the floor to its feet
enum { SLEEP, ALERT, CHASE, WIND, STRIKE, PAIN, DYING, DEAD }

## The columns of a sheet (see tools/make_monsters.py): where a movement begins and how many pictures it has.
const FEW := {"idle": [0, 1], "walk": [0, 8], "wind": [4, 1], "strike": [5, 1], "pain": [6, 1], "death": [7, 5]}
const MANY := {"idle": [0, 6], "walk": [6, 12], "wind": [18, 4], "strike": [22, 4], "pain": [26, 4], "death": [0, 12]}  # a ninth row holds two ways to die
const HALVES := {"idle": [0, 1], "walk": [0, 1], "wind": [0, 1], "strike": [0, 1], "pain": [0, 1], "death": [0, 8]}
const STEP := 0.56
const GRIP := 30.0  # metres a second it gains, loses or turns round in a second; the heavy ones less
const CLINGS := 30.0  # how fast its body comes after its place: a bump is a tenth of a second long, not one picture
const TURNS := 15.0  # the same for the way it looks

static var tears := 1.0  # times the odds to fly to pieces; the checks set it
static var _all := {}

var id := ""
var full := 1.0  # its health when unhurt
var burst := false  # blown to pieces: nothing is left to see
var def := {}
var state := SLEEP
var angle := 0.0
var speed := 4.0

var presses := false  # its turn to attack the player, see Battle.give_turns; the others keep round them
var waits := false  # an ambush: noise does not wake it, only the sight of the player
var _gets_up := false  # from the floor, where it lay as if dead
var lurks := ""  # not yet there for the player: "v" over a hatch in the ceiling, "r" lies as if dead, "d" comes running from the next room, "c" hangs under the ceiling (a spider)
var foe: Enemy = null  # another monster that hurt it; otherwise it is after the player

var _battle: Battle
var _foe_for := 0.0
var _t := 0.0
var _rest := 0.0  # until the next blow
var _moves := FEW
var _walk := randf() * 8.0  # counts the pictures of its steps
var _pace := 1.0  # pictures to the metre
var _stood := 1.0  # seconds since its last step
var _breath := randf() * 2.0
var _way := 0  # which of its pains, which of its deaths
var _fall := 0.0
var _push := Vector2.ZERO  # thrown by a blast or its own leap
var _side := 1.0 if randf() < 0.5 else -1.0
var _side_for := 1.0
var _look := randf() * 0.2
var _eyes := 0.0  # until it looks again whether it sees its prey
var _seen := false
var _turn_no := randi() % 4  # what need not be done in every step
var _held := 0.0  # how long it has had its turn and not struck
var _sway := Vector2.ZERO  # its picture gives way to a hit
var _leans := false

var blade := Vector3.ZERO  # the next hit cuts, this way
var cut := false  # it was cut in two: `half` is its upper part
var half: Billboard = null
var soles := 0  # steps that still leave blood
var _trod := 0.0  # metres since its last step
var elite := ""  # "steel", "swift" or "fiery": see config.json
var dazed := 0.0  # seconds it still reels and can do nothing: the moment for the cutter
var _reeled := false  # only once
var _shaken := 0.0  # it is shaken by the cutter
var held := false  # the cutter is in it: it does nothing
var _hurt: Array = []  # with wounds, cut in two: [picture, relief] of each, or nothing
var _wounded := false
var _half_v := Vector3.ZERO
var _half_t := 0.0
var _half_lies := false
var sawn := false  # the cutter does it: not even a burster goes off
var _drowns := false
var _half_melts := 0.0  # seconds its upper part has been in acid
var _gone := false  # sunk into its blood
var risen := false  # it was dead once
var master: Enemy = null  # who called it back
var _warded := 0.0  # what its shield took lately
var _open := 0.0  # seconds without its shield


var burning := 0.0  # seconds it still burns
var _panic := 0.0  # seconds it runs about because of that
var _calm := 0.0  # until fire can drive it mad again
var _scorch := 0.0  # until the fire bites again
var _lick := 0.0
var _wild := Vector2.RIGHT
var _age := 0.0  # seconds it was there, and when its body was last moved
var _moved_at := 0.0
var _glided_at := 0.0
var _laid := false  # it lies as it will lie
var _vel := Vector2.ZERO  # how it walks now
var _went := false  # in this step
var _hits_wall := false
var _drawn := Vector3.INF  # where its body is seen, how fast that moves, how it is turned
var _drawn_v := Vector3.ZERO
var _yaw := 0.0
var _yaw_v := 0.0
var _tilt := Vector2.ZERO  # forwards, to the right


static func knows(which: String) -> bool:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json"))
	return _all.has(which)


## Whether there are elite ones of this sort: not of bosses, of those that go off and of those one does not see.
static func can_be_elite(which: String) -> bool:
	return knows(which) and not (_all[which].has("attacks") or _all[which].has("power") or _all[which].has("shows"))


static func make(which: String, at: Vector3, degrees: float, battle: Battle, elite := "") -> Enemy:
	assert(knows(which), "no such monster: " + which)
	var e: Enemy = Boss.new() if _all[which].has("attacks") else Caller.new() if _all[which].has("calls") else Sniper.new() if _all[which].has("lock") else Stalker.new() if _all[which].has("shows") else Climber.new() if _all[which].has("climbs") else (Flyer.new() if _all[which].has("dive") else Enemy.new())
	e.id = which
	e.def = _all[which]
	if elite != "":
		e.elite = elite
		var more: Dictionary = Config.of("elite")[elite]
		e.def = e.def.duplicate()
		for key: String in ["hp", "speed", "wind", "rest", "pain"]:
			e.def[key] = float(e.def[key]) * float(more.get(key, 1.0))
	if e.def.has("gentle") and battle.skill < 2:  # below the veteran it has less health and its blows are softer
		var part: Array = e.def["gentle"]  # of its health, of its damage
		e.def = e.def.duplicate(true)
		e.def["hp"] = roundf(float(e.def["hp"]) * float(part[0]))
		for one: Dictionary in e.def["attacks"].values():
			if one.has("damage"):
				one["damage"] = float(one["damage"]) * float(part[1])
	var many: bool = e.def.has("stride")
	e._moves = MANY if many else FEW
	var solid := Beast.knows(which)
	e.setup("res://assets/sprites/%s.png" % ("spark" if solid else which), int(e.def.get("columns", 30 if many else 16)), Billboard.PX_PER_M / float(e.def.get("pixels", 64)), false, 9 if many else 8).glowing(0.75)
	if e.def.has("gore"):  # kept from now on: nothing is loaded in the middle of a fight
		for what: String in ["hurt", "cut"]:
			e._hurt.append([] if solid else [load("res://assets/sprites/%s_%s.png" % [which, what]), load("res://assets/sprites/%s_%s_n.png" % [which, what])])
	if solid:
		load("res://assets/bodies/%s_w.png" % which)
		e.beast = Beast.make(which, float(e.def.get("bulk", 64.0 / float(e.def.get("pixels", 64)))))
		e.add_child(e.beast)
		e.visibility_range_begin = Beast.AWAY
	e.tell("orbs", float(e.def.has("power")))
	if elite != "":
		var c: Array = Config.of("elite")[elite]["aura"]
		e.tell("aura", Vector3(c[0], c[1], c[2]))
	e.hp = float(e.def["hp"])
	e.full = e.hp
	e.radius = float(e.def["radius"])
	e.height = float(e.def["height"])
	e._pace = float(e._moves["walk"][1]) / float(e.def.get("stride", maxf(e.height, 1.0) * 1.54))
	e.speed = float(e.def["speed"]) * randf_range(0.92, 1.08)
	e.position = at
	e.angle = deg_to_rad(degrees)
	e._battle = battle
	return e


## In a new game+ it takes more and waits less, the more so the more often the game was won.
func harden(plus: int) -> Enemy:
	if plus > 0:
		var own := Config.of("plus")
		def = def.duplicate()
		def["hp"] = float(def["hp"]) * (1.0 + float(own["hp"]) * plus)
		if def.has("rest"):
			def["rest"] = float(def["rest"]) * maxf(0.5, 1.0 - float(own["rest"]) * plus)
		hp = float(def["hp"])
		full = hp
	return self


## Which map of ways it uses.
func paths() -> Flow:
	return _battle.flow


func alive() -> bool:
	return state < DYING


func awake() -> bool:
	return alive() and state != SLEEP


func chest() -> Vector3:
	return position + Vector3(0, height * 0.65, 0)


## Whether a ray goes through the head of its picture, which stands in the middle of it.
func in_head(from: Vector3, dir: Vector3) -> bool:
	var band: Array = def.get("head", [])
	var ahead := Vector2(dir.x, dir.z)
	if band.is_empty() or ahead.length() < 0.01:
		return false
	var y := from.y - position.y + dir.y * Vector2(position.x - from.x, position.z - from.z).dot(ahead) / ahead.length_squared()
	return y > float(band[0]) and y < float(band[1])


## Where its shots come from: `muzzle` in its data is to the left of it, up, ahead.
func muzzle() -> Vector3:
	var at: Array = def["muzzle"]
	var ahead := Vector2.from_angle(angle)
	return position + Vector3(ahead.x, 0, ahead.y) * float(at[2]) + Vector3(ahead.y, 0, -ahead.x) * float(at[0]) + Vector3.UP * float(at[1])


func _set_state(s: int) -> void:
	state = s
	_t = 0.0


## It waits for the player to come near, see Ambushes.
func lurk(how: String) -> Enemy:
	lurks = how
	if how == "v":
		visible = false
	elif how == "r":
		lie_dead(position)
	return self


## Its moment: out of the ceiling, up from the floor, or it runs in.
func come(from_above: float) -> void:
	var how := lurks
	lurks = ""
	if how == "r":
		var fell := _way
		rise()
		_way = fell
		_gets_up = beast != null
		hp = full
		risen = false
		return
	visible = true
	if how == "v":
		position.y = from_above
	wake()


func wake() -> void:
	if state == SLEEP and lurks in ["", "d"]:
		lurks = ""
		_set_state(ALERT)
		_rest = randf_range(0.1, 0.6)
		if elite != "":
			_battle.said.emit(Config.of("elite")[elite]["say"], 1.6)
		_battle.voice(self, "wake")


func hit(damage: float, delay := 0.0) -> void:
	if not alive():
		return
	hp -= damage
	flash_white()
	var edge := blade
	blade = Vector3.ZERO
	if hp < full * float(_fight["wounded"]):
		_show_wounds()
	if hp <= 0.0:
		_set_state(DYING)
		var clean := edge != Vector3.ZERO and not _hurt.is_empty() and delay == 0.0 and (sawn or not def.has("power"))  # a blade cuts however strong it is, a blast tears to pieces
		if def.has("power") and not clean:  # goes off, whoever did it
			_battle.go_off(self)
		if (def.has("power") and not clean) or (not clean and hp < -full * float(def.get("tough", 0.4))):
			_set_state(DEAD)
			burst = true
			visible = false
		elif not clean and _flies_apart(damage):
			_set_state(DEAD)
			burst = true
			visible = false
		_die(damage > full * 0.4 or _push.length() > 3.0)
		if edge != Vector3.ZERO and not burst and not _hurt.is_empty():
			_fall_apart(edge)
		_battle.voice(self, "death")
		_battle.enemy_died(self)
		return
	if state == SLEEP:
		wake()
	_reel()
	if dazed > 0.0:
		return
	if state != STRIKE and not (_panic > 0.0 and burning > 0.0) and randf() < float(def["pain"]):  # in flames it runs, whatever hits it
		_flinch()
		_battle.voice(self, "pain")


## Some that were not hit so hard fly to pieces too, after a heavy blow more often.
func _flies_apart(damage: float) -> bool:
	if not beast or self is Boss or burning > 0.0 or def.has("power"):
		return false
	var odds: Array = _fight["torn_odds"]
	return randf() < tears * float(odds[1] if damage > full * 0.4 or _push.length() > 3.0 else odds[0])


## Nearly dead some begin to reel.
func _reel() -> void:
	if _reeled or hp > full * float(_fight["dazed_at"]) or _hurt.is_empty() or self is Boss or burning > 0.0 or held:
		return
	_reeled = true
	if randf() < float(_fight["dazed_odds"]):
		dazed = float(_fight["dazed"])
		foe = null
		_flinch()
		_battle.voice(self, "pain")


func _flinch() -> void:
	_set_state(PAIN)
	_way = randi() % 2


## A shot that goes along `dir` meets the shield it holds before it, not while it strikes or reels.
func shielded(dir: Vector3) -> bool:
	if not def.has("shield") or state in [STRIKE, PAIN, SLEEP] or held or _open > 0.0:
		return false
	return Vector2(dir.x, dir.z).normalized().dot(Vector2.from_angle(angle)) < -0.45


## The shield takes it; too much at once throws it aside.
func ward(damage: float) -> void:
	wake()
	_warded += damage
	_sway = (_sway + Vector2.from_angle(angle) * -0.03).limit_length(float(_fight["sway_most"]))
	if _warded > float(def["shield"]):
		_warded = 0.0
		_open = 1.6
		_flinch()
		_battle.voice(self, "pain")


## Called back by another: it gets up where it fell.
func rise() -> void:
	risen = true
	_laid = false
	if beast:
		beast.fire(1.0)
	hp = full * 0.5
	_drowns = false
	_way = 0
	visible = true
	tell("sunk", 0.0)
	tell("body", 0.0)
	tell("char", 0.0)
	burning = 0.0
	_set_state(ALERT)
	_rest = 0.8
	_battle.voice(self, "wake")


func can_rise() -> bool:
	return state == DEAD and lurks == "" and not cut and not burst and not _gone and not _drowns and not risen and _t > 1.0 and not self is Boss


func can_be_sawn() -> bool:
	return dazed > 0.0 or not _hurt.is_empty() and hp <= full * float(def.get("sawn_at", _fight["wounded"]))


## Drawn to a place before the player, so the cutter meets it.
func keep_at(place: Vector2, dt: float) -> void:
	var by := (place - Vector2(position.x, position.z)).limit_length(4.0 * dt)
	var cell := _battle.level.cell(position.x + by.x, position.z + by.y)
	if cell >= 0 and _battle.level.region[cell] >= 0 and absf(_battle.level.floor_h[cell] - position.y) < 0.4:
		position += Vector3(by.x, 0, by.y)


func shudder() -> void:
	_sway = Vector2(sin(_age * 47.0), sin(_age * 39.0 + 2.0)) * 0.022  # in waves: jumps from picture to picture only flicker
	_shaken = 1.0


## The cutter is out of it, or it is dead.
func _stand_still() -> void:
	_shaken = 0.0
	if beast:
		beast.rotation = Vector3(0, beast.rotation.y, 0)
		beast.tell(&"slit", 9.0)


func _show_wounds() -> void:
	if _wounded or _hurt.is_empty():
		return
	_wounded = true
	if beast:
		beast.hurt()
		return
	wear(_hurt[0][0], _hurt[0][1], frames, 9 if _moves == MANY else 8)


## Cut in two: what stands falls, the rest flies along `dir`.
func _fall_apart(dir: Vector3) -> void:
	cut = true
	_way = 0
	_stand_still()
	if beast:
		beast.halve()
		half = Billboard.new().setup("res://assets/sprites/spark.png")
		half.beast = beast.upper(beast.rotation.y)
		half.add_child(half.beast)
		half.visibility_range_begin = Beast.AWAY
		_send_off(position + beast.middle(), dir)
		return
	_moves = HALVES  # as many pictures of the fall for all
	var pixel := (mesh as QuadMesh).size.x / (float((mat.get_shader_parameter("tex") as Texture2D).get_width()) / frames)
	wear(_hurt[1][0], _hurt[1][1], 8, 2)
	half = Billboard.new().setup("res://assets/sprites/%s_cut.png" % id, 8, pixel * PX_PER_M, true, 2)
	half.mat.set_shader_parameter("row", 1.0)
	half.mat.set_shader_parameter("mirror", mat.get_shader_parameter("mirror"))
	_send_off(position + Vector3(0, height * 0.75, 0), dir)


func _send_off(from: Vector3, dir: Vector3) -> void:
	half.top_level = true
	add_child(half)
	half.position = from
	var speed: Array = _fight["cut_throw"]
	var flat := Vector3(dir.x, 0.0, dir.z).normalized().rotated(Vector3.UP, randf_range(-0.5, 0.5))
	_half_v = flat * float(speed[0]) * randf_range(0.8, 1.2) + Vector3.UP * float(speed[1]) * randf_range(0.85, 1.15)
	_battle.cut_down(self, half.position, dir)
	_fly(0.0)


## The upper part flies, strikes walls and comes to lie.
func _fly(dt: float) -> void:
	_half_t += dt
	var level := _battle.level
	if _half_lies:
		if not half.beast:
			half.mat.set_shader_parameter("body", 0.4 * minf((_half_t) * 4.0, 1.0))
		half.position.y = level.floor_h[level.cell_at(half.position)]  # it rides on lifts
		_battle.view.shine_on(half, half.position + Vector3(0, 0.5, 0))
		return
	_half_v.y -= Litter.PULL * dt
	var step := _half_v.length() * dt
	var wall := level.ray(half.position, _half_v.normalized(), step + 0.3) if step > 0.0 else {}
	if wall.is_empty():
		half.position += _half_v * dt
	elif wall["what"] == "floor":
		_half_lies = true
		_half_t = 0.0
		var at: Vector3 = wall["pos"]
		half.position = at
		if half.beast:
			half.beast.lie(half.beast.rotation.y)
		else:
			var q := half.mesh as QuadMesh
			q.center_offset = Vector3(0, q.size.y / 2.0, 0)
			half.show_frame(7)
		_battle.noise("splat", at, 0.6)
		_battle.litter.stain(Litter.POOL, at, 0.9)
		return
	else:
		var out: Vector3 = wall["normal"]
		_half_v = _half_v.bounce(out) * 0.35
	if half.beast:
		half.beast.tumble(PI / 2.0 - angle, -_half_t * float(_fight["cut_spin"]) * TAU / 7.0)
	else:
		half.show_frame(int(_half_t * float(_fight["cut_spin"])) % 7)
	if _turn_no % 3 == 0:
		_battle.litter.toss(Litter.DROP, half.position, _half_v * 0.4, 1.5)
	_battle.view.shine_on(half, half.position)


## A heavy blow throws it on its back, otherwise it falls as it happens; half of them to the other side.
func _die(hard: bool) -> void:
	_way = 0 if hard else randi() % 2
	if _moves == MANY and not def.has("one_sided"):
		tell("mirror", float(randi() % 2))


## Killed before the checkpoint.
func lie_dead(at: Vector3) -> void:
	position = at
	hp = 0.0
	tell("aura", Vector3.ZERO)
	_set_state(DEAD)
	_show_wounds()
	_die(false)
	if def.has("power"):
		burst = true
		visible = false


## Hurt by another monster: turns on it, unless it is of the same kind.
func provoke(by: Enemy) -> void:
	if alive() and by.alive() and by.id != id:
		foe = by
		_eyes = 0.0
		_foe_for = 9.0
		if state == SLEEP:
			wake()


## Where the one it is after stands.
func prey() -> Vector3:
	return foe.position if foe else _battle.player.pos


func _prey_alive() -> bool:
	return foe != null or _battle.player.alive


## A shot met it: it sways and gives way, the heavier it is the less.
func rock(way: Vector3, damage: float) -> void:
	var force := Vector2(way.x, way.z).normalized() * damage / float(def.get("mass", 1.0))
	_sway = (_sway + force * float(_fight["sway"])).limit_length(float(_fight["sway_most"]))
	if _push.length() < float(_fight["shove_most"]):
		_push += force * float(_fight["shove"]) * (1.0 if alive() else 2.0)


## Its turn to attack comes the sooner the smaller this is.
func longing() -> float:
	if state == WIND or state == STRIKE:
		return -100.0
	return _battle.far(position) * (0.5 if def.has("bolt") else 1.0) - (1.5 if presses else 0.0) + _held \
			+ (6.0 if _rest > 0.0 else 0.0) + (0.0 if _seen else 10.0)


## Who fights another monster asks nobody.
func _may_strike() -> bool:
	return foe != null or (presses and _battle.breath <= 0.0)


func _wind_up() -> void:
	_set_state(WIND)
	_held = 0.0
	if not foe:
		_battle.breath = float(_fight["between"])
	_battle.voice(self, "attack")


## 0..1 while it draws itself up for a blow.
func wound() -> float:
	return clampf(_t / _part("wind"), 0.0, 1.0) if state == WIND else 0.0


## Fire takes hold of it. The lighter ones lose their heads and run, the heavy ones and the bosses only burn.
func kindle(seconds: float) -> void:
	if not alive() or elite == "fiery":
		return
	if burning <= 0.0:
		_scorch = 0.4
	burning = maxf(burning, seconds)
	if state == SLEEP:
		wake()
	if _calm <= 0.0 and float(def.get("mass", 1.0)) < 2.0 and not held:
		_calm = 6.0
		_panic = randf_range(1.6, 2.6)
		_wild = Vector2.from_angle(randf() * TAU)
		if state != PAIN:
			_set_state(CHASE)
		_battle.voice(self, "pain")


func _burn_on(dt: float) -> void:
	_calm -= dt
	if burning <= 0.0:
		return
	burning -= dt
	_panic -= dt
	_lick -= dt
	if _lick <= 0.0 and _battle.far(position) < 30.0:
		_lick = 0.03 if alive() else 0.07
		var up := height * (randf() if alive() else 0.15)
		_battle.flames.tongue(position + Vector3(randf_range(-1, 1) * radius * 0.8, up + 0.1, randf_range(-1, 1) * radius * 0.8), Vector3(0, randf_range(0.8, 1.8), 0),
				randf_range(0.4, 0.7), clampf(height * 0.45, 0.4, 0.9) * randf_range(0.7, 1.2))
	if not alive():
		return
	tell("char", minf(0.75, float(_told.get(&"char", 0.0)) + dt * 0.2))
	_scorch -= dt
	if _scorch > 0.0:
		return
	_scorch = 0.4
	_battle.view.flash(chest(), 4.0, Color(1.2, 0.5, 0.14) * randf_range(0.5, 0.9), 0.4)
	for e in _battle.living:  # it jumps over to whoever stands close
		if e != self and e.burning <= 0.0 and e.alive() and e.position.distance_to(position) < radius + e.radius + 0.5 and randf() < 0.3:
			e.kindle(2.5)
	hit(4.5)


## In flames it runs anywhere.
func _run_wild(dt: float) -> void:
	_wild = _wild.rotated(randf_range(-4.0, 4.0) * dt)
	_go(_wild, speed * 1.25, dt, false)
	if _hits_wall:
		_wild = _wild.rotated(randf_range(1.2, 4.0))


## A blow with the butt of a gun: thrown back and out of what it was doing.
func stagger(by: Vector2) -> void:
	throw(by)
	if alive() and float(def["pain"]) > 0.2:
		_flinch()


## Where the last blow sends it, at most 5 metres a second.
func thrown() -> Vector3:
	var by := _push.limit_length(5.0)
	return Vector3(by.x, 0, by.y)


func throw(by: Vector2) -> void:
	_push += by


## Not in the air any more.
func _lies() -> bool:
	return position.y - _battle.level.floor_h[_battle.level.cell_at(position)] < 0.02


func tick(dt: float) -> void:
	if lurks == "v":
		return
	_t += dt
	_age += dt
	if _sink(dt):
		return
	_burn_on(dt)
	_rest -= dt
	_eyes -= dt
	_open -= dt
	_warded = maxf(0.0, _warded - dt * 18.0)
	_stood += dt
	_breath += dt * (0.8 if state == SLEEP else 1.7)
	_turn_no += 1
	if half and (not _half_lies or _half_t < 0.6 or _turn_no % 4 == 0):
		_fly(dt)
	if presses and state == CHASE:
		_held += dt
	if _sway != Vector2.ZERO:
		_sway = _sway.move_toward(Vector2.ZERO, float(_fight["sway_most"]) * dt / float(_fight["sway_seconds"]))
	if state == DEAD and _t > 0.6 and _push == Vector2.ZERO and _turn_no % 4 != 0 and _lies():
		return
	if foe:
		_foe_for -= dt
		if not foe.alive() or _foe_for <= 0.0:
			foe = null
	var at := prey()
	var to := Vector2(at.x - position.x, at.z - position.z)
	var far := to.length()
	if dazed > 0.0:
		dazed = dazed - dt if alive() else 0.0
		tell("dazed", 0.0 if dazed <= 0.0 else 0.6 + 0.4 * sin(_breath * 9.0))
		if alive() and not held:
			_t = 0.0
			_way = int(_breath * 1.6) % 2
			if state != PAIN:
				_flinch()
			_sway = Vector2(sin(_breath * 3.1), cos(_breath * 2.3)) * 0.07
	if held and alive():
		if state != PAIN:
			_flinch()
		_t = 0.0
		_face(to.angle(), dt)
	_went = false
	match state:
		SLEEP:
			_look -= dt
			if _look <= 0.0 and _battle.player.alive:
				_look = 0.15
				if far < float(def["sight"]) and (far < 3.0 or Vector2(cos(angle), sin(angle)).dot(to / far) > -0.1) and _sees():
					wake()
		ALERT:
			_face(to.angle(), dt)
			if _t > (GETS_UP if _gets_up else 0.3):
				_gets_up = false
				_set_state(CHASE)
		CHASE:
			if _panic > 0.0 and burning > 0.0:
				_run_wild(dt)
			elif _prey_alive():
				_chase(to, far, dt)
		WIND:
			_face(to.angle(), dt)
			if _t > _part("wind"):
				_set_state(STRIKE)
				_strike(to, far)
		STRIKE:
			if _t > _part("strike"):
				_set_state(CHASE)
				_rest = _part("rest") * randf_range(0.8, 1.3)
		PAIN:
			if _t > 0.26:
				_set_state(CHASE)
		DYING:
			if _t > float(_moves["death"][1]) * float(def.get("fall", 0.1)):
				_set_state(DEAD)
				_battle.fell_down(self)
	if not _went and _vel != Vector2.ZERO:
		_run_out(dt)
	if state == SLEEP and far > 14.0 and _push == Vector2.ZERO and _age > 0.2:  # nobody sees it breathe
		if _turn_no % 4 == 0:
			_settle(dt * 4.0)
			_show()
	else:
		_settle(dt)
		_show()
	fade_white(dt)


## How long a part of a blow takes.
func _part(what: String) -> float:
	return float(def[what])


func _sees() -> bool:
	if _eyes <= 0.0:
		_eyes = randf_range(0.05, 0.09)
		var at := foe.chest() if foe else _battle.player.eye()
		_seen = _battle.level.sees(chest(), at) and not _battle.level.veiled(chest(), at, _battle.time)
	return _seen


func _face(to: float, dt: float) -> void:
	angle = rotate_toward(angle, to, dt * 9.0)


func _chase(to: Vector2, far: float, dt: float) -> void:
	_look -= dt
	var up := absf(prey().y - position.y)
	var ranged := def.has("bolt")
	var reach := float(def["reach"])
	if _rest <= 0.0 and far < reach and (ranged or up < 1.3) and _look <= 0.0 and _may_strike():
		_look = 0.1
		if _sees():
			_wind_up()
			return
	_walk_to(to, far, dt)


func _walk_to(to: Vector2, far: float, dt: float) -> void:
	var up := absf(prey().y - position.y)
	var ranged := def.has("bolt")
	var ahead := to / maxf(far, 0.01)
	var ring := float(def.get("ring", 0.0))
	_side_for -= dt
	if _side_for <= 0.0:
		_side_for = randf_range(0.7, 2.0)
		_side = -_side if presses or foe or ring <= 0.0 else _free_side(ahead)
	var across := Vector2(-ahead.y, ahead.x) * _side
	if not foe and prey().y - position.y > 0.3:  # out of a pit first, and nobody waits on the stairs
		var out := paths().way(position, not self is Flyer)
		if out.is_empty():  # not to the player, but out of the pit
			_battle.lost = true
			out = _battle.siege.way(position, not self is Flyer)
		if not out.is_empty() and _climbs(out):
			_follow(out, far, dt)
			return
	if ranged and far < 13.0 and _sees():
		# keeps its distance and steps from side to side between shots
		var back := -1.0 if far < float(def["keep"]) else 0.0
		_go((across + ahead * back).normalized(), speed * 0.6, dt, false)
		_face(to.angle(), dt)
		return
	if not foe and ring > 0.0 and up < 1.5:
		if not presses and far < ring + 1.5 and _sees():
			_circle(to, far, ring, float(_fight["circle"]), dt)
			return
		if presses and _rest > 0.12 and far < float(def["reach"]) + 0.7:  # it has struck: out of the way for a moment
			_circle(to, far, ring, float(_fight["back_off"]), dt)
			return
	if not ranged and far < float(def["reach"]) * 0.6 and up < 1.0:
		_face(to.angle(), dt)
		return
	var way := paths().way(position, not self is Flyer)
	if foe:
		if _sees():
			_go(ahead, speed, dt, false)
		else:
			foe = null  # lost it: back to the player
	elif far < 2.6 and up < 0.5 and _sees():
		_go(ahead, speed, dt, false)
	elif way.is_empty():
		_prowl(to, across, far, dt)
	else:
		_follow(way, far, dt)


## It is in a pit below the player and there is a way out, or it is on the stairs.
func _climbs(way: Dictionary) -> bool:
	var higher := prey().y - position.y
	var level := _battle.level  # its cell, not its feet: they are on the next step already when it begins to go up
	return higher > 1.3 and (not def.has("bolt") or _in_pit()) or higher > 0.3 and level.floor_h[way["next"]] > level.floor_h[level.cell_at(position)] + 0.2


## Those that shoot leave a pit, but do not run up to everybody who stands on a balcony.
func _in_pit() -> bool:
	var level := _battle.level
	return level.legend[level.kind[level.cell_at(position)]].has("hurt")


func _follow(way: Dictionary, far: float, dt: float) -> void:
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


## No way leads to the player: it comes as near as it gets, and there it walks from side to side.
func _prowl(to: Vector2, across: Vector2, far: float, dt: float) -> void:
	_battle.lost = true
	var way := _battle.siege.way(position, not self is Flyer)
	if not way.is_empty():
		_follow(way, far, dt)
		return
	var turned := angle
	_go(across, speed * float(_fight["prowl"]), dt, false)
	angle = turned
	_face(to.angle(), dt)


## Goes round the player, `ring` metres away, with its eyes on them.
func _circle(to: Vector2, far: float, ring: float, share: float, dt: float) -> void:
	var ahead := to / maxf(far, 0.01)
	var turned := angle
	_go((Vector2(-ahead.y, ahead.x) * _side + ahead * clampf((far - ring) * 0.8, -1.2, 1.0)).normalized(), speed * share, dt, false)
	angle = turned
	_face(to.angle(), dt)
	if _hits_wall:
		_side_for -= dt * 5.0
		if _side_for <= 0.0:
			_side_for = randf_range(0.8, 1.6)
			_side = -_side


## The way round the player that leads away from the next monster.
func _free_side(ahead: Vector2) -> float:
	var mine := (-ahead).angle()
	var next := 9.0
	var p := prey()
	for e in _battle.living:
		if e != self and e.awake() and not e.foe and _battle.far(e.position) < 9.0:
			var gap := angle_difference(mine, Vector2(e.position.x - p.x, e.position.z - p.z).angle())
			if absf(gap) < absf(next):
				next = gap
	return signf(next) if next < 9.0 and next != 0.0 else -_side


## Walks; will not step off a ledge unless its way leads down there. It has weight: it gets under way, turns and stops.
func _go(dir: Vector2, fast: float, dt: float, down: bool) -> void:
	var level := _battle.level
	_went = true
	_hits_wall = false
	_vel = dir * fast if state == STRIKE else _vel.move_toward(dir * fast, GRIP / sqrt(maxf(1.0, float(def.get("mass", 1.0)))) * dt)
	var step := _vel * dt
	var to := level.slide(position, step, radius, height, STEP)
	if not down and _is_ledge(to):  # along the edge, if it goes on there
		var by := Vector2(0, step.y) if absf(step.y) > absf(step.x) else Vector2(step.x, 0)
		to = level.slide(position, by, radius, height, STEP)
		if _is_ledge(to):
			to = level.slide(position, step - by, radius, height, STEP)
			if _is_ledge(to):
				_side = -_side
				_vel = Vector2.ZERO
				return
	var real := Vector2(to.x - position.x, to.z - position.z)
	var gone := real.length()
	_hits_wall = gone < step.length() * 0.3
	_vel = real / dt
	if gone > dt * 0.3:
		_stood = 0.0
	_walk += gone * _pace * (-1.0 if real.dot(Vector2.from_angle(angle)) < -gone * 0.5 else 1.0)  # its steps go backwards when it does
	position = to
	_trod += gone
	if _trod > maxf(0.6, radius * 1.5) and not self is Flyer:
		_trod = 0.0
		_battle.trod(self)
	_face(dir.angle(), dt)


## Nobody stops within one picture.
func _run_out(dt: float) -> void:
	_vel = _vel.move_toward(Vector2.ZERO, GRIP * dt) if alive() else Vector2.ZERO
	var to := _battle.level.slide(position, _vel * dt, radius, height, STEP)
	if _is_ledge(to):
		_vel = Vector2.ZERO
		return
	_walk += Vector2(to.x - position.x, to.z - position.z).length() * _pace
	position = to


func _is_ledge(to: Vector3) -> bool:
	var level := _battle.level
	var c := level.cell_at(to)
	return level.floor_h[c] < position.y - STEP - 0.1 or (level.legend[level.kind[c]].has("hurt") and not level.def_at(position).has("hurt"))


func _settle(dt: float) -> void:
	if alive() and _turn_no % 2 == 0:
		_keep_apart(dt * 2.0)
	if _push.length() <= 0.05:
		_push = Vector2.ZERO
	else:
		var to := _battle.level.slide(position, _push * dt, radius, height, 0.1 if alive() else STEP)
		var leaps := state == STRIKE and prey().y > position.y - 1.0  # nor does it leap into a pit, unless the player is down there
		if not (alive() and (leaps or _push.length() < 6.0) and _is_ledge(to)):  # shots do not push it over an edge
			position = to
		_push *= exp(-7.0 * dt)
	_rest_on_floor(dt)


func _keep_apart(dt: float) -> void:
	var level := _battle.level
	var apart := Vector2.ZERO
	var at := Vector2i(floori(position.x / 2.0), floori(position.z / 2.0))
	for dz in [-1, 0, 1]:  # they do not stand in each other
		for dx in [-1, 0, 1]:
			for e: Enemy in _battle.crowd.get(at + Vector2i(dx, dz), []):
				if e == self or not e.alive():
					continue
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


func _rest_on_floor(dt: float) -> void:
	var level := _battle.level
	if not alive() and not def.has("attacks"):
		_off_the_edge(dt)
	var g := level.ground(position, radius * 0.6 if alive() or def.has("attacks") else 0.05, height, STEP)  # a body lies on what is under its middle
	if position.y - g > STEP:
		_fall += 22.0 * dt
		position.y = maxf(g, position.y - _fall * dt)
	else:
		_fall = 0.0
		position.y = move_toward(position.y, g, dt * 8.0)


## A body does not hang over a pit: it slides back onto the floor it lies on.
func _off_the_edge(dt: float) -> void:
	var level := _battle.level
	var c := level.cell_at(position)
	if c < 0 or level.region[c] < 0 or position.y > level.floor_h[c] + STEP:
		return
	var away := Vector2.ZERO
	for i in 8:
		var d := Vector2.from_angle(i * PI / 4)
		var n := level.cell(position.x + d.x * 0.7, position.z + d.y * 0.7)
		if n >= 0 and level.region[n] >= 0 and level.floor_h[n] < level.floor_h[c] - 0.3:
			away -= d
	if away.length() > 0.5:
		position = level.slide(position, away.normalized() * dt * 1.6, 0.3, height, STEP)


func _in_acid(at: Vector3) -> bool:
	var level := _battle.level
	var c := level.cell_at(at)
	return c >= 0 and level.region[c] >= 0 and level.legend[level.kind[c]].has("hurt") and at.y < level.floor_h[c] + 0.1


func _strike(to: Vector2, far: float) -> void:
	_eyes = 0.0  # a blow lands only on what is there now
	if def.has("bolt"):
		_battle.enemy_fires(self)
		return
	if def.has("power"):
		hit(9999.0)
		return
	_push += to.normalized() * float(def.get("lunge", 0.0))
	if far < float(def["reach"]) + 0.35 and absf(prey().y - position.y) < 1.5 and _sees():
		var d := float(def["damage"]) * randf_range(0.8, 1.2)
		if foe:
			foe.provoke(self)
			foe.hit(d * 1.5)
		else:
			_battle.player.damage(d, position)


## Some time after its death it goes down into its blood; that stays. The warden stays, too.
func _sink(dt: float) -> bool:
	if _gone:
		return true
	if state != DEAD or def.has("attacks"):
		return false
	if half and _half_lies and _in_acid(half.position):
		_half_melts += dt
		half.tell("sunk", minf(_half_melts / float(_fight["melts"]), 1.0))
	var melts := _in_acid(position)  # what falls into acid or slag is gone soon
	var since := _t - (0.7 if melts else float(_fight["lies"]))
	if since <= 0.0:
		return false
	if not _drowns:
		_drowns = true
		_battle.drowns(self)
	var left := 1.0 - since / float(_fight["melts" if melts else "sinks"])
	for one: Billboard in [self, half]:
		if one and (one == self or _half_melts == 0.0):
			one.tell("sunk", 1.0 - left)
	if left <= 0.0:
		_gone = true
		visible = false
		if half:
			half.visible = false
	return _gone


func _show() -> void:
	var view := _battle.view
	var eye := _battle.player.pos  # the picture is turned to the viewer, whoever it fights
	var to := Vector2(eye.x - position.x, eye.z - position.z)
	view.shine_on(self, position + Vector3.UP)
	if beast:
		_move_body()
		_lean(to)
		if not _laid:
			_glide()
		return
	show_frame(_frame())
	var row := posmod(roundi((to.angle() - angle) / (PI / 4)), 8) if alive() else (8 if _moves == MANY else 0)
	tell("row", float(row))
	if state == DEAD and not beast:  # it lies in its blood, and who walks over it looks down on it: it does not fill the view
		tell("body", minf(radius, 0.55) * minf(_t * 2.0, 1.0))
	_lean(to)


## The body goes on by itself between two pictures: each movement as long as its pictures take.
func _move_body() -> void:
	var p := _battle.player
	var to := Vector2(position.x - p.pos.x, position.z - p.pos.z)
	var far := to.length()
	if state == DEAD and _laid:
		return
	if alive() and far > 4.0 and p.forward().dot(to) < far * 0.4 or alive() and far > 24.0 and _turn_no % 2 == 0:
		return  # out of sight it stands still, far away every other step is enough
	var dt := clampf(_age - _moved_at, 0.0, 0.1)
	if _age - _moved_at > 0.15:  # nobody saw it meanwhile
		_yaw = angle
		_yaw_v = 0.0
	_moved_at = _age
	_look_round(dt)
	beast.turn_to(_yaw)
	if held and alive() and _shaken > 0.0:  # it jerks with every tooth and throws its arms about
		beast.rotation.z = 0.045 * sin(_age * 43.0) + 0.02 * sin(_age * 19.0)
		beast.rotation.x = 0.03 * sin(_age * 37.0 + 1.0)
		beast.act(def.get("writhes", "pain_1"), 0.0, dt, 0.5 + 0.3 * sin(_age * 13.0))
		return
	if _shaken > 0.0:
		_stand_still()
	if _gets_up and state == ALERT:  # its death backwards
		var up := smoothstep(0.0, 1.0, _t / GETS_UP)
		beast.act("death_%d" % (_way + 1), 0.0, dt, 1.0 - up)
		beast.fire(up)
		return
	match state:
		CHASE, ALERT:
			if _stood < 0.12:
				beast.act("walk", 0.0, dt, _step())
				return
		WIND:
			beast.act(_blow("wind"), 0.0, dt, minf(1.0, wound() * 1.3))
			return
		STRIKE:
			var k := _t / _part("strike")
			beast.act(_blow("strike"), 0.0, dt, k * (0.6 + 0.4 * k))  # the swing is seen, not only its end
			return
		PAIN:
			beast.act("pain_%d" % (_way + 1), 0.0, dt, _t / 0.3)
			return
		DYING, DEAD:
			var takes := float(def.get("fall", 0.1)) * (float(_moves["death"][1]) if _moves == FEW else 16.5)
			var k := 1.0 if state == DEAD else minf(1.0, _t / takes)
			beast.act("death_%d" % (_way + 1), 0.0, dt, k)
			beast.fire(1.0 - k)
			_laid = state == DEAD
			return
	_rest_body(dt)


## Its body turns with some weight, too: it speeds up and slows down.
func _look_round(dt: float) -> void:
	var gap := angle_difference(_yaw, angle)
	_yaw_v += clampf(TURNS * TURNS * gap - 2.0 * TURNS * _yaw_v, -150.0, 150.0) * minf(dt, 0.033)
	_yaw = wrapf(_yaw + _yaw_v * dt, -PI, PI)


## What throws it about for one picture (another one beside it, a hit, a step up) comes softly to the eye. While it only
## walks its body is where it is; it leans into its way.
func _glide() -> void:
	var dt := clampf(_age - _glided_at, 0.0, 0.05)
	_glided_at = _age
	var at := position + beast.position
	if _drawn == Vector3.INF or _drawn.distance_to(at) > 1.2 or half or state == DEAD:
		_drawn = at
		_drawn_v = Vector3.ZERO
	else:
		var walks := Vector3(_vel.x, 0, _vel.y)
		for i in 2:
			_drawn_v += (CLINGS * CLINGS * (at + walks * 2.0 / CLINGS - _drawn) - 2.0 * CLINGS * _drawn_v) * dt / 2.0
			_drawn += _drawn_v * dt / 2.0
	var aim := Vector2.ZERO
	if alive() and not held and _way_up():
		var f := Vector2.from_angle(_yaw)
		aim = Vector2(clampf(_vel.dot(f) * 0.022, -0.06, 0.12), clampf(_vel.dot(Vector2(-f.y, f.x)) * 0.02 + _yaw_v * 0.012, -0.12, 0.12))
	_tilt = _tilt.lerp(aim, 1.0 - exp(-9.0 * dt))
	beast.drift(_drawn - at, _tilt)


## On its feet: only then it leans.
func _way_up() -> bool:
	return state == CHASE or state == ALERT


## The movement of its blow.
func _blow(what: String) -> String:
	return what


## How far through its step it is, 0..1.
func _step() -> float:
	return fposmod(_walk / float(_moves["walk"][1]), 1.0)


func _rest_body(dt: float) -> void:
	beast.act("idle", 1.0, dt)


## Before a blow it draws back and up and its fire burns brighter, in the blow it comes forward; a hit makes it sway.
func _lean(to: Vector2) -> void:
	var leans := state == WIND or state == STRIKE or _sway != Vector2.ZERO
	if not leans and not _leans:
		return
	_leans = leans
	var by := _sway
	var tall := 1.0
	var heat := 0.75
	var ahead := to.normalized()
	if state == WIND:
		var k := wound()
		by -= ahead * float(_fight["draw_back"]) * sin(k * PI / 2.0)
		if _moves == FEW and not beast:  # the others draw themselves up in their pictures
			tall += float(_fight["rise"]) * sin(k * PI / 2.0)
		heat += float(_fight["heat"]) * k
		if k > 0.55:  # it trembles
			by += Vector2(sin(_age * 51.0), cos(_age * 43.0)) * 0.012
	elif state == STRIKE:
		var k := 1.0 - clampf(_t / _part("strike"), 0.0, 1.0)
		by += ahead * float(_fight["thrust"]) * k
		heat += float(_fight["heat"]) * k
	tall -= _sway.length() * 0.3
	moved(Vector3(by.x, 0.0, by.y))
	tell("tall", tall)
	glowing(heat)


## Which column shows what it is doing.
func _frame() -> int:
	match state:
		CHASE, ALERT:
			if _stood < 0.12:
				var step := int(_walk) % int(_moves["walk"][1])
				if _moves == FEW:  # between two of the first four stands one of the last four
					return step / 2 if step % 2 == 0 else frames - 4 + step / 2
				return _column("walk", step)
		WIND:  # the last picture stays longest: it is the one to be known by
			return _column("wind", int(wound() * (6.0 if _moves == MANY else 5.0)))
		STRIKE:
			return _column("strike", int(_t / _part("strike") * 3.2 + 0.4))
		PAIN:
			return _column("pain", _way * 2 + int(_t > 0.12) if _moves == MANY else _way)
		DYING, DEAD:
			var last: int = _moves["death"][1] - 1
			var i := last if state == DEAD else mini(last, int(_t / float(def.get("fall", 0.1)) * (0.67 if _moves == MANY and not cut else 1.0)))
			return _column("death", i) + (_way * (last + 1) if _moves == MANY else 0)
	return _column("idle", int(_breath * 2.0) % 6)


func _column(move: String, i: int) -> int:
	return int(_moves[move][0]) + mini(i, int(_moves[move][1]) - 1)
