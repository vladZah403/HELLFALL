"""Builds data/levels/mine.json, the mine in the ice: python tools/make_mine.py

Out of a hut into the blizzard, snipers on the rocks; through the gate to a lake whose ice breaks under whoever
stands on it, the red card lies on its island; past the pumps and down the red shaft into the hall of ice.
"""
from math import cos, radians, sin

from level_kit import AMBER, BLUE, COLD, DOWN, POOL, SPLAT, SPLAT2, STEPS, Map, rounded, cable, stain, torn, trail

m = Map(74, 58)
rect = m.rect

SNOW = {"ceil_tex": "sky", "wall": "wall_ice", "floor_tex": "floor_snow", "riser": "wall_ice", "fx": "storm"}
CAVE = {"wall": "wall_ice", "ceil_tex": "wall_ice", "riser": "wall_ice"}
DOOR = {"light": 0.8, "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
THIN = {"floor": 0, "ceil": 8, "light": [0.5, 0.78, 0.95], "cold": 16, "floor_tex": "floor_thin", "header": "wall_ice",
        "lift": {"to": -0.5, "speed": 1.6, "wait": 9, "crack": True}, **CAVE}
legend = {
    "#": {"solid": True},
    "H": {"solid": True, "wall": "wall_ice"},
    # the hut
    "a": {"floor": 0, "ceil": 3.2, "light": [0.95, 0.8, 0.62], "wall": "wall_metal", "floor_tex": "floor_grate", "ceil_tex": "ceil_panel"},
    "A": {"floor": 0, "ceil": 3.2, "light": [1.1, 1.0, 0.85], "wall": "wall_metal", "floor_tex": "floor_grate", "ceil_tex": "ceil_lamp"},
    "d": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "header": "wall_door", **DOOR},
    # the field
    "S": {"floor": 0, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "s": {"stairs": {"dir": "x+", "from": 0, "to": 2.8}, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "R": {"floor": 2.8, "ceil": 9, "light": [0.85, 0.95, 1.1], **SNOW},
    "k": {"floor": 0.95, "ceil": 9, "light": [0.8, 0.9, 1.0], **{**SNOW, "floor_tex": "crate", "riser": "crate"}},
    # the entrance
    "m": {"floor": 0, "ceil": 4.4, "light": [0.62, 0.74, 0.9], "floor_tex": "floor_slab", **CAVE},
    "M": {"floor": 0, "ceil": 4.4, "light": [1.0, 1.08, 1.15], "floor_tex": "floor_slab", **{**CAVE, "ceil_tex": "ceil_lamp"}},
    "c": {"floor": 0, "ceil": 3, "light": [0.5, 0.64, 0.86], "fx": "flicker", "wall": "wall_pipes", "floor_tex": "floor_grate"},
    # the lake
    "L": {"floor": 0, "ceil": 8, "light": [0.56, 0.74, 0.95], "floor_tex": "floor_snow", **CAVE},
    "i": {"floor": 0, "ceil": 8, "light": [0.5, 0.72, 0.95], "floor_tex": "floor_ice", **CAVE},
    "p": THIN, "q": {**THIN, "light": [0.5, 0.78, 0.96]},
    "w": {"floor": -0.5, "ceil": 8, "light": [0.4, 0.8, 1.0], "fx": "pulse", "floor_tex": "coolant", "hurt": 16, **CAVE},
    "I": {"floor": 0.4, "ceil": 8, "light": [0.8, 0.95, 1.1], "floor_tex": "floor_snow", **CAVE},
    # the pumps
    "P": {"floor": 0, "ceil": 5, "light": [0.72, 0.78, 0.84], "wall": "wall_pipes", "floor_tex": "floor_iron", "riser": "wall_girder"},
    "Q": {"floor": 0, "ceil": 5, "light": [1.05, 1.05, 1.0], "wall": "wall_pipes", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "W": {"floor": -0.5, "ceil": 5, "light": [0.4, 0.8, 1.0], "fx": "pulse", "floor_tex": "coolant", "hurt": 16, "wall": "wall_pipes", "riser": "wall_girder"},
    "j": {"floor": 0, "ceil": 5, "light": [0.8, 0.9, 1.0], "floor_tex": "floor_grate", "riser": "wall_hazard", "wall": "wall_pipes"},
    # down
    "r": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "header": "wall_door_red", **DOOR},
    "v": {"stairs": {"dir": "x-", "from": -4, "to": 0}, "ceil": 3.4, "light": [0.6, 0.76, 1.0], "fx": "flicker", **CAVE},
    "C": {"floor": -4, "ceil": 5, "light": [0.6, 0.78, 1.0], "floor_tex": "floor_ice", **CAVE},
    "N": {"floor": -4, "ceil": 5, "light": [0.8, 0.95, 1.1], "floor_tex": "floor_snow", **CAVE},
    "t": {"floor": -3.5, "ceil": 5, "light": [0.8, 0.95, 1.1], "floor_tex": "floor_grate", **{**CAVE, "riser": "wall_hazard"}},
    "T": {"floor": -3.0, "ceil": 5, "light": [0.9, 1.05, 1.2], "floor_tex": "floor_grate", **{**CAVE, "riser": "wall_hazard"}},
    "K": {"solid": True, "wall": "wall_switch", "switch": {"id": "down", "say": "ВОРОТА ВНИЗ ОТКРЫТЫ"}},
    "g": {"floor": -4, "door": {"to": -1, "speed": 1.6, "wait": 1e9, "trap": "down", "shown": True}, "header": "wall_hazard", **DOOR},
    "x": {"floor": -4, "ceil": -0.8, "light": [0.9, 0.7, 0.5], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "e": {"floor": -4, "ceil": -0.8, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_girder", "floor_tex": "exit_pad"},
    # what opens by itself
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "header": "wall_ice", **DOOR},
    "(": {"floor": -4, "door": {"to": -1.4, "speed": 3.2, "wait": 1e9, "trap": "down"}, "header": "wall_ice", **DOOR},
    "n": {"floor": 0, "ceil": 3, "light": [0.7, 0.34, 0.26], "wall": "wall_ice", "floor_tex": "floor_grate"},
    "b": {"floor": -4, "ceil": -1, "light": [0.7, 0.34, 0.26], "wall": "wall_ice", "floor_tex": "floor_grate"},
    # secrets
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_ice", **DOOR},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_pipes", **DOOR},
    "%": {"floor": -4, "door": {"to": -1.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_ice", **DOOR},
    "0": {"floor": -4, "ceil": -1.2, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "o": {"floor": 0, "ceil": 2.8, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
}

rect("a", 3, 28, 9, 34)
rect("A", 6, 31, 7, 32)
rect("d", 10, 31, 10, 32)
# the field, its rocks and the ledge over it
rect("S", 11, 18, 34, 45)
rect("s", 13, 18, 19, 20)
rect("R", 20, 18, 34, 21)
for x0, z0, x1, z1 in ((16, 24, 18, 26), (17, 36, 19, 38), (24, 29, 25, 33), (28, 39, 31, 40), (29, 25, 30, 26), (12, 42, 14, 45)):
    rect("H", x0, z0, x1, z1)
rect("k", 21, 41, 22, 42)
rect("k", 32, 34, 32, 35)
# the entrance
rect("d", 35, 31, 35, 32)
rect("m", 36, 27, 46, 36)
for x, z in ((38, 29), (43, 33)):
    rect("M", x, z, x + 1, z + 1)
rect("H", 41, 31, 42, 32)
rect("d", 40, 26, 41, 26)
rect("c", 40, 24, 41, 25)
# the lake
rect("L", 36, 4, 64, 23)
rect("i", 39, 6, 61, 21)
for a in range(6):
    for b in range(4):
        rect("pq"[(a + b) % 2], 42 + a * 3, 8 + b * 3, 44 + a * 3, 10 + b * 3)
for x, z in ((45, 8), (54, 17), (48, 17), (57, 8)):
    rect("w", x, z, x + 2, z + 2)
rect("I", 50, 12, 53, 15)
# the pumps
rect("d", 40, 37, 41, 37)
rect("P", 36, 38, 52, 53)
rect("Q", 38, 40, 39, 41)
rect("Q", 49, 50, 50, 51)
rect("W", 41, 42, 48, 49)
rect("j", 44, 42, 45, 49)
rect("j", 41, 45, 48, 46)
# down into the hall of ice
rect("r", 47, 31, 47, 32)
rect("v", 48, 30, 55, 33)
rect("C", 56, 26, 71, 46)
rect("N", 56, 26, 71, 27)
rect("N", 56, 45, 71, 46)
for x, z in ((60, 31), (66, 31), (60, 40), (66, 40)):
    rect("H", x, z, x + 1, z + 1)
rect("t", 62, 34, 65, 37)
rect("T", 63, 35, 64, 36)
rect("K", 72, 36, 72, 36)
rect("g", 63, 47, 64, 47)
rect("x", 61, 48, 66, 52)
rect("e", 63, 50, 64, 51)
# closets
rect("[", 65, 13, 65, 14)
rect("n", 66, 11, 69, 16)
rect("(", 57, 47, 58, 47)
rect("b", 56, 48, 59, 51)
rect("(", 69, 47, 70, 47)
rect("b", 68, 48, 71, 51)

# secrets: south and west of the field, off the pumps, off the hall
rect("!", 22, 46, 23, 46)
rect("o", 20, 47, 25, 49)
rect("?", 53, 51, 53, 52)
rect("o", 54, 50, 55, 53)
rect("!", 10, 40, 10, 41)
rect("o", 6, 39, 9, 42)
rect("%", 68, 25, 69, 25)
rect("0", 66, 22, 71, 24)

things = [
    ["bench", 9.55, 30.1, -90], ["terminal", 11.5, 34.5, "mine1"], ["terminal", 45.5, 38.5, "mine2"],
    # what breaks
    ["crystal", 36.5, 16.5], ["crystal", 56.5, 39.5], ["crystal", 26.5, 18.5], ["crystal", 64.5, 6.5], ["crystal", 11.5, 37.5], ["crystal", 44.5, 36.5], ["crystal", 66.5, 26.5], ["crystal", 11.5, 23.5], ["crystal", 26.5, 31.5], ["crystal", 29.5, 41.5], ["crystal", 44.5, 23.5], ["crystal", 61.5, 23.5], ["console", 39.5, 53.5], ["console", 61.5, 50.5], ["console", 36.5, 44.5], ["bottle", 52.5, 46.5], ["bottle", 46.5, 53.5], ["bottle", 49.5, 38.5],
    ["part", 24.6, 48.4], ["part", 55.0, 52.4],
    # the hut
    ["med", 3.8, 31.0], ["ammo", 3.8, 33.4], ["shells", 5.0, 28.8], ["bullets", 6.4, 28.8], ["cells", 7.8, 28.8], ["medkit", 8.8, 34.2], ["armor", 5.0, 34.2],
    ["gun_shotgun", 8.8, 28.8], ["gun_rifle", 6.6, 34.2], ["bones", 4.6, 29.8],
    # the field
    ["sniper", 31.4, 19.6, 160], ["sniper", 24.4, 19.4, 160, "23"], ["hunter", 22.0, 30.6, 180], ["shooter", 27.6, 36.4, 180], ["crawler", 20.0, 33.6, 180], ["crawler", 20.6, 28.0, 180, "23"],
    ["stalker", 28.0, 43.4, 180], ["hunter", 32.6, 42.6, 180, "a"], ["shooter", 33.4, 24.6, 180], ["warder", 33.4, 31.0, 180], ["crawler", 15.6, 40.6, 90, "3"], ["stalker", 14.0, 23.0, 0, "3"],
    ["barrel", 26.6, 29.4], ["barrel", 31.6, 38.4], ["canister", 27.0, 33.8], ["canister", 23.4, 23.2], ["box", 32.2, 44.6, "shells"], ["box", 12.0, 22.4, "bullets"], ["bones", 21.6, 36.0], ["bones", 30.0, 29.4], ["brazier", 34.4, 29.6], ["brazier", 34.4, 34.4],
    ["medkit", 21.0, 18.6], ["grenades", 34.0, 18.6], ["cells", 28.4, 18.6], ["shells", 21.6, 41.6], ["medkit_small", 32.4, 34.6], ["bullets", 11.6, 41.0], ["medkit_small", 27.0, 44.4], ["gun_lance", 33.8, 20.8],
    ["armor_big", 21.0, 48.2], ["grenades", 22.2, 48.8], ["medkit", 23.4, 48.8], ["rage", 20.8, 49.4],
    ["shield", 6.8, 40.0], ["medkit", 6.8, 42.0], ["cells", 8.0, 39.8],
    # the entrance
    ["shooter", 44.6, 35.0, 180], ["burster", 44.0, 28.4, 180], ["crawler", 38.6, 34.6, 180], ["warder", 45.4, 31.4, 180, "23"],
    ["checkpoint", 37.2, 32.0, 0], ["ammo", 45.8, 27.8], ["med", 36.7, 35.6], ["shells", 37.6, 27.8], ["bullets", 39.0, 27.8], ["medkit", 43.0, 36.0], ["cells", 46.0, 35.8], ["bones", 39.6, 33.4], ["canister", 45.8, 30.0], ["hung", 43.8, 30.4],
    # the lake
    ["key_red", 52.0, 14.0], ["sniper", 63.4, 5.4, 160], ["sniper", 63.0, 22.4, -160, "23"], ["lurker", 63.6, 16.4, 180], ["hunter", 47.0, 5.2, 160], ["stalker", 40.0, 6.4, 90], ["moth", 38.0, 11.0, 90], ["moth", 56.0, 18.0, -150, "23"],
    ["crawler", 46.0, 22.6, 180], ["crawler", 55.0, 22.4, 180, "23"], ["shooter", 62.4, 13.0, 180], ["brute", 62.6, 9.0, 160, "3"],
    ["medkit", 64.4, 4.6], ["shells", 36.6, 4.6], ["bullets", 50.0, 4.6], ["cells", 64.4, 23.2], ["fuel", 38.0, 4.6], ["grenades", 57.0, 23.2], ["medkit_small", 36.6, 14.0], ["medkit", 53.4, 12.6], ["armor", 50.6, 12.6], ["gun_burner", 48.0, 23.0], ["fuel", 49.4, 23.0],
    ["bones", 41.0, 5.0], ["bones", 59.0, 22.8], ["hung", 37.4, 20.0], ["barrel", 36.8, 9.0], ["canister", 64.2, 17.0],
    ["brute", 67.6, 13.8, 180], ["stalker", 68.8, 12.0, 180], ["crawler", 67.0, 15.6, 180], ["caller", 69.0, 15.4, 180, "3"],
    # the pumps
    ["burster", 39.0, 50.6, -90], ["shooter", 50.8, 40.0, 160], ["stalker", 50.4, 47.0, 180], ["crawler", 38.0, 45.6, -90], ["caller", 50.6, 52.4, -160], ["hunter", 38.0, 52.4, -90, "23"], ["warder", 45.0, 51.4, -90, "3"],
    ["shells", 36.6, 38.8], ["bullets", 52.4, 38.8], ["medkit", 52.2, 44.6], ["cells", 36.6, 53.2], ["fuel", 42.0, 53.2], ["gun_launcher", 45.0, 45.9], ["grenades", 46.6, 45.9], ["grenades", 47.8, 53.2], ["medkit_small", 36.8, 47.4], ["armor", 52.2, 49.0],
    ["barrel", 36.8, 43.0], ["barrel", 51.6, 42.4], ["canister", 43.0, 39.4], ["box", 36.8, 50.0, "cells"], ["bones", 47.0, 39.6],
    ["double", 55.2, 50.6], ["cells", 54.4, 53.2], ["medkit", 55.2, 53.4],
    # the hall of ice
    ["sniper", 70.4, 27.0, 160], ["sniper", 70.4, 45.6, -160], ["warder", 59.0, 35.4, 180], ["brute", 68.6, 36.0, 180, "a"], ["stalker", 64.0, 30.0, 180], ["stalker", 64.0, 42.6, 180, "23"], ["hunter", 58.0, 43.4, -120], ["shooter", 62.0, 28.4, 160, "23"],
    ["checkpoint", 57.4, 32.0, 0], ["medkit", 56.8, 26.6], ["medkit", 56.8, 45.8], ["shells", 58.4, 26.6], ["bullets", 60.0, 26.6], ["cells", 61.6, 26.6], ["grenades", 63.2, 27.2], ["fuel", 58.4, 45.8], ["shells", 60.0, 45.8], ["bullets", 61.4, 45.8], ["cells", 66.6, 45.8], ["shells", 68.0, 45.8], ["bullets", 68.0, 26.6], ["bullets", 71.2, 35.0], ["shells", 71.2, 38.4], ["cells", 71.2, 41.6],
    ["shield", 63.9, 35.9], ["medkit", 71.2, 33.0], ["medkit", 71.2, 40.0, "12"], ["armor_big", 71.2, 30.4], ["bones", 61.4, 38.8], ["bones", 68.2, 29.4], ["canister", 58.6, 38.6], ["canister", 69.2, 42.4], ["barrel", 69.4, 29.0], ["barrel", 57.4, 40.2],
    ["double", 67.0, 23.0], ["armor", 70.6, 23.0], ["medkit", 68.8, 22.8],
    ["lurker", 57.6, 49.4, -90], ["crawler", 58.6, 50.4, -90], ["burster", 57.2, 50.6, -90, "23"], ["brute", 69.8, 49.6, -90], ["stalker", 69.0, 50.6, -90], ["hunter", 70.8, 50.6, -90, "3"],
]

lights = [
    {"at": [6.6, 2.7, 29.4], "color": AMBER, "power": 6, "reach": 8, "halo": 1.6, "extra": True},
    # by the gate two warm lamps: one finds it through the snow
    *[{"at": [34.3, 2.4, z], "color": AMBER, "power": 13, "reach": 11, "fx": "fire", "halo": 2.6, "extra": True} for z in (29.6, 34.4)],
    # the lake glows from below, light falls onto the island
    {"at": [52.0, 7.4, 14.0], "to": [52.0, 0.4, 14.1], "color": "bfe4ff", "power": 34, "reach": 13, "beam": [0.5, 7.0, 0.3, 3.6, 0.0], "shadow": True, **DOWN},
    *[{"at": [x, 0.8, z], "color": "2cb0ff", "power": 7, "reach": 9, "fx": "pulse"} for x, z in ((46.5, 9.5), (55.5, 18.5), (49.5, 18.5), (58.5, 9.5))],
    {"at": [38.0, 5.6, 6.0], "color": COLD, "power": 9, "reach": 12, "halo": 1.8}, {"at": [63.0, 5.6, 21.0], "color": COLD, "power": 9, "reach": 12, "halo": 1.8},
    {"at": [45.0, 1.2, 45.8], "color": "2cb0ff", "power": 6, "reach": 9, "fx": "pulse"},
    # the hall
    {"at": [64.0, 4.4, 36.0], "to": [64.0, -4.0, 36.1], "color": "d2ecff", "power": 40, "reach": 15, "beam": [0.6, 8.0, 0.3, 4.4, 0.0], "shadow": True, **DOWN},
    *[{"at": [x, 1.6, z], "color": BLUE, "power": 13, "reach": 14, "halo": 2.4} for x, z in ((58, 28), (70, 28), (58, 44), (70, 44))],
    {"at": [71.4, -1.4, 36.5], "color": AMBER, "power": 7, "reach": 7, "halo": 1.4, "extra": True},
]
props = [
    stain(POOL, 5.4, 0, 30.4, 1.5), *trail((5.8, 30.8), (9.6, 31.9)), *trail((11.4, 31.8), (15.0, 31.0), (19.8, 31.4)), stain(SPLAT, 20.6, 0, 31.8, 1.2),
    *[stain(STEPS, 12.0 + i * 1.1, 0, 33.4 + (i % 2) * 0.3, 0.7, turn=90) for i in range(6)],
    stain(POOL, 38.4, 0, 33.8, 1.6), stain(SPLAT2, 44.4, 0, 29.4, 1.2), stain(POOL, 51.2, 0.4, 14.6, 1.4), stain(POOL, 61.0, -4, 38.4, 1.7), stain(POOL, 67.6, -4, 29.8, 1.7),
    {"what": "shade", "at": [52.0, 7.7, 14.0], "rod": 0.25, "color": "bfe4ff"}, {"what": "shade", "at": [64.0, 4.7, 36.0], "rod": 0.25, "color": "d2ecff"},
    cable([36.1, 4.0, 28.0], [46.9, 4.1, 30.0], 0.7), cable([36.1, 4.2, 40.0], [52.9, 4.4, 43.0], 0.9), *torn([46.6, 4.8, 40.4], [46.8, 2.2, 40.7]),
    {"what": "steam", "at": [40.4, 0.1, 47.5], "way": [0.4, 1.0, 0.1], "on": 1.6, "off": 3.0, "power": 3.2}, {"what": "steam", "at": [49.6, 0.1, 43.0], "way": [-0.4, 1.0, 0.1], "on": 1.4, "off": 3.6, "power": 3.2},
]

# the rooms that were there before: what belongs into them
things += [
    ["locker", 3.5, 29.6, "bullets"], ["locker", 3.5, 28.7, "armor"], ["cart", 13.4, 27.6, 90], ["cart", 26.4, 36.4, 0], ["pallet", 33.6, 24.8, 90], ["cart", 44.0, 35.6, 0], ["pallet", 38.2, 36.4, 0],
    ["generator", 37.2, 47.4, 90], ["generator", 51.6, 41.0, 90], ["rack", 38.6, 38.5], ["rack", 39.6, 38.5], ["pallet", 38.0, 52.6, 0], ["cart", 57.6, 37.0, 90],
]

# the old gallery under the ice: rails, carts, a cold lake. It joins the field, the ridge and the frozen lake
legend.update({
    "α": {"floor": 0, "ceil": 5, "light": [0.55, 0.72, 0.95], "wall": "wall_ice", "floor_tex": "floor_slab", "ceil_tex": "wall_ice", "riser": "riser"},
    "β": {"stairs": {"dir": "z+", "from": 0, "to": 2.8}, "ceil": 6, "light": [0.6, 0.75, 0.95], "wall": "wall_ice", "floor_tex": "floor_snow", "ceil_tex": "wall_ice", "riser": "wall_ice"},
    "γ": {"floor": -0.5, "ceil": 5, "light": [0.4, 0.9, 1.2], "fx": "pulse", "wall": "wall_ice", "floor_tex": "coolant", "ceil_tex": "wall_ice", "hurt": 16, "riser": "wall_ice"},
    "δ": {"floor": 0, "ceil": 3.4, "light": [0.5, 0.6, 0.8], "wall": "wall_ice", "floor_tex": "floor_grate", "ceil_tex": "wall_ice"},
})
rect("δ", 13, 16, 14, 17)
rect("α", 3, 9, 16, 15)
rect("δ", 8, 7, 10, 8)
rect("α", 4, 2, 15, 6)
rect("δ", 17, 11, 20, 13)
rect("α", 21, 6, 33, 14)
rect("γ", 24, 9, 27, 11)
rect("β", 30, 12, 31, 17)
rect("δ", 34, 8, 35, 9)
rect("H", 7, 11, 8, 12)
rect("H", 22, 7, 22, 8)
rect("!", 27, 5, 28, 5)
rect("o", 25, 2, 30, 4)
things += [
    ["checkpoint", 19.0, 12.4, 0],
    ["cart", 12.4, 12.4, 0], ["cart", 14.2, 12.4, 0], ["cart", 18.6, 11.5, 0], ["cart", 28.8, 13.2, 0], ["cart", 6.0, 4.0, 90], ["pallet", 4.0, 14.6, 0], ["pallet", 5.4, 14.7, 0], ["generator", 4.0, 10.0, 90], ["pallet", 14.6, 3.0, 90], ["locker", 11.0, 2.4, "shells"], ["locker", 12.0, 2.4, "medkit"], ["bed", 8.6, 3.0, 0],
    ["crystal", 32.4, 7.0], ["crystal", 22.0, 13.6], ["crystal", 29.0, 8.4], ["crystal", 15.8, 9.8], ["crystal", 4.8, 6.0], ["barrel", 9.6, 14.8], ["barrel", 10.4, 15.2], ["post", 16.4, 14.6], ["post", 21.6, 10.6], ["post", 32.8, 11.0], ["bones", 10.4, 10.4], ["bones", 24.6, 7.6], ["bones", 13.0, 5.2], ["ammo", 33.4, 13.4],
    ["crawler", 11.0, 13.4, 90], ["crawler", 5.6, 12.6, 0], ["shooter", 10.0, 9.8, 90], ["hunter", 12.4, 4.6, 180], ["brute", 7.6, 5.4, 90], ["stalker", 23.4, 12.6, 180], ["shooter", 31.4, 9.0, 180], ["lurker", 28.6, 7.2, 180], ["crawler", 25.6, 13.2, 180, "23"], ["warder", 32.6, 8.6, 180, "3"], ["moth", 26.0, 12.8, 180, "23"],
    ["shells", 3.8, 12.0], ["cells", 15.4, 10.6], ["medkit", 14.6, 5.6], ["armor", 4.6, 2.8], ["bullets", 23.6, 6.8], ["medkit", 33.0, 6.8], ["grenades", 21.8, 12.0], ["fuel", 9.8, 6.2],
    ["armor_big", 29.6, 3.4], ["double", 26.0, 3.0], ["cells", 27.8, 2.6], ["grenades", 25.8, 4.2],
]
lights += [
    {"at": [11.0, 4.2, 12.4], "color": "ffb060", "power": 8, "reach": 10, "halo": 2.2}, {"at": [5.0, 3.8, 10.6], "color": "5cc8ff", "power": 5, "reach": 8, "fx": "pulse"}, {"at": [10.0, 4.2, 4.0], "color": "ffb060", "power": 7, "reach": 9, "fx": "flicker", "halo": 2.0},
    {"at": [25.9, 0.9, 10.4], "color": "3ac8ff", "power": 7, "reach": 9, "fx": "pulse"}, {"at": [30.6, 4.2, 9.4], "color": "ffb060", "power": 8, "reach": 10, "halo": 2.2}, {"at": [22.6, 3.8, 11.0], "color": "6a9cff", "power": 4, "reach": 7},
]
props += [stain(5, 10.8, 0, 10.8, 1.7), *trail((11.2, 11.0), (14.6, 11.2), (18.4, 12.6), (22.4, 12.4)), stain(5, 24.8, 0, 7.4, 1.6), stain(3, 13.2, 0, 5.6, 1.1), cable([3.1, 4.3, 12.0], [11.0, 4.9, 12.6], 0.9), cable([21.1, 4.4, 9.0], [30.0, 4.9, 9.6], 1.0)]

# ---------- wider halls, round walls ----------
X, Z = m.grow({26: 4, 51: 4, 59: 2, 71: 2}, {12: 4, 29: 3, 42: 3}, things, lights, props)
# the stairs to the ledge begin three metres beside the way out of the drift: one steps out into the open, not against their side
rect("S", 13, 22, 15, 24)
rect("s", 16, 22, 22, 24)
for t in things:
    if t[0] == "medkit" and abs(t[1] - 21.0) < 0.1 and abs(t[2] - 22.6) < 0.1:
        t[1] = 24.2


def room(x0, z0, x1, z1, *radii, flat=False):
    """In the numbers of the old map."""
    x0, z0, x1, z1 = round(X(x0)), round(Z(z0)), round(X(x1 + 1)) - 1, round(Z(z1 + 1)) - 1  # with what its last column has grown by
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


m.swap("H", "S", (round(X(11)), round(Z(18)), round(X(34)), round(Z(45))))  # square rocks go, round ones come
m.swap("H", "m", (round(X(36)), round(Z(27)), round(X(46)), round(Z(36))))
m.swap("H", "C", (round(X(56)), round(Z(26)), round(X(71)), round(Z(46))))
room(3, 28, 9, 34, 1.5, 1.5, 1.5, 1.5, flat=True)
room(11, 18, 34, 45, 2, 3, 7, 0)  # no corner may reach a way in: behind it one would look out of the level
room(36, 27, 46, 36, 2, 2, 2, 2, flat=True)
room(36, 4, 64, 23, 4, 9, 8, 4)
room(36, 38, 52, 53, 3, 4, 0, 4)
room(56, 26, 71, 46, 3, 4, 3, 0)
room(3, 9, 16, 15, 2, 0, 0, 3)
room(4, 2, 15, 6, 2, 2, 2, 2)
room(21, 6, 33, 14, 0, 2, 0, 0)
for x, z, r in ((17.5, 25.5, 1.9), (18.5, 38.0, 1.8), (13.5, 44.8, 1.6), (25.0, 31.0, 1.5), (25.6, 35.6, 1.6), (30.0, 26.6, 1.5), (30.4, 40.4, 2.2), (22.4, 24.4, 1.2)):
    m.column(X(x), Z(z), r, legend, "H", "wall_ice")
m.column(X(42.0), Z(32.0), 1.5, legend, "H", "wall_ice")
hx, hz = (X(56) + X(72)) / 2, (Z(26) + Z(47)) / 2
for a in (-1, 1):
    for b in (-1, 1):
        m.column(hx + a * 5.5, hz + b * 7.0, 1.5, legend, "H", "wall_ice")
lx, lz = X(50) + 4.0, Z(12) + 4.0  # the island
things += [
    # the field
    ["crystal", X(31.0), Z(43.8)], ["crystal", X(16.0), Z(30.0)], ["crystal", X(24.0), Z(42.0)], ["pallet", X(28.6), Z(33.4), 0], ["bones", X(20.0), Z(43.0)], ["barrel", X(20.4), Z(26.4)], ["hunter", X(28.0), Z(28.4), 180, "23"], ["crawler", X(30.6), Z(33.0), 180], ["medkit_small", X(26.0) + 2, Z(31.6)], ["shells", X(17.0), Z(33.2)],
    # the lake
    ["crystal", X(60.0), 5.2], ["crystal", X(63.6), Z(11.0)], ["crystal", X(38.0), Z(15.4)], ["crystal", X(56.0), Z(23.2)], ["lurker", X(44.0), 4.9, 160], ["crawler", X(63.0), Z(18.0), 180], ["shells", X(37.0), Z(17.4)], ["medkit", X(64.2), Z(14.6)],
    # the hall
    ["crystal", hx - 2.2, Z(26.6)], ["crystal", hx + 2.4, Z(45.8)], ["crystal", X(56.8), hz + 4.0], ["shooter", hx + 6.0, hz - 2.0, 180, "23"], ["crawler", hx - 5.0, hz + 1.0, 180], ["medkit_small", hx, Z(44.6)], ["cells", X(71.2), hz + 6.6],
]
props = [p for p in props if p["what"] != "shade"]  # the domes have their own light
lights = [q for q in lights if not ("beam" in q and q["at"][0] > X(40))]
props += [
    {"what": "dome", "at": [lx, 0, lz], "r": 9.0, "spring": 8, "top": 14.5, "ribs": 14, "tex": "wall_ice", "sky": "#9fdcff"},
    {"what": "dome", "at": [hx, 0, hz], "r": 7.6, "spring": 5, "top": 11, "ribs": 12, "tex": "wall_ice", "sky": "#9fdcff"},
    *[{"what": "chain", "at": [lx + x, 7.9, lz + z], "long": n, "hook": True} for x, z, n in ((-10.4, 3.0, 2.6), (10.8, -4.0, 3.4), (10.2, 6.0, 2.2))],
]
lights += [
    {"at": [lx, 12.6, lz], "to": [lx, 0.4, lz + 0.1], "color": "bfe4ff", "power": 40, "reach": 20, "beam": [0.5, 10.0, 0.5, 4.6, 0.0], **DOWN},
    {"at": [hx, 9.4, hz], "to": [hx, -4.0, hz + 0.1], "color": "d2ecff", "power": 40, "reach": 20, "beam": [0.5, 10.0, 0.5, 4.6, 0.0], **DOWN},
    *[{"at": [lx + 5.5 * x, 9.4, lz + 5.5 * z], "color": "6ab8ff", "power": 10, "reach": 10} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))],
    *[{"at": [hx + 4.4 * x, 6.2, hz + 4.4 * z], "color": "6ab8ff", "power": 9, "reach": 9} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))],
    {"at": [X(56.0), 3.0, Z(5.6)], "color": BLUE, "power": 10, "reach": 13}, {"at": [X(39.0), 3.0, Z(21.6)], "color": BLUE, "power": 10, "reach": 13},
    {"at": [hx, 1.0, Z(27.4)], "color": COLD, "power": 9, "reach": 12}, {"at": [hx, 1.0, Z(45.6)], "color": COLD, "power": 9, "reach": 12},
]

# ---------- a mine, not caves of blue ice ----------
for q in "αδ":  # the old drifts are cut in rock; only the pillars in them are ice
    legend[q].update({"wall": "wall_rock", "ceil_tex": "wall_rock", "light": [0.9, 0.76, 0.62]})
legend["γ"]["wall"] = "wall_rock"
for q in "PQ":
    legend[q]["light"] = [1.0, 0.96, 0.9]


def timber(x, y, z, along, wide, high):
    return {"what": "timber", "at": [x, y, z], "along": along, "wide": wide, "high": high}


def rails(y, *way):
    return {"what": "rails", "at": [way[0][0], y, way[0][1]], "way": [list(q) for q in way]}


def ring(cx, cz, r, n, seed):
    """Icicles round a dome."""
    return [[round(cx + cos(radians(i * 360 / n + seed)) * (r + (i * seed) % 7 * 0.28), 2), round(cz + sin(radians(i * 360 / n + seed)) * (r + (i * seed) % 7 * 0.28), 2), 0.7 + (i * 37 % 10) * 0.13] for i in range(n)]


props += [
    *[timber(x, 0, 14.5, "x", 7, 3.3) for x in (17.3, 19.0, 20.7)], *[timber(14.0, 0, z, "z", 2, 3.2) for z in (20.2, 21.8)], *[timber(9.5, 0, z, "z", 3, 3.3) for z in (7.2, 8.8)],
    *[timber(44.0, 0, z, "z", 2, 2.9) for z in (28.2, 29.7)], *[timber(x, round(-(x - 52) / 3, 2), 39.0, "x", 4, 3.3) for x in (53.0, 56.0, 59.0, 62.0)],
    timber(12.4, 0, 14.5, "x", 11, 4.9), timber(25.0, 0, 13.0, "x", 14, 4.9), timber(30.4, 0, 13.0, "x", 14, 4.9),
    rails(0, (14.0, 10.4), (14.0, 50.0)), rails(0, (9.6, 14.5), (33.4, 14.5)), rails(-4, (67.6, 52.4), (81.0, 52.4)),
    {"what": "headframe", "at": [20.0, 0, 35.4], "r": 2.0, "high": 7.6},
    {"what": "icicles", "at": [lx, 0, lz], "all": [q for q in ring(lx, lz, 9.4, 40, 11) if 5 < q[1] < 27]}, {"what": "icicles", "at": [hx, -4, hz], "all": ring(hx, hz, 7.9, 34, 13)},
    {"what": "icicles", "at": [46, 0, 38], "all": [[41.2 + (i * 29 % 95) / 10, 32.0 + (i * 53 % 115) / 10, 0.35 + (i % 5) * 0.12] for i in range(26)]},
    stain(POOL, 27.6, 0, 51.2, 1.5), *trail((27.0, 51.0), (24.4, 47.0), (22.8, 40.0)), stain(SPLAT, 50.0, 0, 53.6, 1.2),
]
lights += [
    {"at": [20.0, 6.6, 35.4], "color": AMBER, "power": 16, "reach": 12, "halo": 2.2},
    {"at": [23.4, 1.5, 53.0], "color": "ff9a40", "power": 9, "reach": 9, "fx": "fire"},
    *[{"at": [x, 3.8, z], "color": "ffb468", "power": 12, "reach": 12, "halo": 1.8} for x, z in ((44.0, 48.6), (56.0, 48.6), (44.0, 60.0), (56.0, 60.0))],
    {"at": [12.4, 4.2, 16.6], "color": "ffb060", "power": 9, "reach": 10, "halo": 1.8}, {"at": [27.6, 4.0, 15.8], "color": "ffb060", "power": 8, "reach": 10, "halo": 1.8},
]
OUT = [("crystal", 16.0, 37.0), ("pallet", 14.6, 3.0), ("minecart", 0, 0)]
AWAY = {("hunter", 22.0, 37.6): (24.6, 35.0), ("crawler", 20.6, 32.0): (22.0, 31.0), ("cart", 13.4, 31.6): (12.2, 33.4), ("cart", 14.2, 12.4): (15.6, 11.6), ("cart", 12.4, 12.4): (11.6, 11.2), ("crawler", 20.0, 40.6): (21.0, 41.0), ("bones", 20.0, 53.0): (21.0, 54.2)}
same = lambda t, q: t[0] == q[0] and abs(t[1] - q[1]) < 0.3 and abs(t[2] - q[2]) < 0.3  # noqa: E731
for q in [*OUT[:-1], *AWAY]:
    if not any(same(t, q) for t in things):
        print("NOT THERE:", q)
things = [t for t in things if not any(same(t, q) for q in OUT)]
for t in things:
    for q, (x, z) in AWAY.items():
        if same(t, q):
            t[1], t[2] = x, z
            break
things += [  # the last shift, and those who were sent after it
    ["soldier_back", 16.4, 40.6, "scrap", 60], ["soldier_half", 27.4, 50.6, "shells", 120], ["soldier_face", 23.4, 41.0, "", 30], ["soldier_sits", 4.4, 5.4, "bullets", 90], ["soldier_back", 29.0, 16.6, "scrap", 80],
    ["soldier_headless", 46.0, 40.6, "scrap", 20], ["soldier_half", 49.6, 53.4, "", 200], ["soldier_back", 57.6, 60.6, "cells", 100], ["soldier_back", 70.4, 41.2, "scrap", 140], ["soldier_face", 77.0, 50.2, "shells", 40],
]
m.settle(things, large=("brute",))

m.place(things, legend, [
    # at the crystals they were filled with, and one left in the drift
    ["minecart", 14.0, 43.4, 0], ["minecart", 14.0, 48.6, 0], ["minecart", 24.0, 14.5, 90], ["minecart", 42.2, 17.2, 0], ["minecart", 73.6, 52.4, 90], ["post", 72.4, 50.4, 0], ["post", 79.6, 38.4, 200],
    # the shaft: four feet, the cage that came up with one man in it, the winch
    *[["footing", 20.0 + a * 2, 35.4 + b * 2, 0] for a in (-1, 1) for b in (-1, 1)], ["cage", 20.0, 35.4, 90], ["reel", 24.4, 32.4, 90],
    # the camp of the shift round its fire
    ["tent", 18.4, 53.2, 150], ["tent", 27.6, 53.6, 200], ["tent", 30.6, 51.0, 250], ["brazier", 23.4, 53.4, 0],
    # the pumps at their basins
    ["pump", 43.4, 52.0, 90], ["pump", 43.4, 58.0, 90], ["pump", 54.6, 51.0, 270], ["pump", 54.6, 59.4, 270],
    # at the rock they bore into
    ["drill", 28.4, 22.9, 0], ["drill", 54.2, 26.9, 180], ["drill", 4.6, 14.2, 90],
])

if __name__ == "__main__":
    m.save("mine", "Ледяная шахта", "ice", [X(4.6), Z(32.0), 0], legend, things, lights=lights, props=props, par=510, air="snow")
