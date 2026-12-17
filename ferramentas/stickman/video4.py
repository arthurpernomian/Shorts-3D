"""Vídeo 2 do stickman: monta e renderiza um trecho. Coreografia em roteiro4.py, boneco em corpo3.py, efeitos em tinta.py.
Uso: MUSICA=revenge blender -b --factory-startup -P ferramentas/stickman/video4.py -- [--inicio 0 --fim 382] [--frames 10,40] [--escala 100] [--amostras 40] [--saida PASTA]
Um trecho deve começar em corte. Grava _trab/stickman/video4.json (cortes, golpes, falas, barra), lido por letreiros4.py e final4.py."""
import sys, os, math, random, argparse, time, json
os.environ.setdefault('MUSICA', 'revenge'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C, corpo3 as N, roteiro4 as S
from cena import V, Matrix, Quaternion, mat, RAIZ
from corpo3 import ROSTOS, mistura
from luta import chave, ver, suave, Cachecol
from luta2 import escola_em_volta
from tinta import Tinta, quebrado, grossura
PL, FIM = S.PLANOS, S.FIM; L, vz = math.radians, lambda z: V((0, 0, z))
def plano_em(f): return [p for p in PL if p['a'] <= max(0, f)][-1]
def val(x, t): return x(t) if callable(x) else x

def chaves(quem):
    r = []
    for p in PL:
        ks = [(k[0] + p['a'], k[1], k[2], k[3], k[5] if len(k) > 5 else 0, k[6] if len(k) > 6 else 0, k[4]) for k in p[quem]]; fim = p['b'] - .02
        ks = [k for k in ks if k[0] < fim]; r += ks + [(fim, *ks[-1][1:])]
    return r
VERM, AZUL = (.62, .80, 1), (1, .03, .015); M_V, M_A = (1.6, 1.6, 1.6), (1, .42, .16)      # VERM: raio da Constância (branco). AZUL: raio da Motivação (vermelho)
PAL = dict(fogo=((.45, .66, 1), (.10, .20, .50), (.66, .84, 1), (1.7, 1.7, 1.7)), azul=((1, .07, .02), (.70, .01, .01), (1, .20, .05), (1.6, 1.15, .75)))      # fogo: faixa da Constância. azul: faixa da Motivação
CEU_N = [(0, (.10, .05, .14)), (.12, (.06, .05, .17)), (.34, (.025, .03, .11)), (.7, (.004, .005, .022))]; CEU_M = [(0, (1, .46, .14)), (.12, (.80, .24, .10)), (.34, (.28, .12, .20)), (.7, (.05, .05, .16))]

def montar(fr):
    a, z = min(fr) - 1, max(fr) + 1; C.mundo(True); n = bpy.context.scene.world.node_tree.nodes; rp = next(x for x in n if x.type == 'VALTORGB'); el = sorted(rp.color_ramp.elements, key=lambda q: q.position)
    for x, (p, c) in zip(el, CEU_N): x.position = p
    escola_em_volta(); rr = random.Random(8); tempo = lambda f: f
    pele, cinza, rs = N.mat_pele('heroi', (.011, .010, .013), (.60, .78, 1), 1.0), N.mat_pele('motivacao', (.30, .018, .014), (1, .30, .12), .9), N.mat_rosto('rosto', 1.2)
    H = N.Ator3(1.52, chaves('her'), tempo, pele, rs, (.10, .24, .95), (.45, .72, 1), 1.05, 1.12, (mat('tenis', (.02, .12, .75), .5), mat('sola', (.80, .80, .84), .6)))
    B = N.Ator3(1.70, chaves('che'), tempo, cinza, rs, (.95, .50, .03), (1, .30, .03), 1.10, 1.06, (mat('tenis2', (.05, .012, .012), .5), mat('sola2', (.85, .60, .50), .6))); B.rosto.claro = np.array([1.6, .95, .15]); H.rosto.claro = np.array([1.35, 1.5, 1.6])
    lim = {p['a'] for p in PL} | {p['a'] + s_ for p in PL for s_ in p.get('saltos', ())}; H.c, B.c = N.CurvaPlano(H.c, lim), N.CurvaPlano(B.c, lim)
    cach = Cachecol(mat('cachecol', (.02, .12, .75), .7), (1.05, .80), .06); cob = [cach.anel] + [x for x in bpy.data.objects if x.name.startswith('cach') and x.type == 'CURVE']; pd = mat('pedra', (.12, .11, .13), .9)
    pedras = [C.pedra(V((0, 0, 0)), rr.uniform(.02, .075), pd) for _ in range(34)]; orb = [(rr.uniform(0, 6.28), rr.uniform(.45, 1.9), rr.uniform(.1, 1.5), rr.uniform(.4, 1)) for _ in pedras]
    luzes = [C.luz('AREA', (0, 0, 0), (0, 0, 1), (1, 1, 1), 1, 1.2) for _ in range(3)] + [C.luz('POINT', (0, 0, 0), (0, 0, 1), (1, .3, .1), 0, .2)]
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .03; cam.data.clip_end = 200; tr, frente = Tinta('atras'), Tinta('tinta'); est = {}; cortes = {p['a'] for p in PL}; saltos = {p['a'] + s for p in PL for s in p.get('saltos', ())}
    for f in range(plano_em(a)['a'], z + 1):
        p = plano_em(f); t = f - p['a']; rng = random.Random(f * 13 + 1); sac = lambda k: V([rng.uniform(-1, 1) * k for _ in range(3)]); nome = p['nome']
        sh, sb = bool(val(p.get('some_h', False), t)) or p['her'][0][2] == S.FORA and len(p['her']) == 1, bool(val(p.get('some_b', False), t)) or p['che'][0][2] == S.FORA and len(p['che']) == 1
        tre = {'cara': .003, 'acende': .0025, 'choque': .006, 'choque2': .006, 'raio': .004, 'furia': .005, 'mao': .002}.get(nome, 0)
        JH = H.por(f, f, sac(tre), rosto_h(p, t, f, H), val(p.get('maos_h', (0, 0)), t), sh); JB = B.por(f, f, sac(tre), rosto_b(p, t, f, B), val(p.get('maos_b', (0, 0)), t), sb)
        fw = JH['Rh'] @ V((0, 1, 0))
        if f in cortes:
            for x in cach.pontas: x[2] = x[3] = None
        vt = -V((fw.x, fw.y, 0)) * (.0095 if nome in ('raio', 'choque', 'corrida', 'cometa') else .0048 if nome in ('cara', 'frente', 'acende') else .0030) + V((.6 * math.sin(f * .31), math.sin(f * .37 + 1), .8 * math.sin(f * .47))) * .0028 + {'raio': V((0, 0, .004)), 'gigante': V((0, .012, .022)), 'chao': V((-.02, .02, .012)), 'marreta': V((0, 0, .010)), 'sopra': V((.012, .010, .006))}.get(nome, V((0, 0, 0)))
        cach.por(f, JH['pe'], 1, vt, f)
        for o in cob: ver(o, f, not sh and nome not in ('olhos', 'punho', 'mao', 'olho2', 'neg2'))
        u = t / max(1, p['b'] - p['a'] - 1); cp, al, mm, ro, dof = p['cam'](u, f, JH, JB); forte = [(p['a'] + g[0], g[-1]) for g in p.get('golpes', [])] + [(p['a'] + g[0], g[-1]) for g in p.get('batidas', [])]
        tm = sum({1: .035, 2: .06, 3: .12}[g] * math.exp(-(f - k) / 4) for k, g in forte if 0 <= f - k < 20) + sum(v * math.exp(-(t - k) / 4) for k, v in p.get('tremor', {}).items() if 0 <= t - k < 20) + tre
        zm = sum({1: .06, 2: .11, 3: .20}[g] * max(0, 1 - (f - k) / 5) for k, g in forte if 0 <= f - k < 5); cp = cp + sac(tm * .4); cp.z = max(.10, cp.z); q = (al + sac(tm) - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), L(ro + rng.uniform(-20, 20) * tm)); mm *= 1 + zm
        chave(cam, f, cp, q); cam.data.lens = mm; cam.data.keyframe_insert('lens', frame=f); est[f] = (cp.copy(), q.copy(), mm, dof, JH, JB)
        for i, (o, (an, r, h, v)) in enumerate(zip(pedras, orb)):
            an += f * .02 * v; k0 = p.get('pedras_sobe')
            if k0 is not None: d = t - k0; pos = V((math.cos(an) * (.3 + .12 * d * v), 1 + math.sin(an) * (.3 + .12 * d * v), max(.03, .28 * d * v - .016 * d * d))); on = d > 0
            else: pos = V((math.cos(an) * r, math.sin(an) * r, min(h, .03 * t * v + (.3 if nome in ('chao', 'frente') else 0)) + .04)); on = bool(p.get('pedras')) and (nome != 'chao' or r > .8)
            chave(o, f, pos, Quaternion(V((v, .4, .5)).normalized(), f * .08 + i)); ver(o, f, on)
    M = dict(H=H, B=B, cam=cam, est=est, bg=n['Background'], luzes=luzes, tr=tr, fr=frente, ceu=el, sem={int(x) + d for x in cortes | saltos for d in (0, -1)})
    return M

def rosto_h(p, t, f, H):
    b = dict(H.face(f)); k = val(p.get('poder', 0), t)
    if p['nome'] == 'acende':
        k = suave(5, 12, t); b = mistura(dict(ROSTOS['medo'], inc=-.05, ir=.075, ab=1.15), dict(ROSTOS['raiva'], ab=1.12, ir=.115, inc=.50, cor=.16, bo=.05), k); b.update(fg=k, mk=suave(7, 21, t), ox=.25); b['ir'] *= 1 + .06 * math.sin(f * 2.3); return b
    if p['nome'] == 'olho2': b['ir'] = b['ir'] * (1.12 + .05 * math.sin(f * 2.1))
    b.update(fg=k, mk=k); return b
def rosto_b(p, t, f, B): b = dict(B.face(f)); k = val(p.get('poder_b', 0), t); b.update(fg=k, mk=k); return b

def cenografia(f, M):
    p = plano_em(f); t = f - p['a']; nome = p['nome']; fx = p.get('fx', []); cp, q, mm, dof, JH, JB = M['est'][f]; R = q.to_matrix(); dir_, cima, tras = R @ V((1, 0, 0)), R @ V((0, 1, 0)), R @ V((0, 0, 1))
    rng = random.Random(f // 2 * 101 + 7); r1 = random.Random(f * 77 + 5); T, A = M['fr'], M['tr']; T.limpa(cp); A.limpa(cp); liga = (f // 2) % 5 not in (1, 3); plano = lambda a: dir_ * math.cos(a) + cima * math.sin(a)
    tela = lambda x, y, d: cp - tras * d + dir_ * x * d * 10.125 / mm + cima * y * d * 18 / mm
    # ---------- luz e céu ----------
    c = p.get('ceu', 0.)
    for e, (_, a), (_, b) in zip(M['ceu'], CEU_N, CEU_M): e.color = (*[x + (y - x) * c for x, y in zip(a, b)], 1)
    def luz(i, pos, alvo, cor, forca, tam):
        o = M['luzes'][i]; o.location = pos; o.rotation_euler = (V(alvo) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); o.data.color = cor; o.data.energy = forca; setattr(o.data, 'size' if o.data.type == 'AREA' else 'shadow_soft_size', tam)
    M['luzes'][3].data.energy = 0; lz = p['luz']; foco = dict(B=JB['cab'], md=JH['md']).get(p.get('foco'), JH['cab'])
    if p.get('foco') is None and abs(JH['cab'].z - JB['cab'].z) < 3: foco = (JH['e2'] + JB['e2']) / 2 if lz is S.LADOS or p.get('lados') or nome in ('cima', 'fim') else foco
    if lz == 'acende': u = suave(5, 14, t) * (.85 + .15 * math.sin(f * 1.1)) if nome == 'acende' else suave(6, 12, t); lz = (.5 - .25 * u, S.VERM, S.VERM, S.FRIO, 14 + 50 * u, 12, 1.2)
    elif lz == 'risco': u = max([0] + [1 - (t - k) / 6 for k in (1, 8, 15) if 0 <= t - k < 6]); lz = (.35 - .2 * u, S.VERM, S.VERM, S.FRIO, 80 + 600 * u, 90, 2.2)
    amb, c0, c1, c2, k0, k1, d = lz; M['bg'].inputs[1].default_value = amb; imp = [(p['a'] + g[0], g) for g in p.get('golpes', [])]
    if p.get('lados') or lz is S.LADOS: luz(0, foco + dir_ * d * 1.1 - tras * d * .45 + cima * d * .5, foco, c0, k0, d * .5); luz(1, foco - dir_ * d * 1.1 - tras * d * .45 + cima * d * .5, foco, c1, k0, d * .5)
    else: luz(0, foco - tras * d * .9 + cima * d * .7 + dir_ * d * .5, foco, c0, k0, d * .5); luz(1, foco - tras * d * .8 - dir_ * d * .8 + cima * .2, foco, c1, k0 * .7, d * .4)
    luz(2, foco + tras * d * .6 + cima * d * .9 - dir_ * d * .6, foco, c2, k1, d * .6)
    cd = M['cam'].data; cd.dof.use_dof = bool(dof)
    if dof: cd.dof.focus_distance = max(.1, (foco - cp).length - (.17 if p.get('foco') != 'md' else .03)); cd.dof.aperture_fstop = dof * .7

    # ---------- peças ----------
    def corpo_raio(J, cor, miolo, n, w, alc, Z=T):
        for _ in range(n):
            a = J[rng.choice(('cab', 'pe', 'e1', 'jd', 'je', 'md', 'me'))]; b = a + plano(rng.uniform(0, 6.28)) * rng.uniform(.4, 1) * alc + tras * rng.uniform(-.3, .4); m = rng.randint(6, 9); pt = quebrado(rng, a + tras * .1, b, m, .09 * alc); Z.raio(pt, grossura(rng, m + 1, rng.uniform(.4, 1) * w), cor, miolo, .26)
    def chao_raio(J, cor, miolo, n):
        for _ in range(n):
            o = J['f' + rng.choice('ed')]; a = rng.uniform(0, 6.28); pt = quebrado(rng, V((o.x, o.y, .03)), V((o.x + math.cos(a) * rng.uniform(.6, 1.6), o.y + math.sin(a) * rng.uniform(.4, 1.6), .03)), 9, .08)
            for x in pt: x.z = max(.02, x.z * .4)
            T.raio(pt, grossura(rng, 10, .012), cor, miolo, .28)
    def faisca(x, d_, g, sem, pal, desl=.25):
        if not 0 <= d_ < 9: return
        hal, _, mei, mio = PAL[pal]; sp = random.Random(sem); x = x + tras * desl; e = {1: .6, 2: .85, 3: 1.25}[g]
        if d_ < 3: T.disco(x, (.40 - .09 * d_) * e, mei, .70); T.disco(x, (.13 - .03 * d_) * e, mio, 1, False)
        if d_ < 4 and g > 1:      # estrela chapada, um desenho por frame
            r2 = random.Random(sem + int(d_))
            for i in range(9): a = i * .698 + r2.uniform(-.25, .25); l_ = r2.uniform(.3, .75) * e * (1 + .25 * d_); T.fita([x + plano(a) * .06, x + plano(a) * l_ * .5, x + plano(a) * l_], [.004, .030 * e * (1 - d_ / 4.5), .0005], mio, 1, False, .02)
        for i in range(int(12 + 8 * g)):
            a, v = sp.uniform(0, 6.28), sp.uniform(.08, .26) * e; pos = lambda k: x + plano(a) * v * (1 - math.exp(-k * .5)) * 3.2 - vz(.008 * k * k); T.fita([pos(d_), pos(d_ + .5), pos(d_ + 1.1)], [.002, .011 * (1 - d_ / 9), .001], mio if i % 2 else mei)
    def rastro(quem, membro, t0, pal):
        d_ = t - t0
        if not -1.6 <= d_ <= 4: return
        at = M['H'] if quem == 'H' else M['B']; fim_ = min(f, p['a'] + t0 + .2); pt = [at.esqueleto(fim_ - k * .16)[membro] for k in range(13)]; pt = [x for i, x in enumerate(pt) if i == 0 or (x - pt[i - 1]).length > 1e-4]
        if len(pt) < 3: return
        al = max(0, 1 - max(0, d_) / 4.5); w = [(.075 if quem == 'H' else .10) * (1 - i / len(pt)) ** .8 for i in range(len(pt))]; hal, _, mei, mio = PAL[pal]; T.fita(pt, [x * 2.2 for x in w], hal, .45 * al, True, -.02); T.fita(pt, w, mei, .80 * al, False, -.01); T.fita(pt, [x * .45 for x in w], mio, .95 * al)
    def risco(k, sx, y0, y1, D, pal):
        d_ = t - k
        if not 0 <= d_ < 7: return
        cab = min(1, (d_ + 1) / 2.5); rabo = max(0, (d_ - 2.5) / 4.5); w = .27 * (1 - d_ / 7.5); u = [rabo + (cab - rabo) * i / 24 for i in range(25)]; Z = A if D > 2.8 else T; hal, bor, mei, mio = PAL[pal]
        pt = [tela(sx * (-1.5 + 3 * x), y0 + (y1 - y0) * x + .05 * math.sin(i * .5 + d_), D) for i, x in enumerate(u)]; pr = lambda g, s_=0: [w * g * math.sin(math.pi * min(1, (i / 24) ** .7 * .98 + .02)) ** .5 * (1 + .35 * s_ * r1.uniform(-1, 1)) for i in range(25)]
        Z.fita(pt, pr(3.4), hal, .45, True); Z.fita(pt, pr(1.35, 1), bor, 1, False, .01); Z.fita(pt, pr(1.0, .6), mei, 1, False, .02); Z.fita(pt, pr(.62, .3), mio, 1, False, .03)
    def anel(x, d_, r, pal):
        if not 0 <= d_ < 9: return
        rr_ = r * (1 - math.exp(-(d_ + .6) * .38)); pt = [V((x.x + math.cos(i / 40 * 6.2832) * rr_, x.y + math.sin(i / 40 * 6.2832) * rr_, .04)) for i in range(41)]; w = .07 * r * (1 - d_ / 9); T.fita(pt, w * 2.4, PAL[pal][0], .5 * (1 - d_ / 9), True); T.fita(pt, w * .5, PAL[pal][3], .9 * (1 - d_ / 9))

    # ---------- golpes ----------
    for k, quem, membro, g in p.get('golpes', []):
        pal = 'fogo' if quem == 'H' else 'azul'
        if p.get('poder') or quem == 'B': rastro(quem, membro, k, pal)
        faisca((M['H'] if quem == 'H' else M['B']).esqueleto(p['a'] + k)[membro], t - round(k), g, int(p['a'] + k), pal)
    for k, junta, g in p.get('batidas', []): faisca(M['B'].esqueleto(p['a'] + k)[junta], t - k, g, p['a'] + k, 'fogo')
    for x in p.get('riscos', []): risco(*x)
    for k, x, n, tam in p.get('poeira', []):
        for i in range(n):
            sp = random.Random(i + p['a'] * 3 + int(x[0] * 10)); d_ = t - k - sp.uniform(0, 3)
            if 0 < d_ < 30: a = sp.uniform(0, 6.28); r = tam * (1 - math.exp(-d_ * .14)) * sp.uniform(.5, 1.2); A.disco(V(x) + V((math.cos(a) * r, math.sin(a) * r * .6, .012 * d_ * sp.uniform(.4, 1.2) * tam)), (.10 + .014 * d_) * (.7 + .5 * tam), (.26, .24, .30), .34 * (1 - d_ / 30))

    # ---------- efeitos por nome ----------
    if 'vermelho' in fx and liga: corpo_raio(JH, VERM, M_V, 3, .022, .7)
    if 'vermelho2' in fx: corpo_raio(JH, VERM, M_V, 11 if liga else 3, .042, 1.2)
    if 'azul' in fx and liga: corpo_raio(JB, AZUL, M_A, 4, .028, .9)
    if 'azul2' in fx: corpo_raio(JB, AZUL, M_A, 10 if liga else 3, .045, 1.4)
    if 'chao_verm' in fx: chao_raio(JH, VERM, M_V, 4 if liga else 1)
    if 'chao_azul' in fx: chao_raio(JB, AZUL, M_A, 4 if liga else 1)
    for k, cor, mi in (('fundo_verm', VERM, M_V), ('fundo_azul', AZUL, M_A)):
        if k in fx and liga:
            for _ in range(3): A.raio(quebrado(rng, tela(rng.uniform(-1.1, 1.1), 1.1, 3.0), tela(rng.uniform(-1.1, 1.1), rng.uniform(-.1, .6), 3.0), 8, .12), grossura(rng, 9, .035), cor, mi, .25)
    if 'bokeh' in fx:
        for i in range(16): sp = random.Random(i + 60); A.disco(V((sp.uniform(-5, 4), sp.uniform(6, 11), sp.uniform(.3, 5.5))), sp.uniform(.07, .20), sp.choice([(1, .55, .15), (1, .28, .06), (1, .75, .35)]), .75, i % 3 == 0)
    for k, cor, n in (('brasas', (.75, .88, 1), 12), ('cinzas', (1, .20, .04), 9), ('acende', (.75, .88, 1), 12)):
        if k in fx:
            for i in range(n): sp = random.Random(i + 9); T.disco(tela(sp.uniform(-1, 1), (sp.uniform(-1, 1) + f * .016 * sp.uniform(.5, 1.4) + 1) % 2 - 1, sp.uniform(.35, 1.3)), sp.uniform(.003, .011), cor, .75)
    if 'acende' in fx:
        u = suave(5, 14, t)
        for i in range(7): sp = random.Random(i + 40); A.disco(tela(sp.uniform(-.2, 1.2), sp.uniform(-.9, .9), 2.6 + i * .1), sp.uniform(.25, .5), (.16, .30, .62), .10 + .28 * u)
        if u > .6 and liga:
            for i in range(2): T.raio(quebrado(rng, tela(rng.uniform(-1.1, -.5), rng.uniform(-1.1, -.4), .62), tela(rng.uniform(-.6, .9), -1.15, .62), 7, .025), grossura(rng, 8, .006), VERM)
    if 'vento' in fx:
        for i in range(9):
            sp = random.Random(i + f // 12 * 20); k = ((f % 12) + sp.uniform(0, 4)) / 13; x0, y0 = sp.uniform(-1.3, .6), sp.uniform(-.8, .9); pt = [tela(x0 + (k + j * .035) * 1.5, y0 + .03 * math.sin(j * .3 + i) + .06 * k, sp.uniform(1.0, 2.2)) for j in range(9)]; T.fita(pt, [.004 * math.sin(math.pi * j / 8) for j in range(9)], (.75, .78, .9), .40 * math.sin(math.pi * min(1, k)))
    if 'velocidade' in fx:
        for i in range(26): sp = random.Random(i + f * 7); y = sp.uniform(-1, 1); x = sp.uniform(-1.2, 1); l_ = sp.uniform(.3, .9); Dd = sp.choice((1.0, 4.5)); (T if Dd < 2 and abs(y - .1) > .45 else A).fita([tela(x, y, Dd), tela(x + l_ / 2, y, Dd), tela(x + l_, y, Dd)], [.0005, .0035 * Dd, .0005], (.66, .82, 1) if i % 3 else (1, 1, 1), .55)
    if 'vapor' in fx or 'vapor_tarde' in fx:
        t0 = 11 if 'vapor' in fx else 41; fw = JH['Rh'] @ V((0, 1, 0)); b = JH['cab'] + fw * .23 - vz(.125); lado = JH['Rh'] @ V((1, 0, 0))
        for i in range(14):
            d_ = t - t0 - i * .9
            if d_ > 0: sp = random.Random(i + 900); T.disco(b + fw * .012 * d_ + lado * (-.016 if i % 2 else .016) * d_ * sp.uniform(.6, 1.3) - vz(.002 * d_), .018 + .009 * d_, (.75, .78, .9), .30 * max(0, 1 - d_ / 14))
    if 'aneis' in fx:
        for k, *_ in p['golpes']: anel(V((0, 0, 0)), t - k, 1.7, 'fogo' if k != 11 else 'azul')
    if 'aneis_queda' in fx: anel(V((0, 1, 0)), t - 6, 3.4, 'fogo'); anel(V((0, 1, 0)), t - 9, 2.6, 'fogo')
    if 'contato' in fx:
        x = JH['md'].lerp(JB['md'], .5) + tras * .10; pu = .85 + .3 * r1.random() + (.5 * t / 15 if nome == 'choque2' else 0); lad = -1 if nome == 'choque2' else 1
        T.disco(x, .24 * pu, (1, .26, .04), .45); T.disco(x, .075 * pu, (1.3, .8, .3), .9); T.disco(x, .030 * pu, (2.4, 2.3, 2), 1, False); luz(3, x + tras * .12, foco, (1, .80, .62), 13 * pu, .10); tt = np.linspace(0, 1, 14)
        for i in range(4):
            sp = random.Random((f // 3) * 9 + i); a = L((200, 150, 232, 120)[i] + sp.uniform(-14, 14)); a = math.pi - a if lad < 0 else a; r = sp.uniform(.5, .9); cv = sp.uniform(-.25, .25); pt = [x + plano(a + cv * k) * r * k for k in tt]; w = [.0085 * math.sin(math.pi * min(1, .15 + k * .85)) for k in tt]; az = i % 2
            T.fita(pt, [y * 4 for y in w], (.40, .62, 1) if az else (1, .08, .02), .6, True, .10); T.fita(pt, w, (1.6, 1.6, 1.6) if az else (1.5, .95, .38), 1, False, .11)
        for i in range(16): sp = random.Random(i + (f // 8) * 50); a, v, t0 = sp.uniform(0, 6.28), sp.uniform(.04, .10), (f % 8) + sp.uniform(0, 2); g_ = lambda k: x + plano(a) * v * k + tras * .1; T.fita([g_(t0), g_(t0 + .35), g_(t0 + .7)], [.0005, .005, .0005], (1.5, .8, .3))
    if 'na_mao' in fx and t > 3:
        for _ in range(5 if liga else 2): a = JH['md']; T.raio(quebrado(rng, a + tras * .05, a + plano(rng.uniform(0, 6.28)) * rng.uniform(.12, .30), 7, .025), grossura(rng, 8, .008 * min(1.4, t / 8)), VERM, M_V, .3)
    if 'duelo' in fx:      # duas faixas de luz que se cruzam em cada colcheia
        nos = [(-.55, -.35), (.50, .05), (-.45, .30), (.55, .55), (-.10, .78), (.42, .20), (-.50, -.10), (.1, .3)]; D = 8.
        for s_, pal in ((1, 'fogo'), (-1, 'azul')):
            hal, bor, mei, mio = PAL[pal]; pt, w = [], []
            for j in range(34):
                tj = t - j * .28
                if tj < 0: break
                s0 = min(5.999, tj / 7.3631); i = int(s0); k = suave(0, 1, s0 - i); (x0, y0), (x1, y1) = nos[i], nos[i + 1]; ar = math.sin(math.pi * k) * .34 * s_ * (1 if i % 2 else -1); pt.append(tela(x0 + (x1 - x0) * k + ar * .5, y0 + (y1 - y0) * k + ar, D + s_ * .05)); w.append((.15, .7, 1)[min(2, j)] * .34 * (1 - j / 34) ** .8 * (1.1 - .5 * math.sin(math.pi * k)))
            if len(pt) > 2: T.fita(pt, [x * 3 for x in w], hal, .40, True); T.fita(pt, w, bor, 1, False, .01); T.fita(pt, [x * .72 for x in w], mei, 1, False, .02); T.fita(pt, [x * .38 for x in w], mio, 1, False, .03)
        for i in range(7): k = round(i * 7.3631); faisca(tela(*nos[i], D), (t - k), 3, 500 + i, 'fogo' if i % 2 else 'azul'); (T.disco(tela(*nos[i], D), 1.0 - .2 * (t - k), (.95, .45, .40), .45) if 0 <= t - k < 4 and i else None)
    if 'persegue' in fx:
        k = suave(-4, 20, t); a = V((-.5, 1.2, .1)); b = JB['q'] + V((-.45, 0, .9)); pt = []; w = []
        for j in range(22): u = k * (1 - j / 26); x = a.lerp(b, u); x = x + V((.30 * math.sin(u * 6), .3 * math.cos(u * 6), 0)) * (1 - u * .5); pt.append(x); w.append((.15, .7, 1)[min(2, j)] * .16 * (1 - j / 22))
        hal, bor, mei, mio = PAL['fogo']; T.fita(pt, [x * 3 for x in w], hal, .45, True); T.fita(pt, w, mei, 1, False, .02); T.fita(pt, [x * .45 for x in w], mio, 1, False, .03)
    if 'cometa' in fx:
        hal, bor, mei, mio = PAL['fogo']; h0 = JH['e2']; dv = (JH['e2'] - M['H'].esqueleto(f - 1)['e2']); dv = dv.normalized() if dv.length > .03 else V((1, 0, 0)); k = min(1, t / 4) * (1 - suave(24, 29, t) * .4); n = 22; j_ = lambda g: g * (1 + .16 * r1.uniform(-1, 1)); pt = [h0 + dv * (.70 - i * .23) + cima * .03 * math.sin(i * .8 + f) for i in range(n)]
        pr = lambda g: [j_(g * k * (.05 + .95 * (i / n) ** .55) * (1 - .30 * i / n)) for i in range(n)]; T.fita(pt, pr(2.0), hal, .50, True, -.34); T.fita(pt, pr(1.12), bor, 1, False, -.32); T.fita(pt, pr(.92), mei, 1, False, -.30); T.fita(pt, pr(.62), mio, 1, False, -.28)
        T.disco(h0 + dv * .62, .34 * k, mei, .55); T.disco(JH['md'], .16 * k, mio, .9)
        for i in range(18): sp = random.Random(i + f * 3); y = sp.uniform(-1, 1); x = sp.uniform(-1.2, 1); A.fita([tela(x, y, 5), tela(x + .4, y, 5), tela(x + .9, y, 5)], [.001, .02, .001], (.66, .82, 1), .5)
        if liga: corpo_raio(JH, VERM, M_V, 4, .03, .9); corpo_raio(JB, AZUL, M_A, 5, .03, 1.)
    A.grava(); T.grava(); M['H'].rosto_em(f); M['B'].rosto_em(f)

def dados():
    g = [(p['a'] + round(x[0]), x[-1], 'H' if x[1] == 'H' or len(x) == 3 else 'B') for p in PL for x in list(p.get('golpes', [])) + list(p.get('batidas', []))]
    json.dump(dict(fim=FIM, drop=S.DROP, planos=[(p['nome'], p['a'], p['b'], p.get('pos', '')) for p in PL], golpes=sorted(g), riscos=sorted((p['a'] + x[0], x[1], x[5]) for p in PL for x in p.get('riscos', [])), falas=S.FALAS, final=S.FINAL, nomes=S.NOMES, sem_barra=S.SEM_BARRA, motivacao=S.MOTIVACAO, constancia=S.CONSTANCIA, saltos=sorted(p['a'] + s for p in PL for s in p.get('saltos', ()))), open(os.path.join(RAIZ, '_trab/stickman/video4.json'), 'w'))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--inicio', type=int, default=0); ap.add_argument('--fim', type=int, default=FIM); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--amostras', type=int, default=40); ap.add_argument('--saida', default='_trab/stickman/video4')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); dados(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; t0 = time.time(); os.makedirs(os.path.join(RAIZ, a.saida), exist_ok=True)
    fr = [int(x) for x in a.frames.split(',')] if a.frames else list(range(a.inicio, min(a.fim, FIM) + 1)); M = montar(fr); print('MONTAGEM', fr[0], fr[-1], round(time.time() - t0), 's', flush=True)
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = a.amostras; s.render.fps = 30; s.frame_start, s.frame_end = 0, FIM; s.render.motion_blur_shutter = .5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2 * round(5.4 * a.escala), 2 * round(9.6 * a.escala), 100; s.view_settings.view_transform = 'Standard'; C.acabamento(.28)
    for f in fr:
        if plano_em(f).get('pos') == 'estouro': continue
        s.render.use_motion_blur = f not in M['sem']; s.frame_set(f); cenografia(f, M); s.render.filepath = os.path.join(RAIZ, a.saida, f'{f:05d}.png'); bpy.ops.render.render(write_still=True)
    print('FIM', fr[0], fr[-1], round(time.time() - t0), 's', flush=True)
