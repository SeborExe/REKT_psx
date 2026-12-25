"""Wielki pająk: tułów i odwłok są rzeźbione jak u innych potworów, a nogi to twarde segmenty, każdy przypięty do jednej kości.

    python monsters.py spider

Stopy stoją tam, gdzie każe animacja: legs() liczy z tego obroty segmentów, więc pająk nie ślizga się i może przysiąść, stanąć dęba albo leżeć na grzbiecie.
"""
import math
import os

import numpy as np
from mathutils import Matrix, Vector

import characters as ch
from characters import SKELETON, add
from sculpt import Clay, Model, ball, bead, limb, lumps, mix, slab, spike, spots, tube, unit

BODY = np.array([0, -.05, .42])  # środek tułowia, wokół niego obraca się cała postać
# nogi od przodu: kąt od kierunku patrzenia, skąd wychodzą, a dalej odległość od biodra i wysokość kolana, kostki i stopy
LEGS = {"1": (32, (.115, -.20), (.42, .84), (.84, .34), (1.04, 0)), "2": (66, (.150, -.12), (.38, .80), (.74, .32), (.92, 0)),
        "3": (106, (.150, -.02), (.36, .78), (.70, .31), (.88, 0)), "4": (146, (.115, .07), (.44, .86), (.88, .35), (1.10, 0))}
SIDES = ((".L", 1), (".R", -1))


def joints(n, s):
    """Biodro, kolano, kostka i stopa nogi n po stronie s w pozie spoczynkowej."""
    turn, (x, y), *rest = LEGS[n]
    way = np.array([s * math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0])
    hip = np.array([x * s, y, .43])
    return [hip] + [np.array([hip[0], hip[1], z]) + way * r for r, z in rest]


SPIDER = {"hips": (None, BODY, BODY + (0, 0, .15)), "belly": ("hips", (0, .10, .47), (0, .80, .60))}
for side, x in SIDES:
    SPIDER["fang" + side] = ("hips", (.052 * x, -.335, .415), (.060 * x, -.40, .25))
    SPIDER["palp" + side] = ("hips", (.095 * x, -.30, .41), (.17 * x, -.56, .34))
    for n in LEGS:
        j = joints(n, x)
        for b, k in (("leg", 0), ("mid", 1), ("tip", 2)):
            SPIDER[b + n + side] = ({"leg": "hips", "mid": "leg" + n + side, "tip": "mid" + n + side}[b], j[k], j[k + 1])


def clay():
    c = Clay()
    c.add("hips", ball((0, -.09, .425), (.185, .235, .105)))
    c.add("hips", ball((0, -.27, .445), (.115, .105, .085)), .05)
    for s in (1, -1):
        for n in LEGS:                                                            # guzy, z których wychodzą nogi
            c.add("hips", ball(joints(n, s)[0] * [1, 1, 0] + [0, 0, .415], (.052, .052, .050)), .03)
        c.add("fang" + (".L" if s > 0 else ".R"), limb((.050 * s, -.335, .425), (.058 * s, -.385, .315), .050, .036), .012)
    c.cut(ball((0, -.03, .54), (.028, .085, .030)), .03)                          # bruzda na grzbiecie
    c.add("hips", limb((0, .08, .45), (0, .19, .485), .052, .048), .03)
    c.add("belly", ball((0, .51, .565), (.285, .37, .270)), .03)
    c.add("belly", ball((0, .30, .56), (.185, .16, .180)), .06)
    c.add("belly", ball((0, .82, .50), (.075, .10, .065)), .06)                   # kądziołki
    c.bump = lambda p: .009 * lumps(p, .075, 5) * (p[..., 1] > .2) + .004 * lumps(p, .03, 9)
    return c


def color(P, N, K):
    x, y, z = P.T
    fine, hair = lumps(P, .014, 71), np.sin(P @ np.array([150, 60, 90], np.float32) + 4 * lumps(P, .05, 73))
    c = np.zeros((len(P), 3), np.float32) + np.array([.215, .150, .105], np.float32)
    c = mix(c, (.10, .065, .055), spots(P, .11, 81, -.05, .5) * .85)
    # odwłok: jasny, poszarpany rysunek wzdłuż grzbietu i rdzawe boki
    up = np.clip((z - .56) / .10, 0, 1) * (y > .17)
    wide = .050 + .050 * np.abs(np.sin((y - .20) * 11.5)) + .020 * lumps(P, .06, 91)
    c = mix(c, (.50, .38, .20), up * np.clip((wide - np.abs(x)) / .018, 0, 1) * .95)
    c = mix(c, (.16, .035, .03), up * np.clip((.020 + .012 * np.sin(y * 40) - np.abs(x)) / .010, 0, 1) * .9)
    c = mix(c, (.36, .115, .055), (y > .17) * np.clip((.60 - z) / .14, 0, 1) * np.clip(.5 + lumps(P, .10, 95), 0, 1) * .75)
    c = mix(c, (.50, .42, .27), (y > .17) * spots(P, .055, 97, .55, .12) * .75)
    # nogi: czarne segmenty z rudymi obrączkami przy stawach
    leg = K == 3
    if leg.any():
        d = np.full(len(P), 9., np.float32)
        ankle = d.copy()
        for n in LEGS:
            for _, s in SIDES:
                j = joints(n, s)
                d = np.minimum(d, np.linalg.norm(P - j[1], axis=1))
                ankle = np.minimum(ankle, np.linalg.norm(P - j[2], axis=1))
        q = mix(np.zeros_like(c) + np.array([.150, .095, .070], np.float32), (.055, .038, .036), np.clip(.5 + lumps(P, .06, 101), 0, 1))
        band = np.maximum(np.clip((.085 - np.abs(d - .10)) / .03, 0, 1) * .9, np.clip((.05 - np.abs(ankle - .075)) / .02, 0, 1))
        q = mix(q, (.235, .145, .080), band * .8)
        q = mix(q, (.05, .035, .035), np.clip((.10 - z) / .08, 0, 1) * .8)
        c = np.where(leg[:, None], q, c)
    c *= (1.85 + .34 * hair + .16 * fine)[:, None]  # wnętrza są ciemne, więc ciemny pająk zniknąłby w cieniu
    wet = np.clip(N[:, 2] * .8 + .25 * lumps(P, .04, 111) - .72, 0, 1)
    c = mix(c, (.72, .66, .58), np.clip(wet, 0, .22) * (y < .15))
    c = np.where((K == 1)[:, None], mix(np.zeros_like(c) + np.array([.10, .035, .03], np.float32), (.70, .55, .30), np.clip((.30 - z) / .10, 0, 1) * .5), c)
    glint = np.clip((N[:, 2] * .7 - N[:, 1] * .7 - .82) / .1, 0, 1)
    eye = mix(np.zeros_like(c) + np.array([.10, .008, .012], np.float32), (.95, .85, .8), glint)
    c = np.where((K == 2)[:, None], eye, c)
    return np.where((K == 4)[:, None], np.array([.13, .09, .075], np.float32), c)


def spider(export):
    SKELETON.clear()
    SKELETON.update({b: (p, Vector(a), Vector(e)) for b, (p, a, e) in SPIDER.items()})
    m = Model(clay(), list(SPIDER), ((-.34, -.50, .20), (.34, 1.0, .92)), .0065, (1000, 1000), lambda v: (v[:, 1] > .19).astype(int), .012)
    rng = np.random.default_rng(41)
    for side, s in SIDES:
        for n in LEGS:
            j = joints(n, s)
            thick = 1.45 if n in "14" else 1.3
            for bone, a, b, radii in (("leg", 0, 1, (.034, .046, .040, .030)), ("mid", 1, 2, (.036, .035, .027, .019)), ("tip", 2, 3, (.023, .018, .011, .003))):
                p = [j[a] + (j[b] - j[a]) * t for t in (0, .30, .72, 1)]
                p[1][2] += .012; p[2][2] += .010
                m.stick(spike(p, [r * thick for r in radii], 6), bone + n + side, 3)
                along = unit(j[b] - j[a])
                for _ in range(4 if bone != "tip" else 3):                          # szczecina
                    t, w = rng.uniform(.12, .9), unit(np.cross(along, rng.normal(size=3)))
                    root = j[a] + (j[b] - j[a]) * t + w * .012
                    m.stick(spike([root, root + w * rng.uniform(.055, .085) + along * .035], [.0065, .0008], 3), bone + n + side, 4)
        m.stick(spike([(.057 * s, -.388, .335), (.066 * s, -.425, .280), (.052 * s, -.415, .215), (.030 * s, -.385, .170)], [.026, .021, .012, .001], 5), "fang" + side, 1)
        m.stick(spike([(.090 * s, -.29, .41), (.135 * s, -.41, .475), (.165 * s, -.50, .43), (.170 * s, -.56, .33)], [.026, .024, .020, .008], 5), "palp" + side, 3)
        for x, y, z, r in ((.030, -.362, .487, .0215), (.074, -.338, .487, .0165), (.034, -.318, .523, .0125), (.092, -.292, .505, .0120)):
            m.stick(bead((x * s, y, z), r, 7, 4), "hips", 2)
    for _ in range(26):                                                             # kępki szczeciny na odwłoku
        d = unit(rng.normal(size=3) * [1, 1, .8] + [0, .25, .55])
        root = np.array([0, .51, .565]) + d * [.275, .36, .262]
        m.stick(spike([root, root + d * rng.uniform(.05, .085) + [0, .03, 0]], [.008, .0008], 3), "belly", 4)
    ob = m.build("body", lambda q, k: np.where(k == 3, .62, np.where(k == 4, .25, np.where(k == 2, 1.6, 1.0))))
    m.paint(ob, color, os.path.join(ch.OUT, "spider.png"))
    export("spider", ob, anims, Planted)


class Planted(ch.Animator):
    """Wysokość podaje sama poza, w "air", bo stopy i tak liczy legs()."""

    def solve(self, pose):
        return 0.0


# -------------------------------------------------------------------- ruch ---
own = lambda d, n: np.array([d, n, np.cross(d, n)]).T
deg = lambda m: tuple(math.degrees(v) for v in Matrix(m.tolist()).to_euler("XYZ"))
FEET = {n + side: joints(n, s)[3] for n in LEGS for side, s in SIDES}


def segments(name, way, dirs):
    """Obroty trzech segmentów nogi leżącej w pionowej płaszczyźnie way. dirs: kierunki segmentów (w bok, w górę)."""
    n, side = name[0], name[1:]
    j = joints(n, 1 if side == ".L" else -1)
    flat = unit((j[1] - j[0]) * [1, 1, 0])
    up = np.array([0, 0, 1.])
    n0, n1, last, out = np.cross(up, flat), np.cross(up, way), np.eye(3), {}
    for k, (bone, d) in enumerate(zip(("leg", "mid", "tip"), dirs)):
        r = own(unit(way * d[0] + up * d[1]), n1) @ own(unit(j[k + 1] - j[k]), n0).T
        out[bone + n + side] = deg(last.T @ r)
        last = r
    return out


def standing(name, foot):
    """Noga, której stopa ma stać w punkcie foot, podanym w osiach tułowia."""
    j = joints(name[0], 1 if name[1:] == ".L" else -1)
    size = lambda v: np.array([np.linalg.norm(v[:2]), v[2]])
    a, b, tip = np.linalg.norm(j[1] - j[0]), np.linalg.norm(j[2] - j[1]), size(j[3] - j[2])
    way = unit((foot - j[0]) * [1, 1, 0])
    w = np.array([np.dot(foot - j[0], way), foot[2] - j[0][2]]) - tip
    d = min(np.linalg.norm(w), (a + b) * .995)
    d = max(d, abs(a - b) * 1.05)
    t, k = math.atan2(w[1], w[0]), math.acos(np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1))
    knee = np.array([math.cos(t + k), math.sin(t + k)]) * a
    return segments(name, way, (knee, unit(w) * d - knee, tip))


def curled(name, turn, angles):
    """Noga ułożona wprost: turn to kąt od kierunku patrzenia, angles: o ile stopni nad poziomem idą kolejne segmenty."""
    s = 1 if name[1:] == ".L" else -1
    way = np.array([s * math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0])
    return segments(name, way, [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in angles])


def legs(tilt=(0, 0, 0), move=(0, 0, 0), feet=None, free=None, **more):
    """Cała poza: tilt i move ustawiają tułów, feet przesuwa stopy względem spoczynku, a free podaje nogi, które nie stoją na ziemi."""
    r = ch.turned(np.array(tilt, float))
    q = {"hips": tilt, "at": tuple(move[:2]), "air": move[2], **{k.replace("_", "."): v for k, v in more.items()}}
    for name, at in FEET.items():
        if free and name in free:
            q.update(curled(name, *free[name]))
        else:
            q.update(standing(name, r.T @ (at + np.array((feet or {}).get(name, (0, 0, 0)), float) - BODY - move) + BODY))
    return q


def anims(A):
    jaws = lambda a: {"fang_L": (a * .8, 0, -a * .35), "fang_R": (a * .8, 0, a * .35)}
    each = lambda f: {n + side: f(n, side) for n in LEGS for side, _ in SIDES}
    wave = lambda t: legs((1.6 * math.sin(t), 0, 1.2 * math.sin(t + 1)), (0, 0, .014 * math.sin(t)), feet={"1.L": (0, 0, .05 * max(0, math.sin(2 * t)) ** 3), "1.R": (0, -.03 * max(0, -math.sin(t)) ** 3, .10 * max(0, -math.sin(t)) ** 3)},
                          belly=(3 * math.sin(t + .6), 0, 0), palp_L=(12 * math.sin(3 * t), 0, 0), palp_R=(12 * math.sin(3 * t + 2), 0, 0), **jaws(-6 + 5 * math.sin(2 * t)))
    A.make("idle", [(2.4 * i / 24, wave(2 * math.pi * i / 24)) for i in range(25)])
    REACH, STANCE = .44, .58  # krok i część cyklu, w której stopa stoi: 0,6 s to 1,26 m/s

    def gait(t):
        feet = {}
        for i, n in enumerate(LEGS):
            for j, (side, _) in enumerate(SIDES):
                p = (t + .5 * ((i + j) % 2) + .07 * i) % 1
                feet[n + side] = (0, -REACH / 2 + REACH * p / STANCE, 0) if p < STANCE else (0, REACH / 2 - REACH * (1 - math.cos(math.pi * (p - STANCE) / (1 - STANCE))) / 2, .15 * math.sin(math.pi * (p - STANCE) / (1 - STANCE)))
        a = 2 * math.pi * t
        return legs((1.5 * math.sin(2 * a), 2.2 * math.sin(a), 2.5 * math.cos(a)), (0, 0, -.02 + .012 * math.sin(2 * a)), feet, belly=(3 * math.sin(2 * a + 1), 0, 4 * math.sin(a)), palp_L=(14 * math.sin(2 * a), 0, 0), palp_R=(14 * math.cos(2 * a), 0, 0), **jaws(-4))
    A.make("walk", [(.6 * i / 18, gait(i / 18)) for i in range(19)])
    rest = legs()
    crouch = legs((4, 0, 0), (0, .03, -.13), belly=(-4, 0, 0), **jaws(6))
    fore = lambda a, b, c, turn=24: {"1.L": (turn, (a, b, c)), "1.R": (turn, (a, b, c))}
    rear = lambda k, shake=0: legs((-30, shake * .5, shake), (0, .10, .11), free={"1.L": (22, (62 + 8 * k, 44 + 14 * k, 60)), "1.R": (22, (62 - 8 * k, 44 - 14 * k, 60)), "2.L": (48, (58 - 6 * k, 10, -30)), "2.R": (48, (58 + 6 * k, 10, -30))}, belly=(16, 0, 0), palp_L=(-30, 0, 0), palp_R=(-30, 0, 0), **jaws(-34))
    A.make("roar", [(0, rest), (.16, crouch), (.36, rear(0))] + [(.36 + .09 * i, rear((-1) ** i, 3 * (-1) ** i)) for i in range(1, 8)] + [(1.25, legs((3, 0, 0), (0, 0, -.05))), (1.4, rest)])
    # plucie: cofa się, nabrzmiewa i wyrzuca przód do góry; kwas leci w 0,42 s
    back = legs((13, 0, 0), (0, .17, -.06), belly=(-16, 0, 0), palp_L=(20, 0, 0), palp_R=(20, 0, 0), **jaws(8))
    A.make("spit", [(0, rest), (.18, back), (.34, add(back, {"belly": (-6, 0, 0)})), (.42, legs((-20, 0, 0), (0, -.16, .06), belly=(14, 0, 0), palp_L=(-34, 0, 0), palp_R=(-34, 0, 0), **jaws(-40))), (.54, legs((-15, 0, 0), (0, -.13, .04), belly=(9, 0, 0), **jaws(-30))), (.85, rest)])
    # ugryzienie: skok całym ciałem, przednie nogi chwytają; kły dochodzą w 0,28 s
    coil = legs((8, 0, 0), (0, .20, -.10), belly=(-10, 0, 0), free=fore(66, 30, -30), **jaws(-26))
    lunge = legs((-16, 0, 0), (0, -.34, .13), belly=(16, 0, 0), free=fore(30, -8, -50, 14), palp_L=(-24, 0, 0), palp_R=(-24, 0, 0), **jaws(-46))
    clamp = legs((6, 0, 0), (0, -.36, .05), belly=(6, 0, 0), free=fore(24, -30, -70, 10), **jaws(16))
    A.make("bite", [(0, rest), (.16, coil), (.26, lunge), (.31, clamp), (.42, clamp), (.72, rest)])
    A.make("hit", [(0, rest), (.05, legs((-12, 6, 5), (.02, .12, -.12), belly=(-18, 0, 8), **jaws(-30))), (.16, legs((7, -5, -4), (0, .05, -.15), belly=(10, 0, -5), **jaws(-10))), (.34, rest)])
    # na grzbiecie nogi młócą powietrze
    LIE = .045
    air = lambda t, k=1.0: legs((6 * math.sin(t), 180, 4 * math.sin(2 * t)), (0, 0, LIE), free=each(lambda n, side: (LEGS[n][0] + 10 * k * math.sin(t + int(n) * 1.3), (48 + 16 * k * math.sin(2 * t + int(n) * 2.1 + (side == ".L") * 1.7), -28 + 26 * k * math.sin(3 * t + int(n) * 1.1 + (side == ".L")), -70 + 20 * k * math.sin(2 * t + int(n))))), belly=(5 * math.sin(2 * t), 0, 0), **jaws(-20 + 16 * math.sin(4 * t)))
    A.make("squirm", [(1.0 * i / 20, air(2 * math.pi * i / 20)) for i in range(21)])
    side = lambda roll, up: legs((0, roll, 0), (0, 0, up), free=each(lambda n, s: (LEGS[n][0], (52, -20, -62))), **jaws(-30))
    A.make("flip", [(0, rest), (.08, legs((-8, 24, 0), (0, 0, .12), free=each(lambda n, s: (LEGS[n][0], (56, -6, -50))))), (.20, side(95, .38)), (.33, side(170, .12)), (.40, add(air(0), {"air": -.03})), (.50, air(0))])
    A.make("right", [(0, air(0)), (.12, side(180, .10)), (.28, side(265, .36)), (.42, legs((0, 340, 0), (0, 0, .10), free=each(lambda n, s: (LEGS[n][0], (50, -30, -64))))), (.50, legs((0, 360, 0), (0, 0, -.12))), (.64, legs((0, 360, 0)))])
    # śmierć: przewraca się i nogi zwijają się do środka, jak u prawdziwego
    fist = lambda k: legs((0, 180, 0), (0, 0, LIE), free=each(lambda n, s: (LEGS[n][0] + (90 - LEGS[n][0]) * .25 * k, (60 + 14 * k, -28 - 72 * k, -70 - 96 * k))), belly=(-4 * k, 0, 0), **jaws(-20 + 24 * k))
    curl = [(0, fist(0)), (.22, fist(.35)), (.34, fist(.2)), (.75, fist(.85)), (.95, fist(.78)), (1.3, fist(1)), (2.2, fist(1))]
    A.make("die", curl)
    A.make("dead", [(0, fist(1)), (1.0, fist(1))])
    A.make("twitch", [(0, fist(1)), (.05, fist(.62)), (.13, fist(1.03)), (.20, fist(.8)), (.36, fist(1))])
    A.make("leap", [(0, crouch), (.10, legs((-14, 0, 0), (0, 0, .08), free=each(lambda n, s: (24 if n == "1" else 60 if n == "2" else 125 if n == "3" else 158, (22, -4, -26) if n in "12" else (8, -22, -40))), belly=(8, 0, 0), **jaws(-40))), (.60, legs((-8, 0, 0), (0, 0, .06), free=each(lambda n, s: (20 if n == "1" else 56 if n == "2" else 112 if n == "3" else 150, (34, 0, -44))), belly=(12, 0, 0), **jaws(-44)))])
    A.make("coil", [(0, rest), (.18, crouch), (.27, add(crouch, {"hips": (0, 0, 4)})), (.36, add(crouch, {"hips": (0, 0, -4)})), (.46, crouch)])
    A.make("land", [(0, legs((4, 0, 0), (0, 0, -.20), belly=(-12, 0, 0), **jaws(-20))), (.10, legs((2, 0, 0), (0, 0, -.16), belly=(8, 0, 0))), (.30, rest)])
