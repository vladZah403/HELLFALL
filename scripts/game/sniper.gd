class_name Sniper
extends Enemy
## Stands far off and aims with a red ray that follows the player. Just before the shot the ray stands still and turns
## white: who steps aside then is not hit. A hit on it breaks its aim.

const FOLLOWS := 3.2  # how fast its ray comes after the player: who runs across is behind it already

var _beam: MeshInstance3D
var _dir := Vector3.ZERO  # where its ray goes
var _locked := false


func tick(dt: float) -> void:
	super(dt)
	if state == WIND and not _locked and _veiled():
		_set_state(CHASE)  # the sand has taken its mark
	if state == WIND:
		_take_aim(dt)
	else:
		_locked = false
		_dir = Vector3.ZERO
	_draw_ray()


func _veiled() -> bool:
	return _battle.level.veiled(chest(), foe.chest() if foe else _battle.player.eye(), _battle.time)


## The end of its barrel, or its own middle when that is in a wall.
func _from() -> Vector3:
	var end := muzzle()
	var mid := Vector3(position.x, end.y, position.z)
	return end if _battle.level.sees(mid, end) else mid


func _take_aim(dt: float) -> void:
	if _t > _part("wind") - float(def["lock"]):
		if not _locked:
			_locked = true
			_battle.noise("lock", _from(), 0.9)
		return
	var at := foe.chest() if foe else _battle.player.pos + Vector3(0, 1.05, 0)
	var want := (at - _from()).normalized()
	_dir = want if _dir == Vector3.ZERO else _dir.lerp(want, 1.0 - exp(-FOLLOWS * 2.0 * dt)).normalized()


func _reach(from: Vector3) -> float:
	return float(_battle.level.ray(from, _dir, 70.0).get("t", 70.0))


func _strike(_to: Vector2, _far: float) -> void:
	var from := _from()
	var far := _reach(from)
	var damage := float(def["damage"]) * randf_range(0.9, 1.1)
	if foe:
		if _meets(from, far, foe.position, foe.radius + 0.1, foe.height):
			foe.provoke(self)
			foe.hit(damage * 1.5)
	elif _meets(from, far, _battle.player.pos, Player.RADIUS + 0.05, Player.TALL):
		_battle.player.damage(damage, position)
	_battle.sniped(from, from + _dir * far, _battle.level.ray(from, _dir, 70.0))


## Whether its shot goes through somebody who stands at `at`.
func _meets(from: Vector3, far: float, at: Vector3, wide: float, tall: float) -> bool:
	var flat := Vector2(_dir.x, _dir.z)
	var t := Vector2(at.x - from.x, at.z - from.z).dot(flat) / maxf(flat.length_squared(), 0.0001)
	var p := from + _dir * t
	return t > 0.0 and t < far + wide and Vector2(p.x - at.x, p.z - at.z).length() < wide and p.y > at.y - 0.05 and p.y < at.y + tall + 0.05


## It has a long gun and needs not come near: it stands where it sees the player, and backs away from who comes close.
func _walk_to(to: Vector2, far: float, dt: float) -> void:
	if far >= float(def["keep"]) and _veiled():
		return  # it waits until the sand has gone by
	if far < float(def["keep"]) or not _sees():
		super(to, far, dt)
		return
	_face(to.angle(), dt)


func _draw_ray() -> void:
	if state != WIND or _dir == Vector3.ZERO:
		if _beam:
			_beam.visible = false
		return
	if not _beam:
		_beam = MeshInstance3D.new()
		_beam.mesh = QuadMesh.new()
		(_beam.mesh as QuadMesh).center_offset = Vector3(0.5, 0, 0)
		_beam.material_override = ShaderMaterial.new()
		(_beam.material_override as ShaderMaterial).shader = preload("res://shaders/ray.gdshader")
		_beam.top_level = true
		_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_beam.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(3, 2, 2))
		add_child(_beam)
	var from := _from()
	var far := _reach(from)
	var across := _dir.cross(Vector3.UP).normalized()
	_beam.global_transform = Transform3D(Basis(_dir * far, across.cross(_dir) * (0.06 if _locked else 0.032), across), from)
	(_beam.material_override as ShaderMaterial).set_shader_parameter("light", Color(3.0, 1.6, 1.3) if _locked else Color(1.6, 0.05, 0.03) * (0.5 + 0.5 * wound()))
	_beam.visible = visible
