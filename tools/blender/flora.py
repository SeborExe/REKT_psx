"""Drzewa i krzewy: gałęzie rosną z pnia po łukach, a na nich siedzą pojedyncze liście i igły.

Każdy model powstaje raz i jest potem kopiowany, więc może mieć dziesiątki tysięcy trójkątów.
"""
import math

import numpy as np


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Plant:
    """Zbiera siatkę: materiał 0 to kora (gładko cieniowana), materiał 1 to liście."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.v, self.f, self.idx, self.n = [], [], [], 0

    def _add(self, v, f, mat):
        self.v.append(v)
        self.f.append(np.asarray(f) + self.n)
        self.idx.append(np.full(len(f), mat))
        self.n += len(v)

    def tube(self, pts, r, seg, lobes=None):
        """Rura po łamanej. Kolejne przekroje obracają się razem z nią, więc nic się nie skręca."""
        pts, r = np.asarray(pts, float), np.asarray(r, float)
        d = _unit(np.gradient(pts, axis=0))
        side = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < .9 else (1, 0, 0))
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        rings = []
        for i in range(len(pts)):
            side = _unit(side - d[i] * side.dot(d[i]))
            ring = np.outer(np.cos(a), side) + np.outer(np.sin(a), np.cross(d[i], side))
            k = r[i] if lobes is None else (r[i] * lobes(a, i))[:, None]
            rings.append(pts[i] + ring * k)
        q = np.arange(seg)
        w = (q + 1) % seg
        f = [np.stack([i * seg + q, i * seg + w, (i + 1) * seg + w, (i + 1) * seg + q], 1) for i in range(len(pts) - 1)]
        self._add(np.concatenate(rings), np.concatenate(f), 0)

    def limb(self, p, d, length, r0, r1, n, seg, wander=.12, lift=0.0, lobes=None):
        """Gałąź: idzie w kierunku d, lekko błądzi i zadziera się (lift > 0) albo zwisa (lift < 0)."""
        pts, d = [np.asarray(p, float)], _unit(np.asarray(d, float))
        for _ in range(n):
            d = _unit(d + self.rng.normal(0, wander, 3) + (0, 0, lift / n))
            pts.append(pts[-1] + d * length / n)
        t = np.linspace(0, 1, n + 1)
        self.tube(pts, r0 + (r1 - r0) * t ** .8, seg, lobes)
        return np.array(pts)

    def fork(self, d, angle, turn):
        """Kierunek odrostu: odchylony od d o kąt angle, obrócony wokół niego o turn."""
        side = _unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .95 else (1, 0, 0)))
        up = np.cross(side, d)
        return _unit(d * math.cos(angle) + (side * math.cos(turn) + up * math.sin(turn)) * math.sin(angle))

    def blades(self, base, d, length, width, fold=.35):
        """Liście: cztery wierzchołki, dwa trójkąty zgięte wzdłuż nerwu."""
        n = len(base)
        d = _unit(d)
        side = _unit(np.cross(d, self.rng.normal(size=(n, 3))))
        up = np.cross(d, side)
        length, width = np.broadcast_to(length, n)[:, None], np.broadcast_to(width, n)[:, None]
        mid = base + d * length * .45 + up * width * fold
        v = np.stack([base, mid + side * width / 2, base + d * length, mid - side * width / 2], 1).reshape(-1, 3)
        k = np.arange(n)[:, None] * 4
        self._add(v, np.concatenate([k + (0, 1, 2), k + (0, 2, 3)]), 1)

    def make(self):
        faces = [q for block in self.f for q in block.tolist()]
        return np.concatenate(self.v).tolist(), faces, np.concatenate(self.idx).tolist()


def along(pts, t):
    """Punkt i kierunek w ułamku t długości łamanej."""
    s = min(t, .9999) * (len(pts) - 1)
    i = int(s)
    d = pts[i + 1] - pts[i]
    return pts[i] + d * (s - i), d / np.linalg.norm(d)


def _roots(rng, count, reach):
    """Pień rozszerza się przy ziemi w kilka nabiegów korzeniowych."""
    ph, k = rng.uniform(0, 6.28), rng.uniform(.03, .07)

    def lobes(a, i):
        near = max(0.0, 1 - i / 4) ** 2
        return 1 + near * reach * (.45 + .55 * np.cos(a * count + ph)) + k * np.sin(a * 3 + i * .5) + k * .7 * np.sin(a * 5 - i * .3)
    return lobes


def broadleaf(seed, leaf=(.105, .062), density=1.0):
    """Drzewo liściaste o wysokości sześciu metrów."""
    p = Plant(seed)
    g = p.rng
    trunk = p.limb((0, 0, -.25), (g.uniform(-.1, .1), g.uniform(-.1, .1), 1), 4.5, .215, .05, 14, 16, .055, .25, _roots(g, 5, .75))
    twigs, turn = [], g.uniform(0, 6.28)

    def sprout(pts, level, length, r):
        """Odrosty wzdłuż gałęzi: coraz krótsze ku końcowi, ułożone spiralą."""
        nonlocal turn
        count = (0, 6, 6)[level]
        for i in range(count):
            t = .25 + .75 * (i + g.uniform(.2, .8)) / count
            q, d = along(pts, t)
            turn += 2.4 + g.uniform(-.4, .4)
            l = length * (1.15 - .55 * t) * g.uniform(.8, 1.2)
            e = p.fork(d, g.uniform(.6, 1.05), turn)
            if level == 1:
                b = p.limb(q, e, l, r * .5, r * .16, 5, 6, .13, .35)
                sprout(b, 2, l * .52, r * .3)
                twigs.append(b)
            else:
                twigs.append(p.limb(q, e, l, r * .4, .004, 3, 4, .16, .1))

    n = 11
    for i in range(n):
        t = .49 + .49 * (i + g.uniform(.1, .9)) / n
        q, d = along(trunk, t)
        turn += 2.4 + g.uniform(-.3, .3)
        l = 2.7 * (1.15 - .62 * t) * g.uniform(.85, 1.15)
        r = .115 * (1.25 - t)
        b = p.limb(q, p.fork(d, g.uniform(.75, 1.1) * (1.15 - .4 * t), turn), l, r, r * .25, 8, 8, .12, .55)
        sprout(b, 1, l * .55, r)
        twigs.append(b[4:])
    twigs.append(trunk[-3:])

    pos, out = [], []
    for w in twigs:
        for _ in range(int(44 * density)):
            q, d = along(w, g.uniform(.15, 1) ** .7)
            q = q + g.normal(0, .075, 3)
            if q[2] < 1.95:
                continue  # pod koroną zostaje miejsce, żeby było widać, kto pod nią stoi
            pos.append(q)
            out.append(d * .5 + g.normal(0, .8, 3) + (0, 0, -.25))
    size = g.uniform(.7, 1.25, len(pos))
    p.blades(np.array(pos), np.array(out), leaf[0] * size, leaf[1] * size)
    return p.make()


def conifer(seed):
    """Świerk o wysokości dziesięciu metrów: okółki zwisających gałęzi z igłami."""
    p = Plant(seed)
    g = p.rng
    trunk = p.limb((0, 0, -.4), (g.uniform(-.02, .02), g.uniform(-.02, .02), 1), 10.4, .19, .012, 16, 12, .012, .02, _roots(g, 6, .5))
    pos, out, z = [], [], 1.0
    while z < 9.75:
        t = (z - 1.0) / 8.9
        reach = 2.25 * (1 - t) ** .85 + .14
        n, turn = 7 if t < .7 else 5, g.uniform(0, 6.28)
        for i in range(n):
            a = turn + 2 * math.pi * (i + g.uniform(-.25, .25)) / n
            l = reach * g.uniform(.72, 1.12)
            q, _ = along(trunk, (z + g.uniform(-.09, .09) + .4) / 10.4)
            sag = .10 + .42 * (1 - t)
            b = p.limb(q, (math.cos(a), math.sin(a), .30 - sag), l, .010 + .013 * l, .004, 6, 4, .05, .22 - sag * .6)
            # gałązki boczne układają się w płaski wachlarz i lekko zwisają
            side = _unit(np.cross(b[-1] - b[0], (0, 0, 1)))
            m = max(3, int(l / .085))
            for j in range(m):
                s = .12 + .88 * (j + .5) / m
                q, d = along(b, s)
                w = (.12 + .34 * l * (1 - s) ** .8) * g.uniform(.75, 1.15)
                e = _unit(d * .75 + side * (1 if j % 2 else -1) + (0, 0, g.uniform(-.42, -.12)))
                k = max(5, int(w / .021))
                u = np.sort(g.uniform(0, 1, k))[:, None]
                pos.append(q + e * w * u - np.array((0, 0, .16 * w)) * u ** 2)
                out.append(e * .75 + g.normal(0, .55, (k, 3)) + (0, 0, .1))
        z += .17 + .06 * (1 - t)
    pos, out = np.concatenate(pos), np.concatenate(out)
    p.blades(pos, out, g.uniform(.07, .125, len(pos)), .024, .1)
    return p.make()


def bare(seed):
    """Suche drzewo o wysokości pięciu metrów, z powykręcanymi konarami."""
    p = Plant(seed)
    g = p.rng
    trunk = p.limb((0, 0, -.2), (g.uniform(-.15, .15), g.uniform(-.15, .15), 1), 3.6, .19, .05, 12, 14, .11, .3, _roots(g, 5, .8))
    turn = g.uniform(0, 6.28)

    def sprout(pts, level, length, r):
        nonlocal turn
        for i in range((7, 5, 4, 3)[level]):
            t = (.42 if level == 0 else .22) + (.56 if level == 0 else .78) * (i + g.uniform(.1, .9)) / (7, 5, 4, 3)[level]
            q, d = along(pts, t)
            turn += 2.4 + g.uniform(-.6, .6)
            l, k = length * (1.2 - .6 * t) * g.uniform(.7, 1.25), r * (1.1 - .5 * t)
            b = p.limb(q, p.fork(d, g.uniform(.55, 1.15), turn), l, k, max(.003, k * .3), (8, 6, 4, 3)[level], (8, 6, 5, 4)[level], .2, .25)
            if level < 3:
                sprout(b, level + 1, l * .55, k * .5)
    sprout(trunk, 0, 1.9, .085)
    return p.make()


def bush(seed):
    """Krzew żywopłotu: patyki od ziemi i drobne liście na nierównej kopule."""
    p = Plant(seed)
    g = p.rng
    for _ in range(9):
        a = g.uniform(0, 6.28)
        p.limb((g.uniform(-.1, .1), g.uniform(-.1, .1), 0), (math.cos(a) * .5, math.sin(a) * .5, 1), g.uniform(.5, .8), .011, .004, 4, 4, .15)
    n = 2300
    d = _unit(g.normal(size=(n, 3)))
    lump = 1 + .10 * np.sin(d[:, 0] * 7 + seed) * np.sin(d[:, 1] * 6) + .07 * np.sin(d[:, 2] * 11 + seed)
    c = np.array((0, 0, .45)) + d * (.43, .43, .46) * (lump * g.uniform(.72, 1.06, n))[:, None]
    p.blades(c, d * .5 + g.normal(0, .7, (n, 3)) + (0, 0, .25), g.uniform(.045, .085, n), g.uniform(.028, .045, n))
    return p.make()


def grass(seed, n=40, h=.27, w=.011, r=.17):
    """Kępa trawy: wąskie, wygięte źdźbła."""
    p = Plant(seed)
    g = p.rng
    a, d = g.uniform(0, 6.28, n), r * np.sqrt(g.uniform(0, 1, n))
    base = np.stack([d * np.cos(a), d * np.sin(a), np.zeros(n)], 1)
    lean = np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1) * g.uniform(.1, .55, n)[:, None] + g.normal(0, .12, (n, 3)) * (1, 1, 0)
    side = np.stack([-np.sin(a), np.cos(a), np.zeros(n)], 1) * w / 2
    l = (h * g.uniform(.5, 1.15, n))[:, None]
    mid, tip = base + (lean * .3 + (0, 0, .6)) * l, base + (lean + (0, 0, 1 - .15)) * l
    v = np.stack([base - side, base + side, mid + side * .8, mid - side * .8, tip], 1).reshape(-1, 3)
    k = np.arange(n)[:, None] * 5
    f = np.concatenate([k + (0, 1, 2), k + (0, 2, 3), k + (3, 2, 4)])
    p._add(v, f, 0)
    return p.make()


def wheat(seed):
    """Kępa zboża: cienkie, pochylone źdźbła z kłosami i kilka zeschłych liści."""
    p = Plant(seed)
    g = p.rng
    n, w = 48, .0045
    a, d = g.uniform(0, 6.28, n), .24 * np.sqrt(g.uniform(0, 1, n))
    base = np.stack([d * np.cos(a), d * np.sin(a), np.zeros(n)], 1)
    wind, h = g.normal(0, .10, 2), g.uniform(.62, .92, n)
    lean = np.stack([g.normal(wind[0], .09, n), g.normal(wind[1], .09, n), np.zeros(n)], 1)
    side = np.stack([-np.sin(a), np.cos(a), np.zeros(n)], 1) * w
    mid, tip = base + lean * .35 + np.outer(h * .55, (0, 0, 1)), base + lean + np.outer(h, (0, 0, 1))
    v = np.stack([base - side, base + side, mid + side, mid - side, tip + side * .8, tip - side * .8], 1).reshape(-1, 3)
    k = np.arange(n)[:, None] * 6
    p._add(v, np.concatenate([k + (0, 1, 2), k + (0, 2, 3), k + (3, 2, 4), k + (3, 4, 5)]), 0)
    m = 14
    up = _unit(tip - mid + lean * .8)
    t = np.tile(np.linspace(0, 1, m), n)
    grain = np.repeat(tip, m, 0) + np.repeat(up, m, 0) * (t * .085)[:, None]
    p.blades(grain, np.repeat(up, m, 0) + g.normal(0, .30, (n * m, 3)), .034 * (1.2 - .5 * t), .013, .3)
    q = g.integers(0, n, 26)
    p.blades(base[q] + (tip - base)[q] * g.uniform(.2, .6, 26)[:, None], lean[q] * 3 + g.normal(0, .8, (26, 3)) + (0, 0, .3), g.uniform(.14, .26, 26), .012, .1)
    return p.make()
