"""Cuts recordings into what the game plays: python tools/cut_sounds.py

The recordings lie in the root of the project, the results go to assets/own. Git
ignores both: the songs may be heard in a game but not handed on as files. Without the results the
game plays its own sounds from assets/sounds and assets/music. Needs PyAV.

A shot has several takes (pistol_1, pistol_2 ...), the game picks another one
each time. The pump of the shotgun is put together anew, its two strokes fall on
the frames of the animation. The songs are cut at whole bars, what is quiet for
long goes out; data/config.json, "music", says where a song loops and which level
plays it.
"""
import io
import sys
import wave
import zipfile
from pathlib import Path

import av
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/own"
SR = 44100

# from The Free Firearm Sound Library (CC0): a .45 pistol and a pump shotgun, both recorded near by
PISTOL = [("A_42P", 0.940, 1.0), ("A_42P", 5.000, 1.0), ("A_42P", 0.940, 1.05), ("A_42P", 5.000, 0.96), ("A_42P", 5.000, 1.03)]  # file, second, how much slower
SHOTGUN, PUMP = ("N_30P", 1.688), ("K_22P", 4.28, 4.83)  # the pump: back, forward
# file, beats a minute, second of the first beat of bar 0, the bars that are kept, the bar it goes back to
SONGS = {
    "metal_1": ("alec_koff-fps-metal-doom-493400.mp3", 140, 0.919, [(9, 71)], 25),
    "metal_2": ("brightestavenue-aggressive-metal-sinister-111839.mp3", 155, 0.036, [(12, 48), (79, 95), (119, 167)], 12),
}
EARLY = 0.014  # a hit may come so much before its beat
SEAM = 0.012
LEVEL = -11.7  # of a song, the same as the game's own fights


# voices, cut out of two archives in Downloads: archive, folder in it, how much slower it plays, {sound: takes}
YELLS, BEASTS = ("yelling sounds.zip", "yelling sounds/"), ("monster_sfx_pack_2.zip", "monster_sfx_pack_2/")
VOICES = [
    (*YELLS, 1.0, {"hurt": ["3grunt1", "3grunt2", "3grunt3", "3grunt5"], "leap": ["3grunt4"], "fallen": ["3yell2", "2yell8"],
                   "static_pain": ["1yell13", "1yell15", "yell12"], "static_death": ["2yell4", "yell1", "3yell8"]}),
    (*BEASTS, 1.0, {"shriek_wake": ["monster-12"], "shriek_attack": ["monster-9", "monster-17"], "shriek_pain": ["monster-10"], "shriek_death": ["monster-16"],
                    "gurgle_wake": ["monster-2"], "gurgle_attack": ["monster-3"], "gurgle_pain": ["monster-15"]}),
    (*BEASTS, 1.3, {"roar_wake": ["monster-1"], "roar_attack": ["monster-13", "monster-11"], "roar_pain": ["monster-5", "monster-8"], "roar_death": ["monster-4"]}),
    (*BEASTS, 2.0, {"warden_wake": ["monster-1"], "warden_attack": ["monster-14", "monster-11"], "warden_pain": ["monster-7"], "warden_death": ["monster-4"]}),
]
QUIET = {"leap": -20.0, "fallen": -9.0}  # those the game has no sound of its own for


def voices():
    for archive, folder, slower, them in VOICES:
        path = Path.home() / "Downloads" / archive
        if not path.exists():
            continue
        with zipfile.ZipFile(path) as z:
            for name, takes in them.items():
                old = ROOT / f"assets/sounds/{name}.wav"
                target = QUIET[name] if name in QUIET else loudness(load(old), 0.1) + 1.0
                for i, take in enumerate(takes):
                    x = load(io.BytesIO(z.read(f"{folder}{take}.wav")))
                    loud = np.flatnonzero(np.abs(x).max(0) > np.abs(x).max() * 0.05)
                    y = cut(x, max(0.002, loud[0] / SR - 0.01), min(x.shape[1], loud[-1] + SR // 12) / SR, 0.08)
                    at = np.arange(0, y.shape[1] - 1, 1 / slower)
                    y = np.stack([np.interp(at, np.arange(y.shape[1]), c) for c in y])
                    save(f"{name}_{i + 1}", drive(y, target))


# from four more packs of OpenGameArt (all CC0), unpacked somewhere: python tools/cut_sounds.py more FOLDER
# sound: takes of (file, from, to, how much slower, how much of the game's own sound lies under it)
MORE = {
    "rifle": [("C_28P", 0.60, 0.90, 1.0, 0.0), ("C_28P", 3.24, 3.54, 1.0, 0.0), ("C_28P", 6.01, 6.31, 1.0, 0.0), ("C_28P", 9.14, 9.44, 1.0, 0.0)],
    "casing": [("workshop - clink1", 0.12, 0.36, 1.0, 0.0), ("workshop - clink3", 0.24, 0.57, 1.0, 0.0), ("workshop - dull pings 2", 0.81, 0.96, 1.0, 0.0), ("workshop - dull ping", 0.21, 0.37, 1.0, 0.0)],
    "clang": [("workshop - metal hammering 3", 0.10, 0.34, 1.0, 0.0), ("workshop - metal hammering 3", 1.72, 1.97, 1.0, 0.0), ("workshop - metal hammering 3", 2.73, 2.98, 1.0, 0.0), ("workshop - metal hammering", 1.08, 1.34, 1.0, 0.0)],
    "switch": [("metal_button_press1", 0.0, 0.3, 1.0, 0.0), ("metal_button_press2", 0.0, 0.3, 1.0, 0.0)],
    "locked": [("metal_interaction2", 0.0, 0.36, 1.0, 0.0)],
    "mover_stop": [("workshop - lower hammering", 0.93, 1.3, 1.0, 0.0), ("workshop - lower hammering", 3.35, 3.66, 1.0, 0.0)],
    "far_clank": [("workshop - loud clatter", 0.17, 1.25, 1.7, 0.0), ("workshop - metal clatter", 0.38, 1.1, 1.7, 0.0), ("workshop - thuds", 0.57, 1.2, 1.7, 0.0)],
    "far_groan": [("Demon Growl", 0.03, 3.0, 1.2, 0.0), ("Demon Call One Voice", 0.05, 3.2, 1.2, 0.0), ("Beast Growl 5", 0.0, 2.6, 1.3, 0.0)],
    "splat": [("squish_03", 0.0, 0.2, 1.0, 0.0), ("squish_03", 0.0, 0.2, 1.18, 0.0), ("squish_03", 0.0, 0.2, 0.86, 0.0)],
    "gib": [("squish_03", 0.0, 0.46, 1.5, 0.7), ("squish_03", 0.0, 0.46, 1.25, 0.7)],
    "hiss_wake": [("Yucky Beast 2", 0.0, 0.6, 0.85, 0.0)],
    "hiss_attack": [("Yucky Beast", 0.0, 0.43, 0.8, 0.0), ("Yucky Beast 1", 0.21, 0.56, 0.9, 0.0)],
    "hiss_pain": [("Beast Growl", 0.0, 0.4, 0.75, 0.0)],
    "hiss_death": [("Yucky Beast 3", 0.0, 0.78, 0.85, 0.0)],
    "gurgle_death": [("Yucky Beast 5", 0.0, 0.78, 1.0, 0.0)],
    "flutter_wake": [("Pixie", 0.0, 0.99, 0.75, 0.0)],
    "flutter_pain": [("Pixie", 0.0, 0.4, 0.62, 0.0)],
    "flutter_death": [("Dieing pixie", 0.0, 1.37, 0.8, 0.0)],
    "depth_wake": [("Beast Growl 3", 0.0, 2.77, 1.3, 0.35)],
    "depth_attack": [("Beast Growl 2", 0.0, 1.5, 1.35, 0.35)],
    "depth_pain": [("Beast Growl 1", 0.0, 1.0, 1.35, 0.35)],
    "depth_death": [("Dieing Beast", 0.0, 1.41, 2.1, 0.35)],
}


def tone(x, low, high):
    """Louder (dB) below 200 and above 2500 hertz."""
    n = x.shape[1]
    f = np.fft.rfftfreq(2 * n, 1 / SR)
    gain = 10 ** ((low / (1 + (f / 200) ** 2) + high / (1 + (2500 / np.maximum(f, 1)) ** 2)) / 20)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) * gain, 2 * n)[:, :n]


def shot(x, at, seconds, slower, high, body, name):
    """The crack is the recording, the weight below it (`body`, as a part of its loudness) the game's own sound."""
    y = cut(tone(x, 3, high), at, at + seconds, seconds * 0.6)
    t = np.arange(0, y.shape[1] - 1, 1 / slower)
    y = np.stack([np.interp(t, np.arange(y.shape[1]), c) for c in y])
    z = cut(np.pad(load(ROOT / f"assets/sounds/{name}.wav"), ((0, 0), (int(0.002 * SR), y.shape[1]))), 0.002, y.shape[1] / SR, seconds * 0.3)
    z = np.pad(z, ((0, 0), (0, max(0, y.shape[1] - z.shape[1]))))[:, :y.shape[1]]
    return y + z * 10 ** ((loudness(y, 0.1) - loudness(z, 0.1)) / 20) * body


def shots(files):
    for i, (file, at, slower) in enumerate(PISTOL):
        save(f"pistol_{i + 1}", drive(shot(load(files[file]), at, 0.34, slower, 9, 0.7, "pistol"), -5.0))
    save("shotgun", drive(shot(load(files[SHOTGUN[0]]), SHOTGUN[1], 1.5, 1.0, 5, 0.9, "shotgun"), -0.3))
    x = tone(load(files[PUMP[0]]), 0, 6)
    pump = np.zeros((2, int(0.4 * SR)))
    for a, when, target in ((PUMP[1], 0.0, -10.5), (PUMP[2], 0.195, -9.0)):
        y = drive(cut(x, a - 0.01, a + 0.17, 0.09), target)
        i = int(when * SR)
        pump[:, i:i + y.shape[1]] += y
    save("pump", pump)


def more(folder):
    files = {p.stem: p for p in Path(folder).rglob("*") if p.suffix.lower() in (".wav", ".mp3") and not p.name.startswith("._")}
    shots(files)
    for name, takes in MORE.items():
        old = load(ROOT / f"assets/sounds/{name}.wav")
        for i, (file, a, b, slower, under) in enumerate(takes):
            x = load(files[file])
            y = cut(np.pad(x, ((0, 0), (int(0.002 * SR), 0))), a + 0.002, min(b, x.shape[1] / SR), min(0.08, (b - a) * 0.3))
            at = np.arange(0, y.shape[1] - 1, 1 / slower)
            y = np.stack([np.interp(at, np.arange(y.shape[1]), c) for c in y])
            if under:  # as loud as the recording times `under`
                n = max(y.shape[1], old.shape[1])
                z = old * 10 ** ((loudness(y, 0.1) - loudness(old, 0.1)) / 20) * under
                y = np.pad(y, ((0, 0), (0, n - y.shape[1]))) + np.pad(z, ((0, 0), (0, n - z.shape[1])))
            save(f"{name}_{i + 1}" if len(takes) > 1 else name, drive(y, loudness(old, 0.1)))


def load(name):
    out = []
    with av.open(str(ROOT / name) if isinstance(name, str) else name if isinstance(name, io.BytesIO) else str(name)) as f:
        to = av.AudioResampler(format="fltp", layout="stereo", rate=SR)
        for frame in f.decode(f.streams.audio[0]):
            out += [p.to_ndarray() for p in to.resample(frame)]
        out += [p.to_ndarray() for p in to.resample(None)]
    return np.concatenate(out, 1).astype(float)


def weigh(x):
    """As the ear hears it (the K curve of BS.1770)."""
    n = x.shape[1]
    s = 1j * np.fft.rfftfreq(2 * n, 1 / SR)
    low, high, gain, q = s / 38, s / 1682, 10 ** (4 / 20), 0.7072
    h = low ** 2 / (low ** 2 + 2 * low + 1) * (gain * high ** 2 + np.sqrt(gain) / q * high + 1) / (high ** 2 + high / q + 1)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) * h, 2 * n)[:, :n]


def loudness(x, window=0.0):
    """Of the whole, or of its loudest part of so many seconds."""
    p = (weigh(x) ** 2).sum(0)
    if window:
        k = min(len(p), int(window * SR))
        c = np.cumsum(np.r_[0, p])
        return -0.691 + 10 * np.log10(((c[k:] - c[:-k]) / k).max())
    return -0.691 + 10 * np.log10(p.mean())


def drive(x, target):
    """Louder without going over the top: the peaks are bent, not cut."""
    lo, hi = 0.05, 20.0
    for _ in range(24):
        gain = (lo * hi) ** 0.5
        lo, hi = (gain, hi) if loudness(0.96 * np.tanh(x * gain / 0.96), 0.1) < target else (lo, gain)
    return 0.96 * np.tanh(x * gain / 0.96)


def cut(x, start, end, out=0.025):
    y = x[:, int((start - 0.002) * SR):int(end * SR)].copy()
    n, m = int(0.001 * SR), int(out * SR)
    y[:, :n] *= np.linspace(0, 1, n)
    y[:, -m:] *= np.linspace(1, 0, m) ** 1.5
    return y


def song(name, bpm, first, parts, back):
    x = load(name)
    at = lambda bar: int(round((first + bar * 240 / bpm - EARLY) * SR))  # noqa: E731
    n = int(SEAM * SR)
    fade = np.linspace(0, 1, n)
    out = []
    for i, (a, b) in enumerate(parts):
        y = x[:, at(a):at(b)].copy()
        to = at(parts[i + 1][0] if i + 1 < len(parts) else back)  # what comes after the seam is already heard before it
        y[:, -n:] = y[:, -n:] * np.sqrt(1 - fade) + x[:, to - n:to] * np.sqrt(fade)
        out.append(y)
    y = np.concatenate(out, 1)
    return y * 10 ** ((LEVEL - loudness(y)) / 20)


def save(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    peak = np.abs(x).max()
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes())
    print(f"{name}: {x.shape[1] / SR:.3f} s, peak {peak:.2f}")


def main():
    for name, (file, bpm, first, parts, back) in SONGS.items():
        if (ROOT / file).exists():
            y = song(file, bpm, first, parts, back)
            save(name, y)
            done, bar = 0, 240 / bpm
            for a, b in parts:
                if a <= back < b:
                    print(f"  a bar {bar:.5f} s, it goes back to {(done + back - a) * bar:.5f} s")
                done += b - a
    voices()


if __name__ == "__main__":
    if sys.argv[1:2] == ["more"]:
        more(sys.argv[2])
    else:
        main()
