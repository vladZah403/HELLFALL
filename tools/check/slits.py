"""Rooms that touch by accident, and lifts or doors of which a part is shut: a dark slit in a corner, one cell wide.
python -X utf8 tools/check/slits.py [level ...]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEVELS = ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell"]
WAYS = ((1, 0), (0, 1))
MEANT = {("mine", 67, 31)}  # a floor that breaks in, its edge is ragged


class Map:
    def __init__(self, d):
        self.grids, self.legend = [g for g in (d["rows"], d.get("upper")) if g], d["legend"]

    def letter(self, g, x, z):
        return self.grids[g][z][x] if 0 <= z < len(self.grids[g]) and 0 <= x < len(self.grids[g][z]) else "#"

    def open(self, g, x, z):
        c = self.letter(g, x, z)
        return c != " " and not self.legend[c].get("solid")

    def high(self, g, x, z):
        k = self.legend[self.letter(g, x, z)]
        if "stairs" not in k:
            return k.get("floor", 0)
        t = k["stairs"]
        w = 1 if t["dir"][1] == "+" else -1
        dx, dz = (w, 0) if t["dir"][0] == "x" else (0, w)
        ends = []
        for way in (-1, 1):
            n = 0
            while self.letter(g, x + dx * way * (n + 1), z + dz * way * (n + 1)) == self.letter(g, x, z):
                n += 1
            ends.append(n)
        return t["from"] + (t["to"] - t["from"]) * (ends[0] + 0.5) / (sum(ends) + 1)

    def spots(self, x, z):
        return [(self.high(g, x, z), self.letter(g, x, z)) for g in range(len(self.grids)) if self.open(g, x, z)]

    def meets(self, x, z, u, v, y):
        """One goes from the floor at y here to a floor there."""
        return any(abs(a - y) < 0.1 for a, _ in self.spots(x, z)) and any(abs(b - y) <= 0.7 for b, _ in self.spots(u, v))

    def near(self, x, z, y):
        """Not a wall: something to stand on, a step or a drop of the height of a man."""
        return any(abs(a - y) <= 2.0 for a, _ in self.spots(x, z))


def slits(m):
    wide, long = len(m.grids[0]), len(m.grids[0][0])
    for z in range(wide):
        for x in range(long):
            for y, c in m.spots(x, z):
                for tx, tz in WAYS:
                    ax, az = tz, tx
                    if not m.meets(x, z, x + tx, z + tz, y) or any(m.near(x + ax * s, z + az * s, y) and m.near(x + tx + ax * s, z + tz + az * s, y) for s in (-1, 1)):
                        continue
                    here = any(m.near(x + ax * s, z + az * s, y) for s in (-1, 1))
                    there = any(m.near(x + tx + ax * s, z + tz + az * s, y) for s in (-1, 1))
                    other = "".join(b for _, b in m.spots(x + tx, z + tz))
                    if here and there and c not in other:  # the same letter: beside a column or a rock of one place
                        yield x, z, f"one cell between two rooms: {c} and {other}"


def shut(m):
    g, seen = 0, set()
    for z in range(len(m.grids[0])):
        for x in range(len(m.grids[0][0])):
            c = m.letter(g, x, z)
            k = m.legend[c]
            if (x, z) in seen or not ("lift" in k or "door" in k):
                continue
            part, todo = {(x, z)}, [(x, z)]
            while todo:
                a, b = todo.pop()
                for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if n not in part and m.letter(g, *n) == c:
                        part.add(n)
                        todo.append(n)
            seen |= part
            for y in {k["floor"], k["lift"]["to"] if "lift" in k else k["floor"]}:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    edge = [q for q in part if (q[0] + dx, q[1] + dz) not in part]
                    n = sum(any(abs(a - y) <= 0.6 for a, _ in m.spots(q[0] + dx, q[1] + dz)) for q in edge)
                    if 0 < n < len(edge):
                        yield x, z, "%s: only %d of %d cells of it are open at %.1f" % (c, n, len(edge), y)


bad = 0
for name in sys.argv[1:] or LEVELS:
    m = Map(json.loads((ROOT / f"data/levels/{name}.json").read_text(encoding="utf-8")))
    for x, z, what in [*slits(m), *shut(m)]:
        if (name, x, z) not in MEANT:
            bad += 1
            print(f"  {name} ({x}, {z}) {what}")
print("slits: OK" if not bad else f"slits: {bad} FOUND")
sys.exit(bool(bad))
