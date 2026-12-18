"""Vídeo 3 (manequins), abertura da luta: Motivação (vermelho) bate na Constância (branco) e ela voa.
Mesmo trecho e mesmo tempo da música do vídeo 2: frames 66 a 161, golpes nos frames 76, 103, 114, 125 e 134 (nota de força 3, 1, 2, 2, 3).
Movimento: clipes do Mixamo transferidos para o manequim (esqueleto.py), costurados por segmentos com mapa de tempo
(frame do vídeo -> frame do clipe). O mapa faz a carga, a travessia curta, a trava no impacto (os dois param) e a recolhida.
Por cima do Mixamo: dano extra no tronco de quem apanha, tremor, soco de zoom, clarão, estrela, faíscas, onda, poeira, rastro,
aura da Motivação, olhos acesos e câmera presa ao punho no uppercut.
Uso: blender -b --factory-startup -P ferramentas/stickman/abertura5.py -- [--inicio 66 --fim 161] [--frames 76,103] [--escala 100] [--amostras 32] [--saida PASTA]"""
import sys, os, math, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C, esqueleto as E
from cena import V, Matrix, Quaternion
from tinta import Tinta, quebrado, grossura
from aura import aura, olhos
from manequim import material
from luta2 import escola_em_volta
P, OSS = E.P, E.OSSOS; RAIZ = E.RAIZ; L = math.radians
A0, A1 = 66, 161

# ---------- coreografia ----------
# golpes: frame do contato, força (1 a 3), membro de quem bate, osso alvo de quem apanha
GOLPES = [dict(k=76, g=3, membro='LeftHand', alvo='Spine2'), dict(k=103, g=1, membro='RightHand', alvo='Queixo'), dict(k=114, g=2, membro='RightHand', alvo='Head'),
          dict(k=125, g=2, membro='LeftHand', alvo='Queixo'), dict(k=134, g=3, membro='RightFoot', alvo='Head')]
TRAVA = {1: 1, 2: 2, 3: 3}      # frames parados no impacto, pela força
# segmentos: clipe, mapa [(frame do vídeo, frame do clipe)], âncora ('fixa', x, y) | ('segue',) | ('golpe', i), giro em graus
MOT = [dict(clip='02_jab', mapa=[(60, 0), (74, 13), (76, 15), (78, 15), (96, 33)], ancora=('golpe', 0)),                 # investida: salta e acerta o rosto
       dict(clip='03_direto', mapa=[(92, 22), (102, 33), (103, 34), (104, 35), (109, 40)], ancora=('golpe', 1)),          # direto de direita
       dict(clip='04_gancho_lado', mapa=[(106, 26), (113, 33.5), (114, 34), (115, 34), (120, 39)], ancora=('golpe', 2)),  # gancho
       dict(clip='05_gancho_baixo', mapa=[(117, 5), (124, 14.4), (125, 15), (126, 15), (131, 20)], ancora=('golpe', 3)),  # uppercut (câmera no punho)
       dict(clip='06_chute', mapa=[(128, 13), (133, 21.3), (134, 22), (136, 22), (152, 40)], ancora=('golpe', 4)),        # chute
       dict(clip='18_provoca', mapa=[(148, 0), (161, 20)], ancora=('segue',))]
CON = [dict(clip='01_guarda', mapa=[(60, 10), (76, 26), (78, 26)], ancora=('fixa', -.45, 0)),
       dict(clip='24_leva_barriga_forte', mapa=[(78, 1), (79, 3), (90, 14), (100, 34)], ancora=('segue',)),
       dict(clip='01_guarda', mapa=[(95, 40), (103, 48)], ancora=('segue',)),
       dict(clip='08_leva_rosto', mapa=[(103, 0), (104, 3), (114, 9), (115, 9)], ancora=('segue',)),
       dict(clip='11_cambaleia', mapa=[(115, 3), (116, 6), (125, 14), (126, 14)], ancora=('segue',), raiz=(.25, 1)),
       dict(clip='10_leva_gancho', mapa=[(126, 2), (127, 4), (134, 11), (136, 11)], ancora=('segue',)),
       dict(clip='12_voa_para_tras', mapa=[(136, 1), (137, 3), (149, 15), (161, 30)], ancora=('segue',))]
GIRO = dict(M=-90., C=90.)      # Motivação à direita (do lado do nome dela na barra), olhando para -x; Constância à esquerda, olhando para +x
QUEM_APANHA = {i: 'C' for i in range(len(GOLPES))}

class Ator:
    def __init__(s, nome, rig, segs, giro):
        s.nome, s.rig, s.segs, s.giro = nome, rig, segs, L(giro); s.Rz = Matrix.Rotation(s.giro, 3, 'Z'); s.Rzq = s.Rz.to_quaternion()
        b = rig.data.bones; s.rest = {x: b[P + x].matrix_local.copy() for x in OSS}; s.rel = {x: b[P + E.PAI[x]].matrix_local.inverted() @ b[P + x].matrix_local for x in OSS if x in E.PAI}
        s.comp = {x: b[P + x].length for x in OSS}; R0 = s.rest['Hips'].to_quaternion(); s.yawq = R0.inverted() @ s.Rzq @ R0
        Rt = {x: rig['rest'][x] for x in OSS}
        for sg in segs: sg['c'] = E.clip(sg['clip'], Rt, rig['quadril_z']); sg['anc'] = V((0, 0, 0)); sg['c0'] = sg['mapa'][0][1]; sg['l0'] = sg['c']['loc'][int(sg['c0'])].copy()

    def _seg(s, sg, g):
        """Pose de um segmento no frame g (pode ser fracionário): quaternions locais e quadril no mundo."""
        gs, cs = zip(*sg['mapa']); c = float(np.interp(g, gs, cs)); n = len(sg['c']['q']); c = min(max(c, 0), n - 1.001); i = int(c); t = c - i
        qa, qb = sg['c']['q'][i], sg['c']['q'][min(i + 1, n - 1)]; Q = [Quaternion(a).slerp(Quaternion(b), t) for a, b in zip(qa, qb)]
        loc = sg['c']['loc'][i] * (1 - t) + sg['c']['loc'][min(i + 1, n - 1)] * t; rel = V(loc - [sg['l0'][0], sg['l0'][1], 0]); k_ = sg.get('raiz', (1, 1)); rel.x *= k_[0]; rel.y *= k_[1]      # raiz: encolhe o passo de lado (x) ou para trás (y) do clipe
        Q[0] = s.yawq @ Q[0]; return Q, sg['anc'] + s.Rz @ rel

    def pose(s, g, ate=None):
        """Mistura dos segmentos ativos em g; nos trechos em que dois se cobrem, a passagem é linear."""
        ativos = [(i, sg) for i, sg in enumerate(s.segs[:ate]) if sg['mapa'][0][0] <= g <= sg['mapa'][-1][0]]
        if not ativos: sg = min(s.segs[:ate], key=lambda x: min(abs(g - x['mapa'][0][0]), abs(g - x['mapa'][-1][0]))); return s._seg(sg, g)
        Q, loc = s._seg(ativos[0][1], g)
        for _, sg in ativos[1:]:
            a0, a1 = sg['mapa'][0][0], s.segs[s.segs.index(sg) - 1]['mapa'][-1][0]; w = 1 if a1 <= a0 else min(1, max(0, (g - a0) / (a1 - a0)))
            w = w * w * (3 - 2 * w); Q2, l2 = s._seg(sg, g); Q = [a.slerp(b, w) for a, b in zip(Q, Q2)]; loc = loc.lerp(l2, w)
        return Q, loc

    def fk(s, Q, loc):
        """Matrizes 4x4 de cada osso no mundo (o rig fica na origem)."""
        M = {}
        for i, x in enumerate(OSS):
            B = Q[i].to_matrix().to_4x4()
            if x == 'Hips': M[x] = Matrix.Translation(loc) @ (s.rest[x].to_3x3() @ Q[i].to_matrix()).to_4x4()
            else: M[x] = M[E.PAI[x]] @ s.rel[x] @ B
        return M

    def ponto(s, M, nome):
        """Pontos úteis: punho (centro do punho fechado), pé, centro da cabeça, peito."""
        if nome.endswith('Hand'): return M[nome] @ V((0, .062, 0))
        if nome.endswith('Foot'): return M[nome] @ V((0, .04, 0))
        if nome == 'Head': return M['Head'] @ V((0, .09, 0))
        if nome == 'Queixo': return M['Head'] @ V((0, .02, 0))
        return M[nome].translation.copy()

    def ancoras(s, outro=None):
        """Fixa a âncora de cada segmento: fixa, seguindo o anterior, ou posta para o golpe acertar o alvo no frame do contato."""
        for j, sg in enumerate(s.segs):
            a = sg['ancora']
            if a[0] == 'fixa': sg['anc'] = V((a[1], a[2], 0))
            elif a[0] == 'segue': g0 = sg['mapa'][0][0]; _, lp = s.pose(g0, j); sg['anc'] = V((lp.x, lp.y, 0))
            else:
                G = GOLPES[a[1]]; sg['anc'] = V((0, 0, 0)); Q, lc = s._seg(sg, G['k']); p = s.ponto(s.fk(Q, lc), G['membro'])
                Qo, lo = outro.pose(G['k']); Mo = outro.fk(Qo, lo); alvo = outro.ponto(Mo, G['alvo']); rumo = (p - alvo); rumo.z = 0
                d = V((math.sin(s.giro), -math.cos(s.giro), 0))      # para onde o atacante olha; alvo = alvo - d * (.15 if G['alvo'] in ('Head', 'Queixo') else .17)
                sg['anc'] = V((alvo.x - p.x, alvo.y - p.y, 0)); print(f'GOLPE {G["k"]}: punho z {p.z:.2f}, alvo z {alvo.z:.2f}, âncora ({sg["anc"].x:.2f}, {sg["anc"].y:.2f})')

def dano(at, Q, loc, g):
    """Dano de corpo inteiro por cima do Mixamo: o tronco e a cabeça de quem apanha são empurrados na direção do golpe e voltam (mola)."""
    imp = V((0, 0, 0))
    for G in GOLPES:
        d = g - (G['k'] + TRAVA[G['g']])
        if -1 < d < 14: a = {1: 9, 2: 14, 3: 20}[G['g']] * math.exp(-max(0, d) / 3.2) * math.cos(max(0, d) * .55) * min(1, d + 1); imp += V((-1, 0, 0)) * a * (-1 if G['alvo'].startswith('Spine') else 1)
    if imp.length < .1: return Q
    eixo = V((0, 0, 1)).cross(V((math.copysign(1, imp.x), 0, 0))).normalized(); ang = L(imp.length)
    for x, fr in (('Spine', .25), ('Spine2', .35), ('Neck', .4)):
        M = at.fk(Q, loc); i = OSS.index(x); Rb = M[x].to_quaternion(); Rp = M[E.PAI[x]].to_quaternion(); Rax = Quaternion(eixo, ang * fr)
        Q[i] = (at.rest[x].to_quaternion().inverted() @ at.rest[E.PAI[x]].to_quaternion() @ Rp.inverted() @ Rax @ Rb).normalized()
    return Q

# ---------- câmeras (por plano) ----------
def plano(f): return 'investida' if f < 96 else 'surra' if f < 119 else 'punho' if f < 128 else 'chute' if f < 140 else 'voa'
def camera(f, JM, JC, MM, CC):
    meio = (JM['Hips'].translation + JC['Hips'].translation) / 2; nome = plano(f)
    if nome == 'investida': u = (f - 66) / 29; return meio + V((.15 - .1 * u, -3.05 + .35 * u, .52)), V((meio.x, meio.y, .98)), 27, -4 + 3 * u, None
    if nome == 'surra': u = (f - 96) / 22; return meio + V((1.05 - .25 * u, -1.95 + .1 * u, .42)), V((meio.x - .18, meio.y, 1.12)), 26, 6 - 4 * u, None
    if nome == 'punho':      # presa ao punho esquerdo da Motivação, olhando para o queixo da Constância
        Mh = JM['LeftHand']; p = Mh @ V((0, .06, 0)); alvo = CC.ponto(JC, 'Head'); fr_ = (alvo - p); fr_.z = 0; fr_.normalize(); lado = V((0, 0, 1)).cross(fr_)
        c_ = p + lado * .42 - fr_ * .30 + V((0, 0, .02)); return c_, p.lerp(alvo, .45), 20, 6, (p - c_).length
    if nome == 'chute': u = (f - 128) / 11; return meio + V((-.15, -3.4 - .3 * u, .30)), V((meio.x, meio.y, .82)), 22, 7, None
    c = JC['Hips'].translation; u = (f - 140) / 21; return V((JM['Hips'].translation.x + 1.4, -2.6 - .2 * u, .55)), V((c.x * .8 + JM['Hips'].translation.x * .2, c.y, .7 + .1 * (1 - u))), 24, -5, None

# ---------- efeitos ----------
VERM = ((1, .07, .02), (.70, .01, .01), (1, .30, .06), (1.7, 1.2, .8))      # halo, borda, meio, miolo
BRANCO = ((.45, .66, 1), (.10, .20, .50), (.66, .84, 1), (1.8, 1.8, 1.8))

def montar(saida, amostras, escala):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(E.TRAB, 'manequim_rig.blend'), load_ui=False); s = bpy.context.scene
    r1 = bpy.data.objects['rig']; m1 = bpy.data.objects['manequim']; ovo1 = bpy.data.objects[m1['ovo']]; pun1 = [bpy.data.objects[x] for x in m1['punhos']]
    r2 = r1.copy(); r2.data = r1.data.copy(); bpy.context.collection.objects.link(r2)
    for x in [m1, ovo1] + pun1:
        y = x.copy(); y.data = x.data.copy(); bpy.context.collection.objects.link(y); y.parent = r2
        for md in y.modifiers:
            if md.type == 'ARMATURE': md.object = r2
    m2 = next(x for x in r2.children if x.name.startswith('manequim')); ovo2 = next(x for x in r2.children if x.name.startswith('ovo'))
    mv, mb = material('vermelho', (.55, .015, .012)), material('branco', (.80, .82, .88))
    for rig, mt in ((r1, mv), (r2, mb)):
        for x in rig.children: x.data.materials.clear(); x.data.materials.append(mt)
    c, rr = list(m1['cabeca']), list(m1['raios']); ev = olhos(ovo1, c, rr, 'vermelho', 'olhos_v'); eb = olhos(ovo2, c, rr, 'branco', 'olhos_b')
    for x in r1.children + r2.children: x.visible_shadow = True
    M = Ator('M', r1, MOT, GIRO['M']); Cc = Ator('C', r2, CON, GIRO['C']); Cc.ancoras(); M.ancoras(Cc)
    # cenário: a mesma escola, à noite
    C.mundo(True); n = s.world.node_tree.nodes; rp = next(x for x in n if x.type == 'VALTORGB'); el = sorted(rp.color_ramp.elements, key=lambda q: q.position)
    for x, (p_, cor) in zip(el, [(0, (.10, .05, .14)), (.12, (.06, .05, .17)), (.34, (.025, .03, .11)), (.7, (.004, .005, .022))]): x.position = p_; x.color = (*cor, 1)
    n['Background'].inputs[1].default_value = .55; escola_em_volta()
    luzes = dict(chave=C.luz('AREA', (0, -3, 3), (0, 0, 1), (1, .93, .88), 140, 2.5), verm=C.luz('AREA', (0, 0, 0), (0, 0, 1), (1, .12, .05), 420, 1.6), frio=C.luz('AREA', (0, 0, 0), (0, 0, 1), (.55, .7, 1), 380, 1.6),
                 aura=C.luz('POINT', (0, 0, 0), (0, 0, 0), (1, .15, .05), 120, .3), clarao=C.luz('POINT', (0, 0, 0), (0, 0, 0), (1, .85, .7), 0, .15))
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .02; T, Aa = Tinta('frente'), Tinta('atras')
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = amostras; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1440, 2560, escala
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; C.acabamento(.18); s.render.film_transparent = False
    return dict(M=M, C=Cc, cam=cam, T=T, A=Aa, luzes=luzes, ev=ev, eb=eb, s=s, saida=saida)

def quadro(f, X):
    M, Cc, cam, T, Aa, lz, s = X['M'], X['C'], X['cam'], X['T'], X['A'], X['luzes'], X['s']
    QM, lM = M.pose(f); QC, lC = Cc.pose(f); QC = dano(Cc, QC, lC, f)
    E.pousar(M.rig, QM, lM); E.pousar(Cc.rig, QC, lC); JM, JC = M.fk(QM, lM), Cc.fk(QC, lC)
    cp, al, mm, ro, foco = camera(f, JM, JC, M, Cc); rng = random.Random(f * 13 + 1); sac = lambda k: V([rng.uniform(-1, 1) * k for _ in range(3)])
    forte = [(G['k'], G['g']) for G in GOLPES]
    tm = sum({1: .03, 2: .055, 3: .10}[g] * math.exp(-max(0, f - k - TRAVA[g] + 1) / 3.5) for k, g in forte if 0 <= f - k < 20) * (.35 if plano(f) == 'punho' else 1)
    zm = sum({1: .07, 2: .12, 3: .22}[g] * max(0, 1 - (f - k) / 4) for k, g in forte if 0 <= f - k < 4)
    cp = cp + sac(tm * .5); cp.z = max(.08, cp.z); q = (al + sac(tm) - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), L(ro + rng.uniform(-18, 18) * tm)); mm *= 1 + zm
    cam.location = cp; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; cam.data.lens = mm; cd = cam.data; cd.dof.use_dof = foco is not None
    if foco: cd.dof.focus_distance = foco; cd.dof.aperture_fstop = 2.2
    R = q.to_matrix(); dir_, cima, tras = R @ V((1, 0, 0)), R @ V((0, 1, 0)), R @ V((0, 0, 1)); pl = lambda a: dir_ * math.cos(a) + cima * math.sin(a)
    # luz: chave do lado da câmera, recorte vermelho atrás da Motivação, recorte frio atrás da Constância, a aura ilumina o chão
    meio = (JM['Hips'].translation + JC['Hips'].translation) / 2; meio.z = 1.0; ol = (cp - meio); ol.z = 0; ol.normalize(); lado = V((0, 0, 1)).cross(ol)
    def poe(o, pos, alvo): o.location = pos; o.rotation_euler = (V(alvo) - V(pos)).to_track_quat('-Z', 'Y').to_euler()
    poe(lz['chave'], meio + ol * 2.6 + lado * .9 + V((0, 0, 1.9)), meio); pm, pc = JM['Hips'].translation, JC['Hips'].translation
    poe(lz['verm'], pm + (pm - pc).normalized() * 1.6 - ol * .9 + V((0, 0, 1.1)), pm + V((0, 0, .3))); poe(lz['frio'], pc + (pc - pm).normalized() * 1.6 - ol * .9 + V((0, 0, 1.2)), pc + V((0, 0, .3)))
    lz['aura'].location = pm + V((0, 0, .9)); lz['aura'].data.energy = 28 + 8 * math.sin(f * 1.7)
    # golpes: clarão, estrela, faíscas, onda, rastro, poeira
    T.limpa(cp); Aa.limpa(cp); lz['clarao'].data.energy = 0
    for i, G in enumerate(GOLPES):
        k, g = G['k'], G['g']; d_ = f - k
        if -2 <= d_ < 30:
            Qk, lk = M.pose(k); pk = M.ponto(M.fk(Qk, lk), G['membro']); e = {1: .6, 2: .85, 3: 1.25}[g]; x = pk + tras * .12
            if 0 <= d_ < 3: lz['clarao'].location = pk - ol * .15; lz['clarao'].data.energy = 350 * e * (1 - d_ / 3)
            if 0 <= d_ < 3: T.disco(x, (.42 - .1 * d_) * e, VERM[2], .7); T.disco(x, (.14 - .035 * d_) * e, VERM[3], 1, False)
            if 0 <= d_ < 4 and g > 1:      # estrela chapada, um desenho por frame
                r2 = random.Random(k * 7 + d_)
                for j in range(9): a = j * .698 + r2.uniform(-.25, .25); l_ = r2.uniform(.3, .8) * e * (1 + .25 * d_); T.fita([x + pl(a) * .06, x + pl(a) * l_ * .5, x + pl(a) * l_], [.004, .032 * e * (1 - d_ / 4.5), .0005], VERM[3], 1, False, .02)
            if 0 <= d_ < 9:
                sp = random.Random(k)
                for j in range(int(12 + 8 * g)):
                    a, v = sp.uniform(0, 6.28), sp.uniform(.08, .26) * e; pos = lambda t_: x + pl(a) * v * (1 - math.exp(-t_ * .5)) * 3.2 - V((0, 0, .008 * t_ * t_)); T.fita([pos(d_), pos(d_ + .5), pos(d_ + 1.1)], [.002, .011 * (1 - d_ / 9), .001], VERM[3] if j % 2 else VERM[2])
            if 0 <= d_ < 8:      # onda de choque no plano da tela
                rr_ = (.15 + .9 * (1 - math.exp(-(d_ + .5) * .45))) * e; pt = [x + pl(j / 40 * 6.2832) * rr_ for j in range(41)]; w = .045 * e * (1 - d_ / 8); T.fita(pt, w * 2.2, VERM[0], .45 * (1 - d_ / 8), True); T.fita(pt, w * .45, VERM[3], .8 * (1 - d_ / 8))
            if -2 <= d_ <= 3:      # rastro do membro que bate
                pts = [M.ponto(M.fk(*M.pose(min(f, k) - j * .22)), G['membro']) for j in range(12)]; pts = [p for j, p in enumerate(pts) if j == 0 or (p - pts[j - 1]).length > 1e-4]
                if len(pts) > 2:
                    al_ = max(0, 1 - max(0, d_) / 4); w = [.09 * (1 - j / len(pts)) ** .8 for j in range(len(pts))]; T.fita(pts, [y * 2.2 for y in w], VERM[0], .40 * al_, True, -.02); T.fita(pts, w, VERM[2], .75 * al_, False, -.01); T.fita(pts, [y * .45 for y in w], VERM[3], .95 * al_)
            if g > 1 and 0 < d_ < 30:      # poeira nos pés de quem apanha
                for pe in ('LeftToeBase', 'RightToeBase'):
                    base = JC[pe].translation if d_ < 1 else Cc.fk(*Cc.pose(k + 1))[pe].translation
                    for j in range(7):
                        sp = random.Random(j + k * 3 + len(pe)); dd = d_ - sp.uniform(0, 3)
                        if 0 < dd < 30: a = sp.uniform(0, 6.28); r_ = .5 * g / 3 * (1 - math.exp(-dd * .14)) * sp.uniform(.5, 1.3); Aa.disco(V((base.x, base.y, 0)) + V((math.cos(a) * r_, math.sin(a) * r_ * .6, .012 * dd * sp.uniform(.4, 1.2))), (.09 + .013 * dd), (.30, .27, .32), .32 * (1 - dd / 30))
    # queda da Constância: poeira grande onde as costas batem no chão
    if f >= 150:
        for pe in ('Hips', 'Spine2'):
            b0 = JC[pe].translation
            if b0.z < .45:
                for j in range(10):
                    sp = random.Random(j * 5 + len(pe)); dd = f - 152 - sp.uniform(0, 4)
                    if 0 < dd: a = sp.uniform(0, 6.28); r_ = .8 * (1 - math.exp(-dd * .12)) * sp.uniform(.4, 1.3); Aa.disco(V((b0.x, b0.y, 0)) + V((math.cos(a) * r_, math.sin(a) * r_ * .6, .015 * dd * sp.uniform(.4, 1.2))), (.12 + .016 * dd), (.32, .29, .34), .38 * max(0, 1 - dd / 24))
    # aura da Motivação e olhos
    pts = [M.ponto(JM, 'Head')] + [JM[x].translation for x in ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'Hips', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot')]
    sobe = sum(.25 * math.exp(-(f - G['k']) / 5) for G in GOLPES if 0 <= f - G['k'] < 20); aura(T, Aa, cp, pts, 'vermelho', min(.85, .5 + sobe), f, 1.65, raios=plano(f) != 'punho')
    X['ev'].node_tree.nodes['Emission'].inputs[1].default_value = 9 + 10 * sobe + 2 * math.sin(f * 2.3)
    X['eb'].node_tree.nodes['Emission'].inputs[1].default_value = 0
    T.grava(); Aa.grava()
    s.frame_current = f; s.render.filepath = os.path.join(X['saida'], f'{f:05d}.png'); bpy.ops.render.render(write_still=True); print('FRAME', f, plano(f))

JUNTAS = ['Hips', 'Spine', 'Spine2', 'Neck', 'Head', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase']
def exportar(X, a=56, b=170):
    """Juntas no mundo, frame a frame, das duas figuras (com o dano): base para passar a mesma luta aos stickmen (mixamo_stick.py).
    Por junta: cabeça do osso; mais o topo da cabeça, o centro do punho e a ponta do pé."""
    out = {}
    for nome, at in (('M', X['M']), ('C', X['C'])):
        F = []
        for f in range(a, b + 1):
            Q, l = at.pose(f); Q = dano(at, Q, l, f) if nome == 'C' else Q; M = at.fk(Q, l)
            F.append([list(M[j].translation) for j in JUNTAS] + [list(M['Head'] @ V((0, at.comp['Head'], 0))), list(at.ponto(M, 'LeftHand')), list(at.ponto(M, 'RightHand')), list(M['LeftToeBase'] @ V((0, at.comp['LeftToeBase'], 0))), list(M['RightToeBase'] @ V((0, at.comp['RightToeBase'], 0)))])
        out[nome] = np.array(F, np.float32)
    arq = os.path.join(E.TRAB, 'juntas_abertura.npz'); np.savez(arq, inicio=a, nomes=np.array(JUNTAS + ['HeadTop', 'LeftFist', 'RightFist', 'LeftToeEnd', 'RightToeEnd']), **out); print('JUNTAS', arq)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--inicio', type=int, default=A0); ap.add_argument('--fim', type=int, default=A1); ap.add_argument('--frames', default=''); ap.add_argument('--juntas', action='store_true')
    ap.add_argument('--escala', type=int, default=100); ap.add_argument('--amostras', type=int, default=32); ap.add_argument('--saida', default=os.path.join(RAIZ, '_trab/manequim/abertura'))
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); a.saida = os.path.abspath(a.saida); os.makedirs(a.saida, exist_ok=True)
    X = montar(a.saida, a.amostras, a.escala)
    if a.juntas: exportar(X); sys.exit(0)
    fr = [int(x) for x in a.frames.split(',')] if a.frames else range(a.inicio, a.fim + 1)
    for f in fr: quadro(f, X)
