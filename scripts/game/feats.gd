class_name Feats
extends RefCounted
## What the player has done in all his games, and the achievements that come of it: data/feats.json holds
## [id, name, what to do, what is counted, how many of that].

signal won(title: String, text: String)

static var all: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/feats.json"))

var counts := {}  # what -> how many
var pages: Array = []  # of the terminals; a page counts once
var _file := ""


func open(path: String) -> void:
	_file = path
	counts = {}
	pages = []
	var f := ConfigFile.new()
	if f.load(path) != OK:
		return
	var had: Variant = f.get_value("all", "counts", {})
	if had is Dictionary:
		for what: Variant in had:
			if what is String and (had[what] is int or had[what] is float):
				counts[what] = maxi(0, int(had[what]))
	var read: Variant = f.get_value("all", "pages", [])
	if read is Array:
		pages = read


func save() -> void:
	var f := ConfigFile.new()
	f.set_value("all", "counts", counts)
	f.set_value("all", "pages", pages)
	f.save(_file)


func count(what: String) -> int:
	return int(counts.get(what, 0))


func add(what: String, n := 1) -> void:
	_set_to(what, count(what) + n)


## For what counts only at its best: a streak, a wave.
func reach(what: String, n: int) -> void:
	if n > count(what):
		_set_to(what, n)


func read(page: String) -> void:
	if not page in pages:
		pages.append(page)
		_set_to("pages", pages.size())


func _set_to(what: String, n: int) -> void:
	var was := count(what)
	counts[what] = n
	for a: Array in all:
		if a[3] == what and was < int(a[4]) and n >= int(a[4]):
			won.emit(a[1], a[2])
			save()


func has(a: Array) -> bool:
	return count(a[3]) >= int(a[4])


func held() -> int:
	return all.filter(has).size()
