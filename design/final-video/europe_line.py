"""Where Europe ends in the east, as geographers draw it: the Ural Mountains from the Kara Sea, the Ural River from Orsk
to the Caspian, then across the Caspian (owner, 1 Dec 2026: «включи там… где Западный Казахстан… сделай линию
географической прям до конца, а не… кат»). The points follow the ridge and the river at about half a degree, which is
enough at the scale of the video. MASK is a closed ring: everything west of the line, so a country drawn whole and
clipped by it keeps its European part (Russia up to the Urals, Kazakhstan west of the Ural River).
"""
URALS_AND_RIVER = [
    (66.0, 69.4), (66.2, 68.8), (65.4, 68.2), (64.6, 67.6), (63.6, 67.0), (62.4, 66.2), (61.2, 65.4), (60.2, 64.4),
    (59.6, 63.4), (59.3, 62.2), (59.4, 61.0), (59.5, 60.0), (59.4, 59.0), (59.6, 58.0), (59.7, 57.0), (59.4, 56.0),
    (59.0, 55.0), (58.8, 54.0), (59.0, 53.0), (58.9, 52.0), (58.6, 51.2),                  # the ridge down to Orsk
    (57.6, 51.5), (56.5, 51.7), (55.1, 51.8), (54.0, 51.7), (53.0, 51.6), (52.0, 51.4), (51.4, 51.2),   # the river to Uralsk
    (51.3, 50.4), (51.3, 49.6), (51.5, 48.8), (51.7, 48.0), (51.9, 47.1), (51.9, 46.7),               # and to the Caspian
]
MASK = ([(72.0, 85.0), (72.0, 76.0), (70.5, 74.0), (66.5, 71.5)] + URALS_AND_RIVER
        + [(50.5, 43.0), (49.5, 38.0), (20.0, 30.0), (-30.0, 30.0), (-30.0, 85.0)])


def dense(ring, step=0.5):
    """The ring with points every half degree, so it bends with the projection."""
    out = []
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def inside(lon, lat, ring=MASK):
    c = False
    for i, (x1, y1) in enumerate(ring):
        x2, y2 = ring[i - 1]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            c = not c
    return c
