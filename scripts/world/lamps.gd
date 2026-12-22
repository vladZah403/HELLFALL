class_name Lamps
extends Node3D
## The lights of a level: its lamps, what glows by itself, the flashes of a fight.
## A level can list its lamps under "lights": {at, color, power, reach, and if wanted: to and cone (it shines
## there), shadow, fx, in (a cell of its room, when it hangs in a wall), halo, beam and blades (see Glare)}. A room without any gets them from the
## map: the lamps in its ceiling, its acid, else one in the middle.

const FLASHES := 8
const FAR := 44.0  # metres; lamps farther away are off
const CEILINGS := ["ceil_lamp", "ceil_lab_lamp"]
const GLOWS := {"acid": Color(0.26, 1.0, 0.1), "coolant": Color(0.16, 0.7, 1.0), "slag": Color(1.0, 0.32, 0.05)}
const GREY := {"dock": Color(0.42, 0.38, 1.0), "lab": Color(0.4, 0.7, 1.0), "plateau": Color(0.75, 0.5, 0.42), "forge": Color(1.0, 0.52, 0.26)}

var level: Level
var _own := Config.of("look")
var all: Array[Lamp] = []
var _flashes: Array[OmniLight3D] = []
var _next := 0.0  # when the shadows are given out again


class Lamp:
	var node: Light3D
	var at := Vector3.ZERO
	var color := Color.WHITE
	var power := 1.0
	var reach := 8.0
	var fx := ""
	var phase := 0.0
	var shadow := false
	var room := 0
	var halo := 0.0  # metres of shine round it
	var beam: Array = []  # its light in the dust, see Glare
	var blades := 0  # of the fan before it


func setup(l: Level) -> void:
	level = l
	var done := {}  # rooms that have their own
	for d: Dictionary in level.lights:
		done[_listed(d).room] = true
	for r in level.regions:
		var c := r.cells[0]
		if level.room[c] < 0 or done.has(level.room[c]):
			continue
		if level.legend[r.kind].get("ceil_tex", "") in CEILINGS:
			_hang(r, _middle(r.cells), 1.0).halo = 2.4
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
				_make(Vector3(p.x, level.floor_h[c] + 0.9, p.y), GLOWS[glow], 2.2, 6.5, r.fx, r.phase, level.room[c])
		elif not lit.has(level.room[c]) and not level.sky_over(c) and r.cells.size() > 3:
			for p in _spread(r, 7.0):
				_hang(r, p, 0.7)
	for i in FLASHES:
		var f := OmniLight3D.new()
		f.visible = false
		f.light_specular = 0.6
		add_child(f)
		_flashes.append(f)


func _middle(cells: PackedInt32Array) -> Vector2:
	var sum := Vector2.ZERO
	for c in cells:
		sum += Vector2(c % level.w + 0.5, c / level.w + 0.5)
	return sum / cells.size()


## Points all over a region, one for each square of `every` metres it has a part in.
func _spread(r: Level.Region, every: float) -> Array[Vector2]:
	var parts := {}
	for c in r.cells:
		var key := Vector2i(floori((c % level.w) / every), floori((c / level.w) / every))
		if not parts.has(key):
			parts[key] = PackedInt32Array()
		parts[key].append(c)
	var out: Array[Vector2] = []
	for key: Vector2i in parts:
		var middle := _middle(parts[key])
		var c := level.cell(middle.x, middle.y)
		if parts[key].size() * 3.0 > every or out.is_empty():
			out.append(middle if c >= 0 and level.region[c] >= 0 else Vector2(parts[key][0] % level.w + 0.5, parts[key][0] / level.w + 0.5))
	return out


func _hang(r: Level.Region, p: Vector2, k: float) -> Lamp:
	var c := r.cells[0]
	var tall := level.ceil_h[c] - level.floor_h[c]
	return _make(Vector3(p.x, level.ceil_h[c] - minf(0.5, tall * 0.15), p.y), tint(r), r.light.get_luminance() * k * (1.4 + tall * 0.75), 4.0 + tall * 1.7, r.fx, r.phase, level.room[c])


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
	lamp.node.light_cull_mask = LevelView.layer(room)
	lamp.node.shadow_bias = 0.06
	lamp.node.shadow_normal_bias = 1.2
	lamp.node.shadow_blur = 0.8
	lamp.at = at
	lamp.color = color
	lamp.power = power
	lamp.reach = reach
	lamp.fx = fx
	lamp.phase = phase
	lamp.room = room
	all.append(lamp)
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
	var k := float(_own["faint"]) * r.light.get_luminance() * Level.beat(r.fx, r.phase, time)
	return tint(r) * k + Color(0.35, 0.33, 1.0) * float(_own["night"])


## `flashes`: [position, radius, colour, seconds left, seconds in all] of what burns for a moment.
func tick(time: float, eye: Vector3, flashes: Array) -> void:
	_next -= 1.0
	for lamp in all:
		lamp.node.visible = eye.distance_to(lamp.at) < FAR
		lamp.node.light_energy = lamp.power * Level.beat(lamp.fx, lamp.phase, time) * float(_own["lamps"])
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
	return (sum(p, time) * 0.5).clamp().linear_to_srgb()


## The same as light: more than 1 is brighter than the picture that it falls on.
func sum(p: Vector3, time: float) -> Color:
	var r := level.region_at(p)
	if not r:
		return Color(0.2, 0.2, 0.2)
	var out := faint(r, time)
	var room := level.room[level.cell(p.x, p.z)]
	for lamp in all:
		if room >= 0 and lamp.room != room or not lamp.node.visible:
			continue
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
