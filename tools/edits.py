"""What Vlad changed by hand in the editor of the test mode (scripts/ui/editor.gd): pairs [the line before, the line now].

python -X utf8 tools/edits.py                  what waits beside the game, export/windows/edits
python -X utf8 tools/edits.py take plateau     takes it over: into data/edits/plateau.json, then the level is built again

Every generator puts data/edits on at its very end (bake), so building a level again does not lose them."""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAITING = ROOT / "export/windows/edits"
KEPT = ROOT / "data/edits"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))["edits"] if path.exists() else []


def same(a, b):
    return bool(a and b) and a[0] == b[0] and abs(a[1] - b[1]) < 0.02 and abs(a[2] - b[2]) < 0.02


def neat(line):
    return line and [int(v) if isinstance(v, float) and v == int(v) else v for v in line]


def bake(name, things, edits=None):
    """Puts the kept changes on the things of a level; gives back those whose thing is not there any more."""
    lost = []
    for was, now in read(KEPT / f"{name}.json") if edits is None else edits:
        no = next((i for i, t in enumerate(things) if same(t, was)), None)
        if no is not None:
            things[no:no + 1] = [neat(now)] if now else []
        elif now and any(same(t, now) for t in things):
            pass  # it is there already
        elif was is None:
            things.append(neat(now))
        else:
            lost.append([was, now])
            print(f"EDIT LOST: {name}: {was} -> {now}")
    return lost


def join(kept, new):
    """Later changes of the same thing become one with the first."""
    kept = [list(e) for e in kept]
    for was, now in new:
        old = next((e for e in kept if same(e[1], was)), None) if was else next((e for e in kept if e[1] is None and same(e[0], now)), None)
        if old:
            old[1] = now
        elif not (was is None and any(same(e[1], now) for e in kept)):
            kept.append([was, now])
    return [e for e in kept if (e[0] or e[1]) and neat(e[0]) != neat(e[1])]


def show(name, edits):
    print(f"== {name}: {len(edits)} changes")
    for was, now in edits:
        print("  ", "added  " if was is None else "removed" if now is None else "changed", json.dumps(neat(was or now), ensure_ascii=False), "->" if was and now else "", json.dumps(neat(now), ensure_ascii=False) if was and now else "")


def take(name):
    waits = WAITING / f"{name}.json"
    new = read(waits)
    if not new:
        sys.exit(f"nothing waits for {name}")
    show(name, new)
    KEPT.mkdir(exist_ok=True)
    kept = KEPT / f"{name}.json"
    before = kept.read_bytes() if kept.exists() else None
    joined = join(read(kept), new)
    kept.write_text('{"edits": [\n' + ",\n".join("  " + json.dumps([neat(a), neat(b)], ensure_ascii=False) for a, b in joined) + "\n]}\n", encoding="utf-8", newline="\n")
    run = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / f"tools/make_{name}.py")], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        if before is None:
            kept.unlink()
        else:
            kept.write_bytes(before)
        sys.exit(f"the generator failed, nothing taken over:\n{run.stderr[-1500:]}")
    print("\n".join(line for line in run.stdout.splitlines() if "EDIT LOST" in line) or "all of them are in the level")
    (WAITING / "done").mkdir(exist_ok=True)
    waits.rename(WAITING / "done" / f"{name}_{time.strftime('%Y%m%d_%H%M%S')}.json")


if __name__ == "__main__":
    if sys.argv[1:2] == ["take"] and len(sys.argv) > 2:
        for one in sys.argv[2:]:
            take(one)
    else:
        found = [(f.stem, read(f)) for f in sorted(WAITING.glob("*.json"))]
        for one, edits in found:
            show(one, edits)
        print(f"{sum(len(e) for _, e in found)} changes wait")
