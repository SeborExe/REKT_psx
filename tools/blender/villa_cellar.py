"""Wielka willa (17), piwnica: ceglany korytarz pod całym domem, winiarnia, kotłownia, pralnia, spiżarnia i izba służby z tablicą dzwonków.

Współrzędne jak w villa.py, a podłoga piwnicy jest na wysokości 0. Nad nią jest 2,7 m.
"""
import math
import random

from mathutils import Vector

import houses
import kit
import rooms
from houses import BRASS, blood, block, bottle, cabinet, cam, hanging_lamp, jar, oil_lamp, paper, placed, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, soft
from villa import WALLS, side
from villa_attic import basket, mangle, sheet_on_line
from villa_rooms import OFF, begin, iron_bed, room
from villa_upper import at, moved

H = 2.7
OTWARTY = 1     # stan izby służby, w którym schowek w ścianie jest otwarty
OFF |= {"willa_podziemie": (800, -390, 0), "willa_winiarnia": (900, -390, 0), "willa_kotlownia": (1000, -390, 0), "willa_pralnia": (1100, -390, 0), "willa_spizarnia": (1200, -310, 0), "willa_izba": (1200, -390, 0)}
BRICK = lambda: kit.brick((0.150, 0.082, 0.060), (0.105, 0.058, 0.044), (0.12, 0.11, 0.095), .9)
OLD = lambda: kit.brick((0.120, 0.078, 0.062), (0.085, 0.055, 0.045), (0.10, 0.092, 0.080), .9)
FLAGS = lambda: kit.slabs((0.205, 0.190, 0.168), .95, .62)
BOARDS = lambda ax="x": planks((0.070, 0.046, 0.030), .22, ax)
LABELS = ("CÓRKA", "SYPIALNIA", "SZYCIE", "STARSI", "GABINET", "KSIĄŻKI", "JADALNIA", "SALONIK")
BOARD = (10.7, 1.02, .50, .80)     # tablica: środek, dolny rząd, odstęp między dzwonkami, odstęp między rzędami


# ------------------------------------------------------------------- mury ---
def vault(x0, x1, y0, y1, low, high, mat, axis="x", n=12):
    """Kolebka z cegły biegnąca wzdłuż osi."""
    a0, a1 = (y0, y1) if axis == "x" else (x0, x1)
    half, mid, rise = (a1 - a0) / 2, (a0 + a1) / 2, high - low
    r = (half * half + rise * rise) / (2 * rise)
    v = []
    for i in range(n + 1):
        u = -half + 2 * half * i / n
        z = high - r + math.sqrt(r * r - u * u)
        v += [(x0, mid + u, z), (x1, mid + u, z)] if axis == "x" else [(mid + u, y1, z), (mid + u, y0, z)]
    mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat, "kolebka", True)
    return lambda q: high - r + math.sqrt(max(0, r * r - (q - mid) ** 2))


def rib(x, y0, y1, low, high, mat, w=.34, drop=.13):
    """Gurt pod kolebką, z filarami przy obu ścianach."""
    half, mid, rise = (y1 - y0) / 2, (y0 + y1) / 2, high - low
    r, n, v = (half * half + rise * rise) / (2 * rise), 12, []
    for i in range(n + 1):
        u = -half + 2 * half * i / n
        z = high - r + math.sqrt(r * r - u * u)
        v += [(x - w / 2, mid + u, z + .02), (x + w / 2, mid + u, z + .02), (x - w / 2, mid + u, z - drop), (x + w / 2, mid + u, z - drop)]
    f = []
    for i in range(n):
        a, b = 4 * i, 4 * i + 4
        f += [(a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    mesh(v, f, mat, "gurt")
    for y, s in ((y0, 1), (y1, -1)):
        bx(x - w / 2, min(y, y + s * .14), 0, x + w / 2, max(y, y + s * .14), low - .02, mat); bx(x - w / 2 - .04, min(y, y + s * .18), low - .14, x + w / 2 + .04, max(y, y + s * .18), low - .02, kit.stone((0.17, 0.16, 0.14), .8, False))


def cellar_room(x0, x1, y0, y1, door, beams, axis="x", wall=None, gaps=()):
    """Ceglane pomieszczenie pod belkami. Drzwi są na środku otworu w ścianie od korytarza: (strona, u)."""
    w = wall or BRICK()
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    for f, a, b in ((N, x0, x1), (S, x0, x1), (W, y0, y1), (E, y0, y1)):
        side(f, a, b, H, w, gaps if f is S else (), None, None, dark=False)
        f.box(a, b, 0, .05, 0, .22, kit.stone((0.095, 0.090, 0.082), 1.1, False))
    bx(x0 - .1, y0 - .1, -.1, x1 + .1, y1 + .1, 0, FLAGS()); bx(x0 - .1, y0 - .1, H, x1 + .1, y1 + .1, H + .1, BOARDS("y" if axis == "x" else "x"))
    for q in beams:
        m = timber((0.070, 0.044, 0.026), axis)
        bx(x0, q - .11, H - .24, x1, q + .11, H, m) if axis == "x" else bx(q - .11, y0, H - .24, q + .11, y1, H, m)
    rooms.door(dict(N=N, S=S)[door[0]], door[1], .98, 2.02)
    return N, S, W, E


def hung(x, y, z, top, power):
    """Lampa na drucie. Zbiornik nafty zasłania knot od dołu, więc podłogę oświetla drugie światło, tuż pod nim."""
    hanging_lamp(x, y, z, top, power * .3)
    if power:
        lamp((x, y, z - .20), LAMP, power * 2.1, .10)


def well(f, u, power=34):
    """Małe okienko pod sufitem, przez które wpada zimne światło ze studzienki."""
    w, z0, z1 = .46, 2.02, 2.40
    f.box(u - w, u + w, 0, .03, z0, z1, glow((0.20, 0.30, 0.44), .55))
    ir = IRON()
    for i in range(5):
        q = u - w + .12 + i * (2 * w - .24) / 4
        rod(f.p(q, .05, z0), f.p(q, .05, z1), .012, ir, 6)
    for a, b, c, d in ((u - w - .09, u + w + .09, z0 - .10, z0), (u - w - .09, u + w + .09, z1, z1 + .09), (u - w - .09, u - w, z0, z1), (u + w, u + w + .09, z0, z1)):
        f.box(a, b, 0, .09, c, d, kit.stone((0.17, 0.16, 0.145), .9, False))
    if power:
        lamp(f.p(u, .45, 2.1), COLD, power, .25)


def damp(f, a, b, n, seed):
    """Ciemne zacieki na cegle."""
    rr = random.Random(seed)
    for i in range(n):
        u, z, L = rr.uniform(a, b), rr.uniform(.9, 2.3), rr.uniform(.4, 1.3)
        w = rr.uniform(.05, .16)
        f.box(u - w / 2, u + w / 2, 0, .003 + .0004 * i, max(.02, z - L), z, flat((0.050, 0.034, 0.027), .8, .5, .9))


def pipe(pts, r=.055):
    m = metal((0.075, 0.060, 0.050), .8, .5)
    sweep(pts, 2 * r, 2 * r, m)
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        for k in range(1, int(L / 1.6) + 1):
            p = a + (b - a) * (k * 1.6 / L)
            if (p - b).length > .2:
                lathe(p - (b - a).normalized() * .03, [(r * 1.5, 0), (r * 1.5, .06)], m, 12, b - a)


def bell_spring(f, u, z, out=.17):
    """Stalowa taśma, na której wisi dzwonek dla służby. Sam dzwonek jest modelem w grze, bo się kołysze."""
    sweep([f.p(u, .02, z + .17), f.p(u, .08, z + .215), f.p(u, out, z + .19), f.p(u, out + .015, z + .10), f.p(u, out, z + .035)], .010, .028, IRON())
    f.box(u - .035, u + .035, .0, .03, z + .12, z + .22, BRASS())


# ---------------------------------------------------------------- korytarz ---
def podziemie():
    """Od schodów z holu w obie strony domu. Wszystkie druty od dzwonków biegną w jedno miejsce."""
    begin()
    x0, x1, y0, y1, low, top = -15.7, 16.4, 8.9, 11.5, 2.22, 2.72
    br, old = BRICK(), OLD()
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    gap = (-1.2, 1.2, 2.2, 0)
    for f, a, b, g in ((N, x0, x1, [gap]), (S, x0, x1, []), (W, y0, y1, []), (E, y0, y1, [])):
        side(f, a, b, top + .05, br, g, dark=False)
    for a, b in ((x0, -1.2), (1.2, x1)):
        N.box(a, b, 0, .05, 0, .20, kit.stone((0.095, 0.090, 0.082), 1.1, False))
    S.box(x0, x1, 0, .05, 0, .20, kit.stone((0.095, 0.090, 0.082), 1.1, False))
    bx(x0 - .1, y0 - .1, -.1, x1 + .1, y1 + .1, 0, FLAGS())
    roof = vault(x0, x1, y0, y1, low, top, old)
    for x in (-13.2, -6.2, -3.0, 3.0, 6.2, 13.4):
        rib(x, y0, y1, low, top, br)
        block(x - .17, y0, x + .17, y0 + .16); block(x - .17, y1 - .16, x + .17, y1)
    for f, u in ((N, -9.0), (N, 9.4), (S, -10.4), (S, 0.0), (S, 10.7)):
        rooms.door(f, u, .98, 2.02)
    ir = IRON()                        # zasuwa na drzwiach spiżarni, po zewnętrznej stronie
    S.box(-.66, .70, .07, .10, 1.16, 1.24, ir); S.box(.50, .78, .03, .12, 1.12, 1.28, ir); S.box(-.52, -.38, .06, .12, 1.12, 1.28, ir); S.box(.06, .10, .10, .17, 1.16, 1.24, ir)
    # ------------- schody na górę
    st = kit.stone((0.150, 0.142, 0.125), 1.0, False)
    n, a, b = 12, 11.55, 14.35
    for i in range(n):
        y = a + (b - a) * i / n
        bx(-1.2, y, 0, 1.2, b + .2, H * (i + 1) / n, st)
    for s in (-1, 1):
        u = s * 1.2
        bx(min(u, u + s * .1), y1, 0, max(u, u + s * .1), b + .3, 5.2, br)
        WALLS.append((min(u, u + s * .1), y1, max(u, u + s * .1), b + .3))
    bx(-1.3, b + .2, 0, 1.3, b + .3, 5.2, br); mesh([(-1.3, y1, 2.2), (1.3, y1, 2.2), (1.3, b + .3, 4.9), (-1.3, b + .3, 4.9)], [(0, 1, 2, 3)], BOARDS("y"), "skos")
    rod((1.12, a, .95), (1.12, b, 3.55), .022, timber(OAK, "y")); block(-1.3, 11.75, 1.3, b)
    lamp((0, 13.9, 4.3), LAMP, 30, .2, export=False)
    # ------------- druty na porcelanowych gałkach: z każdym pokojem przybywa jeden
    wire, knob = metal((0.11, 0.085, 0.05), .7, .4), flat((0.40, 0.38, 0.33), .3, .1, .2)
    for i in range(8):
        z, o, start = 2.13 - .030 * i, .10 + .010 * (i % 2), (-15.5, -12.4, -8.0, -4.6, -1.1, 1.4, 4.4, 7.6)[i]
        sweep([S.p(start, .0, z), S.p(start + .1, o, z), S.p(10.05, o, z), S.p(10.15, 0, z)], .007, .007, wire)
    for k in range(17):
        x = -15.2 + 1.6 * k
        if x < 10.1 and min(abs(x + 10.4), abs(x)) > .2:
            S.box(x - .025, x + .025, 0, .05, 1.88, 2.16, timber(DARK, "z"))
            for i in range(8):
                if x > (-15.5, -12.4, -8.0, -4.6, -1.1, 1.4, 4.4, 7.6)[i]:
                    lathe(S.p(x, .05, 2.13 - .030 * i), [(.011, 0), (.013, .02), (.008, .05)], knob, 8, Vector(S.p(0, 1, 0)) - Vector(S.p(0, 0, 0)))
    # ------------- jeden dzwonek, który ktoś powiesił na korytarzu
    bell_spring(N, 5.0, 1.84); N.box(4.78, 5.22, 0, .02, 1.60, 1.72, flat((0.36, 0.33, 0.25), .8, .2, .5)); kit.text("CÓRKA", N.p(5.0, .022, 1.66), .085, flat((0.03, 0.02, 0.02), .8), N.side, True, .002)
    pipe([(x0 + .1, y1 - .20, 1.72), (-9.9, y1 - .20, 1.72)]); pipe([(-8.0, y1 - .20, 1.72), (-6.5, y1 - .20, 1.72), (-6.5, y1 - .05, 1.72)])
    # ------------- to, co się stawia w korytarzu i o czym się zapomina
    kit.crate(-14.9, 10.85, 0, .8, 8); kit.crate(-14.8, 10.9, .8, .55, 24); block(x0, 10.3, -14.35, y1); kit.barrel(-15.1, 9.45, 0, .34, .95); block(x0, 9.0, -14.7, 9.9)
    rooms.chair(-4.6, y0 + .34, 174); block(-4.85, y0, -4.35, y0 + .6)
    for i in range(3):
        kit.sack(14.9 + .45 * (i % 2), 9.45 + .35 * i, .0 if i < 2 else .22, 30 * i, .9)
    block(14.4, y0, x1, 10.35)
    placed(5.0, y0, 180, cabinet, 1.1, .85, .36, None, 2); block(4.4, y0, 5.6, y0 + .40); oil_lamp(4.75, y0 + .18, .85, 30)
    smear((3.2, 10.0), (9.6, 9.7), .22, 4)
    for f, q, k in ((N, (-15, -2), 3), (S, (-15, -1), 5), (N, (2, 16), 7), (S, (1, 16), 9)):
        damp(f, *q, 9, k)
    for x, p in ((-11.6, 24), (-4.7, 20), (0, 26), (7.8, 0), (11.8, 24)):
        hung(x, 10.2, 2.08, roof(10.2), p)
    return room("willa_podziemie", (0, 10.7), (x0 - .4, y0 - .4, x1 + .4, b + .5), {
        "wpod_zachod": cam((-8.2, 10.45, 2.42), (-14.6, 10.05, .4), 62, (x0, y0, -9.7, y1)),
        "wpod_wino": cam((-11.0, 9.75, 2.42), (-4.2, 10.4, .4), 60, (-9.7, y0, -3.2, y1)),
        "wpod_schody": cam((4.6, 9.55, 2.42), (-1.2, 10.9, .5), 64, (-3.2, y0, 3.2, 12.0)),
        "wpod_kociol": cam((1.8, 10.75, 2.42), (8.6, 9.9, .4), 60, (3.2, y0, 9.7, y1)),
        "wpod_wschod": cam((8.2, 10.1, 2.42), (14.6, 10.2, .4), 62, (9.7, y0, x1, y1)),
    }, (0.017, 0.017, 0.017))


# --------------------------------------------------------------- winiarnia ---
def lying(x, y, z, c=(0.012, 0.03, 0.016), h=.27, clean=False):
    lathe((x, y, z), [(.036, 0), (.038, .01), (.038, h * .56), (.014, h * .74), (.013, h * .97), (.016, h)], flat(c, .10 if clean else .75, .05 if clean else .5, .3 if clean else .8), 12, (0, -1, 0))


def rack(L, fill, seed, clean=False, h=2.02, d=.36):
    """Regał na wino, przodem na południe. fill: jaka część miejsc jest zajęta."""
    rr, wd = random.Random(seed), planks((0.085, 0.056, 0.034), .14, "z", .5)
    nx, nz = max(2, round(L / .17)), 11
    for x in (-L / 2, L / 2, 0) if L > 1.6 else (-L / 2, L / 2):
        bx(x - .03, -d, 0, x + .03, 0, h, wd)
    for k in range(nz + 1):
        z = .10 + (h - .16) * k / nz
        for y in (-d + .02, -.06):
            bx(-L / 2, y - .018, z - .012, L / 2, y + .018, z + .012, timber(DARK, "x"))
    for i in range(1, nx):
        x = -L / 2 + L * i / nx
        bx(x - .010, -d + .004, .10, x + .010, -d + .03, h - .06, timber(DARK, "z"))
    for k in range(nz):
        for i in range(nx):
            x = -L / 2 + L * (i + .5) / nx
            if abs(x) > .06 and rr.random() < fill:
                lying(x, -.04, .10 + (h - .16) * k / nz + .055, (0.014, 0.035, 0.018) if clean or rr.random() < .6 else (0.045, 0.040, 0.035), .30, clean)


def winiarnia():
    """Puste regały i jeden, do którego ktoś wciąż dokłada."""
    begin()
    x0, x1, y0, y1 = -15.7, -2.4, 11.5, 20.1
    N, S, W, E = cellar_room(x0, x1, y0, y1, ("S", -9.0), (13.2, 15.0, 16.8, 18.6))
    for x, fill, k in ((-13.9, .05, 1), (-11.5, .12, 2), (-9.1, .02, 3), (-6.7, .08, 4), (-4.2, .10, 5)):
        placed(x, y1, 0, rack, 2.2, fill, k); block(x - 1.13, y1 - .40, x + 1.13, y1)
    placed(-12.0, 16.0, 0, rack, 2.4, .07, 146); placed(-12.0, 16.0, 180, rack, 2.4, .04, 160); block(-13.25, 15.62, -10.75, 16.38)        # dwa regały plecami do siebie
    kit.crate(-7.3, 16.6, 0, .7, 24); kit.crate(-7.15, 16.65, .7, .5, 41); block(-7.8, 16.1, -6.8, 17.1)
    placed(x1, 14.2, -90, rack, 2.2, .96, 8, True); block(x1 - .40, 13.07, x1, 15.33)                 # ten jest pełny i czysty
    for i, y in enumerate((16.9, 17.8, 18.7)):
        kit.barrel(x1 - .62, y, 0, .40, 1.0, 0)
    block(x1 - 1.15, 16.45, x1, 19.15)
    placed(-4.55, 14.3, 90, table_set, .9, .62, .76); block(-4.95, 13.8, -4.15, 14.8); rooms.chair(-4.6, 13.35, 188); block(-4.85, 13.1, -4.35, 13.6)
    bottle(-4.45, 14.45, .76); bottle(-4.72, 14.52, .76); bottle(-4.30, 14.05, .76, (0.05, 0.022, 0.008)); lathe((-4.6, 14.15, .76), [(.03, 0), (.006, .008), (.006, .07), (.034, .10), (.036, .17)], kit.glass(), 12); oil_lamp(-4.35, 14.62, .76, 40)
    for i in range(9):                 # butelki, które on już wypił
        bottle(-5.1 - .13 * (i % 3) - .05 * (i // 3), 13.2 - .14 * (i // 3), 0, (0.014, 0.035, 0.018))
    block(-5.6, 12.7, -4.95, 13.35)
    houses.shards(-9.6, 16.0, .5, 16, kit.glass(), 4); blood(-9.4, 16.1, .36, 9)
    kit.crate(-15.1, 12.15, 0, .85, 4); kit.crate(-14.3, 12.0, 0, .6, 18); block(x0, y0, -13.95, 12.65)
    damp(W, 12.5, 19.5, 9, 2); damp(S, -14, -3, 9, 3)
    hung(-9.0, 13.4, 1.98, H - .2, 26); lamp((-13.6, 14.0, 2.1), LAMP, 20, .3); lamp((-13.0, 18.2, 2.1), LAMP, 16, .3); hung(-9.2, 18.0, 1.98, H - .2, 22)
    return room("willa_winiarnia", (-9.0, 12.6), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wwin_drzwi": cam((-3.0, 12.0, 2.36), (-9.4, 13.4, .3), 62, (-10.4, y0, x1, 14.2)),
        "wwin_zachod": cam((-9.5, 12.0, 2.36), (-14.4, 15.4, .3), 66, (x0, y0, -10.4, 15.8)),
        "wwin_tyl": cam((-9.5, 19.5, 2.36), (-14.6, 17.4, .3), 66, (x0, 15.8, -10.4, y1)),
        "wwin_stol": cam((-8.6, 19.5, 2.36), (-4.9, 14.6, .3), 66, (-7.0, 14.2, x1, 17.4), (-10.4, 14.2, -7.0, 16.0)),
        "wwin_polnoc": cam((-5.9, 12.0, 2.36), (-7.9, 18.6, .3), 64, (-10.4, 16.0, -7.0, y1), (-7.0, 17.4, x1, y1)),
    }, (0.018, 0.017, 0.016))


# --------------------------------------------------------------- kotłownia ---
def boiler():
    """Kocioł na całą długość domu: walec na murowanej podstawie, z paleniskiem od południa. Środek przodu w (0, 0)."""
    ir, hot = metal((0.055, 0.050, 0.050), .7, .5), metal((0.085, 0.045, 0.030), .85, .5)
    bx(-.95, 0, 0, .95, 3.2, .55, BRICK())
    lathe((0, .05, 1.28), [(0, 0), (.50, .02), (.78, .10), (.84, .20), (.84, 3.0), (.70, 3.12), (0, 3.15)], ir, 32, (0, 1, 0))
    for y in (.30, 1.15, 2.05, 2.9):
        lathe((0, y, 1.28), [(.85, 0), (.865, .01), (.865, .09), (.85, .10)], hot, 32, (0, 1, 0))
        for i in range(20):
            t = 2 * math.pi * i / 20
            lathe((.865 * math.cos(t), y + .05, 1.28 + .865 * math.sin(t)), [(.022, 0), (.014, .014)], ir, 6, (math.cos(t), 0, math.sin(t)))
    bx(-.34, -.03, .88, .34, .08, 1.36, hot); bx(-.44, -.05, .98, -.34, .02, 1.04, ir); bx(-.44, -.05, 1.20, -.34, .02, 1.26, ir)
    bx(-.27, -.045, .94, .27, .0, 1.30, flat((0.010, 0.008, 0.008), .9))                                # palenisko, zimne
    moved(at(-.40, -.06, 62, .94), lambda: bx(-.30, -.03, 0, .30, .01, .38, hot))
    lathe((0, -.01, 1.72), [(.13, 0), (.13, .05), (.11, .055)], BRASS(), 20, (0, -1, 0)); lathe((0, -.062, 1.72), [(.11, 0), (0, .002)], flat((0.40, 0.38, 0.32), .6), 20, (0, -1, 0))
    rod((0, -.068, 1.72), (-.05, -.068, 1.65), .006, ir, 5)
    lathe((0, 2.5, 2.05), [(.20, 0), (.20, .70)], ir, 18)


def kotlownia():
    """Piec zgasł dawno. W popiele leżą listy, które nigdy nie wyszły z domu."""
    begin()
    x0, x1, y0, y1 = 2.4, 16.4, 11.5, 20.1
    N, S, W, E = cellar_room(x0, x1, y0, y1, ("S", 9.4), (13.2, 15.0, 16.8, 18.6))
    placed(7.2, 16.4, 0, boiler); block(6.2, 16.3, 8.2, 19.7)
    for p in (((6.6, 17.2, 2.0), (6.6, 17.2, 2.36), (x0 + .1, 17.2, 2.36)), ((7.8, 17.4, 2.0), (7.8, 17.4, 2.30), (x1 - .1, 17.4, 2.30)), ((7.2, 19.4, 1.4), (7.2, 19.95, 1.4), (7.2, 19.95, 2.38), (x1 - .1, 19.95, 2.38))):
        pipe(list(p), .06)
    ash = flat((0.16, 0.155, 0.15), .95, .9, .6)
    heap((7.1, 15.75, 0), .75, .16, ash, 3, .8); heap((7.7, 15.5, 0), .4, .08, ash, 6, .8)
    rr = random.Random(5)
    for i in range(12):                # niedopalone koperty
        x, y = 7.1 + rr.uniform(-.7, .8), 15.65 + rr.uniform(-.4, .35)
        box((x, y, .07 + .02 * (i % 4)), (rr.uniform(.08, .17), rr.uniform(.07, .12), .003), flat((0.40, 0.35, 0.25) if i % 3 else (0.05, 0.04, 0.035), .9, .2, .8), rr.uniform(0, 180), rr.uniform(-14, 14))
    coal = flat((0.014, 0.014, 0.015), .6, 1.0, .5)
    for a in ((14.9, 18.5, 1.5, 1.15, 3), (13.6, 19.1, 1.0, .6, 5)):
        heap((a[0], a[1], 0), a[2], a[3], coal, a[4], .95)
    block(12.9, 17.6, x1, y1)
    bx(12.55, 17.5, 0, 12.63, y1, .75, planks((0.085, 0.056, 0.034), .2, "x")); block(12.4, 17.4, 12.9, y1)
    rod((10.0, y1 - .5, 0), (10.15, y1 - .06, 1.35), .018, timber(OAK, "z")); box((9.99, y1 - .5, 0), (.28, .05, .32), metal((0.06, 0.06, 0.065), .7, .4), 5); block(9.7, y1 - .6, 10.4, y1)
    import road
    for u in (13.2, 14.0):
        road.apron(E, u, 1.75)
    placed(x1, 12.5, -90, cabinet, 1.3, .92, .46, None, 2); block(x1 - .52, 11.8, x1, 13.2); oil_lamp(x1 - .22, 12.2, .92, 40)
    placed(x0 + .34, 14.2, 90, table_set, 1.5, .62, .80); block(x0, 13.4, x0 + .66, 15.0)                       # warsztat palacza
    lathe((x0 + .30, 13.8, .80), [(.05, 0), (.06, .09), (.045, .10)], metal((0.10, 0.09, 0.08), .7), 12); beam((x0 + .2, 14.3, .83), (x0 + .45, 14.7, .83), .035, metal((0.08, 0.08, 0.085), .6))
    kit.barrel(3.0, 19.3, 0, .36, .95); kit.barrel(3.9, 19.45, 0, .34, .95); block(x0, 18.9, 4.35, y1)
    heap((11.6, 13.0, 0), .5, .10, ash, 9, .8)
    smear((9.3, 12.2), (7.8, 15.2), .26, 12)
    hung(9.4, 13.9, 1.98, H - .2, 28); hung(4.6, 17.9, 1.98, H - .2, 20); hung(11.2, 18.0, 1.98, H - .2, 20)
    well(E, 15.2, 0)
    return room("willa_kotlownia", (9.4, 12.6), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wkot_drzwi": cam((15.8, 12.0, 2.36), (9.2, 14.2, .3), 64, (8.0, y0, 13.4, 15.9)),
        "wkot_szafka": cam((9.5, 15.6, 2.36), (15.0, 12.6, .3), 64, (13.4, y0, x1, 15.9)),
        "wkot_piec": cam((2.9, 12.0, 2.36), (7.0, 15.7, .5), 64, (x0, y0, 8.0, 16.3)),
        "wkot_wegiel": cam((15.9, 15.9, 2.36), (10.0, 18.6, .4), 66, (8.2, 15.9, x1, y1)),
        "wkot_rury": cam((5.7, 19.6, 2.30), (3.9, 16.4, .3), 70, (x0, 16.3, 6.2, y1)),
    }, (0.018, 0.017, 0.016))


# ----------------------------------------------------------------- pralnia ---
def tub(r=.52, h=.46, water=True):
    """Drewniana balia na nóżkach z tarą."""
    wd, ir = planks((0.130, 0.090, 0.055), .1, "z"), IRON()
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        bx(r * .7 * math.cos(t) - .04, r * .7 * math.sin(t) - .04, 0, r * .7 * math.cos(t) + .04, r * .7 * math.sin(t) + .04, .36, timber(OAK, "z"))
    lathe((0, 0, .34), [(r * .84, 0), (r, h), (r - .035, h), (r * .80, .03), (0, .03)], wd, 26)
    for k in (.08, .34):
        lathe((0, 0, .34 + k), [(r * (.84 + .16 * k / h) + .012, 0), (r * (.84 + .16 * (k + .04) / h) + .012, .04)], ir, 26)
    if water:
        lathe((0, 0, .34 + h * .72), [(r * .94, 0), (0, .002)], flat((0.045, 0.022, 0.018), .08, .1, .3), 26)
        soft((.10, .05, .34 + h * .74), (.48, .40, .07), cloth((0.34, 0.31, 0.26)), 24, .03)
    box((-.20, -r * .62, .34 + h * .8), (.34, .03, .62), timber(OAK, "z"), 8, 0, 22)


def stain(x, a, b, seed):
    """Brunatna plama na prześcieradle, widoczna z obu stron."""
    rr = random.Random(seed)
    y, z, size, n = rr.uniform(a + .35, b - .35), rr.uniform(.95, 1.65), rr.uniform(.10, .26), 28
    w = [rr.uniform(0, 6.28) for _ in range(3)]
    def r(t):
        return size * (1 + .22 * math.sin(2 * t + w[0]) + .14 * math.sin(3 * t + w[1]) + .09 * math.sin(7 * t + w[2]))
    for k, c in ((1.0, (0.135, 0.075, 0.040)), (.72, (0.075, 0.030, 0.018))):
        for s in (-1, 1):
            mesh([(x + s * (.060 + .004 * (k < 1)), y + k * r(t) * math.cos(t), z + 1.25 * k * r(t) * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]], [tuple(range(n))], flat(c, .95, .3, .6))


def pralnia():
    """Te same prześcieradła prano co dzień. Plamy nie zeszły."""
    begin()
    x0, x1, y0, y1 = -15.7, -5.1, .3, 8.9
    N, S, W, E = cellar_room(x0, x1, y0, y1, ("N", -10.4), (1.9, 3.7, 5.5, 7.3))
    for u in (-13.4, -7.6):
        well(S, u, 30)
    for i, (x, y) in enumerate(((-14.7, 5.2), (-14.7, 3.5))):
        moved(at(x, y, 90), tub, .52, .46, True)
    block(x0, 2.9, -14.1, 5.8)
    moved(at(-15.1, 7.2, 90), mangle); block(x0, 6.6, -14.7, 7.85)
    # miedziany kocioł na murowanym palenisku
    bx(-15.6, .4, 0, -14.2, 1.8, .78, BRICK()); block(x0, y0, -14.15, 1.85); cop = metal((0.24, 0.10, 0.045), .55, .35)
    lathe((-14.9, 1.1, .70), [(.52, 0), (.56, .30), (.60, .32), (.56, .34), (.50, .30), (.40, .05), (0, .04)], cop, 28); bx(-14.21, .85, .16, -14.17, 1.35, .50, IRON())
    rod((-15.3, 1.3, 1.0), (-14.2, .7, 1.45), .018, timber(OAK, "x"))
    for i, (x, a, b) in enumerate(((-11.9, 1.0, 2.7), (-11.9, 2.9, 4.7), (-8.9, 1.0, 2.9), (-8.9, 3.1, 4.8))):        # prześcieradła na sznurach
        sheet_on_line(x, a, b, i + 3, .62, 1.98)
        for k in range(3):
            stain(x, a, b, 11 * i + k)
    for x in (-11.9, -8.9):
        rod((x, y0, 1.99), (x, 5.45, 1.99), .006, flat((0.24, 0.20, 0.13), .9), 5); rod((x, 5.4, 0), (x, 5.4, H - .2), .045, timber(DARK, "z")); block(x - .12, .7, x + .12, 5.5)
    placed(x1, 6.2, -90, cabinet, 1.7, 1.9, .5, None, 2); block(x1 - .56, 5.3, x1, 7.1); placed(x1 - .38, 3.2, -90, table_set, 1.7, .70, .82); block(x1 - .76, 2.3, x1, 4.1)
    soft((x1 - .36, 3.5, .90), (.52, .70, .16), cloth((0.38, 0.36, 0.31)), 0, .04); soft((x1 - .36, 3.5, 1.02), (.48, .66, .10), cloth((0.36, 0.33, 0.27)), 3, .03); oil_lamp(x1 - .3, 2.55, .82, 38)
    lathe((x1 - .32, 2.95, .82), [(.07, 0), (.07, .12), (.02, .14)], metal((0.09, 0.09, 0.095), .6), 12)
    for i, (x, y) in enumerate(((-6.0, 1.0), (-6.7, .8), (-12.9, 8.3), (-5.5, 7.55), (-6.15, 7.45))):
        basket(x, y, i + 2, i < 3); block(x - .32, y - .32, x + .32, y + .32)
    lathe((-10.4, 5.9, .002), [(.17, 0), (.17, .004), (0, .005)], metal((0.05, 0.05, 0.05), .8), 18); smear((-10.4, 5.8), (-10.4, 3.6), .20, 3); blood(-10.4, 5.9, .34, 4)
    damp(W, 1, 8, 7, 2); damp(E, 1, 8, 7, 3); damp(S, -15, -6, 9, 4)
    hung(-10.4, 6.5, 1.98, H - .2, 28); hung(-6.6, 4.4, 1.98, H - .2, 20); hung(-13.5, 4.2, 1.98, H - .2, 20)
    return room("willa_pralnia", (-10.4, 7.9), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wpra_drzwi": cam((-5.7, 8.4, 2.36), (-11.4, 6.7, .3), 64, (x0, 4.9, x1, y1)),
        "wpra_balie": cam((-12.35, 8.4, 2.36), (-14.1, 3.0, .3), 62, (x0, y0, -11.9, 4.9)),
        "wpra_srodek": cam((-10.4, .7, 2.36), (-10.4, 5.0, .4), 66, (-11.9, 2.0, -8.9, 4.9)),
        "wpra_okna": cam((-10.4, 8.4, 2.36), (-10.4, 2.4, .4), 58, (-11.9, y0, -8.9, 2.0)),
        "wpra_stol": cam((-8.5, 8.4, 2.36), (-6.7, 3.0, .3), 62, (-8.9, y0, x1, 4.9)),
    }, (0.018, 0.018, 0.019))


# --------------------------------------------------------------- spiżarnia ---
def spizarnia():
    """Zapasy i posłanie w kącie. Zasuwa jest po drugiej stronie drzwi."""
    begin()
    x0, x1, y0, y1 = -5.1, 5.1, .3, 8.9
    N, S, W, E = cellar_room(x0, x1, y0, y1, ("N", 0.0), (1.9, 3.7, 5.5, 7.3), wall=OLD())
    wd, rr = planks((0.095, 0.064, 0.040), .18, "x", .6), random.Random(7)
    def shelves(L, seed):
        r2 = random.Random(seed)
        for x in (-L / 2, 0, L / 2):
            bx(x - .035, -.40, 0, x + .035, 0, 2.0, timber(DARK, "z"))
        for z in (.30, .78, 1.26, 1.74):
            bx(-L / 2, -.40, z, L / 2, 0, z + .035, wd)
            x = -L / 2 + .14
            while x < L / 2 - .10:
                if abs(x) > .08 and r2.random() < .72:
                    r, h = r2.uniform(.050, .070), r2.uniform(.14, .22)
                    jar(x, -.20 + r2.uniform(-.06, .06), z + .035, r, h, flat(r2.choice(((0.10, 0.035, 0.022), (0.16, 0.13, 0.07), (0.055, 0.065, 0.030), (0.13, 0.055, 0.045))), .5, .4, .7))
                x += r2.uniform(.15, .24)
    for y, k in ((2.1, 1), (4.7, 2), (7.3, 3)):
        placed(x0, y, 90, shelves, 2.3, k)
    block(x0, .9, x0 + .46, 8.5)
    for y, k in ((2.1, 4), (4.7, 5)):
        placed(x1, y, -90, shelves, 2.3, k)
    block(x1 - .46, .9, x1, 5.9)
    for i in range(9):                 # sól
        kit.sack(-1.9 + .62 * (i % 4) + (.3 if i > 3 else 0), 1.0 + .10 * (i % 2), (0, .24, .47)[(i > 3) + (i > 6)], 12 * i, 1.0)
    heap((.9, 1.3, 0), .55, .14, flat((0.42, 0.41, 0.39), .8, .5, .3), 4, .9); block(-2.4, y0, .75, 1.55)
    kit.barrel(3.2, .95, 0, .40, 1.0); kit.barrel(2.3, .85, 0, .36, .95); block(1.9, y0, 3.7, 1.4); blood(2.9, 1.7, .36, 3)
    ir = IRON()                        # haki na belce
    for x in (-2.0, -1.3, 1.4, 2.1):
        sweep([(x, 3.7, H - .24), (x, 3.7, H - .44), (x + .05, 3.7, H - .51), (x + .10, 3.7, H - .44)], .012, .012, ir)
    for x, k in ((-1.3, 1), (2.1, 2)):
        houses.carcass(x + .05, 3.7, H - 1.12, .13, .62, k)
    placed(-1.3, 5.0, 90, table_set, 2.0, .80, .82); block(-1.75, 3.95, -.85, 6.05)                     # stół do peklowania
    heap((-1.25, 4.6, .82), .26, .07, flat((0.42, 0.41, 0.39), .8, .5, .3), 9, .9); lathe((-1.35, 5.6, .82), [(.11, 0), (.15, .10), (.16, .11), (.13, .10), (.09, .02)], metal((0.13, 0.13, 0.135), .6), 18)
    box((-1.15, 5.15, .825), (.07, .34, .006), metal((0.16, 0.16, 0.17), .3, .4), 24); box((-1.07, 4.96, .825), (.035, .13, .022), timber(DARK, "y"), 24); blood(-1.0, 5.0, .2, 8, .824)
    # ------------- posłanie, kubek i kreski na ścianie
    soft((4.2, 7.9, .07), (1.5, .78, .13), cloth((0.20, 0.17, 0.13)), 3, .05); soft((4.05, 7.9, .16), (1.1, .74, .06), cloth((0.085, 0.060, 0.050)), 8, .03); block(3.4, 7.5, x1, y1)
    lathe((3.25, 8.3, 0), [(.04, 0), (.045, .09), (.04, .09), (.036, .01)], metal((0.16, 0.16, 0.17), .6), 12); houses.plate(3.15, 7.95, 0, .10)
    for i in range(23):
        u = 6.75 + .05 * (i % 12) + .04 * ((i % 12) // 5)
        E.box(u, u + .010, 0, .004, .62 + .22 * (i // 12), .76 + .22 * (i // 12), flat((0.36, 0.34, 0.30), .9))
    for i in range(16):                # zadrapania na drzwiach, na wysokości dziecka
        u, z = -.28 + rr.uniform(-.10, .40), rr.uniform(.62, 1.02)
        sweep([N.p(u, .062, z), N.p(u + rr.uniform(-.02, .02), .062, z - rr.uniform(.12, .30))], .006, .003, flat((0.24, 0.17, 0.10), .9))
    damp(W, 1, 8, 6, 12); damp(S, -4, 4, 8, 13)
    hung(0, 6.2, 1.98, H - .2, 28); oil_lamp(x1 - .2, 5.95, 1.78, 0); hung(.4, 2.6, 1.98, H - .2, 18)
    return room("willa_spizarnia", (0, 7.9), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wspi_drzwi": cam((-4.3, 8.5, 2.36), (1.6, 6.2, .3), 66, (-2.2, 4.9, x1, y1)),
        "wspi_polki": cam((3.2, 6.1, 2.36), (-3.6, 7.0, .3), 62, (x0, 4.9, -2.2, y1)),
        "wspi_sol": cam((4.3, 5.9, 2.36), (-1.0, 1.9, .3), 66, (x0, y0, x1, 4.9)),
    }, (0.018, 0.017, 0.016))


# ------------------------------------------------------------ izba służby ---
def bell_board(f):
    """Tablica ośmiu dzwonków w dwóch rzędach. Same dzwonki są modelami w grze."""
    u, z, step, row = BOARD
    wd = planks((0.100, 0.060, 0.034), .18, "x", .5)
    a, b = u - 1.5 * step - .34, u + 1.5 * step + .34
    f.box(a, b, 0, .05, z - .22, z + row + .46, wd)
    for q in (z - .25, z + row + .44):
        f.box(a - .05, b + .05, 0, .09, q, q + .07, timber(DARK, "x"))
    for q in (a - .03, b - .02):
        f.box(q, q + .05, 0, .08, z - .22, z + row + .46, timber(DARK, "z"))
    tag, ink = flat((0.44, 0.40, 0.30), .8, .15, .4), flat((0.030, 0.018, 0.015), .8)
    for i, s in enumerate(LABELS):
        q, h = u + (1.5 - i % 4) * step, z + (row if i < 4 else 0)      # patrząc od strony pokoju, pierwszy dzwonek jest z lewej
        bell_spring(Face(f.side, f.c + (.05 if f.side == "N" else -.05)), q, h + .10)
        f.box(q - .22, q + .22, .05, .062, h - .16, h - .05, tag)
        kit.text(s, f.p(q, .064, h - .105), .088, ink, f.side, True, .002)
        sweep([f.p(q, .055, h + .32), f.p(q, .055, z + row + .44)], .006, .006, BRASS())
    for i in range(8):                 # druty spod sufitu
        q = u - .28 + .08 * i
        sweep([f.p(q, .05, z + row + .50), f.p(q, .05, H - .02)], .007, .007, metal((0.11, 0.085, 0.05), .7, .4))


def izba():
    """Tutaj kończą się wszystkie druty w domu."""
    begin()
    x0, x1, y0, y1 = 5.1, 16.4, .3, 8.9
    nook = (13.70, 14.30, 1.62, 0)
    N, S, W, E = cellar_room(x0, x1, y0, y1, ("N", 10.7), (1.9, 3.7, 5.5, 7.3), gaps=[nook])
    br = BRICK()
    bx(nook[0], y0 - .1, 0, nook[1], y0, 1.10, br); block(nook[0], y0 - .1, nook[1], y0); WALLS.append(houses.SOLID[-1])
    bx(nook[0] - .05, y0 - .45, 1.02, nook[1] + .05, y0 - .1, 1.10, br); bx(nook[0] - .05, y0 - .5, 1.05, nook[1] + .05, y0 - .42, 1.75, br)
    for a in (nook[0] - .08, nook[1]):
        bx(a, y0 - .45, 1.05, a + .08, y0 - .08, 1.75, br)
    bx(nook[0] - .05, y0 - .45, 1.62, nook[1] + .05, y0 - .08, 1.70, br)
    low = planks((0.105, 0.082, 0.056), .16, "z", .6)
    for f, a, b in ((N, x0, 10.1), (N, 11.3, x1), (S, x0, x1), (W, y0, y1), (E, y0, y1)):
        f.box(a, b, 0, .03, .0, .92, low); f.box(a, b, 0, .06, .90, .96, timber(DARK, "x" if f.side in "NS" else "y"))
    bell_board(S)
    # ------------- schowek: cegła, która nie jest cegłą
    import bpy
    def lid():
        bx(nook[0], y0 - .09, 1.10, nook[1], y0 + .006, 1.62, br)
    def opened():
        moved(at(nook[1] + .02, y0 + .02, -104), lambda: bx(-.60, -.05, 1.10, 0, .05, 1.62, br))
        lamp(((nook[0] + nook[1]) / 2, y0 + .05, 1.52), LAMP, 2.2, .03, export=False)      # medalion na poduszce jest modelem w grze, bo Marek go zabiera
        soft((14.0, y0 - .24, 1.125), (.40, .26, .05), cloth((0.10, 0.018, 0.020)), 4, .02)
    for make, tag in ((lid, "bez"), (opened, "stan")):
        before = set(bpy.data.objects)
        make()
        for o in set(bpy.data.objects) - before:
            o[tag] = [OTWARTY]
    # ------------- stół służby pod zachodnią ścianą, ławy, wieszaki
    placed(6.35, 4.6, 90, table_set, 3.4, .95, .78); block(5.86, 2.9, 6.84, 6.3)
    for x in (5.55, 7.15):
        bx(x - .15, 3.1, .42, x + .15, 6.1, .46, timber(OAK, "y")); bx(x - .12, 3.3, 0, x + .12, 3.38, .42, timber(OAK, "z")); bx(x - .12, 5.8, 0, x + .12, 5.88, .42, timber(OAK, "z"))
    block(5.1, 3.0, 7.34, 6.2)
    for i in range(5):                 # nakrycia, równo, dla pięciu osób
        houses.plate(6.35 + (.27 if i % 2 else -.27), 3.4 + .58 * i, .78, .11)
    oil_lamp(6.35, 5.9, .78, 42); lathe((6.3, 4.3, .78), [(.10, 0), (.13, .05), (.10, .13), (.07, .14)], metal((0.07, 0.07, 0.075), .7), 16)
    import road
    for u in (7.0, 7.6, 8.2):
        road.apron(N, u, 1.75)
    N.box(6.6, 8.6, 0, .04, 1.72, 1.80, timber(DARK, "x"))
    placed(x1, 6.6, -90, cabinet, 1.9, 2.0, .55, None, 3); block(x1 - .6, 5.6, x1, 7.6)
    moved(at(x1 - .5, 3.9, 0), iron_bed, 1.9, .8); block(x1 - .95, 1.95, x1, 3.95)
    soft((x1 - .5, 2.95, .50), (.76, 1.7, .07), cloth((0.075, 0.060, 0.050)), 0, .03)
    placed(5.1, 1.2, 90, cabinet, 1.1, .90, .45, None, 2); block(5.1, .6, 5.6, 1.8); oil_lamp(5.3, 1.2, .90, 0)
    bx(x1 - 1.3, 8.0, 0, x1, y1, .9, br); lathe((x1 - .65, 8.45, .9), [(.17, 0), (.17, 1.9)], metal((0.05, 0.05, 0.052), .7, .5), 16); bx(x1 - 1.0, 7.985, .3, x1 - .5, 8.0, .62, IRON()); block(x1 - 1.35, 7.95, x1, y1)
    sd = flat((0.20, 0.16, 0.10), .7, .3, .8)
    houses.frame(E, 4.7, 1.5, .34, .42, sd); houses.frame(W, 7.6, 1.5, .30, .36, sd)
    well(S, 7.6, 26)
    damp(W, 1, 8, 6, 22); damp(E, 1, 8, 6, 23); damp(N, 6, 16, 7, 24)
    blood(10.9, 5.0, .5, 31); smear((10.8, 8.0), (10.9, 5.2), .30, 33)
    hung(10.7, 6.3, 1.98, H - .2, 26); hung(10.7, 2.4, 2.06, H - .2, 30); lamp((14.0, 2.6, 2.0), LAMP, 9, .2)
    u, z, _, row = BOARD
    mid = z + row / 2 + .10
    return room("willa_izba", (10.7, 7.9), (x0 - .4, y0 - .6, x1 + .4, y1 + .4), {
        "wizb_drzwi": cam((5.7, .9, 2.36), (9.3, 6.9, .3), 68, (x0, 4.6, 12.2, y1)),
        "wizb_wschod": cam((8.2, 8.4, 2.36), (14.2, 4.6, .3), 66, (12.2, y0, x1, y1)),
        "wizb_tablica": cam((15.9, 7.7, 2.36), (9.6, 1.4, .5), 62, (x0, y0, 12.2, 4.6)),
        "wizb_dzwonki": dict(pos=(u, y0 + 2.05, mid + .03), at=(u, y0, mid), fov=60, zone=[], hold=[]),
        "wizb_plecy": dict(pos=(u - .46, y0 + .14, 1.66), at=(u + .05, 5.2, 1.22), fov=62, zone=[], hold=[]),
        "wizb_schowek": dict(pos=(13.72, y0 + 1.15, 1.72), at=(14.0, y0 - .15, 1.32), fov=46, zone=[], hold=[]),
        "wizb_medal": dict(pos=(13.72, y0 + 1.15, 1.72), at=(14.0, y0 - .15, 1.32), fov=46, zone=[], hold=[], stan=OTWARTY, fill=[((13.95, y0 + .45, 1.75), LAMP, 8)]),
        "wizb_tablica_otw": dict(pos=(15.9, 7.7, 2.36), at=(9.6, 1.4, .5), fov=62, zone=[], hold=[], stan=OTWARTY),
        "wizb_wschod_otw": dict(pos=(8.2, 8.4, 2.36), at=(14.2, 4.6, .3), fov=66, zone=[], hold=[], stan=OTWARTY),
    }, (0.019, 0.018, 0.017))


ROOMS = {"willa_podziemie": podziemie, "willa_winiarnia": winiarnia, "willa_kotlownia": kotlownia, "willa_pralnia": pralnia, "willa_spizarnia": spizarnia, "willa_izba": izba}
