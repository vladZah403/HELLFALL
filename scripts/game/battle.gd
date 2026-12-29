class_name Battle
extends RefCounted
## Everything that happens in a level: monsters, shots, blasts, things to take,
## doors, secrets and the way out. One call of tick() is one step of the game.

signal geared  # there is a new weapon or a part
signal improved  # a part went on the weapon in hand
signal said(text: String, seconds: float)
signal noted(what: String, n: int)  # something that is counted, see Feats
signal trading  # the player stands at the shop
signal tinkering  # the player stands at the workbench
signal opened(page: String)  # of a terminal, see Story
signal played(tape: String)  # on a recorder, or found, see Voices
signal shook(power: float)
signal struck(what: String)  # the player's shot met a monster: "hit", "head" or "kill"
signal closing  # the last one lies there and `end_due` was set
signal leaving  # he stands in the cage and `dose_due` is set: see Dose
signal remembered  # the checkpoint is reached, see `reached`

const DOOR_NEAR := 2.6  # metres at which a door opens by itself
const FOV := 64.0  # degrees the eye sees up and down
const AIM := 0.075  # how far beside the crosshair a shot still finds its height
const SKILLS := ["НОВОБРАНЕЦ", "БОЕЦ", "ВЕТЕРАН"]
const HURTS := [0.6, 1.0, 1.15]  # how much of a blow the player feels
const HEAD := 1.5  # a shot into the head, only with the mouse
const BUTT := 40.0  # damage of a blow with the gun
const BUTT_REACH := 1.35
const FRAMES := {"explosion": 10, "puff": 5, "spark": 5, "blood": 5}  # of the short films, see tools/make_things.py
const LOB := 15.0  # how fast a charge leaves the launcher
const FALL := 14.0
const FUSE := 1.7  # seconds until it blows up by itself
const KEY_NAMES := {"red": "НУЖНА КРАСНАЯ КАРТА", "blue": "НУЖНА СИНЯЯ КАРТА", "pass": "НУЖЕН ПРОПУСК ДОКТОРА ВЕРНА", "handle": "У РЫЧАГА НЕТ РУКОЯТИ"}

var _beat := 0
var second := false  # the right button is held
var _roar := 0.0  # until the fire is heard anew
var _was_second := false
var _volley := 0  # shots still to come of this pull
var _next_shot := 0.0
var _hit_last: Enemy = null  # whom the last shot met first
var level: Level
var view := LevelView.new()
var litter := Litter.new()
var sparks := Sparks.new()
var chunks := Chunks.new()
var _spurts: Array = []  # wounds that still pump: [whose, how high, seconds, until the next drop, which way]
var smoke: Smoke  # and the streaks of the shots; only with the extras of the look
var flames := Flames.new()
var flow: Flow
var air: AirFlow  # for those that fly
var siege: NearFlow  # for those that cannot get to the player
var lost := false  # there is one of these now
var player := Player.new()
var arsenal := Arsenal.new()
var sounds: Sounds
const SCRAP_ON_BODY := 6

var canisters: Array[Canister] = []  # and other things that can be shot, see Thing
var around: Array[Canister] = []  # those of them near the player: a level has many hundreds
var _close: Array[Canister] = []  # and those the player could touch
var scenery: Array[Thing] = []  # and those that cannot
var enemies: Array[Enemy] = []
var living: Array[Enemy] = []  # those of them that are alive in this step
var crowd := {}  # the same by squares of two metres: who can stand in whose way
var pickups: Array[Pickup] = []
var echo := Echo.new()
var dose_due := false
var end_due := false  # when the boss falls it is the end of the game: see Finale
var _ended := 0.0
var _left := false
var kills := 0
var _gust_in := 0.0
var _refused: Level.Mover = null  # the locked door the player stands at
var _plates: Array[Vector3] = []  # the middle of each cell that glows now and then
var _glow_in := 0.0
var _told_heat := 0
var _warned := 0  # of a squall
var streak := 0  # killed one right after the other
var streak_for := 0.0  # seconds until that is over
var best_streak := 0
var money := 0  # in the arena
var kept: Array[Texture2D] = []  # sheets of monsters that have not come yet
var points := 0  # all that was earned there
var pages: Array[String] = []  # of the terminals, read in this level
var secrets := 0
var all_secrets := 0
var time := 0.0
var finished := false
var gained := 0  # scrap in this level
var _told_off := -9.0
var plus := 0  # how often the game was won before: a new game+
var skill := 1
var boss: Boss = null
var waves: Waves = null  # only in the arena
var goals: Goals
var ambushes: Ambushes
var talking := false  # the dispatcher speaks: nobody jumps out meanwhile
var falls := 0  # how often the player has died in this level
var tally := {}  # what was done in this level, by what noted() says, and "taken": the health lost
var slow_for := 0.0  # the moment the warden falls
var breath := 0.0  # until the next monster may begin a blow
var _seats := 0  # monsters of the level's file so far: the number of one stays, whatever is changed in the test mode
var laid: Array[int] = []  # the lines of what lay there to take
var reached := {}  # the run as it was at the checkpoint of this level

var _world: Node
var _bolts: Array = []  # [Billboard, direction, speed, damage, age, who fired, its picture]
var _charges: Array = []  # [Billboard, velocity, age, weapon, from there to the barrel]
var _effects: Array = []  # [Billboard, age, seconds per frame]
var _waves: Array = []  # [middle, radius, speed, damage, until the next sparks]
var _pops: Array = []  # bursters about to go off: [seconds, where, power, reach]
var _later: Array = []  # blasts to come: [seconds, where]
var free_aim := false  # the mouse aims up and down; otherwise a shot finds the height itself
var _aimed := INF  # how far away the last shot found something
var _marks: Array = []  # checkpoints not reached yet: [where, angle]
var _look := Config.of("look")
var _saw := Config.of("saw")
var _saw_t := -1.0  # seconds since the cutter was drawn, less than 0: it is not in hand
var _splats := 0
var _sawn: Enemy = null  # whom it cuts
var _jets: Array = []  # hot gas: [where, seconds left, until the next cloud, until it scalds again]
var _rich := false  # it reeled: this pays more
var _spray := 0.0
var _wet := 0.0  # blood on the glass before the eyes, see Hud
var _soles := 0.0  # steps that still leave blood
var _muzzles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/guns.json"))
var _wisp := 0.0  # seconds until the next bit of smoke out of the barrel
var _fight := Config.of("fight")
var _turns_in := 0.0  # until it is settled again whose turn it is
var _thud := false  # this shot has been heard to hit
var _headed := false  # this shot has met a head already
var _loose: Array = []  # plates of the floor about to sink: [mover, seconds]
var _told_floor := 0
var _fires: Array = []  # what still burns: [where, seconds left, its picture, until it bites again]
var _rain: Array = []  # fire about to come down: [seconds, where, damage]
var rats: Array[Rat] = []
var first_echo := false  # the cyrite is in him, but he has not called yet
var _torn: Array = []  # cables that throw sparks: [where, seconds until the next]


func _init(path: String, world: Node, s: Sounds, how_hard := 1, carry := {}, rich := false) -> void:
	skill = how_hard
	plus = clampi(int(carry.get("plus", 0)), 0, int(Config.of("plus")["most"]))
	level = Level.load_file(path)
	flow = Flow.new(level)
	air = AirFlow.new(level)
	siege = NearFlow.new(level)
	for f: Flow in [flow, air, siege]:  # while the curtain is down
		f._look_at_ways()
	sounds = s
	_world = world
	world.add_child(view)
	view.setup(level, rich)
	world.add_child(litter)
	litter.setup(view)
	for c in level.region.size():
		if level.region[c] >= 0 and level.legend[level.kind[c]].has("heat"):
			_plates.append(Vector3(c % level.w + 0.5, level.floor_h[c], level.row(c) + 0.5))
	world.add_child(chunks.setup(view, litter))
	world.add_child(flames)
	world.add_child(echo)
	flames.setup(self)
	if _look["extras"]:
		smoke = Smoke.new()
		world.add_child(smoke)
		smoke.setup(view)
	sparks.setup(view)
	world.add_child(sparks)
	effects(rich)
	litter.fell.connect(func(kind: int, at: Vector3) -> void:
		if kind in [Litter.CASE, Litter.SHELL]:
			noise("casing", at, 2.0)
		elif randf() < 0.3:
			noise("splat", at, 2.0))
	for p: Dictionary in level.props:
		if p["what"] == "sparks":
			_torn.append([Vector3(p["at"][0], p["at"][1], p["at"][2]), randf_range(0.5, 3.0), 1.0])
	for lamp in view.lamps.all:  # one that is failing drops sparks now and then
		if lamp.fx == "flicker" and lamp.halo > 1.0:
			_torn.append([lamp.at - Vector3(0, 0.25, 0), randf_range(1.0, 7.0), 3.0])
	_let_rats_in()
	player.spawn(level)
	player.toughness = HURTS[skill] * (1.0 + float(Config.of("plus")["hurts"]) * plus)
	goals = Goals.new(self, path.get_file().get_basename())
	ambushes = Ambushes.new(self, path.get_file().get_basename())
	noted.connect(func(what: String, n: int) -> void: tally[what] = int(tally.get(what, 0)) + n)
	player.hurt.connect(func(n: int, _from: Vector3) -> void: tally["taken"] = int(tally.get("taken", 0)) + n)
	if not carry.is_empty():
		unpack(carry)
	if path.get_file().get_basename() in ["plateau", "forge", "cathedral", "mine", "hell"]:  # he took the syringe at the end of the laboratories
		player.cyrite.open = true
	for m in level.movers:
		all_secrets += 1 if m.secret else 0
	for no in level.things.size():
		var t: Array = level.things[no]
		for was: Array in level.gone.get(no, []):
			_seats += int(Enemy.knows(was[0]) and _meant(was))
		var mark := _mark(t)
		if not _meant(t):
			continue
		var at := level.place_of(no)
		if t[0] == "gate" or t[0] == "supply":
			if not waves:
				waves = Waves.new(self)
			(waves.gates if t[0] == "gate" else waves.supplies).append(at)
		elif t[0] == "checkpoint":
			_marks.append([at, deg_to_rad(float(t[3]))])
		elif Enemy.knows(t[0]):
			var early := plus > 0 and at.distance_to(player.pos) < float(Config.of("plus")["eases"])  # the first room is as it was
			var who: String = t[0] if early or mark.rstrip("avrdc") != mark else _other(t[0], _seats)
			enemies.append(Enemy.make(who, at, float(t[3]), self, "" if early else _elite(who, _seats)).harden(plus))
			enemies[-1].set_meta("no", level.line_of[no])
			enemies[-1].set_meta("seat", _seats)
			_seats += 1
			enemies[-1].waits = mark.ends_with("a")
			world.add_child(enemies[-1])
			if mark != "" and mark[-1] in "vrdc":
				ambushes.hide(enemies[-1], mark[-1])
			if enemies[-1] is Boss:
				boss = enemies[-1]
		else:
			var one := stand(t, at)
			one.set_meta("no", level.line_of[no])
			if one is Pickup:
				laid.append(level.line_of[no])
	if plus > 0:
		_scatter()
	if carry.get("at") is Vector3:
		_take_up(carry)


## The last word of a line: "23" only for the second and third skill, "a" an ambush, "v", "r", "d" or "c" one that lurks, see
## Enemy.lurks. With an object it is what it holds.
static func _mark(t: Array) -> String:
	return t[-1] if t[-1] is String and t.size() > 1 and not Thing.knows(t[0]) else ""


## Whether it is there at this skill.
func _meant(t: Array) -> bool:
	var mark := _mark(t)
	return mark.rstrip("avrdc") == "" or str(skill + 1) in mark or plus > 0 and "3" in mark and Enemy.knows(t[0])


## Whatever does not live, from its line in the level's file.
func stand(t: Array, at: Vector3) -> Billboard:
	if t[0] == "canister":
		canisters.append(Canister.new().place(at))
		_world.add_child(canisters[-1])
		return canisters[-1]
	if not Thing.knows(t[0]):
		_put(t[0], at)
		return pickups[-1]
	var one := Thing.make(t[0], at, self, t[3] if t.size() > 3 and t[3] is String else "", float(t[-1]) if t.size() > 3 and not t[-1] is String else NAN)
	_world.add_child(one)
	if one.def.has("scenery"):
		scenery.append(one)
		one.tick(0.0, view)
	else:
		canisters.append(one)
	return one


func _put(id: String, at: Vector3) -> void:
	pickups.append(Pickup.make(id, at))
	_world.add_child(pickups[-1])


## Bought: it lies at the feet of the player, who takes it at once.
func hand(id: String) -> void:
	_put(id, Vector3(player.pos.x, level.floor_h[level.cell_at(player.pos)], player.pos.z))


## The option of the menu: light in the air, sparks from the graphics card and what else goes with it.
func effects(on: bool) -> void:
	view.effects(on)
	litter.sparks = sparks if on else null


func free_nodes() -> void:
	sparks.queue_free()
	echo.queue_free()
	view.queue_free()
	litter.queue_free()
	chunks.queue_free()
	if smoke:
		smoke.queue_free()
	for f: Array in _fires:
		f[2].queue_free()
	_fires.clear()
	for list: Array in [canisters, enemies, pickups, scenery, rats]:
		for n: Node in list:
			n.queue_free()
		list.clear()
	for list: Array in [_bolts, _charges, _effects]:
		for e: Array in list:
			(e[0] as Node).queue_free()
		list.clear()


## What the player takes along to the next level. Cards stay behind.
func pack() -> Dictionary:
	return {"hp": maxf(player.hp, 50.0), "armor": player.armor, "ammo": arsenal.ammo.duplicate(),
			"weapons": arsenal.weapons.map(func(w: Weapon) -> String: return w.id), "current": arsenal.current.id,
			"parts": arsenal.parts, "improved": arsenal.weapons.map(func(w: Weapon) -> int: return w.parts),
			"scrap": arsenal.scrap, "tuned": arsenal.tuned.duplicate(true), "mods": arsenal.mods.duplicate(true), "plus": plus, "cyrite": player.cyrite.pack()}


func unpack(d: Dictionary) -> void:
	player.hp = clampf(float(d.get("hp", 100.0)), 1.0, 100.0)
	player.armor = clampf(float(d.get("armor", 0.0)), 0.0, 100.0)
	player.cyrite.unpack(d.get("cyrite"))
	arsenal.scrap = maxi(0, int(d.get("scrap", 0)))
	arsenal.tuned = {}
	var had: Variant = d.get("tuned", {})
	for id: String in Config.shop()["weapons"]:
		for kind: String in Config.shop()["weapons"][id]:
			var n := clampi(int(had.get(id, {}).get(kind, 0)), 0, (Config.shop()["prices"] as Array).size()) if had is Dictionary else 0
			if n > 0:
				arsenal.tuned[id] = arsenal.tuned.get(id, {})
				arsenal.tuned[id][kind] = n
	arsenal.mods = {}
	var has: Variant = d.get("mods", {})
	for id: String in Config.shop()["weapons"]:
		for part: Variant in (has.get(id, []) if has is Dictionary else []):
			if int(part) >= 1 and int(part) <= (Weapon.numbers(id, 0).get("up", []) as Array).size():
				arsenal.own(id, int(part))
	var better: Array = d.get("improved", [])
	var ids: Array = d.get("weapons", [])
	for i in ids.size():
		var n := int(better[i]) if i < better.size() else 0
		if ids[i] == "pistol" and (n > 0 or arsenal.tuned.has("pistol")):
			arsenal.weapons[0] = Weapon.make("pistol", n, arsenal.tuned.get("pistol", {}))
			arsenal.current = arsenal.weapons[0]
			arsenal.own("pistol", arsenal.current.parts)
		else:
			arsenal.take_weapon(ids[i], n)
	arsenal.parts = clampi(int(d.get("parts", 0)), 0, 99)
	for kind: String in arsenal.ammo:
		arsenal.ammo[kind] = clampi(int(d.get("ammo", {}).get(kind, 0)), 0, arsenal.most(kind))
	arsenal.hold(d.get("current", "pistol"))


## At the checkpoint: what the player has, who is dead, what is left to take.
func _remember(mark: Array) -> void:
	_marks.erase(mark)
	reached = pack()
	reached.merge({"at": mark[0], "angle": mark[1], "marks": _marks.duplicate(), "keys": arsenal.keys.duplicate(), "time": time, "secrets": secrets, "gained": gained, "falls": falls, "tally": tally.duplicate(), "ambushes": ambushes.done.duplicate(), "goal": goals.no, "best_streak": best_streak,
			"seen": level.seen.duplicate(), "found": [], "sprung": [], "pressed": level.pressed.duplicate(), "dead": [], "left": pickups.map(func(i: Pickup) -> Array: return [i.id, i.position]), "loose": [], "taken": []})
	reached["hp"] = 100.0  # a new try begins in good health
	reached["armor"] = maxf(player.armor, 50.0)
	for i in level.movers.size():
		if level.movers[i].found:
			reached["found"].append(i)
		if level.movers[i].trap != "" and level.movers[i].state != Level.Mover.REST:
			reached["sprung"].append(i)
	for e in enemies:
		if not e.alive() and e.lurks == "" and e.has_meta("seat"):  # not one that was called in the fight
			reached["dead"].append([e.get_meta("seat"), e.position])
	var there := {}
	for i in pickups:
		if i.has_meta("no"):
			there[i.get_meta("no")] = true
		else:
			reached["loose"].append([i.id, i.position])
	for no in laid:
		if not there.has(no) and level.lines[no] != null:
			reached["taken"].append(level.lines[no].slice(0, 3))
	said.emit("ПРОГРЕСС ЗАПИСАН", 2.5)
	remembered.emit()


## The checkpoints not reached yet: [where, angle].
func marks_ahead() -> Array:
	return _marks


## The level as it was when the checkpoint was reached.
func _take_up(d: Dictionary) -> void:
	reached = d
	_marks = d["marks"].duplicate()
	player.pos = d["at"]
	player.angle = d["angle"]
	player.pitch = 0.0
	time = d["time"]
	secrets = d["secrets"]
	gained = int(d.get("gained", 0))
	falls = int(d.get("falls", 0))
	best_streak = int(d.get("best_streak", 0))
	tally = (d.get("tally", {}) as Dictionary).duplicate()
	ambushes.done = (d.get("ambushes", []) as Array).duplicate()
	for k: String in d["keys"]:
		arsenal.keys.append(k)
	for i: int in d["found"]:
		level.movers[i].found = true
	for i: int in d.get("sprung", []):  # walls and gates that were open stay open
		level.launch(level.movers[i])
	for id: String in d.get("pressed", []):
		level.press(id)
	goals.take_up(int(d.get("goal", 0)))
	if not level.pressed.is_empty():
		view.rebuild()
	var seated := {}
	for e in enemies:
		seated[e.get_meta("seat")] = e
	kills = 0
	for one: Array in d["dead"]:
		var e: Enemy = seated.get(int(one[0]))
		if e:
			e.lurks = ""
			e.visible = true
			e.lie_dead(one[1])
			kills += 1
	if d.get("seen") is PackedByteArray and d["seen"].size() == level.seen.size():
		level.seen = d["seen"].duplicate()
	var gone := []
	if d.has("taken"):
		var taken: Array = d["taken"].duplicate()
		for i in pickups:
			for t: Array in taken:
				if Editor.same(level.lines[i.get_meta("no")], t):
					gone.append(i)
					taken.erase(t)
					break
	else:  # a run saved by an older version
		gone = pickups.duplicate()
	for i: Pickup in gone:
		pickups.erase(i)
		i.queue_free()
	for i: Array in d.get("loose", d["left"]):
		_put(i[0], i[1])


func far(p: Vector3) -> float:
	return p.distance_to(player.pos)


## A sound from somewhere in the level; `dull`: how much faster it fades than usual.
func noise(id: String, at: Vector3, dull := 1.0, pitch := 1.0) -> void:
	var d := at - player.pos
	var away := d.length() * dull
	if away > 6.0 and not level.sees(player.eye(), at + Vector3(0, 0.5, 0)):
		away *= 1.35  # behind walls
	var f := player.forward()
	var side := Vector2(-f.y, f.x).dot(Vector2(d.x, d.z)) / maxf(d.length(), 0.1) * minf(1.0, d.length() / 1.5)
	sounds.play(id, away, pitch, side)


func tick(dt: float, go: Vector2, firing: bool, slow: bool) -> void:
	time += dt
	streak_for -= dt
	if streak_for <= 0.0:
		streak = 0
	var solids := []
	var bodies := [[player.pos, Player.RADIUS, Player.TALL]]
	living.clear()
	crowd.clear()
	_look_about()
	for c in _close:
		if not (c is Thing and (c as Thing).def.has("body")):
			solids.append([c.position, c.radius, c.height])
	for e in enemies:
		if e.alive():
			living.append(e)
			var square := Vector2i(floori(e.position.x / 2.0), floori(e.position.z / 2.0))
			if crowd.has(square):
				crowd[square].append(e)
			else:
				crowd[square] = [e]
			solids.append([e.position, e.radius, e.height])
			if e.state != Enemy.SLEEP:
				bodies.append([e.position, e.radius, e.height])
	for n: Array in level.move(dt, bodies):
		if (n[0] as Level.Mover).crack:
			_ice(n[0], n[1])
			continue
		noise("mover_" + n[1], _middle(n[0]))
	_doors()
	player.tick(dt, go * (float(_saw["walk"]) if sawing() else 1.0), slow, solids)
	flow.update(player.pos, dt)
	if living.any(func(e: Enemy) -> bool: return e is Flyer):  # those asleep, too: a shot must know at once who hears it
		air.update(player.pos, dt)
	if lost:
		siege.update(player.pos, dt)
		lost = false
	_tick_cyrite(dt)
	_look_round()
	_gust(dt)
	_squall(dt)
	_glow(dt)
	arsenal.tick(dt)
	_pull(firing, dt)
	player.guarded = sawing()
	_after_shot(arsenal.current)
	if arsenal.lands(dt) and player.alive:
		_bash()
	_cut_on(dt)
	_give_turns(dt)
	_beat += 1
	for i in enemies.size():
		var e := enemies[i]
		if e.state == Enemy.CHASE and e.foe == null and far(e.position) > 26.0:  # those far away walk in turns, two steps at once
			if (i + _beat) % 2 == 0:
				e.tick(dt * 2.0)
		else:
			e.tick(dt)
	_tick_bolts(dt)
	_tick_charges(dt)
	_tick_waves(dt)
	var here := around.duplicate()
	for i in here.size():
		var c: Canister = here[i]
		if c.placed and c.fuse < 0.0 and (far(c.position) > 30.0 or (c.quiet and c._pale_for <= 0.0 and (i + _beat) % 8 != 0)):
			continue  # nobody sees it, or nothing about it changes
		if c.tick(dt, view):
			_blow_up(c)
	for o: Array in _pops.duplicate():
		o[0] -= dt
		if o[0] <= 0.0:
			_pops.erase(o)
			_blast(o[1], o[2], o[3])
	_tick_rain(dt)
	_tick_fires(dt)
	_tick_floor(dt)
	_tick_jets(dt)
	_greet()
	if waves:
		waves.tick(dt)
	goals.tick(dt)
	ambushes.tick(dt)
	_tick_pickups(dt)
	_tick_effects(dt)
	_tick_torn(dt)
	for r: Rat in rats:
		if far(r.position) < 22.0:
			r.tick(dt, view, player.pos)
	_spurt(dt)
	chunks.tick(dt)
	litter.tick(dt)
	_roar -= dt
	flames.tick(dt)
	if smoke:
		_smoulder(dt)
		smoke.tick(dt)
	if _beat % 2 == 0 or enemies.size() < 20:
		_shade()
	_light_up()
	_wet = move_toward(_wet, 0.0, dt * 0.22)
	_thunder(dt)
	for m: Array in _marks.duplicate():
		if player.alive and player.on_floor and absf(player.pos.y - m[0].y) < 0.3 and far(m[0]) < 3.0:
			_remember(m)
	if dose_due and not _left and player.alive and player.on_floor and level.def_at(player.pos).has("wound"):
		_left = true
		leaving.emit()
	if closes():
		_ended += dt
		if _ended > 5.0 and player.alive and player.on_floor:
			end_due = false
			closing.emit()
		return
	if player.alive and level.def_at(player.pos).has("exit") and player.on_floor and not finished:
		if boss and boss.alive():  # nobody leaves before it is dead
			if time > _told_off:
				_told_off = time + 4.0
				sounds.play("denied")
				said.emit("СНАЧАЛА УБЕЙ БОССА", 2.5)
		elif dose_due:
			if not _left:
				_left = true
				leaving.emit()
		else:
			finished = true


## The last one has fallen: there is nothing left to do.
func closes() -> bool:
	return end_due and boss != null and not boss.alive()


const ABOUT := 34.0  # metres
var _about := Vector4(INF, 0, 0, 0)  # where the player was when `around` was made, and how many things there were


## Who is near changes slowly: looked up six times a second, or at once when the player jumps or a thing comes or goes.
func _look_about() -> void:
	var now := Vector4(player.pos.x, player.pos.y, player.pos.z, canisters.size())
	if _beat % 10 != 0 and now.w == _about.w and now.distance_to(_about) < 3.0:
		return
	_about = now
	around.clear()
	_close.clear()
	for c in canisters:
		if not c.placed or c.fuse >= 0.0 or far(c.position) < ABOUT:
			around.append(c)
			if far(c.position) < 7.0:
				_close.append(c)


func _shade() -> void:
	var all := []
	for e in enemies:
		if e.alive() and not (e is Stalker and (e as Stalker).veil > 0.5):  # it would give it away
			all.append([e.position, e.radius])
	for c in around:
		if c.position.distance_squared_to(player.pos) < 600.0:  # farther away none is drawn
			all.append([c.position, c.radius])
	for i in pickups:
		all.append([i.position, 0.2])
	for c: Array in _charges:
		all.append([(c[0] as Node3D).position, 0.12])
	litter.shade(all, player.pos)


## What flies and glows lights the walls on its way.
func _light_up() -> void:
	view.steady.clear()
	for b: Array in _bolts:
		var s: Billboard = b[0]
		view.steady.append([s.position, 3.4, Color(0.7, 0.34, 0.1) if b[6] == "fireball" else Color(0.12, 0.6, 0.7), 1.0, 1.0])
	for c: Array in _charges:
		view.steady.append([(c[0] as Node3D).position, 2.4, Color(0.6, 0.35, 0.1), 1.0, 1.0])
	for e in enemies:  # a blow shows in the light before it falls
		if e.state == Enemy.WIND and e.def.has("glare"):
			var c: Array = e.def["glare"]
			var k := e.wound()
			view.steady.append([e.chest(), 1.5 + 2.5 * k, Color(c[0], c[1], c[2]) * (0.3 + k), 1.0, 1.0])
		if e is Caller and (e as Caller).calling():
			view.steady.append([(e as Caller).calling().position + Vector3.UP * 0.4, 1.0 + 2.5 * e.wound(), Color(0.7, 0.25, 1.1) * (0.4 + e.wound()), 1.0, 1.0])
	if boss and boss.alive() and (boss as Boss).night > 0.0:  # all the light there is
		view.steady.append([boss.position + Vector3.UP * boss.height, 9.0, Color(1.5, 0.75, 0.25), 1.0, 1.0])
	for r: Array in _rain:
		view.steady.append([r[1] + Vector3.UP * 0.4, 2.6, Color(1.5, 0.5, 0.1) * clampf(1.3 - float(r[0]), 0.2, 1.3), 1.0, 1.0])
	for i in range(0, _fires.size(), 3):
		view.steady.append([_fires[i][0] + Vector3.UP * 0.6, 5.0, Color(1.0, 0.45, 0.12) * randf_range(0.8, 1.15), 1.0, 1.0])
	view.steady.sort_custom(func(a: Array, b: Array) -> bool: return far(a[0]) < far(b[0]))


## Where the barrel ends in the picture of the weapon, `far` metres into the room.
func _barrel(w: Weapon, far: float) -> Vector3:
	var p: Array = _muzzles[w.id]["muzzle"] if _muzzles.has(w.id) else [0.0, 60.0]
	var k := tan(deg_to_rad(FOV) / 2.0) / 180.0 * float(_look["weapon"]) * far  # Arms keeps the muzzle at the same place of the screen
	return player.eye() + player.view() * Vector3(p[0] * k, -p[1] * k, -far)


## For half a second after a shot smoke comes out of the barrel.
func _smoulder(dt: float) -> void:
	var w := arsenal.current
	_wisp -= dt
	if w.pierce or w.burns > 0.0 or w.since() > 0.55 or w.since() < 0.04 or _wisp > 0.0 or not player.alive:
		return
	_wisp = 0.05
	var on := Vector3(player.vel.x, 0, player.vel.y)
	smoke.puff(_barrel(w, 1.1), on * 0.8 + Vector3(randf_range(-0.1, 0.1), 0.45, randf_range(-0.1, 0.1)), 0.7, 0.05, 0.26, 0.34 * (1.0 - w.since()))


## One for every so many metres of the level, always at the same places, by the walls.
func _let_rats_in() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = level.w * 1000 + level.h
	for n in 400:
		if rats.size() >= mini(14, level.regions.size()):
			return
		var c := dice.randi_range(0, level.region.size() - 1)
		if level.region[c] < 0 or level.regions[level.region[c]].mover or level.sky_over(c) or level.legend[level.kind[c]].has("hurt"):
			continue
		if [c - 1, c + 1, c - level.w, c + level.w].any(func(o: int) -> bool: return o >= 0 and o < level.region.size() and level.region[o] < 0):
			var r := Rat.make(level, Vector3(c % level.w + 0.5, level.floor_h[c], level.row(c) + 0.5))
			rats.append(r)
			_world.add_child(r)


## A shot or a blast that comes too near.
func _hit_rats(at: Vector3, near: float) -> void:
	for r: Rat in rats.duplicate():
		if r.position.distance_to(at) < near:
			rats.erase(r)
			_effect("blood", r.position + Vector3(0, 0.12, 0), 0.5, 0.05, 0.0)
			litter.splash(r.position + Vector3(0, 0.1, 0), Vector3.UP, 1.0)
			litter.stain(Litter.SPLAT, r.position, 0.4)
			r.queue_free()


func _tick_torn(dt: float) -> void:
	for t: Array in _torn:
		t[1] -= dt
		if t[1] <= 0.0:
			t[1] = randf_range(0.08, 0.3) if randf() < 0.55 else randf_range(1.5, 5.0) * float(t[2])
			if far(t[0]) > 32.0:
				continue
			litter.burst([Litter.EMBER], 6, t[0], 2.0, 0.7, 0.3, 1.0)
			view.flash(t[0], 4.5, Color(0.55, 0.7, 1.2), 0.12)


## Thin ice: it cracks under a foot, then goes down; the water closes over it, later it freezes again.
func _ice(m: Level.Mover, what: String) -> void:
	var at := _middle(m)
	if what == "crack":
		noise("crack", at, 0.7, 1.3)
	elif what == "start" and m.state == Level.Mover.GOING:
		noise("crack", at, 0.6, 0.7)
		litter.burst([Litter.SCRAP], 10, at + Vector3(0, 0.2, 0), 2.6, 1.6)
		for i in 5:
			_effect("puff", at + Vector3(randf_range(-1, 1), 0.1, randf_range(-1, 1)), 0.7, 0.05)


## In the blizzard: clouds of snow go by at the height of the eyes.
func _gust(dt: float) -> void:
	_gust_in -= dt
	if _gust_in > 0.0 or not smoke or level.haze != "snow" or not level.sky_over(level.cell_at(player.pos)):
		return
	_gust_in = 0.16
	var at := player.eye() + Vector3(randf_range(-9, 3), randf_range(-1.2, 1.6), randf_range(-8, 6))
	if level.is_open(at):
		smoke.puff(at, Vector3(7.0, -0.4, 2.6), 1.5, 0.9, 2.6, 0.2, Color(0.9, 0.95, 1.0), Color(0.12, 0.14, 0.17))


## On the plateau the sand comes in squalls: nobody sees far then, and the player is told so the first times.
func _squall(dt: float) -> void:
	if level.haze != "sand" or not level.sky_over(level.cell_at(player.pos)):
		return
	var thick := Level.squall(time)
	if thick > 0.3 and Level.squall(time - dt) <= 0.3 and fmod(time, Level.SQUALL) < 24.0 and _warned < 3:
		_warned += 1
		said.emit("ШКВАЛ! ИЗДАЛИ ТЕБЯ НЕ ВИДНО", 3.0)
	if _gust_in > 0.0 or not smoke or thick < 0.2:
		return
	_gust_in = 0.1
	var at := player.eye() + Vector3(randf_range(-9, 3), randf_range(-1.2, 1.8), randf_range(-8, 6))
	if level.is_open(at):
		smoke.puff(at, Vector3(9.0, -0.2, 3.0), 1.6, 1.0, 3.0, 0.24 * thick, Color(0.62, 0.4, 0.28), Color(0.1, 0.06, 0.04))


## The plates over the furnaces: a hiss and steam first, then they burn everybody on them.
func _glow(dt: float) -> void:
	if _plates.is_empty():
		return
	var t := fmod(time, Level.HEAT)
	if t >= 12.0 and t - dt < 12.0:
		var near: Vector3 = _plates[0]
		for at: Vector3 in _plates:
			near = at if far(at) < far(near) else near
		if far(near) < 24.0:
			noise("steam", near, 0.6, 0.7)
			noise("alarm", near, 0.9, 0.8)
			if _told_heat < 3:
				_told_heat += 1
				said.emit("РЕШЁТКИ РАСКАЛЯЮТСЯ!", 2.0)
	if Level.heat(time) <= 0.05:
		return
	_glow_in -= dt
	if _glow_in > 0.0:
		return
	_glow_in = 0.4
	for at: Vector3 in _plates:
		if far(at) < 26.0 and randf() < 0.16:
			if smoke:
				smoke.puff(at + Vector3(0, 0.1, 0), Vector3(randf_range(-0.2, 0.2), 1.6, randf_range(-0.2, 0.2)), 1.2, 0.3, 1.1, 0.16, Color(0.8, 0.7, 0.62), Color(0.16, 0.05, 0.02))
			if Level.heat(time) > 0.95:
				litter.burst([Litter.EMBER], 1, at + Vector3(0, 0.1, 0), 2.2, 0.5, 1.0, 1.0)
	var hot := level.glows(player.pos, time) if player.alive else 0.0
	if hot > 0.0:
		player.damage(hot * 0.4)
	for e in enemies:
		if e.alive() and not e is Boss and not e is Flyer:
			hot = level.glows(e.position, time)
			if hot > 0.0:
				e.hit(hot * 0.4)


## Doors open for a player who comes near and stay open while they are there; one with a lock needs its card.
func _doors() -> void:
	if not player.alive:
		return
	for m in level.movers:
		if not Level.opens(m) or not level.before(m, player.pos, DOOR_NEAR):
			if m == _refused and not level.before(m, player.pos, DOOR_NEAR + 1.5):
				_refused = null
			continue
		if m.key != "" and not m.key in arsenal.keys:
			if _refused != m:
				_refused = m
				sounds.play("locked")
				said.emit(KEY_NAMES[m.key], 2.0)
		elif goals.shut(m.key):
			if _refused != m:
				_refused = m
				sounds.play("locked")
				said.emit("НЕТ ПИТАНИЯ: ЗАПУСТИ ГЕНЕРАТОР", 2.5)
		elif m.state == Level.Mover.AWAY:
			m.timer = maxf(m.timer, 0.8)
		elif m.state != Level.Mover.GOING:
			level.launch(m)


## Under the open sky the thunder comes a second after the lightning.
func _thunder(dt: float) -> void:
	if level.haze == "sand" and fmod(time, Level.STORM) >= 5.1 and fmod(time - dt, Level.STORM) < 5.1:
		sounds.play("thunder", 2.0, randf_range(0.8, 1.1), randf_range(-0.6, 0.6))


## For the map: marks what lies ahead and right around the player.
func _look_round() -> void:
	if not player.alive:
		return
	var eye := player.eye()
	for i in 4:
		var a := player.angle + randf_range(-0.85, 0.85)
		var dir := Vector3(cos(a), 0, sin(a))
		var wall := level.ray(eye, dir, 24.0)
		var end: float = wall.get("t", 24.0)
		var t := 0.0
		while t < end:
			level.note(eye.x + dir.x * t, eye.z + dir.z * t, player.pos.y)
			t += 0.6
		if wall.has("cell"):
			var c: int = wall["cell"]
			level.note(c % level.w + 0.5, level.row(c) + 0.5, player.pos.y)
	for z in [-1, 0, 1]:
		for x in [-1, 0, 1]:
			level.note(player.pos.x + x, player.pos.z + z, player.pos.y)


func _middle(m: Level.Mover) -> Vector3:
	var c := level.regions[m.region].cells[0]
	return Vector3(c % level.w + 0.5, player.pos.y, level.row(c) + 0.5)


# ---------- doors and things to take ----------

func use() -> void:
	if not player.alive:
		return
	var post := _station()
	if post and post.def.has("sells"):
		if waves and waves.rest > 0.0:
			sounds.play("switch")
			trading.emit()
		else:
			sounds.play("denied")
			said.emit("МАГАЗИН ОТКРОЕТСЯ ПОСЛЕ ВОЛНЫ", 1.8)
		return
	if post and post.def.has("mends"):
		sounds.play("switch")
		tinkering.emit()
		return
	if post and post.def.has("reads"):
		if not post.inside in pages:
			pages.append(post.inside)
		sounds.play("switch")
		opened.emit(post.inside)
		return
	if post and post.def.has("starts"):
		level.press(post.inside)
		view.rebuild()
		sounds.play("switch")
		_spring(post.inside)
		return
	if post and post.def.has("plays"):
		post.show_frame(1)  # it has been heard
		sounds.play("click")
		played.emit(post.inside)
		return
	if post and post.def.has("talks"):  # the last words
		post.searched = true
		post.show_frame(1)
		noise("gurgle", post.position, 0.35, 0.7)
		opened.emit(post.inside)
		return
	if post and post.def.has("vents"):  # it hisses, then it blows up
		post.hit(post.hp)
		post.searched = true
		noise("steam", post.position)
		said.emit("ГАЗ ПОШЁЛ: ОТОЙДИ!", 2.5)
		return
	if post and post.def.has("opens"):
		_open_up(post)
		return
	if post:
		_draw_from(post)
		return
	var m := level.facing(player.pos, player.angle)
	var lever := {} if m else level.switch_ahead(player.pos, player.angle)
	if not lever.is_empty() and lever.has("needs") and not lever["needs"] in arsenal.keys:
		sounds.play("locked")
		said.emit(KEY_NAMES[lever["needs"]], 2.0)
		return
	if not lever.is_empty() and not lever["id"] in level.pressed:
		level.press(lever["id"])
		view.rebuild()
		sounds.play("switch")
		said.emit(lever["say"], 2.5)
		_spring(lever["id"])
		return
	if m and Level.opens(m) and m.state != Level.Mover.REST and (m.key == "" or m.key in arsenal.keys):
		return  # it is open or on its way: it does so by itself
	if m and goals.shut(m.key):
		sounds.play("locked")
		said.emit("НЕТ ПИТАНИЯ: ЗАПУСТИ ГЕНЕРАТОР", 2.5)
	elif m and m.key != "" and not m.key in arsenal.keys:
		sounds.play("locked")
		said.emit(KEY_NAMES[m.key], 2.0)
	elif not m or m.trap != "" or not level.launch(m):
		sounds.play("denied")
	elif m.secret and not m.found:
		m.found = true
		secrets += 1
		if not waves:
			arsenal.scrap += int(Config.shop()["scrap"]["secret"])
			gained += int(Config.shop()["scrap"]["secret"])
		noted.emit("secrets", 1)
		sounds.play("secret")
		said.emit("СЕКРЕТ НАЙДЕН!", 2.5)


## The station in front of the player that still has something, or null.
func _station() -> Thing:
	_look_about()
	for c in _close:
		if absf(c.position.x - player.pos.x) < Thing.REACH and c is Thing and ((c as Thing).def.has("gives") or (c as Thing).def.has("sells") or (c as Thing).def.has("mends") or (c as Thing).def.has("reads") or ((c as Thing).def.has("starts") and goals.waits(c)) or (c as Thing).def.has("plays") or (c as Thing).def.has("opens") or (c as Thing).def.has("vents") or (c as Thing).def.has("talks")) and not (c as Thing).spent and not (c as Thing).searched and absf(c.position.y - player.pos.y) < 1.0:
			var d := Vector2(c.position.x - player.pos.x, c.position.z - player.pos.z)
			if d.length() < Thing.REACH and d.normalized().dot(player.forward()) > 0.5:
				return c
	return null


func _greet() -> void:
	var post := _station()
	if post and not post.greeted:
		post.greeted = true
		said.emit("%s  -  E" % post.def["name"], 2.5)


## What is in a locker falls out at the feet of who opens it.
func _open_up(post: Thing) -> void:
	if post.def.has("body"):
		_search(post)
		return
	post.put_down(view)
	noise("switch", post.position, 0.6, 0.7)
	if post.inside == "":
		said.emit("ПУСТО", 1.5)
		return
	var way := Vector3(player.pos.x - post.position.x, 0, player.pos.z - post.position.z).normalized()
	_put(post.inside, post.position + way * 0.6)


## Whoever lies there needs it no more: something to take, a few parts ("scrap"), a page to read ("note:ID"), one or more with "+" between them.
func _search(post: Thing) -> void:
	post.searched = true
	noise("search", post.position, 0.5)
	var found := post.inside.split("+", false)
	if found.is_empty():
		said.emit("ПУСТО", 1.5)
	var way := Vector3(player.pos.x - post.position.x, 0, player.pos.z - post.position.z).normalized()
	for what in found:
		if what.begins_with("note:"):
			opened.emit(what.trim_prefix("note:"))
		elif what == "scrap":
			arsenal.scrap += SCRAP_ON_BODY
			gained += SCRAP_ON_BODY
			said.emit("+%d ДЕТАЛЕЙ" % SCRAP_ON_BODY, 1.5)
		else:
			_put(what, post.position + way * 0.7)


## It tears by itself, and somebody is in it.
func hatch(post: Thing) -> void:
	_break(post)
	var e := add_enemy(post.def["hatches"], post.position, 0.0)
	e.wake()


func _draw_from(post: Thing) -> void:
	var some := false
	for what: String in post.def["gives"]:
		var n: float = post.def["gives"][what]
		if what == "hp":
			some = player.hp < 100.0
			player.hp = minf(100.0, player.hp + n)
		elif arsenal.take_ammo(what, int(n)):
			some = true
	if not some:
		sounds.play("denied")
		said.emit(post.def["full"], 2.0)
		return
	post.put_down(view)
	sounds.play("key")
	said.emit(post.def["name"] + ": ПУСТО", 2.0)


func _tick_cyrite(dt: float) -> void:
	var c := player.cyrite
	var was := c.echo
	c.tick(dt, in_danger())
	if was <= 0.0:
		return
	if c.echo > 0.0 and player.alive:
		echo.fade(c.echo)
	else:
		c.echo = 0.0
		echo.hide_all()


## The player listens: who is behind the walls?
func call_echo() -> void:
	var c := player.cyrite
	if not c.open or not player.alive:
		return
	if not c.can_call():
		sounds.play("denied")
		return
	var further := c.call_echo()
	if first_echo:  # there are more in the walls than he will ever meet
		first_echo = false
		echo.figures(Wound.FIGURES, player.pos)
		sounds.play("pulse", 0.0, 0.8)
	else:
		echo.show_all(enemies, player.pos, level, c.shows_caches())
	echo.fade(c.echo)
	sounds.play("heart", 2.0, 0.6)
	if further != "":
		said.emit(further, 3.0)


func _tick_pickups(dt: float) -> void:
	for p: Pickup in pickups.duplicate():
		var d := p.position - player.pos
		if p.placed and absf(d.x) + absf(d.z) > 34.0:
			continue  # too far to be seen or taken
		p.tick(dt, view)
		p.placed = true
		d = p.position - player.pos
		if player.alive and Vector2(d.x, d.z).length() < 0.85 and absf(d.y) < 1.2 and p.give(player, arsenal):
			sounds.play(p.sound())
			said.emit(p.data["say"], 1.8)
			if p.data.has("cyrite"):
				var further := player.cyrite.add(float(p.data["cyrite"]))
				if further != "":
					said.emit(further, 3.0)
			if p.data.has("weapon") or p.data.has("part"):
				geared.emit()
			if p.data.has("map"):  # the plan of the whole place
				for c in level.seen.size():
					if level.region[c] >= 0:
						level.seen[c] = 1
			if p.data.has("page"):
				opened.emit(p.data["page"])
			if p.data.has("tape"):
				played.emit(p.data["tape"])
			_spring(p.id)
			pickups.erase(p)
			p.queue_free()


## Taking a thing, pressing a switch or hurting the warden can move walls and bridges.
func _spring(id: String, alarm := true) -> void:
	for m in level.movers:
		if m.trap != id or m.state != Level.Mover.REST:
			continue
		level.launch(m)
		sounds.play("alarm" if alarm else "mover_start")
		shook.emit(0.35)
		var here := level.region_at(player.pos)
		if here and alarm:
			here.fx = "strobe"
		for e in enemies:
			if e.state == Enemy.SLEEP and e.position.distance_to(_middle(m)) < 7.0:
				e.wake()


## Somebody awake and after the player: the music follows this.
func in_danger() -> bool:
	return player.alive and ((boss and boss.awake()) or enemies.any(func(e: Enemy) -> bool: return e.awake() and far(e.position) < 26.0))


## How hard the fight is, 0 to 1: how many are after the player and how big they are, his streak, his wounds.
func heat() -> float:
	if not in_danger():
		return 0.0
	if boss and boss.awake():
		return 1.0
	var all := 0.0
	for e in enemies:
		if e.awake() and far(e.position) < 26.0:
			all += 0.5 + float(e.def["hp"]) / 150.0 + (0.5 if e.elite != "" else 0.0)
	return clampf(0.12 + all * 0.15 + 0.06 * streak + (0.2 if player.hp < 30.0 else 0.0), 0.0, 1.0)


# ---------- the player's shots ----------

## Screws a part that was found on the weapon in hand.
func improve() -> void:
	if not player.alive or sawing() or arsenal.lowered() > 0.0:
		return
	var what := arsenal.improve()
	if what != "":
		sounds.play("craft")
		said.emit(what, 2.5)
		improved.emit()
	else:
		sounds.play("denied")
		said.emit("НЕТ ДЕТАЛЕЙ, ИЩИ ТАЙНИКИ" if arsenal.parts <= 0 else "БОЛЬШЕ НЕ УЛУЧШИТЬ", 1.8)


## A blow with the gun, for whoever has come too close.
func bash() -> void:
	if not player.alive or sawing():
		return
	var e := _for_saw()
	if e:
		_rich = e.dazed > 0.0
		_sawn = e
		_saw_t = 0.0
		_spray = 0.0
		arsenal.away = true
		e.held = true
		sounds.play("saw")
	elif arsenal.swing():
		sounds.play("swing")


func sawing() -> bool:
	return _saw_t >= 0.0


func saw_time() -> float:
	return _saw_t


## Whom it cuts, null once the body has parted; and where.
func sawn() -> Enemy:
	return _sawn


func saw_at() -> Vector3:
	return _sawn.position + Vector3(0, minf(_sawn.beast.cut_at() if _sawn.beast else _sawn.height * 0.62, 1.35), 0)


## A wounded monster right before the player, one that has pictures of its halves.
func _for_saw() -> Enemy:
	var best: Enemy = null
	var least := INF
	var f := player.forward()
	for e in enemies:
		var d := Vector2(e.position.x - player.pos.x, e.position.z - player.pos.z)
		if e.alive() and (e.can_be_sawn() or (player.has_power("rage") and not e is Boss)) and d.length() < minf(least, float(_saw["far" if e.dazed > 0.0 else "reach"]) + _wide(e)) and d.normalized().dot(f) > 0.8 \
				and absf(e.position.y - player.pos.y) < (2.4 if e is Flyer else 0.8) \
				and level.sees(player.eye(), e.chest()):
			best = e
			least = d.length()
	return best


## How much farther away one so stout is held.
func _wide(e: Enemy) -> float:
	return maxf(0.0, e.radius - 0.4)


## The cutter goes in, through and out again; the view stays as the player holds it. In the middle the body parts.
func _cut_on(dt: float) -> void:
	if not sawing():
		return
	var before := _saw_t
	_saw_t += dt
	var e := _sawn
	if e and (not is_instance_valid(e) or not e.alive() or not player.alive or far(e.position) > float(_saw["far"]) + 0.3 + _wide(e) + (1.4 if e is Flyer else 0.0)):
		if is_instance_valid(e):
			e.held = false
		_sawn = null
		e = null
		_saw_t = maxf(_saw_t, float(_saw["parts"]))
	if e:
		var f := player.forward()
		var right := Vector3(-f.y, 0, f.x)
		var share := clampf((_saw_t - float(_saw["bites"])) / (float(_saw["parts"]) - float(_saw["bites"])), 0.0, 1.0)
		var to := Vector3(f.x, 0, f.y)
		var at := saw_at() - to * (0.3 + _wide(e)) + right * lerpf(0.3, -0.25, share)
		e.keep_at(Vector2(player.pos.x, player.pos.z) + f * (float(_saw["hold"]) + _wide(e)), dt)
		if share > 0.0:
			_spray -= dt
			e.shudder()
			if _spray <= 0.0:
				_spray = 0.05
				_splats += 1
				if _splats % 3 == 0:
					_effect("blood", at + right * randf_range(-0.1, 0.2), 0.42, 0.05, 0.0)
				_wet = minf(1.0, _wet + 0.05)
				for i in 4:  # the teeth throw it up in an arc, over the shoulder of who holds it
					litter.toss(Litter.DROP, at, right * randf_range(0.4, 1.6) + Vector3(0, randf_range(2.6, 4.6), 0) - to * randf_range(0.6, 2.2), 1.3, randf_range(0.8, 1.5))
				if randf() < 0.2:
					litter.toss(Litter.MEAT, at, right * randf_range(1.0, 2.5) + Vector3(0, randf_range(1.5, 3.0), 0), 1.0)
				if randf() < 0.45:
					litter.splash(at, right + Vector3(0, randf_range(-0.2, 0.5), 0), 4.5)
				if randf() < 0.3:
					litter.stain(Litter.SPLAT + randi() % 3, at + right * randf_range(-0.3, 0.9), randf_range(0.4, 0.9))
				for i in 6:
					litter.toss(Litter.DROP, at, right * randf_range(1.0, 3.5) + Vector3(0, randf_range(1.0, 3.5), 0) - to * randf_range(-0.5, 1.2), 1.5)
				litter.toss(Litter.EMBER, at, right * randf_range(1.5, 4.0) + Vector3(0, randf_range(0.5, 3.0), 0), 0.8, 1.0, 0.3)
				view.flash(at - to * 0.3, 2.4, Color(1.0, 0.45, 0.15) * 0.12, 0.16)
		if before < float(_saw["parts"]) and _saw_t >= float(_saw["parts"]):
			e.held = false
			e.blade = to * 0.7 - right
			e.sawn = true
			_wet = 1.0
			_bleed(at, to, 14)
			litter.above(at)
			e.hit(e.hp + 1.0)
			_feast(e)
			noted.emit("saws", 1)
			if _rich:
				noted.emit("finishers", 1)
				_pay(e)
			struck.emit("kill")
			_sawn = null
	if _saw_t >= float(_saw["seconds"]) - 0.1:
		arsenal.away = false
	if _saw_t >= float(_saw["seconds"]):
		_saw_t = -1.0


## Somebody reels within reach of the cutter.
func ripe() -> bool:
	if sawing() or not player.alive or not living.any(func(e: Enemy) -> bool: return e.dazed > 0.0):
		return false
	var e := _for_saw()
	return e != null and e.dazed > 0.0


## One that reeled drops ammunition for the two weapons that need it most.
func _pay(e: Enemy) -> void:
	var kinds: Array = []
	for w: Weapon in arsenal.weapons:
		var kind := w.ammo
		if kind != "" and not kind in kinds:
			kinds.append(kind)
	kinds.sort_custom(func(a: String, c: String) -> bool: return float(arsenal.ammo[a]) / arsenal.most(a) < float(arsenal.ammo[c]) / arsenal.most(c))
	for i in mini(2, kinds.size()):
		var at := e.position + Vector3(0.45 - 0.9 * i, 0, 0.3)
		_put(kinds[i], at if level.region_at(at) and absf(level.floor_h[level.cell_at(at)] - e.position.y) < 0.4 else e.position)


## Who cuts one in two gets some of his health back.
func _feast(e: Enemy) -> void:
	var some := minf(clampf(e.full * 0.25, 12.0, 40.0), 100.0 - player.hp)
	if some >= 1.0:
		player.hp += some
		said.emit("+%d ЗДОРОВЬЯ" % int(some), 1.2)
		sounds.play("heal")


func _bash() -> void:
	var f := player.forward()
	var best: Target = null
	var least := BUTT_REACH
	for t in targets():
		var d := Vector2(t.position.x - player.pos.x, t.position.z - player.pos.z)
		var gap := d.length() - t.radius
		if gap < least and (d.normalized().dot(f) > 0.75 or gap < 0.1) and t.position.y < player.pos.y + Player.TALL + 0.6 \
				and t.position.y + t.height > player.pos.y and level.sees(player.eye(), t.position + Vector3(0, t.height * 0.7, 0)):
			best = t
			least = gap
	if not best:
		return
	var at := player.eye().lerp(best.position + Vector3(0, best.height * 0.7, 0), 0.7)
	sounds.play("smack")
	shook.emit(0.22)
	best.hit(BUTT * (3.0 if player.has_power("rage") else 1.0) if best is Enemy else BUTT * 0.25)
	if best is Enemy:
		(best as Enemy).stagger(f * 10.0)
		_effect("blood", at, 0.95, 0.05, 0.0)
		_bleed(at, Vector3(f.x, 0, f.y), 3)
		struck.emit("hit" if (best as Enemy).alive() else "kill")


func _bleed(at: Vector3, dir: Vector3, drops: int) -> void:
	litter.splash(at, dir, 4.2)
	for i in drops * 2:
		litter.toss(Litter.DROP, at, dir * randf_range(0.5, 3.5) + Vector3(randf_range(-1.5, 1.5), randf_range(0.5, 3.0), randf_range(-1.5, 1.5)), 1.5)


## The case falls beside the player, sooner or later after the shot; the pump clacks.
func _after_shot(w: Weapon) -> void:
	if w.case != "" and w.passed(w.case_at):
		var out := player.view() * Vector3(w.case_from[0], w.case_from[1], w.case_from[2])
		var side := player.forward()
		litter.toss(Litter.SHELL if w.case == "shell" else Litter.CASE, player.eye() + out, Vector3(-side.y, 1.1, side.x) * randf_range(1.6, 2.4), 8.0, 0.35)
	if w.pump_at > 0.0 and w.passed(w.pump_at):
		sounds.play("pump")


## The left button fires, the right one in the second way of the weapon, if there is enough for it.
func _pull(firing: bool, dt: float) -> void:
	var w := arsenal.current
	var other := second and not firing
	if _volley > 0:
		_next_shot -= dt
		if _next_shot <= 0.0 and player.alive and not sawing() and not arsenal.away:
			_volley -= 1
			_next_shot = 0.075
			_shoot(w)
	elif (firing or other) and player.alive and not sawing():
		if w.ready_to_fire():
			w.mode(other)
		if arsenal.can_fire():
			_shoot(w)
			_volley = w.burst - 1
			_next_shot = 0.075
		elif arsenal.dry():
			if not other:
				sounds.play("denied")
				arsenal.select_best()
			elif not _was_second:
				sounds.play("denied")
	_was_second = other
	if not other and w.ready_to_fire() and _volley == 0:
		w.mode(false)


func _shoot(w: Weapon) -> void:
	arsenal.spend()
	if w.too_hot:
		said.emit("ПЕРЕГРЕВ", 1.2)
		sounds.play("steam")
	_thud = false
	_headed = false
	_hit_last = null
	if w.burns <= 0.0 or w.lobs or _roar <= 0.0:  # a stream roars on, it does not begin anew with every gout
		_roar = 0.24
		sounds.play(w.id, 0.0, 0.78 if w.second and w.burst == 1 else 1.0)
	view.muzzle_flash(w.light, w.glare)
	player.jolt(w.jolt)
	player.vel -= player.forward() * w.kick
	for e in enemies:
		if e.state == Enemy.SLEEP and not e.waits and e.paths().steps_from(e.position) < w.noise:
			e.wake()
	var from := player.eye() if free_aim else player.eye() - Vector3(0, 0.12, 0)
	var f := player.forward()
	if w.lobs:
		_lob(w, from, f)
		return
	if w.burns > 0.0:
		_spit(w, from, f)
		return
	if free_aim:  # exactly where the crosshair is
		var look := player.view()
		for i in w.pellets:
			var off := Vector3(randf_range(-1, 1) * w.spread, randf_range(-1, 1) * w.spread * 0.6, -1.0)
			_trace(w, from, (look * off).normalized())
		_leap_on(w)
		return
	var aim := Vector3(f.x, _find_height(from, f), f.y).normalized()
	for i in w.pellets:
		var dir := aim.rotated(Vector3.UP, randf_range(-1, 1) * w.spread)
		dir.y += randf_range(-1, 1) * w.spread * 0.6
		_trace(w, from, dir.normalized())
	_leap_on(w)


## A gout of burning oil along the crosshair.
func _spit(w: Weapon, from: Vector3, f: Vector2) -> void:
	var dir := player.view() * Vector3(randf_range(-1, 1) * w.spread, randf_range(-1, 1) * w.spread * 0.6, -1.0)
	if not free_aim:
		dir = Vector3(f.x, _find_height(from, f), f.y).normalized().rotated(Vector3.UP, randf_range(-1, 1) * w.spread)
	flames.spit(from + dir.normalized() * 0.35, dir.normalized(), w.reach, w.roll_damage() * _might(), _barrel(w, 1.0) - from - dir.normalized() * 0.35, w.blue > 0.0, maxf(w.ignites, 4.0), w.clings)


## Fire has met something; false: it went no farther.
func sear(t: Target, dir: Vector3, hurt: float, burning := 4.0) -> bool:
	if t is Enemy and (t as Enemy).shielded(dir):
		(t as Enemy).ward(hurt)
		return false
	t.hit(hurt)
	if t is Enemy:
		(t as Enemy).kindle(burning)
		struck.emit("hit" if (t as Enemy).alive() else "kill")
	return true


## Where fire licks a wall it leaves soot, and on the floor it burns on for a moment.
func scorch(wall: Dictionary, clings := 0.0) -> void:
	if randf() < 0.12:
		litter.mark(Litter.SOOT, wall["pos"], wall["normal"], randf_range(0.5, 0.9))
	if wall["what"] == "floor" and _fires.size() < 24 and randf() < (0.4 if clings > 0.0 else 0.18) and far(wall["pos"]) > 1.6:
		if clings > 0.0 and _fires.any(func(f: Array) -> bool: return f[0].distance_to(wall["pos"]) < 0.7):
			return  # it burns there already
		_flame(wall["pos"], clings * randf_range(0.8, 1.1) if clings > 0.0 else randf_range(1.2, 2.4), 1.0 if clings > 0.0 else 0.7)


## A pool of burning oil.
func _flood(at: Vector3, seconds: float, wide: float) -> void:
	for i in 9:
		var to := at + Vector3(0, 0.3, 0) + Vector3(wide * sqrt(i / 9.0) * 0.8, 0, 0).rotated(Vector3.UP, i * 2.4)
		var c := level.cell_at(to)
		if level.is_open(to) and level.sees(at + Vector3(0, 0.3, 0), to) and absf(level.floor_h[c] - at.y) < 1.2:
			_flame(Vector3(to.x, level.floor_h[c], to.z), seconds * randf_range(0.8, 1.0), randf_range(0.9, 1.3))
	for e in enemies:
		if e.alive() and e.position.distance_to(at) < wide and level.sees(at + Vector3(0, 0.3, 0), e.chest()):
			e.kindle(5.0)


## Lightning goes on from whom it met to those who stand near, weaker each time.
func _leap_on(w: Weapon) -> void:
	var from := _hit_last
	var met := [from]
	var power := w.damage * _might()
	for i in w.chain if from else 0:
		var best: Enemy = null
		var near := 6.5
		for e in enemies:
			var d := e.chest().distance_to(from.chest())
			if e.alive() and not e in met and d < near and level.sees(from.chest(), e.chest()):
				near = d
				best = e
		if not best:
			return
		power *= 0.75
		if smoke:
			smoke.lightning(from.chest(), best.chest())
		view.flash(best.chest(), 5.0, Color(0.3, 0.9, 1.0), 0.2)
		_effect("spark", best.chest(), 0.9, 0.045)
		best.hit(power)
		struck.emit("hit" if best.alive() else "kill")
		met.append(best)
		from = best


## Twice as strong while that lasts.
func _might() -> float:
	return (2.0 if player.has_power("double") else 1.0) * player.cyrite.times("damage")


func targets() -> Array[Target]:
	var all: Array[Target] = []
	all.assign(canisters)
	for e in enemies:
		if e.alive():
			all.append(e)
	return all


func _trace(w: Weapon, from: Vector3, dir: Vector3) -> void:
	var wall := level.ray(from, dir, w.reach)
	var end: float = wall.get("t", w.reach)
	if w.ignites > 0.0:  # burning grains: they glow on their way and lick what they meet
		if randf() < 0.7:
			litter.toss(Litter.EMBER, from + dir * minf(end * 0.5, randf_range(0.8, 2.5)), dir * randf_range(9.0, 16.0), 0.45, 1.0, 1.0)
		if wall.has("normal") and end < 14.0:
			scorch(wall)
	var met := []
	for t in targets():
		var at := t.ray_hit(from, dir)
		if at > 0.0 and at < end:
			met.append([at, t])
	met.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if not w.pierce and met.size() > 1:
		met.resize(1)
	for m: Array in met:
		var t: Target = m[1]
		var at := from + dir * (float(m[0]) - 0.05)
		if t is Enemy and not (t as Enemy).alive():
			continue
		var head := free_aim and t is Enemy and (t as Enemy).in_head(from, dir)
		var hurt := w.roll_damage() * (HEAD if head else 1.0) * _might()
		if t is Enemy and not _hit_last:
			_hit_last = t
		if t is Enemy and (t as Enemy).shielded(dir) and not w.pierce:
			(t as Enemy).ward(hurt)
			if not _thud:
				_thud = true
				noise("clang", at, 0.4, randf_range(1.1, 1.4))
			_effect("spark", at, 0.6, 0.04)
			litter.burst([Litter.EMBER], 3, at, 3.0, 0.5, 0.8, 1.0)
			struck.emit("hit")
			continue
		if t is Enemy and float(m[0]) < w.cuts:
			(t as Enemy).blade = dir
		t.hit(hurt)
		if t is Enemy:
			(t as Enemy).rock(dir, hurt)
			if w.ignites > 0.0 and (t as Enemy).alive():
				(t as Enemy).kindle(w.ignites)
			if not _thud:
				_thud = true
				noise((t as Enemy).def.get("skin", "thud"), at, 0.5, randf_range(0.88, 1.14))
			_effect("blood", at, 0.95, 0.05, 0.0)
			if w.pellets == 1 or randf() < 0.6:
				_bleed(at, dir, 2)
			if float(m[0]) < 2.2:
				_wet = minf(1.0, _wet + 0.35 / w.pellets)
			struck.emit("kill" if not (t as Enemy).alive() else ("head" if head else "hit"))
			if head and not _headed:
				_headed = true
				noted.emit("heads", 1)
			if head:
				noise("crack", at, 0.4)
		else:
			_effect("puff", at, 0.5, 0.04)
	if smoke and not w.pierce:
		var stop := from + dir * (float(met[0][0]) if not met.is_empty() else end)
		smoke.streak(_barrel(w, 1.2), stop, 3.5 if w.pellets == 1 else 2.0, Color(2.6, 1.5, 0.5) if w.pellets == 1 else Color(1.3, 0.8, 0.35))
	if w.pierce and smoke:
		smoke.lightning(_barrel(w, 0.9), from + dir * end)
		view.flash(from + dir * (end - 0.3), 6.0, Color(0.3, 0.9, 1.0), 0.2)
	elif w.pierce:
		for i in mini(16, int(end / 1.1)):
			_effect("spark", from + dir * (1.4 + i * 1.1), 0.35, 0.04 + i * 0.002)
	if not wall.is_empty() and (met.is_empty() or w.pierce):
		if level.is_sky(wall):
			return
		_hit_rats(wall["pos"], 0.4)
		_effect("spark" if w.pierce else "puff", wall["pos"] + wall["normal"] * 0.06, 0.8 if w.pierce else 0.5, 0.04)
		litter.mark(Litter.SOOT if w.pierce else Litter.HOLE + randi() % 2, wall["pos"], wall["normal"], 0.5 if w.pierce else 0.42)
		if randf() < 0.5:
			litter.toss(Litter.SCRAP if randf() < 0.6 else Litter.EMBER, wall["pos"] + wall["normal"] * 0.05,
					wall["normal"] * randf_range(1.0, 3.0) + Vector3(randf_range(-1.5, 1.5), randf_range(0, 2.5), randf_range(-1.5, 1.5)), 0.8, 1.0, 0.3)
		if randf() < 0.35 / w.pellets:
			noise("ricochet", wall["pos"])
		if litter.sparks:
			sparks.chip(wall["pos"] + wall["normal"] * 0.05, wall["normal"], 6 / w.pellets + 1)
		if smoke and randf() < 3.0 / w.pellets:
			smoke.puff(wall["pos"] + wall["normal"] * 0.12, wall["normal"] * 0.9 + Vector3(0, 0.2, 0), randf_range(0.5, 0.9), 0.15, 0.6, 0.5, Smoke.DUST)


## Without the mouse there is no looking up or down: a shot finds the height of what is ahead.
func _find_height(from: Vector3, f: Vector2) -> float:
	var best := INF
	var slope := 0.0
	_aimed = INF
	for t in targets():
		var d := Vector2(t.position.x - from.x, t.position.z - from.z)
		var ahead := d.dot(f)
		if ahead < 0.3 or ahead > best or absf(d.cross(f)) > t.radius + ahead * AIM:
			continue
		for part: float in [0.6, 0.9]:  # the middle, or the top above a ledge
			var mark := t.position + Vector3(0, t.height * part, 0)
			var up := (mark.y - from.y) / ahead
			if (absf(up) < 0.85 or ahead < 1.6) and level.sees(from, mark):
				best = ahead
				_aimed = ahead
				slope = up
				break
	return slope


## A charge flies in an arc to what is ahead, or lands some ten metres away.
## With the mouse it leaves along the crosshair, a little upwards.
func _lob(w: Weapon, from: Vector3, f: Vector2) -> void:
	var v := player.view() * Vector3(0, 0, -LOB) + Vector3(0, 3.0, 0)
	if not free_aim:
		var up := _find_height(from, f) * LOB
		up = up + 0.5 * FALL * minf(_aimed, 20.0) / LOB if _aimed < INF else 3.0
		v = Vector3(f.x * LOB, up, f.y * LOB)
	var ahead := Vector3(f.x, 0, f.y)
	var out := level.ray(from, ahead, 0.5)
	var b := Billboard.new().setup("res://assets/sprites/charge.png", 2, Pickup.FINE, true).glowing(0.8)
	b.embody("charge", randf() * TAU)
	b.position = from + ahead * maxf(0.0, float(out.get("t", 0.5)) - 0.08) - Vector3(0, 0.1, 0)
	_world.add_child(b)
	_charges.append([b, v, 0.0, {"damage": w.damage * _might(), "blast": w.blast, "splits": w.splits, "burns": w.burns, "sticks": w.sticks}, _barrel(w, 1.0) - b.position])


func _tick_charges(dt: float) -> void:
	for c: Array in _charges.duplicate():
		var s: Billboard = c[0]
		if c[3].has("left"):  # it sticks: to a wall, or to someone who carries it about
			_tick_stuck(c, dt)
			continue
		var v: Vector3 = c[1]
		c[2] += dt
		v.y -= FALL * dt
		var step := v.length() * dt
		var wall := level.ray(s.position, v.normalized(), step) if step > 0.0 else {}
		if not wall.is_empty() and level.is_sky(wall):
			_charges.erase(c)
			s.queue_free()
			continue
		if wall.is_empty():
			s.position += v * dt
		else:
			s.position = wall["pos"] + wall["normal"] * 0.04
			if c[3].get("sticks", false):
				_stick(c, null)
				continue
			if v.length() > 2.5:
				noise("bounce", s.position)
			v = v.bounce(wall["normal"]) * 0.5
			if wall["what"] == "floor" and v.y < 1.2:
				v.y = 0.0
		var here := level.cell_at(s.position)
		if here >= 0 and level.region[here] >= 0:
			s.position.y = maxf(s.position.y, level.floor_h[here] + 0.04)  # a lift comes up under it
		c[1] = v
		if s.solid and v.length() > 0.6:  # it tumbles
			s.solid.rotate(v.cross(Vector3.UP).normalized() if absf(v.normalized().y) < 0.98 else Vector3.RIGHT, -dt * minf(v.length(), 10.0) * 1.4)
		s.show_frame(0 if fmod(c[2], 0.2) < 0.12 else 1)
		s.moved(c[4] * maxf(0.0, 1.0 - float(c[2]) / 0.3))  # it is seen to come out of the barrel
		view.shine_on(s, s.position)
		var boom: bool = c[2] > FUSE
		for t in targets():
			var d := s.position - t.position
			if Vector2(d.x, d.z).length() < t.radius + 0.32 and d.y > -0.2 and d.y < t.height + 0.2:
				if c[3].get("sticks", false) and t is Enemy:
					_stick(c, t)
					break
				boom = true
		if boom and not c[3].has("left"):
			_go_bang(c)


const STUCK := 0.9  # seconds a sticky charge blinks


func _stick(c: Array, to: Enemy) -> void:
	c[3]["left"] = STUCK
	c[3]["on"] = to
	c[3]["off"] = (c[0] as Billboard).position - to.position if to else Vector3.ZERO
	(c[0] as Billboard).moved(Vector3.ZERO)
	noise("click", (c[0] as Billboard).position)


func _tick_stuck(c: Array, dt: float) -> void:
	var s: Billboard = c[0]
	var on: Enemy = c[3]["on"] if is_instance_valid(c[3]["on"]) else null
	var was: float = c[3]["left"]
	c[3]["left"] = was - dt
	if on:
		s.position = on.position + c[3]["off"]
	var each := 0.06 + 0.2 * was / STUCK  # it blinks faster and faster
	c[2] += dt / each
	s.show_frame(int(c[2]) & 1)
	view.shine_on(s, s.position)
	if was - dt <= 0.0:
		_go_bang(c)


func _go_bang(c: Array) -> void:
	var s: Billboard = c[0]
	_charges.erase(c)
	s.queue_free()
	_blast(s.position + Vector3(0, 0.15, 0), c[3]["damage"], c[3]["blast"])
	if float(c[3].get("burns", 0.0)) > 0.0:
		_flood(s.position, float(c[3]["burns"]), float(c[3]["blast"]))
	for i in int(c[3]["splits"]):
		var small := Billboard.new().setup("res://assets/sprites/charge.png", 2, Pickup.FINE * 0.7, true).glowing(1.0)
		small.embody("charge", randf() * TAU)
		if small.solid:
			small.solid.scale = Vector3.ONE * 0.7
		small.position = s.position + Vector3(0, 0.2, 0)
		_world.add_child(small)
		var way := Vector3.RIGHT.rotated(Vector3.UP, (i + randf() * 0.5) * TAU / float(c[3]["splits"]))
		_charges.append([small, way * randf_range(4.0, 6.5) + Vector3(0, randf_range(4.0, 6.5), 0), randf_range(0.5, 0.9), {"damage": 42.0, "blast": 2.7, "splits": 0}, Vector3.ZERO])


# ---------- monsters ----------

## Only a few press the player at a time; the others keep round them until it is their turn.
func _give_turns(dt: float) -> void:
	breath -= dt
	_turns_in -= dt
	if _turns_in > 0.0:
		return
	_turns_in = 0.12
	var most := int(_fight["attackers"][skill]) + (int(Config.of("plus")["attackers"]) if plus > 0 else 0) - (1 if boss and boss.awake() else 0)
	var all := []
	for e in enemies:
		if e.awake() and not e.foe and e != boss:
			all.append([e.longing(), e])
		else:
			e.presses = false
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in all.size():
		(all[i][1] as Enemy).presses = i < most



func voice(e: Enemy, what: String) -> void:
	noise("%s_%s" % [e.def["voice"], what], e.position, 0.7)


const STREAK := 3.5  # seconds one has for the next kill


## From the third on every kill of a streak gives a little health back.
func _count_streak() -> void:
	streak = streak + 1 if streak_for > 0.0 else 1
	streak_for = STREAK
	best_streak = maxi(best_streak, streak)
	if streak < 2:
		return
	sounds.play("streak", 0.0, minf(0.8 + streak * 0.1, 1.7))
	if streak > 2 and player.alive:
		player.hp = maxf(player.hp, minf(100.0, player.hp + minf(streak, 6.0)))


func enemy_died(e: Enemy) -> void:
	kills += 1
	_count_streak()
	noted.emit("kills", 1)
	noted.emit("kill_" + e.id, 1)
	if e.elite != "":
		noted.emit("elites", 1)
	if waves:
		money += waves.worth(e)
		points += waves.worth(e)
		noted.emit("credits", waves.worth(e))
	elif not e.risen:
		_scrap(e)
	if e is Caller:  # those it called fall with it
		for o in enemies:
			if o.master == e and o.alive():
				o.master = null
				o.hit(o.hp + 1.0)
	if e.elite != "":
		_elite_died(e)
	if e.burst:
		fell_down(e)
	if e.def["drop"] != "" and not e.risen and randf() < 0.6:
		_put(e.def["drop"], e.position)


## What is left of it that a workshop can use.
func _scrap(e: Enemy) -> void:
	var gives: Dictionary = Config.shop()["scrap"]
	var some := float(gives["boss"]) if e is Boss else float(Waves.PRICE.get(e.id, 1.0)) * float(gives["each"]) * (float(gives["elite"]) if e.elite != "" else 1.0)
	arsenal.scrap += ceili(some)
	gained += ceili(some)


## In a new game+ somebody else may stand where one was. The same in every try, like the elite ones: checkpoints count on it.
func _other(id: String, no: int) -> String:
	var own := Config.of("plus")
	if plus == 0 or not own["turns"].has(id):
		return id
	var dice := RandomNumberGenerator.new()
	dice.seed = hash("other %s %d %d %d" % [level.title, skill, plus, no])
	var some: Array = own["turns"][id]
	return some[dice.randi() % some.size()] if dice.randf() < float(own["other"]) else id


## And they stand elsewhere, though in the same room; who lies in wait or keeps a high place stays there.
func _scatter() -> void:
	var own := Config.of("plus")
	var dice := RandomNumberGenerator.new()
	dice.seed = hash("where %s %d %d" % [level.title, skill, plus])
	var taken: Array[Vector3] = []
	for e in enemies:
		if e is Boss or e is Sniper or e.waits or level.region_at(e.position) == null or level.region_at(e.position).mover:
			taken.append(e.position)
			continue
		for n in 60:
			var at := e.position + Vector3.RIGHT.rotated(Vector3.UP, dice.randf() * TAU) * dice.randf_range(own["moves"][0], own["moves"][1])
			if _roomy(at, e.position.y) and level.sees(e.position + Vector3.UP, at + Vector3.UP) \
					and at.distance_to(player.pos) > minf(float(own["keeps_off"]), e.position.distance_to(player.pos)) \
					and taken.all(func(o: Vector3) -> bool: return o.distance_to(at) > 1.4) \
					and canisters.all(func(c: Canister) -> bool: return c.position.distance_to(at) > c.radius + 0.9):
				e.position = at
				break
		taken.append(e.position)


## Is there a floor as high as this round here, that neither burns nor moves?
func _roomy(at: Vector3, high: float) -> bool:
	for by: Vector2 in [Vector2(0.9, 0), Vector2(-0.9, 0), Vector2(0, 0.9), Vector2(0, -0.9), Vector2.ZERO]:
		var c := level.cell(at.x + by.x, at.z + by.y)
		if c < 0 or level.region[c] < 0 or absf(level.floor_h[c] - high) > 0.05 or level.legend[level.kind[c]].has("hurt") or level.regions[level.region[c]].mover:
			return false
	return true


## Which are elite is the same in every try at a level: whoever learns it can use it.
func _elite(id: String, no: int) -> String:
	if not Enemy.can_be_elite(id):
		return ""
	var dice := RandomNumberGenerator.new()
	dice.seed = hash("%s %d %d" % [level.title, skill, no])
	return ["steel", "swift", "fiery"][dice.randi() % 3] if dice.randf() < float(Config.of("elite")["odds"][skill]) + float(Config.of("plus")["elite"]) * plus else ""


## An elite one is dead: it leaves more, the fiery one also its fire.
func _elite_died(e: Enemy) -> void:
	e.tell("aura", Vector3.ZERO)
	if e.risen:
		return
	_pay(e)
	_put("medkit_small", e.position)
	var burns := float(Config.of("elite")[e.elite].get("burns", 0.0))
	if burns > 0.0:
		_burn(e.position, burns)


## A burster dies: a moment later it takes along who stands near.
func go_off(e: Enemy) -> void:
	_pops.append([0.07, e.position + Vector3(0, e.height * 0.5, 0), float(e.def["power"]), float(e.def["blast_reach"])])


func add_enemy(id: String, at: Vector3, degrees: float, elite := "") -> Enemy:
	enemies.append(Enemy.make(id, at, degrees, self, elite).harden(plus))
	_world.add_child(enemies[-1])
	return enemies[-1]


## One is cut in two: blood where it was cut.
func cut_down(e: Enemy, at: Vector3, dir: Vector3) -> void:
	noise("gib", at, 0.6)
	_effect("blood", at, 1.9, 0.06, 0.0)
	litter.burst([Litter.MEAT, Litter.MEAT2, Litter.BONE], 9, at, 3.4, 30.0)
	litter.burst([Litter.DROP], 26, at, 4.2, 2.0)
	_bleed(at, dir, 9)
	litter.above(at)
	for i in 3:
		litter.splash(at, Vector3(randf_range(-1, 1), 0.1, randf_range(-1, 1)), 4.0)
	_bleed(at, dir.rotated(Vector3.UP, 0.5), 0)
	_spurts.append([e, at.y - e.position.y, 0.0, 0.0, Vector3(dir.x, 0, dir.z).normalized() * 0.8])
	_spurts.append([e.half, 0.1, 0.0, 0.0, Vector3.ZERO])


## Where one was cut the blood pumps on for a while, weaker with every beat.
func _spurt(dt: float) -> void:
	for s: Array in _spurts:
		s[2] += dt
		s[3] -= dt
		if s[3] > 0.0 or not is_instance_valid(s[0]):
			continue
		s[3] = 0.022
		var age: float = s[2]
		var body: Node3D = s[0]
		var force := maxf(0.0, sin(age * 13.0)) * (1.0 - age / 2.6)
		if force < 0.12:
			continue
		var at := body.position + Vector3(0, lerpf(float(s[1]), minf(float(s[1]), 0.25), clampf((age - 0.3) / 0.6, 0.0, 1.0)), 0)
		var way: Vector3 = (s[4] as Vector3).rotated(Vector3.UP, sin(age * 3.1) * 0.7)
		for i in 2:
			litter.toss(Litter.DROP, at, (way + Vector3(randf_range(-0.35, 0.35), randf_range(3.4, 5.0), randf_range(-0.35, 0.35))) * force, 1.6, randf_range(0.7, 1.2))
	_spurts = _spurts.filter(func(s: Array) -> bool: return s[2] < 2.6 and is_instance_valid(s[0]))


## A body comes to rest, or flies to pieces.
func fell_down(e: Enemy) -> void:
	if e is Boss:
		litter.stain(Litter.SOOT, e.position, 3.4)
		litter.pool(e.position, 4.2, 6.0)
		return
	litter.pool(e.position, clampf(e.radius * (6.0 if e.burst else 4.4), 1.4, 3.2), 0.6 if e.burst else 3.0)
	if not e.burst:
		return
	var mid := e.position + Vector3(0, e.height * 0.55, 0)
	noise("gib", mid, 0.6)
	_effect("blood", mid, 2.6, 0.07, 0.0)
	for i in 3:
		_effect("blood", mid + Vector3(randf_range(-0.6, 0.6), randf_range(-0.4, 0.5), randf_range(-0.6, 0.6)), randf_range(1.0, 1.6), 0.08 + 0.02 * i, 0.0)
	var push := e.thrown()
	var solid := chunks.fly(e, push)
	litter.burst([Litter.MEAT, Litter.MEAT2, Litter.BONE], 10 if solid else 14 + int(e.radius * 16), mid, 4.6, 30.0)
	litter.burst([Litter.DROP], 60, mid, 5.6, 2.0)
	litter.above(mid)
	for i in 13:
		litter.splash(mid, Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 13 + randf()) + push * 0.15, 5.0)
	if far(e.position) < 3.0:
		_wet = minf(1.0, _wet + 0.7)


## A body sinks: the pool it lies in spreads once more.
func drowns(e: Enemy) -> void:
	litter.pool(e.position, clampf(e.radius * 5.0, 1.4, 2.8), float(_fight["sinks"]))
	if e.half:
		litter.pool(e.half.position, 1.3, float(_fight["sinks"]))


func _in_blood(at: Vector3) -> bool:
	for e in enemies:
		if not e.alive() and e.visible and Vector2(e.position.x - at.x, e.position.z - at.z).length() < 0.9 and absf(e.position.y - at.y) < 0.5:
			return true
	return false


## A monster has made a step; near the player its bloody soles are seen too.
func trod(e: Enemy) -> void:
	if far(e.position) > 20.0:
		return
	if _in_blood(e.position):
		e.soles = 7
	if e.soles <= 0:
		return
	e.soles -= 1
	trod_at(e.position, e.angle, clampf(e.radius * 1.9, 0.6, 1.2), clampf(e.soles / 5.0, 0.25, 0.85))


func trod_at(at: Vector3, angle: float, size: float, strong: float) -> void:
	var c := level.cell_at(at)
	if c >= 0 and not level.legend[level.kind[c]].has("hurt"):
		litter.mark(Litter.STEPS, Vector3(at.x, level.floor_h[c], at.z), Vector3.UP, size, strong, -angle - PI / 2)


## Who walks through fresh blood leaves prints, right and left.
func stepped() -> void:
	if _in_blood(player.pos):
		_soles = 9.0
	if _soles <= 0.0:
		return
	_soles -= 1.0
	trod_at(player.pos, player.angle, 0.75, clampf(_soles / 6.0, 0.25, 0.9))


func wet() -> float:
	return _wet


func enemy_fires(e: Enemy) -> void:
	var to := e.foe.chest() if e.foe else player.pos + Vector3(0, 1.0, 0)
	var from := e.muzzle()
	var dir := (to - from).normalized()
	bolt(e, from, dir, float(e.def["bolt"]), float(e.def["damage"]), "bolt", 0.7)
	view.flash(from, 4.0, Color(0.3, 0.9, 1.0), 0.18)
	noise("bolt", from, 0.7)


## A sniper has fired: the way of its shot, and what it does to a wall.
func sniped(from: Vector3, to: Vector3, wall: Dictionary) -> void:
	if smoke:
		smoke.streak(from, to, 9.0, Color(3.0, 1.1, 0.7))
	view.flash(from, 5.0, Color(1.4, 0.5, 0.3), 0.12)
	noise("rifle", from, 1.0, 0.55)
	if not wall.is_empty():
		litter.mark(Litter.HOLE, wall["pos"], wall["normal"], 0.5)
		litter.burst([Litter.EMBER], 7, to, 3.0, 0.5, 1.0, 1.0)
		noise("ricochet", to, 0.5)


const BOLTS := {"bolt": 0.7, "fireball": 0.8}  # metres their models are wide


func bolt(e: Enemy, from: Vector3, dir: Vector3, speed: float, damage: float, picture: String, wide: float) -> void:
	var b := Billboard.new().setup("res://assets/sprites/%s.png" % picture, 2, 1.0, true).as_wide(wide).glowing(1.0)
	b.position = from
	b.embody(picture, atan2(dir.x, dir.z))
	if b.solid:
		b.solid.basis = Basis.looking_at(-dir, Vector3.UP if absf(dir.y) < 0.95 else Vector3.RIGHT)
		b.solid.scale = Vector3.ONE * wide / BOLTS[picture]
	_world.add_child(b)
	_bolts.append([b, dir, speed, damage, 0.0, e, picture])


func _tick_bolts(dt: float) -> void:
	for b: Array in _bolts.duplicate():
		var s: Billboard = b[0]
		var dir: Vector3 = b[1]
		var step: float = b[2] * dt
		b[4] += dt
		var wall := level.ray(s.position, dir, step)
		var gone: bool = not wall.is_empty() or b[4] > 6.0
		s.position += dir * float(wall.get("t", step))
		s.show_frame(int(float(b[4]) * 14.0) % 2)
		if s.solid:
			s.solid.rotate_object_local(Vector3.BACK, dt * 7.0)
		s.lit(Color.WHITE)
		var d := s.position - player.pos
		if not gone and player.alive and Vector2(d.x, d.z).length() < Player.RADIUS + 0.18 and d.y > -0.1 and d.y < Player.TALL + 0.1:
			player.damage(float(b[3]) * randf_range(0.8, 1.2), s.position - dir * 6.0)
			_bolts.erase(b)  # no sparks right before the eyes: the whole view tells of it
			s.queue_free()
			continue
		for t in targets():
			var e := s.position - t.position
			if gone or t == b[5] or Vector2(e.x, e.z).length() > t.radius + 0.12 or e.y < 0.0 or e.y > t.height:
				continue
			gone = true
			if t is Canister:
				t.hit(float(b[3]))
			elif (t as Enemy).id != (b[5] as Enemy).id:  # its own kind does not mind
				(t as Enemy).provoke(b[5])
				t.hit(float(b[3]) * 1.5)
				(t as Enemy).rock(dir, float(b[3]))
		if gone and not wall.is_empty() and level.is_sky(wall):
			_bolts.erase(b)
			s.queue_free()
		elif gone:
			if not wall.is_empty():
				litter.mark(Litter.SOOT, wall["pos"], wall["normal"], 0.7)
			_effect("spark", s.position - dir * 0.1, 0.8, 0.045)
			_bolts.erase(b)
			s.queue_free()


# ---------- the warden ----------

## A ring of fire that runs along the floor. Walls, pillars and anything half a
## metre higher keep it off.
func shockwave(at: Vector3, damage: float, speed: float) -> void:
	_waves.append([at, 1.0, speed, damage, 0.0])
	noise("slam", at, 0.3)
	shook.emit(1.0 - far(at) / 30.0)
	view.flash(at + Vector3.UP * 0.4, 7.0, Color(1.1, 0.55, 0.2), 0.35)


func _tick_waves(dt: float) -> void:
	for w: Array in _waves.duplicate():
		var mid: Vector3 = w[0]
		var was: float = w[1]
		w[1] = was + float(w[2]) * dt
		w[4] -= dt
		var low := mid + Vector3(0, 0.3, 0)
		if w[4] <= 0.0:
			w[4] = 0.085
			var n := 6 + int(was * 1.7)
			for i in n:
				var at := low + Vector3.RIGHT.rotated(Vector3.UP, (i + randf() * 0.6) * TAU / n) * float(w[1])
				if level.sees(low, at):
					_effect("explosion", at, 1.05, 0.026)
		var d := Vector2(player.pos.x - mid.x, player.pos.z - mid.z).length()
		if w[3] > 0.0 and player.alive and d > was - 0.35 and d < float(w[1]) + 0.35 and absf(player.pos.y - mid.y) < 0.5 \
				and level.sees(low, player.pos + Vector3(0, 0.3, 0)):
			player.damage(w[3], mid)
			player.vel += Vector2(player.pos.x - mid.x, player.pos.z - mid.z).normalized() * 9.0
			w[3] = 0.0
		if w[1] > 15.0:
			_waves.erase(w)


## Fire comes down where the player stands and round about; the floor glows there first.
func rain(count: int, damage: float) -> void:
	for i in count:
		var by := Vector3.ZERO if i == 0 else Vector3(randf_range(-5, 5), 0, randf_range(-5, 5))
		var at := player.pos + by + Vector3(player.vel.x, 0, player.vel.y) * 0.3 * float(i % 2)
		var c := level.cell_at(at)
		if c < 0 or level.region[c] < 0:
			continue
		at.y = level.floor_h[c]
		_rain.append([1.0 + i * 0.16, at, damage])
		litter.stain(Litter.SOOT, at, 1.6)


func _tick_rain(dt: float) -> void:
	for r: Array in _rain.duplicate():
		r[0] -= dt
		if randf() < dt * 22.0:
			litter.burst([Litter.EMBER], 2, r[1] + Vector3(randf_range(-0.8, 0.8), 0.05, randf_range(-0.8, 0.8)), 2.6, 0.5, 1.0, 1.0)
		if r[0] <= 0.0:
			_rain.erase(r)
			_blast(r[1] + Vector3(0, 0.4, 0), r[2], 2.5)


## Small ones creep out of the floor round their master, not without end.
func summon(who: Enemy, count: int) -> void:
	var most := 7 - enemies.filter(func(e: Enemy) -> bool: return e.awake() and e != who).size()
	for i in mini(count, most):
		var at := free_spot(who.position, 1.8, 5.0)
		if at.is_finite():
			var e := add_enemy(who.def.get("child", "crawler"), at, 0.0)
			e.master = who
			e.wake()
			risen_from(at)


## A body gets up again.
func raised(body: Enemy, by: Enemy) -> void:
	kills -= 1  # it will be counted once more
	body.master = by
	body.rise()
	risen_from(body.position)


func risen_from(at: Vector3) -> void:
	noise("bolt", at, 0.6, 0.6)
	view.flash(at + Vector3.UP * 0.6, 5.0, Color(0.7, 0.25, 1.1), 0.45)
	litter.burst([Litter.EMBER], 10, at + Vector3.UP * 0.3, 3.4, 0.9, 1.0, 1.0)


## Away in a flash, to a place a little farther from the player.
func blink(e: Enemy) -> void:
	var at := free_spot(player.pos, 8.0, 14.0)
	if not at.is_finite():
		return
	for p: Vector3 in [e.position, at]:
		view.flash(p + Vector3.UP, 7.0, Color(1.3, 0.6, 0.2), 0.4)
		litter.burst([Litter.EMBER], 16, p + Vector3.UP, 4.5, 0.9, 1.0, 1.0)
	noise("bolt", at, 0.3, 0.5)
	e.position = at


## A place on foot from here, as high as `mid`, between so many metres away; INF if there is none.
func free_spot(mid: Vector3, least: float, most: float) -> Vector3:
	for n in 90:
		var at := mid + Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU) * randf_range(least, most)
		var free := true
		for by: Vector2 in [Vector2(0.9, 0), Vector2(-0.9, 0), Vector2(0, 0.9), Vector2(0, -0.9), Vector2.ZERO]:
			var c := level.cell(at.x + by.x, at.z + by.y)
			free = free and c >= 0 and level.region[c] >= 0 and absf(level.floor_h[c] - mid.y) < 0.3 and not level.legend[level.kind[c]].has("hurt")
		if free and level.sees(mid + Vector3.UP, at + Vector3.UP):
			return Vector3(at.x, mid.y, at.z)
	return Vector3.INF


func boss_stage(n: int) -> void:
	_spring("boss_%d" % n)
	var says: Array = boss.def.get("stages", []) if boss else []
	if n <= says.size():
		said.emit(says[n - 1], 2.2)
	for m in level.movers:  # parts of the floor sink and burn for as long as the fight goes on
		if m.trap == "boss_%d" % n and not m.door:
			for c in level.region.size():
				if level.region[c] == m.region:
					_flame(Vector3(c % level.w + 0.5, m.far, level.row(c) + 0.5), 1e6, 1.25)


## Something heavy falls: a pillar the warden has run into.
func fell(t: Thing) -> void:
	noted.emit("broken", 1)
	_break(t)


## The plate of the floor (trap "floor") the player stands on, or null.
func loose_floor() -> Level.Mover:
	var here := level.region_at(player.pos)
	return here.mover if here and here.mover and here.mover.trap == "floor" and here.mover.state == Level.Mover.REST and player.pos.y < here.mover.pos + 0.6 else null


## It cracks and glows for so long, then it sinks into the fire; later it comes up again.
func crumble(warns: float) -> void:
	var m := loose_floor()
	if m and not _loose.any(func(l: Array) -> bool: return l[0] == m):
		_loose.append([m, warns, _cracked(m), warns])
		noise("crack", _middle(m), 0.2, 0.6)
		shook.emit(0.5)
		if _told_floor < 3:
			_told_floor += 1
			said.emit("ПОЛ РУШИТСЯ!", 1.6)


## Its cracks: they glow brighter until it goes.
func _cracked(m: Level.Mover) -> MeshInstance3D:
	var box := Rect2(_middle(m).x, _middle(m).z, 0, 0)
	for c in level.regions[m.region].cells:
		box = box.merge(Rect2(c % level.w, level.row(c), 1, 1))
	var plate := MeshInstance3D.new()
	var quad := PlaneMesh.new()
	quad.size = box.size
	plate.mesh = quad
	var look := ShaderMaterial.new()
	look.shader = preload("res://shaders/cracks.gdshader")
	look.set_shader_parameter("cells", box.size.x * 1.3)
	look.set_shader_parameter("pixels", box.size.x * 32.0)
	plate.material_override = look
	plate.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plate.position = Vector3(box.get_center().x, m.pos + 0.03, box.get_center().y)
	_world.add_child(plate)
	return plate


func _tick_floor(dt: float) -> void:
	for l: Array in _loose.duplicate():
		var m: Level.Mover = l[0]
		l[1] -= dt
		var cells: PackedInt32Array = level.regions[m.region].cells
		for i in 3:
			var c := cells[randi() % cells.size()]
			var at := Vector3(c % level.w + randf(), m.pos + 0.05, level.row(c) + randf())
			litter.burst([Litter.EMBER], 1, at, 3.2, 0.6, 1.0, 1.0)
		view.flash(_middle(m) + Vector3.UP * 0.5, 5.0, Color(1.4, 0.45, 0.1), 0.12)
		((l[2] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("power", clampf(1.0 - float(l[1]) / float(l[3]), 0.0, 1.0))
		if l[1] > 0.0:
			continue
		l[2].queue_free()
		_loose.erase(l)
		level.launch(m)
		noise("slam", _middle(m), 0.2, 0.7)
		shook.emit(0.6)
		for c in cells:
			if (c % level.w + level.row(c)) % 2 == 0:
				_flame(Vector3(c % level.w + 0.5, m.far, level.row(c) + 0.5), m.wait + 0.6, 1.15)


## It burns out, and everything it called falls with it.
func boss_died(b: Boss) -> void:
	for i in 9:
		_later.append([i * 0.22, b.position + Vector3(randf_range(-1.2, 1.2), randf_range(0.5, 3.0), randf_range(-1.2, 1.2))])
	_waves.clear()
	_rain.clear()
	for l in _loose:
		l[2].queue_free()
	_loose.clear()
	for f in _fires:
		f[1] = minf(f[1], 1.5)
	slow_for = 1.1
	said.emit(str(b.def.get("falls", "СТРАЖ ПОВЕРЖЕН")), 4.0)
	for e in enemies:
		if e != b and e.awake():
			e.hit(9999.0)
	_spring("boss_dead", false)


# ---------- blasts and other pictures ----------

func _blow_up(c: Canister) -> void:
	noted.emit("broken", 1)
	var t := c as Thing
	if t and t.def.has("dies"):
		_break(t)
		if t.def.has("spills") and t.inside != "":  # beside what is left of it, on the side of the player
			var way := (player.pos - t.position) * Vector3(1, 0, 1)
			_put(t.inside, t.position + way.normalized() * 0.6)
			t.inside = ""
		return
	if t and t.def.has("breaks"):
		around.erase(t)
		_close.erase(t)
		canisters.erase(t)
		_break(t)
		if t.inside != "":
			_put(t.inside, Vector3(t.position.x, t.position.y, t.position.z))
		t.queue_free()
		return
	around.erase(c)
	_close.erase(c)
	canisters.erase(c)
	c.put_out(view)
	c.queue_free()
	if t:
		_blast(c.position + Vector3(0, 0.6, 0), t.def["power"], t.def["blast"])
		_burn(c.position, t.def["burns"])
		return
	_blast(c.position + Vector3(0, 0.6, 0), Canister.POWER, Canister.BLAST)


## Glass, a lamp or a crate gives way.
func _break(t: Thing) -> void:
	var mid := t.position + Vector3(0, minf(t.height * 0.7, 1.7), 0)
	match t.def.get("dies", "wood"):
		"glass":
			noise("crack", mid, 0.7, 1.2)
			noise("splat", mid)
			for i in 26:
				litter.toss(Litter.BONE, t.position + Vector3(randf_range(-0.3, 0.3), randf_range(0.4, 1.8), randf_range(-0.3, 0.3)), Vector3(randf_range(-2.5, 2.5), randf_range(0.0, 2.5), randf_range(-2.5, 2.5)), 5.0, 0.7, 0.25)
			litter.pool(t.position, 1.9)
			view.flash(mid, 5.0, Color(0.3, 1.4, 0.5), 0.35)
		"flesh":
			noise("splat", mid, 0.6, 0.8)
			gore(mid, Vector3.UP, 12)
			litter.pool(t.position, 1.5)
		"steam":
			noise("crack", mid, 0.8, 1.1)
			noise("steam", mid)
			litter.burst([Litter.SCRAP], 8, mid, 3.4, 5.0, 1.1)
			_jets.append([t.position, float(t.def["steams"]), 0.0, 0.0])
		"stone":
			noise("crack", mid, 1.0, 0.5)
			litter.burst([Litter.SCRAP], 26, mid, 3.0, 9.0, 2.2)
			for i in 6 if smoke else 0:
				smoke.puff(t.position + Vector3(randf_range(-0.6, 0.6), randf_range(0.2, 1.6), randf_range(-0.6, 0.6)), Vector3(0, 0.3, 0), 1.4, 0.4, 1.3, 0.4)
			_shards(t, mid)
		"ice":
			noise("crack", mid, 0.9, 1.6)
			for i in 30:
				litter.toss(Litter.BONE, t.position + Vector3(randf_range(-0.3, 0.3), randf_range(0.2, 1.3), randf_range(-0.3, 0.3)), Vector3(randf_range(-5, 5), randf_range(0.5, 4.0), randf_range(-5, 5)), 4.0, 0.9, 0.5)
			view.flash(mid, 6.0, Color(0.4, 1.0, 1.5), 0.25)
			_shards(t, mid)
		"sparks":
			noise("crack", mid, 0.8, 1.4)
			litter.burst([Litter.EMBER], 14, mid, 3.0, 0.8, 0.5, 1.0)
			view.flash(mid, 6.0, Color(1.3, 0.9, 0.5), 0.15)
		_:
			noise("crack", mid, 0.7, 0.7)
			litter.burst([Litter.SCRAP], 16, mid, 3.4, 6.0, 1.4)
			if smoke:
				smoke.puff(mid, Vector3(0, 0.4, 0), 0.9, 0.3, 0.9, 0.35)
	if t.def.has("dies"):
		t.put_down(view)


## The pieces hit who stands close and in sight; the player less.
func _shards(t: Thing, from: Vector3) -> void:
	var reach := float(t.def["shards"][0])
	var hurt := float(t.def["shards"][1])
	for e in enemies:
		if e.alive() and e.position.distance_to(t.position) < reach + e.radius and level.sees(from, e.chest()):
			_bleed(e.chest(), (e.position - t.position).normalized(), 3)
			e.hit(hurt)
	if player.alive and player.pos.distance_to(t.position) < reach * 0.7 and level.sees(from, player.eye()):
		player.damage(hurt * 0.25, t.position)


## Hot gas out of a broken bottle: it scalds whoever stands in it.
func _tick_jets(dt: float) -> void:
	for j: Array in _jets.duplicate():
		j[1] -= dt
		j[2] -= dt
		j[3] -= dt
		var from: Vector3 = j[0] + Vector3(0.15, 0.75, 0)
		if j[1] <= 0.0:
			_jets.erase(j)
			continue
		if j[2] <= 0.0 and smoke:
			j[2] = 0.05
			smoke.puff(from, Vector3(randf_range(-0.9, 0.9), randf_range(1.6, 3.0), randf_range(-0.9, 0.9)), 0.9, 0.15, 1.1, 0.35, Color(0.9, 0.95, 1.0), Color(0.08, 0.09, 0.1))
		if j[3] <= 0.0:
			j[3] = 0.4
			for e in enemies:
				if e.alive() and not e is Boss and e.position.distance_to(j[0]) < 1.5 + e.radius:
					e.hit(9.0)
			if player.alive and player.pos.distance_to(j[0]) < 1.4:
				player.damage(4.0, j[0])


func _burn(at: Vector3, seconds: float) -> void:
	for i in 3:
		var flame := Billboard.new().setup("res://assets/sprites/flame.png", 8).as_wide(randf_range(0.8, 1.3)).glowing(1.0)
		flame.position = at + Vector3(randf_range(-0.7, 0.7), 0.0, randf_range(-0.7, 0.7)) * minf(i, 1)
		if not level.is_open(flame.position + Vector3(0, 0.1, 0)):
			flame.position = at
		flame.position.y = level.ground(flame.position, 0.05, 0.1, 0.3)  # who burned may have died in the air or at an edge
		_world.add_child(flame)
		_fires.append([flame.position, seconds * randf_range(0.7, 1.0), flame, 0.3])


func _flame(at: Vector3, seconds: float, wide: float) -> void:
	var flame := Billboard.new().setup("res://assets/sprites/flame.png", 8).as_wide(wide).glowing(1.0)
	flame.position = at
	_world.add_child(flame)
	_fires.append([at, seconds, flame, 0.2])


func _tick_fires(dt: float) -> void:
	for f: Array in _fires.duplicate():
		f[1] -= dt
		f[3] -= dt
		var flame: Billboard = f[2]
		if f[1] <= 0.0:
			_fires.erase(f)
			flame.queue_free()
			continue
		flame.show_frame(int(time * 11.0 + flame.position.x * 5.0) % 8)
		flame.scale = Vector3.ONE * minf(1.0, float(f[1]) * 0.7)
		view.shine_on(flame, flame.position)
		if f[3] <= 0.0:
			f[3] = 0.5
			if player.alive and far(f[0]) < 0.75:
				player.damage(5.0, f[0])
			for e in enemies:
				if e.alive() and not e is Boss and e.elite != "fiery" and e.position.distance_to(f[0]) < 0.8 + e.radius * 0.5:
					e.hit(5.0)
					e.kindle(2.0)


## Blood out of something that is not alive any more.
func gore(at: Vector3, dir: Vector3, drops: int) -> void:
	_effect("blood", at, 0.8, 0.05, 0.0)
	_bleed(at, dir, drops)




func _blast(mid: Vector3, power: float, reach: float) -> void:
	var near := mid.distance_to(player.pos + Vector3(0, 0.9, 0))
	noise("boom", mid, 0.6)
	_hit_rats(mid, reach * 0.8)
	litter.stain(Litter.SOOT, mid, minf(reach, 4.0) * 0.6)
	litter.burst([Litter.EMBER], 9, mid, 5.0, 0.8, 1.0, 1.0)
	litter.burst([Litter.SCRAP], 6, mid, 5.0, 5.0)
	if litter.sparks:
		sparks.burst(Sparks.SPARK, 60, mid, 7.5, 1.4, 1.2)
		sparks.grit(30, mid, 7.0)
	_effect("explosion", mid, 3.8, 0.05)
	if smoke:
		smoke.roll(mid, minf(reach, 4.0))
	view.flash(mid, 9.0, Color(1.9, 1.05, 0.45), 0.5)
	shook.emit(1.0 - near / 14.0)
	for t in targets():
		var at := t.position + Vector3(0, minf(0.9, t.height * 0.6), 0)
		var d := at.distance_to(mid)
		if d < reach and level.sees(mid, at):
			var k := 1.0 - d / reach
			if t is Enemy:
				(t as Enemy).throw(Vector2(at.x - mid.x, at.z - mid.z).normalized() * 14.0 * k)
				(t as Enemy).blade = (at - mid).normalized()
				k = minf(1.0, k * 1.5) * float((t as Enemy).def.get("blast", 1.0))
			var lived: bool = t is Enemy and (t as Enemy).alive()
			t.hit(power * k, 0.06 + d * 0.06)
			if lived:
				struck.emit("hit" if (t as Enemy).alive() else "kill")
	if near < reach and level.sees(mid, player.pos + Vector3(0, 0.9, 0)):
		var k := 1.0 - near / reach
		player.damage(minf(power, Canister.POWER) * 0.85 * k, mid)
		player.vel += Vector2(player.pos.x - mid.x, player.pos.z - mid.z).normalized() * 16.0 * k


## A short film at a place, `wide` metres large, `each` seconds for a picture.
func _effect(id: String, at: Vector3, wide: float, each: float, glow := 1.0) -> void:
	if id == "blood" and Litter.blood == 0:
		return
	var b := Billboard.new().setup("res://assets/sprites/%s.png" % id, FRAMES[id], 1.0, true).as_wide(wide).glowing(glow)
	b.position = at
	view.shine_on(b, at)
	_world.add_child(b)
	_effects.append([b, 0.0, each])


func _tick_effects(dt: float) -> void:
	for l: Array in _later.duplicate():
		l[0] -= dt
		if l[0] <= 0.0:
			_later.erase(l)
			_effect("explosion", l[1], 3.4, 0.05)
			view.flash(l[1], 9.0, Color(1.9, 1.05, 0.45), 0.4)
			noise("boom", l[1], 0.6)
			shook.emit(0.5)
	for e: Array in _effects:
		var b: Billboard = e[0]
		e[1] += dt
		var i := int(float(e[1]) / float(e[2]))
		if i >= b.frames:
			b.queue_free()
		else:
			b.show_frame(i)
			view.shine_on(b, b.position)
	_effects = _effects.filter(func(e: Array) -> bool: return not (e[0] as Node).is_queued_for_deletion())
