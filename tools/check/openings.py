"""The openings between rooms: wide enough, a floor on both sides of them, nothing large in the way.
python -X utf8 tools/check/openings.py [level ...]

An opening is a short gap in a wall on any storey: at most WIDEST cells between two walls, at most THICK cells deep."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDEST, THICK, FREE, LOOKS_OVER, SKY, BESIDE = 4, 3, 1.5, 1.6, 8, 0.35
AXES = (((1, 0), (0, 1)), ((0, 1), (1, 0)))  # along the wall, through it


class Storeys:
    """What one can stand on in each cell: (floor, ceiling, letter), the lower map first."""

    def __init__(self, d):
        self.d, self.low, self.up, self.legend = d, d["rows"], d.get("upper") or [], d["legend"]
        self.pillars = set()  # solid cells that stand free in a room: past them is no opening
        solid = {(x, z) for z, row in enumerate(self.low) for x, c in enumerate(row) if self.legend[c].get("solid")}
        while solid:
            todo = [solid.pop()]
            part = set(todo)
            while todo:
                x, z = todo.pop()
                for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if n in solid:
                        solid.remove(n)
                        part.add(n)
                        todo.append(n)
            if len(part) <= 12:
                self.pillars |= part

    def at(self, x, z):
        out = []
        for grid in (self.low, self.up):
            if 0 <= z < len(grid) and 0 <= x < len(grid[z]) and grid[z][x] != " ":
                k = self.legend[grid[z][x]]
                if not k.get("solid"):
                    ends = (k["stairs"]["from"], k["stairs"]["to"]) if "stairs" in k else (k.get("floor", 0),) * 2
                    if "lift" in k:
                        ends = (ends[0], k["lift"]["to"])
                    out.append((min(ends), max(ends), k.get("ceil", max(ends) + 3), k))
        return out

    def floor(self, x, z, y):
        """The surface one steps on here coming at height y, or None."""
        return next((s for s in self.at(x, z) if s[0] - 0.6 <= y <= s[1] + 0.6), None)

    def wall(self, x, z, y):
        """Nothing to see through at this height: neither a floor, the air over a lower one, nor a step or a crate one sees over."""
        return self.floor(x, z, y) is None and not any(s[0] < y + LOOKS_OVER and s[2] > y + 1.0 for s in self.at(x, z))


def openings(s):
    """(cells of the opening, height, through, front rows on both sides as lists of cells)"""
    seen = set()
    for z in range(len(s.low)):
        for x in range(len(s.low[0])):
            for bottom, top, _ceil, k in s.at(x, z):
                if "stairs" in k or "lift" in k:
                    continue
                y = bottom
                for (ax, az), (tx, tz) in AXES:
                    if not s.wall(x - ax, z - az, y):
                        continue  # not the first cell of a run
                    n = 0
                    while n <= WIDEST and s.floor(x + ax * n, z + az * n, y):
                        n += 1
                    if n > WIDEST or not s.wall(x + ax * n, z + az * n, y):
                        continue
                    if n > 1 and {(x - ax, z - az), (x + ax * n, z + az * n)} & s.pillars:
                        continue
                    fronts, deep = [], 1
                    for way in (-1, 1):
                        for i in range(1, THICK + 1):
                            u, v = x + tx * way * i, z + tz * way * i
                            if not (s.wall(u - ax, v - az, y) and s.wall(u + ax * n, v + az * n, y)):
                                fronts.append([(u + ax * j, v + az * j) for j in range(n)])
                                deep += i - 1
                                break
                            if all(s.wall(u + ax * j, v + az * j, y) for j in range(n)):
                                break  # a niche
                    key = (tuple(map(tuple, fronts)), y)
                    if len(fronts) == 2 and deep <= THICK and key not in seen:
                        seen.add(key)
                        yield [(x + ax * j, z + az * j) for j in range(n)], y, (tx, tz), fronts, k


def look(name, objects, d=None):
    d = d or json.loads((ROOT / f"data/levels/{name}.json").read_text(encoding="utf-8"))
    s = Storeys(d)
    for cells, y, (tx, tz), fronts, k in openings(s):
        secret = k.get("door", {}).get("secret")
        where = f"{name}: opening at {cells[0][0]}, {cells[0][1]} (floor {y:g}, {len(cells)} wide)"
        under_sky = k.get("ceil", 3) >= SKY  # rocks and dunes make gaps of every kind
        if len(cells) == 1 and not secret and not under_sky:
            yield f"{where}: a slit"
        for front in fronts:
            air = [c for c in front if s.floor(*c, y) is None]
            if air and (len(air) == len(front) or not under_sky):
                yield f"{where}: {'nothing to stand on' if len(air) == len(front) else 'half of it over a drop'} at {air[0][0]}, {air[0][1]}"
        x0, z0, x1, z1 = cells[0][0], cells[0][1], cells[-1][0] + 1, cells[-1][1] + 1
        far = max(abs(f[0][0] - cells[0][0]) + abs(f[0][1] - cells[0][1]) for f in fronts) - 1 + FREE
        for t in d["things"]:
            what = objects.get(t[0].lstrip("^"), {})
            r = what.get("radius") or 0
            if not r or what.get("hangs") or what.get("body"):
                continue
            here = s.at(int(t[1]), int(t[2]))
            stands = here[-1][0] if t[0].startswith("^") and here else here[0][0] if here else None
            if stands is None or abs(stands - y) > 0.6:
                continue
            if x0 - tx * far - r * tx < t[1] < x1 + tx * far + r * tx and z0 - tz * far - r * tz < t[2] < z1 + tz * far + r * tz:
                at, a, b = (t[1], x0, x1) if tz else (t[2], z0, z1)
                if min(at + r, b) - max(at - r, a) < BESIDE:
                    continue  # it only touches the side of the way
                yield f"{where}: {t[0]} {t[1]}, {t[2]} stands in the way"


if __name__ == "__main__":
    things = json.loads((ROOT / "data/objects.json").read_text(encoding="utf-8"))
    names = sys.argv[1:] or ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell"]
    said = [line for n in names for line in look(n, things)]
    print("\n".join(f"  {line}" for line in said))
    print("openings:", f"{len(said)} FOUND" if said else "OK")
    sys.exit(1 if said else 0)
