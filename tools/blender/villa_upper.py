"""Wielka willa (17), pierwsze piętro: korytarz, schody dla służby i pokoje, do których da się wejść, dopóki korytarz zarasta mięso.

Współrzędne jak w villa.py: (0, 0) to próg drzwi wejściowych, więc pokoje leżą dokładnie nad tymi z parteru. Podłoga piętra jest na wysokości 0.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
from houses import BRASS, blood, block, bottle, cabinet, cam, frame, growth, oil_lamp, paper, placed, plate, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, soft, wallpaper
from villa import T, WALLS, discard, floor_and_ceiling, later, prefab, rim, runner, sconce, shrouded, side, stamp, tall_window
from villa_rooms import CEIL, FLOOR, OFF, WAINS, begin, box_room, iron_bed, room

NISKO = ((-14.95, 15.95, 1.75), (-9.0, 16.3, 1.80))   # kamera pod ścianą mięsa: nisko, żeby było widać klapę w suficie
MANEKIN = 1     # stan szwalni i korytarza, w którym jeden manekin stoi pod drzwiami
ZGASZONE = 2    # stan korytarza, w którym pod drzwiami łazienki nie widać już światła
OBA = 3
UCHYLONE = 4    # stan korytarza, w którym drzwi do pokoju zabaw są otwarte
SUCHE = 5       # stan korytarza po zagadce z domkiem dla lalek: mięso zeschło, popękało i da się za nie zajrzeć
H = 3.5
OFF |= {"willa_pietro": (900, -150, 0), "willa_dziadkowie": (900, -230, 0), "willa_szwalnia": (900, -310, 0), "willa_goscinne": (1000, -150, 0), "willa_zabaw": (1000, -230, 0)}
FLESH = lambda: kit.flesh()


@kit.material
def dried(g):
    """Zeschłe mięso: prawie czarne, popękane, z jasnymi włóknami na krawędziach."""
    pos = g.pos()
    fib, lump = g.noise(g.scaled(pos, (9, 9, 1.4)), 1.0, 5.0, .65), g.noise(pos, 2.2, 6.0, .7)
    col = g.mix(g.step(fib, .36, .68), (0.030, 0.017, 0.014), (0.120, 0.066, 0.050))
    col = g.mix(g.step(lump, .60, .72), col, (0.17, 0.125, 0.09))
    g.out(col, .9, g.bump(g.math("ADD", fib, lump), 1.0, .12))


# ------------------------------------------------------------------- meble ---
def moved(M, make, *a, **k):
    """Ustawia to, co zbuduje make, razem ze światłami."""
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    make(*a, **k)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world
    for l in kit.LIGHTS[lit:]:
        l["pos"] = list(M @ Vector(l["pos"]))
    return set(bpy.data.objects) - before


def at(x, y, rot=0.0, z=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")


def mannequin(c=(0.30, 0.25, 0.18), dressed=None):
    """Krawiecki manekin bez głowy i rąk, na toczonej nodze. Przodem na południe."""
    linen, dk = cloth(c), timber(DARK, "z")
    lathe((0, 0, 0), [(.19, 0), (.19, .03), (.05, .06), (.032, .12), (.045, .40), (.028, .70), (.028, .86)], dk, 16)
    rings = [(.86, .165, .125), (.93, .185, .145), (1.02, .170, .130), (1.12, .135, .105), (1.24, .165, .135), (1.34, .185, .150), (1.43, .190, .120), (1.49, .135, .085), (1.53, .060, .055), (1.60, .050, .050)]
    n, v = 22, []
    for z, a, b in rings:
        for i in range(n):
            t = 2 * math.pi * i / n
            bust = .035 * max(0, math.cos(t + math.pi / 2)) * math.exp(-((z - 1.32) / .07) ** 2) * (1 + .5 * abs(math.sin(2 * t)))
            v.append((a * math.cos(t), b * math.sin(t) - bust, z))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    f += [tuple(reversed(range(n)))]
    mesh(v, f, linen, "manekin", True)
    lathe((0, 0, 1.595), [(.055, 0), (.060, .012), (.045, .03), (.014, .05), (.020, .075), (0, .09)], dk, 14)
    for t in (-90, 90, 0):           # szwy
        a = math.radians(t)
        sweep([(r1 * math.cos(a) * 1.01, r2 * math.sin(a) * 1.01, z) for z, r1, r2 in rings[:-1]], .006, .006, cloth(tuple(q * .45 for q in c)))
    if dressed:
        m, v = cloth(dressed), []
        prof = [(.06, .44, .40), (.30, .40, .36), (.62, .33, .28), (.90, .225, .185), (1.10, .150, .118), (1.24, .178, .146), (1.36, .200, .165), (1.45, .200, .130), (1.50, .145, .095)]
        for j, (z, a, b) in enumerate(prof):
            for i in range(48):
                t = 2 * math.pi * i / 48
                w = 1 + (.10 * max(0, 1 - z / 1.0)) * math.sin(11 * t + .6 * math.sin(3 * t))
                v.append((a * w * math.cos(t), b * w * math.sin(t), z))
        mesh(v, [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(len(prof) - 1) for i in range(48)], m, "suknia", True)


def sewing_machine():
    """Maszyna na żeliwnym stoliku z pedałem. Siedzi się od południa."""
    ir, wd, bk, gd = metal((0.035, 0.035, 0.038), .4, .6), planks((0.15, 0.080, 0.040), .2, "x", .5), flat((0.014, 0.014, 0.016), .18, .2, .2), flat((0.30, 0.20, 0.06), .35, .2, .3)
    bx(-.50, -.24, .74, .50, .24, .78, wd)
    for s in (-1, 1):
        for a, b in (((s * .42, -.20, 0), (s * .38, .16, .74)), ((s * .42, .20, 0), (s * .38, -.16, .74))):
            sweep([a, tuple((p + q) / 2 + (0, 0, .03)[i] for i, (p, q) in enumerate(zip(a, b))), b], .035, .022, ir)
        rod((s * .42, -.22, .02), (s * .42, .22, .02), .018, ir); bx(s * .22, -.245, .60, s * .48, .22, .735, wd); lathe((s * .35, -.245, .665), [(.008, 0), (.016, .012), (.008, .022)], BRASS(), 8, (0, -1, 0))
    rod((-.40, .05, .22), (.40, .05, .22), .016, ir); box((0, -.02, .10), (.34, .24, .018), ir, 0, 8)
    lathe((.33, .10, .36), [(.17, 0), (.18, .008), (.17, .016), (.15, .016), (.15, 0)], ir, 24, (1, 0, 0))
    bx(-.24, -.09, .78, .24, .09, .815, bk)                            # sama maszyna
    sweep([(.17, 0, .81), (.175, 0, 1.00), (.10, 0, 1.055), (-.12, 0, 1.045), (-.17, 0, 1.00), (-.175, 0, .93)], .075, .085, bk)
    rod((-.175, 0, .95), (-.175, 0, .825), .010, metal((0.3, 0.3, 0.3), .1, .3)); lathe((.205, 0, .98), [(.062, 0), (.066, .01), (.062, .022), (.02, .022)], metal((0.3, 0.3, 0.3), .2, .3), 18, (1, 0, 0))
    bx(-.09, -.046, .965, .10, -.043, 1.00, gd); rod((.05, 0, 1.07), (.05, 0, 1.15), .005, ir, 6); lathe((.05, 0, 1.085), [(.016, 0), (.016, .045)], cloth((0.10, 0.02, 0.02)), 10)
    soft((-.24, -.06, .825), (.34, .30, .03), cloth((0.24, 0.10, 0.10)), 8, .02)


def rocking_horse():
    """Koń na biegunach, głową na wschód."""
    wd, dk, red = planks((0.20, 0.125, 0.065), .12, "x", .6), timber(DARK, "x"), flat((0.16, 0.030, 0.022), .6, .3, .6)
    for s in (-1, 1):
        sweep([(.62 * math.sin(a), s * .17, .62 - .60 * math.cos(a)) for a in [math.radians(-62 + 124 * i / 12) for i in range(13)]], .035, .060, red)
        for x0, x1 in ((.20, .34), (-.22, -.36)):
            beam((x0, s * .09, .52), (x1, s * .17, .10), .055, wd)
    for x in (-.36, .36):
        rod((x, -.17, .10), (x, .17, .10), .016, dk)
    lathe((-.32, 0, .58), [(.02, 0), (.11, .03), (.135, .16), (.115, .34), (.135, .52), (.10, .63), (.02, .66)], wd, 16, (1, 0, .05))
    sweep([(.20, 0, .60), (.33, 0, .78), (.42, 0, .95)], .12, .17, wd); sweep([(.36, 0, .97), (.48, 0, .92), (.60, 0, .83)], .095, .13, wd)
    for s in (-1, 1):
        lathe((.40, s * .035, 1.02), [(.018, 0), (.014, .05), (0, .08)], wd, 8); lathe((.47, s * .046, .945), [(.012, 0), (.010, .005), (0, .008)], flat((0.01, 0.01, 0.01), .1), 10, (0, s, 0)); rod((.43, 0, .88), (.43, s * .16, .88), .011, dk)
    hair = cloth((0.10, 0.075, 0.05))
    for i in range(9):
        t = i / 8
        sweep([(.20 + .20 * t, 0, .72 + .30 * t), (.15 + .19 * t, .05 * (-1) ** i, .66 + .28 * t), (.13 + .18 * t, .07 * (-1) ** i, .57 + .28 * t)], .03, .018, hair)
    sweep([(-.32, 0, .64), (-.42, 0, .58), (-.46, .02, .38)], .045, .045, hair)
    soft((-.06, 0, .735), (.28, .25, .05), cloth((0.16, 0.035, 0.03)), 0, .03)


def teddy(c=(0.155, 0.095, 0.045), k=1.0):
    """Siedzący miś, przodem na południe."""
    fur, dark = flat(c, .95, .9, .7), flat((0.01, 0.01, 0.01), .2)
    ball = lambda p, r, m=fur, sq=1.0: lathe((p[0] * k, p[1] * k, (p[2] - r * sq) * k), [(r * k * math.sin(math.pi * i / 10), r * k * sq * (1 - math.cos(math.pi * i / 10))) for i in range(11)], m, 14)
    ball((0, 0, .105), .095, fur, 1.1); ball((0, -.01, .255), .075); ball((0, -.072, .24), .034, flat(tuple(q * 1.5 for q in c), .95, .8, .5)); ball((0, -.103, .25), .011, dark)
    for s in (-1, 1):
        ball((s * .062, .0, .318), .028); ball((s * .028, -.072, .278), .009, dark)
        sweep([(s * .075 * k, -.01 * k, .165 * k), (s * .125 * k, -.05 * k, .125 * k), (s * .125 * k, -.085 * k, .085 * k)], .050 * k, .050 * k, fur); ball((s * .125, -.088, .08), .030)
        sweep([(s * .055 * k, -.04 * k, .05 * k), (s * .085 * k, -.12 * k, .042 * k), (s * .095 * k, -.17 * k, .042 * k)], .065 * k, .065 * k, fur); ball((s * .097, -.178, .05), .038)


def toy_blocks(x, y, seed):
    rr = random.Random(seed)
    cs = ((0.17, 0.045, 0.030), (0.06, 0.085, 0.12), (0.20, 0.145, 0.05), (0.075, 0.095, 0.05), (0.24, 0.19, 0.12))
    for i in range(3):
        for j in range(3 - i):
            box((x + (j - (2 - i) / 2) * .125 + rr.uniform(-.01, .01), y + rr.uniform(-.012, .012), .06 + i * .118), (.112, .112, .112), flat(cs[(i * 3 + j) % 5], .7, .3, .6), rr.uniform(-9, 9))
    for i in range(7):
        a, d = rr.uniform(0, 6.28), rr.uniform(.3, .85)
        box((x + d * math.cos(a), y + d * math.sin(a), .057), (.112, .112, .112), flat(cs[i % 5], .7, .3, .6), rr.uniform(0, 90))


def bare_bed(seed=0, L=2.0, W=1.05):
    """Gościnne łóżko bez pościeli: sam materac w paski. Głowa na północy, środek w (0, 0) przy ścianie."""
    wd, dk = planks((0.115, 0.064, 0.034), .2, "z", .55), timber(DARK, "x")
    for y, h in ((-.04, 1.15), (-L, .60)):
        bx(-W / 2 - .04, y - .03, .10, W / 2 + .04, y + .03, h, wd); bx(-W / 2 - .07, y - .045, h, W / 2 + .07, y + .045, h + .06, dk)
        for s in (-1, 1):
            bx(s * W / 2, y - .045, 0, s * (W / 2 + .09), y + .045, h + .08, timber(DARK, "z"))
    for s in (-1, 1):
        bx(s * (W / 2 - .03), -L, .24, s * (W / 2 + .03), 0, .40, timber(OAK, "y"))
    soft((0, -L / 2, .42), (W - .05, L - .12, .17), cloth((0.30, 0.275, 0.225)), 0, .05)
    for i in range(7):
        bx(-W / 2 + .10 + i * (W - .2) / 6 - .012, -L + .10, .508, -W / 2 + .10 + i * (W - .2) / 6 + .012, -.10, .511, cloth((0.10, 0.11, 0.15)))
    rr = random.Random(seed)
    blood(rr.uniform(-.2, .2), -L * .55, .20, seed, .514)
    soft((rr.uniform(-.1, .1), -.34, .55), (.58, .38, .12), cloth((0.30, 0.28, 0.23)), rr.uniform(-14, 14), .06)


def veins(f, a, b, z0, z1, n, seed, mat, toward=1):
    """Żyły pod tapetą: cienkie, kręte, z odgałęzieniami, gęściejsze tam, skąd rośnie mięso (od strony b)."""
    rr = random.Random(seed)

    def run(u, z, d, r, steps):
        pts = []
        for k in range(steps):
            pts.append(f.p(u, .002, z))
            if k % 7 == 5 and r > .007 and rr.random() < .6:
                run(u, z, d + rr.choice((-1, 1)) * rr.uniform(.5, 1.0), r * .6, steps // 2)
            d = d * .93 + rr.uniform(-.42, .42)
            u -= toward * .035 * math.cos(d)
            z += .035 * math.sin(d)
            if not (min(a, b) + .03 < u < max(a, b) - .03 and z0 * .5 < z < z1 + .3):
                break
        if len(pts) > 5:
            sweep(pts, r, r * .8, mat)
    for i in range(n):
        t = rr.random() ** .6
        run(a + (b - a) * t, rr.uniform(z0, z1), rr.uniform(-.5, .5), .005 + .008 * t, rr.randint(26, 60))


# ---------------------------------------------------------------- korytarz ---
def pietro():
    """Korytarz nad jadalnią: z lewej schody dla służby, w połowie drogi ściana z mięsa, a w suficie klapa na strych."""
    begin()
    x0, x1, y0, y1, h = -24.6, .6, 15.0, 17.5, H
    wall, low = wallpaper((0.105, 0.070, 0.055), (0.135, 0.092, 0.070)), WAINS()
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, low, FLOOR("x"), CEIL("y"), [x0 + 2.1 * k for k in range(1, 12)], "y", {"N": [(-23.3, -21.5, 2.45, 0)], "S": [(-10.89, -9.91, 2.10, 0)]})
    for f, u in ((N, -17.0), (N, -10.7), (N, -6.6), (S, -20.3)):
        rooms.door(f, u, .98, 2.10)
    for o in moved(Matrix(), rooms.door, S, -10.4, .98, 2.10):
        o["bez"] = [UCHYLONE]
    block(-10.95, y0 - .1, -9.85, y0)                 # na próg nikt nie wejdzie: drzwi przenoszą do pokoju
    night = flat((0.006, 0.005, 0.005), .95)          # za otwartymi drzwiami jest ciemno
    leaf = moved(at(-10.89, y0 - .10, -74), bx, 0, -.04, 0, .97, 0, 2.08, planks((0.15, 0.09, 0.048), .16, "z", .6))
    for o in leaf | {bx(-11.6, y0 - 2.0, 0, -9.2, y0 - 1.9, 2.6, night), bx(-11.6, y0 - 2.0, 0, -11.5, y0 - .2, 2.6, night), bx(-9.3, y0 - 2.0, 0, -9.2, y0 - .2, 2.6, night), bx(-11.6, y0 - 2.0, -.04, -9.2, y0, -.005, night)}:
        o["stan"] = [UCHYLONE]
    tall_window(W, 16.25, .8, 1.15, 2.2, (0.075, 0.022, 0.026), 60)
    runner(-24.2, 15.72, -3.0, 16.78, (0.085, 0.022, 0.024), .001)
    # ------------- mięso: rośnie od pokoju córki i zamyka korytarz od podłogi po sufit
    rr, balls = random.Random(8), []
    for i in range(210):
        y, z = rr.uniform(y0 - .1, y1 + .1), rr.uniform(-.1, h + .1)
        edge = min(y - y0, y1 - y, z, h - z)
        balls.append((-5.15 + rr.uniform(-.35, .5) - .75 * math.exp(-max(0, edge) * 2.2), y, z, rr.uniform(.22, .42)))
    for i in range(13):                # korzenie pełzną po podłodze, ścianach i suficie
        yy, far, kind = rr.uniform(y0 + .15, y1 - .15), rr.uniform(1.0, 3.4), i % 3
        for k in range(22):
            t = k / 21
            w = .11 * math.sin(k * .55 + i)
            p = (-5.3 - far * t, yy + w, .02) if kind == 0 else (-5.3 - far * t, yy + w, h - .03) if kind == 1 else (-5.3 - far * t, (y0 + .03 if i % 2 else y1 - .03), .5 + (i * .37) % 2.4 + w)
            balls.append((*p, .17 * (1 - .75 * t)))
    growth(balls, .05)["bez"] = [SUCHE]
    dry = [(x, y, z, r * .74) for x, y, z, r in balls if x < -5.75 and r < .18 and z > 2 or not (((y - 16.3) / .92) ** 2 + ((z - .95) / 1.62) ** 2 < 1 + .25 * math.sin(7 * y + 3 * z))]
    growth(dry, .05, mat=dried())["stan"] = [SUCHE]
    for i in range(7):                 # strzępy, które zostały w szczelinie
        yy, zz = 15.85 + i * .17, 2.25 - .5 * abs(i - 3) / 3
        sweep([(-5.2 + .05 * math.sin(i), yy, zz), (-5.25, yy + .03, zz - .25 - .05 * (i % 3)), (-5.2, yy - .02, zz - .5 - .16 * (i % 4))], .05, .03, dried())["stan"] = [SUCHE]
    lamp((-1.6, 16.3, 2.4), COLD, 9, .3, export=False)["stan"] = [SUCHE]; lamp((-8.2, 16.2, 3.2), (1.0, .62, .36), 34, .3, export=False)["stan"] = [SUCHE]
    block(-5.95, y0, x1, y1)
    for p, k in (((-5.55, 16.2, 1.45), .20), ((-5.72, 15.7, 2.3), .13), ((-5.70, 16.9, .8), .15)):      # wilgotne pęcherze, pod którymi coś świeci
        lathe((p[0] - .10, p[1], p[2]), [(k, 0), (k * .9, .07), (k * .55, .13), (0, .15)], flat((0.34, 0.07, 0.05), .12, .2, .3), 18, (-1, 0, 0))["bez"] = [SUCHE]
    lamp((-7.3, 16.2, 1.7), (1.0, .22, .12), 26, .4)["bez"] = [SUCHE]
    dark = flat((0.060, 0.010, 0.014), .35, .3, .3)
    veins(N, -13.5, -5.6, 1.05, 3.2, 26, 3, dark); veins(S, -13.5, -5.6, 1.05, 3.2, 26, 4, dark)
    veins(N, -19.5, -13.0, 1.2, 3.0, 7, 5, dark); veins(S, -19.0, -13.0, 1.2, 3.0, 7, 6, dark)
    # ------------- klapa na strych
    kx, ky = -9.1, 16.25
    bx(kx - .50, ky - .42, h - .035, kx + .50, ky + .42, h + .02, planks((0.075, 0.045, 0.028), .16, "x", .5))
    pale, moon = timber((0.30, 0.235, 0.155), "x"), glow((0.55, 0.74, 1.0), 9.0)     # jasna skrzynia wokół klapy, wyraźnie poniżej sufitu
    for s in (-1, 1):
        bx(kx - .62, ky + s * .48 - .06, h - .24, kx + .62, ky + s * .48 + .06, h, pale); bx(kx + s * .56 - .06, ky - .42, h - .24, kx + s * .56 + .06, ky + .42, h, pale)
        bx(kx - .48, ky + s * .395 - .016, h - .042, kx + .48, ky + s * .395 + .016, h - .036, moon); bx(kx + s * .475 - .016, ky - .38, h - .042, kx + s * .475 + .016, ky + .38, h - .036, moon)
    for y in (-.13, .14):                             # przez szpary między deskami świeci księżyc ze strychu
        bx(kx - .48, ky + y - .012, h - .042, kx + .48, ky + y + .012, h - .036, moon)
    for s in (-1, 1):
        bx(kx + s * .30 - .05, ky - .36, h - .065, kx + s * .30 + .05, ky + .36, h - .043, IRON())
    lamp((kx, ky, h - .20), (0.55, 0.74, 1.0), 62, .22)
    sweep([(kx - .30, ky, h - .04), (kx - .30, ky, h - .13), (kx - .26, ky, h - .17), (kx - .22, ky, h - .13), (kx - .22, ky, h - .04)], .022, .022, IRON())
    for k in range(13):                               # z ucha zwisa łańcuch z kółkiem, ale ręka do niego nie sięgnie
        z, r = h - .19 - k * .062, .026
        sweep([(kx - .26 + (r * math.cos(a) if k % 2 else 0), ky + (0 if k % 2 else r * math.cos(a)), z + .042 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(10)]], .013, .013, IRON(), (0, 1, 0) if k % 2 else (1, 0, 0), closed=True)
    sweep([(kx - .26, ky + .10 * math.cos(a), h - 1.10 + .10 * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]], .026, .026, metal((0.42, 0.40, 0.37), .7, .35), (1, 0, 0), closed=True)
    worn = flat((0.235, 0.185, 0.130), .9)            # w podłodze wytarte ślady: tu zawsze stawała drabina
    for s in (-1, 1):
        bx(kx + .36, ky + s * .21 - .06, .001, kx + .74, ky + s * .21 + .06, .005, worn)
    # ------------- meble
    placed(-13.9, y1, 0, cabinet, 1.3, .92, .40, None, 2); block(-14.6, y1 - .44, -13.2, y1); oil_lamp(-14.2, y1 - .2, .92, 36)
    lathe((-13.55, y1 - .2, .92), [(.05, 0), (.075, .05), (.06, .14), (.035, .19), (.05, .23)], flat((0.13, 0.15, 0.17), .3, .2, .4), 16)
    rooms.chair(-15.4, y0 + .32, 180); block(-15.65, y0, -15.15, y0 + .55)
    frame(S, -17.8, 1.45, .8, 1.0, flat((0.075, 0.06, 0.045), .6, .4, .9)); frame(S, -13.0, 1.55, .6, .75, flat((0.09, 0.07, 0.05), .6, .4, .9)); frame(N, -19.3, 1.5, .55, .7, flat((0.075, 0.06, 0.045), .6, .4, .9))
    frame(N, -12.3, 1.5, .5, .65, flat((0.075, 0.06, 0.045), .6, .4, .9))
    sconce(S, -22.3, 1.9, 24, False); sconce(N, -15.3, 1.9, 0, False); sconce(S, -11.6, 1.9, 22, False); sconce(S, -8.0, 1.9, 0, False); sconce(N, -20.3, 1.9, 0, False)
    # światło pod drzwiami łazienki
    lit = glow((1.0, .72, .38), 5.0)
    strip = bx(-6.6 - .42, y1 - .075, .002, -6.6 + .42, y1 - .055, .020, lit); strip["bez"] = [ZGASZONE, OBA]
    lathe((-6.9, y1 - .42, .003), [(.26, 0), (.20, .002), (0, .003)], flat((0.05, 0.045, 0.04), .05, .1, .1), 22)       # woda wyciekła spod drzwi
    smear((-16.6, 16.9), (-11.2, 16.0), .22, 9); blood(-11.0, 15.9, .30, 4)
    # ------------- manekin, który stoi tu po zdarzeniu, przodem do drzwi szwalni
    for o in moved(at(-10.75, 15.75, 180), mannequin, (0.27, 0.22, 0.16), (0.095, 0.085, 0.080)):
        o["stan"] = [MANEKIN, OBA]
    # ------------- schody dla służby: te same, co w galerii na dole, widziane z góry
    a0, a1, b0, b1, ha = -24.6, -20.0, 17.7, 25.7, 3.4
    plain, lowp = kit.plaster((0.135, 0.125, 0.105), (0.085, 0.065, 0.045), .65), planks((0.090, 0.060, 0.040), .15, "z", .6)
    n_, s_, w_, e_ = Face("S", b1), Face("N", b0), Face("E", a0), Face("W", a1)
    side(n_, a0, a1, ha, plain, (), lowp); side(w_, b0, b1, ha, plain, (), lowp); side(e_, b0, b1, ha, plain, (), lowp); side(s_, a0, a1, ha, plain, [(-23.3, -21.5, 2.45, 0)], lowp, timber(DARK, "z"))
    bx(-23.3, y1 - .02, -.1, -21.5, b0 + .02, 0, planks((0.105, 0.070, 0.045), .2, "x", .6))
    fl = planks((0.105, 0.070, 0.045), .2, "y", .6)
    hx, hy = a0 + 1.55, 23.35                        # dziura w podłodze nad schodami
    bx(hx, b0 - T, -.12, a1 + T, b1 + T, 0, fl); bx(a0 - T, b0 - T, -.12, hx, 18.12, 0, fl); bx(a0 - T, hy, -.12, hx, b1 + T, 0, fl)
    bx(a0 - T, b0 - T, ha, a1 + T, b1 + T, ha + .1, planks((0.100, 0.085, 0.062), .18, "x"))
    st, dk = timber((0.095, 0.060, 0.036), "x"), timber(DARK, "y")
    for i in range(16):
        y, z = 18.12 + i * .225, -(i + 1) * 4.2 / 23
        bx(a0, y, z - .03, hx, y + .26, z, st); bx(a0, y, z - .22, hx, y + .02, z - .03, planks((0.080, 0.050, 0.032), .2, "x", .5))
    bx(hx - .02, 18.12, -4.0, hx, hy, -.12, plain); bx(a0, hy, -4.0, hx, hy + .02, -.12, plain); bx(a0 - .1, 18.1, -4.0, a0, hy, 0, plain)
    for i in range(22):
        y = 18.75 + i * .215
        rod((hx + .04, y, 0), (hx + .04, y, .90), .014, timber(OAK, "z"), 6)
    for i in range(7):
        rod((a0 + .2 + i * .215, hy + .04, 0), (a0 + .2 + i * .215, hy + .04, .90), .014, timber(OAK, "z"), 6)
    beam((hx + .04, 18.65, .93), (hx + .04, hy + .04, .93), .06, dk); beam((a0, hy + .04, .93), (hx + .04, hy + .04, .93), .06, timber(DARK, "x"))
    lathe((hx + .04, 18.62, 0), [(.07, 0), (.07, 1.0), (.09, 1.02), (.05, 1.12), (.07, 1.18), (0, 1.24)], timber(DARK, "z"), 12); lathe((hx + .04, hy + .04, 0), [(.06, 0), (.06, 1.0), (.08, 1.02), (.04, 1.10), (0, 1.18)], timber(DARK, "z"), 12)
    block(a0, 18.62, hx + .12, hy + .12)
    tall_window(n_, -21.6, .9, 1.0, 1.9, (0.060, 0.055, 0.045), 45)
    placed(a1, 21.2, -90, cabinet, 1.5, 1.9, .5, None, 2); block(a1 - .54, 20.4, a1, 22.0)
    block(-20.16, 17.7, a1, 20.4)                     # za komodą kamera Marka nie widzi
    kit.crate(-20.55, 23.3, 0, .75, 8); kit.crate(-20.6, 24.2, 0, .6, -11); kit.crate(-20.5, 23.35, .75, .5, 24); block(-21.0, 22.8, a1, 24.6)
    soft((-22.6, 24.9, .12), (.55, .42, .24), cloth((0.27, 0.25, 0.20)), 14, .08); block(-22.95, 24.65, -22.25, 25.15)
    lamp((-21.9, 20.2, 2.45), LAMP, 58, .1); lathe((-21.9, 20.2, 2.40), [(.03, 0), (.05, .04), (.03, .12)], glow((1.0, .62, .26), 7.0), 12).visible_shadow = False; rod((-21.9, 20.2, 2.51), (-21.9, 20.2, ha), .006, IRON(), 6)
    return room("willa_pietro", (-22.2, 18.5), (-25, 14.5, 1.0, 26.1), later({
        "wpie_zachod": cam((-13.4, 15.25, 3.05), (-21.6, 16.7, .4), 58, (-24.6, 15.0, -17.4, 17.6)),
        "wpie_srodek": cam((-24.2, 17.1, 3.05), (-15.0, 15.9, .4), 54, (-17.4, 15.0, -12.2, 17.5)),
        "wpie_mieso": cam(NISKO[0], NISKO[1], 60, (-12.2, 15.0, -5.8, 17.5)),
        "wpie_schody": cam((-20.25, 25.4, 3.1), (-22.1, 19.6, .5), 66, (-24.6, 17.6, -20.0, 21.8)),
        "wpie_schody_2": cam((-20.3, 18.05, 3.05), (-22.2, 23.6, .5), 62, (-24.6, 21.8, -20.0, 25.7)),
        "wpie_klapa": dict(pos=(-11.0, 15.5, 1.5), at=(-9.1, 16.25, 3.45), fov=52, zone=[], hold=[]),
    }, MANEKIN, "wpie_srodek", "wpie_mieso") | {"wpie_mieso_ciemno": dict(pos=NISKO[0], at=NISKO[1], fov=60, zone=[], hold=[], stan=ZGASZONE),
        "wpie_mieso_ciemno_po": dict(pos=NISKO[0], at=NISKO[1], fov=60, zone=[], hold=[], stan=OBA),
        "wpie_srodek_uch": dict(pos=(-24.2, 17.1, 3.05), at=(-15.0, 15.9, .4), fov=54, zone=[], hold=[], stan=UCHYLONE),
        "wpie_srodek_suche": dict(pos=(-24.2, 17.1, 3.05), at=(-15.0, 15.9, .4), fov=54, zone=[], hold=[], stan=SUCHE),
        "wpie_mieso_suche": dict(pos=NISKO[0], at=NISKO[1], fov=60, zone=[], hold=[], stan=SUCHE)}, (0.021, 0.016, 0.016))


# --------------------------------------------------------- pokój dziadków ---
def dziadkowie():
    """Dwa równo zasłane łóżka i dwa krzesła odwrócone do ściany, za którą jest reszta domu."""
    begin()
    x0, x1, y0, y1, h = -19.8, -14.1, 17.7, 25.7, H
    wall = wallpaper((0.120, 0.115, 0.095), (0.150, 0.142, 0.115))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("y"), CEIL("x"), (19.7, 21.7, 23.7), "x")
    rooms.door(S, -17.0, .98, 2.10)
    for u in (-18.3, -15.6):
        tall_window(N, u, .85, 1.05, 2.1, (0.045, 0.055, 0.050), 50)
    bed = prefab(iron_bed, 2.0, .95)
    stamp(bed, -19.25, 20.9, 0); stamp(bed, -19.25, 23.8, 0); discard(bed)
    block(x0, 19.85, -18.65, 22.0); block(x0, 22.75, -18.65, 24.95)
    placed(x0, 22.35, 90, cabinet, .55, .64, .44, None, 1); oil_lamp(x0 + .2, 22.35, .64, 26)
    frame(W, 20.9, 1.75, .42, .55, flat((0.12, 0.10, 0.07), .6, .4, .9)); frame(W, 23.8, 1.75, .42, .55, flat((0.12, 0.10, 0.07), .6, .4, .9))
    W.box(22.31, 22.39, 0, .03, 1.75, 2.35, timber(DARK, "z")); W.box(22.19, 22.51, 0, .032, 2.13, 2.20, timber(DARK, "y"))
    houses.rug(-16.7, 22.2, 2.4, 3.6, (0.040, 0.055, 0.060))
    for y, r in ((21.3, 92), (22.35, 88)):       # krzesła przodem do wschodniej ściany, prawie ją dotykają
        rooms.chair(-14.62, y, r)
    block(-14.95, 20.95, x1, 22.7)
    rod((-14.95, 21.85, 0), (-14.25, 21.80, .92), .014, timber(OAK, "z")); sweep([(-14.25, 21.80, .92), (-14.20, 21.80, .97), (-14.24, 21.80, 1.01), (-14.31, 21.80, .98)], .026, .026, timber(DARK, "y"))      # laska
    sheet = cloth((0.16, 0.055, 0.050))           # chusta na oparciu
    for i in range(5):
        sweep([(-14.80 + .01 * i, 22.20 + i * .07, .93), (-14.84, 22.20 + i * .07, .80), (-14.86, 22.19 + i * .075, .60 + .02 * (i % 2))], .075, .012, sheet)
    placed(-14.9, y1, 0, cabinet, 1.3, 2.0, .55, None, 2); block(-15.6, y1 - .6, x1, y1)
    placed(-15.1, y0, 180, cabinet, 1.3, .95, .48, None, 3); block(-15.8, y0, x1, y0 + .52)
    lathe((-15.4, y0 + .24, .95), [(.06, 0), (.06, .02), (.02, .04), (.02, .10), (.055, .14), (.06, .26), (.0, .30)], BRASS(), 16)      # zegarek pod kloszem
    for i in range(3):
        frame(S, -15.55 + i * .34, 1.30 + .08 * (i % 2), .20, .27, flat((0.14, 0.12, 0.085), .6, .4, .9))
    lathe((-14.75, y0 + .22, .95), [(.045, 0), (.07, .05), (.055, .13), (.04, .17)], flat((0.15, 0.14, 0.12), .3, .2, .4), 14)
    placed(x0, 18.6, 90, cabinet, .9, .80, .45, None, 1); block(x0, 18.1, x0 + .5, 19.1)
    lathe((x0 + .25, 18.6, .80), [(.10, 0), (.16, .07), (.17, .08), (.14, .05), (0, .03)], flat((0.30, 0.29, 0.26), .25, .1, .2), 20); lathe((x0 + .22, 18.85, .80), [(.05, 0), (.07, .08), (.045, .20), (.055, .24)], flat((0.30, 0.29, 0.26), .25, .1, .2), 16)
    for x, y, r in ((-18.35, 21.35, 6), (-18.20, 21.33, -4), (-18.35, 24.2, 3), (-18.19, 24.22, 10)):       # kapcie, równo
        soft((x, y, .035), (.10, .25, .07), cloth((0.10, 0.065, 0.045)), r, .03)
    blood(-16.3, 19.4, .46, 3); smear((-16.3, 19.5), (-15.9, 21.4), .26, 2)
    sconce(E, 19.5, 1.9, 22, False); sconce(E, 24.4, 1.9, 0, False)
    return room("willa_dziadkowie", (-17.0, 18.6), (-20.2, 17.3, -13.7, 26.1), {
        "wdzi_drzwi": cam((-14.45, 25.0, 3.1), (-17.3, 19.5, .5), 60, (x0, y0, x1, 21.2)),
        "wdzi_lozka": cam((-14.5, 18.1, 3.1), (-17.3, 23.2, .5), 60, (x0, 21.2, x1, y1)),
    }, (0.021, 0.021, 0.020))


# ---------------------------------------------------------------- szwalnia ---
def szwalnia():
    """Długi, wąski pokój matki: manekiny w rzędzie, bele materiału, a pod oknem w głębi maszyna do szycia."""
    begin()
    x0, x1, y0, y1, h = -13.7, -7.7, 17.7, 33.7, H
    wall = wallpaper((0.130, 0.095, 0.085), (0.160, 0.120, 0.105))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), planks((0.125, 0.080, 0.048), .18, "y", .6), CEIL("x"), [y0 + 2.0 * k for k in range(1, 8)], "x")
    rooms.door(S, -10.7, .98, 2.10)
    for u in (-12.3, -9.1):
        tall_window(N, u, .85, 1.2, 2.2, (0.100, 0.085, 0.070), 70)
    for u in (28.4, 31.4):
        tall_window(W, u, .85, 1.1, 2.2, (0.100, 0.085, 0.070), 45)
    moved(at(-10.7, 33.1, 0), sewing_machine); block(-11.25, 32.8, -10.15, y1); rooms.chair(-10.7, 32.25, 180)
    lathe((-11.05, 33.25, .78), [(.075, 0), (.06, .012), (.015, .03), (.014, .22), (.025, .24)], BRASS(), 14); lathe((-11.05, 33.25, .98), [(.11, 0), (.09, .05), (.03, .09)], glow((0.34, 0.20, 0.07), 1.8), 18); lamp((-11.05, 33.2, .96), LAMP, 34, .07)
    # ------------- rząd manekinów wzdłuż zachodniej ściany
    skin = ((0.30, 0.25, 0.18), (0.24, 0.20, 0.15), (0.28, 0.24, 0.19), (0.27, 0.22, 0.16), (0.30, 0.26, 0.20), (0.22, 0.17, 0.13))
    gown = (None, (0.050, 0.060, 0.085), None, (0.095, 0.085, 0.080), (0.110, 0.040, 0.045), None)
    for i in range(6):
        obs = moved(at(-13.05, 20.3 + i * 1.12, 90 + (-7, 4, 10, -3, 6, -12)[i]), mannequin, skin[i], gown[i])
        if i == 3:                     # tego po zdarzeniu tu nie ma
            for o in obs:
                o["bez"] = [MANEKIN]
    block(x0, 19.9, -12.55, 26.3)
    # ------------- stół krojczy i bele materiału
    placed(-9.35, 25.1, 0, table_set, 1.3, 3.0, .86); block(-10.05, 23.55, -8.65, 26.65)
    soft((-9.3, 24.5, .90), (1.05, 1.3, .03), cloth((0.050, 0.060, 0.085)), 6, .02); soft((-9.45, 25.9, .90), (.9, .7, .03), cloth((0.26, 0.24, 0.20)), -11, .02)
    for a in (-14, 14):                # nożyce
        M = at(-9.5, 25.3, 30, .925)
        box(M @ Vector((.10 * math.cos(math.radians(a)), .10 * math.sin(math.radians(a)), 0)), (.22, .016, .006), metal((0.32, 0.32, 0.32), .1, .3), 30 + a)
        lathe(M @ Vector((-.10 * math.cos(math.radians(a)), -.06 * math.sin(math.radians(a)) * 2.4, -.004)), [(.030, 0), (.030, .008), (.022, .008), (.022, 0)], IRON(), 14)
    sweep([(-9.9, 24.9, .895), (-9.7, 25.4, .90), (-9.9, 25.8, .895), (-9.98, 26.0, .80), (-9.99, 26.05, .45)], .018, .003, flat((0.34, 0.28, 0.10), .7))         # miarka
    wd = planks((0.110, 0.068, 0.038), .2, "y", .6)
    for z in (.25, .85, 1.45, 2.05):
        bx(x1 - .46, 19.1, z, x1, 22.9, z + .035, wd)
    for y in (19.1, 21.0, 22.9):
        bx(x1 - .46, y - .025, 0, x1, y + .025, 2.3, timber(OAK, "z"))
    block(x1 - .48, 19.05, x1, 22.95)
    rr = random.Random(12)
    dyes = ((0.10, 0.030, 0.035), (0.045, 0.055, 0.085), (0.19, 0.17, 0.13), (0.055, 0.070, 0.050), (0.13, 0.085, 0.045), (0.08, 0.045, 0.075), (0.25, 0.235, 0.20))
    for z in (.285, .885, 1.485):
        y = 19.25
        while y < 22.6:
            r = rr.uniform(.065, .095)
            if abs(y + r - 21.0) > r + .04 and rr.random() < .82:
                c = cloth(rr.choice(dyes))
                lathe((x1 - .44 + rr.uniform(-.03, .02), y + r, z + r), [(0, 0), (r, 0), (r, .42), (0, .42)], c, 14, (1, 0, 0))
                if z < 1.2 and rr.random() < .45:
                    lathe((x1 - .44, y + r + .02, z + r * 2.75), [(0, 0), (r * .9, 0), (r * .9, .42), (0, .42)], cloth(rr.choice(dyes)), 14, (1, 0, 0))
            y += r * 2 + .015
    # deska do prasowania, kosze, drążek z hakiem w kącie
    bx(-8.95, 29.2, .82, -8.60, 30.8, .855, cloth((0.27, 0.25, 0.20)))
    for s in (-1, 1):
        beam((-8.78 + .14 * s, 29.45, 0), (-8.78, 30.4, .82), .035, timber(OAK, "z")); beam((-8.78 + .14 * s, 30.6, 0), (-8.78, 29.7, .82), .035, timber(OAK, "z"))
    block(-9.0, 29.15, -8.55, 30.85)
    bx(-8.86, 30.3, .858, -8.72, 30.55, .885, metal((0.05, 0.05, 0.055), .5)); sweep([(-8.79, 30.33, .89), (-8.79, 30.35, .96), (-8.79, 30.50, .96), (-8.79, 30.52, .89)], .022, .022, timber(DARK, "y"))
    for x, y, r in ((-12.9, 27.3, .26), (-8.2, 28.0, .24)):
        lathe((x, y, 0), [(r * .8, 0), (r, .32), (r * 1.05, .34), (r * .95, .33), (r * .78, .05)], flat((0.16, 0.115, 0.06), .95, .9, .7), 20); soft((x, y, .30), (r * 1.5, r * 1.4, .16), cloth((0.24, 0.22, 0.18) if x < -10 else (0.12, 0.05, 0.05)), 20, .07); block(x - r, y - r, x + r, y + r)
    houses.rug(-10.7, 29.7, 2.2, 3.4, (0.085, 0.040, 0.045))
    for i in range(16):                # ścinki na podłodze
        a, b = rr.uniform(-12.2, -8.3), rr.uniform(23.0, 32.6)
        box((a, b, .006), (rr.uniform(.06, .2), rr.uniform(.04, .12), .004), cloth(rr.choice(dyes)), rr.uniform(0, 180))
    sconce(E, 23.5, 1.9, 24, False); sconce(E, 27.2, 1.9, 0, False); sconce(W, 19.0, 1.9, 30, False)
    placed(-10.7, 21.9, 0, houses.hanging_lamp, 0, 0, 2.55, h, 46)
    return room("willa_szwalnia", (-10.7, 18.6), (-14.1, 17.3, -7.3, 34.1), later({
        "wszw_drzwi": cam((-9.9, 26.2, 3.15), (-11.2, 19.9, .5), 58, (x0, y0, x1, 22.2)),
        "wszw_rzad": cam((-8.4, 18.1, 3.1), (-11.1, 24.7, .5), 58, (x0, 22.2, x1, 27.0)),
        "wszw_okno": cam((-12.9, 24.6, 3.1), (-10.3, 31.0, .5), 62, (x0, 27.0, x1, y1)),
        "wszw_maszyna": dict(pos=(-10.05, 32.05, 1.65), at=(-10.7, 33.2, .74), fov=46, zone=[], hold=[]),
    }, MANEKIN, "wszw_drzwi", "wszw_rzad", "wszw_okno"), (0.024, 0.021, 0.021))


# ---------------------------------------------------------- pokoje gościnne ---
def goscinne():
    """Dwa pokoje w amfiladzie. Łóżka bez pościeli i walizka, której nikt nie odebrał."""
    begin()
    x0, x1, y0, y1, ym, h = -24.6, -15.8, -1.4, 14.8, 6.7, H
    wall = wallpaper((0.085, 0.100, 0.085), (0.110, 0.125, 0.105))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("y"), CEIL("x"), (1.2, 3.9, 9.4, 12.1), "x")
    rooms.door(N, -20.3, .98, 2.10)
    gap = [(-21.2, -19.4, 2.3, .35)]
    side(Face("N", ym + .1), x0, x1, h, wall, gap, WAINS(), timber(DARK, "z")); side(Face("S", ym - .1), x0, x1, h, wall, gap, WAINS(), timber(DARK, "z"))
    bx(x0, ym - .11, h - .01, x1, ym + .11, h, timber(DARK, "x"))
    for u in (-22.4, -18.0):
        tall_window(S, u, .8, 1.3, 2.1, (0.040, 0.060, 0.050), 70)
    for u in (1.6, 10.4):
        tall_window(W, u, .8, 1.15, 2.1, (0.040, 0.060, 0.050), 55)
    bed = prefab(bare_bed, 1)
    stamp(bed, x0, 3.9, 90); stamp(bed, x1, 1.2, -90); stamp(bed, x0, 8.1, 90); discard(bed)
    bed = prefab(bare_bed, 4); stamp(bed, x1, 11.6, -90); discard(bed)
    block(x0, 3.25, x0 + 2.1, 4.55); block(x1 - 2.1, .55, x1, 1.85); block(x0, 7.45, x0 + 2.1, 8.75); block(x1 - 2.1, 10.95, x1, 12.25)
    for x, y, r in ((x0, 5.1, 90), (x1, 2.45, -90), (x0, 9.3, 90), (x1, 10.35, -90)):
        placed(x, y, r, cabinet, .55, .62, .42, None, 1); block(min(x, x + math.copysign(.46, -20 - x)), y - .3, max(x, x + math.copysign(.46, -20 - x)), y + .3)
    oil_lamp(x0 + .2, 5.1, .62, 30); oil_lamp(x1 - .2, 10.35, .62, 34)
    placed(x1, 5.1, -90, houses.wardrobe); block(x1 - .64, 4.4, x1, 5.8)
    placed(-22.9, y1, 0, cabinet, 1.4, 2.0, .55, None, 2); block(-23.65, y1 - .6, -22.15, y1)
    # walizka stoi spakowana obok łóżka, płaszcz wisi na krześle
    rooms.suitcase((-17.95, .15, .22), (.72, .24, .44), (0.10, 0.055, 0.030), 8); rooms.suitcase((-17.6, .52, .17), (.55, .20, .34), (0.07, 0.045, 0.030), -14); block(-18.35, -.05, -17.2, .68)
    rooms.chair(-21.0, .3, 200); soft((-21.0, .36, .50), (.44, .40, .07), cloth((0.06, 0.055, 0.05)), 12, .04); block(-21.3, 0, -20.7, .65)
    houses.garment(-20.2, 3.0, 40, (0.20, 0.18, 0.14), 3, 1.1)
    houses.rug(-20.2, 2.4, 2.6, 2.0, (0.035, 0.055, 0.045)); houses.rug(-20.2, 10.8, 2.6, 3.4, (0.035, 0.055, 0.045))
    placed(-17.1, y1 - .3, 0, table_set, 1.1, .55, .76); block(-17.7, y1 - .6, -16.5, y1)
    lathe((-17.35, y1 - .3, .76), [(.09, 0), (.15, .07), (.16, .08), (.13, .05), (0, .03)], flat((0.30, 0.29, 0.26), .25, .1, .2), 20); lathe((-17.0, y1 - .28, .76), [(.05, 0), (.07, .08), (.045, .20), (.055, .24)], flat((0.30, 0.29, 0.26), .25, .1, .2), 16)
    for f, u in ((E, 8.2), (E, -.5), (W, 12.8)):
        frame(f, u, 1.5, .6, .75, flat((0.075, 0.065, 0.05), .6, .4, .9))
    blood(-19.1, 8.9, .5, 6); smear((-19.2, 9.0), (-20.0, 6.0), .30, 3)
    sconce(E, 13.6, 1.9, 22, False); sconce(E, 7.6, 1.9, 0, False); sconce(W, 6.1, 1.9, 20, False)
    return room("willa_goscinne", (-20.3, 13.9), (-25, -2, -15.4, 15.2), {
        "wgos_drzwi": cam((-24.3, 7.0, 3.1), (-20.2, 12.3, .5), 70, (x0, 9.9, x1, y1)),
        "wgos_polnoc": cam((-16.3, 14.35, 3.1), (-20.5, 8.9, .5), 62, (x0, ym, x1, 9.9)),
        "wgos_lozka": cam((-16.2, 6.15, 3.1), (-20.9, 2.5, .4), 74, (x0, y0, -19.0, ym)),
        "wgos_walizka": cam((-24.1, 6.1, 3.1), (-18.3, 1.8, .4), 62, (-19.0, y0, x1, ym)),
    }, (0.021, 0.022, 0.021))


# ------------------------------------------------------------- pokój zabaw ---
def zabaw():
    """Pokój zabaw: koń na biegunach, klocki, misie na półce. Na framudze kreski ze wzrostem, które się urywają."""
    begin()
    x0, x1, y0, y1, h = -15.6, -5.2, .2, 14.8, H
    wall = wallpaper((0.140, 0.125, 0.085), (0.170, 0.150, 0.100))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, flat((0.150, 0.155, 0.140), .5, .2, .6), planks((0.135, 0.088, 0.052), .2, "y", .6), CEIL("x"), [y0 + 2.43 * k for k in range(1, 6)], "x")
    rooms.door(N, -10.4, .98, 2.10)
    for u in (-13.4, -9.0, -6.6):
        tall_window(S, u, .8, 1.2, 2.1, (0.120, 0.050, 0.045), 70)
    ink = flat((0.035, 0.03, 0.03), .8)       # kreski ze wzrostem na ścianie przy drzwiach
    for i, z in enumerate((.78, .86, .93, 1.01, 1.08, 1.12)):
        N.box(-9.66, -9.66 + (.16 if i < 5 else .22), 0, .026, z, z + .007, ink); N.box(-9.42, -9.42 + .05 + .02 * (i % 3), 0, .026, z + .005, z + .025, ink)
    houses.rug(-10.6, 7.2, 4.6, 4.0, (0.110, 0.045, 0.035))
    moved(at(-12.6, 8.6, -35), rocking_horse); block(-13.15, 8.1, -12.05, 9.15)
    toy_blocks(-9.5, 6.3, 3); block(-9.75, 6.1, -9.25, 6.5)
    # półka z misiami
    wd = planks((0.135, 0.080, 0.042), .18, "y", .6)
    for z in (.06, .55, 1.04, 1.53):
        bx(x1 - .40, 6.0, z, x1, 9.0, z + .035, wd)
    for y in (6.0, 9.0):
        bx(x1 - .40, y - .03, 0, x1, y + .03, 1.75, timber(OAK, "z"))
    bx(x1 - .42, 5.95, 1.75, x1, 9.05, 1.80, timber(DARK, "y")); block(x1 - .44, 5.95, x1, 9.05)
    fur = ((0.155, 0.095, 0.045), (0.10, 0.065, 0.04), (0.22, 0.18, 0.12), (0.075, 0.055, 0.05))
    for z, row in ((.585, (6.35, 6.85, 7.9, 8.55)), (1.075, (6.3, 7.3, 7.75, 8.6)), (1.565, (6.6, 7.1, 8.3))):
        for i, y in enumerate(row):
            moved(at(x1 - .17, y, -90 + (i * 37 % 22 - 11), z), teddy, fur[(i + int(z * 3)) % 4], .95 + .12 * ((i * 7) % 3))
    for y, c in ((6.4, (0.17, 0.045, 0.030)), (6.75, (0.06, 0.085, 0.12)), (7.2, (0.20, 0.145, 0.05)), (8.0, (0.10, 0.06, 0.035)), (8.5, (0.075, 0.095, 0.05))):
        box((x1 - .2, y, .17), (.22, .28, .14), flat(c, .7, .3, .6), 5)
    # stolik z zastawą dla lalek i trzema misiami
    placed(-7.9, 11.6, 0, table_set, .95, .7, .48); block(-8.45, 11.1, -7.35, 12.1)
    for dx, dy, r, c in ((0, .68, 0, 0), (-.78, 0, 90, 2), (.78, -.02, -90, 1)):
        bx(-7.9 + dx - .15, 11.6 + dy - .15, 0, -7.9 + dx + .15, 11.6 + dy + .15, .24, timber(OAK, "z")); moved(at(-7.9 + dx, 11.6 + dy, r, .24), teddy, fur[c], 1.25)
    block(-8.9, 11.4, -8.5, 11.8); block(-7.3, 11.4, -6.9, 11.8); block(-8.1, 12.1, -7.7, 12.5)
    for dx, dy in ((-.25, .0), (.25, .05), (0, .18), (.02, -.16)):
        plate(-7.9 + dx, 11.6 + dy, .48, .06); lathe((-7.9 + dx + .07, 11.6 + dy + .03, .48), [(.018, 0), (.026, .035), (.022, .035), (.015, .006)], flat((0.34, 0.32, 0.28), .25, .1, .2), 12)
    # kosz na piłki, kolejka, rysunki na ścianie, niskie łóżeczko na lalki
    lathe((-14.9, 13.9, 0), [(.30, 0), (.36, .40), (.38, .42), (.34, .41), (.28, .05)], flat((0.16, 0.115, 0.06), .95, .9, .7), 22); block(-15.3, 13.5, -14.5, 14.3)
    for x, y, z, r, c in ((-14.95, 13.85, .40, .14, (0.17, 0.045, 0.030)), (-14.75, 14.0, .36, .11, (0.06, 0.085, 0.12)), (-11.6, 3.3, .11, .11, (0.20, 0.145, 0.05))):
        lathe((x, y, z - r), [(r * math.sin(math.pi * i / 12), r * (1 - math.cos(math.pi * i / 12))) for i in range(13)], flat(c, .5, .3, .5), 20)
    for i, (c, L) in enumerate((((0.14, 0.035, 0.03), .22), ((0.06, 0.085, 0.10), .18), ((0.18, 0.13, 0.05), .18))):
        box((-11.9 + i * .27, 4.9 - i * .03, .085), (L, .10, .09), flat(c, .6, .3, .6), -6)
        for s in (-1, 1):
            for q in (-.06, .06):
                lathe((-11.9 + i * .27 + q, 4.9 - i * .03 + s * .052, .032), [(.032, 0), (.032, .012), (0, .012)], timber(DARK, "z"), 12, (0, s, 0))
    lathe((-11.96, 4.9, .13), [(.022, 0), (.022, .06), (.032, .075)], timber(DARK, "z"), 10)
    kids = ((0.30, 0.28, 0.22), (0.27, 0.26, 0.21), (0.31, 0.28, 0.20))
    for i, (u, z, w, hh) in enumerate(((4.0, 1.15, .36, .27), (4.5, 1.42, .30, .38), (3.45, 1.45, .36, .27), (10.4, 1.25, .30, .38), (10.9, 1.1, .36, .27))):      # rysunki: dom, słońce i za dużo czarnej kredki
        W.box(u - w / 2, u + w / 2, 0, .004, z, z + hh, flat(kids[i % 3], .9, .1, .2))
        blk, red = flat((0.02, 0.02, 0.025), .8), flat((0.22, 0.03, 0.025), .8)
        if i % 2 == 0:
            for a, b, c, d in ((-.10, .05, .10, .056), (-.10, .05, -.094, .16), (.094, .05, .10, .16), (-.12, .155, .12, .161), (-.02, .05, .02, .11)):
                W.box(u + a, u + c, 0, .0055, z + b, z + d, blk)
        else:
            rr = random.Random(i)
            for k in range(26):
                W.box(u - w * .36 + rr.random() * w * .6, u - w * .36 + rr.random() * w * .6 + .02, 0, .0055, z + .05 + k * hh * .028, z + .056 + k * hh * .028, blk)
        W.box(u - w / 2 + .04, u - w / 2 + .09, 0, .0058, z + hh - .09, z + hh - .04, red)
    placed(x0, 6.9, 90, cabinet, 1.6, .85, .45, None, 3); block(x0, 6.05, x0 + .5, 7.75); oil_lamp(x0 + .22, 7.3, .85, 40); moved(at(x0 + .24, 6.4, 80, .85), teddy, fur[1], 1.1)
    bx(-6.9, 1.0, .30, -6.0, 2.6, .34, timber(OAK, "y"))         # mała ławka pod oknem
    for x in (-6.85, -6.1):
        for y in (1.05, 2.5):
            bx(x, y, 0, x + .05, y + .05, .30, timber(OAK, "z"))
    block(-6.95, .95, -5.95, 2.65); soft((-6.45, 1.8, .37), (.8, 1.45, .06), cloth((0.12, 0.05, 0.045)), 0, .03)
    rooms.chair(-13.9, 1.6, 150); block(-14.2, 1.3, -13.6, 1.9)
    sconce(E, 3.6, 1.9, 22, False); sconce(E, 12.9, 1.9, 24, False); sconce(W, 12.4, 1.9, 26, False); sconce(W, 2.2, 1.9, 0, False)
    placed(-9.6, 8.4, 0, houses.hanging_lamp, 0, 0, 2.55, h, 62)
    return room("willa_zabaw", (-10.4, 13.9), (-16, -.2, -4.8, 15.2), {
        "wzab_drzwi": cam((-15.3, 7.0, 3.1), (-10.9, 12.3, .5), 70, (x0, 10.0, x1, y1)),
        "wzab_kon": cam((-5.6, 14.1, 3.1), (-10.7, 7.9, .4), 64, (x0, 5.0, x1, 10.0)),
        "wzab_okna": cam((-15.1, 8.3, 3.1), (-10.2, 2.6, .4), 64, (x0, y0, x1, 5.0)),
    }, (0.024, 0.021, 0.018))


ROOMS = {"willa_pietro": pietro, "willa_dziadkowie": dziadkowie, "willa_szwalnia": szwalnia, "willa_goscinne": goscinne, "willa_zabaw": zabaw}
