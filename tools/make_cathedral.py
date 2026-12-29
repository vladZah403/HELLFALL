"""Builds data/levels/cathedral.json, the church over the forge: python tools/make_cathedral.py

The pilgrims' lift, the cloister, the robing room and the baptistery are quiet. Behind the porch lies the nave, a real one: pews,
aisles, an altar. North of it the bell tower with the red card and the scribes with their books, south of it the chapel of the
dead, the stairs to the crypt and the refectory. Behind the sacristy, under a dome, the bishop.

Since 28.12.2026 two and a half times as large: the nave is longer, beside it lie the chapter house with its circle and the
chamber of the penitents, west of the chapel the cells of the brothers. Under the crypt begin the catacombs; a way round leads
to the torturers and the choir below, whose lever opens the hall of the offering with the blue card.

Behind the bishop nobody fights any more: the way out leads through the room of the real dispatcher, dead for forty days.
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
    "W": {"floor": 0, "ceil": 3.5, "light": [0.46, 0.43, 0.38], "wall": "wall_metal", "floor_tex": "floor_lift"},  # the radio room
    # walls that open by themselves
    "[": shut(UP, "key_red", "wall_nave"), "{": shut(-3, "key_blue"), "(": shut(0, "boss_1"), ")": shut(0, "boss_2"),
    "M": {"floor": UP, "ceil": UP + 2.8, "light": [0.8, 0.32, 0.28], **FLESH},
    "m": {"floor": 0, "ceil": 2.8, "light": [0.8, 0.32, 0.28], **FLESH},
    "n": {"floor": -3, "ceil": -0.2, "light": [0.8, 0.32, 0.28], **FLESH},
    # what lies round the nave now
    "p": {"floor": 0, "ceil": 8, "light": [0.86, 0.62, 0.6], **NAVE},
    "z": {"floor": 0, "ceil": 5.4, "light": [0.86, 0.66, 0.6], **NAVE},
    # under the crypt: the catacombs, the torturers, the choir below, the hall of the offering
    "K": {"floor": -3, "ceil": 0.4, "light": [0.8, 0.72, 0.68], **NAVE},
    "L": {"floor": -3, "ceil": 3.4, "light": [0.86, 0.6, 0.52], **FLESH},
    "J": {"floor": -3, "ceil": 5, "light": [0.8, 0.72, 0.86], **NAVE},
    "H": {"floor": -3, "ceil": 9, "light": [0.84, 0.6, 0.6], **FLESH},
    "G": {"floor": -4.6, "ceil": 9, "light": [1.0, 0.62, 0.56], **{**FLESH, "riser": "wall_nave"}},
    **{k: {"stairs": {"dir": way, "from": -3, "to": -4.6}, "ceil": 9, "light": [0.9, 0.62, 0.56], "wall": "wall_flesh", "riser": "wall_nave", "floor_tex": "floor_nave"} for k, way in (("3", "z+"), ("4", "z-"), ("5", "x+"), ("6", "x-"))},
    "D": {**DOOR, "floor": -3, "door": {"to": -0.4, "speed": 4, "wait": 3.5}},
    "Q": {**DOOR, "floor": -3, "door": {"to": -0.4, "speed": 1.6, "wait": 1e9, "trap": "choir", "shown": True}, "header": "wall_flesh"},
    "V": {"solid": True, "wall": "wall_switch", "switch": {"id": "choir", "say": "ХОР УМОЛК. ЗАЛ ПОДНОШЕНИЯ ОТКРЫТ"}},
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
    ["shooter", 48.6, 23.0, 90], ["caller", 45.6, 24.8, 90], ["crawler", 42.0, 22.0, 90, "23"], ["doctor_sits", 50.65, 25.0, "note:note_church_scribe", W], ["bullets", 41.7, 29.2], ["medkit", 50.3, 29.2], ["brazier", 41.8, 23.8], ["shells", 50.3, 21.8],
    # the stacks: long rows, short sight
    ["lurker", 49.6, 10.4, 90], ["crawler", 42.0, 12.4, 90], ["warder", 45.8, 10.2, 90], ["crawler", 49.8, 17.0, 90, "v"], ["hunter", 42.2, 17.6, 90, "23"], ["guard_sits", 41.35, 9.9, "note:note_church_books", E], ["med", 41.24, 15.0], ["fuel", 50.4, 19.0], ["shells", 41.8, 19.2], ["cells", 50.2, 9.7],
    ["armor_big", 54.4, 14.6], ["shield", 53.2, 16.6], ["grenades", 55.6, 16.6], ["bullets", 55.6, 12.8], ["medkit", 53.2, 12.8],
    # the chapel of the dead: they lie in rows, and not all of them lie still
    ["checkpoint", 34.6, 49.4, 0], ["guard_lies", 34.6, 53.0, "note:note_church_chapel", 100], ["crawler", 31.4, 54.6, -90, "r"], ["lurker", 27.6, 54.4, -90], ["warder", 27.6, 53.8, -90, "23"], ["hung", 30.4, 51.6], ["medkit", 36.3, 55.2], ["shells", 26.7, 48.7], ["armor", 36.2, 48.8], ["cocoon", 35.2, 55.2],
    # the refectory
    ["hunter", 43.6, 54.0, -90], ["crawler", 48.8, 50.0, -90], ["burster", 46.8, 53.4, -90, "23"], ["foreman_sits", 40.35, 49.8, "note:note_church_meal", E], ["worker_lies", 43.0, 50.0, "scrap", 80], ["medkit", 50.3, 54.2], ["medkit_small", 40.7, 48.7], ["bullets", 50.2, 48.7], ["ammo", 42.0, 48.24], ["hung", 49.0, 53.0],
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

# ---------- larger: 16 metres more between the tower and the books; what follows is in the old numbers where X stands ----------
X, _ = m.grow({39: 16}, {}, things)
m.grid += [["#"] * m.w for _ in range(46)]
m.h = len(m.grid)

# the chapter house, north of the nave, and a second way to the scribes
rect("p", 41, 9, 54, 27)
rect("p", 47, 28, 48, 29)
rect("d", 47, 30, 48, 30)
rect("d", 55, 21, 55, 22)
rect("g", 56, 21, 56, 22)
# the penitents, south of it, between the dead and those who ate
rect("d", 46, 47, 47, 47)
rect("z", 46, 48, 47, 48)
rect("z", 39, 49, 54, 60)
rect("d", 38, 51, 38, 52)
rect("α", 37, 51, 37, 52)
rect("d", 55, 51, 55, 52)
# the cells of the brothers
rect("d", 25, 52, 25, 53)
rect("b", 5, 52, 24, 54)
for x0, x1, at in ((4, 9, 6), (12, 17, 14), (20, 25, 22)):
    rect("b", x0, 56, x1, 61)
    rect("d", at, 55, at + 1, 55)
# the catacombs: small rooms, one behind the other
rect("K", 28, 74, 29, 77)
rect("K", 21, 78, 36, 87)
rect("K", 19, 82, 20, 83)
rect("K", 4, 78, 18, 88)
rect("K", 8, 89, 9, 90)
rect("K", 4, 91, 14, 101)
rect("K", 15, 95, 16, 96)
rect("K", 17, 91, 27, 101)
rect("D", 28, 95, 28, 96)
rect("K", 29, 95, 29, 96)
rect("K", 30, 90, 38, 101)
rect("K", 22, 102, 23, 104)
rect("K", 6, 105, 28, 111)
rect("K", 5, 107, 5, 108)
rect("O", 1, 105, 4, 110)
# the way of the processions, two chapels beside it
rect("D", 26, 112, 27, 112)
rect("K", 25, 113, 88, 116)
rect("K", 44, 117, 51, 121)
rect("K", 66, 117, 73, 121)
# the torturers
rect("D", 89, 114, 89, 115)
rect("L", 90, 94, 114, 117)
# the choir below
rect("D", 101, 93, 102, 93)
rect("K", 101, 90, 102, 92)
rect("J", 90, 66, 113, 89)
rect("V", 101, 65, 101, 65)
# the hall of the offering: from the crypt and from the choir, both when the lever has been pulled
rect("Q", 65, 74, 66, 74)
rect("K", 65, 75, 66, 79)
rect("H", 43, 80, 83, 111)
rect("H", 84, 88, 88, 89)
rect("Q", 89, 88, 89, 89)
rect("G", 51, 87, 75, 104)
rect("3", 60, 87, 65, 90)
rect("4", 60, 101, 65, 104)
rect("5", 51, 93, 54, 97)
rect("6", 72, 93, 75, 97)
rect("{", 42, 94, 42, 95)
rect("n", 40, 92, 41, 98)
# behind the bishop: the radio room, and only behind it the way out
rect("d", 112, 35, 113, 35)
rect("W", 110, 28, 116, 34)
rect("d", 110, 27, 111, 27)
rect("x", 110, 22, 114, 26)
rect("e", 112, 23, 113, 24)

HX, HZ = 63.0, 96.0  # the middle of the hall
things.remove(next(t for t in things if t[0] == "key_blue"))
NEW = [
    # he who should have spoken
    ["operator", 115.0, 30.2, "note:note_church_dispatch", 12],
    # the longer nave
    ["hunter", 54.0, 41.0, 180], ["crawler", 48.4, 44.6, 180], ["warder", 50.0, 36.0, 180, "23"], ["shells", 46.0, 31.7], ["medkit", 55.0, 46.3], ["bullets", 50.0, 46.3], ["soldier_bows", 54.8, 39.6, "scrap", E],
    # the chapter house: they kneel round the circle, and some of them are not dead
    ["caller", 47.8, 11.0, 90], ["hunter", 43.0, 13.0, 90], ["crawler", 52.8, 14.0, 90, "c"], ["warder", 52.4, 20.6, 180], ["lurker", 42.2, 22.6, 90, "23"], ["stalker", 47.8, 10.0, 90, "3"],
    ["medkit", 41.8, 9.8], ["shells", 53.8, 9.8], ["cells", 53.8, 26.6], ["fuel", 41.8, 26.6], ["armor", 47.6, 9.8],
    ["worker_bows", 44.6, 18.0, "", 90], ["worker_bows", 46.0, 21.6, "", 145], ["medic_bows", 50.2, 21.2, "scrap", 215], ["worker_bows", 51.0, 17.4, "", 268], ["medic_bows", 45.8, 14.6, "note:note_church_circle", 35], ["soldier_bows", 49.8, 14.4, "shells", 325],
    # the penitents
    ["brute", 47.0, 57.6, -90], ["crawler", 41.0, 53.4, 0], ["hunter", 52.8, 57.6, 180], ["burster", 41.0, 58.8, 0, "23"],
    ["medkit", 39.8, 60.2], ["bullets", 54.2, 60.2], ["grenades", 39.8, 49.8], ["shells", 54.2, 49.8], ["guard_sits", 39.4, 56.6, "note:note_church_penance", E],
    # the cells
    ["crawler", 7.4, 59.4, -90, "r"], ["shooter", 6.4, 53.4, 0], ["hunter", 15.0, 59.8, -90, "d"], ["lurker", 23.0, 60.4, -90, "23"],
    ["worker_hugs", 4.4, 58.8, "note:note_church_cell", E], ["medic_lies", 15.2, 59.0, "scrap", 20], ["shells", 9.3, 61.2], ["cells", 12.8, 61.2], ["medkit", 20.8, 61.2], ["armor", 25.0, 61.2], ["bullets", 5.6, 54.2],
    # the catacombs
    ["checkpoint", 26.6, 79.6, 0], ["stalker", 23.0, 85.0, -45], ["crawler", 34.8, 86.0, 180, "c"], ["warder", 8.0, 83.0, 0], ["hunter", 14.6, 86.6, -60], ["crawler", 6.0, 86.6, -45, "r"], ["burster", 6.6, 97.0, -45], ["lurker", 12.6, 99.4, -90], ["crawler", 24.6, 93.2, 180], ["stalker", 20.0, 99.0, 0, "23"], ["hunter", 34.6, 92.6, 180, "d"], ["crawler", 36.4, 99.4, 180], ["caller", 33.0, 100.0, 180, "23"], ["warder", 9.6, 108.4, 0], ["hunter", 18.0, 109.6, 0], ["crawler", 14.0, 106.6, 0, "3"],
    ["shells", 35.6, 79.2], ["medkit", 22.2, 79.2], ["bullets", 5.0, 79.2], ["medkit_small", 17.4, 87.4], ["cells", 5.0, 92.2], ["fuel", 13.4, 92.2], ["medkit", 18.4, 92.2], ["shells", 26.4, 100.2], ["armor", 37.4, 91.0], ["grenades", 31.0, 91.0], ["medkit", 7.4, 110.4], ["bullets", 27.4, 106.0],
    ["shield", 2.4, 107.4], ["armor_big", 2.4, 109.4], ["medkit", 3.8, 106.0], ["cells", 3.8, 110.0], ["shells", 1.8, 106.2],
    ["worker_hugs", 4.4, 95.4, "note:note_church_lost", E], ["soldier_crawls", 24.4, 97.8, "scrap", 200], ["guard_lies", 33.6, 96.6, "", 60],
    # the way of the processions
    ["shooter", 58.0, 114.8, 180], ["hunter", 47.6, 119.6, -90, "d"], ["crawler", 69.6, 120.6, -90, "r"], ["warder", 82.6, 114.6, 180], ["shooter", 76.0, 115.6, 180, "23"], ["medkit", 45.0, 121.2], ["shells", 72.6, 121.2], ["med", 57.0, 116.76, N], ["ammo", 60.0, 116.76, N], ["checkpoint", 86.4, 114.6, 0],
    # the torturers
    ["brute", 110.4, 107.0, 180], ["shooter", 112.8, 98.4, 180], ["hunter", 104.0, 108.4, 180], ["hunter", 98.6, 101.0, 180], ["crawler", 107.6, 115.6, 180], ["caller", 112.0, 113.6, 180], ["burster", 95.0, 98.0, 90], ["crawler", 100.4, 96.8, 90, "c"], ["stalker", 113.0, 104.6, 180, "23"], ["warder", 104.6, 98.0, 135, "3"],
    ["medkit", 91.2, 116.4], ["shells", 113.8, 116.4], ["bullets", 91.2, 95.0], ["grenades", 113.8, 95.0], ["fuel", 103.4, 116.8], ["cells", 97.0, 95.0], ["medkit", 108.6, 95.0], ["foreman_sits", 90.4, 106.0, "note:note_church_wheel", E],
    # the choir below
    ["sniper", 102.0, 68.0, 90, "23"], ["caller", 104.4, 70.0, 90], ["hunter", 95.0, 74.0, 90], ["hunter", 109.4, 76.0, 90], ["moth", 101.6, 78.0, 90], ["warder", 94.0, 81.6, 45], ["crawler", 111.6, 84.0, 90], ["lurker", 91.4, 69.0, 90], ["shooter", 98.6, 69.4, 90],
    ["medkit", 112.4, 67.4], ["shells", 91.0, 88.2], ["bullets", 112.4, 88.2], ["cells", 107.0, 66.8], ["armor", 96.0, 66.8], ["ammo", 90.24, 78.0, E], ["med", 113.76, 78.0, W], ["medic_bows", 101.6, 72.6, "note:note_church_choir", N], ["checkpoint", 93.6, 85.4, 180],
    # the hall of the offering
    ["key_blue", 60.8, 95.6], ["brute", 72.6, 99.6, 180], ["warder", 53.6, 91.0, 90], ["hunter", 56.4, 84.0, 90], ["hunter", 70.0, 108.0, -90], ["stalker", 46.4, 96.0, 0], ["stalker", 80.6, 105.0, 180], ["caller", 63.0, 108.6, -90], ["shooter", 47.0, 107.6, -45], ["shooter", 79.0, 88.0, 135], ["moth", 63.0, 88.8, 90], ["crawler", 57.0, 101.6, -45], ["burster", 45.6, 84.6, 45, "23"], ["lurker", 80.0, 109.0, -135, "23"], ["hunter", 63.0, 101.8, -90, "3"],
    ["stalker", 40.6, 93.4, 0], ["hunter", 41.0, 97.0, 0], ["crawler", 40.6, 95.4, 0, "23"],
    ["medkit", 44.4, 102.0], ["medkit", 81.8, 96.0], ["shells", 52.0, 81.0], ["bullets", 74.0, 81.0], ["cells", 52.0, 110.4], ["grenades", 74.0, 110.4], ["fuel", 82.0, 101.0], ["medkit", 57.0, 110.6], ["armor", 44.2, 90.0], ["double", 63.0, 85.0], ["shells", 81.8, 90.0], ["soldier_kneels", 59.0, 99.6, "scrap", 130], ["soldier_back", 78.0, 99.0, "shells", 140],
]
things += NEW

# ---------- round walls, pillars, pools ----------


def room(x0, z0, x1, z1, *radii, flat=False):
    x0, x1 = X(x0), X(x1 + 1) - 1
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
m.carve(rounded(41, 9, 55, 28, 4, 4, 4, 4), (41, 9, 54, 27), legend)
m.carve(rounded(39, 49, 55, 61, 2, 2, 2, 2, flat=True), (39, 49, 54, 60), legend)
m.carve(rounded(21, 78, 37, 88, 0, 2, 2, 2, flat=True), (21, 78, 36, 87), legend)
m.carve(rounded(4, 91, 15, 102, 3, 3, 3, 3), (4, 91, 14, 101), legend)
m.carve(rounded(30, 90, 39, 102, 0, 2, 3, 0), (30, 90, 38, 101), legend)
m.carve(rounded(90, 94, 115, 118, 3, 4, 4, 0), (90, 94, 114, 117), legend)
m.carve(rounded(90, 66, 114, 90, 6, 6, 3, 0), (90, 66, 113, 89), legend)
m.carve(rounded(43, 80, 84, 112, 7, 7, 7, 7), (43, 80, 83, 111), legend)
MOLD, MX = MX, X(MX)
ALTARS = [(MX + a * 11.0, MZ + b * 7.0) for a in (-1, 1) for b in (-1, 1)]
for x, z in ALTARS:
    m.rect("1", int(x) - 2, int(z) - 2, int(x) + 1, int(z) + 1)
    m.rect("2", int(x) - 1, int(z) - 1, int(x), int(z))
m.pool(MX, MZ, 4.3, "k", "y")
for x, z, a, b in ((75, 32, 80, 32), (75, 45, 80, 45), (71, 37, 71, 40), (84, 37, 84, 40)):
    rect("S", X(x), z, X(a), b)
m.pool(X(42.6), 39.0, 2.0, "i", "N")
m.pool(X(50.4), 67.4, 1.9, "j", "C")
for x in (31.0, 36.0, 41.4, 46.6, 52.0, 57.0):  # two arcades
    for z in (34.4, 43.6):
        m.column(x, z, 1.15, legend, "P", "wall_nave")
for x, z in ((26.6, 66.6), (31.4, 68.6)):
    m.column(x, z, 1.1, legend, "F", "wall_flesh")
for a in (-1, 1):  # four round the bishop
    for b in (-1, 1):
        m.column(MX + a * 6.4, MZ + b * 10.0, 1.4, legend, "F", "wall_flesh")
MX = MOLD
for x in (45.0, 51.0):  # the chapter house
    for z in (12.0, 24.0):
        m.column(x, z, 1.1, legend, "P", "wall_nave")
for x in (49.0, 77.0):  # the hall of the offering: two rows of three
    for z in (85.4, 106.0):
        m.column(x, z, 1.5, legend, "F", "wall_flesh")
for x in (57.0, 69.0):
    for z in (84.0, 107.6):
        m.column(x, z, 1.3, legend, "F", "wall_flesh")
for x in (97.0, 107.0):  # the choir
    for z in (73.0, 82.0):
        m.column(x, z, 1.2, legend, "P", "wall_nave")
for x, z in ((97.0, 104.0), (107.4, 102.0)):  # the torturers
    m.column(x, z, 1.2, legend, "F", "wall_flesh")


def floor_at(x, z):
    kind = legend[m.grid[int(z)][int(x)]]
    return kind.get("floor", kind.get("stairs", {}).get("from", 0))


def height(x, z):
    """In the old numbers."""
    return floor_at(X(x), z)


def on(what):
    return [{**p, "at": [p["at"][0], height(p["at"][0], p["at"][2]), p["at"][2]]} for p in what if "stairs" not in legend[m.grid[int(p["at"][2])][int(X(p["at"][0]))]]]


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
    *[chain(*q) for q in ((69.0, 12.4, 36.0, 6.0), (73.6, 13.0, 42.0, 5.0), (75.6, 12.2, 33.0, 4.4), (81.0, 13.0, 37.0, 5.6), (81.6, 12.2, 45.2, 4.6), (87.0, 12.6, 41.6, 6.2))],
    # what they wrote
    words("breathe", 9.0, 2.2, 36.9, OUT_E, 0.7), words("counted", 17.0, 2.1, 27.0, OUT_S, 0.7), words("hears", 19.0, 2.0, 47.2, OUT_W, 0.8), words("behind_them", 27.0, 2.4, 41.4, OUT_E, 0.8), words("from_above", 30.4, 2.2, 24.0, OUT_N, 0.7), words("dont_open", 48.6, 2.4, 9.0, OUT_S, 0.7),
    words("eye", 41.0, 2.4, 25.0, OUT_E, 0.9), words("feed", 47.0, 2.2, 48.0, OUT_S, 0.8), words("still_alive", 34.4, 2.4, 56.0, OUT_N, 0.8), words("dont_wake", 23.0, -1.0, 67.4, OUT_E, 0.7), words("sorry", 53.0, 2.4, 41.6, OUT_E, 0.8), words("root", 36.0, -1.1, 70.4, OUT_E, 0.7),
]
for q in (*lights, *props):  # from the old numbers to the new ones
    for k in ("at", "to", "from"):
        if k in q:
            q[k] = [round(X(q[k][0]), 2), q[k][1], q[k][2]]
    if "box" in q:
        a, z0, b, z1 = q["box"]
        long = b - a >= z1 - z0
        q["box"], q["ribs"] = [X(a), z0, X(b), z1], [X(v) if long else v for v in q["ribs"]]
        if long:  # a rib for each bay of what became longer
            q["ribs"] = sorted({*q["ribs"], *([41.4, 46.6, 52.0] if q["ribs"][0] == 27 and z0 < 50 else [41.0, 46.0, 51.0] if z0 == 63 and X(a) == a and X(b) != b else [])})


def low(x, z):
    return floor_at(x, z)


def mark(frame, x, z, size, **more):
    return stain(frame, x, low(x, z), z, size, **more)


def lay(what):
    return [{**p, "at": [p["at"][0], low(p["at"][0], p["at"][2]), p["at"][2]]} for p in what if "stairs" not in legend[m.grid[int(p["at"][2])][int(p["at"][0])]]]


def star(x, z, size=1.0, which="star_big", turn=0):
    return {"what": "words", "id": which, "at": [x, low(x, z), z], "out": [0, 1, 0], "size": size, "turn": turn}


lights += [
    # the longer nave
    {"at": [48.0, 10.0, 35.6], "to": [48.0, 0, 39.0], "color": COLD, "power": 40, "reach": 17, "beam": [0.35, 9.5, 0.4, 3.4, 0.0], **DOWN}, *[{"at": [x, 4.6, z], "color": "ff9a55", "power": 12, "reach": 12} for x in (44.0, 54.0) for z in (32.8, 45.2)], {"at": [50.0, 6.6, 39.0], "color": COLD, "power": 14, "reach": 12},
    # the chapter house, the penitents, the cells
    {"at": [48.0, 7.2, 18.0], "to": [48.0, 0, 18.1], "color": "ff5a3a", "power": 34, "reach": 15, "shadow": True, "beam": [0.4, 5.6, 0.3, 4.4, 0.0], **DOWN}, *[{"at": [x, 3.4, z], "color": WAX, "power": 11, "reach": 11, "halo": 1.7} for x, z in ((43.0, 25.6), (53.0, 11.0))],
    {"at": [43.0, 4.2, 53.0], "color": WAX, "power": 11, "reach": 11, "halo": 1.7}, {"at": [51.4, 4.2, 57.4], "color": RED, "power": 11, "reach": 11, "halo": 1.7}, {"at": [47.0, 4.4, 50.4], "color": COLD, "power": 9, "reach": 10, "halo": 1.6, "fx": "flicker"},
    {"at": [10.0, 3.0, 53.4], "color": WAX, "power": 7, "reach": 9, "halo": 1.6}, {"at": [20.0, 3.0, 53.4], "color": WAX, "power": 7, "reach": 9, "halo": 1.6, "fx": "flicker"}, *[{"at": [x, 2.8, 58.6], "color": c, "power": 7, "reach": 8, "halo": 1.5} for x, c in ((6.8, COLD), (15.0, WAX), (23.0, RED))],
    # the crypt became wider
    {"at": [48.0, -0.2, 68.0], "color": WAX, "power": 12, "reach": 11, "halo": 1.5}, {"at": [54.4, -0.2, 67.0], "color": COLD, "power": 10, "reach": 10, "halo": 1.5},
    # the catacombs
    *[{"at": [x, -0.4, z], "color": c, "power": 9, "reach": 10, "halo": 1.5, **more} for x, z, c, more in ((25.0, 83.0, WAX, {}), (32.6, 82.0, COLD, {}), (8.0, 82.4, WAX, {}), (15.0, 85.0, RED, {"fx": "flicker"}), (9.4, 96.4, COLD, {}), (22.4, 96.0, WAX, {}), (34.4, 96.0, RED, {"fx": "pulse"}), (10.4, 108.4, WAX, {}), (22.0, 108.4, COLD, {"fx": "flicker"}))],
    *[{"at": [x, -0.4, 114.8], "color": WAX, "power": 9, "reach": 11, "halo": 1.5, **more} for x, more in ((30.0, {}), (41.0, {}), (54.0, {"fx": "flicker"}), (64.0, {}), (78.0, {}))], {"at": [47.6, -0.4, 119.4], "color": RED, "power": 8, "reach": 9, "halo": 1.5}, {"at": [69.6, -0.4, 119.4], "color": COLD, "power": 8, "reach": 9, "halo": 1.5},
    # the torturers, the choir below
    *[{"at": [x, 1.6, z], "color": c, "power": 16, "reach": 14, "halo": 1.9, **more} for x, z, c, more in ((95.0, 111.6, RED, {}), (102.4, 101.0, WAX, {"shadow": True}), (110.6, 98.4, RED, {"fx": "flicker"}), (110.0, 111.6, WAX, {}), (94.0, 98.4, COLD, {}))],
    {"at": [101.6, 4.0, 77.6], "to": [101.6, -3, 77.7], "color": COLD, "power": 40, "reach": 14, "beam": [0.4, 5.8, 0.4, 3.8, 0.0], **DOWN}, *[{"at": [x, 1.6, z], "color": c, "power": 14, "reach": 13, "halo": 1.8} for x, z, c in ((93.6, 70.6, COLD), (109.8, 70.6, WAX), (94.0, 86.0, WAX), (109.4, 85.6, COLD))], {"at": [101.6, 0.6, 67.4], "color": RED, "power": 9, "reach": 9, "fx": "pulse"},
    # the hall of the offering
    {"at": [HX, 12.0, HZ], "to": [HX, -4.6, HZ + 0.1], "color": "ff6a44", "power": 60, "reach": 24, "shadow": True, "beam": [0.5, 13.0, 0.5, 5.4, 0.0], **DOWN},
    *[{"at": [x, 3.4, z], "color": c, "power": 24, "reach": 17, "halo": 2.0} for x, z, c in ((47.0, 90.4, COLD), (79.0, 90.4, "ffa050"), (47.0, 101.6, "ffa050"), (79.0, 101.6, COLD), (63.0, 82.0, RED), (63.0, 110.0, RED))], *[{"at": [x, -1.6, z], "color": RED, "power": 8, "reach": 10, "fx": "fire"} for x in (53.0, 73.0) for z in (89.0, 102.0)],
    {"at": [65.9, -0.6, 77.4], "color": WAX, "power": 7, "reach": 8, "halo": 1.4},
]
props += [
    *[{"what": "kerb", "at": [q[0], 0 if q[1] < 55 else -3, q[1]]} for q in m.pools],
    *[chain(*q) for q in ((44.0, 11.0, 37.4, 3.6), (50.6, 11.2, 40.6, 4.6), (54.4, 10.8, 37.0, 3.0))], mark(SPLAT, 49.4, 38.4, 1.4), mark(POOL, 54.8, 39.8, 1.6),
    # the circles
    star(48.0, 18.0, 0.92), star(HX, HZ, 1.0), star(34.4, 96.0, 1.0, "star"), star(101.6, 77.6, 1.0, "star"), star(28.0, 82.6, 1.0, "star"),
    *[words("star", *q, 0.85) for q in ((48.0, 3.2, 9.0, OUT_S), (39.0, 2.6, 55.0, OUT_E), (90.0, 0.0, 111.0, OUT_E), (115.0, 0.4, 107.0, OUT_W), (4.0, -1.2, 83.0, OUT_E))],
    words("kneel", 41.0, 2.6, 19.6, OUT_E, 0.9), words("chosen", 50.0, 2.6, 49.0, OUT_S, 0.8), words("flesh_word", 14.0, 2.2, 52.0, OUT_S, 0.7), words("sing", 90.0, -0.4, 74.6, OUT_E, 0.9), words("alone", 9.4, 1.9, 56.0, OUT_S, 0.6), words("no_exit", 13.0, -1.0, 112.0, OUT_N, 0.7), words("still_alive", 104.0, -0.4, 118.0, OUT_N, 0.8), words("counted", 78.0, -1.0, 113.0, OUT_S, 0.7),
    *[mark(SPLAT2, x, z, n) for x, z, n in ((44.0, 57.0, 1.3), (102.0, 104.0, 1.8), (110.0, 109.0, 1.6), (95.6, 114.0, 1.4), (34.0, 97.4, 1.2))], *[mark(POOL, x, z, n) for x, z, n in ((47.2, 54.6, 1.8), (100.0, 108.0, 2.0), (106.0, 112.0, 1.8), (112.0, 101.6, 1.6), (63.0, 93.0, 2.4), (15.0, 59.4, 1.2))],
    *lay(trail((28.6, 75.0), (28.4, 82.0), (20.0, 83.0), (9.0, 86.0), (8.8, 94.0))), *lay(trail((60.0, 114.8), (88.0, 114.8), (95.0, 113.0), (100.0, 108.6))), *lay(trail((88.0, 89.0), (78.0, 90.0), (74.0, 95.4))), *lay(trail((47.8, 28.0), (47.9, 21.0))),
    {"what": "dome", "at": [HX, 0, HZ], "r": 11.0, "spring": 9, "top": 16, "ribs": 16, "tex": "wall_flesh", "sky": "#ff5a3a"},
    *[chain(*q) for q in ((56.0, 8.6, 92.0, 6.0), (70.4, 8.4, 91.0, 5.0), (57.4, 8.6, 101.0, 7.0), (69.0, 8.6, 101.4, 4.6), (99.0, 3.2, 98.6, 3.0), (104.4, 3.2, 105.6, 3.6), (94.6, 3.2, 106.4, 2.6), (110.4, 3.2, 104.0, 3.2), (44.0, 5.2, 55.6, 2.2), (50.4, 5.2, 54.0, 2.8))],
    vault([90, 66, 114, 90], 2.0, 4.8, [90, 96, 102, 108, 114]), vault([25, 113, 89, 117], -0.9, 0.3, [25 + i * 8 for i in range(9)]), vault([41, 9, 55, 28], 5.0, 7.8, [9, 14, 18.5, 23, 28]),
]
# the radio room: one lamp over him, all is written on the walls
lights += [
    {"at": [114.8, 3.2, 30.9], "to": [115.0, 0, 29.7], "color": WAX, "power": 34, "reach": 9, "shadow": True, "fx": "flicker", **DOWN},
    {"at": [115.4, 2.0, 29.4], "color": WAX, "power": 8, "reach": 5}, {"at": [112.8, 2.9, 24.4], "color": COLD, "power": 9, "reach": 8, "halo": 1.3},
]
props += [
    words("who_speaks", 115.6, 2.5, 28.0, OUT_S, 0.6), words("he_is_dead", 117.0, 2.1, 31.0, OUT_W, 0.66), words("forty_days", 110.0, 1.8, 31.4, OUT_E, 0.8),
    mark(POOL, 115.0, 30.6, 1.5),
]
props += bled(things, floor_at)
m.settle(things, large=("brute", "bishop", "coffin"))
lost = [t for t in things if legend[m.grid[int(t[2])][int(t[1])]].get("solid")]
assert not lost, f"in a wall: {lost}"

OLD_PLACES = [
    # what the pilgrims left, what they put on
    ["cage", 4.2, 39.0, 90], ["penance", 11.0, 36.3, S], ["robes", 14.4, 27.31, S], ["robes", 18.69, 31.6, W], ["pew", 13.0, 30.6, 0], ["pew", 15.4, 31.6, 180],
    ["candles", 9.6, 41.4, 0], ["candles", 19.6, 36.6, 0], ["statue", 20.5, 41.5, 0],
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
    *[["lectern", x, z, 0] for x in (43.6, 46.0, 48.4) for z in (24.2, 27.0)], ["shelf", 41.33, 27.2, E], ["candles", 50.4, 27.4, W], ["shelf", 48.6, 21.33, S],
    *[["shelf", x, z, turn] for z in (11.9, 13.5, 15.1) for x, turn in ((44.0, E), (43.52, W), (48.0, E), (47.52, W))], ["lectern", 45.9, 17.6, 0], ["shelf", 44.0, 9.33, S], ["shelf", 46.0, 9.33, S],
    # the dead in their rows, somebody prays for them
    *[["coffin", x, 51.2, 90] for x in (28.4, 33.2)], ["coffin", 33.2, 54.0, 90], ["monk", 30.9, 53.6, 180], ["ossuary", 29.2, 48.37, S], ["candles", 34.6, 48.6, 0],
    # they sat at supper
    ["cauldron", 41.4, 53.8, 0], ["table", 44.8, 51.6, 90], ["table", 46.6, 51.6, 90], ["chair", 44.7, 50.3, 5], ["chair", 46.7, 50.4, 350], ["chair", 44.4, 52.9, 190], ["chair", 47.4, 53.0, 160], ["robes", 43.0, 54.69, N],
    # the crypt
    ["coffin", 32.4, 66.0, 90], ["coffin", 30.8, 71.0 + 0.9, 0], ["monk", 27.2, 70.4, 0], ["candles", 26.0, 63.6, 0],
    ["ossuary", 38.0, 63.37, S], ["ossuary", 41.9, 63.37, S], ["ossuary", 43.63, 66.2, W], ["ossuary", 36.37, 70.0, E], ["ossuary", 39.2, 73.63, N], ["ossuary", 41.4, 73.63, N], ["skulls", 40.0, 67.0, 0], ["lectern", 38.6, 70.6, 180],
    ["altar", 52.8, 72.4, N], ["monk", 51.0, 70.6, 70], ["monk", 54.8, 71.4, 280], ["candles", 50.8, 72.8, N], ["cauldron", 46.4, 66.4, 0], ["ossuary", 55.63, 70.0, W],
    # the sacristy
    ["robes", 55.4, 34.31, S], ["lectern", 57.0, 41.8, 270], ["candles", 61.2, 37.4, W], ["pew", 54.0, 41.4, 90],
    # both sides of the last door
    ["candles", 92.4, 37.0, W], ["candles", 92.4, 41.0, W], ["skulls", 65.0, 44.0 - 1.6, 0], ["skulls", 66.0, 35.6, 0], ["skulls", 90.4, 35.2, 0],
]
m.place(things, legend, [[n, round(X(x), 2), z, turn] for n, x, z, turn in OLD_PLACES])
m.place(things, legend, [
    # the radio room
    ["station", 115.3, 28.56, S], ["bunks", 116.4, 33.0, W], ["reel", 110.9, 31.0, 30], ["stacks", 113.3, 28.5, S],
    # the longer nave
    *[["pew", x, z, 90] for x in (43.6, 45.4, 49.2, 51.0) for z in (36.7, 41.3)], ["ossuary", 43.8, 46.63, N], ["candles", 48.8, 46.4, N], ["statue", 52.0, 32.0, 0], ["statue", 44.2, 32.2, 0], ["penance", 53.8, 31.3, S],
    # the chapter house: the offering in the circle, seats of stone along the wall
    ["offering", 48.0, 18.0, 90], *[["candles", x, z, 0] for x, z in ((44.2, 15.4), (51.8, 15.4), (44.2, 20.6), (51.8, 20.6), (48.0, 22.4))], ["lectern", 48.0, 12.6, 180], ["robes", 41.31, 18.0, E], ["shelf", 54.67, 18.0, W], ["ossuary", 41.37, 21.4, E],
    # the penitents
    ["feet_up", 44.0, 56.4, 20], ["feet_up", 50.6, 53.0, 200], ["stretcher_bench", 47.2, 54.0, 90], ["penance", 42.4, 49.3, S], ["penance", 51.6, 49.3, S], ["pew", 42.0, 60.3, N], ["candles", 47.4, 60.5, N], ["monk", 45.0, 51.8, 160], ["cage", 53.6, 55.0, 90],
    # the cells: a coffin to sleep in, a stool, a book
    *[["coffin", x, 59.2, 0] for x in (8.6, 13.0, 24.6)], *[["lectern", x, z, t] for x, z, t in ((5.0, 60.6, 45), (16.4, 60.8, 315), (20.8, 57.4, 90))], ["candles", 9.4, 57.0, W], ["candles", 17.4, 57.2, W], ["statue", 4.6, 56.8, 0], ["robes", 16.6, 52.31, S], ["monk", 11.6, 53.8, 180], ["penance", 21.0, 52.3, S], ["shelf", 9.0, 52.33, S],
    # the wide crypt
    *[["ossuary", x, 63.37, S] for x in (45.0, 49.0, 53.0)], *[["ossuary", x, 73.63, N] for x in (44.4, 47.4, 52.4)], *[["coffin", x, z, 0] for x, z in ((45.2, 66.8), (48.4, 70.2), (52.4, 66.4), (55.2, 70.4))], ["skulls", 50.4, 68.2, 0], ["skulls", 46.4, 71.4, 40], ["monk", 53.8, 69.2, 200], ["candles", 59.2, 70.0, W],
    # the catacombs: bones, coffins, somebody still counts them
    *[["ossuary", x, 78.37, S] for x in (24.2, 32.0)], *[["ossuary", 36.63, z, W] for z in (81.0, 83.6)], ["ossuary", 24.0, 87.63, N], ["ossuary", 30.0, 87.63, N], ["candles", 28.0, 85.4, 0], ["monk", 28.0, 80.0, 0],
    *[["coffin", x, z, 0] for x in (6.4, 9.6, 12.8) for z in (80.0, 85.2)], ["ossuary", 18.63, 80.0, W], ["skulls", 16.8, 79.6, 0], ["candles", 11.2, 82.6, 0],
    ["skulls", 9.4, 96.4, 0], *[["skulls", x, z, 0] for x, z in ((6.4, 93.6), (12.4, 93.6), (6.6, 99.6))], ["ossuary", 4.37, 97.8, E], ["ossuary", 14.63, 98.8, W],
    ["coffin", 19.0, 95.2, 0], ["coffin", 25.6, 95.0, 0], ["lectern", 22.4, 93.0, 0], ["ossuary", 20.0, 101.63, N], ["ossuary", 27.63, 92.4, W],
    ["feet_up", 34.4, 91.2, S], *[["candles", x, z, 0] for x, z in ((32.8, 94.6), (36.0, 94.6), (33.2, 98.0), (35.8, 97.8))], ["worker_bows", 36.6, 96.2, 270],
    *[["ossuary", x, 105.37, S] for x in (8.0, 12.0, 16.0, 26.0)], *[["ossuary", x, 111.63, N] for x in (10.0, 15.8, 20.0)], ["coffin", 12.8, 108.4, 90], ["coffin", 18.0, 107.4, 90], ["skulls", 24.8, 110.6, 0],
    # the way of the processions
    *[["statue", x, 113.8, 0] for x in (34.0, 50.0, 66.0, 82.0)], *[["candles", x, 116.6, N] for x in (36.0, 63.0, 80.0)], ["robes", 40.0, 113.31, S], ["ossuary", 58.0, 113.37, S], ["ossuary", 74.0, 113.37, S],
    ["altar", 48.0, 121.0, N], ["pew", 46.6, 118.6, 180], ["pew", 49.4, 118.6, 180], ["font", 70.0, 118.6, 0], ["monk", 68.4, 118.4, 55], ["monk", 71.6, 118.6, 300],
    # the torturers: each had a corner of his own
    ["wheel", 102.4, 105.8, 270], ["wheel", 112.6, 110.2, 270], ["wheel", 94.4, 96.4, 20], ["stretcher_bench", 101.0, 111.6, 80], ["stretcher_bench", 110.0, 101.2, 10], ["feet_up", 106.0, 112.8, 200], ["feet_up", 94.0, 108.6, 90], ["feet_up", 101.0, 98.2, 330],
    ["cage", 98.0, 108.8, 90], ["cage", 99.4, 109.8, 90], ["cauldron", 104.8, 109.0, 0], ["brazier", 97.8, 113.2, 0], ["brazier", 106.4, 98.8, 0], ["penance", 100.0, 117.7, N], ["penance", 110.0, 117.7, N], ["cage", 113.8, 100.0, 90], ["robes", 90.31, 101.6, E],
    # the choir below: they all look at the one who conducts
    ["organ", 105.6, 66.75, S], ["organ", 97.6, 66.75, S], ["pulpit", 101.6, 70.6, 0], *[["pew", x, z, 180] for x in (95.0, 108.2) for z in (77.0, 79.0)], *[["pew", x, z, 180] for x in (99.2, 104.0) for z in (81.4, 83.4)], *[["monk", x, z, 180] for x, z in ((99.4, 78.6), (103.8, 78.6), (98.8, 85.6), (104.6, 85.8))], ["candles", 98.6, 75.2, 0], ["candles", 104.6, 75.2, 0], ["shelf", 113.67, 81.0, W], ["shelf", 113.67, 74.4, W], ["statue", 91.4, 80.6, 0], ["bell", 110.6, 86.4, 0],
    # the hall of the offering
    ["offering", HX, HZ, 90], *[["candles", round(HX + 4.7 * sin(radians(a)), 2), round(HZ + 4.7 * cos(radians(a)), 2), 0] for a in range(36, 360, 72)], *[["worker_bows" if a % 80 else "medic_bows", round(HX + 6.6 * sin(radians(a)), 2), round(HZ + 6.6 * cos(radians(a)), 2), (a + 180) % 360] for a in (52, 75, 105, 128, 232, 255, 285, 308)],
    ["wheel", 46.0, 100.6, 90], ["wheel", 80.6, 93.0, 270], ["feet_up", 53.0, 85.4, 45], ["feet_up", 73.2, 85.4, 315], ["feet_up", 53.0, 107.0, 135], ["feet_up", 73.4, 107.0, 225], ["altar", 63.0, 111.2, N], ["cauldron", 56.0, 98.8, 0], ["skulls", 70.8, 90.0, 0], ["skulls", 55.4, 90.0, 0], ["skulls", 70.4, 102.0, 0], ["brazier", 58.0, 81.8, 0], ["brazier", 68.0, 81.8, 0], ["brazier", 48.0, 109.0, 0], ["brazier", 78.0, 109.0, 0], ["organ", 70.0, 111.25, N], ["coffin", 45.4, 88.0, 90], ["coffin", 80.8, 103.6, 90],
])

if __name__ == "__main__":
    m.save("cathedral", "Собор плоти", "forge", [4.8, 39.0, 0], legend, things, lights=lights, props=props, par=1100, air="embers",
           after=["Собор умолк. Под алтарём открылся ход.", "Оттуда тянет холодом: там лёд и старая шахта."])
