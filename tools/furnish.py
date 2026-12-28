"""Fills the rooms of a level with what belongs there: rows along the walls, groups in the middle. For make_lab.py.

Ways stay open: nothing before an opening, a lever or stairs, nor on the way through a room from one opening to the next,
a metre between two groups, no more in a room than ROOMY allows. What people work at is placed first. A name with "^" stands on the slab."""
import contextlib
import heapq
import io
import json
import math
import random
import re
import sys
from pathlib import Path

from rooms import BACKED, KNOWN

sys.path.insert(0, str(Path(__file__).resolve().parent / "check"))
from openings import FREE, Storeys, openings  # noqa: E402

ROOMY = 13.0  # square metres of a room for each large thing in it
PATH = 0.8  # half of the way through a room that stays free
STAYS = ("genset", "injection", "barrel", "tank_empty", "forklift")  # placed by hand and part of the story

DEEP = {"desk": 0.55, "tank": 0.62, "tank_empty": 0.62, "tank_live": 0.62, "gastap": 0.3, "bed": 0.5, "pallet": 0.72, "generator": 0.6, "scanner": 0.95, "reel": 0.7, "pump": 0.95, "gurney": 0.55, "cocoon": 0.5, "box": 0.5, "barrel": 0.45, "cart": 0.6}
WIDE = {"desk": 0.9, "shelf": 0.72, "stacks": 0.76, "bench": 0.9, "bed": 0.5, "scanner": 1.1, "reel": 0.7, "pump": 1.0, "tank": 0.58, "pallet": 0.62, "generator": 0.62, "console": 0.52, "rack": 0.48, "vendor": 0.5, "locker": 0.42, "microscope": 0.72, "centrifuge": 0.44, "fumehood": 0.8, "fridge": 0.44, "board": 0.85, "decon": 0.68, "stove": 0.96, "sofa": 1.08, "basin": 0.78, "tank_live": 0.58, "gastap": 0.42, "terminal": 0.52, "jars": 0.55, "bottle": 0.42, "gurney": 0.5, "table": 0.85, "chair": 0.28}
ASIDE = ("stores", "stores2", "reels", "power", "pens", "pens3", "morgue", "carts", "ward", "cover", "capsules3", "capsules")  # near a wall
GROUPS = {  # what stands in the middle: (name, x, z, degrees) round 0
    "stores": [("pallet", -0.6, 0.0, 8), ("pallet", 0.62, 0.15, 95), ("box", 0.1, 1.15, 20)],
    "stores2": [("pallet", 0.0, 0.0, 4), ("barrel", 1.0, 0.1, 0), ("barrel", 0.85, 0.85, 0)],
    "reels": [("reel", -0.55, 0.0, 25), ("reel", 0.75, 0.0, 100)],
    "meal": [("table", 0.0, 0.0, 0), ("chair", -0.4, 0.82, 185), ("chair", 0.42, 0.8, 172), ("chair", 0.2, -0.84, 10)],
    "work": [("table", 0.0, 0.0, 0), ("chair", 0.1, 0.84, 190)],
    "ward": [("gurney", 0.0, 0.0, 12), ("chair", 1.0, 0.3, 250)],
    "surgery": [("bed", 0.0, 0.0, 90), ("gurney", 1.35, 0.1, 80)],
    "capsules": [("tank", -0.75, 0.0, 0), ("tank", 0.75, 0.0, 0)],
    "capsules3": [("tank", -1.3, 0.0, 0), ("tank", 0.0, 0.0, 0), ("tank", 1.3, 0.0, 0)],
    "power": [("generator", 0.0, 0.0, 0), ("barrel", 1.0, 0.2, 0)],
    "arm": [("manipulator", 0.0, 0.0, 0), ("bed", 0.0, 1.35, 90)],
    "pens": [("pen", -0.72, 0.0, 0), ("pen", 0.72, 0.1, 4)],
    "pens3": [("pen", -1.4, 0.0, 0), ("pen", 0.0, 0.08, 3), ("pen", 1.4, 0.0, -4)],
    "morgue": [("bodycart", 0.0, 0.0, 5), ("gurney", 0.1, 1.15, 84)],
    "carts": [("bodycart", 0.0, 0.0, 8)],
    "lounge": [("sofa", 0.0, -0.95, 0), ("table", 0.0, 0.15, 0), ("chair", 0.3, 0.98, 185)],
    # what happened here: somebody lies there with a page, "name:what is found"
    "op": [("bed", 0.0, 0.0, 90), ("gurney", 0.1, -1.3, 84), ("doctor_back:note:note_surgery", 0.1, 1.35, 80)],
    "supper": [("table", -0.86, 0.0, 0), ("table", 0.86, 0.04, 2), ("chair", -1.2, 0.84, 185), ("chair", -0.4, 0.82, 172), ("chair", 0.7, 0.86, 190), ("chair", -0.9, -0.84, 5), ("chair", 1.1, -0.82, 350), ("worker_lies:note:note_supper", 0.6, 1.95, 70)],
    "barricade": [("overturned", -1.3, 0.0, 5), ("overturned", 0.35, 0.12, 352), ("box", 1.65, 0.1, 20), ("chair", -0.4, 0.75, 130), ("guard_lies:note:note_barricade", 0.5, 1.35, 60)],
    "escape": [("gurney", 0.0, 0.0, 8), ("medic_lies:note:note_escape", 0.1, 1.3, 70)],
    "cover": [("overturned", 0.0, 0.0, 15), ("chair", 0.9, 0.7, 130)],
}


def size(name):
    return KNOWN.get(name.lstrip("^"), {}).get("radius") or 0.0


class Furnish:
    def __init__(self, low, up, legend, things, seed=9):
        self.low, self.up, self.legend, self.things = low, up, legend, things
        self.dice = random.Random(seed)
        self.posts = json.loads((Path(__file__).resolve().parent / "lab_posts.json").read_text(encoding="utf-8"))  # x, y, z, half their width
        self.own = []  # what was put here, not by hand
        self.todo = []  # rooms to be filled: middle or walls, their arguments
        self.keep = []  # nothing within these: x, z, metres
        self.paths = {False: set(), True: set()}  # cells of the ways through the rooms, below and on the slabs
        self.before = []  # the floor before each opening: x0, z0, x1, z1, on the slab
        for grid in (low, up):
            for z, row in enumerate(grid):
                for x, c in enumerate(row):
                    k = legend.get(c, {})
                    if any(q in k for q in ("door", "switch", "lift", "stairs", "exit", "throw", "wound")):
                        self.keep.append((x + 0.5, z + 0.5, 1.9 if "door" in k or "switch" in k else 1.5))
        self._ways()

    def _ways(self):
        """Finds the openings and the ways between them."""
        s = Storeys({"rows": self.low, "upper": self.up, "legend": self.legend})
        doors = {False: {}, True: {}}  # cell -> number of its opening
        for n, (cells, y, (tx, tz), fronts, _k) in enumerate(openings(s)):
            x, z = cells[0]
            slab = self.at(x, z, True) is not None and self.legend[self.up[z][x]].get("floor", 0) == y
            self.before.append((min(x, *(f[0][0] - tx * (FREE - 1) for f in fronts)), min(z, *(f[0][1] - tz * (FREE - 1) for f in fronts)),
                                max(cells[-1][0] + 1, *(f[-1][0] + 1 + tx * (FREE - 1) for f in fronts)), max(cells[-1][1] + 1, *(f[-1][1] + 1 + tz * (FREE - 1) for f in fronts)), slab))
            for c in cells:
                doors[slab][c] = n
        for z, row in enumerate(self.low):
            for x, c in enumerate(row):
                if any(q in self.legend[c] for q in ("stairs", "lift", "door", "exit")):
                    doors[False].setdefault((x, z), -1 - (ord(c) * 100 + (x // 12) * 10 + z // 12))
        for slab, marks in doors.items():
            level = {}
            for z in range(len(self.low)):
                for x in range(len(self.low[0])):
                    if (c := self.at(x, z, slab)) is not None:
                        level[x, z] = self.legend[c].get("floor", 0)
            left = {c for c in level if c not in marks}
            while left:
                todo = [left.pop()]
                room, ends = set(todo), {}
                while todo:
                    x, z = todo.pop()
                    for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                        if c in marks:
                            ends.setdefault(marks[c], []).append((x, z))
                        elif c in left and abs(level[c] - level[x, z]) < 0.6:
                            left.remove(c)
                            room.add(c)
                            todo.append(c)
                ends = [sorted(e)[len(e) // 2] for e in ends.values()]
                tree = set(ends[:1])
                for end in ends[1:]:
                    tree |= self._way(room, end, tree)
                self.paths[slab] |= tree

    @staticmethod
    def _way(room, start, goals):
        """The shortest way that keeps off the walls."""
        best, back, heap = {start: 0.0}, {}, [(0.0, start)]
        while heap:
            far, c = heapq.heappop(heap)
            if c in goals:
                way = {c}
                while c in back:
                    c = back[c]
                    way.add(c)
                return way
            if far > best[c]:
                continue
            x, z = c
            for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if n in room:
                    walls = sum((n[0] + u, n[1] + v) not in room for u in (-1, 0, 1) for v in (-1, 0, 1))
                    cost = far + 1 + 0.6 * walls
                    if cost < best.get(n, 1e9):
                        best[n], back[n] = cost, c
                        heapq.heappush(heap, (cost, n))
        return {start}

    def blocks(self, x, z, r, slab=False):
        """It would stand before an opening or on the way through the room."""
        if any(s == slab and a - r < x < c + r and b - r < z < d + r for a, b, c, d, s in self.before):
            return True
        far = math.ceil(r + PATH)
        i, j = math.floor(x), math.floor(z)
        return any((u, v) in self.paths[slab] and math.hypot(u + 0.5 - x, v + 0.5 - z) < r + PATH for u in range(i - far, i + far + 1) for v in range(j - far, j + far + 1))

    def tidy(self):
        """What was placed by hand and stands in the way goes; what holds something or tells something is only named."""
        gone = 0
        for t in list(self.things):
            r, what = size(t[0]), t[0].lstrip("^")
            if not r or what in STAYS or KNOWN[what].get("hangs") or not self.blocks(t[1], t[2], r, t[0].startswith("^")):
                continue
            if any(isinstance(q, str) and q for q in t[3:]) or what in ("recorder", "ammo", "med", "bench"):
                print("in the way, move it:", t)
            else:
                self.things.remove(t)
                gone += 1
        print(f"tidied: {gone} things stood in the way")

    def full(self, box, slab, more):
        """Would `more` things be too many for this room?"""
        x0, z0, x1, z1 = box
        area = sum(self.at(x, z, slab) is not None for x in range(x0, x1 + 1) for z in range(z0, z1 + 1))
        there = sum(1 for t in self.things if x0 <= t[1] < x1 + 1 and z0 <= t[2] < z1 + 1 and size(t[0]) and t[0].startswith("^") == slab)
        return there + more > area / ROOMY

    def walls(self, box, row, slab=False):
        self.todo.append((box, slab, "walls", row, {}))

    def middle(self, box, groups, slab=False, way=1.05):
        self.todo.append((box, slab, "middle", groups, {"way": way}))

    def fill(self):
        """First what has to be read, then what people worked at, then what stands along the walls, while there is room."""
        self.tidy()
        told = lambda names: any(":pc_" in n or n.startswith("board") for n in names)  # noqa: E731
        for box, slab, how, row, _more in self.todo:
            if how == "walls":
                self._walls(box, [names for names in row if told(names)], slab)
        for box, slab, how, row, more in self.todo:
            if how == "middle":
                for g in row:
                    if not self.full(box, slab, len(GROUPS[g])):
                        self._middle(box, [g], slab, **more)
        for box, slab, how, row, _more in self.todo:
            if how == "walls":
                for names in row:
                    if not told(names) and not self.full(box, slab, len(names)):
                        self._walls(box, [names], slab)

    def at(self, x, z, slab=False):
        i, j = math.floor(x), math.floor(z)
        if not (0 <= j < len(self.low) and 0 <= i < len(self.low[0])):
            return None
        c = (self.up if slab else self.low)[j][i]
        return None if c in "# " or self.legend[c].get("solid") else c

    def free(self, x, z, r, gap, slab=False, but=()):
        """Nothing in the way of a circle here: no way, no thing nearer than `gap`."""
        if self.blocks(x, z, r, slab) or any(math.hypot(x - a, z - b) < d + r * 0.6 for a, b, d in self.keep):
            return False
        if any(math.hypot(x - a, z - c) < r * 0.75 + d - 0.05 for a, _y, c, d in self.posts):
            return False
        for t in self.things:
            if t in but or t[0].startswith("^") != slab and self.at(t[1], t[2], True) is not None:
                continue
            q = size(t[0])
            here = gap if q else 0.45  # what lies about is not covered, who sleeps here has room
            if math.hypot(x - t[1], z - t[2]) < r + q + here:
                return False
        return True

    def level(self, x, z, r, slab=False):
        """One even floor all round."""
        c = self.at(x, z, slab)
        return c is not None and all((q := self.at(x + u * r, z + v * r, slab)) is not None and self.legend[q].get("floor") == self.legend[c].get("floor") and "hurt" not in self.legend[q]
                                     for u in (-1, 0, 1) for v in (-1, 0, 1))

    def _walls(self, box, row, slab=False):
        """`row`: lists of names; each list stands side by side along one wall of the box (x0, z0, x1, z1: cells)."""
        x0, z0, x1, z1 = box
        put = 0
        for names in row:
            long = sum(2 * WIDE.get(n, size(n) + 0.06) for n in (q.partition(":")[0] for q in names))
            spots = []
            for side, turn in (("n", 0), ("s", 180), ("w", 90), ("e", 270)):
                a, b = (x0, x1 + 1) if side in "ns" else (z0, z1 + 1)
                t = a + 0.3
                while t + long <= b - 0.3:
                    spots.append((side, turn, round(t, 2)))
                    t += 0.5
            self.dice.shuffle(spots)
            for side, turn, t in spots:
                new, ok = [], True
                for full in names:
                    n, _, inside = full.partition(":")
                    w, d = WIDE.get(n, size(n) + 0.06), max(BACKED.get(n, DEEP.get(n, 0.5)) + 0.08, size(n) * 0.72 + 0.06)
                    m = t + w
                    t += 2 * w
                    x, z = {"n": (m, z0 + d), "s": (m, z1 + 1 - d), "w": (x0 + d, m), "e": (x1 + 1 - d, m)}[side]
                    u, v = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}[side]
                    behind = [self.at(x + u * (d + 0.3) + v * q, z + v * (d + 0.3) + u * q) for q in (-w * 0.9, 0, w * 0.9)]
                    c = self.at(x, z, slab)
                    if c is None or any(q is not None for q in behind) or not self.level(x, z, 0.25, slab) or not self.free(x, z, size(n), 0.8, slab):
                        ok = False
                        break
                    new.append([("^" if slab else "") + n, round(x, 2), round(z, 2), *([inside] if inside else []), turn])
                if ok:
                    self.things += new
                    self.own += new
                    put += len(new)
                    break
            else:
                print(f"no wall for {names} in {box}")
        return put

    def _middle(self, box, groups, slab=False, way=1.05):
        """What people work at stands in the middle of its room, what is stored or was pushed aside near a wall; all of it along the walls, not crooked."""
        x0, z0, x1, z1 = box
        for g in groups:
            parts = [p for p in GROUPS[g] if p[0].partition(":")[0] in KNOWN]
            found = []
            for _ in range(700):
                x, z, a = self.dice.uniform(x0 + 0.8, x1 + 0.2), self.dice.uniform(z0 + 0.8, z1 + 0.2), self.dice.choice((0, 90, 180, 270)) + self.dice.uniform(-3, 3)
                s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
                new = [[("^" if slab else "") + n.partition(":")[0], round(x + u * c + v * s, 2), round(z - u * s + v * c, 2), *([n.partition(":")[2]] if ":" in n else []), round(q + a) % 360] for n, u, v, q in parts]
                if all(self.level(t[1], t[2], size(t[0]) + 0.3, slab) and self.free(t[1], t[2], size(t[0]), way, slab) for t in new) and all(self.off(t, slab) for t in new):
                    aside = min(x - x0, x1 + 1 - x, z - z0, z1 + 1 - z)
                    found.append((aside if g in ASIDE else math.hypot(x - (x0 + x1 + 1) / 2, z - (z0 + z1 + 1) / 2), len(found), new))
            if not found:
                print(f"no room for {g} in {box}")
                continue
            new = min(found)[2]
            for t in new:
                if t[0].endswith("box"):
                    t.insert(3, self.dice.choice(("shells", "bullets", "medkit_small")))
            self.things += new
            self.own += new

    def off(self, t, slab):
        """Far enough from the walls to walk round it."""
        r = size(t[0]) + 0.85
        return all(self.at(t[1] + r * math.sin(i * math.pi / 4), t[2] + r * math.cos(i * math.pi / 4), slab) is not None for i in range(8))

    def once(self):
        """Each page is found in one place only: the next terminal with it is a console, the next board goes, the next of the dead has parts."""
        read = {t[3] for t in self.things if t not in self.own and len(t) > 3 and isinstance(t[3], str)}
        for t in list(self.own):
            what, page = t[0].lstrip("^"), t[3] if len(t) > 4 and isinstance(t[3], str) else ""
            if not (what in ("terminal", "board") or page.startswith("note:")):
                continue
            if page not in read:
                read.add(page)
            elif what == "terminal":
                t[0] = t[0].replace("terminal", "console")
                del t[3]
            elif what == "board":
                self.own.remove(t)
                self.things.remove(t)
            else:
                t[3] = "scrap"

    def clear(self, data):
        """Takes away again what shuts a corner in, see check/pockets.py."""
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent / "check"))
        from pockets import look
        gone = 0
        while True:
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                look("lab", KNOWN, data)
            spots = [(float(a), float(b)) for a, b in re.findall(r"shut in at ([\d.]+), ([\d.]+)", said.getvalue())]
            took = 0
            for x, z in spots:
                near = min((t for t in self.own if not t[0].startswith("^")), key=lambda t: math.hypot(t[1] - x, t[2] - z) - size(t[0]))
                if math.hypot(near[1] - x, near[2] - z) < 2.2:
                    self.own.remove(near)
                    self.things.remove(near)
                    took += 1
            gone += took
            if not took:
                print(f"furnished: {len(self.own)} things, {gone} taken away again, {len(spots)} corners still shut")
                return
