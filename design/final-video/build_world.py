"""The world map for the video's last idea: Europe first, then the whole world (owner, 1 Dec 2026: «in the future…
it's possible to expand… to all the world… make some illustrations about it»).

    python3 design/final-video/build_world.py <world-atlas countries-50m.json> design/final-video/hf/assets/world.json

Natural Earth 1:50m (world-atlas 2.0.2, public domain), the same data as the size comparison, in the cylindrical
projection of Miller (owner, 1 Dec 2026: «карта… чуть сжата, нормально ее расправь»: the equal-area Equal Earth read as
squeezed; Miller is the shape people know). Each country carries a region: eu (Europe, Russia up to 60° E as in build_sizes.py), am, af, as, oc;
Antarctica is left out. The lanes are arcs from Milan to cities on every continent, Almaty among them (the team is from
Kazakhstan). Nothing here is a claim about where zhol works today: the film says «Later, the whole world».
"""
import json
import math
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from build_sizes import EUROPE, clip, decode, lon_cut  # noqa: E402
from europe_line import MASK, dense  # noqa: E402

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
MIDDLE_EAST = {"Saudi Arabia", "Yemen", "Oman", "United Arab Emirates", "Qatar", "Kuwait", "Iraq", "Iran", "Jordan", "Israel",
               "Lebanon", "Syria", "Palestine", "Bahrain", "Turkey", "Cyprus", "N. Cyprus", "Georgia", "Armenia", "Azerbaijan"}
CITIES = [(-74.0, 40.7), (-46.6, -23.5), (-99.1, 19.4), (3.4, 6.5), (36.8, -1.3), (55.3, 25.2), (76.9, 43.2), (72.9, 19.1),
          (121.5, 31.2), (139.7, 35.7), (151.2, -33.9)]
MILAN = (9.2, 45.5)


def ee(lon, lat):
    """Miller cylindrical: x = λ, y = 1.25 · ln tan(π/4 + 0.4 φ)."""
    lat = max(-80.0, min(80.0, lat))
    return math.radians(lon), 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat)))


def main():
    geoms = decode(json.load(open(sys.argv[1])))
    top, bottom = ee(0, 78)[1], ee(0, -50)[1]
    s = min(1760 / (2 * ee(180, 0)[0]), 690 / (top - bottom))
    X = lambda x: 960 + x * s
    Y = lambda y: 80 + (top - y) * s

    def path(rings):
        out = []
        for r in rings:
            if max(q[0] for q in r) - min(q[0] for q in r) > 300:    # a ring wrapped round the antimeridian
                continue
            pts, last = [], None
            for lon, lat in r:
                x, y = ee(lon, lat)
                p = (round(X(x), 1), round(Y(y), 1))
                if last is None or abs(p[0] - last[0]) + abs(p[1] - last[1]) > 1.6:
                    pts.append(p); last = p
            if len(pts) > 2:
                out.append("M" + "L".join(f"{x},{y}" for x, y in pts) + "Z")
        return "".join(out)

    def region(name, polys):
        lons = [p[0] for poly in polys for p in poly[0]]
        lats = [p[1] for poly in polys for p in poly[0]]
        lon, lat = sum(lons) / len(lons), sum(lats) / len(lats)
        if name in EUROPE:
            return "eu"
        if name in MIDDLE_EAST:
            return "as"
        if lon < -25:
            return "am"
        if lat < 37 and -20 < lon < 52:
            return "af"
        if lon > 110 and lat < -8 or lon < -150:
            return "oc"
        return "as"

    countries = []
    for name, polys in geoms.items():
        if name in ("Antarctica", "Fr. S. Antarctic Lands"):
            continue
        if name in ("Russia", "Kazakhstan"):
            # drawn whole in Asia's colour, and again in Europe's colour clipped by the line of the Urals and the Ural
            # River (europe_line.py), so the colours meet along the real line, not a cut at 60° E. Russia's ring runs
            # round the antimeridian (Chukotka): its western longitudes are carried past 180, then cut at 180°.
            whole = []
            for p in polys:
                r = p[0]
                if max(q[0] for q in r) - min(q[0] for q in r) > 300:
                    r = [(q[0] + 360 if q[0] < 0 else q[0], q[1]) for q in r]
                r = clip(r, lon_cut(180, "max"))
                if len(r) > 2:
                    whole.append(r)
            d = path(whole)
            countries.append({"name": name, "region": "as", "d": d})
            countries.append({"name": name + " (Europe)", "region": "eu", "d": d, "clip": True})
            continue
        rings = [r for p in polys for r in p[:1]]
        countries.append({"name": name, "region": region(name, polys), "d": path(rings)})

    mx, my = ee(*MILAN)
    m = (X(mx), Y(my))
    arcs = []
    for lon, lat in CITIES:
        cx, cy = ee(lon, lat)
        c = (X(cx), Y(cy))
        dx, dy = c[0] - m[0], c[1] - m[1]
        dist = math.hypot(dx, dy)
        nx, ny = -dy / dist, dx / dist
        if ny > 0:
            nx, ny = -nx, -ny                                  # bend the arc upward
        k = (m[0] + dx / 2 + nx * dist * 0.22, m[1] + dy / 2 + ny * dist * 0.22)
        arcs.append(f"M{m[0]:.1f},{m[1]:.1f}Q{k[0]:.1f},{k[1]:.1f} {c[0]:.1f},{c[1]:.1f}")
    mask = "M" + "L".join(f"{X(ee(lo, la)[0]):.1f},{Y(ee(lo, la)[1]):.1f}" for lo, la in dense(MASK)) + "Z"
    countries.sort(key=lambda c: c.get("clip", False))           # the clipped European parts on top
    json.dump({"scale": round(s, 2), "countries": countries, "arcs": arcs, "mask": mask}, open(sys.argv[2], "w"))
    from collections import Counter
    print("countries", len(countries), Counter(c["region"] for c in countries), "bytes", sum(len(c["d"]) for c in countries))


if __name__ == "__main__":
    main()
