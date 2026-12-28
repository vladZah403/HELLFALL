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
    ["med", 15.76, 35.4], ["gun_shotgun", 12.0, 31.2], ["shells", 9.0, 36.2], ["worker_sits", 15.6, 33.9, "note:note_mine_lamps", W], ["locker", 15.7, 31.3, "bullets"], ["locker", 15.7, 32.2],
    ["terminal", 9.2, 50.5, "mine1"], ["gun_rifle", 12.2, 49.4], ["bullets", 15.2, 44.0], ["armor", 8.7, 43.8], ["foreman_sits", 8.4, 48.6, "", E], ["locker", 12.4, 50.7, "medkit"], ["locker", 13.3, 50.7],
    ["ammo", 18.4, 41.7], ["bones", 20.2, 38.6],
    # the yard: nobody is there, only what he left
    ["brazier", 25.2, 45.4], ["med", 22.3, 43.6], ["shells", 31.4, 34.4], ["bullets", 23.0, 49.8], ["cells", 34.6, 30.4], ["grenades", 32.0, 29.8], ["medkit", 29.8, 30.0], ["box", 34.8, 42.8, "shells"], ["box", 22.8, 36.6, "bullets"],
    ["soldier_back", 27.6, 38.6, "scrap", 60], ["soldier_half", 31.6, 41.0, "shells", 120], ["soldier_sits", 35.6, 47.6, "note:note_mine_tracks", W], ["soldier_face", 26.4, 44.0, "", 30], ["barrel", 34.9, 49.6], ["barrel", 34.2, 50.3],
    ["armor_big", 27.0, 54.8], ["rage", 30.8, 54.6], ["grenades", 31.0, 52.8], ["part", 26.8, 52.8],
    # the drift
    ["checkpoint", 38.8, 40.0, 0], ["checkpoint", 60.4, 60.6, -90], ["medkit", 66.0, 61.6], ["shells", 58.6, 54.0], ["bullets", 65.8, 65.0], ["shells", 60.0, 54.0], ["bullets", 45.4, 53.8], ["cells", 66.4, 54.6], ["ammo", 44.6, 35.3], ["shells", 37.8, 43.4], ["bullets", 39.0, 44.2], ["medkit", 45.0, 43.6], ["soldier_back", 43.0, 42.2, "", 200], ["bones", 40.6, 36.0],
    # the lake
    ["sniper", 72.0, 29.8, 160], ["hunter", 71.0, 33.4, 180], ["shooter", 72.0, 38.6, 180], ["medkit", 48.6, 31.6], ["crawler", 62.0, 30.4, 180], ["crawler", 57.0, 50.0, 180], ["stalker", 50.2, 31.0, 90], ["hunter", 70.4, 46.0, 180], ["shooter", 60.6, 40.0, 180], ["moth", 60.0, 37.8, 180, "23"],
    ["lurker", 73.0, 48.0, 180], ["armor", 47.6, 44.6], ["medkit", 47.6, 42.8], ["medkit_small", 72.4, 44.0], 
    ["shield", 61.0, 40.0], ["gun_lance", 59.4, 38.4], ["cells", 62.4, 41.4], ["medkit", 59.2, 41.6], ["grenades", 73.4, 28.9], ["medkit", 70.0, 28.8], ["shells", 48.0, 43.4], ["bullets", 48.2, 35.6], ["cells", 72.8, 33.6], ["shells", 56.6, 50.8], ["medkit_small", 67.0, 50.6], ["medkit", 50.8, 48.6], ["fuel", 73.4, 36.6], ["medkit_small", 56.4, 28.8],
    ["barrel", 65.0, 51.0], ["barrel", 66.1, 50.9], ["barrel", 48.0, 33.2], ["soldier_back", 50.6, 41.4, "scrap", 90], ["soldier_headless", 63.4, 50.6, "scrap", 100], ["soldier_face", 70.8, 36.4, "", 200], ["worker_lies", 61.0, 43.4 - 1.6, "", 20], ["soldier_sits", 57.6, 28.5, "bullets", S],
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
    ["warder", 67.0, 21.8, 180], ["crawler", 63.0, 18.6, 180], ["crawler", 68.6, 18.2, 180, "r"], ["shooter", 64.4, 24.0, 180, "23"], ["cells", 69.2, 24.2], ["medkit_small", 61.8, 24.0], ["shells", 69.2, 17.8], ["worker_sits", 61.4, 18.8, "note:note_mine_store", E],
    # the face of the mine: the foreman has the card
    ["key_red", 56.4, 10.6], ["foreman_lies", 57.6, 9.6, "note:note_mine_face", 40], ["brute", 58.6, 13.0, 90], ["stalker", 53.4, 10.0, 90], ["stalker", 59.6, 8.4, 90], ["lurker", 53.4, 8.4, 90, "23"], ["armor", 51.8, 14.8], ["bullets", 60.8, 14.6], ["medkit", 52.2, 7.2], ["cells", 60.6, 7.0],
    ["armor_big", 65.6, 8.8], ["double", 67.0, 10.6], ["shells", 63.8, 12.8], ["grenades", 66.6, 12.8],
    # below
    ["checkpoint", 85.6, 40.0, 0], ["stalker", 93.6, 36.4, 180], ["shooter", 95.4, 41.0, 180], ["hunter", 92.4, 44.0, 180], ["sniper", 95.6, 39.0, 180], ["crawler", 88.6, 35.0, 180], ["warder", 93.0, 40.6, 180, "23"], ["brute", 90.4, 38.0, 180, "3"],
    ["medkit", 85.0, 36.8], ["shells", 85.0, 43.0], ["cells", 92.6, 33.8], ["bullets", 88.0, 46.2], ["medkit", 95.4, 34.8 + 0.6], ["fuel", 93.0, 46.2], ["soldier_back", 87.2, 41.4, "cells", 100], ["soldier_half", 91.8, 35.4, "scrap", 20],
    ["crawler", 88.4, 27.4, 90], ["stalker", 93.4, 29.0, 90], ["crawler", 92.6, 25.0, 90, "c"], ["burster", 86.6, 30.0, 90, "23"], ["shells", 85.8, 31.2], ["medkit", 95.2, 31.2], ["worker_sits", 85.4, 28.6, "note:note_mine_warm", E], ["grenades", 86.0, 24.0],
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
    {"at": [29.5, 6.6, 44.5], "color": AMBER, "power": 16, "reach": 12, "halo": 2.2}, {"at": [25.2, 1.5, 45.4], "color": "ff9a40", "power": 9, "reach": 9, "fx": "fire"},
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


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(22, 29, 35, 50, 0, 3, 3, 4)
room(37, 35, 45, 44, 2, 2, 2, 2, flat=True)
room(47, 28, 74, 51, 4, 4, 5, 5)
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

m.place(things, legend, [
    # the lamp room: whose lamp hangs here is still below
    ["lamprack", 9.3, 30.38, S], ["lamprack", 14.0, 30.38, S], ["dryer", 8.45, 32.6, E], ["table", 11.9, 33.6, 90], ["chair", 12.9, 33.7, 250], ["chair", 10.9, 33.4, 95], ["dryer", 13.4, 36.55, N],
    # the office of the foreman
    ["desk", 10.9, 50.45, N], ["stove", 15.5, 47.0, W], ["sofa", 8.42, 46.8, E], ["table", 11.9, 46.7, 0], ["chair", 11.8, 47.7, 190], ["stacks", 10.0, 43.43, S],
    ["locker", 19.5, 38.3, S],
    # the yard: four feet of the shaft, the cage that came up with one man in it, the winch, a camp, two graves
    ["headframe", 29.5, 44.5, 0], *[["footing", 29.5 + a * 2, 44.5 + b * 2, 0] for a in (-1, 1) for b in (-1, 1)], ["cage", 29.5, 44.5, 90], ["reel", 33.8, 46.0, 90],
    ["tent", 24.2, 47.6, 60], ["tent", 27.2, 49.2, 175], ["kitchen", 23.3, 44.3, 100], ["sled", 26.6, 41.9, 70], ["searchlight", 30.6, 31.2, 0], ["bags", 25.4, 36.0, 20], ["mast", 32.8, 30.2, 0], ["cross", 33.4, 34.4, 10], ["cross", 34.6, 34.6, 350],
    ["boulder", 28.8, 35.0, 40], ["stones", 24.4, 33.4, 100], ["frozen", 33.0, 37.2, 250], ["stones", 31.6, 48.8, 10],
    # the drift
    ["minecart", 44.0, 37.2, 90], ["minecart", 40.4, 38.0, 90], ["pallet", 38.7, 36.8, 4], ["drill", 44.0, 42.9, 200], ["frozen", 39.4, 42.9, 300],
    # the lake: they ran for the gate; the ice was faster
    ["frozen", 50.4, 36.0, 250], ["frozen", 51.0, 43.6, 290], ["frozen", 72.8, 35.0, 200], ["frozen", 68.4, 50.6, 120], ["stalagmite", 49.0, 30.6, 0], ["stalagmite", 58.0, 29.4, 60], ["stalagmite", 71.4, 49.6, 120], ["stalagmite", 49.6, 49.6, 200], ["stalagmite", 73.8, 43.0, 30],
    ["crystal", 73.4, 32.8, 0], ["crystal", 48.2, 45.8, 0], ["crystal", 54.6, 50.4, 0], ["crystal", 53.0, 29.4, 0], ["minecart", 49.2, 38.2, 90], ["sled", 48.8, 47.6, 200], ["searchlight", 70.0, 30.9, 220],
    # the canteen
    ["stove", 37.5, 48.0, E], ["basin", 37.35, 49.8, E], ["table", 40.6, 48.6, 90], ["table", 42.4, 48.6, 90], ["chair", 40.6, 47.4, 10], ["chair", 42.5, 49.9, 190], ["chair", 43.6, 48.4, 270], ["bunks", 45.45, 50.0, W], ["bunks", 39.6, 52.45, N],
    # the generators, the pumps at their basins
    ["generator", 45.8, 61.2, 0], ["generator", 47.8, 61.2, 0], ["generator", 49.8, 61.2, 0], ["reel", 51.8, 60.0 - 0.9, 20], ["rack", 47.4, 54.5, S], ["rack", 48.4, 54.5, S], ["pallet", 50.6, 54.8, 0],
    ["pump", 57.3, 54.0, 0], ["pump", 63.6, 54.0, 0], ["pump", 55.0, 61.4, 90], ["rack", 64.0, 63.5, N],
    # the ward
    ["bed", 69.6, 54.8, 0], ["bed", 71.5, 54.8, 0], ["bed", 74.0, 54.8, 0], ["gurney", 72.4, 57.6, 12], ["body_bag", 70.0, 61.9, S], ["body_bag", 71.2, 62.0, 172], ["body_bag", 72.4, 61.9, S], ["basin", 74.6, 62.6, N], ["fridge", 68.4, 55.6 + 0.6, E],
    # the old drifts: the crusher, its belt, the loaded carts
    ["crusher", 52.0, 19.0, 0], ["conveyor", 52.2, 24.9, 0], ["drill", 58.3, 24.6, 200], ["minecart", 59.2, 23.2, 0],
    ["pallet", 40.8, 21.4, 90], ["pallet", 40.9, 23.4, 90], ["stacks", 47.0, 17.4, S], ["sled", 46.4, 24.2, 80], ["box", 43.4, 23.2, 0],
    ["minecart", 66.0, 18.0, 90], ["minecart", 67.8, 22.8, 90], ["conveyor", 64.6, 17.95, 0], ["crystal", 69.2, 20.2, 0], ["pallet", 66.0, 24.2, 0],
    ["drill", 54.6, 7.0, 180], ["drill", 58.3, 7.0, 180], ["crystal", 56.4, 6.9, 0], ["crystal", 51.8, 12.0, 0], ["crystal", 52.0, 10.0, 0], ["crystal", 60.9, 9.4, 0], ["frozen", 54.2, 11.6, 60], ["frozen", 59.0, 10.8, 300], ["stalagmite", 53.0, 13.4, 0], ["minecart", 58.4, 14.9, 90],
    # below
    ["frozen", 87.6, 37.6, 90], ["frozen", 93.8, 42.8, 270], ["frozen", 87.8, 44.0, 40], ["stalagmite", 94.8, 34.6, 0], ["stalagmite", 85.6, 45.2, 80], ["stalagmite", 95.4, 45.4, 160], ["crystal", 86.0, 34.6, 0],
    ["drill", 94.2, 25.6, 240], ["minecart", 86.4, 26.8, 0], ["crystal", 88.4, 23.6, 0], ["crystal", 93.0, 31.0, 0], ["stalagmite", 94.4, 30.0, 0], ["frozen", 87.6, 30.4, 100],
    ["reel", 94.4, 49.3, 90], ["reel", 94.4, 53.9, 90], ["generator", 86.4, 49.4, 90], ["pallet", 87.2, 54.2, 0], ["cage", 92.6, 54.9, 90],
])

if __name__ == "__main__":
    m.save("mine", "Ледяная шахта", "ice", [4.8, 40.0, 0], legend, things, lights=lights, props=props, par=510, air="snow")
