"""Renderuje tła i eksportuje data/world.json.

  python render.py                      wszystkie ujęcia w pełnej jakości
  python render.py --cams zaulek,port_brama --preview
  python render.py --json-only          tylko kolizje, kamery i światła
  python render.py --dzien              te same ujęcia po południu, w gęstej mgle i z drzwiami zabitymi deskami (NAZWA_dzien.png)
  python render.py --cross hand         ujęcia z krzyżem, który wyrasta po zdarzeniu
  python render.py --skin               tylko kolory i kierunki powierzchni, po których świeci latarka (kilka sekund na ujęcie)
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import kit
import world
import zones

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
W, H = 320, 240       # rozdzielczość gry
SS = 2                # tła liczone są w 640x480 i zmniejszane
FAR = 200.0           # zakres mapy głębi, zapisanej logarytmicznie w 16 bitach
EXPOSURE = 2.6


def cam_matrix(c):
    p, t = Vector(c["pos"]), Vector(c["at"])
    return Matrix.Translation(p) @ (t - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def tonemap(x):
    """Ta sama krzywa jest w shaders/ps1_common.gdshaderinc."""
    x = np.maximum(x * EXPOSURE, 0)
    x = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    return np.clip(x, 0, 1) ** (1 / 2.2)


def g3(v):
    """Blender (Z w górę) na Godota (Y w górę)."""
    return [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]


def rects(rs):
    return [[round(r[0], 3), round(-r[3], 3), round(r[2], 3), round(-r[1], 3)] for r in rs]


def export_json():
    zones.fill_cameras()
    cams = {}
    for name, c in world.CAMERAS.items():
        m = cam_matrix(c)
        cams[name] = dict(room=c["room"], pos=g3(m.translation), right=g3(m.col[0]), up=g3(m.col[1]), back=g3(m.col[2]),
                          fov=c["fov"], flicker=has_flicker(c),
                          zone=rects(c["zone"]), hold=rects(c["hold"]),
                          fill=[dict(pos=g3(p), color=list(k), power=e) for p, k, e in c["fill"]])
    col = [["r", *rects([a[1:]])[0]] if a[0] == "r" else ["c", round(a[1], 3), round(-a[2], 3), a[3]] for a in world.COL]
    moon = bpy.data.objects["moon"].matrix_world.to_3x3() @ Vector((0, 0, 1))
    data = dict(far=FAR, exposure=EXPOSURE, fog=world.FOG, sky=world.SKY, moon=dict(dir=g3(moon), color=world.MOON["color"], energy=world.MOON["energy"]),
                day=dict(fog=world.FOG_DAY, sky=world.SKY_DAY, moon=dict(dir=g3(moon), color=world.MOON_DAY["color"], energy=world.MOON_DAY["energy"])),
                lights=[dict(l, pos=g3(l["pos"])) for l in kit.LIGHTS], cameras=cams, colliders=col, occluders=rects(world.BLOCK))
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "world.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))


def flicker_lamps():
    return [o for o in bpy.data.objects if o.lightgroup == "flicker"]


def gone(tag, state):
    """Czy rzecz z oznaczeniem "bez" znika w tym stanie. tag: jeden stan, kilka albo None."""
    return tag is not None and state in (list(tag) if hasattr(tag, "__len__") else [tag])


def has_flicker(c):
    if "migocze" in c:
        return c["migocze"]
    p, d = Vector(c["pos"]), (Vector(c["at"]) - Vector(c["pos"])).normalized()
    for l in kit.LIGHTS:
        v = Vector(l["pos"]) - p
        if l["flicker"] and not gone(l.get("bez"), c.get("stan", 0)) and v.length < 16 and v.normalized().dot(d) > 0.35:
            return True
    return False


def setup(samples):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.sample_clamp_indirect = 4
    s.cycles.sample_clamp_direct = 20
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = W * SS, H * SS
    s.render.resolution_percentage = 100
    v = s.view_layers[0]
    v.use_pass_z = v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_glossy_color = True
    alive = v.aovs.add()  # tam, gdzie jest żywe mięso
    alive.name, alive.type = "zywe", "VALUE"
    s.view_settings.view_transform = "Raw"
    w = bpy.data.worlds.new("night")
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg, out = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeOutputWorld")
    bg.inputs[0].default_value = (*world.SKY, 1)
    bg.inputs[1].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])
    s.world = w
    im = s.render.image_settings
    im.media_type = "MULTI_LAYER_IMAGE"
    im.file_format = "OPEN_EXR_MULTILAYER"
    im.color_depth = "32"
    return s


def shoot(s, path):
    import OpenEXR
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if not os.path.exists(path):
        path += ".exr"
    with OpenEXR.File(path, separate_channels=True) as f:
        ch = {}
        for p in f.parts:
            ch.update({k: v.pixels for k, v in p.channels.items()})
        pick = lambda end: next(np.array(v, np.float32) for k, v in ch.items() if k.endswith(end))
        rgb = np.stack([pick("Combined." + c) for c in "RGB"], -1)
        z = pick("Depth.Z") if any(k.endswith("Depth.Z") for k in ch) else pick("Z.V" if any(k.endswith("Z.V") for k in ch) else ".Z")
        rgb_of = lambda name, axes: np.stack([pick(name + "." + c) for c in axes], -1)
        skin = (rgb_of("Diffuse Color", "RGB") + .6 * rgb_of("Glossy Color", "RGB"), rgb_of("Normal", "XYZ"), next((np.array(v, np.float32) for k, v in ch.items() if ".zywe" in k), None)) if any("Diffuse Color" in k for k in ch) else None
    os.remove(path)
    return rgb, z, skin


def save_skin(skin, out, name):
    """Kolor powierzchni bez światła i kierunek, w który jest zwrócona. Z nich gra liczy blask latarki, wystrzału i ognia.

    Żywe mięso, które ma się ruszać, zapisuje się w przezroczystości koloru: 255 to martwa rzecz, 128 to samo mięso."""
    small = lambda a: a.reshape(H, SS, W, SS, 3).mean((1, 3))
    col, n = small(np.clip(skin[0], 0, 1)), small(skin[1])
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)
    n = np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1)
    col = col ** (1 / 2.2)
    if skin[2] is not None and skin[2].max() > .5:
        alive = np.clip(skin[2].reshape(H, SS, W, SS).mean((1, 3)), 0, 1)
        col = np.concatenate([col, 1 - alive[..., None] * 127 / 255], -1)
    for a, end in ((col, "_kolor"), (n * .5 + .5, "_strona")):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, name + end + ".png"))


def crowns_in_the_way(eye):
    """Drzewa, w których koronie albo tuż przy niej stoi kamera. W tym ujęciu widać tylko ich cień."""
    out = []
    for o in bpy.data.objects:
        if o.name.startswith("oak"):
            k = o.scale[0]
            d = (np.array(eye) - np.array(o.location)) / k - [0, 0, 3.9]
            if np.linalg.norm(d / [2.2, 2.2, 2.3]) < 1.55:
                out.append(o)
    return out


def develop(rgb, z, c, flick):
    """Mgła, poświata latarni i wywołanie obrazu, już w docelowej rozdzielczości."""
    hh, ww = z.shape
    fog, sky = c.get("fog") or world.FOG, z > FAR * 0.9
    col = np.array(fog["color"], np.float32)
    f = 1 - np.exp(-np.maximum(z - fog["start"], 0) * fog["density"])
    f = np.where(sky, 1.0, f)[..., None]
    yy = np.linspace(1, 0, hh, dtype=np.float32)[:, None, None]
    fc = col * (1.0 + 0.0 * yy)
    rng = np.random.default_rng(7)  # chmury na niebie
    cl = np.asarray(Image.fromarray((rng.random((9, 14)) * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC), np.float32) / 255
    cl2 = np.asarray(Image.fromarray((rng.random((22, 36)) * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC), np.float32) / 255
    sk = col * (0.55 + 0.55 * cl + 0.25 * cl2)[..., None]
    fc = np.where(sky[..., None], sk, fc)
    out = (rgb * (1 - f) + fc * f) * c.get("naswietlenie", 1.0)
    m = cam_matrix(c).inverted()
    k = 0.5 * hh / math.tan(math.radians(c["fov"]) / 2)
    X, Y = np.meshgrid(np.arange(ww), np.arange(hh))
    for l in kit.LIGHTS:
        if l.get("ukryte") or l["flicker"] and not flick or gone(l.get("bez"), c.get("stan", 0)) or l.get("stan", c.get("stan", 0)) != c.get("stan", 0):
            continue
        if "room" in c and tuple(l["color"]) == tuple(kit.COLD):  # blask z okna nie ma źródła w pokoju, więc nie dostaje poświaty, która wyglądała jak księżyc za szybą
            continue
        p = m @ Vector(l["pos"])
        d = -p.z
        if d < 0.6 or d > 80:
            continue
        x, y = ww / 2 + p.x / d * k, hh / 2 - p.y / d * k
        if not (-60 < x < ww + 60 and -60 < y < hh + 60):
            continue
        xi, yi = int(np.clip(x, 0, ww - 1)), int(np.clip(y, 0, hh - 1))
        near = z[max(0, yi - 2):yi + 3, max(0, xi - 2):xi + 3]
        if near.size and near.max() < d - 0.6:
            continue
        r2 = (X - x) ** 2 + (Y - y) ** 2
        s1, s2 = max(5, 0.42 * k / d), max(16, 1.7 * k / d)
        a = 0.075 * math.exp(-d * 0.012) * (l["power"] / 260) ** 0.5
        g = a * np.exp(-r2 / (2 * s1 * s1)) + a * 0.30 * np.exp(-np.sqrt(r2) / s2)
        out = out + g[..., None].astype(np.float32) * np.array(l["color"], np.float32)
    x = tonemap(out)
    blur = np.asarray(Image.fromarray((x * 255).astype(np.uint8)).resize((ww // 2, hh // 2), Image.BOX).resize((ww, hh), Image.BILINEAR), np.float32) / 255
    x = np.clip(x + 0.35 * (x - blur), 0, 1)  # lekkie wyostrzenie po zmniejszeniu
    return Image.fromarray((x * 255 + 0.5).astype(np.uint8))


def aim(s, c):
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(cam)
        s.camera = cam
    cam.matrix_world = cam_matrix(c)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(c["fov"])
    cam.data.clip_start, cam.data.clip_end = c.get("near", .1), 400     # near: kamera stoi za ścianą i jej nie widzi
    return cam


def take(s, name, c, out, ending="", only_skin=False):
    """Jedno ujęcie: tło, w razie potrzeby wersja z przygaszonym światłem, i mapa głębi. ending: końcówka nazwy wersji po zdarzeniu."""
    t = time.time()
    os.makedirs(out, exist_ok=True)
    cam = aim(s, c)
    near = crowns_in_the_way(cam.matrix_world.translation)
    for o in near:
        o.visible_camera = False
    fills = [kit.lamp(p, k, e, 1.2, export=False) for p, k, e in c["fill"]]
    lamps = [o for o in flicker_lamps() if not o.hide_render]  # zgaszony ogień ma zostać zgaszony
    for variant in ((True, False) if has_flicker(c) and not only_skin else (True,)):
        for o in lamps:
            o.hide_render = not variant
        rgb, z, skin = shoot(s, "/tmp/%s_%d.exr" % (name, os.getpid()))
        if variant:
            save_skin(skin, out, name + ending)
        if only_skin:
            break
        rgb = rgb.reshape(H, SS, W, SS, 3).mean((1, 3))
        z = z.reshape(H, SS, W, SS).min((1, 3))
        develop(rgb, z, c, variant).save(os.path.join(out, name + ending + ("" if variant else "_off") + ".png"))
    for o in lamps:
        o.hide_render = False
    for o in fills:
        bpy.data.objects.remove(o)
    for o in near:
        o.visible_camera = True
    name += ending
    if only_skin:
        print("%s %.1fs" % (name, time.time() - t), flush=True)
        return
    d = np.clip(np.log2(1 + np.minimum(z, FAR)) / math.log2(1 + FAR), 0, 1) * 65535
    d = d.astype(np.uint16)
    Image.fromarray(np.stack([d >> 8, d & 255, d * 0], -1).astype(np.uint8)).save(os.path.join(out, name + "_depth.png"))
    print("%s %.1fs" % (name, time.time() - t), flush=True)


def frames(s, name, c, out, count, pose, rest=0):
    """Klatki ruchu w scence: NAZWA_00.png i dalej. pose(k) ustawia rzeczy przed k-tą klatką. rest: klatka, w której mają potem zostać. Głębię i kolor powierzchni gra bierze ze zwykłego ujęcia."""
    aim(s, c)
    fills = [kit.lamp(p, k, e, 1.2, export=False) for p, k, e in c["fill"]]
    for k in range(count):
        t = time.time()
        pose(k)
        rgb, z, _ = shoot(s, "/tmp/%s_%d.exr" % (name, os.getpid()))
        rgb, z = rgb.reshape(H, SS, W, SS, 3).mean((1, 3)), z.reshape(H, SS, W, SS).min((1, 3))
        develop(rgb, z, c, True).save(os.path.join(out, "%s_%02d.png" % (name, k)))
        print("%s klatka %d %.1fs" % (name, k, time.time() - t), flush=True)
    pose(rest)
    for o in fills:
        bpy.data.objects.remove(o)


def skin_only(s):
    s.cycles.samples, s.cycles.use_denoising, s.cycles.use_adaptive_sampling = 6, False, False
    s.cycles.max_bounces = 0


def witnesses(s, o):
    """Ujęcia, w których widać dany krzyż: tylko one potrzebują drugiej wersji. Rozstrzyga szybki próbny render z krzyżem i bez niego."""
    out, samples = {}, s.cycles.samples
    pts = [o.matrix_world @ Vector(p) for p in o.bound_box] + [o.matrix_world.translation + Vector((0, 0, z)) for z in (1, 2, 3)]
    s.cycles.samples = 1
    for name, c in world.CAMERAS.items():
        m, half = cam_matrix(c).inverted(), math.tan(math.radians(c["fov"]) / 2)
        if not any(-45 < q.z < -.3 and abs(q.x / q.z) < half * W / H and abs(q.y / q.z) < half for q in (m @ p for p in pts)):
            continue
        aim(s, c)
        z = []
        for hidden in (True, False):
            o.hide_render = hidden
            z.append(shoot(s, "/tmp/%s_%d_probka.exr" % (name, os.getpid()))[1])
        share = float((np.abs(z[0] - z[1]) > .05).mean())
        if share > .003:  # kilka pikseli we mgle nikt nie zauważy
            out[name] = round(share, 4)
    s.cycles.samples = samples
    return out


def noticed(s, things):
    """Ujęcia, w których rzeczy z listy zmieniają choć trochę obrazu."""
    pts = [o.matrix_world @ Vector(p) for o in things for p in (o.bound_box[0], o.bound_box[6])]
    out, samples = [], s.cycles.samples
    s.cycles.samples = 1
    for name, c in world.CAMERAS.items():
        m, half = cam_matrix(c).inverted(), math.tan(math.radians(c["fov"]) / 2)
        if not any(-70 < q.z < -.3 and abs(q.x / q.z) < half * W / H and abs(q.y / q.z) < half for q in (m @ p for p in pts)):
            continue
        aim(s, c)
        z = []
        for hidden in (True, False):
            for o in things:
                o.hide_render = hidden
            z.append(shoot(s, "/tmp/%s_%d_probka.exr" % (name, os.getpid()))[1])
        if ((np.abs(z[0] - z[1]) > .05) & (np.minimum(z[0], z[1]) < 45)).mean() > .0008:
            out.append(name)
    s.cycles.samples = samples
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--cams", default="")
    a.add_argument("--samples", type=int, default=16)
    a.add_argument("--preview", action="store_true")
    a.add_argument("--json-only", action="store_true")
    a.add_argument("--skin", action="store_true")
    a.add_argument("--dzien", action="store_true")
    a.add_argument("--cross", default="", help="zdarzenie z world.CROSSES: renderuje ujęcia, w których widać wyrosły po nim krzyż")
    a.add_argument("--lancuch", action="store_true", help="ujęcia, w których widać dolne drzwi czternastki, już po przecięciu łańcuchów")
    a.add_argument("--wylom", action="store_true", help="ujęcia, w których widać drzwi ratusza, już po ich wyłamaniu (z krzyżami, które wyrosły wcześniej)")
    a.add_argument("--zmiana", action="store_true", help="tylko ujęcia, w których widać to, co world.changed() dołożył do gotowego miasteczka")
    a.add_argument("--lina", action="store_true", help="ujęcia z liną wiszącą na balkonie domu księdza")
    a.add_argument("--basen", default="", help="ujęcia basenu po spuszczeniu wody: krata (_sucho), otwarta (_krata) albo ubywa (klatki ujęcia basen)")
    a.add_argument("--spis", action="store_true", help="razem z --zmiana: tylko wypisuje te ujęcia")
    a.add_argument("--out", default=os.path.join(ROOT, "assets", "backgrounds"))
    a = a.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.time()
    if a.dzien:
        world.by_day()
    world.build()
    bpy.context.view_layer.update()
    if not a.dzien:  # deski niczego nie zmieniają w kolizjach ani w kamerach
        export_json()
    print("świat: %d obiektów, %.1fs" % (len(bpy.data.objects), time.time() - t), flush=True)
    if a.json_only:
        return
    s = setup(24 if a.preview else a.samples)
    if a.skin:
        skin_only(s)
    if a.cross:
        cross = world.rotten_cross(a.cross)
        seen = a.cams.split(",") if a.cams else witnesses(s, cross)
        print("krzyż widać w:", seen, flush=True)
        for name in seen:
            take(s, name, world.CAMERAS[name], a.out, "_krzyz", a.skin)
        return
    if a.zmiana:
        new = [o for o in bpy.data.objects if o.get("zmiana")]
        seen = noticed(s, new)
        print("zmiany widać w:", ",".join(seen), flush=True)
        for name in [] if a.spis else seen:
            take(s, name, world.CAMERAS[name], a.out, "_dzien" if a.dzien else "", a.skin)
        return
    if a.basen:
        for o in bpy.data.objects:
            if o.get("basen"):
                o.hide_render = a.basen not in o["basen"].split()
        if a.basen == "ubywa":
            sheet = bpy.data.objects["tafla"]
            glow = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT" and o.get("basen")]
            def level(k):
                sheet.location.z = world.POOL_LEVELS[k]
                for li, power in glow:  # nad pełnym basenem światło robiłoby plamy na wodzie
                    li.energy = power * max(0.0, (k - 4) / 3)
                for o in bpy.data.objects:
                    if o.get("basen") == "krata":  # krata wyłania się spod wody
                        o.hide_render = False
            frames(s, "basen", world.CAMERAS["basen"], a.out, len(world.POOL_LEVELS), level)
            return
        for name in a.cams.split(","):
            take(s, name, world.CAMERAS[name], a.out, {"krata": "_sucho", "otwarta": "_krata"}[a.basen], a.skin)
        return
    if a.lina:
        for o in bpy.data.objects:
            if o.get("lina"):
                o.hide_render = False
        for name in a.cams.split(","):
            take(s, name, world.CAMERAS[name], a.out, "_lina", a.skin)
        return
    if a.lancuch:
        parts = {k: [o for o in bpy.data.objects if o.get("lancuch") == k] for k in ("caly", "przeciety")}
        for o in parts["caly"] + parts["przeciety"]:
            o.hide_render = o["lancuch"] == "caly"
        for name in a.cams.split(","):
            take(s, name, world.CAMERAS[name], a.out, "_otwarte", a.skin)
        return
    if a.wylom:
        for event in ("letter", "hand"):
            world.rotten_cross(event)
        bpy.context.view_layer.update()
        whole, broken = ([o for o in bpy.data.objects if o.get("ratusz") == k] for k in ("cale", "wylamane"))
        def swap(done):
            for o in whole + broken:
                o.hide_render = (o in whole) == done
        s.cycles.samples, seen = 1, []
        for name in (a.cams.split(",") if a.cams else list(world.CAMERAS)):
            c = world.CAMERAS[name]
            q = cam_matrix(c).inverted() @ (sum((o.matrix_world @ Vector(o.bound_box[0]) for o in whole), Vector()) / len(whole))
            if not -60 < q.z < -.3 or abs(q.x / q.z) > 1.1:
                continue
            aim(s, c)
            shots = []
            for done in (False, True):
                swap(done)
                shots.append(shoot(s, "/tmp/%s_%d_probka.exr" % (name, os.getpid()))[2][0])
            if (np.abs(shots[0] - shots[1]).max(-1) > .02).mean() > .0012:
                seen.append(name)
        print("drzwi ratusza widać w:", seen, flush=True)
        s.cycles.samples = a.samples
        swap(True)
        for name in seen:
            take(s, name, world.CAMERAS[name], a.out, "_wylom", a.skin)
        return
    for name in (a.cams.split(",") if a.cams else list(world.CAMERAS)):
        if name in world.CAMERAS:
            take(s, name, world.CAMERAS[name], a.out, "_dzien" if a.dzien else "", a.skin)


if __name__ == "__main__":
    main()
