"""Builds data/levels/lab_old.json, the laboratories as they were until 0.3 (--draft=lab_old): python tools/make_lab_old.py

The cryo hall is the middle: two doors lead south to the laboratories, the blue one
west to the machines and the balcony, the red one east to the last hall. The card
lies on an island in the coolant; the bridge to it is raised from the balcony.
Two rings: hall - labs - hall, and labs - surgery - machines - corridor - labs.
Room to fight: halls 16 m and wider, a clear way round everything in them, ways
of 4 m and more, two ways out of every hall, something to climb in most.
"""
from level_kit import bled, rounded, words, AMBER, DRAG, HAND, POOL, SPLAT, SPLAT2, SPLAT3, STEPS, Map, alarm, cable, stain, torn, trail

m = Map(113, 109)
rect = m.rect

COLD = [0.82, 0.94, 1.0]
COLD_LAMP = "8fc8ff"
legend = {
    "#": {"solid": True},
    "C": {"solid": True, "wall": "wall_cryo"},
    "K": {"solid": True, "wall": "wall_rack"},
    "P": {"solid": True, "wall": "wall_lab_dark"},
    # the way in
    "a": {"floor": 0, "ceil": 3.6, "light": COLD, "wall": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "b": {"floor": 0, "ceil": 4.4, "light": [0.74, 0.86, 0.92], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "B": {"floor": 0, "ceil": 4.4, "light": [1.0, 1.12, 1.2], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "w": {"floor": 1.0, "ceil": 2.3, "light": COLD, "wall": "wall_lab_dark", "riser": "wall_lab", "header": "wall_lab", "floor_tex": "floor_lift",
          "ceil_tex": "ceil_lab"},  # a window without glass
    # the cryo hall
    "h": {"floor": 0, "ceil": 8, "light": [0.62, 0.76, 0.86], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "l": {"floor": 0, "ceil": 8, "light": [0.95, 1.12, 1.22], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "p": {"floor": -1.8, "ceil": 10, "light": [0.5, 0.98, 1.15], "fx": "pulse", "wall": "wall_lab_dark", "riser": "wall_lab_dark",
          "floor_tex": "coolant", "ceil_tex": "ceil_lab", "hurt": 24, "slows": 0.55},
    "i": {"floor": 1.0, "ceil": 10, "light": [1.15, 1.1, 1.1], "wall": "wall_lab", "riser": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    "=": {"floor": -2.1, "ceil": 10, "lift": {"to": 0.5, "speed": 1.5, "wait": 1e9, "trap": "bridge"}, "light": [0.8, 1.1, 1.2],
          "wall": "wall_lab", "riser": "lift_side", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "s": {"stairs": {"dir": "x-", "from": -1.8, "to": 0}, "ceil": 10, "light": [0.6, 1.0, 1.1], "riser": "riser", "ceil_tex": "ceil_lab"},
    "t": {"stairs": {"dir": "x+", "from": -1.8, "to": 0}, "ceil": 10, "light": [0.6, 1.0, 1.1], "riser": "riser", "ceil_tex": "ceil_lab"},
    "f": {"floor": 0.9, "ceil": 8, "light": COLD, "riser": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    # behind the blue door: machines, stairs, the balcony with the switch
    "U": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "blue"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_blue", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "k": {"floor": 0, "ceil": 2.8, "light": [0.5, 0.62, 0.66], "fx": "flicker", "wall": "wall_pipes", "floor_tex": "floor_grate"},
    "v": {"floor": 0, "ceil": 6.4, "light": [0.6, 0.92, 0.82], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "V": {"floor": 0, "ceil": 6.4, "light": [0.8, 1.1, 1.0], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab_lamp"},
    "S": {"stairs": {"dir": "x+", "from": 0, "to": 3}, "ceil": 8, "light": 0.85, "wall": "wall_lab_dark", "riser": "riser", "ceil_tex": "ceil_lab"},
    "G": {"floor": 3, "ceil": 8, "light": [0.7, 0.82, 0.9], "wall": "wall_lab_dark", "riser": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_grate",
          "ceil_tex": "ceil_lab"},
    "g": {"floor": 3, "ceil": 8, "light": [1.0, 1.14, 1.2], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab_lamp"},
    "n": {"floor": 3, "ceil": 5, "light": 1.2, "wall": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_lift"},
    "X": {"solid": True, "wall": "wall_switch", "switch": {"id": "bridge", "say": "МОСТ ПОДНЯТ"}},
    # the laboratories
    "c": {"floor": 0, "ceil": 4.2, "light": [0.86, 1.0, 1.06], "fx": "flicker", "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "1": {"floor": 0, "ceil": 5.2, "light": [0.95, 0.9, 0.8], "fx": "flicker", "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "4": {"floor": 0.9, "ceil": 5.2, "light": [1.1, 1.05, 0.95], "riser": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    "2": {"floor": 0, "ceil": 5.2, "light": [0.58, 1.0, 1.2], "fx": "pulse", "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "3": {"floor": 0, "ceil": 5.2, "light": [1.0, 0.6, 0.55], "fx": "pulse", "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "5": {"floor": 0.5, "ceil": 5.2, "light": [0.9, 1.0, 1.3], "riser": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    # the last hall: the switch is at one end, the lift it opens at the other
    "R": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_red", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "y": {"floor": 0, "ceil": 8, "light": [0.66, 0.72, 0.84], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "Y": {"floor": 0, "ceil": 8, "light": [1.0, 1.08, 1.2], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "q": {"floor": -0.5, "ceil": 8, "light": [0.5, 0.98, 1.15], "fx": "pulse", "wall": "wall_lab_dark", "riser": "wall_lab_dark", "floor_tex": "coolant",
          "ceil_tex": "ceil_lab", "hurt": 24, "slows": 0.55},
    "j": {"floor": 0, "ceil": 8, "light": [0.75, 0.95, 1.05], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "z": {"floor": 1.5, "ceil": 8, "light": [0.85, 0.92, 1.05], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "u": {"stairs": {"dir": "z-", "from": 0, "to": 1.5}, "ceil": 8, "light": [0.8, 0.88, 1.0], "riser": "riser", "ceil_tex": "ceil_lab"},
    "N": {"floor": 1.5, "ceil": 3.5, "light": 1.2, "wall": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_lift"},
    "L": {"solid": True, "wall": "wall_switch", "switch": {"id": "lift", "say": "КЛЕТЬ ОТКРЫТА НА ТОМ КОНЦЕ"}},
    "e": {"floor": 0, "ceil": 3.4, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_lab_dark", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_blue"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_grate"},
    "{": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "bridge"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab", "floor_tex": "floor_grate"},
    "]": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "lift"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_grate"},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.7, 0.3, 0.26], "wall": "wall_pipes", "floor_tex": "floor_grate"},
    # the gallery of specimens
    "d": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "J": {"floor": 0, "ceil": 5.6, "light": [0.4, 0.8, 0.55], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "6": {"floor": 0.75, "ceil": 5.6, "light": [0.6, 1.0, 0.75], "riser": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    "7": {"floor": 1.5, "ceil": 5.6, "light": [0.6, 1.0, 0.75], "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    # secrets
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab", "floor_tex": "floor_slab"},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_slab"},
    "&": {"floor": 1.5, "door": {"to": 4.0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_slab"},
    "o": {"floor": 0, "ceil": 2.7, "light": [1.1, 1.0, 0.7], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "O": {"floor": 1.5, "ceil": 4.2, "light": [1.1, 1.0, 0.7], "wall": "wall_metal", "floor_tex": "floor_lift"},
}

legend.update({
    "9": {"floor": 0.9, "ceil": 4.4, "light": COLD, "riser": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},  # the desk of the reception
    "r": {"floor": 0, "ceil": 8, "light": [0.7, 0.9, 1.0], "wall": "wall_lab", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},  # the edge of the coolant
    "H": {"floor": 1.5, "ceil": 8, "light": [0.75, 0.9, 1.0], "wall": "wall_lab", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "<": {"stairs": {"dir": "x+", "from": 0, "to": 1.5}, "ceil": 8, "light": 0.85, "wall": "wall_lab", "riser": "riser", "ceil_tex": "ceil_lab"},
    ">": {"stairs": {"dir": "x-", "from": 0, "to": 1.5}, "ceil": 8, "light": 0.85, "wall": "wall_lab", "riser": "riser", "ceil_tex": "ceil_lab"},
    "x": {"floor": 0, "ceil": 4.2, "light": [1.0, 1.12, 1.2], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "W": {"stairs": {"dir": "z+", "from": 0, "to": 1.5}, "ceil": 8, "light": [0.8, 0.88, 1.0], "wall": "wall_lab_dark", "riser": "riser", "ceil_tex": "ceil_lab"},
    # under the laboratories: where they cut, where they kept the cold ones, where the machines think, what grew from it
    "α": {"floor": 0, "ceil": 5, "light": [0.7, 0.85, 0.9], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab", "riser": "riser"},
    "β": {"floor": 0, "ceil": 5, "light": [1.0, 1.15, 1.2], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp", "riser": "riser"},
    "γ": {"floor": 0.5, "ceil": 5, "light": [0.7, 0.85, 0.9], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab", "riser": "wall_hazard"},
    "δ": {"floor": 0, "ceil": 5.6, "light": [0.45, 0.62, 0.95], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "ε": {"floor": 0, "ceil": 5.2, "light": [0.85, 0.45, 0.38], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_tile", "ceil_tex": "wall_flesh"},
    "ζ": {"floor": -0.5, "ceil": 5.2, "light": [0.95, 0.35, 0.28], "wall": "wall_flesh", "floor_tex": "ichor", "ceil_tex": "wall_flesh", "hurt": 10, "riser": "wall_flesh"},
    "η": {"floor": 1.0, "ceil": 5.2, "light": [0.85, 0.45, 0.38], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_grate", "ceil_tex": "wall_flesh", "riser": "wall_flesh"},
    "θ": {"floor": 0.5, "ceil": 5.2, "light": [0.85, 0.45, 0.38], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_grate", "ceil_tex": "wall_flesh", "riser": "wall_flesh"},
    "κ": {"floor": 0, "ceil": 5, "light": [0.5, 0.8, 1.1], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "λ": {"floor": 0, "ceil": 5, "light": [0.75, 1.05, 1.3], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "E": {"solid": True, "wall": "wall_flesh"},
})

for letter in "pi=st":  # the wall over the coolant, where the ceiling goes up
    legend[letter]["wall"] = legend[letter]["header"] = "wall_lab_dark"
legend["ρ"] = {**legend["p"], "ceil_tex": "ceil_lab_lamp"}
legend["0"] = {**legend["1"], "ceil_tex": "ceil_lab"}

# the way in: the lift and the reception
rect("a", 2, 40, 9, 47)
rect("D", 10, 42, 10, 45)
rect("b", 11, 36, 24, 51)
for x, z in ((13, 38), (13, 48), (21, 43)):
    rect("B", x, z, x + 1, z + 1)
rect("b", 25, 41, 25, 46)
rect("w", 25, 38, 25, 39)
rect("w", 25, 48, 25, 49)
rect("9", 17, 42, 18, 45)
for x, z in ((15, 39), (15, 48), (20, 39), (20, 48)):
    rect("P", x, z, x, z)
# the cryo hall
rect("h", 26, 28, 67, 63)
rect("r", 35, 36, 58, 55)
for x, z in ((28, 42), (65, 42), (46, 30), (37, 58), (56, 58)):
    rect("l", x, z, x + 1, z + 1)
rect("p", 36, 37, 57, 54)  # wider than one can jump; the island is too high for a jump out of a dash, the bridge is the step up to it
for x, z in ((40, 41), (52, 41), (40, 50), (52, 49)):
    rect("ρ", x, z, x + 1, z + 1)
rect("i", 44, 43, 50, 48)
rect("=", 46, 49, 48, 54)
rect("s", 36, 38, 39, 39)
rect("t", 54, 52, 57, 53)
for x, z in ((30, 32), (62, 32), (30, 56), (62, 56)):
    rect("C", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((38, 32, 41, 32), (52, 32, 55, 32), (30, 38, 30, 40), (30, 48, 30, 50), (63, 37, 63, 39), (63, 49, 63, 51)):
    rect("f", x0, z0, x1, z1)
rect("H", 40, 60, 53, 63)
rect("<", 35, 61, 39, 63)
rect(">", 54, 61, 58, 63)
# machines and the balcony
rect("U", 25, 30, 25, 32)
rect("k", 18, 29, 24, 33)
rect("k", 18, 27, 22, 28)
rect("v", 7, 5, 25, 26)
for x, z in ((15, 9), (15, 20), (9, 15), (21, 15)):
    rect("V", x, z, x + 1, z + 1)
for x, z0, z1 in ((10, 8, 11), (20, 8, 11), (10, 19, 22), (20, 19, 21)):
    rect("K", x, z0, x + 1, z1)
rect("S", 26, 13, 33, 17)
rect("G", 34, 13, 59, 27)
for x, z in ((38, 20), (46, 20), (54, 20)):
    rect("g", x, z, x + 1, z + 1)
for x, z in ((42, 18), (50, 18)):
    rect("P", x, z, x + 1, z + 1)
rect("n", 46, 12, 46, 12)
rect("X", 46, 11, 46, 11)
# the laboratories
rect("D", 29, 64, 31, 64)
rect("D", 62, 64, 64, 64)
rect("c", 22, 65, 85, 70)
for x in (26, 44, 54, 73, 82):
    rect("x", x, 67, x + 1, 68)
for x in (36, 58, 78):  # it narrows, or one would see from end to end
    rect("P", x, 65, x + 1, 65)
    rect("P", x, 70, x + 1, 70)
rect("0", 20, 72, 37, 87)
for x in (22, 28, 34):
    for z in (74, 79, 84):
        rect("1", x, z, x + 1, z + 1)
rect("2", 41, 72, 58, 87)
rect("3", 62, 72, 79, 87)
rect("2", 38, 79, 40, 82)
rect("2", 59, 79, 61, 82)
for x in (27, 48, 69):
    rect("D", x, 71, x + 2, 71)
for x in (22, 33, 43, 55, 64, 75):
    rect("w", x, 71, x + 1, 71)
rect("4", 24, 76, 25, 82)
rect("4", 32, 76, 33, 79)
rect("4", 28, 85, 31, 85)
for x in (44, 54):
    for z in (75, 82):
        rect("C", x, z, x + 1, z + 3)
for x, z in ((65, 74), (75, 74), (65, 84), (75, 84)):
    rect("C", x, z, x + 1, z + 1)
rect("5", 69, 77, 72, 81)
# the last hall
rect("R", 68, 44, 68, 46)
rect("k", 69, 43, 75, 47)
rect("y", 76, 20, 99, 62)
for x, z in ((79, 25), (95, 25), (87, 38), (79, 44), (87, 57)):
    rect("Y", x, z, x + 1, z + 1)
rect("z", 76, 14, 99, 19)
rect("u", 85, 20, 90, 22)
rect("q", 76, 29, 99, 32)
rect("j", 79, 29, 82, 32)
rect("j", 93, 29, 96, 32)
rect("q", 76, 48, 99, 51)
rect("j", 85, 48, 90, 51)
rect("W", 95, 34, 99, 36)  # a ledge at the side
rect("z", 95, 37, 99, 42)
rect("u", 95, 43, 99, 45)
for x, z in ((82, 36), (90, 36), (82, 42), (90, 42), (81, 55), (92, 55)):
    rect("C", x, z, x + 1, z + 1)
rect("N", 87, 13, 87, 13)
rect("L", 87, 12, 87, 12)
rect("]", 94, 63, 96, 63)
rect("a", 92, 64, 99, 70)
rect("e", 94, 66, 96, 68)
# closets
rect("[", 80, 78, 80, 80)
rect("m", 81, 76, 84, 82)
rect("[", 21, 66, 21, 68)
rect("m", 16, 64, 20, 69)
rect("{", 25, 56, 25, 58)
rect("m", 20, 54, 24, 60)
rect("{", 68, 32, 68, 34)
rect("m", 69, 30, 73, 36)
rect("]", 100, 24, 100, 26)
rect("m", 101, 22, 105, 28)
rect("]", 100, 54, 100, 56)
rect("m", 101, 52, 105, 58)
rect("]", 75, 54, 75, 56)
rect("m", 70, 52, 74, 58)
# the gallery of specimens
rect("d", 19, 78, 19, 80)
rect("J", 2, 71, 18, 88)
rect("7", 2, 83, 7, 88)
rect("6", 8, 84, 9, 87)
# under the laboratories
rect("d", 13, 89, 15, 89)
rect("m", 13, 90, 15, 90)
rect("ε", 2, 91, 26, 107)
rect("ζ", 11, 97, 16, 101)
rect("η", 2, 103, 8, 107)
rect("θ", 9, 104, 10, 106)
for x, z in ((6, 95), (20, 94), (20, 103)):
    rect("E", x, z, x + 1, z + 1)
rect("m", 27, 97, 31, 100)
rect("κ", 32, 94, 54, 106)
for x, z in ((34, 100), (43, 97), (43, 103), (51, 100)):
    rect("λ", x, z, x + 1, z + 1)
for x in (37, 47):
    for z in (97, 102):
        rect("C", x, z, x + 2, z + 1)
rect("m", 55, 97, 59, 100)
rect("d", 69, 88, 71, 88)
rect("m", 69, 89, 71, 89)
rect("α", 60, 90, 79, 105)
for x in (65, 73):
    rect("β", x, 96, x + 1, 97)
rect("γ", 60, 104, 79, 105)
rect("m", 80, 96, 83, 99)
rect("δ", 84, 89, 105, 105)
for x in (88, 94, 100):
    rect("K", x, 91, x + 1, 94)
    rect("K", x, 100, x + 1, 103)
rect("k", 86, 65, 89, 87)
rect("d", 87, 88, 88, 88)
# secrets: by the reception, behind the machines, under the cryo store, by the last switch, behind the thinking machines
rect("!", 13, 35, 14, 35)
rect("o", 10, 31, 16, 34)
rect("?", 6, 14, 6, 15)
rect("o", 1, 12, 5, 17)
rect("?", 49, 88, 50, 88)
rect("o", 46, 89, 53, 92)
rect("&", 75, 16, 75, 17)
rect("O", 70, 14, 74, 19)
rect("!", 106, 96, 106, 97)
rect("o", 107, 94, 110, 99)

# a monster has a direction; "23" at the end: only on the second and third skill; "a": an ambush, noise does not wake it
things = [
    # what can be heard, see data/voices.json
    ["recorder", 26.4, 65.5, "tape_27"], ["recorder", 75.4, 90.5, "tape_04"],
    ["loudspeaker", 11.4, 48.6], ["loudspeaker", 26.4, 55.0], ["loudspeaker", 44.6, 65.4], ["loudspeaker", 39.4, 94.4], ["loudspeaker", 76.4, 36.6],
    # the way in
    ["med", 2.6, 43.0], ["box", 9.4, 47.4, "shells"], ["bones", 4.0, 45.6], ["locker", 3.5, 40.5, "bullets"], ["console", 2.5, 46.4], ["shells", 2.8, 41.6], ["bullets", 5.0, 41.0],
    ["bench", 7.4, 40.5, 0], ["terminal", 11.5, 41.0, "lab1"], ["bottle", 23.5, 36.6], ["canister", 23.4, 50.8], ["tank", 11.6, 36.6], ["tank", 11.6, 51.4], ["bed", 12.6, 50.0, 90], ["gurney", 22.4, 37.6, 156], ["med", 18.5, 51.4], ["bones", 20.6, 41.4],
    ["crawler", 22.0, 44.0, 180], ["crawler", 21.6, 48.8, 180, "23"],
    ["armor", 11.0, 32.0], ["cells", 13.0, 31.8], ["medkit", 15.4, 32.0], ["part", 11.0, 33.4],
    # the cryo hall: the one with the card is seen first
    ["key_red", 47.5, 45.5], ["shooter", 45.4, 46.6, 180], ["crawler", 33.0, 53.0, -150], ["hunter", 59.0, 30.0, 150],
    ["shooter", 65.6, 54.0, 180], ["crawler", 58.6, 57.6, 180], ["moth", 53.6, 40.0, 180], ["moth", 40.0, 51.6, 180, "23"], ["hunter", 44.0, 57.6, 180, "3"],
    ["shooter", 47.0, 61.6, -90],
    ["tank", 27.0, 35.0], ["tank", 27.0, 53.4], ["tank", 66.8, 40.4], ["tank", 66.8, 50.2], ["tank", 41.0, 63.0], ["tank", 52.6, 63.0], ["barrel", 33.6, 30.4], ["barrel", 60.4, 59.4], ["box", 66.4, 62.4, "cells"], ["ammo", 27.0, 59.4],
    ["terminal", 59.5, 63.5, "lab2"], ["console", 26.5, 37.0], ["bed", 32.6, 60.6, 0], ["bed", 62.0, 29.6, 0], ["gurney", 34.4, 34.0, 60], ["generator", 65.6, 59.0, 0],
    ["canister", 27.0, 28.8], ["canister", 66.6, 28.8], ["canister", 66.6, 29.8], ["canister", 33.4, 62.8], ["canister", 44.6, 28.8],
    ["medkit_small", 27.2, 62.6], ["shells", 65.8, 41.6], ["medkit", 36.0, 29.0], ["armor", 46.8, 62.8], ["bullets", 60.0, 62.6], ["shells", 27.4, 47.6], ["medkit_small", 58.0, 29.0],
    # the laboratories
    ["crawler", 43.0, 67.4, 180], ["hunter", 74.0, 67.4, 180], ["crawler", 52.0, 66.4, 180, "3"], ["med", 47.4, 70.4], ["box", 23.0, 69.8, "shells"], ["canister", 72.6, 65.8], ["locker", 40.4, 65.5, "bullets"], ["locker", 41.4, 65.5], ["bed", 66.8, 69.4, 0],
    ["gurney", 34.0, 69.2, 58], ["medkit_small", 84.8, 69.8], ["console", 52.5, 65.5],
    ["crawler", 29.0, 79.0, -90], ["crawler", 35.4, 84.4, 180], ["shooter", 22.0, 85.6, -60, "23"], ["gun_shotgun", 21.6, 73.6], ["shells", 36.4, 73.6],
    ["medkit", 21.0, 86.8], ["bullets", 30.0, 86.8], ["tank", 20.7, 82.7], ["tank", 37.0, 86.6], ["bones", 28.4, 82.8], ["bed", 28.6, 75.0, 90], ["bed", 22.4, 84.0, 0], ["console", 20.5, 75.5], ["canister", 26.6, 72.8], ["med", 37.5, 76.0],
    ["hunter", 46.0, 86.6, -90, "a"], ["stalker", 50.6, 86.0, -90], ["shooter", 57.4, 84.6, -120], ["crawler", 42.4, 73.6, 90],
    ["cells", 58.0, 86.6], ["shells", 41.8, 86.8], ["canister", 57.8, 73.0], ["canister", 42.0, 80.0], ["bed", 49.6, 77.0, 0], ["generator", 49.6, 82.0, 0],
    ["shooter", 77.8, 80.6, -160], ["hunter", 63.4, 86.4, -60, "23"], ["key_blue", 71.0, 79.5], ["medkit_small", 79.0, 73.0], ["bullets", 63.0, 72.8], ["hung", 73.8, 76.0], ["tank", 63.0, 77.6], ["tank", 78.8, 83.0], ["canister", 78.8, 86.6], ["cocoon", 63.6, 82.6], ["console", 74.5, 87.5],
    ["hunter", 82.4, 78.4, 180], ["crawler", 83.4, 80.6, 180], ["shooter", 83.8, 77.0, 180, "3"], ["crawler", 18.6, 66.8, 0], ["crawler", 17.4, 68.0, 0, "23"],
    # the gallery of specimens
    ["tank", 5.0, 73.6], ["tank", 9.6, 73.6], ["tank", 14.2, 73.6], ["tank", 5.0, 80.6], ["tank", 9.6, 80.6], ["tank", 14.2, 86.6], ["tank", 2.6, 77.0], ["post", 17.6, 72.0], ["ammo", 17.8, 83.4], ["bones", 11.0, 77.4], ["bones", 5.4, 85.0], ["hung", 9.8, 77.0],
    ["barrel", 17.6, 88.0], ["bottle", 6.5, 71.6], ["cocoon", 3.0, 74.8], ["cocoon", 17.0, 86.0], ["console", 18.5, 75.0],
    ["burster", 6.6, 77.0, 0, "a"], ["crawler", 15.4, 86.4, -90, "a"], ["crawler", 3.4, 79.6, 0, "23a"], ["shooter", 5.4, 86.2, -45], ["hunter", 16.0, 74.0, 90, "3a"],
    ["armor", 2.8, 85.0], ["medkit", 4.4, 88.0], ["grenades", 6.8, 88.0], ["cells", 9.0, 85.6], ["shells", 2.6, 72.0],
    # machines
    ["hunter", 16.0, 16.0, 90, "a"], ["crawler", 8.4, 13.0, 0, "23a"], ["shooter", 24.0, 7.0, 110], ["crawler", 16.0, 12.0, 90], ["gun_rifle", 8.4, 24.8], ["generator", 15.8, 13.8, 0], ["generator", 15.8, 17.8, 0],
    ["bullets", 15.6, 6.0], ["medkit", 8.0, 6.0], ["box", 8.0, 9.4, "bullets"], ["barrel", 24.6, 25.4], ["hung", 14.6, 19.6], ["bottle", 12.5, 5.6], ["console", 18.5, 5.5], ["console", 7.5, 18.5], ["rack", 12.5, 26.5], ["rack", 13.5, 26.5], ["rack", 14.5, 26.5], ["canister", 7.8, 7.4], ["canister", 24.4, 22.8], ["gurney", 17.8, 23.4, 124],
    ["brute", 37.0, 16.0, 180], ["shooter", 51.0, 25.4, 90], ["shooter", 57.0, 17.6, 180, "23"], ["crawler", 45.0, 15.4, 180], ["shells", 58.6, 14.4], ["cells", 35.0, 26.0], ["medkit_small", 58.8, 26.2],
    ["tank", 35.4, 20.0], ["tank", 58.4, 22.0], ["console", 43.5, 13.5], ["console", 49.5, 13.5], ["canister", 48.8, 26.0], ["canister", 49.8, 26.2], ["rack", 55.5, 13.5], ["rack", 56.5, 13.5], ["pallet", 40.0, 25.6],
    ["gun_lance", 2.4, 13.4], ["cells", 2.4, 15.0], ["medkit", 2.4, 16.4],
    # company for the one who comes back over the bridge
    ["brute", 22.4, 57.0, 0], ["crawler", 21.4, 58.6, 0, "23"], ["hunter", 70.6, 32.0, 180], ["crawler", 71.8, 34.4, 180], ["shooter", 72.4, 31.2, 180, "3"],
    # under the cryo store
    ["armor", 47.4, 91.4], ["medkit", 49.4, 91.6], ["shells", 51.0, 91.4], ["bullets", 52.6, 91.4], ["part", 52.8, 89.8],
    # the last hall
    ["checkpoint", 77.4, 45.5, 0], ["gun_launcher", 78.0, 23.4], ["gun_burner", 80.0, 23.4], ["fuel", 97.8, 23.4], ["fuel", 97.6, 61.4], ["grenades", 98.6, 21.4], ["grenades", 98.6, 61.4], ["moth", 88.0, 49.6, -90], ["moth", 94.6, 30.4, 180, "23"], ["moth", 80.6, 49.6, -90, "3"],
    ["shooter", 80.0, 16.6, 90], ["shooter", 96.0, 16.6, 90, "23"], ["hunter", 92.6, 39.6, 180], ["crawler", 84.0, 45.6, 180], ["shooter", 97.0, 39.6, 180],
    ["brute", 87.6, 25.4, 90], ["shooter", 97.0, 59.0, -120], ["hunter", 79.0, 60.0, -60, "3"],
    ["medkit", 77.0, 34.4], ["shells", 94.0, 40.4], ["bullets", 77.0, 42.0], ["cells", 98.8, 27.4], ["armor", 98.6, 15.0], ["medkit", 77.0, 21.0],
    ["medkit_small", 97.4, 46.6, "12"], ["shells", 77.0, 61.0], ["armor", 98.4, 41.4],
    ["tank", 77.0, 60.0], ["tank", 98.8, 47.2], ["barrel", 86.0, 47.0], ["barrel", 93.6, 27.6], ["ammo", 77.0, 53.0], ["med", 99.4, 57.6], ["hung", 85.0, 39.6], ["hung", 93.0, 58.0], ["console", 91.5, 14.5], ["console", 83.5, 14.5],
    ["generator", 77.6, 38.0, 90], ["rack", 99.4, 60.0], ["gurney", 88.0, 54.6, 76], ["pallet", 91.0, 24.4], ["canister", 98.6, 28.0], ["canister", 77.6, 46.9], ["canister", 78.4, 35.0], ["canister", 98.4, 52.8], ["canister", 82.0, 61.4],
    ["hunter", 103.4, 24.0, 180], ["crawler", 102.4, 26.2, 180, "23"], ["hunter", 103.0, 54.0, 180, "23"], ["shooter", 103.6, 56.4, 180], ["brute", 72.4, 55.0, 0],
    ["medkit", 71.0, 15.0], ["grenades", 72.6, 15.0], ["armor_big", 71.2, 16.8], ["cells", 74.0, 15.0], ["bullets", 72.0, 18.6],
    ["medkit_small", 92.8, 69.8], ["medkit_small", 98.4, 69.8], ["box", 98.4, 65.0], ["bottle", 92.6, 65.6],
    # where they cut
    ["checkpoint", 81.6, 97.6, 0], ["bed", 65.0, 94.0, 0], ["bed", 73.6, 94.0, 0], ["bed", 65.0, 100.0, 0], ["bed", 73.6, 100.0, 0], ["med", 60.4, 94.4], ["bottle", 79.4, 91.6], ["bottle", 79.4, 102.6], ["console", 70.0, 105.5],
    ["locker", 61.5, 90.5, "medkit"], ["locker", 62.5, 90.5], ["locker", 76.5, 90.5, "cells"], ["tank", 61.0, 105.2], ["tank", 79.0, 105.2], ["hung", 69.6, 97.0], ["bones", 69.0, 101.6], ["gurney", 77.6, 95.0, 3],
    ["shooter", 66.0, 104.8, -90], ["shooter", 74.4, 104.8, -90, "23"], ["crawler", 62.0, 97.4, -90], ["crawler", 77.6, 98.0, 180], ["burster", 69.6, 100.0, -90], ["hunter", 77.6, 92.6, 180, "23"], ["shells", 60.8, 101.6], ["bullets", 78.8, 101.0],
    # where they kept the cold ones
    ["bed", 34.0, 95.4, 90], ["bed", 53.0, 105.0, 90], ["tank", 42.6, 94.6], ["tank", 45.0, 94.6], ["tank", 42.6, 106.4], ["tank", 45.0, 106.4], ["med", 32.4, 103.0], ["bones", 43.6, 101.4], ["crawler", 44.0, 99.6, 180], ["hunter", 52.0, 95.4, 180, "23"],
    ["shells", 53.6, 95.0], ["medkit_small", 33.0, 106.0], ["bullets", 41.0, 98.4],
    # where the machines think
    ["rack", 91.4, 89.4], ["rack", 92.4, 89.4], ["rack", 97.4, 89.4], ["rack", 98.4, 89.4], ["rack", 103.4, 89.4], ["rack", 104.4, 89.4], ["rack", 91.4, 105.5], ["rack", 97.4, 105.5], ["rack", 98.4, 105.5], ["generator", 98.0, 97.6, 0], ["console", 105.4, 92.4],
    ["ammo", 84.6, 91.4], ["box", 84.8, 105.0, "grenades"], ["lurker", 92.6, 97.6, 180], ["hunter", 103.6, 99.0, 180], ["crawler", 86.0, 101.4, 180], ["shooter", 104.0, 92.0, 180], ["moth", 92.0, 102.4, 180, "23"], ["brute", 98.0, 94.0, 180, "3"],
    ["medkit", 92.4, 91.0], ["cells", 104.6, 105.0], ["armor", 86.0, 104.6],
    ["armor_big", 109.4, 95.2], ["grenades", 109.6, 98.4], ["fuel", 108.0, 98.8], ["medkit", 108.0, 95.0],
    # and what grew from it
    ["cocoon", 3.6, 93.0], ["cocoon", 3.2, 99.4], ["cocoon", 14.0, 106.6], ["cocoon", 18.4, 106.2], ["cocoon", 25.4, 106.2], ["cocoon", 18.0, 92.4], ["cocoon", 25.4, 92.6], ["bones", 8.4, 100.0], ["bones", 18.4, 99.6], ["bones", 23.6, 101.4],
    ["bed", 9.0, 92.2, 0], ["hung", 10.0, 95.0], ["hung", 22.6, 98.0], ["crawler", 8.0, 98.0, -90], ["crawler", 22.6, 106.0, -90], ["burster", 18.4, 97.0, -90, "23"], ["stalker", 25.0, 98.6, 180, "23"],
    ["medkit", 3.2, 106.6], ["shells", 13.4, 95.4], ["cells", 5.4, 106.8], ["armor", 25.6, 104.4],
]

# what the lamps of the map do not do
warning, beacon = alarm([86.0, 3.0, 75.0], [1, 0, 0])
lights = [
    warning,
    # the gallery of specimens: the glass lights it, one lamp is failing
    {"at": [15.0, 4.9, 78.0], "color": COLD_LAMP, "power": 8, "reach": 11, "fx": "flicker", "halo": 1.8},
    {"at": [4.6, 4.6, 85.6], "color": "30ff70", "power": 7, "reach": 10, "fx": "pulse", "halo": 1.6},
    {"at": [8.0, 4.6, 74.6], "color": COLD_LAMP, "power": 8, "reach": 12, "halo": 1.8},
    {"at": [14.6, 4.6, 86.0], "color": "30ff70", "power": 5, "reach": 9, "fx": "pulse"},
    # over the red card: warm, the only place in the hall that is
    {"at": [47.5, 7.6, 45.5], "to": [47.5, 0, 45.6], "cone": 44, "color": AMBER, "power": 40, "reach": 12, "shadow": True, "halo": 2.6,
     "beam": [0.4, 3.4, 0.16, 7.4, 0.0], "extra": True},
    # where they cut
    {"at": [65.0, 4.2, 94.4], "to": [65.0, 0, 94.5], "cone": 50, "color": "d8f4ff", "power": 20, "reach": 8, "halo": 2.0, "shadow": True, "beam": [0.3, 2.2, 0.16, 4.1, 0.0]},
    {"at": [73.6, 4.2, 99.6], "to": [73.6, 0, 99.7], "cone": 50, "color": "d8f4ff", "power": 18, "reach": 8, "halo": 2.0, "fx": "flicker", "beam": [0.3, 2.2, 0.16, 4.1, 0.0]},
    {"at": [69.6, 4.2, 103.4], "color": COLD_LAMP, "power": 7, "reach": 12, "halo": 1.6}, {"at": [76.6, 4.2, 93.0], "color": COLD_LAMP, "power": 6, "reach": 10, "halo": 1.6}, {"at": [62.6, 4.2, 99.0], "color": COLD_LAMP, "power": 6, "reach": 10, "halo": 1.6},
    # where the machines think
    {"at": [91.6, 4.8, 97.0], "color": "4a8cff", "power": 9, "reach": 12, "halo": 1.8}, {"at": [102.0, 4.8, 97.6], "color": "4a8cff", "power": 9, "reach": 12, "halo": 1.8}, {"at": [86.0, 4.8, 102.0], "color": "30ff90", "power": 6, "reach": 10, "fx": "pulse", "halo": 1.6},
    {"at": [86.6, 4.8, 91.6], "color": "4a8cff", "power": 6, "reach": 10, "halo": 1.6}, {"at": [98.0, 4.0, 104.4], "color": "30ff90", "power": 5, "reach": 9, "fx": "pulse"},
    # what grew
    {"at": [6.0, 4.2, 98.6], "color": "ff4a2a", "power": 7, "reach": 11, "fx": "pulse", "halo": 1.8}, {"at": [14.0, 1.4, 99.4], "color": "ff2a18", "power": 8, "reach": 10, "fx": "pulse"}, {"at": [23.4, 4.2, 98.6], "color": "ff7a3a", "power": 7, "reach": 11, "halo": 1.8},
    {"at": [15.0, 4.2, 93.0], "color": "ff7a3a", "power": 5, "reach": 9, "halo": 1.6}, {"at": [5.0, 4.2, 105.2], "color": "ff4a2a", "power": 6, "reach": 9, "fx": "pulse"},
]
props = [
    beacon,
    {"what": "shade", "at": [47.5, 7.8, 45.5], "rod": 2.2, "color": AMBER},
    # girders with pipes across the big rooms
    {"what": "chain", "at": [40.0, 10.0, 46.0], "long": 3.4, "hook": True}, {"what": "chain", "at": [54.4, 10.0, 43.4], "long": 4.2, "hook": True}, {"what": "chain", "at": [84.6, 8.0, 40.0], "long": 2.6, "hook": True}, {"what": "chain", "at": [16.0, 6.4, 16.0], "long": 1.8, "hook": True},
    # the way in: somebody got out here and did not get far
    stain(POOL, 5.4, 0, 43.2, 1.6), *trail((5.6, 43.4), (9.4, 43.8)), stain(SPLAT2, 6.4, 0, 46.0, 0.9), *trail((11.4, 43.8), (15.6, 46.6), (24.4, 45.0)), stain(POOL, 25.6, 0, 44.6, 1.5),
    stain(STEPS, 12.2, 0, 42.8, 0.75, turn=90), stain(STEPS, 13.6, 0, 42.9, 0.75, turn=90), stain(STEPS, 15.0, 0, 42.7, 0.75, turn=90),
    *torn([5.4, 3.55, 40.5], [5.6, 2.1, 40.8]), cable([2.1, 3.4, 41.4], [9.0, 3.55, 46.6], 0.4), *torn([19.0, 4.35, 50.4], [19.2, 2.4, 50.2]),
    # the cryo hall
    stain(POOL, 29.2, 0, 37.0, 1.8), stain(SPLAT, 31.4, 0, 43.6, 1.0), stain(POOL, 60.8, 0, 36.8, 1.6), stain(SPLAT3, 48.6, 0, 57.8, 1.2), stain(POOL, 34.0, 0, 57.6, 1.6),
    *trail((36.6, 31.0), (40.6, 30.2), (45.4, 31.9)), stain(POOL, 46.2, 0, 32.4, 1.5), stain(DRAG, 47.5, 0, 47.4, 1.1),
    cable([26.1, 7.0, 34.0], [40.0, 7.9, 30.4], 1.4), cable([54.0, 7.9, 59.0], [67.9, 7.0, 54.0], 1.5), cable([26.1, 7.0, 52.0], [36.0, 7.9, 60.8], 1.2), cable([44.0, 9.8, 38.0], [52.0, 9.8, 53.0], 1.6),
    {"what": "steam", "at": [36.15, -0.9, 45.5], "way": [1.0, 0.5, 0.0], "on": 1.8, "off": 3.4, "power": 3.0},
    {"what": "steam", "at": [57.85, -0.9, 48.0], "way": [-1.0, 0.5, 0.1], "on": 1.4, "off": 4.2, "power": 3.0},
    {"what": "steam", "at": [42.0, -0.9, 37.15], "way": [0.1, 0.5, 1.0], "on": 1.6, "off": 5.0, "power": 3.0},
    # machines and the balcony
    stain(POOL, 13.4, 0, 13.6, 1.6), *trail((13.6, 14.0), (17.6, 19.0), (18.6, 25.0)), stain(SPLAT2, 23.0, 0, 13.0, 1.0), stain(POOL, 44.8, 3, 23.0, 1.7), stain(SPLAT, 52.6, 3, 16.6, 1.1),
    cable([7.1, 5.4, 12.0], [15.0, 6.3, 16.0], 0.9), cable([17.0, 6.3, 16.0], [25.9, 5.6, 21.0], 1.0), *torn([22.6, 6.35, 17.4], [22.8, 3.0, 17.2]), cable([34.1, 7.2, 20.0], [46.0, 7.9, 23.0], 1.1), cable([48.0, 7.9, 23.0], [59.9, 7.0, 19.0], 1.2),
    # the laboratories
    *trail((30.0, 65.6), (34.0, 67.6), (42.4, 67.0)), stain(POOL, 43.0, 0, 66.8, 1.5), stain(HAND, 34.0, 1.3, 65.0, 0.62, out=[0, 0, 1], turn=0), *trail((56.0, 68.2), (63.0, 67.2), (70.0, 69.8)), stain(POOL, 70.2, 0, 70.0, 1.4),
    *torn([50.6, 4.15, 65.5], [50.8, 2.3, 65.3]), *torn([80.6, 4.15, 69.4], [80.8, 2.0, 69.2]), stain(SPLAT, 53.0, 1.2, 71.0, 1.0, out=[0, 0, -1]),
    stain(POOL, 27.8, 0, 78.6, 1.6), stain(SPLAT2, 30.6, 0, 82.0, 1.0), *trail((36.4, 80.0), (40.0, 80.6), (42.6, 79.8)), stain(POOL, 43.0, 0, 79.6, 1.5), stain(SPLAT3, 50.6, 0, 79.8, 1.4), *trail((60.0, 80.6), (64.0, 80.0), (67.4, 82.8)), stain(POOL, 67.8, 0, 83.0, 1.7),
    cable([20.1, 4.6, 74.0], [28.0, 5.1, 80.0], 0.8), cable([62.1, 4.6, 86.0], [70.0, 5.1, 79.0], 0.9), cable([72.0, 5.1, 79.0], [79.9, 4.6, 73.0], 0.9),
    # the gallery of specimens
    stain(POOL, 11.4, 0, 78.6, 1.7), *trail((12.0, 78.4), (18.6, 79.2)), stain(SPLAT2, 7.6, 0, 75.4, 1.1), stain(HAND, 19.0, 1.35, 76.0, 0.62, out=[-1, 0, 0], turn=0),
    *torn([12.6, 5.55, 75.6], [12.8, 2.9, 75.8]), cable([2.1, 4.8, 75.0], [12.0, 5.5, 82.0], 1.2),
    # the last hall
    stain(POOL, 80.6, 0, 40.4, 1.7), *trail((80.8, 41.0), (86.6, 47.2)), stain(SPLAT3, 94.6, 0, 54.0, 1.2), stain(POOL, 86.4, 0, 59.6, 1.6), stain(POOL, 86.0, 0, 27.0, 1.5), stain(SPLAT, 88.0, 1.5, 17.4, 1.2),
    cable([76.1, 7.0, 36.0], [87.0, 7.9, 39.0], 1.2), cable([89.0, 7.9, 39.0], [99.9, 7.0, 34.0], 1.3), cable([86.0, 7.9, 56.0], [99.9, 6.8, 60.0], 1.4), *torn([84.6, 7.95, 26.6], [84.8, 3.2, 26.4]),
    {"what": "steam", "at": [76.15, -0.2, 30.5], "way": [1.0, 0.6, 0.0], "on": 1.6, "off": 4.4, "power": 2.6}, {"what": "steam", "at": [99.85, -0.2, 49.5], "way": [-1.0, 0.6, 0.0], "on": 1.8, "off": 3.8, "power": 2.6},
    # under the laboratories
    stain(POOL, 66.0, 0, 96.0, 1.7), *trail((66.6, 96.2), (69.6, 99.0), (73.0, 101.6)), stain(SPLAT2, 74.6, 0, 95.6, 1.1), stain(HAND, 60.0, 1.35, 95.0, 0.62, out=[1, 0, 0], turn=0), *trail((59.0, 98.6), (52.0, 99.4), (44.0, 100.6), (34.0, 98.8), (26.0, 98.6)),
    stain(POOL, 44.0, 0, 101.0, 1.8), stain(POOL, 6.2, 0, 97.8, 1.8), stain(SPLAT3, 17.4, 0, 95.2, 1.4), stain(POOL, 22.2, 0, 102.0, 1.8), stain(SPLAT, 11.8, 0, 103.4, 1.2),
    cable([32.1, 4.4, 99.0], [43.0, 4.9, 101.0], 0.8), cable([45.0, 4.9, 101.0], [54.9, 4.4, 104.0], 0.8), cable([84.1, 5.0, 97.0], [94.0, 5.5, 97.4], 0.9), cable([95.0, 5.5, 97.0], [105.9, 4.8, 99.0], 1.1), *torn([97.4, 5.55, 95.8], [97.6, 2.4, 96.0]),
    {"what": "steam", "at": [32.15, 0.5, 101.0], "way": [1.0, 0.4, 0.0], "on": 2.0, "off": 3.0, "power": 2.4},
]

# those who were here, and what they tried: each scene says what happened in that room
E, W, S, N = 90, -90, 0, 180  # where one looks
things += [
    # the reception: the guards turned the tables over and shot towards the cryo hall
    ["doctor_face", 6.6, 45.7, "scrap", -80], ["overturned", 20.4, 40.7, E], ["overturned", 20.4, 47.0, E], ["soldier_sits", 16.72, 43.6, "shells+note:note_guard", W], ["soldier_face", 21.2, 45.4, "", -70],
    ["doctor_back", 13.4, 47.6, "", 40], ["vendor", 15.2, 51.6, N], ["extinguisher", 24.75, 41.4, W],
    # the cryo hall: bags in a row, one who still breathes
    ["soldier_half", 29.4, 44.4, "scrap", W], ["soldier_back", 33.2, 50.2, "", 130], ["soldier_face", 47.6, 57.0, "bullets", 10], ["doctor_dying", 26.3, 50.9, "last_bridge", E], ["doctor_back", 61.0, 37.4, "scrap", -30],
    ["gurney", 57.0, 34.6, 20], ["body_bag", 29.4, 57.6, "", E], ["body_bag", 29.4, 58.9, "", E], ["body_bag", 29.5, 60.2, "scrap", 82], ["extinguisher", 67.7, 57.6, W],
    # machines: he followed the draught
    ["soldier_sits", 12.3, 10.0, "bullets", E], ["doctor_face", 16.2, 21.8, "note:note_air", 200], ["soldier_half", 22.8, 13.8, "", 60], ["extinguisher", 25.7, 9.0, W],
    ["doctor_nailed", 51.9, 13.17, "scrap", S], ["soldier_back", 40.6, 22.6, "", 60], ["soldier_sits", 59.7, 20.5, "scrap", W], ["overturned", 37.0, 21.8, W],
    # the concourse: a barricade that did not hold
    ["overturned", 60.8, 66.4, W], ["overturned", 60.8, 69.3, W], ["soldier_sits", 61.9, 70.7, "shells", N], ["soldier_face", 63.4, 67.6, "", -80], ["soldier_half", 54.2, 67.4, "scrap", 100], ["doctor_sits", 23.8, 65.3, "", S], ["vendor", 48.0, 65.4, S],
    # the laboratories
    ["doctor_back", 31.2, 81.6, "", 200], ["doctor_sits", 37.7, 73.8, "medkit_small", W], ["jars", 33.5, 87.7, N], ["jars", 27.5, 87.7, N], ["extinguisher", 20.3, 81.8, E],
    ["doctor_face", 43.4, 79.6, "note:note_sample", W], ["doctor_back", 52.4, 80.4, "scrap", 80], ["soldier_sits", 56.3, 76.6, "bullets", E], ["jars", 54.5, 87.7, N], ["extinguisher", 58.7, 77.4, W],
    ["doctor_nailed", 79.82, 73.6, "", W], ["gurney", 66.0, 80.6, 75], ["soldier_headless", 74.6, 83.0, "scrap", -40], ["jars", 63.8, 87.7, N],
    # the gallery: they came to feed them
    ["doctor_sits", 18.7, 85.0, "scrap", W], ["doctor_face", 12.4, 79.4, "", -60], ["jars", 11.9, 71.35, S], ["jars", 14.8, 71.35, S],
    # he locked himself in
    ["doctor_sits", 46.3, 91.0, "note:note_alone", E],
    # where they cut
    ["gurney", 62.8, 101.4, 90], ["gurney", 69.0, 92.6, 10], ["body_bag", 73.6, 91.2, "", E], ["doctor_sits", 79.7, 94.4, "medkit_small", W], ["soldier_back", 69.8, 102.4, "", 100], ["jars", 67.4, 90.35, S],
    # the cold ones: more bags than shelves
    ["body_bag", 47.6, 95.1, "", S], ["body_bag", 48.8, 95.1, "", S], ["body_bag", 50.0, 95.2, "scrap", 8], ["body_bag", 35.2, 105.8, "", S], ["body_bag", 36.4, 105.8, "", -6], ["doctor_sits", 39.2, 106.7, "note:note_cold", N], ["jars", 36.3, 94.35, S],
    # where the machines think
    ["soldier_dying", 87.7, 92.2, "last_wall", W], ["soldier_face", 94.8, 98.4, "cells", 110], ["soldier_half", 87.0, 98.4, "", W], ["extinguisher", 84.3, 95.8, E],
    # what grew takes them in
    ["soldier_half", 19.2, 101.6, "scrap", E], ["soldier_back", 24.8, 95.8, "", -50], ["doctor_face", 7.4, 101.4, "", 60], ["doctor_nailed", 13.5, 107.82, "scrap", N], ["soldier_sits", 26.7, 102.9, "grenades", W],
    # the last hall: the squad that nearly made it
    ["overturned", 86.6, 43.6, N], ["overturned", 90.2, 45.2, 165], ["soldier_sits", 81.7, 37.0, "scrap", W], ["soldier_back", 85.4, 41.2, "shells", 30], ["soldier_face", 88.6, 50.4, "", 190], ["soldier_half", 94.8, 55.2, "scrap", E],
    ["soldier_dying", 76.3, 40.6, "last_platform", E], ["soldier_back", 83.6, 58.6, "bullets", -100],
]


def height(x, z):
    kind = legend[m.grid[int(z)][int(x)]]
    return kind.get("floor", 0)


props += bled(things, height)
OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
props += [
    words("no_exit", 2.0, 1.9, 44.0, OUT_E), words("hollow", 18.0, 1.9, 36.0, OUT_S), words("days", 11.0, 1.8, 50.5, OUT_E, 0.9),
    words("bridge_up", 31.8, 2.1, 28.0, OUT_S), words("under_water", 26.0, 2.1, 51.9, OUT_E, 0.88),
    words("draught", 7.0, 2.0, 10.5, OUT_E), words("save_us", 37.9, 5.0, 13.0, OUT_S, 0.9),
    words("run", 56.6, 2.0, 65.0, OUT_S), words("no_sleep", 38.0, 2.0, 77.1, OUT_W, 0.85), words("saw_door", 45.5, 1.9, 88.0, OUT_N), words("dont_open", 76.0, 1.9, 88.0, OUT_N, 0.8),
    words("nine", 2.0, 2.0, 78.5, OUT_E, 0.95), words("feed", 11.9, 2.5, 71.0, OUT_S, 0.95), words("alone", 46.0, 1.9, 91.0, OUT_E),
    words("no_down", 90.0, 2.0, 83.7, OUT_W), words("still_alive", 60.0, 1.9, 91.8, OUT_E), words("hears", 39.2, 2.0, 94.0, OUT_S), words("behind_them", 106.0, 1.9, 99.4, OUT_W),
    words("root", 16.5, 2.0, 108.0, OUT_N), words("eye", 23.6, 0, 98.6, (0, 1, 0)), words("god_below", 82.0, 2.2, 63.0, OUT_N), words("sorry", 73.8, 3.2, 20.0, OUT_N),
    *trail((29.6, 44.4), (32.8, 44.8)), *trail((54.4, 67.4), (50.6, 67.9)), *trail((87.4, 98.4), (92.0, 98.8)), *trail((95.2, 55.2), (98.4, 55.6)), *trail((7.4, 101.4), (9.6, 99.6)), *trail((19.4, 101.6), (17.4, 100.4)),
]

# ---------- round and slanting walls ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(2, 40, 9, 47, 2, 2, 2, 2, flat=True)
room(11, 36, 24, 51, 2, 2, 2, 0)
room(26, 28, 67, 63, 0, 4, 3, 3)
room(7, 5, 25, 26, 5, 5, 3, 5)
room(34, 13, 59, 27, 0, 5, 0, 0)
for x0, x1 in ((20, 37), (41, 58), (62, 79)):
    room(x0, 72, x1, 87, 2, 0 if x0 == 20 else 2, 3, 3)
room(76, 14, 99, 62, 2, 6, 3, 5)
room(2, 71, 18, 88, 4, 3, 3, 0)
room(2, 91, 26, 107, 5, 5, 5, 3)
room(32, 94, 54, 106, 3, 3, 5, 5)
room(60, 90, 79, 105, 0, 5, 4, 4)
room(84, 89, 105, 105, 3, 4, 4, 4)
room(92, 64, 99, 70, 2, 2, 2, 2, flat=True)
for old, x, z in (*[("h", x, z) for x, z in ((30, 32), (62, 32), (30, 56), (62, 56))], *[("y", x, z) for x, z in ((82, 36), (90, 36), (82, 42), (90, 42), (81, 55), (92, 55))]):
    m.swap("C", old, (x, z, x + 1, z + 1))
    m.column(x + 1.0, z + 1.0, 1.35, legend, "C", legend["C"].get("wall", ""))
for x in (6, 20):
    for z in (95, 94, 103):
        if (x, z) in ((6, 95), (20, 94), (20, 103)):
            m.swap("E", "ε", (x, z, x + 1, z + 1))
            m.column(x + 1.0, z + 1.0, 1.35, legend, "E", legend["E"].get("wall", ""))
props += [{"what": "dome", "at": [47.5, 0, 46.0], "r": 8.0, "spring": 10, "top": 16.5, "ribs": 14, "tex": "wall_lab_dark", "sky": "#7dffd8"}]
lights += [{"at": [47.5, 14.0, 46.0], "to": [47.5, 0.0, 46.1], "color": "8effdc", "power": 34, "reach": 20, "beam": [0.5, 10.0, 0.5, 4.2, 0.0], "cone": 58, "halo": 2.0},
    *[{"at": [47.5 + 5.0 * x, 11.0, 46.0 + 5.0 * z], "color": "5ad8c0", "power": 8, "reach": 8} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))]]
m.settle(things)

m.place(things, legend, [
    # one in the surgery beside the beds, one in the second laboratory
    ["scanner", 61.0, 96.0, 90], ["scanner", 53.4, 73.0, 0],
    # desks where people worked: between the jars, beside consoles and lockers
    ["desk", 46.3, 72.6, 0], ["desk", 31.4, 87.4, 180], ["desk", 13.4, 71.6, 0], ["desk", 65.5, 90.6, 0], ["desk", 40.5, 13.6, 0], ["desk", 81.5, 14.6, 0],
])

m.save("lab_old", "Сектор Ноль: лаборатории", "lab", [4.0, 43.9, 0], legend, things, lights=lights, props=props,
       par=640, after=["Приказ один: погасить ядро. Шахта к нему", "начинается наверху, на другом краю плато."])
