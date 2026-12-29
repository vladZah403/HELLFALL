"""What somebody wrote on the walls with blood: python tools/make_words.py [look FILE]

assets/words/ID.png, 64 pixels to the metre like the other marks. Every letter is drawn with a finger: strokes that
shake, thin out and run down. The levels name them under "props": {"what": "words", "id": ..., "at": ..., "out": ...}.
"""
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets/words"
SHADES = [(70, 6, 5), (128, 12, 10), (172, 18, 14), (206, 30, 22)]
# letters on a grid of 4 x 6; strokes of points, o: a curve through them
FONT = {
    "А": ["0,6 2,0 4,6", "1,4 3,4"], "Б": ["4,0 0,0 0,6 3,6 4,5 4,4 3,3 0,3"], "В": ["0,0 0,6 3,6 4,5 3,3 0,3", "3,3 4,1 3,0 0,0"], "Г": ["4,0 0,0 0,6"],
    "Д": ["0,7 0,5 4,5 4,7", "1,5 2,0 3,5"], "Е": ["4,0 0,0 0,6 4,6", "0,3 3,3"], "Ж": ["0,0 4,6", "4,0 0,6", "2,0 2,6"], "З": ["0,1 2,0 4,1 2,3 4,5 2,6 0,5"],
    "И": ["0,0 0,6 4,0 4,6"], "Й": ["0,0 0,6 4,0 4,6", "1,-1 3,-1"], "К": ["0,0 0,6", "4,0 0,3 4,6"], "Л": ["0,6 2,0 4,6"], "М": ["0,6 0,0 2,4 4,0 4,6"], "Н": ["0,0 0,6", "4,0 4,6", "0,3 4,3"],
    "О": ["2,0 0,2 0,4 2,6 4,4 4,2 2,0"], "П": ["0,6 0,0 4,0 4,6"], "Р": ["0,6 0,0 3,0 4,1.5 3,3 0,3"], "С": ["3.7,0.3 2,0 0.2,1.6 0.2,4.4 2,6 3.7,5.7"], "Т": ["0,0 4,0", "2,0 2,6"], "У": ["0,0 2,3", "4,0 1,6"],
    "Ф": ["2,-0.5 2,6", "2,1 0,2 0,3 2,4 4,3 4,2 2,1"], "Х": ["0,0 4,6", "4,0 0,6"], "Ц": ["0,0 0,6 4,6 4.6,7", "3.6,0 3.6,6"], "Ч": ["0,0 0,3 4,3", "4,0 4,6"], "Ш": ["0,0 0,6 4,6 4,0", "2,0 2,6"],
    "Щ": ["0,0 0,6 4,6 4.6,7", "2,0 2,6", "4,0 4,6"], "Ъ": ["0,0 1,0 1,6 3,6 4,4.5 1,3"], "Ы": ["0,0 0,6 2,6 2.6,4.5 0,3", "4,0 4,6"], "Ь": ["0,0 0,6 3,6 4,4.5 3,3 0,3"], "Э": ["0,1 2,0 4,2 4,4 2,6 0,5", "1.5,3 4,3"],
    "Ю": ["0,0 0,6", "0,3 1.4,3", "3,0 1.4,2 1.4,4 3,6 4.4,4 4.4,2 3,0"], "Я": ["4,6 4,0 1,0 0,1.5 1,3 4,3", "2,3 0,6"],
    "0": ["2,0 0,2 0,4 2,6 4,4 4,2 2,0"], "1": ["1,1 2,0 2,6"], "4": ["3,6 3,0 0,4 4,4"], "3": ["0,1 2,0 4,1 2,3 4,5 2,6 0,5"], "9": ["4,2 2,3 0,2 1,0 3,0 4,2 3,6"], "2": ["0,1 2,0 4,2 0,6 4,6"], "!": ["2,0 2,4", "2,5.6 2,6"], "?": ["0,1 2,0 4,1.5 2,3 2,4", "2,5.6 2,6"],
    "|": ["1,0 1,6"], "#": ["0,0 0,6", "1.1,0 1.1,6", "2.2,0 2.2,6", "3.3,0 3.3,6", "-0.5,4.6 3.9,1.2"], "^": ["2,6 2,0", "0,2.4 2,0 4,2.4"], ">": ["0,3 5,3", "3,1 5,3 3,5"], "<": ["5,3 0,3", "2,1 0,3 2,5"],
}
WORDS = {  # id: (the lines, how high a letter is in metres)
    # the laboratories
    "no_sleep": ("НЕ СПИ\nОНО РАСТЁТ", 0.34), "hollow": ("ТУТ ПУСТО\nСТУЧИ !", 0.3), "bridge_up": ("МОСТ\nНАВЕРХУ ^", 0.36), "under_water": ("ОНИ\nПОД ВОДОЙ", 0.36), "dont_open": ("НЕ\nОТКРЫВАЙ", 0.36),
    "sorry": ("МАМА\nПРОСТИ", 0.34), "saw_door": ("Я ВИДЕЛ\nДВЕРЬ", 0.36), "behind_them": ("ЗА НИМИ\nСКВОЗИТ", 0.3), "nine": ("ОБРАЗЕЦ 9\nЭТО Я", 0.34), "feed": ("КОРМИ ИХ", 0.36), "still_alive": ("ОН ЖИВОЙ\nРЕЖЬ\nДАЛЬШЕ", 0.3),
    "hears": ("ОНО\nСЛЫШИТ", 0.42), "draught": ("ВОЗДУХ <", 0.32), "no_down": ("ВНИЗ\nНЕЛЬЗЯ", 0.42), "god_below": ("БОГ СПИТ\nПОД ЯДРОМ", 0.34), "root": ("МЫ\nКОРЕНЬ", 0.46), "days": ("#####\n####|||", 0.3), "run": ("БЕГИ", 0.6),
    # the dock
    "back": ("НЕ ХОДИ\nТУДА", 0.36), "breathe": ("ОНИ ДЫШАТ", 0.36), "lever_up": ("РЫЧАГ\nНА КРЫШЕ", 0.34), "counted": ("НАС БЫЛО\n14", 0.4), "orders": ("ПРИКАЗ\nМОЛЧАТЬ", 0.42),
    # the plateau
    "storm_wait": ("ЖДИ ШКВАЛ\nИ БЕГИ", 0.36), "from_above": ("ОНИ ВИДЯТ\nСВЕРХУ", 0.34), "no_ship": ("КОРАБЛЯ\nНЕ БУДЕТ", 0.36), "forty": ("40 ДНЕЙ\nБУРИ", 0.38), "not_ours": ("ЭТО НЕ НАШ\nГОЛОС", 0.34), "sky_looks": ("НЕБО\nСМОТРИТ", 0.38),
    # the forge
    "hot_plates": ("ПЛИТЫ\nЖГУТ", 0.4), "ort": ("ОРТ БЫЛ\nЧЕЛОВЕКОМ", 0.34), "more_heat": ("ЕМУ\nХОЛОДНО", 0.42), "feed_fire": ("МЫ ДРОВА", 0.42), "dont_wake": ("НЕ БУДИ\nСТРАЖА", 0.42),
    # the cathedral
    "kneel": ("НА КОЛЕНИ", 0.42), "flesh_word": ("ПЛОТЬ ЕСТЬ\nСЛОВО", 0.38), "chosen": ("ТЕБЯ\nВЫБРАЛИ", 0.42), "sing": ("ПОЙ ПОКА\nДЫШИШЬ", 0.38),
    "no_exit": ("ВЫХОДА\nНЕТ", 0.42), "save_us": ("СПАСИ НАС", 0.4), "alone": ("Я ОДИН", 0.36), "he_is_dead": ("ДИСПЕТЧЕР\nМЁРТВ", 0.5), "who_speaks": ("КТО С ТОБОЙ\nГОВОРИТ ?", 0.36), "forty_days": ("#### ####", 0.3),
}
SIGNS = {"eye": 3.2}  # drawn below: a circle with an eye, on a floor
STARS = {"star": 2.6, "star_big": 9.0}  # five points in two rings; the large one on the floor of a hall
SKULLS = {"skull": 1.5, "skull_big": 2.7}  # the horned skull on the banners of Hell: the monsters paint it where they were
PPM = 64


def curve(points, step=0.02):
    """Rounded a little at its corners."""
    p = np.array(points, float)
    for _ in range(2):
        q = [p[0]]
        for a, b in zip(p, p[1:]):
            q += [a * 0.8 + b * 0.2, a * 0.2 + b * 0.8]
        p = np.array(q + [p[-1]])
    out = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(np.hypot(*(b - a)) / step))
        out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
    return np.concatenate(out + [p[-1:]])


def paint(strokes, w, h, finger, rng, runs=0.55):
    """strokes: curves in metres; -> how much blood lies on each pixel."""
    yy, xx = np.mgrid[0:h, 0:w]
    wet = np.zeros((h, w))

    def dab(x, y, r, much=1.0):
        x0, x1, y0, y1 = int(max(0, x - r - 2)), int(min(w, x + r + 3)), int(max(0, y - r - 2)), int(min(h, y + r + 3))
        if x0 < x1 and y0 < y1:
            d = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y)
            wet[y0:y1, x0:x1] = np.maximum(wet[y0:y1, x0:x1], np.clip(r - d + 0.7, 0, 1) * much)

    for s in strokes:
        n = len(s)
        shake = np.cumsum(rng.normal(0, 0.0016, (n, 2)), 0)
        shake -= shake.mean(0)
        for i, (x, y) in enumerate(s + shake):
            t = i / max(1, n - 1)
            r = finger * (1.12 - 0.42 * t + 0.16 * np.sin(i * 0.21 + rng.random() * 0.4))
            dab(x * PPM, y * PPM, r, 1.0 - 0.35 * t * rng.random())
        for _ in range(rng.poisson(runs * 1.6)):  # it runs down
            low = s[s[:, 1] >= s[:, 1].max() - 0.05]  # from below: above it would close the letters
            x, y = low[rng.integers(len(low))] * PPM
            long, r = rng.uniform(5, 24), rng.uniform(0.7, 1.3)
            for k in range(int(long)):
                dab(x + 0.5 * np.sin(k * 0.3), y + k, r * (1 - 0.5 * k / long))
            dab(x + 0.5 * np.sin(long * 0.3), y + long, r + 0.5)
    for _ in range(int(w * h / 900)):
        if rng.random() < 0.5:
            dab(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.3, 1.1), 0.8)
    return wet


def picture(wet, rng):
    grain = rng.random(wet.shape)
    out = np.zeros((*wet.shape, 4), "uint8")
    on = wet > 0.3 + 0.25 * grain
    low = np.pad(on, 1)
    edge = on & ~(low[:-2, 1:-1] & low[2:, 1:-1] & low[1:-1, :-2] & low[1:-1, 2:])
    shade = np.clip((wet * 3.2 - edge * 1.4 - grain * 0.9).astype(int), 0, 3)
    out[on, :3] = np.array(SHADES)[shade[on]]
    out[on, 3] = 245
    return Image.fromarray(out)


def words(name):
    text, high = WORDS[name]
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    lines = text.replace("Ё", "Е").split("\n")
    unit, strokes, y, widest = high / 6, [], 0.14, 0.0
    ends = []
    for line in lines:
        x, mine = 0.0, []
        for ch in line:
            if ch == " ":
                x += 2.6
                continue
            big, lean, drop = rng.uniform(0.88, 1.14), rng.uniform(-0.07, 0.07), rng.uniform(-0.5, 0.5)
            for s in FONT[ch]:
                p = np.array([[float(v) for v in q.split(",")] for q in s.split(" ")])
                p = p * big + rng.normal(0, 0.12, p.shape)
                p[:, 0] += (6 - p[:, 1]) * lean
                mine.append((p + (x, drop)) * unit + (0, y))
            x += (4 * big if ch not in "|" else 1.4) + 1.5
        ends.append((mine, (x - 1.5) * unit))
        widest = max(widest, ends[-1][1])
        y += high * 1.42
    for mine, long in ends:
        for p in mine:
            strokes.append(curve(p + ((widest - long) / 2 + 0.12, 0)))
    w, h = int((widest + 0.3) * PPM), int((y + 0.22) * PPM)
    return picture(paint(strokes, w, h, max(1.5, high * PPM * 0.084), rng), rng)


def sign(name):
    rng = np.random.default_rng(9)
    m = SIGNS[name]
    c, r = m / 2, m * 0.42
    ring = lambda k, a0=0.0, a1=360.0, n=60: np.array([(c + np.cos(np.radians(a)) * r * k, c + np.sin(np.radians(a)) * r * k) for a in np.linspace(a0, a1, n)])  # noqa: E731
    lid = lambda up: np.array([(c + r * 0.62 * t, c + up * r * 0.3 * (1 - t * t)) for t in np.linspace(-1, 1, 20)])  # noqa: E731
    strokes = [ring(1.0), ring(0.86), lid(1), lid(-1), ring(0.2)] + [np.array([(c, c - r * 0.2), (c, c + r * 0.2)])]
    for i in range(12):
        a = np.radians(i * 30 + 15)
        strokes.append(np.array([(c + np.cos(a) * r * k, c + np.sin(a) * r * k) for k in (0.88, 1.1 + 0.05 * (i % 2))]))
    return picture(paint([curve(s) for s in strokes], int(m * PPM), int(m * PPM), 2.6, rng, 0.0), rng)


def star(name):
    """Five points down, two rings, marks between them."""
    m, rng = STARS[name], np.random.default_rng(zlib.crc32(name.encode()))
    c, r = m / 2, m * 0.44
    at = lambda a, k: (c + np.sin(np.radians(a)) * r * k, c + np.cos(np.radians(a)) * r * k)  # noqa: E731
    ring = lambda k: np.array([at(a, k) for a in np.linspace(4, 366, int(m * 150))])  # noqa: E731
    line = lambda p, q: np.array([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q])  # noqa: E731
    strokes = [ring(1.0), ring(0.84)] + [curve(line(at(i * 144, 0.84), at(i * 144 + 144, 0.84))) for i in range(5)]
    for i in range(15):
        a = i * 24 + 12
        strokes.append(curve(line(at(a - 3, 0.88), at(a + 3, 0.96))))
        if i % 3:
            strokes.append(curve(line(at(a + 3, 0.88), at(a - 3 * (i % 2), 0.97))))
    return picture(paint(strokes, int(m * PPM), int(m * PPM), 2.6 if m < 4 else 6.5, rng, 0.5 if m < 4 else 0.0), rng)


def skull(name):
    """Traced from the banner in the menu, smeared on with a paw."""
    m, rng = SKULLS[name], np.random.default_rng(zlib.crc32(name.encode()))
    big, size = 4, int(m * PPM)
    im = Image.new("L", (size * big, size * big))
    d = ImageDraw.Draw(im)
    s = size * big / 560
    at = lambda pts, flip: [((280 + (x - 228) * (-1 if flip else 1)) * s, (y - 95) * s) for x, y in pts]  # noqa: E731
    d.ellipse((*at([(150, 238)], False)[0], *at([(306, 390)], False)[0]), fill=255)
    d.polygon(at([(196, 330), (260, 330), (252, 440), (204, 440)], False), fill=255)  # the bridge of its nose
    for flip in (False, True):
        for pts in ([(105, 118), (62, 156), (40, 204), (52, 262), (98, 306), (152, 326), (168, 282), (118, 244), (92, 198), (96, 154)], [(80, 372), (108, 338), (134, 348), (152, 384), (204, 372), (228, 470), (170, 462), (150, 440), (130, 462), (112, 440), (92, 424)],
                    [(166, 430), (228, 430), (228, 505), (190, 502), (188, 580), (176, 572), (162, 580)], [(212, 480), (228, 480), (228, 622), (216, 606)]):
            d.polygon(at(pts, flip), fill=255)
        d.polygon(at([(138, 352), (204, 392), (208, 420), (168, 410), (146, 388)], flip), fill=0)
        d.polygon(at([(228, 432), (217, 462), (228, 458)], flip), fill=0)
    solid = np.asarray(im.resize((size, size), Image.LANCZOS)).astype(float) / 255
    yy, xx = np.mgrid[0:size, 0:size]
    smear = 0.8 + 0.2 * np.sin(yy * 0.9 + 3 * np.sin(xx * 0.05 + yy * 0.02)) * np.sin(xx * 0.31 + yy * 0.12)  # the fingers show
    thin = np.asarray(Image.fromarray((rng.random((size // 10 + 2, size // 10 + 2)) * 255).astype("uint8")).resize((size, size), Image.BICUBIC)).astype(float) / 255
    wet = solid * smear * np.clip(1.35 - 0.95 * np.clip(thin - 0.45, 0, 1) * 2, 0, 1.2)
    lows = [(x, y) for x, y in at([(176, 575), (228, 615), (112, 440), (60, 262)], False) + at([(176, 575), (112, 440), (60, 262)], True)]
    runs = [np.array([(x / big / PPM, y / big / PPM), (x / big / PPM + 0.004, y / big / PPM + rng.uniform(0.06, 0.2) * m / 1.5)]) for x, y in lows]
    return picture(np.maximum(wet, paint([curve(q) for q in runs], size, size, 1.5 * m / 1.5, rng, 0.0)), rng)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    done = {**{n: words(n) for n in WORDS}, **{n: sign(n) for n in SIGNS}, **{n: skull(n) for n in SKULLS}, **{n: star(n) for n in STARS}}
    for n, im in done.items():
        im.save(OUT / f"{n}.png")
    if sys.argv[1:2] == ["look"]:
        big, x, y, row = Image.new("RGB", (1200, 900), (150, 156, 160)), 0, 0, 0
        for im in done.values():
            if x + im.width > 1200:
                x, y, row = 0, y + row, 0
            big.paste(im, (x, y), im)
            x, row = x + im.width + 10, max(row, im.height + 8)
        big.save(sys.argv[2])
