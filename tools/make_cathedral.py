"""Builds data/levels/cathedral.json, the church over the forge: python tools/make_cathedral.py

The pilgrims' lift, the cloister, the robing room and the baptistery are quiet. Behind the porch lies the nave, a real one: pews,
aisles, an altar. North of it the bell tower with the red card and the scribes with their books, south of it the chapel of the
dead, the stairs to the crypt with the blue card and the refectory. Behind the sacristy, under a dome, the bishop.
"""
from math import cos, radians, sin

from level_kit import AMBER, COLD, DOWN, HAND, POOL, SOOT, SPLAT, SPLAT2, SPLAT3, BARE, Map, bled, cable, rounded, stain, torn, trail, words

m = Map(102, 77)
rect = m.rect

NAVE, FLESH = {"wall": "wall_nave", "riser": "wall_nave", "floor_tex": "floor_nave"}, {"wall": "wall_flesh", "riser": "wall_flesh", "floor_tex": "floor_nave"}
DOOR = {"light": 0.8, "wall": "wall_metal", "header": "wall_door", "floor_tex": "floor_lift", "ceil_tex": "wall_metal"}
BLOOD = {"light": [1.3, 0.5, 0.45], "fx": "pulse", "wall": "wall_flesh", "riser": "wall_flesh", "floor_tex": "ichor", "hurt": 12}
UP = 3.6  # the gallery of the tower


def shut(floor, trap, header="wall_flesh", **more):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.6, "speed": 3.2, "wait": 1e9, "trap": trap, **more}, "light": 0.6, "header": header}


def secret(floor, header):
    return {**DOOR, "floor": floor, "door": {"to": floor + 2.5, "speed": 2.5, "wait": 1e9, "secret": True}, "header": header}


legend = {
    "#": {"solid": True},
    "P": {"solid": True, "wall": "wall_nave"},
    "F": {"solid": True, "wall": "wall_flesh"},
    "d": {**DOOR, "floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}},
    # the quiet part
    "a": {"floor": 0, "ceil": 4.2, "light": [0.86, 0.76, 0.7], **NAVE},
    "b": {"floor": 0, "ceil": 3.6, "light": [0.92, 0.78, 0.62], **NAVE},
    # the nave
    "N": {"floor": 0, "ceil": 12, "light": [0.86, 0.76, 0.84], **NAVE},
    "h": {"floor": 0.5, "ceil": 12, "light": [1.05, 0.8, 0.72], **FLESH},
    "i": {"floor": -0.5, "ceil": 12, **BLOOD},
    # the bell tower, its stairs lie in a shaft of their own
    "l": {"floor": 0, "ceil": 5.0, "light": [0.86, 0.72, 0.6], **NAVE},
    "T": {"floor": 0, "ceil": 13, "light": [0.8, 0.74, 0.88], **NAVE},
    "t": {"floor": 0, "ceil": 3.4, "light": [0.9, 0.76, 0.6], **NAVE},
    "s": {"stairs": {"dir": "z-", "from": 0, "to": UP}, "ceil": 7, "light": [0.86, 0.74, 0.62], "wall": "wall_nave", "riser": "riser"},
    "w": {"floor": UP, "ceil": 7, "light": [0.9, 0.8, 0.8], **NAVE},
    "u": {"floor": UP, "ceil": 13, "light": [0.92, 0.86, 1.0], **NAVE},
    # those who write, and what they wrote
    "g": {"floor": 0, "ceil": 5.0, "light": [0.95, 0.8, 0.6], **NAVE},
    "q": {"floor": 0, "ceil": 5.0, "light": [0.74, 0.64, 0.6], **NAVE},
    # the dead, and those who ate
    "α": {"floor": 0, "ceil": 7, "light": [0.66, 0.58, 0.76], **NAVE},
    "f": {"floor": 0, "ceil": 4.4, "light": [0.94, 0.76, 0.6], **NAVE},
    # the crypt
    "v": {"stairs": {"dir": "z+", "from": 0, "to": -3}, "ceil": 3, "light": [0.85, 0.6, 0.52], "wall": "wall_nave", "riser": "riser"},
    "β": {"stairs": {"dir": "z-", "from": -3, "to": 0}, "ceil": 3, "light": [0.85, 0.6, 0.52], "wall": "wall_flesh", "riser": "riser"},
    "C": {"floor": -3, "ceil": 1.0, "light": [0.92, 0.7, 0.62], **FLESH},
    "c": {"floor": -3, "ceil": 1.0, "light": [0.84, 0.74, 0.66], **NAVE},
    "j": {"floor": -3.5, "ceil": 1.0, **BLOOD},
    "}": shut(0, "key_blue", "wall_nave", shown=True),
    # the sacristy
    "R": {**DOOR, "floor": 0.5, "door": {"to": 3.1, "speed": 4, "wait": 4, "key": "red"}, "header": "wall_door_red"},
    "B": {**DOOR, "floor": 0.5, "door": {"to": 3.1, "speed": 4, "wait": 4, "key": "blue"}, "header": "wall_door_blue"},
    "r": {"floor": 0.5, "ceil": 5, "light": [1.05, 0.95, 0.88], **NAVE},
    # the sanctuary
    "y": {"floor": 0, "ceil": 14, "light": [0.95, 0.66, 0.62], **FLESH},
    "k": {"floor": -0.5, "ceil": 14, **BLOOD},
    "1": {"floor": 0.55, "ceil": 14, "light": [1.05, 0.8, 0.7], "riser": "wall_nave", "wall": "wall_flesh", "floor_tex": "floor_nave"},
    "2": {"floor": 1.1, "ceil": 14, "light": [1.2, 0.95, 0.8], "riser": "wall_nave", "wall": "wall_flesh", "floor_tex": "floor_nave"},
    "S": {"floor": 0, "ceil": 14, "light": [0.95, 0.66, 0.62], "lift": {"to": -0.35, "speed": 0.5, "wait": 1e9, "trap": "boss_2"}, **FLESH},  # sinks and burns at the end
    "]": {**DOOR, "floor": 0, "door": {"to": 3, "speed": 1.6, "wait": 1e9, "trap": "boss_dead"}, "header": "wall_flesh"},
    "x": {"floor": 0, "ceil": 3.5, "light": [0.8, 1.0, 0.9], "wall": "wall_nave", "floor_tex": "floor_nave"},
    "e": {"floor": 0, "ceil": 3.5, "light": [0.7, 1.4, 0.95], "fx": "pulse", "exit": True, "wall": "wall_nave", "floor_tex": "exit_pad"},
    # walls that open by themselves
    "[": shut(UP, "key_red", "wall_nave"), "{": shut(-3, "key_blue"), "(": shut(0, "boss_1"), ")": shut(0, "boss_2"),
    "M": {"floor": UP, "ceil": UP + 2.8, "light": [0.8, 0.32, 0.28], **FLESH},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.32, 0.28], **FLESH},
    "n": {"floor": -3, "ceil": -0.2, "light": [0.8, 0.32, 0.28], **FLESH},
    # secrets
    "!": secret(0, "wall_nave"), "&": secret(-3, "wall_flesh"), "%": secret(0.5, "wall_nave"),
    "o": {"floor": 0, "ceil": 2.6, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
    "O": {"floor": -3, "ceil": -0.3, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
    "0": {"floor": 0.5, "ceil": 3.2, "light": [0.75, 1.1, 0.95], "wall": "wall_nave", "floor_tex": "floor_lift"},
}

# the lift, the cloister; north of it one undressed, south of it one was baptised
rect("b", 3, 36, 7, 41)
rect("d", 8, 38, 8, 39)
rect("a", 9, 36, 20, 41)
rect("d", 13, 35, 14, 35)
rect("b", 10, 27, 18, 34)
rect("d", 13, 42, 14, 42)
rect("b", 10, 43, 18, 50)
rect("d", 21, 38, 21, 39)
rect("a", 22, 34, 25, 43)
rect("d", 26, 38, 26, 39)
# the nave
rect("N", 27, 31, 51, 46)
rect("h", 47, 35, 51, 42)
# the passage of the confessionals, the tower, the shaft of its stairs, the gallery, the plank to the bell
rect("d", 31, 30, 32, 30)
rect("l", 28, 25, 36, 29)
rect("d", 31, 24, 32, 24)
rect("T", 26, 10, 38, 23)
rect("t", 25, 20, 25, 21)
rect("t", 22, 20, 24, 21)
rect("s", 22, 13, 23, 19)
rect("w", 22, 11, 24, 12)
rect("w", 25, 11, 25, 12)
rect("u", 26, 10, 38, 12)
rect("u", 31, 13, 32, 14)
rect("u", 30, 15, 33, 17)
rect("[", 29, 9, 30, 9)
rect("M", 27, 5, 32, 8)
# the scribes and the stacks
rect("d", 44, 30, 45, 30)
rect("g", 41, 21, 50, 29)
rect("g", 45, 20, 46, 20)
rect("q", 41, 9, 50, 19)
# the chapel of the dead, the refectory
rect("d", 31, 47, 32, 47)
rect("α", 26, 48, 36, 55)
rect("d", 44, 47, 45, 47)
rect("f", 40, 48, 50, 54)
# down and up again
rect("v", 27, 56, 28, 62)
rect("C", 23, 63, 34, 73)
rect("c", 35, 66, 35, 67)
rect("c", 36, 63, 43, 73)
rect("C", 44, 70, 44, 71)
rect("C", 45, 63, 55, 73)
rect("}", 47, 55, 48, 55)
rect("β", 47, 56, 48, 62)
rect("{", 56, 66, 56, 67)
rect("n", 57, 65, 60, 68)
# the sacristy between the two doors
rect("R", 52, 38, 52, 39)
rect("r", 53, 34, 61, 43)
rect("B", 62, 38, 62, 39)
# the sanctuary
MX, MZ = 78.0, 39.0
rect("y", 63, 24, 92, 53)
rect("]", 93, 38, 93, 39)
rect("x", 94, 36, 98, 41)
rect("e", 96, 38, 97, 39)
for x in (72, 82):
    rect("(", x, 23, x + 1, 23)
    rect("m", x - 1, 19, x + 2, 22)
    rect(")", x, 54, x + 1, 54)
    rect("m", x - 1, 55, x + 2, 58)
# secrets: behind the clothes, behind the books, behind the kitchen, in the crypt, off the sacristy
rect("!", 9, 30, 9, 31)
rect("o", 4, 28, 8, 33)
rect("!", 51, 14, 51, 15)
rect("o", 52, 12, 56, 17)
rect("!", 51, 51, 51, 52)
rect("o", 52, 49, 56, 54)
rect("&", 22, 69, 22, 70)
rect("O", 17, 67, 21, 72)
rect("%", 57, 33, 58, 33)
rect("0", 55, 29, 60, 32)

N, S, E, W = 180, 0, 90, 270
things = [
    # the lift out of the forge: they came in one by one and left everything
    ["checkpoint", 6.4, 37.4, 0], ["gun_burner", 11.4, 39.0], ["fuel", 12.4, 37.2], ["shells", 7.4, 41.2], ["bullets", 3.7, 41.2], ["medkit_small", 3.7, 36.8],
    ["terminal", 17.0, 36.3, "cathedral1"], ["soldier_face", 18.4, 40.4, "scrap", 60], ["ammo", 11.0, 41.76], ["med", 17.0, 41.76],
    # the robing room
    ["worker_sits", 18.7, 28.8, "note:note_church_pilgrims", W], ["bags", 11.4, 34.4, N], ["helmets", 18.5, 33.4, W], ["locker", 10.3, 29.0, "shells"], ["locker", 10.3, 28.4, "bullets"], ["cells", 16.0, 27.8], ["armor", 12.8, 27.8], ["part", 5.0, 32.6],
    ["double", 6.0, 29.0], ["armor_big", 5.4, 30.8], ["medkit", 7.6, 32.8], ["grenades", 7.8, 28.6],
    # the baptistery
    ["medic_sits", 10.4, 47.6, "note:note_church_font", E], ["statue", 11.2, 44.0], ["statue", 17.4, 44.0], ["medkit", 18.0, 50.2], ["grenades", 10.8, 50.2], ["candles", 12.0, 49.6, 0], ["candles", 16.2, 49.6, 0],
    # the porch
    ["shells", 22.6, 34.8], ["cells", 25.2, 34.8], ["brazier", 23.4, 43.4], ["soldier_sits", 22.4, 41.0, "shells", E],
    # the nave: the first who wait, some of them between the pews
    ["warder", 39.6, 37.0, 180], ["shooter", 44.6, 41.4, 180], ["hunter", 45.6, 36.6, 180], ["caller", 50.4, 41.8, 180], ["crawler", 38.6, 45.6, 180], ["crawler", 33.0, 32.4, 180], ["hunter", 46.0, 45.2, 180, "23"], ["warder", 42.8, 33.0, 180, "3"], ["moth", 40.0, 34.6, 180], ["moth", 40.0, 43.6, 180, "23"], ["lurker", 50.4, 33.0, 180],
    ["brazier", 28.2, 36.0], ["brazier", 28.2, 42.0], ["hung", 34.0, 39.0], ["hung", 42.6, 33.4], ["terminal", 50.0, 46.7, "cathedral2"], ["cocoon", 50.6, 31.9], ["statue", 38.6, 46.2], ["statue", 28.8, 45.4], ["statue", 29.0, 32.6],
    ["medkit", 34.6, 46.4], ["shells", 41.4, 46.3], ["bullets", 41.6, 31.6], ["medkit_small", 28.4, 33.8], ["cells", 50.8, 44.4], ["armor", 47.4, 31.8], ["fuel", 36.4, 46.4], ["canister", 45.8, 46.2],
    ["soldier_headless", 44.0, 38.4, "scrap", 80], ["soldier_half", 37.0, 39.4, "shells", 100],
    # the passage of the confessionals
    ["crawler", 35.8, 25.8, 90, "r"], ["bones", 33.4, 28.2], ["shells", 28.6, 29.4], ["candles", 28.6, 27.4, E], ["candles", 36.3, 27.4, W],
    # the tower
    ["crawler", 28.0, 18.4, 90], ["warder", 34.4, 18.8, 90], ["hunter", 36.4, 15.0, 90], ["burster", 29.0, 14.0, 90, "23"], ["caller", 37.2, 11.4, 180], ["sniper", 27.4, 11.2, 90, "3"], ["moth", 34.8, 18.0, 90], ["crawler", 28.0, 11.4, 0, "23"],
    ["key_red", 31.9, 16.2], ["soldier_sits", 37.8, 18.2, "bullets", W], ["worker_sits", 23.0, 11.5, "note:note_church_tower", S], ["medkit", 38.0, 20.4], ["shells", 27.2, 15.4], ["grenades", 38.2, 10.8], ["cells", 24.4, 21.4], ["medkit_small", 29.0, 10.6], ["rage", 37.6, 13.8],
    ["brazier", 26.9, 22.9], ["brazier", 37.0, 21.8], ["bones", 33.6, 13.8], ["cocoon", 38.2, 16.2],
    ["hunter", 28.6, 6.6, 90], ["crawler", 31.0, 6.4, 90], ["brute", 30.0, 7.2, 90, "3"],
    # the scribes
    ["shooter", 48.6, 23.0, 90], ["caller", 45.6, 24.8, 90], ["crawler", 42.0, 22.0, 90, "23"], ["doctor_sits", 50.65, 25.0, "note:note_church_scribe", W], ["bullets", 41.7, 29.2], ["medkit", 50.3, 29.2], ["brazier", 41.8, 21.8], ["shells", 50.3, 21.8],
    # the stacks: long rows, short sight
    ["lurker", 49.6, 10.4, 90], ["crawler", 42.0, 12.4, 90], ["warder", 45.8, 10.2, 90], ["crawler", 49.8, 17.0, 90, "v"], ["hunter", 42.2, 17.6, 90, "23"], ["guard_sits", 41.35, 9.9, "note:note_church_books", E], ["med", 41.24, 15.0], ["fuel", 50.4, 19.0], ["shells", 41.8, 19.2], ["cells", 50.2, 9.7],
    ["armor_big", 54.4, 14.6], ["shield", 53.2, 16.6], ["grenades", 55.6, 16.6], ["bullets", 55.6, 12.8], ["medkit", 53.2, 12.8],
    # the chapel of the dead: they lie in rows, and not all of them lie still
    ["checkpoint", 34.6, 49.4, 0], ["guard_lies", 34.6, 53.0, "note:note_church_chapel", 100], ["crawler", 31.4, 54.6, -90, "r"], ["lurker", 27.6, 54.4, -90], ["warder", 27.6, 53.8, -90, "23"], ["hung", 30.4, 51.6], ["medkit", 36.3, 55.2], ["shells", 26.7, 48.7], ["armor", 36.2, 48.8], ["cocoon", 35.2, 55.2],
    # the refectory
    ["hunter", 41.6, 53.4, -90], ["crawler", 48.8, 50.0, -90], ["burster", 46.8, 53.4, -90, "23"], ["foreman_sits", 40.35, 49.8, "note:note_church_meal", E], ["worker_lies", 43.0, 50.0, "scrap", 80], ["medkit", 50.3, 54.2], ["medkit_small", 40.7, 48.7], ["bullets", 50.2, 48.7], ["ammo", 42.0, 48.24], ["hung", 49.0, 53.0],
    ["rage", 54.4, 51.6], ["medkit", 53.0, 53.6], ["cells", 55.8, 53.6], ["fuel", 55.8, 49.8],
    # the crypt: the coffins, the wall of bones, the altar below
    ["stalker", 31.8, 71.4, -90], ["warder", 25.0, 68.0, -90], ["crawler", 33.4, 65.2, -90], ["burster", 29.6, 72.0, -90, "23"], ["shells", 33.8, 72.8], ["medkit", 23.9, 64.0], ["brazier", 24.0, 72.8], ["soldier_back", 30.0, 65.4, "scrap", 30], ["cocoon", 33.8, 63.9],
    ["caller", 40.8, 72.0, -90], ["crawler", 37.4, 71.6, -90, "r"], ["stalker", 42.6, 64.8, 180, "23"], ["cells", 36.8, 63.8], ["medkit_small", 42.8, 73.0], ["worker_sits", 39.8, 63.35, "note:note_church_crypt", S], ["bones", 42.0, 68.0],
    ["brute", 52.6, 68.4, 180], ["shooter", 54.4, 64.6, 180], ["hunter", 48.8, 65.0, 180, "23"], ["crawler", 47.0, 72.6, 180, "3"], ["key_blue", 53.0, 70.9], ["medkit", 55.0, 73.0], ["fuel", 45.7, 73.0], ["bullets", 45.8, 63.8], ["shells", 55.2, 63.8], ["soldier_half", 49.4, 71.8, "", 200], ["brazier", 46.0, 68.6], ["canister", 48.6, 73.0],
    ["hunter", 58.0, 66.0, 180], ["crawler", 59.4, 67.4, 180], ["burster", 59.4, 65.8, 180, "23"],
    ["shield", 18.6, 69.8], ["medkit", 18.0, 68.0], ["armor", 20.4, 68.0], ["bullets", 18.0, 71.8], ["shells", 20.4, 71.8], ["part", 21.2, 71.0],
    # the sacristy: everything for what waits behind the blue door
    ["checkpoint", 58.0, 39.0, 0], ["med", 61.76, 36.0], ["ammo", 61.76, 42.0], ["recorder", 59.6, 34.35, "tape_35", 0], ["soldier_sits", 61.6, 41.0, "note:note_church_guard", W], ["warder", 59.8, 36.6, 180], ["hunter", 59.0, 42.0, 180, "23"],
    ["armor", 53.8, 34.8], ["medkit", 53.8, 43.2], ["shells", 55.2, 43.2], ["bullets", 56.6, 43.2], ["cells", 58.0, 43.2], ["grenades", 57.0, 34.8], ["fuel", 59.6, 43.2], ["shells", 61.0, 34.8], ["bones", 55.0, 36.4],
    ["armor_big", 57.4, 30.4], ["rage", 59.4, 30.4], ["medkit", 56.0, 30.2],
    # the bishop and those it calls
    ["bishop", 85.6, 39.0, 180],
    ["shield", 67.0, 32.0], ["double", 67.0, 46.0], ["double", 89.0, 32.0, "12"], ["shield", 89.0, 46.0, "12"],
    *[["brazier", MX + a * 5.4, MZ + b * 5.4] for a in (-1, 1) for b in (-1, 1)],
    ["bones", 73.4, 35.0], ["bones", 81.0, 44.6], ["bones", 87.0, 35.0], ["hung", 73.4, 45.6], ["hung", 81.8, 33.0], ["hung", 68.0, 39.0], ["ammo", 63.24, 35.0], ["ammo", 63.24, 43.0], ["med", 92.76, 35.0],
    ["medkit", 69.8, 27.2], ["medkit", 69.8, 50.8], ["medkit", 86.4, 27.2], ["medkit", 86.4, 50.8, "12"], ["shells", 75.4, 25.0], ["fuel", 77.0, 25.0], ["fuel", 77.0, 52.8], ["shells", 75.4, 52.8], ["bullets", 79.0, 25.0], ["bullets", 79.0, 52.8],
    ["cells", 64.0, 37.0], ["cells", 64.0, 41.0], ["grenades", 92.0, 43.0], ["grenades", 92.0, 36.4], ["cells", 91.6, 44.4], ["shells", 91.6, 33.6], ["medkit", 71.6, 41.0], ["cells", 84.6, 41.4],
    ["canister", 70.6, 35.0], ["canister", 70.6, 43.2], ["canister", 85.4, 34.6], ["canister", 85.4, 43.6], ["cocoon", 76.0, 24.9], ["cocoon", 80.4, 53.0],
    ["hunter", 73.0, 20.6, 90], ["crawler", 82.6, 20.6, 90], ["crawler", 73.0, 56.6, -90, "23"], ["warder", 83.0, 56.6, -90], ["shooter", 83.6, 20.0, 90, "3"], ["hunter", 72.4, 57.4, -90, "23"], ["crawler", 82.4, 57.4, -90],
]

# ---------- round walls, pillars, pools ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    m.carve(rounded(x0, z0, x1 + 1, z1 + 1, *radii, flat=flat), (x0, z0, x1, z1), legend)


room(22, 34, 25, 43, 1.4, 0, 1.4, 0, flat=True)
room(10, 43, 18, 50, 2, 2, 2, 2)
room(27, 31, 51, 46, 3, 3, 3, 3)
room(26, 10, 38, 23, 0, 4, 5, 1)
room(26, 48, 36, 55, 0, 2, 2, 0, flat=True)
room(41, 9, 50, 19, 0, 0, 2, 2, flat=True)
room(23, 63, 34, 73, 0, 0, 3, 3)
room(45, 63, 55, 73, 0, 2, 2, 1)
room(53, 34, 61, 43, 2, 2, 2, 2, flat=True)
room(63, 24, 92, 53, 9, 9, 9, 9)
ALTARS = [(MX + a * 11.0, MZ + b * 7.0) for a in (-1, 1) for b in (-1, 1)]
for x, z in ALTARS:
    m.rect("1", int(x) - 2, int(z) - 2, int(x) + 1, int(z) + 1)
    m.rect("2", int(x) - 1, int(z) - 1, int(x), int(z))
m.pool(MX, MZ, 4.3, "k", "y")
for x, z, a, b in ((75, 32, 80, 32), (75, 45, 80, 45), (71, 37, 71, 40), (84, 37, 84, 40)):
    rect("S", x, z, a, b)
m.pool(42.6, 39.0, 2.0, "i", "N")
m.pool(50.4, 67.4, 1.9, "j", "C")
for x in (31.0, 36.0, 41.0):  # two arcades
    for z in (34.4, 43.6):
        m.column(x, z, 1.15, legend, "P", "wall_nave")
for x, z in ((26.6, 66.6), (31.4, 68.6)):
    m.column(x, z, 1.1, legend, "F", "wall_flesh")
for a in (-1, 1):  # four round the bishop
    for b in (-1, 1):
        m.column(MX + a * 6.4, MZ + b * 10.0, 1.4, legend, "F", "wall_flesh")


def height(x, z):
    kind = legend[m.grid[int(z)][int(x)]]
    return kind.get("floor", kind.get("stairs", {}).get("from", 0))


def on(what):
    return [{**p, "at": [p["at"][0], height(p["at"][0], p["at"][2]), p["at"][2]]} for p in what if "stairs" not in legend[m.grid[int(p["at"][2])][int(p["at"][0])]]]


def spot(frame, x, z, size, **more):
    return stain(frame, x, height(x, z), z, size, **more)


def vault(box, spring, top, ribs, tex="wall_nave"):
    return {"what": "vault", "box": box, "spring": spring, "top": top, "ribs": ribs, "tex": tex}


def chain(x, y, z, long):
    return {"what": "chain", "at": [x, y, z], "long": long, "hook": True}


OUT_S, OUT_N, OUT_E, OUT_W = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
WAX, RED = "ffb060", "ff4a22"
lights = [
    # wax and cold stone: the quiet part
    {"at": [5.4, 3.2, 39.0], "color": COLD, "power": 9, "reach": 9, "halo": 1.6}, {"at": [11.6, 3.4, 39.0], "color": WAX, "power": 9, "reach": 10, "halo": 1.7}, {"at": [18.0, 3.4, 39.0], "color": WAX, "power": 8, "reach": 10, "halo": 1.7, "fx": "flicker"},
    {"at": [14.2, 3.0, 30.8], "color": WAX, "power": 11, "reach": 10, "halo": 1.7}, {"at": [14.5, 3.0, 47.0], "color": COLD, "power": 11, "reach": 10, "halo": 1.7}, {"at": [14.5, 1.2, 46.4], "color": "ff2a12", "power": 4, "reach": 6, "fx": "pulse"},
    {"at": [23.8, 3.4, 37.0], "color": COLD, "power": 9, "reach": 10, "halo": 1.7},
    # moonlight that cannot be there falls into the nave
    *[{"at": [x, 10.0, z], "to": [x, 0, 39.0], "color": COLD, "power": 40, "reach": 17, "beam": [0.35, 9.5, 0.4, 3.4, 0.0], "extra": z > 38, **DOWN} for x in (33.5, 43.5) for z in (35.6, 42.4)],
    {"at": [49.8, 3.6, 39.0], "color": "ff7a3a", "power": 10, "reach": 12, "fx": "pulse", "halo": 2.0, "shadow": True}, {"at": [42.6, 1.0, 39.0], "color": "ff2a12", "power": 6, "reach": 10, "fx": "fire"},
    *[{"at": [x, 4.6, z], "color": "ff9a55" if x != 38.5 else COLD, "power": 12, "reach": 12} for x in (30.0, 38.5, 47.0) for z in (32.8, 45.2)],
    *[{"at": [x, 6.6, 39.0], "color": COLD if x < 45 else "ff7a3a", "power": 14, "reach": 12} for x in (31, 39, 47)],
    # the confessionals, the tower: its light comes from high up
    {"at": [32.4, 3.8, 27.4], "color": WAX, "power": 9, "reach": 10, "halo": 1.7},
    {"at": [31.9, 11.6, 16.4], "to": [31.9, 0, 16.5], "color": COLD, "power": 46, "reach": 17, "beam": [0.3, 7.6, 0.3, 3.0, 0.0], "shadow": True, **DOWN}, {"at": [27.6, 2.8, 20.4], "color": WAX, "power": 10, "reach": 10, "halo": 1.2}, {"at": [37.0, 2.8, 19.0], "color": WAX, "power": 10, "reach": 10, "fx": "flicker", "halo": 1.2},
    {"at": [32.0, 7.6, 11.6], "color": COLD, "power": 12, "reach": 12, "halo": 1.6}, {"at": [23.4, 2.6, 20.6], "color": WAX, "power": 7, "reach": 8, "halo": 1.5}, {"at": [23.4, 6.0, 12.2], "color": WAX, "power": 7, "reach": 8, "halo": 1.5},
    # the scribes, the stacks
    {"at": [45.8, 3.8, 25.4], "color": WAX, "power": 14, "reach": 11, "halo": 1.8}, {"at": [43.4, 3.6, 13.8], "color": "8c7cff", "power": 8, "reach": 9, "halo": 1.6}, {"at": [48.6, 3.6, 15.0], "color": WAX, "power": 9, "reach": 10, "halo": 1.8, "fx": "flicker"},
    # the chapel of the dead, the refectory
    {"at": [31.0, 6.0, 51.6], "to": [31.0, 0, 51.7], "cone": 46, "color": "8c9cff", "power": 34, "reach": 11, "shadow": True, "halo": 2.6, "beam": [0.5, 3.4, 0.16, 5.6, 0.0]}, {"at": [27.8, 2.4, 54.0], "color": WAX, "power": 7, "reach": 8, "fx": "fire"}, {"at": [35.0, 2.6, 49.4], "color": WAX, "power": 6, "reach": 8, "fx": "fire"},
    {"at": [45.2, 3.2, 51.2], "color": WAX, "power": 13, "reach": 11, "halo": 1.8},
    # the crypt
    {"at": [28.0, 1.6, 58.6], "color": WAX, "power": 6, "reach": 8, "halo": 1.4}, {"at": [28.0, -0.2, 62.4], "color": WAX, "power": 7, "reach": 8, "halo": 1.4}, {"at": [29.0, -0.2, 69.6], "color": COLD, "power": 13, "reach": 11, "halo": 1.5}, {"at": [25.0, -0.8, 71.8], "color": RED, "power": 6, "reach": 8, "fx": "fire"},
    {"at": [40.0, -0.2, 68.0], "color": WAX, "power": 12, "reach": 11, "halo": 1.5, "fx": "flicker"}, {"at": [50.4, -1.6, 67.4], "color": RED, "power": 7, "reach": 10, "fx": "fire"}, {"at": [53.0, -0.2, 70.8], "color": AMBER, "power": 11, "reach": 10, "halo": 1.5}, {"at": [47.6, -0.2, 64.2], "color": COLD, "power": 9, "reach": 9, "halo": 1.4}, {"at": [48.0, 1.8, 58.0], "color": WAX, "power": 6, "reach": 8, "halo": 1.4},
    {"at": [57.4, 4.4, 39.0], "color": AMBER, "power": 11, "reach": 11, "halo": 2.0},
    # the sanctuary
    {"at": [MX, 1.6, MZ], "color": "ff4a1c", "power": 11, "reach": 14, "fx": "fire", "shadow": True}, {"at": [MX, 19.0, MZ], "to": [MX, 0, MZ + 0.1], "color": "ff8a5a", "power": 46, "reach": 25, "beam": [0.5, 14.0, 0.5, 5.0, 0.0], **DOWN},
    *[{"at": [x, 8.6, z], "color": COLD if (x < MX) == (z < MZ) else "ffa050", "power": 14, "reach": 16, "halo": 1.8} for x in (68.0, 88.0) for z in (31.0, 47.0)],
    *[{"at": [MX, 12.0, z], "to": [MX, 0, z + 0.1], "color": COLD, "power": 30, "reach": 19, "beam": [0.4, 11, 0.4, 3.8, 0.0], "extra": z > MZ, **DOWN} for z in (29.0, 49.0)],
    *[{"at": [x, 7.4, MZ], "color": "ff6a30", "power": 11, "reach": 14} for x in (71.0, 85.0)],
]
props = [
    # bare feet from the lift to the baptistery and on; nobody went back
    *on(trail((9.4, 39.4), (12.8, 40.2), (14.0, 41.6), (14.0, 44.2), frame=BARE, size=0.7, step=0.9)), *on(trail((15.2, 41.0), (20.4, 39.4), (25.4, 39.2), frame=BARE, size=0.7, step=0.9)), stain(HAND, 21.0, 1.35, 40.6, 0.62, out=OUT_W, turn=0), spot(POOL, 14.5, 46.6, 1.6),
    vault([9, 36, 21, 42], 2.7, 4.1, [9, 13, 17, 21]), vault([22, 34, 26, 44], 2.8, 4.1, [22, 26]),
    # the nave
    *on(trail((27.6, 39.0), (33.0, 39.2), (40.0, 39.0))), spot(POOL, 44.4, 38.6, 1.7), spot(SPLAT2, 37.0, 38.8, 1.2), spot(SPLAT, 47.6, 33.2, 1.2), spot(POOL, 48.0, 39.0, 2.0), cable([27.1, 8.2, 35.0], [38.0, 10.8, 38.0], 1.6), cable([40.0, 10.8, 41.0], [51.9, 8.2, 44.0], 1.7),
    vault([27, 35, 52, 43], 6.8, 11.8, [27, 31, 36, 41, 46, 52]), vault([27, 31, 52, 35], 6.6, 8.8, [27, 31, 36, 41, 46, 52]), vault([27, 43, 52, 47], 6.6, 8.8, [27, 31, 36, 41, 46, 52]),
    *[chain(*q) for q in ((30.0, 10.6, 37.0, 4.6), (33.6, 11.4, 40.8, 3.2), (39.0, 10.8, 36.6, 5.4), (44.4, 11.3, 41.0, 4.0), (48.6, 10.4, 36.8, 3.4))],
    # the tower
    vault([26, 10, 39, 24], 8.4, 12.8, [26, 32.5, 39]), spot(POOL, 35.8, 17.0, 1.6), *on(trail((36.0, 17.4), (33.6, 20.4), (31.8, 23.0))), spot(SOOT, 31.0, 20.0, 2.0), *[chain(*q) for q in ((31.9, 12.4, 16.4, 3.4), (28.4, 11.0, 18.0, 5.0), (36.0, 11.0, 13.6, 4.2))], cable([26.1, 9.0, 14.0], [38.9, 9.6, 18.0], 2.0),
    # the others
    spot(SPLAT3, 44.0, 23.0, 1.0), spot(POOL, 46.0, 14.6, 1.4), *on(trail((46.0, 15.4), (45.9, 19.0), (45.0, 24.0))), vault([26, 48, 37, 56], 4.4, 6.8, [26, 29.7, 33.3, 37]), *on(trail((31.4, 48.6), (30.6, 52.0), (28.2, 55.4))), spot(SPLAT, 45.6, 51.6, 1.0), spot(POOL, 47.0, 53.0, 1.3),
    # the crypt
    vault([23, 63, 35, 74], -0.8, 0.9, [23, 27, 31, 35], "wall_flesh"), vault([36, 63, 44, 74], -0.8, 0.9, [36, 40, 44]), vault([45, 63, 56, 74], -0.8, 0.9, [45, 50.5, 56], "wall_flesh"), spot(POOL, 28.4, 64.6, 1.6), *on(trail((28.4, 65.0), (29.4, 67.0), (34.6, 67.0))), spot(SPLAT, 41.4, 70.4, 1.1), spot(POOL, 53.2, 69.4, 1.6),
    {"what": "steam", "at": [48.6, -3.0, 69.6], "way": [0.0, 1.0, 0.3], "on": 1.6, "off": 3.2, "power": 3.0},
    # the sacristy, the sanctuary
    spot(POOL, 60.6, 40.8, 1.4), *torn([54.6, 4.9, 36.6], [54.8, 2.6, 36.9]), *on(trail((63.6, 39.0), (73.0, 39.0))), spot(POOL, 72.4, 38.0, 2.0), spot(POOL, 84.2, 36.0, 2.4), spot(SOOT, 78.0, 34.0, 2.2), spot(SOOT, 79.0, 46.6, 2.2), spot(SPLAT3, 68.6, 42.6, 1.6),
    cable([63.1, 9.0, 36.0], [77.0, 12.6, 32.0], 2.4), cable([78.0, 13.0, 46.0], [92.9, 9.0, 42.0], 2.4),
    {"what": "dome", "at": [MX, 0, MZ], "r": 12.0, "spring": 14, "top": 23, "ribs": 16, "tex": "wall_flesh", "sky": "#ff6a4a"},
    *[{"what": "kerb", "at": [q[0], 0 if q[1] < 55 else -3, q[1]]} for q in m.pools],
    *[chain(*q) for q in ((69.0, 12.4, 36.0, 6.0), (73.6, 13.0, 42.0, 5.0), (75.6, 12.2, 33.0, 4.4), (81.0, 13.0, 37.0, 5.6), (81.6, 12.2, 45.2, 4.6), (87.0, 12.6, 41.6, 6.2))],
    # what they wrote
    words("breathe", 9.0, 2.2, 36.9, OUT_E, 0.7), words("counted", 17.0, 2.1, 27.0, OUT_S, 0.7), words("hears", 19.0, 2.0, 47.2, OUT_W, 0.8), words("behind_them", 27.0, 2.4, 41.4, OUT_E, 0.8), words("from_above", 30.4, 2.2, 24.0, OUT_N, 0.7), words("dont_open", 48.6, 2.4, 9.0, OUT_S, 0.7),
    words("eye", 41.0, 2.4, 25.0, OUT_E, 0.9), words("feed", 47.0, 2.2, 48.0, OUT_S, 0.8), words("still_alive", 34.4, 2.4, 56.0, OUT_N, 0.8), words("dont_wake", 23.0, -1.0, 67.4, OUT_E, 0.7), words("sorry", 53.0, 2.4, 41.6, OUT_E, 0.8), words("root", 36.0, -1.1, 70.4, OUT_E, 0.7),
]
props += bled(things, height)
m.settle(things, large=("brute", "bishop", "coffin"))
lost = [t for t in things if legend[m.grid[int(t[2])][int(t[1])]].get("solid")]
assert not lost, f"in a wall: {lost}"

m.place(things, legend, [
    # what the pilgrims left, what they put on
    ["cage", 4.2, 39.0, 90], ["penance", 11.0, 36.3, S], ["robes", 14.4, 27.31, S], ["robes", 18.69, 31.6, W], ["pew", 13.0, 30.6, 0], ["pew", 15.4, 31.6, 180],
    ["candles", 9.6, 41.4, 0], ["candles", 19.6, 36.6, 0], ["statue", 20.0, 41.2, 0],
    # the font; who waited for it still kneels
    ["font", 14.5, 47.0, 0], ["monk", 12.6, 45.6, 55], ["monk", 16.6, 46.0, 290], ["monk", 16.2, 48.6, 220], ["robes", 14.4, 50.68, N],
    # the porch
    ["font", 24.0, 35.4, 0], ["candles", 25.3, 42.6, 0],
    # the nave: all pews look at the altar
    *[["pew", x, z, 90] for x in (29.6, 31.6, 33.6, 35.6, 37.6) for z in (36.7, 41.3)], ["monk", 39.4, 40.9, 90], ["monk", 39.2, 42.2, 90],
    ["altar", 49.0, 39.0, 270], ["organ", 51.25, 34.2, 270], ["candles", 51.4, 36.6, 270], ["candles", 51.4, 41.4, 270], ["pulpit", 45.6, 34.4, 300], ["lectern", 45.4, 43.2, 270],
    *[["booth", x, 31.6, S] for x in (35.0, 38.8)], ["ossuary", 47.9, 46.63, N], ["candles", 30.0, 46.2, N],
    # those who confessed
    ["booth", 29.6, 25.6, S], ["booth", 34.4, 25.6, S], ["pew", 34.6, 29.3, 180], ["penance", 29.4, 29.7, N],
    # the bell lies where it fell
    ["bell", 31.6, 20.2, 0], ["pew", 34.6, 21.8, 200], ["ossuary", 28.8, 23.63, N], ["lectern", 34.4, 11.2, 0],
    # a desk for each scribe, and what they had written before
    *[["lectern", x, z, 0] for x in (43.6, 46.0, 48.4) for z in (24.2, 27.0)], ["shelf", 41.33, 24.0, E], ["shelf", 41.33, 25.6, E], ["shelf", 41.33, 27.2, E], ["candles", 50.4, 27.4, W], ["shelf", 48.6, 21.33, S],
    *[["shelf", x, z, turn] for z in (11.9, 13.5, 15.1) for x, turn in ((44.0, E), (43.52, W), (48.0, E), (47.52, W))], ["lectern", 45.9, 17.6, 0], ["shelf", 44.0, 9.33, S], ["shelf", 46.0, 9.33, S],
    # the dead in their rows, somebody prays for them
    *[["coffin", x, 51.2, 90] for x in (28.4, 33.2)], ["coffin", 33.2, 54.0, 90], ["monk", 30.9, 53.6, 180], ["ossuary", 29.2, 48.37, S], ["candles", 34.6, 48.6, 0],
    # they sat at supper
    ["stove", 40.5, 52.6, E], ["table", 44.8, 51.6, 90], ["table", 46.6, 51.6, 90], ["chair", 44.7, 50.3, 5], ["chair", 46.7, 50.4, 350], ["chair", 44.4, 52.9, 190], ["chair", 47.4, 53.0, 160], ["basin", 50.66, 49.6, W], ["robes", 43.0, 54.69, N],
    # the crypt
    ["coffin", 32.4, 66.0, 90], ["coffin", 30.8, 71.0 + 0.9, 0], ["monk", 27.2, 70.4, 0], ["candles", 26.0, 63.6, 0],
    ["ossuary", 38.0, 63.37, S], ["ossuary", 41.9, 63.37, S], ["ossuary", 43.63, 66.2, W], ["ossuary", 36.37, 70.0, E], ["ossuary", 39.2, 73.63, N], ["ossuary", 41.4, 73.63, N], ["skulls", 40.0, 67.0, 0], ["lectern", 38.6, 70.6, 180],
    ["altar", 52.8, 72.4, N], ["monk", 51.0, 70.6, 70], ["monk", 54.8, 71.4, 280], ["candles", 50.8, 72.8, N], ["cauldron", 46.4, 66.4, 0], ["ossuary", 55.63, 70.0, W],
    # the sacristy
    ["robes", 55.4, 34.31, S], ["lectern", 57.0, 41.8, 270], ["candles", 61.2, 37.4, W], ["pew", 54.0, 41.4, 90],
    # both sides of the last door
    ["candles", 92.4, 37.0, W], ["candles", 92.4, 41.0, W], ["skulls", 65.0, 44.0 - 1.6, 0], ["skulls", 66.0, 35.6, 0], ["skulls", 90.4, 35.2, 0],
])

if __name__ == "__main__":
    m.save("cathedral", "Собор плоти", "forge", [5.6, 39.0, 0], legend, things, lights=lights, props=props, par=540, air="embers",
           after=["Собор умолк. Под алтарём открылся ход.", "Оттуда тянет холодом: там лёд и старая шахта."])
