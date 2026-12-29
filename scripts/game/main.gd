extends Control
## The game: the 3D picture in few pixels, the player, shots, and what blows up.
##
## For checks (after `--`): --shots=DIR saves pictures (see shots.gd) and quits,
## --level=2 begins there, --arena in the arena, --touch shows the phone controls.

const LEVELS: Array[String] = ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell"]
const OLD: Array[String] = ["dock", "lab", "forge"]  # what the numbers in the first saves meant
const ARENAS := ["arena", "arena_ice", "arena_flesh"]
var ARENA: String:
	get:
		return ARENAS[arena_no]
const CURTAIN := 1.3  # seconds of dark at the start of a level, with its name
const CURTAIN_AGAIN := 0.5
const RISE := 0.45  # of them: how long it takes to rise

var battle: Battle
var sounds := Sounds.new()
var air := Air.new(sounds)
var camera := Camera3D.new()
var hud := Hud.new()
var map := Automap.new()
var story := Story.new()
var shop := Shop.new()
var bench := Workshop.new()
var _to_bench := false  # the player is told of it as soon as the level is there
var feats := Feats.new()
var feats_page := FeatsPage.new()
var tester: Tester  # only with --test
var marker: Marker  # and this one
var editor: Editor  # and this
var _hurt_at_all := false  # in this level
var touch := TouchPad.new()
var menu := GameMenu.new()
var music := Music.new()
var voices := Voices.new()
var playing := false
var level_no := 0
var arena_no := 0
var arena := false  # waves without an end instead of the levels
var ground := ""  # of the checks: a map that is no level
var lessons := Lessons.new()
var deeds := {}  # level -> what of its challenges is done, see Challenges
const AT_LEAST := {"shells": 30, "bullets": 140, "cells": 50, "grenades": 8, "fuel": 50}  # after a death at a checkpoint
var _falls := 0  # deaths in this level
var records := {}  # level and skill, "dock1" -> seconds
var bests := [[0, 0, 0], [0, 0, 0], [0, 0, 0]]  # the last wave reached in each arena, for each skill
var scores := [[0, 0, 0], [0, 0, 0], [0, 0, 0]]  # and what was earned there
var best: Array:  # those of the arena now chosen
	get:
		return bests[arena_no]
	set(v):
		bests[arena_no] = v
var carry := {}  # what the player had at the start of this level
var files := "user://"  # settings.cfg and save.cfg; the checks use their own

var _look := Config.of("look")
var _grade := ShaderMaterial.new()
var _shots: Shots
var _frame := SubViewportContainer.new()
var _world := SubViewport.new()
var arms := Arms.new()
var torch := Torch.new()
var entry: Entry  # while the level begins by itself
var _mouse_turn := 0.0
var _mouse_tilt := 0.0
var mouse_aim := false  # the mouse has moved the view: shots go where the crosshair is
var _shake := 0.0
var _over_for := 0.0  # since the player died or got out
var _done := false  # the end of the level is written down
var _heart := 0.0  # until the next beat that can be heard
static var plain := Array(OS.get_cmdline_user_args()) in [[], ["--test"]]  # nothing special is asked for
var telling := plain  # the rides between the levels
var _riding := false
var teaching := plain  # a new player is told the keys
var _seconds := 0.0
var curtained := plain  # levels begin behind a curtain; the checks do not wait for it
var _curtain := ColorRect.new()
var _down := 0.0  # seconds until the curtain is gone
var _warm: Warm
var _warmed := ""  # the level whose pictures the graphics card knows
var _idle := 0.0  # the view behind the main menu turns


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_frame.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_frame.stretch = true
	_frame.texture_filter = TEXTURE_FILTER_NEAREST
	_frame.mouse_filter = MOUSE_FILTER_IGNORE
	_grade.shader = preload("res://shaders/grade.gdshader")
	_world.own_world_3d = true
	_world.handle_input_locally = false
	_world.gui_disable_input = true
	_world.use_debanding = true
	_world.positional_shadow_atlas_size = 4096  # sixteen views of 1024: two for each lamp with shadows
	for i in 4:
		_world.set_positional_shadow_atlas_quadrant_subdiv(i, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4)
	add_child(_frame)
	_frame.add_child(_world)
	_world.use_occlusion_culling = not "--noblinds" in OS.get_cmdline_user_args()  # see Blinds
	camera.fov = Battle.FOV
	camera.near = 0.05
	camera.far = 120.0
	_world.add_child(camera)
	camera.add_child(arms)
	camera.add_child(torch)
	_curtain.color = Color.BLACK
	_curtain.visible = false
	_curtain.mouse_filter = MOUSE_FILTER_IGNORE
	_curtain.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for c: Node in [_curtain, hud, touch, map, story, shop, bench, menu, feats_page, sounds, music, air, voices]:
		add_child(c)
	story.closed.connect(_told)
	story.called.connect(func() -> void: voices.speak(story.voice()))
	feats.won.connect(func(title: String, text: String) -> void:
		hud.praise(title, text)
		sounds.play("secret"))
	feats_page.closed.connect(func() -> void: sounds.play("click"))
	shop.closed.connect(func() -> void: sounds.play("click"))
	shop.bought.connect(func(_t: String) -> void: sounds.play("pickup"))
	bench.built.connect(func(_t: String) -> void: sounds.play("craft"))
	bench.closed.connect(_left_bench)
	lessons.learnt.connect(_save)
	voices.found.connect(func(_id: String) -> void: _save())
	menu.tape.connect(voices.play_tape)
	menu.chosen.connect(_chosen)
	menu.changed.connect(func(_id: String, _v: float) -> void:
		_apply()
		_save())
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		files = "user://check_"
	for a in args:  # to compare: --look=light or --look=shapes, --rows=1080
		if a.begins_with("--look="):
			_look["shapes"] = a != "--look=light"
			_look["extras"] = a == "--look=all"
		if a.begins_with("--rows="):
			_look["rows"] = int(a.trim_prefix("--rows="))
	var draft := ""  # a level that is no part of the game yet, to try it: with the settings of the player, but its own saves
	for a in args:
		if a.begins_with("--draft="):
			draft = a.trim_prefix("--draft=")
			files = "user://"
	_load()
	if args.has("--test"):  # the settings of the player, but nothing of his game is touched
		files = "user://"
		_load()
		files = "user://test_"
		feats.open(files + "feats.cfg")
		tester = Tester.new()
		add_child(tester)
		tester.chosen.connect(_tested)
		tester.closed.connect(func() -> void: sounds.play("click"))
		editor = Editor.new()
		add_child(editor)
		editor.closed.connect(func() -> void:
			sounds.play("click")
			arms.visible = true
			hud.visible = true)
		marker = Marker.new()
		add_child(marker)
		marker.closed.connect(func(text: String) -> void:
			sounds.play("click")
			hud.say(text, 2.0))
	if draft != "":
		files = "user://draft_"
		feats.open(files + "feats.cfg")
	if _look["extras"]:
		_frame.material = _grade
		for id: String in ["contrast", "colour", "vignette"]:
			_grade.set_shader_parameter(id, _look[id])
		story.grade = _grade
	get_window().size_changed.connect(_fit)
	_fit()
	to_menu()
	if args.has("--touch"):
		touch.visible = true
	for a in args:
		if a.begins_with("--map="):  # which arena
			arena_no = clampi(int(a.trim_prefix("--map=")) - 1, 0, ARENAS.size() - 1)
	if args.has("--arena"):
		arena = true
		begin()
	for a in args:
		if a.begins_with("--ground="):
			ground = a.trim_prefix("--ground=")
			begin()
		if a.begins_with("--level="):
			level_no = clampi(int(a.trim_prefix("--level=")) - 1, 0, LEVELS.size() - 1)
			begin()
	if draft != "":
		ground = "res://data/levels/%s.json" % draft
		telling = false
		level_no = 1
		begin()
		resume()
	if args.has("--ending"):  # to look at it: the last one falls at once
		level_no = LEVELS.size() - 1
		telling = true
		begin()
		entry = null
		battle.player.pos = Vector3(88.5, 0.0, 46.5)
		battle.player.angle = -1.2
		battle.boss.hit(99999.0)
		resume()
	for a in args:
		if a.begins_with("--shots="):
			_shots = Shots.new()
			_shots.take(self, a.trim_prefix("--shots="))


func _fit() -> void:
	var s := get_window().size
	_frame.stretch_shrink = maxi(1, roundi(minf(s.y, s.x) / (float(_look["rows"]) * float(menu.values["sharp"]))))  # the 3D picture is about so many pixels high
	Ride.sharp = float(menu.values["sharp"])
	camera.keep_aspect = Camera3D.KEEP_WIDTH if s.x < s.y else Camera3D.KEEP_HEIGHT


func begin() -> void:
	map.visible = false
	if battle:
		battle.free_nodes()
	battle = Battle.new(ground if ground != "" else "res://data/levels/%s.json" % (ARENA if arena else LEVELS[level_no]), _world, sounds, int(menu.values["skill"]), carry, rich())
	camera.environment = battle.view.environment()
	_tone()
	music.take(battle.level.music)
	air.take(battle.level)
	torch.on = false
	voices.take(battle, "" if arena else ground.get_file().get_basename() if ground != "" else LEVELS[level_no], carry, _falls > 0)
	battle.played.connect(func(id: String) -> void:
		voices.play_tape(id)
		if battle.in_danger():
			hud.say("КАССЕТА ЗАИГРАЕТ ПОСЛЕ БОЯ", 2.5))
	var p := battle.player
	_hurt_at_all = not carry.is_empty() and carry.has("at")  # begun before
	battle.noted.connect(func(what: String, n: int) -> void: feats.add(what, n))
	p.hurt.connect(func(n: int, from: Vector3) -> void:
		_hurt_at_all = true
		hud.pain(n, from)
		sounds.play("hurt"))
	battle.falls = maxi(_falls, battle.falls)
	_falls = battle.falls
	if carry.has("at"):  # who falls again and again at the same place gets a little more to begin with
		p.armor = maxf(p.armor, minf(100.0, 50.0 + 10.0 * _falls))
		if _falls > 0:  # nor does anybody begin again and again with empty hands
			for a: String in AT_LEAST:
				battle.arsenal.ammo[a] = maxi(int(battle.arsenal.ammo.get(a, 0)), AT_LEAST[a])
		if _falls > 1 and battle.boss and battle.boss.alive():  # and the boss is a little weaker each time
			battle.boss.full *= 1.0 - 0.07 * mini(_falls - 1, 5)
			battle.boss.hp = battle.boss.full
	if teaching:
		lessons.start(battle)
	p.landed.connect(func(v: float) -> void: sounds.play("mover_stop", 14.0 - v))
	p.thrown.connect(func() -> void: sounds.play("launcher", 3.0, 0.7))
	p.dashed.connect(func() -> void: sounds.play("swing", 1.0, 0.75))
	p.jumped.connect(func() -> void: sounds.play("leap", 6.0))
	p.stepped.connect(func() -> void:
		sounds.play(air.step(p.pos))
		battle.stepped())
	battle.said.connect(hud.say)
	battle.trading.connect(func() -> void:
		touch.release_all()
		shop.open(battle))
	battle.tinkering.connect(_open_bench)
	battle.opened.connect(func(page: String) -> void:
		touch.release_all()
		if page in battle.pages:  # of a terminal; what the dead wrote does not count
			feats.read(page)
		story.open_log(page))
	battle.struck.connect(hud.struck)
	battle.geared.connect(func() -> void: arms.get_ready(battle))
	battle.improved.connect(func() -> void: arms.inspect(battle))
	battle.remembered.connect(func() -> void:
		battle.reached["start"] = carry.get("start", carry)
		battle.reached["voices"] = voices.said.duplicate()
		carry = battle.reached
		_write_run(level_no))
	battle.dose_due = (telling and ground == "" and not arena and LEVELS[level_no] == "lab") or files == "user://draft_"
	battle.leaving.connect(func() -> void: entry = Wound.begin(battle) if battle.level.def_at(battle.player.pos).has("wound") else Dose.begin(battle))
	battle.end_due = telling and ground == "" and not arena and level_no == LEVELS.size() - 1
	battle.closing.connect(func() -> void: entry = Finale.close(battle))
	battle.shook.connect(func(k: float) -> void: _shake = maxf(_shake, k))
	arms.get_ready(battle)
	hud.setup(battle)
	hud.level_no = level_no
	hud.levels = LEVELS.size()
	hud.best = best[battle.skill]
	hud.best_points = scores[arena_no][battle.skill]
	hud.say(battle.level.title, 3.5)
	if battle.plus > 0 and not carry.has("at"):
		battle.said.emit("НОВАЯ ИГРА+ %d" % battle.plus, 3.5)
	_over_for = 0.0
	_done = false
	entry = Entry.of(LEVELS[level_no], p) if telling and not arena and ground == "" and not carry.has("at") and _falls == 0 else null
	if curtained:
		_lower(LEVELS[level_no] if not arena else ARENA)


## The curtain falls: long enough for the first pictures of a new level, a blink for one that is played again.
func _lower(which: String) -> void:
	var anew := which != _warmed
	_warmed = which
	_down = CURTAIN if anew else CURTAIN_AGAIN
	_curtain.color.a = 1.0
	_curtain.visible = true
	if _warm:
		_warm.queue_free()
		_warm = null
	if anew:
		_warm = Warm.of(battle)
		camera.add_child(_warm)


func _lift(dt: float) -> void:
	if _warm:
		_warm.step()
		if _warm.done():
			_warm.queue_free()
			_warm = null
		return  # it stays down until all is drawn
	_down = maxf(0.0, _down - dt)
	_curtain.color.a = clampf(_down / RISE, 0.0, 1.0)
	_curtain.visible = _down > 0.0


func _behind() -> bool:
	return _warm != null or _down > RISE


func to_menu() -> void:
	feats.save()
	story.visible = false
	_world.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	shop.visible = false
	bench.visible = false
	_to_bench = false
	_riding = false
	_note_wave()
	arena = false
	_falls = 0
	level_no = 0
	carry = {}
	begin()
	playing = false
	hud.visible = false
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu.saved = int(_saved().get("level", -1)) + 1
	menu.plus = int(_won().get("carry", {}).get("plus", 0))
	menu.bests = bests
	menu.keyboard = not touch.visible and not DisplayServer.is_touchscreen_available()
	menu.open("main")


func _chosen(action: String) -> void:
	sounds.play("click")
	match action:
		"play", "arena":
			arena = action == "arena"
			arena_no = menu.map if arena else 0
			_falls = 0
			level_no = 0
			carry = {}
			if not arena and _tell(LEVELS[0]):
				return
			begin()
			resume()
		"plus":  # with all one has, against more
			var won := _won()
			arena = false
			_falls = 0
			level_no = 0
			carry = won["carry"]
			carry["hp"] = 100.0
			for a: String in AT_LEAST:
				carry["ammo"][a] = maxi(int(carry["ammo"].get(a, 0)), AT_LEAST[a])
			if _tell(LEVELS[0]):
				return
			begin()
			resume()
		"continue":
			var s := _saved()
			_falls = 0
			arena = false
			level_no = s["level"]
			carry = s["carry"]
			menu.values["skill"] = float(s["skill"])
			begin()
			_to_bench = telling and level_no > 0 and not carry.has("at")
			resume()
		"restart":  # the whole level, also after its checkpoint
			_note_wave()
			if carry.has("start"):
				carry = carry["start"]
				_write_run(level_no)
			_falls = 0
			begin()
			resume()
		"resume":
			resume()
		"leave":
			to_menu()
		"feats":
			feats_page.open(feats)
		"screen":
			_toggle_screen()
		"quit":
			get_tree().quit()


## Something was chosen in the test panel.
func _tested(what: String) -> void:
	sounds.play("click")
	menu.values["skill"] = float(tester.skill)
	if not what.begins_with("level") and not what.begins_with("arena"):
		return
	_note_wave()
	for page: Control in [story, shop, bench, feats_page]:
		page.visible = false
	arena = what.begins_with("arena")
	arena_no = int(what) if arena else 0
	level_no = 0 if arena else int(what)
	_falls = 0
	_to_bench = false
	carry = {}
	begin()
	if not arena and level_no > 0:
		Tester.equip(battle, level_no)
		carry = battle.pack()
		arms.get_ready(battle)
	resume()


func _toggle_screen() -> void:
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)


## After the end: the next level or the menu; after death the same level once more,
## from its checkpoint if that was reached.
func _go_on() -> void:
	if arena:
		begin()
		return
	if battle.finished and ground != "":  # it leads nowhere: once more
		carry = {}
		_falls = 0
		begin()
		return
	var last := level_no + 1 >= LEVELS.size()
	if battle.finished and _tell("end" if last else LEVELS[level_no + 1]):
		return
	_go_down()


## Into the next level, or the same again.
func _go_down() -> void:
	if battle.finished and level_no + 1 >= LEVELS.size():
		to_menu()
		return
	if battle.finished:
		level_no += 1
		_falls = 0
		_to_bench = telling
	begin()


func _open_bench() -> void:
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	bench.open(battle)


## What was built there belongs to the start of this level, if it was paid with what the player brought along. Else it goes
## the way of all that was found here: the checkpoint keeps it, a death before that takes it back together with the scrap.
func _left_bench() -> void:
	sounds.play("click")
	if not carry.is_empty() and not carry.has("at") and battle.gained == 0 and battle.arsenal.parts <= int(carry.get("parts", 0)):
		var now := battle.pack()
		for what: String in ["scrap", "parts", "tuned", "mods"]:
			carry[what] = now[what]
		var on := []
		for id: String in carry.get("weapons", []):
			on.append(now["improved"][(now["weapons"] as Array).find(id)])
		carry["improved"] = on
		_write_run(level_no)
	arms.get_ready(battle)
	if playing and not touch.visible:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## The ride before a level. False: nobody would see it.
func _tell(scene: String) -> bool:
	if not telling or not Story.has_scene(scene):
		return false
	playing = true
	menu.close()
	touch.release_all()
	hud.visible = false
	_riding = true
	_world.render_target_update_mode = SubViewport.UPDATE_DISABLED  # nobody sees it
	if scene != "end":
		sounds.play("mover_start")
	story.open_scene(scene)
	return true


## The game is over: what he did is counted, then come the names.
func _close() -> void:
	voices.hush()
	hud.words = []
	_done = true
	_judge()
	_write_down()
	_count_level()
	_tell("end")


## A page or a ride is over.
func _told() -> void:
	if story.voice() != "":
		voices.hush()
	else:
		sounds.play("click")
	if not _riding:
		return  # it was a page
	_riding = false
	_world.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	if not battle.finished or level_no + 1 < LEVELS.size():
		sounds.play("mover_stop")
	if battle.finished:
		_go_down()
	else:
		begin()
	if playing:  # not back in the menu
		resume()


func over() -> bool:
	return battle.finished or not battle.player.alive


# ---------- input ----------

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11:
		_toggle_screen()
	if tester and not (marker and marker.visible) and not (editor and editor.visible) and not _riding and not _behind() and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F10:
		if tester.visible:
			tester.close()
		else:
			touch.release_all()
			sounds.play("click")
			tester.open(battle, int(menu.values["skill"]))
		get_viewport().set_input_as_handled()
		return
	if marker and marker.visible:  # its line takes the letters
		if e is InputEventKey:
			if e.pressed and not e.echo and e.physical_keycode == KEY_ESCAPE:
				marker.drop()
				get_viewport().set_input_as_handled()
		else:
			get_viewport().set_input_as_handled()
		return
	if editor and playing and not _riding and not _behind() and not tester.visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F8 and not (story.visible or shop.visible or bench.visible or map.visible):
		if editor.visible:
			editor.close()
		elif not over() and not entry:
			touch.release_all()
			sounds.play("click")
			arms.visible = false
			hud.visible = false
			editor.open(battle, camera, torch)
		get_viewport().set_input_as_handled()
		return
	if editor and editor.visible:
		editor.handle(e)
		get_viewport().set_input_as_handled()
		return
	if marker and playing and not _riding and not _behind() and not tester.visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F9:
		touch.release_all()
		var where := ground.get_file().get_basename() if ground != "" else ARENA if arena else LEVELS[level_no]
		if marker.open(battle, camera, where, get_viewport().get_texture().get_image()):
			sounds.play("click")
		else:
			hud.say("МЕТКА НЕ ЗАПИСАНА", 3.0)
		get_viewport().set_input_as_handled()
		return
	if tester and tester.visible:
		tester.handle(e)
		get_viewport().set_input_as_handled()
		return
	if feats_page.visible:
		if e.device != InputEvent.DEVICE_ID_EMULATION:
			feats_page.handle(e)
			get_viewport().set_input_as_handled()
		return
	if menu.waits:
		if menu.take(e):
			get_viewport().set_input_as_handled()
			_save()
		return
	if not playing:
		if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_ESCAPE:
			if menu.back():
				get_viewport().set_input_as_handled()
		return
	if bench.visible:
		if e.device != InputEvent.DEVICE_ID_EMULATION:
			bench.handle(e)
			get_viewport().set_input_as_handled()
		return
	if shop.visible:
		if e.device != InputEvent.DEVICE_ID_EMULATION:
			shop.handle(e)
		return
	if story.visible:
		if e.is_pressed() and not e.is_echo() and not (e is InputEventMouseButton and e.device == InputEvent.DEVICE_ID_EMULATION):
			story.press()
		return
	if map.visible:
		if e.is_pressed() and not e.is_echo() and not (e is InputEventMouseButton and e.device == InputEvent.DEVICE_ID_EMULATION):
			map.visible = false
			sounds.play("click")
		return
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		if mouse_aim:
			mouse_aim = false
			battle.player.pitch = 0.0
		if not over():
			touch.handle(e)
		elif e is InputEventScreenTouch and e.pressed and _over_for > 1.0:
			_go_on()
	elif e.device == InputEvent.DEVICE_ID_EMULATION:
		return  # the mouse made from a touch
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse_turn += e.relative.x * 0.0024 * float(menu.values["turn"])
		_mouse_tilt -= e.relative.y * 0.0024 * float(menu.values["turn"])
		mouse_aim = true
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			battle.arsenal.cycle(-1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			battle.arsenal.cycle(1)
		else:
			if over() and _over_for > 1.0:
				_go_on()
			if playing:
				if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
					_do(Keys.pressed(e))
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e is InputEventKey and e.pressed and not e.echo:
		_do(Keys.pressed(e))


func _do(key: int) -> void:
	if entry and not _behind() and not key in [KEY_ESCAPE, KEY_P]:
		if entry is Finale:
			return  # nothing he does helps
		if key in [KEY_SPACE, KEY_ENTER, KEY_E]:
			entry.stop()
		return
	match Keys.meaning(key):
		"jump":
			battle.player.jump()
		"use":
			battle.use()
		"dash":
			battle.player.dash(_walk_keys())
		"bash":
			battle.bash()
			lessons.did("bash")
		"inspect":
			arms.inspect(battle)
		"improve":
			battle.improve()
		"map":
			_open_map()
		"torch":
			torch.switch()
			sounds.play("click")
		"echo":
			battle.call_echo()
		"next":
			battle.arsenal.cycle(1)
		"":
			match key:
				KEY_ESCAPE, KEY_P:
					stop()
				KEY_M:
					_open_map()
				KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
					battle.arsenal.select_slot(key - KEY_0)


func _open_map() -> void:
	if not over():
		touch.release_all()
		sounds.play("click")
		lessons.did("map")
		map.deeds = [] if arena or ground != "" else Challenges.of(LEVELS[level_no]).map(func(one: Array) -> Array: return [one, one[0] in deeds.get(LEVELS[level_no], [])])
		map.open(battle, hud.k)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and playing and is_inside_tree() and not OS.get_cmdline_user_args():
		stop()


func stop() -> void:
	playing = false
	hud.words = []
	hud.queue_redraw()
	map.visible = false
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu.keyboard = not touch.visible
	menu.tapes = voices.tapes
	menu.open("pause")


func resume() -> void:
	playing = true
	arms.visible = true
	menu.close()
	hud.visible = not _riding
	if not touch.visible and not bench.visible:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _walk_keys() -> Vector2:
	var v := Vector2.ZERO
	for p: Array in [["forward", Vector2(0, 1)], ["back", Vector2(0, -1)], ["left", Vector2(-1, 0)], ["right", Vector2(1, 0)]]:
		if Keys.held(p[0]):
			v += p[1]
	if Keys.spare(KEY_UP):
		v.y += 1
	if Keys.spare(KEY_DOWN):
		v.y -= 1
	return v.clamp(Vector2(-1, -1), Vector2(1, 1))


# ---------- the game ----------

func _follow_sounds(dt: float) -> void:
	var hushed := entry is Wound and (entry as Wound).quiet or story.visible and story.voice() != ""
	music.quiet = 1.0 if hushed else move_toward(music.quiet, 0.0, dt * 0.4)
	music.follow(playing and not story.visible and battle.in_danger(), dt, battle.heat())
	air.gale = Level.squall(battle.time) if battle.level.haze == "sand" else 0.0
	air.follow(playing and not map.visible and not hushed, battle.player.pos, music.fight(), dt)


func _process(dt: float) -> void:
	dt = minf(dt, 0.05)
	if _warm or _down > 0.0:
		_lift(dt)
	touch.modulate.a = 0.0 if menu.visible else 1.0
	battle.view.set_process(playing or menu.page in ["main", "maps", "skill", "options", "screen", "keys", "aim"])
	_follow_sounds(dt)
	if tester:
		tester.tick(battle)
	var tried := tester != null and (tester.visible or marker != null and marker.visible or editor != null and editor.visible)
	var still := not playing or tried or bench.visible or shop.visible or story.visible or map.visible or _behind()
	var alone := menu.visible and menu.page == "tapes"
	var calls := story.radio and playing
	if calls:  # in the dark before the names, or on a ride
		still = false
	voices.hold(still and not alone)
	voices.alone = entry is Wound or calls
	voices.torch = torch.on
	if alone:
		voices.tick_alone(dt)
		menu.show_words(voices.words())
	elif not still:
		voices.tick(dt, battle.in_danger())
	story.words = voices.words() if calls else []
	hud.words = [] if still else voices.words()
	if hud.words.is_empty() and not still and battle and battle.goals.out and not torch.on:
		hud.words = ["", "%s: ФОНАРЬ" % Keys.title("torch"), Color("ffe9c4")]
	elif hud.words.is_empty() and not still and battle and battle.first_echo:
		hud.words = ["", "%s: ЭХО" % Keys.title("echo"), Color("8ea4ff")]
	music.under(voices.line != "" and (alone or not still), dt)
	if not playing:
		arms.visible = hud.visible
		if not hud.visible:  # behind the main menu: a slow look round the hall
			_idle += dt
			camera.position = Vector3(20.6, 3.4, 29.6)
			camera.rotation = Vector3(-0.12, -0.75 + 0.35 * sin(_idle * 0.12), 0)
		return
	if _to_bench and not story.visible:
		_to_bench = false
		if Workshop.worth_a_look(battle):
			hud.say("ЕСТЬ ЛОМ: ЗАГЛЯНИ В МАСТЕРСКУЮ", 4.0)
	if tried or bench.visible or shop.visible or story.visible or map.visible or _behind():
		_mouse_turn = 0.0
		_mouse_tilt = 0.0
		if editor and editor.visible:
			editor.tick(dt)
		return
	hud.scene = entry != null
	if entry:
		_mouse_turn = 0.0
		_mouse_tilt = 0.0
		arms.visible = false
		if entry is Finale:
			(entry as Finale).hold(Keys.held("use") or touch.firing, dt)
		elif touch.take_use() or touch.firing:
			entry.stop()
		entry.tick(dt)
		if entry is Dose:  # the game stands still
			hud.words = (entry as Dose).words()
			hud.blue = (entry as Dose).blue
			hud.queue_redraw()
			_place_camera()
		elif entry is Wound:
			_shake = minf(0.55, maxf(0.0, _shake - dt * 1.2))  # softer than in a fight: here one only looks
			var w := entry as Wound
			if w.speaks != "":
				voices.speak(w.speaks)
				w.speaks = ""
			elif w.over and voices.line in Wound.SAYS.values():
				voices.hush()
			hud.show_wound(w)
			hud.words = voices.words()
			_place_camera()
			(entry as Wound).place(camera)
		else:
			tick(dt, Vector2.ZERO, 0.0, false)
		if entry.over:
			var was := entry
			entry = null
			arms.visible = true
			arms.get_ready(battle)
			if was is Finale:
				_close()
		return
	var firing := touch.firing
	battle.second = Keys.held("second")
	firing = firing or Keys.held("fire") or Keys.spare(KEY_CTRL)
	var keys := 0.0
	if Keys.spare(KEY_LEFT):
		keys -= 1.0
	if Keys.spare(KEY_RIGHT):
		keys += 1.0
	touch.sensitivity = menu.values["turn"]
	var turn := _mouse_turn + touch.take_turn() + keys * 2.6 * dt
	var tilt := _mouse_tilt
	_mouse_turn = 0.0
	_mouse_tilt = 0.0
	battle.free_aim = mouse_aim
	if touch.take_pause():
		stop()
		return
	if touch.take_map():
		_open_map()
		return
	if touch.take_use():
		battle.use()
	if touch.take_swap():
		battle.arsenal.cycle(1)
	if battle.slow_for > 0.0:
		battle.slow_for -= dt
		dt *= 0.3
	tick(dt, (_walk_keys() + touch.stick).limit_length(1.0), turn, firing, Keys.held("slow"), tilt)


## One step of the game; the checks call it without any input.
func tick(dt: float, go: Vector2, turn: float, firing: bool, slow := false, tilt := 0.0) -> void:
	if over():
		_over_for += dt
		go = Vector2.ZERO
		firing = false
		touch.release_all()
	else:
		hud.turned(turn, tilt)
		battle.player.angle = fposmod(battle.player.angle + turn, TAU)
		battle.player.pitch = clampf(battle.player.pitch + tilt, -Player.LOOK, Player.LOOK)
	if not battle.finished:
		battle.tick(dt, go, firing, slow)
		var who := battle.player
		var ahead := Vector3(cos(who.angle) * cos(who.pitch), sin(who.pitch), sin(who.angle) * cos(who.pitch))
		var wall := battle.level.ray(who.eye(), ahead, Torch.NEAR) if torch.on else {}
		torch.tick(dt, battle.goals.out, battle.time, float(wall.get("t", 99.0)))
		_seconds += dt
		if _seconds >= 1.0:
			_seconds -= 1.0
			feats.add("seconds")
		if battle.streak > feats.count("streak"):
			feats.reach("streak", battle.streak)
		if arena:
			feats.reach("wave", battle.waves.no)
	if battle.finished and not _done:
		_done = true
		_judge()
		_write_down()
		_count_level()
	if not battle.player.alive and not _done:
		_done = true
		_falls += 1
		feats.add("deaths")
		feats.save()
		sounds.play("fallen")
		_note_wave()
	_shake = maxf(0.0, _shake - dt * 2.2)
	_place_camera()
	if teaching and not arena and not over():
		lessons.tick(dt)
	hud.lesson = lessons.now if teaching and not touch.visible and not arena else []
	hud.tick(dt)
	arms.tick(battle, dt, hud.lag(), Vector2(_world.size))
	_heart -= dt
	if _heart <= 0.0 and battle.player.alive and battle.player.hp < 30.0 and not battle.finished:
		_heart = lerpf(0.55, 1.0, battle.player.hp / 30.0)
		sounds.play("heart")


## Which challenges of the level were met; each pays once, into the next level.
func _judge() -> void:
	hud.deeds = []
	var id := LEVELS[level_no]
	var had: Array = deeds.get(id, [])
	for one: Array in Challenges.of(id):
		var now := Challenges.met(one, battle)
		var before: bool = one[0] in had
		if now and not before:
			had.append(one[0])
			battle.arsenal.scrap += Challenges.reward
			battle.gained += Challenges.reward
		hud.deeds.append([one[2], now or before, now and not before])
	deeds[id] = had
	_save()


func _count_level() -> void:
	feats.add("levels")
	if not _hurt_at_all:
		feats.add("unhurt")
	if hud.mark() == "S":
		feats.add("rank_s")
	if level_no + 1 >= LEVELS.size():
		feats.add("ends")
	feats.save()


func _place_camera() -> void:
	var p := battle.player
	var at := p.eye()
	var dead := 0.0 if p.alive else _over_for
	at.y = lerpf(at.y, p.pos.y + 0.3, clampf(dead * 2.5, 0.0, 1.0))
	var s := _shake * _shake * 0.16 * minf(1.0, menu.values["shake"])
	camera.position = at + Vector3(randf_range(-s, s), randf_range(-s, s), randf_range(-s, s)) * 0.6
	var fall := clampf(dead * 2.0, 0.0, 1.0)
	camera.rotation = Vector3((p.pitch + p.recoil * minf(1.0, menu.values["shake"])) * (1.0 - fall), -p.angle - PI / 2, 0.35 * fall - p.lean)


# ---------- settings ----------

func _load() -> void:
	feats.open(files + "feats.cfg")
	var f := ConfigFile.new()
	if f.load(files + "settings.cfg") == OK:
		for id: String in menu.values:
			menu.values[id] = clampf(float(f.get_value("game", id, menu.values[id])), 0.0, 4.0 if id == "colour" else 2.5)
		Keys.unpack(f.get_value("game", "keys", {}))
		var times: Variant = f.get_value("levels", "records", {})
		if times is Dictionary:
			records = times
			if not f.get_value("levels", "tiers", false):  # these were run in the old laboratories
				for id: Variant in records.keys():
					if str(id).begins_with("lab"):
						records.erase(id)
		var had_done: Variant = f.get_value("levels", "deeds", {})
		if had_done is Dictionary:
			for id: Variant in had_done:
				if id in LEVELS and had_done[id] is Array:
					deeds[id] = had_done[id]
		var known: Variant = f.get_value("game", "lessons", [])
		if known is Array:
			lessons.known = known
		var had_tapes: Variant = f.get_value("game", "tapes", [])
		if had_tapes is Array:
			voices.tapes = had_tapes.filter(func(id: Variant) -> bool: return id in Voices.tape_ids())
		for i in ARENAS.size():
			for one: Array in [[bests, "best"], [scores, "points"]]:
				var had: Variant = f.get_value(ARENAS[i], one[1], one[0][i])
				if had is Array and had.size() == 3:
					one[0][i] = had.map(func(n: Variant) -> int: return clampi(int(n), 0, 9999999))
	_apply()


func _apply() -> void:
	menu.values["skill"] = clampf(menu.values["skill"], 0, 2)
	hud.queue_redraw()
	sounds.volume = minf(menu.values["sound"], 1.0)
	music.loudness = minf(menu.values["music"], 1.0)
	voices.loudness = minf(menu.values["voice"], 1.0)
	camera.fov = Battle.FOV * clampf(menu.values["view"], 0.85, 1.45)
	var light := clampf(menu.values["bright"], 0.7, 1.8)
	_frame.self_modulate = Color(light, light, light)
	Litter.blood = clampi(roundi(menu.values["blood"]), 0, 2)
	if battle:
		battle.effects(rich())
	_tone()
	hud.aim(menu.values["cross"], menu.values["colour"])
	_fit()


## Whether light is seen in the air and so on; --plain: never, to compare. Only Forward+ can do it.
func rich() -> bool:
	return menu.values["effects"] > 0.5 and not "--plain" in OS.get_cmdline_user_args() and RenderingServer.get_current_rendering_method() == "forward_plus"


## Each kind of level has its own tone.
func _tone() -> void:
	_grade.set_shader_parameter("tones", 1.0 if battle and rich() else 0.0)
	if battle:
		var own: Dictionary = _look["tones"].get(battle.level.music, _look["tones"]["dock"])
		for id: String in ["lift", "gain"]:
			_grade.set_shader_parameter(id, Vector3(own[id][0], own[id][1], own[id][2]))
		_grade.set_shader_parameter("rich", own["rich"])


func _save() -> void:
	var f := ConfigFile.new()
	for id: String in menu.values:
		f.set_value("game", id, menu.values[id])
	for i in ARENAS.size():
		f.set_value(ARENAS[i], "best", bests[i])
		f.set_value(ARENAS[i], "points", scores[i])
	f.set_value("levels", "records", records)
	f.set_value("levels", "tiers", true)
	f.set_value("levels", "deeds", deeds)
	f.set_value("game", "lessons", lessons.known)
	f.set_value("game", "tapes", voices.tapes)
	f.set_value("game", "keys", Keys.pack())
	f.save(files + "settings.cfg")


## The arena has no end: what counts is how far one got.
func _note_wave() -> void:
	if not (arena and battle and battle.waves):
		return
	best[battle.skill] = maxi(best[battle.skill], battle.waves.no)
	scores[arena_no][battle.skill] = maxi(scores[arena_no][battle.skill], battle.points)
	_save()


## What the player had when the game was won, for a new game+: {carry} or {}.
func _won() -> Dictionary:
	var f := ConfigFile.new()
	if f.load(files + "plus.cfg") != OK:
		return {}
	var had: Variant = f.get_value("won", "carry", {})
	if not had is Dictionary or not had.get("ammo") is Dictionary or not had.get("weapons") is Array or int(had.get("plus", 0)) < 1:
		return {}
	return {"carry": had}


## The run as it was at the start of its level or at a checkpoint: {level, skill, carry} or {}.
func _saved() -> Dictionary:
	var f := ConfigFile.new()
	if f.load(files + "save.cfg") != OK:
		return {}
	var level: Variant = f.get_value("run", "level", 0)
	if level is int and f.has_section_key("run", "map"):
		level = LEVELS.find(str(f.get_value("run", "map")))
	elif level is int and level >= 0 and level < OLD.size():
		level = LEVELS.find(OLD[level])
	var had: Variant = f.get_value("run", "carry", {})
	if not level is int or level < 0 or (level == 0 and not (had is Dictionary and (had.has("at") or int(had.get("plus", 0)) > 0))) or level >= LEVELS.size() or not had is Dictionary \
			or (had.has("at") and not had.has_all(["angle", "keys", "time", "secrets", "found", "dead", "left", "marks"])):
		return {}
	if had.has("at") and (had.get("seen") as PackedByteArray).size() != _cells(level):  # saved in the level as it was before it was rebuilt: from its start
		had = had.get("start", {})
	return {"level": level, "skill": clampi(int(f.get_value("run", "skill", 1)), 0, 2), "carry": had}


func _cells(level: int) -> int:
	var rows: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels/%s.json" % LEVELS[level]))["rows"]
	return rows.size() * String(rows[0]).length()


## A level is done: the next one can be continued from the menu; after the last there is nothing to continue.
func _write_down() -> void:
	var id := "%s%d%s" % [LEVELS[level_no], battle.skill, "+" if battle.plus > 0 else ""]
	hud.record = int(records.get(id, 0))
	if hud.record == 0 or battle.time < hud.record:
		records[id] = int(battle.time)
		_save()
	if level_no + 1 >= LEVELS.size():
		DirAccess.remove_absolute(files + "save.cfg")
		var won := ConfigFile.new()
		var had := battle.pack()
		had["plus"] = mini(battle.plus + 1, int(Config.of("plus")["most"]))
		won.set_value("won", "carry", had)
		won.save(files + "plus.cfg")
		battle.said.emit("ОТКРЫТА НОВАЯ ИГРА+", 6.0)
		return
	carry = battle.pack()
	_write_run(level_no + 1)


func _write_run(level: int) -> void:
	var f := ConfigFile.new()
	f.set_value("run", "level", level)
	f.set_value("run", "map", LEVELS[level])
	f.set_value("run", "skill", battle.skill)
	f.set_value("run", "carry", carry)
	f.save(files + "save.cfg")
