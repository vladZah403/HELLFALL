"""Builds data/levels/hell.json, the last level: python tools/make_hell.py

It begins quietly: out of the ice, past the wall with the names, to the last camp of the twelve.
Behind the door under the ice. Islands of black rock in a sea of fire under a burning sky; the red card on the cliffs
to the north, the blue one in the ossuary to the south; behind both gates the stairs to a throne nobody sits on.
"""
from math import atan2, degrees

from level_kit import AMBER, COLD, DOWN, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, Map, rounded, stain, trail

m = Map(92, 68)
rect = m.rect

ROCK = {"wall": "wall_hell", "riser": "wall_hell", "floor_tex": "floor_hell", "ceil_tex": "wall_hell"}
OPEN = {**ROCK, "ceil_tex": "sky"}
BONES = {"wall": "wall_nave", "riser": "wall_nave", "floor_tex": "floor_nave", "ceil_tex": "wall_hell"}
FLESH = {"wall": "wall_flesh", "riser": "wall_flesh", "floor_tex": "floor_hell", "ceil_tex": "wall_flesh"}
DOOR = {"light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
FIRE = {"light": [1.5, 0.6, 0.25], "fx": "pulse", "floor_tex": "slag", "hurt": 16}


def shut(floor, trap, header="wall_hell"):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.6, "speed": 3.2, "wait": 1e9, "trap": trap}, "light": 0.6, "header": header}


def secret(floor, header):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": header}


legend = {
    "#": {"solid": True, "wall": "wall_hell"},
    "H": {"solid": True, "wall": "wall_hell"},
    "P": {"solid": True, "wall": "wall_nave"},
    # the cave behind the door
    "a": {"floor": 0, "ceil": 4.2, "light": [0.8, 0.62, 0.66], **ROCK},
    "d": {**DOOR, "floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}},
    # the sea of fire
    "S": {"floor": 0, "ceil": 13, "light": [1.0, 0.6, 0.5], **OPEN},
    "l": {**OPEN, "floor": -0.5, "ceil": 13, **FIRE},
    "L": {**OPEN, "floor": 2.5, "ceil": 13, **FIRE},
    "k": {"floor": 0.55, "ceil": 13, "light": [1.05, 0.66, 0.55], **OPEN},
    "K": {"floor": 1.1, "ceil": 13, "light": [1.1, 0.7, 0.58], **OPEN},
    # the cliffs
    "s": {"stairs": {"dir": "z-", "from": 0, "to": 3}, "ceil": 13, "light": [0.95, 0.6, 0.52], **OPEN},
    "u": {"floor": 3, "ceil": 13, "light": [1.05, 0.66, 0.55], **OPEN},
    "U": {"floor": 3.5, "ceil": 13, "light": [1.15, 0.75, 0.6], **OPEN},
    "*": {"floor": 0, "ceil": 13, "light": [1.2, 0.9, 0.5], "throw": 9.5, **{**OPEN, "riser": "wall_hazard", "floor_tex": "floor_pad"}},
    # the ossuary
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -3}, "ceil": 3, "light": [0.85, 0.55, 0.5], "fx": "flicker", **{**BONES, "riser": "riser"}},
    "O": {"floor": -3, "ceil": 1.6, "light": [0.95, 0.72, 0.62], **BONES},
    "j": {**BONES, "floor": -3.5, "ceil": 1.6, "light": [1.3, 0.5, 0.45], "fx": "pulse", "floor_tex": "ichor", "hurt": 12},
    # between the gates
    "R": {**DOOR, "floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "header": "wall_door_red"},
    "B": {**DOOR, "floor": 0.5, "door": {"to": 3.1, "speed": 4, "wait": 4, "key": "blue"}, "header": "wall_door_blue"},
    "r": {"floor": 0.5, "ceil": 5.5, "light": [1.05, 0.72, 0.62], **FLESH},
    # the throne
    "y": {"floor": 0, "ceil": 16, "light": [1.0, 0.56, 0.46], **OPEN},
    "z": {**OPEN, "floor": -0.5, "ceil": 16, **{**FIRE, "hurt": 10}},  # here one is pushed about
    "1": {"floor": 0.55, "ceil": 16, "light": [1.1, 0.65, 0.52], **OPEN},
    "2": {"floor": 1.1, "ceil": 16, "light": [1.2, 0.75, 0.58], **OPEN},
    "V": {"floor": 0, "ceil": 16, "light": [1.0, 0.56, 0.46], "lift": {"to": -0.5, "speed": 0.4, "wait": 1e9, "trap": "boss_1"}, **OPEN},
    "W": {"floor": 0, "ceil": 16, "light": [1.0, 0.56, 0.46], "lift": {"to": -0.5, "speed": 0.4, "wait": 1e9, "trap": "boss_2"}, **OPEN},
    "]": {**DOOR, "floor": 0, "door": {"to": 3, "speed": 1.6, "wait": 1e9, "trap": "boss_dead"}, "header": "wall_nave"},
    "x": {"floor": 0, "ceil": 3.5, "light": [0.9, 1.0, 1.1], **BONES},
    "e": {"floor": 0, "ceil": 3.5, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_nave", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": shut(3, "key_red"), "{": shut(-3, "key_blue", "wall_nave"), "(": shut(0, "boss_1"), ")": shut(0, "boss_2"),
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.32, 0.28], **ROCK},
    "M": {"floor": 3, "ceil": 5.8, "light": [0.8, 0.32, 0.28], **ROCK},
    "n": {"floor": -3, "ceil": -0.2, "light": [0.8, 0.32, 0.28], **ROCK},
    # secrets
    "!": secret(0, "wall_hell"), "&": secret(-3, "wall_nave"), "%": secret(0.5, "wall_flesh"),
    "o": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.1, 0.95], **ROCK},
    "0": {"floor": -3, "ceil": -0.3, "light": [0.75, 1.1, 0.95], **BONES},
    "q": {"floor": 0.5, "ceil": 3.2, "light": [0.75, 1.1, 0.95], **ROCK},
}

rect("a", 3, 28, 10, 37)
rect("d", 11, 32, 11, 33)
# the sea: a causeway of broken slabs from west to east, islands on both sides
rect("l", 12, 20, 47, 45)
rect("S", 12, 28, 17, 37)
for x0, z0, x1, z1 in ((18, 31, 22, 34), (23, 29, 34, 36), (35, 31, 39, 34), (40, 27, 47, 38), (26, 20, 31, 28), (26, 37, 31, 45), (14, 22, 19, 25), (18, 26, 19, 30), (36, 22, 42, 25), (41, 26, 42, 26), (15, 40, 20, 43), (17, 38, 18, 39), (36, 40, 42, 43), (41, 39, 42, 39)):
    rect("S", x0, z0, x1, z1)
for x, z in ((25, 30), (32, 34), (43, 28), (44, 36)):
    rect("H", x, z, x + 1, z + 1)
rect("k", 15, 23, 18, 24)
rect("K", 16, 23, 17, 24)
rect("k", 38, 41, 41, 42)
# the cliffs
rect("s", 27, 14, 30, 19)
rect("u", 18, 4, 43, 13)
rect("L", 24, 6, 34, 10)
rect("u", 28, 6, 29, 10)
rect("U", 36, 5, 39, 8)
for x, z in ((21, 10), (40, 10), (21, 5)):
    rect("H", x, z, x + 1, z + 1)
# the ossuary
rect("d", 28, 46, 29, 46)
rect("v", 28, 47, 29, 52)
rect("O", 14, 53, 45, 64)
for x, z in ((19, 56), (19, 61), (25, 58), (33, 58), (39, 56), (39, 61)):
    rect("P", x, z, x + 1, z + 1)
rect("j", 27, 57, 32, 60)
# between the gates
rect("R", 48, 32, 48, 33)
rect("r", 49, 27, 56, 38)
rect("B", 57, 32, 57, 33)
# the throne
rect("y", 58, 16, 85, 49)
rect("z", 58, 16, 85, 17)
rect("z", 58, 48, 85, 49)
for x, z in ((64, 23), (64, 41), (78, 23), (78, 41), (71, 20), (71, 44)):
    rect("P", x, z, x + 1, z + 1)
rect("z", 70, 31, 73, 34)
rect("*", 71, 23, 72, 24)
rect("*", 71, 41, 72, 42)
rect("V", 67, 26, 76, 28)
rect("V", 67, 37, 76, 39)
rect("W", 59, 19, 62, 28)
rect("W", 59, 37, 62, 46)
rect("W", 81, 19, 84, 26)
rect("W", 81, 39, 84, 46)
rect("1", 81, 29, 85, 36)
rect("2", 83, 31, 85, 34)
rect("]", 86, 38, 86, 39)
rect("x", 87, 34, 90, 43)
rect("e", 88, 38, 89, 39)
# closets
rect("[", 44, 8, 44, 9)
rect("M", 45, 7, 48, 10)
rect("{", 46, 58, 46, 59)
rect("n", 47, 57, 50, 60)
for x in (67, 75):
    rect("(", x, 15, x + 1, 15)
    rect("m", x - 1, 11, x + 2, 14)
    rect(")", x, 50, x + 1, 50)
    rect("m", x - 1, 51, x + 2, 54)

# secrets: by the start, off the sea, off the ossuary, off the hall between the gates
rect("!", 6, 27, 7, 27)
rect("o", 4, 23, 9, 26)
rect("!", 13, 42, 14, 42)
rect("o", 8, 40, 12, 44)
rect("&", 13, 62, 13, 63)
rect("0", 8, 60, 12, 64)
rect("%", 52, 26, 53, 26)
rect("q", 50, 22, 55, 25)

things = [
    ["bench", 6.9, 37.4, 180], ["terminal", 4.5, 37.5, "hell1"], ["terminal", 49.5, 35.5, "hell2"],
    # what breaks
    ["statue", 4.5, 28.5], ["statue", 13.5, 28.5], ["statue", 13.5, 37.5], ["statue", 46.5, 27.5], ["statue", 46.5, 38.5], ["statue", 18.5, 4.5], ["statue", 43.5, 4.5], ["statue", 14.5, 53.5], ["statue", 45.5, 64.5], ["statue", 58.5, 30.5], ["statue", 58.5, 35.5], ["statue", 49.5, 38.5], ["crystal", 30.5, 44.5], ["crystal", 26.5, 20.5], ["crystal", 42.5, 22.5],
    ["part", 9.4, 43.4], ["part", 9.2, 63.2],
    # the cave
    ["med", 3.8, 35.6], ["ammo", 3.8, 31.0], ["shells", 5.6, 28.8], ["bullets", 8.4, 28.8], ["cells", 9.6, 28.8], ["medkit", 6.0, 36.8], ["armor", 8.0, 36.8], ["grenades", 9.4, 36.8], ["fuel", 10.4, 30.0], ["bones", 8.0, 34.6], ["bones", 5.4, 32.0], ["hung", 7.4, 30.4],
    ["double", 6.4, 24.4], ["medkit", 4.8, 24.0], ["armor_big", 8.4, 24.0], ["cells", 8.4, 25.6],
    # the sea
    ["brazier", 12.8, 30.6], ["brazier", 12.8, 35.4], ["brazier", 46.8, 30.4], ["brazier", 46.8, 35.6],
    ["hunter", 24.6, 33.0, 180], ["checkpoint", 27.4, 34.6, 0], ["med", 27.4, 29.6], ["hunter", 31.6, 31.0, 180, "3"], ["shooter", 33.6, 32.6, 180], ["crawler", 21.6, 32.4, 180], ["crawler", 20.0, 33.6, 180, "3"], ["warder", 38.0, 32.6, 180], ["stalker", 28.6, 40.0, -90, "23"], ["caller", 29.0, 22.4, 90, "3"], ["sniper", 41.6, 23.4, 170, "3"], ["sniper", 39.6, 41.6, -170, "3"], ["moth", 22.0, 27.0, 180], ["moth", 34.0, 39.0, 180, "23"], ["burster", 42.0, 33.0, 180, "23"], ["brute", 45.4, 32.6, 180, "3a"], ["shooter", 16.6, 23.6, 0, "3"], ["crawler", 16.0, 41.0, -30, "3"], ["stalker", 41.0, 36.6, 180, "3"],
    ["medkit", 16.8, 23.0], ["shells", 14.6, 25.4], ["bullets", 41.4, 42.4], ["cells", 37.0, 22.8], ["medkit_small", 30.6, 26.6], ["medkit_small", 27.0, 38.6], ["medkit", 29.6, 34.8, "12"], ["fuel", 19.6, 41.6], ["grenades", 37.0, 41.0], ["armor", 19.4, 43.4], ["medkit", 42.2, 40.6], ["shells", 40.8, 38.4], ["bullets", 41.0, 27.6],
    ["barrel", 33.8, 29.6], ["barrel", 24.0, 35.4], ["canister", 43.0, 37.6], ["canister", 29.4, 35.4], ["bones", 28.4, 30.4], ["bones", 37.4, 33.6], ["bones", 15.6, 36.4], ["box", 31.4, 44.4, "cells"], ["box", 26.6, 26.4, "shells"],
    ["rage", 9.4, 41.2], ["medkit", 11.6, 41.0], ["bullets", 11.6, 43.4],
    # the cliffs
    ["key_red", 38.0, 6.6], ["brute", 34.8, 12.0, 160], ["lurker", 20.0, 8.0, 40], ["shooter", 42.8, 12.6, 160], ["caller", 42.6, 6.0, 160], ["warder", 30.6, 11.8, 90, "23"], ["moth", 29.0, 8.0, 90], ["sniper", 19.0, 5.0, 40, "23"], ["crawler", 24.0, 12.4, 60], ["crawler", 36.0, 11.0, 120],
    ["medkit", 18.8, 12.8], ["shells", 20.0, 12.8], ["bullets", 42.8, 10.0], ["cells", 24.0, 4.6], ["medkit", 34.6, 4.6], ["grenades", 22.6, 12.8], ["armor", 18.8, 8.0], ["barrel", 40.6, 12.8], ["canister", 23.6, 9.0], ["bones", 32.0, 12.4], ["bones", 41.6, 8.0],
    ["hunter", 46.0, 8.0, 180], ["stalker", 47.6, 9.0, 180], ["burster", 47.4, 7.8, 180, "23"], ["brute", 47.4, 9.8, 180, "3"],
    # the ossuary
    ["key_blue", 16.2, 58.6], ["brute", 42.0, 59.0, 180], ["stalker", 23.0, 62.6, 0], ["stalker", 36.0, 54.6, 180], ["burster", 23.6, 55.0, 0], ["burster", 36.6, 62.6, 180, "23"], ["warder", 18.4, 59.0, 0], ["hunter", 24.0, 60.8, 0], ["caller", 44.6, 54.6, 160], ["shooter", 17.0, 54.6, 30, "23"], ["crawler", 33.0, 62.6, 180], ["crawler", 28.0, 62.0, 90],
    ["medkit", 14.8, 60.6], ["medkit", 44.4, 62.8], ["shells", 44.6, 57.0], ["bullets", 22.4, 53.8], ["cells", 30.0, 64.2], ["fuel", 37.0, 64.2], ["medkit_small", 34.6, 54.0], ["grenades", 14.8, 56.0], ["shells", 17.4, 64.2], ["armor", 42.4, 53.8],
    ["brazier", 18.6, 55.0], ["brazier", 41.6, 63.6], ["brazier", 22.6, 58.6], ["brazier", 37.0, 58.6], ["hung", 24.0, 56.6], ["hung", 35.6, 61.0], ["bones", 30.0, 55.4], ["bones", 41.4, 60.4], ["bones", 16.0, 62.0], ["canister", 34.6, 64.0],
    ["hunter", 48.4, 58.0, 180], ["hunter", 49.6, 59.4, 180, "23"], ["warder", 48.6, 59.6, 180], ["crawler", 49.6, 57.8, 180],
    ["shield", 9.4, 61.6], ["medkit", 9.0, 64.0], ["bullets", 11.4, 64.0], ["cells", 11.4, 60.8],
    # between the gates: everything for what waits
    ["med", 56.0, 28.4], ["med", 56.0, 37.6], ["ammo", 56.0, 30.4], ["checkpoint", 53.0, 33.0, 0], ["armor_big", 50.2, 28.0], ["medkit", 51.6, 28.0], ["shells", 53.0, 28.0], ["bullets", 54.4, 28.0], ["cells", 51.6, 37.8], ["grenades", 53.0, 37.8], ["fuel", 54.4, 37.8], ["hunter", 54.8, 35.4, 180, "23"], ["warder", 54.8, 30.8, 180], ["hung", 51.2, 31.0], ["bones", 52.0, 35.6],
    ["rage", 51.4, 23.4], ["armor_big", 54.2, 23.4], ["medkit", 52.8, 22.9],
    # the throne
    ["lord", 80.0, 33.0, 180],
    ["shield", 67.0, 21.4], ["double", 67.0, 44.6], ["double", 76.6, 21.4], ["shield", 76.6, 44.6, "12"], ["rage", 69.4, 21.4, "12"],
    *[["brazier", x, z] for x in (81.4,) for z in (29.6, 36.4)], *[["brazier", 63.4, z] for z in (30.0, 36.0)],
    ["bones", 66.4, 30.0], ["bones", 75.0, 35.6], ["bones", 79.6, 27.0], ["bones", 68.8, 41.6], ["hung", 68.6, 35.8], ["hung", 77.0, 30.0],
    ["med", 58.8, 24.6], ["med", 58.8, 41.4], ["ammo", 58.8, 27.0], ["ammo", 58.8, 39.0],
    ["medkit", 66.4, 19.0], ["medkit", 66.4, 46.8], ["medkit", 77.4, 19.0], ["medkit", 77.4, 46.8, "12"], ["shells", 69.0, 19.0], ["fuel", 74.6, 19.0], ["fuel", 74.6, 46.8], ["shells", 69.0, 46.8], ["bullets", 75.8, 19.0], ["bullets", 75.8, 46.8], ["cells", 67.6, 19.0], ["cells", 67.6, 46.8], ["grenades", 80.0, 19.0], ["grenades", 80.0, 46.8], ["bullets", 64.0, 33.0], ["shells", 77.6, 33.0],
    ["canister", 66.6, 24.6], ["canister", 66.6, 40.6], ["canister", 77.4, 24.6], ["canister", 77.4, 40.6],
    ["hunter", 67.6, 12.6, 90], ["shooter", 76.0, 12.6, 90], ["crawler", 76.8, 13.4, 90], ["crawler", 68.6, 13.4, 90, "23"], ["warder", 76.0, 52.6, -90], ["hunter", 67.6, 52.4, -90], ["stalker", 68.6, 53.2, -90, "23"], ["crawler", 76.8, 52.0, -90],
]

lights = [
    {"at": [7.0, 3.8, 32.9], "color": "ff6a3a", "power": 14, "reach": 11, "fx": "flicker", "halo": 1.6},
    # the islands are lit from below, the paths by fires
    *[{"at": [x, 1.0, z], "color": "ff4c12", "power": 9, "reach": 12, "fx": "pulse"} for x, z in ((21, 28.5), (21, 37), (37.5, 28.5), (37.5, 37), (22.5, 42.5), (34, 24))],
    {"at": [28.8, 5.5, 33.0], "color": AMBER, "power": 11, "reach": 13, "extra": True},
    # the cliffs
    {"at": [29.0, 4.2, 8.0], "color": "ff4c12", "power": 10, "reach": 13, "fx": "pulse"}, {"at": [38.0, 8.6, 6.6], "to": [38.0, 3.5, 6.7], "color": "ffb070", "power": 26, "reach": 12, "beam": [0.3, 5.0, 0.3, 2.6, 0.0], **DOWN},
    {"at": [20.0, 6.4, 8.4], "color": "ff8a50", "power": 11, "reach": 11}, {"at": [42.0, 6.4, 10.0], "color": "ff8a50", "power": 11, "reach": 11},
    # the ossuary: cold, as if something of the ice were left
    *[{"at": [x, 0.8, 58.6], "color": COLD, "power": 14, "reach": 13, "halo": 1.4} for x in (17.0, 43.0)], {"at": [30.0, -1.6, 58.6], "color": "ff3a1a", "power": 7, "reach": 12, "fx": "fire"}, {"at": [29.0, 0.6, 54.4], "color": AMBER, "power": 9, "reach": 11, "halo": 1.4},
    {"at": [52.8, 4.8, 33.0], "color": "ff8a50", "power": 12, "reach": 11, "halo": 1.8},
    # the throne
    {"at": [72.0, 1.6, 33.0], "color": "ff4a14", "power": 14, "reach": 16, "fx": "fire", "shadow": True},
    *[{"at": [x, 6.0, z], "color": "ff7a3c", "power": 14, "reach": 17} for x in (62, 82) for z in (22, 44)],
    *[{"at": [72.0, 1.4, z], "color": "ff4c12", "power": 11, "reach": 14, "fx": "pulse"} for z in (17.5, 48.5)],
    {"at": [83.5, 9.0, 33.0], "to": [83.5, 1, 33.1], "color": "ff5030", "power": 34, "reach": 16, "beam": [0.4, 8, 0.4, 3.4, 0.0], **DOWN},
    {"at": [88.6, 3.0, 38.6], "color": COLD, "power": 9, "reach": 8, "extra": True},
]
props = [
    stain(POOL, 6.6, 0, 31.4, 1.9), *trail((6.8, 31.8), (10.8, 32.9)), stain(HAND, 11.0, 1.35, 31.0, 0.62, out=[-1, 0, 0], turn=0),
    stain(SOOT, 16.0, 0, 33.0, 2.2), stain(POOL, 28.0, 0, 33.4, 2.2), stain(SOOT, 32.0, 0, 30.4, 1.8), stain(SPLAT2, 44.0, 0, 31.4, 1.4), stain(POOL, 29.0, 0, 41.0, 1.8), stain(SPLAT, 29.4, 0, 24.0, 1.4), *trail((40.6, 32.8), (47.6, 32.9)),
    stain(SPLAT3, 38.0, 3.5, 6.4, 1.1), stain(POOL, 34.8, 3, 11.4, 1.7), stain(SOOT, 21.0, 3, 8.0, 1.8),
    stain(POOL, 30.0, -3, 54.8, 1.7), *trail((29.0, 54.6), (22.6, 58.0), (16.4, 58.6), y=-3), stain(SPLAT, 41.8, -3, 58.4, 1.3),
    stain(POOL, 53.0, 0.5, 33.2, 1.9), *trail((58.6, 33.0), (69.0, 33.0)), stain(POOL, 66.6, 0, 33.0, 2.6), stain(SOOT, 72.0, 0, 24.4, 2.4), stain(SOOT, 72.4, 0, 41.4, 2.4), stain(POOL, 78.0, 0, 33.6, 2.6),
    *[{"what": "steam", "at": [x, -0.4, z], "way": [0.1, 1.0, 0.1], "on": 1.5, "off": 3.4, "power": 3.4} for x, z in ((21.5, 29.5), (37.5, 36.4), (34.5, 26.0), (22.4, 40.6))],
    {"what": "vault", "box": [14, 53, 46, 65], "spring": -0.6, "top": 1.5, "ribs": [14, 21, 26, 34, 39, 46], "tex": "wall_nave"},
    *[{"what": "chain", "at": [x, y, z], "long": n, "hook": True} for x, y, z, n in ((24.0, 1.2, 56.6, 1.4), (35.6, 1.2, 61.0, 1.4), (51.2, 5.4, 31.0, 1.6), (53.6, 5.4, 36.0, 2.2))],
]

# the rooms that were there before: what belongs into them
things += [
    ["cocoon", 4.2, 29.0], ["cocoon", 8.6, 37.2], ["coffin", 17.0, 60.2, 90], ["coffin", 43.6, 60.0, 90], ["coffin", 30.0, 63.8, 0], ["cocoon", 22.0, 54.2], ["cocoon", 38.0, 54.2], ["cocoon", 19.0, 12.6],
    ["cocoon", 42.8, 5.0], ["cocoon", 49.5, 27.5], ["cocoon", 56.0, 36.8],
]

# the brood beside the cliffs: down through it one comes out by the sea of fire
legend.update({
    "α": {"floor": 3, "ceil": 9, "light": [0.85, 0.42, 0.36], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_hell", "ceil_tex": "wall_flesh", "riser": "wall_flesh"},
    "β": {"stairs": {"dir": "z-", "from": 0, "to": 3}, "ceil": 9, "light": [0.85, 0.4, 0.34], "wall": "wall_flesh", "floor_tex": "floor_hell", "ceil_tex": "wall_flesh", "riser": "wall_flesh"},
    "γ": {"floor": 0, "ceil": 7, "light": [0.85, 0.42, 0.36], "wall": "wall_flesh", "floor_tex": "floor_hell", "ceil_tex": "wall_flesh", "riser": "wall_flesh"},
    "δ": {"floor": -0.5, "ceil": 7, "light": [1.0, 0.35, 0.3], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "ichor", "ceil_tex": "wall_flesh", "hurt": 12, "riser": "wall_flesh"},
    "ε": {"floor": 2.5, "ceil": 9, "light": [1.0, 0.35, 0.3], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "ichor", "ceil_tex": "wall_flesh", "hurt": 12, "riser": "wall_flesh"},
})
rect("α", 2, 2, 15, 9)
rect("α", 16, 7, 17, 9)
rect("ε", 7, 4, 10, 6)
rect("β", 5, 10, 9, 15)
rect("γ", 2, 16, 17, 18)
rect("γ", 2, 19, 10, 21)
rect("δ", 3, 19, 5, 20)
rect("S", 14, 19, 17, 21)
rect("!", 18, 16, 18, 17)
rect("o", 19, 15, 24, 18)
things += [
    ["checkpoint", 16.0, 17.6, 90],
    ["cocoon", 3.4, 3.2], ["cocoon", 6.0, 2.8], ["cocoon", 12.2, 2.8], ["cocoon", 14.8, 4.4], ["cocoon", 3.2, 8.4], ["cocoon", 11.8, 8.8], ["cocoon", 2.5, 16.5], ["cocoon", 9.6, 20.8], ["cocoon", 10.2, 20.6], ["coffin", 13.0, 8.4, 0], ["coffin", 7.4, 20.6, 0], ["bones", 5.2, 6.6], ["bones", 12.4, 5.6], ["bones", 7.6, 17.2], ["bones", 13.0, 17.8], ["hung", 5.0, 4.8], ["hung", 12.6, 7.0], ["hung", 9.0, 17.0], ["brazier", 7.0, 20.4], ["brazier", 15.4, 2.7],
    ["lurker", 12.6, 4.6, 0], ["caller", 4.4, 7.4, 0], ["burster", 13.4, 7.2, 0], ["stalker", 7.4, 8.4, 0], ["hunter", 5.4, 17.4, -90], ["warder", 9.4, 18.4, -90], ["shooter", 3.2, 21.0, -90, "23"], ["burster", 14.0, 17.0, 180, "23"], ["brute", 7.2, 18.0, -90, "3"],
    ["medkit", 14.8, 2.8], ["shells", 9.4, 2.8], ["cells", 2.8, 5.8], ["armor", 2.8, 21.4], ["medkit", 10.4, 19.6], ["grenades", 13.0, 16.6], ["fuel", 6.0, 21.4], ["bullets", 15.6, 18.4],
    ["armor_big", 23.4, 17.4], ["rage", 21.4, 15.8], ["cells", 23.6, 15.8], ["grenades", 20.4, 18.2],
]
lights += [
    {"at": [8.9, 4.0, 5.4], "color": "ff2a18", "power": 9, "reach": 10, "fx": "pulse", "halo": 2.4}, {"at": [13.6, 6.6, 6.2], "color": "ff7a3a", "power": 8, "reach": 10, "halo": 2.2}, {"at": [3.8, 6.6, 7.0], "color": "b05cff", "power": 7, "reach": 9, "halo": 2.0},
    {"at": [7.0, 4.6, 17.4], "color": "ff5a2a", "power": 9, "reach": 11, "shadow": True, "halo": 2.4}, {"at": [4.6, 1.0, 20.0], "color": "ff2a18", "power": 5, "reach": 7, "fx": "pulse"}, {"at": [14.4, 4.4, 17.6], "color": "b05cff", "power": 7, "reach": 9, "halo": 2.0},
]
props += [stain(5, 12.2, 3, 5.4, 1.8), *trail((12.0, 6.4), (9.0, 8.4), (7.2, 10.0), y=3), stain(5, 8.0, 0, 17.4, 1.8), stain(3, 12.6, 0, 17.4, 1.2)]

# ---------- wider halls, round walls ----------
X, Z = m.grow({31: 6, 66: 4, 77: 4}, {10: 3, 30: 3, 35: 3, 60: 3}, things, lights, props)


def room(x0, z0, x1, z1, *radii, flat=False):
    """In the numbers of the old map."""
    x0, z0, x1, z1 = round(X(x0)), round(Z(z0)), round(X(x1 + 0.999) - 0.999), round(Z(z1 + 0.999) - 0.999)
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


for old, new, box in (("H", "S", (12, 20, 47, 45)), ("H", "u", (18, 4, 43, 13)), ("P", "O", (14, 53, 45, 64)), ("P", "y", (58, 16, 85, 49))):
    m.swap(old, new, (round(X(box[0])), round(Z(box[1])), round(X(box[2])), round(Z(box[3]))))
room(12, 20, 47, 45, 0, 9, 9, 0)
room(58, 16, 85, 49, 6, 6, 6, 6)
room(2, 2, 15, 9, 3, 0, 0, 3)
mx, mz = X(72.0), Z(32.0) + 1.0
m.swap("z", "y", (int(mx) - 4, int(mz) - 4, int(mx) + 4, int(mz) + 4))
m.pool(mx, mz, 3.0, "z", "y")  # wider than this it leaves no room to go round the lord
sx = X(28.0) + 3.6
for x, z, r in ((25.8, 30.4, 1.6), (33.2, 35.2, 1.6), (44.0, 28.8, 1.4), (45.0, 37.2, 1.4), (23.8, 35.9, 1.1)):
    m.column(X(x), Z(z), r, legend, "H", "wall_hell")
m.pool(sx, mz, 2.7, "l", "S")  # fire breaks through the middle island
for x, z in ((65.0, 24.0), (65.0, 42.0), (79.0, 24.0), (79.0, 42.0), (72.0, 20.8), (72.0, 45.2)):
    m.column(X(x), Z(z), 1.45, legend, "P", "wall_nave")
ox, oz = 33.0, 69.5
things += [
    # the sea
    *[["brazier", sx + a * 3.3, mz + b * 3.3] for a in (-1, 1) for b in (-1, 1)], ["statue", X(31.0) + 5.0, Z(30.0)], ["bones", X(31.0) + 4.0, Z(34.6)], ["crawler", X(31.0) + 4.6, Z(32.6), 180], ["shooter", X(31.0) + 3.0, Z(29.8), 180, "23"], ["hunter", X(31.0) + 2.6, Z(22.6), 90], ["crawler", X(31.0) + 2.6, Z(42.4), -90, "23"], ["medkit", X(31.0) + 3.4, Z(20.8)], ["shells", X(31.0) + 3.4, Z(44.8)],
    # the cliffs
    ["crawler", X(31.0) + 2.0, Z(12.4), 90], ["cocoon", X(31.0) + 0.6, Z(4.8)], ["bones", X(31.0) + 3.4, Z(12.0)], ["shells", X(31.0) - 1.0, Z(4.7)],
    # the ossuary
    ["coffin", ox - 3.8, Z(54.4), 0], ["coffin", ox + 3.8, Z(54.4), 0], ["coffin", ox - 4.6, Z(63.6), 0], ["coffin", ox + 4.6, Z(63.6), 0], ["crawler", ox + 0.4, Z(62.6), 0], ["lurker", ox + 11.0, Z(55.0), 180, "23"], ["medkit_small", ox, Z(54.0)],
    # the throne
    ["statue", X(60.6), Z(30.4)], ["statue", X(60.6), Z(35.8)], ["bones", mx + 6.4, mz + 3.0], ["bones", mx - 7.0, mz - 3.4], ["cells", mx - 6.6, mz + 0.4], ["medkit", mx + 6.8, mz - 0.6], ["medkit", X(64.6), Z(33.0) + 9.0], ["shield", X(64.6), Z(33.0) - 8.0], ["cocoon", X(84.6), Z(28.0)], ["cocoon", X(85.4), Z(41.6)],
]
props = [p for p in props if p["what"] != "vault"]
props += [
    {"what": "vault", "box": [X(14), Z(53), X(46), Z(65)], "spring": -0.6, "top": 1.5, "ribs": [14, 20, 26, 33, 39, 46, 52], "tex": "wall_nave"},
    *[{"what": "kerb", "at": [q[0], 0, q[1]]} for q in m.pools],
]
lights += [
    {"at": [sx, 1.0, mz], "color": "ff4c12", "power": 9, "reach": 12, "fx": "fire"}, {"at": [X(31.0) + 4.0, 5.5, mz], "color": AMBER, "power": 9, "reach": 13},
    {"at": [X(31.0) + 2.0, 6.4, Z(12.0)], "color": "ff8a50", "power": 10, "reach": 12}, {"at": [mx, 9.0, mz], "color": "ff5030", "power": 14, "reach": 18},
    *[{"at": [ox + a * 7.4, -1.8, oz], "color": "ff3a1a", "power": 5, "reach": 8, "fx": "fire"} for a in (-1, 1)],
]

# ---------- a place one remembers ----------
things = [["skulls", *t[1:]] if t[0] == "box" else t for t in things if t[0] != "crystal"]  # neither ice nor crates of ours
OUT = [("coffin", 7.4, 23.6), ("cocoon", 9.6, 23.8)]
same = lambda t, q: t[0] == q[0] and abs(t[1] - q[1]) < 0.3 and abs(t[2] - q[2]) < 0.3  # noqa: E731
for q in OUT:
    if not any(same(t, q) for t in things):
        print("NOT THERE:", q)
things = [t for t in things if not any(same(t, q) for q in OUT)]
things += [  # they got this far
    ["soldier_back", 19.4, 38.0, "scrap", 100], ["soldier_half", 37.6, 38.4, "shells", 80], ["soldier_headless", 50.2, 38.2, "scrap", 270], ["soldier_face", 29.6, 15.4, "bullets", 20], ["soldier_back", 13.2, 22.8 - 1.6, "", 60],
    ["soldier_sits", 58.8, 47.3, "scrap", 180], ["soldier_back", 28.8, 72.6, "shells", 40], ["soldier_half", 47.0, 65.6, "", 130], ["doctor_back", 7.4, 21.8, "", 300],
]
lights += [
    {"at": [49.0, 2.6, 39.0], "color": "ff5a1c", "power": 7, "reach": 10, "fx": "fire"}, {"at": [96.0, 4.4, 39.0], "color": "ff5a1c", "power": 12, "reach": 11, "fx": "fire"},
    {"at": [7.0, 2.6, 21.6], "color": "ff7a3a", "power": 6, "reach": 8, "fx": "flicker"},
]
props += [stain(POOL, 49.6, 0, 39.0, 2.0), *trail((38.0, 39.6), (43.0, 39.2), (49.0, 39.0)), stain(POOL, 7.4, 0, 22.0, 1.5)]

# ---------- 28.12.2026: laid out anew, in the numbers of the new map; the sea, the cave of flesh and the throne stay ----------
AWAY = ((2, 25, 10.9, 54.5), (18, 3, 54.9, 16.9), (13, 61, 57, 77), (55, 24, 62.9, 48))  # what lay here is gone: x0, z0, x1, z1
gone = lambda x, z: any(a <= x <= c and b <= z <= d for a, b, c, d in AWAY)  # noqa: E731
things = [t for t in things if not gone(t[1], t[2])]
lights = [q for q in lights if not gone(q["at"][0], q["at"][2])]
props = [q for q in props if q["what"] != "vault" and not ("at" in q and gone(q["at"][0], q["at"][2]))]
for x0, z0, x1, z1 in ((3, 30, 10, 46), (18, 4, 49, 16), (14, 62, 51, 76), (55, 28, 62, 47), (55, 24, 62, 29)):
    rect("#", x0, z0, x1, z1)
legend.update({
    "π": {"floor": 0, "ceil": 3.4, "light": [0.5, 0.4, 0.42], **ROCK},  # the way of the names
    "ρ": {"floor": 0, "ceil": 4.2, "light": [0.62, 0.48, 0.48], **ROCK},  # where the twelve made their last camp
    "σ": {"floor": -3, "ceil": 1.6, "light": [0.66, 0.52, 0.48], **BONES},
    "τ": {"floor": 3, "ceil": 8.5, "light": [0.78, 0.46, 0.42], **FLESH},
})
# it begins quietly: one falls out of the ice, walks past the names, sits at the last fire
rect("a", 2, 49, 6, 54)
rect("d", 4, 48, 5, 48)
rect("π", 3, 42, 6, 47)
rect("d", 4, 41, 5, 41)
rect("ρ", 2, 31, 10, 40)
rect("!", 6, 30, 7, 30)
# the cliffs: the scales, a bridge over the fire, the cave the watchers come from
rect("τ", 18, 5, 25, 16)
rect("u", 26, 13, 26, 15)
rect("L", 27, 4, 38, 11)
rect("u", 27, 12, 38, 16)
rect("u", 31, 5, 34, 8)
rect("u", 32, 9, 33, 11)
rect("u", 39, 13, 39, 15)
rect("u", 40, 4, 49, 16)
rect("U", 43, 5, 46, 8)
rect("[", 50, 8, 50, 9)
rect("M", 51, 7, 54, 13)
# the ossuary: the well in the middle, west of it the crypt, east the workshop
rect("O", 25, 62, 38, 76)
rect("O", 24, 68, 24, 70)
rect("σ", 14, 63, 23, 75)
rect("&", 13, 74, 13, 75)
rect("O", 39, 68, 39, 70)
rect("σ", 40, 63, 51, 75)
rect("{", 52, 66, 52, 67)
# between the gates
rect("r", 55, 33, 62, 44)
rect("%", 58, 32, 59, 32)
rect("q", 56, 27, 61, 31)
for box, *radii in (((2, 31, 10, 40), 3, 2, 0, 2), ((18, 5, 25, 16), 0, 2, 0, 3), ((40, 4, 49, 16), 0, 0, 4, 0), ((25, 62, 38, 76), 0, 0, 3, 3), ((14, 63, 23, 75), 3, 0, 0, 0), ((40, 63, 51, 75), 0, 0, 3, 0), ((55, 33, 62, 44), 2, 2, 2, 2)):
    x0, z0, x1, z1 = box
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii), box, legend)
m.pool(32.0, 71.0, 2.9, "j", "O")
props.append({"what": "kerb", "at": [32.0, 0, 71.0]})
things += [
    # out of the ice, the way of the names
    ["med", 2.3, 53.0], ["bones", 5.8, 53.6], ["shells", 6.2, 50.2], ["soldier_back", 3.6, 50.6, "scrap", 100],
    ["names", 3.42, 44.6, "names", 90], ["skulls", 6.6, 43.0, ""], ["candles", 3.4, 46.6], ["candles", 3.4, 42.8],
    # the last camp of the twelve
    ["soldier_sits", 2.4, 36.4, "note:note_camp_last", 90], ["soldier_sits", 10.4, 36.0, "shells", 270], ["soldier_face", 7.6, 38.6, "scrap", 200], ["doctor_back", 8.4, 33.6, "", 40], ["brazier", 5.6, 35.6], ["terminal", 2.5, 33.6, "hell1"], ["ammo", 9.6, 31.4], ["helmets", 7.0, 40.5, 180], ["bags", 8.2, 31.7], ["radio", 8.6, 40.3, ""], ["medkit", 9.8, 34.6], ["armor", 6.8, 32.4], ["bullets", 3.0, 38.4], ["cells", 9.8, 32.8], ["grenades", 6.6, 39.8], ["fuel", 2.8, 35.0],
    ["rage", 9.4, 50.2], ["part", 9.4, 52.4],  # the secret off the sea
    ["double", 6.4, 27.4], ["medkit", 4.8, 27.0], ["armor_big", 8.4, 27.0], ["cells", 8.4, 28.6],
    # the cliffs: where hearts were weighed
    ["key_red", 44.8, 6.6], ["brute", 42.0, 13.6, 160], ["warder", 47.6, 11.0, 160], ["caller", 47.8, 6.0, 160], ["shooter", 41.6, 9.6, 180, "23"], ["sniper", 48.2, 14.0, 170, "23"], ["soldier_half", 45.0, 12.8, "shells", 40], ["medkit", 41.0, 5.0], ["bullets", 48.6, 12.4], ["bones", 42.0, 11.4], ["brazier", 41.2, 7.2], ["brazier", 48.4, 5.0],
    ["checkpoint", 29.0, 14.6, -90], ["moth", 36.6, 8.0, 90], ["crawler", 36.6, 14.4, 180], ["crawler", 27.8, 15.6, 60, "r"], ["armor", 31.8, 5.8], ["cells", 34.2, 5.8], ["grenades", 34.2, 7.8], ["shells", 37.8, 15.8], ["bones", 35.0, 13.2],
    ["lurker", 20.4, 12.0, 0], ["stalker", 23.8, 7.0, 90], ["crawler", 19.6, 15.0, 0, "23"], ["medkit", 18.8, 10.2], ["shells", 24.6, 15.8], ["bones", 22.6, 14.8], ["cocoon", 19.0, 13.0], ["cocoon", 25.0, 9.0], ["cocoon", 22.6, 5.8],
    ["hunter", 52.0, 9.0, 180], ["stalker", 53.6, 10.0, 180], ["burster", 53.4, 8.6, 180, "23"], ["brute", 53.0, 11.6, 180, "3"],
    # the ossuary: the well
    ["warder", 36.4, 72.0, -120], ["hunter", 27.0, 73.0, -60], ["crawler", 36.6, 65.0, 180], ["crawler", 27.0, 67.0, 90, "23"], ["burster", 34.6, 75.4, -90, "23"], ["medkit", 26.0, 75.2], ["shells", 37.8, 63.0], ["bones", 30.0, 66.4], ["soldier_back", 28.8, 66.6, "shells", 40], ["brazier", 26.6, 63.8], ["brazier", 38.0, 74.2],
    # the crypt, somebody lies there who still waits
    ["key_blue", 15.8, 69.4], ["stalker", 21.6, 65.0, 0], ["caller", 16.0, 73.0, 0], ["hunter", 22.0, 73.4, -60], ["shooter", 15.4, 66.0, 40, "23"], ["coffin", 18.4, 66.6, 0], ["coffin", 19.6, 72.0, 0], ["coffin", 21.4, 69.0, 90], ["candles", 14.8, 68.0], ["candles", 14.8, 70.8], ["medkit", 23.0, 63.8], ["armor", 14.8, 74.6], ["cells", 22.8, 75.2], ["statue", 20.4, 63.4],
    ["shield", 9.4, 73.6], ["medkit", 9.0, 76.0], ["bullets", 11.4, 76.0], ["cells", 11.4, 72.8],
    # the workshop: they join together what fits
    ["brute", 47.0, 70.0, 180], ["lurker", 49.8, 74.0, 180, "23"], ["crawler", 42.0, 74.4, 0], ["burster", 49.6, 64.4, 160], ["crawler", 44.0, 64.4, 180, "r"], ["medkit", 50.6, 72.4], ["shells", 40.8, 65.6], ["bullets", 45.4, 75.2], ["fuel", 48.0, 75.2], ["medkit_small", 41.0, 75.0], ["doctor_nailed", 46.0, 63.2, "note:note_joiner", 0], ["soldier_half", 43.0, 71.4, "", 130], ["brazier", 50.8, 69.4],
    ["hunter", 54.4, 66.0, 180], ["hunter", 55.6, 67.6, 180, "23"], ["warder", 54.6, 68.4, 180], ["crawler", 55.6, 69.8, 180],
    # between the gates: everything for what waits; its heart beats here
    ["terminal", 55.6, 36.0, "hell2"], ["med", 62.4, 35.4], ["med", 62.4, 42.6], ["ammo", 62.4, 36.4], ["checkpoint", 59.6, 39.0, 0], ["armor_big", 57.0, 34.0], ["medkit", 60.8, 34.0], ["shells", 57.0, 43.8], ["bullets", 58.4, 43.8], ["cells", 59.8, 43.8], ["grenades", 61.0, 43.8], ["fuel", 56.0, 42.4], ["warder", 61.0, 36.8, 180], ["hunter", 61.0, 41.0, 180, "23"], ["soldier_sits", 55.4, 41.0, "scrap", 90], ["cocoon", 56.0, 43.4],
    ["rage", 57.4, 29.4], ["armor_big", 60.2, 29.4], ["medkit", 58.8, 28.4],
]
lights += [
    {"at": [4.4, 3.6, 51.0], "color": COLD, "power": 9, "reach": 9, "halo": 1.4, "fx": "flicker"}, {"at": [4.8, 2.9, 44.6], "color": "ff8a50", "power": 6, "reach": 7, "fx": "fire", "halo": 1.0},
    {"at": [5.6, 2.4, 35.6], "color": "ff7a3a", "power": 13, "reach": 10, "fx": "fire", "shadow": True}, {"at": [9.4, 3.4, 38.4], "color": AMBER, "power": 5, "reach": 7, "halo": 1.0},
    {"at": [33.0, 4.0, 8.0], "color": "ff4c12", "power": 11, "reach": 13, "fx": "pulse"}, {"at": [32.6, 7.4, 14.0], "color": "ff8a50", "power": 11, "reach": 11}, {"at": [44.8, 8.8, 6.6], "to": [44.8, 3.5, 6.7], "color": "ffb070", "power": 28, "reach": 12, "beam": [0.3, 5.0, 0.3, 2.6, 0.0], **DOWN}, {"at": [45.0, 7.0, 13.0], "color": "ff8a50", "power": 12, "reach": 11},
    {"at": [21.6, 7.2, 8.4], "color": "b05cff", "power": 9, "reach": 10, "halo": 1.6}, {"at": [21.8, 5.2, 13.0], "color": "ff3a20", "power": 9, "reach": 9, "fx": "pulse"},
    {"at": [28.8, 0.8, 64.4], "color": AMBER, "power": 11, "reach": 10, "halo": 1.4}, {"at": [32.0, -1.6, 71.0], "color": "ff3a1a", "power": 9, "reach": 11, "fx": "fire"},
    {"at": [18.6, 0.9, 69.4], "color": COLD, "power": 15, "reach": 12, "halo": 1.4, "shadow": True}, {"at": [45.4, 0.9, 69.4], "color": AMBER, "power": 15, "reach": 12, "halo": 1.4, "shadow": True}, {"at": [49.4, 0.2, 65.0], "color": "ff3a1a", "power": 6, "reach": 8, "fx": "pulse"},
    {"at": [59.0, 4.8, 39.0], "color": "ff8a50", "power": 12, "reach": 11, "halo": 1.8},
]
props += [
    stain(SPLAT, 3.6, 0, 50.4, 1.3), *trail((4.0, 50.0), (4.8, 46.0), (5.2, 41.0)), stain(HAND, 7.0, 1.4, 44.6, 0.62, out=[-1, 0, 0], turn=0), stain(POOL, 7.6, 0, 38.2, 1.8), stain(SOOT, 5.6, 0, 35.6, 1.8), stain(SPLAT2, 8.4, 0, 33.4, 1.2),
    stain(POOL, 44.8, 3, 11.0, 1.6), *trail((44.9, 12.4), (42.4, 14.0), (36.0, 14.2), y=3), stain(SPLAT3, 21.6, 3, 11.4, 1.6), stain(SOOT, 35.0, 3, 14.6, 1.6),
    stain(POOL, 29.0, -3, 66.4, 1.7), *trail((28.8, 67.0), (25.0, 69.2), (18.0, 69.4), y=-3), stain(SPLAT, 45.0, -3, 68.6, 1.5), stain(POOL, 46.0, -3, 64.6, 1.3), stain(SPLAT2, 42.6, -3, 72.0, 1.2),
    stain(POOL, 58.0, 0.5, 40.6, 1.6),
    {"what": "vault", "box": [25, 62, 39, 77], "spring": -0.6, "top": 1.5, "ribs": [25, 29.7, 34.3, 39], "tex": "wall_nave"}, {"what": "vault", "box": [14, 63, 24, 76], "spring": -0.6, "top": 1.5, "ribs": [14, 19, 24], "tex": "wall_nave"}, {"what": "vault", "box": [40, 63, 52, 76], "spring": -0.6, "top": 1.5, "ribs": [40, 46, 52], "tex": "wall_nave"},
    *[{"what": "chain", "at": [x, y, z], "long": n, "hook": True} for x, y, z, n in ((43.4, 1.0, 66.2, 1.5), (48.2, 1.0, 72.0, 1.3), (57.2, 5.4, 37.0, 1.6), (60.4, 5.4, 41.6, 2.0), (21.0, 8.3, 9.6, 2.4), (23.4, 8.3, 12.6, 1.8))],
]

# ---------- 28.12.2026: twice as large, nothing of the old moves: the road of bones east of the cliffs, the way of the condemned,
# the field of fire with its lever, the pit whose floor belongs to the horned ----------
m.grid += [["#"] * m.w for _ in range(44)]
m.h = len(m.grid)
HOLE = {**ROCK, "ceil_tex": "sky"}
legend.update({
    "к": {"floor": -3, "ceil": 0.6, "light": [0.66, 0.46, 0.42], **ROCK},
    "т": {**DOOR, "floor": -3, "door": {"to": -0.4, "speed": 4, "wait": 3.5}},
    "ф": {"floor": -3, "ceil": 11, "light": [1.0, 0.6, 0.5], **HOLE}, "ж": {"floor": -3.5, "ceil": 11, **HOLE, **FIRE},
    "л": {"floor": -3, "ceil": 2.2, "light": [0.86, 0.46, 0.4], **FLESH},
    "й": {"solid": True, "wall": "wall_switch", "switch": {"id": "pit", "say": "ЯМА ОТКРЫТА"}},
    "ю": {**shut(-3, "pit"), "door": {"to": -0.4, "speed": 1.6, "wait": 1e9, "trap": "pit", "shown": True}},
    "э": shut(-3, "key_blue"),
    "я": {"floor": -3, "ceil": 11, "light": [0.98, 0.6, 0.52], **HOLE}, "Я": {"floor": -5, "ceil": 11, "light": [1.1, 0.62, 0.5], **HOLE},
    **{k: {"stairs": {"dir": way, "from": -3, "to": -5}, "ceil": 11, "light": [1.0, 0.6, 0.5], **HOLE} for k, way in (("ч", "z+"), ("ц", "z-"), ("ш", "x+"), ("щ", "x-"))},
})
# the road of bones
rect("u", 50, 4, 55, 5)
rect("u", 56, 2, 104, 12)
rect("L", 63, 2, 67, 12)
rect("u", 63, 6, 67, 8)
rect("L", 79, 2, 84, 12)
rect("u", 79, 3, 84, 5)
rect("u", 79, 9, 84, 11)
rect("L", 94, 2, 96, 12)
rect("u", 94, 5, 96, 9)
rect("U", 99, 5, 103, 9)
m.carve(rounded(56, 2, 105, 13, 0, 4, 4, 3), (56, 2, 104, 12), legend)
for x, z, r in ((73.0, 4.6, 1.2), (74.6, 9.8, 1.2), (89.4, 7.0, 1.4)):
    m.column(x, z, r, legend, "H", "wall_hell")
# the way of the condemned
rect("σ", 45, 76, 46, 76)
rect("т", 45, 77, 46, 77)
rect("к", 43, 78, 63, 81)
# the field of fire
rect("ф", 64, 66, 104, 100)
rect("ж", 74, 66, 78, 100)
rect("ф", 74, 70, 78, 71)
rect("ф", 74, 78, 78, 81)
rect("ф", 74, 92, 78, 94)
rect("ж", 79, 83, 104, 86)
rect("ф", 86, 83, 89, 86)
rect("ф", 100, 83, 102, 86)
m.carve(rounded(64, 66, 105, 101, 7, 8, 8, 7), (64, 66, 104, 100), legend)
for x, z, r in ((69.0, 74.0, 1.5), (69.6, 90.0, 1.4), (84.0, 72.6, 1.4), (96.0, 76.0, 1.7), (84.6, 93.0, 1.5), (97.0, 92.4, 1.4)):
    m.column(x, z, r, legend, "H", "wall_hell")
# where the chains are pulled, and the kitchen beside it
rect("т", 93, 101, 94, 101)
rect("к", 93, 102, 94, 102)
rect("л", 84, 103, 103, 113)
rect("й", 100, 102, 100, 102)
rect("т", 82, 107, 82, 108)
rect("л", 83, 107, 83, 108)
rect("л", 69, 104, 81, 113)
m.carve(rounded(84, 103, 104, 114, 0, 0, 3, 3), (84, 103, 103, 113), legend)
m.carve(rounded(69, 104, 82, 114, 3, 0, 0, 3), (69, 104, 81, 113), legend)
# the pit
rect("я", 18, 84, 60, 118)
rect("Я", 28, 94, 50, 108)
rect("ч", 37, 94, 40, 98)
rect("ц", 37, 104, 40, 108)
rect("ш", 28, 99, 32, 102)
rect("щ", 46, 99, 50, 102)
rect("ю", 47, 82, 48, 82)
rect("я", 47, 83, 48, 83)
m.carve(rounded(18, 84, 61, 119, 9, 9, 9, 9), (18, 84, 60, 118), legend)
for x, z in ((25.0, 93.0), (54.0, 93.0), (25.0, 110.0), (54.0, 110.0), (39.0, 88.6), (39.0, 114.0)):
    m.column(x, z, 1.5, legend, "H", "wall_hell")
# out of the pit to the crypt, when the card is taken
rect("э", 17, 100, 17, 101)
rect("к", 10, 98, 16, 101)
rect("к", 10, 79, 12, 97)
rect("к", 13, 79, 18, 80)
rect("к", 17, 76, 18, 78)

things = [t for t in things if t[0] not in ("key_red", "key_blue")]
things += [
    ["rage", 44.8, 6.6, "12"], ["grenades", 44.8, 7.4], ["shield", 15.8, 69.4, "12"], ["cells", 15.0, 69.0],
    # the road of bones
    ["key_red", 101.4, 7.2], ["checkpoint", 58.6, 5.0, 0], ["warder", 70.6, 7.0, 180], ["hunter", 76.8, 4.0, 180], ["shooter", 76.6, 10.8, 180], ["moth", 81.4, 7.0, 180], ["crawler", 87.0, 10.6, 180], ["stalker", 91.6, 4.0, 180], ["brute", 98.0, 7.0, 180], ["caller", 103.0, 4.0, 180], ["burster", 87.0, 3.6, 180, "23"], ["sniper", 103.2, 10.4, 180, "23"], ["hunter", 60.4, 10.6, 180, "r"], ["lurker", 69.6, 11.0, 180, "3"],
    ["medkit", 60.0, 3.2], ["shells", 61.6, 11.4], ["bullets", 71.2, 3.2], ["medkit", 77.6, 11.8], ["cells", 87.4, 11.8], ["armor", 92.6, 11.4], ["fuel", 87.6, 2.7], ["medkit", 98.0, 11.4], ["grenades", 98.0, 2.8],
    ["soldier_crawls", 69.4, 5.0, "note:note_hell_road", 180], ["soldier_kneels", 92.0, 9.6, "scrap", 180], ["soldier_horned", 60.4, 7.2, 200], ["soldier_horned", 87.4, 6.0, 160], ["soldier_walled", 72.6, 7.6, 180], ["bones", 85.8, 10.0], ["bones", 71.0, 9.4],
    # the way of the condemned
    ["warder", 60.0, 79.8, 180], ["crawler", 53.0, 79.0, 180, "r"], ["medkit", 43.6, 81.2], ["shells", 62.6, 78.7], ["checkpoint", 62.0, 80.6, 0], ["soldier_kneels", 55.4, 80.9, "scrap", 270], ["soldier_curled", 58.2, 80.9, "", 60],
    # the field of fire
    ["hunter", 71.0, 70.0, 90], ["hunter", 71.6, 95.0, -90], ["shooter", 81.6, 79.8, 180], ["warder", 87.6, 80.0, 180], ["brute", 98.0, 80.4, 180], ["moth", 80.0, 75.0, 180], ["moth", 90.0, 90.0, 180], ["caller", 101.0, 75.0, 180], ["stalker", 90.4, 70.0, 150], ["crawler", 87.6, 88.6, -90], ["lurker", 101.6, 89.6, 180], ["shooter", 91.4, 97.0, -90], ["burster", 81.0, 96.6, 180, "23"], ["sniper", 98.4, 70.4, 160, "23"], ["warder", 82.0, 88.6, 180, "3"], ["hunter", 95.0, 88.6, 180, "3"], ["crawler", 66.6, 87.0, 0, "r"],
    ["medkit", 66.0, 74.4], ["shells", 66.0, 91.6], ["bullets", 72.8, 98.4], ["medkit", 88.0, 68.0], ["cells", 81.0, 69.0], ["armor", 103.4, 78.0], ["grenades", 103.0, 81.6], ["fuel", 80.6, 90.4], ["medkit", 98.6, 97.0], ["shells", 87.0, 98.4], ["double", 92.0, 73.4], ["bullets", 103.4, 89.6],
    ["soldier_horned", 71.6, 77.0, 200], ["soldier_horned", 81.0, 82.0, 150], ["soldier_horned", 92.6, 81.8, 190], ["soldier_horned", 88.0, 94.0, 260], ["soldier_walled", 71.8, 84.6, 200], ["soldier_walled", 92.0, 77.0, 170], ["soldier_walled", 90.4, 91.4, 250], ["soldier_curled", 82.4, 74.8, "scrap", 60], ["medic_limbless", 100.6, 87.8, "med", 40], ["soldier_crawls", 80.6, 80.4, "note:note_hell_field", 180], ["bones", 86.0, 76.0], ["bones", 95.4, 96.8],
    # where the chains are pulled
    ["brute", 96.4, 109.6, -90], ["hunter", 88.0, 110.4, -60], ["lurker", 101.8, 111.0, -90, "23"], ["crawler", 90.4, 107.0, -90, "c"], ["shooter", 86.0, 105.0, 0, "23"], ["medkit", 85.0, 112.0], ["shells", 102.6, 105.4], ["bullets", 97.0, 104.0], ["armor", 89.0, 112.8], ["medic_grown", 87.4, 113.4, 180], ["medic_grown", 99.0, 113.4, 180], ["soldier_kneels", 99.0, 105.6, "note:note_hell_lever", 290], ["checkpoint", 95.6, 104.4, -90],
    ["burster", 73.0, 111.0, 0], ["stalker", 78.6, 105.6, 90], ["crawler", 71.4, 106.0, 0, "r"], ["medkit", 80.6, 112.6], ["fuel", 72.0, 112.8], ["cells", 80.8, 105.0], ["armor_big", 70.4, 108.8], ["soldier_headless", 77.8, 111.4, "scrap", 60],
    # the pit
    ["key_blue", 39.0, 101.0], ["brute", 33.6, 103.6, 0], ["warder", 44.6, 97.0, 180], ["hunter", 43.0, 104.8, -90], ["crawler", 34.4, 97.0, 90], ["hunter", 52.6, 88.8, 180], ["shooter", 24.0, 102.0, 0], ["shooter", 57.0, 102.0, 180], ["stalker", 30.4, 112.4, -60], ["stalker", 47.6, 113.0, -120], ["caller", 36.4, 116.4, -90], ["moth", 39.0, 92.0, 90], ["burster", 30.0, 88.6, 60], ["lurker", 21.0, 97.6, 0, "23"], ["warder", 48.4, 110.6, -120, "23"], ["brute", 45.6, 101.0, 180, "3"], ["sniper", 57.4, 108.6, 180, "3"],
    ["medkit", 20.4, 94.4], ["medkit", 58.6, 97.4], ["shells", 28.6, 86.2], ["bullets", 49.8, 116.6], ["cells", 28.8, 116.6], ["grenades", 58.6, 105.4], ["fuel", 20.2, 107.2], ["armor", 43.0, 85.0], ["medkit", 42.0, 117.6], ["double", 39.0, 111.0], ["shield", 34.0, 85.0], ["checkpoint", 47.8, 85.6, 90],
    ["soldier_curled", 51.4, 97.4, "note:note_hell_pit", 20], ["soldier_half", 30.0, 105.2, "shells", 70], ["soldier_crawls", 33.6, 91.4, "scrap", 250], ["soldier_kneels", 44.6, 114.6, "", 260], ["bones", 36.0, 106.4], ["bones", 42.0, 96.0], ["bones", 52.6, 104.6],
    # the way back
    ["medkit", 10.6, 81.0], ["shells", 10.6, 83.0], ["hunter", 11.4, 80.2, 90, "d"], ["warder", 11.4, 90.0, 90], ["soldier_sits", 10.35, 87.0, "scrap", 90],
]
lights += [
    *[{"at": [x, 4.4, z], "color": "ff4c12", "power": 10, "reach": 12, "fx": "pulse"} for x, z in ((65.5, 4.0), (81.5, 7.0), (95.5, 10.6))], *[{"at": [x, 6.6, z], "color": "ff8a50", "power": 12, "reach": 13} for x, z in ((59.6, 7.4), (72.0, 7.2), (88.6, 9.8))], {"at": [101.4, 8.8, 7.2], "to": [101.4, 3.5, 7.3], "color": "ffb070", "power": 28, "reach": 12, "beam": [0.3, 5.0, 0.3, 2.6, 0.0], **DOWN},
    *[{"at": [x, 0.0, 79.9], "color": c, "power": 8, "reach": 9, "halo": 1.4, **more} for x, c, more in ((46.0, COLD, {}), (53.0, "ff7a3a", {"fx": "flicker"}), (60.0, AMBER, {}))],
    *[{"at": [x, -1.6, z], "color": "ff4c12", "power": 10, "reach": 13, "fx": "pulse"} for x, z in ((76.5, 74.6), (76.5, 87.0), (94.6, 84.6), (83.0, 84.6), (76.5, 97.4))], *[{"at": [x, 2.4, z], "color": "ff8a50", "power": 14, "reach": 15} for x, z in ((69.0, 80.0), (84.0, 78.0), (97.6, 72.0), (90.0, 94.6), (69.0, 95.4), (101.0, 95.0))],
    {"at": [88.6, 0.8, 108.0], "color": "ff3a20", "power": 12, "reach": 12, "halo": 1.6, "fx": "pulse"}, {"at": [98.6, 0.8, 108.6], "color": "ff8a50", "power": 13, "reach": 12, "halo": 1.6, "shadow": True}, {"at": [75.0, 0.8, 108.6], "color": AMBER, "power": 13, "reach": 12, "halo": 1.6},
    {"at": [39.0, 8.6, 101.0], "to": [39.0, -5, 101.1], "color": "ff6a3a", "power": 60, "reach": 22, "shadow": True, "beam": [0.5, 13.0, 0.5, 5.0, 0.0], **DOWN}, *[{"at": [x, 1.8, z], "color": c, "power": 16, "reach": 16} for x, z, c in ((28.0, 90.0, "ff8a50"), (50.0, 90.0, "ff8a50"), (28.0, 112.0, "ff5a30"), (50.0, 112.0, "ff8a50"), (21.6, 101.4, COLD), (56.6, 101.4, COLD))], *[{"at": [x, -3.4, z], "color": "ff4c12", "power": 8, "reach": 9, "fx": "fire"} for x in (30.4, 47.8) for z in (96.2, 106.0)],
    {"at": [12.8, 0.0, 99.6], "color": COLD, "power": 8, "reach": 9, "halo": 1.4, "fx": "flicker"}, {"at": [11.4, 0.0, 88.0], "color": "ff7a3a", "power": 8, "reach": 10, "halo": 1.4}, {"at": [14.0, 0.0, 80.0], "color": AMBER, "power": 7, "reach": 8, "halo": 1.4},
]
props += [
    *trail((50.0, 4.9), (58.0, 5.4), (64.0, 7.2), (69.0, 6.0), y=3), stain(POOL, 60.4, 3, 7.2, 1.6), stain(POOL, 87.4, 3, 6.0, 1.5), stain(SPLAT3, 100.4, 3.5, 8.0, 1.2), stain(SOOT, 77.0, 3, 6.6, 1.8), stain(SPLAT2, 70.8, 3, 5.6, 1.2),
    *trail((45.8, 78.4), (52.0, 79.8), (63.0, 80.0), (72.0, 79.8), y=-3), stain(SPLAT, 55.4, -3, 80.0, 1.3), stain(HAND, 50.0, -1.6, 78.0, 0.62, out=[0, 0, 1], turn=0), stain(HAND, 51.0, -1.4, 78.0, 0.62, out=[0, 0, 1], turn=20),
    *[stain(POOL, x, -3, z, 1.6) for x, z in ((71.6, 77.0), (81.0, 82.0), (92.6, 81.8), (88.0, 94.0), (100.6, 87.8), (77.8, 111.2))], *[stain(SOOT, x, -3, z, 2.0) for x, z in ((87.0, 74.8), (70.0, 81.6), (95.0, 98.0), (28.6, 101.0), (54.0, 102.0))], stain(SPLAT, 97.4, -3, 107.4, 1.6), stain(POOL, 89.0, -3, 108.6, 1.7), stain(SPLAT2, 74.4, -3, 107.4, 1.4),
    stain(POOL, 39.0, -5, 101.0, 2.8), *trail((47.8, 84.0), (46.0, 90.0), (39.4, 93.4), y=-3), *trail((38.6, 99.0), (36.0, 104.0), (30.0, 105.0), y=-5), stain(SPLAT3, 44.0, -5, 104.4, 1.5), stain(SPLAT, 33.0, -3, 91.4, 1.5), stain(POOL, 52.0, -3, 97.6, 1.5), *trail((15.6, 100.4), (11.4, 98.0), (11.4, 86.0), y=-3),
    *[{"what": "chain", "at": [x, y, z], "long": n, "hook": True} for x, y, z, n in ((48.6, 0.5, 79.0, 1.2), (56.6, 0.5, 80.6, 1.0), (91.6, 2.1, 107.0, 2.4), (94.0, 2.1, 110.6, 2.9), (87.0, 2.1, 107.6, 1.8), (100.0, 2.1, 109.0, 2.2), (74.0, 2.1, 107.6, 2.4), (78.0, 2.1, 109.4, 1.8))],
    *[{"what": "steam", "at": [x, -3.4, z], "way": [0.1, 1.0, 0.1], "on": 1.5, "off": 3.4, "power": 3.4} for x, z in ((76.5, 88.4), (92.4, 84.6), (76.5, 68.0))],
]
m.settle(things, large=("brute", "lord", "coffin"))

legend["∆"] = {**legend["y"], "lift": {"to": -0.5, "speed": 1.4, "wait": 8.0, "trap": "floor"}}
m.plates("∆", "y", (71, 19, 93, 57))
m.place(things, legend, [
    # prisoners shown at both gates of the sea
    ["cage", 12.9, 35.6, 90], ["cage", 12.9, 43.2, 90], ["cage", 52.9, 35.4, 270], ["cage", 52.9, 43.6, 270],
    # the skull over the red door; ribs of something huge over the way to it and out of it
    ["hellgate", 53.5, 39.0, 270],
    *[["rib", x, z, turn] for x in (14.8, 17.2, 47.6, 50.2) for z, turn in ((35.9, 0), (42.1, 180))],
    ["throne", 98.3, 38.9, 270], *[["rib", 97.4, z, turn] for z, turn in ((33.6, 0), (44.4, 180))],
    # heads on stakes: along the fire, and before the lord
    *[["stake", x, z, turn] for x, z, turn in ((26.8, 30.5, 270), (37.2, 30.5, 270), (27.0, 46.4, 270), (37.2, 47.6, 270), (46.6, 33.4, 270), (46.6, 44.6, 270), (66.0, 36.4, 90), (66.0, 41.6, 90), (92.6, 34.4, 270), (92.6, 43.6, 270), (47.4, 9.6, 270), (30.4, 12.6, 0), (35.6, 12.6, 0))],
    # the prison in the cave of flesh
    ["cage", 4.4, 19.7, 0], ["cage", 6.8, 19.6, 0], ["cage", 8.6, 24.3, 180],
    # hearts were weighed here; the tree grew where the losers were thrown; the mouths are fed; the heart beats behind the gate
    ["scales", 44.6, 10.2, 0], ["shackles", 43.0, 15.6, 0], ["shackles", 47.0, 15.0, 0], ["bonetree", 33.0, 6.6, 0], ["maw", 21.6, 9.4, 0], ["heart", 57.4, 36.6, 90],
    ["bonebench", 45.4, 69.2, 0], ["bonebench", 42.4, 67.0, 90], ["shackles", 50.4, 71.0, 270], ["ossuary", 36.6, 62.6, 0], ["ossuary", 41.6, 63.6, 0], ["ossuary", 14.6, 72.4, 90],
    # at the fire, under the hanged
    ["cauldron", 9.4, 7.9, 0], ["cauldron", 49.0, 67.0, 0],
    # among the coffins, and both sides of the throne
    ["skulls", 34.6, 62.7, 0], ["skulls", 30.4, 76.2, 180], ["skulls", 22.8, 71.8, 270], ["skulls", 99.2, 35.6, 270], ["skulls", 99.2, 42.2, 270],
    # the road of bones: ribs of what walked here
    *[["rib", x, z, turn] for x in (58.6, 69.0, 85.8, 92.6) for z, turn in ((2.8, 0), (12.2, 180))], *[["stake", x, z, 180] for x, z in ((62.2, 5.4), (62.2, 9.0), (98.4, 5.2), (98.4, 9.2))], ["shackles", 76.0, 7.4, 180], ["skulls", 102.8, 6.2, 270], ["skulls", 102.8, 8.4, 270], ["brazier", 77.8, 7.0, 0], ["brazier", 91.8, 11.2, 0],
    # the way of the condemned: they waited in cages
    *[["cage", x, 78.7, 180] for x in (48.6, 51.0, 56.0)], ["cage", 51.0, 80.9, 0], ["cage", 53.0, 80.9, 0], ["skulls", 59.8, 78.6, 0],
    # the field of fire
    *[["stake", x, z, t] for x, z, t in ((73.2, 77.6, 180), (73.2, 81.6, 180), (79.8, 77.6, 180), (85.4, 82.0, 90), (90.2, 82.2, 90), (85.6, 87.8, 270), (92.0, 98.8, 270), (95.4, 98.8, 270))], ["cage", 82.0, 71.0, 40], ["cage", 101.6, 92.8, 220], ["cauldron", 94.0, 72.0, 0], ["shackles", 66.8, 76.0, 0], ["skulls", 86.6, 72.6, 0], ["skulls", 99.6, 77.4, 0], ["brazier", 71.6, 78.9, 0], ["brazier", 88.6, 97.0, 0], ["rib", 65.2, 77.8, 0], ["rib", 65.2, 82.2, 180],
    # where the chains are pulled; the kitchen
    ["bonebench", 95.0, 107.2, 0], ["cage", 86.0, 109.0, 90], ["shackles", 92.6, 112.8, 180], ["heart", 101.4, 107.4, 270], ["skulls", 102.8, 109.6, 270], ["cocoon", 84.7, 103.7, 0], ["cocoon", 95.4, 113.0, 180],
    ["cauldron", 75.0, 109.0, 0], ["cauldron", 77.6, 107.4, 0], ["bonebench", 73.4, 105.0, 0], ["skulls", 70.0, 110.8, 90], ["shackles", 79.4, 113.0, 180], ["cage", 70.4, 106.8, 90],
    # the pit: they stand round it on horns and look at who comes
    *[["soldier_horned", x, z, round(degrees(atan2(39 - x, 101 - z)))] for x, z in ((29.6, 91.0), (43.6, 91.4), (49.6, 91.0), (25.8, 97.6), (25.8, 105.4), (53.4, 99.6), (53.2, 106.4), (32.0, 111.2), (45.6, 111.0))], *[["stake", x, z, t] for x, z, t in ((36.0, 99.4, 0), (42.0, 99.4, 0), (36.0, 102.8, 180), (42.0, 102.8, 180))], *[["skulls", x, z, 0] for x, z in ((38.0, 102.6), (40.2, 99.6))],
    ["cage", 20.4, 104.6, 90], ["cage", 58.4, 100.0, 270], ["scales", 31.4, 115.6, 180], ["shackles", 44.0, 87.6, 0], ["shackles", 33.4, 116.2, 180], ["cauldron", 57.0, 95.0, 0], ["bonetree", 22.6, 91.0, 0], ["maw", 55.6, 113.0, 0], ["brazier", 45.2, 85.0, 0], ["brazier", 50.6, 85.4, 0], ["brazier", 19.4, 98.6, 0], ["cocoon", 27.0, 115.4, 0], ["cocoon", 57.6, 111.4, 0],
    # the way back
    ["skulls", 12.6, 84.6, 270], ["cage", 12.6, 93.6, 270], ["skulls", 15.8, 98.6, 0],
])

if __name__ == "__main__":
    m.save("hell", "Ад: за дверью", "hell", [4.4, 52.2, -90], legend, things, lights=lights, props=props, par=1100, air="hell")
