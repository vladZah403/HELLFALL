"""Looks for places between the things of a level where the player could get in and not out, and for ways that
things close: python -X utf8 tools/check/pockets.py. Breakable ones count too: ammunition can run out."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
N = 20  # squares to the metre
R, STEP = 0.35, 0.56


def heights(d):
    w = len(d["rows"][0])
    floor = np.full((len(d["rows"]), w), np.nan)
    kinds = np.array([list(r) for r in d["rows"]])
    for k, v in d["legend"].items():
        if v.get("solid"):
            continue
        at = kinds == k
        floor[at] = v.get("floor", 0)
        if "stairs" in v:
            s = v["stairs"]
            axis = 1 if s["dir"][0] == "x" else 0
            _, parts = cv2.connectedComponents(at.astype("uint8"), connectivity=4)
            for p in range(1, parts.max() + 1):
                cells = np.argwhere(parts == p)
                lo, hi = cells[:, axis].min(), cells[:, axis].max()
                for c in cells:
                    i = c[axis] - lo if s["dir"][1] == "+" else hi - c[axis]
                    floor[tuple(c)] = s["from"] + (s["to"] - s["from"]) * (i + 1) / (hi - lo + 1)
    return floor


def look(name, objects, d=None, slack=0.02, least=6):
    """slack: so far one squeezes into a thing when running; with more of it the narrow gaps are found where one gets stuck."""
    d = d or json.loads((ROOT / f"data/levels/{name}.json").read_text(encoding="utf-8"))
    floor = heights(d)
    big = np.kron(floor, np.ones((N, N)))
    zz, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]] / N + 0.5 / N
    for x, z, ax, az, bx, bz, *_ in d.get("slants", []):  # the part of a cell inside a slanting wall
        part = np.s_[z * N:(z + 1) * N, x * N:(x + 1) * N]
        big[part][(az - bz) * (xx[part] - ax) + (bx - ax) * (zz[part] - az) < 0] = np.nan
    bad = 0
    for y in np.unique(np.round(floor[~np.isnan(floor)], 3) + 0.0):  # what stands on one level floor
        here = (np.abs(big - y) < 0.01)
        room = ~np.isnan(big) & (big <= y + STEP)
        reach = cv2.distanceTransform(np.pad(room, 1).astype("uint8"), cv2.DIST_L2, 5)[1:-1, 1:-1] / N > R
        empty = here & reach
        full = empty.copy()
        for t in d["things"]:
            r = 0.28 if t[0] == "canister" else objects.get(t[0], {}).get("radius", 0)
            if r and not objects.get(t[0], {}).get("hangs") and not objects.get(t[0], {}).get("body") and abs(floor[int(t[2]), int(t[1])] - y) < 0.01:
                far = r + R
                near = np.s_[max(0, int((t[2] - far) * N) - 1):int((t[2] + far) * N) + 2, max(0, int((t[1] - far) * N) - 1):int((t[1] + far) * N) + 2]
                full[near] &= (xx[near] - t[1]) ** 2 + (zz[near] - t[2]) ** 2 > (far - slack) ** 2
        _, before = cv2.connectedComponents(empty.astype("uint8"), connectivity=4)
        n, now, stats, mid = cv2.connectedComponentsWithStats(full.astype("uint8"), connectivity=4)
        whole = np.bincount(before.ravel())
        largest, homes = {}, np.zeros(n, int)
        homes[now.ravel()] = before.ravel()  # a piece lies in one part of the empty floor
        for i in range(1, n):
            home = homes[i]
            largest[home] = max(largest.get(home, 0), stats[i, 4])
        for i in range(1, n):
            home = homes[i]
            if stats[i, 4] == largest[home] or stats[i, 4] < least:
                continue
            edge = cv2.dilate((now == i).astype("uint8"), np.ones((2 * int(R * N) + 3,) * 2)).astype(bool)
            if (edge & ~np.isnan(big) & (big < y - 0.01)).any():
                continue  # one can jump down there
            bad += 1
            print(f"{name}: shut in at {mid[i][0] / N:.1f}, {mid[i][1] / N:.1f} (floor {y:g}), {stats[i, 4] / N / N:.2f} square metres, between",
                  *sorted((round(float(np.hypot(t[1] - mid[i][0] / N, t[2] - mid[i][1] / N)), 1), *t[:3]) for t in d["things"] if t[0] == "canister" or objects.get(t[0], {}).get("radius"))[:3])
    return bad


if __name__ == "__main__":
    things = json.loads((ROOT / "data/objects.json").read_text(encoding="utf-8"))
    names = sys.argv[1:] or ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell", "arena", "arena_ice", "arena_flesh"]
    found = sum(look(n, things, slack=s) for n in names for s in (0.02, 0.06))
    print("pockets:", "OK" if not found else f"{found} FOUND")
    sys.exit(1 if found else 0)
