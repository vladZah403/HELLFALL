"""The marks set with F9 in the test mode (scripts/ui/marker.gd), short enough to read.

python -X utf8 tools/marks.py            all that are not done yet
python -X utf8 tools/marks.py done 3 5   these are put away into marks/done
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKS = ROOT / "export/windows/marks"


def entry(level, one):
    """The line of the level's file that put it there: number and content."""
    best = None
    for no, t in enumerate(level.get("things", [])):
        if str(t[0]).lstrip("^") == one["id"] and len(t) > 2:
            off = abs(t[1] - one["at"][0]) + abs(t[2] - one["at"][2])
            if off < 0.1 and (best is None or off < best[0]):
                best = (off, no, t)
    return f"  things[{best[1]}] = {json.dumps(best[2], ensure_ascii=False)}" if best else ""


def show(path):
    m = json.loads(path.read_text(encoding="utf-8"))
    file = ROOT / f"data/levels/{m['level']}.json"
    level = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    print(f"== {m['mark']}  {m['level']}  {m['when']}  {m['game']}")
    print(f"   note: {m['note'] or '-'}")
    print(f"   looks at {m['at']}, {m['far']} m away, surface {m['surface']};  --view={m['view']}")
    if "thing" in m:
        print(f"   THING {m['thing']['id']} at {m['thing']['at']}{entry(level, m['thing'])}")
    for one in m["things"]:
        print(f"   near  {one['id']} at {one['at']}{entry(level, one)}")
    for one in m["props"]:
        print(f"   prop  {json.dumps(one, ensure_ascii=False)}")
    print(f"   {path.with_suffix('.png')}")


if sys.argv[1:2] == ["done"]:
    (MARKS / "done").mkdir(parents=True, exist_ok=True)
    for no in sys.argv[2:]:
        for f in MARKS.glob(f"mark_{int(no):03d}.*"):
            f.rename(MARKS / "done" / f.name)
            print("done:", f.name)
else:
    found = sorted(MARKS.glob("mark_*.json"))
    for f in found:
        show(f)
    print(f"{len(found)} marks")
