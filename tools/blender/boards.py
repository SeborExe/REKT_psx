"""Obrazki do zagadek (320x240, assets/ui): tablica ze znaczkami, dwanaście pieców i kasetka z domu księdza.

    python boards.py [tablica piece kasetka] [--probki 64]

Każda zagadka ma pełny kadr w kilku stanach, a ui.gd wycina z nich pojedyncze pola, więc wszystkie zdjęcia muszą mieć ten sam kadr i to samo światło.
Położenia pól na ekranie wypisuje na koniec: trzeba je przepisać do Ui.TAG_CELLS, Ui.FURNACE_CELLS i Ui.CASKET_CELLS, gdy zmieni się układ.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector

import items
import kit
import parish
import render
import rooms
import signs
import town
from kit import Face, flat, lamp

OUT = os.path.join(render.ROOT, "assets", "ui")


def shoot(name, view, middle, samples, power):
    s = render.setup(samples)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = .15
    for p, c, w, r in power:
        lamp(p, c, w, r)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type, cam.data.ortho_scale, cam.data.sensor_fit = "ORTHO", view, "VERTICAL"
    cam.matrix_world = Matrix.Translation((middle[0], -4, middle[1])) @ Vector((0, 1, 0)).to_track_quat("-Z", "Z").to_matrix().to_4x4()
    rgb, _, _ = render.shoot(s, "/tmp/%s.exr" % name)
    x = render.tonemap(rgb.reshape(render.H, 2, render.W, 2, 3).mean((1, 3)))
    render.Image.fromarray((x * 255 + .5).astype("uint8")).save(os.path.join(OUT, name + ".png"))
    print(name, flush=True)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear(); kit.FONT.clear(); kit.LIGHTS.clear()


def on_screen(x, z, view, middle):
    k = 240 / view
    return round(160 + (x - middle[0]) * k, 1), round(120 - (z - middle[1]) * k, 1)


BOARD = 1.56, (0, 1.36)       # ile metrów w pionie mieści kadr i gdzie jest jego środek
STOVES = 3.90, (0, 1.74)
PITCH, HOOKS, LEVER = .76, (-.55, 3.10), (1.75, 3.10)
LIGHT = [((-1.0, -1.9, 2.4), rooms.LAMP, 46, .15), ((1.2, -1.6, 1.0), rooms.LAMP, 16, .2)]


def board(samples):
    for name, tags in (("tablica", True), ("tablica_pusta", False)):
        fresh()
        Face("S", 0).box(-2, 2, -.1, 0, 0, 3, kit.plaster((0.20, 0.185, 0.145), (0.115, 0.085, 0.060), .66))
        town.tag_board(tags)
        kit.bx(-1.3, -.03, 0, 1.3, 0, .80, kit.planks((0.095, 0.054, 0.029), .16, "z", .6))
        shoot(name, *BOARD, samples, LIGHT)
    print("TAG_CELLS", [on_screen(-.78 + i * .26, 1.60 - j * .40 - .095, *BOARD) for j in range(2) for i in range(7)])


def stoves(samples, only=""):
    odd, even = range(1, 13, 2), range(2, 13, 2)  # otwarte drzwiczki zasłaniają kawałek sąsiada z lewej, więc sąsiedzi są na osobnych obrazkach
    for name, fire, meat, full in (("piece", (), (), True), ("piece_puste", (), (), False), ("piece_mieso_1", (), odd, True), ("piece_mieso_0", (), even, True),
                                   ("piece_ogien_1", odd, odd, True), ("piece_ogien_0", even, even, True)):
        if only and name != only:
            continue
        fresh()
        Face("S", 0).box(-4, 4, -.1, -.02, 2.7, 5, kit.stone((0.128, 0.112, 0.094), .7, False))
        town.furnaces(fire, meat, PITCH, cards=False)  # płomienie rysuje gra, żeby się ruszały
        town.shifted(Matrix.Translation((HOOKS[0], -.28, HOOKS[1] - 1.60)), town.hook_meat, 3, full)
        town.shifted(Matrix.Translation((LEVER[0], -.06, LEVER[1] - 1.05)), town.lever, bool(fire))
        shoot(name, *STOVES, samples, [((-1.6, -2.8, 2.9), rooms.LAMP, 130, .15), ((1.7, -2.6, 1.8), rooms.LAMP, 70, .2)])
    print("FURNACE_CELLS", [on_screen(x, z, *STOVES) for x, z in town.furnace_row(PITCH)])
    print("HOOK_CELLS", [on_screen(HOOKS[0] + (i - 1) * .45, HOOKS[1], *STOVES) for i in range(3)], "LEVER", on_screen(*LEVER, *STOVES))


CASKET = .33, (0, .105)


def casket(samples):
    """Na kasetka_0..3 wszystkie trzy bębny stoją na tym samym znaku, a gra składa z nich dowolne ustawienie."""
    for name, kinds, opened in [("kasetka_%d" % k, (kind,) * 3, False) for k, kind in enumerate(signs.KINDS)] + [("kasetka_otwarta", ("klos", "ryba", "kielich"), True)]:
        fresh()
        kit.bx(-.6, -.6, -.06, .6, .5, 0, kit.planks((0.080, 0.044, 0.024), .12, "x", .5))
        Face("S", .55).box(-.8, .8, -.1, 0, -.1, 1.2, kit.plaster((0.115, 0.105, 0.085), (0.060, 0.046, 0.034), .5))
        parish.casket(kinds, opened)
        view = CASKET
        if opened:  # patrzymy z góry, na klucz leżący na suknie
            town.shifted(Matrix.Translation((-.01, .025, .135)) @ Matrix.Rotation(-1.45, 4, "X") @ Matrix.Scale(.085, 4), items.church_key)
            M = Matrix.Rotation(.80, 4, "X")
            for o in bpy.data.objects:
                if o.parent is None:
                    o.matrix_world = M @ o.matrix_world
            view = .43, (0, .150)
        shoot(name, *view, samples, [((-.55, -.75, .62), rooms.LAMP, 6.5, .06), ((.6, -.8, .30), (.62, .72, 1.0), 2.2, .12)] + [((.1, -.9, .75), rooms.LAMP, 9, .1)] * opened)
    print("CASKET_CELLS", [on_screen((i - 1) * .125, .104, *CASKET) for i in range(3)])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("which", nargs="*", default=["tablica", "piece", "kasetka"])
    a.add_argument("--probki", type=int, default=64)
    a.add_argument("--tylko", default="", help="tylko ten jeden obrazek z piecami")
    a = a.parse_args()
    if "tablica" in a.which:
        board(a.probki)
    if "kasetka" in a.which:
        casket(a.probki)
    if "piece" in a.which:
        stoves(a.probki, a.tylko)
