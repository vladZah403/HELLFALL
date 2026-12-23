"""Turns the sculptures of make_things.py into bodies of small cubes one can walk round:
python tools/make_solids.py [name ...]

data/solids/NAME.bin: for every frame its faces, packed (see scripts/world/solid.gd): 4 bytes of the length unpacked,
then zlib of: int32 number of corners, float32 x 3 places, uint8 x 4 colours (alpha: it glows), uint8 x 4 ways it faces.
"""
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import make_arms as arms
import make_things as things
from clay import BAYER, Clay, turn

OUT = things.OUT.parent.parent / "data/solids"
FINE = {"tank": 48, "hung": 56, "post": 64, "barrel": 64, "box": 56, "canister": 72, "brazier": 64, "med": 72, "ammo": 72}  # cubes to the metre, 88 for the rest
KEY = np.array((-0.45, 0.8, 0.4)) / np.linalg.norm((-0.45, 0.8, 0.4))
SIDES = [((1, 0, 0), ((1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0))), ((-1, 0, 0), ((0, 0, 1), (0, 0, 0), (0, 1, 0), (0, 1, 1))),
         ((0, 1, 0), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1))), ((0, -1, 0), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))),
         ((0, 0, 1), ((1, 0, 1), (0, 0, 1), (0, 1, 1), (1, 1, 1))), ((0, 0, -1), ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)))]


GUNS = ["gun_shotgun", "gun_rifle", "gun_lance", "gun_launcher", "gun_burner"]
LONG = 1.15  # metres: a weapon that lies there is larger than in the hand, one sees it from afar


def weapon(name):
    """One of the weapons of tools/heavy.py, in the middle of its place and standing on nothing."""
    c = Clay(arms.shades())
    arms.guns.GUNS[name[4:]]["build"](arms.Mirrored(c, {}), 0)
    ends = [(np.asarray(m), r) for (m, r), part in zip(c.balls, c.parts) if part[2] != "paint"]
    p = np.stack(np.meshgrid(*[np.arange(min(m[k] - r for m, r in ends), max(m[k] + r for m, r in ends), 0.012) for k in range(3)], indexing="ij"), -1).reshape(-1, 3)
    p = p[np.concatenate([c.field(part, 0.008)[0] for part in np.array_split(p, len(p) // 60000 + 1)]) < 0.004]
    low, high = p.min(0), p.max(0)
    k = LONG / (high[2] - low[2])
    mid = np.array(((low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2))
    c.parts = [((lambda f: lambda q: f(q / k + mid) * k)(f), m, kind) for f, m, kind in c.parts]
    c.balls = [((np.asarray(m) - mid) * k, r * k) for m, r in c.balls]
    return c


def faces(name, f, word):
    c, melt, cube = Clay(things.PAINT), 0.03, 1.0 / FINE.get(name, 88)
    if name in GUNS:
        c, melt, cube = weapon(name), 0.012, 1.0 / 80
    else:
        f(c, *word, **({"solid": True} if name == "tank" else {}))
        if name.startswith("medkit"):  # the cross on every side
            k = 1.0 if name == "medkit" else 0.72
            for way, far in ((90, 0.27 * k), (180, 0.12), (270, 0.27 * k)):
                with c.put(turn("y", way), (0, 0, 0)):
                    for half in ((0.032 * k, 0.1 * k, 0.012), (0.1 * k, 0.032 * k, 0.012)):
                        c.box((0, 0.155 * k, far), half if way == 180 else (half[0] * 0.75, half[1], half[2]), "green", edge=0.003)
    solid = [(m, r) for (m, r), part in zip(c.balls, c.parts) if part[2] != "paint"]
    low = np.min([np.asarray(m) - r for m, r in solid], axis=0)
    high = np.max([np.asarray(m) + r for m, r in solid], axis=0)
    low[1] = 0.0
    a, b = np.floor(low / cube).astype(int) - 1, np.ceil(high / cube).astype(int) + 2
    a[1] = 0
    n = b - a
    grid = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3)
    mid = (grid + a + 0.5) * cube
    d = np.concatenate([c.field(part, melt)[0] for part in np.array_split(mid, max(1, len(mid) // 60000))])
    full = np.pad((d < cube * 0.3).reshape(n), 1)
    corners, sides, whose = [], [], []
    for way, quad in SIDES:
        seen = full & ~np.roll(full, tuple(-k for k in way), (0, 1, 2))
        cells = np.argwhere(seen) - 1
        if way == (0, -1, 0):
            cells = cells[cells[:, 1] > 0]  # nobody sees what it stands on
        corners.append((cells[:, None] + np.array(quad)[None] + a) * cube)
        sides.append(np.tile(np.array(way, float), (len(cells), 1)))
        whose.append(cells)
    corners, sides, cells = np.concatenate(corners), np.concatenate(sides), np.concatenate(whose)
    p = (cells + a + 0.5) * cube
    e = 0.006

    def field(q):
        return np.concatenate([c.field(part, melt)[0] for part in np.array_split(q, max(1, len(q) // 60000))])

    g = np.stack([field(p + np.eye(3)[k] * e) - field(p - np.eye(3)[k] * e) for k in range(3)], 1)
    g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
    q = p - g * field(p)[:, None]  # on the true surface
    mat = c.painted(q, c.field(q, melt)[1])
    bend = np.clip((sum(field(q + s * np.eye(3)[k] * 0.012) for k in range(3) for s in (1, -1)) - 6 * field(q)) / 0.012 * 0.4, -0.4, 0.4)
    room = np.clip(field(q + g * 0.09) / 0.09, 0, 1)
    shade = 0.33 + 0.26 * np.clip(g @ KEY, 0, 1) + 0.1 * np.clip(g[:, 1], 0, 1) + 0.2 * bend
    shade = shade * (0.45 + 0.55 * room) + 0.03 * np.sin(q[:, 0] * 41 + 2 * np.sin(q[:, 1] * 23)) * np.sin(q[:, 1] * 37 + 2 * np.sin(q[:, 2] * 29))
    color = np.zeros((len(p), 4), "uint8")
    grain = BAYER[(cells[:, 0] + cells[:, 2]) % 4, cells[:, 1] % 4]
    for k, ramp in enumerate(c.ramps):
        on = mat == k
        s = np.maximum(shade[on], 0.62) if c.glows[k] else shade[on]
        color[on, :3] = ramp[np.clip(np.floor(s * len(ramp) + grain[on] * 0.4), 0, len(ramp) - 1).astype(int)]
        color[on, 3] = 255 if c.glows[k] else 0
    facing = g * 0.75 + sides * 0.4  # round, but one sees the cubes
    facing /= np.linalg.norm(facing, axis=1)[:, None]
    facing = np.concatenate([np.round(facing * 127.5 + 127.5), np.full((len(p), 1), 255)], 1).astype("uint8")
    return struct.pack("<i", len(p) * 4) + corners.astype("<f4").tobytes() + np.repeat(color, 4, 0).tobytes() + np.repeat(facing, 4, 0).tobytes(), len(p)


def solid(name):
    done = [faces(name, f, word) for f, *word in (things.THINGS[name][1] if name in things.THINGS else [(None,)])]
    raw = struct.pack("<i", len(done)) + b"".join(d[0] for d in done)
    return name, struct.pack("<i", len(raw)) + zlib.compress(raw, 9), [d[1] for d in done]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for name, data, counts in pool.map(solid, [n for n in [*things.THINGS, *GUNS] if n not in ("charge",) and (len(sys.argv) < 2 or n in sys.argv[1:])]):
            (OUT / f"{name}.bin").write_bytes(data)
            print(name, counts, len(data) // 1024, "KB")
