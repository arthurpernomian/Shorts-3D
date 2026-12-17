"""Efeitos chapados, de desenho, dentro da cena 3D: raio, faixa de velocidade, faísca, sopro. Refeitos a cada frame, sempre de frente para a câmera.
Uso: t = Tinta(); a cada frame t.limpa(cam); t.raio(...); t.fita(...); t.disco(...); t.grava()."""
import bpy, math
import numpy as np
from cena import V

class Tinta:
    def __init__(s, nome='tinta', forca=1.):
        m = bpy.data.materials.new(nome); m.use_nodes = True; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
        n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
        o, mi, tr, em, a = (n.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'Emission', 'Attribute'))
        a.attribute_name = 'cor'; em.inputs[1].default_value = forca
        l.new(a.outputs['Color'], em.inputs[0]); l.new(a.outputs['Alpha'], mi.inputs[0]); l.new(tr.outputs[0], mi.inputs[1]); l.new(em.outputs[0], mi.inputs[2]); l.new(mi.outputs[0], o.inputs[0])
        s.me = bpy.data.meshes.new(nome); s.me.materials.append(m); s.o = bpy.data.objects.new(nome, s.me); bpy.context.collection.objects.link(s.o); s.o.visible_shadow = False

    def limpa(s, cam): s.cam = V(cam); s.v, s.f, s.c = [], [], []

    def fita(s, pts, larg, cor, alfa=1., macio=False, perto=0.):
        """macio: transparente nas bordas (halo). perto: quanto trazer para a câmera, em metros."""
        n = len(pts); L = larg if hasattr(larg, '__len__') else [larg] * n; A = alfa if hasattr(alfa, '__len__') else [alfa] * n
        i0 = len(s.v); k = 3 if macio else 2
        for i, p in enumerate(pts):
            p = V(p); ol = (s.cam - p).normalized(); tg = V(pts[min(n - 1, i + 1)]) - V(pts[max(0, i - 1)])
            no = tg.cross(ol); no = no.normalized() if no.length > 1e-7 else V((0, 0, 1)); p = p + ol * perto
            for e in ((-1, 0, 1) if macio else (-1, 1)):
                s.v.append(p + no * e * L[i]); s.c.append((*cor, A[i] * (1 - abs(e)) if macio else A[i]))
        for i in range(n - 1):
            for j in range(k - 1): a = i0 + i * k + j; s.f.append((a, a + 1, a + k + 1, a + k))

    def disco(s, p, r, cor, alfa=1., macio=True, perto=0., n=28):
        p = V(p); ol = (s.cam - p).normalized(); x = ol.cross(V((0, 0, 1))).normalized(); y = x.cross(ol); p = p + ol * perto
        i0 = len(s.v); s.v.append(p); s.c.append((*cor, alfa))
        for a, al in ((.55, .45 if macio else 1), (1, 0 if macio else 1)):
            for i in range(n):
                w = 2 * math.pi * i / n; s.v.append(p + (x * math.cos(w) + y * math.sin(w)) * a * r); s.c.append((*cor, alfa * al))
        s.f += [(i0, i0 + 1 + i, i0 + 1 + (i + 1) % n) for i in range(n)]
        s.f += [(i0 + 1 + i, i0 + 1 + n + i, i0 + 1 + n + (i + 1) % n, i0 + 1 + (i + 1) % n) for i in range(n)]

    def raio(s, pts, w, cor=(1, .03, .015), miolo=(1, .55, .25), halo=.30, preto=1.9, perto=0.):
        """Halo, contorno preto, cor e miolo. w por ponto: onde é fino sobra só o contorno preto."""
        s.fita(pts, [.015 + x * 5 for x in w], cor, halo, True, perto)
        if preto: s.fita(pts, [.004 + x * preto for x in w], (.004, .001, .002), 1, False, perto + .004)
        s.fita(pts, w, cor, 1, False, perto + .008); s.fita(pts, [x * .38 for x in w], miolo, 1, False, perto + .012)

    def grava(s):
        s.me.clear_geometry(); s.me.from_pydata([tuple(v) for v in s.v], [], s.f)
        if s.v:
            a = s.me.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(s.c, np.float32).ravel())
        s.me.update()

def quebrado(rng, a, b, n, amp):
    """Linha em ângulos secos de a até b."""
    a, b = V(a), V(b); P = [a]
    for i in range(1, n): P.append(a.lerp(b, (i + rng.uniform(-.3, .3)) / n) + V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * amp)
    return P + [b]

def grossura(rng, n, w):
    """Grosso em um ou dois trechos, fio preto no resto."""
    c = [rng.uniform(0, 1) for _ in range(2)]
    return [w * max(0, max(math.exp(-((i / (n - 1) - x) / .16) ** 2) for x in c) - .12) * (1 if rng.random() > .15 else .4) for i in range(n)]
