from common import *
import sys

DUR = 11.0
YEARS = list(range(2001, 2026))
VALS = [5626, 5626, 5626, 5626, 6384, 6384, 4004, 4004, 2020, 2020, 1180, 1428, 1428, 1887,
        1207, 1207, 1166, 1344, 1067, 791, 927, 1033, 765, 475, 402]
X0, X1, Y0, Y1 = 190, 1770, 330, 880
YMAX = 7000
BW = (X1 - X0) / len(YEARS)

def yv(v): return Y1 - (Y1 - Y0) * v / YMAX

def bar_p(i, t):
    t0 = 0.8 + i * 0.13
    return ease(prog(t, t0, t0 + 0.7))

VY0, VROW, VBX, VSC = 400, 44, 170, 0.1

def base_v(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    pa = eout(prog(t, 0.2, 0.8)) * A
    for g in range(0, 7001, 1000):
        x = VBX + g * VSC
        c.move_to(x, VY0 - 10); c.line_to(x, VY0 + 25 * VROW); c.set_line_width(1); setc(c, GRID, pa); c.stroke()
        if g % 2000 == 0: text(c, fmt_br(g, 0), x, VY0 + 25 * VROW + 28, 16, MUTED, pa, align='center')
    for i, (yr, v) in enumerate(zip(YEARS, VALS)):
        p = bar_p(i, t)
        y = VY0 + i * VROW
        last = (i == len(YEARS) - 1)
        text(c, str(yr), VBX - 16, y + VROW * 0.68, 18, WHITE if last else MUTED, pa, 'semi' if last else 'regular', 'right')
        if p > 0:
            w = v * VSC * p
            col = LEAF if last else hexc('#C8463F')
            if last:
                glow = env(t, 4.5, None, DUR)
                setc(c, LEAF, 0.18 * glow * A); rrect(c, VBX, y + 2, w + 10, VROW - 4, 6); c.fill()
            setc(c, col, A); rrect(c, VBX, y + 7, w, VROW - 14, 3); c.fill()
            text(c, fmt_br(v * p, 0), VBX + w + 10, y + VROW * 0.66, 16, WHITE if last else hexc('#F2B8B0'), A * prog(t, 1.0 + i * 0.13, 1.5 + i * 0.13), 'semi')

def txt_v(c, t):
    text_in(c, 'SÉRIE HISTÓRICA', 80, 235, 22, t, 0.2, LEAF, 'semi', dur=DUR)
    text_in(c, 'Incremento anual de supressão', 80, 292, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    text_in(c, 'na Mata Atlântica (km²)', 80, 344, 44, t, 0.5, WHITE, 'bold', dur=DUR)
    text_in(c, 'Pico: 6.384 km² (2005–2006)', 480, VY0 + 8.6 * VROW, 24, t, 2.4, WHITE, 'semi', dur=DUR)
    a = env(t, 5.0, None, DUR)
    y25 = VY0 + 24 * VROW + VROW / 2
    if a > 0:
        c.move_to(VBX + 402 * VSC + 60, y25); c.line_to(370, y25 - 60); c.set_line_width(2); setc(c, LEAF, a); c.stroke()
    text_in(c, '2025: 402 km² · menor valor da série', 380, y25 - 118, 26, t, 5.2, LEAF, 'bold', dur=DUR)
    text_in(c, 'Redução de ~94% em relação ao pico', 380, y25 - 82, 22, t, 5.6, WHITE, dur=DUR)
    text_in(c, '−15,32% vs. 2024', 380, y25 - 52, 22, t, 5.7, WHITE, dur=DUR)
    text_in(c, 'Fonte: Prodes/INPE', 1000, VY0 + 25 * VROW + 62, 16, t, 1.0, MUTED, align='right', dur=DUR)

def base(c, t):
    if VERT: return base_v(c, t)
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    pa = eout(prog(t, 0.2, 0.8)) * A
    for g in range(0, 7001, 1000):
        y = yv(g)
        c.move_to(X0, y); c.line_to(X1, y); c.set_line_width(1); setc(c, GRID, pa); c.stroke()
        text(c, fmt_br(g, 0), X0 - 14, y + 6, 16, MUTED, pa, align='right')
    for i, (yr, v) in enumerate(zip(YEARS, VALS)):
        p = bar_p(i, t)
        x = X0 + i * BW + BW * 0.15
        w = BW * 0.7
        last = (i == len(YEARS) - 1)
        if p > 0:
            h = (Y1 - yv(v)) * p
            col = LEAF if last else hexc('#C8463F')
            if last:
                glow = env(t, 4.5, None, DUR)
                setc(c, LEAF, 0.18 * glow * A); rrect(c, x - 8, Y1 - h - 8, w + 16, h + 8, 6); c.fill()
            setc(c, col, A); rrect(c, x, Y1 - h, w, h, 3); c.fill()
            text(c, fmt_br(v * p, 0), x + w / 2, Y1 - h - 10, 15, WHITE if last else hexc('#F2B8B0'), A * prog(t, 1.0 + i * 0.13, 1.5 + i * 0.13), 'semi', 'center')
        text(c, str(yr) if (i % 2 == 0 or last) else "'" + str(yr)[2:], x + w / 2, Y1 + 30, 15, WHITE if last else MUTED, pa, 'semi' if last else 'regular', 'center')

def txt(c, t):
    if VERT: return txt_v(c, t)
    text_in(c, 'SÉRIE HISTÓRICA', 190, 150, 22, t, 0.2, LEAF, 'semi', dur=DUR)
    text_in(c, 'Incremento anual de supressão na Mata Atlântica (km²)', 190, 205, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    # peak annotation
    xp = X0 + 4.5 * BW + BW / 2 + BW * 0.5
    text_in(c, 'Pico: 6.384 km² (2005–2006)', xp + 50, yv(6384) + 10, 22, t, 2.4, WHITE, 'semi', dur=DUR)
    # 2025 annotation
    a = env(t, 5.0, None, DUR)
    xl = X0 + 24 * BW + BW / 2
    if a > 0:
        c.move_to(xl, yv(402) - 40); c.line_to(xl, yv(402) - 170); c.set_line_width(2); setc(c, LEAF, a); c.stroke()
    text_in(c, '2025: 402 km² · menor valor da série', xl, yv(402) - 230, 26, t, 5.2, LEAF, 'bold', align='right', dur=DUR)
    text_in(c, 'Redução de ~94% em relação ao pico  ·  −15,32% vs. 2024', xl, yv(402) - 190, 22, t, 5.6, WHITE, 'regular', align='right', dur=DUR)
    text_in(c, 'Fonte: Prodes/INPE', X1, 1000, 16, t, 1.0, MUTED, align='right', dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [9.0]: still('s6', tt, base, txt)
    else:
        render('s6', DUR, base, txt)
