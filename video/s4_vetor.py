from common import *
import sys, numpy as np, synth
from PIL import Image, ImageDraw, ImageFilter
from rasterio import features
from shapely.geometry import shape

DUR = 12.5
GW, GH = 48, 36
rng = np.random.default_rng(21)
# designed clean classification
base_n = synth.fractal(GW * 4, 5, 4, 3)[::4, ::4][:GH, :GW]
clean = np.where(base_n > 0.5, 0, 1).astype(np.uint8)   # 0 forest, 1 pasture
im = Image.fromarray(clean); d = ImageDraw.Draw(im)
d.rectangle([34, 2, 44, 9], fill=2); d.rectangle([36, 11, 46, 16], fill=2)
d.line([(0, 30), (12, 27), (24, 29), (36, 24), (47, 25)], fill=3, width=2)
# target classes: 4 desmatamento, 5 residuo, 6 queimada
d.polygon([(8, 6), (16, 5), (18, 12), (11, 14), (7, 11)], fill=4)
d.polygon([(22, 15), (30, 14), (31, 21), (24, 22)], fill=4)
d.polygon([(38, 19), (43, 19), (44, 22), (39, 23)], fill=4)
d.rectangle([3, 19, 7, 23], fill=5)
d.polygon([(26, 4), (30, 3), (31, 8), (27, 9)], fill=6)
d.rectangle([16, 24, 17, 25], fill=4)   # tiny (<1 ha)
d.rectangle([44, 4, 45, 4], fill=4)     # tiny
d.rectangle([33, 30, 34, 31], fill=5)   # tiny
clean = np.asarray(im).copy()
noisy = clean.copy()
mask = rng.random(clean.shape) < 0.16
noisy[mask] = rng.integers(0, 7, mask.sum())
COLS = [(0.18, 0.49, 0.29), (0.79, 0.70, 0.42), (0.55, 0.80, 0.49), (0.30, 0.50, 0.66),
        (0.90, 0.22, 0.23), (0.91, 0.77, 0.42), (0.12, 0.12, 0.12)]

def to_surf(arr, dim_nontarget=0.0):
    rgb = np.zeros(arr.shape + (3,))
    for k, col in enumerate(COLS):
        cc = np.array(col)
        if k < 4 and dim_nontarget > 0:
            cc = cc * (1 - dim_nontarget) + np.array([0.09, 0.17, 0.15]) * dim_nontarget
        rgb[arr == k] = cc
    return surface_from_rgb((rgb * 255).astype(np.uint8))

S_NOISY = to_surf(noisy); S_CLEAN = to_surf(clean)
S_DIM = to_surf(clean, 1.0)
# vectors
POLYS = []
for geom, val in features.shapes(clean.astype(np.int32), mask=clean >= 4):
    g = shape(geom)
    POLYS.append((g, int(val), g.area < 6))
PX0, PY0, CELL = (108, 420, 18.0) if VERT else (150, 330, 12.5)

def draw_raster(c, surf, a):
    c.save(); c.translate(PX0, PY0); c.scale(CELL, CELL)
    c.set_source_surface(surf, 0, 0); c.get_source().set_filter(cairo.FILTER_NEAREST)
    c.rectangle(0, 0, GW, GH); c.clip(); c.paint_with_alpha(a); c.restore()

def poly_path(c, g):
    for ring in [g.exterior] + list(g.interiors):
        cs = list(ring.coords)
        c.move_to(PX0 + cs[0][0] * CELL, PY0 + cs[0][1] * CELL)
        for x, y in cs[1:]: c.line_to(PX0 + x * CELL, PY0 + y * CELL)
        c.close_path()

# analyst panels
TEX_A = surface_from_rgb(np.asarray(Image.fromarray(synth.slice_img(6)).filter(ImageFilter.GaussianBlur(0.7))))
TEX_B = surface_from_rgb(np.asarray(Image.fromarray(synth.slice_img(8)).filter(ImageFilter.GaussianBlur(0.7))))
AP = 350 if VERT else 330
AX = [170, 170 + AP + 40] if VERT else [1000, 1000 + AP + 40]; AY = 1250 if VERT else 330
CLEAR_POLY = [(118, 70), (168, 62), (176, 110), (150, 128), (112, 118)]

def base(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    pin = eout(prog(t, 0.2, 1.0))
    # raster stages
    ps = ease(prog(t, 2.4, 3.8)); pd = ease(prog(t, 4.6, 5.6))
    rrect(c, PX0 - 10, PY0 - 10, GW * CELL + 20, GH * CELL + 20, 12); setc(c, hexc('#16302A'), A * pin); c.fill()
    draw_raster(c, S_NOISY, A * pin * (1 - ps))
    draw_raster(c, S_CLEAN, A * pin * ps * (1 - pd))
    draw_raster(c, S_DIM, A * pin * pd)
    # vectorization
    pv = prog(t, 6.0, 7.2)
    pr = ease(prog(t, 7.6, 8.4))  # remove tiny
    if pr > 0:
        for g, val, tiny in POLYS:
            if tiny:
                poly_path(c, g); c.set_source_rgba(0.09, 0.17, 0.15, A * pr); c.fill()
    if pv > 0:
        for k, (g, val, tiny) in enumerate(POLYS):
            a = A * (1 - pr if tiny else 1)
            if a <= 0.01: continue
            poly_path(c, g)
            c.set_line_width(3)
            col = WHITE if not tiny else hexc('#FF9F1C')
            if pv < 1: c.set_dash([pv * 400 + 0.1, 400])
            setc(c, col, a); c.stroke(); c.set_dash([])
            if tiny and t > 6.8:
                cx_, cy_ = g.centroid.x, g.centroid.y
                c.arc(PX0 + cx_ * CELL, PY0 + cy_ * CELL, 20 + 6 * math.sin(t * 6), 0, 2 * math.pi)
                c.set_line_width(2); setc(c, hexc('#FF9F1C'), a * 0.8); c.stroke()
    # analyst panels
    pa = eout(prog(t, 8.6, 9.4))
    if pa > 0:
        for k, (tex, x) in enumerate([(TEX_A, AX[0]), (TEX_B, AX[1])]):
            pk = eout(prog(t, 8.6 + 0.3 * k, 9.4 + 0.3 * k))
            c.save(); rrect(c, x, AY + (1 - pk) * 30, AP, AP, 12); c.clip()
            c.translate(x, AY + (1 - pk) * 30); c.scale(AP / synth.N, AP / synth.N)
            c.set_source_surface(tex, 0, 0); c.paint_with_alpha(A * pk); c.restore()
        # polygon on 2025
        pp = prog(t, 9.8, 10.8)
        if pp > 0:
            sc = AP / synth.N
            pts = [(AX[1] + u * sc, AY + v * sc) for u, v in CLEAR_POLY]
            c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
            c.set_line_width(3); c.set_dash([pp * 600 + 0.1, 600]); setc(c, hexc('#FFD60A'), A); c.stroke(); c.set_dash([])
        pc = eout(prog(t, 10.9, 11.4))
        if pc > 0:
            cx_, cy_ = AX[1] + AP - 40, AY + 40
            c.arc(cx_, cy_, 26 * pc, 0, 2 * math.pi); setc(c, hexc('#2E8B57'), A); c.fill()
            c.move_to(cx_ - 11, cy_); c.line_to(cx_ - 3, cy_ + 9); c.line_to(cx_ + 12, cy_ - 9)
            c.set_line_width(4.5); c.set_line_cap(cairo.LINE_CAP_ROUND); setc(c, WHITE, A * pc); c.stroke()

def txt(c, t):
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    if VERT:
        text_in(c, 'DO RASTER AO POLÍGONO', 80, 235, 22, t, 0.2, LEAF, 'semi', dur=DUR)
        text_in(c, 'Pré-classificação, vetorização', 80, 292, 44, t, 0.4, WHITE, 'bold', dur=DUR)
        text_in(c, 'e revisão humana', 80, 344, 44, t, 0.5, WHITE, 'bold', dur=DUR)
    else:
        text_in(c, 'DO RASTER AO POLÍGONO', 150, 150, 22, t, 0.2, LEAF, 'semi', dur=DUR)
        text_in(c, 'Pré-classificação, vetorização e revisão humana', 150, 205, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    # stage caption under raster
    caps = [(0.6, 2.4, 'Classificação preliminar (pixel a pixel)'), (2.6, 4.6, 'Suavização espacial: menos ruído'),
            (4.8, 6.0, 'Agrupamento em 3 classes finais'), (6.1, 7.6, 'Conversão para vetor'),
            (7.7, 9.6 if VERT else None, 'Polígonos menores que 1 ha são excluídos')]
    if VERT: caps.append((9.7, None, 'Interpretação visual tile a tile no TerraAmazon (1:50.000)'))
    for a0, a1, s in caps:
        text_in(c, s, PX0, PY0 + GH * CELL + 55, 24, t, a0, WHITE, 'semi', dur=DUR, t1=(a1 - 0.45) if a1 else None, rise=10)
    # legend
    pl = env(t, 4.8, None, DUR)
    for k, (lab, col) in enumerate([('Desmatamento', COLS[4]), ('Resíduo', COLS[5]), ('Queimada', COLS[6])]):
        x = PX0 + k * 200; y = PY0 + GH * CELL + 100
        setc(c, (*col, 1), pl); c.rectangle(x, y - 16, 18, 18); c.fill()
        if k == 2: setc(c, MUTED, pl); c.set_line_width(1); c.rectangle(x, y - 16, 18, 18); c.stroke()
        text(c, lab, x + 28, y, 20, MUTED, pl)
    text_in(c, '2024', AX[0], AY - 18, 22, t, 8.8, MUTED, 'semi', dur=DUR)
    text_in(c, '2025', AX[1], AY - 18, 22, t, 9.1, MUTED, 'semi', dur=DUR)
    if VERT: return
    text_in(c, 'Interpretação visual tile a tile no TerraAmazon (1:50.000)', AX[0], AY + AP + 55, 24, t, 9.6, WHITE, 'semi', dur=DUR)
    text_in(c, 'Analistas validam, editam, excluem ou criam polígonos;', AX[0], AY + AP + 95, 21, t, 9.9, MUTED, dur=DUR)
    text_in(c, 'auditoria interna reduz erros de omissão e comissão.', AX[0], AY + AP + 127, 21, t, 10.0, MUTED, dur=DUR)

K = 1.24
_b, _t = base, txt
def base(c, t): _b(c, t / K)
def txt(c, t): _t(c, t / K)
DUR_OUT = DUR * K

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [1.5, 7.0, 11.8]: still('s4', tt, base, txt)
    else:
        render('s4', DUR_OUT, base, txt)
