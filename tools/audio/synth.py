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


def thunder():
    """Grzmot nad zatoką: suchy trzask, a po nim długie toczenie się po niebie."""
    x = np.zeros(int(6.5 * SR))
    for at, g in ((0, 1.0), (.07, .6), (.16, .8), (.31, .45)):
        put(x, filt(noise(.5), 200, 3800) * env(int(.5 * SR), .003, .07), at, g * 1.3)
    roll = filt(noise(6.5), 22, 170) * slow(6.5, 3.2, .15, 1) * env(int(6.5 * SR), .12, 1.7)
    return np.tanh(reverb(x, 3.0, .6, 1400)[:len(x)] * .8 + roll * 7)


def menu_tick(k=1.0, low=0.0):
    """Ruch w menu: stuknięcie metalu o metal, przy wyborze z głuchym uderzeniem."""
    x = np.zeros(int(.34 * SR)); t = T(.3)
    put(x, metal_hit([(1450 * k, .5), (2310 * k, .35), (3870 * k, .2)], .2, .016), 0, .7)
    put(x, filt(noise(.05), 900, 5200) * env(int(.05 * SR), .0008, .008), 0, .6)
    put(x, np.sin(2 * np.pi * 92 * k * t) * np.exp(-t / .055), .004, low)
    return x


def page():
    """Przewrócona kartka."""
    x = filt(noise(.42), 1400, 7000) * slow(.42, 38, .15, 1) * env(int(.42 * SR), .09, .10)
    put(x, filt(noise(.08), 700, 4200) * env(int(.08 * SR), .001, .014), .24, .8)
    return x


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


def amb_storm():
    """Sztorm na ekran tytułowy: wycie wichru, ulewa, fale o pale i skrzypiąca latarnia."""
    d = 27
    x = filt(noise(d), 30, 260) * slow(d, .45, .35, 1) * 5.0
    for lo, hi, rate, g in ((330, 430, .55, 2.6), (560, 680, .8, 1.8), (900, 1060, 1.1, .9)):  # wycie w linach i szczelinach
        x += filt(noise(d), lo, hi, .08) * slow(d, rate, 0, 1) ** 2.2 * g
    x += filt(noise(d), 1500, 7500) * slow(d, .7, .55, 1) * .34
    for _ in range(13):
        k = rng.uniform(1.4, 2.8); n = int(k * SR)
        put(x, filt(noise(k), 90, 1300) * np.sin(np.pi * np.linspace(0, 1, n) ** .6) ** 2, rng.uniform(0, d - 3), rng.uniform(.7, 1.5))
    for i in range(9):
        put(x, creak(rng.uniform(.5, 1.1), 16, 40), i * 2.7 + rng.uniform(0, .9), .16)
        put(x, metal_hit([(820, 1), (1370, .6), (2650, .3)], .5, .09), i * 2.7 + rng.uniform(.3, 1.6), .06)
    return loop(np.tanh(x * .55), 3)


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
    """Bęben wychyla się na bok, sześć łusek sypie się na ziemię, trzy razy naboje wchodzą do komór i bęben wraca. Zgrane z animacją reload."""
    x = np.zeros(int(2.7 * SR))
    put(x, click(1700, .02), .32, .8); put(x, metal_hit([(980, 1), (2300, .6)], .15, .02), .36, .35)
    for i in range(6):
        at = .74 + rng.uniform(0, .26)
        put(x, metal_hit([(2300 * rng.uniform(.9, 1.15), 1), (4700, .5), (7100, .25)], .16, .022), at, rng.uniform(.10, .2)); put(x, click(2600, .004), at, .12)
    for at in (1.20, 1.50, 1.80):
        put(x, filt(noise(.05), 1200, 4200) * env(int(.05 * SR), .012, .012), at, .25); put(x, click(2300 * rng.uniform(.95, 1.06), .009), at + .035, .75)
    for i in range(5):
        put(x, click(3100, .003), 1.98 + i * .022, .16)  # bęben przekręca się o kilka ząbków
    put(x, click(1350, .024), 2.14, 1.1); put(x, metal_hit([(760, 1), (1850, .6), (3400, .3)], .2, .025), 2.145, .5)
    return reverb(x, .5, .12)


# pole przekroju gardła i ust od krtani do warg, w cm2: szeroko otwarte "ha", rozluźnione "he" i wdech przez usta
HA = (.9, .7, 1.0, 1.6, 1.5, 1.3, 1.3, 1.5, 1.9, 2.6, 3.4, 4.4, 5.4, 6.4, 7.2, 7.6, 7.8, 7.6, 7.0, 6.4, 5.8, 5.4)
HE = (.9, .8, 1.2, 2.2, 2.6, 2.7, 2.7, 2.7, 2.8, 2.9, 3.0, 3.2, 3.4, 3.6, 3.8, 3.8, 3.7, 3.5, 3.2, 2.9, 2.6, 2.4)
IN = (1.2, 1.3, 1.9, 3.0, 3.6, 3.7, 3.5, 3.1, 2.7, 2.3, 2.0, 1.9, 2.0, 2.3, 2.8, 3.3, 3.8, 4.2, 4.3, 4.2, 4.0, 3.8)


def hiss(n):
    """Szum przepływu w krtani: im wyżej, tym ciszej, inaczej oddech syczy."""
    F = np.fft.rfft(rng.normal(0, 1, n)); q = np.fft.rfftfreq(n, .5 / SR)
    x = np.fft.irfft(F / (1 + (q / 750) ** 2) ** .85, n)
    return x / x.std()


def tract(air, buzz, shapes, open_=.45):
    """Powietrze płynące przez gardło i usta, policzone odcinek po odcinku (rura o zmiennym przekroju, 44,1 kHz).

    air: siła szumu w krtani, buzz: drgania strun głosowych, shapes: kolejne kształty ust, open_: ile fali odbija się od krtani.
    To rezonans gardła sprawia, że szum brzmi jak człowiek, a nie jak miotła.
    """
    n, m = len(air), len(HA)
    A = np.array(shapes, float); src = air * hiss(n) + buzz
    R, L, out, lip, k = np.zeros(m), np.zeros(m), np.zeros(n), 0.0, None
    for i in range(n):
        if i % 128 == 0:
            p = i / n * (len(A) - 1); j = int(p); p -= j
            a = A[j] * (1 - p) + A[min(j + 1, len(A) - 1)] * p
            k = (a[:-1] - a[1:]) / (a[:-1] + a[1:])
        w = k * (R[:-1] + L[1:])
        r, l = np.empty(m), np.empty(m)
        r[1:] = R[:-1] - w; l[:-1] = L[1:] + w
        lip += .55 * (R[-1] - lip)                    # wysokie tony uciekają z ust, niskie się odbijają
        r[0] = L[0] * open_ + src[i]; l[-1] = -.88 * lip
        R, L = r * .996, l * .996
        out[i] = R[-1] - .88 * lip * .5
    return np.diff(out, prepend=0) + .10 * out


def breath(inhale, exhale, gap, strain=0.0, pitch=112, shake=0.0):
    """Zdyszany mężczyzna: krótki wdech przez usta i mocniejsze, ciepłe "hah". strain: ile w wydechu głosu, shake: drżenie rannego."""
    F = 2 * SR; v = rng.uniform(.95, 1.05)
    ramp = lambda d, t, g: np.interp(np.linspace(0, 1, int(d * F)), t, g)
    wobble = lambda d: 1 + (.35 + shake) * (np.repeat(slow(d, 22), 2)[:int(d * F)] - .5) + .25 * (np.repeat(slow(d, 70), 2)[:int(d * F)] - .5)
    fit = lambda x, d: np.pad(x, (0, max(0, int(d * F) - len(x))), "edge")
    a = ramp(inhale, [0, .25, .7, .9, 1], [0, .35, .8, 1, 0]) * fit(wobble(inhale), inhale)
    up = tract(a, np.zeros(len(a)), (HE, IN, IN), .45)
    a = ramp(exhale, [0, .06, .16, .4, .75, 1], [0, .8, 1, .55, .18, 0]) * fit(wobble(exhale), exhale)
    # struny głosowe tylko się muskają na początku wydechu i zaraz rozchodzą
    f = ramp(exhale, [0, .12, .5, 1], [pitch * 1.05 * v, pitch * 1.18 * v, pitch * .92 * v, pitch * .75 * v]) * (1 + .03 * rng.normal(0, 1, len(a)).cumsum() / np.sqrt(np.arange(len(a)) + 400))
    ph = np.cumsum(f) / F % 1
    flow = np.where(ph < .5, .5 - .5 * np.cos(np.pi * ph / .5), np.where(ph < .66, np.cos(np.pi * (ph - .5) / .32), 0))
    pulse = np.diff(flow, prepend=0) * F / f / 6
    pulse = np.convolve(pulse, np.hanning(60) / 30, "same")  # głos przydechowy, bez brzęczenia
    touch = ramp(exhale, [0, .04, .15, .4, .65, 1], [0, .8, 1, .5, .08, 0])
    down = tract(a * (1 - .6 * strain * (flow == 0)), pulse * touch * strain * 9, (HE, HA, HA, HE, HE), .62)
    x = np.zeros(int((inhale + gap + exhale + .05) * F))
    up, down = up / np.sqrt((up ** 2).mean()), down / np.sqrt((down ** 2).mean())
    x[:len(up)] += .42 * up
    i = int((inhale + gap) * F); x[i:i + len(down)] += down
    # taśma i konsola: bez basowego dudnienia i bez szelestu na górze, potem 22 kHz
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / F) + 1e-6
    X *= 1 / (1 + (110 / q) ** 4) / (1 + (q / 3600) ** 4)
    x = np.fft.irfft(X, len(x))[::2]
    return reverb(np.tanh(x / (np.abs(x).max() + 1e-9) * 1.6), .3, .08)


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


def heave():
    """Ciężka rura idzie szerokim łukiem: niżej i dłużej niż nóż."""
    n = int(.40 * SR); k = np.linspace(0, 1, n); w = noise(.40)
    e = np.exp(-((k - .55) / .19) ** 2)
    return (filt(w, 180, 620) * (1 - .5 * k) * 1.5 + filt(w, 500, 1700, .4) * k) * e


RING = [(412, 1), (1118, .75), (2160, .5), (3490, .3), (5080, .18)]  # tak dzwoni swobodna rura tej długości


def club(k):
    """Rura trafia w ciało: głuche uderzenie, chrupnięcie i krótki, przyduszony dźwięk metalu."""
    x = np.zeros(int(.6 * SR)); t = T(.3)
    put(x, np.sin(2 * np.pi * (74 * k * t + 46 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .045), 0, .75)
    put(x, filt(noise(.16), 260, 2200) * env(int(.16 * SR), .001, .022), 0, 3.2)
    for i in range(4):
        put(x, click(rng.uniform(900, 1900), .005), .008 + i * rng.uniform(.007, .013), rng.uniform(.25, .6))
    put(x, metal_hit([(f * k, g) for f, g in RING], .4, .06), .001, .45)
    return reverb(np.tanh(x * 1.3), .5, .12)


def clang():
    """Rura odbija się od muru i dzwoni."""
    x = np.zeros(int(1.3 * SR))
    put(x, filt(noise(.05), 900, 6000) * env(int(.05 * SR), .0005, .008), 0, 1.0); put(x, metal_hit(RING, 1.2, .30), 0, .55); put(x, metal_hit([(f * 1.007, g) for f, g in RING], 1.0, .22), .002, .35)
    put(x, metal_hit(RING, .5, .06), .115, .22)
    return reverb(x, 1.3, .3)


def snout(d, f0, rough, nasal=1.0, bright=1.0):
    """Głos świni: chrapliwy, przez nos, z podniebieniem, które klapie w oddechu."""
    n = int(d * SR); k = np.linspace(0, 1, n)
    f = np.interp(k, np.linspace(0, 1, len(f0)), f0) * (1 + .05 * (slow(d, 25) - .5)) * (1 + rough * .5 * (slow(d, 90) - .5))
    ph = np.cumsum(f) / SR
    src = (2 * (ph % 1) - 1) ** 3 + .5 * np.sin(2 * np.pi * ph * .5) * rough + noise(d) * (.25 + .5 * rough)
    src *= 1 - rough * .75 * (np.sin(2 * np.pi * np.cumsum(28 + 10 * slow(d, 9)) / SR) > .1)
    out = 1.2 * filt(src, 260, 620, .2) * nasal + .9 * filt(src, 950, 1500, .2) + .6 * bright * filt(src, 2300, 3300, .2) + .25 * bright * filt(src, 3800, 5200, .3)
    return np.tanh(out * 2.2)


def pig_grunt(a, b):
    x = np.zeros(int(1.0 * SR)); at = 0.0
    for i in range(rng.integers(2, 4)):
        d = rng.uniform(.13, .24); g = snout(d, [a, a * 1.25, b], .95)
        put(x, g * np.sin(np.pi * np.linspace(0, 1, len(g)) ** .6) ** 1.2, at, rng.uniform(.7, 1)); at += d + rng.uniform(.03, .10)
    return reverb(x, .5, .14)


def pig_snort():
    """Zapowiedź szarży: dwa parsknięcia przez ryj."""
    x = np.zeros(int(.9 * SR))
    for at, d in ((0, .20), (.30, .30)):
        n = noise(d); fl = .5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(46, 30, len(n))) / SR))
        put(x, (filt(n, 500, 1900) * 1.4 + filt(n, 2400, 5000) * .6) * (.35 + .65 * fl) * np.sin(np.pi * np.linspace(0, 1, len(n)) ** .5), at, 1.0)
        put(x, snout(d, [70, 88, 60], 1.0) * .5 * np.sin(np.pi * np.linspace(0, 1, int(d * SR))), at)
    return reverb(x, .6, .15)


def pig_squeal(d, f):
    x = snout(d, f, .55, .5, 1.6); y = snout(d, [q * .503 for q in f], .9)
    e = np.interp(np.linspace(0, 1, len(x)), [0, .06, .7, 1], [0, 1, .85, 0])
    return reverb((x + .5 * y) * e, 1.2, .3)


def mute_air(d, shape, bands, rattle=0.0):
    """Samo powietrze przepchnięte przez gardło, które nie umie już wydać głosu. shape: głośność w czasie, bands: środki pasm na początku i na końcu."""
    n = int(d * SR); k = np.linspace(0, 1, n); x = np.zeros(n)
    for a, b, g in bands:  # pasmo wędruje, więc przejście składa się z kilku nakładających się kawałków
        for i in range(8):
            f = a + (b - a) * i / 7
            x += g * filt(noise(d)[:n], f * .82, f * 1.2) * np.clip(1 - np.abs(k * 7 - i), 0, 1)
    if rattle:  # luźna krtań klekocze
        f = 24 + 16 * slow(d, 5)[:n]
        x *= 1 - rattle + rattle * 1.8 * np.clip(np.sin(2 * np.pi * np.cumsum(f) / SR), 0, 1) ** 3
    return x * np.interp(k, *shape)


def mute_breath():
    """Oddech przez zaciśnięte na ustach palce."""
    x = np.zeros(int(1.9 * SR))
    put(x, mute_air(.62, ([0, .5, 1], [0, 1, 0]), [(520, 760, 1.0), (1500, 1900, .30)]), .02, .75)
    put(x, mute_air(.95, ([0, .15, .5, 1], [0, 1, .55, 0]), [(560, 330, 1.0), (1300, 800, .35)], .45), .78, 1.0)
    return reverb(x, .5, .12, 2200)


def mute_call():
    """Krzyk bez głosu: syk, klekot krtani i głuche dudnienie, które czuć bardziej, niż słychać."""
    d = 1.7; x = np.zeros(int(2.3 * SR)); t = T(d)
    put(x, mute_air(d, ([0, .10, .55, 1], [0, 1, .85, 0]), [(700, 1500, 1.0), (2300, 3300, .75), (420, 520, .8)], .70), .0, 1.3)
    put(x, np.sin(2 * np.pi * np.cumsum(44 + 7 * np.sin(2 * np.pi * 5.5 * t)) / SR) * np.interp(t / d, [0, .12, .6, 1], [0, 1, .7, 0]), 0, .55)
    whistle = 1180 + 160 * slow(d, 7)[:len(t)] + 260 * t
    put(x, np.sin(2 * np.pi * np.cumsum(whistle) / SR) * slow(d, 14)[:len(t)] ** 2 * np.interp(t / d, [0, .2, .7, 1], [0, 1, .6, 0]), 0, .16)
    for i in range(26):  # zęby
        put(x, click(rng.uniform(1700, 3400), .004), .25 + i * .043 + rng.uniform(-.012, .012), rng.uniform(.15, .55))
    return reverb(np.tanh(1.2 * x), 1.9, .42)


def mute_hurt(d=.55, drop=.6):
    x = np.zeros(int((d + .35) * SR))
    put(x, mute_air(d, ([0, .05, .4, 1], [0, 1, .5, 0]), [(900, 900 * drop, 1.0), (2400, 1500, .55)], .55), 0, 1.2)
    for i in range(5):
        put(x, click(rng.uniform(1500, 2800), .004), .02 + i * .03, rng.uniform(.2, .5))
    return reverb(np.tanh(x), .8, .2)


def mute_step():
    """Bosa stopa przesunięta po deskach."""
    x = np.zeros(int(.42 * SR)); d = rng.uniform(.17, .24); n = int(d * SR)
    put(x, filt(noise(d), 260, 1300) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5, 0, .55)
    put(x, filt(noise(.10), 70, 420) * env(int(.10 * SR), .003, .022), d * .85, 1.6)
    return x


def crash():
    """Pół tony mięsa uderza w mur."""
    x = np.zeros(int(1.0 * SR)); t = T(.5)
    put(x, np.sin(2 * np.pi * (46 * t + 50 * .04 * (1 - np.exp(-t / .04)))) * np.exp(-t / .11), 0, 1.6); put(x, filt(noise(.4), 90, 900) * env(int(.4 * SR), .001, .07), 0, 3.0)
    for i in range(14):
        put(x, click(rng.uniform(500, 2600), .008), .06 + rng.exponential(.12), rng.uniform(.1, .5))
    return reverb(np.tanh(x), 1.4, .35)


def flutter():
    """Dwa uderzenia mokrych płatów skóry i brzęk much, które za ścierwem ciągną."""
    x = np.zeros(int(.62 * SR))
    for at in (0, .15, .30):
        put(x, filt(noise(.12), 160, 1100) * np.sin(np.pi * np.linspace(0, 1, int(.12 * SR)) ** .7) ** 2, at, 1.0); put(x, filt(noise(.03), 900, 3200) * env(int(.03 * SR), .001, .006), at + .07, .35)
    k = T(.6); f = 178 + 22 * slow(.6, 9)[:len(k)]; ph = np.cumsum(f) / SR
    put(x, filt((2 * (ph % 1) - 1) + (2 * ((ph * 1.31) % 1) - 1), 350, 2600) * np.sin(np.pi * k / .6), 0, .35)
    return x


def meat_screech():
    """Wrzask z gardła, które nie ma płuc: bulgot przechodzi w pisk."""
    d = 1.05; a = voice(d, [240, 620, 700, 560, 300], [E_, A_, E_, A_, O_], .9, 1.0); b = voice(d, [130, 300, 330, 260, 140], [O_, A_, A_, O_, U_], .8, 1.0)
    k = np.linspace(0, 1, len(a)); bub = .55 + .45 * np.sin(2 * np.pi * np.cumsum(np.interp(k, [0, .3, 1], [14, 34, 18])) / SR)
    e = np.interp(k, [0, .1, .6, 1], [0, 1, .8, 0])
    return reverb((a + b[:len(a)] * .8) * bub * e, 1.0, .3)


def snap():
    """Rząd zębów trafia na drugi rząd zębów."""
    x = np.zeros(int(.4 * SR))
    for i in range(7):
        put(x, click(rng.uniform(1500, 3400), .005), .02 + i * rng.uniform(.002, .006), rng.uniform(.4, 1)); put(x, metal_hit([(rng.uniform(700, 1100), 1), (rng.uniform(1900, 2600), .5)], .08, .010), .02 + i * .004, .22)
    put(x, filt(noise(.16), 250, 1600) * env(int(.16 * SR), .012, .04), .04, 1.0)
    return reverb(x, .4, .12)


def splat():
    """Kilkanaście kilo mięsa spada na bruk."""
    x = np.zeros(int(.8 * SR)); t = T(.25)
    put(x, np.sin(2 * np.pi * 62 * t) * np.exp(-t / .05), 0, 1.0); put(x, filt(noise(.3), 200, 1500) * env(int(.3 * SR), .002, .05), 0, 2.2)
    for i in range(16):
        put(x, filt(noise(.05), 500, 3400) * env(int(.05 * SR), .003, .010), .03 + rng.exponential(.10), rng.uniform(.2, .8))
    return reverb(x, .5, .14)


def chitter(d, rates, lo, hi, gasp=.5):
    """Pająk nie ma głosu: pociera o siebie szczeciny, a powietrze syczy mu w brzuchu. rates: ile potarć na sekundę, od początku do końca."""
    n = int(d * SR); k = np.linspace(0, 1, n)
    ph = np.cumsum(np.interp(k, np.linspace(0, 1, len(rates)), rates) * (1 + .5 * (slow(d, 22) - .5))) / SR
    comb = np.exp(-(ph % 1) * 5.5) * slow(d, 60, .35, 1)
    x = filt(noise(d), lo, hi) * comb * 2.2 + filt(noise(d), lo * .35, lo * 1.1) * comb * .9
    x += filt(noise(d), 900, 5200) * gasp * .5 * slow(d, 9, .5, 1)
    growl = np.cumsum(np.interp(k, np.linspace(0, 1, len(rates)), rates) * .9) / SR
    x += filt((2 * (growl % 1) - 1), 90, 700) * .5
    return x * np.interp(k, [0, .06, .65, 1], [0, 1, .75, 0])


def spider_tap(k):
    """Twardy pazur na desce: dwa, trzy stuknięcia, bo nóg jest osiem."""
    x = np.zeros(int(.20 * SR))
    for i in range(3):
        put(x, click(rng.uniform(1500, 2600) * k, .004), .004 + i * rng.uniform(.028, .045), rng.uniform(.4, 1)); put(x, metal_hit([(rng.uniform(300, 420) * k, 1)], .05, .008), .004 + i * .036, .25)
    return reverb(x, .3, .12)


def spit():
    """Skurcz, mokre plunięcie i strużka, która leci za nim."""
    x = np.zeros(int(.55 * SR)); n = int(.22 * SR); k = np.linspace(0, 1, n)
    q = noise(.22)[:n]
    put(x, (filt(q, 1400, 5200) * (1 - k) + filt(q, 350, 1500) * k) * np.exp(-k * 4.5) * np.minimum(1, k / .04), .02, 2.0)
    put(x, np.sin(2 * np.pi * np.cumsum(np.interp(k, [0, 1], [420, 120])) / SR) * np.exp(-k * 7), .02, .7)
    for i in range(9):
        put(x, filt(noise(.03), 700, 3600) * env(int(.03 * SR), .002, .007), .08 + rng.exponential(.08), rng.uniform(.15, .5))
    return reverb(x, .3, .1)


def acid():
    """Mokre uderzenie i skwierczenie, jak woda na rozgrzanej blasze."""
    d = 1.7; n = int(d * SR); e = np.exp(-T(d)[:n] / .55)
    x = filt(noise(d), 2600, 9000)[:n] * e * slow(d, 28, .3, 1)[:n] * .9
    for _ in range(150):
        put(x, filt(noise(.012), 1800, 8000) * env(int(.012 * SR), .0004, .0025), rng.exponential(.42), rng.uniform(.3, 1.4))
    for _ in range(18):  # bąble
        f = rng.uniform(260, 620); q = T(.05)
        put(x, np.sin(2 * np.pi * (f * q + f * 5 * q * q)) * np.exp(-q / .014), .05 + rng.exponential(.4), .35)
    put(x, filt(noise(.1), 300, 2200) * env(int(.1 * SR), .001, .02), 0, 1.6)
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


def quill():
    """Pióro skrobie po papierze: kilka krótkich słów, przerwa na atrament i długie pociągnięcie na koniec."""
    x = np.zeros(int(2.2 * SR)); at = 0.05
    for d in (.10, .07, .13, .08, .11, 0, .09, .14, .07, .10, .30):
        if d == 0:  # stalówka stuka o szkło
            put(x, click(3100), at + .05, .16); at += .26
            continue
        n = int(d * SR); k = np.linspace(0, 1, n)
        put(x, filt(noise(d), 2600, 8200) * np.sin(np.pi * k) ** .5 * (.45 + .55 * np.abs(np.sin(2 * np.pi * rng.uniform(1.5, 3) * k))), at, rng.uniform(.55, 1.0) * (.7 if d > .2 else 1))
        at += d + rng.uniform(.03, .08)
    return reverb(x, .5, .12)


def torch():
    """Przełącznik latarki: dwa metaliczne pstryknięcia tuż po sobie."""
    x = np.zeros(int(.22 * SR))
    put(x, click(2600, .006), 0, .8); put(x, click(1500, .014), .045, 1.0); put(x, metal_hit([(2100, 1), (3300, .5)], .10, .012), .045, .25)
    return reverb(x, .25, .08)


def cork():
    """Korek wychodzi z szyjki: krótkie tarcie, puknięcie i echo pustego szkła."""
    x = np.zeros(int(.5 * SR))
    n = int(.12 * SR); put(x, filt(noise(.12), 1400, 4200) * np.linspace(.1, 1, n) ** 2, 0, .35)
    t = T(.12); put(x, np.sin(2 * np.pi * (430 * t + 900 * t ** 2)) * env(len(t), .001, .022), .12, 1.0)
    put(x, filt(noise(.05), 500, 2600) * env(int(.05 * SR), .0005, .006), .12, 1.2)
    put(x, metal_hit([(610, 1), (1240, .3)], .25, .03), .125, .25)
    return reverb(x, .5, .15)


def gulp():
    """Łyk: bulgot w szyjce i stłumione przełknięcie."""
    x = np.zeros(int(.42 * SR))
    for at, f, g in ((0, 240, .8), (.055, 300, .6), (.10, 265, .4)):
        t = T(.09); put(x, np.sin(2 * np.pi * (f * t + 1500 * t ** 2)) * env(len(t), .006, .020), at + rng.uniform(0, .008), g)
    t = T(.16); put(x, np.sin(2 * np.pi * (150 * t - 210 * t ** 2)) * np.hanning(len(t)), .15, .9)
    put(x, filt(noise(.10), 300, 1500) * np.hanning(int(.10 * SR)), .17, .35)
    return reverb(x, .35, .10)


def lighter():
    """Krzesiwo zapalniczki i bandaż, który zajmuje się ogniem."""
    x = np.zeros(int(.9 * SR))
    for at in (0, .13):
        put(x, filt(noise(.05), 2400, 8000) * env(int(.05 * SR), .002, .012), at, .8); put(x, click(3300, .004), at, .4)
    n = int(.6 * SR); put(x, filt(noise(.6), 180, 1500) * np.minimum(1, np.arange(n) / (.05 * SR)) * np.exp(-np.arange(n) / (.16 * SR)), .16, 1.0)
    return x


def smash():
    """Butelka rozbija się o ziemię albo o czyjeś ciało."""
    x = np.zeros(int(.9 * SR)); put(x, filt(noise(.12), 1800, 9000) * env(int(.12 * SR), .0004, .018), 0, 1.2)
    for _ in range(26):
        f = rng.uniform(2600, 8200); q = T(.16)
        put(x, np.sin(2 * np.pi * f * q) * np.exp(-q / rng.uniform(.008, .03)), rng.exponential(.09), rng.uniform(.08, .32))
    return reverb(x, .6, .15)


def burst():
    """Rozlany alkohol zajmuje się od razu: głuche uderzenie powietrza i huk płomieni, który opada."""
    x = np.zeros(int(2.4 * SR)); t = T(.6)
    put(x, np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t / .05)))) * np.minimum(1, t / .02) * np.exp(-t / .16), 0, 1.5)
    n = int(2.2 * SR); k = np.arange(n) / SR; rough = .6 + .4 * filt(noise(2.2), 0, 16) / .05
    put(x, filt(noise(2.2), 60, 900) * np.minimum(1, k / .05) * np.exp(-k / .42) * np.clip(rough, .1, 1.8), 0, 1.7)
    put(x, filt(noise(1.2), 900, 4200) * np.minimum(1, T(1.2) / .03) * np.exp(-T(1.2) / .16), 0, .55)
    return reverb(x, .9, .18)


def fire_loop():
    """Ogień na ziemi: niski szum, który faluje, i trzaski."""
    d = 7.0
    x = filt(noise(d + 1), 70, 520) * (.55 + slow(d + 1, 7, 0, .75)) + filt(noise(d + 1), 700, 3600) * slow(d + 1, 9, .02, .14)
    for _ in range(130):
        n = int(.05 * SR); put(x, filt(noise(.05), rng.uniform(700, 2200), 7000) * env(n, .0005, rng.uniform(.002, .009)), rng.uniform(0, d + .9), rng.uniform(.12, .9) ** 1.6)
    return loop(x, 1)


def tie():
    """Bandaż wciskany w szyjkę: szelest płótna i stuknięcie szkła."""
    x = np.zeros(int(1.1 * SR))
    for at, d, g in ((0, .22, .7), (.24, .16, 1.0), (.46, .30, .8)):
        n = int(d * SR); put(x, filt(noise(d), 900, 4800) * np.sin(np.pi * np.linspace(0, 1, n)) ** .7 * (.5 + .5 * np.abs(np.sin(np.arange(n) * .011))), at, g)
    put(x, metal_hit([(1850, 1), (3100, .5)], .3, .03), .80, .30)
    return reverb(x, .4, .10)


def water():
    """Kran, z którego leci woda, i trzy garście opłukujące twarz, a na końcu krople."""
    d = 3.3
    k = np.arange(int(d * SR)) / SR
    run = np.minimum(1, k / .12) * np.clip((2.45 - k) / .25, 0, 1)
    x = (filt(noise(d), 500, 3800) * (.30 + .25 * slow(d, 11)) + filt(noise(d), 150, 700) * slow(d, 7, .1, .5)) * run
    for _ in range(150):  # bąble w misce
        f, q, at = rng.uniform(380, 1500), T(.05), rng.uniform(.1, 2.4)
        put(x, np.sin(2 * np.pi * (f * q + 5200 * q ** 2)) * env(len(q), .002, .010), at, rng.uniform(.03, .16))
    for at in (.62, 1.22, 1.80):
        n = int(.34 * SR); put(x, filt(noise(.34), 700, 6500) * np.minimum(1, np.arange(n) / (.03 * SR)) * np.exp(-np.arange(n) / (.075 * SR)), at, 1.1)
    put(x, metal_hit([(900, 1), (2100, .4)], .1, .02), 2.42, .22)
    for at, f in ((2.62, 950), (2.88, 1080), (3.10, 900)):
        q = T(.07); put(x, np.sin(2 * np.pi * (f * q + 7000 * q ** 2)) * env(len(q), .002, .014), at, .35)
    return reverb(x, .5, .16)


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


def rifle():
    """Jedna ciężka kula z długiej lufy: ostry trzask, a po nim długie echo między domami. Na końcu kurek wraca pod palec."""
    x = np.zeros(int(1.3 * SR)); t = T(.8)
    put(x, noise(.5) * env(int(.5 * SR), .0003, .022), 0, 2.6); put(x, filt(noise(1.2), 50, 1100) * env(int(1.2 * SR), .0008, .12), 0, 3.4)
    put(x, np.sin(2 * np.pi * (44 * t + 90 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .13), 0, 2.2)
    x = np.tanh(x * 2.8)
    y = reverb(x, 3.4, .55, 2600); put(y, filt(x, 120, 1500), .21, .30); put(y, filt(x, 90, 900), .46, .22); put(y, filt(x, 80, 500), .83, .12)
    put(y, latch(1.25), .60, .30)
    return y


def rifle_reload():
    """Trzy naboje wchodzą po jednym do magazynka, na koniec kurek. Zgrane z animacją rifle_reload."""
    x = np.zeros(int(2.7 * SR))
    put(x, filt(noise(.16), 300, 1600) * env(int(.16 * SR), .03, .04), .58, .3)
    for at in (1.00, 1.34, 1.68):
        put(x, shell_in(), at - .05, .9); put(x, metal_hit([(890, 1), (2050, .5)], .12, .016), at + .04, .4)
    put(x, latch(1.2), 2.08, 1.2)
    return reverb(x, .5, .14)


def chop(k):
    """Siekiera wchodzi w ciało: głuchy cios, trzask kości i mokre wyszarpnięcie ostrza."""
    x = np.zeros(int(.7 * SR)); t = T(.3)
    put(x, np.sin(2 * np.pi * (66 * k * t + 40 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .05), 0, .9)
    put(x, filt(noise(.05), 1800, 7000) * env(int(.05 * SR), .0005, .007), 0, 1.0); put(x, filt(noise(.2), 200, 1800) * env(int(.2 * SR), .001, .03), .002, 3.0)
    for i in range(5):
        put(x, click(rng.uniform(700, 1700), .006), .010 + i * rng.uniform(.008, .016), rng.uniform(.35, .8))
    for i in range(7):
        put(x, filt(noise(.06), 400, 2600) * env(int(.06 * SR), .006, .016), .19 + i * .024, rng.uniform(.3, .7))
    return reverb(np.tanh(x * 1.3), .5, .12)


def boards():
    """Pół tony mięsa przechodzi przez drzwi zabite deskami: trzask, lecące drzazgi i deski na podłodze."""
    x = np.zeros(int(2.4 * SR))
    put(x, thud(), 0, 1.6); put(x, filt(noise(.5), 90, 1500) * env(int(.5 * SR), .001, .09), 0, 2.2)
    for i in range(16):
        at = .004 + .55 * rng.random() ** 2.2
        put(x, filt(noise(.14), 450 * rng.uniform(.7, 1.5), 5400) * env(int(.14 * SR), .0006, rng.uniform(.010, .028)), at, rng.uniform(.5, 1.5) * (1 - at))
    for at, f in ((.42, 210), (.58, 260), (.71, 185), (.93, 240), (1.02, 300)):
        q = T(.2)
        put(x, sum(g * np.sin(2 * np.pi * f * m * q) * np.exp(-q / (.03 / m)) for m, g in ((1, 1), (2.7, .6), (5.1, .3))), at, .8); put(x, filt(noise(.1), 300, 2500) * env(int(.1 * SR), .001, .015), at, .6)
    return reverb(np.tanh(x * 1.2), 1.0, .25)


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


def piano():
    """Zza ściany, jednym palcem: kołysanka, która urywa się w pół taktu. Fortepian jest lekko rozstrojony."""
    x = np.zeros(int(9.0 * SR))
    for at, f in ((0, 392.0), (.62, 329.6), (1.24, 329.6), (2.48, 349.2), (3.10, 293.7), (3.72, 293.7), (4.96, 261.6), (5.58, 293.7), (6.20, 329.6)):
        t, f = T(2.6), f * rng.uniform(.993, 1.007)
        put(x, sum(g * np.sin(2 * np.pi * f * k * (1 + .0006 * k * k) * t) * np.exp(-t / (1.1 / k ** .7)) for k, g in ((1, 1), (2, .5), (3, .28), (4, .12), (5, .07))) * np.minimum(1, t / .003), at + rng.uniform(0, .05), rng.uniform(.6, .85))
        put(x, filt(noise(.05), 150, 900) * env(int(.05 * SR), .001, .01), at, .5)
    return behind_door(x, 1500, 1.4, .4)


def phone():
    """Jeden sygnał starego telefonu z dwoma dzwonkami. Kabel jest wyrwany ze ściany."""
    x = np.zeros(int(2.6 * SR))
    for i in range(34):
        put(x, metal_hit([((1480, 1710)[i % 2], 1), ((1480, 1710)[i % 2] * 2.41, .5), ((1480, 1710)[i % 2] * 4.1, .2)], .5, .09), .02 + i * .046 + rng.uniform(0, .004), .45)
        put(x, click(2400, .004), .02 + i * .046, .3)
    return reverb(x, 1.4, .3, 3600)


def giggle():
    """Dziecko śmieje się gdzieś w głębi domu, krótko i z ręką przy ustach."""
    x = np.zeros(int(1.9 * SR)); at = .05
    for i, top in enumerate((430, 500, 465, 410)):
        d = (.16, .13, .13, .22)[i]; put(x, voice(d, [top, top * 1.16, top * .9], [E_, A_, E_], .9, .12), at, .9 - .12 * i); at += d + .07
    return behind_door(x, 1700, 2.0, .6)


def rope_creak(): return reverb(np.concatenate([creak(.75, 22, 46), np.zeros(int(.35 * SR)), .8 * creak(.85, 40, 18)]), 1.0, .25, 2600)


def pram_squeak():
    """Resory wózka: trzy coraz słabsze piśnięcia."""
    x = np.zeros(int(3.0 * SR))
    for i in range(3):
        for k, (a, b) in enumerate(((880, 1120), (1010, 760))):
            d = .34; f = np.linspace(a, b, int(d * SR)) * (1 + .01 * (slow(d, 30) - .5)); ph = 2 * np.pi * np.cumsum(f) / SR
            put(x, (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.sin(np.pi * np.linspace(0, 1, len(f))) ** 1.5, .05 + i * .95 + k * .45, .5 * .6 ** i)
        put(x, creak(.5, 30, 50), .1 + i * .95, .25 * .6 ** i)
    return reverb(x, .9, .28, 3000)


def servant_bell():
    """Mały dzwonek na stalowej taśmie: kilka szybkich uderzeń, coraz słabszych."""
    x = np.zeros(int(1.9 * SR)); at = .01
    for i in range(7):
        put(x, metal_hit([(1180, 1), (1180 * 2.63, .55), (1180 * 4.9, .22)], .9, .16), at, .8 * .74 ** i)
        put(x, click(3000, .003), at, .25 * .74 ** i); at += .085 + .012 * i
    return reverb(x, 1.3, .3, 3600)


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


# Głosy tymczasowe: zastąpią je nagrania. Mowę czyta espeak-ng (apt install espeak-ng), a reszta to przeróbki.
def speech(text, pitch, speed, person="pl+m3"):
    """Zdanie wypowiedziane przez syntezator mowy."""
    raw = subprocess.run(["espeak-ng", "-v", person, "-p", str(pitch), "-s", str(speed), "-a", "180", "--stdout", text], check=True, capture_output=True).stdout
    data = np.frombuffer(raw[raw.index(b"data") + 8:], "<i2").astype(float) / 32768
    return np.interp(np.arange(0, len(data) / 22050, 1 / SR), np.arange(len(data)) / 22050, data)


def behind_door(x, hi=900, room=1.1, wet=.35):
    """Dźwięk zza drzwi: bez wysokich tonów, z pogłosem pomieszczenia."""
    return reverb(filt(x, 90, hi, .5), room, wet, 1400)


def sob(d, f0):
    """Jeden szloch: urywany głos, który opada i drży, a po nim wciągnięte powietrze."""
    x = voice(d, [f0 * .92, f0 * 1.12, f0 * .98, f0 * .80], [E_, A_, A_, U_], .45, .25)
    n = len(x); k = np.linspace(0, 1, n)
    x *= np.sin(np.pi * k ** .6) * (.62 + .38 * np.sin(2 * np.pi * np.cumsum(np.interp(k, [0, 1], [7.5, 5.0])) / SR))
    sniff = filt(noise(.24), 700, 3600) * np.hanning(int(.24 * SR)) * .30
    return np.concatenate([x, np.zeros(int(.05 * SR)), sniff])


def crying(seed_, d=5.2):
    """Dziewczynka płacze za zamkniętymi drzwiami."""
    r = np.random.default_rng(seed_); x = np.zeros(int((d + 1.5) * SR)); at = .05
    while at < d - 1.0:
        s = sob(r.uniform(.45, 1.05), r.uniform(330, 430)); put(x, s, at, r.uniform(.6, 1.0)); at += len(s) / SR + r.uniform(.08, .45)
    return behind_door(x, 1500)


def leave_me():
    """„Zostaw mnie”, powiedziane przez płacz."""
    s = speech("zostaw mnie", 92, 118, "pl+f4")
    s = np.interp(np.arange(0, len(s), 1.10), np.arange(len(s)), s)  # wyżej i trochę szybciej, jak u dziecka
    s = s / np.abs(s).max() * (.75 + .25 * np.sin(2 * np.pi * 6.5 * np.arange(len(s)) / SR)) + .10 * filt(noise(len(s) / SR + .01)[:len(s)], 1500, 5000) * np.abs(s)
    x = np.zeros(int(4.6 * SR)); a = sob(.6, 380); b = sob(.9, 350)
    put(x, a, .05, .6 / np.abs(a).max()); put(x, s, 1.15, .9); put(x, b, 1.15 + len(s) / SR + .15, .7 / np.abs(b).max())
    return behind_door(x, 1700)


def whimper(seed_):
    """Pies skomli pod ziemią: kilka cienkich, opadających pisków."""
    r = np.random.default_rng(seed_); x = np.zeros(int(4.2 * SR)); at = .1
    for _ in range(r.integers(4, 7)):
        d = r.uniform(.22, .62); n = int(d * SR); k = np.linspace(0, 1, n); top = r.uniform(780, 1080)
        f = top * np.interp(k, [0, .25, .7, 1], [.72, 1.0, .90, .60]) * (1 + .018 * np.sin(2 * np.pi * 11 * k * d))
        ph = 2 * np.pi * np.cumsum(f) / SR
        put(x, (np.sin(ph) + .35 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .10 * noise(d + .01)[:n]) * np.sin(np.pi * k ** .7) ** 1.3, at, r.uniform(.5, 1.0)); at += d + r.uniform(.10, .45)
    return behind_door(x, 1900, 1.6, .45)


def dish(k=1.0):
    """Talerz rozbija się o ścianę albo o podłogę."""
    x = np.zeros(int(1.0 * SR)); put(x, filt(noise(.2), 700, 7000) * env(int(.2 * SR), .0005, .03), 0, 1.2)
    for _ in range(18):
        f = rng.uniform(1300, 4200) * k; q = T(.16)
        put(x, np.sin(2 * np.pi * f * q) * np.exp(-q / rng.uniform(.008, .03)), rng.exponential(.12), rng.uniform(.1, .4))
    return x


def quarrel():
    """Kłótnia za deskami: krzyk mężczyzny, płacz kobiety, tłuczone naczynia, uderzenie i cisza. Słów nie da się zrozumieć."""
    x = np.zeros(int(6.6 * SR))
    def shout(text, at, pitch, g):
        s = speech(text, pitch, 205, "pl+m7"); s = np.interp(np.arange(0, len(s), .90), np.arange(len(s)), s)
        put(x, np.tanh(s / np.abs(s).max() * 3.2), at, g)
    shout("gdzie byłaś! mów do mnie!", .10, 34, .75); shout("cisza! powiedziałem cisza!", 2.35, 42, .95)
    s = speech("przestań, proszę", 70, 190, "pl+f2"); put(x, s / np.abs(s).max(), 1.62, .45)
    put(x, dish(), 2.05, .9); put(x, dish(.8), 3.55, 1.0); put(x, dish(1.15), 3.80, .7)
    a = sob(.7, 300); put(x, a / np.abs(a).max(), 3.95, .45)
    put(x, thud(), 4.75, 1.7); put(x, dish(.7), 4.82, .6)
    return behind_door(x, 1150, .9, .28)


def radio(text):
    """Szum między stacjami, a w nim urywek zdania spikera."""
    d = 4.2; n = int(d * SR)
    x = filt(noise(d), 350, 3800) * slow(d, 3, .12, .30) + filt(noise(d), 1000, 2200) * slow(d, 14, 0, .16)
    s = speech(text, 30, 140, "pl+m1"); s = np.tanh(filt(s / np.abs(s).max(), 420, 2300, .2) * 3)
    s = np.concatenate([np.zeros(int(.7 * SR)), s, np.zeros(n)])[:n]
    q = np.arange(n) / SR
    x += s * slow(d, 5, .35, 1.0) * .8 + .05 * np.sin(2 * np.pi * (1650 + 260 * np.sin(2 * np.pi * .31 * q)) * q) * slow(d, 2, 0, 1)
    return x * np.minimum(1, np.minimum(q / .05, (d - q) / .5))


def snuffed():
    """Wszystkie świece gasną naraz: podmuch, po nim syk knotów."""
    d = 1.7; n = int(d * SR); k = np.linspace(0, 1, n)
    x = filt(noise(d), 60, 700) * np.interp(k, [0, .10, .28, 1], [0, 1, .3, 0]) * 1.4 + filt(noise(d), 2500, 6500) * np.interp(k, [0, .12, .2, .8, 1], [0, 0, .20, .02, 0])
    return reverb(x, 1.6, .35)


def film():
    """Ścieżka do filmu o przeprawie (tools/blender/arrival.py). Sekundy ujęć: morze 0, łódź 10, list 19,5, przewoźnik 27,5, wyspa 33, miasto 42,5, molo 51,5, odpływa 59,5."""
    d = 71.5
    x = np.zeros(int((d + 4) * SR))
    starts = [0, 10, 19.5, 27.5, 33, 42.5, 51.5, 59.5, d]
    near = [.35, 1, .8, 1, .9, .9, .6, .8]  # jak głośno słychać łódź w każdym ujęciu
    put(x, filt(wind(d, .5, 1, .25), 0, 700) * .30 + filt(noise(d), 60, 420) * slow(d, .35, .25, 1) * .55, 0)
    for _ in range(60):  # drobne fale o burtę
        k = rng.uniform(.7, 1.8); n = int(k * SR)
        put(x, filt(noise(k), 250, 1900) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, rng.uniform(0, d - 2), rng.uniform(.08, .24))
    for i, (a, b) in enumerate(zip(starts, starts[1:])):  # wiosło: w ujęciu numer i jego zegar rusza od 40 * i, a pióro wchodzi do wody trzy czwarte sekundy po pełnym obrocie
        t = .75 - (40 * i) % 3
        while t < b - a - .4:
            if t >= 0 and not (i == 6 and t > 5.6) and not (i == 7 and t > 8.6):
                g = near[i] * (1 if i != 7 else max(.12, 1 - t / 9))
                n = int(1.1 * SR)
                put(x, filt(noise(1.1), 220, 2100) * np.sin(np.pi * np.linspace(0, 1, n) ** .6) ** 2 * slow(1.1, 12, .3, 1), a + t, .55 * g)
                put(x, creak(.7, 24, 40), a + t + .15, .16 * g)
                for _ in range(6):
                    put(x, click(rng.uniform(500, 1300), .02), a + t + 1.35 + rng.uniform(0, .5), rng.uniform(.03, .11) * g)
            t += 3
    pad = np.zeros_like(x)
    for at, length, notes, g in ((0, 21, (38, 45), .10), (18, 17, (38, 44, 50), .09), (31.5, 13, (33, 39, 46, 51), .15), (42, 12, (34, 41, 48), .11), (51, 11, (38, 45), .09), (59, 13.5, (33, 40, 45), .11)):
        for m in notes:
            put(pad, tone(N(m), length, 4.5, 4.5), at, g * (1.5 if m < 40 else 1))
    mel = np.zeros_like(x)
    for at, m in ((3, 69), (4.5, 74), (6, 77), (8.5, 76), (12.8, 74), (16, 73), (20, 72), (21.5, 75), (23.4, 74), (26.2, 68), (44, 70), (45.5, 74), (47.4, 77), (50.6, 76), (60.2, 69), (61.8, 74), (63.8, 73), (66.4, 68)):
        put(mel, tone(N(m), 4.5, 0, 0, "piano"), at, .24); put(mel, tone(N(m - 12), 4.5, 0, 0, "piano"), at + .012, .10)
    x = x + pad + reverb(filt(mel, 0, 2400), 3.4, .6, 1900)[:len(x)]
    t = T(4.2); h = (np.sin(2 * np.pi * 87 * t) + .7 * np.sin(2 * np.pi * 131 * t) + .4 * np.sin(2 * np.pi * 174.5 * t)) * np.clip(np.minimum(t / .5, (4.2 - t) / .9), 0, 1)
    put(x, reverb(filt(h, 0, 500), 3, .7, 700), .9, .20)  # syrena mgłowa
    for i, at in enumerate((34.2, 36.9, 39.6, 41.9)):  # krzyż oddycha
        put(x, reverb(filt(noise(1.9), 70, 420) * np.sin(np.pi * np.linspace(0, 1, int(1.9 * SR)) ** .7) ** 2, 1.8, .5, 700), at, .75 + .15 * i)
        put(x, tone(41, .5, .01, .4), at + .2, .30)
    put(x, reverb(bell(146.8), 1.5, .5, 1200), 43.6, .16)
    put(x, reverb(bell(146.8), 1.5, .5, 1200), 49.4, .13)
    put(x, thud(), 58.1, .5); put(x, creak(1.0, 18, 30), 58.3, .3)  # burta o molo
    for i in range(3):
        put(x, step("wood"), 59.0 + i * .42, .28)
    q = np.ones(len(x)); a, b = int(68.1 * SR), int(68.35 * SR)  # światło gaśnie i na chwilę wszystko cichnie
    q[a:b] = np.linspace(1, .10, b - a); q[b:] = .10
    x = x * q
    put(x, click(700, .03), 68.1, .5)
    put(x, reverb(tone(N(26), 3.2, .05, 2.6) + .6 * tone(N(27), 3.2, .4, 2.4), 2.5, .5, 600), 68.5, .34)
    return x[:int((d + 1.2) * SR)] * np.clip((d + 1.2 - np.arange(int((d + 1.2) * SR)) / SR) / 1.4, 0, 1)


def squelch(d=.7, wet=1.0):
    """Mokre mięso, które się rozstępuje: dużo małych mlaśnięć i jedno głębokie."""
    x = np.zeros(int((d + .3) * SR))
    for i in range(int(26 * d)):
        q = T(.09); f = rng.uniform(260, 900); at = d * (i / (26 * d)) ** .8 + rng.uniform(0, .02)
        put(x, np.sin(2 * np.pi * (f * q + rng.choice((-1, 1)) * 2600 * q * q)) * np.exp(-q / .016), at, rng.uniform(.1, .45) * wet)
        put(x, filt(noise(.07), 300, 2200) * env(int(.07 * SR), .006, .014), at, rng.uniform(.2, .8))
    put(x, filt(noise(d), 60, 480) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.5, 0, 1.3)
    return reverb(x, .6, .2, 1800)


def swallow():
    """Gardło jaskini zamyka się za kimś: przeciągłe ssanie, przełknięcie i głuche uderzenie."""
    x = np.zeros(int(2.0 * SR)); n = int(1.0 * SR)
    put(x, filt(noise(1.0), 90, 900) * np.linspace(0, 1, n) ** 2, 0, 1.3)
    put(x, voice(1.0, [70, 58, 96], [U_, O_, U_], .8, .8) * np.linspace(0, 1, n) ** 1.5, 0, .5)
    put(x, squelch(.45), .82, 1.0); q = T(.6)
    put(x, np.sin(2 * np.pi * (34 * q + 2.2 * (1 - np.exp(-q / .05)))) * np.exp(-q / .16), 1.05, 2.0)
    return reverb(x, 1.4, .35, 1200)


def heart():
    """Dwa uderzenia wielkiego serca, z tyłu za ścianą. Przerwa między nimi jest ta sama co w World._beat."""
    x = np.zeros(int(.95 * SR))
    for at, f, g in ((.0, 40, 1.0), (.29, 46, .62)):
        q = T(.45)
        put(x, np.sin(2 * np.pi * (f * q + 1.5 * (1 - np.exp(-q / .035)))) * np.exp(-q / .095), at, g)
        put(x, filt(noise(.25), 40, 260) * env(int(.25 * SR), .008, .05), at, 1.2 * g)
    return reverb(x, .8, .25, 500)


def amb_flesh():
    """Wnętrze czegoś żywego: długi, mokry oddech, trzewia i krople. Serce bije osobno, bo musi się zgadzać z obrazem."""
    d = 26.0
    x = np.zeros(int((d + 3) * SR))
    for i in range(5):
        for k, (at, long, hi, g) in enumerate(((0, 2.6, 520, 1.0), (2.9, 2.3, 330, .85))):
            n = int(long * SR)
            put(x, filt(noise(long), 70, hi) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5, i * 5.4 + at, g)
        put(x, voice(2.8, [43, 36], [[(180, 1, 80), (390, .5, 110)]] * 2, .5, .7) * np.hanning(int(2.8 * SR)), i * 5.4 + 2.6, .16)
    for _ in range(20):
        put(x, squelch(rng.uniform(.18, .5), .8), rng.uniform(0, d), rng.uniform(.04, .16))
    for _ in range(9):                                   # burczenie w trzewiach
        n = int(1.4 * SR)
        put(x, filt(voice(1.4, [58, 88, 52], [U_, O_, U_], .4, 1.0), 40, 420) * np.hanning(n), rng.uniform(0, d), rng.uniform(.10, .26))
    x += filt(noise(d + 3), 25, 110) * .5
    return loop(reverb(x, 2.4, .4, 1100)[:int((d + 2) * SR)], 2)


def music_chase():
    """Ucieczka: serce dwa razy szybsze niż w music_danger, bębny z mięsa i smyczki, które wspinają się i nie dochodzą."""
    beat = .31; d = beat * 64; x = np.zeros(int((d + 2) * SR)); t = np.arange(len(x)) / SR
    x += (np.sin(2 * np.pi * 36.7 * t) + .8 * np.sin(2 * np.pi * 38.9 * t)) * .20
    for i in range(int((d + 1.5) / beat)):
        q = T(.35); low = np.sin(2 * np.pi * (48 * q + 1.9 * (1 - np.exp(-q / .025)))) * np.exp(-q / .085)
        if i % 8 in (0, 1, 3, 4, 6):
            put(x, low, i * beat, 1.0 if i % 8 in (0, 4) else .55)
        if i % 4 == 2:
            put(x, filt(noise(.16), 180, 1500) * env(int(.16 * SR), .002, .035), i * beat, .9)
        put(x, filt(noise(.05), 2200, 7000) * env(int(.05 * SR), .001, .010), i * beat, .16 if i % 2 else .26)
    for i in range(32):
        m = 50 + (i % 8) + (3 if i % 16 > 7 else 0) + (1 if i > 15 else 0)
        s = T(beat * 1.9); f = N(m) * (1 + .010 * np.sin(2 * np.pi * 7 * s))
        saw = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 2 * ((np.cumsum(f * 1.012) / SR) % 1) - 1
        put(x, filt(saw, 160, 2300) * np.minimum(1, s / .02) * np.exp(-s / .30), i * beat * 2, .13)
    for i, (a, b) in enumerate(((74, 77), (75, 80), (74, 78), (77, 83))):  # przeciągłe piski
        s = T(beat * 14); f = N(a) * (N(b) / N(a)) ** (s / s[-1]) * (1 + .014 * np.sin(2 * np.pi * 6.3 * s))
        put(x, filt(2 * ((np.cumsum(f) / SR) % 1) - 1, 300, 3600) * np.sin(np.pi * s / s[-1]) ** .8, i * beat * 16 + beat, .07)
    return loop(np.tanh(reverb(x, 1.2, .25)[:int((d + 1) * SR)] * 1.2), 1)


def hero_scream():
    """Krzyk Marka, tymczasowy, dopóki nie nagra go autor."""
    x = voice(1.55, [190, 330, 372, 350, 338, 250], [A_, A_, A_, E_, A_], .35, .55) * np.interp(np.linspace(0, 1, int(1.55 * SR)), (0, .05, .8, 1), (0, 1, .9, 0))
    return reverb(np.tanh(x * 3 / np.abs(x).max()), 1.3, .32, 2600)


def step_flesh():
    x = np.zeros(int(.42 * SR)); q = T(.2); v = rng.uniform(.85, 1.15)
    put(x, np.sin(2 * np.pi * 64 * v * q) * np.exp(-q / .04), 0, .9)
    put(x, filt(noise(.14), 180, 1400) * env(int(.14 * SR), .006, .030), 0, 1.1)
    for i in range(5):
        s = T(.05); put(x, np.sin(2 * np.pi * (rng.uniform(400, 1100) * s + 3000 * s * s)) * np.exp(-s / .010), .06 + .03 * i + rng.uniform(0, .02), rng.uniform(.1, .3))
    return reverb(x, .4, .15, 1500)


def bubbles(x, n, lo, hi, a, b, g):
    for _ in range(n):
        f, q = rng.uniform(lo, hi), T(.06)
        put(x, np.sin(2 * np.pi * (f * q + 4600 * q ** 2)) * env(len(q), .002, .012), rng.uniform(a, b), rng.uniform(.25, 1) * g)


def step_water():
    """Krok po kolana w wodzie: noga rozgarnia taflę, a potem coś z niej kapie."""
    x, v = np.zeros(int(.62 * SR)), rng.uniform(.85, 1.15)
    n = int(.40 * SR)
    put(x, filt(noise(.40), 260 * v, 1900) * np.sin(np.pi * np.linspace(0, 1, n) ** .6) ** 2, 0, .8)
    put(x, filt(noise(.22), 900, 5200) * env(int(.22 * SR), .02, .045), .10, .30)
    bubbles(x, 7, 300, 900, .08, .42, .22)
    return reverb(x, .9, .28, 2200)


def splash():
    """Ktoś ciężki wstaje z wody."""
    x = np.zeros(int(1.9 * SR)); n = int(1.1 * SR)
    put(x, filt(noise(1.1), 180, 2600) * np.minimum(1, np.arange(n) / (.12 * SR)) * np.exp(-np.arange(n) / (.30 * SR)), 0, 1.0)
    put(x, filt(noise(.9), 1200, 7000) * env(int(.9 * SR), .08, .22), .10, .45)
    q = T(.4); put(x, np.sin(2 * np.pi * 58 * q) * np.exp(-q / .09), .03, .8)
    bubbles(x, 40, 350, 1700, .3, 1.6, .20)
    return reverb(x, 1.6, .35, 2600)


def drain():
    """Zawór puszcza i basen się opróżnia: szum, coraz głębsze bulgotanie, a na końcu odpływ łapie powietrze."""
    d = 7.0
    x, k = np.zeros(int((d + .6) * SR)), T(d)
    put(x, filt(noise(d), 90, 900) * np.minimum(1, k / .8) * np.clip((6.2 - k) / 1.4, 0, 1) * slow(d, 5, .5, 1), 0, .9)
    put(x, filt(noise(d), 900, 3600) * np.minimum(1, k / 1.2) * np.clip((5.6 - k) / 1.6, 0, 1) * slow(d, 9, .1, .5), 0, .5)
    bubbles(x, 220, 130, 620, .6, 6.0, .30)
    for i in range(9):  # siorbnięcia na dnie
        at, q = 4.9 + i * .21 + rng.uniform(0, .05), T(.20)
        put(x, np.sin(2 * np.pi * np.cumsum(np.linspace(95 + 9 * i, 230 + 14 * i, len(q))) / SR) * np.sin(np.pi * np.linspace(0, 1, len(q))) * (.7 + .3 * noise(.20)[:len(q)]), at, .75)
    return reverb(x, 1.8, .3, 1800)


def amb_drip():
    """Zalana jaskinia: woda kapie ze stropu, a daleko coś się w niej porusza."""
    d = 27.0
    x = filt(wind(d + 3, .3, .9, .1), 0, 170) * .5 + filt(noise(d + 3), 250, 900) * slow(d + 3, .7, 0, .035)
    for at in np.sort(rng.uniform(0, d + 2, 46)):
        f, q = rng.uniform(700, 2100), T(.16)
        put(x, np.sin(2 * np.pi * (f * q + 1500 * q ** 2)) * np.exp(-q / .022), at, rng.uniform(.04, .22))
        put(x, np.sin(2 * np.pi * (f * .5 * q + 900 * q ** 2)) * np.exp(-q / .03), at + .05, rng.uniform(.02, .10))
    for at in (7.5, 17.0, 23.2):
        n = int(1.6 * SR); put(x, filt(noise(1.6), 140, 700) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, at, .22)
    return loop(reverb(x, 3.6, .5, 2600)[:int((d + 2.5) * SR)], 2.5)


SOUNDS = {
    **{"step_water%d" % i: (step_water, .5) for i in (1, 2, 3)}, "splash": (splash, .85), "drain": (drain, .8), "amb_drip": (amb_drip, .5),
    "piano": (piano, .6), "phone": (phone, .6), "servant_bell": (servant_bell, .55), "giggle": (giggle, .5), "rope_creak": (rope_creak, .5), "pram_squeak": (pram_squeak, .45),
    "squelch": (squelch, .8), "swallow": (swallow, .9), "heart": (heart, .9), "amb_flesh": (amb_flesh, .55), "music_chase": (music_chase, .65), "hero_scream": (hero_scream, .95),
    **{"step_flesh%d" % i: (step_flesh, .55) for i in (1, 2, 3)}, "clink": (lambda: reverb(metal_hit([(2100, 1), (3320, .6), (5150, .35)], .3, .05), .6, .2), .5),
    "film_przybycie": (film, .8),
    "placz1": (lambda: crying(3), .55), "placz2": (lambda: crying(11), .55), "zostaw_mnie": (leave_me, .6), "skomlenie1": (lambda: whimper(5), .5), "skomlenie2": (lambda: whimper(8), .5),
    "klotnia": (quarrel, .9), "radio_letter": (lambda: radio("sąsiedzi nic nie słyszeli"), .5), "radio_hand": (lambda: radio("drzwi były zamknięte od środka"), .5), "radio_town_hall_key": (lambda: radio("wciąż nie chce otworzyć"), .5), "gasna": (snuffed, .7),
    "mute_breath": (mute_breath, .5), "mute_call": (mute_call, .95), "mute_hurt": (mute_hurt, .75), "mute_death": (lambda: mute_hurt(2.1, .3), .8), "mute_step1": (mute_step, .45), "mute_step2": (mute_step, .45),
    "amb_house": (amb_house, .45), "amb_church": (amb_church, .5), "amb_mine": (amb_mine, .6), "unlock": (unlock, .6), "pry": (pry, .75), "slab": (slab, .8),
    "glass": (glass, .75), "tick": (tick, .5), "chime": (chime, .6), "roar": (roar, .95),
    **{"step_wood%d" % i: (lambda: step("wood"), .5) for i in (1, 2, 3)}, **{"step_stone%d" % i: (lambda: step("stone"), .5) for i in (1, 2, 3)},
    "gunshot": (gunshot, .97), "empty": (lambda: click(2600), .4), "bite": (bite, .7), "thud": (thud, .8), "impact": (impact, .7), "rip": (rip, .85), "bell": (bell, .85), "sting": (sting, .8),
    "reload": (reload, .55), "long_reload": (break_reload, .6), "shells_in": (lambda: np.concatenate([latch(.9)[:int(.25 * SR)], shell_in(), shell_in(), latch(.72)]), .5), "shotgun": (shotgun, .98),
    "swing": (swing, .5), "stab": (stab, .75), "heave": (heave, .55), "clang": (clang, .7), **{"club%d" % (i + 1): (lambda k=k: club(k), .85) for i, k in enumerate((1.0, .93, 1.08))}, "draw": (draw, .45), "rifle": (rifle, .98), "rifle_reload": (rifle_reload, .6), "boards": (boards, .95), **{"chop%d" % (i + 1): (lambda k=k: chop(k), .9) for i, k in enumerate((1.0, .9))}, "pencil": (pencil, .4), "quill": (quill, .45), "cork": (cork, .6), "torch": (torch, .5), "gulp": (gulp, .65), "lighter": (lighter, .55), "smash": (smash, .8), "burst": (burst, .95), "fire": (fire_loop, .6), "tie": (tie, .55), "water": (water, .6),
    **{"pant%d" % (i + 1): (lambda q=q: breath(*q), .55) for i, q in enumerate(((.36, .50, .04, .55, 118), (.32, .56, .03, .75, 112), (.40, .46, .05, .40, 124), (.34, .60, .04, .65, 108)))},
    **{"wheeze%d" % (i + 1): (lambda q=q: breath(*q), .55) for i, q in enumerate(((.70, .95, .10, .80, 104, .5), (.60, 1.10, .08, .90, 98, .7), (.80, .85, .14, .70, 110, .6)))},
    **{"pig_grunt%d" % (i + 1): (lambda q=q: pig_grunt(*q), .7) for i, q in enumerate(((78, 58), (92, 66), (68, 50)))}, "pig_snort": (pig_snort, .85), "pig_hurt": (lambda: pig_squeal(.5, [420, 760, 520, 300]), .85), "crash": (crash, .95),
    "pig_squeal": (lambda: pig_squeal(1.25, [380, 900, 1080, 980, 1120, 700, 420]), .95), "pig_death": (lambda: pig_squeal(2.2, [700, 1040, 820, 900, 520, 330, 190, 110]), .9),
    "spider_hiss": (lambda: reverb(chitter(1.05, [34, 78, 92, 60, 40], 2200, 6800), .9, .25), .9), "spider_hurt": (lambda: reverb(chitter(.38, [120, 170, 90], 2600, 7600, .9), .6, .2), .85),
    "spider_die": (lambda: reverb(chitter(1.9, [150, 120, 80, 38, 16, 9], 2000, 6800, .7), 1.0, .28), .9), **{"spider_tap%d" % (i + 1): (lambda k=k: spider_tap(k), .5) for i, k in enumerate((1.0, .86, 1.12))}, "spit": (spit, .85), "acid": (acid, .7),
    "flutter": (flutter, .4), "meat_screech": (meat_screech, .9), "meat_hurt": (lambda: reverb(voice(.4, [380, 520, 260], [E_, A_, O_], .9, 1.0), .6, .2), .8), "snap": (snap, .85), "splat": (splat, .9),
    "locked": (lambda: reverb(np.concatenate([metal_hit([(380, 1), (860, .6), (1900, .4)], .13, .04)] * 3 + [np.zeros(2000)]), .8, .3), .6),
    "ui_move": (lambda: menu_tick(1.15), .22), "ui_ok": (lambda: reverb(menu_tick(.72, 1.6), .5, .2), .5), "ui_back": (lambda: reverb(menu_tick(.55, .9), .4, .15), .38), "thunder": (thunder, .8), "page": (page, .4),
    "text": (lambda: click(1400, .004), .12), "pickup": (lambda: reverb(np.concatenate([tone(587, .09, .003, .05), tone(880, .3, .003, .26)]), .8, .3), .4),
    "zombie_idle1": (lambda: reverb(voice(1.9, [92, 118, 104, 74], [U_, O_, A_, U_], .35, .5), .7, .2), .6), "zombie_idle2": (lambda: reverb(voice(2.3, [80, 88, 126, 70], [O_, U_, O_, U_], .5, .6), .7, .2), .6),
    "zombie_attack": (lambda: reverb(voice(1.2, [120, 185, 150, 96], [O_, A_, E_, A_], .5, .8), .7, .2), .85), "zombie_scream": (lambda: reverb(voice(1.05, [210, 420, 455, 300, 170], [E_, A_, A_, E_, O_], .7, .95), .8, .28), .95), "zombie_hit": (lambda: voice(.55, [170, 140, 90], [E_, A_, O_], .5, .8), .8), "zombie_death": (lambda: reverb(voice(2.1, [165, 150, 96, 58], [A_, A_, O_, U_], .6, .9), .8, .25), .85),
    "hero_hurt": (lambda: voice(.42, [175, 205, 130], [A_, E_, A_], .3, .25), .75), "hero_death": (lambda: reverb(voice(1.5, [200, 170, 120, 84], [A_, A_, O_, U_], .4, .4), .8, .2), .8),
    "row": (row, .6),
    "amb_port": (amb_port, .5), "amb_storm": (amb_storm, .6), "amb_town": (amb_town, .5), "music_title": (music_title, .7), "music_danger": (music_danger, .6),
    "amb_room": (amb_room, .4), "door_open": (door_open, .6), "door_shut": (door_shut, .75),
    "trunk_open": (trunk_open, .55), "trunk_shut": (trunk_shut, .6), "saved": (saved, .4),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, peak) in SOUNDS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        x = fn()
        assert np.isfinite(x).all(), name
        x = x / (np.abs(x).max() + 1e-9) * peak
        if not name.startswith(("amb", "music", "fire")):
            k = min(len(x), 400); x[-k:] *= np.linspace(1, 0, k)
        tmp = "/tmp/_%s.wav" % name
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, name + ".ogg")], check=True)
        os.remove(tmp)


if __name__ == "__main__":
    main()
