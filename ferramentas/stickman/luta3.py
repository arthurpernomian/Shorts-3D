"""Vídeo 1 inteiro (história em roteiro3.py): monta e renderiza um trecho por vez, para caber na memória e rodar em paralelo.
Uso: MUSICA=royalty blender -b --factory-startup -P ferramentas/stickman/luta3.py -- --inicio 0 --fim 184 [--frames 10,40] [--escala 100] [--amostras 32] [--saida PASTA]
Os trechos devem começar e terminar em cortes de câmera (o JSON gravado em _trab/stickman/luta3_MUSICA.json traz a lista)."""
import sys, os, math, random, argparse, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C
from cena import V, Matrix, Quaternion, mat, RAIZ
from luta import chave, ver, suave, bola, osso, Cachecol
from luta2 import no, brilho, fumaca, fogo, kv, escola_em_volta, hs, d1, b1, c1, e1
import corpo as K
from corpo import Ator
import roteiro3 as S
from roteiro3 import GOLPES, DROP, D0, EPI, FIM, NOVO, h, tau, nivel, FALAS, SALTOS, CH, CEU, PAREDE, N0, O, pA, pC, pD, pE, w, esfera, altura, ALT_CEU

def fumaca_luz(nome, cor, forca):
    """Halo: cheio no meio e sumindo na borda da esfera (o contrário de brilho())."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o, mi, tr, em, lw, i, pw, oi, k = no(n, 'ShaderNodeOutputMaterial'), no(n, 'ShaderNodeMixShader'), no(n, 'ShaderNodeBsdfTransparent'), no(n, 'ShaderNodeEmission'), no(n, 'ShaderNodeLayerWeight'), no(n, 'ShaderNodeMath', operation='SUBTRACT'), no(n, 'ShaderNodeMath', operation='POWER'), no(n, 'ShaderNodeObjectInfo'), no(n, 'ShaderNodeMath', operation='MULTIPLY')
    em.inputs[0].default_value = (*cor, 1); em.inputs[1].default_value = forca; lw.inputs[0].default_value = .5; i.inputs[0].default_value = 1; pw.inputs[1].default_value = 2.2
    l.new(lw.outputs['Facing'], i.inputs[1]); l.new(i.outputs[0], pw.inputs[0]); l.new(pw.outputs[0], k.inputs[0]); l.new(oi.outputs['Alpha'], k.inputs[1]); l.new(k.outputs[0], mi.inputs[0]); l.new(tr.outputs[0], mi.inputs[1]); l.new(em.outputs[0], mi.inputs[2]); l.new(mi.outputs[0], o.inputs[0]); return m

def montar(I0, I1):
    s = bpy.context.scene; dentro = lambda f: I0 - 1 <= f <= I1 + 1; fora = lambda a, b: b < I0 - 2 or a > I1 + 2; vz = lambda z: V((0, 0, z))
    # ---------- céu, luzes ----------
    C.mundo(True); n, l = s.world.node_tree.nodes, s.world.node_tree.links; bg = n['Background']; r2 = next(x for x in n if x.type == 'VALTORGB'); r1 = no(n, 'ShaderNodeValToRGB'); l.new(r2.inputs[0].links[0].from_socket, r1.inputs[0])
    for rp, cs in ((r1, [(0, (1, .42, .1)), (.14, (.85, .2, .035)), (.36, (.28, .05, .035)), (.7, (.045, .015, .035))]), (r2, [(0, (.035, .028, .10)), (.12, (.075, .065, .23)), (.34, (.035, .04, .15)), (.7, (.006, .008, .035))])):
        e = rp.color_ramp.elements
        while len(e) > 2: e.remove(e[1])
        e[0].position, e[0].color = cs[0][0], (*cs[0][1], 1); e[1].position, e[1].color = cs[-1][0], (*cs[-1][1], 1)
        for p, c in cs[1:-1]: e.new(p).color = (*c, 1)
    mx = no(n, 'ShaderNodeMix', data_type='RGBA'); l.new(r1.outputs[0], mx.inputs[6]); l.new(r2.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], bg.inputs[0])
    for f, v in ((0, 0), (D0 + 24, 0), (D0 + 66, .8), (DROP, 1), (EPI + 176, 1), (EPI + 236, .1)): kv(mx.inputs[0], f, v)
    escuro = ((0, 1.), (184, 1.), (186, .55), (239, .5), (241, .9), (314, .8), (316, .55), (344, .55), (346, .8), (D0 + 30, .9), (D0 + 70, .35), (DROP + 2, .10), (DROP + 24, .16), (DROP + 32, .85), (h(14), .85), (h(14) + 4, .35), (h(15), .35), (h(15) + 4, .8), (h(16), .8), (h(17), .12), (h(18) - 1, .08), (h(18) + 12, .5), (h(20), .85), (h(28), .85), (h(31), .45), (h(35), .55),
              (h(36.8), .3), (h(37) + 6, .8), (h(39.5), .8), (h(40) + 1, .15), (h(41.6), .2), (h(42), .85), (h(53.9), .9), (h(55), .5), (h(57), .14), (h(58.6), .10), (h(60), .06), (h(60) + 14, .5), (h(63), .6), (EPI + 176, .6), (EPI + 236, .9), (FIM + 9, .95))
    for f, v in escuro: kv(bg.inputs[1], f, v * 1.15)
    escola_em_volta()
    def luz(args, ks):
        o = C.luz(*args)
        for f, v in ks: o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
        return o
    luz(('SUN', (-9, 3.5, 5), (0, 0, 0), (1, .50, .22), 5, .02), ((0, 5), (184, 5), (186, 3), (239, 3), (241, 4.6), (D0 + 30, 4.4), (D0 + 66, 1.2), (DROP, 0), (EPI + 180, 0), (EPI + 236, 4.2)))
    luz(('AREA', (3, -5, 4), (0, .5, .6), (.5, .5, 1), 260, 4), ((0, 260), (D0 + 66, 110), (DROP, 0)))
    noite = [(luz(('AREA', pos, (0, 0, 1), cor, 0, 4), [(DROP - 1, 0)] + [(f, f0 * v) for f, v in escuro if f >= DROP]), V(pos)) for pos, cor, f0 in (((5.9, -8.9, 6), (.55, .66, 1), 900), ((-4.1, 7.1, 6), (.30, .42, 1), 2400), ((7.9, 6.1, 4), (.55, .35, 1), 1300))]
    lh = luz(('POINT', (0, 0, 1), (0, 0, 0), (1, .30, .10), 0, .35), ((DROP - 1, 0),)); li = luz(('POINT', (0, 0, 1), (0, 0, 0), (1, .85, .65), 0, .25), ((0, 0),)); li.data.specular_factor = .15; le = luz(('POINT', (0, 0, 1), (0, 0, 0), (1, .55, .30), 0, .8), ((0, 0),))
    # ---------- personagens e câmera ----------
    her = mat('heroi', (.008, .007, .009), .42, borda=(1, .20, .06), forca_borda=1.5); bul = mat('valentao', (.13, .13, .17), .5, borda=(.50, .60, 1), forca_borda=.9); ob = mat('olho_branco', (1, 1, 1), .5, 1.8); oa = mat('olho_amarelo', (1, .66, .08), .5, 1.8); az = mat('cachecol', (.02, .12, .75), .7)
    H = Ator(1.32, S.heroi(), tau, her, ob, ('medo', 'susto', 'raiva', 'calmo'), 1.05, 1.22); cach = Cachecol(az, (1.05, .80), .06); Bs = [Ator(b['alt'], b['ks'], tau, bul, oa, b['hum']) for b in S.valentoes()]; A_, B_, C_, D_, E_ = Bs; J = lambda at, f: at.esqueleto(tau(f))
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .05; cam.data.clip_end = 200; PL = S.planos(H, Bs); corte = sorted({p[0] for p in PL[1:]}); cams = {}
    json.dump(dict(golpes=sorted(GOLPES.items()), drop=DROP, cortes=corte, saltos=sorted(SALTOS), falas=[f[:4] for f in FALAS], fim=FIM, epi=EPI, h=S.H_, musica=S.MUS, tempos=[h(n) for n in range(65)], ks={str(k): h(k) for k in (14, 16, 18, 20, 28, 30.4, 36, 38.2, 40, 47, 48.5, 49.2, 50.5, 54, 58, 60, 63.6)}), open(os.path.join(RAIZ, f'_trab/stickman/luta3_{S.MUSICA}.json'), 'w'))
    for f in range(I0 - 2, I1 + 3):
        i = max(k for k, p in enumerate(PL) if p[0] <= max(0, f)); cp, al, mm, rr = PL[i][1](max(0, f)); rng = random.Random(f * 17 + 3); tr = sum({1: .022, 2: .045, 3: .10}[g] * math.exp(-(f - k) / 4) for k, g in GOLPES.items() if 0 <= f - k < 40) + .012 * suave(h(55), h(57.5), f) * (f < h(58)) + .05 * (h(58.6) <= f < h(60))
        sac = lambda: V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * tr; cp = cp + sac() * .5; cp.z = max(.13, cp.z); q = (al + sac() - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(rr + rng.uniform(-22, 22) * tr))
        zm = sum({1: .05, 2: .10, 3: .20}[g] * max(0, 1 - (f - k) / (3 + g)) for k, g in GOLPES.items() if 0 <= f - k < 3 + g); mm *= 1 + zm; cams[f] = (cp, q, mm); chave(cam, f, cp, q); cam.data.lens = mm; cam.data.keyframe_insert('lens', frame=f)
    # ---------- barra ----------
    br = C.barra(V((0, 0, 0)), .58, .999, cam); cor_barra = bpy.data.materials['barra_cor'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']; fundo, branco = bpy.data.materials['barra_fundo'], bpy.data.materials['barra_aro']; hb = .58 * .17; txt = {}
    for o in [x for x in br.children if x.data.name.startswith('txt') and '%' in x.data.body]: bpy.data.objects.remove(o)
    for v in sorted({round(nivel(f) * 100) for f in range(I0 - 1, I1 + 2)}):
        txt[v] = [C.texto(f'{v}%', hb * .95, branco, 'RIGHT'), C.texto(f'{v}%', hb * .95, fundo, 'RIGHT', contorno=.007)]
        for o, z in zip(txt[v], (.02, .014)): o.location = (.29, hb * 1.35, z); o.parent = br
    enche = [o for o in br.children if o.data.materials[0].name in ('barra_cor', 'barra_brilho')]
    def grupo(criar):
        antes = set(bpy.data.objects); criar(); L = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new('grupo', None); bpy.context.collection.objects.link(e)
        for o in L: o.parent = e
        return e, L
    # ---------- balões de fala, presos à câmera ----------
    estilo = dict(menino=(mat('b_branco', (1, 1, 1), .5, .95), mat('b_preto', (.01, .01, .012), .5)), chefe=(mat('b_escuro', (.02, .02, .028), .5, .6), mat('b_ambar', (1, .62, .06), .5, 1.1)), heroi=(mat('b_negro', (.015, .004, .004), .5, .6), mat('b_verm', (1, .10, .03), .5, 1.15))); falas = []
    for _, tinta in estilo.values(): tinta.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; tinta.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
    for a, b, quem, frase, (px, py), tam in FALAS:
        if fora(a, b): continue
        fundo_m, tinta = estilo[quem]; linhas = frase.split('|'); tt = .112 * tam; ls = [C.texto(x, tt, tinta) for x in linhas]; bpy.context.view_layer.update(); lw = max(o.dimensions.x for o in ls) + tt * 1.1; lh_ = tt * 1.12 * len(linhas) + tt * .75
        lw = min(lw, 1.04); e = bpy.data.objects.new('fala', None); bpy.context.collection.objects.link(e); e.parent = cam; partes = list(ls)
        for i, o in enumerate(ls): o.location = (0, tt * 1.12 * ((len(linhas) - 1) / 2 - i), .03)
        ator = B_ if quem == 'chefe' else H; fm = min(max((a + b) // 2, I0), I1); cp, q, mm = cams[fm]; k = q.inverted() @ (J(ator, fm)['cab'] - cp); alvo = V((k.x / -k.z * mm / 18 - px * 9 / 16, k.y / -k.z * mm / 18 - py)) if k.z < 0 else V((0, 1)); alvo = V((alvo[0], alvo[1], 0)); d = alvo.normalized(); borda_y = lh_ / 2 * (1 if d.y > 0 else -1); bx = max(-lw * .28, min(lw * .28, alvo.x * .35)); comp = min(.17, max(.06, abs(alvo.y) - lh_ / 2 - .22)); ponta = V((bx + max(-.10, min(.10, alvo.x - bx)), borda_y + comp * (1 if d.y > 0 else -1), 0))
        for m, of, z in ((tinta, .012, -.03), (fundo_m, 0, 0)):
            r = C.retangulo(lw + 2 * of, lh_ + 2 * of, 0, m, -lw / 2 - of, z, tt * .5); partes.append(r); g = (ponta - V((bx, borda_y, 0))).normalized()
            partes.append(C.obj_malha('rabo', [V((bx - .045 - of * 1.3, borda_y * .9, z)), V((bx + .045 + of * 1.3, borda_y * .9, z)), ponta + g * of * 2.4 + vz(z)], [(0, 1, 2) if borda_y > 0 else (0, 2, 1)], m))
        for o in partes: o.parent = e; o.visible_shadow = False
        falas.append((a, b, quem, e, partes, px, py))
    # ---------- raio, rachaduras, fogo ----------
    raios = []; R = random.Random(21)
    if not fora(DROP, DROP + 20): C.R.seed(9); raios = [grupo(lambda: C.raio(V((0, .05, 1.0)), V((R.uniform(-1.3, .6), 1.2, 7.8)))) for _ in range(5)]
    rachas = []
    for i, (f, f2, p, t, rot) in enumerate(((DROP, h(28), V((0, 0, 0)), 3.0, None), (h(10) + 3, h(28), d1, 2.2, None), (h(15) + 2, h(28), b1 + V((.75, -.75, 0)), 1.5, None), (h(18), h(38), hs, 4.2, None), (h(24) + 3, h(38), pC, 1.6, None), (h(27) + 4, h(38), pE, 2.4, None), (h(40), h(48), N0, 2.2, None), (h(48.5), FIM, V((PAREDE.x, 13.27, 1.95)), 2.3, Quaternion((1, 0, 0), math.pi / 2)), (h(60), FIM, CH, 5.5, None), (EPI + 60, FIM, CH + V((0, 0, .004)), 1.3, None))):
        if fora(f, f2 + 3): continue
        C.R.seed(40 + i); rachas.append((grupo(lambda: C.rachaduras((0, 0, 0), t))[0], f, p, rot))
    fg, T1, A1, X1, Y1 = fogo('fogo', .80, 2.5, 2.3, pe=.16); tor, T2, A2, X2, Y2 = fogo('tornado', 1.5, 5.2, 2.0, giro=3.2, forca=7, base=.50, topo=.92, atras=True); col, T3, A3, _, _ = fogo('coluna', .6, 7, 1.6, giro=2, forca=26, base=.8, topo=.7, atras=False, tons=[(0, (1, .25, .06)), (.3, (1, .6, .3)), (.6, (1, .9, .75)), (.9, (1, 1, 1))])
    el1, el2 = mat('arco1', (1, .62, .55), .5, 4), mat('arco2', (1, .06, .03), .5, 2.2, alfa=.5); arcos = []
    def arco():
        a0 = R.uniform(0, 6.28); p = V((math.cos(a0) * .16, math.sin(a0) * .16, R.uniform(-.45, .65))); q = p + V((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.45, .45))); g = C.zigue(p, q, 7, .10); k = [.5, 1, 1, .9, .7, .45, .2, .05]; C.tubo(g, .009, el1, k); C.tubo(g, .022, el2, k)
    def arco_esfera():
        a = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); b = (a + V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))) * .7).normalized() * R.uniform(1.15, 1.7); g = C.zigue(a * 1.0, b, 8, .16); k = [.4, .9, 1, 1, .9, .7, .45, .2, .05]; C.tubo(g, .018, el1, k); C.tubo(g, .05, el2, k)
    C.R.seed(5)
    for _ in range(16): arcos.append(grupo(arco))
    tem_esfera = not fora(h(54), h(60) + 12); arc_e = [grupo(arco_esfera) for _ in range(14)] if tem_esfera else []
    # ---------- efeitos de impacto ----------
    est_b, est_c = mat('estrela', (1, .97, .88), .5, 1.6), mat('estrela_borda', (1, .22, .03), .5, 1.5); risco = brilho('risco2', (1, .86, .66), 3.2, True); rastro_h, rastro_h2, rastro_v = brilho('rastro_h', (1, .34, .07), 2.4, True), brilho('rastro_h2', (1, .93, .78), 2.2, True), brilho('rastro_v', (.75, .85, 1), 1.2, True)
    def malha(nome, vs, fs, m, al=None):
        o = C.obj_malha(nome, vs, fs, m)
        if al: at = o.data.attributes.new('a', 'FLOAT', 'POINT'); at.data.foreach_set('value', al)
        o.visible_shadow = False; return o
    def so_no(o, f): ver(o, f - 1, False); ver(o, f, True); ver(o, f + 1, False)
    def plano_cam(f): cp, q, _ = cams[f]; return q @ V((1, 0, 0)), q @ V((0, 1, 0)), cp
    def estrela(p, f, tam, rng):
        np_ = rng.randint(8, 11); a0 = rng.uniform(0, 6)
        if f not in cams: return
        X, Y, cp = plano_cam(f); c = p + (cp - p).normalized() * .30
        for k, m, z in ((1.28, est_c, 0), (1, est_b, .012)):
            vs = [c + (cp - p).normalized() * z]; r2 = random.Random(f * 7 + int(tam * 100))
            for i in range(np_ * 2): an = a0 + math.pi * i / np_ + r2.uniform(-.1, .1); r = tam * k * (r2.uniform(.65, 1.5) if i % 2 == 0 else r2.uniform(.28, .42)); vs.append(vs[0] + X * math.cos(an) * r + Y * math.sin(an) * r)
            so_no(malha('estrela', vs, [(0, 1 + i, 1 + (i + 1) % (2 * np_)) for i in range(2 * np_)], m), f)
    def riscos(p, f, r0, r1, nr, rng, fino=1.):
        if f not in cams: return
        X, Y, cp = plano_cam(f); c = p + (cp - p).normalized() * .22; vs, fs, al = [], [], []
        for _ in range(nr):
            an = rng.uniform(0, 6.283); d = X * math.cos(an) + Y * math.sin(an); lado = X * -math.sin(an) + Y * math.cos(an); a1_, b1_ = r0 * rng.uniform(.8, 1.3), r1 * rng.uniform(.6, 1.2); e = rng.uniform(.006, .015) * r1 * fino; i = len(vs); m_ = (a1_ * .65 + b1_ * .35)
            vs += [c + d * a1_, c + d * m_ + lado * e, c + d * b1_, c + d * m_ - lado * e]; fs += [(i, i + 1, i + 2, i + 3)]; al += [.1, 1, 0, 1]
        so_no(malha('riscos', vs, fs, risco, al), f)
    def rastro(at, membro, f, jan, larg, m, m2=None):
        for g in range(f - 1, f + 5):
            if g not in cams: continue
            t1 = min(tau(g + .4), tau(f) + .25); t0 = t1 - jan * (1 if g <= f + 1 else 1 - .22 * (g - f - 1)); ns = 18; dens = [at.esqueleto(t0 + (t1 - t0) * i / 47) for i in range(48)]; ac = np.concatenate([[0], np.cumsum([(dens[i + 1][membro] - dens[i][membro]).length for i in range(47)])]); pts = []
            for k_ in range(ns):
                x_ = float(np.interp(ac[-1] * k_ / (ns - 1), ac, np.arange(48))); i_ = min(46, int(x_)); w_ = x_ - i_; pts.append({c_: dens[i_][c_].lerp(dens[i_ + 1][c_], w_) for c_ in (membro, 'cl', 'q')})
            X, Y, cp = plano_cam(g); vis = 1 if g <= f + 1 else max(0, 1 - .28 * (g - f - 1)); L = [q_[membro] for q_ in pts]
            if (L[-1] - L[0]).length < .12: continue
            for mm_, esc, av in ((m, 1., .75), (m2, .45, 1.)):
                if mm_ is None: continue
                vs, al = [], []
                for i in range(ns):
                    u_ = i / (ns - 1); tg = L[min(ns - 1, i + 1)] - L[max(0, i - 1)]; vw = cp - L[i]; lado = tg.cross(vw); lado = lado.normalized() if lado.length > 1e-6 else Y; b = pts[i]['cl'] if membro[0] == 'm' else pts[i]['q']
                    if lado.dot(b - L[i]) < 0: lado = -lado
                    lg = larg * esc * (u_ ** .9) * (1 - u_ ** 5 * .85) * 1.25; vs += [L[i] - lado * lg * .30, L[i] + lado * lg * .25, L[i] + lado * lg]; al += [av * vis * u_ ** 1.2, av * vis * u_ * .85, 0]
                so_no(malha('rastro', vs, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(ns - 1) for k in (0, 1)], mm_, al), g)
    # onde cada golpe acerta: (frame, ator, parte, atraso) ou ponto fixo
    onde = [(8, H, 'cab', .4), (84, H, 'e2', .3), (106, H, 'e2', .3), (357, H, 'cab', 0), (384, H, 'cab', 0), (392, H, 'e2', 0), (h(4), C_, 'cab', .4), (h(4) + 5, C_, 'cab', .3), (h(5), C_, 'cab', .3), (h(5) + 5, C_, 'e1', .3), (h(6), C_, 'e2', 0), (h(7), D_, 'e1', .2), (h(7) + 5, D_, 'cab', .3), (h(8), D_, 'cab', 0), (h(9), D_, 'e2', .2), (h(10), D_, 'e2', 0), (h(12), E_, 'e2', 0), (h(13), A_, 'cab', .3), (h(13) + 5, A_, 'cab', 0), (h(14), H, 'md', 1), (h(15) + 2, B_, 'q', 0),
            (h(23), A_, 'e2', 0), (h(24), C_, 'e2', 0), (h(25), E_, 'cab', 0), (h(26), D_, 'cab', 0), (h(27), E_, 'e2', 0), (h(32), A_, 'e2', 0), (h(33), C_, 'cab', 0), (h(34), D_, 'e1', 0), (h(40), H, 'me', 0), (h(42), B_, 'e1', .2), *[(h(43 + .5 * i), B_, 'cab', .3) for i in range(7)], (h(47), B_, 'e2', 0), (h(50.5), B_, 'cab', 0), (h(52), B_, 'cab', .2), (h(52.5), B_, 'cab', .2), (h(53), B_, 'e2', 0), (h(58.6), B_, 'e2', 0)]
    contato = {f: J(at, f + df)[pt].copy() for f, at, pt, df in onde}; contato.update({h(10) + 3: V((d1.x, d1.y, .1)), h(27) + 4: V((pE.x, pE.y, .1)), h(37): (J(C_, h(37))['e2'] + J(D_, h(37))['e2']) / 2, h(48.5): PAREDE + vz(.78) - w * .25, h(60): CH + vz(.3)})
    falta = set(GOLPES) - set(contato) - {DROP, h(18)}; assert not falta, falta
    for f, p in contato.items():
        if fora(f, f + 10): continue
        g = GOLPES[f]; rng = random.Random(f); tam = {1: .17, 2: .24, 3: .34}[g] * (2.6 if f == h(60) else 1.4 if f in (h(37), h(40), h(48.5)) else .7 if f < DROP else 1)
        for k, e in enumerate((1, 1.45, 1.1) if g < 3 else (1, 1.5, 1.35, .8)): estrela(p, f + k, tam * e, rng)
        for k in range(1, 4 + g): riscos(p, f + k, tam * (.9 + .55 * k), tam * (2.0 + .9 * k), 9 + 4 * g, rng)
    M_, m_ = 'md', 'me'
    tr_h = [(m_, h(4), 1.8, .22), (M_, h(4) + 5, 1.8, .24), (m_, h(5), 2.2, .34), ('jd', h(5) + 5, 2.0, .24), ('fd', h(6), 2.6, .50), (M_, h(7), 1.8, .26), (m_, h(7) + 5, 2.0, .32), (M_, h(8), 2.6, .40), ('fd', h(9), 2.6, .52), (M_, h(10), 2.2, .50), ('fd', h(12), 2.6, .50), (m_, h(13), 1.8, .24), (M_, h(13) + 5, 2.2, .36), (M_, h(15) + 2, 2.4, .40),
            ('fd', h(23), 1.3, .50), (M_, h(24), 1.3, .50), (M_, h(25), 1.3, .42), (M_, h(26), .85, .30), (M_, h(27), 1.3, .50), (M_, h(32) - 3, 1.6, .30), (m_, h(33) - 3, 1.6, .30), (M_, h(34) - 3, 1.8, .38), (M_, h(42), 1.8, .28), *[((m_, M_)[i % 2], h(43 + .5 * i), 1.5, .24) for i in range(7)], ('fd', h(47), 2.4, .55), (M_, h(50.5), 1.1, .50), (m_, h(52), 1.6, .26), (M_, h(52.5), 1.6, .28), ('fd', h(53), 1.8, .50)]
    for mb, f, jan, lg in tr_h:
        if not fora(f, f + 5): rastro(H, mb, f, jan, lg, rastro_h, rastro_h2)
    for at, mb, f, jan, lg in ((B_, M_, 8, 1.8, .34), (A_, 'fd', 84, 2.2, .30), (E_, 'fd', 106, 2.2, .30), (B_, 'fd', 357, 1.8, .24), (B_, M_, 384, 1.8, .26), (A_, 'fd', 392, 2.2, .34), (D_, M_, h(6) + 6, 2.0, .34), (B_, M_, h(40), 2.4, .50)):
        if not fora(f, f + 5): rastro(at, mb, f, jan, lg, rastro_v)
    fa1, fa2 = mat('faisca1', (1, .80, .45), .5, 4), mat('faisca2', (1, .25, .05), .5, 4)
    def faiscas(p, f, nr, v0, vida):
        if fora(f, f + vida * 1.1 + 1): return
        R = random.Random(f * 3 + nr)
        for i in range(nr):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.5, 1))).normalized() * v0 * R.uniform(.35, 1); o = bola(fa1 if i % 3 else fa2); o.visible_shadow = False; e = R.uniform(.005, .011); T = int(vida * R.uniform(.6, 1.1)); ver(o, f - 1, False)
            for k in range(T + 1):
                t = k * (1 if k < 2 else .85); q = p + d * (t * .9 ** (t * .35)) + V((0, 0, -.0042 * t * t)); vv = d * .9 ** (t * .35) + V((0, 0, -.0084 * t))
                if q.z < .02: q.z = .02
                chave(o, f + k, q, vv.to_track_quat('Z', 'Y'), (e * (1 - k / (T + 1)), e * (1 - k / (T + 1)), max(e, vv.length * .5 * (1 - .6 * k / T)))); ver(o, f + k, True)
            ver(o, f + T + 1, False)
    for f, p in contato.items(): faiscas(p, f, {1: 8, 2: 14, 3: 24}[GOLPES[f]] if f > D0 + 20 else 4, {1: .11, 2: .16, 3: .24}[GOLPES[f]], 15)
    faiscas(V((0, 0, .3)), DROP, 46, .30, 22); faiscas(hs + vz(1.4), h(18), 60, .38, 24); faiscas(CH + vz(.6), h(60) + 1, 90, .48, 30)
    fum = fumaca('poeira', (.34, .30, .34)); pm = mat('pedra', (.16, .14, .17), .9, borda=(.5, .55, 1), forca_borda=.5)
    def alfa(o, f, v): o.color = (1, 1, 1, v); o.keyframe_insert('color', frame=f)
    def poeira(p, f, nr, r, T=26, sobe=.25, esc=1.):
        if fora(f, f + T): return
        R = random.Random(f * 5 + nr)
        for i in range(nr):
            a_ = i / nr * 6.283 + R.uniform(-.3, .3); o = bola(fum); o.visible_shadow = False; ver(o, f - 1, False); ver(o, f, True); ver(o, f + T, False); r0 = R.uniform(.16, .34) * (.6 + .25 * r) * esc; al = R.uniform(.5, .85); rot = Quaternion(V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), R.uniform(0, 6)); sb = sobe * R.uniform(.6, 1.4)
            for k in range(0, T + 1, 2): u_ = 1 - math.exp(-k / 5); chave(o, f + k, p + V((math.cos(a_) * r * u_, math.sin(a_) * r * u_, .08 + sb * u_)), rot, (r0 * (.5 + 1.5 * u_),) * 3); alfa(o, f + k, al * (1 - k / T) ** 1.3)
    def pedras(p, f, nr, v0, dy=None, tmax=.11):
        if fora(f, f + 150): return
        R = random.Random(f * 7 + nr); C.R.seed(f)
        for _ in range(nr):
            a_ = R.uniform(0, 6.283); d = V((math.cos(a_) * R.uniform(.3, 1), math.sin(a_) * R.uniform(.3, 1), R.uniform(1, 2.1))) * v0; o = C.pedra(p, R.uniform(.03, tmax), pm); ver(o, f - 1, False); ver(o, f, True); ex = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); t0 = tau(f)
            if f == h(60) and d.y < 0: d.y *= .25; d.x *= 1.3      # nada cai na frente da câmera do final
            if dy: d.y = dy * abs(d.y) - .02; d.z *= .5
            for k in range(0, 150):      # até cair: em câmera lenta demora mais
                t = tau(f + k) - t0; z = p.z + d.z * t - .0052 * t * t
                if z < 0 and t > 1: break
                chave(o, f + k, V((p.x + d.x * t, p.y + d.y * t, z + .02)), Quaternion(ex, t * .28))
    chao = lambda p: V((p.x, p.y, 0))
    for p, f, nr, r in ((V((-.2, -.2, 0)), 26, 6, .6), (V((0, 0, 0)), DROP, 16, 1.9), (V((0, 0, 0)), DROP + 28, 7, .8), (c1 + V((-2.1, 2.0, 0)), h(6) + 18, 6, .7), (d1, h(10) + 3, 16, 1.7), (hs, h(11) + 1, 8, .9), (e1 + V((-2.3, .9, 0)), h(12) + 17, 6, .7), (b1 + V((.75, -.75, 0)), h(15) + 2, 13, 1.4), (hs, h(18), 24, 3.6), (hs, h(20), 9, 1.0), (pC, h(24) + 3, 12, 1.3), (pE, h(27) + 4, 16, 1.8), (N0, h(28.3), 7, .8), (N0, h(30.5), 10, 1.5), (N0 + V((2.4, 1.1, 0)), h(37) + 11, 7, .8), (N0 + V((2.4, -1.1, 0)), h(37) + 11, 7, .8), (N0, h(40), 18, 2.4), (N0, h(49.1), 9, 1.1), (chao(PAREDE) - w, h(50.5), 10, 1.2), (S.HF, h(63.6), 9, 1.0), (CH, EPI + 60, 8, 1.0)): poeira(chao(p), f, nr, r)
    poeira(PAREDE - V((0, .1, .2)), h(48.5), 16, 1.1, 30); poeira(chao(CH), h(60), 40, 5.0, 44, .9, 1.7); poeira(chao(CH), h(60) + 5, 18, 2.4, 40, 2.4, 1.6)
    for p, f, nr, v, *kk in ((V((0, 0, 0)), DROP, 26, .085), (d1, h(10) + 3, 24, .075), (b1 + V((.75, -.75, 0)), h(15) + 2, 18, .065), (hs, h(18), 40, .12), (pC, h(24) + 3, 16, .06), (pE, h(27) + 4, 24, .075), (N0, h(40), 18, .06), (CH, h(60), 70, .14, None, .22)): pedras(chao(p), f, nr, v, *kk)
    for f in (h(32), h(33), h(34)): pedras(contato[f], f, 14, .05, None, .08)
    pedras(PAREDE + vz(.5), h(48.5), 34, .07, -1, .12)
    onda, casca = brilho('onda2', (1, .55, .30), 2.2), brilho('casca', (1, .80, .62), 3.2)
    for f, p, r, T in ((DROP, vz(.6), 5.5, 12), (h(18), hs + vz(1.6), 13, 15), (h(37), contato[h(37)], 2.2, 8), (h(40), contato[h(40)], 3.6, 10), (h(60), CH + vz(.8), 15, 18)):
        if fora(f, f + T + 1): continue
        o = bola(casca); o.visible_shadow = False; ver(o, f - 1, False)
        for k in range(T + 1): u_ = 1 - (1 - k / T) ** 2.2; chave(o, f + k, p, None, (.12 + r * u_,) * 3); alfa(o, f + k, (1 - k / T) ** 1.2); ver(o, f + k, True)
        ver(o, f + T + 1, False)
    def anel(f, p, r, T, rot=None, grosso=.05):
        if fora(f, f + T + 1): return
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=grosso, major_segments=72); o = bpy.context.object; o.data.materials.append(onda); bpy.ops.object.shade_smooth(); o.visible_shadow = False; ver(o, f - 1, False)
        for k in range(T + 1): u_ = 1 - (1 - k / T) ** 2; chave(o, f + k, p, rot, (.1 + r * u_, .1 + r * u_, 1.6 * (1 - u_) + .1)); alfa(o, f + k, 1 - k / T); ver(o, f + k, True)
        ver(o, f + T + 1, False)
    for f, p, r, T in ((DROP, vz(.05), 6, 11), (h(8), d1 + vz(.05), 1.6, 8), (h(10) + 3, d1 + vz(.05), 3.4, 10), (h(15) + 2, b1 + V((.75, -.75, .05)), 2.6, 9), (h(18), hs + vz(.06), 10, 13), (h(24) + 3, pC + vz(.05), 2.2, 8), (h(25), pE + vz(.05), 1.6, 8), (h(27) + 4, pE + vz(.05), 3.2, 10), (h(40), N0 + vz(.05), 5, 12), (h(50.5), chao(PAREDE) - w * .6 + vz(.05), 2.6, 9), (h(60), CH + vz(.06), 13, 16), (h(60) + 4, CH + vz(.5), 9, 14), (EPI + 60, CH + vz(.04), 1.5, 12)): anel(f, p, r, T)
    eixo = lambda d: V(d).to_track_quat('Z', 'Y')
    anel(h(40), contato[h(40)], 1.7, 9, eixo(w), .035); anel(h(47), contato[h(47)], 1.3, 8, eixo(w), .04); anel(h(53), contato[h(53)], 1.3, 8, eixo((1, 0, 0)), .04); anel(h(26), contato[h(26)], 1.2, 8, eixo((1, -.12, 0)), .04); anel(h(49.2), N0 + w * 1.4 + vz(1), 1.1, 8, eixo(w), .04)
    ap_ = J(B_, h(14) + 3)['e2'] - contato[h(14)]
    for n_ in range(4):
        f0 = h(14) + 2 * n_
        if fora(f0, f0 + 9): continue
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.035, major_segments=64); o = bpy.context.object; o.data.materials.append(onda); bpy.ops.object.shade_smooth(); o.visible_shadow = False; ver(o, f0 - 1, False)
        for k in range(9): chave(o, f0 + k, contato[h(14)] + ap_ * (k / 8), eixo(ap_), (.07 + .42 * k / 8,) * 2 + (.5,)); alfa(o, f0 + k, 1 - k / 8); ver(o, f0 + k, True)
        ver(o, f0 + 9, False)
    for sl in SALTOS:      # some num estalo e reaparece noutro
        if fora(sl - 2, sl + 10): continue
        a, b = J(H, sl - .5)['e1'], J(H, sl)['e1']; rng = random.Random(sl); anel(sl, a, .8, 7, None, .03); faiscas(a, sl, 12, .10, 10)
        for k in range(3): riscos(b, sl + k, .35 + .25 * k, 1.3 + .3 * k, 14, rng, .8)
    for m_r in [m for m in bpy.data.materials if m.name.split('.')[0] == 'rachadura']: b_ = m_r.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (0, 0, 0, 1); b_.inputs['Emission Color'].default_value = (1, .13, .015, 1); b_.inputs['Emission Strength'].default_value = 2.0
    for e, *_ in rachas:
        for o in e.children: o.data.bevel_depth *= .5
    # ---------- brasas, livros, mochila, pedras no ar ----------
    R = random.Random(33); C.R.seed(12); mb = mat('brasa', (1, .33, .08), .5, 3); brasas = []
    for _ in range(230): o = bola(mb); o.visible_shadow = False; brasas.append((o, V((R.uniform(-5.5, 6.5), R.uniform(-1.4, 12), 0)), R.uniform(0, 3.8), R.uniform(.004, .011), R.uniform(0, 6), R.uniform(.004, .012)))
    soltos = [(C.material_escolar((x, y, 0)), V((x, y, .03))) for x, y in ((.55, -.75), (.2, -1.0), (-.35, -.78), (.95, -.35), (-1.2, -.2), (.8, .5), (-1.1, 1.2))] + [(C.mochila((-1.30, -.30, .12), (1.35, .1, .7)), V((-1.30, -.30, .12)))]; soltos = [(o, p, o.rotation_euler.to_quaternion(), V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), R.uniform(.5, 1.1)) for o, p in soltos]
    giram = [(C.pedra((0, 0, -3), R.uniform(.05, .16), pm), R.uniform(0, 6.28), R.uniform(1.1, 2.7), R.uniform(.2, 2.9), R.uniform(.03, .07)) for _ in range(46)]
    tk = [(C.pedra((0, 0, -3), (.27, .25, .30)[i] if i < 3 else R.uniform(.10, .22), pm), 6.283 * i / 13 + .4, (1.05, 1.15, 1.0)[i] if i < 3 else R.uniform(.95, 1.9), (1.5, 1.7, 1.2)[i] if i < 3 else R.uniform(.5, 2.1), R.uniform(0, 6)) for i in range(13)] if not fora(h(30), h(38.5)) else []
    vento = [(bola(fa1), V((R.uniform(-3.5, 3.5), R.uniform(-2, 3), 0)), R.uniform(0, 9), R.uniform(.6, 1.3)) for _ in range(46)] if not fora(h(51), h(60)) else []
    fios = []
    for _ in range(9 if not fora(h(16), h(19)) else 0):
        r = R.uniform(.75, 1.5); z = R.uniform(.2, 3.2); pts = [V((math.cos(a) * r, math.sin(a) * r, z + .16 * a)) for a in np.linspace(0, R.uniform(1.6, 3.6), 14)]; o = C.tubo(pts, .022, fa1, [math.sin(math.pi * i / 13) + .02 for i in range(14)], suave=True); o.visible_shadow = False; fios.append((o, R.uniform(.16, .30)))
    let = []
    for tx, y in (('PODER', -.40), ('LIBERADO', -.505)):
        for m, of, z in ((mat('lt_sombra', (.10, 0, 0), .5, .4), .010, 0), (mat('lt', (1, .93, .88), .5, 1.1), 0, .004)): o = C.texto(tx, .116, m, contorno=of); o.parent = cam; o.data.shear = .18; let.append((o, y, z))
    if tem_esfera:
        nm = bpy.data.materials.new('nucleo'); nm.use_nodes = True; nn, nl = nm.node_tree.nodes, nm.node_tree.links; nn.clear(); no_, ne = no(nn, 'ShaderNodeOutputMaterial'), no(nn, 'ShaderNodeEmission'); nt = no(nn, 'ShaderNodeTexNoise'); nt.inputs['Scale'].default_value = 1.9; nt.inputs['Detail'].default_value = 6; nt.inputs['Distortion'].default_value = 1.6; nc = no(nn, 'ShaderNodeTexCoord'); nw = no(nn, 'ShaderNodeLayerWeight'); nw.inputs[0].default_value = .5
        na = no(nn, 'ShaderNodeMath', operation='MULTIPLY_ADD'); na.inputs[1].default_value = -.55; nr = no(nn, 'ShaderNodeValToRGB'); nl.new(nc.outputs['Object'], nt.inputs['Vector']); nl.new(nw.outputs['Facing'], na.inputs[0]); nl.new(nt.outputs[0], na.inputs[2]); nl.new(na.outputs[0], nr.inputs[0]); nl.new(nr.outputs[0], ne.inputs[0]); ne.inputs[1].default_value = 1.7; nl.new(ne.outputs[0], no_.inputs[0])
        ce = nr.color_ramp.elements; ce[0].position, ce[0].color = .05, (.55, .01, .004, 1); ce[1].position, ce[1].color = .62, (1, .95, .82, 1); ce.new(.26).color = (1, .10, .01, 1); ce.new(.44).color = (1, .48, .08, 1)
        macio = fumaca_luz('halo_macio', (1, .16, .03), 2.2); nuc, halo, halo2, feixe = bola(nm), bola(macio), bola(macio), osso(macio)
        for o in (nuc, halo, halo2, feixe): o.visible_shadow = False
        for f in range(h(54) + 8, h(57.6), 2): rng = random.Random(f); p, r = esfera(f); riscos(p, f, r * 1.5, r * 2.2 + 1.2, 22, rng, .5); riscos(p, f + 1, r * 1.3, r * 1.9 + .8, 22, rng, .5)
    # ---------- lágrimas ----------
    lag = mat('lagrima', (.45, .78, 1), .15, .9)
    for at, a, b, passo in ((H, 70, 376, 9), (B_, EPI + 106, EPI + 205, 11)):
        for i, f in enumerate(range(a, b, passo)):
            if fora(f, f + 22): continue
            j = J(at, f); p = j['cab'] + j['Rh'] @ (V(((1 if i % 2 else -1) * .38, .90, -.20)) * at.rc); o = bola(lag); o.visible_shadow = False; d = j['Rh'] @ V((0, .006, 0)); ver(o, f - 1, False); ver(o, f, True); e = .011 if at is H else .014
            for k in range(0, 22):
                t = max(0, k - 5); z = p.z - .0042 * t * t - .003 * k; morreu = z < .02; chave(o, f + k, V((p.x + d.x * t, p.y + d.y * t, max(.015, z))), None, (e, e, e * (1.3 + min(2.2, t * .22))) if not morreu else (e * 2.2, e * 2.2, e * .25))
                if morreu: break
            ver(o, f + k + 4, False)

    # ---------- tudo que muda a cada frame ----------
    ant = None; ancora = None; lt0, lt1 = DROP + 3, round(NOVO(100)); t_drop = tau(DROP)
    for f in range(max(-1, I0 - 60), I1 + 2):
        t = tau(max(0, f)); dt = 0 if ant is None else t - ant; ant = t; rng = random.Random(f * 13 + 1); poder = DROP <= f < EPI + 186
        sol = .004 * (130 <= f < D0) + .007 * suave(D0 + 40, D0 + 70, f) * (f < DROP); treme = V((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * sol if sol else None
        JH = H.por(f, t, treme) if dentro(f) else H.esqueleto(t); pe = JH['pe'].copy()
        if ancora is not None and (pe - ancora).length > .55:      # corte ou teletransporte: o cachecol vai junto, sem chicotear
            for c in cach.pontas:
                if c[2]: c[2] = [x + pe - ancora for x in c[2]]; c[3] = [x + pe - ancora for x in c[3]]
        ancora = pe; tras = JH['Rh'] @ V((0, -1, 0)); queda = V((0, 0, .012)) if h(58) <= f < h(63) else V((0, 0, -.006)) if h(52) - 6 <= f < h(54) else V((0, 0, 0))
        cach.por(f, pe, dt, (tras * .006 + V((0, 0, .0050)) + queda if poder else V((.0004, .0003, 0))), t)
        if not dentro(f): continue
        cp, q, mm = cams[f]
        for b in Bs: b.por(f, t)
        for o, p in noite: o.location = p + V((JH['q'].x, JH['q'].y, max(0, JH['q'].z - 1))); o.keyframe_insert('location', frame=f)
        # barra
        nv = nivel(f); some = (1 - suave(DROP + 22, DROP + 27, f)) if f < EPI else suave(EPI + 176, EPI + 180, f); tm = sum(max(0, 1 - abs(f - k - 1) / 5) for k in GOLPES if k < DROP) + (suave(D0 + 40, D0 + 70, f) if f < DROP + 6 else 0); perto = min(1, max(.5, (cp - JH['cab']).length / 2.5))
        pb = JH['cab'] + V((rng.uniform(-1, 1), 0, rng.uniform(-1, 1))) * .010 * tm + q @ V((0, H.rc + .05 + .08 * perto + .30 * (345 <= f < D0), .30 * perto))
        if f < 62:      # abertura: a barra fica inteira na tela, abaixo do balão do valentão
            k = q.inverted() @ (pb - cp); u = -k.z * 18 / mm; lado = max(0, .535 * u - .31 * perto); k.x = max(-lado, min(lado, k.x)); k.y = min(k.y, .585 * u - .24 * perto); pb = cp + q @ k
        chave(br, f, pb, q, (perto * max(.001, some),) * 3)
        for o in enche: chave(o, f, None, None, (max(.17, nv), 1, 1)); ver(o, f, nv > .012)
        cb = V((1, .50, .02)).lerp(V((1, .2, .01)), suave(.2, .7, nv)).lerp(V((1, .008, .012)), suave(.86, .97, nv)); kv(cor_barra, f, (*cb, 1))
        for v, L in txt.items():
            for o in L: ver(o, f, v == round(nv * 100) and some > .02)
        # falas
        for a, b, quem, e, partes, px, py in falas:
            on = a <= f < b; hf = .11 * 18 / mm
            for o in partes: ver(o, f, on)
            if on: pop = (.6, 1.12, 1.04)[f - a] if 0 < a and f - a < 3 else 1; tr = .003 if quem == 'menino' else .012 * max(0, 1 - (f - a) / 8); chave(e, f, V(((px * 9 / 16 + rng.uniform(-1, 1) * tr) * hf, (py + rng.uniform(-1, 1) * tr) * hf, -.11)), None, (hf * pop,) * 3)
        for k, (e, L) in enumerate(raios):
            for o in L: ver(o, f, DROP <= f < DROP + 18 and (f - DROP) // 3 % 5 == k)
        for e, f0, p, rot in rachas: chave(e, f, p, rot, (max(.001, suave(f0 - .5, f0 + 4, f)),) * 3)
        # fogo do menino
        ap = suave(DROP + 2, DROP + 9, f) * (1 - .45 * suave(DROP + 26, DROP + 32, f)) + .35 * sum(max(0, 1 - abs(f - k) / 6) for k, g in GOLPES.items() if g >= 2 and k > DROP + 28) + .45 * suave(h(54), h(57), f) * (1 - suave(h(58), h(60), f)) + .25 * suave(h(30.4), h(31.5), f) * (1 - suave(h(37), h(38), f)); ap *= (1 - .75 * suave(h(18) + 4, h(20), f) * (1 - suave(h(20.5), h(22), f))) * (1 - suave(EPI + 160, EPI + 188, f)); dc = cp - JH['q']; dc.z = 0; dc.normalize()
        chave(fg, f, V((JH['q'].x, JH['q'].y, JH['q'].z + .42)), None, (.80 * (.7 + .3 * min(1.3, ap)),) * 2 + (1.25 * (.55 + .5 * min(1.3, ap)),)); kv(T1, f, t * .085); kv(A1, f, ap if f >= DROP + 2 else 0); kv(X1, f, dc.x); kv(Y1, f, dc.y); ver(fg, f, f >= DROP + 2 and ap > .03)
        lh.location = JH['q'] - dc * .45 + vz(.35); lh.keyframe_insert('location', frame=f); lh.data.energy = (ap * 190 * rng.uniform(.8, 1.15) if f >= DROP else 0) + (420 * suave(h(16), h(17) + 6, f) * (1 - suave(h(18) + 2, h(19), f))); lh.data.keyframe_insert('energy', frame=f)
        ul = [k for k in contato if k <= f < k + 6] + ([DROP] if DROP <= f < DROP + 6 else []) + ([h(18)] if h(18) <= f < h(18) + 8 else []); forte = (DROP, h(18), h(60))
        if ul: k = max(ul); pl = contato.get(k, JH['e2']); li.location = pl + (cp - pl).normalized() * .45 + vz(.8 if k == h(60) else 0); li.keyframe_insert('location', frame=f)
        li.data.energy = max([{1: 35, 2: 75, 3: 170}[GOLPES[k]] * (3 if k in forte else .35 if k < DROP else 1) * math.exp(-(f - k) / (3.2 if k == h(60) else 1.6)) for k in ul] or [0]); li.data.keyframe_insert('energy', frame=f)
        # coluna e tornado
        base = V((hs.x, hs.y, 0)); tw = suave(h(16) + 4, h(17) + 3, f) * (1 - suave(h(18) + 1, h(18) + 13, f)); fim_ = suave(h(60) - .5, h(60) + 1, f) * (1 - suave(h(60) + 7, h(60) + 24, f)); cw = suave(h(16), h(16) + 2, f) * (1 - suave(h(16) + 5, h(16) + 11, f)) + suave(DROP - .5, DROP + 1, f) * (1 - suave(DROP + 3, DROP + 10, f)) + fim_; dt_ = cp - base; dt_.z = 0; dt_.normalize()
        chave(tor, f, base + vz(2.6), None, (1.5 * (.35 + .65 * tw), 1.5 * (.35 + .65 * tw), 2.6)); kv(T2, f, t * .13); kv(A2, f, tw); kv(X2, f, dt_.x * .55); kv(Y2, f, dt_.y * .55); ver(tor, f, tw > .02)
        chave(col, f, (V((0, .25, 0)) if f < DROP + 48 else base + V((0, .25, 0)) if f < h(40) else CH) + vz(3.5), None, ((1.7 if f > h(40) else .6) * max(.02, cw),) * 2 + (3.5 * (1.3 if f > h(40) else 1),)); kv(T3, f, t * .16); kv(A3, f, cw * (.5 if f > h(40) else 1)); ver(col, f, cw > .03)
        for o, v in fios: chave(o, f, base, Quaternion((0, 0, 1), t * v * 1.4), (max(.01, tw),) * 2 + (1,)); ver(o, f, tw > .1)
        for i, (e, L) in enumerate(arcos):
            on = poder and ap > .05 and random.Random(f // 2 * 31 + i).random() < (.34 if f < DROP + 28 or h(16) < f < h(20) or h(54) < f < h(60) else .14); chave(e, f, JH['e1'])
            for o in L: ver(o, f, on)
        # objetos
        tl = max(0, t - t_drop); sob = 1 - math.exp(-tl / 8); mao = J(H, 8)['pe']
        for o, p, r0, ex, at_ in soltos:
            d = V((p.x, p.y, 0)).normalized(); cai = min(1, max(0, (f - 9) / (17 * (.7 + .3 * at_)))) if f < 60 else 1; arc = mao.lerp(p, cai) + vz(1.4 * at_ * cai * (1 - cai)); chave(o, f, (arc if f < DROP else p + d * 3.2 * sob + vz(max(0, 1.5 * math.sin(min(math.pi, tl * .13))))), Quaternion(ex, min(tl, 24) * .25 + (1 - cai) * 7) @ r0); ver(o, f, f >= 9)
        lv = suave(h(16), h(18) - 2, f); ex_ = 1 + 5 * suave(h(18), h(18) + 12, f)
        for o, a_, r, z, v in giram: an = a_ + t * v; on = h(16) <= f < h(18) + 12; ver(o, f, on); chave(o, f, base + V((math.cos(an) * r * ex_, math.sin(an) * r * ex_ + .2, (z + .1 * math.sin(t * .1 + a_)) * lv * (1 + .4 * (ex_ - 1)) - .3 * (1 - lv))), Quaternion(V((math.cos(a_), math.sin(a_), .5)).normalized(), t * .07))
        for i, (o, a_, r, z, fa) in enumerate(tk):
            orb = lambda g: N0 + V((math.cos(a_ + tau(g) * .012) * r, math.sin(a_ + tau(g) * .012) * r, -.3 + (z + .3) * suave(h(30.5) + i * .5, h(31.5) + i * .5, g) + .06 * math.sin(tau(g) * .12 + fa))); p = orb(f); on = h(30.4) <= f < h(38.4)
            if i < 3:
                k = h(32 + i); on = on and f < k
                if f >= k - 4: p = orb(k - 4).lerp(contato[k], ((f - k + 4) / 4) ** 1.4)
            elif f > h(37) + 2: p.z = max(.05, p.z - .012 * (f - h(37) - 2) ** 2)
            chave(o, f, p, Quaternion(V((math.cos(fa), math.sin(fa), .4)).normalized(), t * .06)); ver(o, f, on)
        for o, p, z, v, fa, tam in brasas: chave(o, f, p + V((.2 * math.sin(t * .05 + fa), 0, (z + v * t) % 3.8)), None, (1e-4 if h(49.1) <= f < h(50.1) else tam if poder else tam * .5,) * 3)
        for o, p, z0, v in vento:
            on = h(52) - 6 <= f < h(54); chave(o, f, V((CEU.x + p.x, CEU.y + p.y, altura(f) + (z0 - v * (f - h(51))) % 9 - 4.5)), None, (.006, .006, .20 * v)); ver(o, f, on)
        if tem_esfera:
            p, r = esfera(f); on = r > .02 and f < h(60) + 2; pul = 1 + .05 * math.sin(f * 1.9)
            for o, k, al in ((nuc, 1., 1), (halo, 1.55, .75), (halo2, 2.4, .40)): chave(o, f, p, Quaternion(V((.3, .5, 1)).normalized(), f * .16), (max(.01, r * k * pul),) * 3); alfa(o, f, al); ver(o, f, on)
            for i, (e, L) in enumerate(arc_e):
                chave(e, f, p, Quaternion((0, 0, 1), f * .3 + i), (max(.01, r),) * 3)
                for o in L: ver(o, f, on and random.Random(f // 2 * 17 + i).random() < .5)
            p0, _ = esfera(h(58)); p0 = p0 + (p0 - esfera(h(60))[0]).normalized() * 7; d = p - p0; fx = h(58) < f < h(60) + 8; ver(feixe, f, fx)
            if d.length > .01: chave(feixe, f, (p + p0) / 2, d.to_track_quat('Z', 'Y'), (.95 * (1 - suave(h(60), h(60) + 8, f)) + .01,) * 2 + (d.length,)); alfa(feixe, f, .8)
            le.location = p + (cp - p).normalized() * (r + .3); le.keyframe_insert('location', frame=f); le.data.energy = 700 * r * on; le.data.keyframe_insert('energy', frame=f)
        k = (1.9 - .9 * suave(lt0, lt0 + 5, f)) * (1 - suave(lt1 - 4, lt1, f)) * 21 / mm
        for o, y, z in let: ver(o, f, lt0 <= f < lt1); chave(o, f, (rng.uniform(-1, 1) * .006 * (1 - suave(lt0 + 5, lt0 + 11, f)), (-.40 + (y + .40) * max(1, k * mm / 21)) * 21 / mm, -1.15 + z), None, (max(.001, k),) * 3)
    return corte

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--inicio', type=int, default=0); ap.add_argument('--fim', type=int, default=FIM); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--amostras', type=int, default=32); ap.add_argument('--saida', default=f'_trab/stickman/luta3_{S.MUSICA}')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; fr = [int(x) for x in a.frames.split(',')] if a.frames else list(range(a.inicio, min(a.fim, FIM) + 1))
    t0 = time.time(); corte = montar(min(fr), max(fr)); print('MONTAGEM', fr[0], fr[-1], round(time.time() - t0), 's', len(bpy.data.objects), 'objetos', flush=True)
    s.render.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = a.amostras; e.volumetric_tile_size = '4'; e.volumetric_samples = 96; e.volumetric_start = .1; e.volumetric_end = 14; e.volumetric_sample_distribution = .7; e.use_volumetric_shadows = False
    s.render.fps = 30; s.frame_start, s.frame_end = 0, FIM; s.render.motion_blur_shutter = .5; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2 * round(5.40 * a.escala), 2 * round(9.60 * a.escala), 100; s.view_settings.view_transform = 'Standard'; C.acabamento(.25)
    sem = set(corte) | {c - 1 for c in corte} | set(SALTOS) | {x - 1 for x in SALTOS}
    for f in fr: s.render.use_motion_blur = f not in sem; s.frame_set(f); s.render.filepath = os.path.join(RAIZ, a.saida, f'{f:05d}.png'); bpy.ops.render.render(write_still=True)
    print('FIM', fr[0], fr[-1], round(time.time() - t0), 's', flush=True)
