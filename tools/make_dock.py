"""Builds data/levels/dock.json, the loading dock of Sector Zero: python tools/make_dock.py

The map is painted with rectangles, a letter per cell of 1 m. The result is a
plain text map: after this it can also be edited by hand.
"""
import json
from pathlib import Path

W, H = 42, 35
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
    "x": {"floor": 1.1, "ceil": 8, "light": 0.85, "riser": "wall_hazard", "floor_tex": "floor_lift"},
    "X": {"floor": 2.0, "ceil": 8, "light": 0.95, "riser": "wall_metal", "floor_tex": "floor_lift"},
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
for z in range(26, 30):
    grid[z][38] = "P"

level = {
    "title": "Сектор Ноль: погрузочный док",
    "start": [3.5, 25.8, 0],
    "legend": legend,
    "rows": ["".join(r) for r in grid],
    "things": [
        ["canister", 8.5, 23.0], ["canister", 28.0, 29.6], ["canister", 28.8, 30.2], ["canister", 29.4, 29.4],
        ["canister", 36.6, 29.4], ["canister", 33.5, 10.0], ["canister", 34.3, 10.4], ["canister", 26.5, 20.2],
        ["canister", 11.0, 9.0], ["canister", 15.6, 12.6], ["canister", 25.0, 17.2], ["canister", 21.4, 30.6],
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
