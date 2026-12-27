"""Potwory rzeźbione od zera w sculpt.py: ludzio-świnia, jej odmiana z tasakiem, latający, gnijący kawał mięsa i pająk, a do tego Niemy z modelu Meshy. Zapisuje je jako GLB w assets/models.

    python monsters.py [pig butcher meat spider mute]

Szkielet świni ma te same nazwy kości co zombie, więc chodzi na tych samych nagraniach i dzieli z nim pozy leżące.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import characters as ch
import figure
import mute
import spider
from characters import LIE_BACK, LIE_FRONT, SKELETON, add, alive, merge, mir, motion
from sculpt import Clay, Model, ball, bead, limb, lumps, mix, severed, slab, spike, spots, tube, unit, veins

turn = lambda axis, deg: np.array(Matrix.Rotation(math.radians(deg), 3, axis))


# ------------------------------------------------------------- ludzio-świnia ---
PIG = {"hips": (None, (0, .03, .98), (0, .03, 1.12)), "spine": ("hips", (0, .03, 1.12), (0, .04, 1.30)), "chest": ("spine", (0, .04, 1.30), (0, .02, 1.56)),
       "neck": ("chest", (0, .02, 1.56), (0, -.07, 1.68)), "head": ("neck", (0, -.07, 1.68), (0, -.12, 1.88))}
for s, x in ((".L", 1), (".R", -1)):
    PIG.update({"arm" + s: ("chest", (.29 * x, .03, 1.52), (.375 * x, .05, 1.21)), "fore" + s: ("arm" + s, (.375 * x, .05, 1.21), (.415 * x, -.005, .93)), "hand" + s: ("fore" + s, (.415 * x, -.005, .93), (.42 * x, -.03, .76)),
                "thigh" + s: ("hips", (.135 * x, .03, .95), (.165 * x, .0, .53)), "shin" + s: ("thigh" + s, (.165 * x, .0, .53), (.17 * x, .06, .12)), "foot" + s: ("shin" + s, (.17 * x, .06, .12), (.17 * x, -.12, .03))})
JAW = ("head", (0, -.12, 1.685), (0, -.32, 1.60))


def pig_body():
    c = Clay()
    c.add("hips", ball((0, .03, .98), (.225, .175, .16)))
    c.add("spine", ball((0, -.055, 1.13), (.265, .235, .235)), .08)                      # brzuch
    c.add("chest", ball((0, .02, 1.38), (.275, .195, .21)), .10)
    c.add("chest", ball((0, .115, 1.50), (.25, .135, .165)), .09)                        # garb
    c.both("chest", lambda s: ball((.115 * s, -.125, 1.375), (.115, .075, .095)), .05)   # obwisła pierś
    c.add("neck", limb((0, .05, 1.55), (0, -.07, 1.70), .165, .135), .07)
    c.add("neck", limb((0, -.06, 1.56), (0, -.14, 1.63), .09, .08), .05)                 # podgardle
    c.add("head", ball((0, -.115, 1.755), (.122, .145, .118)), .05)
    c.add("head", limb((0, -.20, 1.745), (0, -.375, 1.700), .086, .060), .05)            # ryj
    c.both("head", lambda s: ball((.052 * s, -.225, 1.815), (.045, .038, .022), turn("Y", 18 * s)), .025)  # łuki brwiowe
    c.both("head", lambda s: ball((.085 * s, -.17, 1.70), (.05, .075, .055)), .04)       # policzki
    c.add("head", ball((0, -.393, 1.712), (.066, .017, .050), turn("X", -10)), .02)     # tarcza ryja
    c.cut(lambda p: slab((0, -.33, 1.648), (.09, .15, .008), turn("X", -16))(p), .02)    # szpara paszczy
    c.add("jaw", limb((0, -.13, 1.655), (0, -.315, 1.605), .072, .040), .022)
    for s in (1, -1):
        c.cut(ball((.052 * s, -.236, 1.782), (.024, .022, .018)), .015)
        c.cut(ball((.026 * s, -.410, 1.704), (.014, .022, .020)), .008)
    # uszy: jedno sterczy, drugie oklapnięte i naderwane
    c.add("head", ball((.150, -.085, 1.885), (.062, .016, .098), turn("Y", 38) @ turn("X", 14)), .025)
    c.add("head", ball((-.165, -.120, 1.815), (.062, .015, .092), turn("Y", -112) @ turn("X", 20)), .025)
    c.cut(ball((-.262, -.13, 1.79), (.026, .05, .024)), .01)
    c.both("arm", lambda s: limb((.285 * s, .03, 1.51), (.372 * s, .05, 1.22), .112, .074), .07)
    c.both("arm", lambda s: ball((.335 * s, .02, 1.38), (.082, .088, .12)), .04)
    c.both("fore", lambda s: limb((.375 * s, .05, 1.21), (.412 * s, .0, .95), .076, .050), .03)
    c.both("fore", lambda s: ball((.392 * s, .03, 1.13), (.068, .070, .10)), .03)
    c.both("hand", lambda s: ball((.418 * s, -.012, .875), (.036, .056, .066)), .03)
    for i, (y, z, r) in enumerate(((-.058, .775, .021), (-.018, .745, .023), (.024, .765, .020))):   # trzy grube palce
        c.both("hand", lambda s, y=y, z=z, r=r: tube([(.420 * s, y * .75 - .01, .84), (.428 * s, y, .795), (.415 * s, y - .012, z)], [r * 1.05, r, r * .8]), .014)
    c.both("hand", lambda s: tube([(.408 * s, -.05, .89), (.385 * s, -.085, .845), (.375 * s, -.09, .81)], [.021, .020, .015]), .014)
    c.both("thigh", lambda s: limb((.128 * s, .03, .93), (.162 * s, .0, .55), .132, .086), .05)
    c.both("shin", lambda s: limb((.165 * s, .0, .53), (.17 * s, .06, .17), .084, .056), .04)
    c.both("shin", lambda s: ball((.168 * s, .055, .40), (.066, .068, .12)), .04)
    c.both("foot", lambda s: limb((.17 * s, .055, .15), (.17 * s, .0, .07), .056, .055), .03)
    for d in (-1, 1):                                                                    # rozdwojone racice
        c.both("foot", lambda s, d=d: ball((.17 * s + .030 * d, -.055, .040), (.029, .088, .044), turn("Z", 5 * d)), .008)
    return c


def pig_clay():
    c = pig_body()
    # skórzany fartuch rzeźnika, sztywny i za ciasny
    c.add("spine", slab((0, -.325, 1.10), (.215, .010, .20), turn("X", 3), 1.75), .02)
    c.add("hips", slab((0, -.285, .74), (.225, .010, .22), turn("X", -7), 1.55), .02)
    c.bump = lambda p: .0045 * lumps(p, .10, 5) * (p[..., 1] > -.2) + .0022 * lumps(p, .035, 9)
    return c


def pig_region(v):
    """0: głowa, 1: dłonie i racice, 2: reszta."""
    r = np.full(len(v), 2)
    r[(v[:, 2] > 1.58) & (v[:, 1] < -.02)] = 0
    r[((np.abs(v[:, 0]) > .33) & (v[:, 2] < .93)) | (v[:, 2] < .13)] = 1
    return r


def pig_color(P, N, K, butcher=False):
    x, y, z = P.T
    fine = lumps(P, .018, 71)
    c = np.zeros((len(P), 3), np.float32) + np.array([.62, .45, .38], np.float32)
    c = mix(c, (.47, .45, .35), spots(P, .30, 11, -.15, .6) * .85)                          # trupia bladość
    c = mix(c, (.42, .20, .17), spots(P, .16, 21, .30, .4) * .75)                        # odparzenia
    c = mix(c, (.36, .28, .34), veins(P, .16, 31, .06) * .45)
    c = mix(c, (.34, .06, .05), spots(P, .11, 41, .78, .12) * .95)                       # otwarte rany
    c = mix(c, (.18, .13, .10), np.clip((y - .02 + (z - 1.45) * .25) / .10, 0, 1) * np.clip((z - 1.35) / .1, 0, 1) * (.45 + .45 * (lumps(P * [1, 1, .25], .02, 51) > 0)))   # szczecina na karku
    if butcher:  # sina, starsza skóra poznaczona bliznami
        c = mix(c * [.86, .84, .92], (.40, .10, .10), veins(P, .22, 33, .035) * .9)
    head = z > 1.58
    muzzle = np.clip((-.24 - y) / .08, 0, 1) * head
    c = mix(c, (.50, .25, .21), muzzle * .65)
    c = mix(c, (.20, .05, .05), np.clip(1 - np.abs(z - (1.648 + (y + .33) * .29)) / .020, 0, 1) * (y < -.17) * head)       # paszcza od środka
    c = mix(c, (.42, .05, .04), np.clip(1 - np.linalg.norm((P - [0, -.32, 1.60]) / [.10, .12, .09], axis=1), 0, 1) ** .6 * .85 * (z < 1.66) * head)
    for s in (1, -1):
        c = mix(c, (.10, .03, .03), np.clip(1.25 - np.linalg.norm(P - [.052 * s, -.236, 1.782], axis=1) / .030, 0, 1))
        c = mix(c, (.08, .02, .02), np.clip(1.4 - np.linalg.norm(P - [.026 * s, -.412, 1.704], axis=1) / .017, 0, 1))
        c = mix(c, (.55, .22, .20), np.clip(1.2 - np.linalg.norm((P - [.150 * s, -.12, 1.86]) / [.07, .05, .08], axis=1), 0, 1) * .5)
    # portki do pół łydki, postrzępione
    legs = (z < 1.035) & (np.abs(x) < .335) & (z > .235 + .035 * lumps(P, .05, 81))
    cloth = np.array([.27, .25, .22], np.float32) * (1 + .16 * lumps(P * [1, 1, .4], .05, 83) + .10 * fine)[:, None]
    cloth = mix(cloth, (.15, .11, .08), spots(P, .2, 85, .1, .5) * .8)
    c = np.where(legs[:, None], cloth, c)
    c = mix(c, (.52, .32, .28), spots(P, .13, 87, .72, .05) * legs)                      # dziury
    if butcher:
        c = white_apron(c, P, head, fine)
    front = ~np.bool_(butcher) & (y < -.245 + 1.2 * x * x + .05 * (z < .95)) & (np.abs(x) < .222) & (z > .51) & (z < 1.31)
    hide = np.array([.33, .235, .145], np.float32) * (1 + .12 * lumps(P, .06, 91) + .08 * fine)[:, None]
    gore = np.clip(spots(P, .20, 95, -.25, .5) * np.clip(1.25 - np.abs(z - 1.05) / .38, 0, 1) + spots(P * [1, 1, .3], .07, 97, .3, .3) * .6, 0, 1)
    hide = mix(hide, (.27, .035, .03), gore * .95)
    hide = mix(hide, (.16, .10, .06), np.clip((np.abs(x) - .200) / .010, 0, 1))
    c = np.where(front[:, None], hide, c)
    # szelki fartucha i rzemień w pasie
    strap = (np.abs(np.abs(x) - (.115 + .10 * np.clip(z - 1.42, 0, 1))) < .017) & (z > 1.27) & (z < 1.72) & ~head & (np.abs(x) < .24)
    strap |= (np.abs(z - 1.045 - .012 * np.sin(x * 30)) < .016) & (np.abs(x) < .32) & ~front
    strap &= not butcher
    c = np.where(strap[:, None], np.array([.21, .13, .08], np.float32) * (1 + .15 * fine)[:, None], c)
    hands = (np.abs(x) > .33) & (z < .96)
    c = mix(c, (.33, .05, .04), np.clip((.90 - z) / .10, 0, 1) * hands * (.55 + .35 * lumps(P, .05, 99)))
    c = mix(c, (.12, .09, .08), np.clip((.775 - z) / .012, 0, 1) * hands)                # pazury
    hoof = np.clip((.078 - z) / .012, 0, 1) * ~hands
    c = mix(c, (.17, .13, .11), hoof)
    c = mix(c, (.20, .16, .12), np.clip(1 - z / .42, 0, 1) * .5)                         # błoto
    c = mix(c, (.20, .16, .11), spots(P * [1, 1, .5], .22, 77, .15, .5) * (.2 if butcher else .45) * ~front)     # brud z chlewa
    c *= (1 + .09 * fine + .05 * lumps(P, .007, 73))[:, None]
    ivory = np.array([.78, .68, .46], np.float32) * (.75 + .35 * lumps(P, .02, 61) * .5 + .15)[:, None]
    c = np.where((K == 1)[:, None], ivory, c)
    if butcher:
        c = steel(c, P, K)
    eye = np.where((np.linalg.norm(P * [0, 1, 1] - [0, -.262, 1.782], axis=1) < .0075)[:, None], [.03, .01, .01], [.95, .52, .20])
    if butcher:  # lewe oko zaszło bielmem
        eye = np.where((x > 0)[:, None], [.74, .76, .72], eye)
    return np.where((K == 2)[:, None], eye, c)


def butcher_clay():
    """Ta sama bryła, ale w długim płóciennym fartuchu, który układa się w fałdy."""
    c = pig_body()
    c.add("chest", slab((0, -.225, 1.37), (.135, .010, .10), turn("X", -16), 1.2), .02)
    c.add("spine", slab((0, -.282, 1.235), (.205, .011, .10), turn("X", -24), 2.4), .04)
    c.add("spine", slab((0, -.318, 1.05), (.228, .011, .14), turn("X", 2), 2.5), .04)
    c.add("hips", slab((0, -.298, .80), (.245, .011, .17), turn("X", -6), 2.1), .04)
    c.add("hips", slab((0, -.282, .60), (.255, .011, .14), turn("X", -4), 1.55), .02)
    c.add("hips", limb((-.20, .19, 1.04), (.20, .19, 1.04), .018, .018), .03)            # węzeł troków na plecach
    fold = lambda p: .010 * np.sin(p[..., 0] * 52 + 2.5 * np.sin(p[..., 2] * 5) + 1) * np.clip((1.02 - p[..., 2]) / .35, 0, 1) * (p[..., 1] < -.18) * (p[..., 2] > .44)
    c.bump = lambda p: .0045 * lumps(p, .10, 5) * (p[..., 1] > -.2) + .0022 * lumps(p, .035, 9) + fold(p)
    return c


def white_apron(c, P, head, fine):
    """Płótno, kiedyś białe: świeża krew na brzuchu, zacieki w dół i odciski racic po wycieraniu."""
    x, y, z = P.T
    bib = (z > 1.27) & (np.abs(x) < .140 + .30 * np.clip(1.34 - z, 0, 1)) & (z < 1.475)
    front = (y < -.205 + 2.0 * x * x + .05 * (z < .95)) & (np.abs(x) < .262) & (z > .455) & (z < 1.31) | bib & (y < -.12)
    cloth = np.array([.80, .77, .69], np.float32) * (1 + .05 * lumps(P, .06, 91) + .05 * fine)[:, None]
    cloth = cloth * (1 - .16 * np.clip(np.sin(x * 52 + 2.5 * np.sin(z * 5) + 1) * -1, 0, 1) * np.clip((1.02 - z) / .35, 0, 1))[:, None]
    cloth = mix(cloth, (.60, .53, .38), spots(P, .24, 93, .05, .5) * .55)                # stary brud
    old = spots(P, .17, 191, .10, .22) * np.clip(1.3 - np.abs(z - 1.00) / .42, 0, 1)
    cloth = mix(cloth, (.36, .13, .08), np.clip(old, 0, 1) * .75)                        # zaschnięta
    run = spots(P * [1, 1, .16], .055, 195, .28, .12) * np.clip((1.16 - z) / .10, 0, 1) * np.clip((z - .46 - .20 * lumps(P * [1, 1, .05], .05, 196)) / .12, 0, 1)
    splash = np.clip(1.35 - np.linalg.norm((P - [.04, -.33, 1.10]) / [.17, .2, .15], axis=1) + .55 * lumps(P, .07, 197), 0, 1)
    wipe = np.clip(1.25 - np.linalg.norm((P - [-.15, -.30, .84]) / [.045, .2, .12], axis=1) + .5 * lumps(P * [1, 1, .3], .03, 198), 0, 1)
    fresh = np.clip(splash * 1.4 + run + wipe + spots(P, .035, 199, .85, .05), 0, 1)
    cloth = mix(cloth, (.34, .020, .022), fresh * .93)
    hem = np.clip((np.abs(x) - (.247 - .10 * bib)) / .006, 0, 1) * ~bib + np.clip((.468 - z) / .006, 0, 1)
    cloth = mix(cloth, (.55, .49, .38), np.clip(hem, 0, 1) * .7)
    c = np.where(front[:, None], cloth, c)
    strap = (np.abs(np.abs(x) - (.115 + .10 * np.clip(z - 1.42, 0, 1))) < .021) & (z > 1.40) & (z < 1.72) & ~head & (np.abs(x) < .24)
    strap |= (np.abs(z - 1.045) < .024) & (np.abs(x) < .33) & ~front
    return np.where(strap[:, None], np.array([.70, .66, .56], np.float32) * (1 + .10 * fine)[:, None] * (1 - .5 * spots(P, .06, 201, .3, .2))[:, None], c)


GRIP = np.array([-.404, -.026, .800])  # rękojeść tasaka w prawej pięści


def cleaver(m):
    """Tasak: ciężka prostokątna klinga ostrzem w dół, gdy ręka zwisa."""
    def plate(q, x):
        n, v = len(q), [GRIP + [s * t + x, y, z] for s in (1, -1) for y, z, t in q]
        f = [[0, i, i + 1] for i in range(1, n - 1)] + [[n, n + i + 1, n + i] for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            f += [[i, i + n, j], [j, i + n, j + n]]
        return np.array(v), f
    m.stick(plate([(-.100, .030, .0055), (-.415, .050, .0055), (-.425, -.070, .0030), (-.420, -.130, .0006), (-.250, -.142, .0006), (-.095, -.120, .0006), (-.085, -.060, .0040)], 0), "hand.R", 3)
    m.stick(plate([(-.110, .018, .0110), (-.110, -.020, .0110), (.095, -.026, .0130), (.115, -.008, .0130), (.095, .018, .0130)], 0), "hand.R", 4)


def steel(c, P, K):
    """Klinga z wyszczerbionym, jasnym ostrzem i zakrzepłą krwią, rękojeść z drewna."""
    y, z = P[:, 1] - GRIP[1], P[:, 2] - GRIP[2]
    b = np.array([.50, .51, .52], np.float32) * (1 + .10 * lumps(P, .05, 211) + .06 * np.sin(y * 260))[:, None]
    b = mix(b, (.28, .20, .15), spots(P, .06, 213, .25, .3) * .7)
    b = mix(b, (.84, .85, .84), np.clip((-.098 - z) / .010, 0, 1))
    b = mix(b, (.40, .02, .02), np.clip(spots(P, .10, 215, -.12, .15) * np.clip((.02 - z) / .08, 0, 1) + np.clip((-.33 - y) / .05, 0, 1) * .6, 0, 1) * .92)
    b = np.where((np.hypot(y + .385, z - .018) < .013)[:, None], [.02, .02, .02], b)
    c = np.where((K == 3)[:, None], b, c)
    w = np.array([.25, .14, .08], np.float32) * (1 + .15 * np.sin(y * 300))[:, None]
    w = np.where((np.hypot((y + .05) % .10 - .05, z) < .008)[:, None], [.60, .52, .35], w)
    return np.where((K == 4)[:, None], w, c)


def butcher():
    pig(True)


def pig(butcher=False):
    SKELETON.clear()
    SKELETON.update({b: (p, Vector(a), Vector(e)) for b, (p, a, e) in PIG.items()})
    c = butcher_clay() if butcher else pig_clay()
    m = Model(c, [*PIG, "jaw"], ((-.56, -.46, -.02), (.56, .32, 2.02)), .0075, (1250, 1250, 2300), pig_region, .02)
    for s in (1, -1):  # kły z żuchwy i z góry, przednie zęby, oczy
        m.stick(spike([(.036 * s, -.285, 1.615), (.062 * s, -.312, 1.665), (.082 * s, -.318, 1.725), (.086 * s, -.300, 1.772)], [.0125, .0115, .008, .001]), "jaw", 1)
        m.stick(spike([(.050 * s, -.300, 1.672), (.078 * s, -.322, 1.668), (.094 * s, -.334, 1.695)], [.010, .008, .001]), "head", 1)
        m.stick(bead((.052 * s, -.243, 1.782), .0165), "head", 2)
        for k in range(3):
            m.stick(spike([(.012 * s + .013 * s * k, -.352 + .012 * k, 1.613), (.012 * s + .014 * s * k, -.360 + .012 * k, 1.638 + .004 * (k % 2))], [.0055, .0015], 4), "jaw", 1)
    if butcher:
        cleaver(m)
    ob = m.build("body", lambda q, k: np.where(k >= 3, 1.3, 1.0) * np.where((q[:, 2] > 1.58) & (q[:, 1] < 0), 1.75, np.where((np.abs(q[:, 0]) > .33) & (q[:, 2] < .93), 1.2, 1.0)), True)
    name = "butcher" if butcher else "pig"
    m.paint(ob, lambda P, N, K: pig_color(P, N, K, butcher), os.path.join(ch.OUT, name + ".png"))
    SKELETON["jaw"] = (JAW[0], Vector(JAW[1]), Vector(JAW[2]))
    export(name, ob, butcher_anims if butcher else pig_anims, ch.Animator, severed(ob, PIG))


def walkcycle(*a, **k):
    """Nagranie nie zna żuchwy, więc na chwilę znika ze szkieletu."""
    jaw = SKELETON.pop("jaw")
    try:
        return motion(*a, **k)
    finally:
        SKELETON["jaw"] = jaw


def claws(A, P):
    # hak łapą z prawej: cały tułów idzie za ręką
    wind = add(P, {"hips": (0, 0, -14), "spine": (-4, 0, -18), "chest": (-6, 0, -26), "head": (0, 0, 40), "arm.R": (20, 78, 0), "fore.R": (-30, 0, 30), "arm.L": (-26, 0, 0), "jaw": (16, 0, 0)})
    rip = add(P, {"hips": (4, 0, 16), "spine": (12, 0, 22), "chest": (12, 0, 34), "head": (0, 0, -50), "arm.R": (-84, 20, 34), "fore.R": (16, 0, 0), "arm.L": (34, -20, 0), "jaw": (24, 0, 0), "thigh.R": (14, 0, 0)})
    A.make("claw", [(0, P), (.20, wind), (.28, wind), (.38, rip), (.48, add(rip, {"chest": (4, 0, 10), "arm.R": (20, -10, 14)})), (.78, P)])
    A.make("claw_left", [(0, P), (.18, mir(wind)), (.25, mir(wind)), (.35, mir(rip)), (.45, add(mir(rip), {"chest": (4, 0, -10), "arm.L": (20, 10, -14)})), (.75, P)])


def chops(A, P):
    """Tasak: cięcie z prawej, powrotne z lewej i rąbnięcie znad łba z krokiem do przodu."""
    wind = add(P, {"hips": (0, 0, -14), "spine": (-4, 0, -18), "chest": (-6, 0, -28), "head": (0, 0, 42), "arm.R": (30, 74, 10), "fore.R": (-46, 0, 24), "hand.R": (0, 0, -20), "arm.L": (-26, 0, 0), "jaw": (16, 0, 0)})
    mid = add(P, {"spine": (6, 0, 4), "chest": (6, 0, 4), "head": (0, 0, -6), "arm.R": (-94, 22, 0), "fore.R": (12, 0, 0), "hand.R": (52, 0, 40), "arm.L": (6, -14, 0), "jaw": (22, 0, 0)})
    rip = add(P, {"hips": (4, 0, 16), "spine": (10, 0, 22), "chest": (10, 0, 34), "head": (0, 0, -50), "arm.R": (-88, 6, 44), "fore.R": (6, 0, 16), "hand.R": (52, 0, 50), "arm.L": (34, -20, 0), "jaw": (24, 0, 0), "thigh.R": (14, 0, 0)})
    A.make("claw", [(0, P), (.18, wind), (.25, wind), (.31, mid), (.36, rip), (.46, add(rip, {"chest": (4, 0, 8), "arm.R": (14, -8, 10)})), (.74, P)])
    cross = add(P, {"hips": (0, 0, 14), "spine": (4, 0, 20), "chest": (2, 0, 30), "head": (0, 0, -44), "arm.R": (-66, 0, 52), "fore.R": (-46, 0, 34), "hand.R": (20, 0, 40), "arm.L": (20, -16, 0), "jaw": (16, 0, 0)})
    away = add(P, {"hips": (4, 0, -14), "spine": (10, 0, -16), "chest": (8, 0, -26), "head": (0, 0, 38), "arm.R": (-50, 58, 0), "fore.R": (10, 0, 0), "hand.R": (40, 0, -40), "arm.L": (-14, -14, 0), "jaw": (24, 0, 0)})
    A.make("claw_left", [(0, P), (.16, cross), (.22, cross), (.28, mid), (.33, away), (.43, add(away, {"chest": (2, 0, -8)})), (.70, P)])
    up = add(P, {"hips": (-4, 0, -4), "spine": (-14, 0, -4), "chest": (-20, 0, -8), "neck": (-6, 0, 0), "head": (4, 0, 8), "arm.R": (-160, 8, 0), "fore.R": (-26, 0, 0), "hand.R": (-20, 0, 0), "arm.L": (-50, -20, 0), "jaw": (30, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (10, 0, 0)})
    hang = add(P, {"spine": (4, 0, 0), "chest": (2, 0, 0), "arm.R": (-98, 6, 8), "fore.R": (12, 0, 0), "hand.R": (30, 0, 0), "arm.L": (-10, -16, 0), "jaw": (30, 0, 0), "thigh.L": (-22, 0, 0), "shin.L": (16, 0, 0)})
    down = add(P, {"hips": (12, 0, 4), "spine": (17, 0, 6), "chest": (14, 0, 10), "neck": (-8, 0, 0), "head": (-22, 0, -8), "arm.R": (-52, 2, 14), "fore.R": (20, 0, 0), "hand.R": (30, 0, 0), "arm.L": (30, -20, 0), "jaw": (12, 0, 0), "thigh.L": (-26, 0, 0), "shin.L": (30, 0, 0), "thigh.R": (14, 0, 0)})
    A.make("chop", [(0, P), (.24, up), (.40, add(up, {"chest": (-4, 0, 0), "arm.R": (-8, 0, 0)})), (.47, hang), (.52, down), (.72, add(down, {"spine": (2, 0, 0)})), (1.08, P)])


def butcher_anims(A):
    pig_anims(A, True)


def pig_anims(A, armed=False):
    """armed: prawa łapa niesie tasak, więc w biegu jest wzniesiona, a zamiast drapać rąbie."""
    ch.RAD.update({"jaw": -.05, "hips": .17, "spine": .20, "chest": .19, "neck": .12, "head": .12, "arm": .10, "fore": .06, "thigh": .11, "shin": .06})
    P = {"hips": (4, 0, 0), "spine": (9, 0, 0), "chest": (12, 0, 0), "neck": (-4, 0, 0), "head": (-14, 0, 0), "jaw": (6, 0, 0), "arm.L": (-10, -10, 0), "fore.L": (-34, 0, -8), "hand.L": (8, 0, 0), "arm.R": (-6, 10, 0), "fore.R": (-30, 0, 8), "hand.R": (8, 0, 0),
         "thigh.L": (-20, -7, 0), "shin.L": (32, 0, 0), "foot.L": (-12, 0, 10), "thigh.R": (-10, 7, 0), "shin.R": (26, 0, 0), "foot.R": (-16, 0, -12)}
    heave = lambda t: add(P, {"spine": (1.6 * math.sin(4 * t), 0, 0), "chest": (3.4 * math.sin(4 * t), 0, 0), "neck": (-2 * math.sin(4 * t), 0, 0), "head": (-2 * math.sin(4 * t - .5), 0, 0), "jaw": (5 * math.sin(4 * t + .5), 0, 0), "arm.L": (0, -2 * math.sin(4 * t), 0), "arm.R": (0, 2 * math.sin(4 * t), 0)})
    A.make("idle", alive(P, 4.4, {"hips": (0, 1.5, 2), "head": (6, 5, 9), "neck": (3, 2, 4), "fore.L": (5, 0, 4), "fore.R": (5, 0, 4)}, 21, heave))
    A.make("walk", walkcycle("walk", 1.05, 1.0, each={"thigh.L": .9, "thigh.R": .9}, over=lambda q, p: add(merge(q, {"jaw": (8 + 5 * math.sin(p), 0, 0)}), {
        "hips": (4, 6 * math.sin(p), 0), "spine": (9, 4 * math.sin(p), 0), "chest": (12, 0, 5 * math.sin(p)), "neck": (-4, 0, 0), "head": (-15 + 3 * math.cos(2 * p), 0, -4 * math.sin(p)), "arm.L": (-6, -12, 0), "arm.R": (-6, 12, 0), "fore.L": (-22, 0, 0), "fore.R": (-22, 0, 0), "thigh.L": (-4, -4, 0), "thigh.R": (-4, 4, 0), "shin.L": (8, 0, 0), "shin.R": (8, 0, 0)})))
    A.make("run", walkcycle("run", .62, 1.0, over=lambda q, p: add(merge(q, {"jaw": (16 + 8 * math.sin(2 * p), 0, 0)}), {
        "hips": (8, 5 * math.sin(p), 0), "spine": (14, 0, 0), "chest": (14, 0, 6 * math.sin(p)), "neck": (-8, 0, 0), "head": (-26, 0, -5 * math.sin(p)), "arm.L": (4, -16, 0), "arm.R": (4, 16, 0), "fore.L": (-14, 0, 0), "fore.R": (-14, 0, 0)}) if not armed else add(merge(q, {"jaw": (16 + 8 * math.sin(2 * p), 0, 0), "arm.R": (-118 + 9 * math.sin(2 * p), 26, 0), "fore.R": (-62, 0, 0), "hand.R": (10, 0, 0)}), {
        "hips": (8, 5 * math.sin(p), 0), "spine": (12, 0, -4), "chest": (12, 0, 6 * math.sin(p) - 6), "neck": (-8, 0, 0), "head": (-24, 0, 6 - 5 * math.sin(p)), "arm.L": (4, -16, 0), "fore.L": (-14, 0, 0)}), flight=True))
    ram = lambda q, p: add(merge(q, {"jaw": (4, 0, 0), "arm.L": (44 + 14 * math.sin(p), -26, 0), "arm.R": (44 - 14 * math.sin(p), 26, 0), "fore.L": (-46, 0, 0), "fore.R": (-46, 0, 0), "hand.L": (0, 0, 0), "hand.R": (0, 0, 0)}), {
        "hips": (22, 5 * math.sin(p), 0), "spine": (24, 0, 0), "chest": (20, 0, 6 * math.sin(p)), "neck": (6, 0, 0), "head": (-22 + 4 * math.cos(2 * p), 0, 0)})
    A.make("charge", walkcycle("run", .46, 1.12, over=ram, flight=True))
    low = add(P, {"hips": (14, 0, 0), "spine": (22, 0, 0), "chest": (18, 0, 0), "head": (-22, 0, 0), "arm.L": (46, -18, 0), "arm.R": (46, 18, 0), "fore.L": (-20, 0, 0), "fore.R": (-20, 0, 0), "thigh.L": (-22, 0, 0), "shin.L": (26, 0, 0)})
    paw = lambda back: {"thigh.R": (34 if back else -40, 0, 0), "shin.R": (28 if back else 30, 0, 0), "foot.R": (26 if back else -8, 0, 0)}
    A.make("snort", [(0, P), (.16, add(low, paw(False))), (.30, add(low, merge(paw(True), {"head": (14, 0, 6), "jaw": (12, 0, 0)}))), (.44, add(low, merge(paw(False), {"head": (-4, 0, -6)}))), (.58, add(low, merge(paw(True), {"head": (16, 0, 4), "jaw": (14, 0, 0)}))), (.72, low)])
    A.make("roar", [(0, P), (.22, add(P, {"spine": (10, 0, 0), "chest": (8, 0, 0), "head": (16, 0, 0), "arm.L": (14, -10, 0), "arm.R": (14, 10, 0)})), (.42, add(P, {"spine": (-14, 0, 0), "chest": (-16, 0, 4), "neck": (-10, 0, 0), "head": (-26, 0, -6), "jaw": (34, 0, 0), "arm.L": (20, -44, 0), "arm.R": (20, 44, 0), "fore.L": (-20, 0, 0), "fore.R": (-20, 0, 0)}))]
           + [(.42 + .12 * i, add(P, {"spine": (-13, 0, 0), "chest": (-15, 0, 4 - 8 * (i % 2)), "neck": (-10, 0, 0), "head": (-25, 6 - 12 * (i % 2), 8 - 16 * (i % 2)), "jaw": (36 - 6 * (i % 2), 0, 0), "arm.L": (22, -46, 0), "arm.R": (22, 46, 0), "fore.L": (-24, 0, 0), "fore.R": (-24, 0, 0)})) for i in range(1, 6)] + [(1.35, P)])
    if armed:
        chops(A, P)
    else:
        claws(A, P)
    # kły od dołu do góry na końcu szarży
    A.make("gore", [(0, low), (.10, add(low, {"chest": (8, 0, 0), "head": (16, 0, 0)})), (.20, add(P, {"spine": (-12, 0, 0), "chest": (-18, 0, 0), "neck": (-14, 0, 0), "head": (-40, 0, 12), "jaw": (10, 0, 0), "arm.L": (-46, -20, 0), "arm.R": (-46, 20, 0), "thigh.L": (-8, 0, 0)})), (.34, add(P, {"spine": (-10, 0, 0), "chest": (-14, 0, 0), "neck": (-10, 0, 0), "head": (-30, 0, -6)})), (.62, P)])
    A.make("hit", [(0, P), (.07, add(P, {"spine": (-14, 0, 8), "chest": (-16, 0, 12), "head": (16, 0, -14), "jaw": (22, 0, 0), "arm.L": (-26, -18, 0), "arm.R": (-20, 24, 0)})), (.20, add(P, {"hips": (-4, 0, 4), "spine": (-10, 0, 4), "chest": (-6, 0, 4), "head": (-14, 0, 6), "thigh.R": (22, 0, 0), "shin.R": (10, 0, 0), "arm.L": (-14, -20, 0), "arm.R": (-10, 20, 0)})), (.5, P)])
    # po uderzeniu w mur: zatacza się i potrząsa łbem
    daze = add(P, {"hips": (-6, 5, 0), "spine": (-6, 6, 0), "chest": (8, 6, 0), "neck": (10, 0, 0), "head": (26, 0, 0), "jaw": (22, 0, 0), "arm.L": (6, -10, 0), "arm.R": (6, 10, 0), "fore.L": (16, 0, 0), "fore.R": (16, 0, 0)})
    A.make("stun", [(0, low), (.08, add(P, {"spine": (-24, 0, 0), "chest": (-20, 0, 0), "head": (-30, 0, 14), "arm.L": (-60, -30, 0), "arm.R": (-60, 30, 0), "jaw": (30, 0, 0)}))]
           + [(.3 + .22 * i, add(daze, {"head": (0, 0, 24 - 48 * (i % 2)), "neck": (0, 0, 10 - 20 * (i % 2)), "hips": (0, -8 * (i % 2), 0), "chest": (0, 0, 6 - 12 * (i % 2))})) for i in range(6)] + [(1.75, P)])
    back = merge(LIE_BACK, {"spine": (-4, 0, 0), "head": (-16, 0, 30), "jaw": (24, 0, 0), "at": (0, .5)})
    front = merge(LIE_FRONT, {"head": (-22, 0, 40), "jaw": (16, 0, 0)})
    reel = add(P, {"spine": (-22, 0, 0), "chest": (-20, 0, 0), "head": (-26, 0, 0), "jaw": (34, 0, 0), "arm.L": (-60, -24, 0), "arm.R": (-56, 24, 0)})
    A.make("fall_back", [(0, P), (.10, reel), (.34, merge(add(reel, {"hips": (-34, 0, 0), "thigh.L": (-20, 0, 0), "thigh.R": (-26, 0, 0)}), {"at": (0, .2)})), (.62, back), (.72, merge(add(back, {"spine": (6, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (14, 0, 0), "arm.R": (-30, 0, 0)}), {"air": .03})), (.88, back), (1.5, back)])
    knees = {"hips": (6, 0, 0), "spine": (22, 0, 0), "chest": (18, 0, 0), "head": (10, 0, 0), "jaw": (26, 0, 0), "thigh.L": (-26, -6, 0), "shin.L": (110, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-14, 8, 0), "shin.R": (104, 0, 0), "foot.R": (40, 0, 0), "arm.L": (10, -14, 0), "arm.R": (14, 14, 0), "fore.L": (-20, 0, 0), "fore.R": (-20, 0, 0)}
    A.make("fall_front", [(0, P), (.12, add(P, {"spine": (18, 0, 8), "head": (16, 0, 0)})), (.42, knees), (.60, add(knees, {"spine": (10, 0, 0)})), (.92, merge(front, {"air": .02})), (1.02, front), (1.6, front)])
    sit = merge(back, {"hips": (-46, 0, 0), "spine": (28, 0, 0), "chest": (24, 0, 0), "head": (-22, 0, 0), "jaw": (20, 0, 0), "arm.L": (40, -24, 0), "arm.R": (40, 24, 0), "thigh.L": (-52, -10, 0), "shin.L": (74, 0, 0), "thigh.R": (-30, 12, 0), "shin.R": (40, 0, 0)})
    squat = add(P, {"hips": (18, 0, 0), "spine": (18, 0, 0), "head": (-10, 0, 0), "thigh.L": (-60, 0, 0), "shin.L": (66, 0, 0), "thigh.R": (-22, 0, 0), "shin.R": (72, 0, 0), "foot.R": (24, 0, 0)})
    A.make("rise_back", [(0, back), (.10, add(back, {"head": (14, 0, -30), "chest": (10, 0, 0)})), (.2, back), (.52, sit), (.85, squat), (1.2, P)])
    push = {"hips": (72, 0, 0), "spine": (-14, 0, 0), "chest": (-14, 0, 0), "neck": (-14, 0, 0), "head": (-34, 0, 0), "jaw": (22, 0, 0), "arm.L": (-60, -18, 0), "arm.R": (-60, 18, 0), "fore.L": (-10, 0, 0), "fore.R": (-10, 0, 0), "hand.L": (40, 0, 0), "hand.R": (40, 0, 0), "thigh.L": (-14, -8, 0), "shin.L": (18, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-4, 8, 0), "shin.R": (8, 0, 0), "foot.R": (46, 0, 0)}
    A.make("rise_front", [(0, front), (.10, add(front, {"head": (-8, 0, -14)})), (.2, front), (.50, push), (.82, squat), (1.15, P)])
    jerk = {"arm.L": (10, 0, 0), "fore.R": (-20, 0, 0), "head": (6, 0, -10), "shin.L": (14, 0, 0), "thigh.R": (-10, 0, 0), "jaw": (12, 0, 0)}
    for n, q in (("twitch_back", back), ("twitch_front", front)):
        A.make(n, [(0, q), (.07, add(q, jerk)), (.16, q), (.24, add(q, jerk)), (.4, q), (.8, q)])
    F = merge(ch.STAND, {"hips": (30, 0, 0), "spine": (26, 0, 0), "chest": (22, 0, 0), "neck": (10, 0, 0), "head": (6, 0, 0), "jaw": (10, 0, 0), "thigh.L": (-92, -14, 0), "shin.L": (126, 0, 0), "foot.L": (44, 0, 0), "thigh.R": (-84, 14, 0), "shin.R": (122, 0, 0), "foot.R": (44, 0, 0), "arm.L": (-62, 8, 0), "fore.L": (-34, 0, 0), "arm.R": (-66, -8, 0), "fore.R": (-30, 0, 0)})
    A.make("feed", [(0, F), (.18, add(F, {"head": (14, 0, 8), "jaw": (22, 0, 0)})), (.32, add(F, {"head": (6, 6, -10), "jaw": (-6, 0, 0)})), (.5, add(F, {"head": (16, 0, -6), "jaw": (20, 0, 0), "chest": (4, 0, 0)})), (.66, add(F, {"head": (-12, -8, 12), "neck": (-8, 0, 0), "jaw": (-4, 0, 0)})), (.95, F)])
    T = add(F, {"spine": (-18, 0, 0), "chest": (-18, 0, -14), "neck": (-18, 0, -16), "head": (-24, 0, -34)})
    A.make("turn_head", [(0, F), (.4, add(F, {"head": (-10, 0, 0)})), (.9, T), (1.3, add(T, {"head": (-4, 8, -4), "jaw": (12, 0, 0)}))])
    A.make("rise", [(0, T), (.35, F), (.7, squat), (1.05, P)])


# ------------------------------------------------------------ latające ścierwo ---
MID = 1.42  # na tej wysokości wisi w pozie spoczynkowej
GUTS = {"1": [(.09, .02), (.13, .0), (.10, .05), (.16, .02), (.12, -.02)], "2": [(-.10, -.04), (-.14, -.02), (-.11, .02), (-.17, .0), (-.15, .04)],
        "3": [(.01, .13), (.05, .16), (.0, .20), (.06, .19), (.03, .24)], "4": [(-.03, -.10), (.0, -.12), (-.05, -.10), (-.02, -.14), (-.04, -.12)]}
DROP = {"1": .14, "2": .12, "3": .155, "4": .075}


def gut(n):
    return [(x, y, MID - .20 - DROP[n] * i) for i, (x, y) in enumerate(GUTS[n])]


MEAT = {"hips": (None, (0, .02, MID), (0, .02, MID + .2)), "jaw": ("hips", (0, .10, MID - .03), (0, -.28, MID - .12)),
        "flap.L": ("hips", (.22, .06, MID + .08), (.56, .12, MID + .12)), "flap.R": ("hips", (-.22, .06, MID + .08), (-.56, .12, MID + .12))}
for n in GUTS:
    q = gut(n)
    MEAT["gut" + n] = ("hips", q[0], q[2])
    MEAT["end" + n] = ("gut" + n, q[2], q[4])


def meat_clay():
    c = Clay()
    c.add("hips", ball((0, .04, MID + .03), (.285, .27, .235)))
    for i, (x, y, z, r) in enumerate(((.16, .08, .16, .135), (-.15, .10, .13, .15), (.03, .20, .02, .17), (-.20, -.02, .00, .125), (.21, -.01, -.01, .115), (-.03, .02, .21, .12), (.10, -.12, .14, .115), (-.10, -.14, .12, .12))):
        c.add("hips", ball((x, y, MID + z), (r, r * .95, r * .85)), .05)
    c.add("jaw", ball((0, -.05, MID - .13), (.225, .225, .115)), .04)
    c.add("jaw", ball((0, -.20, MID - .13), (.155, .12, .075)), .04)
    # gardziel: paszcza rozcina całą bryłę od przodu
    c.cut(ball((0, -.21, MID - .035), (.215, .245, .062), turn("X", 5)), .025)
    c.cut(ball((0, -.02, MID - .03), (.10, .14, .055)), .03)
    c.add("jaw", ball((.015, -.17, MID - .090), (.060, .13, .022), turn("X", -6)), .02)                    # język
    c.cut(ball((.135, -.185, MID + .155), (.050, .050, .044)), .015)                                      # oczodół
    for s, side, droop in ((1, ".L", 0), (-1, ".R", 12)):                                                 # płaty skóry jak połamane skrzydła
        c.add("flap" + side, ball((.37 * s, .10, MID + .10), (.20, .105, .016), turn("Y", (-14 + droop) * s) @ turn("Z", 12 * s)), .05)
        c.add("flap" + side, ball((.50 * s, .15, MID + .145 - droop * .004), (.10, .055, .012), turn("Y", (-26 + droop) * s) @ turn("Z", 34 * s)), .03)
        for y, z, r in ((.015, .10, .034), (.21, .10, .038), (.115, .17, .026)):
            c.cut(ball((.53 * s, y, MID + z), (r, r, .06)), .008)
    for n in GUTS:
        q, r = gut(n), {"1": .036, "2": .032, "3": .040, "4": .026}[n]
        c.add("gut" + n, tube([(q[0][0] * .8, q[0][1] * .8, MID - .12), *q[:3]], [r * 1.3, r, r * 1.08, r * .85]), .03)
        c.add("end" + n, tube(q[2:], [r * .85, r * 1.05, r * .45]), .014)
    c.bump = lambda p: (.013 * lumps(p, .12, 15) + .006 * lumps(p, .05, 19)) * (p[..., 2] > MID - .20) * (np.abs(p[..., 0]) < .30) + .002 * lumps(p, .025, 23)
    return c


def meat_color(P, N, K):
    x, y, z = P.T
    z = z - MID
    fine = lumps(P, .016, 171)
    c = np.zeros((len(P), 3), np.float32) + np.array([.50, .13, .11], np.float32)
    c = mix(c, (.30, .05, .07), spots(P, .16, 111, .0, .5) * .8)
    fiber = np.sin((P @ np.array([70, 22, 95], np.float32)) + 3 * lumps(P, .09, 115))
    c *= (1 + .16 * fiber)[:, None]
    c = mix(c, (.78, .62, .36), spots(P, .10, 121, .55, .15) * .9)                       # tłuszcz
    c = mix(c, (.27, .29, .13), spots(P, .17, 131, .12, .45) * .8)                      # zgnilizna
    c = mix(c, (.52, .43, .33), np.clip((z - .12) / .05 + lumps(P, .10, 135) * 1.1, 0, 1) * (np.abs(x) < .34) * .75)      # resztki skóry na grzbiecie
    c = mix(c, (.20, .04, .10), veins(P, .11, 141, .07) * .7)
    flap = np.clip((np.abs(x) - .27) / .04, 0, 1)
    c = mix(c, (.60, .33, .25), flap * .8)
    c = mix(c, (.32, .05, .06), flap * veins(P * [1, .5, 1], .09, 145, .10) * .9)
    guts = np.clip((-.20 - z) / .03, 0, 1)
    c = mix(c, (.56, .30, .27), guts * .85)
    c = mix(c, (.33, .10, .12), guts * (np.sin(z * 190 + 2 * lumps(P, .05, 151)) > .35) * .6)
    c = mix(c, (.30, .30, .14), guts * spots(P, .08, 155, .4, .3) * .8)
    # wnętrze paszczy
    mouth = np.clip(1.25 - np.linalg.norm((P - [0, -.16, MID - .035]) / [.215, .245, .066], axis=1), 0, 1)
    c = mix(c, (.27, .015, .025), np.clip(mouth * 3, 0, 1))
    c = mix(c, (.05, .0, .01), np.clip((y + .06) / .10, 0, 1) * np.clip(mouth * 4, 0, 1))
    c = mix(c, (.55, .16, .17), np.clip(1.4 - np.linalg.norm((P - [.015, -.17, MID - .078]) / [.062, .135, .022], axis=1), 0, 1))
    wet = np.clip(N[:, 2] * .6 - N[:, 1] * .55 + .25 * lumps(P, .035, 161) - .62, 0, 1) * 1.6
    c = mix(c, (.95, .80, .74), np.clip(wet, 0, .42))                                    # mokry połysk
    c *= (1 + .10 * fine)[:, None]
    bone = np.array([.80, .70, .48], np.float32) * (.86 + .18 * lumps(P, .03, 165))[:, None]
    bone = mix(bone, (.42, .10, .07), np.clip(lumps(P, .05, 167) * .6 + .1, 0, .7))
    c = np.where((K == 1)[:, None], bone, c)
    d = np.linalg.norm(P - [.142, -.232, MID + .168], axis=1)
    eye = np.where((d < .009)[:, None], [.20, .17, .14], np.where((d < .025)[:, None], [.60, .60, .50], [.74, .68, .52]))
    eye = mix(eye.astype(np.float32), (.55, .08, .06), veins(P, .035, 169, .22) * (d > .022) * .85)
    return np.where((K == 2)[:, None], eye, c)


def rim(clay, a, z):
    """Brzeg paszczy w kierunku a: od zewnątrz do środka, aż ząb ma w czym siedzieć."""
    for r in np.arange(.40, .02, -.004):
        p = np.array([r * math.cos(a), -.03 + r * math.sin(a), z])
        if clay(p[None])[0] < -.014:
            return p[0], p[1]
    raise SystemExit("ząb nie trafił w dziąsło")


def meat():
    SKELETON.clear()
    SKELETON.update({b: (p, Vector(a), Vector(e)) for b, (p, a, e) in MEAT.items()})
    c = meat_clay()
    region = lambda v: np.where((v[:, 2] < MID - .19), 1, np.where(np.abs(v[:, 0]) > .30, 2, 0))
    m = Model(c, list(MEAT), ((-.72, -.46, .48), (.72, .46, MID + .46)), .0065, (1900, 850, 500), region, .018)
    rng = np.random.default_rng(77)
    for i in range(17):  # górny łuk zębów wrasta w cielsko, dolny w żuchwę
        a = math.radians(-172 + 164 * i / 16)
        long = (.052 + .040 * rng.random()) * (1.35 if i in (4, 5, 11, 12) else 1)
        x, y = rim(c, a, MID + .040)
        lean = rng.uniform(-.018, .018)
        m.stick(spike([(x * 1.02, y, MID + .030), (x + lean * .4, y - .010, MID + .030 - long * .55), (x * .93 + lean, y + .004, MID + .030 - long)], [.0150, .0105, .001], 4), "hips", 1)
    for i in range(14):
        a = math.radians(-168 + 156 * i / 13)
        long = (.045 + .045 * rng.random()) * (1.4 if i in (3, 10) else 1)
        x, y = rim(c, a, MID - .108)
        lean = rng.uniform(-.015, .015)
        m.stick(spike([(x, y, MID - .105), (x * 1.03 + lean * .4, y - .012, MID - .105 + long * .55), (x * .97 + lean, y - .002, MID - .105 + long)], [.0145, .0100, .001], 4), "jaw", 1)
    for s in (1, -1):    # połamane żebra sterczą z grzbietu
        for k, (y, h) in enumerate(((-.02, .15), (.09, .20), (.19, .13))):
            m.stick(spike([(.10 * s, y, MID + .19), (.17 * s, y + .01, MID + .23 + h * .4), (.17 * s, y + .015, MID + .22 + h), (.13 * s, y + .01, MID + .24 + h * 1.15)], [.016, .014, .011, .003 if k % 2 else .008], 5), "hips", 1)
    m.stick(bead((.134, -.186, MID + .156), .047, 10, 6), "hips", 2)
    m.stick(bead((-.165, -.165, MID + .105), .021, 7, 4), "hips", 2)
    ob = m.build("body", lambda q, k: np.where((q[:, 1] < -.05) & (np.abs(q[:, 0]) < .3) & (q[:, 2] > MID - .2), 1.35, .9))
    m.paint(ob, meat_color, os.path.join(ch.OUT, "meat.png"))
    export("meat", ob, meat_anims, Afloat)


class Afloat(ch.Animator):
    """Nic nie opiera się o ziemię: wysokość podaje sama poza, w "air"."""

    def solve(self, pose):
        return 0.0


def meat_anims(A):
    def drift(t, k=1.0, wing=3, jaw=0.0, sweep=0.0):
        """t: faza pętli. Płaty skóry biją szybko, jelita kołyszą się za ciałem."""
        w = math.sin(wing * t)
        q = {"hips": (4 * math.sin(t) * k, 3 * math.cos(t) * k, 0), "jaw": (6 + 5 * math.sin(2 * t + 1) + jaw, 0, 0), "flap.L": (8 * math.cos(wing * t), -6 - 34 * w, 0), "flap.R": (8 * math.cos(wing * t), 6 + 34 * w, 0), "air": .035 * math.sin(t) - .012 * w}
        for i, n in enumerate(GUTS):
            q["gut" + n] = (10 * math.sin(t - .8 - i) * k + sweep, 9 * math.cos(t - .5 - 1.7 * i) * k, 0)
            q["end" + n] = (16 * math.sin(t - 1.7 - i) * k + sweep * .9, 13 * math.cos(t - 1.4 - 1.7 * i) * k, 0)
        return q
    loop = lambda dur, n, **k: [(dur * i / n, drift(2 * math.pi * i / n, **k)) for i in range(n + 1)]
    A.make("idle", loop(1.7, 24, wing=4))
    A.make("fly", [(t, add(q, {"hips": (14, 0, 0)})) for t, q in loop(1.1, 22, wing=4, sweep=26)])
    base = drift(0)
    gape = lambda j, tilt, wing: add(drift(0), {"hips": (tilt, 0, 0), "jaw": (j, 0, 0), "flap.L": (0, -wing, 0), "flap.R": (0, wing, 0)})
    A.make("screech", [(0, base), (.16, gape(-4, 18, -30)), (.30, gape(44, -26, 44))] + [(.30 + .07 * i, add(gape(48 - 8 * (i % 2), -26, 44 - 26 * (i % 2)), {"hips": (0, 5 - 10 * (i % 2), 0)})) for i in range(1, 6)] + [(.85, base)])
    trail = {**{"gut" + n: (46, 0, 0) for n in GUTS}, **{"end" + n: (30, 0, 0) for n in GUTS}}
    A.make("windup", [(0, base), (.14, add(gape(30, -34, 50), {k: (-20, 0, 0) for k in trail})), (.30, add(gape(46, -38, 56), {k: (-26, 0, 0) for k in trail}))])
    A.make("dive", [(0, add(gape(46, -38, 56), {})), (.10, add(gape(50, 16, -20), trail)), (.40, add(gape(52, 20, -26), trail)), (.70, add(gape(40, 10, -10), trail))])
    A.make("snap", [(0, add(gape(50, 16, -20), trail)), (.06, add(gape(-6, 26, 10), trail)), (.16, add(gape(26, -6, 40), {})), (.23, gape(-6, 10, -10)), (.34, gape(20, -8, 30)), (.50, base)])
    limp = {**{"gut" + n: (-34, 0, 0) for n in GUTS}, **{"end" + n: (-30, 0, 0) for n in GUTS}}
    A.make("hit", [(0, base), (.05, add(gape(34, -44, 30), limp)), (.16, add(gape(10, -20, -30), {"hips": (0, 24, 0)})), (.30, add(gape(20, 14, 34), {"hips": (0, -14, 0)})), (.48, base)])
    A.make("tumble", [(.36 * i / 8, add(add(gape(30, -45 * i, 20 * math.sin(i * 1.7)), {"hips": (0, 22 * math.sin(i * .8), 0)}), limp)) for i in range(9)])
    # leży rozlane na ziemi: wysokość w grze idzie wtedy do zera, więc tu opuszcza je poza
    flat = {"hips": (-16, 14, 0), "jaw": (24, 0, 0), "flap.L": (0, 38, 0), "flap.R": (0, 4, 0), "air": -MID + .20}
    for i, n in enumerate(GUTS):
        flat["gut" + n] = (98 if n == "3" else -78, 26 * (1 if n == "1" else -1), 0)
        flat["end" + n] = (98 if n == "3" else -82, 40 * (1 if i % 2 else -1), 0)
    A.make("splat", [(0, add(flat, {"air": .12, "hips": (30, 0, 0)})), (.08, add(flat, {"air": -.05, "jaw": (30, 0, 0), "flap.L": (0, 20, 0)})), (.18, add(flat, {"air": .05, "flap.L": (0, -30, 0), "flap.R": (0, 24, 0)})), (.32, flat), (1.0, flat)])
    jerk = {"jaw": (22, 0, 0), "flap.L": (0, -26, 0), "hips": (4, 0, 0)}
    A.make("twitch", [(0, flat), (.07, add(flat, jerk)), (.16, flat), (.25, add(flat, jerk)), (.42, flat), (.8, flat)])
    A.make("lurk", [(0, flat), (.5, add(flat, {"jaw": (-14, 0, 0), "hips": (1, 0, 0)})), (1.1, add(flat, {"jaw": (-6, 0, 0)})), (1.8, flat)])
    A.make("lift", [(0, flat), (.12, add(flat, jerk)), (.30, add(flat, {"jaw": (10, 0, 0), "flap.L": (0, -60, 0), "flap.R": (0, 50, 0)})), (.45, add(flat, {"air": .15, "flap.L": (0, 20, 0), "flap.R": (0, -10, 0)})), (.60, add(flat, {"air": .5, "flap.L": (0, -70, 0), "flap.R": (0, 60, 0)})), (.95, base)])


# ------------------------------------------------------------------- zapis ---
def export(name, body, anims, animator, limbs=()):
    ad = bpy.data.armatures.new("rig")
    arm = bpy.data.objects.new("rig", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (p, a, b) in SKELETON.items():
        e = ad.edit_bones.new(n)
        e.head, e.tail = a, b
        if p:
            e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    tx = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(ch.OUT, name + ".png"))
    mat.node_tree.links.new(tx.outputs[0], next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    for ob in (body, *limbs):
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        ob.parent = arm
        ob.modifiers.new("arm", "ARMATURE").object = arm
    anims(animator(arm))
    for t in arm.animation_data.nla_tracks:
        t.mute = False
    bpy.ops.export_scene.gltf(filepath=os.path.join(ch.OUT, name + ".glb"), export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_image_format="NONE", export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
    print(name, "trójkąty:", len(body.data.polygons), "animacje:", len(arm.animation_data.nla_tracks), flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or ["pig", "butcher", "meat", "spider", "mute"]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = ch.FPS
        {"pig": pig, "butcher": butcher, "meat": meat, "spider": lambda: spider.spider(export), "mute": lambda: mute.mute(export)}[n]()
