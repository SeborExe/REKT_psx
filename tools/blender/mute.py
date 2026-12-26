"""Niemy: wysoka, chuda postać w za długim swetrze. Z karku i piersi wyrosły jej dodatkowe ręce, które zasłaniają oczy i usta.

Ręce są wyrzeźbione z dala od głowy, a na twarz kładzie je dopiero poza, bo inaczej zrosłyby się z nią w jedną bryłę.
"""
import math
import os

import numpy as np
from mathutils import Matrix, Vector

import characters as ch
from characters import LIE_BACK, LIE_FRONT, SKELETON, add, alive, merge, mir, motion
from sculpt import Clay, Model, ball, bead, limb, lumps, mix, slab, spike, spots, tube, unit, veins

turn = lambda axis, deg: np.array(Matrix.Rotation(math.radians(deg), 3, axis))

BONES = {"hips": (None, (0, .02, .99), (0, .02, 1.14)), "spine": ("hips", (0, .02, 1.14), (0, .03, 1.36)), "chest": ("spine", (0, .03, 1.36), (0, .02, 1.64)),
         "neck": ("chest", (0, .02, 1.64), (0, -.02, 1.77)), "head": ("neck", (0, -.02, 1.77), (0, -.04, 2.03))}
for s, x in ((".L", 1), (".R", -1)):
    BONES.update({"arm" + s: ("chest", (.185 * x, .02, 1.585), (.30 * x, .05, 1.17)), "fore" + s: ("arm" + s, (.30 * x, .05, 1.17), (.36 * x, -.03, .66)), "hand" + s: ("fore" + s, (.36 * x, -.03, .66), (.375 * x, -.05, .46)),
                  "thigh" + s: ("hips", (.095 * x, .02, .96), (.115 * x, .0, .53)), "shin" + s: ("thigh" + s, (.115 * x, .0, .53), (.12 * x, .05, .09)), "foot" + s: ("shin" + s, (.12 * x, .05, .09), (.13 * x, -.13, .025))})
# para z karku sterczy w pozie spoczynkowej w górę i na boki, a ręka z piersi wprost przed siebie
EXTRA = {}
for s, x in ((".L", 1), (".R", -1)):
    EXTRA.update({"wing" + s: ("chest", (.085 * x, .10, 1.62), (.36 * x, .10, 2.10)), "wingfore" + s: ("wing" + s, (.36 * x, .10, 2.10), (.60 * x, .06, 2.46)), "winghand" + s: ("wingfore" + s, (.60 * x, .06, 2.46), (.705 * x, .045, 2.615))})
EXTRA.update({"mid": ("chest", (-.03, -.09, 1.42), (-.02, -.40, 1.40)), "midhand": ("mid", (-.02, -.40, 1.40), (-.01, -.60, 1.39)), "jaw": ("head", (0, -.03, 1.835), (0, -.13, 1.785))})
ALL = {**BONES, **EXTRA}


def palm(c, bone, at, along, flat, size=1.0, thumb=1):
    """Dłoń z długimi palcami. at: nadgarstek, along: dokąd wskazują palce, flat: w którą stronę patrzy wnętrze, thumb: po której stronie kciuk."""
    o, d, n = np.array(at, float), unit(along), unit(flat)
    n = unit(n - d * (n @ d))
    w = np.cross(d, n) * thumb
    q = lambda a, b, e=0.0: tuple(o + size * (d * a + w * b + n * e))
    c.add(bone, ball(q(.050, 0), (.034 * size, .017 * size, .055 * size), np.stack([w, n, d], 1)), .02)
    for i, (b, L) in enumerate(((.027, .098), (.009, .112), (-.010, .104), (-.028, .080))):
        k = b * 1.65
        c.add(bone, tube([q(.082, b), q(.082 + L * .48, k, .006), q(.082 + L, k * 1.06, .020)], [.0105 * size, .0092 * size, .0068 * size]), .006)
    c.add(bone, tube([q(.022, .024), q(.060, .058, .010), q(.098, .070, .024)], [.0125 * size, .0105 * size, .0075 * size]), .010)


def bony(c, name, a, b, ra, rb, knob):
    """Sama skóra na kości: cienki trzon i zgrubienie przy stawie."""
    a, b = np.array(a), np.array(b)
    c.add(name, limb(a, b, ra, rb), .025)
    c.add(name, ball(b, knob), .03)
    c.add(name, ball(a * .62 + b * .38, (ra * 1.12,) * 3), .05)


def clay():
    c = Clay()
    # tułów: wąski, zapadnięty, z brzuchem ściągniętym do kręgosłupa
    c.add("chest", ball((0, .03, 1.50), (.165, .115, .175)))
    c.add("chest", limb((-.165, .025, 1.585), (.165, .025, 1.585), .062, .062), .06)
    c.add("spine", ball((0, .03, 1.27), (.132, .094, .20)), .09)
    c.add("spine", limb((0, .025, 1.30), (0, .015, 1.00), .108, .128), .08)               # sweter wisi luźno, bez talii
    c.add("hips", ball((0, .02, 1.02), (.150, .110, .16)), .08)
    c.add("neck", limb((0, .03, 1.62), (0, -.015, 1.80), .058, .050), .04)
    c.add("neck", limb((0, .02, 1.625), (0, .005, 1.675), .086, .078), .02)              # golf swetra
    # głowa: czoło bez brwi, zapadnięte policzki, w miejscu oczu gładkie dołki
    c.add("head", ball((0, -.022, 1.935), (.083, .104, .100)), .03)
    c.add("head", ball((0, -.060, 1.858), (.058, .062, .066)), .035)
    c.both("head", lambda s: ball((.052 * s, -.086, 1.893), (.022, .020, .015)), .02)    # kości policzkowe
    c.add("head", limb((0, -.118, 1.912), (0, -.138, 1.872), .010, .014), .018)
    c.add("jaw", limb((0, -.040, 1.822), (0, -.108, 1.795), .046, .030), .016)
    for s in (1, -1):
        c.cut(ball((.034 * s, -.118, 1.918), (.021, .022, .017)), .014)
        c.both("head", lambda q: ball((.083 * q, -.012, 1.895), (.012, .024, .032)), .012)
    c.cut(lambda p: slab((0, -.115, 1.823), (.040, .055, .0055))(p), .010)
    # sweter sięga prawie do kolan i chodzi razem z nogami
    c.both("thigh", lambda s: limb((.062 * s, .015, .98), (.070 * s, .012, .62), .125, .135), .10)
    c.add("hips", limb((0, .01, .96), (0, .01, .70), .13, .115), .08)
    c.cut(slab((0, 0, .50), (.5, .5, .055)), .012)
    c.both("thigh", lambda s: limb((.10 * s, .02, .80), (.115 * s, .0, .53), .078, .064), .012)
    c.both("shin", lambda s: limb((.115 * s, .0, .53), (.12 * s, .045, .15), .062, .050), .03)
    c.both("shin", lambda s: ball((.12 * s, .045, .135), (.060, .066, .035)), .02)       # zwinięta nogawka
    c.both("foot", lambda s: limb((.12 * s, .055, .12), (.12 * s, .045, .045), .032, .036), .012)
    c.both("foot", lambda s: limb((.12 * s, .03, .040), (.128 * s, -.095, .022), .034, .025), .02)
    for i in range(5):
        c.both("foot", lambda s, i=i: limb((.128 * s + (i - 2) * .0145, -.095, .020), (.130 * s + (i - 2) * .0165, -.142 + .006 * abs(i - 1) , .013), .0105, .0085), .007)
    # ręce właściwe
    for s, x in ((".L", 1), (".R", -1)):
        c.add("arm" + s, ball((.195 * x, .02, 1.575), (.070, .066, .068)), .05)
        c.add("arm" + s, limb((.20 * x, .02, 1.57), (.235 * x, .03, 1.44), .058, .050), .03)     # krótki, wyciągnięty rękaw
        bony(c, "arm" + s, (.215 * x, .025, 1.52), (.30 * x, .05, 1.17), .034, .028, .040)
        bony(c, "fore" + s, (.30 * x, .05, 1.17), (.36 * x, -.03, .66), .034, .020, .024)
        palm(c, "hand" + s, (.36 * x, -.03, .655), (.06 * x, -.14, -1), (-x, -.10, 0), 1.12, -x)
        # para z karku
        c.add("wing" + s, ball((.090 * x, .085, 1.63), (.050, .046, .055)), .05)
        bony(c, "wing" + s, (.085 * x, .10, 1.62), (.36 * x, .10, 2.10), .036, .027, .038)
        bony(c, "wingfore" + s, (.36 * x, .10, 2.10), (.60 * x, .06, 2.46), .031, .019, .023)
        palm(c, "winghand" + s, (.60 * x, .06, 2.46), (.55 * x, -.08, .82), (0, -1, 0), 1.0, x)
    bony(c, "mid", (-.03, -.06, 1.42), (-.02, -.40, 1.40), .040, .021, .024)
    palm(c, "midhand", (-.02, -.40, 1.40), (.05, -1, -.05), (0, 0, -1), 1.0, 1)
    ribs = lambda p: .0035 * np.sin(p[..., 0] * 210 + 1.2 * np.sin(p[..., 2] * 9)) * (p[..., 2] > .55) * (p[..., 2] < 1.66) * (np.abs(p[..., 0]) < .25) * (p[..., 1] > -.14)
    c.bump = lambda p: .0035 * lumps(p, .09, 5) + .0016 * lumps(p, .03, 9) + ribs(p) + .010 * lumps(p * [1, 1, .35], .16, 15) * (p[..., 2] > .55) * (p[..., 2] < 1.45) * (np.abs(p[..., 0]) < .25)
    return c


def region(v):
    """0: głowa, 1: dłonie i stopy, 2: reszta."""
    r = np.full(len(v), 2)
    r[(v[:, 2] > 1.74) & (np.abs(v[:, 0]) < .105) & (v[:, 1] < .09)] = 0
    x = np.abs(v[:, 0])
    r[((x > .31) & (v[:, 2] < .68)) | (v[:, 2] < .11) | (x > .575) & (v[:, 2] > 2.3) | (v[:, 1] < -.39)] = 1
    return r


def color(P, N, K):
    x, y, z = P.T
    a = np.abs(x)
    fine = lumps(P, .016, 71)
    bone = np.array([.60, .50, .385], np.float32)
    c = np.zeros((len(P), 3), np.float32) + bone
    c = mix(c, (.42, .36, .29), spots(P, .22, 11, -.05, .6) * .7)                        # stara, wyschnięta skóra
    c = mix(c, (.36, .20, .165), spots(P, .10, 21, .35, .4) * .55)
    c = mix(c, (.33, .27, .31), veins(P, .11, 31, .05) * .5)
    head = (z > 1.70) & (a < .105) & (y < .10)
    for s in (1, -1):  # w miejscu oczu sama skóra, sina i zapadnięta
        c = mix(c, (.21, .13, .125), np.clip(1.35 - np.linalg.norm((P - [.034 * s, -.108, 1.916]) / [.030, .030, .024], axis=1), 0, 1) * .85 * head)
    mouth = np.clip(1 - np.abs(z - 1.823 - .10 * (y + .10)) / .013, 0, 1) * (y < -.055) * head
    c = mix(c, (.045, .012, .012), np.clip(mouth * 1.6, 0, 1))
    c = mix(c, (.30, .075, .065), np.clip(1.3 - np.linalg.norm((P - [0, -.12, 1.823]) / [.060, .060, .030], axis=1), 0, 1) * .6 * head * (mouth < .4))
    # rzadkie, tłuste włosy przyklejone do czaszki
    hair = np.clip((z - 1.955 + .55 * (y + .02)) / .03, 0, 1) * head * (.35 + .65 * (lumps(P * [1, .25, .12], .018, 53) > -.05))
    hair = np.maximum(hair, np.clip((y - .035) / .02, 0, 1) * (z > 1.83) * head * .9)
    c = mix(c, (.085, .070, .060), hair * .92)
    # kostki, łokcie i kłykcie prześwitują
    for s in (1, -1):
        for q, r in (((.30 * s, .05, 1.17), .06), ((.36 * s, .10, 2.10), .06), ((.36 * s, -.03, .66), .03), ((.60 * s, .06, 2.46), .03)):
            c = mix(c, (.70, .60, .47), np.clip(1.2 - np.linalg.norm(P - np.array(q, np.float32), axis=1) / r, 0, 1) * .6)
    tips = ((a > .31) & (z < .56)) | ((a > .64) & (z > 2.50)) | (y < -.50)
    c = mix(c, (.30, .11, .085), tips * (.45 + .30 * lumps(P, .03, 99)))                 # starte do krwi opuszki
    # sweter
    arm = (a > .118 + .55 * np.clip(1.60 - z, 0, .22)) & (z < 1.60) & (z > .60) & (a > .20) & (z > 0)
    sleeve = (a > .16) & (a < .262) & (z > 1.445 + .02 * lumps(P, .05, 88)) & (z < 1.67)
    wing = (y > .035) & (z > 1.665) | (a > .11) & (z > 1.66)
    body = (z > .548) & (z < 1.690 - .25 * np.clip(y, 0, 1)) & ~wing & ((a < .20) | sleeve) & ~(y < -.150 - .0 * z) & ~head | sleeve
    body &= ~((np.hypot(x + .03, z - 1.42) < .046) & (y < -.075))                        # tu wyrasta ręka z piersi
    rows = np.sin(z * 520) * .5 + np.sin(x * 210 + 1.2 * np.sin(z * 9)) * .5
    wool = np.array([.275, .235, .205], np.float32) * (1 + .22 * rows + .16 * lumps(P * [1, 1, .4], .06, 83))[:, None]
    wool = mix(wool, (.150, .128, .115), spots(P * [1, 1, .4], .22, 85, .05, .5) * .8)
    wool = mix(wool, (.20, .165, .13), spots(P, .05, 86, .75, .15) * .6)                 # przetarcia
    wool = mix(wool, (.13, .022, .018), np.clip(1.25 - np.linalg.norm((P - [.01, -.12, 1.45]) / [.10, .2, .16], axis=1) + .5 * lumps(P * [1, 1, .4], .05, 87), 0, 1) * .75)   # zaciek spod brody
    c = np.where(body[:, None], wool, c)
    torn = spots(P, .10, 89, .95, .05) * body * (z > .60)
    c = mix(c, bone * .72, torn)
    # spodnie
    legs = (z <= .56) & (z > .105) & (a < .22)
    cloth = np.array([.330, .315, .290], np.float32) * (1 + .14 * lumps(P * [1, 1, .4], .05, 93) + .08 * fine)[:, None]
    cloth = mix(cloth, (.19, .16, .13), spots(P, .18, 95, .1, .5) * .7)
    c = np.where(legs[:, None], cloth, c)
    c = mix(c, (.15, .12, .095), np.clip(1 - z / .30, 0, 1) * .55)                       # brud przy ziemi
    c *= (1 + .08 * fine + .05 * lumps(P, .007, 73))[:, None]
    tooth = np.array([.62, .53, .36], np.float32) * (.8 + .2 * lumps(P, .01, 61))[:, None]
    c = np.where((K == 2)[:, None], np.array([.100, .080, .066], np.float32) * (1 + .5 * lumps(P * [1, 1, .2], .012, 62))[:, None], c)
    return np.where((K == 1)[:, None], tooth, c)


# --------------------------------------------------------------------- pozy ---
def frame(d, n):
    d = Vector(d).normalized()
    n = Vector(n)
    n = (n - d * n.dot(d)).normalized()
    return Matrix((d.cross(n), n, d)).transposed()


def euler(m):
    return tuple(math.degrees(a) for a in m.to_euler("XYZ"))


# łańcuch rąk: kości, dokąd wskazują palce w pozie spoczynkowej i gdzie patrzy wtedy wnętrze dłoni
CHAINS = {**{"arm" + s: (("arm" + s, "fore" + s, "hand" + s), (.06 * x, -.14, -1), (-x, -.10, 0)) for s, x in ((".L", 1), (".R", -1))},
          **{"wing" + s: (("wing" + s, "wingfore" + s, "winghand" + s), (.55 * x, -.08, .82), (0, -1, 0)) for s, x in ((".L", 1), (".R", -1))}}


def reach(chain, wrist, pole, fingers, palm_to):
    """Obroty trzech kości, przy których nadgarstek trafia w punkt podany względem nieruchomej klatki piersiowej."""
    names, f0, p0 = CHAINS[chain]
    A, E, W = (Vector(ALL[names[0]][1]), Vector(ALL[names[1]][1]), Vector(ALL[names[2]][1]))
    a, b = (E - A).length, (W - E).length
    to = Vector(wrist) - A
    d = min(to.length, (a + b) * .998)
    u = to.normalized()
    k = (a * a + d * d - b * b) / (2 * d)
    side = Vector(pole) - u * Vector(pole).dot(u)
    elbow = A + u * k + side.normalized() * math.sqrt(max(0.0, a * a - k * k))
    end = A + u * d
    R1 = (E - A).rotation_difference(elbow - A).to_matrix()
    R2 = (W - E).rotation_difference(end - elbow).to_matrix()
    R3 = frame(fingers, palm_to) @ frame(f0, p0).transposed()
    return {names[0]: euler(R1), names[1]: euler(R1.transposed() @ R2), names[2]: euler(R2.transposed() @ R3)}


def both(chain, wrist, pole, fingers, palm_to):
    """To samo dla lewej i prawej ręki, w odbiciu."""
    m = lambda v: (-v[0], v[1], v[2])
    return {**reach(chain + ".L", wrist, pole, fingers, palm_to), **reach(chain + ".R", m(wrist), m(pole), m(fingers), m(palm_to))}


def anims(A):
    ch.RAD.update({"jaw": -.05, "wing": -.05, "wingfore": -.05, "winghand": -.05, "mid": -.05, "midhand": -.05, "hips": .11, "spine": .10, "chest": .11, "neck": .06, "head": .09, "arm": .035, "fore": .03, "hand": .02, "thigh": .07, "shin": .05})
    legs = {"thigh.L": (-3, -2, 0), "shin.L": (6, 0, 0), "foot.L": (-3, 0, 8), "thigh.R": (1, 2, 0), "shin.R": (4, 0, 0), "foot.R": (-5, 0, -10)}
    # ręce na twarzy: górna para na oczach, dolna jedna na drugiej na ustach, a ta z piersi trzyma lewy łokieć
    cover = merge(both("wing", (.082, -.150, 2.012), (.9, .0, .9), (-.42, -.02, -1), (-.15, 1, -.1)),
                  reach("arm.L", (.105, -.185, 1.765), (1, -.1, -.9), (-1, -.10, .42), (-.1, 1, .1)),
                  reach("arm.R", (-.105, -.175, 1.775), (-1, -.1, -.9), (1, -.10, .30), (.1, 1, .1)),
                  {"mid": (0, 0, 82), "midhand": (0, 0, 20)})
    H = merge(legs, {"spine": (2, 0, 0), "chest": (4, 0, 0), "neck": (4, 0, 0), "head": (6, 0, 4)}, cover)
    A.make("hush", alive(H, 5.0, {"chest": (.8, 0, .4), "head": (.6, .4, .8)}, 5))
    extra = [b for b in EXTRA]

    def walk(*a, **k):
        kept = {b: SKELETON.pop(b) for b in extra}
        try:
            return motion(*a, **k)
        finally:
            SKELETON.update(kept)
    keep = lambda q, pose: merge(q, {b: v for b, v in pose.items() if b.split(".")[0] in ("arm", "fore", "hand", "wing", "wingfore", "winghand", "mid", "midhand", "jaw")})
    A.make("hush_walk", walk("walk", 1.15, .55, over=lambda q, p: add(merge(keep(q, H), {"spine": (4, 2 * math.sin(p), 0), "chest": (6, 0, 2 * math.sin(p)), "neck": (4, 0, 0), "head": (6, 0, 4)}), {"hips": (0, 2.5 * math.sin(p), 0)})))
    # odsłonięty: górne ręce rozpostarte jak skrzydła, dolne przed sobą, usta otwarte
    P = merge(legs, {"spine": (10, 0, 0), "chest": (12, 0, 0), "neck": (4, 0, 0), "head": (-14, 0, 0), "jaw": (22, 0, 0), "thigh.L": (-16, -3, 0), "shin.L": (24, 0, 0), "foot.L": (-8, 0, 8), "thigh.R": (-4, 3, 0), "shin.R": (16, 0, 0), "foot.R": (-12, 0, -10)},
              both("wing", (.56, -.26, 2.02), (.5, .5, 1), (.15, -.75, -.60), (-.2, -.6, -.8)), both("arm", (.36, -.50, 1.30), (1, .3, -.8), (-.10, -1, .10), (-.4, 0, -1)), {"mid": (-14, 0, 0), "midhand": (22, 0, 0)})
    sway = {"wing.L": (4, 3, 4), "wing.R": (4, 3, 4), "wingfore.L": (5, 3, 5), "wingfore.R": (5, 3, 5), "arm.L": (4, 0, 3), "arm.R": (4, 0, 3), "head": (4, 5, 6), "mid": (6, 0, 8), "jaw": (5, 0, 0)}
    A.make("idle", alive(P, 3.2, sway, 9))
    shake = lambda q, p, k: add(q, {"wing.L": (5 * k * math.sin(p + 1), 0, 4 * k * math.sin(2 * p)), "wing.R": (5 * k * math.sin(p + 4), 0, 4 * k * math.sin(2 * p + 2)), "wingfore.L": (6 * k * math.sin(2 * p), 0, 0), "wingfore.R": (6 * k * math.sin(2 * p + 2), 0, 0), "mid": (0, 0, 9 * k * math.sin(p))})
    A.make("walk", walk("walk", 1.0, .9, over=lambda q, p: shake(add(merge(keep(q, P), {"spine": (10, 0, 0), "chest": (12, 0, 4 * math.sin(p)), "neck": (4, 0, 0), "head": (-14, 0, -3 * math.sin(p))}), {"hips": (3, 4 * math.sin(p), 0)}), p, 1.0)))
    A.make("run", walk("walk", .56, 1.25, over=lambda q, p: shake(add(merge(keep(q, P), {"spine": (17, 0, 0), "chest": (18, 0, 7 * math.sin(p)), "neck": (2, 0, 0), "head": (-28 + 3 * math.cos(2 * p), 0, -5 * math.sin(p)), "jaw": (30, 0, 0)}), {"hips": (8, 5 * math.sin(p), 0), "arm.L": (-12 + 10 * math.sin(p), 0, 0), "arm.R": (-12 - 10 * math.sin(p), 0, 0)}), p, 1.8)))
    # ręce odrywają się od twarzy, a potem krzyczy bez głosu
    wide = merge(legs, {"spine": (-8, 0, 0), "chest": (-12, 0, 0), "neck": (-10, 0, 0), "head": (-16, 0, 0), "jaw": (46, 0, 0)}, both("wing", (.74, .06, 2.16), (.2, .6, 1), (.75, -.2, .60), (0, -1, 0)), both("arm", (.62, -.16, 1.36), (.3, .8, -.8), (.75, -.6, .25), (-.2, -.6, .8)), {"mid": (24, 0, 0), "midhand": (30, 0, 0)})
    peel = merge(H, both("wing", (.13, -.30, 2.06), (.9, .0, .9), (-.10, -.25, -1), (-.1, 1, -.2)), reach("arm.L", (.16, -.36, 1.70), (1, -.1, -.9), (-.8, -.45, .35), (-.1, 1, .1)), reach("arm.R", (-.16, -.34, 1.70), (-1, -.1, -.9), (.8, -.45, .25), (.1, 1, .1)), {"head": (14, 0, 0), "jaw": (8, 0, 0)})
    A.make("roar", [(0, H), (.18, add(H, {"head": (6, 0, 0), "chest": (4, 0, 0)})), (.42, peel), (.70, add(wide, {"head": (12, 0, 0), "jaw": (-14, 0, 0)}))]
           + [(.82 + .09 * i, add(wide, {"head": (0, 5 - 10 * (i % 2), 7 - 14 * (i % 2)), "jaw": (3 - 6 * (i % 2), 0, 0), "wing.L": (0, 0, 5 * (i % 2)), "wing.R": (0, 0, -5 * (i % 2)), "chest": (0, 0, 3 - 6 * (i % 2))})) for i in range(9)] + [(1.85, P)])
    # zamach górną ręką znad głowy, dolna idzie zaraz za nią
    wind = add(merge(P, reach("wing.R", (-.42, .30, 2.18), (-.6, .5, .8), (-.2, .4, 1), (0, -1, .3)), reach("arm.R", (-.52, .10, 1.42), (-1, .5, -.5), (-.4, -.5, .8), (.2, -1, .2))), {"spine": (-6, 0, -12), "chest": (-6, 0, -20), "head": (0, 0, 28), "jaw": (10, 0, 0)})
    rip = add(merge(P, reach("wing.R", (.16, -.62, 1.52), (-.8, .0, .8), (.35, -.70, -.60), (.2, .3, -1)), reach("arm.R", (.20, -.60, 1.32), (-1, .1, -.6), (.60, -.80, .0), (.8, .5, 0))), {"hips": (3, 0, 10), "spine": (8, 0, 14), "chest": (8, 0, 22), "head": (0, 0, -34), "jaw": (22, 0, 0), "thigh.R": (10, 0, 0)})
    A.make("claw", [(0, P), (.20, wind), (.29, wind), (.40, rip), (.52, add(rip, {"chest": (3, 0, 8)})), (.86, P)])
    A.make("claw_left", [(0, P), (.18, swap(wind)), (.27, swap(wind)), (.38, swap(rip)), (.50, add(swap(rip), {"chest": (3, 0, -8)})), (.84, P)])
    # skok ze wszystkimi rękami naraz, żeby zamknąć nimi cudzą twarz
    coil = add(merge(P, both("wing", (.40, .34, 2.02), (.6, .4, .8), (.3, .4, 1), (0, -1, 0)), both("arm", (.44, .02, 1.36), (1, .5, -.5), (.4, -.5, .8), (-.3, -1, 0))), {"spine": (4, 0, 0), "chest": (-6, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (22, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (22, 0, 0)})
    snatch = add(merge(P, both("wing", (.10, -.66, 1.78), (.9, .1, .7), (-.35, -1, -.25), (-.6, .2, -.6)), both("arm", (.10, -.66, 1.56), (1, .1, -.6), (-.40, -1, .10), (-1, .1, 0))), {"spine": (12, 0, 0), "chest": (8, 0, 0), "head": (-10, 0, 0), "jaw": (26, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (12, 0, 0), "thigh.R": (22, 0, 0)})
    A.make("chop", [(0, P), (.26, coil), (.42, add(coil, {"chest": (-3, 0, 0)})), (.54, snatch), (.74, add(snatch, {"chest": (4, 0, 0)})), (1.12, P)])
    A.make("hit", [(0, P), (.07, add(P, {"spine": (-16, 0, 8), "chest": (-18, 0, 12), "head": (18, 0, -16), "jaw": (20, 0, 0), "arm.L": (-24, -14, 0), "arm.R": (-18, 20, 0), "wing.L": (30, 0, 10), "wing.R": (26, 0, -14)})), (.22, add(P, {"hips": (-4, 0, 4), "spine": (-10, 0, 4), "chest": (-8, 0, 4), "head": (-12, 0, 8), "thigh.R": (20, 0, 0), "shin.R": (8, 0, 0), "wing.L": (-12, 0, 0), "wing.R": (-16, 0, 0)})), (.55, P)])
    # na ziemi wszystkie ręce leżą rozrzucone
    spread = lambda y, up: merge(reach("wing.L", (.52, y, 2.10), (-.4, 0, 1), (.9, 0, .3), (0, up, 0)), reach("wing.R", (-.66, y, 1.86), (0, 0, 1), (-.8, 0, -.5), (0, up, 0)))
    back = merge(LIE_BACK, {"spine": (-4, 0, 0), "head": (-10, 0, 30), "jaw": (34, 0, 0), "mid": (30, 0, 30), "midhand": (34, 0, 0), "at": (0, .5)}, spread(.10, -1),
                 reach("arm.L", (.60, .09, 1.22), (.4, 0, -1), (.8, -.05, .3), (0, -1, 0)), reach("arm.R", (-.44, .09, .93), (-1, 0, -.2), (-.3, -.05, -1), (0, -1, 0)))
    front = merge(LIE_FRONT, {"head": (-16, 0, 44), "jaw": (20, 0, 0), "mid": (0, 0, 84), "midhand": (0, 0, 10)}, spread(-.04, -1),
                  reach("arm.L", (.50, -.03, 1.98), (1, 0, .2), (.2, 0, 1), (0, -1, 0)), reach("arm.R", (-.46, -.03, .95), (-1, 0, -.2), (-.3, 0, -1), (0, -1, 0)))
    reel = add(P, {"spine": (-24, 0, 0), "chest": (-20, 0, 0), "head": (-22, 0, 0), "jaw": (20, 0, 0), "arm.L": (-40, -20, 0), "arm.R": (-36, 20, 0)})
    A.make("fall_back", [(0, P), (.12, reel), (.38, merge(add(reel, {"hips": (-34, 0, 0), "thigh.L": (-20, 0, 0), "thigh.R": (-26, 0, 0)}), {"at": (0, .2)})), (.68, back), (.78, merge(add(back, {"spine": (5, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (12, 0, 0)}), {"air": .02})), (.92, back), (1.5, back)])
    knees = merge(P, {"hips": (6, 0, 0), "spine": (20, 0, 0), "chest": (18, 0, 0), "head": (12, 0, 0), "jaw": (30, 0, 0), "thigh.L": (-24, -5, 0), "shin.L": (110, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-14, 6, 0), "shin.R": (104, 0, 0), "foot.R": (40, 0, 0), "arm.L": (6, -8, 0), "arm.R": (8, 8, 0), "fore.L": (-16, 0, 0), "fore.R": (-16, 0, 0), "hand.L": (0, 0, 0), "hand.R": (0, 0, 0)})
    A.make("fall_front", [(0, P), (.14, add(P, {"spine": (16, 0, 8), "head": (14, 0, 0)})), (.42, knees), (.60, add(knees, {"spine": (8, 0, 0)})), (.92, merge(front, {"air": .02})), (1.02, front), (1.6, front)])
    sit = merge(back, {"hips": (-46, 0, 0), "spine": (28, 0, 0), "chest": (22, 0, 0), "head": (-18, 0, 0), "arm.L": (36, -20, 0), "arm.R": (36, 20, 0), "thigh.L": (-52, -8, 0), "shin.L": (74, 0, 0), "thigh.R": (-30, 10, 0), "shin.R": (40, 0, 0)})
    squat = add(P, {"hips": (18, 0, 0), "spine": (16, 0, 0), "head": (-8, 0, 0), "thigh.L": (-52, 0, 0), "shin.L": (60, 0, 0), "thigh.R": (-20, 0, 0), "shin.R": (68, 0, 0), "foot.R": (24, 0, 0)})
    A.make("rise_back", [(0, back), (.10, add(back, {"head": (12, 0, -26), "chest": (8, 0, 0)})), (.2, back), (.56, sit), (.92, squat), (1.3, P)])
    push = merge(front, {"hips": (72, 0, 0), "spine": (-14, 0, 0), "chest": (-14, 0, 0), "neck": (-14, 0, 0), "head": (-30, 0, 0), "arm.L": (-60, -16, 0), "arm.R": (-60, 16, 0), "hand.L": (40, 0, 0), "hand.R": (40, 0, 0), "thigh.L": (-14, -8, 0), "shin.L": (18, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-4, 8, 0), "shin.R": (8, 0, 0), "foot.R": (46, 0, 0)})
    A.make("rise_front", [(0, front), (.10, add(front, {"head": (-8, 0, -14)})), (.2, front), (.54, push), (.90, squat), (1.25, P)])


def swap(pose):
    """Odbicie bez ręki z piersi, która jest tylko jedna."""
    return {**mir(pose), **{b: pose[b] for b in ("mid", "midhand") if b in pose}}


def mute(export):
    SKELETON.clear()
    SKELETON.update({b: (p, Vector(a), Vector(e)) for b, (p, a, e) in ALL.items()})
    c = clay()
    m = Model(c, list(ALL), ((-.80, -.66, -.02), (.80, .24, 2.70)), .0072, (900, 2300, 2300), region, .016)
    for s in (1, -1):  # krótkie, starte zęby
        for k in range(3):
            m.stick(spike([(.007 * s + .012 * s * k, -.121 + .007 * k, 1.836), (.007 * s + .012 * s * k, -.123 + .007 * k, 1.822)], [.0052, .0036], 4), "head", 1)
            m.stick(spike([(.007 * s + .012 * s * k, -.112 + .008 * k, 1.806), (.007 * s + .012 * s * k, -.115 + .008 * k, 1.819)], [.0050, .0034], 4), "jaw", 1)
    for i, (deg, down) in enumerate(((52, .16), (74, .24), (96, .30), (118, .27), (142, .33), (166, .29), (190, .34), (214, .28), (238, .31), (262, .25), (284, .29), (306, .17))):  # rzadkie strąki włosów
        w = np.array([math.sin(math.radians(deg)), -math.cos(math.radians(deg)), 0])
        top = np.array([0, -.012, 0]) + w * [.074, .092, 0]
        m.stick(spike([tuple(top * .45 + (0, 0, 2.030)), tuple(top * 1.02 + (0, 0, 1.985)), tuple(top * 1.20 + (0, 0, 1.915)), tuple(top * 1.16 + (.004 * (-1) ** i, .012, 1.985 - down))], [.012, .019, .016, .003], 4), "head", 2)
    ob = m.build("body", lambda q, k: np.where((q[:, 2] > 1.74) & (np.abs(q[:, 0]) < .105), 1.9, np.where(region(q) == 1, 1.15, 1.0)))
    m.paint(ob, color, os.path.join(ch.OUT, "mute.png"))
    export("mute", ob, anims, ch.Animator)
