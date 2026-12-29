extends SceneTree
## Plays the real scene without a window: weapons, monsters, blasts, cards,
## secrets, death and the way out.
## godot --headless --path . -s res://tools/check/game_check.gd [-- --part=1..8]
## The parts do not depend on each other and can run side by side.

const DT := 1.0 / 60.0

var bad := 0
var g: Variant
var b: Battle
var p: Player


func check(ok: bool, what: String) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	if not ok:
		bad += 1


func _initialize() -> void:
	seed(int(OS.get_environment("SEED")) if OS.has_environment("SEED") else 3)
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame  # _ready has set the files by now
	var part := 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--part="):
			part = int(a.trim_prefix("--part="))
	g.files = "user://game_check%d_%s_" % [part, OS.get_environment("SEED")]  # never the player's own save
	g.playing = false  # only the steps below move the game
	Enemy.tears = 0.0  # no body flies apart by chance
	var parts := [
		[_sheets, _canisters, _weapons, _cards_and_secrets, _trap],
		[_blows, _end, _menu, _air, _touch, _switches, _campaign, _launcher, _fire, _aim, _map],
		[_monsters, _pool, _turns, _siege, _quarrels, _skills],
		[_things, _halves, _bodies, _edges, _ambush, _moths, _boss, _bursters],
		[_plateau, _arena, _records, _parts, _snipers, _stalkers, _streaks, _thin_ice, _dazes, _elites, _blood, _torn, _bench],
		[_second_ways, _dashes, _powers, _shields, _callers, _bishop, _handled, _voices, _goals, _entries],
		[_shotguns, _parted, _shores, _tales, _shop, _feats, _heat, _lord, _tricks, _ambushed, _lurkers, _climbers, _challenged, _lessons],
		[_cyrite, _dose, _tester],
	]
	for i in parts.size():
		if part == 0 or part == i + 1:
			for f: Callable in parts[i]:
				f.call()
	print("game_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	g.free()
	quit(1 if bad else 0)


## The key for marks: the thing under the crosshair is found, the note is written, a mistake leaves nothing.
func _marker() -> void:
	g._tested("level0")
	b = g.battle
	var m := Marker.new()
	m.folder = ProjectSettings.globalize_path("user://check_marks")
	g.add_child(m)
	var found := 0
	var tried := 0
	for one: Canister in b.canisters:
		if one.solid and one.height > 0.6 and tried < 12:
			tried += 1
			var mid: Vector3 = one.solid.global_transform * one.solid.mesh.get_aabb().get_center()
			for i in 8:  # from the first side that is free
				g.camera.global_position = mid + Vector3(cos(i * PI / 4), 0.25, sin(i * PI / 4)) * 1.3
				g.camera.look_at(mid)
				var seen: Dictionary = Marker.look(b, g.camera).get("thing", {})
				if not seen.is_empty() and Vector3(seen["at"][0], seen["at"][1], seen["at"][2]).distance_to(one.global_position) < 0.02:
					found += 1
					break
	check(tried > 5 and found >= tried - 1, "the mark knows %d of %d things looked at" % [found, tried])
	check(m.open(b, g.camera, "dock", null) and m.visible, "a mark is written")
	var way := m._path("json")
	m.finish(" бочка в стене ")
	var had: Variant = JSON.parse_string(FileAccess.get_file_as_string(way))
	check(had is Dictionary and had["note"] == "бочка в стене" and had["level"] == "dock" and not m.visible, "with its note")
	m.open(b, g.camera, "dock", null)
	var other := m._path("json")
	m.drop()
	check(other != way and not FileAccess.file_exists(other) and FileAccess.file_exists(way), "a mistake leaves nothing, the one before stays")
	DirAccess.remove_absolute(way)
	m.free()


## The editor: a thing is moved, turned, copied, removed and put back; the level read anew has all of it.
func _editor() -> void:
	var dir := ProjectSettings.globalize_path("user://check_edits")
	var ed := Editor.new()
	ed.folder = dir
	g.add_child(ed)
	Level.edits = ""  # as the file has it
	g._tested("level2")
	b = g.battle
	if FileAccess.file_exists(Editor._path(dir, "plateau")):
		DirAccess.remove_absolute(Editor._path(dir, "plateau"))
	var whole := b.level.things.size()
	ed.open(b, g.camera, g.torch)
	var one: Billboard = null
	for c: Canister in b.canisters:
		if c is Thing and (c as Thing).id == "boulder":
			one = c
			break
	var was: Array = ed._line(one)
	ed._aim = one
	ed._take()
	check(ed._held == one, "a boulder is in the hand")
	ed._turn += 90.0
	ed._spot = one.position + Vector3(0.5, 0, 0.5)
	ed._put()
	var now: Array = Editor.moved(was, was[1] + 0.5, was[2] + 0.5, false, Editor.turn_of(was) + 90.0)
	check(ed._marks.size() == 1 and str(ed._marks[0]) == str([was, now]), "moved and turned: %s" % [ed._marks])
	ed._aim = _stands(now)
	check(ed._aim != null and _stands(was) == null, "it stands there and no more where it was")
	ed._nudge(Vector2.RIGHT)
	check(ed._marks.size() == 1 and _stands(now) == null, "a nudge is part of the same change")
	ed.undo()
	ed.undo()
	check(ed._marks.is_empty() and _stands(was) != null, "all taken back: nothing is left in the list")
	ed._aim = _stands(was)
	ed._remove()
	check(str(ed._marks) == str([[was, null]]) and _stands(was) == null, "removed")
	g.camera.position = b.player.eye()
	ed._fresh(["barrel", 0.0, 0.0, 0.0])
	ed._spot = b.level.start + Vector3(1.0, 0, 0)
	ed._put()
	ed._fresh(["hunter", 0.0, 0.0, 0.0])
	ed._spot = b.level.start + Vector3(2.0, 0, 1.0)
	ed._turn = 90.0
	ed._put()
	ed._fresh(["medkit", 0.0, 0.0])
	ed._cancel()
	check(ed._marks.size() == 3, "a barrel and a monster are new, what was not put down leaves nothing")
	for c in b.canisters:
		if c is Thing and (c as Thing).def.has("starts"):
			check(ed._bound(c) != "", "what the way needs stays")
	for i in b.pickups:
		if i.data.has("key"):
			check(ed._bound(i) != "", "%s stays" % i.id)
	ed.close()
	run(0.5)
	check(p == b.player or g.battle.player.alive, "the game goes on")
	Level.edits = dir
	var again := Level.load_file("res://data/levels/plateau.json")
	check(again.things.size() == whole + 1 and str(Editor.changes(again)) == str(ed._marks) and not again.things.any(func(t: Array) -> bool: return Editor.same(t, was)), "the level read anew has all of it")
	g._tested("level2")
	b = g.battle
	check(_stands(ed._marks[1][1]) != null, "and it stands there")
	_swapped(ed)
	_after_death(ed)
	Level.edits = ""
	for f in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(f))
	ed.free()


## Two change places over a third; a damaged file is put aside; moved, removed and all undone is as if nothing had been.
func _swapped(ed: Editor) -> void:
	var way := Editor._path(ed.folder, "plateau")
	var f := FileAccess.open(way, FileAccess.WRITE)
	f.store_string('{"edits": [[["bo')
	f.close()
	g._tested("level2")
	b = g.battle
	ed.open(b, g.camera, g.torch)
	var two: Array = b.canisters.filter(func(c: Canister) -> bool: return c is Thing and (c as Thing).id == "boulder").slice(0, 2)
	var a: Array = ed._line(two[0])
	var z: Array = ed._line(two[1])
	var one := ed._change(two[0], Editor.moved(a, a[1] + 0.7, a[2], false, 10.0))
	check(Array(DirAccess.get_files_at(ed.folder)).any(func(n: String) -> bool: return ".damaged" in n), "a damaged file is put aside")
	ed._change(two[1], Editor.moved(z, a[1], a[2], false, 20.0))
	ed._change(one, Editor.moved(a, z[1], z[2], false, 30.0))
	var l := Level.load_file("res://data/levels/plateau.json")
	check(str(l.lines) == str(b.level.lines) and l.things.size() == l.origin.size(), "two that changed places are still two")
	var last := _stands(Editor.moved(a, z[1], z[2], false, 30.0))
	ed._change(last, null)
	for i in 4:
		ed.undo()
	check(ed._marks.is_empty() and str(b.level.lines) == str(b.level.origin), "all undone: as the file has it")
	ed.close()


## Edits of monsters and of what lies there hold after a death at a checkpoint, and nobody else becomes an elite one.
func _after_death(ed: Editor) -> void:
	g._tested("level2")
	b = g.battle
	var who := func() -> Dictionary:
		var out := {}
		for e in b.enemies:
			out[e.get_meta("seat")] = "%s %s %s" % [e.id, e.elite, e.alive()]
		return out
	ed.open(b, g.camera, g.torch)
	var free := b.enemies.filter(func(e: Enemy) -> bool: return ed._bound(e) == "")
	ed._change(free[0], Editor.moved(ed._line(free[0]), free[0].position.x, free[0].position.z, false, 77.0))
	ed._change(free[1], null)
	for e: Enemy in [free[3], free[4], free[5]]:
		e.lie_dead(e.position)
	b.pickups[0].queue_free()
	b.pickups.remove_at(0)
	var lay := b.pickups.size()
	var was: Dictionary = who.call()
	b._remember(b._marks[0])
	var med: Pickup = b.pickups.filter(func(i: Pickup) -> bool: return ed._bound(i) == "")[0]
	var there := Editor.moved(ed._line(med), med.position.x + 0.2, med.position.z, false, NAN)
	ed._change(med, there)
	ed.close()
	g.begin()
	b = g.battle
	check(who.call() == was, "after a death the same are dead, and the same are elite ones")
	check(b.pickups.size() == lay and b.pickups.any(func(i: Pickup) -> bool: return i.has_meta("no") and Editor.same(b.level.lines[i.get_meta("no")], there)), "what lies there is where it was put, what was taken is gone")
	g.carry = {}


func _stands(line: Array) -> Billboard:
	for c: Billboard in b.canisters:
		if c is Thing and (c as Thing).id == line[0] and absf(c.position.x - line[1]) < 0.02 and absf(c.position.z - line[2]) < 0.02:
			return c
	return null


## The test panel: every level begins with something in the hands, and its help does what it says.
func _tester() -> void:
	var t := Tester.new()
	g.add_child(t)
	g.tester = t
	check(Tester.NAMES.size() == g.LEVELS.size() and Tester.ARENAS.size() == g.ARENAS.size(), "the panel knows all levels")
	for i in g.LEVELS.size():
		g._tested("level%d" % i)
		b = g.battle
		p = b.player
		check(g.level_no == i and g.playing and not g.arena and b.arsenal.has("shotgun") == (i > 0), "level %d begins from the panel" % (i + 1))
		var marks := b.marks_ahead().size()
		if marks > 0:
			Tester.help(b, "mark")
			run(0.2)
			check(p.alive and b.marks_ahead().size() == marks - 1, "%s: at the first of %d checkpoints" % [g.LEVELS[i], marks])
		if b.boss:
			Tester.help(b, "boss")
			check(p.pos.distance_to(b.boss.position) < 12.0 and b.level.is_open(p.pos + Vector3(0, 0.5, 0)), "%s: before the boss" % g.LEVELS[i])
		Tester.help(b, "keys")
		check(b.level.movers.all(func(m: Level.Mover) -> bool: return m.key == "" or m.key in b.arsenal.keys), "and all cards")
		Tester.help(b, "clear")
		run(0.2)
		check(b.enemies.all(func(e: Enemy) -> bool: return e == b.boss or not e.alive()), "and nobody is left but the boss")
	t.on["god"] = true
	t.on["ammo"] = true
	t.tick(b)
	p.hp = 50.0
	p.damage(500.0)
	check(p.hp == 50.0 and b.arsenal.ammo["shells"] == b.arsenal.most("shells"), "nothing hurts, no shell is missing")
	Tester.help(b, "guns")
	check(b.arsenal.weapons.size() == 6, "all six weapons")
	g._tested("arena1")
	check(g.arena and g.arena_no == 1 and g.battle.waves != null, "and the arenas")
	_marker()
	_editor()
	g.tester = null
	t.free()
	g.arena = false
	g.arena_no = 0
	g.level_no = 0
	g.carry = {}
	g.begin()


## The blue gas: what a flask does, what the echo costs, what comes of too much.
func _cyrite() -> void:
	fresh(20.5, 27.0, 0)
	var c := p.cyrite
	g.battle.call_echo()
	check(c.echo == 0.0 and c.amount == 0.0, "before the syringe there is no echo")
	c.open = true
	var e := Enemy.make("crawler", p.pos + Vector3(6, 0, 0), 0.0, b)
	b.enemies.append(e)
	g._world.add_child(e)
	b.call_echo()
	check(c.echo > 3.9 and is_equal_approx(c.amount, 10.0), "the echo lasts 4 seconds and costs 10")
	check(e.beast._skins[0].material_overlay != null, "it shows who is there")
	b.call_echo()
	check(is_equal_approx(c.amount, 10.0), "not twice at once")
	run(4.2)
	check(c.echo == 0.0 and e.beast._skins[0].material_overlay == null, "then he is hidden again")
	e.queue_free()
	b.enemies.clear()
	c.amount = 10.0
	run(10.0)
	check(absf(c.amount - 5.0) < 0.2, "out of a fight it fades: %.1f" % c.amount)
	check(c.add(75.0) != "" and c.stage() == 3 and is_equal_approx(b._might(), 1.3), "too much: stronger")
	var kit := Pickup.new()
	kit.data = {"hp": 40}
	p.hp = 20.0
	kit.give(p, b.arsenal)
	check(is_equal_approx(p.hp, 40.0), "and medkits heal half")
	kit.data = {"hp": 30, "cyrite": 25}
	kit.give(p, b.arsenal)
	check(is_equal_approx(p.hp, 70.0), "a flask heals as always")
	kit.free()
	var kept := b.pack()
	c.amount = 0.0
	c.open = false
	b.unpack(kept)
	check(c.open and c.amount > 79.0, "it comes along into the next level")


## The syringe: the level ends only after it, also when it is skipped.
func _dose() -> void:
	for skip: bool in [false, true]:
		fresh(20.5, 27.0, 0)
		var called := [0]
		b.leaving.connect(func() -> void: called[0] += 1)
		b.dose_due = true
		for r in b.level.regions:
			if b.level.legend[r.kind].has("exit"):
				var m := b.level.mid(r.cells[0])
				p.pos = Vector3(m.x, b.level.floor_h[r.cells[0]], m.y)
		run(0.5)
		check(called[0] == 1 and not b.finished, "the syringe comes before the end of the level")
		var d := Dose.begin(b)
		g.entry = null
		var seen := 0
		var steps := 0
		while not d.over and steps < 2000:
			steps += 1
			d.tick(DT)
			seen = maxi(seen, b.echo.get_child_count())
			if skip and steps == 60:
				d.stop()
		check(skip or (absf(steps * DT - Dose.LONG) < 0.1 and seen == Dose.FIGURES.size()), "it lasts %.0f seconds, %d stand behind the walls" % [steps * DT, seen])
		run(0.1)
		check(b.finished and p.cyrite.open and p.cyrite.amount > 14.0, "then he has the echo and the level is done" + (", skipped too" if skip else ""))
	_wound()


## The end of the great laboratories: the barrels, the table, the injector; also when it is skipped at once or later.
func _wound() -> void:
	for skip: int in [0, 1, 60, 700, 2200]:
		g.ground = "res://data/levels/lab.json"
		g.begin()
		g.ground = ""
		b = g.battle
		p = b.player
		for e in b.enemies:
			e.queue_free()
		b.enemies.clear()
		b.dose_due = true
		p.pos = Vector3(100.5, 0.0, 79.0)
		p.hp = 40.0
		run(0.2)
		check(g.entry == null and not b.finished, "the table alone starts nothing")
		check(b.canisters.filter(func(c: Canister) -> bool: return c is Thing and (c as Thing).id == "tank_empty").size() == 1, "the capsule of number 9 stands empty")
		p.pos = Vector3(90.5, 0.0, 74.6)
		run(0.1)
		var w := g.entry as Wound
		check(w != null, "behind the door the scene begins")
		if w == null:
			return
		g.entry = null
		var steps := 0
		var least := 100.0
		var inside := true
		while not w.over and steps < 5000:
			steps += 1
			w.tick(DT)
			least = minf(least, p.hp)
			inside = inside and b.level.is_open(p.pos + Vector3(0, 0.5, 0))
			if steps == skip:
				w.stop()
		check(p.alive and inside and (skip > 0 or is_equal_approx(least, Wound.HP)), "he is badly hurt, lives and goes through no wall: %.0f seconds" % (steps * DT))
		check(is_equal_approx(p.hp, 100.0) and p.cyrite.open and p.cyrite.amount > 14.0 and not b.dose_due and p.lean == 0.0, "then he is whole and the cyrite is in him")
		check(not b.canisters.any(func(c: Canister) -> bool: return c is Thing and (c as Thing).id == "barrel" and Vector2(c.position.x - 86.9, c.position.z - 78.0).length() < 2.5), "the barrels are gone")
		run(0.5)
		check(p.alive and not b.finished and g.entry == null, "it comes once, and he can go on")
		check(b.first_echo and not p.cyrite.echo > 0.0, "the echo waits for him")
		b.call_echo()
		check(not b.first_echo and p.cyrite.echo > 0.0 and b.echo.get_child_count() >= Wound.FIGURES.size(), "he calls it, and they stand in the walls")
		p.pos = Vector3(90.5, 0.0, 80.0)
		run(0.2)
		check(b.finished, "to the cage")


## A new game; without monsters unless asked.
func fresh(x: float, z: float, degrees: float, monsters := false) -> void:
	g.ground = ["res://tools/check/ground.json", "res://data/levels/lab_old.json"][g.level_no] if g.level_no < 2 and not g.arena else ""  # the old, small dock, the old laboratories
	g.begin()
	g.ground = ""
	b = g.battle
	p = b.player
	if not monsters:
		for e in b.enemies:
			e.queue_free()
		b.enemies.clear()
	p.pos = Vector3(x, b.level.floor_h[b.level.cell(x, z)], z)
	p.angle = deg_to_rad(degrees)


func run(seconds: float, fire := false, go := Vector2.ZERO) -> void:
	for i in int(seconds / DT):
		g.tick(DT, go, 0.0, fire)


func add(id: String, x: float, z: float, degrees: float) -> Enemy:
	var e := Enemy.make(id, Vector3(x, b.level.floor_h[b.level.cell(x, z)], z), degrees, b)
	b.enemies.append(e)
	b.view.get_parent().add_child(e)
	return e


func _canisters() -> void:
	fresh(34.3, 27.0, -90)
	var n := b.canisters.size()
	check(b._find_height(p.eye(), p.forward()) > 0.1, "a shot aims up at the gallery by itself")
	run(5.0, true)
	check(b.canisters.size() == n - 2 and p.hp == 100.0, "the pair there blows up, far from the player")
	fresh(26.6, 29.6, 0)
	for i in 240:
		g.tick(DT, Vector2.ZERO, 0.0, b.canisters.size() == n)
	check(b.canisters.size() == n - 3 and p.hp < 75.0, "three go off in a chain and hurt: hp %.0f" % p.hp)
	fresh(25.8, 30.6, 0)
	var e := add("hunter", 29.2, 30.6, 180)
	for i in 240:
		g.tick(DT, Vector2.ZERO, 0.0, b.canisters.size() == n)
		if b.canisters.size() < n:
			break
	run(0.6)
	check(not e.alive() or e.hp < 40.0, "a blast hits monsters too: hp %.0f" % e.hp)
	fresh(7.0, 23.0, 0)
	run(0.7, false, Vector2(0, 1))
	check(p.pos.x < 8.0 or absf(p.pos.z - 23.0) > 0.5, "a canister can't be walked through")


func _weapons() -> void:
	for id: String in ["pistol", "shotgun", "rifle", "lance", "launcher", "burner"]:
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon(id)
		for a: String in b.arsenal.ammo:
			b.arsenal.ammo[a] = 12 if a == "grenades" else 50
		run(0.5)
		check(b.arsenal.current.id == id, "%s is in hand" % id)
		var e := add("brute", 26.0, 28.0, 180)
		e.def = e.def.duplicate()
		e.def["speed"] = 0.0
		e.speed = 0.0
		e.hp = 10000.0
		run(3.0, true)
		var rate := (10000.0 - e.hp) / 3.0
		check(rate > 35.0 and rate < 130.0, "%s: %.0f damage a second at 6 m" % [id, rate])
		check(id == "pistol" or b.arsenal.left(b.arsenal.current) < (12 if id == "launcher" else 50), "%s uses up its ammunition" % id)
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("lance")
	b.arsenal.ammo["cells"] = 2
	run(0.5)
	var near := add("shooter", 24.0, 28.0, 180)
	var back := add("shooter", 27.0, 28.0, 180)
	run(0.05, true)
	check(near.hp < 55.0 and back.hp < 55.0, "the lance goes through two")
	run(1.5, true)
	check(b.arsenal.current.id == "pistol", "out of ammunition: the next weapon comes up")


## The right button: every weapon has another way to fire, and goes back to the first.
## Parts from the secrets go on the weapon in hand, change what it does and stay on it in the next level.
func _parts() -> void:
	for id: String in ["pistol", "shotgun", "rifle", "lance", "launcher", "burner"]:
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon(id)
		b.arsenal.hold(id)
		for k: String in b.arsenal.ammo:
			b.arsenal.ammo[k] = Arsenal.MOST[k]
		b.improve()
		check(b.arsenal.current.parts == 0, "%s: without a part nothing changes" % id)
		b.arsenal.parts = 3
		var said := []
		var most := b.arsenal.current.up.size()
		for n in most:
			var was := Weapon.numbers(id, n)
			b.improve()
			said.append(b.arsenal.current.up[n]["name"])
			check(b.arsenal.current.parts == n + 1 and was != Weapon.numbers(id, n + 1), "%s: part %d changes it" % [id, n + 1])
			check(ResourceLoader.exists("res://assets/arms/%s%d.png" % [id, n + 1]), "%s: part %d can be seen" % [id, n + 1])
		b.improve()
		check(b.arsenal.parts == 3 - most and b.arsenal.current.parts == most, "%s: these parts are all it takes" % id)
		var w := b.arsenal.current
		var plain := [w.damage, w.pellets, w.cost, w.pause, w.spread, w.chain, w.splits, w.pierce, w.burst]
		b.second = true
		run(0.4)
		b.second = false
		run(2.0)
		check(plain == [w.damage, w.pellets, w.cost, w.pause, w.spread, w.chain, w.splits, w.pierce, w.burst], "%s with parts is as before after the second way" % id)
		var kept := b.pack()
		b.arsenal = Arsenal.new()
		b.unpack(kept)
		check(b.arsenal.current.id == id and b.arsenal.current.parts == most and b.arsenal.current.damage == w.damage and b.arsenal.parts == 3 - most, "%s keeps its parts in the next level" % id)
		b.unpack({"weapons": ["pistol", "shotgun"], "current": "pistol"})  # a run saved by an older version
	var held := {}
	for more in 2:  # how long the automatic fires until it is too hot
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon("rifle", more)
		b.arsenal.hold("rifle")
		held[more] = 0.0
		while not b.arsenal.current.too_hot and held[more] < 20.0:
			b.arsenal.ammo["bullets"] = 200
			run(0.1, true)
			held[more] += 0.1
		run(3.0)
		check(b.arsenal.current.ready_to_fire(), "the automatic cools down again")
	check(held[0] > 3.5 and held[0] < 7.0 and held[1] > held[0] * 1.6, "it fires for %.1f s, with the jacket for %.1f s" % [held[0], held[1]])
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("launcher", 1)
	b.arsenal.hold("launcher")
	b.arsenal.ammo["grenades"] = 5
	var fat := add("brute", 26.0, 28.0, 180)
	fat.speed = 0.0
	b._shoot(b.arsenal.current)
	var stuck := false
	for i in 40:
		run(0.02)
		stuck = stuck or b._charges.any(func(c: Array) -> bool: return c[3].has("left") and c[3]["on"] == fat)
	check(stuck and fat.hp == fat.full, "a sticky charge stays on whom it met")
	run(1.2)
	check(b._charges.is_empty() and fat.hp < fat.full - 60.0, "blinks and goes off: %.0f left" % fat.hp)
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("lance", 1)
	b.arsenal.hold("lance")
	b.arsenal.ammo["cells"] = 5
	var row := [add("brute", 25.0, 28.0, 180), add("brute", 26.5, 30.4, 180), add("brute", 27.0, 26.0, 180)]
	b._shoot(b.arsenal.current)
	check(row.all(func(e: Enemy) -> bool: return e.hp < e.full), "with the second coil its lightning goes on to two more")
	fresh(20.0, 28.0, 0)
	for no: int in g.LEVELS.size():
		visit(no, 0.0, 0.0, 0)
		var lie := b.pickups.filter(func(i: Pickup) -> bool: return i.id == "part").size()
		check(lie == 2, "two parts lie in level %d: %d" % [no + 1, lie])


func _second_ways() -> void:
	for id: String in ["pistol", "shotgun", "rifle", "lance", "launcher", "burner"]:
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon(id)
		b.arsenal.hold(id)
		var w := b.arsenal.current
		for k: String in b.arsenal.ammo:
			b.arsenal.ammo[k] = Arsenal.MOST[k]
		var plain := [w.damage, w.pellets, w.cost, w.pause, w.spread, w.kick, w.jolt, w.light, w.cuts, w.burst, w.chain, w.splits]
		var had := b.arsenal.left(w)
		b.second = true
		run(0.4)
		b.second = false
		var spent := had - b.arsenal.left(w)
		run(2.0)
		check(w.ammo == "" or spent == int(w.alt["cost"]), "%s, the second way: costs %d" % [id, spent])
		check(plain == [w.damage, w.pellets, w.cost, w.pause, w.spread, w.kick, w.jolt, w.light, w.cuts, w.burst, w.chain, w.splits], "%s is as before after it" % id)
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("lance")
	b.arsenal.hold("lance")
	b.arsenal.ammo["cells"] = 40
	var near := add("brute", 25.0, 28.0, 180)
	var beside := add("brute", 26.5, 30.4, 180)
	for e: Enemy in [near, beside]:
		e.speed = 0.0
	b.second = true
	run(0.1)
	b.second = false
	check(near.hp < near.full and beside.hp < beside.full, "the lightning goes on to the next: %.0f, %.0f" % [near.hp, beside.hp])


func _dashes() -> void:
	fresh(20.0, 28.0, 0)
	p.dash(Vector2(0, 1))
	p.damage(50.0)
	check(p.hp == 100.0, "nothing hurts in the middle of a dash")
	run(0.3)
	var far := p.pos.x - 20.0
	check(far > 2.5 and far < 6.0, "a dash goes %.1f m" % far)
	p.dash(Vector2(0, 1))
	check(not p.dashing(), "the next one takes a moment")


func _powers() -> void:
	fresh(20.0, 28.0, 0)
	p.powers["shield"] = 1.0
	p.damage(50.0)
	check(p.hp == 100.0, "behind the shield nothing hurts")
	run(1.2)
	p.damage(10.0)
	check(p.hp < 100.0, "it does not last")
	p.powers["double"] = 5.0
	check(b._might() == 2.0, "twice the damage")
	fresh(20.0, 28.0, 0)
	p.hp = 40.0
	p.powers["rage"] = 9.0
	var e := add("hunter", 21.4, 28.0, 180)
	b.bash()
	check(b.sawing(), "in a rage the cutter takes one that is not wounded")
	run(2.5)
	check(not e.alive() and p.hp > 50.0, "and gives health back: %.0f" % p.hp)


func _shields() -> void:
	fresh(20.0, 28.0, 0)
	b.free_aim = true
	var e := add("warder", 26.0, 28.0, 180)
	e.wake()
	e.speed = 0.0
	e._rest = 99.0
	run(0.6)
	check(e.shielded(Vector3(1, 0, 0)) and not e.shielded(Vector3(-1, 0, 0)) and not e.shielded(Vector3(0, 0, 1)), "the shield covers the front, not the side and the back")
	b.arsenal.take_weapon("shotgun")
	b.arsenal.hold("shotgun")
	var hp := e.hp
	b._shoot(b.arsenal.current)
	check(e.hp == hp, "a shot from the front does nothing")
	e.ward(200.0)
	check(not e.shielded(Vector3(1, 0, 0)), "too much at once throws it aside")
	b.free_aim = false


func _callers() -> void:
	fresh(20.0, 28.0, 0)
	p.powers["shield"] = 99.0
	var c := add("caller", 30.0, 28.0, 180)
	var dead := add("crawler", 28.0, 28.0, 180)
	dead.hit(dead.hp + 1.0)
	var kills := b.kills
	c.wake()
	var up := false
	for i in 12:
		run(0.5)
		up = up or dead.alive()
	check(up and dead.risen, "it calls the dead back")
	c.hit(c.hp + 1.0)
	run(0.2)
	check(not dead.alive() and b.kills == kills + 1, "they fall with it, and count once: %d" % b.kills)


func _bishop() -> void:
	g.level_no = 4
	fresh(83.0, 36.0, 0)
	var e := b.add_enemy("bishop", Vector3(101.0, 0.0, 33.4), 180)
	b.boss = e
	e.wake()
	p.powers["shield"] = 999.0
	var used := {}
	for i in 80:
		run(0.5)
		if (e.def["attacks"] as Dictionary).has((e as Boss)._attack):
			used[(e as Boss)._attack] = true
	check(used.size() == 3, "the bishop uses all of its attacks: %s" % [used.keys()])
	var at := e.position
	e.hit(e.hp - e.full * 0.5)
	check((e as Boss).stage == 1 and e.position.distance_to(at) > 1.0, "hurt enough it is somewhere else at once")
	check(b.level.region_at(e.position) != null, "and still in its hall")
	var rung := false
	for i in 60:
		run(0.5)
		rung = rung or (e as Boss)._attack == "halo"
	check(rung, "now fire flies from its halo")
	var burnt := b._fires.size()
	e.hit(e.hp - e.full * 0.2)
	run(2.0)
	check((e as Boss).stage == 2 and b._fires.size() >= burnt + 20, "at the end the floor burns: %d fires" % b._fires.size())
	check(b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "boss_2" and not m.door).all(func(m: Level.Mover) -> bool: return is_equal_approx(m.pos, m.far)), "and has sunk there")
	for c in b.level.region.size():
		if b.level.region[c] >= 0 and b.level.legend[b.level.kind[c]].has("exit"):
			p.pos = Vector3(c % b.level.w + 0.5, b.level.floor_h[c], c / b.level.w + 0.5)
			break
	run(0.5)
	check(not b.finished, "the level is not won while its boss lives")
	e.hit(99999.0)
	run(3.0)
	check(b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "boss_dead").all(func(m: Level.Mover) -> bool: return m.state != Level.Mover.REST), "it falls, the way out opens")
	check(b.finished, "and only then the level is won")
	var ring: Node = (e as Boss)._halo
	b.enemies.erase(e)
	e.free()
	check(not is_instance_valid(ring) or ring.is_queued_for_deletion(), "its ring goes with its body")
	g.level_no = 0


## What each boss does that can be turned against it.
func _tricks() -> void:
	g.level_no = g.LEVELS.find("forge")
	fresh(62.5, 86.0, 0)
	p.powers["shield"] = 999.0
	var floor_h := p.pos.y
	var e := b.add_enemy("warden", Vector3(50.0, floor_h, 92.0), 0) as Boss
	b.boss = e
	e.wake()
	var pillar := _thing("pillar", 58.0, 92.0)
	run(0.1)
	for into: bool in [true, false]:  # into the pillar, then into the wall behind it
		e.position = Vector3(50.0 if into else 76.0, floor_h, 92.0)
		p.pos = Vector3(64.0 if into else 81.0, floor_h, 92.0)
		p.vel = Vector2.ZERO
		e.stunned = 0.0
		e._attack = "charge"
		e._set_state(Enemy.WIND)
		for i in 60:
			if e.stunned > 0.0:
				break
			p.pos = Vector3(p.pos.x, floor_h, 92.0 if e.state == Enemy.WIND else 96.0)  # aside at the last moment
			run(0.05)
		check(e.stunned > (2.5 if into else 0.5), "the warden runs into %s and reels for %.1f s" % ["a pillar" if into else "the wall", e.stunned])
		if into:
			check(pillar.spent, "which falls")
			var had := e.hp
			e.hit(10.0)
			check(is_equal_approx(had - e.hp, 10.0 * Boss.SOFT), "now it is soft")
	g.level_no = g.LEVELS.find("cathedral")
	fresh(90.6, 34.0, 0)
	p.powers["shield"] = 999.0
	e = b.add_enemy("bishop", Vector3(96.6, 0.0, 34.0), 180) as Boss
	b.boss = e
	e.wake()
	for won: bool in [true, false]:
		e.stunned = 0.0
		e._attack = "night"
		e._strike(Vector2.RIGHT, 6.0)
		run(1.5)
		check(e.night > 0.0 and b.view.lamps.dark < 0.2, "the bishop puts the light out")
		if won:
			e.hit(140.0)
			check(e.stunned > 1.0, "hits bring it back and it reels")
			run(0.1)
		else:
			run(9.0)
		check(e.night <= 0.0 and b.view.lamps.dark == 1.0, "and there is light")
	g.level_no = g.LEVELS.find("hell")
	fresh(90.0, 38.0, 0)
	var plates := b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "floor")
	check(plates.size() >= 6 and b.loose_floor() == null, "%d plates of the last hall can sink" % plates.size())
	var m: Level.Mover = plates[0]
	p.pos = b._middle(m) + Vector3(0, 0.05, 0)
	p.vel = Vector2.ZERO
	run(0.3)
	check(b.loose_floor() == m, "the player stands on one")
	b.crumble(0.9)
	run(0.5)
	check(m.state == Level.Mover.REST, "it warns first")
	run(2.0)
	check(m.pos < m.home - 0.4 and p.hp < 100.0, "then it sinks and burns, health %.0f" % p.hp)
	p.powers["shield"] = 999.0
	run(12.0)
	check(m.state == Level.Mover.REST, "and comes up again")
	g.level_no = 0


## Who lurks in the laboratories: not to be seen or hit before, one after the other, never while the dispatcher speaks.
func _lurkers() -> void:
	for how: String in ["v", "r", "d"]:
		g.level_no = 1
		g.begin()
		b = g.battle
		p = b.player
		var all := b.enemies.filter(func(e: Enemy) -> bool: return e.lurks == how)
		check(all.size() >= 5, "%d lurk so: %s" % [all.size(), how])
		var e: Enemy = all[0]
		for other in b.enemies:
			if other != e:
				other.lurks = ""
				other.position.y = -90.0
		p.powers["shield"] = 99.0
		p.pos = b.free_spot(e.position, 3.0, 5.0)
		e.wake()
		if how != "d":
			check(e.lurks == how and not e.awake(), "noise does not call it")
			b.talking = true
			for i in 60:
				b.ambushes.tick(DT)
			check(e.lurks == how, "not while the dispatcher speaks")
			b.talking = false
			for i in 60:
				b.ambushes.tick(DT)
		check(e.lurks == "" and e.visible and e.alive() and is_equal_approx(e.hp, e.full), "then it is there, unhurt")
		if how == "v":
			check(e.position.y > p.pos.y + 1.0, "it comes from above")
			for i in 150:
				e.tick(DT)
			check(absf(e.position.y - p.pos.y) < 0.3, "and lands on the floor")
	g.begin()
	b = g.battle
	p = b.player
	b._remember([p.pos, 0.0])
	check(b.reached["dead"].is_empty(), "who lies as if dead is not remembered as dead")
	var v: Voices = g.voices
	v.take(b, "lab", {}, false)
	b.enemies.clear()
	var card: Pickup = b.pickups.filter(func(i: Pickup) -> bool: return i.id == "key_red")[0]
	p.pos = Vector3(28.5, 0, 28.0)
	p.angle = PI
	for i in 60:
		v.tick(0.1, false)
	check(v.line != "di_lab_island", "of the card he does not speak where it is not seen")
	for r in range(6, 20):
		for i in 24:
			var at := card.position + Vector3(cos(i * PI / 12), 0, sin(i * PI / 12)) * r
			var c := b.level.cell(at.x, at.z)
			if c >= 0 and b.level.region[c] >= 0 and absf(b.level.floor_h[c]) < 0.1:
				p.pos = Vector3(at.x, 0, at.z)
				p.angle = Vector2(card.position.x - at.x, card.position.z - at.z).angle()
				if v._in_sight("key_red"):
					break
		if v._in_sight("key_red"):
			break
	v.hush()
	for i in 30:
		v.tick(0.1, false)
	check(v.line == "di_lab_island" and b.talking, "but where it is before his eyes: %s" % v.line)
	v.tick(0.1, true)
	check(v.line == "", "a fight breaks him off")
	for i in 60:
		v.tick(0.1, false)
	check(v.line == "di_lab_island", "afterwards he says it once more")
	g.level_no = 0


## The spider runs up the wall, goes on under the ceiling and drops on the player.
func _climbers() -> void:
	g.level_no = 1
	g.begin()
	b = g.battle
	p = b.player
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	p.powers["shield"] = 999.0
	p.pos = Vector3(59.5, 0.0, 97.5)
	var e := add("crawler", 64.0, 103.5, 180) as Climber
	check(e != null, "the spider climbs")
	e.wake()
	var been := {}
	var highest := 0.0
	var fair := true
	for i in 60 * 40:
		e._rest = 9.0  # it does not bite here
		g.tick(DT, Vector2.ZERO, 0.0, false)
		been[e._on] = true
		highest = maxf(highest, e.position.y)
		fair = fair and b.level.region[b.level.cell(e.position.x, e.position.z)] >= 0
		if been.size() == 4 and e._on == Climber.FLOOR:
			break
		if e._on == Climber.FLOOR and e.position.distance_to(p.pos) < 4.0:
			e.position = Vector3(64.0, p.pos.y, 103.5)
	check(been.size() == 4, "up the wall, along the ceiling, down again: %s, %.1f m high" % [been.keys(), highest])
	check(fair and absf(e.position.y - p.pos.y) < Enemy.STEP, "never in a wall, and on the floor at the end: %s %s" % [fair, e.position])
	e.position = Vector3(64.0, p.pos.y, 101.0)
	e._on = Climber.FLOOR
	check(e._fits(64.0, 101.0, true), "a ceiling to hang from")
	e._on = Climber.ROOF
	e.position.y = e._roof - e.height
	run(0.1)
	check(e.climbing(), "it hangs")
	e.hit(1.0)
	run(1.2)
	check(not e.climbing() and e.dazed > 0.0 and e.position.y < p.pos.y + 0.3, "who hits it brings it down on its back: %.1f" % e.dazed)
	g.level_no = 0


func _ambushed() -> void:
	for no in g.LEVELS.size():
		g.level_no = no
		g.begin()
		b = g.battle
		p = b.player
		check(b.ambushes.list.size() in [2, 3], "%s: %d ambushes" % [g.LEVELS[no], b.ambushes.list.size()])
		for i in b.ambushes.list.size():
			var a: Dictionary = b.ambushes.list[i]
			var l := b.level
			var near := l.cell(a["near"][0], a["near"][1])
			check(near >= 0 and l.region[near] >= 0 and not l.def_at(Vector3(a["near"][0], 0, a["near"][1])).has("hurt"), "%s %d: they come in where there is a floor" % [g.LEVELS[no], i])
			var open := 0
			for z in range(a["box"][1], a["box"][3]):
				for x in range(a["box"][0], a["box"][2]):
					open += 1 if l.region[l.cell(x + 0.5, z + 0.5)] >= 0 else 0
			check(open > 30, "%s %d: one can walk into it: %d" % [g.LEVELS[no], i, open])
			for foe: String in a["foes"]:
				check(Enemy.knows(foe), "%s: there is a %s" % [g.LEVELS[no], foe])
				check(b.free_spot(Vector3(a["near"][0], l.floor_h[near], a["near"][1]), 0.2, 4.0).is_finite(), "%s %d: room for it" % [g.LEVELS[no], i])
			var way := Flow.new(l)
			way.update(Vector3(a["near"][0], l.floor_h[near], a["near"][1]), 9.0)
			check(way.steps_from(Vector3((a["box"][0] + a["box"][2]) / 2.0, 0, (a["box"][1] + a["box"][3]) / 2.0)) < 90, "%s %d: it is not far to the player: %d" % [g.LEVELS[no], i, way.steps_from(Vector3((a["box"][0] + a["box"][2]) / 2.0, 0, (a["box"][1] + a["box"][3]) / 2.0))])
	g.level_no = 1
	fresh(16.0, 10.0, 0)
	b.ambushes.done.clear()
	p.powers["shield"] = 99.0
	run(0.3)
	var before := b.enemies.size()
	check(b.ambushes.done == [0], "whoever comes in springs it")
	run(3.5)
	check(b.enemies.size() >= before + 2 and b.enemies.all(func(e: Enemy) -> bool: return not e.alive() or e.awake()), "they come in, awake: %d" % b.enemies.size())
	check(b.view.lamps.dark < 0.7, "in the dark")
	run(8.0)
	check(b.view.lamps.dark == 1.0, "the light comes back")
	var had := b.enemies.size()
	run(1.0)
	check(b.enemies.size() == had, "only once")
	b._remember([p.pos, 0.0])
	g.carry = b.reached
	g.ground = "res://data/levels/lab_old.json"
	g.begin()
	g.ground = ""
	check(g.battle.ambushes.done == [0], "also after the checkpoint")
	g.carry = {}
	g.level_no = 0


func _challenged() -> void:
	g.deeds = {}
	g._falls = 0
	fresh(20.0, 28.0, 0)
	check(Challenges.of("dock").size() == 3 and g.LEVELS.all(func(id: String) -> bool: return Challenges.of(id).size() == 3), "three for each level")
	b.tally["heads"] = 12
	b.secrets = 0
	var scrap := b.arsenal.scrap
	b.finished = true
	run(0.05)
	check(g.deeds["dock"] == ["heads", "falls"] and b.arsenal.scrap == scrap + 2 * Challenges.reward, "two of them are done and paid: %s" % [g.deeds])
	fresh(20.0, 28.0, 0)
	b.tally["heads"] = 12
	scrap = b.arsenal.scrap
	b.finished = true
	run(0.05)
	check(b.arsenal.scrap == scrap, "they pay only once")
	g.deeds = {}
	g._load()
	check(g.deeds.get("dock", []).size() == 2, "it is written down")
	g.deeds = {}
	g._save()
	fresh(20.0, 28.0, 0)
	p.damage(5000.0)
	run(0.1)
	g.begin()
	check(g.battle.falls == 1, "a death is counted: %d" % g.battle.falls)
	g._falls = 0
	g.carry = {}


func _lessons() -> void:
	fresh(20.0, 28.0, 0)
	var t := Lessons.new()
	t.start(b)
	for i in 100:
		t.tick(0.05)
	check(not t.now.is_empty() and t.now[0] == "move", "first how to walk")
	p.pos.x += 6.0
	t.tick(0.05)
	check(t.now.is_empty() and "move" in t.known, "who walks knows it")
	for i in 100:
		t.tick(0.05)
	check(t.now.is_empty(), "nothing to shoot at: nothing is said")
	add("hunter", p.pos.x + 7.0, 28.0, 180)
	run(0.05)
	for i in 100:
		t.tick(0.05)
	check(not t.now.is_empty() and t.now[0] == "fire", "then how to shoot")
	for i in 400:
		t.tick(0.05)
	check("fire" in t.known, "after a while it is not said any more")


func _streaks() -> void:
	fresh(20.0, 28.0, 0)
	p.hp = 50.0
	for i in 3:
		add("crawler", 26.0 + i, 28.0, 180).hit(999.0)
		run(0.5)
	check(b.streak == 3 and p.hp > 50.0, "three in a row count, the third gives health: %.0f" % p.hp)
	run(Battle.STREAK + 0.2)
	check(b.streak == 0 and b.best_streak == 3, "after a while the streak is over")


func _blood() -> void:
	fresh(20.0, 28.0, 0)
	var wall := b.level.ray(p.eye(), Vector3(0, 0, -1), 30.0)
	b.litter.mark(Litter.SPLAT, wall["pos"], wall["normal"], 0.9)
	check(b.litter.runs() > 0, "blood runs down the wall: %d threads" % b.litter.runs())
	run(12.0)
	check(b.litter.runs() == 0, "and stops")
	var dead := add("hunter", 25.0, 28.0, 180)
	dead.hit(80.0)
	var e := add("hunter", dead.position.x + 0.3, 28.0, 180)
	e.wake()
	for i in 30:
		run(0.1)
		p.hp = 100.0
		if e.soles > 0:
			break
	check(e.soles > 0, "who walks over a body has bloody soles")


func _torn() -> void:
	for id: String in ["crawler", "shooter", "hunter", "brute", "moth", "burster", "sniper", "stalker", "warder", "caller", "lurker", "warden", "bishop", "lord"]:
		var what := Beast.remains(id)
		check(what != null and what.pieces.size() >= 5 and what.upper.get_surface_count() == 1 and what.lower.get_surface_count() == 1, "%s has insides and pieces" % id)
	fresh(20.0, 28.0, 0)
	Enemy.tears = 100.0
	var e := add("hunter", 25.0, 28.0, 180)
	e.hit(e.hp + 1.0)
	Enemy.tears = 0.0
	check(e.burst and not e.visible and b.chunks.count() == Beast.remains("hunter").pieces.size(), "it flies into %d pieces" % b.chunks.count())
	run(5.0)
	var fine := true
	for c: Array in b.chunks._all:
		var at: Vector3 = c[0].position
		fine = fine and c[5] and b.level.region_at(at) != null and (b.level.def_at(at).has("hurt") or absf(at.y - b.level.floor_h[b.level.cell(at.x, at.z)]) < 0.8)
	check(fine, "all of them lie on the floor: %s" % [b.chunks._all.map(func(c: Array) -> Array: return [c[0].position.snapped(Vector3.ONE * 0.1), c[5], c[4]])])
	for i in 14:
		b.chunks.fly(e, Vector3.ZERO)
	check(b.chunks.count() <= Chunks.MOST, "never more than %d" % Chunks.MOST)
	var cut := add("shooter", 25.0, 28.0, 180)
	cut.blade = Vector3.RIGHT
	cut.hit(cut.hp + 1.0)
	check(cut.cut and cut.beast._flesh != null and cut.half.beast._flesh != null and not b._spurts.is_empty(), "both sides of the cut show flesh and bleed")
	run(3.0)
	check(b._spurts.is_empty(), "and stop")


## The workshop between the levels.
func _bench() -> void:
	fresh(20.0, 28.0, 0)
	var e := add("brute", 26.0, 28.0, 180)
	e.hit(9999.0)
	check(b.arsenal.scrap == int(g.carry.get("scrap", 0)) + 15 and b.gained == 15, "a brute leaves %d scrap" % b.arsenal.scrap)
	for id: String in ["shotgun", "rifle", "lance", "launcher", "burner"]:
		b.arsenal.take_weapon(id)
	run(1.0)
	var w: Workshop = g.bench
	b.arsenal.scrap = 0
	b.arsenal.parts = 0
	check(not Workshop.worth_a_look(b), "with nothing to spend it does not open")
	w.open(b)
	for i in b.arsenal.weapons.size():
		w._gun = i
		var id: String = w.gun().id
		for kind: String in w.rows():
			b.arsenal.scrap = 0
			b.arsenal.parts = 0
			check(not w.build(kind), "%s, %s: nothing for nothing" % [id, kind])
			b.arsenal.scrap = 470
			b.arsenal.parts = 1
			if kind.begins_with("part"):
				var no := Workshop.part_of(kind)
				check(w.build(kind) and w.gun().parts == no and b.arsenal.parts == 0 and b.arsenal.scrap == 470, "%s: the part goes on" % id)
				check(w.build(kind) and w.gun().parts == 0 and w.build(kind) and w.gun().parts == no and b.arsenal.scrap == 470, "%s: it comes off and goes on again for nothing" % id)
				b.arsenal.mods.erase(id)
				b.arsenal.rebuild(id, 0)
				check(w.price(kind) == 320 and w.build(kind) and w.gun().parts == no and b.arsenal.scrap == 150, "%s: or it is paid with scrap" % id)
				b.arsenal.mods.erase(id)
				b.arsenal.rebuild(id, 0)
				check(not w.build(kind) and b.arsenal.scrap == 150, "%s: not for less" % id)
				b.arsenal.own(id, no)
				b.arsenal.rebuild(id, 1)
				continue
			var was := [w.gun()._own.duplicate(true), b.arsenal.most(w.gun().ammo) if w.gun().ammo != "" else 0]
			check(w.build(kind) and w.build(kind) and w.build(kind) and b.arsenal.scrap == 0 and not w.build(kind), "%s, %s: three steps for 470" % [id, kind])
			check(was != [w.gun()._own, b.arsenal.most(w.gun().ammo) if w.gun().ammo != "" else 0], "%s, %s changes it" % [id, kind])
	var gun := b.arsenal.weapons[1]
	check(absf(gun.damage - 9.0 * 1.36) < 0.01 and b.arsenal.most("shells") == 88 and gun.pause < 0.85 * 0.8, "the shotgun: %.1f damage, %d shells, %.2f s" % [gun.damage, b.arsenal.most("shells"), gun.pause])
	var kept := b.pack()
	b.arsenal = Arsenal.new()
	b.unpack(kept)
	gun = b.arsenal.weapons[1]
	check(gun.up.size() == 3, "three parts for the shotgun")
	check(absf(gun.damage - 9.0 * 1.36) < 0.01 and gun.parts == 1 and b.arsenal.owns("rifle", 1) and b.arsenal.level_of("rifle", "cools") == 3, "all of it goes along to the next level")
	b.unpack({"weapons": ["pistol", "shotgun"], "tuned": {"shotgun": {"damage": 99, "nonsense": 2}}, "current": "pistol"})
	check(b.arsenal.level_of("shotgun", "damage") == 3 and not b.arsenal.tuned["shotgun"].has("nonsense"), "a broken save gives nothing more")
	w.close()
	check(not w.visible, "it closes")
	var before: Dictionary = g.carry
	var gained: int = b.gained
	g.carry = b.pack()
	g.carry["tuned"] = {}
	b.gained = 0
	g._left_bench()
	check(g.carry["tuned"].get("shotgun", {}).get("damage", 0) == 3 and (g.level_no == 0 or g._saved().get("carry", {}).get("tuned", {}).get("shotgun", {}).get("damage", 0) == 3), "what was built from what one brought is written down")
	g.carry["tuned"] = {}
	b.gained = 30
	g._left_bench()
	check(g.carry["tuned"].is_empty(), "what was found here since is not")
	b.gained = gained
	g.carry = before
	b.arsenal.scrap = 100
	b.tinkering.emit()
	check(w.visible, "the workbench opens it")
	w._t = 1.0
	var key := InputEventKey.new()
	key.physical_keycode = KEY_E
	key.pressed = true
	w.handle(key)
	check(not w.visible, "E leaves it")
	b.arsenal.tuned.clear()
	b.arsenal.scrap = 100
	b.tinkering.emit()
	w._t = 1.0
	w.size = Vector2(1920, 1080)
	var mouse := func(r: Rect2, click: bool) -> void:
		var e2: InputEventMouse = InputEventMouseButton.new() if click else InputEventMouseMotion.new()
		e2.position = w._box().position + r.get_center() * w._k()
		if click:
			(e2 as InputEventMouseButton).button_index = MOUSE_BUTTON_LEFT
			(e2 as InputEventMouseButton).pressed = true
		w.handle(e2)
	mouse.call(w._weapon(1), true)
	mouse.call(w._place(0), true)
	mouse.call(w._place(1), false)
	mouse.call(w._weapon(2), false)
	check(w._at == 0 and w._gun == 1, "the mouse that only passes chooses nothing")
	mouse.call(w._place(1), true)
	check(w._at == 1 and b.arsenal.scrap == 100 and w.offer()[1], "a click chooses and does not buy")
	mouse.call(w._buy(), true)
	check(b.arsenal.scrap == 10 and b.arsenal.level_of(w.gun().id, w.rows()[1]) == 1, "the button buys")
	mouse.call(w._buy(), true)
	check(b.arsenal.scrap == 10 and not w.offer()[1], "not without scrap")
	mouse.call(w._button(), true)
	check(not w.visible, "the other one leaves")
	g.carry = {}


## The shotgun with a drum fires on, the one with the dragon's breath sets on fire.
## Round pools: beside the edge one stands dry, past it one sinks and burns, and comes out again on every side.
func _shores() -> void:
	var l := Level.load_file("res://data/levels/forge.json")
	check(l.pools.size() == 4, "the forge has %d pools" % l.pools.size())
	for q in l.pools:
		var dry := 0
		for i in 40:
			var way := Vector2.from_angle(TAU * i / 40.0 + 0.03)
			var out := q.at + way * (q.r + 0.4)
			var c := l.cell(out.x, out.y)
			if l.region[c] < 0 or absf(l.floor_h[c] - q.floor_h - 0.5) > 0.01:
				continue  # the river, a bridge or a pillar
			dry += 1
			var y := l.floor_h[c]
			check(absf(l.ground(Vector3(out.x, y, out.y), 0.3, 1.8, 0.6) - y) < 0.01, "pool %s, %d: dry ground beside it" % [q.at, i])
			check(not l.def_at(Vector3(out.x, y, out.y)).has("hurt"), "pool %s, %d: it does not burn beside it" % [q.at, i])
			var in_it := q.at + way * (q.r - 0.45)
			if l.floor_h[l.cell(in_it.x, in_it.y)] > y + 0.1:
				continue
			check(absf(l.ground(Vector3(in_it.x, y, in_it.y), 0.3, 1.8, 0.6) - q.floor_h) < 0.01, "pool %s, %d: one sinks in it" % [q.at, i])
			check(l.def_at(Vector3(in_it.x, y, in_it.y)).has("hurt"), "pool %s, %d: it burns" % [q.at, i])
			var p := Vector3(in_it.x, q.floor_h, in_it.y)
			for k in 20:
				p = l.slide(p, way * 0.06, 0.3, 1.8, 0.6)
				p.y = l.ground(p, 0.3, 1.8, 0.6)
			check(p.y > y - 0.01, "pool %s, %d: one gets out" % [q.at, i])
			var hit := l.ray(Vector3(in_it.x, y + 1.5, in_it.y), Vector3.DOWN, 9.0)
			check(not hit.is_empty() and absf(hit["pos"].y - q.floor_h) < 0.01, "pool %s, %d: a shot goes down to the slag" % [q.at, i])
		check(dry > 5, "pool %s: %d places of its shore are dry" % [q.at, dry])


func _shotguns() -> void:
	for part in 4:
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon("shotgun", part)
		b.arsenal.hold("shotgun")
		b.arsenal.ammo["shells"] = 40
		run(1.0)
		var e := add("brute", 24.0, 28.0, 180)
		e.hp = 5000.0
		var burnt := false
		for i in 30:
			run(0.1, true)
			burnt = burnt or e.burning > 0.0
		var fired: int = 40 - b.arsenal.ammo["shells"]
		check(burnt == (part == 3), "shotgun %d: sets on fire: %s" % [part, burnt])
		check(fired >= 7 if part == 2 else fired <= 8, "shotgun %d: %d shells in 3 seconds, %.0f damage" % [part, fired, 5000.0 - e.hp])


## What the parts of the other weapons do: [damage in 3 s at 6 m at least, at most, does it burn, how many of three side by side are hurt at least].
const PARTED := {
	"pistol2": [60, 400, false, 1], "pistol3": [100, 500, false, 1], "rifle2": [150, 900, false, 1], "rifle3": [150, 900, false, 1],
	"lance2": [150, 700, true, 1], "lance3": [90, 700, false, 2], "launcher2": [120, 900, true, 2], "launcher3": [120, 1100, false, 2],
	"burner2": [150, 900, true, 1], "burner3": [60, 700, true, 1],
}


func _parted() -> void:
	for id: String in PARTED:
		var want: Array = PARTED[id]
		var part := int(id.right(1))
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon(id.left(-1))
		b.arsenal.own(id.left(-1), part)
		b.arsenal.rebuild(id.left(-1), part)
		b.arsenal.hold(id.left(-1))
		for a: String in b.arsenal.ammo:
			b.arsenal.ammo[a] = Arsenal.MOST[a]
		check(b.arsenal.current.parts == part, "%s: the part is on" % id)
		run(1.0)
		var all: Array[Enemy] = []
		for z: float in [28.0, 26.7, 29.3]:
			var e := add("brute", 26.0 if id != "burner2" else 24.5, z, 180)
			e.def = e.def.duplicate()
			e.def["speed"] = 0.0
			e.speed = 0.0
			e.hp = 5000.0
			all.append(e)
		var burnt := false
		for i in 30:
			run(0.1, true)
			b.player.hp = 100.0
			burnt = burnt or all[0].burning > 0.0
		var hurt := all.filter(func(e: Enemy) -> bool: return e.hp < 5000.0).size()
		var done := 5000.0 - all[0].hp
		check(done > want[0] and done < want[1] and burnt == want[2] and hurt >= want[3], "%s: %.0f damage in 3 s, burns %s, hurts %d" % [id, done, burnt, hurt])


func _elites() -> void:
	fresh(20.0, 28.0, 0)
	var plain := add("hunter", 26.0, 28.0, 180)
	var steel := b.add_enemy("hunter", Vector3(26.0, 0, 30.0), 180, "steel")
	check(steel.full > plain.full * 2.0 and plain.def["hp"] != steel.def["hp"], "an elite one has %.0f health, a plain one %.0f" % [steel.full, plain.full])
	var hurt := false
	for i in 12:
		steel.hit(4.0)
		hurt = hurt or steel.state == Enemy.PAIN
	check(not hurt, "in armour it does not flinch")
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("rifle", 0)
	var fiery := b.add_enemy("shooter", Vector3(26.0, 0, 28.0), 180, "fiery")
	fiery.kindle(3.0)
	check(fiery.burning <= 0.0, "the fiery one does not burn")
	var lie := b.pickups.size()
	var fires := b._fires.size()
	fiery.hit(fiery.hp + 1.0)
	check(b.pickups.size() >= lie + 2 and b._fires.size() == fires + 3, "dead it leaves things and fire")
	var had: Array = []
	for i in 2:
		fresh(20.0, 28.0, 0)
		had.append(b.enemies.map(func(e: Enemy) -> String: return e.elite))
	check(had[0] == had[1], "the same ones are elite in every try")
	check(not Enemy.can_be_elite("warden") and not Enemy.can_be_elite("burster"), "no elite bosses or bursters")
	var all := 0
	var many := 0
	for i in 3000:
		many += 1 if b._elite("hunter", i) != "" else 0
		all += 1
	check(absf(float(many) / all - float(Config.of("elite")["odds"][b.skill])) < 0.03, "so many are elite: %d of %d" % [many, all])
	b._fires.clear()
	b._burn(p.pos + Vector3(0, 2.0, 0), 3.0)
	check(b._fires.all(func(f: Array) -> bool: return absf(f[0].y - b.level.floor_h[b.level.cell(f[0].x, f[0].z)]) < 0.35), "who burns in the air leaves the fire on the floor")
	check(b._fires.all(func(f: Array) -> bool: var q := f[2].mesh as QuadMesh; return absf(q.center_offset.y - q.size.y / 2) < 0.01), "and a flame of any size stands on its foot")


func _dazes() -> void:
	fresh(20.0, 28.0, 0)
	b.arsenal.take_weapon("rifle", 0)
	b.arsenal.ammo["bullets"] = 0
	b._fight["dazed_odds"] = 1.0
	var e := add("hunter", 22.8, 28.0, 180)
	e.wake()
	e.hit(e.hp - e.full * 0.2)
	p.hp = 50.0
	run(1.0)
	check(e.dazed > 0.0 and p.hp == 50.0 and e.state == Enemy.PAIN, "nearly dead it reels and does nothing")
	check(b.ripe(), "the cutter reaches it at %.1f m" % b.far(e.position))
	var lie := b.pickups.size()
	b.bash()
	run(1.2)
	check(not e.alive() and p.hp > 50.0 and b.pickups.size() + (1 if b.arsenal.ammo["bullets"] > 0 else 0) > lie, "that gives health and ammunition")
	e = add("hunter", 24.0, 28.0, 180)
	e.wake()
	e.hit(e.hp - e.full * 0.2)
	run(3.3)
	check(e.dazed <= 0.0 and e.alive() and e.state != Enemy.SLEEP, "left alone it comes to itself")
	b._fight["dazed_odds"] = 0.5


func _thin_ice() -> void:
	g.level_no = g.LEVELS.find("mine")
	fresh(77.5, 54.5, 0)
	p.hp = 100.0
	check(b.level.region_at(p.pos).mover.crack and p.pos.y > -0.05, "the thin ice bears at first")
	run(0.3)
	check(p.pos.y > -0.05, "for a moment")
	run(1.6)
	check(p.pos.y < -0.4 and p.hp < 100.0, "then it breaks, the water is cold: %.0f" % p.hp)
	b.time = 0.0
	p.pos = Vector3(71.5, 0.0, 56.5)
	run(10.5)
	check(not b.level.broken_ice(Vector3(77.5, 0, 54.5)), "and freezes again")
	g.level_no = 0


func _snipers() -> void:
	fresh(20.0, 28.0, 0)
	var e := add("sniper", 30.0, 28.0, 180) as Sniper
	e.wake()
	var hurt := 0.0
	var warned := 0.0
	var seen := true
	for i in 400:
		run(0.02)
		if e.state == Enemy.WIND:
			warned += 0.02
			seen = seen and e._beam.visible
		if p.hp < 100.0:
			hurt = 100.0 - p.hp
			break
	check(seen, "its ray is seen while it aims")
	check(hurt > 15.0 and warned > 1.3, "who stands still is hit after %.1f s of its ray: %.0f" % [warned, hurt])
	fresh(20.0, 28.0, 0)
	e = add("sniper", 30.0, 28.0, 180) as Sniper
	e.wake()
	for i in 400:
		run(0.02)
		if e._locked:
			p.pos.z += 1.0
			while e.state == Enemy.WIND:
				run(0.02)
			run(0.05)
			break
	check(p.hp == 100.0, "who steps aside when it turns white is not")
	fresh(20.0, 28.0, 0)
	e = add("sniper", 30.0, 28.0, 180) as Sniper
	e.def = e.def.duplicate()
	e.def["pain"] = 1.0
	e.wake()
	while e.state != Enemy.WIND:
		run(0.02)
	run(0.5)
	e.hit(5.0)
	run(0.04)
	check(e.state == Enemy.PAIN and not e._beam.visible, "a hit breaks its aim")


func _stalkers() -> void:
	fresh(20.0, 28.0, 0)
	var e := add("stalker", 30.0, 28.0, 180) as Stalker
	run(0.1)
	check(e.veil == 1.0 and (e.beast._mat.shader == Beast.LOOKS[2] if e.beast else e.mat.shader == Stalker.BENT), "nobody sees it")
	var marks := b.litter.marks()
	e.wake()
	run(1.2)
	check(b.litter.marks() > marks, "but it leaves tracks: %d" % (b.litter.marks() - marks))
	e.hit(5.0)
	run(0.25)
	check(e.veil == 0.0 and e.mat.shader == Stalker.PLAIN, "hit, it shows")
	e.speed = 0.0
	e.position = Vector3(30.0, 0.0, 28.0)
	var hid := false
	for i in 200:
		run(0.02)
		hid = hid or e.veil == 1.0
	check(hid, "and is gone again")
	e.hit(999.0)
	run(1.5)
	check(e.veil == 0.0, "dead it is seen")


## What is done with the weapon between shots never keeps it from firing.
func _handled() -> void:
	fresh(20.0, 28.0, 0)
	g.arms.inspect(b)
	run(0.5)
	check(not g.arms._act.is_empty(), "it is looked at")
	run(0.05, true)
	check(b.arsenal.current.since() < 0.1 and g.arms._act.is_empty(), "and fires at once all the same")


func _blows() -> void:
	var seen := []
	fresh(20.0, 28.0, 0)
	b.struck.connect(func(what: String) -> void: seen.append(what))
	var e := add("hunter", 21.2, 28.0, 180)
	e.def = e.def.duplicate()
	e.def["speed"] = 0.0
	e.speed = 0.0
	b.bash()
	b.bash()
	run(0.3)
	check(is_equal_approx(e.hp, 75.0 - Battle.BUTT) and e.position.x > 21.5, "a blow with the butt hurts once and throws back: hp %.0f, x %.1f" % [e.hp, e.position.x])
	check(not b.arsenal.can_fire(), "no shot in the middle of a blow")
	run(0.4)
	check(b.arsenal.can_fire(), "and the gun is ready again after it")
	e.position = Vector3(26.0, 0, 28.0)
	b.bash()
	run(0.3)
	check(is_equal_approx(e.hp, 75.0 - Battle.BUTT), "the butt does not reach six metres")
	for id: String in ["hunter", "shooter", "brute"]:
		for what: String in ["head", "hit"]:
			fresh(20.0, 28.0, 0)
			b.struck.connect(func(how: String) -> void: seen.append(how))
			e = add(id, 24.0, 28.0, 180)
			e.hp = 500.0
			seen.clear()
			b.free_aim = true
			var head: Array = e.def["head"]
			p.pitch = atan2(((float(head[0]) + float(head[1])) / 2.0 if what == "head" else e.height * 0.45) - Player.EYE, 4.0)
			run(0.05, true)
			check(seen.has(what), "%s aimed at, %s: %s" % [id, what, seen])
	fresh(20.0, 28.0, 0)
	e = add("crawler", 23.0, 28.0, 180)
	var kills := b.kills
	e.hit(400.0)
	run(0.2)
	check(e.burst and not e.visible and b.kills == kills + 1 and b.litter.bits() > 8, "far too much damage: it flies to pieces, %d of them" % b.litter.bits())
	check(b.litter.marks() >= 1, "blood stays: %d marks" % b.litter.marks())
	e = add("crawler", 23.0, 28.0, 180)
	e.hit(31.0)
	run(1.0)
	check(not e.burst and e.visible and e.state == Enemy.DEAD, "just enough damage: a body stays")
	_check_gore()
	_check_saw()
	fresh(20.0, 28.0, 90)
	b.arsenal.take_weapon("rifle")
	b.arsenal.ammo["bullets"] = 200
	run(0.5)
	run(18.0, true)
	check(b.litter.marks() <= Litter.MARKS and b.litter.bits() <= Litter.BITS and b.litter.marks() > 60, "the litter has its limits: %d marks, %d bits" % [b.litter.marks(), b.litter.bits()])


## Every movement of every monster has its pictures, seen from all sides.
## Wounds are seen from half its health down; a shotgun nearby cuts in two, from afar or a rifle does not.
func _check_gore() -> void:
	var one := add("hunter", 24.0, 28.0, 180)
	var skin: ShaderMaterial = one.beast._mat if one.beast else one.mat
	var clean: Texture2D = skin.get_shader_parameter("tex")
	var size := (one.mesh as QuadMesh).size
	one.hit(30.0)
	check(skin.get_shader_parameter("tex") == clean, "a little hurt: no wounds yet")
	one.hit(10.0)
	check(skin.get_shader_parameter("tex") != clean and (one.mesh as QuadMesh).size == size, "less than half its health: wounds, as large as before")
	one.hit(40.0)
	run(1.5)
	check(not one.cut and one.half == null and one.state == Enemy.DEAD, "without a blade it falls whole")
	for t: Array in [["shotgun", 3.0, true], ["shotgun", 9.0, false], ["rifle", 3.0, false], ["lance", 9.0, true]]:
		fresh(20.0, 28.0, 0)
		one = add("hunter", 20.0 + float(t[1]), 28.0, 180)
		one.speed = 0.0
		one.hp = 3.0
		b.free_aim = true
		p.pitch = atan2(1.1 - Player.EYE, float(t[1]))
		_hold(t[0])
		b.arsenal.current._since = 9.0
		for i in 30:
			g.tick(DT, Vector2.ZERO, 0.0, one.alive())
		check(not one.alive() and one.cut == t[2], "%s from %.0f m: %s" % [t[0], t[1], "cut in two" if t[2] else "whole"])
		if one.cut:
			run(3.0)
			var at := one.half.position
			check(one._half_lies and one.state == Enemy.DEAD and at.distance_to(one.position) < 8.0 and b.level.region_at(at + Vector3(0, 0.1, 0)) != null, "its upper part lies in the room, %.1f m away" % at.distance_to(one.position))
	b.free_aim = false
	p.pitch = 0.0


## The cutter: only for the wounded and near, over in 0.9 s, the view stays where it was.
func _thing(id: String, x: float, z: float, holds := "") -> Thing:
	var t := Thing.make(id, Vector3(x, b.level.floor_h[b.level.cell(x, z)], z), b, holds)
	b.view.get_parent().add_child(t)
	b.canisters.append(t)
	return t


## The dead: searched once, walked over, shot to pieces; the dying say one thing.
func _dead() -> void:
	fresh(20.0, 28.0, 0)
	var one := _thing("soldier_back", 21.0, 28.0, "shells+scrap+note:note_guard")
	var before := b.pickups.size()
	var scrap: int = b.arsenal.scrap
	b.use()
	check(b.pickups.size() == before + 1 and b.arsenal.scrap == scrap + Battle.SCRAP_ON_BODY, "a dead soldier has shells and parts")
	check(g.story.visible and b.pages.is_empty(), "and a note, which is no terminal")
	g.story._t = 1000.0
	g.story.press()
	b.use()
	check(b.pickups.size() == before + 1, "he is searched once")
	run(1.0, false, Vector2(0, 1))
	check(p.pos.x > 21.5, "one walks over him, x %.1f" % p.pos.x)
	one.hit(200.0)
	run(0.2)
	check(one.spent, "shots tear him apart")
	fresh(20.0, 28.0, 0)
	_thing("doctor_dying", 21.0, 28.0, "last_bridge")
	b.use()
	check(g.story.visible, "the dying one speaks")
	g.story._t = 1000.0
	g.story.press()
	b.use()
	check(not g.story.visible, "and then no more")


## Keys that were changed, the crosshair, blood that was switched off.
func _wishes() -> void:
	Keys.reset()
	check(Keys.put("jump", KEY_E) and Keys.code("use") == KEY_SPACE and Keys.title("jump") == "E", "a key that is taken changes places")
	check(not Keys.put("jump", KEY_ESCAPE) and Keys.meaning(KEY_ESCAPE) == "", "Escape stays what it is")
	var had := Keys.pack()
	Keys.unpack(had)
	check(Keys.code("jump") == KEY_E, "they are read back")
	had["fire"] = KEY_E
	Keys.unpack(had)
	check(Keys.code("jump") == KEY_SPACE, "a file with one key twice is not believed")
	g.menu.open("pause_keys")
	g.menu._ask("map", "КАРТА")
	var e := InputEventKey.new()
	e.physical_keycode = KEY_G
	e.pressed = true
	check(g.menu.take(e) and Keys.code("map") == KEY_G and g.menu.waits == "", "the menu takes the next key")
	check(Lessons.keyed("{map}") == "G" and Lessons.keyed("{forward}{left}{back}{right}") == "WASD", "and the hints name it")
	Keys.reset()
	g.menu.open("pause_aim")
	g.menu.close()
	fresh(20.0, 28.0, 0)
	g.playing = true
	Keys.put("jump", KEY_G)
	var met: Array = [0]
	p.jumped.connect(func() -> void: met[0] += 1)
	for key: Key in [KEY_SPACE, KEY_G]:  # the old key, the new one
		var hit := InputEventKey.new()
		hit.physical_keycode = key
		hit.pressed = true
		g._input(hit)
		run(1.0)
	check(met[0] == 1, "only the new key jumps, %d" % met[0])
	Keys.reset()
	for much: int in [0, 1, 2]:
		Litter.blood = much
		var was := b.litter.marks()
		for i in 30:
			b.litter.stain(Litter.SPLAT, p.pos + Vector3(0.05 * i, 0.3, 0), 0.4)
		var more := b.litter.marks() - was
		check(more == 0 if much == 0 else (more > 0 and more < 30 if much == 1 else more >= 28), "blood %d: %d marks of 30" % [much, more])


## What each level has for itself: a body near by, a picture far away, and it breaks as it is told.
func _belongings() -> void:
	for id in ["forklift", "reel", "scanner", "desk", "sandbags", "dish", "anvil", "ingots", "organ", "candles", "minecart", "drill", "cage", "cauldron", "skulls"]:
		fresh(20.0, 28.0, 0)
		var one := _thing(id, 25.0, 28.0)
		run(0.1)
		var there := one.solid != null and one.radius > 0.0
		one.hit(300.0)
		run(0.4)
		if one.def.has("fuse"):
			check(there and one.fuse > 0.0, "%s burns" % id)
			run(2.0)
			check(not one in b.canisters, "and blows up")
		elif one.def.has("hp"):
			check(there and one.spent and one in b.canisters, "%s breaks and stays there broken" % id)
		else:
			check(there and not one.spent, "%s holds" % id)


## Barrels, crates, stations, plates that throw, the locked container.
func _tales() -> void:
	_belongings()
	_wishes()
	for i in g.LEVELS.size():
		g.level_no = i
		g.begin()
		b = g.battle
		p = b.player
		var pages := b.canisters.filter(func(c: Canister) -> bool: return c is Thing and (c as Thing).def.has("reads"))
		check(pages.size() >= 2 and pages.all(func(c: Thing) -> bool: return Story.has_log(c.inside)), "%s: %d terminals with something to read" % [g.LEVELS[i], pages.size()])
		check(Story.has_scene(g.LEVELS[i]), "and a ride leads there")
		var crates := b.canisters.filter(func(c: Canister) -> bool: return c is Thing and (c as Thing).id == "box" and (c as Thing).inside != "").size()
		var meant: int = b.level.things.filter(func(t: Array) -> bool: return t[0] == "box" and t.size() > 3 and t[3] is String).size()
		check(crates == meant, "all %d full crates are there" % meant)
		var notes := b.canisters.filter(func(c: Canister) -> bool: return c is Thing and ((c as Thing).inside.contains("note:") or (c as Thing).def.has("talks")))
		for c: Thing in notes:
			for what in c.inside.split("+"):
				if what.begins_with("note:") or c.def.has("talks"):
					check(Story.has_log(what.trim_prefix("note:")), "%s: the dead at %.1f, %.1f have something to tell" % [g.LEVELS[i], c.position.x, c.position.z])
		var meant_words: int = b.level.props.filter(func(q: Dictionary) -> bool: return q["what"] == "words").size()
		var written := b.litter.get_children().filter(func(n: Node) -> bool: return n.has_meta("words")).size()
		check(written == meant_words, "%s: all %d writings found room" % [g.LEVELS[i], meant_words])
	g.level_no = 0
	_dead()
	fresh(20.0, 28.0, 0)
	_thing("terminal", 21.0, 28.0, "dock1")
	b.use()
	check(g.story.visible and b.pages == (["dock1"] as Array[String]), "a terminal opens its page")
	g.story._t = 0.5
	g.story.press()
	check(g.story.visible and g.story.all_said(), "a key shows the rest")
	g.story.press()
	check(not g.story.visible and g.level_no == 0, "the next one closes it")
	g.telling = true
	g.to_menu()
	g.menu.chosen.emit("play")
	check(g.story.visible and not g.hud.visible, "before the first level comes the ride")
	check(g.story._ride != null and g._world.render_target_update_mode == SubViewport.UPDATE_DISABLED, "with a picture of its own, the level is not drawn meanwhile")
	for tale: String in g.LEVELS:
		var scene: Dictionary = Story._read()["scenes"][tale]
		var known: bool = scene["meets"].all(func(id: String) -> bool: return Beast.knows(id) or Solid.knows(id))
		for tex: String in [scene["wall"], scene["other"], scene.get("floor", scene["wall"])]:
			known = known and ResourceLoader.exists("res://assets/surfaces/%s.png" % tex)
		check(known, "%s: all that is seen on the way there exists" % tale)
		check(scene.get("voice", "") in Voices.all["lines"], "%s: the corporal has something to say" % tale)
	g.story._t = 0.0
	g.story._process(Story.BEFORE + 0.1)
	g._process(DT)
	check(g.voices.line == "co_dock" and g.story.words.size() == 3, "he speaks on the way")
	g.story.press()
	check(g.story.visible, "one key does not cut him short")
	g.story._process(g.story._spoken() - g.story._t + 0.1)
	check(g.story.visible and not g.story.radio, "he has spoken")
	g.story._process(Story.AFTER)
	check(not g.story.visible and g.hud.visible and g.playing and g.level_no == 0 and g.voices.line == "", "then the level begins by itself")
	g.voices.alone = false  # as in the next picture
	check(g.story._ride == null and g._world.render_target_update_mode != SubViewport.UPDATE_DISABLED, "and the ride is cleared away")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.story.visible and g.level_no == 0, "between two levels too")
	g.story._t = 99.0
	g.story.press()
	check(g.level_no == 1 and not g.battle.finished and g.playing, "and it leads to the second")
	g.level_no = g.LEVELS.size() - 1
	g.begin()
	_the_end()
	g.telling = false


## The last one falls: the scene, the names, the radio in the dark, the menu. Once seen to its end, once left by holding the key.
func _the_end() -> void:
	for skip: bool in [false, true]:
		g.level_no = g.LEVELS.size() - 1
		g.carry = {}
		g.telling = true
		g.begin()
		g.playing = true
		g.entry = null
		b = g.battle
		p = b.player
		check(b.end_due, "the end waits for the last one")
		p.pos = Vector3(76.0, 0.0, 41.0)
		b.boss.hit(99999.0)
		run(1.0)
		check(g.entry == null and not b.finished, "he may look round first")
		run(6.0)
		var f := g.entry as Finale
		check(f != null, "then it begins")
		if f == null:
			return
		var ground := 0.0
		for i in int(f._far * 2.0):
			var q := f._at + Vector3(cos(f._yaw), 0, sin(f._yaw)) * i * 0.5
			ground = maxf(ground, absf(f._ground(q) - f._at.y))
		check(ground < 0.05, "he kneels on even ground, and so does the other come to him")
		g.entry = null
		var said := []
		var steps := 0
		while not f.over and steps < 9000:
			steps += 1
			f.tick(DT)
			if f.speaks != "":
				said.append(f.speaks)
				f.speaks = ""
			if skip and steps > 300:
				f.hold(true, DT)
			elif steps == 200:
				f.hold(true, DT * 5)
				f.hold(false, DT)
		check(b.finished and p.alive and (skip or said == ["di_end_0", "di_end_1", "di_end_2", "di_end_3"]), "it comes to its end after %.0f seconds" % (steps * DT) + (", left early" if skip else ""))
		g._close()
		check(g.story.visible and g.story.names() and g.story._ride == null, "then the dark")
		g.story._process(0.5)
		g.story.press()
		g.story._process(1.0)
		check(g.story.radio and g.voices.line == "di_end_call", "in the dark the radio calls")
		g.story._process(Story.CALL)
		check(not g.story.radio and g.story.visible and not g.story.all_said(), "then the names")
		g.story.press()
		g.story.press()
		g.story._process(1.1)
		check(g.menu.visible and not g.playing and g.level_no == 0 and g.voices.line == "", "and then the menu")


func _things() -> void:
	visit(0, 20.0, 28.0, 0)
	var t := _thing("box", 23.0, 28.0, "shells")
	var lay := b.pickups.size()
	t.hit(100.0)
	run(0.3)
	check(not t in b.canisters and b.pickups.size() == lay + 1, "a crate breaks and drops what is in it")
	t = _thing("barrel", 26.0, 28.0)
	var e := add("crawler", 26.9, 28.0, 0)
	t.hit(20.0)
	run(0.5)
	check(t in b.canisters, "a barrel burns before it blows up")
	run(1.2)
	check(not t in b.canisters and not e.alive() and not b._fires.is_empty(), "it kills what is near and leaves a fire")
	run(9.0)
	check(b._fires.is_empty(), "the fire goes out")
	for kind: String in ["console", "bottle", "statue", "crystal"]:
		t = _thing(kind, 26.0, 28.0)
		e = add("brute", 27.0, 28.0, 0)
		e.speed = 0.0
		var health := e.hp
		t.hit(60.0)
		run(1.0)
		check(t in b.canisters and t.spent and (e.hp < health) == (kind != "console"), "%s breaks, stays there, and hurts who stands beside it: %.0f" % [kind, health - e.hp])
		p.hp = 100.0
		b.canisters.erase(t)
		t.queue_free()
		e.hit(9999.0)
	run(6.0)
	check(b._jets.is_empty(), "the gas runs out")
	t = _thing("locker", 21.0, 28.0, "armor")
	lay = b.pickups.size()
	b.use()
	check(t.spent and b.pickups.size() == lay + 1, "a locker gives what is in it")
	b.use()
	check(b.pickups.size() == lay + 1, "and only once")
	b.canisters.erase(t)
	t.queue_free()
	p.armor = 0.0
	t = _thing("cocoon", 26.0, 28.0)
	var many := b.enemies.size()
	run(0.5)
	check(not t.spent and b.enemies.size() == many, "a cocoon far away sleeps")
	p.pos.x = 23.6
	run(0.6)
	check(t.spent and b.enemies.size() == many + 1 and b.enemies[-1].awake(), "it hatches when somebody comes near")
	b.enemies[-1].hit(9999.0)
	b.canisters.erase(t)
	t.queue_free()
	t = _thing("cocoon", 26.0, 28.0)
	t.hit(60.0)
	run(0.6)
	check(t.spent and b.enemies.size() == many + 1, "shot before that nobody comes out")
	b.canisters.erase(t)
	t.queue_free()
	p.pos.x = 20.0
	p.hp = 100.0
	t = _thing("med", 21.0, 28.0)
	b.use()
	check(not t.spent, "a station keeps what the player does not need")
	p.hp = 20.0
	b.use()
	check(t.spent and p.hp == 80.0, "it heals once")
	b.use()
	check(p.hp == 80.0, "and only once")
	visit(0, 49.5, 42.6, -90)
	var trap: Array = b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "crane")
	b.use()
	run(2.5)
	check(trap.size() == 1 and trap[0].pos > 0.0, "the lever on the containers opens the locked one")
	for no: int in g.LEVELS.size():
		visit(no, 0.0, 0.0, 0)
		for c in b.level.kind.size():
			if b.level.region[c] < 0 or not b.level.def_at(Vector3(c % b.level.w + 0.5, 0, c / b.level.w + 0.5)).has("throw"):
				continue
			p.pos = Vector3(c % b.level.w + 0.5, b.level.floor_h[c], c / b.level.w + 0.5)
			p.vel = Vector2.ZERO
			var from := p.pos.y
			var top := from
			for i in 40:
				g.tick(DT, Vector2.ZERO, 0.0, false)
				top = maxf(top, p.pos.y)
			check(top > from + 1.5, "level %d: the plate throws one %.1f m up" % [no + 1, top - from])
			break
	g.level_no = 0


## The cutter goes through every kind of monster.
func _halves() -> void:
	for id: String in ["hunter", "shooter", "crawler", "brute", "moth", "burster", "warden"]:
		visit(0, 20.0, 28.0, 0)
		_hold("shotgun")
		p.pitch = -0.05
		var e := add(id, 21.3, 28.0, 180)
		e.hp = e.full * 0.08
		b.bash()
		var saws := b.sawing()
		for i in 90:
			p.hp = 100.0
			g.tick(DT, Vector2.ZERO, 0.0, false)
		check(saws and e.cut and e.half != null, "the cutter goes through: " + id)


## Bodies lie for a while and then sink, the blood stays.
func _bodies() -> void:
	visit(0, 20.0, 28.0, 0)
	var e := add("hunter", 26.0, 28.0, 180)
	e.hit(e.hp + 1.0)
	run(20.0)
	check(e.visible and not e._gone, "a body lies there after 20 seconds")
	var marks := b.litter.marks()
	run(20.0)
	check(e._gone and not e.visible, "after 40 it has sunk")
	check(b.litter.marks() >= marks and marks > 0, "its blood stays, %d marks" % marks)


## No body hangs over a pit, and acid takes what falls into it.
func _edges() -> void:
	visit(0, 20.0, 28.0, 0)
	var lev := b.level
	var ledge := -1
	var acid := -1
	for z in range(1, lev.h - 1):
		for x in range(1, lev.w - 1):
			var c := z * lev.w + x
			if lev.region[c] < 0 or lev.regions[lev.region[c]].mover:
				continue
			if lev.legend[lev.kind[c]].has("hurt"):
				if acid < 0 and lev.region[c + 1] == lev.region[c] and lev.region[c - 1] == lev.region[c]:
					acid = c
			elif ledge < 0 and lev.region[c + 1] >= 0 and lev.floor_h[c + 1] < lev.floor_h[c] - 0.5 and lev.region[c - 1] == lev.region[c] and not lev.regions[lev.region[c + 1]].mover:
				ledge = c
	check(ledge >= 0 and acid >= 0, "there is a ledge and a pool")
	var e := add("hunter", ledge % lev.w + 0.95, ledge / lev.w + 0.5, 180)
	e.lie_dead(Vector3(ledge % lev.w + 0.95, lev.floor_h[ledge], ledge / lev.w + 0.5))
	var other := add("hunter", ledge % lev.w + 1.05, ledge / lev.w + 0.5, 180)
	other.lie_dead(Vector3(ledge % lev.w + 1.05, lev.floor_h[ledge], ledge / lev.w + 0.5))
	run(1.5)
	check(e.position.x < ledge % lev.w + 0.5 and absf(e.position.y - lev.floor_h[ledge]) < 0.05, "a body on the edge slides back: %.2f" % (e.position.x - ledge % lev.w))
	check(absf(other.position.y - lev.floor_h[ledge + 1]) < 0.05, "one over the pit falls to its floor")
	var third := add("hunter", acid % lev.w + 0.5, acid / lev.w + 0.5, 180)
	third.lie_dead(Vector3(acid % lev.w + 0.5, lev.floor_h[acid], acid / lev.w + 0.5))
	run(4.0)
	check(third._gone and not third.visible, "acid has taken a body after 4 seconds")


func _check_saw() -> void:
	fresh(20.0, 28.0, 0)
	b.free_aim = true
	p.pitch = -0.05
	_hold("shotgun")
	var one := add("hunter", 21.6, 28.0, 180)
	b.bash()
	check(not b.sawing(), "unhurt: a blow with the butt, no cutter")
	run(0.8)
	for far: float in [6.0, 1.7]:
		fresh(20.0, 28.0, 0)
		_hold("shotgun")
		p.pitch = -0.05
		one = add("hunter", 20.0 + far, 28.0, 180)
		one.hp = one.full * 0.4
		b.bash()
		check(b.sawing() == (far < 2.0), "wounded, %.1f m away: %s" % [far, "the cutter" if far < 2.0 else "no cutter"])
	var way := Vector3(p.angle, p.pitch, p.recoil)
	var t := 0.0
	var still := true
	var shots := b.arsenal.left(b.arsenal.current)
	while b.sawing() and t < 3.0:
		g.tick(DT, Vector2.ZERO, 0.0, true)
		t += DT
		still = still and way.is_equal_approx(Vector3(p.angle, p.pitch, p.recoil)) and g._shake == 0.0
	check(t <= 1.2, "the cut takes %.2f s" % t)
	check(still, "the crosshair stays where it was")
	check(one.cut and one.half != null and not one.burst, "the body is in two parts")
	check(b.arsenal.left(b.arsenal.current) == shots, "no shot while the cutter is in hand")
	run(1.0)
	check(b.arsenal.lowered() == 0.0 and b.arsenal.can_fire(), "the shotgun is back")
	fresh(20.0, 28.0, 0)
	_hold("shotgun")
	one = add("hunter", 21.7, 28.0, 180)
	one.hp = one.full * 0.4
	b.bash()
	run(0.2)
	one.hit(500.0)
	run(1.0)
	check(not b.sawing() and not b.arsenal.away, "it dies of something else: the cutter goes away")
	b.free_aim = false
	p.pitch = 0.0


func _sheets() -> void:
	fresh(20.0, 28.0, 0)
	Enemy.knows("")
	for id: String in Enemy._all:
		var e := add(id, 30.0, 28.0, 180)
		if not ResourceLoader.exists("res://assets/sprites/%s.png" % id):
			continue  # it has only its body
		var sheet: Image = (load("res://assets/sprites/%s.png" % id) as Texture2D).get_image()
		var rows := 9 if e._moves == Enemy.MANY else 8
		var cell := Vector2i(sheet.get_width() / e.frames, sheet.get_height() / rows)
		var empty := []
		for move: String in e._moves:
			var from: int = e._moves[move][0]
			var few: bool = move == "walk" and e._moves == Enemy.FEW  # its last four stand at the end of the sheet
			var n: int = 4 if few else e._moves[move][1] * (2 if rows == 9 and move == "death" else 1)
			for i in n:
				for row: int in ([rows - 1 if rows == 9 else 0] if move == "death" else range(8)):
					if sheet.get_region(Rect2i(Vector2i(from + i, row) * cell, cell)).get_used_rect().get_area() < 200:
						empty.append("%s %d in row %d" % [move, i, row])
		check(empty.is_empty() and cell * Vector2i(e.frames, rows) == sheet.get_size(), "all pictures of %s are there: %s" % [id, empty])


func _monsters() -> void:
	for id: String in ["crawler", "shooter", "hunter", "brute"]:
		fresh(20.0, 28.0, 0)
		var e := add(id, 31.0, 27.0, 180)
		run(0.2)
		check(e.awake(), "%s sees the player" % id)
		var first := -1.0
		for i in 60 * 12:
			g.tick(DT, Vector2.ZERO, 0.0, false)
			if p.hp < 100.0:
				first = i * DT
				break
		check(first > 0.5, "%s reaches the player and hurts: after %.1f s, %.0f" % [id, first, 100.0 - p.hp])
		p.hp = 100.0
		e.hit(5000.0)
		run(1.0)
		check(e.state == Enemy.DEAD and b.kills == 1, "%s dies" % id)
	# right up against the player it can still be shot, and it does not stay inside them
	fresh(2.5, 29.5, 135)
	var pest := add("crawler", 2.55, 29.45, 0)
	pest.wake()
	run(0.5)
	check(pest.position.distance_to(p.pos) > 0.6, "a monster does not stand inside the player: %.2f" % pest.position.distance_to(p.pos))
	pest.position = p.pos + Vector3(0.05, 0, 0.05)
	check(pest.ray_hit(p.eye(), Vector3(1, 0, 0)) > 0.0, "point-blank a shot still hits")
	var missed := []
	for i in 14:
		fresh(20.0, 28.0, 0)
		pest = add("crawler", 20.3 + i * 0.1, 28.0, 180)
		b._shoot(b.arsenal.current)
		if pest.hp == 30.0:
			missed.append("%.1f m" % (0.3 + i * 0.1))
	check(missed.is_empty(), "and so it does from there on: missed at %s" % [missed])
	# asleep behind a wall, woken by the shot, opens the door and comes
	fresh(4.0, 26.0, 0)
	var e := add("hunter", 20.0, 26.0, 0)
	run(1.0)
	check(not e.awake(), "a closed door hides the player")
	run(0.1, true)
	check(e.awake(), "but a shot is heard")
	for i in 60 * 8:
		g.tick(DT, Vector2.ZERO, 0.0, false)
	check(p.hp < 100.0, "it opens the door and gets there: x %.1f" % e.position.x)
	# no one falls into the acid on the way
	fresh(34.5, 22.5, 180)
	var pack: Array[Enemy] = []
	for i in 6:
		pack.append(add(["crawler", "hunter"][i % 2], 19.0 + i % 2, 17.0 + i * 2.0, 0))
	var wet := 0
	for i in 60 * 10:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, i == 1)
		for m in pack:
			wet += 1 if m.position.y < -1.0 else 0
	var deep := add("crawler", 24.0, 20.0, 0)
	deep.wake()
	run(6.0)
	check(deep.position.y > -0.1, "who fell into the acid climbs out: y %.1f" % deep.position.y)
	var came := pack.filter(func(m: Enemy) -> bool: return m.position.x > 32.0).size()
	check(wet == 0 and came >= 5, "a pack crosses the bridge: %d of 6 came, %d steps in acid" % [came, wet])
	# a crowd stays in the level and the game stays fast
	fresh(50.0, 25.0, 0, true)
	var t0 := Time.get_ticks_usec()
	for i in 600:
		p.hp = 100.0
		g.tick(DT, Vector2(sin(i * 0.02), 0.6), 0.03, i % 120 < 60)
	var ms := (Time.get_ticks_usec() - t0) / 600000.0
	var lost := b.enemies.filter(func(m: Enemy) -> bool: return b.level.region_at(m.position) == null).size()
	check(lost == 0, "nobody leaves the level")
	check(ms < 6.0, "a step of the whole game takes %.2f ms" % ms)
	for no in 3:  # everybody awake at once, on the hardest skill
		g.menu.values["skill"] = 2.0
		visit_full(no)
		for m in b.enemies:
			m.wake()
		t0 = Time.get_ticks_usec()
		for i in 400:
			p.hp = 100.0
			g.tick(DT, Vector2(sin(i * 0.02), 0.6), 0.03, i % 120 < 60)
		ms = (Time.get_ticks_usec() - t0) / 400000.0
		lost = b.enemies.filter(func(m: Enemy) -> bool: return b.level.region_at(m.position) == null).size()
		check(lost == 0 and ms < 9.0, "level %d, all %d awake: %.2f ms a step, nobody outside" % [no + 1, b.enemies.size(), ms])
	g.menu.values["skill"] = 1.0
	g.level_no = 0


func _cards_and_secrets() -> void:
	fresh(36.5, 25.0, 0)
	var red := b.level.facing(p.pos, p.angle)
	check(red != null and red.key == "red", "the red door is here")
	b.use()
	run(0.5)
	check(red.pos < 0.01, "it stays shut without the card")
	p.pos = Vector3(11.0, 3.2, 11.0)
	run(0.1)
	check("red" in b.arsenal.keys, "the red card is taken in the alarm room")
	p.pos = Vector3(36.5, 0, 25.0)
	b.use()
	run(1.0)
	check(red.pos > 2.5, "with the card the door opens")
	fresh(5.0, 26.0, 0)
	var door := b.level.region_at(Vector3(10.5, 0, 26.0)).mover
	run(1.0)
	check(door.pos < 0.01, "a door stays shut for who is far away")
	p.pos.x = 8.0
	run(1.0)
	check(door.pos > 2.5, "it opens by itself for who comes near")
	run(6.0)
	check(door.pos > 2.5, "and waits")
	b.use()
	run(0.5)
	check(door.pos > 2.5, "the button does not shut it before one's nose")
	p.pos.x = 3.0
	run(6.0)
	check(door.pos < 0.01, "then it closes")
	fresh(36.5, 25.0, 0)
	run(0.5)
	check(b.level.region_at(Vector3(38.5, 0, 25.0)).mover.pos < 0.01, "one with a lock does not open without its card")
	b.arsenal.keys.append("red")
	run(1.0)
	check(b.level.region_at(Vector3(38.5, 0, 25.0)).mover.pos > 2.5, "and does by itself with it")
	p.pos = Vector3(11.0, 3.2, 11.0)
	run(0.1)
	check(b.all_secrets == 5, "5 secrets in the level: %d" % b.all_secrets)
	for s: Array in [[5.9, 22.6, -90.0], [36.8, 28.0, 0.0], [48.0, 33.2, 90.0], [28.0, 9.4, -90.0]]:
		p.pos = Vector3(s[0], b.level.floor_h[b.level.cell(s[0], s[1])], s[1])
		p.angle = deg_to_rad(s[2])
		b.use()
		run(0.1)
	check(b.secrets == 4, "four of them open: %d" % b.secrets)
	p.hp = 40.0
	p.pos = Vector3(24.0, 3.2, 9.8)
	run(0.1)
	check(p.hp == 75.0, "a medkit heals: %.0f" % p.hp)


func _trap() -> void:
	fresh(14.5, 10.5, 180, true)
	var doors := b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "key_red")
	var inside := b.enemies.filter(func(e: Enemy) -> bool: return e.position.x < 9.0 or (e.position.z < 7.0 and e.position.x < 20.0))
	run(0.2)
	b.use()
	check(doors.size() == 2 and doors.all(func(m: Level.Mover) -> bool: return m.pos == m.home), "the trap waits: 2 walls")
	check(inside.size() >= 3 and inside.all(func(e: Enemy) -> bool: return not e.awake()), "%d monsters asleep behind them" % inside.size())
	p.pos = Vector3(11.0, 3.2, 10.5)
	run(1.2)
	check(doors.all(func(m: Level.Mover) -> bool: return m.pos > m.far - 0.1), "the red card opens both")
	check(inside.all(func(e: Enemy) -> bool: return e.awake()), "and wakes everybody there")
	fresh(25.5, 41.0, 90)
	run(0.8, false, Vector2(0, 1))
	var back := b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "armor_big")
	run(1.0)
	check(p.armor == 100.0 and back.size() == 2 and back.all(func(m: Level.Mover) -> bool: return m.pos > m.far - 0.1), "the bait in the last hall opens its walls too")


## The player stands where no monster gets to: they come to the foot of that place.
func _siege() -> void:
	visit(0, 25.5, 35.5, -90)  # behind the blue door
	var all: Array[Enemy] = [add("hunter", 35.5, 28.5, 90), add("brute", 21.0, 16.5, 90)]
	for e in all:
		e.wake()
	run(0.6)
	check(all.all(func(e: Enemy) -> bool: return b.flow.steps_from(e.position) == Flow.FAR), "no way leads to the player")
	var far := all.map(func(e: Enemy) -> float: return b.far(e.position))
	run(6.0)
	var now := all.map(func(e: Enemy) -> float: return b.far(e.position))
	check(now[0] < far[0] - 4.0 and now[1] < far[1] - 2.0, "they come as near as they can: %.1f m and %.1f m, before %.1f and %.1f" % [now[0], now[1], far[0], far[1]])
	var walked := 0.0
	var was := all[0].position
	for i in 180:
		g.tick(DT, Vector2.ZERO, 0.0, false)
		walked += all[0].position.distance_to(was)
		was = all[0].position
	check(walked > 1.5 and b.far(was) < now[0] + 2.0, "and do not stand still there: %.1f m in 3 s" % walked)
	check(all.all(func(e: Enemy) -> bool: return not b.level.def_at(e.position).has("hurt")), "none of them in the acid")
	visit(3, 90.5, 32.5, 90)  # high up, only a lift goes there
	var e := add("hunter", 85.5, 30.5, -90)
	e.wake()
	var after := 0.0
	while e.position.y < 3.0 and after < 40.0:
		p.hp = 100.0
		run(0.5)
		after += 0.5
	check(e.position.y > 3.0, "a monster takes the lift: it is up after %.1f s" % after)
	g.level_no = 0


## Whoever falls into the pool of the laboratories finds the stairs, also when nobody can get to the player.
func _pool() -> void:
	g.level_no = 1
	for at: Vector2 in [Vector2(30.5, 49.5), Vector2(47.5, 45.5), Vector2(41.5, 55.7)]:  # on a crate, on the island, at the edge
		fresh(at.x, at.y, -90)
		var place := p.pos
		var them: Array[Enemy] = []
		for id: String in ["shooter", "crawler", "hunter", "lurker", "brute"]:
			var e := add(id, 38.0 + (them.size() % 3) * 1.1, 45.0 + (them.size() / 3) * 1.2, 90)
			e.wake()
			them.append(e)
		var t := 0.0
		while t < 20.0 and them.any(func(e: Enemy) -> bool: return e.alive() and e.position.y < -0.2):
			p.hp = 100.0
			p.pos = place
			g.tick(DT, Vector2.ZERO, 0.0, false)
			t += DT
		check(t < 20.0, "the player at %s: all are out of the pool after %.1f s" % [at, t])
	g.level_no = 0


## A bolt that hits another kind starts a quarrel; its own kind does not mind.
func _turns() -> void:
	var fight := Config.of("fight")
	fresh(34.0, 20.5, 90)
	for i in 7:
		add("hunter" if i % 2 else "crawler", 32.5 + (i % 4) * 0.9, 26.0 + (i / 4) * 1.2, -90).wake()
	var most := 0
	var blows := 0
	var gap := 0.0
	var n := 0
	var was := {}
	for i in 60 * 12:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
		var now := 0
		for e: Enemy in b.enemies:
			if e.state in [Enemy.WIND, Enemy.STRIKE]:
				now += 1
				blows += 1 if e.state == Enemy.STRIKE and was.get(e) != Enemy.STRIKE else 0
			elif not e.presses and i > 200:
				gap += b.far(e.position)
				n += 1
			was[e] = e.state
		most = maxi(most, now)
	check(most >= 2 and most <= int(fight["attackers"][b.skill]), "seven come, %d at most strike at once" % most)
	check(blows > 12, "and they do strike: %d times in 12 s" % blows)
	# 2.39 to 3.11 m over forty runs with other dice, 2.7 in the middle
	check(n > 0 and gap / n > 2.3, "who waits for its turn stays %.1f m away" % (gap / maxi(1, n)))
	# a hit: it is pushed away from the shot and sways, a heavy one hardly
	var moved := {}
	for id: String in ["hunter", "brute"]:
		fresh(20.0, 28.0, 0)
		var e := add(id, 25.0, 28.0, 180)
		e.def = e.def.duplicate()
		e.def["speed"] = 0.0
		e.speed = 0.0
		e.rock(Vector3.RIGHT, 60.0)
		check(e._sway.length() > 0.01 and e._sway.length() < float(fight["sway_most"]) + 0.001, "%s sways: %.2f m" % [id, e._sway.length()])
		run(0.5)
		moved[id] = e.position.x - 25.0
		check(e._sway == Vector2.ZERO, "and stands still again")
	check(moved["hunter"] > 0.2 and moved["brute"] < moved["hunter"] * 0.5, "a shot pushes it back: %s" % [moved])


func _quarrels() -> void:
	fresh(19.0, 28.0, 0)
	var s := add("shooter", 31.0, 28.0, 180)
	var h := add("brute", 26.5, 28.0, 180)
	h.def = h.def.duplicate()
	h.def["pain"] = 0.0
	h.speed = 0.0
	s.speed = 0.0
	var quarrel := false
	for i in 60 * 6:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
		quarrel = quarrel or h.foe == s
	check(quarrel and h.hp < 190.0, "a bolt in the back: the brute turns on the shooter")
	h.speed = 4.0
	h.foe = s
	h._foe_for = 20.0
	for i in 60 * 10:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
	check(not s.alive() or s.hp < 55.0, "and gets it: shooter hp %.0f" % s.hp)
	fresh(19.0, 28.0, 0)
	var far := add("shooter", 31.0, 28.0, 180)
	var near := add("shooter", 25.0, 28.0, 180)
	far.speed = 0.0
	near.speed = 0.0
	run(5.0)
	check(near.hp == 55.0 and not near.foe and not far.foe, "two shooters do not quarrel")


func visit_full(no: int) -> void:
	g.level_no = no
	g.begin()
	b = g.battle
	p = b.player


## A level by its number, empty of monsters.
func visit(no: int, x: float, z: float, degrees: float) -> void:
	g.level_no = no
	fresh(x, z, degrees)


func _ambush() -> void:
	visit(1, 42.4, 77.0, 0)
	var e := add("hunter", 49.6, 86.0, -90)
	var loud := add("hunter", 52.5, 86.0, -90)
	e.waits = true
	run(0.2)
	run(0.1, true)
	check(loud.awake() and not e.awake(), "an ambush does not come to the noise")
	p.pos = Vector3(49.6, 0, 79.0)
	run(0.5)
	check(e.awake(), "but to the sight of the player")
	g.level_no = 0


func _moths() -> void:
	visit(1, 33.6, 46.0, 0)
	var e := add("moth", 39.6, 46.0, 180)  # over the coolant
	check(e is Flyer, "the moth flies")
	run(0.1)
	check(e.position.y > b.level.floor_h[b.level.cell(39.6, 46.0)] + 1.0, "it hangs in the air even asleep: %.1f" % e.position.y)
	var high := 0.0
	var dives := 0
	var was := 0
	var low_hp := 100.0
	var out := 0
	for i in 60 * 12:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
		low_hp = minf(low_hp, p.hp)
		if e.state == Enemy.STRIKE and was != Enemy.STRIKE:
			dives += 1
		was = e.state
		high += e.position.y / (60.0 * 12.0)
		var c := b.level.cell(e.position.x, e.position.z)
		if b.level.region[c] < 0 or e.position.y < b.level.floor_h[c] - 0.01 or e.position.y + e.height > b.level.ceil_h[c] + 0.01:
			out += 1
	check(dives >= 3 and low_hp < 93.0, "it comes over and dives: %d times, a hit takes %.0f" % [dives, 100.0 - low_hp])
	check(high > 1.0 and out == 0, "between that it stays up: %.1f m, never in a wall" % high)
	# a step aside is enough
	var hits := 0
	var aside := 1.0
	dives = 0
	was = 0
	for i in 60 * 75:
		if e.state != Enemy.STRIKE:  # back to where there is room
			p.pos = Vector3(21.5, 0.0, 30.5)  # not from a corner or the acid
		var to := Vector2(e.position.x - p.pos.x, e.position.z - p.pos.z)
		p.angle = to.angle()
		p.hp = 100.0
		if e.state != Enemy.STRIKE:  # to the side where there is room, not into a corner
			var right := Vector2(-sin(p.angle), cos(p.angle)) * 2.0
			var room := func(by: Vector2) -> float: return b.level.slide(p.pos, by, Player.RADIUS, Player.TALL, 0.1).distance_to(p.pos)
			aside = 1.0 if room.call(right) >= room.call(-right) else -1.0
		g.tick(DT, Vector2(aside, 0) if e.state == Enemy.STRIKE else Vector2.ZERO, 0.0, false)
		hits += 1 if p.hp < 100.0 else 0
		if e.state == Enemy.STRIKE and was != Enemy.STRIKE:
			dives += 1
		was = e.state
	check(dives >= 5 and hits * 3 < dives, "who steps aside is mostly missed: %d hits in %d dives" % [hits, dives])
	e.hit(999.0)
	run(1.5)
	var floor_y := b.level.ground(e.position, e.radius, e.height, Enemy.STEP)  # or on the edge of a crate
	check(e.state == Enemy.DEAD and absf(e.position.y - floor_y) < 0.05, "shot down it lies on the floor")
	visit(3, 84.0, 36.0, 0)  # over the slag, onto the ring above
	e = add("moth", 98.0, 24.4, 180)
	e.wake()
	for i in 60 * 9:
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
	check(b.far(e.position) < 11.0, "it finds the way down from the ring: %.0f m away" % b.far(e.position))
	visit(0, 20.0, 28.0, 0)
	p.pos.y = 0.0
	e = add("moth", 24.0, 28.0, 180)
	e._placed = true
	e.position.y = 2.0
	_hold("shotgun")
	run(0.05, true)
	check(e.hp < 40.0, "a shot at the crosshair finds it in the air")


func _records() -> void:
	g.records = {}
	fresh(20.0, 28.0, 0)
	b.time = 200.0
	b.finished = true
	run(0.05)
	check(g.records.get("dock1") == 200 and g.hud.record == 0, "the first time is a record")
	fresh(20.0, 28.0, 0)
	b.time = 250.0
	b.finished = true
	run(0.05)
	check(g.records.get("dock1") == 200 and g.hud.record == 200, "a slower one is not")
	check(Hud.rank(1.0, 1.0, true) == "S" and Hud.rank(1.0, 0.5, true) == "A" and Hud.rank(0.2, 0.0, false) == "D", "the marks go from S to D")
	g.records = {}
	for id: String in ["view", "bright", "sharp", "shake"]:
		check(g.menu.values.has(id), "an option: " + id)
	g.menu.values["view"] = 1.3
	g._apply()
	check(g.camera.fov > 80.0, "a wide view: %.0f degrees" % g.camera.fov)
	g.menu.values["view"] = 1.0
	g._apply()


func _bursters() -> void:
	fresh(20.0, 28.0, 0)
	var e := add("burster", 27.0, 28.0, 180)
	var by := add("crawler", 28.0, 28.4, 180)
	by.speed = 0.0
	e.speed = 0.0
	e.hit(50.0)
	run(0.3)
	check(not e.alive() and not by.alive() and p.hp == 100.0, "shot from afar it takes along its neighbour, not the player")
	fresh(20.0, 28.0, 0)
	e = add("burster", 25.0, 28.0, 180)
	run(4.0)
	check(not e.alive() and p.hp < 80.0 and p.alive, "who waits for it is hurt, but lives: hp %.0f" % p.hp)
	fresh(20.0, 28.0, 0)
	e = add("burster", 25.0, 28.0, 180)
	for i in 60 * 5:
		g.tick(DT, Vector2(0, -1) if e.state == Enemy.WIND else Vector2.ZERO, 0.0, false)
	check(not e.alive() and p.hp > 75.0, "who steps back in time gets little: hp %.0f" % p.hp)


func _plateau() -> void:
	g.carry = {}
	visit(2, 48.5, 92.2, 90)
	check(b.level.sky_over(b.level.cell(46.0, 50.0)) and not b.level.sky_over(b.level.cell(5.0, 53.0)), "the sky is over the plateau, not over the cage")
	b.use()
	run(0.2)
	check("gate" in b.level.pressed, "the switch in the bunker")
	run(4.0)
	p.pos = Vector3(95.4, 0, 64.0)
	run(0.2)
	check(not b.reached.is_empty(), "the checkpoint after the gate")
	p.damage(9999.0)
	run(0.1)
	g._go_on()
	b = g.battle
	p = b.player
	run(4.0)
	check("gate" in b.level.pressed and b.level.is_open(Vector3(71.5, 2.0, 63.5)), "after death the gate is still open")
	g.carry = {}
	visit(2, 163.5, 14.6, -90)
	b.use()
	run(3.0)
	check(b.level.is_open(Vector3(121.5, 1.5, 57.0)), "the last switch opens the shaft")
	p.pos = Vector3(126.0, 0, 57.0)
	run(0.1)
	check(b.finished and b.level.after.size() == 2, "and there is the way out")
	visit(2, 40.0, 60.0, 0)
	for calm: bool in [true, false]:
		for e in b.enemies.duplicate():
			b.enemies.erase(e)
			e.free()
		var far := add("sniper", 40.0, 40.0, 90)
		far.wake()
		b.time = 1.0 if calm else 20.5
		p.pos = Vector3(43.0, 0, 60.0)
		p.hp = 100.0
		run(6.5)
		check((p.hp < 100.0) == calm, "a sniper hits who stands still%s: hp %.0f" % [" in the open" if calm else ", but not while the sand flies", p.hp])
	g.level_no = 0


func _arena() -> void:
	g.best = [0, 0, 0]
	g.menu.chosen.emit("arena")
	g.playing = false
	b = g.battle
	p = b.player
	check(b.waves != null and b.waves.gates.size() == 8 and b.enemies.is_empty(), "the arena is empty at first")
	run(3.5)
	check(b.waves.no == 1 and not b.enemies.is_empty(), "then the first wave comes")
	check(b.pickups.any(func(i: Pickup) -> bool: return i.id == "gun_shotgun"), "with a shotgun to take")
	for wave in 9:
		var most := 0
		for i in 60 * 90:
			p.hp = 100.0
			if i % 40 == 0:
				for e: Enemy in b.enemies.duplicate():
					if e.alive() and b.enemies.size() > 2:
						e.hit(9999.0)
						break
					elif e.alive():
						e.hit(9999.0)
			g.tick(DT, Vector2.ZERO, 0.0, false)
			p.vel = Vector2.ZERO
			most = maxi(most, b.enemies.filter(func(e: Enemy) -> bool: return e.alive()).size())
			if b.waves.rest > 0.0:
				break
		check(b.waves.rest > 0.0 and most <= Waves.MOST + 1, "wave %d is held, %d at once at most" % [b.waves.no, most])
		run(Waves.BREATH + 0.3)
	check(b.waves.budget(9) > b.waves.budget(1) * 3.0, "later waves are dearer: %.0f and %.0f" % [b.waves.budget(1), b.waves.budget(9)])
	check(b.enemies.size() < 60, "old bodies are cleared away: %d left" % b.enemies.size())
	p.hp = 1.0
	p.damage(9999.0)
	run(0.2)
	check(g.best[b.skill] == b.waves.no, "the record is written down: %s" % [g.best])
	g._go_on()
	check(g.battle.waves.no == 0 and g.battle.player.alive, "and it starts anew")
	g.to_menu()
	check(not g.arena and g.battle.waves == null, "the menu leads back to the levels")
	g.menu.close()


func _feats() -> void:
	g.arena = false
	g.level_no = 0
	DirAccess.remove_absolute(g.files + "feats.cfg")  # the one of this check
	g.feats.open(g.files + "feats.cfg")
	g.hud._praise.clear()
	fresh(20.0, 28.0, 0)
	add("crawler", 26.0, 28.0, 180).hit(99.0)
	run(0.1)
	check(g.feats.count("kills") == 1 and g.feats.count("kill_crawler") == 1 and g.feats.held() == 1, "the first kill is the first achievement")
	check(g.hud._praise.size() == 1, "and it is shown")
	b.pages.clear()
	_thing("terminal", 21.0, 28.0, "dock1")
	b.use()
	b.use()
	g.story.visible = false
	check(g.feats.count("pages") == 1, "a page counts once")
	b.streak = 6
	b.streak_for = 1.0
	run(0.1)
	check(g.feats.count("streak") == 6, "the best streak is kept")
	g.battle.finished = true
	run(0.1)
	check(g.feats.count("levels") == 1 and g.feats.count("unhurt") == 1, "a level without a scratch")
	var other := Feats.new()
	other.open(g.files + "feats.cfg")
	check(other.counts == g.feats.counts and other.held() == g.feats.held(), "all of it is in the file: %d held" % other.held())
	var f := FileAccess.open(g.files + "feats.cfg", FileAccess.WRITE)
	f.store_string("[all]\ncounts=[1, 2]\npages=5\n")
	f.close()
	other.open(g.files + "feats.cfg")
	check(other.counts.is_empty() and other.pages.is_empty(), "a broken file does no harm")
	var stats := Feats.all.map(func(a: Array) -> String: return a[0])
	check(stats.size() == 20 and stats.all(func(i: String) -> bool: return stats.count(i) == 1), "twenty achievements")
	fresh(20.0, 28.0, 0)
	g.menu.open("main")
	g.menu.chosen.emit("feats")
	check(g.feats_page.visible, "the menu shows them")
	g.feats_page.visible = false
	g.menu.close()


func _heat() -> void:
	fresh(20.0, 28.0, 0)
	run(0.05)
	check(b.heat() == 0.0, "no fight, no heat")
	add("crawler", 24.0, 28.0, 180).wake()
	run(0.05)
	var one := b.heat()
	for i in 4:
		add("brute", 24.0 + i, 26.0, 180).wake()
	run(0.05)
	check(one > 0.1 and one < 0.45 and b.heat() > 0.9, "one spider %.2f, four tanks more %.2f" % [one, b.heat()])


func _lord() -> void:
	g.level_no = g.LEVELS.find("hell")
	fresh(64.0, 30.0, 0)
	var e := b.add_enemy("lord", Vector3(80.0, 0.0, 33.0), 180) as Boss
	b.boss = e
	e.wake()
	p.powers["shield"] = 999.0
	var used := {}
	for i in 90:
		run(0.5)
		used[e._attack] = true
	check(used.has("fan") and used.has("gaze") and used.has("stamp"), "the one under the ice fights: %s" % [used.keys()])
	# its gaze burns who stands still, a pillar keeps it off
	p.powers["shield"] = 0.0
	for hidden: bool in [false, true]:
		e.position = Vector3(76.0, 0.0, 24.0)
		p.pos = Vector3(60.0 if hidden else 68.0, 0.0, 24.0)
		p.vel = Vector2.ZERO
		p.hp = 100.0
		p.armor = 0.0
		e._attack = "gaze"
		e._set_state(Enemy.WIND)
		e._t = 0.0
		var least := 100.0
		for i in 60:
			e.tick(0.05)
			least = minf(least, p.hp)
			p.hp = maxf(p.hp, 40.0)
			if e.state == Enemy.CHASE:
				break
		check((least < 100.0 - 20.0 * float(e.def["gentle"][1])) != hidden, "its gaze %s: %.0f health left" % ["stops at a pillar" if hidden else "burns", least])
	p.powers["shield"] = 999.0
	var sunk := func(trap: String) -> bool: return b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == trap and not m.door).all(func(m: Level.Mover) -> bool: return is_equal_approx(m.pos, m.far))
	e.hit(e.hp - e.full * 0.5)
	run(3.0)
	check(e.stage == 1 and sunk.call("boss_1") and not sunk.call("boss_2"), "hurt, it lets a part of the floor sink")
	e.hit(e.hp - e.full * 0.2)
	run(3.0)
	check(e.stage == 2 and sunk.call("boss_2"), "and then the corners")
	e.hit(9999.0)
	run(6.0)
	check(not e.alive() and b.enemies.all(func(o: Enemy) -> bool: return not o.alive() or not o.awake()), "with it everybody falls who was after the player")
	for c in b.level.region.size():
		if b.level.region[c] >= 0 and b.level.legend[b.level.kind[c]].has("exit"):
			p.pos = Vector3(c % b.level.w + 0.5, b.level.floor_h[c], c / b.level.w + 0.5)
	run(0.3)
	check(b.finished, "the way out is behind it")


## The two other arenas hold some waves, and what one earns there can be spent.
func _shop() -> void:
	for map in [1, 2]:
		g.menu.map = map
		g.menu.chosen.emit("arena")
		g.playing = false
		b = g.battle
		p = b.player
		check(g.arena_no == map and b.waves.gates.size() == 8, "the arena %s has its gates" % g.ARENA)
		for wave in 4:
			for i in 60 * 60:
				p.hp = 100.0
				if i % 30 == 0:
					for e: Enemy in b.enemies.duplicate():
						if e.alive():
							e.hit(9999.0)
							break
				g.tick(DT, Vector2.ZERO, 0.0, false)
				p.vel = Vector2.ZERO
				if b.waves.no > wave and b.waves.rest > 0.0:
					break
			check(b.waves.no == wave + 1 and b.waves.rest > 0.0, "wave %d is held there" % b.waves.no)
			if wave < 3:
				run(Waves.BREATH + 0.3)
		check(b.money > 100 and b.points == b.money, "that has earned %d" % b.money)
	var stand: Array = b.canisters.filter(func(c: Canister) -> bool: return c is Thing and (c as Thing).id == "shop")
	check(stand.size() == 1, "there is one shop")
	p.pos = stand[0].position + Vector3(0, 0, 1.0)
	p.angle = -PI / 2
	b.use()
	check(g.shop.visible, "between the waves it is open")
	b.money = 100
	check(not g.shop.buy("part") and b.money == 100, "what is too dear is not sold")
	p.hp = 100.0
	check(not g.shop.buy("medkit") and b.money == 100, "nor what nobody needs")
	p.hp = 40.0
	check(g.shop.buy("medkit") and b.money == 70, "a medkit costs 30")
	run(0.2)
	check(p.hp >= 75.0, "and heals at once: %.0f" % p.hp)
	b.money = 400
	var parts: int = b.arsenal.parts
	g.shop.buy("part")
	g.shop.buy("gun_rifle")
	run(0.2)
	check(b.arsenal.parts == parts + 1 and b.arsenal.has("rifle") and b.money == 140, "a part and a rifle")
	check(not g.shop.rows().any(func(r: Array) -> bool: return r[0] == "gun_rifle"), "what one has is not offered again")
	g.shop.buy("next")
	run(0.8)
	check(not g.shop.visible and b.waves.no == 5, "the next wave begins when one wants")
	b.use()
	check(not g.shop.visible, "and then it is closed")
	var points := b.points
	p.hp = 1.0
	p.powers.clear()
	p.damage(9999.0)
	run(0.2)
	check(g.scores[2][b.skill] >= points and g.bests[2][b.skill] == 5 and g.bests[1][b.skill] == 0, "each arena has its own record: %s, %s" % [g.bests, g.scores])
	g.menu.map = 0
	g.to_menu()
	g.menu.close()


func _boss() -> void:
	g.level_no = 3
	g.begin()
	b = g.battle
	p = b.player
	var w := b.boss
	check(w != null and not w.awake() and not g.hud._boss_shown(), "the warden waits below")
	for e: Enemy in b.enemies.duplicate():
		if e != w and e.position.y > -6.0:
			b.enemies.erase(e)
			e.queue_free()
	p.pos = Vector3(62.9, -6.5, 75.0)
	p.angle = PI / 2
	run(0.4)
	check(w.awake() and g.hud._boss_shown(), "it sees who comes in, its health is shown")
	var seen := {}
	var taken := {"claws": 0.0, "fan": 0.0, "stamp": 0.0, "charge": 0.0, "": 0.0}
	for i in 60 * 60:
		if i % 480 == 0:  # from time to time far from it: beside it the claws are all it needs
			p.pos = Vector3(62.9, -6.5, 75.0 if w.position.z > 82.0 else 90.0)
		elif i % 960 == 240:  # and sometimes within its reach, or by chance it throws from afar all the time
			p.pos = b.level.slide(w.position, Vector2(0.0, 2.6 if w.position.z < 88.0 else -2.6), Player.RADIUS, Player.TALL, 0.6)
		p.hp = 100.0
		g.tick(DT, Vector2.ZERO, 0.0, false)
		if w.state == Enemy.STRIKE:
			seen[w._attack] = true
		taken[w._attack] += 100.0 - p.hp
	seen.erase("rain")
	check(["claws", "fan", "stamp", "charge"].all(func(a: String) -> bool: return seen.has(a)), "it has four attacks: %s" % [seen.keys()])
	check(taken["claws"] > 20.0 and taken["fan"] > 10.0 and taken["stamp"] > 10.0, "and all of them hurt who stands still: %s" % [taken])
	# the wave: in the open, on a plate, behind a pillar
	var burnt: Array[float] = []
	for at: Array in [[62.5, 75.0], [50.9, 84.9], [70.9, 78.2]]:
		b._waves.clear()
		w._set_state(Enemy.PAIN)
		w.speed = 0.0
		w._rest = 99.0
		p.pos = Vector3(at[0], b.level.floor_h[b.level.cell(at[0], at[1])], at[1])
		p.vel = Vector2.ZERO
		p.armor = 0.0
		p.hp = 100.0
		w.position = Vector3(62.5, -6.5, 81.4) if at[0] != 70.9 else Vector3(71.0, -6.5, 84.0)
		b.shockwave(w.position, 26.0, 10.0)
		for i in 100:
			w._rest = 99.0
			g.tick(DT, Vector2.ZERO, 0.0, false)
		burnt.append(100.0 - p.hp)
	check(burnt[0] > 20.0 and burnt[1] == 0.0 and burnt[2] == 0.0, "a plate and a pillar keep the wave off: %s" % [burnt])
	w.speed = 3.6
	var doors := func(id: String) -> bool: return b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == id).all(
			func(m: Level.Mover) -> bool: return m.pos > m.far - 0.1)
	p.hp = 100.0
	w.hit(w.hp - w.full * 0.6)
	run(1.2)
	check(w.stage == 1 and doors.call("boss_1") and not doors.call("boss_2"), "at two thirds the first walls open")
	check(is_equal_approx(Hud.boss_share(w), w.hp / w.full), "its bar shows what is left: %.2f" % Hud.boss_share(w))
	p.hp = 100.0
	w.hit(w.hp - w.full * 0.3)
	run(1.2)
	check(w.stage == 2 and doors.call("boss_2") and not doors.call("boss_dead"), "at one third the rest")
	p.hp = 100.0
	p.alive = true
	w.hit(99999.0)
	check(w.visible and not w.burst, "the warden falls whole, whatever hits it")
	run(3.0)
	p.hp = 100.0
	p.alive = true
	check(w.state == Enemy.DEAD and doors.call("boss_dead") and not g.hud._boss_shown(), "it dies and the way out opens")
	check(b.enemies.all(func(e: Enemy) -> bool: return not e.awake()), "its helpers fall with it")
	p.pos = Vector3(62.9, -6.5, 99.0)
	p.angle = PI / 2
	run(1.5, false, Vector2(0, 1))
	check(b.finished, "and leads out")
	for hot: bool in [false, true]:  # the plates over the furnaces
		visit(3, 64.5, 32.0, 0)
		for e in b.enemies.duplicate():
			b.enemies.erase(e)
			e.free()
		var stands := add("brute", 50.0, 34.0, 0)
		b.time = 14.2 if hot else 1.0
		p.armor = 0.0
		p.hp = 100.0
		run(3.0)
		check((p.hp < 75.0) == hot and (stands.hp < stands.full) == hot, "a plate %s: the player has %.0f left, a tank %.0f" % ["burns while it glows" if hot else "is harmless while it is cold", p.hp, stands.hp])
	g.level_no = 0


func _skills() -> void:
	var n: Array[int] = []
	for i in 3:
		g.menu.values["skill"] = float(i)
		g.begin()
		n.append(g.battle.enemies.size())
	check(n[0] < n[1] and n[1] < n[2], "more monsters on each skill: %s" % [n])
	var hurt: Array[float] = []
	for i in 3:
		g.menu.values["skill"] = float(i)
		g.begin()
		g.battle.player.damage(20)
		hurt.append(100.0 - g.battle.player.hp)
	check(hurt[0] < hurt[1] and hurt[1] < hurt[2], "and harder blows: %s" % [hurt])
	g.menu.values["skill"] = 1.0


func _menu() -> void:
	g.to_menu()
	check(g.menu.page == "main" and not g.playing and not g.hud.visible, "the game starts in the menu")
	g.menu.open("skill")
	check(g.menu.back() and g.menu.page == "main" and not g.menu.back(), "escape goes one page back")
	g.menu.open("skill")
	g.menu.chosen.emit("play")
	check(g.playing and not g.menu.visible and g.hud.visible, "a skill starts the game")
	g.hud.tick(0.1)
	check(g.hud._slots_for <= 0.0, "the numbers of the weapons are hidden")
	g.battle.arsenal.take_weapon("rifle")
	g.battle.arsenal.hold("rifle")
	g.hud.tick(0.1)
	g.hud.tick(1.8)
	var still: bool = g.hud._slots_for > 0.0
	g.hud.tick(0.3)
	check(still and g.hud._slots_for <= 0.0, "a change of weapon shows them for 2 seconds")
	_check_hands()
	g.stop()
	check(not g.playing and g.menu.page == "pause", "escape pauses")
	g.menu.back()
	check(g.playing, "and once more goes on")
	g.playing = false
	var m: Music = g.music
	m.follow(true, 2.0)
	var loud := m.fight()
	check(m.song.stream == null or m.song.playing, "a song breaks in with the fight, if there is one")
	m.follow(false, 9.0)
	m.follow(false, 9.0)
	check(loud > 0.9 and m.fight() < 0.01 and not m.song.playing, "the music follows the fight")
	m.follow(true, 0.1, 0.2)
	var dull := m._dull.cutoff_hz
	m.follow(true, 2.0, 1.0)
	check(dull < 6000.0 and m._dull.cutoff_hz > 19000.0, "weak in a small fight (%.0f Hz), all of it in a big one (%.0f Hz)" % [dull, m._dull.cutoff_hz])
	m.follow(false, 9.0)
	m.follow(false, 9.0)
	var kinds: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json"))
	for id: String in kinds:
		var throat: String = kinds[id]["voice"]
		for what: String in ["wake", "attack", "pain", "death"]:
			check(g.sounds._take("%s_%s" % [throat, what]) != null, "%s has a voice: %s_%s" % [id, throat, what])
	if m.song.stream:
		m._at = 5.0
		var on := m._next_phrase()
		m._at = m.song.stream.get_length() - 1.0
		check(is_equal_approx(on, 2.0 * m._phrase) and m._next_phrase() < 30.0, "a song goes on with a whole phrase")
	var takes := range(12).map(func(_i: int) -> AudioStream: return g.sounds._take("pistol"))
	var same := range(1, 12).filter(func(i: int) -> bool: return takes[i] == takes[i - 1]).size()
	check(same == (0 if g.sounds._takes["pistol"].size() > 1 else 11), "never the same take of a shot twice in a row")
	check(m.playing and m.stream.get_sync_stream(0).loop_end > 1400000, "and plays in a loop")


## Every floor has its step and every level its air; wind only under the sky, an echo only between walls.
func _air() -> void:
	_heard()
	var a: Air = g.air
	for i: int in g.LEVELS.size() + 1:
		g.arena = i == g.LEVELS.size()
		g.level_no = mini(i, g.LEVELS.size() - 1)
		g.begin()
		var l: Level = g.battle.level
		var steps := {}
		for c in l.w * l.h:
			if l.region[c] >= 0:
				steps[a.step(Vector3(c % l.w + 0.5, l.floor_h[c], c / l.w + 0.5))] = true
		for id: String in steps.keys() + Air.FAR[l.music]:
			check(not g.sounds._take(id) == null, "%s: %s can be heard" % [l.title, id])
		check(steps.size() > 1 and a._bed.stream != null and a._boil.stream != null, "%s has steps %s and its air" % [l.title, steps.keys()])
	g.arena = false
	visit(0, 20.0, 23.6, 0)
	a.follow(true, p.pos, 0.0, 9.0)
	check(a._bed.playing and a._boil.playing and not a._wind.playing and g.sounds.echo.wet > 0.1, "the hall hums and echoes, its acid boils")
	var loud := a._bed.volume_db
	a.follow(true, p.pos, 1.0, 9.0)
	check(a._bed.volume_db < loud - 3.0, "and gives way to the music of a fight")
	visit(2, 48.0, 60.0, 0)
	a.follow(true, p.pos, 0.0, 9.0)
	check(a._wind.playing and not a._bed.playing and g.sounds.echo.wet < 0.01, "wind under the sky, no echo")
	a.follow(false, p.pos, 0.0, 9.0)
	check(not a._wind.playing and not a._boil.playing, "a menu is quiet")
	g.level_no = 0


func _data(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % file))


## Every sound the scripts and the data ask for exists.
func _heard() -> void:
	var ask := RegEx.create_from_string("(?:play|noise)\\(\"([a-z_]+)\"[,)]")
	var ids := {}
	var dirs: Array[String] = ["res://scripts/game", "res://scripts/world", "res://scripts/ui"]
	for dir in dirs:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".gd"):
				for m in ask.search_all(FileAccess.get_file_as_string(dir + "/" + f)):
					ids[m.get_string(1)] = true
	for list: Array in Air.FAR.values():
		for id: String in list:
			ids[id] = true
	for id: String in Air.STEPS.values() + ["heal", "ammo", "armor", "arm", "key", "pickup"] + _data("weapons").keys():
		ids[id] = true
	for e: Dictionary in _data("enemies").values():
		for what: String in ["wake", "attack", "pain", "death"]:
			ids["%s_%s" % [e["voice"], what]] = true
	var dumb := ids.keys().filter(func(id: String) -> bool: return g.sounds._take(id) == null)
	check(dumb.is_empty(), "%d sounds are there, none is missing %s" % [ids.size(), dumb])
	for id: String in Air.BEDS.values() + Air.LIQUIDS.values() + ["wind"]:
		check(ResourceLoader.exists("res://assets/free/air_%s.wav" % id), "it hums: " + id)


func _switches() -> void:
	visit(1, 46.5, 14.6, -90)
	var bridge: Level.Mover = b.level.movers.filter(func(m: Level.Mover) -> bool: return m.trap == "bridge" and not m.door)[0]
	p.pos = Vector3(47.4, -2.1, 52.0)
	run(1.5)
	check(bridge.pos == bridge.home, "the bridge does not rise by itself")
	p.pos = Vector3(46.5, 3, 13.4)
	p.hp = 100.0
	b.use()
	run(2.0)
	check("bridge" in b.level.pressed and absf(bridge.pos - bridge.far) < 0.01, "the switch raises it: %.2f" % bridge.pos)
	b.use()
	check(b.level.pressed.size() == 1, "a switch works once")
	p.pos = Vector3(38.0, -1.8, 52.0)
	p.vel = Vector2.ZERO
	p.armor = 0.0
	run(2.0, false, Vector2(0, 1))
	check(p.hp < 62.0 and p.hp > 25.0 and p.alive and 52.0 - p.pos.z < 8.5, "the coolant bites and holds: hp %.0f after %.1f m" % [p.hp, 52.0 - p.pos.z])
	p.hp = 100.0
	p.pos = Vector3(47.4, 0, 55.6)
	p.vel = Vector2.ZERO
	run(1.5, false, Vector2(0, 1))
	check("red" in b.arsenal.keys or p.pos.z < 48.5, "one can walk over to the island: z %.1f" % p.pos.z)
	g.level_no = 0


## The next level keeps what one had; the menu goes on from there.
func _checkpoint() -> void:
	b = g.battle
	p = b.player
	var all := b.enemies.size()
	for i in 5:
		b.enemies[i].hit(9999.0)
	for i in b.pickups.duplicate():
		if i.id == "key_red":
			p.pos = i.position
	run(0.3)
	check("red" in b.arsenal.keys, "the red card is taken")
	b.arsenal.ammo["bullets"] = 155
	p.armor = 33.0
	p.hp = 80.0
	p.pos = Vector3(63.0, -6.5, 74.6)
	run(0.1)
	check(not b.reached.is_empty(), "the hall of the warden is a checkpoint")
	var fallen := b.kills  # a burster among them may take a neighbour along
	var left := b.pickups.size()
	var known: int = b.reached["seen"].count(1)
	b.arsenal.ammo["bullets"] = 1
	b.boss.hit(500.0)
	p.damage(9999.0)
	run(0.1)
	g._go_on()
	b = g.battle
	p = b.player
	check(p.pos.distance_to(Vector3(63.0, -6.5, 75.4)) < 0.2 and p.hp >= 50.0 and p.armor > 0.0 and b.arsenal.ammo["bullets"] == 155, "after death it goes on there: health %.0f, armour %.0f" % [p.hp, p.armor])
	check(known > 20 and b.level.seen.count(1) >= known, "the map is remembered: %d cells" % known)
	check(b.boss.hp == b.boss.full and b.kills == fallen and fallen >= 5 and b.enemies.size() == all and b.enemies.filter(func(e: Enemy) -> bool: return e.alive() or e.lurks != "").size() == all - fallen, "the warden is whole again, the dead stay dead: %d of %d, there are %d of %d, alive %d" % [b.kills, fallen, b.enemies.size(), all, b.enemies.filter(func(e: Enemy) -> bool: return e.alive()).size()])
	check("red" in b.arsenal.keys and b.pickups.size() == left and b.pickups.all(func(i: Pickup) -> bool: return i.id != "key_red"), "the card and the rest as they were")
	run(0.5)
	g.to_menu()
	check(g.menu.saved == 4, "the menu offers level 4")
	g.menu.chosen.emit("continue")
	g.playing = false
	check(g.battle.player.pos.z > 40.0 and g.battle.kills == fallen, "and goes on at the checkpoint from the file")
	g.menu.chosen.emit("restart")
	g.playing = false
	check(g.battle.player.pos.z < 40.0 and g.battle.kills == 0 and g.battle.arsenal.keys.is_empty() and g.battle.arsenal.ammo["bullets"] == 77, "starting over means the whole level")


func _hold(id: String) -> void:
	b.arsenal.take_weapon(id)
	b.arsenal.hold(id)
	b.arsenal.ammo[b.arsenal.current.ammo] = 10


## The flamethrower: reaches a few metres, sets alight, the light ones run, a shield stops it, the fire jumps over.
func _fire() -> void:
	fresh(20.0, 28.0, 0)
	_hold("burner")
	var e := add("shooter", 24.5, 28.0, 180)
	var off := add("shooter", 33.0, 28.0, 180)
	for one: Enemy in [e, off]:
		one.hp = 1000.0
	run(0.5, true)
	check(e.burning > 0.0 and off.hp == 1000.0, "fire reaches 4 m, not 13")
	var ways: Array[float] = []
	var was := e.position
	var ran := 0.0
	for i in 10:
		run(0.1)
		ran += was.distance_to(e.position)  # its way: it runs in curves
		was = e.position
		p.hp = 100.0
	ways.append(ran)
	for again in 2:  # who is hit in the middle of a blow or in pain starts late: one of three may
		fresh(20.0, 28.0, 0)
		_hold("burner")
		e = add("shooter", 24.5, 28.0, 180)
		e.hp = 1000.0
		run(0.5, true)
		was = e.position
		ran = 0.0
		for i in 10:
			run(0.1)
			ran += was.distance_to(e.position)
			was = e.position
			p.hp = 100.0
		ways.append(ran)
	check(ways.filter(func(q: float) -> bool: return q > 1.8).size() >= 2, "in flames it runs about: %s m" % [ways])
	var had := e.hp
	run(1.5)
	check(e.hp < had - 8.0, "and burns on: %.0f" % (had - e.hp))
	run(6.0)
	check(e.burning <= 0.0, "until it is out")
	fresh(20.0, 28.0, 0)
	_hold("burner")
	var w := add("warder", 23.5, 28.0, 180)
	w.wake()
	w.state = Enemy.CHASE
	run(0.25, true)
	check(w.hp == w.full and w.burning <= 0.0, "a shield stops the fire")
	fresh(20.0, 28.0, 0)
	var one := add("brute", 26.0, 28.0, 180)
	var by := add("brute", 26.9, 28.0, 180)
	one.hp = 5000.0
	by.hp = 5000.0
	one.speed = 0.0
	by.speed = 0.0
	one.kindle(20.0)
	var both := false
	for i in 60:
		run(0.1)
		p.hp = 100.0
		p.pos = Vector3(12.0, 0.0, 28.0)
		both = both or by.burning > 0.0
	check(both, "it jumps over to whoever stands close")
	fresh(20.0, 28.0, 0)
	_hold("burner")
	b.arsenal.ammo["fuel"] = 40
	b.second = true
	run(0.1)
	b.second = false
	run(2.0)
	check(b._fires.size() >= 5, "the second way leaves a pool of fire: %d" % b._fires.size())
	run(9.0)
	check(b._fires.is_empty() and b.flames.count() == 0, "it burns out")


func _launcher() -> void:
	g.level_no = 0
	for far: float in [3.5, 7.0, 13.0]:  # the arc ends where the crosshair points
		fresh(20.0, 28.0, 0)
		_hold("launcher")
		var e := add("brute", 20.0 + far, 28.0, 180)
		e.speed = 0.0
		run(0.04, true)
		run(1.5)
		check(e.hp < 130.0, "a charge finds a brute at %.1f m: hp %.0f of 190" % [far, e.hp])
	fresh(20.0, 30.0, 0)
	for c in b.canisters:
		c.queue_free()
	b.canisters.clear()
	_hold("launcher")
	var crowd: Array[Enemy] = []
	for z: float in [28.8, 30.0, 31.2]:
		crowd.append(add("shooter", 27.0, z, 180))
	run(0.04, true)
	run(1.5)
	check(crowd.all(func(e: Enemy) -> bool: return e.hp < 55.0), "one charge hurts all three who stand together: %s" % [crowd.map(func(e: Enemy) -> String: return "%.0f at %s" % [e.hp, e.position])])
	fresh(20.0, 28.0, 180)  # a wall two metres away
	_hold("launcher")
	p.pos.x = 19.4
	run(0.04, true)
	run(0.2)
	check(b._charges.size() == 1 and p.hp == 100.0, "a wall throws it back: %d, %.0f" % [b._charges.size(), p.hp])
	run(2.0)
	check(b._charges.is_empty(), "and a moment later it blows up by itself")
	fresh(20.0, 28.0, 0)
	_hold("launcher")
	add("brute", 21.6, 28.0, 180)
	run(0.04, true)
	run(0.3)
	check(p.hp < 70.0 and p.alive, "point-blank it hurts the one who fired too: hp %.0f" % p.hp)
	var out := 0
	seed(8)
	for i in 60:
		p.angle = randf() * TAU
		p.hp = 100.0
		b.arsenal.ammo["grenades"] = 5
		b.arsenal.current._since = 9.0
		b._shoot(b.arsenal.current)
		for j in 12:
			g.tick(DT, Vector2(0, 1), 0.0, false)
			for c: Array in b._charges:
				var at: Vector3 = c[0].position
				var r := b.level.region_at(at)
				out += 1 if r == null or at.y < b.level.floor_h[b.level.cell(at.x, at.z)] - 0.01 else 0
	check(out == 0, "60 charges thrown about never leave the rooms: %d" % out)


func _aim() -> void:
	g.level_no = 0
	fresh(20.0, 28.0, 0)
	b.free_aim = true
	_hold("rifle")
	var hits := []
	for pitch: float in [0.0, 0.5, -0.5]:  # one standing 8 m ahead
		var e := add("shooter", 28.0, 28.0, 180)
		e.speed = 0.0
		p.pitch = pitch
		b.arsenal.current._since = 9.0
		g.tick(DT, Vector2.ZERO, 0.0, true)
		hits.append(e.hp < 55.0)
		b.enemies.erase(e)
		e.queue_free()
	check(hits == [true, false, false], "with the mouse a shot goes where it looks, ahead, above, below: %s" % [hits])
	var cam: Camera3D = g.camera
	var look := -cam.global_transform.basis.z
	check(look.angle_to(p.view() * Vector3(0, 0, -1)) < 0.02 and absf(look.y - sin(-0.5)) < 0.02, "the camera looks where the shots go")
	g.tick(DT, Vector2.ZERO, 0.0, false, false, 9.0)
	check(is_equal_approx(p.pitch, Player.LOOK), "and no further up than %.2f" % Player.LOOK)
	var m := add("moth", 25.0, 28.0, 180)  # one high above, 5 m ahead
	m.speed = 0.0
	m.position.y = 3.2
	p.pitch = atan2(m.position.y + m.height * 0.5 - p.eye().y, 5.0)
	b.arsenal.current._since = 9.0
	g.tick(DT, Vector2.ZERO, 0.0, true)
	check(m.hp < 40.0, "a moth above is hit when the crosshair is on it: hp %.0f" % m.hp)
	_hold("launcher")
	p.pitch = 0.0
	run(0.04, true)
	run(0.3)
	var c: Billboard = b._charges[0][0] if not b._charges.is_empty() else null
	check(c != null and c.position.x > 23.0 and c.position.y > p.pos.y + 0.8, "a charge flies ahead in an arc: %s" % [c.position if c else null])
	b.free_aim = false


func _map() -> void:
	g.level_no = 0
	g.begin()
	b = g.battle
	p = b.player
	run(1.0)
	var l := b.level
	var first := l.seen.count(1)
	check(first > 8 and first < 200, "the map begins with the first room: %d cells" % first)
	check(l.seen[l.cell(25.0, 30.0)] == 0, "the hall behind the door is not on it")
	p.pos = Vector3(20.5, 0.0, 22.5)
	for i in 120:
		g.tick(DT, Vector2.ZERO, 0.05, false)
	check(l.seen.count(1) > first + 250, "one look round the hall adds it: %d cells" % l.seen.count(1))
	var shut := 0
	for m in l.movers:
		if m.door and (m.secret or m.trap != ""):
			for c in l.regions[m.region].cells:
				l.seen[c] = 1
				shut += 0 if Automap.hidden(l, c) else 1
	check(shut == 0, "secret doors and traps stay hidden on it until they open")
	g.playing = true
	g._open_map()
	var was := b.time
	g._process(0.1)
	check(g.map.visible and b.time == was, "the game waits while the map is open")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_TAB
	key.pressed = true
	g._input(key)
	check(not g.map.visible, "any key closes it")
	g._input(key)
	check(g.map.visible, "Tab opens it")
	g.map.visible = false
	g.playing = false


func _campaign() -> void:
	DirAccess.remove_absolute(g.files + "save.cfg")
	g.to_menu()
	check(g.menu.saved == 0, "nothing to continue yet")
	g.menu.values["skill"] = 2.0
	g.menu.chosen.emit("play")
	g.playing = false
	b = g.battle
	p = b.player
	b.arsenal.take_weapon("rifle")
	b.arsenal.ammo["bullets"] = 77
	b.arsenal.keys.append("red")
	p.hp = 30.0
	p.armor = 42.0
	p.pos = Vector3(38.5, -1.5, 99.0)
	run(0.1)
	check(b.finished, "the first level is done")
	g._go_on()
	b = g.battle
	p = b.player
	check(g.level_no == 1 and b.arsenal.has("rifle") and b.arsenal.ammo["bullets"] == 77 and b.arsenal.keys.is_empty(), "the second begins with the same weapons, without the cards")
	check(p.hp == 50.0 and p.armor == 42.0 and g.music.title == "lab", "health %.0f, armour %.0f, other music" % [p.hp, p.armor])
	b.arsenal.ammo["bullets"] = 1
	p.damage(999.0)
	run(0.1)
	g._go_on()
	check(g.level_no == 1 and g.battle.arsenal.ammo["bullets"] == 77, "after death the level starts again with the same")
	g.menu.values["skill"] = 0.0
	g.to_menu()
	check(g.level_no == 0 and g.menu.saved == 2, "the menu offers level 2")
	g.menu.chosen.emit("continue")
	g.playing = false
	check(g.level_no == 1 and g.battle.skill == 2 and g.battle.arsenal.ammo["bullets"] == 77, "and goes on there, with the skill of that run")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 2 and g.music.title == "plateau", "then the third")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 3 and g.battle.boss != null, "then the fourth")
	_checkpoint()
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 4 and g.battle.boss != null and g.battle.boss.id == "bishop", "then the fifth")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 5 and g.music.title == "ice", "then the sixth")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 6 and g.battle.boss != null and g.battle.boss.id == "lord", "then the seventh")
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.menu.page == "main" and g.menu.saved == 0 and g.level_no == 0, "after the last one back to the menu, nothing left to continue")
	check(g.menu.plus == 1, "but a new game+ is open")
	g.menu.chosen.emit("plus")
	g.playing = false
	check(g.level_no == 0 and g.battle.plus == 1 and g.battle.arsenal.has("rifle") and g.battle.arsenal.ammo["bullets"] >= 140, "it begins with the weapons one had")
	var hard: Battle = g.battle
	var at_first := hard.enemies.map(func(e: Enemy) -> Array: return [e.id, e.position, e.elite])
	check(hard.enemies.all(func(e: Enemy) -> bool: return e.full > float(Enemy._all[e.id]["hp"])), "all of them take more")
	g.begin()
	check(at_first == g.battle.enemies.map(func(e: Enemy) -> Array: return [e.id, e.position, e.elite]), "and stand at the same places when one tries again")
	var mild: Battle = Battle.new("res://data/levels/dock.json", g._world, g.sounds, g.battle.skill, {})
	var moved := 0
	for i in mini(mild.enemies.size(), at_first.size()):
		moved += 1 if mild.enemies[i].position != at_first[i][1] or mild.enemies[i].id != at_first[i][0] else 0
	check(moved > 25, "%d of %d are not where they were in the first game" % [moved, at_first.size()])
	mild.free_nodes()
	g.battle.finished = true
	run(0.1)
	g._go_on()
	check(g.level_no == 1 and g.battle.plus == 1, "the next level knows of it too")
	g.to_menu()
	check(g.battle.plus == 0 and g.menu.saved == 2, "and the menu goes on there")
	DirAccess.remove_absolute(g.files + "plus.cfg")
	g.menu.close()
	var old := ConfigFile.new()
	old.set_value("run", "level", 2)
	old.set_value("run", "carry", {})
	old.save(g.files + "save.cfg")
	check(g._saved().get("level") == 3, "a save from before the plateau still leads to the core")
	var f := FileAccess.open(g.files + "save.cfg", FileAccess.WRITE)
	f.store_string("[run]\nlevel=99\ncarry=5\n")
	f.close()
	check(g._saved().is_empty(), "a broken save is not offered")
	DirAccess.remove_absolute(g.files + "save.cfg")
	g.menu.values["skill"] = 1.0


func _end() -> void:
	fresh(25.5, 45.0, 90)
	run(1.5, false, Vector2(0, 1))
	check(b.finished, "the pad ends the level")
	fresh(5.0, 26.0, 0)
	p.damage(500)
	run(1.0, true)
	check(not p.alive and g.over(), "no health, no life")
	g.begin()
	check(g.battle.player.alive and g.battle.enemies.size() > 25, "a new start: %d monsters" % g.battle.enemies.size())


func _finger(t: TouchPad, i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = at
	e.pressed = down
	t.handle(e)


func _drag(t: TouchPad, i: int, at: Vector2, by: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = at
	e.relative = by
	t.handle(e)


## Two thumbs at once: walk ahead, turn and fire.
func _touch() -> void:
	var t: TouchPad = g.touch
	t.size = Vector2(844, 390)
	var u := t.unit()
	_finger(t, 0, Vector2(120, 250), true)
	_drag(t, 0, Vector2(120, 250 - u * 14), Vector2(0, -u * 14))
	check(t.stick.is_equal_approx(Vector2(0, 1)), "the left thumb walks ahead")
	_finger(t, 1, t._fire_at(), true)
	_drag(t, 1, t._fire_at() + Vector2(30, 0), Vector2(30, 0))
	check(t.firing and t.take_turn() > 0.1, "the right thumb fires and turns at once")
	_finger(t, 1, t._fire_at(), false)
	_finger(t, 0, Vector2.ZERO, false)
	check(not t.firing and t.stick == Vector2.ZERO, "letting go stops both")
	_finger(t, 2, t._use_at(), true)
	_finger(t, 3, t._swap_at(), true)
	check(t.take_use() and not t.take_use() and t.take_swap() and not t.take_swap(), "the small buttons work once a tap")
	for s: Vector2 in [Vector2(844, 390), Vector2(390, 844), Vector2(1024, 768)]:
		t.size = s
		u = t.unit()
		var rings := [[t._fire_at(), 14.0], [t._use_at(), 9.0], [t._swap_at(), 8.0], [t._pause_at(), 4.0], [t._home_at(), 14.0]]
		var fit := true
		for i in rings.size():
			var at: Vector2 = rings[i][0]
			var r: float = rings[i][1] * u
			fit = fit and Rect2(Vector2.ZERO, s).encloses(Rect2(at - Vector2(r, r), Vector2(r, r) * 2))
			for j in i:
				fit = fit and at.distance_to(rings[j][0]) > r + float(rings[j][1]) * u
		check(fit, "the buttons fit %s and do not overlap" % s)


## The pictures of the weapons in hand were made with the camera of the config, and keep off the crosshair.
func _check_hands() -> void:
	var gun := Config.of("gun")
	var rows := float(gun["rows"])
	var part: Array = gun["canvas"]
	var reach := float(Config.of("crosshair")["gap"]) + float(Config.of("crosshair")["arm"]) + 2.0  # of the crosshair, larger than it is in these pixels
	for id: String in g.hud._points:
		var m: Array = g.hud._points[id]["muzzle"]
		var wanted: Array = gun["own"].get(id, gun)["muzzle"]
		var place := Vector2((float(wanted[0]) - 0.5) * rows * 16.0 / 9.0, (float(wanted[1]) - 0.5) * rows)
		check(Vector2(m[0], m[1]).distance_to(place) < 0.2, "%s: its muzzle is where the config wants it" % id)
		var img: Image = load("res://assets/weapons/%s.png" % id).get_image()
		var w := Weapon.make(id)
		check(img.get_width() == int(part[2]) * (w.frames() + 1) and img.get_height() == int(part[3]), "%s: a frame for every time, and the light of the flash" % id)
		var near := INF
		for y in img.get_height():
			for x in img.get_width():
				if img.get_pixel(x, y).a > 0.5:
					near = minf(near, Vector2(x % int(part[2]) + int(part[0]), y + int(part[1])).length())
		check(near > reach + 22.4 + 4.0, "%s keeps off the crosshair, %d pixels, even when the view turns" % [id, near])
		check(float(w.times[0]) >= 0.04 and float(w.times[0]) <= 0.05, "%s: the flash burns 40 to 50 ms" % id)
		if w.case != "":
			var out := Vector3(w.case_from[0], w.case_from[1], w.case_from[2])
			check(out.length() > 0.7 and out.y < -0.5, "%s: the case that falls in the level starts out of sight" % id)
	var small := Weapon.make("pistol")
	var down := 0.0
	for i in small.times.size():
		down += float(small.times[i])
	check(is_equal_approx(down, 0.12) and is_equal_approx(float(Config.of("arms")["recoil"]["pistol"][1]), 0.12), "the pistol is back after %.3f s" % down)
	small.fire()
	small.tick(small.case_at + 0.001)
	check(small.frame() == 2, "its case flies out when the slide is back")
	var held: Weapon = g.battle.arsenal.current
	g.arms._fly(0.01, held)
	g.arms._flying.clear()
	held.fire()
	g.arms._fly(0.016, held)
	check(g.arms._flying.size() == 1 and g.arms._flying[0][4] == held.case, "a shot throws out one case")
	var from: Vector2 = g.arms._flying[0][0]
	for i in 12:
		held.tick(0.016)
		g.arms._fly(0.016, held)
	check(g.arms._flying.size() == 1 and g.arms._flying[0][0].x > from.x + 20.0 and g.arms._flying[0][0].y < from.y - 20.0, "it flies to the right and up")
	g.battle.arsenal.hold("pistol")
	g.arms._fly(0.016, g.battle.arsenal.current)
	g.battle.arsenal.hold("rifle")
	g.arms._flying.clear()
	g.arms._fly(0.016, g.battle.arsenal.current)
	check(g.arms._flying.is_empty(), "a change of weapon throws out none")
	_check_arms()
	_check_pump()
	_check_lowering()


## The weapons lit by the room: a picture for every pose, its muzzle where the config wants it, off the crosshair.
func _check_arms() -> void:
	var own := Config.of("arms")
	var rows := float(own["rows"])
	for id: String in own["weapons"]:
		var spot: Dictionary = g.arms._points[id]
		var part: Array = spot["canvas"]
		var wanted: Array = own["own"].get(id, own)["muzzle"]
		var place := Vector2((float(wanted[0]) - 0.5) * rows * 16.0 / 9.0, (float(wanted[1]) - 0.5) * rows)
		var moved: Array = own["own"].get(id, {}).get("shift", [0, 0])
		place += Vector2(moved[0], moved[1])
		check(Vector2(spot["muzzle"][0], spot["muzzle"][1]).distance_to(place) < 0.2, "%s in the room: its muzzle is where the config wants it" % id)
		var img: Image = load("res://assets/arms/%s.png" % id).get_image()
		var w := Weapon.make(id)
		var fine := img.get_height() / int(part[3])  # pixels of the picture to one of the rows
		check(img.get_width() >= int(part[2]) * fine * w.frames() and img.get_width() % (int(part[2]) * fine) == 0 and img.get_height() == int(part[3]) * fine, "%s in the room: a picture for every pose" % id)
		check(own["flash"]["size"].has(id) and own["recoil"].has(id) and (w.case == "" or own["case"]["size"].has(w.case)), "%s in the room: its flash, recoil and case" % id)
		var near := INF
		for y in img.get_height():
			for x in img.get_width():
				if img.get_pixel(x, y).a > 0.5:
					near = minf(near, Vector2(x % (int(part[2]) * fine) / float(fine) + int(part[0]), y / float(fine) + int(part[1])).length())
		check(near > 60.0, "%s in the room keeps off the crosshair, %d pixels" % [id, near])


## For the cutter the weapon goes down in 80 ms, before the disc bites, and it comes back afterwards.
func _check_lowering() -> void:
	var a := Arsenal.new()
	a.away = true
	for i in 7:
		a.tick(0.01)
	check(a.lowered() < 1.0, "the weapon is still on its way down after 70 ms")
	a.tick(0.0101)
	check(a.lowered() > 0.999 and float(Config.of("saw")["lower"]) < float(Config.of("saw")["bites"]), "the weapon is down 80 ms after the blow began, before the disc bites")
	a.away = false
	for i in 9:
		a.tick(0.01)
	check(a.lowered() == 0.0, "the weapon is back in hand after the cutter")


## The shotgun: the hand pulls the pump back, the shell flies out then and not before.
func _check_pump() -> void:
	var a: Arsenal = g.battle.arsenal
	a.take_weapon("shotgun")
	a.hold("shotgun")
	var w := a.current
	g.arms._flying.clear()
	w.fire()
	var seen: Array[int] = []
	var out := -1.0
	var most := 0
	for i in 60:
		g.arms._fly(0.01, w)
		if out < 0.0 and not g.arms._flying.is_empty():
			out = w.since()
		most = maxi(most, g.arms._flying.size())
		if seen.is_empty() or seen[-1] != w.frame():
			seen.append(w.frame())
		a.tick(0.01)
	var whole: Array[int] = [1, 0, 2, 3, 4, 5, 4, 3, 2, 0]
	check(seen == whole, "the pump goes back and forward: %s" % [seen])
	check(most == 1 and absf(out - w.case_at) < 0.011, "one shell flies out, %.2f s after the shot" % out)
	check(w.pause > 0.05 + w.times.reduce(func(sum: float, t: float) -> float: return sum + t, 0.0), "the pump is closed before the next shot")
	a.select("rifle")
	var down := 0.0
	while a.current == w and down < 1.0:
		a.tick(0.001)
		down += 0.001
	var up := 0.0
	while a.lowered() > 0.0 and up < 1.0:
		a.tick(0.001)
		up += 0.001
	check(absf(down - 0.15) < 0.003 and absf(up - 0.15) < 0.003, "a weapon goes down and the next comes up in %.3f and %.3f s" % [down, up])


## The dispatcher, the loudspeakers and the tapes.
func _voices() -> void:
	var v: Voices = g.voices
	for id: String in Voices.all["lines"]:
		var one: Dictionary = Voices.all["lines"][id]
		var at := -1.0
		var fine: bool = Voices.all["kinds"].has(one["kind"])
		for part: Array in one["says"]:
			fine = fine and float(part[0]) > at and float(part[0]) < float(one["long"]) and part[1] != ""
			at = part[0]
		check(fine, "%s: its words come one after the other" % id)
		var path := "res://assets/own/voice/%s.ogg" % id
		if ResourceLoader.exists(path):
			check(absf((load(path) as AudioStream).get_length() - float(one["long"])) < 0.2, "%s: as long as the recording" % id)
	var lie := []
	for i in g.LEVELS.size():
		g.level_no = i
		g.begin()
		for one: Dictionary in Voices.all["levels"].get(g.LEVELS[i], []):
			check(Voices.all["lines"].has(one["say"]), "%s: %s is known" % [g.LEVELS[i], one["say"]])
			if one.has("pressed"):
				check(g.battle.level.legend.any(func(q: Dictionary) -> bool: return q.has("switch") and q["switch"]["id"] == one["pressed"]) or g.battle.level.things.any(func(t: Array) -> bool: return one["pressed"] in t), "and there is the lever %s" % one["pressed"])
		for t: Array in g.battle.level.things:
			if t[0] == "recorder":
				lie.append(t[3])
			elif str(t[0]).begins_with("tape_"):
				lie.append(t[0])
	lie.sort()
	var all := Voices.tape_ids()
	all.sort()
	var once := func(list: Array) -> bool: return list.all(func(id: String) -> bool: return list.count(id) == 1)
	check(all.all(func(id: String) -> bool: return id in lie) and once.call(lie), "every tape lies in a level, once: %s" % [lie])
	for one: Dictionary in Voices.all["levels"]["lab"]:
		check(Voices.all["lines"].has(one["say"]) and (not one.has("heard") or one["heard"] in lie), "lab: %s is known" % one["say"])
	g.level_no = 0
	g._falls = 0
	fresh(20.0, 28.0, 0)
	v.tapes = []
	v.take(b, "dock", {}, false)
	p.pos = Vector3(7.5, 0, 70.0)
	v.tick(0.5, false)
	check(v.line == "", "first it is quiet")
	v.tick(0.6, false)
	v.tick(0.5, false)
	check(v.line == "di_dock_start_1" and not v.words().is_empty(), "then the dispatcher calls, with words: %s" % [v.words()])
	v.play_tape("tape_25")
	check(v.line == "di_dock_start_1" and v.tapes == ["tape_25"], "a tape waits until he has spoken")
	for i in 100:
		v.tick(0.1, false)
	check(v.line == "tape_25", "then it plays")
	for i in 120:
		v.tick(0.1, false)
	check(v.line == "di_dock_start_2", "he breaks in: %s" % v.line)
	for i in 60:
		v.tick(0.1, false)
	check(v.line == "tape_25" and v._t > 3.0, "and it goes on where it was, at %.1f s" % v._t)
	v.tick(0.1, true)
	check(v.line == "" and v.waits(), "a fight breaks it off")
	for i in 45:
		v.tick(0.1, false)
	check(v.line == "tape_25", "after the fight it goes on")
	v.play_tape("tape_25")
	check(v.line == "", "the key once more stops it")
	p.pos = Vector3(30, 0, 35)
	b.kills = 5
	for i in 40:
		v.tick(0.1, true)
	check(v.line == "", "in a fight nobody talks")
	for i in 35:
		v.tick(0.1, false)
	check(v.line == "di_dock_card", "after it he says where the card is")
	b.arsenal.keys.append("red")
	v.take(b, "dock", {"at": Vector3.ZERO, "voices": []}, true)
	for i in 80:
		v.tick(0.1, false)
	check(v.line != "di_dock_card" and not "di_dock_start_1" in [v.line], "with the card in hand he does not")
	v.take(b, "dock", {"at": Vector3.ZERO, "voices": []}, true)
	p.pos = Vector3(30, 0, 35)
	v.torch = false
	b.goals.out = true
	for i in 30:
		v.tick(0.1, true)
	check(v.line == "di_dock_dark_1", "in the dark he speaks of the torch, in a fight too: %s" % v.line)
	for i in 150:
		v.tick(0.1, false)
	check(not "di_dock_dark_2" in v.said, "and waits until it is on")
	v.torch = true
	for i in 100:
		v.tick(0.1, false)
	check("di_dock_dark_2" in v.said, "then he speaks of the cable")
	b.goals.out = false
	v.torch = false
	v.take(b, "lab", {}, false)
	p.pos = Vector3(-50, 0, -50)
	for i in 50:
		v.tick(0.1, false)
	check(not "di_lab_lin" in v.said, "of Lin he says nothing yet")
	v.play_tape("lin_6")
	for i in 280:
		v.tick(0.1, false)
	check(not "di_lab_lin" in v.said, "he lets her last tape end")
	for i in 25:
		v.tick(0.1, false)
	check(v.line == "di_lab_lin", "then he speaks of her: %s" % v.line)
	v.hush()
	_thing("recorder", 21.0, 28.0, "tape_17")
	p.pos = Vector3(20.0, b.level.floor_h[b.level.cell(20.0, 28.0)], 28.0)
	p.angle = 0.0
	b.use()
	check(v.line == "tape_17", "the key of a recorder plays its tape")
	v.hush()
	b._put("tape_18", p.pos)
	run(0.1)
	check(v.line == "tape_18", "a tape that is found plays by itself")
	v.hush()
	v.tapes = []


## What is to be done, and the current that fails in the dock.
func _goals() -> void:
	for i in g.LEVELS.size():
		g.level_no = i
		g.begin()
		var o: Goals = g.battle.goals
		check(o.list.size() > 2 and o.list[-1].has("exit"), "%s: %d goals, the last is the way out" % [g.LEVELS[i], o.list.size()])
		for n in o.list.size():
			o.no = n
			var at := o.place()
			check(at.is_finite() and str(o.list[n]["say"]).length() < 36, "%s: %s is at %s" % [g.LEVELS[i], o.list[n]["say"], at])
			if o.list[n].has("pressed"):
				var id: String = o.list[n]["pressed"]
				check(g.battle.level.legend.any(func(q: Dictionary) -> bool: return q.has("switch") and q["switch"]["id"] == id) or g.battle.canisters.any(func(c: Canister) -> bool: return c is Thing and (c as Thing).inside == id), "and %s can be pressed" % id)
	g.level_no = 0
	g._falls = 0
	g.carry = {}
	g.begin()
	b = g.battle
	p = b.player
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	run(0.2)
	check(b.goals.no == 0 and b.goals.light == 1.0 and not g.torch.on, "at first there is light")
	b.arsenal.keys.append("red")
	run(0.1)
	check(b.goals.no == 2, "with the red card in hand the door comes next")
	b.arsenal.keys.append("blue")
	run(2.0)
	check(b.goals.out and b.goals.light == 0.0 and not g.torch.on and b.view.lamps.night == 1.0, "with the blue one the current is gone, the torch waits for its key")
	g.torch.switch()
	check(g.torch.on, "and comes on with it")
	check(b.goals.list[b.goals.no].get("pressed", "") == "dock_power", "the generator is the next goal")
	p.pos = Vector3(38.5, 0, 69.0)
	p.angle = PI / 2
	run(0.1)
	b.use()
	run(0.5)
	check(not b.level.movers.any(func(m: Level.Mover) -> bool: return m.key == "blue" and m.state != Level.Mover.REST), "the blue door is dead")
	b._remember([p.pos, 0.0])
	g.begin()
	b = g.battle
	p = b.player
	run(1.5)
	check(b.goals.out and b.goals.no == 4, "after a fall it is still dark: %s, goal %d, keys %s, light %.2f" % [b.goals.out, b.goals.no, b.arsenal.keys, b.goals.light])
	p.pos = Vector3(81.2, 0.5, 20.2)
	p.angle = -PI / 2
	run(0.1)
	b.use()
	run(2.0)
	check(not b.goals.out and b.goals.light == 1.0 and not g.torch.on and b.goals.no == 5, "the generator brings it back: %s, goal %d, pressed %s, at %s" % [b.goals.out, b.goals.no, b.level.pressed, p.pos])
	p.pos = Vector3(38.5, 0, 69.0)
	p.angle = PI / 2
	run(0.1)
	b.use()
	run(0.5)
	check(b.goals.no == 6, "and the blue door opens")
	g._falls = 0
	g.carry = {}


## He walks out of the lift by himself, on open floor, and nobody harms him.
func _entries() -> void:
	for id: String in Entry.WAYS:
		g.level_no = g.LEVELS.find(id)
		g.begin()
		b = g.battle
		p = b.player
		var e := Entry.of(id, p)
		var free := true
		var steps := 0
		while not e.over and steps < 1000:
			steps += 1
			e.tick(DT)
			run(DT)
			free = free and b.level.is_open(p.pos + Vector3(0, 0.5, 0))
		check(e.over and free and p.hp == 100.0, "%s begins by itself for %.0f seconds, on open floor" % [id, steps * DT])
		check(not b.in_danger(), "%s: and nobody is about" % id)
	g.level_no = 0
