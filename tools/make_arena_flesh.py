"""Builds data/levels/arena_flesh.json, waves under the vaults of the cathedral: python tools/make_arena_flesh.py"""
from level_kit import AMBER, Map
from make_cathedral import BLOOD, FLESH, NAVE, vault

m = Map(46, 40)
rect = m.rect
legend = {
    "#": {"solid": True},
    "P": {"solid": True, "wall": "wall_nave"},
    "N": {"floor": 0, "ceil": 11, "light": [0.95, 0.84, 0.9], **NAVE},
    "h": {"floor": 0.5, "ceil": 11, "light": [1.1, 0.85, 0.76], **FLESH},
    "H": {"floor": 1.0, "ceil": 11, "light": [1.25, 1.0, 0.85], **NAVE},
    "i": {"floor": -0.5, "ceil": 11, **BLOOD},
    "s": {"stairs": {"dir": "z-", "from": 0, "to": 2.4}, "ceil": 11, "light": 0.95, **{**NAVE, "riser": "riser"}},
    "z": {"stairs": {"dir": "z+", "from": 0, "to": 2.4}, "ceil": 11, "light": 0.95, **{**NAVE, "riser": "riser"}},
    "u": {"floor": 2.4, "ceil": 11, "light": [1.0, 0.92, 1.05], **NAVE},
    "*": {"floor": 0, "ceil": 11, "light": [1.2, 0.9, 0.5], "throw": 9.5, "riser": "wall_hazard", "floor_tex": "floor_pad", "wall": "wall_nave"},
    "g": {"floor": 0, "ceil": 3, "light": [1.0, 0.36, 0.3], "fx": "pulse", "wall": "wall_flesh", "floor_tex": "floor_nave"},
}

rect("N", 6, 6, 39, 33)
for x in (13, 30):  # two channels of blood, each with two ways over it
    rect("i", x, 11, x + 2, 28)
    for z in (15, 22):
        rect("N", x, z, x + 2, z + 2)
rect("h", 19, 16, 26, 23)
rect("H", 21, 18, 24, 21)
for x in (18, 26):
    for z in (11, 27):
        rect("P", x, z, x + 1, z + 1)
rect("u", 6, 6, 12, 8)
rect("s", 6, 9, 7, 13)
rect("u", 33, 31, 39, 33)
rect("z", 38, 26, 39, 30)
for x, z in ((14, 7), (30, 31), (22, 13), (22, 25)):
    rect("*", x, z, x + 1, z + 1)
for x0, z0, x1, z1 in ((21, 2, 24, 5), (21, 34, 24, 37), (2, 20, 5, 23), (40, 16, 43, 19)):
    rect("g", x0, z0, x1, z1)

things = [["gate", x, z] for x, z in ((22.0, 3.4), (24.0, 3.4), (22.0, 36.6), (24.0, 36.6), (3.4, 21.0), (3.4, 23.0), (42.6, 17.0), (42.6, 19.0))]
things += [["shop", 23.0, 19.0]]
things += [["supply", x, z] for x, z in ((20.4, 20.0), (25.8, 20.0), (22.0, 22.8), (24.0, 22.8), (8.0, 7.4), (10.6, 7.4), (35.0, 32.4), (37.4, 32.4),
                                         (7.4, 31.6), (10.0, 32.4), (38.4, 7.4), (35.4, 7.4), (10.6, 20.0), (35.4, 20.0))]
things += [["statue", x, z] for x, z in ((17.6, 6.7), (28.4, 6.7), (17.6, 33.2), (28.4, 33.2), (6.7, 17.0), (39.2, 23.4), (6.7, 27.0), (39.2, 12.6))]
things += [["barrel", x, z] for x, z in ((16.8, 9.6), (29.0, 30.0), (36.6, 27.4), (9.4, 12.4))]
things += [["canister", x, z] for x, z in ((26.0, 7.0), (20.0, 33.0), (38.8, 9.6), (7.2, 29.4))]
things += [["brazier", x, z] for x, z in ((19.6, 16.6), (26.4, 16.6), (19.6, 23.4), (26.4, 23.4), (11.4, 14.2), (34.6, 25.8))]
things += [["bones", x, z] for x, z in ((9.0, 25.0), (36.0, 14.0), (23.0, 30.0), (28.6, 21.0))]
things += [["hung", x, z] for x, z in ((17.4, 14.6), (28.6, 25.4), (10.0, 18.6), (35.6, 21.8))]
things += [["med", 19.8, 6.8], ["ammo", 26.2, 33.2]]
lights = [{"at": [x, 3.4, z], "color": AMBER, "power": 15, "reach": 12, "fx": "fire", "halo": 1.8} for x, z in ((10.0, 11.0), (36.0, 11.0), (10.0, 28.6), (36.0, 28.6))]
lights += [{"at": [23.0, 8.6, 20.0], "color": "ff7a4a", "power": 30, "reach": 16, "halo": 2.6}]
lights += [{"at": [x, 3.0, z], "color": "8a6cff", "power": 12, "reach": 12, "halo": 1.6} for x, z in ((23.0, 9.0), (23.0, 31.0), (8.0, 20.0), (38.0, 20.0))]
props = [vault([6, 6, 40, 34], 6.9, 10.8, [6, 12.5, 19, 27, 33.5, 40])]  # from wall to wall, its ribs rest on the pillars

if __name__ == "__main__":
    m.save("arena_flesh", "Арена: алтарь", "forge", [23.0, 25.0 - 1.4, -90], legend, things, lights=lights, props=props, air="embers")
