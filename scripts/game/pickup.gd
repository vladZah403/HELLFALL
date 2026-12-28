class_name Pickup
extends Billboard
## Something to walk over and take.

const FINE := 32.0 / 72.0  # the pictures of the things have 72 pixels to the metre

static var _all := {}

var id := ""
var data := {}
var placed := false
var _time := randf() * 6.0


static func make(which: String, at: Vector3) -> Pickup:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	var p := Pickup.new()
	p.id = which
	if which.begins_with("tape_"):  # one of data/voices.json
		p.data = {"tape": which, "say": _all["tape"]["say"]}
		which = "tape"
	else:
		p.data = _all[which]
	p.setup("res://assets/sprites/%s.png" % which, 1, FINE * (1.25 if which.begins_with("gun_") else 1.0))
	p.embody(which, fmod(at.x * 7.3 + at.z * 3.1, TAU))
	p.glowing(0.5)
	p.position = at
	return p


static func knows(which: String) -> bool:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	return _all.has("tape" if which.begins_with("tape_") else which)


static func seconds_of(which: String) -> float:
	return float(_all[which]["seconds"])


func tick(dt: float, view: LevelView) -> void:
	_time += dt
	position.y = view.level.floor_h[view.level.cell_at(position)]
	if data.has("key") or data.has("weapon") or data.has("power") or data.has("part") or data.has("tape"):
		position.y += 0.22 + 0.07 * sin(_time * 3.0)
		if solid:
			solid.rotation.y = _time * 1.6
	view.shine_on(self, position, 0.1)


## What is heard when it is taken.
func sound() -> String:
	for what: String in ["weapon", "part", "key", "hp", "armor", "ammo"]:
		if data.has(what):
			return {"weapon": "arm", "part": "arm", "key": "key", "hp": "heal"}.get(what, what)
	return "pickup"


## Gives itself to the player; false if they have no use for it now.
func give(player: Player, arsenal: Arsenal) -> bool:
	if data.has("hp"):
		if player.hp >= 100.0:
			return false
		player.hp = minf(100.0, player.hp + float(data["hp"]) * (1.0 if data.has("cyrite") else player.cyrite.times("heals")))
	if data.has("armor"):
		if player.armor >= 100.0:
			return false
		player.armor = minf(100.0, player.armor + float(data["armor"]))
	if data.has("power"):
		player.powers[data["power"]] = float(data["seconds"])
	if data.has("part"):
		arsenal.parts += 1
	if data.has("key"):
		arsenal.keys.append(data["key"])
	var fresh: bool = data.has("weapon") and not arsenal.has(data["weapon"])
	if data.has("ammo"):
		if not arsenal.take_ammo(data["ammo"], int(data["amount"])) and not fresh:
			return false
	if fresh:
		arsenal.take_weapon(data["weapon"])
	return true
