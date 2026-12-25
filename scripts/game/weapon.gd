class_name Weapon
extends RefCounted
## One weapon: its numbers from data/weapons.json and what its picture shows now.

static var _all := {}

var id := ""
var slot := 1
var title := ""
var damage := 1.0
var pellets := 1
var spread := 0.0
var pause := 0.3
var reach := 60.0
var ammo := ""  # empty: never runs dry
var cost := 1
var crit := 0.0
var crit_damage := 1.0
var pierce := false
var cuts := 0.0  # who dies of it nearer than this falls in two, if there are pictures of that
var lobs := false  # throws a charge that flies in an arc and blows up
var blast := 0.0  # how far that reaches
var times: Array = []  # seconds each picture after the shot is shown
var order: Array = []  # which pictures these are; empty: one after the other
var flash := "flash"  # the picture of its flash
var light := 0.7
var glare: Array = [1.0, 0.62, 0.26]  # the colour of that light
var kick := 0.0
var noise := 20.0
var jolt := 0.0  # how far the view jumps, radians
var case := ""  # the picture of what it throws out
var case_at := 0.0  # and how long after the shot
var case_from: Array = [0.16, -0.16, -0.45]  # where it appears in the world: metres right, up and back from the eye

var burst := 1  # shots of one pull
var chain := 0  # how many more its lightning jumps to
var splits := 0  # how many small charges fly out of the large one
var sticks := false  # what it throws stays where it lands, blinks and goes off
var heats := 0.0  # so much warmer with every shot; at 1 it must cool down
var cools := 0.0  # and so much cooler in a second of rest
var burns := 0.0  # blows burning oil; a charge of it leaves a fire for so many seconds
var ignites := 0.0  # whom its shot meets burns for so many seconds
var blue := 0.0  # its flame is blue and sharp
var burst_size := 1.0  # of its flash: a silencer swallows it
var clings := 0.0  # its oil burns on the floor so many seconds
var up: Array = []  # the parts that can be screwed on: what each of them changes
var parts := 0  # which of them is on it: 0 none, 1 the first; only one at a time
var alt := {}  # its second way to fire: what is different then
var second := false  # it is set to that

var pump_at := 0.0  # when the pump begins to move, if it has one

var warm := 0.0
var too_hot := false  # it does not fire until it has cooled down

var _own := {}  # its numbers with the parts it has
var _since := 9.0
var _before := 9.0  # the same one step earlier


static func make(which: String, with_parts := 0, tuned := {}) -> Weapon:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/weapons.json"))
	var w := Weapon.new()
	w.id = which
	w.parts = clampi(with_parts, 0, (_all[which].get("up", []) as Array).size())
	w._own = _tune(numbers(which, w.parts), tuned)
	for k: String in w._own:
		w.set(k, w._own[k])
	return w


## What data/weapons.json says about a weapon with that part on it.
static func numbers(which: String, with_parts: int) -> Dictionary:
	var d: Dictionary = (_all[which] as Dictionary).duplicate(true)
	if with_parts > 0:
		var more: Dictionary = d["up"][with_parts - 1]
		for k: String in more:
			if k == "alt":
				(d["alt"] as Dictionary).merge(more["alt"], true)
			elif k == "hurry":
				_hurry(d, float(more[k]))
			elif not k in ["name", "title", "says"]:
				d[k] = more[k]
	return d


## Everything it does goes so much faster.
static func _hurry(d: Dictionary, k: float) -> void:
	for id: String in ["pause", "case_at", "pump_at"]:
		if d.has(id):
			d[id] = float(d[id]) * k
	if d["alt"].has("pause"):
		d["alt"]["pause"] = float(d["alt"]["pause"]) * k
	d["times"] = (d["times"] as Array).map(func(t: float) -> float: return t * k)


## What was built into it in the workshop: {kind of tuning: steps}.
static func _tune(d: Dictionary, tuned: Dictionary) -> Dictionary:
	for kind: String in tuned:
		if kind == "store":  # that is the bag, see Arsenal.most
			continue
		var how: Dictionary = Config.shop()["kinds"][kind]
		var each := float(how["each"])
		var n := int(tuned[kind])
		var k := 1.0 + each * n if each > 0.0 else pow(1.0 + each, n)
		if kind == "hurry":
			_hurry(d, k)
			continue
		for own: Dictionary in [d, d["alt"]]:
			if own.has(kind):
				own[kind] = float(own[kind]) + each * n if how.has("plus") else float(own[kind]) * k
	return d


## The right button: other numbers for the next shot.
func mode(other: bool) -> void:
	if other == second:
		return
	second = other
	var plain := Weapon.new()
	for k: String in alt:
		set(k, alt[k] if other else _own.get(k, plain.get(k)))


func tick(dt: float) -> void:
	_before = _since
	_since += dt
	cool(dt)


## Goes on for a weapon that is put away too.
func cool(dt: float) -> void:
	if warm > 0.0 and _since > 0.25:
		warm = maxf(0.0, warm - cools * dt)
	if too_hot and warm < 0.35:
		too_hot = false


## Seconds since the last shot.
func since() -> float:
	return _since


## True in the one step in which `at` seconds since the shot go by.
func passed(at: float) -> bool:
	return _before < at and _since >= at


func ready_to_fire() -> bool:
	return _since >= pause and not too_hot


func fire() -> void:
	_before = -1.0
	_since = 0.0
	warm = minf(1.0, warm + heats)
	too_hot = warm >= 1.0 and heats > 0.0


func frame() -> int:
	var t := _since
	for i in times.size():
		t -= float(times[i])
		if t < 0.0:
			return i + 1 if order.is_empty() else int(order[i])
	return 0


func frames() -> int:
	return times.size() + 1 if order.is_empty() else int(order.max()) + 1


func roll_damage() -> float:
	return damage * randf_range(0.85, 1.15) * (crit_damage if randf() < crit else 1.0)
