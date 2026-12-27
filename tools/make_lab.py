"""Builds data/levels/lab.json, the laboratories on three tiers: python tools/make_lab.py

The canals lie at -4, the way at 0, the
galleries at +4. A cell has one slab at most, so where a tunnel runs below, the gallery over it has a gap to jump.
"""
import json
from math import cos, radians, sin
from pathlib import Path

from furnish import Furnish
from level_kit import BARE, DRAG, POOL, SPLAT, SPLAT2, SPLAT3, cable, stain, torn, trail

W, H = 112, 118
low = [["#"] * W for _ in range(H)]
up = [[" "] * W for _ in range(H)]


DOWN = 21  # the old part of the draft was drawn so many cells farther up
shift = DOWN


def rect(letter, x0, z0, x1, z1, grid=low):
    z0, z1 = z0 + shift, z1 + shift
    assert 0 < x0 <= x1 < W - 1 and 0 < z0 <= z1 < H - 1, f"{letter} {x0},{z0} {x1},{z1} leaves the map"
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            grid[z][x] = letter


def slab(letter, x0, z0, x1, z1):
    rect(letter, x0, z0, x1, z1, up)


def ring(letter, x0, z0, x1, z1, wide):
    """A gallery along the walls of a hall."""
    for a in ((x0, z0, x1, z0 + wide - 1), (x0, z1 - wide + 1, x1, z1), (x0, z0, x0 + wide - 1, z1), (x1 - wide + 1, z0, x1, z1)):
        slab(letter, *a)


def flat(fl, ce, light, wall="wall_lab", tex="floor_tile", over="ceil_lab", **more):
    return {"floor": fl, "ceil": ce, "light": light, "wall": wall, "floor_tex": tex, "ceil_tex": over, "riser": more.pop("riser", wall), **more}


def door(fl, header="wall_door", **more):
    return {"floor": fl, "door": {"to": fl + 2.6, "speed": 4, "wait": 4, **more}, "light": 0.8, "wall": "wall_metal", "header": header, "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}


def steps(way, ce, a=0, b=4):
    return {"stairs": {"dir": way, "from": a, "to": b}, "ceil": ce, "light": [0.8, 0.9, 1.0], "wall": "wall_lab", "riser": "riser", "flank": "wall_lab", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"}


GLOOM = {"wall": "wall_lab_dark", "flank": "wall_lab_dark"}  # stairs in a dark room
DAY, DIM, DARK, WARM = [0.75, 0.88, 0.96], [0.5, 0.62, 0.7], [0.2, 0.3, 0.42], [1.0, 0.85, 0.6]
legend = {
    "#": {"solid": True},
    "C": {"solid": True, "wall": "wall_cryo"},  # the capsule
    "K": {"solid": True, "wall": "wall_rack"},
    "a": flat(0, 7.4, DAY),  # the reception, the office of Vern over it
    "o": flat(4, 7.4, WARM, "wall_metal", "floor_lift"),
    "b": flat(0, 3.9, DAY),
    "h": flat(0, 12, DAY),  # the cryo hall
    "g": flat(4, 12, DAY, tex="floor_grate", riser="wall_hazard"),
    "r": flat(0, 12, DAY),  # the floor over the canals
    "i": flat(1.0, 12, WARM, tex="floor_lift", riser="wall_hazard"),
    "*": flat(1.0, 12, [1.2, 0.9, 0.5], tex="floor_pad", throw=19.0),
    "p": flat(-4.5, 12, [0.4, 0.9, 1.1], "wall_lab_dark", "coolant", hurt=24, slows=0.55),
    "k": flat(-4, 12, DARK, "wall_lab_dark", "floor_grate", riser="wall_pipes"),
    "=": {"floor": -4, "ceil": 12, "lift": {"to": 0.5, "speed": 1.5, "wait": 1e9, "trap": "bridge"}, "light": [0.8, 1.1, 1.2], "wall": "wall_lab", "riser": "lift_side", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "t": flat(-4, -0.6, DARK, "wall_pipes", "floor_grate"),  # tunnels
    "l": {"floor": -4, "ceil": 3.6, "lift": {"to": 0, "speed": 2.2, "wait": 3}, "light": WARM, "wall": "wall_metal", "riser": "lift_side", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    "D": door(0),
    "U": door(0, "wall_door_blue", key="pass"),
    "P": door(4, "wall_door_blue", key="pass"),  # from the office of Vern to the gallery
    "d": door(-4),
    "R": door(0, "wall_door_red", key="red"),
    "G": door(4, "wall_door", trap="gallery", shown=True, wait=1e9),
    "E": door(0, "wall_door", trap="lift", shown=True, wait=1e9),
    "[": {**door(0, "wall_lab", trap="handle", wait=1e9)},
    "{": {**door(0, "wall_lab", trap="bridge", wait=1e9)},
    "]": {**door(0, "wall_lab_dark", trap="lift", wait=1e9)},
    "S": {**door(0, "wall_lab", secret=True, wait=1e9), "wall": "wall_lab"},
    "Q": {**door(0, "wall_lab_dark", secret=True, wait=1e9), "wall": "wall_lab_dark"},
    "W": {**door(-4, "wall_pipes", secret=True, wait=1e9), "wall": "wall_pipes"},
    "M": flat(-4, -1.2, [0.7, 0.3, 0.26], "wall_pipes", "floor_grate"),
    "m": flat(0, 2.8, [0.7, 0.3, 0.26], "wall_pipes", "floor_grate"),
    "c": flat(0, 5.2, DAY, over="ceil_lab_lamp"),  # the laboratories
    "v": flat(0, 9, DIM, "wall_lab_dark", "floor_grate"),  # the machines
    "V": flat(4, 9, DAY, "wall_lab_dark", "floor_grate", riser="wall_hazard"),
    "^": flat(0, 9, [1.2, 0.9, 0.5], "wall_lab_dark", "floor_pad", throw=14.4),
    "n": flat(4, 7, [1.2, 1.1, 0.9], "wall_hazard", "floor_lift"),  # before a switch
    "y": flat(0, 10, DAY, "wall_lab_dark"),  # the last hall
    "Y": flat(4, 10, DAY, "wall_lab_dark", "floor_grate", riser="wall_hazard"),
    "s": flat(-4, 10, DARK, "wall_cryo", "floor_tile", riser="wall_lab_dark"),  # the cold store under it
    "j": {**flat(0, 4.4, [0.55, 0.62, 0.68]), "wound": True},  # here the barrels go up, see scripts/game/wound.gd
    "O": flat(0, 4.4, [0.55, 0.62, 0.68]),  # before the cage
    "J": flat(0, 3.6, [0.36, 0.48, 0.62], "wall_lab"),  # the room with the injector
    "5": steps("x-", 7.4), "6": {**steps("x+", 3.4, 0, -4), "wall": "wall_pipes", "ceil_tex": "wall_metal"},
    "q": flat(0, 3.6, DIM, "wall_lab_dark"),  # offices, bedrooms
    "w": flat(0, 4.2, DAY),  # wards
    "f": flat(0, 4.2, WARM),  # the canteen
    "u": flat(-4, 1.5, DARK, "wall_pipes", "floor_grate"),  # pumps and the generator
    "1": steps("z-", 9) | GLOOM, "2": steps("x+", 10) | GLOOM, "3": steps("x-", 10) | GLOOM,
    "e": {**flat(0, 3.4, [0.7, 1.4, 0.95], "wall_lab_dark", "exit_pad"), "exit": True, "fx": "pulse"},
    "X": {"solid": True, "wall": "wall_switch", "switch": {"id": "bridge", "say": "МОСТ ПОДНЯТ", "needs": "handle"}},
    "L": {"solid": True, "wall": "wall_switch", "switch": {"id": "lift", "say": "КЛЕТЬ ОТКРЫТА НА ТОМ КОНЦЕ"}},
    "λ": {"floor": 0, "ceil": 3.4, "light": 0.7, "wall": "wall_metal", "floor_tex": "floor_lift"},
    "κ": {"floor": 0, "ceil": 3.0, "light": 0.5, "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "ψ": {"floor": 0, "ceil": 6.7, "light": [0.75, 0.88, 0.96], "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "ω": {"floor": 0, "ceil": 2.7, "light": [0.75, 0.88, 0.96], "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "Ω": {"floor": 4, "ceil": 6.7, "light": [1.0, 0.85, 0.6], "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "ο": {"floor": -4, "ceil": -1.3, "light": [0.3, 0.45, 0.6], "wall": "wall_metal", "floor_tex": "floor_grate", "ceil_tex": "wall_metal"},
    "δ": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal", "lamp": "ff1c08~blink", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "Z": {"solid": True, "wall": "wall_switch", "switch": {"id": "gallery", "say": "ДВЕРЬ НА ГАЛЕРЕЮ ОТКРЫТА"}},
}

# the reception, Vern's office over it, the ways to the hall below and above
rect("a", 4, 6, 23, 25)
slab("o", 4, 6, 23, 25)
rect("b", 24, 12, 29, 19)
rect("o", 24, 8, 29, 10)
# the cryo hall: the way round below the gallery, the floor over the canals, the pit, the island with the capsule
rect("h", 30, 6, 65, 41)
ring("g", 30, 6, 65, 41, 4)
rect("k", 34, 10, 61, 37)
ring("r", 34, 10, 61, 37, 3)
rect("p", 37, 13, 58, 34)
rect("k", 46, 13, 49, 19)  # pipes to walk on
rect("k", 46, 28, 49, 34)
rect("k", 52, 22, 58, 24)
rect("k", 40, 16, 41, 31)
rect("k", 37, 30, 40, 31)
rect("k", 54, 16, 55, 31)
rect("k", 41, 16, 46, 17)
rect("k", 49, 30, 54, 31)
rect("k", 44, 20, 51, 27)
slab("i", 44, 20, 51, 27)
slab("*", 51, 23, 51, 24)
rect("=", 37, 22, 43, 24)
for grid in (low, up):
    rect("C", 47, 23, 48, 24, grid)
slab(" ", 47, 23, 48, 24)
# the old lift: a tunnel under the west side, one gap in the gallery over it
rect("k", 30, 26, 33, 28)
slab("r", 30, 26, 33, 28)
rect("t", 15, 26, 29, 28)
rect("l", 12, 26, 14, 28)
# the laboratories: four rooms in a circle
rect("b", 56, 42, 58, 45)
rect("D", 56, 43, 58, 43)
for x0, x1 in ((30, 47), (49, 65)):
    for z0, z1 in ((46, 56), (58, 69)):
        rect("c", x0, z0, x1, z1)
rect("c", 48, 49, 48, 52)
rect("c", 48, 62, 48, 65)
rect("c", 36, 57, 39, 57)
rect("c", 58, 57, 61, 57)
for x, z in ((38, 50), (55, 50), (35, 63), (42, 63), (55, 63), (60, 65)):
    rect("K", x, z, x + 1, z + 1)
# the machines
rect("b", 24, 50, 29, 53)
rect("U", 26, 50, 26, 53)
rect("v", 4, 36, 23, 63)
ring("V", 4, 36, 23, 63, 3)
rect("1", 12, 39, 14, 46)
rect("^", 7, 57, 8, 58)
for x, z in ((9, 50), (16, 50), (16, 56)):
    rect("K", x, z, x + 1, z + 1)
rect("o", 24, 38, 29, 40)
# the switch of the bridge
rect("n", 66, 32, 66, 32)
rect("X", 67, 32, 67, 32)
rect("{", 66, 28, 66, 29)
rect("m", 67, 27, 71, 30)
# the red door and the last hall
rect("b", 66, 22, 75, 25)
rect("R", 70, 22, 70, 25)
rect("y", 76, 6, 105, 51)
ring("Y", 76, 6, 105, 51, 4)
rect("2", 94, 41, 101, 43)
rect("3", 80, 41, 87, 43)
rect("^", 97, 10, 98, 11)
for x, z in ((82, 11), (90, 46), (100, 25), (80, 35)):
    rect("C", x, z, x + 1, z + 1)
# the cold store under it, the hole into it, the tunnel to the canals
rect("s", 82, 14, 99, 37)
slab("y", 82, 14, 99, 37)
slab(" ", 87, 17, 92, 21)
for x0 in (62, 76):
    rect("k", x0, 14, x0 + 3, 16)
    slab("r", x0, 14, x0 + 3, 16)
rect("s", 80, 14, 81, 16)
slab("y", 80, 14, 81, 16)
rect("t", 66, 14, 75, 16)
# the gate between the galleries: it opens from this side
rect("o", 66, 36, 74, 38)
rect("G", 75, 36, 75, 38)
rect("n", 75, 42, 75, 42)
rect("Z", 74, 42, 74, 42)
# the switch of the cage and the cage
rect("n", 90, 5, 90, 5)
rect("L", 90, 4, 90, 4)
rect("E", 89, 52, 92, 52)
rect("b", 85, 53, 96, 62)
rect("e", 89, 58, 92, 60)
rect("O", 85, 53, 96, 62)
rect("e", 89, 58, 92, 60)
rect("j", 88, 53, 93, 53)
rect("J", 98, 54, 105, 61)
rect("J", 97, 57, 97, 58)
rect("]", 106, 24, 106, 26)
rect("m", 107, 22, 110, 28)

# ---------- the rest of the complex, by its own coordinates ----------
shift = 0
rect("5", 13, 44, 20, 46)  # up into the office of Vern, his door to the gallery
slab(" ", 13, 44, 20, 46)
rect("P", 26, 29, 26, 31)
rect("b", 4, 22, 72, 25)  # the way along the north
rect("D", 9, 26, 11, 26)
rect("D", 46, 26, 49, 26)
# the administration, the hospital: a front row on the way, a back row behind it
for x0, x1 in ((4, 11), (13, 20), (22, 29)):
    rect("q", x0, 13, x1, 20)
    rect("D", x0 + 3, 21, x0 + 4, 21)
rect("q", 4, 3, 14, 11)  # the guards
rect("q", 16, 3, 29, 11)  # the archive
for x, z in ((7, 12), (17, 12), (25, 12)):
    rect("D", x, z, x + 1, z)
rect("D", 15, 6, 15, 7)
for x in (18, 21, 24):  # its shelves
    rect("K", x, 5, x, 8)
for x0, x1 in ((32, 43), (45, 57), (59, 71)):
    rect("w", x0, 13, x1, 20)
    rect("D", x0 + 5, 21, x0 + 6, 21)
for x0, x1 in ((32, 43), (45, 53), (55, 62), (64, 71)):
    rect("w", x0, 3, x1, 11)
for x in (37, 48, 60, 67):
    rect("D", x, 12, x + 1, 12)
for x in (44, 54, 63):
    rect("D", x, 6, x, 7)
# the way along the south, four more laboratories, the stores
rect("b", 4, 92, 67, 94)
for x in (38, 57):
    rect("D", x, 91, x + 1, 91)
for x0, x1 in ((30, 38), (40, 47), (49, 56), (58, 65)):
    rect("c", x0, 96, x1, 105)
for x in (34, 43, 52):
    rect("D", x, 95, x + 1, 95)
rect("U", 61, 95, 62, 95)  # number 8
rect("D", 39, 100, 39, 101)
rect("D", 48, 100, 48, 101)
rect("q", 30, 107, 47, 115)
rect("q", 49, 107, 65, 115)
rect("D", 34, 106, 35, 106)
rect("D", 52, 106, 53, 106)
rect("D", 48, 110, 48, 111)
for x in (33, 37, 41):
    rect("K", x, 110, x, 113)
rect("[", 66, 99, 66, 101)  # behind whoever took the handle
rect("m", 67, 97, 71, 103)
# where people lived
rect("w", 4, 87, 12, 90)
rect("q", 14, 87, 28, 90)
rect("D", 13, 88, 13, 89)
rect("D", 8, 91, 9, 91)
rect("D", 20, 91, 21, 91)
rect("U", 18, 85, 19, 86)  # out of the machines
for z0, z1 in ((96, 105), (107, 115)):
    rect("q", 4, z0, 14, z1)
    rect("f", 16, z0, 28, z1)
for x in (8, 21):
    rect("D", x, 95, x + 1, 95)
    rect("D", x, 106, x + 1, 106)
rect("D", 15, 100, 15, 101)
# below: the way to the generator, the pumps, a store
rect("6", 68, 92, 75, 94)
rect("t", 76, 92, 88, 94)
rect("d", 89, 92, 89, 94)
rect("u", 90, 87, 107, 107)
rect("t", 76, 87, 87, 90)
rect("t", 80, 91, 81, 91)
rect("u", 76, 96, 87, 107)
rect("t", 81, 95, 82, 95)
rect("d", 88, 101, 89, 102)
for x, z in ((94, 90), (102, 90), (94, 102), (102, 102), (80, 100), (84, 104)):
    rect("K", x, z, x + 1, z + 1)

# how one comes in: out of the lift, along a dim way past what was left there, through the lock with the shower, into the reception
rect("λ", 24, 51, 27, 54)
rect("δ", 23, 52, 23, 53)
rect("κ", 10, 51, 22, 54)
rect("D", 9, 52, 9, 53)
rect("κ", 4, 48, 8, 54)
rect("D", 5, 47, 6, 47)
rect("#", 26, 33, 26, 40)  # nobody in the great hall sees who comes in: a door before it
rect("D", 26, 36, 26, 37)

# no room is a hall but the great one: walls through all storeys, ways without doors in them


def part(x0, z0, x1, z1, ways, above=()):
    """A wall; `ways`, `above`: the gaps in it below and on the slab, (x0, z0, x1, z1, letter)."""
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            low[z][x] = "#"
            up[z][x] = " "
    for a, b, c, d, letter in ways:
        rect(letter, a, b, c, d)
    for a, b, c, d, letter in above:  # over solid stone it is drawn on the lower map
        for z in range(b, d + 1):
            for x in range(a, c + 1):
                if low[z][x] == "#":
                    low[z][x] = letter
                else:  # one way over the other: the lower letter has the ceiling of the upper one
                    low[z][x], up[z][x] = "ψ", letter


part(14, 27, 14, 42, [(14, 29, 14, 30, "ω"), (14, 40, 14, 41, "ω")], [(14, 29, 14, 30, "Ω"), (14, 40, 14, 41, "Ω")])  # the reception and the office over it
part(4, 37, 13, 37, [(8, 37, 9, 37, "ω")], [(8, 37, 9, 37, "Ω")])
part(15, 32, 23, 32, [(19, 32, 20, 32, "ω")], [(19, 32, 20, 32, "Ω")])
part(4, 69, 23, 69, [(9, 69, 11, 69, "ω")], [(5, 69, 5, 69, "Ω"), (22, 69, 22, 69, "Ω")])  # the machines
part(4, 76, 23, 76, [(12, 76, 14, 76, "ω")], [(5, 76, 5, 76, "Ω"), (22, 76, 22, 76, "Ω")])
part(76, 34, 105, 34, [(78, 34, 78, 34, "ω"), (89, 34, 91, 34, "ω"), (103, 34, 103, 34, "ω")], [(77, 34, 78, 34, "Ω"), (103, 34, 104, 34, "Ω")])  # the last hall
part(76, 60, 105, 60, [(78, 60, 78, 60, "ω"), (89, 60, 91, 60, "ω"), (103, 60, 103, 60, "ω")], [(77, 60, 78, 60, "Ω"), (103, 60, 104, 60, "Ω")])
part(94, 35, 94, 59, [(94, 45, 94, 47, "ο")], [(94, 38, 94, 39, "ω"), (94, 52, 94, 54, "ω")])
part(90, 95, 107, 95, [(97, 95, 99, 95, "ο")])  # the pumps

# the stairs go up between walls, nobody looks at their bare sides
for box in ((11, 60, 11, 67), (15, 60, 15, 67), (80, 61, 87, 61), (80, 65, 87, 65), (94, 61, 101, 61), (94, 65, 101, 65), (13, 43, 20, 43)):
    part(*box, ())

# secrets: a store of the hospital, what the driver of the forklift kept for himself, behind the pumps
rect("S", 72, 16, 72, 17)
rect("m", 73, 14, 77, 19)
rect("Q", 66, 111, 66, 112)
rect("m", 67, 109, 72, 114)
rect("W", 98, 108, 99, 108)
rect("M", 96, 109, 101, 114)
# beside the machines, and beside the last hall
rect("Q", 24, 66, 24, 67)
rect("m", 25, 64, 28, 69)
rect("Q", 106, 66, 106, 67)
rect("m", 107, 64, 110, 69)

# "^" before a name: it stands on the slab; the last letter of an enemy: "v" comes out of the ceiling, "r" lies as if dead, "d" runs in from the next room, "c" a spider under the ceiling
things = [
    ["gun_shotgun", 9, 12], ["shells", 9, 14], ["shells", 9, 16], ["bullets", 11, 22], ["medkit", 5.5, 23.5],
    # the hall as one comes in: a few below, some look down from the gallery
    ["crawler", 40.5, 8, 180, "v"], ["shooter", 63.5, 30, 180], ["^shooter", 47.5, 7.5, 90], ["moth", 47, 15, 180], ["hunter", 60, 39.5, 180, "r"], ["shells", 31.5, 39.5], ["medkit", 64.5, 7.5], ["bullets", 31.5, 8],
    ["^key_red", 45.5, 21.5],
    # the laboratories
    ["crawler", 52, 55, 90, "v"], ["shooter", 63, 47.5, 180], ["hunter", 62, 67, -90, "d"], ["shooter", 51, 67.5, -90, "r"], ["crawler", 45, 60, 0, "c"], ["shooter", 32, 67.5, 0], ["shells", 64, 55], ["bullets", 50.5, 59.5], ["medkit", 46, 68], ["gun_rifle", 32, 48], ["bullets", 34, 48],
    # the machines
    ["hunter", 20, 58, 0, "d"], ["crawler", 10, 61, 0, "v"], ["^shooter", 13, 37.5, -90], ["^shooter", 5.5, 45, 0], ["crawler", 18, 45, 0, "v"], ["medkit", 22, 62], ["shells", 5.5, 61.5], ["^bullets", 5.5, 37.5], ["cells", 20, 37.5],
    # the gallery and the office
    ["^shooter", 48, 39.5, 180], ["^hunter", 60, 40, 180], ["^shooter", 64, 24, -90], ["^shells", 64.5, 40.5], ["^medkit", 31, 31], ["^armor", 6, 9], ["^cells", 8, 23], ["^medkit", 22.5, 23],
    # when the bridge is up
    ["crawler", 69, 28.5, 180], ["hunter", 69, 30, 180],
    # the canals: only for whoever wants to
    ["lurker", 56, 35.5, 90], ["crawler", 48, 11.5, 0], ["part", 45.5, 26], ["armor_big", 50, 21.5], ["cells", 35, 36], ["medkit", 35, 11.5],
    # the cold store
    ["crawler", 88, 35, 90, "v"], ["stalker", 97, 16, 180], ["grenades", 98, 36], ["gun_lance", 83.5, 36], ["cells", 85, 36],
    # the last hall
    ["checkpoint", 77.5, 23.5, 0], ["^shooter", 90, 7.5, -90], ["^shooter", 104, 20, 180], ["^shooter", 78, 44, 0], ["brute", 92, 28, 180], ["^hunter", 96, 28, 180], ["moth", 90, 19, 180], ["^crawler", 85, 30, 180], ["hunter", 84, 47, 0, "d"], ["shells", 77, 30], ["bullets", 104, 47], ["medkit", 104, 8], ["medkit", 77.5, 50],
    ["brute", 108.5, 25, 180], ["crawler", 108.5, 27, 180],
]

things = [[one[0], one[1], one[2] + DOWN, *one[3:]] for one in things] + [
    # papers and what opens the way
    ["plan", 27, 6], ["^journal", 6.5, 32], ["pass", 68, 6], ["handle", 63.5, 103], ["genset", 98.5, 97.5, "lab_power", 0],
    # the end: what goes up, and the table
    ["barrel", 86.6, 77.6], ["barrel", 87.3, 78.4], ["barrel", 86.4, 78.7], ["injection", 104.5, 79.0, -90], ["desk", 100.5, 75.6, 0], ["locker", 105.4, 82.4, "", 180],
    # their voices, each in another corner of the level: Vern at the entrance, Lin from the laboratories over the machines to where she lived, Jonas deeper every time
    ["recorder", 22.5, 27.5, "tape_27", 0], ["recorder", 42.5, 13.5, "jon_1", 0], ["recorder", 52.5, 67.5, "lin_2", 0], ["recorder", 4.5, 75.5, "tape_04", 90], ["recorder", 60.5, 107.5, "jon_2", 0],
    ["recorder", 104.5, 87.5, "jon_4", 0], ["recorder", 46.5, 96.5, "tape_32", 0], ["recorder", 33.5, 79.5, "tape_37", 0], ["recorder", 13.5, 96.5, "lin_6", 0],
    # what every level has: a bench where one comes in, terminals, a second place that is remembered, the heavy weapons
    ["bench", 6.4, 27.45, 0], ["terminal", 18.5, 27.5, "lab1", 0], ["terminal", 65.5, 104.4, "lab2", 270], ["checkpoint", 66.4, 93.5, 0], ["gun_launcher", 104.5, 105.0], ["gun_burner", 64.0, 110.0],
    # who worked here
    ["guard_sits", 4.4, 5.5, 90], ["guard_lies", 35, 23.5, 20], ["doctor_sits", 27.5, 13.4, 0], ["doctor_back", 8, 16, 40], ["medic_lies", 36, 7.5, 30], ["medic_sits", 45.4, 18.4, 90], ["doctor_face", 68.8, 7.4, 60], ["worker_sits", 24.5, 96.4, 0],
    ["worker_lies", 9, 111, 70], ["foreman_sits", 28.6, 111, "note:note_supper", -90], ["welder_lies", 84, 98.5, 20], ["hazmat_lies", 82, 93, 80], ["hazmat_sits", 36.8, 96.4, 0], ["doctor_back", 53, 101, 120],
    # whoever did this had time: on the walls of their own rooms, in the wards, on the ways they fled along
    ["guard_nailed", 10.0, 3.18, 0], ["medic_nailed", 67.0, 3.18, 0], ["medic_headless", 62.5, 17.0, 60], ["medic_limbless", 36.0, 17.0, -20], ["guard_headless", 69.0, 23.6, 90], ["guard_limbless", 56.0, 93.4, 80],
    ["foreman_headless", 93.0, 97.0, -60], ["foreman_limbless", 21.0, 110.5, 30],
    # who walks here now
    ["crawler", 10, 8, 90, "c"], ["shooter", 24.5, 17, 90, "r"], ["crawler", 20, 10, 90, "d"], ["shooter", 60, 23.5, 180], ["hunter", 39, 17, 90, "r"], ["crawler", 50, 6, 90, "v"], ["lurker", 58, 7, 90], ["crawler", 65, 17, 90, "c"], ["moth", 52, 23.5, 180],
    ["shooter", 45, 93, 180, "r"], ["crawler", 34, 98, -90, "d"], ["hunter", 44, 103, -90], ["shooter", 53, 103, -90], ["burster", 40, 109, 0], ["crawler", 60, 112, 180, "c"], ["crawler", 69, 99, 180, "d"], ["hunter", 69, 101, 180, "d"],
    ["crawler", 24, 89, 90, "c"], ["hunter", 22, 103, -90, "r"], ["shooter", 8, 103, -90], ["burster", 22, 113, -90], ["crawler", 11, 113, -90, "v"],
    ["crawler", 84, 89, 90, "v"], ["lurker", 80, 105, -90],
    # who comes on the harder skills, and who waits
    ["crawler", 24, 23.5, 180, "23v"], ["hunter", 34, 23.5, 180, "3"], ["shooter", 10, 18.5, -90, "23"], ["burster", 57, 9.5, 90, "a"], ["crawler", 48, 17, 90, "a"], ["hunter", 60, 101.5, 180, "3d"], ["shooter", 32, 114, -90, "23"], ["lurker", 96, 104, 180, "23"], ["moth", 60, 93, 180, "23"], ["crawler", 104, 90, 180, "23v"],
    # the administration
    ["locker", 5.5, 3.5, "shells", 0], ["locker", 6.5, 3.5, 0], ["desk", 13.0, 3.5, 0], ["console", 4.5, 8.8, 90], ["shelf", 17.4, 3.5, 0], ["shelf", 27.6, 3.5, 0], ["desk", 29.5, 8.4, 270], ["overturned", 27.6, 10.4, 100],
    ["desk", 4.5, 17.4, 90], ["shelf", 11.5, 17.6, 270], ["locker", 11.5, 15.2, 270], ["desk", 13.5, 16.6, 90], ["shelf", 20.5, 15.6, 270], ["overturned", 18.2, 17.0, 20], ["desk", 29.5, 17.4, 270], ["locker", 22.5, 15.4, "bullets", 90], ["loudspeaker", 43.4, 22.4, 0], ["vendor", 29.0, 22.5, 0], ["extinguisher", 54.0, 22.2, 0],
    # the hospital
    ["bed", 33.2, 19.6, 180], ["bed", 41.0, 19.6, 180], ["bed", 43.2, 19.6, 180], ["gurney", 40.6, 15.8, 70], ["bed", 47.6, 19.6, 180], ["bed", 54.0, 19.6, 180], ["bed", 56.6, 19.6, 180], ["med", 53.6, 13.5, 0], ["jars", 57.5, 16.4, 270], ["bottle", 45.5, 14.6, 90],
    ["bed", 60.2, 19.6, 180], ["bed", 68.0, 19.6, 180], ["bed", 70.4, 19.6, 180], ["bottle", 59.5, 14.8, 90], ["scanner", 35.0, 3.9, 0], ["gurney", 40.4, 8.0, 20], ["jars", 32.5, 8.4, 90], ["bed", 46.4, 4.4, 0], ["bed", 48.8, 4.4, 0], ["tank", 45.6, 11.2], ["tank", 53.2, 11.2],
    ["body_bag", 56.4, 4.2, 10], ["body_bag", 60.4, 4.4, -5], ["body_bag", 56.2, 10.6, 80], ["cocoon", 62.2, 4.8], ["locker", 71.5, 5.6, "medkit", 270], ["desk", 64.9, 3.5, 0], ["bottle", 71.5, 9.6, 270],
    # the four laboratories in the south
    ["desk", 31.6, 96.5, 0], ["rack", 30.5, 99.0, 90], ["rack", 30.5, 100.0, 90], ["jars", 30.5, 103.4, 90], ["tank", 38.2, 105.2], ["console", 41.0, 96.5, 0], ["tank", 40.6, 105.4], ["tank", 43.0, 105.0], ["tank", 45.0, 105.0], ["tank", 47.4, 105.4], ["gurney", 42.0, 102.2, 80],
    ["scanner", 56.1, 98.4, 270], ["gurney", 54.6, 103.6, 5], ["jars", 50.2, 96.5, 0], ["rack", 58.5, 98.0, 90], ["rack", 58.5, 99.0, 90], ["console", 61.0, 105.5, 180], ["tank", 64.8, 96.9], ["tank", 58.8, 105.2], ["loudspeaker", 46.4, 92.4, 0],
    ["tank_empty", 62.1, 100.6, 180],  # number 9
    # the stores
    ["pallet", 44.4, 108.2, 0], ["pallet", 46.8, 114.6, 0], ["box", 31.0, 115.2, "bullets"], ["stacks", 30.5, 110.4, 90], ["forklift", 58.0, 110.6, 0], ["pallet", 58.0, 113.0, 0], ["pallet", 60.8, 108.2, 0], ["pallet", 49.6, 115.4, 0], ["reel", 55.0, 114.9, 0], ["box", 65.2, 107.8, "shells"], ["barrel", 50.0, 112.6],
    # where people lived
    ["locker", 6.6, 87.5, 0], ["locker", 7.6, 87.5, "armor", 0], ["bed", 5.4, 90.2, 90], ["locker", 23.4, 87.5, 0], ["locker", 24.4, 87.5, "shells", 0], ["vendor", 27.4, 87.5, 0], ["bed", 5.4, 99.8, 90], ["bed", 5.4, 102.2, 90], ["bed", 5.4, 104.8, 90], ["locker", 10.8, 96.5, 0], ["locker", 11.8, 96.5, 0],
    ["overturned", 19.4, 101.4, 30], ["overturned", 25.4, 102.6, 100], ["vendor", 28.5, 99.0, 270], ["vendor", 28.5, 100.4, 270], ["bed", 5.4, 109.0, 90], ["bed", 5.4, 111.6, 90], ["locker", 14.5, 109.4, 270], ["locker", 14.5, 110.4, "cells", 270], ["overturned", 25.0, 109.4, 70], ["vendor", 16.5, 111.0, 90], ["stacks", 19.0, 115.5, 180], ["loudspeaker", 24.6, 92.4, 0],
    # below
    ["pump", 106.6, 91.4, 270], ["pump", 106.6, 99.0, 270], ["pump", 98.4, 88.2, 0], ["reel", 91.2, 106.6, 0], ["pallet", 77.0, 99.4, 0], ["pallet", 77.0, 103.6, 0], ["box", 87.0, 97.2, "cells"], ["barrel", 78.8, 96.8], ["generator", 104.6, 105.0, 0],
    # the old part: the entrance, the four laboratories, the machines, the last hall
    ["desk", 4.5, 33.0, 90], ["desk", 4.5, 39.6, 90], ["med", 4.5, 42.4, 90], ["ammo", 23.5, 31.6, 270], ["loudspeaker", 23.4, 41.6, 270], ["overturned", 17.0, 33.4, 60], ["vendor", 17.0, 27.5, 0],
    ["desk", 34.0, 67.5, 0], ["desk", 43.0, 67.5, 0], ["jars", 30.5, 69.0, 90], ["gurney", 43.6, 74.6, 30], ["tank", 30.9, 77.2], ["tank", 47.2, 77.2], ["scanner", 65.1, 74.4, 270], ["jars", 51.0, 67.5, 0], ["gurney", 60.6, 71.0, 75], ["tank", 49.8, 77.2], ["loudspeaker", 47.4, 68.6, 270],
    ["console", 30.5, 82.0, 90], ["console", 30.5, 83.2, 90], ["tank", 30.6, 90.4], ["tank", 35.0, 90.0], ["tank", 46.8, 90.0], ["bed", 51.4, 80.4, 0], ["bed", 53.8, 80.4, 0], ["rack", 65.5, 81.4, 270], ["rack", 65.5, 82.4, 270], ["med", 49.5, 88.8, 90], ["cocoon", 64.8, 89.8],
    ["rack", 4.5, 66.0, 90], ["rack", 4.5, 67.0, 90], ["rack", 4.5, 68.0, 90], ["generator", 20.4, 68.6, 0], ["generator", 11.6, 75.4, 0], ["console", 23.5, 65.0, 270], ["console", 76.5, 40.0, 90], ["rack", 105.5, 58.0, 270], ["rack", 105.5, 59.0, 270], ["rack", 105.5, 57.0, 270], ["generator", 102.6, 66.0, 0], ["ammo", 76.5, 53.0, 90], ["med", 105.5, 41.4, 270],
    # behind the secret doors
    ["armor", 77.0, 15.0], ["medkit", 77.0, 17.0], ["grenades", 75.4, 19.0], ["stacks", 75.0, 14.5, 0], ["part", 71.6, 113.6], ["fuel", 71.6, 110.0], ["bullets", 68.6, 114.0], ["bones", 69.6, 111.6], ["cells", 97.0, 113.6], ["grenades", 100.4, 113.6], ["armor", 98.6, 113.8],
    ["stacks", 26.6, 64.5, 0], ["armor", 28.2, 65.6], ["cells", 28.2, 67.2], ["grenades", 27.4, 69.0], ["guard_sits", 25.6, 69.4, 180], ["stacks", 109.0, 64.5, 0], ["armor_big", 110.0, 66.6], ["medkit", 109.8, 68.4], ["shells", 108.4, 69.2], ["part", 107.8, 65.2],
    # the canteens: tables in rows, chairs as they were left
    *[["table", x, z, turn] for x, z, turn in ((19.2, 98.6, 90), (22.4, 98.8, 90), (25.6, 98.6, 90), (25.4, 104.4, 0), (19.2, 113.2, 90), (24.6, 112.6, 90), (26.2, 108.7, 0))],
    *[["chair", x, z, turn] for x, z, turn in ((18.3, 98.3, 95), (20.1, 98.9, 265), (21.4, 98.5, 80), (23.4, 99.1, 275), (24.6, 98.4, 90), (26.7, 99.0, 250), (25.0, 103.5, 5), (18.2, 113.4, 100), (20.2, 112.8, 270), (23.6, 112.3, 85), (25.7, 113.0, 300), (25.8, 107.8, 10))],
    # the way in: nobody is alive here
    ["gurney", 20.6, 51.7, 4], ["gurney", 14.4, 51.75, 356], ["bodycart", 17.2, 54.35, 2], ["overturned", 12.0, 54.1, 12], ["chair", 13.4, 53.6, 130], ["doctor_face", 18.4, 52.9, "note:note_lift", 75], ["guard_sits", 10.45, 54.3, "scrap", 90], ["loudspeaker", 11.2, 51.35, 0], ["extinguisher", 22.2, 51.2, 0], ["shells", 12.4, 52.4],
    ["decon", 4.75, 51.2, 90], ["basin", 7.3, 54.55, 180], ["locker", 8.65, 50.2, "medkit_small", 270], ["locker", 8.65, 49.4, 270], ["body_bag", 5.0, 53.9, 10],
    # chairs before the desks
    ["chair", 5.5, 17.5, 260], ["chair", 14.6, 16.4, 280], ["chair", 28.4, 17.6, 80], ["chair", 13.1, 4.6, 170], ["chair", 28.4, 8.2, 100], ["chair", 5.6, 33.2, 250], ["chair", 5.6, 39.4, 280], ["chair", 31.5, 97.7, 200],
    # the cryo hall: what kept the capsule cold
    ["console", 38.5, 62.5, 180], ["bottle", 40.0, 62.5, 180], ["bottle", 40.9, 62.5, 180], ["rack", 43.4, 62.5, 180], ["rack", 44.4, 62.5, 180], ["bottle", 30.5, 54.0, 90], ["bottle", 30.5, 54.9, 90], ["console", 30.5, 56.6, 90],
    ["rack", 56.0, 27.5, 0], ["rack", 57.0, 27.5, 0], ["console", 58.6, 27.5, 0], ["bottle", 60.0, 27.5, 0], ["bottle", 65.5, 32.6, 270], ["bottle", 65.5, 33.5, 270], ["console", 38.0, 27.5, 0], ["pallet", 64.4, 61.0, 0],
    # what they left
    ["medkit", 34, 14.5], ["medkit", 41, 14.5], ["medkit", 58, 4.5], ["shells", 6, 9], ["bullets", 12, 4.5], ["shells", 18.5, 18.5], ["cells", 47, 4.5], ["bullets", 70, 19], ["armor", 13, 9.5], ["shells", 50.5, 104], ["bullets", 31.5, 97.5],
    ["shells", 45.5, 114], ["cells", 63, 114], ["medkit", 26.5, 114], ["bullets", 5.5, 97.5], ["shells", 5.5, 114], ["medkit", 5.5, 88], ["grenades", 63, 108.5], ["shells", 77.5, 88], ["bullets", 77.5, 106], ["medkit", 106, 106], ["shells", 106, 88.5],
]

# every room is filled up with what belongs there; before and after a room (walls, middle), see furnish.py
f = Furnish(low, up, legend, things)
CAPS, MACHINES, STORE = ["tank", "tank", "tank"], ["rack", "rack", "console"], ["stacks", "stacks"]
# the reception and the offices
f.walls((4, 27, 13, 36), [["sofa"], ["shelf", "shelf"], ["locker", "locker:shells", "locker"], ["desk"]])
f.middle((4, 27, 13, 36), ["lounge", "work"])
f.walls((15, 27, 23, 31), [["terminal:pc_doors"], ["shelf"]])
f.walls((4, 38, 13, 46), [["locker", "locker"], ["sofa"], ["basin"]])
f.middle((4, 38, 13, 46), ["ward", "meal"])
f.walls((15, 33, 23, 46), [["shelf", "shelf"], ["desk"], ["fridge"]])
f.middle((15, 33, 23, 46), ["barricade", "cover", "carts"])
for (x0, x1), what in zip(((4, 11), (13, 20), (22, 29)), (["board:board_shift"], ["sofa"], ["terminal:pc_mail"])):
    f.walls((x0, 13, x1, 20), [what, ["shelf"], ["locker"], ["desk"]])
f.walls((4, 3, 14, 11), [["sofa"], ["locker", "locker:bullets", "locker"], ["shelf"], ["desk"]])
f.middle((4, 3, 14, 11), ["meal", "work"])
f.walls((16, 3, 29, 11), [["shelf", "shelf"], ["shelf"], ["desk"], ["shelf"]])
# the office of Vern over the reception
f.walls((4, 27, 13, 36), [["board:board_root"], ["desk", "terminal:pc_samples"], ["shelf", "shelf"], ["sofa"]], slab=True)
f.middle((4, 27, 13, 36), ["work", "lounge"], slab=True)
f.walls((15, 27, 23, 31), [["shelf", "shelf"], ["locker", "locker"]], slab=True)
f.walls((4, 38, 13, 46), [["microscope", "microscope"], ["fumehood"], ["fridge:medkit_small", "fridge"]], slab=True)
f.middle((4, 38, 13, 46), ["arm", "work"], slab=True)
f.walls((15, 33, 23, 43), [["tank", "tank"], ["jars", "jars"], ["desk"]], slab=True)
f.middle((15, 33, 23, 43), ["capsules", "cover"], slab=True)
# the hospital
for (x0, x1), what in zip(((32, 43), (45, 57), (59, 71)), ("ward", "carts", "ward")):
    f.walls((x0, 13, x1, 20), [["basin"], ["fridge:medkit_small"], ["bottle", "jars"], ["locker", "locker"], ["bed"]])
    f.middle((x0, 13, x1, 20), [what])
for (x0, x1), what in zip(((32, 43), (45, 53), (55, 62), (64, 71)), ("op", "arm", "morgue", "surgery")):
    f.walls((x0, 3, x1, 11), [["basin"], ["fridge", "bottle"], ["microscope"], ["console"], ["locker", "locker"]])
    f.middle((x0, 3, x1, 11), [what])
# the ways along the north and the south
f.walls((4, 22, 72, 25), [["bottle", "gastap"], ["locker", "locker"], ["vendor"], ["sofa"], ["gurney"], ["basin"], ["gurney"], ["stacks"], ["board:board_shift"]])
f.walls((4, 92, 67, 94), [["bottle", "gastap"], ["locker", "locker"], ["pallet"], ["stacks"], ["gurney"], ["box"], ["vendor"], ["sofa"]])
# the cryo hall: capsules along the walls, what fell down and was left round the pit
f.walls((30, 27, 65, 62), [["decon"], CAPS, CAPS, CAPS, ["terminal:pc_doors"], ["gastap", "bottle", "bottle"], MACHINES, ["stacks", "stacks"], ["generator"], ["locker", "locker"], ["fumehood"]])
f.middle((30, 27, 65, 30), ["barricade", "carts"], way=0.8)
f.middle((30, 59, 65, 62), ["morgue", "power"], way=0.8)
f.middle((30, 31, 33, 58), ["cover"], way=0.8)
f.middle((62, 31, 65, 58), ["carts"], way=0.8)
for box, what in (((34, 31, 61, 33), ("work", "carts")), ((34, 56, 61, 58), ("arm", "work", "cover")), ((34, 34, 36, 55), ("ward",)), ((59, 34, 61, 55), ("ward",))):
    f.middle(box, what, slab=True, way=0.75)
f.middle((34, 31, 61, 58), ["reels", "stores2", "stores"], way=0.8)  # below, on the pipes
# the laboratories, each for its own work: what they looked at, what they kept in cages, what they grew, what they cut
f.walls((30, 67, 47, 77), [["decon"], ["board:board_fear"], ["microscope", "microscope"], ["centrifuge", "centrifuge"], ["fumehood", "fumehood"], ["fridge:cells", "fridge"], ["jars", "jars"], ["terminal:pc_samples"], MACHINES])
f.middle((30, 67, 47, 77), ["work", "capsules3", "arm", "work"])
f.walls((49, 67, 65, 77), [["terminal:pc_feeding"], ["basin"], ["pen", "pen"], ["fridge", "fridge:medkit_small"], ["stacks", "stacks"], ["gastap", "bottle"], ["centrifuge"], ["locker", "locker"]])
f.middle((49, 67, 65, 77), ["pens3", "pens", "work", "carts"])
f.walls((30, 79, 47, 90), [["tank", "tank_live", "tank"], CAPS, MACHINES, ["fumehood"], ["jars", "jars"], ["board:board_root"], ["desk"], ["bottle", "gastap"]])
f.middle((30, 79, 47, 90), ["capsules3", "arm", "capsules", "work"])
f.walls((49, 79, 65, 90), [["decon"], ["basin", "basin"], ["fridge:shells", "fridge"], ["microscope"], ["locker", "locker"], ["fumehood"], ["terminal:pc_samples"], ["stacks"]])
f.middle((49, 79, 65, 90), ["op", "arm", "morgue", "surgery"])
for (x0, x1), row, mid in (((30, 38), [["centrifuge", "centrifuge"], ["fridge:medkit_small"], ["fumehood"], ["board:board_fear"], ["stacks"]], "work"), ((40, 47), [["tank_live"], ["fridge"], ["microscope"], ["terminal:pc_samples"], ["rack", "rack"]], "capsules"),
                           ((49, 56), [["fumehood"], ["centrifuge"], ["fridge:bullets"], ["basin"], ["pen"]], "pens"), ((58, 65), [["microscope"], ["fridge"], ["board:board_root"], ["jars", "bottle"]], "escape")):
    f.walls((x0, 96, x1, 105), row)
    f.middle((x0, 96, x1, 105), [mid])
# the machines
f.walls((4, 57, 23, 68), [["generator", "generator"], MACHINES, ["pump"], ["bottle", "gastap", "bottle"], ["stacks", "stacks"]])
f.middle((4, 57, 23, 68), ["power", "reels", "arm"])
f.walls((4, 70, 23, 75), [MACHINES, ["stacks"], ["sofa"]])
f.middle((4, 70, 23, 75), ["cover"])
f.walls((4, 77, 23, 84), [MACHINES, ["reel"], ["generator"], STORE])
f.middle((4, 77, 23, 84), ["stores", "stores2", "power"])
# where people lived
f.walls((4, 87, 12, 90), [["bed"], ["basin"]])
f.walls((14, 87, 28, 90), [["bed"], ["bed"], ["sofa"], ["terminal:pc_mail"], ["basin"]])
for z0, z1 in ((96, 105), (107, 115)):
    f.walls((4, z0, 14, z1), [["bed"], ["bed"], ["basin", "basin"], ["locker", "locker"], ["sofa"], ["desk"]])
    f.middle((4, z0, 14, z1), ["meal"])
    f.walls((16, z0, 28, z1), [["stove", "fridge:medkit_small"], ["stove"], ["sofa"], ["basin"], ["vendor"], ["box"], ["stacks"]])
    f.middle((16, z0, 28, z1), ["lounge"], way=0.8)
# the stores
f.walls((30, 107, 47, 115), [STORE, STORE, STORE, ["pallet", "pallet"], ["box", "box"], ["reel"]])
f.middle((30, 107, 47, 115), ["stores"])
f.walls((49, 107, 65, 115), [STORE, STORE, ["pen", "pen"], ["pallet", "box"], ["barrel", "barrel"], STORE])
f.middle((49, 107, 65, 115), ["pens", "stores2"])
# the last hall: the way round the stairs, the two floors over the cold store, the room before the lift
f.walls((76, 27, 105, 33), [["decon"], MACHINES, ["generator", "generator"], ["bottle", "gastap"], STORE, ["terminal:pc_feeding"]])
f.middle((76, 27, 105, 33), ["stores", "pens3", "power", "stores2"])
f.walls((76, 35, 93, 59), [CAPS, ["pump"], ["fumehood", "fumehood"], ["locker:cells", "locker"]])
f.middle((76, 35, 81, 59), ["cover", "stores2"])
f.middle((82, 35, 93, 58), ["capsules3", "arm", "pens", "capsules3"], slab=True)
f.walls((95, 35, 105, 59), [["tank", "tank_live", "tank"], STORE, ["fridge", "fridge"]])
f.middle((100, 35, 105, 59), ["carts", "cover"])
f.middle((95, 35, 99, 58), ["capsules", "carts"], slab=True)
f.walls((76, 61, 105, 72), [CAPS, MACHINES, ["sofa"], ["reel"], ["bottle", "bottle"], STORE])
f.middle((76, 61, 105, 72), ["capsules3", "stores", "arm", "barricade"])
f.walls((82, 35, 93, 58), [CAPS, ["fridge:cells", "fridge", "fridge"], ["bottle", "gastap"], STORE])  # the cold store itself: where they lay
f.middle((82, 35, 93, 58), ["morgue", "carts", "op", "carts"])
f.walls((95, 35, 99, 58), [["fridge", "fridge"], ["rack", "rack"]])
f.middle((95, 35, 99, 58), ["morgue", "carts"])
# the generator, the pumps, before the cage
f.walls((90, 87, 107, 94), [MACHINES, STORE, ["gastap", "bottle"], ["sofa"]])
f.middle((90, 87, 107, 94), ["stores", "reels"])
f.walls((90, 96, 107, 107), [["generator"], STORE, ["reel"], ["locker", "locker"]])
f.middle((90, 96, 107, 107), ["power", "stores2"])
f.walls((76, 96, 87, 107), [["pump"], ["generator"], STORE, ["bottle", "bottle"]])
f.middle((76, 96, 87, 107), ["reels", "stores2"])
f.walls((85, 74, 96, 83), [["decon"], ["locker", "locker:medkit"], ["stacks"]])

DEAD = ("soldier_", "doctor_", "worker_", "foreman_", "guard_", "medic_", "hazmat_", "welder_", "body_")


def height(x, z):
    return legend[low[int(z)][int(x)]].get("floor", 0)


props = []
for one in things:  # a pool under each of the dead
    if one[0].startswith(DEAD) and one[0] != "body_bag":
        far, turn = 0.55 if one[0].endswith(("_sits", "_nailed")) else 0.0, radians(one[-1])
        px, pz = round(one[1] + sin(turn) * far, 2), round(one[2] + cos(turn) * far, 2)
        props.append(stain(POOL, px, height(px, pz), pz, 2.3 if one[0].endswith(("less", "_nailed")) else 1.7, turn=round(one[1] * 77) % 360))
props += [
    # how they were dragged, and where somebody still ran
    *trail((62.5, 18.0), (64.6, 20.6), (65.0, 23.6), (68.0, 23.6)), *trail((36.4, 17.6), (38.0, 20.4), (38.2, 23.0)), *trail((8.4, 9.6), (9.6, 5.4)), *trail((48.0, 93.2), (55.0, 93.4)), *trail((21.6, 106.8), (21.4, 109.6)), *trail((93.6, 100.6), (93.2, 98.0), y=-4),
    stain(SPLAT, 40.2, 0, 8.0, 1.2), stain(SPLAT2, 12.0, 0, 6.4, 1.0), stain(SPLAT3, 33.6, 0, 93.4, 1.1), stain(SPLAT, 43.0, 0, 102.0, 1.2), stain(SPLAT2, 25.0, 0, 103.4, 1.0), stain(SPLAT3, 60.4, 0, 71.4, 1.1),
    # bare feet from the capsule of number 9 out of the laboratory
    *[stain(BARE, round(62.0 + (i % 2) * 0.12, 2), 0, round(99.6 - i * 0.9, 2), 0.75, turn=0) for i in range(7)], *[stain(BARE, round(61.0 - i * 0.95, 2), 0, round(93.2 + (i % 2) * 0.12, 2), 0.75, turn=90) for i in range(4)],
    # the way in: somebody was pulled towards the lift and did not get there
    *trail((8.0, 52.6), (12.0, 52.8), (15.0, 52.4), (18.0, 52.9)), stain(SPLAT, 20.2, 0, 53.4, 1.2), stain(SPLAT2, 7.0, 0, 50.0, 1.0),
    # cables that came down
    *torn([13.0, 2.95, 52.0], [13.2, 1.7, 52.3]),
    *torn([20.0, 3.85, 23.4], [20.2, 2.3, 23.6]), *torn([58.0, 3.85, 23.6], [58.2, 2.4, 23.4]), *torn([30.0, 3.85, 93.2], [30.2, 2.2, 93.4]), cable([33.0, 5.1, 80.0], [44.0, 5.1, 86.0], 0.9), cable([51.0, 5.1, 70.0], [63.0, 5.1, 75.0], 0.9),
]

data = {"title": "Сектор Ноль: лаборатории", "music": "lab", "start": [26, 53, 180], "par": 1500, "lamp_gap": 8, "railed": True,
        "lights": [{"at": [26.0, 3.1, 53.0], "color": "a29cff", "power": 3.4, "reach": 7, "halo": 1.6}, {"at": [19.0, 2.7, 53.0], "color": "a8c8ff", "power": 3.0, "reach": 8, "halo": 1.4, "fx": "flicker", "shadow": True},
                   {"at": [12.0, 2.7, 53.0], "color": "ff1c08", "power": 3.6, "reach": 7, "halo": 1.4, "fx": "pulse"}, {"at": [6.4, 2.7, 51.4], "color": "20e0b8", "power": 3.4, "reach": 8, "halo": 1.4},
                   # one lamp over the foot of each stairs: the way up is seen from the room
                   *({"at": at, "color": "ffd9a0", "power": 4.0, "reach": 9, "halo": 1.4} for at in ([13.5, 3.6, 66.0], [86.0, 3.6, 63.5], [96.0, 3.6, 63.5], [19.0, 3.6, 45.5]))],
        "after": ["Приказ один: погасить ядро. Шахта к нему", "начинается наверху, на другом краю плато."], "props": props, "legend": legend,
        "rows": ["".join(r) for r in low], "upper": ["".join(r) for r in up], "things": things}
f.once()
f.clear(data)
missing = {c for r in low + up for c in r} - set(legend) - {" "}
assert not missing, missing
out = Path(__file__).resolve().parent.parent / "data/levels/lab.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
one = sum(c != "#" and "solid" not in legend[c] for r in low for c in r)
two = sum(c != " " for r in up for c in r)
print(f"lab: floor {one + two} m2, of it on the upper slabs {two}")
