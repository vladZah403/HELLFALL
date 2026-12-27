extends SceneTree
## How evenly the eye moves in the scene at the end of the great laboratories: for each part how fast it turns and goes, and how
## abruptly that changes. -s res://tools/check/scene_smooth.gd --headless

const DT := 1.0 / 60.0


func _initialize() -> void:
	var g: Variant = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.files = "user://scene_smooth_"
	g.level_no = 1
	g.ground = "res://data/levels/lab_tiers.json"
	g.begin()
	g.set_process(false)
	g.battle.dose_due = true
	g.battle.player.pos = Vector3(90.5, 0.0, 74.6)
	var w := Wound.begin(g.battle)
	var parts := [["before", 0.0], ["blast", Wound.BLAST - 0.05], ["lies", 4.4], ["way", 7.0], ["table", Wound.FILM - 1.5], ["falls", Wound.OUT - 0.4], ["vessel", Wound.DREAM + 0.1], ["heart", Wound.DREAM + Vision.HEART + 0.1], ["wakes", Wound.WAKES + 0.05], ["", 999.0]]
	var found := {}
	var was := Transform3D()
	var turned := Vector3.ZERO
	var went := Vector3.ZERO
	var n := 0
	while not w.over and n < 5000:
		n += 1
		w.tick(DT)
		g._shake = 0.0
		g._place_camera()
		w.place(g.camera)
		var now: Transform3D = g.camera.global_transform
		var r := now.basis * was.basis.inverse()
		var spin := Vector3(r.y.z - r.z.y, r.z.x - r.x.z, r.x.y - r.y.x) * 0.5 / DT * 57.3  # small turns only
		var speed := (now.origin - was.origin) / DT
		if n > 3 and not [Wound.DREAM, Wound.DREAM + Vision.HEART, Wound.WAKES].any(func(c: float) -> bool: return absf(w._t - c) < 0.08):  # cuts in the dark
			for i in parts.size() - 1:
				if w._t >= parts[i][1] + 3 * DT and w._t < parts[i + 1][1]:
					found.get_or_add(parts[i][0], []).append([spin.length(), (spin - turned).length() / DT, speed.length(), (speed - went).length() / DT, w._t])
		was = now
		turned = spin
		went = speed
	for p: String in found:
		var a: Array = found[p]
		var most := func(k: int) -> Array: return a.reduce(func(x: Array, y: Array) -> Array: return y if y[k] > x[k] else x)
		print("%-7s turns %4.0f deg/s, changes %6.0f at %.2f; goes %4.1f m/s, changes %5.0f at %.2f" % [p, most.call(0)[0], most.call(1)[1], most.call(1)[4], most.call(2)[2], most.call(3)[3], most.call(3)[4]])
	quit()
