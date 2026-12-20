extends SceneTree
## Plays the real scene without a window: weapons, monsters, blasts, cards,
## secrets, death and the way out.
## godot --headless --path . -s res://tools/check/game_check.gd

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
	seed(3)
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.playing = false  # only the steps below move the game
	_canisters()
	_weapons()
	_monsters()
	_cards_and_secrets()
	_end()
	_touch()
	print("game_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	g.free()
	quit(1 if bad else 0)


## A new game; without monsters unless asked.
func fresh(x: float, z: float, degrees: float, monsters := false) -> void:
	g.begin()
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
	for id: String in ["pistol", "shotgun", "rifle", "lance"]:
		fresh(20.0, 28.0, 0)
		b.arsenal.take_weapon(id)
		for a: String in b.arsenal.ammo:
			b.arsenal.ammo[a] = 50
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
		check(id == "pistol" or b.arsenal.left(b.arsenal.current) < 50, "%s uses up its ammunition" % id)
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
	var came := pack.filter(func(m: Enemy) -> bool: return m.position.distance_to(p.pos) < 4.0).size()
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
	check(b.all_secrets == 3, "3 secrets in the level: %d" % b.all_secrets)
	for s: Array in [[5.9, 22.6, -90.0], [36.8, 28.0, 0.0], [48.0, 33.2, 90.0]]:
		p.pos = Vector3(s[0], 0, s[1])
		p.angle = deg_to_rad(s[2])
		b.use()
		run(0.1)
	check(b.secrets == 3, "all three open: %d" % b.secrets)
	p.hp = 40.0
	p.pos = Vector3(24.0, 3.2, 9.8)
	run(0.1)
	check(p.hp == 75.0, "a medkit heals: %.0f" % p.hp)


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
