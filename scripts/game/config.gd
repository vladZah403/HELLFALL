class_name Config
extends RefCounted
## Sizes and times that are tuned by hand: data/config.json, a section for each part of the game.

static var _all := {}


static func of(section: String) -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/config.json"))
	return _all[section]
