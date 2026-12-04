from common import *
import synth, numpy as np, sys
from PIL import Image, ImageFilter

DUR = 14.0
NS = 9
TEX = []
MEANC = []
for i in range(NS):
    arr = synth.slice_img(i)
    arr = np.asarray(Image.fromarray(arr).filter(ImageFilter.GaussianBlur(0.7)))
    TEX.append(surface_from_rgb(arr))
    MEANC.append(arr.reshape(-1, 3).mean(0) / 255)
NT = synth.N
NDVI = synth.ndvi_series()
PX, PY = synth.PIXEL

def proj(x, y, z, th, ph, S, cx, cy):
    xr = x * math.cos(th) - y * math.sin(th)
    yr = x * math.sin(th) + y * math.cos(th)
    return cx + S * xr, cy - S * (z * math.cos(ph) + yr * math.sin(ph))

def layer_geom(i, t):
    """returns (x_off, z, thickness) in cube units for layer i"""
    e = ease(prog(t, 3.4, 6.0))
    # compact: stacked cube of height 2
    th_c = 2.0 / NS
    z_c = -1 + th_c * i
    # exploded fan: diagonal staircase
    z_e = -1.75 + 0.44 * i
    x_e = -2.2 + 0.55 * i
    return lerp(0, x_e, e), lerp(z_c, z_e, e), lerp(th_c, 0.035, e)

def cam(t):
    th = math.radians(lerp(28, 52, ease(prog(t, 0, 3.6))) + lerp(0, -14, ease(prog(t, 3.4, 6.0))))
    ph = math.radians(32)
    if VERT:
        S = lerp(150, 88, ease(prog(t, 3.4, 6.0)))
        cx = lerp(540, 500, ease(prog(t, 3.4, 6.0)))
        cy = lerp(700, 730, ease(prog(t, 3.4, 6.0)))
    else:
        S = lerp(200, 112, ease(prog(t, 3.4, 6.0)))
        cx = lerp(760, 600, ease(prog(t, 3.4, 6.0)))
        cy = lerp(560, 660, ease(prog(t, 3.4, 6.0)))
    return th, ph, S, cx, cy

def draw_layer(c, i, t, a):
    th, ph, S, cx, cy = cam(t)
    xo, z, d = layer_geom(i, t)
    P = lambda x, y, zz: proj(x + xo, y, zz, th, ph, S, cx, cy)
    top = z + d
    # side faces (visible ones)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    mc = MEANC[i]
    for k in range(4):
        (x0, y0), (x1, y1) = corners[k], corners[(k + 1) % 4]
        nx, ny = (y1 - y0), -(x1 - x0)  # outward normal
        nyr = nx * math.sin(th) + ny * math.cos(th)
        if nyr >= 0: continue  # facing away (positive y' = away from viewer)
        shade = 0.55 if abs(nx) > 0 else 0.75
        pts = [P(x0, y0, z), P(x1, y1, z), P(x1, y1, top), P(x0, y0, top)]
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
        c.set_source_rgba(mc[0] * shade, mc[1] * shade, mc[2] * shade, a); c.fill()
    # top face: texture u->x, v->y (v=0 at y=+1 far edge)
    p00 = P(-1, 1, top); p10 = P(1, 1, top); p01 = P(-1, -1, top)
    m = cairo.Matrix((p10[0] - p00[0]) / NT, (p10[1] - p00[1]) / NT,
                     (p01[0] - p00[0]) / NT, (p01[1] - p00[1]) / NT, p00[0], p00[1])
    c.save(); c.transform(m)
    c.set_source_surface(TEX[i], 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.rectangle(0, 0, NT, NT); c.clip(); c.paint_with_alpha(a)
    c.restore()
    # thin edge highlight
    pts = [P(-1, 1, top), P(1, 1, top), P(1, -1, top), P(-1, -1, top)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    c.set_line_width(1.2); c.set_source_rgba(1, 1, 1, 0.25 * a); c.stroke()
    return P, top

def pix_pos(P, top):
    u, v = PX / NT, PY / NT
    return P(-1 + 2 * u, 1 - 2 * v, top)

# chart geometry
CX0, CY0, CW, CH = (150, 1140, 860, 320) if VERT else (1250, 380, 560, 360)

def chart_xy(i, val):
    return CX0 + CW * (i + 0.5) / NS, CY0 + CH * (1 - val)

def base(c, t):
    bg(c)
    A = env(t, 0.0, None, DUR, 0.6)
    pos = []
    for i in range(NS):
        P, top = draw_layer(c, i, t, A)
        pos.append(pix_pos(P, top))
    # sample pixel markers
    pm = prog(t, 6.3, 7.6)
    if pm > 0:
        n_on = pm * NS
        for i, (x, y) in enumerate(pos):
            if i > n_on: break
            c.arc(x, y, 7, 0, 2 * math.pi); setc(c, WHITE, A); c.fill()
            c.arc(x, y, 12, 0, 2 * math.pi); c.set_line_width(2); setc(c, ORANGE, A); c.stroke()
        # connector
        c.move_to(*pos[0])
        for i in range(1, min(NS, int(n_on) + 1)): c.line_to(*pos[i])
        c.set_line_width(2); c.set_dash([6, 6]); setc(c, ORANGE, 0.8 * A); c.stroke(); c.set_dash([])
    # chart
    pa = env(t, 7.4, None, DUR)
    if pa > 0:
        # axes
        setc(c, GRID, pa)
        for g in [0, 0.25, 0.5, 0.75, 1.0]:
            y = CY0 + CH * (1 - g)
            c.move_to(CX0, y); c.line_to(CX0 + CW, y); c.set_line_width(1); c.stroke()
        for g in [0, 0.5, 1.0]:
            text(c, fmt_br(g, 1), CX0 - 14, CY0 + CH * (1 - g) + 6, 17, MUTED, pa, align='right')
        for i, d in enumerate(synth.DATES):
            x, _ = chart_xy(i, 0)
            text(c, d, x, CY0 + CH + 32, 16, MUTED, pa, align='center')
        # curve
        pc = prog(t, 8.0, 11.0)
        n = pc * (NS - 1)
        pts = [chart_xy(i, v) for i, v in enumerate(NDVI)]
        if pc > 0:
            c.move_to(*pts[0])
            for i in range(1, NS):
                if i <= n: c.line_to(*pts[i])
                else:
                    f = n - (i - 1)
                    if f > 0:
                        c.line_to(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f))
                    break
            c.set_line_width(4); c.set_line_join(cairo.LINE_JOIN_ROUND); setc(c, LEAF, pa); c.stroke()
            for i in range(NS):
                if i <= n + 0.01:
                    col = LEAF if NDVI[i] > 0.5 else RED
                    c.arc(*pts[i], 8, 0, 2 * math.pi); setc(c, col, pa); c.fill()
                    c.arc(*pts[i], 8, 0, 2 * math.pi); c.set_line_width(2); setc(c, BG1, pa); c.stroke()
        # change highlight
        ph = env(t, 10.6, None, DUR)
        if ph > 0:
            x0 = chart_xy(6, 0)[0] + 18; x1 = CX0 + CW
            setc(c, RED, 0.12 * ph); c.rectangle(x0, CY0, x1 - x0, CH); c.fill()

def txt(c, t):
    if VERT:
        text_in(c, 'CUBO DE DADOS', 80, 235, 22, t, 0.4, LEAF, 'semi', dur=DUR)
        text_in(c, 'Séries temporais Sentinel-2', 80, 290, 42, t, 0.6, WHITE, 'bold', dur=DUR)
        text_in(c, 'no Brazil Data Cube', 80, 340, 42, t, 0.7, WHITE, 'bold', dur=DUR)
        text_in(c, '10 m de resolução  ·  mosaicos de 16 dias  ·  jul/2021 a jul/2025', 80, 385, 23, t, 0.9, MUTED, 'regular', dur=DUR)
    else:
        text_in(c, 'CUBO DE DADOS', 150, 130, 22, t, 0.4, LEAF, 'semi', dur=DUR, t1=None)
        text_in(c, 'Séries temporais Sentinel-2 no Brazil Data Cube', 150, 182, 40, t, 0.6, WHITE, 'bold', dur=DUR)
        text_in(c, '10 m de resolução  ·  mosaicos de 16 dias  ·  jul/2021 a jul/2025', 150, 228, 24, t, 0.9, MUTED, 'regular', dur=DUR)
    # date labels next to exploded layers
    th, ph, S, cx, cy = cam(t)
    pl = env(t, 5.4, None, DUR)
    if pl > 0:
        for i in range(NS):
            xo, z, d = layer_geom(i, t)
            x, y = proj(1 + xo, -1, z, th, ph, S, cx, cy)
            text(c, synth.DATES[i], x + 16, y + 6, 17, WHITE, pl * (0.9 if i != 3 else 0.6), 'semi')
        x, y = proj(1 + layer_geom(3, t)[0], -1, layer_geom(3, t)[1], th, ph, S, cx, cy)
        text(c, 'nuvem', x + 80, y + 6, 15, MUTED, pl, 'regular')
    text_in(c, 'Assinatura temporal de um pixel', CX0, CY0 - 70, 28, t, 7.6, WHITE, 'bold', dur=DUR)
    text_in(c, 'NDVI', CX0, CY0 - 30, 18, t, 7.8, MUTED, 'semi', dur=DUR)
    text_in(c, 'floresta', chart_xy(2, 0.95)[0], chart_xy(2, 0.95)[1] - 8, 20, t, 9.0, LEAF, 'semi', align='center', dur=DUR)
    text_in(c, 'supressão', chart_xy(7.5, 0.5)[0], chart_xy(7.5, 0.5)[1], 20, t, 10.8, RED, 'semi', align='center', dur=DUR)
    text_in(c, 'Imagens ilustrativas', *((80, 1550) if VERT else (150, 1040)), 16, t, 1.0, MUTED, 'regular', dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [2.0, 7.0, 12.0]: still('s2', tt, base, txt)
    else:
        render('s2', DUR, base, txt)
