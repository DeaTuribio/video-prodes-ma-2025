from common import *
from geodata import *
import sys, numpy as np, geopandas as gpd

DUR = 15.0
G = gpd.read_file('../dados/Prodes2025.gpkg')
G = G[['main_class', 'area_km', 'geometry']].copy()
CEN = G.geometry.representative_point()
CX_, CY_ = CEN.x.values, CEN.y.values
AREA = G.area_km.values
# radius in degrees of an equal-area circle
RDEG = np.sqrt(AREA / math.pi) / 111.0
# polygon rings for close-up
RINGS = []
for geom in G.geometry:
    rs = []
    for p in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
        rs.append(np.asarray(p.exterior.coords))
        for h in p.interiors: rs.append(np.asarray(h.coords))
    RINGS.append(rs)
BX = np.array([g.bounds for g in G.geometry])

if VERT:
    V1 = View(-45.0, -17.6, 33.0, 540, 640)
    V2 = View(-40.9, -16.0, 90.0, 540, 640)
    V3 = View(-41.85, -15.50, 4200.0, 540, 640)
    CLIP = (0, 160, 1080, 960)
    LY = dict(ov=1185, cnt=1272, cs=86, sub=1318, var=1362, low=1400, top3=1448, bar0=1466, bstep=45, bh=34, bx=80, bw=560, sb=(80, 1090), det=(80, 215), foot=(540, 1632, 'center'))
else:
    V1 = View(-45.0, -17.6, 36.5, 600, 560)
    V2 = View(-40.9, -16.0, 95.0, 600, 560)
    V3 = View(-41.85, -15.50, 4600.0, 560, 560)
    CLIP = (0, 0, 1080, 1080)
    LY = dict(ov=205, cnt=330, cs=96, sub=385, var=440, low=480, top3=600, bar0=640, bstep=92, bh=40, bx=1130, bw=470, sb=(80, 1000), det=(80, 120), foot=(1130, 1045, 'left'))
rng = np.random.default_rng(9)
order = np.argsort(-CY_ + rng.normal(0, 2.5, len(CY_)))
rank = np.empty(len(CY_)); rank[order] = np.linspace(0, 1, len(CY_))
STATES = [('MG', 194.00, 48.21), ('BA', 105.95, 26.33), ('SC', 22.45, 5.58)]
RX = 1130

def logview(a, b, k):
    """zoom from view a to b with log-interpolated scale, keeping motion smooth"""
    s = math.exp(lerp(math.log(a.s), math.log(b.s), k))
    w = (s - a.s) / (b.s - a.s) if b.s != a.s else k
    return View(lerp(a.clon, b.clon, w), lerp(a.clat, b.clat, w), s, lerp(a.cx, b.cx, k), lerp(a.cy, b.cy, k))

def view(t):
    k2 = ease(prog(t, 10.0, 12.6))
    if k2 > 0: return logview(V2, V3, k2)
    return logview(V1, V2, ease(prog(t, 5.2, 7.4)))

def base(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    v = view(t)
    c.save(); c.rectangle(*CLIP); c.clip()
    pf = eout(prog(t, 0.0, 0.9))
    path_geom(c, v); setc(c, DEEP, A * pf); c.fill_preserve()
    c.set_line_width(1.6); setc(c, LEAF, 0.7 * A * pf); c.stroke()
    pp = prog(t, 0.9, 4.6)
    if pp > 0:
        # polygon mode weight (close-up)
        wpoly = clamp((math.log(v.s) - math.log(900)) / (math.log(2500) - math.log(900)))
        x, y = v.xy(CX_, CY_)
        r = np.maximum(1.15, RDEG * v.s * 1.0)
        vis = (rank <= pp) & (x > -50) & (x < CLIP[2] + 50) & (y > CLIP[1] - 50) & (y < CLIP[1] + CLIP[3] + 50)
        if wpoly < 1:
            c.set_source_rgba(1.0, 0.27, 0.27, 0.95 * A * (1 - wpoly))
            for xi, yi, ri in zip(x[vis], y[vis], r[vis]):
                c.new_sub_path(); c.arc(xi, yi, ri, 0, 2 * math.pi)
            c.fill()
        if wpoly > 0:
            # bbox cull in lon/lat
            lon0 = v.clon - (v.cx + 60) / (COSL * v.s); lon1 = v.clon + (1140 - v.cx) / (COSL * v.s)
            lat1 = v.clat + (v.cy + 60) / v.s; lat0 = v.clat - (H + 60 - v.cy) / v.s
            idx = np.where((BX[:, 2] > lon0) & (BX[:, 0] < lon1) & (BX[:, 3] > lat0) & (BX[:, 1] < lat1))[0]
            for i in idx:
                for ring in RINGS[i]:
                    xs, ys = v.xy(ring[:, 0], ring[:, 1])
                    c.move_to(xs[0], ys[0])
                    for a_, b_ in zip(xs[1:], ys[1:]): c.line_to(a_, b_)
                    c.close_path()
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            c.set_source_rgba(0.90, 0.22, 0.23, 0.55 * A * wpoly); c.fill_preserve()
            c.set_line_width(1.6); c.set_source_rgba(1.0, 0.45, 0.42, A * wpoly); c.stroke()
            c.set_fill_rule(cairo.FILL_RULE_WINDING)
    # hotspot rings at regional zoom
    ph = env(t, 7.0, 9.8, None)
    if ph > 0:
        for lon, lat, rr in [(-39.4, -14.0, 1.0), (-41.9, -16.9, 1.35)]:
            x, y = v.xy(lon, lat)
            c.arc(x, y, rr * v.s * eout(prog(t, 7.0, 7.8)), 0, 2 * math.pi)
            c.set_line_width(2.5); c.set_dash([8, 6]); setc(c, WHITE, 0.8 * A * ph); c.stroke(); c.set_dash([])
    # scale bar in close-up
    psb = prog(v.s, 2500, 4500) * A
    if psb > 0:
        km = 2.0; L = km / 111.0 * COSL * v.s
        x0, y0 = LY['sb']
        setc(c, WHITE, psb); c.rectangle(x0, y0, L, 6); c.fill()
        text(c, '2 km', x0 + L / 2, y0 - 12, 20, WHITE, psb, 'semi', 'center')
    c.restore()
    pc = ease(prog(t, 0.9, 4.6))
    text(c, fmt_br(402.37 * pc) + ' km²', LY['bx'], LY['cnt'], LY['cs'], RED, A * eout(prog(t, 0.6, 1.2)), 'black')
    for k, (uf, km, pct) in enumerate(STATES):
        t0 = 8.0 + 0.35 * k
        p = eout(prog(t, t0, t0 + 0.8))
        if p <= 0: continue
        y = LY['bar0'] + k * LY['bstep']; bh = LY['bh']; RX_ = LY['bx']
        text(c, uf, RX_, y + bh * 0.75, 30 if not VERT else 26, WHITE, A * p, 'bold')
        wmax = LY['bw']
        setc(c, GRID, A * p); rrect(c, RX_ + 70, y, wmax, bh, 6); c.fill()
        setc(c, RED, A * p); rrect(c, RX_ + 70, y, max(12, wmax * km / 194.0 * p), bh, 6); c.fill()
        text(c, fmt_br(km * p) + ' km²', RX_ + 70 + wmax + 20, y + bh * 0.72, 24 if not VERT else 22, WHITE, A * p, 'semi')

def txt(c, t):
    RX_ = LY['bx']; fs = 24 if VERT else 26
    text_in(c, 'RESULTADO PRODES MATA ATLÂNTICA 2025', RX_, LY['ov'], 22, t, 0.4, LEAF, 'semi', dur=DUR)
    text_in(c, 'de supressão da vegetação nativa', RX_, LY['sub'], 28 if VERT else 30, t, 1.2, WHITE, 'semi', dur=DUR)
    text_in(c, '−15,32% em relação a 2024 (475,18 km²)', RX_, LY['var'], fs, t, 4.0, MUTED, dur=DUR)
    text_in(c, 'Menor valor da série histórica, iniciada em 2001', RX_, LY['low'], fs, t, 4.3, LEAF, 'semi', dur=DUR)
    text_in(c, 'MG, BA e SC concentram 80,13% do total', RX_, LY['top3'], fs, t, 7.8, WHITE, 'semi', dur=DUR)
    v = view(t)
    x, y = v.xy(-39.4, -14.0)
    text_in(c, 'centro-sul da Bahia', x + 105, y - 30, 24, t, 7.6, WHITE, 'semi', dur=DUR, t1=9.8)
    x, y = v.xy(-41.9, -16.9)
    text_in(c, 'nordeste de', x - 1.35 * v.s - 24, y - 4, 24, t, 7.8, WHITE, 'semi', align='right', dur=DUR, t1=9.8)
    text_in(c, 'Minas Gerais', x - 1.35 * v.s - 24, y + 26, 24, t, 7.8, WHITE, 'semi', align='right', dur=DUR, t1=9.8)
    text_in(c, 'Polígonos do incremento 2025, em detalhe', *LY['det'], 26, t, 12.4, WHITE, 'semi', dur=DUR)
    text_in(c, 'Dados: Prodes Mata Atlântica 2025 (INPE) · limite do bioma: IBGE (2019)', LY['foot'][0], LY['foot'][1], 16, t, 1.0, MUTED, align=LY['foot'][2], dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [4.0, 8.5, 11.2, 14.0]: still('s5', tt, base, txt)
    else:
        render('s5', DUR, base, txt)
