class_name Veins
extends RefCounted
## Cyrite that creeps over all he sees: cracks of light from the edges of the picture inwards.

const ROOTS := 24
static var _lines: Array = []  # [when it begins, how thick, points]; the picture is 1 high, its middle is 0


static func _grow() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 13
	for i in ROOTS:
		var a := TAU * (i + dice.randf_range(-0.3, 0.3)) / ROOTS
		var edge := Vector2(cos(a), sin(a))
		edge *= minf(0.95 / maxf(0.001, absf(edge.x)), 0.52 / maxf(0.001, absf(edge.y)))
		_branch(dice, edge, (-edge).angle(), dice.randf_range(0.0, 0.35), dice.randf_range(0.009, 0.015), dice.randi_range(5, 9), 2)


static func _branch(dice: RandomNumberGenerator, at: Vector2, way: float, when: float, thick: float, long: int, deep: int) -> void:
	var points := PackedVector2Array([at])
	for i in long:
		way += dice.randf_range(-0.55, 0.55)
		at += Vector2.from_angle(way) * dice.randf_range(0.022, 0.05)
		if (at * Vector2(0.62, 1.0)).length() < 0.3:  # the middle stays free: there he stands
			break
		points.append(at)
		if deep > 0 and i > 0 and dice.randf() < 0.3:
			_branch(dice, at, way + dice.randf_range(0.5, 1.0) * (1.0 if dice.randf() < 0.5 else -1.0), minf(0.85, when + 0.55 * i / long), thick * 0.62, maxi(3, long / 2), deep - 1)
	_lines.append([when, thick, points])


## `share`: how much of it is there, `beat`: how brightly it glows.
static func draw(on: CanvasItem, size: Vector2, share: float, beat: float) -> void:
	if _lines.is_empty():
		_grow()
	for pass_ in 3:  # its dark edge, the blue, the light in it
		var color: Color = [Color(0.01, 0.02, 0.08, 0.85), Color(0.06, 0.42, 0.9).lerp(Color(0.2, 0.7, 1.0), beat), Color(0.6, 0.93, 1.0, 0.45 + 0.55 * beat)][pass_]
		for l: Array in _lines:
			var u := clampf((share - float(l[0]) * 0.6) / 0.4, 0.0, 1.0)
			if u <= 0.0:
				continue
			var points: PackedVector2Array = l[2]
			var far := u * (points.size() - 1)
			for i in ceili(far):
				var a := points[i]
				var b := a.lerp(points[i + 1], minf(1.0, far - i))
				var w: float = l[1] * (1.0 - 0.75 * i / points.size()) * size.y
				w = [w * 1.9 + 2.0, w, w * 0.36][pass_]
				if w >= 0.7:
					on.draw_line(size / 2 + a * size.y, size / 2 + b * size.y, color, w)
