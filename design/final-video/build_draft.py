"""Draft of the one-minute TEF video (owner, 29 Nov 2026: «снимать придется только в кабинете, так что начну с лица
и продолжу иллюстрациями»). Faces at the start and the end, the felt scenes and the site in between with the team's
own voice over them. This builds:
  - zhol-video.srt: the English subtitles with the planned timings, to load into any editor;
  - a silent draft mp4 (gentle push-in on every still, subtitles burned in, grey cards where the face shots and the
    screen recording go), to see the rhythm before filming.
Usage: python3 design/final-video/build_draft.py <out_dir>   (needs ffmpeg; Pillow for the placeholder cards)
"""
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
PAPER, INK, ESP = (246, 243, 234), (43, 33, 28), (58, 43, 37)

# (start, end, picture, cues: [(start, end, text)]). The picture is a file here, or "face:..." / "screen:..." for a
# shot the team films. The words are docs/26-final-video.md, the office version.
PLAN = [
    (0, 8, "face:Alikhan, on camera in the office", [(0.4, 7.6, "When I was in Sicily, there was no water. [one line: what you saw]")]),
    (8, 13, "02-europe-road.jpg", [(8.2, 12.8, "Europe has some of the happiest countries in the world.")]),
    (13, 20, "03-countries-map.png", [(13.2, 19.8, "But it is about the size of the US or China, split into dozens of countries with their own rules and strikes.")]),
    (20, 25, "04-ferry-held.jpg", [(20.2, 24.8, "Freight loses time and money in between. Any help counts.")]),
    (25, 36, "screen:zhol.live, the radar (screen recording)", [(25.2, 29.6, "So we built zhol."),
                                                                (29.6, 32.8, "Its radar reads the news all day and tells the people who plan freight"),
                                                                (32.8, 35.8, "what can stop it, what it would cost, and by when to decide.")]),
    (36, 40, "06-meeting-carriers.jpg", [(36.2, 39.8, "Next, we meet carriers in Northern Italy")]),
    (40, 43, "07-building-the-line.jpg", [(40.0, 42.8, "and open our WhatsApp line.")]),
    (43, 50, "08-network.jpg", [(43.2, 46.4, "Then the rest of Europe: a network where every carrier that joins"),
                                 (46.4, 49.8, "warns the others earlier, and keeps their data safe.")]),
    (50, 57, "face:All three of you, on camera in the office", [(50.2, 56.8, "We are three friends from Kazakhstan, at Bocconi. Zhol means road. Give us the stage on the seventeenth.")]),
    (57, 60, "10-end-card.png", []),
]


def lines_of(text, most=60):
    """Even subtitle lines: one line when it fits, otherwise lines of about the same length, never one word alone."""
    if len(text) <= most:
        return [text]
    n = -(-len(text) // most)
    return textwrap.wrap(text, -(-len(text) // n) + 6)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt():
    n, out = 0, []
    for _, _, _, cues in PLAN:
        for a, b, text in cues:
            n += 1
            out.append(f"{n}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(lines_of(text)) + "\n")
    return "\n".join(out)


def card(label, path):
    """A placeholder for a shot the team films: what to film and where."""
    im = Image.new("RGB", (1920, 1080), (222, 216, 204))
    d = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(FONT, 64), ImageFont.truetype(FONT, 34)
    kind, what = label.split(":", 1)
    head = "FILM THIS" if kind == "face" else "SCREEN RECORDING"
    d.text((140, 380), head, font=f2, fill=(179, 64, 44))
    d.text((140, 440), what, font=f1, fill=INK)
    tip = ("Face lit by the window, phone at eye level, landscape, 1080p." if kind == "face"
           else "Record zhol.live: pick a route, open an event, show Zholdas and Ask Zholdas.")
    d.text((140, 540), tip, font=f2, fill=(110, 100, 92))
    im.save(path)


def subtitle_png(text, path):
    """One subtitle as a transparent overlay: cream type on an espresso band, Inter, two lines at most."""
    f = ImageFont.truetype(FONT, 40)
    lines = lines_of(text)
    w = max(f.getbbox(x)[2] for x in lines) + 64
    h = len(lines) * 54 + 34
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = (1920 - w) // 2, 1080 - 70 - h
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=22, fill=ESP + (225,))
    for i, line in enumerate(lines):
        lw = f.getbbox(line)[2]
        d.text(((1920 - lw) // 2, y0 + 17 + i * 54), line, font=f, fill=PAPER)
    im.save(path)


def main():
    tmp = os.path.join(OUT, "draft-parts")
    os.makedirs(tmp, exist_ok=True)
    open(os.path.join(OUT, "zhol-video.srt"), "w").write(srt())
    parts = []
    for k, (a, b, pic, cues) in enumerate(PLAN):
        src = os.path.join(tmp, f"p{k}.png")
        if ":" in pic:
            card(pic, src)
        else:
            Image.open(os.path.join(HERE, pic)).convert("RGB").resize((1920, 1080)).save(src)
        dur, fps = b - a, 30
        frames = dur * fps
        inputs = ["-loop", "1", "-t", str(dur), "-i", src]
        chain = (f"[0:v]scale=3840:2160,zoompan=z='1+0.05*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                 f":d={frames}:s=1920x1080:fps={fps}[v0]")
        last = "v0"
        for j, (ca, cb, text) in enumerate(cues):
            png = os.path.join(tmp, f"s{k}_{j}.png")
            subtitle_png(text, png)
            inputs += ["-loop", "1", "-t", str(dur), "-i", png]
            chain += f";[{last}][{j + 1}:v]overlay=0:0:enable='between(t,{ca - a:.2f},{cb - a:.2f})'[v{j + 1}]"
            last = f"v{j + 1}"
        part = os.path.join(tmp, f"p{k}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", chain, "-map", f"[{last}]",
                        "-t", str(dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", part], check=True)
        parts.append(part)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(OUT, "zhol-video-draft.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print(out)


if __name__ == "__main__":
    main()
