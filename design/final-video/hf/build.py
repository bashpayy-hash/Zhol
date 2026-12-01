"""Writes the HyperFrames project of the one-minute TEF video, script version 3 (docs/26-final-video.md).

Owner, 29 Nov 2026: «мы начинаем с Сицилии… real life problem… US and China slice with Europe… focus more on the
website, show exactly what it is… focus on the network… нужно сказать то, что не было сказано, что что-то делается,
что-то работает»; 1 Dec 2026: «можешь уже апдейтать этот [видео]ряд… вот это все нужно скидывать».
So: Alikhan on camera for Sicily; the Vittoria market quote; the United States, China and Europe at one scale (Natural
Earth, design/final-video/build_sizes.py); five real screens of zhol.live (the radar, the general strike, the Fréjus
event read from the operator's own page, a driver's report in his own words); the Brenner network on the map, from one
WhatsApp to every office on the road; the network spreading over Europe; Alikhan on camera with the team's names.
No deck numbers, no «estimates / warns / updates» again, no AI voice. The look is zhol: paper, brick red, espresso,
sage, Inter.

Run from this folder: python3 build.py, then the HyperFrames check, snapshot and render. A filmed clip saved as
assets/face-open.mp4 or assets/face-close.mp4 replaces its placeholder card on the next build.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GSAP = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'
PAPER, INK, RED, ESP, SAGE, MUTED = "#f6f3ea", "#2b211c", "#b3402c", "#3a2b25", "#2f6b4a", "#7a6c62"

# a still paper grain over the coloured backgrounds (SVG noise: the same in every render)
GRAIN = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'>"
         "<feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>\")")
NIGHT, NIGHT2 = "#241b16", "#3b2c24"

# id, start, duration, kind, options
SCENES = [
    ("open", 0, 8.6, "face", {"clip": "face-open", "card": "Alikhan, on camera in the office: Sicily"}),
    ("sizes", 8.6, 12.6, "sizes", {}),
    # the website, nothing else (owner, 1 Dec 2026: «we want to focus like now on the website… what's the other
    # features of the website… make it that way»)
    ("site", 21.2, 30.4, "site", {"shots": [("a", "site4-home.jpg", 0, 3.1, "zhol.live · live today"),
                                            ("b", "site3-a-radar.jpg", 3.1, 2.5, "Every ban, closure and strike · 8 weeks"),
                                            ("c", "site3-b-list.jpg", 5.6, 2.8, "General strike in Italy · Friday · 76%"),
                                            ("d", "site3-c-strike.jpg", 8.4, 3.2, "From the ministry's strike calendar"),
                                            ("e", "site4-route.jpg", 11.6, 3.7, "Your route only"),
                                            ("f", "site3-d-frejus.jpg", 15.3, 5.9, "What it costs, and the best plan", (1.32, "55% 30%")),
                                            ("g", "site4-risk.jpg", 21.2, 2.2, "A risk report for your lanes"),
                                            ("h", "site4-risk2.jpg", 23.4, 2.6, "What deciding in time would save", (1.15, "40% 20%")),
                                            ("i", "site3-e-report.jpg", 26.0, 4.4, "Drivers report in their own words")]}),
    ("close", 51.6, 7, "face", {"clip": "face-close", "card": "Alikhan, on camera in the office: the team", "team": True}),
    ("end", 58.6, 1.4, "end", {}),
]
TOTAL = 60

# the spoken lines with their planned time; once the voice is recorded the groups follow the real speech
CUES = [
    (0.3, 8.4, "When I was in Sicily, there was no water. Not somewhere far away: on an island millions of tourists visit."),
    (8.8, 21.0, "Europe is the size of the US or China. But each of them is one country, with one government and one set of rules. Europe is dozens of countries, each with its own."),
    (21.4, 24.2, "So we built zhol, and it already works."),
    (24.4, 32.7, "It shows every ban, closure and strike for the next eight weeks, and how likely it is: a general strike in Italy this Friday."),
    (32.9, 36.6, "Pick your route, and you see only what touches it."),
    (36.7, 42.3, "Each event comes with its cost for a truck and the best plan to avoid it."),
    (42.5, 47.1, "Your own lanes get a risk report: what deciding in time would save."),
    (47.3, 51.4, "And drivers tell the radar what they see, in their own words."),
    (51.8, 58.4, "I’m Alikhan. Me and my team, Inkara and Tomiris, look forward to making a difference on Europe’s roads."),
]


def scene_file(sid, body, style, script):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {PAPER}; font-family: Inter, sans-serif; }}
{style}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def whip_in(sel, d=1, at=0.0):
    """The arrival half of a whip: the frame lands from the side, blurred, and sharpens (motion.md: Whip)."""
    return f'    tl.fromTo("{sel}", {{ xPercent: {6 * d}, opacity: 0, filter: "blur(10px)" }}, {{ xPercent: 0, opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "power3.out" }}, {at});'


def whip_out(sel, d=1, at=0.0):
    return f'    tl.to("{sel}", {{ xPercent: {-6 * d}, opacity: 0, filter: "blur(10px)", duration: 0.4, ease: "power2.in" }}, {max(0, at - 0.2):.2f});'


def slam(sid, word, mode, at=0.0, hold=0.75):
    """A full-screen word on paper before the scene (caption-kinetic-slam): four entrances, one per beat."""
    entry = [
        '{ y: -120, opacity: 0 }, { y: 0, opacity: 1, duration: 0.22, ease: "back.out(1.7)" }',
        '{ x: -300, opacity: 0 }, { x: 0, opacity: 1, duration: 0.2, ease: "expo.out" }',
        '{ x: 300, opacity: 0 }, { x: 0, opacity: 1, duration: 0.2, ease: "expo.out" }',
        '{ scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.24, ease: "back.out(2.2)" }',
    ][mode % 4]
    body = f'    <div id="{sid}-slam" class="slam"><p id="{sid}-slam-w">{word}</p></div>'
    style = f"""    #{sid}-slam {{ position: absolute; inset: 0; z-index: 30; display: flex; align-items: center; justify-content: center; background: {PAPER}; }}
    #{sid}-slam-w {{ margin: 0; font-size: 190px; font-weight: 900; letter-spacing: -0.045em; color: {INK}; }}"""
    script = f"""    tl.fromTo("#{sid}-slam-w", {entry}, {at});
    tl.to("#{sid}-slam", {{ xPercent: -100, duration: 0.24, ease: "power3.in" }}, {at + hold});"""
    return body, style, script


def chip(sid, text, at):
    body = f'    <p id="{sid}-chip" class="chip">{text}</p>'
    style = f"""    #{sid}-chip {{ position: absolute; left: 96px; top: 84px; z-index: 20; margin: 0; padding: 12px 26px; border-radius: 999px;
      background: {RED}; color: #fff; font-size: 34px; font-weight: 700; letter-spacing: -0.01em; }}"""
    script = f'    tl.fromTo("#{sid}-chip", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.4, ease: "expo.out" }}, {at});'
    return body, style, script


def still(sid, dur, o, k):
    s_body, s_style, s_script = slam(sid, o["slam"], k)
    c_body, c_style, c_script = chip(sid, o["chip"], 1.15)
    x0, x1 = -40 * o["dir"], 40 * o["dir"]
    body = f"""    <div id="{sid}-cam"><img id="{sid}-img" class="clip" data-start="0" data-duration="{dur}" src="assets/{o['img']}" alt=""></div>
{c_body}
{s_body}"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
{c_style}
{s_style}"""
    script = f"""    tl.fromTo("#{sid}-cam", {{ scale: 1.1, x: {x0} }}, {{ scale: 1.1, x: {x1}, duration: {dur}, ease: "power2.inOut" }}, 0);
{s_script}
{c_script}
{whip_out(f"#{sid}-cam", o["dir"], dur - 0.2)}"""
    return scene_file(sid, body, style, script)


def face(sid, dur, o):
    clip = os.path.join(HERE, "assets", o["clip"] + ".mp4")
    if os.path.exists(clip):
        body = f'    <div id="{sid}-cam"><video id="{sid}-v" class="clip" data-start="0" data-duration="{dur}" src="assets/{o["clip"]}.mp4" playsinline data-has-audio="true"></video></div>'
    else:
        body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <div id="{sid}-card"><p class="k">FILM THIS · YOUR CLIP GOES HERE</p><p class="t">{o['card']}</p><p class="s">Face lit by the window, phone at eye level, landscape, 1080p.</p></div>
    </div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-v {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
    #{sid}-card {{ position: absolute; inset: 0; background: #ded8cc; padding: 380px 140px 0; }}
    #{sid}-card p {{ margin: 0; }}
    #{sid}-card .k {{ font-size: 32px; font-weight: 700; color: {RED}; }}
    #{sid}-card .t {{ margin-top: 18px; font-size: 64px; font-weight: 700; color: {INK}; letter-spacing: -0.02em; }}
    #{sid}-card .s {{ margin-top: 22px; font-size: 32px; color: {MUTED}; }}"""
    # a gentle punch-in halfway, so a long talking shot breathes (motion.md: punch-ins inside a scene)
    script = f"""    tl.fromTo("#{sid}-cam", {{ scale: 1 }}, {{ scale: 1.04, duration: {dur:.1f}, ease: "sine.inOut" }}, 0);"""
    if o.get("team"):
        body += f"""
    <div id="{sid}-lt"><p id="{sid}-lt-k">Oyu team · Bocconi University, Milan</p><p id="{sid}-lt-n">Alikhan · Inkara · Tomiris</p><i id="{sid}-lt-line"></i></div>"""
        style += f"""
    #{sid}-lt {{ position: absolute; left: 110px; bottom: 250px; z-index: 10; }}
    #{sid}-lt-k {{ margin: 0; display: inline-block; padding: 6px 14px; border-radius: 8px; background: {RED}; color: #fff; font-size: 30px; font-weight: 700; }}
    #{sid}-lt-n {{ margin: 10px 0 0; font-size: 72px; font-weight: 900; letter-spacing: -0.03em; color: {INK}; text-shadow: 0 2px 18px rgba(246, 243, 234, .8); }}
    #{sid}-lt-line {{ display: block; width: 280px; height: 6px; margin-top: 8px; border-radius: 3px; background: {SAGE}; transform-origin: left center; }}"""
        script += f"""
    tl.fromTo("#{sid}-lt-k", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.7, ease: "power3.out" }}, 0.5);
    tl.fromTo("#{sid}-lt-n", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.8, ease: "power3.out" }}, 0.7);
    tl.fromTo("#{sid}-lt-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power2.inOut" }}, 1.0);
    tl.fromTo("#{sid}-cam", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, 0);
    tl.to(["#{sid}-cam", "#{sid}-lt"], {{ opacity: 0, duration: 0.5, ease: "power2.inOut" }}, {dur - 0.5:.2f});"""
    if o.get("name"):
        body += f"""
    <div id="{sid}-lt"><p id="{sid}-lt-k">Founder · zhol</p><p id="{sid}-lt-n">Alikhan</p><i id="{sid}-lt-line"></i></div>"""
        style += f"""
    #{sid}-lt {{ position: absolute; left: 110px; bottom: 250px; z-index: 10; }}
    #{sid}-lt-k {{ margin: 0; display: inline-block; padding: 6px 14px; border-radius: 8px; background: {RED}; color: #fff; font-size: 30px; font-weight: 700; }}
    #{sid}-lt-n {{ margin: 10px 0 0; font-size: 72px; font-weight: 900; letter-spacing: -0.03em; color: {INK}; }}
    #{sid}-lt-line {{ display: block; width: 280px; height: 6px; margin-top: 8px; border-radius: 3px; background: {SAGE}; transform-origin: left center; }}"""
        script += f"""
    tl.fromTo("#{sid}-lt-k", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "back.out(2)" }}, 0.3);
    tl.fromTo("#{sid}-lt-n", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.5)" }}, 0.5);
    tl.fromTo("#{sid}-lt-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power4.out" }}, 0.7);
    tl.to("#{sid}-lt", {{ y: -16, opacity: 0, duration: 0.32, ease: "power2.in" }}, 4.3);"""
    return scene_file(sid, body, style, script)


def europe_paths(sid):
    data = json.load(open(os.path.join(HERE, "..", "..", "..", "site", "data", "europe-map.json")))
    pts = {c["id"]: set(re.findall(r"-?\d+\.?\d*,-?\d+\.?\d*", c["d"])) for c in data["countries"]}
    ids = [c["id"] for c in data["countries"]]
    nb = {i: {j for j in ids if j != i and len(pts[i] & pts[j]) >= 2} for i in ids}
    return data, pts, nb


def centre_dist(pts, cid, cx, cy):
    xs = [float(p.split(",")[0]) for p in pts[cid]]
    ys = [float(p.split(",")[1]) for p in pts[cid]]
    return (sum(xs) / len(xs) - cx) ** 2 + (sum(ys) / len(ys) - cy) ** 2


def svg_frame():
    w = 1000
    h = w * 1080 / 1920
    return f"0 {400 - h / 2 - 10:.1f} {w} {h:.1f}"


def map_scene(sid, dur, o):
    """Europe from Natural Earth (site/data/europe-map.json): the countries snap in from the Alps outwards, each in its
    own tone and never the same as a neighbour, then the crossings the radar watches pop in red."""
    data, pts, nb = europe_paths(sid)
    outside = {"DZ", "MA", "TN", "TR", "RU", "BY", "UA", "MD", "IS"}
    tones = ["#ead9bd", "#d9e2cf", "#e4cdb8", "#f0e6d2", "#d6dccb"]
    colour = {}
    for a in sorted(pts, key=lambda x: -len(nb[x])):
        colour[a] = "#ece7dc" if a in outside else next(t for t in tones if t not in {colour.get(b) for b in nb[a]})
    order = sorted(data["countries"], key=lambda c: centre_dist(pts, c["id"], 547, 405))
    paths = "\n".join(f'        <path class="cty" d="{c["d"]}" fill="{colour[c["id"]]}"/>' for c in order)
    dots = "\n".join(f'        <circle class="dot" cx="{p["x"]}" cy="{p["y"]}" r="6"/>' for p in data["places"].values())
    body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="{svg_frame()}" xmlns="http://www.w3.org/2000/svg">
        <rect x="-50" y="-50" width="1100" height="1000" fill="#dfe8e2"/>
        <g stroke="#fffaf0" stroke-width="1.6" stroke-linejoin="round">
{paths}
        </g>
        <g fill="{RED}" stroke="#fffaf0" stroke-width="2">
{dots}
        </g>
      </svg>
    </div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    #{sid}-svg .dot {{ transform-box: fill-box; transform-origin: center; }}"""
    n, m = len(order), len(data["places"])
    script = f"""    tl.fromTo("#{sid}-svg .cty", {{ opacity: 0, scale: 0.96, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "expo.out", stagger: {1.4 / n:.3f} }}, 0.1);
    tl.fromTo("#{sid}-svg .dot", {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "back.out(1.8)", stagger: {1.3 / m:.3f} }}, 2.2);
    tl.fromTo("#{sid}-cam", {{ scale: 1.12 }}, {{ scale: 1.0, duration: 2.0, ease: "power3.out" }}, 0);
    tl.to("#{sid}-cam", {{ scale: 1.05, duration: {dur - 2.2:.1f}, ease: "power2.inOut" }}, 2.0);
{whip_out(f"#{sid}-cam", 1, dur - 0.2)}"""
    return scene_file(sid, body, style, script)


def grow_scene(sid, dur, o):
    """Then the rest of Europe: Italy lights first in brick, then every other European country turns sage, nearest
    first, so the network spreads out of Italy across the map."""
    s_body, s_style, s_script = slam(sid, o["slam"], 2)
    data, pts, nb = europe_paths(sid)
    outside = {"DZ", "MA", "TN", "TR", "RU", "BY", "UA", "MD", "IS"}
    italy = next(c for c in data["countries"] if c["id"] == "IT")
    xs = [float(p.split(",")[0]) for p in pts["IT"]]
    ys = [float(p.split(",")[1]) for p in pts["IT"]]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    rest = sorted([c for c in data["countries"] if c["id"] not in outside and c["id"] != "IT"], key=lambda c: centre_dist(pts, c["id"], cx, cy))
    others = [c for c in data["countries"] if c["id"] in outside]
    paths = "\n".join(f'        <path class="out" d="{c["d"]}" fill="#ece7dc"/>' for c in others)
    paths += "\n" + "\n".join(f'        <path class="eu" d="{c["d"]}" fill="#e9e3d6"/>' for c in rest)
    paths += f'\n        <path id="{sid}-it" d="{italy["d"]}" fill="#e9e3d6"/>'
    body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="{svg_frame()}" xmlns="http://www.w3.org/2000/svg">
        <rect x="-50" y="-50" width="1100" height="1000" fill="#dfe8e2"/>
        <g stroke="#fffaf0" stroke-width="1.6" stroke-linejoin="round">
{paths}
        </g>
      </svg>
    </div>
{s_body}"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
{s_style}"""
    script = f"""{s_script}
    tl.fromTo("#{sid}-it", {{ attr: {{ fill: "#e9e3d6" }} }}, {{ attr: {{ fill: "#d98b72" }}, duration: 0.4, ease: "power2.out" }}, 1.1);
    tl.fromTo("#{sid}-svg .eu", {{ attr: {{ fill: "#e9e3d6" }} }}, {{ attr: {{ fill: "#b9d0b4" }}, duration: 0.3, ease: "power2.out", stagger: {2.6 / len(rest):.3f} }}, 1.6);
    tl.fromTo("#{sid}-cam", {{ scale: 1.18 }}, {{ scale: 1.0, duration: {dur - 1.2:.1f}, ease: "power2.inOut", transformOrigin: "56% 62%" }}, 1.0);
{whip_out(f"#{sid}-cam", -1, dur - 0.2)}"""
    return scene_file(sid, body, style, script)


def site_scene(sid, dur, o):
    """Real screens of zhol.live in a browser window, cut with a blur swap, each with a short chip saying what it is."""
    shots = o["shots"]
    shots = [tuple(x) + ((None,) if len(x) == 5 else ()) for x in shots]
    imgs = "\n".join(f'        <div id="{sid}-{k}" class="clip shot" data-start="{a}" data-duration="{d:.1f}"><img id="{sid}-{k}-img" src="assets/{src}" alt=""></div>' for k, src, a, d, _, _ in shots)
    chips = "\n".join(f'    <p id="{sid}-chip-{k}" class="clip schip" data-start="{a}" data-duration="{d:.1f}">{t}</p>' for k, _, a, d, t, _ in shots)
    blobs = "\n".join(f'      <div id="{sid}-b{i}" class="blob"></div>' for i in range(4))
    body = f"""    <div id="{sid}-bg">
{blobs}
    </div>
    <div id="{sid}-grain"></div>
    <div id="{sid}-in"></div>
    <div id="{sid}-win">
      <div id="{sid}-bar" data-layout-ignore><i></i><i></i><i></i><p>zhol.live</p></div>
      <div id="{sid}-view">
{imgs}
      </div>
    </div>
{chips}"""
    style = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: #f2eadb; overflow: hidden; }}
    .blob {{ position: absolute; width: 1250px; height: 1250px; border-radius: 50%; background: radial-gradient(circle closest-side, currentColor 0%, transparent 100%); }}
    #{sid}-b0 {{ left: -420px; top: -520px; }}
    #{sid}-b1 {{ right: -460px; bottom: -560px; }}
    #{sid}-b2 {{ right: -380px; top: -600px; }}
    #{sid}-b3 {{ left: -480px; bottom: -600px; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .16; mix-blend-mode: multiply; }}
    #{sid}-in {{ position: absolute; inset: 0; background: {NIGHT}; }}
    #{sid}-win {{ position: absolute; left: 230px; top: 74px; width: 1460px; scale: 0.94; transform-origin: 50% 0%; border-radius: 22px; overflow: hidden;
      background: #fbf9f3; border: 2px solid rgba(226, 219, 204, .9); box-shadow: 0 60px 120px -40px rgba(60, 35, 15, .45), 0 0 0 1px rgba(255, 255, 255, .5); }}
    #{sid}-bar {{ height: 52px; display: flex; align-items: center; gap: 10px; padding: 0 22px; background: #f1ece1; border-bottom: 2px solid #e2dbcc; }}
    #{sid}-bar i {{ width: 14px; height: 14px; border-radius: 50%; background: #d8cfbe; }}
    #{sid}-bar p {{ margin: 0 auto; transform: translateX(-34px); padding: 5px 30px; border-radius: 999px; background: #fbf9f3; font-size: 20px; font-weight: 700; color: #6b5f55; }}
    #{sid}-view {{ position: relative; width: 1460px; height: 913px; overflow: hidden; }}
    #{sid}-view .shot {{ position: absolute; left: 0; top: 0; width: 1460px; height: 913px; overflow: hidden; }}
    #{sid}-view .shot img {{ display: block; width: 1460px; height: 913px; object-fit: cover; object-position: top; }}
    .schip {{ position: absolute; left: 140px; top: 46px; z-index: 20; margin: 0; padding: 12px 26px; border-radius: 999px; background: {RED};
      color: #fff; font-size: 32px; font-weight: 700; letter-spacing: -0.01em; box-shadow: 0 14px 30px -16px rgba(60, 20, 10, .5); }}"""
    # the colours of each part: warm for the radar and the strike, sage and sky for the route, brick for the cost,
    # green for what deciding in time saves, sky for the drivers
    phases = [(0, ["#ecc68c", "#e9a083", "#f3d4b3", "#c8d9bc"]), (11.6, ["#a9caa7", "#b5d0d9", "#e8d2a2", "#cfe1c5"]),
              (15.3, ["#e48b6e", "#f0c38a", "#f1b79d", "#f2d9bc"]), (21.2, ["#9ec8a1", "#c4e0bf", "#ead5a3", "#bfd8dc"]),
              (26.0, ["#b2cdda", "#bcd5b7", "#ebd2a3", "#f0c5ad"])]
    script = [f'    tl.set("#{sid}-b{i}", {{ color: "{c}" }}, 0);' for i, c in enumerate(phases[0][1])]
    for t, cols in phases[1:]:
        script += [f'    tl.to("#{sid}-b{i}", {{ color: "{c}", duration: 1.4, ease: "sine.inOut" }}, {t - 0.5:.1f});' for i, c in enumerate(cols)]
    drift = [(220, 140), (-260, -120), (-200, 180), (240, -160)]
    script += [f'    tl.fromTo("#{sid}-b{i}", {{ x: 0, y: 0, scale: 1 }}, {{ x: {dx}, y: {dy}, scale: {1.12 if i % 2 else 0.92}, duration: {dur:.1f}, ease: "sine.inOut" }}, 0);' for i, (dx, dy) in enumerate(drift)]
    script.append(f'    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.8, ease: "power2.inOut" }}, 0);')
    script.append(whip_in(f"#{sid}-win", 1, 0.15))
    for k, _, a, d, _, zoom in shots:
        if zoom:
            script.append(f'    tl.fromTo("#{sid}-{k}-img", {{ scale: 1 }}, {{ scale: {zoom[0]}, duration: {d - 0.6:.1f}, ease: "sine.inOut", transformOrigin: "{zoom[1]}" }}, {a + 0.4:.2f});')
        if a > 0:
            script.append(f'    tl.fromTo("#{sid}-{k}", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out" }}, {a});')
        script.append(f'    tl.fromTo("#{sid}-chip-{k}", {{ x: -30, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {a + 0.15:.2f});')
    script.append(f'    tl.fromTo("#{sid}-view", {{ scale: 1 }}, {{ scale: 1.05, duration: {dur - 0.4:.1f}, ease: "power2.inOut", transformOrigin: "40% 30%" }}, 0.2);')
    script.append(whip_out(f"#{sid}-win", 1, dur - 0.2))
    script.append(f'    tl.to("#{sid}-bg, #{sid}-grain", {{ opacity: 0, duration: 0.5, ease: "power2.in" }}, {dur - 0.5:.2f});')
    return scene_file(sid, body, style, "\n".join(script))


def quote_scene(sid, dur, o):
    """The Vittoria market in October: a trader's words, word by word, with the source (site/story.html)."""
    words = "“Since Friday, not a single crate.”".split()
    spans = "".join(f'<span class="w">{w}</span> ' for w in words)
    body = f"""    <div id="{sid}-stage" class="clip" data-start="0" data-duration="{dur}">
      <p id="{sid}-k">Vittoria market, Sicily · October 2026 · a five-day blockade</p>
      <p id="{sid}-q">{spans}</p>
      <p id="{sid}-src">A trader at the market, to Il Post, 21 October 2026</p>
    </div>"""
    style = f"""    #{sid}-stage {{ position: absolute; inset: 0; padding: 250px 170px 0; }}
    #{sid}-stage p {{ margin: 0; }}
    #{sid}-k {{ display: inline-block; padding: 12px 26px; border-radius: 999px; background: {RED}; color: #fff; font-size: 32px; font-weight: 700; }}
    #{sid}-q {{ margin-top: 48px !important; font-size: 124px; line-height: 1.04; font-weight: 900; letter-spacing: -0.04em; color: {INK}; max-width: 1500px; }}
    #{sid}-q .w {{ display: inline-block; }}
    #{sid}-src {{ margin-top: 40px !important; font-size: 34px; color: {MUTED}; }}"""
    script = f"""    tl.fromTo("#{sid}-k", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.4, ease: "expo.out" }}, 0.1);
    tl.fromTo("#{sid}-q .w", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out", stagger: 0.14 }}, 2.6);
    tl.fromTo("#{sid}-src", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out" }}, 3.6);
    tl.to("#{sid}-stage", {{ opacity: 0, filter: "blur(8px)", duration: 0.4, ease: "power2.in" }}, {dur - 0.4:.2f});"""
    return scene_file(sid, body, style, script)


def sizes_scene(sid, dur, o):
    """The United States, China and Europe at one scale (assets/sizes.json, Natural Earth, equal-area), on a night map
    table so this scene stands apart from the paper ones (owner, 1 Dec 2026: «чтобы иногда фоны были поинтереснее»).
    The why (owner, 1 Dec 2026: «потому что там все unified… same government… они одна страна… а в Европе нужно…
    помогать»): the US and China are one country each, with one government and one set of rules; Europe first shows as
    one shape of the same size, then breaks into its countries, each in its own tone. Alaska stands on its own, north-west
    of the 48 states («граница Аляски… нормально все проясни»)."""
    data = json.load(open(os.path.join(HERE, "assets", "sizes.json")))
    tones = ["#d98f6f", "#a9c497", "#e5bb80", "#c4aa92", "#93bca3", "#eba98b", "#d6cb8c", "#b58f73"]
    base = "#cbbda6"
    us, cn, eu = data["regions"]
    eu_paths = "\n".join(f'        <path class="eu" d="{c["d"]}" fill="{base}"/>' for c in eu["countries"])
    def lab(r, cls, sub):
        return (f'      <div class="lab {cls}" style="left:{r["cx"] - 300:.0f}px"><p class="n">{r["label"]}</p><p class="s">{sub}</p>'
                f'<p class="a">≈ {r["area_mkm2"]:.1f} M km²</p></div>')
    glows = "\n".join(f'      <div id="{sid}-g-{r["id"]}" class="glow" style="left:{r["cx"] - 420:.0f}px"></div>' for r in (us, cn, eu))
    akx, aky = us["ak_label"]
    body = f"""    <div id="{sid}-bg"></div>
    <div id="{sid}-grid"></div>
    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
{glows}
      <p id="{sid}-k">Same scale · Natural Earth</p>
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
        <g stroke="{NIGHT}" stroke-width="1.3" stroke-linejoin="round">
        <path id="{sid}-us" d="{us["d"]}" fill="{base}"/>
        <path id="{sid}-ak" d="{us["ak"]}" fill="{base}"/>
        <path id="{sid}-cn" d="{cn["d"]}" fill="{base}"/>
        <g id="{sid}-eu">
{eu_paths}
        </g>
        </g>
      </svg>
      <p id="{sid}-akl" style="left:{akx}px;top:{aky}px">Alaska</p>
{lab(us, "us", "one country · one set of rules")}
{lab(cn, "cn", "one country · one set of rules")}
{lab(eu, "eu", "dozens of countries · dozens of rules")}
    </div>
    <div id="{sid}-grain"></div>
    <div id="{sid}-in"></div>"""
    style = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 46%, {NIGHT2} 0%, {NIGHT} 72%, #1b1410 100%); }}
    #{sid}-grid {{ position: absolute; inset: -96px; background-image: linear-gradient(rgba(246, 243, 234, .055) 1.5px, transparent 1.5px),
      linear-gradient(90deg, rgba(246, 243, 234, .055) 1.5px, transparent 1.5px); background-size: 96px 96px; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .22; mix-blend-mode: soft-light; pointer-events: none; }}
    #{sid}-in {{ position: absolute; inset: 0; background: {PAPER}; pointer-events: none; }}
    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    .glow {{ position: absolute; top: 90px; width: 840px; height: 840px; border-radius: 50%;
      background: radial-gradient(circle closest-side, rgba(236, 178, 112, .20) 0%, rgba(236, 178, 112, 0) 100%); }}
    #{sid}-g-eu {{ background: radial-gradient(circle closest-side, rgba(232, 116, 84, .26) 0%, rgba(232, 116, 84, 0) 100%); }}
    #{sid}-k {{ position: absolute; left: 0; right: 0; top: 108px; width: max-content; margin: 0 auto; padding: 10px 24px; border-radius: 999px; background: {PAPER}; color: {INK}; font-size: 28px; font-weight: 700; }}
    #{sid}-akl {{ position: absolute; margin: 0; font-size: 24px; font-weight: 600; color: rgba(246, 243, 234, .6); }}
    .lab {{ position: absolute; top: 712px; width: 600px; text-align: center; }}
    .lab p {{ margin: 0; }}
    .lab .n {{ font-size: 50px; font-weight: 900; letter-spacing: -0.03em; color: {PAPER}; }}
    .lab .s {{ margin-top: 4px; font-size: 28px; font-weight: 700; color: #e6cb9f; white-space: nowrap; }}
    .lab .a {{ margin-top: 4px; font-size: 24px; font-weight: 600; color: rgba(246, 243, 234, .6); }}
    .lab.eu .n, .lab.eu .s {{ color: #f08f6d; }}"""
    n = len(eu["countries"])
    fills = "\n".join(f'    tl.to("#{sid}-svg .eu:nth-of-type({i + 1})", {{ attr: {{ fill: "{tones[i % len(tones)]}" }}, duration: 0.5, ease: "power2.inOut" }}, {9.2 + 1.4 * i / n:.2f});' for i in range(n))
    script = f"""    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.7, ease: "power2.inOut" }}, 0);
    tl.fromTo("#{sid}-grid", {{ x: 0, y: 0 }}, {{ x: -48, y: -24, duration: {dur:.1f}, ease: "none" }}, 0);
    tl.fromTo("#{sid}-k", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0.3);
    tl.fromTo("#{sid}-eu, #{sid}-g-eu", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.8, ease: "power2.out" }}, 0.4);
    tl.fromTo("#{sid}-us, #{sid}-ak, #{sid}-g-us", {{ opacity: 0, scale: 0.96, transformOrigin: "50% 100%" }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out" }}, 2.0);
    tl.fromTo("#{sid}-akl", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, 2.6);
    tl.fromTo("#{sid}-cn, #{sid}-g-cn", {{ opacity: 0, scale: 0.96, transformOrigin: "50% 100%" }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out" }}, 2.7);
    tl.fromTo("#{sid} .lab .n", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out", stagger: 0.2 }}, 3.3);
    tl.fromTo("#{sid} .lab .a", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, 3.6);
    tl.fromTo("#{sid} .lab.us .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 5.4);
    tl.fromTo("#{sid} .lab.cn .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 5.8);
{fills}
    tl.to("#{sid}-g-eu", {{ scale: 1.12, duration: 1.6, ease: "sine.inOut" }}, 9.2);
    tl.fromTo("#{sid} .lab.eu .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 9.6);
    tl.fromTo("#{sid}-cam", {{ scale: 1.03 }}, {{ scale: 1.0, duration: {dur:.1f}, ease: "sine.inOut" }}, 0);
{whip_out(f"#{sid}-cam", 1, dur - 0.2)}"""
    return scene_file(sid, body, style, script)


# the projection of site/data/europe-map.json: longitude and latitude to its map units
def P(lon, lat):
    return (lon + 6) * 0.694658 * 44.986142, (56 - lat) * 44.986142


def brenner_scene(sid, dur, o):
    """The Brenner road from Verona to Munich on the Natural Earth map: a driver's WhatsApp at the pass, a second
    office confirms, then every office on that road lights up (timed to the line, ~0.35 s a word)."""
    data = json.load(open(os.path.join(HERE, "..", "..", "..", "site", "data", "europe-map.json")))
    lanes = json.load(open(os.path.join(HERE, "..", "..", "..", "zhol", "data", "lanes.json")))["lanes"]
    wp = next(l for l in lanes if l["id"] == "MIL-MUC-BRENNER")["waypoints"]
    route = [w for w in wp if w[0] not in ("Milano", "Brescia")]
    vx, vy, vh = 406.3, 345.0, 165.0
    vw = vh * 16 / 9
    sc = 1920 / vw
    px = lambda lon, lat: ((P(lon, lat)[0] - vx) * sc, (P(lon, lat)[1] - vy) * sc)
    pts = [P(w[2], w[1]) for w in route]
    d = "M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    length = sum(((pts[i][0] - pts[i - 1][0]) ** 2 + (pts[i][1] - pts[i - 1][1]) ** 2) ** 0.5 for i in range(1, len(pts)))
    offices = [w for w in route if w[0] in ("Verona", "Trento", "Bolzano", "Innsbruck", "Kufstein", "Rosenheim", "München")]
    bx, by = px(11.5056, 47.0024)
    tone = {"IT": "#ead9bd", "AT": "#d9e2cf", "DE": "#f0e6d2", "CH": "#e4cdb8", "SI": "#d6dccb", "LI": "#e4cdb8"}
    paths = "\n".join(f'        <path id="{sid}-c-{c["id"]}" d="{c["d"]}" fill="{tone.get(c["id"], "#ece7dc")}"/>' for c in data["countries"])
    pins = []
    for i, w in enumerate(offices):
        x, y = px(w[2], w[1])
        side = "r" if w[0] not in ("Bolzano", "Kufstein") else "l"
        pins.append(f'      <div id="{sid}-o{i}" class="office {side}" style="left:{x:.0f}px; top:{y:.0f}px"><i></i><span>{w[0]}</span></div>')
    by_dist = sorted(range(len(offices)), key=lambda i: (px(offices[i][2], offices[i][1])[1] - by) ** 2 + (px(offices[i][2], offices[i][1])[0] - bx) ** 2)
    bol = next(i for i, w in enumerate(offices) if w[0] == "Bolzano")
    blx, bly = px(offices[bol][2], offices[bol][1])
    # the queue south of the pass, along the road towards Bolzano
    qx0, qy0 = P(11.5056, 47.0024)
    qx1, qy1 = P(11.3548, 46.4983)
    queue = "\n".join(f'        <circle class="q" cx="{qx0 + (qx1 - qx0) * t:.2f}" cy="{qy0 + (qy1 - qy0) * t:.2f}" r="1.35"/>' for t in [0.05 + 0.055 * k for k in range(8)])
    labels = [("ITALY", 10.3, 45.95), ("AUSTRIA", 13.35, 47.8), ("GERMANY", 10.6, 48.05), ("SWITZERLAND", 8.9, 46.75)]
    ctext = "\n".join(f'      <p class="cty" style="left:{px(lo, la)[0]:.0f}px; top:{px(lo, la)[1]:.0f}px">{t}</p>' for t, lo, la in labels)
    body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="{vx} {vy} {vw:.2f} {vh}" xmlns="http://www.w3.org/2000/svg">
        <rect x="{vx - 20}" y="{vy - 20}" width="{vw + 40:.1f}" height="{vh + 40}" fill="#dfe8e2"/>
        <g stroke="#fffaf0" stroke-width="0.5" stroke-linejoin="round">
{paths}
        </g>
        <path id="{sid}-road" d="{d}" fill="none" stroke="{RED}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{length:.2f}" stroke-dashoffset="{length:.2f}"/>
        <g fill="{ESP}">
{queue}
        </g>
        <circle id="{sid}-ring" cx="{qx0:.2f}" cy="{qy0:.2f}" r="2" fill="none" stroke="{SAGE}" stroke-width="0.8"/>
      </svg>
{ctext}
{chr(10).join(pins)}
      <div id="{sid}-pass" style="left:{bx:.0f}px; top:{by:.0f}px"><b></b><p class="n">Brenner Pass</p><p class="s">between Italy and Austria</p></div>
      <div id="{sid}-msg" style="left:{bx + 400:.0f}px; top:{by - 70:.0f}px"><p class="h">Driver · WhatsApp · 06:52</p><p class="t">Queue at the Brenner, about 4 km southbound. Trucks stopped.</p></div>
      <div id="{sid}-ok" style="left:{blx - 600:.0f}px; top:{bly - 70:.0f}px"><svg viewBox="0 0 24 24" width="40" height="40"><circle cx="12" cy="12" r="12" fill="{SAGE}"/><path d="M6.5 12.5l3.6 3.6 7.4-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg><p>A second office confirms it</p></div>
    </div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    #{sid}-svg .q {{ opacity: 0; }}
    .cty {{ position: absolute; margin: 0; transform: translate(-50%, -50%); font-size: 26px; font-weight: 800; letter-spacing: 0.22em; color: rgba(58, 43, 37, .38); }}
    .office {{ position: absolute; transform: translate(-50%, -50%); display: flex; align-items: center; gap: 10px; }}
    .office i {{ display: block; width: 30px; height: 30px; border-radius: 9px; background: {ESP}; border: 4px solid #fffaf0; box-shadow: 0 6px 14px -8px rgba(0,0,0,.5); }}
    .office span {{ font-size: 26px; font-weight: 700; color: {INK}; background: rgba(251, 249, 243, .85); padding: 2px 10px; border-radius: 8px; }}
    .office.l {{ flex-direction: row-reverse; }}
    .office.r span {{ order: 2; }}
    #{sid}-pass {{ position: absolute; transform: translate(-50%, -50%); }}
    #{sid}-pass b {{ display: block; width: 34px; height: 34px; border-radius: 50%; background: {RED}; border: 5px solid #fffaf0; box-shadow: 0 0 0 8px rgba(179, 64, 44, .25); }}
    #{sid}-pass p {{ position: absolute; left: 52px; margin: 0; white-space: nowrap; }}
    #{sid}-pass .n {{ top: -14px; font-size: 40px; font-weight: 900; letter-spacing: -0.02em; color: {INK}; }}
    #{sid}-pass .s {{ top: 34px; font-size: 26px; font-weight: 600; color: {MUTED}; }}
    #{sid}-msg {{ position: absolute; width: 560px; padding: 20px 26px 22px; border-radius: 6px 26px 26px 26px; background: #fffdf8; box-shadow: 0 20px 40px -20px rgba(60, 40, 20, .5); transform-origin: left bottom; }}
    #{sid}-msg p {{ margin: 0; }}
    #{sid}-msg .h {{ font-size: 22px; font-weight: 700; color: {SAGE}; }}
    #{sid}-msg .t {{ margin-top: 6px !important; font-size: 32px; line-height: 1.28; font-weight: 600; color: {INK}; }}
    #{sid}-ok {{ position: absolute; display: flex; align-items: center; gap: 14px; padding: 14px 22px; border-radius: 999px; background: #fffdf8; box-shadow: 0 16px 34px -18px rgba(60, 40, 20, .5); }}
    #{sid}-ok p {{ margin: 0; font-size: 30px; font-weight: 700; color: {INK}; }}"""
    k = dur / 13.5                      # the beats were set for 13.5 s; the line now takes a little longer
    lines = [whip_in(f"#{sid}-cam", 1, 0),
             f'    tl.to("#{sid}-road", {{ strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut" }}, 0.3);',
             f'    tl.fromTo("#{sid} .office", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.55, ease: "power3.out", stagger: 0.12 }}, 0.7);',
             f'    tl.fromTo("#{sid} .cty", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0.4);',
             f'    tl.fromTo("#{sid}-pass", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.6, ease: "power3.out" }}, {1.7 * k:.2f});',
             f'    tl.fromTo("#{sid}-c-IT", {{ attr: {{ fill: "#ead9bd" }} }}, {{ attr: {{ fill: "#e3c39f" }}, duration: 0.4 }}, {3.2 * k:.2f});',
             f'    tl.fromTo("#{sid}-c-AT", {{ attr: {{ fill: "#d9e2cf" }} }}, {{ attr: {{ fill: "#c3d4b6" }}, duration: 0.4 }}, {3.6 * k:.2f});',
             f'    tl.fromTo("#{sid}-svg .q", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out", stagger: 0.3 }}, {4.6 * k:.2f});',
             f'    tl.fromTo("#{sid}-msg", {{ scale: 0.92, y: 14, opacity: 0 }}, {{ scale: 1, y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {8.3 * k:.2f});',
             f'    tl.to("#{sid}-o{bol} i", {{ backgroundColor: "{SAGE}", duration: 0.5, ease: "power2.inOut" }}, {9.8 * k:.2f});',
             f'    tl.fromTo("#{sid}-ok", {{ x: -30, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.6, ease: "power3.out" }}, {9.8 * k:.2f});',
             f'    tl.fromTo("#{sid}-ring", {{ attr: {{ r: 2 }}, opacity: 1 }}, {{ attr: {{ r: 70 }}, opacity: 0, duration: 2.4, ease: "sine.out" }}, {11.0 * k:.2f});']
    for j, i in enumerate(by_dist):
        lines.append(f'    tl.to("#{sid}-o{i} i", {{ backgroundColor: "{SAGE}", duration: 0.5, ease: "power2.inOut" }}, {(11.1 + 0.2 * j) * k:.2f});')
    lines.append(f'    tl.to("#{sid}-ok", {{ opacity: 0, duration: 0.5, ease: "power2.inOut" }}, {11.6 * k:.2f});')
    lines.append(whip_out(f"#{sid}-cam", 1, dur - 0.2))
    return scene_file(sid, body, style, "\n".join(lines))


def offices_scene(sid, dur, o):
    """Every carrier who joins: offices light up across Europe along our lanes, nearest to the Brenner first."""
    data = json.load(open(os.path.join(HERE, "..", "..", "..", "site", "data", "europe-map.json")))
    lanes = json.load(open(os.path.join(HERE, "..", "..", "..", "zhol", "data", "lanes.json")))["lanes"]
    seen, cities = set(), []
    for l in lanes:
        for w in l["waypoints"]:
            key = (round(w[1], 1), round(w[2], 1))
            if key not in seen and -6 <= w[2] <= 26 and 36 <= w[1] <= 56:
                seen.add(key); cities.append(P(w[2], w[1]))
    bx, by = P(11.5056, 47.0024)
    cities.sort(key=lambda c: (c[0] - bx) ** 2 + (c[1] - by) ** 2)
    outside = {"DZ", "MA", "TN", "TR", "RU", "BY", "UA", "MD", "IS"}
    paths = "\n".join(f'        <path d="{c["d"]}" fill="{"#ece7dc" if c["id"] in outside else "#e9e3d6"}"/>' for c in data["countries"])
    lane_d = []
    for l in lanes:
        pts = [P(w[2], w[1]) for w in l["waypoints"]]
        lane_d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts))
    dots = "\n".join(f'        <circle class="of" cx="{x:.1f}" cy="{y:.1f}" r="5"/>' for x, y in cities)
    body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="{svg_frame()}" xmlns="http://www.w3.org/2000/svg">
        <rect x="-50" y="-50" width="1100" height="1000" fill="#dfe8e2"/>
        <g stroke="#fffaf0" stroke-width="1.6" stroke-linejoin="round">
{paths}
        </g>
        <g fill="none" stroke="rgba(179, 64, 44, .35)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
{chr(10).join(f'        <path class="ln" d="{x}"/>' for x in lane_d)}
        </g>
        <g fill="{SAGE}" stroke="#fffaf0" stroke-width="2">
{dots}
        </g>
        <circle id="{sid}-ring" cx="{bx:.1f}" cy="{by:.1f}" r="4" fill="none" stroke="{SAGE}" stroke-width="3"/>
      </svg>
    </div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    #{sid}-svg .of {{ transform-box: fill-box; transform-origin: center; }}"""
    script = f"""    tl.fromTo("#{sid}-svg .ln", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0.1);
    tl.fromTo("#{sid}-svg .of", {{ scale: 0.3, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.6, ease: "power2.out", stagger: {2.4 / max(1, len(cities)):.3f} }}, 0.2);
    tl.fromTo("#{sid}-ring", {{ attr: {{ r: 4 }}, opacity: 0.9 }}, {{ attr: {{ r: 420 }}, opacity: 0, duration: 3.2, ease: "sine.out" }}, 0.2);
    tl.fromTo("#{sid}-cam", {{ scale: 1.15, transformOrigin: "55% 55%" }}, {{ scale: 1.0, duration: {dur:.1f}, ease: "sine.inOut" }}, 0);
    tl.fromTo("#{sid}-cam", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, 0);
    tl.to("#{sid}-cam", {{ opacity: 0, duration: 0.5, ease: "power2.inOut" }}, {dur - 0.5:.2f});"""
    return scene_file(sid, body, style, script)


def words_scene(sid, dur, o):
    """«Here is what’s next.» built word by word, the last word in red (motion.md: per word, no translate)."""
    spans = "".join(f'<span class="w{" red" if i == len(o["words"]) - 1 else ""}">{w}</span>' for i, w in enumerate(o["words"]))
    body = f'    <div id="{sid}-line" class="clip" data-start="0" data-duration="{dur}"><p id="{sid}-p">{spans}</p></div>'
    style = f"""    #{sid}-line {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }}
    #{sid}-p {{ margin: 0; font-size: 150px; font-weight: 900; letter-spacing: -0.045em; color: {INK}; }}
    #{sid}-p .w {{ display: inline-block; margin: 0 0.12em; }}
    #{sid}-p .red {{ color: {RED}; }}"""
    script = f"""    tl.fromTo("#{sid}-p .w", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power2.out", stagger: 0.28 }}, 0.1);
    tl.to("#{sid}-line", {{ xPercent: -100, duration: 0.24, ease: "power3.in" }}, {dur - 0.24:.2f});"""
    return scene_file(sid, body, style, script)


def chat_scene(sid, dur, o):
    """By spring: one WhatsApp from zhol arrives on a phone (chat-message: scale 0.75, alpha 0.6 to 1, 0.12 s, from
    the sender's corner). The words are the site's own sample alert."""
    s_body, s_style, s_script = slam(sid, o["slam"], 1)
    body = f"""    <div id="{sid}-stage" class="clip" data-start="0" data-duration="{dur}">
      <div id="{sid}-copy"><p class="k">By spring</p><p class="h">One WhatsApp,<br>only when it matters.</p></div>
      <div id="{sid}-phone">
        <div id="{sid}-top"><b>zhol</b><span>alerts for your routes</span></div>
        <div id="{sid}-chat">
          <div id="{sid}-typing" class="typing"><i></i><i></i><i></i></div>
          <div id="{sid}-msg" class="msg"><p>Strike on Friday on your route to München.</p><p>2 of 3 loads can leave. For the third: the plan, and what it costs.</p><span>example · 07:42</span></div>
        </div>
      </div>
    </div>
{s_body}"""
    style = f"""    #{sid}-stage {{ position: absolute; inset: 0; }}
    #{sid}-copy {{ position: absolute; left: 150px; top: 330px; width: 760px; }}
    #{sid}-copy p {{ margin: 0; }}
    #{sid}-copy .k {{ display: inline-block; padding: 10px 24px; border-radius: 999px; background: {RED}; color: #fff; font-size: 34px; font-weight: 700; }}
    #{sid}-copy .h {{ margin-top: 26px; font-size: 76px; line-height: 1.05; font-weight: 900; letter-spacing: -0.035em; color: {INK}; }}
    #{sid}-phone {{ position: absolute; right: 230px; top: 70px; width: 560px; height: 800px; border-radius: 64px; background: #efe9dc; border: 14px solid {ESP}; overflow: hidden; }}
    #{sid}-top {{ display: flex; align-items: baseline; gap: 14px; padding: 46px 34px 22px; background: {SAGE}; color: #fff; }}
    #{sid}-top b {{ font-size: 40px; font-weight: 900; letter-spacing: -0.03em; }}
    #{sid}-top span {{ font-size: 22px; opacity: .85; }}
    #{sid}-chat {{ position: relative; padding: 40px 30px; }}
    #{sid}-chat .typing {{ display: inline-flex; gap: 8px; padding: 18px 22px; border-radius: 22px; background: #fffdf8; }}
    #{sid}-chat .typing i {{ width: 12px; height: 12px; border-radius: 50%; background: #b9ada0; }}
    #{sid}-chat .msg {{ position: absolute; left: 30px; top: 40px; width: 430px; padding: 22px 26px 16px; border-radius: 6px 26px 26px 26px; background: #fffdf8;
      box-shadow: 0 10px 24px -14px rgba(60, 40, 20, .4); transform-origin: left top; }}
    #{sid}-chat .msg p {{ margin: 0 0 10px; font-size: 29px; line-height: 1.32; color: {INK}; }}
    #{sid}-chat .msg p:first-child {{ font-weight: 700; color: {RED}; }}
    #{sid}-chat .msg span {{ display: block; text-align: right; font-size: 20px; color: {MUTED}; }}
{s_style}"""
    script = f"""{s_script}
    tl.fromTo("#{sid}-copy", {{ x: -60, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "expo.out" }}, 1.05);
    tl.fromTo("#{sid}-phone", {{ y: 80, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "expo.out" }}, 1.15);
    tl.fromTo("#{sid}-typing i", {{ y: 0 }}, {{ y: -8, duration: 0.25, ease: "power2.inOut", stagger: 0.1, yoyo: true, repeat: 3 }}, 1.6);
    tl.to("#{sid}-typing", {{ opacity: 0, duration: 0.1 }}, 2.7);
    tl.fromTo("#{sid}-msg", {{ scale: 0.75, opacity: 0.6 }}, {{ scale: 1, opacity: 1, duration: 0.12, ease: "power2.out" }}, 2.75);
    tl.set("#{sid}-msg", {{ visibility: "visible" }}, 2.75);
    tl.set("#{sid}-msg", {{ visibility: "hidden" }}, 0);
{whip_out(f"#{sid}-stage", 1, dur - 0.2)}"""
    return scene_file(sid, body, style, script)


def end_scene(sid, dur, o):
    """The last second and a half: the logo and the site on paper."""
    body = f"""    <div id="{sid}-glow"></div>
    <div id="{sid}-card" class="clip" data-start="0" data-duration="{dur}">
      <img id="{sid}-logo" src="assets/zhol-logo.png" alt="zhol">
      <p id="{sid}-url">zhol.live</p>
    </div>"""
    style = f"""    #{sid}-glow {{ position: absolute; left: 360px; top: -160px; width: 1200px; height: 1200px; border-radius: 50%;
      background: radial-gradient(circle closest-side, rgba(236, 190, 130, .45) 0%, rgba(236, 190, 130, 0) 100%); }}
    #{sid}-card {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 30px; }}
    #{sid}-logo {{ height: 190px; width: auto; }}
    #{sid}-url {{ margin: 0; font-size: 76px; font-weight: 700; letter-spacing: -0.03em; color: {INK}; }}"""
    script = f"""    tl.fromTo("#{sid}-glow", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: {dur:.1f}, ease: "sine.out" }}, 0.0);
    tl.fromTo("#{sid}-logo", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.0);
    tl.fromTo("#{sid}-url", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.25);"""
    return scene_file(sid, body, style, script)


def groups(text, a, b, size=6):
    """Calm captions: up to six words, broken at sentence ends, never two words alone, time shared by length."""
    words, out, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= size or re.search(r"[.:;?!,]$", w) and len(cur) >= 3:
            out.append(cur)
            cur = []
    if cur:
        if out and len(cur) <= 2:
            out[-1] += cur
        else:
            out.append(cur)
    total = sum(len(" ".join(g)) for g in out)
    t, res = a, []
    for g in out:
        d = (b - a) * len(" ".join(g)) / total
        res.append((t, t + d, " ".join(g)))
        t += d
    return res


def captions(sid):
    items, script, n = [], [], 0
    for a, b, text in CUES:
        for ga, gb, g in groups(text, a, b):
            items.append(f'    <div id="{sid}-g{n}" class="grp"><span>{g}</span></div>')
            script.append(f'    tl.fromTo("#{sid}-g{n}", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.22, ease: "power2.out" }}, {ga:.2f});')
            script.append(f'    tl.to("#{sid}-g{n}", {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, {gb - 0.12:.2f});')
            script.append(f'    tl.set("#{sid}-g{n}", {{ opacity: 0, visibility: "hidden" }}, {gb:.2f});')
            n += 1
    style = f"""    #root {{ background: transparent !important; }}
    .grp {{ position: absolute; left: 0; right: 0; bottom: 96px; text-align: center; opacity: 0; }}
    .grp span {{ display: inline-block; padding: 12px 28px 14px; border-radius: 18px; background: rgba(58, 43, 37, .9); box-shadow: 0 0 0 1.5px rgba(246, 243, 234, .16);
      color: {PAPER}; font-size: 46px; line-height: 1.25; font-weight: 700; letter-spacing: -0.01em; }}"""
    return scene_file(sid, "\n".join(items), style, "\n".join(script))


def srt():
    def stamp(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(CUES, 1))


def main():
    makers = {"still": still, "face": face, "map": map_scene, "grow": grow_scene, "site": site_scene, "words": words_scene,
              "chat": chat_scene, "end": end_scene, "quote": quote_scene, "sizes": sizes_scene, "brenner": brenner_scene,
              "offices": offices_scene}
    comp = os.path.join(HERE, "compositions")
    for f in os.listdir(comp):   # scenes of the earlier cut that this one no longer mounts
        if f.endswith(".html") and f[:-5] not in {s[0] for s in SCENES} | {"subs"}:
            os.replace(os.path.join(comp, f), os.path.join(HERE, ".hyperframes", "old-" + f)) if os.path.isdir(os.path.join(HERE, ".hyperframes")) else None
    hosts = []
    for k, (sid, start, dur, kind, o) in enumerate(SCENES):
        html = makers[kind](sid, dur, o, k) if kind == "still" else makers[kind](sid, dur, o)
        open(os.path.join(comp, sid + ".html"), "w").write(html)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" '
                     f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    open(os.path.join(comp, "subs.html"), "w").write(captions("subs"))
    hosts.append(f'      <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" '
                 f'data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index: 40"></div>')
    open(os.path.join(HERE, "..", "zhol-video.srt"), "w").write(srt())
    index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    {GSAP}
    <style>
      /* zhol: paper, brick red, espresso, sage, Inter (DESIGN.md) */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {PAPER}; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(index)
    print("scenes", len(SCENES), "cues", len(CUES), "words", sum(len(c[2].split()) for c in CUES))


if __name__ == "__main__":
    main()
