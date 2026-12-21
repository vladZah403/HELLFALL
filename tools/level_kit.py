"""What the level builders share: a map painted with rectangles of letters, one
per cell of 1 m, saved as data/levels/NAME.json."""
import json
from pathlib import Path


class Map:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.grid = [["#"] * w for _ in range(h)]

    def rect(self, letter, x0, z0, x1, z1):
        """Both corners included."""
        assert 0 < x0 <= x1 < self.w - 1 and 0 < z0 <= z1 < self.h - 1, f"{letter} {x0},{z0} {x1},{z1} leaves the map"
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.grid[z][x] = letter

    def save(self, name, title, music, start, legend, things, **more):
        """more: air="sand" and so on, "after": the lines shown when the level is done."""
        rows = ["".join(r) for r in self.grid]
        missing = {c for r in rows for c in r} - set(legend)
        assert not missing, f"not in the legend: {missing}"
        text = json.dumps({"title": title, "music": music, "start": start, **more}, ensure_ascii=False)[:-1]
        text += ',\n"legend": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in legend.items()) + "\n},\n"
        text += '"rows": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n],\n"
        text += '"things": [\n' + ",\n".join("  " + json.dumps(t) for t in things) + "\n]}\n"
        json.loads(text)
        out = Path(__file__).resolve().parent.parent / f"data/levels/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print("\n".join(rows))
