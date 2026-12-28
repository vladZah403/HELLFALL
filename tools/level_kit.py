"""What the level builders share: a map painted with rectangles of letters, one
per cell of 1 m, saved as data/levels/NAME.json."""
import json
from math import atan2, cos, degrees, hypot, inf, radians, sin
from pathlib import Path

from edits import bake
from rooms import Rooms, lean

# the light: every room has a main colour and one against it
COLD, FIRE, ACID, ALARM, AMBER, BLUE = "a29cff", "ff8f30", "58ff28", "ff1c08", "ffa63c", "3a6cff"
DOWN = {"cone": 58, "halo": 2.0}  # a lamp under a shade

# the marks of scripts/world/litter.gd
SPLAT, SPLAT2, SPLAT3, POOL, SOOT, DRAG, HAND, STEPS, BARE = 2, 3, 4, 5, 6, 16, 17, 18, 19


def stain(frame, x, y, z, size, **more):
    """A mark that was there before the player came; more: out (away from its wall), turn (degrees)."""
    return {"what": "stain", "at": [x, y, z], "frame": frame, "size": size, **more}


def trail(*way, y=0, frame=DRAG, size=1.15, step=0.7):
    """Marks along a way over the floor, each turned to where it goes."""
    out = []
    for (x0, z0), (x1, z1) in zip(way, way[1:]):
        n = max(1, round(hypot(x1 - x0, z1 - z0) / step))
        turn = round(degrees(atan2(x0 - x1, z0 - z1)))
        out += [stain(frame, round(x0 + (x1 - x0) * (i + 0.5) / n, 2), y, round(z0 + (z1 - z0) * (i + 0.5) / n, 2), size, turn=turn) for i in range(n)]
    return out


def words(which, x, y, z, out, size=1.0, **more):
    """Written in blood, see tools/make_words.py."""
    return {"what": "words", "id": which, "at": [x, y, z], "out": list(out), "size": size, **more}


def bled(things, height):
    """A pool under each of the dead; height(x, z): of the floor there."""
    out = []
    for t in things:
        if not t[0].startswith(("soldier_", "doctor_")) or t[0] == "doctor_nailed":
            continue
        a, far = radians(t[-1]), 0.55 if t[0].endswith(("sits", "dying")) else 0.0
        x, z = round(t[1] + sin(a) * far, 2), round(t[2] + cos(a) * far, 2)
        out.append(stain(POOL, x, height(x, z), z, 1.5 if far else 1.9, turn=round(t[1] * 77) % 360))
    return out


def cable(a, b, sag=0.5, **more):
    return {"what": "cable", "from": list(a), "to": list(b), "sag": sag, **more}


def torn(top, end):
    """A cable torn out of the ceiling that still has current."""
    return [cable(top, end, 0.12), {"what": "sparks", "at": [end[0], end[1] - 0.05, end[2]]}]


def alarm(at, out, reach=9, power=7):
    """A lamp that warns, and its light: [light, prop]."""
    before = [round(a + o * 0.45, 2) for a, o in zip(at, out)]
    return [{"at": before, "color": ALARM, "power": power, "reach": reach, "fx": "blink", "halo": 1.8, "extra": True},
            {"what": "alarm", "at": list(at), "out": list(out), "color": ALARM + "~blink"}]


# ---------- shapes: how far (x, z) is outside of them, below 0 inside ----------

def rounded(x0, z0, x1, z1, *radii, flat=False):
    """A room with round corners, radii: north-west, north-east, south-east, south-west; flat: cut at 45 degrees instead."""
    def far(x, z):
        out = max(x0 - x, x - x1, z0 - z, z - z1)
        for r, cx, cz, sx, sz in zip(radii, (x0, x1, x1, x0), (z0, z0, z1, z1), (1, -1, -1, 1), (1, 1, -1, -1)):
            u, v = (x - cx) * sx, (z - cz) * sz
            if flat:
                out = max(out, (r - u - v) / 2 ** 0.5)
            elif r and u < r and v < r:
                out = max(out, hypot(r - u, r - v) - r)
        return out
    return far


def disc(cx, cz, r):
    return lambda x, z: hypot(x - cx, z - cz) - r


def but(shape):
    """Everything outside of it."""
    return lambda x, z: -shape(x, z)


LACKS = {"soldier_headless": "gore_head", "soldier_half": "gore_leg"}  # the other dead have their torn limb beside them, see tools/things/things.py


class Map:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.grid = [["#"] * w for _ in range(h)]
        self.slants = {}  # cell -> its slanting wall, see Level.Slant
        self.shapes = []
        self.pools = []

    def rect(self, letter, x0, z0, x1, z1):
        """Both corners included."""
        assert 0 < x0 <= x1 < self.w - 1 and 0 < z0 <= z1 < self.h - 1, f"{letter} {x0},{z0} {x1},{z1} leaves the map"
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.grid[z][x] = letter

    def grow(self, xs, zs, things=(), lights=(), props=()):
        """Halls made wider after everything has its place: {column: how many more like it}, the same for rows. What stands behind
        them moves along, in the lists too. Gives back two functions: where an old x and an old z are now."""
        def moved(more):
            return lambda v: v + sum(n for at, n in more.items() if v >= at + 1)
        X, Z = moved(xs), moved(zs)
        self.grid = [[c for i, c in enumerate(row) for _ in range(1 + xs.get(i, 0))] for j, row in enumerate(self.grid) for _ in range(1 + zs.get(j, 0))]
        self.w, self.h = len(self.grid[0]), len(self.grid)
        for t in things:
            t[1], t[2] = X(t[1]), Z(t[2])
        for q in (*lights, *props):
            for k in ("at", "to", "from"):
                if k in q:
                    q[k] = [X(q[k][0]), q[k][1], Z(q[k][2])]
            if "box" in q:
                a, b, c, d = q["box"]
                q["box"] = [X(a), Z(b), X(c), Z(d)]
                q["ribs"] = [X(r) if q["box"][2] - q["box"][0] >= q["box"][3] - q["box"][1] else Z(r) for r in q["ribs"]]
        return X, Z

    def swap(self, old, new, box=None):
        """One letter for another, in the whole map or in a box."""
        x0, z0, x1, z1 = box or (0, 0, self.w - 1, self.h - 1)
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if self.grid[z][x] == old:
                    self.grid[z][x] = new

    def carve(self, shape, box, legend, solid="#", wall=""):
        """Cuts the cells of a box along the edge of a shape. What is outside becomes wall, letter `solid`, what the edge goes
        through gets a slanting wall; wall: its picture. Neighbours meet: both find the same crossing of their border."""
        x0, z0, x1, z1 = box
        edge = 1e-4
        outside = {(x, z): shape(x, z) > edge for x in range(x0, x1 + 2) for z in range(z0, z1 + 2)}

        def crossing(p, q):
            if outside[p]:
                p, q = q, p
            lo, hi = 0.0, 1.0
            for _ in range(24):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if shape(p[0] + (q[0] - p[0]) * mid, p[1] + (q[1] - p[1]) * mid) > edge else (mid, hi)
            return round(p[0] + (q[0] - p[0]) * lo, 4), round(p[1] + (q[1] - p[1]) * lo, 4)

        def away(p):
            e = 0.01
            gx, gz = shape(p[0] + e, p[1]) - shape(p[0] - e, p[1]), shape(p[0], p[1] + e) - shape(p[0], p[1] - e)
            n = hypot(gx, gz) or 1
            return -gx / n, -gz / n

        new = {}
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if self.grid[z][x] == "#":
                    continue
                ring = [(x, z), (x + 1, z), (x + 1, z + 1), (x, z + 1)]
                n = sum(outside[p] for p in ring)
                if n == 0:
                    continue
                assert not {"door", "lift", "stairs"} & set(legend[self.grid[z][x]]), f"a door or a lift in the way at {x},{z}"
                if n == 4:
                    self.grid[z][x] = solid
                    continue
                ends = [crossing(p, q) for p, q in zip(ring, ring[1:] + ring[:1]) if outside[p] != outside[q]]
                assert len(ends) == 2, f"too fine a shape for the cell {x},{z}"
                a, b = ends
                assert (x, z) not in self.slants, f"two walls in {x},{z}"
                if hypot(a[0] - b[0], a[1] - b[1]) < 0.002:
                    continue
                mid = away(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
                if (b[0] - a[0]) * mid[1] - (b[1] - a[1]) * mid[0] < 0:  # the open side always on the same hand
                    a, b = b, a
                new[a] = (x, z, a, b)
        starts = [a for a in new if a not in {s[3] for s in new.values()}] + list(new)
        done = set()
        for a in starts:  # along the wall, for its picture
            far = 0.0
            while a in new and a not in done:
                done.add(a)
                x, z, _, b = new[a]
                long = hypot(b[0] - a[0], b[1] - a[1])
                line = (b[1] - a[1]) / -long, (b[0] - a[0]) / long  # straight away from this piece
                ends = [n if n[0] * line[0] + n[1] * line[1] > 0.8 else line for n in (away(a), away(b))]
                self.slants[x, z] = [x, z, *a, *b, *(round(v, 4) for n in ends for v in n), round(far, 3), round(far + long, 3), wall]
                far += long
                a = b
        self.shapes.append((shape, box))

    def column(self, x, z, r, legend, solid, wall):
        """A round column on whatever floor there is; it needs a radius of more than a metre."""
        self.carve(but(disc(x, z, r)), (int(x - r) - 1, int(z - r) - 1, int(x + r) + 1, int(z + r) + 1), legend, solid, wall)

    def pool(self, x, z, r, wet, dry):
        """A round pool: cells of the letters `dry` that lie wholly inside get the letter `wet`, those at the edge are cut (Level.Pool)."""
        rim, inside = [], None
        for j in range(int(z - r) - 1, int(z + r) + 2):
            for i in range(int(x - r) - 1, int(x + r) + 2):
                far = [hypot(a - x, b - z) for a in (i, i + 1) for b in (j, j + 1)]
                near = hypot(x - min(max(x, i), i + 1), z - min(max(z, j), j + 1))
                here = self.grid[j][i]
                if here == wet and max(far) < r:
                    inside = inside or (i + 0.5 - x, j + 0.5 - z)
                if here not in dry or near >= r - 0.01:
                    continue
                if max(far) <= r:
                    self.grid[j][i] = wet
                    inside = inside or (i + 0.5 - x, j + 0.5 - z)
                else:
                    assert (i, j) not in self.slants, f"a pool runs into a wall at {i},{j}"
                    rim.append([i, j])
        self.pools.append([x, z, r, wet, rim, *inside])
        self.dry = getattr(self, "dry", []) + [(x, z, r, wet, {tuple(q) for q in rim})]

    def settle(self, things, margin=0.45, big=0.8, large=()):
        """Moves what would stand in a wall that was cut out of the way."""
        for t in things:
            x, z = t[1], t[2]
            keep = big if t[0] in large else margin
            for _ in range(40):
                far, shape = max(((s(x, z), s) for s, (x0, z0, x1, z1) in self.shapes if x0 - 1 <= x <= x1 + 2 and z0 - 1 <= z <= z1 + 2), key=lambda v: v[0], default=(-inf, None))
                near = any((int(x) + i, int(z) + j) in self.slants for i in (-1, 0, 1) for j in (-1, 0, 1)) or self.grid[int(z)][int(x)] in "#F"
                if far <= -keep or not near:
                    break
                e = 0.01
                gx, gz = shape(x + e, z) - shape(x - e, z), shape(x, z + e) - shape(x, z - e)
                n = hypot(gx, gz) or 1
                x, z = x - gx / n * 0.1, z - gz / n * 0.1
            for px, pz, r, wet, rim in getattr(self, "dry", []):  # nor in a pool
                far = hypot(x - px, z - pz) or 1
                if t[0] != "moth" and far < r + 0.55 and (self.grid[int(z)][int(x)] == wet or (int(x), int(z)) in rim):
                    x, z = px + (x - px) / far * (r + 0.55), pz + (z - pz) / far * (r + 0.55)
            if (x, z) != (t[1], t[2]):
                print(f"moved: {t[0]} {t[1]}, {t[2]} -> {x:.1f}, {z:.1f}")
                t[1], t[2] = round(x, 2), round(z, 2)

    def plates(self, new, old, box, side=4, apart=2, most=9):
        """Squares of `new` in a floor of `old`, each with a rim of it: parts of the floor that can sink."""
        x0, z0, x1, z1 = box
        found = []
        for z in range(z0, z1 - side + 2):
            for x in range(x0, x1 - side + 2):
                if len(found) < most and all(self.grid[j][i] == old and (i, j) not in self.slants for j in range(z - 1, z + side + 1) for i in range(x - 1, x + side + 1)) \
                        and all(abs(x - a) >= side + apart or abs(z - b) >= side + apart for a, b in found):
                    found.append((x, z))
        for x, z in found:
            self.rect(new, x, z, x + side - 1, z + side - 1)
        print("plates:", found)

    def place(self, things, legend, wants):
        """Objects that belong to a spot, each written by hand: [name, x, z, turn], turn 0 looks to +z, 90 to +x. Says what is wrong
        with a spot: a wall, a step, a door or something else too near."""
        known = json.loads((Path(__file__).resolve().parent.parent / "data/objects.json").read_text(encoding="utf-8"))
        for name, x, z, turn in wants:
            r = known[name]["radius"]
            wrong = set()
            for i, j in {(int(x + u * r * cos(radians(q))), int(z + u * r * sin(radians(q)))) for q in range(0, 360, 15) for u in (0, 0.5, 1)}:
                q = legend[self.grid[j][i]]
                if (i, j) in self.slants or q.get("solid"):
                    wrong.add("a wall")
                elif any(k in q for k in ("door", "lift", "hurt", "stairs", "exit", "switch")):
                    wrong.add("a door, a lift or a pool")
                elif q["floor"] != legend[self.grid[int(z)][int(x)]].get("floor"):
                    wrong.add("a step")
            wrong |= {f"a door at {i},{j}" for j, row in enumerate(self.grid) for i, c in enumerate(row) if "door" in legend[c] and hypot(x - i - 0.5, z - j - 0.5) < r + 1.2}
            wrong |= {f"{t[0]} at {t[1]},{t[2]}" for t in things if hypot(x - t[1], z - t[2]) < r + (known.get(t[0], {}).get("radius") or 0.3)}
            if wrong:
                print(f"BAD SPOT: {name} {x}, {z}: {', '.join(sorted(wrong))}")
            things.append([name, x, z, turn])

    def _plain(self, legend, x, z):
        """The floor there, or None where nothing can lie."""
        i, j = int(x), int(z)
        q = legend[self.grid[j][i]]
        return None if (i, j) in self.slants or q.get("solid") or any(k in q for k in ("door", "lift", "hurt", "stairs", "exit", "switch", "throw")) else q["floor"]

    def strew(self, things, legend):
        """What was torn off lies near him: only what he lacks and what his own model does not show lying there already."""
        for n, t in enumerate([t for t in things if t[0] in LACKS]):
            floor = legend[self.grid[int(t[2])][int(t[1])]].get("floor")
            for i in range(14):
                a, far = radians(n * 77 + i * 101), 1.25 + 0.12 * i
                x, z = t[1] + cos(a) * far, t[2] + sin(a) * far
                if all(self._plain(legend, x + u, z + v) == floor for u in (-0.4, 0, 0.4) for v in (-0.4, 0, 0.4)) and all(hypot(o[1] - x, o[2] - z) > 0.85 for o in things):
                    things.append([LACKS[t[0]], round(x, 2), round(z, 2), (n * 137) % 360])
                    break

    def arms(self, things, legend):
        """The soldiers fell in a fight: beside each lies what he fired with, or only what is left of it, the empty cases."""
        gone = ("dropped_rifle", "dropped_shotgun", "dropped_cases")
        men = [t for t in things if t[0].startswith(("soldier_", "guard_")) and t[0] not in ("soldier_dying", "soldier_nailed", "guard_nailed", "soldier_horned", "soldier_walled")]
        for n, t in enumerate(men):
            floor = legend[self.grid[int(t[2])][int(t[1])]].get("floor")
            for which, first, near in ((gone[n % 5 % 2], 30, 0.95), (gone[2], 200, 1.5))[: 1 + (n % 2)]:
                for i in range(18):
                    a, far = radians(first + n * 67 + i * 80), near + 0.07 * i
                    x, z = t[1] + cos(a) * far, t[2] + sin(a) * far
                    if all(self._plain(legend, x + u, z + v) == floor for u in (-0.45, 0, 0.45) for v in (-0.45, 0, 0.45)) and all(hypot(o[1] - x, o[2] - z) > (0.8 if o is not t else 0.9) for o in things):
                        things.append([which, round(x, 2), round(z, 2), (n * 97 + 20) % 360])
                        break

    def signs(self, things, legend, props, big=4, behind=()):
        """The horned skull in blood: over who sits or hangs at a wall, and large where a long wall is bare. `behind`: [x, z] where a pillar of the wall would hide it."""
        said = [p["at"] for p in props if p["what"] == "words"]
        solid = lambda i, j: bool(legend[self.grid[j][i]].get("solid")) and (i, j) not in self.slants  # noqa: E731

        def put(which, x, y, z, out, size, apart):
            if [round(x, 2), round(z, 2)] not in behind and all(hypot(x - p[0], z - p[2]) > apart for p in said):
                said.append([x, y, z])
                props.append(words(which, round(x, 2), round(y, 2), round(z, 2), out, size))
                return True

        small = 0
        for t in things:
            if small < 5 and t[0].endswith(("sits", "nailed")):
                out = (round(sin(radians(t[-1]))), 0, round(cos(radians(t[-1]))))
                q = legend[self.grid[int(t[2])][int(t[1])]]
                x, z = (t[1], int(t[2]) + (out[2] < 0)) if out[2] else (int(t[1]) + (out[0] < 0), t[2])
                high = 3.0 if t[0].endswith("nailed") else 2.1
                if q.get("ceil", 0) - q.get("floor", 0) > high + 1.0 and all(solid(int(x - out[0] * 0.5 + u * abs(out[2])), int(z - out[2] * 0.5 + u * abs(out[0]))) for u in (-0.6, 0, 0.6)):
                    small += bool(put("skull", x, q["floor"] + high, z, out, 0.9 if high > 2.5 else 1.0, 4.0))
        best = []
        for j in range(3, self.h - 3):
            for i in range(3, self.w - 3):
                floor = self._plain(legend, i + 0.5, j + 0.5)
                q = legend[self.grid[j][i]]
                if floor is None or q.get("ceil", 0) - floor < 4.4 or q.get("ceil_tex") == "sky" and (i + j) % 2:
                    continue
                for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    if all(solid(i - dx + u * abs(dz), j - dz + u * abs(dx)) and self._plain(legend, i + 0.5 + u * abs(dz), j + 0.5 + u * abs(dx)) == floor for u in range(-3, 4)) and all(self._plain(legend, i + 0.5 + dx * u, j + 0.5 + dz * u) is not None for u in range(6)):
                        best.append(((i * 7919 + j * 104729) % 997, i + 0.5 - dx * 0.5, floor + 2.5, j + 0.5 - dz * 0.5, (dx, 0, dz)))
        large = 0
        for _, x, y, z, out in sorted(best):
            if large < big:
                large += bool(put("skull_big", x, y, z, out, 1.0, 11.0))
        print(f"signs: {small} small, {large} large; {sum(t[0].startswith('gore_') for t in things)} parts of bodies")

    def save(self, name, title, music, start, legend, things, **more):
        """more: air="sand" and so on, "after": the lines shown when the level is done."""
        if not name.startswith("arena"):
            for what, x, z, a, b in {"lab_old": [("ammo", 27.0, 59.4, 26.4, 60.7)], "forge": [("ammo", 43.8, 84.0, 43.36, 85.0), ("medkit", 44.0, 85.4, 44.2, 83.6), ("ammo", 82.2, 84.0, 82.64, 84.0)], "cathedral": [("barrel", 51.16, 53.06, 50.3, 52.4), ("box", 52.4, 24.2, 51.3, 24.6)], "hell": [("cocoon", 48.39, 5.44, 47.5, 4.9)]}.get(name, ()):  # what stood in something
                for t in things:
                    if t[0] == what and hypot(t[1] - x, t[2] - z) < 0.25:
                        t[1], t[2] = a, b
            lean(Rooms(self.grid, legend, self.slants.values()), things)
            self.strew(things, legend)
            self.arms(things, legend)
            self.signs(things, legend, more["props"], 7 if name in ("cathedral", "hell") else 4, {"dock": [[70.2, 34], [86, 72.57]], "plateau": [[47.6, 87]], "cathedral": [[103.5, 66], [102.5, 66], [101.5, 66]]}.get(name, ()))
        bake(name, things)
        rows = ["".join(r) for r in self.grid]
        missing = {c for r in rows for c in r} - set(legend)
        assert not missing, f"not in the legend: {missing}"
        text = json.dumps({"title": title, "music": music, "start": start, **({"slants": list(self.slants.values())} if self.slants else {}), **({"pools": self.pools} if self.pools else {}), **more}, ensure_ascii=False)[:-1]
        text += ',\n"legend": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in legend.items()) + "\n},\n"
        text += '"rows": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n],\n"
        text += '"things": [\n' + ",\n".join("  " + json.dumps(t) for t in things) + "\n]}\n"
        json.loads(text)
        out = Path(__file__).resolve().parent.parent / f"data/levels/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print("\n".join(rows))
