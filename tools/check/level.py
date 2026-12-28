"""One level in one go: builds it, compares it with the committed one, checks it and pictures what changed.
bash tools/check/run.sh level plateau [--bot] [--all-pictures] [--at=x;z[;1] ...] [--with=FILE.json]

--bot: a bot plays it as well, that takes minutes. --all-pictures: of every changed place, not only of the 8 largest.
--at: this place too, with a third number on the second floor. --with: this file instead of what the generator makes; the
level's own file is put back afterwards."""
import json
import math
import os
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from rooms import KNOWN, Rooms, turn_of  # noqa: E402

LEVELS = ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell"]
FOES = json.loads((ROOT / "data/enemies.json").read_text(encoding="utf-8"))
SPOTS, NEAR = 8, 3.0  # so many pictures; what lies nearer together is one place
EYE, WIDE = 1.48, (640, 360)
QUIET = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}


def run(cmd, log, seconds):
    """(its output, None or what went wrong)"""
    wrong = None
    try:
        p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds, **QUIET)
        said, code = p.stdout, p.returncode
    except subprocess.TimeoutExpired as e:
        said, code, wrong = e.stdout or b"", None, f"stopped after {seconds} s without a result"
    said = said.decode("utf-8", "replace")
    log.write_text(said, encoding="utf-8")
    return said, code, wrong


def check(name, cmd, log, seconds, done):
    """(name, the lines of what it found). `done`: the beginnings of lines it always ends with; without them it has crashed."""
    said, code, wrong = run(cmd, log, seconds)
    lines = said.splitlines()
    ends = [next((s for s in lines if s.startswith(d)), None) for d in done]
    found = [s.strip() for s in lines if "SCRIPT ERROR" in s or "Parse Error" in s][:5]
    if wrong or None in ends:
        return name, found + [f"NO RESULT: {wrong or f'crashed, code {code}'}, see {log}"]
    if all(" OK" in s for s in ends):
        return name, found
    noise = ("Godot", "ERROR", "WARNING", "at:", "Vulkan", "D3D12", "ok ")
    return name, found + [s.strip() for s in lines if s.strip() and not s.strip().startswith(noise) and " OK" not in s and not (s in ends and " FOUND" in s)][:15] or [f"failed, see {log}"]


# ---------- what is different ----------

class Storeys:
    def __init__(self, d):
        legend = {**d["legend"], " ": {"solid": True}}
        self.d = d
        self.maps = [Rooms(g, legend, d.get("slants", [])) for g in (d["rows"], d.get("upper")) if g]

    def floor(self, x, z, up):
        return self.maps[up].floor(x, z) if up < len(self.maps) else None

    def storey(self, x, y, z):
        """Of something that hangs or lies at the height y."""
        high = self.floor(x, z, 1)
        return int(high is not None and y > high - 0.3)


def middle(p):
    """Where a prop is, or None."""
    for k in ("at", "from"):
        if isinstance(p.get(k), list) and len(p[k]) == 3:
            return p[k]
    if "path" in p and p["path"] and isinstance(p["path"][0], list) and len(p["path"][0]) == 3:
        return p["path"][len(p["path"]) // 2]
    if "box" in p:
        a, b, c, d = p["box"]
        return [(a + c) / 2, 1.0, (b + d) / 2]
    return None


def differences(old, new):
    """([x, z, storey, height over the floor or None, what, turn] of all that changed, a line that counts it)"""
    s, spots, count = Storeys(new), [], []
    for kind, where in (("things", lambda t: (t[1], None, t[2])), ("props", middle)):
        a, b = (Counter(json.dumps(t, ensure_ascii=False, sort_keys=True) for t in d.get(kind, [])) for d in (old, new))
        gone, come = ([json.loads(t) for t in q.elements()] for q in (a - b, b - a))
        name = (lambda t: t[0]) if kind == "things" else (lambda t: t["what"])
        moved = 0
        for t in come:
            p = where(t)
            same = [o for o in gone if name(o) == name(t) and p and where(o)]
            word = "new"
            if same:
                was = min(same, key=lambda o: math.dist((where(o)[0], where(o)[2]), (p[0], p[2])))
                gone.remove(was)
                moved, word = moved + 1, "changed"
            if p:
                up = int(name(t).startswith("^")) if kind == "things" else s.storey(*p)
                y = None if kind == "things" else p[1] - (s.floor(p[0], p[2], up) or 0)
                spots.append([p[0], p[2], up, y, f"{word} {name(t)}", turn_of(t) if kind == "things" else None])
        for t in gone:
            p = where(t)
            if p:
                spots.append([p[0], p[2], int(name(t).startswith("^")) if kind == "things" else s.storey(*p), None, f"gone {name(t)}", None])
        count.append(f"{kind}: {len(come) - moved} new, {len(gone)} gone, {moved} moved or changed")
    cells = 0
    for up, key in enumerate(("rows", "upper")):
        a, b = old.get(key) or [], new.get(key) or []
        if (len(a), len(a[0]) if a else 0) != (len(b), len(b[0]) if b else 0):
            count.append(f"{key}: another size, {len(a)} rows were, {len(b)} are")
            continue
        for z, (p, q) in enumerate(zip(a, b)):
            for x, (c, k) in enumerate(zip(p, q)):
                if (c != " " or k != " ") and old["legend"].get(c) != new["legend"].get(k):
                    cells += 1
                    spots.append([x + 0.5, z + 0.5, up, None, "cell", None])
    more = [k for k in sorted(set(old) | set(new)) if k not in ("things", "props", "rows", "upper", "legend") and old.get(k) != new.get(k)]
    return spots, ", ".join([*count, f"cells of the map: {cells}"]) + (f", also: {', '.join(more)}" if more else "")


def accepted(line, old, spots):
    """A BAD SPOT of the generator that is in the committed level as well, and nothing has changed round it."""
    what, x, z = line.removeprefix("BAD SPOT: ").split(": ")[0].replace(",", "").split()
    at = float(x), float(z)
    return any(t[0] == what and math.dist(t[1:3], at) < 1.5 for t in old["things"]) and all(math.dist(q[:2], at) > 4 for q in spots)


def upstairs(d, s):
    """What reasons.py asks of the ground floor, of the second one: nothing in a wall, nothing in its neighbour."""
    things = [t for t in d["things"] if t[0].startswith("^") and KNOWN.get(t[0][1:], {}).get("radius")]
    for n, t in enumerate(things):
        if s.floor(t[1], t[2], 1) is None:
            yield f"{t[0]} {t[1]}, {t[2]}: in a wall or over the edge"
        for o in things[n + 1:]:
            if math.dist(t[1:3], o[1:3]) < (KNOWN[t[0][1:]]["radius"] + KNOWN[o[0][1:]]["radius"]) * 0.72 and not t[0] == o[0] == "^shelf":
                yield f"{t[0]} {t[1]}, {t[2]}: stands in {o[0]} {o[1]}, {o[2]}"


def places(spots):
    """What lies near together is one place: lists of spots, the largest first."""
    out = []
    for s in spots:
        home = next((p for p in out if p[0][2] == s[2] and math.dist(p[0][:2], s[:2]) < NEAR), None)
        out.append([s]) if home is None else home.append(s)
    return sorted(out, key=lambda p: -sum(0.1 if s[4] == "cell" else 1 for s in p))


# ---------- from where one sees it ----------

def view(s, spot):
    """[x, z, degrees, degrees down, storey] some metres away, on the same floor, with nothing between; None: there is no such place."""
    x, z, up, high, _what, turn = spot
    y = s.floor(x, z, up)
    if y is None:  # in a wall or on it: the floor beside it
        beside = [(x + 0.6 * math.cos(a), z + 0.6 * math.sin(a)) for a in (i * math.pi / 4 for i in range(8))]
        x0, z0, y = next(((a, b, s.floor(a, b, up)) for a, b in beside if s.floor(a, b, up) is not None), (x, z, None))
        if y is None:
            return None
    big = []
    for t in s.d["things"]:
        k = KNOWN.get(t[0].lstrip("^"), {"radius": 0.3, "height": 1} if t[0] == "canister" else {"radius": 0.6, "height": 2} if t[0].lstrip("^") in FOES else {})
        if k.get("radius") and int(t[0].startswith("^")) == up and math.dist(t[1:3], (x, z)) < 7:
            big.append((t[1], t[2], k["radius"], k.get("height", 0)))
    best = None
    for i in range(32):
        a = i * math.pi / 16
        for far in (3.0, 3.5, 2.5, 4.0):
            px, pz = x + math.cos(a) * far, z + math.sin(a) * far
            ring = [(px + r * math.cos(q * math.pi / 4), pz + r * math.sin(q * math.pi / 4)) for r in (0, 0.45) for q in range(8)]
            if any((f := s.floor(u, v, up)) is None or abs(f - y) > 0.5 for u, v in ring) or not s.maps[up].plain(px, pz):
                continue
            if any(math.dist((px, pz), t[:2]) < t[2] + 0.5 for t in big):
                continue
            line = [(px + (x - px) * k / 40, pz + (z - pz) * k / 40) for k in range(41)]
            line = [q for q in line if math.dist(q, (x, z)) > 0.7]
            if any((f := s.floor(*q, up)) is None or f > y + 0.8 for q in line):
                continue
            hidden = sum(any(math.dist(q, t[:2]) < t[2] + 0.1 for q in line) for t in big if t[3] > 0.8 and math.dist(t[:2], (x, z)) > 0.3)
            front = math.cos(a - math.radians(90 - turn)) if turn is not None else 0.0  # a turn of 0 looks to +z, of 90 to +x
            score = -3 * hidden + front - abs(far - 3.0) * 0.4
            if best is None or score > best[0]:
                best = score, px, pz, far, a
    if not best:
        return None
    _, px, pz, far, a = best
    aim = high if high is not None else 0.6
    stands = s.floor(px, pz, up)
    down = math.degrees(math.atan2(stands + EYE - y - aim, far))
    return [round(px, 2), round(pz, 2), round(math.degrees(a + math.pi) % 360, 1), round(max(-40, min(55, down)), 1), up]


def shoot(no, views, folder):
    """The pictures of one start of the game: ({name: file}, what went wrong)."""
    names = [";".join(f"{v:g}" for v in (w if w[4] else w[:4])) for w in views]
    own = ROOT / "override.cfg"  # the window takes no focus; one that is there already belongs to another check
    for _ in range(60):
        try:
            with own.open("x") as f:
                f.write("[display]\n\nwindow/size/no_focus=true\n")
            break
        except FileExistsError:
            time.sleep(1)
    else:
        return {}, "NO PICTURES: override.cfg of another run was there for a minute"
    try:
        said, code, wrong = run([os.environ["GODOT"], "--path", ".", "--resolution", "%dx%d" % WIDE, "--position", "4000,0", "--", f"--shots={folder.as_posix()}", f"--level={no}", "--view=" + ",".join(names)], folder / "log.txt", 150)
    finally:
        own.unlink(missing_ok=True)
    made = {n: folder / f"{n.replace(';', '_')}.png" for n in names}
    made = {n: f for n, f in made.items() if f.exists()}
    if wrong or len(made) < len(set(names)) or "SCRIPT ERROR" in said:
        wrong = f"PICTURES: {len(made)} of {len(set(names))} were made, {wrong or f'code {code}'}, see {folder / 'log.txt'}"
    return {i: made[n] for i, n in enumerate(names) if n in made}, wrong


def sheet(pictures, titles, out):
    across = 1 if len(titles) == 1 else 2
    w, h = WIDE[0], WIDE[1] + 26
    big = Image.new("RGB", (w * across, h * math.ceil(len(titles) / across)), (16, 20, 24))
    draw, font = ImageDraw.Draw(big), ImageFont.load_default(15)
    for i, title in enumerate(titles):
        x, y = i % across * w, i // across * h
        draw.text((x + 6, y + 4), title, (255, 214, 140), font=font)
        if i in pictures:
            with Image.open(pictures[i]) as one:
                big.paste(one.convert("RGB").resize(WIDE), (x, y + 26))
            draw.rectangle((x + w // 2 - 24, y + 26 + WIDE[1] // 2 - 24, x + w // 2 + 24, y + 26 + WIDE[1] // 2 + 24), outline=(255, 214, 140))
    big.save(out)


# ---------- all of it ----------

def main():
    began = time.time()
    asked = sys.argv[1:]
    names = [a for a in asked if not a.startswith("--")]
    options = [a for a in asked if a.startswith("--")]
    strange = [a for a in options if a not in ("--bot", "--all-pictures") and not a.startswith(("--at=", "--with="))]
    if len(names) != 1 or names[0] not in LEVELS or strange:
        print(__doc__, f"\nlevels: {' '.join(LEVELS)}", f"\nunknown: {' '.join(strange)}" if strange else "")
        return 2
    name = names[0]
    no = LEVELS.index(name) + 1
    logs = Path(os.environ["LOGS"]) / time.strftime(f"level_{name}_%m%d_%H%M%S")
    logs.mkdir(parents=True)
    file = ROOT / f"data/levels/{name}.json"
    own = file.read_bytes()
    other = next((a[7:] for a in options if a.startswith("--with=")), None)
    found, spoken = [], []
    try:
        if other:
            file.write_bytes(Path(other).read_bytes())
        else:
            said, code, wrong = run([sys.executable, "-X", "utf8", f"tools/make_{name}.py"], logs / "make.txt", 120)
            if wrong or code:
                print(f"NOT BUILT, {wrong or f'code {code}'}:", *said.strip().splitlines()[-4:], sep="\n  ")
                file.write_bytes(own)
                return 1
            spoken = [q for q in said.splitlines() if q.startswith("BAD SPOT")]
            found.append(("edits", [q for q in said.splitlines() if q.startswith("EDIT LOST")]))  # see tools/edits.py
        new = json.loads(file.read_text(encoding="utf-8"))
        old = json.loads(subprocess.run(["git", "show", f"HEAD:data/levels/{name}.json"], cwd=ROOT, capture_output=True, check=True, **QUIET).stdout.decode("utf-8"))
        spots, count = differences(old, new)
        print(f"{name}: {'nothing changed' if not spots and new == old else count}", flush=True)

        known = [q for q in spoken if accepted(q, old, spots)]
        found += [("build", [q]) for q in spoken if q not in known]
        if known:
            print(f"  {len(known)} BAD SPOTs that the committed level has too, nothing near them changed: {logs / 'make.txt'}")

        s, omitted = Storeys(new), 0
        found.append(("upstairs", list(upstairs(new, s))))
        shown = places(spots)
        if "--all-pictures" not in options:
            omitted, shown = max(0, len(shown) - SPOTS), shown[:SPOTS]
        for a in options:
            if a.startswith("--at="):
                v = [float(q) for q in a[5:].split(";")]
                shown.append([[v[0], v[1], int(len(v) > 2 and v[2] > 0), None, "asked for", None]])
        views, titles = [], []
        for p in shown:
            thing = next((q for q in p if q[4] != "cell"), p[0])  # a thing says more than a bare cell
            w = next(filter(None, (view(s, q) for q in [thing, *p])), None)
            where = f"{thing[0]:g}, {thing[1]:g}{' upstairs' if thing[2] else ''}"
            what = ", ".join(f"{n}x {k}" if n > 1 else k for k, n in Counter(q[4] for q in p).most_common(3))
            if w:
                views.append(w)
                titles.append(f"{len(titles) + 1}  ({where})  {what}")
            else:
                print(f"  no picture of {where} ({what}): nowhere to stand before it")

        py, godot = [sys.executable, "-X", "utf8"], [os.environ["GODOT"], "--headless", "--path", ".", "-s"]
        jobs = [("reasons", [*py, "tools/check/reasons.py", name], 60, ["reasons:"]), ("openings", [*py, "tools/check/openings.py", name], 60, ["openings:"]),
                ("slits", [*py, "tools/check/slits.py", name], 60, ["slits:"]), ("pockets", [*py, "tools/check/pockets.py", name], 120, ["pockets:"]),
                ("places", [*godot, "res://tools/check/places.gd", "--", f"--level={no}"], 120, ["places:"])]
        if "--bot" in options:
            jobs.append(("bot", [*godot, "res://tools/check/play_check.gd", "--", f"--level={no}", "--skill=1", "--seed=1"], 900, ["play_check"]))
        with ThreadPoolExecutor(len(jobs) + 1) as pool:  # at most three of them are the game itself
            going = [pool.submit(check, n, cmd, logs / f"{n}.txt", seconds, done) for n, cmd, seconds, done in jobs]
            pictures = pool.submit(shoot, no, views, logs) if views else None
            results = [g.result() for g in going]
            made, wrong = pictures.result() if pictures else ({}, None)
        found += results
        if wrong:
            found.append(("pictures", [wrong]))
        if made:
            sheet(made, titles, logs / "sheet.png")
    finally:
        if other:
            file.write_bytes(own)

    bad = 0
    for what, lines in found:
        bad += len(lines)
        for line in lines:
            print(f"  {what}: {line[:300]}")
    if "--bot" in options:
        print(" ", next((q for q in (logs / "bot.txt").read_text(encoding="utf-8").splitlines() if q.startswith("play_check")), "the bot said nothing")[:300])
    print(f"  pictures: {logs / 'sheet.png'}" + (f" ({omitted} smaller places left out, --all-pictures shows them)" if omitted else "") if made else "  no pictures: " + ("nothing changed and no --at" if not shown else "see above"))
    print(f"level {name}: {'OK' if not bad else f'{bad} FOUND'}, {', '.join(n for n, *_ in jobs)}, {time.time() - began:.0f} s")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
