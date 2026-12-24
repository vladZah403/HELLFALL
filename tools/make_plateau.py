"""Builds data/levels/plateau.json, the way over the surface: python tools/make_plateau.py

Everything outside has "ceil_tex": "sky". Where two such cells of different
height meet, the view draws sky between them, so rocks and walls end freely.
"""
from level_kit import AMBER, COLD, DOWN, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, STEPS, Map, alarm, cable, stain, torn, trail

m = Map(88, 54)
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

# the cage and the gully
rect("a", 3, 26, 8, 31)
rect("A", 5, 28, 6, 29)
rect("K", 9, 25, 9, 32)
rect("D", 9, 28, 9, 29)
rect("r", 10, 26, 17, 31)
rect("b", 12, 26, 13, 26)
rect("b", 15, 31, 17, 31)
# the landing place
rect("p", 18, 16, 45, 40)
rect("1", 26, 23, 37, 33)
rect("P", 27, 24, 36, 32)
for x0, z0, x1, z1 in ((21, 19, 22, 20), (41, 36, 42, 38), (23, 35, 24, 35), (41, 21, 42, 22), (18, 32, 18, 35), (45, 38, 45, 40), (32, 38, 33, 38)):
    rect("b", x0, z0, x1, z1)
rect("c", 29, 18, 33, 19)
rect("c", 21, 25, 22, 28)
rect("~", 40, 26, 43, 30)
# the ridge, its stairs and the hut with the card
rect("R", 14, 5, 45, 9)
rect("R", 20, 10, 36, 15)
rect("S", 39, 10, 41, 15)
rect("K", 13, 4, 13, 10)
rect("E", 13, 6, 13, 7)
rect("h", 5, 4, 12, 10)
rect("H", 8, 6, 9, 7)
rect("[", 8, 11, 9, 11)
rect("q", 6, 12, 11, 14)
# the radio bunker: the switch of the gate
rect("K", 26, 41, 35, 41)
rect("U", 30, 41, 31, 41)
rect("v", 24, 42, 38, 50)
rect("V", 27, 45, 28, 47)
rect("V", 34, 45, 35, 47)
rect("T", 30, 45, 31, 46)
rect("L", 31, 51, 31, 51)
rect("{", 23, 46, 23, 47)
rect("m", 19, 45, 22, 48)
rect("(", 17, 18, 17, 19)
rect("m", 12, 16, 16, 21)
# the store
rect("K", 46, 17, 46, 22)
rect("D", 46, 19, 46, 20)
rect("k", 47, 14, 56, 24)
rect("2", 50, 17, 51, 18)
rect("3", 52, 17, 53, 18)
rect("3", 49, 22, 52, 23)
rect("2", 48, 22, 48, 23)
# the ravine south of the pass
rect("f", 51, 39, 54, 41)
rect("i", 47, 42, 61, 48)
rect("f", 47, 41, 61, 41)
rect("J", 48, 42, 49, 44)
rect("I", 53, 43, 54, 44)
rect("I", 57, 45, 58, 46)
rect("I", 52, 46, 53, 47)
rect("I", 47, 49, 61, 51)
rect("W", 47, 49, 50, 51)
rect("*", 54, 50, 55, 51)
# through the gate: the pass
rect("G", 46, 31, 46, 34)
rect("f", 47, 27, 58, 38)
rect("t", 55, 27, 58, 29)
rect("u", 53, 27, 54, 29)
rect("x", 50, 31, 50, 32)
rect("x", 53, 35, 54, 35)
rect("f", 59, 31, 63, 34)
# the last field: a stream of acid with two bridges
rect("y", 64, 20, 80, 44)
rect("w", 70, 20, 72, 44)
rect("g", 70, 26, 72, 27)
rect("g", 70, 38, 72, 39)
rect("j", 70, 23, 72, 25)  # every part of the stream has its way out
rect("s", 70, 28, 72, 30)
rect("s", 70, 40, 72, 42)
rect("B", 67, 29, 67, 31)
rect("B", 75, 34, 77, 34)
rect("B", 76, 24, 76, 26)
rect("X", 66, 37, 67, 37)
rect("X", 78, 29, 78, 30)
rect("M", 78, 19, 78, 19)
rect("K", 81, 30, 81, 35)
rect("N", 81, 32, 81, 33)
rect("z", 82, 30, 86, 35)
rect("e", 84, 31, 86, 34)
rect("]", 63, 25, 63, 26)
rect("m", 60, 23, 62, 28)
rect("]", 81, 38, 81, 39)
rect("m", 82, 37, 85, 41)
# secrets: in the gully, behind the store, at the end of the ridge, on the last field
rect("!", 13, 32, 14, 32)
rect("o", 11, 33, 16, 36)
rect("?", 57, 18, 57, 19)
rect("o", 58, 16, 61, 20)
rect("&", 46, 7, 46, 8)
rect("O", 47, 5, 51, 10)
rect("!", 66, 45, 67, 45)
rect("o", 65, 46, 69, 49)

things = [
    ["terminal", 6.5, 31.5, "plateau1"], ["terminal", 44.5, 16.5, "plateau2"],
    # what breaks
    ["console", 38.5, 45.5], ["console", 34.5, 50.5], ["bottle", 28.5, 5.5], ["bottle", 80.5, 36.5], ["bottle", 45.5, 19.0], ["bottle", 18.5, 37.5],
    ["part", 13.6, 34.6], ["part", 48.4, 9.0],  # in two of the secrets
    ["med", 3.8, 29.0], ["bones", 7.6, 27.2], ["barrel", 14.6, 30.4],
    ["barrel", 20.0, 24.4], ["barrel", 36.0, 22.2], ["barrel", 25.4, 34.6], ["barrel", 38.8, 24.0], ["box", 27.6, 24.6, "shells"], ["box", 36.4, 32.4, "bullets"], ["brazier", 26.8, 28.4], ["brazier", 37.4, 28.4], ["post", 24.0, 17.0], ["bones", 30.4, 36.0], ["bones", 42.6, 32.4], ["ammo", 44.6, 39.2],
    ["box", 11.4, 9.6, "medkit_small"], ["barrel", 27.0, 8.4], ["bones", 38.0, 6.0],
    ["med", 24.8, 42.8], ["box", 38.0, 49.6, "shells"], ["hung", 34.0, 44.2], ["hung", 28.6, 48.6], ["barrel", 36.6, 49.4],
    ["box", 56.0, 14.8, "cells"], ["box", 48.0, 18.2], ["barrel", 55.4, 18.0], ["hung", 54.8, 19.4],
    ["barrel", 49.0, 28.4], ["barrel", 52.0, 37.0], ["bones", 56.4, 36.4], ["post", 48.0, 30.4],
    ["brazier", 50.4, 41.4], ["brazier", 55.4, 41.4], ["bones", 59.6, 50.4], ["bones", 48.6, 41.6], ["barrel", 60.6, 49.8], ["barrel", 56.6, 50.4], ["moth", 56.0, 44.0, -90], ["moth", 50.6, 47.0, -90, "23"], ["shooter", 58.6, 50.4, -90], ["crawler", 52.4, 50.4, -90, "23"],
    ["shells", 57.9, 46.0], ["armor", 48.4, 50.4], ["gun_launcher", 49.6, 50.4], ["grenades", 48.0, 51.4], ["medkit", 50.2, 51.4], ["cells", 60.8, 51.4],
    ["med", 65.0, 43.6], ["ammo", 79.8, 21.0], ["barrel", 74.8, 30.4], ["barrel", 67.4, 33.0], ["box", 80.0, 40.6, "shells"], ["box", 65.4, 26.4], ["brazier", 73.6, 26.6], ["brazier", 73.6, 38.6], ["bones", 77.0, 32.0], ["bones", 67.0, 41.6], ["hung", 85.4, 30.8],
    ["canister", 16.4, 27.0], ["canister", 25.0, 21.6], ["canister", 34.6, 20.6], ["canister", 38.6, 34.6], ["canister", 39.4, 35.2], ["canister", 23.6, 30.4],
    ["canister", 29.0, 12.6], ["canister", 25.0, 43.4], ["canister", 37.6, 43.4], ["canister", 55.4, 15.4], ["canister", 48.0, 36.6],
    ["canister", 57.0, 31.4], ["canister", 57.6, 32.4], ["canister", 65.4, 21.4], ["canister", 74.4, 42.6], ["canister", 75.2, 43.0], ["canister", 79.0, 36.0], ["canister", 68.6, 24.6],
    # the cage and the gully: the first burster comes alone and from afar
    ["shells", 3.8, 30.6], ["bullets", 3.8, 26.8], ["medkit_small", 7.8, 30.8], ["burster", 24.4, 28.9, 180], ["crawler", 19.4, 23.6, 120],
    ["armor", 12.0, 34.6], ["grenades", 13.6, 35.4], ["shells", 15.4, 34.6], ["medkit", 15.4, 33.6],
    # the landing place
    ["shooter", 31.5, 28.5, 180], ["crawler", 38.6, 19.0, 160], ["crawler", 26.0, 37.6, -150], ["hunter", 43.6, 33.6, 180], ["shooter", 29.0, 11.6, 90],
    ["shooter", 24.0, 13.6, 90, "23"], ["moth", 36.0, 36.4, -160], ["burster", 43.0, 18.0, 160, "23"], ["crawler", 34.6, 36.4, 180, "3"],
    ["gun_shotgun", 31.5, 26.0], ["shells", 28.4, 31.4], ["bullets", 35.4, 25.4], ["medkit", 19.6, 38.6], ["medkit_small", 44.0, 24.0], ["medkit", 35.0, 21.6, "1"], ["cells", 44.0, 35.6],
    # the ridge and the hut
    ["crawler", 40.0, 7.0, 90], ["sniper", 37.6, 7.6, 90], ["burster", 24.0, 7.4, 0, "a"], ["hunter", 33.0, 7.0, 0], ["moth", 19.0, 7.0, 0, "23"], ["medkit_small", 44.4, 5.6], ["shells", 35.6, 14.6], ["bullets", 20.8, 14.4],
    ["key_blue", 6.0, 7.0], ["cells", 5.8, 9.6], ["medkit", 11.4, 4.8], ["gun_lance", 5.8, 4.8],
    ["hunter", 7.4, 13.0, -90], ["crawler", 9.6, 13.0, -90], ["shooter", 10.6, 13.4, -90, "23"], ["crawler", 6.6, 13.6, -90, "3"],
    ["armor_big", 49.6, 7.6], ["grenades", 50.4, 6.0], ["cells", 50.4, 9.4], ["medkit", 48.4, 9.6],
    # the store
    ["crawler", 50.4, 20.4, 180], ["burster", 54.6, 20.6, 180, "a"], ["shooter", 54.4, 15.6, 150], ["crawler", 48.6, 15.4, 90, "23"],
    ["gun_rifle", 52.6, 17.8], ["gun_burner", 50.6, 15.0], ["fuel", 52.0, 15.0], ["bullets", 55.4, 22.6], ["shells", 47.8, 15.0], ["grenades", 55.6, 23.6], ["medkit", 47.8, 23.6], ["cells", 50.6, 22.6],
    ["medkit", 59.0, 16.8], ["armor", 60.4, 17.6], ["shells", 60.4, 19.4], ["bullets", 59.0, 19.6],
    # the radio bunker
    ["brute", 34.6, 48.6, -120], ["shooter", 26.0, 48.8, -60], ["hunter", 36.6, 44.0, 180, "23"], ["crawler", 28.4, 49.4, -90], ["checkpoint", 31.0, 43.0, 90],
    ["medkit", 24.8, 49.8], ["shells", 37.8, 47.0], ["bullets", 24.8, 45.0], ["cells", 32.8, 43.0], ["medkit_small", 37.8, 43.0], ["armor", 24.8, 43.0],
    # after the switch: behind the wall, and at the landing place
    ["hunter", 21.0, 46.0, 0], ["burster", 20.4, 47.4, 0], ["crawler", 21.6, 47.6, 0, "23"],
    ["burster", 15.2, 18.2, 0], ["hunter", 14.4, 19.4, 0], ["crawler", 15.4, 20.0, 0], ["brute", 13.4, 17.6, 0, "23"],
    # the pass
    ["shooter", 56.8, 28.2, 160], ["shooter", 57.4, 29.0, 160, "23"], ["burster", 52.6, 33.4, 180], ["crawler", 55.0, 37.0, 180], ["burster", 56.4, 34.0, 180, "3"], ["hunter", 57.4, 36.6, 180, "a"],
    ["medkit", 48.0, 28.0], ["shells", 57.4, 27.8], ["bullets", 57.8, 37.8], ["grenades", 48.0, 37.8], ["fuel", 49.4, 37.8], ["armor", 60.6, 31.6],
    ["checkpoint", 61.4, 32.6, 0],
    # the last field
    ["shooter", 74.6, 30.0, 180], ["shooter", 74.6, 40.6, 180], ["crawler", 68.6, 34.6, 180], ["moth", 73.6, 23.0, 150], ["moth", 74.4, 36.4, 180, "23"], ["burster", 68.8, 41.0, -120],
    ["brute", 78.4, 27.4, 180, "a"], ["sniper", 79.6, 31.0, 180, "23"], ["hunter", 78.6, 41.6, -150, "a"], ["burster", 74.6, 21.6, 120, "23a"],
    ["medkit", 64.8, 43.6], ["fuel", 66.4, 43.6], ["fuel", 78.2, 43.6], ["medkit", 79.8, 21.0], ["shells", 64.8, 20.8], ["bullets", 74.4, 33.0], ["cells", 79.6, 43.6], ["grenades", 74.0, 20.8], ["medkit_small", 68.8, 21.0], ["shells", 79.8, 35.6],
    # after the last switch
    ["brute", 61.0, 25.2, 0], ["burster", 61.6, 26.8, 0], ["crawler", 60.8, 24.0, 0, "23"], ["lurker", 83.6, 38.6, 180], ["burster", 83.0, 39.8, 180], ["shooter", 84.4, 40.2, 180, "3"], ["crawler", 84.6, 38.0, 180, "23"],
    ["armor_big", 67.0, 48.2], ["medkit", 65.8, 48.4], ["cells", 68.4, 47.0], ["grenades", 68.6, 48.6],
    ["medkit_small", 82.8, 30.8], ["medkit_small", 82.8, 34.8],
]

# the lamps at the corners of the landing pad still wait for somebody
corners = [alarm([x, 1.1, z], [0, 1, 0], reach=7, power=5) for x, z in ((27.3, 20.3), (36.7, 20.3), (27.3, 31.7), (36.7, 31.7))]
lights = [c[0] for c in corners] + [
    # the store: cold, one lamp under a shade over the crates
    {"at": [51.8, 2.75, 20.4], "to": [51.8, 0, 20.5], "color": AMBER, "power": 20, "reach": 7.5, "shadow": True, "beam": [0.35, 2.4, 0.2, 2.7, 0.0], **DOWN},
    {"at": [49.0, 3.2, 15.6], "color": COLD, "power": 4.4, "reach": 8.5, "fx": "flicker", "halo": 1.8},
    {"at": [55.0, 3.2, 23.0], "color": COLD, "power": 4.4, "reach": 8.5, "halo": 1.8},
    # the hut of the crew: hardly more than its screens
    {"at": [9.0, 5.6, 7.0], "color": "a8c4ff", "power": 4.5, "reach": 8, "halo": 2.4},
]
props = [
    *[c[1] for c in corners],
    # the way in
    stain(POOL, 6.4, 0, 27.6, 1.6), *trail((6.6, 27.8), (8.8, 28.9)), stain(HAND, 9.0, 1.35, 27.4, 0.62, out=[-1, 0, 0], turn=0), stain(SPLAT2, 5.2, 0, 30.4, 1.0),
    # the landing: something burned here
    stain(SOOT, 31.0, 1.1, 25.0, 3.2), stain(SOOT, 33.4, 1.1, 27.4, 2.2), stain(SOOT, 29.6, 1.1, 28.6, 1.8), stain(POOL, 30.2, 1.1, 22.8, 1.5, turn=0),
    *trail((29.8, 23.4), (28.4, 26.0), y=1.1), stain(SPLAT, 35.4, 1.1, 24.0, 1.1),
    stain(SOOT, 22.4, 0, 34.6, 2.4), stain(SOOT, 41.6, 0, 20.4, 2.0), stain(POOL, 24.6, 0, 18.4, 1.5),
    # the store, the bunker
    {"what": "shade", "at": [51.8, 2.95, 20.4], "rod": 0.4, "color": AMBER},
    stain(POOL, 49.4, 0, 20.6, 1.6), *trail((49.6, 20.0), (51.6, 18.6), (54.4, 18.8)), cable([47.1, 4.2, 15.0], [56.9, 4.0, 17.0], 0.8),
    stain(POOL, 26.6, 0, 48.6, 1.7), *trail((27.0, 48.2), (29.6, 46.6), (30.6, 43.4)), stain(SPLAT3, 35.4, 0, 50.6, 1.2), stain(STEPS, 31.6, 0, 42.6, 0.75, turn=0),
    # the shaft
    stain(SPLAT, 67.4, 0, 26.6, 1.2), stain(POOL, 76.6, 0, 33.6, 1.7), *trail((77.0, 33.4), (80.6, 32.6)),
]

# the rooms that were there before: what belongs into them
things += [
    ["locker", 3.5, 27.4, "shells"], ["locker", 3.5, 31.4], ["pallet", 19.4, 17.0, 0], ["generator", 44.8, 36.8, 0], ["rack", 5.6, 8.4], ["bed", 25.6, 43.0, 0], ["bed", 36.8, 43.0, 0], ["locker", 25.0, 50.4, "medkit"],
    ["pallet", 48.0, 23.8, 0], ["pallet", 56.5, 23.5, 0], ["pallet", 47.6, 28.0, 90], ["generator", 68.6, 44.4, 0], ["pallet", 74.6, 21.0, 0],
]

# the camp between the ridge and the store, and the house of the radio
legend.update({
    "α": {"floor": 0, "ceil": 3.6, "light": [0.75, 0.8, 0.85], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_panel"},
    "β": {"floor": 0, "ceil": 3.6, "light": [1.05, 1.1, 1.15], "floor_tex": "floor_grate", "wall": "wall_tech", "ceil_tex": "ceil_lamp"},
})
rect("f", 53, 3, 70, 12)
rect("R", 43, 2, 44, 4)
rect("R", 45, 2, 56, 3)
rect("R", 53, 4, 56, 5)
rect("S", 53, 6, 54, 11)
rect("x", 60, 8, 61, 9)
rect("x", 66, 5, 66, 6)
rect("D", 54, 13, 55, 13)
rect("D", 71, 7, 71, 8)
rect("α", 72, 3, 84, 12)
rect("β", 75, 7, 76, 8)
rect("β", 81, 7, 82, 8)
rect("T", 78, 3, 78, 5)
rect("T", 78, 10, 78, 12)
rect("!", 81, 13, 82, 13)
rect("o", 79, 14, 83, 16)
things += [
    ["checkpoint", 72.8, 8.0, 0],
    # the camp: they dug in here and waited for a ship
    ["pallet", 58.6, 4.0, 0], ["pallet", 60.0, 3.8, 12], ["pallet", 69.4, 11.4, 90], ["pallet", 68.2, 11.6, 0], ["generator", 64.0, 3.9, 0], ["brazier", 63.4, 9.6], ["brazier", 57.4, 9.4], ["barrel", 66.6, 11.6], ["barrel", 66.0, 12.2], ["barrel", 59.4, 9.4],
    ["bones", 62.4, 10.8], ["bones", 58.4, 10.2], ["bones", 67.6, 8.0], ["box", 60.6, 12.3, "bullets"], ["box", 61.5, 12.4, "medkit_small"], ["post", 70.3, 5.6], ["post", 70.3, 9.6], ["hung", 68.6, 3.8],
    ["sniper", 55.4, 4.6, 0], ["shooter", 62.6, 6.4, 180], ["shooter", 67.6, 6.4, 180, "23"], ["crawler", 58.4, 7.4, 180], ["crawler", 64.6, 10.8, 180], ["hunter", 68.6, 9.4, 180], ["moth", 62.0, 4.6, 180], ["burster", 58.6, 11.6, 180, "23"], ["hunter", 47.4, 2.9, 180, "3"],
    ["medkit", 56.4, 3.0], ["shells", 60.9, 8.9], ["cells", 69.6, 4.0], ["grenades", 66.5, 5.9],
    # the house of the radio
    ["rack", 73.4, 3.4], ["rack", 74.4, 3.4], ["rack", 80.6, 3.4], ["rack", 81.6, 3.4], ["console", 76.4, 3.5], ["console", 84.4, 7.6], ["locker", 73.4, 12.6, "armor"], ["locker", 74.4, 12.6, "grenades"], ["locker", 75.4, 12.6],
    ["bed", 80.4, 11.8, 0], ["ammo", 84.4, 4.6], ["med", 84.4, 10.6], ["bones", 81.4, 10.4],
    ["lurker", 76.4, 9.8, 180], ["shooter", 82.8, 5.6, 180], ["crawler", 80.2, 8.0, 180], ["crawler", 74.4, 5.6, 90, "23"], ["brute", 83.0, 9.2, 180], ["shells", 72.8, 10.8], ["bullets", 79.6, 5.4], ["medkit", 77.4, 11.8],
    ["armor_big", 80.4, 15.4], ["fuel", 82.8, 15.6], ["grenades", 82.8, 14.6], ["cells", 79.8, 14.6],
]
lights += [
    {"at": [63.4, 1.5, 9.6], "color": "ff8f30", "power": 5, "reach": 8, "fx": "fire", "extra": True}, {"at": [75.9, 3.1, 7.9], "color": "a29cff", "power": 4, "reach": 9, "halo": 1.8}, {"at": [81.9, 3.1, 7.9], "color": "a29cff", "power": 4, "reach": 9, "fx": "flicker", "halo": 1.8},
    {"at": [74.0, 1.9, 4.4], "color": "30ff90", "power": 2.4, "reach": 5}, {"at": [81.2, 1.9, 4.4], "color": "30ff90", "power": 2.4, "reach": 5},
]
props += [stain(5, 62.2, 0, 10.6, 1.8), stain(5, 81.2, 0, 10.2, 1.7), *trail((80.6, 9.6), (77.0, 8.4), (73.0, 7.6), (69.4, 7.6)), stain(3, 75.2, 0, 10.4, 1.1), stain(17, 72.0, 1.35, 5.4, 0.62, out=[1, 0, 0], turn=0)]

m.save("plateau", "Сектор Ноль: плато", "plateau", [4.2, 28.9, 0], legend, things, lights=lights, props=props, air="sand", par=420,
       after=["Шахта дышит жаром. Внизу ядро", "и тот, кто его сторожит."])
