"""Builds data/levels/hell.json, the last level: python tools/make_hell.py

Behind the door under the ice. Islands of black rock in a sea of fire under a burning sky; the red card on the cliffs
to the north, the blue one in the ossuary to the south; behind both gates the stairs to a throne nobody sits on.
"""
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
    ["cocoon", 3.4, 3.2], ["cocoon", 6.0, 2.8], ["cocoon", 12.2, 2.8], ["cocoon", 14.8, 4.4], ["cocoon", 3.2, 8.4], ["cocoon", 11.8, 8.8], ["cocoon", 2.5, 16.5], ["cocoon", 9.6, 20.8], ["cocoon", 11.6, 16.8], ["coffin", 13.0, 8.4, 0], ["coffin", 7.4, 20.6, 0], ["bones", 5.2, 6.6], ["bones", 12.4, 5.6], ["bones", 7.6, 17.2], ["bones", 13.0, 17.8], ["hung", 5.0, 4.8], ["hung", 12.6, 7.0], ["hung", 9.0, 17.0], ["brazier", 16.4, 16.7], ["brazier", 15.4, 2.7],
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
room(3, 28, 10, 37, 3, 2, 2, 3)
room(12, 20, 47, 45, 0, 9, 9, 0)
room(18, 4, 43, 13, 3, 4, 3, 3)
room(14, 53, 45, 64, 4, 4, 3, 0)
room(49, 27, 56, 38, 2, 2, 2, 2, flat=True)
room(58, 16, 85, 49, 6, 6, 6, 6)
room(2, 2, 15, 9, 3, 0, 0, 3)
mx, mz = X(72.0), Z(32.0) + 1.0
m.swap("z", "y", (int(mx) - 4, int(mz) - 4, int(mx) + 4, int(mz) + 4))
m.pool(mx, mz, 3.0, "z", "y")  # wider than this it leaves no room to go round the lord
m.swap("j", "O")
ox, oz = X(28.0) + 5.0, Z(57.0) + 3.5
m.pool(ox, oz, 3.4, "j", "O")
m.pool(ox - 7.4, oz, 2.0, "j", "O")
m.pool(ox + 7.4, oz, 2.0, "j", "O")
sx = X(28.0) + 3.6
for x, z, r in ((25.8, 30.4, 1.6), (33.2, 35.2, 1.6), (44.0, 28.8, 1.4), (45.0, 37.2, 1.4), (23.8, 35.9, 1.1)):
    m.column(X(x), Z(z), r, legend, "H", "wall_hell")
m.pool(sx, mz, 2.7, "l", "S")  # fire breaks through the middle island
for x, z, r in ((21.8, 10.6, 1.5), (41.0, 11.0, 1.5), (22.0, 6.0, 1.3)):
    m.column(X(x), Z(z), r, legend, "H", "wall_hell")
for x, z in ((20.0, 56.4), (20.0, 62.0), (40.0, 56.4), (40.0, 62.0)):
    m.column(X(x), Z(z), 1.35, legend, "P", "wall_nave")
for x, z in ((65.0, 24.0), (65.0, 42.0), (79.0, 24.0), (79.0, 42.0), (72.0, 20.8), (72.0, 45.2)):
    m.column(X(x), Z(z), 1.45, legend, "P", "wall_nave")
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
    *[["stake", x, z, turn] for x, z, turn in ((26.8, 30.5, 270), (37.2, 30.5, 270), (27.0, 46.4, 270), (37.2, 47.6, 270), (46.6, 33.4, 270), (46.6, 44.6, 270), (66.0, 36.4, 90), (66.0, 41.6, 90), (92.6, 34.4, 270), (92.6, 43.6, 270), (20.4, 14.6, 90), (46.4, 9.4, 270))],
    # the prison in the cave of flesh
    ["cage", 4.4, 19.7, 0], ["cage", 6.8, 19.6, 0], ["cage", 8.6, 24.3, 180],
    # at the fire, under the hanged
    ["cauldron", 9.4, 7.9, 0], ["cauldron", 43.3, 69.4, 0],
    # among the coffins, and both sides of the throne
    ["skulls", 31.4, 62.8, 0], ["skulls", 31.7, 76.1, 180], ["skulls", 36.1, 76.0, 180], ["skulls", 99.2, 35.6, 270], ["skulls", 99.2, 42.2, 270],
])

if __name__ == "__main__":
    m.save("hell", "Ад: за дверью", "hell", [X(4.4), Z(33.0), 0], legend, things, lights=lights, props=props, par=610, air="hell")
