"""Turns the sculptures of make_things.py into bodies of small cubes one can walk round:
python tools/make_solids.py [name ...]

data/solids/NAME.bin: for every frame its faces, packed (see scripts/world/solid.gd): 4 bytes of the length unpacked,
then zlib of: int32 number of corners, float32 x 3 places, uint8 x 4 colours (alpha: it glows), uint8 x 4 ways it faces.
"""
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np

import make_things as things
from clay import BAYER, Clay, turn

OUT = things.OUT.parent.parent / "data/solids"
FINE = {"tank": 48, "hung": 56, "post": 64, "barrel": 64, "box": 56, "canister": 72, "brazier": 64, "med": 72, "ammo": 72, "console": 64, "terminal": 64, "shop": 64, "bottle": 64, "statue": 52, "crystal": 52,
        "locker": 48, "generator": 48, "pallet": 44, "bed": 48, "rack": 48, "cart": 48, "coffin": 44, "cocoon": 48, "gurney": 52, "overturned": 44, "vendor": 48, "jars": 56, "extinguisher": 72, "body_bag": 50,
        **{n: 58 for n in things.THINGS if n.startswith(("soldier_", "doctor_"))}}  # cubes to the metre, 88 for the rest
KEY = np.array((-0.45, 0.8, 0.4)) / np.linalg.norm((-0.45, 0.8, 0.4))
SIDES = [((1, 0, 0), ((1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0))), ((-1, 0, 0), ((0, 0, 1), (0, 0, 0), (0, 1, 0), (0, 1, 1))),
         ((0, 1, 0), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1))), ((0, -1, 0), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))),
         ((0, 0, 1), ((1, 0, 1), (0, 0, 1), (0, 1, 1), (1, 1, 1))), ((0, 0, -1), ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)))]


GUNS = ["gun_shotgun", "gun_rifle", "gun_lance", "gun_launcher", "gun_burner"]
LONG = 1.15  # metres: a weapon that lies there is larger than in the hand, one sees it from afar


def weapon(name):
    """One of the weapons of tools/blender, in cubes: it is seen from six sides, every point goes into its cube."""
    import make_steel as steel
    with ThreadPoolExecutor(3) as pool:
        views = list(pool.map(lambda way: steel.seen_from(name[4:], way, 420), steel.WAYS))
    p, colour, n, kind, open_ = (np.concatenate(q) for q in zip(*[(p[on], got["C"][on], got["N"][on], got["S"][on][:, 1], got["O"][on][:, 0]) for got, on, p in views]))
    low, high = p.min(0), p.max(0)
    k, cube = LONG / (high[2] - low[2]), 1.0 / 80
    p = (p - ((low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2)) * k - n * cube * 0.3
    c = np.floor(p / cube).astype(int)
    a = c.min(0) - 1
    a[1] = 0
    c[:, 1] = np.maximum(c[:, 1], 0)
    size = c.max(0) - a + 2
    at = np.ravel_multi_index((c - a).T, size)
    many = np.bincount(at, minlength=size.prod())
    mean = lambda v: np.stack([np.bincount(at, v[:, q], size.prod()) for q in range(v.shape[1])], 1) / np.maximum(many, 1)[:, None]  # noqa: E731
    shell = np.pad((many > 0).reshape(size), 1)
    out = np.zeros(shell.shape, bool)
    out[0], out[-1], out[:, -1], out[:, :, 0], out[:, :, -1] = True, True, True, True, True
    while True:  # what the air outside reaches; the rest is solid
        more = out.copy()
        for q in range(3):
            more |= np.roll(out, 1, q) | np.roll(out, -1, q)
        more &= ~shell
        if (more == out).all():
            break
        out = more
    full = ~out
    full[:, 0] = False
    colour, n, light = mean(colour), mean(n), mean(np.stack([open_, kind > 1.5], 1))
    corners, sides, whose = [], [], []
    for way, quad in SIDES:
        cells = np.argwhere(full & np.roll(out, tuple(-q for q in way), (0, 1, 2))) - 1
        if way == (0, -1, 0):
            cells = cells[cells[:, 1] > 0]
        corners.append((cells[:, None] + np.array(quad)[None] + a) * cube)
        sides.append(np.tile(np.array(way, float), (len(cells), 1)))
        whose.append(cells)
    corners, sides, cells = np.concatenate(corners), np.concatenate(sides), np.concatenate(whose)
    of = np.ravel_multi_index(cells.T, size)
    g = n[of] / np.maximum(np.linalg.norm(n[of], axis=1), 1e-6)[:, None]
    shade = (0.75 + 0.45 * np.clip(g @ KEY, 0, 1) + 0.15 * np.clip(g[:, 1], 0, 1)) * (0.45 + 0.55 * light[of, 0])
    glows = light[of, 1] > 0.5
    color = np.zeros((len(of), 4), "uint8")
    color[:, :3] = np.clip(np.where(glows[:, None], colour[of], colour[of] ** 0.75 * shade[:, None]) * 255, 0, 255)
    color[:, 3] = np.where(glows, 255, 0)
    facing = g * 0.75 + sides * 0.4
    facing /= np.linalg.norm(facing, axis=1)[:, None]
    facing = np.concatenate([np.round(facing * 127.5 + 127.5), np.full((len(of), 1), 255)], 1).astype("uint8")
    return struct.pack("<i", len(of) * 4) + corners.astype("<f4").tobytes() + np.repeat(color, 4, 0).tobytes() + np.repeat(facing, 4, 0).tobytes(), len(of)


def faces(name, f, word):
    if name in GUNS:
        return weapon(name)
    c, melt, cube = Clay(things.PAINT), 0.03, 1.0 / FINE.get(name, 88)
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
    with ProcessPoolExecutor(3 if any(n in GUNS for n in sys.argv[1:]) else 8) as pool:
        for name, data, counts in pool.map(solid, [n for n in [*things.THINGS, *GUNS] if n not in ("charge",) and (len(sys.argv) < 2 or n in sys.argv[1:])]):
            (OUT / f"{name}.bin").write_bytes(data)
            print(name, counts, len(data) // 1024, "KB")
