"""Builds data/levels/arena.json, the pit for the waves: python tools/make_arena.py"""
from level_kit import Map

m = Map(42, 38)
rect = m.rect
SAND = {"ceil_tex": "sky", "ceil": 9, "wall": "wall_rock", "floor_tex": "floor_sand", "riser": "wall_rock", "fx": "storm"}
IRON = {**SAND, "floor_tex": "floor_iron", "riser": "wall_hazard"}

legend = {
    "#": {"solid": True},
    "H": {"solid": True, "wall": "wall_furnace"},
    "p": {"floor": 0, "light": [1.1, 0.88, 0.78], **SAND},
    "f": {"floor": 0, "light": [1.4, 1.08, 0.82], **{**SAND, "floor_tex": "floor_iron"}},
    "1": {"floor": 0.5, "light": [0.95, 0.8, 0.7], **IRON},
    "2": {"floor": 1.0, "light": [1.15, 1.0, 0.86], **IRON},
    "S": {"stairs": {"dir": "z-", "from": 0, "to": 2}, "light": [0.9, 0.76, 0.68], **{**SAND, "riser": "riser"}},
    "s": {"stairs": {"dir": "z+", "from": 0, "to": 2}, "light": [0.9, 0.76, 0.68], **{**SAND, "riser": "riser"}},
    "R": {"floor": 2, "light": [1.15, 0.94, 0.82], **IRON},
    "~": {"floor": -0.4, "light": [1.3, 0.7, 0.3], "hurt": 12, **{**SAND, "floor_tex": "slag", "fx": "pulse"}},
    "g": {"floor": 0, "ceil": 3, "light": [1.0, 0.4, 0.3], "fx": "pulse", "wall": "wall_girder", "floor_tex": "floor_grate"},
    "*": {"floor": 0, "light": [1.3, 1.0, 0.6], "throw": 10.5, **{**SAND, "floor_tex": "floor_pad"}},
    "c": {"floor": 1.0, "light": [0.9, 0.76, 0.68], **{**SAND, "floor_tex": "crate", "riser": "crate"}},
}

rect("p", 6, 6, 35, 31)
rect("f", 18, 9, 23, 28)
rect("1", 17, 15, 24, 22)  # the raised middle
rect("2", 18, 16, 23, 21)
for x in (12, 28):  # four pillars
    for z in (12, 24):
        rect("H", x, z, x + 1, z + 1)
rect("~", 8, 17, 11, 20)
rect("~", 30, 17, 33, 20)
rect("R", 6, 6, 11, 8)  # ledges in two corners, a way up from below and a jump down
rect("s", 6, 9, 7, 9)
rect("S", 6, 9, 7, 12)
rect("R", 30, 29, 35, 31)
rect("s", 34, 25, 35, 28)
for x, z in ((15, 10), (26, 27), (15, 28), (27, 9)):
    rect("c", x, z, x, z)
for x, z in ((10, 11), (30, 25), (15, 13), (25, 23)):  # plates that throw one up: to the ledges, over the middle
    rect("*", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((19, 2, 22, 5), (19, 32, 22, 35), (2, 22, 5, 25), (36, 12, 39, 15)):  # the gates
    rect("g", x0, z0, x1, z1)

things = [["gate", x, z] for x, z in ((20.0, 3.4), (22.0, 3.4), (20.0, 34.6), (22.0, 34.6), (3.4, 23.0), (3.4, 25.0), (38.6, 13.0), (38.6, 15.0))]
things += [["supply", x, z] for x, z in ((20.0, 18.0), (22.0, 18.0), (20.0, 20.0), (22.0, 20.0), (8.0, 7.4), (10.4, 7.4), (31.4, 30.4), (33.6, 30.4),
                                         (7.4, 29.6), (10.0, 30.4), (34.4, 7.4), (31.4, 7.4), (14.6, 19.0), (27.4, 19.0))]
things += [["canister", x, z] for x, z in ((15.4, 7.0), (26.6, 7.0), (7.0, 15.6), (34.8, 22.4), (15.6, 30.6), (26.4, 30.4), (11.6, 28.0), (30.6, 10.0))]
things += [["barrel", x, z] for x, z in ((12.5, 6.5), (29.0, 30.6), (35.0, 19.0), (7.0, 21.6), (24.6, 13.0), (17.0, 24.6))]
things += [["brazier", x, z] for x, z in ((16.6, 14.6), (25.4, 14.6), (16.6, 23.4), (25.4, 23.4))]
things += [["bones", x, z] for x, z in ((9.0, 25.0), (32.0, 13.0), (19.0, 29.0), (23.6, 8.0), (13.4, 20.0))]
things += [["shop", 21.0, 18.8]]
things += [["med", 21.0, 30.6], ["ammo", 21.0, 7.0]]

m.save("arena", "Арена: яма", "forge", [21.0, 24.6, -90], legend, things, air="embers")
