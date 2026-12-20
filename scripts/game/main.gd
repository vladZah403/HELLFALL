extends Control
## The game: the 3D picture in few pixels, the player, shots, and what blows up.
##
## For checks (after `--`): --shots=DIR saves pictures of the views in VIEWS and
## quits, --touch shows the phone controls.

const LEVEL := "res://data/levels/dock.json"
const ROWS := 330.0  # the 3D picture is about this many pixels high
const FOV := 64.0
const AIM := 0.075  # how far beside the crosshair a shot still finds its height
const SETTINGS := "user://settings.cfg"

const VIEWS := {
	"start": [3.2, 25.9, 0.0], "door": [7.6, 26.0, 0.0], "hall": [19.0, 24.6, -18.0], "bridge": [23.0, 23.0, 0.0],
	"stairs": [33.2, 25.4, -62.0], "gallery": [20.2, 11.0, 24.0], "pit": [26.0, 25.3, -8.0], "lift": [21.8, 18.2, -135.0],
	"alarm": [15.6, 11.0, 168.0],
}

var level: Level
var view: LevelView
var player := Player.new()
var weapon := Weapon.new()
var sounds := Sounds.new()
var camera := Camera3D.new()
var hud := Hud.new()
var touch := TouchPad.new()
var pause := PauseMenu.new()
var canisters: Array[Canister] = []
var sensitivity := 1.0
var playing := true

var _frame := SubViewportContainer.new()
var _world := SubViewport.new()
var _effects: Array = []  # [Billboard, age, seconds per frame]
var _mouse_turn := 0.0
var _shake := 0.0
var _dead_for := 0.0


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
	for c: Node in [hud, touch, pause, sounds]:
		add_child(c)
	player.hurt.connect(func(n: int) -> void:
		hud.pain(n)
		sounds.play("hurt"))
	player.landed.connect(func(v: float) -> void: sounds.play("mover_stop", 14.0 - v))
	player.stepped.connect(func() -> void: sounds.play("step"))
	pause.resumed.connect(resume)
	pause.restarted.connect(func() -> void:
		begin()
		resume())
	pause.sensitivity_changed.connect(func(v: float) -> void:
		sensitivity = v
		_save())
	_load()
	get_window().size_changed.connect(_fit)
	_fit()
	begin()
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
	for c in canisters:
		c.queue_free()
	canisters.clear()
	for e: Array in _effects:
		(e[0] as Node).queue_free()
	_effects.clear()
	if view:
		view.queue_free()
	level = Level.load_file(LEVEL)
	view = LevelView.new()
	_world.add_child(view)
	view.setup(level)
	player.spawn(level)
	for t: Array in level.things:
		if t[0] == "canister":
			var at := Vector3(float(t[1]), 0, float(t[2]))
			at.y = level.floor_h[level.cell(at.x, at.z)]
			var c := Canister.new().place(at)
			_world.add_child(c)
			canisters.append(c)
	weapon = Weapon.new()
	hud.setup(player, weapon, view)
	hud.say(level.title, 3.5)
	_dead_for = 0.0


# ---------- input ----------

func _input(e: InputEvent) -> void:
	if not playing:
		return
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		if player.alive:
			touch.handle(e)
		elif e is InputEventScreenTouch and e.pressed and _dead_for > 0.8:
			begin()
	elif e.device == InputEvent.DEVICE_ID_EMULATION:
		return  # the mouse made from a touch
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse_turn += e.relative.x * 0.0024 * sensitivity
	elif e is InputEventMouseButton and e.pressed:
		if not player.alive and _dead_for > 0.8:
			begin()
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE, KEY_P:
				stop()
			KEY_E, KEY_SPACE:
				use()
			KEY_F11:
				var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and playing and is_inside_tree() and not OS.get_cmdline_user_args():
		stop()


func stop() -> void:
	playing = false
	touch.release_all()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	pause.open(sensitivity)


func resume() -> void:
	playing = true
	pause.visible = false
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
	view.set_process(playing)
	if not playing:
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
	touch.sensitivity = sensitivity
	var turn := _mouse_turn + touch.take_turn() + keys * 2.6 * dt
	_mouse_turn = 0.0
	if touch.take_pause():
		stop()
		return
	if touch.take_use():
		use()
	tick(dt, (_walk_keys() + touch.stick).limit_length(1.0), turn, firing, Input.is_physical_key_pressed(KEY_SHIFT))


## One step of the game; the checks call it without any input.
func tick(dt: float, go: Vector2, turn: float, firing: bool, slow := false) -> void:
	if player.alive:
		player.angle = fposmod(player.angle + turn, TAU)
	else:
		_dead_for += dt
	var solids := []
	for c in canisters:
		solids.append([c.position, Canister.RADIUS, Canister.HEIGHT])
	for n: Array in level.move(dt, [[player.pos, Player.RADIUS, Player.TALL]]):
		sounds.play("mover_" + n[1], _far_to(n[0]))
	player.tick(dt, go, slow, solids)
	weapon.tick(dt)
	if firing and player.alive and weapon.fire():
		_shoot()
	for c: Canister in canisters.duplicate():
		if c.tick(dt, view):
			_blow_up(c)
	_tick_effects(dt)
	_shake = maxf(0.0, _shake - dt * 2.2)
	_place_camera()
	hud.tick(dt)


func use() -> void:
	if player.alive and not level.use(player.pos, player.angle):
		sounds.play("denied")


func _far_to(m: Level.Mover) -> float:
	var c := level.regions[m.region].cells[0]
	return Vector2(c % level.w + 0.5, c / level.w + 0.5).distance_to(Vector2(player.pos.x, player.pos.z))


func _place_camera() -> void:
	var at := player.eye()
	if not player.alive:
		at.y = lerpf(at.y, player.pos.y + 0.3, clampf(_dead_for * 2.5, 0.0, 1.0))
	var s := _shake * _shake * 0.16
	camera.position = at + Vector3(randf_range(-s, s), randf_range(-s, s), randf_range(-s, s)) * 0.6
	camera.rotation = Vector3(0, -player.angle - PI / 2, 0.35 * clampf(_dead_for * 2.0, 0.0, 1.0))


func _shoot() -> void:
	sounds.play("pistol")
	view.muzzle_flash(0.75)
	var from := player.eye() - Vector3(0, 0.12, 0)
	var f := player.forward()
	var dir := Vector3(f.x, _find_height(from, f), f.y).normalized()
	dir = dir.rotated(Vector3.UP, randf_range(-1, 1) * weapon.spread)
	dir.y += randf_range(-1, 1) * weapon.spread * 0.6
	dir = dir.normalized()
	var wall := level.ray(from, dir, weapon.reach)
	var t: float = wall.get("t", weapon.reach)
	var target: Canister = null
	for c in canisters:
		var tc := c.ray_hit(from, dir)
		if tc > 0.0 and tc < t:
			t = tc
			target = c
	if target:
		target.hit(weapon.roll_damage())
		_puff(from + dir * (t - 0.05))
	elif not wall.is_empty():
		_puff(wall["pos"] + wall["normal"] * 0.06)
		if randf() < 0.4:
			sounds.play("ricochet", t)


## There is no looking up or down: a shot finds the height of what is ahead.
func _find_height(from: Vector3, f: Vector2) -> float:
	var best := INF
	var slope := 0.0
	for c in canisters:
		var d := Vector2(c.position.x - from.x, c.position.z - from.z)
		var ahead := d.dot(f)
		if ahead < 0.3 or ahead > best or absf(d.cross(f)) > Canister.RADIUS + ahead * AIM:
			continue
		for part: float in [0.5, 0.88]:  # the middle, or the top above a ledge
			var mark := c.position + Vector3(0, Canister.HEIGHT * part, 0)
			var up := (mark.y - from.y) / ahead
			if absf(up) < 0.75 and level.sees(from, mark):
				best = ahead
				slope = up
				break
	return slope


func _blow_up(c: Canister) -> void:
	canisters.erase(c)
	var mid := c.position + Vector3(0, 0.6, 0)
	c.queue_free()
	var far := mid.distance_to(player.pos + Vector3(0, 0.9, 0))
	sounds.play("boom", far * 0.6)
	_effect("res://assets/sprites/explosion.png", 6, mid, 1.5, 0.075)
	view.flash(mid, 9.0, Color(1.9, 1.05, 0.45), 0.5)
	_shake = maxf(_shake, 1.0 - far / 14.0)
	for other in canisters:
		var d := other.position.distance_to(c.position)
		if d < Canister.BLAST and level.sees(mid, other.position + Vector3(0, 0.6, 0)):
			other.hit(Canister.POWER * (1.0 - d / Canister.BLAST), 0.06 + d * 0.06)
	if far < Canister.BLAST and level.sees(mid, player.pos + Vector3(0, 0.9, 0)):
		var k := 1.0 - far / Canister.BLAST
		player.damage(Canister.POWER * k)
		var away := Vector2(player.pos.x - mid.x, player.pos.z - mid.z).normalized()
		player.vel += away * 16.0 * k


func _puff(at: Vector3) -> void:
	_effect("res://assets/sprites/puff.png", 4, at, 0.8, 0.055)


func _effect(path: String, frames: int, at: Vector3, zoom: float, each: float) -> void:
	var b := Billboard.new().setup(path, frames, zoom, true).glowing(1.0)
	b.position = at
	_world.add_child(b)
	_effects.append([b, 0.0, each])


func _tick_effects(dt: float) -> void:
	for e: Array in _effects:
		var b: Billboard = e[0]
		e[1] += dt
		var i := int(float(e[1]) / float(e[2]))
		if i >= b.frames:
			b.queue_free()
		else:
			b.show_frame(i)
			b.lit(view.light_at(b.position), view.muzzle())
	_effects = _effects.filter(func(e: Array) -> bool: return not (e[0] as Node).is_queued_for_deletion())


# ---------- settings ----------

func _load() -> void:
	var f := ConfigFile.new()
	if f.load(SETTINGS) == OK:
		sensitivity = clampf(float(f.get_value("input", "sensitivity", 1.0)), 0.3, 2.5)


func _save() -> void:
	var f := ConfigFile.new()
	f.set_value("input", "sensitivity", sensitivity)
	f.save(SETTINGS)


# ---------- checks ----------

func _take_shots(dir: String) -> void:
	for id: String in VIEWS:
		var v: Array = VIEWS[id]
		player.pos = Vector3(v[0], 0, v[1])
		player.pos.y = level.floor_h[level.cell(player.pos.x, player.pos.z)]
		player.angle = deg_to_rad(v[2])
		player.hp = 100.0
		for i in 8:
			await get_tree().process_frame
		await _shot(dir, id)
	player.pos = Vector3(25.5, 0, 29.8)
	player.angle = 0.0
	for i in 90:
		if weapon.fire() and canisters.size() > 11:
			_shoot()
		await get_tree().process_frame
		if canisters.size() < 12:
			break
	for i in 12:
		await get_tree().process_frame
	await _shot(dir, "blast")
	get_tree().quit()


func _shot(dir: String, id: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, id])
