"""A plan of a level from above and how much room there is: python tools/level_map.py lab [OUT.png]

Colour is height (blue low, white 0, orange high), yellow doors, green what hurts,
red dots monsters, black solid. The table: open floor, floor per monster, and how
wide the room is where the monsters stand (the widest circle between walls).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MONSTERS = set(json.loads((ROOT / "data/enemies.json").read_text(encoding="utf-8")))


def load(name):
    d = json.loads((ROOT / f"data/levels/{name}.json").read_text(encoding="utf-8"))
    rows = d["rows"]
    h, w = len(rows), len(rows[0])
    height, solid, door, hurt = np.zeros((h, w)), np.zeros((h, w), bool), np.zeros((h, w), bool), np.zeros((h, w), bool)
    for z, row in enumerate(rows):
        for x, c in enumerate(row):
            k = d["legend"][c]
            solid[z, x] = bool(k.get("solid"))
            door[z, x] = "door" in k
            hurt[z, x] = "hurt" in k
            height[z, x] = (k["stairs"]["from"] + k["stairs"]["to"]) / 2 if "stairs" in k else k.get("floor", 0)
    return d, height, solid, door, hurt


def width(solid):
    """For every cell the widest circle that fits between the walls and holds the cell, metres."""
    zs, xs = np.nonzero(solid)
    out = np.zeros(solid.shape)
    for z, x in zip(*np.nonzero(~solid)):
        out[z, x] = 2 * np.sqrt(((np.maximum(abs(zs - z) - 0.5, 0)) ** 2 + (np.maximum(abs(xs - x) - 0.5, 0)) ** 2).min())
    best = np.zeros(solid.shape)
    gz, gx = np.mgrid[: solid.shape[0], : solid.shape[1]]
    for z, x in zip(*np.nonzero(~solid)):
        r = out[z, x]
        z0, z1, x0, x1 = max(0, int(z - r / 2)), int(z + r / 2) + 1, max(0, int(x - r / 2)), int(x + r / 2) + 1
        part = best[z0:z1, x0:x1]
        near = (gz[z0:z1, x0:x1] - z) ** 2 + (gx[z0:z1, x0:x1] - x) ** 2 <= r * r / 4
        part[near] = np.maximum(part[near], r)
    return np.where(solid, 0, best)


def numbers(name):
    d, height, solid, door, hurt = load(name)
    wide = width(solid | door)
    foes = [t for t in d["things"] if t[0] in MONSTERS]
    at = np.array([wide[int(t[2]), int(t[1])] for t in foes] or [0])
    floor = int((~solid & ~door).sum())
    around = [sum(1 for o in foes if (o[1] - t[1]) ** 2 + (o[2] - t[2]) ** 2 < 144) for t in foes]
    print(f"{name:10} {solid.shape[1]}x{solid.shape[0]} floor {floor:5} m2, monsters {len(foes):3}, {floor / max(1, len(foes)):5.0f} m2 each, "
          f"in places wider than 8 m: {(wide > 8).sum() / floor:4.0%}, widest {wide.max():4.1f} m, monsters in a place under 5 m: {(at < 5).mean():4.0%}, within 12 m: {np.mean(around or [0]):.1f}")


def draw(name, out, s=14):
    d, height, solid, door, hurt = load(name)
    h, w = solid.shape
    im = Image.new("RGB", (w * s, h * s), "black")
    p = ImageDraw.Draw(im)
    for z in range(h):
        for x in range(w):
            if solid[z, x]:
                continue
            y = height[z, x]
            c = (225, 200, 60) if door[z, x] else (70, 190, 90) if hurt[z, x] else (225, int(max(90, 215 - y * 32)), int(max(20, 215 - y * 60))) if y > 0 else (int(max(50, 215 + y * 40)), int(max(80, 215 + y * 32)), 225)
            p.rectangle([x * s, z * s, x * s + s - 1, z * s + s - 1], fill=c, outline=tuple(v * 9 // 10 for v in c))
    for t in d["things"]:
        x, z = t[1] * s, t[2] * s
        r, c = (5, "red") if t[0] in MONSTERS else (4, "magenta") if t[0].startswith(("key", "gun", "checkpoint")) else (2, "black")
        p.ellipse([x - r, z - r, x + r, z + r], fill=c)
    for i in range(0, max(w, h), 10):
        p.text((i * s + 2, 0), str(i), fill="cyan")
        p.text((0, i * s + 2), str(i), fill="cyan")
    x, _, z = (d["start"][0], 0, d["start"][1])
    p.ellipse([x * s - 7, z * s - 7, x * s + 7, z * s + 7], fill="blue")
    im.save(out)


if __name__ == "__main__":
    names = [sys.argv[1]] if len(sys.argv) > 1 else ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell", "arena", "arena_ice", "arena_flesh"]
    for n in names:
        numbers(n)
    if len(sys.argv) > 2:
        draw(names[0], sys.argv[2])
