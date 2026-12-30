"""Domy, do których wchodzi się w demie: chata rybacka, dom przy placu z pokojem brata, sklep, dom burmistrza, kościół i większa stodoła.

Zasady jak w rooms.py. Meble stawia placed(): każdy buduje się przodem na południe wokół (0, 0), a potem trafia na swoje miejsce.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, noise

import kit
import rooms
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, material, mesh, metal, planks, rod, salt, sweep, text, timber
from rooms import BRASS, DARK, FIRE, LAMP, OAK, PINE, cloth, curtain, frame, oil_lamp, soft, wallpaper

SOLID = []


def block(x0, y0, x1, y1):
    SOLID.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def cam(pos, at, fov, *zone, grow=.3):
    return dict(pos=pos, at=at, fov=fov, zone=list(zone), hold=[(a - grow, b - grow, c + grow, d + grow) for a, b, c, d in zone])


def placed(x, y, rot, make, *a, **k):
    """Stawia mebel razem z jego światłami. rot 0: przodem na południe, 90: na wschód, 180: na północ, -90: na zachód."""
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    make(*a, **k)
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world
    for l in kit.LIGHTS[lit:]:
        l["pos"] = list(M @ Vector(l["pos"]))


class Shell:
    """Cztery ściany, podłoga i sufit z belkami. Belki biegną wzdłuż krótszego boku."""

    def __init__(self, x0, x1, y0, y1, h, wall, floor, wains=None, ceiling=(0.10, 0.063, 0.036), beams=(), top=.95, gap=None):
        """gap: (od, do, wysokość) otworu w południowej ścianie, na drzwi balkonowe."""
        SOLID.clear()
        self.box = x0, x1, y0, y1
        self.N, self.S, self.W, self.E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
        t = .25
        if floor:
            bx(x0 - t, y0 - t, -.1, x1 + t, y1 + t, 0, floor)
        for f, a, b in ((self.N, x0, x1), (self.S, x0, x1), (self.W, y0, y1), (self.E, y0, y1)):
            ax = "x" if f in (self.N, self.S) else "y"
            face = wall(ax) if callable(wall) else wall  # deski w poprzek patrzącego muszą iść wzdłuż swojej ściany
            if f is self.S and gap:
                f.box(a - t, gap[0], -t, 0, 0, h + .3, face); f.box(gap[1], b + t, -t, 0, 0, h + .3, face); f.box(gap[0], gap[1], -t, 0, gap[2], h + .3, face)
            else:
                f.box(a - t, b + t, -t, 0, 0, h + .3, face)
            for a, b in ((a, gap[0]), (gap[1], b)) if f is self.S and gap else ((a, b),):
                f.box(a, b, 0, .035, 0, .13, timber(DARK, ax))
                if wains:
                    f.box(a, b, 0, .02, 0, top, wains); f.box(a, b, 0, .045, top - .02, top + .04, timber(DARK, ax))
        if ceiling:
            bx(x0 - t, y0 - t, h, x1 + t, y1 + t, h + .1, planks(ceiling, .2, "x"))
            bm = timber((0.095, 0.056, 0.031), "y")
            for x in beams:
                bx(x - .08, y0, h - .17, x + .08, y1, h, bm)
        for r in ((x0 - 1, y0 - 1, x0 + .02, y1 + 1), (x1 - .02, y0 - 1, x1 + 1, y1 + 1), (x0 - 1, y0 - 1, x1 + 1, y0 + .04), (x0 - 1, y1 - .04, x1 + 1, y1 + 1)):
            block(*r)


FLAMES = ((-.20, .24, .8), (-.13, .36, 1.1), (-.05, .27, .9), (.02, .46, 1.3), (.09, .33, 1.0), (.17, .38, 1.1), (.23, .20, .7))  # języki ognia: gdzie, jak wysokie i jak grube
OUT, HOLE = 2, 3  # stany domu przy placu: ogień już zgasł, a potem w kominku jest dziura i mięso zaraża kawałek pokoju


# ------------------------------------------------------------------- meble ---
def hearth(w=1.30, h=.94, d=.70, top=2.7):
    """Kominek w domu przy placu. W stanie HOLE w tylnej ścianie jest dziura, w którą Marek ledwo się wciśnie (infection), a drwa leżą rozepchnięte na boki. Ogień znika w stanach OUT i HOLE."""
    st, br, soot = kit.stone((0.215, 0.20, 0.185), .62, False), kit.brick((0.17, 0.070, 0.047), (0.095, 0.045, 0.032), size=.8), kit.brick((0.045, 0.030, 0.024), (0.022, 0.016, 0.013), size=.7)
    e, k = .27, h / 1.42  # szerokość filarów, wysokość ognia i drew
    for s in (-1, 1):
        bx(s * w / 2, -d, 0, s * (w / 2 + e), 0, h, st)
        bx(s * (w / 2 - .02), -d - .05, 0, s * (w / 2 + e + .04), -d, .16, st); bx(s * (w / 2 - .02), -d - .05, h - .14, s * (w / 2 + e + .04), -d, h, st)
        bx(s * (w / 2 - .05), -d + .04, 0, s * w / 2, 0, h, soot)
    beam((-w / 2 - e - .04, -d + .11, h + .11), (w / 2 + e + .04, -d + .11, h + .11), .22, timber((0.075, 0.043, 0.024), "x"), .26)
    bx(-w / 2 - e, -d + .05, h, w / 2 + e, 0, h + .22, st)
    bx(-w / 2 - e - .10, -d - .09, h + .22, w / 2 + e + .10, 0, h + .29, timber(DARK, "x"))
    mesh([(-w / 2 - .18, -d + .16, h + .29), (w / 2 + .18, -d + .16, h + .29), (w / 2 + .18, 0, h + .29), (-w / 2 - .18, 0, h + .29), (-w * .36, -.40, top + .3), (w * .36, -.40, top + .3), (w * .36, 0, top + .3), (-w * .36, 0, top + .3)], kit.BOX_F, br, "okap")
    bx(-w / 2, -.05, 0, w / 2, 0, h, soot)
    bx(-w / 2 - .42, -d - .42, 0, w / 2 + .42, 0, .055, kit.stone((0.16, 0.15, 0.145), .55, False))
    ir, y = IRON(), -d * .48
    for s in (-1, 1):
        rod((s * w * .29, -d + .08, .055), (s * w * .29, -d + .08, .33), .018, ir); rod((s * w * .29, -d + .08, .14), (s * w * .29, -.12, .14), .015, ir)
        lathe((s * w * .29, -d + .08, .33), [(.016, 0), (.038, .027), (.028, .057), (.008, .076)], BRASS(), 10)
    bark = flat((0.03, 0.02, 0.015), .95, .9, .6)
    before = set(bpy.data.objects)
    for i, (o, z, a) in enumerate(((-.12, .19, 5), (.08, .19, -6), (-.02, .29, 9), (.01, .37, -13))):
        l = w * (.38 - .04 * i)
        rod((-l, y + o + .009 * a, z), (l, y + o - .009 * a, z), .054 - .004 * i, bark, 9)
    for q in set(bpy.data.objects) - before:
        q["bez"] = HOLE
    heap((0, y, .05), w * .33, .09, flat((0.075, 0.072, 0.068), .95, .8, .4), 3, .55)
    for i in range(7):  # popiół wysypany na płytę
        heap((-w * .3 + i * w * .11, -d - .10 - .08 * (i * 7 % 3), .055), .05 + .02 * (i % 3), .010, flat((0.085, 0.082, 0.078), .95, .8, .4), i, .7)
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    hot = glow((1.0, 0.28, 0.05), 10.0)
    for i in range(13):
        heap((-w * .32 + i * w * .053, y + .07 * math.sin(i * 2.4), .08), .065, .05, hot, i)
    for row, (o, tall) in enumerate(((.06, 1.55), (-.10, 1.15))):
        for i, (x, z, thick) in enumerate(FLAMES):
            x, z, thick = x * (1.25 - .3 * row) + .03 * row, z * tall * k, thick
            lean = .07 * math.sin(i * 2.3 + row)
            q = sweep([(x * w + lean * t * t, y + o + .04 * math.cos(i * 3), .20 + z * t) for t in (0, .25, .5, .75, 1)], .085 * thick, .04, glow((1.0, 0.25, 0.03), (1.9, 3.2)[row]), (0, 1, 0), cut=.45)
            for j, v in enumerate(q.data.vertices):
                t = (j // 8) / 4
                mid = x * w + lean * t * t
                v.co.x = mid + (v.co.x - mid) * (.75, 1.1, .8, .42, .04)[j // 8]
    for q in set(bpy.data.objects) - before:
        q.lightgroup, q.visible_shadow = "flicker", False
    lamp((0, -d - .10, .50), FIRE, 50, .18, True)
    for q in set(bpy.data.objects) - before:
        q["bez"] = (OUT, HOLE)
    for l in kit.LIGHTS[lit:]:
        l["bez"] = (OUT, HOLE)


def infection(x, y, w=1.30, d=.70):
    """Dziura w tylnej ścianie paleniska i żywe mięso, które wyszło z niej na kominek, ścianę i podłogę. (x, y): środek kominka przy ścianie, pokój jest od północy."""
    from cave import gristle, membrane, strand, throat, tissue
    before = set(bpy.data.objects)
    meat, sinew, rr = tissue(), gristle(), random.Random(12)
    c, rx, rz = Vector((x + .04, y + .05, .37)), .285, .265     # środek otworu
    # gardziel: od brzegu dziury w głąb muru i w dół, coraz ciemniej
    rings, seg, v = 40, 84, []
    for j in range(rings):
        t = j / (rings - 1)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            fold = math.sin(a * 9 + 1.5 * math.sin(a * 2) + t * 3)
            lip = max(0, 1 - t / .16)
            pit = noise.noise(Vector((3 * math.cos(a), 3 * math.sin(a), t * 9))) * .16 + noise.noise(Vector((8 * math.cos(a), 8 * math.sin(a), t * 24))) * .08
            k = (1 + .62 * lip ** 1.6) * (1 + .06 * math.sin(2 * a + 1) + .10 * fold * (1 - lip) + pit * min(1, t * 5)) * (1 - .15 * abs(math.sin(t * 17 + .4 * math.sin(a * 3))) ** 3 * min(1, t * 6))
            v.append((c.x + rx * k * math.cos(a) + .10 * t * t, c.y - 1.9 * t + .085 * math.sin(math.pi * min(1, lip * 1.05)) + .02 * fold * lip, c.z + rz * k * math.sin(a) - 1.1 * t ** 1.8))
    mesh(v, [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(rings - 1) for i in range(seg)] + [tuple(range((rings - 1) * seg, rings * seg))], meat, "gardziel", True)
    # brzeg i to, co wylazło na cegły, filary i gzyms
    balls = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        balls.append((c.x + (rx + .085) * math.cos(a), c.y + .035 + .02 * math.sin(5 * a), max(.05, c.z + (rz + .085) * math.sin(a)), .085 + .025 * math.sin(3 * a + 1)))
    growth(balls, .022, mat=meat)
    for o in set(bpy.data.objects) - before:         # od środka widać gardziel z bliska, więc ma tam osobną, dokładniejszą bryłę
        o["poza"] = "dom_gardziel"
    throat(c, rx, rz, "dom_gardziel")

    def creep(pts, r0, r1, n=26, wob=.03):
        """Odnoga pełznąca przez podane punkty, coraz cieńsza."""
        P, out = [Vector(p) for p in pts], []
        for i in range(n):
            u = i / (n - 1) * (len(P) - 1)
            k = min(int(u), len(P) - 2)
            q = P[k].lerp(P[k + 1], u - k)
            t = i / (n - 1)
            out.append((q.x + wob * math.sin(i * .9 + pts[0][0] * 7), q.y, q.z + wob * .7 * math.cos(i * 1.1 + pts[-1][0] * 5), (r0 + (r1 - r0) * t) * (1 + .18 * math.sin(i * 1.7))))
        return out
    F, B, W_ = y + d + .01, y + .06, w / 2
    arms = []
    for s in (-1, 1):
        arms.append([(c.x + s * .33, B, c.z + .1), (x + s * (W_ - .06), B + .1, .58), (x + s * (W_ - .05), F - .1, .62), (x + s * (W_ + .08), F, .74), (x + s * (W_ + .16), F + .03, 1.05), (x + s * (W_ + .02), F + .06, 1.34)])
        arms.append([(c.x + s * .30, B, c.z - .18), (x + s * (W_ - .08), B + .2, .12), (x + s * (W_ - .02), F, .10), (x + s * (W_ + .30), F + .06, .08), (x + s * (W_ + .62), F - .25, .06), (x + s * (W_ + .95), y + .10, .10)])
        arms.append([(x + s * (W_ + .30), F, .20), (x + s * (W_ + .33), y + .3, .55), (x + s * (W_ + .38), y + .06, .95), (x + s * (W_ + .55), y + .05, 1.45), (x + s * (W_ + .42), y + .05, 2.05)])
    arms += [[(c.x, B, c.z + .33), (x - .06, B + .15, .86), (x - .10, F - .05, .88), (x - .02, F + .08, 1.02), (x + .10, F + .06, 1.24)], [(x + .22, F + .05, 1.26), (x + .30, y + .42, 1.42), (x + .20, y + .42, 1.85), (x + .32, y + .42, 2.45)],
             [(x - .30, F + .02, 1.26), (x - .34, y + .42, 1.45), (x - .22, y + .42, 1.95), (x - .30, y + .42, 2.30)]]
    for k, pts in enumerate(arms):                   # każda odnoga to skręcone pasma mięśni i ścięgien, a nie jedna kiełbasa
        core, old = creep(pts, .052, .014, 34), set(bpy.data.objects)
        growth(core, .02, mat=meat)
        for m in range(5):
            line, turn = [], 2 * math.pi * m / 5 + k
            for i, (px, py, pz, pr) in enumerate(core):
                a = turn + i * .24
                q = pr * (1.25 + .35 * math.sin(i * .5 + m * 2)) + .006
                line.append(Vector((px + q * math.cos(a), py + .5 * q * math.sin(a * 1.3), max(.03, pz + q * math.sin(a)))))
            strand(line, [(.022 if m % 2 else .013) * (1 - .75 * i / (len(line) - 1)) for i in range(len(line))], sinew if m % 2 else meat, 7)
        for m in range(9):                            # i odchodzą od niej włoski, które szukają dalej
            px, py, pz, pr = core[rr.randrange(6, len(core))]
            a, line = rr.uniform(0, 6.28), []
            for i in range(rr.randint(6, 13)):
                line.append(Vector((px, py + .01, max(.03, pz))))
                px += .034 * math.cos(a); pz += .034 * math.sin(a); a += rr.uniform(-.5, .5)
            strand(line, [.007 * (1 - .8 * i / (len(line) - 1)) for i in range(len(line))], sinew, 5)
        if k in (0, 1, 3, 4, 6):                      # te wychodzą prosto z otworu i w zbliżeniu sterczałyby zza brzegu
            for o in set(bpy.data.objects) - old:
                o["poza"] = "dom_gardziel"
    # podłoga przed kominkiem: cienka, pofałdowana skóra, po której da się chodzić
    n, v, q = 120, [], []
    X0, X1, Y0, Y1 = x - 1.75, x + 1.75, y + .02, y + 2.15
    inside = {}
    for j in range(n + 1):
        for i in range(n + 1):
            px, py = X0 + (X1 - X0) * i / n, Y0 + (Y1 - Y0) * j / n
            u = Vector(((px - x) / 1.42, (py - y) / 1.72))
            edge = 1 - u.length + .34 * noise.noise(Vector((px * 1.5, py * 1.5, 3))) + .15 * noise.noise(Vector((px * 5, py * 5, 1)))
            plate = .055 if abs(px - x) < w / 2 + .42 and py < y + d + .42 else 0
            fold = noise.noise(Vector((px * 3.2, py * 3.2, 7))) * .5 + noise.noise(Vector((px * 9, py * 9, 2))) * .25 + .5
            inside[len(v)] = edge > 0
            v.append((px, py, plate + .004 + min(.020, max(0, edge) * .09) * (.35 + .9 * fold)))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            if all(inside[m] for m in (k, k + 1, k + n + 1, k + n + 2)):
                q.append((k, k + 1, k + n + 2, k + n + 1))
    mesh(v, q, meat, "skora", True)
    for i in range(46):                               # żyły biegną od dziury po podłodze i po ścianie
        a, r, thick, pts = rr.uniform(.15, math.pi - .15), rr.uniform(.35, .7), rr.choice((.007, .010, .015)), []
        for _ in range(rr.randint(12, 30)):
            px, py = x + 1.05 * r * math.cos(a), y + 1.25 * r * math.sin(a) + .1
            plate = .055 if abs(px - x) < w / 2 + .42 and py < y + d + .42 else 0
            pts.append(Vector((px, py, plate + .022)))
            r += .045; a += rr.uniform(-.17, .17)
        strand(pts, [thick * (1 - .85 * m / (len(pts) - 1)) for m in range(len(pts))], sinew if i % 3 else meat, 6)
    for i in range(26):
        s, u, z, thick, pts = rr.choice((-1, 1)), rr.uniform(.98, 1.25), rr.uniform(.2, 1.3), rr.choice((.006, .009, .013)), []
        for _ in range(rr.randint(10, 24)):
            pts.append(Vector((x + s * u, y + .035, z)))
            u += rr.uniform(-.01, .055); z += rr.uniform(-.03, .075)
        strand(pts, [thick * (1 - .85 * m / (len(pts) - 1)) for m in range(len(pts))], sinew if i % 3 else meat, 6)
    for s in (-1, 1):                                 # rozepchnięte drwa i popiół
        for i, (o, z, a) in enumerate(((.20, .11, 62), (.42, .11, 80))):
            t = math.radians(a * s)
            p = Vector((x + s * (.50 + .03 * i), y + o, z))
            rod(p - Vector((math.cos(t), math.sin(t), -.10 * i)) * .22, p + Vector((math.cos(t), math.sin(t), .16)) * .22, .046, flat((0.03, 0.02, 0.015), .95, .9, .6), 9)
    for o in set(bpy.data.objects) - before:
        o["stan"] = HOLE
    lit = len(kit.LIGHTS)
    a = lamp((c.x + .02, c.y - .55, c.z - .02), (1.0, 0.09, 0.04), 2.6, .08, True); b = lamp((x, F + .35, .95), (1.0, 0.20, 0.10), 2.6, .25, True)
    a["poza"] = "dom_gardziel"
    for o in (a, b):
        o["stan"] = HOLE
    for l in kit.LIGHTS[lit:]:
        l["stan"], l["ukryte"] = HOLE, True
    # w murze za dziurą robi się prawdziwy otwór: każda bryła, która tam stoi, ma w tym stanie wyciętą kopię
    bpy.context.view_layer.update()
    cutter = lathe((c.x, y + .30, c.z), [(.36, 0), (.36, 1.0)], meat, 40, (0, -1, 0))
    cutter.scale = (rx / .30 * .98, rz / .30 * .98, 1)
    cutter.hide_render = True
    bpy.context.view_layer.update()
    for o in before:
        if o.type != "MESH" or o.name.startswith("skora"):
            continue
        box_ = [o.matrix_world @ Vector(p) for p in o.bound_box]
        lo, hi = [min(p[k] for p in box_) for k in range(3)], [max(p[k] for p in box_) for k in range(3)]
        if lo[1] <= y + .055 and hi[1] >= y - .3 and hi[1] <= y + .06 and lo[0] < c.x + rx and hi[0] > c.x - rx and lo[2] < c.z + rz and hi[2] > c.z - rz:
            t = o.copy(); t.data = o.data.copy()
            bpy.context.scene.collection.objects.link(t)
            m = t.modifiers.new("otwor", "BOOLEAN")
            m.operation, m.object, m.solver = "DIFFERENCE", cutter, "EXACT"
            o["bez"], t["stan"] = HOLE, HOLE


def fallen(x, y, rot, back=True):
    """Wywrócone krzesło: na oparciu albo na boku."""
    before = set(bpy.data.objects)
    rooms.chair(0, 0, 0)
    M = Matrix.Translation((x, y, .20 if back else .205)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(math.radians(-86 if back else 88), 4, "X" if back else "Y")
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


TINTS = ((0.13, 0.030, 0.025), (0.035, 0.060, 0.045), (0.040, 0.045, 0.085), (0.16, 0.10, 0.045), (0.075, 0.045, 0.028), (0.20, 0.17, 0.11), (0.09, 0.02, 0.05))


def dropped(x, y, rot, seed=0, z=.0, spread=False):
    """Książka na podłodze: zamknięta albo otwarta grzbietem do dołu."""
    rr = random.Random(seed)
    c, w, d = flat(TINTS[seed % len(TINTS)], .7, .2, .35), rr.uniform(.15, .19), rr.uniform(.21, .26)
    leaf = flat((0.40, 0.36, 0.26), .9, .1, .3)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    parts = []
    if not spread:
        t = rr.uniform(.025, .05)
        parts += [box((0, 0, 0), (w, d, .005), c), box((0, 0, .005), (w * .94, d * .95, t), leaf), box((0, 0, .005 + t), (w, d, .005), c), box((-w / 2, 0, 0), (.007, d, t + .01), c)]
    else:
        parts.append(box((0, 0, 0), (w * 2.05, d, .006), c))
        for s in (-1, 1):  # kartki wybrzuszają się przy grzbiecie
            n, v = 8, []
            for i in range(n + 1):
                a = i / n
                k = .010 + .032 * math.sin(math.pi * min(1, a * 1.15)) ** .7 * (1 - .55 * a) + .004 * rr.random()
                v += [(s * a * w * .97, -d * .48, k), (s * a * w * .97, d * .48, k + .003 * rr.random())]
            parts.append(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], leaf, "kartki", True))
            ink = flat((0.10, 0.09, 0.08), .9)
            for i in range(7):
                y_ = d * (.36 - i * .11)
                parts.append(beam((s * w * .22, y_, .034), (s * w * (.62 + .2 * rr.random()), y_, .026), .008, ink, .002))
    for o in parts:
        o.matrix_world = M @ o.matrix_world


def shards(x, y, r, n, mat, seed=0):
    rr = random.Random(seed)
    for i in range(n):
        a, k, t = rr.uniform(0, 6.28), r * rr.random() ** .6, rr.uniform(.012, .035)
        px, py, turn = x + k * math.cos(a), y + k * math.sin(a), rr.uniform(0, 6.28)
        q = [(px + t * m * math.cos(turn + b), py + t * m * math.sin(turn + b), .010 + rr.uniform(0, .016)) for b, m in ((0, 1.2), (2.0, .8), (4.1, 1.0))]
        mesh(q + [(a_, b_, c_ + .005) for a_, b_, c_ in q], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], mat, "odlamek")


def broken_wine(x, y, rot=0):
    """Rozbita butelka wina: denko i szyjka osobno, odłamki i kałuża."""
    glass, wine = flat((0.010, 0.035, 0.016), .10, .05, .3), flat((0.050, 0.004, 0.010), .10, .1, .4)
    rr = random.Random(6)
    ph = [rr.uniform(0, 6.28) for _ in range(3)]
    ring = lambda k: [(x + k * (1 + .24 * math.sin(2 * t + ph[0]) + .15 * math.sin(5 * t + ph[1])) * math.cos(t), y + k * .72 * (1 + .20 * math.sin(3 * t + ph[2]) + .10 * math.sin(7 * t)) * math.sin(t), .005) for t in (2 * math.pi * i / 30 for i in range(30))]
    mesh([(x, y, .007)] + ring(.40), [(0, i + 1, (i + 1) % 30 + 1) for i in range(30)], wine, "wino")
    for i in range(12):
        a, k = rr.uniform(0, 6.28), rr.uniform(.42, .85)
        heap((x + k * math.cos(a), y + k * .8 * math.sin(a), .002), rr.uniform(.012, .035), .005, wine, i, .8)
    a = math.radians(rot)
    u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    o = Vector((x, y, .042)) + v * .10
    lathe(tuple(o), [(.036, 0), (.040, .012), (.040, .12), (.037, .15)], glass, 14, tuple(u))
    for i in range(5):  # poszarpany brzeg
        t = 2 * math.pi * i / 5
        side = v * math.cos(t) + Vector((0, 0, 1)) * math.sin(t)
        beam(tuple(o + u * .14 + side * .036), tuple(o + u * (.17 + .02 * (i % 3)) + side * .035), .022, glass, .004)
    lathe(tuple(Vector((x, y, .018)) - v * .22 + u * .10), [(.034, 0), (.016, .06), (.014, .13), (.017, .14)], glass, 12, tuple((u + v * .6).normalized()))
    shards(x, y, .42, 26, glass, 4)


@material
def old_floor(g, c=(0.115, 0.074, 0.043), width=.21):
    """Stara, brudna podłoga: deski w różnych odcieniach, starte środkiem, z plamami i brudem w szparach."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    vec = g.n("CombineXYZ", {0: s.outputs[0], 1: s.outputs[1]}).outputs[0]
    t = g.n("TexBrick", {"Vector": vec, "Color1": tuple(v * 1.25 for v in c), "Color2": tuple(v * .42 for v in c), "Mortar": (0.004, 0.003, 0.003), "Scale": 1.0, "Mortar Size": .016, "Mortar Smooth": .25, "Brick Width": 1.9, "Row Height": width})
    grain = g.noise(g.n("CombineXYZ", {0: g.math("MULTIPLY", s.outputs[0], 1.2), 1: g.math("MULTIPLY", s.outputs[1], 24.0)}).outputs[0], 1.6, 6.0, .7)
    k = g.step(grain, .3, .72, .45, 1.35)
    col = g.mix(1.0, t.outputs[0], g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    big, small = g.noise(g.pos(), 1.1, 8, .72), g.noise(g.pos(), 6.5, 7, .75)
    dirt = g.step(g.math("ADD", g.math("MULTIPLY", big, .7), g.math("MULTIPLY", small, .45)), .50, .70)
    col = g.mix(g.math("MULTIPLY", dirt, .82), col, (0.020, 0.016, 0.012))
    pale = g.step(g.noise(g.pos(), .8, 6, .7), .56, .70, 0, .38)  # kurz i starta politura
    col = g.mix(pale, col, (0.185, 0.160, 0.125))
    h = g.math("SUBTRACT", g.math("MULTIPLY", grain, .55), g.math("MULTIPLY", t.outputs[1], 2.4))
    g.out(col, g.step(big, .4, .7, .85, .48), g.bump(h, .85, .02))


def warped(pts, c=(0.12, 0.077, 0.045)):
    """Odstające deski: (x, y, długość, obrót, przechył)."""
    for i, (x, y, L, r, t) in enumerate(pts):
        bx(x - L / 2 + .04, y - .09, .001, x + L / 2 - .10, y + .07, .004, flat((0.006, 0.005, 0.004), .95))
        box((x, y + .05 * (i % 2), .012 + L / 2 * abs(math.sin(math.radians(t)))), (L, .19, .022), timber(tuple(v * (1.25 - .2 * (i % 3)) for v in c), "x"), r, 0, t)


def fireplace(w=1.5, h=1.15, lit=True, brick=(0.19, 0.075, 0.05), top=2.7):
    """Kominek przy ścianie, palenisko od południa."""
    st, br = kit.stone((0.23, 0.215, 0.20), .7, False), kit.brick(brick, tuple(v * .6 for v in brick), size=.8)
    for s in (-1, 1):
        bx(s * w / 2, -.55, 0, s * (w / 2 + .32), 0, h + .12, st)
    bx(-w / 2 - .32, -.55, h, w / 2 + .32, 0, h + .26, st)
    bx(-w / 2 - .46, -.68, h + .26, w / 2 + .46, 0, h + .36, timber(DARK, "x"))
    mesh([(-w / 2 - .3, -.5, h + .36), (w / 2 + .3, -.5, h + .36), (w / 2 + .3, 0, h + .36), (-w / 2 - .3, 0, h + .36), (-w * .3, -.34, top + .3), (w * .3, -.34, top + .3), (w * .3, 0, top + .3), (-w * .3, 0, top + .3)], kit.BOX_F, br, "okap")
    bx(-w / 2, -.06, 0, w / 2, 0, h, flat((0.02, 0.017, 0.015), .95))
    bx(-w / 2 - .5, -1.05, 0, w / 2 + .5, 0, .05, kit.stone((0.17, 0.16, 0.155), .6, False))
    ir = IRON()
    for s in (-1, 1):
        rod((s * w * .28, -.46, .05), (s * w * .28, -.46, .34), .02, ir); rod((s * w * .28, -.46, .16), (s * w * .28, -.08, .16), .016, ir)
        lathe((s * w * .28, -.46, .34), [(.02, 0), (.04, .03), (.03, .06), (.01, .08)], BRASS(), 10)
    bark, hot = flat((0.03, 0.02, 0.015), .95, .9, .6), glow((1.0, 0.28, 0.05), 10.0)
    for i, (y, z, a) in enumerate(((-.36, .22, 4), (-.20, .22, -5), (-.29, .33, 9))):
        d = w * .36
        rod((-d, y + .012 * a, z), (d, y - .012 * a, z), .058, bark, 9)
    if lit:
        for i in range(9):
            q = heap((-w * .3 + i * w * .075, -.27 + .05 * math.sin(i * 2.4), .05), .085, .06, hot, i)
            q.lightgroup, q.visible_shadow = "flicker", False
        for i, (x, z, k) in enumerate(FLAMES):
            lean = .05 * math.sin(i * 2.3)
            q = sweep([(x * w + lean * t * t, -.27 + .04 * math.cos(i * 3), .24 + z * t) for t in (0, .25, .5, .75, 1)], .10 * k, .05, glow((1.0, 0.30, 0.04), 5.5), (0, 1, 0), cut=.45)
            for j, v in enumerate(q.data.vertices):
                t = (j // 8) / 4
                mid = x * w + lean * t * t
                v.co.x = mid + (v.co.x - mid) * (.75, 1.1, .8, .42, .04)[j // 8]
            q.lightgroup, q.visible_shadow = "flicker", False
        lamp((0, -.62, .55), FIRE, 46, .16, True)
    else:
        heap((0, -.27, .05), w * .3, .10, flat((0.06, 0.058, 0.055), .95, .8, .4), 3, .5)


def shelf(L, z, d, mat, y=0):
    """Półka na ścianie z dwoma wspornikami."""
    bx(-L / 2, y - d, z, L / 2, y, z + .03, mat)
    for s in (-1, 1):
        beam((s * (L / 2 - .12), y - .02, z - .20), (s * (L / 2 - .12), y - d + .04, z), .03, mat)


def jar(x, y, z, r, h, inner):
    lathe((x, y, z), [(r, 0), (r * 1.05, .02), (r * 1.05, h * .8), (r * .8, h * .92), (r * .8, h)], kit.glass(), 12)
    lathe((x, y, z + .004), [(r * .94, 0), (r * .94, h * .55), (.01, h * .6)], inner, 12)


def bottle(x, y, z, c=(0.012, 0.03, 0.016), h=.27):
    lathe((x, y, z), [(.036, 0), (.038, .01), (.038, h * .56), (.014, h * .74), (.013, h * .97), (.016, h)], flat(c, .16, .05, .3), 12)


def tin(x, y, z, r, h, c):
    lathe((x, y, z), [(r, 0), (r, h), (r * .85, h + .004)], metal(c, .72, .45), 12)


def plate(x, y, z, r=.12):
    lathe((x, y, z), [(r * .55, 0), (r * .62, .006), (r, .02), (r * .98, .024), (r * .6, .012), (.005, .012)], flat((0.42, 0.40, 0.35), .35, .1, .3), 16)


def paper(x, y, z, rot=0, w=.15, d=.21):
    box((x, y, z), (w, d, .003), flat((0.50, 0.46, 0.35), .9, .1, .25), rot)


def cabinet(L, h, d, mat=None, doors=2):
    """Szafka z drzwiczkami, przodem na południe."""
    wd, tp = mat or planks((0.12, 0.070, 0.037), .16, "z", .6), timber(DARK, "x")
    bx(-L / 2, -d, .06, L / 2, 0, h - .03, wd); bx(-L / 2 - .03, -d - .03, h - .03, L / 2 + .03, 0, h, tp); bx(-L / 2 + .02, -d + .03, 0, L / 2 - .02, 0, .06, tp)
    for i in range(doors):
        a, b = -L / 2 + .03 + i * (L - .06) / doors, -L / 2 + .03 + (i + 1) * (L - .06) / doors
        bx(a + .015, -d - .018, .10, b - .015, -d, h - .07, timber(OAK, "z"))
        lathe((b - .06 if i % 2 == 0 else a + .06, -d - .018, h * .55), [(.008, 0), (.018, .012), (.010, .026)], BRASS(), 8, (0, -1, 0))


def table_set(w, d, h=.76):
    """Stół o środku w (0, 0)."""
    rooms.table(-w / 2, -d / 2, w / 2, d / 2, h, False)


def chair_down():
    """Przewrócone krzesło."""
    rooms.chair(0, 0, 0)


def chandelier(z, n=6, r=.55, power=70):
    ir = IRON()
    rod((0, 0, z), (0, 0, z + 1.6), .012, ir, 6); lathe((0, 0, z - .08), [(.02, 0), (.06, .04), (.05, .12), (.02, .18)], ir, 12)
    ring = [(r * math.cos(2 * math.pi * i / 24), r * math.sin(2 * math.pi * i / 24), z + .02) for i in range(24)]
    sweep(ring, .025, .04, ir, closed=True)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = r * math.cos(a), r * math.sin(a)
        rod((0, 0, z + .02), (x, y, z + .02), .010, ir, 6); lathe((x, y, z + .04), [(.045, 0), (.05, .012), (.02, .016)], ir, 10)
        lathe((x, y, z + .055), [(.015, 0), (.014, .09)], flat((0.55, 0.50, 0.38), .5), 8)
        if power:
            lathe((x, y, z + .15), [(.003, 0), (.010, .016), (.006, .036), (.001, .052)], glow((1.0, 0.66, 0.28), 30.0), 8).visible_shadow = False
    if power:
        lamp((0, 0, z + .26), LAMP, power, .35)


def hanging_lamp(x, y, z, top, power):
    rod((x, y, z + .3), (x, y, top), .008, IRON(), 6)
    lathe((x, y, z + .16), [(.22, 0), (.17, .05), (.05, .11), (.025, .14)], metal((0.045, 0.06, 0.05), .7, .5), 18)
    lathe((x, y, z + .02), [(.03, 0), (.05, .04), (.045, .10), (.03, .16)], glow((1.0, 0.62, 0.26), 9.0) if power else kit.glass(), 12).visible_shadow = False
    lathe((x, y, z - .06), [(.04, 0), (.055, .03), (.03, .08)], BRASS(), 12)
    if power:
        lamp((x, y, z), LAMP, power, .07)


def candles(pts, power=0.0, seed=1, lit=99):
    """lit: ile pierwszych się pali, reszta zgasła."""
    rr, wax = random.Random(seed), flat((0.52, 0.47, 0.35), .5)
    for i, (x, y, z) in enumerate(pts):
        h = rr.uniform(.05, .20)
        lathe((x, y, z), [(.035, 0), (.026, .008), (.020, .012), (.018, h), (.006, h + .002)], wax, 10)
        if i < lit:
            lathe((x, y, z + h + .006), [(.003, 0), (.010, .016), (.006, .036), (.001, .052)], glow((1.0, 0.66, 0.28), 30.0), 8).visible_shadow = False
    pts = pts[:lit]
    if power and pts:
        n = len(pts)
        lamp((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, max(p[2] for p in pts) + .32), LAMP, power, .12)


@material
def gore(g, length=0.0):
    """Zaschnięta krew. Pokrywa podłogę nierówno, więc między plamami widać deski. length: długość smugi w metrach, 0 to kałuża.

    Smuga ma w UV (postęp 0..1, szerokość 0..1), a kałuża położenie względem środka."""
    uv = g.n("SeparateXYZ", {0: g.n("TexCoord").outputs["UV"]})
    grain, rough = g.noise(g.pos(), 34, 4, .7), g.noise(g.pos(), 5.5, 5, .7)
    if length:
        t, v = uv.outputs[0], uv.outputs[1]
        side = g.math("ABSOLUTE", g.math("MULTIPLY", g.math("SUBTRACT", v, .5), 2.0))
        ends = g.math("MULTIPLY", g.step(t, 0.0, .10), g.step(t, 1.0, .80))
        hair = g.noise(g.n("CombineXYZ", {0: g.math("MULTIPLY", t, length * 1.6), 1: g.math("MULTIPLY", v, 17.0), 2: length}).outputs[0], 1.0, 3, .65)
        heels = g.step(g.math("ABSOLUTE", g.math("SUBTRACT", side, .42)), .30, .02, 0.0, .30)  # ciągnięte nogi zostawiają dwa mocniejsze pasy
        body = g.math("ADD", g.step(side, 1.0, .25, 0.0, .50), heels)
        body = g.math("ADD", body, g.math("MULTIPLY", g.math("SUBTRACT", hair, .5), 2.6))
        body = g.math("ADD", body, g.math("MULTIPLY", g.math("SUBTRACT", rough, .5), 1.3))
        body = g.math("SUBTRACT", body, g.math("MULTIPLY", g.math("SUBTRACT", 1.0, ends), .9))
        cover = g.step(g.math("ADD", body, g.math("MULTIPLY", g.math("SUBTRACT", grain, .5), .7)), .30, .62, 0.0, .93)
        thick, wet = g.step(body, .4, 1.1), .62
    else:
        r = g.math("SQRT", g.math("ADD", g.math("POWER", uv.outputs[0], 2.0), g.math("POWER", uv.outputs[1], 2.0)))
        body = g.math("ADD", g.math("SUBTRACT", .80, r), g.math("MULTIPLY", g.math("SUBTRACT", rough, .5), .85))
        cover = g.step(g.math("ADD", body, g.math("MULTIPLY", g.math("SUBTRACT", grain, .5), .10)), .0, .07, 0.0, .97)
        thick, wet = g.step(body, .10, .45), g.step(body, .15, .50, .75, .20)
    col = g.mix(thick, (0.060, 0.012, 0.008), (0.020, 0.0035, 0.003))
    skin = g.n("BsdfPrincipled", {"Base Color": col, "Roughness": wet, "Normal": g.bump(grain, .25, .004)})
    both = g.n("MixShader", {0: cover, 1: g.n("BsdfTransparent").outputs[0], 2: skin.outputs[0]})
    g.t.links.new(both.outputs[0], g.n("OutputMaterial").inputs[0])


def _soaked(v, f, uv, mat):
    """Siatka z jedną parą UV na wierzchołek."""
    ob = mesh(v, f, mat, "krew")
    layer = ob.data.uv_layers.new()
    for l in ob.data.loops:
        layer.data[l.index].uv = uv[l.vertex_index]
    return ob


def blood(x, y, r, seed=0, z=.004):
    """Zaschnięta kałuża i kilka kropel dookoła."""
    rr, n = random.Random(seed), 28
    spots = [(0, 0, r * 1.45, 1.0)]
    for _ in range(9):
        a, d, k = rr.uniform(0, 6.28), r * rr.uniform(1.15, 1.9), r * rr.uniform(.05, .17)
        spots.append((d * math.cos(a), d * math.sin(a), k, rr.uniform(.6, 1.0)))
    for i, (dx, dy, k, flat_) in enumerate(spots):
        ph = [rr.uniform(0, 6.28) for _ in range(2)]
        ring = [(1 + .16 * math.sin(2 * t + ph[0]) + .09 * math.sin(3 * t + ph[1])) for t in (2 * math.pi * q / n for q in range(n))]
        v = [(x + dx, y + dy, z + .0004 * i)] + [(x + dx + k * ring[q] * math.cos(2 * math.pi * q / n), y + dy + k * flat_ * ring[q] * math.sin(2 * math.pi * q / n), z + .0004 * i) for q in range(n)]
        uv = [(0, 0)] + [(math.cos(2 * math.pi * q / n), math.sin(2 * math.pi * q / n)) for q in range(n)]
        _soaked(v, [(0, q + 1, (q + 1) % n + 1) for q in range(n)], uv, gore())


def smear(a, b, w, seed=0):
    """Ślad po ciągnięciu ciała: porwany, z prześwitującą podłogą i kroplami po bokach."""
    rr, n = random.Random(seed), 22
    a, b = Vector((*a, .003)), Vector((*b, .003))
    s, length = (b - a).cross(Vector((0, 0, 1))).normalized(), round((b - a).length, 1)
    v, uv = [], []
    for i in range(n + 1):
        t = i / n
        p, k = a.lerp(b, t) + s * .10 * math.sin(t * 11.2 + seed), w * rr.uniform(.62, .80)
        v += [p - s * k, p + s * k]
        uv += [(t, 0.0), (t, 1.0)]
    _soaked(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], uv, gore(max(.1, length)))
    for i in range(int(6 * length)):
        p = a.lerp(b, rr.random()) + s * rr.choice((-1, 1)) * w * rr.uniform(.5, 1.1)
        k = rr.uniform(.010, .035)
        ring = [(math.cos(2 * math.pi * q / 10), math.sin(2 * math.pi * q / 10)) for q in range(10)]
        _soaked([(p.x, p.y, .0046)] + [(p.x + k * 1.4 * c, p.y + k * 1.4 * d, .0046) for c, d in ring], [(0, q + 1, (q + 1) % 10 + 1) for q in range(10)], [(0, 0)] + ring, gore())


def boards(f, u, z, w, h, seed=0):
    """Okno zabite deskami od środka."""
    rr = random.Random(seed)
    f.box(u - w / 2, u + w / 2, 0, .012, z, z + h, rooms.pane(f))
    fr = timber(DARK, "z")
    for a, b, c, d in ((u - w / 2 - .08, u - w / 2, z - .08, z + h + .08), (u + w / 2, u + w / 2 + .08, z - .08, z + h + .08), (u - w / 2, u + w / 2, z - .08, z), (u - w / 2, u + w / 2, z + h, z + h + .08)):
        f.box(a, b, 0, .06, c, d, fr)
    n = round(h / .24)
    for i in range(n):
        k = z + (i + .5) * h / n
        if rr.random() < .15:
            continue
        beam(f.p(u - w / 2 - .16, .085, k + rr.uniform(-.06, .06)), f.p(u + w / 2 + .16, .085, k + rr.uniform(-.06, .06)), .03, planks((0.17, 0.12, 0.075), .2, "x"), .16)


def rug(x, y, w, d, c=(0.13, 0.028, 0.022)):
    for k, (q, m) in enumerate(((0, (0.22, 0.17, 0.10)), (.06, c), (.20, (0.030, 0.036, 0.050)), (.26, tuple(v * 1.15 for v in c)))):
        bx(x - w / 2 + q, y - d / 2 + q, 0, x + w / 2 - q, y + d / 2 - q, .006 + k * .0025, cloth(m))
    for i in range(3):
        o = bx(-.16, -.16, .013, .16, .16, .016, cloth((0.24, 0.17, 0.08)))
        o.matrix_world = Matrix.Translation((x + (i - 1) * w * .27, y, 0)) @ Matrix.Rotation(math.radians(45), 4, "Z")


def net(x, y, r, seed=0):
    """Zwinięta sieć rybacka."""
    rr, m = random.Random(seed), flat((0.12, 0.115, 0.08), .95, 1.0, .6)
    heap((x, y, 0), r, r * .55, flat((0.055, 0.052, 0.036), .95, 1.0, .7), seed, .8)
    for i in range(16):
        a, b = rr.uniform(0, 6.28), rr.uniform(0, 6.28)
        p, q = Vector((x + r * .9 * math.cos(a), y + r * .7 * math.sin(a), .03)), Vector((x + r * .9 * math.cos(b), y + r * .7 * math.sin(b), .03))
        t = Vector((x + rr.uniform(-.1, .1), y + rr.uniform(-.1, .1), r * rr.uniform(.45, .6)))
        sweep([p, p.lerp(t, .6) + Vector((0, 0, r * .16)), t, q.lerp(t, .6) + Vector((0, 0, r * .16)), q], .013, .013, m)
    for i in range(5):  # pływaki
        a = rr.uniform(0, 6.28)
        lathe((x + r * .7 * math.cos(a), y + r * .6 * math.sin(a), r * .22), [(.01, 0), (.045, .03), (.045, .07), (.01, .10)], flat((0.22, 0.07, 0.03), .7), 10)


# --------------------------------------------------------------------- 1 ---
def chata():
    """Chata rybacka w porcie (1). Drzwi od zachodu, drabina na piętro zasypana."""
    x0, x1, y0, y1, h = -3.0, 3.0, -2.3, 2.3, 2.5
    s = Shell(x0, x1, y0, y1, h, planks((0.155, 0.105, 0.062), .20, "z", .7), planks((0.13, 0.085, 0.05), .22, "x", .7), beams=(-1.7, -.35, 1.0))
    rooms.door(s.W, -.75)
    rooms.window(s.S, 1.2, 1.05, .85, 1.0, (0.10, 0.11, 0.08)); rooms.daylight((1.2, y0 + .3, 1.6), 7, 6.5)
    boards(s.N, .55, 1.05, .8, 1.0, 3)

    rooms.bed(x0 + .06, y1 - 1.02); block(x0, y1 - 1.12, x0 + 2.1, y1)
    # biurko w północno-wschodnim rogu
    placed(2.05, y1 - .36, 0, table_set, 1.45, .62); block(1.25, y1 - .74, x1, y1)
    oil_lamp(2.55, y1 - .22, .76, 22)
    paper(1.95, y1 - .40, .76, 8); paper(2.12, y1 - .34, .763, -14); paper(1.70, y1 - .30, .76, 31)
    bottle(1.45, y1 - .18, .76); bottle(1.55, y1 - .12, .76, (0.03, 0.018, 0.01)); plate(2.3, y1 - .50, .76)
    for i in range(3):
        box((2.75, y1 - .20, .76 + i * .04), (.24, .17, .038), flat(((0.05, 0.06, 0.09), (0.13, 0.03, 0.025), (0.16, 0.10, 0.045))[i], .7), 9 * i - 7)
    rooms.chair(1.75, y1 - 1.05, 160); block(1.55, y1 - 1.26, 1.95, y1 - .7)
    frame(s.N, 2.25, 1.35, .62, .46, rooms.picture(rooms.os.path.join(rooms.ROOT, "assets", "ui", "mapa.png")))
    # tablica z narzędziami na południowej ścianie, pod nią warsztat
    placed(-.75, y0, 180, cabinet, 1.35, .84, .50, None, 3); block(-1.46, y0, -.04, y0 + .56)
    s.S.box(-1.4, -.1, 0, .03, 1.15, 1.95, planks((0.10, 0.066, 0.04), .16, "x"))
    ir, wd = metal((0.12, 0.11, 0.11), .62, .4), timber(OAK, "z")
    for u, L in ((-1.25, .42), (-.30, .34)):  # młotek i hak
        rod(s.S.p(u, .06, 1.30), s.S.p(u, .06, 1.30 + L), .016, wd); s.S.box(u - .08, u + .08, .035, .085, 1.30 + L - .02, 1.35 + L, ir)
    lathe(s.S.p(-.55, .05, 1.62), [(.12, 0), (.12, .02), (.09, .02), (.09, 0)], ir, 16, (0, 1, 0))
    for i in range(5):
        tin(-1.25 + i * .14, y0 + .14 + .04 * (i % 2), .84, .045, .10 + .03 * (i % 3), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    # drabina na piętro, klapa zastawiona
    for a in (2.35, 2.85):
        beam((a, -.10, 0), (a, .30, h), .06, timber(PINE, "z"))
    for i in range(8):
        rod((2.35, -.10 + .4 * (i * .3 + .25) / h, i * .3 + .25), (2.85, -.10 + .4 * (i * .3 + .25) / h, i * .3 + .25), .018, wd)
    bx(2.2, -.1, h - .19, 3.0, .75, h - .15, planks((0.10, 0.066, 0.04), .16, "x")); block(2.2, -.22, x1, .55)
    # beczki, skrzynie, sieci i śmieci
    kit.barrel(2.55, -1.85, 0, .30, .88); kit.barrel(1.9, -1.98, 0, .27, .80); block(1.6, y0, x1, -1.5)
    net(2.35, -.95, .50, 4); block(1.98, -1.5, x1, -.6)
    kit.crate(x0 + .36, y0 + .36, 0, .58, 5); kit.crate(x0 + .34, y0 + .34, .58, .42, -12); block(x0, y0, x0 + .72, y0 + .72)
    rr = random.Random(5)
    for i in range(22):
        x, y = rr.uniform(-1.8, 1.4), rr.uniform(-1.4, .9)
        if i % 3 == 0:
            paper(x, y, .002 + i * .0004, rr.uniform(0, 180))
        elif i % 3 == 1:
            lathe((x, y, .035), [(.034, -.05), (.034, .05)], metal((0.18, 0.16, 0.12), .55, .5), 10, (math.cos(i), math.sin(i), 0))
        else:
            heap((x, y, 0), rr.uniform(.03, .07), .02, flat((0.10, 0.075, 0.045), .95), i)
    # wędzone ryby pod belką
    rod((-2.7, 1.95, 2.20), (-.2, 1.95, 2.20), .012, ir)
    for i in range(8):
        x = -2.55 + i * .30
        q = lathe((x, 1.95, 1.84), [(.004, 0), (.035, .02), (.018, .06), (.045, .16), (.04, .24), (.012, .33), (.004, .35)], flat((0.13, 0.085, 0.04), .35, .4, .6), 10)
        q.scale = (.55, 1.25, 1.0)
    hanging_lamp(-.3, -.35, 1.95, h, 0)
    return dict(offset=(60, -150, 0), map=(556, 632), ambient=(0.024, 0.020, 0.016), fire=False, solid=list(SOLID), start=(-2.2, -.75), day=True, cameras={
        "chata_wejscie": cam((2.55, 1.35, 2.22), (-1.35, -.75, .62), 62, (x0, y0, .55, y1)),
        "chata_biurko": cam((-2.55, -1.75, 2.24), (1.55, .80, .72), 56, (.55, y0, x1, y1))})


# --------------------------------------------------------------------- 5 ---
@material
def rotten(g):
    """Ta sama tapeta, gdy dom zacznie gnić: czarna pleśń, mokre zacieki i odchodzące płaty."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    u = g.math("ADD", s.outputs[0], s.outputs[1])
    stripe = g.step(g.math("SINE", g.math("MULTIPLY", u, 2 * math.pi / .24)), -.12, .12)
    col = g.mix(stripe, (0.105, 0.078, 0.046), (0.135, 0.108, 0.062))
    big, small, run = g.noise(g.pos(), 1.3, 8, .72), g.noise(g.pos(), 9, 7, .75), g.noise(g.scaled(g.pos(), (5, 5, .28)), 1.4, 6, .7)
    col = g.mix(g.step(run, .46, .66, 0, .85), col, (0.040, 0.020, 0.010))
    peel = g.step(big, .60, .615)
    col = g.mix(peel, col, g.mix(small, (0.050, 0.036, 0.026), (0.115, 0.088, 0.060)))
    mould = g.step(g.math("ADD", g.math("MULTIPLY", big, .75), g.math("MULTIPLY", small, .45)), .52, .64)
    col = g.mix(mould, col, g.mix(small, (0.006, 0.008, 0.006), (0.030, 0.036, 0.022)))
    g.out(col, g.step(run, .45, .65, .9, .28), g.bump(g.math("ADD", g.math("MULTIPLY", small, .7), peel), .7, .025))


@material
def rotten_wood(g):
    """Deski, które zmiękły i poczerniały."""
    big, small = g.noise(g.pos(), 1.6, 8, .72), g.noise(g.scaled(g.pos(), (7, 7, 1.2)), 1.6, 6, .7)
    col = g.mix(small, (0.014, 0.010, 0.007), (0.075, 0.050, 0.030))
    col = g.mix(g.step(big, .52, .66), col, (0.022, 0.028, 0.015))
    g.out(col, g.step(big, .42, .60, .75, .22), g.bump(g.math("ADD", big, small), .9, .04))


def family_photo():
    """Stara fotografia: dwoje starszych ludzi, kobieta, dziewczynka, mężczyzna i pies. Twarz mężczyzny ktoś zamazał."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("L", (520, 400), 118)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 285, 520, 400), fill=84); d.rectangle((40, 40, 210, 250), fill=92); d.rectangle((60, 60, 190, 235), fill=150); d.line((125, 60, 125, 235), fill=92, width=8); d.rectangle((330, 20, 500, 290), fill=100)

    def person(x, y, k, coat, hair, dress=False, seated=False):
        """x, y: środek twarzy, k: jej promień."""
        bottom = y + k * (6.0 if seated else 9.4 if dress else 8.6)
        d.polygon([(x - k * 1.0, y + k * 1.5), (x + k * 1.0, y + k * 1.5), (x + k * 2.05, y + k * 2.6), (x + k * (2.6 if dress else 1.7), bottom), (x - k * (2.6 if dress else 1.7), bottom), (x - k * 2.05, y + k * 2.6)], fill=coat)
        for s in (-1, 1):
            d.line((x + s * k * 1.85, y + k * 2.6, x + s * k * 2.1, y + k * 5.0, x + s * k * 1.0, y + k * 5.8), fill=max(0, coat - 12), width=round(k * .85), joint="curve"); d.ellipse((x + s * k * .95 - k * .36, y + k * 5.5, x + s * k * .95 + k * .36, y + k * 6.2), fill=186)
        if hair is not None and dress:
            d.ellipse((x - k * 1.30, y - k * 1.40, x + k * 1.30, y + k * 1.55), fill=hair)
        d.rectangle((x - k * .42, y + k * .7, x + k * .42, y + k * 1.7), fill=168)
        d.ellipse((x - k * .92, y - k * 1.15, x + k * .92, y + k * 1.2), fill=198)
        if hair is not None:
            d.pieslice((x - k * 1.0, y - k * 1.32, x + k * 1.0, y + k * .55), 180, 360, fill=hair)
        for s in (-1, 1):
            d.ellipse((x + s * k * .38 - k * .17, y - k * .10, x + s * k * .38 + k * .17, y + k * .12), fill=52); d.line((x + s * k * .60, y - k * .30, x + s * k * .18, y - k * .26), fill=110, width=2)
        d.line((x, y + k * .05, x - k * .08, y + k * .42), fill=150, width=3); d.line((x - k * .32, y + k * .70, x + k * .32, y + k * .70), fill=104, width=3)
    person(330, 92, 27, 46, 40); person(208, 112, 24, 122, 48, True)
    person(110, 182, 25, 62, 205, False, True); person(425, 186, 24, 98, 214, True, True); person(268, 226, 19, 176, 78, True)
    d.ellipse((318, 312, 412, 372), fill=138); d.ellipse((306, 274, 352, 322), fill=146); d.polygon([(308, 292), (300, 262), (322, 280)], fill=92); d.polygon([(350, 292), (356, 262), (336, 280)], fill=92); d.ellipse((318, 298, 340, 320), fill=182); d.ellipse((325, 300, 333, 307), fill=20)
    for x in (326, 344, 386, 402):
        d.rectangle((x - 6, 345, x + 6, 384), fill=130)
    d.line((408, 336, 436, 304), fill=130, width=9)
    im = im.filter(ImageFilter.GaussianBlur(3.6))
    rr = random.Random(2)
    grain = Image.effect_noise(im.size, 26)
    im = Image.blend(im, grain, .16)
    im = Image.merge("RGB", [im.point(lambda v, k=k: int(max(0, v - 10) * k)) for k in (1.0, .84, .60)])
    d = ImageDraw.Draw(im)
    for _ in range(46):  # ktoś skrobał po twarzy, aż został sam papier
        a, r = rr.uniform(0, math.pi), rr.uniform(18, 37)
        x, y = 330 + rr.uniform(-9, 9), 92 + rr.uniform(-9, 9)
        d.line((x - r * math.cos(a), y - r * math.sin(a), x + r * math.cos(a), y + r * math.sin(a)), fill=rr.choice(((22, 16, 12), (14, 10, 8), (196, 182, 150))), width=rr.randint(2, 5))
    path = "/tmp/rodzina.png"
    im.save(path)
    return path


def decay(s, h):
    """Gnijąca wersja domu przy placu: widać ją tylko w ujęciach ze "stan" równym 1."""
    x0, x1, y0, y1 = s.box
    before = set(bpy.data.objects)
    wet, wood = rotten(), rotten_wood()
    for f, a, b in ((s.N, x0, x1), (s.S, x0, x1), (s.W, y0, y1), (s.E, y0, y1)):
        f.box(a, b, 0, .006, .95, h, wet); f.box(a, b, 0, .026, .12, .96, wood)
    bx(x0, y0, h - .006, x1, y1, h, wood); bx(x0, y0, 0, x1, y1, .004, wood)
    rr = random.Random(12)
    for f, u, z, w, L in ((s.N, -2.75, 2.35, .34, .95), (s.N, -.45, 2.45, .30, 1.1), (s.N, 1.62, 2.55, .22, .6), (s.W, 2.35, 2.4, .36, 1.0), (s.W, .30, 2.5, .30, .75), (s.S, 1.55, 2.4, .36, 1.05), (s.S, 2.35, 2.55, .24, .7), (s.S, -2.9, 2.45, .30, .9)):  # płaty tapety zwisają do środka
        n, v = 14, []
        for i in range(n + 1):
            t = i / n
            for k in (-1, 0, 1):
                v.append(f.p(u + k * w / 2 * (1 - .15 * t) + .03 * math.sin(t * 5 + u), .012 + .30 * t ** 2.2 + .02 * abs(k), z - L * t * (1 - .12 * t)))
        q = mesh(v, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(n) for k in (0, 1)], wet, "plat", True)
        q.modifiers.new("t", "SOLIDIFY").thickness = .004
    # mięso, z którego jest krzyż na wyspie, wychodzi z kątów i spod stołu
    balls = []
    for i in range(26):
        t = i / 25
        balls += [(x0 + .08 + .10 * rr.random(), y1 - .10 - .10 * rr.random(), .2 + 2.4 * t, .20 - .05 * t + .05 * rr.random()), (x0 + .15 + 1.3 * t, y1 - .06, 2.52 - .25 * t * t, .15 * (1.15 - t))]
    for a in (-.2, .35, .9, 1.35):
        for i in range(12):
            t = i / 11
            balls.append((x0 + .2 + 1.5 * t * math.cos(a), y1 - .2 - 1.5 * t * math.sin(a) + .06 * math.sin(i), .03, .15 * (1.1 - t)))
    for i in range(20):
        t = i / 19
        balls.append((2.62 - .9 * t, y0 + .10 + .05 * math.sin(i), 1.2 + 1.35 * t + .1 * math.sin(i * .9), .16 - .06 * t))
    growth(balls, .05)
    for x, y in ((-.45, .10), (.65, .12), (-.35, .68), (.75, .62), (1.0, .36)):  # to, co zostało na talerzach
        growth([(x + rr.uniform(-.05, .05), y + rr.uniform(-.05, .05), .79 + rr.uniform(0, .03), rr.uniform(.030, .05)) for _ in range(7)], .02, .45, flat((0.050, 0.065, 0.034), .9, 1.0, .7))
    black = flat((0.010, 0.009, 0.007), .06, .05, .3)
    for x, y, r in ((-2.6, 1.5, .55), (1.75, 1.75, .42), (-1.3, -.7, .36), (2.1, -1.6, .45)):
        pts = [(x + r * (1 + .25 * math.sin(3 * a + x) + .12 * math.sin(7 * a)) * math.cos(a), y + r * .75 * (1 + .2 * math.sin(2 * a + y)) * math.sin(a), .017) for a in (2 * math.pi * i / 30 for i in range(30))]
        mesh([(x, y, .018)] + pts, [(0, i + 1, (i + 1) % 30 + 1) for i in range(30)], black, "maz")
    lamp((.15, .42, 1.02), (1.0, 0.52, 0.18), 7, .05, export=False)
    for o in set(bpy.data.objects) - before:
        o["stan"] = 1


def dom():
    """Dom przy placu (5), parter: wielki kominek, półki z książkami, stół i ślady szamotaniny. Drzwi od północy, schody na górę przy wschodniej ścianie."""
    x0, x1, y0, y1, h = -3.8, 3.8, -2.9, 2.9, 2.7
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.17, 0.115, 0.085), (0.205, 0.15, 0.105)), old_floor(), planks((0.115, 0.068, 0.036), .13, "z", .65), beams=(-2.4, -.9, .6))
    rooms.door(s.N, -1.6)
    rooms.window(s.N, .7, 1.05, .95, 1.1, (0.05, 0.07, 0.06)); rooms.daylight((.7, y1 - .32, 1.65), 8)
    rooms.window(s.W, 1.5, 1.05, .9, 1.1, (0.05, 0.07, 0.06)); rooms.daylight((x0 + .32, 1.5, 1.65), 6)
    warped(((-2.75, .95, 1.5, 2, 1.6), (1.95, 1.25, 1.2, -3, -1.4), (-.75, 1.75, 1.7, 1, 1.0), (1.75, -1.62, 1.1, 4, 1.8), (-3.0, -.35, .9, -5, 2.2)))
    placed(-.9, y0, 180, hearth, top=h); block(-1.86, y0, .06, y0 + .76)
    for i, x in enumerate((-1.72, -1.50, -.34, -.12)):  # na gzymsie
        (tin if i % 2 else lambda a, b, c, *_: rooms.candle(a, b, c, .12, 7 if i == 0 else 0.01))(x, y0 + .66, 1.23, .045, .11, (0.25, 0.05, 0.03))
    bottle(-1.28, y0 + .68, 1.23, (0.03, 0.018, 0.01))
    # krzesło gospodarza z pogrzebaczem i resztka drew
    rooms.chair(-2.32, y0 + .62, 32); block(-2.56, y0 + .36, -2.06, y0 + .88)
    rod((-2.02, y0 + .52, .02), (-1.97, y0 + .10, .98), .011, IRON()); rod((-1.97, y0 + .10, .98), (-1.90, y0 + .10, 1.00), .013, IRON())
    for i, (x, y, z, a) in enumerate(((.40, .20, .06, 6), (.42, .33, .06, -5), (.41, .26, .165, 9))):
        t = math.radians(a)
        rod((x - .24 * math.cos(t), y0 + y - .24 * math.sin(t), z), (x + .24 * math.cos(t), y0 + y + .24 * math.sin(t), z), .058, timber((0.060, 0.040, 0.026), "x"), 9)
    block(.10, y0, .72, y0 + .44)
    frame(s.S, -2.30, 1.72, .46, .36, flat((0.16, 0.13, 0.085), .6, .4, .9))
    placed(x0, -1.15, 90, lambda: rooms.bookcase(-.95, .95, 0, seed=9, gaps=.42)); block(x0, -2.15, x0 + .38, -.15)
    placed(1.72, y0, 180, lambda: rooms.bookcase(-.80, .80, 0, seed=14, gaps=.55)); block(.88, y0, 2.56, y0 + .38)
    for i, (x, y, r, wide) in enumerate(((-3.10, -1.75, 24, 0), (-3.05, -1.15, 80, 1), (-2.72, -.72, -35, 0), (-3.18, -.62, 12, 0), (-2.35, -1.25, 140, 0), (-2.78, -1.42, 58, 0), (1.05, -2.05, 15, 1), (1.62, -2.18, -52, 0), (2.10, -1.95, 33, 0),
                                         (1.98, -2.02, 71, 0), (2.42, -2.30, -10, 0), (.95, -1.62, 120, 0), (-1.95, 1.35, 41, 1), (1.72, .62, -28, 0))):
        dropped(x, y, r, i, 0, bool(wide))
    dropped(-3.12, -1.70, -30, 17, .05); dropped(2.03, -1.99, 5, 19, .055)
    for i, (x, y) in enumerate(((-2.45, -.35), (-1.85, -.85), (.55, -1.35), (1.35, -1.9), (2.25, -1.2), (-2.6, 1.55), (-.2, 1.75), (2.2, .4), (-2.95, .30))):  # wyrwane kartki
        paper(x, y, .006 + .001 * i, 47 * i, .13, .18)
    # stół po przerwanej kolacji
    placed(.15, .35, 4, table_set, 1.9, 1.0); block(-.85, -.22, 1.15, .92)
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    oil_lamp(.15, .42, .76, 13)
    for o in set(bpy.data.objects) - before:
        if o.type == "LIGHT":
            o["bez"] = 1  # gdy dom gnije, lampa ledwo się tli
    for x, y in ((-.45, .10), (.65, .12), (-.35, .68), (1.0, .36)):
        plate(x, y, .76); lathe((x, y, .775), [(.05, 0), (.03, .02), (.005, .03)], flat((0.08, 0.06, 0.03), .9), 10)
    lathe((.42, .30, .80), [(.036, 0), (.038, .01), (.038, .15), (.014, .20), (.013, .26), (.016, .27)], flat((0.012, 0.03, 0.016), .16, .05, .3), 12, (.8, .6, 0)); jar(-.02, .16, .76, .045, .12, salt())
    white = flat((0.42, 0.40, 0.35), .35, .1, .3)
    shards(.85, 1.55, .26, 18, white, 9)
    broken_wine(.18, -.92, 28)
    rooms.chair(-.45, -.46, 168); block(-.68, -.70, -.2, -.1)
    fallen(1.52, -.62, 35); block(1.24, -.92, 1.84, -.34)
    fallen(.62, 1.36, 118, False); block(.36, 1.10, .96, 1.62)
    fallen(-2.05, .42, -70); block(-2.33, .14, -1.75, .74)
    placed(.1, .3, 6, rug, 0, 0, 3.0, 2.2, (0.045, 0.070, 0.055))
    rr = random.Random(21)
    for i in range(26):  # śmieci, tynk i zeschłe liście przy drzwiach
        near = i % 3 == 0
        x, y = (rr.uniform(-2.6, -.7), rr.uniform(1.7, 2.75)) if near else (rr.uniform(-3.2, 2.5), rr.uniform(-1.3, 2.3))
        heap((x, y, 0), rr.uniform(.02, .055), .012, flat((0.10, 0.075, 0.045) if near else (0.20, 0.185, 0.16), .95), i)
    # schody: ostatnie stopnie giną w stropie
    wd, n = timber(OAK, "x"), 12
    for i in range(n):
        y, z = -1.75 + i * .30, (i + 1) * .205
        bx(2.80, y, z - .04, x1, y + .33, z, wd); bx(2.82, y + .30, max(0, z - .25), x1, y + .32, z, timber(DARK, "x"))
    mesh([(2.78, -1.75, 0), (2.84, -1.75, 0), (2.84, 1.85, 0), (2.78, 1.85, 0), (2.78, -1.75, .20), (2.84, -1.75, .20), (2.84, 1.85, 2.5), (2.78, 1.85, 2.5)], kit.BOX_F, planks((0.10, 0.058, 0.032), .16, "z"), "policzek")
    beam((2.81, -1.72, .98), (2.81, .85, 2.62), .055, timber(DARK, "y"))
    for i in range(9):
        y = -1.70 + i * .28
        beam((2.81, y, .22 + i * .19), (2.81, y, .98 + i * .177), .028, timber(OAK, "z"))
    beam((2.81, -1.76, 0), (2.81, -1.76, 1.12), .09, timber(DARK, "z")); lathe((2.81, -1.76, 1.12), [(.05, 0), (.06, .03), (.03, .08)], timber(DARK, "z"), 12)
    bx(2.8, .2, h - .18, x1, y1, h + .02, flat((0.012, 0.010, 0.009), .95)); block(2.72, -1.80, x1, y1)
    # kredens i zegarek, zdjęcia rodziny
    placed(1.95, y1, 0, cabinet, 1.2, .92, .46, None, 2); block(1.3, y1 - .52, 2.6, y1)
    for i in range(4):
        plate(1.6 + i * .22, y1 - .14, .92 + .012 * i, .10)
    tin(2.3, y1 - .22, .92, .05, .15, (0.06, 0.10, 0.08)); jar(1.5, y1 - .28, .92, .06, .17, salt())
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(s.N, 1.80, 1.36, .52, .40, rooms.picture(family_photo())); frame(s.N, 2.35, 1.52, .20, .26, old); frame(s.W, .25, 1.45, .30, .38, old)
    placed(x0 + .62, 2.25, 45, rooms.armchair, 0, 0, 0); block(x0, 1.75, x0 + 1.1, y1)
    before = set(bpy.data.objects)
    blood(-2.6, .2, .30, 4); smear((-2.6, .2), (-2.75, 1.35), .28, 2)
    for o in set(bpy.data.objects) - before:
        o["stan"] = 1
    # po psie: miska pod ścianą i smycz na haku
    lathe((-.55, 2.60, 0), [(.15, 0), (.13, .055), (.115, .058), (.10, .012), (.0, .010)], metal((0.24, 0.24, 0.25), .62, .4), 24); lathe((-.24, 2.66, 0), [(.12, 0), (.105, .05), (.09, .052), (.08, .012), (.0, .010)], metal((0.20, 0.05, 0.035), .55, .45), 24)
    rod(s.N.p(-.45, .03, 1.52), s.N.p(-.45, .10, 1.55), .010, IRON()); tan = flat((0.17, 0.075, 0.03), .55, .3, .5)
    sweep([s.N.p(*q) for q in ((-.45, .085, 1.54), (-.40, .075, 1.42), (-.36, .07, 1.20), (-.41, .07, 1.02), (-.49, .07, 1.00), (-.54, .07, 1.14), (-.51, .075, 1.36), (-.46, .085, 1.535))], .022, .012, tan, (0, 1, 0))
    sweep([s.N.p(*q) for q in ((-.44, .09, 1.54), (-.33, .08, 1.44), (-.31, .08, .90), (-.33, .08, .74))], .018, .010, tan, (0, 1, 0)); lathe(s.N.p(-.33, .08, .68), [(.022, 0), (.026, .02), (.012, .06)], BRASS(), 10)
    decay(s, h)
    infection(-.9, y0)
    views = {"dom_wejscie": ((2.50, -1.62, 2.42), (-1.55, 1.35, .66), 60), "dom_schody": ((-3.25, 2.30, 2.40), (2.00, -.75, .75), 56), "dom_kominek": ((1.75, 2.40, 2.42), (-1.35, -1.45, .65), 58)}
    zones = {"dom_wejscie": (x0, .60, 1.35, y1), "dom_schody": (1.20, y0, x1, y1), "dom_kominek": (x0, y0, 1.20, .60)}
    return dict(offset=(120, -150, 0), map=(638, 742), ambient=(0.026, 0.020, 0.016), fire=True, solid=list(SOLID), start=(-1.6, 2.2), day=True, cameras={
        **{k: cam(*v, zones[k]) for k, v in views.items()},
        **{k + "_po": dict(cam(*v), stan=1) for k, v in views.items()},
        **{k + "_dziura": dict(cam(*v), stan=HOLE, pora="dzien") for k, v in views.items()},  # ogień zgasł, gdy bohater był na piętrze, i w kominku jest dziura
        **{k + "_noc": dict(cam(*v), stan=OUT, pora="noc") for k, v in views.items()},      # po przebudzeniu: ciemno, zimno i ani śladu mięsa
        "dom_palenisko": dict(cam((-.42, -.72, 1.02), (-.90, -2.62, .50), 50), stan=HOLE, pora="dzien", fill=[((.9, -.4, 2.1), (.72, .82, .95), 26)]),
        "dom_skok": dict(cam((.02, -.62, 1.28), (-.86, -2.02, .34), 56), stan=HOLE, pora="dzien", fill=[((.9, -.4, 2.1), (.72, .82, .95), 26)]),
        "dom_gardziel": dict(cam((-.80, -3.62, .22), (-.87, -1.0, .62), 58), stan=HOLE, pora="dzien", near=.02),
        "dom_podloga": dict(cam((-1.95, -.62, .52), (-.35, -1.55, .30), 52), stan=OUT, pora="noc", fill=[((-1.6, -.2, 2.1), (.62, .76, 1.0), 14)]),
        "dom_zdjecie": dict(pos=(1.72, 2.05, 1.60), at=(1.81, 2.88, 1.555), fov=34, zone=[], hold=[], fill=[((1.35, 1.75, 1.95), (1.0, .84, .62), 14)])})


def garment(x, y, rot, c, seed=0, k=1.0):
    """Ubranie rzucone na podłogę: koszula rozłożona rękawami na boki, cała w fałdach."""
    rr, n, v, f = random.Random(seed), 26, [], []
    bend = rr.uniform(-.5, .5)
    for j in range(n + 1):
        for i in range(n + 1):
            a, b = i / n * 2 - 1, j / n * 2 - 1
            q = noise.noise(Vector((a * 1.7 + seed * 3.1, b * 1.7, 0)))
            z = .020 + .085 * max(0, q + .12) + .030 * abs(noise.noise(Vector((a * 5, b * 5 + seed, 2))))
            v.append((a * .42 * k + .07 * bend * b * b + .05 * noise.noise(Vector((b * 3, seed, 1))), b * .36 * k + .10 * bend * a * abs(a), z))
    for j in range(n):
        for i in range(n):
            a, b = (i + .5) / n * 2 - 1, (j + .5) / n * 2 - 1
            if abs(a) < .50 + .05 * b or b > .30 + .35 * abs(a) * bend * .4:
                p = j * (n + 1) + i
                f.append((p, p + 1, p + n + 2, p + n + 1))
    o = mesh(v, f, cloth(c), "ubranie", True, matrix=Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z"))
    o.modifiers.new("t", "SOLIDIFY").thickness = .010
    return o


def big_bed(L=2.05, W=1.75):
    """Szerokie drewniane łóżko, nieposłane od wielu dni. Wezgłowie na północy, środek w (0, 0) przy ścianie."""
    wd, dk = timber(OAK, "x"), timber(DARK, "x")
    for y, h in ((-.05, 1.25), (-L, .62)):
        bx(-W / 2 - .06, y - .03, .10, W / 2 + .06, y + .03, h, planks((0.12, 0.070, 0.037), .22, "z", .55)); bx(-W / 2 - .10, y - .045, h, W / 2 + .10, y + .045, h + .07, dk)
        for s in (-1, 1):
            bx(s * (W / 2 + .02), y - .05, 0, s * (W / 2 + .12), y + .05, h + .10, timber(DARK, "z")); lathe((s * (W / 2 + .07), y, h + .10), [(.05, 0), (.06, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 12)
    for s in (-1, 1):
        bx(s * (W / 2 - .02), -L, .22, s * (W / 2 + .04), 0, .40, timber(OAK, "y"))
    soft((0, -L / 2, .34), (W - .04, L - .14, .22), cloth((0.33, 0.30, 0.24)), r=.07)
    linen, quilt = cloth((0.40, 0.375, 0.32)), rooms.plaid((0.055, 0.065, 0.085), (0.11, 0.045, 0.035), (0.24, 0.19, 0.11), .30)
    soft((-.42, -.36, .55), (.62, .42, .15), linen, 9, .07, 6, -5); soft((.40, -.44, .54), (.62, .42, .15), linen, -24, .07, -7, 8)
    rooms.sheet(-W / 2 - .03, -L + .10, W / 2 + .03, -.20, lambda x, y: .575 + .030 * abs(math.sin(x * 7 + y * 4)) - .30 * max(0, abs(x) - W / 2 + .03), linen, 11, .035, 46)

    def tossed(x, y):  # kołdra zsunięta na wschodnią stronę, aż na podłogę
        over = x - (W / 2 + .04)
        flat_ = .625 + .055 * abs(math.sin(x * 4.5 - y * 3)) + .03 * math.sin(y * 9)
        return max(.03 + .05 * abs(math.sin(x * 9 + y * 5)), flat_ - max(0, over) * 3.6) if over > -.04 else flat_
    rooms.sheet(-.30, -L + .16, W / 2 + .62, -.72, tossed, quilt, 4, .055, 60, .035)


def wardrobe(L=1.35, h=2.05, d=.58):
    """Szafa otwarta na oścież: kilka ubrań na wieszakach, reszta wyrzucona. Przodem na południe."""
    wd, dk = planks((0.115, 0.066, 0.036), .20, "z", .6), timber(DARK, "x")
    bx(-L / 2, -.03, .08, L / 2, 0, h, wd)
    for s in (-1, 1):
        bx(s * L / 2, -d, .08, s * (L / 2 - .035), 0, h, timber(OAK, "z"))
    for z in (.08, h - .04):
        bx(-L / 2, -d, z, L / 2, 0, z + .04, dk)
    bx(-L / 2 - .05, -d - .05, h, L / 2 + .05, 0, h + .08, dk); bx(-L / 2 + .03, -d + .03, 0, L / 2 - .03, 0, .08, dk)
    bx(-L / 2 + .035, -d + .02, h - .42, L / 2 - .035, 0, h - .40, timber(OAK, "x"))
    rod((-L / 2, -d * .5, h - .50), (L / 2, -d * .5, h - .50), .014, BRASS())
    f = Face("S", 0)
    for u, w, z, c in ((-.50, .26, .62, (0.060, 0.058, 0.050)), (-.17, .24, .85, (0.125, 0.095, 0.060)), (.44, .22, .55, (0.045, 0.055, 0.075))):
        curtain(f, u - w / 2, u + w / 2, z, h - .56, cloth(c), 3, d * .5); sweep([(u - .18, -d * .5, h - .57), (u, -d * .5, h - .52), (u + .18, -d * .5, h - .57)], .018, .022, timber(PINE, "x")); rod((u, -d * .5, h - .52), (u, -d * .5, h - .49), .005, IRON(), 6)
    for u in (.05, .20):  # puste wieszaki
        sweep([(u - .02, -d * .5 - .16, h - .58), (u, -d * .5, h - .52), (u + .02, -d * .5 + .16, h - .58)], .018, .022, timber(PINE, "x")); rod((u, -d * .5, h - .52), (u, -d * .5, h - .49), .005, IRON(), 6)
    soft((-.30, -.28, .12), (.42, .30, .16), cloth((0.10, 0.032, 0.028)), 14, .06); soft((.35, -.30, h - .40), (.46, .32, .14), cloth((0.16, 0.14, 0.10)), -8, .05)
    for s, a in ((-1, -118), (1, 104)):  # drzwi
        M = Matrix.Translation((s * L / 2, -d, 0)) @ Matrix.Rotation(math.radians(a), 4, "Z")
        w = L / 2 - .01
        x = (0, w) if s < 0 else (-w, 0)
        parts = [bx(x[0], -.03, .10, x[1], 0, h - .03, wd), bx(x[0] + .08, -.040, .22, x[1] - .08, -.028, h - .15, timber(OAK, "z"))]
        parts.append(lathe((x[1] - .06 if s < 0 else x[0] + .06, -.03, 1.05), [(.008, 0), (.020, .014), (.010, .030)], BRASS(), 8, (0, -1, 0)))
        for o in parts:
            o.matrix_world = M @ o.matrix_world


def pietro():
    """Dom przy placu, piętro: krótki korytarz. Schody dochodzą od południa, po lewej pokój gospodarza, po prawej pokój brata."""
    x0, x1, y0, y1, h = -.95, .95, -3.1, 3.1, 2.4
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.17, 0.115, 0.085), (0.205, 0.15, 0.105)), None, planks((0.115, 0.068, 0.036), .13, "z", .65), beams=())
    fl = old_floor((0.105, 0.066, 0.038))
    top = y0 + 1.30  # tu kończy się klatka schodowa
    bx(x0 - .25, top, -.1, x1 + .25, y1 + .25, 0, fl)
    bm = timber((0.095, 0.056, 0.031), "x")
    for y in (-1.2, .35, 1.9):
        bx(x0, y - .07, h - .15, x1, y + .07, h, bm)
    wd = timber(OAK, "x")
    for i in range(5):  # schody w dół
        z = -.205 * (i + 1)
        bx(x0, top - .29 * (i + 1), z - .04, x1, top - .29 * i + .02, z, wd); bx(x0, top - .29 * i - .02, z, x1, top - .29 * i, z + .205, timber(DARK, "x"))
    for q in ((x0 - .02, y0, -1.6, x0 + .01, top, 0), (x1 - .01, y0, -1.6, x1 + .02, top, 0), (x0, y0, -1.6, x1, y0 + .02, 0)):
        bx(*q, planks((0.10, 0.058, 0.032), .16, "z"))
    bx(x0, y0, -1.62, x1, top, -1.6, flat((0.006, 0.005, 0.004), .95)); block(x0, y0, x1, top - .04)
    for s_ in (-1, 1):  # słupki i poręcz przy ścianach
        beam((s_ * (x1 - .07), top + .03, 0), (s_ * (x1 - .07), top + .03, 1.02), .085, timber(DARK, "z")); lathe((s_ * (x1 - .07), top + .03, 1.02), [(.05, 0), (.06, .03), (.03, .08)], timber(DARK, "z"), 12)
        beam((s_ * (x1 - .07), top + .03, .92), (s_ * (x1 - .07), y0 + .05, .05), .05, timber(DARK, "y"))
    lamp((.25, y0 + .50, -.55), FIRE, 70, .3, True)  # blask kominka z dołu, dopóki się pali
    kit.LIGHTS[-1]["bez"] = next(o for o in bpy.data.objects if o.type == "LIGHT")["bez"] = OUT
    beam((x0, top + .03, .98), (-.02, top + .03, .98), .055, timber(DARK, "x"), .07); beam((-.02, top + .03, 0), (-.02, top + .03, 1.06), .085, timber(DARK, "z")); lathe((-.02, top + .03, 1.06), [(.05, 0), (.06, .03), (.03, .08)], timber(DARK, "z"), 12)
    for i in range(5):  # balustrada zasłania połowę otworu, schodzi się prawą stroną
        beam((x0 + .20 + i * .155, top + .03, 0), (x0 + .20 + i * .155, top + .03, .97), .028, timber(OAK, "z"))
    rooms.door(s.W, -.55); rooms.door(s.E, 1.05)
    boards(s.N, 0, .98, .80, 1.05, 5); rooms.daylight((0, y1 - .30, 1.50), 7)
    placed(0, .72, 88, rug, 0, 0, 2.9, .78, (0.10, 0.026, 0.022))
    warped(((.25, -1.15, .9, 88, 1.2),))
    # stolik z lampą przy zachodniej ścianie
    placed(x0, 1.75, 90, cabinet, .80, .80, .30, None, 2); block(x0, 1.30, x0 + .36, 2.20)
    oil_lamp(x0 + .16, 1.62, .80, 15)
    lathe((x0 + .15, 1.98, .80), [(.03, 0), (.055, .04), (.045, .11), (.022, .15), (.03, .18)], flat((0.10, 0.13, 0.15), .3), 14)
    for i in range(5):  # zeschłe kwiaty
        a = i * 1.3
        sweep([(x0 + .15, 1.98, .95), (x0 + .15 + .05 * math.cos(a), 1.98 + .05 * math.sin(a), 1.10), (x0 + .16 + .13 * abs(math.cos(a)), 1.98 + .12 * math.sin(a), 1.16 - .03 * i)], .006, .006, flat((0.06, 0.045, 0.025), .9)); heap((x0 + .16 + .13 * abs(math.cos(a)), 1.98 + .12 * math.sin(a), 1.14 - .03 * i), .028, .03, flat((0.075, 0.030, 0.022), .95), i)
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(s.W, .55, 1.42, .30, .38, old); frame(s.E, -.40, 1.45, .34, .26, old); frame(s.W, 2.62, 1.50, .22, .28, old)
    before = set(bpy.data.objects)
    frame(s.E, 2.25, 1.38, .30, .40, old)
    turn = Matrix.Translation((x1, 2.25, 1.60)) @ Matrix.Rotation(math.radians(11), 4, "X") @ Matrix.Translation((-x1, -2.25, -1.60))
    for o in set(bpy.data.objects) - before:
        o.matrix_world = turn @ o.matrix_world
    s.E.box(-1.42, -1.20, 0, .008, 1.50, 1.78, flat((0.055, 0.045, 0.035), .9))  # jaśniejszy ślad po obrazie
    for i, (x, y) in enumerate(((.35, -.30), (-.25, 1.45), (.45, 2.55))):
        paper(x, y, .012 + .001 * i, 61 * i + 20, .13, .18)
    rr = random.Random(3)
    for i in range(16):
        heap((rr.uniform(x0 + .1, x1 - .1), rr.uniform(top + .2, y1 - .15), 0), rr.uniform(.02, .05), .012, flat((0.20, 0.185, 0.16), .95), i)
    dropped(.52, .10, 35, 3)
    views = {"pietro_schody": ((.62, 2.72, 2.18), (-.12, -1.30, .55), 60), "pietro_okno": ((-.30, -2.72, 2.12), (.05, 1.75, .56), 58)}
    return dict(offset=(180, -80, 0), map=(638, 748), ambient=(0.022, 0.019, 0.016), fire=True, solid=list(SOLID), start=(0, top + .42), day=True, cameras={
        "pietro_schody": cam(*views["pietro_schody"], (x0, y0, x1, .55)), "pietro_okno": cam(*views["pietro_okno"], (x0, .55, x1, y1)),
        **{k + "_zgasl": dict(cam(*v), stan=OUT, pora="dzien") for k, v in views.items()}})


def gospodarz():
    """Dom przy placu, piętro: sypialnia gospodarza. Wyszedł w pośpiechu, szafa została otwarta."""
    x0, x1, y0, y1, h = -2.75, 2.75, -2.25, 2.25, 2.4
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.105, 0.125, 0.095), (0.135, 0.150, 0.110)), old_floor((0.110, 0.070, 0.041)), None, beams=(-1.0, .9))
    rooms.door(s.E, -1.15)
    rooms.window(s.W, -.55, 1.0, 1.0, 1.1, (0.085, 0.065, 0.045)); rooms.daylight((x0 + .34, -.55, 1.55), 10)
    placed(-.35, y1, 0, big_bed); block(-1.35, y1 - 2.15, .66, y1)
    # szafka nocna: lampa, okulary, wypalona świeca
    placed(1.02, y1, 0, cabinet, .52, .58, .40, None, 1); block(.74, y1 - .46, 1.32, y1)
    oil_lamp(1.10, y1 - .20, .58, 17); rooms.candle(.88, y1 - .26, .58, .03, 0)
    for d in (0, .055):
        lathe((.93 + d, y1 - .36, .585), [(.022, 0), (.022, .003), (.018, .003), (.018, 0)], BRASS(), 12)
    placed(x1 - .02, .95, -90, wardrobe); block(x1 - .64, .20, x1, 1.70); block(x1 - 1.02, .10, x1 - .6, .34); block(x1 - 1.02, 1.56, x1 - .6, 1.78)
    for x, y, r, c, k, w in ((1.30, .72, 15, (0.115, 0.075, 0.050), 1, 1.0), (1.05, -.05, -62, (0.055, 0.062, 0.080), 2, .9), (1.62, .10, 130, (0.29, 0.27, 0.22), 3, .85), (.35, -.95, 70, (0.095, 0.030, 0.026), 4, .8), (-1.95, .55, 25, (0.17, 0.155, 0.125), 5, .75)):
        garment(x, y, r, c, k, w)
    # kapcie, nocnik, krzesło z wełnianą kamizelką
    for x, y, r in ((-1.72, .15, 12), (-1.55, -.28, 74)):
        soft((x, y, 0), (.11, .27, .05), cloth((0.10, 0.05, 0.035)), r, .024); soft((x + .05 * math.sin(math.radians(-r)), y + .05 * math.cos(math.radians(r)), .035), (.11, .15, .05), cloth((0.10, 0.05, 0.035)), r, .024)
    rooms.chair(-2.20, 1.55, -118); block(-2.45, 1.28, -1.95, 1.82); soft((-2.22, 1.56, .465), (.36, .34, .06), cloth((0.060, 0.075, 0.050)), 20, .03)
    # komoda z lustrem przy południowej ścianie
    placed(-1.05, y0, 180, cabinet, 1.25, .86, .46, None, 3); block(-1.75, y0, -.35, y0 + .52)
    s.S.box(-1.42, -.68, .02, .06, 1.05, 1.92, timber(DARK, "z")); s.S.box(-1.36, -.74, .06, .066, 1.11, 1.86, metal((0.30, 0.31, 0.31), .16, .5))
    lathe((-1.45, y0 + .20, .86), [(.07, 0), (.075, .02), (.05, .10), (.055, .12)], flat((0.42, 0.40, 0.35), .35, .1, .3), 16); tin(-.72, y0 + .22, .86, .045, .06, (0.25, 0.17, 0.05))
    box((-1.02, y0 + .24, .86), (.24, .17, .014), timber(DARK, "x"), 9)  # ramka ze zdjęciem odwrócona szkłem do dołu
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(s.N, 1.85, 1.40, .34, .44, old); frame(s.S, .55, 1.45, .40, .30, old)
    s.N.box(-.37, -.33, 0, .03, 1.62, 2.02, timber(DARK, "z")); s.N.box(-.47, -.23, 0, .032, 1.86, 1.90, timber(DARK, "x"))
    placed(.05, -1.0, -5, rug, 0, 0, 2.3, 1.35, (0.050, 0.062, 0.045))
    warped(((-1.9, -1.15, 1.0, 3, 1.4), (1.75, -1.75, 1.2, -2, 1.1)))
    for i, (x, y) in enumerate(((.85, -1.55), (-1.45, -1.55), (2.1, -.55))):
        paper(x, y, .012 + .001 * i, 53 * i + 9, .13, .18)
    rr = random.Random(8)
    for i in range(18):
        heap((rr.uniform(-2.4, 2.4), rr.uniform(-1.6, 0), 0), rr.uniform(.02, .05), .012, flat((0.20, 0.185, 0.16), .95), i)
    hanging_lamp(.2, -.75, 1.92, h, 0)
    return dict(offset=(240, -80, 0), map=(630, 752), ambient=(0.022, 0.021, 0.019), fire=False, solid=list(SOLID), start=(x1 - .75, -1.15), day=True, cameras={
        "gosp_szafa": cam((-2.38, -1.88, 2.16), (1.45, .35, .55), 60, (.15, y0, x1, y1)),
        "gosp_lozko": cam((1.50, -1.98, 2.18), (-1.10, .80, .46), 62, (x0, y0, .15, y1))})


def pokoj():
    """Dom przy placu, piętro: pokój, który wynajmował brat. Korytarz jest od zachodu."""
    x0, x1, y0, y1, h = -2.6, 2.6, -2.0, 2.0, 2.35
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.125, 0.135, 0.150), (0.150, 0.155, 0.160)), old_floor(), None, beams=(-1.0, .9))
    rooms.door(s.W, -1.0)
    rooms.window(s.E, .15, 1.0, .9, 1.05, (0.12, 0.075, 0.03)); rooms.daylight((x1 - .32, .15, 1.55), 10)
    placed(x1 - .06, y1 - .02, 180, lambda: rooms.bed(0, 0)); block(x1 - 2.16, y1 - 1.12, x1, y1)
    placed(-1.55, y1 - .34, 0, table_set, 1.3, .58); block(-2.3, y1 - .72, -.85, y1)
    oil_lamp(-2.0, y1 - .22, .76, 20)
    paper(-1.55, y1 - .40, .76, -6); paper(-1.35, y1 - .30, .763, 17); box((-1.12, y1 - .32, .76), (.22, .16, .03), flat((0.05, 0.03, 0.02), .7), 12)
    rooms.chair(-1.55, y1 - .98, 186); block(-1.78, y1 - 1.22, -1.32, y1 - .7)
    # ściana nad biurkiem: plan wyrobisk, kreski i zdjęcie
    s.N.box(-1.98, -1.22, 0, .006, 1.18, 1.76, flat((0.40, 0.36, 0.26), .9, .1, .3))
    ink = flat((0.05, 0.04, 0.04), .8)
    pts = [(-1.88, 1.68), (-1.72, 1.55), (-1.52, 1.58), (-1.42, 1.44), (-1.62, 1.36), (-1.50, 1.26)]
    for a, b in zip(pts, pts[1:]):
        s.N.beam(a[0], a[1], b[0], b[1], .014, ink, .008)
    lathe(s.N.p(-1.50, .008, 1.26), [(.045, 0), (.045, .003), (.033, .003), (.033, 0)], flat((0.32, 0.02, 0.015), .8), 16, (0, -1, 0))
    s.N.text("307", -1.36, 1.27, .075, flat((0.32, 0.02, 0.015), .8), .008)
    frame(s.N, -.88, 1.42, .20, .26, flat((0.26, 0.21, 0.14), .6, .3, .8))
    # szafa, kask, worki z solą
    placed(-.35, y0, 180, cabinet, 1.15, 1.95, .55, None, 2); block(-1.0, y0, .3, y0 + .62)
    placed(1.05, y0, 180, cabinet, .95, .82, .42, None, 2); block(.5, y0, 1.6, y0 + .48)
    lathe((1.05, y0 + .24, .82), [(.17, 0), (.15, .012), (.14, .05), (.10, .12), (.03, .15)], metal((0.36, 0.25, 0.05), .62, .5), 16)
    lathe((1.05, y0 + .375, .90), [(.045, 0), (.05, .02), (.04, .03)], kit.glass(), 12, (0, 1, 0.2))
    kit.sack(2.15, y0 + .40, 0, 20); kit.sack(2.05, y0 + .46, .24, -35, .9); block(1.65, y0, x1, y0 + .80)
    for i in range(10):
        heap((1.75 + .08 * i, y0 + .85 + .05 * math.sin(i * 2), 0), .07, .03, salt(), i, .8)
    rug(-.1, -.15, 2.2, 1.3, (0.05, 0.055, 0.085))
    for i in range(7):  # zerwane kartki kalendarza
        paper(-.9 + i * .33, .25 - .28 * math.sin(i * 1.7), .012 + i * .001, 37 * i, .10, .13)
    for x, y, r in ((.35, 1.62, 70), (.52, 1.40, -20), (-.62, .98, 130)):  # puste butelki po nim
        a = math.radians(r)
        lathe((x, y, .038), [(.036, 0), (.038, .01), (.038, .15), (.014, .20), (.013, .26), (.016, .27)], flat((0.03, 0.018, 0.01), .16, .05, .3), 12, (math.cos(a), math.sin(a), 0))
    s.S.box(-1.9, -1.1, 0, .03, 1.62, 1.74, timber(OAK, "x"))
    curtain(s.S, -1.78, -1.38, .72, 1.66, cloth((0.055, 0.062, 0.035)), 3, .12)
    hanging_lamp(1.0, -.55, 1.86, h, 0)
    return dict(offset=(180, -150, 0), map=(638, 752), ambient=(0.022, 0.021, 0.021), fire=False, solid=list(SOLID), start=(-1.8, -1.0), day=True, cameras={
        "pokoj_drzwi": cam((2.15, .70, 2.12), (-1.35, -.55, .60), 62, (x0, y0, .1, .55)),
        "pokoj_okno": cam((-2.20, -1.60, 2.14), (.95, .85, .55), 60, (.1, y0, x1, y1)),
        "pokoj_biurko": cam((.45, -.75, 2.08), (-1.45, 1.60, .82), 52, (x0, .55, .1, y1))})


# --------------------------------------------------------------------- 6 ---
def carcass(x, y, z, r, L, seed=0):
    """Połeć mięsa na haku, dawno po terminie."""
    rr = random.Random(seed)
    v, f, seg, n = [], [], 18, 16
    for j in range(n + 1):
        t = j / n
        k = r * (.30 + .95 * math.sin(math.pi * min(1, t * .92 + .10)) ** .8) * (1 - .25 * t)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            q = k * (1 + .16 * math.sin(2 * a + seed) + .20 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, t * 5 + seed))))
            v.append((x + q * math.cos(a), y + q * .7 * math.sin(a), z - L + L * t))
    for j in range(n):
        for i in range(seg):
            f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    f += [tuple(range(seg))[::-1], tuple(range(n * seg, n * seg + seg))]
    mesh(v, f, kit.flesh(), "polec", True)
    sweep([(x, y, z - .10), (x + .05, y, z - .04), (x + .03, y, z + .03), (x, y, z + .05), (x, y, z + .22)], .014, .014, IRON(), (0, 1, 0))
    blood(x, y, r * rr.uniform(1.2, 1.8), seed)


def sklep():
    """Sklep (6): lada, półki i mięso na hakach. Drzwi od zachodu, za ladę wchodzi się od południa."""
    x0, x1, y0, y1, h = -4.0, 4.0, -3.0, 3.0, 2.8
    s = Shell(x0, x1, y0, y1, h, kit.plaster((0.23, 0.215, 0.165), wear=.56), planks((0.125, 0.085, 0.05), .24, "x", .7), planks((0.085, 0.10, 0.08), .14, "z", .7), beams=(-2.6, -1.0, .6, 2.2))
    rooms.door(s.W, 0.0)
    boards(s.W, 1.75, 1.0, 1.1, 1.1, 1); boards(s.W, -1.75, 1.0, 1.1, 1.1, 2); lamp((x0 + .35, 1.75, 1.6), COLD, 7, .3); lamp((x0 + .35, -1.75, 1.6), COLD, 7, .3)
    # lada
    cw, ct = planks((0.13, 0.078, 0.042), .16, "z", .55), timber(OAK, "y")
    bx(.95, -1.35, 0, 1.55, y1, .96, cw); bx(.88, -1.42, .96, 1.62, y1, 1.02, ct); block(.90, -1.42, 1.62, y1)
    for i in range(6):
        bx(.93, -1.30 + i * .72, .12, .95, -.72 + i * .72, .86, timber(DARK, "z"))
    ir, br = metal((0.10, 0.10, 0.11), .62, .4), BRASS()
    # kasa
    box((1.28, .35, 1.02), (.42, .44, .22), metal((0.12, 0.07, 0.035), .7, .4), 0); box((1.34, .35, 1.24), (.26, .40, .22), metal((0.12, 0.07, 0.035), .7, .4), 0)
    for i in range(4):
        for j in range(3):
            lathe((1.52 + .0, .20 + i * .10, 1.08 + j * .05), [(.012, 0), (.012, .03)], flat((0.45, 0.42, 0.33), .5), 8, (1, 0, .4))
    box((1.63, .35, 1.03), (.20, .36, .07), ir, 0)
    lathe((1.22, -.70, 1.02), [(.13, 0), (.13, .03), (.03, .05), (.03, .22), (.15, .24), (.16, .27), (.12, .25)], ir, 16)  # waga
    heap((1.22, -.70, 1.27), .10, .05, salt(), 4)
    for i, y in enumerate((1.05, 1.30, 1.52)):
        jar(1.18, y, 1.02, .085, .24, (salt(), flat((0.20, 0.09, 0.03), .6), flat((0.10, 0.03, 0.03), .6))[i])
    carcass_bits = kit.flesh()
    heap((1.15, 2.05, 1.02), .19, .10, carcass_bits, 6, .7); heap((1.32, 2.42, 1.02), .14, .08, carcass_bits, 9, .8); blood(1.2, 2.2, .30, 3, 1.022)
    box((1.42, 2.02, 1.02), (.05, .34, .012), ir, 24)  # tasak
    # półki za ladą i na północnej ścianie
    rr = random.Random(12)
    def shelves(L):
        wd = timber(DARK, "x")
        bx(-L / 2, -.02, 0, L / 2, 0, 2.2, planks((0.10, 0.068, 0.042), .18, "z"))
        for a in (-L / 2, -L / 6, L / 6, L / 2 - .04):
            bx(a, -.34, 0, a + .04, 0, 2.2, timber(DARK, "z"))
        for z in (.10, .55, .98, 1.40, 1.80):
            bx(-L / 2, -.34, z - .03, L / 2, 0, z, wd)
            x = -L / 2 + .12
            while x < L / 2 - .1:
                q = rr.random()
                if q < .30:
                    tin(x, -.17, z, .05, rr.uniform(.09, .16), rr.choice(((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16), (0.05, 0.07, 0.14))))
                elif q < .45:
                    bottle(x, -.17, z, rr.choice(((0.012, 0.03, 0.016), (0.03, 0.018, 0.01), (0.05, 0.05, 0.045))))
                elif q < .55:
                    jar(x, -.17, z, .055, .17, rr.choice((salt(), flat((0.18, 0.07, 0.03), .6))))
                elif q < .62:
                    box((x, -.17, z), (.15, .22, .12), flat((0.24, 0.18, 0.10), .9), rr.uniform(-15, 15))
                x += rr.uniform(.12, .22)
    placed(x1, .55, -90, shelves, 4.6); block(x1 - .36, -1.8, x1, y1)
    # haki z mięsem
    rod((-2.7, 1.95, 2.42), (.55, 1.95, 2.42), .022, ir)
    for a in (-2.5, .4):
        rod((a, 1.95, 2.42), (a, 1.95, h - .1), .016, ir)
    for i, (x, r, L) in enumerate(((-2.15, .20, 1.05), (-1.45, .24, 1.25), (-.70, .19, .95), (.05, .23, 1.15))):
        carcass(x, 1.95, 2.20, r, L, i * 3 + 1)
    block(-2.45, 1.70, .35, 2.20)
    placed(-1.2, y1, 0, cabinet, 2.6, .86, .55, planks((0.10, 0.115, 0.095), .16, "z", .7), 4); block(-2.6, y1 - .6, .2, y1)
    heap((-1.6, y1 - .28, .86), .22, .12, carcass_bits, 2, .7); lathe((-.8, y1 - .28, .86), [(.20, 0), (.24, .10), (.25, .10), (.21, .01)], ir, 18)
    # skrzynie i worki na środku i pod ścianami
    kit.crate(-3.25, -2.35, 0, .86, 4, (0.17, 0.12, 0.07)); block(-3.75, -2.85, -2.75, -1.88)
    text("SÓL", (-3.22, -2.36 - .46, .45), .24, flat((0.04, 0.03, 0.03)), "S")
    kit.barrel(-.35, -2.45, 0, .32, .92); block(-.70, y0, -.02, -2.12)
    heap((-.35, -2.45, .90), .26, .10, flat((0.11, 0.09, 0.045), .95, 1, .6), 3)
    kit.sack(-1.75, -2.52, 0, 10); kit.sack(-1.30, -2.45, 0, -20); kit.sack(-1.52, -2.50, .24, 40, .95); block(-2.2, y0, -.95, -2.12)
    kit.crate(-.85, -.05, 0, .62, 20); kit.crate(-.82, -.08, .62, .46, 52); block(-1.24, -.45, -.44, .36)
    # zaplecze: najpierw zabite deskami, potem z dziurą, przez którą ktoś przeszedł
    for a, b, h0 in ((-2.95, -2.85, 2.15), (-1.95, -1.85, 2.15)):
        s.E.box(a, b, 0, .06, 0, h0, timber(DARK, "z"))
    s.E.box(-2.95, -1.85, 0, .07, 2.10, 2.22, timber(DARK, "y"))
    before = set(bpy.data.objects)
    s.E.box(-2.85, -1.95, 0, .05, 0, 2.10, planks((0.10, 0.066, 0.04), .16, "z"))
    for z, t in ((.55, .10), (1.12, -.06), (1.66, .05)):
        s.E.beam(-2.98, z - t, -1.82, z + t, .15, timber(OAK, "y"), .07)
    whole = set(bpy.data.objects) - before
    s.E.box(-2.85, -1.95, 0, .050, 0, 2.10, flat((0.0015, 0.0012, 0.001), 1, 0, 0))
    rr = random.Random(41)
    for i in range(6):  # strzępy desek zostały przy futrynie
        a = -2.85 + i * .15
        top, low = 2.10 - rr.uniform(.05, .42) * (1.5 if i in (0, 5) else .7), rr.uniform(.06, .30) * (2.2 if i in (0, 5) else .8)
        wd = timber((0.10, 0.066, 0.04), "z")
        mesh([s.E.p(u, o, z) for o in (.052, .082) for u, z in ((a + .01, 2.10), (a + .14, 2.10), (a + .14, top), (a + rr.uniform(.04, .10), top - rr.uniform(.08, .22)), (a + .01, top + .04))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), *[(k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5) for k in range(5)]], wd, "strzep")
        mesh([s.E.p(u, o, z) for o in (.052, .082) for u, z in ((a + .01, 0), (a + .14, 0), (a + .14, low), (a + rr.uniform(.04, .10), low + rr.uniform(.06, .20)), (a + .01, low - .02))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), *[(k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5) for k in range(5)]], wd, "strzep")
    s.E.beam(-2.98, 1.76, -2.62, 1.60, .15, timber(OAK, "y"), .07); s.E.beam(-2.02, .62, -1.82, .66, .15, timber(OAK, "y"), .07)
    for x, y, L, r_, t in ((3.35, -2.20, .95, 18, 0), (3.05, -2.62, .70, -35, 0), (2.75, -1.95, .55, 62, 0), (3.55, -1.72, .60, 80, 0), (2.45, -2.45, .32, 10, 0), (3.70, -2.72, 1.10, 84, 14)):
        box((x, y, .004), (L, .14, .03), timber((0.10, 0.066, 0.04), "x"), r_, 0, t)
    smear((3.95, -2.40), (3.0, -2.25), .26, 21)
    for k, group in enumerate((whole, set(bpy.data.objects) - before - whole)):
        for ob in group:
            ob["stan"] = k
    smear((1.9, -2.2), (2.6, .9), .32, 5); blood(2.65, 1.15, .42, 8); blood(-1.4, 1.2, .3, 13)
    s.S.box(1.6, 3.2, 0, .012, 1.25, 1.95, flat((0.045, 0.052, 0.048), .85)); chalk = flat((0.42, 0.42, 0.38), .9)
    for i, t in enumerate(("ŚLEDZIE 12", "SÓL  BRAK", "MIĘSO  BRAK")):
        s.S.text(t, 2.4, 1.78 - i * .20, .13, chalk, .016)
    hanging_lamp(-1.9, -1.75, 2.10, h, 40); hanging_lamp(2.5, .9, 2.05, h, 0)
    return dict(offset=(240, -150, 0), map=(747, 786), ambient=(0.022, 0.020, 0.016), fire=False, solid=list(SOLID), start=(-3.2, 0), cameras={
        "sklep_drzwi": cam((.55, -2.55, 2.45), (-2.75, .35, .62), 60, (x0, -1.05, -1.75, y1)),
        "sklep_mieso": cam((-3.55, -1.30, 2.42), (.10, 1.35, .82), 58, (-1.75, -1.05, .95, y1)),
        "sklep_srodek": cam((-3.65, 1.25, 2.50), (-.10, -1.90, .40), 60, (x0, y0, x1, -1.05)),
        "sklep_lada": cam((3.45, -2.60, 2.48), (1.95, 1.05, .78), 60, (.95, -1.05, x1, y1)),
        "sklep_zaplecze": dict(pos=(.75, -1.98, 1.42), at=(4.0, -2.38, 1.16), fov=48, zone=[], hold=[], fill=[((2.3, -1.15, 2.35), (1.0, 0.66, 0.36), 24)]),
        "sklep_zaplecze_po": dict(pos=(.75, -1.98, 1.42), at=(4.0, -2.38, 1.16), fov=48, zone=[], hold=[], fill=[((2.3, -1.15, 2.35), (1.0, 0.66, 0.36), 24)], stan=1),
        "sklep_srodek_po": dict(cam((-3.65, 1.25, 2.50), (-.10, -1.90, .40), 60), stan=1)})


# --------------------------------------------------------------------- 9 ---
def tall_clock(hand=True):
    """Zegar szafkowy, przodem na południe. Bez wskazówki minutowej."""
    wd, dk = timber((0.13, 0.058, 0.028), "z"), timber(DARK, "x")
    bx(-.27, -.32, 0, .27, 0, .12, dk); bx(-.24, -.29, .12, .24, 0, .62, wd); bx(-.26, -.31, .60, .26, 0, .66, dk)
    bx(-.19, -.25, .66, .19, 0, 1.52, wd); bx(-.26, -.31, 1.50, .26, 0, 1.56, dk); bx(-.25, -.30, 1.56, .25, 0, 2.08, wd); bx(-.29, -.34, 2.06, .29, 0, 2.12, dk)
    lathe((0, -.16, 2.12), [(.05, 0), (.03, .03), (.055, .08), (.01, .15)], BRASS(), 12)
    bx(-.13, -.262, .78, .13, -.25, 1.42, kit.glass()); lathe((0, -.268, .98), [(.07, 0), (.07, .008)], BRASS(), 18, (0, -1, 0)); rod((0, -.268, .98), (0, -.268, 1.42), .006, BRASS(), 6)
    lathe((0, -.30, 1.82), [(.215, 0), (.215, .012), (.195, .016)], BRASS(), 32, (0, -1, 0)); lathe((0, -.317, 1.82), [(.192, 0), (.192, .002)], flat((0.52, 0.48, 0.37), .5, .1, .3), 32, (0, -1, 0))
    ink = flat((0.02, 0.02, 0.02))
    for i, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = i * math.pi / 6
        text(t, (.145 * math.sin(a), -.320, 1.82 + .145 * math.cos(a)), .042, ink, "S", True, .001)
    for i in range(60):
        a = i * math.pi / 30
        lathe((.180 * math.sin(a), -.319, 1.82 + .180 * math.cos(a)), [(.0035 if i % 5 == 0 else .0018, 0), (.0015, .001)], ink, 6, (0, -1, 0))
    if hand:
        beam((0, -.325, 1.82), (-.078, -.325, 1.865), .016, ink, .004)  # dziesiąta, tak samo zaczyna zagadka


def sofa():
    le, wd = cloth((0.10, 0.028, 0.024), .6), timber(DARK, "z")
    soft((0, -.45, .16), (1.9, .80, .22), le); soft((-.44, -.50, .36), (.84, .62, .16), le, r=.07); soft((.44, -.50, .36), (.84, .62, .16), le, r=.07)
    soft((0, -.12, .30), (1.86, .22, .66), le, r=.09, tilt=-7)
    for s in (-1, 1):
        soft((s * .92, -.45, .20), (.20, .80, .46), le, r=.09)
        for v in (-.78, -.1):
            lathe((s * .85, v, 0), [(.02, 0), (.036, .16)], wd, 8)


def mayor_stairs(x0, y1, top):
    """Schody burmistrza. top: poziom podłogi na piętrze."""
    wd, dk, side = timber(OAK, "y"), timber(DARK, "z"), planks((0.10, 0.052, 0.028), .15, "z", .45)
    xl, yl, low, rise = -4.0, 2.40, 1.65, .22   # wschodni brzeg podestu, południowy brzeg biegu, pierwszy stopień i jego wysokość
    for i in range(3):
        y = low + i * .27
        bx(x0, y - .03, (i + 1) * rise - .045, xl, y1 if i == 2 else y + .28, (i + 1) * rise, timber(OAK, "x")); bx(x0, y, i * rise, xl, y + .03, (i + 1) * rise - .045, timber(DARK, "x"))
    n, z0 = 11, 3 * rise
    run, up = .26, (top - z0) / 11
    for i in range(n):
        x, z = xl + i * run, z0 + (i + 1) * up
        bx(x - .035, yl - .05, z - .045, x + run + .005, y1, z, wd); bx(x, yl, z - up, x + .03, y1, z - .045, timber(DARK, "y"))
        bx(x, yl, 0, x + run, yl + .05, z - .045, side)  # zabudowany bok
        for u in (.06, .19):
            beam((x + u, yl + .02, z), (x + u, yl + .02, z + .80 + (u - .13) / run * up), .030, timber(OAK, "z"))
    end = xl + n * run
    beam((xl, yl + .02, z0 + up * .5 + .84), (end, yl + .02, top + up * .5 + .84 - .02), .060, timber(DARK, "x"), .075)
    beam((xl, yl - .012, z0 + .04), (end, yl - .012, top + .02), .03, timber(DARK, "x"), .22)  # policzek
    bx(xl, low, 0, xl + .05, yl, .10, side)
    for i in range(3):
        bx(xl, low + i * .27, 0, xl + .05, low + (i + 1) * .27, (i + 1) * rise - .045, side)
    for y in (low - .02, yl):
        bx(xl - .03, y - .05, 0, xl + .07, y + .05, 2.28, dk); lathe((xl + .02, y, 2.28), [(.06, 0), (.07, .03), (.05, .09), (.01, .13)], dk, 14)
    ir, brass = metal((0.050, 0.048, 0.046), .62, .4), BRASS()
    for i in range(9):  # krata: furtka na dole i bok aż do słupka
        rod((x0 + .06 + i * .108, low - .02, .02), (x0 + .06 + i * .108, low - .02, 2.12), .013, ir, 8)
        lathe((x0 + .06 + i * .108, low - .02, 2.12), [(.013, 0), (.022, .03), (.0, .10)], ir, 8)
    for i in range(6):
        rod((xl + .02, low + .10 + i * .115, .3), (xl + .02, low + .10 + i * .115, 2.12), .013, ir, 8)
    for z in (.12, 1.05, 2.02):
        bx(x0, low - .035, z, xl, low - .005, z + .04, ir)
        if z > 1:
            bx(xl + .005, low, z, xl + .035, yl, z + .04, ir)
    box((xl - .16, low - .05, .97), (.16, .06, .22), brass); lathe((xl - .16, low - .085, 1.06), [(.012, 0), (.012, .012)], flat((0.01, 0.01, 0.01)), 10, (0, -1, 0))
    bx(x0 + .02, y1 - .20, 1.86, x0 + .26, y1, 1.90, timber(OAK, "x")); oil_lamp(x0 + .14, y1 - .11, 1.90, 15)


def burmistrz():
    """Dom burmistrza (9), parter: salon z kominkiem i zegarem szafkowym. Drzwi od wschodu, schody za kratą w północno-zachodnim kącie."""
    x0, x1, y0, y1, h = -5.0, 5.0, -3.4, 3.4, 3.1
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.130, 0.036, 0.031), (0.160, 0.052, 0.041)), planks((0.125, 0.066, 0.034), .16, "y", .4), planks((0.10, 0.052, 0.028), .15, "z", .45), None, top=1.05)
    # w suficie jest otwór, którym schody wychodzą na piętro
    ox, oy = (-3.55, -1.12), 2.38
    cl, bm = planks((0.10, 0.063, 0.036), .2, "x"), timber((0.095, 0.056, 0.031), "y")
    bx(x0 - .25, y0 - .25, h, x1 + .25, oy, h + .1, cl); bx(x0 - .25, oy, h, ox[0], y1 + .25, h + .1, cl); bx(ox[1], oy, h, x1 + .25, y1 + .25, h + .1, cl)
    for x in (-3.68, -1.9, -.2, 1.3, 2.8):
        bx(x - .08, y0, h - .17, x + .08, oy - .1 if x == -1.9 else y1, h, bm)
    bx(-3.60, oy - .12, h - .17, -1.02, oy, h + .1, timber((0.095, 0.056, 0.031), "x"))
    up = planks((0.085, 0.046, 0.026), .15, "z", .5)
    bx(ox[0], y1, h + .2, ox[1], y1 + .2, 5.2, up); bx(ox[0], oy - .12, h + .1, ox[1], oy, 5.2, up); bx(ox[0] - .1, oy, h + .1, ox[0], y1, 5.2, up); bx(ox[1], oy, 4.6, ox[1] + 1.2, y1, 5.2, up); bx(ox[0], oy, 5.2, ox[1] + 1.2, y1, 5.3, up)
    rooms.door(s.E, .35, 1.05, 2.15)
    rooms.window(s.S, 2.7, 1.1, 1.05, 1.35, (0.055, 0.035, 0.025)); lamp((2.7, y0 + .34, 1.8), COLD, 11, .35)
    rooms.window(s.E, -2.1, 1.1, 1.0, 1.35, (0.055, 0.035, 0.025)); lamp((x1 - .34, -2.1, 1.8), COLD, 9, .35)
    # kominek z portretem
    placed(.4, y1, 0, fireplace, 1.8, 1.25, True, (0.10, 0.09, 0.085), h); block(-1.05, y1 - 1.0, 1.85, y1)
    s.N.box(-.12, .92, .50, .54, 1.86, 2.86, timber((0.30, 0.20, 0.06), "x")); s.N.box(-.04, .84, .54, .545, 1.94, 2.78, flat((0.030, 0.026, 0.022), .5))
    coat, skin = flat((0.018, 0.018, 0.024), .6), flat((0.22, 0.145, 0.10), .6, .2, .7)
    mesh([s.N.p(.40 + a, .547, 1.94 + b) for a, b in ((-.34, 0), (.34, 0), (.33, .20), (.24, .32), (.09, .38), (-.09, .38), (-.24, .32), (-.33, .20))], [tuple(range(8))], coat, "surdut")
    mesh([s.N.p(.40 + a, .549, 1.94 + b) for a, b in ((-.055, .40), (0, .14), (.055, .40))], [(0, 1, 2)], flat((0.34, 0.31, 0.25), .7), "koszula")
    mesh([s.N.p(.40 + .092 * math.cos(math.pi * i / 10), .551, 2.44 + .135 * math.sin(math.pi * i / 10)) for i in range(20)], [tuple(range(20))], skin, "twarz")
    for a, b in ((-.12, -.03), (-.09, .05), (-.05, -.05)):  # zdrapane oczy
        s.N.beam(.40 + a, 2.47 + b, .54 + a * .3, 2.47 - b * .6, .022, flat((0.30, 0.27, 0.21), .9), .552)
    rooms.candle(-.55, y1 - .30, 1.61, .13, 8); rooms.candle(1.35, y1 - .30, 1.61, .10, 0)
    # dywan, fotele i kanapa wokół kominka
    rug(.4, .95, 3.4, 2.3, (0.10, 0.022, 0.026))
    placed(-1.45, 1.35, 62, rooms.armchair, 0, 0, 0); block(-1.90, .92, -1.0, 1.80)
    placed(2.25, 1.50, -68, rooms.armchair, 0, 0, 0); block(1.82, 1.05, 2.70, 1.95)
    placed(.4, -.35, 180, sofa); block(-.66, -.42, 1.46, .52)
    placed(.4, 1.08, 0, table_set, .9, .5, .42); block(-.08, .80, .88, 1.36)
    bottle(.22, 1.10, .42, (0.05, 0.022, 0.01), .24); lathe((.55, 1.02, .42), [(.03, 0), (.035, .07), (.032, .07)], kit.glass(), 12)
    # biblioteka na zachodniej ścianie i biurko
    placed(x0, -.05, 90, lambda: rooms.bookcase(-1.75, 0, 0, 2.5, .34, 21)); placed(x0, -.05, 90, lambda: rooms.bookcase(.0, 1.25, 0, 2.5, .34, 22)); block(x0, -1.9, x0 + .42, 1.24)
    placed(-3.05, -2.35, 180, table_set, 1.7, .80, .78); block(-3.95, -2.80, -2.15, -1.92)
    box((-3.05, -2.30, .78), (.62, .42, .006), flat((0.03, 0.055, 0.035), .8), 0); paper(-3.05, -2.28, .787, 5); paper(-2.86, -2.35, .79, -12); oil_lamp(-3.70, -2.42, .78, 13, 1.1)
    for i in range(4):
        box((-2.42, -2.42, .78 + i * .045), (.26, .19, .043), flat(((0.05, 0.06, 0.09), (0.13, 0.03, 0.025), (0.16, 0.10, 0.045), (0.035, 0.06, 0.045))[i], .7), 11 * i - 14)
    rooms.chair(-3.05, -2.95, 0); block(-3.95, y0, -2.15, -2.75)  # za biurkiem jest za ciasno, żeby tam wejść
    frame(s.S, -3.05, 1.55, .9, .66, rooms.picture(rooms.os.path.join(rooms.ROOT, "assets", "ui", "mapa.png")))
    # zegar
    placed(-.55, y0, 180, tall_clock); block(-.92, y0, -.18, y0 + .40)
    frame(s.S, .45, 1.5, .5, .64, flat((0.10, 0.085, 0.06), .6, .4, .9)); frame(s.S, 1.35, 1.6, .36, .46, flat((0.26, 0.21, 0.14), .6, .3, .8))
    placed(1.05, y0, 180, cabinet, 1.3, .90, .46, None, 2); block(.35, y0, 1.76, y0 + .52)
    jar(.65, y0 + .22, .90, .07, .22, salt()); bottle(1.35, y0 + .24, .90); bottle(1.48, y0 + .18, .90, (0.03, 0.018, 0.01))
    # schody za kratą w północno-zachodnim rogu: trzy stopnie na podest w kącie, a potem bieg na wschód, wzdłuż ściany, aż przez sufit
    mayor_stairs(x0, y1, h + .1)
    block(x0, 1.56, -3.92, y1); block(-4.0, 2.28, -1.08, y1)
    # palma w donicy, wieszak przy drzwiach
    lathe((x1 - .45, 2.85, 0), [(.16, 0), (.24, .10), (.26, .34), (.23, .36)], flat((0.05, 0.07, 0.10), .3, .2, .5), 18); heap((x1 - .45, 2.85, .32), .2, .06, flat((0.05, 0.035, 0.02)), 2); block(x1 - .8, 2.5, x1, y1)
    rr, lf = random.Random(3), flat((0.055, 0.050, 0.020), .8, .3, .6)
    for i in range(13):
        a, l = i * 2.4, rr.uniform(.45, .85)
        p = [Vector((x1 - .45, 2.85, .36)) + Vector((l * .55 * t * math.cos(a), l * .55 * t * math.sin(a), l * 1.15 * math.sin(t * 1.9))) for t in (0, .3, .6, .85, 1.0)]
        p = [Vector((min(q.x, x1 - .03), min(q.y, y1 - .03), q.z)) for q in p]
        sweep(p, .035, .008, lf)
    s.E.box(1.25, 2.05, 0, .03, 1.62, 1.74, timber(OAK, "y")); curtain(s.E, 1.35, 1.75, .70, 1.68, cloth((0.035, 0.032, 0.034)), 3, .12)
    blood(3.2, -.9, .42, 3); smear((3.2, -.9), (4.6, .25), .34, 7); blood(-2.0, -.9, .30, 6)
    placed(.4, -1.25, 0, chandelier, 2.35, 8, .62, 0); placed(3.3, 1.2, 0, chandelier, 2.45, 5, .40, 0)
    return dict(offset=(0, -210, 0), map=(500, 455), ambient=(0.026, 0.019, 0.016), fire=True, solid=list(SOLID), start=(4.25, .35), cameras={
        "burm_drzwi": cam((1.90, -3.05, 2.80), (3.85, -.35, .60), 66, (2.20, y0, x1, y1)),
        "burm_kominek": cam((3.70, -1.35, 2.75), (-.35, 1.55, .75), 56, (-2.2, -.42, 2.20, y1)),
        "burm_zegar": cam((2.70, .30, 2.65), (-.95, -2.45, .80), 54, (-1.85, y0, 2.20, -.42)),
        "burm_biurko": cam((-.75, 1.55, 2.70), (-3.75, -1.95, .70), 58, (x0, y0, -1.85, -.42)),
        "burm_schody": cam((-.75, -1.95, 2.55), (-3.35, 2.35, 1.22), 60, (x0, -.42, -2.2, y1)) | dict(fill=[((-2.75, .75, 2.25), (1.0, .66, .36), 16)]),
        "burm_cyferblat": dict(pos=(-.18, -1.75, 1.78), at=(-.62, -3.05, 1.62), fov=44, zone=[], hold=[])})


# -------------------------------------------------------------------- 10 ---
@material
def stained(g, a, b, c):
    """Witraż, przez który świeci księżyc."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    u = g.math("ADD", s.outputs[0], s.outputs[1])
    cell = g.n("TexVoronoi", {"Vector": g.n("CombineXYZ", {0: u, 1: s.outputs[2]}).outputs[0], "Scale": 5.5, "Randomness": .75})
    edge = g.n("TexVoronoi", {"Vector": g.n("CombineXYZ", {0: u, 1: s.outputs[2]}).outputs[0], "Scale": 5.5, "Randomness": .75}, feature="DISTANCE_TO_EDGE").outputs[0]
    k = g.n("SeparateColor", {0: cell.outputs["Color"]})
    col = g.mix(g.step(k.outputs[0], .45, .46), a, b)
    col = g.mix(g.step(k.outputs[1], .74, .75), col, c)
    lead = g.step(edge, .02, .04)
    g.out((0.01, 0.01, 0.01), .2, emit=col, estr=g.math("MULTIPLY", lead, .85))


def lancet(f, u, z, w, h, mat, frame_mat):
    """Ostrołukowe okno."""
    n, top = 7, []
    r = w * 1.05
    for i in range(n + 1):
        t = i / n * math.acos((r - w / 2) / r)
        top.append((w / 2 - r + r * math.cos(t), r * math.sin(t)))
    pts = [(-w / 2, 0), (w / 2, 0)] + [(a, h + b) for a, b in top] + [(-a, h + b) for a, b in top[::-1][1:]]
    mesh([f.p(u + a, .012, z + b) for a, b in pts], [tuple(range(len(pts)))], mat, "witraz")
    line = [f.p(u + a, .05, z + b) for a, b in pts]
    d = Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0))
    sweep(line, .09, .13, frame_mat, d, True)
    f.box(u - .015, u + .015, .012, .045, z, z + h + top[-1][1], frame_mat)
    for k in (.33, .66, 1.0):
        f.box(u - w / 2, u + w / 2, .012, .04, z + h * k - .012, z + h * k + .012, frame_mat)


def pew(L=2.1):
    """Ławka kościelna, przodem na południe."""
    wd = timber((0.105, 0.060, 0.032), "x")
    bx(-L / 2, -.36, .42, L / 2, 0, .46, wd); beam((0, 0, .46), (0, .08, .98), L, planks((0.115, 0.066, 0.036), .16, "x", .5), .035)
    bx(-L / 2, .05, .96, L / 2, .13, 1.02, wd); bx(-L / 2, .10, .60, L / 2, .24, .625, wd)
    for s in (-1, 1):
        bx(s * L / 2 - .03, -.38, 0, s * L / 2 + .03, .14, .62, timber(DARK, "z")); bx(s * L / 2 - .03, -.04, .62, s * L / 2 + .03, .14, 1.06, timber(DARK, "z"))


def kosciol():
    """Kościół (10). Wrota od zachodu, ołtarz na wschodzie, a za nim płyta nad zejściem."""
    x0, x1, y0, y1, h = -8.0, 8.0, -4.4, 4.4, 5.0
    st = kit.stone((0.185, 0.175, 0.165), 1.0, False)
    s = Shell(x0, x1, y0, y1, h, st, kit.slabs((0.155, 0.150, 0.145), 1.1, .6), None, None)
    for a in (-1, 1):  # dach
        mesh([(x0 - .3, a * 4.7, h - .1), (x1 + .3, a * 4.7, h - .1), (x1 + .3, 0, 7.6), (x0 - .3, 0, 7.6), (x0 - .3, a * 4.7, h + .15), (x1 + .3, a * 4.7, h + .15), (x1 + .3, 0, 7.85), (x0 - .3, 0, 7.85)], kit.BOX_F, planks((0.085, 0.055, 0.034), .24, "x"), "dach")
    for f in (s.W, s.E):
        f.box(y0 - .3, y1 + .3, -.25, 0, h, 7.8, st)
    bm = timber((0.085, 0.050, 0.028), "y")
    for i in range(6):
        x = -6.7 + i * 2.68
        beam((x, y0, h - .05), (x, y1, h - .05), .20, bm)
        for a in (-1, 1):
            beam((x, a * 4.35, h - .1), (x, 0, 7.5), .16, bm); beam((x, a * 1.6, h), (x, 0, 6.6), .10, bm)
        beam((x, 0, h), (x, 0, 7.5), .12, bm)
    # wrota
    rooms.door(s.W, 0.0, 1.5, 2.6)
    s.W.box(-.02, .02, .03, .06, 0, 2.6, timber(DARK, "z"))
    # filary
    pil = kit.stone((0.215, 0.205, 0.195), .8, False)
    for x in (-5.36, -2.68, 0.0, 2.68):
        for y in (-2.95, 2.95):
            lathe((x, y, 0), [(.40, 0), (.40, .20), (.32, .28), (.27, .36), (.26, 4.2), (.32, 4.35), (.42, 4.55), (.42, h)], pil, 16); block(x - .36, y - .36, x + .36, y + .36)
    red, blue = stained((0.20, 0.035, 0.030), (0.30, 0.17, 0.05), (0.05, 0.10, 0.24)), stained((0.05, 0.10, 0.26), (0.06, 0.20, 0.17), (0.30, 0.18, 0.06))
    for i, x in enumerate((-6.7, -4.02, -1.34, 1.34, 4.02)):
        for f, a in ((s.N, 1), (s.S, -1)):
            lancet(f, x, 1.7, .95, 1.7, red if (i + (a > 0)) % 2 else blue, pil)
            if i % 2 == (a > 0):
                lamp((x, a * 3.95, 2.7), (0.42, 0.55, 0.95), 24, .5)
    # rozeta nad ołtarzem
    lathe(s.E.p(0, .0, 5.35), [(1.05, 0), (1.05, .015)], red, 32, (-1, 0, 0)); ring = [s.E.p(1.08 * math.cos(2 * math.pi * i / 32), .06, 5.35 + 1.08 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    sweep(ring, .12, .12, pil, (-1, 0, 0), True)
    for i in range(8):
        a = math.pi * i / 8
        beam(s.E.p(1.05 * math.cos(a), .03, 5.35 + 1.05 * math.sin(a)), s.E.p(-1.05 * math.cos(a), .03, 5.35 - 1.05 * math.sin(a)), .05, pil, .05)
    # ławki: dwa rzędy z przejściem, kilka przesuniętych pod ściany
    for i, x in enumerate((-4.4, -3.2, -2.0, -.8, .4, 1.6)):
        for a in (-1, 1):
            if (i, a) in ((1, 1), (4, -1)):
                continue
            t = {(0, -1): (.15, -7), (3, 1): (-.1, 5), (5, -1): (.05, -4)}.get((i, a), (0, 0))
            placed(x + t[0], a * 1.72, 90 + t[1], pew, 1.9); block(x + t[0] - .24, a * 1.72 - 1.0, x + t[0] + .48, a * 1.72 + 1.0)
    placed(-3.3, 3.82, 176, pew, 2.0); block(-4.35, 3.35, -2.25, y1); placed(.55, -3.92, 4, pew, 2.0); block(-.5, y0, 1.6, -3.55)
    # chodnik
    bx(-7.4, -.62, 0, 4.0, .62, .008, cloth((0.095, 0.018, 0.018))); bx(-7.4, -.70, 0, 4.0, .70, .005, cloth((0.24, 0.17, 0.07)))
    # podwyższenie i ołtarz
    mar = kit.stone((0.30, 0.285, 0.26), 1.4, False)
    bx(3.95, -2.9, 0, x1, 2.9, .012, kit.slabs((0.20, 0.19, 0.18), .8, .5))
    bx(4.9, -1.10, .0, 5.70, 1.10, .16, mar); bx(5.0, -.95, .16, 5.60, .95, .96, mar); bx(4.93, -1.05, .96, 5.67, 1.05, 1.06, mar); block(4.86, -1.14, 5.74, 1.14)
    bx(4.90, -.55, 1.062, 5.70, .55, 1.07, cloth((0.40, 0.38, 0.33))); bx(4.905, -.55, .55, 4.925, .55, 1.066, cloth((0.40, 0.38, 0.33)))
    candles([(5.15 + .12 * math.sin(i * 2.1), -.88 + i * .11 + (.55 if i > 4 else 0), 1.06) for i in range(12)], 18, 4, 5)
    blood(5.3, .05, .26, 5, 1.073); smear((3.2, .1), (4.7, .3), .4, 9)
    # krzyż z mięsa, taki sam jak na wyspie, tylko mniejszy
    wd = timber((0.075, 0.042, 0.022), "z")
    beam((7.72, 0, .0), (7.72, 0, 3.9), .22, wd); beam((7.72, -1.05, 2.95), (7.72, 1.05, 2.95), .20, wd)
    growth([(7.62, rr_ * .12, .4 + i * .22, .20 + .06 * math.sin(i * 1.3)) for i, rr_ in enumerate([math.sin(k * 1.7) for k in range(14)])] + [(7.62, -.95 + i * .19, 2.95 + .05 * math.sin(i * 2.0), .17 + .04 * math.cos(i)) for i in range(11)])
    # płyta za ołtarzem
    bx(6.05, -.62, 0, 7.15, .62, .010, flat((0.02, 0.018, 0.017), .9)); box((6.60, 0, .008), (1.04, 1.18, .075), kit.stone((0.25, 0.24, 0.225), 1.6, False), 0)
    sweep([(6.60 + .13 * math.cos(2 * math.pi * i / 20), .13 * math.sin(2 * math.pi * i / 20) - .10, .095) for i in range(20)], .026, .026, IRON(), closed=True); box((6.60, .05, .083), (.09, .05, .05), IRON())
    for a, b in (((6.60, .22), (6.60, .50)), ((6.47, .38), (6.73, .38))):  # wykuty krzyż
        beam((*a, .084), (*b, .084), .035, flat((0.05, 0.045, 0.04), .95), .004)
    for i in range(18):
        a = 2 * math.pi * i / 18
        heap((6.60 + .72 * math.cos(a), .80 * math.sin(a), .010), .07, .03, salt(), i, .8)
    # ambona, świecznik, chrzcielnica
    lathe((4.35, 2.45, 0), [(.16, 0), (.13, .2), (.11, .8), (.42, 1.05), (.44, 1.95), (.47, 2.0), (.40, 2.0), (.38, 1.15)], timber((0.105, 0.060, 0.032), "z"), 8, smooth=False); block(3.92, 2.02, 5.05, y1)
    lathe((-6.45, -2.2, 0), [(.30, 0), (.28, .08), (.13, .18), (.12, .75), (.34, .95), (.36, 1.08), (.30, 1.08), (.24, 1.0)], mar, 16); heap((-6.45, -2.2, .96), .26, .10, salt(), 2); block(x0, -2.65, -6.1, -1.75)
    ir = IRON()
    for x, y in ((4.35, -2.2), (6.9, 2.35)):
        rod((x, y, 0), (x, y, 1.25), .02, ir); lathe((x, y, 0), [(.2, 0), (.18, .03), (.03, .06)], ir, 14); lathe((x, y, 1.25), [(.24, 0), (.25, .02), (.02, .02)], ir, 16)
        candles([(x + .17 * math.cos(i * 1.26), y + .17 * math.sin(i * 1.26), 1.27) for i in range(5)], 20, int(x), 2 if x < 5 else 0); block(x - .24, y - .24, x + .24, y + .24)
    # znicze przy wejściu i stolik z księgą
    placed(-7.0, 2.6, 180, table_set, .9, .55, .82); block(-7.5, 2.26, -6.5, 2.94); box((-7.0, 2.6, .82), (.40, .28, .05), flat((0.06, 0.03, 0.025), .6), 6); paper(-7.09, 2.6, .872, 6, .18, .26); paper(-6.90, 2.6, .872, 6, .18, .26)
    candles([(-7.32, 2.55, .82), (-7.30, 2.70, .82), (-6.68, 2.68, .82)], 8, 7, 1)
    candles([(-3.1 + .16 * i, -4.05 + .10 * (i % 2), .0) for i in range(9)], 11, 9, 3); candles([(2.75 + .14 * i, 4.05 - .12 * (i % 3), .0) for i in range(8)], 9, 10, 2); block(2.5, 3.55, 3.9, y1)
    placed(-2.68, 0, 0, chandelier, 3.6, 8, .8, 0); placed(2.68, 0, 0, chandelier, 3.6, 8, .8, 0)
    # worki i skrzynie, którymi zastawiono boczne drzwi
    kit.crate(6.9, -3.75, 0, .80, 8); kit.crate(6.05, -3.85, 0, .66, -10); block(5.65, y0, x1, -3.25)
    kit.sack(7.2, 3.7, 0, 30); kit.sack(6.6, 3.85, 0, -10); kit.sack(6.9, 3.78, .25, 60); block(6.1, 3.35, x1, y1)
    return dict(offset=(60, -220, 0), map=(855, 520), ambient=(0.021, 0.020, 0.026), fire=False, solid=list(SOLID), start=(-7.2, 0), cameras={
        "kosciol_wrota": cam((-3.75, -3.30, 3.60), (-6.90, .55, .85), 60, (x0, -2.85, -5.0, 2.85)),
        "kosciol_nawa": cam((-7.55, 1.25, 3.70), (-1.20, -.35, .95), 54, (-5.0, -2.85, -1.35, 2.85), (2.9, y0, 4.1, -3.35)),
        "kosciol_lawki": cam((-1.75, 1.95, 3.70), (1.55, -.75, .55), 62, (-1.35, -2.85, 3.1, 2.85), (2.3, y0, 2.9, -2.85), (2.9, -3.35, 5.65, -2.85), (4.1, y0, 5.65, -3.35)),
        "kosciol_polnoc": cam((3.35, 3.62, 3.50), (-3.0, 3.15, .15), 60, (x0, 2.85, 2.3, y1)),
        "kosciol_poludnie": cam((3.35, -3.62, 3.50), (-3.0, -3.15, .15), 60, (x0, y0, 2.3, -2.85)),
        "kosciol_oltarz": cam((3.05, -3.85, 3.05), (5.35, .75, .85), 62, (3.1, -2.85, 5.9, 2.85), (2.3, 2.85, 5.9, y1), (5.9, 2.0, x1, y1)),
        "kosciol_plyta": cam((4.55, 1.95, 3.05), (6.95, -.60, .55), 60, (5.9, y0, x1, 2.0)),
        "kosciol_wierni": dict(pos=(6.55, -1.70, 1.35), at=(2.70, .35, 1.30), fov=42, zone=[], hold=[]),
        "kosciol_wysoko": dict(pos=(7.55, 0.60, 4.70), at=(-1.50, -.10, .60), fov=56, zone=[], hold=[]),
        "kosciol_zejscie": dict(pos=(5.95, -.95, 1.15), at=(6.75, .20, .05), fov=50, zone=[], hold=[])})


def growth(balls, res=.055, threshold=.45, mat=None):
    """Narośl z mięsa: kule (x, y, z, promień) zlane w jedną bryłę."""
    me = bpy.data.metaballs.new("narosl")
    me.resolution, me.threshold = res, threshold
    for x, y, z, r in balls:
        e = me.elements.new()
        e.co, e.radius = (x, y, z), r * 1.6
    tmp = bpy.data.objects.new("narosl", me)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    m.materials.clear(); m.materials.append(mat or kit.flesh()); m.shade_smooth()
    o = bpy.data.objects.new("narosl", m)
    bpy.context.scene.collection.objects.link(o)
    return o


@material
def rock_salt(g):
    """Sól prosto ze ściany wyrobiska: brudna, z ciemnymi żyłami."""
    pos = g.pos()
    big, small = g.noise(pos, .9, 8, .7), g.noise(pos, 7, 6, .7)
    band = g.noise(g.scaled(pos, (.35, .35, 3.2)), 1.3, 5, .6)
    col = g.mix(big, (0.17, 0.165, 0.155), (0.44, 0.42, 0.39))
    col = g.mix(g.step(band, .52, .64, 0, .7), col, (0.17, 0.085, 0.055))
    col = g.mix(g.step(small, .60, .70), col, (0.62, 0.61, 0.58))
    g.out(col, .48, g.bump(g.math("ADD", big, g.math("MULTIPLY", small, .5)), .9, .05))


# -------------------------------------------------------------------- 13 ---
@material
def straw(g):
    """Słoma: każde źdźbło ma inny odcień."""
    one, nz = g.n("NewGeometry").outputs["Random Per Island"], g.noise(g.pos(), 2.0, 5.0, .7)
    g.out(g.mix(1.0, g.mix(one, (0.13, 0.085, 0.030), (0.36, 0.26, 0.105)), g.mix(nz, (.45, .42, .40), (1.1, 1.05, 1.0)), "MULTIPLY"), .95, g.bump(nz, .6, .03))


def scatter(place, n, seed=0, L=.16, w=.007):
    """Rozrzucone źdźbła. place(rr) podaje środek i wektor prostopadły do podłoża."""
    rr, v, f = random.Random(seed), [], []
    for i in range(n):
        c, up = place(rr)
        c, up = Vector(c), Vector(up).normalized()
        a = up.orthogonal().normalized()
        a.rotate(Matrix.Rotation(rr.uniform(0, 6.283), 3, up))
        d, b = (a + up * rr.uniform(-.05, .35)).normalized() * L * rr.uniform(.4, 1.2) / 2, up.cross(a) * w * rr.uniform(.6, 1.4)
        c = c + up * .012
        v += [c - d - b, c - d + b, c + d]
        f.append((3 * i, 3 * i + 1, 3 * i + 2))
    return mesh(v, f, straw(), "zdzbla")


def bale(x, y, z, rot, seed=0, L=.95, W=.48, H=.40):
    """Kostka siana przewiązana sznurkiem."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    soft((x, y, z), (L, W, H), flat((0.17, 0.115, 0.042), .95, 1.0, .7), rot, .06)
    tw = flat((0.055, 0.040, 0.022), .95)
    for u in (-.22 * L, .22 * L):
        sweep([M @ Vector((u, a * (W / 2 + .004), b)) for a, b in ((-1, .02), (-1, H - .03), (-.9, H + .004), (.9, H + .004), (1, H - .03), (1, .02))], .014, .010, tw, (1, 0, 0))

    def side(rr):
        k, a, b = rr.choice((0, 0, 1, 2, 3)), rr.uniform(-.5, .5), rr.uniform(.05, .95)
        p, n = {0: ((a * L, (rr.random() - .5) * W, H), (0, 0, 1)), 1: ((a * L, -W / 2, b * H), (0, -1, 0)), 2: ((a * L, W / 2, b * H), (0, 1, 0)), 3: ((rr.choice((-.5, .5)) * L, a * W, b * H), (1, 0, 0))}[k]
        if k == 3 and p[0] < 0:
            n = (-1, 0, 0)
        return M @ Vector(p), M.to_3x3() @ Vector(n)
    scatter(side, 420, seed, .15, .008)


def hay_heap(x, y, z, r, h, seed=0):
    heap((x, y, z), r, h, flat((0.16, 0.108, 0.040), .95, 1.0, .7), seed)

    def top(rr):
        t, a = math.sqrt(rr.random()), rr.uniform(0, 6.283)
        return (x + r * t * math.cos(a), y + r * t * math.sin(a), z + h * (1 - t * t) * .92), (math.cos(a) * t, math.sin(a) * t, .8)
    scatter(top, int(1500 * r * r), seed, .22, .008)


@material
def silk(g):
    nz = g.noise(g.pos(), 9.0, 6.0, .7)
    dirt = g.step(g.noise(g.pos(), 2.6, 5.0, .7), .42, .66)
    g.out(g.mix(g.math("MULTIPLY", dirt, .75), g.mix(nz, (0.15, 0.15, 0.135), (0.42, 0.42, 0.38)), (0.085, 0.040, 0.030)), .8, g.bump(nz, 1.0, .05))


def web(c, a, b, n=7, rings=6, seed=0):
    """Pajęczyna w kącie: c to róg, a i b końce skrajnych nici. Między nimi biegną promienie, a po nich łuki."""
    rr, c, a, b = random.Random(seed), Vector(c), Vector(a), Vector(b)
    m = silk()
    spokes = []
    for i in range(n):
        t = i / (n - 1)
        e = a.lerp(b, t)
        spokes.append(c + (e - c) * (rr.uniform(.80, 1.0) if 0 < i < n - 1 else 1.0))
        rod(c, spokes[-1], .0035, m, 4)
    for j in range(1, rings + 1):
        for p, q in zip(spokes, spokes[1:]):
            if rr.random() < .12:
                continue
            k = j / (rings + .4) * rr.uniform(.96, 1.04)
            u, v = c.lerp(p, k), c.lerp(q, k)
            mid = u.lerp(v, .5).lerp(c, .10)
            rod(u, mid, .0028, m, 4); rod(mid, v, .0028, m, 4)


def cocoon(x, y, z, L, seed=0):
    """Człowiek owinięty pajęczyną, głową w dół. z to miejsce, w którym nić trzyma się belki."""
    rr = random.Random(seed)
    rod((x, y, z), (x, y, z - .5), .012, silk(), 6)
    top = z - .45
    body = lambda t: next(a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if t <= b[0])
    prof = [(0, .03), (.05, .07), (.12, .065), (.26, .085), (.34, .080), (.50, .115), (.57, .125), (.66, .115), (.76, .150), (.80, .130), (.835, .055), (.87, .070), (.93, .085), (1.0, .045)]
    flat_ = lambda t: 1.55 if .45 < t < .82 else 1.15
    balls = []
    for i in range(34):
        t = i / 33
        k = body(t) * L / 1.7
        for a in (-1, 1):  # dwie nogi, dwa barki, a między nimi tułów
            balls.append((x + a * k * (flat_(t) - .72), y + .02 * math.sin(t * 9 + seed), top - L * t, k * .92))
    for a in (-1, 1):  # ręce skrzyżowane na piersi
        for i in range(7):
            t = i / 6
            balls.append((x + a * (.20 - .30 * t) * L / 1.7, y - (.09 + .05 * math.sin(3.1 * t)) * L / 1.7, top - L * (.60 + .07 * t), .048 * L / 1.7))
    growth(balls, .032, .55, silk())
    for i in range(30):  # nici, którymi go obwiązano
        t0, tilt, ph = rr.uniform(.05, .97), rr.uniform(-.07, .07), rr.uniform(0, 6.28)
        pts = []
        for k in range(21):
            a = 2 * math.pi * k / 20
            t = min(.985, max(.02, t0 + tilt * math.sin(a + ph)))
            q = body(t) * L / 1.7 * 1.06 + .012
            pts.append((x + q * flat_(t) * math.cos(a), y + q * 1.02 * math.sin(a), top - L * t))
        for p, q in zip(pts, pts[1:]):
            rod(p, q, .0045, silk(), 4)
    for k in range(7):  # i te, które rozpięto do belek
        a = rr.uniform(0, 6.28)
        rod((x, y, top - L * rr.uniform(.05, .55)), (x + .8 * math.cos(a), y + .5 * math.sin(a), z + rr.uniform(-.2, .05)), .004, silk(), 4)


def moon_window(f, u, z, w=.8, h=.9, power=16):
    """Małe okno bez firan, przez które wpada księżyc."""
    fr = timber((0.12, 0.085, 0.055), "z")
    f.box(u - w / 2, u + w / 2, -.02, .008, z, z + h, rooms.pane(f))
    for a, b, c, d in ((u - w / 2 - .07, u - w / 2, z - .07, z + h + .07), (u + w / 2, u + w / 2 + .07, z - .07, z + h + .07), (u - w / 2, u + w / 2, z - .07, z), (u - w / 2, u + w / 2, z + h, z + h + .07), (u - .02, u + .02, z, z + h), (u - w / 2, u + w / 2, z + h * .5 - .02, z + h * .5 + .02)):
        f.box(a, b, 0, .05, c, d, fr)
    if power:
        lamp(f.p(u, .55, z + h * .4), (0.42, 0.58, 1.0), power, .35)


def chopping_block(x, y, r=.27, h=.46):
    lathe((x, y, 0), [(r * 1.08, 0), (r, .05), (r * .97, h - .03), (r * .94, h)], kit.bark(), 18)
    lathe((x, y, h - .004), [(r * .93, 0), (r * .90, .008), (.005, .009)], flat((0.24, 0.155, 0.085), .9, .7, .5), 18)
    rr = random.Random(5)
    for i in range(9):
        a, d, t = rr.uniform(0, 3.14), rr.uniform(-.13, .13), rr.uniform(.05, .10)
        box((x + d * math.cos(a), y + d * math.sin(a), h + .003), (t * 2, .008, .004), flat((0.05, 0.03, 0.02), .95), math.degrees(a) + 90)


def stodola():
    """Większa stodoła (13). Wrota od południa, na zachodzie poddasze z sianem, a na wschodzie haki, na które sklepikarz przeniósł mięso."""
    x0, x1, y0, y1, h = -4.5, 4.5, -3.4, 3.4, 3.2
    wall, dk, bm = planks((0.105, 0.070, 0.042), .22, "z"), timber((0.080, 0.050, 0.030), "z"), timber((0.095, 0.058, 0.034), "y")
    s = Shell(x0, x1, y0, y1, h, wall, planks((0.090, 0.062, 0.040), .26, "x", .95), None, None)
    # dach
    top = 5.3
    for a in (-1, 1):
        e, k = a * (y1 + .35), h - .25
        mesh([(x0 - .3, e, k), (x1 + .3, e, k), (x1 + .3, 0, top), (x0 - .3, 0, top), (x0 - .3, e, k + .2), (x1 + .3, e, k + .2), (x1 + .3, 0, top + .2), (x0 - .3, 0, top + .2)], kit.BOX_F, planks((0.070, 0.046, 0.029), .22, "x"), "dach")
    for f in (s.W, s.E):
        f.box(y0 - .3, y1 + .3, -.25, 0, h, top + .1, wall)
    for x in (-3.9, -2.05, 0.0, 2.05, 3.9):
        beam((x, y0, h - .10), (x, y1, h - .10), .17, bm)
        beam((x, 0, h - .1), (x, 0, top - .1), .12, dk)
        for a in (-1, 1):
            beam((x, a * (y1 - .02), h - .12), (x, 0, top - .10), .14, bm); beam((x, a * 1.7, h - .1), (x, a * .1, h + 1.1), .09, bm)
            f = s.N if a > 0 else s.S
            if abs(x) > .1 or a > 0:
                f.box(x - .09, x + .09, 0, .12, 0, h, dk)
    for f in (s.N, s.S):
        for a, b in ((x0, -1.75), (1.75, x1)) if f is s.S else ((x0, x1),):
            f.box(a, b, 0, .07, 1.05, 1.18, timber((0.080, 0.050, 0.030), "x"))
    s.W.box(y0, y1, 0, .07, 1.05, 1.18, timber((0.080, 0.050, 0.030), "y")); s.E.box(y0, y1, 0, .07, 1.05, 1.18, timber((0.080, 0.050, 0.030), "y"))
    # wrota od środka
    pale = timber((0.150, 0.110, 0.070), "z")
    s.S.box(-1.6, 1.6, 0, .06, 0, 2.75, planks((0.125, 0.082, 0.050), .20, "z"))
    s.S.box(-1.75, 1.75, 0, .14, 2.75, 2.92, timber((0.080, 0.050, 0.030), "x"))
    for a, b in ((-1.75, -1.60), (1.60, 1.75), (-.07, .07)):
        s.S.box(a, b, 0, .12, 0, 2.8, pale if a == -.07 else dk)
    for a in (-1, 1):
        for z in (.30, 1.35, 2.45):
            s.S.box(a * .09, a * 1.58, .06, .10, z, z + .13, pale)
        s.S.beam(a * .14, .42, a * 1.52, 1.36, .12, pale, .09); s.S.beam(a * 1.52, 1.47, a * .14, 2.46, .12, pale, .09)
    for z in (.9, 1.75):
        lathe(s.S.p(.16, .11, z), [(.03, 0), (.03, .02)], IRON(), 10, (0, 1, 0))
    s.S.beam(-.42, 1.02, .42, 1.06, .07, IRON(), .15)
    # poddasze na zachodzie
    L, lx = 2.40, -2.05
    bx(x0, y0, L, lx, y1, L + .06, planks((0.105, 0.070, 0.042), .20, "x"))
    for y in (-3.3, -2.0, -.7, .6, 1.9, 3.25):
        beam((x0, y, L - .07), (lx + .05, y, L - .07), .12, timber((0.080, 0.050, 0.030), "x"))
    bx(lx - .02, y0, L - .16, lx + .10, y1, L + .02, bm)
    for y in (-1.35, 1.35):
        beam((lx + .02, y, 0), (lx + .02, y, h), .17, dk); block(lx - .11, y - .13, lx + .15, y + .13)
        for a in (-1, 1):
            beam((lx + .02, y, L - .62), (lx + .02, y + a * .55, L - .10), .09, dk)
    hay_heap(-3.4, -1.9, L + .05, 1.25, .75, 3); hay_heap(-3.3, 1.7, L + .05, 1.35, .85, 8)
    bale(-2.45, -.1, L + .06, 86, 1); bale(-2.55, -1.15, L + .06, 97, 2); bale(-2.5, -.6, L + .46, 80, 3)

    def hang(rr):  # siano zwisa z krawędzi
        return (lx + .11 + rr.uniform(0, .02), rr.uniform(y0, y1), L + rr.uniform(-.22, .10)), (1, 0, .25)
    scatter(hang, 900, 11, .30, .008)
    # drabina
    for a in (-.21, .21):
        beam((-1.42, .25 + a, 0), (lx + .13, .25 + a, 3.05), .055, timber(OAK, "z"), .075)
    for i in range(9):
        t = (i + .8) / 10
        rod((-1.42 + (lx + 1.55) * t, .04, 3.05 * t), (-1.42 + (lx + 1.55) * t, .46, 3.05 * t), .020, timber(OAK, "y"), 8)
    block(-2.0, .0, -1.30, .50)
    # warsztat pod poddaszem
    def bench():
        w, d, z = 2.0, .62, .86
        t, l = planks((0.165, 0.112, 0.066), .21, "x"), timber((0.105, 0.066, 0.038), "z")
        bx(-w / 2, -d, z - .06, w / 2, 0, z, t); bx(-w / 2 + .05, -d + .06, .22, w / 2 - .05, -.03, .25, t)
        for a in (-1, 1):
            for b in (-d + .07, -.07):
                beam((a * (w / 2 - .08), b, 0), (a * (w / 2 - .08), b, z - .06), .09, l)
        kit.sack(-.55, -.32, .25, 15, .8); kit.crate(.45, -.33, .25, .38, 6)
        metal_ = metal((0.13, 0.13, 0.14), .62, .4)
        bx(.62, -d - .06, z, .80, -.22, z + .10, metal_); bx(.60, -d - .10, z + .02, .82, -d - .06, z + .15, metal_); rod((.55, -d - .13, z + .06), (.87, -d - .13, z + .06), .010, metal_)
        oil_lamp(-.74, -.28, z, 0, .9)
        tin(-.50, -.14, z, .055, .12, (0.16, 0.10, 0.05)); tin(-.38, -.12, z, .045, .09, (0.10, 0.12, 0.11)); jar(.28, -.13, z, .055, .15, flat((0.20, 0.13, 0.04), .6))
        paper(.38, -.40, z + .004, 14); heap((-.15, -.13, z), .10, .035, salt(), 4)
        shelf(1.7, 1.52, .22, timber((0.105, 0.066, 0.038), "x"))
        for i, (x, r, q) in enumerate(((-.70, .06, .14), (-.52, .05, .11), (-.33, .065, .17), (.10, .05, .12), (.25, .06, .10), (.62, .055, .15))):
            (tin if i % 2 else jar)(x, -.11, 1.55, r, q, (0.12, 0.09, 0.05) if i % 2 else flat((0.22, 0.10, 0.04) if i < 3 else (0.30, 0.29, 0.26), .7))
    placed(x0, .15, 90, bench); block(x0, -.90, -3.80, 1.20)
    # narzędzia na zachodniej ścianie i w kącie
    ir, hf = metal((0.14, 0.14, 0.15), .60, .38), timber((0.20, 0.135, 0.080), "z")
    rod((-4.36, -1.75, .02), (-4.42, -1.72, 1.62), .017, hf)  # widły
    for k in (-.09, 0, .09):
        sweep([(-4.42, -1.72 + k * .5, 1.60), (-4.42, -1.72 + k, 1.70), (-4.41, -1.72 + k, 1.98)], .012, .012, ir, (1, 0, 0))
    rod((-4.32, -2.35, .02), (-4.42, -2.25, 1.75), .018, hf)  # kosa
    sweep([(-4.42, -2.25, 1.72), (-4.40, -2.45, 1.80), (-4.38, -2.72, 1.76), (-4.36, -2.98, 1.62)], .010, .075, ir, (0, 0, 1), cut=.1)
    kit.barrel(-4.05, 2.85, 0, .33, .95); block(x0, 2.45, -3.68, y1); kit.coil(-4.05, 2.85, .95, .26, 3)
    kit.crate(-3.05, 2.95, 0, .66, 8, (0.15, 0.10, 0.06)); block(-3.45, 2.55, -2.65, y1)
    hay_heap(-3.35, -2.75, 0, .75, .34, 21)
    # polana pod północną ścianą i pieniek
    rooms.logs(-1.05, 2.95, 8); rooms.logs(-.58, 2.96, 7); rooms.logs(-.10, 2.94, 5); block(-1.45, 2.55, .40, y1)
    chopping_block(.55, 1.55); block(.30, 1.30, .80, 1.80)
    before = set(bpy.data.objects)  # zwój liny na kołku nad polanami znika, gdy Marek go zabierze
    hemp = flat((0.46, 0.35, 0.20), .95, .8, .5)
    ru, rz = -.72, 1.52
    for k in range(7):
        r, o = .225 + .020 * ((k * 3) % 4 - 1.5), y1 - .07 - .026 * (k % 4) - .012 * (k // 4)
        sweep([(ru + r * .74 * math.sin(t) + .014 * ((k * 2) % 5 - 2), o, rz - .02 - .235 + r * 1.10 * math.cos(t)) for t in (2 * math.pi * i / 22 for i in range(22))], .038, .038, hemp, (0, 1, 0), True)
    for k in range(4):
        sweep([(ru - .075 + .04 * k, y1 - .115 + .085 * math.cos(t), rz - .500 + .062 * math.sin(t)) for t in (2 * math.pi * i / 12 for i in range(12))], .036, .036, hemp, (1, 0, 0), True)
    sweep([(ru + .06, y1 - .19, rz - .50), (ru + .10, y1 - .20, rz - .62), (ru + .08, y1 - .19, rz - .76)], .034, .034, hemp)
    for o in set(bpy.data.objects) - before:
        o["stan"] = 0
    rod((ru, y1, rz), (ru, y1 - .24, rz + .035), .020, timber(OAK, "y"), 8)
    rr = random.Random(12)
    for i in range(26):  # drzazgi
        a, d = rr.uniform(0, 6.28), rr.uniform(.34, .95)
        box((.55 + d * math.cos(a), 1.55 + d * math.sin(a), .002), (rr.uniform(.04, .11), rr.uniform(.015, .035), .012), flat((0.26, 0.175, 0.10), .9, .5, .4), rr.uniform(0, 180), rr.uniform(-6, 6))
    for x, y, a in ((1.05, 1.95, 30), (.02, 1.15, 115)):
        c, d = math.cos(math.radians(a)) * .19, math.sin(math.radians(a)) * .19
        rod((x - c, y - d, .062), (x + c, y + d, .062), .062, kit.bark(), 10); lathe((x + c, y + d, .062), [(.058, 0), (.0, .003)], flat((0.24, 0.155, 0.085), .9), 10, (c, d, 0))
    # przegroda i boks na wschodzie
    pt = planks((0.115, 0.076, 0.046), .22, "x")
    bx(2.35, -.95, 0, x1, -.87, 1.15, pt); bx(2.30, -.98, 1.13, x1, -.84, 1.21, timber((0.095, 0.058, 0.034), "x"))
    beam((2.30, -.91, 0), (2.30, -.91, 1.45), .15, dk); block(2.20, -1.02, x1, -.80)
    bale(3.85, -2.95, 0, 2, 5); bale(2.95, -2.98, 0, -6, 6); bale(3.55, -2.94, .40, 8, 7); block(2.42, -3.4, x1, -2.65)
    hay_heap(3.75, -1.75, 0, .72, .22, 31)
    # haki z mięsem, a dalej to, co zawisło obok niego
    beam((3.05, .1, 2.62), (3.05, y1, 2.62), .09, ir); beam((3.05, .2, 2.62), (3.05, .2, h), .05, ir); beam((3.05, 2.9, 2.62), (3.05, 2.9, h), .05, ir)
    carcass(3.05, .62, 2.40, .20, 1.0, 3); carcass(3.05, 1.45, 2.40, .15, .62, 9)
    for y in (1.05, 1.92):
        sweep([(3.05, y, 2.60), (3.05, y, 2.42), (3.09, y, 2.36), (3.05, y, 2.30), (3.00, y, 2.35)], .014, .014, ir, (0, 1, 0))
    cocoon(2.28, 2.70, 3.05, 1.85, 2); cocoon(3.75, 2.60, 3.05, 1.30, 6); block(2.02, 2.45, 2.56, 2.95); block(3.45, 2.35, x1, y1)
    web((x1, y1, 2.9), (x1 - 2.0, y1 - .02, 3.0), (x1 - .02, y1 - .1, .9), 8, 7, 1); web((x1, y1, 3.1), (x1 - .02, y1 - 2.3, 3.0), (x1 - .05, y1 - .1, 1.2), 8, 7, 2); web((x1, y1, 2.2), (2.42, 2.95, 2.4), (3.05, 1.1, 2.6), 7, 6, 3)
    web((-1.95, y1, 3.05), (-.25, y1 - .03, 3.05), (-1.90, y1 - .03, 1.75), 7, 6, 4); web((x0, y1, 2.35), (x0 + 1.2, y1 - .05, 2.3), (x0 + .03, y1 - .1, 1.2), 6, 5, 5); web((2.05, y0, 3.0), (3.6, y0 + .03, 3.05), (2.1, y0 + .05, 1.7), 7, 6, 6)
    smear((.3, -2.3), (2.2, .55), .30, 5); smear((2.2, .55), (3.5, 2.2), .30, 12); blood(3.55, 2.35, .42, 8); blood(.95, 1.1, .22, 4)
    # słoma na podłodze
    scatter(lambda r_: ((r_.uniform(x0, x1), r_.uniform(y0, y1), .002), (0, 0, 1)), 2300, 40, .20, .008)
    scatter(lambda r_: ((r_.gauss(-2.2, .7), r_.gauss(-.3, 1.4), .002), (0, 0, 1)), 1300, 41, .20, .008)
    # światło
    moon_window(s.N, -2.95, 1.35); moon_window(s.N, .95, 1.75, .8, .9, 26); moon_window(s.W, 2.0, 1.35, .7, .8, 9); moon_window(s.E, -2.05, 1.55, .8, .9, 22)
    hanging_lamp(-.35, .55, 2.32, h, 32); lamp((2.6, 1.9, 2.9), (0.42, 0.58, 1.0), 14, .5)
    return dict(offset=(180, -220, 0), map=(630, 312), ambient=(0.020, 0.020, 0.020), fire=False, solid=list(SOLID), start=(0, -2.6), cameras={
        "stod_wrota": dict(cam((1.75, 2.55, 2.75), (-.35, -2.35, .75), 62, (lx + .1, y0, x1, -.75)), fill=[((.6, -.9, 2.7), (1.0, .76, .50), 9)]),
        "stod_srodek": cam((-1.05, -3.05, 2.60), (1.15, 1.75, 1.05), 64, (lx + .1, -.75, x1, y1)), "stod_srodek_po": dict(cam((-1.05, -3.05, 2.60), (1.15, 1.75, 1.05), 64), stan=1),
        "stod_pajak": dict(pos=(-1.25, .55, 1.15), at=(.45, 3.36, 1.62), fov=56, zone=[], hold=[], fill=[((-.4, .9, 2.0), LAMP, 3.5), ((1.6, 1.6, 2.4), (.55, .70, 1.0), 4.5)]),
        "stod_warsztat": dict(cam((-2.45, -3.10, 2.12), (-3.45, .85, .72), 66, (x0, y0, lx + .1, y1)), fill=[((-2.7, -2.5, 2.2), (.9, .80, .66), 5)])})


ROOMS = {"chata": chata, "dom": dom, "pietro": pietro, "pokoj": pokoj, "gospodarz": gospodarz, "sklep": sklep, "burmistrz": burmistrz, "kosciol": kosciol, "stodola": stodola}
