"""Obraz do ekranu tytułowego w 640x480: bohater na końcu pomostu patrzy na solny krzyż na wyspie.

    python title.py [--preview] [--out KATALOG]

Zapisuje assets/ui/menu.png (noc), menu_ciemne.png (z przygaszoną latarnią), menu_blysk.png (błyskawica,
w której widać, kto stoi na wyspie) i menu_maska.png (R: woda, G: niebo, B: jak gęsta jest mgła).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter

import kit
import render
import world

MODELS = os.path.join(render.ROOT, "assets", "models")
EYE, AT, FOV = (566, 671.5, 1.75), (330, 769, 5.0), 41
HERO, LAMP = (523, 678.0), (516.5, 681.6)
# (model, gdzie, obrót względem mola, wysokość stóp): jedni czekają na wyspie, inni stoją po pas w wodzie
DEAD = [("zombie", (352, 728), 10, 0), ("zombie3", (349, 764), 15, 0), ("zombie5", (344, 778), 40, 0), ("butcher", (356, 750), 5, 0),
        ("zombie2", (484, 712), -12, -2.35), ("zombie4", (470, 727), 14, -2.3), ("zombie", (461, 715), 8, -2.4), ("zombie5", (452, 742), 20, -2.3)]
MOON_AT = (-.93, -.255, .30)  # skąd świeci księżyc na tym obrazie: zza krzyża


def figure(model, at, yaw, anim, frame, z=0.0, weapon=""):
    """Postać z gry w wybranej klatce animacji. Zwraca jej siatki."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, model + ".glb"))
    new = [o for o in bpy.data.objects if o not in old]
    rig = next(o for o in new if o.type == "ARMATURE")
    act = None
    for tr in rig.animation_data.nla_tracks:
        tr.mute = tr.name.split(".")[0] != anim
        if not tr.mute:
            act = tr.strips[0].action
            tr.mute = True
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]
    im = bpy.data.images.load(os.path.join(MODELS, model + ".png"))
    im.colorspace_settings.name = "sRGB"
    m = bpy.data.materials.new(model)
    m.use_nodes = True
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = im
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = .75
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    shown = []
    for o in new:
        if o.type != "MESH":
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
        first = o.name.split(".")[0].split("_")[0]
        o.hide_render = o.name.startswith("stump") or o.name.startswith("Ico") or first in ("revolver", "knife", "pipe", "axe", "shotgun", "rifle") and first != weapon
        if not o.hide_render:
            shown.append(o)
    root = rig
    while root.parent:
        root = root.parent
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, math.radians(yaw))
    root.location = (world.X(at[0]), world.Y(at[1]), z)
    bpy.context.scene.frame_set(frame)
    return shown


def fbm(h, w, cell, seed, octs=5):
    rng, out, amp = np.random.default_rng(seed), np.zeros((h, w), np.float32), 0.0
    for o in range(octs):
        c = cell / 2 ** o
        g = (rng.random((int(h / c * 2) + 4, int(w / c) + 4)) * 255).astype(np.uint8)
        out += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32) / 255 / 2 ** o
        amp += 1 / 2 ** o
    return out / amp


def bolt(h, w):
    """Błyskawica: łamana dzielona na coraz krótsze odcinki, z odnogami."""
    rng, im = np.random.default_rng(11), Image.new("L", (w * 2, h * 2))
    d = ImageDraw.Draw(im)

    def strike(a, b, width, depth):
        pts = [np.array(a, float), np.array(b, float)]
        for k in range(6):
            pts = [q for p, n in zip(pts, pts[1:]) for q in (p, (p + n) / 2 + rng.normal(0, .11, 2) * np.linalg.norm(n - p))] + [pts[-1]]
        d.line([tuple(p) for p in pts], fill=255, width=width)
        if depth:
            for i in rng.integers(10, 50, 3):
                strike(pts[i], pts[i] + np.array([rng.uniform(-.13, .13) * w * 2, rng.uniform(.10, .24) * h * 2]), max(1, width - 2), depth - 1)
    strike((w * .84, -10), (w * .62, h * 1.18), max(2, w // 160), 1)
    core = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
    glow = np.asarray(im.filter(ImageFilter.GaussianBlur(w / 28)).resize((w, h)), np.float32) / 255
    return core * 2.5 + glow * 2.2


def develop(rgb, z, cam, lit, flash):
    """Mgła, niebo z poświatą księżyca, blask latarni i wywołanie obrazu."""
    h, w = z.shape
    sky = z > render.FAR * .9
    f = np.where(sky, 1.0, 1 - np.exp(-np.maximum(z - 7, 0) * (.012 if flash else .020)))[..., None]
    k = .5 * h / math.tan(math.radians(FOV) / 2)
    inv = cam.inverted()
    X, Y = np.meshgrid(np.arange(w), np.arange(h))

    def spot(p):
        q = inv @ Vector(p)
        return w / 2 + q.x / -q.z * k, h / 2 - q.y / -q.z * k, -q.z
    mx, my, _ = spot(cam.translation + Vector(MOON_AT) * 100)
    low = np.clip(Y / h / .62, 0, 1)
    halo = np.exp(-np.hypot(X - mx, (Y - my) * 1.15) / (.30 * h))
    clouds = fbm(h, w, .55 * h, 3)
    if flash:
        s = .035 + .42 * np.clip(clouds * 1.7 - .55, 0, 1) ** 1.4 + .30 * halo + bolt(h, w)
        col = s[..., None] * np.array([.42, .52, .74], np.float32)
        mist = np.array([.05, .068, .10], np.float32) * np.ones((h, w, 1), np.float32)
    else:
        s = .006 + .016 * low + .050 * halo
        col = s[..., None] * np.array([.52, .80, 1.0], np.float32)
        mist = (.018 + .030 * halo)[..., None] * np.array([.55, .82, 1.0], np.float32)
    out = rgb * (1 - f) + np.where(sky[..., None], col, mist) * f
    if lit:
        for l in kit.LIGHTS:
            x, y, d = spot(l["pos"])
            if d < .6 or d > 60 or not (-80 < x < w + 80 and -80 < y < h + 80):
                continue
            r2 = (X - x) ** 2 + (Y - y) ** 2
            a = .085 * math.exp(-d * .012) * (l["power"] / 260) ** .5
            g = a * np.exp(-r2 / (2 * max(8, .42 * k / d) ** 2)) + a * .34 * np.exp(-np.sqrt(r2) / max(30, 1.9 * k / d))
            out = out + g[..., None].astype(np.float32) * np.array(l["color"], np.float32)
    x = render.tonemap(out)
    blur = np.asarray(Image.fromarray((x * 255).astype(np.uint8)).resize((w // 2, h // 2), Image.BOX).resize((w, h), Image.BILINEAR), np.float32) / 255
    return Image.fromarray((np.clip(x + .3 * (x - blur), 0, 1) * 255 + .5).astype(np.uint8))


def main():
    small = "--preview" in sys.argv
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(render.ROOT, "assets", "ui")
    w, h, ss = (400, 300, 1) if small else (640, 480, 2)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world.build()
    kit.lantern_post(world.X(LAMP[0]), world.Y(LAMP[1]), True, power=150, rot=math.radians(90))
    look = Vector((world.X(326) - world.X(HERO[0]), world.Y(745) - world.Y(HERO[1]), 0))
    figure("hero", HERO, math.degrees(math.atan2(look.x, -look.y)), "idle", 10, world.PIER_Z if hasattr(world, "PIER_Z") else 0.0, "revolver")
    dead = []
    for i, (m, at, yaw, z) in enumerate(DEAD):
        dead += figure(m, at, 90 + yaw, "idle", 12 + 9 * i, z)
    bpy.data.objects["moon"].rotation_euler = Vector(MOON_AT).to_track_quat("Z", "Y").to_euler()
    bpy.context.view_layer.update()
    render.W, render.H, render.SS = w, h, ss
    s = render.setup(20 if small else 48)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    m = render.cam_matrix(dict(pos=(world.X(EYE[0]), world.Y(EYE[1]), EYE[2]), at=(world.X(AT[0]), world.Y(AT[1]), AT[2]), fov=FOV))
    cam.matrix_world = m
    cam.data.sensor_fit, cam.data.angle_y, cam.data.clip_end = "VERTICAL", math.radians(FOV), 400
    moon = bpy.data.lights["moon"]
    near = [l for l in bpy.data.objects if l.type == "LIGHT" and l.data.type == "POINT" and (l.location - Vector((world.X(LAMP[0]), world.Y(LAMP[1]), 2.3))).length < 1.5]
    fill = kit.lamp((world.X(548), world.Y(664), 3.4), (.5, .65, 1), 26, 1.2, export=False)
    os.makedirs(out, exist_ok=True)
    for name in ("menu", "menu_ciemne", "menu_blysk"):
        flash = name == "menu_blysk"
        moon.energy = 7.0 if flash else 1.0
        for o in dead:
            o.hide_render = not flash
        for o in near:
            o.hide_render = name == "menu_ciemne"
        rgb, z = render.shoot(s, "/tmp/%s.exr" % name)
        rgb, z = rgb.reshape(h, ss, w, ss, 3).mean((1, 3)), z.reshape(h, ss, w, ss).min((1, 3))
        develop(rgb, z, m, name != "menu_ciemne", flash).save(os.path.join(out, name + ".png"))
        if name == "menu":
            v, u = np.mgrid[0:h, 0:w]
            k = .5 * h / math.tan(math.radians(FOV) / 2)
            ray = np.stack([(u - w / 2 + .5) / k, -(v - h / 2 + .5) / k, -np.ones((h, w))], -1) @ np.array(m.to_3x3()).T
            height = m.translation.z + ray[..., 2] * z
            sky = z > render.FAR * .9
            water = (height < -1.2) & ~sky
            mist = 1 - np.exp(-np.maximum(z - 5, 0) * .05)
            Image.fromarray((np.stack([water, sky, mist], -1) * 255).astype(np.uint8)).save(os.path.join(out, "menu_maska.png"))
    print("gotowe", flush=True)


main()
