class_name Waves
extends RefCounted
## The arena: wave after wave comes out of the gates, each dearer than the last.
## Between two of them there is a breath and something to take.

const PRICE := {"crawler": 1.0, "shooter": 2.0, "hunter": 2.5, "burster": 2.0, "moth": 2.0, "brute": 5.0, "warder": 3.5, "caller": 4.5, "sniper": 3.0, "stalker": 3.5, "lurker": 4.0}
const FROM := {"crawler": 1, "shooter": 2, "hunter": 3, "burster": 3, "moth": 4, "brute": 5, "warder": 6, "caller": 7, "sniper": 5, "stalker": 6, "lurker": 6}  # the wave it first comes in
const GUNS := {1: "gun_shotgun", 3: "gun_rifle", 5: "gun_lance", 7: "gun_launcher", 9: "gun_burner"}
const MOST := 14  # at once in the arena; the rest wait behind the gates
const BREATH := 14.0  # time enough to go to the shop
const WARDEN := 8  # it comes in every eighth wave
const BODIES := 24  # the oldest ones are cleared away

var gates: Array[Vector3] = []
var supplies: Array[Vector3] = []
var no := 0  # the wave that goes on
var rest := 3.0  # until the next one

var _b: Battle
var _queue: Array[String] = []
var _next := 0.0


func _init(battle: Battle) -> void:
	_b = battle


func left() -> int:
	return _queue.size() + _b.enemies.filter(func(e: Enemy) -> bool: return e.alive()).size()


func tick(dt: float) -> void:
	if not _b.player.alive:
		return
	if rest > 0.0:
		rest -= dt
		if rest <= 0.0:
			_begin()
		return
	_next -= dt
	if not _queue.is_empty() and _next <= 0.0 and left() - _queue.size() < MOST:
		_next = maxf(0.25, 0.9 - no * 0.04)
		_let_in(_queue.pop_front())
	elif left() == 0:
		rest = BREATH
		_b.said.emit("ВОЛНА %d ОТБИТА" % no, 2.5)
		_b.sounds.play("secret")
		_supply()


## How much the monsters of a wave cost together.
func budget(wave: int) -> float:
	return (3.0 + wave * 2.6 + wave * wave * 0.12) * [0.75, 1.0, 1.25][_b.skill]


func plan(wave: int) -> Array[String]:
	var out: Array[String] = []
	var money := budget(wave)
	if wave % WARDEN == 0:
		out.append(["warden", "bishop", "lord"][(wave / WARDEN - 1) % 3])
		money *= 0.35
	var kinds := PRICE.keys().filter(func(k: String) -> bool: return wave >= int(FROM[k]))
	while money >= 1.0:
		var k: String = kinds[randi() % kinds.size()]
		if float(PRICE[k]) <= money + 0.5:
			out.append(k)
			money -= float(PRICE[k])
		elif money < 2.0:
			out.append("crawler")
			money -= 1.0
	return out


## What a dead monster pays.
func worth(e: Enemy) -> int:
	var pay := 100.0 if e is Boss else float(PRICE.get(e.id, 1.0)) * 10.0
	return int(pay * (2.0 if e.elite != "" else 1.0)) + 5 * maxi(0, mini(_b.streak, 8) - 2)


func _begin() -> void:
	no += 1
	_queue = plan(no)
	_next = 0.0
	_b.said.emit("ВОЛНА %d" % no, 2.5)
	_b.sounds.play("alarm")
	var bodies := _b.enemies.filter(func(e: Enemy) -> bool: return not e.alive())
	for i in maxi(0, bodies.size() - BODIES):
		_b.enemies.erase(bodies[i])
		(bodies[i] as Enemy).queue_free()
	if no == 1:
		_supply()


## Out of a gate that is free and not right beside the player.
func _let_in(id: String) -> void:
	var free := gates.filter(func(g: Vector3) -> bool:
		return _b.far(g) > 7.0 and not _b.enemies.any(func(e: Enemy) -> bool: return e.alive() and e.position.distance_to(g) < 1.4))
	if free.is_empty():
		_queue.push_front(id)
		return
	var at: Vector3 = free[randi() % free.size()]
	var to := _b.player.pos - at
	var kind := ""
	var odds := float(Config.of("elite")["odds"][_b.skill])
	if no >= int(Config.of("elite")["wave"]) and Enemy.can_be_elite(id) and randf() < odds:
		kind = ["steel", "swift", "fiery"].pick_random()
	var e := _b.add_enemy(id, at, rad_to_deg(Vector2(to.x, to.z).angle()), kind)
	if e is Boss:
		_b.boss = e
	e.wake()
	_b.view.flash(at + Vector3.UP, 5.0, Color(1.2, 0.35, 0.2), 0.5)
	_b.litter.burst([Litter.EMBER], 8, at + Vector3.UP * 0.6, 3.0, 0.8, 1.0, 1.0)
	_b.noise("bolt", at, 0.8, 0.6)


## What lies there already is not laid twice.
func _supply() -> void:
	var things: Array[String] = ["medkit", "shells", "shells", "bullets"]
	if _b.player.hp < 50.0:
		things.append("medkit")
	if no % 2 == 0:
		things.append("armor")
	if _b.arsenal.has("lance"):
		things.append("cells")
	if _b.arsenal.has("launcher"):
		things.append("grenades")
	if _b.arsenal.has("burner"):
		things.append("fuel")
	var gun: String = GUNS.get(no if no == 1 else no + 1, "")
	if gun != "" and not _b.arsenal.has(gun.trim_prefix("gun_")):
		things.push_front(gun)
	var places := supplies.filter(func(s: Vector3) -> bool:
		return not _b.pickups.any(func(p: Pickup) -> bool: return Vector2(p.position.x - s.x, p.position.z - s.z).length() < 0.5))
	places.shuffle()
	for i in mini(things.size(), places.size()):
		_b._put(things[i], places[i])
