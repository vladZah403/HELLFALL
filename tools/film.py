"""Films the bot at play with a weapon: python tools/film.py GODOT OUT.mp4 --gun=rifle --level=1 --from=20 --seconds=10

The game writes every frame and the sound itself (sixty a second however slow the computer is),
PyAV (pip install av) makes a small file of it. The options are those of tools/check/film.gd.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import av

ROOT = Path(__file__).resolve().parent.parent
SKIP = 0.2  # seconds at the start: the game is still loading


def shoot(godot, options, avi, script="film"):
    quiet = ROOT / "override.cfg"  # the window takes no focus: somebody may be at the computer
    quiet.write_text("[display]\n\nwindow/size/no_focus=true\n\n[editor]\n\nmovie_writer/mjpeg_quality=0.95\n", encoding="utf-8")
    try:
        subprocess.run([godot, "--path", str(ROOT), "--resolution", "1280x720", "--position", "4000,0", "--disable-vsync", "--fixed-fps", "60", "--write-movie", str(avi),
                        "-s", f"res://tools/check/{script}.gd", "--", *options], check=True, stdout=subprocess.DEVNULL, timeout=3600)
    finally:
        quiet.unlink()


def small(avi, out, rate="12M", crf="28", every=1):
    with av.open(str(avi)) as film, av.open(str(out), "w", options={"movflags": "faststart"}) as to:
        seen = film.streams.video[0]
        picture = to.add_stream("libx264", 60 // every, options={"crf": crf, "preset": "fast" if every == 1 else "slow", "maxrate": rate, "bufsize": "16M"})
        picture.width, picture.height, picture.pix_fmt = seen.width, seen.height, "yuv420p"
        c = picture.codec_context
        c.color_range, c.colorspace, c.color_primaries, c.color_trc = 1, 1, 1, 1  # say so: BT.709, limited
        voice = to.add_stream("aac", 48000)
        voice.layout = "stereo"
        turn = av.AudioResampler("fltp", "stereo", 48000)
        n = seen_ = 0
        for packet in film.demux():
            for frame in packet.decode():
                if frame.time is None or frame.time < SKIP:
                    continue
                if isinstance(frame, av.VideoFrame):
                    seen_ += 1
                    if seen_ % every:
                        continue
                    frame = frame.reformat(format="yuv420p", src_colorspace="ITU601", dst_colorspace="ITU709", src_color_range="JPEG", dst_color_range="MPEG")  # else it gets darker
                    frame.pts, frame.time_base = n, picture.codec_context.time_base
                    n += 1
                    to.mux(picture.encode(frame))
                else:
                    for part in turn.resample(frame):
                        part.pts = None
                        to.mux(voice.encode(part))
        to.mux(picture.encode())
        to.mux(voice.encode())
    print(f"{out}: {n * every / 60:.1f} s, {Path(out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        avi = Path(d) / "film.avi"
        if "--menu" in sys.argv:  # the main menu, see tools/check/menu_film.gd
            shoot(sys.argv[1], ["--film"], avi, "menu_film")
        elif "--enemies" in sys.argv:  # how the monsters move, see tools/check/enemy_film.gd
            shoot(sys.argv[1], [q for q in sys.argv[3:] if q != "--enemies"], avi, "enemy_film")
        elif any(q.startswith("--tour=") for q in sys.argv):  # the camera walks through rooms, see tools/check/tour.gd
            shoot(sys.argv[1], sys.argv[3:], avi, "tour")
        elif "--ending" in sys.argv:  # the end of the game, see tools/check/end_film.gd
            shoot(sys.argv[1], ["--ending"], avi, "end_film")
        elif "--scene" in sys.argv:  # the end of the great laboratories, see tools/check/scene_film.gd
            shoot(sys.argv[1], ["--film"], avi, "scene_film")
        else:
            shoot(sys.argv[1], sys.argv[3:], avi)
        small(avi, sys.argv[2], "4500k" if "--ending" in sys.argv else "6M" if "--scene" in sys.argv else "12M", *(("22", 2) if "--ending" in sys.argv else ()))  # Telegram takes 50 MB from a bot
