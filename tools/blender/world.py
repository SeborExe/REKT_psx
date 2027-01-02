"""Salt Town według mapy z wersji w Minecrafcie: geometria, kolizje i kamery.

Położenia podaje się w pikselach mapy, bo tak najłatwiej porównać je z oryginałem.
Fontanna na placu to środek świata, a jeden piksel to 16 cm. Wszystko, po czym chodzi gracz,
leży na wysokości 0. Renderowaniem i eksportem zajmuje się render.py.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import kit
from kit import *

S = 0.16
X = lambda px: (px - 644) * S
Y = lambda py: (638 - py) * S
P2 = lambda px, py: (X(px), Y(py))
COL = []        # przeszkody: ("r", x0, y0, x1, y1) albo ("c", x, y, r)
BLOCK = []      # bryły budynków: zasłaniają światło i strzały
CELL = 0.25


def rc(px0, py0, px1, py1):
    a, b, c, d = X(px0), X(px1), Y(py0), Y(py1)
    return min(a, b), min(c, d), max(a, b), max(c, d)


def cr(x0, y0, x1, y1):
    COL.append(("r", min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def cc(x, y, r):
    COL.append(("c", x, y, r))


def seal(limit=.72):
    """Zatyka szpary, w które bohater (średnica 0,56 m) wchodzi na styk i klinuje się między dwiema ścianami."""
    box = lambda c: c[1:] if c[0] == "r" else (c[1] - c[3] * .8, c[2] - c[3] * .8, c[1] + c[3] * .8, c[2] + c[3] * .8)
    boxes, plugs = [box(c) for c in COL], []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            x0, x1 = max(a[0], b[0]), min(a[2], b[2])  # wspólny odcinek, a gdy x0 > x1: szpara
            y0, y1 = max(a[1], b[1]), min(a[3], b[3])
            gx, gy = max(0, x0 - x1), max(0, y0 - y1)
            q = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
            if .02 < math.hypot(gx, gy) < limit and not any(o[0] <= q[0] and o[1] <= q[1] and o[2] >= q[2] and o[3] >= q[3] for o in boxes):
                plugs.append(("r", *q))
    COL.extend(plugs)
    return len(plugs)


def solid(q):
    cr(*q); BLOCK.append(q)
    return q


RED, DARKRED = ((0.20, 0.075, 0.05), (0.11, 0.045, 0.035)), ((0.12, 0.055, 0.042), (0.06, 0.032, 0.028))
DOOR = lambda c=(0.10, 0.055, 0.03): planks(c, 0.16, "z")
GREEN, BLUE, OXBLOOD, BROWN = (0.05, 0.085, 0.07), (0.05, 0.075, 0.11), (0.13, 0.035, 0.03), (0.10, 0.065, 0.04)
WOODROOF = lambda ax: tiles((0.17, 0.105, 0.055), ax)
SLATE = lambda ax: tiles((0.060, 0.066, 0.080), ax)
DARKROOF = lambda ax: tiles((0.075, 0.042, 0.028), ax)
PAPER = lambda: flat((0.62, 0.58, 0.48), .7)


# ------------------------------------------------------------ gdzie wolno iść ---
# Prostokąty w pikselach mapy: ulice, plac, park, podwórka, molo.
WALK = {
    "molo": (480, 627, 542, 652), "poklad": (536, 645, 592, 668), "pomost": (513, 675, 562, 682), "nabrzeze": (550, 660, 576, 716),
    "wieza": (524, 712, 590, 722), "wieza_bok": (563, 700, 575, 762),
    "ulica_poludnie": (573, 690, 590, 840), "ulica_plac": (588, 588, 604, 700), "ulica_polnoc": (563, 250, 580, 598), "przy_osemce": (563, 583, 606, 599),
    "plac": (588, 592, 711, 700), "wschod_dol": (684, 690, 709, 792), "tyl_piatki": (586, 783, 710, 797), "wschod_gora": (702, 376, 720, 600),
    "alejka_poludnie": (563, 490, 806, 507), "alejka_polnoc": (563, 369, 722, 386), "park": (604, 380, 706, 494),
    "altanka": (722, 500, 806, 572), "kosciol": (772, 470, 807, 606), "cmentarz": (795, 588, 886, 664),
    "czternastka": (772, 436, 808, 506), "droga_willa": (796, 437, 1120, 453), "podjazd": (1052, 353, 1156, 376), "podjazd_droga": (1096, 370, 1120, 452),
    "dom4": (518, 828, 652, 841), "ogrod4_przejscie": (518, 836, 531, 954), "ogrod4": (518, 906, 567, 954),
    "pola_poludnie": (563, 268, 782, 281), "pola_srodek": (636, 200, 650, 272), "pola_polnoc": (563, 199, 796, 213), "pola_zachod": (563, 199, 578, 262),
    "dwunastka": (529, 226, 543, 268), "dwunastka_droga": (529, 254, 570, 268), "mostek": (731, 208, 749, 272), "szesnastka": (690, 191, 796, 208),
    "stodola13": (606, 343, 645, 378), "stodola11": (511, 338, 570, 356), "dziewiatka": (556, 458, 570, 496), "pietnastka": (697, 362, 796, 392),
}
ISLAND = (300, 690, 372, 806)
STARTS = [(500, 640), (330, 700)]  # miasteczko i wyspa
WALK["wyspa"] = ISLAND
WALK["wyspa_brzeg"] = (366, 738, 412, 758)
# Zadaszenie dobudowano, gdy reszta miasteczka była już gotowa. Losowe rozmieszczenie roślin i śmieci go nie zna,
# dlatego drzewa, żywopłoty i trawa rosną tam, gdzie rosły, a tylko to, co wchodziło w zadaszenie, znika.
SHELTER = (675, 552, 697, 594)
WALK["zadaszenie"] = SHELTER
# Podejście pod same drzwi ratusza: żywopłot wzdłuż fasady ma tu przerwę. Dodane później, więc tak samo jak zadaszenie nie rusza losowania.
PORCH = (705, 636, 717, 650)
WALK["ratusz_prog"] = PORCH
OLD_WALK = {k: q for k, q in WALK.items() if k not in ("zadaszenie", "ratusz_prog")}


def in_shelter(x, y, m=0.0):
    a, b, c, d = rc(*SHELTER)
    return a - m < x < c + m and b - m < y < d + m


def at_porch(x, y):
    """Od słupa do słupa ganku, żeby krzaki nie wchodziły w światło drzwi."""
    a, b, c, d = rc(*PORCH)
    return a < x < c and b - 1.15 < y < d + 1.15


def ground_strip(name, mat, z=0.0, grow=1.0):
    q, z = WALK[name], z - .0006 * list(WALK).index(name)  # nakładające się ulice nie mogą leżeć w jednej płaszczyźnie
    x0, y0, x1, y1 = rc(q[0] - grow, q[1] - grow, q[2] + grow, q[3] + grow)
    bx(x0, y0, -.35, x1, y1, z, mat)


COAST = [(250, 330), (355, 360), (395, 400), (405, 480), (425, 570), (480, 592), (545, 598), (545, 700), (548, 716), (530, 742), (525, 800), (470, 830), (420, 870), (370, 930),
         (370, 1100), (760, 1100), (755, 960), (790, 870), (830, 800), (880, 760), (1010, 740), (1080, 760), (1200, 640), (1240, 480), (1300, 420), (1390, 330), (1560, 240), (1560, -160), (250, -160)]


def inside(poly, px, py):
    ok = np.zeros(px.shape, bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        k = (y0 > py) != (y1 > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            ok ^= k & (px < (x1 - x0) * (py - y0) / (y1 - y0) + x0)
    return ok


def land():
    """Jedna siatka terenu: plaże przy brzegu, płaskie miasteczko, wzgórza wokół niego."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    st = 1.0
    xs, ys = np.arange(X(170), X(1580), st), np.arange(Y(1120), Y(-180), st)
    gx, gy = np.meshgrid(xs, ys)
    px, py = gx / S + 644, 638 - gy / S
    isl = ((px - 350) / 72) ** 2 + ((py - 748) / 82) ** 2 < 1
    m = inside(COAST, px, py) | isl
    d = distance_transform_edt(m) * st - distance_transform_edt(~m) * st
    flat_ = np.zeros(m.shape, bool)
    for q in list(WALK.values()) + [tuple(b) for b in BUILDINGS.values()]:
        x0, y0, x1, y1 = rc(*q)
        flat_ |= (gx > x0 - 2) & (gx < x1 + 2) & (gy > y0 - 2) & (gy < y1 + 2)
    away = distance_transform_edt(~flat_) * st
    rng = np.random.default_rng(3)
    bumps = gaussian_filter(rng.standard_normal(m.shape), 6)
    bumps /= np.abs(bumps).max()
    t = np.clip((away - 5) / 26, 0, 1)
    h = np.minimum(np.clip((d - 1.5) * .30, -3.5, .0), 0) - .04
    h = np.where(d > 6, h + t * t * (3 - 2 * t) * (4.2 + 2.6 * bumps) * np.clip((d - 6) / 14, 0, 1), h)
    h = np.where(isl | (px < 440) & (py > 640) & (py < 860), np.minimum(h, -.05), h)
    n, k = len(ys), len(xs)
    v = np.stack([gx, gy, h], -1).reshape(-1, 3)
    f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n - 1) for i in range(k - 1)]
    mesh(v.tolist(), f, terrain(), "land", True)
    bx(-160, -160, -1.6, 220, 180, -1.35, water())

    def height(x, y):
        i, j = int(round((x - xs[0]) / st)), int(round((y - ys[0]) / st))
        return (h[j, i], d[j, i], away[j, i]) if 0 <= i < k and 0 <= j < n else (-9, -9, 0)
    return height


# prostokąty budynków z mapy (lewo, góra, prawo, dół)
BUILDINGS = {
    "1": (541, 606, 586, 646), "3": (528, 723, 562, 761), "4": (567, 846, 633, 966), "4t": (531, 853, 567, 904), "5": (612, 702, 660, 780), "5t": (660, 702, 682, 748),
    "6": (711, 744, 782, 828), "7": (718, 610, 768, 676), "7n": (716, 585, 767, 610), "7s": (718, 676, 768, 706), "8": (607, 529, 674, 587), "8n": (616, 510, 664, 529),
    "9": (456, 392, 526, 500), "9w": (436, 428, 456, 500), "9e": (526, 414, 555, 500), "9b": (467, 500, 522, 524), "10": (808, 468, 902, 580), "11": (471, 331, 510, 376),
    "12": (512, 142, 558, 226), "13": (592, 283, 667, 342), "13s": (644, 356, 684, 379), "14": (724, 397, 796, 436), "14s": (724, 436, 770, 474), "15": (699, 283, 794, 361),
    "16": (704, 44, 800, 188), "16w": (681, 44, 704, 152), "17": (952, 190, 1210, 352), "17e": (1210, 180, 1380, 330), "17n": (1020, 140, 1100, 190),
}
B = lambda k: rc(*BUILDINGS[k])


def cottage(k, h, wall, roof, ridge, rh=2.6, chimney=True, gable=None, over=.45):
    q = solid(B(k))
    house(*q, h, wall, ridge, rh, over, roof, chimney, gable)
    return q, Face("S", q[1]), Face("N", q[3]), Face("W", q[0]), Face("E", q[2])


def terrace(k, h, mat, rail=True):
    """Płaski taras z balustradą, na mapie jasne deski otoczone płotkiem."""
    q = solid(B(k))
    bx(q[0], q[1], 0, q[2], q[3], h, mat)
    bx(q[0] - .15, q[1] - .15, h, q[2] + .15, q[3] + .15, h + .14, planks((0.20, 0.14, 0.08), .22, "x"))
    if rail:
        for a, b in (((q[0], q[1]), (q[2], q[1])), ((q[2], q[1]), (q[2], q[3])), ((q[2], q[3]), (q[0], q[3])), ((q[0], q[3]), (q[0], q[1]))):
            railing((*a, h + .14), (*b, h + .14))
    return q


class Raised(Face):
    """Ściana, której piętro liczy się od podanej wysokości."""

    def __init__(self, side, at, z):
        super().__init__(side, at)
        self.z = z

    def p(self, u, d, z):
        return super().p(u, d, z + self.z)


def railing(a, b, h=.95):
    a, b, up = Vector(a), Vector(b), Vector((0, 0, 1))
    wd = planks((0.12, 0.08, 0.05), .2, "z")
    n = max(1, round((b - a).length / .42))
    beam(a + up * h, b + up * h, .08, wd)
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        beam(p, p + up * h, .10 if i % 4 == 0 else .04, wd)


def stairs(f, u, w, h, mat, run=None, side=1):
    """Schody na zewnątrz ściany, biegnące wzdłuż niej."""
    n = max(3, round(h / .2))
    for i in range(n):
        a = u + side * (i * .27)
        f.box(a, a + side * .29, 0.02, w, 0, h * (i + 1) / n, mat)


def sign(f, u, z, s, w=2.4, size=.32, c=(0.05, 0.05, 0.045)):
    f.box(u - w / 2, u + w / 2, .05, .12, z - .24, z + .24, flat(c, .6))
    f.text(s, u, z, size, PAPER(), .135)


# -------------------------------------------------------------- ulice i place ---
def streets():
    cob, dirt = cobble((0.14, 0.135, 0.13), 4.8, .5), cobble((0.12, 0.105, 0.085), 7.0, .56)
    for k in ("ulica_poludnie", "ulica_plac", "ulica_polnoc", "przy_osemce", "plac", "wschod_dol", "wschod_gora", "alejka_poludnie", "alejka_polnoc", "kosciol", "czternastka", "nabrzeze", "wieza", "wieza_bok", "podjazd", "altanka"):
        ground_strip(k, cob)
    for k in ("tyl_piatki", "droga_willa", "podjazd_droga", "dom4", "ogrod4_przejscie", "pola_poludnie", "pola_srodek", "pola_polnoc", "pola_zachod", "dwunastka", "dwunastka_droga", "szesnastka", "stodola13", "stodola11", "dziewiatka", "pietnastka"):
        ground_strip(k, dirt, -.012)
    q = rc(794, 587, 887, 665)
    cobq = rc(840, 587, 850, 664)
    bx(*cobq[:2], -.3, *cobq[2:], .0, dirt)
    for i, a in enumerate(((604, 422, 706, 427), (666, 380, 672, 494), (604, 456, 632, 461), (652, 456, 706, 461))):  # alejki w parku
        w = rc(*a)
        bx(w[0], w[1], -.3, w[2], w[3], .003 + .002 * i, dirt)
    piers = {k: rc(WALK[k][0] - 1, WALK[k][1] - 1, WALK[k][2] + 1, WALK[k][3] + 1) for k in ("molo", "poklad", "pomost")}
    piers["poklad"] = (piers["molo"][2], *piers["poklad"][1:])  # molo i pokład chaty zachodzą na siebie
    for i, q in enumerate(piers.values()):
        deck(q, 31 + i)
    ground_strip("zadaszenie", dirt)
    side = rc(505, 607, 541, 613)  # wąski pomost do cumowania łodzi, na północ od chaty
    deck(side, 40, False)
    old = kit.old_deck((0.095, 0.074, 0.054))
    for y in (side[1] + .16, side[3] - .16):
        beam((side[0] + .05, y, -.13), (side[2] + .3, y, -.13), .12, old, .16)
    for i in range(5):
        x = side[0] + .25 + i * 1.32
        beam((x, side[1] - .22, -.24), (x, side[3] + .22, -.24), .11, old, .13)
        for k, y in enumerate((side[1] - .10, side[3] + .10)):
            pile(x, y, .095, (.42, .12)[(i + k) % 2], 60 + 2 * i + k)
    for y in (625, 653):
        for i, x in enumerate(range(480, 545, 12)):
            pile(X(x), Y(y), .135, .55 if i % 2 else .1, 80 + i + y)
    for x in range(514, 552, 12):
        for y in (674, 683):
            pile(X(x), Y(y), .095, .12, x + y)
    rope((X(480), Y(653), .5), (X(504), Y(653), .5), .025, flat((0.3, 0.25, 0.16), .95), .16)
    # kamienny mur nabrzeża
    st = stone((0.24, 0.23, 0.21), 1.2, False)
    bx(X(546), Y(716), -3, X(549), Y(683), .32, st); bx(X(546), Y(612), -3, X(588), Y(598), -.02, st)


def deck(q, seed=0, base=True):
    """Pomost z osobnych, starych desek położonych w poprzek (wzdłuż y): każda ma inną szerokość, wysokość i końce, kilka jest ukruszonych. Bohater chodzi po płaskim z = 0."""
    x0, y0, x1, y1 = q
    rr, v, f, x = random.Random(seed), [], [], x0
    while x < x1 - .04:
        w = min(rr.uniform(.15, .27), x1 - x)
        gap, top, lean = rr.uniform(.008, .030), rr.uniform(.010, .024), rr.uniform(-.004, .004)
        a, b = y0 - rr.uniform(-.03, .07), y1 + rr.uniform(-.03, .07)
        broken = rr.random()
        if broken < .07:  # ukruszony koniec, tylko przy brzegu
            a += rr.uniform(.12, .42)
        elif broken < .14:
            b -= rr.uniform(.12, .42)
        cuts = [a, b]
        if b - a > 2.6 and rr.random() < .6:  # sztukowana na legarze
            m = a + (b - a) * rr.choice((.35, .5, .65))
            cuts = [a, m - .006, m + .006, b]
        for c0, c1 in zip(cuts[::2], cuts[1::2]):
            n, first, sag = max(3, round((c1 - c0) / .5)), len(v), rr.uniform(-.004, .004)
            for i in range(n + 1):
                t = i / n
                y, z = c0 + (c1 - c0) * t, top + sag * math.sin(math.pi * t) + rr.uniform(-.002, .002)
                l, r = x + gap / 2 + rr.uniform(0, .008), x + w - gap / 2 - rr.uniform(0, .008)
                skew = rr.uniform(-.03, .03) if i in (0, n) else 0
                v += [(l, y - skew, z - .05), (r, y + skew, z - .05), (r, y + skew, z - lean), (l, y - skew, z + lean)]
            f += [(first, first + 1, first + 2, first + 3), tuple(first + 4 * n + k for k in (3, 2, 1, 0))]
            for i in range(n):
                o = first + 4 * i
                f += [(o + k, o + 4 + k, o + 4 + (k + 1) % 4, o + (k + 1) % 4) for k in range(4)]
        x += w
    mesh(v, f, kit.old_deck(), "deski")
    if base:  # legary i ciemność pod deskami
        bx(x0 + .05, y0 + .08, -.35, x1 - .05, y1 - .08, -.075, flat((0.016, 0.013, 0.010), .95))


def pile(x, y, r, top, seed):
    """Pal wbity w dno: nierówny, lekko pochylony, u dołu mokry i obrośnięty."""
    rr = random.Random(seed)
    lean = (rr.uniform(-.03, .03), rr.uniform(-.03, .03), 1)
    k = [rr.uniform(.93, 1.07) for _ in range(5)]
    lathe((x - lean[0] * 3.5, y - lean[1] * 3.5, -3.5), [(r * 1.1, 0), (r * 1.08 * k[0], 2.0), (r * k[1], 2.9), (r * k[2], 3.3), (r * k[3], 3.5 + top * .6), (r * .96 * k[4], 3.5 + top - .03), (r * .72, 3.5 + top)], kit.old_deck((0.085, 0.066, 0.048)), 11, lean)
    if top > .05:
        lathe((x, y, top - .001), [(r * .74, 0), (r * .3, .012), (.0, .008)], kit.old_deck((0.10, 0.08, 0.06)), 11)


def plaza():
    st, tr = stone((0.33, 0.32, 0.30), .9, False), slabs((0.24, 0.235, 0.225), 1.0, .5)
    x0, y0, x1, y1 = rc(612, 608, 676, 670)
    cr(x0 + .4, y0 + .4, x1 - .4, y1 - .4)
    bx(x0, y0, -.2, x1, y1, .10, tr)
    for i, (r, h) in enumerate(((.5, .22), (1.0, .66))):
        for a in ((x0 + r, y0 + r, x1 - r, y0 + r + .55), (x0 + r, y1 - r - .55, x1 - r, y1 - r), (x0 + r, y0 + r, x0 + r + .55, y1 - r), (x1 - r - .55, y0 + r, x1 - r, y1 - r)):
            bx(a[0], a[1], 0, a[2], a[3], h + (.002 if a[2] - a[0] > 1 else 0), st)
    bx(x0 + 1.2, y0 + 1.2, .1, x1 - 1.2, y1 - 1.2, .48, water())
    for dx in (-1, 1):
        for dy in (-1, 1):
            bx(dx * 1.0 - .42, dy * 1.0 - .42, .1, dx * 1.0 + .42, dy * 1.0 + .42, 1.5, st)
            bx(dx * 1.0 - .52, dy * 1.0 - .52, 1.5, dx * 1.0 + .52, dy * 1.0 + .52, 1.66, st)
            lathe((dx * 1.0, dy * 1.0, 1.66), [(.30, 0), (.36, .1), (.2, .24)], st, 10)
    miner(0, 0, 1.5, st)
    for px, py in ((603, 607), (686, 607), (603, 686), (688, 686)):
        x, y = P2(px, py)
        oak(x, y, 5.4, px + py, px)
        lathe((x, y, 0), [(.95, 0), (.95, .3), (.78, .3), (.78, .2)], st, 10, smooth=False); cc(x, y, 1.0)
    for px, py, r in ((644, 602, 180), (644, 678, 0), (682, 640, 90), (605, 640, -90)):
        x, y = P2(px, py)
        bench(x, y, r); w, h = (.85, .32) if r in (0, 180) else (.32, .85); cr(x - w, y - h, x + w, y + h)
    for px, py, lit, fl in ((609, 601, True, False), (681, 676, True, False), (681, 601, True, False), (609, 677, False, False)):
        x, y = P2(px, py)
        lamp_post(x, y, lit, WARM, 300, fl); cc(x, y, .2)
    stall(X(697), Y(610), 90, OXBLOOD); cr(X(697) - .75, Y(610) - 1.3, X(697) + .75, Y(610) + 1.3)
    cart(X(597), Y(691), 12); cr(X(597) - 1.1, Y(691) - .75, X(597) + 1.5, Y(691) + .75)


def miner(x, y, z, st):
    """Pomnik górnika z kilofem i lampą."""
    b = metal((0.07, 0.10, 0.085), .6, .4)
    lathe((x, y, .1), [(.6, 0), (.55, .9), (.68, .95), (.68, 1.1), (.45, 1.2), (.4, z - .1), (.5, z), (.5, z + .1)], st, 8, smooth=False)
    z += .2
    for s in (-1, 1):
        lathe((x + s * .15, y, z), [(.14, 0), (.1, .12), (.1, .5), (.14, .95)], b, 8)
        rod((x + s * .3, y, z + 1.55), (x + s * .42, y - .18, z + 1.15), .075, b)
    lathe((x, y, z + .85), [(.22, 0), (.24, .25), (.33, .72), (.2, .85), (.09, .9), (.09, 1.0)], b, 10)
    lathe((x, y, z + 1.82), [(.07, 0), (.14, .08), (.15, .22), (.2, .24), (.13, .34), (.02, .4)], b, 10)
    rod((x - .42, y - .18, z + 1.15), (x - .55, y - .45, z + 1.7), .07, b)
    beam((x - .5, y - .55, z + .9), (x - .6, y - .35, z + 2.5), .05, b); beam((x - 1.0, y - .38, z + 2.3), (x - .15, y - .33, z + 2.42), .07, b)
    rod((x + .42, y - .18, z + 1.15), (x + .46, y - .35, z + .95), .06, b); lathe((x + .46, y - .36, z + .62), [(.07, 0), (.08, .2), (.02, .3)], b, 8)


def park():
    st = stone((0.29, 0.28, 0.265), .8, False)
    x, y = P2(642, 459)  # kapliczka z mapy
    bx(x - 1.75, y - 1.55, 0, x + 1.75, y + 1.55, .35, st); bx(x - 1.25, y - 1.05, .35, x + 1.25, y + 1.05, .8, st); bx(x - .6, y - .5, .8, x + .6, y + .5, 2.3, st); bx(x - .75, y - .65, 2.3, x + .75, y + .65, 2.5, st)
    beam((x, y, 2.5), (x, y, 4.0), .2, st); beam((x - .5, y, 3.4), (x + .5, y, 3.4), .2, st); cr(x - 1.8, y - 1.6, x + 1.8, y + 1.6)
    for d in (-.9, 0, .9):
        lathe((x + d, y - 1.3, .35), [(.05, 0), (.05, .16)], glow((1, .5, .15), 6), 8)
    kit.lamp((x, y - 1.7, .8), WARM, 40, .15)
    x, y = P2(655, 409)  # studnia
    lathe((x, y, 0), [(.85, 0), (.85, .8), (.62, .8), (.62, .1)], st, 12, smooth=False); cc(x, y, .95)
    wd = planks((0.12, 0.08, 0.05), .2, "z")
    for s in (-1, 1):
        beam((x + s * .75, y, .6), (x + s * .75, y, 2.2), .11, wd)
        mesh([(x - 1, y + s * .8, 2.0), (x + 1, y + s * .8, 2.0), (x + 1, y, 2.6), (x - 1, y, 2.6)], [(0, 1, 2, 3)], WOODROOF("x"))
    rod((x - .75, y, 1.85), (x + .75, y, 1.85), .06, wd); rod((x, y, 1.85), (x, y, 1.0), .012, IRON()); lathe((x, y, .8), [(.13, 0), (.16, .25)], wd, 10)
    for px, py, h in ((638, 396, 6.6), (690, 401, 6.0), (689, 441, 6.6), (621, 478, 6.4), (691, 477, 5.8), (687, 524, 6.2)):
        a, b = P2(px, py)
        oak(a, b, h, px, py); cc(a, b, .38)
    for px, py, r in ((652, 433, 180), (677, 408, 90), (612, 440, -90), (680, 466, 180)):
        a, b = P2(px, py)
        bench(a, b, r); w, h = (.85, .32) if r == 180 else (.32, .85); cr(a - w, b - h, a + w, b + h)
    for px, py, lit in ((609, 417, True), (676, 450, True), (676, 388, False), (612, 486, True)):
        a, b = P2(px, py)
        lamp_post(a, b, lit, WARM, 230, h=3.0); cc(a, b, .2)


def turned(p, h, prof, mat, key):
    """Toczony słupek: jeden model, wiele kopii. Profil podany dla wysokości 1."""
    if key not in kit._shared:
        ob = lathe((0, 0, 0), [(r, z * h) for r, z in prof], mat, 18)
        kit._shared[key] = ob.data
        bpy.data.objects.remove(ob)
    ob = kit.put(kit._shared[key], *p)
    ob.modifiers.new("split", "EDGE_SPLIT").split_angle = math.radians(40)


def gazebo():
    """Altanka z ławkami między ósemką a kościołem: toczone słupy i łamany dach z gontu."""
    x0, y0, x1, y1 = rc(741, 511, 770, 559)
    m, eave, top, rr = (x0 + x1) / 2, 2.42, 4.15, random.Random(8)
    wd, wx, wy, dark = *(kit.timber((0.19, 0.12, 0.068), a) for a in "zxy"), planks((0.10, 0.065, 0.04), .16, "y")
    # podłoga z osobnych desek w kamiennej obwódce
    y = y0
    while y < y1 - .02:
        w = min(rr.uniform(.17, .21), y1 - y)
        box((m, y + w / 2, -.12), (x1 - x0, w - .012, .14 + rr.uniform(-.004, .004)), planks((0.19, 0.135, 0.085), .5, "x"))
        y += w
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, b = Vector(a), Vector(b)
        d, n = (b - a).normalized(), round((b - a).length / .42)
        for i in range(n):
            p = a + d * ((i + .5) * (b - a).length / n) + Vector((d.y, -d.x)) * .13
            box((p.x, p.y, -.1), ((b - a).length / n - .02, .25, .125 + rr.uniform(-.008, .008)), stone((0.22, 0.215, 0.20), .8, False), math.degrees(math.atan2(d.y, d.x)) + rr.uniform(-1.5, 1.5))
    # słupy, belka wieńcząca i łukowe zastrzały
    post = [(.105, 0), (.105, .05), (.082, .062), (.092, .078), (.078, .095), (.066, .13), (.072, .30), (.074, .45), (.060, .84), (.060, .86), (.078, .872), (.064, .888), (.070, .91), (.098, .945), (.105, .96), (.105, 1)]
    px, py = (x0 + .15, x1 - .15), [y0 + .15 + (y1 - y0 - .3) * t / 3 for t in range(4)]
    for x in px:
        for y in py:
            turned((x, y, .02), 2.28, post, wd, "slup"); cc(x, y, .14)
    frame = [((a, py[0]), (a, py[-1])) for a in px] + [((px[0], b), (px[1], b)) for b in (py[0], py[-1])]
    for a, b in frame:
        sweep([(*a, 2.37), (*b, 2.37)], .13, .15, wx if a[1] == b[1] else wy, cut=.15)
    def brace(x, y, dx, dy, r=.62):
        arc = [math.radians(t * 15) for t in range(7)]
        sweep([(x + dx * (.04 + r * (1 - math.cos(t))), y + dy * (.04 + r * (1 - math.cos(t))), 2.30 - r * (1 - math.sin(t))) for t in arc], .055, .075, wd, (-dy, dx, 0))
    for x in px:
        for i, y in enumerate(py):
            if i: brace(x, y, 0, -1)
            if i < 3: brace(x, y, 0, 1)
    for y in (py[0], py[-1]):
        brace(px[0], y, 1, 0, .85); brace(px[1], y, -1, 0, .85)
    # dach: obrys okapu o zaokrąglonych narożnikach zbiega się łukiem do krótkiej kalenicy
    hx, hy, rad = (x1 - x0) / 2 + .45, (y1 - y0) / 2 + .45, 1.25
    cy, ridge = (y0 + y1) / 2, hy - hx + .35
    rim = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(9):
            t = math.radians(a0 + i * 11.25)
            rim.append(Vector((m + sx * (hx - rad) + rad * math.cos(t), cy + sy * (hy - rad) + rad * math.sin(t))))
    rim = [p for a, b in zip(rim, rim[1:] + rim[:1]) for p in [a.lerp(b, i / k) for k in [max(1, round((b - a).length / .28))] for i in range(k)]]
    foot = [Vector((m, min(cy + ridge, max(cy - ridge, p.y)))) for p in rim]
    def at(i, s, off=0.0):
        """Punkt dachu: i to miejsce na obwodzie (ułamkowe), s idzie od okapu (0) do kalenicy (1)."""
        k, n = int(i) % len(rim), len(rim)
        p, q = rim[k].lerp(rim[(k + 1) % n], i % 1), foot[k].lerp(foot[(k + 1) % n], i % 1)
        g = p.lerp(q, s)
        return Vector((g.x, g.y, eave + (top - eave) * (.50 * s + .50 * max(0, s) ** 2.2) + off))
    n, rows = len(rim), 12
    shell = [at(i, j / rows * .985, -.035) for j in range(rows + 1) for i in range(n)]
    mesh(shell, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)], dark, "roof", True)
    for i in range(0, n, 3):
        sweep([at(i, s / 8 * .97, -.085) for s in range(9)], .06, .09, dark)
    sweep([at(i, 0, -.05) for i in range(n)], .035, .15, kit.timber((0.12, 0.078, 0.046), "y"), closed=True)
    v, f, rows = [], [], 21
    for j in range(rows):
        s = j / rows
        ring = [at(i, s) for i in range(n)]
        around = sum((b - a).length for a, b in zip(ring, ring[1:] + ring[:1]))
        count, i = max(8, round(around / .165)), rr.random()
        # krok po obwodzie według długości, a nie numeru punktu
        length = [0]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            length.append(length[-1] + (b - a).length)
        for c in range(count):
            want = (c + (j % 2) * .5 + rr.uniform(-.08, .08)) / count * around % around
            k = next(q for q in range(n) if length[q + 1] > want)
            u = k + (want - length[k]) / max(1e-6, length[k + 1] - length[k])
            lo, hi = at(u, max(-.012, s - .012 + rr.uniform(-.004, .004))), at(u, min(.995, s + 1.9 / rows))
            side = (at(u + .2, s) - at(u - .2, s)).normalized()
            down = (lo - hi).normalized()
            up = down.cross(side).normalized()
            up = up if up.z > 0 else -up
            w, l = around / count * rr.uniform(.44, .49), (lo - hi).length
            shape = ((-1, 0), (1, 0), (1, .80), (.72, .94), (.25, 1), (-.25, 1), (-.72, .94), (-1, .80))
            b, lift = len(v), rr.uniform(.018, .03)
            for h in (.020, 0):
                v.extend(hi + side * a * w + down * t * l + up * (h + lift * t) for a, t in shape)
            f.append(tuple(range(b, b + 8)))
            f.extend((b + q, b + 8 + q, b + 8 + (q + 1) % 8, b + (q + 1) % 8) for q in range(8))
    mesh(v, f, kit.shingle(), "roof")
    # gąsior na kalenicy i toczone pazdury na jego końcach
    cap = metal((0.10, 0.085, 0.07), .4, .5)
    sweep([(m, cy - ridge - .12, top + .02), (m, cy + ridge + .12, top + .02)], .20, .10, cap, cut=.45)
    for y in (cy - ridge, cy + ridge):
        lathe((m, y, top), [(.11, 0), (.11, .05), (.05, .09), (.035, .16), (.075, .22), (.085, .27), (.06, .33), (.022, .38), (.018, .52), (.002, .6)], cap, 16)
    # balustrada z toczonych tralek
    rail = [(.030, 0), (.030, .10), (.018, .14), (.026, .19), (.034, .30), (.026, .48), (.015, .66), (.024, .74), (.018, .80), (.030, .87), (.030, 1)]
    for a, b in (((px[0], py[0]), (px[0], py[-1])), ((px[0], py[-1]), (px[1], py[-1]))):
        a, b = Vector(a), Vector(b)
        g = wx if a.y == b.y else wy
        sweep([(*a, .90), (*b, .90)], .10, .055, g, cut=.4); sweep([(*a, .12), (*b, .12)], .06, .05, g)
        k = round((b - a).length / .15)
        for i in range(1, k):
            p = a.lerp(b, i / k)
            if all((p - Vector((x, y))).length > .12 for x in px for y in py):
                turned((p.x, p.y, .14), .74, rail, wd, "tralka")
    cr(x0, y0, x0 + .3, y1); cr(x0, y1 - .3, x1, y1)
    for t in (.2, .5, .8):
        y = y0 + (y1 - y0) * t
        bench(x0 + .62, y, 90 + 180); cr(x0 + .3, y - .85, x0 + .95, y + .85)
    lamp_head((m, cy, 2.0), True, WARM, 170, True)
    rod((m, cy, 2.55), (m, cy, top - .1), .01, IRON())


def shelter():
    """Zadaszenie przy ósemce, na mapie trójkątny dach od wschodu: drewutnia i warsztat pod jednym spadem, otwarte na plac.

    W nocy leży tu martwy pies, przy którym Marek spotyka pierwszego zombie."""
    x0, y0, x1, y1 = rc(*BUILDINGS["8"])[2], Y(588), X(698), Y(549)  # od ściany domu na wschód
    top, low, rr = 3.05, 2.28, random.Random(41)
    post, along = kit.timber((0.145, 0.095, 0.056), "z"), kit.timber((0.135, 0.088, 0.052), "y")
    grey, dark = planks((0.155, 0.118, 0.080), .19, "z"), planks((0.095, 0.062, 0.040), .17, "y")
    slope = lambda x: top + (low - top) * (x - x0) / (x1 - x0)
    # słupy z zastrzałami, oczepy, krokwie
    ys = [y0 + .12 + (y1 - y0 - .24) * i / 3 for i in range(4)]
    for i, y in enumerate(ys):
        bx(x1 - .26, y - .15, -.1, x1 + .04, y + .15, .10, stone((0.22, 0.215, 0.20), .8, False))
        beam((x1 - .11, y, .1), (x1 - .11 + rr.uniform(-.02, .02), y, low - .20), .15, post); cc(x1 - .11, y, .15)
        for s in (-1, 1):
            if 0 <= i + s < 4:
                beam((x1 - .11, y, low - .78), (x1 - .11, y + s * .56, low - .20), .08, post)
    beam((x1 - .11, y0 - .10, low - .12), (x1 - .11, y1 + .10, low - .12), .15, along)
    beam((x0 + .08, y0 - .10, top - .16), (x0 + .08, y1 + .10, top - .16), .15, along)
    n = 8
    for i in range(n + 1):
        y = y0 + .06 + (y1 - y0 - .12) * i / n
        beam((x0 + .02, y, slope(x0) - .04), (x1 + .38, y, slope(x1 + .38) - .04), .09, kit.timber((0.12, 0.08, 0.048), "x"), .13)
    # dach: deski, a na nich gont; przy okapie kilka gontów brakuje
    a, b, c, d = x0, y0 - .28, x1 + .45, y1 + .28
    for o, t, m in ((.02, .05, dark), (.05, .10, WOODROOF("y"))):
        v = [(a, b, slope(a) + o), (c, b, slope(c) + o), (c, d, slope(c) + o), (a, d, slope(a) + o)]
        mesh(v + [(x, y, z + t - o) for x, y, z in v], kit.BOX_F, m, "roof")
        c -= .04
    # ściana od północy: pionowe deski, niektóre krótsze albo z wyrwą
    x = x0 + .04
    while x < x1 - .1:
        w = rr.uniform(.15, .22)
        h = slope(x) - .12 - (rr.uniform(.2, .7) if rr.random() < .16 else 0)
        box((x + w / 2, y1 - .06, .02), (w - .014, .03, h), grey, 0, rr.uniform(-.7, .7))
        x += w
    for z in (.5, 1.7):
        beam((x0, y1 - .10, z), (x1 - .1, y1 - .10, z), .07, kit.timber((0.13, 0.085, 0.05), "x"))
    cr(x0, y1 - .16, x1, y1 + .1)
    # od wschodu niska ścianka z desek
    for i, y in enumerate(ys[:-1]):
        for k in range(4):
            if (i, k) != (0, 3):
                beam((x1 - .10, y + .06, .16 + k * .24 + rr.uniform(-.02, .02)), (x1 - .10, ys[i + 1] - .06, .16 + k * .24 + rr.uniform(-.02, .02)), .035, planks((0.15, 0.112, 0.074), .2, "y"), .20)
    cr(x1 - .2, y0, x1, y1)
    # drewno na opał ułożone pod ścianą domu
    bark_, cut, wa, wb = flat((0.075, 0.052, 0.036), .95, 1.0), flat((0.30, 0.215, 0.13), .85, .5), y0 + 1.75, y1 - 1.0
    for row in range(7):
        y, z = wa + .08 * (row % 2) + rr.uniform(0, .05), .09 + row * .148
        while y < wb - (0 if row < 5 else rr.uniform(.6, 1.6)):
            r, l = rr.uniform(.068, .086), rr.uniform(.44, .54)
            lathe((x0 + .05, y, z), [(r, 0), (r, l)], bark_, 8, (1, 0, 0)); lathe((x0 + .05 + l, y, z), [(r, 0), (r * .92, .008), (0, .009)], cut, 8, (1, 0, 0))
            y += r * 2 + .006
    for y in (wa - .12, wb + .10):
        beam((x0 + .30, y, 0), (x0 + .30, y, 1.25), .07, post)
    cr(x0, wa - .1, x0 + .62, wb + .1)
    # pieniek z drzazgami
    lathe((x0 + .55, y0 + .95, 0), [(.24, 0), (.21, .08), (.20, .42)], bark_, 14); lathe((x0 + .55, y0 + .95, .42), [(.20, 0), (.19, .012), (0, .013)], cut, 14); cc(x0 + .55, y0 + .95, .25)
    for i in range(22):
        box((x0 + .55 + rr.gauss(0, .42), y0 + .95 + rr.gauss(0, .38), .0), (rr.uniform(.05, .13), rr.uniform(.015, .03), .014), cut, rr.uniform(0, 180))
    # stół warsztatowy pod północną ścianą, na nim imadło, młotek i puszki
    tx0, tx1, ty0, ty1 = x0 + 1.55, x1 - .35, y1 - .80, y1 - .18
    bx(tx0, ty0, .80, tx1, ty1, .87, planks((0.17, 0.12, 0.075), .2, "x")); bx(tx0 + .06, ty0 + .08, .26, tx1 - .06, ty1, .30, planks((0.13, 0.09, 0.06), .2, "x"))
    for u in (tx0 + .08, tx1 - .08):
        for w in (ty0 + .08, ty1 - .06):
            beam((u, w, 0), (u, w, .80), .08, post)
    cr(tx0, ty0, tx1, ty1)
    iron = IRON()
    box((tx0 + .35, ty0 + .12, .87), (.12, .20, .13), iron); box((tx0 + .35, ty0 + .02, .95), (.14, .05, .09), iron); rod((tx0 + .35, ty0 + .02, .97), (tx0 + .35, ty0 - .14, .97), .014, iron); rod((tx0 + .26, ty0 - .13, .97), (tx0 + .44, ty0 - .13, .97), .008, iron)
    beam((tx1 - .75, ty0 + .22, .89), (tx1 - .42, ty0 + .30, .89), .025, kit.timber((0.22, 0.15, 0.09), "x")); box((tx1 - .41, ty0 + .30, .87), (.05, .13, .045), iron, 14)
    for u, h, r in ((.16, .15, .055), (.30, .11, .06), (1.3, .16, .05)):
        lathe((tx1 - u, ty1 - .14, .87), [(r, 0), (r, h), (r * .9, h), (r * .9, h - .01), (0, h - .01)], metal((0.13, 0.10, 0.085), .45), 12)
    for u, l in ((.9, .5), (1.15, .62), (1.6, .44)):  # narzędzia na ścianie
        beam((x0 + 1.2 + u, y1 - .12, 1.92), (x0 + 1.2 + u, y1 - .12, 1.92 - l), .025, kit.timber((0.20, 0.14, 0.085), "z")); box((x0 + 1.2 + u, y1 - .13, 1.92 - l - .04), (.15, .03, .06), iron)
    # latarnia na haku
    lx, ly = x1 - .55, y0 + 3.3
    rod((lx, ly, slope(lx) - .1), (lx, ly, 2.06), .008, iron); lamp_head((lx, ly, 1.74), True, WARM, 42, True)
    if not kit.DAY:
        dead_dog(X(683.5), Y(566))


DOG_TURN = 90


def dead_dog(x, y):
    """Pies z rozszarpanym brzuchem, obroża ma ten sam kolor co smycz przy budzie. Źródło: tools/cache/meshy/pies.glb."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache", "meshy", "pies.glb"))
    dog = next(o for o in set(bpy.data.objects) - old if o.type == "MESH")
    me = dog.data
    me.transform(dog.matrix_world)
    v = np.array([p.co for p in me.vertices])
    k = .74
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(DOG_TURN), 4, "Z") @ Matrix.Scale(k, 4)
    me.transform(m @ Matrix.Translation((0, 0, -float(np.percentile(v[:, 2], .5)))))
    dog.matrix_world = Matrix.Identity(4)
    dog.name = "pies"
    nt = me.materials[0].node_tree  # mokra, przygaszona sierść
    skin = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = skin.inputs["Base Color"].links[0].from_socket
    dull = nt.nodes.new("ShaderNodeHueSaturation")
    dull.inputs["Saturation"].default_value, dull.inputs["Value"].default_value = .62, .62
    nt.links.new(src, dull.inputs["Color"]); nt.links.new(dull.outputs[0], skin.inputs["Base Color"])
    skin.inputs["Roughness"].default_value = .55
    # rozdarty brzuch: skóra zapada się do środka i zmienia w mięso o postrzępionym brzegu
    rr, belly = random.Random(6), Vector((x + .02, y - .10, .15))
    torn, wet = me.materials.append(flesh()) or len(me.materials) - 1, me.materials.append(flat((0.10, 0.005, 0.005), .12, .5, .6)) or len(me.materials) - 1
    far = lambda q: math.sqrt(((q.x - belly.x) / 1.55) ** 2 + (q.y - belly.y) ** 2 + (q.z - belly.z) ** 2) + .018 * math.sin(q.x * 71) + .016 * math.sin(q.z * 93 + q.x * 40)
    for p in me.vertices:
        t = far(p.co)
        if t < .125:
            p.co += Vector((0, .075, -.01)) * (1 - (t / .125) ** 2)
    for f in me.polygons:
        t = far(f.center)
        if t < .112:
            f.material_index = torn
        elif t < .150:
            f.material_index = wet
    # wnętrzności wywleczone na bruk
    gut = flat((0.23, 0.050, 0.045), .16, .5, .7)
    for i, (u, reach) in enumerate(((-.10, .30), (-.02, .42), (.07, .34), (.13, .22))):
        pts, side = [], rr.uniform(-.08, .08)
        for j in range(26):
            t = j / 25
            pts.append((belly.x + u + side * t + .055 * math.sin(t * 13 + i * 2) * min(1, t * 3), belly.y + .04 - reach * t + .03 * math.cos(t * 17 + i), max(.026 + .010 * (i % 2), belly.z - .03 - .42 * t) + .008 * math.sin(t * 31)))
        sweep(pts, .040 - .004 * i, .040 - .004 * i, gut, cut=.42)
    for i in range(9):
        heap((belly.x + rr.uniform(-.16, .18), belly.y - rr.uniform(.05, .34), .0), rr.uniform(.025, .055), rr.uniform(.025, .05), flesh(), i)
    # kałuża, rozmazy od ciągnięcia i krople
    red, dry = flat((0.080, 0.005, 0.005), .10, .15, .5), flat((0.040, 0.005, 0.004), .40, .1, .5)

    def blot(cx, cy, size, seed, mat, z, wide=1.0, turn=0.0):
        q = random.Random(seed); a, b, c = (q.uniform(0, 6.3) for _ in "abc")
        n = 40
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            r = size * (1 + .20 * math.sin(3 * t + a) + .13 * math.sin(5 * t + b) + .07 * math.sin(11 * t + c))
            u, w = r * math.cos(t) * wide, r * math.sin(t)
            ring.append((cx + u * math.cos(turn) - w * math.sin(turn), cy + u * math.sin(turn) + w * math.cos(turn), z))
        mesh([(cx, cy, z)] + ring, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], mat, "krew")
    blot(x - .02, y - .16, .56, 3, dry, .004, 1.35, .1); blot(x + .04, y - .20, .44, 4, red, .007, 1.4, .15); blot(x + .50, y + .05, .17, 5, red, .007, 1.2)
    for i in range(5):  # ślad ciągnięcia od placu
        blot(x + .35 + .05 * i, y - .75 - .55 * i, .13 - .012 * i, 30 + i, dry if i % 2 else red, .005, .8 + rr.random(), 1.45)
    for i in range(46):
        g, d = rr.uniform(0, 6.3), .5 + abs(rr.gauss(0, .5))
        blot(x + d * math.cos(g) * 1.2, y - .12 + d * math.sin(g), rr.uniform(.010, .042), 50 + i, red if i % 3 else dry, .008)

def houses():
    limb = lambda f, a, b, z0, z1: beamwork(f, a, b, z0, z1)
    pl = lambda *c: plaster(c, wear=.62)
    # 1: chata rybacka, schody na piętro z boku
    q, s, n, w, e = cottage("1", 5.0, planks((0.20, 0.165, 0.12), .22, "z"), SLATE("y"), "y", 2.2)
    e.door(Y(636), mat=DOOR(BLUE)); e.window(Y(616), 1.0, shutters=DOOR(BLUE)); e.window(Y(617), 3.3, h=1.1); e.window(Y(634), 3.3, h=1.1, lit=True)
    w.door(Y(628), 1.3, 2.2, DOOR(BROWN)); w.window(Y(614), 1.0, lit=True, shutters=DOOR(BLUE)); w.window(Y(640), 1.0); w.window(Y(620), 3.3, h=1.1); w.window(Y(634), 3.3, h=1.1)
    w.lantern(Y(634.5), 2.5, True, WARM, 230)
    announcement(w, .50, 1.56)
    s.window(X(555), 1.0, shutters=DOOR(BLUE)); s.door(X(576), .9, 2.0, DOOR(BROWN)); s.window(X(560), 3.3, h=1.1)
    lad = planks((0.18, 0.13, 0.08), .2, "z")  # drabina na piętro do wędzarni
    for d in (-.25, .25):
        beam((X(549) + d, q[1] - .75, 0), (X(549) + d, q[1] - .08, 3.6), .07, lad)
    for i in range(11):
        t = (i + .5) / 11
        beam((X(549) - .25, q[1] - .75 + .67 * t, 3.6 * t), (X(549) + .25, q[1] - .75 + .67 * t, 3.6 * t), .045, lad)
    s.door(X(549), .8, 1.7, DOOR(BROWN)); cr(X(549) - .4, q[1] - .85, X(549) + .4, q[1])
    for i in range(6):  # ryby na sznurze
        fx = X(564) + i * .28
        rod((fx, q[1] - .3, 2.5), (fx, q[1] - .3, 2.38), .006, IRON()); lathe((fx, q[1] - .3, 2.02), [(.01, 0), (.05, .1), (.055, .22), (.02, .33), (.05, .4)], flat((0.25, 0.24, 0.22), .35), 7)
    rope((X(562), q[1] - .3, 2.55), (X(576), q[1] - .3, 2.55), .01, IRON(), .06)
    # 3: wieża rybacka, obok klapa w ziemi
    x0, y0, x1, y1 = B("3")
    cr(x0, y0, x1, y1)
    st, wd = stone((0.22, 0.21, 0.19), 1.0), planks((0.15, 0.10, 0.06), .2, "z")
    bx(x0, y0, -2.5, x1, y1, .35, st)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for dx in (-1, 1):
        for dy in (-1, 1):
            beam((cx + dx * 2.0, cy + dy * 2.2, .3), (cx + dx * 1.45, cy + dy * 1.6, 8.6), .24, wd)
    for z in (2.4, 4.6, 6.6):
        k = 2.0 - .55 * z / 8.6
        for dx in (-1, 1):
            beam((cx + dx * k, cy - k * 1.1, z), (cx + dx * k, cy + k * 1.1, z), .14, wd); beam((cx - k, cy + dx * k * 1.1, z), (cx + k, cy + dx * k * 1.1, z), .14, wd)
            beam((cx + dx * k, cy - k * 1.1, z), (cx + dx * (k - .1), cy + k * 1.05, z + 1.9), .09, wd); beam((cx - k, cy + dx * k * 1.1, z), (cx + k - .1, cy + dx * k * 1.05, z + 1.9), .09, wd)
    bx(cx - 1.9, cy - 2.1, 6.55, cx + 1.9, cy + 2.1, 6.72, planks((0.20, 0.14, 0.085), .2, "x"))
    for a, b in (((-1.8, -2), (1.8, -2)), ((1.8, -2), (1.8, 2)), ((1.8, 2), (-1.8, 2)), ((-1.8, 2), (-1.8, -2))):
        railing((cx + a[0], cy + a[1], 6.72), (cx + b[0], cy + b[1], 6.72))
    for s_ in (-1, 1):
        mesh([(cx + s_ * 2.3, cy - 2.5, 8.3), (cx + s_ * 2.3, cy + 2.5, 8.3), (cx, cy + 2.5, 9.9), (cx, cy - 2.5, 9.9)], [(0, 1, 2, 3)], WOODROOF("y"))
    lamp_head((cx, cy, 7.4), True, SODIUM, 420)
    for d in (-.25, .25):
        beam((x1 - .3, cy + d, .3), (x1 - .75, cy + d, 6.7), .07, wd)
    for i in range(20):
        t = (i + .5) / 20
        beam((x1 - .3 - .45 * t, cy - .25, .3 + 6.4 * t), (x1 - .3 - .45 * t, cy + .25, .3 + 6.4 * t), .04, wd)
    hx, hy = P2(569, 748)
    for q in ((-.75, -.7, .75, -.52), (-.75, .52, .75, .7), (-.75, -.52, -.58, .52), (.58, -.52, .75, .52)):  # cembrowina, a w środku ciemność i drabina
        bx(hx + q[0], hy + q[1], 0, hx + q[2], hy + q[3], .16, st)
    bx(hx - .58, hy - .52, .0, hx + .58, hy + .52, .015, flat((0.004, 0.004, 0.005), .95))
    for d in (-.22, .22):
        beam((hx - .38, hy + d, .0), (hx - .50, hy + d, .52), .06, wd)
    for z in (.10, .36):
        rod((hx - .38 - .12 * z / .52, hy - .22, z), (hx - .38 - .12 * z / .52, hy + .22, z), .02, wd)
    lid = Matrix.Translation((hx, hy + .66, .14)) @ Matrix.Rotation(math.radians(104), 4, "X")  # klapa odchylona na zawiasach, na niej trzy koła
    if kit.DAY:  # w dzień jest zamknięta, patrz nail_doors()
        lid = Matrix.Translation((0, 0, -9))
    ww = planks((0.13, 0.085, 0.05), .18, "y")
    parts = [bx(-.60, 0, 0, .60, 1.08, .06, ww)] + [bx(-.60, a, .06, .60, a + .08, .08, IRON()) for a in (.12, .88)] + [bx(-.60, a, -.02, .60, a + .08, .0, IRON()) for a in (.12, .88)]
    for a, b in ((-.24, .40), (.24, .40), (0, .70)):
        parts.append(lathe((a, b, -.006), [(.19, .006), (.19, .0), (.155, .0), (.155, .006)], flat((0.40, 0.34, 0.24), .9), 24))
    for o in parts:
        o.matrix_world = lid @ o.matrix_world
    cr(hx - .75, hy - .7, hx + .75, hy + .85)
    # 4: większy dom z tarasem i ogrodem
    q, s, n, w, e = cottage("4", 6.0, pl(.40, .37, .30), SLATE("y"), "y", 3.6)
    limb(n, q[0], q[2], 2.9, 6.0); n.door(X(587), 1.2, 2.2, DOOR(GREEN)); dress(n, q[0], q[2], 2, (X(587),), 2.6, (3,), (), DOOR(GREEN))
    dress(w, q[1], q[3], 2, (Y(935),), 3.0, (7,), (2,), DOOR(GREEN)); w.door(Y(935), mat=DOOR(BROWN)); n.lantern(X(600), 2.6, True, WARM, 230)
    terrace("4t", 3.0, pl(.40, .37, .30)); t = B("4t")
    tn = Face("N", t[3]); tn.window(X(541), 1.0, shutters=DOOR(GREEN)); tn.window(X(556), 1.0, shutters=DOOR(GREEN), lit=True); tw = Face("W", t[0]); tw.window(Y(868), 1.0); tw.window(Y(890), 1.0, boarded=True)
    px0, py0, px1, py1 = rc(*POOL)
    mt = slabs((0.40, 0.38, 0.31), .7, .5)
    for a in ((px0 - .45, py0 - .45, px1 + .45, py0), (px0 - .45, py1, px1 + .45, py1 + .45), (px0 - .45, py0, px0, py1), (px1, py0, px1 + .45, py1)):
        bx(a[0], a[1], -.3, a[2], a[3], .22, mt)
    pool(px0, py0, px1, py1, mt); cr(px0 - .45, py0 - .45, px1 + .45, py1 + .45)
    lantern_post(X(524), Y(948), True, WARM, 130, rot=.8); cc(X(524), Y(948), .15)
    # 5: dom mieszkalny
    q, s, n, w, e = cottage("5", 5.8, brick(*RED), WOODROOF("y"), "y", 3.2)
    n.door(X(636), mat=DOOR(OXBLOOD)); dress(n, q[0], q[2], 2, (X(636),), 2.4, (4,), (), DOOR(OXBLOOD)); s.window(X(625), 1.0, shutters=DOOR(OXBLOOD)); s.window(X(647), 1.0, shutters=DOOR(OXBLOOD), boarded=True); s.window(X(636), 3.7)
    dress(w, q[1], q[3], 2, (), 3.0, (5,), (1,), DOOR(OXBLOOD)); n.lantern(X(646), 2.6, True, WARM, 200)
    t = terrace("5t", 3.1, brick(*RED)); te = Face("E", t[2]); te.window(Y(715), 1.0, shutters=DOOR(OXBLOOD)); te.window(Y(736), 1.0, shutters=DOOR(OXBLOOD), lit=True); Face("N", t[3]).window(X(671), 1.0, shutters=DOOR(OXBLOOD))
    e.window(Y(765), 1.0, boarded=True); e.window(Y(765), 3.7)
    # 6: sklep, ciemne drewno i krzyżowy dach
    q, s, n, w, e = cottage("6", 4.2, planks((0.10, 0.060, 0.038), .24, "x"), DARKROOF("y"), "y", 4.6)
    m = (q[1] + q[3]) / 2
    house(q[0] - .02, m - 3, q[2] + .02, m + 3, 4.21, planks((0.10, 0.060, 0.038), .24, "x"), "x", 3.6, .5, DARKROOF("x"), False)
    w.door(Y(785), 1.2, 2.2, DOOR(GREEN)); sign(w, Y(785), 2.85, "SKLEP", 2.0, .36, (0.09, 0.035, 0.03)); w.window(Y(769), .9, 1.8, 1.3, boarded=True); w.window(Y(802), .9, 1.8, 1.3); w.window(Y(785), 4.6, h=1.0, lit=(.9, .12, .06)); w.lantern(Y(777), 2.7, True, SODIUM, 260, True)
    n.window(X(730), 1.0, boarded=True); n.window(X(762), 1.0)
    for i, (px, py) in enumerate(((706, 771), (706.5, 799))):
        a, b = P2(px, py); barrel(a, b); cc(a, b, .36)
    # 7: ratusz
    w_ = pl(.42, .38, .29)
    for k in ("7n", "7s"):
        q, s, n, w, e = cottage(k, 5.4, w_, WOODROOF("x"), "x", 2.4, False)
        c = (q[1] + q[3]) / 2
        w.window(c, 1.1, 1.0, 1.6, boarded=k == "7s"); w.window(c, 3.6, 1.0, 1.4)
    q, s, n, w, e = cottage("7", 9.0, stone((0.30, 0.285, 0.26), 1.2), SLATE("y"), "y", 3.0, False)
    tr = stone((0.36, 0.34, 0.31), 1.0, False)
    c = (q[1] + q[3]) / 2
    w.cornice(q[1], q[3], 4.6, .22, tr); w.cornice(q[1], q[3], 8.8, .4, tr); town_hall_door(w, c)
    for u in (c - 3.4, c + 3.4):
        w.window(u, 1.2, 1.1, 1.9); w.window(u, 5.4, 1.1, 1.9, lit=u > c)
    lathe(w.p(c, 0, 6.6), [(1.15, 0), (1.15, .08)], tr, 24, (-1, 0, 0)); lathe(w.p(c, .08, 6.6), [(1.0, 0), (1.0, .02)], glow((0.85, 0.8, 0.55), .5), 24, (-1, 0, 0))
    for i in range(12):
        a = i * math.pi / 6; w.beam(c + .8 * math.sin(a), 6.6 + .8 * math.cos(a), c + .95 * math.sin(a), 6.6 + .95 * math.cos(a), .045, IRON(), .12)
    for a, l in ((93.5, .5), (42, .8)):  # zegar stanął na 3:07, na ścianie zachodniej oś u biegnie w lewo
        a = math.radians(-a); w.beam(c, 6.6, c + l * math.sin(a), 6.6 + l * math.cos(a), .06, IRON(), .13)
    for u in (q[1] + .5, c - 1.7, c + 1.7, q[3] - .5):
        o = w.p(u, 1.0, 0); lathe(o, [(.24, 0), (.24, .2), (.17, .3), (.15, 2.9), (.24, 3.05), (.24, 3.2)], tr, 12)
    w.box(q[1], q[3], 0, 1.3, 3.2, 3.5, tr); railing(w.p(q[1], 1.2, 3.5), w.p(q[3], 1.2, 3.5)); cr(q[0] - 1.25, q[1], q[0], c - 1.1); cr(q[0] - 1.25, c + 1.1, q[0], q[3]); BLOCK.append(q)
    w.text("RATUSZ", c, 3.35, .24, flat((0.05, 0.045, 0.04), .6), 1.31); w.lantern(c + 1.5, 2.3, True, WARM, 230)
    # 8: dom z werandą od parku
    q, s, n, w, e = cottage("8", 5.8, pl(.36, .30, .20), SLATE("y"), "y", 3.0)
    limb(s, q[0], q[2], 2.95, 5.8); s.door(X(640), 1.1, 2.2, DOOR(GREEN)); dress(s, q[0], q[2], 2, (X(640),), 2.6, (6,), (3,), DOOR(GREEN)); s.lantern(X(650), 2.55, True, WARM, 230)
    dress(w, q[1], q[3], 2, (), 3.0, (1,), (), DOOR(GREEN)); limb(w, q[1], q[3], 2.95, 5.8)
    q2, s, n, w, e = cottage("8n", 2.9, planks((0.17, 0.115, 0.07), .2, "z"), WOODROOF("x"), "x", 1.2, False); n.window(X(628), .9, 1.1, 1.2); n.window(X(652), .9, 1.1, 1.2, lit=True); n.door(X(640), .9, 2.0)
    # 9: dom burmistrza
    q, s, n, w, e = cottage("9", 7.0, brick(*DARKRED), SLATE("y"), "y", 4.0); cottage("9w", 4.6, brick(*DARKRED), SLATE("y"), "y", 1.6, False)
    q, s, n, w, e = cottage("9e", 5.8, brick(*DARKRED), SLATE("x"), "x", 3.2, False)
    e.door(Y(477), 1.5, 2.6, DOOR(OXBLOOD)); dress(e, q[1], q[3], 2, (Y(477),), 2.7, (5, 9), (1,), DOOR((0.16, 0.15, 0.13)))
    for d in (-1.1, 1.1):
        o = e.p(Y(477) + d, .85, 0); lathe(o, [(.2, 0), (.15, .2), (.14, 2.8), (.22, 3.0)], tr, 12); cc(o[0], o[1], .25)
    e.box(Y(477) - 1.5, Y(477) + 1.5, 0, 1.15, 3.0, 3.3, tr); e.lantern(Y(488), 2.7, True, WARM, 260); e.cornice(q[1], q[3], 3.35, .16, tr)
    terrace("9b", 3.0, brick(*DARKRED))
    # 10: kościół
    church()
    # 11 i 13: stodoły
    red = planks((0.17, 0.055, 0.04), .24, "z")
    q, s, n, w, e = cottage("11", 3.4, red, WOODROOF("y"), "y", 2.2, False); barn(e, (q[1] + q[3]) / 2, 2.6, 2.6); e.lantern(q[1] + .6, 2.2, True, SODIUM, 160)
    q, s, n, w, e = cottage("13", 4.4, planks((0.20, 0.135, 0.08), .24, "z"), WOODROOF("x"), "x", 3.4, False); barn(s, X(630), 3.4, 3.2, True); s.window(X(603), 1.4, .8, .9); s.window(X(656), 1.4, .8, .9, boarded=True); n.window(X(608), 1.4, .8, .9); n.window(X(630), 1.4, .8, .9, boarded=True); n.window(X(652), 1.4, .8, .9); s.lantern(X(643), 2.9, True, SODIUM, 220)
    q, s, n, w, e = cottage("13s", 2.6, planks((0.18, 0.12, 0.07), .2, "z"), WOODROOF("x"), "x", 1.1, False); s.window(X(664), 1.0, .8, .9); w.door(Y(366), .9, 1.9)
    # 12: wejście do kopalni soli
    q, s, n, w, e = cottage("12", 3.8, planks((0.13, 0.095, 0.065), .24, "z"), WOODROOF("y"), "y", 2.2, False)
    barn(s, X(535), 2.4, 2.7, True); sign(s, X(535), 3.4, "KOPALNIA SOLI", 3.0, .32); s.window(X(551), 1.1, .8, 1.0, boarded=True); s.lantern(X(546), 2.6, True, SODIUM, 260, True); s.window(X(519), 1.1, .8, 1.0)
    e.window(Y(210), 1.1, .8, 1.0); e.window(Y(190), 1.1, .8, 1.0, boarded=True)
    heap((X(526), Y(233), 0), .9, .55, salt(), 3); cc(X(526), Y(233), .7); heap((X(545.5), Y(236), 0), .8, .5, salt(), 6); cc(X(546), Y(236), .6)
    # 14: góra to save room, dół to prywatna kopalnia
    q, s, n, w, e = cottage("14", 6.0, stone((0.23, 0.22, 0.205), 1.1), SLATE("x"), "x", 2.6)
    w.door(Y(416), 1.4, 2.4, DOOR(BROWN)); w.window(Y(404), 1.0, boarded=True); w.window(Y(405), 3.9, lit=(1.0, .62, .28)); w.window(Y(427), 3.9)
    chains(w, Y(416))
    t = terrace("14s", 3.0, stone((0.23, 0.22, 0.205), 1.1)); tw = Face("W", t[0]); tw.window(Y(446), 1.0, boarded=True); tw.window(Y(462), 1.0); ts = Face("S", t[1]); ts.window(X(736), 1.0); ts.window(X(755), 1.0, boarded=True); w.lantern(Y(424.5), 2.7, True, WARM, 190)
    stp = stone((0.26, 0.25, 0.23), .8, False)
    te = Face("E", t[2]); n_ = 14  # schody na górę od strony zbocza
    for i in range(n_):
        y = Y(474) + i * .30
        bx(t[2], y, 0, t[2] + 1.3, y + .31, 3.0 * (i + 1) / n_, stp)
    cr(t[2], Y(474) + .5, t[2] + 1.35, Y(436)); cr(t[2], Y(474), t[2] + 1.35, Y(436)); bx(t[2], Y(474) + n_ * .30, 0, t[2] + 1.3, q[1], 3.0, stp)
    # wejście na górze schodów: podest, drzwi pod daszkiem, a obok nich latarnia i okno pokoju
    s14 = Raised("S", q[1], 3.0); ux, oak = t[2] + .65, planks((0.15, 0.10, 0.06), .2, "z")
    s14.door(ux, 1.0, 2.05, DOOR(BROWN)); s14.box(ux - .34, ux + .34, .30, .78, .012, .03, flat((0.10, 0.045, 0.03), .9))
    for a in (-.74, .74):
        beam(s14.p(ux + a, .04, 1.95), s14.p(ux + a, .82, 2.36), .09, oak); beam(s14.p(ux + a, .06, 2.38), s14.p(ux + a, .98, 2.34), .09, oak)
    v = [s14.p(ux + a, d, z) for d, z in ((0, 2.82), (1.15, 2.36)) for a in (-.95, .95)] + [s14.p(ux + a, d, z) for d, z in ((0, 2.74), (1.15, 2.28)) for a in (-.95, .95)]
    mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], SLATE("x"), "daszek")
    s14.window(X(788.5), 1.0, .9, 1.1, lit=(1.0, .62, .28)); s14.lantern(ux + 1.12, 1.75, True, WARM, 170)
    top = Y(474) + n_ * .30
    railing((t[2] + 1.24, top, 3.0), (t[2] + 1.24, q[1] - .06, 3.0)); railing((t[2] + 1.24, Y(474) + .16, .22), (t[2] + 1.24, top, 3.0))
    BLOCK.append((t[0], t[1], t[2], t[3]))
    # 15: dom księdza
    q, s, n, w, e = cottage("15", 6.2, pl(.46, .44, .40), SLATE("y"), "y", 4.2)
    s.door(X(745), 1.2, 2.3, DOOR((0.06, 0.045, 0.04))); dress(s, q[0], q[2], 2, (X(745),), 2.6, (1, 7), (), DOOR(BROWN), skip=(7,)); limb(s, q[0], q[2], 2.95, 6.2)
    n.door(X(740), 1.0, 2.1, DOOR(BROWN)); dress(n, q[0], q[2], 2, (X(740),), 2.6, (9,), (4,), DOOR(BROWN)); dress(w, q[1], q[3], 2, (), 3.0, (), (1,), DOOR(BROWN))
    wd = planks((0.13, 0.085, 0.05), .2, "z")
    s.box(X(728), X(762), 0, 1.7, 2.85, 3.0, planks((0.20, 0.14, 0.085), .2, "x")); railing(s.p(X(728), 1.65, 3.0), s.p(X(762), 1.65, 3.0)); railing(s.p(X(728), 0, 3.0), s.p(X(728), 1.65, 3.0)); railing(s.p(X(762), 0, 3.0), s.p(X(762), 1.65, 3.0))
    for u in (X(729), X(761)):
        o = s.p(u, 1.6, 0); beam(o, (o[0], o[1], 2.9), .16, wd); cc(o[0], o[1], .16)
    s.lantern(X(753), 2.2, True, WARM, 230)
    balcony_door(s, (q[0] + q[2]) / 2); hung_rope(s, X(733), 1.65); broken_ladder(s, X(737.5), 1.65)
    # 16: duży dom za mostkiem
    q, s, n, w, e = cottage("16", 6.4, planks((0.17, 0.12, 0.075), .26, "x"), WOODROOF("y"), "y", 5.0); cottage("16w", 4.4, planks((0.17, 0.12, 0.075), .26, "x"), WOODROOF("y"), "y", 1.6, False)
    s.door(X(740), 1.3, 2.4, DOOR(OXBLOOD)); dress(s, q[0], q[2], 2, (X(740),), 2.6, (4, 8), (1,), DOOR(OXBLOOD)); limb(s, q[0], q[2], 2.95, 6.4); s.lantern(X(752), 2.6, True, WARM, 230)
    villa()


def town_hall_door(f, u, w=1.8, h=2.8):
    """Drzwi ratusza. Po scence z dzwonem (render.py --wylom) zostaje po nich dziura, przez którą widać środek (obraz z views.py), i deski."""
    before = set(bpy.data.objects)
    f.door(u, w, h, DOOR((0.08, 0.05, 0.03)))
    for o in set(bpy.data.objects) - before:
        o["ratusz"] = "cale"
    before = set(bpy.data.objects)
    import rooms  # dopiero tutaj, bo rooms.py sam potrzebuje tego pliku
    path = os.path.join(rooms.VIEWS, "ratusz_wnetrze_E.png")
    fr = stone((0.24, 0.23, 0.21), salted=False)
    f.box(u - w / 2, u + w / 2, -.05, .02, 0, h, rooms.night(path, "E") if os.path.exists(path) else flat((0.004, 0.003, 0.002), .95))
    for s in (-1, 1):
        f.box(u + s * w / 2, u + s * (w / 2 + .16), 0, .12, 0, h + .16, fr)
    f.box(u - w / 2 - .2, u + w / 2 + .2, 0, .17, h, h + .2, fr); f.box(u - w / 2 - .12, u + w / 2 + .12, 0, .32, 0, .12, fr)
    rr, wd = random.Random(23), DOOR((0.10, 0.063, 0.038))
    for s, top in ((-1, 2.3), (1, 1.15)):  # po obu stronach zostało po poszarpanej desce
        a, b = u + s * w / 2, u + s * (w / 2 - .24)
        mesh([f.p(x, o, z) for o in (.02, .07) for x, z in ((a, .12), (b, .12), (b - s * .05, top * .55), (b + s * .06, top * .62), (b + s * .02, top * .9), (a - s * .10, top), (a, top * .93))], [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], wd, "deska")
    for i in range(6):  # kilka spadło na zewnątrz
        box(f.p(u + rr.uniform(-1.5, 1.5), rr.uniform(.5, 1.5), .03 + .03 * (i % 2)), (rr.uniform(.6, 1.5), rr.uniform(.13, .19), .035), DOOR((0.10, 0.063, 0.038)), rr.uniform(0, 180))
    kit.lamp(f.p(u, .75, 1.5), WARM, 26, .3, export=False)
    for o in set(bpy.data.objects) - before:
        o["ratusz"], o.hide_render = "wylamane", True


def chains(f, u):
    """Łańcuchy z kłódką na dolnych drzwiach czternastki. Po przecięciu (render.py --lancuch) leżą na bruku obok progu, a drzwi są zwyczajne."""
    before = set(bpy.data.objects)
    steel, brass = metal((0.12, 0.12, 0.13), .55), metal((0.25, 0.17, 0.05), .7)
    for a, b in ((-.8, .8), (.8, -.8)):
        p0, p1 = f.p(u + a, .10, .5), f.p(u + b, .10, 2.1)
        for i in range(17):
            t_ = i / 16; lathe([p0[k] + (p1[k] - p0[k]) * t_ for k in range(3)], [(.055, -.02), (.055, .02)], steel, 7, (1, 0, 0))
    f.box(u - .13, u + .13, .06, .18, 1.16, 1.42, brass)
    for o in set(bpy.data.objects) - before:
        o["lancuch"] = "caly"
    before, bright = set(bpy.data.objects), metal((0.34, 0.34, 0.36), .72, .38)

    def lying(path):  # ogniwa na przemian na płask i na sztorc
        path = [Vector(q) for q in path]
        far = [0.0]
        for p0, p1 in zip(path, path[1:]):
            far.append(far[-1] + (p1 - p0).length)
        n = int(far[-1] / .112)
        for i in range(n):
            d = far[-1] * i / n
            k = next(j for j in range(len(path) - 1) if far[j + 1] >= d)
            c, way = path[k].lerp(path[k + 1], (d - far[k]) / (far[k + 1] - far[k])), (path[k + 1] - path[k]).normalized()
            side = Vector((-way.y, way.x, 0)) if i % 2 else Vector((0, 0, 1))
            sweep([c + way * .084 * math.cos(q) + side * .050 * math.sin(q) for q in (m * math.pi / 5 for m in range(10))], .028, .028, bright, way.cross(side), True)
    spot = lambda a, o, z=.05: f.p(u + a, o, z)
    lying([spot(-1.45 + .34 * math.cos(k * .62) * (1 - k * .022), .95 + .30 * math.sin(k * .62) * (1 - k * .022), .05 + .006 * k) for k in range(22)])  # zwinięty z boku
    lying([spot(-1.12, .95), spot(-.85, .70), spot(-.60, .82), spot(-.30, .62), spot(.10, .74), spot(.45, .60)])
    lying([spot(-.98, .10, 1.35), spot(-.97, .11, .9), spot(-1.0, .13, .45), spot(-1.02, .22, .06), spot(-1.12, .48), spot(-.96, .74), spot(-1.10, .98)])  # ten został na haku
    box(spot(-.62, 1.15, .0), (.30, .30, .12), brass, 24)
    q = Vector(spot(-.62, 1.15, .06))
    sweep([q + Vector((.11 * math.cos(k), .11 * math.sin(k), 0)) + Vector((-.16, .10, 0)) for k in (j * .42 + .5 for j in range(8))], .035, .035, steel)
    for o in set(bpy.data.objects) - before:
        o["lancuch"], o.hide_render = "przeciety", True


def barn(f, u, w, h, chained=False):
    wd, tr = planks((0.12, 0.085, 0.055), .2, "z"), planks((0.30, 0.26, 0.20), .3, "z")
    f.box(u - w / 2, u + w / 2, -.05, .05, 0, h, wd)
    for a, b in ((u - w / 2 - .12, u - w / 2), (u + w / 2, u + w / 2 + .12), (u - .06, u + .06)):
        f.box(a, b, 0, .11, 0, h + .12, tr)
    f.box(u - w / 2 - .12, u + w / 2 + .12, 0, .11, h, h + .14, tr)
    for s in (-1, 1):
        a, b = u + s * .1, u + s * (w / 2 - .04)
        f.beam(a, .2, b, h - .2, .12, tr, .07); f.beam(a, h - .2, b, .2, .12, tr, .07)
    if chained:
        f.beam(u - .6, 1.25, u + .6, 1.05, .07, IRON(), .13); f.box(u - .1, u + .1, .1, .22, 1.0, 1.25, metal((0.25, 0.17, 0.05), .7))


def church():
    st, tr = stone((0.26, 0.245, 0.225), 1.4), stone((0.34, 0.32, 0.30), .8, False)
    q = solid(B("10"))
    house(*q, 7.0, st, "x", 6.0, .5, WOODROOF("x"), False)
    f = Face("W", q[0]); c = (q[1] + q[3]) / 2
    for k in range(4):
        arch(f, c, 1.75 - k * .2, 2.4, .55 - k * .13, tr if k % 2 == 0 else st)
    f.box(c - 1.05, c + 1.05, -.1, .03, 0, 3.8, DOOR((0.09, 0.045, 0.025))); f.box(c - .015, c + .015, 0, .06, 0, 4, IRON())
    lathe(f.p(c, .02, 8.0), [(1.55, 0), (1.55, .16), (1.25, .16), (1.25, 0)], tr, 24, (-1, 0, 0)); lathe(f.p(c, 0, 8.0), [(1.25, 0), (1.25, .06)], glow((0.75, 0.12, 0.05), 1.3), 24, (-1, 0, 0))
    for i in range(8):
        a = i * math.pi / 8; f.beam(c - 1.3 * math.cos(a), 8.0 - 1.3 * math.sin(a), c + 1.3 * math.cos(a), 8.0 + 1.3 * math.sin(a), .08, tr, .1)
    for u in (q[1] + .4, q[3] - .4):
        f.box(u - .45, u + .45, 0, .8, 0, 5.0, st); f.box(u - .45, u + .45, 0, .45, 5, 7.0, st)
    for u in (c - 5.2, c + 5.2):
        f.window(u, 1.8, 1.0, 2.6, lit=(.6, .16, .08) if u > c else False)
    f.lantern(c - 2.2, 2.7, True, WARM, 280); f.lantern(c + 2.2, 2.7, True, WARM, 280)
    s = Face("S", q[1])
    for px in (822, 838):
        s.window(X(px), 1.8, 1.0, 2.6)
    # wieża z mapy: południowy wschód
    t = solid(rc(858, 548, 900, 588))
    bx(t[0], t[1], 0, t[2], t[3], 15.5, st)
    for sd, a, b, k in (("S", t[0], t[2], t[1]), ("W", t[1], t[3], t[0]), ("N", t[0], t[2], t[3]), ("E", t[1], t[3], t[2])):
        g = Face(sd, k); m = (a + b) / 2
        g.cornice(a, b, 9.4, .22, tr); g.cornice(a, b, 15.2, .3, tr)
        for u in (m - 1.2, m + 1.2):
            g.box(u - .5, u + .5, -.1, .04, 10.6, 13.8, flat((0.004, 0.004, 0.005)))
            for i in range(6):
                g.box(u - .5, u + .5, 0, .1, 10.9 + i * .5, 11.02 + i * .5, DOOR())
    mx, my = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2
    lathe((mx, my, 15.5), [(4.9, 0), (3.6, 1.3), (.06, 11)], SLATE("x"), 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
    rod((mx, my, 26), (mx, my, 28.4), .06, IRON()); beam((mx - .6, my, 27.6), (mx + .6, my, 27.6), .1, IRON())
    # cmentarz
    kit.R.seed(31)
    for i, (px, py) in enumerate([(a, b) for b in (604, 620, 636, 652) for a in (806, 818, 830, 860, 872)]):
        x, y = X(px) + kit.R.uniform(-.25, .25), Y(py) + kit.R.uniform(-.2, .2)
        if i % 5 == 3:
            fresh_grave(x, y, i, NAMES.get(i)); cc(x, y, .3); cr(x - .34, y - 1.95, x + .34, y - .35)
            continue
        elif i in PRIESTS:
            for lo, hi in ((.55, .8), (.7, 1.2), (-9, 9), (-9, 9)):  # losowanie idzie dalej tak, jakby stały tu zwykłe płyty
                kit.R.uniform(lo, hi)
            priests_grave(X(px), Y(py), i, *PRIESTS[i]); cr(X(px) - .30, Y(py) - .12, X(px) + .30, Y(py) + .12); cr(X(px) - .34, Y(py) - 1.85, X(px) + .34, Y(py) - .30)
            continue
        elif i == 19:
            for lo, hi in ((.55, .8), (.7, 1.2), (-9, 9), (-9, 9)):
                kit.R.uniform(lo, hi)
            star_grave(X(px), Y(py)); cr(X(px) - .42, Y(py) - .2, X(px) + .42, Y(py) + .2)
        else:
            box((x, y, -.03), (kit.R.uniform(.55, .8), .17, kit.R.uniform(.7, 1.2)), stone((0.25, 0.25, 0.24), .8, False), kit.R.uniform(-9, 9), kit.R.uniform(-9, 9)); cr(x - .42, y - .2, x + .42, y + .2)
        heap((x, y - .85, -.05), .55, .16, ground(), i, 1.5)
    dead_tree(*P2(880, 600), 6.0, 5); cc(*P2(880, 600), .35); dead_tree(*P2(800, 656), 5.4, 7); cc(*P2(800, 656), .35)
    lantern_post(X(853.5), Y(616), True, COLD, 170, rot=3.1); cc(X(853.5), Y(616), .15); lantern_post(X(838), Y(655), True, WARM, 140); cc(X(838), Y(655), .15)


NAMES = {3: "DUDEK", 8: "KRUK", 18: "SOWA"}  # czwarty krzyż nie ma nazwiska


## Trzej, których ksiądz pochował sam: znak zamiast słów i data, z drugiej strony ścieżki niż krzyże górników. Tak samo opisuje je Story.LOOK.
PRIESTS = {2: ("kielich", "11 X 1987"), 7: ("klos", "6 X 1987"), 12: ("ryba", "9 X 1987")}


POOL = (538, 914, 557, 944)
POOL_DEEP = 1.24  # nie głębiej, bo na 1.35 pod całym miasteczkiem leży tafla morza
POOL_LEVELS = (.06, -.10, -.28, -.48, -.69, -.89, -1.07, -1.19)  # tafla w kolejnych klatkach, gdy basen się opróżnia


def drain_hole(px0, py0, px1, py1):
    """Wycina z terenu prostokąt pod basenem, żeby po spuszczeniu wody było widać dno, a nie trawę."""
    import bmesh
    me = bpy.data.objects["land"].data
    bm = bmesh.new(); bm.from_mesh(me)
    a, b, c, d = px0 - .2, py0 - .2, px1 + .2, py1 + .2
    near = lambda: [f for f in bm.faces if a - 2 < f.calc_center_median().x < c + 2 and b - 2 < f.calc_center_median().y < d + 2]
    for co, no in (((a, 0, 0), (1, 0, 0)), ((c, 0, 0), (1, 0, 0)), ((0, b, 0), (0, 1, 0)), ((0, d, 0), (0, 1, 0))):
        fs = near()
        bmesh.ops.bisect_plane(bm, geom=fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}), plane_co=co, plane_no=no)
    inner = [f for f in near() if a < f.calc_center_median().x < c and b < f.calc_center_median().y < d]
    bmesh.ops.delete(bm, geom=inner, context="FACES")
    bm.to_mesh(me); bm.free()


def pool(x0, y0, x1, y1, rim):
    """Basen doktora. "basen" na obiekcie mówi, w jakim stanie go widać: woda, krata (sucho, krata leży na dnie), otwarta (krata podważona), korba (na zaworze siedzi korba)."""
    drain_hole(x0, y0, x1, y1)
    D = POOL_DEEP
    # wszystko w basenie jest matowe i brunatne: niebieskie, gładkie kafle wyglądały jak resztka wody
    rr = random.Random(31)
    pale, silt = [flat(c, .96, .7, .8) for c in ((0.190, 0.170, 0.130), (0.165, 0.145, 0.108), (0.135, 0.115, 0.082))], flat((0.070, 0.050, 0.030), .97, 1.0, .5)
    tile = flat((0.125, 0.098, 0.066), .97, .9, .6)
    for a in ((x0 - .16, y0 - .16, x0, y1 + .16), (x1, y0 - .16, x1 + .16, y1 + .16), (x0, y0 - .16, x1, y0), (x0, y1, x1, y1 + .16)):
        bx(a[0], a[1], -D, a[2], a[3], .02, tile)
    grime_ = [flat(c, .97, .8, .8) for c in ((0.105, 0.085, 0.056), (0.085, 0.064, 0.040))]
    rows = 5
    for along, lo, hi, q, side in (("x", x0, x1, y0, 1), ("x", x0, x1, y1, -1), ("y", y0, y1, x0, 1), ("y", y0, y1, x1, -1)):
        n = round((hi - lo) / .27)
        for i in range(n):
            for j in range(rows):  # im niżej, tym brudniejsze, a kilku kafli brakuje
                if j and rr.random() < .06:
                    continue
                u0, u1 = lo + i * (hi - lo) / n + .007, lo + (i + 1) * (hi - lo) / n - .007
                z1, z0 = -.01 - j * (D - .01) / rows - .006, -.01 - (j + 1) * (D - .01) / rows + .006
                m = rr.choice(grime_) if rr.random() < (.08, .15, .3, .55, .9)[j] else pale[min(2, int(rr.random() ** 1.5 * 3))]
                c, d = sorted((q, q + side * rr.uniform(.008, .013)))
                bx(*((u0, c, z0, u1, d, z1) if along == "x" else (c, u0, z0, d, u1, z1)), m)
    cx, cy, r = (x0 + x1) / 2 + .15, (y0 + y1) / 2 - .35, .62
    # dno z otworem na środku, a pod nim ciemna studnia
    for a in ((x0, y0, cx - r, y1), (cx + r, y0, x1, y1), (cx - r, y0, cx + r, cy - r), (cx - r, cy + r, cx + r, y1)):
        bx(a[0], a[1], -D - .2, a[2], a[3], -D - .010, flat((0.040, 0.030, 0.020), .97, .9, .6))
    # suche dno: osobne kafle z brudnymi fugami
    nx, ny = round((x1 - x0) / .27), round((y1 - y0) / .27)
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny
            if max(abs(a - cx), abs(b - cy)) < r + .02 or rr.random() < .05:  # kilku brakuje
                continue
            hx, hy = (x1 - x0) / nx / 2 - .007, (y1 - y0) / ny / 2 - .007
            o = bx(-hx, -hy, -.03, hx, hy, 0, pale[min(2, int(rr.random() ** 1.5 * 3))])
            o.matrix_world = Matrix.Translation((a, b, -D + rr.uniform(-.004, .003))) @ Matrix.Rotation(rr.uniform(-.012, .012), 4, "X") @ Matrix.Rotation(rr.uniform(-.012, .012), 4, "Y")
    st = stone((0.24, 0.23, 0.20), .7, False)
    for a in ((-r, -r, r, -r + .10), (-r, r - .10, r, r), (-r, -r + .10, -r + .10, r - .10), (r - .10, -r + .10, r, r - .10)):
        bx(cx + a[0], cy + a[1], -D - .9, cx + a[2], cy + a[3], -D + .03, st)
    bx(cx - r, cy - r, -1.345, cx + r, cy + r, -1.335, flat((0.002, 0.002, 0.003), .95))
    for i in range(16):  # zaschnięty muł pod ścianami i w smugach, którymi woda spłynęła do otworu
        a, b = ((x0 + .10, rr.uniform(y0, y1)), (x1 - .10, rr.uniform(y0, y1)), (rr.uniform(x0, x1), y0 + .10), (rr.uniform(x0, x1), y1 - .10))[i % 4]
        heap((min(max(a, x0 + .2), x1 - .2), min(max(b, y0 + .2), y1 - .2), -D), rr.uniform(.14, .26), .03, silt, 60 + i, .35)
    rr = random.Random(12)
    for i in range(30):  # muł i liście na dnie
        a, b = rr.uniform(x0 + .15, x1 - .15), rr.uniform(y0 + .15, y1 - .15)
        if max(abs(a - cx), abs(b - cy)) > r + .14:
            heap((a, b, -D), rr.uniform(.06, .22), .025, silt if i % 3 else flat((0.095, 0.055, 0.018), .9, .6, .6), i, .5)
    ir = metal((0.085, 0.060, 0.042), .8, .45)
    for x in (-.17, .17):  # drabinka przy zachodnim brzegu
        rod((x0 + .10, y0 + 1.0 + x, -D), (x0 + .10, y0 + 1.0 + x, .62), .018, ir); rod((x0 + .10, y0 + 1.0 + x, .62), (x0 - .20, y0 + 1.0 + x, .50), .018, ir); rod((x0 - .20, y0 + 1.0 + x, .50), (x0 - .20, y0 + 1.0 + x, .22), .018, ir)
    for k in range(4):
        rod((x0 + .10, y0 + .83, -.25 - .32 * k), (x0 + .10, y0 + 1.17, -.25 - .32 * k), .015, ir)

    def state(names, make, *a):
        before = set(bpy.data.objects)
        make(*a)
        for o in set(bpy.data.objects) - before:
            o["basen"], o.hide_render = names, "woda" not in names.split()
    state("woda", lambda: bx(x0, y0, -.2, x1, y1, .06, water()))
    def sheet():
        o = bx(x0 + .002, y0 + .002, -.03, x1 - .002, y1 - .002, 0, water()); o.name = "tafla"
    state("ubywa", sheet)

    def moonlight():  # w suchym basenie dno leżałoby w zupełnym cieniu i nie byłoby widać kraty
        for q, k in (((cx - .2, cy + .1, -.10), 15), ((x0 + .6, y1 - .8, -.35), 5), ((x1 - .6, y0 + .8, -.35), 5)):
            lamp(q, (0.80, 0.80, 0.78), k * .8, .35, export=False).visible_glossy = False
    state("krata otwarta ubywa", moonlight)

    def grate(M):
        ir = metal((0.20, 0.105, 0.050), .55, .6)  # rdza, żeby odcinała się od kafli
        parts = [bx(-r + .02, k * .17 - .02, 0, r - .02, k * .17 + .02, .035, ir) for k in range(-3, 4)] + [bx(k * .17 - .02, -r + .02, -.012, k * .17 + .02, r - .02, .022, ir) for k in range(-3, 4)]
        for q in ((-r, -r, r, -r + .06), (-r, r - .06, r, r), (-r, -r, -r + .06, r), (r - .06, -r, r, r)):
            parts.append(bx(q[0], q[1], -.02, q[2], q[3], .045, ir))
        for o in parts:
            o.matrix_world = M @ o.matrix_world
    state("krata", grate, Matrix.Translation((cx, cy, -D + .04)))
    state("otwarta", grate, Matrix.Translation((cx + .50, cy + .98, -D + .33)) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Rotation(math.radians(-28), 4, "X"))
    # zawór na zachodnim brzegu: rura z kołnierzem i czworokątny trzpień bez pokrętła
    vx, vy = x0 - .24, Y(921)
    def valve():
        lathe((vx, vy, .22), [(.16, 0), (.16, .03), (.07, .04), (.07, .52), (.12, .54), (.12, .60), (.05, .62), (.05, .70)], ir, 18)
        for i in range(6):
            a = i * math.pi / 3
            lathe((vx + .125 * math.cos(a), vy + .125 * math.sin(a), .25), [(.018, 0), (.018, .02)], ir, 6)
        bx(vx - .022, vy - .022, .90, vx + .022, vy + .022, 1.04, metal((0.24, 0.225, 0.19), .5, .35))
        rod((vx, vy, .42), (vx + .20, vy, .42), .055, ir); rod((vx + .20, vy, .42), (vx + .20, vy, -.4), .055, ir)
    changed(valve)
    def crank():
        st_ = metal((0.20, 0.15, 0.10), .7, .4)
        lathe((vx, vy, .97), [(.05, 0), (.05, .07)], st_, 12); beam((vx, vy, 1.01), (vx - .30, vy + .10, 1.01), .045, st_, .025); rod((vx - .28, vy + .093, 1.01), (vx - .28, vy + .093, 1.17), .018, timber((0.17, 0.10, 0.055), "z"), 10)
    state("krata otwarta ubywa", crank)
    # krew od drzwi do ogrodu aż na brzeg basenu
    from houses import blood, smear
    def trail():
        gx, gy = X(567), Y(935)
        blood(gx - .55, gy + .05, .34, 61, .012); smear((gx - .5, gy), (x1 + .75, gy + .35), .42, 62); smear((x1 + .75, gy + .35), (x1 + .72, gy + 1.5), .40, 63); smear((x1 + .72, gy + 1.5), (x1 + .10, gy + 1.7), .44, 64)
        before = set(bpy.data.objects)
        blood(x1 + .20, gy + 1.7, .20, 65, 0); smear((x1 + .24, gy + .3), (x1 + .20, gy + 1.7), .30, 66); smear((x1 + .22, gy + 1.75), (x1 + .01, gy + 1.85), .34, 67)
        for o in set(bpy.data.objects) - before:
            o.location.z += .226
    if not kit.DAY:
        changed(trail)


def changed(make, *a):
    """Rzeczy dodane później, gdy reszta obrazów była już gotowa: render.py --zmiana szuka ujęć, w których je widać."""
    before = set(bpy.data.objects)
    make(*a)
    for o in set(bpy.data.objects) - before:
        o["zmiana"] = True


@kit.material
def weathered(g, c, low=.45):
    """Deska, która stała lata na deszczu, zanim trafiła na grób: szara, spękana, każda inna, z zaciekami od gwoździ, mchem i błotem od dołu."""
    one, pos = g.n("NewGeometry").outputs["Random Per Island"], g.pos()
    grain = g.noise(g.scaled(pos, (30.0, 30.0, 1.5)), 1.6, 7.0, .74)
    k = g.math("ADD", g.math("MULTIPLY", one, .45), g.math("MULTIPLY", grain, .75))
    col = g.mix(g.step(k, .25, 1.0), tuple(v * .30 for v in c), tuple(v * 1.25 for v in c))
    crack = g.step(g.noise(g.scaled(pos, (42.0, 42.0, .9)), 1.0, 3.0, .6), .60, .65)
    col = g.mix(g.math("MULTIPLY", crack, .9), col, (0.009, 0.007, 0.006))
    blot = g.noise(pos, 5.0, 6.0, .7)
    col = g.mix(g.step(blot, .52, .72, 0.0, .65), col, (0.030, 0.026, 0.021))
    h = g.math("ADD", g.height(), g.math("MULTIPLY", g.math("SUBTRACT", blot, .5), 1.1))
    col = g.mix(g.step(h, low + .42, low, 0.0, .85), col, (0.026, 0.034, 0.014))  # mech
    col = g.mix(g.step(h, low + .08, low - .15, 0.0, .95), col, (0.034, 0.023, 0.015))  # błoto
    g.out(col, .93, g.bump(g.math("SUBTRACT", grain, crack), .9, .012))


@kit.material
def burnt(g, seed=0.0):
    """Znak wypalony w desce i starty przez pogodę: miejscami już go nie widać."""
    pos = g.pos()
    fine, wide = g.noise(g.scaled(pos, (60.0, 60.0, 9.0)), 1.0, 5.0, .7), g.noise(pos, 13.0, 4.0, .6)
    k = g.math("ADD", g.math("MULTIPLY", fine, .55), g.math("MULTIPLY", wide, .55))
    char = g.n("BsdfPrincipled", {"Base Color": g.mix(wide, (0.007, 0.006, 0.005), (0.022, 0.014, 0.009)), "Roughness": .95})
    both = g.n("MixShader", {0: g.step(k, .36, .47, .10, .97), 1: g.n("BsdfTransparent").outputs[0], 2: char.outputs[0]})
    g.t.links.new(both.outputs[0], g.n("OutputMaterial").inputs[0])


def priests_grave(x, y, seed, kind, date):
    """Stare deski zbite pod daszkiem z blachy, a na nich wypalony znak i data. Kopiec jest niższy i starszy o kilka dni niż te przy krzyżach."""
    import signs

    def make():
        rr = random.Random(seed * 7)
        wood, char, rust = weathered((0.150, 0.132, 0.108)), burnt(), metal((0.030, 0.020, 0.015), .20, .90)
        before = set(bpy.data.objects)
        for a in (-.27, .27):
            beam((x + a, y + .040, -.1), (x + a, y + .040, 1.16), .075, weathered((0.120, 0.104, 0.084)), .06)
        u = -.33
        for w in rr.choice(((.20, .25, .21), (.24, .19, .23), (.17, .27, .22))):  # trzy deski, każda ucięta gdzie indziej
            lo, hi, t = .40 + rr.uniform(-.09, .05), 1.17 + rr.uniform(-.02, .02), rr.uniform(-.006, .006)
            v = []
            for d in (-.0275 + t, .0075 + t):
                v += [(x + u + .004, y + d, lo + rr.uniform(-.03, .03)), (x + u + w * .55, y + d, lo + rr.uniform(-.05, .02)), (x + u + w - .004, y + d, lo + rr.uniform(-.03, .03)), (x + u + w - .004, y + d, hi), (x + u + .004, y + d, hi)]
            mesh(v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5) for k in range(5)], wood, "deska")
            for z in (.53, 1.12):
                lathe((x + u + w / 2 + rr.uniform(-.03, .03), y - .030, z), [(.011, 0), (.009, .006), (.002, .008)], rust, 7, (0, -1, 0))
            u += w
        for s_ in (-1, 1):  # daszek z zardzewiałej blachy
            mesh([(x + s_ * .43, y - .11, 1.11), (x + s_ * .43, y + .11, 1.11), (x, y + .11, 1.32), (x, y - .11, 1.32), (x + s_ * .43, y - .11, 1.125), (x + s_ * .43, y + .11, 1.125), (x, y + .11, 1.335), (x, y - .11, 1.335)], kit.BOX_F, rust, "daszek")
        mesh([(x - .33, y - .02, 1.15), (x + .33, y - .02, 1.15), (x, y - .02, 1.315)], [(0, 1, 2)], wood, "szczyt")
        f = Face("S", y - .0275)
        signs.emblem(f, x, .905, .34, kind, char, None, .008)
        pen = x - .066 * (len(date) - 1) / 2
        for ch in date:  # litery wypalane po jednej, więc żadna nie stoi równo
            if ch != " ":
                ob = kit.text(ch, f.p(pen, .009, .625 + rr.uniform(-.007, .007)), .112 * rr.uniform(.92, 1.06), char, "S", False, .0015)
                ob.rotation_euler[1] = math.radians(rr.uniform(-7, 7))
            pen += .066
        bpy.context.view_layer.update()
        lean = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rr.choice((-1, 1)) * rr.uniform(2.0, 4.5)), 4, "Y") @ Matrix.Rotation(math.radians(rr.uniform(-3, 2)), 4, "X") @ Matrix.Translation((-x, -y, 0))
        for o in set(bpy.data.objects) - before:
            o.matrix_world = lean @ o.matrix_world
        for k in range(16):  # trawa i chwast przy słupkach
            a = rr.choice((-.27, .27)) + rr.uniform(-.09, .09)
            rod((x + a, y + rr.uniform(-.06, .02), 0), (x + a + rr.uniform(-.06, .06), y - rr.uniform(.0, .10), rr.uniform(.10, .24)), .004, flat((0.045, 0.055, 0.022), .9), 4)
        n, m = 13, 9
        soil = flat((0.056, 0.036, 0.022), .97, 1.0, .7)
        v = [(x + (j / (m - 1) - .5) * .80 * (1 - .22 * abs(2 * i / (n - 1) - 1) ** 3) + rr.uniform(-.02, .02), y - .26 - 1.55 * i / (n - 1) + rr.uniform(-.03, .03),
              -.04 + (.26 * math.sin(math.pi * j / (m - 1)) ** .7 * math.sin(math.pi * (.06 + .88 * i / (n - 1))) ** .5 + rr.uniform(-.018, .028)) * (0 < j < m - 1 and 0 < i < n - 1)) for i in range(n) for j in range(m)]
        mesh(v, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)], soil, "kopiec", True)
        for k in range(26):
            a, d = rr.uniform(0, 6.28), rr.uniform(.6, 1.1)
            r_ = rr.uniform(.02, .06)
            heap((x + .44 * d * math.cos(a), y - 1.05 + .9 * d * math.sin(a), rr.uniform(-.01, .02)), r_, r_ * 1.1, soil, k)
        lathe((x + .24, y - .36, .05), [(.045, 0), (.05, .10), (.04, .12)], flat((0.30, 0.05, 0.03), .3), 12)  # wypalony znicz
    changed(make)


def star_grave(x, y):
    """Stary kamień pod murem z wykutą gwiazdą i zatartym nazwiskiem."""
    import signs

    def make():
        st = flat((0.235, 0.235, 0.220), .93, .8, .8)
        box((x, y, -.03), (.70, .17, 1.02), st)
        lathe((x, y + .084, .97), [(0, 0), (.35, 0), (.35, .168), (0, .168)], st, 26, (0, -1, 0))
        f = Face("S", y - .085)
        signs.emblem(f, x, .94, .34, "gwiazda", flat((0.050, 0.050, 0.046), .95), None, .004)
        kit.text("1962", f.p(x, .006, .50), .12, flat((0.055, 0.055, 0.050), .95), "S", True, .003)
        for z, w in ((.70, .42), (.64, .30)):  # tu było nazwisko
            f.box(x - w / 2, x + w / 2, -.006, .012 - .010, z, z + .035, flat((0.17, 0.17, 0.16), .95, .8, .8))
    changed(make)


def balcony_door(s, u):
    """Oszklone drzwi balkonowe na piętrze domu księdza, za nimi pali się lampa. Jedno skrzydło jest uchylone, a przez poręcz wisi sutanna."""
    def make():
        z, w, h = 3.02, 1.15, 2.05
        fr, hot = DOOR((0.16, 0.12, 0.085)), glow((1.0, 0.5, 0.16), 1.3)
        s.box(u - w / 2, u + w / 2, -.05, .012, z, z + h, hot)
        for a, b, c, d in ((-w / 2 - .12, -w / 2, 0, h + .12), (w / 2, w / 2 + .12, 0, h + .12), (-w / 2, w / 2, h, h + .12), (-w / 2, w / 2, 0, .42)):
            s.box(u + a, u + b, -.02, .09, z + c, z + d, fr)
        for a in (-w / 2, -.055, .0, w / 2 - .055):
            s.box(u + a, u + a + .055, 0, .06, z, z + h, fr)
        for k in (.42, .98, 1.52):
            s.box(u - w / 2, u + w / 2, 0, .05, z + k - .02, z + k + .02, fr)
        import rooms
        rooms.curtain(Face("S", s.c - 1.60), X(752), X(756.5), 2.95, 4.04, rooms.cloth((0.014, 0.013, 0.015)), 4, .10)
    changed(make)


def broken_ladder(s, u, o):
    """Ułamana drabina: góra została na poręczy balkonu, a dół leży na bruku. Po tym widać, że ktoś tędy wchodził."""
    def make():
        rr, wd = random.Random(6), planks((0.26, 0.185, 0.110), .2, "z")
        for a, z, snap in ((-.21, 1.78, .16), (.21, 2.12, -.10)):
            beam(s.p(u + a + .10, o + .42, z), s.p(u + a, o + .06, 4.10), .055, wd, .075)
            for k in range(4):  # drzazgi na złamaniu
                beam(s.p(u + a + .10 + rr.uniform(-.02, .02), o + .42, z + .05), s.p(u + a + .10 + rr.uniform(-.03, .03), o + .44 + rr.uniform(-.03, .03), z - rr.uniform(.05, .20)), .014, wd)
        for z in (2.36, 2.74, 3.12, 3.50, 3.88):
            t = (4.10 - z) / 2.32
            c, d = u + .10 * t, o + .06 + .36 * t
            if z == 2.36:  # ostatni szczebel wisi na jednym gwoździu
                beam(s.p(c - .20, d, z), s.p(c + .02, d + .05, z - .30), .040, wd)
            else:
                beam(s.p(c - .25, d + .03, z), s.p(c + .25, d + .03, z), .040, wd, .05)
        for a in (0, .40):
            beam(s.p(u - 1.75, o - .95 + a, .06), s.p(u - a * .5, o - .63 + a, .07), .055, wd, .075)
        for k in range(4):
            c = u - 1.50 + .36 * k
            beam(s.p(c, o - .97 + .065 * k, .11), s.p(c - .02, o - .43 + .065 * k, .11), .040, wd, .05)
        beam(s.p(u + .30, o - .75, .04), s.p(u + .62, o - .42, .04), .040, wd, .05); beam(s.p(u - .35, o + .10, .04), s.p(u + .10, o + .22, .04), .03, wd)
    changed(make)


def hung_rope(s, u, o):
    """Lina z hakiem zaczepionym o poręcz balkonu: tylko w scence, render.py --lina."""
    before = set(bpy.data.objects)
    hemp = flat((0.40, 0.31, 0.18), .95, .8, .5)
    top = 4.02
    kit.rope(s.p(u, o + .07, top - .05), s.p(u + .10, o + .16, .25), .022, hemp, .0, 14)
    sweep([s.p(u + .10, o + .16, .26), s.p(u + .16, o + .20, .05), s.p(u + .34, o + .10, .03), s.p(u + .40, o - .12, .03), s.p(u + .24, o - .20, .03), s.p(u + .14, o - .02, .035)], .04, .04, hemp)
    st = metal((0.17, 0.165, 0.16), .72, .34)
    line = [s.p(u, o + .07, top - .10), s.p(u, o + .06, top + .06), s.p(u, o, top + .11), s.p(u, o - .10, top + .05), s.p(u, o - .12, top - .10), s.p(u, o - .05, top - .15)]
    for a, b in zip(line, line[1:]):
        rod(a, b, .016, st, 8)
    for k in range(4):
        lathe(s.p(u, o + .07, top - .20 + .035 * k), [(.026, 0), (.032, .016), (.026, .032)], hemp, 10)
    for ob in set(bpy.data.objects) - before:
        ob["lina"], ob.hide_render = True, True


def fresh_grave(x, y, seed, name):
    """Świeży grób: krzyż z jasnych desek i ciemna, niedawno usypana ziemia. Te z nazwiskiem mają jeszcze tabliczkę i palący się znicz."""
    rr = random.Random(seed)
    wd, soil = timber((0.30, 0.205, 0.115), "z"), flat((0.050, 0.030, 0.018), .97, 1.0, .7)
    lean = rr.uniform(-.05, .05)
    beam((x, y, -.1), (x + lean, y, 1.55), .13, wd, .07); beam((x - .42, y - .05, 1.12), (x + .42, y - .05, 1.08), .13, timber((0.27, 0.18, 0.10), "x"), .05)
    n, m = 15, 9  # podłużny kopiec z grudami
    v = [(x + (j / (m - 1) - .5) * .86 * (1 - .22 * abs(2 * i / (n - 1) - 1) ** 3) + rr.uniform(-.02, .02), y - .30 - 1.70 * i / (n - 1) + rr.uniform(-.03, .03),
          -.04 + (.34 * math.sin(math.pi * j / (m - 1)) ** .7 * math.sin(math.pi * (.06 + .88 * i / (n - 1))) ** .5 + rr.uniform(-.018, .030)) * (0 < j < m - 1 and 0 < i < n - 1)) for i in range(n) for j in range(m)]
    mesh(v, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)], soil, "kopiec", True)
    for k in range(46):
        a, d = rr.uniform(0, 6.28), rr.uniform(.6, 1.15)
        r_ = rr.uniform(.025, .075)
        heap((x + .48 * d * math.cos(a), y - 1.15 + 1.0 * d * math.sin(a), rr.uniform(-.01, .02)), r_, r_ * 1.1, soil, k)
    if not name:
        return
    board = f"tabliczka_{seed}"
    box((x + lean * .6, y - .115, .80), (.52, .025, .20), flat((0.44, 0.38, 0.27), .85, .2, .4), 0, 0, rr.uniform(-4, 4)).name = board
    kit.text(name, (x + lean * .6, y - .132, .90), .125, flat((0.02, 0.015, 0.012), .8), "S", True, .003)
    cx, cy = x + .30, y - .52  # znicz w czerwonym szkle
    lathe((cx, cy, .10), [(.055, 0), (.065, .02), (.065, .15), (.05, .17)], glow((1.0, 0.12, 0.03), 3.2), 12).visible_shadow = False
    lathe((cx, cy, .27), [(.065, 0), (.05, .03), (.012, .06), (.0, .08)], metal((0.30, 0.22, 0.08), .7, .4), 12)
    if not kit.DAY:
        lamp((cx, cy - .05, .42), (1.0, 0.30, 0.10), 17, .06, export=False)
    if name == "KRUK":  # zamiast ciała leży tu tylko kask
        lathe((x - .05, y - 1.05, .26), [(.165, 0), (.15, .02), (.135, .08), (.09, .13), (.0, .15)], metal((0.16, 0.13, 0.05), .62, .45), 20); lathe((x - .05, y - 1.20, .34), [(.035, 0), (.035, .03)], metal((0.34, 0.25, 0.10), .7, .3), 10, (0, -1, .3))
    if name == "DUDEK":  # łopata wciąż tkwi w ziemi
        beam((x - .30, y - 1.75, .05), (x - .42, y - 1.95, 1.20), .035, timber((0.20, 0.13, 0.075), "z")); beam((x - .27, y - 1.70, -.05), (x - .315, y - 1.775, .24), .19, IRON(), .015)


def announcement(f, u, z):
    """Urzędowe ogłoszenie przybite obok drzwi chaty rybackiej: nagłówek, drukowane wiersze i pieczęć."""
    tilt = math.radians(2.5)
    at = lambda a, b, o=0.0: f.p(u + a * math.cos(tilt) - b * math.sin(tilt), .022 + o, z + a * math.sin(tilt) + b * math.cos(tilt))
    paper, ink = flat((0.60, 0.56, 0.44), .85, .1, .3), flat((0.035, 0.030, 0.028), .8)
    mesh([at(-.18, -.25, .012), at(.18, -.25), at(.18, .25), at(-.18, .25), at(-.18, -.25, .020), at(.18, -.25, .006), at(.18, .25, .006), at(-.18, .25, .006)], kit.BOX_F, paper, "ogloszenie")
    beam(at(-.13, .185, .012), at(.13, .185, .012), .040, ink, .004)
    for i, k in enumerate((.94, 1, .72, .98, 1, .9, .55)):
        beam(at(-.135, .115 - i * .040, .013), at(-.135 + .27 * k, .115 - i * .040, .013), .011, ink, .003)
    lathe(at(.085, -.185, .012), [(.036, 0), (.034, .004), (.001, .005)], flat((0.16, 0.02, 0.018), .6), 12, {"W": (-1, 0, 0), "S": (0, -1, 0)}[f.side])
    for a in (-.155, .155):
        lathe(at(a, .225, .008), [(.012, 0), (.010, .010), (.002, .013)], IRON(), 7, {"W": (-1, 0, 0), "S": (0, -1, 0)}[f.side])


def warning(x, y, r):
    """Zakrwawiona kartka przybita do kolumny przed willą, a pod nią to, co po kimś zostało."""
    rr, z = random.Random(12), 1.52
    red, dry = flat((0.085, 0.006, 0.005), .20, .1, .5), flat((0.045, 0.006, 0.005), .45, .1, .5)
    page, tilt = Vector((x, y - r - .022, z)), math.radians(-7)
    turn = Matrix.Rotation(tilt, 4, "Y")
    at = lambda u, v, o=0: tuple(page + turn @ Vector((u, -o, v)))
    mesh([at(-.19, -.25), at(.19, -.25), at(.19, .25), at(-.19, .25), at(-.19, -.25, .006), at(.17, -.235, .030), at(.19, .25, .006), at(-.19, .25, .006)], kit.BOX_F, flat((0.62, 0.57, 0.44), .85, .1, .3), "kartka")
    ink = flat((0.05, 0.012, 0.010), .8)
    for i in range(6):  # pismo
        a, b, v = -.145, .145 - .06 * rr.random(), .15 - i * .062
        beam(at(a, v, .016), at(b, v + .006 * math.sin(i), .016 + .02 * max(0, -v)), .016, ink, .003)

    def blot(place, size, seed, mat):
        q = random.Random(seed); ph = q.uniform(0, 6)
        ring = [place(size * (1 + .3 * math.sin(3 * t + ph) + .16 * math.sin(7 * t)) * math.cos(t), size * (1 + .3 * math.sin(3 * t + ph)) * math.sin(t)) for t in (2 * math.pi * k / 22 for k in range(22))]
        mesh([place(0, 0)] + ring, [(0, k + 1, (k + 1) % 22 + 1) for k in range(22)], mat, "krew")
    for u, v, s_, k in ((-.13, -.17, .075, 1), (.12, .16, .055, 2), (.05, -.10, .030, 3), (.15, -.12, .022, 4)):
        blot(lambda a, b, u=u, v=v: at(u + a, v + b, .034 if v < 0 else .014), s_, k, red)
    lathe(at(0, .21, .01), [(.018, 0), (.014, .016), (.004, .02)], IRON(), 8, (0, -1, 0))
    ring = lambda g, zz, o=.006: (x + (r + o) * math.sin(g), y - (r + o) * math.cos(g), zz)
    for g, top, low, w in ((-.55, 1.50, .55, .030), (-.28, 1.28, .20, .045), (.02, 1.27, .34, .034), (.24, 1.30, .72, .026), (.62, 1.62, 1.02, .022)):  # zacieki po kolumnie
        n = 7
        v = [ring(g + s_ * w / r * (1 - .55 * k / n), top + (low - top) * k / n, .008 + .012 * (k > n - 2)) for k in range(n + 1) for s_ in (-1, 1)]
        mesh(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], dry, "zaciek")
    ground = lambda cx, cy: lambda a, b: (cx + a, cy + b * .8, .036)
    blot(ground(x + .05, y - .62), .46, 8, red)
    for i in range(16):  # krople prowadzą do drzwi
        t = i / 15
        blot(ground(x + .3 + 1.9 * t + rr.uniform(-.12, .12), y - .5 + 1.9 * t * t + rr.uniform(-.10, .10)), rr.uniform(.025, .075), 20 + i, dry if i % 3 else red)


def behind_villa(d, y0, west, back, east, north):
    """Skrzydło z salą balową, szklana galeria i oranżeria od ogrodu. Okna wypadają tam, gdzie w środku (villa.py i villa_rooms.py), d i y0 to próg drzwi."""
    _, e_s, e_n, _, e_e = east
    _, _, n_n, n_w, n_e = north
    for u in (20.3, 24.4, 28.5, 32.7, 36.8, 40.9):
        e_s.window(d + u, .8, 1.5, 4.9)
    for u in (7.2, 10.35, 13.5):
        e_e.window(y0 + u, .8, 1.5, 4.9)
    for s in (-1, 1):         # brama powozowni
        e_n.box(d + 26.6 + s * .02, d + 26.6 + s * 1.75, 0, .09, .02, 3.1, planks((0.125, 0.082, 0.050), .24, "z", .8))
    for u in (34.0, 40.3):
        e_n.window(d + u, 1.5, 1.1, 1.3, boarded=True)
    for u in (.6, 10.7, 21.5):
        west.window(y0 + u, 1.4, 1.2, 2.1); west.window(y0 + u, 5.0, 1.2, 2.1)
    for u in (10.6, 13.9):
        back.window(d + u, 1.15, 1.2, 1.5)
    ir, sill = metal((0.050, 0.060, 0.054), .6, .5), stone((0.30, 0.28, 0.25), 1.1, False)
    for f, a, b, h in ((back, d - 19.6, d - 13.9, 3.4), (back, d - 1.1, d + 8.0, 3.4), (n_n, d - 13.7, d - 1.3, 3.9), (n_w, y0 + 25.9, y0 + 33.7, 3.9), (n_e, y0 + 25.9, y0 + 33.7, 3.9)):
        f.box(a, b, 0, .10, 0, .55, sill); f.box(a, b, 0, .02, .55, h, kit.glass()); f.box(a, b, 0, .10, h - .1, h, ir)
        k = round((b - a) / 1.03)
        for i in range(k + 1):
            u = a + (b - a) * i / k
            f.box(u - .03, u + .03, 0, .07, .55, h, ir)
        for z in (1.5, 2.5):
            f.box(a, b, 0, .05, z - .02, z + .02, ir)
    wd = timber((0.14, 0.11, 0.08), "z")       # huśtawka
    for s in (-1, 1):
        for k in (-1, 1):
            beam((d + 3.5 + s * 1.15, y0 + 32.5, 2.55), (d + 3.5 + s * 1.35, y0 + 32.5 + k * .95, 0), .10, wd)
        rod((d + 3.5 + s * .25, y0 + 32.5, .6), (d + 3.5 + s * .25, y0 + 32.5, 2.6), .012, ir)
    beam((d + 2.15, y0 + 32.5, 2.60), (d + 4.85, y0 + 32.5, 2.60), .11, timber((0.14, 0.11, 0.08), "x")); box((d + 3.5, y0 + 32.5, .58), (.6, .22, .03), wd)


def villa():
    """Wielka willa na wschodzie. Fasada od południa, reszta tylko jako bryła."""
    w, r = plaster((0.36, 0.33, 0.28), wear=.68), lambda a: tiles((0.105, 0.062, 0.042), a)
    q, s, n, wf, e = cottage("17", 8.6, w, r("x"), "x", 6.0); east = cottage("17e", 8.0, w, r("x"), "x", 5.0); north = cottage("17n", 9.5, w, r("y"), "y", 5.0)
    tr = stone((0.34, 0.32, 0.29), 1.1, False)
    d = X(1107)
    for a, b, h in ((q[0] - .1, q[0] + 9, 10.2), (q[2] - 8, q[2] + 1, 10.2)):  # ryzality z własnymi szczytami
        house(a, q[1] - 1.6, b, q[1] + 8, h, w, "y", 5.2, .5, r("y"), False); cr(a, q[1] - 1.6, b, q[1]); BLOCK.append((a, q[1] - 1.6, b, q[1]))
        f = Face("S", q[1] - 1.6); m = (a + b) / 2
        for z, ln in ((1.4, False), (4.8, a > d), (8.0, False)):
            for u in ((m - 2.2, m + 2.2) if z < 8 else (m,)):
                f.window(u, z, 1.3, 2.1, lit=(1.0, .35, .08) if ln and u > m else False)
        f.cornice(a, b, 4.1, .2, tr); f.cornice(a, b, 7.6, .2, tr)
    for u in (d - 9, d - 6, d - 3.4, d + 3.4, d + 6, d + 9):
        s.window(u, 1.4, 1.2, 2.1, boarded=u == d - 6); s.window(u, 5.0, 1.2, 2.1)
    changed(behind_villa, d, q[1], wf, n, east, north)
    s.door(d, 1.9, 3.0, DOOR((0.07, 0.035, 0.025))); s.window(d, 5.0, 1.6, 2.4); s.cornice(q[0], q[2], 4.1, .2, tr)
    for u in (d - 2.2, d + 2.2):
        for o in (.3, 2.0):
            p = s.p(u, o, 0); lathe(p, [(.32, 0), (.32, .25), (.22, .35), (.2, 3.6), (.32, 3.8), (.32, 4.0)], tr, 12); cc(p[0], p[1], .35)
    s.box(d - 2.8, d + 2.8, 0, 2.5, 4.0, 4.35, tr); railing(s.p(d - 2.7, 2.4, 4.35), s.p(d + 2.7, 2.4, 4.35), 1.0); s.box(d - 2.8, d + 2.8, 0, 2.7, -.05, .03, tr)
    s.lantern(d - 1.5, 2.8, True, SODIUM, 260); s.lantern(d + 1.5, 2.8, True, SODIUM, 260, True)
    if not kit.DAY:  # kartkę ktoś przybije dopiero w nocy
        warning(*s.p(d - 2.2, 2.0, 0)[:2], .205)
    for px in (1091, 1125):  # brama na podjazd
        x, y = P2(px, 378)
        box((x, y, 0), (.7, .7, 2.6), tr); lathe((x, y, 2.6), [(.5, 0), (.5, .12), (.3, .2), (.32, .5), (.02, .75)], tr, 12, smooth=False); cr(x - .35, y - .35, x + .35, y + .35)
        fence((x, y, 0), (X(1050 if px < 1100 else 1166), y, 0), 2.1)
    dead_tree(*P2(1070, 392), 8, 21); dead_tree(*P2(1159, 405), 7.5, 22)


# ------------------------------------------------------- pola, mostek i woda ---
def fields():
    kit.R.seed(7)
    st, soil = stone((0.24, 0.23, 0.21), 1.0, False), flat((0.05, 0.034, 0.022), .95, .9)
    for px0, px1 in ((582, 634), (653, 700)):
        q = rc(px0, 216, px1, 264); cr(*q)
        bx(q[0], q[1], -.3, q[2], q[3], .05, soil)
        for r in range(6):
            y = q[1] + .5 + r * 1.25
            x = q[0] + .3
            while x < q[2] - .2:
                if kit.R.random() < .9:
                    tuft(x, y + kit.R.uniform(-.15, .15), .03, kit.R.uniform(.7, 1.25), "wheat", kit.R.randrange(99))
                x += .30
    x, y = P2(608, 240)  # strach na wróble
    wd = planks((0.12, 0.08, 0.05), .2, "z")
    beam((x, y, 0), (x, y, 2.3), .08, wd); beam((x - .8, y, 1.6), (x + .8, y, 1.6), .06, wd); lathe((x, y, .95), [(.18, 0), (.26, .35), (.24, .72), (.1, .8)], flat((0.16, 0.12, 0.08), .95, .8), 10); lathe((x, y, 1.8), [(.05, 0), (.16, .1), (.17, .28), (.05, .4)], flat((0.34, 0.27, 0.16), .95), 10)
    lathe((x, y, 2.08), [(.32, 0), (.16, .04), (.14, .22), (.02, .24)], flat((0.06, 0.045, 0.03), .95), 10)
    # strumień i mostek do szesnastki
    bx(X(702), Y(252), -.3, X(815), Y(229), -.02, water())
    br = planks((0.20, 0.14, 0.085), .22, "y")
    bx(X(729), Y(260), -.1, X(751), Y(218), .0, br)
    for px in (729.5, 750.5):
        railing((X(px), Y(262), 0), (X(px), Y(214), 0), 1.0)
        for py in (262, 214):
            a, b = P2(px, py); box((a, b, 0), (.5, .5, 1.3), st); cr(a - .25, b - .25, a + .25, b + .25)
        cr(X(px) - .12, Y(262), X(px) + .12, Y(214))
    # zagroda nad stawem na zachodzie
    bx(X(500), Y(312), -.3, X(550), Y(272), -.02, water())
    for i in range(3):
        bx(X(502 + i * 17), Y(308), -.1, X(512 + i * 17), Y(276), .08, br)
    heap((X(604), Y(366), 0), 1.0, .9, flat((0.30, 0.22, 0.09), .95, .9), 4); cc(X(604), Y(366), .9)


def meat_cross(c, y):
    """Krzyż z mięsa i soli, wysoki na osiem metrów."""
    me = bpy.data.metaballs.new("cross")
    me.resolution = .11
    me.threshold = .55
    rr = random.Random(13)

    def blob(p, r):
        e = me.elements.new()
        e.co, e.radius = p, r
    for i in range(27):  # trzon rozszerzony u podstawy
        t = i / 26
        r = .98 - .30 * t + (.62 * (1 - t / .2) if t < .2 else 0)
        blob((rr.uniform(-.07, .07), rr.uniform(-.08, .08), .1 + 8.2 * t), r)
    for i in range(27):
        t = i / 26 * 2 - 1
        blob((rr.uniform(-.08, .08), 2.55 * t, 5.9 + .35 * abs(t) + rr.uniform(-.08, .08)), .72 - .1 * abs(t))
    for _ in range(46):
        a, z = rr.uniform(0, 6.28), rr.uniform(.2, 7.8)
        blob((.52 * math.cos(a), .52 * math.sin(a), z), rr.uniform(.24, .46))
    for i in range(9):  # korzenie wpełzające na płyty
        a, l = i * .7 + rr.uniform(-.2, .2), rr.uniform(1.6, 2.7)
        for k in range(12):
            t = k / 11
            blob((l * t * math.cos(a + t * .6), l * t * math.sin(a + t * .6), .22 * (1 - t)), .55 - .36 * t)
    tmp = bpy.data.objects.new("cross", me)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    m.materials.clear(); m.materials.append(flesh()); m.shade_smooth()
    put(m, c, y)


# Odwrócone krzyże z tego samego mięsa, które wyrastają w miasteczku. Po każdym z tych zdarzeń przybywa jeden: gdzie (piksele mapy), którą stroną do ściany, wysokość.
CROSSES = {"letter": ((631, 652), None, 4.4), "hand": ((555, 463), "W", 4.2), "church_key": ((808, 545), "E", 5.4)}


def rotten_cross(event):
    """Krzyż głową w dół: długi trzon idzie w górę, a ramiona są nisko."""
    (px, py), side, h = CROSSES[event]
    x, y = P2(px, py)
    rr = random.Random(len(event))
    arm, low, balls = h * .31, h * .34, []
    for i in range(30):
        t = i / 29
        balls.append((rr.uniform(-.05, .05), rr.uniform(-.05, .05), h * .93 * t, .27 - .11 * t + rr.uniform(-.04, .05)))
    for i in range(21):
        t = i / 20 * 2 - 1
        balls.append((rr.uniform(-.04, .04), arm * t, low + rr.uniform(-.05, .05), .21 - .05 * abs(t) + rr.uniform(-.03, .04)))
    for _ in range(int(h * 7)):
        a = rr.uniform(0, 6.28)
        balls.append((.20 * math.cos(a), .20 * math.sin(a), rr.uniform(.1, h * .9), rr.uniform(.08, .15)))
    for i in range(9):  # korzenie: po ziemi, a na ścianie także w bok
        a, l = i * .7 + rr.uniform(-.2, .2), rr.uniform(.9, 1.7)
        for k in range(12):
            t = k / 11
            balls.append((l * t * math.cos(a + t * .6), l * t * math.sin(a + t * .6), .10 * (1 - t), .24 * (1 - .75 * t)))
    if side:
        for i in range(7):
            a, l, z = rr.choice((-1, 1)) * rr.uniform(.2, 1.1), rr.uniform(.8, 1.6), rr.uniform(h * .4, h * .95)
            s_ = rr.choice((-1, 1))
            for k in range(12):
                t = k / 11
                balls.append((0, s_ * l * t * math.cos(a), z + l * t * math.sin(a) + .06 * math.sin(k), .15 * (1 - .8 * t)))
    me = bpy.data.metaballs.new("odwrocony")
    me.resolution, me.threshold = .07, .45
    for bx_, by_, bz_, r in balls:
        e = me.elements.new()
        e.co, e.radius = (bx_, by_, bz_), r * 1.6
    tmp = bpy.data.objects.new("odwrocony", me)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    m.materials.clear(); m.materials.append(flesh()); m.shade_smooth()
    o = bpy.data.objects.new("odwrocony", m)
    o.location, o["zdarzenie"] = (x, y, .3 if side is None else 0), event
    if side is None:
        o.rotation_euler = (0, 0, math.radians(90))
    bpy.context.scene.collection.objects.link(o)
    wd = timber((0.075, 0.042, 0.022), "z")  # belki, na których to urosło, wystają spod mięsa
    for q in (box((0, 0, 0), (.24, .24, h), wd), box((0, 0, low - .12), (.22, arm * 2.3, .24), wd)):
        q.parent = o
    bpy.context.view_layer.update()
    return o


def island():
    """Wyspa z mięsnym krzyżem i grobowcem."""
    x0, y0, x1, y1 = rc(*ISLAND)
    bx(x0, y0, -.6, x1, y1, .0, slabs((0.36, 0.35, 0.32), 1.6, .9))
    bx(*rc(366, 740, 408, 756)[:2], -.4, *rc(366, 740, 408, 756)[2:], -.004, slabs((0.30, 0.29, 0.27), 1.1, .6))
    c, y = X(326), Y(748)
    meat_cross(c, y); cc(c, y, 1.75)
    # płyty grobowca od wschodu, z mosiężną kłódką
    g, d = c + 3.6, stone((0.28, 0.27, 0.25), 1.3, False)
    bx(g - 1.4, y - 1.2, 0, g + 1.4, y + 1.2, .22, d); box((g, y - .58, .22), (2.5, 1.12, .14), d); box((g, y + .58, .22), (2.5, 1.12, .14), d)
    for s in (-1, 1):
        box((g + .7, y + s * .12, .36), (.16, .1, .12), IRON())
    box((g + .7, y, .33), (.30, .26, .30), metal((0.45, 0.30, 0.08), .75, .3)); cr(g - 1.4, y - 1.2, g + 1.4, y + 1.2)
    for a, b, l in ((-2.2, 5.4, True), (4.8, 5.6, False), (4.8, -5.6, True), (-2.2, -5.4, False)):
        lathe((c + a, y + b, 0), [(.35, 0), (.25, .2), (.2, 1.0), (.42, 1.2), (.42, 1.35), (.3, 1.25)], d, 10); cc(c + a, y + b, .45)
        if l:
            lathe((c + a, y + b, 1.2), [(.3, 0), (.2, .25), (.02, .55)], glow((1.0, .38, .08), 9), 9).visible_shadow = False
            kit.lamp((c + a, y + b, 1.9), SODIUM, 260, .2)
    boat(X(418), Y(748), -1.42, 20, 4.4)


def greenery(height):
    """Las wokół miasteczka, żywopłoty i trawa przy ścieżkach."""
    kit.R.seed(77)
    r = kit.R
    clear = [rc(q[0] - 9, q[1] - 9, q[2] + 9, q[3] + 9) for q in list(OLD_WALK.values()) + list(BUILDINGS.values()) + [(495, 268, 555, 318), (578, 212, 820, 266)]]
    hit = lambda x, y, m=0: any(a - m < x < c + m and b - m < y < d + m for a, b, c, d in clear)
    def in_view(x, y):  # żadne drzewo nie może stanąć tuż przed kamerą
        for (a, b, z), (c, d, _), _f in (v for k, v in SHOTS.items() if k not in SHELTER_SHOTS):
            p, q = Vector(P2(a, b)), Vector(P2(c, d))
            t = max(-.15, min(1, (Vector((x, y)) - p).dot(q - p) / (q - p).length_squared))
            if (p.lerp(q, t) - Vector((x, y))).length < 3.8 + 1.5 * max(t, 0):
                return True
        return False
    n = 0
    while n < 820:
        px, py = r.uniform(260, 1420), r.uniform(-60, 1010)
        x, y = P2(px, py)
        z, d, away = height(x, y)
        west_wood = py < 330 and px < 700 or px < 560 and py < 400
        if d < 7 or hit(x, y, .8) or in_view(x, y) or away > 62 or (not west_wood and r.random() < .62 and away < 22):
            continue
        if west_wood or r.random() < .55:
            pine(x, y, z - .1, r.uniform(8, 14), r.randrange(9), r.uniform(0, 6))
        else:
            oak(x, y, r.uniform(5.4, 8), r.randrange(4), r.uniform(0, 6), z - .1)
        n += 1
    for px, py, h in ((440, 555, 6.5), (478, 560, 6.2), (541, 588, 5.6), (585, 432, 5.8), (585, 480, 6.2), (586, 538, 6.0), (582, 356, 6.2), (535, 330, 6.5), (836, 300, 6.5), (820, 345, 6.0), (826, 375, 6.2), (900, 426, 6.5), (985, 464, 6.0), (1062, 400, 6.4), (1090, 466, 6.2), (488, 985, 7.5), (490, 925, 7.0), (675, 970, 7.0), (655, 865, 6.5), (850, 480 - 40, 6.0)):
        x, y = P2(px, py)
        if not any(a - .3 < x < c + .3 and b - .3 < y < d + .3 for a, b, c, d in [rc(*q) for q in OLD_WALK.values()]):
            oak(x, y, h, px, py)
    n = 0
    walk = [rc(*q) for k, q in OLD_WALK.items() if k not in ("molo", "poklad", "pomost", "wyspa", "wyspa_brzeg", "plac")]
    while n < 5200:  # kępy trawy, najgęściej przy brzegach ścieżek
        a, b, c, d = r.choice(walk)
        if r.random() < .5:
            x, y = r.uniform(a - 2.5, c + 2.5), r.choice((b - abs(r.gauss(0, .8)), d + abs(r.gauss(0, .8))))
        else:
            x, y = r.choice((a - abs(r.gauss(0, .8)), c + abs(r.gauss(0, .8)))), r.uniform(b - 2.5, d + 2.5)
        if height(x, y)[1] < 2.5 or any(e < x < g and f < y < h for e, f, g, h in walk + [rc(*q) for q in BUILDINGS.values()]):
            n += 1; continue
        size, kind = r.uniform(.7, 1.5), r.randrange(99)
        n += 1
        if not in_shelter(x, y, .15):
            tuft(x, y, max(-.05, height(x, y)[0]), size, "grass", kind)
    for _ in range(420):  # trawnik w parku i na cmentarzu
        q = rc(604, 380, 706, 490) if _ % 3 else rc(795, 588, 886, 664)
        tuft(r.uniform(q[0], q[2]), r.uniform(q[1], q[3]), -.04, r.uniform(.45, .8), "grass", r.randrange(99))


def lights_and_clutter():
    for px, py, lit, rot, fl in ((506, 656, True, 1.6, False), (592, 716, True, 0, False), (571, 800, True, 3.14, False), (592, 772, False, 0, False), (561, 556, True, 3.14, False), (561, 440, False, 3.14, False),
                                 (582, 392, True, 0, False), (561, 322, True, 3.14, False), (582, 292, False, 0, False), (651.5, 272, True, 0, False), (634.5, 214, True, 3.14, False), (561, 214, True, 3.14, False),
                                 (690, 189, True, 1.6, False), (721.5, 486, True, 0, False), (700, 560, False, 3.14, False), (722, 390, True, 0, False), (840, 455, True, -1.57, False), (900, 435, True, 1.57, False), (965, 455, True, -1.57, False), (1035, 435, True, 1.57, False), (1094, 455, True, -1.57, False),
                                 (682, 772, True, 3.14, False), (640, 799, True, -1.57, False), (650, 826, True, 1.57, False), (808, 588, False, 1.57, False), (527, 252, True, 1.57, False), (785, 268, True, 0, False)):
        x, y = P2(px, py)
        lantern_post(x, y, lit, WARM, 150, fl, rot); cc(x, y, .15)
    for px, py, s, rot in ((511, 631, .85, 8), (517, 630.5, .7, 30), (556, 706, .9, 5), (567, 666.0, .75, -6), (707, 745, .9, 12), (608, 791, .8, 6), (566, 288, .8, 9), (800, 212, .9, 9), (776, 566, .8, 14), (668, 350, .8, 4)):
        x, y = P2(px, py)
        crate(x, y, 0, s, rot); cr(x - s * .55, y - s * .55, x + s * .55, y + s * .55)
    crate(X(707), Y(745), .9, .65, 40)
    for px, py in ((552, 712), (566, 672), (590, 704.5), (703, 595), (568, 502), (697, 388), (569, 370.5), (803, 503)):
        x, y = P2(px, py)
        barrel(x, y); cc(x, y, .36)
    coil(*P2(500, 631)); cc(*P2(500, 631), .35); bollard(*P2(484, 650)); cc(*P2(484, 650), .25); sack(*P2(523, 630), 0, 30); cc(*P2(523, 630), .3)
    boat(X(476), Y(660), -1.45, 80, 4.6); boat(X(511), Y(688), -1.45, 95, 4.2, (0.16, 0.05, 0.04))
    kit.R.seed(12)
    for i in range(260):
        q = rc(*kit.R.choice([v for k, v in OLD_WALK.items() if k not in ("pomost", "wyspa", "wyspa_brzeg")]))
        box((kit.R.uniform(q[0], q[2]), kit.R.uniform(q[1], q[3]), .0), (kit.R.uniform(.05, .2), kit.R.uniform(.04, .15), .012), flat((0.3, 0.27, 0.2)) if i % 3 else planks((0.2, 0.15, 0.1), .2, "x"), kit.R.uniform(0, 180))


# --------------------------------------------------- granice terenu do chodzenia ---
def walk_grid(where=None):
    x0, y0, x1, y1 = X(270), Y(980), X(1180), Y(170)
    nx, ny = int((x1 - x0) / CELL), int((y1 - y0) / CELL)
    gx, gy = np.meshgrid(x0 + (np.arange(nx) + .5) * CELL, y0 + (np.arange(ny) + .5) * CELL)
    m = np.zeros((ny, nx), bool)
    for q in (where or WALK).values():
        a, b, c, d = rc(*q)
        m |= (gx > a) & (gx < c) & (gy > b) & (gy < d)
    return m, gx, gy, x0, y0


def runs(mask, x0, y0, cell=CELL):
    """Zamienia siatkę na możliwie duże prostokąty."""
    m, out = mask.copy(), []
    ny, nx = m.shape
    for j in range(ny):
        i = 0
        while i < nx:
            if m[j, i]:
                k = i
                while k < nx and m[j, k]:
                    k += 1
                t = j + 1
                while t < ny and m[t, i:k].all():
                    t += 1
                m[j:t, i:k] = False
                out.append((x0 + i * cell, y0 + j * cell, x0 + k * cell, y0 + t * cell))
                i = k
            else:
                i += 1
    return out


def borders():
    """Wszystko poza WALK jest zablokowane, a na krawędzi stoi żywopłot, murek albo płot."""
    from scipy.ndimage import binary_dilation
    m, gx, gy, x0, y0 = walk_grid()
    ring = binary_dilation(m, iterations=3) & ~m
    COL.extend(("r", *q) for q in runs(ring, x0, y0))
    m = walk_grid(OLD_WALK)[0]
    hard = np.zeros(m.shape, bool)
    for a, b, c, d in [B(k) for k in BUILDINGS]:
        hard |= (gx > a - .8) & (gx < c + .8) & (gy > b - .8) & (gy < d + .8)
    px, py = gx / S + 644, 638 - gy / S
    sea = (px < 550) & (py > 590) & (py < 770) | (px < 440)
    brook = (py > 214) & (py < 262) & (px > 700)
    crop = (py > 213) & (py < 266) & (px > 578) & (px < 704)
    ok = ~hard & ~sea & ~brook & ~crop & ~((px > 1050) & (py < 384))
    kit.R.seed(5)

    def style(a, b, qx, qy):
        L = math.dist(a, b)
        if L < .7:
            return
        if qy > 800 or qx > 805 and qy > 560:
            low_wall(a, b)
        elif qx > 805 or qy < 345:
            rail_fence(a, b)
        elif 594 < qx < 720 and 365 < qy < 600 or 730 < qy < 800:
            hedge(a, b, skip=lambda x, y: in_shelter(x, y, .3))
        elif int(qx / 37) % 3 == 0:
            low_wall(a, b)
        else:
            hedge(a, b, skip=at_porch)
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out = np.roll(m, (-dj, -di), (0, 1))  # sąsiad w danym kierunku
        e = m & ~out & np.roll(ok, (-dj, -di), (0, 1))
        ax = 1 if dj else 0
        for r in range(e.shape[1 - ax]):
            line = e[r, :] if ax else e[:, r]
            i = 0
            while i < len(line):
                if line[i]:
                    k = i
                    while k < len(line) and line[k]:
                        k += 1
                    if ax:
                        y = y0 + (r + (1 if dj > 0 else 0)) * CELL + dj * .22
                        a, b = (x0 + i * CELL, y), (x0 + k * CELL, y)
                    else:
                        x = x0 + (r + (1 if di > 0 else 0)) * CELL + di * .22
                        a, b = (x, y0 + i * CELL), (x, y0 + k * CELL)
                    style(a, b, (a[0] + b[0]) / 2 / S + 644, 638 - (a[1] + b[1]) / 2 / S)
                    i = k
                else:
                    i += 1


# Wczesna noc po przebudzeniu: mgła z popołudnia została, tylko pociemniała.
FOG = dict(color=(0.0135, 0.0185, 0.025), start=6.5, density=0.036)
SKY = (0.013, 0.020, 0.031)
MOON = dict(color=(0.55, 0.72, 1.0), energy=0.36, spread=6)
# Późne popołudnie, w które Marek przypływa: gęsta szara mgła, światło bez kierunku, latarnie już zapalone.
FOG_DAY = dict(color=(0.040, 0.044, 0.046), start=5.5, density=0.050)
SKY_DAY = (0.070, 0.080, 0.088)
MOON_DAY = dict(color=(0.88, 0.94, 1.0), energy=0.24, spread=70)
NAILED = {"9e": ("E", Y(477), 1.5, 2.6), "14": ("W", Y(416), 1.4, 2.4), "17": ("S", X(1107), 1.9, 3.0), "4": ("N", X(587), 1.2, 2.2)}  # drzwi zabite deskami do zmroku: dom, ściana, środek, szerokość, wysokość


AJAR = {"9e": OXBLOOD}


def by_day():
    """Przełącza miasteczko na popołudnie. Kolizje i kamery zostają te same, zmienia się tylko obraz."""
    global FOG, SKY, MOON
    FOG, SKY, MOON, kit.DAY = FOG_DAY, SKY_DAY, MOON_DAY, True


def nail_doors():
    for k, (side, u, w, h) in NAILED.items():
        q = B(k)
        kit.nailed(Face(side, {"S": q[1], "N": q[3], "W": q[0], "E": q[2]}[side]), u, .12, w, h - .2, heavy=True)
    # klapa przy wieży leży na swoim miejscu, przybita trzema deskami
    x, y = P2(569, 748)
    bx(x - .74, y - .69, .10, x + .74, y + .69, .19, planks((0.13, 0.085, 0.05), .18, "y"))
    for a in (-.42, .42):
        bx(x - .74, y + a - .04, .19, x + .74, y + a + .04, .21, IRON())
    for i, (a, r) in enumerate(((-.40, 6), (.02, -5), (.38, 3))):
        box((x, y + a, .21 + .004 * i), (1.95, .19, .035), planks((0.19, 0.135, 0.085), .2, "x"), r)
        for s in (-1, 1):
            box((x + s * .84 * math.cos(math.radians(r)), y + a + s * .84 * math.sin(math.radians(r)), .245), (.022, .022, .02), IRON())


    # schody do pokoju na zboczu: dwa słupki, a między nimi deski
    x, y = B("14s")[2], Y(474) - .10
    for a in (.02, 1.36):
        beam((x + a, y, 0), (x + a, y, 1.75), .12, planks((0.13, 0.085, 0.05), .2, "z"))
    for i, (z, d) in enumerate(((.38, .05), (.74, -.06), (1.08, .03), (1.46, -.04))):
        beam((x - .14, y - .08 - .01 * (i % 2), z - d), (x + 1.52, y - .08 - .01 * (i % 2), z + d), .035, planks((0.19, 0.135, 0.085), .2, "x"), .19)


def break_doors():
    """Noc: coś zerwało deski, które do zmroku trzymały te drzwi. Dom burmistrza stoi otworem, a willa jest zamknięta na klucz."""
    for k, (side, u, w, h) in NAILED.items():
        q = B(k)
        f = Face(side, {"S": q[1], "N": q[3], "W": q[0], "E": q[2]}[side])
        kit.torn(f, u, .12, w, h - .2, heavy=True)
        if k in AJAR:
            kit.ajar(f, u, w, h, DOOR(AJAR[k]))
    rr, wd = random.Random(23), planks((0.19, 0.135, 0.085), .2, "x")
    x, y = P2(569, 748)  # deski z klapy przy wieży i sprzed schodów na zboczu
    for dx, dy, r in ((1.25, .55, 24), (1.10, -.80, -52), (-1.15, -.35, 81)):
        box((x + dx, y + dy, .012), (rr.uniform(.8, 1.6), .19, .035), wd, r)
    x, y = B("14s")[2], Y(474) - .10
    for a in (.02, 1.36):
        beam((x + a, y, 0), (x + a + rr.uniform(-.12, .12), y - .08, 1.75), .12, planks((0.13, 0.085, 0.05), .2, "z"))
    beam((x - .14, y - .10, .40), (x + .42, y - .16, .27), .035, wd, .19); beam((x + 1.52, y - .10, 1.10), (x + 1.02, y - .20, .92), .035, wd, .19)
    for dx, dy, r in ((.35, -.75, 12), (1.05, -1.20, -31), (.1, -1.5, 63)):
        box((x + dx, y + dy, .012), (rr.uniform(.7, 1.5), .19, .035), wd, r)


def adrift():
    """Śmieci, które wypadły nad basenem, pływają po wodzie, więc bez niej znikają. Inaczej wisiałyby w powietrzu tam, gdzie była tafla."""
    a, b, c, d = rc(*POOL)
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.get("basen") and len(o.data.vertices) < 50:
            vs = [o.matrix_world @ v.co for v in o.data.vertices]
            if vs and all(a < v.x < c and b < v.y < d and -.05 < v.z < .18 for v in vs):
                o["basen"] = "woda"


def build():
    height = land()
    streets(); plaza(); park(); gazebo(); houses(); shelter(); fields(); island(); lights_and_clutter(); borders(); greenery(height)
    print("zatkane szpary:", seal())
    adrift()
    if kit.DAY:
        nail_doors()
    else:
        break_doors()
    sun = bpy.data.lights.new("moon", "SUN")
    sun.color, sun.energy, sun.angle = MOON["color"], MOON["energy"], math.radians(MOON["spread"])
    ob = bpy.data.objects.new("moon", sun)
    ob.rotation_euler = (math.radians(48), 0, math.radians(-38))
    bpy.context.scene.collection.objects.link(ob)


# -------------------------------------------------------------------- kamery ---
# nazwa: (skąd: x, y mapy i wysokość w metrach), (dokąd), kąt widzenia w pionie.
# Strefy, w których kamera działa, wylicza zones.py.
SHOTS = {
    "molo": ((466, 668, 3.4), (522, 636, 1.2), 50), "molo_dom": ((528, 694, 4.4), (560, 654, .9), 52), "pomost": ((498, 712, 3.8), (540, 674, .8), 50),
    "nabrzeze": ((598, 728, 5.6), (560, 680, .6), 50), "wieza": ((584, 794, 4.8), (566, 738, .9), 52),
    "dom4_ulica": ((560, 770, 5.2), (584, 815, .8), 52), "dom4": ((628, 812, 4.6), (572, 838, .9), 52), "dom4_przejscie": ((530, 822, 4.6), (524, 880, .6), 50), "ogrod4": ((512, 962, 4.8), (545, 925, .7), 52), "basen": ((533.5, 953, 3.4), (548.5, 925, -1.5), 54),
    "tyl_zachod": ((590, 806, 4.4), (640, 788, .8), 50), "tyl_wschod": ((705, 806, 4.6), (660, 786, .9), 50), "sklep": ((668, 762, 3.6), (712, 786, 1.3), 54), "wschod_dol": ((706, 680, 4.8), (694, 735, .6), 50),
    "ratusz": ((655, 690, 3.0), (712, 640, 2.2), 56), "plac_polnoc": ((676, 630, 4.2), (620, 594, 1.0), 52), "plac_fontanna": ((645, 592, 5.8), (645, 650, .4), 52), "plac_zachod": ((578, 700, 4.6), (604, 640, .8), 50),
    "plac_wschod": ((713, 574, 4.6), (690, 612, .8), 54),
    "zachodnia_1": ((594, 612, 4.4), (568, 552, 1.0), 50), "dziewiatka": ((592, 455, 4.0), (560, 480, 1.6), 54), "zachodnia_2": ((588, 378, 5.0), (568, 430, .8), 50), "zachodnia_3": ((556, 392, 5.0), (574, 335, .9), 50),
    "stodola11": ((574, 364, 4.2), (528, 346, 1.0), 50), "zachodnia_4": ((582, 306, 5.0), (568, 262, .8), 52), "pola_zachod": ((584, 268, 4.8), (570, 215, .8), 50), "dwunastka": ((575, 272, 4.4), (532, 232, 1.4), 52),
    "pola_polnoc_1": ((640, 222, 4.0), (595, 204, .8), 52), "pola_srodek": ((660, 282, 5.0), (642, 232, .8), 50), "pola_polnoc_2": ((655, 192, 4.4), (705, 206, .8), 52), "szesnastka": ((812, 224, 4.8), (756, 196, 1.4), 54), "mostek": ((775, 228, 3.2), (738, 238, .9), 52),
    "pola_poludnie_1": ((655, 264, 4.2), (600, 276, .8), 50), "pola_poludnie_2": ((628, 262, 4.4), (686, 277, .8), 50), "pola_poludnie_3": ((800, 264, 4.8), (745, 277, 1.0), 52),
    "pietnastka": ((715, 398, 4.6), (758, 366, 1.6), 54), "aleja_1": ((580, 392, 4.6), (625, 374, 1.0), 50), "stodola13": ((606, 392, 4.4), (636, 352, 1.6), 54), "aleja_2": ((710, 394, 4.6), (668, 376, .8), 50),
    "czternastka": ((703, 454, 3.8), (724, 410, 1.5), 54), "wschodnia_1": ((726, 508, 5.0), (708, 460, .8), 50), "wschodnia_2": ((698, 500, 4.8), (714, 550, .8), 50),
    "park_1": ((606, 394, 4.6), (640, 430, .8), 52), "park_2": ((700, 490, 4.8), (668, 455, .8), 52), "kapliczka": ((627, 491, 3.0), (645, 450, 1.5), 54), "studnia": ((676, 428, 3.2), (650, 402, 1.0), 54),
    "osemka_1": ((584, 512, 4.4), (628, 497, 1.0), 50), "osemka_2": ((706, 512, 4.4), (660, 498, 1.0), 50), "altanka": ((778, 584, 3.5), (753, 533, 1.0), 54), "altanka_wejscie": ((728, 500, 2.6), (755, 535, 1.0), 56),
    "kosciol": ((768, 575, 3.2), (808, 522, 2.8), 60), "kosciol_droga": ((784, 606, 4.6), (794, 550, .9), 52), "cmentarz_1": ((800, 592, 4.2), (846.1, 642.2, .5), 58), "cmentarz_2": ((888, 668, 4.6), (843.8, 655.4, .5), 63), "cmentarz_3": ((836, 596, 4.4), (801.1, 655.4, .5), 60), "cmentarz_4": ((829, 622, 4.3), (870, 588, .5), 64),
    "schody": ((778, 522, 4.8), (790, 460, 1.75), 55), "droga_1": ((816, 462, 4.0), (860, 444, .9), 50), "droga_2": ((950, 460, 4.4), (905, 443, .9), 50), "droga_3": ((946, 432, 4.2), (1000, 446, .9), 50), "droga_4": ((1130, 464, 4.6), (1084, 442, .9), 54),
    "willa_brama": ((1107, 432, 4.4), (1107, 352, 3.2), 64), "willa": ((1118, 389, 2.7), (1099, 354, 2.2), 60), "willa_podjazd": ((1166, 382, 4.4), (1120, 364, 1.0), 52),
    "wyspa_brzeg": ((404, 772, 3.0), (376, 745, 1.2), 54), "wyspa_krzyz": ((372, 800, 2.4), (326, 745, 4.0), 60), "wyspa_grob": ((358, 712, 4.2), (344, 752, .6), 54), "wyspa_polnoc": ((300, 688, 4.4), (328, 730, .8), 54), "wyspa_poludnie": ((304, 806, 4.4), (336, 775, .8), 54),
    "aleja_wschod": ((775, 480, 4.2), (738, 500, .8), 54),
    "plac_poludnie_2": ((696, 701, 2.5), (650, 684, 1.0), 54),
    "piatka": ((658, 660, 3.7), (634, 698, 1.2), 56),
    "siano": ((622, 381, 3.4), (585, 374, .8), 54),
    "podjazd": ((1128, 440, 4.8), (1107, 396, .8), 52),
    "grob_kielich": ((831.2, 612.8, 1.12), (830, 604, .83), 38), "grob_klos": ((831.2, 628.8, 1.12), (830, 620, .83), 38), "grob_ryba": ((831.2, 644.8, 1.12), (830, 636, .83), 38), "grob_gwiazda": ((872.8, 661.2, 1.12), (872, 652, .74), 40),
    "pietnastka_balkon": ((726, 384, 1.25), (739, 366, 3.05), 58),
    "altanka_zblizenie": ((774.2, 535.2, .72), (762.4, 543.6, .95), 42),
}
# zadaszenie domu nr 8 i scenka z psem, pierwsza noc
SHELTER_SHOTS = {
    "zadaszenie": ((690.3, 603.5, 2.45), (683.6, 570, .55), 54),
    "noc_drzwi": ((645, 676, 1.45), (636, 694, 1.5), 40),
    "noc_sylwetka": ((672, 690, 1.7), (684, 590, 1.5), 34),
    "pies": ((694.5, 574, .5), (683, 568, .42), 46),
    "pies_zblizenie": ((692, 582, .85), (684.6, 572, 1.0), 34),
    "pies_marek": ((688.5, 577, 1.35), (685.5, 589, 1.5), 36),
}
SHOTS.update(SHELTER_SHOTS)


def shot(name):
    a, b, fov = SHOTS[name]
    return dict(room="town", zone=[], hold=[], fill=[], pos=(X(a[0]), Y(a[1]), a[2]), at=(X(b[0]), Y(b[1]), b[2]), fov=fov)


CAMERAS = {k: shot(k) for k in SHOTS}
CAMERAS["altanka_zblizenie"]["fill"] = [((20.6, 14.2, 2.6), COLD, 60)]
CLAIMS = {"piatka": (618, 676, 652, 706), "zadaszenie": (675, 552, 697, 595)}  # przed tymi drzwiami ma działać właśnie ta kamera, bo z innych ich nie widać: x0, y0, x1, y1 na mapie
for k_ in ("grob_kielich", "grob_klos", "grob_ryba", "grob_gwiazda"):
    x_, y_, z_ = CAMERAS[k_]["pos"]
    CAMERAS[k_]["fill"] = [((x_ - .5, y_ + .1, z_ + .7), (1.0, .80, .56), 14)]
CUTS = ("basen", "grob_kielich", "grob_klos", "grob_ryba", "grob_gwiazda", "pietnastka_balkon", "altanka_zblizenie", "wyspa_krzyz", "noc_drzwi", "noc_sylwetka", "pies", "pies_zblizenie", "pies_marek")  # ujęcia tylko do scenek, bez stref
