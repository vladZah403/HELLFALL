"""Cuts free recordings (all CC0, from OpenGameArt, Kenney and Freesound) into what the game plays: python tools/free_sounds.py PACKS [NAME ...]

PACKS: a folder with one folder for each pack, unpacked. The results go to assets/free; they stand before the
game's own sounds of assets/sounds (tools/make_sounds.py) and behind the recordings of assets/own.
CREDITS.md in assets/free says where each of them comes from.
"""
import sys
import wave
from pathlib import Path

import numpy as np

from cut_sounds import ROOT, SR, cut, drive, load, loudness

OUT = ROOT / "assets/free"
WOOD, SFX, SFX2, WATER, SCI, LIFE, LIFE2, STEAM, KENNEY, WIND, BANG, STEPS, SNOW, FIRE, COLD, DUNGEON, PLANT = (
    "100-cc0-metal-and-wood-sfx", "100-cc0-sfx", "100-cc0-sfx-2", "40-cc0-water-splash-slime-sfx", "60-cc0-sci-fi-sfx", "80-cc0-creature-sfx",
    "80-cc0-creture-sfx-2", "steam-release-sounds", "sci-fi-sounds", "wind", "synthesized-explosion", "metal-footsteps-on-concrete", "9-wet-snow-steps",
    "fire-crackling", "abandoned-passages-horror-ambience-loop", "loopable-dungeon-ambience", "factory-ambiance")

FREE, HEART, CHUNKY = "freesound", "heartbeat-sounds", "chunky-explosion"  # the first: NUMBER.mp3 of freesound.org


def two(name):
    return (SFX2, "sfx100v2_" + name)


# ---------- what may be done to a recording ----------

def band(x, lo, hi):
    n = x.shape[1]
    f = np.fft.rfftfreq(2 * n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), 2 * n)[:, :n]


def radio(x):
    """Through a small bad loudspeaker."""
    y = band(x / np.abs(x).max(), 450, 2900)
    return np.tanh(y * 9) + 0.05 * np.random.default_rng(1).normal(0, 1, y.shape)


def tin(x):
    """Inside a helmet: it rings with its own walls."""
    y = np.pad(x, ((0, 0), (0, SR // 6)))
    for ms, g in ((2.3, 0.55), (3.7, 0.45), (5.9, 0.35)):
        k, wet = int(ms * SR / 1000), y.copy()
        for i in range(1, 9):
            wet[:, k * i:] += y[:, :-k * i] * g ** i
        y = wet
    return band(y, 120, 3400)


def deep(x):
    return band(x, 35, 5200)


def crowd(x):
    """Many throats: the same voice, a little higher, lower, later."""
    out = np.zeros((2, int(x.shape[1] * 1.12) + SR // 8))
    for i, (r, late) in enumerate(((1.0, 0.0), (0.944, 0.021), (1.059, 0.034), (0.75, 0.012), (1.5, 0.043))):
        y = slow(x, 1 / r)[:, :out.shape[1] - int(late * SR)]
        k = int(late * SR)
        out[i % 2, k:k + y.shape[1]] += y[0]
        out[1 - i % 2, k:k + y.shape[1]] += 0.6 * y[1]
    return out


def slow(x, k):
    at = np.arange(0, x.shape[1] - 1, 1 / k)
    return np.stack([np.interp(at, np.arange(x.shape[1]), c) for c in x])


# name: ([takes], how much of the game's own sound lies under it, louder than that one by so many dB)
# a take: [layers of (recording, from, to, how much slower, weight, second it begins at, what is done to it)]
def one(rec, a=0.0, b=9.0, k=1.0, w=1.0, at=0.0, does=None):
    return (rec, a, b, k, w, at, does)


def voice(pack, names, k=1.0, does=None, over=None):
    return [[one((pack, n), k=k, does=does)] + ([over] if over else []) for n in names.split()]


SOUNDS = {
    # the sniper talks into a radio
    "radio_wake": (voice(LIFE2, "human_02 human_06", 1.1, radio), 0.45, 0),
    "radio_attack": (voice(LIFE2, "human_01 human_05", 1.0, radio), 0.45, 0),
    "radio_pain": (voice(LIFE, "hurt_03 hurt_05", 1.0, radio), 0.35, 0),
    "radio_death": (voice(LIFE2, "human_03 human_07", 1.25, radio), 0.45, 0),
    # the one behind the shield
    "helm_wake": (voice(LIFE, "grunt_03", 1.25, tin) + voice(LIFE2, "grunt_07", 1.15, tin), 0.35, 0),
    "helm_attack": (voice(LIFE, "grunt_05 troll_02", 1.15, tin), 0.35, 0),
    "helm_pain": (voice(LIFE2, "grunt_08 monster_15", 1.1, tin), 0.35, 0),
    "helm_death": (voice(LIFE2, "die_03", 1.4, tin) + voice(LIFE, "grunt_01", 1.35, tin), 0.35, 0),
    # the lurker is a mouth
    "maw_wake": (voice(LIFE2, "monster_20 roar_06", 1.25, deep, one((LIFE2, "slime_02"), k=1.4, w=0.45, at=0.1)), 0.4, 0),
    "maw_attack": (voice(LIFE2, "roar_04 monster_12", 1.15, deep, one((LIFE, "eat_02"), k=1.2, w=0.6, at=0.25)), 0.4, 0),
    "maw_pain": (voice(LIFE2, "monster_08 grunt_09", 1.1, deep), 0.4, 0),
    "maw_death": (voice(LIFE2, "roar_05", 1.5, deep, one((LIFE2, "slime_08"), k=1.7, w=0.7, at=0.7)), 0.4, 0),
    # the one nobody sees
    "whisper_wake": (voice(LIFE, "alien_03 alien_02", 1.5), 0.45, 0),
    "whisper_attack": (voice(LIFE2, "attack_02 alien_08", 1.15), 0.45, 0),
    "whisper_pain": (voice(LIFE2, "monster_18 misc_18", 1.15), 0.4, 0),
    "whisper_death": (voice(LIFE2, "monster_19", 1.35), 0.45, 0),
    # those who pray
    "chant_wake": (voice(LIFE2, "human_06 grunt_08", 1.7, crowd), 0.7, 0),
    "chant_attack": (voice(LIFE2, "human_05", 1.3, crowd) + voice(LIFE, "troll_01", 1.3, crowd), 0.7, 0),
    "chant_pain": (voice(LIFE2, "human_01", 1.15, crowd), 0.6, 0),
    "chant_death": (voice(LIFE2, "human_07 human_03", 1.9, crowd), 0.6, 0),
    "choir_wake": (voice(LIFE2, "human_03", 2.6, crowd) + voice(LIFE, "howl", 2.6, crowd), 0.8, 0),
    "choir_attack": (voice(LIFE2, "human_05 human_07", 2.0, crowd), 0.8, 0),
    "choir_pain": (voice(LIFE2, "human_01", 1.8, crowd), 0.7, 0),
    "choir_death": (voice(LIFE2, "human_02", 3.2, crowd), 0.8, 0),
    # weapons
    "lance": ([[one((KENNEY, f"laserLarge_00{i}"), 0, 0.6, 1.0 + 0.1 * j, w=1.0), one((SCI, "sfx_16b"), 0.13, 0.5, 0.6, w=0.35)] for j, i in enumerate((1, 4, 3))], 0.6, 0),
    "bolt": ([[one((KENNEY, f"laserSmall_00{i}"), 0, 0.35, 1.3)] for i in (0, 2, 4)], 0.6, 0),
    "launcher": ([[one((KENNEY, "lowFrequency_explosion_001"), 0, 0.4, 0.8), one((SFX, s), 0, 0.3, w=0.7), one((SFX2, "sfx100v2_air_03"), w=0.5, at=0.03)] for s in ("slam_04", "slam_03")], 0.5, 0),
    "burner": ([[one((KENNEY, f"thrusterFire_00{i}"), a, a + 0.5, 1.0), one((FIRE, "fire-1_0"), a, a + 0.5, 1.0, w=0.6)] for i, a in ((0, 0.4), (2, 1.6), (3, 2.7))], 0.6, 0),
    "saw": ([[one((KENNEY, f"engineCircular_00{i}"), 0.2, 1.33, 0.9), one((SFX2, "sfx100v2_loop_machine_03"), 0.0, 0.8, 0.9, w=0.45, at=0.17)] for i in (1, 3)], 0.9, 0),
    "steam": ([[one((STEAM, f"steam_hisses_-_Marker_#{i}"), 0, 1.2)] for i in (1, 2, 3)], 0.0, 0),
    "swing": ([[one((SFX2, "sfx100v2_air_03"), k=k)] for k in (0.8, 1.0)], 0.7, 0),
    "ricochet": ([[one((WOOD, f"metal_hit_0{i}"), 0, 0.2, 0.8)] for i in (2, 4, 5)], 0.6, 0),
    "bounce": ([[one((SFX2, f"sfx100v2_metal_0{i}"), 0, 0.2)] for i in (2, 3, 6)], 0.0, 0),
    # what bursts and burns
    "boom": ([[one((BANG, "synthetic_explosion_1"), 0, 1.1, 1.0), one((KENNEY, f"explosionCrunch_00{i}"), 0, 1.3, 1.0, w=0.8)] for i in (2, 1, 3)], 0.6, 0),
    "fire": ([[one((FIRE, "fire-1"), a, a + 0.6, 1.0), one((KENNEY, "explosionCrunch_000"), 0, 0.5, 0.8, w=0.5)] for a in (0.05, 1.1)], 0.5, 0),
    "slam": ([[one((LIFE2, "stomp_01"), k=1.5), one((SFX2, "sfx100v2_door_03"), k=1.3, w=0.7), one((SFX2, "sfx100v2_stones_02"), k=1.4, w=0.25, at=0.06)]], 0.6, 0),
    "thud": ([[one((LIFE2, "stomp_01"), 0, 0.25, 0.8)], [one((SFX, "door_close_04"), 0.04, 0.24)]], 0.4, 0),
    "crack": ([[one((WOOD, f"wood_breaking_0{i}"), 0, 0.4)] for i in (1, 2)], 0.3, 0),
    "thunder": ([[one(two("thunder_01"), 0.6, 4.6)], [one(two("misc_22"), 0, 3.0, 1.35)]], 0.4, 0),
    # doors, locks, things that are taken
    "mover_start": ([[one((WOOD, "metal_slam_01"), 0, 0.4), one((SFX, "door_01"), 0.4, 1.0, 1.0, w=0.4, at=0.1)]], 0.5, 0),
    "lock": ([[one((WOOD, "lock_open_01"), 0.03, 0.6, 1.0, w=0.35, at=0.2)]], 1.0, 0),
    "key": ([[one((WOOD, f"keys_0{i}"))] for i in (2, 5, 7)], 0.5, 0),
    "streak": ([[one((SFX, "gong_01"), 0, 0.9, 0.7)]], 0.8, 0),
    "far_drip": ([[one((WATER, "bubble_02"), k=0.7)], [one((WATER, "bubble_01"), 0, 0.5, k=0.8)]], 0.7, 0),
    "far_beeps": ([[one((KENNEY, f"computerNoise_00{i}"), a, a + 1.2, 1.2)] for i, a in ((0, 0.5), (2, 2.0), (3, 3.1))], 0.5, 0),
    # steps
    "step": ([[one(two(f"footstep_0{i}"), k=k)] for i, k in ((1, 1.0), (2, 1.0), (1, 1.12), (2, 1.1))], 0.3, 1.5),
    "step_metal": ([[one((STEPS, "metal_steps"), a, a + 0.24)] for a in (-1, -2, -3, -4)], 0.5, 1.5),
    "step_sand": ([[one((SNOW, "montageAudio-20120408@150750"), a, a + 0.32)] for a in (-1, -2, -3, -4)], 0.3, 2),
    "step_wet": ([[one(two(f"footstep_wet_0{i}"))] for i in (1, 2, 3)], 0.4, 0),
    "step_wood": ([[one(two(f"footstep_wood_0{i}"))] for i in (1, 2, 4)], 0.3, 0),
}
# new ones: name: (takes, loudness)
NEW = {
    "heal": ([[one((SFX, "paper_02"), 0, 0.5), one((WATER, "bubble_01"), 0, 0.4, 0.75, w=0.5, at=0.18)]], -14.0),
    "ammo": ([[one(two(f"items_0{i}")), one((WOOD, "metal_spring_01"), 0, 0.25, 1.0, w=0.4, at=0.16)] for i in (1, 2)], -13.5),
    "armor": ([[one((WOOD, "metal_close_01"), 0, 0.5), one((WOOD, "metal_sheet_03"), 0, 0.4, 1.0, w=0.4, at=0.09)]], -12.5),
    "arm": ([[one((WOOD, "metal_open_01"), 0, 0.4), one((WOOD, "metal_close_01"), 0.03, 0.4, 1.0, w=0.9, at=0.24)]], -11.0),  # a weapon is taken
    "craft": ([[one((WOOD, "tools_04"), 0, 0.6), one((WOOD, "hammer_01"), at=0.42), one((WOOD, "hammer_03"), at=0.62), one((WOOD, "lock_open_01"), 0.03, 0.6, w=0.9, at=0.82)]], -11.0),
    "search": ([[one((SFX, "paper_01"), 0, 0.4), one((WOOD, f"keys_0{i}"), 0, 0.3, w=0.35, at=0.2)] for i in (1, 4)], -15.0),
    "gurgle": ([[one((LIFE, "burble_01"), k=1.2), one((LIFE2, "human_05"), k=1.3, w=0.5, at=0.15)]], -11.0),  # last words
    "horn": ([[one((KENNEY, "spaceEngineLow_001"), 0.5, 2.9, 1.15), one((SFX, "gong_02"), 0, 1.1, 2.2, w=0.5)]], -9.0),  # something great wakes, far away
    "toll": ([[one((SFX, "bell_03"), 0, 1.7, 3.2), one((SFX, "gong_01"), 0, 1.4, 2.0, w=0.6)]], -12.0),
    "gears": ([[one(two("loop_machine_04"), 0.3, 2.6, 1.3), one((WOOD, "metal_falling_01"), 0, 1.0, 1.5, w=0.25, at=0.6)]], -12.0),
    "ladle": ([[one((SFX, "metal_12"), 0.18, 1.0, 1.8), one((WATER, "splash_04"), 0, 0.8, 2.0, w=0.6, at=0.7), one((STEAM, "steam_hisses_-_Marker_#1"), 0, 1.4, 1.3, w=0.35, at=1.2)]], -11.0),
    "ice": ([[one(two("glass_05"), k=2.4), one((WOOD, "wood_cracking_02"), k=2.0, w=0.8, at=0.12)], [one((SFX, "glass_04"), 0, 0.8, 2.6), one((WOOD, "wood_breaking_02"), k=1.8, w=0.6)]], -14.0),
    "scream": ([[one((LIFE, "scream_01"), k=1.25)], [one((LIFE, "scream_02"), k=1.4)], [one((LIFE2, "human_04"), k=1.5)]], -13.0),
    # the end of the laboratories, see scripts/game/wound.gd
    "blast": ([[one((FREE, "560510"), 3.9, 8.5), one((CHUNKY, "chunky"), 0, 4.0, 1.25, w=0.8)]], -6.5),
    "ringing": ([[one((FREE, "365956"), 3.4, 8.9)]], -21.0),
    "breath": ([[one((FREE, "319103"), a, b)] for a, b in ((0.05, 2.65), (3.95, 6.55), (7.95, 10.6))], -15.0),
    "downed": ([[one((FREE, "417994"))]], -10.5),
    "leak": ([[one((FREE, "477846"))]], -14.0),
    "pulse": ([[one((HEART, "heartbeat_slow_0"))]], -14.0),
    "knock": ([[one((HEART, "heartbeat_slow_0"), 0.29, 0.56, 1.1)]], -9.5),
    "gasp": ([[one((FREE, "509880"), k=1.45)]], -12.0),
    "jab": ([[one((FREE, "131302"), 0, 1.2, 0.8)]], -16.0),
}
# what goes on and on: seconds, layers of (recording, from, to, how much slower, weight, low, high), how much of the game's own; each layer is laid
# end to end over itself until the time is full
BEDS = {
    "hall": (24, [((PLANT, "Factory_0"), 10, 45, 1.0, 1.0, 25, 9000), ((COLD, "freezer_0"), 0, 31, 1.2, 0.5, 60, 6000)], 0.4, "hall"),
    "machines": (20, [((SFX2, "sfx100v2_loop_machine_02"), 0, 10.6, 1.25, 0.8, 40, 5000), ((KENNEY, "spaceEngineLow_001"), 0, 5, 1.0, 0.7, 30, 4000)], 0.5, "machines"),
    "fire": (18, [((FIRE, "fire-1_0"), 0.05, 3.5, 1.1, 1.0, 35, 12000), ((FIRE, "fire-1"), 0.05, 2.8, 1.35, 0.8, 35, 12000), ((KENNEY, "thrusterFire_003"), 0, 5, 1.6, 0.35, 30, 1500)], 0.5, "fire"),
    "wind": (20, [((WIND, "Wind"), 0.5, 5.8, 1.9, 0.22, 60, 4000), ((WIND, "Wind2"), 0.5, 5.8, 1.6, 0.18, 60, 4000)], 1.0, "wind"),
    "brew": (14, [((WATER, "loop_bubbles_02"), 0, 7.3, 1.5, 1.0, 50, 7000), ((WATER, "loop_bubbles_1"), 0.05, 4.4, 1.9, 0.7, 50, 5000)], 0.5, "brew"),
    "flow": (14, [((WATER, "loop_water_02"), 0, 7.0, 1.0, 1.0, 60, 9000), ((SFX2, "sfx100v2_loop_water_01"), 0, 6.3, 1.0, 0.6, 60, 9000)], 0.3, "flow"),
    "vault": (30, [((DUNGEON, "dungeon_ambient_1_0"), 4, 40, 1.0, 1.0, 30, 7000), ((COLD, "freezer_0"), 0, 31, 1.0, 0.7, 60, 7000)], 0.35, "hall"),  # ice, old passages
    "abyss": (30, [((DUNGEON, "dungeon_ambient_1_0"), 45, 80, 1.9, 0.9, 25, 4000), ((KENNEY, "thrusterFire_003"), 0, 5, 2.2, 0.5, 25, 900)], 0.6, "fire"),  # hell
}
_all = {}


def read(packs, rec):
    if rec not in _all:
        found = [p for p in (packs / rec[0]).glob(rec[1] + ".*") if p.suffix in (".ogg", ".wav", ".mp3", ".flac")]
        assert found, rec
        _all[rec] = load(found[0])
    return _all[rec]


def hits(x, n):
    """Where the n clearest steps of a long recording begin."""
    p = np.convolve((x ** 2).sum(0), np.ones(441) / 441, "same")[::441]
    rise = p[3:] / (p[:-3] + p.max() * 0.01) * p[3:]
    out = []
    for i in np.argsort(-rise):
        if all(abs(i - j) > 32 for j in out):
            out.append(int(i))
        if len(out) == n:
            return [max(0.0, (i + 2) / 100 - 0.02) for i in out]
    return out


def layer(packs, rec, a, b, k, w, at, does):
    x = read(packs, rec)
    if a < 0:  # the n-th step
        a, b = (lambda s: (s, s + b - a))(hits(x, 4)[int(-a) - 1])
    b = min(b, x.shape[1] / SR)
    y = np.pad(x, ((0, 0), (int(0.003 * SR), 0)))
    y = y[:, int(a * SR):int(b * SR)]
    loud = np.flatnonzero(np.abs(y).max(0) > np.abs(y).max() * 0.03)
    y = y[:, max(0, loud[0] - 130):min(y.shape[1], loud[-1] + SR // 12)]
    n = y.shape[1]
    y = cut(np.pad(y, ((0, 0), (int(0.002 * SR), 0))), 0.002, n / SR, min(0.09, n / SR * 0.3))
    y = slow(y, k)
    if does:
        y = does(y)
        m = min(SR // 12, y.shape[1] // 3)
        y[:, -m:] *= np.linspace(1, 0, m)
    return np.pad(y * w * 10 ** ((-12 - loudness(y, 0.1)) / 20), ((0, 0), (int(at * SR), 0)))


def lay(parts):
    out = np.zeros((2, max(p.shape[1] for p in parts)))
    for p in parts:
        out[:, :p.shape[1]] += p
    return out


def own(name):
    for f in (f"{name}.wav", f"{name}_1.wav"):
        if (ROOT / "assets/sounds" / f).exists():
            return load(ROOT / "assets/sounds" / f)
    raise FileNotFoundError(name)


def endless(x, seconds, fade=1.2):
    """Laid end to end over itself; what is over the end is mixed into the beginning."""
    n, f = int(seconds * SR), int(min(fade, x.shape[1] / SR * 0.25) * SR)
    ramp = np.sin(np.linspace(0, np.pi / 2, f))
    y = x.copy()
    y[:, :f] *= ramp
    y[:, -f:] *= ramp[::-1]
    step = x.shape[1] - f
    count = max(1, round(n / step))
    out = np.zeros((2, n))
    for i in range(count):  # a whole number of times, so that no gap is left
        at = np.arange(y.shape[1]) + int(i * n / count)
        np.add.at(out[0], at % n, y[0])
        np.add.at(out[1], at % n, y[1])
    return out


def save(name, x, mono=False):
    OUT.mkdir(parents=True, exist_ok=True)
    x = x.mean(0, keepdims=True) if mono else x
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(len(x))
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes())
    print(f"{name}: {x.shape[1] / SR:.2f} s, {loudness(np.vstack([x, x])[:2], 0.1):.1f}")


def main(packs, only):
    packs = Path(packs)
    want = lambda name: not only or any(name.startswith(o) for o in only)  # noqa: E731
    for name, (takes, under, louder) in SOUNDS.items():
        if want(name):
            old = own(name)
            for i, take in enumerate(takes):
                y = lay([layer(packs, *q) for q in take])
                if under:
                    y = lay([y, old * under * 10 ** ((loudness(y, 0.1) - loudness(old, 0.1)) / 20)])
                save(f"{name}_{i + 1}", drive(y, loudness(old, 0.1) + louder))
    for name, (takes, loud) in NEW.items():
        if want(name):
            for i, take in enumerate(takes):
                save(f"{name}_{i + 1}", drive(lay([layer(packs, *q) for q in take]), loud))
    for name, (seconds, layers, under, like) in BEDS.items():
        if want("air_" + name):
            old = load(ROOT / f"assets/sounds/air_{like}.wav")
            level = lambda x: np.sqrt((x ** 2).mean())  # noqa: E731
            parts = []
            for rec, a, b, k, w, lo, hi in layers:
                y = endless(slow(band(read(packs, rec)[:, int(a * SR):int(b * SR)], lo, hi), k), seconds)
                parts.append(y / level(y) * w)
            y = lay(parts)
            y = y / level(y) + endless(old, seconds) / level(old) * under
            y *= min(level(old) / level(y), 10 ** ((loudness(old, 0.1) + 2.5 - loudness(y, 0.1)) / 20))
            save("air_" + name, 0.97 * np.tanh(y / 0.97), mono=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
