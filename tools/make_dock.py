"""Builds data/levels/dock.json, the loading dock of Sector Zero: python tools/make_dock.py

The quay is the middle: a basin of acid under a crane, containers round it, the gallery
above. Red door: the store, and a ring through the workshop and the quarters. Blue door:
down to the last hall, beside it the yard of containers.
The old, small dock lives on in tools/check/ground.json: the checks walk and shoot there.

The map is painted with rectangles, a letter per cell of 1 m. The result is a
plain text map: after this it can also be edited by hand.
"""
from math import sin
from level_kit import bled, rounded, words, ACID, ALARM, AMBER, BLUE, COLD, DOWN, FIRE, HAND, POOL, SPLAT, SPLAT2, SPLAT3, STEPS, Map, cable, stain, torn, trail

m = Map(118, 104)
rect = m.rect

legend = {
    "#": {"solid": True},
    "T": {"solid": True, "wall": "wall_tech"},
    "H": {"solid": True, "wall": "wall_hazard"},
    "P": {"solid": True, "wall": "wall_pipes"},
    # the start room
    "a": {"floor": 0, "ceil": 3.5, "light": 0.8, "wall": "wall_block"},
    "b": {"floor": 0, "ceil": 3.5, "light": 1.15, "wall": "wall_block", "ceil_tex": "ceil_lamp"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal", "lamp": "ff1c08~blink",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    # corridors
    "c": {"floor": 0, "ceil": 2.8, "light": 0.85, "fx": "flicker", "wall": "wall_metal", "floor_tex": "floor_grate"},
    "k": {"floor": 0, "ceil": 2.8, "light": 0.7, "wall": "wall_pipes", "floor_tex": "floor_grate"},
    # the hall with the acid pit
    "h": {"floor": 0, "ceil": 8, "light": 0.72, "wall": "wall_metal"},
    "l": {"floor": 0, "ceil": 8, "light": 1.1, "wall": "wall_metal", "ceil_tex": "ceil_lamp"},
    "p": {"floor": -2.2, "ceil": 8, "light": [0.62, 1.1, 0.45], "fx": "pulse", "wall": "wall_pipes",
          "riser": "wall_pipes", "floor_tex": "acid", "hurt": 12},
    "g": {"floor": 0, "ceil": 8, "light": [0.75, 0.95, 0.62], "floor_tex": "floor_grate", "riser": "wall_hazard"},
    "s": {"stairs": {"dir": "x+", "from": -2.2, "to": 0}, "ceil": 8, "light": [0.7, 1.0, 0.55], "riser": "riser"},
    "t": {"stairs": {"dir": "x-", "from": -2.2, "to": 0}, "ceil": 8, "light": [0.7, 1.0, 0.55], "riser": "riser"},
    "x": {"floor": 1.1, "ceil": 8, "light": 0.85, "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "X": {"floor": 1.65, "ceil": 8, "light": 0.95, "riser": "wall_metal", "floor_tex": "floor_lift"},
    "S": {"stairs": {"dir": "z-", "from": 0, "to": 3.2}, "ceil": 8, "light": 0.95, "riser": "riser"},
    "L": {"floor": 0, "ceil": 8, "lift": {"to": 3.2, "speed": 2.2, "wait": 3}, "light": 1.0, "wall": "wall_metal",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    # the gallery above the hall
    "G": {"floor": 3.2, "ceil": 6.6, "light": 0.8, "wall": "wall_metal", "riser": "wall_hazard", "header": "wall_metal"},
    "m": {"floor": 3.2, "ceil": 6.6, "light": 1.15, "wall": "wall_metal", "riser": "wall_hazard", "header": "wall_metal",
          "ceil_tex": "ceil_lamp"},
    "E": {"floor": 3.2, "door": {"to": 5.8, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    # the alarm room and the way back down
    "r": {"floor": 3.2, "ceil": 6.2, "light": [1.7, 0.62, 0.48], "fx": "pulse", "wall": "wall_tech",
          "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "M": {"floor": 3.2, "ceil": 6.2, "lift": {"to": 0, "speed": 2.2, "wait": 3}, "light": 0.95, "wall": "wall_pipes",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    # crates to climb, half a metre each
    "1": {"floor": 0.55, "ceil": 8, "light": 0.85, "riser": "crate", "floor_tex": "crate"},
    # the store behind the red door
    "R": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_red", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "w": {"floor": 0, "ceil": 6, "light": [0.86, 0.78, 0.62], "wall": "wall_block"},
    "W": {"floor": 0, "ceil": 6, "light": [1.2, 1.1, 0.9], "wall": "wall_block", "ceil_tex": "ceil_lamp"},
    "2": {"floor": 0.5, "ceil": 6, "light": [0.9, 0.82, 0.66], "riser": "crate", "floor_tex": "crate"},
    "3": {"floor": 1.0, "ceil": 6, "light": [0.9, 0.82, 0.66], "riser": "crate", "floor_tex": "crate"},
    "4": {"floor": 1.5, "ceil": 6, "light": [0.9, 0.82, 0.66], "riser": "crate", "floor_tex": "crate"},
    "5": {"floor": 2.0, "ceil": 6, "light": [0.95, 0.88, 0.7], "riser": "crate", "floor_tex": "crate"},
    "n": {"floor": 0, "ceil": 3.4, "light": [0.5, 0.7, 1.15], "fx": "pulse", "wall": "wall_tech", "floor_tex": "floor_grate"},
    # the shaft behind the blue door
    "B": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "blue"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_blue", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -2.0}, "ceil": 3, "light": 0.8, "fx": "flicker", "wall": "wall_pipes", "riser": "riser"},
    "y": {"floor": -2.0, "ceil": 5, "light": [0.95, 0.6, 0.48], "wall": "wall_metal", "riser": "riser"},
    "Y": {"floor": -2.0, "ceil": 5, "light": [1.25, 0.9, 0.7], "wall": "wall_metal", "ceil_tex": "ceil_lamp"},
    "z": {"floor": -1.5, "ceil": 5, "light": [0.95, 0.65, 0.52], "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "e": {"floor": -1.5, "ceil": 5, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_tech", "riser": "wall_hazard",
          "floor_tex": "exit_pad"},
    # secrets: a piece of wall that opens; its picture does not quite meet the wall beside it
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_block", "floor_tex": "floor_slab"},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_pipes", "floor_tex": "floor_slab"},
    "&": {"floor": 3.2, "door": {"to": 5.7, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_tech", "floor_tex": "floor_slab"},
    "O": {"floor": 3.2, "ceil": 5.8, "light": [0.75, 1.15, 0.9], "wall": "wall_tech", "floor_tex": "floor_grate"},
    # traps: walls that open when something is taken
    "[": {"floor": 3.2, "door": {"to": 5.8, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_tech", "floor_tex": "floor_grate"},
    "q": {"floor": 3.2, "ceil": 5.9, "light": [0.7, 0.3, 0.24], "wall": "wall_pipes", "floor_tex": "floor_grate"},
    "]": {"floor": -2.0, "door": {"to": 0.8, "speed": 3.2, "wait": 1e9, "trap": "armor_big"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_metal", "floor_tex": "floor_slab"},
    "Q": {"floor": -2.0, "ceil": 1.0, "light": [0.7, 0.3, 0.24], "wall": "wall_pipes", "floor_tex": "floor_slab"},
    # the last hall: ledges for shooters, a raised middle
    "Z": {"floor": -0.6, "ceil": 5, "light": [0.95, 0.65, 0.52], "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "u": {"floor": -1.5, "ceil": 5, "light": [1.2, 1.15, 0.95], "riser": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "ceil_lamp"},
    # the yard of containers: one jumps from lid to lid, the lever for the locked one is on the highest
    "d": {"floor": -2.0, "door": {"to": 0.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "J": {"floor": -2.0, "ceil": 5.5, "light": [0.6, 0.56, 0.7], "wall": "wall_block", "riser": "riser"},
    "6": {"floor": -1.3, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "crate", "floor_tex": "crate"},
    "7": {"floor": -0.6, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "8": {"floor": 0.1, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "wall_metal", "floor_tex": "floor_grate"},
    "i": {"floor": -2.4, "ceil": 5.5, "light": [0.62, 1.1, 0.45], "fx": "pulse", "wall": "wall_pipes", "riser": "wall_pipes", "floor_tex": "acid", "hurt": 12},
    "@": {"solid": True, "wall": "wall_switch", "switch": {"id": "crane", "say": "КОНТЕЙНЕР ОТКРЫТ"}},
    "$": {"floor": -2.0, "door": {"to": 0.6, "speed": 1.6, "wait": 1e9, "trap": "crane", "shown": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "o": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.15, 0.9], "wall": "wall_tech", "floor_tex": "floor_grate"},
}

# ---------- the rebuilt dock: everything below was laid out anew, wide enough for a crowd ----------

for letter, kind in legend.items():
    if kind.get("ceil") == 8:
        kind["ceil"] = 9
    elif kind.get("ceil") == 6 and kind.get("floor") != 3.2:
        kind["ceil"] = 7
    elif kind.get("ceil") == 5:
        kind["ceil"] = 5.6
    elif kind.get("ceil") == 6.6:
        kind["ceil"] = 7.6
for letter in "pst":  # the basin is concrete, not machinery
    legend[letter].setdefault("light", [0.7, 1.0, 0.55])


def freight(first, floor, ceil, light):
    """Letters for containers on one floor: first = a letter for each paint, the next three stand two high."""
    for i, paint in enumerate(("red", "blue", "green")):
        look = {"ceil": ceil, "light": light, "riser": f"container_{paint}", "floor_tex": f"container_{paint}"}
        legend[first[i]] = {"floor": round(floor + 2.15, 2), **look}
        legend[first[i + 3]] = {"floor": round(floor + 4.3, 2), **look}


freight("РСГрсг", 0, 9, 0.85)  # the quay
freight("КЛЗклз", 0, 7, [0.9, 0.82, 0.66])  # the store
freight("ФЦЖфцж", -2, 5.5, [0.7, 0.62, 0.6])  # the yard
legend.update({
    "V": {"floor": -0.9, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "crate", "floor_tex": "crate"},
    "U": {"floor": -1.45, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "crate", "floor_tex": "crate"},
    "7": {"floor": -0.35, "ceil": 5.5, "light": [0.9, 0.7, 0.5], "riser": "crate", "floor_tex": "crate"},
    "j": {"floor": -2.0, "ceil": 5.5, "light": [0.8, 0.9, 0.6], "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "=": {"floor": -2.8, "ceil": 5.5, "lift": {"to": -2.0, "speed": 1.2, "wait": 1e9, "trap": "crane"}, "light": [0.9, 0.7, 0.5],
          "riser": "container_red", "floor_tex": "container_red"},
    "Ш": {"floor": 3.0, "ceil": 7, "light": [0.9, 0.82, 0.66], "riser": "crate", "floor_tex": "crate"},  # shelves nobody climbs
    "ζ": {"floor": -1.05, "ceil": 5.6, "light": [0.95, 0.65, 0.52], "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "α": {"floor": 0, "ceil": 7, "light": [0.8, 0.76, 0.66], "wall": "wall_metal", "riser": "riser"},
    "β": {"floor": 0, "ceil": 7, "light": [1.1, 1.0, 0.85], "wall": "wall_metal", "riser": "riser", "ceil_tex": "ceil_lamp"},
    "γ": {"floor": 2.6, "ceil": 7, "light": 0.8, "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "δ": {"stairs": {"dir": "z-", "from": 0, "to": 2.6}, "ceil": 7, "light": 0.9, "riser": "riser"},
    "ε": {"floor": 0.5, "ceil": 7, "light": [0.7, 1.0, 1.1], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "η": {"floor": 0, "ceil": 3.6, "light": [0.8, 0.78, 0.7], "wall": "wall_block"},
    "θ": {"floor": 0, "ceil": 3.6, "light": [1.1, 1.05, 0.95], "wall": "wall_block", "ceil_tex": "ceil_lamp"},
})


def boxed(letter, x, z, long, wide, *steps):
    """A container, and crates beside it: (letter, x, z) of each, two metres deep."""
    rect(letter, x, z, x + long - 1, z + wide - 1)
    for kind, sx, sz in steps:
        rect(kind, sx, sz, sx + (1 if long < wide else 0), sz + (0 if long < wide else 1))


# where the lift arrives: its cage, the hall before it, a long corridor with a room here and there, nobody about at first
legend.update({
    "λ": {"floor": 0, "ceil": 3.4, "light": 0.8, "wall": "wall_metal", "floor_tex": "floor_lift"},
    "ν": {"floor": 0, "ceil": 4.4, "light": 0.7, "wall": "wall_metal", "floor_tex": "floor_slab"},
    "μ": {"floor": 0, "ceil": 3.0, "light": 0.55, "wall": "wall_pipes", "floor_tex": "floor_grate"},
    "ξ": {"floor": 0, "ceil": 3.2, "light": 0.6, "wall": "wall_block"},
})
rect("λ", 5, 98, 8, 101)
rect("D", 6, 97, 7, 97)
rect("ν", 2, 86, 11, 96)
rect("D", 6, 85, 7, 85)
rect("μ", 5, 56, 8, 84)  # as wide as the doors at its ends need to stand in the middle
rect("D", 6, 55, 7, 55)
rect("ξ", 1, 77, 3, 83)  # the booth of the guard
rect("D", 4, 80, 4, 81)
rect("ξ", 10, 76, 16, 83)  # where the loaders had their break
rect("D", 9, 79, 9, 80)
rect("ξ", 1, 65, 3, 71)  # first aid
rect("D", 4, 68, 4, 69)
rect("ξ", 10, 62, 16, 70)  # the pumps
rect("D", 9, 65, 9, 66)
# the start: the room where the shift waited, and the way out of it
rect("a", 2, 45, 11, 54)
rect("b", 5, 47, 6, 52)
rect("D", 12, 49, 12, 50)
rect("c", 13, 46, 17, 52)
# the quay: 42 by 40 metres, the basin in its middle, containers all round it
rect("h", 18, 30, 59, 69)
for x, z in ((21, 47), (24, 38), (36, 38), (40, 60), (52, 52), (30, 60), (51, 66), (21, 65)):
    rect("l", x, z, x + 1, z + 2)
rect("p", 28, 42, 47, 57)
rect("g", 28, 49, 47, 50)
rect("s", 43, 57, 47, 57)
rect("t", 28, 42, 32, 42)
rect("S", 57, 30, 59, 38)
rect("L", 18, 30, 19, 31)
for x, z in ((26, 41), (26, 58), (49, 41), (49, 58)):  # what carries the roof
    rect("H", x, z, x, z)
boxed("Р", 24, 33, 6, 2, ("X", 30, 33), ("x", 31, 33), ("1", 32, 33))
boxed("С", 36, 34, 6, 2)
boxed("г", 44, 33, 2, 5)
boxed("Р", 49, 37, 5, 2, ("X", 48, 37), ("x", 47, 37), ("1", 46, 37))
boxed("Г", 53, 43, 2, 6)
boxed("С", 22, 60, 6, 2)
boxed("р", 32, 64, 6, 2)
boxed("Г", 41, 62, 2, 6, ("X", 41, 61), ("x", 41, 60), ("1", 41, 59))
boxed("С", 47, 62, 6, 2)
boxed("р", 55, 59, 2, 6)
boxed("Р", 21, 54, 2, 4)
# the gallery over it, the alarm room at its end, the lift back down
rect("G", 18, 22, 59, 29)
for x in (24, 38, 52):
    rect("m", x, 25, x + 1, 26)
rect("T", 22, 21, 56, 21)
rect("E", 17, 24, 17, 25)
rect("r", 6, 20, 16, 29)
rect("M", 13, 30, 14, 31)
rect("k", 13, 32, 15, 45)
rect("P", 60, 60, 60, 65)
# the store behind the red door: aisles, a hill of crates in the middle
rect("R", 60, 48, 60, 51)
rect("k", 61, 46, 66, 52)
rect("w", 67, 34, 98, 65)
for x, z in ((70, 40), (70, 57), (87, 40), (87, 57), (94, 48), (75, 48)):
    rect("W", x, z, x + 1, z + 2)
for x in (72, 91):
    rect("Ш", x, 38, x + 1, 45)
    rect("Ш", x, 53, x + 1, 60)
rect("5", 80, 46, 85, 52)
for x, kind in ((77, "2"), (78, "3"), (79, "4")):
    rect(kind, x, 48, x, 50)
for z, kind in ((55, "2"), (54, "3"), (53, "4")):
    rect(kind, 82, z, 84, z)
boxed("К", 77, 38, 6, 2)
boxed("Л", 78, 60, 6, 2)
boxed("з", 95, 38, 2, 5)
for x, z in ((76, 43), (88, 43), (76, 56), (88, 56)):
    rect("H", x, z, x, z)
rect("n", 89, 66, 93, 66)
rect("n", 86, 67, 97, 76)
# the shaft and the last hall
rect("B", 37, 70, 39, 70)
rect("v", 37, 71, 39, 76)
rect("y", 22, 77, 55, 95)
for x, z in ((27, 80), (49, 80), (27, 91), (49, 91), (32, 86), (44, 86)):
    rect("Y", x, z, x + 1, z + 1)
rect("H", 34, 80, 42, 80)
rect("u", 35, 85, 41, 89)
for x, z in ((29, 84), (46, 84), (29, 90), (46, 90)):
    rect("H", x, z, x + 1, z + 1)
for x0, x1, z in ((22, 23, 79), (54, 55, 81)):  # the ledges of the shooters, and steps to them
    rect("z", x0, z, x1, z)
    rect("ζ", x0, z + 1, x1, z + 1)
    rect("Z", x0, z + 2, x1, z + 9)
rect("]", 21, 92, 21, 93)
rect("Q", 15, 90, 20, 95)
rect("]", 56, 78, 56, 79)
rect("Q", 57, 75, 61, 81)
rect("z", 33, 94, 44, 100)
rect("e", 37, 98, 40, 100)
# the yard of containers: acid runs through it, the lever lifts two sunken ones out of it
rect("d", 56, 93, 56, 94)
rect("J", 57, 84, 96, 101)
rect("i", 72, 84, 77, 101)
rect("j", 72, 88, 77, 90)
rect("=", 72, 97, 77, 98)
boxed("Ф", 60, 88, 6, 2)
boxed("ц", 62, 96, 6, 2)
boxed("ж", 67, 84, 2, 3)
boxed("Ж", 84, 84, 6, 2, ("7", 83, 84), ("V", 82, 84), ("U", 81, 84))
boxed("Ц", 81, 91, 6, 2, ("7", 87, 91), ("V", 88, 91), ("U", 89, 91))
boxed("ф", 90, 89, 2, 5)
boxed("Ф", 82, 97, 6, 2, ("7", 88, 97), ("V", 89, 97), ("U", 90, 97))
rect("@", 87, 83, 87, 83)
rect("$", 97, 97, 97, 98)
rect("Q", 98, 95, 103, 100)
# the workshop north of the store and the quarters beside it: a ring, one comes back into the store
rect("α", 66, 10, 91, 27)
for x in (72, 80, 88):
    rect("β", x, 22, x + 1, 23)
rect("γ", 66, 10, 91, 12)
rect("δ", 66, 13, 68, 18)
rect("δ", 89, 13, 91, 18)
rect("ε", 76, 17, 82, 21)
for x, z in ((72, 16), (86, 16), (72, 24), (86, 24)):
    rect("H", x, z, x, z)
rect("k", 76, 28, 79, 32)
rect("D", 76, 33, 79, 33)
rect("D", 92, 20, 92, 21)
rect("k", 93, 19, 95, 22)
rect("η", 96, 8, 111, 29)
for x, z in ((99, 16), (107, 16), (99, 24), (107, 24)):
    rect("θ", x, z, x + 1, z + 1)
for x in (100, 104, 108):
    rect("#", x, 8, x, 12)
rect("D", 103, 30, 104, 30)
rect("k", 102, 31, 105, 45)
rect("k", 100, 42, 101, 45)
rect("D", 99, 42, 99, 45)
# secrets: by the start, behind the pipes, behind the screens of the gallery, in the store, in the quarters
rect("!", 5, 44, 6, 44)
rect("o", 3, 39, 8, 43)
rect("?", 60, 62, 60, 63)
rect("o", 61, 60, 65, 65)
rect("&", 33, 21, 34, 21)
rect("O", 30, 15, 37, 20)
rect("!", 73, 66, 74, 66)
rect("o", 70, 67, 77, 71)
rect("!", 112, 18, 112, 19)
rect("o", 113, 15, 116, 21)
# closets that open when the red card is taken
rect("[", 5, 24, 5, 25)
rect("q", 1, 22, 4, 27)
rect("[", 10, 19, 11, 19)
rect("q", 9, 14, 13, 18)

E, W, S, N = 90, -90, 0, 180  # where the dead look

# monsters have a direction; "23" at the end: only on the second and third skill
things = [
    # what can be heard, see data/voices.json
    ["recorder", 1.6, 78.4, "tape_17"], ["recorder", 63.5, 46.5, "tape_26"], ["recorder", 100.6, 29.4, "tape_25"], ["loudspeaker", 10.6, 86.6],
    ["loudspeaker", 18.4, 42.0], ["loudspeaker", 59.6, 55.0], ["loudspeaker", 67.5, 44.0], ["loudspeaker", 32.0, 77.5],
    # where the lift arrives: the squad came through here, and so did something else
    ["hung", 4.2, 90.6], ["hung", 9.2, 88.8], ["hung", 10.2, 93.4], ["soldier_face", 4.4, 94.2, "bullets", 40], ["body_bag", 10.8, 90.6, "", S], ["body_bag", 10.9, 92.2, "", S], ["pallet", 3.2, 87.4, 0], ["box", 3.0, 95.6], ["overturned", 9.0, 95.0, 30], ["barrel", 2.7, 92.4],
    # the booth: he counted the containers all night
    ["console", 1.6, 80.6], ["doctor_sits", 2.6, 83.6, "bullets", N], ["bottle", 1.6, 77.6], ["medkit_small", 3.2, 77.8],
    # the break of the two loaders: the freight is open, they lie beside it
    ["box", 15.4, 82.4], ["box", 14.4, 82.5], ["bench", 11.6, 76.45, 0], ["doctor_back", 12.2, 79.6, "scrap", 70], ["doctor_face", 14.6, 80.4, "", 200], ["bottle", 10.6, 76.6], ["cocoon", 15.8, 77.0], ["shells", 15.6, 79.0],
    # their talk was left where the crane is worked from, far from the first tape
    ["recorder", 16.4, 22.4, "tape_18"],
    # first aid, the pumps
    ["med", 1.6, 67.0], ["bed", 2.2, 70.6, 90], ["medkit_small", 2.6, 65.8], ["soldier_sits", 1.4, 68.4, "", E], ["console", 13.4, 62.6], ["barrel", 15.6, 63.0], ["barrel", 15.8, 69.4], ["bullets", 15.4, 66.4], ["rack", 11.0, 62.5], ["bones", 12.4, 68.8],
    ["crawler", 13.6, 67.6, 90], ["crawler", 7.4, 58.6, -90, "23"], ["soldier_half", 7.6, 63.4, "", N], ["extinguisher", 8.7, 74.0, W],
    # the start: nobody alive in the first room but one
    ["bench", 8.15, 45.45, 0], ["terminal", 5.0, 54.5, "dock1"], ["console", 2.6, 46.6], ["med", 2.6, 49.0], ["locker", 9.4, 45.5, "bullets"], ["locker", 10.3, 45.5], ["box", 11.2, 52.6, "shells"], ["bed", 3.4, 53.6, 90], ["bottle", 10.6, 54.3],
    ["medkit_small", 2.7, 51.4], ["shells", 9.4, 54.0], ["soldier_dying", 11.7, 47.4, "last_dock", W], ["soldier_crawls", 9.6, 50.6, "bullets", 100],
    ["armor", 4.2, 40.4], ["shells", 7.4, 40.2], ["bullets", 7.8, 42.2], ["part", 5.6, 39.8], ["console", 3.5, 39.6], ["doctor_sits", 3.3, 42.2, "note:note_keys", E],
    ["crawler", 16.6, 49.6, 180], ["extinguisher", 13.3, 51.6, E],
    # the quay
    ["gun_shotgun", 25.6, 34.0], ["shells", 27.4, 33.6],
    ["crawler", 25.0, 44.0, 180], ["crawler", 33.0, 40.0, 180, "23"], ["crawler", 51.0, 46.0, 180], ["shooter", 42.0, 27.0, 90], ["shooter", 28.0, 27.0, 90, "23"], ["hunter", 50.6, 56.0, 180, "3"],
    ["crawler", 36.0, 61.0, -90], ["hunter", 54.0, 66.4, 180], ["shooter", 44.6, 66.6, -120, "23"], ["crawler", 25.0, 67.0, -60],
    ["medkit", 24.0, 47.0, "1"], ["medkit_small", 58.4, 40.2], ["shells", 19.4, 68.6], ["bullets", 37.6, 49.9], ["bullets", 58.4, 68.4], ["medkit", 39.4, 68.6], ["shells", 51.6, 36.0], ["armor", 48.6, 62.8],
    ["barrel", 20.4, 38.0], ["barrel", 34.4, 39.6], ["barrel", 55.6, 51.6], ["barrel", 56.4, 52.2], ["barrel", 29.0, 62.4], ["box", 18.9, 45.2, "bullets"], ["box", 18.8, 44.2], ["hung", 37.6, 45.6], ["post", 19.0, 53.4], ["ammo", 58.6, 45.0],
    ["pallet", 52.0, 60.0, 90], ["pallet", 34.6, 31.4, 0], ["pallet", 20.6, 64.15, 90], ["console", 47.5, 69.5], ["vendor", 25.0, 69.5, N], ["generator", 56.9, 56.4, 90], ["rack", 30.5, 69.5],
    ["canister", 45.8, 59.6], ["canister", 46.6, 60.2], ["canister", 27.0, 40.4], ["canister", 39.0, 31.0], ["canister", 39.8, 31.4], ["canister", 55.4, 40.4], ["canister", 23.4, 52.4], ["canister", 43.0, 44.0],
    ["soldier_back", 33.0, 59.8, "shells", 50], ["soldier_half", 51.0, 50.4, "scrap", E], ["soldier_sits", 35.7, 34.9, "note:note_crane", W], ["soldier_curled", 45.6, 40.0, "", -40], ["soldier_sits", 54.7, 64.0, "", W],
    ["doctor_back", 22.6, 50.8, "scrap", 110], ["overturned", 50.6, 44.0, E], ["overturned", 50.8, 53.6, E], ["soldier_back", 52.2, 44.6, "bullets", 200], ["body_bag", 38.6, 66.0, "", S], ["body_bag", 39.7, 66.1, "scrap", 6], ["extinguisher", 59.7, 46.0, W],
    ["crawler", 40.0, 40.4, 180], ["hunter", 50.0, 47.6, 180], ["crawler", 21.6, 40.0, 60], ["shooter", 51.4, 37.6, 150], ["crawler", 46.0, 61.0, -120], ["shooter", 24.6, 60.8, -40, "23"], ["hunter", 57.4, 62.0, 180, "23"], ["crawler", 30.0, 67.6, -60, "23"],
    # the gallery and the alarm room
    ["terminal", 45.5, 22.5, "dock2"], ["hunter", 54.0, 25.0, 180], ["medkit", 30.0, 23.4], ["canister", 48.0, 22.8], ["canister", 48.8, 23.2], ["soldier_sits", 41.0, 22.3, "shells", S], ["overturned", 47.0, 26.4, W], ["soldier_half", 22.0, 26.0, "", W],
    ["key_red", 9.0, 24.5], ["gun_rifle", 11.6, 22.4], ["crawler", 15.4, 28.4, 0, "23"], ["bullets", 7.0, 28.6], ["crawler", 14.4, 39.0, -90], ["ammo", 7.0, 20.8], ["box", 16.2, 28.6, "shells"], ["bones", 3.4, 24.6], ["rack", 12.5, 20.5], ["canister", 15.8, 21.0],
    ["soldier_crawls", 8.2, 26.6, "", 150], ["crawler", 3.0, 24.0, 0], ["hunter", 2.6, 25.8, 0, "23"], ["shooter", 10.8, 16.4, 90], ["crawler", 12.0, 17.0, 90, "3"],
    ["armor", 31.4, 16.2], ["medkit", 36.4, 16.2], ["bullets", 33.8, 15.8], ["shells", 34.8, 15.8], ["soldier_sits", 37.7, 18.6, "note:note_screens", W],
    # behind the pipes
    ["medkit", 63.0, 61.4], ["cells", 64.4, 64.2], ["shells", 63.2, 64.4], ["part", 64.6, 61.6],
    # the store
    ["crawler", 75.0, 50.6, 180], ["crawler", 70.0, 60.0, 180], ["shooter", 81.0, 48.0, 180], ["hunter", 95.0, 45.0, 180, "23"], ["shooter", 79.8, 60.8, 180], ["crawler", 86.0, 62.0, 180, "23"], ["hunter", 70.6, 37.0, 90],
    ["hunter", 88.6, 50.0, 180], ["crawler", 79.0, 41.6, 180], ["crawler", 90.0, 47.0, 180, "23"], ["shooter", 79.6, 38.8, 120, "23"],
    ["brute", 91.6, 70.0, -90], ["brute", 92.0, 49.6, 180, "3"], ["shooter", 96.6, 62.0, -140, "23"], ["gun_lance", 83.6, 49.4], ["key_blue", 91.6, 75.0],
    ["medkit", 96.6, 47.0], ["shells", 68.0, 64.4], ["bullets", 80.0, 35.6], ["cells", 97.6, 54.0], ["medkit_small", 68.0, 35.2], ["shells", 87.0, 75.6], ["medkit", 70.0, 51.0, "1"], ["armor", 71.6, 68.6], ["medkit", 75.6, 68.6], ["cells", 73.6, 70.0],
    ["barrel", 86.6, 45.0], ["barrel", 74.6, 63.6], ["box", 68.0, 38.6, "medkit_small"], ["box", 97.4, 57.4, "bullets"], ["box", 96.6, 57.6], ["hung", 74.6, 61.4], ["med", 98.4, 64.4], ["bottle", 86.0, 34.4], ["bottle", 97.5, 67.6], ["console", 95.5, 67.5],
    ["canister", 78.4, 45.4], ["canister", 86.8, 53.8], ["canister", 87.6, 54.2], ["canister", 97.6, 36.4], ["pallet", 88.0, 36.4, 0], ["pallet", 69.4, 47.0, 90], ["pallet", 90.0, 63.6, 0], ["vendor", 85.0, 34.6, S],
    ["soldier_sits", 70.0, 34.4, "scrap", S], ["soldier_back", 78.0, 57.4, "", 30], ["doctor_nailed", 94.0, 34.18, "", S], ["soldier_curled", 90.6, 67.8, "bullets", 10], ["doctor_sits", 86.3, 72.6, "note:note_cold_room", E], ["body_bag", 95.0, 73.6, "", E], ["body_bag", 95.0, 74.8, "", E], ["gurney", 87.6, 69.4, 90],
    # the last fight: shooters on the ledges, the bait in the middle, company behind the walls
    ["checkpoint", 38.5, 78.4, 90],
    ["shooter", 23.0, 86.0, -20], ["shooter", 55.0, 87.0, -160], ["crawler", 31.0, 87.4, -90], ["crawler", 45.0, 87.4, -90, "23"], ["brute", 38.5, 92.0, -90], ["hunter", 35.0, 92.0, -90, "23"], ["crawler", 28.0, 88.0, -60], ["crawler", 49.0, 88.0, -120],
    ["armor_big", 38.5, 87.4], ["cells", 36.0, 87.4], ["shells", 41.0, 87.4], ["hunter", 18.0, 92.0, 0], ["crawler", 17.4, 93.6, 0, "23"], ["hunter", 59.4, 78.0, 180], ["shooter", 60.0, 79.6, 180, "3"],
    ["medkit", 26.0, 78.0], ["medkit", 51.0, 78.0], ["bullets", 25.4, 84.0], ["cells", 52.0, 84.0], ["medkit_small", 38.5, 82.6, "12"], ["armor", 24.6, 94.6], ["shells", 52.0, 90.0],
    ["barrel", 30.4, 79.6], ["barrel", 46.6, 79.6], ["brazier", 32.4, 92.6], ["brazier", 44.6, 92.6], ["hung", 27.0, 88.6], ["hung", 50.0, 88.6], ["ammo", 22.8, 77.8], ["generator", 25.0, 90.6, 0], ["pallet", 53.0, 77.8, 0],
    ["canister", 26.6, 93.2], ["canister", 27.4, 93.8], ["canister", 48.4, 93.6], ["canister", 33.4, 84.0],
    ["soldier_sits", 34.6, 81.4, "", S], ["soldier_sits", 41.4, 81.4, "shells", S], ["soldier_headless", 38.0, 90.8, "", 80], ["soldier_half", 43.0, 84.2, "scrap", -60], ["overturned", 36.4, 83.6, N], ["soldier_face", 40.6, 96.0, "", N], ["doctor_nailed", 52.0, 77.18, "", S],
    # the yard of containers
    ["med", 61.4, 84.4], ["barrel", 70.0, 93.6], ["barrel", 70.6, 94.4], ["box", 57.8, 100.4, "cells"], ["box", 58.8, 100.5], ["post", 58.0, 92.0], ["barrel", 86.0, 94.8], ["barrel", 79.4, 87.0], ["hung", 74.8, 93.6], ["hung", 88.4, 88.0], ["bones", 79.0, 100.0], ["bones", 94.0, 86.0],
    ["shooter", 84.0, 91.8, 180], ["crawler", 69.6, 91.0, 180], ["hunter", 88.0, 94.4, 180], ["crawler", 92.6, 97.0, 180, "23"], ["brute", 93.6, 92.0, 180, "3"], ["crawler", 60.6, 94.4, 180], ["shells", 87.0, 85.0], ["bullets", 86.0, 97.8], ["medkit", 82.0, 92.0],
    ["armor", 100.0, 96.4], ["gun_launcher", 102.0, 98.0], ["grenades", 102.6, 96.4], ["medkit", 102.6, 99.4], ["pallet", 65.6, 100.0, 0], ["pallet", 94.6, 99.6, 90],
    ["soldier_crawls", 79.4, 90.4, "note:note_lever", 40], ["soldier_sits", 60.0, 90.3, "scrap", S], ["doctor_face", 64.0, 92.6, "", 200], ["body_bag", 69.6, 98.6, "", E], ["body_bag", 69.6, 99.8, "", E], ["soldier_half", 86.0, 88.4, "", W],
    # the workshop: two machines still run, what is needed for them stands on pallets
    ["checkpoint", 79.0, 25.4, -90],
    ["generator", 77.4, 19.0, 0], ["genset", 81.2, 19.0, "dock_power", 0], ["pallet", 69.0, 26.4, 0], ["pallet", 90.6, 24.0, 90], ["pallet", 84.4, 26.4, 0], ["rack", 71.5, 10.5], ["rack", 72.5, 10.5], ["rack", 85.5, 10.5], ["console", 78.6, 10.6], ["console", 80.6, 10.6],
    ["barrel", 90.8, 26.4], ["barrel", 73.4, 20.4], ["bottle", 66.6, 26.0], ["bottle", 91.4, 22.8], ["hung", 85.0, 21.0], ["hung", 74.0, 22.6], ["ammo", 66.8, 20.6], ["bones", 84.0, 23.8],
    ["shooter", 76.0, 11.6, 90], ["shooter", 84.0, 11.6, 90, "23"], ["crawler", 71.0, 20.0, 90], ["crawler", 87.0, 21.4, 180], ["hunter", 84.6, 15.0, 180], ["crawler", 70.0, 23.6, 90, "23"], ["hunter", 74.0, 14.6, 90, "3"],
    ["armor", 90.0, 11.0], ["shells", 74.4, 26.4], ["bullets", 82.0, 26.6], ["medkit", 67.2, 11.4], ["doctor_sits", 79.4, 21.0 + 1.3, "scrap", S], ["soldier_back", 88.0, 18.4, "bullets", 120], ["doctor_face", 71.4, 14.4, "", 70], ["extinguisher", 66.3, 22.6, E],
    # the quarters: bunks, lockers, those who slept here
    ["checkpoint", 103.8, 27.6, 180], ["bed", 98.0, 9.4, 0], ["bed", 102.0, 9.4, 0], ["bed", 106.0, 9.4, 0], ["bed", 110.0, 9.4, 0], ["locker", 97.5, 29.5, "armor"], ["locker", 98.4, 29.5], ["locker", 99.3, 29.5, "shells"], ["locker", 108.0, 29.5, "medkit"], ["locker", 108.9, 29.5, "bullets"],
    ["med", 96.6, 26.6], ["box", 111.3, 28.8, "cells"], ["bones", 101.6, 12.0], ["bones", 109.4, 12.2], ["post", 96.6, 17.0], ["overturned", 101.0, 20.4, 100], ["overturned", 106.6, 18.4, 70], ["vendor", 96.6, 24.0, E],
    ["crawler", 101.0, 17.0, 180], ["crawler", 108.0, 15.0, 180], ["shooter", 109.0, 25.0, 180], ["hunter", 104.0, 22.0, 180, "23"], ["crawler", 98.0, 14.0, 90, "3"], ["crawler", 103.6, 38.0, -90],
    ["soldier_sits", 111.7, 22.0, "note:note_bunk", W], ["soldier_curled", 105.8, 13.4, "", 40], ["soldier_back", 98.6, 21.6, "scrap", -20], ["doctor_back", 104.0, 25.0, "", 160],
    ["armor", 115.6, 15.8], ["grenades", 115.6, 20.4], ["cells", 114.4, 20.8],
]


def lamp(x, y, z, color, power, reach, **more):
    return {"at": [x, y, z], "color": color, "power": power, "reach": reach, "halo": 2.4, **more}


def shaded(x, y, z, floor, color, power, reach=11, rod=1.1, shadow=True, **more):
    """A lamp under a shade: its light and the thing itself."""
    fx = "~" + more["fx"] if "fx" in more else ""
    props.append({"what": "shade", "at": [x, y + 0.2, z], "rod": rod, "color": color + fx})
    return {"at": [x, y, z], "to": [x, floor, z + 0.1], "color": color, "power": power, "reach": reach, "beam": [0.35, 2.8, 0.17, y - floor - 0.6, 0.0], "shadow": shadow, **DOWN, **more}


props = []
lights = [
    # the start: one lamp still works, more or less; the alarm over the door goes on and on
    lamp(5.6, 3.0, 47.6, COLD, 3.8, 9, fx="flicker", halo=2.0), lamp(6.0, 3.0, 52.8, COLD, 2.2, 7.5), lamp(11.2, 2.8, 49.9, ALARM, 8, 11, fx="blink"),
    # where the lift arrives: little light, and none of it steady
    lamp(7.0, 3.1, 100.0, COLD, 3.4, 7, halo=1.6), lamp(7.0, 4.0, 91.4, COLD, 5.5, 11, fx="flicker", shadow=True), lamp(7.0, 2.9, 86.5, ALARM, 4, 7, fx="blink", halo=1.4), lamp(10.6, 3.6, 95.0, AMBER, 2.4, 6, halo=1.2),
    lamp(7.0, 2.7, 82.6, COLD, 2.6, 7, halo=1.4), lamp(7.0, 2.7, 72.0, COLD, 3.2, 8, fx="flicker", halo=1.4), lamp(7.0, 2.7, 60.6, ALARM, 4.2, 8, fx="pulse", halo=1.4),
    lamp(2.5, 2.8, 79.4, "20e0b8", 2.4, 6, halo=1.0), lamp(13.4, 2.8, 79.4, AMBER, 4.2, 8, halo=1.6, shadow=True), lamp(2.5, 2.8, 68.2, COLD, 3, 6, fx="flicker", halo=1.2), lamp(13.4, 2.8, 66.2, ALARM, 4, 8, fx="pulse", halo=1.4),
    # the quay: cold lamps under the roof, warm ones where somebody worked, the acid from below
    lamp(22.0, 7.8, 36.0, COLD, 17, 16), lamp(36.0, 7.8, 37.4, COLD, 19, 17, shadow=True), lamp(51.0, 7.8, 41.6, COLD, 16, 16, fx="flicker"), lamp(22.0, 7.8, 62.6, COLD, 17, 16), lamp(38.0, 7.8, 61.0, COLD, 19, 17, shadow=True),
    lamp(54.0, 7.8, 56.0, COLD, 16, 16), lamp(50.0, 7.8, 67.0, COLD, 12, 13), lamp(20.6, 7.6, 49.6, COLD, 13, 14),
    shaded(27.0, 5.6, 35.6, 0, AMBER, 26, 12, 3.2), shaded(33.4, 5.4, 49.6, 0, FIRE, 18, 11, 3.4), shaded(42.4, 5.4, 49.6, 0, FIRE, 18, 11, 3.4, shadow=False), shaded(56.0, 5.4, 67.6, 0, AMBER, 20, 11, 3.4, shadow=False),
    {"at": [61.8, 6.2, 49.5], "to": [46.0, 0.6, 49.0], "cone": 38, "color": FIRE, "power": 90, "reach": 30, "shadow": True, "in": [59.5, 49.5], "halo": 7, "beam": [1.5, 4.0, 0.23, 16, 1.9], "blades": 5},
    lamp(59.3, 3.4, 49.5, "ff3a18", 3.5, 6, fx="pulse", halo=1.6),
    *[{"at": [x, -1.1, z], "color": ACID, "power": 3.2, "reach": 8, "fx": "pulse"} for x in (31.0, 38.0, 45.0) for z in (45.6, 54.0)],
    # the gallery and the alarm room
    lamp(24.0, 6.8, 25.6, FIRE, 7, 11), lamp(38.0, 6.8, 25.6, COLD, 7, 11, fx="flicker"), lamp(52.0, 6.8, 25.6, FIRE, 7, 11),
    lamp(11.0, 5.6, 24.6, ALARM, 11, 13, fx="pulse", shadow=True), {"at": [7.0, 4.7, 20.8], "color": "20e0b8", "power": 2, "reach": 5}, {"at": [16.0, 4.6, 27.6], "color": "20e0b8", "power": 2, "reach": 5},
    # the store
    shaded(83.0, 5.4, 49.4, 2.0, AMBER, 26, 11), shaded(70.0, 5.4, 49.4, 0, AMBER, 22, 11), shaded(82.0, 5.4, 63.6, 0, AMBER, 20, 11, shadow=False), shaded(82.0, 5.4, 36.4, 0, AMBER, 20, 11, fx="flicker", shadow=False), shaded(95.4, 5.4, 50.0, 0, AMBER, 20, 11, shadow=False),
    lamp(70.0, 6.2, 37.0, COLD, 9, 13), lamp(70.0, 6.2, 62.0, COLD, 9, 13), lamp(88.0, 6.2, 42.0, COLD, 9, 13), lamp(88.0, 6.2, 60.0, COLD, 9, 13, fx="flicker"),
    lamp(91.6, 2.4, 71.6, BLUE, 7, 10, fx="pulse", halo=1.6),
    # the last hall: fire, the ledges of the shooters are cold, the way out is green
    lamp(29.0, 4.6, 87.0, FIRE, 11, 15, shadow=True), lamp(48.0, 4.6, 87.0, FIRE, 11, 15, shadow=True), shaded(38.5, 4.0, 87.4, -1.5, "ffc27a", 28, 10, 1.0), lamp(38.5, 3.6, 78.4, ALARM, 5, 8, fx="flicker", halo=1.4),
    {"at": [23.4, 3.8, 86.0], "color": BLUE, "power": 8, "reach": 9.5}, {"at": [54.6, 3.8, 88.0], "color": BLUE, "power": 8, "reach": 9.5}, lamp(29.0, 4.6, 79.6, COLD, 5, 11), lamp(49.0, 4.6, 79.6, COLD, 5, 11),
    lamp(38.5, 0.2, 99.0, "38ff94", 6, 9, fx="pulse", halo=2.6),
    # without the current: a few red ones, and one over the generator that has to run again
    *[lamp(x, y, z, ALARM, power, 11, fx="pulse", halo=1.8, sos=True) for x, y, z, power in ((91.6, 2.8, 68.4, 7), (91.0, 4.6, 64.6, 9), (69.0, 4.6, 49.6, 9), (78.0, 4.4, 35.0, 11), (78.0, 2.5, 30.4, 5), (62.4, 2.5, 49.4, 5), (57.0, 4.6, 49.4, 10), (38.5, 4.6, 68.4, 11), (22.0, 4.6, 50.0, 9), (38.5, 2.4, 73.0, 5))],
    lamp(81.2, 3.4, 18.8, AMBER, 8, 9, fx="pulse", halo=2.0, sos=True),
    # the yard
    shaded(64.0, 4.4, 92.4, -2, AMBER, 26, 12, 0.7), shaded(80.6, 4.4, 95.0, -2, COLD, 24, 12, 0.7, fx="flicker", shadow=False), shaded(88.0, 4.4, 87.6, -2, AMBER, 22, 11, 0.7), lamp(94.0, 4.4, 95.4, COLD, 7, 11), lamp(59.4, 4.4, 86.4, COLD, 6, 10),
    *[{"at": [74.8, -1.2, z], "color": ACID, "power": 3.4, "reach": 8, "fx": "pulse"} for z in (86.4, 94.0, 100.0)], lamp(96.4, 1.2, 97.6, ALARM, 6, 8, fx="blink", halo=1.6),
    # the workshop and the quarters
    lamp(70.0, 6.0, 21.0, COLD, 9, 13), lamp(88.0, 6.0, 21.0, AMBER, 9, 13, fx="flicker"), shaded(79.4, 5.0, 19.0, 0.5, "8ff0ff", 24, 11, 1.7), lamp(79.0, 5.8, 11.6, COLD, 5, 11), lamp(79.4, 6.0, 25.4, AMBER, 6, 11),
    lamp(100.0, 3.1, 17.0, COLD, 4.4, 10, halo=1.8), lamp(108.0, 3.1, 17.0, COLD, 4, 10, fx="flicker", halo=1.8), lamp(103.6, 3.1, 25.0, COLD, 4.4, 10, halo=1.8), lamp(102.0, 2.7, 10.4, ALARM, 4, 7, fx="pulse", halo=1.2), lamp(110.0, 2.7, 10.4, AMBER, 3, 6, halo=1.2),
]


def cargo(x, y, z, paint, turn=0, top=8.9):
    """A container on a crane, y: its lower edge."""
    return {"what": "cargo", "at": [x, y, z], "paint": paint, "turn": turn, "top": top}


OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
props += [
    # the crane over the basin and what hangs on it
    {"what": "truss", "from": [30.4, 7.5, 30], "to": [30.4, 7.5, 70], "wide": 1.5, "high": 0.9}, {"what": "truss", "from": [47.0, 7.5, 30], "to": [47.0, 7.5, 70], "wide": 1.5, "high": 0.9},
    cargo(38.4, 4.0, 54.0, "red", 12), cargo(35.0, 5.0, 44.8, "blue", 84),
    {"what": "fan", "at": [60, 6.1, 49.5], "side": 1, "r": 1.6},
    cable([18.2, 7.0, 44.0], [30.4, 7.5, 47.0], 1.2), cable([47.0, 7.5, 60.0], [59.8, 7.0, 64.0], 1.2), cable([31.0, 7.4, 62.0], [46.4, 7.4, 66.0], 1.5), cable([18.2, 6.4, 56.0], [18.2, 5.8, 66.0], 0.8),
    *torn([40.0, 8.95, 46.6], [40.3, 4.6, 47.0]), *torn([55.0, 8.95, 47.0], [55.2, 3.4, 47.2]),
    {"what": "steam", "at": [59.6, 1.5, 54.6], "way": [-1.0, 0.25, -0.2], "on": 1.3, "off": 4.0, "power": 4.2}, {"what": "steam", "at": [28.35, -0.7, 45.6], "way": [1.0, 0.5, 0.0], "on": 1.6, "off": 3.2, "power": 3.2}, {"what": "steam", "at": [47.65, -0.7, 53.4], "way": [-1.0, 0.5, 0.0], "on": 1.8, "off": 3.8, "power": 3.2},
    # the start: cables torn out of the ceiling, somebody was dragged out of the door
    cable([6.6, 3.46, 48.0], [11.95, 3.3, 51.7], 0.4), cable([2.06, 3.3, 46.2], [6.0, 3.46, 46.0], 0.42), *torn([8.9, 3.48, 46.6], [9.1, 1.95, 46.9]), {"what": "pipe", "path": [[2.0, 3.25, 45.14], [12.0, 3.25, 45.14]], "r": 0.1}, {"what": "pipe", "path": [[2.0, 3.0, 45.1], [12.0, 3.0, 45.1]], "r": 0.06},
    stain(SPLAT2, 7.2, 0, 49.4, 1.1), *trail((7.4, 49.4), (11.4, 49.9)), *trail((13.4, 50.0), (19.0, 49.4), (22.0, 50.4)), stain(SPLAT, 7.0, 1.2, 45.0, 1.1, out=OUT_S), *[stain(STEPS, 14.0 + i * 1.3, 0, 47.6 + i % 2 * 0.2, 0.75, turn=-90) for i in range(3)],
    # where the lift arrives: somebody was dragged along the whole corridor
    *trail((7.0, 98.4), (6.0, 93.0), (6.8, 88.0), (7.0, 84.0)), *trail((7.4, 82.0), (7.8, 74.0), (7.2, 66.0), (6.8, 57.0)), stain(SPLAT2, 5.0, 0, 90.8, 1.1), stain(POOL, 9.3, 0, 89.0, 1.4), stain(SPLAT, 5.0, 1.4, 86.0, 1.1, out=OUT_S), stain(HAND, 8.6, 1.4, 86.0, 0.6, out=OUT_S, turn=0),
    stain(SPLAT3, 13.4, 0, 80.2, 1.3), stain(POOL, 2.4, 0, 81.8, 1.1), *trail((9.6, 79.6), (12.0, 79.8)), cable([2.1, 4.1, 89.0], [11.9, 4.0, 94.0], 0.8), *torn([8.2, 4.35, 92.4], [8.4, 2.3, 92.6]), *torn([6.6, 2.95, 71.0], [6.7, 1.7, 71.2]),
    # the quay
    stain(SPLAT3, 24.0, 0, 42.6, 1.3), *trail((51.2, 50.4), (55.0, 50.0), (58.8, 49.4)), stain(SPLAT2, 34.0, 0, 38.6, 1.0), *trail((33.2, 60.4), (37.8, 65.0)), stain(SPLAT, 49.0, 0, 40.0, 1.0), stain(SPLAT3, 40.0, 0.01, 49.9, 1.0), stain(HAND, 37.2, 1.3, 64.0, 0.62, out=OUT_N, turn=0),
    # the store
    cable([67.1, 6.2, 42.0], [79.0, 6.85, 45.0], 1.1), cable([86.0, 6.85, 52.0], [98.9, 6.2, 58.0], 1.2), stain(SPLAT3, 75.0, 0, 53.0, 1.1), *trail((86.0, 57.0), (90.0, 62.4), (91.0, 67.0)), stain(POOL, 69.0, 0, 48.0, 1.7), stain(SPLAT2, 88.0, 0, 47.4, 1.1),
    # the last hall
    cable([22.1, 5.0, 80.0], [34.0, 5.5, 83.0], 0.9), cable([43.0, 5.5, 83.0], [55.9, 4.9, 80.0], 1.0), stain(SPLAT3, 33.0, -2, 83.0, 1.2), *trail((38.2, 91.0), (38.6, 93.8), y=-2),
    # the yard
    cable([57.1, 4.8, 86.0], [71.0, 5.4, 90.0], 1.2), cable([78.0, 5.4, 94.0], [96.9, 4.4, 99.0], 1.4), *torn([70.6, 5.45, 88.4], [70.7, 2.4, 88.6]), {"what": "steam", "at": [72.15, -1.8, 92.4], "way": [0.4, 1.0, -0.3], "on": 1.6, "off": 3.4, "power": 3.2}, *trail((64.2, 92.6), (69.2, 91.0), (73.0, 89.4), y=-2),
    # the workshop and the quarters
    cable([66.1, 6.4, 16.0], [78.0, 6.9, 19.0], 1.0), cable([81.0, 6.9, 19.0], [91.9, 6.0, 24.0], 1.1), *torn([85.4, 6.95, 24.2], [85.6, 3.6, 24.4]), cargo(74.0, 4.0, 19.4, "green", 90, 6.95),
    stain(POOL, 84.0, 0, 23.0, 1.7), *trail((88.0, 19.0), (91.0, 20.6), (95.6, 20.4)), *torn([106.6, 3.55, 22.4], [106.8, 1.9, 22.2]), stain(SPLAT2, 102.4, 0, 14.6, 1.0), *trail((103.6, 26.4), (103.4, 32.0), (103.6, 37.0)),
    # what they wrote
    words("back", 2.0, 1.9, 49.6, OUT_E), words("hollow", 8.6, 2.3, 45.0, OUT_S, 0.75), words("breathe", 50.0, 1.1, 62.0, OUT_N, 0.8), words("lever_up", 97.0, 0.2, 91.0, OUT_W), words("dont_open", 57.0, 0.2, 90.4, OUT_E, 0.8), words("counted", 98.0, 1.7, 72.0, OUT_W, 0.9),
    words("draught", 60.0, 1.9, 58.4, OUT_W), words("run", 18.0, 2.0, 57.4, OUT_E), words("no_down", 34.6, 0.2, 77.0, OUT_S, 0.8), words("days", 112.0, 1.9, 25.6, OUT_W, 0.9), words("hears", 92.0, 1.9, 25.6, OUT_W), words("behind_them", 40.4, 5.4, 22.0, OUT_S),
    words("orders", 88.0, 2.2, 34.0, OUT_S), words("eye", 38.5, -2, 82.6, (0, 1, 0), 0.8), words("sorry", 110.4, 1.9, 8.0, OUT_S, 0.9),
]


def lies(*way):
    """A cable on the floor, never quite straight: the player goes along it in the dark to the generator."""
    at = [[a + (c - a) * i / 3 + sin((a + b) * 7 + i * 2.1) * 0.14 * (0 < i < 3), y + (w - y) * i / 3, b + (d - b) * i / 3 + sin((a - b) * 5 + i * 1.7) * 0.14 * (0 < i < 3)]
          for (a, y, b), (c, w, d) in zip(way, way[1:]) for i in range(4 if (c, w, d) == way[-1] else 3)]
    return [cable([round(q, 2) for q in p], [round(q, 2) for q in s], 0.0, r=0.045) for p, s in zip(at, at[1:])]


def height(x, z):
    return legend[m.grid[int(z)][int(x)]].get("floor", 0)


props += bled(things, height)
# from the store with the blue key to the generator: the dispatcher sends him along it in the dark
props += lies((91.6, 0.05, 72.6), (90.6, 0.05, 66.4), (88.4, 0.05, 64.8), (85.5, 0.05, 61.6), (84.6, 0.05, 59.4), (75.6, 0.05, 51.0), (75.4, 0.05, 36.6), (77.6, 0.05, 33.6), (77.6, 0.05, 27.0),
              (78.0, 0.05, 24.4), (82.2, 0.05, 23.6), (82.0, 0.05, 22.06), (81.9, 0.55, 21.94), (81.5, 0.55, 20.0))

# ---------- round and slanting walls ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(2, 45, 11, 54, 2, 2, 2, 2, flat=True)
room(6, 20, 16, 29, 3, 2, 2, 3)
room(18, 30, 59, 69, 0, 0, 4, 8)
room(18, 22, 59, 29, 2, 4, 0, 0)
room(67, 34, 98, 65, 5, 4, 5, 5)
room(86, 67, 97, 76, 3, 3, 3, 5)
room(57, 84, 96, 101, 4, 5, 3, 6)
room(66, 10, 91, 27, 3, 3, 0, 4)
room(96, 8, 111, 29, 0, 0, 4, 2)
for x, z in ((29, 84), (46, 84), (29, 90), (46, 90)):  # round pillars in the pump hall
    m.swap("H", "y", (x, z, x + 1, z + 1))
    m.column(x + 1.0, z + 1.0, 1.4, legend, "H", legend["H"].get("wall", ""))
props += [{"what": "dome", "at": [83.0, 0, 49.5], "r": 7.5, "spring": legend["w"]["ceil"], "top": legend["w"]["ceil"] + 6, "ribs": 14, "tex": "wall_block", "sky": "#a8c4ff"}]
lights += [{"at": [83.0, legend["w"]["ceil"] + 4.0, 49.5], "to": [83.0, 0.0, 49.6], "color": COLD, "power": 34, "reach": 20, "beam": [0.5, 9.0, 0.5, 4.2, 0.0], **DOWN},
    *[{"at": [83.0 + 4.6 * x, legend["w"]["ceil"] + 1.0, 49.5 + 4.6 * z], "color": BLUE, "power": 8, "reach": 8} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))]]
m.settle(things)

m.place(things, legend, [
    # a truck stands with its forks before a pallet
    ["forklift", 36.3, 31.4, 270], ["forklift", 89.8, 38.15, 270], ["forklift", 84.4, 24.9, 0], ["forklift", 92.8, 99.6, 90],
    # cable where the current is: at the generators, and the stock of the workshop and the yard
    ["reel", 56.85, 58.0, 90], ["reel", 24.8, 92.1, 90], ["reel", 71.0, 26.9, 0], ["reel", 72.1, 27.2, 20], ["reel", 64.5, 100.2, 0],
])

m.save("dock", "Сектор Ноль: погрузочный док", "dock", [7.0, 100.0, -90], legend, things,
       lights=lights, props=props, par=720, after=["Док пуст. Клеть идёт вниз, в лаборатории:", "оттуда сигнал и пропал."])
