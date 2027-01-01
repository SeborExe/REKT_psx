"""Przedmioty do ekwipunku: ikony 120x72 i arkusze obrotu do oglądania (24 klatki po 320x240, 6 w rzędzie).

    python items.py [revolver ammo knife pipe axe shotgun shells rifle slugs book bandage medicine antidote backpack satchel crowbar shop_key barn_key church_key clock_hand town_hall_key foreman_key mayor_key cutters gear axle clockwork medal rope hay_hook rope_hook guest_key] [--ikony]
"""
import math
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageFilter

import kit
from kit import bx, flat, lathe, metal, rod, sweep, text, timber

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "items"))


def revolver():
    m, d, w = metal((0.22, 0.23, 0.26), .9, .3), metal((0.05, 0.05, 0.06), .9, .4), timber((0.20, 0.09, 0.04), "x")
    rod((-.1, 0, .32), (1.25, 0, .32), .085, m, 14); bx(-.1, -.05, .36, 1.2, .05, .45, m); bx(1.1, -.02, .44, 1.2, .02, .53, d)
    bx(-.62, -.09, .02, .0, .09, .45, m)
    lathe((-.45, 0, .22), [(.17, 0), (.2, .03), (.2, .38), (.17, .41)], m, 12, (1, 0, 0))
    for i in range(6):
        a = i * math.pi / 3
        rod((-.4, .19 * math.cos(a), .22 + .19 * math.sin(a)), (-.1, .19 * math.cos(a), .22 + .19 * math.sin(a)), .035, d)
    kit.beam((-.55, 0, .3), (-.95, 0, -.55), .22, w, .17); kit.beam((-.6, 0, .42), (-.78, 0, .56), .07, d)
    for i in range(7):
        a, b = math.pi * i / 7 + math.pi, math.pi * (i + 1) / 7 + math.pi
        rod((-.28 + .2 * math.cos(a), 0, .0 + .2 * math.sin(a)), (-.28 + .2 * math.cos(b), 0, .2 * math.sin(b)), .025, m)


def ammo():
    c = flat((0.26, 0.05, 0.035), .7, .1, .3)
    bx(-.7, -.4, -.4, .55, .4, .35, c); bx(-.7, -.41, -.1, .55, -.4, .12, flat((0.6, 0.55, 0.42), .7, .1, .2))
    text(".38", (-.07, -.42, .01), .24, flat((0.03, 0.02, 0.02)), "S")
    for x, y, a in ((.85, -.5, 0), (1.05, -.2, 0), (.72, -.75, 1)):
        o = (0, 0, 1) if not a else (1, .3, 0)
        lathe((x, y, -.4 if not a else -.32), [(.09, 0), (.08, .03), (.08, .3), (.075, .31), (.06, .42), (.01, .48)], metal((0.6, 0.38, 0.12), .9, .25), 12, o)


def shells():
    """Pudełko naboi do strzelby, dwa leżą obok."""
    c = flat((0.10, 0.12, 0.05), .7, .1, .3)
    bx(-.75, -.4, -.4, .5, .4, .25, c); bx(-.75, -.41, -.12, .5, -.4, .08, flat((0.55, 0.47, 0.30), .7, .1, .2))
    text("12", (-.12, -.42, -.02), .2, flat((0.03, 0.02, 0.02)), "S")
    red, brass = flat((0.34, 0.03, 0.02), .55, .2, .3), metal((0.6, 0.38, 0.12), .9, .25)
    for x, y in ((-.5, -.2), (-.22, .1), (.06, -.18), (.3, .12)):
        lathe((x, y, .2), [(.12, 0), (.12, .2), (.09, .22), (.0, .2)], red, 14)
    for o, d in (((.72, -.55, -.28), (1, .35, 0)), ((.95, -.05, -.4), (0, 0, 1))):
        lathe(o, [(.13, 0), (.13, .02), (.115, .03), (.115, .16)], brass, 16, d)
        a = Vector(d).normalized() * .16
        lathe(tuple(Vector(o) + a), [(.112, 0), (.112, .40), (.08, .43), (.0, .40)], red, 16, d)


def shotgun():
    """Dwururka z kurkami, taka sama jak w rękach bohatera."""
    s = flat((0.022, 0.023, 0.028), .32, .3, .5)
    g, w = metal((0.12, 0.12, 0.13), .8, .35), timber((0.16, 0.045, 0.022), "x")
    for y in (-.062, .062):
        rod((-.28, y, .16), (1.42, y * .92, .16), .064, s, 18)
        rod((1.415, y * .92, .16), (1.424, y * .92, .16), .042, flat((0.002, 0.002, 0.002)), 12)
        sweep([(-.42, y * 1.75, .16), (-.50, y * 1.75, .27), (-.60, y * 1.75, .30)], .035, .05, g, (0, 1, 0))
        rod((-.36, y * 1.75, .10), (-.36, y * 1.75, .20), .05, g, 10)
    kit.beam((-.28, 0, .06), (.12, 0, .05), .19, w, .15); kit.beam((.10, 0, .055), (.55, 0, .085), .16, w, .11)
    kit.beam((-.62, 0, .10), (-.26, 0, .12), .20, g, .24)
    sweep([(-.58, 0, .12), (-.76, 0, .05), (-.92, 0, .0), (-1.14, 0, -.05), (-1.50, 0, -.13)], .15, .24, w, (0, 1, 0))
    bx(-1.53, -.075, -.27, -1.49, .075, .02, s)
    sweep([(-.30, 0, .0), (-.38, 0, -.13), (-.52, 0, -.15), (-.64, 0, -.03)], .03, .025, g, (0, 1, 0))
    for x in (-.40, -.50):
        rod((x, 0, .02), (x - .03, 0, -.10), .014, g)
    rod((1.36, 0, .235), (1.38, 0, .235), .014, metal((0.5, 0.36, 0.12), .9, .3))


def rifle():
    """Długa jednolufowa strzelba z kurkiem z boku i mosiężnymi okuciami, taka sama jak w rękach bohatera."""
    s, g = flat((0.026, 0.024, 0.026), .34, .3, .5), metal((0.15, 0.145, 0.14), .8, .35)
    w, b = timber((0.20, 0.075, 0.03), "x"), metal((0.52, 0.36, 0.12), .9, .3)
    rod((-.42, 0, .15), (1.60, 0, .15), .050, s, 18); rod((-.42, 0, .15), (.02, 0, .15), .062, s, 8)
    rod((1.596, 0, .15), (1.604, 0, .15), .030, flat((0.002, 0.002, 0.002)), 12)
    bx(1.52, -.012, .195, 1.56, .012, .235, b); bx(-.20, -.03, .20, -.14, .03, .235, s)
    kit.beam((-.50, 0, .08), (.72, 0, .085), .13, w, .10); rod((.60, 0, .055), (1.50, 0, .075), .016, w, 8)
    for x in (.35, .74, 1.14):
        rod((x, 0, .075), (x + .06, 0, .075), .036 if x > .7 else .060, b, 12)
    sweep([(-.46, 0, .10), (-.64, 0, .05), (-.80, 0, -.02), (-1.04, 0, -.09), (-1.48, 0, -.17)], .12, .22, w, (0, 1, 0))
    bx(-1.52, -.062, -.30, -1.47, .062, -.04, b); bx(-1.30, -.066, -.16, -1.08, -.055, -.07, b)
    bx(-.66, -.070, .04, -.28, -.050, .15, g)
    sweep([(-.44, -.085, .13), (-.52, -.085, .24), (-.46, -.085, .29), (-.40, -.085, .25)], .035, .035, g, (0, 1, 0)); rod((-.37, -.05, .16), (-.37, -.09, .20), .026, g, 8)
    sweep([(-.36, 0, .02), (-.42, 0, -.12), (-.56, 0, -.14), (-.70, 0, -.02)], .03, .022, b, (0, 1, 0)); rod((-.52, 0, .02), (-.55, 0, -.09), .013, g)


def slugs():
    """Pudełko ciężkich naboi myśliwskich, dwa leżą obok."""
    c = flat((0.035, 0.07, 0.10), .7, .1, .3)
    bx(-.75, -.4, -.4, .5, .4, .25, c); bx(-.75, -.41, -.14, .5, -.4, .10, flat((0.60, 0.52, 0.34), .7, .1, .2))
    text(".50", (-.12, -.42, -.02), .22, flat((0.03, 0.02, 0.02)), "S")
    brass, lead = metal((0.6, 0.38, 0.12), .9, .25), metal((0.16, 0.16, 0.17), .7, .5)
    for x, y in ((-.5, -.2), (-.22, .1), (.06, -.18), (.3, .12)):
        lathe((x, y, .2), [(.10, 0), (.10, .10), (0, .10)], brass, 14); lathe((x, y, .28), [(.085, 0), (.08, .09), (.03, .17), (0, .18)], lead, 14)
    for o, d in (((.72, -.55, -.29), (1, .35, 0)), ((.95, -.05, -.4), (0, 0, 1))):
        lathe(o, [(.125, 0), (.125, .025), (.10, .04), (.10, .46), (.085, .47)], brass, 16, d)
        a = Vector(d).normalized() * .45
        lathe(tuple(Vector(o) + a), [(.085, 0), (.085, .10), (.05, .20), (.0, .23)], lead, 16, d)


def axe():
    """Siekiera na jesionowym trzonku, taka sama jak w rękach bohatera."""
    w, d, e = timber((0.30, 0.17, 0.075), "x"), metal((0.10, 0.10, 0.11), .85, .45), metal((0.55, 0.56, 0.58), .9, .22)
    sweep([(-1.42, 0, -.12), (-1.25, 0, -.05), (-.70, 0, .0), (.10, 0, .02), (1.22, 0, .0)], .085, .13, w, (0, 1, 0))
    def head(out, t, m, n):
        k = len(out)
        kit.mesh([(x, y * u, z) for y in (-1, 1) for x, z, u in [(x, z, t[i]) for i, (x, z) in enumerate(out)]], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m, n)
    head([(.86, .20), (1.16, .20), (1.17, -.16), (1.24, -.44), (.78, -.50), (.86, -.16)], (.085, .085, .085, .030, .030, .085), d, "glowica")
    head([(1.24, -.44), (1.28, -.60), (1.02, -.68), (.72, -.67), (.78, -.50)], (.030, .003, .003, .003, .030), e, "ostrze")
    bx(1.20, -.02, -.03, 1.235, .02, .03, d)


def knife():
    b, w, d = metal((0.42, 0.43, 0.45), .9, .28), timber((0.17, 0.075, 0.035), "x"), metal((0.10, 0.10, 0.11), .9, .4)
    pts = [(-.18, -.09), (.95, -.085), (1.18, .02), (1.24, .10), (.90, .115), (-.18, .10)]
    n = len(pts)
    kit.mesh([(x, y * (.25 if z < 0 else 1), z) for y in (-.022, .022) for x, z in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], b, "klinga")
    kit.beam((-1.05, 0, -.01), (-.24, 0, .0), .13, w, .20); bx(-.25, -.08, -.12, -.17, .08, .13, d); bx(-1.10, -.07, -.12, -1.03, .07, .11, d)
    for x in (-.85, -.45):
        lathe((x, -.066, 0), [(.035, 0), (.03, .012), (0, .014)], metal((0.5, 0.36, 0.12), .9, .3), 10, (0, -1, 0))


def pipe():
    """Kawałek rury z gwintem i złączką, taki sam jak w rękach bohatera."""
    s, r = metal((0.20, 0.205, 0.215), .85, .42), flat((0.17, 0.07, 0.03), .9, .5, .5)
    rod((-1.42, 0, 0), (1.22, 0, 0), .085, s, 20); rod((-1.60, 0, 0), (-1.41, 0, 0), .076, r, 20)
    for i in range(6):
        rod((-1.59 + i * .032, 0, 0), (-1.577 + i * .032, 0, 0), .083, s, 20)
    rod((1.18, 0, 0), (1.50, 0, 0), .125, r, 20); rod((1.215, 0, 0), (1.465, 0, 0), .130, s, 20)
    rod((1.495, 0, 0), (1.505, 0, 0), .080, flat((0.002, 0.002, 0.002)), 16); rod((-1.605, 0, 0), (-1.595, 0, 0), .055, flat((0.002, 0.002, 0.002)), 16)
    for x, d in ((-.35, .10), (.42, .17), (.80, .07)):
        rod((x, 0, 0), (x + d, 0, 0), .0865, r, 20)


def book():
    c = flat((0.06, 0.035, 0.03), .6, .4, .4)
    bx(-.55, -.12, -.72, .55, .12, .72, c); bx(-.5, -.09, -.76, .58, .09, .69, flat((0.5, 0.45, 0.33), .9, .1, .2)); bx(-.55, -.13, -.72, -.42, .13, .72, flat((0.12, 0.03, 0.02)))
    text("DZIENNIK", (.06, -.13, .28), .17, metal((0.5, 0.36, 0.12), .9, .3), "S"); bx(-.25, -.13, .1, .38, -.12, .12, metal((0.5, 0.36, 0.12), .9, .3))


def pen():
    """Gęsie pióro, takie samo jak na stoliku w bezpiecznym pokoju."""
    kit.quill((-1.02, 0, -.62), (.86, 0, .52), (0, -1, 0), 2.35)


def bandage():
    w, r = flat((0.62, 0.58, 0.50), .95, .5, .3), flat((0.35, 0.02, 0.02), .9, .3, .2)
    lathe((-.15, .28, 0), [(.1, -.34), (.46, -.34), (.46, .34), (.1, .34)], w, 24, (0, 0, 1))
    bx(-.15, -.2, -.34, .95, -.16, .34, w)
    bx(.35, -.22, -.17, .5, -.2, .17, r); bx(.255, -.22, -.075, .595, -.2, .075, r)


def bottle(corked=True):
    """Butelka whisky, taka sama jak w ręce bohatera: ciemne szkło, korek i pożółkła etykieta."""
    g, w, p = flat((0.085, 0.030, 0.006), .10, .05, .5), flat((0.26, 0.16, 0.08), .9, .5, .5), flat((0.44, 0.37, 0.24), .95, .3, .35)
    lathe((0, 0, -1.0), [(.0, 0), (.36, 0), (.41, .04), (.42, .12), (.42, 1.20), (.40, 1.32), (.30, 1.46), (.18, 1.56), (.155, 1.66), (.15, 2.02), (.18, 2.03), (.18, 2.12), (.14, 2.13)], g, 28)
    if corked:
        lathe((0, 0, 1.12), [(.13, 0), (.14, .13), (.12, .16), (0, .16)], w, 18)
    front = [(.427 * math.sin(a / 5.6), -.427 * math.cos(a / 5.6)) for a in range(-7, 8)]
    n = len(front)
    kit.mesh([(x, y, z) for z in (-.72, .10) for x, y in front], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], p, "etykieta", True)
    ink = flat((0.10, 0.025, 0.015), .9, .2, .3)
    marks = [text("WHISKY", (0, 0, -.24), .19, ink, "S"), text("1979", (0, 0, -.47), .13, ink, "S")] + [bx(-.26, -.004, z, .26, 0, z + .022, ink) for z in (-.02, -.60)]
    for ob in marks:  # druk przylega do szkła, więc trzeba go owinąć dookoła butelki
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
        ob.modifiers.new("gęściej", "SUBSURF").subdivision_type = "SIMPLE"
        ob.modifiers[0].levels = ob.modifiers[0].render_levels = 3
        bpy.ops.object.convert(target="MESH")
        turn = ob.matrix_world.copy()
        ob.matrix_world.identity()
        for v in ob.data.vertices:
            q = turn @ v.co
            v.co = (.4285 * math.sin(q.x / .4285), -.4285 * math.cos(q.x / .4285), q.z)


def medicine():
    """Lekarstwo z apteki, takie samo jak w ręce bohatera: płaska granatowa butelka, korek i etykieta z krzyżem."""
    g, w, p = flat((0.012, 0.045, 0.22), .08, .05, .5), flat((0.30, 0.19, 0.10), .9, .5, .5), flat((0.60, 0.57, 0.47), .95, .3, .3)
    r, ink = flat((0.38, 0.018, 0.015), .9, .2, .3), flat((0.07, 0.05, 0.045), .9, .2, .3)
    ob = lathe((0, 0, -1.0), [(0, 0), (.50, 0), (.57, .05), (.585, .14), (.585, 1.16), (.54, 1.30), (.40, 1.42), (.22, 1.49), (.18, 1.56), (.175, 1.84), (.235, 1.85), (.235, 1.97), (.17, 1.98)], g, 36)
    for v in ob.data.vertices:  # spłaszczona, ale szyjka zostaje okrągła
        q = math.hypot(v.co.x, v.co.y)
        if q > .3:
            v.co.y *= .66
    lathe((0, 0, .97), [(.15, 0), (.165, .16), (.14, .20), (0, .20)], w, 18)
    at = lambda a, z, k=1.0: (.59 * k * math.sin(a), -.392 * k * math.cos(a), z)
    span = [math.radians(a) for a in range(-66, 67, 6)]
    n = len(span)
    strip = lambda z0, z1, m, k: kit.mesh([at(a, z, k) for z in (z0, z1) for a in span], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], m, "etykieta", True)
    strip(-.80, .08, p, 1.006); strip(-.80, -.74, r, 1.012); strip(.02, .08, r, 1.012)
    a, b = .075, .21
    cross = [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)]
    marks = [kit.mesh([(x, -.404, z - .24) for x, z in cross], [tuple(range(12))], r, "krzyz"), text("LEKARSTWO", (0, -.408, -.60), .115, ink, "S")]
    for ob in marks:
        ob.visible_shadow = False


def antidote():
    """Antidotum, takie samo jak w ręce bohatera: wąska fiolka z zielonym płynem i pająkiem na etykiecie."""
    g, air, w = flat((0.050, 0.20, 0.022), .06, .05, .5), flat((0.16, 0.20, 0.12), .05, .05, .4), flat((0.30, 0.19, 0.10), .9, .5, .5)
    p, ink = flat((0.50, 0.38, 0.09), .95, .3, .3), flat((0.03, 0.022, 0.018), .9, .2, .3)
    lathe((0, 0, -1.0), [(0, 0), (.20, 0), (.29, .04), (.30, .12), (.30, 1.22)], g, 28)
    lathe((0, 0, -1.0), [(.30, 1.22), (.30, 1.46), (.27, 1.56), (.19, 1.66), (.18, 1.82), (.235, 1.83), (.235, 1.93), (.17, 1.94)], air, 28)
    lathe((0, 0, .93), [(.16, 0), (.18, .18), (.15, .22), (0, .22)], w, 18)
    span = [math.radians(a) for a in range(-78, 79, 6)]
    n = len(span)
    kit.mesh([(.306 * math.sin(a), -.306 * math.cos(a), z) for z in (-.74, .02) for a in span], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], p, "etykieta", True)
    at = lambda x, z: (.311 * math.sin(x / .311), -.311 * math.cos(x / .311), z - .36)
    marks = [kit.mesh([at(.055 * math.cos(math.tau * i / 12), .075 * math.sin(math.tau * i / 12) - .03) for i in range(12)], [tuple(range(12))], ink, "odwlok"),
             kit.mesh([at(.036 * math.cos(math.tau * i / 10), .04 + .038 * math.sin(math.tau * i / 10) + .02) for i in range(10)], [tuple(range(10))], ink, "glowa")]
    for s in (-1, 1):
        for up, out, end in ((.20, .13, .27), (.09, .16, .12), (-.07, .16, -.16), (-.15, .12, -.28)):  # osiem nóg
            marks.append(sweep([at(s * .03, .02), at(s * out, up), at(s * (out + .05), end)], .018, .004, ink, (0, 1, 0)))
    for ob in marks:
        ob.visible_shadow = False


def satchel():
    """Płócienna torba gospodyni na długim pasku."""
    cloth_, dark = flat((0.20, 0.165, 0.105), .95, .6, .5), flat((0.075, 0.040, 0.020), .7, .5, .4)
    def soft(x0, y0, z0, x1, y1, z1, m, r, bulge=.06):
        ob = bx(x0, y0, z0, x1, y1, z1, m)
        ob.modifiers.new("gęściej", "SUBSURF").subdivision_type = "SIMPLE"
        ob.modifiers[-1].levels = ob.modifiers[-1].render_levels = 4
        ob.modifiers.new("miękko", "CAST").factor = bulge
        b = ob.modifiers.new("brzeg", "SMOOTH")
        b.factor, b.iterations = .5, r
        for f in ob.data.polygons:
            f.use_smooth = True
    soft(-.80, -.20, -.95, .80, .20, .20, cloth_, 9, .10); soft(-.83, -.27, -.45, .83, -.10, .24, dark, 6, .04)
    bx(-.07, -.30, -.62, .07, -.24, -.38, metal((0.42, 0.30, 0.12), .9, .35))
    sweep([(-.78, 0, .05), (-.74, .04, .45), (-.45, .06, .88), (0, .06, 1.02), (.45, .06, .88), (.74, .04, .45), (.78, 0, .05)], .12, .035, dark, (0, 1, 0))


def backpack():
    """Plecak ze skórzaną klapą i zrolowanym kocem, taki sam jak na plecach bohatera."""
    cloth_, seam = flat((0.115, 0.108, 0.060), .95, .5, .5), flat((0.060, 0.056, 0.032), .95, .5, .5)
    hide, dark = flat((0.095, 0.040, 0.016), .62, .5, .4), flat((0.040, 0.018, 0.009), .6, .4, .4)
    brass, wool = metal((0.42, 0.30, 0.12), .9, .35), flat((0.17, 0.026, 0.020), 1.0, .7, .4)

    def soft(x0, y0, z0, x1, y1, z1, m, r, bulge=.06):
        ob = bx(x0, y0, z0, x1, y1, z1, m)
        ob.modifiers.new("gęściej", "SUBSURF").subdivision_type = "SIMPLE"
        ob.modifiers[-1].levels = ob.modifiers[-1].render_levels = 4
        c = ob.modifiers.new("miękko", "CAST")
        c.factor = bulge
        b = ob.modifiers.new("brzeg", "SMOOTH")
        b.factor, b.iterations = .5, r
        for f in ob.data.polygons:
            f.use_smooth = True
        return ob
    soft(-.74, -.36, -1.02, .74, .36, .56, cloth_, 14, .12)
    soft(-.44, -.56, -.94, .44, -.26, -.26, cloth_, 6); soft(-.46, -.58, -.38, .46, -.28, -.18, hide, 4)
    soft(-.72, -.45, .06, .72, .42, .64, hide, 9, .08)
    for x in (-.40, .40):
        bx(x - .055, -.475, -.12, x + .055, -.42, .50, dark); bx(x - .055, -.61, -.52, x + .055, -.56, -.20, dark)
        bx(x - .09, -.63, -.33, x + .09, -.59, -.17, brass); bx(x - .05, -.64, -.29, x + .05, -.60, -.21, dark)
    for s in (-1, 1):
        sweep([(s * .60, .30, .46), (s * .78, .42, .10), (s * .82, .42, -.40), (s * .66, .30, -.86)], .13, .035, hide, (0, 1, 0))
        rod((s * .70, -.34, -.70), (s * .70, -.34, .10), .012, seam)
    sweep([(-.14, .10, .62), (-.10, .10, 1.00), (.10, .10, 1.00), (.14, .10, .62)], .06, .03, hide, (0, 1, 0))
    lathe((-.88, .0, .80), [(0, 0), (.16, .0), (.23, .03), (.24, .10), (.24, 1.66), (.23, 1.73), (.16, 1.76), (0, 1.76)], wool, 24, (1, 0, 0))
    for x in (-.40, .40):
        lathe((x - .05, .0, .80), [(.245, 0), (.255, .01), (.255, .09), (.245, .10)], dark, 24, (1, 0, 0))


def molotov():
    """Ta sama butelka, ale zamiast korka ma wciśnięty w szyjkę bandaż, na końcu osmalony."""
    bottle(False)
    wet, dry, burnt = flat((0.20, 0.13, 0.06), .55, .5, .5), flat((0.50, 0.46, 0.37), .95, .6, .35), flat((0.03, 0.025, 0.02), .95, .6, .5)
    lathe((0, 0, .98), [(.14, 0), (.215, .03), (.225, .09), (.20, .15), (.155, .18), (.145, .24)], wet, 18)
    path = [(0, 0, 1.12), (.03, -.02, 1.32), (.12, -.05, 1.46), (.26, -.08, 1.48), (.37, -.10, 1.38), (.43, -.11, 1.22), (.46, -.12, 1.04), (.52, -.13, .92)]
    sweep(path[:3], .25, .08, wet, (0, 1, 0)); sweep(path[2:7], .24, .05, dry, (0, 1, 0)); sweep(path[6:], .19, .045, burnt, (0, 1, 0))
    sweep([(-.02, .05, 1.14), (-.12, .06, 1.34), (-.24, .07, 1.36), (-.31, .08, 1.22)], .15, .04, dry, (0, 1, 0))


def crowbar():
    m = flat((0.21, 0.026, 0.018), .42, .3, .6)
    sweep([(-1.15, 0, -.42), (-1.0, 0, -.36), (-.8, 0, -.30), (.62, 0, .20), (.82, 0, .30), (.92, 0, .46), (.86, 0, .62), (.70, 0, .66)], .13, .12, m, (0, 1, 0))
    for a in (-.045, .045):
        bx(.56, a - .03, .60, .72, a + .03, .69, m)
    bx(-1.28, -.075, -.47, -1.12, .075, -.41, m)


def old_key(c, bow, teeth, tag=None):
    """Klucz z piórem o podanych zębach: [(gdzie, jak długi)]."""
    m = metal(c, .74, .32)
    bow(m)
    rod((-.38, 0, 0), (.95, 0, 0), .062, m, 14); lathe((-.36, 0, 0), [(.09, 0), (.11, .03), (.11, .07), (.08, .10)], m, 14, (1, 0, 0))
    for x, h in teeth:
        bx(x, -.035, -h, x + .13, .035, 0, m)
    if tag:
        rod((-.80, 0, -.22), (-.78, -.06, -.48), .010, flat((0.3, 0.26, 0.18)))
        kit.box((-.76, -.08, -.98), (.40, .025, .52), flat((0.38, 0.32, 0.21), .9, .2, .3), 0, 0, 4)
        text(tag, (-.76, -.10, -.72), .125, flat((0.05, 0.03, 0.03)), "S")


def ring_bow(m):
    sweep([(-.68 + .30 * math.cos(2 * math.pi * i / 24), 0, .24 * math.sin(2 * math.pi * i / 24)) for i in range(24)], .085, .085, m, (0, 1, 0), True)


def cross_bow(m):
    ring = lambda x, z, r: sweep([(x + r * math.cos(2 * math.pi * i / 18), 0, z + r * math.sin(2 * math.pi * i / 18)) for i in range(18)], .07, .07, m, (0, 1, 0), True)
    ring(-.95, 0, .16); ring(-.66, .27, .16); ring(-.66, -.27, .16)
    bx(-.86, -.04, -.05, -.36, .04, .05, m); bx(-.70, -.04, -.20, -.61, .04, .20, m)


def shop_key():
    old_key((0.20, 0.19, 0.18), ring_bow, ((.62, .24), (.82, .32)), "SKLEP")


def church_key():
    old_key((0.46, 0.31, 0.09), cross_bow, ((.48, .30), (.66, .20), (.82, .36)))


def medal():
    """Medalion spod kościoła, taki sam jak na tle: krążek z brązu i krzyż głową w dół."""
    br, dk = metal((0.50, 0.33, 0.12), .66, .30), metal((0.05, 0.033, 0.018), .7, .5)
    for s in (1, -1):
        d = (0, -s, 0)
        lathe((0, 0, 0), [(1.0, 0), (1.04, .05), (1.04, .09), (.97, .13), (.86, .11), (.84, .07), (.0, .07)], br, 64, d)
        for i in range(28):
            a = 2 * math.pi * i / 28
            lathe((.73 * math.cos(a), -s * .07, .73 * math.sin(a)), [(.045, 0), (.035, .035), (.0, .045)], dk, 8, d)
    bx(-.085, -.13, -.58, .085, -.05, .58, br); bx(-.34, -.128, -.34, .34, -.05, -.17, br)
    for x, z, r in ((0, .34, .20), (-.22, -.10, .20), (.22, -.10, .20)):  # na odwrocie trzy koła
        pts = [(x + r * math.cos(2 * math.pi * i / 28), .085, z - .10 + r * math.sin(2 * math.pi * i / 28)) for i in range(28)]
        sweep(pts, .045, .05, br, (0, 1, 0), True)


def clock_hand():
    m = metal((0.16, 0.19, 0.28), .9, .3)
    pts = [(-1.0, .0), (-.90, .05), (-.55, .045), (-.35, .14), (-.18, .16), (-.05, .05), (.90, .022), (1.18, 0), (.90, -.022), (-.05, -.05), (-.18, -.16), (-.35, -.14), (-.55, -.045), (-.90, -.05)]
    n = len(pts)
    kit.mesh([(x, y, z) for y in (-.03, .03) for x, z in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m, "wskazowka")
    lathe((-.72, -.05, 0), [(.13, 0), (.15, .03), (.15, .07), (.13, .10)], metal((0.42, 0.29, 0.09), .72, .3), 20, (0, 1, 0)); lathe((-.72, -.056, 0), [(.05, 0), (.05, .01)], flat((0.01, 0.01, 0.01)), 12, (0, 1, 0))


def barn_key():
    old_key((0.24, 0.13, 0.08), plain_bow, ((.56, .34), (.74, .22), (.84, .34)))
    y = flat((0.40, 0.29, 0.11), .95, .6, .5)
    rr = random.Random(3)
    for i in range(11):  # źdźbła słomy wplątane w kółko
        a, l, x = rr.uniform(-2.5, -.7), rr.uniform(.16, .40), rr.uniform(-.98, -.66)
        p = Vector((x, -.02 - .012 * i, -.27 + rr.uniform(-.04, .06)))
        q = p + Vector((math.cos(a), 0, math.sin(a))) * l
        rod(p - Vector((math.cos(a), 0, math.sin(a))) * .10, q, .013, y, 5); rod(q, q + Vector((math.cos(a + .5), -.1, math.sin(a + .5))) * l * .45, .011, y, 5)


def plain_bow(m):
    """Kuty uchwyt w kształcie podkowy."""
    pts = [(-.40, 0, 0), (-.62, 0, .30), (-.92, 0, .30), (-1.06, 0, 0), (-.92, 0, -.30), (-.62, 0, -.30)]
    sweep(pts, .11, .10, m, (0, 1, 0), True)


def town_hall_key():
    """Klucz do ratusza: uchwyt jak dwa skrzyżowane kilofy w kole."""
    def bow(m):
        ring_bow(m)
        for s in (-1, 1):
            rod((-.68 - .20, 0, -.20 * s), (-.68 + .20, 0, .20 * s), .035, m, 8)
    old_key((0.42, 0.29, 0.10), bow, ((.50, .22), (.66, .34), (.82, .26)), "RATUSZ")


def foreman_key():
    old_key((0.20, 0.15, 0.10), plain_bow, ((.60, .20), (.76, .36)), "16")


def mayor_key():
    """Mały mosiężny klucz od kraty na schodach."""
    def bow(m):
        sweep([(-.66 + .30 * math.cos(2 * math.pi * i / 28) * (1 + .25 * math.cos(6 * math.pi * i / 28)), 0, .30 * math.sin(2 * math.pi * i / 28) * (1 + .25 * math.cos(6 * math.pi * i / 28))) for i in range(28)], .065, .065, m, (0, 1, 0), True)
    old_key((0.56, 0.38, 0.12), bow, ((.66, .22), (.82, .16)))


def cutters():
    """Nożyce do łańcuchów, szczękami w prawo."""
    red, ir, dk = flat((0.30, 0.035, 0.025), .5, .3, .4), metal((0.15, 0.15, 0.16), .8, .35), flat((0.03, 0.03, 0.03), .8)
    for s in (-1, 1):
        sweep([(-1.42, 0, .30 * s), (-.70, 0, .23 * s), (-.10, 0, .10 * s), (.20, 0, .07 * s)], .09, .09, red, (0, 1, 0)); rod((-1.50, 0, .31 * s), (-1.02, 0, .262 * s), .075, dk, 12)
        out = [(.14, .02), (.30, .19), (.62, .22), (.94, .10), (1.10, .015), (.66, .035)]
        n = len(out)
        kit.mesh([(x, y, z * s) for y in (-.05, .05) for x, z in out], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], ir, "szczeka")
        lathe((.32, -.07, .11 * s), [(.045, 0), (.045, .02), (.0, .03)], metal((0.45, 0.33, 0.12), .8, .3), 12, (0, -1, 0))
    bx(.12, -.075, -.16, .42, .075, .16, ir); lathe((.24, -.08, 0), [(.06, 0), (.05, .025), (.0, .03)], metal((0.45, 0.33, 0.12), .8, .3), 14, (0, -1, 0))


def gear():
    """Koło z zegara wieżowego. W piaście jest pusty otwór."""
    br = metal((0.50, 0.34, 0.11), .72, .30)
    kit.cog((0, 0, 0), 1.0, 28, .17, br, (0, -1, 0), 6, 4)
    lathe((0, -.155, 0), [(.12, 0), (.12, .006), (.0, .006)], flat((0.01, 0.01, 0.01)), 20, (0, -1, 0))


def axle():
    """Oś z czopami i małym kołem na jednym końcu."""
    st, br = metal((0.24, 0.235, 0.23), .85, .28), metal((0.50, 0.34, 0.11), .72, .30)
    rod((-1.15, 0, 0), (1.15, 0, 0), .075, st, 18)
    for a, b, r in ((-1.30, -1.15, .045), (1.15, 1.30, .045), (-.32, -.10, .13), (.30, .38, .16)):
        rod((a, 0, 0), (b, 0, 0), r, st, 18)
    kit.cog((.72, 0, 0), .30, 12, .22, br, (1, 0, 0), 0); bx(-.30, -.03, .10, -.12, .03, .16, br)


def clockwork():
    """Koło osadzone na osi: brakująca część zegara."""
    br, st = metal((0.50, 0.34, 0.11), .72, .30), metal((0.24, 0.235, 0.23), .85, .28)
    kit.cog((-.05, 0, 0), .92, 28, .15, br, (.55, -.83, 0), 6, 4)
    d = Vector((.55, -.83, 0))
    for a, b, r in ((-1.0, 1.0, .07), (-1.12, 1.12, .04), (-.24, -.08, .13)):
        rod(Vector((-.05, 0, 0)) + d * a, Vector((-.05, 0, 0)) + d * b, r, st, 16)
    kit.cog(Vector((-.05, 0, 0)) + d * .62, .26, 12, .18, br, tuple(d), 0)


HEMP = lambda: flat((0.36, 0.27, 0.155), .95, .9, .5)


def strands(pts, r, m, twist=26.0, n=3):
    """Lina skręcona z trzech pasm wzdłuż pts."""
    pts = [Vector(p) for p in pts]
    long = [0.0]
    for a, b in zip(pts, pts[1:]):
        long.append(long[-1] + (b - a).length)
    for k in range(n):
        line = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            a = twist * long[i] + 2 * math.pi * k / n
            line.append(p + (side * math.cos(a) + t.cross(side) * math.sin(a)) * r * .62)
        sweep(line, r * 1.05, r * 1.05, m, (0, 1, 0), cut=.45)


def loops(turns, rx, rz, r, c=(0, 0, 0), start=0.0, seed=1):
    """Zwoje kłębka: pts kolejnych pętli, każda trochę inna."""
    rr = random.Random(seed)
    out = []
    for t in range(turns):
        k, dy, dz = rr.uniform(.90, 1.08), rr.uniform(-.13, .13), rr.uniform(-.05, .05)
        out += [(c[0] + rx * k * math.cos(a), c[1] + dy + .05 * math.sin(2 * a + t), c[2] + dz + rz * k * math.sin(a)) for a in (start + 2 * math.pi * i / 30 for i in range(30))]
    return out


def rope():
    """Kłębek liny z chaty rybackiej, przewiązany w połowie."""
    m = HEMP()
    strands(loops(6, .62, .74, .05), .062, m)
    for k in range(4):
        x = -.62 + .02 * k
        kit.sweep([(x + .19 * math.cos(a), .26 * math.sin(a), -.09 + .075 * k) for a in (2 * math.pi * i / 16 for i in range(16))], .06, .06, m, (0, 0, 1), True, .4)
    strands([(.55, -.16, -.35), (.80, -.20, -.55), (1.02, -.18, -.62), (1.18, -.14, -.52)], .062, m)


def hay_hook():
    """Hak do bel siana z małej stodoły."""
    kit.hook_iron((-.72, 0, .34), 1.0)


def rope_hook():
    """Lina przywiązana do haka."""
    m = HEMP()
    strands(loops(5, .50, .58, .05, (-.52, .12, -.18), 0, 4), .056, m)
    kit.hook_iron((.10, -.10, .42), .82)
    for k in range(5):
        kit.sweep([(.20 + .055 * k, -.10 + .085 * math.cos(a), .42 + .085 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], .052, .052, m, (1, 0, 0), True, .4)
    strands([(-.10, .02, .22), (.02, -.06, .34), (.12, -.10, .36), (.20, -.10, .34)], .056, m)


def guest_key():
    """Klucz do drugiej sypialni w domu księdza, z krzyżykiem na sznurku."""
    old_key((0.26, 0.21, 0.14), ring_bow, ((.64, .30), (.82, .18)))
    w = timber((0.085, 0.045, 0.022), "z")
    rod((-.86, 0, -.18), (-.84, -.05, -.42), .012, flat((0.3, 0.26, 0.18)))
    bx(-.88, -.09, -.98, -.79, -.03, -.42, w); bx(-1.02, -.09, -.66, -.65, -.03, -.57, w)


def crank():
    """Korba do zaworu w basenie: czworokątne gniazdo, ramię i drewniany uchwyt."""
    st = metal((0.27, 0.19, 0.115), .78, .36)
    lathe((-.86, 0, -.30), [(.17, 0), (.20, .05), (.20, .42), (.17, .47)], st, 20); bx(-.95, -.09, .15, -.77, .09, .19, flat((0.012, 0.010, 0.009), .9))
    kit.beam((-.86, 0, -.06), (.72, 0, -.06), .20, st, .11); lathe((.72, 0, -.16), [(.13, 0), (.15, .03), (.15, .17), (.13, .20)], st, 18)
    rod((.72, 0, .0), (.72, 0, .16), .06, st, 12); lathe((.72, 0, .12), [(.09, 0), (.125, .10), (.11, .32), (.13, .50), (.10, .62), (.03, .65)], timber((0.26, 0.145, 0.07), "z"), 18)


def maid_key():
    """Klucz do pokoju służby: mały, z haftowaną tasiemką."""
    old_key((0.33, 0.29, 0.22), ring_bow, ((.70, .22), (.84, .28)))
    red, white = flat((0.30, 0.040, 0.030), .9), flat((0.50, 0.46, 0.36), .9)
    sweep([(-.90, 0, -.10), (-.98, -.05, -.34), (-.92, -.07, -.62), (-1.00, -.05, -.92)], .20, .02, red, (0, 1, 0)); sweep([(-.90, .02, -.10), (-.80, -.03, -.36), (-.78, -.05, -.60), (-.70, -.03, -.84)], .20, .02, red, (0, 1, 0))
    for k in range(4):
        bx(-1.00 + .01 * k, -.105, -.40 - .13 * k, -.90 + .01 * k, -.085, -.36 - .13 * k, white)


def case_key():
    """Kluczyk do gabloty: mały, mosiężny, na niebieskiej wstążce do włosów."""
    def bow(m):
        for s in (-1, 1):
            sweep([(-.72 + .17 * math.cos(2 * math.pi * i / 20), 0, s * .20 + .19 * math.sin(2 * math.pi * i / 20)) for i in range(20)], .060, .060, m, (0, 1, 0), True)
        lathe((-.48, 0, 0), [(.0, 0), (.10, .01), (.10, .07), (.06, .10)], m, 16, (1, 0, 0))
    old_key((0.46, 0.33, 0.12), bow, ((.66, .20), (.80, .30)))
    blue = flat((0.085, 0.13, 0.24), .8)
    sweep([(-.72, 0, .22), (-.92, -.05, .02), (-1.02, -.08, -.26), (-.94, -.07, -.52), (-1.04, -.06, -.86)], .17, .02, blue, (0, 1, 0)); sweep([(-.72, .02, .22), (-.80, -.04, -.08), (-.74, -.08, -.40), (-.82, -.05, -.74)], .17, .02, blue, (0, 1, 0))


def cellar_key():
    """Klucz do piwnicy: prosty, żelazny, z solą w zębach."""
    old_key((0.20, 0.195, 0.19), ring_bow, ((.62, .34), (.80, .24)))
    salt = flat((0.62, 0.60, 0.56), .95)
    for x, z in ((.60, -.10), (.66, -.34), (.78, -.06), (.85, -.24), (.93, -.10), (.72, -.02)):
        kit.box((x, -.045, z), (.05, .03, .045), salt, 20 * x * 9, 4)


def villa_key():
    """Klucz do willi: długi, z czarnego żelaza, uchwyt z literą i zielonym nalotem od wody."""
    def bow(m):
        for r in (.33, .20):
            sweep([(-.70 + r * math.cos(2 * math.pi * i / 28), 0, r * math.sin(2 * math.pi * i / 28)) for i in range(28)], .060, .060, m, (0, 1, 0), True)
        for a in (0, 90, 180, 270):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            rod((-.70 + .20 * c, 0, .20 * s), (-.70 + .33 * c, 0, .33 * s), .034, m, 8)
        rod((-.70, 0, -.17), (-.70, 0, .17), .036, m, 8); rod((-.80, 0, .10), (-.60, 0, .10), .030, m, 8)
    old_key((0.105, 0.125, 0.115), bow, ((.42, .34), (.58, .20), (.74, .34)))


def study_key():
    """Klucz do gabinetu ojca: mosiężny, z uchwytem jak jelenie poroże, owinięty czarną nicią ze szwalni."""
    def bow(m):
        for s in (-1, 1):
            sweep([(-.42, 0, .0), (-.62, 0, s * .20), (-.84, 0, s * .34), (-1.06, 0, s * .36)], .075, .060, m, (0, 1, 0))
            for a, b in (((-.62, 0, s * .20), (-.70, 0, s * .44)), ((-.84, 0, s * .34), (-.86, 0, s * .56)), ((-.74, 0, s * .28), (-.94, 0, s * .14))):
                rod(a, b, .030, m, 8)
        lathe((-.46, 0, 0), [(.0, -.06), (.11, -.02), (.12, .04), (.07, .10)], m, 16, (1, 0, 0))
    old_key((0.36, 0.235, 0.085), bow, ((.52, .30), (.68, .18), (.84, .30)))
    th = flat((0.018, 0.016, 0.018), .9)
    for k in range(7):
        x = -.18 + .034 * k
        sweep([(x + .01 * math.sin(a), .088 * math.cos(a), .088 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], .03, .03, th, (1, 0, 0), True)
    sweep([(-.08, -.09, -.02), (-.02, -.16, -.30), (-.10, -.18, -.56), (.02, -.16, -.80)], .022, .022, th, (0, 1, 0))


def hatch_pole():
    """Drążek do klapy na strych: długi kij z mosiężnym hakiem na końcu."""
    w, ir = timber((0.15, 0.085, 0.042), "x"), metal((0.30, 0.20, 0.08), .8, .35)
    lathe((-1.45, 0, 0), [(.0, 0), (.050, .01), (.062, .05), (.055, 2.30), (.050, 2.32)], w, 14, (1, 0, 0))
    lathe((.80, 0, 0), [(.066, 0), (.066, .22), (.040, .28), (.034, .42)], ir, 16, (1, 0, 0))
    sweep([(1.18, 0, 0), (1.34, 0, .02), (1.44, 0, .12), (1.42, 0, .26), (1.30, 0, .32), (1.20, 0, .26)], .052, .052, ir, (0, 1, 0))
    for x in (.86, .96):
        rod((x, -.07, 0), (x, .07, 0), .014, flat((0.05, 0.04, 0.03)), 8)
    for x in (-1.30, -1.24, -1.18):
        lathe((x, 0, 0), [(.064, 0), (.064, .02)], flat((0.03, 0.025, 0.02)), 14, (1, 0, 0))


def father_doll():
    """Lalka ojca: drewniana, w czarnym surduciku, z prawdziwym skórzanym paskiem. Nie ma twarzy."""
    sk, bk, tr = timber((0.27, 0.19, 0.115), "z"), flat((0.020, 0.019, 0.023), .9), flat((0.060, 0.055, 0.055), .9)
    le, br, wh = flat((0.13, 0.055, 0.022), .5), metal((0.5, 0.33, 0.10), .9, .25), flat((0.42, 0.39, 0.32), .9)
    lathe((0, 0, .58), [(.0, 0), (.13, .02), (.185, .12), (.195, .22), (.17, .34), (.10, .42), (0, .44)], sk, 22); rod((0, 0, .46), (0, 0, .62), .07, sk, 12)
    lathe((0, 0, .80), [(.200, 0), (.208, .08), (.17, .19), (.09, .25), (0, .26)], flat((0.030, 0.022, 0.016), .7), 20); bx(-.20, -.215, .84, .20, -.10, .89, flat((0.030, 0.022, 0.016), .7))
    lathe((0, 0, -.30), [(.20, 0), (.215, .10), (.19, .28), (.225, .52), (.235, .66), (.16, .78), (.07, .82)], bk, 22)
    bx(-.055, -.245, .22, .055, -.17, .47, wh); bx(-.018, -.255, .10, .018, -.20, .44, flat((0.10, 0.02, 0.02)))
    lathe((0, 0, -.06), [(.214, 0), (.222, .01), (.222, .08), (.214, .09)], le, 24); bx(-.055, -.245, -.075, .055, -.205, .045, br); bx(-.030, -.250, -.050, .030, -.240, .020, le)
    sweep([(.06, -.23, -.02), (.16, -.225, -.05), (.21, -.20, -.18), (.20, -.20, -.34)], .070, .016, le, (0, 1, 0))
    for s in (-1, 1):
        lathe((s * .105, 0, -.98), [(.075, 0), (.082, .10), (.095, .70)], tr, 14); bx(s * .105 - .075, -.17, -1.04, s * .105 + .075, .07, -.94, flat((0.02, 0.014, 0.012), .4))
        kit.beam((s * .24, 0, .38), (s * .34, 0, .05), .125, bk); kit.beam((s * .34, 0, .05), (s * .35, -.05, -.24), .105, bk); lathe((s * .35, -.055, -.38), [(0, 0), (.055, .03), (.060, .10), (.045, .16)], sk, 12)


def bell_heart():
    """Serce dzwonka dla służby: kuta gruszka na krótkim pręcie, na końcu ucho do zawieszenia. Mniejsze od dłoni."""
    ir, br = metal((0.19, 0.17, 0.155), .8, .4), metal((0.40, 0.27, 0.10), .8, .35)
    lathe((0, 0, -1.02), [(0, 0), (.14, .03), (.26, .14), (.31, .30), (.27, .48), (.15, .64), (.085, .76), (.075, .90)], ir, 26)
    rod((0, 0, -.20), (0, 0, .62), .068, ir, 14)
    lathe((0, 0, -.16), [(.095, 0), (.11, .03), (.11, .09), (.095, .12)], br, 18); lathe((0, 0, .46), [(.095, 0), (.11, .03), (.11, .09), (.095, .12)], br, 18)
    sweep([(.16 * math.sin(a), 0, .76 - .16 * math.cos(a)) for a in (2 * math.pi * i / 22 for i in range(22))], .060, .060, ir, (0, 1, 0), True)
    rag = flat((0.34, 0.31, 0.25), .95)      # ojciec owinął je szmatką, żeby nie brzęknęło
    for k in range(5):
        z = -.02 + .062 * k
        sweep([(.090 * math.cos(a), .090 * math.sin(a), z + .02 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], .07, .035, rag, (0, 0, 1), True)
    sweep([(.08, -.05, .22), (.20, -.10, .14), (.26, -.10, -.02), (.34, -.08, -.10)], .09, .016, rag, (0, 1, 0))


ITEMS = {"cellar_key": (cellar_key, 16, 2.5), "case_key": (case_key, 16, 2.5), "study_key": (study_key, 16, 2.5), "hatch_pole": (hatch_pole, 14, 3.2), "father_doll": (father_doll, 20, 2.4), "bell_heart": (bell_heart, 16, 2.4), "satchel": (satchel, 24, 2.75), "crank": (crank, 16, 2.5), "maid_key": (maid_key, 16, 2.5), "villa_key": (villa_key, 16, 2.4), "rope": (rope, 14, 2.6), "hay_hook": (hay_hook, 14, 2.6), "rope_hook": (rope_hook, 14, 2.6), "guest_key": (guest_key, 16, 2.5), "medal": (medal, 16, 2.5), "antidote": (antidote, 14, 2.5), "backpack": (backpack, 24, 2.75), "medicine": (medicine, 14, 2.6), "barn_key": (barn_key, 16, 2.5), "molotov": (molotov, 14, 2.9), "bottle": (bottle, 14, 2.6), "crowbar": (crowbar, 12, 2.5), "shop_key": (shop_key, 16, 2.5), "church_key": (church_key, 16, 2.4), "clock_hand": (clock_hand, 14, 2.5), "town_hall_key": (town_hall_key, 16, 2.5), "foreman_key": (foreman_key, 16, 2.5), "mayor_key": (mayor_key, 16, 2.4), "cutters": (cutters, 14, 2.9), "gear": (gear, 24, 2.4), "axle": (axle, 24, 2.9), "clockwork": (clockwork, 14, 2.6), "revolver": (revolver, 14, 2.75), "shotgun": (shotgun, 14, 3.1), "shells": (shells, 24, 2.4), "rifle": (rifle, 14, 3.35), "slugs": (slugs, 24, 2.4), "axe": (axe, 14, 3.0), "knife": (knife, 14, 2.6), "pipe": (pipe, 14, 3.75), "ammo": (ammo, 28, 2.5), "book": (book, 22, 2.35), "pen": (pen, 10, 2.5), "bandage": (bandage, 24, 2.2)}
TURNS, COLS = 24, 6
ICON, ROOM = (120, 72), (110, 62)  # rozmiar ikony i miejsce, które ma w niej zająć przedmiot
VIEW = (320, 240)
SLANT = 21


def frame_up(s, cam, path):
    """Kadruje ikonę tak, żeby przedmiot wypełnił ją od brzegu do brzegu. Długą broń i butelkę kładzie na ukos."""
    seen = lambda: bpy.ops.render.render(write_still=True) and Image.open(path).getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    x0, y0, x1, y1 = seen()
    if x1 - x0 > 2.4 * (y1 - y0):
        cam.matrix_world = cam.matrix_world @ Matrix.Rotation(math.radians(-SLANT), 4, "Z")
        x0, y0, x1, y1 = seen()
    elif y1 - y0 > 2.2 * (x1 - x0):  # wysoką butelkę też, bo stojąca byłaby w przegródce bardzo mała
        cam.matrix_world = cam.matrix_world @ Matrix.Rotation(math.radians(52), 4, "Z")
        x0, y0, x1, y1 = seen()
    cam.data.shift_x += ((x0 + x1) / 2 - ICON[0] / 2) / ICON[0]
    cam.data.shift_y -= ((y0 + y1) / 2 - ICON[1] / 2) / ICON[0]
    k = max((x1 - x0) / ROOM[0], (y1 - y0) / ROOM[1])
    cam.data.ortho_scale *= k
    cam.data.shift_x /= k
    cam.data.shift_y /= k


def shadow(path):
    """Cień rzucony na dno przegródki."""
    im = Image.open(path).convert("RGBA")
    dark = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dark.putalpha(im.getchannel("A").transform(im.size, Image.AFFINE, (1, 0, -2, 0, 1, -4)).filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * .8)))
    Image.alpha_composite(dark, im).save(path)



def main(only):
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, yaw, size) in ITEMS.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kit._mats.clear(); kit.FONT.clear()
        s = bpy.context.scene
        fn()
        kit.anchor(list(s.collection.all_objects))
        pivot = bpy.data.objects.new("pivot", None)
        s.collection.objects.link(pivot)
        for o in list(s.collection.all_objects):
            if o != pivot and o.parent is None:
                o.parent = pivot
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(c)
        s.camera = c
        c.data.type, c.data.ortho_scale = "ORTHO", size
        a = math.radians(yaw)
        p = Vector((math.sin(a) * 5, -math.cos(a) * 5, 2.0)) + Vector((.1, 0, 0))
        c.matrix_world = Matrix.Translation(p) @ (Vector((.1, 0, 0)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        kit.lamp((-2.5, -3.5, 4), (1, .9, .75), 560, .5); kit.lamp((3, -1, 1.5), (.45, .6, 1), 220, .5); kit.lamp((0, 3, 3), (.6, .7, 1), 260, .5)
        w = bpy.data.worlds.new("w"); s.world = w
        s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 64, True
        s.render.film_transparent = True
        s.render.use_persistent_data = True
        s.view_settings.view_transform = "AgX"
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *ICON, 100
        s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
        s.render.filepath = os.path.join(OUT, name + ".png")
        c.data.ortho_scale = size * 1.7
        s.cycles.samples = 8
        frame_up(s, c, s.render.filepath)
        s.cycles.samples = 96
        bpy.ops.render.render(write_still=True)
        shadow(s.render.filepath)
        if ICONS_ONLY:
            continue
        # arkusz obrotu
        s.cycles.samples = 24
        s.render.resolution_x, s.render.resolution_y = VIEW
        c.data.ortho_scale, c.data.shift_x, c.data.shift_y = 3.1, 0, 0
        sheet = Image.new("RGBA", (VIEW[0] * COLS, VIEW[1] * (TURNS // COLS)))
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(TURNS):
                pivot.rotation_euler = (0, 0, 2 * math.pi * i / TURNS)
                s.render.filepath = os.path.join(tmp, "%02d.png" % i)
                bpy.ops.render.render(write_still=True)
                sheet.paste(Image.open(s.render.filepath), (i % COLS * VIEW[0], i // COLS * VIEW[1]))
        alpha = sheet.getchannel("A")
        sheet = sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB")
        sheet.putalpha(alpha)
        sheet.save(os.path.join(OUT, name + "_obrot.png"))


ICONS_ONLY = "--ikony" in sys.argv
if __name__ == "__main__":  # villa_rooms.py bierze stąd sam model strzelby
    main([a for a in sys.argv[1:] if not a.startswith("--")])
