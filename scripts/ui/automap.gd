class_name Automap
extends Control
## The map of what the player has seen so far. The game waits while it is open.

const CELL := 4  # pixels of the picture for a metre
const WALL := Color("c8d4d6")
const LEDGE := Color("5d7076")
const LOW := Color("16242a")
const HIGH := Color("3d5560")
const WET := {"acid": Color("3f8a1c"), "coolant": Color("1c7f98"), "slag": Color("b8480c"), "ichor": Color("8c1410")}
const DOOR := Color("a07a30")
const LIFT := Color("6a7d86")
const EXIT := Color("2fc878")
const LEVER := Color("ffb02e")

var battle: Battle
var k := 2

var _picture: Image
var _texture: ImageTexture
var _time := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	visible = false


func open(b: Battle, zoom: int) -> void:
	battle = b
	k = zoom
	_time = 0.0
	_paint()
	visible = true
	queue_redraw()


func _process(dt: float) -> void:
	if visible:
		_time += dt
		queue_redraw()


## A secret door or a trap that is still shut looks like the wall it hides in.
static func hidden(l: Level, c: int) -> bool:
	var m := l.regions[l.region[c]].mover
	return m != null and m.door and ((m.secret and not m.found) or m.trap != "") and m.pos < m.home + 0.1


func _paint() -> void:
	var l := battle.level
	_picture = Image.create(l.w * CELL, l.h * CELL, false, Image.FORMAT_RGBA8)
	var above := l.cell_at(battle.player.pos) >= l.deck  # the storey the player is on is drawn, one below it pale
	var lowest := INF
	var highest := -INF
	for c in l.seen.size():
		if l.seen[c]:
			lowest = minf(lowest, l.floor_h[c])
			highest = maxf(highest, l.floor_h[c])
	for c in l.seen.size():
		if l.deck > 0 and c == l.deck and above:
			_picture.adjust_bcs(0.45, 1.0, 0.6)
		if l.seen[c] and not hidden(l, c):
			if c < l.deck or l.deck == 0 or above:
				_paint_cell(l, c, (l.floor_h[c] - lowest) / maxf(highest - lowest, 1.0))
	_texture = ImageTexture.create_from_image(_picture)


func _paint_cell(l: Level, c: int, up: float) -> void:
	var at := Vector2i(c % l.w, l.row(c))
	var def := l.legend[l.kind[c]]
	var m := l.regions[l.region[c]].mover
	var color := LOW.lerp(HIGH, up)
	if def.has("hurt"):
		color = WET.get(def["floor_tex"], WET["slag"])
	elif def.has("exit"):
		color = EXIT
	elif m:
		color = Hud.KEY_COLORS.get(m.key, DOOR) if m.door else LIFT
	_picture.fill_rect(Rect2i(at * CELL, Vector2i(CELL, CELL)), color)
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		var n := at + d
		var i := n.y * l.w + n.x
		if c >= l.deck and l.deck > 0 and n.x >= 0 and n.y >= 0 and n.x < l.w and n.y < l.h and l.region[i + l.deck] >= 0:
			i += l.deck
		var line := Color.TRANSPARENT
		if n.x < 0 or n.y < 0 or n.x >= l.w or n.y >= l.h or l.region[i] < 0:
			line = LEVER if n.x >= 0 and n.y >= 0 and n.x < l.w and n.y < l.h and l.legend[l.kind[i]].has("switch") else WALL
		elif hidden(l, i):
			line = WALL
		elif absf(l.floor_h[i] - l.floor_h[c]) > Player.STEP and not m and not l.regions[l.region[i]].mover:
			line = LEDGE
		if line.a > 0.0:
			var from := at * CELL + Vector2i(CELL - 1 if d.x > 0 else 0, CELL - 1 if d.y > 0 else 0)
			_picture.fill_rect(Rect2i(from, Vector2i(1 if d.x != 0 else CELL, 1 if d.y != 0 else CELL)), line)
	if l.cut[c] >= 0:
		var s := l.slants[l.cut[c]]
		for y in CELL:
			for x in CELL:
				var off := s.out.dot(Vector2(at) + (Vector2(x, y) + Vector2(0.5, 0.5)) / CELL - s.a)
				if off < 0.15:
					_picture.set_pixelv(at * CELL + Vector2i(x, y), WALL if off > -0.15 else Color.TRANSPARENT)


var deeds: Array = []  # the challenges of the level: [the line of Challenges, already done]


func _draw() -> void:
	if not battle:
		return
	var l := battle.level
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.012, 0.02, 0.024, 0.93))
	var room := Vector2(size.x - 12 * k, size.y - 62 * k)
	var whole := Vector2(l.w, l.h) * CELL
	var zoom := minf(room.x / whole.x, room.y / whole.y)
	zoom = maxf(floorf(zoom), 1.0) if zoom >= 1.0 else zoom
	var at := (Vector2(size.x / 2, 26 * k + room.y / 2) - whole * zoom / 2).round()
	draw_texture_rect(_texture, Rect2(at, whole * zoom), false)
	var metre := CELL * zoom
	for i in battle.pickups:
		if i.data.has("key") and l.seen[l.cell(i.position.x, i.position.z)]:
			var p := at + Vector2(i.position.x, i.position.z) * metre
			var side := maxf(metre * 1.1, 4.0 * k) * (1.0 if fmod(_time, 0.8) < 0.55 else 0.6)
			draw_rect(Rect2(p - Vector2(side, side) / 2, Vector2(side, side)), Hud.KEY_COLORS[i.data["key"]])
	var aim := battle.goals.place()
	if aim.is_finite():  # what is to be done: a ring that beats
		draw_arc(at + aim * metre, maxf(metre * 1.6, 7.0 * k) * (1.0 + 0.25 * sin(_time * 5.0)), 0, TAU, 24, Hud.AMBER, 1.5 * k)
	var me := at + Vector2(battle.player.pos.x, battle.player.pos.z) * metre
	var f := battle.player.forward() * maxf(metre * 1.3, 5.0 * k)
	var s := Vector2(-f.y, f.x) * 0.62
	draw_colored_polygon(PackedVector2Array([me + f, me - f * 0.7 + s, me - f * 0.35, me - f * 0.7 - s]), Color("ffe27a"))
	_text(l.title, 8 * k, Color("ffd27a"))
	if battle.goals.now() != "":
		_text(battle.goals.now(), size.y - 44 * k, Hud.AMBER)
	if not deeds.is_empty():
		draw_rect(Rect2(3 * k, 17 * k, 236 * k, (deeds.size() * 13 + 6) * k), Color(0.02, 0.03, 0.035, 0.85))
	for i in deeds.size():
		var one: Array = deeds[i][0]
		var px := 8 * k
		draw_string(Hud.FONT, Vector2(8 * k, (30 + i * 13) * k), "%s  %s" % [one[2], "ВЫПОЛНЕНО" if deeds[i][1] else Challenges.state(one, battle)], HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color("9fe06a") if deeds[i][1] else Color("d8b48a"))
	var t := int(battle.time)
	_text("СЕКРЕТЫ %d/%d   ВРЕМЯ %d:%02d" % [battle.secrets, battle.all_secrets, t / 60, t % 60], size.y - 30 * k, Hud.INK)
	_text("нажми, чтобы закрыть карту", size.y - 16 * k, Color(Hud.INK, 0.65))


func _text(what: String, y: float, color: Color) -> void:
	var px := 8 * k
	var x := roundf(size.x / 2 - Hud.FONT.get_string_size(what, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2)
	draw_string(Hud.FONT, Vector2(x, roundf(y) + px), what, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)
