"""Where people would put things: how far the walls are from a spot, and what has to lean on one. For level_kit.py and check/reasons.py."""
import json
import math
from pathlib import Path

KNOWN = json.loads((Path(__file__).resolve().parent.parent / "data/objects.json").read_text(encoding="utf-8"))
# half their depth, metres
BACKED = {"medic_grown": 0.42, "names": 0.26, "timeclock": 0.18, "aprons": 0.2, "growth": 0.12, "locker": 0.24, "robes": 0.26, "ossuary": 0.32, "penance": 0.18, "rack": 0.42, "jars": 0.3, "vendor": 0.42, "shelf": 0.24, "stacks": 0.25, "microscope": 0.35, "helmets": 0.22, "radio": 0.4, "centrifuge": 0.36, "fumehood": 0.4, "fridge": 0.34, "board": 0.3, "decon": 0.6, "stove": 0.36, "sofa": 0.4, "basin": 0.24, "console": 0.4, "terminal": 0.4, "med": 0.24, "ammo": 0.24, "bench": 0.4, "organ": 0.6, "booth": 0.55, "recorder": 0.3, "loudspeaker": 0.26, "extinguisher": 0.14, "bottle": 0.26, "lamprack": 0.24, "bunks": 0.44, "dryer": 0.34}
SITS = {"soldier_sits": 0.3, "doctor_sits": 0.3, "soldier_dying": 0.3, "doctor_dying": 0.3}
SLACK = 0.45  # so much air may be behind


class Rooms:
    def __init__(self, rows, legend, slants):
        self.rows, self.legend = rows, legend
        self.slants = {(s[0], s[1]): s for s in slants}

    def kind(self, x, z):
        i, j = math.floor(x), math.floor(z)
        return self.legend[self.rows[j][i]] if 0 <= j < len(self.rows) and 0 <= i < len(self.rows[0]) else {"solid": True}

    def floor(self, x, z):
        k = self.kind(x, z)
        if k.get("solid"):
            return None
        s = self.slants.get((math.floor(x), math.floor(z)))
        if s:  # behind a slanting wall
            ax, az, bx, bz = s[2:6]
            if ((bx - ax) * (z - az) - (bz - az) * (x - ax)) * ((bx - ax) * s[7] - (bz - az) * s[6]) < 0:
                return None
        return (k["stairs"]["from"] + k["stairs"]["to"]) / 2 if "stairs" in k else k.get("floor", 0.0)

    def gap(self, x, z, way, y):
        """Metres to the next wall or high step in the direction `way` (radians, 0 is +z), 4 at most."""
        t = 0.0
        while t < 4.0:
            t += 0.04
            for off in (-0.03, 0.03):  # two rays: one alone slips through where two slanting walls meet
                f = self.floor(x + math.sin(way) * t + math.cos(way) * off, z + math.cos(way) * t - math.sin(way) * off)
                if f is None or f > y + 0.7:
                    return t
        return 4.0

    def nearest(self, x, z, y):
        """The nearest wall: how far, in which direction."""
        ways = [i * math.pi / 24 for i in range(48)]
        gaps = [self.gap(x, z, w, y) for w in ways]
        best = min(gaps)
        close = [w for w, g in zip(ways, gaps) if g < best + 0.05]  # the middle of those that see it: straight to it
        way = math.atan2(sum(map(math.sin, close)), sum(map(math.cos, close)))
        return best, way

    def plain(self, x, z):
        return self.floor(x, z) is not None and not any(k in self.kind(x, z) for k in ("door", "lift", "hurt", "stairs", "exit", "switch", "throw"))

    def by_door(self, x, z, r):
        return any("door" in self.kind(x + u, z + v) for u in (-r, 0, r) for v in (-r, 0, r))


def turn_of(t):
    """The degrees a thing was given, or None: [name, x, z, degrees] or [name, x, z, what it holds, degrees]."""
    return next((q for q in t[3:5] if isinstance(q, (int, float)) and not isinstance(q, bool)), None)


def fault(rooms, t, things):
    """What is wrong with what should lean on a wall, or None."""
    what, x, z = t[:3]
    deep = BACKED.get(what) or SITS.get(what)
    y = rooms.floor(x, z)
    if deep is None or y is None:
        return None
    near, _way = rooms.nearest(x, z, y)
    if what in SITS:
        leans = any(o is not t and math.hypot(o[1] - x, o[2] - z) < 1.3 and KNOWN.get(o[0], {}).get("height", 0) > 0.55 for o in things)
        return None if leans or near < deep + SLACK else f"sits against nothing ({near:.1f} m)"
    if what == "shelf" and any(o is not t and o[0] == what and math.hypot(o[1] - x, o[2] - z) < 0.6 for o in things):
        return None  # back to back with another
    if what == "sofa" and any(o[0] == "table" and math.hypot(o[1] - x, o[2] - z) < 1.5 for o in things):
        return None  # it stands at a table
    if near > deep + SLACK:
        return f"no wall at its back ({near:.1f} m)"
    turn = turn_of(t)
    if turn is not None:
        front, back = rooms.gap(x, z, math.radians(turn), y), rooms.gap(x, z, math.radians(turn + 180), y)
        if back > deep + SLACK + 0.15 or front < deep + 0.7:
            return f"turned {turn}: {back:.1f} m behind it, {front:.1f} m before it"
    return None


def face(t, wall):
    """It looks away from the wall that is in that direction (radians)."""
    turn = round(math.degrees(wall + math.pi)) % 360
    if len(t) > 3 and isinstance(t[3], str):
        t[4:5] = [turn]
    else:
        t[3:4] = [turn]


def lean(rooms, things):
    """Puts to a wall what belongs to one, with its back to it. Who sits against nothing lies down."""
    for t in things:
        wrong = fault(rooms, t, things)
        what, x, z = t[:3]
        if not wrong:
            if what in BACKED and turn_of(t) is None and rooms.floor(x, z) is not None:  # its back to the wall, not only a face to the room
                face(t, rooms.nearest(x, z, rooms.floor(x, z))[1])
            continue
        deep, r = BACKED.get(what) or SITS[what], KNOWN[what].get("radius", 0.3)
        y, best = rooms.floor(x, z), None
        for i in range(48):
            way = i * math.pi / 24
            far = rooms.gap(x, z, way, y)
            if far > 3.6:
                continue
            a, b = x + math.sin(way) * (far - deep - 0.08), z + math.cos(way) * (far - deep - 0.08)
            if not all(rooms.plain(a + u, b + v) and rooms.floor(a + u, b + v) == y for u in (-0.12, 0, 0.12) for v in (-0.12, 0, 0.12)) or rooms.by_door(a, b, r + 0.9):
                continue
            near, straight = rooms.nearest(a, b, y)
            if abs(math.remainder(straight - way, math.tau)) > 0.3 or rooms.gap(a, b, way + math.pi, y) < deep + 1.0:
                continue
            if any(o is not t and math.hypot(o[1] - a, o[2] - b) < r + (KNOWN.get(o[0], {}).get("radius") or 0.25) for o in things):
                continue
            if best is None or far < best[0]:
                best = far, a, b, straight
        if best:
            _far, a, b, way = best
            print(f"leans now: {what} {x}, {z} -> {a:.2f}, {b:.2f} ({wrong})")
            t[1], t[2] = round(a, 2), round(b, 2)
            face(t, way)
        elif what in SITS:
            t[0] = what.split("_")[0] + "_back"
            print(f"lies now: {what} {x}, {z}")
        else:
            print(f"NO WALL FOR: {what} {x}, {z} ({wrong})")
