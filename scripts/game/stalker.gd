class_name Stalker
extends Enemy
## Nobody sees it: the air bends where it goes, and it leaves its tracks. When it strikes, is hit or burns, it shows.

const PLAIN := preload("res://shaders/sprite.gdshader")
const BENT := preload("res://shaders/veil.gdshader")

var veil := 1.0  # 1: only the air is bent
var _shown := 0.0  # seconds it still shows itself
var _strides := 0.0
var _was := Vector3.INF
var _foot := 1.0


func tick(dt: float) -> void:
	super(dt)
	_shown -= dt
	if state >= WIND or burning > 0.0 or held:
		_shown = maxf(_shown, float(def["shows"]))
	var to := 0.0 if _shown > 0.0 or not alive() else 1.0
	veil = move_toward(veil, to, dt * (6.0 if to == 0.0 else 1.6))
	_dress()
	_leave_tracks()


func hit(damage: float, delay := 0.0) -> void:
	_shown = float(def["shows"])
	super(damage, delay)


func _dress() -> void:
	if beast:
		if alive() or veil > 0.0:
			beast.veiled(veil)
		return
	var look: Shader = BENT if veil > 0.01 else PLAIN
	if mat.shader != look:
		mat.shader = look
	if look == BENT:
		tell("veil", veil)


func _leave_tracks() -> void:
	if _was == Vector3.INF:
		_was = position
	_strides += Vector2(position.x - _was.x, position.z - _was.z).length()
	_was = position
	if _strides < 0.8 or not alive():
		return
	_strides = 0.0
	_foot = -_foot
	var level := _battle.level
	var c := level.cell(position.x, position.z)
	if c < 0 or level.region[c] < 0 or position.y > level.floor_h[c] + 0.1 or level.legend[level.kind[c]].has("hurt"):
		return
	var f := Vector2.from_angle(angle)
	_battle.litter.mark(Litter.STEPS, Vector3(position.x - f.y * 0.12 * _foot, level.floor_h[c], position.z + f.x * 0.12 * _foot), Vector3.UP, 0.8, 0.8, -angle - PI / 2)
	_battle.noise("step", position, 0.55, 0.7)
