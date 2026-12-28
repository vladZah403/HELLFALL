extends SceneTree
## A bot plays the whole level by the same rules as the player: finds the cards,
## opens the doors, fights, heals and leaves. Shows that the level can be
## finished and where it hurts most.
## godot --headless --path . -s res://tools/check/play_check.gd -- --skill=1 [--level=1..6] [--seed=1]

var beat := 1.0 / 40.0  # seconds of a step
const LIMIT := 1500.0  # seconds of the game
const LIVES := 8

## The bot's plan for each level: what to walk to, in this order.
const PLANS := [
	["gun_shotgun", "key_red", "gun_rifle", "gun_lance", "wing", "key_blue", "dock_power", "armor_big", "wing2", "exit"],
	["gun_shotgun", "plan", "journal", "pass", "handle", "bridge", "lab_power", "key_red", "lift", "exit"],
	["gun_shotgun", "gun_rifle", "wing2", "wing", "key_blue", "gate", "shaft", "exit"],
	["wing", "wing2", "key_red", "crane", "boss", "exit"],
	["wing", "wing2", "key_red", "choir", "key_blue", "boss", "exit"],
	["power", "wing", "pumps", "blast", "key_red", "down", "deep", "exit"],
	["wing", "key_red", "pit", "key_blue", "boss", "exit"],
]
const WINGS := {"1wing": Vector3(106, 0, 21.5), "1wing2": Vector3(94, -2, 90.5), "2wing": Vector3(97.5, 0, 97.5), "2wing2": Vector3(6.0, 0, 101.5), "3wing": Vector3(107.5, 3, 14.5), "3wing2": Vector3(87.5, 3, 17.5), "4wing": Vector3(24.0, 1.5, 71.6), "4wing2": Vector3(11.0, 1.5, 93.6),
		"5wing": Vector3(61.7, 0, 13.4), "5wing2": Vector3(64.6, 0, 52.6), "6wing": Vector3(102.5, 0, 83.5), "7wing": Vector3(8, 0, 20.5)}  # the parts that lie beside the way; --short leaves them out
const SWITCHES := {"dock_power": Vector3(81.2, 0.5, 20.2), "bridge": Vector3(66.5, 4, 53.5), "lift": Vector3(90.5, 4, 26.5), "lab_power": Vector3(92.5, -4, 93.5), "gate": Vector3(48.5, 0, 92.5), "shaft": Vector3(163.5, 0, 14.6), "down": Vector3(129.5, -4, 28.5), "pumps": Vector3(87.5, 0, 90.4), "power": Vector3(4.6, 0, 92.5), "blast": Vector3(38.5, 0, 7.6), "crane": Vector3(158.2, -1, 26.5), "pit": Vector3(100.5, -3, 103.4), "choir": Vector3(101.5, -3, 66.4), "deep": Vector3(145.4, -5.2, 115.5)}
const LOOKS := {"bridge": 0.0, "gate": PI / 2, "pumps": PI / 2, "power": PI, "deep": 0.0, "crane": 0.0}  # the others are to the north
const PLACES := [  # [name, x0, z0, x1, z1, from what height on], the first that fits
	[["arrival", 0, 55, 17, 104], ["workshop", 65, 0, 92, 33], ["quarters", 92, 0, 120, 46], ["yard", 56, 82, 120, 120], ["last hall", 0, 70, 62, 120], ["store", 60, 33, 120, 82], ["red card", 0, 0, 17, 32], ["gallery", 17, 0, 60, 30], ["quay", 18, 30, 60, 70], ["start", 0, 0, 120, 120]],
	[["north", 0, 0, 76, 26, -9], ["office", 0, 26, 30, 47, 3], ["reception", 0, 26, 30, 47, -1], ["gallery", 30, 26, 67, 63, 3], ["cryo hall", 30, 26, 67, 63, -1], ["labs", 30, 63, 67, 118, -9], ["machines", 0, 55, 30, 86, -9], ["living rooms", 0, 86, 30, 118, -9], ["last hall, above", 66, 26, 112, 73, 3], ["last hall", 66, 26, 112, 73, -1], ["canals", 0, 26, 76, 63, -9], ["cold store", 76, 26, 102, 61, -9], ["cage", 76, 73, 112, 84, -9], ["generator", 66, 84, 112, 118, -9]],
	[["dig", 130, 43.5, 180, 84.5], ["headquarters", 130, 0, 180, 43.5], ["aid post", 130, 84.5, 180, 98], ["radio", 101, 0, 130, 30], ["camp", 73, 0, 101, 27], ["store", 71, 27, 97, 52], ["last field", 93, 30, 130, 98], ["ravine", 71, 75, 93, 98], ["pass", 71, 52, 98, 75], ["bunker", 26, 75, 71, 98], ["hut", 0, 0, 22, 30], ["ridge", 21, 0, 73, 30], ["landing field", 25, 30, 71, 75], ["start", 0, 0, 180, 98]],
	[["sinter", 0, 87.5, 38, 107], ["lake", 111, 44.5, 164, 86.5], ["moulds", 111, 0, 164, 44.5], ["chambers", 111, 86.5, 164, 107], ["warden", 36, 73, 112, 107], ["mill", 0, 51, 40.5, 107], ["armoury", 43, 51, 77, 74], ["shambles", 77, 56, 112, 75], ["cooling", 70, 0, 112, 56], ["casting", 25, 0, 70, 51], ["start", 0, 0, 112, 107]],
	[["bishop", 78.5, 0, 118, 60], ["sacristy", 68, 28, 78.5, 45], ["offering", 40, 75, 89.5, 112.5], ["choir", 89.5, 62, 118, 91.5], ["torturers", 89.5, 91.5, 118, 123], ["catacombs", 0, 75, 40, 123], ["processions", 40, 112.5, 89.5, 123], ["chapter house", 40, 0, 55.5, 30], ["penitents", 38, 47, 55.5, 61.5], ["cells", 0, 51.5, 25.5, 62], ["library", 55.5, 0, 74, 30.5], ["tower", 20, 0, 39.5, 30.5], ["crypt", 16, 56, 78, 77], ["chapel", 25, 47, 38, 56], ["refectory", 55, 47, 74, 56], ["nave", 26, 30, 68, 47.5], ["start", 0, 0, 102, 77]],
	[["face", 78, 0, 99, 21], ["old workings", 0, 0, 54, 36], ["old drifts", 54, 20, 99, 36.5], ["quarry", 99, 90, 149, 137], ["below", 116, 0, 149, 90], ["ward", 95, 76, 116, 90], ["pumps", 81, 75.5, 95, 97], ["settlement", 0, 80, 57, 112], ["generators", 57, 76.5, 81, 97], ["canteen", 47, 61, 67.5, 77], ["lake", 67.5, 36, 116, 76], ["sorting", 46.5, 38, 67.5, 61], ["start", 0, 0, 149, 137]],
	[["brood", 0, 0, 17.5, 24.5], ["road of bones", 55.5, 0, 106, 13.5], ["throne", 63, 13.5, 106, 64.5], ["between the gates", 54, 26, 63, 46], ["cliffs", 17, 0, 55.5, 22], ["field of fire", 63.5, 64.5, 106, 101], ["lever", 68, 101, 106, 115], ["pit", 17.5, 82, 62, 120], ["condemned", 42, 77, 63.5, 82], ["way back", 0, 76.5, 17.5, 105], ["ossuary", 7, 55, 57, 77], ["sea of fire", 12, 21, 54, 55], ["start", 0, 0, 120, 130]],
]
## What one usually has by then.
const GEAR := {"hp": 85.0, "armor": 30.0, "weapons": ["shotgun", "rifle", "lance"], "ammo": {"shells": 24, "bullets": 100, "cells": 30}, "current": "shotgun"}
## And what the bot itself brings to the last level (--gear prints it).
const GEAR3 := {"hp": 85.0, "armor": 10.0, "weapons": ["shotgun", "rifle", "lance", "launcher"], "ammo": {"shells": 14, "bullets": 180, "cells": 40, "grenades": 7}, "current": "shotgun"}


class BotFlow extends Flow:
	var keys: Array[String] = []

	func passes(a: int, b: int) -> bool:
		if super(a, b):
			return true
		if level.region[a] < 0 or level.region[b] < 0 or under(a, b):
			return false
		for c: int in [a, b]:
			if level.region[c] < 0:
				return false
			var m := level.regions[level.region[c]].mover
			if m and m.door and m.key != "" and not m.key in keys:
				return false
			if m and m.door and (m.secret or m.trap != ""):
				return false
		return _floor(b, 0) <= _floor(a, 1) + STEP

	func _floor(c: int, end: int) -> float:
		return _lifts[c][end] if _lifts.has(c) else level.floor_h[c]


## Levels that are in no list, --on=NAME: they are played like level 2.
const DRAFTS := {"lab_old": {"plan": ["wing", "wing2", "key_blue", "bridge", "key_red", "lift", "exit"], "switches": {"bridge": Vector3(46.5, 3, 13.2), "lift": Vector3(87.5, 1.5, 14.2)}, "looks": {},
		"places": [["machines below", 80, 88, 120, 120], ["nest", 0, 89, 32, 120], ["cold store", 32, 93, 60, 120], ["surgery", 59, 88, 80, 120], ["last hall", 68, 0, 120, 63], ["labs", 0, 64, 92, 120], ["exit", 92, 63, 120, 80], ["cryo hall", 25, 28, 69, 64], ["balcony", 26, 0, 68, 28], ["machines", 0, 0, 26, 34], ["start", 0, 0, 120, 120]]}}

var draft := {}
var switches: Dictionary = SWITCHES
var looks: Dictionary = LOOKS
var g: Variant
var no := 0
var boss_from := 0.0
var boss_to := 0.0
var b: Battle
var p: Player
var flow: BotFlow
var deaths: Array[String] = []
var taken := 0.0
var causes := {}  # in the fight with a boss: during which of its attacks, or the liquid one stood in
var rooms := {}  # where the health went
var _last_hp := 100.0
var _clock := 0.0  # over all lives
var _above := {}  # cells of medkits one can jump down from, but not get up to
var _kit := Vector3.INF  # the medkit it is on its way to
var _side := 1.0
var _side_for := 0.0
var _stuck := 0.0
var _nearest := 1 << 20  # steps to the goal, the best so far
var _no_gain := 0.0  # seconds without coming nearer
var _in_vain: Enemy = null
var _vain_hp := 0.0
var _vain_for := 0.0
var _leave := {}  # who is left alone, and until when
var _was := Vector3.ZERO
var _dodge := 0.0
var _foe: Enemy = null
var _detour := 0.0
var _look := 0.0  # where the switch is
var _enough := false  # time to go on
var _been := {}  # wings it has walked through
var _seen_for := 0.0  # it takes a moment to notice a monster


func _arg(key: String, or_else: int) -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return int(a.get_slice("=", 1))
	return or_else


## What somebody has built in the workshop who found so much scrap: a step here, a step there.
func _tuned(scrap: int) -> Dictionary:
	var out := {}
	var prices: Array = Config.shop()["prices"]
	for n in prices.size():
		for kind: String in ["damage", "hurry", "store", "cools", "blast", "reach", "spread", "crit"]:
			for id: String in ["shotgun", "rifle", "lance", "pistol", "launcher", "burner"]:
				if kind in Config.shop()["weapons"][id] and scrap >= int(prices[n]):
					scrap -= int(prices[n])
					out[id] = out.get(id, {})
					out[id][kind] = n + 1
	return out


func _initialize() -> void:
	var skill := _arg("skill", 1)
	seed(_arg("seed", 1))
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	no = _arg("level", 1) - 1
	await process_frame  # _ready has set the files by now
	g.files = "user://bot%d_%d_%d_" % [no, skill, _arg("seed", 1)]
	g.playing = false
	g.menu.values["skill"] = float(skill)
	g.level_no = no
	g.carry = ([{}, GEAR, GEAR3, GEAR3, GEAR3, GEAR3, GEAR3][no] as Dictionary).duplicate(true)
	if not OS.get_cmdline_user_args().has("--untuned"):
		g.carry["tuned"] = _tuned(300 * no)
	if _arg("plus", 0) > 0:
		g.carry = GEAR3.merged({"plus": _arg("plus", 0), "tuned": _tuned(300 * no + 1500)}, true)
	_draft()
	g.begin()
	_take_over()
	if _arg("duels", 0) > 0:
		_duels(_arg("duels", 0), skill)
		return
	var step := 0
	var plan: Array = draft.get("plan", PLANS[no])
	while step < plan.size() and _clock < LIMIT and deaths.size() < LIVES and not b.finished:
		_clock += beat
		if not p.alive:  # like a player: the level again, or on from its checkpoint
			g._go_on()
			_take_over()
			step = 0
		var goal := _goal(plan[step])
		if goal == Vector3.INF:
			step += 1
			continue
		_look = looks.get(plan[step], -PI / 2)
		_play(goal, switches.has(plan[step]))
		if OS.get_cmdline_user_args().has("--trace") and int(b.time / 5.0) != int((b.time - beat) / 5.0):
			print("%3d s, real %d ms: to %s at %s, hp %.0f, foe %s, way %s" % [b.time, Time.get_ticks_msec(), plan[step], p.pos, p.hp, _foe.id if _foe else "-", flow.way(p.pos)])
	var ok := b.finished
	print("play_check %d %s: %s in %d:%02d, killed %d of %d, scrap %d, deaths %d %s, health lost %d, by place %s%s" % [no + 1, Battle.SKILLS[skill],
			"OK" if ok else "FAILED at " + str(plan[mini(step, plan.size() - 1)]), int(b.time) / 60, int(b.time) % 60,
			b.kills, b.enemies.size(), b.gained, deaths.size(), deaths, taken, rooms, ", boss in %d s, hurt by %s" % [int(boss_to - boss_from), causes] if b.boss else ""])
	if ok and OS.get_cmdline_user_args().has("--gear"):
		print("  takes along %s" % [b.pack()])
	if not ok:
		print("  stands at %s, hp %.0f, way %s, in hand %s %s" % [p.pos, p.hp, flow.way(p.pos), b.arsenal.current.id, b.arsenal.ammo])
	for e in b.enemies:
		if e.alive():
			print("  left: %s at %s, hp %.0f, state %d, seen %s, steps %d" % [e.id, e.position, e.hp, e.state,
					b.level.sees(p.eye(), e.chest()), b.flow.steps_from(e.position)])
	quit(0 if ok else 1)


## Where to go for this point of the plan; INF when it is done.
func _goal(what: String) -> Vector3:
	if what == "exit":
		for r in b.level.regions:
			if b.level.legend[r.kind].has("exit"):
				var c := r.cells[0]
				return Vector3(c % b.level.w + 0.5, b.level.floor_h[c], c / b.level.w + 0.5)
	if what == "boss":
		if not b.boss.alive():
			return Vector3.INF
		boss_to = b.time
		return b.boss.position
	if what.begins_with("wing"):
		var spot: Vector3 = WINGS["%d%s" % [no + 1, what]]
		if p.pos.distance_to(spot) < 1.6:
			_been[what] = true
		return Vector3.INF if _been.has(what) or OS.get_cmdline_user_args().has("--short") else spot
	if switches.has(what):
		return Vector3.INF if what in b.level.pressed else switches[what]
	if what.begins_with("gun_") and b.arsenal.has(what.trim_prefix("gun_")):
		return Vector3.INF  # with full pockets it could never take it
	for i in b.pickups:
		if i.id == what:
			return i.position
	return Vector3.INF


func _medkit() -> Vector3:
	var best := Vector3.INF
	var near := 24.0
	for i in b.pickups:  # right over it or under it: that one lies on the other storey
		if absf(i.position.y - p.pos.y) > 1.5 and Vector2(i.position.x - p.pos.x, i.position.z - p.pos.z).length() < 1.2:
			_above[b.level.cell(i.position.x, i.position.z)] = true
	for i in b.pickups:  # it does not change its mind: between two of them it would go to and fro for ever
		if i.position == _kit and i.data.has("hp") and not _above.has(b.level.cell(_kit.x, _kit.z)):
			return _kit
	for i in b.pickups:
		if i.data.has("hp") and not _above.has(b.level.cell(i.position.x, i.position.z)) and flow.steps_from(i.position) < Flow.FAR and i.position.distance_to(p.pos) < near:
			near = i.position.distance_to(p.pos)
			best = i.position
	_kit = best
	return best


var _tried := {}  # seconds it went after each thing


func _play(goal: Vector3, press := false) -> void:
	flow.keys = b.arsenal.keys
	if b.boss and b.boss.state == Enemy.SLEEP:
		boss_from = b.time
	if p.hp < 45.0:
		var m := _medkit()
		goal = m if m != Vector3.INF else goal
	elif not _foe:
		for i in b.pickups:  # what lies near the way
			if i.data.has("ammo") and float(_tried.get(i.get_instance_id(), 0.0)) < 12.0 and i.position.distance_to(p.pos) < 7.0 and flow.steps_from(i.position) < Flow.FAR \
					and int(b.arsenal.ammo[i.data["ammo"]]) < b.arsenal.most(i.data["ammo"]) and not _enough and b.level.sees(p.eye(), i.position + Vector3(0, 0.4, 0)):
				goal = i.position
				_detour += beat
				_tried[i.get_instance_id()] = float(_tried.get(i.get_instance_id(), 0.0)) + beat  # not for ever
				_enough = _detour > 4.0
				break
	_detour = maxf(0.0, _detour - beat * 0.3)
	_enough = _enough and _detour > 0.5
	flow.update(goal, beat)
	var foe := _visible_foe()
	if foe:  # it fires and fires and nothing comes of it: something stands between them, so it goes on its way
		if foe != _in_vain or foe.hp != _vain_hp:
			_in_vain = foe
			_vain_hp = foe.hp
			_vain_for = 0.0
		_vain_for += beat
		if _vain_for > 12.0:
			_leave[foe.get_instance_id()] = b.time + 8.0
			_in_vain = null
			foe = null
	_seen_for = _seen_for + beat if foe and foe == _foe else 0.0
	_foe = foe
	var go := Vector2.ZERO
	var fire := false
	var look := p.angle
	_side_for -= beat
	if _side_for <= 0.0:
		_side_for = randf_range(0.5, 1.3)
		_side = -_side
	var way := flow.way(p.pos)
	var there := b.level.cell(goal.x, goal.z)
	if p.hp < 45.0 and flow._from == there and flow.steps_from(p.pos) == Flow.FAR:
		_above[there] = true
	var dir: Vector2 = way.get("dir", Vector2(goal.x - p.pos.x, goal.z - p.pos.z).normalized())
	if foe:
		var to := Vector2(foe.position.x - p.pos.x, foe.position.z - p.pos.z)
		look = to.angle() + (sin(b.time * 2.3) + sin(b.time * 5.1)) * 0.06  # an unsteady hand
		var ahead := to.normalized()
		var far := to.length()
		for s: Array in b._bolts:  # steps out of the way of what flies at it
			var d := Vector2(p.pos.x - s[0].position.x, p.pos.z - s[0].position.z)
			var v := Vector2(s[1].x, s[1].z).normalized()
			if d.length() < 6.0 and d.dot(v) > 0.0 and absf(d.cross(v)) < 0.9:
				_side = 1.0 if Vector2(-ahead.y, ahead.x).dot(d - v * d.dot(v)) > 0.0 else -1.0
				_side_for = 0.25
				break
		if foe is Boss and (foe as Boss)._attack == "gaze" and foe.state == Enemy.STRIKE:  # it runs before the ray, not through it
			var behind := angle_difference((foe as Boss)._gaze, (-to).angle())
			if absf(behind) > 0.02:
				_side = -signf(behind)
			_side_for = 0.3
		go = Vector2(-ahead.y, ahead.x) * _side + ahead * (-1.0 if far < (8.0 if foe is Boss else 4.5) else (0.5 if far > 12.0 else 0.0))
		if _falls(go):
			go = dir * 0.5
		fire = _seen_for > 0.35 and absf(angle_difference(p.angle, to.angle())) < 0.14
		_choose(far)
	else:
		look = dir.angle()
		go = dir
		if way.has("next"):
			var m := b.level.regions[b.level.region[way["next"]]].mover
			if m and m.door and m.pos < m.far - 0.3:
				if m.state != Level.Mover.GOING and absf(angle_difference(p.angle, look)) < 0.2:
					b.use()
				go = Vector2.ZERO
			elif m and not m.door and m.pos > p.pos.y + Player.STEP:  # the lift is up: call it
				if m.state == Level.Mover.REST and absf(angle_difference(p.angle, look)) < 0.2:
					b.use()
				go = dir * 0.2
	var ahead_of := p.pos + Vector3(go.x, 0, go.y).normalized() * 1.1  # it waits before plates that glow
	var warm := fmod(b.time, Level.HEAT)
	if warm > 10.5 and warm < 20.0 and not b.level.def_at(p.pos).has("heat") and b.level.def_at(ahead_of).has("heat"):
		go = Vector2.ZERO
	if press and not foe and Vector2(goal.x - p.pos.x, goal.z - p.pos.z).length() < 0.9 and absf(goal.y - p.pos.y) < 0.6:
		look = _look
		go = Vector2(goal.x - p.pos.x, goal.z - p.pos.z)
		if absf(angle_difference(p.angle, look)) < 0.1:
			b.use()
	_stuck += beat
	if _stuck > 1.0:
		if not foe and p.pos.distance_to(_was) < 0.3:
			_dodge = 0.5
			var lift := b.level.region_at(p.pos)
			if lift and lift.mover and not lift.mover.door:
				b.use()  # it came back down with us
				_dodge = 0.0
		_stuck = 0.0
		_was = p.pos
	var left: int = flow.steps_from(p.pos)
	if foe or left < _nearest or left > _nearest + 25:  # it fights, comes nearer or goes somewhere else
		_nearest = left
		_no_gain = 0.0
	_no_gain += beat
	if _no_gain > 6.0 and left > 2:  # a wall of sacks it knows nothing of: well to one side, and long enough
		_no_gain = 0.0
		_side_for = 1.6
		_side = -1.0 if randf() < 0.5 else 1.0
		_dodge = randf_range(0.8, 1.6)
	if _dodge > 0.0:  # something is in the way: shoot it and step aside
		_dodge -= beat
		go = Vector2(-dir.y, dir.x) * _side - dir * 0.3
		fire = fire or _dodge > 0.4
	if p.on_floor and way.has("next") and not foe and b.level.behind_rails(p.pos, p.pos + Vector3(dir.x, 0, dir.y)) != p.pos + Vector3(dir.x, 0, dir.y) and b.level.floor_h[way["next"]] < p.pos.y - Level.DEEP:
		p.jump()  # over the railing
	var turn := _turn_to(look)
	var f := p.forward()
	go = go.limit_length(1.0)
	g.tick(beat, Vector2(go.dot(Vector2(-f.y, f.x)), go.dot(f)), turn, fire)
	if p.hp < _last_hp:
		taken += _last_hp - p.hp
		if b.boss and b.boss.awake():  # what of the last fight hurts
			var why: String = "liquid" if b.level.def_at(p.pos).has("hurt") else (b.boss as Boss)._attack
			causes[why] = int(causes.get(why, 0)) + int(_last_hp - p.hp)
		var at := _place()
		rooms[at] = int(rooms.get(at, 0)) + int(_last_hp - p.hp)
	_last_hp = p.hp
	if not p.alive:
		deaths.append(_place())


func _draft() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--on="):
			g.ground = "res://data/levels/%s.json" % a.get_slice("=", 1)
			draft = DRAFTS[a.get_slice("=", 1)]
			switches = draft["switches"]
			looks = draft["looks"]


func _turn_to(look: float) -> float:
	return clampf(angle_difference(p.angle, look), -4.0 * beat, 4.0 * beat)


## Only the warden, many times, as after its checkpoint: how often the bot wins.
func _duels(n: int, skill: int) -> void:
	b.arsenal.keys.append("red")
	p.armor += 50.0  # it lies in the armoury, right before the cage
	p.pos = Vector3(37.0, -6.5, 42.4)
	g.tick(beat, Vector2.ZERO, 0.0, false)
	var won := 0
	var times := []
	var left := []
	for i in n:
		g.begin()
		_take_over()
		_clock = 0.0
		while b.boss.alive() and p.alive and _clock < 100.0:
			_clock += beat
			_play(b.boss.position)
		won += 0 if b.boss.alive() else 1
		times.append(int(_clock))
		left.append(int(100.0 * maxf(b.boss.hp, 0.0) / b.boss.full))
		print("duels %s: won %d of %d, seconds %s, warden had left %s %%" % [Battle.SKILLS[skill], won, i + 1, times, left])
	quit()


func _take_over() -> void:
	b = g.battle
	p = b.player
	flow = BotFlow.new(b.level)
	flow._look_at_ways()
	_last_hp = p.hp
	_foe = null
	_above = {}
	_leave = {}
	_in_vain = null
	_kit = Vector3.INF


func _place() -> String:
	for r: Array in draft.get("places", PLACES[no]):
		if p.pos.x >= r[1] and p.pos.z >= r[2] and p.pos.x < r[3] and p.pos.z < r[4] and p.pos.y >= (r[5] if r.size() > 5 and r[5] > -9 else -99):
			return r[0]
	return "?"


func _falls(go: Vector2) -> bool:
	var at := p.pos + Vector3(go.x, 0, go.y).normalized() * 0.9
	var r := b.level.region_at(at)
	if b.level.def_at(at).has("hurt") and not b.level.def_at(p.pos).has("hurt"):
		return true  # nobody steps into fire of their own will
	return r == null or b.level.floor_h[b.level.cell_at(at)] < p.pos.y - 0.7


func _visible_foe() -> Enemy:
	var best: Enemy = null
	var near := 34.0
	for e in b.enemies:
		var far := e.position.distance_to(p.pos) + (6.0 if e is Boss else 0.0)  # helpers first
		if e.alive() and far < near and b.time > float(_leave.get(e.get_instance_id(), -1.0)) and b.level.sees(p.eye(), e.chest()):
			near = far
			best = e
	return best


func _choose(far: float) -> void:
	var a := b.arsenal
	if a.has("launcher") and a.ammo["grenades"] > 0 and far > 5.0 and far < 14.0 and _foe.id == "brute":
		a.select("launcher")  # for the big ones, not too close
		return
	for id: String in (["shotgun", "lance", "rifle", "pistol"] if far < 8.0 else ["rifle", "lance", "shotgun", "pistol"]):
		for w in a.weapons:
			if w.id == id and (w.ammo == "" or a.left(w) >= w.cost):
				a.select(id)
				return
