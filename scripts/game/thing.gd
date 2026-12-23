class_name Thing
extends Canister
## What stands about in a level and answers when it is shot or used: data/objects.json. `hp`: it breaks then, `fuse`:
## it burns so many seconds before it blows up, `burns`: and leaves a fire for as long, `breaks`: a crate, what is in it
## falls out, `dies`: it stays there broken. `hangs`: from the ceiling, it sways. `gives`: once, to who presses "use".

const REACH := 1.5  # of a hand

static var _all := {}

var id := ""
var def := {}
var inside := ""  # what a crate holds
var spent := false
var greeted := false  # the player has been told what it is
var _b: Battle
var _swing := Vector2.ZERO  # how far the feet of the hanging one are from their place
var _speed := Vector2.ZERO
var _drip := randf_range(0.5, 4.0)
var _hook := Vector3.ZERO
var _flame: Billboard
var _placed := false


static func knows(which: String) -> bool:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/objects.json"))
	return _all.has(which)


static func make(which: String, at: Vector3, b: Battle, holds := "") -> Thing:
	knows(which)
	var t := Thing.new()
	t._b = b
	t.id = which
	t.def = _all[which]
	t.inside = holds
	t.setup("res://assets/sprites/%s.png" % which, int(t.def.get("frames", 1)), Pickup.FINE).glowing(float(t.def.get("glow", 0.0)))
	t.radius = t.def.get("radius", 0.0)
	t.height = t.def.get("height", 0.0)
	t.hp = t.def.get("hp", INF)
	t.position = at
	if t.def.has("hangs"):
		t.position.y = b.level.ceil_h[b.level.cell(at.x, at.z)] - 3.0
		t._hook = t.position
	if t.def.has("flame"):
		t._flame = Billboard.new().setup("res://assets/sprites/flame.png", 8).as_wide(t.def["flame"]).glowing(1.0)
		t._flame.position.y = 0.72
		t.add_child(t._flame)
	return t


func hit(damage: float, delay := 0.0) -> void:
	if def.has("hangs"):
		var away := Vector2(position.x - _b.player.pos.x, position.z - _b.player.pos.z).normalized()
		_speed = (_speed + away * minf(damage, 40.0) * 0.045).limit_length(2.6)
		flash_white()
		_b.gore(position + Vector3(0, 1.0, 0), Vector3(away.x, 0, away.y), 3)
		return
	if is_inf(hp) or spent:
		return
	hp -= damage
	flash_white()
	if hp <= 0.0 and fuse < 0.0:
		fuse = delay + float(def.get("fuse", 0.0))


func tick(dt: float, view: LevelView) -> bool:
	if fuse < 0.0 and _lamp == null and _placed and _b.far(position) > 30.0:
		return false  # nobody sees it
	_placed = true
	fade_white(dt)
	if def.has("hangs"):
		_sway(dt)
	else:
		position.y = view.level.floor_h[view.level.cell(position.x, position.z)]
	if def.has("light") and not _lamp and not spent:
		var l: Array = def["light"]
		_lamp = view.lamps.small(position + Vector3.UP * minf(height, 1.9), Color(l[0], l[1], l[2]), l[3], l[4], l[5], view.level.room[view.level.cell(position.x, position.z)])
	view.shine_on(self, position + Vector3.UP * 0.5)
	if _flame:
		_flame.show_frame(int(view.time * 11.0 + _hook.x) % 8)
	if fuse < 0.0:
		return false
	fuse -= dt
	if def.has("fuse"):  # it burns already
		show_frame(1)
		_drip -= dt
		if _drip <= 0.0 or _drip > 0.1:
			_drip = 0.07
			_b.litter.toss(Litter.EMBER, position + Vector3(0.1, 0.95, 0), Vector3(randf_range(-0.8, 0.8), randf_range(1.5, 3.5), randf_range(-0.8, 0.8)), 0.6, 1.0, 1.0)
			view.flash(position + Vector3.UP * 1.1, 3.0, Color(1.2, 0.5, 0.12), 0.1)
	return fuse <= 0.0


## A pendulum on a chain.
func _sway(dt: float) -> void:
	_speed += (-_swing * 7.0 - _speed * 0.35) * dt
	_swing += _speed * dt
	position = _hook + Vector3(_swing.x, 0.0, _swing.y) * 0.5
	_drip -= dt
	if _drip <= 0.0 and _b.far(position) < 16.0:
		_drip = randf_range(1.2, 5.0)
		_b.litter.toss(Litter.DROP, position + Vector3(0, 0.3, 0), Vector3.ZERO, 2.0)


## Broken for good, but it stays where it is.
func put_down(view: LevelView) -> void:
	spent = true
	fuse = -1.0
	show_frame(1)
	glowing(0.0)
	put_out(view)
