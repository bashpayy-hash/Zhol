"""The United States, China and Europe drawn at one scale for the video, from Natural Earth.

    python3 design/final-video/build_sizes.py <world-atlas countries-50m.json> design/final-video/hf/assets/sizes.json

Source: world-atlas 2.0.2 (Natural Earth 1:50m, public domain), the same data as site/data/europe-map.json. Each region
is drawn in a Lambert azimuthal equal-area projection around its own centre and at the same km per pixel, so the areas
compare truly. Europe is the continent up to the Urals (Russia west of 60° E), as in the script («Europe is the size of
the US or China»: continent ≈ 10 M km², US 9.8, China 9.6). The high-Arctic islands (Svalbard, Franz Josef Land, Novaya
Zemlya) are left out: cut at 60° E, half an island read as a broken strip. Alaska sits on its own to the north-west of the
48 states, at the same scale, never on top of them (owner, 1 Dec 2026: «граница Аляски… нормально все проясни»). The
script prints each region's area, to check against those figures.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from europe_line import MASK, dense, inside as in_europe  # noqa: E402

R = 6371.0
EUROPE = {"Albania", "Andorra", "Austria", "Belarus", "Belgium", "Bosnia and Herz.", "Bulgaria", "Croatia", "Czechia",
          "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy",
          "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg", "Malta", "Moldova", "Monaco", "Montenegro",
          "Netherlands", "Macedonia", "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "Russia", "San Marino",
          "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland", "Ukraine", "United Kingdom", "Vatican", "Kazakhstan"}
# drawn whole and clipped by the line of the Urals and the Ural River (europe_line.py): only their European part shows
CLIPPED = {"Russia", "Kazakhstan"}


def decode(topo):
    """TopoJSON arcs to absolute lon/lat (quantized and delta-encoded)."""
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx; y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        out = []
        for i in idx:
            pts = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(pts if not out else pts[1:])
        return out

    geoms = {}
    for g in topo["objects"]["countries"]["geometries"]:
        name = g.get("properties", {}).get("name")
        if g["type"] == "Polygon":
            polys = [[ring(r) for r in g["arcs"]]]
        elif g["type"] == "MultiPolygon":
            polys = [[ring(r) for r in p] for p in g["arcs"]]
        else:
            continue
        geoms[name] = polys
    return geoms


def clip(ring, keep):
    """Sutherland–Hodgman against one half-plane given as keep(p) and the crossing point."""
    test, cross = keep
    out = []
    for i, p in enumerate(ring):
        q = ring[i - 1]
        if test(p):
            if not test(q):
                out.append(cross(q, p))
            out.append(p)
        elif test(q):
            out.append(cross(q, p))
    return out


def lon_cut(lon0, side):
    def cross(a, b):
        t = (lon0 - a[0]) / (b[0] - a[0])
        return (lon0, a[1] + t * (b[1] - a[1]))
    return ((lambda p: p[0] <= lon0) if side == "max" else (lambda p: p[0] >= lon0)), cross


def laea(lon0, lat0):
    l0, p0 = math.radians(lon0), math.radians(lat0)

    def f(lon, lat):
        l, p = math.radians(lon), math.radians(lat)
        k = math.sqrt(2 / (1 + math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)))
        return R * k * math.cos(p) * math.sin(l - l0), -R * k * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0))
    return f


def area(ring):
    return abs(sum(ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1] for i in range(len(ring)))) / 2


def inside(poly, box):
    lons = [p[0] for p in poly[0]]
    lats = [p[1] for p in poly[0]]
    c = (sum(lons) / len(lons), sum(lats) / len(lats))
    return box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]


def region(polys, proj):
    """Projected polygons (km), with the area of the outer rings minus holes."""
    out, a = [], 0.0
    for poly in polys:
        rings = [[proj(*p) for p in r] for r in poly if len(r) > 2]
        if not rings:
            continue
        out.append(rings)
        a += area(rings[0]) - sum(area(r) for r in rings[1:])
    return out, a


def main():
    geoms = decode(json.load(open(sys.argv[1])))
    us_proj, ak_proj, cn_proj, eu_proj = laea(-98, 39), laea(-152, 63), laea(104, 35), laea(24, 53)
    us_all = geoms["United States of America"]
    us48 = [p for p in us_all if inside(p, (-125, 24, -66, 50))]
    alaska = [p for p in us_all if inside(p, (-180, 50, -129, 72))]
    china = geoms["China"]
    europe = {}
    for name in EUROPE & set(geoms):
        polys = [p for p in geoms[name] if name in CLIPPED or inside(p, (-25, 34, 61, 72))]
        if name in CLIPPED:   # a box around the European part; the line itself is drawn by the clip
            cut = []
            for p in polys:
                if max(q[0] for q in p[0]) - min(q[0] for q in p[0]) > 300:   # the mainland runs round the antimeridian
                    p = [[(q[0] + 360 if q[0] < 0 else q[0], q[1]) for q in r] for r in p]
                rings = [clip(clip(r, lon_cut(75, "max")), lon_cut(19, "min")) for r in p]
                rings = [r for r in rings if len(r) > 2]
                if rings:
                    cut.append(rings)
            polys = [p for p in cut if inside(p, (19, 40, 76, 69.5))]
        if polys:
            europe[name] = polys

    regions = {}
    a_us48, a_ak = region(us48, us_proj)[1], region(alaska, ak_proj)[1]
    regions["us"] = {"parts": [region(us48, us_proj)[0], region(alaska, ak_proj)[0]], "area": a_us48 + a_ak}
    regions["cn"] = {"parts": [region(china, cn_proj)[0]], "area": region(china, cn_proj)[1]}
    eu_parts, eu_area = {}, 0.0
    from PIL import Image, ImageDraw
    for name, polys in sorted(europe.items()):
        pr, a = region(polys, eu_proj)
        eu_parts[name] = pr
        if name in CLIPPED:
            px = 4.0
            xs = [x for rings in pr for r in rings for x, _ in r]; ys = [y for rings in pr for r in rings for _, y in r]
            x0, y0 = min(xs), min(ys)
            W, H = int((max(xs) - x0) / px) + 2, int((max(ys) - y0) / px) + 2
            land, mask = Image.new("1", (W, H)), Image.new("1", (W, H))
            dl, dm = ImageDraw.Draw(land), ImageDraw.Draw(mask)
            for rings in pr:
                dl.polygon([((x - x0) / px, (y - y0) / px) for x, y in rings[0]], fill=1)
                for hole in rings[1:]:
                    dl.polygon([((x - x0) / px, (y - y0) / px) for x, y in hole], fill=0)
            dm.polygon([((eu_proj(lo, la)[0] - x0) / px, (eu_proj(lo, la)[1] - y0) / px) for lo, la in dense(MASK)], fill=1)
            from PIL import ImageChops
            a = ImageChops.logical_and(land, mask).convert("L").histogram()[255] * px * px
            print(name, "European part", round(a / 1e6, 2), "M km²")
        eu_area += a
    regions["eu"] = {"countries": eu_parts, "area": eu_area}
    for k in ("us", "cn", "eu"):
        print(k, f"{regions[k]['area'] / 1e6:.2f} M km²")
    print("europe countries", len(eu_parts))

    # one scale for all three: fit the row into 1920 px with margins and gaps
    def bbox(rings_list):
        xs = [x for rings in rings_list for r in rings for x, _ in r]
        ys = [y for rings in rings_list for r in rings for _, y in r]
        return min(xs), min(ys), max(xs), max(ys)
    b48 = bbox(regions["us"]["parts"][0])
    bak = bbox(regions["us"]["parts"][1])
    bcn = bbox(regions["cn"]["parts"][0])
    inv = lambda name, rings_list: rings_list if name not in CLIPPED else [[[p for p, (lo, la) in zip(r, orig) if in_europe(lo, la)] or r[:1] for r, orig in zip(rings, o)] for rings, o in zip(rings_list, [[r for r in poly if len(r) > 2] for poly in europe[name]])]
    beu = bbox([r for n, v in eu_parts.items() for r in inv(n, v)])
    w_us = b48[2] - b48[0] + 0.0
    w = w_us + (bcn[2] - bcn[0]) + (beu[2] - beu[0])
    gap, left, usable_w = 150, 110, 1920 - 220 - 300
    ak_gap, top = 34, 205                                       # Alaska above the 48 states; the shapes stay below the pill
    base = 690                                                  # bottom line of the shapes, px
    s = min(usable_w / w, (base - top - ak_gap) / (b48[3] - b48[1] + bak[3] - bak[1]), (base - top) / max(bcn[3] - bcn[1], beu[3] - beu[1]))

    def path(rings_list, dx, dy):
        d = []
        for rings in rings_list:
            for r in rings:
                d.append("M" + "L".join(f"{(x * s + dx):.1f},{(y * s + dy):.1f}" for x, y in r) + "Z")
        return "".join(d)

    x = left
    out = {"scale_km_per_px": round(1 / s, 2), "regions": []}
    # United States: the 48 states on the base line, Alaska on its own above their north-west corner, same scale
    dx, dy = x - b48[0] * s, base - b48[3] * s
    us_d = path(regions["us"]["parts"][0], dx, dy)
    ak_bottom = base - (b48[3] - b48[1]) * s - ak_gap
    ak_dx, ak_dy = x - 20 - bak[0] * s, ak_bottom - bak[3] * s
    ak_d = path(regions["us"]["parts"][1], ak_dx, ak_dy)
    out["regions"].append({"id": "us", "label": "United States", "sub": "one country", "d": us_d, "ak": ak_d,
                           "ak_label": [round(x - 20 + (bak[2] - bak[0]) * s + 14), round(ak_bottom - 18)],
                           "cx": x + w_us * s / 2, "area_mkm2": round(regions["us"]["area"] / 1e6, 1)})
    x += w_us * s + gap
    dx, dy = x - bcn[0] * s, base - bcn[3] * s
    out["regions"].append({"id": "cn", "label": "China", "sub": "one country", "d": path(regions["cn"]["parts"][0], dx, dy),
                           "cx": x + (bcn[2] - bcn[0]) * s / 2, "area_mkm2": round(regions["cn"]["area"] / 1e6, 1)})
    x += (bcn[2] - bcn[0]) * s + gap
    dx, dy = x - beu[0] * s, base - beu[3] * s
    eu = [{"name": n, "d": path(p, dx, dy), **({"clip": True} if n in CLIPPED else {})} for n, p in eu_parts.items()]
    mask_d = "M" + "L".join(f"{(eu_proj(lo, la)[0] * s + dx):.1f},{(eu_proj(lo, la)[1] * s + dy):.1f}" for lo, la in dense(MASK)) + "Z"
    out["regions"].append({"id": "eu", "label": "Europe", "sub": f"{len(eu)} countries", "countries": eu, "mask": mask_d,
                           "cx": x + (beu[2] - beu[0]) * s / 2, "area_mkm2": round(eu_area / 1e6, 1)})
    json.dump(out, open(sys.argv[2], "w"))
    print("scale", out["scale_km_per_px"], "km/px; right edge", round(x + (beu[2] - beu[0]) * s))


if __name__ == "__main__":
    main()
