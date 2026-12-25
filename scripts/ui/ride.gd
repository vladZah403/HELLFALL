class_name Ride
extends SubViewportContainer
## The ride between two levels: the cage hangs still in a small world of its own, its shaft passes by. The walls are those
## of the level to come, in their niches stands what lives there, and at the end of the shaft one sees where it leads.
## What it looks like is in data/story.json: wall, floor (what glows at the end), meets (one for each niche).

const HALF := 5.0  # the shaft is so many metres from its middle to a wall
const PIECE := 9.0  # one piece of it is so high
const PIECES := 6
const FAST := 3.4  # metres a second
const NICHE := Vector3(2.9, 3.1, 2.4)
const CUTS: Array[float] = [4.6, 7.5, 6.5]  # seconds of each view, then again from the first
const TWO := 2.0  # metres of one picture of a wall

static var sharp := 1.0  # as the options have it
var _scene := {}
var _world := SubViewport.new()
var _camera := Camera3D.new()
var _cage := Node3D.new()
var _lamp := OmniLight3D.new()
var _pieces: Array[Node3D] = []
var _beasts: Array[Beast] = []
var _end := Node3D.new()
var _mats := {}
var _faint: ImageTexture
var _light := Color.WHITE
var _way := -1.0


static func make(scene: Dictionary, grade: Material) -> Ride:
	var r := Ride.new()
	r._scene = scene
	r.material = grade
	return r


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	show_behind_parent = true  # the words stand before it
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_NEAREST
	stretch = true
	var s := get_window().size
	stretch_shrink = maxi(1, roundi(minf(s.y, s.x) / (float(Config.of("look")["rows"]) * sharp)))
	_light = Color(_scene["light"])
	_way = float(_scene["way"])
	_world.own_world_3d = true
	_world.gui_disable_input = true
	_world.use_debanding = true
	_world.positional_shadow_atlas_size = 2048
	add_child(_world)
	var tint := Color(_scene["near"])
	var image := Image.create(1, 1, false, Image.FORMAT_RGBAF)
	image.set_pixel(0, 0, Color(tint.r, tint.g, tint.b) * 0.3)
	_faint = ImageTexture.create_from_image(image)
	_camera.fov = 62.0
	_camera.near = 0.05
	_camera.far = 90.0
	_camera.environment = _air()
	_world.add_child(_camera)
	_hang_cage()
	for i in PIECES:
		_pieces.append(_piece(i))
		_world.add_child(_pieces[i])
	_far_end()
	_dust()
	at(0.0, 0.0)


func _air() -> Environment:
	var own := Config.of("look")
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color.BLACK
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_energy = 0.0
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_white = 6.0
	e.fog_enabled = true
	e.fog_density = 0.02
	e.fog_light_color = Color(_scene["far"]).lerp(_light, 0.25)
	e.fog_light_energy = 0.5
	e.glow_enabled = true
	e.glow_normalized = false
	e.glow_intensity = own["bloom"]
	e.glow_bloom = 0.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.glow_hdr_threshold = 1.0
	e.glow_hdr_luminance_cap = 2.0
	return e


# ---------- the cage ----------

func _hang_cage() -> void:
	_world.add_child(_cage)
	for what: String in ["hoist", "rider"]:
		var one := _thing(what, 1.0)
		one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON  # its bars run over the walls
		if what == "rider":
			one.position = Vector3(-0.15, 0.08, -0.35)
			one.rotation.y = PI - 0.25
		_cage.add_child(one)
	_lamp.position = Vector3(0, 2.45, 0)
	_lamp.light_color = Color(1.0, 0.72, 0.4)
	_lamp.omni_range = 11.0
	_lamp.omni_attenuation = 0.8
	_lamp.shadow_enabled = true
	_lamp.shadow_bias = 0.05
	_cage.add_child(_lamp)
	for x: float in [-0.34, -0.14, 0.14, 0.34]:  # its ropes
		var rope := MeshInstance3D.new()
		var bar := CylinderMesh.new()
		bar.top_radius = 0.022
		bar.bottom_radius = 0.022
		bar.height = 40.0
		bar.radial_segments = 6
		rope.mesh = bar
		rope.material_override = _plain(Color(0.05, 0.05, 0.055))
		rope.position = Vector3(x, 23.4, 0)
		_cage.add_child(rope)


func _thing(what: String, glow: float) -> Solid:
	var one := Solid.make(what)
	one.visibility_range_end = 0.0
	one.mat.set_shader_parameter("glow", glow)
	one.mat.set_shader_parameter("faint", Vector3(_light.r, _light.g, _light.b) * 0.05 + Vector3.ONE * 0.03)
	return one


func _plain(color: Color, shines := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.6
	if shines > 0.0:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(color.r * shines, color.g * shines, color.b * shines)
		m.disable_fog = true
	return m


# ---------- the shaft ----------

## The surface `tex` of the levels.
func _surface(tex: String) -> ShaderMaterial:
	if not _mats.has(tex):
		var path := "res://assets/surfaces/%s" % tex
		var picture: Texture2D = load(path + ".png")
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/world.gdshader")
		m.set_shader_parameter("tex", picture)
		m.set_shader_parameter("relief", load(path + "_n.png"))
		m.set_shader_parameter("matter", load(path + "_m.png"))
		if ResourceLoader.exists(path + "_e.png"):
			m.set_shader_parameter("shine", load(path + "_e.png"))
		m.set_shader_parameter("faint", _faint)
		m.set_shader_parameter("size", 0.3 if tex == _scene.get("floor", "") else 0.5 if picture.get_width() > 256 else 1.0)  # what glows is seen from high above
		m.set_shader_parameter("flow", 1.0 if tex in ["acid", "coolant", "slag", "ichor"] else 0.0)
		_mats[tex] = m
	return _mats[tex]


## A flat side from `from` along `a` and `b`; it is seen from where a x b points.
func _side(st: SurfaceTool, from: Vector3, a: Vector3, b: Vector3) -> void:
	var out := a.cross(b).normalized()
	var corners := [from, from + b, from + a + b, from + a]
	var on := [Vector2(0, 0), Vector2(0, -b.length()), Vector2(a.length(), -b.length()), Vector2(a.length(), 0)]
	var start := Vector2(from.dot(a.normalized()), -from.dot(b.normalized()))
	for i: int in [0, 1, 2, 0, 2, 3]:
		st.set_normal(out)
		st.set_tangent(Plane(a.normalized(), 1.0))
		st.set_uv((start + on[i]) / TWO)
		st.set_uv2(Vector2(0, 1))
		st.add_vertex(corners[i])


func _box(st: SurfaceTool, mid: Vector3, half: Vector3) -> void:
	var x := Vector3(half.x * 2, 0, 0)
	var y := Vector3(0, half.y * 2, 0)
	var z := Vector3(0, 0, half.z * 2)
	_side(st, mid + Vector3(-half.x, -half.y, half.z), x, y)
	_side(st, mid + Vector3(half.x, -half.y, -half.z), -x, y)
	_side(st, mid + Vector3(half.x, -half.y, half.z), -z, y)
	_side(st, mid + Vector3(-half.x, -half.y, -half.z), z, y)
	_side(st, mid + Vector3(-half.x, half.y, half.z), x, -z)
	_side(st, mid + Vector3(-half.x, -half.y, -half.z), x, z)


func _built(st: SurfaceTool, tex: String, into: Node3D) -> void:
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = _surface(tex)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	into.add_child(m)


func _new() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st


## One piece: four walls, a niche in the one behind the cage, a ring of steel, rails, pipes and lamps.
func _piece(i: int) -> Node3D:
	var p := Node3D.new()
	var rock := _new()
	var h := HALF
	var up := Vector3(0, PIECE, 0)
	_side(rock, Vector3(-h, 0, h), Vector3(0, 0, -h * 2), up)
	_side(rock, Vector3(h, 0, -h), Vector3(0, 0, h * 2), up)
	_side(rock, Vector3(h, 0, h), Vector3(-h * 2, 0, 0), up)
	var x0 := -3.9 if i % 2 == 0 else 3.9 - NICHE.x  # beside the cage, now left, now right
	var y0 := 3.0
	_side(rock, Vector3(-h, 0, -h), Vector3(x0 + h, 0, 0), up)
	_side(rock, Vector3(x0 + NICHE.x, 0, -h), Vector3(h - x0 - NICHE.x, 0, 0), up)
	_side(rock, Vector3(x0, 0, -h), Vector3(NICHE.x, 0, 0), Vector3(0, y0, 0))
	_side(rock, Vector3(x0, y0 + NICHE.y, -h), Vector3(NICHE.x, 0, 0), Vector3(0, PIECE - y0 - NICHE.y, 0))
	var deep := Vector3(0, 0, -NICHE.z)
	var high := Vector3(0, NICHE.y, 0)
	_side(rock, Vector3(x0, y0, -h - NICHE.z), Vector3(NICHE.x, 0, 0), high)
	_side(rock, Vector3(x0, y0, -h), deep, high)
	_side(rock, Vector3(x0 + NICHE.x, y0, -h - NICHE.z), -deep, high)
	_side(rock, Vector3(x0, y0 + NICHE.y, -h - NICHE.z), Vector3(NICHE.x, 0, 0), -deep)
	_built(rock, _scene["wall"] if i % 2 == 0 else _scene.get("other", _scene["wall"]), p)
	var iron := _new()
	_side(iron, Vector3(x0, y0, -h), Vector3(NICHE.x, 0, 0), deep)
	_box(iron, Vector3(x0 + NICHE.x / 2, y0 - 0.1, -h + 0.25), Vector3(NICHE.x / 2 + 0.15, 0.1, 0.3))  # its sill
	_built(iron, "floor_grate", p)
	var frame := _new()
	for s: float in [-1.0, 1.0]:
		_box(frame, Vector3(x0 + NICHE.x / 2 + s * (NICHE.x / 2 + 0.1), y0 + NICHE.y / 2, -h + 0.1), Vector3(0.14, NICHE.y / 2 + 0.24, 0.16))
	_box(frame, Vector3(x0 + NICHE.x / 2, y0 + NICHE.y + 0.12, -h + 0.12), Vector3(NICHE.x / 2, 0.14, 0.2))
	_built(frame, "wall_hazard" if _scene["wall"] in ["wall_metal", "wall_lab_dark"] else "trim", p)
	var steel := _new()
	for s: float in [-1.0, 1.0]:
		_box(steel, Vector3(0, 0, s * (h - 0.2)), Vector3(h, 0.22, 0.2))
		_box(steel, Vector3(s * (h - 0.2), 0, 0), Vector3(0.2, 0.22, h))
		_box(steel, Vector3(s * 1.95, PIECE / 2, 0), Vector3(0.1, PIECE / 2, 0.12))  # the rails of the cage
		_box(steel, Vector3(s * (h + 1.95) / 2, 0, 0), Vector3((h - 1.95) / 2, 0.12, 0.12))  # and what holds them
	_built(steel, "trim", p)
	var pipes := _new()
	for s: float in [-1.0, 1.0]:
		for n in 3:
			_box(pipes, Vector3(s * (h - 0.25), PIECE / 2, h - 1.0 - n * 0.5), Vector3(0.12, PIECE / 2, 0.12))
			_box(pipes, Vector3(s * (h - 0.25), PIECE / 2, -h + 0.9 + n * 0.5), Vector3(0.1, PIECE / 2, 0.1))
	_built(pipes, "pipe", p)
	for s: float in [-1.0, 1.0]:  # lamps, those of the two sides not at the same height
		_shine(p, Vector3(s * (h - 0.45), 1.6 if s < 0 else 6.2, -1.6), _light, 6.5, 9.0)
	var meets: Array = _scene.get("meets", [])
	if not meets.is_empty():
		var mid := Vector3(x0 + NICHE.x / 2, y0, -h - 0.95)
		_stand(p, meets[i % meets.size()], mid, -0.45 * signf(mid.x))
		_shine(p, mid + Vector3(-0.9 * signf(mid.x), NICHE.y - 0.35, 0.35), _light.lerp(Color(1, 0.3, 0.16), 0.55), 6.5, 5.5)
	return p


func _shine(p: Node3D, where: Vector3, color: Color, power: float, reach: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = color
	l.light_energy = power
	l.omni_range = reach
	l.position = where
	p.add_child(l)
	var bulb := MeshInstance3D.new()
	var ball := BoxMesh.new()
	ball.size = Vector3(0.14, 0.3, 0.14)
	bulb.mesh = ball
	bulb.material_override = _plain(color, 3.0)
	bulb.position = where
	p.add_child(bulb)


## Whoever is there looks at the cage as it goes by.
func _stand(p: Node3D, what: String, where: Vector3, turned: float) -> void:
	if Beast.knows(what):
		var b := Beast.make(what, 1.0)
		b.position = where
		b.rotation.y = turned
		b.tell(&"faint", Vector3(_light.r, _light.g, _light.b) * 0.3)
		p.add_child(b)
		_beasts.append(b)
	else:
		var one := _thing(what, 1.0)
		one.position = where
		one.rotation.y = turned
		p.add_child(one)


# ---------- its end ----------

## Below: what the next level swims in. Above: the sky.
func _far_end() -> void:
	_world.add_child(_end)
	var l := OmniLight3D.new()
	l.omni_range = 26.0
	l.light_color = _light
	l.light_energy = 16.0
	_end.add_child(l)
	if _way < 0.0:
		var st := _new()
		_side(st, Vector3(-HALF, 0, HALF), Vector3(HALF * 2, 0, 0), Vector3(0, 0, -HALF * 2))
		_built(st, _scene.get("floor", "slag"), _end)
		l.position.y = 2.5
	else:
		var sky := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(HALF, HALF) * 2.0
		sky.mesh = q
		sky.rotation.x = PI / 2.0
		sky.material_override = _plain(_light, 1.6)
		_end.add_child(sky)
		l.position.y = -2.5


func _dust() -> void:
	var kind: String = _scene.get("air", "dust")
	var many := CPUParticles3D.new()
	var bit := QuadMesh.new()
	bit.size = Vector2.ONE * (0.035 if kind != "snow" else 0.05)
	var m := _plain({"snow": Color(0.85, 0.94, 1.0), "sand": _light.darkened(0.3), "ember": _light}.get(kind, _light.darkened(0.5)), 2.6 if kind == "ember" else 0.8)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER  # none before one's nose
	m.distance_fade_min_distance = 1.6
	m.distance_fade_max_distance = 2.4
	many.mesh = bit
	many.material_override = m
	many.amount = {"snow": 420, "sand": 420, "ember": 170}.get(kind, 130)
	many.lifetime = 4.0
	many.preprocess = 4.0
	many.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	many.emission_box_extents = Vector3(HALF - 0.3, 7.0, HALF - 0.3)
	many.position.y = 1.5
	many.direction = Vector3(1, 0, 0) if kind == "sand" else Vector3(0, 1, 0)
	many.spread = 25.0
	many.gravity = Vector3.ZERO
	var fast: float = {"snow": -1.6, "sand": 5.0, "ember": 1.8}.get(kind, 0.25)
	many.initial_velocity_min = fast * 0.6
	many.initial_velocity_max = fast * 1.2
	many.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_world.add_child(many)


# ---------- moving ----------

## Seconds until the picture is cut to the next view, less than 0 just after it: the story puts a blink of dark there.
static func blink(t: float) -> float:
	var all := CUTS[0] + CUTS[1] + CUTS[2]
	var now := fposmod(t, all)
	var near := minf(now, all - now) if t > 1.0 else 9.0
	near = minf(near, minf(absf(now - CUTS[0]), absf(now - CUTS[0] - CUTS[1])))
	return clampf(1.0 - near / 0.16, 0.0, 1.0)


## All as it is `t` seconds after the beginning.
func at(t: float, dt: float) -> void:
	var gone := t * FAST
	var whole := PIECE * PIECES
	for i in PIECES:
		_pieces[i].position.y = fposmod(i * PIECE - _way * gone + 27.0, whole) - 27.0
	for b in _beasts:
		b.act("idle", 1.0, dt)
	_end.position.y = _way * lerpf(26.0, 9.5, smoothstep(0.0, 15.0, t))
	_cage.rotation = Vector3(sin(t * 1.3) * 0.006, 0, sin(t * 1.7) * 0.009)
	_cage.position.y = sin(t * 23.0) * 0.006 * absf(sin(t * 0.9))
	_lamp.light_energy = 4.6 * (0.35 if fposmod(t * 1.7, 5.3) < 0.09 or fposmod(t * 1.7, 5.3) > 5.2 else 1.0)
	var now := fposmod(t, CUTS[0] + CUTS[1] + CUTS[2])
	var from: Vector3
	var to: Vector3
	if now < CUTS[0]:  # the cage in its shaft
		var k := now / CUTS[0]
		from = Vector3(3.3 - k * 0.8, 5.4 - k * 2.0, 4.6)
		to = Vector3(-0.2, 1.3, -0.6)
	elif now < CUTS[0] + CUTS[1]:  # over his shoulder: who stands in the niches
		var k := (now - CUTS[0]) / CUTS[1]
		from = Vector3(-0.75 + k * 1.3, 1.95 + k * 0.15, 1.5)
		to = Vector3(0.25 - k * 0.5, 1.55, -4.0)
	else:  # and where it goes
		var k := (now - CUTS[0] - CUTS[1]) / CUTS[2]
		from = Vector3(-3.7 + k * 0.7, 5.6 - k * 0.6, 3.9) if _way < 0.0 else Vector3(-3.2 + k, -2.6, 3.8)
		to = Vector3(-1.0, -4.5, 0.6) if _way < 0.0 else Vector3(0.3, 4.2, -0.3)
	_camera.position = from + Vector3(sin(t * 7.0), cos(t * 5.3), 0) * 0.008
	_camera.look_at(to)
