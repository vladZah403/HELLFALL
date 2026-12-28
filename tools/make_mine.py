"""Builds data/levels/mine.json, the mine in the ice: python tools/make_mine.py

Nobody waits in the lift, the lamp room, the office and the yard in the blizzard. Behind the drift lies the only large hall, the
frozen lake: its thin ice breaks under whoever stands on it. The old drifts north of it are shut by ice until the pumps south of
it run; the red card is there, with the foreman. The red stairs go down to where it is warm.
"""
from math import cos, radians, sin

from level_kit import AMBER, BLUE, COLD, DOWN, HAND, POOL, SPLAT, SPLAT2, SPLAT3, STEPS, Map, bled, cable, rounded, stain, torn, trail, words

m = Map(104, 70)
rect = m.rect

SNOW = {"ceil_tex": "sky", "wall": "wall_ice", "floor_tex": "floor_snow", "riser": "wall_ice", "fx": "storm"}
CAVE = {"wall": "wall_ice", "ceil_tex": "wall_ice", "riser": "wall_ice"}
ROCK = {"wall": "wall_rock", "ceil_tex": "wall_rock", "riser": "wall_rock"}
DOOR = {"light": 0.8, "wall": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
HUT = {"wall": "wall_metal", "floor_tex": "floor_grate"}
THIN = {"floor": 0, "ceil": 8, "light": [0.5, 0.78, 0.95], "cold": 16, "floor_tex": "floor_thin", "header": "wall_ice",
        "lift": {"to": -0.5, "speed": 1.6, "wait": 9, "crack": True}, **CAVE}
WATER = {"floor": -0.5, "light": [0.4, 0.8, 1.0], "fx": "pulse", "floor_tex": "coolant", "hurt": 10}
legend = {
    "#": {"solid": True},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "header": "wall_door", **DOOR},
    # what the shift had: the lift, the corridor, the lamp room, the office
    "a": {"floor": 0, "ceil": 3.2, "light": [0.95, 0.8, 0.62], "ceil_tex": "ceil_panel", **HUT},
    "A": {"floor": 0, "ceil": 3.2, "light": [1.1, 1.0, 0.85], "ceil_tex": "ceil_lamp", **HUT},
    "h": {"floor": 0, "ceil": 3.4, "light": [0.82, 0.76, 0.66], "ceil_tex": "ceil_panel", **{**HUT, "floor_tex": "floor_slab"}},
    # the yard
    "S": {"floor": 0, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "s": {"stairs": {"dir": "x+", "from": 0, "to": 2.8}, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "R": {"floor": 2.8, "ceil": 9, "light": [0.85, 0.95, 1.1], **SNOW},
    # drifts in the rock
    "m": {"floor": 0, "ceil": 4.4, "light": [0.86, 0.78, 0.68], "floor_tex": "floor_slab", **ROCK},
    "f": {"floor": 0, "ceil": 5, "light": [0.62, 0.78, 0.98], "floor_tex": "floor_ice", **{**CAVE, "ceil_tex": "wall_rock"}},
    # the lake
    "L": {"floor": 0, "ceil": 8, "light": [0.56, 0.74, 0.95], "floor_tex": "floor_snow", **CAVE},
    "i": {"floor": 0, "ceil": 8, "light": [0.5, 0.72, 0.95], "floor_tex": "floor_ice", **CAVE},
    "p": THIN, "q": {**THIN, "light": [0.5, 0.78, 0.96]},
    "w": {**WATER, "ceil": 8, **CAVE},
    "I": {"floor": 0.4, "ceil": 8, "light": [0.8, 0.95, 1.1], "floor_tex": "floor_snow", **CAVE},
    "u": {"stairs": {"dir": "x+", "from": 0, "to": 2.4}, "ceil": 8, "light": [0.6, 0.76, 0.95], **{**CAVE, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    "J": {"floor": 2.4, "ceil": 8, "light": [0.66, 0.8, 0.98], **{**CAVE, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    # the pumps, the generators
    "P": {"floor": 0, "ceil": 5, "light": [0.8, 0.8, 0.8], "wall": "wall_pipes", "floor_tex": "floor_iron", "riser": "wall_girder"},
    "Q": {"floor": 0, "ceil": 5, "light": [1.05, 1.02, 0.95], "wall": "wall_pipes", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "W": {**WATER, "ceil": 5, "wall": "wall_pipes", "riser": "wall_girder"},
    "U": {"solid": True, "wall": "wall_switch", "switch": {"id": "pumps", "say": "НАСОСЫ РАБОТАЮТ. ЛЁД В ШТРЕКАХ ТАЕТ"}},
    "G": {"floor": 0, "door": {"to": 3.0, "speed": 0.8, "wait": 1e9, "trap": "pumps", "shown": True}, "header": "wall_ice", **{**DOOR, "wall": "wall_rock"}},
    "c": {"floor": 0, "ceil": 3.4, "light": [0.9, 0.78, 0.62], "wall": "wall_metal", "floor_tex": "floor_slab", "ceil_tex": "ceil_panel"},
    "o": {"floor": 0, "ceil": 3.4, "light": [0.74, 0.86, 0.88], "wall": "wall_metal", "floor_tex": "floor_tile", "ceil_tex": "ceil_panel"},
    # down
    "r": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "header": "wall_door_red", **DOOR},
    "v": {"stairs": {"dir": "x-", "from": -4, "to": 0}, "ceil": 3.4, "light": [1.0, 1.2, 1.5], **CAVE},
    "C": {"floor": -4, "ceil": 4, "light": [0.66, 0.8, 1.0], "floor_tex": "floor_ice", **CAVE},
    "N": {"floor": -4, "ceil": 0.6, "light": [0.86, 0.7, 0.66], "floor_tex": "floor_ice", **CAVE},
    "t": {"floor": -4, "ceil": 0.2, "light": [0.92, 0.74, 0.6], "floor_tex": "floor_iron", "wall": "wall_girder", "ceil_tex": "wall_rock"},
    "K": {"solid": True, "wall": "wall_switch", "switch": {"id": "down", "say": "ВОРОТА ВНИЗ ОТКРЫТЫ"}},
    "g": {"floor": -4, "door": {"to": -1, "speed": 1.6, "wait": 1e9, "trap": "down", "shown": True}, "header": "wall_hazard", **DOOR},
    "x": {"floor": -4, "ceil": -0.8, "light": [0.9, 0.7, 0.5], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "e": {"floor": -4, "ceil": -0.8, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_girder", "floor_tex": "exit_pad"},
    # what opens by itself
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "header": "wall_ice", **DOOR},
    "{": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "pumps"}, "header": "wall_pipes", **DOOR},
    "(": {"floor": -4, "door": {"to": -1.4, "speed": 3.2, "wait": 1e9, "trap": "down"}, "header": "wall_ice", **DOOR},
    "n": {"floor": 0, "ceil": 3, "light": [0.7, 0.34, 0.26], "wall": "wall_ice", "floor_tex": "floor_grate"},
    "b": {"floor": -4, "ceil": -1, "light": [0.7, 0.34, 0.26], "wall": "wall_ice", "floor_tex": "floor_grate"},
    # secrets
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_ice", **DOOR},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_metal", **DOOR},
    "%": {"floor": -4, "door": {"to": -1.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": "wall_ice", **DOOR},
    "0": {"floor": -4, "ceil": -1.2, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "k": {"floor": 0, "ceil": 2.8, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
}

# the lift, the corridor, the lamp room north of it, the office south of it, the lock before the yard
rect("a", 3, 38, 6, 41)
rect("A", 4, 39, 5, 40)
rect("D", 7, 39, 7, 40)
rect("h", 8, 38, 16, 41)
rect("a", 8, 30, 15, 36)
rect("A", 11, 32, 12, 33)
rect("h", 10, 37, 11, 37)
rect("a", 8, 43, 15, 50)
rect("A", 11, 46, 12, 47)
rect("h", 13, 42, 14, 42)
rect("D", 17, 39, 17, 40)
rect("h", 18, 38, 20, 41)
rect("D", 21, 39, 21, 40)
# the yard: a ledge in the north, the shaft in the south
rect("S", 22, 29, 35, 50)
rect("s", 23, 29, 28, 31)
rect("R", 29, 29, 35, 31)
rect("!", 28, 51, 29, 51)
rect("k", 26, 52, 31, 55)
rect("D", 36, 39, 36, 40)
# the drift where the carts were sorted
rect("m", 37, 35, 45, 44)
rect("D", 46, 39, 46, 40)
rect("D", 41, 45, 42, 45)
# the lake: an island, thin ice round it, a scaffold over the shore
rect("L", 47, 28, 74, 51)
rect("i", 49, 30, 72, 49)
for a in range(6):
    for b in range(6):
        rect("pq"[(a + b) % 2], 52 + a * 3, 31 + b * 3, 54 + a * 3, 33 + b * 3)
for a, b in ((0, 1), (4, 0), (5, 4), (1, 5), (3, 4), (1, 1)):
    rect("w", 52 + a * 3, 31 + b * 3, 54 + a * 3, 33 + b * 3)
rect("I", 58, 37, 63, 42)
rect("u", 64, 28, 68, 29)
rect("J", 69, 28, 74, 31)
# south: the canteen, the generators, the pumps, those who froze and were carried in
rect("c", 37, 46, 45, 52)
rect("c", 43, 53, 44, 53)
rect("P", 43, 54, 52, 62)
rect("P", 53, 57, 53, 58)
rect("D", 60, 52, 61, 52)
rect("P", 54, 53, 66, 63)
rect("Q", 60, 54, 61, 55)
rect("Q", 47, 57, 48, 58)
rect("W", 56, 56, 58, 60)
rect("W", 63, 56, 64, 60)
rect("U", 60, 64, 60, 64)
rect("{", 56, 64, 57, 64)
rect("n", 54, 65, 59, 67)
rect("P", 67, 57, 67, 58)
rect("o", 68, 54, 76, 62)
rect("?", 77, 57, 77, 58)
rect("k", 78, 55, 81, 60)
# north: the old drifts, shut by ice
rect("G", 54, 27, 55, 27)
rect("m", 50, 17, 59, 26)
rect("m", 49, 21, 49, 22)
rect("m", 40, 17, 48, 25)
rect("m", 55, 16, 56, 16)
rect("f", 51, 6, 61, 15)
rect("!", 62, 10, 62, 11)
rect("k", 63, 8, 67, 13)
rect("m", 60, 20, 60, 21)
rect("m", 61, 17, 69, 24)
rect("m", 62, 25, 63, 26)
rect("G", 62, 27, 63, 27)
# east: down to where it is warm
rect("r", 75, 39, 75, 40)
rect("v", 76, 38, 83, 41)
rect("C", 84, 33, 96, 46)
rect("N", 89, 32, 90, 32)
rect("N", 85, 23, 95, 31)
rect("K", 90, 22, 90, 22)
rect("%", 96, 26, 96, 27)
rect("0", 97, 24, 101, 29); rect("%", 96, 51, 96, 52); rect("0", 97, 48, 101, 54)
rect("t", 89, 47, 90, 47)
rect("t", 85, 48, 95, 55)
rect("g", 89, 56, 90, 56)
rect("x", 87, 57, 92, 61)
rect("e", 89, 59, 90, 60)
# closets
rect("[", 75, 34, 75, 35)
rect("n", 76, 32, 79, 36)
rect("[", 75, 45, 75, 46)
rect("n", 76, 43, 79, 48)
rect("(", 97, 36, 97, 37)
rect("b", 98, 34, 101, 38)
rect("(", 97, 42, 97, 43)
rect("b", 98, 40, 101, 45)

E, W, S, N = 90, -90, 0, 180  # where the dead look
LX, LZ = 61.0, 40.0  # the middle of the lake
HX, HZ = 90.5, 40.0  # the middle of the hall below

things = [
    # the lift, the corridor, the rooms of the shift
    ["box", 3.6, 41.4, "medkit_small"], ["bench", 9.6, 41.5, N], ["locker", 15.4, 38.3, "shells"], ["locker", 16.3, 38.3], ["extinguisher", 16.8, 41.6, W], ["worker_sits", 11.9, 41.7, "", N],
    ["med", 15.76, 35.4], ["gun_shotgun", 12.0, 31.2], ["shells", 9.0, 36.2], ["worker_hugs", 15.6, 33.9, "note:note_mine_lamps", W], ["locker", 15.7, 31.3, "bullets"], ["locker", 15.7, 32.2],
    ["terminal", 9.2, 50.5, "mine1"], ["gun_rifle", 12.2, 49.4], ["bullets", 15.2, 44.0], ["armor", 8.7, 43.8], ["foreman_sits", 8.4, 48.6, "", E], ["locker", 12.4, 50.7, "medkit"], ["locker", 13.3, 50.7],
    ["ammo", 18.4, 41.7], ["bones", 20.2, 38.6],
    # the yard: nobody is there, only what he left
    ["brazier", 25.2, 45.4], ["med", 22.3, 43.6], ["shells", 31.4, 34.4], ["bullets", 23.0, 49.8], ["cells", 34.6, 30.4], ["grenades", 32.0, 29.8], ["medkit", 29.8, 30.0], ["box", 34.8, 42.8, "shells"], ["box", 22.8, 36.6, "bullets"],
    ["soldier_back", 27.6, 38.6, "scrap", 60], ["soldier_half", 31.6, 41.0, "shells", 120], ["soldier_sits", 35.6, 47.6, "note:note_mine_tracks", W], ["soldier_crawls", 26.4, 44.0, "", 30], ["barrel", 34.9, 49.6], ["barrel", 34.2, 50.3],
    ["armor_big", 27.0, 54.8], ["rage", 30.8, 54.6], ["grenades", 31.0, 52.8], ["part", 26.8, 52.8],
    # the drift
    ["checkpoint", 38.8, 40.0, 0], ["checkpoint", 60.4, 60.6, -90], ["medkit", 66.0, 61.6], ["shells", 58.6, 54.0], ["bullets", 65.8, 65.0], ["shells", 60.0, 54.0], ["bullets", 45.4, 53.8], ["cells", 66.4, 54.6], ["ammo", 44.6, 35.3], ["shells", 37.8, 43.4], ["bullets", 39.0, 44.2], ["medkit", 45.0, 43.6], ["soldier_curled", 43.0, 42.2, "", 200], ["bones", 40.6, 36.0],
    # the lake
    ["sniper", 72.0, 29.8, 160], ["hunter", 71.0, 33.4, 180], ["shooter", 72.0, 38.6, 180], ["medkit", 48.6, 31.6], ["crawler", 62.0, 30.4, 180], ["crawler", 57.0, 50.0, 180], ["stalker", 50.2, 31.0, 90], ["hunter", 72.6, 46.0, 180], ["shooter", 60.6, 40.0, 180], ["moth", 60.0, 37.8, 180, "23"],
    ["lurker", 73.0, 48.0, 180], ["armor", 47.6, 44.6], ["medkit", 47.6, 42.8], ["medkit_small", 72.4, 44.0], 
    ["shield", 61.0, 40.0], ["gun_lance", 59.4, 38.4], ["cells", 62.4, 41.4], ["medkit", 59.2, 41.6], ["grenades", 73.4, 28.9], ["medkit", 70.0, 28.8], ["shells", 48.0, 43.4], ["bullets", 48.2, 35.6], ["cells", 72.8, 33.6], ["shells", 56.6, 50.8], ["medkit_small", 67.0, 50.6], ["medkit", 50.8, 48.6], ["fuel", 73.4, 36.6], ["medkit_small", 56.4, 28.8],
    ["barrel", 65.0, 51.0], ["barrel", 66.1, 50.9], ["barrel", 48.0, 33.2], ["soldier_kneels", 50.6, 41.4, "scrap", 90], ["soldier_headless", 63.4, 50.6, "scrap", 100], ["soldier_crawls", 70.8, 36.4, "", 200], ["worker_curled", 61.0, 43.4 - 1.6, "", 20], ["soldier_sits", 57.6, 28.5, "bullets", S],
    ["brute", 77.6, 33.6, 180], ["crawler", 78.4, 35.2, 180], ["stalker", 78.0, 45.0, 180], ["hunter", 77.6, 46.6, 180], ["caller", 78.8, 44.2, 180, "3"],
    # the canteen
    ["worker_lies", 41.0, 51.0, "note:note_mine_supper", 70], ["medkit", 37.7, 51.0], ["medkit_small", 45.2, 47.0], ["crawler", 38.8, 49.6, 90, "r"],
    # the generators
    ["burster", 50.6, 56.0, 180], ["stalker", 45.0, 57.6, -90], ["shooter", 51.8, 61.0, 180], ["medkit", 45.0, 60.4], ["medkit_small", 51.0, 62.6], ["crawler", 48.4, 59.0, 180, "c"], ["welder_sits", 43.4, 59.6, "", E], ["cells", 44.0, 61.8], ["shells", 52.2, 54.8], ["console", 43.5, 56.6, E],
    # the pumps
    ["shooter", 65.4, 61.4, 180], ["hunter", 60.6, 58.6, -90], ["crawler", 65.8, 57.0, 180, "23"], ["caller", 55.0, 54.6, 0], 
    ["bullets", 54.6, 62.8], ["medkit", 66.4, 53.6], ["armor", 54.6, 53.7], ["gun_launcher", 60.9, 60.6], ["grenades", 65.6, 63.4], ["bottle", 59.0, 63.6], ["guard_sits", 62.4, 63.7, "note:note_mine_pumps", N],
    ["brute", 55.4, 66.4, -90], ["crawler", 58.0, 66.2, -90], ["burster", 58.6, 67.2, -90, "23"],
    # the ward
    ["lurker", 74.6, 60.0, 180], ["crawler", 71.0, 57.6, 180, "r"], ["shooter", 75.6, 56.0, 180, "23"], ["med", 72.4, 54.3], ["medkit", 76.4, 54.6], ["medkit_small", 68.6, 61.8], ["medic_sits", 76.6, 60.6, "note:note_mine_ward", W], ["medic_headless", 72.6, 59.2, "scrap", 40],
    ["double", 80.8, 57.4], ["cells", 78.8, 55.8], ["medkit", 80.8, 60.2], ["part", 78.8, 60.2],
    # the old drifts
    ["terminal", 58.0, 17.5, "mine2"], ["crawler", 53.6, 19.4, 90], ["hunter", 57.4, 23.0, 90], ["shooter", 58.6, 19.0, 180], ["crawler", 55.0, 18.4, 90, "c"], ["warder", 54.4, 23.6, 90, "3"], ["shells", 59.4, 26.2], ["medkit", 53.8, 26.2], ["welder_lies", 53.2, 21.6, "scrap", 60],
    ["burster", 45.8, 19.8, 0], ["shooter", 42.4, 24.2, 0], ["stalker", 47.6, 24.0, 0, "23"], ["barrel", 41.0, 18.0], ["barrel", 41.8, 17.7], ["barrel", 41.1, 18.9], ["barrel", 48.2, 25.2], ["guard_sits", 44.6, 25.6, "note:note_mine_blast", N], ["grenades", 43.6, 17.8], ["fuel", 44.6, 17.8], ["gun_burner", 45.6, 18.0], ["bullets", 48.2, 17.8],
    ["warder", 67.0, 21.8, 180], ["crawler", 63.0, 18.6, 180], ["crawler", 68.6, 18.2, 180, "r"], ["shooter", 64.4, 24.0, 180, "23"], ["cells", 69.2, 24.2], ["medkit_small", 61.8, 24.0], ["shells", 69.2, 17.8], ["worker_hugs", 61.4, 18.8, "note:note_mine_store", E],
    # the face of the mine: the foreman has the card
    ["key_red", 56.4, 10.6], ["foreman_lies", 57.6, 9.6, "note:note_mine_face", 40], ["brute", 58.6, 13.0, 90], ["stalker", 53.4, 10.0, 90], ["stalker", 59.6, 8.4, 90], ["lurker", 53.4, 8.4, 90, "23"], ["armor", 51.8, 14.8], ["bullets", 60.8, 14.6], ["medkit", 52.2, 7.2], ["cells", 60.6, 7.0],
    ["armor_big", 65.6, 8.8], ["double", 67.0, 10.6], ["shells", 63.8, 12.8], ["grenades", 66.6, 12.8],
    # below
    ["checkpoint", 85.6, 40.0, 0], ["stalker", 93.6, 36.4, 180], ["shooter", 95.4, 41.0, 180], ["hunter", 92.4, 44.0, 180], ["sniper", 95.6, 39.0, 180], ["crawler", 88.6, 35.0, 180], ["warder", 93.0, 40.6, 180, "23"], ["brute", 90.4, 38.0, 180, "3"],
    ["medkit", 85.0, 36.8], ["shells", 85.0, 43.0], ["cells", 92.6, 33.8], ["bullets", 88.0, 46.2], ["medkit", 95.4, 34.8 + 0.6], ["fuel", 93.0, 46.2], ["soldier_curled", 87.2, 41.4, "cells", 100], ["soldier_half", 91.8, 35.4, "scrap", 20],
    ["crawler", 88.4, 27.4, 90], ["stalker", 93.4, 29.0, 90], ["crawler", 92.6, 25.0, 90, "c"], ["burster", 86.6, 30.0, 90, "23"], ["shells", 85.8, 31.2], ["medkit", 95.2, 31.2], ["worker_hugs", 85.4, 28.6, "note:note_mine_warm", E], ["grenades", 86.0, 24.0],
    ["double", 100.6, 26.4], ["armor_big", 100.4, 51.4], ["rage", 98.6, 53.6], ["medkit", 100.6, 53.8], ["grenades", 98.4, 49.0], ["armor", 98.6, 24.8], ["medkit", 98.6, 29.2], ["cells", 100.8, 29.0],
    ["shooter", 92.8, 52.4, -90], ["hunter", 88.0, 51.4, -90], ["burster", 92.6, 50.4, -90, "23"], ["medkit", 85.6, 48.8], ["bullets", 95.2, 48.8], ["shells", 95.2, 55.2], ["soldier_sits", 85.4, 51.2, "scrap", E],
    ["lurker", 99.4, 36.0, 180], ["crawler", 100.4, 35.0, 180], ["burster", 100.4, 37.4, 180, "23"], ["brute", 99.8, 42.4, 180], ["stalker", 100.6, 44.0, 180], ["hunter", 99.6, 41.0, 180, "3"],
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
    props.append({"what": "shade", "at": [x, y + 0.2, z], "rod": rod, "color": color + ("~" + more["fx"] if "fx" in more else "")})
    return {"at": [x, y, z], "to": [x, floor, z + 0.1], "color": color, "power": power, "reach": reach, "beam": [0.35, 2.6, 0.18, y - floor - 0.5, 0.0], "shadow": shadow, **DOWN, **more}


def timber(x, y, z, along, wide, high):
    return {"what": "timber", "at": [x, y, z], "along": along, "wide": wide, "high": high}


def rails(y, *way):
    return {"what": "rails", "at": [way[0][0], y, way[0][1]], "way": [list(q) for q in way]}


def ring(cx, cz, r, n, seed):
    """Icicles round a dome."""
    return [[round(cx + cos(radians(i * 360 / n + seed)) * (r + (i * seed) % 7 * 0.28), 2), round(cz + sin(radians(i * 360 / n + seed)) * (r + (i * seed) % 7 * 0.28), 2), 0.7 + (i * 37 % 10) * 0.13] for i in range(n)]


OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
LAMP = "ffb468"
props = []
lights = [
    {"at": [10.4, 2.8, 48.0], "color": AMBER, "power": 5, "reach": 8, "halo": 1.6}, {"at": [14.0, 2.9, 40.0], "color": LAMP, "power": 6, "reach": 9, "halo": 1.7}, {"at": [9.6, 2.9, 40.0], "color": LAMP, "power": 4, "reach": 7, "fx": "flicker", "halo": 1.6},
    # the yard: warm lamps at the shaft and at the gate, one finds them through the snow
    {"at": [29.5, 6.6, 44.5], "color": AMBER, "power": 16, "reach": 12, "halo": 2.2}, {"at": [25.2, 1.5, 45.4], "color": "ff9a40", "power": 2, "reach": 9, "fx": "fire"},
    *[{"at": [35.5, 2.4, z], "color": AMBER, "power": 13, "reach": 11, "fx": "fire", "halo": 2.6, "extra": True} for z in (38.2, 41.8)],
    {"at": [22.5, 2.6, 38.2], "color": AMBER, "power": 8, "reach": 8, "halo": 1.8, "extra": True},
    # the drift
    {"at": [41.5, 3.7, 37.0], "color": LAMP, "power": 10, "reach": 11, "halo": 1.8}, {"at": [41.5, 3.7, 43.0], "color": LAMP, "power": 9, "reach": 10, "halo": 1.8},
    # the lake glows from below, light falls onto the island
    {"at": [LX, 12.6, LZ], "to": [LX, 0.4, LZ + 0.1], "color": "bfe4ff", "power": 40, "reach": 20, "beam": [0.5, 10.0, 0.5, 4.6, 0.0], **DOWN},
    *[{"at": [LX + 5.5 * x, 9.4, LZ + 5.5 * z], "color": "6ab8ff", "power": 10, "reach": 10} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))],
    *[{"at": [x, 0.8, z], "color": "2cb0ff", "power": 7, "reach": 9, "fx": "pulse"} for x, z in ((53.5, 35.5), (65.5, 32.5), (68.5, 44.5), (56.5, 47.5))],
    {"at": [50.0, 5.4, 31.0], "color": COLD, "power": 10, "reach": 12, "halo": 1.8}, {"at": [72.0, 5.4, 49.0], "color": COLD, "power": 10, "reach": 12, "halo": 1.8}, {"at": [71.6, 5.6, 32.0], "color": LAMP, "power": 9, "reach": 11, "halo": 1.8}, {"at": [50.0, 5.4, 48.6], "color": COLD, "power": 9, "reach": 12, "halo": 1.8},
    {"at": [48.4, 3.4, 40.0], "color": LAMP, "power": 9, "reach": 10, "halo": 1.6}, {"at": [73.6, 3.4, 40.0], "color": "ff5a40", "power": 9, "reach": 10, "halo": 1.6},
    # south
    {"at": [41.4, 2.9, 49.4], "color": LAMP, "power": 9, "reach": 9, "halo": 1.6}, {"at": [47.8, 4.3, 60.8], "color": LAMP, "power": 9, "reach": 11, "halo": 1.8, "fx": "flicker"}, {"at": [44.8, 4.3, 55.6], "color": LAMP, "power": 8, "reach": 10, "halo": 1.8},
    {"at": [57.5, 0.8, 58.5], "color": "2cb0ff", "power": 6, "reach": 9, "fx": "pulse"}, {"at": [64.0, 0.8, 58.5], "color": "2cb0ff", "power": 6, "reach": 9, "fx": "pulse"}, {"at": [60.6, 3.8, 61.8], "color": LAMP, "power": 11, "reach": 11, "halo": 1.8},
    {"at": [55.2, 4.0, 55.0], "color": LAMP, "power": 8, "reach": 10, "halo": 1.8}, {"at": [65.4, 4.0, 62.0], "color": LAMP, "power": 8, "reach": 10, "halo": 1.8},
    {"at": [70.4, 2.9, 56.4], "color": COLD, "power": 7, "reach": 9, "halo": 1.6}, {"at": [74.0, 2.9, 60.2], "color": COLD, "power": 7, "reach": 9, "halo": 1.6, "fx": "flicker"},
    # north: lamps of the drifts, the crystals shine themselves
    {"at": [55.0, 4.0, 24.6], "color": "ffb060", "power": 9, "reach": 10, "halo": 1.8}, {"at": [57.0, 4.0, 19.4], "color": "ffb060", "power": 8, "reach": 10, "halo": 1.8}, {"at": [52.0, 4.0, 19.8], "color": "ffb060", "power": 7, "reach": 9, "halo": 1.8, "fx": "flicker"},
    {"at": [44.4, 3.8, 21.4], "color": "ffb060", "power": 10, "reach": 11, "halo": 1.8}, {"at": [65.4, 3.8, 20.8], "color": "ffb060", "power": 9, "reach": 11, "halo": 1.8}, {"at": [67.6, 1.4, 18.8], "color": "5cc8ff", "power": 6, "reach": 8, "fx": "pulse"},
    {"at": [56.4, 4.2, 11.0], "color": "9fdcff", "power": 12, "reach": 12, "halo": 1.8}, {"at": [52.6, 1.6, 7.6], "color": "3ac8ff", "power": 8, "reach": 9, "fx": "pulse"}, {"at": [60.4, 1.6, 13.6], "color": "3ac8ff", "power": 7, "reach": 9, "fx": "pulse"},
    # below: cold from above, warm out of the cracks
    {"at": [HX, 7.6, HZ], "to": [HX, -4.0, HZ + 0.1], "color": "d2ecff", "power": 36, "reach": 18, "beam": [0.5, 9.0, 0.45, 4.2, 0.0], **DOWN},
    *[{"at": [HX + 3.6 * x, 5.0, HZ + 3.6 * z], "color": "6ab8ff", "power": 8, "reach": 9} for x, z in ((1, 0), (-0.5, 0.87), (-0.5, -0.87))],
    *[{"at": [x, 0.4, z], "color": BLUE, "power": 10, "reach": 11, "halo": 2.0} for x, z in ((86.4, 35.4), (94.6, 44.8))], {"at": [94.8, 0.6, 35.2], "color": COLD, "power": 8, "reach": 10}, {"at": [86.2, 0.6, 44.6], "color": COLD, "power": 8, "reach": 10},
    {"at": [87.0, -2.6, 25.4], "color": "ff6a38", "power": 8, "reach": 9, "fx": "pulse"}, {"at": [93.8, -2.6, 29.6], "color": "ff6a38", "power": 7, "reach": 9, "fx": "pulse"}, {"at": [90.4, -0.2, 27.4], "color": "ffc89a", "power": 9, "reach": 10, "halo": 1.8},
    {"at": [87.4, -0.6, 51.6], "color": LAMP, "power": 9, "reach": 10, "halo": 1.8}, {"at": [93.0, -0.6, 52.4], "color": LAMP, "power": 9, "reach": 10, "halo": 1.8, "fx": "flicker"}, {"at": [90.0, -1.5, 58.6], "color": AMBER, "power": 6, "reach": 8, "fx": "pulse"},
]
lights += [shaded(11.9, 2.7, 33.4, 0, LAMP, 15, reach=8, rod=0.3, shadow=True), shaded(41.4, 2.7, 49.4, 0, LAMP, 14, reach=8, rod=0.3), shaded(72.4, 2.7, 58.2, 0, "cfe6ff", 14, reach=8, rod=0.3, fx="flicker")]
props += [
    # what happened in the rooms of the shift, footsteps into the storm
    *on(trail((12.0, 41.0), (15.0, 40.2), (19.6, 40.0))), stain(HAND, 17.0, 1.35, 41.4, 0.62, out=OUT_W, turn=0), spot(SPLAT2, 9.4, 45.4, 1.0),
    *[stain(STEPS, 23.0 + i * 1.15, 0, 39.7 + (i % 2) * 0.32, 0.7, turn=90) for i in range(10)], spot(SPLAT, 27.0, 39.4, 1.2), *on(trail((31.4, 41.4), (33.4, 44.0), (34.8, 46.8))),
    # the drift
    timber(41.5, 0, 36.4, "z", 9, 4.2), timber(41.5, 0, 43.4, "z", 9, 4.2), rails(0, (37.2, 40.0), (45.8, 40.0)), spot(POOL, 42.6, 41.0, 1.3), cable([37.1, 4.0, 36.0], [45.9, 4.1, 38.0], 0.7),
    # the lake
    {"what": "dome", "at": [LX, 0, LZ], "r": 9.0, "spring": 8, "top": 14.5, "ribs": 14, "tex": "wall_ice", "sky": "#9fdcff"},
    {"what": "icicles", "at": [LX, 0, LZ], "all": ring(LX, LZ, 9.4, 40, 11)},
    *[{"what": "chain", "at": [LX + x, 7.9, LZ + z], "long": n, "hook": True} for x, z, n in ((-10.4, 3.0, 2.6), (10.8, 4.0, 3.4), (4.2, 10.2, 2.2))],
    rails(0, (47.2, 40.0), (50.8, 40.0)), *on(trail((60.4, 42.0), (56.0, 45.4), (50.8, 45.0))), spot(SPLAT3, 70.8, 38.0, 1.2), spot(POOL, 60.4, 40.4, 1.3), cable([47.2, 6.4, 34.0], [56.0, 7.4, 28.2], 1.0),
    # south
    rails(0, (61.0, 53.6), (61.0, 55.0)), cable([54.1, 4.2, 55.0], [66.9, 4.4, 58.0], 0.9), *torn([49.6, 4.8, 58.4], [49.8, 2.2, 58.7]),
    {"what": "steam", "at": [59.6, 0.1, 57.4], "way": [-0.4, 1.0, 0.1], "on": 1.6, "off": 3.0, "power": 3.2}, {"what": "steam", "at": [65.6, 0.1, 59.6], "way": [0.4, 1.0, 0.1], "on": 1.4, "off": 3.6, "power": 3.2},
    *on(trail((61.4, 62.4), (66.8, 58.4), (72.0, 58.6))), spot(SPLAT2, 41.0, 48.2, 1.0), spot(SPLAT, 47.0, 56.4, 1.1),
    # north
    timber(55.0, 0, 25.6, "x", 3, 4.2), timber(55.0, 0, 21.6, "z", 9.6, 4.2), timber(65.4, 0, 21.0, "z", 8.6, 4.2), timber(44.5, 0, 21.4, "z", 8.6, 4.2), timber(63.0, 0, 25.6, "x", 1.9, 3.4),
    rails(0, (55.6, 26.6), (55.6, 11.6)), rails(0, (55.6, 21.0), (68.4, 21.0)), cable([50.1, 4.0, 19.0], [59.9, 4.1, 24.0], 0.8), spot(POOL, 56.8, 11.0, 1.5), *on(trail((56.4, 11.8), (55.6, 15.6), (55.2, 19.0))), spot(SPLAT3, 65.0, 19.6, 1.1),
    {"what": "icicles", "at": [56, 0, 11], "all": [[52.4 + (i * 29 % 80) / 10, 7.2 + (i * 53 % 76) / 10, 0.35 + (i % 5) * 0.14] for i in range(24)]},
    # below
    {"what": "dome", "at": [HX, 0, HZ], "r": 5.4, "spring": 4, "top": 9.4, "ribs": 12, "tex": "wall_ice", "sky": "#9fdcff"}, {"what": "icicles", "at": [HX, -4, HZ], "all": ring(HX, HZ, 5.7, 26, 13)},
    timber(77.0, -0.3, 40.0, "x", 4, 3.3), timber(80.0, -1.8, 40.0, "x", 4, 3.6), rails(-4, (90.0, 47.2), (90.0, 55.8)), spot(POOL, 89.4, 42.6, 1.6), spot(SPLAT, 93.6, 37.4, 1.2), *on(trail((90.0, 44.0), (90.0, 48.0), (88.0, 51.0))),
    {"what": "steam", "at": [88.4, -3.9, 26.4], "way": [0.1, 1.0, 0.2], "on": 2.0, "off": 2.4, "power": 3.4}, {"what": "steam", "at": [93.8, -3.9, 27.6], "way": [-0.2, 1.0, 0.0], "on": 1.8, "off": 3.0, "power": 3.2},
    # what they wrote
    words("dont_wake", 12.6, 2.2, 38.0, OUT_S, 0.8), words("no_down", 8.0, 2.0, 45.0, OUT_E, 0.8), words("counted", 13.6, 2.3, 30.0, OUT_S, 0.8), words("storm_wait", 20.4, 2.0, 42.0, OUT_N, 0.8), words("behind_them", 46.0, 2.0, 37.4, OUT_W, 0.8), words("breathe", 60.0, 2.0, 24.4, OUT_W, 0.8),
    words("draught", 62.0, 1.9, 13.0, OUT_W, 0.8), words("still_alive", 72.0, 2.2, 63.0, OUT_N, 0.8), words("god_below", 96.0, -2.0, 29.0, OUT_W, 0.7), words("not_ours", 85.0, -2.0, 50.0, OUT_E, 0.8), words("saw_door", 40.0, 2.0, 24.6, OUT_E, 0.8),
]
props += bled(things, height)


# ---------- since 28.12.2026 three times as large: the halls above are drawn out, what follows is written in the new places ----------
X, Z = m.grow({22: 4, 34: 6, 39: 5, 43: 6, 50: 6, 70: 6, 86: 6, 94: 6}, {12: 5, 23: 4, 33: 7, 48: 7, 61: 4}, things, lights, props)
for q in props:
    if "way" in q and isinstance(q["way"][0], list):
        q["way"] = [[X(u), Z(v)] for u, v in q["way"]]
    if "all" in q:
        q["all"] = [[X(u), Z(v), long] for u, v, long in q["all"]]
m.grid += [["#"] * m.w for _ in range(40)]
m.h = len(m.grid)
NEW_THINGS, NEW_PLACES = [], []


def door(floor=0, header="wall_door", high=2.6, **more):
    return {"floor": floor, "door": {"to": floor + high, "speed": 4, "wait": 3.5, **more}, "header": header, **DOOR}


CAVERN = {"wall": "wall_rock", "ceil_tex": "wall_rock", "riser": "wall_rock"}
legend.update({
    # the sorting hall with its trestle
    "M": {"floor": 0, "ceil": 8, "light": [0.8, 0.76, 0.72], "floor_tex": "floor_slab", **CAVERN},
    "j": {"floor": 2.6, "ceil": 8, "light": [0.86, 0.8, 0.72], **{**CAVERN, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    "1": {"stairs": {"dir": "x+", "from": 0, "to": 2.6}, "ceil": 8, "light": [0.86, 0.8, 0.72], **{**CAVERN, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    # the settlement of the shift; its power house opens the way to the pumps
    "H": {"floor": 0, "ceil": 3.2, "light": [0.9, 0.78, 0.62], "ceil_tex": "ceil_panel", **HUT},
    "l": {"floor": 0, "ceil": 3.2, "light": [1.1, 1.0, 0.85], "ceil_tex": "ceil_lamp", **HUT},
    "d": {"floor": 0, "ceil": 3.4, "light": [0.78, 0.76, 0.72], "ceil_tex": "ceil_panel", "wall": "wall_metal", "floor_tex": "floor_slab"},
    "E": {"floor": 0, "ceil": 4.4, "light": [0.8, 0.72, 0.62], "wall": "wall_pipes", "floor_tex": "floor_iron", "ceil_tex": "wall_metal"},
    "T": {"solid": True, "wall": "wall_switch", "switch": {"id": "power", "say": "ПИТАНИЕ ЕСТЬ. ВОРОТА НАСОСНОЙ ОТКРЫТЫ"}},
    "Y": {"floor": 0, "door": {"to": 2.6, "speed": 1.6, "wait": 1e9, "trap": "power", "shown": True}, "header": "wall_hazard", **DOOR},
    "9": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "power"}, "header": "wall_metal", **DOOR},
    # the old workings; what lies before the face is blown away
    "X": {"floor": 0, "ceil": 7, "light": [0.95, 1.15, 1.4], "floor_tex": "floor_ice", **{**CAVE, "ceil_tex": "wall_rock"}},
    "B": {"solid": True, "wall": "wall_switch", "switch": {"id": "blast", "say": "ЗАВАЛ ПЕРЕД ЗАБОЕМ ВЗОРВАН"}},
    "F": {"floor": 0, "door": {"to": 3.0, "speed": 6, "wait": 1e9, "trap": "blast", "shown": True}, "header": "wall_rock", **{**DOOR, "wall": "wall_rock"}},
    # the quarry under the ice
    "y": {"stairs": {"dir": "z-", "from": -8, "to": -4}, "ceil": -0.2, "light": [0.8, 0.8, 0.9], **{**CAVE, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    "O": {"floor": -8, "ceil": 7, "light": [0.56, 0.72, 0.95], "floor_tex": "floor_ice", **CAVE},
    "V": {"floor": -5.2, "ceil": 7, "light": [0.7, 0.8, 0.95], **{**CAVE, "floor_tex": "floor_snow", "riser": "wall_ice"}},
    "2": {"stairs": {"dir": "x-", "from": -8, "to": -5.2}, "ceil": 7, "light": [0.7, 0.8, 0.95], **{**CAVE, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    "3": {"stairs": {"dir": "x+", "from": -8, "to": -5.2}, "ceil": 7, "light": [0.7, 0.8, 0.95], **{**CAVE, "floor_tex": "floor_grate", "riser": "wall_girder"}},
    "8": {**WATER, "floor": -8.5, "ceil": 7, **CAVE},
    "6": {"solid": True, "wall": "wall_switch", "switch": {"id": "deep", "say": "СПУСК В ГЛУБИНУ ОТКРЫТ"}},
    "5": {"floor": -5.2, "door": {"to": -2.2, "speed": 1.6, "wait": 1e9, "trap": "deep", "shown": True}, "header": "wall_hazard", **DOOR},
    "7": {"floor": -5.2, "ceil": -2, "light": [0.9, 0.7, 0.5], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "z": {"floor": -5.2, "ceil": -2, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_girder", "floor_tex": "exit_pad"},
    "4": {"floor": -8, "door": {"to": -5.4, "speed": 3.2, "wait": 1e9, "trap": "deep"}, "header": "wall_ice", **DOOR},
    "Z": {"floor": -8, "ceil": -5, "light": [0.7, 0.34, 0.26], "wall": "wall_ice", "floor_tex": "floor_grate"},
})
# the long rooms of the shift are two rooms each
rect("#", 8, 45, 15, 45)
rect("a", 10, 45, 11, 45)
rect("#", 8, 66, 15, 66)
rect("a", 12, 66, 13, 66)
# the sorting hall: a trestle along its north and east side, posts under the roof
rect("M", 47, 39, 66, 60)
rect("j", 54, 39, 66, 42)
rect("j", 63, 43, 66, 49)
rect("1", 48, 40, 53, 41)
for x, z in ((53, 47), (59, 47), (53, 53), (59, 53)):
    rect("#", x, z, x, z)
# the canteen and beside it where they washed
rect("#", 61, 62, 61, 75)
rect("c", 61, 71, 61, 72)
rect("#", 58, 76, 63, 76)
# the lake: thin ice in a ring round the island, open water in it, two shoals
rect("L", 68, 37, 107, 74)
rect("i", 70, 39, 105, 72)
for a in range(1, 9):
    for b in range(1, 9):
        rect("pq"[(a + b) % 2], 73 + a * 3, 41 + b * 3, 75 + a * 3, 43 + b * 3)
for a, b in ((1, 1), (2, 1), (1, 2), (6, 1), (7, 3), (8, 3), (2, 5), (1, 6), (5, 7), (6, 7), (7, 6), (3, 7), (4, 2), (7, 7), (2, 4)):
    rect("w", 73 + a * 3, 41 + b * 3, 75 + a * 3, 43 + b * 3)
rect("I", 85, 53, 90, 58)
rect("I", 79, 62, 81, 64)
rect("I", 94, 47, 96, 49)
rect("u", 91, 37, 95, 38)
rect("J", 96, 37, 107, 40)
# the gates to the pumps wait for the current
rect("P", 58, 91, 67, 92)
rect("P", 65, 90, 67, 90)  # from the generators to the settlement
m.swap("D", "Y", (86, 75, 90, 75))
rect("Y", 80, 80, 80, 81)
# the settlement: one corridor, three rooms on each side, the power house at its end
rect("d", 15, 91, 56, 93)
rect("D", 57, 91, 57, 92)
rect("E", 4, 87, 13, 98)
rect("D", 14, 91, 14, 92)
rect("T", 3, 92, 3, 92)
for x0, x1, at in ((46, 55, 50), (35, 44, 39), (24, 33, 28), (16, 22, 18)):
    rect("H", x0, 81, x1, 89)
    rect("D", at, 90, at + 1, 90)
    rect("l", at, 85, at + 1, 86)
for x0, x1, at in ((41, 55, 47), (28, 39, 33), (16, 26, 20)):
    rect("H", x0, 95, x1, 104)
    rect("D", at, 94, at + 1, 94)
    rect("l", at, 99, at + 1, 100)
rect("9", 20, 105, 21, 105)
rect("n", 16, 106, 25, 109)
rect("9", 50, 105, 51, 105)
rect("n", 45, 106, 54, 109)
rect("H", 34, 84, 34, 85)  # from one room into the next
# the old workings in the north-west
rect("X", 24, 7, 53, 34)
rect("m", 54, 27, 54, 28)
rect("B", 38, 6, 38, 6)
for x, z in ((33, 14), (43, 16), (31, 25), (42, 27)):
    rect("#", x, z, x + 2, z + 2)
rect("F", 82, 21, 83, 21)
rect("m", 23, 20, 23, 21)
rect("k", 17, 17, 22, 24)
# the quarry
m.swap("e", "x", (119, 78, 135, 92))
rect("y", 128, 89, 129, 96)
rect("O", 102, 97, 145, 122)
rect("V", 102, 102, 109, 128)
rect("V", 138, 102, 145, 128)
rect("V", 102, 123, 145, 128)
rect("2", 110, 110, 115, 112)
rect("3", 132, 110, 137, 112)
rect("6", 146, 115, 146, 115)
rect("5", 123, 129, 124, 129)
rect("7", 120, 130, 127, 134)
rect("z", 123, 132, 124, 133)
rect("8", 120, 107, 127, 113)
rect("O", 122, 109, 125, 111)
rect("4", 105, 96, 106, 96)
rect("Z", 102, 91, 109, 95)
rect("4", 142, 96, 143, 96)
rect("Z", 138, 91, 145, 95)

NEW_THINGS += [
    # the sorting hall: the first fight
    ["hunter", 60.4, 50.0, 180], ["crawler", 56.0, 57.6, 180], ["shooter", 64.8, 44.6, 180], ["crawler", 50.4, 45.4, 90, "c"], ["shooter", 58.0, 40.6, 90], ["stalker", 64.6, 58.4, 180, "23"],
    ["shells", 65.8, 40.0], ["medkit", 48.0, 59.6], ["bullets", 65.6, 44.4], ["grenades", 55.0, 39.9], ["cells", 48.4, 43.2], ["barrel", 48.4, 58.6], ["barrel", 48.4, 57.6], ["shells", 52.0, 59.8],
    ["soldier_sits", 47.7, 47.6, "note:note_mine_sort", E], ["worker_kneels", 61.6, 45.4, "", 60],
    # the settlement
    ["crawler", 44.0, 92.4, 0, "c"], ["hunter", 39.6, 84.4, 90, "d"], ["burster", 29.0, 86.0, 90], ["shooter", 24.8, 92.0, 0], ["stalker", 52.6, 99.6, -90], ["crawler", 47.0, 104.0, -90, "r"], ["lurker", 37.4, 101.6, -90], ["shooter", 18.6, 100.6, -90], ["crawler", 49.4, 83.0, 90, "23"],
    ["hunter", 9.6, 95.0, 180], ["shooter", 6.4, 89.0, 0, "23"],
    ["hunter", 20.0, 107.6, -90], ["crawler", 23.6, 107.2, -90], ["stalker", 18.0, 108.0, -90, "23"], ["brute", 48.0, 107.6, -90], ["crawler", 52.6, 107.4, -90],
    ["medkit", 55.2, 82.0], ["shells", 46.6, 88.8], ["bullets", 36.0, 88.8], ["armor", 36.0, 81.8], ["medkit_small", 32.6, 82.0], ["cells", 24.8, 88.6], ["grenades", 16.8, 82.0], ["fuel", 21.8, 82.0], ["box", 21.8, 88.6, "shells"], ["box", 16.7, 88.5, "bullets"],
    ["medkit", 54.8, 103.6], ["shells", 41.8, 95.8], ["bullets", 38.8, 103.6], ["medkit", 25.8, 95.8], ["cells", 16.8, 103.6], ["med", 26.0, 91.3, S], ["checkpoint", 24.0, 92.0, 180], ["ammo", 5.0, 97.5], ["medkit", 12.6, 88.0], ["shells", 12.6, 97.6],
    ["worker_sits", 46.6, 86.0, "", E], ["guard_sits", 55.4, 97.4, "bullets", W], ["foreman_lies", 8.4, 93.6, "note:note_mine_power", 80], ["worker_lies", 30.6, 91.8, "", 95], ["worker_hugs", 28.5, 98.0, "", E],
    # the old workings: the ice gave some of them back
    ["stalker", 46.0, 22.0, 0], ["hunter", 39.0, 30.0, 0], ["shooter", 30.0, 30.4, 0], ["crawler", 36.0, 20.0, 0, "c"], ["warder", 34.0, 10.4, 45], ["crawler", 48.6, 11.0, 90], ["burster", 28.4, 19.6, 0], ["lurker", 26.0, 10.6, 0], ["sniper", 40.4, 9.0, 60, "23"], ["caller", 29.0, 14.0, 0, "3"],
    ["medkit", 52.6, 33.4], ["shells", 52.8, 24.0], ["bullets", 45.0, 33.6], ["cells", 25.2, 32.8], ["medkit", 25.0, 14.4], ["grenades", 36.0, 8.0], ["shells", 41.4, 7.8], ["medkit_small", 51.8, 8.6], ["fuel", 26.0, 24.6], ["barrel", 47.6, 30.8], ["barrel", 48.4, 31.4],
    ["armor_big", 18.0, 18.0], ["double", 18.0, 23.4], ["cells", 21.6, 18.0], ["grenades", 21.4, 23.6],
    ["worker_lies", 40.0, 8.8, "note:note_mine_fuse", 20], ["welder_sits", 45.5, 15.4, "", N], ["checkpoint", 51.0, 27.6, 180],
    # the lake is larger than it was
    ["hunter", 98.0, 70.4, 180], ["crawler", 73.0, 70.6, 0], ["moth", 72.6, 48.0, 180], ["shooter", 103.4, 60.4, 180], ["medkit", 69.4, 72.0], ["shells", 80.0, 63.0], ["bullets", 95.0, 48.0], ["medkit", 106.0, 66.0], ["cells", 72.0, 38.6], ["grenades", 100.0, 73.4],
    # the hall below
    ["hunter", 121.0, 57.0, 180], ["crawler", 136.4, 59.0, 180], ["shooter", 137.6, 46.0, 180], ["medkit", 119.6, 47.0], ["shells", 138.6, 57.6],
    # the quarry: what sleeps under the mine
    ["checkpoint", 128.6, 86.6, 90], ["ammo", 126.6, 86.8], ["medkit", 131.0, 81.0], ["shells", 126.6, 81.0],
    ["hunter", 118.0, 104.0, -45], ["stalker", 132.0, 104.6, -120], ["crawler", 114.0, 117.0, -45], ["crawler", 134.6, 118.0, -120], ["shooter", 106.0, 108.0, 0], ["shooter", 141.0, 106.0, 180], ["sniper", 124.0, 126.4, -90], ["brute", 124.0, 119.0, -90], ["warder", 107.0, 121.0, -45], ["caller", 141.6, 122.0, -120], ["moth", 124.0, 104.0, -90], ["burster", 112.0, 101.0, -20, "23"], ["lurker", 137.0, 100.0, -120, "23"], ["hunter", 130.0, 125.0, -90, "3"],
    ["brute", 105.6, 93.0, 90], ["stalker", 107.4, 92.6, 90], ["hunter", 141.0, 93.0, 90], ["stalker", 143.4, 92.6, 90, "23"],
    ["medkit", 116.4, 98.6], ["shells", 132.0, 98.4], ["bullets", 112.4, 121.0], ["cells", 135.6, 121.0], ["medkit", 103.6, 104.0], ["armor", 104.0, 126.4], ["grenades", 144.0, 104.0], ["medkit", 143.6, 126.6], ["fuel", 116.0, 125.8], ["shells", 133.0, 126.4], ["shield", 124.0, 110.0], ["bullets", 121.0, 98.4], ["medkit", 122.0, 121.4], ["cells", 103.4, 116.0],
    ["soldier_crawls", 129.6, 99.8, "scrap", 30], ["worker_kneels", 112.0, 106.0, "", 100], ["soldier_sits", 145.5, 110.0, "note:note_mine_deep", W],
]
things += NEW_THINGS

lights += [
    {"at": [121.4, -0.4, 31.6], "color": "ffb060", "power": 13, "reach": 13, "halo": 1.8}, {"at": [136.6, -0.4, 37.0], "color": COLD, "power": 13, "reach": 13, "halo": 1.8},
    # the lamp room and the office behind their new walls
    {"at": [11.5, 2.9, 41.6], "color": LAMP, "power": 6, "reach": 8, "halo": 1.6}, {"at": [11.5, 2.9, 70.0], "color": LAMP, "power": 6, "reach": 8, "halo": 1.6},
    # the yard
    {"at": [26.0, 5.0, 50.0], "color": AMBER, "power": 9, "reach": 11, "halo": 2.0, "extra": True}, {"at": [42.0, 5.0, 69.0], "color": AMBER, "power": 9, "reach": 11, "halo": 2.0, "extra": True},
    # the sorting hall
    {"at": [51.0, 6.4, 45.0], "color": LAMP, "power": 14, "reach": 13, "halo": 2.0}, {"at": [61.0, 6.4, 50.0], "color": LAMP, "power": 14, "reach": 13, "halo": 2.0}, {"at": [52.0, 6.4, 57.0], "color": COLD, "power": 10, "reach": 12, "halo": 1.8}, {"at": [64.6, 5.4, 41.0], "color": AMBER, "power": 9, "reach": 10, "halo": 1.8, "fx": "flicker"},
    {"at": [64.4, 2.9, 68.0], "color": COLD, "power": 8, "reach": 9, "halo": 1.6},
    # the lake
    *[{"at": [x, 5.6, z], "color": c, "power": 11, "reach": 13, "halo": 1.8} for x, z, c in ((71.0, 56.0, LAMP), (88.0, 72.6, COLD), (104.6, 70.0, COLD), (80.0, 39.4, COLD), (105.0, 56.0, "ff5a40"))],
    *[{"at": [x, 0.8, z], "color": "2cb0ff", "power": 8, "reach": 10, "fx": "pulse"} for x, z in ((77.5, 45.5), (96.0, 63.5), (81.0, 57.5), (99.0, 51.0))],
    # the settlement
    *[{"at": [x, 3.0, 92.4], "color": LAMP, "power": 6, "reach": 9, "halo": 1.6, **more} for x, more in ((52.0, {}), (42.0, {"fx": "flicker"}), (31.0, {}), (20.0, {}))],
    *[{"at": [x, 2.8, z], "color": c, "power": 7, "reach": 9, "halo": 1.6, **more} for x, z, c, more in ((52.6, 87.0, LAMP, {}), (38.0, 83.0, LAMP, {}), (28.6, 83.0, COLD, {}), (19.6, 87.4, AMBER, {}), (45.0, 100.0, LAMP, {}), (52.6, 101.6, AMBER, {"fx": "flicker"}), (34.0, 101.6, "ff5a40", {}), (22.0, 97.0, AMBER, {}))],
    {"at": [8.6, 3.8, 92.4], "color": AMBER, "power": 11, "reach": 11, "halo": 1.8}, {"at": [5.0, 1.4, 90.0], "color": "ff5a40", "power": 6, "reach": 7, "fx": "pulse"},
    # the old workings
    *[{"at": [x, 5.6, z], "color": c, "power": 18, "reach": 16, "halo": 1.8, **more} for x, z, c, more in ((48.6, 27.6, "ffb060", {}), (38.0, 23.0, "9fdcff", {}), (28.6, 29.6, "ffb060", {"fx": "flicker"}), (38.6, 10.4, "ffb060", {}), (28.0, 11.6, "9fdcff", {}), (49.0, 11.0, "9fdcff", {}))],
    *[{"at": [x, 1.2, z], "color": "3ac8ff", "power": 8, "reach": 9, "fx": "pulse"} for x, z in ((26.0, 18.0), (51.6, 19.0), (36.0, 32.8), (46.8, 8.6))],
    # the quarry: light falls onto the pool, lamps on the terraces
    {"at": [124.0, 11.0, 110.0], "to": [124.0, -8, 110.1], "color": "d2ecff", "power": 60, "reach": 27, "beam": [0.6, 13.0, 0.5, 6.0, 0.0], **DOWN},
    *[{"at": [x, -7.2, z], "color": "2cb0ff", "power": 10, "reach": 11, "fx": "pulse"} for x, z in ((120.6, 107.6), (127.4, 113.0), (127.4, 107.0), (120.6, 113.0))],
    *[{"at": [x, y, z], "color": c, "power": 12, "reach": 15, "halo": 2.0} for x, y, z, c in ((105.0, -1.4, 106.0, LAMP), (143.0, -1.4, 106.0, LAMP), (105.0, -1.4, 122.0, COLD), (143.0, -1.4, 122.0, "ff5a40"), (124.0, -1.4, 126.6, AMBER), (113.0, -3.0, 103.0, COLD), (135.0, -3.0, 103.0, COLD))],
    {"at": [128.9, -1.0, 92.0], "color": LAMP, "power": 8, "reach": 9, "halo": 1.6}, {"at": [124.0, -2.6, 131.6], "color": AMBER, "power": 6, "reach": 8, "fx": "pulse"},
]
props += [
    timber(57.0, 0, 50.0, "x", 18, 7.6), timber(57.0, 0, 56.0, "x", 18, 7.6), rails(0, (47.2, 56.0), (66.8, 56.0)), rails(0, (56.0, 56.0), (56.0, 60.6)), cable([47.2, 6.6, 44.0], [62.9, 7.0, 50.0], 1.2), cable([50.0, 7.4, 60.6], [66.8, 7.0, 51.0], 1.4),
    spot(POOL, 60.0, 51.6, 1.6), *trail((60.0, 52.0), (56.4, 54.6), (52.0, 55.8)), *torn([57.4, 7.6, 45.0], [57.2, 2.6, 45.3]),
    {"what": "icicles", "at": [88, 0, 56], "all": ring(88.0, 56.0, 14.0, 44, 17)}, *trail((86.0, 58.6), (79.0, 66.0), (72.0, 71.0)), rails(0, (68.2, 56.0), (74.8, 56.0)),
    *trail((52.0, 92.0), (45.0, 92.6), (38.4, 92.0), (33.0, 91.8)), spot(SPLAT2, 40.0, 85.6, 1.2), spot(POOL, 50.0, 100.4, 1.5), spot(SPLAT, 8.0, 91.0, 1.3), stain(HAND, 34.0, 1.35, 91.0, 0.62, out=OUT_S, turn=0), cable([15.2, 3.2, 91.2], [56.8, 3.2, 91.4], 0.2), *torn([26.0, 3.3, 92.0], [26.2, 1.8, 92.3]),
    timber(50.0, 0, 27.9, "x", 12, 6.6), timber(38.0, 0, 27.0, "z", 14, 6.6), timber(38.0, 0, 13.0, "z", 11, 6.6), rails(0, (54.4, 28.0), (39.4, 28.0), (39.4, 9.0)), cable([24.4, 6.2, 24.0], [53.6, 6.4, 22.0], 1.6), *trail((39.0, 10.0), (38.0, 18.0), (45.0, 24.0)), spot(POOL, 38.8, 9.0, 1.7),
    {"what": "icicles", "at": [38, 0, 20], "all": [[25.0 + (i * 71 % 280) / 10, 8.0 + (i * 113 % 256) / 10, 0.5 + (i % 6) * 0.17] for i in range(60)]},
    {"what": "dome", "at": [124.0, 0, 110.0], "r": 11.0, "spring": 7, "top": 14.0, "ribs": 16, "tex": "wall_ice", "sky": "#9fdcff"}, {"what": "icicles", "at": [124.0, -8, 110.0], "all": ring(124.0, 110.0, 11.4, 44, 13)},
    *[{"what": "chain", "at": [x, 6.9, z], "long": n, "hook": True} for x, z, n in ((112.0, 116.0, 6.0), (136.0, 103.0, 5.0), (118.0, 100.0, 7.0))],
    rails(-8, (128.9, 97.2), (128.9, 104.0), (114.0, 104.0)), spot(POOL, 124.0, 117.0, 2.0), *[{**q, "at": [q["at"][0], -8, q["at"][2]]} for q in trail((129.4, 100.4), (131.0, 108.0), (127.0, 116.6))], spot(SPLAT3, 141.0, 112.0, 1.4),
        words("no_down", 129.0, -5.4, 97.0, OUT_S, 1.0),
]
props += bled(NEW_THINGS, height)

NEW_PLACES += [
    # more of them, each as the frost found him
    ["worker_kneels", 38.6, 62.6, 210], ["soldier_kneels", 73.6, 61.0, 100], ["worker_curled", 103.6, 70.8, 40], ["worker_curled", 27.8, 31.4, 70], ["soldier_crawls", 45.0, 11.0, 200], ["soldier_curled", 134.6, 47.0, 140], ["soldier_kneels", 121.4, 116.4, 180], ["worker_kneels", 116.6, 112.8, 90], ["soldier_crawls", 107.6, 114.8, 250],
    # the lamp room, its far half: showers; the office, its far half: the foreman slept there
    ["bunks", 8.55, 69.0, E], ["bunks", 8.55, 71.6, E], ["chair", 12.4, 70.4, 30], ["pallet", 13.6, 72.0, 90],
    # the yard: a row of tents, sleds packed to leave, stone heaps, the graves
    ["tent", 26.4, 66.6, 110], ["tent", 36.6, 70.8, 170], ["sled", 40.0, 64.6, 60], ["sled", 41.6, 67.0, 80], ["bags", 38.6, 47.6, 200], ["searchlight", 43.6, 52.0, 180], ["cross", 42.6, 45.0, 5], ["cross", 43.8, 45.6, 350], ["cross", 42.9, 46.6, 12],
    ["boulder", 25.0, 45.0, 10], ["boulder", 31.0, 46.0, 80], ["stones", 25.0, 61.6, 40], ["stones", 41.0, 58.0, 130], ["frozen", 37.8, 66.0, 300], ["frozen", 34.0, 48.4, 200], ["reel", 44.2, 71.0, 90], ["minecart", 40.4, 56.0, 90],
    # the sorting hall
    ["minecart", 62.4, 56.0, 90], ["minecart", 53.8, 56.0, 90], ["crusher", 50.6, 58.0, 0], ["conveyor", 60.6, 58.2, 0], ["pallet", 48.4, 51.2, 90], ["drill", 57.0, 44.4, 100], ["rack", 65.9, 46.4, W], ["rack", 65.9, 48.0, W], ["frozen", 51.0, 48.6, 100], ["sled", 62.0, 60.0, 90],
    # where they washed
    ["locker", 62.8, 62.38, S], ["locker", 63.7, 62.38, S], ["locker", 64.6, 62.38, S], ["dryer", 66.5, 68.6, W], ["pallet", 63.4, 74.6, 0],
    # the lake
    ["frozen", 79.6, 64.4, 70], ["frozen", 76.0, 38.6, 200], ["frozen", 99.0, 71.4, 330], ["frozen", 104.4, 62.0, 250], ["frozen", 71.4, 62.0, 80], ["stalagmite", 69.4, 68.0, 0], ["stalagmite", 79.0, 73.0, 50], ["stalagmite", 106.4, 72.0, 20], ["stalagmite", 96.4, 73.0, 100], ["stalagmite", 69.0, 47.6, 70],
    ["crystal", 96.2, 49.2, 0], ["crystal", 106.8, 70.0, 0], ["crystal", 86.4, 73.6, 0], ["sled", 73.0, 66.0, 130], ["minecart", 72.6, 56.0, 90],
    # the settlement: two bunk rooms, the drying room, the store
    *[["bunks", x, 81.62, S] for x in (47.2, 49.6, 52.0)], ["table", 48.4, 86.6, 0], ["chair", 48.4, 87.7, 185], ["chair", 47.0, 86.6, 90], ["stove", 55.4, 86.0, W], ["locker", 53.6, 89.65, N], ["locker", 54.5, 89.65, N],
    *[["bunks", x, 81.62, S] for x in (38.4, 40.8, 43.2)], ["table", 42.6, 86.4, 90], ["chair", 41.4, 86.2, 80], ["overturned", 37.0, 86.4, 30], ["locker", 35.35, 87.2, E], ["locker", 44.65, 88.4, W],
    *[["dryer", x, 81.45, S] for x in (25.6, 27.6, 29.6)], ["lamprack", 24.38, 86.0, E], ["lamprack", 33.62, 86.6, W], ["pallet", 26.0, 88.6, 0],
    ["rack", 18.6, 81.45, S], ["rack", 20.0, 81.45, S], ["pallet", 21.6, 84.4, 90], ["pallet", 17.0, 85.6, 90], ["pallet", 17.0, 83.8, 90],
    # the mess, the red corner, the workshop
    ["stove", 55.4, 100.2, W], *[["table", x, z, 90] for x in (45.0, 49.0) for z in (98.0, 101.4)], *[["chair", x, z, t] for x, z, t in ((43.9, 98.0, 90), (46.1, 97.8, 260), (47.9, 98.2, 95), (50.1, 98.0, 280), (43.9, 101.6, 80), (50.0, 101.2, 250), (46.4, 102.6, 20))], ["locker", 42.0, 104.65, N], ["pallet", 53.8, 95.8, 0],
    ["cross", 34.0, 103.6, N], *[["chair", x, z, S] for x in (31.4, 33.0, 36.0) for z in (99.0, 100.8)], ["body_bag", 30.0, 103.4, 90], ["body_bag", 37.8, 97.2, 0], ["locker", 28.35, 102.0, E],
    ["bench", 24.2, 104.45, N], ["rack", 16.45, 97.6, E], ["rack", 16.45, 99.2, E], ["drill", 24.6, 101.8, 220], ["reel", 24.8, 98.8, 90], ["pallet", 17.4, 95.9, 0],
    # the power house
    ["generator", 6.4, 87.9, 0], ["generator", 8.6, 87.9, 0], ["generator", 10.8, 87.9, 0], ["pump", 10.6, 97.2, 180], ["rack", 7.6, 98.5, N], ["reel", 12.6, 95.0, 90],
    # the old workings
    ["crusher", 46.6, 31.6, 0], ["conveyor", 43.6, 32.4, 0], ["minecart", 48.8, 30.0, 90], ["minecart", 39.4, 16.0, 0], ["drill", 31.0, 8.4, 180], ["drill", 46.0, 8.4, 200], ["pallet", 51.0, 32.6, 0], ["sled", 34.6, 30.6, 60],
    *[["crystal", x, z, 0] for x, z in ((25.4, 16.4), (25.0, 18.6), (52.6, 17.4), (52.2, 19.6), (35.6, 33.4), (47.4, 8.0), (33.0, 21.6), (30.0, 27.8), (45.8, 25.8))],
    *[["frozen", x, z, t] for x, z, t in ((41.0, 12.4, 20), (35.6, 18.6, 200), (29.0, 22.8, 130), (48.0, 20.6, 260), (27.0, 27.4, 60))], *[["stalagmite", x, z, 0] for x, z in ((26.4, 21.6), (44.4, 21.0), (33.0, 32.4), (51.4, 13.0), (29.8, 17.0))],
    # the hall below
    ["frozen", 134.0, 57.4, 200], ["frozen", 125.0, 45.4, 30], ["stalagmite", 128.0, 60.4, 0], ["stalagmite", 137.0, 50.0, 0], ["crystal", 119.0, 58.6, 0], ["crystal", 139.0, 53.4, 0], ["minecart", 122.0, 51.6, 60],
    # the quarry
    ["minecart", 128.9, 102.0, 0], ["minecart", 115.4, 104.0, 90], ["drill", 112.6, 98.6, 200], ["drill", 134.8, 98.6, 160], ["crusher", 113.4, 119.6, 0], ["pallet", 103.4, 112.0, 90], ["pallet", 144.4, 118.4, 90], ["reel", 144.4, 108.0, 90], ["generator", 103.4, 119.0, 90], ["sled", 117.0, 126.8, 80], ["cage", 108.0, 125.8, 40], ["mast", 144.0, 124.4, 0], ["searchlight", 108.4, 105.0, 90], ["searchlight", 139.4, 108.0, 270],
    *[["frozen", x, z, t] for x, z, t in ((117.0, 109.0, 90), (131.0, 107.6, 270), (119.0, 116.4, 40), (130.0, 117.0, 310), (114.0, 107.0, 120), (135.0, 105.0, 240), (124.0, 100.6, 0), (126.0, 101.0, 20), (104.6, 109.0, 90), (142.4, 116.0, 250))],
    *[["stalagmite", x, z, 0] for x, z in ((112.0, 104.0), (136.0, 114.6), (111.4, 114.6), (117.6, 120.8), (132.0, 121.0), (138.8, 98.6), (110.0, 98.4))], *[["crystal", x, z, 0] for x, z in ((118.4, 106.0), (129.6, 114.0), (118.6, 113.6), (104.6, 100.2), (144.8, 99.6), (136.4, 121.4), (110.8, 120.6))],
]


def room(x0, z0, x1, z1, *radii, flat=False):
    """In the old numbers; `new` below: in the new ones."""
    new(X(x0), Z(z0), X(x1 + 1) - 1, Z(z1 + 1) - 1, *radii, flat=flat)


def new(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(22, 29, 35, 50, 0, 3, 3, 4)
new(47, 39, 66, 60, 3, 3, 2, 2)
new(68, 37, 107, 74, 5, 0, 6, 6)
new(24, 7, 53, 34, 5, 6, 4, 6)
new(102, 97, 145, 128, 5, 5, 6, 6)
new(4, 87, 13, 98, 2, 0, 0, 2, flat=True)
room(54, 53, 66, 63, 2, 2, 2, 0)
room(43, 54, 52, 62, 0, 0, 2, 2, flat=True)
room(50, 17, 59, 26, 2, 1.5, 2, 2, flat=True)
room(40, 17, 48, 25, 2, 2, 0, 2)
room(51, 6, 61, 15, 3, 3, 2, 3)
room(61, 17, 69, 24, 0, 2, 2, 0)
room(84, 33, 96, 46, 3, 2, 2, 3)
room(85, 23, 95, 31, 3, 2, 2, 2)
room(85, 48, 95, 55, 0, 0, 2, 2, flat=True)
m.settle(things, large=("brute",))
lost = [t for t in things if legend[m.grid[int(t[2])][int(t[1])]].get("solid")]
assert not lost, f"in a wall: {lost}"

OLD_PLACES = [
    # the lamp room: whose lamp hangs here is still below
    ["lamprack", 9.3, 30.38, S], ["lamprack", 14.0, 30.38, S], ["dryer", 8.45, 32.6, E], ["table", 11.9, 33.6, 90], ["chair", 12.9, 33.7, 250], ["chair", 10.9, 33.4, 95], ["dryer", 13.4, 36.55, N],
    # the office of the foreman
    ["desk", 10.9, 50.45, N], ["stove", 15.5, 47.0, W], ["bunks", 8.55, 46.8, E], ["table", 11.9, 46.7, 0], ["chair", 11.8, 47.7, 190],
    ["locker", 19.5, 38.3, S],
    # the yard: four feet of the shaft, the cage that came up with one man in it, the winch, a camp, two graves
    ["headframe", 29.5, 44.5, 0], *[["footing", 29.5 + a * 2, 44.5 + b * 2, 0] for a in (-1, 1) for b in (-1, 1)], ["cage", 29.5, 44.5, 90], ["reel", 33.8, 46.0, 90],
    ["tent", 27.2, 49.2, 175], ["kitchen", 23.3, 44.3, 100], ["sled", 26.6, 41.9, 70], ["searchlight", 30.6, 31.2, 0], ["bags", 25.4, 36.0, 20], ["mast", 32.8, 30.2, 0], ["cross", 33.4, 34.4, 10], ["cross", 34.6, 34.6, 350],
    ["boulder", 28.8, 35.0, 40], ["stones", 24.4, 33.4, 100], ["frozen", 33.0, 37.2, 250], ["stones", 31.6, 48.8, 10],
    # the drift
    ["minecart", 44.0, 37.2, 90], ["minecart", 40.4, 38.0, 90], ["pallet", 38.7, 36.8, 4], ["drill", 44.0, 42.9, 200], ["frozen", 39.4, 42.9, 300],
    # the lake: they ran for the gate; the ice was faster
    ["frozen", 50.4, 36.0, 250], ["frozen", 51.0, 43.6, 290], ["frozen", 72.8, 35.0, 200], ["frozen", 68.4, 50.6, 120], ["stalagmite", 49.0, 30.6, 0], ["stalagmite", 58.0, 29.4, 60], ["stalagmite", 71.4, 49.6, 120], ["stalagmite", 49.6, 49.6, 200], ["stalagmite", 73.8, 43.0, 30],
    ["crystal", 73.4, 32.8, 0], ["crystal", 48.2, 45.8, 0], ["crystal", 54.6, 50.4, 0], ["crystal", 53.0, 29.4, 0], ["minecart", 49.2, 38.2, 90], ["sled", 48.8, 47.6, 200], ["searchlight", 70.0, 30.9, 220],
    # the canteen
    ["stove", 37.5, 48.0, E], ["table", 40.6, 48.6, 90], ["table", 42.4, 48.6, 90], ["chair", 40.6, 47.4, 10], ["chair", 42.5, 49.9, 190], ["chair", 43.6, 48.4, 270], ["bunks", 45.45, 50.0, W], ["bunks", 39.6, 52.45, N],
    # the generators, the pumps at their basins
    ["generator", 45.8, 61.2, 0], ["generator", 47.8, 61.2, 0], ["generator", 49.8, 61.2, 0], ["reel", 51.6, 56.4, 20], ["rack", 47.4, 54.5, S], ["rack", 48.4, 54.5, S], ["pallet", 50.6, 54.8, 0],
    ["pump", 57.3, 54.0, 0], ["pump", 63.6, 54.0, 0], ["pump", 55.0, 61.4, 90], ["rack", 64.0, 63.5, N],
    # the ward
    ["bed", 69.6, 54.8, 0], ["bed", 71.5, 54.8, 0], ["bed", 74.0, 54.8, 0], ["sled", 72.4, 57.6, 12], ["body_bag", 70.0, 61.9, S], ["body_bag", 71.2, 62.0, 172], ["body_bag", 72.4, 61.9, S],
    # the old drifts: the crusher, its belt, the loaded carts
    ["crusher", 52.0, 19.0, 0], ["conveyor", 52.2, 24.9, 0], ["drill", 58.3, 24.6, 200], ["minecart", 59.2, 23.2, 0],
    ["pallet", 40.8, 21.4, 90], ["sled", 46.4, 24.2, 80], ["box", 43.4, 23.2, 0],
    ["minecart", 66.0, 18.0, 90], ["minecart", 67.8, 22.8, 90], ["conveyor", 64.6, 17.95, 0], ["crystal", 69.2, 20.2, 0], ["pallet", 66.0, 24.2, 0],
    ["drill", 54.6, 7.0, 180], ["drill", 58.3, 7.0, 180], ["crystal", 56.4, 6.9, 0], ["crystal", 51.8, 12.0, 0], ["crystal", 52.0, 10.0, 0], ["crystal", 60.9, 9.4, 0], ["frozen", 54.2, 11.6, 60], ["frozen", 59.0, 10.8, 300], ["stalagmite", 53.0, 13.4, 0], ["minecart", 58.4, 14.9, 90],
    # below
    ["frozen", 87.6, 37.6, 90], ["frozen", 93.8, 42.8, 270], ["frozen", 87.8, 44.0, 40], ["stalagmite", 94.8, 34.6, 0], ["stalagmite", 85.6, 45.2, 80], ["stalagmite", 95.4, 45.4, 160], ["crystal", 86.0, 34.6, 0],
    ["drill", 94.2, 25.6, 240], ["minecart", 86.4, 26.8, 0], ["crystal", 88.4, 23.6, 0], ["crystal", 93.0, 31.0, 0], ["stalagmite", 94.4, 30.0, 0], ["frozen", 87.6, 30.4, 100],
    ["reel", 94.4, 49.3, 90], ["reel", 94.4, 53.9, 90], ["generator", 86.4, 49.4, 90], ["pallet", 87.2, 54.2, 0], ["cage", 92.6, 54.9, 90],
]

ICED = [q for q in (*OLD_PLACES, *NEW_PLACES) if q[0] == "frozen"]
for q in ICED[1::3]:  # some it caught lower
    q[0] = "frozen_low"
m.place(things, legend, [[n, round(X(x), 2), round(Z(z), 2), turn] for n, x, z, turn in OLD_PLACES])
m.place(things, legend, NEW_PLACES)

if __name__ == "__main__":
    m.save("mine", "Ледяная шахта", "ice", [4.8, 56.0, 0], legend, things, lights=lights, props=props, par=1200, air="snow")
