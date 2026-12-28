class_name Entry
extends RefCounted
## How a level begins, seen with his own eyes: he walks and looks by himself, then the player takes over. A key ends it.

const WAYS := {  # [seconds, x, z, looks (degrees), up (degrees)]
	"lab": [[0.0, 26.2, 53.0, 180, 0], [1.4, 26.2, 53.0, 180, 0], [3.8, 21.8, 53.0, 180, 1], [5.0, 21.4, 53.0, 226, -10], [6.4, 21.2, 53.0, 226, -13], [7.8, 20.6, 53.1, 178, -30], [9.0, 20.5, 53.1, 178, -30], [10.4, 20.0, 53.0, 150, -8], [11.8, 19.8, 53.0, 180, 0]],
	"plateau": [[0.0, 4.4, 54.0, 0, 0], [1.4, 4.4, 54.0, 0, 0], [4.6, 9.2, 54.0, 0, 1], [5.8, 9.7, 53.9, -76, 0], [8.6, 10.2, 53.4, -88, 1], [9.8, 10.4, 53.4, -88, -8], [11.2, 10.8, 53.8, 0, 0]],
	"cathedral": [[0.0, 4.4, 39.0, 0, 0], [1.4, 4.4, 39.0, 0, 0], [4.2, 10.0, 39.0, 0, 0], [5.6, 10.7, 38.6, -86, -4], [6.8, 10.8, 38.5, -86, -5], [8.6, 14.0, 39.6, 70, 0], [9.8, 14.0, 39.9, 90, 0], [11.6, 14.0, 40.3, 90, -3], [13.2, 14.6, 39.4, 0, 0]],
	"hell": [[0.0, 4.4, 52.2, -90, 0], [1.4, 4.4, 52.2, -90, 0], [4.6, 4.8, 45.4, -90, 0], [6.0, 5.0, 44.8, -180, 0], [7.8, 4.9, 44.7, -180, -2], [9.2, 4.9, 44.0, -90, 0], [11.8, 4.9, 39.4, -90, -2], [13.0, 5.2, 39.0, -36, -10], [14.4, 5.2, 39.0, -90, 0]],
	"forge": [[0.0, 4.4, 34.9, 0, 0], [1.4, 4.4, 34.9, 0, 0], [4.4, 10.3, 34.9, 0, 0], [5.8, 10.8, 34.6, -84, 0], [7.4, 11.3, 33.6, -138, -2], [9.2, 11.3, 33.5, -140, -2], [10.4, 11.0, 33.2, -98, -12], [12.0, 10.9, 32.8, -98, -16], [13.4, 10.8, 32.6, -92, 0]],
	"mine": [[0.0, 4.4, 56.0, 0, 0], [1.4, 4.4, 56.0, 0, 0], [2.4, 6.1, 56.0, 0, 0], [3.0, 6.1, 56.0, 0, 1], [5.0, 9.6, 55.8, 0, 0], [6.4, 10.2, 55.7, 52, -24], [8.2, 10.3, 55.7, 56, -28], [9.8, 10.7, 55.5, -84, 0], [11.4, 10.8, 55.4, -96, 1], [12.8, 11.4, 55.8, 0, 0]],
	"dock": [[0.0, 7.0, 100.0, -90, 0], [1.2, 7.0, 100.0, -90, 0], [3.4, 7.0, 95.8, -90, 2], [4.8, 6.9, 94.6, -126, 9], [6.0, 6.9, 94.4, -126, 11], [7.4, 6.9, 93.8, -52, 7], [8.5, 6.9, 93.6, -52, 5], [9.7, 6.9, 93.0, -92, -30], [10.7, 6.9, 92.8, -90, -24], [11.7, 6.9, 92.0, -90, 0]],
}
const STEP := 0.62  # seconds from one step to the next

var over := false
var _way: Array
var _t := 0.0
var _next := 1.3
var _p: Player


static func of(level: String, p: Player) -> Entry:
	if not WAYS.has(level):
		return null
	var e := Entry.new()
	e._way = WAYS[level]
	e._p = p
	return e


func tick(dt: float) -> void:
	_t += dt
	var last: Array = _way[-1]
	var from: Array = last
	var to: Array = last
	for i in _way.size() - 1:
		if _t < _way[i + 1][0]:
			from = _way[i]
			to = _way[i + 1]
			break
	var k := smoothstep(0.0, 1.0, inverse_lerp(from[0], to[0], _t)) if to[0] > from[0] else 1.0
	var at := Vector2(from[1], from[2]).lerp(Vector2(to[1], to[2]), k)
	var speed := Vector2(from[1], from[2]).distance_to(Vector2(to[1], to[2])) / maxf(0.1, float(to[0]) - float(from[0]))
	_stand(at, lerpf(from[3], to[3], k), lerpf(from[4], to[4], k) + sin(_t * TAU / STEP) * 0.35 * minf(1.0, speed))
	_next -= dt
	if _next <= 0.0:
		_next = STEP
		if speed > 0.5:
			_p.stepped.emit()
	if _t >= last[0]:
		stop()


## He stands where it ends.
func stop() -> void:
	var last: Array = _way[-1]
	_stand(Vector2(last[1], last[2]), last[3], last[4])
	over = true


func _stand(at: Vector2, looks: float, up: float) -> void:
	_p.pos = Vector3(at.x, _p.pos.y, at.y)
	_p.angle = deg_to_rad(looks)
	_p.pitch = deg_to_rad(up)
