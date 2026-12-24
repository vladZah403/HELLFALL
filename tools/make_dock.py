"""Builds data/levels/dock.json, the loading dock of Sector Zero: python tools/make_dock.py

The map is painted with rectangles, a letter per cell of 1 m. The result is a
plain text map: after this it can also be edited by hand.
"""
from level_kit import ACID, ALARM, AMBER, BLUE, COLD, DOWN, FIRE, HAND, POOL, SPLAT, SPLAT2, SPLAT3, STEPS, Map, cable, stain, torn, trail

m = Map(80, 52)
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

rect("a", 2, 22, 9, 29)
rect("b", 5, 23, 6, 28)
rect("D", 10, 25, 10, 26)
rect("c", 11, 25, 17, 26)
rect("h", 18, 14, 37, 31)
for x, z in ((19, 27), (26, 28), (33, 23), (23, 16)):
    rect("l", x, z, x + 1, z + 2)
rect("p", 22, 19, 31, 26)
rect("g", 22, 22, 31, 23)
rect("s", 27, 26, 31, 26)
rect("t", 22, 19, 26, 19)  # the bridge cuts the pit in two: each half has its way out
rect("S", 35, 14, 37, 21)
rect("L", 18, 14, 19, 15)
for x, z in ((20, 19), (20, 25), (33, 19), (33, 27)):
    rect("H", x, z, x, z)
rect("x", 34, 29, 37, 30)
rect("X", 36, 30, 37, 31)
rect("G", 18, 9, 37, 13)
rect("m", 22, 11, 23, 12)
rect("m", 31, 11, 32, 12)
rect("T", 20, 8, 34, 8)
rect("E", 17, 10, 17, 11)
rect("r", 10, 8, 16, 13)
rect("M", 12, 14, 13, 15)
rect("k", 12, 16, 13, 24)
rect("P", 38, 26, 38, 29)
rect("1", 33, 30, 33, 31)
# secrets: by the start, behind the pipes, in the store
rect("!", 5, 21, 6, 21)
rect("o", 3, 17, 8, 20)
rect("?", 38, 27, 38, 28)
rect("o", 39, 27, 41, 30)
# the store
rect("R", 38, 24, 38, 25)
rect("k", 39, 24, 42, 25)
rect("w", 43, 15, 58, 33)
for x, z in ((46, 17), (46, 29), (54, 17), (54, 29)):
    rect("W", x, z, x + 1, z + 2)
rect("2", 47, 21, 47, 22)
rect("3", 48, 21, 48, 22)
rect("4", 49, 21, 49, 22)
rect("5", 50, 20, 53, 23)
rect("3", 43, 18, 44, 19)
rect("5", 49, 27, 51, 28)
rect("4", 50, 15, 51, 17)
rect("3", 52, 15, 52, 16)
rect("2", 53, 15, 53, 16)
rect("3", 56, 25, 58, 26)
rect("H", 55, 21, 55, 22)
rect("n", 55, 34, 58, 38)
rect("!", 47, 34, 48, 34)
rect("o", 46, 35, 50, 37)
# the shaft and the way out
rect("B", 24, 32, 25, 32)
rect("v", 24, 33, 25, 36)
rect("y", 15, 37, 35, 47)
for x in (19, 31):
    rect("Y", x, 41, x + 1, 43)
rect("H", 23, 39, 27, 39)  # full cover at the foot of the steps: the hall is not seen from them
rect("u", 23, 42, 27, 44)  # the bait in the middle
for x, z in ((21, 41), (29, 41), (21, 45), (29, 45)):  # walls that cut the hall up
    rect("H", x, z, x, z)
rect("H", 22, 41, 22, 41)
rect("H", 28, 41, 28, 41)
rect("Z", 15, 41, 16, 46)
rect("Z", 34, 41, 35, 46)
rect("]", 14, 38, 14, 39)
rect("Q", 10, 37, 13, 40)
rect("]", 36, 38, 36, 39)
rect("Q", 37, 37, 40, 40)
# the yard of containers
rect("y", 32, 47, 35, 48)
rect("d", 36, 47, 36, 48)
rect("J", 37, 42, 56, 50)
rect("i", 44, 42, 47, 50)
rect("6", 41, 43, 42, 44)
rect("7", 44, 43, 45, 45)
rect("8", 48, 42, 50, 44)
rect("7", 49, 47, 51, 48)
rect("6", 53, 46, 54, 47)
rect("6", 45, 48, 46, 49)
rect("@", 49, 41, 49, 41)
rect("$", 57, 44, 57, 45)
rect("Q", 58, 43, 60, 47)
# the trap round the red card, the secret behind the screens of the gallery
rect("[", 9, 10, 9, 11)
rect("q", 5, 9, 8, 12)
rect("[", 12, 7, 13, 7)
rect("q", 11, 4, 14, 6)
rect("&", 27, 8, 28, 8)
rect("O", 25, 4, 30, 7)
rect("z", 22, 46, 28, 49)
rect("e", 24, 48, 26, 49)

# monsters have a direction; "23" at the end: only on the second and third skill
things = [
    ["terminal", 6.5, 29.5, "dock1"], ["terminal", 32.5, 9.5, "dock2"],
    # what breaks
    ["console", 27.5, 31.5], ["console", 43.5, 28.5], ["console", 3.5, 19.5], ["bottle", 40.5, 38.5], ["bottle", 58.5, 18.5], ["bottle", 57.5, 38.5], ["bottle", 3.5, 29.5],
    ["part", 5.6, 18.4], ["part", 41.2, 30.2],  # in two of the secrets
    ["med", 2.6, 23.0], ["box", 8.7, 24.2, "shells"], ["bones", 3.4, 27.6],
    ["barrel", 20.6, 15.0], ["barrel", 34.4, 27.4], ["barrel", 35.2, 26.8], ["box", 18.8, 24.2, "bullets"], ["box", 18.7, 25.1], ["hung", 25.4, 24.8], ["post", 19.0, 18.6],
    ["ammo", 11.0, 8.6], ["box", 16.4, 13.4, "shells"], ["bones", 7.4, 9.6],
    ["barrel", 45.6, 20.6], ["barrel", 47.0, 32.4], ["box", 43.8, 17.0, "medkit_small"], ["box", 57.6, 29.4, "bullets"], ["box", 56.8, 29.6], ["hung", 45.6, 30.4], ["med", 58.4, 32.4],
    ["barrel", 20.4, 38.0], ["barrel", 30.6, 38.0], ["brazier", 21.6, 46.2], ["brazier", 29.4, 46.2], ["hung", 18.6, 42.6], ["hung", 32.6, 42.6], ["ammo", 15.6, 37.6],
    ["med", 38.0, 42.6], ["barrel", 40.4, 47.6], ["barrel", 41.0, 48.4], ["box", 37.5, 50.4, "cells"], ["box", 38.3, 50.5], ["post", 38.0, 45.6], ["barrel", 52.4, 49.6], ["barrel", 55.6, 43.0], ["hung", 45.9, 46.6], ["hung", 53.6, 44.4], ["bones", 43.0, 50.0], ["bones", 55.0, 50.0],
    ["shooter", 50.0, 47.6, 180], ["crawler", 42.4, 47.0, 180], ["hunter", 52.6, 43.6, 180], ["crawler", 55.4, 48.6, 180, "23"], ["brute", 55.0, 45.0, 180, "3"], ["shells", 49.4, 43.4], ["bullets", 50.4, 47.4], ["medkit", 53.9, 46.9],
    ["armor", 59.4, 44.4], ["gun_launcher", 59.4, 45.8], ["grenades", 60.4, 44.0], ["medkit", 60.4, 46.6],
    ["canister", 8.5, 23.0], ["canister", 28.0, 29.6], ["canister", 28.8, 30.2], ["canister", 29.4, 29.4],
    ["canister", 33.5, 10.0], ["canister", 34.3, 10.4], ["canister", 26.5, 20.2],
    ["canister", 15.8, 13.2], ["canister", 25.0, 17.2], ["canister", 21.4, 30.6],
    ["canister", 45.4, 23.6], ["canister", 52.6, 25.2], ["canister", 53.4, 25.6], ["canister", 57.6, 16.0],
    ["canister", 18.0, 45.4], ["canister", 18.6, 46.2], ["canister", 32.4, 45.4], ["canister", 32.0, 46.2], ["canister", 22.6, 47.4],
    # the start and the corridor: nobody in the first room
    ["crawler", 16.5, 25.5, 180], ["medkit_small", 2.6, 28.6], ["shells", 8.6, 28.5],
    ["armor", 4.5, 18.2], ["shells", 7.0, 18.2], ["bullets", 7.6, 19.4],
    # the hall
    ["crawler", 24.0, 29.0, 180], ["crawler", 31.0, 17.0, 180, "23"], ["crawler", 34.0, 25.0, 180], ["shooter", 30.0, 12.0, 90],
    ["shooter", 23.0, 12.0, 90, "23"], ["hunter", 33.0, 18.0, 180, "3"], ["gun_shotgun", 37.0, 31.0], ["shells", 36.5, 29.6],
    ["medkit_small", 36.5, 22.6], ["medkit", 19.0, 22.0, "1"], ["shells", 19.5, 30.5], ["bullets", 27.5, 24.5],
    # the gallery and the alarm room
    ["hunter", 35.5, 11.0, 180], ["medkit", 24.0, 9.8], ["key_red", 11.0, 10.5], ["gun_rifle", 13.5, 9.2],
    ["crawler", 15.5, 12.4, 0, "23"], ["bullets", 10.8, 13.0], ["crawler", 12.6, 23.0, -90],
    ["crawler", 7.0, 10.0, 0], ["hunter", 6.4, 11.2, 0, "23"], ["shooter", 12.6, 5.0, 90], ["crawler", 13.6, 5.6, 90, "3"],
    ["armor", 26.0, 5.2], ["medkit", 29.6, 5.2], ["bullets", 27.8, 4.8], ["shells", 28.6, 4.8],
    # behind the pipes
    ["medkit", 40.5, 28.0], ["cells", 40.5, 29.8], ["shells", 41.3, 28.8],
    # the store
    ["crawler", 47.5, 25.0, 180], ["crawler", 46.0, 31.0, 180], ["shooter", 52.0, 21.5, 180], ["hunter", 57.0, 19.0, 180, "23"],
    ["shooter", 50.5, 27.8, 180], ["crawler", 53.0, 31.5, 180, "23"], ["hunter", 45.0, 16.2, 90], ["brute", 56.8, 35.6, -90],
    ["brute", 56.0, 30.5, 180, "3"], ["gun_lance", 52.6, 21.0], ["key_blue", 56.8, 37.6], ["medkit", 57.8, 28.0],
    ["shells", 43.8, 32.8], ["bullets", 50.6, 16.0], ["cells", 57.8, 24.0], ["medkit_small", 43.8, 15.8], ["shells", 55.6, 37.8],
    ["medkit", 44.0, 27.0, "1"], ["armor", 47.0, 36.8], ["medkit", 49.6, 36.8], ["cells", 48.4, 36.8],
    # the last fight: shooters on the ledges, the bait in the middle, company behind the walls
    ["checkpoint", 24.8, 37.6, 90],
    ["shooter", 15.8, 44.0, -20], ["shooter", 35.2, 44.0, -160], ["crawler", 20.0, 44.6, -90], ["crawler", 31.0, 44.6, -90, "23"],
    ["brute", 25.5, 46.0, -90], ["hunter", 24.0, 45.6, -90, "3"], ["armor_big", 25.5, 43.4], ["cells", 23.8, 43.4], ["shells", 27.2, 43.4],
    ["hunter", 12.0, 38.4, 0], ["crawler", 11.4, 39.4, 0, "23"], ["hunter", 38.8, 38.4, 180], ["shooter", 39.6, 39.4, 180, "3"],
    ["medkit", 18.0, 37.8], ["medkit", 33.0, 37.8], ["bullets", 17.0, 40.2], ["cells", 33.4, 40.2], ["medkit_small", 25.5, 40.6, "12"],
]

# A room without a lamp here is lit by those that Lamps finds on the map.
lights = [
    # the yard of containers: one good lamp, one that is dying, the acid between them
    {"at": [41.5, 4.6, 46.6], "to": [41.5, -2.0, 46.7], "color": AMBER, "power": 24, "reach": 11, "beam": [0.35, 2.9, 0.16, 6.0, 0.0], "shadow": True, **DOWN},
    {"at": [52.0, 4.6, 46.0], "to": [52.0, -2.0, 46.1], "color": COLD, "power": 22, "reach": 11, "fx": "flicker", "beam": [0.35, 2.9, 0.14, 6.0, 0.0], **DOWN},
    {"at": [45.9, -1.2, 46.6], "color": ACID, "power": 3.4, "reach": 7.5, "fx": "pulse"},
    {"at": [56.3, 1.2, 44.9], "color": ALARM, "power": 5, "reach": 7, "fx": "blink", "halo": 1.6},
    # the start: one lamp still works, more or less; the alarm over the door goes on and on
    {"at": [6.0, 3.0, 24.6], "color": COLD, "power": 3.6, "reach": 8, "fx": "flicker", "halo": 2.0},
    {"at": [6.0, 3.0, 28.2], "color": COLD, "power": 1.7, "reach": 6.5},
    {"at": [9.2, 2.8, 26.0], "color": ALARM, "power": 8, "reach": 10, "fx": "blink", "halo": 2.4},
    # the hall, under its roof
    {"at": [20.0, 7.2, 28.5], "color": COLD, "power": 9, "reach": 13, "halo": 2.6},
    {"at": [27.0, 7.2, 29.5], "color": COLD, "power": 13, "reach": 15, "shadow": True, "halo": 2.6},
    {"at": [34.0, 7.2, 24.5], "color": COLD, "power": 9, "reach": 12, "fx": "flicker", "halo": 2.6},
    {"at": [24.0, 7.2, 17.5], "color": COLD, "power": 13, "reach": 15, "shadow": True, "halo": 2.6},
    # the fire behind the fan over the red door
    {"at": [39.8, 5.6, 25.0], "to": [26.0, 0.6, 23.6], "cone": 38, "color": FIRE, "power": 80, "reach": 26, "shadow": True, "in": [37.5, 25.0],
     "halo": 7, "beam": [1.5, 4.0, 0.23, 14, 1.9], "blades": 5},
    {"at": [37.3, 3.3, 25.0], "color": "ff3a18", "power": 3.5, "reach": 6, "fx": "pulse", "halo": 1.6},
    # on the pillars and under the gallery
    {"at": [21.3, 2.7, 25.5], "color": FIRE, "power": 3.2, "reach": 6.5, "halo": 1.5},
    {"at": [32.7, 2.7, 19.5], "color": FIRE, "power": 3.2, "reach": 6.5, "halo": 1.5},
    # hanging from the bridge
    {"at": [30.0, 5.3, 20.5], "to": [30.0, 0.0, 20.6], "cone": 58, "color": FIRE, "power": 14, "reach": 9, "halo": 2.0, "beam": [0.35, 2.6, 0.22, 5.2, 0.0]},
    {"at": [30.0, 5.3, 26.5], "to": [30.0, 0.0, 26.6], "cone": 58, "color": FIRE, "power": 14, "reach": 9, "halo": 2.0, "beam": [0.35, 2.6, 0.22, 5.2, 0.0]},
    {"at": [23.0, 6.1, 11.8], "color": FIRE, "power": 5, "reach": 8.5},
    {"at": [32.0, 6.1, 11.8], "color": COLD, "power": 5, "reach": 8.5, "fx": "flicker"},
    # the acid
    {"at": [24.5, -1.1, 20.4], "color": ACID, "power": 2.6, "reach": 6.5, "fx": "pulse"},
    {"at": [29.5, -1.1, 20.4], "color": ACID, "power": 2.6, "reach": 6.5, "fx": "pulse"},
    {"at": [24.5, -1.1, 25.4], "color": ACID, "power": 2.6, "reach": 6.5, "fx": "pulse"},
    {"at": [29.5, -1.1, 25.4], "color": ACID, "power": 2.6, "reach": 6.5, "fx": "pulse"},
    # the alarm room, its screens
    {"at": [13.5, 5.6, 10.5], "color": ALARM, "power": 9, "reach": 11, "fx": "pulse", "shadow": True, "halo": 2.4},
    {"at": [10.6, 4.7, 9.0], "color": "20e0b8", "power": 1.8, "reach": 4.5},
    {"at": [16.2, 4.6, 12.6], "color": "20e0b8", "power": 1.8, "reach": 4.5},
    # the store: lamps over the crates, blue from the small room
    {"at": [52.0, 4.4, 22.0], "to": [52.0, 0, 22.1], "color": AMBER, "power": 22, "reach": 9, "shadow": True, "beam": [0.35, 2.3, 0.2, 3.4, 0.0], **DOWN},
    {"at": [45.6, 4.4, 25.0], "to": [45.6, 0, 25.1], "color": AMBER, "power": 20, "reach": 9, "shadow": True, "beam": [0.35, 2.9, 0.11, 4.4, 0.0], **DOWN},
    {"at": [50.5, 4.4, 30.6], "to": [50.5, 0, 30.7], "color": AMBER, "power": 20, "reach": 9, "beam": [0.35, 2.9, 0.2, 4.4, 0.0], **DOWN},
    {"at": [47.0, 5.2, 18.5], "color": AMBER, "power": 6, "reach": 11, "halo": 2.4},
    {"at": [55.0, 5.2, 18.5], "color": AMBER, "power": 6, "reach": 11, "fx": "flicker", "halo": 2.4},
    {"at": [47.0, 5.2, 30.5], "color": COLD, "power": 4, "reach": 11, "halo": 2.4},
    {"at": [55.0, 5.2, 30.5], "color": COLD, "power": 4, "reach": 11, "halo": 2.4},
    {"at": [57.0, 1.9, 33.2], "color": BLUE, "power": 5, "reach": 7.5, "fx": "pulse"},
    # the last hall: fire, the ledges of the shooters are cold, the way out is green
    {"at": [20.0, 4.2, 42.5], "color": FIRE, "power": 9, "reach": 13, "shadow": True, "halo": 2.4},
    {"at": [32.0, 4.2, 42.5], "color": FIRE, "power": 9, "reach": 13, "shadow": True, "halo": 2.4},
    {"at": [25.5, 3.6, 43.5], "to": [25.5, -1.5, 43.6], "color": "ffc27a", "power": 24, "reach": 8, "beam": [0.35, 2.5, 0.22, 4.6, 0.0], **DOWN},
    {"at": [25.5, 3.4, 38.0], "color": ALARM, "power": 4, "reach": 7, "fx": "flicker", "halo": 1.4},
    {"at": [16.2, 3.6, 44.0], "color": BLUE, "power": 7, "reach": 8.5},
    {"at": [35.0, 3.6, 44.0], "color": BLUE, "power": 7, "reach": 8.5},
    {"at": [25.5, -0.4, 48.8], "color": "38ff94", "power": 5, "reach": 8, "fx": "pulse", "halo": 2.6},
]

# for the eye only: they hang too high to be walked into
props = [
    # the yard of containers
    {"what": "shade", "at": [41.5, 4.8, 46.6], "rod": 0.6, "color": AMBER}, {"what": "shade", "at": [52.0, 4.8, 46.0], "rod": 0.6, "color": COLD + "~flicker"},
    cable([37.1, 4.8, 43.0], [45.0, 5.4, 46.0], 1.0), cable([46.0, 5.4, 46.4], [56.9, 4.4, 49.0], 1.2), *torn([47.6, 5.45, 48.4], [47.7, 2.4, 48.6]),
    {"what": "steam", "at": [44.1, -1.6, 50.4], "way": [0.4, 1.0, -0.3], "on": 1.6, "off": 3.4, "power": 3.2},
    stain(POOL, 39.4, -2, 47.8, 1.8), *trail((39.6, 47.6), (42.8, 46.4), y=-2), stain(HAND, 37.0, -0.6, 45.6, 0.62, out=[1, 0, 0], turn=0), stain(POOL, 54.4, -2, 49.2, 1.6),
    {"what": "fan", "at": [38, 5.5, 25], "side": 1, "r": 1.6},
    {"what": "truss", "from": [30.0, 6.75, 14], "to": [30.0, 6.75, 32], "wide": 1.5, "high": 0.85},
    {"what": "bulb", "at": [21.0, 2.75, 25.5], "out": [1, 0, 0], "color": FIRE, "in": [21.5, 25.5]},
    {"what": "bulb", "at": [33.0, 2.75, 19.5], "out": [-1, 0, 0], "color": FIRE, "in": [32.5, 19.5]},
    {"what": "shade", "at": [30.0, 5.5, 20.5], "rod": 1.3, "color": FIRE},
    {"what": "shade", "at": [30.0, 5.5, 26.5], "rod": 1.3, "color": FIRE},
    cable([20.5, 6.9, 14.2], [30.0, 6.8, 18.0], 1.1),
    cable([30.0, 6.8, 29.0], [20.5, 6.6, 31.8], 1.3),
    cable([30.6, 6.8, 23.0], [37.8, 7.4, 20.5], 0.9),
    cable([18.2, 6.0, 20.0], [18.2, 5.4, 26.0], 0.7),
    # a torn one over the pit
    cable([26.0, 7.9, 21.0], [26.4, 4.4, 21.6], 0.15),
    {"what": "sparks", "at": [26.4, 4.35, 21.6]},
    {"what": "steam", "at": [37.6, 1.5, 29.5], "way": [-1.0, 0.25, -0.2], "on": 1.3, "off": 4.0, "power": 4.2},
    {"what": "steam", "at": [22.35, -0.7, 19.6], "way": [1.0, 0.5, 0.0], "on": 1.6, "off": 3.2, "power": 3.2},
    # the start: cables torn out of the ceiling, one still has current
    cable([6.6, 3.46, 25.0], [9.95, 3.3, 27.7], 0.3),
    cable([6.6, 3.46, 25.3], [9.95, 3.36, 28.0], 0.5, r=0.025),
    cable([9.95, 3.3, 27.7], [9.95, 0.4, 28.1], 0.0),
    cable([9.95, 3.36, 28.0], [9.95, 1.5, 28.5], 0.12, r=0.025),
    cable([2.06, 3.3, 23.2], [6.0, 3.46, 23.0], 0.42),
    cable([2.06, 3.2, 28.0], [5.4, 3.46, 28.8], 0.3, r=0.025),
    cable([7.9, 3.48, 23.3], [8.15, 1.95, 23.5], 0.08),
    cable([8.1, 3.48, 23.2], [8.7, 2.4, 22.8], 0.15, r=0.025),
    {"what": "sparks", "at": [8.15, 1.9, 23.5]},
    {"what": "pipe", "path": [[2.0, 3.25, 22.14], [10.0, 3.25, 22.14]], "r": 0.1},
    {"what": "pipe", "path": [[2.0, 3.0, 22.1], [10.0, 3.0, 22.1]], "r": 0.06},
    # somebody was dragged out of the door
    stain(POOL, 6.3, 0, 24.5, 1.8),
    stain(SPLAT2, 5.6, 0, 23.9, 1.1),
    *trail((6.5, 24.7), (8.0, 25.5), (9.6, 26.1)),
    stain(HAND, 10.0, 1.35, 24.15, 0.62, out=[-1, 0, 0], turn=0),
    stain(SPLAT, 7.0, 1.2, 22.0, 1.1, out=[0, 0, 1]),
    *trail((11.4, 26.1), (14.2, 25.8), (16.8, 26.2)),
    stain(STEPS, 12.6, 0, 25.4, 0.75, turn=-90),
    stain(STEPS, 13.9, 0, 25.3, 0.75, turn=-90),
    stain(STEPS, 15.2, 0, 25.4, 0.75, turn=-90),
    stain(SPLAT2, 15.0, 1.1, 27.0, 0.9, out=[0, 0, -1]),
    # the store
    {"what": "shade", "at": [52.0, 4.6, 22.0], "rod": 1.1, "color": AMBER},
    {"what": "shade", "at": [45.6, 4.6, 25.0], "rod": 1.1, "color": AMBER},
    {"what": "shade", "at": [50.5, 4.6, 30.6], "rod": 1.1, "color": AMBER},
    cable([43.1, 5.3, 20.5], [51.9, 5.85, 21.8], 0.9),
    cable([52.1, 5.85, 22.2], [58.9, 5.2, 27.0], 1.0),
    cable([43.1, 5.4, 29.0], [50.4, 5.85, 30.5], 0.7),
    stain(POOL, 44.6, 0, 24.3, 1.6),
    stain(SPLAT3, 46.6, 0, 26.2, 1.0),
    *trail((53.6, 31.0), (55.4, 32.4), (56.6, 33.6)),
    stain(POOL, 53.4, 0, 30.6, 1.5),
    # the last hall
    {"what": "shade", "at": [25.5, 3.8, 43.5], "rod": 0.9, "color": "ffc27a"},
    cable([15.1, 4.4, 40.0], [22.5, 4.9, 41.5], 0.7),
    cable([28.5, 4.9, 41.5], [35.9, 4.3, 39.6], 0.8),
    stain(POOL, 24.4, -2, 40.6, 1.6),
    # somebody was here before
    stain(POOL, 22.9, 0, 27.9, 1.9),
    stain(POOL, 21.6, 0, 17.6, 1.5),
    stain(SPLAT2, 23.0, 0, 17.0, 0.9),
    stain(POOL, 33.2, 0, 23.1, 1.7),
    stain(SPLAT, 34.4, 0, 22.3, 0.9),
    stain(SPLAT3, 23.4, 0, 23.3, 0.9),
    stain(SPLAT, 33.0, 1.5, 27.5, 0.9, out=[-1, 0, 0]),
]

# the rooms that were there before: what belongs into them
things += [
    ["locker", 7.4, 22.4, "bullets"], ["locker", 8.3, 22.4], ["pallet", 36.8, 16.0, 90],
    ["pallet", 44.0, 21.4, 0], ["pallet", 58.2, 27.2, 90], ["pallet", 46.0, 33.2, 0], ["generator", 16.0, 47.0, 0], ["pallet", 34.6, 38.0, 0], ["rack", 10.6, 12.4], ["pallet", 42.6, 50.2, 0],
]

# the workshop north of the store and the quarters beside it: a ring, one comes back into the store
legend.update({
    "α": {"floor": 0, "ceil": 7, "light": [0.8, 0.76, 0.66], "wall": "wall_metal", "riser": "riser"},
    "β": {"floor": 0, "ceil": 7, "light": [1.1, 1.0, 0.85], "wall": "wall_metal", "riser": "riser", "ceil_tex": "ceil_lamp"},
    "γ": {"floor": 2.6, "ceil": 7, "light": 0.8, "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "δ": {"stairs": {"dir": "z-", "from": 0, "to": 2.6}, "ceil": 7, "light": 0.9, "riser": "riser"},
    "ε": {"floor": 0.5, "ceil": 7, "light": [0.7, 1.0, 1.1], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "η": {"floor": 0, "ceil": 3.4, "light": [0.8, 0.78, 0.7], "wall": "wall_block"},
    "θ": {"floor": 0, "ceil": 3.4, "light": [1.1, 1.05, 0.95], "wall": "wall_block", "ceil_tex": "ceil_lamp"},
})
rect("α", 42, 3, 57, 12)
for x in (46, 53):
    rect("β", x, 6, x + 1, 7)
rect("γ", 42, 3, 57, 4)
rect("δ", 42, 5, 43, 9)
rect("ε", 47, 8, 51, 10)
rect("H", 45, 11, 45, 11)
rect("H", 54, 6, 54, 6)
rect("k", 47, 13, 48, 13)
rect("D", 47, 14, 48, 14)
rect("D", 58, 8, 58, 9)
rect("k", 59, 8, 61, 9)
rect("η", 62, 4, 73, 13)
for x in (64, 71):
    rect("θ", x, 9, x + 1, 10)
for x in (65, 69):
    rect("#", x, 4, x, 6)
rect("k", 64, 14, 65, 21)
rect("k", 60, 20, 63, 21)
rect("D", 59, 20, 59, 21)
rect("!", 74, 8, 74, 9)
rect("o", 75, 7, 77, 10)
things += [
    ["checkpoint", 72.6, 12.0, 180],
    # the workshop: two machines still run, what is needed for them stands on pallets
    ["generator", 48.2, 9.5, 0], ["generator", 50.8, 9.5, 0], ["pallet", 55.6, 11.6, 0], ["pallet", 56.6, 10.2, 90], ["pallet", 44.4, 11.7, 0], ["rack", 45.6, 3.5], ["rack", 46.6, 3.5],
    ["console", 52.6, 3.6], ["barrel", 57.4, 5.6], ["barrel", 56.7, 5.5], ["bottle", 42.6, 11.6], ["hung", 52.4, 11.0], ["ammo", 57.4, 7.0], ["bones", 53.0, 9.8],
    ["shooter", 50.0, 3.9, 90], ["shooter", 55.6, 3.9, 90, "23"], ["crawler", 46.0, 9.4, 90], ["crawler", 54.4, 8.4, 180], ["hunter", 53.2, 11.4, 180], ["crawler", 44.8, 7.4, 90, "23"], ["hunter", 45.4, 8.6, 90, "3"],
    ["armor", 56.6, 3.8], ["shells", 47.0, 11.6], ["bullets", 49.8, 11.9], ["medkit", 44.4, 6.2],
    # the quarters: bunks, lockers, those who slept here
    ["bed", 63.0, 4.7, 0], ["bed", 67.0, 4.7, 0], ["bed", 71.4, 4.7, 0], ["locker", 67.6, 13.6, "armor"], ["locker", 68.5, 13.6], ["locker", 69.4, 13.6, "shells"], ["locker", 70.3, 13.6, "medkit"], ["locker", 71.2, 13.6, "bullets"],
    ["med", 62.4, 12.6], ["box", 73.3, 13.2, "cells"], ["bones", 67.6, 6.2], ["bones", 71.8, 6.4], ["post", 62.4, 10.4],
    ["crawler", 67.0, 8.4, 180], ["crawler", 71.0, 7.4, 180], ["shooter", 72.4, 11.8, 180], ["hunter", 70.0, 10.4, 180, "23"], ["crawler", 63.4, 6.4, 90, "3"], ["crawler", 64.9, 17.6, -90],
    ["armor", 76.6, 7.8], ["grenades", 76.6, 9.4], ["cells", 75.8, 10.4],
]
lights += [
    {"at": [46.0, 6.2, 8.5], "color": COLD, "power": 9, "reach": 11, "halo": 2.4}, {"at": [54.6, 6.2, 8.0], "color": AMBER, "power": 8, "reach": 11, "fx": "flicker", "halo": 2.4},
    {"at": [49.5, 5.2, 9.5], "to": [49.5, 0, 9.6], "color": "8ff0ff", "power": 20, "reach": 9, "shadow": True, "beam": [0.35, 2.6, 0.2, 5.0, 0.0], **DOWN},
    {"at": [65.0, 3.0, 9.8], "color": COLD, "power": 3.4, "reach": 8, "halo": 1.8}, {"at": [71.6, 3.0, 9.8], "color": COLD, "power": 3.0, "reach": 8, "fx": "flicker", "halo": 1.8},
    {"at": [67.4, 2.7, 5.4], "color": ALARM, "power": 4, "reach": 6, "fx": "pulse", "halo": 1.2},
]
props += [
    {"what": "shade", "at": [49.5, 5.4, 9.5], "rod": 1.5, "color": "8ff0ff"}, cable([42.1, 6.4, 6.0], [49.0, 6.9, 9.4], 1.0), cable([50.0, 6.9, 9.6], [57.9, 6.0, 11.0], 1.1), *torn([55.4, 6.95, 9.2], [55.6, 3.6, 9.4]),
    stain(POOL, 53.2, 0, 9.6, 1.7), *trail((53.4, 9.2), (56.8, 8.6), (60.6, 8.4)), stain(HAND, 58.0, 1.35, 10.4, 0.62, out=[-1, 0, 0], turn=0),
    stain(POOL, 67.4, 0, 5.8, 1.7), stain(SPLAT2, 66.6, 0, 7.6, 1.0), stain(POOL, 71.6, 0, 6.2, 1.5), *trail((64.6, 12.6), (64.8, 16.0), (64.4, 19.6)), *torn([72.6, 3.35, 9.4], [72.8, 1.9, 9.2]),
]

m.save("dock", "Сектор Ноль: погрузочный док", "dock", [3.5, 25.8, 0], legend, things,
       lights=lights, props=props, par=380, after=["Док пуст. Клеть идёт вниз, в лаборатории:", "оттуда сигнал и пропал."])
