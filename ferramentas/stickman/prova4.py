"""Prova do vídeo 2: boneco polido e os seis takes escolhidos pelo dono (desmontagens/luta_zenitsu.md), 6,9 s no tempo da REVENGE 4.0.
Uso: blender -b --factory-startup -P ferramentas/stickman/prova4.py -- [--frames 10,40] [--inicio 0 --fim 206] [--escala 100] [--amostras 40] [--saida PASTA]
Depois: PYTHON_DO_BLENDER ferramentas/stickman/prova4_final.py PASTA SAIDA.mp4"""
import sys, os, math, random, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C, corpo as K, corpo3 as N
from cena import V, Matrix, Quaternion, mat, RAIZ
from corpo import P
from corpo3 import ROSTOS, mistura
from luta import chave, ver, suave, Cachecol
from luta2 import escola_em_volta
from tinta import Tinta, quebrado, grossura

CORTES = dict(ferido=0, acende=22, raio=44, chao=66, olhos=81, punho=84, risco=88, gigante=110, choque=132, estouro=155, pouso=163); FIM = 206
ORD = list(CORTES.items()); qual = lambda f: [n for n, a in ORD if a <= max(0, f)][-1]
L, vz = math.radians, lambda z: V((0, 0, z))

# ---------- poses ----------
BAIXA = P(q=(0, 0, .31), pel=(-35, 14, 0), tor=(-60, 26, 0), cab=(0, -22), me=(-.05, .34, .60), md=(.30, -.22, .50), pmd=(1, -.5, .6), fe=(-.16, .26, .03), fd=(.20, -.30, .03), pfe=(-.7, 1, .3), pfd=(.8, .6, .2))
FERIDO = P(q=(0, 0, .30), pel=(0, 26, 0), tor=(10, 46, 0), cab=(0, 12), me=(-.13, .40, .84), md=(.10, .16, .14), pme=(-1, .1, -.5), fe=(-.12, .18, .03), fd=(.14, -.26, .03))
GIGANTE = P(q=(0, 0, .30), pel=(10, 20, 0), tor=(16, 34, -8), cab=(-10, 4), me=(-.30, .10, .92), md=(.34, .40, .36), pme=(-1, -.3, .3), pmd=(1, .1, .6), fe=(-.30, .10, .03), fd=(.28, -.04, .03), pfe=(-1, .8, .2), pfd=(1, .8, .2), be=(-.8, 1, 0), bd=(.8, 1, 0))
NOAR = P(q=(0, 0, .50), pel=(-25, 22, 0), tor=(-45, 8, 0), cab=(0, 14), me=(-.12, .34, .74), md=(.26, -.22, 1.02), pmd=(1, -.4, .6), fe=(-.10, .24, .34), fd=(.12, -.26, .24), be=(0, .3, -1), bd=(0, -.5, -1))
SOCO_AR = P(K.DIRETO_D, fe=(-.1, .24, .34), fd=(.12, -.26, .24))
BLOQUEIO = P(q=(0, 0, .40), pel=(20, 12, 0), tor=(34, 16, 0), cab=(0, -2), me=(-.16, .16, .62), md=(-.02, .40, .90), pmd=(1, .0, -.2), fe=(-.12, .20, .03), fd=(.14, -.24, .03))
PISA = P(K.POUSO, cab=(0, -2))
CONTRA = P(K.DIRETO_D, q=(0, .10, .36), md=(-.01, .62, .70))

def ks(*l):
    """(frame, pose, pos, giro, tombo, rolagem, humor), com a chave repetida logo antes do corte seguinte."""
    r = []; cut = sorted(CORTES.values())
    for i, k in enumerate(l):
        r.append(k); c = [x for x in cut if k[0] < x]; prox = l[i + 1][0] if i + 1 < len(l) else 999
        if c and prox >= c[0]: r.append((c[0] - .02, *k[1:]))
    return r
X = 1.55; LONGE = (0, 0, -9)      # distância do choque; onde fica quem não está no plano
HER = ks(
    (0, FERIDO, (0, 0, 0), -90, 0, 0, 'apagado'), (21, P(FERIDO, cab=(0, 6)), (0, 0, 0), -90, 0, 0, 'apagado'),
    (22, P(FERIDO, cab=(0, 2), me=(-.16, .20, .30)), (0, 0, 0), -90, 0, 0, 'medo'), (43, P(FERIDO, cab=(0, -6), me=(-.16, .20, .30)), (0, 0, 0), -90, 0, 0, 'foco'),
    (44, P(BAIXA, q=(0, 0, .36)), (0, 0, 0), 160, 0, 0, 'raiva'), (50, BAIXA, (0, 0, 0), 160, 0, 0, 'raiva'), (65, P(BAIXA, q=(0, 0, .29)), (0, 0, 0), 160, 0, 0, 'raiva'),
    (66, BAIXA, (0, 0, 0), 0, 0, 0, 'foco'), (80, P(BAIXA, q=(.01, -.05, .28)), (0, 0, 0), 0, 0, 0, 'foco'),
    (81, BAIXA, (0, 0, 0), 180, 0, 0, 'foco'), (87, BAIXA, (0, 0, 0), 180, 0, 0, 'foco'),
    (88, K.CORRE, LONGE, 0, 0, 0, 'raiva'), (109, K.CORRE, LONGE, 0, 0, 0, 'raiva'),
    (110, NOAR, (-1.30, 2.3, 1.75), 190, 0, 0, 'grito'), (123, NOAR, (-1.12, 2.0, 1.62), 190, 0, 0, 'grito'), (129, SOCO_AR, (-.72, 1.15, 1.22), 190, 18, 0, 'grito'), (131, SOCO_AR, (-.60, .9, 1.02), 190, 24, 0, 'grito'),
    (132, BLOQUEIO, (0, 0, 0), -90, 0, 0, 'raiva'), (150, P(BLOQUEIO, q=(0, .02, .39)), (0, 0, 0), -90, 0, 0, 'raiva'), (154, P(BLOQUEIO, q=(0, .06, .41), md=(-.02, .50, .90)), (.05, 0, 0), -90, 0, 0, 'grito'),
    (155, K.POUSO, LONGE, 180, 0, 0, 'foco'),
    (163, PISA, (.02, 1.5, 0), 168, 0, 0, 'raiva'), (170, PISA, (.02, .55, 0), 170, 0, 0, 'raiva'), (182, PISA, (.02, .20, 0), 172, 0, 0, 'foco'), (192, P(PISA, cab=(0, -8)), (.02, .18, 0), 172, 0, 0, 'sopro'), (210, P(PISA, cab=(0, -10), q=(0, 0, .25)), (.02, .18, 0), 172, 0, 0, 'sopro'))
CHE = ks(
    (0, K.RI, LONGE, 0, 0, 0, 'deboche'), (65, K.RI, LONGE, 0, 0, 0, 'deboche'),
    (66, K.RI, (1.75, 4.4, 0), 180, 0, 0, 'deboche'), (80, K.RI, (1.75, 4.4, 0), 180, 0, 0, 'deboche'),
    (81, K.RI, LONGE, 180, 0, 0, 'deboche'), (87, K.RI, LONGE, 180, 0, 0, 'deboche'),
    (88, K.GUARDA, (0, 0, 0), 215, 0, 0, 'susto'), (90.5, K.CABECA, (.10, .04, 0), 235, 0, 0, 'dor'), (94, P(K.GUARDA, cab=(30, 0)), (.10, .04, 0), 250, 0, 0, 'susto'), (97.5, K.BARRIGA, (-.06, .02, 0), 170, 0, 0, 'dor'),
    (101, P(K.GUARDA, cab=(-30, 0)), (-.06, .02, 0), 150, 0, 0, 'susto'), (104.5, P(K.CABECA, tor=(-25, -34, -8), cab=(-34, -40)), (.04, .10, 0), 190, 0, 0, 'dor'), (109, K.PROTEGE, (.04, .12, 0), 190, 0, 0, 'medo'),
    (110, P(GIGANTE, q=(0, 0, .36)), (-.02, .20, 0), 186, 0, 0, 'grito'), (115, GIGANTE, (-.02, .16, 0), 186, 0, 0, 'grito'), (122, GIGANTE, (-.02, .16, 0), 186, 0, 0, 'grito'), (126, P(GIGANTE, cab=(-38, -20)), (-.02, .16, 0), 186, 0, 0, 'susto'), (131, P(GIGANTE, cab=(-46, -18), q=(0, 0, .28)), (-.02, .16, 0), 186, 0, 0, 'susto'),
    (132, CONTRA, (X, .0, 0), 90, 0, 0, 'raiva'), (150, P(CONTRA, q=(0, .11, .36)), (X, .0, 0), 90, 0, 0, 'raiva'), (154, P(CONTRA, q=(0, -.02, .38), md=(.02, .50, .72)), (X + .1, .0, 0), 90, 0, 0, 'susto'),
    (155, K.ARCO, LONGE, 0, 0, 0, 'dor'),
    (163, K.BARRIGA, (-.55, 4.2, .75), 180, 0, 0, 'dor'), (174, K.BARRIGA, (-.95, 12.7, 1.75), 180, 0, 0, 'dor'), (177, K.MOLE, (-.95, 12.9, 1.8), 180, -12, 0, 'dor'), (184, K.MOLE, (-.95, 12.9, 1.7), 180, -8, 0, 'dor'), (194, K.CAIDO2, (-.95, 12.3, 0), 180, 0, 0, 'dor'), (210, K.CAIDO2, (-.95, 12.3, 0), 180, 0, 0, 'dor'))
GOLPES = {88: .05, 90: .09, 97: .10, 104: .12, 131: .05, 132: .10, 163: .14, 175: .10}      # frame: tremor

def camera_em(f, H):
    """(posição, alvo, lente, inclinação, abertura do foco ou None)"""
    n = qual(f); prox = ([a for _, a in ORD if a > max(0, f)] + [FIM + 1])[0]; u = (f - CORTES[n]) / max(1, prox - CORTES[n]); e = 1 - (1 - u) ** 2
    J = H.esqueleto(f); c = J['cab']
    if n == 'ferido': return c + V((.42 - .04 * u, -1.02, .04)), c + V((.10, 0, -.07)), 41 + 2 * u, -5, 1.4
    if n == 'acende': return c + V((.60, -.62 + .05 * e, .03)), c + V((.06, -.05, -.005)), 46 + 9 * e, 6 - 3 * u, 1.2
    if n == 'raio': return V((-.50 + .30 * u, -2.25 + .35 * e, .42)), V((0, 0, .66)), 30, 7 - 10 * u, None
    if n == 'chao': return V((.56, -.90 + .05 * u, .12)), V((.24, 1.2, .66)), 19 + 1.5 * u, -13, None
    if n == 'olhos': return c + V((.0, -.70, .02)), c + V((0, 0, -.01)), 46 + 6 * u, 0, None
    if n == 'punho': return J['md'] + V((-.22, -.46, .10)), J['md'] + V((0, .02, 0)), 52 + 6 * u, 8, None
    if n == 'risco': return V((.55 - .8 * u, -2.75 + .2 * u, .55)), V((0, 0, .95)), 29 + 2 * u, (-8, 7, -6)[min(2, (f - 88) // 7)], None
    if n == 'gigante': return V((-.42 + .06 * u, -1.75 + .10 * u, .30)), V((-.10, 1, .98 - .06 * u)), 21, 9, None
    if n == 'choque': return c + V((.42, -1.00 + .10 * e, .02)), c + V((.215, 0, -.05)), 31 + 2 * e, -7, 1.6
    return V((-.40 + .10 * u, -1.35 - .20 * e, .34)), V((-.10, 1.0, .62)), 25 + 3 * u, -6 + 6 * e, None

def rosto_heroi(f, H):
    n = qual(f); b = dict(H.face(f))
    if n == 'acende':
        k = suave(27, 34, f); b = mistura(dict(ROSTOS['medo'], inc=-.05, ir=.075, ab=1.15), dict(ROSTOS['raiva'], ab=1.12, ir=.115, inc=.50, cor=.16, bo=.05), k)
        b.update(fg=k, mk=suave(29, 43, f)); b['ir'] *= 1 + .06 * math.sin(f * 2.3); b['ox'] = .25
    elif n == 'pouso': k = 1 - suave(184, 202, f); b.update(fg=k, mk=k)
    elif n != 'ferido': b.update(fg=1, mk=1)
    return b

def montar(fr):
    s = bpy.context.scene; a, z = min(fr) - 1, max(fr) + 1
    C.mundo(True); n = s.world.node_tree.nodes; rp = next(x for x in n if x.type == 'VALTORGB')
    for x, (p, c) in zip(sorted(rp.color_ramp.elements, key=lambda q: q.position), [(0, (.10, .05, .14)), (.12, (.06, .05, .17)), (.34, (.025, .03, .11)), (.7, (.004, .005, .022))]): x.position, x.color = p, (*c, 1)
    escola_em_volta(); rr = random.Random(8)
    pele, cinza, rs = N.mat_pele('heroi', (.011, .010, .013), (1, .20, .06), 1.5), N.mat_pele('valentao', (.12, .12, .165), (.50, .60, 1), .8), N.mat_rosto('rosto', 1.2)
    tempo = lambda f: f
    H = N.Ator3(1.32, HER, tempo, pele, rs, (.10, .24, .95), (1, .16, .02), 1.05, 1.22, (mat('tenis', (.02, .12, .75), .5), mat('sola', (.80, .80, .84), .6))); B = N.Ator3(1.86, CHE, tempo, cinza, rs, (.95, .50, .03), (1, .5, .03), 1.12, 1., (mat('tenis2', (.035, .035, .05), .5), mat('sola2', (.40, .40, .46), .6)))
    cach = Cachecol(mat('cachecol', (.02, .12, .75), .7), (1.05, .80), .06); pd = mat('pedra', (.12, .11, .13), .9)
    pedras = [C.pedra(V((0, 0, 0)), rr.uniform(.02, .075), pd) for _ in range(34)]; orb = [(rr.uniform(0, 6.28), rr.uniform(.45, 1.9), rr.uniform(.1, 1.5), rr.uniform(.4, 1)) for _ in pedras]
    luzes = [C.luz('AREA', (0, 0, 0), (0, 0, 1), (1, 1, 1), 1, 1.2) for _ in range(4)] + [C.luz('POINT', (0, 0, 0), (0, 0, 1), (1, .3, .1), 0, .2)]
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .03; cam.data.clip_end = 200; tr, frente = Tinta('atras'), Tinta('tinta'); est = {}
    for f in range(CORTES[qual(a)], z + 1):
        pl = qual(f); rng = random.Random(f * 13 + 1); sac = lambda k: V([rng.uniform(-1, 1) * k for _ in range(3)])
        treme = {'acende': .0025 * suave(26, 40, f), 'choque': .006, 'raio': .004}.get(pl, 0)
        JH = H.por(f, f, sac(treme), rosto_heroi(f, H), (0, 0), pl in ('risco', 'estouro'))
        JB = B.por(f, f, sac(.006 if pl == 'choque' else 0), None, {'gigante': (0, 1), 'risco': (1, 1), 'pouso': (1, 1)}.get(pl, (0, 0)))
        fw = JH['Rh'] @ V((0, 1, 0))
        if f in CORTES.values():
            for p in cach.pontas: p[2] = p[3] = None
        vt = -V((fw.x, fw.y, 0)) * (.020 if pl in ('acende', 'raio', 'choque') else .008)
        vt += {'raio': V((0, 0, .004)), 'gigante': V((0, .012, .022))}.get(pl, V((0, 0, 0))) + (V((0, .02, .002)) if pl == 'pouso' and f < 182 else V((0, 0, 0)))
        vt = {'chao': V((-.020, .004, .012)), 'punho': V((.0, .03, .0))}.get(pl, vt); cach.por(f, JH['pe'], 1, vt, f)
        for o in [cach.anel] + [x for x in bpy.data.objects if x.name.startswith('cach') and x.type == 'CURVE']: ver(o, f, pl not in ('risco', 'estouro', 'olhos', 'punho'))
        cp, al, mm, ro, dof = camera_em(f, H); t = sum(v * math.exp(-(f - k) / 4) for k, v in GOLPES.items() if 0 <= f - k < 20) + {'raio': .010, 'choque': .006, 'acende': .003 * suave(28, 40, f)}.get(pl, 0)
        cp = cp + sac(t * .4); q = (al + sac(t) - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), L(ro + rng.uniform(-20, 20) * t)); mm *= 1 + sum(.16 * max(0, 1 - (f - k) / 5) for k in GOLPES if 0 <= f - k < 5)
        chave(cam, f, cp, q); cam.data.lens = mm; cam.data.keyframe_insert('lens', frame=f); est[f] = (cp.copy(), q.copy(), mm, dof, (JH['cab'] - cp).length, JH, JB)
        for i, (o, (an, r, h, v)) in enumerate(zip(pedras, orb)):
            an += f * .02 * v; sobe = (f - 44) * .018 * v if pl == 'raio' else (f - 66) * .03 * v + .3
            chave(o, f, V((math.cos(an) * r, math.sin(an) * r, min(h, sobe) + .04)), Quaternion(V((v, .4, .5)).normalized(), f * .08 + i)); ver(o, f, pl == 'raio' or (pl == 'chao' and r > .8))
    return dict(H=H, B=B, cam=cam, est=est, bg=n['Background'], luzes=luzes, tr=tr, fr=frente)

VERM, FOGO, FRIO = (1, .05, .02), (1, .32, .08), (.45, .58, 1)
def cenografia(f, M):
    """Tudo o que é de um frame só: luz, céu, foco e efeitos chapados."""
    n = qual(f); cp, q, mm, dof, dist, JH, JB = M['est'][f]; R = q.to_matrix(); dir_, cima, tras = R @ V((1, 0, 0)), R @ V((0, 1, 0)), R @ V((0, 0, 1))
    rng = random.Random(f // 2 * 101 + 7); r1 = random.Random(f * 77 + 5); T, A = M['fr'], M['tr']; T.limpa(cp); A.limpa(cp); c = JH['cab']
    liga = (f // 2) % 5 not in (1, 3)      # os raios piscam, e a luz pisca junto
    plano = lambda a: dir_ * math.cos(a) + cima * math.sin(a)
    tela = lambda x, y, d: cp - tras * d + dir_ * x * d * 10.125 / mm + cima * y * d * 18 / mm      # x, y de -1 a 1 na tela
    def luz(i, pos, alvo, cor, forca, tam):
        o = M['luzes'][i]; o.location = pos; o.rotation_euler = (V(alvo) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); o.data.color = cor; o.data.energy = forca
        if o.data.type == 'AREA': o.data.size = tam
        else: o.data.shadow_soft_size = tam
    for o in M['luzes']: o.data.energy = 0
    foco = {'risco': JB['e2'], 'gigante': JB['cab'], 'chao': JH['e1'], 'punho': JH['md']}.get(n, c); d2 = 2.2 if n in ('risco', 'gigante', 'raio', 'chao', 'pouso') else 1.2
    # ambiente, cor do contraluz, cor da frente, força do contraluz, força da frente
    if n == 'ferido': amb, rim, cf, k0, k1 = .5, FOGO, FRIO, 10, 22
    elif n == 'acende': u = suave(27, 36, f) * (.8 + .2 * math.sin(f * 2.1)); amb, rim, cf, k0, k1 = .5 - .25 * u, (1, .26 - .1 * u, .05), FRIO, 14 + 55 * u, 12
    elif n == 'raio': amb, rim, cf, k0, k1 = .32, VERM, (.8, .8, .85), 105 + 30 * liga, 75
    elif n == 'chao': amb, rim, cf, k0, k1 = .5, FOGO, FRIO, 150, 60
    elif n in ('olhos', 'punho'): amb, rim, cf, k0, k1 = .15, (1, 1, 1), (1, 1, 1), 60, 34
    elif n == 'risco': u = max([0] + [1 - (f - k) / 6 for k in (89, 96, 103) if 0 <= f - k < 6]); amb, rim, cf, k0, k1 = .35 - .2 * u, (1, .55, .18), FRIO, 80 + 700 * u, 90
    elif n == 'gigante': amb, rim, cf, k0, k1 = .55, (.5, .65, 1), (.8, .75, .9), 260, 75
    elif n == 'choque': amb, rim, cf, k0, k1 = .16, FOGO, FRIO, 26, 5
    else: amb, rim, cf, k0, k1 = .5, FOGO, FRIO, 160, 60
    M['bg'].inputs[1].default_value = amb
    luz(0, foco - tras * d2 * .9 + cima * d2 * .7 + dir_ * d2 * .5, foco, rim, k0, d2 * .5); luz(1, foco - tras * d2 * .8 - dir_ * d2 * .8 + cima * .2, foco, rim if n != 'gigante' else (1, .3, .12), k0 * .7, d2 * .4); luz(2, foco + tras * d2 * .6 + cima * d2 * .9 - dir_ * d2 * .6, foco, cf, k1, d2 * .6)
    cd = M['cam'].data; cd.dof.use_dof = bool(dof)
    if dof: cd.dof.focus_distance = max(.1, dist - .17); cd.dof.aperture_fstop = dof * .7

    if n == 'ferido':
        for i in range(9): p = random.Random(i + 3); a = p.uniform(-1, 1); y = (p.uniform(-1, 1) + f * .012 * p.uniform(.4, 1.4) + 1) % 2 - 1; T.disco(tela(a, y, p.uniform(.35, .8)), p.uniform(.008, .018), (1, .20, .04), .75)
        if f % 9 in (3, 4): A.raio(quebrado(rng, tela(.9, 1.1, 1.6), tela(.5, -1.1, 1.7), 9, .06), grossura(rng, 10, .02), VERM)
    if n == 'acende':
        u = suave(27, 36, f)
        for i in range(7): p = random.Random(i + 40); A.disco(tela(p.uniform(-.2, 1.2), p.uniform(-.9, .9), 2.6 + i * .1), p.uniform(.25, .5), (.75, .03, .02), .10 + .28 * u)
        for i in range(12): p = random.Random(i + 9); T.disco(tela(p.uniform(-1, 1), (p.uniform(-1, 1) + f * .02 + 1) % 2 - 1, p.uniform(.35, 1.3)), p.uniform(.003, .010), (1, .35, .06), .8 * (.3 + .7 * u))
        if u > .6 and liga:
            for i in range(2): T.raio(quebrado(rng, tela(rng.uniform(-1.1, -.5), rng.uniform(-1.1, -.4), .62), tela(rng.uniform(-.6, .9), -1.15, .62), 7, .025), grossura(rng, 8, .006), VERM)
    if n == 'raio':
        JJ = [JH[k] for k in ('cab', 'pe', 'e1', 'jd', 'je', 'md', 'me')]
        for i in range(11 if liga else 3):
            p = rng.choice(JJ); b = p + plano(rng.uniform(0, 6.28)) * rng.uniform(.5, 1.2) + tras * rng.uniform(-.3, .5); b.z = max(.03, b.z); m = rng.randint(6, 9)
            pt = quebrado(rng, p + tras * .1, b, m, .10); T.raio(pt, grossura(rng, m + 1, rng.uniform(.018, .042)), VERM, (1, .30, .12), .26)
            if rng.random() < .6: j = rng.randint(1, m - 2); T.raio(quebrado(rng, pt[j], pt[j] + dir_ * rng.uniform(-.5, .5) + cima * rng.uniform(-.4, .5), 5, .06), grossura(rng, 6, .016), VERM, (1, .3, .12), .2)
        if liga:
            for i in range(3): A.raio(quebrado(rng, tela(rng.uniform(-1.1, 1.1), 1.1, 2.6), tela(rng.uniform(-1.1, 1.1), rng.uniform(-.1, .6), 2.6), 8, .12), grossura(rng, 9, .035), VERM, (1, .3, .12), .25)
    if n == 'chao' or (n == 'raio' and liga):
        for i in range(2 if n == 'raio' else 4 if liga else 1):
            a = rng.uniform(0, 6.28); o = JH['f' + rng.choice('ed')]; pt = quebrado(rng, V((o.x, o.y, .03)), V((o.x + math.cos(a) * rng.uniform(.6, 1.6), o.y + abs(math.sin(a)) * rng.uniform(.4, 2.4), .03)), 9, .08)
            for x in pt: x.z = max(.02, x.z * .4)
            T.raio(pt, grossura(rng, 10, .011), VERM, (1, .6, .3), .30)
    if n == 'chao':
        for p in (JH['md'], JH['jd']): T.raio(quebrado(rng, p, p + V((rng.uniform(-.5, .3), rng.uniform(-.1, .5), rng.uniform(-.3, .4))), 7, .05), grossura(rng, 8, .010), VERM, (1, .6, .3), .3)
    if n == 'risco':      # quem corre vira luz
        for k, sx, y0, y1 in ((88, -1, .10, .42), (95, 1, .50, .02), (102, -1, -.10, .55)):
            d = f - k
            if not 0 <= d < 7: continue
            cab = min(1, (d + 1) / 2.5); rabo = max(0, (d - 2.5) / 4.5); w = .27 * (1 - d / 7.5); u = [rabo + (cab - rabo) * i / 24 for i in range(25)]
            pt = [tela(sx * (-1.5 + 3 * x), y0 + (y1 - y0) * x + .05 * math.sin(i * .5 + d), 3.1 if k == 95 else 1.9) for i, x in enumerate(u)]
            pr = lambda g, s_=0: [w * g * math.sin(math.pi * min(1, (i / 24) ** .7 * .98 + .02)) ** .5 * (1 + .35 * s_ * r1.uniform(-1, 1)) for i in range(25)]
            Z = A if k == 95 else T; Z.fita(pt, pr(3.4), (1, .16, .03), .45, True); Z.fita(pt, pr(1.35, 1), (.9, .05, .01), 1, False, .01); Z.fita(pt, pr(1.0, .6), (1, .50, .05), 1, False, .02); Z.fita(pt, pr(.62, .3), (1.6, 1.45, 1.0), 1, False, .03)
        for k in (90, 97, 104):
            d = f - k
            if not 0 <= d < 8: continue
            p = JB['cab' if k != 97 else 'e1'] + tras * .25; sp = random.Random(k)
            if d < 3: T.disco(p, .42 - .1 * d, (1, .5, .12), .8); T.disco(p, .17 - .04 * d, (2, 1.9, 1.5), 1, False)
            for i in range(22):
                a, v = sp.uniform(0, 6.28), sp.uniform(.10, .30); g = lambda t: p + plano(a) * v * (1 - math.exp(-t * .5)) * 3.2 - vz(.008 * t * t); T.fita([g(d), g(d + .5), g(d + 1.1)], [.002, .011 * (1 - d / 8), .001], (1.3, .55 + .3 * (i % 2), .18))
    if n == 'gigante':
        for i in range(16): p = random.Random(i + 60); A.disco(V((p.uniform(-5, 4), p.uniform(6, 11), p.uniform(.3, 5.5))), p.uniform(.07, .20), p.choice([(1, .55, .15), (1, .28, .06), (1, .75, .35)]), .75, i % 3 == 0)
        if liga:
            for i in range(4): p = JH[rng.choice(['cab', 'md', 'e1', 'fd', 'fe'])]; A.raio(quebrado(rng, p, p + dir_ * rng.uniform(-.7, .7) + cima * rng.uniform(-.2, .8), 7, .08), grossura(rng, 8, .024), VERM, (1, .5, .2), .3)
        if f >= 126: a = JH['cab']; b = a + (V((-1.3, 2.3, 2.9)) - a) * min(1, (f - 125) / 5); A.fita([a.lerp(b, i / 10) for i in range(11)], [.16 * (1 - i / 10) for i in range(11)], (1, .25, .05), .55, True)
    if n == 'choque':
        p = JH['md'].lerp(JB['md'], .5) + tras * .10; d = f - 132; pu = .85 + .3 * r1.random() + 1.2 * suave(148, 154, f)
        T.disco(p, .24 * pu, (1, .26, .04), .45); T.disco(p, .075 * pu, (1.3, .8, .3), .9); T.disco(p, .030 * pu, (2.4, 2.3, 2), 1, False); luz(4, p + tras * .12, c, (1, .38, .10), 14 * pu, .10)
        T.fita([p + cima * y * .5 for y in (-1, -.5, 0, .5, 1)], [.0005, .0015, .005, .0015, .0005], (1.6, 1., .5), .8)
        tt = np.linspace(0, 1, 14)
        for i in range(3 + (d > 14)):      # faixas curvas saindo do contato
            sp = random.Random((f // 3) * 9 + i); a = L((200, 150, 232, 120)[i] + sp.uniform(-14, 14)); r = sp.uniform(.5, .9); cv = sp.uniform(-.25, .25); x = [p + plano(a + cv * t) * r * t for t in tt]; w = [.0085 * math.sin(math.pi * min(1, .15 + t * .85)) for t in tt]
            T.fita(x, [y * 4 for y in w], (1, .08, .02), .6, True, .10); T.fita(x, w, (1.5, .95, .38), 1, False, .11)
        for i in range(16): sp = random.Random(i + (f // 8) * 50); a, v, t0 = sp.uniform(1.9, 5.0), sp.uniform(.04, .10), (f % 8) + sp.uniform(0, 2); g = lambda t: p + plano(a) * v * t + tras * .1; T.fita([g(t0), g(t0 + .35), g(t0 + .7)], [.0005, .005, .0005], (1.5, .8, .3))
    if n == 'pouso':
        for i in range(26):
            sp = random.Random(i + 300); t0 = sp.uniform(0, 14); d = f - 163 - t0
            if 0 < d < 34: A.disco(V((sp.uniform(-.35, .35) + sp.uniform(-.02, .02) * d, 1.4 - t0 * .085 + .006 * d, .05 + .010 * d * sp.uniform(.4, 1))), .08 + .016 * d, (.30, .27, .33), .40 * (1 - d / 34))
        if f >= 174:
            d = f - 174; p = V((-.95, 13.0, 2.6))
            if d < 3: A.disco(p - V((0, .8, 0)), 2.0 - .5 * d, (1, .5, .18), .45)
            for i in range(14): sp = random.Random(i + 700); a = sp.uniform(0, 6.28); A.disco(p + V((math.cos(a), -.4, math.sin(a))) * (1 - math.exp(-d * .16)) * sp.uniform(.8, 2.6), .5 + .03 * d, (.32, .28, .33), .55 * max(0, 1 - d / 30))
        if f >= 186:      # o sopro de alívio
            fw = JH['Rh'] @ V((0, 1, 0)); b = c + fw * .22 - vz(.09)
            for i in range(10):
                d = f - 186 - i * .8
                if d > 0: sp = random.Random(i + 900); T.disco(b + fw * .007 * d + dir_ * sp.uniform(-.012, .022) * d + vz(.0012 * d), .015 + .008 * d, (.75, .78, .9), .28 * max(0, 1 - d / 15))
        if f < 176 and liga:
            for i in range(3): p = JH[rng.choice(['cab', 'md', 'e1', 'jd'])]; T.raio(quebrado(rng, p, p + dir_ * rng.uniform(-.6, .6) + cima * rng.uniform(-.3, .6), 7, .07), grossura(rng, 8, .018), VERM, (1, .5, .2), .3)
    A.grava(); T.grava(); M['H'].rosto_em(f); M['B'].rosto_em(f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--inicio', type=int, default=0); ap.add_argument('--fim', type=int, default=FIM); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--amostras', type=int, default=40); ap.add_argument('--saida', default='_trab/stickman/prova4')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    fr = [int(x) for x in a.frames.split(',')] if a.frames else list(range(a.inicio, a.fim + 1)); t0 = time.time(); M = montar(fr); print('MONTAGEM', round(time.time() - t0), 's', flush=True)
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = a.amostras; s.render.fps = 30; s.frame_start, s.frame_end = 0, FIM; s.render.motion_blur_shutter = .5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2 * round(5.4 * a.escala), 2 * round(9.6 * a.escala), 100; s.view_settings.view_transform = 'Standard'; C.acabamento(.28)
    sem = {x + d for x in CORTES.values() for d in (0, -1)}; os.makedirs(os.path.join(RAIZ, a.saida), exist_ok=True)
    for f in fr:
        if qual(f) == 'estouro': continue      # feito em 2D na montagem
        s.render.use_motion_blur = f not in sem; s.frame_set(f); cenografia(f, M); s.render.filepath = os.path.join(RAIZ, a.saida, f'{f:05d}.png'); bpy.ops.render.render(write_still=True)
    print('FIM', round(time.time() - t0), 's', flush=True)
