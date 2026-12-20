class_name Pickup
extends Billboard
## Something to walk over and take.

static var _all := {}

var id := ""
var data := {}
var _time := randf() * 6.0


static func make(which: String, at: Vector3) -> Pickup:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	var p := Pickup.new()
	p.id = which
	p.data = _all[which]
	p.setup("res://assets/sprites/%s.png" % which, 1, 32.0 / 48.0 * (1.25 if which.begins_with("gun_") else 1.0)).glowing(0.9)
	p.position = at
	return p


func tick(dt: float, view: LevelView) -> void:
	_time += dt
	position.y = view.level.floor_h[view.level.cell(position.x, position.z)]
	if data.has("key") or data.has("weapon"):
		position.y += 0.22 + 0.07 * sin(_time * 3.0)
	var l := view.light_at(position)
	lit(Color(maxf(l.r, 0.6), maxf(l.g, 0.6), maxf(l.b, 0.6)), view.muzzle())


## Gives itself to the player; false if they have no use for it now.
func give(player: Player, arsenal: Arsenal) -> bool:
	if data.has("hp"):
		if player.hp >= 100.0:
			return false
		player.hp = minf(100.0, player.hp + float(data["hp"]))
	if data.has("armor"):
		if player.armor >= 100.0:
			return false
		player.armor = minf(100.0, player.armor + float(data["armor"]))
	if data.has("key"):
		arsenal.keys.append(data["key"])
	var fresh: bool = data.has("weapon") and not arsenal.has(data["weapon"])
	if data.has("ammo"):
		if not arsenal.take_ammo(data["ammo"], int(data["amount"])) and not fresh:
			return false
	if fresh:
		arsenal.take_weapon(data["weapon"])
	return true
