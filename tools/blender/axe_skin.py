"""Dokładniejsza tekstura siekiery do widoku z oczu Marka. W atlasie bohatera ma ona 36 na 36 pikseli i z bliska widać same paski.
    python tools/blender/axe_skin.py
Układ jest ten sam co w figure.axe(): u góry kuta stal z ostrzem przy krawędzi, niżej drewno wzdłuż trzonka."""
import os
import numpy as np
from PIL import Image

W, H = 256, 192
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "siekiera.png")


def clouds(rng, w, h, cells):
    """Gładki szum o podanej liczbie komórek w poziomie i w pionie."""
    out, k = np.zeros((h, w)), 1.0
    for i in range(3):
        small = Image.fromarray(rng.random((cells[1] * 2 ** i, cells[0] * 2 ** i)).astype(np.float32))
        out += k * np.asarray(small.resize((w, h), Image.BICUBIC))
        k *= .5
    return (out - out.min()) / np.ptp(out)


def main():
    rng = np.random.default_rng(33)
    im = np.zeros((H, W, 3))
    cut = round(H * 25.7 / 48)
    y, x = np.mgrid[0:cut, 0:W]
    forged, pits = clouds(rng, W, cut, (7, 5)), clouds(rng, W, cut, (26, 16))
    steel = np.array([66, 64, 65]) * (.62 + .60 * forged + .22 * pits)[..., None]
    rust = np.clip((clouds(rng, W, cut, (6, 4)) * .7 + pits * .5 - .62) * 5, 0, 1)[..., None]
    steel = steel * (1 - .8 * rust) + np.array([84, 46, 28]) * (.6 + .6 * pits)[..., None] * .8 * rust
    edge = 26 + 5 * clouds(rng, W, 1, (9, 1)) + 1.5 * rng.random((1, W))  # szlif zachodzi na kutą stal nierówno
    honed = np.clip((edge - y) / 5, 0, 1)[..., None]
    steel = steel * (1 - honed) + (np.array([150, 152, 154]) * (.88 + .08 * rng.random((1, W)) + .12 * forged)[..., None]) * honed
    for a in rng.integers(0, W, 22):  # rysy po ostrzeniu i szczerby
        steel[:rng.integers(2, 20), a] *= .72
    im[:cut] = steel * (1 - .35 * np.clip((y - cut + 14) / 14, 0, 1))[..., None]
    y, x = np.mgrid[0:H - cut, 0:W]
    bend = 5 * np.sin(x / W * 5.0) + 7 * clouds(rng, W, H - cut, (4, 2))
    fibre = clouds(rng, W, H - cut, (3, 30))
    ring = .5 + .5 * np.sin((y + bend) * .42)
    wood = np.array([104, 82, 60]) * (.58 + .30 * fibre + .22 * ring)[..., None]
    for _ in range(9):  # pęknięcia wzdłuż słojów
        r, a, n = rng.integers(0, H - cut), rng.integers(0, W - 40), rng.integers(18, 60)
        wood[r, a:a + n] *= .66
    worn = clouds(rng, W, H - cut, (8, 5))
    wood *= (1 - .45 * np.clip((70 - x) / 40, 0, 1) * (.6 + .4 * worn))[..., None]  # dół ściemniał od rąk
    wood *= (1 - .55 * np.clip((x - 205) / 30, 0, 1) * (.5 + .5 * worn))[..., None]  # a góra od smaru i krwi
    im[cut:] = wood
    im += rng.normal(0, 3, (H, W, 1))
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(OUT)


if __name__ == "__main__":
    main()
