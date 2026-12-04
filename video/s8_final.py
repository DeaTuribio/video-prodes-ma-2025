from common import *
import sys

DUR = 12.5
SEG = [(71.77, hexc('#8C4A3C')), (27.82, hexc('#7BC47F')), (0.40, hexc('#8A9590'))]
DX, DY, DR = (540, 560, 220) if VERT else (560, 560, 250)
COLX, COLDY = (80, 690) if VERT else (1060, 0)

def base(c, t):
    bg(c)
    A = 1 - ease(prog(t, DUR - 0.8, DUR))
    pd = ease(prog(t, 0.5, 3.0))
    c.set_line_width(64)
    c.arc(DX, DY, DR, 0, 2 * math.pi); setc(c, GRID, A * eout(prog(t, 0, 0.5))); c.stroke()
    start = -math.pi / 2
    tot = 0
    for v, col in SEG:
        a0 = start + 2 * math.pi * tot / 100
        a1 = start + 2 * math.pi * min((tot + v) / 100, pd)
        if a1 > a0:
            c.arc(DX, DY, DR, a0, a1); setc(c, col, A); c.stroke()
        tot += v
    pv = prog(t, 2.6, 3.4)
    text(c, '27,82%', DX, DY + 20, 92, LEAF, A * eout(pv), 'black', 'center')
    # outside labels
    pl = eout(prog(t, 3.2, 3.8)) * A
    text(c, '71,77%', DX - DR - 60, DY + DR + 50, 30, hexc('#D9876F'), pl, 'bold', 'left')
    logo_card(c, *((305, 1478) if VERT else (1060, 780)), 100, env(t, 7.3, None, None, 0.6) * A, (1 - eout(prog(t, 7.3, 8.0))) * 16)
    text(c, '0,40%', DX - 30, DY - DR - 70, 22, MUTED, pl, 'semi', 'right')

def txt(c, t):
    A = 1 - ease(prog(t, DUR - 0.8, DUR))
    text_in(c, 'vegetação nativa', DX, DY + 70, 26, t, 3.0, WHITE, 'semi', align='center', dur=DUR)
    text_in(c, 'remanescente em 2025', DX, DY + 104, 22, t, 3.1, MUTED, align='center', dur=DUR)
    text_in(c, 'suprimido até 2025', DX - DR - 60, DY + DR + 82, 20, t, 3.4, MUTED, dur=DUR)
    text_in(c, 'não observado (sombra de relevo)', DX - 30, DY - DR - 44, 17, t, 3.4, MUTED, align='right', dur=DUR)
    x = COLX
    text_in(c, 'CONCLUSÃO', x, 230 + COLDY, 22, t, 4.0, LEAF, 'semi', dur=DUR)
    text_in(c, 'A automação amplia a capacidade', x, 290 + COLDY, 38, t, 4.2, WHITE, 'bold', dur=DUR)
    text_in(c, 'operacional do monitoramento.', x, 338 + COLDY, 38, t, 4.3, WHITE, 'bold', dur=DUR)
    text_in(c, 'A análise especializada continua', x, 410 + COLDY, 38, t, 5.0, LEAF, 'bold', dur=DUR)
    text_in(c, 'indispensável para a qualidade.', x, 458 + COLDY, 38, t, 5.1, LEAF, 'bold', dur=DUR)
    text_in(c, 'Dados disponíveis em terrabrasilis.dpi.inpe.br', x, 540 + COLDY, 24, t, 6.0, MUTED, dur=DUR)
    a = env(t, 6.8, None, None) * A
    setc(c, GRID, a); c.rectangle(x, 620 + COLDY, 700, 1.5); c.fill()
    text_in(c, 'Séries temporais e inteligência artificial na semiautomatização do Prodes Mata Atlântica 2025', x, 665 + COLDY, 17, t, 6.8, WHITE, 'semi', dur=DUR)
    text_in(c, 'Carla Mourão, Rodrigo Silva do Carmo, Andrea Ferreira Turibio, Daniel Fadel Junior,', x, 698 + COLDY, 16, t, 7.0, MUTED, dur=DUR)
    text_in(c, 'Deise da Silva Alves Santana, Fernanda Baruel Lara, Maurício Braga Trancho,', x, 724 + COLDY, 16, t, 7.05, MUTED, dur=DUR)
    text_in(c, 'Raquel Zózimo Molinez, Silvana Amaral', x, 750 + COLDY, 16, t, 7.1, MUTED, dur=DUR)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for tt in [9.0]: still('s8', tt, base, txt)
    else:
        render('s8', DUR, base, txt)
