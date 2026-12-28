class_name Thing
extends Canister
## What stands about in a level and answers when it is shot or used: data/objects.json. `hp`: it breaks then, `fuse`:
## it burns so many seconds before it blows up, `burns`: and leaves a fire for as long, `breaks`: a crate, what is in it
## falls out, `dies`: it stays there broken, `stump`: only so high; `shards`: [how far they fly, how much they hurt],
## `steams`: so many seconds hot gas comes out. `hangs`: from the ceiling, it sways. `gives`: once, to who presses "use",
## `opens`: then what is in it falls out. `body`: somebody dead; one walks over it, it can be searched and shot to pieces, `talks`: not yet dead. `hatches`: who comes out when the player is near; shot before that, nobody does.

const REACH := 1.5  # of a hand
const SHARES := 2.2  # metres between two of a kind that make do with one lamp
const GALLOWS := 3.7  # metres; so high is the arm that somebody hangs from under the open sky

static var _all := {}

var id := ""
var def := {}
var inside := ""  # what a crate holds
var spent := false
var searched := false
var greeted := false  # the player has been told what it is
var _b: Battle
var _swing := Vector2.ZERO  # how far the feet of the hanging one are from their place
var _speed := Vector2.ZERO
var _drip := randf_range(0.5, 4.0)
var _hook := Vector3.ZERO
var _flame: Billboard
var _glass: MeshInstance3D
var _shares := false  # its neighbour has the lamp


static func knows(which: String) -> bool:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/objects.json"))
	return _all.has(which)


static func make(which: String, at: Vector3, b: Battle, holds := "", degrees := NAN) -> Thing:
	knows(which)
	var t := Thing.new()
	t._b = b
	t.id = which
	t.def = _all[which]
	t.inside = holds
	var look: String = t.def.get("looks", which)
	t.setup("res://assets/sprites/%s.png" % look, int(t.def.get("frames", 1)), Pickup.FINE)
	t.embody(look, t._turned(at) if is_nan(degrees) else deg_to_rad(degrees))
	if t.solid:
		t.solid.suit(which, b.level.place)
	t.glowing(float(t.def.get("glow", 0.0)))
	if look == "tank" and t.solid:
		t._glaze()
	t.radius = t.def.get("radius", 0.0)
	t.height = t.def.get("height", 0.0)
	t.hp = t.def.get("hp", INF)
	t.position = at
	if t.def.has("hatches"):
		t._drip = 0.1
	if t.def.has("hangs"):
		t.position.y = at.y + GALLOWS - 3.0 if b.level.sky_over(b.level.cell_at(at)) else b.level.ceil_h[b.level.cell_at(at)] - 3.0
		t._hook = t.position
	if t.def.has("flame"):
		t._flame = Billboard.new().setup("res://assets/sprites/flame.png", 8).as_wide(t.def["flame"]).glowing(1.0)
		t._flame.position.y = 0.72
		t.add_child(t._flame)
	return t


## Stations and lamps look away from the wall behind them, crates stand nearly straight, the rest as it happens.
func _turned(at: Vector3) -> float:
	if def.has("sells"):  # it faces who comes from the start
		return atan2(_b.level.start.x - at.x, _b.level.start.z - at.z)
	var chance := fmod(absf(at.x * 7.3 + at.z * 3.1), 1.0)
	if not (def.has("gives") or def.has("wall") or def.has("back") or id == "post"):
		return (chance - 0.5) * 0.5 if id == "box" else chance * TAU
	var best := 0.0
	var most := -1.0
	for i in 8:
		var way := Vector3(sin(i * PI / 4), 0, cos(i * PI / 4))
		var room := 0.0
		while room < 6.0 and _b.level.is_open(at + Vector3(0, 0.5, 0) + way * (room + 0.25)):
			room += 0.25
		if room > most + (0.3 if i % 2 else 0.0):
			most = room
			best = i * PI / 4
	return best


## The glass round the one in the tank.
func _glaze() -> void:
	var tube := CylinderMesh.new()
	tube.top_radius = 0.33
	tube.bottom_radius = 0.33
	tube.height = 1.6
	tube.radial_segments = 20
	tube.rings = 1
	tube.cap_top = false
	tube.cap_bottom = false
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.12, 0.75, 0.3, 0.34)
	tube.material = m
	_glass = MeshInstance3D.new()
	_glass.mesh = tube
	_glass.position.y = 1.06
	_glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glass.visibility_range_end = Solid.NEAR
	add_child(_glass)


func hit(damage: float, delay := 0.0) -> void:
	if def.has("hangs"):
		var away := Vector2(position.x - _b.player.pos.x, position.z - _b.player.pos.z).normalized()
		_speed = (_speed + away * minf(damage, 40.0) * 0.045).limit_length(2.6)
		flash_white()
		_b.gore(position + Vector3(0, 1.0, 0), Vector3(away.x, 0, away.y), 3)
		return
	if is_inf(hp) or spent:
		return
	if def.has("body"):
		var from := Vector3(position.x - _b.player.pos.x, 0, position.z - _b.player.pos.z).normalized()
		_b.gore(position + Vector3(0, minf(height, 1.3) * 0.8, 0), from, 3)
	hp -= damage
	flash_white()
	if hp <= 0.0 and fuse < 0.0:
		fuse = delay + float(def.get("fuse", 0.0))


## In a row of the same things every second one shines for its neighbour too: each lamp costs time in every picture.
func _lit_beside() -> bool:
	if _b.level.lamp_gap <= 0.0:
		return false
	for c in _b.canisters:
		if c is Thing and c != self and (c as Thing).id == id and c._lamp and c.position.distance_to(position) < SHARES:
			return true
	return false


func tick(dt: float, view: LevelView) -> bool:
	if not placed:
		quiet = not (def.has("hangs") or def.has("hatches") or def.has("flame") or view.level.region_at(position + Vector3.UP * 0.5) == null or view.level.region_at(position + Vector3.UP * 0.5).mover)
		_shares = _lit_beside()
	placed = true
	fade_white(dt)
	if def.has("hangs"):
		_sway(dt)
	else:
		position.y = view.level.floor_h[view.level.cell_at(position)]
	if def.has("light") and not _lamp and not spent and not _shares:
		var l: Array = def["light"]
		var over := 0.45 if def.has("wall") and height < 1.2 else 0.0  # not in the white top of a desk
		_lamp = view.lamps.small(position + Vector3.UP * minf(height + over, 1.9), Color(l[0], l[1], l[2]), l[3], l[4], l[5], view.level.room[view.level.cell_at(position)])
		if view.level.lamp_gap > 0.0:
			_lamp.node.distance_fade_enabled = true  # so small a light is not seen from far
			_lamp.node.distance_fade_begin = 16.0
			_lamp.node.distance_fade_length = 6.0
	view.shine_on(self, position + Vector3.UP * 0.5)
	if def.has("hatches") and not spent and fuse < 0.0:
		_drip -= dt
		if solid and id == "cocoon":  # it breathes, faster when somebody comes
			var near := _b.far(position) < 7.0
			var k := sin(view.time * (9.0 if near else 2.2) + position.x) * (0.05 if near else 0.025)
			solid.scale = Vector3(1.0 + k, 1.0 - k * 0.6, 1.0 + k)
		if _drip <= 0.0:
			_drip = 0.2
			if _b.player.alive and _b.far(position) < 3.0 and view.level.sees(_b.player.eye(), position + Vector3.UP):
				_b.hatch(self)
				return false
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
	if solid:  # the whole body leans on its chain
		var lean := Vector2(_swing.y, -_swing.x) / 3.0
		solid.position = Vector3(-_swing.x, 0.0, -_swing.y) * 0.5 + Vector3(0, 3, 0)
		solid.basis = Basis(Vector3(1, 0, 0), -lean.x) * Basis(Vector3(0, 0, 1), -lean.y) * Basis(Vector3.UP, _hook.x)
		solid.translate_object_local(Vector3(0, -3, 0))
	_drip -= dt
	if _drip <= 0.0 and _b.far(position) < 16.0:
		_drip = randf_range(1.2, 5.0)
		_b.litter.toss(Litter.DROP, position + Vector3(0, 0.3, 0), Vector3.ZERO, 2.0)


## Broken for good, but it stays where it is.
func put_down(view: LevelView) -> void:
	spent = true
	height = def.get("stump", height)
	if _glass:
		_glass.visible = false
	fuse = -1.0
	show_frame(1)
	glowing(0.0)
	put_out(view)
