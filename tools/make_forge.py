"""Builds data/levels/forge.json, the foundry round the core: python tools/make_forge.py

Down in steps: three terraces of the casting hall, south of it the rolling mill, east the pumps and the
cooling chamber with the red card on a pillar in the slag. Red gate: the armoury, the
shambles, and the cage that goes down to the warden.
Before the hall it is quiet: the lift, the corridor with the clock, the changing room, the master, the smithy.
The trick is the heat: plates over the furnaces glow every 22 seconds (Level.heat) and burn
whoever stands on them, monsters too.
"""
from math import cos, pi, sin

from level_kit import words, bled, rounded, ALARM, AMBER, COLD, DOWN, FIRE, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, STEPS, Map, cable, stain, torn, trail

m = Map(112, 107)
rect = m.rect

HEAT = [1.0, 0.72, 0.52]
legend = {
    "#": {"solid": True},
    "F": {"solid": True, "wall": "wall_furnace"},
    "H": {"solid": True, "wall": "wall_basalt"},
    "a": {"floor": 3, "ceil": 6.2, "light": [0.95, 0.82, 0.7], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "d": {"floor": 3, "door": {"to": 5.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "k": {"floor": 3, "ceil": 5.8, "light": [0.9, 0.62, 0.46], "fx": "flicker", "wall": "wall_girder", "floor_tex": "floor_grate"},
    # the casting hall: three terraces and a river of slag
    "A": {"floor": 3, "ceil": 9, "light": [0.92, 0.74, 0.62], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "B": {"floor": 1.5, "ceil": 9, "light": [0.84, 0.62, 0.5], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "E": {"floor": 0, "ceil": 9, "light": [0.92, 0.62, 0.46], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "l": {"floor": 1.5, "ceil": 9, "light": [1.2, 1.0, 0.8], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "s": {"stairs": {"dir": "x-", "from": 1.5, "to": 3}, "ceil": 9, "light": 0.85, "riser": "riser"},
    "t": {"stairs": {"dir": "x-", "from": 0, "to": 1.5}, "ceil": 9, "light": 0.85, "riser": "riser"},
    "f": {"floor": -0.5, "ceil": 9, "light": [1.5, 0.85, 0.4], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "j": {"floor": 0, "ceil": 9, "light": [1.2, 0.8, 0.5], "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "c": {"floor": 0.95, "ceil": 9, "light": [0.95, 0.7, 0.55], "riser": "crate", "floor_tex": "crate"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    # the cooling chamber: a ring above, the card on a pillar in the slag
    "C": {"floor": 0, "ceil": 8, "light": [0.9, 0.8, 0.76], "wall": "wall_girder", "riser": "wall_girder", "floor_tex": "floor_slab"},
    "M": {"floor": 0, "ceil": 8, "light": [1.05, 0.98, 0.9], "wall": "wall_girder", "floor_tex": "floor_slab", "ceil_tex": "ceil_lamp"},
    "N": {"floor": 3.2, "ceil": 8, "light": [0.98, 0.88, 0.82], "wall": "wall_girder", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "g": {"floor": -0.5, "ceil": 8, "light": [1.5, 0.85, 0.4], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "L": {"floor": 0, "ceil": 8, "lift": {"to": 3.2, "speed": 2.2, "wait": 3}, "light": 1.0, "wall": "wall_girder",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    # down to the armoury
    "R": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_red", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -2.5}, "ceil": 3, "light": [0.9, 0.5, 0.36], "fx": "flicker", "wall": "wall_basalt", "riser": "riser"},
    "r": {"floor": -2.5, "ceil": 1, "light": [0.95, 0.86, 0.74], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "V": {"floor": -2.5, "ceil": 1, "light": [1.2, 1.1, 0.95], "wall": "wall_girder", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "Q": {"floor": -2.5, "ceil": 0.3, "lift": {"to": -6.5, "speed": 2.6, "wait": 2.5}, "light": 1.0, "wall": "wall_furnace",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    "u": {"floor": -6.5, "ceil": -3.9, "light": [1.0, 0.6, 0.4], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    # the shambles: islands in the slag, what hangs there was brought down for the warden
    "z": {"floor": -2.5, "door": {"to": 0.1, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "J": {"floor": -2.5, "ceil": 3.5, "light": [0.42, 0.44, 0.52], "wall": "wall_metal", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "i": {"floor": -3.0, "ceil": 3.5, "light": [0.6, 0.4, 0.4], "fx": "pulse", "wall": "wall_metal", "riser": "wall_girder", "floor_tex": "ichor", "hurt": 18},
    "6": {"floor": -1.8, "ceil": 3.5, "light": [0.7, 0.68, 0.72], "wall": "wall_metal", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "*": {"floor": -2.5, "ceil": 3.5, "light": [1.2, 0.9, 0.5], "throw": 9.5, "riser": "wall_hazard", "floor_tex": "floor_pad"},
    "W": {"floor": -0.8, "ceil": 3.5, "light": [0.8, 0.7, 0.6], "wall": "wall_metal", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    # the warden's hall
    # what sinks and burns at the end
    "S": {"floor": -6.5, "ceil": 2, "light": [0.95, 0.6, 0.44], "lift": {"to": -6.85, "speed": 0.5, "wait": 1e9, "trap": "boss_2"}, "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "floor_iron", "header": "wall_basalt"},
    "y": {"floor": -6.5, "ceil": 2, "light": [0.95, 0.6, 0.44], "wall": "wall_basalt", "floor_tex": "floor_iron", "header": "wall_basalt"},
    "Y": {"floor": -6.5, "ceil": 2, "light": [1.3, 0.95, 0.7], "wall": "wall_basalt", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "h": {"floor": -7.0, "ceil": 2, "light": [1.6, 0.9, 0.42], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "1": {"floor": -5.95, "ceil": 2, "light": [1.0, 0.7, 0.54], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "2": {"floor": -5.4, "ceil": 2, "light": [1.1, 0.85, 0.7], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "]": {"floor": -6.5, "door": {"to": -3.5, "speed": 1.6, "wait": 1e9, "trap": "boss_dead"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "x": {"floor": -6.5, "ceil": -3, "light": [0.8, 1.0, 0.9], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "e": {"floor": -6.5, "ceil": -3, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_girder", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_basalt", "floor_tex": "floor_grate"},
    "{": {"floor": 3.2, "door": {"to": 5.8, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_grate"},
    "(": {"floor": -6.5, "door": {"to": -3.9, "speed": 3.2, "wait": 1e9, "trap": "boss_1"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_grate"},
    ")": {"floor": -6.5, "door": {"to": -3.9, "speed": 3.2, "wait": 1e9, "trap": "boss_2"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_grate"},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    "n": {"floor": 3.2, "ceil": 6, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    "b": {"floor": -6.5, "ceil": -3.7, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    # secrets
    "!": {"floor": 3, "door": {"to": 5.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "?": {"floor": 3, "door": {"to": 5.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_basalt", "floor_tex": "floor_slab"},
    "&": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "%": {"floor": -2.5, "door": {"to": 0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "o": {"floor": 3, "ceil": 5.6, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "O": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "0": {"floor": -2.5, "ceil": 0.2, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
}
legend.update({
    "α": {"floor": 3, "ceil": 7, "light": [0.85, 0.62, 0.48], "wall": "wall_girder", "floor_tex": "floor_iron", "riser": "riser"},
    "β": {"stairs": {"dir": "z-", "from": 1.5, "to": 3}, "ceil": 7, "light": [0.9, 0.62, 0.45], "wall": "wall_girder", "riser": "riser"},
    "γ": {"floor": 1.5, "ceil": 7, "light": [0.9, 0.6, 0.42], "wall": "wall_basalt", "floor_tex": "floor_iron", "riser": "wall_hazard"},
    "δ": {"floor": 1.0, "ceil": 7, "light": [1.5, 0.7, 0.3], "fx": "pulse", "wall": "wall_basalt", "floor_tex": "slag", "hurt": 18, "riser": "wall_basalt"},
    "ε": {"floor": 1.5, "ceil": 4.3, "light": [0.8, 0.6, 0.5], "wall": "wall_girder", "floor_tex": "floor_grate"},
    "ζ": {"floor": 1.5, "door": {"to": 4.1, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "η": {"floor": 1.5, "door": {"to": 4.0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal", "header": "wall_basalt", "floor_tex": "floor_slab"},
    "θ": {"floor": 1.5, "ceil": 4.1, "light": [0.75, 1.15, 0.9], "wall": "wall_metal", "floor_tex": "floor_lift"},
})

# ---------- laid out anew, wide enough for a crowd ----------

for kind in legend.values():
    if kind.get("ceil") == 9:
        kind["ceil"] = 12
    elif kind.get("ceil") == 8:
        kind["ceil"] = 10
    elif kind.get("ceil") == 7:
        kind["ceil"] = 8
    elif kind.get("ceil") == 3.5:
        kind["ceil"] = 4.5
legend["r"]["ceil"] = legend["V"]["ceil"] = 1.8
for letter in "SyYh12":  # over the warden's hall rises a vault
    legend[letter]["ceil"] = 5
GLOW = {"heat": 14, "fx": "heat", "light": [0.62, 0.2, 0.09], "wall": "wall_basalt", "riser": "wall_hazard", "floor_tex": "floor_grate"}
legend.update({
    # plates over the furnaces
    "κ": {"floor": 0, "ceil": 12, **GLOW},
    "λ": {"floor": 1.5, "ceil": 12, **GLOW},
    "μ": {"floor": 1.5, "ceil": 8, **GLOW},
    "ν": {"floor": 0, "ceil": 10, **GLOW},
    "ξ": {"floor": -6.5, "ceil": 5, "heat": 14, "fx": "heat", "light": [0.62, 0.2, 0.09], "wall": "wall_basalt", "floor_tex": "floor_grate", "header": "wall_basalt"},
    # ingots and crates to climb
    "π": {"floor": 2.2, "ceil": 12, "light": [0.95, 0.7, 0.55], "riser": "crate", "floor_tex": "crate"},
    "σ": {"floor": 0.7, "ceil": 10, "light": [0.95, 0.8, 0.7], "riser": "crate", "floor_tex": "crate"},
    "ρ": {"floor": 0.5, "ceil": 12, "light": [0.95, 0.7, 0.55], "riser": "wall_girder", "floor_tex": "floor_lift"},
})

legend.update({
    # before the hall it is quiet: the changing room, the master, the smithy where his armour was made; off the hall the coal
    "τ": {"floor": 3, "ceil": 6, "light": [0.62, 0.56, 0.52], "wall": "wall_metal", "floor_tex": "floor_slab"},
    "υ": {"floor": 3, "ceil": 5.8, "light": [0.62, 0.54, 0.46], "wall": "wall_girder", "floor_tex": "floor_slab"},
    "φ": {"floor": 3, "ceil": 6.6, "light": [0.66, 0.5, 0.4], "wall": "wall_basalt", "floor_tex": "floor_iron"},
    "χ": {"floor": 3, "ceil": 6.4, "light": [0.5, 0.42, 0.38], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    # the mill has iron walls, the store of the sheets lighter ones
    "ψ": {**legend["γ"], "light": [0.95, 0.72, 0.56], "wall": "wall_girder"}, "ω": {**legend["γ"], "light": [0.8, 0.72, 0.68], "wall": "wall_metal", "floor_tex": "floor_slab"},
    # the pumps, the valves, the watch over the pool
    "Γ": {"floor": 0, "ceil": 4.2, "light": [0.62, 0.62, 0.64], "wall": "wall_girder", "floor_tex": "floor_slab"},
    "Θ": {"floor": 3.2, "ceil": 6.2, "light": [0.62, 0.64, 0.68], "wall": "wall_metal", "floor_tex": "floor_iron"},
    "Λ": {"floor": 3.2, "door": {"to": 5.8, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
})

# the lift, the corridor with the clock, and what lies along it
rect("a", 3, 33, 7, 37)
rect("d", 8, 34, 8, 35)
rect("k", 9, 20, 11, 38)
rect("d", 9, 19, 10, 19)
rect("τ", 5, 9, 15, 18)
rect("d", 16, 12, 16, 13)
rect("υ", 17, 9, 24, 17)
rect("d", 20, 18, 21, 18)
rect("φ", 15, 19, 24, 30)
rect("#", 15, 19, 15, 19)  # else its corner opens into the washroom
rect("d", 25, 25, 25, 26)
# the casting hall
rect("A", 26, 14, 33, 50)
rect("B", 34, 14, 45, 50)
rect("E", 46, 14, 69, 50)
for x, z in ((39, 17), (39, 47), (36, 32)):
    rect("l", x, z, x + 1, z + 1)
rect("s", 34, 19, 36, 23)
rect("s", 34, 41, 36, 45)
rect("t", 46, 26, 48, 30)
rect("t", 46, 44, 48, 47)
rect("f", 55, 14, 58, 50)
rect("j", 55, 19, 58, 21)
rect("j", 55, 41, 58, 43)
rect("κ", 48, 31, 51, 36)
rect("κ", 62, 28, 67, 36)
rect("λ", 39, 30, 43, 35)
for x0, z0, x1, z1, letter in ((62, 17, 64, 17, "c"), (66, 47, 67, 48, "c"), (47, 34, 47, 36, "c"), (52, 48, 53, 48, "c"), (38, 16, 39, 16, "π"), (44, 26, 44, 28, "π"), (38, 48, 38, 49, "π")):
    rect(letter, x0, z0, x1, z1)
rect("d", 25, 42, 25, 43)
rect("χ", 14, 38, 24, 48)
# the pumps, then the round chamber: a ring above, the card in the middle of the slag
rect("Δ", 70, 30, 70, 33)
legend["Δ"] = {**legend["D"], "door": {"to": 3.2, "speed": 4, "wait": 3.5}}
rect("Γ", 71, 27, 79, 36)
rect("Γ", 80, 30, 81, 32)
rect("C", 82, 23, 99, 40)
rect("N", 82, 23, 99, 25)
rect("N", 97, 26, 99, 40)
rect("N", 89, 30, 92, 33)
rect("N", 93, 31, 96, 32)
rect("L", 85, 26, 86, 27)
rect("ν", 86, 38, 90, 39)
rect("Λ", 90, 22, 91, 22)
rect("Θ", 86, 13, 96, 21)
rect("Γ", 87, 41, 88, 41)
rect("Γ", 84, 42, 94, 50)
# the armoury: two stores, between them the cage
rect("R", 61, 51, 64, 51)
rect("v", 61, 52, 64, 56)
for x0, x1 in ((50, 57), (59, 67), (69, 76)):
    rect("r", x0, 57, x1, 68)
rect("r", 58, 61, 58, 63)
rect("r", 68, 61, 68, 63)
rect("Q", 62, 69, 63, 70)
rect("u", 62, 71, 63, 73)
# the shambles: where they hang, the pit, the butcher's own room
rect("z", 77, 61, 77, 64)
rect("J", 78, 57, 86, 67)
rect("J", 87, 61, 87, 64)
rect("J", 88, 57, 99, 70)
rect("i", 90, 57, 97, 70)
for x0, z0, x1, z1 in ((91, 59, 92, 60), (92, 63, 94, 64), (90, 67, 92, 68), (95, 60, 97, 61), (95, 66, 96, 67)):
    rect("6", x0, z0, x1, z1)
rect("J", 100, 61, 100, 64)
rect("J", 101, 57, 109, 70)
rect("W", 105, 57, 109, 60)
rect("*", 106, 62, 107, 63)
# the warden's hall
rect("y", 43, 74, 82, 99)
for x, z in ((47, 76), (77, 76), (47, 96), (77, 96), (62, 79), (62, 90)):
    rect("Y", x, z, x + 1, z + 1)
rect("1", 49, 83, 52, 86)
rect("2", 50, 84, 51, 85)
rect("1", 73, 83, 76, 86)
rect("2", 74, 84, 75, 85)
for x, z, a, b in ((60, 81, 65, 81), (60, 88, 65, 88), (57, 83, 57, 86), (68, 83, 68, 86)):
    rect("S", x, z, a, b)
rect("ξ", 44, 87, 47, 92)
rect("ξ", 78, 87, 81, 92)
rect("]", 62, 100, 63, 100)
rect("x", 59, 101, 66, 104)
rect("e", 62, 102, 63, 103)
# closets
rect("[", 62, 13, 63, 13)
rect("m", 60, 9, 65, 12)
rect("[", 74, 37, 75, 37)
rect("m", 71, 38, 79, 42)
rect("{", 100, 31, 100, 32)
rect("n", 101, 28, 105, 34)
for door, z in (("(", 81), (")", 88)):
    rect(door, 42, z, 42, z + 1)
    rect("b", 38, z - 1, 41, z + 2)
    rect(door, 83, z, 83, z + 1)
    rect("b", 84, z - 1, 87, z + 2)
# the rolling mill: the ingots, down the stairs to the rollers, the hammer beside them, the sheets behind, and up to the middle floor
rect("d", 32, 51, 33, 51)
rect("α", 22, 52, 33, 60)
rect("β", 25, 61, 27, 63)
rect("ψ", 18, 64, 33, 75)
rect("μ", 27, 65, 30, 68)
rect("γ", 17, 68, 17, 70)
rect("γ", 5, 64, 16, 74)
rect("ω", 24, 76, 26, 76)
rect("ω", 20, 77, 31, 86)
rect("ε", 34, 69, 36, 71)
rect("ε", 37, 52, 39, 71)
rect("ζ", 37, 51, 39, 51)
# secrets: by the clock, off the upper terrace, behind the valves, by the armoury, behind the hammer
rect("!", 8, 25, 8, 26)
rect("o", 2, 22, 7, 28)
rect("?", 32, 13, 33, 13)
rect("o", 29, 8, 36, 12)
rect("&", 95, 45, 95, 46)
rect("O", 96, 43, 102, 48)
rect("%", 49, 62, 49, 63)
rect("0", 43, 60, 48, 65)
rect("η", 8, 75, 9, 75)
rect("θ", 5, 76, 13, 80)

# ---------- round and slanting walls ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(3, 33, 7, 37, 1, 0, 0, 1, flat=True)
room(26, 14, 69, 50, 5, 6, 5, 5)
room(82, 23, 99, 40, 3, 4, 5, 4)
room(50, 57, 57, 68, 2, 0, 0, 2, flat=True)
room(69, 57, 76, 68, 0, 2, 2, 0, flat=True)
room(101, 57, 109, 70, 0, 3, 3, 0)
room(43, 74, 82, 99, 7, 7, 7, 7)
room(15, 19, 24, 30, 0, 0, 0, 2, flat=True)
room(5, 64, 16, 74, 3, 0, 0, 3)
room(20, 77, 31, 86, 0, 0, 2, 2, flat=True)
m.pool(57, 32, 4.4, "f", "E")  # the ladle pours into the middle of the river
m.pool(91, 32, 5.4, "g", "C")
m.pool(63, 85, 3.0, "h", "y")
m.pool(10.5, 69.0, 2.1, "δ", "γ")
FURNACES = ((51.5, 21.5, 1.7, 0), (51.5, 39.5, 1.7, 0), (65.5, 23.5, 2.2, 0), (65.5, 43.5, 2.2, 0))
for x, z, r in ((29.5, 20.5, 1.5), (29.5, 38.5, 1.5), (40.5, 23.5, 1.5), (40.5, 41.5, 1.5), *[f[:3] for f in FURNACES]):
    m.column(x, z, r, legend, "F", "wall_furnace")
for x, z, r in ((55, 80, 1.4), (71, 80, 1.4), (55, 90, 1.4), (71, 90, 1.4)):
    m.column(x, z, r, legend, "H", "wall_girder")

E, W, S, N = 90, -90, 0, 180  # where the dead look

things = [
    # the lift and the corridor: the shift went in and stamped its cards
    ["med", 3.3, 36.4], ["extinguisher", 7.7, 36.6, W], ["bones", 6.6, 33.8], ["medkit_small", 4.0, 33.8],
    ["soldier_dying", 10.4, 38.7, "last_forge", N], ["soldier_back", 10.6, 29.0, "shells", 160], ["bones", 9.6, 22.4], ["bullets", 11.5, 21.0], ["box", 11.4, 33.6, "shells"],
    ["armor", 3.0, 23.0], ["medkit", 5.0, 22.8], ["cells", 3.0, 27.6], ["bones", 6.4, 27.8],
    # the changing room
    ["locker", 7.4, 9.3], ["locker", 8.3, 9.3, "bullets"], ["locker", 9.2, 9.3], ["locker", 10.1, 9.3, "medkit"], ["locker", 11.0, 9.3], ["bench", 13.4, 18.5, 180], ["soldier_sits", 6.6, 18.7, "scrap", N], ["bones", 14.6, 12.0], ["shells", 5.6, 9.8],
    # the master's
    ["board", 20.4, 9.35, "board_forge", 0], ["terminal", 17.6, 10.2, "forge1"], ["doctor_back", 22.4, 14.6, "note:note_growth", 70], ["locker", 17.4, 14.6, "armor"], ["bullets", 24.4, 9.6], ["med", 24.7, 11.4],
    # the smithy
    ["soldier_sits", 20.4, 30.7, "note:note_harness", N], ["medkit", 24.4, 30.4], ["shells", 15.6, 24.4], ["brazier", 18.0, 21.4], ["bones", 22.0, 27.0],
    # the casting hall: they stand on every step
    ["hunter", 31.4, 17.0, 90], ["crawler", 28.6, 44.0, -90], ["crawler", 31.6, 47.4, -110, "23"], ["crawler", 30.6, 33.4, 180], ["shooter", 43.0, 21.0, 180], ["crawler", 38.0, 27.6, 180], ["shooter", 38.6, 45.6, -150, "23"], ["lurker", 44.0, 38.4, 180],
    ["brute", 62.0, 25.0, 180, "a"], ["shooter", 67.6, 31.6, 180, "a"], ["hunter", 52.0, 26.0, 180], ["hunter", 52.0, 44.6, 150, "23"], ["caller", 67.0, 48.0, 180, "a"], ["crawler", 61.0, 46.0, 180, "a"], ["crawler", 66.0, 19.0, 180, "3a"], ["moth", 57.0, 31.0, 180, "a"], ["moth", 57.0, 37.0, 180, "23"], ["shooter", 60.6, 16.0, 150, "a"],
    ["gun_shotgun", 27.8, 29.6], ["gun_burner", 36.0, 15.0], ["fuel", 37.0, 17.6], ["shells", 27.4, 31.4], ["medkit", 43.6, 15.4], ["bullets", 35.0, 48.8], ["shells", 47.0, 49.0], ["cells", 68.8, 15.4], ["medkit_small", 68.8, 49.6], ["medkit", 53.0, 15.4, "1"], ["grenades", 68.6, 26.0], ["armor", 34.6, 16.4], ["shells", 42.4, 27.4], ["medkit", 35.0, 47.4],
    ["barrel", 31.4, 49.8], ["barrel", 26.8, 36.0], ["barrel", 44.6, 48.6], ["barrel", 60.0, 49.6], ["barrel", 69.2, 40.6], ["box", 34.5, 18.4, "bullets"], ["box", 45.0, 40.4], ["box", 69.2, 37.0, "shells"], ["brazier", 47.4, 15.4], ["brazier", 69.0, 46.0], ["ammo", 26.2, 23.0], ["med", 26.2, 40.0],
    ["generator", 67.0, 15.4, 0], ["cart", 44.6, 17.0, 90], ["pallet", 27.6, 47.4, 90],
    ["canister", 34.6, 38.4], ["canister", 34.6, 39.1], ["canister", 45.2, 20.0], ["canister", 48.6, 14.8], ["canister", 49.4, 14.8], ["canister", 62.0, 49.8], ["canister", 69.2, 22.0],
    ["soldier_back", 31.0, 27.4, "bullets", 70], ["soldier_face", 41.0, 32.6, "", 20], ["soldier_half", 52.4, 32.0, "scrap", W], ["soldier_sits", 38.7, 23.5, "note:note_plates", W], ["doctor_sits", 40.4, 43.31, "scrap", S], ["soldier_sits", 63.0, 23.4, "shells", W], ["doctor_back", 61.0, 42.0, "", 60], ["overturned", 37.4, 29.0, 30],
    ["armor_big", 30.4, 11.0], ["gun_launcher", 35.4, 9.4], ["shells", 33.0, 9.0], ["bullets", 34.2, 9.0], ["medkit", 31.4, 9.0], ["part", 36.0, 11.4],
    # the coal: it is dark, and something lies in it
    ["lurker", 17.0, 45.0, 0], ["crawler", 20.6, 40.6, 0, "r"], ["burster", 16.6, 41.6, 0, "23"], ["cells", 14.8, 47.8], ["grenades", 19.4, 38.8], ["medkit", 15.0, 38.8], ["soldier_half", 21.4, 45.6, "shells", 110], ["bones", 18.6, 42.8], ["barrel", 24.4, 40.8], ["barrel", 23.9, 48.2],
    # the mill
    ["checkpoint", 38.4, 60.6, -90], ["recorder", 30.4, 86.5, "tape_34", 180],
    ["pallet", 22.6, 53.0, 90], ["pallet", 22.6, 54.4, 90], ["barrel", 32.8, 59.6], ["locker", 25.4, 52.3, "shells"], ["locker", 26.3, 52.3, "armor"], ["med", 33.7, 56.0], ["cart", 28.0, 56.6, 80], ["soldier_back", 30.6, 57.4, "scrap", 30], ["crawler", 24.0, 58.4, -90], ["shooter", 31.0, 54.6, 90, "23"],
    ["crawler", 21.0, 67.0, -90], ["shooter", 31.8, 73.4, 180], ["hunter", 20.0, 73.0, -60], ["warder", 24.0, 70.0, -90, "3"], ["soldier_face", 26.4, 71.4, "", 200], ["generator", 32.4, 65.4, 270], ["medkit", 19.0, 65.0], ["canister", 18.5, 71.6], ["canister", 29.4, 75.4], ["bones", 30.0, 70.6],
    ["brute", 8.0, 66.4, 60, "23"], ["crawler", 13.4, 72.4, 0], ["moth", 11.0, 66.0, 0], ["doctor_sits", 5.3, 70.6, "note:note_mill", E], ["soldier_back", 13.6, 71.6, "bullets", 100], ["shells", 6.4, 66.4], ["grenades", 14.8, 73.8], ["brazier", 12.4, 64.9], ["canister", 16.4, 73.6],
    ["crawler", 23.0, 83.0, -90, "r"], ["shooter", 29.6, 80.0, 200], ["burster", 21.8, 79.4, -60], ["medkit", 21.0, 84.0], ["bullets", 31.0, 78.0], ["cells", 28.6, 86.2], ["doctor_nailed", 23.6, 86.82, "", N], ["body_bag", 26.0, 86.4, "scrap", 180], ["pallet", 20.6, 80.6, 90],
    ["hunter", 38.4, 66.0, -90], ["bones", 37.6, 57.0], ["shells", 39.4, 53.0],
    ["armor_big", 12.4, 79.4], ["cells", 6.0, 79.6], ["grenades", 12.6, 77.0], ["fuel", 6.0, 77.0],
    # the pumps and the cooling chamber
    ["checkpoint", 72.8, 31.9, 0], ["doctor_sits", 76.0, 27.3, "note:note_cooling", S], ["crawler", 77.4, 34.6, 180], ["moth", 74.0, 29.0, 180, "23"], ["medkit", 71.8, 35.8], ["shells", 79.4, 29.4], ["med", 71.3, 28.6], ["bottle", 79.5, 35.0], ["bottle", 79.5, 36.4], ["box", 71.5, 27.5, "cells"],
    ["crawler", 84.0, 37.0, -120], ["hunter", 95.4, 38.4, 180], ["moth", 91.0, 27.6, 180, "3a"], ["shooter", 98.6, 28.4, 180], ["brute", 98.0, 37.0, 180, "23a"], ["crawler", 84.4, 29.0, 180, "23"], ["shooter", 93.4, 24.0, 180, "a"],
    ["key_red", 90.6, 32.0], ["medkit", 83.2, 35.4], ["shells", 95.6, 27.6], ["bullets", 98.6, 25.0], ["brazier", 83.0, 28.6], ["barrel", 95.8, 35.8], ["soldier_back", 84.0, 32.4, "shells", 80], ["doctor_face", 95.0, 32.0, "", W], ["soldier_sits", 92.5, 33.0, "", N], ["bones", 94.0, 39.4],
    ["terminal", 87.4, 13.4, "forge2"], ["console", 88.9, 13.4], ["console", 90.1, 13.4], ["console", 91.3, 13.4], ["rack", 86.5, 16.6], ["rack", 86.5, 17.6], ["gun_rifle", 95.6, 14.4], ["bullets", 95.8, 15.8], ["grenades", 86.8, 21.0], ["soldier_half", 93.0, 17.0, "scrap", 20], ["doctor_back", 89.4, 15.8, "", 200], ["hunter", 94.6, 19.6, 180], ["locker", 96.6, 19.0, "medkit"], ["bones", 88.0, 20.0],
    ["crawler", 92.0, 48.4, -120], ["burster", 86.0, 48.6, -60], ["shooter", 93.0, 44.0, 180, "23"], ["generator", 84.6, 46.0, 90], ["generator", 84.6, 47.6, 90], ["medkit", 93.8, 49.8], ["fuel", 85.0, 50.0], ["cells", 90.0, 50.0], ["soldier_back", 90.4, 46.0, "bullets", 60], ["barrel", 88.2, 50.2], ["canister", 94.4, 48.0], ["bottle", 94.6, 43.0],
    ["brute", 76.0, 40.6, -90], ["crawler", 74.0, 40.0, -90, "23"], ["hunter", 62.0, 11.0, 90], ["shooter", 63.6, 10.6, 90, "23"], ["hunter", 102.4, 31.4, 180], ["crawler", 103.6, 32.6, 180], ["shooter", 104.0, 30.0, 180, "3"],
    ["gun_lance", 99.0, 45.6], ["cells", 101.4, 44.0], ["cells", 101.4, 47.6], ["medkit", 97.0, 47.8], ["part", 97.0, 44.0],
    # the armoury: everything for what waits below
    ["hunter", 73.0, 60.0, 180], ["shooter", 74.0, 66.0, -160], ["crawler", 52.0, 65.6, -60], ["crawler", 56.0, 59.4, 0, "23"], ["brute", 53.0, 60.0, 0, "3"],
    ["shells", 52.6, 68.0], ["shells", 54.0, 68.0], ["bullets", 55.4, 68.0], ["bullets", 71.0, 68.0], ["cells", 72.6, 68.0], ["cells", 75.8, 60.0], ["grenades", 60.0, 67.3], ["fuel", 66.6, 67.3], ["grenades", 70.0, 57.8], ["medkit", 74.0, 57.8], ["medkit", 52.4, 57.8], ["armor", 56.8, 57.8],
    ["med", 59.3, 58.6], ["ammo", 67.7, 58.6], ["bones", 65.6, 66.0], ["locker", 71.6, 57.3, "shells"], ["locker", 72.5, 57.3], ["rack", 54.2, 57.5], ["rack", 55.2, 57.5], ["generator", 50.6, 66.0, 90], ["pallet", 57.2, 66.6, 270], ["pallet", 69.8, 66.4, 90],
    ["soldier_sits", 59.3, 65.6, "note:note_cage", E], ["soldier_back", 63.0, 60.0, "scrap", 200], ["soldier_face", 71.6, 62.6, "", 100], ["overturned", 60.4, 59.8, 100], ["overturned", 66.0, 60.4, 250],
    ["double", 44.0, 64.4], ["armor_big", 44.4, 61.4], ["medkit", 46.0, 61.0], ["bullets", 47.4, 64.6], ["cells", 45.6, 64.6],
    # the shambles
    ["hung", 84.6, 59.0], ["hung", 80.4, 66.4], ["hung", 92.0, 59.6], ["hung", 93.4, 64.0], ["hung", 96.4, 61.0], ["hung", 91.4, 68.0], ["hung", 103.0, 68.4], ["bones", 81.0, 64.0], ["bones", 104.6, 67.0], ["brazier", 78.8, 57.8], ["brazier", 108.6, 65.6], ["barrel", 85.8, 66.8], ["box", 78.6, 66.8, "shells"], ["gurney", 82.6, 60.4, 20],
    ["crawler", 85.4, 62.4, 180, "a"], ["crawler", 85.0, 58.4, 180], ["moth", 94.0, 66.0, 180], ["warder", 98.6, 68.0, 180, "23"], ["shooter", 107.0, 58.6, 180], ["burster", 104.0, 68.0, 180], ["crawler", 107.4, 67.6, 180, "3"], ["lurker", 98.8, 58.8, 180],
    ["armor_big", 108.6, 58.8], ["medkit", 106.0, 57.8], ["grenades", 108.6, 60.0], ["cells", 96.4, 60.6], ["bullets", 91.0, 67.6], ["shells", 92.0, 60.0], ["medkit", 101.8, 69.8],
    ["doctor_nailed", 80.8, 57.18, "", S], ["soldier_sits", 101.3, 59.0, "note:note_shambles", E], ["soldier_half", 81.0, 62.4, "", 80], ["body_bag", 82.6, 67.4, "", S], ["body_bag", 83.8, 67.4, "scrap", S], ["body_bag", 104.0, 70.4, "", 180], ["doctor_back", 104.6, 65.2, "", 120], ["table", 104.4, 61.6, 0],
    # the warden and those it calls
    ["checkpoint", 63.0, 75.4, 90], ["warden", 62.5, 91.6, -90],
    ["crawler", 39.6, 81.6, 0], ["crawler", 40.4, 82.6, 0], ["crawler", 85.6, 81.6, 180], ["crawler", 86.4, 82.6, 180, "23"], ["shooter", 39.0, 82.6, 0, "3"], ["lurker", 40.4, 88.6, 0], ["hunter", 85.4, 88.6, 180, "23"], ["crawler", 39.4, 89.6, 0, "23"], ["crawler", 86.4, 89.4, 180], ["shooter", 86.6, 88.2, 180, "3"],
    ["medkit", 50.9, 84.9], ["medkit", 74.9, 84.9], ["shells", 44.0, 75.0], ["shells", 81.8, 98.8], ["bullets", 81.8, 75.0], ["bullets", 44.0, 98.8], ["cells", 57.6, 98.6], ["cells", 68.4, 98.6], ["medkit", 81.6, 81.4, "12"], ["medkit", 44.0, 85.4, "1"], ["shells", 62.9, 80.6], ["grenades", 44.0, 81.4], ["grenades", 81.6, 85.4], ["bullets", 62.9, 89.6], ["medkit", 38.8, 81.0], ["medkit", 86.8, 90.6],
    ["barrel", 46.0, 79.0], ["barrel", 79.6, 78.0], ["barrel", 46.0, 94.6], ["barrel", 79.6, 94.6], ["brazier", 58.6, 81.6], ["brazier", 67.4, 81.6], ["brazier", 58.6, 88.4], ["brazier", 67.4, 88.4], ["ammo", 43.8, 84.0], ["ammo", 82.2, 84.0], ["bones", 55.0, 85.4], ["bones", 70.4, 85.0], ["bones", 62.4, 93.4], ["bottle", 72.5, 98.5], ["bottle", 49.5, 97.6],
    ["canister", 49.0, 80.0], ["canister", 76.0, 80.4], ["canister", 49.0, 94.4], ["canister", 76.0, 94.4], ["canister", 56.4, 76.0], ["canister", 69.6, 76.0],
    ["soldier_headless", 60.0, 78.4, "scrap", 40], ["soldier_sits", 54.9, 81.31, "shells", S], ["soldier_sits", 71.0, 88.71, "", N], ["soldier_face", 69.0, 94.0, "bullets", 130], ["soldier_half", 53.6, 96.0, "", 200], ["doctor_nailed", 57.0, 74.18, "", S], ["doctor_nailed", 69.0, 74.18, "", S],
]


# ---------- 28.12.2026: twice as large, nothing of the old moves: east of the shambles the lake of slag, north of it the hall of the
# moulds with the winch that lets the cage go, south of it the chambers where metal was poured on people; below the mill the sinter ----------
m.grid = [[*row, *["#"] * 50] for row in m.grid]
m.w = len(m.grid[0])
BASALT = {"wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "floor_iron"}
legend.update({
    "к": {"floor": -2.5, "ceil": 1.0, "light": [0.7, 0.54, 0.46], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "о": {"floor": -2.5, "ceil": 9.5, "light": [0.95, 0.62, 0.44], **BASALT},
    "ж": {"floor": -3.0, "ceil": 9.5, "light": [1.5, 0.85, 0.4], "fx": "pulse", **BASALT, "floor_tex": "slag", "hurt": 18},
    "ъ": {"floor": -2.5, "ceil": 9.5, "heat": 14, "fx": "heat", "light": [0.62, 0.2, 0.09], **BASALT, "floor_tex": "floor_grate"},
    "ф": {"floor": -2.5, "ceil": 7.5, "light": [1.2, 0.92, 0.74], "wall": "wall_girder", "riser": "wall_hazard", "floor_tex": "floor_iron"},
    "ю": {"floor": -3.0, "ceil": 7.5, "light": [1.5, 0.85, 0.4], "fx": "pulse", "wall": "wall_girder", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "П": {"floor": -1.0, "ceil": 7.5, "light": [1.2, 0.94, 0.76], "wall": "wall_girder", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "л": {"stairs": {"dir": "x+", "from": -2.5, "to": -1.0}, "ceil": 7.5, "light": 0.8, "wall": "wall_girder", "riser": "riser"},
    "ч": {"floor": -2.5, "ceil": 1.8, "light": [1.25, 0.86, 0.66], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    "й": {"solid": True, "wall": "wall_switch", "switch": {"id": "crane", "say": "ЛЕБЁДКА ПОШЛА. КЛЕТЬ СВОБОДНА"}},
    "щ": {"floor": -2.5, "door": {"to": 0.1, "speed": 1.6, "wait": 1e9, "trap": "crane", "shown": True}, "light": 0.7, "wall": "wall_metal", "header": "wall_furnace", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
})
rect("#", 59, 68, 67, 68)
rect("щ", 62, 68, 63, 68)
# from the shambles to the lake
rect("z", 110, 62, 110, 63)
rect("к", 111, 61, 114, 64)
rect("z", 115, 62, 115, 63)
rect("о", 116, 46, 159, 85)
rect("ж", 124, 54, 151, 77)
rect("о", 132, 60, 143, 71)
rect("о", 124, 64, 131, 67)
rect("о", 144, 64, 151, 67)
rect("о", 136, 54, 139, 59)
rect("о", 136, 72, 139, 77)
rect("ъ", 118, 53, 121, 56)
rect("ъ", 154, 74, 157, 77)
m.carve(rounded(116, 46, 160, 86, 8, 8, 8, 8), (116, 46, 159, 85), legend)
for x, z, r in ((121.0, 59.8, 1.4), (121.0, 72.0, 1.4), (155.0, 59.8, 1.4), (155.0, 70.6, 1.4), (130.0, 50.2, 1.5), (146.0, 50.2, 1.5), (130.0, 81.6, 1.5), (146.0, 81.6, 1.5)):
    m.column(x, z, r, legend, "F", "wall_furnace")
# the hall of the moulds
rect("z", 137, 45, 138, 45)
rect("к", 136, 43, 139, 44)
rect("ф", 116, 10, 158, 42)
rect("ю", 129, 14, 131, 38)
rect("ф", 129, 19, 131, 21)
rect("ф", 129, 31, 131, 33)
rect("П", 149, 16, 158, 36)
rect("л", 146, 22, 148, 24)
rect("л", 146, 30, 148, 32)
rect("й", 159, 26, 159, 26)
m.carve(rounded(116, 10, 159, 43, 6, 6, 0, 6), (116, 10, 158, 42), legend)
for x, z, r in ((123.0, 19.0, 1.3), (123.0, 34.0, 1.3), (138.6, 17.0, 1.4), (138.6, 35.6, 1.4)):
    m.column(x, z, r, legend, "F", "wall_furnace")
# the chambers
rect("z", 124, 86, 125, 86)
rect("к", 124, 87, 125, 87)
rect("ч", 116, 88, 131, 103)
rect("z", 132, 95, 132, 96)
rect("ч", 133, 94, 133, 97)
rect("ч", 134, 88, 151, 103)
rect("#", 142, 88, 142, 98)
rect("z", 147, 86, 148, 86)
rect("к", 147, 87, 148, 87)
m.carve(rounded(116, 88, 132, 104, 3, 3, 3, 3), (116, 88, 131, 103), legend)
# the sinter under the mill
rect("ζ", 27, 87, 28, 87)
rect("ω", 26, 88, 29, 88)
rect("γ", 4, 89, 36, 104)
rect("δ", 15, 89, 18, 104)
rect("γ", 15, 95, 18, 98)
m.carve(rounded(4, 89, 37, 105, 5, 0, 4, 5), (4, 89, 36, 104), legend)
for x, z in ((10.0, 97.0), (25.0, 98.6)):
    m.column(x, z, 1.4, legend, "F", "wall_furnace")

things += [
    # the lake of slag
    ["checkpoint", 113.0, 63.0, 0], ["hunter", 121.0, 65.6, 180], ["shooter", 137.6, 57.0, 180], ["brute", 140.6, 63.0, 180], ["warder", 134.4, 68.4, 180], ["moth", 128.0, 58.0, 180], ["moth", 148.0, 73.0, 180, "23"], ["crawler", 126.6, 50.0, 90], ["hunter", 137.8, 49.6, 90], ["burster", 151.6, 52.4, 180], ["stalker", 156.8, 65.4, 180], ["shooter", 148.6, 65.4, 180], ["crawler", 125.6, 80.6, -90, "r"], ["hunter", 137.8, 82.0, -90], ["lurker", 151.0, 82.6, -90, "23"], ["caller", 156.4, 55.6, 180, "23"], ["warder", 143.0, 80.4, -90, "3"],
    ["medkit", 118.0, 60.4], ["shells", 118.0, 69.0], ["bullets", 125.6, 47.4], ["medkit", 142.0, 47.0], ["cells", 158.4, 62.4], ["fuel", 158.4, 68.4], ["grenades", 141.6, 84.4], ["armor", 134.6, 84.4], ["medkit", 121.6, 82.0], ["shells", 153.6, 81.0], ["double", 142.4, 70.0], ["med", 116.24, 58.0, E], ["ammo", 116.24, 67.6, E],
    ["soldier_crawls", 122.4, 67.6, "note:note_forge_lake", 200], ["soldier_face", 146.6, 66.6, "shells", 100], ["soldier_curled", 133.6, 61.8, "scrap", 60], ["worker_curled", 151.0, 48.6, "", 30], ["barrel", 119.4, 50.6], ["barrel", 157.0, 79.4], ["canister", 134.0, 47.2],
    # the hall of the moulds
    ["checkpoint", 137.8, 41.0, -90], ["hunter", 134.8, 31.0, 90], ["shooter", 140.0, 25.6, 90], ["crawler", 143.6, 38.6, 180], ["warder", 134.6, 14.0, 90], ["burster", 125.6, 26.0, 0], ["hunter", 121.0, 27.6, 0], ["stalker", 119.0, 14.6, 45], ["shooter", 151.4, 19.0, 180], ["brute", 154.0, 28.0, 180], ["caller", 157.0, 33.6, 180, "23"], ["lurker", 120.0, 39.0, 0, "23"], ["crawler", 138.0, 24.0, 90, "c"], ["hunter", 143.0, 13.0, 90, "3"],
    ["medkit", 127.0, 11.0], ["shells", 142.0, 11.0], ["bullets", 116.8, 24.0], ["cells", 116.8, 30.0], ["grenades", 157.4, 17.2], ["medkit", 157.4, 35.2], ["armor", 144.6, 41.4], ["fuel", 126.6, 41.4], ["med", 158.76, 20.0, W], ["ammo", 158.76, 32.0, W], ["shield", 118.0, 20.0, "12"],
    ["worker_sits", 116.4, 27.0, "note:note_forge_lever", E], ["soldier_kneels", 135.4, 22.0, "scrap", 150], ["foreman_limbless", 143.4, 20.0, "", 70], ["soldier_back", 152.0, 24.6, "bullets", 200], ["locker", 158.5, 22.0, "cells"],
    # the chambers
    ["brute", 124.0, 100.0, -90], ["crawler", 119.6, 97.6, -60], ["hunter", 129.0, 93.0, 180], ["shooter", 138.0, 100.4, -90], ["burster", 136.0, 90.6, 90], ["hunter", 148.6, 100.0, -90], ["crawler", 145.0, 92.0, 0, "r"], ["stalker", 150.0, 95.0, 180, "23"],
    ["medkit", 117.0, 95.6], ["shells", 130.6, 99.4], ["cells", 134.6, 102.6], ["armor_big", 138.0, 102.8], ["medkit", 150.6, 102.4], ["bullets", 150.8, 89.0], ["fuel", 143.6, 102.8], ["grenades", 141.0, 89.0], ["bones", 119.0, 91.4],
    ["medic_sits", 116.4, 93.4, "note:note_forge_pour", E], ["soldier_headless", 146.0, 97.4, "scrap", 40], ["guard_lies", 137.4, 94.8, "", 100], ["body_bag", 139.8, 97.8, "", 90],
    # the sinter
    ["hunter", 24.0, 92.0, 90], ["crawler", 31.6, 101.0, -90], ["shooter", 12.4, 91.6, 0], ["warder", 8.6, 101.4, 0], ["burster", 21.0, 102.4, -60], ["crawler", 6.4, 92.6, 20, "r"], ["moth", 22.0, 99.0, 0], ["brute", 7.6, 97.0, 0, "23"],
    ["medkit", 34.6, 90.4], ["shells", 35.4, 98.0], ["armor_big", 6.0, 94.8], ["cells", 6.0, 99.6], ["grenades", 12.6, 103.6], ["double", 11.0, 90.0], ["fuel", 21.0, 90.0],
    ["worker_hugs", 4.4, 97.0, "note:note_forge_sinter", E], ["soldier_crawls", 21.4, 96.8, "shells", 180], ["worker_kneels", 13.0, 99.6, "", 0],
]


m.settle(things, large=("hunter", "shooter", "brute", "crawler", "lurker", "caller", "warder", "burster", "moth"))


def height(x, z):
    kind = legend[m.grid[int(z)][int(x)]]
    return kind.get("floor", kind.get("stairs", {}).get("from", 0))


def on(what):
    """The marks of a trail, each on the floor it lies on."""
    return [{**p, "at": [p["at"][0], height(p["at"][0], p["at"][2]), p["at"][2]]} for p in what if "stairs" not in legend[m.grid[int(p["at"][2])][int(p["at"][0])]]]


def spot(frame, x, z, size, **more):
    return stain(frame, x, height(x, z), z, size, **more)


def shaded(x, y, z, floor, color, power, reach=11, rod=1.0, shadow=False, **more):
    fx = "~" + more["fx"] if "fx" in more else ""
    props.append({"what": "shade", "at": [x, y + 0.2, z], "rod": rod, "color": color + fx})
    return {"at": [x, y, z], "to": [x, floor, z + 0.1], "color": color, "power": power, "reach": reach, "beam": [0.35, 2.9, 0.15, y - floor - 0.6, 0.0], "shadow": shadow, **DOWN, **more}


def hang(x, z, floor, ceil, color, power, reach, drop=1.2, **more):
    """A lamp over the place where somebody worked: it hangs `drop` under the ceiling."""
    return shaded(x, ceil - drop, z, floor, color, power, reach, drop - 0.2, **more)


SWINGING = ((82.4, 62.0, 25), (93.4, 63.4, 27), (104.6, 65.0, 24))


def collar(x, z, r, y):
    """The pipe that blows air into a furnace: round it, down into it, and up to the ceiling."""
    far, beside = r + 0.55, [x + r + 0.55, z]
    ring = [[round(x + cos(a * pi / 12) * far, 3), y + 5.4, round(z + sin(a * pi / 12) * far, 3)] for a in range(25)]
    out = [{"what": "pipe", "path": ring, "r": 0.27, "in": beside}, {"what": "pipe", "path": [[x + far, y + 5.4, z], [x + far, y + 12, z]], "r": 0.24, "in": beside}]
    for k in range(6):
        c, s = cos(k * pi / 3 + 0.5), sin(k * pi / 3 + 0.5)
        out.append({"what": "pipe", "path": [[x + c * far, y + 5.3, z + s * far], [x + c * (r + 0.4), y + 4.4, z + s * (r + 0.4)], [x + c * (r - 0.1), y + 3.7, z + s * (r - 0.1)]], "r": 0.12, "in": beside})
    return out


OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
props = []
# The slag, the furnaces and the lamps under the ceilings are found by Lamps.
lights = [
    {"at": [5.4, 5.7, 35.0], "color": COLD, "power": 5, "reach": 8, "fx": "flicker", "halo": 1.2}, hang(10.5, 23.0, 3, 5.8, AMBER, 13, 8), hang(10.5, 31.0, 3, 5.8, AMBER, 9, 8, fx="flicker"), {"at": [10.5, 5.2, 37.6], "color": ALARM, "power": 3.4, "reach": 6, "fx": "pulse", "halo": 1.2},
    hang(8.4, 13.6, 3, 6, COLD, 18, 9), hang(13.0, 13.6, 3, 6, COLD, 18, 9, fx="flicker"), hang(20.6, 12.4, 3, 5.8, AMBER, 19, 8, shadow=True), {"at": [24.0, 5.0, 14.0], "color": ALARM, "power": 3.0, "reach": 5, "halo": 1.0},
    hang(19.6, 23.6, 3, 6.6, AMBER, 20, 9, shadow=True), {"at": [18.0, 5.4, 28.0], "color": "ff8a3a", "power": 8, "reach": 7, "fx": "fire", "halo": 1.4}, hang(23.0, 27.6, 3, 6.6, COLD, 12, 7),
    hang(20.6, 42.8, 3, 6.4, AMBER, 19, 10, fx="flicker"), {"at": [15.4, 4.6, 46.6], "color": "ff5a1a", "power": 6, "reach": 7, "fx": "fire", "halo": 1.2},
    # the plates shine from below when they are hot
    *[{"at": [x, y + 0.7, z], "color": "ff4a10", "power": 3.2, "reach": reach, "fx": "heat"} for x, y, z, reach in ((50.0, 0, 34.0, 10), (65.0, 0, 32.5, 11), (41.0, 1.5, 33.0, 10), (29.0, 1.5, 67.0, 9), (88.5, 0, 39.0, 8), (46.0, -6.5, 90.0, 8), (80.0, -6.5, 90.0, 8))],
    # the casting hall
    shaded(30.0, 8.0, 17.4, 3, AMBER, 24, 11, 3.8, shadow=True), shaded(30.0, 8.0, 29.4, 3, AMBER, 22, 11, 3.8, fx="flicker"), shaded(30.0, 8.0, 44.0, 3, AMBER, 22, 11, 3.8), shaded(42.0, 7.4, 19.0, 1.5, AMBER, 24, 12, 4.4), shaded(42.0, 7.4, 45.6, 1.5, AMBER, 24, 12, 4.4, shadow=True), shaded(37.0, 7.4, 33.0, 1.5, AMBER, 20, 11, 4.4),
    {"at": [50.0, 9.6, 20.0], "color": COLD, "power": 13, "reach": 17, "halo": 2.4}, {"at": [66.0, 9.6, 33.0], "color": COLD, "power": 14, "reach": 18, "halo": 2.4, "shadow": True}, {"at": [50.0, 9.6, 44.0], "color": COLD, "power": 12, "reach": 16, "halo": 2.4, "fx": "flicker"},
    {"at": [58.0, 1.4, 32.0], "color": "ff8a2a", "power": 20, "reach": 13, "fx": "fire", "halo": 2.6}, {"at": [56.0, 9.6, 32.0], "color": "ff7a22", "power": 9, "reach": 9, "fx": "fire"},
    # through the blades of the fans in the domes
    {"at": [57.0, 18.2, 32.0], "to": [57.0, 0, 32.1], "color": "ff9a4a", "power": 60, "reach": 27, "cone": 38.0, "pattern": "fan", "spin": 0.16, "beam": [1.5, 6.0, 0.16, 15.0, 0.0]},
    {"at": [91.0, 16.0, 32.0], "to": [91.0, 0, 32.1], "color": COLD, "power": 60, "reach": 26, "cone": 42.0, "pattern": "fan", "spin": 0.16, "beam": [1.6, 6.5, 0.16, 13.0, 0.0]},
    # the pumps, the chamber, the watch, the valves
    hang(75.0, 30.4, 0, 4.2, COLD, 17, 8, drop=0.9), hang(77.0, 34.4, 0, 4.2, AMBER, 12, 7, drop=0.9, fx="flicker"),
    {"at": [90.8, 8.4, 32.0], "color": "ffc27a", "power": 15, "reach": 13, "halo": 2.6, "shadow": True}, {"at": [84.4, 7.8, 36.6], "color": COLD, "power": 11, "reach": 12, "halo": 2.2}, {"at": [97.8, 8.0, 27.0], "color": COLD, "power": 9, "reach": 12, "halo": 2.2}, {"at": [97.4, 8.0, 37.6], "color": COLD, "power": 9, "reach": 12, "halo": 2.2, "fx": "flicker"},
    hang(91.0, 16.4, 3.2, 6.2, COLD, 18, 9, shadow=True), {"at": [89.6, 4.9, 14.2], "color": "7dffb0", "power": 3.0, "reach": 5, "halo": 0.8}, hang(94.4, 19.2, 3.2, 6.2, AMBER, 10, 6, fx="flicker"),
    hang(88.0, 45.0, 0, 4.2, AMBER, 17, 8, drop=0.9), hang(91.6, 47.6, 0, 4.2, COLD, 13, 7, drop=0.9, fx="flicker"),
    # the armoury, the fire of the cage falls into it
    hang(53.6, 62.4, -2.5, 1.8, COLD, 19, 9), hang(72.8, 62.4, -2.5, 1.8, COLD, 19, 9), {"at": [63.0, -1.3, 68.6], "color": FIRE, "power": 11, "reach": 11, "fx": "fire", "extra": True}, {"at": [63.0, 1.2, 58.6], "color": ALARM, "power": 5, "reach": 8, "fx": "pulse", "halo": 1.4}, {"at": [63.0, 1.3, 63.0], "color": COLD, "power": 7, "reach": 9, "halo": 1.6},
    # the shambles
    *[{"at": [x, 3.2, z], "to": [x, -2.5, z + 0.1], "color": COLD, "power": power, "reach": 11, "beam": [0.3, 4.6, 0.2, 2.9, 0.0], "swing": 0.5, "shadow": x == 93.4, **DOWN} for x, z, power in SWINGING],
    {"at": [79.6, 1.6, 65.4], "color": AMBER, "power": 7, "reach": 8, "fx": "flicker", "halo": 1.4}, {"at": [98.8, 2.6, 58.6], "color": ALARM, "power": 4, "reach": 8, "fx": "pulse", "halo": 1.4}, {"at": [107.6, 2.4, 60.0], "color": AMBER, "power": 10, "reach": 10, "halo": 1.6},
    # the mill: a lamp over every machine, a lamp at the foot of the stairs
    hang(25.6, 56.0, 3, 8, AMBER, 21, 9, drop=2.4), hang(30.8, 56.4, 3, 8, COLD, 17, 8, drop=2.4, fx="flicker"), {"at": [26.5, 4.9, 64.6], "color": AMBER, "power": 7, "reach": 8, "halo": 1.4},
    hang(22.6, 69.6, 1.5, 8, AMBER, 24, 10, drop=3.0, shadow=True), hang(29.0, 72.6, 1.5, 8, COLD, 18, 9, drop=3.0),
    hang(11.6, 71.6, 1.5, 8, AMBER, 26, 11, drop=3.4), {"at": [14.6, 4.6, 71.0], "color": AMBER, "power": 14, "reach": 10, "halo": 1.0}, {"at": [7.0, 4.4, 71.2], "color": COLD, "power": 14, "reach": 10, "halo": 1.2}, {"at": [10.5, 2.4, 69.0], "color": "ff4a10", "power": 10, "reach": 11, "fx": "pulse"}, {"at": [7.4, 4.4, 66.6], "color": FIRE, "power": 6, "reach": 8, "fx": "fire", "halo": 1.4},
    hang(24.6, 80.6, 1.5, 8, COLD, 26, 11, drop=3.4), {"at": [29.6, 4.0, 84.6], "color": AMBER, "power": 11, "reach": 9, "halo": 1.4}, {"at": [21.4, 4.6, 84.6], "color": ALARM, "power": 5, "reach": 7, "fx": "pulse", "halo": 1.0},
    hang(38.5, 56.0, 1.5, 4.3, AMBER, 13, 8, drop=0.9), hang(38.5, 67.0, 1.5, 4.3, AMBER, 13, 8, drop=0.9, fx="flicker"),
    # the warden's hall: the slag lights it from below, the corners burn, over it two cold lamps
    {"at": [63.0, -5.2, 85.0], "color": "ff4a0a", "power": 26, "reach": 19, "fx": "fire", "shadow": True}, {"at": [61.2, -6.0, 85.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"}, {"at": [64.8, -6.0, 85.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"},
    *[{"at": [x, 1.4, z], "color": "ff7a22", "power": 13, "reach": 17, "halo": 2.4} for x, z in ((48, 77), (78, 77), (48, 97), (78, 97))],
    {"at": [63.0, 1.4, 80.0], "color": COLD, "power": 12, "reach": 14, "halo": 2.6, "shadow": True}, {"at": [63.0, 1.4, 91.0], "color": COLD, "power": 12, "reach": 14, "halo": 2.6, "shadow": True},
]
props += [
    # the way in
    spot(SPLAT2, 10.4, 28.4, 1.1), *on(trail((10.6, 29.6), (10.4, 33.0), (10.4, 37.6))), stain(HAND, 9.0, 4.35, 27.6, 0.62, out=OUT_E, turn=0), spot(SPLAT, 21.8, 14.2, 1.1), *on(trail((22.0, 15.0), (20.9, 17.4), (20.6, 21.6))), spot(SOOT, 19.4, 23.4, 1.8), spot(SOOT, 17.6, 45.4, 2.6), spot(STEPS, 10.4, 21.0, 0.75, turn=90),
    {"what": "pipe", "path": [[9.25, 5.45, 20.1], [9.25, 5.45, 38.9]], "r": 0.12, "in": [10.5, 30.0]}, {"what": "pipe", "path": [[9.25, 5.1, 20.1], [9.25, 5.1, 38.9]], "r": 0.07, "in": [10.5, 30.0]}, cable([15.1, 6.3, 21.0], [24.9, 6.2, 29.0], 0.8), {"what": "chain", "at": [20.6, 6.55, 22.6], "long": 1.6, "hook": True}, {"what": "chain", "at": [22.2, 6.55, 24.0], "long": 1.1, "hook": True},
    # the casting hall: the crane, cables, steam
    {"what": "truss", "from": [44.0, 10.4, 14], "to": [44.0, 10.4, 51], "wide": 1.5, "high": 0.9}, {"what": "truss", "from": [60.0, 10.4, 14], "to": [60.0, 10.4, 51], "wide": 1.5, "high": 0.9},
    *[{"what": "chain", "at": [x, 10.3, z], "long": n, "hook": True} for x, z, n in ((44.0, 24.0, 4.0), (44.0, 38.0, 5.6), (60.0, 26.0, 6.0), (60.0, 34.0, 5.0), (60.0, 45.0, 7.0))],
    cable([26.1, 9.0, 23.0], [39.4, 11.8, 23.0], 1.6), cable([42.0, 11.8, 41.0], [51.0, 11.8, 39.0], 1.6), cable([53.0, 11.8, 21.0], [69.9, 9.4, 24.0], 1.8), *torn([48.6, 11.9, 33.0], [48.9, 4.6, 33.3]),
    *[{"what": "steam", "at": [x, -0.15, z], "way": [way, 1.0, 0.0], "on": on_for, "off": 3.4, "power": 3.6} for x, z, way, on_for in ((54.95, 25.0, 0.6, 2.0), (59.05, 38.0, -0.6, 1.5), (54.95, 46.0, 0.6, 1.8))],
    *[spot(SOOT, x, z, size) for x, z, size in ((52.4, 27.4, 2.4), (62.0, 38.4, 2.6), (41.4, 37.2, 2.4), (29.4, 70.4, 2.2), (88.6, 43.4, 2.0))], *on(trail((31.0, 28.0), (31.8, 33.0), (31.6, 36.6))), *on(trail((41.0, 33.4), (41.6, 37.0), (43.0, 40.0))), spot(SPLAT, 48.8, 38.0, 1.2), spot(SPLAT3, 62.0, 44.0, 1.3), spot(SPLAT2, 38.4, 20.4, 1.1),
    # the mill
    *on(trail((30.4, 57.8), (27.0, 59.6))), *on(trail((26.4, 72.0), (22.0, 71.4), (15.0, 69.6))), spot(SPLAT3, 22.6, 82.4, 1.3), spot(POOL, 26.6, 84.6, 1.4), cable([18.1, 7.2, 66.0], [33.9, 7.0, 74.0], 1.1), cable([5.1, 6.8, 70.6], [16.9, 7.0, 66.0], 1.1), {"what": "chain", "at": [23.2, 7.95, 72.8], "long": 3.0, "hook": True}, {"what": "chain", "at": [25.0, 7.95, 81.0], "long": 3.2, "hook": True}, {"what": "steam", "at": [26.8, 1.55, 66.4], "way": [-0.5, 1.0, 0.0], "on": 1.6, "off": 3.4, "power": 3.2},
    # the pumps and the cooling chamber: the pipes go from the one into the other
    *[{"what": "pipe", "path": [[71.1, y, z], [81.9, y, z]], "r": r, "in": [76.0, z + 0.6]} for y, z, r in ((3.6, 29.4, 0.2), (3.3, 29.0, 0.12))], *[{"what": "pipe", "path": [[84.1, y, 49.4], [94.9, y, 49.4]], "r": r, "in": [89.0, 47.0]} for y, r in ((3.6, 0.2), (3.1, 0.13), (2.8, 0.08))],
    *[{"what": "steam", "at": at, "way": way, "on": 1.8, "off": 3.2, "power": 3.4} for at, way in (([85.3, -0.15, 32.0], [0.6, 1.0, 0.0]), ([91.0, -0.15, 37.6], [0.0, 1.0, -0.6]))],
    *on(trail((84.2, 32.4), (83.6, 36.0), (87.4, 40.4))), *on(trail((95.0, 32.0), (91.2, 32.0))), spot(SPLAT3, 98.4, 35.4, 1.2), spot(SPLAT, 92.6, 16.8, 1.2), cable([82.1, 7.6, 30.0], [99.9, 7.8, 38.0], 1.6), {"what": "chain", "at": [90.6, 9.95, 29.0], "long": 3.4, "hook": True},
    # the armoury
    *on(trail((63.0, 60.6), (62.6, 64.6), (62.9, 68.4))), spot(STEPS, 64.6, 66.4, 0.75, turn=140), cable([50.1, 1.2, 60.0], [57.9, 1.4, 66.0], 0.6), spot(SPLAT2, 73.6, 64.0, 1.1),
    # the shambles
    *[{"what": "shade", "at": [x, 3.5, z], "rod": 0.95, "color": COLD, "swing": 0.5} for x, z, _ in SWINGING],
    *[{"what": "chain", "at": [x, 4.45, z], "long": n, "hook": True} for x, z, n in ((79.6, 60.0, 2.8), (84.6, 63.0, 3.0), (91.0, 62.0, 2.4), (94.6, 68.6, 3.6), (96.0, 63.6, 3.2), (93.6, 58.4, 2.2), (102.4, 62.0, 2.6), (107.0, 68.0, 2.6))],
    *on(trail((81.0, 62.8), (78.6, 63.0))), *on(trail((84.0, 63.0), (88.6, 62.6))), spot(SPLAT3, 104.6, 63.4, 1.4), spot(POOL, 82.6, 64.6, 1.8), {"what": "steam", "at": [90.3, -2.6, 69.6], "way": [0.6, 1.0, -0.2], "on": 1.5, "off": 3.0, "power": 3.4}, cable([78.1, 3.6, 66.0], [86.9, 3.8, 59.0], 0.8), cable([88.1, 3.8, 60.0], [99.9, 3.6, 68.0], 1.1),
    # the warden's hall: many came here, nobody left
    *on(trail((62.9, 75.4), (62.2, 78.6), (59.4, 80.2))), spot(SPLAT3, 56.6, 87.6, 1.5), *[spot(SOOT, x, z, size) for x, z, size in ((66.6, 89.4, 2.6), (58.4, 90.2, 2.2), (71.6, 83.6, 2.2), (48.6, 88.8, 2.4), (77.2, 90.0, 2.4))], *on(trail((62.6, 92.8), (66.0, 90.0))), cable([43.1, -0.4, 80.0], [55.0, 1.8, 79.5], 1.2), cable([71.0, 1.8, 90.0], [82.9, -0.6, 87.0], 1.2),
    *[{"what": "chain", "at": [x, 1.95, z], "long": 3.4, "hook": True} for x, z in ((52.0, 81.0), (74.0, 81.0), (52.0, 92.0), (74.0, 92.0))],
    {"what": "vault", "box": [43, 74, 83, 100], "spring": -1.0, "top": 4.6, "ribs": [43, 51, 59, 67, 75, 83], "tex": "wall_basalt"},
    # domes, in their crowns a fan before the fire; kerbs round the pools
    {"what": "dome", "at": [57.0, 0, 32.0], "r": 8.4, "spring": 12, "top": 18.5, "ribs": 12}, {"what": "dome", "at": [91.0, 0, 32.0], "r": 7.2, "spring": 10, "top": 16, "ribs": 14, "sky": "#8fc4ff"},
    *[{"what": "kerb", "at": [q[0], 0, q[1]]} for q in m.pools],
    # what turns and pours
    {"what": "gear", "at": [69.45, 7.7, 29.2], "out": OUT_W, "r": 2.6, "teeth": 18}, {"what": "gear", "at": [69.45, 7.7, 34.4], "out": OUT_W, "r": 2.6, "teeth": 18, "speed": -1, "phase": 0.5},
    {"what": "gear", "at": [38.4, 8.0, 14.55], "out": OUT_S, "r": 2.6, "teeth": 20}, {"what": "gear", "at": [42.3, 8.0, 14.55], "out": OUT_S, "r": 1.3, "teeth": 10, "speed": -2, "phase": 0.5},
    {"what": "gear", "at": [18.55, 5.6, 72.4], "out": OUT_E, "r": 1.9, "teeth": 16}, {"what": "gear", "at": [18.55, 5.6, 75.1], "out": OUT_E, "r": 0.95, "teeth": 8, "speed": -2, "phase": 0.5},
    {"what": "ladle", "at": [55.5, 5.6, 32.0], "top": 12.0, "down": -0.5},
    *[pipe for x, z, r, y in FURNACES for pipe in collar(x, z, r, y)],
    # what they wrote
    words("hot_plates", 26.0, 4.9, 30.6, OUT_E, 0.8), words("feed_fire", 14.0, 4.6, 43.0, OUT_E, 0.8), words("days", 12.0, 4.6, 24.6, OUT_W, 0.8), words("draught", 21.0, 4.9, 19.0, OUT_S, 0.7), words("no_exit", 42.0, 3.4, 51.0, OUT_N), words("more_heat", 50.6, 1.9, 14.0, OUT_S), words("no_down", 52.0, 1.9, 51.0, OUT_N, 0.9),
    words("god_below", 94.0, 5.2, 13.0, OUT_S, 0.8), words("hears", 82.0, 1.9, 34.6, OUT_E, 0.8), words("hollow", 91.4, 1.9, 51.0, OUT_N, 0.8), words("ort", 58.0, -0.7, 59.0, OUT_W, 0.8), words("orders", 66.0, -0.7, 57.0, OUT_S, 0.7), words("feed", 78.0, -0.5, 65.6, OUT_E, 0.8), words("save_us", 110.0, -0.5, 65.0, OUT_W, 0.9),
    words("saw_door", 12.6, 3.4, 75.0, OUT_N, 0.8), words("behind_them", 22.0, 3.6, 77.0, OUT_S, 0.8), words("dont_wake", 58.0, -4.4, 100.0, OUT_N), words("run", 68.4, -4.4, 100.0, OUT_N), words("eye", 63.0, -6.5, 96.0, (0, 1, 0), 1.1),
]
def loft(x, z, power, drop=3.0, **more):
    return hang(x, z, -2.5, 7.5, power=power, drop=drop, reach=12, **more)


lights += [
    # the lake
    hang(113.0, 63.0, -2.5, 1.0, AMBER, 13, 8, drop=0.9), {"at": [138.0, 7.6, 65.6], "to": [138.0, -2.5, 65.7], "color": "ff9a4a", "power": 54, "reach": 20, "shadow": True, "beam": [0.8, 9.6, 0.3, 4.6, 0.0], **DOWN},
    *[{"at": [x, 0.2, z], "color": "ff7a22", "power": 15, "reach": 15, "fx": "fire"} for x, z in ((128.0, 60.0), (148.0, 60.0), (128.0, 72.4), (148.0, 72.4))], *[{"at": [x, 5.6, z], "color": c, "power": 14, "reach": 16, "halo": 2.2} for x, z, c in ((121.0, 50.4, COLD), (138.0, 49.6, AMBER), (154.8, 51.0, COLD), (121.0, 80.6, AMBER), (138.0, 81.6, COLD), (154.8, 80.0, AMBER), (118.6, 65.6, COLD), (157.0, 65.6, AMBER))],
    *[{"at": [x, -1.8, z], "color": "ff4a10", "power": 3.2, "reach": 8, "fx": "heat"} for x, z in ((120.0, 55.0), (156.0, 76.0))],
    # the hall of the moulds
    hang(138.0, 44.0, -2.5, 1.0, AMBER, 12, 7, drop=0.9), loft(122.4, 14.6, 20, color=COLD), loft(122.4, 26.6, 22, color=AMBER, shadow=True), loft(122.0, 38.0, 20, color=AMBER, fx="flicker"), loft(137.6, 13.0, 20, color=AMBER), loft(138.0, 26.0, 24, color=COLD, shadow=True), loft(139.0, 39.2, 20, color=AMBER), {"at": [153.6, 4.0, 20.0], "color": AMBER, "power": 20, "reach": 14, "halo": 1.8}, {"at": [144.0, 3.6, 27.0], "color": COLD, "power": 14, "reach": 14, "halo": 1.8}, {"at": [153.6, 4.0, 32.4], "color": COLD, "power": 20, "reach": 12, "halo": 1.8}, {"at": [157.6, 1.6, 26.5], "color": ALARM, "power": 6, "reach": 8, "fx": "pulse", "halo": 1.4}, *[{"at": [130.5, -0.6, z], "color": "ff7a22", "power": 11, "reach": 11, "fx": "fire"} for z in (17.0, 26.0, 35.6)],
    # the chambers
    hang(123.8, 95.8, -2.5, 1.8, AMBER, 17, 10, drop=0.9, shadow=True), {"at": [119.0, 0.8, 100.6], "color": FIRE, "power": 8, "reach": 9, "fx": "fire", "halo": 1.4}, {"at": [128.8, 0.8, 91.0], "color": ALARM, "power": 5, "reach": 8, "fx": "pulse", "halo": 1.4}, hang(138.0, 92.6, -2.5, 1.8, COLD, 24, 10, drop=0.9), hang(140.0, 101.0, -2.5, 1.8, AMBER, 19, 9, drop=0.9, fx="flicker"), hang(147.4, 93.6, -2.5, 1.8, AMBER, 24, 10, drop=0.9), {"at": [135.4, 0.6, 98.6], "color": AMBER, "power": 9, "reach": 9, "halo": 1.4}, {"at": [150.4, 0.6, 96.0], "color": COLD, "power": 9, "reach": 9, "halo": 1.4}, hang(148.0, 101.0, -2.5, 1.8, COLD, 13, 8, drop=0.9),
    # the sinter
    hang(25.0, 93.4, 1.5, 8, AMBER, 26, 11, drop=3.2, shadow=True), hang(32.0, 100.4, 1.5, 8, COLD, 22, 10, drop=3.2), hang(9.6, 92.4, 1.5, 8, COLD, 22, 10, drop=3.2), hang(8.6, 101.4, 1.5, 8, AMBER, 22, 10, drop=3.2, fx="flicker"), {"at": [17.0, 3.0, 92.0], "color": "ff7a22", "power": 10, "reach": 10, "fx": "fire"}, {"at": [17.0, 3.0, 101.4], "color": "ff7a22", "power": 10, "reach": 10, "fx": "fire"},
]
props += [
    # the lake: a ladle is still emptied into it, over what swims there
    {"what": "ladle", "at": [147.6, 3.2, 57.0], "top": 9.5, "down": -3.0}, {"what": "ladle", "at": [128.0, 3.2, 74.4], "top": 9.5, "down": -3.0},
    {"what": "truss", "from": [128.0, 8.2, 47], "to": [128.0, 8.2, 85], "wide": 1.5, "high": 0.9}, {"what": "truss", "from": [147.6, 8.2, 47], "to": [147.6, 8.2, 85], "wide": 1.5, "high": 0.9},
    *[{"what": "chain", "at": [x, 8.1, z], "long": n, "hook": True} for x, z, n in ((128.0, 57.0, 6.0), (128.0, 65.0, 5.0), (147.6, 72.4, 6.6), (147.6, 65.6, 5.4), (128.0, 81.0, 7.0), (147.6, 50.0, 6.8))],
    *on(trail((111.6, 62.8), (118.0, 63.6), (124.0, 65.6), (133.0, 65.8))), *on(trail((138.0, 60.0), (138.2, 54.0), (137.8, 47.6))), *[spot(SOOT, x, z, n) for x, z, n in ((138.0, 65.6, 3.0), (122.6, 78.0, 2.2), (153.0, 56.4, 2.4))], spot(POOL, 122.4, 67.8, 1.5), spot(SPLAT3, 146.6, 66.4, 1.4),
    *[{"what": "steam", "at": [x, -2.7, z], "way": [0.1, 1.0, 0.1], "on": 1.7, "off": 3.4, "power": 3.6} for x, z in ((126.0, 62.6), (150.0, 69.0), (134.6, 74.4), (141.6, 56.0))],
    # the hall of the moulds
    {"what": "truss", "from": [134.0, 6.4, 11], "to": [134.0, 6.4, 42], "wide": 1.5, "high": 0.9}, *[{"what": "chain", "at": [134.0, 6.3, z], "long": n, "hook": True} for z, n in ((16.0, 4.4), (24.6, 5.0), (36.0, 5.6))],
    {"what": "gear", "at": [158.45, 3.6, 24.0], "out": OUT_W, "r": 2.0, "teeth": 16}, {"what": "gear", "at": [158.45, 3.6, 29.6], "out": OUT_W, "r": 2.6, "teeth": 18, "speed": -1, "phase": 0.5}, cable([117.0, 6.8, 14.0], [128.0, 6.6, 36.0], 1.6), *on(trail((137.8, 40.0), (136.0, 32.0), (135.4, 22.6))), spot(SPLAT, 143.4, 20.0, 1.6), spot(SOOT, 126.4, 32.4, 2.2), spot(POOL, 152.0, 24.6, 1.5),
    # the chambers
    *[spot(SOOT, x, z, 2.0) for x, z in ((120.6, 99.0), (127.4, 100.6), (120.4, 91.4))], *on(trail((124.8, 88.6), (124.4, 94.0), (121.6, 98.0))), spot(SPLAT2, 137.4, 94.6, 1.4), spot(POOL, 146.0, 97.2, 1.6), *[{"what": "chain", "at": [x, 1.7, z], "long": n, "hook": True} for x, z, n in ((123.0, 93.0, 1.6), (126.0, 97.0, 2.0), (137.0, 98.6, 1.8), (148.6, 91.4, 1.6))],
    # the sinter
    {"what": "ladle", "at": [17.0, 5.6, 91.6], "top": 8.0, "down": 1.0}, *on(trail((27.8, 89.0), (25.0, 94.0), (20.0, 96.8), (13.0, 97.4))), spot(SOOT, 30.0, 95.0, 2.4), spot(SOOT, 8.0, 93.0, 2.0),
    # what they wrote
    words("more_heat", 138.6, 1.4, 46.0, OUT_S, 1.2), words("feed_fire", 160.0, 1.0, 65.6, OUT_W, 1.1), words("no_exit", 137.0, 1.2, 86.0, OUT_N, 1.0), words("save_us", 116.0, 0.2, 98.4, OUT_E, 0.8), words("still_alive", 134.0, 0.2, 91.6, OUT_E, 0.7), words("days", 116.0, 1.0, 17.6, OUT_E, 1.0), words("god_below", 20.0, 4.4, 105.0, OUT_N, 1.0),
]
props += bled(things, height)

for t in things:  # nothing stands in a wall
    assert not legend[m.grid[int(t[2])][int(t[1])]].get("solid"), f"in a wall: {t}"

m.place(things, legend, [
    # where the shift changed: the clock, the aprons, the table; the master measured Orth, the smith made his armour
    ["timeclock", 9.32, 31.4, 90], ["aprons", 5.38, 11.8, 90], ["aprons", 5.38, 14.6, 90], ["quench", 15.4, 10.6, 270], ["helmets", 13.4, 9.4, 0], ["table", 10.2, 14.4, 90], ["chair", 9.0, 14.2, 90], ["chair", 11.5, 14.8, 280],
    ["desk", 20.6, 11.6, 0], ["chair", 20.6, 10.4, 10], ["growth", 24.68, 14.2, 270], ["stove", 17.6, 16.4, 90],
    ["anvil", 19.4, 23.4, 100], ["ingots", 16.0, 26.8, 90], ["quench", 16.4, 23.0, 90], ["grinder", 24.3, 21.4, 270], ["harness", 17.8, 29.6, 180], ["coalheap", 22.6, 29.9, 180],
    ["coalheap", 14.9, 41.0, 90], ["coalheap", 14.9, 43.6, 90], ["coalheap", 18.6, 47.9, 180], ["coalheap", 21.2, 47.9, 180], ["cart", 22.4, 39.2, 90],
    # what they poured, and what it was poured into
    ["ladle", 53.6, 17.6, 90], ["ladle", 60.4, 38.6, 90], ["ladle", 53.6, 46.4, 90], ["moulds", 60.2, 26.6, 90], ["moulds", 64.6, 39.4, 0], ["moulds", 67.2, 39.4, 0], ["moulds", 50.4, 25.4, 0], ["moulds", 50.0, 48.6, 0], ["ingots", 59.9, 47.6, 90], ["ingots", 68.8, 19.6, 270],
    # ingots, rollers, the hammer, sheets
    ["ingots", 23.0, 56.4, 90], ["ingots", 30.4, 52.8, 0], ["rolls", 21.8, 69.6, 0], ["rolls", 20.8, 73.6, 0], ["hammer", 13.8, 68.2, 270], ["anvil", 7.2, 72.6, 60], ["grinder", 15.6, 64.6, 0], ["quench", 12.0, 73.8, 180], ["reel", 30.9, 81.2, 0], ["reel", 27.6, 78.0, 0], ["shelf", 20.4, 78.4, 90], ["sign", 30.0, 77.6, 0],
    # the pumps, the valves
    ["pump", 77.4, 35.8, 180], ["pump", 77.6, 28.4, 0], ["pump", 86.0, 43.2, 0], ["pump", 92.4, 49.6, 180], ["desk", 93.6, 15.8, 180], ["chair", 91.2, 14.8, 180],
    # hooks, and what hangs on them is no iron
    ["hooks", 80.4, 59.6, 90], ["hooks", 83.4, 64.4, 0], ["hooks", 102.8, 57.8, 0], ["hooks", 108.8, 67.6, 270], ["quench", 102.2, 67.0, 90],
    # the warden runs into these, see Boss
    ["pillar", 65.5, 77.0, 192], ["pillar", 48.0, 96.0, 12], ["pillar", 67.5, 96.0, 57], ["pillar", 79.0, 85.0, 12], ["pillar", 46.0, 85.0, 147], ["pillar", 58.0, 77.0, 327],
    # the lake: they swim in it; on the island they knelt under the ladles until these were empty
    *[["slag_floats", x, z, t] for x, z, t in ((126.6, 57.0, 40), (130.0, 74.6, 160), (145.6, 74.6, 250), (150.0, 71.0, 10), (141.8, 55.6, 120), (125.6, 70.4, 300), (149.4, 61.6, 70))], *[["slag_climbs", x, z, t] for x, z, t in ((130.4, 62.4, 215), (145.6, 62.6, 145), (134.6, 57.0, 90), (141.4, 73.6, 270), (126.2, 62.6, 180))],
    ["poured", 134.6, 63.6, 135], ["poured", 141.4, 67.8, 315], ["poured", 141.0, 61.8, 45], ["poured", 134.2, 69.8, 215], ["poured", 137.8, 65.6, 180],
    ["ladle", 119.4, 76.4, 90], ["moulds", 126.0, 83.0, 0], ["moulds", 129.4, 47.4, 0], ["ingots", 157.4, 58.4, 90], ["ingots", 150.0, 84.4, 0], ["coalheap", 118.6, 78.8, 90], ["quench", 138.4, 84.2, 180], ["hooks", 153.2, 66.6, 0], ["reel", 120.6, 49.9, 0],
    # the hall of the moulds
    *[["moulds", 133.4, z, 90] for z in (16.6, 19.8, 28.0, 35.6)], *[["moulds", 127.2, z, 90] for z in (17.4, 23.6, 29.4, 36.0)], ["ladle", 142.6, 28.0, 0], ["ladle", 119.6, 31.4, 90], ["rolls", 122.0, 11.4, 0], ["hammer", 141.0, 41.4, 180], ["anvil", 136.4, 38.6, 30], ["ingots", 145.0, 15.0, 90], ["ingots", 145.0, 17.4, 90], ["poured", 125.6, 21.2, 90], ["poured", 151.4, 34.4, 200], ["desk", 154.6, 17.0, 0], ["console", 157.6, 24.4, 270], ["console", 157.6, 28.8, 270], ["timeclock", 116.32, 22.0, 90], ["aprons", 131.0, 42.6, 180], ["coalheap", 120.4, 41.0, 180], ["pump", 151.6, 28.4, 90], ["slag_climbs", 130.4, 25.0, 0], ["slag_floats", 130.4, 36.0, 0], ["slag_floats", 130.4, 16.0, 180],
    # the chambers: here it was done one by one
    ["poured", 120.4, 99.4, 45], ["poured", 127.4, 100.0, 315], ["poured", 120.4, 91.6, 135], ["ladle", 128.4, 96.4, 180], ["moulds", 123.8, 103.2, 180], ["hooks", 123.8, 96.9, 0], ["quench", 130.9, 91.6, 270],
    ["harness", 136.4, 88.6, 0], ["harness", 139.4, 88.6, 0], ["shelf", 134.36, 99.0, 90], ["shelf", 134.36, 101.0, 90], ["table", 138.4, 98.0, 90], ["chair", 139.8, 96.0, 200], ["grinder", 141.6, 92.0, 270], ["anvil", 147.4, 95.0, 0], ["coalheap", 151.0, 98.0, 270], ["ingots", 144.0, 100.0, 90], ["poured", 144.6, 90.0, 40],
    # the sinter
    ["coalheap", 33.8, 103.0, 180], ["coalheap", 30.8, 103.2, 180], ["coalheap", 35.8, 94.0, 270], ["cart", 29.0, 97.4, 60], ["poured", 21.6, 93.0, 90], ["poured", 12.6, 94.0, 270], ["slag_floats", 17.0, 93.4, 0], ["slag_climbs", 17.0, 100.6, 0], ["slag_floats", 17.0, 103.0, 100], ["ladle", 23.0, 103.0, 0], ["rolls", 9.0, 103.4, 180], ["ingots", 5.4, 101.4, 90], ["quench", 32.4, 89.7, 0],
])

m.save("forge", "Сектор Ноль: ядро", "forge", [4.4, 34.9, 0], legend, things, lights=lights, props=props, par=1200,
       after=["Ядро погасло, но под ним бьётся сердце.", "Клеть идёт глубже: там кто-то молится."])
