"""The film's few sounds, made here from sine waves and noise so nothing has a licence to check (owner, 1 Dec 2026:
«добавь пару звуков, типа как вот эти вот нажатия кнопок, и в конце вот эта вот… заставка»): a soft click, a pop, a
whoosh for the window and the map, typing for the driver's report, a notification for his message, and a warm
four-note sting under the logo. 48 kHz mono WAV in hf/assets/sfx/. Seeded, so every build makes the same files.

    python3 design/final-video/make_sfx.py
"""
import math
import os
import wave

import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf", "assets", "sfx")
rng = np.random.default_rng(7)


def save(name, x, peak=0.5):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def t(sec):
    return np.arange(int(SR * sec)) / SR


def lowpass(x, cut):
    a = math.exp(-2 * math.pi * cut / SR)
    y, prev = np.empty_like(x), 0.0
    for i, v in enumerate(x):
        prev = (1 - a) * v + a * prev
        y[i] = prev
    return y


def click():
    tt = t(0.035)
    body = np.sin(2 * math.pi * 2400 * tt) * np.exp(-tt / 0.006)
    tick = rng.standard_normal(len(tt)) * np.exp(-tt / 0.0015)
    return 0.7 * body + 0.5 * lowpass(tick, 6000)


def pop():
    tt = t(0.12)
    f = 1100 * np.exp(-tt / 0.05) + 520
    ph = 2 * math.pi * np.cumsum(f) / SR
    return np.sin(ph) * (1 - np.exp(-tt / 0.003)) * np.exp(-tt / 0.035)


def whoosh(sec=0.9):
    tt = t(sec)
    n = rng.standard_normal(len(tt))
    env = np.sin(math.pi * tt / sec) ** 2
    return lowpass(n, 1400) * env + 0.4 * lowpass(n, 500) * env


def typing(sec=2.3, n=40):
    x = np.zeros(int(SR * sec))
    times = np.sort(rng.uniform(0.02, sec - 0.06, n))
    for k, s in enumerate(times):
        c = click() * (0.55 + 0.45 * rng.random())
        i = int(s * SR)
        x[i:i + len(c)] += c[: len(x) - i]
    return x


def ding():
    tt = t(0.6)
    x = sum(a * np.sin(2 * math.pi * f * tt) for f, a in [(1318.5, 1.0), (1975.5, 0.45), (2637.0, 0.2)])
    x2 = np.zeros_like(tt); off = int(0.09 * SR)
    x2[off:] = sum(a * np.sin(2 * math.pi * f * tt[: len(tt) - off]) for f, a in [(1760.0, 0.9), (2637.0, 0.35)])
    return (x * np.exp(-tt / 0.12) + x2 * np.exp(-np.maximum(tt - 0.09, 0) / 0.18)) * (1 - np.exp(-tt / 0.002))


def sting():
    tt = t(2.6)
    x = np.zeros_like(tt)
    for k, f in enumerate([293.66, 369.99, 440.0, 587.33]):           # D, F#, A, D: warm and open
        off = int(0.085 * k * SR)
        u = tt[: len(tt) - off]
        tone = sum(a * np.sin(2 * math.pi * f * m * u) for m, a in [(1, 1.0), (2, 0.35), (3, 0.12), (4.01, 0.06)])
        x[off:] += tone * (1 - np.exp(-u / 0.012)) * np.exp(-u / 0.9)
    shimmer = lowpass(rng.standard_normal(len(tt)), 5000) * np.exp(-tt / 0.5) * 0.04
    return x + shimmer


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save("click", click(), 0.35)
    save("pop", pop(), 0.35)
    save("whoosh", whoosh(), 0.45)
    save("whoosh-short", whoosh(0.55), 0.35)
    save("typing", typing(), 0.3)
    save("ding", ding(), 0.4)
    save("sting", sting(), 0.6)
    print(sorted(os.listdir(OUT)))
