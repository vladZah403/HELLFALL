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
FOES = json.loads((ROOT / "data/enemies.json").read_text(encoding="utf-8"))


def read(path):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))["edits"]
    except (ValueError, KeyError, TypeError) as e:
        sys.exit(f"{path} is damaged: {e}")


def same(a, b):
    return bool(a and b) and a[0] == b[0] and abs(a[1] - b[1]) < 0.02 and abs(a[2] - b[2]) < 0.02


def neat(line):
    return line and [int(v) if isinstance(v, float) and v == int(v) else v for v in line]


def bake(name, things, edits=None):
    """Puts the kept changes on the things of a level, all at once; gives back those whose thing is not there any more. A monster
    taken away leaves its line as "-hunter": who is an elite one hangs on the places of the others."""
    lost, used, new, extra = [], set(), list(things), []
    for was, now in read(KEPT / f"{name}.json") if edits is None else edits:
        no = next((i for i, t in enumerate(things) if i not in used and same(t, was)), None)
        if no is not None:
            used.add(no)
            new[no] = neat(now) or (["-" + was[0], *neat(was)[1:]] if was[0].lstrip("^") in FOES else None)
        elif now and any(same(t, now) for t in things):
            pass  # it is there already
        elif was is None:
            extra.append(neat(now))
        else:
            lost.append([was, now])
            print(f"EDIT LOST: {name}: {was} -> {now}")
    things[:] = [t for t in new if t] + extra
    return lost


def join(kept, new):
    """Later changes of the same thing become one with the first. The later ones are about the level as the first left it."""
    out, used = [list(e) for e in kept], set()
    for was, now in new:
        no = next((i for i, e in enumerate(kept) if was and i not in used and same(e[1], was)), None)
        if no is None:
            out.append([was, now])
        else:
            used.add(no)
            out[no][1] = now
    return [e for e in out if (e[0] or e[1]) and neat(e[0]) != neat(e[1])]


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
    lost = [line for line in run.stdout.splitlines() if "EDIT LOST" in line]
    if run.returncode or lost:
        if before is None:
            kept.unlink()
        else:
            kept.write_bytes(before)
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / f"tools/make_{name}.py")], cwd=ROOT, capture_output=True)
        sys.exit("nothing taken over, the changes still wait:\n" + ("\n".join(lost) or run.stderr[-1500:]))
    print("all of them are in the level")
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
