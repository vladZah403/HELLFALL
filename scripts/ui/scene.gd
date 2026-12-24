class_name MenuScene
extends Control
## The picture of the main menu in layers (tools/make_menu.py): the nearer one is, the farther it moves against the mouse.
## With nobody at the mouse the view sails round by itself. It comes a little nearer when the menu opens and flies to the
## planet when a game begins.

const ART := Vector2(1536, 864)
const PAD := 136.0  # so far the layers go on beyond the picture
const LAYERS := [["sky", 4.0], ["head", 8.0], ["planet", 14.0], ["rocks", 22.0], ["castle", 32.0], ["soldier", 45.0], ["near", 70.0]]  # pixels aside at 1920
const LOGO := preload("res://assets/menu/logo.png")
const LOGO_TOP := 27.0
const LOGO_MOVES := 6.0
const EMBERS := 90.0
const LAG := 0.13  # seconds: after three of them it has as good as arrived
const LAZY := 1.1  # the same when it sails by itself
const ALONE := 3.0
const ROUND := 20.0
const COMES := 1.5
const GOES := 0.8
const PLANET := Vector2(884, 520)
const EYES := [Vector2(1080, 205), Vector2(1128, 203)]

var motion := true
var logo := true
var column := 0.27  # the middle of the buttons, the logo stands over it
var cover: ColorRect  # it gets dark over everything

var _pictures: Array[Texture2D] = []
var _at := Vector2.ZERO  # where the view is, -1 to 1
var _still := 0.0  # seconds without the mouse
var _mouse := Vector2.INF
var _angle := 0.0
var _time := 0.0
var _came := COMES
var _gone := -1.0
var _then := Callable()
var _embers: Array = []  # [where, 0..1 of the view; speed; size; phase; soft]
var _lights := Control.new()
var _spot: GradientTexture2D


func _init() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	clip_contents = true
	texture_filter = TEXTURE_FILTER_LINEAR
	for l: Array in LAYERS:
		_pictures.append(load("res://assets/menu/%s.png" % l[0]))
	var sharp := ShaderMaterial.new()
	sharp.shader = preload("res://shaders/pixels.gdshader")
	material = sharp
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_lights.material = add
	_lights.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_lights.mouse_filter = MOUSE_FILTER_IGNORE
	_lights.draw.connect(_draw_lights)
	add_child(_lights)
	_spot = GradientTexture2D.new()
	_spot.gradient = Gradient.new()
	_spot.gradient.set_color(0, Color.WHITE)
	_spot.gradient.set_color(1, Color(1, 1, 1, 0))
	_spot.fill = GradientTexture2D.FILL_RADIAL
	_spot.fill_from = Vector2(0.5, 0.5)
	_spot.fill_to = Vector2(1.0, 0.5)
	for i in 84:
		var soft := i >= 66
		_embers.append([Vector2(randf(), randf()), randf_range(0.05, 0.16) * (1.8 if soft else 1.0), randf_range(9.0, 26.0) if soft else float(randi_range(1, 2)), randf() * TAU, soft])


## The menu opens.
func enter() -> void:
	_came = 0.0
	_gone = -1.0
	_then = Callable()


## Off to the game; `then` is called in the dark.
func leave(then: Callable) -> void:
	_gone = 0.0
	_then = then


func leaving() -> bool:
	return _gone >= 0.0


## Pixels of the screen to one of the picture: it covers everything.
func _scale() -> float:
	return maxf(size.x / ART.x, size.y / ART.y)


func below_logo() -> float:
	return (LOGO_TOP + LOGO.get_height()) * _logo_scale()


## The logo is always seen whole, whatever the window is like.
func _logo_scale() -> float:
	return minf(size.x / ART.x, size.y / ART.y)


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	dt = minf(dt, 0.05)
	step(dt, get_local_mouse_position())


func step(dt: float, mouse: Vector2) -> void:
	_time += dt
	_came = minf(COMES, _came + dt)
	var moved := _mouse != Vector2.INF and mouse.distance_to(_mouse) > 1.0
	_mouse = mouse
	_still = 0.0 if moved else _still + dt
	var to := ((mouse / size * 2.0) - Vector2.ONE).clamp(-Vector2.ONE, Vector2.ONE)
	if _still > ALONE:
		_angle += TAU / ROUND * dt
		to = Vector2.from_angle(_angle) * 0.7
	else:
		_angle = to.angle()  # it sets off from where the mouse was left
	_at = _at.lerp(to, 1.0 - exp(-dt / (LAZY if _still > ALONE else LAG))) if motion else Vector2.ZERO
	for e: Array in _embers:
		e[0].y -= e[1] * dt
		e[0].x += (0.02 + 0.03 * sin(_time * 0.7 + e[3])) * dt
		if e[0].y < -0.1:
			e[0] = Vector2(randf_range(-0.1, 1.1), 1.1)
	queue_redraw()
	_lights.queue_redraw()
	if _gone >= 0.0:
		_gone += dt
		cover.color = Color(0, 0, 0, smoothstep(0.25, 0.95, _gone / GOES))
		if _gone >= GOES:
			_gone = -1.0
			_then.call()


## How a layer lies on the screen: where the corner of the picture is, and its scale.
func place(moves: float) -> Transform2D:
	var k := _scale()
	var way := -_at * Vector2(1.0, 0.5) * moves * k / 1.25
	var near := moves / 70.0
	var zoom := 1.0 + moves * 2.0 / 1.25 / ART.x  # so its own picture reaches the edges
	var mid := size * Vector2(0.5, 0.8)
	if motion:
		zoom += (0.03 + 0.05 * near) * pow(1.0 - _came / COMES, 3.0)
		if _gone >= 0.0:
			var g := pow(_gone / GOES, 2.0)
			zoom += g * (0.25 + 2.4 * near)
			mid = (size - ART * k) / 2.0 + PLANET * k
	var corner := (size - ART * k) / 2.0 + way
	return Transform2D(0.0, Vector2.ONE * k * zoom, 0.0, mid + (corner - mid) * zoom)


func _draw() -> void:
	for i in LAYERS.size():
		draw_set_transform_matrix(place(LAYERS[i][1]))
		draw_texture(_pictures[i], -Vector2.ONE * PAD)
	if logo and _gone < 0.0:
		var k := _logo_scale()
		var way := -_at * Vector2(1.0, 0.5) * LOGO_MOVES * k / 1.25
		draw_set_transform(Vector2(size.x * column - LOGO.get_width() * k / 2.0, LOGO_TOP * k) + way, 0.0, Vector2.ONE * k)
		draw_texture(LOGO, Vector2.ZERO)


## The eyes in the sky, and the embers before everything.
func _draw_lights() -> void:
	var beat := 0.5 + 0.5 * sin(_time * 1.6)
	_lights.draw_set_transform_matrix(place(LAYERS[1][1]))
	for at: Vector2 in EYES:
		var r := 26.0 + 10.0 * beat
		_lights.draw_texture_rect(_spot, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(1.0, 0.25, 0.05, 0.25 + 0.4 * beat))
	_lights.draw_set_transform_matrix(place(EMBERS))
	var room := Rect2(-Vector2.ONE * PAD, ART + Vector2.ONE * PAD * 2.0)
	for e: Array in _embers:
		var at: Vector2 = room.position + e[0] * room.size
		var a := (0.55 + 0.45 * sin(_time * 5.0 + e[3])) * minf(1.0, maxf(0.0, e[0].y) * 2.0)
		if e[4]:
			_lights.draw_texture_rect(_spot, Rect2(at - Vector2.ONE * e[2] / 2.0, Vector2.ONE * e[2]), false, Color(1.0, 0.4, 0.1, a * 0.45))
		else:
			_lights.draw_rect(Rect2(at, Vector2.ONE * 2.0 * e[2]), Color(1.0, 0.62, 0.22, a))
