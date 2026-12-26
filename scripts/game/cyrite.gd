class_name Cyrite
extends RefCounted
## What the blue gas does to the player: it heals and makes strong, and there is more and more of it in him. Numbers: data/cyrite.json.
## The echo shows who is behind the walls (see Echo) and costs some; he has it only since he took the syringe, `open`.

static var numbers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/cyrite.json"))

var amount := 0.0
var open := false
var echo := 0.0  # seconds it still lasts
var _rested := 0.0


func stage() -> int:
	var n := 0
	for i in (numbers["stages"] as Array).size():
		if amount >= float(numbers["stages"][i]["from"]):
			n = i
	return n


## damage, speed or heals: times the usual.
func times(what: String) -> float:
	return float(numbers["stages"][stage()][what])


## -> what there is to say when it got him further, "" if it did not.
func add(more: float) -> String:
	var was := stage()
	amount = clampf(amount + more, 0.0, float(numbers["most"]))
	return numbers["stages"][stage()]["say"] if stage() > was else ""


func can_call() -> bool:
	return open and echo <= 0.0 and _rested <= 0.0


## The echo begins.
func call_echo() -> String:
	echo = float(numbers["echo"]["seconds"])
	_rested = echo + float(numbers["echo"]["again"])
	return add(float(numbers["echo"]["costs"]))


func shows_caches() -> bool:
	return amount >= float(numbers["echo"]["caches"])


func tick(dt: float, fighting: bool) -> void:
	echo = maxf(0.0, echo - dt)
	_rested = maxf(0.0, _rested - dt)
	if not fighting and echo <= 0.0:
		amount = maxf(0.0, amount - float(numbers["fades"]) * dt)


func pack() -> Dictionary:
	return {"amount": amount, "open": open}


func unpack(d: Variant) -> void:
	if d is Dictionary:
		amount = clampf(float(d.get("amount", 0.0)), 0.0, float(numbers["most"]))
		open = bool(d.get("open", false))
