"""História completa do vídeo 1 (44 a 48 s): tempo, golpes, falas, roteiros e câmeras. Usado por luta3.py.
Frames 0 a 449: humilhação. 450: drop. 64 tempos de luta. Depois, a pausa da música: agora é o chefe que se ajoelha.
Os 20 primeiros tempos da luta são os da luta v2 (luta2.py), aprovada pelo dono em 17/12/2026, sem mudar a coreografia.
A variável de ambiente MUSICA escolhe o relógio: royalty (1 tempo = 11,25 frames), todo (9,7975 frames)
ou revenge (compasso de 8 colcheias de 7,363 frames; os tempos da luta caem nas colcheias 0, 1, 3, 4, 5, 7)."""
import math, os
import numpy as np
import luta2 as A2
import corpo as K
from corpo import P, GUARDA
from cena import V
from luta import suave

MUSICA = os.environ.get('MUSICA', 'royalty')
MUS = dict(royalty=dict(h=11.25, drop=48.17, arq='royalty_funk.mp4'), todo=dict(h=9.7975, drop=11.935, arq='todo_termino.mp4'),
           revenge=dict(h=9.8175, colcheia=7.3631, drop=24.135, arq='revenge.mp4'))[MUSICA]
H_, DROP, D0 = MUS['h'], 450, 378                     # D0: onde entra o frame 0 da luta v2
def frames_de(n):
    """Frames desde o drop até o tempo n. Na revenge cada grupo de 3 tempos ocupa meio compasso, encaixado nas colcheias."""
    if 'colcheia' not in MUS: return H_ * n
    k = math.floor(n / 3); return MUS['colcheia'] * (4 * k + float(np.interp(n - 3 * k, [0, 1, 2, 3], [0, 1, 3, 4])))
h = lambda n: round(DROP + frames_de(n))
EPI = h(64); FIM = EPI + 259
hv = lambda n: round(72 + frames_de(n))                     # no relógio da luta v2
NOVO = lambda f: D0 + (f if f <= 72 else 72 + frames_de((f - 72) / 9.7975))     # frame da v2 -> frame do vídeo
_x = np.arange(0, 700, .25); _y = np.array([NOVO(x) for x in _x]); VELHO = lambda f: float(np.interp(f, _y, _x))      # o contrário

GOLPES = {8: 2, 84: 1, 106: 1, 357: 2, 384: 1, 392: 1, DROP: 3, h(4): 1, h(4) + 5: 1, h(5): 2, h(5) + 5: 1, h(6): 3, h(7): 2, h(7) + 5: 1, h(8): 2, h(9): 2, h(10): 3, h(10) + 3: 3, h(12): 2, h(13): 1, h(13) + 5: 2, h(14): 2, h(15) + 2: 3, h(18): 3,
          h(23): 2, h(24): 2, h(25): 2, h(26): 3, h(27): 2, h(27) + 4: 3, h(32): 2, h(33): 2, h(34): 2, h(37): 3, h(40): 3, h(42): 2, **{h(42.5 + .5 * i): 1 for i in range(1, 8)}, h(47): 3, h(48.5): 3, h(50.5): 3, h(52): 1, h(52.5): 1, h(53): 2, h(58.6): 2, h(60): 3}
N = 20; _v = np.ones((FIM + 8) * N)
def faixa(a, b, v): _v[max(0, int(a * N)):int(b * N)] = v
faixa(11, 30, .55); faixa(D0 + 18, DROP, .6); faixa(DROP + 8, DROP + 26, .42); faixa(h(14) + 3, h(15) - 2, .30); faixa(h(17), h(18), .55); faixa(h(18) + 8, h(18) + 16, .5)
faixa(h(22), h(23) - 3, .5); faixa(h(35), h(37) - 3, .7); faixa(h(39), h(40), .6); faixa(h(40) + 4, h(42) - 3, .22); faixa(h(54), h(58) - 2, .45); faixa(h(60) + 6, h(61.5), .5)
for _f, _g in GOLPES.items():
    if _g == 3 and _f not in (DROP, h(10) + 3, h(27) + 4, h(40)): faixa(_f - 6, _f, .38)
    elif _g == 2: faixa(_f - 2.5, _f, .62)
    trava = {1: 1.6, 2: 2.6, 3: 4}[_g]; faixa(_f, _f + trava, .05); faixa(_f + trava, _f + trava + 2 + _g, 1.75)
_T = np.concatenate([[0], np.cumsum(_v) / N])
def tau(f): x = min(max(f, 0) * N, len(_T) - 2); i = int(x); return float(_T[i] + (_T[i + 1] - _T[i]) * (x - i))

# ---------- falas: (início, fim, quem, texto, posição na tela (x, y de -1 a 1), tamanho) ----------
FALAS = [(0, 33, 'chefe', 'ME DÁ|A MOCHILA!', (.0, .78), 1.05), (36, 61, 'chefe', 'FRACOTE!', (.16, .66), 1.35), (66, 122, 'menino', 'PARA...|POR FAVOR...', (.05, -.52), 1.), (134, 184, 'menino', 'DESCULPA!|EU NÃO FIZ NADA!', (-.02, -.55), 1.), (194, 239, 'chefe', 'AJOELHA.', (-.12, -.42), 1.5), (276, 314, 'menino', 'ME DESCULPA...', (-.05, -.55), 1.),
         (318, 344, 'chefe', 'NÃO OUVI!', (-.05, -.45), 1.3), (347, 377, 'menino', 'ME DESCULPA!!', (.0, -.50), 1.15), (h(28.7), h(30.3), 'chefe', 'PEGUEM ELE!', (0, -.42), 1.2),
         (EPI + 54, EPI + 98, 'heroi', 'AJOELHA.', (.0, -.46), 1.5), (EPI + 122, EPI + 170, 'chefe', 'DESCULPA!|ME DESCULPA!', (.0, -.50), 1.1), (EPI + 184, EPI + 224, 'heroi', 'NUNCA MAIS.', (.0, -.52), 1.25)]
_niv = [(0, .05), (8, .05), (13, .18), (84, .18), (89, .27), (106, .27), (111, .36), (140, .36), (180, .42), (200, .42), (235, .52), (276, .52), (314, .62), (357, .62), (362, .72), (384, .72), (388, .80), (392, .80), (396, .90), (D0 + 36, .90), (D0 + 64, .99), (D0 + 67, 1.), (EPI + 178, 1.), (EPI + 222, 0.), (FIM + 9, 0.)]
def nivel(f): return float(np.interp(f, [a for a, _ in _niv], [b for _, b in _niv]))

# ---------- poses novas ----------
AJOELHA = P(q=(0, -.02, .255), pel=(0, 4, 0), tor=(0, 12, 0), cab=(0, 34), me=(-.10, .12, .30), md=(.10, .12, .30), fe=(-.08, -.22, .03), fd=(.08, -.22, .03), pfe=(-.2, 1, -1), pfd=(.2, 1, -1), be=(0, -1, 0), bd=(0, -1, 0))
IMPLORA = P(AJOELHA, tor=(0, 18, 0), cab=(0, -18), me=(-.03, .24, .56), md=(.03, .24, .56), pme=(-1, 0, -.7), pmd=(1, 0, -.7))
REVERENCIA = P(AJOELHA, q=(0, -.06, .21), pel=(0, 84, 0), tor=(0, 120, 0), cab=(0, -4), me=(-.17, .40, .03), md=(.17, .40, .03), pme=(-1, .2, .4), pmd=(1, .2, .4))
SENTADO = P(q=(0, 0, .075), pel=(0, -14, 0), tor=(0, -8, 0), cab=(0, -16), me=(-.22, -.18, .04), md=(.05, .34, .50), pme=(-1, -.6, .2), pmd=(1, 0, -.6), fe=(-.13, .36, .03), fd=(.12, .27, .03), pfe=(-.2, .2, 1), pfd=(.2, .2, 1))
SENTADO2 = P(SENTADO, tor=(8, 4, 0), cab=(0, 24), md=(.06, .24, .40))
CURVA_SE = P(q=(0, 0, .46), tor=(0, 44, 0), cab=(0, 10), me=(-.20, .02, .52), md=(.06, .42, .42), fe=(-.13, -.06, .03), fd=(.13, .06, .03))
PISA = P(q=(0, -.04, .47), tor=(0, 14, 0), cab=(0, 34), me=(-.17, .04, .50), md=(.15, .16, .52), fe=(-.09, -.10, .03), fd=(0, .225, .262), pfd=(.2, 1, .5))
PISA0 = P(PISA, fd=(.02, .20, .44), tor=(0, 0, 0))
RI2 = P(K.RI, tor=(6, 16, 4), cab=(10, 10), me=(-.07, .14, .52), md=(.09, .14, .50))
ANDA1 = P(K.DE_PE, pel=(-12, 4, 0), tor=(14, 6, 0), fe=(-.07, .17, .03), fd=(.07, -.16, .05), me=(-.15, -.06, .47), md=(.15, .13, .48))
ANDA2 = P(K.DE_PE, pel=(12, 4, 0), tor=(-14, 6, 0), fe=(-.07, -.16, .05), fd=(.07, .17, .03), me=(-.15, .13, .48), md=(.15, -.06, .47))
PUXA = P(GUARDA, q=(0, 0, .42), pel=(0, 4, 0), tor=(0, -8, 0), cab=(0, 0), me=(-.40, .16, .98), md=(.40, .16, .98), pme=(-1, -.3, -.6), pmd=(1, -.3, -.6))
PALMAS = P(GUARDA, q=(0, .06, .40), pel=(0, 10, 0), tor=(0, 22, 0), cab=(0, 0), me=(-.03, .50, .84), md=(.03, .50, .84))
PALMA_E = {**K.espelho(K.PALMA), **K.PES}
SEGURA = P(GUARDA, q=(0, -.02, .42), pel=(-5, 4, 0), tor=(-40, 4, 0), cab=(36, -14), me=(.02, .46, .98), md=(.20, .02, .50), pme=(-1, .2, -.5))
VOA = P(K.CORRE, tor=(0, 30, 0), cab=(0, -50), me=(-.20, -.22, .58), md=(.06, .50, .96), fe=(-.06, -.10, .08), fd=(.08, -.02, .10), be=(0, -.3, -1), bd=(0, -.3, -1))
JOGA0 = P(K.MARRETA1, me=(-.20, -.04, 1.16), md=(.20, -.04, 1.16)); JOGA1 = P(K.MARRETA2, me=(-.10, .46, .50), md=(.10, .46, .50))

# ---------- lugares ----------
xy, rumo, rumo_perto = A2.xy, A2.rumo, A2.rumo_perto
O = A2.hs; B0 = A2.B0; GB = rumo((0, 0), B0)
pA, pC, pE, pD = O + V((-1.9, .5, 0)), O + V((1.5, 1.3, 0)), O + V((-.7, 2.0, 0)), O + V((1.9, -.3, 0))
N0 = O + V((-.7, 1.1, 0)); w = V((.45, .89, 0)).normalized()                       # w: eixo da luta com o chefe
PAREDE = V((N0.x + w.x * (13.05 - N0.y) / w.y, 13.05, 1.15)); CEU = V((PAREDE.x - 1.6, 8.2, 0)); CH = CEU      # CH: onde tudo acaba
HF = CH + V((-2.5, -.35, 0)); UF = HF + V((1.30, .30, 0)); ALT_CEU = 9.5
SALTOS = []                                            # frames em que o menino some e reaparece

def lancado(f, p, d, alto, longe, giro, voltas, dur, rol=0, pose=K.ARCO):
    p = V(p); d = V((*d, 0)).normalized(); q = lambda s, z: xy(p + d * longe * s, z); t = 360 * voltas - 82
    return [(f + 2.6, pose, (p.x, p.y, p.z + .02), giro, -6, 0, 'susto'), (f + 3 + dur * .34, pose, q(.42, p.z + alto), giro, t * .42, rol * .4, 'susto'), (f + 3 + dur * .8, K.ENCOLHE, q(.84, .05), giro, t * .9, rol * .8, 'susto'), (f + 3 + dur * 1.05, K.MOLE, q(.94, .12), giro, t, rol, 'susto'), (f + 3 + dur * 1.35, K.MOLE, q(1, -.62), giro, t, rol, 'susto')]

def tele(f, pos, giro, carga, acerta, tb=0, ant=None, depois=None):
    s = round(f - 3); SALTOS.append(s)
    return [(s - .06, *ant[1:]), (s, carga, pos, giro, tb, 0, 'raiva'), (f - 1.3, carga, pos, giro, tb, 0, 'raiva'), (f, acerta, pos, giro, tb, 0, 'raiva'), (f + 2.8, depois or acerta, pos, giro, tb, 0, 'raiva')]

def altura(f):
    """Subida do chefe no céu, entre o gancho e a esfera."""
    return float(np.interp(f, [h(50.5), h(50.5) + 4, h(52), h(53) + 3, h(54), h(58)], [0, .3, 5.2, 8.2, ALT_CEU, ALT_CEU - .6]))

# ---------- o menino ----------
def heroi():
    gb = GB; g0 = 212 - 360; p0 = (.25, .10, 0); r, m, s_ = 'raiva', 'medo', 'susto'; z0 = (0, 0, 0)
    L = [(0, K.PROTEGE, p0, gb, 0, 0, m), (7.4, K.PROTEGE, p0, gb, 0, 0, m), (8.8, K.CABECA, (.20, .07, 0), gb, 0, 0, s_), (11, K.CABECA, (.18, .06, 0), gb, -8, 0, s_), (16, K.ARCO, (.02, -.06, .34), gb, -38, 0, s_), (24, K.MOLE, (-.20, -.22, .02), gb, -78, 0, s_),
         (28, K.MOLE, (-.26, -.26, -.57), gb, -84, 0, s_), (32, K.ARCO, (-.30, -.28, -.42), gb, -80, 0, s_), (36, K.MOLE, (-.31, -.29, -.57), gb, -84, 0, m), (61.9, K.MOLE, (-.31, -.29, -.57), gb, -84, 0, m)]
    # no chão, dois chutes
    L += [(62, K.CAIDO, z0, g0, 0, 0, m), (72, P(K.CAIDO, cab=(14, 4)), z0, g0, 0, 0, m), (83.4, K.CAIDO, z0, g0, 0, 0, m), (84.8, K.CAIDO2, (.05, -.10, 0), g0 - 8, 0, 0, s_), (89, K.CAIDO2, (.05, -.10, 0), g0 - 8, 0, 0, s_), (97, K.CAIDO, (.04, -.09, 0), g0, 0, 0, m),
          (105.4, P(K.CAIDO, cab=(-10, 6)), (.04, -.09, 0), g0, 0, 0, m), (106.8, K.CAIDO2, (.10, -.12, 0), g0 + 10, 0, 0, s_), (112, K.CAIDO2, (.10, -.12, 0), g0 + 10, 0, 0, m), (129.9, P(K.CAIDO, cab=(0, 30), tor=(0, 60, 0)), (.06, -.10, 0), g0, 0, 0, m)]
    # pede desculpas, sentado, recuando
    L += [(130, SENTADO2, z0, gb, 0, 0, m), (138, SENTADO, z0, gb, 0, 0, m), (152, P(SENTADO, cab=(16, -14), md=(.12, .34, .54)), (-.02, -.01, 0), gb, 0, 0, m), (164, P(SENTADO, cab=(-16, -14), md=(-.04, .34, .52)), (-.04, -.02, 0), gb, 0, 0, m), (180, SENTADO, (-.05, -.03, 0), gb, 0, 0, m), (250, SENTADO2, (-.05, -.03, 0), gb, 0, 0, m)]
    # ajoelha, implora e encosta a testa no chão; o chefe pisa
    L += [(264, P(AJOELHA, q=(0, .04, .22), tor=(10, 48, 0), cab=(0, 20), me=(-.16, .30, .04), md=(.16, .26, .10)), (-.04, -.02, 0), gb, 0, 0, m), (276, AJOELHA, z0, gb, 0, 0, m), (288, IMPLORA, z0, gb, 0, 0, m), (304, P(IMPLORA, cab=(0, 8), tor=(0, 26, 0)), z0, gb, 0, 0, m), (344, AJOELHA, z0, gb, 0, 0, m)]
    R0, R1 = P(REVERENCIA, pel=(0, 66, 0), tor=(0, 96, 0), cab=(0, -12)), P(REVERENCIA, q=(0, -.06, .20), tor=(0, 128, 0), cab=(14, -2))
    L += [(347, P(REVERENCIA, pel=(0, 50, 0), tor=(0, 80, 0), cab=(0, -10)), z0, gb, 0, 0, m), (354, R0, z0, gb, 0, 0, m), (356.4, R0, z0, gb, 0, 0, m), (357.4, R1, z0, gb, 0, 0, s_), (377.9, P(R1, tor=(0, 125, 0), cab=(6, -4)), z0, gb, 0, 0, m)]
    # luta v2
    A2.h = hv; L += [(f + D0, *k) for f, *k in sorted(A2.roteiro_heroi(), key=lambda k: k[0]) if f <= hv(20) + 1]; g = L[-1][3]
    L += [(h(20) + 7, K.POUSO, xy(O), g, 0, 0, r), (h(21.4), K.DE_PE, xy(O), g, 0, 0, r), (h(22.4), P(K.DE_PE, cab=(0, 4)), xy(O), g, 0, 0, r)]
    # teletransporte: um inimigo por tempo
    L += tele(h(23), xy(pA + V((-.66, .16, 0))), rumo((0, 0), (1, -.25)), K.CARGA_CH, K.CHUTE, ant=L[-1])
    L += tele(h(24), xy(pC + V((-.42, -.15, 0)), 1.25), rumo((0, 0), (1, .35)), K.MARRETA1, K.MARRETA2, 10, ant=L[-1])
    L += tele(h(25), xy(pE + V((.05, -.60, 0))), 5, K.CARGA_UP, K.GANCHO, ant=L[-1], depois=K.GANCHO2)
    L += tele(h(26), xy(pD + V((-.74, .10, 0))), rumo((0, 0), (1, -.12)), K.CARGA_D, K.DIRETO_D, ant=L[-1])
    L += tele(h(27), xy(pE + V((.0, -.42, 0)), 2.75), 5, K.MARRETA1, K.MARRETA2, 14, ant=L[-1])
    # telecinese
    n = lambda f, pose: (f, pose, xy(N0), -90, 0, 0, r)
    L += [n(h(28.3), K.POUSO), n(h(30.3), K.POUSO), n(h(31), K.REI), n(h(31.5), PUXA), n(h(32) - 5, K.CARGA_D), n(h(32) - 3.4, K.PALMA), n(h(32) + 2, K.PALMA), n(h(33) - 5, K.CARGA_E), n(h(33) - 3.4, PALMA_E), n(h(33) + 2, PALMA_E), n(h(34) - 5, K.CARGA_UP), n(h(34) - 3.4, K.GANCHO), n(h(34) + 3, K.GANCHO),
          n(h(35), P(PUXA, me=(-.30, .30, .56), md=(.30, .30, .56), q=(0, 0, .38))), n(h(36), PUXA), n(h(37) - 1.6, P(PUXA, tor=(0, -20, 0), me=(-.46, -.02, .96), md=(.46, -.02, .96))), n(h(37), PALMAS), n(h(37) + 6, PALMAS)]
    # o chefe: segura o soco, sequência de socos, chute até a parede
    gw = rumo((0, 0), w); p = lambda d, z=0.: xy(N0 + w * d, z)
    L += [(h(38.3), K.DE_PE, p(0), gw, 0, 0, r), (h(40) - 3, P(K.DE_PE, cab=(0, 0)), p(0), gw, 0, 0, r), (h(40) - .4, SEGURA, p(0), gw, 0, 0, r), (h(41.6), SEGURA, p(0), gw, 0, 0, r)] + A2.golpe(h(42), K.CARGA_D, K.BAIXO_D, p(.06), gw)
    for i in range(7):
        f = h(43 + .5 * i); c_, a_ = (K.CARGA_E, K.DIRETO_E) if i % 2 == 0 else (K.CARGA_D, K.DIRETO_D); q = p(.12 + .07 * i); L += [(f - 1.5, c_, q, gw, 0, 0, r), (f, a_, q, gw, 0, 0, r), (f + 1.8, a_, q, gw, 0, 0, r)]
    L += A2.golpe(h(47), K.CARGA_CH, K.CHUTE, p(.70), gw + 12); q = PAREDE - w * .80
    L += [(h(48), P(K.CORRE, q=(0, 0, .34)), p(.74), gw, 0, 0, r), (h(48.9), P(K.CORRE, q=(0, 0, .32)), p(.74), gw, 0, 0, r), (h(49.2), VOA, p(2.0, .5), gw, 30, 0, r), (h(50), VOA, xy(PAREDE - w * 2.2, .5), gw, 30, 0, r), (h(50.5) - 3., K.CARGA_UP, xy(q), gw, 0, 0, r), (h(50.5) - 1.3, K.CARGA_UP, xy(q), gw, 0, 0, r), (h(50.5), K.GANCHO, xy(q, .06), gw, 0, 0, r), (h(50.5) + 3, K.GANCHO2, xy(q, .25), gw, 0, 0, r)]
    # no céu
    c = lambda f: (CEU.x - .66, CEU.y - .05, altura(f)); s = round(h(52) - 6); SALTOS.append(s); pe_ar = dict(fe=(-.06, .04, .12))
    L += [(s - .06, K.GANCHO2, xy(q, .6), gw, 0, 0, r), (s, K.CARGA_E, c(s), -90, 0, 0, r), (h(52) - 1.3, K.CARGA_E, c(h(52) - 1.3), -90, 0, 0, r), (h(52), K.DIRETO_E, c(h(52)), -90, 0, 0, r), (h(52.5) - 1.3, K.CARGA_D, c(h(52.5) - 1), -90, 0, 0, r), (h(52.5), K.DIRETO_D, c(h(52.5)), -90, 0, 0, r),
          (h(53) - 1.3, K.CARGA_CH, c(h(53) - 1), -90, 0, 0, r), (h(53), P(K.CHUTE, **pe_ar), c(h(53)), -78, 0, 0, r), (h(53) + 4, P(K.CHUTE, **pe_ar), c(h(53) + 4), -78, 0, 0, r)]
    s = h(54); SALTOS.append(s); cima = lambda z=0.: (CEU.x - .5, CEU.y + .2, ALT_CEU + 4.2 + z); gs = -158 - 0
    L += [(s - .06, *L[-1][1:]), (s, K.ENCOLHE, cima(), gs, 0, 0, r), (h(55), JOGA0, cima(.2), gs, -6, 0, r), (h(58) - 6, P(JOGA0, tor=(0, -34, 0)), cima(.35), gs, -14, 0, r), (h(58) - 1, P(JOGA0, tor=(0, -38, 0)), cima(.35), gs, -18, 0, r), (h(58), JOGA1, cima(.2), gs, 26, 0, r), (h(60), JOGA1, cima(.1), gs, 26, 0, r),
          (h(60.6), K.REI, xy(HF, 6.), gs, 0, 0, r), (h(63), K.REI, xy(HF, .5), -100, 0, 0, r), (h(63.6), K.POUSO, xy(HF), -90, 0, 0, r), (EPI + 8, K.DE_PE, xy(HF), -90, 0, 0, r)]
    # final: anda até o chefe, manda ajoelhar, perde a raiva e vai embora
    for i in range(4): L.append((EPI + 18 + i * 9, (ANDA1, ANDA2)[i % 2], xy(HF + V((.31 * (i + 1), .07 * (i + 1), 0))), -90, 0, 0, r))
    q = lambda f, pose, g=-90, hm=r: (f, pose, xy(UF), g, 0, 0, hm)
    L += [q(EPI + 54, P(K.DE_PE, cab=(0, 26))), q(EPI + 60, P(K.DE_PE, cab=(0, 30), md=(.10, .40, .62), tor=(14, 6, 0))), q(EPI + 96, P(K.DE_PE, cab=(0, 30), md=(.10, .42, .58), tor=(14, 6, 0))), q(EPI + 106, P(K.DE_PE, cab=(0, 30), md=(.08, .42, .36), tor=(16, 12, 0))), q(EPI + 160, P(K.DE_PE, cab=(0, 30))), q(EPI + 174, P(K.DE_PE, cab=(0, 12))), q(EPI + 188, K.DE_PE, -150, 'calmo')]
    for i in range(8): L.append((EPI + 198 + i * 10, (ANDA1, ANDA2)[i % 2], xy(UF + V((-.12 * (i + 1), -.30 * (i + 1), 0))), -158, 0, 0, 'calmo'))
    return sorted(L, key=lambda k: k[0])

# ---------- os valentões ----------
def valentoes():
    A2.h = hv; Bs = A2.roteiro_valentoes(); pos = [A2.A0, A2.B0, A2.C0, A2.D0, A2.E0]; d, s_, r = 'deboche', 'susto', 'raiva'
    def riso(a, b, p, g, fase=0): return [(f, (K.RI, RI2)[(i + fase) % 2], xy(p), g, 0, 0, d) for i, f in enumerate(range(a, b, 8))]
    P1, P2 = P(K.CORRE, fe=(-.08, -.36, .24), fd=(.06, .26, .10)), P(K.CORRE, fe=(-.06, .26, .10), fd=(.08, -.36, .24))
    corre = lambda de, ate, g, f0, f1: [(f0 + (f1 - f0) * j / 4, (P1, P2)[j % 2], xy(V(de).lerp(V(ate), j / 4)), g, 0, 0, r) for j in range(5)]
    chao = lambda f, q, g: [(f + .8, K.BARRIGA, xy(q, .45), g, -40, 0, s_), (f + 3, K.MOLE, xy(q, -.64), g, -84, 0, s_), (f + 7, K.ARCO, xy(q, -.35), g, -80, 8, s_), (f + 12, K.MOLE, xy(q, -.64), g, -84, 0, s_)]
    for i, b in enumerate(Bs):
        g = b['ks'][0][3]; p = pos[i]; velho = [(f + D0, *k) for f, *k in b['ks'] if f < hv(18) + 22.5]; fim = velho[-1]; t = h(20.6)
        if i == 1:      # o chefe
            m = lambda k: xy((p[0] - .86 * k, p[1] - .46 * k)); SOCO = P(K.DIRETO_D, md=(-.01, .62, .62)); n = lambda f, pose, hm=r, q=p: (f, pose, xy(q), g, 0, 0, hm)
            L = [(0, K.CARGA_D, m(.10), g, 0, 0, r), (6.6, K.CARGA_D, m(.12), g, 0, 0, r), (8, SOCO, m(.22), g, 0, 0, r), (13, SOCO, m(.22), g, 0, 0, r), (26, K.DE_PE, m(.10), g, 0, 0, d)] + riso(34, 128, p, g)
            L += [n(130, K.DE_PE, d), n(186, K.DE_PE), n(194, K.APONTA), n(198, P(K.APONTA, md=(.04, .44, .44), tor=(24, 18, 0))), n(240, P(K.APONTA, md=(.04, .44, .46), tor=(24, 16, 0))), n(262, K.DE_PE), n(314, K.DE_PE, d), n(322, CURVA_SE), n(344, P(CURVA_SE, cab=(0, 4)))]
            L += [(f, pose, m(.12), g, 0, 0, hm) for f, pose, hm in ((345, PISA0, r), (356, PISA0, r), (357.2, PISA, r), (377.9, PISA, d))]
        else:
            L = riso(0, 377, p, g, i)
            if i in (0, 4):     # chutes no menino caído
                f = {0: 84, 4: 106}[i]; u = V((-p[0], -p[1], 0)).normalized(); q = xy(V((*p, 0)) + u * (V((*p, 0)).length - .78))
                L = [k for k in L if not f - 18 < k[0] < f + 16] + [(f - 12, K.DE_PE, xy(p), g, 0, 0, d), (f - 4, K.CARGA_CH, q, g, 0, 0, d), (f - 1.3, K.CARGA_CH, q, g, 0, 0, d), (f, K.CHUTA_CHAO, q, g, 0, 0, d), (f + 5, K.CHUTA_CHAO, q, g, 0, 0, d), (f + 15, K.DE_PE, xy(p), g, 0, 0, d)]
            if i == 2: L = [k for k in L if not 120 < k[0] < 245] + [(128, K.DE_PE, xy(p), g, 0, 0, d), (190, K.DE_PE, xy(p), g, 0, 0, d), (242, K.RI, xy(p), g, 0, 0, d)]
        L = [k for k in sorted(L, key=lambda k: k[0]) if k[0] < D0]; L.append((D0 - .05, *L[-1][1:])); L += velho
        def volta(q, de, g, f1, carga, f): return [(t - .06, *fim[1:]), (t, P1, xy(q + de), g, 0, 0, r)] + corre(q + de, q, g, t, f1)[1:] + [(f - 2, carga, xy(q), g, 0, 0, s_), (f - .2, carga, xy(q), g, 0, 0, s_)]
        def outra(q, dx, f1): return [(h(29), *L[-1][1:]), (h(29) + .06, P1, xy(q + V((dx, 0, 0))), 90, 0, 0, r)] + corre(q + V((dx, 0, 0)), q, 90, h(30), f1)[1:]
        nx, ny = N0.x + 2.3, N0.y
        if i == 0:
            g1 = rumo(pA, O); L += volta(pA, V((-3.5, .8, 0)), g1, h(22.2), K.CARGA_D, h(23)) + lancado(h(23), xy(pA), (1, -.35), 1.2, 6.5, g1, 1, 20)
            q = N0 + V((1.95, -.45, 0)); L += outra(q, 4.4, h(32) - 1); L += lancado(h(32), xy(q), (1, -.3), .9, 3., 90, -1, 18)
        if i == 2:
            g1 = rumo(pC, O); L += volta(pC, V((3., 1.5, 0)), g1, h(22.6), K.CARGA_E, h(24)) + chao(h(24), pC, g1)
            q = N0 + V((1.85, .6, 0)); L += outra(q, 5.4, h(33) - 1); L += [(h(33) + .8, K.CABECA, xy(q + V((.1, 0, 0))), 90, 0, 0, s_), (h(33) + 8, K.MOLE, xy(q + V((.5, .1, 0)), -.64), 90, -84, 0, s_), (h(34.8), K.MOLE, xy(q + V((.5, .1, 0)), -.64), 90, -84, 0, s_)]
            L += [(h(36), K.MOLE, (nx, ny + 1.15, 1.15), 120, -12, 10, s_), (h(37) - 1.6, K.MOLE, (nx, ny + 1.45, 1.25), 140, 4, 14, s_), (h(37), K.BARRIGA, (nx, ny + .24, 1.25), 170, 10, 0, s_), (h(37) + 5, K.ARCO, (nx, ny + .4, 1.2), 170, -20, 0, s_), (h(37) + 12, K.MOLE, (nx + .1, ny + 1.1, -.64), 170, -84, 0, s_)]
        if i == 4:
            g1 = rumo(pE, O); L += volta(pE, V((-1.5, 3.5, 0)), g1, h(22.8), K.PROTEGE, h(25))
            L += [(h(25) + 2.6, K.ARCO, xy(pE, .2), g1, 14, 0, s_), (h(27) - 2, K.ARCO, xy(pE, 2.5), g1, 34, 0, s_), (h(27), K.BARRIGA, xy(pE, 2.45), g1, 0, 0, s_), (h(27) + 4, K.MOLE, xy(pE, -.64), g1, -84, 0, s_), (h(27) + 9, K.ARCO, xy(pE, -.2), g1, -84, 0, s_), (h(27) + 15, K.MOLE, xy(pE + V((0, .3, 0)), -.64), g1, -84, 0, s_)]
        if i == 3:
            g1 = rumo(pD, O); L += volta(pD, V((3.6, -.6, 0)), g1, h(23), K.PROTEGE, h(26)) + lancado(h(26), xy(pD), (1, -.12), .7, 4.4, g1, -1, 18, 0, K.CABECA)
            q = N0 + V((2.0, .05, 0)); L += outra(q, 6., h(34) - 1); L += [(h(34) + .8, K.BARRIGA, xy(q + V((.1, 0, 0)), .1), 90, 0, 0, s_), (h(34) + 8, K.MOLE, (q.x + .1, q.y - .7, .5), 90, -40, 0, s_)]
            L += [(h(36), K.MOLE, (nx, ny - 1.15, 1.2), 60, -12, -10, s_), (h(37) - 1.6, K.MOLE, (nx, ny - 1.45, 1.3), 40, 4, -14, s_), (h(37), K.BARRIGA, (nx, ny - .24, 1.3), 10, 10, 0, s_), (h(37) + 5, K.ARCO, (nx, ny - .4, 1.2), 10, -20, 0, s_), (h(37) + 12, K.MOLE, (nx + .1, ny - 1.1, -.64), 10, -84, 0, s_)]
        if i == 1:
            lg = N0 + V((8.6, 3.6, 0)); gl = rumo(lg, N0); gp = rumo_perto((0, 0), -w, gl); c = lambda k, z=0.: xy(N0 + w * k, z); n = lambda f, pose, hm=r: (f, pose, xy(lg), gl, 0, 0, hm); CE = K.espelho(K.CABECA)
            L += [(h(28.4) - .06, *fim[1:]), n(h(28.4), K.GUARDA), n(h(28.8), K.APONTA), n(h(29.2), P(K.APONTA, md=(.04, .46, .74), tor=(30, 18, 0))), n(h(30.4), P(K.APONTA, md=(.04, .46, .72))), n(h(37), K.GUARDA), (h(37.8), K.GUARDA, c(7.), gp, 0, 0, r), (h(38.2), K.CARGA_UP, c(7.), gp, 0, 0, r)]
            SO = P(K.DIRETO_D, md=(.0, .56, .58)); L += corre(N0 + w * 7., N0 + w * 1.25, gp, h(38.2) + 1, h(40) - 4) + [(h(40) - 2.5, K.CARGA_D, c(1.0), gp, 0, 0, r), (h(40) - 1.2, K.CARGA_D, c(1.0), gp, 0, 0, r), (h(40), SO, c(1.02), gp, 0, 0, r), (h(41), SO, c(1.02), gp, 0, 0, s_), (h(42) - .3, P(SO, tor=(40, 0, 0)), c(1.02), gp, 0, 0, s_), (h(42) + .8, K.BARRIGA, c(1.06), gp, 0, 0, s_)]
            for j in range(7): f = h(43 + .5 * j); L += [(f - .2, K.BARRIGA if j == 0 else (K.CABECA if j % 2 else CE), c(1.08 + .07 * j), gp, 0, 0, s_), (f + 1., CE if j % 2 else K.CABECA, c(1.12 + .07 * j), gp, 0, 0, s_)]
            L += [(h(47) - .4, K.CABECA, c(1.62), gp, 0, 0, s_), (h(47) + 2.6, K.BARRIGA, c(1.68, .05), gp, 0, 0, s_), (h(48.5) - .2, P(K.BARRIGA, me=(-.10, .50, .62), md=(.10, .52, .58)), xy(PAREDE - w * .30, .95), gp, -8, 0, s_), (h(48.5) + 1, K.ARCO, xy(PAREDE - w * .18, .95), gp, 0, 0, s_), (h(49.6), P(K.MOLE, me=(-.34, -.02, .8), md=(.34, -.02, .74)), xy(PAREDE - w * .18, .80), gp, 0, 6, s_),
                  (h(50.5) - .3, K.MOLE, xy(PAREDE - w * .2, .25), gp, 6, 0, s_), (h(50.5) + 3, K.ARCO, xy(PAREDE - w * .3, .5), gp, -10, 0, s_)]
            a = h(52) - 6; cc = lambda f: (CEU.x, CEU.y, altura(f)); L += [(a - .06, K.ARCO, xy(CEU, altura(a)), gp, -20, 0, s_), (a, K.ARCO, cc(a), 90, -14, 0, s_), (h(52) - .2, K.ARCO, cc(h(52)), 90, -10, 0, s_), (h(52) + 1, K.CABECA, cc(h(52) + 1), 90, 0, 0, s_), (h(52.5) + 1, CE, cc(h(52.5) + 1), 90, 0, 0, s_), (h(53) + .6, K.BARRIGA, cc(h(53)), 90, 0, 0, s_),
                  (h(53) + 5, K.ARCO, (CEU.x + .6, CEU.y, altura(h(54))), 90, -30, 0, s_), (h(55), K.MOLE, (CEU.x + .6, CEU.y, ALT_CEU), 60, -50, 10, s_), (h(58.5), P(K.MOLE, cab=(0, -30)), (CEU.x + .5, CEU.y, ALT_CEU - .6), 30, -62, 16, s_), (h(58.6) + 1, K.BARRIGA, (CEU.x + .4, CEU.y, ALT_CEU - 1.2), 30, -80, 10, s_), (h(60), K.BARRIGA, xy(CH, -.4), 30, -86, 0, s_)]
            n = lambda f, pose, hm=s_, x=0.: (f, pose, xy(CH + V((x, 0, 0))), 90, 0, 0, hm); md = 'medo'
            L += [(h(61), K.MOLE, xy(CH, -.64), 30, -86, 0, s_), (h(63) - .06, K.MOLE, xy(CH, -.64), 30, -86, 0, s_), n(h(63), K.CAIDO2), n(EPI + 22, K.CAIDO2), n(EPI + 40, P(K.CAIDO, cab=(0, -20))), n(EPI + 58, P(K.CAIDO, cab=(0, -34)), s_, .05), n(EPI + 99.9, P(K.CAIDO, cab=(0, -34)), s_, .05), n(EPI + 100, SENTADO2, md, .10), n(EPI + 106, SENTADO, md, .10), n(EPI + 112, SENTADO, md, .10), n(EPI + 122, AJOELHA, md), n(EPI + 132, IMPLORA, md), n(EPI + 150, P(REVERENCIA, pel=(0, 60, 0), tor=(0, 92, 0)), md), n(EPI + 176, REVERENCIA, md)]
        if i != 1:      # antes do céu, os caídos saem da frente da câmera e ficam ao fundo
            x, y = {0: (-4.3, 2.2), 2: (4.1, 2.6), 3: (5.2, -.6), 4: (-2.9, 3.6)}[i]; u = max(L, key=lambda k: k[0]); L += [(h(38), *u[1:]), (h(38) + .06, K.MOLE, xy(N0 + V({0: (4.5, -3.5, 0), 2: (-.9, 2.9, 0), 3: (-2.3, 1.3, 0), 4: (-2.6, 3.2, 0)}[i]), -.64), 70 * i, -84, 0, s_), (h(49), K.MOLE, xy(N0 + V({0: (4.5, -3.5, 0), 2: (-.9, 2.9, 0), 3: (-2.3, 1.3, 0), 4: (-2.6, 3.2, 0)}[i]), -.64), 70 * i, -84, 0, s_)]; L += [(h(49) + .06, K.MOLE, xy(CH + V((x, y, 0)), -.64), 60 * i, -84, 0, s_)]
        L.sort(key=lambda k: k[0]); L.append((FIM + 7, *L[-1][1:])); b['ks'] = L; b['hum'] = ('deboche', 'susto', 'raiva') + (('medo',) if i == 1 else ())
    return Bs

# ---------- esfera de energia ----------
def esfera(f):
    """Centro e raio."""
    topo = V((CEU.x - .5, CEU.y + .2, ALT_CEU + 7.1)); alvo = V((CEU.x + .5, CEU.y, ALT_CEU - .4)); r = 1.15 * suave(h(54) + 4, h(57.5), f)
    if f < h(58): return topo - V((0, 0, .3 * (1 - r))), r
    if f < h(58.6): return topo.lerp(alvo, (f - h(58)) / (h(58.6) - h(58))), r
    u = min(1, (f - h(58.6)) / (h(60) - h(58.6))); return alvo.lerp(V((CH.x, CH.y, .4)), u ** 1.5), r * (1 + .5 * u)

# ---------- câmera: cada plano é (primeiro frame, função do frame -> posição, alvo, lente, inclinação) ----------
def planos(H, Bs):
    A, B, C_, D, E = Bs; peito = lambda a, f: a.esqueleto(tau(f))['e2']
    A2.h = lambda n: round(72 + 9.7975 * n); A2.tau = lambda f: tau(NOVO(f)); velhos = A2.planos(H, Bs)
    inv = VELHO
    def segue(*quem, janela=5):
        def g(f, f0): fs = [max(f0, f + k) for k in range(-janela, 3)]; p = [sum((peito(a, x) for a in quem), V((0, 0, 0))) / len(quem) for x in fs]; return sum(p, V((0, 0, 0))) / len(p)
        return g
    def polar(alvo, ks, ceu=0):
        """ks: (frame, azimute, altura, distância, lente, inclinação, sobe alvo). ceu=1: altura contada a partir do alvo."""
        c = K.Curva([k[0] for k in ks], [k[1:] for k in ks]); f0 = ks[0][0]
        def g(f): az, z, d, mm, rr, sb = c(f); t = alvo(f, f0); a = math.radians(az); return V((t.x + math.sin(a) * d, t.y - math.cos(a) * d, z + ceu * t.z)), t + V((0, 0, sb)), mm, rr
        return (round(f0), g)
    def livre(*ks): c = K.Curva([k[0] for k in ks], [[*k[1], *k[2], *k[3:]] for k in ks]); return (round(ks[0][0]), lambda f: (lambda v: (V(v[:3]), V(v[3:6]), v[6], v[7]))(c(f)))
    fixo = lambda p: (lambda f, f0: V(p)); n = N0; mx, my = CH.x, CH.y; e = EPI; ux, uy = UF.x, UF.y; z = lambda k: V((0, 0, k))
    PL = [livre((0, (-.75, -2.6, 1.0), (.40, .25, .95), 27, 7), (10, (-.60, -2.45, .85), (.25, .12, .85), 27, 8), (18, (-.60, -2.5, .75), (-.12, -.05, .68), 25, 6), (34, (-.70, -2.75, .62), (-.48, -.20, .62), 25, 4), (62, (-.72, -2.5, .55), (-.50, -.22, .60), 26, 2)),
          livre((62, (.75, -2.5, 1.35), (.05, .10, .78), 27, -6), (84, (.60, -2.2, 1.0), (.02, .02, .66), 28, -7), (107, (.55, -2.0, .80), (.16, -.06, .62), 28, -6), (130, (.46, -1.8, .62), (.12, -.08, .62), 28, -5)),
          livre((130, (.70, .14, 1.72), (.04, .01, .46), 25, 6), (185, (.62, .13, 1.40), (.0, .0, .60), 25, 3)),
          livre((185, (.46, -.52, .30), (.78, .46, 1.22), 21, -5), (240, (.50, -.40, .26), (.78, .48, 1.28), 22, -9)),
          livre((240, (1.55, -1.95, .95), (.12, .0, .62), 27, 4), (315, (1.12, -1.50, .62), (.06, .0, .58), 28, 2)),
          livre((315, (.28, -.56, .48), (.74, .40, 1.20), 23, 8), (345, (.34, -.44, .44), (.72, .40, 1.18), 25, 11)),
          livre((345, (1.15, -1.15, .34), (.38, .20, .44), 25, 5), (357, (1.05, -1.02, .28), (.40, .22, .40), 26, 6), (378, (.98, -.92, .24), (.42, .22, .36), 27, 8))]
    PL += [(round(NOVO(f0)), (lambda g: lambda f: g(inv(f)))(g)) for f0, g in velhos if f0 < 264]
    PL += [polar(fixo(O + z(.95)), [(h(19.7), 16, .42, 3.2, 23, 5, .0), (h(21), 4, .30, 3.4, 21, 0, .05), (h(22.6), -8, .24, 3.0, 21, -5, .1)]),
           polar(segue(A, janela=2), [(h(22.65), -38, .60, 2.5, 25, -8, .0), (h(23) + 3, -30, .45, 2.4, 25, -10, .05), (h(23.65), -22, .5, 3.1, 23, -6, .1)]),
           polar(segue(C_, janela=1), [(h(23.65), 30, .35, 2.6, 23, 10, .45), (h(24) + 3, 26, .30, 2.5, 24, 8, .30), (h(24.65), 20, .34, 2.9, 23, 5, .30)]),
           polar(segue(E, janela=2), [(h(24.65), -66, .30, 2.4, 24, 8, .05), (h(25) + 3, -58, .26, 2.5, 23, 10, .15), (h(25.65), -50, .25, 2.9, 22, 6, .2)]),
           polar(segue(H, D, janela=2), [(max(h(25.65), h(26) - 3), -12, .75, 2.3, 25, 8, .0), (h(26) + (4 if h(26) + 4 < h(26.65) else 2), -20, .60, 2.1, 26, 10, .05), (h(26.65), -30, .50, 2.9, 23, 6, .05)]),
           polar(segue(E, janela=1), [(h(26.65), -58, 3.0, 2.8, 22, -9, .15), (h(27) + 1, -50, 2.6, 2.7, 22, -7, .1), (h(27) + 5, -18, .9, 3.3, 22, -3, .5), (h(28.5), -10, .6, 3.5, 22, 2, .7)]),
           polar(fixo(n + V((8.6, 3.6, 1.25))), [(h(28.5), -42, .55, 2.3, 24, -7, .0), (h(30.4), -50, .45, 1.9, 25, -9, .05)]),
           polar(fixo(n + V((.35, 0, .95))), [(h(30.4), 30, .30, 2.7, 22, 6, .05), (h(31.6), 12, .34, 3.1, 21, 3, .1)]),
           polar(fixo(n + V((1.02, .05, .95))), [(h(31.6), -34, .80, 3.3, 22, -7, .0), (h(33), -22, .55, 3.2, 22, -4, .05), (h(34.8), -8, .42, 3.5, 22, 3, .1)]),
           polar(fixo(n + V((1.9, 0, 1.25))), [(h(34.8), -84, 1.55, 4.0, 24, 0, -.1), (h(36.6), -80, 1.35, 3.7, 25, 3, .05), (h(37) + 3, -76, 1.30, 3.2, 26, 5, .1), (h(37.9), -74, 1.3, 3.5, 25, 3, .0)]),
           polar(segue(B, janela=3), [(h(37.9), -8, .40, 2.9, 22, 8, .0), (h(39), -14, .35, 2.3, 22, 10, .0), (h(39.5), -18, .4, 2.2, 22, 8, .0)]),
           polar(fixo(n + w * .5 + z(1.0)), [(h(39.5), 78, .70, 2.6, 24, -6, .0), (h(40), 70, .60, 2.3, 25, -8, .05), (h(41.7), 22, .45, 2.1, 26, 4, .05)]),
           polar(segue(H, B, B), [(h(41.7), 74, .70, 2.7, 24, 5, .0), (h(44), 60, .50, 2.4, 24, 9, .0), (h(46.4), 48, .40, 2.5, 24, 7, .05), (h(47) + 5, 40, .40, 2.9, 22, 5, .05)]),
           polar(segue(B, janela=3), [(h(47) + 5, 24, .9, 3.0, 22, -10, .1), (h(48.5), 38, 1.0, 3.2, 23, -6, .1), (h(49.1), 44, 1.0, 3.0, 24, -4, .0)]),
           polar(segue(H, janela=3), [(h(49.1), 140, .40, 2.4, 22, 12, .1), (h(49.8), 120, .5, 2.2, 22, 10, .0), (h(50.1), 100, .55, 2.4, 23, 8, .0)]),
           polar(fixo(PAREDE - w * .5 + z(.05)), [(h(50.1), 58, .40, 2.5, 24, -8, .0), (h(50.5) + 3, 50, .30, 2.4, 24, -10, .2), (h(51.4), 44, .26, 2.8, 22, -8, 2.6)]),
           polar(segue(H, B, janela=1), [(h(52) - 6, -24, 1.0, 2.7, 24, 10, .0), (h(53), 18, 1.3, 2.5, 25, -6, .0), (h(54), 40, 1.6, 2.9, 24, -10, .0)], 1),
           polar(segue(H, janela=1), [(h(54), -20, -.75, 2.3, 23, 8, .35), (h(56), 4, -1.1, 3.6, 21, 3, 1.1), (h(57.4), 14, -1.2, 4.0, 21, 0, 1.3)], 1),
           livre((h(57.4), (CEU.x + 1.7, CEU.y - 1.6, ALT_CEU - 1.4), (CEU.x + .1, CEU.y, ALT_CEU + 1.6), 21, -9), (h(58.6), (CEU.x + 1.8, CEU.y - 1.9, ALT_CEU - 1.6), (CEU.x + .2, CEU.y, ALT_CEU + .6), 21, -6)),
           livre((h(58.6), (mx + 2.2, my - 6.8, .40), (mx, my, 5.2), 20, 5), (h(60), (mx + 2.0, my - 6.4, .40), (mx, my, 1.9), 21, 2), (h(61.6), (mx + 1.2, my - 6.0, .5), (mx, my, 1.7), 22, 0)),
           livre((h(61.6), (mx - .6, my - 4.6, .28), (mx - 1.3, my, 1.9), 22, -4), (h(63.2), (mx - .9, my - 4.0, .30), (mx - 1.4, my, 1.0), 23, -2), (e + 14, (mx - 1.0, my - 3.7, .34), (mx - 1.3, my, .85), 24, 0), (e + 50, (mx - .75, my - 3.1, .42), (mx - .7, my, .80), 25, 0)),
           livre((e + 50, (mx - .42, my - 1.12, .34), (ux + .12, uy, .92), 23, 5), (e + 100, (mx - .55, my - .95, .28), (ux + .10, uy, .96), 24, 9)),
           livre((e + 100, (ux - .55, uy - 1.00, 1.75), (mx - .16, my, .44), 24, -6), (e + 176, (ux - .10, uy - .98, 1.45), (mx - .22, my, .36), 25, -3)),
           livre((e + 176, (ux - .55, uy - 2.1, .70), (ux + .05, uy, .98), 27, 3), (e + 222, (ux - .75, uy - 3.0, .62), (ux - .12, uy - .5, .95), 27, 1), (FIM + 3, (ux - .95, uy - 4.1, .58), (ux - .3, uy - 1.2, .95), 27, 0))]
    return sorted(PL, key=lambda p: p[0])
