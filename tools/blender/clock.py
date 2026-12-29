"""Zbliżenie zegara z salonu burmistrza do zagadki: assets/ui/zegar.png (320x240, bez wskazówek) i zegar_skrytka.png,
czyli 24 klatki, w których otwiera się skrytka i wysuwa się klucz.

    python clock.py [próbki] [numery klatek na próbę]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import render
import rooms
from kit import Face, beam, bx, lamp, lathe, rod, sweep

VIEW, MIDDLE = .84, 1.70  # ile metrów w pionie mieści kadr i gdzie jest jego środek; te same liczby ma ui.gd
FRAMES, COLUMNS = 24, 6   # klatki skrytki, ułożone tak samo jak w drzwi.png
OUT = os.path.join(render.ROOT, "assets", "ui")


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear(); kit.FONT.clear(); kit.LIGHTS.clear()
    Face("S", 0).box(-2, 2, -.1, 0, 0, 3, rooms.wallpaper((0.130, 0.036, 0.031), (0.160, 0.052, 0.041)))
    houses.tall_clock(False)


def ready(samples):
    s = render.setup(samples)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = .15
    s.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(s.camera)
    return s


def picture(s):
    rgb, _, _ = render.shoot(s, "/tmp/zegar.exr")
    x = render.tonemap(rgb.reshape(render.H, 2, render.W, 2, 3).mean((1, 3)))
    return render.Image.fromarray((x * 255 + .5).astype("uint8"))


def face(samples):
    """Tarcza na wprost, bez wskazówek: rysuje je ui.gd."""
    fresh()
    s = ready(samples)
    lamp((-.9, -1.5, 2.3), rooms.LAMP, 27, .15); lamp((1.1, -1.2, 1.2), rooms.FIRE, 10, .2)
    d = s.camera.data
    d.type, d.ortho_scale, d.sensor_fit = "ORTHO", VIEW, "VERTICAL"
    s.camera.matrix_world = Matrix.Translation((0, -3, MIDDLE)) @ Vector((0, 1, 0)).to_track_quat("-Z", "Z").to_matrix().to_4x4()
    picture(s).save(os.path.join(OUT, "zegar.png"))


def held(build):
    """Rzeczy z build zawieszone na jednym uchwycie, żeby dało się nimi ruszać."""
    old = set(bpy.data.objects)
    build()
    grip = bpy.data.objects.new("uchwyt", None)
    bpy.context.scene.collection.objects.link(grip)
    for o in set(bpy.data.objects) - old - {grip}:
        if o.parent is None:
            o.parent = grip
    return grip


def case():
    """Pusta w środku skrzynia pod tarczą. tall_clock stawia w tym miejscu pełny klocek z szybką i wahadłem."""
    for o in list(bpy.data.objects):
        q = [o.matrix_world @ Vector(v) for v in o.bound_box]
        if min(v.z for v in q) > .655 and max(v.z for v in q) < 1.525 and max(abs(v.x) for v in q) < .2:
            bpy.data.objects.remove(o)
    wd, dark = kit.timber((0.13, 0.058, 0.028), "z"), kit.timber((0.055, 0.026, 0.014), "z")
    for a, b in ((-.19, -.155), (.155, .19)):
        bx(a, -.25, .66, b, 0, 1.52, wd)
    bx(-.16, -.03, .66, .16, 0, 1.52, dark); bx(-.16, -.25, .66, .16, 0, .70, dark); bx(-.16, -.25, 1.47, .16, 0, 1.52, wd)
    br = rooms.BRASS()
    rod((0, -.09, 1.02), (0, -.09, 1.50), .005, br, 6); lathe((0, -.085, 1.02), [(.062, 0), (.066, .004), (.062, .010), (0, .012)], br, 24, (0, -1, 0))


def leaf():
    """Drzwiczki z szybką. Zawiasy są w środku układu, a skrzydło idzie od nich w lewo."""
    wd, br = kit.timber((0.14, 0.063, 0.030), "z"), rooms.BRASS()
    for a, b, c, d in ((-.31, -.265, 0, .77), (-.045, 0, 0, .77), (-.27, -.04, 0, .05), (-.27, -.04, .72, .77)):
        bx(a, -.022, c, b, 0, d, wd)
    bx(-.27, -.013, .05, -.04, -.009, .72, kit.glass())
    lathe((-.288, -.022, .40), [(.006, 0), (.005, .010), (.011, .016), (.009, .026), (0, .029)], br, 12, (0, -1, 0))


def tray():
    """Płaska szufladka wyłożona suknem, a na niej klucz do ratusza."""
    wd, br, red = kit.timber((0.10, 0.046, 0.024), "x"), rooms.BRASS(), rooms.cloth((0.060, 0.014, 0.012), .5)
    bx(-.135, -.24, .705, .135, -.035, .722, wd); bx(-.123, -.226, .722, .123, -.045, .728, red)
    for a, b, c, d in ((-.135, -.226, -.123, -.047), (.123, -.226, .135, -.047), (-.135, -.24, .135, -.226), (-.135, -.047, .135, -.035)):
        bx(a, b, .722, c, d, .746, wd)
    lathe((0, -.24, .728), [(.004, 0), (.004, .008), (.009, .013), (.007, .021), (0, .023)], br, 12, (0, -1, 0))
    turn, z = Matrix.Translation((.004, -.135, .738)) @ Matrix.Rotation(math.radians(24), 4, "Z"), 0
    at = lambda x, y: tuple(turn @ Vector((x, y, z)))
    sweep([at(-.068 + .026 * math.cos(2 * math.pi * i / 20), .026 * math.sin(2 * math.pi * i / 20)) for i in range(20)], .0062, .0062, br, (0, 0, 1), True)
    rod(at(-.042, 0), at(.082, 0), .0056, br, 10)
    for x in (-.036, -.026):
        rod(at(x - .003, 0), at(x + .003, 0), .0095, br, 10)
    for x, l in ((.050, .030), (.064, .022), (.077, .034)):
        beam(at(x, 0), at(x, -l), .010, br, .008)
    beam(at(.050, -.030), at(.058, -.030), .008, br, .008)


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def stash(samples, only=()):
    """Po dobrej godzinie drzwiczki się otwierają, a z dna zegara wysuwa się szufladka z kluczem."""
    fresh()
    case()
    bx(-2, -2, -.1, 2, 0, 0, kit.planks((0.125, 0.066, 0.034), .16, "y", .4))
    door, box = held(leaf), held(tray)
    s = ready(samples)
    lamp((-.75, -1.35, 2.05), rooms.LAMP, 34, .12); lamp((1.1, -1.2, 1.2), rooms.FIRE, 10, .2); lamp((-.10, -.70, 1.30), rooms.LAMP, 4.0, .04)
    s.camera.data.sensor_fit, s.camera.data.angle_y = "VERTICAL", math.radians(36)
    p, t = Vector((-.34, -1.10, 1.42)), Vector((.035, -.28, .93))
    s.camera.matrix_world = Matrix.Translation(p) @ (t - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    sheet = render.Image.new("RGB", (render.W * COLUMNS, render.H * (FRAMES // COLUMNS)))
    for i in only or range(FRAMES):
        swing, slide = ease((i - 1) / 10), ease((i - 11) / 11)
        door.matrix_world = Matrix.Translation((.155, -.25, .70)) @ Matrix.Rotation(math.radians(108 * swing), 4, "Z")
        box.matrix_world = Matrix.Translation((0, -.185 * slide, 0))
        sheet.paste(picture(s), (i % COLUMNS * render.W, i // COLUMNS * render.H))
        print("klatka", i, flush=True)
    sheet.save("/tmp/zegar_proba.png" if only else os.path.join(OUT, "zegar_skrytka.png"))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 64
    if len(sys.argv) > 2:
        stash(n, [int(i) for i in sys.argv[2:]])  # próba kilku klatek
    else:
        face(n)
        stash(n)
