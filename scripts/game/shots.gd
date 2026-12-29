class_name Shots
extends RefCounted
## Takes pictures of the game for a look at it without playing:
## godot --path . -- --shots=DIR [--level=1..4 or --arena] [--touch] [--gun=rifle] [--size=1920x1080]
## --gun: only this weapon, at rest and in every moment of a shot (with --view=hall there, with --brief only its flash, with
## --arms=old as the hud drew it before Arms); --size: larger than the desktop lets a window be;
## --view=hall,gallery: only these places (or any other: x;z;degrees, and a fourth number: so many degrees down),
## with the milliseconds that a picture takes; with --fight in a fight,
## with --blow=hunter [--far=3] a blow in four pictures and a hit,
## with --things=medkit,barrel [--far=4 --apart=1.3 --broken] they lie before the player, with --saw=hunter the cutter goes through one that is nearly dead,
## with --improved or --part=2 every weapon has this part on it, with --line=warden,hunter:wind [--far=6] these monsters stand there side by side; one rests, or does what is
## told after its name: wind, strike, pain, dead, dead2, hurt, cut, side, back, hid, dazed; hunter+steel is an elite one.

const VIEWS := {
	"dock": {"start": [3.0, 49.4, 0.0], "quay": [19.0, 49.6, 0.0], "quay2": [20.0, 32.6, 40.0], "quay3": [58.6, 67.6, -140.0], "gallery": [20.0, 25.6, 4.0], "over": [40.0, 28.8, 80.0], "alarm": [15.6, 28.0, -140.0],
		"red_door": [50.0, 49.6, 0.0], "store": [68.0, 49.0, 0.0], "store2": [97.6, 64.0, -140.0], "store3": [82.0, 45.0, 60.0], "cold_room": [91.4, 66.4, 90.0], "last": [26.0, 79.0, 40.0], "last2": [53.0, 93.6, -140.0],
		"yard": [57.8, 93.6, 0.0], "yard2": [95.6, 85.6, 145.0], "workshop": [78.0, 27.0, -90.0], "workshop2": [67.0, 11.6, 30.0], "quarters": [97.0, 20.6, 0.0], "secret": [6.0, 43.4, -90.0]},
	"lab": {"start": [5.0, 36.5, 0.0], "cryo": [31.6, 34.0, 40.0], "gallery": [63.6, 60.6, -140.0], "labs": [31.0, 76.6, -30.0], "machines": [21.6, 82.6, -130.0], "north": [30.0, 23.5, 0.0], "ward": [33.0, 14.4, 30.0], "south": [63.6, 93.5, 0.0],
		"capsule": [62.1, 97.6, 90.0], "living": [17.0, 97.6, 45.0], "generator": [92.0, 97.0, 0.0], "red_hall": [77.6, 44.6, 20.0], "red_hall2": [104.6, 70.6, -130.0], "cage": [90.5, 74.8, 90.0], "injector": [99.0, 81.0, -20.0]},
	"plateau": {"start": [4.2, 53.6, 0.0], "gully": [17.0, 54.6, 0.0], "field": [27.0, 48.4, 10.0], "pad": [55.0, 41.0, 140.0], "trench": [31.0, 53.6, 90.0], "lander": [54.6, 63.4, 0.0], "ridge": [44.0, 28.6, 80.0], "hut": [19.6, 21.6, 210.0],
		"camp": [75.6, 18.6, -10.0], "radio": [102.8, 15.0, 0.0], "store": [73.4, 50.0, -40.0], "bunker": [46.8, 77.0, 80.0], "pass": [73.0, 64.0, 0.0], "ravine": [83.0, 77.6, 90.0], "stream": [100.0, 58.0, 0.0], "stream2": [118.0, 80.0, -120.0], "shaft": [115.0, 60.0, -30.0]},
	"cathedral": {"start": [4.8, 39.0, 0.0], "font": [14.5, 43.6, 90.0], "nave": [27.6, 39.0, 0.0], "nave2": [66.6, 32.6, 150.0], "altar": [56.4, 39.0, 0.0], "tower": [36.8, 22.0, -130.0], "card": [32.0, 10.8, 90.0], "library": [61.6, 28.8, -90.0], "crypt": [28.0, 63.4, 40.0], "sanctuary": [80.0, 39.0, 0.0]},
	"mine": {"start": [4.6, 56.0, 0.0], "field": [22.8, 56.0, 0.0], "drift": [47.6, 56.0, 0.0], "lake": [68.8, 56.0, 0.0], "lake2": [106.6, 64.6, -140.0], "pumps": [88.0, 76.4, 90.0], "face": [83.0, 20.4, -90.0], "ice_hall": [117.8, 56.0, 0.0]},
	"hell": {"start": [4.4, 39.0, 0.0], "sea": [12.8, 39.0, 0.0], "sea2": [52.4, 31.6, 160.0], "cliffs": [29.0, 16.0, -60.0], "ossuary": [29.0, 62.6, 90.0], "gates": [56.0, 39.0, 0.0], "throne": [65.4, 39.0, 0.0], "throne2": [98.0, 55.6, -135.0]},
	"arena": {"start": [21.0, 24.6, -90.0], "wide": [34.0, 30.0, -135.0], "ledge": [8.0, 7.4, 45.0], "gate": [12.0, 24.0, 180.0]},
	"forge": {"start": [4.4, 34.9, 0.0], "foundry": [27.0, 25.6, 20.0], "foundry2": [68.6, 48.0, -140.0], "plates": [47.0, 38.6, -35.0], "changing": [14.4, 17.0, -140.0], "smithy": [21.0, 19.6, 80.0], "mill": [32.4, 72.0, 170.0], "mill2": [25.0, 77.6, 90.0], "cooling": [83.0, 37.0, -40.0], "ring": [98.4, 39.4, -140.0],
		"card": [97.6, 32.0, 180.0], "armory": [62.9, 57.6, 60.0], "shambles": [79.4, 62.8, 5.0], "arena": [62.8, 74.6, 90.0], "arena2": [44.6, 98.4, -30.0]},
}

var g: Variant
var dir := ""


func take(game: Variant, to: String) -> void:
	g = game
	dir = to
	g.playing = false
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--size="):  # beside the desktop, so it is in nobody's way
			var wanted := a.trim_prefix("--size=").split("x")
			g.get_window().borderless = true
			g.get_window().size = Vector2i(int(wanted[0]), int(wanted[1]))
			g.get_window().position = Vector2i(DisplayServer.screen_get_size().x - 2, 0)
	for i in 4:
		await g.get_tree().process_frame
	var id: String = g.ARENA if g.arena else g.LEVELS[g.level_no]
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--gun="):
			g.menu.close()
			g.hud.visible = true
			_arm()
			for w in a.trim_prefix("--gun=").split(","):
				await _gun(w, VIEWS[id][_option("--view=", VIEWS[id].keys()[1])], OS.get_cmdline_user_args().has("--brief"))
			g.get_tree().quit()
			return
	if _option("--entry=", "") != "":  # --entry=2,5,8: how the level begins, at these seconds
		g.menu.close()
		g.hud.visible = true
		g.arms.visible = false
		g.hud.scene = true
		var e := Entry.of(id, g.battle.player)
		var now := 0.0
		for when in _option("--entry=", "").split(","):
			while now < float(when):
				now += 1.0 / 40.0
				e.tick(1.0 / 40.0)
				_run(1)
				g.voices.tick(1.0 / 40.0, false)
			g.hud.words = g.voices.words()
			g.hud.queue_redraw()
			await _shot("entry_" + when)
		g.get_tree().quit()
		return
	if _option("--end=", "") != "":  # --end=3,6,12: the last scene, at these seconds
		await _end(_option("--end=", "").split(","))
		g.get_tree().quit()
		return
	if _option("--dose=", "") != "":  # --dose=3,6,12: the syringe in the cage, at these seconds
		await _dose(_option("--dose=", "").split(","))
		g.get_tree().quit()
		return
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--view="):
			g.menu.close()
			g.hud.visible = true
			_arm()
			g.battle.arsenal.select_slot(2)
			_run(230)  # the title of the level has gone, nobody has seen the player yet
			for name in a.trim_prefix("--view=").split(","):
				var v: Array = Array(name.split_floats(";")) if ";" in name else VIEWS[id][name]
				_stand(v[0], v[1], v[2])
				g.battle.player.pitch = -deg_to_rad(v[3]) if v.size() > 3 else 0.0
				if v.size() > 4:  # on the second floor
					g.battle.player.pos.y = g.battle.level.floor_h[g.battle.level.cell(v[0], v[1]) + g.battle.level.deck]
				if ";" in name:
					name = name.replace(";", "_")
				if OS.get_cmdline_user_args().has("--night"):  # as after the blue card, without the current
					if not "blue" in g.battle.arsenal.keys:
						g.battle.arsenal.keys.append("blue")
					if not "bridge" in g.battle.level.pressed:  # in the laboratories it goes with the bridge
						g.battle.level.press("bridge")
					g.torch.on = OS.get_cmdline_user_args().has("--torch")
					_run(90)
				_run(3)
				_calm()
				await _shot(name)
				var line := _option("--line=", "")
				if _option("--blow=", "") != "":
					await _blow(name, _option("--blow=", ""), float(_option("--far=", "3")))
				elif OS.get_cmdline_user_args().has("--blood"):
					await _bloody(name)
				elif OS.get_cmdline_user_args().has("--bench"):
					for gun: String in ["rifle", "lance", "launcher", "burner"]:
						g.battle.arsenal.take_weapon(gun)
					g.battle.arsenal.scrap = 640
					g.battle.arsenal.parts = 1
					g.bench.open(g.battle)
					g.bench._gun = int(_option("--of=", "1"))
					g.bench.build("damage")
					g.bench.build("damage")
					g.bench.build("spread")
					g.bench._at = 1
					g.bench._spin = float(_option("--spin=", "0.5"))
					await _shot(name + "_bench")
					g.battle.arsenal.parts = 0
					g.battle.arsenal.scrap = 345
					g.bench._at = g.bench.rows().size() - 1
					g.bench._said = ""
					g.bench.queue_redraw()
					await _shot(name + "_bench_part")
					for n in g.bench.gun().up.size():
						g.battle.arsenal.scrap = 640
						g.bench.build("part%d" % (n + 1))
						g.bench._at = g.bench.rows().size() - g.bench.gun().up.size() + n
						g.bench.queue_redraw()
						await _shot(name + "_bench_part%d" % (n + 1))
					g.bench.visible = false
				elif OS.get_cmdline_user_args().has("--shop"):
					g.battle.money = 185
					g.shop.open(g.battle)
					g.shop._at = 3
					await _shot(name + "_shop")
					g.shop.visible = false
				elif _option("--talk=", "") != "":  # --talk=di_dock_card,tape_18 [--at=4]: the words, then the page of the tapes
					for told in _option("--talk=", "").split(","):
						g.voices._begin(told)
						g.voices._t = float(_option("--at=", "4"))
						g.hud.words = g.voices.words()
						g.hud.queue_redraw()
						await _shot("talk_" + told)
						g.voices.hush()
					g.menu.tapes = ["tape_18", "tape_25", "tape_27"]
					g.stop()
					await _shot("pause")
					g.menu.open("tapes")
					g.menu.show_words(["", "Руда не бывает тёплой."])
					await _shot("tapes")
					g.menu.open("pause_options")
					await _shot("options")
				elif OS.get_cmdline_user_args().has("--panel"):
					var t := Tester.new()
					g.add_child(t)
					t.on["god"] = true
					t.open(g.battle, 1)
					t._said = "УБРАНО ВРАГОВ: 12"
					await _shot(name + "_panel")
					t.queue_free()
				elif OS.get_cmdline_user_args().has("--feats"):
					for what: Array in [["kills", 412], ["kill_warden", 1], ["heads", 37], ["streak", 7], ["secrets", 12], ["saws", 9], ["elites", 6], ["kill_sniper", 4], ["seconds", 9250], ["levels", 5], ["deaths", 21]]:
						g.feats.counts[what[0]] = what[1]
					g.hud._praise.clear()
					g.hud.praise("НЕУДЕРЖИМЫЙ", "Серия из 6 убийств")
					g.hud._praise[0][2] = 2.0
					g.hud.queue_redraw()
					await _shot(name + "_praise")
					g.feats_page.open(g.feats)
					await _shot(name + "_feats")
					g.feats_page._numbers = true
					g.feats_page.queue_redraw()
					await _shot(name + "_numbers")
					g.feats_page.visible = false
				elif OS.get_cmdline_user_args().has("--echo"):  # by each stage of the poisoning
					g.battle.player.cyrite.open = true
					for much in [10.0, 45.0, 80.0]:
						g.battle.player.cyrite.amount = much
						g.battle.player.cyrite.echo = 0.0
						g.battle.player.cyrite._rested = 0.0
						g.hud.queue_redraw()
						await g.get_tree().process_frame
						await _shot(name + "_cyrite%d" % much)
						g.battle.call_echo()
						_run(20)
						_calm()
						await _shot(name + "_echo%d" % much)
				elif OS.get_cmdline_user_args().has("--tricks"):
					await _trick(name)
				elif OS.get_cmdline_user_args().has("--climb"):  # a spider on its way over the wall and the ceiling
					for e: Enemy in g.battle.enemies:
						e.lurks = ""
						e.position.y = -90.0
					var spot: Vector3 = g.battle.player.pos
					var goes: Climber = g.battle.add_enemy("crawler", g.battle.free_spot(spot, 5.0, 7.0), 0.0)
					goes._tired = 0.0
					goes.wake()
					var shown := 0
					for i in 900:
						g.battle.player.powers["shield"] = 9.0
						_run(1)
						g.battle.player.angle = Vector2(goes.position.x - spot.x, goes.position.z - spot.z).angle()
						g.battle.player.pitch = clampf(atan2(goes.position.y - 1.4, Vector2(goes.position.x - spot.x, goes.position.z - spot.z).length()), -0.6, 1.1)
						if goes.climbing() and i % 24 == 0 and shown < 5:
							shown += 1
							await _shot(name + "_c%d" % shown)
						if goes.climbing() and shown == 5:
							goes.hit(1.0)
							shown = 6
							_run(48)
							g.battle.player.angle = Vector2(goes.position.x - spot.x, goes.position.z - spot.z).angle()
							g.battle.player.pitch = -0.35
							_run(2)
							await _shot(name + "_c6")
							break
				elif _option("--lurk=", "") != "":  # who lurks: before and after he comes; "v", "r" or "d"
					var nth := int(_option("--nth=", "0"))
					var one: Enemy = g.battle.enemies.filter(func(e: Enemy) -> bool: return e.lurks == _option("--lurk=", ""))[nth]
					var who: Player = g.battle.player
					who.pos = g.battle.free_spot(Vector3(one.position.x, g.battle.level.floor_h[g.battle.level.cell(one.position.x, one.position.z)], one.position.z), 4.0, 5.4)
					who.angle = Vector2(one.position.x - who.pos.x, one.position.z - who.pos.z).angle()
					who.pitch = 0.35 if one.lurks in ["v", "c"] else -0.15
					await _shot(name + "_1")
					for i in 3:
						_run([24, 20, 26][i] if one.def.has("attacks") or i > 0 else 14)
						await _shot(name + "_%d" % (i + 2))
				elif OS.get_cmdline_user_args().has("--end"):  # what a new player is told, an ambush, the map, the end of the level
					for i in [0, 3]:
						g.hud._message_for = 0.0
						g.hud.lesson = Lessons.ALL[i].map(Lessons.keyed)
						g.hud.queue_redraw()
						await _shot(name + "_lesson%d" % i)
					g.hud.lesson = []
					var trap: Ambushes = g.battle.ambushes
					if not trap.list.is_empty():
						var n := int(_option("--ambush=", "0"))
						var box: Array = trap.list[n]["box"]
						var near: Array = trap.list[n]["near"]
						var p: Player = g.battle.player
						p.pos = Vector3((box[0] + box[2]) / 2.0, p.pos.y, (box[1] + box[3]) / 2.0)
						p.pos.y = g.battle.level.floor_h[g.battle.level.cell_at(p.pos)]
						p.angle = Vector2(near[0] - p.pos.x, near[1] - p.pos.z).angle()
						trap._spring(n)
						_run(100)
						await _shot(name + "_ambush")
					g.map.deeds = Challenges.of(g.LEVELS[g.level_no]).map(func(one: Array) -> Array: return [one, str(one[0]) == "secrets"])
					g.map.open(g.battle, g.hud.k)
					await _shot(name + "_map")
					g.map.visible = false
					g.battle.tally = {"heads": 14, "saws": 3, "taken": 212}
					g.battle.kills = 41
					g.battle.time = 402.0
					g.battle.best_streak = 5
					g.battle.finished = true
					_run(4)
					await _shot(name + "_end")
				elif _option("--scenes=", "") != "":
					for tale in _option("--scenes=", "").split(","):  # rides and pages of the story
						if Story.has_scene(tale):
							g.story.open_scene(tale)
						else:
							g.story.open_log(tale)
						for when in _option("--at=", "9").split(","):
							g.story._t = float(when)
							g.playing = true  # else nobody speaks
							for i in 3:
								await g.get_tree().process_frame
								g.voices._t = float(when) - Story.BEFORE
							await _shot(tale + ("_" + when if "," in _option("--at=", "9") else ""))
						g.story.visible = false
				elif _option("--things=", "") != "":
					await _things(name, _option("--things=", "").split(","))
				elif _option("--saw=", "") != "":
					await _cut(name, _option("--saw=", ""))
				elif line != "":
					await _line(name, line.split(","), float(_option("--far=", "6")))
				elif OS.get_cmdline_user_args().has("--blast"):  # sparks and grit: an explosion 5 m ahead, three moments of it
					var look: Vector3 = -g.camera.global_basis.z
					g.battle._blast(g.battle.player.pos + Vector3(look.x * 5.0, 0.8, look.z * 5.0), 1.0, 2.5)
					for i in 3:
						for k in [6, 12, 5][i]:
							_run(1)
							await g.get_tree().process_frame
						await _shot("%s_blast%d" % [name, i])
				elif OS.get_cmdline_user_args().has("--fight"):
					await _fight(name)
				else:
					await _measure(name)
			g.get_tree().quit()
			return
	if id == "dock":
		await _menus()
	g.menu.close()
	g.hud.visible = true
	_arm()
	await _views(VIEWS[id])
	await _looks(VIEWS[id].values()[1])
	match id:
		"dock":
			await _dock()
		"lab":
			await _lab()
		"forge":
			await _forge()
		"plateau":
			await _plateau()
		"arena":
			await _arena()
	g.battle.finished = true
	_run(70)
	await _shot("finish")
	g.get_tree().quit()


func _dose(seconds: PackedStringArray) -> void:
	g.menu.close()
	g.hud.visible = true
	_run(230)
	var level: Level = g.battle.level
	for c in level.w * level.h:
		if level.def_at(Vector3(level.mid(c).x, 0, level.mid(c).y)).has("exit"):
			_stand(level.mid(c).x, level.mid(c).y, 0.0)
			break
	_calm()
	g.set_process(false)  # it would show the gun again
	g.arms.visible = false
	g.hud.scene = true
	if level.legend.any(func(l: Dictionary) -> bool: return l.has("wound")):
		await _wound(seconds)
		return
	var d := Dose.begin(g.battle)
	var now := 0.0
	for when in seconds:
		while now < float(when):
			now += 1.0 / 40.0
			d.tick(1.0 / 40.0)
		g.hud.words = d.words()
		g.hud.blue = d.blue
		g.hud.queue_redraw()
		g._place_camera()
		await g.get_tree().process_frame
		await _shot("dose_" + when)


## The end of the game at these seconds, X;Z;DEGREES where he stands when the last one has fallen.
func _end(seconds: PackedStringArray) -> void:
	g.menu.close()
	g.hud.visible = true
	_run(20)
	var on := _option("--from=", "88.5;46.5;-70").split(";")
	_stand(float(on[0]), float(on[1]), float(on[2]))
	g.battle.boss.hit(99999.0)
	_run(200)
	_stand(float(on[0]), float(on[1]), float(on[2]))
	g.set_process(false)
	g.arms.visible = false
	g.hud.scene = true
	var f := Finale.close(g.battle)
	print("he kneels at %s, looks %.0f, %.1f metres away; the other comes from %.1f, %.2f a second, there at %.1f" % [f._at, rad_to_deg(f._yaw), f._at.distance_to(f._start), f._far, f._pace, f._there])
	print("he comes %.1f, speaks %.1f ... %.1f, strikes %.1f, falls %.1f, end %.1f" % [Finale.COMES, Finale.HAILS, f._second, f._strike, f._falls_at, f._end])
	var now := 0.0
	g._place_camera()
	f.place(g.camera)
	for when in seconds:
		while now < float(when):
			now += 1.0 / 40.0
			f.tick(1.0 / 40.0)
			if f.speaks != "":
				g.voices.speak(f.speaks)
				f.speaks = ""
			g.voices.alone = true
			g.voices.tick(1.0 / 40.0, false)
		g.hud.words = g.voices.words()
		g.hud.show_wound(f)
		g._place_camera()
		f.place(g.camera)
		await g.get_tree().process_frame
		await _shot("end_" + when)


func _wound(seconds: PackedStringArray) -> void:
	_stand(100.5, 79.0, 90.0)
	_run(20)  # what stands there gets its light
	_stand(90.5, 74.5, 90.0)
	var w := Wound.begin(g.battle)
	var now := 0.0
	for when in seconds:
		while now < float(when):
			now += 1.0 / 40.0
			w.tick(1.0 / 40.0)
			g._shake = maxf(0.0, g._shake - 0.04)
		g.hud.show_wound(w)
		g._place_camera()
		w.place(g.camera)
		await g.get_tree().process_frame
		await _shot("dose_" + when)


func _option(id: String, otherwise: String) -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with(id):
			return a.trim_prefix(id)
	return otherwise


func _line(name: String, ids: PackedStringArray, far: float) -> void:
	_clear()
	var p: Player = g.battle.player
	var f := p.forward()
	var side := Vector2(-f.y, f.x)
	var wide := 0.0
	var line: Array = []
	for id in ids:
		var e := Enemy.make(id.get_slice(":", 0).get_slice("+", 0), Vector3.ZERO, rad_to_deg(p.angle) + 180.0, g.battle, id.get_slice(":", 0).get_slice("+", 1) if "+" in id else "")
		var room := maxf(0.75, e.radius * 1.9)
		line.append([e, wide + room, id.get_slice(":", 1) if ":" in id else "rest"])
		wide += room * 2.0
	for l: Array in line:
		var e: Enemy = l[0]
		var at := Vector2(p.pos.x, p.pos.z) + f * far + side * (float(l[1]) - wide / 2.0)
		e.position = Vector3(at.x, p.pos.y, at.y)
		g._world.add_child(e)
		var does: Array = {"rest": [Enemy.SLEEP, 0.0], "wind": [Enemy.WIND, 0.97], "strike": [Enemy.STRIKE, 0.35], "pain": [Enemy.PAIN, 0.0], "dead": [Enemy.DEAD, 9.0], "dead2": [Enemy.DEAD, 9.0], "hurt": [Enemy.SLEEP, 0.0], "cut": [Enemy.DEAD, 9.0], "side": [Enemy.SLEEP, 0.0], "dazed": [Enemy.PAIN, 0.0], "hid": [Enemy.SLEEP, 0.0], "torn": [Enemy.DEAD, 9.0], "back": [Enemy.SLEEP, 0.0]}[l[2]]
		e.state = does[0]
		e._way = int(l[2] == "dead2")
		if l[2] in ["hurt", "dead", "dead2"]:
			e._show_wounds()
		if l[2] == "torn":  # just now, --at=0.4 seconds ago
			e.throw(f * 3.0)
			e.beast.turn_to(e.angle)
			e.burst = true
			e.visible = false
			g.battle.fell_down(e)
			for i in int(float(_option("--at=", "0.35")) * 60.0):
				g.battle.chunks.tick(1.0 / 60.0)
				g.battle.litter.tick(1.0 / 60.0)
				g.battle._tick_effects(1.0 / 60.0)
		if l[2] == "cut":
			e._fall_apart(Vector3(f.x, 0, f.y).rotated(Vector3.UP, -1.2))
			for i in 90:
				e._fly(0.016)
		e._t = float(does[1]) * e._part("wind" if e.state == Enemy.WIND else "strike")
		if l[2] in ["side", "back"]:
			e.angle += PI if l[2] == "back" else PI / 2
		e._show()
		if l[2] == "dazed":
			e._show_wounds()
			e.tell("dazed", 1.0)
		if e is Stalker and l[2] == "hid":
			(e as Stalker)._dress()
		if e is Sniper and e.state == Enemy.WIND:
			e._t = 0.8
			(e as Sniper)._take_aim(0.0)
			(e as Sniper)._draw_ray()
		if e is Boss and e.def.has("ring") and e.alive() and e.state != Enemy.DEAD:
			(e as Boss)._turn_ring(0.0)
	g.battle.view._process(0.0)
	await _shot(name + "_line")


## A monster draws itself up and strikes; then a shot meets it.
func _blow(name: String, id: String, far: float) -> void:
	_clear()
	var b: Battle = g.battle
	var at := b.player.pos + Vector3(b.player.forward().x, 0, b.player.forward().y) * far
	var e := Enemy.make(id, at, rad_to_deg(b.player.angle) + 180.0, b)
	b.enemies.append(e)
	g._world.add_child(e)
	e.speed = 0.0
	for part: Array in [["1_rest", Enemy.CHASE, 0.0], ["2_half", Enemy.WIND, 0.5], ["3_wound", Enemy.WIND, 0.97], ["4_blow", Enemy.STRIKE, 0.0]]:
		e.position = at
		e.state = part[1]
		e._t = e._part("wind") * float(part[2])
		e._show()
		b._light_up()
		b.view._process(0.0)
		await _shot("%s_%s_%s" % [name, id, part[0]])
	e.state = Enemy.CHASE
	e.rock(Vector3(b.player.forward().x, 0, b.player.forward().y), 40.0)
	e.flash_white()
	e._show()
	await _shot("%s_%s_5_hit" % [name, id])


## With --blood: a fight has passed here, blood on the wall ahead and tracks on the floor.
func _bloody(name: String) -> void:
	_clear()
	var b: Battle = g.battle
	seed(5)
	for i in 9:
		b.litter.splash(b.player.eye() + Vector3(0, 0.1, 0), Vector3(b.player.forward().x, 0.25, b.player.forward().y).rotated(Vector3.UP, (i - 4) * 0.13), 14.0)
	for i in 9:
		b.trod_at(b.player.pos + Vector3(b.player.forward().x, 0, b.player.forward().y) * (1.0 + i * 0.6), b.player.angle, 0.7, 0.9)
	_run(260)
	await _shot(name + "_blood")


## Things in two rows before the player, seen without a weapon.
func _things(name: String, ids: PackedStringArray) -> void:
	_clear()
	var b: Battle = g.battle
	var f := b.player.forward()
	for i in ids.size():
		var at := b.player.pos + Vector3(f.x, 0, f.y) * (float(_option("--far=", "2.2")) + 1.1 * (i % 2)) + Vector3(-f.y, 0, f.x) * (i - (ids.size() - 1) / 2.0) * float(_option("--apart=", "0.62"))
		if Thing.knows(ids[i]):
			var t := Thing.make(ids[i], at, b, "", rad_to_deg(atan2(-f.x, -f.y)) + 20.0)
			b.view.get_parent().add_child(t)
			b.canisters.append(t)
			t.show_frame(1 if OS.get_cmdline_user_args().has("--broken") else 0)
		else:
			b._put(ids[i], at)
	b.player.pitch = -0.3 if _option("--far=", "") == "" else -0.12
	_run(3)
	g.arms.visible = false
	await _shot(name + "_things")
	g.arms.visible = true


## The cutter at work, five pictures.
## What the boss of this level does that no other does, from where the camera stands.
func _trick(name: String) -> void:
	var b: Battle = g.battle
	var e := b.boss
	var p := b.player
	p.powers["shield"] = 999.0
	var ahead := Vector3(p.forward().x, 0, p.forward().y)
	e.position = p.pos + ahead * 7.0
	e.wake()
	e.angle = p.angle + PI
	var what: String = {"warden": "charge", "bishop": "night"}.get(e.id, "break")
	e._attack = what
	e._set_state(Enemy.WIND)
	for i in 5 if what == "charge" else 9:
		await _run(8 if what == "charge" else 18)
		await _shot("%s_%s%d" % [name, what, i])
	if what == "charge":
		var side := Vector3(-ahead.z, 0, ahead.x)
		var t := Thing.make("pillar", p.pos + ahead * 6.0 + side * 1.6, b, "", 20.0)
		b.view.get_parent().add_child(t)
		b.canisters.append(t)
		e.stunned = 0.0
		e.position = p.pos + ahead * 6.0 - side * 4.0
		p.powers["shield"] = 0.0
		e._way_to = Vector2(side.x, side.z)
		e._attack = what
		e._met = true
		e._set_state(Enemy.STRIKE)
		for i in 6:
			await _run(4 if i < 4 else 20)
			await _shot("%s_pillar%d" % [name, i])


func _cut(name: String, id: String) -> void:
	_clear()
	var b: Battle = g.battle
	var e := _add(id, b.player.pos.x + b.player.forward().x * 1.3, b.player.pos.z + b.player.forward().y * 1.3, rad_to_deg(b.player.angle) + 180.0)
	e.hp = e.def["hp"] * 0.1
	e.wake()
	_run(1)
	b.bash()
	for i in 5:
		_run(roundi(float(Config.of("saw")["seconds"]) * 11.0))
		await _shot("%s_saw_%s_%d" % [name, id, i])
	_run(70)
	await _shot("%s_saw_%s_after" % [name, id])


## The same place in the middle of a fight.
func _fight(name: String) -> void:
	var b: Battle = g.battle
	var f := b.player.forward()
	var side := Vector2(-f.y, f.x)
	for t: Array in [["hunter", 4.2, -0.5], ["crawler", 3.4, 0.7], ["shooter", 7.5, 1.0]]:
		var p := Vector2(b.player.pos.x, b.player.pos.z) + f * float(t[1]) + side * float(t[2])
		var e := Enemy.make(t[0], Vector3(p.x, b.player.pos.y, p.y), rad_to_deg(b.player.angle) + 180.0, b)
		b.enemies.append(e)
		g._world.add_child(e)
		e.wake()
	_run(14)
	var near: Array = b.canisters.duplicate()
	near.sort_custom(func(x: Canister, y: Canister) -> bool: return absf(x.position.distance_to(b.player.pos) - 8.0) < absf(y.position.distance_to(b.player.pos) - 8.0))
	b._blow_up(near[0])
	_run(5)
	_run(2, 0)
	await _shot(name + "_fight")
	b.player.hp = 100.0
	_run(16)
	await _shot(name + "_smoke")
	b.arsenal.take_weapon("rifle")
	b.arsenal.hold("rifle")
	b.player.hp = 100.0
	_run(26)
	_run(1, 0)
	await _shot(name + "_rifle")
	for e: Enemy in b.enemies:
		e.position.y = -50.0
	_run(30)
	_run(8, 0)
	await _shot(name + "_tracer")


## How long the graphics card and the processor need for a picture.
func _measure(name: String) -> void:
	var rid: RID = g._world.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var was := DisplayServer.window_get_vsync_mode()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var gpu := 0.0
	var cpu := 0.0
	var from := 0
	for i in 150:
		_run(1)
		await g.get_tree().process_frame
		if i == 29:
			from = Time.get_ticks_usec()
		if i >= 30:
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(rid)
	var whole := (Time.get_ticks_usec() - from) / 120000.0
	print("%s: %.2f ms a picture (%d fps), the room: %.2f ms graphics card, %.2f ms processor" % [name, whole, roundi(1000.0 / whole), gpu / 120.0, cpu / 120.0])
	DisplayServer.window_set_vsync_mode(was)


func _arm() -> void:
	for w: String in ["shotgun", "rifle", "lance", "launcher", "burner"]:
		g.battle.arsenal.take_weapon(w, 1 if OS.get_cmdline_user_args().has("--improved") else int(_option("--part=", "0")))
	g.battle.arsenal.rebuild("pistol", 1 if OS.get_cmdline_user_args().has("--improved") else int(_option("--part=", "0")))
	for a: String in g.battle.arsenal.ammo:
		g.battle.arsenal.ammo[a] = 12 if a == "grenades" else 40


func _menus() -> void:
	for page: String in ["main", "continue", "skill", "options", "screen", "keys", "aim", "pause"]:
		g.menu.saved = 2 if page == "continue" else 0
		g.menu.plus = 1 if page == "continue" else 0
		g.menu.open("main" if page == "continue" else page)
		await g.get_tree().process_frame
		await g.get_tree().process_frame
		await _shot("menu_" + page)


func _run(steps: int, firing_from := 1 << 20, until := Callable()) -> void:
	for i in steps:
		g.battle.player.hp = 100.0
		g.battle.player.vel = Vector2.ZERO
		g.tick(0.016, Vector2.ZERO, 0.0, i >= firing_from)
		g.battle.view._process(0.016)  # the light and the doors
		if until.is_valid() and until.call():
			return


func _stand(x: float, z: float, degrees: float) -> void:
	var p: Player = g.battle.player
	p.pos = Vector3(x, g.battle.level.floor_h[g.battle.level.cell(x, z)], z)
	p.angle = deg_to_rad(degrees)


func _views(views: Dictionary) -> void:
	var n := 0
	for id: String in views:
		var v: Array = views[id]
		_stand(v[0], v[1], v[2])
		g.battle.arsenal.select_slot(1 + n % 5)
		n += 1
		_run(25)
		_calm()
		await _shot(id)


## One weapon at rest and through a shot, sixty pictures a second.
func _gun(id: String, v: Array, brief := false) -> void:
	_clear()
	_stand(v[0], v[1], v[2])
	g.battle.arsenal.hold(id)
	_run(230)  # the title of the level has gone
	_calm()
	await _shot(id + "_rest")
	var w: Weapon = g.battle.arsenal.current
	for i in maxi(16, ceili(w.times.reduce(func(sum: float, t: float) -> float: return sum + t, 0.1) / 0.016)):
		_run(1, 0 if i == 0 else 1 << 20)
		g.hud.queue_redraw()
		await _shot("%s_%02d" % [id, i])
		if brief and i == 1:
			return
	_run(40)
	for i in 60 if w.pause < 0.2 else 0:  # a burst and its end
		_run(1, 0 if i < 34 else 1 << 20)
		await _shot("%s_burst%02d" % [id, i])


## The mouse looks up and down.
func _looks(v: Array) -> void:
	_stand(v[0], v[1], v[2])
	for look: Array in [[0.9, "look_up"], [-0.9, "look_down"]]:
		g.battle.player.pitch = look[0]
		_run(3)
		_calm()
		await _shot(look[1])
	g.battle.player.pitch = 0.0


func _calm() -> void:
	g.hud.pain(-99)
	g.hud._message_for = 0.0
	g.hud.queue_redraw()


func _clear() -> void:
	for e: Enemy in g.battle.enemies:
		e.queue_free()
	g.battle.enemies.clear()


func _add(id: String, x: float, z: float, degrees: float) -> Enemy:
	var e := Enemy.make(id, Vector3(x, g.battle.level.floor_h[g.battle.level.cell(x, z)], z), degrees, g.battle)
	e.hp = 900.0
	g.battle.enemies.append(e)
	g._world.add_child(e)
	return e


func _dock() -> void:
	_stand(10.0, 24.6, 180)  # the trap round the red card
	_run(1)
	g.battle.player.pos.x = 13.6
	_run(54)
	await _shot("trap")
	for slot: int in [1, 2, 3, 4]:  # one of each monster against each weapon
		_clear()
		g.battle.arsenal.select_slot(slot)
		_stand(19.6, 46.0, 0)
		for i in 4:
			g.battle.arsenal.hold(["pistol", "shotgun", "rifle", "lance"][slot - 1])
			_add(["crawler", "hunter", "shooter", "brute"][i], 24.0 + i % 2, 44.0 + i * 1.3, 180)
		_run(60, 46, func() -> bool: return g.battle.arsenal.current.frame() == 1)
		await _shot("fight%d" % slot)
	await _mess()


## What a fight leaves behind.
func _mess() -> void:
	_clear()
	g.battle.arsenal.hold("rifle")
	_stand(19.6, 46.6, 0)
	for i in 4:
		_add(["crawler", "hunter", "shooter", "brute"][i], 23.8 + i % 2 * 1.2, 44.8 + i * 1.2, 180)
	g.battle.player.pitch = -0.2
	_run(3)
	await _shot("shadows")
	for e: Enemy in g.battle.enemies:
		e.hp = 60.0 if e.id != "shooter" else 5.0
	g.battle._blast(Vector3(23.8, 0.5, 46.0), 95.0, 3.8)
	_run(9)
	await _shot("burst")
	g.battle.free_aim = true
	_run(130, 0)
	_run(20)
	await _shot("mess")
	_add("hunter", 20.9, 46.7, 180)
	g.battle.bash()
	_run(8)
	await _shot("butt")
	g.battle.player.damage(80.0, g.battle.player.pos + Vector3(0, 0, 4))
	g.battle.player.hp = 12.0
	g.tick(0.016, Vector2.ZERO, 0.0, false)
	await _shot("wounded")
	g.battle.player.alive = true
	g.battle.player.hp = 72.0  # the plates with everything on them
	g.battle.player.armor = 45.0
	g.battle.arsenal.keys.assign(["red", "blue"])
	for slot in range(1, 7):
		g.battle.arsenal.select_slot(slot)
		_run(40)
		await _shot("plate%d" % slot)
	g.battle.arsenal.keys.clear()
	g.battle.player.armor = 0.0
	g.battle.player.hp = 100.0
	g.battle.free_aim = false
	g.battle.player.pitch = 0.0


func _lab() -> void:  # moths, bolts and the rest in the old laboratories: their halls are plain
	g.ground = "res://data/levels/lab_old.json"
	g.begin()
	g.ground = ""
	_stand(46.5, 13.4, -90)
	g.battle.use()
	_run(90)
	_stand(47.5, 58.4, -90)
	_run(20)
	_calm()
	await _shot("bridge")
	_clear()  # moths: hanging, winding up, diving
	g.battle.arsenal.select_slot(5)
	_stand(28.0, 44.0, 0)
	for i in 4:
		var m := _add("moth", 32.0 + i * 1.6, 41.6 + [1.0, 4.4, 0.0, 3.0][i], 180)
		m.wake()
	_run(34)
	for i in 4:
		g.battle.enemies[i]._rest = 9.0
	_calm()
	await _shot("moths")
	g.battle.player.pitch = 0.3
	_run(1)
	await _shot("moths_up")
	g.battle.player.pitch = 0.0
	var first: Flyer = g.battle.enemies[0]
	first.position = Vector3(32.0, 1.9, 44.2)
	first._set_state(Enemy.WIND)
	_run(26)
	_calm()
	await _shot("moth_dive")
	_clear()
	_stand(77.4, 45.6, 0)
	for i in 3:
		_add("shooter", 84.4 + i % 2 * 0.5, 44.7 + i * 0.8, 180).hp = 55.0
	_run(30)
	_run(14, 0, func() -> bool: return g.battle.arsenal.current.frame() == 1)
	await _shot("launcher1")
	_run(12)
	await _shot("launcher2")
	_run(60, 1 << 20, func() -> bool: return g.battle._charges.is_empty())
	_run(5)
	await _shot("launcher3")
	for at: Vector2 in [Vector2(5, 43), Vector2(13, 44), Vector2(28, 34), Vector2(28, 58), Vector2(65, 34), Vector2(65, 58), Vector2(30, 67), Vector2(66, 67),
			Vector2(28.5, 74), Vector2(49, 73), Vector2(71, 74), Vector2(20, 31), Vector2(16, 13)]:  # a look round from each room
		_stand(at.x, at.y, 0)
		for i in 90:
			g.tick(0.016, Vector2.ZERO, 0.08, false)
	g.map.open(g.battle, g.hud.k)
	await g.get_tree().process_frame
	await _shot("map")
	g.map.visible = false


func _plateau() -> void:
	_clear()
	g.battle.arsenal.hold("shotgun")
	_stand(48.0, 60.0, 25)
	for i in 3:
		_add("burster", 52.5 + i * 1.4, 60.6 + i * 1.3, 205).wake()
	_run(6)
	for i in 3:
		g.battle.enemies[i]._set_state([Enemy.CHASE, Enemy.WIND, Enemy.CHASE][i])
	_run(8)
	_calm()
	await _shot("bursters")
	g.battle.time = 37.03 - 0.016 * 2
	g.battle.view.time = 37.03
	_run(1)
	await _shot("lightning")
	_stand(27.0, 48.4, 10)
	g.battle.time = 23.0
	g.battle.view.time = 23.0
	_run(90)
	_calm()
	await _shot("squall")


func _arena() -> void:
	_run(500)
	_calm()
	await _shot("wave")
	g.battle.waves.no = 6
	g.hud.best = 4
	g.battle.player.damage(9999.0)
	for i in 40:
		g.tick(0.016, Vector2.ZERO, 0.0, false)
	g.hud._pain = 0.0
	await _shot("lost")


func _forge() -> void:
	_clear()
	var boss: Boss = _add("warden", 62.5, 81.4, -90)
	g.battle.boss = boss
	boss.hp = 1500.0
	_stand(62.5, 76.2, 90)
	boss.wake()
	g.battle.arsenal.select_slot(3)
	for a: String in ["fan", "stamp", "claws"]:
		_stand(62.5, 75.4 if a != "claws" else 78.8, 90)
		boss.position = Vector3(62.5, boss.position.y, 81.4)
		boss._attack = a
		boss._set_state(Enemy.WIND)
		_run(22)
		_calm()
		await _shot("boss_%s1" % a)
		boss._t = 9.0
		_run(16 if a == "fan" else 24)
		_calm()
		await _shot("boss_%s2" % a)
	boss.position = Vector3(62.5, boss.position.y, 81.4)
	_stand(62.5, 75.2, 90)
	boss.hit(99999.0)
	_run(50)
	_calm()
	await _shot("boss_dies")
	_run(120)
	_calm()
	await _shot("boss_dead")
	_stand(62.9, 95.4, 90)
	_run(40)
	await _shot("exit")
	_stand(47.0, 38.6, -35)
	g.battle.time = 14.0
	g.battle.view.time = 14.0
	_run(60)
	_calm()
	await _shot("glow")


func _shot(id: String) -> void:
	await RenderingServer.frame_post_draw
	g.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, id])
