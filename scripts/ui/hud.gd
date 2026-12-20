class_name Hud
extends Control
## The weapon in hand, the crosshair and the panel below: health with a
## heartbeat line, armour, ammunition. Drawn in whole pixels of `k`.

const FONT := preload("res://assets/fonts/pressstart2p.ttf")
const STEEL := Color("2a3034")
const EDGE := Color("59646b")
const DARK := Color("0c0e10")
const INK := Color("aab4b6")
const PANEL := 30  # height in hud pixels
const WIDTH := 304.0  # and the width its boxes need

var player: Player
var weapon: Weapon
var view: LevelView
var k := 2

var _gun: Texture2D
var _pain := 0.0
var _beat := 0.0
var _message := ""
var _message_for := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST


func setup(p: Player, w: Weapon, v: LevelView) -> void:
	player = p
	weapon = w
	view = v
	_gun = load("res://assets/weapons/%s.png" % w.id)


func say(text: String, seconds := 2.5) -> void:
	_message = text
	_message_for = seconds


func pain(amount: int) -> void:
	_pain = minf(1.0, _pain + 0.2 + amount * 0.02)


func tick(dt: float) -> void:
	k = clampi(int(size.x / WIDTH), 1, maxi(1, roundi(size.y / 250.0)))
	_pain = maxf(0.0, _pain - dt * 1.6)
	_message_for -= dt
	_beat += dt * lerpf(2.6, 0.85, player.hp / 100.0)
	queue_redraw()


func _draw() -> void:
	if not player:
		return
	var top := size.y - PANEL * k
	_draw_gun(top)
	if player.alive:
		var c := Vector2(size.x / 2, size.y / 2).floor()
		for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			for i: int in [3, 4]:
				draw_rect(Rect2(c + d * i * k - Vector2(k, k) * 0.5, Vector2(k, k)), Color(1, 0.93, 0.75, 0.9))
	if _pain > 0.0:
		draw_rect(Rect2(0, 0, size.x, top), Color(0.75, 0.05, 0.02, _pain * 0.42))
	_draw_panel(top)
	if _message_for > 0.0:
		_text(_message, Vector2(size.x / 2, 16 * k), 1, Color(1, 0.86, 0.55, minf(1.0, _message_for * 2.0)), 0)
	if not player.alive:
		_text("СИГНАЛ ПОТЕРЯН", Vector2(size.x / 2, size.y * 0.36), 2, Color("ff4a2a"), 0)
		_text("нажми, чтобы начать заново", Vector2(size.x / 2, size.y * 0.36 + 26 * k), 1, INK, 0)


func _draw_gun(top: float) -> void:
	if not player.alive:
		return
	var f := weapon.frame()
	var w := _gun.get_width() / 4
	var h := _gun.get_height()
	# the sight stays below the crosshair on a low screen too
	var zoom := minf(k * 1.25, (top - size.y / 2 - 6 * k) / (h - 16))
	var at := Vector2(size.x / 2 - w * zoom / 2, top - h * zoom + 16 * zoom) + player.sway() * k
	if f == 1 or f == 2:
		at.y += 3 * k
	var l := view.light_at(player.pos)
	l = l.lerp(Color(l.v, l.v, l.v), 0.6)  # only a hint of the room's colour
	var m := view.muzzle()
	var tint := Color(clampf(l.r + m, 0.3, 1.0), clampf(l.g + m * 0.85, 0.3, 1.0), clampf(l.b + m * 0.6, 0.3, 1.0))
	# the part behind the panel is cut off
	var shown := minf(h, (top - at.y) / zoom)
	draw_texture_rect_region(_gun, Rect2(at.round(), Vector2(w, shown) * zoom), Rect2(f * w, 0, w, shown), tint)


func _draw_panel(top: float) -> void:
	draw_rect(Rect2(0, top, size.x, PANEL * k), STEEL)
	draw_rect(Rect2(0, top, size.x, k), EDGE)
	draw_rect(Rect2(0, top + k, size.x, k), DARK)
	var mid := size.x / 2
	var hurt := player.hp < 30.0
	var red := Color("ff5a36") if hurt else Color("f0b64a")
	_box(Rect2(mid - 150 * k, top + 4 * k, 92 * k, 23 * k))
	_text("ЗДОРОВЬЕ", Vector2(mid - 146 * k, top + 7 * k), 1, INK, 1)
	_text(str(ceili(player.hp)), Vector2(mid - 146 * k, top + 17 * k), 1, red, 1)
	_heart(Rect2(mid - 116 * k, top + 15 * k, 54 * k, 11 * k), red)
	_box(Rect2(mid - 54 * k, top + 4 * k, 48 * k, 23 * k))
	_text("БРОНЯ", Vector2(mid - 50 * k, top + 7 * k), 1, INK, 1)
	_text(str(ceili(player.armor)), Vector2(mid - 50 * k, top + 17 * k), 1, Color("58b8c8"), 1)
	_box(Rect2(mid - 2 * k, top + 4 * k, 152 * k, 23 * k))
	_text(weapon.title, Vector2(mid + 2 * k, top + 7 * k), 1, INK, 1)
	_text("ЗАРЯД", Vector2(mid + 2 * k, top + 17 * k), 1, INK, 1)
	var c := Vector2(mid + 54 * k, top + 20 * k)  # the sidearm never runs dry
	for x: float in [-3.5, 3.5]:
		draw_arc(c + Vector2(x * k, 0), 3.2 * k, 0, TAU, 12, Color("f0b64a"), 1.4 * k)


func _box(r: Rect2) -> void:
	draw_rect(r, DARK)
	draw_rect(Rect2(r.position, Vector2(r.size.x, k)), Color("000000"))
	draw_rect(Rect2(r.position + Vector2(0, r.size.y), Vector2(r.size.x, k)), EDGE)


## The heartbeat: quicker and redder as the health goes down.
func _heart(r: Rect2, color: Color) -> void:
	var n := int(r.size.x / k)
	var head := fposmod(_beat * 30.0, float(n))
	for i in n:
		var phase := fposmod(float(i) / 26.0, 1.0)
		var v := 0.0
		if player.alive:
			if phase > 0.4 and phase < 0.48:
				v = (phase - 0.4) / 0.08
			elif phase >= 0.48 and phase < 0.6:
				v = 1.0 - (phase - 0.48) / 0.12 * 1.6
			elif phase >= 0.6 and phase < 0.68:
				v = -0.6 + (phase - 0.6) / 0.08 * 0.6
		var age := fposmod(head - i, float(n)) / n
		var y := r.position.y + r.size.y * 0.55 - v * r.size.y * 0.45
		draw_rect(Rect2(r.position.x + i * k, roundf(y / k) * k, k, k), Color(color, maxf(0.08, 1.0 - age * 1.15)))


## `side`: 1 starts at `at`, 0 is centred on it.
func _text(text: String, at: Vector2, zoom: int, color: Color, side: int) -> void:
	var px := 8 * zoom * k
	if side == 0:
		at.x -= FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2
	at = at.round() + Vector2(0, px)
	draw_string(FONT, at + Vector2(k, k), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0, 0, 0, color.a * 0.8))
	draw_string(FONT, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)
