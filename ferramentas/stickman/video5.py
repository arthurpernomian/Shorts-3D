"""Vídeo 3: o vídeo 2 inteiro com os manequins (plano a plano em producoes/stickman_raiva/PLANO_VIDEO3.md).
Mesmos frames, cortes e golpes do vídeo 2: o acabamento é o final4.py (barras, falas, estouros, negativo e som).
A abertura (66 a 161) é a aprovada, de abertura5.py. Constância (branca) à esquerda, Motivação (vermelha) à direita.
Uso: blender -b --factory-startup -P ferramentas/stickman/video5.py -- [--inicio 0 --fim 1148] [--frames 10,40] [--escala 100] [--amostras 32] [--saida PASTA]
Depois: PYTHON_DO_BLENDER ferramentas/stickman/final4.py PASTA _trab/stickman/letras4_133.3333 entrega/stickman/14_video3_manequins"""
import sys, os, math, random, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C, esqueleto as E, abertura5 as A5
from cena import V, Matrix, Quaternion
from tinta import Tinta, quebrado, grossura
from aura import aura, olhos
from manequim import material
from luta2 import escola_em_volta
P, OSS, RAIZ, L = E.P, E.OSSOS, E.RAIZ, math.radians
J4 = json.load(open(os.path.join(RAIZ, '_trab/stickman/video4.json'), encoding='latin-1')); FIM = J4['fim']
PLANOS = {p[0]: (p[1], p[2]) for p in J4['planos']}
def plano(f): return [p for p in J4['planos'] if p[1] <= f][-1][0]
FORA = ('fixa', 60, 60)
def seg(clip, mapa, anc=('segue',), **k): return dict(clip=clip, mapa=mapa, ancora=anc, **k)

# ---------- golpes: os 5 da abertura e os da Constância (frames do vídeo 2) ----------
G5 = [dict(G, quem='M') for G in A5.GOLPES]
def g(k, f, membro, alvo='Queixo', quem='C'): return dict(k=k, g=f, membro=membro, alvo=alvo, quem=quem)
GOLPES = G5 + [g(385, 2, 'LeftHand', 'Spine2'), g(392, 2, 'RightHand'), g(399, 2, 'RightHand', 'Head'),
               g(409, 2, 'LeftHand', 'Spine2'), g(423, 2, 'RightHand'), g(430, 1, 'RightHand', 'Head'), g(437, 3, 'RightFoot', 'Head'),
               g(446, 2, 'RightHand'), g(453, 2, 'LeftHand'), g(460, 2, 'RightHand', 'Head'),
               g(667, 2, 'LeftHand', 'Spine2'), g(675, 2, 'RightHand'), g(689, 3, 'LeftHand'), g(738, 3, 'LeftHand', 'Head'), g(905, 3, 'RightHand', 'Spine2')]
GI = {G['k']: i for i, G in enumerate(GOLPES)}; TRAVA = {1: 1, 2: 2, 3: 3}
def ga(k): return ('golpe', GI[k])

# ---------- Constância ----------
CON = [seg('01_guarda', [(0, 0), (43, 43)], ('fixa', -.55, 0)), seg('19_respira', [(44, 0), (54, 10)], ('fixa', -.55, 0)), seg('01_guarda', [(55, 0), (59, 4)], FORA)] + A5.CON + [
    seg('13_levanta', [(162, 0), (198, 22)]), seg('14_de_joelhos', [(199, 0), (227, 28)], ('segue',)), seg('14_de_joelhos', [(228, 30), (257, 59)]),
    seg('13_levanta', [(258, 46), (276, 81)]), seg('19_respira', [(274, 0), (286, 12)]), seg('19_respira', [(287, 20), (308, 41)]),
    seg('20_poder', [(309, 0), (338, 45)], ('fixa', -.4, 0)), seg('20_poder', [(339, 45), (360, 70)], ('fixa', -.4, 0)), seg('20_poder', [(361, 80), (371, 92)], ('fixa', -.4, 0)), seg('29_braco_raiva', [(372, 18), (382, 30)], ('fixa', -.4, 0)),
    # depois da virada: a Constância bate
    seg('02_jab', [(383, 11), (385, 15), (387, 15), (391, 19)], ga(385)), seg('03_direto', [(388, 29), (392, 34), (394, 34), (397, 37)], ga(392)), seg('04_gancho_lado', [(395, 29), (399, 34), (401, 34), (404, 37)], ga(399)),
    seg('02_jab', [(405, 9), (409, 15), (411, 15), (416, 21)], ga(409)), seg('03_direto', [(414, 24), (423, 34), (425, 34), (428, 37)], ga(423)), seg('04_gancho_lado', [(426, 29), (430, 34), (431, 34), (433, 36)], ga(430)),
    seg('06_chute', [(432, 15), (437, 22), (440, 22), (441, 24)], ga(437)),
    seg('03_direto', [(442, 29), (446, 34), (448, 34), (450, 36)], ga(446)), seg('05_gancho_baixo', [(449, 9), (453, 15), (455, 15), (457, 17)], ga(453)), seg('04_gancho_lado', [(456, 29), (460, 34), (462, 34), (463, 35)], ga(460)),
    seg('07_voadora', [(464, 12), (485, 38)], ('fixa', -2.3, 0)),
    seg('03_direto', [(486, 31), (489, 34), (522, 34)], ('fixa', -.78, 0)), seg('30_tropeca', [(530, 14), (551, 44)], ('fixa', -.78, 0)),
    seg('01_guarda', [(552, 0), (625, 73)], FORA),
    seg('17_corre', [(626, 0), (641, 15)], ('fixa', -4.2, 0)), seg('17_corre', [(642, 0), (654, 12)]),
    seg('16_esquiva', [(655, 30), (662, 40)], ('fixa', -1.0, 0)), seg('05_gancho_baixo', [(661, 8), (667, 15), (669, 15), (672, 18)], ga(667)), seg('03_direto', [(671, 29), (675, 34), (677, 34), (680, 37)], ga(675)),
    seg('05_gancho_baixo', [(681, 4), (689, 15), (692, 15), (698, 21)], ga(689)),
    seg('01_guarda', [(699, 0), (721, 22)], FORA),
    seg('07_voadora', [(722, 22), (738, 40), (741, 40), (750, 50)], ga(738), z=8.6),
    seg('01_guarda', [(751, 0), (772, 21)], FORA), seg('19_respira', [(773, 0), (802, 29)], ('fixa', -.8, 0)),
    seg('20_poder', [(803, 100), (831, 128)], ('fixa', -.4, 0)), seg('29_braco_raiva', [(832, 20), (846, 34)], ('fixa', -.4, 0)), seg('20_poder', [(847, 120), (875, 148)], ('fixa', -.4, 0)),
    seg('17_corre', [(876, 0), (892, 16)], ('fixa', -4.4, 0)), seg('03_direto', [(892, 26), (905, 34)], ga(905)),
    seg('01_guarda', [(913, 0), (964, 51)], ('fixa', -.7, 0)), seg('19_respira', [(965, 0), (1008, 43)], ('fixa', -.7, 0)),
    seg('22_aperto', [(1009, 0), (1052, 43)], ('fixa', -.62, 0)), seg('01_guarda', [(1053, 0), (1081, 28)], FORA), seg('22_aperto', [(1082, 40), (1148, 106)], ('fixa', -.45, 0))]
# ---------- Motivação ----------
MOT = [seg('18_provoca', [(0, 0), (43, 43)], ('fixa', .55, 0)), seg('01_guarda', [(44, 0), (54, 10)], FORA), seg('29_braco_raiva', [(55, 20), (59, 24)], ('fixa', .55, 0))] + A5.MOT + [
    seg('01_guarda', [(162, 0), (198, 36)], FORA), seg('16_esquiva', [(199, 30), (227, 64)], ('fixa', 1.9, 0)), seg('01_guarda', [(228, 0), (308, 80)], FORA),
    seg('01_guarda', [(309, 0), (338, 29)], FORA), seg('01_guarda', [(339, 0), (360, 21)], ('fixa', 3.2, 0)), seg('01_guarda', [(361, 0), (382, 21)], FORA),
    seg('01_guarda', [(383, 30), (384, 31)], ('fixa', .5, 0)), seg('09_leva_barriga', [(386, 0), (387, 2), (391, 8)], ('segue',)), seg('08_leva_rosto', [(393, 0), (394, 3), (398, 9)]), seg('11_cambaleia', [(400, 0), (401, 4), (404, 9)], raiz=(.25, 1)),
    seg('15_defende', [(405, 20), (410, 25)], ('fixa', .5, 0)), seg('09_leva_barriga', [(411, 0), (412, 2), (420, 14)]), seg('08_leva_rosto', [(424, 0), (426, 3), (429, 8)]), seg('25_leva_cabeca_direita', [(431, 0), (432, 3), (436, 7)]),
    seg('12_voa_para_tras', [(438, 0), (440, 3), (441, 5)]),
    seg('15_defende', [(442, 20), (446, 24)], ('fixa', .5, 0)), seg('08_leva_rosto', [(447, 0), (448, 3), (452, 8)]), seg('10_leva_gancho', [(454, 0), (455, 4), (459, 9)]), seg('11_cambaleia', [(461, 0), (462, 4), (463, 6)], raiz=(.25, 1)),
    seg('01_guarda', [(464, 0), (485, 21)], ('fixa', .8, 0)),
    seg('03_direto', [(486, 31), (489, 34), (522, 34)], ('fixa', .78, 0)), seg('30_tropeca', [(530, 14), (551, 44)], ('fixa', .78, 0)),
    seg('20_poder', [(552, 10), (581, 80)], ('fixa', .3, 0)), seg('01_guarda', [(582, 0), (654, 72)], FORA),
    seg('01_guarda', [(655, 0), (668, 13)], ('fixa', .5, 0)), seg('09_leva_barriga', [(668, 0), (669, 3), (676, 12)]), seg('08_leva_rosto', [(676, 0), (677, 3), (690, 18)]), seg('10_leva_gancho', [(690, 0), (692, 4), (698, 10)]),
    seg('12_voa_para_tras', [(699, 4), (721, 14)], ('fixa', .3, 0), z=lambda f: .4 * (f - 699) ** 1.35),
    seg('12_voa_para_tras', [(722, 10), (738, 13), (741, 13), (750, 15)], ('fixa', .3, 0), z=8.6),
    seg('12_voa_para_tras', [(751, 14), (757, 26), (772, 40)], ('fixa', .3, 0), z=lambda f: max(0, 6.8 * (1 - (f - 751) / 6)) ** 1.0),
    seg('13_levanta', [(773, 0), (802, 70)], ('fixa', .6, 0)), seg('01_guarda', [(803, 0), (875, 72)], FORA),
    seg('01_guarda', [(876, 0), (905, 29)], ('fixa', .5, 0)), seg('12_voa_para_tras', [(913, 26), (964, 60)], ('fixa', 1.2, 0)),
    seg('21_sentado', [(965, 0), (1081, 116)], ('fixa', .9, 0)), seg('22_aperto', [(1082, 40), (1148, 106)], ('fixa', .45, 0))]
GIRO = dict(C=90., M=-90.)

class Ator(A5.Ator):
    def _seg(s, sg, g):
        Q, loc = super()._seg(sg, g); z = sg.get('z', 0); loc = loc.copy(); loc.z += z(g) if callable(z) else z; return Q, loc

def dano(at, quem, Q, loc, f):
    """Quem apanha é empurrado no tronco e na cabeça na direção do golpe (para longe de quem bate) e volta, como mola."""
    imp = 0.; lado = -1 if quem == 'C' else 1
    for G in GOLPES:
        if G['quem'] == quem: continue
        d = f - (G['k'] + TRAVA[G['g']])
        if -1 < d < 14: imp += {1: 9, 2: 14, 3: 20}[G['g']] * math.exp(-max(0, d) / 3.2) * math.cos(max(0, d) * .55) * min(1, d + 1) * (-1 if G['alvo'].startswith('Spine') else 1)
    if abs(imp) < .1: return Q
    eixo = V((0, 0, 1)).cross(V((lado * math.copysign(1, imp), 0, 0))).normalized(); ang = L(abs(imp))
    for x, fr in (('Spine', .25), ('Spine2', .35), ('Neck', .4)):
        M = at.fk(Q, loc); i = OSS.index(x); Rb = M[x].to_quaternion(); Rp = M[E.PAI[x]].to_quaternion()
        Q[i] = (at.rest[x].to_quaternion().inverted() @ at.rest[E.PAI[x]].to_quaternion() @ Rp.inverted() @ Quaternion(eixo, ang * fr) @ Rb).normalized()
    return Q

# ---------- câmeras ----------
def fora(J): return J['Hips'].translation.length > 30
def meio_de(JM, JC):
    a = [J['Hips'].translation for J in (JM, JC) if not fora(J)]; return sum(a, V((0, 0, 0))) / max(1, len(a))
def cab(At, J): return At.ponto(J, 'Head')
def camera(f, X, JM, JC):
    n = plano(f); a, b = PLANOS[n]; u = (f - a) / max(1, b - a - 1); m = meio_de(JM, JC); M_, C_ = X['M'], X['C']
    perfil = lambda d, z, az, mm, rol=0, dx=0, dy=0: (m + V((dx, -d + dy, z - m.z)), V((m.x + dx * .3, m.y, az)), mm, rol, None)
    close = lambda At, J, de, mm, rol=0, dz=0: (cab(At, J) + V(de), cab(At, J) + V((0, 0, dz)), mm, rol, .5)
    if 66 <= f <= 161: return A5.camera(f, JM, JC, M_, C_)
    if n == 'cara': return perfil(3.3 - .7 * u, .9, 1.15, 30, 3 - 5 * u)
    if n == 'rosto_c': return close(C_, JC, (.55, -.42, .02), 46 + 6 * u, -5)
    if n == 'rosto_m': return close(M_, JM, (-.55, -.42, .02), 46 + 6 * u, 5)
    if n == 'ferido': return (JC['Hips'].translation + V((.9, -1.5, .35)), JC['Hips'].translation + V((0, 0, .25)), 32 + 6 * u, -6, None)
    if n == 'ameaca': c = JC['Hips'].translation; return (c + V((-1.5, -1.6, .75)), JM['Hips'].translation.lerp(c, .45) + V((0, 0, .6)), 26, 6, None)
    if n in ('fecha', 'acende', 'olhos', 'olho2', 'neg2'): return close(C_, JC, (.62 - .12 * u, -.38, .0), 44 + 8 * u, 4)
    if n == 'sopra': return close(C_, JC, (1.3, -.9, -.25), 30, -4, -.35)
    if n == 'raio': c = JC['Hips'].translation; return (c + V((1.7 - .3 * u, -1.9, .30)), c + V((0, 0, .95)), 24, 7 - 9 * u, None)
    if n == 'chao': c = JC['Hips'].translation; return (c + V((-.5, -1.1, .12)), c + V((1.2, 1.0, 1.0)), 18, -12, None)
    if n == 'punho' or n == 'mao': h = C_.ponto(JC, 'RightHand'); return (h + V((.32, -.30, .05)), h, 50, 8, .45)
    if n in ('risco', 'troca', 'corpo'): return perfil(3.0 - .3 * u, .6, 1.0, 27, (-1) ** (n == 'troca') * 4)
    if n == 'cima': return (m + V((.4, -1.6, 3.6)), m + V((0, 0, .7)), 26, 10, None)
    if n == 'gigante': c = JM['Hips'].translation; return (c + V((.9, -2.0, .2)), JC['Hips'].translation.lerp(c, .3) + V((0, 0, .9)), 20, -8, None)
    if n in ('choque', 'choque2'): return (m + V((.0, -2.7 + .5 * u, .85)), m + V((0, 0, 1.15)), 24 + 8 * u, 0, None)
    if n == 'separa': return perfil(3.6, .7, 1.0, 24)
    if n == 'furia': c = JM['Hips'].translation; return (c + V((-1.4, -1.9, .25)), c + V((0, 0, 1.0)), 22 + 4 * u, -6, None)
    if n == 'riscos2': return (V((-1.2 + 2.4 * u, -5.5, .5)), V((0, 4, 4.2 + .4 * u)), 24, 0, None)
    if n == 'corrida': c = JC['Hips'].translation; return (c + V((.6, -2.2, .3)), c + V((.4, 0, .8)), 22, -4, None)
    if n == 'sobe': c = JM['Hips'].translation; return (c + V((-1.3, -2.6, -1.4)), c + V((0, 0, .2)), 24, 8, None)
    if n == 'marreta': c = JM['Hips'].translation; return (c + V((.2, -3.0, -.6)), c + V((-.3, 0, .5)), 24, -5, None)
    if n == 'queda': c = JM['Hips'].translation; return (V((c.x - .4, c.y - 3.4, .6)), V((c.x, c.y, .5)), 24, 4, None)
    if n == 'levanta': return perfil(3.4, .55, .8, 26)
    if n == 'frente': c = JC['Hips'].translation; return (c + V((1.9, -.6, .35 + .2 * u)), c + V((0, 0, 1.0)), 26, 0, None)
    if n == 'cometa': c = JC['Hips'].translation; return (c + V((.8, -2.0, .35)), c + V((.6, 0, .8)), 20, -6, None)
    if n == 'pouso': return perfil(3.6 - .5 * u, .7, .7, 26)
    if n == 'vencido': c = JM['Hips'].translation; return (c + V((-1.2, -1.3, .45)), c + V((0, 0, .55)), 28, 4, None)
    if n == 'estende': return perfil(2.4, .8, .9, 30)
    if n == 'olhar': return close(M_, JM, (-.6, -.45, -.1), 40, 4)
    return perfil(2.9 - .4 * u, .9, 1.15, 30, 0, 0)      # fim

# ---------- poder por plano ----------
def poder(f):
    """Força da aura e dos olhos de cada um no frame f."""
    s = lambda a, b: min(1, max(0, (f - a) / (b - a)))
    ac = .45 if f < 66 else 0 if f < 309 else .4 + .6 * s(309, 330) if f < 1009 else .35 * (1 - s(1009, 1040))
    am = .55 if f < 66 else .6 if f < 162 else .5 if f < 383 else 1.0 if 552 <= f < 582 else .35 if f < 655 else .15 if f < 913 else 0
    oc = .8 if f < 66 else 0 if f < 290 else 4.5 * s(290, 302) if f < 1009 else 1.5
    om = 9 if f < 655 else 5 if f < 913 else .5
    return ac, am, oc, om

VERM = A5.VERM; BRANCO = ((.45, .66, 1), (.10, .20, .50), (.66, .84, 1), (1.8, 1.8, 1.8))

def montar(saida, amostras, escala):
    X = A5.montar(saida, amostras, escala)      # cena, manequins, luz, câmera, tintas (com a abertura)
    for nome, segs in (('M', MOT), ('C', CON)):
        old = X[nome]; X[nome] = Ator(nome, old.rig, segs, GIRO[nome])
    A5.GOLPES[:] = GOLPES      # as âncoras 'golpe' leem esta lista
    X['eb'].node_tree.nodes['Emission'].inputs[0].default_value = (.12, .45, 1, 1)      # olho da Constância: azul-gelo forte, para não estourar em branco na cabeça branca
    for _ in range(2): X['C'].ancoras(X['M']); X['M'].ancoras(X['C'])      # as âncoras dependem uma da outra só para trás no tempo: duas passadas bastam
    return X

def quadro(f, X):
    M, Cc, cam, T, Aa, lz, s = X['M'], X['C'], X['cam'], X['T'], X['A'], X['luzes'], X['s']
    QM, lM = M.pose(f); QC, lC = Cc.pose(f); QC = dano(Cc, 'C', QC, lC, f); QM = dano(M, 'M', QM, lM, f)
    E.pousar(M.rig, QM, lM); E.pousar(Cc.rig, QC, lC); JM, JC = M.fk(QM, lM), Cc.fk(QC, lC)
    cp, al, mm, ro, foco = camera(f, X, JM, JC); rng = random.Random(f * 13 + 1); sac = lambda k: V([rng.uniform(-1, 1) * k for _ in range(3)]); n = plano(f)
    tm = sum({1: .03, 2: .055, 3: .10}[G['g']] * math.exp(-max(0, f - G['k'] - TRAVA[G['g']] + 1) / 3.5) for G in GOLPES if 0 <= f - G['k'] < 20)
    tm += {'choque': .02, 'choque2': .035, 'raio': .012, 'furia': .018, 'queda': .0}.get(n, 0) + (.12 * math.exp(-(f - 757) / 4) if 757 <= f < 775 else 0)
    zm = sum({1: .07, 2: .12, 3: .22}[G['g']] * max(0, 1 - (f - G['k']) / 4) for G in GOLPES if 0 <= f - G['k'] < 4)
    cp = cp + sac(tm * .5); cp.z = max(.06, cp.z); q = (al + sac(tm) - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), L(ro + rng.uniform(-18, 18) * tm)); mm *= 1 + zm
    cam.location = cp; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; cam.data.lens = mm; cd = cam.data; cd.dof.use_dof = foco is not None
    if foco: cd.dof.focus_distance = max(.1, (al - cp).length); cd.dof.aperture_fstop = 2.0
    R = q.to_matrix(); dir_, cima, tras = R @ V((1, 0, 0)), R @ V((0, 1, 0)), R @ V((0, 0, 1)); pl = lambda a: dir_ * math.cos(a) + cima * math.sin(a)
    ac, am, oc, om = poder(f)
    # luz
    meio = meio_de(JM, JC); meio.z = max(1.0, meio.z + .3); ol = (cp - meio); ol.z = 0; ol = ol.normalized() if ol.length > 1e-4 else V((0, -1, 0)); lado = V((0, 0, 1)).cross(ol)
    def poe(o, pos, alvo): o.location = pos; o.rotation_euler = (V(alvo) - V(pos)).to_track_quat('-Z', 'Y').to_euler()
    poe(lz['chave'], meio + ol * 2.6 + lado * .9 + V((0, 0, 1.9)), meio); pm, pc = JM['Hips'].translation, JC['Hips'].translation
    if fora(JM): pm = pc + V((1, 0, 0))
    if fora(JC): pc = pm - V((1, 0, 0))
    poe(lz['verm'], pm + (pm - pc).normalized() * 1.6 - ol * .9 + V((0, 0, 1.1)), pm + V((0, 0, .3))); poe(lz['frio'], pc + (pc - pm).normalized() * 1.6 - ol * .9 + V((0, 0, 1.2)), pc + V((0, 0, .3)))
    lz['verm'].data.energy = 420 * (.5 + am); lz['frio'].data.energy = 380 * (.6 + .8 * ac)
    escuro = n in ('raio', 'furia', 'acende', 'olhos', 'olho2', 'neg2', 'frente'); s.world.node_tree.nodes['Background'].inputs[1].default_value = .25 if escuro else .55; lz['chave'].data.energy = 70 if escuro else 140
    lz['aura'].location = (pc if ac > am else pm) + V((0, 0, .9)); lz['aura'].data.color = (.6, .75, 1) if ac > am else (1, .15, .05); lz['aura'].data.energy = 35 * max(ac, am) + 8 * math.sin(f * 1.7)
    T.limpa(cp); Aa.limpa(cp); lz['clarao'].data.energy = 0
    for G in GOLPES:
        k, gf = G['k'], G['g']; d_ = f - k
        if not -2 <= d_ < 30: continue
        At, Ov, Jo = (M, Cc, JC) if G['quem'] == 'M' else (Cc, M, JM); pal = VERM if G['quem'] == 'M' else BRANCO
        pk = At.ponto(At.fk(*At.pose(k)), G['membro']); e = {1: .6, 2: .85, 3: 1.25}[gf]; x = pk + tras * .12
        if plano(k) != plano(f) and d_ > 0 and f > k + 3: continue
        if 0 <= d_ < 3: lz['clarao'].location = pk - ol * .15; lz['clarao'].data.energy = 350 * e * (1 - d_ / 3); lz['clarao'].data.color = (1, .85, .7) if G['quem'] == 'M' else (.8, .9, 1)
        if 0 <= d_ < 3: T.disco(x, (.42 - .1 * d_) * e, pal[2], .7); T.disco(x, (.14 - .035 * d_) * e, pal[3], 1, False)
        if 0 <= d_ < 4 and gf > 1:
            r2 = random.Random(k * 7 + d_)
            for j in range(9): a = j * .698 + r2.uniform(-.25, .25); l_ = r2.uniform(.3, .8) * e * (1 + .25 * d_); T.fita([x + pl(a) * .06, x + pl(a) * l_ * .5, x + pl(a) * l_], [.004, .032 * e * (1 - d_ / 4.5), .0005], pal[3], 1, False, .02)
        if 0 <= d_ < 9:
            sp = random.Random(k)
            for j in range(int(12 + 8 * gf)):
                a, v = sp.uniform(0, 6.28), sp.uniform(.08, .26) * e; pos = lambda t_: x + pl(a) * v * (1 - math.exp(-t_ * .5)) * 3.2 - V((0, 0, .008 * t_ * t_)); T.fita([pos(d_), pos(d_ + .5), pos(d_ + 1.1)], [.002, .011 * (1 - d_ / 9), .001], pal[3] if j % 2 else pal[2])
        if 0 <= d_ < 8:
            rr_ = (.15 + .9 * (1 - math.exp(-(d_ + .5) * .45))) * e; pt = [x + pl(j / 40 * 6.2832) * rr_ for j in range(41)]; w = .045 * e * (1 - d_ / 8); T.fita(pt, w * 2.2, pal[0], .45 * (1 - d_ / 8), True); T.fita(pt, w * .45, pal[3], .8 * (1 - d_ / 8))
        if -2 <= d_ <= 3:
            pts = [At.ponto(At.fk(*At.pose(min(f, k) - j * .22)), G['membro']) for j in range(12)]; pts = [p for j, p in enumerate(pts) if j == 0 or (p - pts[j - 1]).length > 1e-4]
            if len(pts) > 2: al_ = max(0, 1 - max(0, d_) / 4); w = [.09 * (1 - j / len(pts)) ** .8 for j in range(len(pts))]; T.fita(pts, [y * 2.2 for y in w], pal[0], .40 * al_, True, -.02); T.fita(pts, w, pal[2], .75 * al_, False, -.01); T.fita(pts, [y * .45 for y in w], pal[3], .95 * al_)
        if gf > 1 and 0 < d_ < 30 and Jo['Hips'].translation.z < 2:
            for pe in ('LeftToeBase', 'RightToeBase'):
                base = Jo[pe].translation
                for j in range(7):
                    sp = random.Random(j + k * 3 + len(pe)); dd = d_ - sp.uniform(0, 3)
                    if 0 < dd < 30: a = sp.uniform(0, 6.28); r_ = .5 * gf / 3 * (1 - math.exp(-dd * .14)) * sp.uniform(.5, 1.3); Aa.disco(V((base.x, base.y, 0)) + V((math.cos(a) * r_, math.sin(a) * r_ * .6, .012 * dd * sp.uniform(.4, 1.2))), (.09 + .013 * dd), (.30, .27, .32), .32 * (1 - dd / 30))
    # quedas no chão: Constância (152) e Motivação (757)
    for At, J, k0 in ((Cc, JC, 152), (M, JM, 757)):
        if k0 <= f < k0 + 40 and not fora(J):
            for pe in ('Hips', 'Spine2'):
                b0 = J[pe].translation
                if b0.z < .5:
                    for j in range(12):
                        sp = random.Random(j * 5 + len(pe) + k0); dd = f - k0 - sp.uniform(0, 4)
                        if 0 < dd: a = sp.uniform(0, 6.28); r_ = (1.1 if k0 == 757 else .8) * (1 - math.exp(-dd * .12)) * sp.uniform(.4, 1.3); Aa.disco(V((b0.x, b0.y, 0)) + V((math.cos(a) * r_, math.sin(a) * r_ * .6, .015 * dd * sp.uniform(.4, 1.2))), (.12 + .016 * dd), (.32, .29, .34), .38 * max(0, 1 - dd / 24))
    # choque dos punhos
    if n in ('choque', 'choque2'):
        x = (M.ponto(JM, 'RightHand') + Cc.ponto(JC, 'RightHand')) / 2 + tras * .1; pu = .85 + .3 * rng.random() + (.5 * (f - 508) / 15 if n == 'choque2' else 0)
        T.disco(x, .30 * pu, (1, .26, .04), .45); T.disco(x, .26 * pu, (.5, .7, 1), .35); T.disco(x, .09 * pu, (1.6, 1.4, 1.3), .9); lz['clarao'].location = x - ol * .2; lz['clarao'].data.energy = 160 * pu
        for i in range(20): sp = random.Random(i + f * 31); a = sp.uniform(0, 6.28); r0 = sp.uniform(.05, .5) * pu; T.fita([x + pl(a) * r0, x + pl(a) * (r0 + .12)], [.006, .001], (1.6, 1.3, 1) if i % 2 else (.8, .9, 1.6))
    # velocidade e riscos no céu
    if n in ('corrida', 'cometa') and not fora(JC):
        h = JC['Hips'].translation
        for i in range(26): sp = random.Random(i + (f // 2) * 17); y = sp.uniform(-.3, .6); z = sp.uniform(.1, 1.7); L_ = sp.uniform(.8, 2.2); a = V((h.x - .3, h.y + y, z)); Aa.fita([a, a - V((L_ * .5, 0, 0)), a - V((L_, 0, 0))], [.002, .012, .001], BRANCO[2], .6)
    if n == 'riscos2':
        for i, (z0, sx) in enumerate(((3.4, 1), (4.6, -1), (5.4, 1))):
            d_ = (f - 582 - i * 9) % 30
            if d_ < 12: k = d_ / 12; pt = [V((sx * (-8 + 16 * (k * .6 + j / 40 * .4)), 4, z0 + .4 * math.sin(j * .3))) for j in range(24)]; pal = VERM if i % 2 else BRANCO; T.fita(pt, .28, pal[0], .45, True); T.fita(pt, .10, pal[2], 1, False, .01); T.fita(pt, .04, pal[3], 1, False, .02)
    # aura e olhos
    pts = lambda At, J: [At.ponto(J, 'Head')] + [J[x].translation for x in ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'Hips', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot')]
    perto = n in ('rosto_c', 'rosto_m', 'fecha', 'acende', 'olhos', 'olho2', 'neg2', 'punho', 'mao', 'olhar')
    if am > .02 and not fora(JM): aura(T, Aa, cp, pts(M, JM), 'vermelho', min(1, am * (.4 if perto else 1)), f, 1.65, raios=not perto)
    if ac > .02 and not fora(JC): aura(T, Aa, cp, pts(Cc, JC), 'branco', min(1, ac * (.4 if perto else 1)), f + 1, 1.65, raios=not perto)
    if n == 'raio':      # raio do céu na Constância
        rr = random.Random(f // 2 * 31); top = JC['Hips'].translation + V((rr.uniform(-1, 1), 3, 7)); pt = quebrado(rr, top, A5.V(cab(Cc, JC)), 12, .25)
        if (f // 2) % 4 != 1: T.raio(pt, grossura(rr, 13, .03), BRANCO[2], BRANCO[3], .4, preto=0)
    X['ev'].node_tree.nodes['Emission'].inputs[1].default_value = om * (1 + .1 * math.sin(f * 2.3)); X['eb'].node_tree.nodes['Emission'].inputs[1].default_value = oc * (1 + .1 * math.sin(f * 2.1))
    T.grava(); Aa.grava()
    s.frame_current = f; s.render.filepath = os.path.join(X['saida'], f'{f:05d}.png'); bpy.ops.render.render(write_still=True); print('FRAME', f, n)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--inicio', type=int, default=0); ap.add_argument('--fim', type=int, default=FIM); ap.add_argument('--frames', default='')
    ap.add_argument('--escala', type=int, default=100); ap.add_argument('--amostras', type=int, default=32); ap.add_argument('--saida', default=os.path.join(RAIZ, '_trab/manequim/video5'))
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); a.saida = os.path.abspath(a.saida); os.makedirs(a.saida, exist_ok=True)
    X = montar(a.saida, a.amostras, a.escala); fr = [int(x) for x in a.frames.split(',')] if a.frames else range(a.inicio, a.fim + 1)
    for f in fr:
        if plano(f) in ('estouro', 'estouro2'): continue      # o final4.py desenha os estouros
        quadro(f, X)
