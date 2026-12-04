from common import *
import sys, numpy as np

DUR = 13.5
STEPS = [
    ('Cubo de dados', 'Sentinel-2', 'Brazil Data Cube', '#5C9E3F'),
    ('Coleta das amostras', 'de treinamento', 'QGIS', '#5C9E3F'),
    ('Extração das', 'assinaturas temporais', 'sits', '#3A9BA8'),
    ('Treinamento', 'Random Forest', 'R · sits', '#3C6FB0'),
    ('Classificação', 'automática', 'R · sits', '#E39B2D'),
    ('Suavização e', 'rotulação das classes', 'R · sits', '#8A63B5'),
    ('Vetor para revisão', 'dos analistas', 'TerraAmazon', '#2E8B57'),
]
CW_, CH_, GAP = 222, 330, 30
X0 = (W - (7 * CW_ + 6 * GAP)) / 2
Y0 = 380
rng = np.random.default_rng(4)
DOTS = rng.random((26, 2)); DOTC = rng.random(26) > 0.5
CLS = rng.integers(0, 5, (7, 7))
CLS_COL = [hexc('#2F7D4A'), hexc('#C9B26B'), hexc('#8CCB7E'), hexc('#E5383B'), hexc('#4C7FA8')]

def t_step(i): return 0.8 + i * 1.25

def icon(c, i, x, y, s, p, a):
    """draw icon i in box (x,y,s,s), progress p"""
    c.save(); c.translate(x, y)
    if i == 0:
        cx, cy, r = s / 2, s / 2 + 4, s * 0.36
        for k in range(5):
            dz = (4 - k) * 10 * (0.6 + 0.4 * p) - 20
            top = [(cx, cy - r * 0.5 + dz - 18), (cx + r, cy + dz - 18), (cx, cy + r * 0.5 + dz - 18), (cx - r, cy + dz - 18)]
            c.move_to(*top[0]); [c.line_to(*q) for q in top[1:]]; c.close_path()
            g = 0.35 + 0.1 * k
            c.set_source_rgba(0.2, g, 0.25, a); c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.35 * a); c.set_line_width(1); c.stroke()
    elif i == 1:
        rrect(c, 8, 8, s - 16, s - 16, 8); setc(c, hexc('#2D5A3A'), a); c.fill()
        n = int(len(DOTS) * p)
        for k in range(n):
            dx, dy = DOTS[k]
            c.arc(16 + dx * (s - 32), 16 + dy * (s - 32), 4.5, 0, 2 * math.pi)
            setc(c, hexc('#F4D35E') if DOTC[k] else hexc('#E07A9A'), a); c.fill()
    elif i == 2:
        setc(c, MUTED, a * 0.6); c.set_line_width(1.5)
        c.move_to(10, 10); c.line_to(10, s - 10); c.line_to(s - 6, s - 10); c.stroke()
        series = [([0.3, 0.25, 0.35, 0.2, 0.3, 0.22], '#6FCF73'), ([0.5, 0.48, 0.55, 0.45, 0.52, 0.5], '#9B6BD6'), ([0.75, 0.72, 0.7, 0.74, 0.71, 0.73], '#F4A259')]
        for vals, col in series:
            pts = [(16 + k * (s - 30) / 5, s - 14 - (1 - v) * (s - 34)) for k, v in enumerate(vals)]
            nn = p * 5
            c.move_to(*pts[0])
            for k in range(1, 6):
                if k <= nn: c.line_to(*pts[k])
            c.set_line_width(3); setc(c, hexc(col), a); c.stroke()
            for k in range(6):
                if k <= nn: c.arc(*pts[k], 3.5, 0, 2 * math.pi); setc(c, hexc(col), a); c.fill()
    elif i == 3:
        nodes = [(s / 2, 14), (s * 0.28, 50), (s * 0.72, 50), (s * 0.14, 88), (s * 0.4, 88), (s * 0.6, 88), (s * 0.86, 88)]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        ne = int(p * 6 + 0.999)
        for k, (u, v) in enumerate(edges[:ne]):
            c.move_to(*nodes[u]); c.line_to(*nodes[v]); c.set_line_width(2); setc(c, MUTED, a); c.stroke()
        for k, (nx_, ny_) in enumerate(nodes):
            if k == 0 or k <= ne:
                rrect(c, nx_ - 11, ny_ - 8, 22, 16, 4); setc(c, hexc('#6FB38A'), a); c.fill()
        # second tree hint
        for k in range(3):
            c.arc(s * 0.2 + k * s * 0.3, s - 8, 3, 0, 2 * math.pi); setc(c, MUTED, a * p); c.fill()
    elif i == 4:
        n = 7; cs = (s - 16) / n
        cnt = int(p * n * n)
        for k in range(cnt):
            r_, q_ = divmod(k, n)
            setc(c, CLS_COL[CLS[r_, q_]], a); c.rectangle(8 + q_ * cs, 8 + r_ * cs, cs - 1, cs - 1); c.fill()
    elif i == 5:
        rrect(c, 8, 8, s - 16, s - 16, 8); setc(c, hexc('#2D5A3A'), a); c.fill()
        blobs = [(0.35, 0.35, 0.2, RED), (0.68, 0.6, 0.17, hexc('#E9C46A')), (0.3, 0.72, 0.12, hexc('#1A1A1A')), (0.72, 0.28, 0.1, RED)]
        for bx, by, br, col in blobs:
            c.arc(8 + bx * (s - 16), 8 + by * (s - 16), br * (s - 16) * eout(p), 0, 2 * math.pi); setc(c, col, a); c.fill()
    elif i == 6:
        rrect(c, 8, 8, s - 16, s - 16, 8); setc(c, hexc('#E8E3CF'), a * 0.9); c.fill()
        polys = [[(0.15, 0.2), (0.45, 0.15), (0.5, 0.45), (0.2, 0.5)], [(0.55, 0.3), (0.85, 0.25), (0.88, 0.6), (0.6, 0.55)],
                 [(0.2, 0.6), (0.5, 0.62), (0.45, 0.88), (0.15, 0.85)], [(0.58, 0.68), (0.85, 0.7), (0.8, 0.88)]]
        for k, pl in enumerate(polys):
            if p * 4 < k: break
            pts = [(8 + u * (s - 16), 8 + v * (s - 16)) for u, v in pl]
            c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
            setc(c, RED, 0.25 * a); c.fill_preserve(); setc(c, RED, a); c.set_line_width(2.5); c.stroke()
    c.restore()

def card_rect(i):
    return X0 + i * (CW_ + GAP), Y0

VX, VY0, VW, VH, VSTEP = 80, 400, 920, 148, 165

def base_v(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    pl = ease(prog(t, 0.6, t_step(6) + 0.6))
    c.move_to(VX + 52, VY0 + VH / 2); c.line_to(VX + 52, VY0 + VH / 2 + 6 * VSTEP * pl)
    c.set_line_width(3); setc(c, GRID, A); c.stroke()
    for i, st in enumerate(STEPS):
        ts = t_step(i)
        p = eout(prog(t, ts, ts + 0.6))
        if p <= 0: continue
        y = VY0 + i * VSTEP; dx = (1 - p) * 40
        a = p * A; col = hexc(st[3])
        rrect(c, VX + dx, y, VW, VH, 16); setc(c, hexc('#16302A'), a); c.fill()
        rrect(c, VX + dx, y, VW, VH, 16); c.set_line_width(1.5); setc(c, col, 0.6 * a); c.stroke()
        c.arc(VX + 52 + dx, y + VH / 2, 24, 0, 2 * math.pi); setc(c, col, a); c.fill()
        text(c, str(i + 1), VX + 52 + dx, y + VH / 2 + 9, 24, WHITE, a, 'bold', 'center')
        icon(c, i, VX + 98 + dx, y + (VH - 124) / 2, 124, prog(t, ts + 0.2, ts + 1.2), a)

def txt_v(c, t):
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    text_in(c, 'PRÉ-CLASSIFICAÇÃO AUTOMÁTICA', 80, 235, 22, t, 0.2, LEAF, 'semi', dur=DUR)
    text_in(c, 'Do cubo de dados ao vetor', 80, 292, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    text_in(c, 'de pré-classificação', 80, 344, 44, t, 0.5, WHITE, 'bold', dur=DUR)
    for i, st in enumerate(STEPS):
        ts = t_step(i)
        p = eout(prog(t, ts + 0.15, ts + 0.75))
        if p <= 0: continue
        y = VY0 + i * VSTEP; a = p * A
        text(c, st[0], VX + 250, y + VH / 2 - 8, 27, WHITE, a, 'semi')
        text(c, st[1], VX + 250, y + VH / 2 + 26, 27, WHITE, a, 'semi')
        text(c, st[2], VX + VW - 24, y + 36, 17, MUTED, a, 'regular', 'right')

def base(c, t):
    if VERT: return base_v(c, t)
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    # progress line
    pl = ease(prog(t, 0.6, t_step(6) + 0.6))
    y = Y0 + 40
    c.move_to(X0 + CW_ / 2, y); c.line_to(X0 + CW_ / 2 + (6 * (CW_ + GAP)) * pl, y)
    c.set_line_width(3); setc(c, GRID, A); c.stroke()
    for i, st in enumerate(STEPS):
        ts = t_step(i)
        p = eout(prog(t, ts, ts + 0.6))
        if p <= 0: continue
        x, y = card_rect(i)
        dy = (1 - p) * 40
        a = p * A
        col = hexc(st[3])
        rrect(c, x, y + dy, CW_, CH_, 16); setc(c, hexc('#16302A'), a); c.fill()
        rrect(c, x, y + dy, CW_, CH_, 16); c.set_line_width(1.5); setc(c, col, 0.6 * a); c.stroke()
        # number badge
        c.arc(x + CW_ / 2, y + 40 + dy, 24, 0, 2 * math.pi); setc(c, col, a); c.fill()
        text(c, str(i + 1), x + CW_ / 2, y + 49 + dy, 24, WHITE, a, 'bold', 'center')
        icon(c, i, x + (CW_ - 130) / 2, y + 85 + dy, 130, prog(t, ts + 0.2, ts + 1.2), a)

def txt(c, t):
    if VERT: return txt_v(c, t)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    text_in(c, 'PRÉ-CLASSIFICAÇÃO AUTOMÁTICA', 150, 150, 22, t, 0.2, LEAF, 'semi', dur=DUR)
    text_in(c, 'Do cubo de dados ao vetor de pré-classificação', 150, 205, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    for i, st in enumerate(STEPS):
        ts = t_step(i)
        p = eout(prog(t, ts + 0.15, ts + 0.75))
        if p <= 0: continue
        x, y = card_rect(i)
        a = p * A
        text(c, st[0], x + CW_ / 2, y + 255, 19, WHITE, a, 'semi', 'center')
        text(c, st[1], x + CW_ / 2, y + 281, 19, WHITE, a, 'semi', 'center')
        text(c, st[2], x + CW_ / 2, y + 314, 15, MUTED, a, 'regular', 'center')
    text_in(c, 'Random Forest no pacote sits  ·  18 modelos regionalizados  ·  amostras de 2024 reaproveitadas e complementadas',
            W / 2, 860, 22, t, 9.6, MUTED, 'regular', align='center', dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [4.0, 11.0]: still('s3', tt, base, txt)
    else:
        render('s3', DUR, base, txt)
