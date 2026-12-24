"""Builds data/levels/forge.json, the foundry round the core: python tools/make_forge.py

Down in steps: three terraces of the casting hall, the cooling chamber with the
red card on a pillar, the armoury, and the cage that goes down to the warden.
"""
from level_kit import AMBER, COLD, DOWN, FIRE, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, STEPS, Map, cable, stain, torn, trail

m = Map(68, 69)
rect = m.rect

HEAT = [1.0, 0.72, 0.52]
legend = {
    "#": {"solid": True},
    "F": {"solid": True, "wall": "wall_furnace"},
    "H": {"solid": True, "wall": "wall_basalt"},
    "a": {"floor": 3, "ceil": 6.2, "light": [0.95, 0.82, 0.7], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "d": {"floor": 3, "door": {"to": 5.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "k": {"floor": 3, "ceil": 5.8, "light": [0.9, 0.62, 0.46], "fx": "flicker", "wall": "wall_girder", "floor_tex": "floor_grate"},
    # the casting hall: three terraces and a river of slag
    "A": {"floor": 3, "ceil": 9, "light": [0.92, 0.74, 0.62], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "B": {"floor": 1.5, "ceil": 9, "light": [0.84, 0.62, 0.5], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "E": {"floor": 0, "ceil": 9, "light": [0.92, 0.62, 0.46], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "l": {"floor": 1.5, "ceil": 9, "light": [1.2, 1.0, 0.8], "wall": "wall_basalt", "riser": "wall_girder", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "s": {"stairs": {"dir": "x-", "from": 1.5, "to": 3}, "ceil": 9, "light": 0.85, "riser": "riser"},
    "t": {"stairs": {"dir": "x-", "from": 0, "to": 1.5}, "ceil": 9, "light": 0.85, "riser": "riser"},
    "f": {"floor": -0.5, "ceil": 9, "light": [1.5, 0.85, 0.4], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "j": {"floor": 0, "ceil": 9, "light": [1.2, 0.8, 0.5], "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "c": {"floor": 0.95, "ceil": 9, "light": [0.95, 0.7, 0.55], "riser": "crate", "floor_tex": "crate"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    # the cooling chamber: a ring above, the card on a pillar in the slag
    "C": {"floor": 0, "ceil": 8, "light": [0.9, 0.8, 0.76], "wall": "wall_girder", "riser": "wall_girder", "floor_tex": "floor_slab"},
    "M": {"floor": 0, "ceil": 8, "light": [1.05, 0.98, 0.9], "wall": "wall_girder", "floor_tex": "floor_slab", "ceil_tex": "ceil_lamp"},
    "N": {"floor": 3.2, "ceil": 8, "light": [0.98, 0.88, 0.82], "wall": "wall_girder", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "g": {"floor": -0.5, "ceil": 8, "light": [1.5, 0.85, 0.4], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "L": {"floor": 0, "ceil": 8, "lift": {"to": 3.2, "speed": 2.2, "wait": 3}, "light": 1.0, "wall": "wall_girder",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    # down to the armoury
    "R": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_red", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -2.5}, "ceil": 3, "light": [0.9, 0.5, 0.36], "fx": "flicker", "wall": "wall_basalt", "riser": "riser"},
    "r": {"floor": -2.5, "ceil": 1, "light": [0.95, 0.86, 0.74], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "V": {"floor": -2.5, "ceil": 1, "light": [1.2, 1.1, 0.95], "wall": "wall_girder", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "Q": {"floor": -2.5, "ceil": 0.3, "lift": {"to": -6.5, "speed": 2.6, "wait": 2.5}, "light": 1.0, "wall": "wall_furnace",
          "riser": "lift_side", "floor_tex": "floor_lift"},
    "u": {"floor": -6.5, "ceil": -3.9, "light": [1.0, 0.6, 0.4], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    # the shambles: islands in the slag, what hangs there was brought down for the warden
    "z": {"floor": -2.5, "door": {"to": 0.1, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "J": {"floor": -2.5, "ceil": 3.5, "light": [0.42, 0.44, 0.52], "wall": "wall_metal", "riser": "wall_girder", "floor_tex": "floor_iron"},
    "i": {"floor": -3.0, "ceil": 3.5, "light": [0.6, 0.4, 0.4], "fx": "pulse", "wall": "wall_metal", "riser": "wall_girder", "floor_tex": "ichor", "hurt": 18},
    "6": {"floor": -1.8, "ceil": 3.5, "light": [0.7, 0.68, 0.72], "wall": "wall_metal", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    "*": {"floor": -2.5, "ceil": 3.5, "light": [1.2, 0.9, 0.5], "throw": 9.5, "riser": "wall_hazard", "floor_tex": "floor_pad"},
    "W": {"floor": -0.8, "ceil": 3.5, "light": [0.8, 0.7, 0.6], "wall": "wall_metal", "riser": "wall_hazard", "floor_tex": "floor_grate"},
    # the warden's hall
    # what sinks and burns at the end
    "S": {"floor": -6.5, "ceil": 2, "light": [0.95, 0.6, 0.44], "lift": {"to": -6.85, "speed": 0.5, "wait": 1e9, "trap": "boss_2"}, "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "floor_iron", "header": "wall_basalt"},
    "y": {"floor": -6.5, "ceil": 2, "light": [0.95, 0.6, 0.44], "wall": "wall_basalt", "floor_tex": "floor_iron", "header": "wall_basalt"},
    "Y": {"floor": -6.5, "ceil": 2, "light": [1.3, 0.95, 0.7], "wall": "wall_basalt", "floor_tex": "floor_iron", "ceil_tex": "ceil_lamp"},
    "h": {"floor": -7.0, "ceil": 2, "light": [1.6, 0.9, 0.42], "fx": "pulse", "wall": "wall_basalt", "riser": "wall_basalt", "floor_tex": "slag", "hurt": 18},
    "1": {"floor": -5.95, "ceil": 2, "light": [1.0, 0.7, 0.54], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "2": {"floor": -5.4, "ceil": 2, "light": [1.1, 0.85, 0.7], "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "]": {"floor": -6.5, "door": {"to": -3.5, "speed": 1.6, "wait": 1e9, "trap": "boss_dead"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "x": {"floor": -6.5, "ceil": -3, "light": [0.8, 1.0, 0.9], "wall": "wall_girder", "floor_tex": "floor_iron"},
    "e": {"floor": -6.5, "ceil": -3, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_girder", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_basalt", "floor_tex": "floor_grate"},
    "{": {"floor": 3.2, "door": {"to": 5.8, "speed": 3.2, "wait": 1e9, "trap": "key_red"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_grate"},
    "(": {"floor": -6.5, "door": {"to": -3.9, "speed": 3.2, "wait": 1e9, "trap": "boss_1"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_grate"},
    ")": {"floor": -6.5, "door": {"to": -3.9, "speed": 3.2, "wait": 1e9, "trap": "boss_2"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_furnace", "floor_tex": "floor_grate"},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    "n": {"floor": 3.2, "ceil": 6, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    "b": {"floor": -6.5, "ceil": -3.7, "light": [0.8, 0.34, 0.22], "wall": "wall_basalt", "floor_tex": "floor_grate"},
    # secrets
    "!": {"floor": 3, "door": {"to": 5.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "?": {"floor": 3, "door": {"to": 5.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_basalt", "floor_tex": "floor_slab"},
    "&": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "%": {"floor": -2.5, "door": {"to": 0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_girder", "floor_tex": "floor_slab"},
    "o": {"floor": 3, "ceil": 5.6, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "O": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "0": {"floor": -2.5, "ceil": 0.2, "light": [0.75, 1.1, 0.95], "wall": "wall_metal", "floor_tex": "floor_lift"},
}

rect("a", 3, 11, 8, 16)
rect("d", 9, 13, 9, 14)
rect("k", 10, 13, 11, 14)
# the casting hall
rect("A", 12, 4, 18, 25)
rect("B", 19, 4, 28, 25)
rect("E", 29, 4, 41, 25)
for x, z in ((25, 6), (25, 22)):
    rect("l", x, z, x + 1, z + 1)
rect("s", 19, 6, 21, 8)
rect("t", 29, 20, 31, 22)
rect("f", 33, 4, 35, 25)
rect("j", 33, 8, 35, 9)
rect("j", 33, 21, 35, 22)
for x, z in ((23, 10), (23, 18), (38, 14), (15, 18)):
    rect("F", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((30, 12, 30, 14), (37, 6, 38, 6), (40, 21, 41, 22)):
    rect("c", x0, z0, x1, z1)
# the cooling chamber
rect("D", 42, 14, 42, 15)
rect("C", 43, 7, 57, 25)
for x, z in ((45, 12), (45, 20), (53, 22)):
    rect("M", x, z, x + 1, z + 1)
rect("N", 43, 4, 60, 6)
rect("N", 58, 4, 60, 25)
rect("g", 48, 10, 55, 19)
rect("N", 50, 12, 53, 17)
rect("N", 54, 14, 57, 15)
rect("L", 43, 7, 44, 8)
# the armoury and the cage
rect("R", 36, 26, 37, 26)
rect("v", 36, 27, 37, 31)
rect("r", 30, 32, 43, 37)
rect("V", 32, 34, 33, 35)
rect("V", 40, 34, 41, 35)
rect("Q", 36, 38, 37, 39)
rect("u", 36, 40, 37, 40)
# the shambles
rect("z", 44, 34, 44, 35)
rect("J", 45, 32, 65, 39)
rect("i", 49, 32, 61, 39)
rect("6", 51, 34, 52, 35)
rect("6", 55, 36, 56, 37)
rect("6", 54, 32, 55, 33)
rect("6", 59, 34, 60, 35)
rect("*", 63, 38, 64, 39)
rect("W", 62, 32, 65, 34)
# the warden's hall
rect("y", 21, 41, 52, 62)
for x, z in ((24, 43), (48, 43), (24, 59), (48, 59), (36, 46), (36, 57)):
    rect("Y", x, z, x + 1, z + 1)
for x, z in ((28, 46), (44, 46), (28, 56), (44, 56)):
    rect("H", x, z, x + 1, z + 1)
rect("h", 34, 50, 39, 53)
rect("1", 23, 50, 26, 53)
rect("2", 24, 51, 25, 52)
rect("1", 47, 50, 50, 53)
rect("2", 48, 51, 49, 52)
for x, z, a, b in ((34, 48, 39, 48), (34, 55, 39, 55), (31, 50, 31, 53), (42, 50, 42, 53)):
    rect("S", x, z, a, b)
rect("]", 36, 63, 37, 63)
rect("x", 33, 64, 40, 67)
rect("e", 36, 65, 37, 66)
# closets
rect("[", 46, 26, 47, 26)
rect("m", 45, 27, 48, 29)
rect("[", 36, 3, 37, 3)
rect("m", 35, 1, 38, 2)
rect("{", 61, 10, 61, 11)
rect("n", 62, 9, 65, 12)
for door, z in (("(", 44), (")", 58)):
    rect(door, 20, z, 20, z + 1)
    rect("b", 16, z - 1, 19, z + 2)
    rect(door, 53, z, 53, z + 1)
    rect("b", 54, z - 1, 57, z + 2)
# secrets: by the start, off the upper terrace, under the ring, by the armoury
rect("!", 5, 10, 6, 10)
rect("o", 3, 7, 8, 9)
rect("?", 14, 26, 15, 26)
rect("o", 12, 27, 17, 30)
rect("&", 53, 26, 54, 26)
rect("O", 52, 27, 57, 30)
rect("%", 29, 34, 29, 35)
rect("0", 25, 33, 28, 36)

things = [
    ["terminal", 5.5, 16.5, "forge1"], ["terminal", 48.5, 4.5, "forge2"],
    # what breaks
    ["bottle", 26.5, 25.5], ["bottle", 43.5, 9.5], ["bottle", 50.5, 62.5], ["bottle", 23.5, 62.5], ["bottle", 45.5, 41.5], ["bottle", 40.5, 62.5], ["console", 55.5, 46.5], ["console", 41.5, 19.5],
    ["part", 16.4, 29.2], ["part", 26.6, 34.8],  # in two of the secrets
    ["med", 3.8, 13.6], ["box", 7.8, 11.8, "shells"], ["bones", 6.4, 15.4],
    ["barrel", 17.8, 4.8], ["barrel", 12.8, 17.4], ["barrel", 28.4, 24.4], ["barrel", 36.8, 16.0], ["barrel", 41.2, 17.6], ["box", 19.8, 4.8, "bullets"], ["box", 28.2, 16.6], ["box", 41.2, 13.0, "shells"], ["brazier", 29.6, 4.8], ["brazier", 40.8, 24.8], ["hung", 24.8, 13.6], ["hung", 31.4, 16.4], ["hung", 38.2, 19.6], ["ammo", 12.8, 11.4], ["bones", 26.0, 20.4], ["bones", 39.4, 10.0],
    ["barrel", 45.0, 9.6], ["barrel", 56.6, 12.0], ["box", 43.8, 17.4, "cells"], ["hung", 47.2, 15.4], ["hung", 56.6, 17.6], ["brazier", 55.0, 25.5], ["med", 43.8, 12.4], ["bones", 49.0, 22.6],
    ["med", 30.6, 34.6], ["ammo", 43.0, 37.4], ["hung", 33.6, 33.2], ["bones", 39.4, 33.0],
    ["hung", 47.4, 33.2], ["hung", 50.4, 37.4], ["hung", 53.8, 35.2], ["hung", 57.6, 33.4], ["hung", 58.0, 38.0], ["hung", 62.4, 36.6],
    ["brazier", 45.8, 32.8], ["brazier", 45.8, 38.8], ["brazier", 64.8, 36.4], ["bones", 47.6, 36.0], ["bones", 63.0, 35.8], ["barrel", 46.0, 37.4], ["barrel", 63.4, 37.0], ["box", 48.2, 38.8, "shells"],
    ["burster", 63.4, 36.4, 180], ["warder", 56.0, 37.0, 180, "23"], ["crawler", 47.6, 38.0, 180, "a"], ["shooter", 64.4, 33.4, 180], ["moth", 56.0, 35.0, 180, "23"], ["crawler", 64.6, 37.6, 180, "3"],
    ["armor_big", 64.6, 32.8], ["medkit", 63.0, 32.8], ["grenades", 64.6, 34.4], ["cells", 60.0, 35.0], ["bullets", 56.0, 37.0], ["shells", 55.0, 33.0],
    ["barrel", 22.0, 46.0], ["barrel", 51.6, 45.0], ["barrel", 22.0, 58.6], ["barrel", 51.6, 58.0], ["brazier", 32.6, 48.6], ["brazier", 41.4, 48.6], ["brazier", 32.6, 55.4], ["brazier", 41.4, 55.4], ["ammo", 21.8, 52.0], ["ammo", 52.2, 52.0], ["bones", 30.0, 52.4], ["bones", 43.4, 52.0], ["bones", 36.4, 60.4],
    ["canister", 13.0, 24.4], ["canister", 14.0, 24.8], ["canister", 27.6, 11.6], ["canister", 27.8, 12.6], ["canister", 22.0, 24.6],
    ["canister", 31.6, 5.0], ["canister", 40.6, 8.0], ["canister", 41.2, 9.0], ["canister", 37.0, 24.4],
    ["canister", 46.6, 7.8], ["canister", 43.8, 22.6], ["canister", 56.6, 24.4], ["canister", 57.2, 23.4], ["canister", 59.4, 20.0],
    ["canister", 24.0, 46.0], ["canister", 49.6, 46.4], ["canister", 24.0, 57.4], ["canister", 49.6, 57.4], ["canister", 31.4, 43.0], ["canister", 42.6, 43.0],
    # the start
    ["medkit_small", 3.8, 15.6], ["shells", 7.8, 15.6], ["bullets", 3.8, 11.8], ["armor", 4.4, 8.0], ["medkit", 6.0, 7.8], ["cells", 7.6, 8.0],
    # the casting hall: they stand on every step
    ["hunter", 16.0, 7.0, 90], ["crawler", 14.6, 21.6, -90], ["crawler", 17.6, 22.6, -110, "23"], ["shooter", 26.0, 14.0, 180], ["caller", 40.0, 23.6, 180, "a"], ["crawler", 21.0, 12.0, 180],
    ["shooter", 22.0, 23.0, -150, "23"], ["brute", 37.0, 11.0, 180, "a"], ["shooter", 40.4, 16.6, 180, "a"], ["hunter", 31.0, 18.0, 180, "a"], ["hunter", 31.0, 7.0, 150, "3a"],
    ["crawler", 38.0, 22.0, 180, "a"], ["crawler", 40.0, 19.0, 180, "3a"], ["moth", 34.0, 15.0, 180, "a"], ["moth", 34.0, 19.0, 180, "23"], ["grenades", 40.6, 11.4],
    ["gun_shotgun", 13.4, 5.2], ["gun_burner", 22.6, 4.8], ["fuel", 24.0, 4.8], ["shells", 14.8, 5.0], ["medkit", 27.6, 4.8], ["bullets", 19.8, 24.8], ["shells", 30.0, 24.6], ["cells", 41.0, 4.8],
    ["medkit_small", 41.2, 24.6], ["medkit", 31.8, 10.6, "1"],
    ["armor_big", 13.4, 29.6], ["gun_launcher", 16.6, 28.2], ["shells", 15.0, 29.8], ["bullets", 16.6, 29.6], ["medkit", 14.6, 28.2],
    # the cooling chamber
    ["crawler", 46.0, 18.0, -120], ["crawler", 47.0, 22.8, -150, "12"], ["hunter", 52.0, 23.6, 180, "12"], ["shooter", 52.0, 5.4, 120], ["shooter", 59.4, 14.6, 180],
    ["moth", 49.0, 18.0, 180], ["moth", 54.4, 11.0, 180, "3a"], ["brute", 56.6, 8.6, 180, "3a"], ["crawler", 48.0, 8.6, 180, "2a"], ["grenades", 59.6, 6.6],
    ["key_red", 51.5, 14.9], ["gun_rifle", 59.6, 4.8], ["bullets", 57.0, 4.8], ["medkit", 59.6, 24.8], ["shells", 44.0, 24.8], ["medkit_small", 56.8, 20.8],
    ["cells", 50.0, 24.8], ["fuel", 45.6, 24.8], ["medkit", 43.8, 18.8],
    ["brute", 46.6, 28.4, -90], ["crawler", 47.6, 28.8, -90, "23"], ["hunter", 36.6, 1.9, 90], ["shooter", 37.8, 1.9, 90, "23"],
    ["hunter", 63.4, 10.8, 180], ["crawler", 64.4, 11.6, 180], ["shooter", 64.6, 10.0, 180, "3"],
    ["gun_lance", 53.6, 29.0], ["cells", 55.0, 29.4], ["cells", 56.4, 29.2], ["medkit", 56.6, 27.8],
    # the armoury: everything for what waits below
    ["hunter", 41.6, 33.0, 180], ["shooter", 42.6, 36.4, -160], ["crawler", 32.0, 36.6, -60, "23"], ["brute", 31.4, 33.4, 0, "3"],
    ["shells", 30.8, 36.8], ["shells", 32.2, 36.8], ["bullets", 33.8, 36.8], ["bullets", 39.8, 36.8], ["cells", 41.2, 36.8], ["cells", 42.8, 34.6], ["grenades", 35.6, 36.8], ["fuel", 38.2, 36.8], ["grenades", 37.0, 33.0],
    ["medkit", 42.8, 32.8], ["medkit", 30.8, 32.8], ["armor", 34.6, 32.8],
    ["double", 27.4, 34.8], ["armor_big", 26.0, 34.0], ["medkit", 26.0, 35.6], ["bullets", 27.4, 35.8], ["cells", 27.4, 33.8],
    # the warden and those it calls
    ["checkpoint", 44.6, 15.0, 0], ["checkpoint", 37.0, 42.4, 90],
    ["warden", 36.5, 58.6, -90],
    ["crawler", 17.6, 44.6, 0], ["crawler", 18.4, 45.6, 0], ["crawler", 55.6, 44.6, 180], ["crawler", 56.4, 45.6, 180, "23"], ["shooter", 17.0, 45.6, 0, "3"],
    ["hunter", 18.4, 58.6, 0], ["hunter", 55.4, 58.6, 180, "23"], ["crawler", 17.4, 59.6, 0, "23"], ["crawler", 56.4, 59.4, 180], ["shooter", 56.6, 58.2, 180, "3"],
    ["medkit", 24.9, 51.9], ["medkit", 48.9, 51.9], ["shells", 22.0, 42.0], ["shells", 51.8, 61.8], ["bullets", 51.8, 42.0], ["bullets", 22.0, 61.8],
    ["cells", 31.6, 61.8], ["cells", 42.4, 61.8], ["medkit", 51.8, 48.4, "12"], ["medkit", 22.0, 55.4, "1"], ["shells", 36.9, 47.6], ["grenades", 22.0, 48.4], ["grenades", 51.8, 55.4], ["bullets", 36.9, 56.6],
    ["medkit", 16.8, 44.2], ["medkit", 56.8, 60.6],
]

# The slag, the furnaces and the lamps under the ceilings are found by Lamps.
lights = [
    # the shambles
    *[{"at": [x, 2.5, z], "to": [x, -2.5, z + 0.1], "color": COLD, "power": 22, "reach": 10, "beam": [0.3, 4.6, 0.2, 2.2, 0.0], "swing": 0.5, "shadow": x == 51.6, **DOWN} for x, z in ((51.6, 34.6), (59.6, 36.4))],
    {"at": [47.0, 2.6, 35.0], "color": AMBER, "power": 7, "reach": 9, "fx": "flicker", "halo": 1.8},
    {"at": [63.6, 2.6, 35.6], "color": AMBER, "power": 7, "reach": 9, "halo": 1.8},
    {"at": [5.4, 5.6, 13.9], "color": COLD, "power": 9, "reach": 10, "fx": "flicker", "halo": 2.0},
    # the casting hall: lamps over the platform and the south, where no fire reaches
    *[{"at": [x, y, z], "to": [x, y - 5, z + 0.1], "color": AMBER, "power": 20, "reach": 10, "beam": [0.35, 2.9, 0.14, 4.4, 0.0], "extra": True, **DOWN} for x, y, z in ((20.4, 6.2, 14.6), (27.6, 6.2, 14.0), (18.6, 6.6, 22.6))],
    {"at": [14.0, 5.25, 4.4], "color": AMBER, "power": 6, "reach": 9, "halo": 1.0, "extra": True},
    {"at": [12.4, 5.25, 9.6], "color": AMBER, "power": 5, "reach": 8.5, "fx": "flicker", "halo": 1.0, "extra": True},
    # the fire of the cage falls into the armoury
    {"at": [37.0, -1.3, 37.6], "color": FIRE, "power": 9, "reach": 9.5, "fx": "fire", "extra": True},
    # the warden's hall: the slag lights it from below, the corners burn, over it two cold lamps
    {"at": [37.0, -5.2, 52.0], "color": "ff4a0a", "power": 24, "reach": 17, "fx": "fire", "shadow": True},
    {"at": [35.2, -6.0, 52.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"},
    {"at": [38.8, -6.0, 52.0], "color": "ff5a10", "power": 4, "reach": 6, "fx": "fire"},
    *[{"at": [x, 1.4, z], "color": "ff7a22", "power": 11, "reach": 15, "halo": 2.4} for x, z in ((25, 44), (49, 44), (25, 60), (49, 60))],
    {"at": [37.0, 1.4, 47.0], "color": COLD, "power": 11, "reach": 13, "halo": 2.6, "shadow": True},
    {"at": [37.0, 1.4, 58.0], "color": COLD, "power": 11, "reach": 13, "halo": 2.6, "shadow": True},
]
props = [
    # the shambles
    stain(POOL, 47.4, -2.5, 33.4, 2.0), *trail((45.4, 35.0), (47.2, 33.8), y=-2.5), stain(POOL, 62.6, -2.5, 36.8, 1.8), stain(HAND, 45.0, -1.1, 36.6, 0.62, out=[1, 0, 0], turn=0),
    *[{"what": "shade", "at": [x, 2.8, z], "rod": 0.65, "color": COLD, "swing": 0.5} for x, z in ((51.6, 34.6), (59.6, 36.4))],
    *[{"what": "chain", "at": [x, 3.45, z], "long": n, "hook": True} for x, z, n in ((48.6, 34.0, 2.4), (53.0, 37.6, 3.0), (57.4, 34.8, 2.0), (60.8, 38.4, 2.8), (50.2, 32.8, 1.8), (55.6, 38.6, 2.2), (62.6, 35.6, 1.6))],
    {"what": "steam", "at": [49.2, -2.6, 38.6], "way": [0.6, 1.0, -0.2], "on": 1.5, "off": 3.0, "power": 3.4}, cable([45.1, 2.9, 37.0], [55.0, 3.4, 34.0], 1.0), cable([55.4, 3.4, 34.0], [65.9, 2.8, 37.0], 1.1),
    # the way in
    stain(POOL, 5.0, 3, 12.6, 1.6), *trail((5.4, 12.8), (8.6, 13.9), y=3), stain(HAND, 9.0, 4.35, 12.4, 0.62, out=[-1, 0, 0], turn=0),
    # the casting hall
    {"what": "bulb", "at": [14.0, 5.3, 4.0], "out": [0, 0, 1], "color": AMBER, "in": [14.0, 4.5]},
    {"what": "bulb", "at": [12.0, 5.3, 9.6], "out": [1, 0, 0], "color": AMBER + "~flicker", "in": [12.5, 9.6]},
    *[{"what": "shade", "at": [x, y, z], "rod": round(8.95 - y, 2), "color": AMBER} for x, y, z in ((20.4, 6.5, 14.6), (27.6, 6.5, 14.0), (18.6, 6.9, 22.6))],
    cable([12.1, 7.6, 8.0], [23.0, 8.8, 11.0], 1.3), cable([25.0, 8.8, 18.5], [36.0, 8.8, 14.0], 1.5), cable([36.0, 8.8, 14.6], [41.9, 7.6, 18.0], 0.9),
    *torn([30.4, 8.8, 15.6], [30.6, 4.6, 15.9]),
    {"what": "steam", "at": [32.95, -0.15, 12.5], "way": [0.6, 1.0, 0.0], "on": 2.0, "off": 3.0, "power": 3.4},
    {"what": "steam", "at": [36.05, -0.15, 18.5], "way": [-0.6, 1.0, 0.0], "on": 1.5, "off": 4.0, "power": 3.4},
    stain(POOL, 15.0, 3, 14.6, 1.7), *trail((14.6, 14.4), (12.6, 13.8), y=3), stain(SPLAT2, 21.4, 1.5, 12.6, 1.1), stain(SOOT, 31.6, 0, 10.8, 2.2),
    stain(POOL, 38.4, 0, 18.4, 1.6), stain(SPLAT, 40.2, 0, 11.4, 1.1), stain(SOOT, 37.6, 0, 23.4, 2.0),
    # the cooling chamber
    {"what": "steam", "at": [47.95, -0.15, 15.0], "way": [0.6, 1.0, 0.0], "on": 1.8, "off": 3.2, "power": 3.2},
    {"what": "steam", "at": [52.0, -0.15, 20.05], "way": [0.0, 1.0, -0.6], "on": 1.3, "off": 3.8, "power": 3.2},
    stain(POOL, 45.6, 0, 23.0, 1.7), *trail((46.2, 22.6), (49.0, 21.4)), cable([43.1, 6.4, 10.0], [52.0, 7.9, 9.0], 1.2),
    # the armoury
    stain(POOL, 34.6, -2.5, 34.4, 1.7), *trail((35.0, 34.8), (36.8, 37.2), y=-2.5), stain(STEPS, 38.4, -2.5, 36.0, 0.75, turn=140), cable([30.1, 0.6, 33.0], [41.0, 0.95, 34.0], 0.8),
    # the warden's hall: many came here, nobody left
    *trail((36.9, 42.4), (36.2, 45.6), (34.4, 48.2), y=-6.5), stain(POOL, 33.6, -6.5, 48.8, 1.8), stain(POOL, 41.4, -6.5, 47.2, 1.6), stain(SPLAT3, 30.6, -6.5, 53.0, 1.4),
    stain(SOOT, 40.6, -6.5, 56.4, 2.6), stain(SOOT, 32.4, -6.5, 57.2, 2.2), stain(SOOT, 44.6, -6.5, 50.6, 2.0), stain(POOL, 36.4, -6.5, 60.4, 1.9),
    *trail((36.6, 59.8), (39.0, 57.0), y=-6.5), cable([21.1, -0.4, 47.0], [29.0, 1.8, 46.5], 1.0), cable([45.0, 1.8, 57.0], [52.9, -0.6, 54.0], 1.1),
]

# the rooms that were there before: what belongs into them
things += [
    ["locker", 3.5, 12.2, "bullets"], ["locker", 3.5, 15.0], ["cart", 13.4, 5.0, 0], ["pallet", 12.6, 22.8, 90], ["cart", 24.8, 5.0, 0], ["generator", 40.6, 5.4, 0],
    ["pallet", 44.8, 25.2, 0], ["generator", 50.0, 25.2, 0], ["pallet", 31.2, 36.4, 0], ["locker", 38.4, 32.4, "shells"], ["locker", 39.4, 32.4],
]

# the rolling mill west of the halls: down past the ingots, over the slag, and up again to the middle floor
legend.update({
    "α": {"floor": 3, "ceil": 7, "light": [0.85, 0.62, 0.48], "wall": "wall_girder", "floor_tex": "floor_iron", "riser": "riser"},
    "β": {"stairs": {"dir": "z-", "from": 1.5, "to": 3}, "ceil": 7, "light": [0.9, 0.62, 0.45], "wall": "wall_girder", "riser": "riser"},
    "γ": {"floor": 1.5, "ceil": 7, "light": [0.9, 0.6, 0.42], "wall": "wall_basalt", "floor_tex": "floor_iron", "riser": "wall_hazard"},
    "δ": {"floor": 1.0, "ceil": 7, "light": [1.5, 0.7, 0.3], "fx": "pulse", "wall": "wall_basalt", "floor_tex": "slag", "hurt": 18, "riser": "wall_basalt"},
    "ε": {"floor": 1.5, "ceil": 4.3, "light": [0.8, 0.6, 0.5], "wall": "wall_girder", "floor_tex": "floor_grate"},
    "ζ": {"floor": 1.5, "door": {"to": 4.1, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "η": {"floor": 1.5, "door": {"to": 4.0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal", "header": "wall_basalt", "floor_tex": "floor_slab"},
    "θ": {"floor": 1.5, "ceil": 4.1, "light": [0.75, 1.15, 0.9], "wall": "wall_metal", "floor_tex": "floor_lift"},
})
rect("d", 11, 21, 11, 22)
rect("k", 10, 21, 10, 22)
rect("α", 3, 20, 9, 30)
rect("β", 3, 31, 9, 33)
rect("γ", 3, 34, 22, 39)
rect("δ", 12, 34, 13, 39)
rect("γ", 12, 37, 13, 38)
rect("F", 7, 37, 8, 38)
rect("F", 17, 36, 18, 37)
rect("ε", 20, 27, 21, 33)
rect("ζ", 20, 26, 21, 26)
rect("η", 5, 40, 6, 40)
rect("θ", 4, 41, 9, 44)
things += [
    ["checkpoint", 20.9, 32.6, -90],
    ["pallet", 3.55, 20.55, 0], ["pallet", 3.6, 21.6, 90], ["pallet", 8.6, 26.4, 90], ["pallet", 8.4, 28.0, 0], ["cart", 5.6, 25.2, 90], ["barrel", 3.6, 27.6], ["barrel", 4.3, 28.2], ["hung", 7.0, 23.6], ["locker", 7.4, 20.4, "shells"], ["locker", 8.4, 20.4, "armor"], ["med", 3.4, 29.8],
    ["cart", 10.2, 35.2, 0], ["cart", 15.8, 39.4, 0], ["generator", 4.0, 39.4, 0], ["generator", 21.8, 38.6, 90], ["brazier", 10.6, 39.5], ["brazier", 15.2, 34.8], ["hung", 10.4, 38.8], ["hung", 19.8, 38.4], ["ammo", 22.4, 35.4], ["bones", 9.8, 36.8], ["bones", 16.0, 38.4], ["bones", 6.0, 24.0],
    ["crawler", 6.4, 27.6, -90], ["crawler", 7.8, 24.6, -90, "23"], ["shooter", 5.6, 29.4, -90, "23"], ["hunter", 5.2, 35.6, -90], ["shooter", 16.0, 36.0, 180], ["shooter", 19.4, 39.2, 180, "23"], ["brute", 19.6, 35.4, 180, "23"], ["moth", 15.2, 39.2, 180], ["burster", 9.6, 38.8, 180, "23"], ["hunter", 20.9, 29.6, 90], ["warder", 21.4, 37.4, 180, "3"],
    ["medkit", 3.8, 38.6], ["medkit", 9.2, 30.4], ["shells", 3.8, 36.6], ["bullets", 14.4, 38.4], ["cells", 22.4, 36.6], ["medkit", 18.4, 39.6], ["grenades", 8.4, 39.6],
    ["armor_big", 7.8, 43.6], ["cells", 5.0, 43.8], ["grenades", 8.8, 41.8], ["fuel", 4.6, 42.2],
]
lights += [
    {"at": [6.4, 6.2, 25.0], "color": "a08cff", "power": 8, "reach": 11, "halo": 2.2}, {"at": [5.6, 6.2, 37.0], "color": "ff8f30", "power": 9, "reach": 11, "fx": "fire", "halo": 2.4},
    {"at": [13.0, 2.6, 35.6], "color": "ff4a10", "power": 8, "reach": 9, "fx": "pulse"}, {"at": [13.0, 2.6, 39.2], "color": "ff4a10", "power": 8, "reach": 9, "fx": "pulse"}, {"at": [19.4, 6.2, 38.4], "color": "a08cff", "power": 9, "reach": 11, "shadow": True, "halo": 2.4},
]
props += [stain(5, 9.6, 1.5, 36.4, 1.6), stain(5, 15.8, 1.5, 38.6, 1.8), *trail((6.0, 24.2), (6.4, 27.0), (5.8, 30.4), y=3), stain(3, 19.4, 1.5, 38.8, 1.2), cable([3.1, 6.2, 24.0], [9.9, 5.8, 27.0], 1.0), cable([14.0, 6.9, 36.0], [22.9, 6.2, 39.0], 1.2)]

m.save("forge", "Сектор Ноль: ядро", "forge", [4.2, 13.9, 0], legend, things, lights=lights, props=props, par=500,
       after=["Ядро погасло, но под ним бьётся сердце.", "Клеть идёт глубже: там кто-то молится."])
