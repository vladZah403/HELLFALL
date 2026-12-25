class_name Lessons
extends RefCounted
## What a new player is told, each thing once and only when he can use it: which keys, and what for.

const LONG := 9.0  # seconds one is shown at most
const PAUSE := 1.6  # between two
const ALL := [
	["move", "{forward}{left}{back}{right}", "ИДТИ. МЫШЬ - СМОТРЕТЬ"],
	["fire", "{fire}", "ОГОНЬ. {second} - ВТОРОЙ ОГОНЬ"],
	["dash", "{dash}", "РЫВОК. {jump} - ПРЫЖОК"],
	["bash", "{bash}", "УДАР ВБЛИЗИ. РАНЕНОГО - РАСПИЛИТ"],
	["swap", "1-6", "ОРУЖИЕ. ИЛИ КОЛЕСО МЫШИ"],
	["map", "{map}", "КАРТА И ИСПЫТАНИЯ УРОВНЯ"],
]

signal learnt  # one more: to be written down

var known: Array = []
var now: Array = []  # the one shown, a line of ALL
var _for := 0.0
var _rest := 2.5
var _b: Battle
var _was := {}


func start(battle: Battle) -> void:
	_b = battle
	now = []
	_rest = 4.0
	_was = {"pos": battle.player.pos, "held": battle.arsenal.current.id}
	battle.player.dashed.connect(did.bind("dash"))
	battle.player.jumped.connect(did.bind("dash"))


## The player has done it, asked for or not.
func did(id: String) -> void:
	if id in known:
		return
	known.append(id)
	if not now.is_empty() and now[0] == id:
		now = []
		_rest = PAUSE
	learnt.emit()


func tick(dt: float) -> void:
	if known.size() >= ALL.size() or not _b.player.alive:
		return
	if _b.player.pos.distance_to(_was["pos"]) > 4.0:
		did("move")
	if _b.kills > 0:
		did("fire")
	if _b.arsenal.current.id != _was["held"]:
		did("swap")
	if not now.is_empty():
		_for += dt
		if _for > LONG:
			did(now[0])
		return
	_rest -= dt
	if _rest > 0.0:
		return
	for one: Array in ALL:
		if not one[0] in known and _fits(one[0]):
			now = one.map(keyed)
			_for = 0.0
			return


## With the keys the player has chosen.
static func keyed(text: String) -> String:
	if ["forward", "left", "back", "right"].any(func(one: String) -> bool: return Keys.title(one).length() > 1):
		text = text.replace("{forward}{left}{back}{right}", "{forward}, {left}, {back}, {right}")
	for key: Array in Keys.ALL:
		text = text.replace("{%s}" % key[0], Keys.title(key[0]))
	return text


func _fits(id: String) -> bool:
	match id:
		"fire":
			return _b.living.any(func(e: Enemy) -> bool: return _b.far(e.position) < 22.0 and _b.level.sees(_b.player.eye(), e.chest()))
		"dash":
			return _b.kills > 0
		"bash":
			return _b.living.any(func(e: Enemy) -> bool: return e.awake() and _b.far(e.position) < 5.0)
		"swap":
			return _b.arsenal.weapons.size() > 1
		"map":
			return _b.time > 75.0 and not _b.living.any(func(e: Enemy) -> bool: return e.awake())
	return true
