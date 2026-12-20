"""Builds data/levels/dock.json, the loading dock of Sector Zero: python tools/make_dock.py

The map is painted with rectangles, a letter per cell of 1 m. The result is a
plain text map: after this it can also be edited by hand.
"""
import json
from pathlib import Path

W, H = 62, 52
grid = [["#"] * W for _ in range(H)]


def rect(letter, x0, z0, x1, z1):
    """Both corners included."""
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            grid[z][x] = letter


legend = {
    "#": {"solid": True},
    "T": {"solid": True, "wall": "wall_tech"},
    "H": {"solid": True, "wall": "wall_hazard"},
    "P": {"solid": True, "wall": "wall_pipes"},
    # the start room
    "a": {"floor": 0, "ceil": 3.5, "light": 0.8, "wall": "wall_block"},
    "b": {"floor": 0, "ceil": 3.5, "light": 1.15, "wall": "wall_block", "ceil_tex": "ceil_lamp"},
    "D": {"floor": 0, "door": {"to": 2.6, "speed": 4, "wait": 3.5}, "light": 0.8, "wall": "wall_metal",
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
rect("y", 17, 37, 33, 47)
rect("Y", 20, 40, 21, 42)
rect("Y", 29, 40, 30, 42)
for x, z in ((20, 45), (30, 45), (25, 41)):
    rect("H", x, z, x, z)
rect("z", 22, 46, 28, 49)
rect("e", 24, 48, 26, 49)

level = {
    "title": "Сектор Ноль: погрузочный док",
    "start": [3.5, 25.8, 0],
    "legend": legend,
    "rows": ["".join(r) for r in grid],
    "things": [
        ["canister", 8.5, 23.0], ["canister", 28.0, 29.6], ["canister", 28.8, 30.2], ["canister", 29.4, 29.4],
        ["canister", 33.5, 10.0], ["canister", 34.3, 10.4], ["canister", 26.5, 20.2],
        ["canister", 11.0, 9.0], ["canister", 25.0, 17.2], ["canister", 21.4, 30.6],
        ["canister", 45.4, 23.6], ["canister", 52.6, 25.2], ["canister", 53.4, 25.6], ["canister", 57.6, 16.0],
        ["canister", 18.0, 43.0], ["canister", 18.8, 43.6], ["canister", 32.4, 43.0], ["canister", 32.0, 44.0],
        # the start and the corridor
        ["crawler", 16.5, 25.5, 180], ["medkit_small", 2.6, 28.6], ["shells", 8.6, 28.5],
        ["armor", 4.5, 18.2], ["shells", 7.0, 18.2], ["bullets", 7.6, 19.4],
        # the hall
        ["crawler", 24.0, 29.0, 180], ["crawler", 31.0, 17.0, 180], ["crawler", 34.0, 25.0, 180], ["shooter", 30.0, 12.0, 90],
        ["shooter", 23.0, 12.0, 90], ["gun_shotgun", 37.0, 31.0], ["shells", 36.5, 29.6], ["medkit_small", 36.5, 22.6],
        ["shells", 19.5, 30.5], ["bullets", 27.5, 24.5],
        # the gallery and the alarm room
        ["hunter", 35.5, 11.0, 180], ["medkit", 24.0, 9.8], ["key_red", 11.0, 11.0], ["gun_rifle", 13.5, 9.2],
        ["crawler", 15.5, 9.0, 0], ["crawler", 15.5, 12.8, 0], ["bullets", 10.8, 13.0], ["crawler", 12.6, 23.0, -90],
        # behind the pipes
        ["medkit", 40.5, 28.0], ["cells", 40.5, 29.8], ["shells", 41.3, 28.8],
        # the store
        ["crawler", 47.5, 25.0, 180], ["crawler", 46.0, 31.0, 180], ["shooter", 52.0, 21.5, 180], ["hunter", 57.0, 19.0, 180],
        ["shooter", 50.5, 27.8, 180], ["crawler", 53.0, 31.5, 180], ["hunter", 45.0, 16.2, 90], ["brute", 56.8, 35.6, -90],
        ["gun_lance", 52.6, 21.0], ["key_blue", 56.8, 37.6], ["medkit", 57.8, 28.0], ["shells", 43.8, 32.8], ["bullets", 50.6, 16.0],
        ["cells", 57.8, 24.0], ["medkit_small", 43.8, 15.8], ["shells", 55.6, 37.8],
        ["armor", 47.0, 36.8], ["medkit", 49.6, 36.8], ["cells", 48.4, 36.8],
        # the last fight
        ["shooter", 18.5, 46.5, -60], ["shooter", 32.5, 46.5, -120], ["hunter", 22.0, 44.0, -90], ["hunter", 29.0, 44.0, -90],
        ["crawler", 19.0, 39.0, 0], ["crawler", 32.0, 39.0, 180], ["brute", 25.5, 45.0, -90], ["shooter", 25.5, 47.2, -90],
        ["medkit", 17.8, 37.8], ["medkit", 33.0, 37.8], ["shells", 17.8, 41.0], ["cells", 33.2, 41.0], ["bullets", 25.5, 43.4],
    ],
}

out = Path(__file__).resolve().parent.parent / "data/levels/dock.json"
out.parent.mkdir(parents=True, exist_ok=True)
text = json.dumps({k: v for k, v in level.items() if k not in ("legend", "rows", "things")}, ensure_ascii=False)[:-1]
text += ',\n"legend": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in legend.items()) + "\n},\n"
text += '"rows": [\n' + ",\n".join("  " + json.dumps(r) for r in level["rows"]) + "\n],\n"
text += '"things": [\n' + ",\n".join("  " + json.dumps(t) for t in level["things"]) + "\n]}\n"
json.loads(text)
out.write_text(text, encoding="utf-8", newline="\n")
print("\n".join(level["rows"]))
