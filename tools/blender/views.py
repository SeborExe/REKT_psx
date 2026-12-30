"""Widoki zza okien: z miejsca, w którym naprawdę jest okno, renderuje pół panoramy miasteczka. Szyby w pokojach (rooms.night) pokazują potem ten obraz.

  python views.py                  wszystkie okna w nocy
  python views.py --dzien          to samo przed zmrokiem, tylko pokoje, które mają wersję dzienną
  python views.py --only dom_N,chata_S
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import kit
import render
import world

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "widoki")
W, H, TALL = 768, 384, 90.0    # 180 stopni wszerz, 90 wzwyż
FULL = 1.6                     # taka jasność jest w pliku bielą
# pokój: budynek na mapie, wysokość oczu, a potem ściany z oknami i przesunięcie okna wzdłuż ściany w metrach
WINDOWS = {
    "chata": ("1", 1.6, dict(S=1.2, N=.5), True), "dom": ("5", 1.7, dict(N=.7, W=1.5), True), "pietro": ("5", 4.6, dict(N=0), True),
    "gospodarz": ("5", 4.6, dict(W=-.5), True), "pokoj": ("5", 4.6, dict(E=0), True), "schronienie": ("14", 4.6, dict(W=-.5, S=1.0), False),
    "sklep": ("6", 1.6, dict(W=1.8), False), "burmistrz": ("9", 1.7, dict(S=2.7, E=-2.1), False), "pietro9": ("9", 4.7, dict(E=.2, W=-.4, S=0, N=0), False),
    "ratusz_prog": ("7", 1.6, dict(W=0), False),
    "stodola": ("13", 1.8, dict(N=0, W=2, E=-2), False), "ratusz": ("7", 1.8, dict(W=2.4, E=1.3), False), "sztygar": ("16", 1.6, dict(W=0, E=1, S=0, N=0), False), "sztygar_gora": ("16", 4.7, dict(W=0, E=0, S=0, N=0), False),
    "stodola11": ("11", 1.8, dict(S=0, N=0, W=1), False), "ksiadz": ("15", 1.7, dict(W=-.35, S=3.05), False), "ksiadz_gora": ("15", 4.6, dict(S=.95), False), "ksiadz_gosc": ("15", 4.6, dict(W=.45), False),
    "gospodyni": ("8", 1.6, dict(S=-2.9, W=.6), False), "doktor": ("4", 1.7, dict(S=1.7, W=-2.3), False), "doktor_gora": ("4", 4.6, dict(W=4.4), False),
    "willa": ("17", 1.8, dict(S=0, N=0, W=0, E=0), False),
}
# z balkonu księdza patrzyłoby się prosto w ścianę domu nr 14, pięć metrów dalej. W tym widoku go nie ma, więc widać miasteczko i wieżę kościoła
WITHOUT = {"ksiadz_gora": ("14", "14s")}
OUTWARD = dict(N=(0, 1), S=(0, -1), W=(-1, 0), E=(1, 0))


def spot(key, side, u, z):
    x0, y0, x1, y1 = world.B(key)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return {"N": (cx + u, y1 + .55, z), "S": (cx + u, y0 - .55, z), "W": (x0 - .55, cy + u, z), "E": (x1 + .55, cy + u, z)}[side]


def standing(keys):
    """Wszystko, co stoi na działkach tych budynków: ściany, dach, schody, latarnie."""
    out = []
    for key in keys:
        x0, y0, x1, y1 = world.B(key)
        for o in bpy.data.objects:
            if o.type in ("MESH", "FONT", "CURVE"):
                q = [o.matrix_world @ Vector(c) for c in o.bound_box]
                a, b = [min(v[k] for v in q) for k in range(3)], [max(v[k] for v in q) for k in range(3)]
                if a[0] > x0 - 2.2 and b[0] < x1 + 2.2 and a[1] > y0 - 5.0 and b[1] < y1 + 1.2 and b[2] > .25:
                    out.append(o)
    return out


def in_front(pos, side):
    """Poręcz i słupki balkonu, na którym stoi kamera: pokój ma własne."""
    out = []
    for o in bpy.data.objects:
        if o.type == "MESH" and max(o.dimensions) < 7:
            c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8 - Vector(pos)
            if abs(c.dot(Vector((-OUTWARD[side][1], OUTWARD[side][0], 0)))) < 5 and -.3 < c.dot(Vector((*OUTWARD[side], 0))) < 1.6 and -2.2 < c.z < .3:
                out.append(o)
    return out


def shoot(s, name, pos, side, indoors=False):
    t = time.time()
    cam = bpy.data.objects["cam"]
    d = Vector((*OUTWARD[side], 0))
    cam.matrix_world = Matrix.Translation(pos) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    near = render.crowns_in_the_way(pos)
    for o in near:
        o.visible_camera = False
    rgb, z, _ = render.shoot(s, "/tmp/widok_%s_%d.exr" % (name, os.getpid()))
    for o in near:
        o.visible_camera = True
    fog = world.FOG
    col = np.array(fog["color"], np.float32)
    f = np.zeros((H, W, 1), np.float32) if indoors else np.where(z > render.FAR * .9, 1.0, 1 - np.exp(-np.maximum(z - fog["start"], 0) * fog["density"]))[..., None]
    rng = np.random.default_rng(7)
    cl = np.asarray(Image.fromarray((rng.random((9, 22)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    sky = col * (.55 + .8 * cl)[..., None]
    out = rgb * (1 - f) + np.where((z > render.FAR * .9)[..., None], sky, col) * f
    yy, xx = np.mgrid[0:H, 0:W]
    m = cam.matrix_world.inverted()
    for l in [] if indoors else kit.LIGHTS:  # poświata latarni we mgle
        p = m @ Vector(l["pos"])
        r = p.length
        if r < .8 or r > 70 or p.z > 0:
            continue
        x, y = (math.atan2(p.x, -p.z) / math.pi + .5) * W, (.5 - math.asin(p.y / r) / math.radians(TALL)) * H
        if not (0 <= x < W and 0 <= y < H) or z[int(y), int(x)] < r - .7:
            continue
        r2, k = (xx - x) ** 2 + (yy - y) ** 2, H / math.radians(TALL) / r
        a = .075 * math.exp(-r * .012) * (l["power"] / 260) ** .5
        out = out + (a * np.exp(-r2 / (2 * max(4, .42 * k) ** 2)) + .3 * a * np.exp(-np.sqrt(r2) / max(14, 1.7 * k)))[..., None] * np.array(l["color"], np.float32)
    x = np.clip(out / FULL, 0, 1) ** (1 / 2.2)
    Image.fromarray((x * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
    print("%s %.1fs" % (name, time.time() - t), flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--only", default="")
    a.add_argument("--dzien", action="store_true")
    a.add_argument("--wnetrze", action="store_true", help="sala ratusza widziana z progu, do wyłamanych drzwi od strony placu")
    a.add_argument("--samples", type=int, default=24)
    a = a.parse_args()
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.wnetrze:
        import town
        town.ratusz()
        for ob in bpy.data.objects:
            if "stan" in ob and ob["stan"] != 1:
                ob.hide_render = True
    else:
        if a.dzien:
            world.by_day()
        world.build()
    bpy.context.view_layer.update()
    s = render.setup(a.samples)
    s.render.resolution_x, s.render.resolution_y = W, H
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    c = cam.data
    c.type, c.clip_start, c.clip_end = "PANO", .05, 400
    q = c if hasattr(c, "panorama_type") else c.cycles
    q.panorama_type = "EQUIRECTANGULAR"
    q.longitude_min, q.longitude_max = -math.pi / 2, math.pi / 2
    q.latitude_min, q.latitude_max = -math.radians(TALL) / 2, math.radians(TALL) / 2
    if a.wnetrze:
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
        kit.lamp((-3.0, 0, 2.4), (1.0, .66, .36), 60, 1.2, export=False)
        return shoot(s, "ratusz_wnetrze_E", (-6.35, 0, 1.6), "E", True)
    for room, (key, z, sides, day) in WINDOWS.items():
        for side, u in sides.items():
            name = "%s_%s" % (room, side)
            if a.only and name not in a.only.split(",") or a.dzien and not day:
                continue
            gone = [o for o in standing(WITHOUT.get(room, ())) + (in_front(spot(key, side, u, z), side) if room in WITHOUT else []) if not o.hide_render]
            for o in gone:
                o.hide_render = True
            shoot(s, name + ("_dzien" if a.dzien else ""), spot(key, side, u, z), side)
            for o in gone:
                o.hide_render = False


if __name__ == "__main__":
    main()
