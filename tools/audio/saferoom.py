"""Muzyka bezpiecznego pokoju: assets/audio/music_safe.ogg.

Tak jak na PlayStation gra tu krótka partytura na próbkach prawdziwych instrumentów, a na wierzch idzie długi, ciemny pogłos.
Własna kompozycja w cis-moll: trwający pad, wędrujące smyczki i oszczędne pianino z echem.

  apt install fluidsynth fluid-soundfont-gm ffmpeg    (próbki FluidR3 GM, licencja MIT)
  pip install numpy mido
  python saferoom.py [plik.ogg]
"""
import os
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor

import mido
import numpy as np

SR = 32000
FONT = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "audio", "music_safe.ogg"))
BEAT = 60 / 63
BAR, BARS, TAIL = 4 * BEAT, 32, 9.0
rng = np.random.default_rng(1998)

# takt: (bas, akord, ewentualnie [(uderzenie, akord)] w środku taktu)
A = [(37, (56, 59, 63, 64)), (33, (56, 61, 64)), (42, (57, 61, 64, 68)), (44, (54, 61, 63), [(2, (54, 60, 63))]),
     (37, (56, 61, 64)), (35, (56, 59, 64)), (38, (57, 61, 66)), (32, (54, 57, 60, 63))]
B = [(42, (57, 61, 64)), (40, (56, 61, 64)), (39, (57, 61, 66)), (44, (54, 60, 63)), (33, (56, 61, 64)), (35, (56, 63, 66)), (37, (56, 61, 64)), (36, (56, 61, 63), [(2, (56, 60, 63))])]
C = [(33, (56, 61, 64)), (32, (54, 59, 63)), (42, (57, 61, 64, 68)), (38, (56, 61, 66)), (33, (56, 61, 64)), (32, (54, 59, 63)), (38, (57, 61, 66)), (32, (54, 61, 63), [(2, (54, 60, 63))])]
CHORDS = A + B + A + C

# melodie: (takt, uderzenie, nuta, długość w uderzeniach, siła)
PIANO = [
    (0, 0, 80, 3, 62), (0, 1.5, 76, 2, 50), (0, 2, 75, 3, 54), (1, 0, 73, 4, 56), (1, 2.5, 76, 2, 46), (2, 0, 69, 3, 52), (2, 1, 73, 3, 50), (2, 2, 80, 3, 60), (3, 0, 78, 3, 56), (3, 1.5, 75, 2, 48), (3, 2.5, 72, 3, 50),
    (4, 0, 76, 3, 58), (4, 1, 80, 3, 56), (4, 2, 83, 4, 64), (5, 0, 80, 3, 56), (5, 2, 78, 2, 50), (5, 3, 76, 2, 46), (6, 0, 78, 3, 58), (6, 1.5, 73, 2, 48), (6, 2.5, 69, 3, 46), (7, 0, 68, 3, 50), (7, 1, 69, 3, 48), (7, 2, 72, 4, 54),
    (9, 2, 80, 2, 40), (9, 3, 76, 3, 38), (11, 2, 81, 2, 42), (11, 3, 80, 3, 40), (13, 2, 78, 2, 44), (13, 3, 83, 3, 46), (15, 2, 75, 2, 44), (15, 3, 72, 3, 40),
    (16, 0, 80, 3, 66), (16, 1.5, 76, 2, 54), (16, 2, 75, 2, 56), (16, 3, 73, 2, 50), (17, 0, 73, 3, 58), (17, 1.5, 76, 2, 50), (17, 2.5, 81, 3, 58), (18, 0, 80, 3, 60), (18, 1, 76, 2, 50), (18, 2, 73, 3, 54), (19, 0, 75, 3, 56), (19, 1.5, 78, 2, 52), (19, 2.5, 72, 3, 52),
    (20, 0, 76, 3, 62), (20, 1, 80, 3, 60), (20, 2, 85, 4, 68), (21, 0, 83, 3, 60), (21, 1.5, 80, 2, 52), (21, 3, 78, 2, 48), (22, 0, 81, 3, 60), (22, 1.5, 78, 2, 50), (22, 2.5, 73, 3, 50), (23, 0, 75, 2, 54), (23, 1, 72, 3, 50), (23, 2, 69, 2, 46), (23, 3, 68, 4, 46),
]
OCTAVES = [(16, 25), (17, 33), (18, 30), (19, 32), (20, 25), (21, 35), (22, 26), (23, 32), (0, 25)]  # przy powrocie tematu
STRINGS = [
    (8, 0, 69, 2, 62), (8, 2, 68, 2, 58), (9, 0, 68, 3, 62), (9, 3, 66, 1, 54), (10, 0, 69, 2, 66), (10, 2, 73, 2, 68), (11, 0, 72, 2, 66), (11, 2, 69, 1, 60), (11, 3, 68, 1, 58),
    (12, 0, 71, 3, 68), (12, 3, 73, 1, 66), (13, 0, 75, 2, 72), (13, 2, 71, 2, 66), (14, 0, 76, 2, 74), (14, 2, 73, 2, 68), (15, 0, 72, 2, 66), (15, 2, 68, 2, 60),
    (16, 0, 68, 4, 50), (17, 0, 69, 2, 50), (17, 2, 71, 2, 50), (18, 0, 73, 4, 54), (19, 0, 73, 2, 54), (19, 2, 72, 2, 52), (20, 0, 71, 2, 54), (20, 2, 73, 2, 56), (21, 0, 71, 4, 54), (22, 0, 69, 2, 54), (22, 2, 66, 2, 50), (23, 0, 69, 2, 50), (23, 2, 66, 2, 46)]
BOX = [
    (24, 0, 88, 2, 50), (24, 1, 85, 2, 44), (24, 2, 80, 3, 46), (25, 0, 87, 2, 48), (25, 1, 83, 2, 42), (25, 2, 78, 3, 44), (26, 0, 85, 2, 48), (26, 1, 81, 2, 42), (26, 2, 76, 2, 44), (26, 3, 80, 2, 40), (27, 0, 80, 3, 46), (27, 1.5, 78, 3, 40),
    (28, 0, 88, 2, 50), (28, 1, 92, 2, 46), (28, 2, 85, 3, 46), (29, 0, 87, 2, 46), (29, 1, 83, 2, 42), (29, 2.5, 78, 3, 40), (30, 0, 81, 2, 46), (30, 1, 78, 2, 40), (30, 2, 73, 3, 42), (31, 0, 75, 3, 42), (31, 2, 72, 4, 38)]


def score():
    """Osobna lista nut dla każdego instrumentu: (początek w sekundach, nuta, długość, siła)."""
    at = lambda bar, beat: (bar * 4 + beat) * BEAT
    human = lambda: rng.uniform(0, .018)
    s = {k: [] for k in ("piano", "strings", "low", "harp", "box", "choir")}
    for bar, beat, n, d, v in PIANO:
        s["piano"].append((at(bar, beat) + human(), n, d * BEAT, v))
    for bar, n in OCTAVES:
        for k in (0, 12):
            s["piano"].append((at(bar, 0) + human(), n + k, 3.8 * BEAT, 54 if bar else 40))
    for bar, beat, n, d, v in STRINGS:
        s["strings"].append((at(bar, beat), n, d * BEAT + .25, v))
    for bar, beat, n, d, v in BOX:
        s["box"].append((at(bar, beat) + human(), n, d * BEAT, v))
    for i, (bass, first, *more) in enumerate(CHORDS):
        parts = [(0, first)] + (more[0] if more else [])
        if i < 24:
            s["low"].append((at(i, 0), bass, 4 * BEAT + .3, 50 if i < 8 else 60))
        for k, (beat, chord) in enumerate(parts):
            end = parts[k + 1][0] if k + 1 < len(parts) else 4
            for n in chord:
                if i >= 8:
                    s["choir" if i >= 16 else "strings"].append((at(i, beat), n, (end - beat) * BEAT + .35, 40 if i >= 24 else 46))
        if 8 <= i < 16:  # harfa rozkłada akord ósemkami
            tones = [bass + 12] + list(first) + [n + 12 for n in first]
            for k, j in enumerate((0, 1, 2, 3, 4, 3, 2, 1)):
                s["harp"].append((at(i, k / 2) + human(), tones[min(j, len(tones) - 1)] + (12 if k == 4 and i % 2 else 0), 2 * BEAT, 44 + 8 * (k == 0) + int(rng.integers(0, 6))))
    return s


def play(notes, program, tmp):
    """Gra partię na jednym instrumencie, bez pogłosu, i oddaje stereo."""
    mid, tr, ev = mido.MidiFile(ticks_per_beat=960), mido.MidiTrack(), []
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=500000))  # 1 s = 1920 taktów zegara
    for m in (mido.Message("program_change", program=program), mido.Message("control_change", control=91, value=0), mido.Message("control_change", control=93, value=0)):
        tr.append(m)
    for t, n, d, v in notes:
        ev += [(t, 1, n, v), (t + d, 0, n, 0)]
    last = 0
    for t, on, n, v in sorted(ev):
        k = round(t * 1920)
        tr.append(mido.Message("note_on" if on else "note_off", note=n, velocity=v, time=k - last))
        last = k
    tr.append(mido.Message("control_change", control=7, value=100, time=1920 * 4))
    path = os.path.join(tmp, "%d.mid" % program)
    mid.save(path)
    subprocess.run(["fluidsynth", "-ni", "-R", "0", "-C", "0", "-g", "0.8", "-r", str(SR), "-F", path + ".wav", FONT, path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(path + ".wav") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768
    out = np.zeros((int((BARS * BAR + TAIL) * SR), 2))
    k = min(len(x), len(out))
    out[:k] = x[:k]
    return out


def fast(n):
    """Najbliższa długość 2^a, 3*2^a albo 5*2^a, dla której transformata jest szybka."""
    return min(k * 2 ** int(np.ceil(np.log2(n / k))) for k in (1, 3, 5))


def band(x, lo, hi, soft=1.5):
    m = fast(len(x))
    f = np.fft.rfftfreq(m, 1 / SR)[:, None] + 1e-6
    g = 1 / (1 + (f / hi) ** (2 * soft))
    if lo:
        g = g / (1 + (lo / f) ** (2 * soft))
    return np.fft.irfft(np.fft.rfft(x, m, axis=0) * g, m, axis=0)[:len(x)]


def level(x, rms):
    loud = np.abs(x).max(1) > 1e-4
    return x * rms / (np.sqrt((x[loud] ** 2).mean()) + 1e-9)


def echo(x, sec, feedback, times=5):
    """Echo przeskakujące między lewą a prawą stroną."""
    y, k = x.copy(), int(sec * SR)
    for i in range(1, times + 1):
        d = x[:-k * i, ::-1 if i % 2 else 1] * feedback ** i
        y[k * i:] += band(d, 200, 3800 - 450 * i) * (np.array([1.3, .5]) if i % 2 else np.array([.5, 1.3]))
    return y


def pad():
    """Syntezatorowe tło: rozstrojone piły za wolno oddychającym filtrem."""
    n = int((BARS * BAR + TAIL) * SR)
    dark, bright = np.zeros((n, 2)), np.zeros((n, 2))
    for i, (bass, first, *more) in enumerate(CHORDS):
        parts = [(0, first)] + (more[0] if more else [])
        for k, (beat, chord) in enumerate(parts):
            end = parts[k + 1][0] if k + 1 < len(parts) else 4
            d = (end - beat) * BEAT + 2.4
            t = np.arange(int(d * SR)) / SR
            e = np.clip(np.minimum(t / 1.3, (d - t) / 2.3), 0, 1) ** 1.3
            i0 = int((i * 4 + beat) * BEAT * SR)
            for note in (bass, bass + 12) + tuple(chord):
                f = 440 * 2 ** ((note - 69) / 12)
                for side in (0, 1):
                    w = sum(2 * ((f * (1 + c + side * .0007) * t + rng.random()) % 1) - 1 for c in (-.0035, 0, .0031))
                    m = min(len(w), n - i0)
                    dark[i0:i0 + m, side] += (w * e)[:m] * (.8 if note < 50 else 1)
    bright = band(dark, 60, 1500, 1.2)
    dark = band(dark, 40, 520, 1.2)
    t = np.arange(n) / SR
    k = (.5 - .5 * np.cos(2 * np.pi * t / (BAR * 8)))[:, None]
    return dark + bright * (.10 + .28 * k)


def hall(x, sec=4.2, wet=.42):
    n = int(sec * SR)
    ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR / (sec * .21))[:, None]
    ir[:int(.022 * SR)] = 0
    ir = band(ir, 160, 2600)
    ir /= np.sqrt((ir ** 2).sum(0))
    m = fast(len(x) + n)
    y = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(x)]
    return x * (1 - wet * .35) + y * wet


def main():
    s = score()
    with tempfile.TemporaryDirectory() as tmp:
        programs = dict(piano=0, strings=49, low=48, harp=46, box=10, choir=52)
        with ThreadPoolExecutor(4) as pool:
            parts = dict(zip(programs, pool.map(lambda k: play(s[k], programs[k], tmp), programs)))
    x = level(pad(), .050)
    x += level(echo(band(parts["piano"], 60, 3400), BEAT * .75, .42), .052)
    x += level(band(parts["strings"], 120, 3600), .040) + level(band(parts["low"], 40, 900), .026) + level(band(parts["choir"], 150, 2600), .026)
    x += level(echo(band(parts["harp"], 90, 4200), BEAT * .75, .3, 3), .022) + level(echo(band(parts["box"], 200, 5200), BEAT * .75, .48), .024)
    x = hall(x)
    size = int(BARS * BAR * SR)  # wybrzmienie końca wraca na początek, więc pętli nie słychać
    y = x[:size].copy()
    y[:len(x) - size] += x[size:]
    mid = y.mean(1, keepdims=True)
    y = mid * 1.2 + (y - mid) * .55  # węższe stereo, żeby na jednym głośniku nic nie znikało
    y = np.tanh(y / np.abs(y).max() * 1.15) / np.tanh(1.15) * .72
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    raw = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "4", out], input=raw, check=True)
    print("%.1f s, %d kB" % (size / SR, os.path.getsize(out) // 1024))


main()
