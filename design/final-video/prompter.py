"""The prompter: a separate video that shows Alikhan the film's lines in their timing, so he can read them while he
records, with nothing of it in the film itself (owner, 1 Dec 2026: «сделай… отдельно видео с текстом, чтобы я его
читал… нужно, чтобы было в тайминг. Но нельзя выглядеть так, чтобы я… читал по субтитрам, которые именно на самом
видео»).

    python3 design/final-video/prompter.py      # writes design/final-video/prompter/, then render it with HyperFrames

The lines come from hf/build.py (CUES, WHO, SCENES), so the prompter and the film never drift apart. Three seconds of
count-in come first: the prompter's time is the film's time plus 3 s. The text sits at the top of the screen, right
under the laptop camera, so on camera the eyes stay near the lens. Each word lights up at its planned moment; the
current word is yellow. It is silent, so nothing of it ends up in the recording.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "hf"))
import build as film  # noqa: E402

LEAD = 3.0
OUT = os.path.join(HERE, "prompter")
ROLE = {"rec": ("ALREADY RECORDED · just follow, say nothing", "#8a8079"),
        "voice": ("VOICE · read aloud", "#9ec8a1"),
        "cam": ("ON CAMERA · look at the lens", "#f08f6d")}
SCENE_NAME = {"open": "you, the intro", "sicily": "the map of Italy, Sicily lights up", "sizes": "the US, China and Europe at one scale",
              "site": "zhol.live, screen by screen", "world": "the world map, Europe first", "close": "you, your closing (recorded)",
              "end": "zhol.live"}


def word_times(text, a, b):
    """Planned moment of each word: the line's time shared by word length, a little more after a comma or a stop."""
    words = text.split()
    weight = [len(re.sub(r"\W", "", w)) + 2 + (3 if re.search(r"[,.:;]$", w) else 0) for w in words]
    total, t, out = sum(weight), a, []
    for w, k in zip(words, weight):
        out.append((w, t))
        t += (b - a) * k / total
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in ("meta.json", "hyperframes.json", "package.json"):
        shutil.copy(os.path.join(HERE, "hf", f), os.path.join(OUT, f))
    meta = json.load(open(os.path.join(OUT, "meta.json"))); meta.update(id="prompter", name="prompter")
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=2)
    total = film.TOTAL + LEAD
    lines, script = [], []
    for i, ((a, b, text), who) in enumerate(zip(film.CUES, film.WHO)):
        text = text.lstrip("=").replace(" | ", " ")
        A, B = a + LEAD, b + LEAD
        show = max(0.0, A - 1.0)
        end = film.CUES[i + 1][0] + LEAD - 1.0 if i + 1 < len(film.CUES) else total
        role, col = ROLE[who]
        nxt = film.CUES[i + 1][2].lstrip("=").replace(" | ", " ") if i + 1 < len(film.CUES) else ""
        ws = word_times(text, A, B)
        spans = " ".join(f'<span id="w{i}-{k}" class="w">{w}</span>' for k, (w, _) in enumerate(ws))
        lines.append(f'''    <div id="l{i}" class="clip line" data-start="{show:.2f}" data-duration="{end - show:.2f}">
      <p class="role" style="color:{col}">{role}</p>
      <p class="text">{spans}</p>
      <div class="prog"><i id="p{i}"></i></div>
      <p class="next">{("Next: " + nxt) if nxt else "Last line"}</p>
    </div>''')
        script.append(f'    tl.fromTo("#l{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {show:.2f});')
        script.append(f'    tl.fromTo("#p{i}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {B - A:.2f}, ease: "none", transformOrigin: "0% 50%" }}, {A:.2f});')
        for k, (w, t) in enumerate(ws):
            nt = ws[k + 1][1] if k + 1 < len(ws) else B
            script.append(f'    tl.set("#w{i}-{k}", {{ color: "#f3c46b" }}, {t:.2f}); tl.set("#w{i}-{k}", {{ color: "#ffffff" }}, {nt:.2f});')
    # the count-in, and a count before each line that starts after a silence or a change of who speaks
    counts = [(LEAD, "Start recording, then wait")]
    for i, ((a, b, text), who) in enumerate(zip(film.CUES, film.WHO)):
        prev = film.WHO[i - 1] if i else None
        if who != "rec" and prev != who:
            counts.append((a + LEAD, "Get ready" if who == "voice" else "On camera now"))
    cnt = []
    for k, (t, label) in enumerate(counts):
        cnt.append(f'    <div id="c{k}" class="clip count" data-start="{max(0, t - 3):.2f}" data-duration="3"><p class="cl">{label}</p>'
                   f'<p class="cn"><span id="c{k}-3">3</span><span id="c{k}-2">2</span><span id="c{k}-1">1</span></p></div>')
        for j, n in enumerate((3, 2, 1)):
            script.append(f'    tl.fromTo("#c{k}-{n}", {{ opacity: 0.25, scale: 1 }}, {{ opacity: 1, scale: 1.15, duration: 0.25 }}, {max(0, t - 3) + j:.2f}); '
                          f'tl.to("#c{k}-{n}", {{ opacity: 0.25, scale: 1, duration: 0.25 }}, {max(0, t - 3) + j + 0.7:.2f});')
    scenes = []
    for sid, a, d, kind, o in film.SCENES:
        scenes.append(f'    <p id="s-{sid}" class="clip scene" data-start="{a + LEAD:.2f}" data-duration="{d:.2f}">On screen: {SCENE_NAME.get(sid, sid)}</p>')
    clock = f'    <p id="clock">0:00</p>'
    script.append(f'    (() => {{ const o = {{ t: 0 }}, n = document.querySelector("#clock"); tl.fromTo(o, {{ t: 0 }}, {{ t: {total}, duration: {total}, ease: "none", '
                  f'onUpdate: () => {{ const f = Math.max(0, o.t - {LEAD}); const s = Math.floor(f); n.textContent = "film " + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); }} }}, 0); }})();')
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  html, body {{ margin: 0; background: #0f0d0c; }}
  #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #0f0d0c; font-family: Inter, sans-serif; }}
  .line {{ position: absolute; left: 0; right: 0; top: 18px; text-align: center; }}
  .line p {{ margin: 0; }}
  .role {{ font-size: 26px; font-weight: 800; letter-spacing: .04em; }}
  .text {{ margin: 12px auto 0 !important; max-width: 1640px; font-size: 66px; line-height: 1.22; font-weight: 800; letter-spacing: -0.015em; color: #5f5751; }}
  .prog {{ margin: 22px auto 0; width: 900px; height: 6px; border-radius: 3px; background: #2a2420; overflow: hidden; }}
  .prog i {{ display: block; height: 100%; background: #f3c46b; }}
  .next {{ margin-top: 22px !important; font-size: 30px; font-weight: 600; color: #6e6660; max-width: 1500px; margin-left: auto !important; margin-right: auto !important; }}
  .count {{ position: absolute; left: 0; right: 0; top: 640px; text-align: center; }}
  .count p {{ margin: 0; }}
  .cl {{ font-size: 34px; font-weight: 700; color: #b9ada3; }}
  .cn span {{ display: inline-block; margin: 14px 26px 0; font-size: 120px; font-weight: 900; color: #f3c46b; opacity: .25; }}
  .scene {{ position: absolute; left: 0; right: 0; bottom: 70px; margin: 0; text-align: center; font-size: 28px; font-weight: 600; color: #7d736b; }}
  #clock {{ position: absolute; right: 40px; bottom: 26px; margin: 0; font-size: 26px; font-weight: 700; color: #5f5751; font-variant-numeric: tabular-nums; }}
  #help {{ position: absolute; left: 40px; bottom: 26px; margin: 0; font-size: 22px; color: #5f5751; }}
</style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
{chr(10).join(lines)}
{chr(10).join(cnt)}
{chr(10).join(scenes)}
{clock}
    <p id="help">Prompter · not part of the film · keep the laptop camera just above this text</p>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(script)}
    window.__timelines["main"] = tl;
  </script>
</body>
</html>
"""
    open(os.path.join(OUT, "index.html"), "w").write(html)
    print("prompter", total, "s,", len(lines), "lines,", len(counts), "counts")


if __name__ == "__main__":
    main()
