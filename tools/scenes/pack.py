"""The painted pictures of a scene in one file for the game (scripts/ui/film.gd): python pack.py IN_FOLDER OUT.bin [FPS [EYE.json]]
"FILM", then five numbers of four bytes: how many, wide, high, a second, numbers of the eye for each; where each begins and the end; those numbers (see looks() in dose.py); the pictures (WebP, nothing lost)."""
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image

source, target, fps = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 24
parts = []
for p in sorted(source.glob("[0-9]*.png")):
    img = Image.open(p)
    b = io.BytesIO()
    img.save(b, "WEBP", lossless=True, quality=100, method=5)
    parts.append(b.getvalue())
eyes = json.loads(Path(sys.argv[4]).read_text())[:len(parts)] if len(sys.argv) > 4 else []
assert not eyes or len(eyes) == len(parts)
wide = len(eyes[0]) if eyes else 0
at = [24 + 4 * (len(parts) + 1) + 4 * wide * len(parts)]
for one in parts:
    at.append(at[-1] + len(one))
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(b"FILM" + struct.pack("<5I", len(parts), *img.size, fps, wide) + struct.pack(f"<{len(at)}I", *at) + b"".join(struct.pack(f"<{wide}f", *e) for e in eyes) + b"".join(parts))
print(len(parts), "pictures", target.stat().st_size // 1024, "KB")
