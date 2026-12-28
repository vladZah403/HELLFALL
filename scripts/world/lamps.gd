class_name Lamps
extends Node3D
## The lights of a level: its lamps, what glows by itself, the flashes of a fight.
## A level can list its lamps under "lights": {at, color, power, reach, and if wanted: to and cone (it shines
## there), shadow, fx, in (a cell of its room, when it hangs in a wall), halo, beam and blades (see Glare), extra}. A room without any, or only with extra ones, gets them from the
## map: the lamps in its ceiling, its acid, else one in the middle. Under the open sky a low sun shines, and the lightning.

const FLASHES := 8
const FAR := 44.0  # metres; lamps farther away are off
const NEAR := 6.5  # so far the player sees even where no lamp shines
const CEILINGS := ["ceil_lamp", "ceil_lab_lamp"]
const GLOWS := {"acid": [Color(0.26, 1.0, 0.1), 2.6, 6.5], "coolant": [Color(0.16, 0.7, 1.0), 2.6, 6.5], "slag": [Color(1.0, 0.3, 0.04), 6.0, 8.5], "ichor": [Color(1.0, 0.1, 0.05), 2.6, 6.5]}  # colour, power, reach
const WALLS := {"wall_furnace": [Color(1.0, 0.4, 0.07), 7.0, 7.5], "wall_cryo": [Color(0.1, 0.72, 0.95), 3.4, 6.5], "wall_tech": [Color(0.1, 0.85, 0.55), 2.0, 5.0]}  # these shine too: a lamp for every 3 metres
const CEILING := {"forge": Color(0.44, 0.36, 1.0)}  # over the fire the lamps are cold
const SUN := Color(1.0, 0.4, 0.13)
const SNOW_SUN := Color(0.42, 0.52, 0.76)
const SUN_WAY := Vector3(-0.66, -0.46, -0.42)  # the way its light goes
const SHADE := Color(0.42, 0.42, 1.3)  # what the sky gives where the sun does not reach
const PALE := Color(0.3, 0.35, 0.46)  # and under a sky full of snow
const BOLT := Color(0.62, 0.72, 1.0)
const SMALL := "ffa040"  # the lamps on the walls
const DARK := 1.1  # places with less light than that get one
const GREY := {"dock": Color(0.42, 0.38, 1.0), "lab": Color(0.4, 0.7, 1.0), "plateau": Color(0.75, 0.5, 0.42), "forge": Color(1.0, 0.52, 0.26), "ice": Color(0.42, 0.66, 1.0), "hell": Color(1.0, 0.3, 0.2)}

var level: Level
var _own := Config.of("look")
var all: Array[Lamp] = []
var _rooms := {}  # room -> its lamps
var _faints := {}  # region -> [what beats with its lamps, what is always there]
var _flashes: Array[OmniLight3D] = []
var _turn := 0
var effects := false  # see LevelView.effects
var _seen_from := Vector3.INF
var _next := 0.0  # when the shadows are given out again
var _near: OmniLight3D
var _sun: DirectionalLight3D
var _bolt: DirectionalLight3D


class Lamp:
	var node: Light3D
	var at := Vector3.ZERO
	var color := Color.WHITE
	var power := 1.0
	var reach := 8.0
	var fx := ""
	var phase := 0.0
	var shadow := false
	var sos := false  # it shines only while there is no current
	var room := 0
	var halo := 0.0  # metres of shine round it
	var beam: Array = []  # its light in the dust, see Glare
	var blades := 0  # of the fan before it
	var swing := 0.0  # it hangs loose
	var spin := 0.0  # turns a second of the pattern it throws
	var rest := Basis.IDENTITY


## `doors`: what hangs over them, [where, colour, how it shines, room].
func setup(l: Level, doors: Array) -> void:
	level = l
	var done := {}  # rooms that have their own
	for d: Dictionary in level.lights:
		var lamp := _listed(d)
		if not d.get("extra", false):
			done[lamp.room] = true
	for r in level.regions:
		var c := r.cells[0]
		if level.room[c] < 0 or done.has(level.room[c]):
			continue
		if level.legend[r.kind].get("ceil_tex", "") in CEILINGS:
			_hang(r, _middle(r.cells), 1.0, CEILING.get(level.music, tint(r))).halo = 2.4
	var lit := {}
	for lamp in all:
		lit[lamp.room] = true
	for r in level.regions:
		var c := r.cells[0]
		if level.room[c] < 0 or r.mover or done.has(level.room[c]):
			continue
		var glow: String = level.legend[r.kind].get("floor_tex", "")
		if GLOWS.has(glow):
			for p in _spread(r, 5.0):
				_make(Vector3(p.x, level.floor_h[c] + 0.9, p.y), GLOWS[glow][0], GLOWS[glow][1], GLOWS[glow][2], r.fx, r.phase, level.room[c])
		elif not lit.has(level.room[c]) and not level.sky_over(c) and r.cells.size() > 3:
			for p in _spread(r, 7.0):
				_hang(r, p, 0.7, tint(r))
	_under_slabs()
	_open_sky()
	_from_walls()
	if level.lamp_gap > 0.0:
		_thin_out(level.lamp_gap)
	for d: Array in doors:
		small(d[0], d[1], 2.2, 4.5, d[2], d[3]).halo = 0.9
	_near = OmniLight3D.new()
	_near.omni_range = NEAR
	_near.omni_attenuation = 0.6
	_near.light_energy = _own["near"]
	_near.light_color = Color(0.86, 0.9, 1.0)
	_near.light_specular = 0.0
	_near.light_volumetric_fog_energy = 0.0
	add_child(_near)
	for i in FLASHES:
		var f := OmniLight3D.new()
		f.visible = false
		f.light_specular = 0.6
		f.light_volumetric_fog_energy = 0.0  # so short that it would only leave a trail
		add_child(f)
		_flashes.append(f)


## Every lamp that reaches a place costs time there: the strong ones stay, those near them go.
func _thin_out(gap: float) -> void:
	var by_power := all.slice(level.lights.size())
	by_power.sort_custom(func(a: Lamp, b: Lamp) -> bool: return a.power > b.power)
	var kept: Array[Lamp] = []
	for lamp: Lamp in by_power:
		if kept.any(func(k: Lamp) -> bool: return k.room == lamp.room and absf(k.at.y - lamp.at.y) < 2.5 and Vector2(k.at.x - lamp.at.x, k.at.z - lamp.at.z).length() < gap):
			put_out(lamp)
		else:
			kept.append(lamp)


## Where the lamps of a room leave it dark, small ones hang on its walls. `spots`: where they can [frame on the
## wall, own (its second number is the room)]; -> those that have one now, with its colour and how it shines.
func fill(spots: Array) -> Array:
	var out := []
	var free := {}
	for s: Array in spots:
		if not free.has(s[1].y):
			free[s[1].y] = []
		free[s[1].y].append(s)
	for room: int in free:
		while true:
			var darkest: Array = []
			var least := DARK
			for s: Array in free[room]:
				var c := sum(s[0] * Vector3(0, -0.6, 1.5), 0.0)
				var k := maxf(c.r, maxf(c.g, c.b))
				if k < least:
					least = k
					darkest = s
			if darkest.is_empty():
				break
			var at: Transform3D = darkest[0]
			var r := level.region_at(at * Vector3(0, 0, 0.5))
			var color := SMALL
			if minf(r.light.r, minf(r.light.g, r.light.b)) < 0.6 * maxf(r.light.r, maxf(r.light.g, r.light.b)):  # a room of one colour keeps it
				color = tint(r).linear_to_srgb().to_html(false)
			var how := "flicker" if out.size() % 5 == 3 else ""
			small(at * Vector3(0, 0, 0.35), Color(color), 3.0, 7.0, how, room).halo = 0.9
			out.append(darkest + [color + ("~" + how if how != "" else "")])
			free[room] = free[room].filter(func(s: Array) -> bool: return s[0].origin.distance_to(at.origin) > 3.5)
	return out


## What shines in a wall lights the room before it; the lamp is in the wall, nothing keeps its light in.
func _from_walls() -> void:
	var parts := {}  # [room, texture, square] -> [cells, floor of the room]
	for c in level.w * level.h:
		var tex: String = level.legend[level.kind[c]].get("wall", "")
		if level.region[c] >= 0 or not WALLS.has(tex):
			continue
		for d in LevelView.WALL_DIRS:
			var n := level.cell(c % level.w + 0.5 + d.x, level.row(c) + 0.5 + d.y)
			if n < 0 or level.room[n] < 0:
				continue
			var key := [level.room[n], tex, Vector2i((c % level.w) / 3, (level.row(c)) / 3)]
			if not parts.has(key):
				parts[key] = [PackedInt32Array(), level.floor_h[n]]
			if not c in parts[key][0]:
				parts[key][0].append(c)
	for key: Array in parts:
		var middle := _middle(parts[key][0])
		var own: Array = WALLS[key[1]]
		_make(Vector3(middle.x, parts[key][1] + 1.7, middle.y), own[0], own[1], own[2], "fire" if key[1] == "wall_furnace" else "", middle.x * 3.1 + middle.y, key[0])


## The lamps of a high hall do not reach under its galleries: there it has its own, low ones.
func _under_slabs() -> void:
	var parts := {}
	for c in level.deck:
		if level.under_deck(c) and level.room[c] >= 0 and level.ceil_h[c] - level.floor_h[c] > 2.0:
			var key := [level.region[c], Vector2i((c % level.w) / 6, level.row(c) / 6)]
			if not parts.has(key):
				parts[key] = PackedInt32Array()
			parts[key].append(c)
	for key: Array in parts:
		if parts[key].size() < 5:
			continue
		var c: int = parts[key][parts[key].size() / 2]
		var r := level.regions[key[0]]
		var p := level.mid(c)
		_make(Vector3(p.x, level.ceil_h[c] - 0.8, p.y), tint(r), 1.6, 7.5, r.fx, r.phase + p.x, level.room[c]).halo = 0.9


## A lamp that only shines on what is near.
func small(at: Vector3, color: Color, power: float, reach: float, fx: String, room: int) -> Lamp:
	return _make(at, color.srgb_to_linear(), power, reach, fx, at.x + at.z, room)


func put_out(lamp: Lamp) -> void:
	all.erase(lamp)
	(_rooms[lamp.room] as Array).erase(lamp)
	lamp.node.queue_free()


func _open_sky() -> void:
	var under := 0
	for r in level.regions:
		var c := r.cells[0]
		if level.sky_over(c) and level.room[c] >= 0:
			under |= LevelView.layer(level.room[c])
	if under == 0:
		return
	_sun = _far_light(SNOW_SUN if level.haze == "snow" else SUN, SUN_WAY, under)
	_sun.light_energy = _own["sun"]
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = 55.0
	_bolt = _far_light(BOLT, Vector3(0.35, -0.85, 0.3), under)


func _far_light(color: Color, way: Vector3, rooms: int) -> DirectionalLight3D:
	var d := DirectionalLight3D.new()
	d.light_color = color.linear_to_srgb()
	d.light_cull_mask = rooms
	d.basis = Basis.looking_at(way.normalized())
	d.shadow_bias = 0.05
	d.shadow_normal_bias = 1.2
	d.shadow_blur = 0.6
	add_child(d)
	return d


## The sun does not reach a place in the shade of a rock.
func _sunny(p: Vector3) -> bool:
	return level.is_sky(level.ray(p + Vector3(0, 0.3, 0), -SUN_WAY.normalized(), 60.0))


func _middle(cells: PackedInt32Array) -> Vector2:
	var sum := Vector2.ZERO
	for c in cells:
		sum += Vector2(c % level.w + 0.5, level.row(c) + 0.5)
	return sum / cells.size()


## Points all over a region, one for each square of `every` metres it has a part in.
func _spread(r: Level.Region, every: float) -> Array[Vector2]:
	var parts := {}
	for c in r.cells:
		var key := Vector2i(floori((c % level.w) / every), floori((level.row(c)) / every))
		if not parts.has(key):
			parts[key] = PackedInt32Array()
		parts[key].append(c)
	var out: Array[Vector2] = []
	for key: Vector2i in parts:
		var middle := _middle(parts[key])
		var c := level.cell(middle.x, middle.y)
		if parts[key].size() * 3.0 > every or out.is_empty():
			if c >= 0 and r.cells[0] >= level.deck:
				c += level.deck
			out.append(middle if c >= 0 and level.region[c] >= 0 else Vector2(parts[key][0] % level.w + 0.5, level.row(parts[key][0]) + 0.5))
	return out


func _hang(r: Level.Region, p: Vector2, k: float, color: Color) -> Lamp:
	var c := r.cells[0]
	var tall := level.ceil_h[c] - level.floor_h[c]
	var bright := (r.light.get_luminance() + maxf(r.light.r, maxf(r.light.g, r.light.b))) / 2  # red and blue look darker than they are
	return _make(Vector3(p.x, level.ceil_h[c] - minf(0.5, tall * 0.15), p.y), color, bright * k * (1.4 + tall * 0.75), 4.0 + tall * 1.7, r.fx, r.phase, level.room[c])


func _listed(d: Dictionary) -> Lamp:
	var at := Vector3(d["at"][0], d["at"][1], d["at"][2])
	if d.has("in") and not _own["shapes"]:  # the wall has no opening for it
		at = at.move_toward(Vector3(d["to"][0], d["to"][1], d["to"][2]), 1.9)
	var inside: Array = d.get("in", [at.x, at.z])
	var c := level.cell(inside[0], inside[1])
	var lamp := _make(at, Color(d["color"]).srgb_to_linear(), d["power"], d["reach"], d.get("fx", ""), at.x + at.z, level.room[c], d.get("to", []), d.get("cone", 50.0))
	lamp.shadow = d.get("shadow", false)
	lamp.halo = d.get("halo", 0.0)
	lamp.beam = d.get("beam", [])
	lamp.blades = d.get("blades", 0)
	lamp.sos = d.get("sos", false)
	lamp.swing = d.get("swing", 0.0)
	lamp.rest = lamp.node.basis
	lamp.spin = d.get("spin", 0.0)
	if d.has("pattern"):  # drawn only while it throws shadows
		lamp.node.light_projector = load("res://assets/patterns/%s.png" % d["pattern"])
		lamp.shadow = true
	return lamp


func _make(at: Vector3, color: Color, power: float, reach: float, fx: String, phase: float, room: int, to := [], cone := 50.0) -> Lamp:
	var lamp := Lamp.new()
	if to.is_empty():
		var o := OmniLight3D.new()
		o.omni_range = reach
		o.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
		lamp.node = o
	else:
		var s := SpotLight3D.new()
		s.spot_range = reach
		s.spot_angle = cone
		s.spot_angle_attenuation = 0.7
		lamp.node = s
	add_child(lamp.node)
	lamp.node.position = at
	if not to.is_empty():
		var way := (Vector3(to[0], to[1], to[2]) - at).normalized()
		lamp.node.basis = Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT)
	lamp.node.light_color = color.linear_to_srgb()
	lamp.node.light_energy = power
	lamp.node.light_cull_mask = LevelView.layer(room)
	lamp.node.shadow_bias = 0.06
	lamp.node.shadow_normal_bias = 1.2
	lamp.node.shadow_blur = 0.8
	lamp.node.light_volumetric_fog_energy = 0.0
	lamp.at = at
	lamp.color = color
	lamp.power = power
	lamp.reach = reach
	lamp.fx = fx
	lamp.phase = phase
	lamp.room = room
	all.append(lamp)
	if not _rooms.has(room):
		_rooms[room] = []
	_rooms[room].append(lamp)
	return lamp


## The colour of a region's light, stronger than on the map; grey light takes the colour of the level.
func tint(r: Level.Region) -> Color:
	var top := maxf(r.light.r, maxf(r.light.g, maxf(r.light.b, 0.01)))
	var c := Color(r.light.r / top, r.light.g / top, r.light.b / top)
	if 1.0 - minf(c.r, minf(c.g, c.b)) < 0.16:
		return GREY.get(level.music, GREY["dock"])
	return Color(pow(c.r, 2.5), pow(c.g, 2.5), pow(c.b, 2.5))


## The faint light that is everywhere in a region.
func faint(r: Level.Region, time: float) -> Color:
	if not _faints.has(r):  # what never changes is worked out once: this is asked hundreds of times a picture
		var k: float = _own["faint"][level.music] * r.light.get_luminance()
		if level.sky_over(r.cells[0]):
			_faints[r] = [(PALE if level.haze == "snow" else SHADE) * k * float(_own["sky_light"]), Color(0, 0, 0)]
		else:
			_faints[r] = [tint(r) * k, Color(0.35, 0.33, 1.0) * float(_own["night"][level.music])]
	var own: Array = _faints[r]
	if night > 0.0:
		return (own[0] + own[1]) * lerpf(1.0, NIGHT, night)
	return own[0] + own[1] if r.fx == "" else own[0] * Level.beat(r.fx, r.phase, time) + own[1]


var dark := 1.0  # how much of the light is left, see Ambushes
var night := 0.0  # 1: the current is gone, the faint light too, and the red lamps for that come on, see Goals
const NIGHT := 0.3  # what is left of the faint light then


## `flashes`: [position, radius, colour, seconds left, seconds in all] of what burns for a moment.
func tick(time: float, eye: Vector3, flashes: Array) -> void:
	_next -= 1.0
	_near.position = eye
	var k := float(_own["lamps"][level.music]) * dark
	_turn += 1
	var whole := eye.distance_to(_seen_from) > 3.0  # the first picture, or the player is elsewhere at once
	if whole or _turn % 6 == 0:
		_seen_from = eye
	for i in all.size():
		var lamp := all[i]
		if not whole and lamp.fx == "" and lamp.swing == 0.0 and lamp.spin == 0.0 and dark == 1.0 and (i + _turn) % 6 != 0:  # it shines as it did
			continue
		var near := eye.distance_to(lamp.at) < FAR
		_mist(lamp, 6.0 if not whole else 600.0)
		if lamp.node.visible != near:
			lamp.node.visible = near
		if lamp.swing > 0.0 and near:
			lamp.node.basis = Basis(Vector3.RIGHT, sin(time * 1.3 + lamp.phase) * 0.16 * lamp.swing) * Basis(Vector3.BACK, cos(time * 1.05 + lamp.phase) * 0.16 * lamp.swing) * lamp.rest
		if lamp.spin != 0.0 and near:
			lamp.node.basis = lamp.rest * Basis(Vector3.BACK, fmod(time * lamp.spin, 1.0) * TAU)
		var now := lamp.power * Level.beat(lamp.fx, lamp.phase, time) * (float(_own["lamps"][level.music]) * night if lamp.sos else k)
		if lamp.fx != "" or absf(lamp.node.light_energy - now) > 0.001:
			lamp.node.light_energy = now
	if _bolt:
		_bolt.light_energy = Level.lightning(time) * float(_own["storm"])
		_bolt.visible = _bolt.light_energy > 0.01
	if _next <= 0.0:
		_next = 20.0
		_give_shadows(eye)
	for i in FLASHES:
		var node := _flashes[i]
		node.visible = i < flashes.size()
		if node.visible:
			var f: Array = flashes[i]
			var c: Color = f[2]
			var top := maxf(c.r, maxf(c.g, maxf(c.b, 0.01)))
			node.position = f[0]
			node.omni_range = float(f[1]) * 1.3
			node.light_color = Color(c.r / top, c.g / top, c.b / top)
			node.light_energy = top * float(f[3]) / float(f[4]) * float(_own["flashes"])


## Its shadow does not know the roofs: indoors it is not seen in the air.
func sun_in_air(k: float) -> void:
	if _sun:
		_sun.light_volumetric_fog_energy = float(_own["mist_sun"]) * k


## How much of a lamp is seen in the air. Fog knows no rooms: a lamp without shadows would shine through the wall into the
## next one, so only those that throw shadows now, and the ones that hang over a cone of dust, are seen there.
func _mist(lamp: Lamp, pace: float) -> void:
	if not lamp.shadow and lamp.beam.is_empty():
		return
	var wanted := minf(0.45, float(_own["mist_lamps"]) / maxf(1.0, lamp.power)) if effects and (lamp.node.shadow_enabled or not lamp.beam.is_empty()) else 0.0
	if lamp.node.light_volumetric_fog_energy != wanted:
		lamp.node.light_volumetric_fog_energy = move_toward(lamp.node.light_volumetric_fog_energy, wanted, 0.02 * pace)


## Only the nearest lamps throw shadows: every one costs six views of the room.
func _give_shadows(eye: Vector3) -> void:
	var near := all.filter(func(l: Lamp) -> bool: return l.shadow and l.node.visible)
	near.sort_custom(func(a: Lamp, b: Lamp) -> bool: return a.at.distance_to(eye) - a.reach < b.at.distance_to(eye) - b.reach)
	for i in near.size():
		var on: bool = i < int(_own["shadows"])
		if near[i].node.shadow_enabled != on:
			near[i].node.shadow_enabled = on


## What the lamps and flashes give at a place, as the eye sees it: 0 dark, 1 full light.
func at(p: Vector3, time: float) -> Color:
	var c := sum(p, time)
	if _sun and level.sky_over(level.cell_at(p)) and not _sunny(p):
		c -= SUN * _sun.light_energy * 0.35
	return (c * 0.5).clamp().linear_to_srgb()


## The same as light: more than 1 is brighter than the picture that it falls on.
func sum(p: Vector3, time: float) -> Color:
	var r := level.region_at(p)
	if not r:
		return Color(0.2, 0.2, 0.2)
	var out := faint(r, time)
	if _sun and level.sky_over(r.cells[0]):
		out += SUN * _sun.light_energy * 0.4
		if _bolt.visible:
			out += BOLT * _bolt.light_energy * 0.6
	var room := level.room[level.cell_at(p)]
	for lamp: Lamp in (_rooms.get(room, []) if room >= 0 else all):
		if lamp.node.visible:
			out += lamp.color * _reaches(lamp.node, p)
	for f in _flashes:
		if f.visible:
			out += f.light_color.srgb_to_linear() * _reaches(f, p)
	return out


func _reaches(node: Light3D, p: Vector3) -> float:
	var reach: float = node.omni_range if node is OmniLight3D else node.spot_range
	var far := maxf(0.5, node.position.distance_to(p))
	if far >= reach:
		return 0.0
	var k := pow(maxf(0.0, 1.0 - pow(far / reach, 4.0)), 2.0) / far * node.light_energy
	if node is SpotLight3D:
		var off := rad_to_deg((-node.basis.z).angle_to(p - node.position))
		k *= clampf((float(node.spot_angle) - off) / (float(node.spot_angle) * 0.4), 0.0, 1.0)
	return k
