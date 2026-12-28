"""Builds data/levels/plateau.json, the way over the surface: python tools/make_plateau.py

The landing field is the middle, under the guns of the ridge. North, up the stairs: the hut
with the blue card, the camp and the radio house, from there down through the store and back.
South: the bunker with the switch of the gate. East of it the pass, the ravine and the last field.
The trick is the weather (scripts/world/level.gd, squall): while the sand flies nobody sees far.

Everything outside has "ceil_tex": "sky". Where two such cells of different
height meet, the view draws sky between them, so rocks and walls end freely.
"""
import random

from level_kit import AMBER, FIRE, words, bled, rounded, COLD, DOWN, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, STEPS, Map, alarm, cable, stain, torn, trail

m = Map(130, 98)
rect = m.rect
DUSK = [1.0, 0.8, 0.7]
SAND = {"ceil_tex": "sky", "wall": "wall_rock", "floor_tex": "floor_sand", "riser": "wall_rock", "fx": "storm"}
DOOR = {"light": 0.8, "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
BUNK = {"wall": "wall_bunker", "ceil_tex": "ceil_panel"}

legend = {
    "#": {"solid": True},
    "K": {"solid": True, "wall": "wall_bunker"},
    "T": {"solid": True, "wall": "wall_tech"},
    # the cage it all begins in
    "a": {"floor": 0, "ceil": 3.2, "light": [0.8, 0.86, 0.9], "floor_tex": "floor_grate", **BUNK},
    "A": {"floor": 0, "ceil": 3.2, "light": [1.1, 1.14, 1.16], "floor_tex": "floor_grate", "wall": "wall_bunker", "ceil_tex": "ceil_lamp"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "header": "wall_door", **DOOR},
    # outside
    "r": {"floor": 0, "ceil": 6, "light": DUSK, **SAND},
    "p": {"floor": 0, "ceil": 7.5, "light": DUSK, **SAND},
    "f": {"floor": 0, "ceil": 7, "light": [0.96, 0.75, 0.68], **SAND},
    "y": {"floor": 0, "ceil": 8, "light": [1.0, 0.77, 0.68], **SAND},
    "1": {"floor": 0.55, "ceil": 7.5, "light": [1.15, 1.0, 0.86], **{**SAND, "riser": "wall_bunker", "floor_tex": "floor_slab"}},
    "P": {"floor": 1.1, "ceil": 7.5, "light": [1.35, 1.2, 1.0], **{**SAND, "riser": "wall_hazard", "floor_tex": "floor_lift"}},
    "b": {"floor": 2.1, "ceil": 7.5, "light": DUSK, **SAND},
    "B": {"floor": 3.0, "ceil": 8, "light": DUSK, **SAND},
    "c": {"floor": 2.4, "ceil": 7.5, "light": [1.05, 0.88, 0.76], **{**SAND, "riser": "wall_girder", "floor_tex": "floor_iron"}},
    "x": {"floor": 1.0, "ceil": 7, "light": [1.05, 0.88, 0.76], **{**SAND, "riser": "crate", "floor_tex": "crate"}},
    "X": {"floor": 1.0, "ceil": 8, "light": [1.05, 0.88, 0.76], **{**SAND, "riser": "crate", "floor_tex": "crate"}},
    "~": {"floor": -0.4, "ceil": 7.5, "light": [0.66, 1.0, 0.44], "hurt": 10, **{**SAND, "floor_tex": "acid", "fx": "pulse"}},
    "w": {"floor": -1.4, "ceil": 8, "light": [0.62, 1.0, 0.42], "hurt": 12, **{**SAND, "floor_tex": "acid", "fx": "pulse"}},
    "g": {"floor": 0, "ceil": 8, "light": [0.86, 0.86, 0.6], **{**SAND, "riser": "wall_hazard", "floor_tex": "floor_grate"}},
    "s": {"stairs": {"dir": "z-", "from": -1.4, "to": 0}, "ceil": 8, "light": [0.66, 0.9, 0.46], **SAND},
    "j": {"stairs": {"dir": "z+", "from": -1.4, "to": 0}, "ceil": 8, "light": [0.66, 0.9, 0.46], **SAND},
    # the ravine: rocks in the acid, the plate on the far side throws one onto the ledge
    "i": {"floor": -1.4, "ceil": 7, "light": [0.62, 1.0, 0.42], "hurt": 12, **{**SAND, "floor_tex": "acid", "fx": "pulse"}},
    "I": {"floor": 0.0, "ceil": 7, "light": [0.86, 0.76, 0.6], **SAND},
    "J": {"stairs": {"dir": "z-", "from": -1.4, "to": 0}, "ceil": 7, "light": [0.66, 0.9, 0.46], **SAND},
    "*": {"floor": 0.0, "ceil": 7, "light": [1.2, 0.9, 0.5], "throw": 10.5, **{**SAND, "floor_tex": "floor_pad"}},
    "W": {"floor": 2.0, "ceil": 7, "light": [1.0, 0.8, 0.7], **{**SAND, "riser": "wall_girder", "floor_tex": "floor_iron"}},
    # the ridge over the landing place
    "S": {"stairs": {"dir": "z-", "from": 0, "to": 3}, "ceil": 7.5, "light": [1.05, 0.85, 0.74], **{**SAND, "riser": "riser"}},
    "R": {"floor": 3, "ceil": 7.5, "light": [1.08, 0.86, 0.74], **SAND},
    "t": {"floor": 1.5, "ceil": 7, "light": [1.1, 0.88, 0.76], **SAND},
    "u": {"stairs": {"dir": "z-", "from": 0, "to": 1.5}, "ceil": 7, "light": [1.05, 0.84, 0.72], **SAND},
    "E": {"floor": 3, "door": {"to": 5.6, "speed": 4, "wait": 3.5}, "header": "wall_door", **DOOR},
    "h": {"floor": 3, "ceil": 6, "light": [0.62, 0.86, 0.78], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_panel"},
    "H": {"floor": 3, "ceil": 6, "light": [1.0, 1.12, 1.05], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_lamp"},
    # the bunker of the radio operators, the store
    "U": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "blue"}, "header": "wall_door_blue", **DOOR},
    "v": {"floor": 0, "ceil": 4, "light": [0.66, 0.74, 0.7], "floor_tex": "floor_slab", **BUNK},
    "V": {"floor": 0, "ceil": 4, "light": [1.05, 1.08, 1.0], "floor_tex": "floor_slab", "wall": "wall_bunker", "ceil_tex": "ceil_lamp"},
    "k": {"floor": 0, "ceil": 3.6, "light": [0.74, 0.66, 0.52], "fx": "flicker", "floor_tex": "floor_slab", **BUNK},
    "2": {"floor": 0.5, "ceil": 3.6, "light": [0.8, 0.72, 0.56], "riser": "crate", "floor_tex": "crate", **BUNK},
    "3": {"floor": 1.0, "ceil": 3.6, "light": [0.8, 0.72, 0.56], "riser": "crate", "floor_tex": "crate", **BUNK},
    "L": {"solid": True, "wall": "wall_switch", "switch": {"id": "gate", "say": "ВОСТОЧНЫЕ ВОРОТА ОТКРЫТЫ"}},
    "M": {"solid": True, "wall": "wall_switch", "switch": {"id": "shaft", "say": "ШАХТА ЯДРА ОТКРЫТА"}},
    "G": {"floor": 0, "door": {"to": 4.4, "speed": 1.6, "wait": 1e9, "trap": "gate", "shown": True}, "header": "wall_hazard", **DOOR},
    "N": {"floor": 0, "door": {"to": 3.0, "speed": 2, "wait": 1e9, "trap": "shaft", "shown": True}, "header": "wall_door_red", **DOOR},
    "z": {"floor": 0, "ceil": 3.6, "light": [1.0, 0.62, 0.42], "fx": "pulse", "wall": "wall_basalt", "floor_tex": "floor_iron"},
    "e": {"floor": 0, "ceil": 3.6, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_basalt", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": {"floor": 3, "door": {"to": 5.4, "speed": 3.2, "wait": 1e9, "trap": "key_blue"}, "header": "wall_tech", **DOOR},
    "q": {"floor": 3, "ceil": 5.6, "light": [0.7, 0.3, 0.26], "wall": "wall_pipes", "floor_tex": "floor_grate"},
    "{": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "gate"}, "header": "wall_bunker", **DOOR},
    "(": {"floor": 0, "door": {"to": 2.8, "speed": 3.2, "wait": 1e9, "trap": "gate"}, "header": "wall_rock", **DOOR},
    "]": {"floor": 0, "door": {"to": 2.8, "speed": 3.2, "wait": 1e9, "trap": "shaft"}, "header": "wall_rock", **DOOR},
    "m": {"floor": 0, "ceil": 3, "light": [0.7, 0.3, 0.26], "wall": "wall_pipes", "floor_tex": "floor_grate"},
    # secrets
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_rock", **DOOR},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_bunker", **DOOR},
    "&": {"floor": 3, "door": {"to": 5.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_rock", **DOOR},
    "o": {"floor": 0, "ceil": 2.7, "light": [0.75, 1.15, 0.9], "wall": "wall_tech", "floor_tex": "floor_grate"},
    "O": {"floor": 3, "ceil": 5.7, "light": [0.75, 1.15, 0.9], "wall": "wall_tech", "floor_tex": "floor_grate"},
}

# ---------- laid out anew, wide enough for a crowd ----------

for letter in "p1Pbc~SRB":
    legend[letter]["ceil"] = 10
for letter in "fxtuiIJ*W":
    legend[letter]["ceil"] = 8.5
for letter in "yXwgsj":
    legend[letter]["ceil"] = 10
legend["k"]["ceil"] = legend["2"]["ceil"] = legend["3"]["ceil"] = 5
legend["v"]["ceil"] = legend["V"]["ceil"] = 4.4
legend["&"]["header"] = "wall_tech"
legend["U"]["door"]["to"] = legend["N"]["door"]["to"] = 3.2
# gates of four metres
legend["Γ"] = {**legend["D"], "door": {"to": 3.4, "speed": 4, "wait": 3.5}}
legend["Ε"] = {**legend["E"], "door": {"to": 6.2, "speed": 4, "wait": 3.5}}
STONE = {**SAND, "ceil": 10}
legend.update({
    # low dunes, so that no field is flat
    "δ": {"floor": 0.35, "light": DUSK, **{**STONE, "riser": "floor_sand"}},
    "Δ": {"floor": 0.7, "light": [1.06, 0.86, 0.75], **{**STONE, "riser": "floor_sand"}},
    # the trench, its ways in and out
    "τ": {"floor": -1.2, "light": [0.8, 0.66, 0.6], **{**STONE, "riser": "wall_bunker"}},
    "σ": {"stairs": {"dir": "x+", "from": 0, "to": -1.2}, "light": DUSK, **STONE},
    "υ": {"stairs": {"dir": "x+", "from": -1.2, "to": 0}, "light": DUSK, **STONE},
    "φ": {"stairs": {"dir": "z+", "from": -1.2, "to": 0}, "light": DUSK, **STONE},
    # the lander that did not make it: a torn hull without a roof
    "λ": {"floor": 2.6, "light": [0.95, 0.85, 0.8], **{**STONE, "riser": "wall_metal", "floor_tex": "floor_iron"}},
    "Λ": {"floor": 3.6, "light": [0.95, 0.85, 0.8], **{**STONE, "riser": "wall_metal", "floor_tex": "floor_iron"}},
    "μ": {"floor": 0, "light": [0.9, 0.72, 0.6], **{**STONE, "floor_tex": "floor_grate"}},
    # towers of the snipers
    "ω": {"floor": 4.2, "light": [1.05, 0.88, 0.76], **{**STONE, "riser": "wall_girder", "floor_tex": "floor_iron"}},
    # the camp up on the ridge, the stairs down to the store
    "n": {"floor": 3, "light": [1.0, 0.8, 0.7], **STONE},
    "ν": {"floor": 3.7, "light": [1.05, 0.88, 0.76], **{**STONE, "riser": "crate", "floor_tex": "crate"}},
    "ξ": {"floor": 5.2, "light": DUSK, **STONE},
    "ζ": {"stairs": {"dir": "z+", "from": 3, "to": 0}, "light": DUSK, **{**STONE, "riser": "riser"}},
    "α": {"floor": 3, "ceil": 6.8, "light": [0.75, 0.8, 0.85], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_panel"},
    "β": {"floor": 3, "ceil": 6.8, "light": [1.05, 1.1, 1.15], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_lamp"},
    "4": {"floor": 1.5, "ceil": 5, "light": [0.8, 0.72, 0.56], "riser": "crate", "floor_tex": "crate", **BUNK},
})
dice = random.Random(9)


def rough(letter, x0, z0, x1, z1, *keep):
    """Rock comes into the field from its edges; keep: (x, z) of doors and writings it leaves free."""
    def bite(x, z):
        if m.grid[z][x] == letter and all(abs(x - a) > 3 or abs(z - b) > 3 for a, b in keep):
            m.grid[z][x] = "#"
    for lo, hi, put in ((x0, x1, lambda i, k: bite(i, z0 + k)), (x0, x1, lambda i, k: bite(i, z1 - k)), (z0, z1, lambda i, k: bite(x0 + k, i)), (z0, z1, lambda i, k: bite(x1 - k, i))):
        i = lo
        while i < hi:
            long, deep = dice.randint(3, 6), dice.choice((0, 1, 1, 2))
            for j in range(i, min(hi, i + long)):
                for k in range(deep):
                    put(j, k)
            i += long


def dune(x, z, wide, deep, on="p"):
    for cz in range(int(z - deep), int(z + deep) + 1):
        for cx in range(int(x - wide), int(x + wide) + 1):
            d = ((cx - x) / wide) ** 2 + ((cz - z) / deep) ** 2
            if d <= 1 and m.grid[cz][cx] == on:
                m.grid[cz][cx] = "Δ" if d < 0.3 else "δ"




def crag(x, z, wide, deep, on="p"):
    """A ridge of rock that divides a field."""
    for cz in range(int(z - deep), int(z + deep) + 1):
        for cx in range(int(x - wide), int(x + wide) + 1):
            if ((cx + 0.5 - x) / wide) ** 2 + ((cz + 0.5 - z) / deep) ** 2 <= 1 and m.grid[cz][cx] in (on, "δ", "Δ"):
                m.grid[cz][cx] = "#"


# the lift, the room where they put their helmets on, the gully: nobody waits here, a gate shuts the field off
rect("a", 3, 52, 6, 55)
rect("A", 4, 53, 5, 54)
rect("a", 7, 53, 7, 54)
rect("a", 8, 50, 14, 57)
rect("A", 11, 53, 12, 54)
rect("K", 15, 49, 15, 58)
rect("D", 15, 53, 15, 54)
rect("r", 16, 49, 23, 58)
rect("K", 24, 49, 24, 58)
rect("Γ", 24, 52, 24, 55)
# the landing field
rect("p", 25, 30, 70, 74)
rough("p", 25, 30, 70, 74, (25, 50), (25, 54), (25, 58), (65, 30), (65, 34), (70, 42), (70, 63), (46, 74), (25, 68), (52, 74), (70, 52))
rect("1", 38, 42, 55, 57)
rect("P", 40, 44, 53, 55)
rect("c", 40, 32, 45, 33)
rect("c", 64, 45, 65, 50)
rect("~", 27, 40, 31, 43)
rect("ω", 37, 38, 38, 39)
# the trench: from the gully round the landing place
rect("σ", 27, 52, 29, 53)
rect("τ", 30, 52, 31, 63)
rect("τ", 32, 62, 44, 63)
rect("υ", 45, 62, 47, 63)
rect("φ", 40, 64, 41, 66)
# the lander: its tail is torn off, so that one looks through the hull at the eastern gate behind it
rect("μ", 57, 60, 67, 66)
rect("λ", 57, 59, 64, 59)
rect("λ", 58, 67, 66, 67)
rect("Λ", 67, 66, 67, 66)
rect("λ", 62, 60, 62, 61)
rect("λ", 61, 65, 61, 66)
rect("p", 66, 59, 66, 60)
for x, z, w, d in ((50, 38, 5, 2.5), (33, 58, 1.6, 3), (64, 55, 4, 2.4), (47, 70, 4, 2.2), (31, 67, 3, 2), (55, 34, 3, 2), (36, 34, 3, 1.8)):
    dune(x, z, w, d)
# ridges of rock part the field: the north under the guns, the side of the lander, the way to the bunker
for x, z, w, d in ((57.5, 33, 1.8, 5.5), (54, 70.5, 1.6, 4.5), (36, 70, 2.2, 2.6), (69, 55.5, 2.6, 1.6), (47, 36.5, 3.2, 1.4), (30, 36.5, 2.6, 1.8)):
    crag(x, z, w, d)
# the ridge above it, and the hut with the card
rect("R", 22, 12, 72, 22)
rect("R", 24, 23, 60, 29)
rough("R", 22, 12, 72, 22, (22, 17), (72, 18), (65, 22), (70, 22), (26, 22), (32, 22), (38, 22), (44, 22), (50, 22), (56, 22), (60, 22))
rect("S", 63, 23, 67, 31)
for x0, z0, x1, z1 in ((30, 19, 32, 20), (42, 16, 43, 18), (52, 21, 54, 22), (37, 26, 38, 26), (48, 27, 49, 27), (62, 15, 63, 16)):
    rect("ξ", x0, z0, x1, z1)
rect("K", 21, 12, 21, 24)
rect("E", 21, 17, 21, 18)
rect("h", 7, 12, 20, 23)
rect("H", 11, 16, 12, 17)
rect("H", 16, 19, 17, 20)
rect("T", 14, 12, 14, 14)
rect("T", 14, 21, 14, 23)
rect("[", 10, 24, 11, 24)
rect("q", 7, 25, 14, 29)
# the camp and the radio house
rect("n", 73, 16, 73, 20)
rect("n", 74, 8, 100, 26)
rough("n", 74, 8, 100, 26, (74, 18), (100, 14), (81, 26), (86, 8), (94, 26))
rect("ω", 88, 10, 89, 11)
legend["ω"]["floor"] = 4.2
legend["Ω"] = {**legend["ω"], "floor": 6.4, "riser": "wall_bunker"}
rect("Ω", 88, 10, 89, 11)
rect("K", 101, 8, 101, 22)
rect("Ε", 101, 13, 101, 16)
rect("α", 102, 7, 121, 23)
for x, z in ((106, 9), (106, 20), (116, 10), (116, 19)):
    rect("β", x, z, x + 1, z + 1)
rect("T", 111, 7, 111, 23)
rect("α", 111, 13, 111, 16)
for x0, x1, z in ((102, 110, 12), (102, 110, 17), (113, 121, 15)):  # four rooms and a corridor
    rect("T", x0, z, x1, z)
for x, z in ((106, 12), (106, 17), (118, 15)):
    rect("α", x, z, x + 2, z)
rect("&", 116, 24, 117, 24)
rect("O", 114, 25, 120, 29)
# down to the store
rect("ζ", 80, 27, 83, 34)
rect("K", 72, 35, 90, 35)
rect("Γ", 80, 35, 83, 35)
rect("K", 71, 36, 71, 51)
rect("Γ", 71, 41, 71, 44)
rect("k", 72, 36, 90, 51)
rect("K", 77, 40, 77, 40)
rect("K", 86, 40, 86, 40)
rect("K", 77, 47, 77, 47)
rect("K", 86, 47, 86, 47)
for letter, x0, z0, x1, z1 in (("2", 79, 43, 79, 45), ("3", 80, 43, 80, 45), ("4", 81, 42, 84, 45), ("3", 72, 48, 74, 49), ("2", 75, 48, 75, 49), ("4", 88, 36, 90, 38), ("3", 87, 36, 87, 38), ("2", 86, 36, 86, 37)):
    rect(letter, x0, z0, x1, z1)
for x0, z0, x1, z1 in ((72, 46, 90, 46), (81, 47, 81, 51), (86, 39, 86, 45)):  # the hall of the crates, the cage, two rooms behind
    rect("K", x0, z0, x1, z1)
for x0, z0, x1, z1 in ((76, 46, 78, 46), (87, 46, 89, 46)):
    rect("k", x0, z0, x1, z1)
rect("k", 86, 42, 86, 44)  # who climbs over the crates into the rooms behind walks out again
rect("k", 81, 48, 81, 50)
rect("?", 91, 43, 91, 44)
rect("o", 92, 41, 96, 46)
# the bunker: the switch of the gate
rect("K", 38, 75, 58, 75)
rect("U", 45, 75, 48, 75)
rect("v", 34, 76, 62, 92)
for x, z in ((39, 80), (46, 82), (55, 80), (39, 88), (55, 88)):
    rect("V", x, z, x + 1, z + 1)
rect("T", 43, 76, 43, 80)
rect("T", 43, 84, 43, 92)
rect("T", 52, 76, 52, 82)
rect("T", 52, 86, 52, 92)
rect("T", 34, 86, 42, 86)
rect("T", 53, 82, 62, 82)
for x0, x1, z in ((38, 40, 86), (56, 58, 82)):
    rect("v", x0, z, x1, z)
rect("K", 44, 86, 51, 86)
rect("v", 45, 86, 46, 86)
rect("v", 49, 86, 50, 86)
rect("L", 48, 93, 48, 93)
rect("{", 33, 84, 33, 85)
rect("m", 26, 82, 32, 88)
rect("?", 63, 80, 63, 81)
rect("o", 64, 78, 68, 83)
rect("(", 24, 68, 24, 69)
rect("m", 18, 66, 23, 72)
# through the gate: the pass
rect("K", 71, 60, 71, 67)
rect("G", 71, 62, 71, 65)
rect("f", 72, 57, 90, 74)
rough("f", 72, 57, 90, 74, (72, 63), (90, 64), (80, 74), (77, 74), (84, 74), (87, 59), (80, 57))
rect("t", 85, 57, 90, 60)
rect("u", 83, 57, 84, 60)
legend["u"]["stairs"] = {"dir": "x+", "from": 0, "to": 1.5}
rect("x", 77, 62, 77, 64)
rect("x", 82, 68, 84, 68)
rect("x", 75, 69, 76, 69)
rect("f", 91, 62, 97, 66)
# the ravine south of it: rocks in the acid, the plate throws one back up
rect("f", 75, 75, 85, 77)
rect("f", 71, 77, 92, 78)
rect("i", 71, 79, 92, 88)
rect("J", 73, 79, 75, 81)
for x0, z0, x1, z1 in ((80, 80, 81, 82), (84, 83, 86, 84), (79, 85, 80, 86), (89, 81, 90, 82), (75, 85, 76, 86)):
    rect("I", x0, z0, x1, z1)
rect("I", 71, 89, 92, 93)
rect("W", 71, 90, 75, 93)
rect("*", 80, 91, 81, 92)
# the last field: a stream of acid with two bridges
rect("y", 98, 32, 120, 84)
rough("y", 98, 32, 120, 84, (98, 64), (120, 56), (112, 32), (98, 76), (120, 70), (110, 84), (108, 32), (108, 84), (104, 32), (114, 84))
rect("w", 107, 32, 109, 84)
for z in (45, 68):
    rect("g", 107, z, 109, z + 2)
    rect("j", 107, z - 3, 109, z - 1)
    rect("s", 107, z + 3, 109, z + 5)
rect("ω", 112, 70, 113, 71)
rect("ω", 112, 43, 113, 44)
for x0, z0, x1, z1 in ((101, 60, 101, 61), (118, 54, 118, 54), (118, 59, 118, 59), (104, 48, 104, 49), (111, 55, 111, 56)):
    rect("X", x0, z0, x1, z1)
dune(102, 70, 2.4, 3, "y")
dune(117, 66, 2, 3, "y")
dune(102, 47, 1.8, 3, "y")
for x, z, w, d in ((100, 53.5, 3.4, 1.6), (100, 73.5, 3.0, 1.4), (118.5, 48.5, 3.4, 1.4), (118, 64, 3.6, 1.3), (103, 64, 1.1, 2.4)):  # the last one hides who comes through the gate
    crag(x, z, w, d, "y")
rect("M", 112, 31, 112, 31)
rect("K", 121, 53, 121, 60)
rect("N", 121, 55, 121, 58)
rect("z", 122, 53, 128, 60)
rect("e", 125, 55, 128, 58)
rect("]", 97, 76, 97, 77)
rect("m", 94, 74, 96, 79)
rect("]", 121, 70, 121, 71)
rect("m", 122, 68, 127, 73)
# secrets besides: in the gully, on the last field
rect("!", 18, 59, 19, 59)
rect("o", 11, 60, 19, 64)
rect("!", 113, 85, 114, 85)
rect("o", 109, 86, 116, 90)

E, W, S, N = 90, -90, 0, 180  # where the dead look

things = [
    # the lift, the room of the helmets, the gully: what the second shift put down here
    ["helmets", 10.4, 50.45, 0], ["bench", 12.9, 50.5, 0], ["terminal", 10.0, 57.5, "plateau1"], ["locker", 12.4, 57.5, "shells"], ["locker", 13.3, 57.5], ["med", 14.6, 51.8],
    ["shells", 8.7, 51.2], ["bullets", 13.9, 56.4], ["medkit_small", 8.7, 52.2],
    ["soldier_dying", 8.32, 55.8, "last_plateau", E],
    ["bags", 17.9, 57.3, 175], ["bags", 21.4, 57.5, 195], ["stones", 18.4, 49.9, 20], ["rover", 21.4, 50.9, 205], ["sign", 23.2, 57.0, 270], ["searchlight", 16.8, 51.8, 100],
    ["soldier_back", 19.4, 55.6, "bullets", 80], ["soldier_sits", 15.29 + 1.0, 56.8, "note:note_shift", E], ["burster", 36.4, 54.0, 180], ["crawler", 29.0, 49.6, 180, "r"],
    ["armor", 11.8, 61.0], ["grenades", 13.4, 63.4], ["shells", 15.4, 62.0], ["medkit", 11.8, 63.4], ["part", 15.4, 63.4],
    # the landing field
    ["gun_shotgun", 46.5, 48.0], ["shells", 41.6, 53.6], ["bullets", 52.0, 45.6], ["medkit", 33.6, 40.0], ["medkit_small", 63.6, 43.0], ["cells", 68.0, 47.0], ["armor", 65.0, 63.0], ["shells", 59.0, 61.6], ["medkit", 58.6, 65.0], ["bullets", 38.0, 62.8], ["shells", 30.8, 58.4], ["medkit", 49.4, 72.0, "1"],
    ["shooter", 46.5, 50.6, 180], ["crawler", 57.6, 45.0, 180], ["crawler", 35.4, 60.0, -150, "r"], ["hunter", 62.0, 56.4, 180], ["moth", 53.0, 62.0, -160], ["burster", 63.0, 36.0, 160, "23"], ["crawler", 49.0, 66.0, 180], ["shooter", 60.6, 63.6, 180],
    ["hunter", 43.0, 67.0, -140, "r"], ["burster", 55.6, 65.0, 180], ["crawler", 41.0, 36.0, 120], ["shooter", 66.6, 52.0, 180], ["crawler", 32.6, 62.6, -90], ["shooter", 37.9, 38.9, 90, "23"],
    ["barrel", 37.0, 43.4], ["barrel", 57.0, 48.4], ["barrel", 57.6, 49.2], ["barrel", 36.4, 57.4], ["box", 41.2, 44.8, "shells"], ["box", 52.6, 54.4, "bullets"], ["brazier", 39.2, 50.0], ["brazier", 54.4, 50.0], ["post", 35.0, 41.0], ["generator", 65.6, 68.6, 0], ["pallet", 47.25, 31.85, 0], ["pallet", 58.4, 72.0, 90],
    ["bones", 46.6, 64.8], ["bones", 62.4, 47.0], ["ammo", 68.6, 58.6], ["bottle", 32.0, 71.6], ["box", 60.4, 69.0], ["overturned", 44.0, 54.0, 60],
    ["canister", 27.6, 46.6], ["canister", 42.4, 40.6], ["canister", 49.4, 40.8], ["canister", 56.6, 53.4], ["canister", 57.2, 54.0], ["canister", 66.0, 40.4], ["canister", 42.4, 70.4], ["canister", 39.0, 66.8],
    ["soldier_curled", 43.6, 47.0, "", -30], ["soldier_back", 50.4, 52.6, "shells", 140], ["soldier_half", 34.8, 55.4, "scrap", E], ["soldier_sits", 30.29, 60.4, "note:note_sniper", E], ["soldier_crawls", 38.0, 62.4, "bullets", 95], ["soldier_face", 58.4, 43.0, "", 200], ["soldier_curled", 63.0, 62.6, "", 60], ["doctor_sits", 64.4, 66.7, "note:note_ship", N],
    ["doctor_back", 59.4, 64.4, "scrap", 20], ["soldier_sits", 48.6, 74.7, "note:note_circle", N], ["soldier_sits", 25.29, 57.0, "note:note_squall", E], ["soldier_half", 44.0, 72.4, "bullets", 30], ["body_bag", 66.4, 71.0, "", S], ["body_bag", 67.5, 71.1, "scrap", 8],
    # the ridge and the hut
    ["sniper", 40.6, 28.0, 90], ["sniper", 55.4, 27.6, 90, "23"], ["sniper", 29.0, 27.6, 90], ["crawler", 64.6, 20.0, 90], ["burster", 47.0, 20.0, 0], ["hunter", 38.0, 19.0, 0], ["crawler", 56.0, 17.0, 0], ["shooter", 50.0, 24.6, 0],
    ["medkit_small", 68.0, 19.0], ["shells", 57.6, 25.0], ["bullets", 45.0, 25.6], ["medkit", 35.6, 23.0], ["barrel", 44.6, 24.4], ["barrel", 28.4, 17.0], ["bones", 60.0, 19.0], ["ammo", 34.0, 27.4], ["brazier", 51.0, 18.6], ["canister", 41.0, 22.6], ["canister", 58.6, 21.6], ["canister", 27.0, 25.0],
    ["soldier_back", 53.0, 26.0, "bullets", 80], ["soldier_crawls", 39.6, 24.4, "", 10], ["soldier_half", 32.0, 22.4, "scrap", -40], ["overturned", 42.6, 27.6, S], ["overturned", 55.6, 28.4, S],
    ["key_blue", 8.4, 17.6], ["cells", 7.8, 22.6], ["medkit", 19.4, 12.8], ["gun_lance", 16.8, 13.2], ["bed", 9.0, 13.2, 0], ["bed", 11.4, 13.2, 0], ["rack", 16.5, 23.4], ["rack", 17.5, 23.4], ["box", 19.8, 22.6, "medkit_small"], ["console", 7.6, 15.4], ["bottle", 12.8, 12.6], ["post", 19.6, 15.4], ["hung", 12.0, 19.8],
    ["soldier_sits", 7.29, 20.6, "note:note_hut", E], ["doctor_face", 11.4, 18.2, "", 100], ["doctor_nailed", 17.6, 12.18, "", S], ["shooter", 18.0, 21.0, 0], ["crawler", 10.6, 21.0, 0],
    ["hunter", 9.0, 27.4, -90], ["crawler", 11.6, 27.0, -90], ["shooter", 13.0, 28.2, -90, "23"],
    # the stronghold: they dug in here and waited for a ship. The line behind the gate broke first, then the one before the tents
    ["checkpoint", 75.0, 18.0, 0], ["sniper", 88.9, 10.9, 90], ["shooter", 85.8, 17.0, 180], ["shooter", 93.0, 17.6, 180, "23"], ["crawler", 80.6, 17.6, 180], ["crawler", 87.0, 20.6, 180, "r"], ["hunter", 96.6, 18.0, 180], ["moth", 86.0, 15.0, 180], ["burster", 81.0, 21.6, 180],
    ["brazier", 81.8, 15.4], ["barrel", 99.2, 18.8], ["barrel", 99.4, 19.7], ["ammo", 98.4, 10.6], ["post", 99.0, 12.4], ["post", 99.0, 17.0], ["bones", 84.0, 20.0], ["box", 84.6, 15.4, "bullets"], ["box", 91.0, 20.4, "medkit_small"],
    ["medkit", 78.6, 22.8], ["medkit", 98.0, 23.4], ["armor", 92.0, 12.8], ["shells", 82.8, 14.6], ["cells", 98.0, 20.0], ["grenades", 91.0, 18.0], ["canister", 90.8, 14.8], ["canister", 93.4, 19.0], ["canister", 84.6, 21.2],
    ["soldier_back", 86.0, 19.4, "shells", 40], ["soldier_curled", 79.6, 19.6, "", 170], ["soldier_half", 90.8, 17.0, "", W], ["soldier_back", 95.6, 15.6, "scrap", -70], ["doctor_back", 95.4, 20.4, "note:note_camp", 100], ["body_bag", 87.0, 9.4, "", S], ["body_bag", 85.9, 9.5, "", 5], ["body_bag", 84.8, 9.4, "scrap", -4], ["overturned", 97.6, 15.2, 250],
    # the radio house
    ["terminal", 108.5, 7.5, "plateau2"], ["rack", 103.5, 7.4], ["rack", 104.5, 7.4], ["rack", 113.5, 7.4], ["console", 106.4, 7.5], ["console", 121.4, 12.6], ["radio", 117.0, 7.5, 0], ["chair", 117.0, 8.7, 180], ["bed", 119.4, 21.4, 0], ["bed", 121.0, 21.4, 0], ["locker", 103.5, 23.5, "armor"], ["locker", 104.4, 23.5, "grenades"], ["locker", 105.3, 23.5], ["ammo", 121.4, 8.6], ["med", 121.4, 18.6], ["hung", 113.4, 20.0], ["generator", 114.15, 13.65, 90],
    ["lurker", 109.0, 20.4, 180], ["shooter", 118.6, 12.0, 180], ["crawler", 114.0, 21.0, 180, "c"], ["crawler", 106.0, 10.0, 90], ["brute", 117.0, 18.4, 180], ["shells", 102.8, 18.6], ["bullets", 114.0, 9.0], ["medkit", 110.0, 22.8], ["cells", 120.8, 23.0],
    ["doctor_sits", 104.0, 13.31, "note:note_radio", S], ["doctor_face", 108.0, 14.6, "", 70], ["doctor_nailed", 115.6, 7.18, "", S], ["soldier_sits", 120.2, 14.7, "note:note_desk", N], ["soldier_crawls", 115.4, 17.6, "bullets", 200], ["soldier_sits", 102.29, 11.6, "scrap", E], ["overturned", 113.6, 12.4, 30],
    ["armor_big", 116.8, 28.0], ["fuel", 119.6, 28.6], ["grenades", 119.6, 26.0], ["cells", 114.8, 26.4], ["part", 114.8, 28.6],
    # the store
    ["crawler", 75.4, 44.6, 180, "c"], ["burster", 88.6, 48.6, 180], ["shooter", 88.6, 41.6, 180], ["hunter", 84.0, 48.6, -90], ["crawler", 74.0, 38.4, 60],
    ["gun_rifle", 83.0, 43.6], ["gun_burner", 88.8, 37.0], ["fuel", 89.8, 37.8], ["bullets", 89.8, 50.6], ["shells", 72.8, 37.0], ["grenades", 73.0, 48.6], ["medkit", 72.8, 50.8], ["cells", 80.6, 50.4],
    ["box", 78.4, 36.6, "cells"], ["box", 79.4, 36.5], ["barrel", 83.6, 38.0], ["barrel", 76.0, 41.4], ["hung", 79.0, 48.6], ["hung", 88.0, 43.6], ["pallet", 84.0, 50.4, 0], ["pallet", 73.0, 39.6, 90], ["pallet", 89.8, 40.6, 90], ["canister", 78.6, 41.6], ["canister", 87.0, 49.6], ["canister", 87.6, 50.2],
    ["soldier_sits", 85.6, 39.71 - 3.4, "", S], ["soldier_back", 83.0, 48.2, "shells", 70], ["soldier_curled", 74.0, 43.6, "", -20], ["doctor_sits", 90.71, 47.8, "note:note_store", W], ["extinguisher", 72.3, 40.6, E],
    ["medkit", 95.4, 42.0], ["armor", 95.4, 45.0], ["shells", 93.4, 45.6], ["bullets", 93.4, 41.6],
    # the bunker of the radio operators
    ["checkpoint", 47.0, 78.4, 90], ["brute", 48.4, 89.4, -90], ["shooter", 37.0, 90.0, -60], ["hunter", 59.0, 79.0, 180], ["crawler", 57.0, 90.0, -120, "c"], ["crawler", 38.0, 79.0, 0, "c"], ["shooter", 60.6, 86.0, 180, "23"],
    ["medkit", 35.0, 91.8], ["shells", 61.4, 91.4], ["bullets", 35.0, 77.0], ["cells", 53.6, 77.0], ["medkit_small", 61.6, 77.0], ["armor", 53.6, 91.6], ["console", 61.6, 83.4], ["console", 45.4, 92.5], ["med", 34.6, 80.0], ["locker", 36.5, 76.5, "medkit"], ["locker", 37.4, 76.5], ["bed", 35.4, 87.4, 90], ["bed", 40.6, 77.6, 0], ["rack", 55.5, 92.4], ["rack", 56.5, 92.4], ["vendor", 36.6, 92.5, N],
    ["hung", 38.0, 84.0], ["hung", 57.0, 84.0], ["box", 60.6, 91.8, "shells"], ["barrel", 51.4, 91.6], ["canister", 44.8, 77.0], ["canister", 54.4, 86.6], ["canister", 41.8, 91.4],
    ["soldier_sits", 47.6, 87.3, "note:note_gate", S], ["soldier_headless", 48.8, 82.0, "bullets", 30], ["soldier_face", 57.0, 81.6, "", 120], ["doctor_face", 38.4, 87.0, "", 40], ["doctor_nailed", 57.0, 76.18, "", S], ["soldier_half", 45.4, 88.4, "scrap", 80], ["overturned", 58.4, 87.6, 210], ["overturned", 45.0, 80.6, 20], ["gurney", 40.4, 90.4, 90],
    ["armor", 67.6, 79.0], ["medkit", 67.6, 82.4], ["grenades", 65.0, 82.6], ["cells", 65.0, 79.0],
    # after the switch: behind the wall, and on the landing field
    ["hunter", 30.0, 84.6, 0], ["burster", 28.6, 86.4, 0], ["crawler", 31.0, 86.6, 0, "23"],
    ["burster", 21.6, 68.4, 0], ["hunter", 20.4, 70.6, 0], ["crawler", 22.0, 70.4, 0], ["brute", 20.0, 67.6, 0, "23"],
    # the pass
    ["shooter", 87.6, 58.6, 160], ["shooter", 88.8, 59.6, 160, "23"], ["burster", 80.6, 66.0, 180], ["crawler", 79.0, 71.0, 180], ["hunter", 87.0, 70.0, 180], ["crawler", 84.6, 64.0, 180, "r"], ["moth", 82.0, 61.0, 180, "23"],
    ["medkit", 74.6, 60.4], ["shells", 86.0, 58.0], ["bullets", 87.6, 72.0], ["grenades", 75.6, 71.4], ["fuel", 79.0, 59.6], ["armor", 94.0, 63.0], ["checkpoint", 95.4, 64.0, 0],
    ["barrel", 78.3, 65.5], ["barrel", 82.4, 69.6], ["bones", 85.6, 66.4], ["post", 74.0, 66.6], ["overturned", 79.6, 63.0, 190], ["canister", 86.4, 62.6], ["canister", 78.4, 73.0], ["canister", 88.0, 63.4],
    ["soldier_crawls", 75.6, 64.6, "shells", 100], ["soldier_half", 83.0, 65.6, "", 200], ["soldier_sits", 77.4, 65.31, "", S], ["soldier_face", 93.0, 65.2, "scrap", 80],
    # the ravine
    ["brazier", 76.6, 78.0], ["brazier", 86.4, 78.0], ["moth", 87.0, 80.0, -90], ["moth", 78.0, 83.0, -90, "23"], ["shooter", 88.6, 91.4, -90], ["shooter", 85.4, 83.9, -90, "23"], ["crawler", 78.6, 91.0, -90],
    ["shells", 89.8, 81.8], ["armor", 72.0, 92.4], ["gun_launcher", 73.6, 91.6], ["grenades", 74.6, 92.6], ["medkit", 72.0, 90.6], ["cells", 91.4, 92.6], ["barrel", 90.6, 90.4], ["barrel", 84.0, 92.4], ["bones", 86.4, 91.0], ["bones", 72.6, 77.8],
    ["soldier_curled", 87.0, 92.4, "bullets", 60], ["doctor_back", 76.0, 86.0, "", 30], ["soldier_half", 90.6, 77.9, "scrap", W],
    # the last field
    ["shooter", 111.4, 48.0, 180], ["shooter", 111.4, 66.0, 180], ["crawler", 104.6, 58.0, 180, "r"], ["moth", 111.0, 40.0, 150], ["moth", 114.0, 58.0, 180, "23"], ["burster", 104.4, 70.4, 180], ["crawler", 101.6, 50.6, 60], ["hunter", 117.0, 45.6, 180, "r"], ["hunter", 117.0, 74.0, -150, "23"], ["crawler", 104.0, 38.0, 90],
    ["sniper", 112.9, 70.9, 180], ["sniper", 112.9, 43.9, 180], ["brute", 116.0, 55.0, 180],
    ["medkit", 101.0, 80.0], ["fuel", 104.6, 80.6], ["fuel", 116.6, 81.0], ["medkit", 116.6, 35.6], ["shells", 102.6, 36.6], ["bullets", 112.0, 58.0], ["cells", 111.4, 80.6], ["grenades", 111.0, 35.0], ["medkit_small", 104.6, 44.0], ["shells", 118.0, 61.6], ["medkit", 105.0, 63.6, "12"],
    ["ammo", 104.6, 54.6], ["med", 119.4, 52.4], ["barrel", 111.6, 52.8], ["barrel", 104.4, 60.4], ["barrel", 105.0, 61.2], ["box", 118.0, 61.8, "shells"], ["box", 101.4, 59.4], ["brazier", 110.8, 44.4], ["brazier", 110.8, 71.0], ["brazier", 119.6, 54.5], ["brazier", 119.6, 59.4], ["bones", 115.6, 61.4], ["bones", 102.0, 67.0], ["generator", 116.4, 68.6, 0], ["pallet", 111.8, 78.4, 0], ["pallet", 103.6, 52.4, 0], ["bottle", 101.4, 44.6],
    ["canister", 105.0, 47.4], ["canister", 111.0, 60.0], ["canister", 111.6, 60.6], ["canister", 105.0, 73.0], ["canister", 117.4, 43.0], ["canister", 105.4, 40.4],
    ["soldier_back", 105.0, 65.6, "shells", 60], ["soldier_crawls", 112.0, 47.0, "", 170], ["soldier_half", 116.6, 58.0, "scrap", W], ["soldier_back", 113.6, 53.4, "", 20], ["doctor_back", 103.6, 57.0, "note:note_shaft", 110], ["soldier_sits", 120.71, 60.0, "bullets", W], ["overturned", 105.0, 50.6, 180], ["overturned", 111.6, 64.0, 190], ["body_bag", 117.0, 52.0, "", 10],
    # after the last switch
    ["brute", 95.2, 76.6, 0], ["burster", 95.6, 78.0, 0], ["lurker", 125.0, 70.6, 180], ["burster", 123.6, 70.4, 180], ["crawler", 123.4, 72.0, 180, "23"],
    ["armor_big", 112.6, 89.0], ["medkit", 110.0, 89.4], ["cells", 115.4, 87.4], ["grenades", 115.4, 89.6],
    ["medkit_small", 123.0, 54.0], ["medkit_small", 123.0, 60.0], ["hung", 126.0, 59.8],
]


def height(x, z):
    kind = legend[m.grid[int(z)][int(x)]]
    return kind.get("floor", kind.get("stairs", {}).get("from", 0))


def on(what):
    """The marks of a trail, each on the floor it lies on."""
    return [{**p, "at": [p["at"][0], height(p["at"][0], p["at"][2]), p["at"][2]]} for p in what if "stairs" not in legend[m.grid[int(p["at"][2])][int(p["at"][0])]]]


def spot(frame, x, z, size, **more):
    return stain(frame, x, height(x, z), z, size, **more)


def shaded(x, y, z, floor, color, power, reach=10, rod=0.7, shadow=False, **more):
    fx = "~" + more["fx"] if "fx" in more else ""
    props.append({"what": "shade", "at": [x, y + 0.2, z], "rod": rod, "color": color + fx})
    return {"at": [x, y, z], "to": [x, floor, z + 0.1], "color": color, "power": power, "reach": reach, "beam": [0.35, 2.6, 0.18, y - floor - 0.5, 0.0], "shadow": shadow, **DOWN, **more}


OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
# the lamps at the corners of the landing pad still wait for somebody
corners = [alarm([x, 1.1, z], [0, 1, 0], reach=8, power=6) for x, z in ((40.3, 44.3), (53.7, 44.3), (40.3, 55.7), (53.7, 55.7))]
# and at the eastern gate red ones warn: it is the way on, seen from the whole field
corners += [alarm([70.95, 3.3, z], [-1, 0, 0], reach=9, power=9) for z in (61.4, 66.6)]
props = [c[1] for c in corners]
lights = [c[0] for c in corners] + [
    {"at": [5.0, 2.8, 54.0], "color": COLD, "power": 4, "reach": 7, "fx": "flicker", "halo": 1.8}, {"at": [12.0, 2.8, 54.0], "color": AMBER, "power": 5, "reach": 9, "halo": 1.8},
    {"at": [17.4, 2.0, 52.2], "color": "ffd9a0", "power": 5, "reach": 9, "extra": True},
    # the lander still burns inside
    {"at": [64.6, 1.4, 63.4], "color": FIRE, "power": 9, "reach": 10, "fx": "fire", "extra": True}, {"at": [59.0, 1.2, 63.0], "color": "ff5a20", "power": 5, "reach": 8, "fx": "fire", "extra": True},
    # the hut: hardly more than its screens
    {"at": [11.8, 5.6, 17.0], "color": "a8c4ff", "power": 5, "reach": 9, "halo": 2.4}, {"at": [16.9, 5.6, 19.8], "color": "a8c4ff", "power": 4, "reach": 8, "fx": "flicker", "halo": 2.0},
    # the radio house
    *[{"at": [x, 6.3, z], "color": COLD, "power": 5, "reach": 10, "halo": 2.0, **more} for x, z, more in ((106.9, 9.9, {}), (106.9, 20.9, {"fx": "flicker"}), (116.9, 10.9, {}), (116.9, 19.9, {}))],
    {"at": [104.0, 4.9, 8.4], "color": "30ff90", "power": 2.6, "reach": 5}, {"at": [114.0, 4.9, 8.4], "color": "30ff90", "power": 2.6, "reach": 5},
    # the store
    shaded(82.5, 4.0, 44.0, 1.5, AMBER, 24, shadow=True), shaded(74.6, 4.0, 43.0, 0, AMBER, 18), shaded(88.4, 4.0, 48.6, 0, AMBER, 18, fx="flicker"),
    {"at": [75.0, 4.4, 38.0], "color": COLD, "power": 5, "reach": 10, "halo": 1.8}, {"at": [83.0, 4.4, 38.0], "color": COLD, "power": 5, "reach": 10, "halo": 1.8}, {"at": [80.0, 4.4, 49.6], "color": COLD, "power": 4, "reach": 9, "halo": 1.8},
    # the bunker
    shaded(47.5, 3.5, 83.4, 0, AMBER, 20, shadow=True), {"at": [38.6, 3.9, 80.6], "color": COLD, "power": 5, "reach": 10, "halo": 1.8}, {"at": [38.6, 3.9, 88.6], "color": COLD, "power": 4, "reach": 9, "fx": "flicker", "halo": 1.8}, {"at": [56.6, 3.9, 80.6], "color": COLD, "power": 5, "reach": 10, "halo": 1.8}, {"at": [56.6, 3.9, 88.6], "color": COLD, "power": 4, "reach": 9, "halo": 1.8},
    {"at": [48.5, 2.6, 91.4], "color": "ff1c08", "power": 5, "reach": 7, "fx": "pulse", "halo": 1.4},
    {"at": [125.0, 3.0, 56.6], "color": "ff7a30", "power": 6, "reach": 9, "fx": "pulse", "halo": 2.0},
]
props += [
    # the way in
    *on(trail((7.0, 53.6), (12.0, 53.6), (17.0, 54.0))), stain(HAND, 15.0, 1.35, 52.4, 0.62, out=OUT_W, turn=0), spot(SPLAT2, 9.8, 55.6, 1.0),
    # the field: where it came down, where they shot from
    *[spot(SOOT, x, z, size) for x, z, size in ((46.0, 46.4, 3.2), (49.6, 50.0, 2.6), (43.0, 51.6, 2.2), (55.6, 60.6, 3.0), (60.0, 62.6, 2.6), (64.0, 64.4, 3.0), (52.0, 58.8, 2.4), (34.4, 48.6, 2.0), (62.4, 43.4, 2.2), (81.0, 64.6, 2.4), (105.0, 58.6, 2.2), (115.0, 57.0, 2.4))],
    *on(trail((50.4, 52.0), (54.4, 53.0), (57.0, 56.0))), *on(trail((43.4, 47.6), (41.0, 50.4))), *on(trail((35.0, 55.8), (34.0, 60.0))), spot(SPLAT, 47.0, 53.8, 1.2), spot(SPLAT3, 31.0, 57.0, 1.0), spot(SPLAT2, 60.0, 45.0, 1.2),
    *torn([60.0, 2.6, 60.06], [60.3, 0.9, 60.4]), cable([57.4, 2.7, 59.5], [58.6, 2.7, 67.4], 0.9), cable([63.6, 2.7, 59.5], [65.0, 2.7, 67.4], 0.7),
    {"what": "steam", "at": [63.6, 0.9, 60.1], "way": [0.2, 0.5, 1.0], "on": 1.8, "off": 2.6, "power": 3.6},
    # the hut, the camp, the radio house
    *on(trail((11.4, 18.6), (15.6, 18.0), (20.6, 17.8), (25.0, 18.0))), cable([7.1, 5.6, 14.0], [20.9, 5.4, 16.0], 0.7),
    *on(trail((86.4, 19.6), (87.6, 14.0), (87.0, 10.4))), spot(SPLAT3, 90.0, 21.4, 1.2), cable([90.2, 8.9, 12.2], [101.0, 7.0, 13.0], 1.0),
    *on(trail((115.0, 15.6), (108.6, 15.0), (102.6, 14.8))), spot(SPLAT3, 113.0, 17.0, 1.1), *torn([109.0, 6.75, 16.6], [109.2, 4.6, 16.8]), cable([102.1, 6.0, 9.0], [110.9, 6.4, 10.0], 0.7),
    # the store and the bunker
    *on(trail((82.0, 47.6), (77.6, 45.6), (73.4, 42.8))), cable([72.1, 4.6, 37.0], [90.9, 4.5, 40.0], 0.9), cable([72.1, 4.5, 50.0], [86.0, 4.9, 48.0], 0.8),
    *on(trail((48.8, 82.4), (47.4, 78.0), (46.8, 76.4))), spot(SPLAT3, 58.6, 89.6, 1.2), spot(STEPS, 47.4, 77.2, 0.75, turn=0), *torn([50.0, 4.35, 84.6], [50.2, 2.2, 84.8]), cable([44.1, 3.8, 79.0], [51.9, 3.9, 81.0], 0.6),
    # the last field
    spot(SPLAT, 103.0, 61.0, 1.2), *on(trail((116.0, 58.2), (120.4, 57.0), (123.6, 57.0))), *on(trail((105.0, 66.2), (106.6, 69.0))),
    # what they wrote
    words("no_ship", 13.0, 2.2, 50.0, OUT_S, 0.9), words("storm_wait", 18.6, 1.9, 49.0, OUT_S), words("from_above", 22.4, 1.8, 49.0, OUT_S, 0.8), words("hollow", 21.4, 1.8, 59.0, OUT_N, 0.8),
    words("forty", 17.6, 4.9, 24.0, OUT_N, 0.9), words("counted", 9.4, 4.9, 12.0, OUT_S, 0.8), words("not_ours", 109.0, 4.9, 24.0, OUT_N, 0.9), words("sky_looks", 113.4, 5.0, 24.0, OUT_N, 0.8), words("hears", 122.0, 4.9, 16.4, OUT_W, 0.9),
    words("orders", 74.0, 1.9, 46.0, OUT_N, 0.9), words("draught", 91.0, 1.9, 41.6, OUT_W, 0.9), words("save_us", 80.0, 1.9, 52.0, OUT_N, 0.9), words("alone", 34.0, 1.9, 82.6, OUT_E, 0.9), words("no_down", 50.4, 1.9, 93.0, OUT_N, 0.8), words("days", 57.4, 1.9, 93.0, OUT_N, 0.9), words("saw_door", 63.0, 1.8, 78.4, OUT_W, 0.8),
    words("eye", 46.6, 1.1, 48.4, (0, 1, 0)), words("run", 122.0, 1.9, 54.6, OUT_E, 0.8),
]
props += bled(things, height)

# ---------- round and slanting walls ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(8, 50, 14, 57, 0, 0, 0, 0, flat=True)
room(7, 12, 20, 23, 3, 3, 3, 3)
room(7, 25, 14, 29, 0, 0, 2.5, 2.5)
room(102, 7, 121, 23, 4, 5, 4, 4)
room(72, 36, 90, 51, 3, 3, 4, 0)
room(34, 76, 62, 92, 4, 0, 3, 4)
room(71, 79, 92, 93, 0, 0, 4, 0)
room(122, 53, 128, 60, 0, 2, 2, 0, flat=True)
# ---------- 28.12.2026: half as large again, nothing of the old moves: a gap east of the last field leads to the dig, north of it
# lies the headquarters with the switch of the shaft, south of it the aid post ----------
m.grid = [[*row, *["#"] * 50] for row in m.grid]
m.w = len(m.grid[0])
legend["д"] = {"floor": -1.4, "light": [0.9, 0.7, 0.6], **{**STONE, "riser": "wall_rock"}}
rect("#", 112, 31, 112, 31)
rect("y", 115, 63, 121, 65)
rect("Γ", 122, 63, 122, 65)
rect("y", 123, 63, 133, 65)
rect("y", 134, 44, 176, 84)
rough("y", 134, 44, 176, 84, (134, 64), (154, 44), (153, 84), (139, 49), (171, 78))
rect("д", 146, 56, 163, 72)
rect("s", 153, 56, 156, 59)
rect("j", 151, 69, 154, 72)
rect("ω", 138, 48, 139, 49)
rect("ω", 170, 78, 171, 79)
crag(166.0, 61.0, 1.6, 4.2, "y")
crag(142.0, 72.0, 3.8, 1.6, "y")
dune(140.4, 56.0, 3.2, 2.6, "y")
dune(168.0, 50.0, 3.6, 2.8, "y")
dune(160.0, 79.0, 4.2, 2.4, "y")
dune(170.6, 70.4, 2.6, 3.4, "y")
# the headquarters
rect("Γ", 153, 43, 156, 43)
rect("v", 140, 28, 170, 42)
rect("D", 145, 27, 146, 27)
rect("D", 163, 27, 164, 27)
rect("v", 140, 14, 152, 26)
rect("v", 156, 14, 170, 26)
rect("D", 154, 20, 154, 21)
rect("v", 153, 20, 153, 21)
rect("v", 155, 20, 155, 21)
rect("V", 147, 34, 150, 35)
rect("V", 159, 34, 162, 35)
rect("V", 145, 20, 147, 21)
rect("V", 162, 20, 165, 21)
for x in (147, 162):
    rect("K", x, 31, x + 1, 31)
    rect("K", x, 39, x + 1, 39)
rect("M", 163, 13, 163, 13)
# the aid post
rect("y", 150, 85, 157, 86)
rect("y", 138, 87, 172, 95)
rough("y", 138, 87, 172, 95, (150, 87), (154, 87), (158, 87), (141, 91), (168, 91))
room(134, 44, 176, 84, 5, 7, 7, 5)
room(140, 14, 152, 26, 2, 0, 0, 0, flat=True)
room(156, 14, 170, 26, 0, 3, 0, 0, flat=True)

NEW = [
    # the gap and the dig: they dug where the ground had knocked
    ["checkpoint", 125.0, 64.6, 0], ["shells", 124.4, 63.4], ["medkit", 124.4, 65.6],
    ["hunter", 141.0, 62.0, 180], ["hunter", 158.6, 51.0, 180], ["crawler", 144.0, 52.0, 180], ["shooter", 157.6, 66.0, 180], ["shooter", 148.6, 61.0, 180], ["lurker", 160.4, 69.6, 180], ["burster", 151.0, 65.4, 180], ["warder", 169.0, 64.0, 180], ["sniper", 139.0, 49.0, 40, "23"], ["sniper", 171.0, 79.0, 200], ["moth", 158.0, 69.0, 180], ["crawler", 143.0, 78.6, -90, "r"], ["stalker", 171.0, 56.0, 180], ["hunter", 165.6, 75.8, 180, "23"], ["brute", 159.0, 60.6, 180, "3"],
    ["medkit", 136.6, 57.0], ["bullets", 141.6, 50.0], ["shells", 147.4, 57.4], ["medkit", 162.4, 57.6], ["grenades", 162.6, 71.4], ["cells", 147.0, 71.6], ["armor", 174.0, 61.6], ["shells", 172.6, 73.4], ["bullets", 146.6, 81.0], ["fuel", 137.0, 75.4], ["double", 155.0, 68.0],
    ["soldier_crawls", 144.0, 63.6, "note:note_plateau_dig", 190], ["soldier_back", 158.6, 74.4, "shells", 60], ["soldier_kneels", 149.6, 58.8, "scrap", 60], ["soldier_curled", 161.0, 62.6, "", 130], ["soldier_face", 168.6, 53.8, "bullets", 210], ["soldier_crawls", 157.4, 48.4, "scrap", 250], ["worker_curled", 152.4, 62.2, "", 40], ["worker_kneels", 156.6, 63.6, "", 280], ["canister", 162.4, 67.0], ["canister", 137.4, 68.4], ["barrel", 148.0, 49.0], ["barrel", 148.9, 49.5],
    # the headquarters
    ["shooter", 144.0, 31.0, 90], ["hunter", 164.4, 37.6, 90], ["burster", 166.6, 30.0, 90], ["crawler", 151.6, 30.6, 90, "c"], ["warder", 146.0, 18.0, 90], ["lurker", 142.0, 24.4, 0], ["hunter", 167.6, 18.6, 90], ["shooter", 158.6, 16.4, 60, "23"], ["brute", 166.0, 23.6, 90, "3"],
    ["checkpoint", 158.0, 41.0, -90], ["medkit", 141.0, 41.4], ["shells", 169.4, 41.4], ["bullets", 141.0, 29.0], ["med", 140.24, 36.0, E], ["ammo", 170.76, 36.0, W], ["armor_big", 141.4, 16.4], ["cells", 151.6, 14.8], ["grenades", 157.0, 25.6], ["medkit", 169.6, 25.4], ["fuel", 151.8, 25.6],
    ["foreman_sits", 140.4, 33.6, "note:note_plateau_hq", E], ["soldier_sits", 140.4, 22.6, "scrap", E], ["soldier_headless", 160.6, 21.0, "shells", 20], ["guard_lies", 156.4, 31.4, "", 70], ["soldier_kneels", 164.8, 16.6, "scrap", 240], ["locker", 141.4, 28.4, "bullets"], ["locker", 142.3, 28.4, "shells"], ["terminal", 149.0, 14.4, "plateau1"],
    # the aid post
    ["burster", 148.6, 91.0, 0], ["burster", 164.0, 90.4, 180], ["hunter", 168.4, 92.0, 180], ["crawler", 148.6, 93.6, -60, "r"], ["stalker", 160.4, 93.8, -120, "23"], ["medkit", 141.0, 93.4], ["medkit", 168.4, 89.0], ["shells", 156.8, 94.4], ["shield", 140.8, 89.0, "12"], ["cells", 170.0, 93.4], ["armor", 151.0, 94.2],
    ["medic_lies", 159.0, 90.8, "note:note_plateau_aid", 60], ["soldier_curled", 146.6, 89.4, "scrap", 100], ["body_bag", 163.6, 93.6, "", 90], ["body_bag", 165.0, 93.6, "", 92], ["body_bag", 166.4, 93.4, "scrap", 88], ["soldier_crawls", 152.6, 89.8, "", 80],
]
things += NEW


def pole(x, z, color=AMBER, power=9, **more):
    return {"at": [x, height(x, z) + 3.6, z], "color": color, "power": power, "reach": 13, "halo": 1.9, **more}


lights += [
    pole(118.6, 64.4, power=6), pole(128.0, 64.4, power=6), pole(137.4, 60.0), pole(146.0, 53.6, COLD), pole(164.6, 54.6), pole(172.6, 64.0, COLD), pole(164.8, 73.8), pole(146.4, 75.0, COLD, fx="flicker"), {"at": [154.6, 1.0, 64.4], "color": "ff7a30", "power": 12, "reach": 13, "fx": "pulse"}, {"at": [150.4, 0.8, 68.0], "color": FIRE, "power": 6, "reach": 9, "fx": "fire"},
    shaded(148.5, 3.6, 34.6, 0, AMBER, 20, shadow=True), shaded(161.0, 3.6, 34.6, 0, AMBER, 20), {"at": [142.0, 3.8, 39.6], "color": COLD, "power": 6, "reach": 10, "halo": 1.8}, {"at": [168.4, 3.8, 39.6], "color": COLD, "power": 6, "reach": 10, "halo": 1.8, "fx": "flicker"}, {"at": [154.8, 3.8, 30.0], "color": COLD, "power": 6, "reach": 10, "halo": 1.8},
    shaded(146.4, 3.6, 20.4, 0, AMBER, 20), {"at": [150.6, 3.6, 15.4], "color": "30ff90", "power": 3, "reach": 6}, shaded(163.6, 3.6, 20.6, 0, AMBER, 20, shadow=True), {"at": [163.5, 2.6, 14.6], "color": "ff1c08", "power": 5, "reach": 7, "fx": "pulse", "halo": 1.4}, {"at": [158.0, 3.8, 24.4], "color": COLD, "power": 5, "reach": 9, "halo": 1.8},
    pole(145.0, 92.4, COLD, 9), pole(154.0, 91.6, AMBER, 9), pole(165.4, 91.0, COLD, 9, fx="flicker"),
]
props += bled(NEW, height)
props += [
    *on(trail((117.0, 64.2), (126.0, 64.2), (136.0, 63.6), (143.4, 63.6))), *[spot(SOOT, x, z, n) for x, z, n in ((154.6, 64.6, 3.2), (142.0, 58.6, 2.4), (166.0, 70.0, 2.4), (150.0, 80.0, 2.4))], spot(SPLAT3, 158.4, 66.8, 1.3), spot(SPLAT, 151.0, 60.6, 1.3),
    *on(trail((154.8, 48.0), (154.6, 41.0), (153.0, 38.0))), spot(SPLAT2, 160.8, 21.2, 1.4), spot(POOL, 156.6, 31.6, 1.5), *torn([157.0, 4.35, 36.0], [157.3, 2.0, 36.4]), cable([140.1, 4.0, 32.0], [152.0, 4.2, 28.4], 0.8), cable([156.1, 4.0, 16.0], [170.0, 4.2, 24.0], 0.9),
    *on(trail((153.6, 82.0), (153.4, 88.0), (158.6, 90.6))), spot(POOL, 146.6, 89.6, 1.5), spot(POOL, 165.0, 93.0, 2.2),
    words("hollow", 154.0, 1.9, 28.0, OUT_S, 1.0), words("not_ours", 170.99, 1.9, 33.0, OUT_W, 0.9), words("counted", 140.0, 1.9, 18.6, OUT_E, 0.8), words("no_down", 160.0, 1.9, 14.0, OUT_S, 0.9), words("from_above", 151.0, 1.9, 43.0, OUT_N, 0.8),
]
m.settle(things)

lost = [t for t in things if legend[m.grid[int(t[2])][int(t[1])]].get("solid")]  # nothing stands in a rock
assert not lost, f"in a wall: {lost}"

m.place(things, legend, [
    # nests look at the way the enemy comes: out of the gully, both sides of the camp's gate, the door of the radio, of the bunker, before the exit
    ["sandbags", 104.6, 15.2, 270], ["sandbags", 46.9, 81.4, 180], ["sandbags", 116.9, 56.9, 270],
    # dishes under the open sky, beside a generator or the hut
    ["dish", 24.0, 15.4, 30], ["dish", 98.6, 22.0, 320], ["dish", 63.9, 68.9, 330], ["dish", 114.4, 69.6, 30],
    # rocks of the field: cover from the ridge
    ["boulder", 33.9, 46.4, 20], ["boulder", 60.4, 39.8, 200], ["boulder", 60.0, 50.4, 75], ["boulder", 43.0, 38.9, 130], ["boulder", 29.0, 70.6, 300], ["boulder", 34.6, 37.6, 250],
    ["stones", 36.0, 49.2, 110], ["stones", 62.6, 48.2, 10], ["stones", 39.6, 71.6, 200], ["stones", 28.2, 64.6, 80], ["stones", 51.4, 64.8, 320],
    # what came down with the ship
    ["wing", 53.0, 59.6, 30], ["engine", 57.4, 56.4, 250],
    # the shift went in a circle: the same bags, the same signs
    ["sign", 35.4, 53.0, 0], ["bags", 36.4, 66.0, 20], ["sign", 49.8, 72.6, 180], ["searchlight", 37.2, 47.6, 60], ["cross", 65.6, 36.4, 20], ["cross", 67.2, 36.6, 350],
    ["mast", 47.6, 14.4, 0], ["sign", 68.6, 20.6, 180], ["stones", 34.0, 17.0, 60], ["stones", 58.6, 15.4, 150],
    # the stronghold. Its gate: the boom, wire and walls of sacks to both sides, the gun
    ["barrier", 77.0, 15.5, 270], ["bagwall", 77.4, 13.4, 270], ["bagwall", 77.4, 21.4, 270], ["bagwall", 77.4, 23.4, 270], ["wire", 75.6, 13.2, 270], ["wire", 75.3, 21.6, 270], ["hedgehog", 75.6, 15.0, 20], ["mgun", 78.6, 21.2, 270],
    # tents in rows, a fire between them, the kitchen, their dead
    ["armytent", 80.2, 12.4, 0], ["armytent", 83.4, 12.2, 0], ["armytent", 86.8, 23.4, 180], ["armytent", 90.0, 23.2, 180], ["chair", 80.9, 15.9, 110], ["chair", 82.6, 16.3, 220], ["kitchen", 79.0, 24.8, 30], ["bags", 79.6, 14.7, 15],
    ["cross", 83.6, 9.3, 350],
    # the watch, the rounds behind it, the flag, the second line
    ["towertop", 89.0, 11.0, 0], ["ammostack", 86.3, 11.6, 90], ["ammostack", 89.2, 13.0, 0], ["flagpole", 87.2, 14.6, 0], ["bagwall", 88.6, 17.0, 270], ["bagwall", 88.6, 19.0, 270], ["mgun", 90.7, 18.2, 270], ["mortar", 92.0, 15.4, 270],
    # the command's tent
    ["roof", 94.6, 11.8, 0], ["bagpost", 92.1, 13.9, 0], ["bagpost", 97.1, 13.9, 0], ["maptable", 94.8, 12.0, 0], ["desk", 93.4, 10.3, 0], ["chair", 95.0, 10.8, 10], ["generator", 98.9, 14.6, 90],
    # the surgeon's
    ["roof", 95.0, 22.8, 180], ["bagpost", 92.5, 20.7, 0], ["bagpost", 97.5, 20.7, 0], ["stretcher", 94.2, 23.4, 90], ["stretcher", 95.8, 23.4, 90], ["cross", 98.8, 24.4, 350],
    # the pass and the last field
    ["bagwall", 76.4, 66.6, 270], ["mgun", 77.6, 67.0, 270], ["hedgehog", 74.6, 61.6, 30], ["hedgehog", 91.8, 66.2, 70], ["bagwall", 117.0, 54.4, 270], ["mgun", 118.2, 57.0, 270], ["wire", 114.8, 55.6, 270], ["wire", 114.8, 59.2, 270], ["hedgehog", 112.6, 56.4, 10],
    ["boulder", 80.6, 70.4, 60], ["stones", 86.6, 66.2, 0], ["stones", 76.0, 62.0, 140], ["sign", 94.0, 65.4, 180],
    ["boulder", 102.6, 42.0, 0], ["boulder", 114.4, 51.0, 100], ["boulder", 113.2, 61.6, 220], ["boulder", 104.0, 77.8, 160], ["boulder", 115.4, 74.6, 20], ["boulder", 115.8, 39.6, 280],
    ["stones", 105.6, 53.6, 60], ["stones", 113.4, 47.2, 0], ["stones", 117.6, 79.0, 90],
    ["bags", 102.0, 57.6, 60], ["sign", 100.4, 61.0, 0], ["bags", 116.4, 60.2, 250], ["searchlight", 118.6, 61.2, 230], ["cross", 114.6, 34.4, 0], ["mast", 100.8, 36.6, 0],
    # the dig: the rock that came up, tents of those who dug, guns that look into it and not away from it
    ["boulder", 154.6, 64.2, 0], ["searchlight", 145.2, 60.6, 90], ["searchlight", 164.6, 66.6, 270], ["mgun", 144.8, 67.4, 90], ["bagwall", 144.4, 69.4, 90], ["bagwall", 159.6, 54.8, 180], ["bagwall", 157.4, 74.6, 0], ["mortar", 148.6, 74.6, 20], ["ammostack", 146.8, 77.4, 0],
    ["armytent", 141.6, 81.0, 180], ["bags", 145.4, 82.0, 10], ["sandbags", 150.6, 47.0, 0], ["sandbags", 159.4, 47.0, 0], ["wire", 136.0, 60.6, 270], ["wire", 136.0, 67.6, 270], ["hedgehog", 137.4, 64.8, 30], ["hedgehog", 161.6, 76.0, 70],
    ["boulder", 143.6, 47.8, 60], ["boulder", 174.0, 55.0, 200], ["boulder", 164.4, 74.4, 330], ["boulder", 160.6, 58.6, 100], ["stones", 148.0, 68.6, 30], ["stones", 161.0, 65.4, 200], ["stones", 172.4, 68.0, 90], ["stones", 139.0, 78.0, 10], ["rover", 163.0, 49.6, 200], ["mast", 174.0, 76.0, 0], ["sign", 132.4, 63.4, 270], ["cross", 172.4, 58.6, 330], ["cross", 173.8, 58.9, 10], ["bags", 144.6, 56.6, 80], ["sign", 153.0, 81.8, 0],
    # the headquarters: the map, the radio, the desks of those who gave the orders
    ["maptable", 149.0, 36.8, 0], ["maptable", 161.0, 36.8, 0], ["chair", 149.0, 38.4, 170], ["chair", 162.6, 38.2, 210], ["maptable", 144.4, 33.6, 90], ["maptable", 166.4, 33.6, 270], ["chair", 143.0, 33.4, 80], ["chair", 167.8, 33.6, 260], ["radio", 158.6, 28.5, 0], ["shelf", 150.6, 28.4, 0], ["rack", 169.6, 28.5, 0], ["helmets", 140.42, 38.6, 90], ["generator", 169.9, 39.0, 270],
    ["console", 143.6, 14.5, 0], ["console", 144.8, 14.5, 0], ["console", 146.0, 14.5, 0], ["rack", 152.5, 17.4, 270], ["rack", 152.5, 18.6, 270], ["maptable", 146.4, 22.8, 0], ["chair", 146.4, 24.2, 180], ["bunks", 141.6, 26.4, 180], ["stacks", 149.0, 26.6, 180],
    ["maptable", 163.6, 23.4, 0], ["chair", 163.6, 24.8, 180], ["maptable", 160.0, 18.6, 90], ["rack", 170.4, 20.6, 270], ["rack", 170.4, 21.8, 270], ["shelf", 156.35, 23.0, 90], ["bunks", 168.0, 26.4, 180], ["ammostack", 158.6, 14.8, 0],
    # the aid post
    ["roof", 144.6, 91.6, 0], ["bagpost", 142.1, 93.7, 0], ["bagpost", 147.1, 93.7, 0], ["stretcher", 143.6, 91.0, 90], ["stretcher", 145.8, 92.4, 90], ["armytent", 161.6, 89.4, 0], ["kitchen", 156.6, 88.6, 340], ["bagwall", 149.0, 87.8, 0], ["cross", 166.4, 88.6, 350], ["cross", 167.8, 88.5, 10], ["cross", 169.2, 89.2, 345], ["bags", 154.6, 94.4, 180],
])

m.save("plateau", "Сектор Ноль: плато", "plateau", [4.8, 53.9, 0], legend, things, lights=lights, props=props, air="sand", par=1000,
       after=["Шахта дышит жаром. Внизу ядро", "и тот, кто его сторожит."])
