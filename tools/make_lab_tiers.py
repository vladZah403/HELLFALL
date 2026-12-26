"""Builds data/levels/lab_tiers.json, the grey draft of the laboratories on three tiers: python tools/make_lab_tiers.py

Not in the game yet: --ground=res://data/levels/lab_tiers.json plays it. The canals lie at -4, the way at 0, the
galleries at +4. A cell has one slab at most, so where a tunnel runs below, the gallery over it has a gap to jump.
"""
import json
from pathlib import Path

W, H = 112, 76
low = [["#"] * W for _ in range(H)]
up = [[" "] * W for _ in range(H)]


def rect(letter, x0, z0, x1, z1, grid=low):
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
    return {"stairs": {"dir": way, "from": a, "to": b}, "ceil": ce, "light": [0.8, 0.9, 1.0], "wall": "wall_lab", "riser": "riser", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"}


DAY, DIM, DARK, WARM = [0.75, 0.88, 0.96], [0.5, 0.62, 0.7], [0.2, 0.3, 0.42], [1.0, 0.85, 0.6]
legend = {
    "#": {"solid": True},
    "C": {"solid": True, "wall": "wall_cryo"},  # the capsule
    "K": {"solid": True, "wall": "wall_rack"},
    "a": flat(0, 7.4, DAY),  # the reception, the office of Vern over it
    "o": flat(4, 7.4, WARM, "wall_metal", "floor_lift"),
    "b": flat(0, 4.4, DAY),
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
    "U": door(0, "wall_door_blue", key="blue"),
    "R": door(0, "wall_door_red", key="red"),
    "G": door(4, "wall_door", trap="gallery", shown=True, wait=1e9),
    "E": door(0, "wall_door", trap="lift", shown=True, wait=1e9),
    "[": {**door(0, "wall_lab", trap="key_blue", wait=1e9)},
    "{": {**door(0, "wall_lab", trap="bridge", wait=1e9)},
    "]": {**door(0, "wall_lab_dark", trap="lift", wait=1e9)},
    "m": flat(0, 2.8, [0.7, 0.3, 0.26], "wall_pipes", "floor_grate"),
    "c": flat(0, 5.2, DAY, over="ceil_lab_lamp"),  # the laboratories
    "v": flat(0, 9, DIM, "wall_lab_dark", "floor_grate"),  # the machines
    "V": flat(4, 9, DAY, "wall_lab_dark", "floor_grate", riser="wall_hazard"),
    "^": flat(0, 9, [1.2, 0.9, 0.5], "wall_lab_dark", "floor_pad", throw=14.4),
    "n": flat(4, 7, [1.2, 1.1, 0.9], "wall_hazard", "floor_lift"),  # before a switch
    "y": flat(0, 10, DAY, "wall_lab_dark"),  # the last hall
    "Y": flat(4, 10, DAY, "wall_lab_dark", "floor_grate", riser="wall_hazard"),
    "s": flat(-4, 10, DARK, "wall_cryo", "floor_tile", riser="wall_lab_dark"),  # the cold store under it
    "1": steps("z-", 9), "2": steps("x+", 10), "3": steps("x-", 10),
    "e": {**flat(0, 3.4, [0.7, 1.4, 0.95], "wall_lab_dark", "exit_pad"), "exit": True, "fx": "pulse"},
    "X": {"solid": True, "wall": "wall_switch", "switch": {"id": "bridge", "say": "МОСТ ПОДНЯТ"}},
    "L": {"solid": True, "wall": "wall_switch", "switch": {"id": "lift", "say": "КЛЕТЬ ОТКРЫТА НА ТОМ КОНЦЕ"}},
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
rect("[", 66, 60, 66, 62)  # behind whoever took the card
rect("m", 67, 58, 71, 64)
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
rect("]", 106, 24, 106, 26)
rect("m", 107, 22, 110, 28)

# "^" before a name: it stands on the slab
things = [
    ["gun_shotgun", 9, 12], ["shells", 9, 14], ["shells", 9, 16], ["bullets", 14, 22], ["medkit", 5.5, 23.5],
    # the hall as one comes in: a few below, some look down from the gallery
    ["crawler", 40.5, 8, 180], ["shooter", 63.5, 30, 180], ["^shooter", 47.5, 7.5, 90], ["moth", 47, 15, 180], ["hunter", 60, 39.5, 180], ["shells", 31.5, 39.5], ["medkit", 64.5, 7.5], ["bullets", 31.5, 8],
    ["^key_red", 45.5, 21.5],
    # the laboratories
    ["crawler", 52, 55, 90], ["shooter", 63, 47.5, 180], ["hunter", 62, 67, -90], ["shooter", 51, 67.5, -90], ["crawler", 45, 60, 0], ["shooter", 32, 67.5, 0], ["key_blue", 33, 60], ["shells", 64, 55], ["bullets", 50.5, 59.5], ["medkit", 46, 68], ["gun_rifle", 32, 48], ["bullets", 34, 48],
    ["crawler", 69, 60, 180], ["hunter", 69, 62, 180],
    # the machines
    ["hunter", 20, 58, 0], ["crawler", 10, 61, 0], ["^shooter", 13, 37.5, -90], ["^shooter", 5.5, 48, 0], ["crawler", 18, 45, 0], ["medkit", 22, 62], ["shells", 5.5, 61.5], ["^bullets", 5.5, 37.5], ["cells", 20, 37.5],
    # the gallery and the office
    ["^shooter", 48, 39.5, 180], ["^hunter", 60, 40, 180], ["^shooter", 64, 24, -90], ["^shells", 64.5, 40.5], ["^medkit", 31, 31], ["^armor", 6, 9], ["^cells", 8, 23], ["^medkit", 21, 23],
    # when the bridge is up
    ["crawler", 69, 28.5, 180], ["hunter", 69, 30, 180],
    # the canals: only for whoever wants to
    ["lurker", 56, 35.5, 90], ["crawler", 48, 11.5, 0], ["part", 45.5, 26], ["armor_big", 50, 21.5], ["cells", 35, 36], ["medkit", 35, 11.5],
    # the cold store
    ["crawler", 88, 35, 90], ["stalker", 97, 16, 180], ["grenades", 98, 36], ["gun_lance", 83.5, 36], ["cells", 85, 36],
    # the last hall
    ["checkpoint", 77.5, 23.5, 0], ["^shooter", 90, 7.5, -90], ["^shooter", 104, 20, 180], ["^shooter", 78, 44, 0], ["brute", 92, 28, 180], ["^hunter", 96, 28, 180], ["moth", 90, 19, 180], ["^crawler", 85, 30, 180], ["hunter", 84, 47, 0], ["shells", 77, 30], ["bullets", 104, 47], ["medkit", 104, 8], ["medkit", 77.5, 50],
    ["brute", 108.5, 25, 180], ["crawler", 108.5, 27, 180],
]

data = {"title": "Лаборатории: три яруса, черновик", "music": "lab", "start": [6, 15.5, 0], "par": 900, "lamp_gap": 8, "railed": True, "legend": legend,
        "rows": ["".join(r) for r in low], "upper": ["".join(r) for r in up], "things": things}
missing = {c for r in low + up for c in r} - set(legend) - {" "}
assert not missing, missing
out = Path(__file__).resolve().parent.parent / "data/levels/lab_tiers.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
one = sum(c != "#" and "solid" not in legend[c] for r in low for c in r)
two = sum(c != " " for r in up for c in r)
print(f"lab_tiers: floor {one + two} m2, of it on the upper slabs {two}")
