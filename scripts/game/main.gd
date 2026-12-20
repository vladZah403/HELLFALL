extends Control
## The game: the 3D picture in few pixels, the player, shots, and what blows up.
##
## For checks (after `--`): --shots=DIR saves pictures of the views in VIEWS and
## quits, --touch shows the phone controls.

const LEVEL := "res://data/levels/dock.json"
const ROWS := 330.0  # the 3D picture is about this many pixels high
const FOV := 64.0
const SETTINGS := "user://settings.cfg"

const VIEWS := {
	"start": [3.2, 25.9, 0.0], "hall": [20.0, 23.6, 4.0], "gallery": [20.2, 11.0, 24.0], "alarm": [15.6, 11.0, 168.0],
	"red_door": [33.0, 24.6, 4.0], "storage": [44.2, 25.0, 0.0], "storage2": [57.0, 18.0, 140.0], "blue_door": [24.8, 28.6, 90.0],
	"arena": [18.6, 39.2, 38.0], "secret": [5.0, 20.4, -90.0],
}

var battle: Battle
var sounds := Sounds.new()
var camera := Camera3D.new()
var hud := Hud.new()
var touch := TouchPad.new()
var menu := GameMenu.new()
var music := Music.new()
var playing := false

var _frame := SubViewportContainer.new()
var _world := SubViewport.new()
var _mouse_turn := 0.0
var _shake := 0.0
var _over_for := 0.0  # since the player died or got out
var _idle := 0.0  # the view behind the main menu turns


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_frame.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_frame.stretch = true
	_frame.texture_filter = TEXTURE_FILTER_NEAREST
	_frame.mouse_filter = MOUSE_FILTER_IGNORE
	_world.own_world_3d = true
	_world.handle_input_locally = false
	_world.gui_disable_input = true
	add_child(_frame)
	_frame.add_child(_world)
	camera.fov = FOV
	camera.near = 0.05
	camera.far = 120.0
	_world.add_child(camera)
	for c: Node in [hud, touch, menu, sounds, music]:
		add_child(c)
	menu.chosen.connect(_chosen)
	menu.changed.connect(func(_id: String, _v: float) -> void:
		_apply()
		_save())
	_load()
	get_window().size_changed.connect(_fit)
	_fit()
	to_menu()
	var args := OS.get_cmdline_user_args()
	if args.has("--touch"):
		touch.visible = true
	for a in args:
		if a.begins_with("--shots="):
			_take_shots(a.trim_prefix("--shots="))


func _fit() -> void:
	var s := get_window().size
	_frame.stretch_shrink = maxi(1, roundi(minf(s.y, s.x) / ROWS))
	camera.keep_aspect = Camera3D.KEEP_WIDTH if s.x < s.y else Camera3D.KEEP_HEIGHT


func begin() -> void:
	if battle:
		battle.free_nodes()
	battle = Battle.new(LEVEL, _world, sounds, int(menu.values["skill"]))
	var p := battle.player
	p.hurt.connect(func(n: int) -> void:
		hud.pain(n)
		sounds.play("hurt"))
	p.landed.connect(func(v: float) -> void: sounds.play("mover_stop", 14.0 - v))
	p.stepped.connect(func() -> void: sounds.play("step"))
	battle.said.connect(hud.say)
	battle.shook.connect(func(k: float) -> void: _shake = maxf(_shake, k))
	hud.setup(battle)
	hud.say(battle.level.title, 3.5)
	_over_for = 0.0


func to_menu() -> void:
	begin()
	playing = false
	hud.visible = false
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu.open("main")


func _chosen(action: String) -> void:
	sounds.play("click")
	match action:
		"play", "restart":
			begin()
			resume()
		"resume":
			resume()
		"leave":
			to_menu()
		"screen":
			_toggle_screen()
		"quit":
			get_tree().quit()


func _toggle_screen() -> void:
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)


## After the end: out of the level to the menu, after death once more.
func _go_on() -> void:
	if battle.finished:
		to_menu()
	else:
		begin()


func over() -> bool:
	return battle.finished or not battle.player.alive


# ---------- input ----------

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11:
		_toggle_screen()
	if not playing:
		if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_ESCAPE:
			if menu.back():
				get_viewport().set_input_as_handled()
		return
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		if not over():
			touch.handle(e)
		elif e is InputEventScreenTouch and e.pressed and _over_for > 1.0:
			_go_on()
	elif e.device == InputEvent.DEVICE_ID_EMULATION:
		return  # the mouse made from a touch
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse_turn += e.relative.x * 0.0024 * float(menu.values["turn"])
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			battle.arsenal.cycle(-1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			battle.arsenal.cycle(1)
		else:
			if over() and _over_for > 1.0:
				_go_on()
			if playing:
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE, KEY_P:
				stop()
			KEY_E, KEY_SPACE:
				battle.use()
			KEY_1, KEY_2, KEY_3, KEY_4:
				battle.arsenal.select_slot(e.physical_keycode - KEY_0)
			KEY_Q:
				battle.arsenal.cycle(1)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and playing and is_inside_tree() and not OS.get_cmdline_user_args():
		stop()


func stop() -> void:
	playing = false
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu.open("pause")


func resume() -> void:
	playing = true
	menu.close()
	hud.visible = true
	if not touch.visible:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _walk_keys() -> Vector2:
	var v := Vector2.ZERO
	for p: Array in [[KEY_W, Vector2(0, 1)], [KEY_UP, Vector2(0, 1)], [KEY_S, Vector2(0, -1)], [KEY_DOWN, Vector2(0, -1)],
			[KEY_A, Vector2(-1, 0)], [KEY_D, Vector2(1, 0)]]:
		if Input.is_physical_key_pressed(p[0]):
			v += p[1]
	return v.clamp(Vector2(-1, -1), Vector2(1, 1))


# ---------- the game ----------

func _process(dt: float) -> void:
	dt = minf(dt, 0.05)
	touch.modulate.a = 0.0 if menu.visible else 1.0
	battle.view.set_process(playing or menu.page in ["main", "skill", "options"])
	music.follow(playing and battle.in_danger(), dt)
	if not playing:
		if not hud.visible:  # behind the main menu: a slow look round the hall
			_idle += dt
			camera.position = Vector3(20.6, 3.4, 29.6)
			camera.rotation = Vector3(-0.12, -0.75 + 0.35 * sin(_idle * 0.12), 0)
		return
	var firing := touch.firing
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		firing = firing or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	firing = firing or Input.is_physical_key_pressed(KEY_CTRL)
	var keys := 0.0
	if Input.is_physical_key_pressed(KEY_LEFT):
		keys -= 1.0
	if Input.is_physical_key_pressed(KEY_RIGHT):
		keys += 1.0
	touch.sensitivity = menu.values["turn"]
	var turn := _mouse_turn + touch.take_turn() + keys * 2.6 * dt
	_mouse_turn = 0.0
	if touch.take_pause():
		stop()
		return
	if touch.take_use():
		battle.use()
	if touch.take_swap():
		battle.arsenal.cycle(1)
	tick(dt, (_walk_keys() + touch.stick).limit_length(1.0), turn, firing, Input.is_physical_key_pressed(KEY_SHIFT))


## One step of the game; the checks call it without any input.
func tick(dt: float, go: Vector2, turn: float, firing: bool, slow := false) -> void:
	if over():
		_over_for += dt
		go = Vector2.ZERO
		firing = false
		touch.release_all()
	else:
		battle.player.angle = fposmod(battle.player.angle + turn, TAU)
	if not battle.finished:
		battle.tick(dt, go, firing, slow)
	_shake = maxf(0.0, _shake - dt * 2.2)
	_place_camera()
	hud.tick(dt)


func _place_camera() -> void:
	var p := battle.player
	var at := p.eye()
	var dead := 0.0 if p.alive else _over_for
	at.y = lerpf(at.y, p.pos.y + 0.3, clampf(dead * 2.5, 0.0, 1.0))
	var s := _shake * _shake * 0.16
	camera.position = at + Vector3(randf_range(-s, s), randf_range(-s, s), randf_range(-s, s)) * 0.6
	camera.rotation = Vector3(0, -p.angle - PI / 2, 0.35 * clampf(dead * 2.0, 0.0, 1.0))


# ---------- settings ----------

func _load() -> void:
	var f := ConfigFile.new()
	if f.load(SETTINGS) == OK and OS.get_cmdline_user_args().is_empty():
		for id: String in menu.values:
			menu.values[id] = clampf(float(f.get_value("game", id, menu.values[id])), 0.0, 2.5)
	_apply()


func _apply() -> void:
	menu.values["skill"] = clampf(menu.values["skill"], 0, 2)
	sounds.volume = minf(menu.values["sound"], 1.0)
	music.loudness = minf(menu.values["music"], 1.0)


func _save() -> void:
	var f := ConfigFile.new()
	for id: String in menu.values:
		f.set_value("game", id, menu.values[id])
	f.save(SETTINGS)


# ---------- checks ----------

func _take_shots(dir: String) -> void:
	playing = false
	for i in 4:
		await get_tree().process_frame
	var p := battle.player
	for w: String in ["shotgun", "rifle", "lance"]:
		battle.arsenal.take_weapon(w)
	for a: String in battle.arsenal.ammo:
		battle.arsenal.ammo[a] = 40
	var n := 0
	for page: String in ["main", "skill", "options", "pause"]:
		menu.open(page)
		await get_tree().process_frame
		await get_tree().process_frame
		await _shot(dir, "menu_" + page)
	menu.close()
	hud.visible = true
	for id: String in VIEWS:
		var v: Array = VIEWS[id]
		p.pos = Vector3(v[0], 0, v[1])
		p.pos.y = battle.level.floor_h[battle.level.cell(p.pos.x, p.pos.z)]
		p.angle = deg_to_rad(v[2])
		battle.arsenal.select_slot(1 + n % 4)
		n += 1
		for i in 25:
			p.hp = 100.0
			p.vel = Vector2.ZERO
			tick(0.016, Vector2.ZERO, 0.0, false)
		hud.pain(-99)
		hud.queue_redraw()
		await _shot(dir, id)
	p.pos = Vector3(11.4, 3.2, 10.6)  # the trap round the red card
	p.angle = PI
	for i in 55:
		if i == 1:
			p.pos.x = 14.8
		p.hp = 100.0
		tick(0.016, Vector2.ZERO, 0.0, false)
	await _shot(dir, "trap")
	for e in battle.enemies:
		e.queue_free()
	battle.enemies.clear()
	for slot: int in [1, 2, 3, 4]:  # one of each monster against each weapon
		battle.arsenal.select_slot(slot)
		p.pos = Vector3(43.8, 0, 31.4)
		p.angle = 0.0
		for i in 4:
			var id: String = ["crawler", "hunter", "shooter", "brute"][i]
			var e := Enemy.make(id, Vector3(48.6 + i % 2, 0, 29.4 + i * 1.3), 180.0, battle)
			e.hp = 900.0
			battle.enemies.append(e)
			_world.add_child(e)
		for i in 60:
			p.hp = 100.0
			tick(0.016, Vector2.ZERO, 0.0, i > 45)
			if i > 45 and battle.arsenal.current.frame() == 1:
				break
		await _shot(dir, "fight%d" % slot)
		for i in 4:
			battle.enemies.pop_back().queue_free()
	battle.finished = true
	for i in 70:
		tick(0.016, Vector2.ZERO, 0.0, false)
	await _shot(dir, "finish")
	get_tree().quit()


func _shot(dir: String, id: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, id])
