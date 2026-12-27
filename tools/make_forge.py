"""Builds data/levels/forge.json, the foundry round the core: python tools/make_forge.py

Down in steps: three terraces of the casting hall, west of it the rolling mill, east the
cooling chamber with the red card on a pillar in the slag. Red gate: the armoury, the
shambles, and the cage that goes down to the warden.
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

# the start
rect("a", 3, 30, 11, 39)
rect("d", 12, 34, 12, 35)
rect("k", 13, 33, 16, 36)
# the casting hall
rect("A", 17, 14, 29, 50)
rect("B", 30, 14, 45, 50)
rect("E", 46, 14, 69, 50)
for x, z in ((38, 17), (38, 47), (33, 32)):
    rect("l", x, z, x + 1, z + 1)
rect("s", 30, 19, 32, 23)
rect("s", 30, 41, 32, 45)
rect("t", 46, 26, 48, 30)
rect("t", 46, 44, 48, 47)
rect("f", 55, 14, 58, 50)
rect("j", 55, 19, 58, 21)
rect("j", 55, 41, 58, 43)
rect("κ", 48, 31, 51, 36)
rect("κ", 62, 28, 67, 36)
rect("λ", 38, 30, 43, 35)
for x0, z0, x1, z1, letter in ((62, 17, 64, 17, "c"), (66, 47, 67, 48, "c"), (47, 34, 47, 36, "c"), (52, 48, 53, 48, "c"), (66, 38, 67, 38, "c"), (34, 16, 35, 16, "π"), (42, 26, 42, 28, "π"), (34, 48, 34, 49, "π")):
    rect(letter, x0, z0, x1, z1)
# the cooling chamber: a ring above, the card in the middle of the slag
rect("Δ", 70, 30, 70, 33)
legend["Δ"] = {**legend["D"], "door": {"to": 3.2, "speed": 4, "wait": 3.5}}
rect("C", 71, 14, 103, 49)
for x, z in ((75, 28), (75, 44), (92, 44), (84, 44)):
    rect("M", x, z, x + 1, z + 1)
rect("N", 71, 14, 103, 18)
rect("N", 98, 19, 103, 49)
rect("N", 83, 28, 89, 36)
rect("N", 90, 31, 97, 33)
rect("L", 71, 19, 73, 21)
rect("ν", 78, 44, 82, 47)
rect("ν", 73, 34, 76, 39)
for x0, z0, x1, z1 in ((88, 47, 89, 48), (74, 48, 75, 48)):
    rect("σ", x0, z0, x1, z1)
# the armoury and the cage
rect("R", 61, 51, 64, 51)
rect("v", 61, 52, 64, 56)
rect("r", 50, 57, 76, 68)
for x, z in ((54, 60), (54, 65), (70, 60), (70, 65)):
    rect("V", x, z, x + 1, z + 1)
rect("Q", 62, 69, 63, 70)
rect("u", 62, 71, 63, 73)
# the shambles
rect("z", 77, 61, 77, 64)
rect("J", 78, 57, 108, 72)
rect("i", 84, 57, 102, 72)
for x0, z0, x1, z1 in ((86, 61, 88, 63), (91, 64, 93, 66), (90, 58, 91, 59), (96, 61, 98, 63), (86, 69, 87, 71), (92, 70, 94, 72), (98, 68, 100, 69)):
    rect("6", x0, z0, x1, z1)
rect("*", 105, 62, 106, 63)
rect("W", 104, 57, 108, 60)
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
rect("[", 90, 50, 91, 50)
rect("m", 88, 51, 93, 54)
rect("{", 104, 24, 104, 25)
rect("n", 105, 22, 109, 28)
for door, z in (("(", 81), (")", 88)):
    rect(door, 42, z, 42, z + 1)
    rect("b", 38, z - 1, 41, z + 2)
    rect(door, 83, z, 83, z + 1)
    rect("b", 84, z - 1, 87, z + 2)
# the rolling mill: past the ingots, over the slag, and up again to the middle floor
rect("d", 22, 51, 23, 51)
rect("α", 10, 52, 27, 62)
rect("β", 12, 63, 24, 65)
rect("γ", 4, 66, 34, 82)
rect("δ", 17, 66, 20, 82)
rect("γ", 17, 72, 20, 75)
rect("μ", 24, 69, 31, 78)
rect("ε", 31, 52, 34, 65)
rect("ζ", 31, 51, 34, 51)
# secrets: by the start, off the upper terrace, under the ring, by the armoury, in the mill
rect("!", 6, 29, 7, 29)
rect("o", 3, 24, 11, 28)
rect("?", 22, 13, 23, 13)
rect("o", 19, 8, 27, 12)
rect("&", 79, 50, 80, 50)
rect("O", 76, 51, 84, 55)
rect("%", 49, 62, 49, 63)
rect("0", 43, 60, 48, 65)
rect("η", 12, 83, 13, 83)
rect("θ", 8, 84, 15, 88)

# ---------- round and slanting walls ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(3, 30, 11, 39, 2, 2, 2, 2, flat=True)
room(17, 14, 69, 50, 5, 6, 5, 5)
room(71, 14, 103, 49, 5, 9, 9, 5)
room(50, 57, 76, 68, 3, 3, 3, 3, flat=True)
room(78, 57, 108, 72, 3, 5, 6, 5)
room(43, 74, 82, 99, 7, 7, 7, 7)
room(10, 52, 27, 62, 2, 2, 2, 2, flat=True)
room(4, 66, 34, 82, 5, 0, 5, 5)
m.pool(57, 32, 4.4, "f", "E")  # the ladle pours into the middle of the river
m.pool(86.5, 32.5, 9.0, "g", "C")
m.pool(63, 85, 3.0, "h", "y")
for z in (69.0, 79.0):
    m.pool(19, z, 2.6, "δ", "γ")
FURNACES = ((51.5, 21.5, 1.7, 0), (51.5, 39.5, 1.7, 0), (65.5, 23.5, 2.2, 0), (65.5, 43.5, 2.2, 0))
for x, z, r in ((25.5, 27.5, 1.5), (25.5, 38.5, 1.5), (37.5, 24.5, 1.5), (37.5, 41.5, 1.5), *[f[:3] for f in FURNACES], (10, 71, 1.3), (10, 78, 1.3), (23, 79, 1.3)):
    m.column(x, z, r, legend, "F", "wall_furnace")
for x, z, r in ((77, 23, 1.2), (96, 44, 1.2), (58.5, 63, 1.1), (67.5, 63, 1.1), (55, 80, 1.4), (71, 80, 1.4), (55, 90, 1.4), (71, 90, 1.4)):
    m.column(x, z, r, legend, "H", "wall_girder")

E, W, S, N = 90, -90, 0, 180  # where the dead look

things = [
    # the start
    ["bench", 9.0, 30.45, 0], ["terminal", 7.5, 39.5, "forge1"], ["med", 3.8, 34.0], ["box", 10.6, 31.0, "shells"], ["bones", 8.6, 37.0], ["locker", 3.5, 31.4, "bullets"], ["locker", 3.5, 32.3], ["medkit_small", 3.8, 38.8], ["shells", 10.6, 38.6], ["bullets", 4.6, 30.8],
    ["soldier_dying", 11.68, 37.4, "last_forge", W], ["soldier_back", 6.4, 33.6, "shells", 110], ["armor", 4.4, 25.2], ["medkit", 7.0, 25.0], ["cells", 10.2, 25.4], ["bones", 9.4, 27.4], ["extinguisher", 11.7, 32.0, W],
    # the casting hall: they stand on every step
    ["hunter", 26.0, 18.0, 90], ["crawler", 21.0, 44.0, -90], ["crawler", 27.0, 46.0, -110, "23"], ["shooter", 42.0, 22.0, 180], ["crawler", 34.0, 27.0, 180], ["shooter", 35.0, 45.6, -150, "23"], ["crawler", 21.0, 29.6, 180], ["lurker", 40.6, 38.4, 180],
    ["brute", 62.0, 25.0, 180, "a"], ["shooter", 67.6, 31.6, 180, "a"], ["hunter", 52.0, 26.0, 180], ["hunter", 52.0, 44.6, 150, "23"], ["caller", 67.0, 48.0, 180, "a"], ["crawler", 61.0, 46.0, 180, "a"], ["crawler", 66.0, 19.0, 180, "3a"], ["moth", 57.0, 31.0, 180, "a"], ["moth", 57.0, 37.0, 180, "23"], ["shooter", 60.6, 16.0, 150, "a"],
    ["gun_shotgun", 19.0, 15.6], ["gun_burner", 32.0, 15.0], ["fuel", 33.0, 17.6], ["shells", 20.4, 15.4], ["medkit", 43.6, 15.4], ["bullets", 31.0, 48.8], ["shells", 47.0, 49.0], ["cells", 68.8, 15.4], ["medkit_small", 68.8, 49.6], ["medkit", 53.0, 17.0, "1"], ["grenades", 68.6, 26.0], ["armor", 34.6, 16.4], ["shells", 42.4, 27.4], ["medkit", 34.4, 49.0],
    ["barrel", 28.2, 15.6], ["barrel", 18.0, 40.6], ["barrel", 44.6, 48.6], ["barrel", 60.0, 39.4], ["barrel", 68.6, 39.0], ["box", 31.0, 17.6, "bullets"], ["box", 44.6, 36.8], ["box", 68.6, 35.0, "shells"], ["brazier", 47.4, 15.4], ["brazier", 68.4, 44.2], ["brazier", 18.4, 23.4], ["hung", 41.0, 25.0], ["hung", 48.6, 24.0], ["hung", 63.0, 39.0], ["hung", 28.0, 33.0], ["ammo", 17.8, 27.4], ["bones", 40.0, 44.0], ["bones", 61.0, 22.0], ["bottle", 44.4, 49.6],
    ["cart", 22.0, 16.0, 0], ["cart", 40.6, 15.4, 0], ["pallet", 18.4, 48.4, 90], ["pallet", 26.6, 49.4, 0], ["generator", 67.0, 15.4, 0], ["pallet", 44.4, 18.6, 90], ["generator", 34.0, 38.0, 0],
    ["canister", 19.0, 46.6], ["canister", 19.8, 47.0], ["canister", 43.6, 20.0], ["canister", 35.0, 29.6], ["canister", 49.0, 16.0], ["canister", 49.6, 16.8], ["canister", 62.0, 48.6], ["canister", 67.4, 23.0], ["canister", 53.6, 46.4],
    ["soldier_back", 26.0, 31.4, "bullets", 70], ["soldier_face", 41.0, 32.6, "", 20], ["soldier_half", 52.4, 32.0, "scrap", W], ["soldier_sits", 35.7, 24.5, "note:note_plates", W], ["doctor_sits", 37.4, 43.31, "scrap", S], ["soldier_sits", 63.71, 23.4, "shells", W], ["doctor_back", 61.0, 42.0, "", 60], ["soldier_back", 47.6, 32.0, "", 150], ["overturned", 38.0, 28.0, 30], ["overturned", 50.0, 46.6, 200], ["soldier_back", 21.0, 33.4, "scrap", 200],
    ["armor_big", 20.4, 11.0], ["gun_launcher", 25.6, 9.4], ["shells", 23.0, 9.0], ["bullets", 24.4, 9.0], ["medkit", 21.4, 9.0], ["part", 26.4, 11.4],
    # the mill
    ["checkpoint", 32.9, 62.6, -90], ["recorder", 15.5, 52.5, "tape_34", 0],
    ["pallet", 10.7, 52.8, 0], ["pallet", 10.7, 54.2, 90], ["pallet", 26.4, 57.4, 90], ["cart", 17.0, 57.0, 90], ["barrel", 10.6, 59.6], ["barrel", 11.3, 60.2], ["hung", 21.0, 57.0], ["locker", 25.0, 52.4, "shells"], ["locker", 26.0, 52.4, "armor"], ["med", 10.4, 57.0], ["vendor", 14.6, 52.6, S],
    ["cart", 14.6, 67.6, 0], ["cart", 27.6, 80.4, 0], ["generator", 5.4, 81.0, 0], ["generator", 33.0, 81.0, 90], ["brazier", 15.4, 71.0], ["brazier", 22.4, 71.0], ["brazier", 15.4, 76.8], ["hung", 13.0, 74.0], ["hung", 27.0, 67.6], ["ammo", 34.4, 70.0], ["bones", 13.4, 79.0], ["bones", 32.6, 74.0], ["bones", 14.0, 60.0],
    ["crawler", 16.0, 60.0, -90], ["crawler", 21.0, 54.6, -90, "23"], ["shooter", 24.6, 60.0, -90, "23"], ["lurker", 7.0, 73.6, -90], ["shooter", 27.6, 74.0, 180], ["shooter", 32.6, 79.4, 180, "23"], ["brute", 32.6, 68.0, 180, "23"], ["moth", 19.0, 79.0, 180], ["burster", 12.6, 80.4, 180], ["crawler", 6.0, 68.0, 90], ["hunter", 33.0, 56.4, 90], ["warder", 24.0, 67.6, 180, "3"],
    ["medkit", 4.8, 78.0], ["medkit", 26.6, 60.8], ["shells", 4.8, 72.0], ["bullets", 23.0, 78.6], ["cells", 33.8, 76.4], ["medkit", 25.0, 81.4], ["grenades", 11.4, 68.0], ["canister", 7.0, 80.4], ["canister", 22.6, 67.0], ["canister", 34.0, 66.8], ["canister", 14.4, 81.2],
    ["soldier_back", 14.0, 56.0, "scrap", 30], ["doctor_nailed", 18.6, 52.18, "", S], ["soldier_face", 26.4, 71.4, "", 200], ["doctor_sits", 4.29, 75.0, "note:note_mill", E], ["soldier_back", 13.6, 72.6, "bullets", 100], ["soldier_half", 29.6, 67.4, "", 60], ["body_bag", 33.4, 72.6, "", E], ["overturned", 24.0, 55.6, W], ["soldier_sits", 33.0, 82.72, "scrap", N],
    ["armor_big", 14.4, 87.0], ["cells", 9.0, 87.4], ["grenades", 14.8, 85.0], ["fuel", 9.0, 85.4],
    # the cooling chamber
    ["checkpoint", 72.8, 31.9, 0], ["terminal", 82.5, 14.5, "forge2"],
    ["crawler", 76.6, 42.0, -120], ["hunter", 86.0, 45.6, 180], ["crawler", 75.0, 25.6, -150], ["shooter", 84.0, 16.6, 120], ["shooter", 101.0, 34.0, 180], ["moth", 80.0, 38.0, 180], ["moth", 92.0, 26.0, 180, "3a"], ["brute", 100.0, 44.0, 180, "23a"], ["crawler", 90.0, 21.0, 180, "a"], ["hunter", 94.0, 16.4, 180], ["crawler", 91.0, 43.0, 180, "23"],
    ["key_red", 86.5, 32.5], ["gun_rifle", 102.0, 15.4], ["bullets", 100.4, 15.4], ["medkit", 102.6, 48.6], ["shells", 72.0, 48.6], ["medkit_small", 96.6, 48.4], ["cells", 85.6, 48.6], ["fuel", 77.4, 48.8], ["medkit", 72.0, 42.4], ["grenades", 102.6, 20.6], ["shells", 88.8, 47.9], ["bullets", 96.4, 20.4],
    ["barrel", 74.6, 23.6], ["barrel", 96.6, 40.0], ["box", 71.8, 45.4, "cells"], ["hung", 81.6, 21.4], ["hung", 96.6, 46.0], ["hung", 99.4, 28.0], ["brazier", 93.4, 48.4], ["brazier", 72.0, 24.6], ["med", 71.8, 40.0], ["bones", 86.0, 43.0], ["bottle", 91.0, 14.6], ["console", 87.5, 14.5], ["console", 89.0, 14.5], ["rack", 93.5, 14.5], ["rack", 94.5, 14.5], ["pallet", 83.6, 48.6, 0], ["generator", 96.4, 24.6, 0],
    ["canister", 76.8, 20.4], ["canister", 72.0, 36.0], ["canister", 96.0, 36.6], ["canister", 96.4, 37.4], ["canister", 102.6, 30.0], ["canister", 79.0, 15.4],
    ["doctor_sits", 85.6, 14.29, "note:note_cooling", S], ["soldier_back", 78.0, 16.6, "shells", 80], ["soldier_half", 101.0, 26.0, "scrap", 20], ["soldier_face", 76.0, 46.0, "", -30], ["doctor_face", 92.6, 32.4, "", W], ["soldier_sits", 88.0, 35.66, "", N], ["pallet", 88.0, 36.45, 90], ["soldier_back", 92.4, 46.0, "bullets", 60], ["overturned", 98.8, 38.0, 90], ["overturned", 83.0, 43.0, S], ["extinguisher", 71.3, 29.0, E],
    ["brute", 90.0, 53.0, -90], ["crawler", 91.6, 53.4, -90, "23"], ["hunter", 62.0, 11.0, 90], ["shooter", 63.6, 10.6, 90, "23"], ["hunter", 106.4, 24.4, 180], ["crawler", 107.6, 25.6, 180], ["shooter", 108.0, 23.6, 180, "3"],
    ["gun_lance", 78.0, 54.0], ["cells", 80.0, 54.4], ["cells", 81.6, 54.2], ["medkit", 83.0, 52.6], ["part", 77.0, 52.6],
    # the armoury: everything for what waits below
    ["hunter", 73.0, 60.6, 180], ["shooter", 74.6, 66.4, -160], ["crawler", 52.0, 66.0, -60], ["crawler", 57.0, 59.0, 0, "23"], ["brute", 53.0, 60.0, 0, "3"],
    ["shells", 51.0, 67.6], ["shells", 52.6, 67.6], ["bullets", 54.2, 67.6], ["bullets", 71.0, 67.6], ["cells", 72.6, 67.6], ["cells", 75.6, 58.4], ["grenades", 60.0, 67.6], ["fuel", 66.0, 67.6], ["grenades", 68.6, 58.0], ["medkit", 75.6, 57.8], ["medkit", 50.8, 57.8], ["armor", 57.0, 57.8],
    ["med", 50.6, 60.6], ["ammo", 76.4, 67.4], ["hung", 60.0, 60.0], ["bones", 65.6, 66.0], ["pallet", 56.4, 67.6, 0], ["pallet", 68.6, 67.4, 0], ["locker", 71.0, 57.4, "shells"], ["locker", 72.0, 57.4], ["locker", 73.0, 57.4, "medkit"], ["rack", 53.0, 57.5], ["rack", 54.0, 57.5], ["generator", 51.4, 64.8, 90],
    ["soldier_sits", 58.5, 64.31, "note:note_cage", S], ["soldier_back", 63.0, 60.0, "scrap", 200], ["soldier_face", 71.6, 62.6, "", 100], ["overturned", 60.0, 64.0, 100], ["overturned", 66.0, 61.0, 250],
    ["double", 44.0, 64.4], ["armor_big", 44.4, 61.4], ["medkit", 46.0, 61.0], ["bullets", 47.4, 64.6], ["cells", 45.6, 64.6],
    # the shambles
    ["hung", 82.6, 59.4], ["hung", 82.4, 71.0], ["hung", 87.4, 62.4], ["hung", 92.4, 65.4], ["hung", 97.4, 62.4], ["hung", 93.4, 71.4], ["hung", 105.0, 65.0], ["brazier", 78.8, 57.8], ["brazier", 79.2, 71.2], ["brazier", 107.8, 66.0], ["bones", 81.0, 62.0], ["bones", 104.6, 68.4], ["barrel", 79.4, 68.6], ["barrel", 107.6, 70.4], ["box", 80.6, 71.6, "shells"], ["gurney", 81.0, 67.0, 90], ["gurney", 104.4, 70.4, 0],
    ["burster", 105.0, 69.6, 180], ["warder", 99.0, 68.6, 180, "23"], ["crawler", 81.0, 70.6, 180, "a"], ["shooter", 106.4, 58.6, 180], ["moth", 90.0, 67.0, 180], ["crawler", 106.6, 71.0, 180, "3"], ["crawler", 82.0, 58.6, 180],
    ["armor_big", 107.6, 57.8], ["medkit", 105.0, 57.8], ["grenades", 107.6, 60.0], ["cells", 97.6, 61.8], ["bullets", 92.6, 71.0], ["shells", 90.9, 58.9],
    ["doctor_nailed", 83.2, 57.18, "", S], ["soldier_sits", 78.29, 66.6, "note:note_shambles", E], ["soldier_half", 80.6, 64.4, "", 80], ["body_bag", 81.6, 72.6, "", S], ["body_bag", 82.7, 72.6, "scrap", S], ["body_bag", 104.6, 71.6, "", E], ["doctor_back", 105.6, 67.2, "", 120], ["soldier_back", 87.0, 70.0, "bullets", 30],
    # the warden and those it calls
    ["checkpoint", 63.0, 75.4, 90], ["warden", 62.5, 91.6, -90],
    ["crawler", 39.6, 81.6, 0], ["crawler", 40.4, 82.6, 0], ["crawler", 85.6, 81.6, 180], ["crawler", 86.4, 82.6, 180, "23"], ["shooter", 39.0, 82.6, 0, "3"], ["lurker", 40.4, 88.6, 0], ["hunter", 85.4, 88.6, 180, "23"], ["crawler", 39.4, 89.6, 0, "23"], ["crawler", 86.4, 89.4, 180], ["shooter", 86.6, 88.2, 180, "3"],
    ["medkit", 50.9, 84.9], ["medkit", 74.9, 84.9], ["shells", 44.0, 75.0], ["shells", 81.8, 98.8], ["bullets", 81.8, 75.0], ["bullets", 44.0, 98.8], ["cells", 57.6, 98.6], ["cells", 68.4, 98.6], ["medkit", 81.6, 81.4, "12"], ["medkit", 44.0, 85.4, "1"], ["shells", 62.9, 80.6], ["grenades", 44.0, 81.4], ["grenades", 81.6, 85.4], ["bullets", 62.9, 89.6], ["medkit", 38.8, 81.0], ["medkit", 86.8, 90.6],
    ["barrel", 46.0, 79.0], ["barrel", 79.6, 78.0], ["barrel", 46.0, 94.6], ["barrel", 79.6, 94.6], ["brazier", 58.6, 81.6], ["brazier", 67.4, 81.6], ["brazier", 58.6, 88.4], ["brazier", 67.4, 88.4], ["ammo", 43.8, 84.0], ["ammo", 82.2, 84.0], ["bones", 55.0, 85.4], ["bones", 70.4, 85.0], ["bones", 62.4, 93.4], ["bottle", 72.5, 98.5], ["bottle", 49.5, 97.6],
    ["canister", 49.0, 80.0], ["canister", 76.0, 80.4], ["canister", 49.0, 94.4], ["canister", 76.0, 94.4], ["canister", 56.4, 76.0], ["canister", 69.6, 76.0],
    ["soldier_headless", 60.0, 78.4, "scrap", 40], ["soldier_sits", 54.9, 81.31, "shells", S], ["soldier_sits", 71.0, 88.71, "", N], ["soldier_face", 69.0, 94.0, "bullets", 130], ["soldier_half", 53.6, 96.0, "", 200], ["doctor_nailed", 57.0, 74.18, "", S], ["doctor_nailed", 69.0, 74.18, "", S],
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
    {"at": [7.0, 5.6, 35.0], "color": COLD, "power": 9, "reach": 11, "fx": "flicker", "halo": 2.0},
    # the plates shine from below when they are hot
    *[{"at": [x, y + 0.7, z], "color": "ff4a10", "power": 3.2, "reach": reach, "fx": "heat"} for x, y, z, reach in ((50.0, 0, 34.0, 10), (65.0, 0, 32.5, 11), (41.0, 1.5, 33.0, 10), (28.0, 1.5, 74.0, 11), (80.5, 0, 46.0, 8), (75.0, 0, 37.0, 8), (46.0, -6.5, 90.0, 8), (80.0, -6.5, 90.0, 8))],
    # the casting hall
    shaded(23.0, 8.0, 21.0, 3, AMBER, 24, 11, 3.8, shadow=True), shaded(23.0, 8.0, 32.4, 3, AMBER, 22, 11, 3.8, fx="flicker"), shaded(23.0, 8.0, 44.0, 3, AMBER, 22, 11, 3.8), shaded(41.0, 7.4, 20.6, 1.5, AMBER, 24, 12, 4.4), shaded(41.0, 7.4, 45.6, 1.5, AMBER, 24, 12, 4.4, shadow=True), shaded(35.0, 7.4, 33.0, 1.5, AMBER, 20, 11, 4.4),
    {"at": [50.0, 9.6, 20.0], "color": COLD, "power": 13, "reach": 17, "halo": 2.4}, {"at": [66.0, 9.6, 33.0], "color": COLD, "power": 14, "reach": 18, "halo": 2.4, "shadow": True}, {"at": [50.0, 9.6, 44.0], "color": COLD, "power": 12, "reach": 16, "halo": 2.4, "fx": "flicker"},
    {"at": [58.0, 1.4, 32.0], "color": "ff8a2a", "power": 20, "reach": 13, "fx": "fire", "halo": 2.6}, {"at": [56.0, 9.6, 32.0], "color": "ff7a22", "power": 9, "reach": 9, "fx": "fire"},
    # through the blades of the fans in the domes
    {"at": [57.0, 18.2, 32.0], "to": [57.0, 0, 32.1], "color": "ff9a4a", "power": 60, "reach": 27, "cone": 38.0, "pattern": "fan", "spin": 0.16, "beam": [1.5, 6.0, 0.16, 15.0, 0.0]},
    {"at": [86.5, 16.8, 32.5], "to": [86.5, 0, 32.6], "color": COLD, "power": 60, "reach": 26, "cone": 42.0, "pattern": "fan", "spin": 0.16, "beam": [1.6, 6.5, 0.16, 13.0, 0.0]},
    {"at": [7.5, 8.5, 35.0], "to": [7.5, 0, 35.1], "color": "ff9a4a", "power": 22, "reach": 11, "cone": 40.0, "pattern": "grate"},
    # the cooling chamber
    {"at": [75.0, 8.0, 32.0], "color": COLD, "power": 13, "reach": 16, "halo": 2.4}, {"at": [87.0, 8.6, 32.0], "color": "ffc27a", "power": 16, "reach": 14, "halo": 2.6, "shadow": True}, {"at": [101.0, 8.0, 24.0], "color": COLD, "power": 10, "reach": 14, "halo": 2.2}, {"at": [101.0, 8.0, 42.0], "color": COLD, "power": 10, "reach": 14, "halo": 2.2, "fx": "flicker"}, {"at": [84.0, 7.4, 46.0], "color": COLD, "power": 10, "reach": 14, "halo": 2.2}, {"at": [84.0, 7.4, 16.6], "color": AMBER, "power": 8, "reach": 12, "halo": 2.0},
    # the armoury, the fire of the cage falls into it
    {"at": [55.0, 1.3, 62.6], "color": COLD, "power": 7, "reach": 12, "halo": 1.8}, {"at": [71.0, 1.3, 62.6], "color": COLD, "power": 7, "reach": 12, "halo": 1.8}, {"at": [63.0, -1.3, 68.6], "color": FIRE, "power": 11, "reach": 11, "fx": "fire", "extra": True}, {"at": [63.0, 1.2, 58.0], "color": ALARM, "power": 5, "reach": 8, "fx": "pulse", "halo": 1.4},
    # the shambles
    *[{"at": [x, 3.2, z], "to": [x, -2.5, z + 0.1], "color": COLD, "power": 26, "reach": 11, "beam": [0.3, 4.6, 0.2, 2.9, 0.0], "swing": 0.5, "shadow": x == 87.6, **DOWN} for x, z in ((87.6, 63.0), (92.6, 70.0), (98.0, 63.6))],
    {"at": [80.6, 3.4, 65.6], "color": AMBER, "power": 9, "reach": 12, "fx": "flicker", "halo": 1.8}, {"at": [106.0, 3.4, 66.0], "color": AMBER, "power": 9, "reach": 12, "halo": 1.8},
    # the mill
    shaded(15.0, 6.6, 57.0, 3, AMBER, 20, 10, 1.2), shaded(23.6, 6.6, 57.0, 3, COLD, 18, 10, 1.2), {"at": [10.0, 7.0, 74.0], "color": FIRE, "power": 11, "reach": 14, "fx": "fire", "halo": 2.4}, *[{"at": [18.9, 2.6, z], "color": "ff4a10", "power": 9, "reach": 10, "fx": "pulse"} for z in (69.0, 79.0)],
    {"at": [29.0, 7.0, 67.6], "color": COLD, "power": 10, "reach": 14, "halo": 2.4, "shadow": True}, {"at": [29.0, 7.0, 80.4], "color": COLD, "power": 9, "reach": 13, "halo": 2.4}, {"at": [33.0, 3.8, 58.6], "color": AMBER, "power": 4, "reach": 9, "halo": 1.6},
    # the warden's hall: the slag lights it from below, the corners burn, over it two cold lamps
    {"at": [63.0, -5.2, 85.0], "color": "ff4a0a", "power": 26, "reach": 19, "fx": "fire", "shadow": True}, {"at": [61.2, -6.0, 85.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"}, {"at": [64.8, -6.0, 85.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"},
    *[{"at": [x, 1.4, z], "color": "ff7a22", "power": 13, "reach": 17, "halo": 2.4} for x, z in ((48, 77), (78, 77), (48, 97), (78, 97))],
    {"at": [63.0, 1.4, 80.0], "color": COLD, "power": 12, "reach": 14, "halo": 2.6, "shadow": True}, {"at": [63.0, 1.4, 91.0], "color": COLD, "power": 12, "reach": 14, "halo": 2.6, "shadow": True},
]
props += [
    # the way in
    spot(SPLAT2, 9.6, 34.6, 1.1), *on(trail((6.8, 33.8), (11.6, 34.9), (18.0, 34.6))), stain(HAND, 12.0, 4.35, 33.2, 0.62, out=OUT_W, turn=0),
    # the casting hall: the crane, cables, steam
    {"what": "truss", "from": [44.0, 10.4, 14], "to": [44.0, 10.4, 51], "wide": 1.5, "high": 0.9}, {"what": "truss", "from": [60.0, 10.4, 14], "to": [60.0, 10.4, 51], "wide": 1.5, "high": 0.9},
    *[{"what": "chain", "at": [x, 10.3, z], "long": n, "hook": True} for x, z, n in ((44.0, 24.0, 4.0), (44.0, 38.0, 5.6), (60.0, 26.0, 6.0), (60.0, 34.0, 5.0), (60.0, 45.0, 7.0))],
    cable([17.1, 9.0, 24.0], [36.0, 11.8, 24.0], 1.6), cable([39.0, 11.8, 41.0], [51.0, 11.8, 39.0], 1.6), cable([53.0, 11.8, 21.0], [69.9, 9.4, 24.0], 1.8), *torn([48.6, 11.9, 33.0], [48.9, 4.6, 33.3]),
    *[{"what": "steam", "at": [x, -0.15, z], "way": [way, 1.0, 0.0], "on": on_for, "off": 3.4, "power": 3.6} for x, z, way, on_for in ((54.95, 25.0, 0.6, 2.0), (59.05, 38.0, -0.6, 1.5), (54.95, 46.0, 0.6, 1.8))],
    *[spot(SOOT, x, z, size) for x, z, size in ((52.4, 27.4, 2.4), (62.0, 38.4, 2.6), (40.6, 37.2, 2.4), (27.6, 80.0, 2.4), (75.0, 41.0, 2.2), (81.0, 43.0, 2.0))], *on(trail((26.4, 31.8), (28.6, 36.0), (28.4, 40.4))), *on(trail((41.0, 33.4), (41.6, 37.6), (40.0, 42.0))), spot(SPLAT, 48.8, 38.0, 1.2), spot(SPLAT3, 62.0, 44.0, 1.3), spot(SPLAT2, 35.4, 20.4, 1.1),
    # the mill
    *on(trail((14.4, 56.6), (17.6, 60.6))), *on(trail((26.4, 72.0), (22.0, 73.6), (14.4, 73.0))), spot(SPLAT3, 32.0, 76.6, 1.2), cable([10.1, 7.2, 55.0], [27.9, 7.0, 60.0], 1.1), cable([4.1, 6.8, 70.0], [18.0, 7.9, 74.0], 1.3), cable([22.0, 7.9, 74.0], [34.9, 7.0, 79.0], 1.3), {"what": "steam", "at": [23.9, 1.55, 77.0], "way": [0.5, 1.0, 0.0], "on": 1.6, "off": 3.4, "power": 3.4},
    # the cooling chamber
    *[{"what": "steam", "at": at, "way": way, "on": 1.8, "off": 3.2, "power": 3.4} for at, way in (([77.55, -0.15, 32.5], [0.6, 1.0, 0.0]), ([86.5, -0.15, 41.45], [0.0, 1.0, -0.6]), ([92.9, -0.15, 26.1], [-0.6, 1.0, 0.4]))],
    *on(trail((78.4, 17.0), (82.6, 16.0), (90.0, 16.6))), *on(trail((92.0, 32.4), (86.8, 32.4))), spot(SPLAT3, 101.0, 38.0, 1.2), cable([71.1, 7.6, 24.0], [87.0, 9.9, 28.0], 1.6), cable([88.0, 9.9, 36.0], [103.9, 7.8, 40.0], 1.6), {"what": "chain", "at": [86.0, 9.95, 29.6], "long": 3.4, "hook": True},
    # the armoury
    *on(trail((63.0, 60.6), (62.6, 64.6), (62.9, 68.4))), spot(STEPS, 64.6, 66.4, 0.75, turn=140), cable([50.1, 1.2, 60.0], [67.0, 1.75, 62.0], 0.8), spot(SPLAT2, 73.6, 64.0, 1.1),
    # the shambles
    *[{"what": "shade", "at": [x, 3.5, z], "rod": 0.95, "color": COLD, "swing": 0.5} for x, z in ((87.6, 63.0), (92.6, 70.0), (98.0, 63.6))],
    *[{"what": "chain", "at": [x, 4.45, z], "long": n, "hook": True} for x, z, n in ((82.0, 61.0, 2.8), (84.6, 66.0, 3.4), (89.4, 60.6, 2.4), (90.4, 68.0, 3.6), (95.0, 67.0, 3.2), (95.6, 59.0, 2.2), (101.0, 65.0, 3.0), (103.4, 71.0, 2.6), (80.0, 72.0, 2.2))],
    *on(trail((80.8, 64.6), (78.6, 63.0))), spot(SPLAT3, 106.0, 64.6, 1.4), spot(POOL, 81.6, 68.4, 1.8), {"what": "steam", "at": [84.3, -2.6, 72.4], "way": [0.6, 1.0, -0.2], "on": 1.5, "off": 3.0, "power": 3.4}, cable([78.1, 3.6, 70.0], [93.0, 4.4, 66.0], 1.0), cable([93.4, 4.4, 66.0], [108.9, 3.6, 68.0], 1.1),
    # the warden's hall: many came here, nobody left
    *on(trail((62.9, 75.4), (62.2, 78.6), (59.4, 80.2))), spot(SPLAT3, 56.6, 87.6, 1.5), *[spot(SOOT, x, z, size) for x, z, size in ((66.6, 89.4, 2.6), (58.4, 90.2, 2.2), (71.6, 83.6, 2.2), (48.6, 88.8, 2.4), (77.2, 90.0, 2.4))], *on(trail((62.6, 92.8), (66.0, 90.0))), cable([43.1, -0.4, 80.0], [55.0, 1.8, 79.5], 1.2), cable([71.0, 1.8, 90.0], [82.9, -0.6, 87.0], 1.2),
    *[{"what": "chain", "at": [x, 1.95, z], "long": 3.4, "hook": True} for x, z in ((52.0, 81.0), (74.0, 81.0), (52.0, 92.0), (74.0, 92.0))],
    {"what": "vault", "box": [43, 74, 83, 100], "spring": -1.0, "top": 4.6, "ribs": [43, 51, 59, 67, 75, 83], "tex": "wall_basalt"},
    # domes, in their crowns a fan before the fire; kerbs round the pools
    {"what": "dome", "at": [57.0, 0, 32.0], "r": 8.4, "spring": 12, "top": 18.5, "ribs": 12}, {"what": "dome", "at": [86.5, 0, 32.5], "r": 9.6, "spring": 10, "top": 17, "ribs": 14, "sky": "#8fc4ff"},
    {"what": "dome", "at": [7.5, 0, 35.0], "r": 3.2, "spring": 6.2, "top": 8.6, "ribs": 8},
    *[{"what": "kerb", "at": [q[0], 0, q[1]]} for q in m.pools],
    # what turns and pours
    {"what": "gear", "at": [69.45, 7.7, 29.2], "out": OUT_W, "r": 2.6, "teeth": 18}, {"what": "gear", "at": [69.45, 7.7, 34.4], "out": OUT_W, "r": 2.6, "teeth": 18, "speed": -1, "phase": 0.5},
    {"what": "gear", "at": [38.4, 8.0, 14.55], "out": OUT_S, "r": 2.6, "teeth": 20}, {"what": "gear", "at": [42.3, 8.0, 14.55], "out": OUT_S, "r": 1.3, "teeth": 10, "speed": -2, "phase": 0.5},
    {"what": "gear", "at": [4.55, 5.3, 73.4], "out": OUT_E, "r": 1.9, "teeth": 16}, {"what": "gear", "at": [4.55, 5.3, 76.25], "out": OUT_E, "r": 0.95, "teeth": 8, "speed": -2, "phase": 0.5},
    {"what": "ladle", "at": [55.5, 5.6, 32.0], "top": 12.0, "down": -0.5},
    *[pipe for x, z, r, y in FURNACES for pipe in collar(x, z, r, y)],
    # what they wrote
    words("hot_plates", 12.0, 4.8, 37.6, OUT_W, 0.8), words("feed_fire", 17.0, 4.9, 30.6, OUT_E), words("days", 24.8, 4.9, 51.0, OUT_N), words("draught", 27.6, 4.9, 14.0, OUT_S, 0.9), words("no_exit", 40.0, 3.4, 51.0, OUT_N), words("more_heat", 50.6, 1.9, 14.0, OUT_S), words("no_down", 52.0, 1.9, 51.0, OUT_N, 0.9),
    words("god_below", 80.6, 5.2, 14.0, OUT_S, 0.9), words("hears", 71.0, 1.9, 26.6, OUT_E), words("hollow", 84.0, 1.9, 50.0, OUT_N, 0.9), words("ort", 57.6, -0.7, 57.0, OUT_S, 0.8), words("orders", 68.6, -0.7, 57.0, OUT_S, 0.8), words("feed", 78.0, -0.5, 66.6, OUT_E, 0.8), words("save_us", 109.0, -0.5, 63.6, OUT_W, 0.9),
    words("saw_door", 9.0, 3.4, 83.0, OUT_N, 0.9), words("behind_them", 9.0, 5.5, 30.0, OUT_S, 0.8), words("dont_wake", 58.0, -4.4, 100.0, OUT_N), words("run", 68.4, -4.4, 100.0, OUT_N), words("eye", 63.0, -6.5, 96.0, (0, 1, 0), 1.1),
]
props += bled(things, height)

for t in things:  # nothing stands in a wall
    assert not legend[m.grid[int(t[2])][int(t[1])]].get("solid"), f"in a wall: {t}"

m.place(things, legend, [
    # two smithies: a fire, an anvil, iron beside it
    ["anvil", 19.7, 24.4, 100], ["ingots", 18.3, 21.6, 90], ["anvil", 13.8, 77.2, 60], ["ingots", 15.3, 78.6, 90],
    # cast at the channel, and stacked with the goods
    ["ingots", 53.8, 16.2, 90], ["ingots", 53.8, 17.6, 90], ["ingots", 59.9, 47.6, 90], ["ingots", 82.5, 48.8, 0], ["ingots", 26.6, 58.8, 0],
    # the warden runs into these, see Boss
    ["pillar", 65.5, 77.0, 192], ["pillar", 48.0, 96.0, 12], ["pillar", 67.5, 96.0, 57], ["pillar", 79.0, 85.0, 12], ["pillar", 46.0, 85.0, 147], ["pillar", 58.0, 77.0, 327],
])

m.save("forge", "Сектор Ноль: ядро", "forge", [4.4, 34.9, 0], legend, things, lights=lights, props=props, par=720,
       after=["Ядро погасло, но под ним бьётся сердце.", "Клеть идёт глубже: там кто-то молится."])
