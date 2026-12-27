class_name LevelView
extends Node3D
## The level as meshes: what stays in pieces of 8 x 8 m, one for each lift and door. Its lamps are in Lamps.

const WALL_DIRS: Array[Vector2i] = [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
const GATE := 3.0  # metres from which a door is a gate
const M_PER_TEX := 2.0  # metres to one on the pictures; larger surfaces have their own `size`
const MAX_FLASHES := 8
const HAZE := Color(0.34, 0.1, 0.06)  # what hangs in the air under the open sky
const SNOW := Color(0.34, 0.42, 0.55)  # and in a blizzard
const CONTACT := 0.7  # metres of wall that darken towards the floor and the ceiling
const WET := {"floor_slab": 0.68, "floor_iron": 0.58, "floor_tile": 0.42, "floor_nave": 0.5, "floor_hell": 0.4}  # floors with puddles, how much of them
const AIR := {  # colour, drift, size, sway, glimmer, how many
	"dust": [Vector3(0.42, 0.4, 0.34), Vector3(0.1, -0.05, 0.06), 0.022, 0.35, 0.0, 110],
	"flakes": [Vector3(0.55, 0.8, 0.9), Vector3(0.05, -0.22, 0.04), 0.024, 0.3, 0.0, 110],
	"embers": [Vector3(1.0, 0.5, 0.14), Vector3(0.12, 0.55, 0.08), 0.032, 0.5, 0.8, 90],
	"hell": [Vector3(1.0, 0.36, 0.08), Vector3(0.5, 0.9, 0.3), 0.036, 0.8, 0.9, 260],
	"snow": [Vector3(0.8, 0.88, 0.98), Vector3(6.5, -1.7, 2.4), 0.06, 0.6, 0.0, 900],
	"sand": [Vector3(0.62, 0.4, 0.28), Vector3(5.5, -0.5, 1.8), 0.032, 0.4, 0.0, 170],
}

var level: Level
var time := 0.0
var lamps := Lamps.new()
var steady: Array = []  # lights that move, set anew every step: [position, radius, colour, 1, 1]
var air: MultiMeshInstance3D

var dressing: Dressing
var glare: Glare
var _shapes: bool = Config.of("look")["shapes"]
var _turn := 0.0  # of the fans
var _mats := {}  # texture name -> its material
var _beating := {}  # the materials that shine unsteadily -> [colour, how]
var _moving := {}  # Mover -> MeshInstance3D
var _switches: Array[MeshInstance3D] = []
var _faint_image: Image
var _told := {}  # region -> how it shone when it was last put into that picture
var _faint: ImageTexture  # a texel for each region: the light that is everywhere in it
var _flashes: Array = []  # [position, radius, colour, life, full life]
var _muzzle := 0.0
var _glare := Color.WHITE  # the colour of the shot
var _env: Environment
const WIDE: Array[float] = [0.0, 0.35, 1.0, 0.6, 0.55, 0.25, 0.0]  # of the bloom
var _levels: Array = []  # as the engine has them
var _rich := false  # see effects()
var _outside := -1.0  # 1 under the open sky, 0 indoors


func setup(l: Level, rich := false) -> void:
	level = l
	_rich = rich
	_faint_image = Image.create(Level.MAX_REGIONS, 1, false, Image.FORMAT_RGBAH)
	_faint = ImageTexture.create_from_image(_faint_image)
	dressing = Dressing.new(self)
	_put(_still_faces(false))
	add_child(Blinds.of(level))
	_switches = _put(_still_faces(true))
	if _shapes:
		_put(dressing.build(_rich))
	for m in level.movers:
		var node := MeshInstance3D.new()
		node.layers = layer_of(level.regions[m.region].cells[0])
		add_child(node)
		_moving[m] = node
		_reshape(m)
	add_child(lamps)
	lamps.setup(level, dressing.door_lamps)
	if _shapes:
		_put(dressing.bulbs(lamps.fill(dressing.spots)))
	if Config.of("look")["extras"]:
		glare = Glare.new()
		add_child(glare)
		glare.setup(lamps.all)
	_fill_air(l.haze)
	_update_lights()


func _fill_air(what: String) -> void:
	var own: Array = AIR[what]
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = QuadMesh.new()
	m.instance_count = own[5]
	for i in m.instance_count:
		m.set_instance_transform(i, Transform3D.IDENTITY)
		m.set_instance_custom_data(i, Color(randf(), randf(), randf()))
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/air.gdshader")
	for i in 5:
		mat.set_shader_parameter(["color", "drift", "size", "wind", "glimmer"][i], own[i])
	if what == "snow":
		mat.set_shader_parameter("speck", 0.0095)
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-50, -50, -50), Vector3(level.w + 100, 100, level.h + 100))
	add_child(node)
	air = node


## The walls look different now: a switch was pressed.
func rebuild() -> void:
	for node in _switches:
		node.queue_free()
	_switches = _put(_still_faces(true))


## Everything that never moves: the switches or all the rest.
func _still_faces(switches: bool) -> Faces:
	var faces := Faces.new()
	for c in level.region.size():
		if level.region[c] >= 0 and not _mover(c):
			if not switches:
				_flat(faces, c)
				if level.cut[c] >= 0:
					_slant(faces, level.slants[level.cut[c]], c)
			for d in 4:
				var n := _next(c, d)
				if level.buried(c, d):
					continue
				if (n < 0 or not _mover(n)) and switches == _switch(n):
					_wall(faces, c, n, d)
	return faces


func _process(dt: float) -> void:
	time += dt
	for m in level.movers:
		if m.moved:
			_reshape(m)
	_turn = fmod(_turn + dt * 0.16, 1.0)
	for fan: Node3D in dressing.fans:
		fan.transform = fan.get_meta("at") * Transform3D(Basis(Vector3.BACK, _turn * TAU * int(fan.get_meta("speed", 1)) + float(fan.get_meta("phase", 0.0))), Vector3.ZERO)
	for s in dressing.swings:
		var much: float = s.get_meta("much")
		var at: float = s.get_meta("phase")
		s.rotation = Vector3(sin(time * 1.3 + at) * much, 0, cos(time * 1.05 + at * 0.7) * much)
	_step_outside(dt)
	if level.haze in ["sand", "snow"]:  # the wind does not blow indoors
		air.visible = _outside > 0.5
	_muzzle = move_toward(_muzzle, 0.0, dt * 7.0)
	for f: Array in _flashes:
		f[3] -= dt
	_flashes = _flashes.filter(func(f: Array) -> bool: return f[3] > 0)
	_update_lights()


## Far away it is dark indoors, and dusty under the open sky.
func _step_outside(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if not cam or not _env:
		return
	var there := float(level.sky_over(level.cell(cam.position.x, cam.position.z)))
	_outside = there if _outside < 0.0 else move_toward(_outside, there, dt * 1.6)
	var own := Config.of("look")
	var tone: Color = Lamps.GREY.get(level.music, Lamps.GREY["dock"]) * float(own["fog_light"])
	_env.fog_light_color = tone.lerp((SNOW if level.haze == "snow" else HAZE) * float(own["haze"]), _outside).linear_to_srgb()
	lamps.sun_in_air(_outside if _rich else 0.0)
	if level.haze == "snow":
		_env.fog_density = lerpf(own["fog"], own["blizzard"], _outside)
	elif level.haze == "sand":
		_env.fog_density = lerpf(own["fog"], own["squall"], _outside * Level.squall(time))


## A shot lights everything near the player for a moment.
func muzzle_flash(power: float, color: Array) -> void:
	_muzzle = maxf(_muzzle, power)
	_glare = Color(color[0], color[1], color[2])


func flash(at: Vector3, radius: float, color: Color, life: float) -> void:
	_flashes.append([at, radius, color, life, life])
	if _flashes.size() > MAX_FLASHES:
		_flashes.pop_front()


## The light at a place, for what is not drawn in the room: 0 dark, 1 full light.
func light_at(p: Vector3) -> Color:
	return lamps.at(p, time)


## A sprite that stands at `p` belongs to the lamps of that room; `least`: it is never darker than that.
func shine_on(s: Billboard, p: Vector3, least := 0.0) -> void:
	s.lit_in -= 1
	if s.lit_in > 0:
		return  # the light round a thing does not change from one picture to the next
	s.lit_in = 3 if s.lit_in == 0 else randi_range(1, 3)
	var r := level.region_at(p)
	var c := lamps.faint(r, time) if r else Color(0.02, 0.02, 0.03)
	s.lit(Color(c.r + least, c.g + least, c.b + least), layer_of(level.cell(p.x, p.z)) if r else 1)


func muzzle() -> Color:
	return _glare * _muzzle


func faint_map() -> Texture2D:
	return _faint


## The air of the level: the dark far away, what shines too bright for the eye, the tone of the picture.
func environment() -> Environment:
	var own := Config.of("look")
	var e := Environment.new()
	_env = e
	_outside = -1.0
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color.BLACK
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_energy = 0.0
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = own["exposure"]
	e.tonemap_white = 6.0
	e.fog_enabled = true
	e.fog_density = own["fog"]
	e.fog_sky_affect = 0.0
	e.glow_enabled = true
	e.glow_normalized = false
	e.glow_intensity = own["bloom"]
	e.glow_strength = 1.0
	e.glow_bloom = 0.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.glow_hdr_threshold = 1.0
	e.glow_hdr_scale = 2.0
	e.glow_hdr_luminance_cap = 2.0  # else the core of the warden and its fire are only a white spot
	e.volumetric_fog_albedo = Color(0.9, 0.92, 1.0)
	e.volumetric_fog_emission_energy = 0.0
	e.volumetric_fog_gi_inject = 0.0
	e.volumetric_fog_ambient_inject = 0.0
	e.volumetric_fog_sky_affect = 0.0
	e.volumetric_fog_anisotropy = 0.35
	e.volumetric_fog_length = 32.0
	e.volumetric_fog_detail_spread = 2.0
	e.ssr_max_steps = 40
	e.ssr_fade_in = 0.2
	e.ssr_fade_out = 1.5
	e.ssr_depth_tolerance = 0.3
	_levels = range(7).map(func(i: int) -> float: return e.get_glow_level(i))
	effects(_rich)
	return e


## Light in the air, a wider bloom, wet and shining surfaces: an option, it costs time.
func effects(on: bool) -> void:
	_rich = on
	lamps.effects = on
	RenderingServer.global_shader_parameter_set("effects", 1.0 if on else 0.0)
	if glare:
		glare.thin = 0.55 if on else 1.0
	if not _env:
		return
	var own := Config.of("look")
	_env.volumetric_fog_enabled = on
	_env.volumetric_fog_density = float(own["mist"].get(level.music, 0.012))
	_env.ssr_enabled = on and bool(own["mirror"])
	_env.glow_intensity = float(own["bloom"]) * (1.15 if on else 1.0)
	for i in 7:  # of the picture, each half as fine as the one before
		_env.set_glow_level(i, WIDE[i] if on else _levels[i])


var _even := false
var _power := 1.0
var _night := 0.0


func _update_lights() -> void:
	_even = not _even
	if lamps.night != _night:
		_night = lamps.night
		_told.clear()
	if _even:  # every other picture is enough for what is so faint
		for i in level.regions.size():
			if level.regions[i].fx == "" and _told.get(i) == "":
				continue
			_told[i] = level.regions[i].fx
			_faint_image.set_pixel(i, 0, lamps.faint(level.regions[i], time))
		_faint.update(_faint_image)
	if lamps.dark != _power:
		_power = lamps.dark
		for tex: String in _mats:  # the strips and screens on the walls go out as well, what flows glows on
			if _mats[tex] is ShaderMaterial and not tex in ["acid", "coolant", "slag", "ichor", "sky"]:
				_mats[tex].set_shader_parameter("power", _power)
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var eye := cam.position if cam else level.start
	var all := _flashes + steady
	if _muzzle > 0.0 and cam:
		all.push_front([eye - cam.basis.z * 0.9 + cam.basis.x * 0.25 - cam.basis.y * 0.15, 11.0, _glare, _muzzle, 1.0])
	lamps.tick(time, eye, all)
	if glare:
		glare.visible = lamps.dark > 0.5
		glare.tick(_turn)
	for m: StandardMaterial3D in _beating:
		m.albedo_color = _shining(_beating[m][0], Level.beat(_beating[m][1], 0.0, time))
	if _mats.has("sky"):
		_mats["sky"].set_shader_parameter("bolt", Level.lightning(time))


# ---------- which lamps reach what ----------

## Lamps shine through walls unless they throw a shadow, so each room has a layer of its own.
static func layer(room: int) -> int:
	return 1 << (maxi(room, 0) % 19)


## A door belongs to the rooms on both sides.
func layer_of(c: int) -> int:
	if c < 0 or level.region[c] < 0:
		return 1
	if level.room[c] >= 0:
		return layer(level.room[c])
	var out := 0
	for d in 4:
		var n := _next(c, d)
		if n >= 0 and level.region[n] >= 0 and level.room[n] >= 0:
			out |= layer(level.room[n])
	return maxi(out, 1)


# ---------- building ----------

func _mover(c: int) -> bool:
	return level.region[c] >= 0 and level.regions[level.region[c]].mover != null


func _switch(n: int) -> bool:
	return n >= 0 and level.region[n] < 0 and level.legend[level.kind[n]].has("switch")


func _next(c: int, d: int) -> int:
	var x := c % level.w + WALL_DIRS[d].x
	var z := level.row(c) + WALL_DIRS[d].y
	if x < 0 or z < 0 or x >= level.w or z >= level.h:
		return -1
	var n := z * level.w + x
	return n + level.deck if level.deck > 0 and c >= level.deck and level.region[n + level.deck] >= 0 else n  # beside a slab is what lies below it


func _reshape(m: Level.Mover) -> void:
	var faces := Faces.new(true)
	for c in level.regions[m.region].cells:
		_flat(faces, c)
		for d in 4:
			var n := _next(c, d)
			_wall(faces, c, n, d)
			if n >= 0 and level.region[n] >= 0 and level.region[n] != m.region:
				_wall(faces, n, c, (d + 2) % 4)
			if n >= 0 and level.deck > 0 and level.region[n + level.deck] >= 0:
				_wall(faces, n + level.deck, c, (d + 2) % 4)
	if _shapes:
		dressing.on_door(faces, m)
	(_moving[m] as MeshInstance3D).mesh = faces.meshes(_material)[0][0]


func _tex(c: int, part: String, or_else: String) -> String:
	return level.legend[level.kind[c]].get(part, or_else)


func _own(c: int) -> Vector2i:
	return Vector2i(level.region[c], level.room[c])


func _flat(faces: Faces, c: int) -> void:
	var x := float(c % level.w)
	var z := float(level.row(c))
	var fl: Array[Vector3] = []
	var ce: Array[Vector3] = []
	var uv: Array[Vector2] = []
	for p: Vector2 in [Vector2(x, z), Vector2(x + 1, z), Vector2(x + 1, z + 1), Vector2(x, z + 1)]:
		fl.append(Vector3(p.x, level.floor_h[c], p.y))
		ce.append(Vector3(p.x, level.ceil_h[c], p.y))
		uv.append(p / M_PER_TEX)
	var m := level.regions[level.region[c]].mover
	var under := "coolant" if m and m.crack and m.pos < m.home - 0.15 else _tex(c, "floor_tex", "floor_slab")
	var over := _tex(c + level.deck, "under", "ceil_panel") if level.under_deck(c) else _tex(c, "ceil_tex", "ceil_panel")
	if level.rim[c] >= 0:
		_shore(faces, c, under)
	else:
		faces.quad(under, fl, uv, Vector3.UP, Vector3.RIGHT, _own(c), _corners(c, true))
	var dome := dressing.dome_over(x + 0.5, z + 0.5) if _shapes and not level.under_deck(c) else {}
	if not dome.is_empty():
		_pierced(faces, over, c, level.ceil_h[c], dome["ring"], Vector3.DOWN)
	else:
		faces.quad(over, ce, uv, Vector3.DOWN, Vector3.RIGHT, _own(c), _corners(c, false))


## A floor or a ceiling at `y` without what lies inside `ring`.
func _pierced(faces: Faces, tex: String, c: int, y: float, ring: PackedVector2Array, normal: Vector3) -> void:
	var x := float(c % level.w)
	var z := float(level.row(c))
	var box := PackedVector2Array([Vector2(x, z), Vector2(x + 1, z), Vector2(x + 1, z + 1), Vector2(x, z + 1)])
	for part in Geometry2D.clip_polygons(box, ring):
		var order := Geometry2D.triangulate_polygon(part)
		for i in range(0, order.size(), 3):
			var p: Array[Vector2] = [part[order[i]], part[order[i + 1]], part[order[i + 2]]]
			p.append((p[0] + p[2]) / 2)
			var at: Array[Vector3] = []
			var uv: Array[Vector2] = []
			for q in p:
				at.append(Vector3(q.x, y, q.y))
				uv.append(q / M_PER_TEX)
			faces.quad(tex, at, uv, normal, Vector3.RIGHT, _own(c), [1.0, 1.0, 1.0, 1.0])


## A cell at the edge of a round pool: what is left of its floor, the wall below it, the liquid.
func _shore(faces: Faces, c: int, tex: String) -> void:
	var pool := level.pools[level.rim[c]]
	var x := float(c % level.w)
	var z := float(level.row(c))
	_pierced(faces, tex, c, level.floor_h[c], pool.ring, Vector3.UP)
	var wet := Vector2i(pool.region, level.room[c])
	var at: Array[Vector3] = []
	var uv: Array[Vector2] = []
	var box := PackedVector2Array([Vector2(x, z), Vector2(x + 1, z), Vector2(x + 1, z + 1), Vector2(x, z + 1)])
	for p in box:
		at.append(Vector3(p.x, pool.floor_h, p.y))
		uv.append(p / M_PER_TEX)
	faces.quad(level.legend[pool.kind].get("floor_tex", "slag"), at, uv, Vector3.UP, Vector3.RIGHT, wet, [1.0, 1.0, 1.0, 1.0])
	var riser: String = level.legend[level.kind[c]].get("riser", "wall_basalt")
	var n := pool.ring.size()
	for i in n:
		for piece in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([pool.ring[i], pool.ring[(i + 1) % n]]), box):
			var a := piece[0]
			var b := piece[piece.size() - 1]
			if a.distance_to(b) < 0.002:
				continue
			var na := (pool.at - a).normalized()
			var nb := (pool.at - b).normalized()
			var ua := (a - pool.at).angle() * pool.r / M_PER_TEX
			var ub := ua + a.distance_to(b) / M_PER_TEX * signf((a - pool.at).cross(b - pool.at))
			var hi := level.floor_h[c]
			faces.bent(riser, [Vector3(a.x, hi, a.y), Vector3(b.x, hi, b.y), Vector3(b.x, pool.floor_h, b.y), Vector3(a.x, pool.floor_h, a.y)],
					[Vector2(ua, 0), Vector2(ub, 0), Vector2(ub, (hi - pool.floor_h) / M_PER_TEX), Vector2(ua, (hi - pool.floor_h) / M_PER_TEX)],
					[Vector3(na.x, 0, na.y), Vector3(nb.x, 0, nb.y), Vector3(nb.x, 0, nb.y), Vector3(na.x, 0, na.y)], Vector3(b.x - a.x, 0, b.y - a.y).normalized(), wet, [1.0, 1.0, 1.0, 1.0])


## The straight step from a liquid up to a cell with a round shore: only where the pool does not reach.
func _bank(faces: Faces, c: int, n: int, d: int) -> void:
	var x := float(c % level.w)
	var z := float(level.row(c))
	var ends: Array = [[Vector2(x, z), Vector2(x + 1, z)], [Vector2(x + 1, z), Vector2(x + 1, z + 1)], [Vector2(x + 1, z + 1), Vector2(x, z + 1)], [Vector2(x, z + 1), Vector2(x, z)]][d]
	var lo := level.floor_h[c]
	var hi := level.floor_h[n]
	var out := Vector3(-WALL_DIRS[d].x, 0, -WALL_DIRS[d].y)
	for piece in Geometry2D.clip_polyline_with_polygon(PackedVector2Array(ends), level.pools[level.rim[n]].ring):
		var a := piece[0]
		var b := piece[piece.size() - 1]
		var ua := (a.x if d % 2 == 0 else a.y) / M_PER_TEX * (1.0 if d < 2 else -1.0)
		var ub := (b.x if d % 2 == 0 else b.y) / M_PER_TEX * (1.0 if d < 2 else -1.0)
		faces.quad(_tex(n, "riser", "wall_basalt"), [Vector3(a.x, hi, a.y), Vector3(b.x, hi, b.y), Vector3(b.x, lo, b.y), Vector3(a.x, lo, a.y)],
				[Vector2(ua, 0), Vector2(ub, 0), Vector2(ub, (hi - lo) / M_PER_TEX), Vector2(ua, (hi - lo) / M_PER_TEX)], out, Vector3(b.x - a.x, 0, b.y - a.y).normalized(), _own(c), [1.0, 1.0, 1.0, 1.0])


## Corners are darker: how light each corner of a floor or a ceiling is.
func _corners(c: int, down: bool) -> Array[float]:
	var side: Array[bool] = []
	for d in 4:
		side.append(_shut(c, _next(c, d), down))
	var out: Array[float] = []
	for i in 4:  # north-west, north-east, south-east, south-west
		var a: int = [3, 0, 1, 2][i]
		var n := int(side[a]) + int(side[i])
		var over := _next(c, a)
		if n == 0 and over >= 0 and _shut(c, _next(over, i), down):
			n = 1
		out.append([1.0, 0.7, 0.45][n])
	return out


func _shut(c: int, n: int, down: bool) -> bool:
	if n < 0 or level.region[n] < 0:
		return true
	if _mover(n) or _mover(c):
		return false
	return level.floor_h[n] > level.floor_h[c] + 0.3 if down else level.ceil_h[n] < level.ceil_h[c] - 0.3


## What is seen of the border between open cell `c` and its neighbour `n` from inside `c`.
func _wall(faces: Faces, c: int, n: int, d: int) -> void:
	var lo := level.floor_h[c]
	var hi := level.ceil_h[c]
	if hi - lo < 0.001:
		return
	var wall := _tex(c, "wall", "wall_block")
	if n < 0 or level.region[n] < 0:
		if n >= 0:
			if _switch(n):  # one picture, the wall goes on above it
				var top := minf(lo + M_PER_TEX, hi)
				_strip(faces, _tex(n, "wall", wall), c, d, lo, top, lo)
				_strip(faces, wall, c, d, top, hi, 0.0)
				return
			wall = _tex(n, "wall", wall)  # a wall letter with its own look
		if not _shapes:
			_strip(faces, wall, c, d, lo, hi, 0.0)
			return
		if wall == "wall_hazard" and hi - lo > 3.0:  # painted only as high as somebody could run into it
			_strip(faces, wall, c, d, lo, lo + 2.0, 0.0)
			_strip(faces, "wall_metal", c, d, lo + 2.0, hi, 0.0)
			return
		_strip(faces, wall, c, d, lo, hi, 0.0)
		return
	if level.deck > 0 and not _mover(n) and (c >= level.deck or n >= level.deck or level.under_deck(c) or level.under_deck(n)):
		_beside_slab(faces, c, n % level.deck, d)
		return
	var fl := level.floor_h[n]
	var ce := level.ceil_h[n]
	var m := level.regions[level.region[n]].mover
	if level.rim[c] >= 0 and level.rim[n] < 0 and fl > lo:
		lo = level.pools[level.rim[c]].floor_h
	if fl > lo and level.rim[n] >= 0 and level.floor_h[n] - lo < 1.0:
		_bank(faces, c, n, d)
	elif fl > lo:
		var peg := fl if m and not m.door else 0.0  # the side of a lift moves with it
		_strip(faces, _step_face(n, lo, wall), c, d, lo, minf(fl, hi), peg)
	if ce < hi and level.sky_over(c) and level.sky_over(n):
		_strip(faces, "sky", c, d, maxf(ce, lo), hi, 0.0)
	elif ce < hi:
		var from := maxf(ce, lo)
		if m and m.door:  # one picture for the whole door, the wall goes on above it
			var top := minf(m.far, hi)
			var hidden := m.secret or (m.trap != "" and not m.shown)
			var picture := _tex(n, "header", wall)
			if not hidden and picture.begins_with("wall_door") and _wide(m.region, d) >= GATE:  # one picture of twice the size
				_strip(faces, picture.replace("wall_door", "wall_gate"), c, d, from, top, ce, _edge(m.region, d), (m.far - m.home) / 2.0, M_PER_TEX * 2.0 / _wide(m.region, d))
			else:
				_strip(faces, picture, c, d, from, top, ce, _edge(m.region, d), m.far - m.home, 1.0 if hidden else _wings(m.region, d))
			_strip(faces, _tex(n, "header", wall) if m.secret or (m.trap != "" and not m.shown) else wall, c, d, maxf(top, lo), hi, 0.0)
		else:
			_strip(faces, _tex(n, "header", wall), c, d, from, hi, 0.0)


## The front of a step, or the side and the back of stairs where the letter names a "flank".
func _step_face(n: int, lo: float, wall: String) -> String:
	if level.floor_h[n] - lo > 1.0:
		return _tex(n, "flank", _tex(n, "riser", wall))
	return _tex(n, "riser", wall)


## The same where one of both has a slab: of the side of `c` all is wall that neither storey of `n` leaves open.
func _beside_slab(faces: Faces, c: int, n: int, d: int) -> void:
	var lo := level.floor_h[c]
	var hi := level.ceil_h[c]
	var wall := _tex(c, "wall", "wall_block")
	var up := n + level.deck
	var over := level.region[up] >= 0
	_strip(faces, _step_face(n, lo, wall), c, d, lo, minf(level.floor_h[n], hi), 0.0)
	if over:  # the edge of the slab
		var edge := _tex(up, "edge", "trim")
		_strip(faces, edge, c, d, maxf(lo, level.ceil_h[n]), minf(hi, level.floor_h[up]), level.floor_h[up])
	var top := level.ceil_h[up] if over else level.ceil_h[n]
	if top < hi:
		var sky := level.sky_over(c) and level.sky_over(up if over else n)
		_strip(faces, "sky" if sky else _tex(up if over else n, "header", wall), c, d, maxf(top, lo), hi, 0.0)


## A wall that runs through a cell, darker at its foot and under the ceiling like the others.
func _slant(faces: Faces, s: Level.Slant, c: int) -> void:
	var lo := level.floor_h[c]
	var hi := level.ceil_h[c]
	var tex := s.wall if s.wall != "" else _tex(c, "wall", "wall_block")
	var cuts: Array[float] = [lo, hi]
	if hi - lo > CONTACT * 2.0:
		cuts = [lo, lo + CONTACT, hi - CONTACT, hi]
	var fire := tex == "wall_furnace" and hi - lo > 4.0  # it burns only below
	if fire:
		cuts.insert(2, lo + M_PER_TEX)
	var na := Vector3(s.na.x, 0, s.na.y)
	var nb := Vector3(s.nb.x, 0, s.nb.y)
	for i in cuts.size() - 1:
		var y0 := cuts[i]
		var y1 := cuts[i + 1]
		var k0 := 0.45 if i == 0 else 1.0
		var k1 := 0.55 if i == cuts.size() - 2 and not level.sky_over(c) else 1.0
		var at: Array[Vector3] = [Vector3(s.a.x, y1, s.a.y), Vector3(s.b.x, y1, s.b.y), Vector3(s.b.x, y0, s.b.y), Vector3(s.a.x, y0, s.a.y)]
		var uv: Array[Vector2] = [Vector2(s.ua, -y1) / M_PER_TEX, Vector2(s.ub, -y1) / M_PER_TEX, Vector2(s.ub, -y0) / M_PER_TEX, Vector2(s.ua, -y0) / M_PER_TEX]
		if fire and i < 2:  # the picture begins at the foot
			for k in 4:
				uv[k].y += lo / M_PER_TEX
		faces.bent("wall_girder" if fire and i >= 2 else tex, at, uv, [na, nb, nb, na], Vector3(s.b.x - s.a.x, 0, s.b.y - s.a.y).normalized() * signf(s.ub - s.ua), _own(c), [k1, k1, k0, k0])


## Where a door begins along its wall: its picture starts there, not at a whole metre of the map.
func _edge(r: int, d: int) -> float:
	var least := INF
	for c in level.regions[r].cells:
		least = minf(least, float(c % level.w if d % 2 == 0 else level.row(c)))
	return least


func _wide(r: int, d: int) -> float:
	var most := -INF
	for c in level.regions[r].cells:
		most = maxf(most, float(c % level.w if d % 2 == 0 else level.row(c)))
	return most + 1.0 - _edge(r, d)


## How much of its picture a metre of a door shows: only whole pairs of wings, a little wider when the door is three metres wide.
func _wings(r: int, d: int) -> float:
	var wide := _wide(r, d)
	return maxf(1.0, floorf(wide / M_PER_TEX)) * M_PER_TEX / wide


func _strip(faces: Faces, tex: String, c: int, d: int, y0: float, y1: float, peg: float, from := 0.0, tall := M_PER_TEX, part := 1.0) -> void:
	if y1 - y0 < 0.001:
		return
	var cut: Vector2 = dressing.cuts.get(Vector2i(c, d), Vector2.ZERO) if _shapes else Vector2.ZERO
	if y0 < cut.y and y1 > cut.x:  # an opening
		_strip(faces, tex, c, d, y0, cut.x, peg, from, tall, part)
		_strip(faces, tex, c, d, cut.y, y1, peg, from, tall, part)
		return
	var x := float(c % level.w)
	var z := float(level.row(c))
	var a := Vector2(x, z)
	var b := Vector2(x + 1, z)
	match d:
		1:
			a = Vector2(x + 1, z)
			b = Vector2(x + 1, z + 1)
		2:
			a = Vector2(x + 1, z + 1)
			b = Vector2(x, z + 1)
		3:
			a = Vector2(x, z + 1)
			b = Vector2(x, z)
	var ua := ((a.x if d % 2 == 0 else a.y) - from) * part
	var ub := ((b.x if d % 2 == 0 else b.y) - from) * part
	if d >= 2:  # so that pictures on the wall are not mirrored
		ua = -ua
		ub = -ub
	var left := 0.6 if _shut_wall(c, (d + 3) % 4, y1) else 1.0
	var right := 0.6 if _shut_wall(c, (d + 1) % 4, y1) else 1.0
	var cuts: Array[float] = [y0]  # darker where it meets the floor and the ceiling
	var low := absf(y0 - level.floor_h[c]) < 0.01
	var high := absf(y1 - level.ceil_h[c]) < 0.01 and not level.sky_over(c)
	if y1 - y0 > CONTACT * 2.0:
		if low:
			cuts.append(y0 + CONTACT)
		if high:
			cuts.append(y1 - CONTACT)
	cuts.append(y1)
	var out := Vector3(-WALL_DIRS[d].x, 0, -WALL_DIRS[d].y)
	for i in cuts.size() - 1:
		var lo := cuts[i]
		var hi := cuts[i + 1]
		var k0 := 0.45 if low and i == 0 else 1.0
		var k1 := 0.55 if high and i == cuts.size() - 2 else 1.0
		var at: Array[Vector3] = [Vector3(a.x, hi, a.y), Vector3(b.x, hi, b.y), Vector3(b.x, lo, b.y), Vector3(a.x, lo, a.y)]
		var uv: Array[Vector2] = [Vector2(ua / M_PER_TEX, (peg - hi) / tall), Vector2(ub / M_PER_TEX, (peg - hi) / tall),
				Vector2(ub / M_PER_TEX, (peg - lo) / tall), Vector2(ua / M_PER_TEX, (peg - lo) / tall)]
		faces.quad(tex, at, uv, out, Vector3(b.x - a.x, 0, b.y - a.y), _own(c), [k1 * left, k1 * right, k0 * right, k0 * left])


## A wall beside this one that reaches up to `y`: they meet in a corner.
func _shut_wall(c: int, d: int, y: float) -> bool:
	var n := _next(c, d)
	return n < 0 or level.region[n] < 0 or (not _mover(n) and not _mover(c) and level.floor_h[n] >= y - 0.01)


func _put(faces: Faces) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for piece: Array in faces.meshes(_material):
		var node := MeshInstance3D.new()
		node.mesh = piece[0]
		node.layers = layer(piece[1])
		add_child(node)
		out.append(node)
	return out


static func _shining(color: Color, k: float) -> Color:
	var c := color.srgb_to_linear()
	return (Color(c.r * 3.0 + 0.25, c.g * 3.0 + 0.25, c.b * 3.0 + 0.25) * (0.05 + 0.95 * k)).linear_to_srgb()


func _material(tex: String) -> Material:
	if not _mats.has(tex) and tex.begins_with("#"):  # a colour that shines, "#ff2010" or "#ff2010~blink"
		var parts := tex.split("~")
		var s := StandardMaterial3D.new()
		s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		s.albedo_color = _shining(Color(parts[0]), 1.0)
		s.disable_fog = true
		_mats[tex] = s
		if parts.size() > 1:
			_beating[s] = [Color(parts[0]), parts[1]]
	if not _mats.has(tex):
		var m := ShaderMaterial.new()
		_mats[tex] = m
		if tex == "sky":
			m.shader = preload("res://shaders/sky.gdshader")
			m.set_shader_parameter("tex", load("res://assets/textures/sky.png"))
			m.set_shader_parameter("cold", 1.0 if level.haze == "snow" else 0.0)
			m.set_shader_parameter("hell", 1.0 if level.haze == "hell" else 0.0)
			m.set_shader_parameter("ridge", load("res://assets/sprites/ridge.png"))
			return m
		if tex == "slag":
			m.shader = preload("res://shaders/lava.gdshader")
			m.set_shader_parameter("tex", load("res://assets/surfaces/slag.png"))
			return m
		var path := "res://assets/surfaces/%s" % tex
		var picture: Texture2D = load(path + ".png")
		m.shader = preload("res://shaders/world.gdshader")
		m.set_shader_parameter("tex", picture)
		m.set_shader_parameter("relief", load(path + "_n.png"))
		m.set_shader_parameter("matter", load(path + "_m.png"))
		if ResourceLoader.exists(path + "_e.png"):
			m.set_shader_parameter("shine", load(path + "_e.png"))
		m.set_shader_parameter("faint", _faint)
		m.set_shader_parameter("size", 0.5 if picture.get_width() > 256 else 1.0)
		m.set_shader_parameter("wet", WET.get(tex, 0.0))
		m.set_shader_parameter("screens", 1.0 if tex in ["wall_tech", "wall_rack"] else 0.0)
		m.set_shader_parameter("flow", 1.0 if tex in ["acid", "coolant", "slag", "ichor"] else 0.0)
	return _mats[tex]
