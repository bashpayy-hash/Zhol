"""Writes the HyperFrames project of the one-minute TEF video (owner, 29 Nov 2026: «подключи Hyperframes»).

Faces at the start and the end (placeholder cards until the team's clips arrive), the felt scenes, a Europe map drawn
from our own data, three real screens of zhol.live and the English subtitles, in the zhol look: paper #f6f3ea, brick
red, espresso, sage, Inter. Run from this folder: python3 build.py, then the HyperFrames check, snapshot and render.
To put a filmed clip in, save it as assets/face-alikhan.mp4 or assets/face-team.mp4 and set FACE_CLIPS = True.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FACE_CLIPS = os.path.exists(os.path.join(HERE, "assets", "face-alikhan.mp4"))
GSAP = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'
PAPER, INK, RED, ESP, SAGE = "#f6f3ea", "#2b211c", "#b3402c", "#3a2b25", "#2f6b4a"

# id, start, duration, kind, source, the direction of the camera drift
SCENES = [
    ("face1", 0, 8, "face", "face-alikhan", 0),
    ("europe", 8, 5, "still", "02-europe-road.jpg", 1),
    ("map", 13, 7, "map", None, 0),
    ("ferry", 20, 5, "still", "04-ferry-held.jpg", -1),
    ("site", 25, 11, "site", None, 0),
    ("bike", 36, 4, "still", "06-meeting-carriers.jpg", 1),
    ("track", 40, 3, "still", "07-building-the-line.jpg", -1),
    ("network", 43, 7, "still", "08-network.jpg", 1),
    ("face3", 50, 7, "face", "face-team", 0),
    ("end", 57, 3, "end", None, 0),
]
TOTAL = 60

# the spoken lines with their planned time (the voice is recorded later; then the groups follow the transcript)
CUES = [
    (0.4, 7.6, "When I was in Sicily, there was no water. [one line: what you saw]"),
    (8.2, 12.8, "Europe has some of the happiest countries in the world."),
    (13.2, 19.8, "But it is about the size of the US or China, split into dozens of countries with their own rules and strikes."),
    (20.2, 24.8, "Freight loses time and money in between. Any help counts."),
    (25.2, 26.8, "So we built zhol."),
    (26.8, 35.8, "Its radar reads the news all day and tells the people who plan freight what can stop it, what it would cost, and by when to decide."),
    (36.2, 39.8, "Next, we meet carriers in Northern Italy"),
    (40.0, 42.8, "and open our WhatsApp line."),
    (43.2, 49.8, "Then the rest of Europe: a network where every carrier that joins warns the others earlier, and keeps their data safe."),
    (50.2, 56.8, "We are three friends from Kazakhstan, at Bocconi. Zhol means road. Give us the stage on the seventeenth."),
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


def still(sid, dur, src, direction):
    # a slow sideways camera move, easing both ways; the picture is a little larger than the frame so its edges never show
    x0, x1 = -42 * direction, 42 * direction
    body = f"""    <div id="{sid}-cam" class="cam"><img id="{sid}-img" class="clip" data-start="0" data-duration="{dur}" src="assets/{src}" alt=""></div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}"""
    script = f"""    tl.fromTo("#{sid}-cam", {{ scale: 1.09, x: {x0} }}, {{ scale: 1.09, x: {x1}, duration: {dur}, ease: "power2.inOut" }}, 0);"""
    return scene_file(sid, body, style, script)


def face(sid, dur, name):
    if FACE_CLIPS and os.path.exists(os.path.join(HERE, "assets", name + ".mp4")):
        body = f"""    <video id="{sid}-clip" class="clip" data-start="0" data-duration="{dur}" src="assets/{name}.mp4" playsinline data-has-audio="true"></video>"""
        style = f"""    #{sid}-clip {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}"""
        script = ""
    else:
        body = f"""    <div id="{sid}-cam"><img id="{sid}-img" class="clip" data-start="0" data-duration="{dur}" src="assets/{name}.jpg" alt=""></div>"""
        style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}"""
        script = f"""    tl.fromTo("#{sid}-cam", {{ opacity: 0.92 }}, {{ opacity: 1, duration: {dur}, ease: "none" }}, 0);"""
    return scene_file(sid, body, style, script)


def map_scene(sid, dur):
    """Europe from Natural Earth (site/data/europe-map.json): the countries arrive one after another from the Alps
    outwards, each in its own tone, then the crossings the radar watches light up in red."""
    data = json.load(open(os.path.join(HERE, "..", "..", "..", "site", "data", "europe-map.json")))
    pts = {c["id"]: set(re.findall(r"-?\d+\.?\d*,-?\d+\.?\d*", c["d"])) for c in data["countries"]}
    ids = [c["id"] for c in data["countries"]]
    nb = {i: {j for j in ids if j != i and len(pts[i] & pts[j]) >= 2} for i in ids}
    outside = {"DZ", "MA", "TN", "TR", "RU", "BY", "UA", "MD", "IS"}
    tones = ["#ead9bd", "#d9e2cf", "#e4cdb8", "#f0e6d2", "#d6dccb"]
    colour = {}
    for a in sorted(ids, key=lambda x: -len(nb[x])):
        colour[a] = "#ece7dc" if a in outside else next(t for t in tones if t not in {colour.get(b) for b in nb[a]})
    # order: by distance from the Alps (Brenner), so the patchwork spreads from where zhol starts
    cx, cy = 547, 405
    def centre(c):
        xs = [float(p.split(",")[0]) for p in pts[c["id"]]]
        ys = [float(p.split(",")[1]) for p in pts[c["id"]]]
        return (sum(xs) / len(xs) - cx) ** 2 + (sum(ys) / len(ys) - cy) ** 2
    order = sorted(data["countries"], key=centre)
    paths = "\n".join(f'        <path id="{sid}-c{k}" class="cty" d="{c["d"]}" fill="{colour[c["id"]]}"/>' for k, c in enumerate(order))
    dots = "\n".join(f'        <circle id="{sid}-d{k}" class="dot" cx="{p["x"]}" cy="{p["y"]}" r="6" />' for k, p in enumerate(data["places"].values()))
    w = 1000
    h = w * 1080 / 1920
    y0 = 400 - h / 2 - 10
    body = f"""    <div id="{sid}-cam" class="clip" data-start="0" data-duration="{dur}">
      <svg id="{sid}-svg" width="1920" height="1080" viewBox="0 {y0:.1f} {w} {h:.1f}" xmlns="http://www.w3.org/2000/svg">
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
    .dot {{ transform-box: fill-box; transform-origin: center; }}"""
    n, m = len(order), len(data["places"])
    script = f"""    tl.fromTo("#{sid}-svg .cty", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out", stagger: {2.2 / n:.3f} }}, 0.2);
    tl.fromTo("#{sid}-svg .dot", {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.6)", stagger: {1.6 / m:.3f} }}, 2.9);
    tl.fromTo("#{sid}-cam", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {dur}, ease: "power2.inOut" }}, 0);"""
    return scene_file(sid, body, style, script)


def site_scene(sid, dur):
    """The real site in a browser window: the radar, an event opened with its plan, Zholdas the assistant."""
    shots = [("a", "site-a-radar.jpg", 0, 4.2), ("b", "site-b-event.jpg", 4.2, 3.6), ("c", "site-c-ask.jpg", 7.8, dur - 7.8)]
    imgs = "\n".join(f'        <img id="{sid}-{k}" class="clip shot" data-start="{a}" data-duration="{d:.1f}" src="assets/{src}" alt="">' for k, src, a, d in shots)
    body = f"""    <div id="{sid}-win">
      <div id="{sid}-bar" data-layout-ignore><i></i><i></i><i></i><p>zhol.live</p></div>
      <div id="{sid}-view">
{imgs}
      </div>
    </div>"""
    style = f"""    #{sid}-win {{ position: absolute; left: 230px; top: 92px; width: 1460px; border-radius: 22px; overflow: hidden; background: #fbf9f3;
      border: 2px solid #e2dbcc; box-shadow: 0 40px 80px -30px rgba(60, 40, 20, .35); }}
    #{sid}-bar {{ height: 52px; display: flex; align-items: center; gap: 10px; padding: 0 22px; background: #f1ece1; border-bottom: 2px solid #e2dbcc; }}
    #{sid}-bar i {{ width: 14px; height: 14px; border-radius: 50%; background: #d8cfbe; }}
    #{sid}-bar p {{ margin: 0 auto; transform: translateX(-34px); padding: 5px 30px; border-radius: 999px; background: #fbf9f3; font-size: 20px; font-weight: 700; color: #6b5f55; }}
    #{sid}-view {{ position: relative; width: 1460px; height: 913px; overflow: hidden; }}
    #{sid}-view .shot {{ position: absolute; left: 0; top: 0; width: 1460px; height: 913px; object-fit: cover; object-position: top; }}"""
    script = f"""    tl.fromTo("#{sid}-win", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }}, 0);
    tl.fromTo("#{sid}-b", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "power2.out" }}, 4.2);
    tl.fromTo("#{sid}-c", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "power2.out" }}, 7.8);
    tl.fromTo("#{sid}-view", {{ scale: 1 }}, {{ scale: 1.04, duration: 3.8, ease: "power2.inOut", transformOrigin: "30% 40%" }}, 0.2);
    tl.to("#{sid}-view", {{ scale: 1, duration: 0.3, ease: "power2.inOut" }}, 4.05);"""
    return scene_file(sid, body, style, script)


def end_scene(sid, dur):
    body = f"""    <div id="{sid}-cam"><img id="{sid}-bg" class="clip" data-start="0" data-duration="{dur}" src="assets/close-vineyard.jpg" alt=""></div>
    <div id="{sid}-card">
      <img id="{sid}-logo" src="assets/zhol-logo.png" alt="zhol">
      <div id="{sid}-fx"><span id="{sid}-f1" class="r">Estimates the risk</span><span id="{sid}-f2" class="e">Warns in advance</span><span id="{sid}-f3" class="g">Updates in real time</span></div>
      <p id="{sid}-url">zhol.live</p>
    </div>"""
    style = f"""    #{sid}-cam {{ position: absolute; inset: 0; }}
    #{sid}-bg {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
    #{sid}-card {{ position: absolute; left: 96px; top: 86px; display: flex; flex-direction: column; align-items: flex-start; gap: 26px;
      padding: 40px 48px 34px; border-radius: 32px; background: rgba(246, 243, 234, .92); }}
    #{sid}-logo {{ height: 132px; width: auto; }}
    #{sid}-fx {{ display: flex; gap: 14px; }}
    #{sid}-fx span {{ padding: 10px 22px; border-radius: 999px; font-size: 30px; font-weight: 700; color: #fff; }}
    #{sid}-fx .r {{ background: {RED}; }} #{sid}-fx .e {{ background: {ESP}; }} #{sid}-fx .g {{ background: {SAGE}; }}
    #{sid}-url {{ margin: 0; font-size: 64px; font-weight: 700; letter-spacing: -0.03em; color: {INK}; }}"""
    script = f"""    tl.fromTo("#{sid}-cam", {{ scale: 1.06, x: 20 }}, {{ scale: 1.06, x: -20, duration: {dur}, ease: "power2.inOut" }}, 0);
    tl.fromTo("#{sid}-card", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }}, 0.1);
    tl.fromTo("#{sid}-logo", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }}, 0.25);
    tl.fromTo("#{sid}-fx span", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.15, ease: "power2.out", stagger: 0.1 }}, 0.5);
    tl.fromTo("#{sid}-url", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }}, 0.9);"""
    return scene_file(sid, body, style, script)


def groups(text, a, b, size=6):
    """Calm captions: groups of up to six words, broken at sentence ends, time shared by length."""
    words, out, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= size or re.search(r"[.:;?!]$", w):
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
    items, script = [], []
    n = 0
    for a, b, text in CUES:
        for ga, gb, g in groups(text, a, b):
            items.append(f'    <div id="{sid}-g{n}" class="grp"><span>{g}</span></div>')
            script.append(f'    tl.fromTo("#{sid}-g{n}", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.13, ease: "power2.out" }}, {ga:.2f});')
            script.append(f'    tl.to("#{sid}-g{n}", {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, {gb - 0.12:.2f});')
            script.append(f'    tl.set("#{sid}-g{n}", {{ opacity: 0, visibility: "hidden" }}, {gb:.2f});')
            n += 1
    style = f"""    #root {{ background: transparent !important; }}
    .grp {{ position: absolute; left: 0; right: 0; bottom: 96px; text-align: center; opacity: 0; }}
    .grp span {{ display: inline-block; padding: 12px 28px 14px; border-radius: 18px; background: rgba(58, 43, 37, .88);
      color: {PAPER}; font-size: 46px; line-height: 1.25; font-weight: 700; letter-spacing: -0.01em; }}"""
    return scene_file(sid, "\n".join(items), style, "\n".join(script))


def main():
    hosts = []
    for sid, start, dur, kind, src, d in SCENES:
        html = {"still": lambda: still(sid, dur, src, d), "face": lambda: face(sid, dur, src), "map": lambda: map_scene(sid, dur),
                "site": lambda: site_scene(sid, dur), "end": lambda: end_scene(sid, dur)}[kind]()
        open(os.path.join(HERE, "compositions", sid + ".html"), "w").write(html)
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" '
                     f'data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    open(os.path.join(HERE, "compositions", "subs.html"), "w").write(captions("subs"))
    hosts.append(f'      <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" '
                 f'data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index: 20"></div>')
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
    print("scenes", len(SCENES), "faces from clips" if FACE_CLIPS else "faces as placeholder cards")


if __name__ == "__main__":
    main()
