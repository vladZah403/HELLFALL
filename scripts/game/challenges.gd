class_name Challenges
extends RefCounted
## Three tasks for each level, data/challenges.json: [what is counted, how many, what it says]. Each pays once.

static var _all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/challenges.json"))
static var reward: int = int(_all["reward"])


static func of(level: String) -> Array:
	return _all.get(level, [])


static func met(one: Array, b: Battle) -> bool:
	var n := int(one[1])
	match one[0]:
		"falls":
			return b.falls <= n
		"secrets":
			return b.secrets >= b.all_secrets
		"time":
			return b.time <= n
		"streak":
			return b.best_streak >= n
		"kills":
			return b.living.is_empty()
		"taken":
			return int(b.tally.get("taken", 0)) <= n
	return int(b.tally.get(one[0], 0)) >= n


## How far one is, for the map: "5/12", or nothing where that says nothing.
static func state(one: Array, b: Battle) -> String:
	match one[0]:
		"falls":
			return "ПОКА ДА" if b.falls == 0 else "УЖЕ НЕТ"
		"secrets":
			return "%d/%d" % [b.secrets, b.all_secrets]
		"time":
			return "%d:%02d" % [int(b.time) / 60, int(b.time) % 60]
		"streak":
			return "%d/%d" % [b.best_streak, one[1]]
		"kills":
			return "ОСТАЛОСЬ %d" % b.living.size()
	return "%d/%d" % [int(b.tally.get(one[0], 0)), one[1]]
