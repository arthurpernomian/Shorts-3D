"""Luta v2: 10 s (300 frames a 30 fps), no tempo de "TODO TERMINÓ (Ultra Slowed)".
O frame 0 do vídeo é o segundo 9,513 da música; o drop (11,913 s) cai no frame 72; 1 batida = 19,595 frames.
Uso: blender -b --factory-startup -P ferramentas/stickman/luta2.py -- [--frames 72,111] [--inicio 0 --fim 299] [--escala 100] [--amostras 32]
Corpo e poses em corpo.py. As regras de movimento e de efeito saem de desmontagens/luta_naruto.md."""
import sys, os, math, random, argparse, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C
from cena import V, Matrix, Quaternion, mat, RAIZ
from luta import chave, ver, suave, bola, Cachecol
import corpo as K
from corpo import P, Ator, GUARDA
R = random.Random(21); FIM, DROP = 299, 72
h = lambda n: round(DROP + 9.7975 * n)      # meia batida n depois do drop

# ---------- golpes: (frame, força 1 a 3). A força decide câmera lenta, travada, zoom, tremor e faíscas ----------
GOLPES = {6: 1, 14: 1, DROP: 3, h(4): 1, h(4) + 5: 1, h(5): 2, h(5) + 5: 1, h(6): 3, h(7): 2, h(7) + 5: 1, h(8): 2, h(9): 2, h(10): 3, h(10) + 3: 3, h(12): 2, h(13): 1, h(13) + 5: 2, h(14): 2, h(15) + 2: 3, h(18): 3}
N = 20; _v = np.ones((FIM + 8) * N)
def faixa(a, b, v): _v[max(0, int(a * N)):int(b * N)] = v
faixa(18, 72, .6); faixa(80, 98, .42); faixa(h(14) + 3, h(15) - 2, .30); faixa(h(17), h(18), .55); faixa(h(18) + 8, h(18) + 16, .5); faixa(275, 306, .45)
for _f, _g in GOLPES.items():
    if _g == 3 and _f not in (DROP, h(10) + 3): faixa(_f - 6, _f, .38)
    elif _g == 2: faixa(_f - 2.5, _f, .62)
    trava = {1: 1.6, 2: 2.6, 3: 4}[_g]; faixa(_f, _f + trava, .05); faixa(_f + trava, _f + trava + 2 + _g, 1.75)
_T = np.concatenate([[0], np.cumsum(_v) / N])
def tau(f): x = min(max(f, 0) * N, len(_T) - 2); i = int(x); return float(_T[i] + (_T[i + 1] - _T[i]) * (x - i))

# ---------- roteiro ----------
def xy(p, z=0.): return (p[0], p[1], z)
def rumo(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90
def rumo_perto(a, b, ref): g = rumo(a, b); return g + 360 * round((ref - g) / 360)
A0, B0, C0, D0, E0 = (-1.05, .62), (.92, .50), (-.25, 1.55), (1.0, 1.95), (-1.5, 1.9)
u = V((-.66, .75, 0)).normalized()                       # direção da primeira sequência
c1 = V((-1.75, 1.99, 0)); gu = rumo((0, 0), u)
def em(p, d, z=0.): q = p + u * d; return (q.x, q.y, z)
hc = c1 - u * .74; h6 = hc + u * .42                      # onde o menino bate no primeiro
dd = V((.97, .24, 0)).normalized(); d1 = h6 + dd * .74; gd = rumo_perto((0, 0), dd, gu)
hs = d1 - dd * .10                                        # onde cai a marretada
e1 = hs + V((-.80, .30, 0)); a1 = hs + V((.78, .16, 0)); ge = rumo_perto(hs, e1, gd); ga = rumo_perto(hs, a1, ge)
b1 = hs + V((.10, 1.75, 0)); gb = rumo_perto(hs, b1, ga)

def golpe(f, carga, acerta, pos, giro, pos0=None, depois=None, hum='raiva'):
    """Carga segurada, travessia em 1,3 frame, contato segurado: o ritmo medido nas referências."""
    p0 = pos0 or pos; mais = depois or acerta
    return [(f - 3.6, carga, p0, giro, 0, 0, hum), (f - 1.3, carga, p0, giro, 0, 0, hum), (f, acerta, pos, giro, 0, 0, hum), (f + 2.8, mais, pos, giro, 0, 0, hum)]

def roteiro_heroi():
    g0, g1 = 212 - 360, 187 - 360; L = [(0, K.CAIDO, (0, 0, 0), g0, 0, 0, 'medo'), (5.2, K.CAIDO, (0, 0, 0), g0, 0, 0, 'medo'), (6.6, K.CAIDO2, (-.07, -.10, 0), g0 + 8, 0, 0, 'susto'), (11, K.CAIDO, (-.08, -.11, 0), g0, 0, 0, 'medo'), (13.4, K.CAIDO, (-.08, -.11, 0), g0, 0, 0, 'medo'),
        (14.8, K.CAIDO2, (-.14, -.22, 0), g0 - 8, 0, 0, 'susto'), (30, K.CAIDO2, (-.14, -.22, 0), g0 - 6, 0, 0, 'medo'), (44, K.CAIDO, (-.12, -.20, 0), g1, 0, 0, 'medo'), (54, K.REERGUE, (-.10, -.18, 0), g1, 0, 0, 'raiva'), (72, K.REERGUE, (-.10, -.16, 0), g1, 0, 0, 'raiva'),
        (77, K.ABRE, (0, 0, .16), g1, 0, 0, 'raiva'), (84, K.REI, (0, 0, .34), g1, 0, 0, 'raiva'), (95, K.REI, (0, 0, .38), g1, 0, 0, 'raiva'), (99, K.CARGA_UP, (0, 0, 0), gu - 360 if gu - g1 > 200 else gu, 0, 0, 'raiva')]
    L += [(101.5, K.CORRE, em(V((0, 0, 0)), .25), gu, 0, 0, 'raiva'), (106.5, K.CORRE, em(hc, -.30), gu, 0, 0, 'raiva')]
    s = [hc + u * .0, hc + u * .10, hc + u * .22, hc + u * .30, h6]
    L += golpe(h(4), K.CARGA_E, K.DIRETO_E, xy(s[0]), gu); L += golpe(h(4) + 5, K.CARGA_D, K.DIRETO_D, xy(s[1]), gu)[1:]; L += golpe(h(5), K.CARGA_E, K.CRUZADO_E, xy(s[2]), gu)[1:]
    L += golpe(h(5) + 5, K.CARGA_CH, K.JOELHO, xy(s[3]), gu)[1:]; L += golpe(h(6), K.CARGA_CH, K.CHUTE, xy(s[4]), gu + 12, xy(s[4]))[0:]
    L += [(h(6) + 5, K.ESQUIVA, xy(h6), gd, 0, 0, 'raiva'), (h(7) - 3.5, K.ESQUIVA, xy(h6), gd, 0, 0, 'raiva')]
    L += [(h(7) - 1.3, K.P(K.CARGA_D, q=(0, 0, .32)), xy(h6), gd, 0, 0, 'raiva'), (h(7), K.BAIXO_D, xy(h6 + dd * .10), gd, 0, 0, 'raiva'), (h(7) + 2.6, K.BAIXO_D, xy(h6 + dd * .12), gd, 0, 0, 'raiva')]
    L += golpe(h(7) + 5, K.CARGA_E, K.CRUZADO_E, xy(h6 + dd * .14), gd)[1:]; L += golpe(h(8), K.CARGA_UP, K.GANCHO, xy(h6 + dd * .20), gd, depois=K.GANCHO2)[1:]
    # sobe girando atrás dele, chuta no ar e derruba com as duas mãos
    ar = h6 + dd * .06
    L += [(h(8) + 4.5, K.ENCOLHE, xy(ar, .75), gd + 200, 0, 0, 'raiva'), (h(9) - 1.4, K.P(K.ENCOLHE, tor=(-50, 10, 0)), xy(ar, 1.60), gd + 345, 0, 0, 'raiva'), (h(9), K.P(K.CHUTE, fe=(-.06, .04, .12)), xy(ar, 1.66), gd + 372, 0, 0, 'raiva'), (h(9) + 2.6, K.P(K.CHUTE, fe=(-.06, .04, .12)), xy(ar, 1.70), gd + 378, 0, 0, 'raiva'),
          (h(10) - 5, K.MARRETA1, xy(ar, 2.15), gd + 360, -14, 0, 'raiva'), (h(10) - 1.3, K.MARRETA1, xy(ar, 2.20), gd + 360, -20, 0, 'raiva'), (h(10), K.MARRETA2, xy(ar, 2.14), gd + 360, 18, 0, 'raiva'), (h(10) + 5, K.MARRETA2, xy(ar, 1.90), gd + 360, 24, 0, 'raiva'), (h(11) + 1, K.POUSO, xy(hs), gd + 360, 0, 0, 'raiva'), (h(12) - 5, K.POUSO, xy(hs), gd + 360, 0, 0, 'raiva')]
    g3, g4, g5 = ge + 360, ga + 360, gb + 360
    L += golpe(h(12), K.CARGA_CH, K.CHUTE, xy(hs), g3)[1:]; L += golpe(h(13), K.CARGA_E, K.DIRETO_E, xy(hs), g4)[0:]; L += golpe(h(13) + 5, K.CARGA_D, K.CRUZADO_D, xy(hs + V((.10, 0, 0))), g4)[1:]
    L += [(h(14) - 1.4, K.P(GUARDA, q=(0, -.04, .40)), xy(hs), g5, 0, 0, 'raiva'), (h(14), K.PALMA, xy(hs), g5, 0, 0, 'raiva'), (h(15) - 1, K.PALMA, xy(hs), g5, 0, 0, 'raiva'), (h(15) + .5, K.P(K.PALMA, md=(.10, .40, 1.15)), xy(hs), g5, 0, 0, 'raiva'), (h(15) + 2, K.VARRE, xy(hs), g5, 0, 0, 'raiva'), (h(15) + 6, K.VARRE, xy(hs), g5, 0, 0, 'raiva')]
    fim = rumo_perto((0, 0), (-.12, -1), g5)
    L += [(h(16) + 1, K.CARGA_UP, xy(hs), fim, 0, 0, 'raiva'), (h(16) + 4, K.ERGUE, xy(hs, .25), fim, 0, 0, 'raiva'), (h(17) + 4, K.ERGUE, xy(hs, 1.0), fim, 0, 0, 'raiva'), (h(18) - 1.3, K.P(K.ENCOLHE, me=(-.06, .20, .66), md=(.06, .20, .66)), xy(hs, 1.05), fim, 0, 0, 'raiva'), (h(18), K.ABRE, xy(hs, 1.10), fim, 0, 0, 'raiva'), (h(18) + 13, K.ABRE, xy(hs, 1.14), fim, 0, 0, 'raiva'),
          (h(20), K.POUSO, xy(hs), fim, 0, 0, 'raiva'), (h(20) + 8, K.POUSO, xy(hs), fim, 0, 0, 'raiva'), (h(22) - 2, K.DE_PE, xy(hs), fim, 0, 0, 'raiva'), (305, K.DE_PE, xy(hs), fim, 0, 0, 'raiva')]
    def olha(k):
        f, p, *r = k; v = 34 if 103 < f < h(6) + 4 or h(12) - 2 < f < h(12) + 4 else -34 if h(6) + 4 <= f < h(11) or h(13) - 5 < f < h(14) - 2 else 0
        return (f, K.P(p, cab=(p['cab'][0] + v, p['cab'][1])), *r) if v else k
    return [olha(k) for k in L]

def roteiro_valentoes():
    def antes(p, ks): g = rumo(p, (0, 0)); return [(f, q, xy(V((*p, 0)) + V((dx, dy, 0))), g, 0, 0, hm) for f, q, dx, dy, hm in ks]
    def lancado(f, p, d, alto, longe, giro, voltas, dur=20, rol=0, pose=K.ARCO):
        """Arremesso: subida, topo, queda, quique e chão."""
        p = V(p); d = V((*d, 0)).normalized(); q = lambda s, z: xy(p + d * longe * s, z); t = 360 * voltas - 82
        return [(f + 2.6, pose, (p.x, p.y, p.z + .02), giro, -6, 0, 'susto'), (f + 3 + dur * .34, pose, q(.42, p.z + alto), giro, t * .42, rol * .4, 'susto'), (f + 3 + dur * .8, K.ENCOLHE, q(.84, .05), giro, t * .9, rol * .8, 'susto'),
                (f + 3 + dur * 1.05, K.MOLE, q(.94, .12), giro, t, rol, 'susto'), (f + 3 + dur * 1.35, K.MOLE, q(1, -.62), giro, t, rol, 'susto')]
    def final(L, ang, f0=h(16)):
        """Todos sobem em volta dele, giram e são jogados para longe."""
        a = math.radians(ang); gl = L[-1][3]; tb = L[-1][4]; pt = lambda r, w, z: (hs.x + r * math.cos(a + w), hs.y + .2 + r * math.sin(a + w), z)
        return [(f0, *L[-1][1:]), (f0 + 10, K.MOLE, pt(1.75, .5, .35), gl + 40, tb * .4, 10, 'susto'), (h(18) - 2, K.MOLE, pt(1.55, 1.2, 1.05), gl + 130, tb * .3 + 30, 24, 'susto'), (h(18) + 1, K.ARCO, pt(1.7, 1.25, 1.15), gl + 150, tb * .3, 30, 'susto'),
                (h(18) + 10, K.ARCO, pt(6.5, 1.4, 2.4), gl + 260, tb * .3 - 260, 60, 'susto'), (h(18) + 22, K.MOLE, pt(12, 1.4, -.5), gl + 330, tb * .3 - 400, 80, 'susto'), (305, K.MOLE, pt(12, 1.4, -.5), gl + 330, tb * .3 - 400, 80, 'susto')]
    gA, gB, gC, gD, gE = (rumo(p, (0, 0)) for p in (A0, B0, C0, D0, E0)); L = []
    # A: ri, voa no drop, volta e apanha em h13
    a = antes(A0, [(0, K.APONTA, 0, 0, 'deboche'), (11, K.CARGA_CH, 0, 0, 'deboche'), (12.8, K.CARGA_CH, .22, -.26, 'deboche'), (14, K.CHUTA_CHAO, .30, -.34, 'deboche'), (20, K.CHUTA_CHAO, .30, -.34, 'deboche'), (32, K.RI, .0, .0, 'deboche'), (60, K.RI, 0, 0, 'deboche'), (72, K.PROTEGE, 0, 0, 'susto')])
    a += lancado(72, xy(A0), (-1, .75), 1.2, 3.2, gA, -1, 26); va = rumo_perto(a1, hs, gA)
    a += [(150, *a[-1][1:]), (166, K.ESQUIVA, xy(V((-.2, 3.6, 0))), va, 0, 0, 'raiva'), (h(12), K.CORRE, xy(a1 + V((.9, .3, 0))), va, 0, 0, 'raiva')] + [(h(13) - 4, K.CARGA_D, xy(a1), va, 0, 0, 'raiva'), (h(13) - .4, K.P(K.CARGA_D, md=(.14, .10, .80)), xy(a1), va, 0, 0, 'raiva'), (h(13) + .8, K.CABECA, xy(a1 + V((.10, .02, 0))), va, 0, 0, 'susto'), (h(13) + 4.6, K.CABECA, xy(a1 + V((.14, .03, 0))), va, 0, 0, 'susto')]
    a += lancado(h(13) + 5, xy(a1 + V((.14, .03, 0))), (.75, 1), .75, 2.8, va, -1, 18, 0); a += final(a, 20); L.append(dict(p=A0, alt=1.78, ks=a, hum=('deboche', 'susto', 'raiva')))
    # B: dá o primeiro golpe, voa no drop, pula sobre o menino e fica preso no ar
    b = antes(B0, [(0, K.CARGA_D, 0, 0, 'raiva'), (4.6, K.CARGA_D, -.10, -.12, 'raiva'), (6, K.P(K.BAIXO_D, md=(.0, .60, .46), q=(0, .12, .36)), -.16, -.20, 'raiva'), (10, K.P(K.BAIXO_D, md=(.0, .60, .46), q=(0, .12, .36)), -.16, -.20, 'raiva'), (20, K.RI, .06, .06, 'deboche'), (60, K.CARGA_D, .0, .0, 'raiva'), (72, K.P(K.CARGA_D, md=(.28, -.24, .90)), 0, 0, 'susto')])
    b += lancado(72, xy(B0), (1, .8), 1.4, 3.4, gB, -1, 28); vb = rumo_perto(b1, hs, gB)
    b += [(160, *b[-1][1:]), (180, K.ESQUIVA, xy(b1 + V((1.0, 2.2, 0))), vb, 0, 0, 'raiva'), (h(13) - 2, K.CARGA_UP, xy(b1 + V((.3, 1.3, 0))), vb, 0, 0, 'raiva'), (h(14) - 4, K.P(K.MARRETA1, fe=(-.1, -.1, .2)), xy(b1 + V((0, .3, 0)), 1.25), vb, -10, 0, 'raiva'), (h(14) - .4, K.MARRETA1, xy(b1 + V((0, -.45, 0)), 1.10), vb, -6, 0, 'raiva'),
          (h(14) + 1.5, K.P(K.MOLE, me=(-.34, .1, .9), md=(.34, .1, .86)), xy(b1 + V((0, -.40, 0)), 1.12), vb, -8, 4, 'susto'), (h(15) - 1, K.P(K.MOLE, me=(-.30, -.1, .7), md=(.34, .0, .72)), xy(b1 + V((0, -.36, 0)), 1.35), vb + 14, -16, 10, 'susto'), (h(15) + .4, K.ARCO, xy(b1 + V((0, -.3, 0)), 1.55), vb + 10, -24, 8, 'susto'), (h(15) + 2, K.MOLE, xy(b1 + V((.75, -.75, 0)), -.62), vb + 10, -82, 0, 'susto'), (h(15) + 5, K.MOLE, xy(b1 + V((.85, -.65, 0)), -.30), vb + 20, -70, 10, 'susto'), (h(15) + 9, K.MOLE, xy(b1 + V((.95, -.55, 0)), -.64), vb + 20, -84, 0, 'susto')]
    b += final(b, 95, h(15) + 11); L.append(dict(p=B0, alt=1.86, ks=b, hum=('deboche', 'susto', 'raiva')))
    # C: apanha a primeira sequência inteira
    cgu = rumo_perto(c1, (0, 0), gC); c = antes(C0, [(0, K.RI, 0, 0, 'deboche'), (12, K.RI, 0, 0, 'deboche'), (40, K.APONTA, 0, 0, 'deboche'), (60, K.RI, 0, 0, 'deboche'), (72, K.PROTEGE, 0, 0, 'susto')])
    p = lambda d: xy(c1 + u * d)
    c += [(80, K.PROTEGE, p(.05), cgu, 0, 0, 'susto'), (96, K.PROTEGE, p(0), cgu, 0, 0, 'susto'), (104, GUARDA, p(0), cgu, 0, 0, 'raiva'), (h(4) - .4, K.CARGA_D, p(0), cgu, 0, 0, 'raiva'), (h(4) + .7, K.CABECA, p(.08), cgu, 0, 0, 'susto'), (h(4) + 4.6, K.CABECA, p(.10), cgu, 0, 0, 'susto'), (h(4) + 5.7, K.espelho(K.CABECA), p(.20), cgu, 0, 0, 'susto'), (h(5) - .4, K.espelho(K.CABECA), p(.22), cgu, 0, 0, 'susto'),
          (h(5) + .7, K.P(K.CABECA, tor=(-70, -10, -20), cab=(-70, -20)), p(.28), cgu - 20, 0, 0, 'susto'), (h(5) + 4.6, K.P(K.CABECA, tor=(-50, 10, -10), cab=(-40, 0)), p(.30), cgu - 10, 0, 0, 'susto'), (h(5) + 5.7, K.BARRIGA, p(.38), cgu, 0, 0, 'susto'), (h(6) - .4, K.BARRIGA, p(.42), cgu, 0, 0, 'susto')]
    c += lancado(h(6), p(.46), (-.80, .62), .9, 3.0, cgu, -1, 20, 60, K.BARRIGA); c += final(c, 150); L.append(dict(p=C0, alt=1.72, ks=c, hum=('deboche', 'susto', 'raiva')))
    # D: ataca pelas costas, erra, apanha, sobe e é derrubado
    dg = rumo_perto(d1, h6, gD); q = lambda s, z=0.: xy(d1 + dd * s, z)
    d = antes(D0, [(0, K.RI, 0, 0, 'deboche'), (30, K.RI, 0, 0, 'deboche'), (60, K.APONTA, 0, 0, 'deboche'), (72, K.PROTEGE, 0, 0, 'susto')])
    d += [(82, K.PROTEGE, (1.6, 3.2, 0), gD, 0, 0, 'susto'), (100, GUARDA, (1.5, 3.1, 0), gD, 0, 0, 'raiva'), (h(6) - 8, K.CORRE, q(1.4), dg, 0, 0, 'raiva'), (h(6) + 1, K.CARGA_D, q(.10), dg, 0, 0, 'raiva'), (h(6) + 4, K.CARGA_D, q(.02), dg, 0, 0, 'raiva'), (h(6) + 5.6, K.CRUZADO_D, q(-.04), dg, 0, 0, 'raiva'), (h(7) - .4, K.CRUZADO_D, q(-.04), dg, 0, 0, 'raiva'),
          (h(7) + .7, K.BARRIGA, q(.08), dg, 0, 0, 'susto'), (h(7) + 4.6, K.BARRIGA, q(.10), dg, 0, 0, 'susto'), (h(7) + 5.7, K.P(K.CABECA, tor=(-60, 0, -14), cab=(-60, -10)), q(.14), dg, 0, 0, 'susto'), (h(8) - .3, K.P(K.CABECA, tor=(-40, 20, -8)), q(.14), dg, 0, 0, 'susto'),
          (h(8) + 2.6, K.ARCO, q(.14, .10), dg, 14, 0, 'susto'), (h(9) - 1, K.ARCO, q(.10, 1.52), dg, 30, 0, 'susto'), (h(9) + .8, K.BARRIGA, q(.12, 1.58), dg, 10, -20, 'susto'), (h(10) - 1, K.MOLE, q(.14, 1.66), dg, -20, 0, 'susto'), (h(10) + .6, K.BARRIGA, q(.10, 1.50), dg, -50, 0, 'susto'), (h(10) + 3, K.MOLE, q(.02, -.64), dg, -84, 0, 'susto'), (h(10) + 8, K.ARCO, (d1.x + .9, d1.y + 1.2, .35), dg, -120, 30, 'susto'), (h(10) + 14, K.MOLE, (d1.x + 1.9, d1.y + 2.5, -.62), dg, -84, 40, 'susto')]
    d += final(d, -35); L.append(dict(p=D0, alt=1.66, ks=d, hum=('deboche', 'susto', 'raiva')))
    # E: corre para cima em h12 e é chutado
    ve = rumo_perto(e1, hs, gE); e = antes(E0, [(0, K.APONTA, 0, 0, 'raiva'), (30, K.RI, 0, 0, 'deboche'), (72, K.PROTEGE, 0, 0, 'susto')])
    e += lancado(72, xy(E0), (-1, .5), .9, 3.0, gE, 0, 24); w = V((-.95, .30, 0)).normalized()
    e += [(140, *e[-1][1:]), (160, K.ESQUIVA, xy(e1 + w * 2.6), ve, 0, 0, 'raiva'), (h(11) + 1, K.CORRE, xy(e1 + w * .9), ve, 0, 0, 'raiva'), (h(12) - 2, K.CARGA_D, xy(e1), ve, 0, 0, 'raiva'), (h(12) - .3, K.P(K.CARGA_D, md=(.10, .14, .80)), xy(e1), ve, 0, 0, 'raiva')]
    e += lancado(h(12), xy(e1 + w * .05), (-.95, .35), .8, 2.8, ve, -1, 19, -50, K.P(K.CABECA, tor=(60, -10, 24), cab=(60, -20))); e += final(e, 210); L.append(dict(p=E0, alt=1.70, ks=e, hum=('deboche', 'susto', 'raiva')))
    for x in L: x['ks'].sort(key=lambda k: k[0])
    return L

# ---------- materiais de efeito ----------
def no(n, tipo, **k):
    x = n.new(tipo)
    for a, b in k.items(): setattr(x, a, b)
    return x
def brilho(nome, cor, forca, por_atributo=False):
    """Emissão com transparência na borda; por_atributo: o valor 'a' do vértice controla a opacidade."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o, mi, tr, em = no(n, 'ShaderNodeOutputMaterial'), no(n, 'ShaderNodeMixShader'), no(n, 'ShaderNodeBsdfTransparent'), no(n, 'ShaderNodeEmission'); em.inputs[0].default_value = (*cor, 1); em.inputs[1].default_value = forca
    if por_atributo: a = no(n, 'ShaderNodeAttribute', attribute_name='a'); l.new(a.outputs['Fac'], mi.inputs[0])
    else:
        w = no(n, 'ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; i = no(n, 'ShaderNodeMath', operation='POWER'); i.inputs[1].default_value = 2.; oi = no(n, 'ShaderNodeObjectInfo'); k = no(n, 'ShaderNodeMath', operation='MULTIPLY')
        l.new(w.outputs['Facing'], i.inputs[0]); l.new(i.outputs[0], k.inputs[0]); l.new(oi.outputs['Alpha'], k.inputs[1]); l.new(k.outputs[0], mi.inputs[0])
    l.new(tr.outputs[0], mi.inputs[1]); l.new(em.outputs[0], mi.inputs[2]); l.new(mi.outputs[0], o.inputs[0]); return m
def fumaca(nome, cor):
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.surface_render_method = 'BLENDED'; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = 1
    w = no(n, 'ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; i = no(n, 'ShaderNodeMath', operation='SUBTRACT'); i.inputs[0].default_value = 1; p = no(n, 'ShaderNodeMath', operation='POWER'); p.inputs[1].default_value = 1.6; t = no(n, 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.4; t.inputs['Detail'].default_value = 5; c = no(n, 'ShaderNodeTexCoord')
    r = no(n, 'ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; oi = no(n, 'ShaderNodeObjectInfo'); k1, k2 = no(n, 'ShaderNodeMath', operation='MULTIPLY'), no(n, 'ShaderNodeMath', operation='MULTIPLY')
    l.new(w.outputs['Facing'], i.inputs[1]); l.new(i.outputs[0], p.inputs[0]); l.new(c.outputs['Object'], t.inputs['Vector']); l.new(t.outputs[0], r.inputs[0]); l.new(p.outputs[0], k1.inputs[0]); l.new(r.outputs[0], k1.inputs[1]); l.new(k1.outputs[0], k2.inputs[0]); l.new(oi.outputs['Alpha'], k2.inputs[1]); l.new(k2.outputs[0], b.inputs['Alpha']); return m

def fogo(nome, raio, alto, escala, giro=0., forca=4.5, base=.85, topo=.25, atras=True, tons=None, pe=0.):
    """Fogo volumétrico: ruído que sobe, mais estreito em cima, branco no miolo e vermelho na borda.
    giro > 0 torce o ruído em volta do eixo (tornado). atras: só queima atrás do boneco, para não apagar a silhueta."""
    bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=2, vertices=32); o = bpy.context.object; o.name = nome; o.scale = (raio, raio, alto / 2)
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); out = no(n, 'ShaderNodeOutputMaterial'); em = no(n, 'ShaderNodeEmission'); l.new(em.outputs[0], out.inputs['Volume']); o.data.materials.append(m); o.visible_shadow = False
    tc = no(n, 'ShaderNodeTexCoord'); T, A, CX, CY = (no(n, 'ShaderNodeValue', name=x, label=x) for x in ('tempo', 'forca', 'camx', 'camy')); A.outputs[0].default_value = 1
    def M(op, a, b=None, c=None):
        x = no(n, 'ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[0]
    s = no(n, 'ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], s.inputs[0]); X, Y, Z = s.outputs; r = M('SQRT', M('ADD', M('MULTIPLY', X, X), M('MULTIPLY', Y, Y))); vetor = tc.outputs['Object']
    if giro:
        vr = no(n, 'ShaderNodeVectorRotate', rotation_type='Z_AXIS'); l.new(vetor, vr.inputs['Vector']); l.new(M('ADD', M('MULTIPLY', Z, giro), M('MULTIPLY', T.outputs[0], 2.6)), vr.inputs['Angle']); vetor = vr.outputs[0]
    cb = no(n, 'ShaderNodeSeparateXYZ'); l.new(vetor, cb.inputs[0]); co = no(n, 'ShaderNodeCombineXYZ'); razao = alto / 2 / raio
    l.new(M('MULTIPLY', cb.outputs[0], escala), co.inputs[0]); l.new(M('MULTIPLY', cb.outputs[1], escala), co.inputs[1]); l.new(M('SUBTRACT', M('MULTIPLY', Z, escala * razao * (.45 if not giro else .9)), M('MULTIPLY', T.outputs[0], escala * (.9 if not giro else .5))), co.inputs[2])
    t = no(n, 'ShaderNodeTexNoise'); t.inputs['Detail'].default_value = 5; t.inputs['Roughness'].default_value = .6; t.inputs['Distortion'].default_value = .9; t.inputs['Scale'].default_value = 1; l.new(co.outputs[0], t.inputs['Vector'])
    z01 = M('MULTIPLY_ADD', Z, .5, .5); borda = M('SUBTRACT', M('SUBTRACT', base, M('MULTIPLY', z01, base - topo)), r)           # positivo dentro da chama
    val = M('ADD', M('MULTIPLY', borda, 1.5), M('MULTIPLY_ADD', t.outputs[0], 2.7, -1.45)); val = M('SUBTRACT', val, M('MULTIPLY', M('POWER', z01, 3), .9))
    if pe: val = M('SUBTRACT', val, M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', pe, z01), 0), 9.))      # some embaixo, para não mostrar o fundo reto no ar
    if atras: val = M('SUBTRACT', val, M('MULTIPLY', M('MAXIMUM', M('ADD', M('MULTIPLY', X, CX.outputs[0]), M('MULTIPLY', Y, CY.outputs[0])), 0), 5))
    rp = no(n, 'ShaderNodeValToRGB'); e = rp.color_ramp.elements; tons = tons or [(0, (.25, .004, .002)), (.25, (1, .05, .005)), (.55, (1, .26, .02)), (.85, (1, .75, .28))]
    e[0].position, e[0].color = tons[0][0], (*tons[0][1], 1); e[1].position, e[1].color = tons[-1][0], (*tons[-1][1], 1)
    for p, c in tons[1:-1]: e.new(p).color = (*c, 1)
    v01 = M('MULTIPLY', val, 1.0); l.new(v01, rp.inputs[0]); l.new(rp.outputs[0], em.inputs[0]); l.new(M('MULTIPLY', M('MULTIPLY', M('MAXIMUM', val, 0), forca), A.outputs[0]), em.inputs[1]); return o, T.outputs[0], A.outputs[0], CX.outputs[0], CY.outputs[0]
def kv(s, f, v): s.default_value = v; s.keyframe_insert('default_value', frame=f)

# ---------- câmera ----------
def planos(H, Bs):
    """Cada plano: (primeiro frame, função do frame -> posição, alvo, lente, inclinação). A câmera persegue a ação com atraso."""
    A, B, Cc, D, E = Bs; peito = lambda a, f: a.esqueleto(tau(f))['e2']
    def segue(*quem, janela=5):
        def g(f, f0):
            fs = [max(f0, f + k) for k in range(-janela, 3)]; p = [sum((peito(a, x) for a in quem), V((0, 0, 0))) / len(quem) for x in fs]; return sum(p, V((0, 0, 0))) / len(p)
        return g
    def polar(alvo, ks):
        """ks: (frame, azimute, altura da câmera, distância, lente, inclinação, sobe alvo). Azimute 0 olha para a escola."""
        c = K.Curva([k[0] for k in ks], [k[1:] for k in ks]); f0 = ks[0][0]
        def g(f): az, z, d, mm, rr, sb = c(f); t = alvo(f, f0); a = math.radians(az); return V((t.x + math.sin(a) * d, t.y - math.cos(a) * d, z)), t + V((0, 0, sb)), mm, rr
        return g
    def livre(ks):
        c = K.Curva([k[0] for k in ks], [[*k[1], *k[2], *k[3:]] for k in ks]); return lambda f: (lambda v: (V(v[:3]), V(v[3:6]), v[6], v[7]))(c(f))
    def pouso(f, f0):      # sai do par e fica só no menino quando o outro é jogado longe
        a, b = segue(H, D, janela=3)(f, f0), segue(H, janela=2)(f, f0); return a.lerp(b, suave(h(10) + 4, h(10) + 10, f))
    fixo = lambda p: (lambda f, f0: V(p))
    return [(0, livre([(0, (.78, -3.1, 1.85), (.02, .15, .80), 27, -5), (14, (.55, -2.6, 1.55), (.0, .05, .70), 28, -8), (24, (.45, -2.3, 1.2), (-.05, -.05, .60), 29, -7)])),
            (24, livre([(24, (.50, -2.0, .38), (-.08, -.15, .60), 28, 5), (54, (.18, -1.62, .50), (-.08, -.2, .72), 31, 1), (72, (.10, -1.62, .55), (-.08, -.2, .84), 30, 0)])),
            (72, livre([(72, (.95, -2.9, .32), (0, .2, 1.45), 20, 8), (84, (.25, -2.9, .26), (0, .2, 1.42), 20, 4), (100, (-.75, -2.6, .32), (0, .3, 1.35), 21, -5)])),
            (100, polar(segue(H, Cc), [(100, -62, .50, 2.8, 22, 9, .0), (111, -52, .70, 2.3, 24, 6, .05), (121, -44, .60, 2.2, 25, -5, .05), (131, -34, .45, 2.5, 23, -9, .05), (136, -30, .45, 2.8, 22, -9, .05)])),
            (136, polar(segue(H, D), [(136, -24, .95, 2.2, 24, -6, .0), (144, -14, .55, 2.0, 26, -9, .05), (150, -6, .30, 2.1, 24, -10, .15), (153, -4, .26, 2.4, 22, -10, .2)])),
            (153, polar(pouso, [(153, 34, .45, 2.7, 21, 12, .1), (160, 24, .85, 2.3, 24, 9, .0), (169, 8, 1.35, 2.2, 25, 5, .0), (174, 2, .85, 3.1, 22, -4, .0), (184, -10, .55, 3.0, 22, -6, .1)])),
            (184, polar(segue(H, E), [(184, 22, .42, 2.2, 25, 9, .05), (190, 10, .50, 2.1, 26, 8, .05), (194, 4, .5, 2.3, 25, 6, .05)])),
            (194, polar(segue(H, A), [(194, -26, .80, 2.1, 25, -8, .0), (199, -20, .60, 2.0, 26, -9, .05), (206, -14, .45, 3.0, 23, -8, .1)])),
            (206, polar(segue(H, B), [(206, 38, .55, 2.6, 24, 8, .0), (214, 28, .40, 2.3, 26, 5, .12), (221, 20, .42, 2.9, 23, 3, -.1), (228, 16, .5, 3.1, 22, 0, .0)])),
            (228, polar(fixo(hs + V((0, 0, 1.45))), [(228, -22, .24, 4.1, 21, -6, -.1), (247, -2, .20, 3.5, 21, 0, .15), (250, -2, .20, 3.8, 19, 2, .15), (264, 4, .30, 3.3, 23, 3, -.25)])),
            (264, polar(segue(H), [(264, 16, .42, 2.7, 24, 5, .1), (280, 6, .50, 2.1, 27, 0, .12), (300, 0, .62, 1.5, 31, 0, .22)]))]

def escola_em_volta():
    C.escola(); par, lage, ac = mat('predio', (.05, .05, .09), .9), mat('predio2', (.03, .03, .05), .9), mat('janela_longe', (1, .62, .25), .5, 1.2); rr = random.Random(4)
    for i in range(34):
        a = i / 34 * 2 * math.pi; x, y = 27 * math.cos(a), 27 * math.sin(a) + 2
        if y > 13 and abs(x) < 17: continue
        z = rr.uniform(4, 11); w = rr.uniform(3.2, 5.5); o = C.caixa((x, y, z / 2), (w, 2.5, z), par if i % 2 else lage, (0, 0, a + math.pi / 2))
        for _ in range(7):
            k = V((rr.uniform(-.4, .4) * w, 1.28, rr.uniform(-.4, .42) * z)); p = V((x, y, z / 2)) + Matrix.Rotation(a + math.pi / 2, 3, 'Z') @ k; C.caixa(p, (.5, .06, .7), ac, (0, 0, a + math.pi / 2))

def montar(a):
    s = bpy.context.scene; dados = dict(golpes=sorted(GOLPES.items()), drop=DROP)
    # céus: fim de tarde e noite de tempestade. No poder e no final, o mundo quase apaga, como na referência
    C.mundo(True); n, l = s.world.node_tree.nodes, s.world.node_tree.links; bg = n['Background']; r2 = next(x for x in n if x.type == 'VALTORGB'); r1 = no(n, 'ShaderNodeValToRGB'); l.new(r2.inputs[0].links[0].from_socket, r1.inputs[0])
    for rp, cs in ((r1, [(0, (1, .42, .1)), (.14, (.85, .2, .035)), (.36, (.28, .05, .035)), (.7, (.045, .015, .035))]), (r2, [(0, (.30, .16, .42)), (.12, (.13, .10, .34)), (.34, (.035, .04, .15)), (.7, (.006, .008, .035))])):
        e = rp.color_ramp.elements
        while len(e) > 2: e.remove(e[1])
        e[0].position, e[0].color = cs[0][0], (*cs[0][1], 1); e[1].position, e[1].color = cs[-1][0], (*cs[-1][1], 1)
        for p, c in cs[1:-1]: e.new(p).color = (*c, 1)
    mx = no(n, 'ShaderNodeMix', data_type='RGBA'); l.new(r1.outputs[0], mx.inputs[6]); l.new(r2.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], bg.inputs[0])
    for f, v in ((24, 0), (66, .8), (72, 1)): kv(mx.inputs[0], f, v)
    escuro = ((0, 1.), (30, .9), (70, .35), (74, .10), (96, .16), (104, .85), (h(14), .85), (h(14) + 4, .35), (h(15), .35), (h(15) + 4, .8), (h(16), .8), (h(17), .12), (h(18) - 1, .08), (h(18) + 12, .5), (300, .8))
    for f, v in escuro: kv(bg.inputs[1], f, v * 1.15)
    escola_em_volta()
    def luz(args, ks):
        o = C.luz(*args)
        for f, v in ks: o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
        return o
    luz(('SUN', (-9, 3.5, 5), (0, 0, 0), (1, .50, .22), 5, .02), ((0, 5), (30, 4.4), (66, 1.2), (72, 0), (300, 0)))
    luz(('AREA', (3, -5, 4), (0, .5, .6), (.5, .5, 1), 260, 4), ((0, 260), (66, 110), (72, 0)))
    for pos, cor, f0 in (((5, -7, 6), (.55, .66, 1), 900), ((-5, 9, 6), (.30, .42, 1), 2400), ((7, 8, 4), (.55, .35, 1), 1300)): luz(('AREA', pos, (hs.x, hs.y, 1), cor, 0, 4), [(71, 0)] + [(f, f0 * v) for f, v in escuro if f >= 72])
    lh = luz(('POINT', (0, 0, 1), (0, 0, 0), (1, .30, .10), 0, .35), ((71, 0),)); li = luz(('POINT', (0, 0, 1), (0, 0, 0), (1, .85, .65), 0, .25), ((0, 0),))
    # personagens
    her = mat('heroi', (.008, .007, .009), .42, borda=(1, .20, .06), forca_borda=1.5); bul = mat('valentao', (.13, .13, .17), .5, borda=(.50, .60, 1), forca_borda=.9); ob = mat('olho_branco', (1, 1, 1), .5, 1.8); oa = mat('olho_amarelo', (1, .66, .08), .5, 1.8); az = mat('cachecol', (.02, .12, .75), .7)
    H = Ator(1.32, sorted(roteiro_heroi(), key=lambda k: k[0]), tau, her, ob, ('medo', 'susto', 'raiva'), 1.05, 1.22); cach = Cachecol(az, (1.05, .80), .06); Bs = [Ator(b['alt'], b['ks'], tau, bul, oa, b['hum']) for b in roteiro_valentoes()]
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .05; PL = planos(H, Bs); corte = [p[0] for p in PL][1:]; cams = {}
    for f in range(-1, FIM + 2):
        i = max(k for k, p in enumerate(PL) if p[0] <= max(0, f)); cp, al, mm, rr = PL[i][1](max(0, f)); rng = random.Random(f * 17 + 3); tr = sum({1: .022, 2: .045, 3: .10}[g] * math.exp(-(f - k) / 4) for k, g in GOLPES.items() if f >= k)
        sac = lambda: V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * tr; cp = cp + sac() * .5; cp.z = max(.13, cp.z); q = (al + sac() - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(rr + rng.uniform(-22, 22) * tr))
        zm = sum({1: .05, 2: .10, 3: .20}[g] * max(0, 1 - (f - k) / (3 + g)) for k, g in GOLPES.items() if 0 <= f - k < 3 + g); cams[f] = (cp, q, mm * (1 + zm)); chave(cam, f, cp, q); cam.data.lens = mm * (1 + zm); cam.data.keyframe_insert('lens', frame=f)      # o soco de zoom, com desfoque de movimento, vira desfoque radial
    # barra
    br = C.barra(V((0, 0, 0)), .58, .999, cam); cor_barra = bpy.data.materials['barra_cor'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']; fundo, branco = bpy.data.materials['barra_fundo'], bpy.data.materials['barra_aro']; hb = .58 * .17; txt = {}
    for o in [x for x in br.children if x.data.name.startswith('txt') and '%' in x.data.body]: bpy.data.objects.remove(o)
    nivel = lambda f: .72 + .08 * suave(6, 10, f) + .10 * suave(14, 18, f) + .09 * suave(36, 64, f) + .01 * suave(64, 67, f)
    for v in sorted({round(nivel(f) * 100) for f in range(110)}):
        txt[v] = [C.texto(f'{v}%', hb * .95, branco, 'RIGHT'), C.texto(f'{v}%', hb * .95, fundo, 'RIGHT', contorno=.007)]
        for o, z in zip(txt[v], (.02, .014)): o.location = (.29, hb * 1.35, z); o.parent = br
    enche = [o for o in br.children if o.data.materials[0].name in ('barra_cor', 'barra_brilho')]
    def grupo(criar):
        antes = set(bpy.data.objects); criar(); L = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new('grupo', None); bpy.context.collection.objects.link(e)
        for o in L: o.parent = e
        return e, L
    C.R.seed(9); raios = [grupo(lambda: C.raio(V((0, .05, 1.0)), V((R.uniform(-1.3, .6), 1.2, 7.8)))) for _ in range(5)]
    rachas = [(grupo(lambda: C.rachaduras((0, 0, 0), t))[0], f, p) for f, p, t in ((DROP, V((0, 0, 0)), 3.0), (h(10) + 3, d1, 2.2), (h(15) + 2, b1 + V((.75, -.75, 0)), 1.5), (h(18), hs, 4.2))]
    fg, T1, A1, X1, Y1 = fogo('fogo', .80, 2.5, 2.3); tor, T2, A2, X2, Y2 = fogo('tornado', 1.5, 5.2, 2.0, giro=3.2, forca=7, base=.50, topo=.92, atras=True); col, T3, A3, _, _ = fogo('coluna', .6, 7, 1.6, giro=2, forca=26, base=.8, topo=.7, atras=False, tons=[(0, (1, .25, .06)), (.3, (1, .6, .3)), (.6, (1, .9, .75)), (.9, (1, 1, 1))])
    # raiozinhos no corpo
    el1, el2 = mat('arco1', (1, .62, .55), .5, 4), mat('arco2', (1, .06, .03), .5, 2.2, alfa=.5); arcos = []
    def arco():
        a0 = R.uniform(0, 6.28); p = V((math.cos(a0) * .16, math.sin(a0) * .16, R.uniform(-.45, .65))); q = p + V((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.45, .45))); g = C.zigue(p, q, 7, .10); k = [.5, 1, 1, .9, .7, .45, .2, .05]; C.tubo(g, .009, el1, k); C.tubo(g, .022, el2, k)
    for _ in range(16): arcos.append(grupo(arco))
    # impacto: estrela chapada, riscos e rastro do golpe
    est_b, est_c = mat('estrela', (1, .97, .88), .5, 1.6), mat('estrela_borda', (1, .22, .03), .5, 1.5); risco = brilho('risco2', (1, .86, .66), 3.2, True); rastro_h, rastro_h2, rastro_v = brilho('rastro_h', (1, .34, .07), 2.4, True), brilho('rastro_h2', (1, .93, .78), 2.2, True), brilho('rastro_v', (.75, .85, 1), 1.2, True)
    def malha(nome, vs, fs, m, al=None):
        o = C.obj_malha(nome, vs, fs, m)
        if al: at = o.data.attributes.new('a', 'FLOAT', 'POINT'); at.data.foreach_set('value', al)
        o.visible_shadow = False; return o
    def so_no(o, f): ver(o, f - 1, False); ver(o, f, True); ver(o, f + 1, False)
    def plano_cam(f): cp, q, _ = cams[f]; return q @ V((1, 0, 0)), q @ V((0, 1, 0)), cp
    def estrela(p, f, tam, rng):
        X, Y, cp = plano_cam(f); c = p + (cp - p).normalized() * .30; np_ = rng.randint(8, 11); a0 = rng.uniform(0, 6)
        for k, m, z in ((1.28, est_c, 0), (1, est_b, .012)):
            vs = [c + (cp - p).normalized() * z]; r2 = random.Random(f * 7 + int(tam * 100))
            for i in range(np_ * 2): an = a0 + math.pi * i / np_ + r2.uniform(-.1, .1); r = tam * k * (r2.uniform(.65, 1.5) if i % 2 == 0 else r2.uniform(.28, .42)); vs.append(vs[0] + X * math.cos(an) * r + Y * math.sin(an) * r)
            so_no(malha('estrela', vs, [(0, 1 + i, 1 + (i + 1) % (2 * np_)) for i in range(2 * np_)], m), f)
    def riscos(p, f, r0, r1, nr, rng):
        X, Y, cp = plano_cam(f); c = p + (cp - p).normalized() * .22; vs, fs, al = [], [], []
        for _ in range(nr):
            an = rng.uniform(0, 6.283); d = X * math.cos(an) + Y * math.sin(an); w = X * -math.sin(an) + Y * math.cos(an); a1_, b1_ = r0 * rng.uniform(.8, 1.3), r1 * rng.uniform(.6, 1.2); e = rng.uniform(.006, .015) * r1; i = len(vs); m_ = (a1_ * .65 + b1_ * .35)
            vs += [c + d * a1_, c + d * m_ + w * e, c + d * b1_, c + d * m_ - w * e]; fs += [(i, i + 1, i + 2, i + 3)]; al += [.1, 1, 0, 1]
        so_no(malha('riscos', vs, fs, risco, al), f)
    def rastro(at, membro, f, jan, larg, m, m2=None):
        """Meia-lua de ar que segue o punho ou o pé, calculada no caminho real do golpe."""
        for g in range(f - 1, f + 5):
            t1 = min(tau(g + .4), tau(f) + .25); t0 = t1 - jan * (1 if g <= f + 1 else 1 - .22 * (g - f - 1)); ns = 18; dens = [at.esqueleto(t0 + (t1 - t0) * i / 47) for i in range(48)]; ac = np.concatenate([[0], np.cumsum([(dens[i + 1][membro] - dens[i][membro]).length for i in range(47)])]); pts = []
            for k_ in range(ns):
                x_ = float(np.interp(ac[-1] * k_ / (ns - 1), ac, np.arange(48))); i_ = min(46, int(x_)); w_ = x_ - i_; pts.append({c_: dens[i_][c_].lerp(dens[i_ + 1][c_], w_) for c_ in (membro, 'cl', 'q')})
            X, Y, cp = plano_cam(g); vis = 1 if g <= f + 1 else max(0, 1 - .28 * (g - f - 1)); L = [J[membro] for J in pts]
            if (L[-1] - L[0]).length < .12: continue
            for mm_, esc, av in ((m, 1., .75), (m2, .45, 1.)):
                if mm_ is None: continue
                vs, al = [], []
                for i in range(ns):
                    u_ = i / (ns - 1); tg = L[min(ns - 1, i + 1)] - L[max(0, i - 1)]; vw = cp - L[i]; w = tg.cross(vw); w = w.normalized() if w.length > 1e-6 else Y; b = pts[i]['cl'] if membro[0] == 'm' else pts[i]['q']
                    if w.dot(b - L[i]) < 0: w = -w
                    lg = larg * esc * (u_ ** .9) * (1 - u_ ** 5 * .85) * 1.25; vs += [L[i] - w * lg * .30, L[i] + w * lg * .25, L[i] + w * lg]; al += [av * vis * u_ ** 1.2, av * vis * u_ * .85, 0]
                so_no(malha('rastro', vs, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(ns - 1) for k in (0, 1)], mm_, al), g)
    J = lambda at, f: at.esqueleto(tau(f)); A_, B_, C_, D_, E_ = Bs; contato = {6: J(H, 6)['cab'], 14: J(H, 14)['e2'], h(4): J(C_, h(4) + .4)['cab'], h(4) + 5: J(C_, h(4) + 5.3)['cab'], h(5): J(C_, h(5) + .3)['cab'], h(5) + 5: J(C_, h(5) + 5.3)['e1'], h(6): J(C_, h(6))['e2'], h(7): J(D_, h(7) + .2)['e1'], h(7) + 5: J(D_, h(7) + 5.3)['cab'], h(8): J(D_, h(8))['cab'],
        h(9): J(D_, h(9) + .2)['e2'], h(10): J(D_, h(10))['e2'], h(10) + 3: V((d1.x, d1.y, .1)), h(12): J(E_, h(12))['e2'], h(13): J(A_, h(13) + .3)['cab'], h(13) + 5: J(A_, h(13) + 5)['cab'], h(14): J(H, h(14) + 1)['md'], h(15) + 2: J(B_, h(15) + 2)['q'] * 1}
    for f, p in contato.items():
        g = GOLPES[f]; rng = random.Random(f); tam = {1: .17, 2: .24, 3: .34}[g]
        for k, e in enumerate((1, 1.45, 1.1) if g < 3 else (1, 1.5, 1.35, .8)): estrela(p, f + k, tam * e, rng)
        for k in range(1, 4 + g): riscos(p, f + k, tam * (.9 + .55 * k), tam * (2.0 + .9 * k), 9 + 4 * g, rng)
    M_ = 'md'; m_ = 'me'
    for at, mb, f, jan, lg in ((H, m_, h(4), 1.8, .22), (H, M_, h(4) + 5, 1.8, .24), (H, m_, h(5), 2.2, .34), (H, 'jd', h(5) + 5, 2.0, .24), (H, 'fd', h(6), 2.6, .50), (H, M_, h(7), 1.8, .26), (H, m_, h(7) + 5, 2.0, .32), (H, M_, h(8), 2.6, .40), (H, 'fd', h(9), 2.6, .52), (H, M_, h(10), 2.2, .50), (H, 'fd', h(12), 2.6, .50), (H, m_, h(13), 1.8, .24), (H, M_, h(13) + 5, 2.2, .36), (H, M_, h(15) + 2, 2.4, .40)): rastro(at, mb, f, jan, lg, rastro_h, rastro_h2)
    for at, mb, f, jan, lg in ((Bs[1], M_, 6, 1.8, .26), (Bs[0], 'fd', 14, 2.2, .34), (Bs[3], M_, h(6) + 6, 2.0, .34)): rastro(at, mb, f, jan, lg, rastro_v)
    # faíscas com gravidade
    fa1, fa2 = mat('faisca1', (1, .80, .45), .5, 4), mat('faisca2', (1, .25, .05), .5, 4)
    def faiscas(p, f, nr, v0, vida):
        for i in range(nr):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.5, 1))).normalized() * v0 * R.uniform(.35, 1); o = bola(fa1 if i % 3 else fa2); o.visible_shadow = False; e = R.uniform(.005, .011); T = int(vida * R.uniform(.6, 1.1)); ver(o, f - 1, False)
            for k in range(T + 1):
                t = k * (1 if k < 2 else .85); q = p + d * (t * .9 ** (t * .35)) + V((0, 0, -.0042 * t * t)); vv = d * .9 ** (t * .35) + V((0, 0, -.0084 * t))
                if q.z < .02: q.z = .02
                chave(o, f + k, q, vv.to_track_quat('Z', 'Y'), (e * (1 - k / (T + 1)), e * (1 - k / (T + 1)), max(e, vv.length * .5 * (1 - .6 * k / T)))); ver(o, f + k, True)
            ver(o, f + T + 1, False)
    for f, p in contato.items(): faiscas(p, f, {1: 8, 2: 14, 3: 24}[GOLPES[f]] if f > 20 else 4, {1: .11, 2: .16, 3: .24}[GOLPES[f]], 15)
    faiscas(V((0, 0, .3)), DROP, 46, .30, 22); faiscas(hs + V((0, 0, 1.4)), h(18), 60, .38, 24)
    # poeira e pedras de impacto
    fum = fumaca('poeira', (.34, .30, .34)); pm = mat('pedra', (.16, .14, .17), .9, borda=(.5, .55, 1), forca_borda=.5)
    def alfa(o, f, v): o.color = (1, 1, 1, v); o.keyframe_insert('color', frame=f)
    def poeira(p, f, nr, r, T, sobe=.25):
        for i in range(nr):
            a_ = i / nr * 6.283 + R.uniform(-.3, .3); o = bola(fum); o.visible_shadow = False; ver(o, f - 1, False); ver(o, f, True); ver(o, f + T, False); r0 = R.uniform(.16, .34) * (.6 + .25 * r); al = R.uniform(.5, .85); rot = Quaternion(V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), R.uniform(0, 6))
            for k in range(0, T + 1, 2): u_ = 1 - math.exp(-k / 5); chave(o, f + k, V((p.x, p.y, 0)) + V((math.cos(a_) * r * u_, math.sin(a_) * r * u_, .08 + sobe * u_ * R.uniform(.9, 1.1))), rot, (r0 * (.5 + 1.5 * u_),) * 3); alfa(o, f + k, al * (1 - k / T) ** 1.3)
    def pedras(p, f, nr, v0):
        for _ in range(nr):
            a_ = R.uniform(0, 6.283); d = V((math.cos(a_) * R.uniform(.3, 1), math.sin(a_) * R.uniform(.3, 1), R.uniform(1, 2.1))) * v0; o = C.pedra(p, R.uniform(.03, .11), pm); ver(o, f - 1, False); ver(o, f, True); ex = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); t0 = tau(f)
            for k in range(0, 46):
                t = tau(f + k) - t0; z = d.z * t - .0052 * t * t
                if z < 0 and t > 1: break
                chave(o, f + k, V((p.x, p.y, .02)) + V((d.x * t, d.y * t, z)), Quaternion(ex, t * .28))
    for f, p, r, nr in ((DROP, V((0, 0, 0)), 1.9, 16), (100, V((0, 0, 0)), .8, 7), (h(6) + 18, c1 + V((-2.1, 2.0, 0)), .7, 6), (h(10) + 3, d1, 1.7, 16), (h(11) + 1, hs, .9, 8), (h(12) + 17, e1 + V((-2.3, .9, 0)), .7, 6), (h(15) + 2, b1 + V((.75, -.75, 0)), 1.4, 13), (h(18), hs, 3.6, 24), (h(20), hs, 1.0, 9)): poeira(p, f, nr, r, 26)
    for f, p, nr, v in ((DROP, V((0, 0, 0)), 26, .085), (h(10) + 3, d1, 24, .075), (h(15) + 2, b1 + V((.75, -.75, 0)), 18, .065), (h(18), hs, 40, .12)): pedras(p, f, nr, v)
    # ondas de choque
    onda, casca = brilho('onda2', (1, .55, .30), 2.2), brilho('casca', (1, .80, .62), 3.2); domos = []
    for f, p, r, T in ((DROP, V((0, 0, .6)), 5.5, 12), (h(18), hs + V((0, 0, 1.6)), 13, 15)):
        o = bola(casca); o.visible_shadow = False; domos.append(o); ver(o, f - 1, False)
        for k in range(T + 1): u_ = 1 - (1 - k / T) ** 2.2; chave(o, f + k, p, None, (.12 + r * u_,) * 3); alfa(o, f + k, (1 - k / T) ** 1.2); ver(o, f + k, True)
        ver(o, f + T + 1, False)
    for f, p, r, T in ((DROP, V((0, 0, .05)), 6, 11), (h(8), V((d1.x, d1.y, .05)), 1.6, 8), (h(10) + 3, V((d1.x, d1.y, .05)), 3.4, 10), (h(15) + 2, V((b1.x + .75, b1.y - .75, .05)), 2.6, 9), (h(18), V((hs.x, hs.y, .06)), 10, 13)):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.05, major_segments=72); o = bpy.context.object; o.data.materials.append(onda); bpy.ops.object.shade_smooth(); o.visible_shadow = False; ver(o, f - 1, False)
        for k in range(T + 1): u_ = 1 - (1 - k / T) ** 2; chave(o, f + k, p, None, (.2 + r * u_, .2 + r * u_, 1.6 * (1 - u_) + .1)); alfa(o, f + k, 1 - k / T); ver(o, f + k, True)
        ver(o, f + T + 1, False)
    for n_ in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.035, major_segments=64); o = bpy.context.object; o.data.materials.append(onda); bpy.ops.object.shade_smooth(); o.visible_shadow = False; f0 = h(14) + 2 * n_; ver(o, f0 - 1, False); ap_ = J(B_, h(14) + 3)['e2'] - contato[h(14)]
        for k in range(9): chave(o, f0 + k, contato[h(14)] + ap_ * (k / 8), ap_.to_track_quat('Z', 'Y'), (.07 + .42 * k / 8,) * 2 + (.5,)); alfa(o, f0 + k, 1 - k / 8); ver(o, f0 + k, True)
        ver(o, f0 + 9, False)
    for m_r in [m for m in bpy.data.materials if m.name.split('.')[0] == 'rachadura']:      # brasa no fundo da rachadura, sem cor de plástico
        b_ = m_r.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (0, 0, 0, 1); b_.inputs['Emission Color'].default_value = (1, .13, .015, 1); b_.inputs['Emission Strength'].default_value = 2.0
    for e, *_ in rachas:
        for o in e.children: o.data.bevel_depth *= .5
    # brasas no ar, livros e mochila
    mb = mat('brasa', (1, .33, .08), .5, 3); brasas = []
    for _ in range(150): o = bola(mb); o.visible_shadow = False; brasas.append((o, V((R.uniform(-4, 4), R.uniform(-1.4, 8), 0)), R.uniform(0, 3.8), R.uniform(.004, .011), R.uniform(0, 6), R.uniform(.004, .012)))
    soltos = [(C.material_escolar((x, y, 0)), V((x, y, .03))) for x, y in ((.55, -.75), (.2, -1.0), (-.35, -.78), (.95, -.35), (-1.2, -.2), (.8, .5), (-1.1, 1.2))] + [(C.mochila((-.72, -.62, .12), (1.35, .1, .7)), V((-.72, -.62, .12)))]; soltos = [(o, p, o.rotation_euler.to_quaternion(), V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()) for o, p in soltos]
    giram = [(C.pedra((0, 0, -3), R.uniform(.05, .16), pm), R.uniform(0, 6.28), R.uniform(1.1, 2.7), R.uniform(.2, 2.9), R.uniform(.03, .07)) for _ in range(46)]
    fios = [];
    for _ in range(9):      # fios brancos em volta do tornado
        r = R.uniform(.75, 1.5); z = R.uniform(.2, 3.2); pts = [V((math.cos(w) * r, math.sin(w) * r, z + .16 * w)) for w in np.linspace(0, R.uniform(1.6, 3.6), 14)]; o = C.tubo(pts, .022, fa1, [math.sin(math.pi * i / 13) + .02 for i in range(14)], suave=True); o.visible_shadow = False; fios.append((o, R.uniform(.16, .30)))
    let = []
    for tx, y in (('PODER', -.40), ('LIBERADO', -.505)):
        for m, of, z in ((mat('lt_sombra', (.10, 0, 0), .5, .4), .010, 0), (mat('lt', (1, .93, .88), .5, 1.1), 0, .004)): o = C.texto(tx, .116, m, contorno=of); o.parent = cam; o.data.shear = .18; let.append((o, y, z))

    ant = None
    for f in range(-1, FIM + 2):
        t = tau(max(0, f)) if f >= 0 else tau(0); dt = 0 if ant is None else t - ant; ant = t; rng = random.Random(f * 13 + 1); cp, q, mm = cams[f]; poder = f >= DROP
        treme = V((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .007 * suave(40, 70, f) if 40 <= f < DROP else None; JH = H.por(f, t, treme)
        for b in Bs: b.por(f, t)
        tras = JH['Rh'] @ V((0, -1, 0)); cach.por(f, JH['pe'].copy(), dt, (tras * .006 + V((0, 0, .0050)) if poder else V((.0004, .0003, 0))), t)
        # barra
        nv = nivel(f); some = 1 - suave(94, 99, f); tm = max(0, 1 - abs(f - 7) / 5, 1 - abs(f - 15) / 5) + (suave(40, 70, f) if f < 78 else 0); perto = min(1, max(.5, (cp - JH['cab']).length / 2.5))
        chave(br, f, JH['cab'] + V((rng.uniform(-1, 1), 0, rng.uniform(-1, 1))) * .010 * tm + q @ V((0, H.rc + .05 + .08 * perto, .30 * perto)), q, (perto * max(.001, some),) * 3)
        for o in enche: chave(o, f, None, None, (nv, 1, 1))
        kv(cor_barra, f, (*V((1, .2, .01)).lerp(V((1, .008, .012)), suave(.86, .97, nv)), 1))
        for v, L in txt.items():
            for o in L: ver(o, f, v == round(nv * 100) and some > .02)
        for k, (e, L) in enumerate(raios):
            for o in L: ver(o, f, DROP <= f < DROP + 18 and (f - DROP) // 3 % 5 == k)
        for e, f0, p in rachas: chave(e, f, p, None, (max(.001, suave(f0 - .5, f0 + 4, f)),) * 3)
        # fogo do menino: cresce no drop, fica baixo na luta, sobe nos golpes fortes
        ap = suave(DROP + 2, DROP + 9, f) * (1 - .45 * suave(98, 104, f)) + .35 * sum(max(0, 1 - abs(f - k) / 6) for k, g in GOLPES.items() if g >= 2 and k > 100); ap *= 1 - suave(h(18) + 4, h(20), f) * .75; dc = cp - JH['q']; dc.z = 0; dc.normalize()
        chave(fg, f, V((JH['q'].x, JH['q'].y, JH['q'].z + .42)), None, (.80 * (.7 + .3 * min(1.3, ap)),) * 2 + (1.25 * (.55 + .5 * min(1.3, ap)),)); kv(T1, f, t * .085); kv(A1, f, ap if f >= DROP + 2 else 0); kv(X1, f, dc.x); kv(Y1, f, dc.y); ver(fg, f, f >= DROP + 2 and ap > .03)
        lh.location = JH['q'] - dc * .45 + V((0, 0, .35)); lh.keyframe_insert('location', frame=f); lh.data.energy = (ap * 190 * rng.uniform(.8, 1.15) if f >= DROP else 0) + (420 * suave(h(16), h(17) + 6, f) * (1 - suave(h(18) + 2, h(19), f))); lh.data.keyframe_insert('energy', frame=f)
        ul = [k for k in contato if k <= f < k + 5] + ([DROP] if DROP <= f < DROP + 6 else []) + ([h(18)] if h(18) <= f < h(18) + 8 else [])
        if ul: k = max(ul); li.location = (contato.get(k, JH['e2']) + (cp - contato.get(k, JH['e2'])).normalized() * .45); li.keyframe_insert('location', frame=f)
        li.data.energy = max([{1: 35, 2: 75, 3: 170}[GOLPES[k]] * (3 if k in (DROP, h(18)) else 1) * math.exp(-(f - k) / 1.6) for k in ul] or [0]); li.data.keyframe_insert('energy', frame=f)
        # coluna branca, depois tornado
        base = V((hs.x, hs.y, 0)); tw = suave(h(16) + 4, h(17) + 3, f) * (1 - suave(h(18) + 1, h(18) + 13, f)); cw = suave(h(16), h(16) + 2, f) * (1 - suave(h(16) + 5, h(16) + 11, f)) + (suave(DROP - .5, DROP + 1, f) * (1 - suave(DROP + 3, DROP + 10, f))); dt_ = cp - base; dt_.z = 0; dt_.normalize()
        chave(tor, f, base + V((0, 0, 2.6)), None, (1.5 * (.35 + .65 * tw), 1.5 * (.35 + .65 * tw), 2.6)); kv(T2, f, t * .13); kv(A2, f, tw); kv(X2, f, dt_.x * .55); kv(Y2, f, dt_.y * .55); ver(tor, f, tw > .02)
        chave(col, f, (V((0, .25, 0)) if f < 120 else base + V((0, .25, 0))) + V((0, 0, 3.5)), None, (.6 * max(.02, cw),) * 2 + (3.5,)); kv(T3, f, t * .16); kv(A3, f, cw); ver(col, f, cw > .03)
        for o, w in fios: chave(o, f, base, Quaternion((0, 0, 1), t * w * 1.4), (max(.01, tw),) * 2 + (1,)); ver(o, f, tw > .1)
        for i, (e, L) in enumerate(arcos):
            on = poder and f < h(20) and random.Random(f // 2 * 31 + i).random() < (.34 if f < 100 or f > h(16) else .16); chave(e, f, JH['e1'])
            for o in L: ver(o, f, on)
        tl = max(0, t - tau(DROP)); sob = 1 - math.exp(-tl / 8)
        for o, p, r0, ex in soltos: d = V((p.x, p.y, 0)).normalized(); chave(o, f, p + d * 3.2 * sob + V((0, 0, max(0, 1.5 * math.sin(min(math.pi, tl * .13))) if tl else 0)), Quaternion(ex, min(tl, 24) * .25) @ r0)
        lv = suave(h(16), h(18) - 2, f); ex_ = 1 + 5 * suave(h(18), h(18) + 12, f)
        for o, a_, r, z, w in giram: an = a_ + t * w; chave(o, f, base + V((math.cos(an) * r * ex_, math.sin(an) * r * ex_ + .2, (z + .1 * math.sin(t * .1 + a_)) * lv * (1 + .4 * (ex_ - 1)) - .3 * (1 - lv))), Quaternion(V((math.cos(a_), math.sin(a_), .5)).normalized(), t * .07)); ver(o, f, h(16) <= f < h(18) + 12)
        for o, p, z, v, fa, tam in brasas: chave(o, f, p + V((.2 * math.sin(t * .05 + fa), 0, (z + v * t) % 3.8)), None, (tam if poder else tam * .5,) * 3)
        k = (1.9 - .9 * suave(75, 80, f)) * (1 - suave(96, 100, f)) * 21 / mm
        for o, y, z in let: ver(o, f, 75 <= f < 100); chave(o, f, (rng.uniform(-1, 1) * .006 * (1 - suave(80, 86, f)), (-.40 + (y + .40) * max(1, k * mm / 21)) * 21 / mm, -1.15 + z), None, (max(.001, k),) * 3)
    os.makedirs(os.path.join(RAIZ, '_trab/stickman'), exist_ok=True); json.dump(dict(dados, cortes=corte), open(os.path.join(RAIZ, '_trab/stickman/luta2.json'), 'w'))
    return corte

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--inicio', type=int, default=0); ap.add_argument('--fim', type=int, default=FIM); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--amostras', type=int, default=32); ap.add_argument('--saida', default='_trab/stickman/luta2')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    t0 = time.time(); corte = montar(a); print('MONTAGEM', round(time.time() - t0), 's', flush=True)
    s.render.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = a.amostras; e.volumetric_tile_size = '4'; e.volumetric_samples = 96; e.volumetric_start = .1; e.volumetric_end = 14; e.volumetric_sample_distribution = .7; e.use_volumetric_shadows = False
    s.render.fps = 30; s.frame_start, s.frame_end = 0, FIM; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2 * round(5.40 * a.escala), 2 * round(9.60 * a.escala), 100; s.view_settings.view_transform = 'Standard'; C.acabamento(.25)
    for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(a.inicio, a.fim + 1)):
        s.render.use_motion_blur = f not in corte and f + 1 not in corte; s.frame_set(f); s.render.filepath = os.path.join(RAIZ, a.saida, f'{f:05d}.png'); bpy.ops.render.render(write_still=True)
    print('FIM', round(time.time() - t0), 's', flush=True)
