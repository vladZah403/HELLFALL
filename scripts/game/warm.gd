class_name Warm
extends Node3D
## Behind the curtain at the start of a level every picture of the coming fight is drawn once, as a speck before the
## camera: a sheet that the graphics card meets for the first time in the middle of a fight stops the game for a moment.

const EFFECTS := ["flame", "charge", "bolt", "fireball", "smoke", "litter", "rat"]
const AT_ONCE := 6  # new pictures in one frame

var _todo: Array[Texture2D] = []
var _specks: Array[Node3D] = []
var _bodies: Array[String] = []


static func of(battle: Battle) -> Warm:
	var w := Warm.new()
	var known := {}
	for e in battle.enemies:
		if known.has(e.id):
			continue
		known[e.id] = true
		if e.beast:
			w._bodies.append(e.id)
			continue
		w._want(e.mat.get_shader_parameter("tex"))
		w._want(e.mat.get_shader_parameter("relief"))
		for pair: Array in e._hurt:
			for t: Texture2D in pair:
				w._want(t)
	if battle.waves:  # there they come one kind after the other: all of them are fetched now and kept
		for id: String in Waves.PRICE.keys() + ["warden", "bishop", "lord"]:
			if Beast.knows(id):
				if not id in w._bodies:
					w._bodies.append(id)
				continue
			for end: String in ["", "_n", "_hurt", "_hurt_n", "_cut", "_cut_n"]:
				var path := "res://assets/sprites/%s%s.png" % [id, end]
				if ResourceLoader.exists(path):
					battle.kept.append(load(path))
					w._want(battle.kept[-1])
	for id: String in EFFECTS + Battle.FRAMES.keys():
		w._want(load("res://assets/sprites/%s.png" % id))
		if Solid.knows(id):  # its models too
			Solid.kept(id)
			w._want(load("res://assets/things/%s.png" % id))
	return w


func _want(t: Texture2D) -> void:
	if t and not t in _todo:
		_todo.append(t)


func done() -> bool:
	return _todo.is_empty() and _bodies.is_empty() and _specks.is_empty()


## One picture of the screen further.
func step() -> void:
	for s in _specks:
		s.queue_free()
	_specks.clear()
	if not _bodies.is_empty():  # whole, and cut in two
		var one := Beast.make(_bodies.pop_back(), 0.03)
		one.act("idle", 1.0, 0.0)
		var two := one.upper(0.0)
		for b: Beast in [one, two]:
			b.position = Vector3(-0.1 if b == one else 0.1, 0, -1.0)
			add_child(b)
			_specks.append(b)
		var what := Beast.remains(one._which)
		if what:  # and a piece of it
			var bit := MeshInstance3D.new()
			bit.mesh = what.pieces[0]
			var looks := one.torn_looks()
			for i in bit.mesh.get_surface_count():
				bit.set_surface_override_material(i, looks[i])
			bit.scale = Vector3.ONE * 0.03
			bit.position = Vector3(0, 0, -1.0)
			add_child(bit)
			_specks.append(bit)
		return
	for i in mini(AT_ONCE, _todo.size()):
		var t: Texture2D = _todo.pop_back()
		var s := Billboard.new().setup("res://assets/sprites/flame.png", 1, 1.0, true)
		s.mat.set_shader_parameter("tex", t)
		s.as_wide(0.05)
		s.position = Vector3(-0.3 + 0.1 * i, 0, -1.0)
		add_child(s)
		_specks.append(s)
