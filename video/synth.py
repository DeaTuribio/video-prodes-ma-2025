"""Synthetic Sentinel-2-like true colour patches (illustrative only)."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

rng = np.random.default_rng(7)
N = 256

def fractal(n, seed, octaves=5, base=4):
    r = np.random.default_rng(seed)
    out = np.zeros((n, n))
    amp = 1.0; tot = 0
    for o in range(octaves):
        k = base * 2 ** o
        g = r.random((k + 1, k + 1))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
        out += amp * (np.asarray(im) / 255.0); tot += amp; amp *= 0.5
    return out / tot

# land-use layout (static): 0 forest, 1 pasture, 2 crop, 3 water
def layout():
    lu = np.zeros((N, N), np.uint8)
    img = Image.new('L', (N, N), 0); d = ImageDraw.Draw(img)
    # pasture region west + south
    d.polygon([(0, 0), (70, 0), (95, 60), (60, 140), (85, 256), (0, 256)], fill=1)
    d.polygon([(0, 200), (256, 215), (256, 256), (0, 256)], fill=1)
    # crop fields (rectangles) NE
    for (x, y, w, h) in [(185, 10, 60, 45), (190, 60, 55, 40), (150, 15, 30, 50)]:
        d.rectangle([x, y, x + w, y + h], fill=2)
    # river
    d.line([(256, 120), (210, 140), (170, 175), (120, 190), (60, 230), (0, 236)], fill=3, width=5)
    lu = np.asarray(img).copy()
    return lu

LU = layout()
# clearing polygon (appears late) inside forest
CLEAR = np.asarray(_ := (lambda: (lambda im, d: (d.polygon([(118, 70), (168, 62), (176, 110), (150, 128), (112, 118)], fill=1), im)[1])(
    *(lambda im: (im, ImageDraw.Draw(im)))(Image.new('L', (N, N), 0))))()) > 0
PIXEL = (145, 95)  # (x, y) sample pixel inside clearing

def slice_img(i, n_slices=9):
    """i: 0..8 (jul/2021 .. jul/2025, 6-month steps). jul = dry season, jan = wet"""
    wet = (i % 2 == 1)
    tex = fractal(N, 11, 6, 6); tex2 = fractal(N, 12 + i, 4, 8)
    img = np.zeros((N, N, 3))
    forest = np.stack([0.10 + 0.08 * tex, 0.26 + 0.14 * tex, 0.12 + 0.07 * tex], -1)
    crown = fractal(N, 31, 3, 64)
    forest *= (0.75 + 0.5 * crown)[..., None]
    if wet:
        pasture = np.stack([0.42 + 0.1 * tex2, 0.55 + 0.1 * tex2, 0.28 + 0.06 * tex2], -1)
    else:
        pasture = np.stack([0.66 + 0.1 * tex2, 0.62 + 0.08 * tex2, 0.45 + 0.06 * tex2], -1)
    crop_phase = (i % 4)
    cropc = [(0.36, 0.55, 0.25), (0.70, 0.55, 0.40), (0.30, 0.50, 0.22), (0.78, 0.68, 0.52)][crop_phase]
    crop = np.stack([np.full((N, N), cropc[k]) for k in range(3)], -1) * (0.9 + 0.2 * tex2[..., None])
    water = np.stack([0.08 + 0 * tex, 0.16 + 0 * tex, 0.22 + 0 * tex], -1)
    img[:] = forest
    img[LU == 1] = pasture[LU == 1]
    img[LU == 2] = crop[LU == 2]
    img[LU == 3] = water[LU == 3]
    if i >= 7:  # clearing appears (jan/2025 onwards)
        soil = np.stack([0.72 + 0.1 * tex2, 0.52 + 0.08 * tex2, 0.40 + 0.06 * tex2], -1)
        if i == 7:  # partially burnt / fresh cut
            soil = soil * 0.8 + np.array([0.05, 0.0, -0.02])
        img[CLEAR] = soil[CLEAR]
    if i == 3:  # cloud
        cl = fractal(N, 77, 5, 3)
        m = np.clip((cl - 0.52) * 4, 0, 1)[..., None]
        img = img * (1 - m) + 0.95 * m
    img = np.clip(img * 1.08, 0, 1)
    return (img * 255).astype(np.uint8)

def ndvi_series():
    # NDVI for the sample pixel, per slice (forest -> cleared)
    return [0.86, 0.89, 0.85, 0.88, 0.84, 0.88, 0.85, 0.31, 0.22]

DATES = ['jul/21', 'jan/22', 'jul/22', 'jan/23', 'jul/23', 'jan/24', 'jul/24', 'jan/25', 'jul/25']

if __name__ == '__main__':
    ims = [slice_img(i) for i in range(9)]
    Image.fromarray(np.concatenate(ims, 1)).save('synth_preview.png')
