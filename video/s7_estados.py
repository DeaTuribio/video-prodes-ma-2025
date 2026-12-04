from common import *
import sys

DUR = 10.0
DATA = {'AL': -28.86, 'BA': -2.01, 'ES': 17.96, 'GO': -41.67, 'MS': -87.57, 'MG': -19.17, 'PB': -2.53, 'PR': 0.26,
        'PE': -39.13, 'RJ': 8.24, 'RN': 64.52, 'RS': 14.26, 'SC': -38.59, 'SP': -47.35, 'SE': 11.11}
ROWS = sorted(DATA.items(), key=lambda kv: kv[1])
CX, K = (560, 5.0) if VERT else (1060, 6.6)
RY0, RH = (440, 56) if VERT else (255, 41)
XLO, XHI = (60, 1020) if VERT else (400, 1800)
GREEN = hexc('#7BC47F')

def base(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.5, DUR))
    pa = eout(prog(t, 0.2, 0.8)) * A
    # gridlines
    for g in range(-80, 81, 20):
        x = CX + g * K
        if x < XLO or x > XHI: continue
        c.move_to(x, RY0 - 20); c.line_to(x, RY0 + len(ROWS) * RH); c.set_line_width(1); setc(c, GRID, pa * (2 if g == 0 else 1)); c.stroke()
        text(c, ('+' if g > 0 else '') + str(g) + '%', x, RY0 + len(ROWS) * RH + 30, 15, MUTED, pa, align='center')
    for k, (uf, v) in enumerate(ROWS):
        t0 = 0.8 + k * 0.18
        p = ease(prog(t, t0, t0 + 0.8))
        y = RY0 + k * RH
        col = GREEN if v < 0 else RED
        w = abs(v) * K * p
        a = A * eout(prog(t, t0, t0 + 0.3))
        hl = 1.0
        if uf in ('MG', 'BA', 'SC'):
            hl = 1.0
        if v < 0:
            rrect(c, CX - w, y + 7, max(w, 0.1), RH - 14, 4)
        else:
            rrect(c, CX, y + 7, max(w, 0.1), RH - 14, 4)
        setc(c, col, a * hl); c.fill()
        # label on opposite side
        if v < 0:
            text(c, uf, CX + 14, y + 30, 20, WHITE, a, 'bold')
            text(c, fmt_br(v * p).replace('-', '−'), CX - w - 12, y + 29, 17, WHITE, a * prog(t, t0 + 0.4, t0 + 0.8), 'semi', 'right')
        else:
            text(c, uf, CX - 14, y + 30, 20, WHITE, a, 'bold', 'right')
            text(c, '+' + fmt_br(v * p), CX + w + 12, y + 29, 17, WHITE, a * prog(t, t0 + 0.4, t0 + 0.8), 'semi')

def txt(c, t):
    if VERT:
        text_in(c, 'POR ESTADO', 80, 235, 22, t, 0.2, LEAF, 'semi', dur=DUR)
        text_in(c, 'Variação da supressão entre', 80, 292, 44, t, 0.4, WHITE, 'bold', dur=DUR)
        text_in(c, '2024 e 2025 (%)', 80, 344, 44, t, 0.5, WHITE, 'bold', dur=DUR)
        a = env(t, 0.8, None, DUR)
        setc(c, GREEN, a); rrect(c, 80, 382, 22, 22, 4); c.fill(); text(c, 'redução', 112, 400, 20, WHITE, a)
        setc(c, RED, a); rrect(c, 260, 382, 22, 22, 4); c.fill(); text(c, 'aumento', 292, 400, 20, WHITE, a)
        y0 = RY0 + 15 * RH + 100
        text_in(c, 'MG, BA e SC, com os maiores', 80, y0, 24, t, 4.4, WHITE, 'semi', dur=DUR)
        text_in(c, 'valores absolutos, reduziram.', 80, y0 + 32, 24, t, 4.5, WHITE, 'semi', dur=DUR)
        text_in(c, 'RN teve a maior variação percentual,', 80, y0 + 90, 24, t, 5.6, MUTED, dur=DUR)
        text_in(c, 'sobre uma área pequena (1,02 km²).', 80, y0 + 122, 24, t, 5.7, MUTED, dur=DUR)
        return
    text_in(c, 'POR ESTADO', 150, 150, 22, t, 0.2, LEAF, 'semi', dur=DUR)
    text_in(c, 'Variação da supressão entre 2024 e 2025 (%)', 150, 205, 44, t, 0.4, WHITE, 'bold', dur=DUR)
    # legend
    a = env(t, 0.8, None, DUR)
    setc(c, GREEN, a); rrect(c, 150, 300, 22, 22, 4); c.fill(); text(c, 'redução', 182, 318, 20, WHITE, a)
    setc(c, RED, a); rrect(c, 150, 340, 22, 22, 4); c.fill(); text(c, 'aumento', 182, 358, 20, WHITE, a)
    text_in(c, 'MG, BA e SC, com os maiores', 150, 460, 22, t, 4.4, WHITE, 'semi', dur=DUR)
    text_in(c, 'valores absolutos, reduziram.', 150, 490, 22, t, 4.5, WHITE, 'semi', dur=DUR)
    text_in(c, 'RN teve a maior variação', 150, 560, 22, t, 5.6, MUTED, dur=DUR)
    text_in(c, 'percentual, sobre uma área', 150, 590, 22, t, 5.7, MUTED, dur=DUR)
    text_in(c, 'pequena (1,02 km²).', 150, 620, 22, t, 5.8, MUTED, dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [8.5]: still('s7', tt, base, txt)
    else:
        render('s7', DUR, base, txt)
