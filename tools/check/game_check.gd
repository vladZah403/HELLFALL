extends SceneTree
## Plays the real scene without a window: shots, chain blasts, death, a new start.
## godot --headless --path . -s res://tools/check/game_check.gd

var bad := 0


func check(ok: bool, what: String) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	if not ok:
		bad += 1


func _initialize() -> void:
	seed(3)
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.playing = false  # only the steps below move the game
	var p: Player = g.player
	check(g.canisters.size() == 12, "12 canisters stand: %d" % g.canisters.size())
	# a shot from the hall finds the canisters on the gallery by itself
	p.pos = Vector3(34.3, 0, 27.0)
	p.angle = deg_to_rad(-90)
	var up: float = g._find_height(p.eye(), p.forward())
	check(up > 0.1, "aims up at the gallery: slope %.2f" % up)
	var n: int = g.canisters.size()
	for i in 60 * 6:
		g.tick(1.0 / 60.0, Vector2.ZERO, 0.0, true)
	check(g.canisters.size() == n - 2, "shooting blows up the pair there: %d left" % g.canisters.size())
	check(p.hp == 100.0, "far from the blast it does not hurt: %.0f" % p.hp)
	# three together: one shot starts a chain, and it hurts to stand by
	p.pos = Vector3(26.6, 0, 29.6)
	p.angle = 0.0
	n = g.canisters.size()
	for i in 60 * 4:
		g.tick(1.0 / 60.0, Vector2.ZERO, 0.0, n == g.canisters.size())
	check(g.canisters.size() == n - 3, "three go off in a chain: %d left" % g.canisters.size())
	check(p.hp < 70.0, "and hurt the player nearby: %.0f" % p.hp)
	check(g._effects.is_empty(), "the fire is cleaned up")
	# canisters stand in the way
	p.pos = Vector3(7.0, 0, 23.0)
	p.vel = Vector2.ZERO
	for i in 40:
		g.tick(1.0 / 60.0, Vector2(0, 1), 0.0, false)
	check(p.pos.x < 8.0 or absf(p.pos.z - 23.0) > 0.5, "a canister can't be walked through: %.2f %.2f" % [p.pos.x, p.pos.z])
	p.damage(500)
	check(not p.alive, "no health, no life")
	for i in 90:
		g.tick(1.0 / 60.0, Vector2(0, 1), 0.0, true)
	g.begin()
	check(p.alive and p.hp == 100.0 and g.canisters.size() == 12, "a new start puts everything back")
	_touch(g)
	print("game_check: ", "OK" if bad == 0 else "%d FAILED" % bad)
	g.free()
	quit(1 if bad else 0)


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
func _touch(g: Variant) -> void:
	var t: TouchPad = g.touch
	t.size = Vector2(844, 390)
	var u := t.unit()
	_finger(t, 0, Vector2(120, 250), true)
	_drag(t, 0, Vector2(120, 250 - u * 14), Vector2(0, -u * 14))
	check(t.stick.is_equal_approx(Vector2(0, 1)), "the left thumb walks ahead: %s" % t.stick)
	_finger(t, 1, t._fire_at(), true)
	_drag(t, 1, t._fire_at() + Vector2(30, 0), Vector2(30, 0))
	check(t.firing and t.take_turn() > 0.1, "the right thumb fires and turns at once")
	_finger(t, 1, t._fire_at(), false)
	_finger(t, 0, Vector2.ZERO, false)
	check(not t.firing and t.stick == Vector2.ZERO, "letting go stops both")
	_finger(t, 2, t._use_at(), true)
	check(t.take_use() and not t.take_use(), "the door button works once a tap")
	for s: Vector2 in [Vector2(844, 390), Vector2(390, 844), Vector2(1024, 768)]:
		t.size = s
		u = t.unit()
		var rings := [[t._fire_at(), 14.0], [t._use_at(), 9.0], [t._pause_at(), 4.0], [t._home_at(), 14.0]]
		var fit := true
		for i in rings.size():
			var at: Vector2 = rings[i][0]
			var r: float = rings[i][1] * u
			fit = fit and Rect2(Vector2.ZERO, s).encloses(Rect2(at - Vector2(r, r), Vector2(r, r) * 2))
			for j in i:
				fit = fit and at.distance_to(rings[j][0]) > r + float(rings[j][1]) * u
		check(fit, "the buttons fit %s and do not overlap" % s)
