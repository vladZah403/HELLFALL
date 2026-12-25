"""The long trailer, 1:50: python tools/trailer2.py GODOT WORKDIR shoot [level[:scene,scene] ...] | ride | cut OUT.mp4 [en] [small] [keep]

First the dark: the ride down, slow steps, somebody who is gone when the light comes back. Then a second of silence, the song,
every weapon with a part on it, and all that the game has at once. The scenes: tools/check/trailer2.gd. What is common to both
trailers is in tools/trailer.py. The parts of the film are made side by side.
"""
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import trailer as T

W, H, BEAT = T.W, T.H, T.BEAT
KEEP = "keep" in sys.argv  # parts that are there already are not made again: delete those that have changed
BREAK = 111  # the beat the song breaks in; it does that at its own bar 25
END = 6.6  # seconds of the logo
LIFT = {"w_start": 0.7, "w_hall": 0.82, "w_cell": 0.72, "w_nailed": 0.74, "h_forge": 0.85}

# scene, beats, words, how it begins ("black": out of the dark, "flash", "" a cut, "late": the dark lasts a beat), beats skipped
CUT = [
    ("ride2_forge", 19, "СВЯЗЬ ПРОПАЛА ШЕСТЬ ДНЕЙ НАЗАД", "black", 0), ("w_start", 17, "ДВЕНАДЦАТЬ СПУСТИЛИСЬ", "black", 0), ("w_hall", 15, "НИКТО НЕ ВЕРНУЛСЯ", "", 0),
    ("w_cell", 12, "", "black", 0), ("w_nailed", 8, "", "black", 0), ("w_tanks", 11, "", "", 1), ("w_dark", 15, "", "", 0), ("s_fight", 5, "", "flash", 0),
    ("h_forge", 7, "ОНИ УЖЕ ИДУТ", "black", 0), ("", 2, "", "", 0),
    # the song
    ("g_drum", 4, "=ДРОБОВИК: БАРАБАН", "flash", 0), ("g_pistol", 4, "=ПИСТОЛЕТ: КОМПЕНСАТОР", "", 0), ("g_dragon", 4, "=ДРОБОВИК: ДЫХАНИЕ ДРАКОНА", "flash", 0), ("g_rifle", 4, "=АВТОМАТ: ТРИ СТВОЛА", "", 0),
    ("g_lance", 4, "=РАЗРЯДНИК: ВЕЕР", "flash", 0), ("g_launch", 4, "=ГРАНАТОМЁТ: КАССЕТА", "", 0), ("g_burn", 4, "=ОГНЕМЁТ: СИНЕЕ ПЛАМЯ", "flash", 0), ("g_double", 4, "=ДРОБОВИК: ВТОРОЙ СТВОЛ", "", 0),
    ("e_rifle", 5, "", "", 0), ("e_charge", 6, "", "flash", 0), ("e_night", 8, "", "flash", 0), ("e_saw", 5, "", "black", 0),
    ("x_sea", 6, "НА ДНЕ АД", "", 0), ("x_swarm", 8, "", "flash", 0), ("x_eye", 8, "ТОТ, КТО ПОДО ЛЬДОМ", "black", 0),
    ("x_gaze", 8, "", "flash", 0), ("x_orbit", 7, "", "", 0), ("x_all", 11, "", "flash", 0),
    ("g_drum", 2, "", "flash", 1), ("g_pistol", 2, "", "", 2), ("g_rifle", 2, "", "flash", 2), ("g_double", 2, "", "", 1), ("x_swarm", 2, "", "", 7), ("g_dragon", 2, "", "flash", 2), ("g_launch", 2, "", "", 2), ("g_lance", 2, "", "flash", 1), ("x_all", 2, "", "", 8),
    ("x_fan", 8, "", "flash", 0),
]
ENGLISH = {"СВЯЗЬ ПРОПАЛА ШЕСТЬ ДНЕЙ НАЗАД": "SILENT FOR SIX DAYS", "ДВЕНАДЦАТЬ СПУСТИЛИСЬ": "TWELVE WENT DOWN", "НИКТО НЕ ВЕРНУЛСЯ": "NOBODY CAME BACK", "ОНИ УЖЕ ИДУТ": "THEY ARE COMING",
           "=ДРОБОВИК: БАРАБАН": "=SHOTGUN: DRUM", "=ПИСТОЛЕТ: КОМПЕНСАТОР": "=PISTOL: COMPENSATOR", "=ДРОБОВИК: ДЫХАНИЕ ДРАКОНА": "=SHOTGUN: DRAGON'S BREATH", "=АВТОМАТ: ТРИ СТВОЛА": "=RIFLE: THREE BARRELS",
           "=РАЗРЯДНИК: ВЕЕР": "=LIGHTNING GUN: FAN", "=ГРАНАТОМЁТ: КАССЕТА": "=LAUNCHER: CLUSTER", "=ОГНЕМЁТ: СИНЕЕ ПЛАМЯ": "=FLAMETHROWER: BLUE FLAME", "=ДРОБОВИК: ВТОРОЙ СТВОЛ": "=SHOTGUN: SECOND BARREL",
           "НА ДНЕ АД": "HELL IS AT THE BOTTOM", "ТОТ, КТО ПОДО ЛЬДОМ": "THE ONE BENEATH THE ICE"}
FREE = {"ru": "БЕСПЛАТНО ДЛЯ WINDOWS", "en": "FREE FOR WINDOWS"}

# sounds of the game laid under the dark: beat, file, how loud, how fast (below 1: deeper and slower)
UNDER = [(0, "sounds/air_machines", 0.5, 0.7), (19, "sounds/air_hall", 0.6, 0.75), (55, "sounds/air_hall", 0.6, 0.65),
         *[(b + i * 0.75, "own/far_clank_1", 0.75, 0.8) for b in (5, 13, 40, 80) for i in range(3)],  # three knocks, a pause
         (19, "free/slam_1", 0.6, 0.7), (27, "own/far_groan_1", 0.6, 0.7), (36, "free/toll_1", 0.5, 0.6), (43, "own/far_groan_2", 0.7, 0.8), (45, "own/hiss_wake", 0.35, 0.7),
         (51, "free/whisper_wake_1", 0.7, 0.8), (58, "free/whisper_attack_1", 0.8, 0.7), (58.4, "free/slam_1", 0.8, 0.5), (63, "free/chant_wake_1", 0.55, 0.6), (72, "own/far_groan_3", 0.6, 0.6), (77, "free/gurgle_1", 0.5, 0.7),
         *[(b, "sounds/heart", 0.5 + 0.05 * i, 1.0) for i, b in enumerate((86, 87.6, 89, 90.3, 91.5, 92.6, 93.6, 94.5))],
         (87.5, "free/whisper_wake_2", 0.9, 0.75), (91, "free/whisper_pain_1", 0.8, 0.6), (94.75, "own/shriek_attack_1", 1.3, 0.9), (94.75, "free/scream_1", 0.9, 0.8), (94.75, "own/roar_attack_1", 1.2, 0.8),
         (102, "free/horn_1", 0.8, 0.6), (102, "free/toll_1", 0.8, 0.5), (105.5, "free/choir_wake_1", 0.8, 0.6), (109, "free/slam_1", 1.0, 0.4),
         (111, "free/boom_1", 1.0, 0.7), (185, "free/choir_wake_2", 0.8, 0.6)]


def begins():
    out, beat = [], 0
    for c in CUT:
        out.append(beat)
        beat += c[1]
    return out, beat


def caption(text):
    """The name of a weapon and its part: small, at the left, on a dark strip."""
    f = T.font(38)
    w = int(f.getlength(text))
    o = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 846, w + 150, 926), fill=(10, 4, 4, 190))
    d.rectangle((0, 846, 14, 926), fill=(255, 106, 32, 255))
    d.text((74, 871), text, font=f, fill=(20, 0, 0, 255))
    d.text((70, 867), text, font=f, fill=(255, 226, 170, 255))
    return np.asarray(o).astype(np.float32)


def layer_of(text, english):
    text = ENGLISH[text] if english else text
    if text.startswith("="):
        return caption(text[1:])
    if T.font(64).getlength(text) < W * 0.94:
        return T.words(text)
    im = Image.fromarray(T.words("").astype(np.uint8))  # too long for one line of that size
    f = T.font(46)
    d = ImageDraw.Draw(im)
    x, y = (W - f.getlength(text)) / 2, H * 0.8
    d.text((x, y), text, font=f, fill=(255, 60, 20, 255))
    glow = im.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(glow, glow)
    d = ImageDraw.Draw(im)
    d.text((x + 5, y + 5), text, font=f, fill=(20, 0, 0, 255))
    d.text((x, y), text, font=f, fill=(255, 236, 214, 255))
    return np.asarray(im).astype(np.float32)


def writer(path, little):
    to = av.open(str(path), "w")
    v = to.add_stream("libx264", 60, options={"crf": "25", "preset": "medium", "maxrate": "2600k", "bufsize": "4M", "x264-params": "keyint=120"} if little else {"crf": "16", "preset": "fast", "x264-params": "keyint=120"})
    v.width, v.height, v.pix_fmt = (1280, 720, "yuv420p") if little else (W, H, "yuv420p")

    def put(a, n):
        f = av.VideoFrame.from_ndarray(np.clip(a, 0, 255).astype(np.uint8), format="rgb24").reformat(v.width, v.height, "yuv420p")
        f.pts, f.time_base = n, v.codec_context.time_base
        to.mux(v.encode(f))

    def close():
        to.mux(v.encode())
        to.close()
    return put, close


def part(job):
    """One scene as it is in the film."""
    work, i, english, little = job
    scene, beats, text, how, skip = CUT[i]
    first = begins()[0][i]
    count = round((first + beats) * BEAT * 60) - round(first * BEAT * 60)
    path = work / f"part_{'en' if english else 'ru'}_{little:d}_{i:02}.mp4"
    if KEEP and path.exists():
        return path
    put, close = writer(path, little)
    if not scene:
        for n in range(count):
            put(np.zeros((H, W, 3), np.float32), n)
        close()
        return path
    calm = first < BREAK or scene in ("e_saw", "x_eye")
    barred = first < BREAK or scene in ("x_sea", "x_eye")
    layer = layer_of(text, english) if text else None
    lead, n, a = round(skip * BEAT * 60), 0, None
    yy, xx = np.mgrid[0:H, 0:W]
    dim = (1 - 0.42 * np.clip(((xx / W - 0.5) ** 2 * 3.2 + (yy / H - 0.5) ** 2 * 2.6), 0, 1)).astype(np.float32)[..., None]
    with av.open(str(work / f"{scene}.mp4")) as c:
        for k, f in enumerate(c.decode(video=0)):
            if k < lead:
                continue
            if n >= count:
                break
            t = n / 60
            im = f.to_image()
            punch = 0.0 if calm else 0.075 * np.exp(-((t % (BEAT * 2)) * 9))
            if punch > 0.004:
                dx, dy = int(W * punch / 2), int(H * punch / 2)
                im = im.resize((W, H), Image.BILINEAR, (dx, dy, W - dx, H - dy))
            if first < BREAK:  # the dark part has less colour
                im = ImageEnhance.Color(im).enhance(0.8)
            else:
                im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.12)
            a = np.asarray(im).astype(np.float32)
            if first < BREAK:
                a = 255 * (np.clip(a, 0, 255) / 255) ** LIFT.get(scene, 1.0) * dim  # so that a phone shows it too
            if how == "flash":
                a = a + 235 * np.exp(-t * 16)
            elif how == "black":
                a = a * min(1.0, t / 0.9)
            if first < BREAK and scene not in ("w_dark", "s_fight") and count / 60 - t < 0.45:
                a = a * max(0.0, (count / 60 - t) / 0.45)
            if barred:
                a[:int(H * 0.11)] = 0
                a[-int(H * 0.11):] = 0
            if layer is not None:
                late = 1.1 if first < BREAK else 0.0 if text.startswith("=") else 0.3
                a = T.over(a, layer, min(1, max(0, t - late) * (3 if first < BREAK else 7)) * min(1, max(0, count / 60 - t - (0.5 if first < BREAK else 0)) * 5))
            put(a, n)
            n += 1
    while n < count:
        put(a, n)
        n += 1
    close()
    return path


def logo(job):
    work, english, little = job
    path = work / f"part_{'en' if english else 'ru'}_{little:d}_99.mp4"
    if KEEP and path.exists():
        return path
    put, close = writer(path, little)
    name, back = Image.open(T.ROOT / "assets/menu/logo.png").convert("RGBA"), Image.new("RGBA", (1808, 1136))
    for one in ("sky", "head", "planet", "rocks", "castle", "soldier", "near"):
        back.alpha_composite(Image.open(T.ROOT / f"assets/menu/{one}.png").convert("RGBA"))
    back = back.crop((136, 136, 1672, 1000)).convert("RGB")
    line = T.words(FREE["en" if english else "ru"])
    for n in range(int(END * 60)):
        t = n / 60
        a = T.over(T.last(t, name, back), line, min(1, max(0, t - 1.3) * 3))
        put(a * min(1, max(0, END - t) * 1.2), n)
    close()
    return path


def load(name, speed):
    w = wave.open(str(T.ROOT / f"assets/{name}.wav"))
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    n = int(len(x) / w.getframerate() / speed * 48000)
    at = np.arange(n) * w.getframerate() * speed / 48000
    return np.stack([np.interp(at, np.arange(len(x)), x[:, i % x.shape[1]]) for i in (0, 1)], 1)


def sound(work, total):
    n = int(total * 48000)
    clock = np.arange(n) / 48000
    s = np.zeros((n, 2), np.float32)
    w = wave.open(str(T.ROOT / f"assets/own/{T.SONG}.wav"))
    song = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    at = (clock - BREAK * BEAT + 25 * 4 * BEAT) * w.getframerate()  # its bar 25 at the beat of the break
    quiet = np.clip((clock - 97 * BEAT) / (9 * BEAT), 0, 1) * 0.55 * (clock < (BREAK - 2) * BEAT) + 0.74 * (clock >= BREAK * BEAT)
    fade = quiet * np.clip((total - clock) / 2.6, 0, 1)
    for i in (0, 1):
        s[:, i] = np.interp(at, np.arange(len(song)), song[:, i % song.shape[1]], left=0, right=0) * fade

    def lay(x, beat, loud, until=None):
        a = int(beat * BEAT * 48000)
        x = x[:n - a] if until is None else x[:min(n - a, int((until - beat) * BEAT * 48000))]
        edge = min(len(x) // 2, 2400)
        x = x * np.clip(np.minimum(np.arange(len(x)), len(x) - np.arange(len(x))) / max(1, edge), 0, 1)[:, None]
        s[a:a + len(x)] += (x * loud).astype(np.float32)

    starts, _ = begins()
    for (scene, beats, _t, _h, skip), first in zip(CUT, starts):
        if scene:
            x = np.load(work / f"{scene}.npy")[int(skip * BEAT * 48000):int((skip + beats) * BEAT * 48000)]
            lay(x, first, 1.5 if first < BREAK else 0.8)
    for beat, name, loud, speed in UNDER:
        x = load(name, speed)
        if "air_" in name:  # a bed lasts as long as the dark does
            until = min((b for b, f, *_ in UNDER if "air_" in f and b > beat), default=BREAK - 2)
            x = np.tile(x, (int((until - beat) * BEAT * 48000 / len(x)) + 1, 1))
            lay(x, beat, loud, until)
        else:
            lay(x, beat, loud, BREAK - 1.6 if beat < BREAK - 2 else None)
    room = s[:int((BREAK - 2) * BEAT * 48000)]  # the dark has an echo
    for late, loud in ((0.19, 0.28), (0.37, 0.18), (0.61, 0.1)):
        d = int(late * 48000)
        room[d:] += room[:-d].copy() * loud
    return np.tanh(s * 1.1).astype(np.float32)


def cut(work, out, english, little):
    beats = begins()[1]
    total = round(beats * BEAT * 60) / 60 + END
    with ProcessPoolExecutor(5) as pool:
        end = pool.submit(logo, (work, english, little))
        parts = list(pool.map(part, [(work, i, english, little) for i in range(len(CUT))])) + [end.result()]
    s = sound(work, total)
    with av.open(str(out), "w", options={"movflags": "faststart"}) as to:
        v = None
        au = to.add_stream("aac", 48000)
        au.layout = "stereo"
        n, heard = 0, 0
        for path in parts:
            with av.open(str(path)) as c:
                seen = c.streams.video[0]
                v = v or to.add_stream_from_template(seen)
                last = 0
                for packet in c.demux(seen):
                    if packet.dts is None:
                        continue
                    base = float(packet.time_base) * 60
                    last = max(last, round(packet.pts * base) + 1)
                    packet.pts, packet.dts = [round(n * v.time_base.denominator / v.time_base.numerator / 60 + q * packet.time_base * v.time_base.denominator / v.time_base.numerator) for q in (packet.pts, packet.dts)]
                    packet.time_base, packet.stream = v.time_base, v
                    to.mux(packet)
                n += last
            while heard < len(s) and heard < n * 800:
                f = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[heard:heard + 1024].T), format="fltp", layout="stereo")
                f.rate, f.pts = 48000, heard
                heard += 1024
                to.mux(au.encode(f))
        to.mux(au.encode())
    print(f"{out}: {n / 60:.1f} s, the song at {BREAK * BEAT:.1f}, {Path(out).stat().st_size / 1e6:.1f} MB")


def ride(godot, work):
    avi = work / "ride2.avi"
    T.together(lambda level: T.film(godot, "ride_check", avi, f"--only={level}", "--silent", "--seconds=18.6"), ["forge"])
    T.split(avi, [{"id": "ride2_forge", "from": 90, "to": 90 + round(19 * BEAT * 60) + 6}], work)
    avi.unlink()


if __name__ == "__main__":
    work = Path(sys.argv[2])
    work.mkdir(exist_ok=True)
    if sys.argv[3] == "shoot":
        T.shoot(sys.argv[1], work, sys.argv[4:], "trailer2")
    elif sys.argv[3] == "ride":
        ride(sys.argv[1], work)
    else:
        cut(work, Path(sys.argv[4]), "en" in sys.argv[5:], "small" in sys.argv[5:])
