"""What the level builders share: a map painted with rectangles of letters, one
per cell of 1 m, saved as data/levels/NAME.json."""
import json
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

# the light: every room has a main colour and one against it
COLD, FIRE, ACID, ALARM, AMBER, BLUE = "a29cff", "ff8f30", "58ff28", "ff1c08", "ffa63c", "3a6cff"
DOWN = {"cone": 58, "halo": 2.0}  # a lamp under a shade

# the marks of scripts/world/litter.gd
SPLAT, SPLAT2, SPLAT3, POOL, SOOT, DRAG, HAND, STEPS = 2, 3, 4, 5, 6, 16, 17, 18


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


class Map:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.grid = [["#"] * w for _ in range(h)]

    def rect(self, letter, x0, z0, x1, z1):
        """Both corners included."""
        assert 0 < x0 <= x1 < self.w - 1 and 0 < z0 <= z1 < self.h - 1, f"{letter} {x0},{z0} {x1},{z1} leaves the map"
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.grid[z][x] = letter

    def save(self, name, title, music, start, legend, things, **more):
        """more: air="sand" and so on, "after": the lines shown when the level is done."""
        rows = ["".join(r) for r in self.grid]
        missing = {c for r in rows for c in r} - set(legend)
        assert not missing, f"not in the legend: {missing}"
        text = json.dumps({"title": title, "music": music, "start": start, **more}, ensure_ascii=False)[:-1]
        text += ',\n"legend": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in legend.items()) + "\n},\n"
        text += '"rows": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n],\n"
        text += '"things": [\n' + ",\n".join("  " + json.dumps(t) for t in things) + "\n]}\n"
        json.loads(text)
        out = Path(__file__).resolve().parent.parent / f"data/levels/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print("\n".join(rows))
