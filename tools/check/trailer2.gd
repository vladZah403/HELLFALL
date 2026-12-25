extends "res://tools/check/trailer.gd"
## The scenes of the long trailer: first one walks through the dark, then all weapons with their parts, then everybody at once.
## More than in trailer.gd: `part` (of the gun), `walk` ([share of the time, x, z] ...), `looks` ([share, degrees, degrees up] ...),
## `dark` ([from, to] in shares: the lamps fail), `actors` (bodies without a will: id, path [[share, x, z] ...], act, rate, gone:
## from when on nobody is there, `near`: it stands so far before the eye from `from` on).

const LONG := [
	{"id": "w_start", "lv": "dock", "at": [3.6, 51.8, 8], "beats": 17, "gun": "shotgun", "fov": 76, "walk": [[0.0, 3.6, 51.8], [0.4, 6.6, 50.6], [0.75, 11.0, 50.0], [1.0, 15.0, 49.8]],
		"looks": [[0.0, 24, -4], [0.22, -34, -8], [0.45, -4, -26], [0.62, 2, -12], [0.8, 0, 0], [1.0, 2, 2]]},
	{"id": "w_hall", "lv": "dock", "at": [15.0, 49.8, 0], "beats": 15, "gun": "shotgun", "fov": 76, "walk": [[0.0, 15.0, 49.8], [0.5, 21.0, 49.4], [1.0, 26.6, 49.6]],
		"looks": [[0.0, 0, 2], [0.28, 14, -16], [0.46, 8, -3], [0.62, -16, 0], [0.8, -10, 6], [1.0, -14, 7]],
		"actors": [{"id": "hunter", "path": [[0.5, 27.2, 58.0], [0.66, 27.0, 41.0]], "act": "walk", "rate": 2.6}]},
	{"id": "w_cell", "lv": "dock", "at": [103.2, 19.0, -92], "beats": 12, "gun": "shotgun", "fov": 66, "walk": [[0.0, 103.2, 19.0], [1.0, 102.6, 14.6]],
		"looks": [[0.0, -70, -4], [0.3, -93, 0], [1.0, -92, 1]], "dark": [[0.6, 0.72]],
		"actors": [{"id": "caller", "path": [[0.0, 102.9, 10.9], [1.0, 102.9, 10.9]], "act": "idle", "rate": 0.35, "gone": 0.66, "face": -90}]},
	{"id": "w_tanks", "lv": "lab", "at": [12.0, 82.6, -90], "beats": 13, "gun": "shotgun", "fov": 78, "walk": [[0.0, 12.0, 82.6], [1.0, 12.2, 75.6]],
		"looks": [[0.0, -96, -4], [0.35, -128, 4], [0.65, -70, 3], [1.0, -90, 4]]},
	{"id": "w_nailed", "lv": "lab", "at": [48.6, 17.6, -60], "beats": 9, "gun": "shotgun", "fov": 66, "walk": [[0.0, 48.6, 17.6], [0.6, 50.8, 16.6], [1.0, 51.0, 15.5]], "looks": [[0.0, -20, -8], [0.35, -62, -2], [0.6, -88, 4], [1.0, -91, 8]]},
	{"id": "w_dark", "lv": "lab", "at": [78.0, 67.4, 180], "beats": 15, "gun": "shotgun", "fov": 74, "walk": [[0.0, 78.0, 67.4], [0.6, 73.0, 67.5], [1.0, 72.0, 67.5]],
		"looks": [[0.0, 178, -3], [0.4, 184, 0], [0.55, 150, 0], [0.7, 206, 0], [0.82, 180, 2], [1.0, 180, 4]], "dark": [[0.36, 0.86]],
		"actors": [{"id": "hunter", "near": 2.3, "from": 0.86, "act": "strike", "rate": 0.55}]},
	{"id": "s_fight", "lv": "lab", "at": [73.0, 67.5, 180], "off": 0.8, "beats": 9, "gun": "shotgun", "go": [0.3, -0.12], "fov": 84,
		"foes": [["hunter", 2.2, 0.0, 0.39], ["crawler", 5.0, -1.4, 0.52], ["hunter", 7.5, 0.8, 0.39], ["crawler", 6.4, 1.3, 0.52]]},
	{"id": "h_forge", "lv": "forge", "at": [19.6, 33.6, 0], "beats": 7, "low": -0.8, "slow": 0.38, "tilt": 0.17, "fov": 60,
		"foes": [["hunter", 6.4, 0.2, 9], ["hunter", 8.0, -1.8, 9], ["hunter", 9.0, 2.0, 9], ["crawler", 5.8, 1.6, 9], ["crawler", 6.2, -1.6, 9], ["shooter", 10.0, 0.8, 9], ["brute", 11.0, -0.6, 9], ["stalker", 7.4, 3.0, 9]]},
	# the first picture of the site: with her, and without
	{"id": "still_cell", "lv": "dock", "at": [102.9, 17.6, -90], "beats": 5, "gun": "", "fov": 74, "walk": [[0.0, 102.9, 17.6], [1.0, 102.9, 17.6]], "looks": [[0.0, -90, 1], [1.0, -90, 1]],
		"actors": [{"id": "caller", "path": [[0.0, 102.7, 11.6], [1.0, 102.7, 11.6]], "act": "idle", "rate": 0.35, "gone": 0.6, "face": 90}]},
	# the weapons
	{"id": "g_pistol", "lv": "dock", "at": [67.6, 50.0, 2], "off": 0.4, "beats": 5, "gun": "pistol", "part": 1, "go": [-0.5, 0.1], "foes": [["hunter", 4.0, 0.3, 0.40], ["shooter", 5.6, -1.6, 0.40], ["hunter", 6.4, 1.6, 0.40], ["crawler", 5.0, 2.4, 0.60]]},
	{"id": "g_drum", "lv": "lab", "at": [78.0, 45.5, 6], "off": 0.6, "beats": 5, "gun": "shotgun", "part": 2, "go": [0.4, 0.1], "foes": [["hunter", 3.8, -0.4, 0.96], ["hunter", 5.6, 1.4, 0.96], ["crawler", 4.6, -2.0, 1.20], ["shooter", 7.6, 0.2, 0.96], ["burster", 8.0, -1.4, 0.72]]},
	{"id": "g_dragon", "lv": "cathedral", "at": [20.0, 41.0, -6], "beats": 5, "gun": "shotgun", "part": 3, "go": [-0.5, 0.5], "foes": [["hunter", 4.0, 0.2, 0.9], ["hunter", 5.2, -1.6, 0.9], ["crawler", 4.6, 1.8, 0.8], ["shooter", 7.4, 0.8, 0.8]]},
	{"id": "g_rifle", "lv": "plateau", "at": [86.0, 18.7, 180], "beats": 5, "gun": "rifle", "part": 2, "go": [0.9, 0.1], "foes": [["hunter", 5.0, 0.4, 0.5], ["shooter", 8.0, -1.8, 0.5], ["hunter", 6.4, 1.8, 0.5], ["brute", 9.4, 0.2, 0.3], ["crawler", 4.6, -1.6, 0.5]]},
	{"id": "g_lance", "lv": "mine", "at": [12.0, 37.0, 4], "beats": 5, "gun": "lance", "part": 3, "go": [0.5, 0.4], "foes": [["stalker", 4.6, 0.0, 0.5], ["stalker", 5.2, -1.8, 0.5], ["hunter", 5.6, 1.6, 0.5], ["warder", 7.6, 0.4, 0.4], ["crawler", 4.4, 2.4, 0.5]]},
	{"id": "g_launch", "lv": "hell", "at": [14.0, 38.0, 4], "off": 0.2, "beats": 5, "gun": "launcher", "part": 3, "go": [-0.7, 0.2], "foes": [["brute", 7.6, 0.2, 0.54], ["hunter", 7.0, -1.8, 0.72], ["hunter", 8.4, 1.8, 0.72], ["shooter", 9.6, -0.4, 0.72], ["crawler", 6.8, 1.0, 0.72]]},
	{"id": "g_burn", "lv": "forge", "at": [19.0, 37.4, -8], "beats": 5, "gun": "burner", "part": 2, "go": [0.3, 0.6], "foes": [["hunter", 3.4, 0.2, 0.7], ["burster", 5.4, -1.2, 0.5], ["hunter", 4.6, 1.4, 0.7], ["crawler", 3.8, -1.8, 0.7]]},
	{"id": "g_double", "lv": "dock", "at": [27.0, 87.4, 20], "beats": 5, "gun": "shotgun", "part": 1, "go": [-0.6, 0.6], "dash": 0.5, "foes": [["brute", 4.6, 0.2, 0.25], ["hunter", 3.4, -1.6, 0.4], ["hunter", 6.0, 1.6, 0.4]]},
	# larger and larger
	{"id": "e_rifle", "lv": "mine", "at": [42.0, 14.0, 4], "beats": 5, "gun": "rifle", "part": 3, "go": [0.8, 0.2], "foes": [["sniper", 10.0, 0.4, 0.5], ["stalker", 5.4, -1.8, 0.4], ["stalker", 6.2, 2.0, 0.4], ["moth", 5.8, 0.6, 0.5]]},
	{"id": "e_charge", "lv": "forge", "at": [65.6, 91.6, 180], "beats": 11, "low": -0.55, "tilt": 0.14, "fov": 72, "fly": [66.4, 90.4, 187], "things": [["pillar", 4.6, 0.2]], "foes": [["warden", 12.5, 0.2, 9]], "attack": "charge"},
	{"id": "e_night", "lv": "cathedral", "at": [97.0, 31.0, 176], "beats": 10, "gun": "lance", "part": 3, "go": [0.5, 0.05], "foes": [["bishop", 8.0, 0.0, 9], ["hunter", 6.0, 2.4, 0.5]], "attack": "night"},
	{"id": "e_saw", "lv": "cathedral", "at": [30.0, 39.4, 180], "beats": 6, "gun": "shotgun", "part": 3, "saw": true, "slow": 0.42, "fov": 76, "foes": [["lurker", 1.55, 0.0, 0.08]]},
	# everybody
	{"id": "x_sea", "lv": "hell", "at": [49.0, 39.0, 172], "beats": 6, "fly": [42.0, 39.0, 184], "low": 2.6, "rise": -1.5, "tilt": -0.1, "fov": 90},
	{"id": "x_swarm", "lv": "hell", "at": [73.0, 39.0, 0], "off": 0.2, "beats": 10, "gun": "launcher", "part": 3, "go": [0.8, -0.05], "dash": 2.6,
		"foes": [["hunter", 7.0, 0.0, 1.10], ["hunter", 8.0, -2.4, 1.10], ["hunter", 8.4, 2.4, 1.10], ["crawler", 6.0, 1.4, 1.10], ["crawler", 6.2, -1.6, 1.10], ["crawler", 7.4, 3.6, 1.10], ["shooter", 11.0, 1.0, 1.10], ["shooter", 11.4, -2.2, 1.10],
			["brute", 10.0, 0.0, 0.88], ["burster", 9.0, -3.8, 1.10], ["burster", 9.4, 3.8, 1.10], ["moth", 7.0, 0.8, 1.10], ["stalker", 8.8, 1.2, 1.10], ["warder", 12.0, 2.8, 1.10]]},
	{"id": "x_eye", "lv": "hell", "at": [70.0, 44.6, -34], "beats": 8, "low": -0.9, "tilt": 0.24, "fov": 60, "slow": 0.55, "fly": [74.6, 41.0, -24], "foes": [["lord", 9.4, 0.0, 9]], "attack": "stamp"},
	{"id": "x_gaze", "lv": "hell", "at": [69.0, 36.6, 12], "beats": 8, "gun": "burner", "part": 2, "go": [-1.0, 0.1], "dash": 1.7, "foes": [["lord", 8.6, 0.0, 9], ["crawler", 5.0, 2.6, 0.4]], "attack": "gaze"},
	{"id": "x_orbit", "lv": "hell", "at": [73.0, 39.0, 0], "beats": 7, "orbit": -3.4, "low": -0.8, "tilt": 0.22, "fov": 80, "slow": 0.7, "foes": [["lord", 5.6, 0.0, 9], ["hunter", 7.4, 3.4, 9], ["hunter", 7.4, -3.4, 9]], "attack": "halo"},
	{"id": "x_all", "lv": "hell", "at": [72.6, 39.4, -2], "off": 0.8, "beats": 11, "gun": "rifle", "part": 2, "go": [0.55, 0.1],
		"foes": [["lord", 11.0, 0.0, 9], ["hunter", 5.6, 0.8, 0.72], ["hunter", 6.6, -1.8, 0.72], ["crawler", 5.0, -2.8, 0.72], ["crawler", 5.4, 2.8, 0.72], ["shooter", 8.6, 3.2, 0.72], ["shooter", 8.6, -3.4, 0.72], ["burster", 7.6, 1.6, 0.72], ["hunter", 8.0, 0.2, 0.72], ["stalker", 6.8, 3.8, 0.72]], "attack": "fan"},
	{"id": "x_fan", "lv": "hell", "at": [70.0, 38.0, 6], "beats": 8, "gun": "shotgun", "part": 2, "go": [-0.9, 0.5], "dash": 1.3, "foes": [["lord", 6.6, 0.0, 9], ["crawler", 3.6, 2.2, 0.4], ["hunter", 4.4, -2.4, 0.4]], "attack": "claws"},
]

const ROOM := 3.4  # metres: nobody comes nearer in a fight, else one sees only horns
const ROOM_BOSS := 6.0


func _initialize() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://trailer2_"
	g.playing = false
	g.set_process(false)
	g.menu.values["skill"] = 1.0
	g.menu.values["sharp"] = 2.0  # every pixel of the film is one of the picture
	g._fit()
	g.menu.close()
	for s: Dictionary in LONG:
		if s["lv"] == _option("--level=") and (_option("--only=") == "" or s["id"] in _option("--only=").split(",")):
			if s.has("walk"):
				await _walk(s)
			else:
				await _scene(_apart(s))
	var f := FileAccess.open(_option("--marks="), FileAccess.WRITE)
	f.store_string(JSON.stringify(marks))
	f.close()
	quit()


## In a fight they begin farther away than the list says.
static func _apart(s: Dictionary) -> Dictionary:
	if not s.has("gun") or s.has("saw"):
		return s
	var one := s.duplicate(true)
	for t: Array in one.get("foes", []):
		t[1] = float(t[1]) * 1.15 + float(s.get("off", 2.2)) if t[0] != "lord" else maxf(9.0, t[1])
		t[2] = float(t[2]) * 1.3
	return one


## Whoever is too near is held off, as far as the walls allow.
func _step(dt: float, go: Vector2, fire: bool, s: Dictionary, k := 0.0) -> void:
	super(dt, go, fire, s, k)
	if not s.has("gun") or s.has("saw") or s.has("walk"):
		return
	for e in b.enemies:
		if not e.alive():
			continue
		var d := Vector2(e.position.x - p.pos.x, e.position.z - p.pos.z)
		var least := ROOM_BOSS if e is Boss else ROOM
		if d.length() < least and d.length() > 0.01:
			var to := e.position + Vector3(d.x, 0, d.y).normalized() * minf(least - d.length(), 9.0 * dt)
			if b.level.is_open(to + Vector3(0, 0.5, 0)):
				e.position = to


static func _on(path: Array, k: float, soft := false) -> Array:
	for i in path.size() - 1:
		if k <= path[i + 1][0]:
			var t := clampf(inverse_lerp(path[i][0], path[i + 1][0], k), 0.0, 1.0)
			t = t * t * (3.0 - 2.0 * t) if soft else t
			return [lerpf(path[i][1], path[i + 1][1], t), lerpf(path[i][2], path[i + 1][2], t)]
	return [path[-1][1], path[-1][2]]


func _walk(s: Dictionary) -> void:
	seed(4)
	g.level_no = g.LEVELS.find(s["lv"])
	g.carry = {}
	g.begin()
	b = g.battle
	p = b.player
	for e in b.enemies:
		e.queue_free()
	b.enemies.clear()
	b.ambushes.list.clear()
	g.hud.visible = false
	g.hud.modulate.a = 0.0
	g.music.stop()
	g.music.song.stop()
	p.pos = Vector3(s["at"][0], b.level.floor_h[b.level.cell(s["at"][0], s["at"][1])], s["at"][1])
	b.arsenal.take_weapon("shotgun")
	if s["gun"] != "":
		b.arsenal.hold(s["gun"])
	g.arms.visible = s["gun"] != ""
	var cast := []
	for a: Dictionary in s.get("actors", []):
		var one := Beast.make(a["id"], float(Enemy._all[a["id"]].get("bulk", 1.0)) if Enemy.knows(a["id"]) else 1.0)
		b.view.get_parent().add_child(one)
		one.visible = false
		cast.append(one)
	var count := int(float(s["beats"]) * BEAT / DT)
	var look: Array = _on(s["looks"], 0.0)
	p.angle = deg_to_rad(look[0])
	p.pitch = deg_to_rad(look[1])
	var loud: float = g.sounds.volume
	g.sounds.volume = 0.0
	for i in 24:
		_step(DT, Vector2.ZERO, false, s)
	g.sounds.volume = loud
	await process_frame
	await process_frame
	marks.append({"id": s["id"], "from": Engine.get_process_frames()})
	for i in count:
		var k := float(i) / count
		look = _on(s["looks"], k, true)
		p.angle = deg_to_rad(look[0])
		p.pitch = deg_to_rad(look[1])
		var to := _on(s["walk"], minf(1.0, k + 0.02))
		var way := Vector2(to[0] - p.pos.x, to[1] - p.pos.z)
		var f := p.forward()
		var pace := clampf(way.length() * 1.6, 0.0, 0.5)
		way = way.normalized() * pace
		b.view.lamps.dark = 1.0
		for d: Array in s.get("dark", []):
			if k > d[0] and k < d[1]:
				var edge := minf(k - d[0], d[1] - k) * count * DT
				b.view.lamps.dark = 0.05 if edge > 0.45 else (0.05 if fmod(edge * 11.0, 1.0) < 0.55 else 0.8)
		for j in cast.size():
			_act(cast[j], s["actors"][j], k)
		_step(DT, Vector2(way.dot(Vector2(-f.y, f.x)), way.dot(f)), false, s)
		g.air.follow(true, p.pos, 0.0, DT)
		await process_frame
	b.view.lamps.dark = 1.0
	marks[-1]["to"] = Engine.get_process_frames()


func _act(one: Beast, a: Dictionary, k: float) -> void:
	var at := Vector3.ZERO
	var face := 0.0
	if a.has("near"):
		one.visible = k >= a["from"]
		var f := p.forward()
		at = p.pos + Vector3(f.x, 0, f.y) * float(a["near"])
		face = (-f).angle()
	else:
		var path: Array = a["path"]
		one.visible = k >= path[0][0] and k <= path[-1][0] and k < float(a.get("gone", 9.0))
		var here := _on(path, k)
		at = Vector3(here[0], 0, here[1])
		at.y = b.level.floor_h[b.level.cell(at.x, at.z)]
		face = deg_to_rad(a["face"]) if a.has("face") else Vector2(path[-1][1] - path[0][1], path[-1][2] - path[0][2]).angle()
	if not one.visible:
		return
	one.position = at
	one.turn_to(face)
	one.on_layer(b.view.layer_of(b.level.cell(at.x, at.z)))
	var c := b.view.lamps.faint(b.level.region_at(at), b.view.time)
	one.tell(&"faint", Vector3(c.r, c.g, c.b) * b.view.lamps.dark)
	one.tell(&"glow", 1.0)
	one.act(a["act"], float(a["rate"]), DT)
