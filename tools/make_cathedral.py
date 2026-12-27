"""Builds data/levels/cathedral.json, the last level: python tools/make_cathedral.py

What the core kept alive: a cathedral of bones that flesh grows over. The nave with two channels of blood, the red
card in the bell tower to the north, the blue one in the crypt to the south, behind both of them the bishop.
"""
from math import cos, radians, sin

from level_kit import AMBER, COLD, DOWN, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, Map, rounded, cable, stain, torn, trail

m = Map(92, 66)
rect = m.rect

NAVE, FLESH = {"wall": "wall_nave", "riser": "wall_nave", "floor_tex": "floor_nave"}, {"wall": "wall_flesh", "riser": "wall_flesh", "floor_tex": "floor_nave"}
DOOR = {"light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
BLOOD = {"light": [1.3, 0.5, 0.45], "fx": "pulse", "wall": "wall_flesh", "riser": "wall_flesh", "floor_tex": "ichor", "hurt": 12}


def shut(floor, trap, header="wall_flesh"):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.6, "speed": 3.2, "wait": 1e9, "trap": trap}, "light": 0.6, "header": header}


def secret(floor, header):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": header}


legend = {
    "#": {"solid": True},
    "P": {"solid": True, "wall": "wall_nave"},
    "F": {"solid": True, "wall": "wall_flesh"},
    "a": {"floor": 0, "ceil": 6.2, "light": [0.92, 0.84, 0.86], **NAVE},
    "d": {**DOOR, "floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}},
    # the nave
    "N": {"floor": 0, "ceil": 12, "light": [0.86, 0.76, 0.84], **NAVE},
    "h": {"floor": 0.5, "ceil": 12, "light": [1.05, 0.8, 0.72], **FLESH},
    "i": {"floor": -0.5, "ceil": 12, **BLOOD},
    # the bell tower
    "T": {"floor": 0, "ceil": 11, "light": [0.84, 0.78, 0.9], **NAVE},
    "u": {"floor": 3, "ceil": 11, "light": [0.92, 0.86, 1.0], **NAVE},
    "s": {"stairs": {"dir": "x-", "from": 0, "to": 3}, "ceil": 11, "light": 0.9, "riser": "riser"},
    "p": {"floor": -0.5, "ceil": 11, **BLOOD},
    "*": {"floor": 0, "ceil": 11, "light": [1.2, 0.9, 0.5], "throw": 9.5, "riser": "wall_hazard", "floor_tex": "floor_pad"},
    "W": {"floor": 1.8, "ceil": 11, "light": [0.95, 0.85, 0.95], **NAVE},
    # the crypt
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -3}, "ceil": 3, "light": [0.85, 0.55, 0.5], "fx": "flicker", "wall": "wall_flesh", "riser": "riser"},
    "C": {"floor": -3, "ceil": 2.0, "light": [0.95, 0.68, 0.62], **FLESH},
    "j": {"floor": -3.5, "ceil": 2.0, **BLOOD},
    # the sacristy
    "R": {**DOOR, "floor": 0.5, "door": {"to": 3.1, "speed": 4, "wait": 4, "key": "red"}, "header": "wall_door_red"},
    "B": {**DOOR, "floor": 0.5, "door": {"to": 3.1, "speed": 4, "wait": 4, "key": "blue"}, "header": "wall_door_blue"},
    "r": {"floor": 0.5, "ceil": 5, "light": [1.05, 0.95, 0.88], **NAVE},
    # the sanctuary
    "y": {"floor": 0, "ceil": 14, "light": [0.95, 0.66, 0.62], **FLESH},
    "k": {"floor": -0.5, "ceil": 14, **BLOOD},
    "1": {"floor": 0.55, "ceil": 14, "light": [1.05, 0.8, 0.7], "riser": "wall_nave", "floor_tex": "floor_nave"},
    "2": {"floor": 1.1, "ceil": 14, "light": [1.2, 0.95, 0.8], "riser": "wall_nave", "floor_tex": "floor_nave"},
    "]": {**DOOR, "floor": 0, "door": {"to": 3, "speed": 1.6, "wait": 1e9, "trap": "boss_dead"}, "header": "wall_flesh"},
    "x": {"floor": 0, "ceil": 3.5, "light": [0.8, 1.0, 0.9], "wall": "wall_nave", "floor_tex": "floor_nave"},
    "e": {"floor": 0, "ceil": 3.5, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_nave", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": shut(0, "key_red", "wall_nave"), "{": shut(-3, "key_blue"), "(": shut(0, "boss_1"), ")": shut(0, "boss_2"),
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.32, 0.28], "wall": "wall_flesh", "floor_tex": "floor_nave"},
    "n": {"floor": -3, "ceil": -0.2, "light": [0.8, 0.32, 0.28], "wall": "wall_flesh", "floor_tex": "floor_nave"},
    # what sinks and burns at the end
    "S": {"floor": 0, "ceil": 14, "light": [0.95, 0.66, 0.62], "lift": {"to": -0.35, "speed": 0.5, "wait": 1e9, "trap": "boss_2"}, **FLESH},
    # secrets
    "!": secret(0, "wall_nave"), "&": secret(-3, "wall_flesh"), "%": secret(0.5, "wall_nave"),
    "o": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
    "O": {"floor": -3, "ceil": -0.3, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
    "0": {"floor": 0.5, "ceil": 3.2, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
}

rect("a", 3, 28, 12, 37)
rect("d", 13, 32, 13, 33)
# the nave: two rows of pillars, two channels with a bridge in the middle
rect("N", 14, 20, 47, 45)
for x in (19, 25, 34, 40):
    for z in (22, 42):
        rect("P", x, z, x + 1, z + 1)
for z in (26, 38):
    rect("i", 18, z, 42, z + 1)
    rect("N", 29, z, 32, z + 1)
rect("h", 44, 28, 47, 37)
# the bell tower
rect("d", 30, 19, 31, 19)
rect("T", 20, 4, 41, 18)
rect("p", 25, 8, 36, 14)
rect("u", 20, 4, 33, 5)
rect("s", 34, 4, 39, 5)
rect("u", 30, 6, 31, 9)
rect("u", 29, 10, 32, 12)
rect("*", 22, 16, 23, 17)
rect("W", 20, 9, 21, 13)
# the crypt
rect("d", 30, 46, 31, 46)
rect("v", 30, 47, 31, 52)
rect("C", 16, 53, 45, 63)
for x, z in ((21, 55), (21, 60), (38, 55), (38, 60), (30, 57)):
    rect("F", x, z, x + 1, z + 1)
rect("j", 24, 57, 28, 59)
rect("j", 33, 57, 36, 59)
# the sacristy between the two doors
rect("R", 48, 32, 48, 33)
rect("r", 49, 27, 56, 38)
rect("B", 57, 32, 57, 33)
# the sanctuary
rect("y", 58, 19, 85, 46)
for x, z in ((65, 25), (65, 39), (77, 25), (77, 39), (71, 22), (71, 42)):
    rect("F", x, z, x + 1, z + 1)
rect("k", 69, 31, 74, 34)
for z in (20, 42):
    rect("1", 59, z, 62, z + 3)
    rect("2", 60, z + 1, 61, z + 2)
    rect("1", 81, z, 84, z + 3)
    rect("2", 82, z + 1, 83, z + 2)
for x, z, a, b in ((69, 27, 74, 27), (69, 38, 74, 38), (64, 31, 64, 34), (81, 31, 81, 34)):
    rect("S", x, z, a, b)
rect("]", 86, 32, 86, 33)
rect("x", 87, 30, 90, 35)
rect("e", 88, 32, 89, 33)
# closets
rect("[", 42, 10, 42, 11)
rect("m", 43, 9, 46, 12)
rect("{", 46, 57, 46, 58)
rect("n", 47, 56, 50, 59)
rect("{", 20, 52, 21, 52)
rect("n", 19, 49, 22, 51)
for x in (67, 75):
    rect("(", x, 18, x + 1, 18)
    rect("m", x - 1, 14, x + 2, 17)
    rect(")", x, 47, x + 1, 47)
    rect("m", x - 1, 48, x + 2, 51)

# secrets: by the start, off the tower, off the crypt, off the sacristy
rect("!", 6, 27, 7, 27)
rect("o", 4, 23, 9, 26)
rect("!", 19, 15, 19, 16)
rect("o", 14, 14, 18, 18)
rect("&", 15, 61, 15, 62)
rect("O", 10, 59, 14, 63)
rect("%", 52, 26, 53, 26)
rect("0", 50, 22, 55, 25)

things = [
    ["bench", 10.5, 28.65, 0], ["terminal", 4.5, 37.5, "cathedral1"], ["terminal", 47.5, 41.5, "cathedral2"],
    # what breaks
    ["statue", 4.5, 25.5], ["statue", 50.5, 57.5], ["statue", 6.5, 37.5], ["statue", 58.5, 37.5], ["statue", 14.5, 25.5], ["statue", 18.5, 53.5], ["statue", 14.5, 38.5], ["statue", 46.5, 45.5], ["statue", 35.5, 53.5], ["statue", 64.5, 19.5], ["statue", 17.5, 18.5], ["statue", 43.5, 20.5],
    ["part", 16.4, 16.4], ["part", 12.4, 61.2],  # in two of the secrets
    # the porch
    ["med", 3.8, 34.6], ["bones", 8.4, 29.4], ["bones", 5.2, 36.2], ["hung", 10.2, 35.6], ["brazier", 12.2, 30.6], ["brazier", 12.2, 35.4],
    ["shells", 3.8, 28.8], ["bullets", 5.0, 28.8], ["medkit_small", 3.8, 36.6], ["cells", 11.8, 28.8], ["gun_burner", 9.4, 28.8], ["fuel", 9.4, 36.8], ["grenades", 10.8, 36.8],
    ["double", 6.4, 24.4], ["medkit", 4.8, 24.0], ["armor", 8.4, 24.0], ["shells", 8.4, 25.6],
    # the nave
    *[[w, x, z] for x in (17.0, 23.2, 38.2) for z in (24.8, 41.2) for w in ("brazier",)],
    ["brazier", 45.6, 29.0], ["brazier", 45.6, 37.0], ["hung", 22.6, 29.6], ["hung", 27.2, 36.4], ["hung", 36.4, 29.4], ["hung", 40.8, 36.2], ["hung", 28.0, 21.6], ["hung", 37.0, 44.2],
    ["bones", 16.0, 21.6], ["bones", 33.4, 34.8], ["bones", 24.0, 44.0], ["bones", 43.4, 22.0], ["box", 46.4, 21.2, "shells"], ["box", 14.8, 44.4, "cells"], ["ammo", 14.8, 24.0],
    ["barrel", 22.6, 21.0], ["barrel", 44.6, 44.2], ["barrel", 45.6, 44.6], ["canister", 27.4, 25.0], ["canister", 36.6, 40.8],
    ["warder", 27.0, 32.8, 180], ["shooter", 29.6, 34.6, 180], ["hunter", 38.0, 31.0, 180, "a"], ["caller", 45.6, 33.0, 180], ["crawler", 34.0, 30.4, 180], ["crawler", 35.0, 35.4, 180],
    ["hunter", 22.0, 44.4, 180, "23a"], ["warder", 38.0, 34.6, 180, "3"], ["shooter", 43.0, 24.4, 180, "23a"], ["moth", 32.0, 24.6, 180, "a"], ["moth", 32.0, 41.0, 180, "3a"],
    ["shells", 18.0, 44.4], ["bullets", 32.0, 21.0], ["medkit", 46.4, 42.0], ["medkit_small", 16.0, 40.6], ["cells", 46.6, 24.0], ["medkit", 24.0, 21.0, "12"], ["armor", 33.0, 44.4], ["fuel", 34.6, 44.4],
    # the bell tower
    ["crawler", 27.0, 16.6, -90], ["hunter", 38.6, 12.0, 100], ["shooter", 24.0, 5.0, 60], ["warder", 38.4, 16.4, 180], ["moth", 33.6, 13.6, 90], ["crawler", 22.6, 7.6, 40, "23"], ["caller", 21.4, 5.0, 40, "3"], ["sniper", 40.6, 5.0, 160],
    ["key_red", 31.0, 11.4], ["bullets", 40.8, 17.4], ["shells", 21.0, 7.0], ["medkit", 40.6, 7.6], ["medkit_small", 28.0, 4.8], ["grenades", 21.0, 11.5], ["rage", 21.0, 9.8], ["cells", 21.0, 13.0],
    ["brazier", 24.0, 6.8], ["brazier", 37.8, 6.8], ["hung", 28.0, 11.0], ["hung", 34.6, 9.6], ["bones", 39.6, 13.8], ["canister", 40.8, 9.0],
    ["brute", 44.6, 10.8, 180], ["hunter", 45.6, 9.8, 180, "23"], ["crawler", 45.6, 11.8, 180],
    ["armor_big", 15.0, 15.4], ["medkit", 15.0, 17.4], ["cells", 16.6, 15.0], ["grenades", 16.6, 17.4],
    # the crypt
    ["burster", 24.4, 55.0, 0], ["burster", 34.6, 62.2, 180], ["stalker", 33.0, 60.6, 0], ["stalker", 27.6, 62.6, 0, "23"], ["crawler", 27.0, 61.8, 0], ["warder", 24.8, 61.4, 0], ["caller", 18.4, 55.2, 20], ["brute", 41.6, 58.6, 180, "a"], ["shooter", 43.8, 54.4, 160, "23"], ["crawler", 35.0, 55.0, -160, "3"],
    ["key_blue", 18.0, 58.6], ["medkit", 17.0, 62.8], ["shells", 44.6, 62.6], ["fuel", 37.0, 62.8], ["bullets", 44.6, 53.8], ["medkit", 44.4, 60.6], ["cells", 25.8, 62.8], ["medkit_small", 32.8, 55.4], ["shells", 17.0, 54.0],
    ["brazier", 23.6, 54.0], ["brazier", 40.8, 62.6], ["brazier", 17.0, 60.6], ["bones", 29.0, 61.6], ["bones", 42.0, 55.4], ["bones", 20.0, 57.0], ["canister", 33.0, 62.6],
    ["hunter", 48.6, 57.0, 180], ["hunter", 49.4, 58.4, 180, "23"], ["crawler", 48.6, 58.8, 180], ["burster", 20.4, 50.4, 90], ["crawler", 21.6, 50.4, 90, "23"], ["shooter", 20.6, 49.8, 90, "3"],
    ["shield", 11.6, 61.4], ["medkit", 11.0, 60.0], ["armor", 13.0, 60.0], ["bullets", 11.0, 62.8], ["shells", 13.0, 62.8],
    # the sacristy: everything for what waits behind the blue door
    ["med", 55.9, 28.0], ["ammo", 55.9, 37.4], ["checkpoint", 53.0, 32.9, 0], ["recorder", 54.0, 27.5, "tape_35", 0], ["armor", 50.0, 28.0], ["medkit", 50.0, 37.6], ["shells", 51.4, 37.6], ["bullets", 52.8, 37.6], ["cells", 54.2, 37.6], ["grenades", 51.4, 28.0], ["fuel", 52.8, 28.0], ["shells", 54.0, 28.0],
    ["bones", 50.4, 35.2], ["hunter", 54.6, 35.4, 180, "23"], ["warder", 54.6, 30.6, 180],
    ["armor_big", 51.4, 23.4], ["rage", 54.2, 23.4], ["medkit", 52.8, 22.9],
    # the bishop and those it calls
    ["bishop", 79.0, 33.0, 180],
    ["shield", 61.0, 22.0], ["double", 61.0, 44.0], ["double", 83.0, 22.0, "12"], ["shield", 83.0, 44.0, "12"],
    *[["brazier", x, z] for x in (63.6, 80.0) for z in (29.4, 36.8)],
    ["bones", 67.4, 29.0], ["bones", 74.0, 37.6], ["bones", 80.6, 24.8], ["hung", 68.0, 36.8], ["hung", 75.4, 28.6], ["hung", 62.4, 33.6], ["ammo", 58.8, 26.0], ["ammo", 58.8, 40.0], ["med", 85.2, 27.0],
    ["medkit", 64.0, 20.8], ["medkit", 64.0, 45.2], ["medkit", 79.6, 20.8], ["medkit", 79.6, 45.2, "12"], ["shells", 70.0, 20.6], ["fuel", 72.2, 20.6], ["fuel", 72.2, 45.4], ["shells", 70.0, 45.4], ["bullets", 74.4, 20.6], ["bullets", 74.4, 45.4],
    ["cells", 59.0, 30.0], ["cells", 59.0, 36.0], ["grenades", 85.0, 38.0], ["grenades", 85.0, 25.0], ["cells", 84.8, 40.0], ["shells", 84.8, 29.0],
    ["canister", 66.0, 28.0], ["canister", 66.0, 38.0], ["canister", 78.0, 28.0], ["canister", 78.0, 38.0],
    ["hunter", 67.6, 15.6, 90], ["crawler", 76.0, 15.6, 90], ["crawler", 68.0, 50.0, -90, "23"], ["warder", 76.0, 50.0, -90], ["shooter", 75.4, 16.2, 90, "3"], ["hunter", 67.6, 49.4, -90, "23"], ["crawler", 76.8, 49.2, -90],
]

lights = [
    {"at": [7.8, 5.6, 32.9], "color": COLD, "power": 20, "reach": 12, "fx": "flicker", "halo": 2.0},
    # moonlight that cannot be there falls into the nave
    *[{"at": [x, 10.0, z], "to": [x, 0, 32.9], "color": COLD, "power": 42, "reach": 17, "beam": [0.35, 9.5, 0.4, 3.6, 0.0], "extra": z > 30, **DOWN} for x in (22, 37) for z in (29.0, 37.0)],
    {"at": [46.4, 3.4, 33.0], "color": "ff7a3a", "power": 9, "reach": 12, "fx": "pulse", "halo": 2.0, "shadow": True},
    *[{"at": [30.9, 1.0, z], "color": "ff2a12", "power": 3.5, "reach": 10, "fx": "fire"} for z in (27.0, 39.0)],
    # the aisles: nobody may stand there unseen
    *[{"at": [x, 5.0, z], "color": COLD if x == 30 else "ff9a55", "power": 13, "reach": 13} for x in (19, 30, 42) for z in (23.5, 42.5)],
    # the tower: the light comes from high up
    {"at": [31.0, 9.8, 11.4], "to": [31.0, 0, 11.5], "color": COLD, "power": 46, "reach": 16, "beam": [0.3, 7.0, 0.3, 3.0, 0.0], "shadow": True, **DOWN},
    {"at": [23.0, 3.2, 15.6], "color": AMBER, "power": 14, "reach": 12, "halo": 1.0}, {"at": [39.4, 3.2, 15.0], "color": AMBER, "power": 14, "reach": 12, "fx": "flicker", "halo": 1.0},
    # the crypt
    {"at": [26.4, -1.4, 58.4], "color": "ff4a22", "power": 4, "reach": 11, "fx": "fire"}, {"at": [35.0, -1.4, 58.4], "color": "ff4a22", "power": 4, "reach": 11, "fx": "fire"},
    {"at": [18.6, -0.2, 58.4], "color": COLD, "power": 13, "reach": 12, "halo": 1.4}, {"at": [42.8, -0.2, 58.0], "color": AMBER, "power": 9, "reach": 11, "fx": "flicker", "halo": 1.4}, {"at": [31.0, -0.1, 55.0], "color": COLD, "power": 10, "reach": 11, "halo": 1.4},
    {"at": [52.8, 4.4, 32.9], "color": AMBER, "power": 10, "reach": 11, "halo": 2.0},
    # the sanctuary
    {"at": [72.0, 1.6, 33.0], "color": "ff4a1c", "power": 11, "reach": 14, "fx": "fire", "shadow": True},
    *[{"at": [x, 9.0, z], "color": COLD if x == z + 38 or x == z + 40 else "ffa050", "power": 14, "reach": 17, "halo": 1.8} for x in (62, 82) for z in (24, 42)],
    {"at": [72.0, 12.0, 27.0], "to": [72.0, 0, 28.0], "color": COLD, "power": 32, "reach": 19, "beam": [0.4, 11, 0.4, 4.0, 0.0], **DOWN},
    {"at": [72.0, 12.0, 39.0], "to": [72.0, 0, 38.0], "color": COLD, "power": 32, "reach": 19, "beam": [0.4, 11, 0.4, 4.0, 0.0], "extra": True, **DOWN},
]
lights += [  # up into the vaults
    *[{"at": [x, 6.4, 33.0], "color": COLD if x != 31 else "ff7a3a", "power": 16, "reach": 12} for x in (18, 31, 44)],
    {"at": [27.0, 6.4, 14.6], "color": COLD, "power": 11, "reach": 11}, {"at": [36.0, 6.4, 8.0], "color": AMBER, "power": 11, "reach": 11},
    *[{"at": [x, 7.4, z], "color": "ff6a30", "power": 11, "reach": 14} for x, z in ((66, 33), (78, 33))],
]


def vault(box, spring, top, ribs, tex="wall_nave"):
    return {"what": "vault", "box": box, "spring": spring, "top": top, "ribs": ribs, "tex": tex}


def chain(at, long):
    return {"what": "chain", "at": at, "long": long, "hook": True}


props = [
    stain(POOL, 6.6, 0, 31.4, 1.9), *trail((6.8, 31.8), (12.8, 32.9)), stain(HAND, 13.0, 1.35, 31.0, 0.62, out=[-1, 0, 0], turn=0),
    *trail((14.4, 32.9), (30.0, 33.2), (43.6, 32.9)), stain(POOL, 24.4, 0, 31.0, 1.8), stain(SPLAT2, 34.0, 0, 34.0, 1.3), stain(POOL, 40.0, 0, 30.6, 1.7), stain(SPLAT, 17.0, 0, 35.4, 1.2), stain(POOL, 46.0, 0.5, 33.0, 2.6),
    cable([14.1, 8.2, 26.0], [29.0, 10.8, 29.0], 1.6), cable([32.0, 10.8, 37.6], [47.9, 8.2, 40.0], 1.7), cable([20.0, 11.6, 33.0], [38.0, 11.6, 33.0], 2.4),
    stain(POOL, 38.8, 0, 11.0, 1.8), *trail((38.6, 11.4), (40.6, 6.6), (39.8, 5.2)), stain(SPLAT3, 30.8, 3, 7.4, 1.0), cable([20.1, 8.0, 9.0], [41.9, 8.6, 13.0], 2.2),
    stain(POOL, 31.0, -3, 54.6, 1.7), *trail((31.0, 54.4), (22.8, 58.4), (18.4, 58.6), y=-3), stain(SPLAT, 40.2, -3, 59.4, 1.2), stain(POOL, 43.0, -3, 62.0, 1.6),
    {"what": "steam", "at": [28.6, -3.1, 60.1], "way": [0.0, 1.0, 0.5], "on": 1.6, "off": 3.2, "power": 3.0}, {"what": "steam", "at": [33.0, -3.1, 56.9], "way": [0.0, 1.0, -0.5], "on": 1.4, "off": 3.6, "power": 3.0},
    stain(POOL, 52.4, 0.5, 34.6, 1.5), *torn([51.0, 4.9, 29.6], [51.2, 2.6, 29.9]),
    *trail((58.6, 33.0), (68.2, 33.0)), stain(POOL, 66.6, 0, 33.0, 2.4), stain(POOL, 77.0, 0, 33.4, 2.6), stain(SOOT, 72.0, 0, 28.4, 2.4), stain(SOOT, 73.0, 0, 37.4, 2.2), stain(SPLAT3, 62.4, 0, 38.0, 1.6),
    cable([58.1, 9.0, 30.0], [72.0, 12.2, 26.0], 2.4), cable([72.0, 13.0, 40.0], [85.9, 9.0, 36.0], 2.4),
    # vaults on ribs, chains hang out of them
    vault([14, 24, 48, 42], 6.8, 11.8, [14, 20, 26, 35, 41, 48]), vault([14, 20, 48, 24], 6.8, 8.8, [14, 20, 26, 35, 41, 48]), vault([14, 42, 48, 46], 6.8, 8.8, [14, 20, 26, 35, 41, 48]),
    vault([20, 4, 42, 19], 6.6, 10.8, [20, 25.5, 31, 36.5, 42]),
    vault([58, 19, 86, 47], 7.2, 13.7, [58, 66, 72, 78, 86], "wall_flesh"),
    *[chain([x, y, z], n) for x, y, z, n in ((17.4, 10.6, 30.4, 4.6), (23.0, 11.4, 32.0, 3.2), (23.6, 10.6, 36.2, 5.4), (30.6, 11.3, 31.0, 4.0), (30.2, 10.4, 37.6, 3.4), (38.0, 10.6, 29.8, 5.0), (38.4, 11.4, 34.4, 3.0), (44.6, 10.8, 35.6, 4.4),
        (22.8, 9.4, 9.0, 3.6), (28.2, 10.4, 12.6, 2.8), (34.0, 10.2, 13.6, 4.2), (39.0, 9.6, 9.2, 3.4),
        (62.4, 12.4, 29.0, 6.0), (66.8, 13.0, 36.0, 5.0), (69.0, 12.2, 27.0, 4.4), (74.6, 13.0, 31.0, 5.6), (75.0, 12.2, 39.2, 4.6), (80.2, 12.6, 35.6, 6.2), (82.6, 11.6, 27.0, 5.0))],
]

# the rooms that were there before: what belongs into them
things += [
    ["coffin", 4.6, 29.0, 0], ["coffin", 4.6, 36.6, 0], ["coffin", 18.0, 57.8, 90], ["coffin", 18.0, 60.0, 90], ["coffin", 43.6, 57.0, 90], ["coffin", 30.4, 62.8, 0], ["cocoon", 26.4, 54.0], ["cocoon", 37.0, 62.6],
    ["coffin", 53.0, 28.0, 0], ["coffin", 53.0, 36.6, 0],
]

# the chapel of the dead between nave and crypt, and the library
legend.update({
    "α": {"floor": 0, "ceil": 8, "light": [0.62, 0.55, 0.72], "wall": "wall_nave", "floor_tex": "floor_nave", "riser": "wall_nave"},
    "β": {"stairs": {"dir": "x-", "from": -3, "to": 0}, "ceil": 3, "light": 0.7, "wall": "wall_flesh", "riser": "riser"},
    "γ": {"floor": 0.5, "ceil": 8, "light": [0.95, 0.6, 0.45], "wall": "wall_flesh", "floor_tex": "floor_nave", "riser": "wall_flesh"},
    "δ": {"floor": 0, "ceil": 6, "light": [0.75, 0.62, 0.5], "wall": "wall_nave", "floor_tex": "floor_nave"},
    "ε": {"solid": True, "wall": "wall_nave"},
})
rect("d", 13, 41, 13, 42)
rect("α", 2, 39, 12, 51)
rect("α", 2, 52, 9, 56)
rect("γ", 5, 39, 8, 40)
rect("β", 10, 54, 15, 55)
rect("d", 44, 19, 45, 19)
rect("δ", 44, 18, 45, 18)
rect("δ", 43, 14, 47, 17)
rect("δ", 48, 3, 57, 18)
for x in (50, 54):
    rect("ε", x, 6, x + 1, 9)
    rect("ε", x, 12, x + 1, 15)
rect("!", 58, 10, 58, 11)
rect("o", 59, 8, 63, 13)
things += [
    ["checkpoint", 8.6, 53.4, 0],
    # the chapel: they lie in rows, and not all of them lie still
    ["coffin", 4.0, 43.4, 0], ["coffin", 4.0, 45.8, 0], ["coffin", 4.0, 48.2, 0], ["coffin", 9.8, 43.4, 0], ["coffin", 9.8, 45.8, 0], ["coffin", 9.8, 48.2, 0], ["statue", 6.0, 39.6], ["statue", 8.0, 39.6], ["brazier", 4.4, 40.6], ["brazier", 9.6, 40.6], ["brazier", 2.7, 55.8], ["hung", 7.0, 50.4], ["bones", 7.0, 44.6], ["bones", 6.8, 47.4], ["bones", 4.6, 54.0], ["cocoon", 2.8, 51.0], ["cocoon", 12.0, 50.8], ["cocoon", 8.6, 56.0],
    ["warder", 7.0, 41.9, 0], ["crawler", 7.0, 46.0, 0], ["lurker", 11.4, 46.8, 0], ["caller", 5.4, 52.6, -90], ["hunter", 3.0, 53.6, -90, "23"], ["crawler", 7.4, 54.4, -90, "23"], ["stalker", 11.6, 40.0, 90, "3"],
    ["medkit", 2.8, 41.4], ["shells", 12.2, 44.6], ["cells", 2.8, 47.0], ["armor", 7.0, 40.4], ["grenades", 4.4, 56.2], ["bullets", 12.2, 49.4],
    # the library: long rows, short sight
    ["statue", 48.6, 3.7], ["statue", 57.2, 3.7], ["brazier", 53.0, 4.0], ["brazier", 53.0, 17.6], ["coffin", 53.0, 10.9, 0], ["med", 48.4, 10.8], ["ammo", 57.5, 15.4], ["bones", 49.0, 8.0], ["bones", 53.0, 14.0], ["box", 57.2, 17.8, "cells"], ["hung", 53.0, 7.6],
    ["shooter", 53.0, 5.6, 90], ["crawler", 48.9, 12.8, 90], ["crawler", 57.0, 13.6, 90], ["lurker", 56.8, 6.4, 90], ["warder", 53.0, 9.2, 90, "23"], ["moth", 49.0, 5.0, 90], ["hunter", 45.4, 15.4, 90, "23"], ["brute", 56.8, 9.0, 90, "3"],
    ["shells", 48.8, 17.4], ["fuel", 57.0, 4.8], ["medkit", 51.4, 4.0], ["bullets", 43.8, 14.8], ["cells", 54.6, 4.0],
    ["armor_big", 62.4, 10.6], ["double", 61.0, 9.0], ["grenades", 61.0, 12.4], ["fuel", 62.6, 12.6],
]
lights += [
    {"at": [6.9, 6.6, 45.0], "to": [6.9, 0, 45.1], "cone": 46, "color": "8c9cff", "power": 34, "reach": 11, "shadow": True, "halo": 3, "beam": [0.6, 3.0, 0.16, 6.4, 0.0]},
    {"at": [6.9, 2.4, 40.4], "color": "ff7a30", "power": 6, "reach": 8, "fx": "fire"}, {"at": [5.6, 3.4, 54.0], "color": "ff4a20", "power": 7, "reach": 9, "fx": "pulse"}, {"at": [10.6, 5.0, 49.6], "color": "8c7cff", "power": 6, "reach": 9},
    {"at": [53.0, 5.0, 10.8], "color": "ffb060", "power": 9, "reach": 11, "halo": 2.6}, {"at": [49.0, 4.6, 6.0], "color": "8c7cff", "power": 5, "reach": 9}, {"at": [56.8, 4.6, 15.6], "color": "8c7cff", "power": 5, "reach": 9}, {"at": [45.4, 4.6, 15.8], "color": "ff8f30", "power": 5, "reach": 8, "fx": "fire"},
]
props += [stain(5, 7.0, 0, 46.8, 1.8), *trail((7.0, 47.6), (6.6, 51.0), (8.8, 54.4)), stain(3, 11.2, 0, 42.4, 1.2), stain(5, 53.0, 0, 13.2, 1.7), *trail((53.0, 12.4), (53.0, 9.6), (52.8, 6.4)), stain(17, 58.0, 1.35, 7.4, 0.62, out=[-1, 0, 0], turn=0)]

# ---------- wider halls, round walls ----------
X, Z = m.grow({29: 6, 63: 3, 79: 3}, {30: 3, 36: 3, 59: 3, 14: 3}, things, lights, props)


def room(x0, z0, x1, z1, *radii, flat=False):
    """In the numbers of the old map."""
    x0, z0, x1, z1 = round(X(x0)), round(Z(z0)), round(X(x1 + 0.999) - 0.999), round(Z(z1 + 0.999) - 0.999)
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


for a, b, c in ((14, 47, "N"), (58, 85, "y"), (16, 45, "C"), (48, 57, "δ")):  # square pillars go, round ones come
    for old in "PFε":
        z0, z1 = {"N": (20, 45), "y": (19, 46), "C": (53, 63), "δ": (3, 18)}[c]
        m.swap(old, c, (round(X(a)), round(Z(z0)), round(X(b)), round(Z(z1))))
room(3, 28, 12, 37, 2, 2, 2, 2, flat=True)
room(14, 20, 47, 45, 7, 2, 7, 3)
room(20, 4, 41, 18, 4, 2, 5, 0)
room(16, 53, 45, 63, 0, 4, 5, 0)  # north-west the stairs come in
room(49, 27, 56, 38, 2, 2, 2, 2, flat=True)
room(2, 39, 12, 51, 3, 2, 0, 0)
room(48, 3, 57, 18, 3, 3, 3, 0)
# the sanctuary is nearly round; its altars move away from the corners
for z in (20, 42):
    for x in (59, 81):
        m.swap("1", "y", (round(X(x)), round(Z(z)), round(X(x)) + 3, round(Z(z)) + 3))
        m.swap("2", "y", (round(X(x)), round(Z(z)), round(X(x)) + 3, round(Z(z)) + 3))
room(58, 19, 85, 46, 9, 9, 9, 9)
mx, mz = X(72.0), 36.0 + 3  # its middle
ALTARS = [(mx + a * 11.0, mz + b * 9.0) for a in (-1, 1) for b in (-1, 1)]
for x, z in ALTARS:
    m.rect("1", int(x) - 2, int(z) - 2, int(x) + 1, int(z) + 1)
    m.rect("2", int(x) - 1, int(z) - 1, int(x), int(z))
for t in things:
    if t[0] in ("shield", "double") and t[1] > X(58) and t[2] > Z(19) and t[2] < Z(47):
        x, z = min(ALTARS, key=lambda q: abs(q[0] - t[1]) + abs(q[1] - t[2]))
        t[1], t[2] = int(x) + 0.0, int(z) + 0.0
m.swap("k", "y")
m.pool(mx, mz, 4.8, "k", "y")
m.swap("j", "C")
for x in (X(24.5), X(37.5)):
    m.pool(x, Z(58.0) + 1.5, 2.9, "j", "C")
m.pool(X(31.0) - 3, mz, 2.9, "i", "N")  # where the two channels look at each other
for x in (20.0, 26.0, 32.0, 41.0, 47.0):  # two arcades
    for z in (23.0, 43.0):
        m.column(x, Z(z), 1.35, legend, "P", "wall_nave")
for x, z in ((22.0, 56.0), (22.0, 61.0), (39.0, 56.0), (39.0, 61.0)):
    m.column(X(x), Z(z), 1.25, legend, "F", "wall_flesh")
for a in (30, 90, 150, 210, 270, 330):  # six round the bishop
    m.column(round(mx + 13.2 * cos(radians(a)) * (0.62 if a in (90, 270) else 0.86), 1), round(mz + 13.2 * sin(radians(a)) * (0.92 if a in (90, 270) else 0.62), 1) if a not in (90, 270) else round(mz + (12.4 if a == 90 else -12.4), 1), 1.4, legend, "F", "wall_flesh")
for x, z in ((51.0, 7.6), (55.0, 7.6), (51.0, 13.6), (55.0, 13.6)):
    m.column(X(x), Z(z), 1.2, legend, "ε", "wall_nave")

# the room that was won is not empty
nx = X(31.0) - 3
things += [
    *[["brazier", nx + a * 3.9, mz + b * 3.9] for a in (-1, 1) for b in (-1, 1)],
    ["statue", nx, mz - 4.6], ["statue", nx, mz + 4.6], ["coffin", nx - 7.0, mz + 1.6, 90], ["coffin", nx + 7.0, mz - 1.6, 90], ["bones", nx + 5.4, mz + 2.2], ["cocoon", X(46.6), Z(20.8)], ["cocoon", X(15.0), Z(26.6)],
    ["crawler", nx + 1.0, Z(22.0), 180], ["hunter", nx, Z(44.4), 180, "23"], ["stalker", nx + 6.0, mz + 3.0, 180, "3"], ["lurker", X(43.0), Z(40.6), 180],
    ["medkit", nx, Z(21.0)], ["shells", nx + 2, Z(45.0)], ["bullets", nx - 2, Z(45.0)],
    ["crawler", X(31.0) - 3, Z(55.0), 0], ["cocoon", X(31.0) - 4.4, Z(63.0)], ["cocoon", X(31.0) + 0.4, Z(63.0)], ["brazier", X(31.0) - 3, Z(58.0) + 1.5], ["medkit_small", X(31.0) - 1, Z(62.4)],
    ["bones", mx - 6.6, mz + 2.0], ["bones", mx + 6.2, mz - 3.0], ["cocoon", mx - 1.4, mz - 15.6], ["cocoon", mx + 1.6, mz + 15.4], ["medkit", mx - 6.2, mz + 1.4], ["cells", mx + 8.0, mz + 0.4],
]
props = [p for p in props if not (p["what"] == "vault" and p["box"][0] in (X(14), X(58)))]
long = [X(14), 20, 26, 32, 41, 47, X(48)]
props += [vault([X(14), Z(24), X(48), Z(42)], 6.8, 11.9, long), vault([X(14), Z(20), X(48), Z(24)], 6.8, 8.8, long), vault([X(14), Z(42), X(48), Z(46)], 6.8, 8.8, long),
    {"what": "dome", "at": [mx, 0, mz], "r": 13.0, "spring": 14, "top": 24, "ribs": 16, "tex": "wall_flesh", "sky": "#ff6a4a"},
    *[{"what": "kerb", "at": [q[0], 0, q[1]]} for q in m.pools]]
lights += [
    {"at": [mx, 20.0, mz], "to": [mx, 0, mz + 0.1], "color": "ff8a5a", "power": 46, "reach": 26, "beam": [0.5, 15.0, 0.5, 5.4, 0.0], **DOWN},
    {"at": [nx, 1.0, mz], "color": "ff2a12", "power": 6, "reach": 11, "fx": "fire"}, {"at": [nx, 6.4, mz], "color": COLD, "power": 12, "reach": 13},
    *[{"at": [nx, 5.0, Z(z)], "color": "ff9a55", "power": 10, "reach": 12} for z in (23.5, 42.5)],
    {"at": [X(31.0) - 3, -0.4, Z(58.0) + 1.5], "color": AMBER, "power": 10, "reach": 11, "halo": 1.4},
]

# ---------- a church, not a hall ----------
legend["λ"] = {"floor": 0, "ceil": 5.4, "light": [0.9, 0.62, 0.5], "wall": "wall_flesh", "floor_tex": "floor_nave", "riser": "wall_nave"}
CHAPELS = (19.0, 27.0, 40.0, 45.0)  # four chapels in the south wall
for x in CHAPELS:
    m.rect("λ", int(x) - 2, 55, int(x) + 1, 56)
for x in (29, 38):  # two walls make three chambers of the crypt, two gaps in each
    for z0, z1 in ((62, 64), (68, 69), (73, 75)):
        m.rect("F", x, z0, x + 1, z1)
OUT = [("coffin", 27.0, 40.6), ("coffin", 41.0, 37.4), ("hung", 27.2, 42.4), ("hung", 46.8, 42.2), ("cocoon", 37.4, 75.0), ("bones", 55.0, 8.0), ("bones", 29.0, 73.6), ("canister", 39.0, 74.6)]
AWAY = {("caller", 51.6, 39.0): (52.9, 36.4), ("medkit_small", 38.8, 64.4): (36.8, 65.0), ("stalker", 39.0, 72.6): (36.0, 71.4), ("crawler", 63.0, 13.6): (61.4, 18.6), ("crawler", 54.9, 12.8): (55.6, 14.4), ("medkit", 34.0, 24.0): (38.6, 25.4), ("barrel", 22.6, 24.0): (18.6, 25.4), ("medkit", 24.0, 24.0): (24.6, 24.4)}
same = lambda t, q: t[0] == q[0] and abs(t[1] - q[1]) < 0.3 and abs(t[2] - q[2]) < 0.3  # noqa: E731
for q in [*OUT, *AWAY]:
    if not any(same(t, q) for t in things):
        print("NOT THERE:", q)
things = [t for t in things if not any(same(t, q) for q in OUT)]
for t in things:
    for q, (x, z) in AWAY.items():
        if same(t, q):
            t[1], t[2] = x, z
            break
things += [  # those who came before you
    ["soldier_headless", 47.6, 37.4, "scrap", 80], ["soldier_half", 24.6, 39.6, "shells", 100], ["soldier_sits", 27.0, 56.3, "bullets", 180], ["soldier_back", 45.6, 18.6, "scrap", 50],
    ["soldier_sits", 34.6, 75.4, "shells", 180], ["soldier_back", 20.6, 70.4, "scrap", 30], ["soldier_half", 47.6, 72.2, "", 200], ["soldier_face", 57.0, 10.0, "bullets", 20], ["soldier_back", 8.6, 33.6, "", 60],
]
lights += [{"at": [x, 3.2, 55.6], "color": "ff8a3a", "power": 7, "reach": 7, "fx": "fire"} for x in CHAPELS]
lights += [{"at": [34.4, 0.6, 65.0], "color": COLD, "power": 9, "reach": 9, "halo": 1.2}, {"at": [59.0, 4.4, 18.4], "color": AMBER, "power": 8, "reach": 9, "halo": 1.6}]
props += [vault([a, 62, b, 76], -0.6, 1.85, [a, b], "wall_flesh") for a, b in ((16, 29), (31, 38), (40, 52))]
props += [*trail((48.6, 38.9), (43.0, 39.4)), stain(POOL, 47.8, 0, 37.6, 1.8), stain(SPLAT, 20.8, -3, 70.6, 1.3)]
m.settle(things, large=("brute", "bishop", "coffin"))

m.place(things, legend, [
    # the only organ, on the altar of the nave, candles at its sides and across the door
    ["organ", 53.2, 34.5, 270], ["candles", 53.5, 32.7, 270], ["candles", 53.5, 36.4, 270], ["candles", 53.5, 42.6, 270],
    # at the dead: the crypt's shrine, the coffins of the sacristy and the chapel
    ["candles", 7.0, 48.5, 0], ["candles", 57.7, 43.4, 0], ["candles", 60.3, 43.4, 0], ["candles", 57.6, 10.9, 0], ["candles", 60.4, 10.9, 0],
    # the altar before the red door; all pews look at it
    ["altar", 51.7, 39.0, 270],
    *[["pew", x, z, 90] for x in (18.0, 20.2, 22.4, 24.6, 26.8, 41.6, 43.8, 46.0) for z in (35.2, 42.8)],
    # where one confessed: the north wall; who one prayed to: the chapels
    *[["booth", x, 23.75, 0] for x in (23.0, 29.2, 34.0, 44.0)],
    ["statue", 19.0, 56.3, 180], ["statue", 40.0, 56.3, 180], ["coffin", 45.0, 56.2, 0],
    ["candles", 17.6, 56.4, 180], ["candles", 20.4, 56.4, 180], ["candles", 39.0, 56.4, 180], ["candles", 41.4, 56.4, 180], ["candles", 25.5, 56.5, 180], ["candles", 28.5, 56.5, 180],
    # the library has books
    *[["shelf", 63.35, z, 270] for z in (15.7, 17.2)], *[["shelf", x, z, turn] for x in (57.2, 58.66) for z, turn in ((17.75, 0), (17.27, 180))],
    # both sides of the last door
    ["candles", 97.5, 36.2, 270], ["candles", 97.5, 41.8, 270],
])

if __name__ == "__main__":
    m.save("cathedral", "Собор плоти", "forge", [X(4.4), Z(32.9), 0], legend, things, lights=lights, props=props, par=570, air="embers",
           after=["Собор умолк. Под алтарём открылся ход.", "Оттуда тянет холодом: там лёд и старая шахта."])
