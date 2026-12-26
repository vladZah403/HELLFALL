extends "res://tools/check/play_check.gd"
## Films the bot at play with one weapon, to see how it moves in the hands; tools/film.py calls it.
## --gun=rifle --level=1 --from=20 --seconds=10 [--seed=1]: what comes before `from` is played unseen.
## --improve=12: a part is screwed on in that second of the film.
## --list: no film, only how many shots every second of the first minute (or up to --from) has.

var gun := "rifle"
var _step := 0
var smooth := false  # the view turns softly, for people to watch
var _turns := 0.0  # how fast it turns now, radians a second
var _wants := INF  # where to, without the jerks


func _initialize() -> void:
	beat = 1.0 / 60.0
	smooth = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gun="):
			gun = a.trim_prefix("--gun=")
	seed(_arg("seed", 1))
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	no = _arg("level", 1) - 1
	await process_frame
	g.files = "user://film%d_%s_%d_" % [no, gun, _arg("seed", 1)]
	g.playing = false
	g.menu.values["skill"] = 1.0
	g.level_no = no
	g.carry = GEAR3
	g.begin()
	_take_over()
	b.arsenal.hold(gun)
	g.menu.close()
	g.hud.visible = true
	var loud: float = g.sounds.volume
	g.sounds.volume = 0.0
	var from := _arg("from", 0)
	var seconds := _arg("seconds", 10)
	var listed := OS.get_cmdline_user_args().has("--list")
	if listed:
		from = maxi(from, 60)
	var shots: Array[int] = []
	var was := 9.0
	for i in from * 60:
		if i % 60 == 0:
			shots.append(0)
		_on()
		shots[-1] += 1 if b.arsenal.current.since() < was else 0
		was = b.arsenal.current.since()
	if listed:
		print("film %s, level %d, seed %d, shots a second: %s" % [gun, no + 1, _arg("seed", 1), shots])
		quit()
		return
	g.sounds.volume = loud
	g.set_process(false)  # what the game does by itself in every picture is done here
	var improve := _arg("improve", -1)
	for i in seconds * 60:
		if i == improve * 60:
			b.arsenal.parts = 1
			b.improve()
		_on()
		b.view._process(beat)  # the light and the doors
		g.music.follow(b.in_danger(), beat, b.heat())
		g.air.follow(true, b.player.pos, g.music.fight(), beat)
		await process_frame
	quit()


## The bot changes its mind many times a second; the camera follows that slowly, speeds up and slows down gently.
func _turn_to(look: float) -> float:
	if not smooth:
		return super(look)
	_wants = look if _wants == INF else lerp_angle(_wants, look, 1.0 - exp(-5.0 * beat))
	var want := clampf(angle_difference(p.angle, _wants) * 3.5, -1.7, 1.7)
	_turns = move_toward(_turns, want, 5.0 * beat)
	return _turns * beat


func _on() -> void:
	var plan: Array = draft.get("plan", PLANS[no])
	while _step < plan.size() - 1 and _goal(plan[_step]) == Vector3.INF:
		_step += 1
	p.hp = 100.0  # the film goes on
	b.arsenal.ammo[b.arsenal.current.ammo] = maxi(20, b.arsenal.left(b.arsenal.current))
	_look = looks.get(plan[_step], -PI / 2)
	_play(_goal(plan[_step]), switches.has(plan[_step]))


func _choose(_far: float) -> void:
	b.arsenal.select(gun)
