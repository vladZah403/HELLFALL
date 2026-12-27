class_name Sparks
extends GPUParticles3D
## Sparks and grit: the graphics card moves them, so that there can be many. They fly for a moment, fall, leap once or twice
## from the floor below the place they came from, and leave nothing. What leaves marks or makes a sound is in Litter.

enum { SPARK, GRIT }

const MOST := 2400
const HOW := EMIT_FLAG_POSITION | EMIT_FLAG_VELOCITY | EMIT_FLAG_COLOR | EMIT_FLAG_CUSTOM

var _view: LevelView
var _dice := RandomNumberGenerator.new()  # its own: how a fight goes must not hang on what only looks well


func setup(view: LevelView) -> void:
	_view = view
	amount = MOST
	lifetime = 1.6
	explosiveness = 0.0
	emitting = false
	local_coords = false
	fixed_fps = 0
	interpolate = false
	var way := ShaderMaterial.new()
	way.shader = preload("res://shaders/sparks.gdshader")
	process_material = way
	var look := ShaderMaterial.new()
	look.shader = preload("res://shaders/spark.gdshader")
	draw_pass_1 = QuadMesh.new()
	material_override = look
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-10, -40, -10), Vector3(view.level.w + 20, 80, view.level.h + 20))
	add_to_group("sparks")


## One; `size`: 1 is a spark of a shot.
func throw(kind: int, at: Vector3, v: Vector3, seconds: float, size := 1.0, color := Color.WHITE) -> void:
	_emit(kind, at, v, seconds, size, color, _floor(at))


func _floor(at: Vector3) -> float:
	var c := _view.level.cell_at(at)
	return _view.level.floor_h[c] if c >= 0 and _view.level.region[c] >= 0 else at.y - 50.0


func _emit(kind: int, at: Vector3, v: Vector3, seconds: float, size: float, color: Color, below: float) -> void:
	emit_particle(Transform3D(Basis.IDENTITY, at), v, color, Color(float(kind) + clampf(size, 0.05, 1.9) * 0.5, below, clampf(seconds / lifetime, 0.05, 1.0), _dice.randf()), HOW)


func burst(kind: int, count: int, at: Vector3, speed: float, seconds: float, size := 1.0, color := Color.WHITE) -> void:
	var below := _floor(at)
	for i in count:
		var way := Vector3(_dice.randf_range(-1, 1), _dice.randf_range(-0.3, 1.3), _dice.randf_range(-1, 1)).normalized()
		_emit(kind, at, way * speed * _dice.randf_range(0.35, 1.5), seconds * _dice.randf_range(0.5, 1.2), size * _dice.randf_range(0.6, 1.3), color, below)


## Dust and splinters out of a wall, in the light that falls there.
func grit(count: int, at: Vector3, speed: float, tone := Color(0.4, 0.37, 0.34)) -> void:
	var light := _view.lamps.sum(at, _view.time)
	burst(GRIT, count, at, speed, 1.1, 1.0, Color(tone.r * light.r, tone.g * light.g, tone.b * light.b))


## In the place of an ember.
func ember(at: Vector3, v: Vector3, seconds: float, size: float) -> void:
	var below := _floor(at)
	for i in 2:
		var off := Vector3(_dice.randf_range(-0.8, 0.8), _dice.randf_range(-0.4, 0.8), _dice.randf_range(-0.8, 0.8))
		_emit(SPARK, at, v * _dice.randf_range(0.6, 1.5) + off, seconds * _dice.randf_range(0.6, 1.2), maxf(size, 0.5), Color.WHITE, below)


## What a shot tears out of a wall.
func chip(at: Vector3, out: Vector3, many: int) -> void:
	var below := _floor(at)
	for i in many:
		var way := out * _dice.randf_range(1.5, 5.0) + Vector3(_dice.randf_range(-2, 2), _dice.randf_range(-1, 2.6), _dice.randf_range(-2, 2))
		_emit(SPARK, at, way, _dice.randf_range(0.2, 0.6), 0.7, Color.WHITE, below)
	grit(many, at, 2.2)
