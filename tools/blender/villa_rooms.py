"""Wielka willa (17), parter: pokoje za drzwiami. Środek domu, po którym krąży Niemy, jest w villa.py.

Współrzędne są te same, co na planie willi i w villa.py: (0, 0) to próg drzwi wejściowych. Każdy pokój ma w świecie własne miejsce (offset), więc ściany nie muszą do siebie pasować co do centymetra, ale na planie leżą dokładnie obok siebie.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import items
import kit
import rooms
import views
from houses import BRASS, blood, block, bottle, cabinet, cam, candles, frame, jar, oil_lamp, paper, placed, plate, smear, table_set, tin
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, material, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, sheet, soft, wallpaper
from town import shifted
from villa import T, WALLS, chequer, discard, floor_and_ceiling, later, prefab, rim, sconce, shrouded, side, stamp, tall_window, wheel

GOSCIE = 1      # stan sali balowej, w którym pod prześcieradłami ktoś siedzi
ZABRANA = 1     # stan gabinetu, w którym w gablocie nie ma już strzelby
OFF = {"willa_gabinet": (700, -150, 0), "willa_muzyczny": (700, -230, 0), "willa_balowa": (800, -150, 0), "willa_powozownia": (800, -230, 0), "willa_kuchnia": (600, -230, 0), "willa_galeria": (600, -310, 0), "willa_sluzba": (700, -310, 0)}


def begin():
    houses.SOLID.clear(); WALLS.clear()


def room(name, start, area, cameras, ambient=(0.022, 0.019, 0.019), fire=False):
    return dict(offset=OFF[name], area=area, map=(1110, 255), ambient=ambient, fire=fire, solid=list(houses.SOLID), start=start, occluders=list(WALLS), cameras=cameras)


def box_room(x0, x1, y0, y1, h, wall, wains, floor, ceiling, beams=(), axis="y", gaps=None, trim=None):
    """Cztery ściany z przejściami, podłoga i sufit. Zwraca ściany N, S, W, E zwrócone do środka."""
    g = gaps or {}
    f = dict(N=Face("S", y1), S=Face("N", y0), W=Face("E", x0), E=Face("W", x1))
    for k in "NSWE":
        a, b = (x0, x1) if k in "NS" else (y0, y1)
        side(f[k], a, b, h, wall, g.get(k, ()), wains, trim or timber(DARK, "z"))
    floor_and_ceiling(x0, x1, y0, y1, h, floor, ceiling, beams, axis)
    return f["N"], f["S"], f["W"], f["E"]


FLOOR = lambda ax="y": planks((0.115, 0.064, 0.036), .17, ax, .45)
CEIL = lambda ax="x": planks((0.085, 0.052, 0.030), .2, ax)
WAINS = lambda: planks((0.085, 0.046, 0.026), .16, "z", .5)


# ------------------------------------------------------------------- meble ---
def antlers(f, u, z, k=1.0, skull=True):
    """Poroże na tarczy."""
    bone, wd = flat((0.24, 0.19, 0.125), .7, .5, .6), timber((0.10, 0.055, 0.028), "z")
    d = Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0))
    lathe(f.p(u, 0, z), [(.17 * k, 0), (.17 * k, .018), (.14 * k, .032)], wd, 18, d)
    if skull:
        lathe(f.p(u, .03, z - .03 * k), [(.055 * k, 0), (.062 * k, .05 * k), (.045 * k, .12 * k), (.02 * k, .20 * k)], flat((0.30, 0.26, 0.19), .7), 12, (d + Vector((0, 0, -.9))).normalized())
    for s in (-1, 1):
        q = [(s * .04, .06, .05), (s * .15, .10, .14), (s * .27, .14, .30), (s * .30, .15, .50), (s * .24, .17, .68)]
        pts = [f.p(u + a * k, o * k + .02, z + c * k) for a, o, c in q]
        sweep(pts, .030 * k, .030 * k, bone)
        for i, (a, o, c) in ((1, (s * .17, .26, .28)), (2, (s * .17, .24, .44)), (2, (s * .40, .20, .42)), (3, (s * .42, .18, .62))):
            sweep([pts[i], f.p(u + a * k, o * k, z + c * k)], .020 * k, .020 * k, bone)


def gun_case(L=1.25, h=2.05):
    """Oszklona gablota myśliwego na klucz. W środku jedno miejsce na broń. Przodem na południe."""
    wd, dk = planks((0.11, 0.052, 0.026), .16, "z", .6), timber(DARK, "z")
    bx(-L / 2, -.02, .10, L / 2, 0, h, wd); bx(-L / 2, -.42, 0, L / 2, 0, .52, wd); bx(-L / 2 - .04, -.46, h, L / 2 + .04, 0, h + .09, timber(DARK, "x")); bx(-L / 2 - .02, -.44, .50, L / 2 + .02, 0, .55, timber(DARK, "x"))
    for s in (-1, 1):
        bx(s * L / 2, -.42, .55, s * (L / 2 - .05), 0, h, dk)
    bx(-.025, -.42, .55, .025, -.39, h, dk)
    for s in (-1, 1):
        bx(s * .03, -.405, .60, s * (L / 2 - .05), -.400, h - .05, pane())
        lathe((s * .10, -.43, .28), [(.010, 0), (.020, .014), (.010, .028)], BRASS(), 8, (0, -1, 0))
    bx(-L / 2 + .05, -.34, .86, L / 2 - .05, -.02, .88, cloth((0.045, 0.06, 0.04))); bx(-L / 2 + .05, -.10, 1.42, L / 2 - .05, -.02, 1.48, dk)
    bx(-.055, -.445, 1.10, .055, -.42, 1.24, BRASS()); bx(-.010, -.45, 1.14, .010, -.444, 1.19, flat((0.01, 0.01, 0.01)))
    for s in (-1, 1):                                       # kołki, na których leży broń, i dwa puste miejsca po innych
        for z in (1.05, 1.28, 1.72):
            rod((s * .36, -.02, z), (s * .36, -.13, z + .02), .012, BRASS(), 8)
    before = set(bpy.data.objects)
    items.rifle()                                           # strzelba myśliwska ojca, ta sama co w ekwipunku
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = Matrix.Translation((-.01, -.15, 1.30)) @ Matrix.Rotation(math.radians(-9), 4, "Y") @ Matrix.Scale(.355, 4) @ o.matrix_world
        o["bez"] = [ZABRANA]
    for tag in ("wgab_szyba", "wgab_szyba_po"):             # z bliska widać, co jest w środku
        for x in (-.45, .45):
            lamp((x, -.36, 1.80), LAMP, 9, .05, export=False)["tylko"] = tag


@kit.material
def pane(g):
    """Cienka szyba, przez którą widać, co jest za nią."""
    clear, shine = g.n("BsdfTransparent", {"Color": (.62, .66, .62, 1)}), g.n("BsdfGlossy", {"Color": (.5, .5, .5, 1), "Roughness": .06})
    mix = g.n("MixShader", {"Fac": .045, 1: clear.outputs[0], 2: shine.outputs[0]})
    g.t.links.new(mix.outputs[0], g.n("OutputMaterial").inputs[0])


def writing_desk():
    """Wielkie biurko ojca, siedzi się za nim od północy."""
    wd, dk = planks((0.11, 0.054, 0.027), .18, "x", .6), timber(DARK, "x")
    bx(-.95, -.48, .74, .95, .48, .80, dk); bx(-.90, -.44, .735, .90, .44, .745, wd)
    for s in (-1, 1):
        bx(s * .42, -.43, .05, s * .90, .43, .74, wd)
        for i in range(3):
            bx(s * .46, .43, .12 + i * .20, s * .86, .445, .29 + i * .20, timber(OAK, "x")); lathe((s * .66, .445, .205 + i * .20), [(.010, 0), (.018, .012), (.008, .024)], BRASS(), 8, (0, 1, 0))
    bx(-.42, -.43, .30, .42, -.40, .74, wd); bx(-.62, -.30, .801, .62, .30, .806, flat((0.030, 0.050, 0.034), .5, .1, .3))


def upright_piano():
    """Pianino z otwartą klapą, przodem na południe."""
    wd, dk = planks((0.060, 0.028, 0.018), .5, "x", .3), timber((0.050, 0.024, 0.015), "z")
    bx(-.76, -.38, .10, .76, 0, 1.28, wd); bx(-.80, -.42, 1.28, .80, .02, 1.33, timber((0.050, 0.024, 0.015), "x"))
    bx(-.76, -.66, .62, .76, -.36, .70, wd)                # stolik klawiatury
    for s in (-1, 1):
        bx(s * .76, -.68, .0, s * .69, -.36, .78, dk); sweep([(s * .72, -.64, .62), (s * .72, -.56, .35), (s * .72, -.62, .05)], .06, .06, dk)
        rod((s * .45, -.40, .96), (s * .45, -.52, .99), .010, BRASS()); lathe((s * .45, -.52, .99), [(.03, 0), (.012, .012), (.011, .09)], flat((0.55, 0.50, 0.38), .5), 8)
    bx(-.68, -.62, .70, .68, -.42, .715, flat((0.50, 0.46, 0.36), .35, .05, .2))
    for i in range(37):                                      # szpary między klawiszami i czarne klawisze
        x = -.68 + i * 1.36 / 36
        bx(x - .0012, -.622, .70, x + .0012, -.42, .7155, flat((0.05, 0.04, 0.03)))
        if i % 7 not in (0, 3) and i < 36:
            bx(x - .010, -.55, .715, x + .010, -.42, .728, flat((0.012, 0.011, 0.011), .25, .1, .2))
    bx(-.70, -.415, .72, .70, -.395, .95, wd)               # odchylona klapa
    bx(-.40, -.44, .98, .40, -.40, .995, dk)
    for s, r in ((-.13, -3), (.10, 4)):
        box((s, -.415, 1.0), (.21, .004, .28), flat((0.50, 0.47, 0.37), .9, .1, .25), 0, 8, r)
    for s in (-.07, .07):
        rod((s, -.40, .10), (s, -.50, .07), .012, BRASS(), 8)


def metronome(x, y, z):
    wd = timber((0.12, 0.055, 0.028), "z")
    v = [(x + a, y + b, z + c) for a, b, c in ((-.06, -.06, 0), (.06, -.06, 0), (.06, .06, 0), (-.06, .06, 0), (-.022, -.022, .22), (.022, -.022, .22), (.022, .022, .22), (-.022, .022, .22))]
    mesh(v, kit.BOX_F, wd, "metronom")
    rod((x, y - .058, z + .03), (x + .05, y - .040, z + .20), .003, BRASS(), 6); box((x + .034, y - .048, z + .135), (.022, .010, .022), BRASS())


def music_stand(x, y, rot):
    ir = IRON()
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    p = lambda a, b, c: tuple(M @ Vector((a, b, c)))
    rod(p(0, 0, .25), p(0, 0, 1.05), .011, ir, 8)
    for a in (90, 210, 330):
        rod(p(0, 0, .28), p(.26 * math.cos(math.radians(a)), .26 * math.sin(math.radians(a)), .01), .008, ir, 6)
    for s in (-.2, 0, .2):
        rod(p(s, -.04, 1.02), p(s, .06, 1.36), .005, ir, 6)
    rod(p(-.23, -.05, 1.03), p(.23, -.05, 1.03), .008, ir, 6); rod(p(-.23, .06, 1.36), p(.23, .06, 1.36), .005, ir, 6)


def cello():
    """Wiolonczela oparta o ścianę za nią."""
    wd, dk = flat((0.13, 0.050, 0.022), .3, .2, .6), flat((0.015, 0.012, 0.010), .35)
    prof = [(.20, .10), (.225, .22), (.19, .36), (.145, .46), (.15, .54), (.175, .66), (.15, .78), (.05, .84)]
    v, n = [], len(prof)
    for o in (0, .11):
        v += [(-w, -o, z) for w, z in prof] + [(w, -o, z) for w, z in reversed(prof)]
    k = 2 * n
    ob = mesh(v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], wd, "pudlo")
    beam((0, -.12, .52), (0, -.12, 1.26), .035, dk, .03); lathe((0, -.10, 1.26), [(.02, 0), (.035, .04), (.02, .09)], wd, 10); bx(-.05, -.15, .42, .05, -.115, .47, wd); rod((0, -.05, 0), (0, -.05, .12), .008, IRON(), 6)
    for s in (-.012, -.004, .004, .012):
        rod((s, -.14, .30), (s, -.14, 1.28), .0015, BRASS(), 4)


def guest(h=1.0, seed=0):
    """Ktoś siedzi na krześle pod prześcieradłem: głowa, barki, kolana. Przodem na południe."""
    def z(x, y):
        head = 1.30 - 7.0 * max(0, math.hypot(x, y - .02) - .085)
        torso = 1.06 - .9 * max(0, abs(x) - .10) - 5.0 * max(0, abs(x) - .23) - 4.5 * max(0, abs(y - .04) - .12)
        lap = .60 - 5.0 * max(0, abs(x) - .22) - 5.0 * max(0, -.44 - y) - 6.0 * max(0, y - .26)
        return max(.02 + .05 * abs(math.sin(math.atan2(y, x) * 7 + seed)) * (abs(x) < .42), head * h, torso * h, lap)
    sheet(-.50, -.72, .50, .50, z, cloth((0.36, 0.34, 0.29)), seed, .014, 46, .008)


def covered_chair(seed=0):
    shrouded(.46, .46, .50, seed, 1.0)


def automobile():
    """Czarny samochód ojca z końca lat trzydziestych, przodem na południe (w stronę -y)."""
    bk, ch, gl, ty = flat((0.012, 0.012, 0.014), .22, .25, .5), metal((0.34, 0.33, 0.31), .45, .35), flat((0.010, 0.012, 0.013), .08, .05, .2), flat((0.012, 0.012, 0.012), .9, .4, .4)

    def loft(rows, mat, n=12, name="blacha"):
        """rows: (y, pół szerokości dołem, górą, dół, góra, zaokrąglenie)"""
        v, m = [], 0
        for y, wb, wt, z0, z1, r in rows:
            ring = [(-wb, z0), (-wb, z0 + (z1 - z0) * .45), (-wt, z1 - r)] + [(-wt + r * (1 - math.cos(math.pi / 2 * i / 4)), z1 - r + r * math.sin(math.pi / 2 * i / 4)) for i in range(1, 5)]
            ring += [(-x, z) for x, z in reversed(ring)]
            m = len(ring)
            v += [(x, y, z) for x, z in ring]
        f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(rows) - 1) for j in range(m - 1)]
        f += [tuple(range(m)), tuple(range((len(rows) - 1) * m, len(rows) * m))]
        o = mesh(v, f, mat, name, True)
        o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(38)
        return o
    loft([(-2.00, .26, .22, .42, 1.02, .12), (-1.86, .31, .27, .40, 1.10, .15), (-1.30, .40, .35, .40, 1.14, .16), (-.70, .52, .46, .40, 1.16, .14), (-.62, .60, .55, .38, 1.16, .10)], bk)     # maska
    loft([(-.64, .68, .62, .36, 1.10, .06), (-.2, .74, .70, .34, 1.12, .06), (1.0, .74, .70, .34, 1.12, .06), (1.55, .68, .60, .38, 1.06, .20), (1.98, .56, .42, .46, .88, .22)], bk)                 # kadłub
    loft([(-.56, .60, .58, 1.08, 1.12, .02), (-.26, .62, .53, 1.08, 1.62, .10), (.30, .64, .55, 1.08, 1.70, .14), (.95, .63, .52, 1.08, 1.66, .18), (1.48, .55, .36, 1.04, 1.20, .10)], bk)           # kabina
    for s in (-1, 1):       # szyby
        for a, b in ((-.18, .36), (.44, .92)):
            mesh([(s * .655, a, 1.17), (s * .655, b, 1.17), (s * .600, b - .03, 1.54), (s * .600, a + .05, 1.54)], [(0, 1, 2, 3)], gl)
        bx(s * .735, .32, .74, s * .765, .46, .77, ch); rod((s * .745, -.60, .80), (s * .745, 1.0, .80), .008, ch, 6)
    mesh([(-.53, -.585, 1.17), (.53, -.585, 1.17), (.47, -.31, 1.55), (-.47, -.31, 1.55)], [(0, 1, 2, 3)], gl)
    bx(-.012, -.60, 1.14, .012, -.30, 1.58, bk)
    for i in range(9):      # krata chłodnicy
        x = -.18 + i * .045
        beam((x, -2.02, .50), (x * .9, -1.995, 1.00), .014, ch, .014)
    sweep([(-.24, -2.0, .46), (-.22, -1.98, .98), (0, -1.95, 1.10), (.22, -1.98, .98), (.24, -2.0, .46)], .03, .04, ch, (0, 1, 0))
    lathe((0, -1.90, 1.13), [(.03, 0), (.02, .03), (.035, .06), (.01, .11)], ch, 10)
    for s in (-1, 1):
        for y, back in ((-1.38, 0), (1.32, 1)):       # koła i błotniki
            lathe((s * .66, y, .33), [(.20, -.075), (.31, -.075), (.335, -.05), (.335, .05), (.31, .075), (.20, .075)], ty, 24, (s, 0, 0))
            lathe((s * .66, y, .33), [(.0, -.05), (.20, -.05), (.20, .05), (.17, .055), (.08, .07), (.03, .085), (0, .09)], ch, 20, (s, 0, 0))
            pts = [(s * .68, y + .47 * math.cos(a), .30 + .45 * math.sin(a)) for a in [math.radians(t) for t in range(176 if back else 200, 8 if back else -2, -12)]]
            sweep(pts, .30, .035, bk, (s, 0, 0))
        sweep([(s * .70, -.92, .30), (s * .72, .0, .28), (s * .72, .86, .30)], .24, .035, bk)      # stopień
        lathe((s * .42, -1.72, .88), [(.02, 0), (.10, .03), (.125, .12), (.13, .20), (.118, .215)], ch, 18, (0, -1, 0)); lathe((s * .42, -1.935, .88), [(.117, 0), (.10, .015), (0, .025)], kit.glass(), 18, (0, -1, 0)); rod((s * .42, -1.66, .84), (s * .30, -1.55, .80), .018, ch)
        lathe((s * .48, 1.99, .62), [(.04, 0), (.045, .03), (.02, .05)], flat((0.12, 0.008, 0.008), .2), 12, (0, 1, 0))
    for y in (-2.12, 2.10):
        sweep([(-.72, y * .96, .40), (-.5, y, .40), (.5, y, .40), (.72, y * .96, .40)], .03, .09, ch)
        for s in (-1, 1):
            rod((s * .3, y, .40), (s * .3, y * .88, .42), .018, IRON())
    bx(-.26, -2.155, .34, .26, -2.14, .46, flat((0.35, 0.33, 0.27), .6)); kit.text("KR 1717", (0, -2.157, .40), .075, flat((0.02, 0.02, 0.02)), "S", True, .003)


def hide(f, u, z, w, h, c, seed=0):
    """Wyprawiona skóra rozpięta na ścianie."""
    rr = random.Random(seed)
    n, v = 28, []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = .78 + .22 * abs(math.cos(2 * a)) ** 3 + rr.uniform(-.05, .05)
        v.append(f.p(u + w / 2 * r * math.cos(a), .022 + .012 * rr.random(), z + h / 2 * r * math.sin(a)))
    mesh([f.p(u, .03, z)] + v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], flat(c, .95, .8, .7), "skora")


def jaw_trap(x, y, z, r=.17, rot=0):
    """Wnyki: rozwarte szczęki i łańcuch."""
    ir = metal((0.060, 0.040, 0.028), .8, .6)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    p = lambda a, b, c: tuple(M @ Vector((a, b, c)))
    for s in (-1, 1):
        q = [(r * math.cos(t), s * (.03 + r * math.sin(t)), .02) for t in [math.pi * i / 10 for i in range(11)]]
        sweep([p(*e) for e in q], .014, .014, ir)
        for i in range(1, 10):
            a, b, c = q[i]
            lathe(p(a, b, c), [(.012, 0), (.001, .045)], ir, 5)
    beam(p(-r - .10, 0, .012), p(r + .10, 0, .012), .03, ir, .012); lathe(p(0, 0, .012), [(.045, 0), (.045, .008)], ir, 14)


def kitchen_range(L=1.9):
    """Kuchnia węglowa z okapem, przodem na południe."""
    ir, br = metal((0.040, 0.038, 0.040), .7, .5), kit.brick((0.15, 0.065, 0.045), (0.09, 0.04, 0.03), size=.8)
    bx(-L / 2, -.78, 0, L / 2, 0, .80, br); bx(-L / 2 - .04, -.82, .80, L / 2 + .04, 0, .86, ir)
    for k, (x, hot) in enumerate(((-.62, True), (0, False), (.60, False))):
        bx(x - .22, -.80, .30, x + .22, -.775, .68, ir); bx(x - .12, -.82, .62, x + .12, -.80, .64, BRASS())
    for s in (-.52, 0, .52):
        for y in (-.60, -.24):
            lathe((s, y, .86), [(.14, 0), (.14, .006), (.03, .008), (.03, .016), (0, .016)], ir, 18)
    rod((-L / 2, -.86, .76), (L / 2, -.86, .76), .014, BRASS(), 8)
    v = [(-L / 2 - .1, -.9, 1.95), (L / 2 + .1, -.9, 1.95), (L / 2 + .1, 0, 1.95), (-L / 2 - .1, 0, 1.95), (-.35, -.35, 2.7), (.35, -.35, 2.7), (.35, 0, 2.7), (-.35, 0, 2.7)]
    mesh(v, kit.BOX_F, kit.plaster((0.13, 0.115, 0.095), (0.07, 0.06, 0.05), .6), "okap"); bx(-.35, -.35, 2.7, .35, 0, 4.0, br)


def pot(x, y, z, r, h, c=(0.12, 0.05, 0.025), lid=True):
    m = metal(c, .55, .4)
    lathe((x, y, z), [(r * .95, 0), (r, .01), (r, h), (r * 1.05, h + .008)] + ([(r * .9, h + .03), (.02, h + .045), (.03, h + .07), (0, h + .075)] if lid else []), m, 18)
    for s in (-1, 1):
        sweep([(x + s * r, y - .03, z + h * .75), (x + s * (r + .04), y, z + h * .75), (x + s * r, y + .03, z + h * .75)], .010, .010, IRON())


def iron_bed(L=1.95, W=.85):
    """Łóżko służącej: głowa na północy, środek w (0, 0)."""
    before = set(bpy.data.objects)
    rooms.bed(0, 0, L, W)
    bpy.context.view_layer.update()
    M = Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Translation((-L / 2, -W / 2, 0))
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def planter(x0, y0, x1, y1, h=.55, seed=0, tall=1.0):
    """Murowana donica z uschniętymi roślinami."""
    rr, st, soil = random.Random(seed), kit.brick((0.14, 0.075, 0.055), (0.08, 0.045, 0.035), size=.8), flat((0.030, 0.021, 0.014), .95, .9, .7)
    bx(x0, y0, 0, x1, y1, h, st); bx(x0 - .04, y0 - .04, h, x1 + .04, y1 + .04, h + .05, kit.stone((0.20, 0.19, 0.17), .6, False)); bx(x0 + .10, y0 + .10, h + .02, x1 - .10, y1 - .10, h + .065, soil)
    dry, leaf = flat((0.060, 0.042, 0.024), .9, .7, .6), flat((0.085, 0.060, 0.026), .9, .6, .8)
    for i in range(max(2, int((x1 - x0) * (y1 - y0) * 2.2))):
        x, y, H = rr.uniform(x0 + .18, x1 - .18), rr.uniform(y0 + .18, y1 - .18), rr.uniform(.7, 1.9) * tall
        lean = (rr.uniform(-.35, .35), rr.uniform(-.35, .35))
        pts = [(x + lean[0] * t * t, y + lean[1] * t * t, h + .05 + H * t) for t in (0, .3, .6, .85, 1)]
        sweep(pts, .022, .022, dry)
        for j in range(rr.randrange(4, 9)):
            t = rr.uniform(.35, 1)
            a, l = rr.uniform(0, 6.28), rr.uniform(.18, .42)
            q = Vector((x + lean[0] * t * t, y + lean[1] * t * t, h + .05 + H * t))
            d = Vector((math.cos(a), math.sin(a), 0))
            e = Vector((-d.y, d.x, 0)) * .05
            m, tip = q + d * l * .55 + Vector((0, 0, .03)), q + d * l + Vector((0, 0, -rr.uniform(.08, .26)))
            mesh([q, m - e, tip, m + e], [(0, 1, 2), (0, 2, 3)], leaf, "lisc")
    block(x0, y0, x1, y1)


def glass_wall(f, a, b, h, step=1.05, sill=.55, gaps=(), base=None):
    """Ściana z żelaznych ram na murowanym cokole. Szyb nie ma w modelu, żeby mapa głębi sięgała ogrodu. Przeszkodą jest cała, ale nie zasłania widoku."""
    ir, st = metal((0.050, 0.060, 0.054), .6, .5), base or kit.brick((0.14, 0.075, 0.055), (0.08, 0.045, 0.035), size=.8)
    at = a
    for g0, g1 in list(gaps) + [(b, b)]:
        if g0 > at:
            f.box(at, g0, -T, 0, 0, sill, st); f.box(at, g0, -T - .03, .05, sill, sill + .05, kit.stone((0.20, 0.19, 0.17), .6, False))
            p, q = f.p(at, -T, 0), f.p(g0, 0, 0)
            block(p[0], p[1], q[0], q[1])
            n = max(1, round((g0 - at) / step))
            for i in range(n + 1):
                u = at + (g0 - at) * i / n
                f.box(u - .03, u + .03, -.07, 0, sill, h, ir)
            for i in range(n):
                u = at + (g0 - at) * (i + .5) / n
                f.box(u - .011, u + .011, -.05, -.02, sill, h, ir)
            for z in (sill + (h - sill) * .36, sill + (h - sill) * .70, h - .05):
                f.box(at, g0, -.06, -.01, z, z + .035, ir)
        at = g1


# ---------------------------------------------------------------- gabinet ---
def gabinet():
    """Gabinet ojca: trofea, biurko i gablota. Zamknięty na klucz."""
    begin()
    x0, x1, y0, y1, h = -24.6, -15.8, -1.4, 7.0, 3.9
    wall, panel = wallpaper((0.072, 0.050, 0.030), (0.092, 0.066, 0.040)), planks((0.075, 0.038, 0.021), .22, "z", .5)
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, panel, FLOOR("x"), CEIL("y"), (-22.4, -20.2, -18.0), "y")
    rooms.door(E, 3.4, 1.0, 2.15)
    for u in (-22.5, -18.1):
        tall_window(S, u, .95, 1.2, 2.3, (0.050, 0.030, 0.020), 50)
    tall_window(W, .6, .95, 1.1, 2.3, (0.050, 0.030, 0.020), 18)
    X, Y = -20.6, 3.3
    houses.rug(X, Y - .2, 4.2, 3.2, (0.075, 0.030, 0.020))
    placed(X, Y, 180, writing_desk); block(X - 1.0, Y - .55, X + 1.0, Y + .55)
    placed(X, Y - 1.15, 180, rooms.armchair, 0, 0, 0); block(X - .45, Y - 1.6, X + .45, Y - .75)
    lathe((X - .62, Y + .1, .80), [(.09, 0), (.08, .015), (.018, .03), (.016, .30), (.03, .32)], BRASS(), 16); lathe((X - .62, Y + .1, 1.07), [(.15, 0), (.13, .06), (.05, .12)], glow((0.30, 0.16, 0.04), 1.8), 18); lamp((X - .62, Y + .1, 1.04), LAMP, 52, .08)
    for i, (a, b, r) in enumerate(((.10, .02, 4), (.16, -.06, -11), (.42, .10, 30), (-.20, -.10, -4))):
        paper(X + a, Y + b, .808 + i * .003, r)
    bottle(X + .78, Y + .25, .80, (0.05, 0.022, 0.01)); lathe((X + .66, Y + .16, .80), [(.032, 0), (.034, .09)], kit.glass(), 12)
    placed(-18.1, y1, 0, gun_case); block(-18.8, y1 - .46, -17.4, y1)
    placed(-22.3, y1, 0, houses.fireplace, 1.5, 1.15, False, (0.09, 0.075, 0.065), h); block(-23.3, y1 - 1.05, -21.3, y1)
    for f, u, z, k in ((N, -22.3, 2.55, 1.25), (N, -20.2, 2.2, .9), (E, 1.2, 2.25, 1.0), (E, 5.6, 2.25, .9), (W, 4.4, 2.25, 1.1), (S, -20.3, 2.35, 1.1)):
        antlers(f, u, z, k)
    hide(W, 2.7, 1.9, 1.2, 1.5, (0.060, 0.040, 0.024), 3)
    bear = flat((0.040, 0.026, 0.016), .95, .9, .6)     # skóra niedźwiedzia na podłodze
    rr = random.Random(5)
    v = [(-22.3 + (1.15 + .35 * abs(math.cos(2 * a)) ** 3 + rr.uniform(-.06, .06)) * math.cos(a) * .9, 5.15 + (.85 + .3 * abs(math.cos(2 * a)) ** 3) * math.sin(a) * .85, .035) for a in [2 * math.pi * i / 34 for i in range(34)]]
    mesh([(-22.3, 5.15, .05)] + v, [(0, i + 1, (i + 1) % 34 + 1) for i in range(34)], bear, "niedzwiedz")
    cases = prefab(rooms.bookcase, -.95, .95, 0, 2.12, .32, 41)
    stamp(cases, x1, -.25, -90, 0, None, 1.3)
    discard(cases); block(x1 - .36, -1.25, x1, .72)
    placed(x0, 4.5, 90, cabinet, 1.5, .95, .46, None, 2); block(x0, 3.7, x0 + .52, 5.3); oil_lamp(x0 + .24, 4.9, .95, 30); bottle(x0 + .25, 4.1, .95); bottle(x0 + .2, 4.22, .95, (0.05, 0.022, 0.01))
    for x, y, r in ((-16.6, 1.9, -30), ):
        paper(x, y, .004, r)
    sconce(N, -19.3, 1.9, 16, False); sconce(E, 1.95, 1.9, 14, False)
    return room("willa_gabinet", (-16.4, 3.4), (-25, -2, -15.4, 7.4), {
        "wgab_biurko": cam((-16.1, -1.05, 3.4), (-21.71, 3.39, .5), 62, (-24.6, -1.4, -18.6, 7.0)),
        "wgab_gablota": cam((-24.2, 6.4, 3.4), (-17.2, 2.4, .5), 60, (-18.6, -1.4, -15.7, 7.0)),
        "wgab_szyba": dict(pos=(-18.45, 4.95, 1.55), at=(-18.08, 7.0, 1.28), fov=44, zone=[], hold=[]),
        "wgab_szyba_po": dict(pos=(-18.45, 4.95, 1.55), at=(-18.08, 7.0, 1.28), fov=44, zone=[], hold=[], stan=ZABRANA),
    }, (0.022, 0.019, 0.016), True)


# --------------------------------------------------------- pokój muzyczny ---
def muzyczny():
    """Pianino pod oknami i krzesła ustawione dla słuchaczy, których nie ma."""
    begin()
    x0, x1, y0, y1, h = -24.6, -15.8, 7.2, 14.3, 3.9
    wall = wallpaper((0.085, 0.060, 0.075), (0.108, 0.078, 0.092))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("y"), CEIL("x"), (8.9, 10.75, 12.6), "x")
    rooms.door(E, 10.7, 1.0, 2.15)
    for u in (8.55, 12.95):
        tall_window(W, u, .95, 1.2, 2.35, (0.060, 0.034, 0.050), 50)
    P = (x0 + .02, 10.75)
    placed(*P, 90, upright_piano); block(x0, 9.9, x0 + .72, 11.6)
    metronome(x0 + .22, 11.25, 1.33)
    lathe((x0 + 1.18, 10.75, 0), [(.20, 0), (.05, .05), (.03, .40), (.05, .44)], timber(DARK, "z"), 12); lathe((x0 + 1.18, 10.75, .44), [(.19, 0), (.20, .03), (.17, .07), (.01, .075)], cloth((0.085, 0.020, 0.024)), 18); block(x0 + .98, 10.55, x0 + 1.38, 10.95)
    houses.rug(-20.0, 10.75, 4.4, 4.2, (0.070, 0.026, 0.044))
    chair, rr = prefab(rooms.chair, 0, 0, 0), random.Random(3)
    for i in range(3):
        for j in range(4):
            x, y = -20.9 + i * 1.15, 9.0 + j * .78 + (.34 if j > 1 else 0)
            if (i, j) == (1, 2):
                stamp(chair, x + .2, y + .1, 20, .21, ("Y", 90))
            else:
                stamp(chair, x, y, -90 + rr.uniform(-5, 5))
    discard(chair)
    block(-21.25, 8.65, -18.25, 10.1); block(-21.25, 10.6, -18.25, 12.05)
    music_stand(-23.0, 8.9, 120); block(-23.2, 8.7, -22.8, 9.1); music_stand(-22.6, 12.9, 60); block(-22.8, 12.7, -22.4, 13.1)
    placed(-23.9, y1 - .10, 8, cello); block(-24.2, y1 - .35, -23.6, y1)
    placed(-21.4, y1, 0, cabinet, 1.5, .95, .44, None, 2); block(-22.2, y1 - .5, -20.6, y1)
    horn, br = Vector((-21.4, y1 - .24, 1.13)), metal((0.16, 0.11, 0.045), .5, .4)         # gramofon
    bx(-21.58, y1 - .42, .95, -21.22, y1 - .08, 1.10, timber(OAK, "x")); lathe((-21.44, y1 - .26, 1.10), [(.14, 0), (.14, .008)], flat((0.01, 0.01, 0.01), .3), 20); sweep([(-21.28, y1 - .14, 1.10), (-21.26, y1 - .12, 1.30), (-21.34, y1 - .18, 1.42)], .03, .03, br); lathe((-21.34, y1 - .18, 1.42), [(.02, 0), (.05, .10), (.12, .22), (.26, .32)], br, 18, (-.25, -1, .45))
    placed(-18.0, y1, 0, houses.sofa); block(-19.05, y1 - .9, -16.95, y1)
    old = flat((0.085, 0.07, 0.05), .6, .4, .9)
    for f, u, z, w, q in ((N, -19.9, 1.6, .5, .66), (N, -17.0, 1.7, .62, .8), (S, -22.8, 1.55, .9, .68), (S, -20.2, 1.55, .6, .78), (S, -17.6, 1.55, .9, .68), (E, 12.7, 1.5, .56, .74)):
        frame(f, u, z, w, q, old)
    for i in range(16):
        paper(rr.uniform(-23.8, -16.6), rr.uniform(7.7, 13.2), .004, rr.uniform(0, 180))
    sconce(S, -21.5, 1.95, 10); sconce(S, -18.9, 1.95, 0); sconce(E, 8.6, 1.95, 12); sconce(N, -22.9, 1.95, 0)
    placed(-19.2, 10.5, 0, houses.chandelier, 2.75, 6, .5, 0)
    lamp((-19.2, 10.5, 3.2), LAMP, 20, .3)
    return room("willa_muzyczny", (-16.4, 10.7), (-25, 6.8, -15.4, 14.7), {
        "wmuz_drzwi": cam((-24.2, 7.55, 3.4), (-18.2, 11.4, .5), 62, (-21.4, 7.2, -15.7, 14.3)),
        "wmuz_pianino": cam((-16.2, 7.6, 3.35), (-23.2, 11.2, .6), 54, (-24.6, 7.2, -21.4, 14.3)),
    }, (0.024, 0.019, 0.020))


# ------------------------------------------------------------- sala balowa ---
def balowa():
    """Sala wysoka na dwa piętra. Meble pod prześcieradłami, zgaszony żyrandol, wytarty parkiet."""
    begin()
    x0, x1, y0, y1, h = 17.7, 43.5, 3.7, 17.0, 7.6
    wall, floor = kit.plaster((0.125, 0.118, 0.098), (0.080, 0.066, 0.050), .55), chequer((0.120, 0.070, 0.038), (0.078, 0.042, 0.023), .9)
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), floor, kit.plaster((0.10, 0.094, 0.080), (0.06, 0.05, 0.04), .5), [x0 + 4.3 * k for k in range(1, 6)], "y")
    rooms.door(W, 6.6, 1.5, 2.35); W.box(6.58, 6.62, .03, .06, 0, 2.35, timber(DARK, "z"))
    rooms.door(N, 30.0, 1.5, 2.35); N.box(29.98, 30.02, .03, .06, 0, 2.35, timber(DARK, "z"))
    red = (0.090, 0.020, 0.022)
    win = (20.3, 24.4, 28.5, 32.7, 36.8, 40.9)
    for u in win:
        rooms.window(S, u, .8, 1.5, 4.9, red); lamp((u, y0 + .5, 3.4), COLD, 46, .6)
    for u in (7.2, 10.35, 13.5):
        rooms.window(E, u, .8, 1.5, 4.9, red); lamp((x1 - .5, u, 3.4), COLD, 30, .6)
    tr = kit.stone((0.20, 0.185, 0.155), 1.2, False)
    for f, pts in ((S, [(a + b) / 2 for a, b in zip(win, win[1:])]), (N, [(a + b) / 2 for a, b in zip(win, win[1:])])):
        for u in pts:       # pilastry
            f.box(u - .28, u + .28, 0, .14, 0, .5, tr); f.box(u - .22, u + .22, 0, .10, .5, 6.5, tr); f.box(u - .30, u + .30, 0, .16, 6.5, 6.85, tr)
    for f, a, b in ((N, x0, x1), (S, x0, x1), (W, y0, y1), (E, y0, y1)):
        f.box(a, b, 0, .14, 6.85, 7.10, tr)
    dim = metal((0.10, 0.105, 0.11), .35, .25)
    for u in win:       # ślepe lustra naprzeciw okien
        if abs(u - 30.0) > 1.9:
            N.box(u - .85, u + .85, 0, .05, 1.15, 5.4, timber((0.20, 0.14, 0.05), "z")); N.box(u - .75, u + .75, .05, .056, 1.25, 5.3, dim)
            sconce(N, u - 1.25, 2.1, 0)
    for k, x in enumerate((25.0, 36.0)):        # żyrandole: jeden wisi, drugi ktoś opuścił na podłogę
        z = 4.6 if k else .55
        before = set(bpy.data.objects)
        houses.chandelier(0, 10, 1.05, 0); houses.chandelier(.55, 6, .6, 0)
        for i in range(40):
            a, r = i * 2.4, .25 + .8 * (i % 5) / 5
            lathe((r * math.cos(a), r * math.sin(a), -.10 - .03 * (i % 4)), [(.002, .10), (.014, .05), (.001, 0)], kit.glass(), 6)
        bpy.context.view_layer.update()
        M = Matrix.Translation((x, 10.4, z)) @ (Matrix.Rotation(math.radians(9), 4, "Y") if not k else Matrix())
        for o in set(bpy.data.objects) - before:
            o.matrix_world = M @ o.matrix_world
        rod((x, 10.4, z + 1.5), (x, 10.4, h), .012, IRON(), 6)
    block(24.0, 9.4, 26.0, 11.4)
    # goście: dwa rzędy krzeseł wzdłuż ściany z lustrami
    seats = [(21.0 + i * 1.02, 15.9) for i in range(6)] + [(32.2 + i * 1.02, 15.9) for i in range(8)]
    empty = [prefab(covered_chair, k) for k in (1, 2, 3)]
    alive = [prefab(guest, .98 + .05 * k, k * 2.1) for k in range(3)]
    for i, (x, y) in enumerate(seats):
        for parts, tag in ((empty, "bez"), (alive, "stan")):
            before = set(bpy.data.objects)
            stamp(parts[i % 3], x, y, 4 * math.sin(i * 3.1))
            for o in set(bpy.data.objects) - before:
                o[tag] = GOSCIE
    discard(*empty, *alive)
    block(20.4, 15.4, 26.8, 16.6); block(31.6, 15.4, 40.0, 16.6)
    # reszta mebli
    for x, y, rot, L, D, top, seed, back in ((38.4, 7.0, 20, 2.0, 1.1, .80, 4, None), (41.6, 12.6, -90, 2.1, .75, .50, 6, 1.05), (33.4, 5.5, 180, 1.9, .70, .46, 8, .95), (22.0, 5.4, 176, 1.5, .70, .48, 9, 1.0), (28.9, 12.6, -24, 1.2, 1.2, .78, 11, None)):
        placed(x, y, rot, shrouded, L, D, top, seed, back)
        r = math.radians(rot)
        a, b = abs(L / 2 * math.cos(r)) + abs(D / 2 * math.sin(r)) + .12, abs(L / 2 * math.sin(r)) + abs(D / 2 * math.cos(r)) + .12
        block(x - a, y - b, x + a, y + b)
    placed(40.6, 9.6, -60, shrouded, 1.55, 2.0, 1.0, 13); block(39.5, 8.5, 41.7, 10.7)        # fortepian
    kit.crate(18.6, 15.9, 0, .62, 8)
    block(18.2, 15.5, 19.0, 16.3)
    rr = random.Random(12)
    for i in range(24):
        paper(rr.uniform(18.5, 42.5), rr.uniform(4.6, 14.6), .004, rr.uniform(0, 180))
    oil_lamp(19.1, y0 + .25, .95, 0)
    sconce(W, 8.6, 2.0, 15); sconce(W, 4.6, 2.0, 0); sconce(N, 31.3, 2.1, 16); sconce(E, 15.6, 2.0, 0)
    return room("willa_balowa", (18.6, 6.6), (17.3, 3.3, 43.9, 17.4), later({
        "wbal_drzwi": cam((26.6, 4.05, 4.4), (19.4, 9.4, .6), 58, (17.6, 3.7, 23.0, 17.0)),
        "wbal_zachod": cam((18.1, 16.4, 4.9), (27.39, 10.0, .5), 56, (23.0, 3.7, 29.2, 17.0)),
        "wbal_srodek": cam((23.0, 5.0, 4.9), (33.0, 10.6, .4), 58, (29.2, 3.7, 35.0, 17.0)),
        "wbal_wschod": cam((29.2, 5.0, 4.9), (39.8, 10.4, .4), 58, (35.0, 3.7, 43.5, 17.0)),
    }, GOSCIE, "wbal_zachod", "wbal_srodek", "wbal_wschod"), (0.022, 0.022, 0.025))


# -------------------------------------------------------------- powozownia ---
def cartwheel(r=.5, n=12):
    """Drewniane koło powozu z żelazną obręczą. Leży na boku, środkiem w (0, 0, 0)."""
    wd, ir = timber((0.13, 0.045, 0.030), "x"), IRON()
    ring = lambda q, w, h, m: sweep([(q * math.cos(2 * math.pi * i / 28), q * math.sin(2 * math.pi * i / 28), 0) for i in range(28)], w, h, m, (0, 0, 1), closed=True)
    ring(r - .012, .07, .024, ir); ring(r - .052, .065, .062, wd)
    for i in range(n):
        a = 2 * math.pi * i / n
        rod((.07 * math.cos(a), .07 * math.sin(a), 0), ((r - .07) * math.cos(a), (r - .07) * math.sin(a), 0), .019, wd, 8)
    lathe((0, 0, -.10), [(.05, 0), (.085, .03), (.095, .10), (.085, .17), (.05, .20), (.035, .20), (.035, .24), (0, .25)], wd, 16)
    lathe((0, 0, .09), [(.062, 0), (.062, .03), (.045, .04)], ir, 16)


def leaning(x, y, rot, r, tilt):
    """Koło oparte górą o coś, co stoi po jego północnej stronie, gdy rot to 0. Dół stoi na podłodze w (x, y)."""
    a = math.radians(90 - tilt)
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation((0, r, .035))


def powozownia():
    """Samochód ojca, skóry i wnyki na ścianach, zaryglowana brama."""
    begin()
    x0, x1, y0, y1, h = 16.7, 43.5, 17.2, 27.3, 4.3
    brick = kit.brick((0.155, 0.072, 0.050), (0.10, 0.045, 0.032))
    N, S, W, E = box_room(x0, x1, y0, y1, h, brick, None, kit.stone((0.125, 0.118, 0.105), 1.5, False), planks((0.080, 0.055, 0.035), .24, "x"), [x0 + 2.98 * k for k in range(1, 9)], "y")
    rooms.door(S, 30.0, 1.5, 2.35); S.box(29.98, 30.02, .03, .06, 0, 2.35, timber(DARK, "z"))
    for x in (22.6, 31.6, 37.6):      # słupy pod belkami
        bx(x - .14, 22.1, 0, x + .14, 22.38, h, timber((0.095, 0.062, 0.038), "z")); block(x - .14, 22.1, x + .14, 22.38)
        for s in (-1, 1):
            beam((x, 22.24, h - .85), (x, 22.24 + s * .8, h - .1), .11, timber((0.095, 0.062, 0.038), "y"))
    gate, ir = planks((0.125, 0.082, 0.050), .24, "z", .8), IRON()
    for c in (26.6, ):        # brama na podjazd od ogrodu
        for s in (-1, 1):
            N.box(c + s * .02, c + s * 1.75, 0, .09, .02, 3.1, gate)
            N.beam(c + s * .15, .35, c + s * 1.65, 2.8, .16, timber((0.11, 0.07, 0.042), "x"), .12)
            for z in (.5, 2.5):
                N.box(c + s * .35, c + s * 1.78, .09, .105, z, z + .09, ir)
        N.box(c - 1.95, c + 1.95, .12, .26, 1.28, 1.48, timber((0.095, 0.060, 0.036), "x"))
        for s in (-1.5, -.4, .4, 1.5):
            N.box(c + s - .05, c + s + .05, .09, .30, 1.22, 1.54, ir)
        for i in range(30):
            heap(N.p(c - 1.7 + i * .117, .22, 0), .10, .035, kit.salt(), i, .8)
    for u in (34.0, 40.3):
        houses.boards(N, u, 1.5, 1.1, 1.3, int(u)); lamp((u, y1 - .4, 2.2), COLD, 40, .3)
    rooms.window(E, 22.2, 1.5, 1.2, 1.3, (0.05, 0.045, 0.035)); lamp((x1 - .4, 22.2, 2.2), COLD, 40, .3)
    placed(26.6, 21.6, 180, automobile); block(25.75, 19.5, 27.45, 23.8)
    oil = flat((0.006, 0.006, 0.007), .08, .05, .3)
    for x, y, r in ((28.3, 23.0, .24), (35.0, 20.4, .5)):
        lathe((x, y, .003), [(0, 0), (r, 0)], oil, 20)
    # warsztat na wschodzie
    top = planks((0.13, 0.085, 0.05), .2, "x")
    bx(37.5, y0 + .02, .82, 42.2, y0 + .80, .90, top)
    for x in (37.6, 39.8, 42.0):
        bx(x, y0 + .06, 0, x + .1, y0 + .74, .82, timber(OAK, "z"))
    block(37.5, y0, 42.2, y0 + .82)
    lathe((38.2, y0 + .55, .90), [(.09, 0), (.06, .06), (.10, .12), (.10, .18)], ir, 10); bx(38.05, y0 + .42, 1.06, 38.35, y0 + .68, 1.16, ir); oil_lamp(40.9, y0 + .3, .90, 30)
    for i, (x, r) in enumerate(((39.0, 20), (39.5, -40), (40.2, 70), (41.6, 10))):
        rod((x, y0 + .35, .92), (x + .22 * math.cos(math.radians(r)), y0 + .35 + .22 * math.sin(math.radians(r)), .92), .014, ir); box((x, y0 + .35, .90), (.06, .04, .05), ir, r)
    bottle(39.9, y0 + .2, .90, (0.05, 0.022, 0.01)); bottle(40.02, y0 + .28, .90)
    for u in (38.0, 38.5, 39.1, 39.7, 40.4, 41.1, 41.7):      # narzędzia na ścianie
        rod(S.p(u, .05, 1.55), S.p(u + .03, .05, 2.05), .014, timber(OAK, "z")); S.box(u - .07, u + .11, .03, .07, 2.02, 2.12, ir)
    # trofea: skóry na ścianie zachodniej i południowej, wnyki na stole
    for u, z, w, q, c, k in ((19.2, 2.2, 1.5, 1.9, (0.058, 0.040, 0.024), 1), (21.6, 2.3, 1.2, 1.6, (0.085, 0.062, 0.040), 2), (23.7, 2.2, 1.3, 1.7, (0.045, 0.030, 0.020), 3)):
        hide(S, u, z, w, q, c, k)
    for u, z, w, q, c, k in ((20.0, 2.3, 1.6, 1.9, (0.070, 0.050, 0.030), 4), (23.6, 2.3, 1.3, 1.6, (0.040, 0.028, 0.019), 5)):
        hide(W, u, z, w, q, c, k)
    antlers(W, 21.8, 2.6, 1.3); antlers(S, 32.6, 2.4, 1.1); antlers(S, 34.6, 2.5, 1.2)
    bx(18.2, 24.4, .78, 21.0, 25.6, .85, top)
    for x in (18.3, 20.85):
        for y in (24.5, 25.45):
            bx(x - .05, y - .05, 0, x + .05, y + .05, .78, timber(OAK, "z"))
    block(18.1, 24.3, 21.1, 25.7)
    for x, y, r in ((18.8, 25.0, 20), (19.6, 24.9, -35), (20.4, 25.15, 5)):
        jaw_trap(x, y, .85, .17, r)
    for i in range(4):
        rod(W.p(25.9 + i * .3, .05, 2.5), W.p(25.9 + i * .3, .10, 2.5), .01, ir); jaw = [W.p(25.9 + i * .3 + .12 * math.cos(t), .08, 2.28 + .15 * math.sin(t)) for t in [2 * math.pi * j / 14 for j in range(14)]]; sweep(jaw, .014, .014, ir, closed=True)
    blood(19.6, 23.7, .5, 31); smear((19.9, 23.5), (23.4, 20.3), .30, 8)
    # graty
    for x, y, l in ((42.6, 26.4, None), (41.9, 26.7, None), (42.7, 25.6, None)):
        kit.barrel(x, y, 0, .32, .95, l)
    block(41.5, 25.2, x1, y1)
    for x, y, z, s, r in ((32.9, 26.5, 0, .9, 5), (33.8, 26.6, 0, .75, -12), (33.0, 26.5, .9, .7, 22), (35.6, 26.6, 0, .9, 8)):
        kit.crate(x, y, z, s, r)
    block(32.3, 25.9, 36.2, y1)
    ty = flat((0.012, 0.012, 0.012), .9, .4, .4)
    for k, (x, y, z) in enumerate(((23.2, 18.3, 0), (23.25, 18.32, .2), (23.15, 18.28, .4))):
        lathe((x, y, z), [(.22, .0), (.34, .02), (.36, .10), (.34, .18), (.22, .20)], ty, 22)
    block(22.8, 17.9, 23.6, 18.7)
    kit.sack(17.4, 18.0, 0, 10); kit.sack(17.5, 18.7, 0, -20); kit.sack(17.45, 18.3, .24, 30); block(x0, 17.3, 18.0, 19.1)
    bx(34.9, 19.3, .28, 37.1, 20.8, .34, top)      # rozebrany powóz bez kół, na klockach
    for x in (35.15, 36.85):
        bx(x - .10, 19.25, .14, x + .10, 20.85, .28, timber(OAK, "y"))
        for y in (19.45, 20.65):
            bx(x - .17, y - .14, 0, x + .17, y + .14, .14, timber(DARK, "x"))
    for s in (19.35, 20.75):
        bx(34.9, s - .03, .34, 37.1, s + .03, .78, planks((0.10, 0.030, 0.022), .2, "x"))
    shifted(leaning(36.45, 21.20, 180, .50, 24), cartwheel); shifted(leaning(35.45, 21.17, 184, .50, 23), cartwheel)   # dwa koła oparte o burtę
    shifted(Matrix.Translation((37.72, 20.15, .035)), cartwheel); shifted(Matrix.Translation((37.62, 20.05, .135)) @ Matrix.Rotation(math.radians(5), 4, "Y"), cartwheel, .46)   # a dwa leżą jedno na drugim
    block(34.6, 19.0, 38.3, 21.45)
    placed(24.3, 24.6, 0, houses.hanging_lamp, 0, 0, 3.0, h, 210); placed(33.6, 23.6, 0, houses.hanging_lamp, 0, 0, 3.0, h, 60); placed(39.3, 21.6, 0, houses.hanging_lamp, 0, 0, 3.0, h, 150); placed(29.6, 20.0, 0, houses.hanging_lamp, 0, 0, 3.0, h, 130); lamp((18.6, 21.0, 3.2), LAMP, 70, .3)
    return room("willa_powozownia", (30.0, 18.2), (16.3, 16.8, 43.9, 27.7), {
        "wpow_drzwi": cam((34.6, 26.9, 3.8), (29.68, 22.12, .5), 70, (27.6, 17.2, 33.8, 27.3)),
        "wpow_auto": cam((31.3, 26.6, 3.9), (24.2, 21.6, .4), 62, (22.4, 17.2, 27.6, 27.3)),
        "wpow_zachod": cam((24.6, 17.7, 3.75), (18.93, 22.13, .5), 62, (16.7, 17.2, 22.4, 27.3)),
        "wpow_wschod": cam((30.6, 26.8, 3.9), (38.6, 21.4, .4), 60, (33.8, 17.2, 39.0, 27.3), (39.0, 24.9, 43.5, 27.3)),
        "wpow_warsztat": cam((43.1, 26.9, 3.85), (40.0, 20.2, .5), 62, (39.0, 17.2, 43.5, 24.9)),
    }, (0.026, 0.023, 0.020))


# ----------------------------------------------------------------- kuchnia ---
def kuchnia():
    """Kuchnia: drzwi do jadalni zabite od tamtej strony, drugie prowadzą na galerię."""
    begin()
    x0, x1, y0, y1, h = 8.2, 16.3, 14.5, 25.7, 3.7
    lime, tile = kit.plaster((0.20, 0.195, 0.165), (0.115, 0.090, 0.062), .62), chequer((0.170, 0.160, 0.140), (0.085, 0.045, 0.036), .42)
    N, S, W, E = box_room(x0, x1, y0, y1, h, lime, flat((0.11, 0.125, 0.110), .35, .2, .5), tile, kit.plaster((0.12, 0.11, 0.09), (0.07, 0.06, 0.05), .5), (17.3, 20.1, 22.9), "x")
    rooms.door(W, 18.5, 1.0, 2.15); rooms.door(W, 24.6, .98, 2.10)
    for u in (10.6, 13.9):
        rooms.window(N, u, 1.15, 1.2, 1.5, (0.14, 0.13, 0.11)); lamp((u, y1 - .4, 2.0), COLD, 34, .35)
    placed(x1, 20.1, -90, kitchen_range, 2.3); block(x1 - .9, 18.9, x1, 21.3)
    pot(x1 - .35, 19.6, .87, .15, .22); pot(x1 - .58, 20.1, .87, .11, .13); pot(x1 - .30, 20.6, .87, .17, .28, (0.09, 0.09, 0.095))
    bx(11.0, 18.1, .80, 13.2, 21.4, .88, planks((0.16, 0.115, 0.075), .22, "y")); bx(11.15, 18.25, .68, 13.05, 21.25, .80, timber(OAK, "y"))
    for x in (11.15, 13.05):
        for y in (18.25, 21.25):
            bx(x - .05, y - .05, 0, x + .05, y + .05, .70, timber(OAK, "z"))
    block(10.95, 18.05, 13.25, 21.45)
    meat, bone = flat((0.15, 0.022, 0.020), .35, .7, .6), flat((0.30, 0.26, 0.19), .7)
    soft((12.2, 19.1, .88), (.62, .40, .14), meat, 14, .06); soft((11.7, 19.6, .88), (.30, .24, .09), meat, -30, .04); rod((12.45, 19.25, .97), (12.7, 19.45, 1.0), .018, bone); blood(12.1, 19.3, .42, 3, .884)
    bx(11.4, 18.85, .881, 11.44, 19.12, .92, timber(DARK, "y")); mesh([(11.40, 19.12, .884), (11.46, 19.12, .884), (11.50, 19.40, .884), (11.40, 19.42, .884)], [(0, 1, 2, 3)], metal((0.3, 0.3, 0.3), .2, .3))
    for k, (x, y, r, q) in enumerate(((12.5, 20.6, .15, .12), (11.6, 20.9, .12, .09), (12.0, 20.5, .09, .16))):
        lathe((x, y, .88), [(r * .6, 0), (r, q), (r * .96, q), (r * .55, .012)], flat((0.34, 0.32, 0.27), .4, .2, .4), 16)
    jar(11.35, 18.45, .88, .07, .20, kit.salt()); jar(11.55, 18.38, .88, .06, .17, flat((0.10, 0.03, 0.02), .5))
    # zlew pod oknami
    st = kit.stone((0.16, 0.155, 0.145), .8, False)
    bx(9.9, y1 - .62, 0, 14.9, y1, .80, planks((0.13, 0.095, 0.062), .18, "z", .7)); bx(9.86, y1 - .66, .80, 14.94, y1, .86, st); bx(11.7, y1 - .56, .84, 12.8, y1 - .12, .865, flat((0.03, 0.03, 0.03), .4)); block(9.86, y1 - .66, 14.94, y1)
    sweep([(12.25, y1 - .05, .86), (12.25, y1 - .05, 1.15), (12.25, y1 - .18, 1.20), (12.25, y1 - .25, 1.10)], .022, .022, BRASS())
    for i, x in enumerate((10.2, 10.45, 10.7, 13.3, 13.55, 14.4)):
        plate(x, y1 - .32, .862, .13) if i % 2 else lathe((x, y1 - .35, .86), [(.06, 0), (.11, .08), (.105, .08)], flat((0.33, 0.31, 0.26), .4, .2, .4), 14)
    # półki z garnkami na zachodzie i kredens na południu
    for z in (1.35, 1.80):
        W.box(20.0, 23.3, 0, .30, z, z + .04, timber(OAK, "y"))
    rr = random.Random(8)
    for z in (1.39, 1.84):
        for i in range(8):
            u = 20.25 + i * .40
            if rr.random() < .8:
                if rr.random() < .5:
                    jar(x0 + .15, u, z, .07, rr.uniform(.16, .24), kit.salt() if rr.random() < .6 else flat((0.09, 0.05, 0.02), .6))
                else:
                    pot(x0 + .16, u, z, .10, .15)
    placed(x0, 21.65, 90, cabinet, 3.2, .92, .50, None, 4); block(x0, 20.0, x0 + .56, 23.3)
    placed(12.2, y0, 180, cabinet, 2.6, 1.0, .5, None, 3); block(10.8, y0, 13.6, y0 + .55)
    for z in (1.5, 1.95, 2.4):
        S.box(10.95, 13.45, 0, .26, z, z + .035, timber(OAK, "x"))
        for i in range(9):
            if rr.random() < .7:
                x = 11.1 + i * .27
                if rr.random() < .5:
                    lathe(S.p(x, .05, z + .035), [(.0, 0), (.10, 0), (.115, .012)], flat((0.36, 0.34, 0.29), .35, .2, .4), 16, (0, 1, .15))
                else:
                    tin(x, y0 + .13, z + .035, .05, rr.uniform(.09, .15), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    kit.sack(15.5, 15.2, 0, 15); kit.sack(15.6, 16.0, 0, -10); kit.sack(15.5, 15.6, .24, 40); kit.barrel(14.7, 15.0, 0, .3, .85); block(14.4, y0, x1, 16.4)
    kit.crate(9.0, 15.2, 0, .7, 10); block(8.6, y0, 9.4, 15.6)
    ir = IRON()      # patelnie na ścianie obok pieca
    rod(E.p(21.9, .07, 2.05), E.p(24.6, .07, 2.05), .014, ir)
    for i in range(6):
        u = 22.1 + i * .46
        rod(E.p(u, .07, 2.05), E.p(u, .05, 1.74), .008, ir, 6); lathe(E.p(u, .02, 1.62 - .03 * (i % 3)), [(0, 0), (.11 + .02 * (i % 3), 0), (.13 + .02 * (i % 3), .045)], metal((0.13, 0.055, 0.028) if i % 2 else (0.05, 0.05, 0.055), .5, .4), 18, (-1, 0, 0))
    placed(12.1, 16.7, 0, houses.hanging_lamp, 0, 0, 2.55, h, 36)
    lamp((x1 - 1.3, 20.1, 1.2), LAMP, 8, .3); oil_lamp(13.0, 18.35, .88, 22)
    smear((9.3, 17.9), (11.0, 23.8), .30, 12); blood(10.4, 23.3, .34, 15)
    return room("willa_kuchnia", (9.0, 18.5), (7.8, 14.1, 16.7, 26.1), {
        "wkuch_drzwi": cam((15.9, 14.9, 3.3), (9.8, 19.4, .5), 62, (8.1, 14.5, 13.4, 20.2)),
        "wkuch_zlew": cam((8.6, 15.0, 3.3), (13.0, 22.4, .4), 62, (8.1, 20.2, 16.3, 25.7)),
        "wkuch_piec": cam((8.6, 25.3, 3.3), (14.9, 17.4, .5), 56, (13.4, 14.5, 16.3, 20.2)),
    }, (0.022, 0.020, 0.017), True)


# ------------------------------------------------- galeria, oranżeria i schody ---
def garden():
    """Ogród za szybami: naprawdę stoi za nimi, więc kamery widzą go między ramami, a huśtawka może się tam poruszać."""
    grass = kit.ground()
    bx(-60, 33.9, -.30, 50, 62, -.12, grass); bx(-60, 25.9, -.30, -13.9, 33.9, -.12, grass); bx(-1.1, 25.9, -.30, 50, 33.9, -.12, grass)
    for x, y, h, s in ((-17.5, 38.0, 7.5, 4), (9.6, 39.5, 8.5, 9), (-5.0, 43.0, 9.0, 13), (15.0, 34.5, 6.5, 21), (-22.0, 31.0, 6.0, 5)):
        kit.dead_tree(x, y, h, s)
    rr = random.Random(6)
    for i in range(240):
        x, y = rr.uniform(-22, 18), rr.uniform(26.6, 46)
        if not (-14.6 < x < -.4 and y < 34.6) and math.hypot(x - 3.5, y - 32.5) > 1.3:
            kit.tuft(x, y, -.12, rr.uniform(.6, 1.3), "grass", i)
    wd = timber((0.14, 0.11, 0.08), "z")       # rama huśtawki. Siedzisko i liny porusza gra
    for s in (-1, 1):
        for d in (-1, 1):
            beam((3.5 + s * 1.15, 32.5, 2.55), (3.5 + s * 1.35, 32.5 + d * .95, -.15), .10, wd)
    beam((3.5 - 1.35, 32.5, 2.60), (3.5 + 1.35, 32.5, 2.60), .11, timber((0.14, 0.11, 0.08), "x"))
    heap((3.5, 32.5, -.13), .75, .03, flat((0.040, 0.030, 0.020), .95, .8), 3, .6)
    path = rooms.os.path.join(rooms.VIEWS, "willa_N.png")
    far = rooms.night(path, "N", None) if rooms.os.path.exists(path) else rooms.night()
    mesh([(-60, 60, -2), (50, 60, -2), (50, 60, 34), (-60, 60, 34)], [(0, 1, 2, 3)], far, "dal")
    dusk = glow((0.060, 0.085, 0.120), .10)
    mesh([(-58, 20, -2), (-58, 60, -2), (-58, 60, 34), (-58, 20, 34)], [(0, 1, 2, 3)], dusk, "dal"); mesh([(48, 20, -2), (48, 60, -2), (48, 60, 34), (48, 20, 34)], [(0, 1, 2, 3)], dusk, "dal")
    for x, y, e in ((4.0, 37.0, 2200), (-18.5, 35.0, 1700), (-7.5, 41.0, 1700), (12.0, 31.0, 1000)):
        lamp((x, y, 9.5), COLD, e, 1.6)


def galeria():
    begin()
    x0, x1, y0, y1, h = -19.8, 8.0, 23.5, 25.7, 3.5
    lime, tile = kit.plaster((0.150, 0.155, 0.135), (0.095, 0.078, 0.055), .6), chequer((0.150, 0.145, 0.130), (0.060, 0.062, 0.060), .42)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    wains, ceil = flat((0.060, 0.082, 0.070), .45, .2, .5), planks((0.100, 0.085, 0.062), .18, "x")
    side(S, x0, x1, h, lime, (), wains); side(E, y0, y1, h, lime, (), wains)
    side(W, y0, y1, h, lime, [(23.75, 25.45, 2.45, 0)], wains, timber(DARK, "z"))
    floor_and_ceiling(x0, x1, y0, y1, h, tile, ceil, [x0 + 2.14 * k for k in range(1, 13)])
    glass_wall(N, x0, x1, h, 1.0, .55, [(-8.35, -6.65)])
    N.box(-8.45, -6.55, -.10, .06, 2.45, 2.60, IRON())
    rooms.door(S, -17.0, .98, 2.10); rooms.door(E, 24.6, .98, 2.10)
    for u in (-11.6, -8.2, -4.8, -1.4, 2.0, 5.4):       # okna jadalni, za którymi pali się świeca
        S.box(u - .6, u + .6, 0, .012, .85, 3.10, glow((0.55, 0.26, 0.08), .05 if abs(u + 3) > 4 else .12)); fr = timber(DARK, "z")
        for a, b, c, d in ((-.70, -.6, .77, 3.18), (.6, .70, .77, 3.18), (-.6, .6, .77, .85), (-.6, .6, 3.10, 3.18), (-.02, .02, .85, 3.10), (-.6, .6, 1.62, 1.65), (-.6, .6, 2.38, 2.41)):
            S.box(u + a, u + b, 0, .07, c, d, fr)
    import road
    for u in (-15.4, -14.75, -14.1):
        road.apron(S, u, 1.75)
    placed(-13.2, y0 + .02, 180, cabinet, .9, .9, .40, None, 2); block(-13.7, y0, -12.7, y0 + .44)
    bx(-10.6, y0 + .02, .42, -9.2, y0 + .34, .47, timber(OAK, "x"))
    for x in (-10.5, -9.3):
        bx(x - .03, y0 + .04, 0, x + .03, y0 + .32, .42, timber(OAK, "z"))
    block(-10.65, y0, -9.15, y0 + .36)
    for i, x in enumerate((-10.3, -10.0, -9.6)):
        soft((x, y0 + .18, .0), (.11, .27, .11), flat((0.04, 0.026, 0.018), .6), 6 * i, .04)
    rod((-6.4, y0 + .12, 0), (-6.3, y0 + .05, 1.45), .013, timber(OAK, "z")); lathe((-6.42, y0 + .13, 0), [(.10, 0), (.04, .16), (.015, .20)], flat((0.14, 0.11, 0.055), .95, .8), 10)
    lathe((-5.9, y0 + .22, 0), [(.11, 0), (.15, .26), (.155, .27)], metal((0.10, 0.10, 0.11), .5), 14); block(-6.5, y0, -5.7, y0 + .4)
    placed(.4, y0 + .02, 180, cabinet, 1.2, .9, .40, None, 2); block(-.3, y0, 1.1, y0 + .44); oil_lamp(.1, y0 + .2, .90, 16)
    sconce(S, -18.6, 1.9, 20, False); sconce(S, 3.7, 1.9, 16, False); sconce(S, -2.9, 1.9, 18, False); sconce(S, -9.9, 1.9, 14, False); sconce(E, 23.85, 1.9, 0, False)
    # ------------- schody dla służby
    a0, a1, b0, b1 = -24.6, -20.0, 17.7, 25.7
    plain = kit.plaster((0.135, 0.125, 0.105), (0.085, 0.065, 0.045), .65)
    n_, s_, w_, e_ = Face("S", b1), Face("N", b0), Face("E", a0), Face("W", a1)
    low = planks((0.090, 0.060, 0.040), .15, "z", .6)
    side(n_, a0, a1, 7.6, plain, (), low); side(s_, a0, a1, 7.6, plain, (), low); side(w_, b0, b1, 7.6, plain, (), low)
    side(e_, b0, b1, 7.6, plain, [(23.75, 25.45, 2.45, 0)], low, timber(DARK, "z"))
    bx(a1 - .02, 23.75, -.1, x0 + .02, 25.45, 0, tile)
    floor_and_ceiling(a0, a1, b0, b1, 7.6, planks((0.105, 0.070, 0.045), .2, "y", .6), ceil)
    n, top, run = 23, 4.2, .225
    st, dk = timber((0.095, 0.060, 0.036), "x"), timber(DARK, "y")
    xs = (a0, a0 + 1.55)
    for i in range(n):
        y = 23.3 - i * run
        z = (i + 1) * top / n
        bx(xs[0], 18.0 if i < 3 else y - run, 0 if i < 3 else z - top / n - .02, xs[1], y, z - .03, planks((0.080, 0.050, 0.032), .2, "x", .5))
        bx(xs[0], y - run, z - .03, xs[1] + .03, y + .03, z, st)
        rod((xs[1] - .05, y - run / 2, z), (xs[1] - .05, y - run / 2, z + .86), .014, timber(OAK, "z"), 6)
    beam((xs[1] - .05, 23.3, top / n + .86), (xs[1] - .05, 23.3 - n * run, top + .86), .06, dk)
    beam((xs[1], 23.3, .02), (xs[1], 23.3 - n * run, top - .12), .06, dk, .30)
    lathe((xs[1] - .05, 23.42, 0), [(.07, 0), (.07, 1.0), (.09, 1.02), (.05, 1.12), (.07, 1.18), (0, 1.24)], timber(DARK, "z"), 12)
    bx(a0, b0, top - .18, a1, 18.15, top, planks((0.105, 0.070, 0.045), .2, "x")); rod((xs[1], 18.12, top + .9), (a1, 18.12, top + .9), .03, timber(OAK, "x"))
    block(a0, 18.0, xs[1] + .05, 23.5)
    side(Face("E", xs[1] - .10), 18.0, 21.0, 2.4, low, ())       # zabudowana przestrzeń pod schodami
    kit.crate(-20.6, 18.4, 0, .8, 6); kit.crate(-21.4, 18.3, 0, .6, -14); kit.crate(-20.6, 18.4, .8, .55, 20); kit.sack(-20.7, 19.5, 0, 80); block(-21.8, b0, a1, 19.9)
    bx(xs[1] + .03, 18.15, top - .14, a1 + .02, b1, top, planks((0.100, 0.085, 0.062), .18, "x")); bx(a0, 23.4, top - .14, xs[1] + .05, b1, top, planks((0.100, 0.085, 0.062), .18, "x"))       # nad resztą korytarzyka jest podłoga piętra
    beam((xs[1] + .02, 18.15, top - .10), (xs[1] + .02, 23.4, top - .10), .12, timber(DARK, "y"))
    lamp((-21.9, 21.2, 3.0), LAMP, 62, .1); lathe((-21.9, 21.2, 2.95), [(.03, 0), (.05, .04), (.03, .12)], glow((1.0, .62, .26), 7.0), 12).visible_shadow = False; rod((-21.9, 21.2, 3.06), (-21.9, 21.2, top - .14), .006, IRON(), 6)
    lamp((-23.6, 18.7, 6.2), COLD, 90, .3)
    # ------------- oranżeria
    o0, o1, p0, p1, oh = -13.7, -1.3, 25.9, 33.7, 4.0
    bx(o0 - T, p0 - .2, -.1, o1 + T, p1 + T, 0, kit.slabs((0.125, 0.120, 0.105), .62))
    bx(-8.35, y1 - .01, -.1, -6.65, p0 + .01, 0, tile)
    for f, a, b in ((Face("S", p1), o0, o1), (Face("E", o0), p0, p1), (Face("W", o1), p0, p1)):
        glass_wall(f, a, b, oh, 1.03)
    block(o0, y1, -8.35, p0); block(-6.65, y1, o1, p0)
    bx(o0 - T, p0 - .2, oh, o1 + T, p1 + T, oh + .1, planks((0.085, 0.075, 0.058), .2, "y"))       # nad oranżerią jest podłoga szwalni
    ir = metal((0.050, 0.060, 0.054), .6, .5)
    for i in range(1, 6):
        x = o0 + (o1 - o0) * i / 6
        bx(x - .04, p0, oh - .16, x + .04, p1, oh, ir)
    for x in (-10.6, -4.4):
        rod((x, 29.8, 0), (x, 29.8, oh), .055, ir, 10); lathe((x, 29.8, oh - .35), [(.06, 0), (.10, .12), (.20, .35)], ir, 14); block(x - .09, 29.7, x + .09, 29.9)
    planter(o0 + .15, 26.6, o0 + 1.15, 33.5, .55, 3, 1.1); planter(o1 - 1.15, 26.6, o1 - .15, 33.5, .55, 5, 1.0)
    planter(-10.2, 32.6, -8.3, 33.5, .55, 7, .9); planter(-6.7, 32.6, -4.8, 33.5, .55, 8, .9)
    planter(-9.0, 29.2, -6.0, 30.4, .62, 11, 1.35)
    before = set(bpy.data.objects)      # ławka z widokiem na ogród
    bx(-.75, -.46, .42, .75, -.06, .46, timber((0.13, 0.12, 0.10), "x")); bx(-.75, -.06, .60, .75, -.02, .92, timber((0.13, 0.12, 0.10), "x"))
    for s in (-.68, .68):
        sweep([(s, -.44, 0), (s, -.42, .42), (s, -.06, .44), (s, -.02, .95)], .05, .03, ir); rod((s, -.06, .44), (s, -.02, 0), .02, ir)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = Matrix.Translation((-3.35, 29.9, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ o.matrix_world
    block(-3.45, 29.1, -2.85, 30.7)
    table = prefab(table_set, .8, .8, .72)
    stamp(table, -11.3, 28.2, 20); discard(table); block(-11.75, 27.75, -10.85, 28.65)
    for x, y, r, q in ((-11.45, 28.3, .08, .13), (-11.1, 28.05, .06, .10), (-11.9, 30.9, .15, .26), (-11.6, 31.4, .12, .2), (-3.1, 27.3, .15, .25)):
        z = .72 if y < 28.9 and x < -11 and x > -11.5 else 0
        lathe((x, y, z), [(r * .7, 0), (r, q), (r * 1.1, q), (r * 1.1, q + .03), (r * .9, q + .03), (r * .85, q - .02), (0, q - .02)], flat((0.16, 0.065, 0.040), .8, .3, .6), 14)
    rr = random.Random(4)
    for i in range(70):
        a = rr.uniform(0, 6.28)
        x, y = rr.uniform(o0 + 1.3, o1 - 1.3), rr.uniform(26.2, 32.5)
        d = Vector((math.cos(a), math.sin(a), 0)) * .07
        e = Vector((-d.y, d.x, 0)) * .45
        q = Vector((x, y, .008))
        mesh([q - d, q - e + Vector((0, 0, .012)), q + d, q + e], [(0, 1, 2, 3)], flat((0.085, 0.060, 0.026), .9, .6, .8), "lisc")
    lamp((-7.5, 27.2, 3.2), LAMP, 9, .2); lamp((-7.5, 31.4, 3.4), COLD, 26, .8)
    garden()
    return room("willa_galeria", (-17.0, 24.6), (-25, 17.3, 8.4, 34.2), {
        "wgal_zachod": cam((-9.6, 23.75, 3.2), (-17.2, 25.0, .4), 54, (-20.05, 23.5, -12.6, 25.75)),
        "wgal_srodek": cam((-15.3, 23.75, 3.2), (-7.4, 25.0, .4), 54, (-12.6, 23.5, -4.4, 26.0)),
        "wgal_ogrod": cam((-7.3, 23.75, 3.2), (.6, 25.3, .5), 56, (-4.4, 23.5, 2.2, 25.75)),
        "wgal_wschod": cam((-1.2, 23.75, 3.2), (6.0, 25.0, .4), 56, (2.2, 23.5, 8.0, 25.75)),
        "wgal_schody": cam((-24.35, 25.4, 3.5), (-20.9, 22.3, .4), 66, (-24.6, 22.6, -20.05, 25.7)),
        "wgal_schody_2": cam((-20.25, 25.4, 3.5), (-22.3, 19.9, 1.0), 62, (-23.1, 17.7, -20.0, 22.6)),
        "wora_wejscie": cam((-12.6, 33.3, 3.6), (-8.5, 26.49, .5), 58, (-13.7, 26.0, -1.3, 29.4)),
        "wora_ogrod": cam((-11.9, 26.15, 3.75), (-6.7, 32.1, .5), 68, (-13.7, 29.4, -1.3, 33.7)),
    }, (0.020, 0.023, 0.026))


# ------------------------------------------------------------ pokój służby ---
def sluzba():
    """Bezpieczny pokój: dwa łóżka, piecyk, zeszyt do zapisu na stole. Przez przejście na zachodzie skład opału."""
    begin()
    x0, x1, y0, y1, h = -19.8, -14.1, 14.5, 23.3, 3.2
    wall, low = wallpaper((0.150, 0.130, 0.085), (0.180, 0.155, 0.105)), planks((0.105, 0.080, 0.055), .15, "z", .6)
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, low, planks((0.120, 0.078, 0.048), .2, "y", .6), planks((0.100, 0.070, 0.045), .2, "x"), (16.3, 18.5, 20.7), "x", {"W": [(15.3, 16.7, 2.2, 0)]})
    rooms.door(E, 18.5, 1.0, 2.15); rooms.door(N, -17.0, .98, 2.10)
    bed = prefab(iron_bed)
    stamp(bed, -19.3, 19.2, 0); stamp(bed, -19.3, 21.9, 0); discard(bed)
    block(x0, 18.15, -18.8, 20.3); block(x0, 20.85, -18.8, y1)
    placed(x0, 20.58, 90, cabinet, .46, .62, .42, None, 1); oil_lamp(x0 + .2, 20.58, .62, 18)
    # stół z zeszytem pod wschodnią ścianą
    tx, ty = -14.55, 20.6
    placed(tx, ty, -90, table_set, 1.25, .74, .78); block(-15.0, 19.9, x1, 21.3); rooms.chair(-15.45, 20.6, 90)
    page, ink = flat((0.52, 0.48, 0.37), .9, .1, .25), flat((0.03, 0.03, 0.05), .8)
    for s in (-1, 1):
        box((tx - .05, ty + s * .085, .782), (.24, .165, .014), page, 0, 0, 0)
        for i in range(9):
            bx(tx - .15 + i * .021, ty + s * .085 - .065, .7965, tx - .146 + i * .021, ty + s * .085 + (.02 + .045 * ((i * 7) % 5) / 5), .7972, ink)
    box((tx - .05, ty, .778), (.27, .36, .008), cloth((0.07, 0.022, 0.018)))
    lathe((tx + .17, ty + .32, .78), [(.035, 0), (.035, .035), (.018, .045), (.018, .055)], kit.glass(), 12); lathe((tx + .17, ty + .32, .782), [(.031, 0), (.031, .025), (0, .026)], flat((0.01, 0.01, 0.02), .1), 12)
    for o in kit.quill((tx + .17, ty + .32, .80), (.35, .25, .9), (0, 0, 1), .28):
        pass
    oil_lamp(tx + .10, ty - .42, .78, 34)
    placed(-15.0, y1, 0, cabinet, 1.3, 1.95, .55, None, 2); block(-15.7, y1 - .6, x1, y1)
    # piecyk, ciepłe światło
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    rooms.stove(0, 0)
    M = Matrix.Translation((-14.75, 15.2, 0)) @ Matrix.Rotation(math.radians(0), 4, "Z")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world
    for l in kit.LIGHTS[lit:]:
        l["pos"] = list(M @ Vector(l["pos"]))
    block(-15.3, y0, x1, 15.75)
    houses.rug(-16.9, 19.3, 2.1, 2.9, (0.090, 0.050, 0.030))
    N.box(-15.9, -15.86, 0, .03, 1.62, 1.98, timber(DARK, "z")); N.box(-15.98, -15.78, 0, .032, 1.84, 1.88, timber(DARK, "x"))
    import road
    for u in (16.6, 17.3):
        road.apron(E, u, 1.75)
    frame(W, 19.2, 1.55, .34, .42, flat((0.26, 0.21, 0.14), .6, .3, .8)); frame(W, 21.9, 1.55, .30, .24, flat((0.26, 0.21, 0.14), .6, .3, .8)); frame(S, -18.2, 1.5, .5, .4, flat((0.20, 0.16, 0.10), .6, .3, .8))
    # rząd dzwonków dla służby nad drzwiami do jadalni: te same druty idą do piwnicy
    E.box(17.6, 19.4, 0, .05, 2.55, 2.68, timber(DARK, "y"))
    for i in range(8):
        u = 17.72 + i * .225
        sweep([E.p(u, .05, 2.60), E.p(u, .14, 2.64), E.p(u, .16, 2.52)], .008, .020, IRON()); lathe(E.p(u, .16, 2.43), [(.045, 0), (.040, .02), (.022, .06), (.008, .085)], BRASS(), 12)
    trunk = prefab(rooms.trunk, 0, 0, 0, 1.1, .55, .4)
    stamp(trunk, -17.9, 14.85, 180); discard(trunk); block(-18.5, y0, -17.3, 15.2)
    placed(-16.6, 17.0, 0, houses.hanging_lamp, 0, 0, 2.45, h, 24)
    # ------------- opał
    a0, a1, b0, b1 = -24.6, -20.0, 14.5, 17.5
    br = kit.brick((0.145, 0.070, 0.050), (0.09, 0.045, 0.032))
    n_, s_, w_, e_ = Face("S", b1), Face("N", b0), Face("E", a0), Face("W", a1)
    side(n_, a0, a1, 2.9, br); side(s_, a0, a1, 2.9, br); side(w_, b0, b1, 2.9, br); side(e_, b0, b1, 2.9, br, [(15.3, 16.7, 2.2, 0)], None, timber(DARK, "z"))
    floor_and_ceiling(a0, a1, b0, b1, 2.9, kit.stone((0.11, 0.105, 0.095), .9, False), planks((0.080, 0.055, 0.035), .24, "x"), (-23.1, -21.6))
    bx(a1 - .02, 15.3, -.1, x0 + .02, 16.7, 0, planks((0.120, 0.078, 0.048), .2, "y", .6))
    coal = flat((0.014, 0.014, 0.015), .6, 1.0, .5)
    heap((-23.5, 15.5, 0), 1.0, .75, coal, 3, .9); heap((-22.8, 15.2, 0), .7, .45, coal, 5, .9); block(a0, b0, -22.3, 16.4)
    bark, end = flat((0.05, 0.034, 0.022), .95, .9, .6), flat((0.20, 0.135, 0.075), .9, .5, .5)
    rr = random.Random(2)
    for r in range(6):
        for i in range(11 - r % 2):
            x, z = -24.3 + i * .20 + (.10 if r % 2 else 0), .10 + r * .175
            rod((x, b1 - .50, z), (x, b1 - .02, z), .088, bark, 8); lathe((x, b1 - .50, z), [(0, 0), (.075, 0)], end, 8, (0, -1, 0))
    block(a0, b1 - .55, -22.0, b1)
    rod((-20.5, b0 + .25, 0), (-20.6, b0 + .05, 1.3), .016, timber(OAK, "z")); box((-20.5, b0 + .26, 0), (.26, .05, .30), metal((0.06, 0.06, 0.065), .7, .4), 5)
    lathe((-21.3, b0 + .35, 0), [(.11, 0), (.15, .26), (.155, .27)], metal((0.10, 0.10, 0.11), .5), 14); heap((-21.3, b0 + .35, .19), .13, .10, coal, 2)
    block(-21.6, b0, -20.3, b0 + .6)
    lamp((-21.4, 16.4, 2.4), LAMP, 12, .1); lathe((-21.4, 16.4, 2.35), [(.03, 0), (.05, .04), (.03, .12)], glow((1.0, .62, .26), 7.0), 12).visible_shadow = False; rod((-21.4, 16.4, 2.46), (-21.4, 16.4, 2.9), .006, IRON(), 6)
    return room("willa_sluzba", (-15.0, 18.5), (-25, 14.1, -13.7, 23.7), {
        "wslu_drzwi": cam((-19.35, 14.9, 2.85), (-15.7, 19.9, .5), 62, (-17.4, 17.2, -14.0, 23.3)),
        "wslu_lozka": cam((-14.35, 16.7, 2.85), (-18.6, 20.4, .5), 66, (-19.8, 17.2, -17.4, 23.4)),
        "wslu_piec": cam((-18.9, 22.9, 2.9), (-16.1, 16.1, .4), 58, (-20.0, 14.5, -14.1, 17.2)),
        "wslu_opal": cam((-24.3, 17.2, 2.65), (-21.0, 15.7, .3), 66, (-24.6, 14.5, -20.0, 17.5)),
        "wslu_zeszyt": cam((tx - .62, ty, 1.42), (tx - .02, ty, .78), 44) | dict(naswietlenie=.34),
    }, (0.030, 0.023, 0.017), True)


ROOMS = {"willa_gabinet": gabinet, "willa_muzyczny": muzyczny, "willa_balowa": balowa, "willa_powozownia": powozownia, "willa_kuchnia": kuchnia, "willa_galeria": galeria, "willa_sluzba": sluzba}
