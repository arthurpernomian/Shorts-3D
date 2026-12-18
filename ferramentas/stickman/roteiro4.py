"""Vídeo 2 do stickman, CONSTÂNCIA (her, raios brancos) contra MOTIVAÇÃO (che, raios vermelhos): coreografia, câmeras, falas e barra, plano a plano. Quem desenha é video4.py.
Tempo em colcheias da REVENGE 4.0 (7,3631 frames). A virada da música é a colcheia 52 (frame 383).
Cada plano: S(nome, início, fim, herói, chefe, câmera, ...). Chaves com tempo local: (t, pose, (x, y, z), giro, humor[, tombo[, rolagem]])."""
import math
import corpo as K
from corpo import P
from cena import V
from luta import suave
from roteiro3 import SENTADO, ANDA1, ANDA2, VOA

COL = 7.3631; fr = lambda q: round(COL * q); DROP = fr(52); FIM = fr(156) - 1; Q = lambda n: COL * n      # duração de n colcheias
PLANOS = []; FORA = (0, 0, -9)
def S(nome, a, b, her, che, cam, **k): PLANOS.append(dict(nome=nome, a=fr(a), b=fr(b), her=her, che=che, cam=cam, **k))

# ---------- poses ----------
BAIXA = P(q=(0, 0, .31), pel=(-35, 14, 0), tor=(-60, 26, 0), cab=(0, -22), me=(-.05, .34, .60), md=(.30, -.22, .50), pmd=(1, -.5, .6), fe=(-.16, .26, .03), fd=(.20, -.30, .03), pfe=(-.7, 1, .3), pfd=(.8, .6, .2))
FERIDO = P(q=(0, 0, .30), pel=(0, 26, 0), tor=(10, 46, 0), cab=(0, 12), me=(-.13, .40, .84), md=(.10, .16, .14), pme=(-1, .1, -.5), fe=(-.12, .18, .03), fd=(.14, -.26, .03))
JOELHOS = P(q=(0, 0, .30), pel=(0, 20, 0), tor=(0, 30, 0), cab=(0, 4), me=(-.14, .24, .22), md=(.14, .22, .20), fe=(-.12, .20, .03), fd=(.12, -.24, .03))
RESPIRA = P(q=(0, 0, .36), pel=(0, 6, 0), tor=(0, 2, 0), cab=(0, -2), me=(-.22, .16, .42), md=(.22, .16, .42), pme=(-1, -.3, 0), pmd=(1, -.3, 0), fe=(-.18, .12, .03), fd=(.18, -.10, .03), pfe=(-.7, 1, .2), pfd=(.7, 1, .2))
GIGANTE = P(q=(0, 0, .30), pel=(10, 20, 0), tor=(16, 34, -8), cab=(-10, 4), me=(-.30, .10, .92), md=(.34, .40, .36), pme=(-1, -.3, .3), pmd=(1, .1, .6), fe=(-.30, .10, .03), fd=(.28, -.04, .03), pfe=(-1, .8, .2), pfd=(1, .8, .2), be=(-.8, 1, 0), bd=(.8, 1, 0))
NOAR = P(q=(0, 0, .50), pel=(-25, 22, 0), tor=(-45, 8, 0), cab=(0, 14), me=(-.12, .34, .74), md=(.26, -.22, 1.02), pmd=(1, -.4, .6), fe=(-.10, .24, .34), fd=(.12, -.26, .24), be=(0, .3, -1), bd=(0, -.5, -1))
SOCO_AR = P(K.DIRETO_D, fe=(-.1, .24, .34), fd=(.12, -.26, .24))
BLOQUEIO = P(q=(0, 0, .40), pel=(20, 12, 0), tor=(34, 16, 0), cab=(0, -2), me=(-.16, .16, .62), md=(-.02, .40, .90), pmd=(1, .0, -.2), fe=(-.12, .20, .03), fd=(.14, -.24, .03))
CONTRA = P(K.DIRETO_D, q=(0, .10, .36), md=(-.01, .62, .70))
PISA = P(K.POUSO, cab=(0, -2))
CH_CARGA = P(K.CARGA_D, q=(.02, -.05, .38)); CH_SOCO = P(K.BAIXO_D, md=(0, .62, .55), cab=(0, 18)); CH_CARGA_E = {**K.espelho(CH_CARGA), **K.PES}; CH_SOCO_E = {**K.espelho(CH_SOCO), **K.PES}
CH_CHUTE = P(K.CHUTE, fd=(-.02, .56, .52), tor=(35, -14, 14)); ALTO = P(K.CRUZADO_D, md=(-.08, .52, .72))
CORRE_A = P(K.CORRE, cab=(0, -30)); CORRE_B = P(K.CORRE, cab=(0, -30), fe=(-.06, -.42, .22), fd=(.08, .16, .14), be=(0, -.2, -1), bd=(.2, 1, 0))
FURIA = P(K.ABRE, tor=(0, -20, 0), cab=(0, -8), me=(-.34, .16, .50), md=(.34, .16, .50), pme=(-1, -.4, .5), pmd=(1, -.4, .5), q=(0, 0, .42), fe=(-.17, .04, .03), fd=(.17, -.06, .03), be=(-.4, 1, 0), bd=(.4, 1, 0))
ESTENDE = P(K.DE_PE, q=(0, .02, .46), tor=(22, 22, 0), cab=(0, 10), md=(.03, .50, .52), pmd=(1, .1, -.5), me=(-.17, -.02, .46), fe=(-.10, .12, .03), fd=(.12, -.08, .03))
APERTO_H = P(K.DE_PE, tor=(18, 4, 0), cab=(0, -4), md=(.02, .42, .585), pmd=(1, .1, -.6)); APERTO_B = P(K.DE_PE, tor=(18, 6, 0), cab=(0, 8), md=(.0, .36, .525), pmd=(1, .1, -.6))
EXAUSTO = P(K.MOLE, q=(0, 0, .42), fe=(-.12, .06, .03), fd=(.12, -.06, .03), tor=(0, 18, 0), be=(-.2, 1, 0), bd=(.2, 1, 0), cab=(8, 34)); NO_CHAO = P(SENTADO, cab=(0, -22), tor=(0, -14, 0))

# ---------- câmeras de uso repetido ----------
def perfil(dist=3.1, alto=.75, alvo=.90, mm=30, gira=0., rol=0., meio=None):
    """De lado para a linha da luta, girando em volta do meio dela."""
    def c(u, f, H, B):
        m = (H['e2'] + B['e2']) / 2 if meio is None else V(meio); a = math.radians(-90 - gira / 2 + gira * u); return V((m.x + math.cos(a) * dist, m.y + math.sin(a) * dist, alto)), V((m.x, m.y, alvo)), mm, rol, None
    return c
def rosto(de, alvo=(0, 0, 0), mm=44, mm2=None, rol=0, foco=1.6, quem='H'):
    def c(u, f, H, B): p = (H if quem == 'H' else B)['cab']; e = 1 - (1 - u) ** 2; return p + V(de), p + V(alvo), mm + ((mm2 or mm) - mm) * e, rol, foco
    return c
fixa = lambda p0, p1, a0, a1, m0, m1=None, r0=0, r1=None: lambda u, f, H, B: (V(p0).lerp(V(p1), u), V(a0).lerp(V(a1), u), m0 + ((m1 or m0) - m0) * u, r0 + ((r0 if r1 is None else r1) - r0) * u, None)

# luz: (ambiente, contraluz, segunda contraluz, frente, força do contraluz, força da frente, distância)
VERM, FOGO, FRIO, AZUL, NEUTRO = (.72, .84, 1), (.95, .62, .42), (.45, .58, 1), (1, .07, .03), (.8, .8, .88)      # VERM é o lado da Constância (branco) e AZUL o da Motivação (vermelho)
NOITE = (.5, FOGO, FRIO, FRIO, 150, 65, 2.2); LADOS = (.42, AZUL, VERM, NEUTRO, 230, 80, 2.3)

# ========== 1. O chefe volta e o menino perde ==========
CARA = P(q=(0, 0, .45), pel=(0, 6, 0), tor=(0, 18, 0), cab=(0, -6), me=(-.24, -.06, .42), md=(.24, -.06, .42), pme=(-1, -.8, .2), pmd=(1, -.8, .2), fe=(-.11, .10, .03), fd=(.12, -.14, .03))
CARA_B = P(CARA, q=(0, 0, .42), tor=(0, 27, 0), cab=(0, -10))
S('cara', 0, 6, [(0, CARA, (-.50, 0, 0), -90, 'raiva'), (43, P(CARA, tor=(0, 22, 0)), (-.47, 0, 0), -90, 'foco')], [(0, CARA_B, (.56, 0, 0), 90, 'deboche'), (43, P(CARA_B, tor=(0, 31, 0)), (.53, 0, 0), 90, 'raiva')],
  fixa((.12, -2.75, 1.02), (-.04, -1.95, 1.14), (.02, 0, 1.16), (.02, 0, 1.30), 29, 31, 5, -2), luz=LADOS, fx=['vermelho2', 'azul2', 'chao_verm', 'chao_azul', 'fundo_verm', 'fundo_azul'], pedras=True, poder=1, poder_b=lambda t: 1, tremor={0: .06})
S('rosto_c', 6, 7.5, [(0, P(CARA, cab=(0, 4)), (0, 0, 0), 180, 'foco')], [(0, K.RI, FORA, 0, 'deboche')], rosto((.22, -.86, -.02), (0, 0, -.01), 40, 46, -6), luz=(.30, VERM, VERM, FRIO, 40, 24, 1.2), fx=['brasas'], poder=1)
S('rosto_m', 7.5, 9, [(0, K.RI, FORA, 0, 'foco')], [(0, P(CARA, cab=(0, 4)), (0, 0, 0), 180, 'deboche')], rosto((-.22, -.90, -.02), (0, 0, -.01), 40, 46, 6, 1.6, 'B'), luz=(.30, AZUL, AZUL, FRIO, 60, 34, 1.2), foco='B', fx=['cinzas', 'azul'], poder_b=lambda t: 1)
S('investida', 9, 13, [(0, K.GUARDA, (-.30, 0, 0), -90, 'raiva'), (10.4, K.GUARDA, (-.30, 0, 0), -90, 'susto'), (12, K.BARRIGA, (-.50, 0, .05), -90, 'dor'), (20, K.BARRIGA, (-1.0, 0, 0), -90, 'dor')],
  [(0, K.CORRE, FORA, 90, 'grito'), (7.9, CH_CARGA, FORA, 90, 'grito'), (8, CH_CARGA, (.95, 0, 0), 90, 'grito'), (10, CH_SOCO, (.82, 0, 0), 90, 'grito'), (15, CH_SOCO, (.76, 0, 0), 90, 'deboche')],
  fixa((.2, -3.5, .6), (-.1, -3.2, .6), (.05, 0, .95), (-.15, 0, .85), 29, 31, 8, 4), luz=LADOS, some_b=lambda t: t < 8, saltos=[8], riscos=[(5, 1, .30, .02, 2.6, 'azul')], golpes=[(10, 'B', 'md', 3)], maos_b=(0, 0), poder_b=lambda t: 1)
S('surra', 13, 19, [(0, K.PROTEGE, (0, 0, 0), -90, 'medo'), (7, K.PROTEGE, (0, 0, 0), -90, 'medo'), (8.6, K.CABECA, (-.08, 0, 0), -90, 'dor'), (17.8, K.PROTEGE, (-.08, 0, 0), -96, 'dor'), (19.4, P(K.BARRIGA, tor=(-20, 60, 12)), (.04, 0, 0), -84, 'dor'), (28.6, K.ENCOLHE, (.02, 0, .0), -90, 'dor'), (30.4, K.ARCO, (-.05, 0, .16), -90, 'dor'), (36, K.MOLE, (-.08, 0, .05), -90, 'dor'), (38.4, K.MOLE, (-.08, 0, .02), -90, 'dor'), (40, K.BARRIGA, (-.35, 0, .12), -90, 'dor')],
  [(0, CH_CARGA, (1.02, 0, 0), 90, 'raiva'), (5.5, CH_CARGA, (1.02, 0, 0), 90, 'raiva'), (7, CH_SOCO, (1.0, 0, 0), 90, 'raiva'), (11, CH_SOCO, (1.0, 0, 0), 90, 'deboche'), (12, CH_CARGA_E, (-1.15, .05, 0), -90, 'deboche'), (16.5, CH_CARGA_E, (-1.15, .05, 0), -90, 'raiva'), (18, CH_SOCO_E, (-1.06, .05, 0), -90, 'raiva'), (22, CH_SOCO_E, (-1.06, .05, 0), -90, 'deboche'),
   (23, K.CARGA_UP, (.80, 0, 0), 90, 'raiva'), (27.5, K.CARGA_UP, (.80, 0, 0), 90, 'raiva'), (29, P(K.GANCHO, md=(0, .40, .70)), (.74, 0, 0), 90, 'raiva'), (33, K.CARGA_CH, (1.0, 0, 0), 90, 'raiva'), (36.8, K.CARGA_CH, (1.0, 0, 0), 90, 'raiva'), (38.4, CH_CHUTE, (.92, 0, 0), 90, 'grito')],
  perfil(3.1, .62, .92, 30, 70, -5, (0, 0, 0)), luz=LADOS, saltos=[12, 23], golpes=[(7, 'B', 'md', 1), (18, 'B', 'me', 2), (29, 'B', 'md', 2), (38.4, 'B', 'fd', 3)], fx=['azul'], poder_b=lambda t: 1)
S('voa', 19, 22, [(0, K.ARCO, (0, 2.4, .85), 0, 'dor', -40), (15, K.ARCO, (-.12, -.15, .62), 0, 'dor', -62), (21, K.ARCO, (-.16, -.55, .30), 0, 'dor', -78)], [(0, CH_CHUTE, (.15, 3.3, 0), 180, 'grito'), (12, P(K.GUARDA, cab=(0, 10)), (.15, 3.3, 0), 180, 'deboche')],
  fixa((.40, -2.0, .30), (.30, -2.15, .30), (-.02, 1, 1.0), (-.06, 1, .90), 23, 24, -9, -4), luz=(.42, AZUL, FOGO, NEUTRO, 190, 75, 2.0), fx=['vento'])
S('ferido', 22, 27, [(0, FERIDO, (0, 0, 0), -90, 'apagado'), (36, P(FERIDO, cab=(0, 5)), (0, 0, 0), -90, 'apagado')], [(0, K.RI, FORA, 0, 'deboche')],
  rosto((.40, -1.02, .04), (.10, 0, -.07), 41, 44, -5, 1.4), luz=(.5, FOGO, FOGO, FRIO, 10, 22, 1.2), fx=['cinzas'], pos='ferido')
S('ameaca', 27, 31, [(0, JOELHOS, (-.52, .05, 0), -20, 'dor'), (28, P(JOELHOS, cab=(0, -6)), (-.52, .05, 0), -20, 'dor')],
  [(0, ANDA1, (.40, 2.7, 0), 176, 'deboche'), (9, ANDA2, (.36, 2.25, 0), 176, 'deboche'), (18, ANDA1, (.32, 1.8, 0), 176, 'raiva'), (26, P(K.CARGA_D, cab=(0, 6)), (.30, 1.6, 0), 176, 'raiva')],
  fixa((-.10, -1.75, .50), (-.02, -1.60, .42), (.05, 1.5, .98), (.10, 1.5, 1.02), 25, 27, 7, 4), luz=(.42, AZUL, AZUL, NEUTRO, 220, 60, 2.4), foco='B', fx=['azul', 'chao_azul'], poder_b=lambda t: 1)
S('fecha', 31, 35, [(0, JOELHOS, (0, 0, 0), 180, 'dor'), (6, P(JOELHOS, cab=(0, -2)), (0, 0, 0), 180, 'medo'), (15, P(JOELHOS, cab=(0, 0)), (0, 0, 0), 180, 'fechado'), (29, P(JOELHOS, cab=(0, -3)), (0, 0, 0), 180, 'fechado')], [(0, K.RI, FORA, 0, 'deboche')],
  rosto((.16, -.98, -.03), (0, 0, -.02), 37, 45, 4, 1.4), luz=(.4, FOGO, AZUL, FRIO, 22, 20, 1.2), fx=['cinzas'])
S('sopra', 35, 39, [(0, RESPIRA, (0, 0, 0), 172, 'fechado'), (10, RESPIRA, (0, 0, 0), 172, 'sopro_f'), (29, P(RESPIRA, q=(0, 0, .345)), (0, 0, 0), 172, 'sopro_f')], [(0, K.RI, FORA, 0, 'deboche')],
  fixa((-.42, -1.65, .26), (-.28, -1.38, .30), (0, 0, .98), (0, 0, 1.06), 27, 29, -7, -2), luz=(.40, FOGO, FOGO, FRIO, 120, 50, 2.), fx=['vapor', 'vento'], pedras=True)
S('acende', 39, 42, [(0, P(FERIDO, cab=(0, 2), me=(-.16, .20, .30)), (0, 0, 0), -90, 'medo'), (21, P(FERIDO, cab=(0, -6), me=(-.16, .20, .30)), (0, 0, 0), -90, 'foco')], [(0, K.RI, FORA, 0, 'deboche')],
  rosto((.60, -.60, .03), (.06, -.05, -.005), 46, 55, 5, 1.2), luz='acende', fx=['acende'])
S('raio', 42, 46, [(0, P(BAIXA, q=(0, 0, .36)), (0, 0, 0), 160, 'raiva'), (6, BAIXA, (0, 0, 0), 160, 'raiva'), (29, P(BAIXA, q=(0, 0, .29)), (0, 0, 0), 160, 'raiva')], [(0, K.RI, FORA, 0, 'deboche')],
  fixa((-.50, -2.25, .42), (-.20, -1.90, .42), (0, 0, .66), (0, 0, .66), 30, 30, 7, -3), luz=(.32, VERM, VERM, NEUTRO, 120, 75, 2.2), fx=['vermelho2', 'chao_verm', 'fundo_verm'], pedras=True, pos='cinza', poder=1)
S('chao', 46, 49, [(0, BAIXA, (0, 0, 0), 0, 'foco'), (21, P(BAIXA, q=(.01, -.05, .28)), (0, 0, 0), 0, 'foco')], [(0, K.RI, (1.75, 4.4, 0), 180, 'deboche'), (10, P(K.GUARDA, cab=(0, 6)), (1.75, 4.4, 0), 180, 'susto')],
  fixa((.56, -.90, .12), (.56, -.85, .12), (.24, 1.2, .86), (.24, 1.2, .86), 18, 19, -13), luz=NOITE, fx=['chao_verm'], pedras=True, poder=1)
S('olhos', 49, 50.5, [(0, BAIXA, (0, 0, 0), 180, 'foco')], [(0, K.RI, FORA, 0, 'deboche')], rosto((0, -.70, .02), (0, 0, -.01), 46, 52, 0, None), luz=(.15, (1, 1, 1), (1, 1, 1), (1, 1, 1), 60, 34, 1.2), pos='neg', poder=1)
S('punho', 50.5, 52, [(0, BAIXA, (0, 0, 0), 180, 'foco')], [(0, K.RI, FORA, 0, 'deboche')], lambda u, f, H, B: (H['md'] + V((-.22, -.46, .10)), H['md'] + V((0, .02, 0)), 52 + 6 * u, 8, None), luz=(.15, (1, 1, 1), (1, 1, 1), (1, 1, 1), 60, 34, 1.2), foco='md', pos='neg_preto', poder=1)

# ========== 2. De igual para igual ==========
S('risco', 52, 55, [(0, K.CORRE, FORA, 0, 'raiva')],
  [(0, K.GUARDA, (0, 0, 0), 215, 'susto'), (2.5, K.CABECA, (.10, .04, 0), 235, 'dor'), (6, P(K.GUARDA, cab=(30, 0)), (.10, .04, 0), 250, 'susto'), (9.5, K.BARRIGA, (-.06, .02, 0), 170, 'dor'), (13, P(K.GUARDA, cab=(-30, 0)), (-.06, .02, 0), 150, 'susto'), (16.5, P(K.CABECA, tor=(-25, -34, -8), cab=(-34, -40)), (.04, .10, 0), 190, 'dor'), (21, K.PROTEGE, (.04, .12, 0), 190, 'medo')],
  lambda u, f, H, B: (V((.55 - .8 * u, -2.75 + .2 * u, .55)), V((0, 0, .95)), 29 + 2 * u, (-8, 7, -6)[min(2, int(u * 3))], None), luz='risco', foco='B', some_h=lambda t: True, riscos=[(0, -1, .10, .42, 1.9, 'fogo'), (7, 1, .50, .02, 3.1, 'fogo'), (14, -1, -.10, .55, 1.9, 'fogo')], batidas=[(2, 'cab', 2), (9, 'e1', 2), (16, 'cab', 2)], poder=1)
S('troca', 55, 60, [(0, K.CARGA_D, (-.62, 0, 0), -90, 'raiva'), (2.6, K.CARGA_D, (-.50, 0, 0), -90, 'raiva'), (4, K.DIRETO_D, (-.40, 0, 0), -90, 'raiva'), (7, K.DIRETO_D, (-.40, 0, 0), -90, 'raiva'), (9.5, K.ESQUIVA, (-.42, 0, 0), -90, 'foco'), (14, K.ESQUIVA, (-.42, 0, 0), -90, 'foco'), (16.6, K.CARGA_E, (-.40, 0, 0), -90, 'raiva'), (18, K.CRUZADO_E, (-.34, 0, 0), -90, 'raiva'), (21, K.CRUZADO_E, (-.34, 0, 0), -90, 'raiva'), (23.6, K.CARGA_D, (-.50, 0, 0), -90, 'raiva'), (25, BLOQUEIO, (-.50, 0, 0), -90, 'raiva'), (28, BLOQUEIO, (-.50, 0, 0), -90, 'raiva'), (30.6, K.CARGA_CH, (-.40, 0, 0), -90, 'raiva'), (32, K.CHUTE, (-.34, 0, 0), -90, 'grito')],
  [(0, K.GUARDA, (.50, 0, 0), 90, 'raiva'), (4, K.GUARDA, (.50, 0, 0), 90, 'raiva'), (5.4, K.BARRIGA, (.56, 0, 0), 90, 'dor'), (9.4, P(K.CARGA_D, cab=(0, 8)), (.62, 0, 0), 90, 'raiva'), (11, ALTO, (.52, 0, 0), 90, 'raiva'), (15, ALTO, (.52, 0, 0), 90, 'susto'), (18, ALTO, (.52, 0, 0), 90, 'susto'), (19.4, K.CABECA, (.60, 0, 0), 90, 'dor'), (23.4, CH_CARGA, (.80, 0, 0), 90, 'raiva'), (25, CH_SOCO, (.78, 0, 0), 90, 'raiva'), (28, CH_SOCO, (.78, 0, 0), 90, 'raiva'), (32, P(K.GUARDA), (.56, 0, 0), 90, 'susto'), (33.4, K.BARRIGA, (.72, 0, .06), 90, 'dor'), (36.8, K.BARRIGA, (1.15, 0, 0), 90, 'dor')],
  perfil(2.9, .62, .90, 30, -80, 5, (.08, 0, 0)), luz=LADOS, golpes=[(4, 'H', 'md', 2), (18, 'H', 'me', 2), (25, 'H', 'md', 1), (32, 'H', 'fd', 3)], fx=['vermelho'], poder=1)
_a = lambda g, r: (math.cos(math.radians(g)) * r, math.sin(math.radians(g)) * r, 0)
S('cima', 60, 63, [(0, K.CARGA_D, _a(200, .62), -70, 'raiva'), (4, BLOQUEIO, _a(200, .50), -70, 'raiva'), (7, BLOQUEIO, _a(212, .50), -58, 'raiva'), (9.6, K.CARGA_E, _a(250, .62), -20, 'raiva'), (11, K.DIRETO_E, _a(250, .50), -20, 'raiva'), (14, K.DIRETO_E, _a(262, .50), -8, 'raiva'), (16.6, K.CARGA_D, _a(300, .62), 30, 'raiva'), (18, BLOQUEIO, _a(300, .50), 30, 'raiva')],
  [(0, CH_CARGA, _a(20, .95), 110, 'raiva'), (4, CH_SOCO, _a(20, .78), 110, 'raiva'), (7, CH_SOCO, _a(32, .78), 122, 'raiva'), (9.6, CH_CARGA_E, _a(70, .95), 160, 'raiva'), (11, CH_SOCO_E, _a(70, .80), 160, 'raiva'), (14, CH_SOCO_E, _a(82, .80), 172, 'raiva'), (16.6, CH_CARGA, _a(120, .95), 210, 'raiva'), (18, CH_SOCO, _a(120, .78), 210, 'raiva')],
  lambda u, f, H, B: (V((.02, -.35, 4.6 - .5 * u)), V((0, 0, .3)), 30, -25 + 50 * u, None), luz=(.32, AZUL, VERM, (1, .75, .55), 260, 130, 2.6), golpes=[(4, 'H', 'md', 2), (11, 'H', 'me', 2), (18, 'H', 'md', 2)], fx=['aneis', 'vermelho', 'azul'], poder=1)
S('gigante', 63, 66, [(0, NOAR, (-1.15, 2.3, 1.10), 190, 'grito'), (13, NOAR, (-.98, 1.95, .98), 190, 'grito'), (19, SOCO_AR, (-.66, 1.15, .80), 190, 'grito', 18), (21, SOCO_AR, (-.56, .9, .66), 190, 'grito', 24)],
  [(0, P(GIGANTE, q=(0, 0, .36)), (-.02, .20, 0), 186, 'grito'), (5, GIGANTE, (-.02, .16, 0), 186, 'grito'), (12, GIGANTE, (-.02, .16, 0), 186, 'grito'), (16, P(GIGANTE, cab=(-38, -20)), (-.02, .16, 0), 186, 'susto'), (21, P(GIGANTE, cab=(-46, -18), q=(0, 0, .28)), (-.02, .16, 0), 186, 'susto')],
  fixa((-.42, -1.75, .30), (-.36, -1.65, .30), (-.10, 1, 1.14), (-.10, 1, 1.12), 21, 21, 9), luz=(.55, (.5, .65, 1), (1, .3, .12), (.8, .75, .9), 260, 75, 2.2), foco='B', fx=['bokeh', 'vermelho'], maos_b=(0, 1), poder=1)
S('choque', 66, 69, [(0, BLOQUEIO, (0, 0, 0), -90, 'raiva'), (21, P(BLOQUEIO, q=(0, .03, .39)), (.03, 0, 0), -90, 'grito')], [(0, CONTRA, (1.55, 0, 0), 90, 'raiva'), (21, P(CONTRA, q=(0, .11, .36)), (1.55, 0, 0), 90, 'raiva')],
  lambda u, f, H, B: (H['cab'] + V((.42, -1.0 + .10 * u, .02)), H['cab'] + V((.215, 0, -.05)), 31 + 2 * u, -7, 1.6), luz=(.16, FOGO, FOGO, FRIO, 26, 8, 1.2), fx=['contato'], poder=1)
S('choque2', 69, 71, [(0, BLOQUEIO, (0, 0, 0), -90, 'grito'), (14, P(BLOQUEIO, q=(0, .05, .39)), (.06, 0, 0), -90, 'grito')], [(0, CONTRA, (1.55, 0, 0), 90, 'raiva'), (8, P(CONTRA, q=(0, .07, .37)), (1.58, 0, 0), 90, 'susto'), (14, P(CONTRA, q=(0, 0, .38)), (1.62, 0, 0), 90, 'susto')],
  lambda u, f, H, B: (B['cab'] + V((-.62, -1.25 + .10 * u, -.10)), B['cab'] + V((-.30, 0, -.22)), 30 + 3 * u, 8, 1.6), luz=(.16, AZUL, AZUL, FRIO, 40, 10, 1.4), foco='B', fx=['contato'], poder=1)
S('estouro', 71, 72, [(0, PISA, FORA, 0, 'foco')], [(0, PISA, FORA, 0, 'dor')], fixa((0, -3, 1), (0, -3, 1), (0, 0, 1), (0, 0, 1), 30), luz=NOITE, pos='estouro')
S('separa', 72, 75, [(0, PISA, (-.35, 0, 0), -90, 'raiva'), (14, PISA, (-1.15, 0, 0), -90, 'raiva'), (21, PISA, (-1.25, 0, 0), -90, 'raiva')], [(0, K.GUARDA, (.40, .1, 0), 90, 'dor'), (14, P(K.GUARDA, q=(0, 0, .36)), (1.10, .1, 0), 90, 'raiva'), (21, P(K.GUARDA, q=(0, 0, .36)), (1.20, .1, 0), 90, 'raiva')],
  fixa((0, -3.4, .35), (0, -4.2, .40), (0, 0, 1.05), (0, 0, 1.0), 27, 29, -5, 0), luz=LADOS, tremor={0: .12}, poeira=[(0, (-.6, 0, .05), 12, .9), (0, (.6, 0, .05), 12, .9)], fx=['vermelho', 'azul'], poder=1)
S('furia', 75, 79, [(0, PISA, FORA, 0, 'foco')], [(0, FURIA, (0, 0, 0), 176, 'raiva'), (10, P(FURIA, tor=(0, 2, 0)), (0, 0, 0), 176, 'raiva'), (15, FURIA, (0, 0, 0), 176, 'grito'), (29, P(FURIA, tor=(0, -26, 0)), (0, 0, 0), 176, 'grito')],
  fixa((-.30, -2.0, 1.25), (-.16, -1.35, 1.40), (0, 0, 1.52), (0, 0, 1.60), 34, 38, -8, 3), luz=(.30, AZUL, AZUL, NEUTRO, 170, 60, 1.8), foco='B', fx=['azul2', 'fundo_azul'], poder_b=lambda t: suave(8, 16, t), poder=1)
S('riscos2', 79, 85, [(0, PISA, FORA, 0, 'foco')], [(0, PISA, FORA, 0, 'foco')], fixa((-1.2, -5.5, .5), (1.2, -5.5, .7), (0, 4, 4.2), (0, 4, 4.6), 22, 23, -6, 6), luz=(.5, FOGO, AZUL, FRIO, 0, 0, 2.2), fx=['duelo'], some_h=lambda t: True, some_b=lambda t: True)
_c = [(i * 3.6, CORRE_A if i % 2 == 0 else CORRE_B, (-6 + i * 1.25, -1.5, .03 * (i % 2)), -90, 'raiva') for i in range(9)]
def _corrida(u, f, H, B): e = suave(0, 1, u); c = H['cab']; return c + V((1.3 - .75 * e, -3.1 + 2.35 * e, -.35 + .36 * e)), c + V((.0 + .05 * e, 0, -.32 + .30 * e)), 30 + 10 * e, -8 + 10 * e, None
S('corrida', 85, 89, _c, [(0, PISA, FORA, 0, 'foco')], _corrida, luz=(.40, FOGO, VERM, FRIO, 130, 60, 1.8), fx=['vermelho', 'velocidade'], poder=1)
S('corpo', 89, 95, [(0, K.CORRE, (-1.1, 0, 0), -90, 'raiva'), (3.4, K.ESQUIVA, (-.50, 0, 0), -90, 'foco'), (8, K.ESQUIVA, (-.42, 0, 0), -90, 'foco'), (10.4, P(K.CARGA_D, q=(0, 0, .32)), (-.42, 0, 0), -90, 'raiva'), (12, K.BAIXO_D, (-.36, 0, 0), -90, 'raiva'), (15, K.BAIXO_D, (-.36, 0, 0), -90, 'raiva'), (18.4, K.CARGA_CH, (-.36, 0, 0), -90, 'raiva'), (20, K.JOELHO, (-.14, 0, .04), -90, 'raiva'), (23, K.JOELHO, (-.14, 0, .04), -90, 'raiva'), (26, K.CARGA_UP, (-.30, 0, 0), -90, 'foco'), (32.4, K.CARGA_UP, (-.30, 0, 0), -90, 'foco'), (34, K.GANCHO, (-.18, 0, .05), -90, 'grito'), (37, K.GANCHO2, (-.16, 0, .12), -90, 'grito')],
  [(0, P(K.CARGA_D, cab=(0, 8)), (.62, 0, 0), 90, 'raiva'), (3.6, P(K.CARGA_D, cab=(0, 8)), (.60, 0, 0), 90, 'raiva'), (5, ALTO, (.52, 0, 0), 90, 'grito'), (10, ALTO, (.52, 0, 0), 90, 'susto'), (12, ALTO, (.52, 0, 0), 90, 'susto'), (13.4, K.BARRIGA, (.58, 0, .04), 90, 'dor'), (20, K.BARRIGA, (.56, 0, 0), 90, 'dor'), (21.4, P(K.BARRIGA, tor=(0, 84, 0)), (.60, 0, .10), 90, 'dor'), (30, EXAUSTO, (.50, 0, 0), 90, 'dor'), (34, EXAUSTO, (.50, 0, 0), 90, 'susto'), (35.2, K.ARCO, (.54, 0, .20), 90, 'dor'), (44, K.ARCO, (.70, 0, 2.6), 90, 'dor', -30)],
  lambda u, f, H, B: (V((.15 + 1.6 * math.sin(-.6 + 1.5 * u), -2.7 + .5 * u, .70 - .38 * u)), V((.08, 0, .88 + .55 * max(0, u - .75) * 4)), 29, 6 - 14 * u, None), luz=LADOS, golpes=[(12, 'H', 'md', 2), (20, 'H', 'jd', 2), (34, 'H', 'md', 3)], fx=['vermelho'], poder=1)
S('sobe', 95, 98, [(0, PISA, FORA, 0, 'foco')], [(0, K.ARCO, (.0, 1.2, 2.6), 90, 'dor', -30), (21, K.ARCO, (.1, 1.6, 8.2), 90, 'dor', -100)],
  lambda u, f, H, B: (V((-.5, -1.4, .25)), B['e1'] + V((-.15, 0, -.7 + .4 * u)), 34 + 10 * u, 8, None), luz=(.5, FOGO, AZUL, NEUTRO, 190, 90, 2.4), foco='B', fx=['persegue'], some_h=lambda t: True)
S('marreta', 98, 102, [(0, K.MARRETA1, (-.10, 0, 9.75), -90, 'foco'), (13.6, P(K.MARRETA1, tor=(0, -34, 0)), (-.10, 0, 9.85), -90, 'raiva'), (16, K.MARRETA2, (.05, 0, 9.35), -90, 'grito'), (29, K.MARRETA2, (.10, 0, 9.0), -90, 'grito')],
  [(0, K.ARCO, (.50, 0, 8.3), 90, 'dor', -60), (15.6, K.ARCO, (.52, 0, 8.5), 90, 'susto', -66), (17, K.BARRIGA, (.56, 0, 8.2), 90, 'dor', -70), (24, K.BARRIGA, (.75, 0, 4.2), 90, 'dor', -80)],
  fixa((-.9, -2.5, 8.7), (-.6, -2.2, 8.6), (.15, 0, 10.0), (.15, 0, 9.85), 25, 27, -10, 2), luz=(.6, FOGO, AZUL, NEUTRO, 170, 70, 2.0), golpes=[(16, 'H', 'md', 3)], fx=['vermelho', 'vento'], poder=1)
S('queda', 102, 105, [(0, PISA, FORA, 0, 'foco')], [(0, K.ARCO, (0, 1.0, 6.5), 90, 'dor', -80), (6, K.ARCO, (0, 1.0, .35), 90, 'dor', -90), (9, P(K.CAIDO2), (0, 1.0, .25), 90, 'dor'), (14, K.CAIDO2, (0, 1.0, 0), 90, 'dor')],
  fixa((.5, -3.0, .30), (.3, -3.2, .35), (0, 1, 1.3), (0, 1, .85), 25, 29, 6, 0), luz=(.45, AZUL, FOGO, NEUTRO, 230, 80, 2.5), foco='B', tremor={6: .20}, riscos=[], batidas=[(6, 'q', 3)], poeira=[(6, (0, 1.0, .1), 30, 1.8)], fx=['aneis_queda'], pedras_sobe=6, some_h=lambda t: True)
S('levanta', 105, 109, [(0, PISA, (-.42, -.1, 0), -8, 'foco')], [(0, K.CAIDO, (.35, 2.7, 0), 176, 'raiva'), (12, K.POUSO, (.35, 2.7, 0), 176, 'raiva'), (22, FURIA, (.35, 2.7, 0), 176, 'grito'), (29, P(FURIA, tor=(0, -26, 0)), (.35, 2.7, 0), 176, 'grito')],
  fixa((.15, -1.9, .55), (.10, -1.7, .50), (.10, 1.5, .85), (.12, 1.5, 1.0), 26, 28, -7, -3), luz=(.30, AZUL, AZUL, NEUTRO, 260, 50, 2.4), foco='B', poeira=[(-8, (.35, 2.8, .1), 22, 1.5)], fx=['azul2', 'chao_azul'], poder_b=lambda t: 1, poder=1)
S('frente', 109, 113, [(0, P(BAIXA, cab=(0, -14)), (-.82, 0, 0), -90, 'foco'), (29, P(BAIXA, q=(0, -.03, .29), cab=(0, -14)), (-.85, 0, 0), -90, 'foco')], [(0, P(K.CARGA_D, q=(0, -.04, .34)), (.86, .05, 0), 90, 'raiva'), (29, P(K.CARGA_D, q=(0, -.07, .32)), (.90, .05, 0), 90, 'raiva')],
  fixa((0, -4.0, .30), (0, -3.5, .30), (0, 0, 1.12), (0, 0, 1.06), 27, 27, 0), luz=(.22, VERM, AZUL, NEUTRO, 190, 22, 2.4), lados=True, fx=['vermelho', 'azul', 'chao_verm', 'chao_azul', 'vento'], pedras=True, poder=1, poder_b=lambda t: 1)
S('mao', 113, 115, [(0, BAIXA, (0, 0, 0), 180, 'foco')], [(0, K.RI, FORA, 0, 'deboche')], lambda u, f, H, B: (H['md'] + V((-.30, -.50, .06)), H['md'] + V((.0, .02, .0)), 40 + 8 * u, -10, 2.0), luz=(.25, VERM, FOGO, FRIO, 34, 16, 1.0), foco='md', fx=['na_mao'], maos_h=lambda t: (0, 1 if t < 6 else 0), poder=1)
S('olho2', 115, 118, [(0, BAIXA, (0, 0, 0), 180, 'fechado'), (6, BAIXA, (0, 0, 0), 180, 'fechado'), (8, BAIXA, (0, 0, 0), 180, 'foco')], [(0, K.RI, FORA, 0, 'deboche')], lambda u, f, H, B: (H['cab'] + H['Rh'] @ V((.095, .60, .02)), H['cab'] + H['Rh'] @ V((.079, .19, .012)), 60 + 12 * u, 6, 1.6), luz='acende', fx=['brasas'], poder=1)
S('neg2', 118, 119, [(0, P(BAIXA), (0, 0, 0), 180, 'grito')], [(0, K.RI, FORA, 0, 'deboche')], rosto((0, -.80, .02), (0, 0, -.02), 44, 48, -6, None), luz=(.15, (1, 1, 1), (1, 1, 1), (1, 1, 1), 60, 34, 1.2), pos='neg_preto', poder=1)
S('cometa', 119, 123, [(0, VOA, (-4.6, -.2, .25), -90, 'grito', 22), (20, VOA, (.05, 0, .12), -90, 'grito', 14), (29, K.DIRETO_D, (.55, 0, .05), -90, 'grito', 6)], [(0, P(K.CARGA_D, q=(0, -.04, .34)), (1.75, .30, 0), 96, 'grito'), (19, CH_CARGA, (1.72, .30, 0), 96, 'grito'), (22, CH_SOCO, (1.64, .30, 0), 96, 'grito'), (29, CH_SOCO, (1.70, .30, 0), 96, 'susto')],
  lambda u, f, H, B: (H['cab'] + V((.40 - .30 * u, -3.1 + .7 * u, -.28)), H['cab'] + V((.10 + .45 * u, 0, -.18)), 27 + 2 * u, -14 + 16 * u, None), luz=(.16, FOGO, AZUL, FRIO, 190, 50, 2.0), fx=['cometa'], poder=1, poder_b=lambda t: 1)
S('estouro2', 123, 124, [(0, PISA, FORA, 0, 'foco')], [(0, PISA, FORA, 0, 'dor')], fixa((0, -3, 1), (0, -3, 1), (0, 0, 1), (0, 0, 1), 30), luz=NOITE, pos='estouro')

# ========== 3. A mão estendida (parte calma da música) ==========
S('pouso', 124, 131, [(0, PISA, (-.05, 1.2, 0), 170, 'raiva'), (10, PISA, (-.05, .45, 0), 172, 'raiva'), (22, PISA, (-.05, .22, 0), 172, 'foco'), (34, P(PISA, cab=(0, -4)), (-.05, .20, 0), 172, 'fechado'), (40, P(PISA, cab=(0, -6)), (-.05, .20, 0), 172, 'sopro_f')],
  [(0, EXAUSTO, (.80, 3.2, 0), 10, 'dor'), (26, EXAUSTO, (.80, 3.2, 0), 10, 'dor'), (34, JOELHOS, (.80, 3.2, 0), 10, 'dor'), (43, K.CAIDO2, (.80, 3.3, 0), 10, 'dor')],
  fixa((.15, -1.45, .40), (.20, -1.75, .42), (.12, 1, .74), (.12, 1, .74), 25, 26, -5, 0), luz=(.5, FOGO, FOGO, FRIO, 170, 65, 2.2), tremor={0: .12}, poeira=[(0, (-.2, .8, .05), 9, .5)], fx=['vapor_tarde'], poder=lambda t: 1 - suave(24, 38, t))
S('vencido', 131, 137, [(0, K.DE_PE, (-.30, .02, 0), -6, 'calmo'), (43, K.DE_PE, (-.30, .02, 0), -6, 'calmo')], [(0, K.CAIDO, (.28, 1.75, 0), 172, 'dor'), (12, NO_CHAO, (.28, 1.85, 0), 172, 'medo'), (43, P(NO_CHAO, cab=(0, -18)), (.28, 1.88, 0), 172, 'medo')], 
  fixa((.30, -1.05, 1.62), (.25, -.92, 1.55), (.12, 1.7, .12), (.14, 1.7, .14), 28, 30, 4, 2), luz=(.6, FOGO, (1, .5, .25), NEUTRO, 150, 80, 2.2), foco='B', ceu=.35, maos_b=(1, 1))
S('estende', 137, 143, [(0, K.DE_PE, (-.06, .62, 0), 180, 'calmo'), (10, ANDA1, (-.06, .50, 0), 180, 'calmo'), (19, ESTENDE, (-.06, .36, 0), 180, 'calmo'), (43, P(ESTENDE, md=(.03, .52, .53)), (-.06, .34, 0), 180, 'gentil')], [(0, NO_CHAO, FORA, 0, 'medo')],
  fixa((-.10, -1.30, .62), (-.08, -1.15, .66), (-.02, 0, 1.12), (-.02, 0, 1.10), 30, 32, -3, 0), luz=(.7, (1, .55, .25), (1, .45, .2), NEUTRO, 210, 70, 2.0), maos_h=lambda t: (0, 2 if t > 10 else 1), ceu=.6)
S('olhar', 143, 147, [(0, K.DE_PE, FORA, 0, 'calmo')], [(0, NO_CHAO, (0, 0, 0), 180, 'medo'), (8, P(NO_CHAO, cab=(0, -10)), (0, 0, 0), 180, 'susto'), (20, P(NO_CHAO, cab=(0, -4)), (0, 0, 0), 180, 'gentil')],
  rosto((.26, -1.10, .10), (.0, 0, -.02), 34, 39, 4, 1.6, 'B'), luz=(.6, (1, .5, .2), (1, .4, .15), NEUTRO, 40, 34, 1.3), foco='B', ceu=.75)
S('fim', 147, 156, [(0, APERTO_H, (-.58, 0, 0), -112, 'gentil'), (30, P(APERTO_H, md=(.02, .42, .63)), (-.58, 0, 0), -112, 'gentil'), (38, APERTO_H, (-.58, 0, 0), -112, 'gentil')], [(0, APERTO_B, (.58, 0, 0), 112, 'gentil'), (30, P(APERTO_B, md=(.0, .36, .565)), (.58, 0, 0), 112, 'gentil'), (38, APERTO_B, (.58, 0, 0), 112, 'gentil')],
  fixa((.25, -2.5, .75), (-.1, -3.5, .95), (0, 0, 1.05), (0, 0, 1.25), 31, 30, 3, 0), luz=(1.0, (1, .5, .2), (1, .45, .18), NEUTRO, 260, 60, 2.4), ceu=1.)

# ---------- texto na tela: (início, fim, quem, frase, (x, y), tamanho), x e y de -1 a 1 ----------
_p = {p['nome']: p['a'] for p in PLANOS}; _z = {p['nome']: p['b'] for p in PLANOS}
FALAS = [(_p['surra'] + 2, _z['surra'] - 6, 'motivacao', 'HOJE EU TÔ|IMPARÁVEL!', (0, -.60), 1.15), (_p['ferido'] + 4, _z['ferido'] - 3, 'motivacao', 'DESISTE!', (.10, -.52), 1.35), (_p['ameaca'] + 3, _z['ameaca'] - 2, 'motivacao', 'AMANHÃ VOCÊ|NEM VOLTA!', (-.04, -.60), 1.1),
         (_p['sopra'] + 5, _z['sopra'] - 1, 'constancia', 'SÓ MAIS|UM DIA.', (0, -.60), 1.2), (_p['furia'] + 12, _z['furia'] - 1, 'motivacao', 'AGORA VAI!!', (0, -.60), 1.4), (_p['vencido'] + 10, _z['vencido'] - 2, 'motivacao', 'CANSEI...', (0, -.52), 1.3), (_p['estende'] + 14, _z['estende'] - 2, 'constancia', 'VEM COMIGO.|TODO DIA.', (0, -.60), 1.15)]
FINAL = (_p['fim'] + 12, FIM, 'MOTIVAÇÃO COMEÇA.', 'CONSTÂNCIA TERMINA.')      # frase de fechamento, sem balão
NOMES = (0, _p['cara'] + fr(9) - 6)      # trecho em que os nomes ficam grandes
SEM_BARRA = ['olhos', 'punho', 'estouro', 'neg2', 'estouro2', 'estende', 'olhar', 'fim']
# a da Motivação começa cheia, gasta a cada troca e tem um último surto; a da Constância sobe igual em todo frame
MOTIVACAO = [(0, 1.), (DROP, 1.), (_z['risco'], .88), (_z['troca'], .76), (_z['cima'], .68), (_z['gigante'], .60), (_z['choque2'], .44), (_p['furia'], .34), (_p['furia'] + 12, .34), (_p['furia'] + 17, 1.), (_z['furia'], .96), (_z['riscos2'], .62), (_z['corrida'], .56), (_z['corpo'], .38), (_z['marreta'], .24), (_z['levanta'], .18), (_z['frente'], .12), (_z['cometa'], .03), (_z['estouro2'], 0.), (FIM, 0.)]
CONSTANCIA = [(0, .04), (_z['cometa'], 1.), (FIM, 1.)]

# ---------- abertura com o movimento do Mixamo (vídeo 3, pedido do dono em 17/12: "coloque esses movimentos nos nossos bonecos também") ----------
# MIXAMO=1 troca as poses feitas à mão dos planos investida, surra e voa pela mesma luta dos manequins (abertura5.py), convertida em mixamo_stick.py.
import os as _os
if _os.environ.get('MIXAMO') == '1':
    import mixamo_stick as _MX
    _GOL = (76, 103, 114, 125, 134)
    _hum_m = lambda f: 'grito' if any(0 <= f - k < 4 for k in _GOL) else 'raiva'
    _hum_c = lambda f: 'foco' if f < 76 else 'dor'
    for _x in PLANOS:
        if _x['nome'] in ('investida', 'surra', 'voa'):
            _x['her'] = _MX.chaves('C', _x['a'], _x['b'], 1.52, _hum_c, _x['a']); _x['che'] = _MX.chaves('M', _x['a'], _x['b'], 1.70, _hum_m, _x['a'])
            for _k in ('some_b', 'saltos', 'riscos', 'maos_b'): _x.pop(_k, None)
    _q = {x['nome']: x for x in PLANOS}
    _q['investida'].update(cam=perfil(3.2, .55, .95, 28, 12, 4), golpes=[(10, 'B', 'me', 3)])
    _q['surra'].update(cam=perfil(3.1, .55, .98, 28, 22, -5), golpes=[(7, 'B', 'md', 1), (18, 'B', 'md', 2), (29, 'B', 'me', 2), (38, 'B', 'fd', 3)])
    _q['voa'].update(cam=perfil(3.4, .50, .80, 24, 20, 4, (-.5, 0, 0)), fx=['vento'])
