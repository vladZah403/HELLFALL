class_name Arsenal
extends RefCounted
## What the player carries: weapons, ammunition, key cards.

const MOST := {"shells": 50, "bullets": 200, "cells": 80, "grenades": 12, "fuel": 120}
const BASH := 0.5  # seconds a blow with the butt takes
const LANDS := 0.13  # when in that time it lands

var weapons: Array[Weapon] = [Weapon.make("pistol")]
var ammo := {"shells": 0, "bullets": 0, "cells": 0, "grenades": 0, "fuel": 0}
var keys: Array[String] = []
var parts := 0  # found, not yet screwed on
var mods := {}  # {weapon: [numbers of the parts one has for it]}; one of them is on it, see Weapon.parts
var scrap := 0  # for the workshop
var tuned := {}  # what was built there: weapon -> {kind: steps}
var current: Weapon = weapons[0]

var _change := float(Config.of("gun")["change"])  # seconds to put a weapon away; as long to raise the next
var _next: Weapon = null
var _swap := 0.0
var _bash := BASH  # since the blow began
var away := false  # the cutter is in hand: the weapon goes down and does not fire
var _aside := 0.0
var _lower := float(Config.of("saw")["lower"])  # seconds in which it goes down


func tick(dt: float) -> void:
	current.tick(dt)
	for w in weapons:
		if w != current:
			w._since += dt
			w.cool(dt)
	_bash = minf(BASH, _bash + dt)
	_aside = move_toward(_aside, float(away), dt / _lower)
	if _next:
		_swap += dt / _change
		if _swap >= 1.0:
			current = _next
			_next = null
	else:
		_swap = maxf(0.0, _swap - dt / _change)


## 0 in hand, 1 out of sight.
func lowered() -> float:
	return clampf(maxf(_swap, _aside), 0.0, 1.0)


func swing() -> bool:
	if _bash < BASH or _next or _swap > 0.35 or _aside > 0.35:
		return false
	_bash = 0.0
	return true


## True once in every blow.
func lands(dt: float) -> bool:
	return _bash >= LANDS and _bash - dt < LANDS and _bash < BASH


## 0 at rest, 1 the gun is all the way forward.
func thrust() -> float:
	return sin(clampf(_bash / LANDS, 0.0, 1.0) * PI / 2) * (1.0 - smoothstep(LANDS, BASH, _bash))


func left(w: Weapon) -> int:
	return int(ammo.get(w.ammo, 0))


func can_fire() -> bool:
	return not away and _aside < 0.35 and not _next and _bash >= BASH * 0.8 and _swap < 0.35 and current.ready_to_fire() and (current.ammo == "" or left(current) >= current.cost)


func dry() -> bool:
	return not away and not _next and current.ammo != "" and left(current) < current.cost


func spend() -> void:
	current.fire()
	if current.ammo != "":
		ammo[current.ammo] -= current.cost


func has(id: String) -> bool:
	return weapons.any(func(w: Weapon) -> bool: return w.id == id)


func take_weapon(id: String, with_parts := 0) -> void:
	if not has(id):
		weapons.append(Weapon.make(id, with_parts, tuned.get(id, {})))
		own(id, with_parts)
		weapons.sort_custom(func(a: Weapon, b: Weapon) -> bool: return a.slot < b.slot)
		select(id)


func owns(id: String, part: int) -> bool:
	return part in mods.get(id, [])


func own(id: String, part: int) -> void:
	if part > 0 and not owns(id, part):
		mods[id] = mods.get(id, []) + [part]


## The first part one has not got for this weapon, 0: one has them all.
func lacks(w: Weapon) -> int:
	for n in w.up.size():
		if not owns(w.id, n + 1):
			return n + 1
	return 0


## Screws a part on what is in hand; its name, or "" if there is none left or nothing more fits.
func improve() -> String:
	var w := current
	var part := lacks(w)
	if parts <= 0 or _next or part == 0:
		return ""
	parts -= 1
	own(w.id, part)
	var better := rebuild(w.id, part)
	return better.up[better.parts - 1]["name"]


## The weapon with that part and all that was built into it takes the place of the old one.
func rebuild(id: String, with_parts: int) -> Weapon:
	for i in weapons.size():
		if weapons[i].id == id:
			var better := Weapon.make(id, with_parts, tuned.get(id, {}))
			if current == weapons[i]:
				current = better
			if _next == weapons[i]:
				_next = better
			weapons[i] = better
			return better
	return null


func level_of(id: String, kind: String) -> int:
	return int(tuned.get(id, {}).get(kind, 0))


## One step more of that tuning; more room for ammunition comes filled.
func raise(id: String, kind: String) -> void:
	if not tuned.has(id):
		tuned[id] = {}
	tuned[id][kind] = level_of(id, kind) + 1
	for w in weapons:
		if w.id == id:
			var better := rebuild(id, w.parts)
			if kind == "store":
				ammo[better.ammo] = mini(most(better.ammo), ammo[better.ammo] + ceili(MOST[better.ammo] * 0.25))
			return


## How much of it the player can carry.
func most(kind: String) -> int:
	var more := 0
	for id: String in tuned:
		if tuned[id].has("store") and Weapon.numbers(id, 0)["ammo"] == kind:
			more = int(tuned[id]["store"])
	return roundi(float(MOST[kind]) * (1.0 + float(Config.shop()["kinds"]["store"]["each"]) * more))


## False: no room for more.
func take_ammo(kind: String, amount: int) -> bool:
	if ammo[kind] >= most(kind):
		return false
	ammo[kind] = mini(most(kind), ammo[kind] + amount)
	return true


func select(id: String) -> void:
	for w in weapons:
		if w.id == id and w != (_next if _next else current):
			_next = w
			_swap = minf(_swap, 0.99)


## Already in hand when the level begins.
func hold(id: String) -> void:
	for w in weapons:
		if w.id == id:
			current = w
	_next = null
	_swap = 0.0


func select_slot(slot: int) -> void:
	for w in weapons:
		if w.slot == slot:
			select(w.id)


func cycle(by: int) -> void:
	var i := weapons.find(_next if _next else current)
	for n in weapons.size() - 1:
		i = posmod(i + by, weapons.size())
		if weapons[i].ammo == "" or left(weapons[i]) >= weapons[i].cost:
			select(weapons[i].id)
			return


## Out of ammunition: the best of what still fires.
func select_best() -> void:
	for id: String in ["shotgun", "rifle", "lance", "burner", "pistol"]:
		for w in weapons:
			if w.id == id and (w.ammo == "" or left(w) >= w.cost):
				select(id)
				return
