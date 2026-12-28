"""Does everything in the levels stand where people would have put it? python tools/check/reasons.py [level ...]

What leans on a wall has one at its back and looks away from it, who sits leans on something, nothing stands in its
neighbour, nothing is there that does not belong to such a place. level_kit.py puts most of it right by itself (rooms.py)."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from rooms import KNOWN, Rooms, fault  # noqa: E402

STRANGE = {"cathedral": ("crystal", "vendor"), "hell": ("crystal", "vendor", "box", "pallet"), "mine": ("vendor",), "dock": ("crystal",)}
TOGETHER = {"cage", "footing", "headframe"}
TAKEN = ("medkit", "medkit_small", "shells", "bullets", "cells", "grenades", "fuel", "armor", "armor_big", "part", "key_red", "key_blue")  # what one walks over to get


def look(name):
    d = json.loads((ROOT / f"data/levels/{name}.json").read_text(encoding="utf-8"))
    rooms, things = Rooms(d["rows"], d["legend"], d.get("slants", [])), [t for t in d["things"] if t[0] in KNOWN]
    for t in d["things"]:
        for o in things if t[0] in TAKEN else ():
            if math.hypot(o[1] - t[1], o[2] - t[2]) < (0.0 if KNOWN[o[0]].get("scenery") else KNOWN[o[0]].get("radius", 0.0) - 0.3):
                yield f"{t[0]} {t[1]}, {t[2]}: lies inside {o[0]} {o[1]}, {o[2]}, nobody can take it"
    for n, t in enumerate(things):
        what, x, z = t[:3]
        if rooms.floor(x, z) is None:
            yield f"{what} {x}, {z}: in a wall"
            continue
        if what in STRANGE.get(name, ()):
            yield f"{what} {x}, {z}: does not belong here"
        if len(t) > 3 and isinstance(t[3], str) and t[3] and what != "terminal" and not what.endswith("_dying") and not any(k in KNOWN[what] for k in ("reads", "plays", "starts", "breaks", "spills", "opens", "searched")):
            yield f"{what} {x}, {z}: holds {t[3]}, but nobody can get it out"
        wrong = fault(rooms, t, things)
        if wrong:
            yield f"{what} {x}, {z}: {wrong}"
        r = KNOWN[what].get("radius", 0.0)
        for o in things[n + 1:] if r else ():
            q = KNOWN[o[0]].get("radius", 0.0)
            if q and math.hypot(o[1] - x, o[2] - z) < (r + q) * 0.72 and not {what, o[0]} <= TOGETHER and not what == o[0] == "shelf":
                yield f"{what} {x}, {z}: stands in {o[0]} {o[1]}, {o[2]}"


if __name__ == "__main__":
    said = [f"  {one}: {line}" for one in sys.argv[1:] or ("dock", "lab", "plateau", "forge", "cathedral", "mine", "hell") for line in look(one)]
    print("\n".join(said + [f"reasons: {len(said)} FOUND" if said else "reasons: OK"]))
