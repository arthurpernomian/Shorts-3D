"""Corpo articulado do stickman, versão 2.
O que mudou em relação a luta.py, a partir do levantamento das referências (desmontagens/luta_naruto.md):
- quadril e peito giram separados, com ombros e bacia de largura própria: o golpe nasce da torção;
- coluna em quatro partes, que dobra; cabeça com giro próprio;
- pés presos ao chão em coordenadas do mundo: só saem do lugar quando dão um passo;
- o quadril se adianta, o peito vem depois, o braço por último (cadeia do movimento);
- poses seguradas com travessia de 1 a 2 frames entre elas.
Poses em frações da altura, no espaço do boneco: x direita, y frente, z cima. Ângulos em graus."""
import math, bisect
import numpy as np
import bpy
import cena as C
from cena import V, Matrix, Quaternion
from luta import osso, bola, chave, ver, suave

# ---------- poses ----------
CAMPOS = [('q', 3), ('pel', 3), ('tor', 3), ('cab', 2), ('me', 3), ('md', 3), ('fe', 3), ('fd', 3), ('pme', 3), ('pmd', 3), ('pfe', 3), ('pfd', 3), ('be', 3), ('bd', 3)]
BASE = dict(q=(0, 0, .45), pel=(0, 0, 0), tor=(0, 6, 0), cab=(0, 0), me=(-.16, .06, .50), md=(.16, .06, .50), fe=(-.10, .04, .03), fd=(.10, -.04, .03),
            pme=(-1, -.6, -.3), pmd=(1, -.6, -.3), pfe=(-.3, 1, .2), pfd=(.3, 1, .2), be=(-.2, 1, 0), bd=(.2, 1, 0))
def P(base=None, **k): return {**BASE, **(base or {}), **k}
def vetor(p): return [float(x) for c, n in CAMPOS for x in (tuple(p[c]) + (0,) * n)[:n]]
FATIA = {}; _i = 0
for _c, _n in CAMPOS: FATIA[_c] = slice(_i, _i + _n); _i += _n
NP = _i

def espelho(p):
    """Troca esquerda e direita. Os pés ficam onde estavam se a base for a mesma guarda."""
    tr = dict(me='md', md='me', fe='fd', fd='fe', pme='pmd', pmd='pme', pfe='pfd', pfd='pfe', be='bd', bd='be'); r = {}
    for k, v in p.items():
        if k in tr: r[tr[k]] = (-v[0], v[1], v[2])
        elif k in ('pel', 'tor'): r[k] = (-v[0], v[1], -v[2] if len(v) > 2 else 0)
        elif k == 'cab': r[k] = (-v[0], v[1])
        else: r[k] = (-v[0], v[1], v[2])
    return r

GUARDA = P(q=(0, 0, .43), pel=(-25, 8, 0), tor=(-20, 14, 0), cab=(0, 5), me=(-.08, .30, .72), md=(.09, .20, .70), fe=(-.11, .18, .03), fd=(.12, -.18, .03), pme=(-1, 0, -.8), pmd=(1, -.2, -.8))
PES = dict(fe=GUARDA['fe'], fd=GUARDA['fd'])
CARGA_D = P(GUARDA, q=(.02, -.05, .40), pel=(-45, 10, 0), tor=(-65, 16, 0), me=(-.04, .32, .74), md=(.26, -.20, .72), pmd=(1, -.6, .3))
DIRETO_D = P(GUARDA, q=(-.02, .10, .41), pel=(30, 10, 0), tor=(55, 18, 0), me=(-.24, -.04, .62), md=(-.01, .66, .80), pmd=(1, 0, -.3), fd=(.10, -.16, .05))
CRUZADO_D = P(GUARDA, q=(0, .06, .42), pel=(45, 6, 0), tor=(80, 10, -6), me=(-.16, .10, .70), md=(-.08, .50, .80), pmd=(1, .2, .3))
BAIXO_D = P(DIRETO_D, q=(0, .10, .34), tor=(55, 30, 0), md=(0, .62, .56))
CARGA_E, DIRETO_E, CRUZADO_E = ({**espelho(x), **PES} for x in (CARGA_D, DIRETO_D, CRUZADO_D))
CARGA_UP = P(GUARDA, q=(.02, 0, .32), pel=(-40, 20, 0), tor=(-55, 38, 10), cab=(0, -10), me=(-.10, .28, .62), md=(.22, -.10, .26), pmd=(1, -.8, 0))
GANCHO = P(GUARDA, q=(0, .08, .52), pel=(30, -6, 0), tor=(50, -14, -8), cab=(0, -25), me=(-.26, -.06, .56), md=(.0, .40, 1.00), pmd=(.6, 1, -.6), fd=(.08, -.12, .10))
GANCHO2 = P(GANCHO, q=(0, .08, .56), tor=(70, -20, -10), md=(.02, .20, 1.22))
CARGA_CH = P(GUARDA, q=(0, 0, .45), pel=(-40, 0, 0), tor=(-50, 10, 0), me=(-.12, .26, .76), md=(.18, .12, .72), fd=(.14, -.26, .16))
CHUTE = P(GUARDA, q=(-.02, .06, .47), pel=(70, -10, -25), tor=(35, -22, 20), cab=(0, 10), me=(-.20, .18, .74), md=(.30, -.26, .62), fe=(-.04, .02, .03), fd=(-.02, .56, .78), pfd=(.6, .4, .6), bd=(-.6, .6, .6))
JOELHO = P(GUARDA, q=(0, .14, .48), pel=(10, -18, 0), tor=(10, 12, 0), me=(-.08, .30, .58), md=(.08, .30, .58), fd=(.03, .14, .27), pfd=(0, 1, .7), bd=(0, -.2, -1))
ESQUIVA = P(GUARDA, q=(-.08, -.04, .26), pel=(-10, 25, 0), tor=(-20, 45, -14), cab=(0, -25), me=(-.12, .26, .50), md=(.12, .18, .48), fe=(-.16, .16, .03), fd=(.16, -.16, .03))
ENCOLHE = P(q=(0, 0, .50), pel=(0, 20, 0), tor=(-30, 30, 0), me=(-.18, .20, .60), md=(.20, .10, .60), fe=(-.06, .12, .30), fd=(.08, .08, .26), be=(0, .5, -1), bd=(0, .5, -1))
MARRETA1 = P(q=(0, 0, .50), pel=(0, -15, 0), tor=(0, -25, 0), cab=(0, 20), me=(-.07, -.06, 1.22), md=(.07, -.06, 1.22), pme=(-1, .4, 0), pmd=(1, .4, 0), fe=(-.08, -.18, .22), fd=(.08, -.22, .28), be=(0, -.3, -1), bd=(0, -.3, -1))
MARRETA2 = P(q=(0, 0, .50), pel=(0, 25, 0), tor=(0, 55, 0), cab=(0, 20), me=(-.04, .52, .44), md=(.04, .52, .44), fe=(-.08, -.26, .30), fd=(.08, -.20, .22), be=(0, -.5, -1), bd=(0, -.5, -1))
POUSO = P(q=(0, 0, .24), pel=(0, 30, 0), tor=(-10, 50, 0), cab=(0, -32), me=(-.12, .27, .04), md=(.34, -.22, .55), fe=(-.16, .10, .03), fd=(.16, -.24, .03))
CORRE = P(q=(0, 0, .42), pel=(0, 35, 0), tor=(-15, 60, 0), cab=(0, -45), me=(-.20, -.30, .62), md=(.20, -.34, .66), pme=(-1, .2, 0), pmd=(1, .2, 0), fe=(-.06, .16, .14), fd=(.08, -.42, .22), bd=(0, -.2, -1))
PALMA = P(GUARDA, q=(0, .05, .42), pel=(-5, 5, 0), tor=(45, 8, 0), md=(0, .62, .86), me=(-.24, -.02, .56))
VARRE = P(GUARDA, q=(0, 0, .38), pel=(-30, 10, 0), tor=(-70, 20, 10), md=(.52, -.02, .30), me=(-.14, .20, .70), cab=(-20, 10))
REI = P(q=(0, 0, .50), pel=(0, -8, 0), tor=(0, -14, 0), cab=(0, -14), me=(-.34, .04, .66), md=(.34, .04, .66), fe=(-.11, .02, .05), fd=(.12, -.06, .0), be=(-.1, .4, -1), bd=(.1, .4, -1))
ERGUE = P(REI, tor=(0, -16, 0), cab=(0, 4), me=(-.28, .14, 1.06), md=(.28, .14, 1.06), pme=(-1, -.2, -.6), pmd=(1, -.2, -.6))
ABRE = P(REI, tor=(0, -30, 0), cab=(0, -30), me=(-.40, -.05, .86), md=(.40, -.05, .86))
DE_PE = P(q=(0, 0, .47), tor=(-8, 4, 0), cab=(0, 12), me=(-.15, .02, .46), md=(.15, .04, .46), fe=(-.12, .06, .03), fd=(.12, -.05, .03))
# quem apanha
CAIDO = P(q=(0, 0, .22), pel=(0, 62, 0), tor=(0, 50, 0), cab=(6, -14), me=(-.16, .36, .04), md=(.19, .33, .04), fe=(-.12, -.22, .03), fd=(.12, -.22, .03), pfe=(-.2, 1, -1), pfd=(.2, 1, -1), be=(0, -1, 0), bd=(0, -1, 0))
CAIDO2 = P(CAIDO, q=(.03, -.03, .18), tor=(18, 74, 14), cab=(26, 24))
REERGUE = P(CAIDO, q=(0, 0, .25), tor=(0, 34, 0), cab=(0, -6))
CABECA = P(q=(0, -.08, .44), pel=(0, -10, 0), tor=(25, -34, 8), cab=(34, -50), me=(-.30, .22, .72), md=(.30, .26, .66), fe=(-.12, .20, .03), fd=(.12, -.16, .03))
BARRIGA = P(q=(0, -.18, .50), pel=(0, 30, 0), tor=(0, 72, 0), cab=(0, 30), me=(-.14, .36, .56), md=(.14, .38, .52), fe=(-.10, .20, .06), fd=(.10, .14, .04))
ARCO = P(q=(0, 0, .50), pel=(0, -30, 0), tor=(0, -50, 0), cab=(0, -55), me=(-.30, -.10, 1.00), md=(.32, .02, .90), fe=(-.10, -.10, .10), fd=(.12, .14, .16), be=(0, .3, -1), bd=(0, .3, -1))
MOLE = P(q=(0, 0, .50), pel=(0, -10, 0), tor=(0, -18, 0), cab=(10, 34), me=(-.28, -.06, .56), md=(.30, .04, .60), fe=(-.10, -.05, .06), fd=(.10, .08, .10), be=(0, .2, -1), bd=(0, .2, -1))
PROTEGE = P(GUARDA, q=(0, -.06, .38), tor=(0, 10, 0), me=(-.03, .22, .90), md=(.08, .22, .80), fe=(-.12, .18, .03), fd=(.14, -.26, .03))
RI = P(q=(0, 0, .46), tor=(0, -12, 0), cab=(6, -14), me=(-.10, .12, .56), md=(.10, .12, .54), fe=(-.13, .02, .03), fd=(.13, -.02, .03))
APONTA = P(q=(0, 0, .46), tor=(20, 12, 0), cab=(0, 24), me=(-.18, .0, .50), md=(.04, .44, .62), fe=(-.13, -.04, .03), fd=(.14, .08, .03))
CHUTA_CHAO = P(GUARDA, q=(0, .08, .46), pel=(40, -8, 0), tor=(-10, 4, 0), cab=(0, 26), fe=(-.06, .0, .03), fd=(0, .48, .24), me=(-.24, .16, .66), md=(.26, -.14, .62))

# ---------- interpolação ----------
class Curva:
    """Hermite com tangentes limitadas (não passa do ponto), em vetores."""
    def __init__(s, ts, vs):
        s.t = list(ts); s.v = np.array(vs, float); h = np.diff(s.t); h[h < 1e-6] = 1e-6; s.h = h
        d = np.diff(s.v, axis=0) / h[:, None]; m = np.zeros_like(s.v)
        if len(d) > 1:
            a, b = d[:-1], d[1:]; ab = a * b; m[1:-1] = np.where(ab > 0, 2 * ab / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0)
        s.m = m
    def onde(s, t):
        i = max(0, min(len(s.t) - 2, bisect.bisect_right(s.t, t) - 1)); return i, min(1., max(0., (t - s.t[i]) / s.h[i]))
    def __call__(s, t):
        i, u = s.onde(t); u2, u3 = u * u, u * u * u; h = s.h[i]
        return (2 * u3 - 3 * u2 + 1) * s.v[i] + (u3 - 2 * u2 + u) * h * s.m[i] + (3 * u2 - 2 * u3) * s.v[i + 1] + (u3 - u2) * h * s.m[i + 1]

rx = lambda a: Matrix.Rotation(a, 3, 'X')
ry = lambda a: Matrix.Rotation(a, 3, 'Y')
rz = lambda a: Matrix.Rotation(a, 3, 'Z')
G = math.radians

class Ator:
    """chaves: (frame, pose, (x, y, z), giro em graus, tombo em graus, rolagem em graus, humor)"""
    def __init__(s, alt, chaves, tau, m=None, mo=None, humores=(), esp=1., cab=1.):
        s.alt, s.r, s.rc = alt, .034 * alt * esp, .125 * alt * cab; s.chaves = chaves; linhas = []; ant = {}
        for f, pose, pos, giro, tb, rol, hum in chaves:
            pose = P(pose); chao = pos[2] < .03 and abs(tb) < 12 and abs(rol) < 12; w = []
            for k in ('fe', 'fd'):
                p = V(pos) + rz(G(giro)) @ (V(pose[k]) * alt)
                if chao and pose[k][2] < .07:
                    p.z = pose[k][2] * alt
                    if k in ant and (ant[k] - p).length < .17 * alt: p = ant[k].copy()      # pé continua plantado
                    ant[k] = p.copy()
                else: ant.pop(k, None)
                w += list(p) + [1. if k in ant else 0.]
            linhas.append([*pos, giro, tb, rol, *vetor(pose), *w])
        s.c = Curva([tau(f) for f, *_ in chaves], linhas); s.hum = [(tau(c[0]), c[6]) for c in chaves]
        if m:
            s.ossos = [osso(m) for _ in range(17)]; s.juntas = [bola(m) for _ in range(19)]; s.cabeca = bola(m)
            s.olhos = {h: [C.olho(V((0, 0, 0)), s.rc, Matrix.Identity(3), k, h, mo) for k in (-1, 1)] for h in humores}

    def esqueleto(s, t):
        alt = s.alt; v = s.c(t); f = lambda c, w=v: w[6:6 + NP][FATIA[c]]
        v1, v2, v3 = s.c(t + .9), s.c(t + .45), s.c(t - .5)        # bacia na frente, peito depois, cabeça por último
        pos = V(v[:3]); R0 = rz(G(v[3])) @ rx(-G(v[4])) @ ry(G(v[5])); ql = V(f('q')); q = pos + rz(G(v[3])) @ (ql * alt)
        giro = lambda a: rz(G(a[0])) @ rx(-G(a[1])) @ ry(G(a[2]))
        Rp = R0 @ giro(f('pel', v1)); Rt = R0 @ giro(f('tor', v2)); up, ut = Rp @ V((0, 0, 1)), Rt @ V((0, 0, 1)); um = (up + ut).normalized()
        e1 = q + up * .10 * alt; e2 = e1 + um * .12 * alt; pe = e2 + ut * .12 * alt; cl = pe - ut * .025 * alt; X, Y = Rt @ V((1, 0, 0)), Rp @ V((1, 0, 0))
        M = lambda p: q + R0 @ ((V(p) - ql) * alt); D = lambda p: R0 @ V(p); J = dict(q=q, e1=e1, e2=e2, pe=pe); i, u = s.c.onde(t); w = v[6 + NP:]
        for n, (k, sg) in enumerate((('e', -1), ('d', 1))):
            o = cl + X * sg * .060 * alt; c, m = C.ik(o, M(f('m' + k)), .185 * alt, .19 * alt, D(f('pm' + k)))
            h = q + Y * sg * .040 * alt; livre = M(f('f' + k)); a, b = s.c.v[i][6 + NP + 4 * n:][:3], s.c.v[i + 1][6 + NP + 4 * n:][:3]; preso = V(w[4 * n:4 * n + 3]); passo = float(np.linalg.norm((b - a)[:2]))
            if passo > .06: preso.z += 4 * u * (1 - u) * min(.16, .35 * passo)
            g = float(w[4 * n + 3]); j, p = C.ik(h, livre.lerp(preso, g), .235 * alt, .235 * alt, D(f('pf' + k)))
            b = D(f('b' + k)); b = V((b.x, b.y, b.z * (1 - g))).normalized(); J.update({'o' + k: o, 'c' + k: c, 'm' + k: m, 'h' + k: h, 'j' + k: j, 'f' + k: p, 'b' + k: p + b * .06 * alt})
        Rh = R0 @ rz(G(f('cab', v3)[0])) @ rx(-G(f('cab', v3)[1])); J['cab'] = pe + (ut * .5 + (Rh @ V((0, 0, 1)))).normalized() * s.rc * 1.06; J['Rh'] = Rh; J['cl'] = cl
        return J

    def por(s, f, t, treme=None):
        J = s.esqueleto(t)
        if treme: J = {k: (v + treme if k != 'Rh' else v) for k, v in J.items()}
        s.J = J; r = s.r; seg = [('q', 'e1', 1.15), ('e1', 'e2', 1.15), ('e2', 'pe', 1.1)]; jun = [('q', 1.15), ('e1', 1.15), ('e2', 1.15), ('pe', 1.1), ('cl', 1)]
        for k in 'ed':
            seg += [('cl', 'o' + k, 1), ('o' + k, 'c' + k, 1), ('c' + k, 'm' + k, 1), ('q', 'h' + k, 1), ('h' + k, 'j' + k, 1), ('j' + k, 'f' + k, 1), ('f' + k, 'b' + k, 1)]
            jun += [('o' + k, 1), ('c' + k, 1), ('m' + k, 1.4), ('h' + k, 1), ('j' + k, 1), ('f' + k, 1), ('b' + k, 1)]
        for o, (a, b, e) in zip(s.ossos, seg):
            d = J[b] - J[a]; chave(o, f, (J[a] + J[b]) / 2, d.to_track_quat('Z', 'Y'), (r * e, r * e, max(1e-4, d.length)))
        for o, (a, e) in zip(s.juntas, jun): chave(o, f, J[a], None, (r * e,) * 3)
        rot = J['Rh'].to_quaternion(); chave(s.cabeca, f, J['cab'], rot, (s.rc,) * 3); h = [x for a, x in s.hum if a <= t + 1e-6]; h = h[-1] if h else s.hum[0][1]
        for n, L in s.olhos.items():
            for o in L: chave(o, f, J['cab'], rot); ver(o, f, n == h)
        return J
