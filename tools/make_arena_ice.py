"""Builds data/levels/arena_ice.json, waves on a frozen lake: python tools/make_arena_ice.py"""
from level_kit import AMBER, BLUE, Map
from make_mine import CAVE, SNOW, THIN

m = Map(44, 38)
rect = m.rect
OPEN = {**THIN, **SNOW, "floor_tex": "floor_thin", "header": "wall_ice", "ceil": 9}
legend = {
    "#": {"solid": True},
    "H": {"solid": True, "wall": "wall_ice"},
    "S": {"floor": 0, "ceil": 9, "light": [0.85, 0.94, 1.08], **SNOW},
    "i": {"floor": 0, "ceil": 9, "light": [0.75, 0.9, 1.1], **{**SNOW, "floor_tex": "floor_ice"}},
    "p": OPEN, "q": {**OPEN, "light": [0.5, 0.78, 0.96]},
    "I": {"floor": 0.4, "ceil": 9, "light": [1.0, 1.08, 1.15], **SNOW},
    "s": {"stairs": {"dir": "z-", "from": 0, "to": 2}, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "z": {"stairs": {"dir": "z+", "from": 0, "to": 2}, "ceil": 9, "light": [0.8, 0.9, 1.05], **SNOW},
    "R": {"floor": 2, "ceil": 9, "light": [0.9, 1.0, 1.12], **SNOW},
    "k": {"floor": 0.95, "ceil": 9, "light": [0.8, 0.9, 1.0], **{**SNOW, "floor_tex": "crate", "riser": "crate"}},
    "*": {"floor": 0, "ceil": 9, "light": [1.3, 1.0, 0.6], "throw": 10.5, **{**SNOW, "floor_tex": "floor_pad"}},
    "g": {"floor": 0, "ceil": 3, "light": [0.4, 0.6, 1.1], "fx": "pulse", "wall": "wall_girder", "floor_tex": "floor_grate"},
}

rect("S", 6, 6, 37, 31)
rect("i", 12, 11, 31, 26)
for x in range(6):  # the thin ice, in squares that break one by one
    for z in range(4):
        rect("pq"[(x + z) % 2], 13 + x * 3, 13 + z * 3, 15 + x * 3, 15 + z * 3)
rect("I", 19, 16, 24, 21)
rect("R", 6, 6, 12, 8)
rect("s", 6, 9, 7, 12)
rect("R", 31, 29, 37, 31)
rect("z", 36, 25, 37, 28)
for x0, z0, x1, z1 in ((9, 14, 10, 16), (33, 20, 34, 22), (15, 8, 17, 9), (26, 28, 28, 29)):
    rect("H", x0, z0, x1, z1)
for x, z in ((28, 9), (15, 28), (9, 24), (33, 12)):
    rect("k", x, z, x, z)
for x, z in ((14, 6), (28, 30)):
    rect("*", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((20, 2, 23, 5), (20, 32, 23, 35), (2, 18, 5, 21), (38, 14, 41, 17)):
    rect("g", x0, z0, x1, z1)

things = [["gate", x, z] for x, z in ((21.0, 3.4), (23.0, 3.4), (21.0, 34.6), (23.0, 34.6), (3.4, 19.0), (3.4, 21.0), (40.6, 15.0), (40.6, 17.0))]
things += [["shop", 21.9, 17.0]]
things += [["supply", x, z] for x, z in ((20.0, 19.0), (23.8, 19.0), (20.0, 21.0), (23.8, 21.0), (8.0, 7.4), (10.6, 7.4), (32.6, 30.4), (35.0, 30.4),
                                         (7.4, 29.6), (10.0, 30.4), (36.4, 7.4), (33.4, 7.4), (11.0, 19.0), (33.0, 17.6))]
things += [["crystal", x, z] for x, z in ((6.7, 14.4), (37.2, 19.6), (12.4, 30.8), (30.6, 6.7), (17.6, 10.4), (26.0, 27.4))]
things += [["canister", x, z] for x, z in ((18.6, 6.8), (25.4, 6.8), (18.4, 31.2), (25.6, 31.2), (6.9, 24.6), (37.0, 23.6))]
things += [["barrel", x, z] for x, z in ((9.0, 11.6), (34.6, 26.0), (30.0, 24.6 + 3.6), (16.0, 26.9 + 1.6))]
things += [["brazier", x, z] for x, z in ((19.4, 16.6), (24.4, 16.6), (19.4, 21.4), (24.4, 21.4))]
things += [["bones", x, z] for x, z in ((8.6, 27.6), (35.0, 9.6), (22.0, 29.0), (24.0, 8.6))]
things += [["med", 19.0, 31.4], ["ammo", 25.0, 31.4 - 24.8 + 2.2]]
lights = [{"at": [x, 2.4, z], "color": AMBER, "power": 2.5, "reach": 6, "fx": "fire", "halo": 1.6} for x, z in ((19.4, 16.6), (24.4, 21.4))]
lights += [{"at": [x, 1.8, z], "color": BLUE, "power": 10, "reach": 12, "halo": 2.0} for x, z in ((21.9, 4.6), (21.9, 33.4), (4.6, 19.9), (39.4, 15.9))]

if __name__ == "__main__":
    m.save("arena_ice", "Арена: мёртвое озеро", "ice", [22.0, 24.0, -90], legend, things, lights=lights, air="snow")
