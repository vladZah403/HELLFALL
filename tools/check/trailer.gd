extends SceneTree
## Plays the staged scenes of the trailer for a camera that is led by hand; tools/trailer.py films, cuts and sets them to music.
## --level=dock: only the scenes of that level (a film has one level); --marks=FILE: where each scene begins, as JSON.
## A scene: at (x, z, degrees), beats, gun ("" = no weapon in the picture, a camera flies), foes [id, ahead, aside, share of health],
## part: what is mounted on it, go (x aside, y ahead), and what is told in _scene.

const BEAT := 0.428571
const DT := 1.0 / 60.0

const SCENES := [
	# the quiet part: where it goes, and what waits there
	{"id": "nave", "lv": "cathedral", "at": [27.8, 39.0, 0], "beats": 6, "fly": [56.0, 39.0, 0], "low": 0.5, "rise": 1.6, "tilt": 0.1, "fov": 88},
	{"id": "ice", "lv": "mine", "at": [27.0, 56.0, -10], "beats": 6, "foes": [["sniper", 13.0, 3.4, 9], ["stalker", 8.0, 2.0, 9]], "fly": [31.4, 57.0, 14], "low": 1.4, "rise": -0.9, "tilt": 0.05, "fov": 88},
	{"id": "sea", "lv": "hell", "at": [12.8, 39.0, -20], "beats": 6, "fly": [21.0, 37.5, 14], "low": 2.6, "rise": -1.2, "tilt": -0.12, "fov": 90},
	{"id": "horde", "lv": "cathedral", "at": [28.0, 39.0, 0], "beats": 6, "low": -0.75, "slow": 0.4, "tilt": 0.16, "fov": 62, "walkers": true,
		"foes": [["hunter", 6.0, 0.0, 9], ["hunter", 7.4, -1.5, 9], ["shooter", 9.0, 1.7, 9], ["crawler", 5.6, 1.3, 9], ["crawler", 6.4, -2.4, 9], ["brute", 10.5, 0.2, 9]]},
	{"id": "camp", "lv": "plateau", "at": [84.9, 18.6, 180], "beats": 6, "fly": [81.4, 18.6, 180], "low": -0.2, "rise": 0.7, "tilt": 0.06, "fov": 84},
	{"id": "organ", "lv": "cathedral", "at": [60.0, 41.4, -20], "beats": 6, "fly": [63.0, 37.0, -34], "low": -0.3, "rise": 0.5, "tilt": 0.08, "fov": 78},
	# one picture of every level, for the site
	{"id": "still_dock", "lv": "dock", "at": [19.0, 49.6, 0], "beats": 1, "low": 0.6, "fov": 88},
	{"id": "still_lab", "lv": "lab", "at": [13.4, 77.4, -90], "beats": 1, "fov": 88},
	{"id": "still_plateau", "lv": "plateau", "at": [84.4, 18.6, 180], "beats": 1, "tilt": 0.05, "fov": 86},
	{"id": "still_forge", "lv": "forge", "at": [27.0, 26.0, 20], "beats": 1, "low": 0.5, "fov": 88},
	{"id": "still_cathedral", "lv": "cathedral", "at": [27.8, 39.0, 0], "beats": 1, "low": 0.5, "fov": 88},
	{"id": "still_mine", "lv": "mine", "at": [68.8, 56.0, 0], "beats": 1, "low": 0.9, "fov": 88},
	{"id": "still_hell", "lv": "hell", "at": [15.0, 38.6, -12], "beats": 1, "low": 2.2, "tilt": -0.1, "fov": 88},
	# the fight
	{"id": "pump", "lv": "dock", "at": [20.0, 48.0, 4], "beats": 5, "gun": "shotgun", "go": [0.25, 1.0],
		"foes": [["hunter", 4.2, -0.5, 0.35], ["hunter", 7.5, 1.6, 0.3], ["crawler", 6.0, -2.0, 0.5], ["shooter", 10.5, 0.3, 0.3]]},
	{"id": "spin", "lv": "dock", "at": [32.0, 83.0, 38], "beats": 5, "gun": "shotgun", "go": [-0.8, 0.5], "dash": 0.75,
		"foes": [["hunter", 3.0, 0.4, 0.3], ["hunter", -3.6, 1.0, 0.3], ["shooter", -5.4, -2.0, 0.3], ["crawler", 3.4, 3.4, 0.4]]},
	{"id": "barrels", "lv": "lab", "at": [78.0, 45.5, 8], "beats": 5, "gun": "rifle", "go": [0.6, 0.1], "blow": true, "things": [["barrel", 6.2, 0.2], ["barrel", 7.4, -1.6], ["barrel", 8.0, 1.6], ["box", 6.0, -2.4]],
		"foes": [["shooter", 7.6, 0.4, 0.5], ["hunter", 8.4, -1.0, 0.5], ["shooter", 9.4, 1.2, 0.5], ["hunter", 9.8, -2.2, 0.5], ["crawler", 6.8, 1.2, 0.5]]},
	{"id": "bolt", "lv": "lab", "at": [78.0, 45.5, 8], "beats": 5, "gun": "lance", "go": [0.6, 0.3],
		"foes": [["shooter", 5.0, 0.0, 0.5], ["warder", 7.0, 1.8, 0.4], ["shooter", 7.5, -1.6, 0.5], ["moth", 5.5, 2.4, 0.5]]},
	{"id": "burn", "lv": "cathedral", "at": [28.4, 39.0, 0], "beats": 5, "gun": "burner", "go": [-0.3, 0.7],
		"foes": [["hunter", 3.6, -0.6, 0.5], ["hunter", 4.6, 1.0, 0.5], ["crawler", 4.0, 2.0, 0.6], ["burster", 7.0, -1.4, 0.4], ["hunter", 7.4, 0.6, 0.5]]},
	{"id": "snipe", "lv": "mine", "at": [22.8, 56.0, 0], "beats": 4, "gun": "rifle", "go": [1.0, 0.4], "dash": 0.4,
		"foes": [["sniper", 9.0, 0.6, 0.6], ["stalker", 4.2, -1.4, 0.4], ["stalker", 5.4, 2.0, 0.4]]},
	{"id": "quick", "lv": "plateau", "at": [100.0, 63.4, 0], "beats": 4, "gun": "pistol", "go": [0.8, 0.6],
		"foes": [["hunter", 3.4, 0.2, 0.2], ["shooter", 5.0, -1.4, 0.2], ["hunter", 5.6, 1.6, 0.2]]},
	{"id": "boom", "lv": "hell", "at": [13.4, 39.0, 0], "beats": 5, "gun": "launcher", "go": [-0.6, 0.4],
		"foes": [["brute", 6.2, 0.3, 0.3], ["hunter", 6.0, -1.8, 0.4], ["shooter", 9.0, 1.6, 0.4], ["hunter", 9.4, -0.6, 0.4], ["crawler", 7.4, 1.6, 0.4]]},
	# it holds its breath
	{"id": "saw", "lv": "dock", "at": [52.0, 49.6, 4], "beats": 5, "gun": "shotgun", "saw": true, "slow": 0.42, "fov": 74, "foes": [["hunter", 1.35, 0.0, 0.1]]},
	# the one under the ice
	{"id": "eye", "lv": "hell", "at": [72.0, 39.0, 0], "beats": 6, "low": -0.8, "tilt": 0.22, "fov": 58, "slow": 0.6, "fly": [75.8, 39.0, 0], "foes": [["lord", 7.6, 0.0, 9]], "attack": "stamp"},
	{"id": "gaze", "lv": "hell", "at": [70.0, 41.0, -10], "beats": 7, "gun": "launcher", "go": [1.0, 0.1], "dash": 1.9, "foes": [["lord", 9.0, 0.0, 9]], "attack": "gaze"},
	{"id": "orbit", "lv": "hell", "at": [72.0, 39.0, 0], "beats": 6, "orbit": 2.8, "low": -0.7, "tilt": 0.2, "fov": 78, "slow": 0.7, "foes": [["lord", 6.0, 0.0, 9]], "attack": "halo"},
	{"id": "rage", "lv": "hell", "at": [70.0, 38.0, 6], "beats": 7, "gun": "rifle", "go": [-1.0, 0.25], "dash": 1.2, "foes": [["lord", 7.0, 0.0, 0.5], ["crawler", 4.0, 2.4, 0.4], ["hunter", 5.0, -2.6, 0.4]], "attack": "fan"},
	{"id": "maw", "lv": "hell", "at": [72.0, 39.0, 0], "beats": 5, "low": -0.5, "tilt": 0.3, "fov": 74, "slow": 0.6, "fly": [75.4, 39.0, 0], "foes": [["lord", 6.4, 0.0, 9]], "attack": "claws"},
	# the tricks of the other two
	{"id": "charge", "lv": "forge", "at": [65.5, 92.0, 180], "beats": 9, "low": -0.35, "tilt": 0.1, "fov": 80, "things": [["pillar", 5.0, 0.0]], "foes": [["warden", 14.0, 0.0, 9]], "attack": "charge"},
	{"id": "night", "lv": "cathedral", "at": [106.6, 39.0, 180], "beats": 10, "gun": "rifle", "go": [0.5, 0.0], "foes": [["bishop", 8.0, 0.0, 9]], "attack": "night"},
	# the lurker by itself, not in the trailer: tools/trailer.py GODOT WORKDIR shoot lab:lurk_comes,lurk_duel ...
	{"id": "lurk_comes", "lv": "lab", "at": [78.0, 45.5, 8], "beats": 10, "low": -0.3, "tilt": 0.1, "fov": 72, "foes": [["lurker", 10.0, 0.0, 9]]},
	{"id": "lurk_duel", "lv": "lab", "at": [78.0, 45.5, 8], "beats": 14, "gun": "shotgun", "go": [0.7, -0.1], "dash": 2.2, "foes": [["lurker", 9.0, 0.6, 1.4]]},
	{"id": "lurk_pack", "lv": "cathedral", "at": [28.4, 39.0, 0], "beats": 16, "gun": "rifle", "go": [-0.7, 0.1], "dash": 1.4, "foes": [["lurker", 8.0, -0.8, 1.0], ["hunter", 7.0, 1.8, 0.7], ["lurker", 12.0, 1.0, 1.0], ["crawler", 6.0, -2.0, 0.8]]},
	{"id": "lurk_saw", "lv": "dock", "at": [52.0, 49.6, 4], "beats": 6, "gun": "shotgun", "saw": true, "slow": 0.5, "fov": 78, "foes": [["lurker", 1.6, 0.0, 0.08]]},
	{"id": "saw_brute", "lv": "lab", "at": [28.0, 43.0, 0], "beats": 6, "gun": "shotgun", "saw": true, "slow": 0.55, "foes": [["brute", 1.6, 0.0, 0.08]]},
	{"id": "saw_suit", "lv": "lab", "at": [28.0, 43.0, 0], "beats": 5, "gun": "shotgun", "saw": true, "slow": 1.0, "foes": [["shooter", 1.4, 0.0, 0.08]]},
	{"id": "saw_horned", "lv": "lab", "at": [28.0, 43.0, 0], "beats": 6, "gun": "shotgun", "saw": true, "slow": 0.5, "foes": [["hunter", 1.4, 0.0, 0.08]]},
	{"id": "lurk_boom", "lv": "hell", "at": [13.4, 39.0, 0], "beats": 9, "gun": "launcher", "go": [-0.6, 0.0], "foes": [["lurker", 8.0, 0.3, 0.5], ["lurker", 10.5, -1.8, 0.5], ["hunter", 9.4, 1.6, 0.4]]},
]

var g: Variant
var b: Battle
var p: Player
var marks := []
var _spin := 0.0  # how fast the view turns
var _nod := 0.0
var _roll := 0.0
var _kick := 0.0


func _option(id: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(id):
			return a.trim_prefix(id)
	return ""


func _initialize() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://trailer_"
	g.playing = false
	g.set_process(false)
	g.menu.values["skill"] = 1.0
	g.menu.values["sharp"] = 2.0  # every pixel of the film is one of the picture
	g._fit()
	g.menu.close()
	for s: Dictionary in SCENES:
		if s["lv"] == _option("--level=") and (_option("--only=") == "" or s["id"] in _option("--only=").split(",")):
			await _scene(s)
	var f := FileAccess.open(_option("--marks="), FileAccess.WRITE)
	f.store_string(JSON.stringify(marks))
	f.close()
	quit()


func _scene(s: Dictionary) -> void:
	seed(int(s.get("seed", 4)))
	g.level_no = g.LEVELS.find(s["lv"])
	g.carry = {}
	g.begin()
	b = g.battle
	p = b.player
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	g.hud.visible = false
	g.hud.modulate.a = 0.0
	g.music.stop()
	g.music.song.stop()
	var at: Array = s["at"]
	p.pos = Vector3(at[0], b.level.floor_h[b.level.cell(at[0], at[1])], at[1])
	p.angle = deg_to_rad(at[2])
	var f := p.forward()
	var side := Vector2(-f.y, f.x)
	var armed := s.has("gun")
	if armed:
		for id in ["shotgun", "rifle", "lance", "launcher", "burner"]:
			b.arsenal.take_weapon(id)
		b.arsenal.hold(s["gun"])
		if s.has("part"):
			b.arsenal.own(s["gun"], s["part"])
			b.arsenal.rebuild(s["gun"], s["part"])
	g.arms.visible = armed
	for t: Array in s.get("things", []):
		var where := Vector2(p.pos.x, p.pos.z) + f * float(t[1]) + side * float(t[2])
		var thing := Thing.make(t[0], Vector3(where.x, b.level.floor_h[b.level.cell(where.x, where.y)], where.y), b, "shells" if t[0] == "box" else "")
		b.view.get_parent().add_child(thing)
		b.canisters.append(thing)
	var lord: Boss = null
	for t: Array in s.get("foes", []):
		var where := Vector2(p.pos.x, p.pos.z) + f * float(t[1]) + side * float(t[2])
		var e := b.add_enemy(t[0], Vector3(where.x, b.level.floor_h[b.level.cell(where.x, where.y)], where.y), rad_to_deg((Vector2(p.pos.x, p.pos.z) - where).angle()))
		e.hp = float(e.def["hp"]) * float(t[3])
		e.wake()
		if e is Boss:
			lord = e
	_spin = 0.0
	_nod = 0.0
	_roll = 0.0
	_kick = 0.0
	var pace := float(s.get("slow", 1.0))
	var loud: float = g.sounds.volume
	g.sounds.volume = 0.0
	for i in 24:  # the lamps find their places, monsters are in step
		_step(DT, Vector2.ZERO, false, s)
	if lord:
		lord._attack = s["attack"]
		lord._set_state(Enemy.WIND)
	g.sounds.volume = loud
	await process_frame
	await process_frame
	marks.append({"id": s["id"], "from": Engine.get_process_frames()})
	var count := int(float(s["beats"]) * BEAT / DT)
	var start := p.pos
	var middle := lord.position if lord else Vector3.ZERO
	for i in count:
		var k := float(i) / count
		var t := i * DT
		if s.has("fly"):
			var to: Array = s["fly"]
			var way := k * k * (3.0 - 2.0 * k) * 0.5 + k * 0.5
			p.pos = Vector3(lerpf(at[0], to[0], way), p.pos.y, lerpf(at[1], to[1], way))
			p.angle = lerp_angle(deg_to_rad(at[2]), deg_to_rad(to[2]), way)
		elif s.has("orbit"):
			var a := Vector2(start.x - middle.x, start.z - middle.z).rotated(float(s["orbit"]) * (k - 0.5))
			p.pos = Vector3(lord.position.x + a.x, p.pos.y, lord.position.z + a.y)
			p.angle = (-a).angle()
		var go := Vector2.ZERO
		if s.has("go"):
			go = Vector2(s["go"][0], s["go"][1])
			if int(t / 1.15) % 2 == 1:
				go.x = -go.x
			if absf(t - float(s.get("dash", -9.0))) < DT * 0.6:
				p.dash(Vector2(signf(go.x), 0.3))
		if s.has("saw") and i == 6:
			b.bash()
		var fire := false
		if armed and not s.has("saw"):
			var barrel: Thing = null
			for c in b.canisters:
				if s.has("blow") and t < 1.1 and c is Thing and (c as Thing).id == "barrel" and c.position.distance_to(start) < 9.0:
					barrel = c
			fire = _aim(DT, barrel)
		_step(DT * pace, go, fire, s, k)
		await process_frame
	marks[-1]["to"] = Engine.get_process_frames()


## The hand on the mouse: a quick, round flick to the nearest one, then it stays on the target.
func _aim(dt: float, thing: Thing = null) -> bool:
	var best: Enemy = null
	var least := INF
	for e in b.enemies:
		if e.alive():
			var d := Vector2(e.position.x - p.pos.x, e.position.z - p.pos.z)
			var cost := d.length() + 1.6 * absf(angle_difference(p.angle, d.angle()))
			if cost < least and b.level.sees(p.eye(), e.chest()):
				best = e
				least = cost
	var off := 0.0
	var up := -p.pitch
	if best or thing:
		var d := (thing.position + Vector3.UP * 0.5 if thing else best.chest()) - p.eye()
		off = angle_difference(p.angle, Vector2(d.x, d.z).angle())
		up = atan2(d.y, Vector2(d.x, d.z).length()) - p.pitch
	_spin = lerpf(_spin, clampf(off * 11.0, -8.0, 8.0), 1.0 - exp(-16.0 * dt))
	_nod = lerpf(_nod, clampf(up * 9.0, -4.0, 4.0), 1.0 - exp(-14.0 * dt))
	p.angle = fposmod(p.angle + _spin * dt, TAU)
	p.pitch += _nod * dt
	return (best != null or thing != null) and absf(off) < 0.12


func _step(dt: float, go: Vector2, fire: bool, s: Dictionary, k := 0.0) -> void:
	p.hp = 100.0
	p.armor = 100.0
	var ammo: String = b.arsenal.current.ammo
	if ammo:
		b.arsenal.ammo[ammo] = 90
	b.free_aim = true
	var keep := p.pos
	g.tick(dt, go, 0.0, fire)
	if s.has("fly") or s.has("orbit"):
		p.pos = keep
	b.view._process(dt)
	var cam: Camera3D = g.camera
	cam.position.y += float(s.get("low", 0.0)) + float(s.get("rise", 0.0)) * k
	if s.has("tilt"):
		cam.rotation.x += float(s["tilt"])
	# the camera leans into its turns and draws back from a shot
	_roll = lerpf(_roll, clampf(-_spin * 0.018 - go.x * 0.035, -0.14, 0.14), 1.0 - exp(-7.0 * dt))
	cam.rotation.z += _roll
	if s.has("gun") and b.arsenal.current.since() < 0.05:
		_kick = 1.0
	_kick *= exp(-9.0 * dt)
	cam.fov = float(s.get("fov", Battle.FOV + 6.0)) - _kick * 4.0 + (9.0 if p.dashing() else 0.0)
