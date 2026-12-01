"""Italy and Sicily for the video's opening story (owner, 1 Dec 2026: «можно… на 10 секунд подольше. Тогда… можно
всё-таки добавить Сицилию»).

    python3 design/final-video/build_sicily.py <world-atlas countries-50m.json> design/final-video/hf/assets/sicily.json

Natural Earth 1:50m (world-atlas 2.0.2, public domain), Lambert azimuthal equal-area around the middle of Italy, in the
pixels of a 1920 × 1080 frame. Sicily is the Italian polygon whose centre lies south of 38.5° N and between 12° and
16° E; it is drawn on its own so it can light up. The neighbours are there for the coastline to read.
"""
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from build_sizes import decode, laea  # noqa: E402

NEAR = ["France", "Switzerland", "Austria", "Germany", "Slovenia", "Croatia", "Bosnia and Herz.", "Montenegro", "Serbia",
        "Albania", "Greece", "Macedonia", "North Macedonia", "Kosovo", "Hungary", "Tunisia", "Algeria", "Libya", "Malta",
        "Liechtenstein", "Monaco", "San Marino", "Vatican", "Spain", "Bulgaria", "Romania", "Slovakia", "Czechia"]


def main():
    geoms = decode(json.load(open(sys.argv[1])))
    proj = laea(12.8, 41.2)
    italy = geoms["Italy"]
    cen = lambda p: (sum(q[0] for q in p[0]) / len(p[0]), sum(q[1] for q in p[0]) / len(p[0]))
    sicily = [p for p in italy if cen(p)[1] < 38.5 and 12 < cen(p)[0] < 16 and len(p[0]) > 40]
    rest = [p for p in italy if p not in sicily]
    pts = [proj(*q) for p in italy for q in p[0]]
    x0, x1 = min(x for x, _ in pts), max(x for x, _ in pts)
    y0, y1 = min(y for _, y in pts), max(y for _, y in pts)
    s = 900 / (y1 - y0)
    ox, oy = 960 - (x0 + x1) / 2 * s, 90 - y0 * s
    P = lambda lon, lat: (lambda x, y: (round(ox + x * s, 1), round(oy + y * s, 1)))(*proj(lon, lat))

    def path(polys):
        out = []
        for p in polys:
            for r in p:
                q = [P(*c) for c in r]
                if max(abs(x - 960) for x, _ in q) > 3000:
                    continue
                out.append("M" + "L".join(f"{x},{y}" for x, y in q) + "Z")
        return "".join(out)

    near = [{"name": n, "d": path(geoms[n])} for n in NEAR if n in geoms]
    sx = sum(P(*q)[0] for p in sicily for q in p[0]) / sum(len(p[0]) for p in sicily)
    sy = sum(P(*q)[1] for p in sicily for q in p[0]) / sum(len(p[0]) for p in sicily)
    json.dump({"italy": path(rest), "sicily": path(sicily), "near": near, "sicily_c": [round(sx), round(sy)]}, open(sys.argv[2], "w"))
    print("sicily centre", round(sx), round(sy), "scale", round(s, 3), "px/km")


if __name__ == "__main__":
    main()
