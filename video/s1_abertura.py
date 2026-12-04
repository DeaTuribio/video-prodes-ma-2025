from common import *
from geodata import *
import numpy as np, sys
from shapely.geometry import box as sbox

DUR = 8.5
VIEW = View(-45.0, -17.6, 27.0, 540, 1040) if VERT else View(-45.0, -17.6, 37.5, 1330, 545)

# schematic tile grid (~BDC small, ~1 degree) and 18 regional groups
tiles = []
T = 1.0
for lon in np.arange(-56, -34, T):
    for lat in np.arange(-31, -4, T):
        b = sbox(lon, lat, lon + T, lat + T)
        if b.intersects(MA):
            inter = b.intersection(MA).area
            if inter > 0.04: tiles.append((lon, lat))
tiles = np.array(tiles)
cent = tiles + T / 2
# k-means into 18 regions
rng = np.random.default_rng(3)
k = 18
C = cent[rng.choice(len(cent), k, replace=False)]
for _ in range(60):
    d = ((cent[:, None] - C[None]) ** 2).sum(-1); lab = d.argmin(1)
    C = np.array([cent[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
# order regions north->south for colours
order = np.argsort(-C[:, 1]); rank = np.empty(k, int); rank[order] = np.arange(k)
PAL = ['#2E7D5B', '#5FA36A', '#8CCB7E', '#B9D97A', '#4FA3A5', '#2F6F8F', '#7FB7C9', '#3E8E5E',
       '#A3C76B', '#6DBE9B', '#C7DE8F', '#3B9C8A', '#5C8F4A', '#93C5A8', '#4C7FA8', '#79A85A', '#2C8C74', '#B0CF9A']
PAL = [hexc(p) for p in PAL]
# reveal order: sweep from NE to SW
sweep = -(cent[:, 1] * 1.0 + cent[:, 0] * 0.6)
sweep = (sweep - sweep.min()) / (sweep.max() - sweep.min())
jit = np.random.default_rng(5).random(len(cent)) * 0.08

def base(c, t):
    bg(c)
    logo_card(c, *((305, 225) if VERT else (150, 190)), 104, env(t, 0.2, None, DUR, 0.6), (1 - eout(prog(t, 0.2, 0.9))) * 16)
    a_all = 1 - ease(prog(t, DUR - 0.5, DUR))
    # biome fill
    pf = eout(prog(t, 0.6, 2.0))
    path_geom(c, VIEW); setc(c, DEEP, 0.95 * pf * a_all); c.fill()
    # outline draw-on (approximated with growing alpha + dash)
    po = prog(t, 0.0, 1.8)
    path_geom(c, VIEW)
    c.set_line_width(2.2); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if po < 1:
        c.set_dash([po * 9000 + 1, 9000])
    setc(c, LEAF, 0.9 * a_all); c.stroke(); c.set_dash([])
    # tiles
    pc = ease(prog(t, 4.2, 5.4))  # colourise
    s = VIEW.s * T
    c.save(); path_geom(c, VIEW); c.clip()
    for i, (lon, lat) in enumerate(tiles):
        p = eout(prog(t, 1.6 + 2.2 * (sweep[i] + jit[i]) / 1.08, 1.6 + 2.2 * (sweep[i] + jit[i]) / 1.08 + 0.35))
        if p <= 0: continue
        x, y = VIEW.xy(lon, lat + T)
        col = PAL[rank[lab[i]]]
        setc(c, col, 0.55 * pc * p * a_all)
        c.rectangle(x, y, s * COSL, s); c.fill()
    c.restore()
    for i, (lon, lat) in enumerate(tiles):
        p = eout(prog(t, 1.6 + 2.2 * (sweep[i] + jit[i]) / 1.08, 1.6 + 2.2 * (sweep[i] + jit[i]) / 1.08 + 0.35))
        if p <= 0: continue
        x, y = VIEW.xy(lon, lat + T)
        sc = 0.6 + 0.4 * p
        w = s * COSL * sc; h = s * sc
        cx_, cy_ = x + s * COSL / 2, y + s / 2
        c.rectangle(cx_ - w / 2, cy_ - h / 2, w, h)
        c.set_line_width(1.0); setc(c, LEAF if pc < 0.5 else WHITE, (0.55 - 0.25 * pc) * p * a_all); c.stroke()

def txt(c, t):
    if VERT:
        x, Y = 80, dict(t1=440, t2=530, s1=592, s2=634, ln=668, n18=1500, m1=1462, m2=1500, fn=1548, fx=540)
    else:
        x, Y = 150, dict(t1=400, t2=495, s1=565, s2=607, ln=650, n18=790, m1=748, m2=786, fn=1040, fx=1330)
    text_in(c, 'Prodes', x, Y['t1'], 92, t, 0.5, WHITE, 'black', dur=DUR)
    text_in(c, 'Mata Atlântica 2025', x, Y['t2'], 74, t, 0.7, LEAF, 'black', dur=DUR)
    text_in(c, 'Séries temporais e inteligência artificial', x, Y['s1'], 30, t, 1.1, WHITE, 'light', dur=DUR)
    text_in(c, 'na semiautomatização do mapeamento', x, Y['s2'], 30, t, 1.2, WHITE, 'light', dur=DUR)
    a = env(t, 1.0, None, DUR)
    setc(c, LEAF, a); c.rectangle(x, Y['ln'], 90 * eout(prog(t, 1.0, 1.8)), 4); c.fill()
    text_in(c, '18', x, Y['n18'], 96, t, 4.3, LEAF, 'black', dur=DUR)
    text_in(c, 'modelos regionais de classificação', x + 135, Y['m1'], 28, t, 4.5, WHITE, 'semi', dur=DUR)
    text_in(c, 'em toda a extensão continental do bioma', x + 135, Y['m2'], 28, t, 4.6, MUTED, 'regular', dur=DUR)
    text_in(c, 'Grade de tiles BDC · esquema ilustrativo', Y['fx'], Y['fn'], 18, t, 2.5, MUTED, 'regular', align='center', dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [1.0, 3.0, 6.5]: still('s1', tt, base, txt)
    else:
        render('s1', DUR, base, txt)
