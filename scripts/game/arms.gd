class_name Arms
extends Node3D
## What the player holds, as a part of the room: it hangs before the camera in the picture of the room, pixel for pixel, and
## the lamps light it (shaders/arms.gdshader). Its pictures are made by tools/make_arms.py; "arms" of
## data/config.json lists the weapons that have them, the others are still drawn by the hud.

const DISC := Vector2(231, 210)  # its middle on the picture of the cutter
const WAY := "res://assets/arms/%s%s.png"

var _own := Config.of("arms")
var _points: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/arms.json"))
var _gun: MeshInstance3D
var _saw: MeshInstance3D
var _fire: MeshInstance3D
var _shells: Array[MeshInstance3D] = []
var _flying: Array = []  # [pixels from the crosshair, pixels a second, frame, seconds left, its picture]
var _burst := 0
var _around := Vector3.ZERO  # the light of the place
var _turn := 0.0  # of the disc
var _first := 3
var _far := 0.0  # metres to where the body ends
var _aims := 0.0  # so much lower than the crosshair it is held
var _screen := Vector2(960, 540)
var _moves := Config.of("handling")
var _shown_by := ""  # the weapon that is handled just now
var _act: Array = []  # what is done with it: [seconds, right, down, degrees, how large]
var _act_t := 0.0
var _act_rolls: Array = []  # seconds at which it is heard
var _shots := 0  # since it was last seen to
var _idle := 0.0
var _hang := Vector2.ZERO  # it comes after jumps, falls and landings
var _tilt := 0.0
var _known := {}  # the sheets of the weapons the player has: none is loaded in the middle of a fight, none is kept in vain
var _ready_made: Array[Texture2D] = []  # kept, so that taking a weapon up never waits for the disk


static func has(id: String) -> bool:
	return id in Config.of("arms")["weapons"] and not "--arms=old" in OS.get_cmdline_user_args()


func _init() -> void:
	for id: String in _own["weapons"]:
		_ready_made.append(load(WAY % ["flash_", id]))
	for id: String in _own["case"]["size"]:
		for what: String in ["", "_n", "_m"]:
			_ready_made.append(load(WAY % [id, what]))
	_gun = _sheet(126)
	_saw = _sheet(127)
	_dress(_saw, "cutter", _own["own"]["cutter"]["canvas"][2], _own["own"]["cutter"]["canvas"][3])
	_saw.material_override.shader = preload("res://shaders/arms_saw.gdshader")
	_saw.material_override.set_shader_parameter("worn", 0.0)
	_saw.material_override.set_shader_parameter("bare_light", 0.22)
	for id: String in ["power", "shine"]:  # its disc is flat and large
		_saw.material_override.set_shader_parameter(id, Config.of("saw")[id])
	for i in 9:  # the rifle has eight in the air
		_shells.append(_sheet(124))
	_fire = _sheet(125)
	var burning := ShaderMaterial.new()
	burning.shader = preload("res://shaders/burst.gdshader")
	burning.render_priority = 125
	_fire.material_override = burning


func _sheet(before: int) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = QuadMesh.new()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/arms.gdshader")
	mat.render_priority = before
	mat.set_shader_parameter("rim", _own["rim"])
	mat.set_shader_parameter("shine", _own["shine"])
	mat.set_shader_parameter("power", _own["power"])
	for id: String in ["mirror_power", "bare_light", "worn"]:
		mat.set_shader_parameter(id, _own[id])
	mat.set_shader_parameter("outline", Vector3(_own["outline"][0], _own["outline"][1], _own["outline"][2]))
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = Vector3(0, 0, -0.6)
	node.extra_cull_margin = 4.0
	node.visible = false
	add_child(node)
	return node


## `wide`, `high`: of one frame, in rows of the screen; the picture itself may be finer.
func _dress(node: MeshInstance3D, id: String, wide: float, high: float) -> void:
	if node.get_meta("id", "") == id:
		return
	node.set_meta("id", id)
	for what: String in ["", "_n", "_m"]:
		_known[WAY % [id, what]] = load(WAY % [id, what])
	var look: Texture2D = load(WAY % [id, ""])
	node.material_override.set_shader_parameter("tex", look)
	node.material_override.set_shader_parameter("facing", load(WAY % [id, "_n"]))
	node.material_override.set_shader_parameter("made", load(WAY % [id, "_m"]))
	node.material_override.set_shader_parameter("frames", roundf(look.get_width() * high / (look.get_height() * wide)))


## `at`: the left upper corner in pixels from the crosshair; whole pixels of the room's picture.
func _put(node: MeshInstance3D, at: Vector2, size: Vector2, zoom := 1.0) -> void:
	var k := _screen.y / float(_own["rows"]) * zoom
	var from := (at * k).round() if zoom == 1.0 else at * k
	var middle := from + size * k / 2.0
	node.material_override.set_shader_parameter("place", Vector4(middle.x * 2.0 / _screen.x, -middle.y * 2.0 / _screen.y, size.x * k / _screen.x, size.y * k / _screen.y))
	node.visible = true


## `lag`: how far the weapon hangs behind the view, in pixels of the old pictures (360 to a screen).
func tick(b: Battle, dt: float, lag: Vector2, screen: Vector2) -> void:
	_screen = screen
	var p := b.player
	var w := b.arsenal.current
	var on := p.alive and not b.finished
	_gun.visible = false
	_fire.visible = false
	_saw.visible = false
	_fly(dt, w)
	for s in _shells:
		s.visible = false
	if not on:
		return
	var eye := p.eye()
	var layer := b.view.layer_of(b.level.cell(eye.x, eye.z))
	var region := b.level.region_at(p.pos)
	var here := b.view.lamps.sum(eye, b.view.time)
	_around = _around.lerp(Vector3(here.r, here.g, here.b).limit_length(2.5), 1.0 - exp(-dt / 0.12))
	var faint := b.view.lamps.faint(region, b.view.time) if region else Color(0.02, 0.02, 0.03)
	for node: MeshInstance3D in [_gun, _saw] + _shells:
		node.layers = layer
		node.material_override.set_shader_parameter("faint", Vector3(faint.r, faint.g, faint.b))
		node.material_override.set_shader_parameter("around", _around)
	var per := float(_own["rows"]) / 360.0
	var hang := (p.sway() + Vector2(lag.x, maxf(lag.y, 0.0))) * 1.6 * per
	if _first > 0 and not b.sawing():  # drawn once as a speck, so the first cut waits for nothing
		_first -= 1
		_put(_saw, Vector2.ZERO, Vector2.ONE * 0.01)
	if b.sawing():
		_hold_saw(b, dt, hang)
	if not has(w.id):
		return
	_dress(_gun, sheet(w), _points[w.id]["canvas"][2], _points[w.id]["canvas"][3])
	_gun.material_override.set_shader_parameter("shine", _own["own"].get(w.id, {}).get("shine", _own["shine"]))  # a flat top mirrors a lamp all at once
	_gun.material_override.set_shader_parameter("power", _own["own"].get(w.id, {}).get("power", _own["power"]))  # pale paint needs less light than black steel
	var spot: Dictionary = _points[w.id]
	var muzzle := Vector2(spot["muzzle"][0], spot["muzzle"][1])
	var way := muzzle.normalized()
	var kick: Array = _own["recoil"][w.id]
	var back := maxf(0.0, 1.0 - w.since() / float(kick[1]))
	var shift := hang + way * float(kick[0]) * back * back + Vector2(0, b.arsenal.lowered() * float(_own["rows"]) * 0.5 + p.recoil * 150.0 * per)
	var done := _handle(b, dt, w, per)
	shift += Vector2(done.x, done.y) * per + _hang * per
	var blow := b.arsenal.thrust()
	shift -= Vector2(70, 34) * per * blow
	var zoom := (1.0 + 0.34 * blow) * done.w
	_gun.material_override.set_shader_parameter("roll", deg_to_rad(done.z + _tilt))
	_gun.material_override.set_shader_parameter("aspect", screen.x / screen.y)
	var f := w.frame()
	var loose: Array = _own.get("lets_go", {}).get(w.id, [])  # the left hand lets go for a blow or the cutter and comes back
	var free := maxf(blow, b.arsenal.lowered())
	if free > 0.12 and f == 0 and not loose.is_empty():
		f = loose[0] if free < 0.4 else loose[1]
	var part: Array = spot["canvas"]
	_gun.material_override.set_shader_parameter("frame", float(f))
	_put(_gun, Vector2(part[0], part[1]) + shift, Vector2(part[2], part[3]), zoom)
	var glare := Color(w.glare[0], w.glare[1], w.glare[2])
	var heat := (1.0 if f == 1 else maxf(0.0, 1.0 - w.since() / 0.1) * 0.35) * float(_own["fire"])
	_gun.material_override.set_shader_parameter("fire", Vector3(glare.r, glare.g, glare.b) * heat + Vector3(1.0, 0.28, 0.05) * maxf(0.0, w.warm - 0.45) * 9.0)  # a hot barrel glows
	if f == 1:
		var n := float(_own["flash"]["size"][w.id]) * w.burst_size
		_fire.material_override.set_shader_parameter("tex", load(WAY % ["flash_", w.id]))
		var end: Array = spot.get("flash%d" % w.parts, spot["flash"])
		var at := Vector2(end[0], end[1]) - way * float(_own["flash"]["ahead"]) + shift
		var fire := at * tan(deg_to_rad(Battle.FOV) / 2.0) / (float(_own["rows"]) / 2.0) * 0.85
		_gun.material_override.set_shader_parameter("fire_at", Vector3(fire.x - 0.04, -fire.y + 0.06, -0.68))
		_fire.material_override.set_shader_parameter("blue", w.blue)
		_fire.material_override.set_shader_parameter("frame", float(_burst & 3))
		_fire.material_override.set_shader_parameter("turn", Vector2(1 if _burst & 4 else -1, 1 if _burst & 8 else -1))
		_put(_fire, at - Vector2(n, n) / 2.0, Vector2(n, n), zoom)
	for i in mini(_flying.size(), _shells.size()):
		var c: Array = _flying[i]
		var n := float(_own["case"]["size"][c[4]])
		_dress(_shells[i], c[4], n, n)
		_shells[i].material_override.set_shader_parameter("frame", float(posmod(int(c[2]), int(_own["case"]["frames"]))))
		_put(_shells[i], c[0] - Vector2(n, n) / 2.0, Vector2(n, n))


## The name of its pictures: with the parts that are on it.
static func sheet(w: Weapon) -> String:
	return w.id + (str(w.parts) if w.parts > 0 else "")


## Loads what the player carries or can find here and lets go of the rest; at the start of a level, when a weapon is
## taken, a part found. What the next part will show is fetched by the way: nobody waits for it.
func get_ready(b: Battle) -> void:
	var a := b.arsenal
	var now := {}
	for i in b.pickups:
		if i.data.has("weapon") and has(i.data["weapon"]) and not a.has(i.data["weapon"]):
			for what: String in ["", "_n", "_m"]:
				var path := WAY % [i.data["weapon"], what]
				now[path] = _known[path] if _known.has(path) else load(path)
	for w in a.weapons:
		if not has(w.id):
			continue
		for what: String in ["", "_n", "_m"]:
			var path := WAY % [sheet(w), what]
			now[path] = _known[path] if _known.has(path) else load(path)
			if a.parts > 0 and a.lacks(w) > 0:
				ResourceLoader.load_threaded_request(WAY % [w.id + str(a.lacks(w)), what])
	_known = now


## Begins to turn the weapon over and look at it.
func inspect(b: Battle) -> void:
	if _act.is_empty() and b.arsenal.lowered() == 0.0 and not b.sawing():
		_begin(b.arsenal.current.id, "inspect")


func _begin(id: String, what: String) -> void:
	var own: Dictionary = _moves[id]
	_shown_by = id
	_act = own[what]
	_act_rolls = (own["heard"] as Array).duplicate() if what == "load" else []
	_act_t = 0.0


## Right, down, degrees and how large, on top of everything else: after some shots it is seen to, each weapon in its
## own way; left alone for long it is looked at. A shot, a blow or another weapon ends that at once.
func _handle(b: Battle, dt: float, w: Weapon, _per: float) -> Vector4:
	var p := b.player
	var f := p.forward()
	var aside := p.vel.dot(Vector2(-f.y, f.x)) / Player.SPEED
	var ease_in := 1.0 - exp(-dt * 9.0)
	_tilt = lerpf(_tilt, clampf(aside, -2.0, 2.0) * float(_moves["lean"]), ease_in)
	var air := 0.0 if p.on_floor else clampf(-p.fall, -9.0, 9.0)
	_hang = _hang.lerp(Vector2(-aside * 3.0, air * float(_moves["air"])), ease_in)
	if w.passed(0.0):
		_shots += 1
	var busy := w.since() < maxf(w.pause, 0.45) or b.arsenal.lowered() > 0.0 or b.arsenal.thrust() > 0.0 or b.sawing()
	if w.id != _shown_by and not _act.is_empty() or busy:
		_act = []
	if w.id != _shown_by:
		_shown_by = w.id
		_shots = 0
	_idle = 0.0 if busy or p.vel.length() > 0.5 or b.in_danger() else _idle + dt
	if _act.is_empty():
		if not busy and _shots >= int(_moves[w.id]["after"]):
			_shots = 0
			_begin(w.id, "load")
		elif _idle > float(_moves["idle"]):
			_idle = 0.0
			_begin(w.id, "inspect")
		return Vector4(0, 0, 0, 1)
	_act_t += dt
	while not _act_rolls.is_empty() and _act_t >= float(_act_rolls[0][0]):
		b.sounds.play(_act_rolls[0][1], 5.0, float(_act_rolls[0][2]))
		_act_rolls.pop_front()
	var from := [0.0, 0.0, 0.0, 0.0, 1.0]
	for to: Array in _act:
		if _act_t < float(to[0]):
			var k := smoothstep(float(from[0]), float(to[0]), _act_t)
			return Vector4(lerpf(from[1], to[1], k), lerpf(from[2], to[2], k), lerpf(from[3], to[3], k), lerpf(from[4], to[4], k))
		from = to
	_act = []
	return Vector4(0, 0, 0, 1)


func _fly(dt: float, w: Weapon) -> void:
	var own: Dictionary = _own["case"]
	for c: Array in _flying:
		c[1].y += float(own["fall"]) * dt
		c[0] += c[1] * dt
		c[2] += float(own["spin"]) * dt
		c[3] -= dt
	_flying = _flying.filter(func(c: Array) -> bool: return c[3] > 0.0)
	if not has(w.id):
		return
	if w.passed(0.0):
		_burst = (_burst + randi_range(1, 15)) % 16
	if w.case != "" and w.passed(w.case_at):
		var loose := float(own["scatter"])
		var from: Array = _points[w.id]["window"]
		_flying.append([Vector2(from[0], from[1]), Vector2(own["speed"][0], own["speed"][1]) * Vector2(randf_range(1.0 - loose, 1.0 + loose),
				randf_range(1.0 - loose, 1.0 + loose)), randf() * 10.0, float(own["seconds"]), w.case])


## The cutter comes in from the right, goes through from right to left while it shakes, and is gone.
func _hold_saw(b: Battle, dt: float, hang: Vector2) -> void:
	var own: Dictionary = Config.of("saw")
	var t := b.saw_time()
	var bites := float(own["bites"])
	var parts := float(own["parts"])
	var all := float(own["seconds"])
	var out := Vector2(own["from"][0], own["from"][1])
	var start := Vector2(own["start"][0], own["start"][1])
	var end := Vector2(own["end"][0], own["end"][1])
	var at := start
	var free := float(own["lower"])  # the weapon goes down first
	if t < bites:
		at = out.lerp(start, ease(maxf(t - free, 0.0) / (bites - free), 0.35))
	elif t < parts:
		var k := (t - bites) / (parts - bites)
		at = start.lerp(end, k * k * 0.6 + k * 0.4) + Vector2(sin(t * 71.0) + 0.5 * sin(t * 113.0), sin(t * 83.0 + 1.0)) * float(own["shake"]) * 0.7
	else:
		at = end.lerp(end + Vector2(-260, 460), ease((t - parts) / (all - parts), 1.8))
	var part: Array = _points["cutter"]["canvas"]
	var k0 := _screen.y / float(_own["rows"])
	var e := b.sawn()
	if e:  # the disc comes to where the body parts
		var cam := get_viewport().get_camera_3d()
		var there := cam.unproject_position(b.saw_at()).y / get_viewport().get_visible_rect().size.y - 0.5
		_aims = clampf(there * float(_own["rows"]) - DISC.y - float(part[1]) - start.y, own["aims"][0], own["aims"][1])
		_far = -(cam.global_transform.affine_inverse() * b.saw_at()).z + e.radius + 0.25
	at.y += _aims * smoothstep(free, bites, t) * (1.0 - smoothstep(parts, all, t))
	var deep := smoothstep(bites * 0.7, bites + 0.1, t) * (1.0 - smoothstep(parts, parts + 0.05, t))
	_saw.material_override.set_shader_parameter("skin", lerpf(float(own["skin"][0]), float(own["skin"][1]), deep) if deep > 0.0 else 9.0)
	_saw.material_override.set_shader_parameter("behind", _far)
	_saw.material_override.set_shader_parameter("bloody", smoothstep(bites, parts, t))
	if e and e.beast and t > bites:
		e.beast.tell(&"slit", 0.5 + (at.x + hang.x + float(part[0]) + DISC.x) * k0 / _screen.x)
	_turn += dt * float(own["spin"])
	_saw.material_override.set_shader_parameter("frame", float(int(_turn) % 3))
	var spray := 1.0 if t >= bites and t < parts else 0.0
	_saw.material_override.set_shader_parameter("fire", Vector3(1.0, 0.5, 0.18) * spray * randf_range(0.2, 1.0) * float(own["glow"]))
	_saw.material_override.set_shader_parameter("fire_at", Vector3(-0.08, 0.05, -0.8))
	_put(_saw, Vector2(part[0], part[1]) + at + hang, Vector2(part[2], part[3]))
