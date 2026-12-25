"""Generuje wszystkie dźwięki i muzykę REKT od zera (numpy), 22 kHz mono, jak na PS1.

  python synth.py            zapisuje assets/audio/*.ogg (wymaga ffmpeg)
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 22050
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "audio"))
rng = np.random.default_rng(1998)
T = lambda d: np.arange(int(d * SR)) / SR


def noise(d): return rng.uniform(-1, 1, int(d * SR))


def filt(x, lo=0.0, hi=1e9, soft=.25):
    """Filtr pasmowy w dziedzinie częstotliwości, z łagodnymi zboczami."""
    F = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    g = 1 / (1 + (f / hi) ** (2 / soft))
    if lo > 0:
        g = g / (1 + (lo / f) ** (2 / soft))
    return np.fft.irfft(F * g, len(x))


def env(n, a, d, p=1.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d) ** p


def put(dst, x, at, g=1.0):
    i = int(at * SR)
    k = min(len(x), len(dst) - i)
    if k > 0:
        dst[i:i + k] += x[:k] * g


def reverb(x, sec=1.6, wet=.35, hi=3200):
    ir = filt(noise(sec), 120, hi) * np.exp(-T(sec) / (sec * .28))
    ir /= np.sqrt((ir ** 2).sum())
    n = len(x) + len(ir)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    out = np.concatenate([x, np.zeros(len(ir))]) * (1 - wet * .4)
    return out + y * wet


def loop(x, fade):
    """Zapętlenie bez trzasku: koniec przenika w początek."""
    k = int(fade * SR)
    w = np.linspace(0, 1, k)
    y = x[:-k].copy()
    y[:k] = y[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w)
    return y


def slow(d, rate, lo=0., hi=1.):
    n = max(4, int(d * rate) + 3)
    c = rng.random(n)
    x = np.linspace(0, n - 2, int(d * SR))
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return lo + (hi - lo) * (c[i] * (1 - f) + c[i + 1] * f)


def voice(d, f0, formants, breath=.3, rough=.3):
    """Prosty syntezator krtani: piła przez formanty, do jęków zombie."""
    n = int(d * SR)
    f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f0)), f0) * (1 + .03 * (slow(d, 12) - .5) + rough * .3 * (slow(d, 45) - .5))
    ph = np.cumsum(f) / SR
    src = (2 * (ph % 1) - 1) * (1 - rough * .8 * slow(d, 30)) + breath * noise(d)
    out = np.zeros(n)
    for k in range(len(formants) - 1):
        a, b = formants[k], formants[k + 1]
        w = np.clip(1 - np.abs(np.linspace(0, len(formants) - 1, n) - k), 0, 1)
        for fr, g, bw in a:
            out += w * g * filt(src, fr - bw, fr + bw, .15)
    w = np.clip(np.linspace(0, len(formants) - 1, n) - (len(formants) - 2), 0, 1)
    for fr, g, bw in formants[-1]:
        out += w * g * filt(src, fr - bw, fr + bw, .15)
    return out


A_ = [(620, 1., 90), (1000, .6, 110), (2400, .22, 220)]
O_ = [(400, 1., 70), (760, .6, 90), (2300, .12, 220)]
U_ = [(300, 1., 60), (640, .45, 80), (2100, .08, 200)]
E_ = [(480, 1., 80), (1500, .5, 140), (2500, .3, 220)]


def step(kind):
    x = np.zeros(int(.32 * SR))
    v = rng.uniform(.9, 1.1)
    if kind == "wood":
        t = T(.3)
        body = np.sin(2 * np.pi * 105 * v * t) * np.exp(-t / .045) + .6 * np.sin(2 * np.pi * 214 * v * t) * np.exp(-t / .03)
        put(x, body, 0, .9); put(x, filt(noise(.06), 300, 1800) * env(int(.06 * SR), .001, .012), 0, 1.3); put(x, filt(noise(.05), 400, 2500) * env(int(.05 * SR), .002, .012), .07, .5)
    else:
        put(x, filt(noise(.08), 900, 4200) * env(int(.08 * SR), .001, .010), 0, 1.5); t = T(.12)
        put(x, np.sin(2 * np.pi * 88 * v * t) * np.exp(-t / .022), 0, .8); put(x, filt(noise(.10), 1500, 6000) * env(int(.1 * SR), .008, .022), .055, .55)
    return reverb(x, .5, .16)


def gunshot():
    x = np.zeros(int(.9 * SR)); t = T(.5)
    put(x, noise(.9) * env(int(.9 * SR), .0004, .035), 0, 1.6); put(x, filt(noise(.9), 60, 900) * env(int(.9 * SR), .001, .11), 0, 3.0)
    put(x, np.sin(2 * np.pi * (52 * t + 60 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .1), 0, 1.6)
    x = np.tanh(x * 2.2)
    y = reverb(x, 2.4, .5, 2200); put(y, filt(x, 100, 900), .23, .22); put(y, filt(x, 100, 600), .47, .12)
    return y


def metal_hit(fs, d, dec):
    t = T(d)
    return sum(g * np.sin(2 * np.pi * f * t + i) * np.exp(-t / (dec * g ** .3)) for i, (f, g) in enumerate(fs))


def click(f=2200, d=.012): return filt(noise(.08), f * .6, f * 1.6) * env(int(.08 * SR), .0005, d) * 2


def creak(d, a, b):
    n = int(d * SR)
    r = np.interp(np.linspace(0, 1, n), [0, .3, .7, 1], [a, b, a * 1.2, b * .7]) * (1 + .5 * (slow(d, 7) - .5))
    ph = np.cumsum(r) / SR
    p = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * slow(d, 9, .3, 1)
    k = sum(g * np.exp(-T(.06) / .012) * np.sin(2 * np.pi * f * T(.06)) for f, g in ((640, 1), (1130, .8), (1890, .5), (2900, .25)))
    m = n + len(k)
    return np.fft.irfft(np.fft.rfft(p, m) * np.fft.rfft(k, m), m)[:n] * np.sin(np.pi * np.linspace(0, 1, n)) ** .4


def row():
    """Kilka pociągnięć wiosłami."""
    x = np.zeros(int(4.6 * SR))
    for i in range(3):
        at = .2 + i * 1.35
        n = int(.8 * SR)
        put(x, filt(noise(.8), 250, 2200) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * slow(.8, 14, .3, 1), at, .9)
        put(x, creak(.6, 26, 44), at + .1, .35)
        for _ in range(7):
            put(x, click(rng.uniform(500, 1300), .02), at + .7 + rng.uniform(0, .4), rng.uniform(.05, .2))
    return reverb(x, 1.2, .2)


def bell(f=146.8, d=6.5):
    t = T(d)
    p = [(.5, .8, 5), (1, 1, 3.4), (1.19, .7, 2.6), (1.5, .4, 2.), (2., .65, 1.8), (2.51, .3, 1.1), (3.01, .25, .8), (4.17, .2, .5), (5.4, .12, .3)]
    x = sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / q) * (1 + .12 * np.sin(2 * np.pi * (.8 + r * .3) * t)) for r, g, q in p)
    put(x, click(900, .02), 0, .8)
    return reverb(x * np.minimum(1, t / .002), 3.5, .45, 1800)


def wind(d, lo, hi, rate):
    a = filt(noise(d), 120, 500) * slow(d, rate, .15, 1) + filt(noise(d), 500, 1300) * slow(d, rate * 1.4, 0, .7) ** 2
    return a * slow(d, .1, lo, hi)


def amb_port():
    d = 34
    x = wind(d, .5, 1, .3) * .7
    for i in range(12):  # fale o pale
        k = rng.uniform(1.6, 3); n = int(k * SR)
        put(x, filt(noise(k), 200, 1500) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, rng.uniform(0, d - 3), rng.uniform(.3, .75))
    for i in range(5):
        put(x, creak(rng.uniform(.6, 1.2), 14, 34), rng.uniform(0, d - 2), .10)
    t = T(4.2); h = (np.sin(2 * np.pi * 87 * t) + .7 * np.sin(2 * np.pi * 131 * t) + .4 * np.sin(2 * np.pi * 174.5 * t)) * np.clip(np.minimum(t / .5, (4.2 - t) / .9), 0, 1)
    put(x, reverb(filt(h, 0, 500), 3, .7, 700), 17, .13)  # syrena mgłowa
    return loop(x, 3)


def amb_town():
    d = 38
    x = wind(d, .4, 1, .22) * .6
    t = T(d)
    x += (np.sin(2 * np.pi * 49 * t) + .8 * np.sin(2 * np.pi * 49.6 * t) + .3 * np.sin(2 * np.pi * 73.4 * t)) * slow(d, .15, .02, .12)
    put(x, creak(1.5, 12, 26), 7, .12); put(x, creak(1.1, 20, 11), 25, .10)
    put(x, reverb(metal_hit([(310, 1), (720, .5), (1490, .3)], .9, .2), 2.5, .8, 1500), 14.5, .05)
    put(x, reverb(voice(2.4, [95, 118, 80], [U_, O_, U_], .5, .5), 3, .8, 900), 30, .06)
    for i in range(7):  # kapanie wody
        q = T(.05); put(x, reverb(np.sin(2 * np.pi * (900 * q + 9000 * q * q)) * np.exp(-q / .012), .8, .5), rng.uniform(1, d - 3), .06)
    return loop(x, 3)


def tone(f, d, a, r, kind="pad"):
    t = T(d); e = np.clip(np.minimum(t / max(a, 1e-4), (d - t) / max(r, 1e-4)), 0, 1)
    if kind == "pad":
        return sum(np.sin(2 * np.pi * f * q * t + i) * g for i, (q, g) in enumerate(((1, 1), (1.004, .8), (.997, .7), (2.003, .25), (3.01, .08)))) * e
    return sum(np.sin(2 * np.pi * f * h * t * (1 + .0002 * h * h)) * np.exp(-t * (1.1 + .75 * h)) / h ** 1.15 for h in range(1, 9)) * np.minimum(1, t / .003) * np.clip((d - t) / .2, 0, 1)


N = lambda m: 440 * 2 ** ((m - 69) / 12)


def music_title():
    """Smutne pianino nad niskim dronem, d-moll z kwintą zmniejszoną."""
    d = 51.2
    x = np.zeros(int((d + 5) * SR))
    for i, (ch, at) in enumerate((((38, 45, 53), 0), ((36, 43, 51), 12.8), ((34, 41, 50), 25.6), ((33, 44, 49), 38.4))):
        for m in ch:
            put(x, tone(N(m), 14.4, 2.5, 3.2), at, .10 if m > 40 else .17)
    mel = [(0, 69), (1.6, 74), (3.2, 77), (4.8, 76), (8, 74), (9.6, 73), (12.8, 72), (14.4, 75), (17.6, 74), (20.8, 67), (25.6, 70), (27.2, 74), (28.8, 77), (32, 81), (35.2, 80), (38.4, 73), (40, 76), (43.2, 74), (44.8, 68), (46.4, 69)]
    p = np.zeros_like(x)
    for at, m in mel:
        put(p, tone(N(m), 4, 0, 0, "piano"), at, .30); put(p, tone(N(m - 12), 4, 0, 0, "piano"), at + .012, .12)
    p = filt(p, 0, 2600) * (1 + .05 * np.sin(2 * np.pi * .7 * np.arange(len(p)) / SR))
    x = x + reverb(p, 3.2, .55, 2000)[:len(x)] + filt(noise(len(x) / SR), 1800, 5200)[:len(x)] * .006
    return loop(x[:int((d + 3) * SR)], 3)


def amb_room():
    """Ogień w piecyku, tykanie zegara i wiatr za ścianą."""
    d = 24.0
    x = filt(wind(d + 3, .4, 1, .25), 0, 320) * .55 + filt(noise(d + 3), 60, 420) * slow(d + 3, 5, .05, .16)
    for _ in range(150):
        n = int(.05 * SR)
        put(x, filt(noise(.05), rng.uniform(700, 2000), 6500) * env(n, .0005, rng.uniform(.002, .009)), rng.uniform(0, d + 2.8), rng.uniform(.05, .5) ** 1.6)
    put(x, creak(1.3, 13, 24), 9.5, .10)
    x = loop(x, 3)
    for i in range(int(d)):
        put(x, filt(click(2900 if i % 2 else 2500, .004), 1200, 5200), i + .2, .16)
    return x


def door_open():
    """Klamka, skrzypienie zawiasów."""
    x = np.zeros(int(2.4 * SR))
    put(x, metal_hit([(420, 1), (980, .6), (2100, .4)], .2, .03), .05, .5); put(x, click(1500, .02), .16, .9)
    put(x, creak(1.5, 16, 52), .35, .9); put(x, filt(noise(1.2), 80, 400) * np.hanning(int(1.2 * SR)), .5, .12)
    return reverb(x, 1.0, .25)


def door_shut():
    x = np.zeros(int(1.0 * SR)); q = T(.4)
    put(x, np.sin(2 * np.pi * (70 * q + 1.2 * (1 - np.exp(-q / .02)))) * np.exp(-q / .06), .02, 1.3); put(x, filt(noise(.25), 100, 1600) * env(int(.25 * SR), .001, .035), .02, 1.2)
    put(x, metal_hit([(460, 1), (1130, .6), (2400, .4)], .25, .035), .07, .35)
    return reverb(x, .8, .3)


def trunk_open():
    x = np.zeros(int(1.5 * SR))
    put(x, metal_hit([(700, 1), (1650, .6), (3100, .4)], .2, .03), .02, .6); put(x, creak(.9, 22, 60), .18, .7)
    put(x, thud(), 1.0, .25)
    return reverb(x, .6, .2)


def trunk_shut():
    x = np.zeros(int(.9 * SR)); put(x, thud(), 0, .9); put(x, metal_hit([(700, 1), (1650, .6), (3100, .4)], .2, .03), .06, .35)
    return reverb(x, .6, .2)


def bed_creak():
    x = np.zeros(int(1.8 * SR)); put(x, creak(.7, 30, 70), .05, .5); put(x, creak(.6, 40, 24), .8, .4)
    put(x, filt(noise(1.2), 300, 2600) * np.hanning(int(1.2 * SR)) ** 2, .1, .5)
    return x


def saved():
    """Dwa miękkie dźwięki po udanym zapisie."""
    x = np.zeros(int(2.4 * SR))
    for m, at in ((65, 0), (72, .16), (77, .34), (81, .52)):
        put(x, tone(N(m), 1.7, 0, 0, "piano"), at, .4)
    return reverb(filt(x, 0, 2600), 2.0, .45)


def music_danger():
    d = 16.0; x = np.zeros(int((d + 2) * SR)); t = np.arange(len(x)) / SR
    x += (np.sin(2 * np.pi * 41.2 * t) + .7 * np.sin(2 * np.pi * 43.7 * t)) * .22
    for b in np.arange(0, d + 1.9, 1.0):
        q = T(.4); h = np.sin(2 * np.pi * (46 * q + 1.6 * (1 - np.exp(-q / .03)))) * np.exp(-q / .1)
        put(x, h, b, .8); put(x, h, b + .28, .5)
    for i, (m, at) in enumerate(((62, 0), (63, 2), (68, 4), (67, 7), (62, 8), (63, 10), (69, 12), (68, 14))):
        s = T(4); f = N(m) * (1 + .006 * np.sin(2 * np.pi * 5.5 * s))
        saw = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 2 * ((np.cumsum(f * 1.007) / SR) % 1) - 1
        put(x, filt(saw, 200, 1900) * np.clip(np.minimum(s / .8, (4 - s) / 1.4), 0, 1), at, .055)
    return loop(reverb(x, 1.6, .3)[:int((d + 1) * SR)], 1)


def sting():
    x = np.zeros(int(2.6 * SR))
    for m in (50, 56, 62, 63, 69, 75, 76):
        s = T(2.4); f = N(m) * (1 + .012 * np.sin(2 * np.pi * 6.5 * s) + .03 * np.exp(-s / .05))
        put(x, filt(2 * ((np.cumsum(f) / SR) % 1) - 1, 150, 3500) * np.exp(-s / .7) * np.minimum(1, s / .01), 0, .16)
    q = T(1.5); put(x, np.sin(2 * np.pi * 36 * q) * np.exp(-q / .5), 0, .8)
    return reverb(x, 2.4, .45)


def bite():
    x = np.zeros(int(.6 * SR))
    for i in range(7):
        put(x, filt(noise(.12), 300, 2300) * env(int(.12 * SR), .004, .022), .03 + i * .055 + rng.uniform(0, .02), rng.uniform(.5, 1.2))
    return x


def impact():
    """Kula wchodzi w ciało: głuche plaśnięcie."""
    x = np.zeros(int(.3 * SR)); q = T(.12)
    put(x, np.sin(2 * np.pi * (95 * q + 1.5 * (1 - np.exp(-q / .015)))) * np.exp(-q / .03), 0, 1.2)
    put(x, filt(noise(.12), 250, 2600) * env(int(.12 * SR), .001, .018), 0, 1.1); put(x, filt(noise(.15), 400, 3200) * env(int(.15 * SR), .01, .03), .035, .5)
    return x


def rip():
    """Trzask kości i darcie mięsa."""
    x = np.zeros(int(.9 * SR))
    for at, k in ((.0, 1.3), (.035, .9), (.06, 1.1)):
        put(x, click(900 + 500 * k, .012), at, k); put(x, filt(noise(.05), 500, 5000) * env(int(.05 * SR), .001, .008), at, k)
    for i in range(16):
        put(x, filt(noise(.09), 350, 3000 - 90 * i) * env(int(.09 * SR), .003, .02), .07 + i * .026 + rng.uniform(0, .012), rng.uniform(.35, .9) * (1 - i / 24))
    put(x, filt(noise(.3), 90, 700) * env(int(.3 * SR), .004, .07), .05, 1.0)
    return x


def thud():
    x = np.zeros(int(.6 * SR)); q = T(.4)
    put(x, np.sin(2 * np.pi * (58 * q + 1.2 * (1 - np.exp(-q / .03)))) * np.exp(-q / .07), 0, 1.4); put(x, filt(noise(.3), 80, 900) * env(int(.3 * SR), .002, .05), 0, 1.3); put(x, filt(noise(.3), 80, 1400) * env(int(.3 * SR), .002, .04), .12, .6)
    return x


def reload():
    x = np.zeros(int(1.6 * SR))
    for f, d, at in ((1700, .02, .1), (2600, .012, .45), (2400, .012, .7), (2700, .012, .95), (1500, .025, 1.3)):
        put(x, click(f, d), at)
    return x


def breath(inhale, exhale, gap, tone=0.0, pitch=112):
    """Jeden oddech: szelest wdechu, potem cieplejszy wydech. tone: ile w wydechu słychać głosu, jak u rannego."""
    x = np.zeros(int((inhale + gap + exhale + .08) * SR)); v = rng.uniform(.92, 1.08)
    hump = lambda d, peak: np.interp(np.linspace(0, 1, int(d * SR)), [0, peak * .5, peak, .5 + peak * .5, 1], [0, .6, 1, .45, 0]) ** 1.3
    n = noise(inhale)
    put(x, (filt(n, 1300 * v, 2300 * v, .4) + .5 * filt(n, 2600 * v, 4600 * v, .4)) * hump(inhale, .6), 0, .55)
    n = noise(exhale)
    out = 1.5 * filt(n, 420 * v, 900 * v, .3) + filt(n, 1000 * v, 1700 * v, .3) + .35 * filt(n, 2300 * v, 3600 * v, .4)
    if tone:
        out = out + tone * voice(exhale, [pitch * v, pitch * 1.12 * v, pitch * .8 * v], [O_, A_, O_], .5, .5)[:len(out)]
    put(x, out * hump(exhale, .22), inhale + gap)
    return reverb(x, .35, .10)


def swing():
    """Ostrze tnie powietrze."""
    n = int(.26 * SR); k = np.linspace(0, 1, n)
    w = noise(.26)
    return (filt(w, 500, 1500) * (1 - k) + filt(w, 1400, 4200) * k) * np.sin(np.pi * k ** .8) ** 3


def stab():
    """Klinga wchodzi w mięso i wychodzi."""
    x = np.zeros(int(.42 * SR))
    put(x, filt(noise(.05), 1500, 6000) * env(int(.05 * SR), .001, .008), 0, .7)
    put(x, filt(noise(.12), 220, 1900) * env(int(.12 * SR), .002, .025), .008, 1.4)
    for i in range(5):
        put(x, filt(noise(.06), 500, 3000) * env(int(.06 * SR), .004, .014), .12 + i * .028, rng.uniform(.25, .6))
    return x


def shotgun():
    """Obie lufy naraz: niżej, dłużej i szerzej niż rewolwer."""
    x = np.zeros(int(1.3 * SR)); t = T(.8)
    for at in (0, .011):
        put(x, noise(1.2) * env(int(1.2 * SR), .0004, .05), at, 1.5); put(x, filt(noise(1.2), 45, 650) * env(int(1.2 * SR), .001, .17), at, 3.6)
    put(x, np.sin(2 * np.pi * (38 * t + 70 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .17), 0, 2.4)
    x = np.tanh(x * 2.6)
    y = reverb(x, 3.0, .6, 1700); put(y, filt(x, 70, 700), .27, .30); put(y, filt(x, 70, 450), .55, .18)
    return y


def latch(k=1.0):
    x = np.zeros(int(.3 * SR)); q = T(.1)
    put(x, click(1500 * k, .012), 0, 1.0); put(x, metal_hit([(640 * k, 1), (1480 * k, .7), (2900 * k, .4)], .22, .025), .004, .55); put(x, np.sin(2 * np.pi * 150 * k * q) * np.exp(-q / .02), .004, .8)
    return x


def shell_in():
    x = np.zeros(int(.2 * SR))
    put(x, filt(noise(.09), 700, 2600) * env(int(.09 * SR), .02, .02), 0, .8); put(x, click(1900, .008), .075, .9); put(x, metal_hit([(1250, 1), (2700, .5)], .1, .012), .075, .3)
    return x


def break_reload():
    """Złamanie luf, dwie łuski na ziemi, dwa nowe naboje i zatrzask. Zgrane z animacją long_reload."""
    x = np.zeros(int(2.3 * SR))
    put(x, latch(.9), .30, .9); put(x, creak(.12, 60, 90), .32, .25)
    for at in (.86, .97, 1.09, 1.18):
        put(x, filt(metal_hit([(1700 * rng.uniform(.9, 1.1), 1), (3300, .4)], .1, .012), 500, 5000), at, .22); put(x, click(900, .01), at, .3)
    put(x, shell_in(), 1.24, .9); put(x, shell_in(), 1.46, .9)
    put(x, latch(.72), 1.84, 1.35); put(x, thud(), 1.84, .18)
    return reverb(x, .5, .14)


def draw():
    x = np.zeros(int(.4 * SR))
    put(x, filt(noise(.18), 500, 2800) * np.hanning(int(.18 * SR)), 0, .8); put(x, click(1700, .01), .20, .8); put(x, metal_hit([(900, 1), (2100, .5)], .12, .015), .20, .25)
    return x


def pencil():
    """Kilka pociągnięć ołówkiem po papierze."""
    x = np.zeros(int(.85 * SR))
    for at, d in ((0, .16), (.21, .20), (.46, .13), (.63, .15)):
        n = int(d * SR); k = np.linspace(0, 1, n)
        put(x, filt(noise(d), 1700, 5200) * np.sin(np.pi * k) ** .7 * (.6 + .4 * np.abs(np.sin(2 * np.pi * 46 * k * d / .15))), at, rng.uniform(.6, 1.0))
    return x


def amb_house():
    """Pusty dom: wiatr w kominie, trzeszczące deski i kroki kogoś, kogo nie widać."""
    d = 28.0
    x = filt(wind(d + 3, .35, 1, .2), 0, 260) * .7 + filt(noise(d + 3), 900, 2600) * slow(d + 3, .5, 0, .012)
    t = np.arange(len(x)) / SR
    x += np.sin(2 * np.pi * 55 * t) * .030 * slow(d + 3, .15) + np.sin(2 * np.pi * 58.3 * t) * .022 * slow(d + 3, .2)
    for at, a, b, g in ((3.2, 14, 27, .16), (11.0, 20, 12, .12), (18.4, 11, 22, .18), (24.3, 26, 40, .08)):
        put(x, creak(1.4, a, b), at, g)
    for at in (13.0, 13.9, 14.9, 16.1):
        put(x, filt(thud(), 0, 240), at, .20)
    return loop(reverb(x, 1.4, .3)[:int((d + 2.5) * SR)], 2.5)


def amb_church():
    """Kamień, przeciąg i organy, na których ktoś trzyma jeden akord."""
    d = 32.0
    x = filt(wind(d + 3, .3, .9, .12), 80, 520) * .35
    t = np.arange(len(x)) / SR
    for m, g in ((38, .10), (45, .05), (50, .06), (51, .035), (57, .028)):
        x += sum(np.sin(2 * np.pi * N(m) * h * t + h) / h ** 1.6 for h in (1, 2, 3, 4, 6)) * g * slow(d + 3, .22, .25, 1)
    x = filt(x, 0, 1500)
    for at in (6.0, 15.5, 25.0):
        put(x, creak(1.1, 12, 20), at, .08)
    return loop(reverb(x, 4.0, .5, 1800)[:int((d + 2.5) * SR)], 2.5)


def amb_mine():
    """Wyrobisko: powolny oddech, bicie serca i kapanie."""
    d = 24.0
    x = np.zeros(int((d + 3) * SR))
    for i in range(5):
        n = int(5.2 * SR)
        shape = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
        put(x, filt(noise(5.2), 60, 420 if i % 2 else 300) * shape, i * 5.4, 1.1 if i % 2 else .8)
        put(x, voice(3.0, [46, 38], [[(210, 1, 90), (420, .5, 120)]] * 2, .6, .6)[:int(3.0 * SR)] * np.hanning(int(3.0 * SR)), i * 5.4 + 1.0, .10)
    for b in np.arange(0, d + 2.4, 1.5):
        q = T(.5); h = np.sin(2 * np.pi * (38 * q + 1.2 * (1 - np.exp(-q / .04)))) * np.exp(-q / .12)
        put(x, h, b, .6); put(x, h, b + .34, .38)
    for _ in range(12):
        q = T(.12); f = rng.uniform(900, 1900)
        put(x, np.sin(2 * np.pi * (f * q + 900 * q * q)) * np.exp(-q / .025), rng.uniform(0, d), rng.uniform(.02, .06))
    return loop(reverb(x, 3.0, .4, 1500)[:int((d + 2) * SR)], 2)


def unlock():
    x = np.zeros(int(1.3 * SR))
    for at, f in ((.02, 1), (.16, 1.15), (.24, .95)):
        put(x, metal_hit([(900 * f, 1), (2300 * f, .6), (4100 * f, .3)], .15, .018), at, .35)
    put(x, metal_hit([(380, 1), (900, .8), (2000, .5)], .25, .04), .62, .9); put(x, click(1200, .02), .62, 1.0)
    return reverb(x, .7, .25)


def pry():
    """Łom: napięcie, trzask i odskakująca deska."""
    x = np.zeros(int(2.4 * SR))
    put(x, creak(1.1, 18, 60), .05, .8); put(x, filt(noise(.9), 200, 1400) * np.linspace(0, 1, int(.9 * SR)) ** 3, .2, .4)
    for at in (1.10, 1.17, 1.31):
        put(x, filt(noise(.12), 500, 5200) * env(int(.12 * SR), .0006, .018), at, 1.0)
    put(x, thud(), 1.55, .7); put(x, metal_hit([(610, 1), (1500, .6), (2900, .4)], .4, .07), 1.5, .3)
    return reverb(x, 1.0, .25)


def slab():
    """Kamienna płyta przesuwa się po posadzce."""
    d = 3.4; x = filt(noise(d), 50, 700) * slow(d, 16, .1, 1) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** .5
    x += filt(noise(d), 900, 2600) * slow(d, 24, 0, .25) * np.sin(np.pi * np.linspace(0, 1, int(d * SR)))
    x = np.concatenate([x, np.zeros(int(1.2 * SR))]); put(x, thud(), 3.2, 1.3); put(x, filt(thud(), 0, 120), 3.24, 1.6)
    return reverb(x, 2.6, .4, 1600)


def glass():
    x = np.zeros(int(2.0 * SR)); put(x, filt(noise(.3), 1500, 9000) * env(int(.3 * SR), .0005, .05), .02, 1.0); put(x, thud(), .02, .6)
    for _ in range(46):
        f = rng.uniform(2200, 7800); q = T(.25)
        put(x, np.sin(2 * np.pi * f * q) * np.exp(-q / rng.uniform(.012, .05)), .03 + rng.exponential(.28), rng.uniform(.04, .22))
    return reverb(x, 1.0, .25)


def tick(): return reverb(np.concatenate([filt(click(2700, .006), 900, 5200) + .5 * filt(click(700, .02), 200, 1500), np.zeros(int(.2 * SR))]), .5, .2)


def chime():
    """Zegar szafkowy bije trzy razy."""
    x = np.zeros(int(6.5 * SR))
    for i in range(3):
        t = T(3.4)
        put(x, sum(g * np.sin(2 * np.pi * 392 * r * t) * np.exp(-t / q) for r, g, q in ((.5, .4, 1.6), (1, 1, 1.3), (2.76, .5, .6), (5.4, .2, .25))) * np.minimum(1, t / .002), .05 + i * 1.25, .6)
        put(x, click(1500, .01), .05 + i * 1.25, .5)
    return reverb(x, 1.8, .35, 2600)


def roar():
    """To, co było pod solą."""
    d = 4.6; n = int(d * SR); e = np.interp(np.linspace(0, 1, n), [0, .06, .35, .7, 1], [0, 1, .85, .5, 0])
    x = voice(d, [52, 88, 74, 58, 34], [[(260, 1, 110), (610, .8, 170), (1250, .5, 260)], [(420, 1, 140), (900, .8, 200), (1600, .5, 300)], [(220, 1, 90), (520, .6, 140), (1100, .3, 240)]], .5, .9)[:n] * e
    x += voice(d, [37, 57, 43, 26], [[(170, 1, 80), (430, .7, 140)]] * 2, .5, .9)[:n] * e
    x += filt(noise(d), 30, 260) * e * .5
    return reverb(np.concatenate([x, np.zeros(SR)]), 3.4, .5, 2200)


SOUNDS = {
    "amb_house": (amb_house, .45), "amb_church": (amb_church, .5), "amb_mine": (amb_mine, .6), "unlock": (unlock, .6), "pry": (pry, .75), "slab": (slab, .8),
    "glass": (glass, .75), "tick": (tick, .5), "chime": (chime, .6), "roar": (roar, .95),
    **{"step_wood%d" % i: (lambda: step("wood"), .5) for i in (1, 2, 3)}, **{"step_stone%d" % i: (lambda: step("stone"), .5) for i in (1, 2, 3)},
    "gunshot": (gunshot, .97), "empty": (lambda: click(2600), .4), "bite": (bite, .7), "thud": (thud, .8), "impact": (impact, .7), "rip": (rip, .85), "bell": (bell, .85), "sting": (sting, .8),
    "reload": (reload, .5), "long_reload": (break_reload, .6), "shells_in": (lambda: np.concatenate([latch(.9)[:int(.25 * SR)], shell_in(), shell_in(), latch(.72)]), .5), "shotgun": (shotgun, .98),
    "swing": (swing, .5), "stab": (stab, .75), "draw": (draw, .45), "pencil": (pencil, .4),
    **{"pant%d" % (i + 1): (lambda q=q: breath(*q), .5) for i, q in enumerate(((.30, .36, .03), (.27, .40, .02), (.33, .33, .04)))},
    **{"wheeze%d" % (i + 1): (lambda q=q: breath(*q), .5) for i, q in enumerate(((.62, .80, .10, .30, 108), (.55, .95, .08, .42, 98), (.70, .70, .14, .24, 118)))},
    "locked": (lambda: reverb(np.concatenate([metal_hit([(380, 1), (860, .6), (1900, .4)], .13, .04)] * 3 + [np.zeros(2000)]), .8, .3), .6),
    "ui_move": (lambda: tone(660, .06, .002, .05), .25), "ui_ok": (lambda: np.concatenate([tone(440, .07, .002, .03), tone(880, .16, .002, .14)]), .3), "ui_back": (lambda: np.concatenate([tone(520, .07, .002, .03), tone(300, .14, .002, .12)]), .3),
    "text": (lambda: click(1400, .004), .12), "pickup": (lambda: reverb(np.concatenate([tone(587, .09, .003, .05), tone(880, .3, .003, .26)]), .8, .3), .4),
    "zombie_idle1": (lambda: reverb(voice(1.9, [92, 118, 104, 74], [U_, O_, A_, U_], .35, .5), .7, .2), .6), "zombie_idle2": (lambda: reverb(voice(2.3, [80, 88, 126, 70], [O_, U_, O_, U_], .5, .6), .7, .2), .6),
    "zombie_attack": (lambda: reverb(voice(1.2, [120, 185, 150, 96], [O_, A_, E_, A_], .5, .8), .7, .2), .85), "zombie_scream": (lambda: reverb(voice(1.05, [210, 420, 455, 300, 170], [E_, A_, A_, E_, O_], .7, .95), .8, .28), .95), "zombie_hit": (lambda: voice(.55, [170, 140, 90], [E_, A_, O_], .5, .8), .8), "zombie_death": (lambda: reverb(voice(2.1, [165, 150, 96, 58], [A_, A_, O_, U_], .6, .9), .8, .25), .85),
    "hero_hurt": (lambda: voice(.42, [175, 205, 130], [A_, E_, A_], .3, .25), .75), "hero_death": (lambda: reverb(voice(1.5, [200, 170, 120, 84], [A_, A_, O_, U_], .4, .4), .8, .2), .8),
    "row": (row, .6),
    "amb_port": (amb_port, .5), "amb_town": (amb_town, .5), "music_title": (music_title, .7), "music_danger": (music_danger, .6),
    "amb_room": (amb_room, .4), "door_open": (door_open, .6), "door_shut": (door_shut, .75),
    "trunk_open": (trunk_open, .55), "trunk_shut": (trunk_shut, .6), "bed": (bed_creak, .5), "saved": (saved, .4),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, peak) in SOUNDS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        x = fn()
        assert np.isfinite(x).all(), name
        x = x / (np.abs(x).max() + 1e-9) * peak
        if not name.startswith(("amb", "music")):
            k = min(len(x), 400); x[-k:] *= np.linspace(1, 0, k)
        tmp = "/tmp/_%s.wav" % name
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, name + ".ogg")], check=True)
        os.remove(tmp)


main()
