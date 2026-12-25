"""The trailer: python tools/trailer.py GODOT WORKDIR shoot [level[:scene,scene] ...] | ride LEVEL ... | cut OUT.mp4 [sounds] [en] [small]

`shoot` films the staged scenes of tools/check/trailer.gd, a film for each level, into WORKDIR/SCENE.mp4;
`cut` puts them together in time with the song and writes the words and the logo;
with `sounds` the song is quiet and the game itself is heard.
"""
import json
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["dock", "lab", "plateau", "forge", "cathedral", "mine", "hell"]
W, H = 1920, 1080
BEAT = 0.428571
SONG, FIRST_BAR = "metal_1", 19  # the quiet bars before the song breaks in at bar 25


def film(godot, script, avi, *options):
    subprocess.run([godot, "--path", str(ROOT), "--resolution", f"{W}x{H}", "--position", "4000,0", "--disable-vsync", "--fixed-fps", "60",
                    "--write-movie", str(avi), "-s", f"res://tools/check/{script}.gd", "--", *options], check=True, stdout=subprocess.DEVNULL, timeout=900)


def together(one, wanted):
    """Three films at a time, in windows that take no focus."""
    quiet = ROOT / "override.cfg"
    assert not quiet.exists(), "override.cfg is there already"
    quiet.write_text("[display]\n\nwindow/size/no_focus=true\n", encoding="utf-8")
    try:
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(one, wanted))
    finally:
        quiet.unlink()


def shoot(godot, work, wanted, script="trailer"):
    def one(w):
        level, _, only = w.partition(":")
        avi, marks = work / f"{level}.avi", work / f"{level}.json"
        film(godot, script, avi, f"--level={level}", f"--marks={marks}", f"--only={only}")
        split(avi, json.loads(marks.read_text()), work)
        avi.unlink()
    together(one, wanted or LEVELS)


def split(avi, marks, work):
    """Each scene becomes a film of its own (nearly without loss) and a WAV."""
    with av.open(str(avi)) as c:
        sound = [f.to_ndarray() for f in c.decode(audio=0)]
        rate, planar = c.streams.audio[0].rate, c.streams.audio[0].format.is_planar
        ch = c.streams.audio[0].channels
    s = np.concatenate([x.T if planar else x.reshape(-1, ch) for x in sound])
    s = s[:, :2].astype(np.float64) / (2 ** 31 if s.dtype == np.int32 else 32768 if s.dtype == np.int16 else 1)
    outs = {}
    with av.open(str(avi)) as c:
        for n, f in enumerate(c.decode(video=0)):
            for m in marks:
                if m["from"] <= n < m["to"]:
                    if m["id"] not in outs:
                        o = av.open(str(work / f"{m['id']}.mp4"), "w")
                        v = o.add_stream("libx264", 60, options={"crf": "14", "preset": "veryfast"})
                        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
                        outs[m["id"]] = [o, v, 0]
                    o = outs[m["id"]]
                    f2 = f.reformat(format="yuv420p")
                    f2.pts, f2.time_base = o[2], o[1].codec_context.time_base
                    o[2] += 1
                    o[0].mux(o[1].encode(f2))
    for m in marks:
        o, v, n = outs[m["id"]]
        o.mux(v.encode())
        o.close()
        part = s[int(m["from"] / 60 * rate):int(m["to"] / 60 * rate)]
        np.save(work / f"{m['id']}.npy", np.stack([np.interp(np.arange(int(len(part) * 48000 / rate)) * rate / 48000, np.arange(len(part)), part[:, i]) for i in (0, 1)], 1).astype(np.float32))
        print(m["id"], n, "pictures")


# scene, beats, words, how it begins: "black" fades in, "flash" a white blink on the beat, "" a plain cut; beats skipped at its start
CUT = [
    ("ride_forge", 6, "ТЫ ТРИНАДЦАТЫЙ", "black", 0), ("camp", 3, "", "", 1), ("organ", 3, "СЕМЬ УРОВНЕЙ", "", 1), ("sea", 6, "НА ДНЕ АД", "", 0), ("horde", 6, "ОНИ УЖЕ ИДУТ", "", 0),
    ("pump", 4, "", "flash", 0), ("spin", 4, "", "", 0), ("barrels", 4, "", "", 0), ("bolt", 4, "", "", 0),
    ("burn", 4, "", "flash", 0), ("snipe", 4, "", "", 0), ("quick", 4, "", "", 0), ("boom", 4, "", "", 0), ("spin", 1, "", "", 3), ("pump", 1, "", "", 3), ("burn", 1, "", "", 3), ("boom", 1, "", "", 4),
    ("charge", 8, "", "flash", 0), ("night", 8, "", "", 0),
    ("saw", 5, "", "black", 0), ("eye", 7, "ТОТ, КТО ПОДО ЛЬДОМ", "", 0),
    ("gaze", 7, "", "flash", 0), ("orbit", 6, "", "", 0), ("rage", 7, "", "flash", 0),
    ("barrels", 2, "", "flash", 3), ("quick", 2, "", "", 2), ("bolt", 2, "", "", 3), ("spin", 2, "", "flash", 1), ("snipe", 2, "", "", 2), ("horde", 2, "", "", 4),
    ("maw", 4, "", "", 1),
]


ENGLISH = {"ТЫ ТРИНАДЦАТЫЙ": "YOU ARE THE THIRTEENTH", "СЕМЬ УРОВНЕЙ": "SEVEN LEVELS", "НА ДНЕ АД": "HELL IS AT THE BOTTOM", "ОНИ УЖЕ ИДУТ": "THEY ARE COMING", "ТОТ, КТО ПОДО ЛЬДОМ": "THE ONE BENEATH THE ICE"}


def ride(godot, work, levels):
    """The way down between two levels, without its words: RIDE_LEVEL.mp4."""
    def one(level):
        avi = work / f"ride_{level}.avi"
        film(godot, "ride_check", avi, f"--only={level}", "--silent", "--seconds=18.6")
        first = {"forge": 300, "mine": 780}.get(level, 60)
        split(avi, [{"id": f"ride_{level}", "from": first, "to": first + 330}], work)
        avi.unlink()
    together(one, levels)


def font(px):
    return ImageFont.truetype(str(ROOT / "assets/fonts/pressstart2p.ttf"), px)


def words(text):
    f = font(64)
    w = f.getlength(text)
    o = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(o)
    d.text(((W - w) / 2, H * 0.79), text, font=f, fill=(255, 60, 20, 255))
    glow = o.filter(ImageFilter.GaussianBlur(22))
    o = Image.alpha_composite(glow, glow)
    d = ImageDraw.Draw(o)
    d.text(((W - w) / 2 + 6, H * 0.79 + 6), text, font=f, fill=(20, 0, 0, 255))
    d.text(((W - w) / 2, H * 0.79), text, font=f, fill=(255, 236, 214, 255))
    return np.asarray(o).astype(np.float32)


def over(a, layer, share):
    k = layer[..., 3:] / 255 * share
    return a * (1 - k) + layer[..., :3] * k


def last(t, logo, back):
    """The logo falls in on the beat, embers rise."""
    a = np.asarray(back.resize((W, H), Image.NEAREST)).astype(np.float32) * min(0.62, 0.2 + t * 0.2)
    size = 1 + 1.6 * np.exp(-t * 11)
    l = logo.resize((int(logo.width * 1.7 * size), int(logo.height * 1.7 * size)), Image.NEAREST)
    o = Image.new("RGBA", (W, H))
    o.paste(l, ((W - l.width) // 2, int(H * 0.44) - l.height // 2))
    glow = o.filter(ImageFilter.GaussianBlur(30))
    a += np.asarray(glow).astype(np.float32)[..., :3] * (0.7 + 0.25 * np.sin(t * 5))
    a = over(a, np.asarray(o).astype(np.float32), 1.0)
    rng = np.random.default_rng(3)
    for x, y, v, s in zip(rng.random(90) * W, rng.random(90) * H, 60 + rng.random(90) * 260, rng.integers(3, 8, 90)):
        yy, xx = int((y - v * t) % H), int(x + 30 * np.sin(t * 2 + y)) % W
        a[yy:yy + s, xx:xx + s] = (255, 130 + s * 10, 40)
    return a * (1 + 2.5 * np.exp(-t * 14))


def mix(noise, pictures, song_loud=0.72, game_loud=0.8):
    """The song with what is heard in the scenes over it."""
    w = wave.open(str(ROOT / f"assets/own/{SONG}.wav"))
    song = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    rate = w.getframerate()
    total = int(pictures / 60 * 48000)
    at = (np.arange(total) / 48000 + FIRST_BAR * 4 * BEAT) * rate
    s = np.stack([np.interp(at, np.arange(len(song)), song[:, i % song.shape[1]]) for i in (0, 1)], 1) * song_loud
    fade = np.clip((total - np.arange(total)) / (48000 * 2.2), 0, 1) * np.clip(np.arange(total) / 24000, 0, 1)
    s *= fade[:, None]
    for f, path, lead, count, loud in noise:
        x = np.load(path)[int(lead / 60 * 48000):int((lead + count) / 60 * 48000)]
        x = x * np.clip((len(x) - np.arange(len(x))) / 2400, 0, 1)[:, None]
        i = int(f / 60 * 48000)
        s[i:i + len(x)] += x[:total - i] * loud * game_loud
    s = np.tanh(s * 1.1).astype(np.float32)
    return s


def cut(work, out, sounds=False, english=False, little=False):
    to = av.open(str(out), "w", options={"movflags": "faststart"})
    v = to.add_stream("libx264", 60, options={"preset": "medium", "maxrate": "4M" if little else "9M", "bufsize": "6M" if little else "12M"})
    v.width, v.height, v.pix_fmt, v.bit_rate = (1280, 720, "yuv420p", 2600000) if little else (W, H, "yuv420p", 6200000)
    au = to.add_stream("aac", 48000)
    au.layout = "stereo"
    noise, beat = [], 0
    for scene, beats, _text, _begins, skip in CUT:
        first = round(beat * BEAT * 60)
        noise.append((first, work / f"{scene}.npy", round(skip * BEAT * 60), round((beat + beats) * BEAT * 60) - first, 0.55 if beat < 24 else 1.0))
        beat += beats
    pictures = round(beat * BEAT * 60) + int(6.4 * 60)
    s = mix(noise, pictures, 0.16, 1.35) if sounds else mix(noise, pictures)
    n, beat, heard = 0, 0, 0

    def put(a):
        nonlocal n, heard
        f = av.VideoFrame.from_ndarray(np.clip(a, 0, 255).astype(np.uint8), format="rgb24").reformat(v.width, v.height, "yuv420p")
        f.pts, f.time_base = n, v.codec_context.time_base
        n += 1
        to.mux(v.encode(f))
        while heard < len(s) and heard < n * 800:  # the sound goes along with the picture
            f = av.AudioFrame.from_ndarray(np.ascontiguousarray(s[heard:heard + 1024].T), format="fltp", layout="stereo")
            f.rate, f.pts = 48000, heard
            heard += 1024
            to.mux(au.encode(f))

    thumbs = []
    for scene, beats, text, begins, skip in CUT:
        first = round(beat * BEAT * 60)
        count = round((beat + beats) * BEAT * 60) - first
        layer = words(ENGLISH[text] if english else text) if text else None
        lead = round(skip * BEAT * 60)
        calm = beat < 24 or scene in ("saw", "eye")
        i, a = 0, None
        with av.open(str(work / f"{scene}.mp4")) as c:
            for k, f in enumerate(c.decode(video=0)):
                if k < lead:
                    continue
                if i >= count:
                    break
                t = i / 60
                im = f.to_image()
                punch = 0.0 if calm else 0.07 * np.exp(-((t % (BEAT * 2)) * 9))  # the picture jumps a little on every second beat
                if punch > 0.004:
                    dx, dy = int(W * punch / 2), int(H * punch / 2)
                    im = im.resize((W, H), Image.BILINEAR, (dx, dy, W - dx, H - dy))
                im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.12)
                a = np.asarray(im).astype(np.float32)
                if begins == "flash":
                    a = a + 235 * np.exp(-t * 16)
                elif begins == "black":
                    a = a * min(1.0, t / 0.6)
                if beat < 24 or scene == "eye":
                    a[:int(H * 0.11)] = 0
                    a[-int(H * 0.11):] = 0
                if layer is not None:
                    a = over(a, layer, min(1, max(0, t - 0.35) * 5) * min(1, max(0, count / 60 - t) * 6))
                if i in (count // 5, count // 2, count * 4 // 5):
                    thumbs.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((384, 216)))
                put(a)
                i += 1
        while i < count:  # it was a little short: the last picture stays
            put(a)
            i += 1
        beat += beats
    first = n
    logo, back = Image.open(ROOT / "assets/menu/logo.png").convert("RGBA"), Image.new("RGBA", (1808, 1136))
    for name in ("sky", "head", "planet", "rocks", "castle", "soldier", "near"):  # the picture of the menu
        back.alpha_composite(Image.open(ROOT / f"assets/menu/{name}.png").convert("RGBA"))
    back = back.crop((136, 136, 1672, 1000)).convert("RGB")
    for i in range(int(6.4 * 60)):
        t = i / 60
        a = last(t, logo, back) * min(1, max(0, 6.4 - t) * 1.2)
        if i in (30, 120, 200):
            thumbs.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((384, 216)))
        put(a)
    to.mux(v.encode())
    to.mux(au.encode())
    to.close()
    sheet = Image.new("RGB", (384 * 6, 216 * ((len(thumbs) + 5) // 6)))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (i % 6 * 384, i // 6 * 216))
    sheet.save(work / "sheet.png")
    print(f"{out}: {n / 60:.1f} s, the logo at {first / 60:.1f}, {Path(out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    work = Path(sys.argv[2])
    work.mkdir(exist_ok=True)
    if sys.argv[3] == "shoot":
        shoot(sys.argv[1], work, sys.argv[4:])
    elif sys.argv[3] == "ride":
        ride(sys.argv[1], work, sys.argv[4:])
    else:
        cut(work, Path(sys.argv[4]), *(w in sys.argv[5:] for w in ("sounds", "en", "small")))
