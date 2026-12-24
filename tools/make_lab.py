"""Builds data/levels/lab.json, the laboratories of Sector Zero: python tools/make_lab.py

A ring of rooms round the cryo hall. The red card lies on an island in the
coolant; the bridge to it is raised from the balcony behind the blue door.
"""
from level_kit import AMBER, DRAG, HAND, POOL, SPLAT, SPLAT2, SPLAT3, STEPS, Map, alarm, cable, stain, torn, trail

m = Map(76, 74)
rect = m.rect

COLD = [0.82, 0.94, 1.0]
COLD_LAMP = "8fc8ff"
legend = {
    "#": {"solid": True},
    "C": {"solid": True, "wall": "wall_cryo"},
    "K": {"solid": True, "wall": "wall_rack"},
    "P": {"solid": True, "wall": "wall_lab_dark"},
    # the way in
    "a": {"floor": 0, "ceil": 3.2, "light": COLD, "wall": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "b": {"floor": 0, "ceil": 3, "light": [0.74, 0.86, 0.92], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "B": {"floor": 0, "ceil": 3, "light": [1.0, 1.12, 1.2], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "w": {"floor": 1.0, "ceil": 2.3, "light": COLD, "wall": "wall_lab_dark", "riser": "wall_lab", "header": "wall_lab", "floor_tex": "floor_lift",
          "ceil_tex": "ceil_lab"},  # a window without glass
    # the cryo hall
    "h": {"floor": 0, "ceil": 7, "light": [0.62, 0.76, 0.86], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "l": {"floor": 0, "ceil": 7, "light": [0.95, 1.12, 1.22], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "p": {"floor": -1.8, "ceil": 7, "light": [0.5, 0.98, 1.15], "fx": "pulse", "wall": "wall_lab_dark", "riser": "wall_lab_dark",
          "floor_tex": "coolant", "ceil_tex": "ceil_lab", "hurt": 10},
    "i": {"floor": 0, "ceil": 7, "light": [1.15, 1.1, 1.1], "wall": "wall_lab", "riser": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    "=": {"floor": -2.1, "ceil": 7, "lift": {"to": 0, "speed": 1.5, "wait": 1e9, "trap": "bridge"}, "light": [0.8, 1.1, 1.2],
          "wall": "wall_lab", "riser": "lift_side", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "s": {"stairs": {"dir": "x-", "from": -1.8, "to": 0}, "ceil": 7, "light": [0.6, 1.0, 1.1], "riser": "riser", "ceil_tex": "ceil_lab"},
    "t": {"stairs": {"dir": "x+", "from": -1.8, "to": 0}, "ceil": 7, "light": [0.6, 1.0, 1.1], "riser": "riser", "ceil_tex": "ceil_lab"},
    "f": {"floor": 0.9, "ceil": 7, "light": COLD, "riser": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    # behind the blue door: machines, stairs, the balcony with the switch
    "U": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "blue"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_blue", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "k": {"floor": 0, "ceil": 2.8, "light": [0.5, 0.62, 0.66], "fx": "flicker", "wall": "wall_pipes", "floor_tex": "floor_grate"},
    "v": {"floor": 0, "ceil": 4.4, "light": [0.6, 0.92, 0.82], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "V": {"floor": 0, "ceil": 4.4, "light": [0.8, 1.1, 1.0], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab_lamp"},
    "S": {"stairs": {"dir": "x+", "from": 0, "to": 3}, "ceil": 7, "light": 0.85, "wall": "wall_lab_dark", "riser": "riser", "ceil_tex": "ceil_lab"},
    "G": {"floor": 3, "ceil": 7, "light": [0.7, 0.82, 0.9], "wall": "wall_lab_dark", "riser": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_grate",
          "ceil_tex": "ceil_lab"},
    "g": {"floor": 3, "ceil": 7, "light": [1.0, 1.14, 1.2], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab_lamp"},
    "n": {"floor": 3, "ceil": 5, "light": 1.2, "wall": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_lift"},
    "X": {"solid": True, "wall": "wall_switch", "switch": {"id": "bridge", "say": "МОСТ ПОДНЯТ"}},
    # the laboratories
    "c": {"floor": 0, "ceil": 3, "light": [0.86, 1.0, 1.06], "fx": "flicker", "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "1": {"floor": 0, "ceil": 3.6, "light": [0.95, 0.9, 0.8], "fx": "flicker", "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "4": {"floor": 0.9, "ceil": 3.6, "light": [1.1, 1.05, 0.95], "riser": "wall_metal", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    "2": {"floor": 0, "ceil": 4, "light": [0.58, 1.0, 1.2], "fx": "pulse", "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "3": {"floor": 0, "ceil": 4.6, "light": [1.0, 0.6, 0.55], "fx": "pulse", "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "5": {"floor": 0.5, "ceil": 4.6, "light": [0.9, 1.0, 1.3], "riser": "wall_hazard", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab_lamp"},
    # the last hall: the switch is at one end, the lift it opens at the other
    "R": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 4, "key": "red"}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door_red", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "y": {"floor": 0, "ceil": 6.5, "light": [0.66, 0.72, 0.84], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "Y": {"floor": 0, "ceil": 6.5, "light": [1.0, 1.08, 1.2], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp"},
    "q": {"floor": -0.5, "ceil": 6.5, "light": [0.5, 0.98, 1.15], "fx": "pulse", "wall": "wall_lab_dark", "riser": "wall_lab_dark", "floor_tex": "coolant",
          "ceil_tex": "ceil_lab", "hurt": 10},
    "j": {"floor": 0, "ceil": 6.5, "light": [0.75, 0.95, 1.05], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "z": {"floor": 1.5, "ceil": 6.5, "light": [0.85, 0.92, 1.05], "wall": "wall_lab_dark", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "u": {"stairs": {"dir": "z-", "from": 0, "to": 1.5}, "ceil": 6.5, "light": [0.8, 0.88, 1.0], "riser": "riser", "ceil_tex": "ceil_lab"},
    "N": {"floor": 1.5, "ceil": 3.5, "light": 1.2, "wall": "wall_hazard", "header": "wall_lab_dark", "floor_tex": "floor_lift"},
    "L": {"solid": True, "wall": "wall_switch", "switch": {"id": "lift", "say": "КЛЕТЬ ОТКРЫТА НА ТОМ КОНЦЕ"}},
    "e": {"floor": 0, "ceil": 3.4, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_lab_dark", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "key_blue"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_grate"},
    "{": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "bridge"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab", "floor_tex": "floor_grate"},
    "]": {"floor": 0, "door": {"to": 2.6, "speed": 3.2, "wait": 1e9, "trap": "lift"}, "light": 0.6, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_grate"},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.7, 0.3, 0.26], "wall": "wall_pipes", "floor_tex": "floor_grate"},
    # the gallery of specimens
    "d": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"},
    "J": {"floor": 0, "ceil": 5, "light": [0.4, 0.8, 0.55], "wall": "wall_lab_dark", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab"},
    "6": {"floor": 0.75, "ceil": 5, "light": [0.6, 1.0, 0.75], "riser": "wall_lab_dark", "floor_tex": "floor_lift", "ceil_tex": "ceil_lab"},
    "7": {"floor": 1.5, "ceil": 5, "light": [0.6, 1.0, 0.75], "wall": "wall_tech", "riser": "wall_hazard", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    # secrets
    "!": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab", "floor_tex": "floor_slab"},
    "?": {"floor": 0, "door": {"to": 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_slab"},
    "&": {"floor": 1.5, "door": {"to": 4.0, "speed": 2.5, "wait": 1e9, "secret": True}, "light": 0.8, "wall": "wall_metal",
          "header": "wall_lab_dark", "floor_tex": "floor_slab"},
    "o": {"floor": 0, "ceil": 2.7, "light": [1.1, 1.0, 0.7], "wall": "wall_metal", "floor_tex": "floor_lift"},
    "O": {"floor": 1.5, "ceil": 4.2, "light": [1.1, 1.0, 0.7], "wall": "wall_metal", "floor_tex": "floor_lift"},
}

rect("a", 2, 26, 6, 31)
rect("D", 7, 28, 7, 29)
rect("b", 8, 27, 17, 30)
rect("B", 11, 28, 12, 29)
rect("w", 17, 27, 17, 27)
rect("w", 17, 30, 17, 30)
# the cryo hall
rect("h", 18, 20, 45, 41)
for x, z in ((21, 28), (41, 28), (31, 21), (31, 39)):
    rect("l", x, z, x + 1, z + 1)
rect("p", 25, 24, 38, 37)  # wider than one can jump
rect("i", 30, 29, 33, 32)
rect("=", 31, 33, 32, 37)
rect("s", 25, 25, 28, 25)
rect("t", 35, 36, 38, 36)
for x, z in ((21, 23), (21, 37), (41, 23), (41, 37)):
    rect("C", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((26, 22, 28, 22), (35, 22, 37, 22), (20, 32, 20, 34), (43, 31, 43, 33), (27, 39, 29, 39)):
    rect("f", x0, z0, x1, z1)
# machines and the balcony
rect("U", 17, 21, 17, 22)
rect("k", 9, 21, 16, 22)
rect("k", 9, 20, 10, 20)
rect("v", 4, 7, 15, 19)
for x, z in ((9, 9), (9, 15)):
    rect("V", x, z, x + 1, z + 1)
for x, z0, z1 in ((6, 9, 12), (12, 9, 12), (6, 15, 17), (12, 15, 16)):
    rect("K", x, z0, x + 1, z1)
rect("S", 16, 15, 21, 17)
rect("G", 22, 14, 41, 19)
rect("g", 26, 16, 27, 17)
rect("g", 36, 16, 37, 17)
rect("n", 31, 13, 31, 13)
rect("X", 31, 12, 31, 12)
# the laboratories
rect("D", 24, 42, 25, 42)
rect("c", 14, 43, 49, 45)
rect("1", 14, 47, 23, 56)
rect("2", 26, 47, 36, 56)
rect("2", 24, 53, 25, 54)
rect("3", 39, 47, 49, 56)
for x in (18, 30, 44):
    rect("D", x, 46, x + 1, 46)
for x in (21, 27, 34, 40, 47):
    rect("w", x, 46, x + 1, 46)
rect("w", 37, 50, 38, 51)
rect("4", 17, 50, 18, 53)
rect("4", 21, 49, 21, 51)
for x in (28, 31, 34):
    rect("C", x, 49, x, 53)
for x, z in ((41, 49), (47, 49), (41, 54), (47, 54)):
    rect("C", x, z, x, z)
rect("5", 43, 51, 45, 53)
# the last hall
rect("R", 46, 30, 46, 31)
rect("k", 47, 30, 51, 31)
rect("y", 52, 18, 65, 46)
for x, z in ((54, 29), (62, 29), (57, 40), (58, 21)):
    rect("Y", x, z, x + 1, z + 1)
rect("z", 52, 14, 65, 17)
rect("u", 57, 18, 60, 20)
rect("q", 52, 24, 65, 26)
rect("j", 54, 24, 55, 26)
rect("j", 62, 24, 63, 26)
rect("q", 52, 35, 65, 37)
rect("j", 58, 35, 59, 37)
for x, z in ((57, 29), (60, 32), (54, 41), (62, 42)):
    rect("C", x, z, x + 1, z + 1)
rect("N", 58, 13, 58, 13)
rect("L", 58, 12, 58, 12)
rect("]", 58, 47, 59, 47)
rect("a", 56, 48, 61, 51)
rect("e", 58, 49, 59, 50)
# closets
rect("[", 50, 51, 50, 52)
rect("m", 51, 50, 54, 53)
rect("[", 13, 43, 13, 44)
rect("m", 10, 43, 12, 45)
rect("{", 17, 34, 17, 35)
rect("m", 13, 33, 16, 36)
rect("{", 46, 24, 46, 25)
rect("m", 47, 23, 50, 26)
rect("]", 66, 20, 66, 21)
rect("m", 67, 19, 69, 22)
rect("]", 66, 40, 66, 41)
rect("m", 67, 39, 69, 42)
rect("]", 51, 39, 51, 40)
rect("m", 48, 38, 50, 41)
# the gallery of specimens
rect("d", 13, 51, 13, 52)
rect("J", 1, 47, 12, 60)
rect("6", 8, 56, 9, 57)
rect("7", 1, 58, 6, 60)
# secrets: by the corridor, behind the machines, under the cryo store, by the last switch
rect("!", 11, 26, 12, 26)
rect("o", 9, 24, 14, 25)
rect("?", 3, 13, 3, 14)
rect("o", 1, 12, 2, 16)
rect("?", 30, 57, 31, 57)
rect("o", 28, 58, 33, 60)
rect("&", 51, 15, 51, 16)
rect("O", 47, 14, 50, 17)

# a monster has a direction; "23" at the end: only on the second and third skill; "a": an ambush, noise does not wake it
things = [
    ["terminal", 9.5, 27.5, "lab1"], ["terminal", 35.5, 41.5, "lab2"],
    # what breaks
    ["console", 13.5, 34.5], ["console", 41.5, 16.5], ["console", 60.5, 14.5], ["console", 12.5, 49.5], ["console", 11.5, 11.5], ["console", 3.5, 31.5], ["bottle", 56.5, 49.5], ["bottle", 4.5, 47.5], ["bottle", 14.5, 27.5],
    ["part", 10.4, 24.9], ["part", 32.2, 59.3],  # in two of the secrets
    ["med", 2.8, 28.4], ["box", 6.4, 31.4, "shells"], ["bones", 3.6, 30.0],
    ["tank", 19.0, 25.0], ["tank", 19.0, 36.4], ["tank", 45.0, 28.0], ["tank", 45.0, 34.4], ["barrel", 24.0, 22.4], ["barrel", 39.6, 38.8], ["box", 44.8, 40.6, "cells"], ["ammo", 19.0, 38.6],
    ["box", 5.0, 9.4, "bullets"], ["barrel", 10.8, 18.2], ["hung", 10.6, 13.6], ["tank", 23.0, 14.8], ["tank", 40.8, 17.4],
    ["med", 49.6, 45.6], ["box", 14.8, 45.4, "shells"], ["tank", 16.0, 47.8], ["bones", 19.6, 54.4], ["hung", 45.0, 48.4], ["tank", 39.8, 50.0], ["tank", 49.2, 50.0],
    ["tank", 3.2, 48.4], ["tank", 6.0, 48.4], ["tank", 8.8, 48.4], ["tank", 3.2, 54.6], ["tank", 6.0, 54.6], ["tank", 8.8, 54.6],
    ["tank", 2.0, 51.4], ["post", 11.8, 47.8], ["ammo", 11.9, 54.4], ["bones", 7.6, 52.4], ["bones", 4.4, 57.0], ["hung", 6.6, 50.8], ["barrel", 11.8, 59.6],
    ["burster", 4.4, 51.6, 0, "a"], ["crawler", 10.6, 58.6, -90, "a"], ["crawler", 2.4, 56.4, 0, "23a"], ["shooter", 4.4, 59.2, -45], ["hunter", 11.0, 48.6, 90, "3a"],
    ["armor", 1.8, 59.6], ["medkit", 3.0, 59.8], ["grenades", 5.6, 59.6], ["cells", 8.9, 56.9], ["shells", 1.8, 47.8],
    ["box", 60.6, 51.4], ["tank", 52.8, 45.8], ["tank", 65.2, 31.4], ["barrel", 57.0, 34.0], ["barrel", 61.6, 28.2], ["ammo", 52.8, 41.6], ["med", 65.4, 40.0], ["hung", 56.0, 28.4], ["hung", 61.6, 43.6],
    ["canister", 16.3, 27.6], ["canister", 19.0, 21.0], ["canister", 44.6, 21.0], ["canister", 44.6, 22.0], ["canister", 23.6, 40.6],
    ["canister", 5.0, 8.0], ["canister", 14.4, 12.6], ["canister", 33.0, 18.4], ["canister", 34.0, 18.6], ["canister", 48.6, 43.6],
    ["canister", 15.0, 47.8], ["canister", 35.6, 55.6], ["canister", 36.0, 47.8], ["canister", 48.6, 55.4],
    ["canister", 64.4, 22.8], ["canister", 53.0, 33.0], ["canister", 53.0, 34.0], ["canister", 64.4, 38.8], ["canister", 56.0, 45.4],
    # the way in
    ["shells", 2.8, 30.6], ["bullets", 2.8, 26.8], ["crawler", 15.4, 28.6, 180], ["crawler", 14.0, 29.8, 180, "23"],
    ["armor", 10.0, 24.9], ["cells", 11.6, 24.9], ["medkit", 13.4, 24.9],
    # the cryo hall: the one with the card is seen first
    ["key_red", 32.6, 31.0], ["shooter", 31.2, 30.6, 180], ["crawler", 24.0, 35.0, -150], ["hunter", 40.0, 22.0, 150],
    ["crawler", 34.0, 23.6, 160, "23"], ["shooter", 43.0, 36.0, 180], ["crawler", 38.0, 39.6, 180], ["moth", 36.6, 27.0, 180], ["moth", 27.0, 34.6, 180, "23"], ["hunter", 33.0, 40.4, 180, "3"],
    ["medkit_small", 19.0, 40.4], ["shells", 44.4, 29.0], ["medkit", 23.0, 20.8], ["armor", 20.2, 40.4], ["bullets", 39.6, 40.4],
    # the laboratories
    ["crawler", 31.0, 44.4, 180], ["hunter", 47.0, 44.4, 180], ["crawler", 35.0, 43.6, 180, "3"],
    ["crawler", 20.0, 52.0, -90], ["crawler", 22.4, 54.6, 180], ["shooter", 16.0, 54.6, -60, "23"], ["gun_shotgun", 15.6, 49.4], ["shells", 22.8, 48.0],
    ["medkit", 15.0, 55.8], ["bullets", 19.8, 55.4],
    ["hunter", 29.6, 55.2, -90, "a"], ["stalker", 31.0, 55.4, -90], ["crawler", 32.6, 48.6, 90, "23a"], ["shooter", 35.6, 53.0, -120], ["crawler", 27.0, 48.4, 90],
    ["cells", 36.0, 55.0], ["shells", 26.6, 55.8],
    ["shooter", 47.8, 52.0, -160], ["hunter", 40.4, 55.2, -60, "23"], ["key_blue", 44.5, 52.5], ["medkit_small", 49.0, 47.8], ["bullets", 39.8, 47.6],
    ["hunter", 52.5, 51.5, 180], ["crawler", 53.4, 52.6, 180], ["shooter", 53.4, 50.8, 180, "3"], ["crawler", 11.6, 44.0, 0], ["crawler", 11.0, 44.8, 0, "23"],
    # machines
    ["hunter", 8.8, 14.0, 90, "a"], ["crawler", 5.0, 13.0, 0, "23a"], ["shooter", 14.6, 8.4, 110], ["crawler", 10.6, 12.4, 90], ["gun_rifle", 4.8, 18.4],
    ["bullets", 9.8, 7.8], ["medkit", 4.8, 7.8], ["brute", 24.0, 16.0, 180], ["shooter", 35.0, 17.4, 90], ["shooter", 40.0, 16.0, 180, "23"],
    ["crawler", 30.0, 15.4, 180], ["shells", 41.0, 14.8], ["cells", 22.8, 18.6], ["medkit_small", 41.2, 18.6],
    ["gun_lance", 1.8, 12.8], ["cells", 2.0, 14.2], ["medkit", 1.8, 15.6],
    # company for the one who comes back over the bridge
    ["brute", 15.0, 34.6, 0], ["crawler", 14.2, 35.4, 0, "23"], ["hunter", 48.4, 24.4, 180], ["crawler", 49.4, 25.4, 180], ["shooter", 49.6, 23.8, 180, "3"],
    # under the cryo store
    ["armor", 29.0, 59.6], ["medkit", 30.6, 59.8], ["shells", 32.0, 59.6], ["bullets", 33.0, 59.6],
    # the last hall
    ["checkpoint", 53.0, 31.0, 0], ["gun_launcher", 53.2, 21.4], ["gun_burner", 55.0, 21.4], ["fuel", 63.4, 21.4], ["fuel", 63.2, 45.6], ["grenades", 64.8, 21.4], ["grenades", 64.6, 45.6], ["moth", 60.0, 36.4, -90], ["moth", 63.4, 25.2, 180, "23"], ["moth", 55.0, 36.4, -90, "3"],
    ["shooter", 54.6, 16.0, 90], ["shooter", 63.6, 16.0, 90, "23"], ["hunter", 63.0, 33.4, 180], ["crawler", 56.0, 32.6, 180],
    ["brute", 59.0, 22.4, 90], ["shooter", 64.0, 44.4, -120], ["hunter", 55.0, 45.0, -60, "3"],
    ["medkit", 52.8, 28.0], ["shells", 64.8, 30.4], ["bullets", 52.8, 32.0], ["cells", 64.8, 18.8], ["armor", 64.6, 14.8], ["medkit", 53.0, 18.8],
    ["medkit_small", 64.8, 34.2, "12"], ["shells", 53.0, 44.8],
    ["hunter", 68.4, 20.6, 180], ["crawler", 67.8, 21.6, 180, "23"], ["hunter", 68.4, 40.6, 180, "23"], ["shooter", 68.6, 41.8, 180], ["brute", 49.4, 39.6, 0],
    ["crawler", 48.8, 40.6, 0, "3"],
    ["medkit", 48.0, 14.8], ["grenades", 48.8, 15.8], ["armor_big", 48.0, 16.2], ["cells", 49.4, 14.8], ["bullets", 49.4, 16.8],
    ["medkit_small", 56.6, 51.4], ["medkit_small", 61.2, 51.4],
]

# what the lamps of the map do not do
warning, beacon = alarm([50.0, 2.35, 43.5], [-1, 0, 0])
lights = [
    warning,
    # the gallery of specimens: the glass lights it, one lamp is failing
    {"at": [10.6, 4.4, 51.6], "color": COLD_LAMP, "power": 7, "reach": 9, "fx": "flicker", "halo": 1.8},
    {"at": [3.4, 4.2, 57.6], "color": "30ff70", "power": 6, "reach": 9, "fx": "pulse", "halo": 1.6},
    {"at": [6.0, 3.6, 51.4], "color": "30ff70", "power": 6, "reach": 9, "fx": "pulse"},
    # over the red card: warm, the only place in the hall that is
    {"at": [32.0, 5.6, 31.0], "to": [32.0, 0, 31.1], "cone": 40, "color": AMBER, "power": 26, "reach": 9, "shadow": True, "halo": 2.2,
     "beam": [0.35, 2.4, 0.16, 5.4, 0.0], "extra": True},
]
props = [
    beacon,
    stain(POOL, 7.4, 0, 52.2, 1.7), *trail((8.0, 52.0), (12.6, 51.8)), stain(SPLAT2, 5.4, 0, 51.0, 1.1), stain(HAND, 13.0, 1.35, 49.6, 0.62, out=[-1, 0, 0], turn=0),
    *torn([8.6, 4.95, 50.6], [8.8, 2.6, 50.8]), cable([1.1, 4.4, 50.0], [8.0, 4.9, 55.0], 1.0),
    {"what": "shade", "at": [32.0, 5.8, 31.0], "rod": 0.9, "color": AMBER},
    # the way in: somebody got out here and did not get far
    stain(POOL, 4.4, 0, 27.2, 1.6), *trail((4.6, 27.4), (6.8, 28.8)), stain(SPLAT2, 5.2, 0, 29.6, 0.9),
    *torn([5.4, 3.15, 26.5], [5.6, 1.95, 26.3]), cable([2.1, 3.0, 26.4], [5.3, 3.15, 26.6], 0.35),
    *trail((8.6, 29.0), (12.0, 29.4), (16.4, 28.6)), stain(HAND, 11.6, 1.35, 27.0, 0.62, out=[0, 0, 1], turn=0),
    stain(STEPS, 10.2, 0, 28.2, 0.75, turn=90), stain(STEPS, 11.6, 0, 28.3, 0.75, turn=90), stain(STEPS, 13.0, 0, 28.1, 0.75, turn=90),
    # the cryo hall
    stain(POOL, 21.2, 0, 26.4, 1.8), stain(SPLAT, 22.4, 0, 27.6, 1.0), stain(POOL, 40.8, 0, 26.8, 1.6), stain(SPLAT3, 34.6, 0, 40.2, 1.2),
    *trail((24.6, 22.6), (27.6, 22.2), (30.4, 22.9)), stain(POOL, 31.2, 0, 23.0, 1.5),
    cable([18.1, 6.2, 24.0], [28.0, 6.9, 22.4], 1.1), cable([36.0, 6.9, 39.0], [45.9, 6.0, 36.0], 1.2), cable([18.1, 6.0, 37.0], [24.0, 6.9, 40.8], 0.8),
    {"what": "steam", "at": [25.15, -0.9, 29.5], "way": [1.0, 0.5, 0.0], "on": 1.8, "off": 3.4, "power": 3.0},
    {"what": "steam", "at": [38.85, -0.9, 34.0], "way": [-1.0, 0.5, 0.1], "on": 1.4, "off": 4.2, "power": 3.0},
    # the laboratories
    *trail((19.0, 43.6), (23.0, 43.2), (27.4, 43.8)), stain(POOL, 28.0, 0, 43.7, 1.5), stain(HAND, 26.0, 1.3, 42.0, 0.62, out=[0, 0, 1], turn=0),
    *torn([33.6, 2.95, 42.4], [33.8, 1.95, 42.2]), stain(SPLAT, 37.5, 1.2, 45.0, 1.0, out=[0, 0, -1]),
    stain(POOL, 18.6, 0, 50.6, 1.6), stain(SPLAT2, 17.2, 0, 52.0, 1.0), *trail((38.0, 47.4), (38.6, 50.0), (37.2, 52.6)), stain(POOL, 37.0, 0, 53.4, 1.7),
    # the last hall
    stain(POOL, 56.6, 0, 33.4, 1.7), *trail((56.8, 34.0), (58.6, 36.2)), stain(SPLAT3, 62.6, 0, 40.6, 1.2), stain(POOL, 58.4, 0, 43.0, 1.4),
    cable([52.1, 5.6, 28.0], [59.0, 6.4, 30.0], 0.9), cable([58.0, 6.4, 40.0], [65.9, 5.4, 44.0], 1.0),
]

# under the laboratories: where they cut, where the machines think, and what grew from it. A ring from the
# the rooms that were there before: what belongs into them
things += [
    ["locker", 2.5, 26.6, "bullets"], ["bed", 21.4, 39.6, 0], ["bed", 43.0, 21.4, 0],
    ["bed", 23.0, 49.0, 90], ["bed", 16.0, 55.8, 0], ["bed", 31.4, 47.8, 0], ["generator", 53.4, 27.6, 90], ["rack", 65.4, 42.8], ["cocoon", 2.4, 50.0], ["cocoon", 10.6, 57.8],
]

# gallery of specimens back into the third laboratory
legend.update({
    "α": {"floor": 0, "ceil": 4.6, "light": [0.7, 0.85, 0.9], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab", "riser": "riser"},
    "β": {"floor": 0, "ceil": 4.6, "light": [1.0, 1.15, 1.2], "wall": "wall_lab", "floor_tex": "floor_tile", "ceil_tex": "ceil_lab_lamp", "riser": "riser"},
    "γ": {"floor": 0.5, "ceil": 4.6, "light": [0.7, 0.85, 0.9], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab", "riser": "wall_hazard"},
    "δ": {"floor": 0, "ceil": 5, "light": [0.45, 0.62, 0.95], "wall": "wall_lab_dark", "floor_tex": "floor_grate", "ceil_tex": "ceil_lab"},
    "ε": {"floor": 0, "ceil": 4.4, "light": [0.85, 0.45, 0.38], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_tile", "ceil_tex": "wall_flesh"},
    "ζ": {"floor": -0.5, "ceil": 4.4, "light": [0.95, 0.35, 0.28], "wall": "wall_flesh", "floor_tex": "ichor", "ceil_tex": "wall_flesh", "hurt": 10, "riser": "wall_flesh"},
})
rect("d", 41, 57, 42, 57)
rect("m", 41, 58, 42, 58)
rect("α", 37, 59, 50, 69)
for x in (40, 46):
    rect("β", x, 63, x + 1, 64)
rect("γ", 37, 68, 50, 69)
rect("m", 51, 63, 53, 64)
rect("δ", 54, 57, 68, 69)
for x in (57, 62):
    rect("K", x, 59, x + 1, 62)
    rect("K", x, 65, x + 1, 67)
rect("!", 69, 63, 69, 64)
rect("o", 70, 61, 73, 65)
rect("d", 10, 60, 11, 60)
rect("m", 10, 61, 11, 61)
rect("ε", 3, 62, 24, 71)
rect("ζ", 12, 66, 15, 69)
rect("C", 8, 65, 9, 66)
rect("C", 19, 64, 20, 65)
rect("m", 25, 65, 36, 66)
things += [
    ["checkpoint", 52.4, 64.0, 0],
    # where they cut
    ["bed", 40.6, 62.0, 0], ["bed", 46.8, 62.0, 0], ["bed", 40.6, 66.0, 0], ["bed", 46.8, 66.0, 0], ["med", 37.4, 61.4], ["bottle", 50.4, 60.0], ["bottle", 50.4, 66.6], ["console", 44.0, 69.5],
    ["locker", 38.0, 59.4, "medkit"], ["locker", 39.0, 59.4], ["locker", 45.4, 59.4, "cells"], ["tank", 38.0, 69.2], ["tank", 50.0, 69.2], ["hung", 44.0, 64.2], ["bones", 43.4, 66.8],
    ["shooter", 41.0, 68.6, -90], ["shooter", 47.4, 68.6, -90, "23"], ["crawler", 38.6, 64.4, -90], ["crawler", 49.2, 64.0, 180], ["burster", 44.0, 66.2, -90], ["hunter", 49.0, 61.0, 180, "23"], ["shells", 37.8, 66.8], ["bullets", 49.8, 67.0],
    # where the machines think
    ["rack", 55.4, 57.4], ["rack", 56.4, 57.4], ["rack", 60.6, 57.4], ["rack", 61.6, 57.4], ["rack", 66.0, 57.4], ["rack", 67.0, 57.4], ["rack", 55.4, 69.5], ["rack", 60.4, 69.5], ["rack", 61.4, 69.5], ["generator", 66.6, 67.8, 0],
    ["console", 68.4, 59.4], ["ammo", 54.4, 60.4], ["box", 54.6, 69.2, "grenades"],
    ["lurker", 60.4, 60.4, 180], ["hunter", 66.0, 64.0, 180], ["crawler", 55.6, 66.4, 180], ["shooter", 66.8, 60.2, 180], ["moth", 60.4, 66.8, 180, "23"], ["brute", 66.4, 62.2, 180, "3"], ["medkit", 60.4, 58.6], ["cells", 66.0, 69.2], ["armor", 55.0, 58.6],
    ["armor_big", 72.4, 61.8], ["grenades", 72.6, 64.8], ["fuel", 71.0, 65.2], ["medkit", 71.2, 61.8],
    # and what grew from it
    ["cocoon", 5.2, 64.0], ["cocoon", 4.6, 69.6], ["cocoon", 10.4, 70.4], ["cocoon", 17.4, 70.0], ["cocoon", 22.6, 69.8], ["cocoon", 16.6, 63.2], ["cocoon", 22.8, 63.0], ["bones", 7.0, 68.0], ["bones", 18.0, 67.0], ["bones", 21.4, 67.4],
    ["bed", 6.6, 62.8, 0], ["hung", 7.0, 70.0], ["hung", 21.6, 65.8], ["crawler", 6.4, 66.8, -90], ["crawler", 21.6, 70.6, -90], ["burster", 17.2, 65.6, -90, "23"], ["stalker", 23.6, 66.6, 180, "23"], ["crawler", 30.6, 65.9, 180],
    ["medkit", 3.8, 66.6], ["shells", 13.4, 63.0], ["cells", 13.6, 71.0], ["armor", 24.0, 71.2],
]
lights += [
    {"at": [40.6, 3.8, 62.4], "to": [40.6, 0, 62.5], "cone": 46, "color": "d8f4ff", "power": 18, "reach": 7, "halo": 2.0, "shadow": True, "beam": [0.3, 2.0, 0.16, 3.7, 0.0]},
    {"at": [46.8, 3.8, 65.6], "to": [46.8, 0, 65.7], "cone": 46, "color": "d8f4ff", "power": 16, "reach": 7, "halo": 2.0, "fx": "flicker", "beam": [0.3, 2.0, 0.16, 3.7, 0.0]},
    {"at": [44.0, 3.9, 68.0], "color": COLD_LAMP, "power": 5, "reach": 9, "halo": 1.6}, {"at": [49.0, 3.9, 61.0], "color": COLD_LAMP, "power": 5, "reach": 8, "halo": 1.6}, {"at": [38.6, 3.9, 64.6], "color": COLD_LAMP, "power": 4, "reach": 8, "halo": 1.6},
    {"at": [60.4, 4.4, 60.0], "color": "4a8cff", "power": 7, "reach": 9, "halo": 1.8}, {"at": [66.0, 4.4, 64.0], "color": "4a8cff", "power": 7, "reach": 10, "halo": 1.8}, {"at": [55.6, 4.4, 66.6], "color": "30ff90", "power": 5, "reach": 9, "fx": "pulse", "halo": 1.6},
    {"at": [5.6, 3.6, 66.0], "color": "ff4a2a", "power": 6, "reach": 9, "fx": "pulse", "halo": 1.8}, {"at": [13.8, 1.0, 67.8], "color": "ff2a18", "power": 6, "reach": 8, "fx": "pulse"}, {"at": [22.0, 3.6, 67.0], "color": "ff7a3a", "power": 6, "reach": 9, "halo": 1.8},
]
props += [
    stain(POOL, 41.4, 0, 63.4, 1.7), *trail((42.0, 63.6), (44.0, 65.2), (46.0, 66.8)), stain(SPLAT2, 47.6, 0, 63.2, 1.1), stain(HAND, 37.0, 1.35, 65.0, 0.62, out=[1, 0, 0], turn=0),
    *trail((36.0, 65.6), (31.0, 65.4), (26.0, 65.8), (21.0, 66.4)), stain(POOL, 7.2, 0, 64.2, 1.8), stain(SPLAT3, 11.0, 0, 64.4, 1.4), stain(POOL, 20.2, 0, 69.0, 1.8), stain(SPLAT, 16.8, 0, 61.9 + 2.4, 1.2),
    cable([54.1, 4.4, 64.0], [60.0, 4.9, 64.2], 0.8), cable([60.4, 4.9, 64.0], [68.9, 4.3, 65.4], 1.0), *torn([64.6, 4.95, 68.6], [64.8, 2.4, 68.4]),
]

m.save("lab", "Сектор Ноль: лаборатории", "lab", [3.2, 28.9, 0], legend, things, lights=lights, props=props,
       par=520, after=["Приказ один: погасить ядро. Шахта к нему", "начинается наверху, на другом краю плато."])
