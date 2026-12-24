"""The layers of the main menu: python tools/make_menu.py [look FOLDER]

Vlad's pictures in tools/menu (a clean background, the logo, the buttons and the reference with the soldier) are cut
into what moves by itself: assets/menu/NAME.png, from the far to the near ones. Under everything that was cut out the
picture is painted on, and each layer goes on beyond the edges of the screen (PAD), so that no holes are seen when the
layers move. scripts/ui/scene.gd moves them. Needs OpenCV (pip install opencv-python-headless).
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FROM, OUT = ROOT / "tools/menu", ROOT / "assets/menu"
W, H, PAD = 1536, 864, 136

# where a thing is, about: a polygon in the pixels of the background; grab() finds its edge
HEAD = [(885, 292), (905, 245), (930, 200), (965, 195), (990, 175), (968, 130), (985, 85), (1030, 70), (1060, 110), (1160, 105), (1165, 80), (1220, 85), (1222, 140), (1200, 175), (1230, 200), (1262, 145), (1310, 160), (1312, 215), (1350, 230), (1350, 300), (1290, 400), (900, 400)]
CASTLE = [(1030, 680), (1080, 580), (1150, 520), (1200, 520), (1225, 480), (1270, 420), (1290, 380), (1310, 385), (1335, 345), (1380, 340), (1385, 250), (1425, 245), (1432, 215), (1452, 215), (1500, 310), (1536, 330), (1536, 864), (1380, 864), (1300, 700)]
SHIP = [(1200, 322), (1290, 295), (1290, 262), (1440, 250), (1440, 312), (1330, 350), (1220, 350)]
HULL = [(1288, 294), (1330, 283), (1328, 275), (1370, 263), (1378, 268), (1404, 259), (1404, 290), (1386, 311), (1362, 319), (1340, 321), (1335, 328), (1303, 333), (1294, 323), (1288, 312)]
POST = [(1387, 362), (1387, 304), (1400, 298), (1401, 262), (1402, 250), (1407, 247), (1414, 257), (1423, 260), (1421, 266), (1416, 270), (1417, 362)]  # of the castle; the ship hangs on it
FLAG_L = [(0, 465), (30, 420), (60, 385), (100, 385), (110, 450), (180, 465), (165, 500), (165, 700), (0, 700)]
FLAG_R = [(1375, 800), (1405, 700), (1412, 612), (1400, 595), (1536, 565), (1536, 800)]
PEAKS = [[(180, 580), (225, 520), (270, 510), (290, 460), (350, 420), (380, 430), (380, 540), (400, 550), (430, 550), (450, 620), (480, 640), (500, 590), (525, 600), (530, 650), (565, 640), (600, 700), (620, 740), (620, 800), (160, 800)],
         [(600, 760), (650, 670), (690, 610), (720, 570), (745, 580), (760, 690), (790, 665), (810, 700), (860, 745), (860, 780), (600, 780)],
         [(800, 670), (840, 640), (880, 555), (905, 555), (930, 610), (960, 640), (1000, 600), (1030, 600), (1060, 650), (1100, 690), (1100, 740), (800, 730)]]
NEAR = [(0, 590), (60, 620), (120, 655), (190, 700), (235, 765), (300, 790), (420, 785), (500, 790), (600, 785), (660, 830), (740, 835), (800, 790), (880, 755), (960, 750), (1080, 775), (1150, 800), (1210, 770), (1290, 720), (1360, 730), (1400, 775), (1470, 750), (1536, 725), (1536, 864), (0, 864)]
SOLDIER = [(668, 545), (780, 490), (810, 455), (815, 380), (880, 355), (885, 310), (930, 297), (975, 315), (985, 365), (1040, 385), (1065, 500), (1055, 590), (1030, 600), (1045, 650), (1055, 705), (985, 705), (940, 625), (905, 660), (800, 665), (805, 590), (840, 565), (800, 545), (770, 575), (680, 575)]  # in the reference, 1280 wide
GUN = [(684, 555), (745, 527), (812, 495)]
SKULL = [(248, 690), (262, 655), (300, 643), (340, 658), (358, 700), (352, 719), (250, 719)]


def read(name):
    return cv2.imread(str(FROM / name), cv2.IMREAD_UNCHANGED) if str(FROM).isascii() else cv2.imdecode(np.fromfile(FROM / name, "uint8"), cv2.IMREAD_UNCHANGED)


def write(path, img):
    cv2.imencode(".png", img, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tofile(path)


def area(points, shape):
    m = np.zeros(shape[:2], "uint8")
    cv2.fillPoly(m, [np.array(points, "int32")], 1)
    return m


def grab(img, points, sure=9, rounds=6, keep=1, line=()):
    """What stands out inside of the polygon: 255 where the thing is. `line`: here it is for certain."""
    cv2.setRNGSeed(7)  # the same cut every time
    m = area(points, img.shape)
    inner = cv2.erode(m, np.ones((sure * 2 + 1,) * 2, "uint8"))
    mask = np.where(m > 0, cv2.GC_PR_BGD, cv2.GC_BGD).astype("uint8")
    mask[inner > 0] = cv2.GC_PR_FGD
    if line:
        cv2.polylines(mask, [np.array(line, "int32")], False, cv2.GC_FGD, 11)
    cv2.grabCut(img, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), rounds, cv2.GC_INIT_WITH_MASK)
    got = ((mask == 1) | (mask == 3)).astype("uint8")
    n, which, stats, _c = cv2.connectedComponentsWithStats(got)
    order = np.argsort(-stats[1:, 4])[:keep] + 1
    got = np.isin(which, order).astype("uint8")
    n, which, stats, _c = cv2.connectedComponentsWithStats(1 - got)  # small holes are filled
    for i in range(1, n):
        if stats[i, 4] < 160:
            got[which == i] = 1
    return got * 255


def dark(img, points, most, least=400):
    """Dark things before the glow: rocks, the head."""
    v = cv2.medianBlur(img, 5).astype(int)
    m = ((v[..., 2] < most) & (area(points, img.shape) > 0)).astype("uint8")
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), "uint8"))
    n, which, stats, _c = cv2.connectedComponentsWithStats(m)
    m = np.isin(which, [i for i in range(1, n) if stats[i, 4] > least]).astype("uint8")
    n, which, stats, _c = cv2.connectedComponentsWithStats(1 - m)
    for i in range(1, n):
        if stats[i, 4] < 2500:
            m[which == i] = 1
    return m * 255


def under(img, hole, reach=70, but=None):
    """Paints the picture on under what was cut out: the surroundings are mirrored inwards at its edge, except for `but`."""
    hole = (hole > 0).astype("uint8")
    d, near = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    y, x = np.where(hole == 0)
    at = np.zeros((near.max() + 1, 2), int)
    at[near[y, x]] = np.stack([y, x], 1)
    j, i = np.where(hole > 0)
    y0, x0 = at[near[j, i]].T
    y1, x1 = np.clip(2 * y0 - j, 0, img.shape[0] - 1), np.clip(2 * x0 - i, 0, img.shape[1] - 1)
    bad = (hole if but is None else np.maximum(hole, but))[y1, x1] > 0
    y1[bad], x1[bad] = y0[bad], x0[bad]
    out = img.copy()
    out[j, i] = img[y1, x1]
    soft = cv2.GaussianBlur(out, (0, 0), 9)  # deep inside nobody looks, the streaks go
    k = (np.clip((d - 18) / reach, 0, 1) * hole)[..., None]
    return (out * (1 - k) + soft * k).astype("uint8")


def ramp(y0, y1):
    """0 above y0, 1 below y1."""
    return np.tile(np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)[:, None], (1, W))


def layer(name, img, alpha):
    """Beyond the edges the picture is mirrored."""
    whole = np.dstack([img, np.clip(alpha * 255, 0, 255).astype("uint8")])
    whole = cv2.copyMakeBorder(whole, PAD, PAD, PAD, PAD, cv2.BORDER_REFLECT_101)
    below = np.arange(whole.shape[0]) - PAD - H
    if name == "near":  # what comes up from below the screen lies in the dark
        whole[..., :3] = whole[..., :3] * np.clip(1 - (below + 16) / 34, 0, 1)[:, None, None]
        whole[below >= 0, :, 3] = 255
    seen = whole[..., 3] > 0
    near = under(whole[..., :3], np.where(seen, 0, 255), 1e9) if not seen.all() else whole[..., :3]  # no dark fringe when it is smoothed
    whole[..., :3] = np.where(cv2.dilate(seen.astype("uint8"), np.ones((5, 5)))[..., None] > 0, near, 0)
    write(OUT / f"{name}.png", whole)
    return whole


def layers():
    bg, ref = read("background.png")[..., :3], read("reference.jpg")[..., :3]
    soft = lambda m, r=0.8: cv2.GaussianBlur(m.astype("float32") / 255, (0, 0), r)  # noqa: E731
    wide = lambda m, n: cv2.dilate(m, np.ones((n, n), "uint8"))  # noqa: E731
    near = grab(bg, NEAR, 14)
    blue = np.clip((bg[..., 0].astype(float) - bg[..., 2] - 25) / 70, 0, 1) * (area(SHIP, bg.shape) > 0)  # the fire of its engines
    ship = np.maximum.reduce([blue * 255, (area(HULL, bg.shape) > 0) * 255.0, (area(POST, bg.shape) > 0) * 255.0]).astype("uint8")
    castle = np.maximum(grab(bg, CASTLE), ship)
    flags = np.maximum(grab(bg, FLAG_L), grab(bg, FLAG_R, 5)) * (near == 0)
    head = dark(bg, HEAD, 95) * (wide(castle, 9) == 0)
    peaks = np.maximum(dark(bg, PEAKS[0], 88), dark(bg, PEAKS[1], 120))
    n, which, stats, _c = cv2.connectedComponentsWithStats(peaks)
    peaks = np.isin(which, [i for i in range(1, n) if stats[i, 4] > 400]).astype("uint8") * np.uint8(255)

    a, b, c = np.linalg.solve(np.array([[530, 515, 1], [882, 299, 1], [1235, 490, 1]], float), -np.array([530**2 + 515**2, 882**2 + 299**2, 1235**2 + 490**2], float))
    x0, y0, r = -a / 2, -b / 2, np.sqrt((a * a + b * b) / 4 - c)
    y, x = np.mgrid[0:H, 0:W]
    disc = np.clip(r + 5 - np.hypot(x - x0, y - y0), 0, 1)

    planet = np.maximum(disc, ramp(500, 590))
    rocks = np.maximum(soft(peaks), ramp(640, 735))
    fort = np.maximum(soft(castle) * (1 - ramp(610, 690)), soft(flags))
    skull = np.where(area(SKULL, ref.shape) > 0, grab(ref, SKULL, 5), 0)

    behind = wide(np.maximum(castle, flags), 9)
    behind[290:370, 1405:1436] = 255  # a scrap of sky between two towers
    back = under(bg, behind * (near == 0))  # the near rocks stay: a second ridge behind them
    sky = under(back, np.maximum.reduce([wide(head, 13) * (np.arange(H) < 296)[:, None], wide(peaks, 9), (wide(disc, 11) > 0.02) * np.uint8(255)]))
    out = {"sky": layer("sky", sky, np.ones((H, W)))}
    out["head"] = layer("head", back, soft(head, 1.2) * (1 - ramp(270, 345)))
    out["planet"] = layer("planet", under(back, wide(peaks, 15)), planet)
    out["rocks"] = layer("rocks", back, rocks)
    out["castle"] = layer("castle", bg, fort)

    man = grab(ref, SOLDIER, 6, line=GUN)
    v = ref.astype(int)
    fire = ((v[..., 2] > 150) & (v[..., 0] < 110) & (v[..., 2] > v[..., 1] * 1.25)).astype("uint8")  # the sky between the arms and the body
    for box in ((840, 470, 912, 552), (1000, 520, 1034, 600)):
        q = np.zeros_like(man)
        q[box[1]:box[3], box[0]:box[2]] = 1
        man[cv2.dilate(fire * q, np.ones((5, 5), "uint8")) > 0] = 0
    n, which, stats, _c = cv2.connectedComponentsWithStats(man)
    man[which != 1 + stats[1:, 4].argmax()] = 0
    big = lambda im: cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)  # noqa: E731
    out["soldier"] = layer("soldier", big(ref), np.clip((big(man).astype("float32") / 255 - 0.35) * 2.5, 0, 1))
    bone = np.clip((big(skull).astype("float32") / 255 - 0.35) * 2.5, 0, 1)
    aside = lambda im: np.roll(im, 365, 1)  # noqa: E731  it lies to the right of the buttons
    bone = aside(bone)
    front = (bg * (1 - bone[..., None]) + aside(big(ref)) * bone[..., None]).astype("uint8")
    out["near"] = layer("near", front, np.maximum(soft(near), bone))
    return out


def logo():
    """The dark sky that was left round it goes: what is dark and hangs together with the edge."""
    img = read("logo.png")
    there = img[..., 3] > 128
    x0, x1, y0, y1 = (f(np.where(there.any(i))[0]) for i in (0, 1) for f in (np.min, np.max))
    img, there = img[y0 - 6:y1 + 7, x0 - 6:x1 + 7], there[y0 - 6:y1 + 7, x0 - 6:x1 + 7]
    v = img[..., :3].astype(int)
    sky = ((cv2.medianBlur(img[..., :3], 5).max(2) < 40) | ((v[..., 0] > v[..., 2] + 14) & (v.max(2) < 100)) | ~there).astype("uint8")
    sky = cv2.morphologyEx(sky, cv2.MORPH_OPEN, np.ones((5, 5), "uint8"))  # it does not creep in through thin gaps
    _n, which = cv2.connectedComponents(sky)
    keep = ((which != which[0, 0]) & there).astype("uint8")
    keep[248:][v.max(2)[248:] < 100] = 0  # a smudge under its point
    keep = cv2.dilate(keep, np.ones((5, 5), "uint8")) * there  # a dark edge stays
    n, which, stats, _c = cv2.connectedComponentsWithStats(keep.astype("uint8"))
    keep = np.isin(which, [i for i in range(1, n) if stats[i, 4] > 700]).astype("float32")
    write(OUT / "logo.png", np.dstack([img[..., :3], (cv2.GaussianBlur(keep, (0, 0), 0.8) * 255).astype("uint8")]))


def plates():
    """A button at rest and one that is chosen, without their words: the caps and one column between them; and the signs."""
    img = read("buttons.png")[..., :3]
    for name, (x0, y0, x1, y1), column, cap in (("plate", (198, 515, 627, 589), (308, 316), 46), ("plate_lit", (178, 341, 648, 440), (270, 320), 62)):
        box = img[y0:y1, x0:x1]
        mid = np.median(img[y0:y1, column[0]:column[1]], 1).astype("uint8")
        out = np.concatenate([box[:, -cap:][:, ::-1], np.repeat(mid[:, None], 8, 1), box[:, -cap:]], 1)
        h, w = out.shape[:2]
        rim = (10, 13) if name == "plate" else (17, 31)  # inside of the frame it is even, or the caps would be seen
        for i in range(rim[0], h - rim[0]):
            corner = max(0, 24 - min(i, h - 1 - i)) if name == "plate" else max(0, 46 - min(i, h - 1 - i)) - 12
            out[i, max(rim[1], corner + 4):w - max(rim[1], corner + 4)] = mid[i]
        y, x = np.mgrid[0:h, 0:w]
        side, top = np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)
        if name == "plate":
            a = np.clip(np.minimum(np.minimum(side + 1, top + 1), (side + top - 19) * 0.7), 0, 1)
        else:  # outside of the frame only its light is left
            a = np.clip(np.minimum(np.minimum(side - 19, top - 9), (side + top - 46) * 0.7), 0, 1)
            red = np.clip((out[..., 2].astype(float) - out[..., 0] - 40) / 170, 0, 1) * np.clip(np.minimum(side, top) / 6, 0, 1)
            out = np.where((a < 1)[..., None], (out * a[..., None] + np.array((10, 60, 255)) * (1 - a[..., None])), out).astype("uint8")
            a = np.maximum(a, red)
        write(OUT / f"{name}.png", np.dstack([out, (a * 255).astype("uint8")]))
    row = np.zeros((48, 48 * 6, 4), "uint8")
    row[..., :3] = 255
    for i, (cx, cy) in enumerate(((252, 391), (251, 472), (252, 552), (251, 630), (251, 710))):  # play, gear, map, bars, door
        v = img[cy - 24:cy + 24, cx - 24:cx + 24].max(2).astype(float)
        row[:, i * 48:i * 48 + 48, 3] = np.clip((v - (170 if i == 0 else 85)) / 40, 0, 1) * 255
    cv2.rectangle(row, (5 * 48 + 20, 8), (5 * 48 + 27, 39), (255, 255, 255, 255), -1)  # a plus: a new game
    cv2.rectangle(row, (5 * 48 + 8, 20), (5 * 48 + 39, 27), (255, 255, 255, 255), -1)
    write(OUT / "signs.png", row)


SHIFT = {"sky": 4, "head": 8, "planet": 14, "rocks": 22, "castle": 32, "soldier": 45, "near": 70}  # at 1920


def seen(them, mx, my, only=None):
    """What the screen shows with the mouse at (mx, my), from -1 to 1."""
    out = np.zeros((H, W, 3), "float32")
    out[:] = (255, 0, 255)
    for name, img in them.items():
        if only and name not in only:
            continue
        dx, dy = -mx * SHIFT[name] / 1.25, -my * SHIFT[name] / 2.5
        part = cv2.warpAffine(img, np.array([[1, 0, dx - PAD], [0, 1, dy - PAD]], float), (W, H)).astype("float32")
        a = part[..., 3:] / 255
        out = out * (1 - a) + part[..., :3] * a
    return out.astype("uint8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    logo()
    plates()
    them = layers() if sys.argv[-1] != "small" else {}
    if sys.argv[1:2] == ["look"] and them:
        to = Path(sys.argv[2])
        write(to / "m0.png", seen(them, 0, 0))
        half = lambda im: cv2.resize(im, (768, 432), interpolation=cv2.INTER_AREA)  # noqa: E731
        write(to / "m4.png", np.vstack([np.hstack([half(seen(them, x, y)) for x in (-1, 1)]) for y in (-1, 1)]))
        write(to / "ml.png", np.vstack([np.hstack([half(seen(them, 0, 0, [n])) for n in p]) for p in (("sky", "head"), ("planet", "rocks"), ("castle", "near"))]))
