"""Aura no estilo Super Saiyajin e olhos que acendem, para os manequins.
Aura: casca de chama em volta da silhueta, com pontas que sobem, redesenhada a cada 2 frames, mais raios finos.
Uso: a cada frame, aura(t, cam, pontos_do_corpo, cor, forca, frame); olhos(ovo, c, r, cor) cria os olhos uma vez."""
import math, random
import numpy as np
import bpy
from cena import V
from tinta import quebrado, grossura

PALETA = dict(vermelho=((1, .05, .02), (1, .35, .12), (1.6, 1.25, 1.0)), branco=((.55, .72, 1), (.85, .93, 1), (1.8, 1.8, 1.8)))

def aura(T, A, cam, pts, cor, forca, f, alto=1.7, raios=True):
    """pts: pontos do corpo (cabeça, ombros, cotovelos, mãos, quadril, joelhos, pés). T fica na frente, A atrás do corpo."""
    if forca <= .01: return
    halo, meio, miolo = PALETA[cor]; rng = random.Random(f // 2 * 7919 + hash(cor) % 97); cam = V(cam); P = [V(p) for p in pts]; base = min(p.z for p in P); cx = sum((p for p in P), V((0, 0, 0))) / len(P)
    ol = (cam - cx); ol.z = 0; ol = ol.normalized() if ol.length > 1e-6 else V((0, -1, 0)); lado = V((0, 0, 1)).cross(ol).normalized()
    # 1. brilho grande e macio atrás de tudo
    A.disco(cx + V((0, 0, .05 * alto)) - ol * .25, .75 * alto * (.9 + .1 * forca), meio, .16 * forca, True)
    # 2. línguas de chama: saem da silhueta e sobem em ponta
    n = int(34 * forca)
    for i in range(n):
        p = rng.choice(P); ang = rng.uniform(0, 2 * math.pi); off = (lado * math.cos(ang) * 1.4 + V((0, 0, .25)) * math.sin(ang)) * rng.uniform(.06, .17) * alto - ol * .05
        raiz = p + off; L = rng.uniform(.18, .55) * alto * (.6 + .4 * forca) * (1.2 if p.z > cx.z else .8); curva = rng.uniform(-.25, .25); pts_ = []
        for k in range(9):
            t = k / 8; pts_.append(raiz + V((0, 0, L * t)) + lado * (curva * L * t * t + .03 * alto * math.sin(t * 7 + f * .9 + i)))
        w = [(.05 * alto * (1 - t) ** 1.6 + .002) * (.7 + .6 * forca) * min(1, t * 4 + .3) for t in np.linspace(0, 1, 9)]; frente = rng.random() < .18; Z = T if frente else A; atras = .0 if frente else -.30
        Z.fita(pts_, [x * 2.6 for x in w], halo, .16 if frente else .32, True, atras); Z.fita(pts_, [x * 1.2 for x in w], meio, .22 if frente else .42, True, atras + .01); Z.fita(pts_, [x * .35 for x in w], miolo, .30 if frente else .60, False, atras + .02)
    # 3. contorno: uma casca macia que segue o corpo
    for p in P: A.disco(p - ol * .12, .24 * alto * (.8 + .2 * forca), halo, .30 * forca, True); A.disco(p - ol * .10, .12 * alto, meio, .22 * forca, True)
    # 4. raios finos de Super Saiyajin 2
    if raios and forca > .5 and (f // 2) % 3 != 1:
        for _ in range(3):
            a = rng.choice(P); b = a + lado * rng.uniform(-.35, .35) * alto + V((0, 0, rng.uniform(-.2, .35) * alto)); pt = quebrado(rng, a, b, 7, .05 * alto); T.raio(pt, grossura(rng, 8, .010 * alto), halo, miolo, .35, preto=0)

def olhos(ovo, c, r, cor, nome='olhos'):
    """Duas fendas em amêndoa coladas na frente do ovo, na mesma malha dele, com material próprio. Devolve o material: anima-se Emission Strength."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, e = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*(PALETA[cor][0] if cor == 'branco' else PALETA[cor][1]), 1); e.inputs[1].default_value = 0.; l.new(e.outputs[0], o.inputs[0])      # no corpo branco, o olho é azul-gelo para aparecer
    me = ovo.data; me.materials.append(m); k = len(me.materials) - 1; import bmesh; bm = bmesh.new(); bm.from_mesh(me)
    def sup(x, z): y = math.sqrt(max(.01, 1 - x * x - z * z)); return V((c[0] + x * r[0] * 1.022, c[1] - y * r[1] * 1.022, c[2] + z * r[2] * 1.022))
    for s in (-1, 1):
        cen = bm.verts.new(sup(s * .36, .06)); anel = []
        for j in range(28):
            a = 2 * math.pi * j / 28; x = s * .36 + .24 * math.cos(a); z = .06 + .085 * math.sin(a) * (1.2 if math.sin(a) > 0 else .75) - .06 * (s * (x - s * .36) / .24) * (math.sin(a) > 0)      # amêndoa com o canto de dentro mais baixo
            anel.append(bm.verts.new(sup(x, z)))
        for j in range(28): f = bm.faces.new((cen, anel[j], anel[(j + 1) % 28])); f.material_index = k; f.smooth = True
    bm.to_mesh(me); bm.free(); return m
