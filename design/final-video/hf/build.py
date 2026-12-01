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


def deck_grain(sid, opacity, blend="normal"):
    """the paper grain of the Workshop 3 and final decks (assets/grain-deck.webp) over a whole scene"""
    return (f'    <img id="{sid}-paper" class="paper" src="assets/grain-deck.webp" alt="">',
            f"    #{sid}-paper {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: {opacity}; mix-blend-mode: {blend}; pointer-events: none; z-index: 25; }}")

# id, start, duration, kind, options
SCENES = [
    # the owner's own intro, filmed on 1 Dec 2026 (owner: «я сейчас тебе скину… начало, и тебе надо будет это начало
    # внести… вот такой вот будет introduction»)
    ("open", 0, 9.2, "face", {"clip": "face-open", "card": "Alikhan, on camera: the intro", "name": True}),
    # Sicily out again (owner, 1 Dec 2026: «Сицилия… ни рыба, ни мясо, ладно, тогда убери»); Europe longer, with a
    # Zholdas for each big country (owner: «смоделируй туда жолдасов… под each nationality… в Германии… прецель…
    # пиво, во Франции… багет, в Англии… English breakfast… очень плавно, классно анимировать»)
    ("sizes", 9.2, 11.4, "sizes", {"crowd": True}),
    # the scenes follow the owner's recorded voice (assets/vo.m4a from 9.2 s; owner, 1 Dec 2026: «Вот аудиофайл. Если
    # где-то не сходится, чуть адаптируй таймлайны»): each phrase sits on the pauses found in the recording
    ("site", 20.6, 30.0, "live", {"shots": [
        ("home", 0.0, 2.3, "zhol.live · working today"),
        ("radar", 2.3, 6.4, "What the radar reads"),
        ("list", 8.7, 6.1, "Every ban, closure and strike, with its odds"),
        ("route", 14.8, 1.6, "Your route only"),
        ("plan", 16.4, 5.0, "What it costs, and the best plan"),
        ("risk", 21.4, 4.1, "A risk report for your lanes"),
        ("report", 25.5, 4.5, "Zholdas, our assistant")]}),
    # the network on the real road, not a bar (owner, 1 Dec 2026: «прогресс-бар… слишком… plain… поинтереснее, более
    # специфичнее»): Verona to Munich over the Brenner, from Natural Earth
    ("net", 50.6, 4.2, "brenner", {"fast": True, "chip": "Next · the network"}),
    # owner, 1 Dec 2026: «in the future… it's possible to expand… to all the world… make some illustrations about it»
    ("world", 54.8, 4.8, "world", {"slow": True}),
    ("close", 59.6, 9.3, "face", {"clip": "face-close", "card": "Alikhan, on camera: the close", "team": True}),
    # the end card with the deck's paper grain and a short sting (owner, 1 Dec 2026: «в конце… заставка… текстуру… которую
    # мы делали… на первых деках»)
    ("end", 68.9, 2.2, "end", {}),
]
TOTAL = 71.1

# the spoken lines with their planned time; the intro is the owner's own words, timed from his recording.
# who says it how: "rec" already recorded, "voice" a voice-over, "cam" on camera (the prompter, prompter.py, shows it)
CUES = [
    (0.05, 3.1, "This video is mainly going to be | about the website"),
    (3.2, 6.3, "that I’ve spent countless hours to build,"),
    (6.4, 9.0, "and it’s kind of working, so here we go."),
    (9.39, 11.85, "=Europe is as big as the US or China,"),
    (12.05, 13.85, "=but each of them has one government,"),
    (13.9, 16.05, "=but Europe has dozens, big and small,"),
    (16.38, 17.5, "=each with its own rules,"),
    (17.5, 18.93, "=strikes and protests."),
    (20.77, 21.8, "=So, to solve this,"),
    (21.97, 22.9, "=we built zhol."),
    (22.9, 24.6, "=It reads the news in four languages"),
    (24.6, 25.9, "=every 30 minutes,"),
    (26.22, 28.32, "=and operators’ pages and strike calendars."),
    (29.57, 31.9, "=It shows every ban, closure and strike"),
    (31.9, 33.9, "=ahead, with its odds and chances."),
    (35.57, 36.9, "=You might pick your route,"),
    (36.9, 38.3, "=and see what each event costs"),
    (38.3, 39.29, "=and how to avoid it."),
    (42.22, 44.6, "=And your lanes get their own risk report,"),
    (44.6, 45.88, "=so it’s very specific."),
    (46.14, 48.1, "=Drivers might tell Zholdas, our assistant,"),
    (48.1, 50.07, "=what they actually see at their place."),
    (50.89, 52.34, "=And next comes the network:"),
    (52.57, 53.75, "=offices warning each other."),
    (55.42, 57.2, "=We plan to begin in Europe first,"),
    (57.2, 58.65, "=later, the whole world."),
    (59.7, 63.1, "And at the end of the day, | I feel like it boils down | to one question:"),
    (63.5, 66.2, "if your team actually thinks | they’re gonna make a difference."),
    (66.5, 68.4, "I think, yeah, we could."),
]
WHO = ["rec"] * 29          # everything is recorded now: the intro, the voice-over and the close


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
    return f'    tl.fromTo("{sel}", {{ y: 18, opacity: 0, filter: "blur(4px)" }}, {{ y: 0, opacity: 1, filter: "blur(0px)", duration: 0.9, ease: "power2.out" }}, {at});'


def whip_out(sel, d=1, at=0.0):
    return f'    tl.to("{sel}", {{ y: -10, opacity: 0, filter: "blur(4px)", duration: 0.7, ease: "power2.inOut" }}, {max(0, at - 0.55):.2f});'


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
    #{sid}-lt {{ position: absolute; left: 96px; bottom: 210px; z-index: 10; padding: 18px 26px 20px; border-radius: 22px; background: rgba(246, 243, 234, .94);
      box-shadow: 0 24px 50px -24px rgba(20, 12, 8, .55); }}
    #{sid}-lt-k {{ margin: 0; display: inline-block; padding: 6px 14px; border-radius: 8px; background: {RED}; color: #fff; font-size: 26px; font-weight: 700; }}
    #{sid}-lt-n {{ margin: 8px 0 0; font-size: 60px; font-weight: 900; letter-spacing: -0.03em; color: {INK}; }}
    #{sid}-lt-line {{ display: block; width: 260px; height: 6px; margin-top: 6px; border-radius: 3px; background: {SAGE}; transform-origin: left center; }}"""
        script += f"""
    tl.fromTo("#{sid}-cam", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, 0);
    tl.fromTo("#{sid}-lt", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.8, ease: "power3.out" }}, 0.8);
    tl.fromTo("#{sid}-lt-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power2.inOut" }}, 1.2);
    tl.to("#{sid}-lt", {{ y: -12, opacity: 0, duration: 0.6, ease: "power2.inOut" }}, 5.6);
    tl.to("#{sid}-cam", {{ opacity: 0, duration: 0.5, ease: "power2.inOut" }}, {dur - 0.5:.2f});"""
    if o.get("name"):
        body += f"""
    <div id="{sid}-lt"><p id="{sid}-lt-k">zhol · Bocconi University, Milan</p><p id="{sid}-lt-n">Alikhan</p><i id="{sid}-lt-line"></i></div>"""
        style += f"""
    #{sid}-lt {{ position: absolute; left: 96px; bottom: 210px; z-index: 10; padding: 18px 26px 20px; border-radius: 22px; background: rgba(246, 243, 234, .94);
      box-shadow: 0 24px 50px -24px rgba(20, 12, 8, .55); }}
    #{sid}-lt-k {{ margin: 0; display: inline-block; padding: 6px 14px; border-radius: 8px; background: {RED}; color: #fff; font-size: 26px; font-weight: 700; }}
    #{sid}-lt-n {{ margin: 8px 0 0; font-size: 64px; font-weight: 900; letter-spacing: -0.03em; color: {INK}; }}
    #{sid}-lt-line {{ display: block; width: 220px; height: 6px; margin-top: 6px; border-radius: 3px; background: {SAGE}; transform-origin: left center; }}"""
        script += f"""
    tl.fromTo("#{sid}-lt", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.7, ease: "power3.out" }}, 0.6);
    tl.fromTo("#{sid}-lt-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.8, ease: "power2.inOut" }}, 1.0);
    tl.to("#{sid}-lt", {{ y: -12, opacity: 0, duration: 0.6, ease: "power2.inOut" }}, 4.6);
    tl.to("#{sid}-cam", {{ opacity: 0, duration: 0.5, ease: "power2.inOut" }}, {dur - 0.5:.2f});"""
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
    <img id="{sid}-paper" class="paper" src="assets/grain-deck.webp" alt="">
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
    #{sid}-paper {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .6; }}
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


def live_scene(sid, dur, o):
    """zhol.live alive: each screen is the still page (assets/live/<id>-base.jpg) with its elements coming in one by one
    as windows into the page captured with them (<id>-full.jpg, <id>-parts.jpg; design/final-video/capture_live.js), the
    percentages and the euros counted up, the bars filled, the driver's report typed. Then the network to come, drawn.
    Owner, 1 Dec 2026: «всё ещё не хватает динамики на сайте… чтобы… элементы там постепенно появлялись, то хотя бы…
    процентажи»; «написать на базе чего это всё… что он сканирует, что есть помощник, что… планируется network»."""
    live = json.load(open(os.path.join(HERE, "assets", "live", "live.json")))
    shots, body, style, script = o["shots"], [], [], []

    def win(shot, src, e, k):
        x, y, w, h = e["box"]
        return (f'<div id="{sid}-{shot}-e{k}" class="w" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
                f'background-image:url(assets/live/{shot}-{src}.jpg);background-position:-{x}px -{y}px"></div>')

    def fmt(n, like):
        v = f"{n:,.0f}" if "," in like else f"{n:.0f}"
        return v

    views, chips = [], []
    for shot, a, d, label in shots:
        chips.append(f'    <p id="{sid}-chip-{shot}" class="clip schip" data-start="{a}" data-duration="{d:.1f}">{label}</p>')
        script.append(f'    tl.fromTo("#{sid}-chip-{shot}", {{ x: -30, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {a + 0.15:.2f});')
        if shot == "network":
            continue
        L = live[shot]
        inner = [f'<img class="base" src="assets/live/{shot}-base.jpg" alt="">']
        if L.get("backdrop"):
            inner.append(f'<div id="{sid}-{shot}-dim" class="dim" style="background:{L["backdrop"]}"></div>')
        lv0 = [e for e in L["els"] if e["level"] == 0]
        lv1 = [e for e in L["els"] if e["level"] == 1]
        for k, e in enumerate(lv0):
            inner.append(win(shot, "full", e, k))
        for k, e in enumerate(lv1):
            inner.append(win(shot, "parts", e, 100 + k))
        for k, c in enumerate(L["counts"]):
            x, y, w, h = c["box"]
            al = "right" if c["align"] == "right" else "left"
            pos = f"left:{x - 60}px;width:{w + 60}px" if al == "right" else f"left:{x}px;width:{w + 80}px"
            inner.append(f'<span id="{sid}-{shot}-n{k}" class="num" style="{pos};top:{y}px;height:{h}px;line-height:{h}px;text-align:{al};'
                         f'font-size:{c["size"]}px;font-weight:{c["weight"]};color:{c["color"]};letter-spacing:{c["ls"] if c["ls"] != "normal" else "0"}">'
                         f'{c["text"]}</span>')
        for k, b in enumerate(L["bars"]):
            x, y, w, h = b["box"]
            inner.append(f'<i id="{sid}-{shot}-b{k}" class="bar" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{b["color"]};border-radius:{b["radius"]}"></i>')
        for k, (x, y, w, h) in enumerate(L["marks"]):
            inner.append(f'<i id="{sid}-{shot}-m{k}" class="mark" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></i>')
        if L.get("type"):
            t = L["type"]; x, y, w, h = t["box"]
            inner.append(f'<p id="{sid}-{shot}-t" class="typed" style="left:{x}px;top:{y}px;width:{w - 60}px;font-size:{t["size"]}px;'
                         f'font-weight:{t["weight"]};color:{t["color"]};line-height:{t["lh"]}"><span id="{sid}-{shot}-tt"></span><b class="caret"></b></p>')
        views.append(f'        <div id="{sid}-{shot}" class="clip shot" data-start="{a}" data-duration="{d + 1.0:.1f}">' + "".join(inner) + '</div>')

        # the motion of this screen
        if a > 0:   # like scrolling on: the next screen pushes the last one up under the site's own header, nothing doubled
            script.append(f'    tl.fromTo("#{sid}-{shot}", {{ y: 913 }}, {{ y: 0, duration: 0.95, ease: "power3.inOut" }}, {a:.2f});')
            script.append(f'    tl.to("#{sid}-{prev}", {{ y: -913, duration: 0.95, ease: "power3.inOut" }}, {a:.2f});')
            if live[prev].get("backdrop"):
                script.append(f'    tl.to("#{sid}-hdr-dim", {{ opacity: 0, duration: 0.6, ease: "power2.inOut" }}, {a:.2f});')
        prev = shot
        t0 = a + (0.6 if a > 0 else 0.5)
        if L.get("backdrop"):
            script.append(f'    tl.fromTo("#{sid}-{shot}-dim, #{sid}-hdr-dim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power2.out" }}, {t0:.2f});')
            t0 += 0.15
        step = min(0.14, max(0.06, (d * 0.45) / max(1, len(lv0))))
        for k, e in enumerate(lv0):
            at = t0 + k * step
            if e["anim"] == "pop":
                script.append(f'    tl.fromTo("#{sid}-{shot}-e{k}", {{ opacity: 0, scale: 0.95 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power2.out" }}, {at:.2f});')
            elif e["anim"] == "dialog":
                script.append(f'    tl.fromTo("#{sid}-{shot}-e{k}", {{ opacity: 0, y: 40, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.8, ease: "power3.out" }}, {at:.2f});')
            else:
                script.append(f'    tl.fromTo("#{sid}-{shot}-e{k}", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.9, ease: "power2.out" }}, {at:.2f});')
        t1 = t0 + len(lv0) * step + 0.25
        for k, e in enumerate(lv1):
            script.append(f'    tl.fromTo("#{sid}-{shot}-e{100 + k}", {{ opacity: 0, y: 14, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out" }}, {t1 + k * 0.3:.2f});')
        def start_of(box):
            """when the element that holds this box comes in (+ a beat), so a number never shows before its card"""
            cx, cy = box[0] + box[2] / 2, box[1] + box[3] / 2
            late = 0.5 if L.get("backdrop") else 0.0      # in a dialog the number waits until the card is in
            for j, e in enumerate(lv0):
                x, y, w, h = e["box"]
                if x <= cx <= x + w and y <= cy <= y + h:
                    return t0 + j * step + 0.3 + late
            return t0 + 0.3 + late
        tc = t0 + 0.3
        for k, c in enumerate(L["counts"]):
            m = re.match(r"^(\D*)([\d,\.]+)(\D*)$", c["text"])
            if not m:
                continue
            pre, num, suf = m.groups()
            target = float(num.replace(",", ""))
            comma = "true" if "," in num else "false"
            script.append(f'    (() => {{ const o = {{ v: 0 }}, n = document.querySelector("#{sid}-{shot}-n{k}"); '
                          f'tl.fromTo(o, {{ v: 0 }}, {{ v: {target}, duration: 1.7, ease: "power2.out", onUpdate: () => {{ const r = Math.round(o.v); '
                          f'n.textContent = "{pre}" + ({comma} ? r.toLocaleString("en-US") : String(r)) + "{suf}"; }} }}, {start_of(c["box"]):.2f}); }})();')
            script.append(f'    tl.fromTo("#{sid}-{shot}-n{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, {start_of(c["box"]) - 0.1:.2f});')
        for k, b in enumerate(L["bars"]):
            script.append(f'    tl.fromTo("#{sid}-{shot}-b{k}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.7, ease: "power2.out", transformOrigin: "0% 50%" }}, {start_of(b["box"]):.2f});')
        for k, _ in enumerate(L["marks"]):
            script.append(f'    tl.fromTo("#{sid}-{shot}-m{k}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.6, ease: "power2.inOut", transformOrigin: "0% 50%" }}, {a + 1.9 + 0.5 * k:.2f});')
        if L.get("type"):
            txt = L["type"]["text"].replace('"', '\\"')
            script.append(f'    (() => {{ const o = {{ v: 0 }}, n = document.querySelector("#{sid}-{shot}-tt"), s = "{txt}"; '
                          f'tl.fromTo(o, {{ v: 0 }}, {{ v: s.length, duration: 2.2, ease: "none", onUpdate: () => {{ n.textContent = s.slice(0, Math.round(o.v)); }} }}, {a + 1.1:.2f}); }})();')

    # what the radar reads, as it is said (radar shot)
    ra = next(a for sh, a, d, _ in shots if sh == "radar")
    rows = [("News and trade press in 4 languages", "every 30 minutes"), ("Operators’ own pages", "every hour"),
            ("Official strike, ban and dosing calendars", "twice a day"), ("Weather at the Alpine passes and the Messina ferries", "twice a day")]
    rhtml = "".join(f'<li id="{sid}-src{k}"><i></i><div><span>{t}</span><b>{f}</b></div></li>' for k, (t, f) in enumerate(rows))
    body.append(f'    <div id="{sid}-reads" class="clip" data-start="{ra}" data-duration="{next(d for sh, a, d, _ in shots if sh == "radar"):.1f}"><p>What the radar reads</p><ul>{rhtml}</ul></div>')
    script.append(f'    tl.fromTo("#{sid}-reads", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power3.out" }}, {ra + 0.3:.2f});')
    for k, at in enumerate([0.6, 3.3, 4.4, 5.0]):
        script.append(f'    tl.fromTo("#{sid}-src{k}", {{ opacity: 0, x: 24 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, {ra + at:.2f});')
    script.append(f'    tl.fromTo("#{sid}-reads li i", {{ scale: 1 }}, {{ scale: 1.3, duration: 0.8, ease: "sine.inOut", repeat: 5, yoyo: true }}, {ra + 1.6:.2f});')

    na = dur
    blobs = "\n".join(f'      <div id="{sid}-b{i}" class="blob"></div>' for i in range(4))
    html = f"""    <div id="{sid}-bg">
{blobs}
    </div>
    <div id="{sid}-grain"></div>
    <img id="{sid}-paper" class="paper" src="assets/grain-deck.webp" alt="">
    <div id="{sid}-in"></div>
    <div id="{sid}-win">
      <div id="{sid}-bar" data-layout-ignore><i></i><i></i><i></i><p>zhol.live</p></div>
      <div id="{sid}-view">
{chr(10).join(views)}
        <div id="{sid}-hdr" class="hdr"><i id="{sid}-hdr-dim" style="background:{next((live[sh].get("backdrop") for sh, *_ in shots if sh in live and live[sh].get("backdrop")), "rgba(30,22,18,.46)")}"></i></div>
      </div>
    </div>
{chr(10).join(body)}
{chr(10).join(chips)}"""
    css = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: #f2eadb; overflow: hidden; }}
    .blob {{ position: absolute; width: 1250px; height: 1250px; border-radius: 50%; background: radial-gradient(circle closest-side, currentColor 0%, transparent 100%); }}
    #{sid}-b0 {{ left: -420px; top: -520px; }}
    #{sid}-b1 {{ right: -460px; bottom: -560px; }}
    #{sid}-b2 {{ right: -380px; top: -600px; }}
    #{sid}-b3 {{ left: -480px; bottom: -600px; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .16; mix-blend-mode: multiply; }}
    #{sid}-paper {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .6; }}
    #{sid}-in {{ position: absolute; inset: 0; background: {NIGHT}; }}
    #{sid}-win {{ position: absolute; left: 230px; top: 74px; width: 1460px; scale: 0.94; transform-origin: 50% 0%; border-radius: 22px; overflow: hidden;
      background: #fbf9f3; border: 2px solid rgba(226, 219, 204, .9); box-shadow: 0 60px 120px -40px rgba(60, 35, 15, .45), 0 0 0 1px rgba(255, 255, 255, .5); }}
    #{sid}-bar {{ height: 52px; display: flex; align-items: center; gap: 10px; padding: 0 22px; background: #f1ece1; border-bottom: 2px solid #e2dbcc; }}
    #{sid}-bar i {{ width: 14px; height: 14px; border-radius: 50%; background: #d8cfbe; }}
    #{sid}-bar p {{ margin: 0 auto; transform: translateX(-34px); padding: 5px 30px; border-radius: 999px; background: #fbf9f3; font-size: 20px; font-weight: 700; color: #6b5f55; }}
    #{sid}-view {{ position: relative; width: 1460px; height: 913px; overflow: hidden; }}
    #{sid}-view .shot {{ position: absolute; left: 0; top: 0; width: 1460px; height: 913px; overflow: hidden; background: #f6f3ea; clip-path: inset(65px 0 0 0); }}
    #{sid}-view .base {{ position: absolute; left: 0; top: 0; width: 1460px; height: 913px; }}
    #{sid}-view .dim {{ position: absolute; inset: 0; }}
    #{sid}-view .hdr {{ position: absolute; left: 0; top: 0; width: 1460px; height: 65px; z-index: 3; background: url(assets/live/radar-base.jpg) 0 0 / 1460px 913px no-repeat; }}
    #{sid}-view .hdr i {{ position: absolute; inset: 0; opacity: 0; }}
    #{sid}-view .w {{ position: absolute; background-size: 1460px 913px; background-repeat: no-repeat; }}
    #{sid}-view .num {{ position: absolute; white-space: nowrap; font-family: Inter, sans-serif; font-variant-numeric: tabular-nums; }}
    #{sid}-view .bar {{ position: absolute; display: block; }}
    #{sid}-view .mark {{ position: absolute; display: block; background: rgba(246, 196, 84, .42); mix-blend-mode: multiply; border-radius: 4px; }}
    #{sid}-view .typed {{ position: absolute; margin: 0; font-family: Inter, sans-serif; }}
    #{sid}-view .caret {{ display: inline-block; width: 2px; height: 1.1em; margin-left: 1px; vertical-align: -0.15em; background: {INK}; }}
    .schip {{ position: absolute; left: 140px; top: 46px; z-index: 20; margin: 0; padding: 12px 26px; border-radius: 999px; background: {RED};
      color: #fff; font-size: 32px; font-weight: 700; letter-spacing: -0.01em; box-shadow: 0 14px 30px -16px rgba(60, 20, 10, .5); }}
    #{sid}-reads {{ position: absolute; left: 1310px; top: 300px; width: 560px; z-index: 15; padding: 26px 30px 22px; border-radius: 26px; background: rgba(251, 249, 243, .97);
      box-shadow: 0 40px 80px -30px rgba(40, 25, 15, .5); }}
    #{sid}-reads p {{ margin: 0 0 12px; font-size: 26px; font-weight: 800; color: {RED}; letter-spacing: -0.01em; }}
    #{sid}-reads ul {{ list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 12px; }}
    #{sid}-reads li {{ display: grid; grid-template-columns: 14px minmax(0, 1fr); gap: 16px; align-items: start; }}
    #{sid}-reads li i {{ width: 14px; height: 14px; margin-top: 10px; border-radius: 50%; background: {SAGE}; }}
    #{sid}-reads li div {{ display: flex; flex-direction: column; gap: 2px; }}
    #{sid}-reads li span {{ font-size: 25px; line-height: 1.25; font-weight: 650; color: {INK}; text-wrap: balance; }}
    #{sid}-reads li b {{ font-size: 21px; line-height: 1.2; font-weight: 700; color: {SAGE}; }}
    #{sid}-net {{ position: absolute; inset: 0; }}
    #{sid}-net-h {{ position: absolute; left: 0; right: 0; top: 230px; margin: 0; text-align: center; font-size: 46px; font-weight: 800; letter-spacing: -0.025em; color: {INK}; }}
    #{sid}-road {{ position: absolute; left: 200px; right: 200px; top: 600px; height: 10px; border-radius: 5px; background: #d8cfbe; overflow: hidden; }}
    #{sid}-road-fill {{ position: absolute; inset: 0; background: {SAGE}; }}
    #{sid}-net .node {{ position: absolute; top: 640px; width: 184px; padding: 16px 0 14px; border-radius: 20px; background: #fbf9f3; text-align: center;
      box-shadow: 0 20px 40px -24px rgba(40, 25, 15, .5); display: flex; flex-direction: column; align-items: center; gap: 4px; }}
    #{sid}-net .node i {{ width: 16px; height: 16px; border-radius: 50%; background: #d8cfbe; }}
    #{sid}-net .node b {{ font-size: 28px; font-weight: 800; color: {INK}; }}
    #{sid}-net .node span {{ font-size: 20px; font-weight: 600; color: {MUTED}; }}
    #{sid}-pass {{ position: absolute; top: 592px; width: 26px; height: 26px; border-radius: 50%; background: {RED}; box-shadow: 0 0 0 8px rgba(179, 64, 44, .2); }}
    #{sid}-msg {{ position: absolute; top: 470px; width: 460px; white-space: nowrap; margin: 0; padding: 14px 22px; border-radius: 22px 22px 22px 6px; background: {RED}; color: #fff;
      font-size: 30px; font-weight: 700; text-align: center; box-shadow: 0 20px 40px -22px rgba(80, 20, 10, .6); }}
    #{sid}-ok {{ position: absolute; top: 820px; width: 420px; margin: 0; text-align: center; font-size: 28px; font-weight: 800; color: {SAGE}; }}"""
    at = {sh: a for sh, a, d, _ in shots}
    phases = [(0, ["#ecc68c", "#e9a083", "#f3d4b3", "#c8d9bc"]), (at["list"], ["#a9caa7", "#b5d0d9", "#e8d2a2", "#cfe1c5"]),
              (at["plan"], ["#e48b6e", "#f0c38a", "#f1b79d", "#f2d9bc"]), (at["risk"], ["#9ec8a1", "#c4e0bf", "#ead5a3", "#bfd8dc"]),
              (at["report"], ["#b2cdda", "#bcd5b7", "#ebd2a3", "#f0c5ad"])]
    pre = [f'    tl.set("#{sid}-b{i}", {{ color: "{c}" }}, 0);' for i, c in enumerate(phases[0][1])]
    for t, cols in phases[1:]:
        pre += [f'    tl.to("#{sid}-b{i}", {{ color: "{c}", duration: 1.4, ease: "sine.inOut" }}, {t - 0.5:.1f});' for i, c in enumerate(cols)]
    drift = [(220, 140), (-260, -120), (-200, 180), (240, -160)]
    pre += [f'    tl.fromTo("#{sid}-b{i}", {{ x: 0, y: 0, scale: 1 }}, {{ x: {dx}, y: {dy}, scale: {1.12 if i % 2 else 0.92}, duration: {dur:.1f}, ease: "sine.inOut" }}, 0);' for i, (dx, dy) in enumerate(drift)]
    pre.append(f'    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.8, ease: "power2.inOut" }}, 0);')
    pre.append(f'    tl.fromTo("#{sid}-win", {{ opacity: 0, y: 160, rotationX: 16, scale: 0.88, transformPerspective: 1900, transformOrigin: "50% 100%" }}, '
               f'{{ opacity: 1, y: 0, rotationX: 0, scale: 1, duration: 1.5, ease: "power3.out" }}, 0.1);')
    pre.append(f'    tl.fromTo("#{sid}-view", {{ scale: 1 }}, {{ scale: 1.04, duration: {na - 0.2:.1f}, ease: "sine.inOut", transformOrigin: "45% 35%" }}, 0.2);')
    post = [f'    tl.to("#{sid}-win", {{ opacity: 0, y: -70, rotationX: -12, scale: 0.9, transformPerspective: 1900, transformOrigin: "50% 0%", duration: 1.1, ease: "power2.in" }}, {dur - 1.15:.2f});',
            f'    tl.to("#{sid} .schip", {{ opacity: 0, x: -20, duration: 0.6, ease: "power2.in" }}, {dur - 0.9:.2f});',
            f'    tl.to("#{sid}-bg, #{sid}-grain, #{sid}-paper", {{ opacity: 0, duration: 0.7, ease: "power2.inOut" }}, {dur - 0.7:.2f});']
    return scene_file(sid, html, css, "\n".join(pre + script + post))


def sicily_scene(sid, dur, o):
    """Sicily on the night map: Italy from Natural Earth (assets/sicily.json, build_sicily.py), Sicily lights up and the
    camera comes close (owner, 1 Dec 2026: «можно всё-таки добавить Сицилию»; the story is his own: «When I was in
    Sicily, there was no water»)."""
    m = json.load(open(os.path.join(HERE, "assets", "sicily.json")))
    cx, cy = m["sicily_c"]
    near = "\n".join(f'        <path class="nb" d="{c["d"]}"/>' for c in m["near"])
    body = f"""    <div id="{sid}-bg"></div>
    <div id="{sid}-grid"></div>
    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
        <g stroke="{NIGHT}" stroke-width="1.2" stroke-linejoin="round">
{near}
        <path id="{sid}-it" d="{m["italy"]}"/>
        <path id="{sid}-si" d="{m["sicily"]}"/>
        </g>
        <circle id="{sid}-ring" cx="{cx}" cy="{cy}" r="120" fill="none" stroke="#f08f6d" stroke-width="3"/>
      </svg>
      <p id="{sid}-lab" style="left:{cx + 150}px;top:{cy - 44}px">Sicily</p>
    </div>
    <div id="{sid}-grain"></div>
    <div id="{sid}-in"></div>"""
    style = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 46%, {NIGHT2} 0%, {NIGHT} 72%, #1b1410 100%); }}
    #{sid}-grid {{ position: absolute; inset: -96px; background-image: linear-gradient(rgba(246, 243, 234, .05) 1.5px, transparent 1.5px),
      linear-gradient(90deg, rgba(246, 243, 234, .05) 1.5px, transparent 1.5px); background-size: 96px 96px; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .22; mix-blend-mode: soft-light; }}
    #{sid}-in {{ position: absolute; inset: 0; background: {PAPER}; }}
    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    #{sid}-svg .nb {{ fill: #4a3c33; }}
    #{sid}-it {{ fill: #cbbda6; }}
    #{sid}-si {{ fill: #cbbda6; }}
    #{sid}-lab {{ position: absolute; margin: 0; font-size: 64px; font-weight: 900; letter-spacing: -0.03em; color: {PAPER}; }}"""
    script = f"""    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.7, ease: "power2.inOut" }}, 0);
    tl.fromTo("#{sid}-svg .nb, #{sid}-it, #{sid}-si", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.8, ease: "power2.out" }}, 0.2);
    tl.fromTo("#{sid}-si", {{ fill: "#cbbda6" }}, {{ fill: "#e0785a", duration: 0.8, ease: "power2.inOut" }}, 1.4);
    tl.fromTo("#{sid}-ring", {{ opacity: 0, scale: 0.6, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power3.out" }}, 1.6);
    tl.to("#{sid}-ring", {{ opacity: 0.35, duration: 0.9, ease: "sine.inOut", repeat: 3, yoyo: true }}, 2.5);
    tl.fromTo("#{sid}-lab", {{ opacity: 0, x: -16 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, 1.9);
    tl.fromTo("#{sid}-cam", {{ scale: 1, x: 0, y: 0 }}, {{ scale: 1.75, x: {960 - cx}, y: {560 - cy}, duration: {dur - 1.2:.1f}, ease: "sine.inOut", transformOrigin: "{cx}px {cy}px" }}, 0.8);
    tl.to("#{sid}-cam, #{sid}-grid", {{ opacity: 0, duration: 0.5, ease: "power2.in" }}, {dur - 0.5:.2f});"""
    return scene_file(sid, body, style, script)


def world_scene(sid, dur, o):
    """Europe first, then the whole world (owner, 1 Dec 2026: «in the future… it's possible to expand… to all the
    world… make some illustrations about it»). The world from Natural Earth (assets/world.json, build_world.py), on the
    night table of the size comparison: Europe lights up in brick red, then the lanes reach out and the other
    continents warm up one after another."""
    w = json.load(open(os.path.join(HERE, "assets", "world.json")))
    paths = "\n".join(f'        <path class="c {c["region"]}" d="{c["d"]}"' + (f' clip-path="url(#{sid}-eumask)"' if c.get("clip") else "") + '/>' for c in w["countries"])
    arcs = "\n".join(f'        <path class="arc" id="{sid}-a{k}" d="{d}"/>' for k, d in enumerate(w["arcs"]))
    body = f"""    <div id="{sid}-bg"></div>
    <div id="{sid}-grid"></div>
    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
        <defs><clipPath id="{sid}-eumask"><path d="{w["mask"]}"/></clipPath></defs>
        <g stroke="{NIGHT}" stroke-width="0.8" stroke-linejoin="round">
{paths}
        </g>
        <g fill="none" stroke="#f08f6d" stroke-width="3" stroke-linecap="round">
{arcs}
        </g>
      </svg>
      <p id="{sid}-k"><span id="{sid}-k1">Europe first</span><span id="{sid}-k2"> · then the whole world</span></p>
    </div>
    <div id="{sid}-grain"></div>
    <img id="{sid}-paper" class="paper" src="assets/grain-deck.webp" alt="">
    <div id="{sid}-in"></div>"""
    style = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 46%, {NIGHT2} 0%, {NIGHT} 72%, #1b1410 100%); }}
    #{sid}-grid {{ position: absolute; inset: -96px; background-image: linear-gradient(rgba(246, 243, 234, .05) 1.5px, transparent 1.5px),
      linear-gradient(90deg, rgba(246, 243, 234, .05) 1.5px, transparent 1.5px); background-size: 96px 96px; }}
    #{sid}-paper {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .55; mix-blend-mode: soft-light; pointer-events: none; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .22; mix-blend-mode: soft-light; }}
    #{sid}-in {{ position: absolute; inset: 0; background: #f2eadb; }}
    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-svg {{ position: absolute; left: 0; top: 0; }}
    #{sid}-svg .c {{ fill: #5a4a40; }}
    #{sid}-k {{ position: absolute; left: 0; right: 0; bottom: 210px; margin: 0; text-align: center; font-size: 54px; font-weight: 900; letter-spacing: -0.03em; color: {PAPER}; }}
    #{sid}-k1 {{ color: #f08f6d; }}"""
    regions = ["am", "as", "af", "oc"]
    tones = {"am": "#c9b48f", "as": "#d9c39a", "af": "#cdb085", "oc": "#c2ad8a"}
    tE, tA, tR = (1.4, 2.4, 2.6) if o.get("slow") else (0.2, 0.9, 1.3)
    script = [f'    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.6, ease: "power2.inOut" }}, 0);',
              f'    tl.fromTo("#{sid}-svg .c.eu", {{ fill: "#5a4a40" }}, {{ fill: "#e0785a", duration: 0.7, ease: "power2.out" }}, {tE});',
              f'    tl.fromTo("#{sid}-k1", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, {tE + 0.1:.2f});']
    for k in range(len(w["arcs"])):
        script.append(f'    (() => {{ const p = document.querySelector("#{sid}-a{k}"); const L = p.getTotalLength(); '
                      f'tl.fromTo(p, {{ strokeDasharray: L, strokeDashoffset: L }}, {{ strokeDashoffset: 0, duration: 1.0, ease: "power2.inOut" }}, {tA + 0.08 * k:.2f}); }})();')
    for i, r in enumerate(regions):
        script.append(f'    tl.to("#{sid}-svg .c.{r}", {{ fill: "{tones[r]}", duration: 0.6, ease: "power2.out" }}, {tR + 0.2 * i:.2f});')
    script.append(f'    tl.fromTo("#{sid}-k2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, {tR:.2f});')
    script.append(f'    tl.fromTo("#{sid}-cam", {{ scale: 1.06 }}, {{ scale: 1.0, duration: {dur:.1f}, ease: "sine.out" }}, 0);')
    script.append(f'    tl.to("#{sid}-cam, #{sid}-bg, #{sid}-grid", {{ opacity: 0, duration: 0.4, ease: "power2.in" }}, {dur - 0.4:.2f});')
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
    eu_paths = "\n".join(f'        <path class="eu" d="{c["d"]}" fill="{base}"' + (f' clip-path="url(#{sid}-eumask)"' if c.get("clip") else "") + '/>' for c in eu["countries"])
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
        <defs><clipPath id="{sid}-eumask"><path d="{eu["mask"]}"/></clipPath></defs>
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
    <img id="{sid}-paper" class="paper" src="assets/grain-deck.webp" alt="">
    <div id="{sid}-in"></div>"""
    style = f"""    #{sid}-bg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 46%, {NIGHT2} 0%, {NIGHT} 72%, #1b1410 100%); }}
    #{sid}-grid {{ position: absolute; inset: -96px; background-image: linear-gradient(rgba(246, 243, 234, .055) 1.5px, transparent 1.5px),
      linear-gradient(90deg, rgba(246, 243, 234, .055) 1.5px, transparent 1.5px); background-size: 96px 96px; }}
    #{sid}-paper {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .55; mix-blend-mode: soft-light; pointer-events: none; }}
    #{sid}-grain {{ position: absolute; inset: 0; background-image: {GRAIN}; opacity: .22; mix-blend-mode: soft-light; pointer-events: none; }}
    #{sid}-in {{ position: absolute; inset: 0; background: {NIGHT if o.get("from") == "night" else PAPER}; pointer-events: none; }}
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
    fills = "\n".join(f'    tl.to("#{sid}-svg .eu:nth-of-type({i + 1})", {{ attr: {{ fill: "{tones[i % len(tones)]}" }}, duration: 0.5, ease: "power2.inOut" }}, {5.4 + 1.2 * i / n:.2f});' for i in range(n))
    script = f"""    tl.fromTo("#{sid}-in", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.7, ease: "power2.inOut" }}, 0);
    tl.fromTo("#{sid}-grid", {{ x: 0, y: 0 }}, {{ x: -48, y: -24, duration: {dur:.1f}, ease: "none" }}, 0);
    tl.fromTo("#{sid}-k", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0.3);
    tl.fromTo("#{sid}-eu, #{sid}-g-eu", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.8, ease: "power2.out" }}, 0.4);
    tl.fromTo("#{sid}-us, #{sid}-ak, #{sid}-g-us", {{ opacity: 0, scale: 0.96, transformOrigin: "50% 100%" }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out" }}, 1.2);
    tl.fromTo("#{sid}-akl", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, 1.8);
    tl.fromTo("#{sid}-cn, #{sid}-g-cn", {{ opacity: 0, scale: 0.96, transformOrigin: "50% 100%" }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out" }}, 1.7);
    tl.fromTo("#{sid} .lab .n", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out", stagger: 0.2 }}, 2.2);
    tl.fromTo("#{sid} .lab .a", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, 2.5);
    tl.fromTo("#{sid} .lab.us .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 3.4);
    tl.fromTo("#{sid} .lab.cn .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 3.8);
{fills}
    tl.to("#{sid}-g-eu", {{ scale: 1.12, duration: 1.6, ease: "sine.inOut" }}, 5.4);
    tl.fromTo("#{sid} .lab.eu .s", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 5.8);
    tl.fromTo("#{sid}-cam", {{ scale: 1.03 }}, {{ scale: 1.0, duration: 6.2, ease: "sine.inOut" }}, 0);"""
    if o.get("crowd"):
        # into Europe: the US and China step back, the map comes close, and a Zholdas for each big country walks on
        # (owner, 1 Dec 2026: «смоделируй туда жолдасов… под each nationality… очень плавно, классно анимировать»)
        def centre(name, nudge=(0, 0)):
            """the middle of the country's biggest piece of land on the size map, plus a small nudge in map pixels"""
            c = next(c for c in eu["countries"] if c["name"] == name)
            subs = [[(float(a), float(b)) for a, b in re.findall(r"(-?[\d.]+),(-?[\d.]+)", sp)] for sp in c["d"].split("M") if sp]
            big = max(subs, key=len)
            return sum(x for x, _ in big) / len(big) + nudge[0], sum(y for _, y in big) / len(big) + nudge[1]
        # (code, country, nudge, size): the feet stand on the country; Switzerland smaller (owner, 1 Dec 2026: «в
        # Италию поставь, в Швейцарию таких поменьше… моделируй кадр, чтобы… лаконично смотрелось»)
        crowd = [("uk", "United Kingdom", (1, 6), 1.0), ("nl", "Netherlands", (-1, 1), 0.82), ("de", "Germany", (2, 3), 1.0),
                 ("pl", "Poland", (0, 3), 1.0), ("fr", "France", (-2, 4), 1.0), ("ch", "Switzerland", (0, 2), 0.66),
                 ("es", "Spain", (2, 2), 1.0), ("it", "Italy", (2, 6), 0.95)]
        pts = {cc: centre(n, nd) for cc, n, nd, _ in crowd}
        xs, ys = [p[0] for p in pts.values()], [p[1] for p in pts.values()]
        fx, fy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 - 8
        F, Z = min(1500 / (max(xs) - min(xs) + 1), 560 / (max(ys) - min(ys) + 1), 4.2), 6.4
        figs, dims = [], json.load(open(os.path.join(HERE, "assets", "crowd", "sizes.json")))
        # they live on the map itself, inside the camera, so they move and grow with it (owner, 1 Dec 2026: «их как-то
        # более натурально вплести… выглядят как… впихнули… должны быть по стилистике… анимации, не просто так
        # пропадать… должно быть вместе»): each stands on a soft contact shadow, the map turns into a lit felt board
        # under a warm lamp, they rise from their country one after another, sway a little, and sit back down at the end
        order = sorted(crowd, key=lambda c: pts[c[0]][0])           # west to east, a wave across the map
        for k, (cc, name, nd, sc) in enumerate(order):
            x, y = pts[cc]
            w, h = dims[cc][0] / 2 * 0.88 * sc / F, dims[cc][1] / 2 * 0.88 * sc / F   # map units: the camera scales them up
            figs.append(f'      <i id="{sid}-sh-{cc}" class="zsh" style="left:{x - w * 0.42:.2f}px;top:{y - h * 0.05:.2f}px;width:{w * 0.84:.2f}px;height:{h * 0.12:.2f}px"></i>')
            figs.append(f'      <img id="{sid}-z-{cc}" class="zh" src="assets/crowd/{cc}.png" alt="" style="left:{x - w / 2:.2f}px;top:{y - h + h * 0.03:.2f}px;width:{w:.2f}px">')
            t_in = Z + 0.24 * k
            t_out = dur - 1.55 + 0.07 * (len(order) - 1 - k)
            sway = max(0.3, (t_out - (t_in + 1.1)) / 2 - 0.05)
            script += f"""
    tl.fromTo("#{sid}-sh-{cc}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power2.out" }}, {t_in:.2f});
    tl.fromTo("#{sid}-z-{cc}", {{ opacity: 0, yPercent: 14, scale: 0.55 }}, {{ opacity: 1, yPercent: 0, scale: 1, duration: 1.1, ease: "power3.out", transformOrigin: "50% 96%" }}, {t_in:.2f});
    tl.to("#{sid}-z-{cc}", {{ rotation: {2.2 if k % 2 else -2.2}, duration: {sway:.2f}, ease: "sine.inOut", repeat: 1, yoyo: true }}, {t_in + 1.1:.2f});"""
            script += f"""
    tl.to("#{sid}-z-{cc}", {{ opacity: 0, yPercent: 10, scale: 0.6, rotation: 0, duration: 0.7, ease: "power2.in" }}, {t_out:.2f});
    tl.to("#{sid}-sh-{cc}", {{ opacity: 0, scale: 0.5, duration: 0.7, ease: "power2.in" }}, {t_out:.2f});"""
        body = body.replace('      </svg>\n', '      </svg>\n' + "\n".join(figs) + "\n", 1)
        body = body.replace(f'    <div id="{sid}-cam"', f'    <div id="{sid}-lamp"></div>\n    <div id="{sid}-cam"', 1)
        body = body.replace(f'    <div id="{sid}-grain"></div>', f'    <p id="{sid}-crowd-k">Dozens of governments · dozens of rules</p>\n    <div id="{sid}-grain"></div>')
        body = body.replace(f'<g id="{sid}-eu">', f'<g id="{sid}-eu" filter="url(#{sid}-felt)">')
        body = body.replace(f'<defs><clipPath id="{sid}-eumask">', f'<defs><filter id="{sid}-felt" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="1.1" stdDeviation="0.9" flood-color="#140c08" flood-opacity="0.55"/></filter><clipPath id="{sid}-eumask">')
        style += f"""
    #{sid} .zh, .zh {{ position: absolute; height: auto; z-index: 5; }}
    #{sid} .zsh, .zsh {{ position: absolute; display: block; border-radius: 50%; background: radial-gradient(closest-side, rgba(12, 7, 4, .55), rgba(12, 7, 4, 0)); }}
    #{sid}-lamp {{ position: absolute; inset: 0; opacity: 0; background: radial-gradient(ellipse 48% 52% at 50% 48%, rgba(255, 214, 160, .30), rgba(255, 214, 160, 0) 70%); mix-blend-mode: screen; }}
    #{sid}-svg path {{ vector-effect: non-scaling-stroke; }}
    #{sid}-crowd-k {{ position: absolute; right: 90px; top: 70px; margin: 0; z-index: 6; padding: 12px 28px; border-radius: 999px;
      background: {RED}; color: #fff; font-size: 34px; font-weight: 800; letter-spacing: -0.01em; box-shadow: 0 16px 30px -16px rgba(60, 20, 10, .6); }}"""
        script += f"""
    tl.to("#{sid}-us, #{sid}-ak, #{sid}-cn, #{sid}-g-us, #{sid}-g-cn, #{sid}-akl, #{sid} .lab, #{sid}-k", {{ opacity: 0, duration: 0.9, ease: "power2.inOut" }}, 6.2);
    tl.to("#{sid}-cam", {{ scale: {F:.3f}, x: {960 - fx:.1f}, y: {560 - fy:.1f}, duration: 2.0, ease: "power2.inOut", transformOrigin: "{fx:.1f}px {fy:.1f}px" }}, 6.3);
    tl.to("#{sid}-g-eu", {{ opacity: 0.6, duration: 1.8, ease: "sine.inOut" }}, 6.4);
    tl.to("#{sid}-lamp", {{ opacity: 1, duration: 2.0, ease: "sine.inOut" }}, 6.6);
    tl.fromTo("#{sid}-crowd-k", {{ opacity: 0, y: -12 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 7.4);
    tl.to("#{sid}-cam", {{ scale: {F * 1.04:.3f}, duration: {dur - 8.3:.1f}, ease: "sine.inOut" }}, 8.3);
    tl.to("#{sid}-crowd-k, #{sid}-lamp", {{ opacity: 0, duration: 0.8, ease: "power2.inOut" }}, {dur - 1.0:.2f});"""
    script += "\n" + whip_out(f"#{sid}-cam", 1, dur - 0.2)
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
    labels = [("ITALY", 10.3, 45.95), ("AUSTRIA", 13.35, 47.8), ("GERMANY", 10.6, 48.05)] + ([] if o.get("fast") else [("SWITZERLAND", 8.9, 46.75)])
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
      <div id="{sid}-msg" style="left:{bx + 400:.0f}px; top:{by - 70:.0f}px"><p class="h">Driver · WhatsApp · 06:52</p><p class="t">Queue at the Brenner, about 4&nbsp;km southbound. Trucks stopped.</p></div>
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
    #{sid}-msg .t {{ margin-top: 6px !important; font-size: 32px; line-height: 1.28; font-weight: 600; color: {INK}; text-wrap: balance; }}
    #{sid}-ok {{ position: absolute; display: flex; align-items: center; gap: 14px; padding: 14px 22px; border-radius: 999px; background: #fffdf8; box-shadow: 0 16px 34px -18px rgba(60, 40, 20, .5); }}
    #{sid}-ok p {{ margin: 0; font-size: 30px; font-weight: 700; color: {INK}; }}"""
    g_html, g_css = deck_grain(sid, 0.5)
    body += "\n" + g_html
    style += "\n" + g_css
    if o.get("chip"):
        body += f"""
    <p id="{sid}-chip" class="schip2">{o["chip"]}</p>"""
        style += f"""
    .schip2 {{ position: absolute; left: 140px; top: 46px; z-index: 20; margin: 0; padding: 12px 26px; border-radius: 999px; background: {RED};
      color: #fff; font-size: 32px; font-weight: 700; letter-spacing: -0.01em; box-shadow: 0 14px 30px -16px rgba(60, 20, 10, .5); }}"""
    if o.get("fast"):
        # the same story in under six seconds, unhurried: the road draws itself, the offices come up, a driver's
        # message at the pass, a second office confirms, then the offices light up from the pass outwards
        S = dur / 5.6
        T = lambda x: f"{x * S:.2f}"
        lines = [f'    tl.fromTo("#{sid}-cam", {{ opacity: 0, scale: 1.06 }}, {{ opacity: 1, scale: 1, duration: 1.2, ease: "power2.out" }}, 0);',
                 f'    tl.fromTo("#{sid}-chip", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.6, ease: "power3.out" }}, {T(0.3)});',
                 f'    tl.to("#{sid}-road", {{ strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut" }}, {T(0.2)});',
                 f'    tl.fromTo("#{sid} .cty", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, {T(0.3)});',
                 f'    tl.fromTo("#{sid} .office", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.6, ease: "power3.out", stagger: 0.1 }}, {T(0.5)});',
                 f'    tl.fromTo("#{sid}-pass", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.7, ease: "power3.out" }}, {T(1.0)});',
                 f'    tl.fromTo("#{sid}-svg .q", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out", stagger: 0.08 }}, {T(1.4)});',
                 f'    tl.fromTo("#{sid}-msg", {{ scale: 0.92, y: 16, opacity: 0 }}, {{ scale: 1, y: 0, opacity: 1, duration: 0.7, ease: "power3.out" }}, {T(1.7)});',
                 f'    tl.to("#{sid}-o{bol} i", {{ backgroundColor: "{SAGE}", duration: 0.5, ease: "power2.inOut" }}, {T(2.6)});',
                 f'    tl.fromTo("#{sid}-ok", {{ x: -24, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.7, ease: "power3.out" }}, {T(2.6)});',
                 f'    tl.fromTo("#{sid}-ring", {{ attr: {{ r: 2 }}, opacity: 1 }}, {{ attr: {{ r: 70 }}, opacity: 0, duration: 2.0, ease: "sine.out" }}, {T(3.1)});',
                 f'    tl.to("#{sid}-cam", {{ scale: 1.03, duration: {dur - 1.2:.1f}, ease: "sine.inOut" }}, 1.2);']
        for j, i in enumerate(by_dist):
            lines.append(f'    tl.to("#{sid}-o{i} i", {{ backgroundColor: "{SAGE}", duration: 0.5, ease: "power2.inOut" }}, {(3.2 + 0.16 * j) * S:.2f});')
        lines.append(f'    tl.to("#{sid}-msg, #{sid}-ok, #{sid}-chip", {{ opacity: 0, duration: 0.6, ease: "power2.inOut" }}, {dur - 0.9:.2f});')
        lines.append(whip_out(f"#{sid}-cam", 1, dur - 0.2))
        return scene_file(sid, body, style, "\n".join(lines))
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
    g_html, g_css = deck_grain(sid, 0.95)
    body = f"""    <div id="{sid}-glow"></div>
    <div id="{sid}-shine"></div>
{g_html}
    <div id="{sid}-card" class="clip" data-start="0" data-duration="{dur}">
      <img id="{sid}-logo" src="assets/zhol-logo.png" alt="zhol">
      <p id="{sid}-url">zhol.live</p>
    </div>"""
    style = f"""{g_css}
    #{sid}-shine {{ position: absolute; top: -200px; left: -900px; width: 520px; height: 1500px; z-index: 30; transform: rotate(18deg);
      background: linear-gradient(90deg, rgba(255, 250, 238, 0), rgba(255, 250, 238, .55), rgba(255, 250, 238, 0)); mix-blend-mode: soft-light; }}
    #{sid}-glow {{ position: absolute; left: 360px; top: -160px; width: 1200px; height: 1200px; border-radius: 50%;
      background: radial-gradient(circle closest-side, rgba(236, 190, 130, .45) 0%, rgba(236, 190, 130, 0) 100%); }}
    #{sid}-card {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 30px; }}
    #{sid}-logo {{ height: 190px; width: auto; }}
    #{sid}-url {{ margin: 0; font-size: 76px; font-weight: 700; letter-spacing: -0.03em; color: {INK}; }}"""
    script = f"""    tl.fromTo("#{sid}-glow", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: {dur:.1f}, ease: "sine.out" }}, 0.0);
    tl.fromTo("#{sid}-shine", {{ x: 0 }}, {{ x: 2600, duration: 1.6, ease: "power2.inOut" }}, 0.35);
    tl.fromTo("#{sid}-logo", {{ scale: 0.94 }}, {{ scale: 1, duration: {dur:.1f}, ease: "power2.out" }}, 0.0);
    tl.fromTo("#{sid}-logo", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.0);
    tl.fromTo("#{sid}-url", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 0.25);"""
    return scene_file(sid, body, style, script)


WEAK = {"a", "an", "the", "of", "to", "in", "on", "and", "or", "with", "as", "for", "its", "their", "your", "is", "it", "at",
        "by", "be", "that", "what", "how", "each", "every", "our", "my", "if", "like", "i", "i’ve", "it’s", "they’re", "we’re",
        "four", "30", "one", "going", "boils", "mainly", "big"}
STARTERS = {"and", "or", "as", "to", "that", "with", "if", "so", "but", "what", "how", "every", "each", "they’re"}


def groups(text, a, b, size=7):
    """Calm, even captions (owner, 1 Dec 2026: «пройтись по неровным текстам»): whole phrases, broken at a stop or a
    comma first; a long phrase is cut in two near its middle, never after a small word like «the», «of», «and»; no group
    of one or two words; time shared by length."""
    if text.startswith("="):   # one group, timed from the recording
        return [(a, b, text[1:])]
    if "|" in text:   # breaks set by hand in CUES
        out = [g.split() for g in text.split("|")]
        total = sum(len(" ".join(g)) for g in out)
        t, res = a, []
        for g in out:
            d = (b - a) * len(" ".join(g)) / total
            res.append((t, t + d, " ".join(g)))
            t += d
        return res
    phrases, cur = [], []
    for w in text.split():
        cur.append(w)
        if re.search(r"[.:;?!,]$", w):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)

    def split(p):
        if len(p) <= size:
            return [p]
        best, score = None, None
        for i in range(2, len(p) - 1):
            if p[i - 1].lower().strip("“”‘’") in WEAK:
                continue
            sc = abs(len(" ".join(p[:i])) - len(" ".join(p[i:]))) - (14 if p[i].lower() in STARTERS else 0)
            if score is None or sc < score:
                best, score = i, sc
        best = best or len(p) // 2
        return split(p[:best]) + split(p[best:])

    out = []
    for p in phrases:
        for g in split(p):
            if out and (len(g) <= 2 or len(out[-1]) <= 2) and len(out[-1]) + len(g) <= size + 1:
                out[-1] = out[-1] + g
            else:
                out.append(g)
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
            script.append(f'    tl.fromTo("#{sid}-g{n}", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, {ga:.2f});')
            script.append(f'    tl.to("#{sid}-g{n}", {{ opacity: 0, duration: 0.22, ease: "power2.inOut" }}, {gb - 0.22:.2f});')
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
    return "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t.lstrip('=').replace(' | ', ' ')}\n" for i, (a, b, t) in enumerate(CUES, 1))


def fx_layer(sid):
    """warm light leaks at the cuts and slow dust over the night maps; deterministic (seeded), under the captions"""
    import random
    rnd = random.Random(11)
    cuts = [st for sc, st, d, kind, o in SCENES[1:]]
    dark = [(st + 0.3, st + d - 0.3) for sc, st, d, kind, o in SCENES if kind in ("sizes", "world")]
    body, script = [], []
    for k, t in enumerate(cuts):
        a = max(0.0, t - 0.75)
        body.append(f'    <div id="{sid}-l{k}" class="clip leak" data-start="{a:.2f}" data-duration="1.7"></div>')
        script.append(f'    tl.fromTo("#{sid}-l{k}", {{ x: -900, opacity: 0 }}, {{ x: 900, duration: 1.7, ease: "sine.inOut" }}, {a:.2f});')
        script.append(f'    tl.to("#{sid}-l{k}", {{ opacity: 0.75, duration: 0.7, ease: "sine.out" }}, {a:.2f});')
        script.append(f'    tl.to("#{sid}-l{k}", {{ opacity: 0, duration: 0.9, ease: "sine.in" }}, {a + 0.75:.2f});')
    n = 0
    for a, b in dark:
        for _ in range(16):
            x, y, r = rnd.uniform(60, 1860), rnd.uniform(120, 1000), rnd.uniform(2.2, 5.5)
            dx, dy = rnd.uniform(-60, 90), rnd.uniform(60, 160)
            body.append(f'    <i id="{sid}-d{n}" class="clip dust" data-start="{a:.2f}" data-duration="{b - a:.2f}" style="left:{x:.0f}px;top:{y:.0f}px;width:{r:.1f}px;height:{r:.1f}px"></i>')
            script.append(f'    tl.fromTo("#{sid}-d{n}", {{ x: 0, y: 0 }}, {{ x: {dx:.0f}, y: {-dy:.0f}, duration: {b - a:.2f}, ease: "none" }}, {a:.2f});')
            script.append(f'    tl.fromTo("#{sid}-d{n}", {{ opacity: 0 }}, {{ opacity: {rnd.uniform(0.25, 0.6):.2f}, duration: 1.2, ease: "sine.out" }}, {a + rnd.uniform(0, 1.5):.2f});')
            script.append(f'    tl.to("#{sid}-d{n}", {{ opacity: 0, duration: 0.8, ease: "sine.in" }}, {b - 0.9:.2f});')
            n += 1
    style = f"""    #root {{ background: transparent !important; }}
    .leak {{ position: absolute; left: 260px; top: -240px; width: 1400px; height: 1560px; opacity: 0; mix-blend-mode: screen;
      background: radial-gradient(closest-side, rgba(255, 196, 128, .55), rgba(255, 150, 90, .18) 55%, rgba(255, 150, 90, 0)); }}
    .dust {{ position: absolute; display: block; border-radius: 50%; opacity: 0; background: rgba(255, 236, 210, .85); box-shadow: 0 0 6px 2px rgba(255, 220, 170, .35); }}"""
    return scene_file(sid, "\n".join(body), style, "\n".join(script))


def sounds():
    """the voice-over and the few sounds, placed on the film's own moments (owner, 1 Dec 2026: «добавь пару звуков…
    нажатия кнопок, и в конце… заставка»)"""
    at = {sid: (st, d, o) for sid, st, d, kind, o in SCENES}
    out = ['<audio id="vo" class="clip" data-start="9.2" data-duration="51.75" src="assets/vo.m4a" data-volume="1" data-track-index="4"></audio>']
    cues = []
    st, d, o = at["sizes"]
    cues.append(("whoosh", st + 6.3, 0.45))
    cues += [("pop", st + 6.8 + 0.34 * k, 0.22) for k in range(8)]
    st, d, o = at["site"]
    cues.append(("whoosh", st + 0.1, 0.4))
    shots = {sh: (a, dd) for sh, a, dd, _ in o["shots"]}
    for sh, (a, dd) in shots.items():
        cues.append(("pop", st + a + 0.15, 0.2))
        if a > 0:
            cues.append(("whoosh-short", st + a, 0.22))
    cues.append(("click", st + shots["route"][0] + 0.6, 0.45))
    cues.append(("click", st + shots["plan"][0] + 0.75, 0.45))
    cues.append(("typing", st + shots["report"][0] + 1.1, 0.5))
    cues.append(("whoosh", st + d - 1.15, 0.35))
    st, d, o = at["net"]
    S = d / 5.6
    cues.append(("ding", st + 1.7 * S, 0.4))
    cues.append(("click", st + 2.6 * S, 0.4))
    st, d, o = at["world"]
    cues.append(("whoosh-short", st + 2.4, 0.3))
    st, d, o = at["end"]
    cues.append(("sting", st - 0.05, 0.75))
    lens = {"click": 0.035, "pop": 0.12, "whoosh": 0.9, "whoosh-short": 0.55, "typing": 2.3, "ding": 0.6, "sting": 2.6}
    for k, (name, t, v) in enumerate(cues):
        dur = min(lens[name], TOTAL - t)
        fade = ' data-fade-out="0.5"' if name == "sting" else ""
        out.append(f'<audio id="sfx{k}" class="clip" data-start="{t:.2f}" data-duration="{dur:.2f}" src="assets/sfx/{name}.wav" data-volume="{v}"{fade} data-track-index="{5 + k % 3}"></audio>')
    return out


def main():
    makers = {"still": still, "face": face, "map": map_scene, "grow": grow_scene, "site": site_scene, "live": live_scene, "world": world_scene, "sicily": sicily_scene, "brenner": brenner_scene, "words": words_scene,
              "chat": chat_scene, "end": end_scene, "quote": quote_scene, "sizes": sizes_scene, "brenner": brenner_scene,
              "offices": offices_scene}
    comp = os.path.join(HERE, "compositions")
    for f in os.listdir(comp):   # scenes of the earlier cut that this one no longer mounts
        if f.endswith(".html") and f[:-5] not in {s[0] for s in SCENES} | {"subs", "fx"}:
            os.replace(os.path.join(comp, f), os.path.join(HERE, ".hyperframes", "old-" + f)) if os.path.isdir(os.path.join(HERE, ".hyperframes")) else None
    hosts = []
    for k, (sid, start, dur, kind, o) in enumerate(SCENES):
        html = makers[kind](sid, dur, o, k) if kind == "still" else makers[kind](sid, dur, o)
        open(os.path.join(comp, sid + ".html"), "w").write(html)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" '
                     f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    open(os.path.join(comp, "fx.html"), "w").write(fx_layer("fx"))
    hosts.append(f'      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" '
                 f'data-duration="{TOTAL}" data-track-index="3" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index: 30"></div>')
    hosts += [f'      {a}' for a in sounds()]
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
