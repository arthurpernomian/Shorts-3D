"""Boneco polido (vídeo 2 em diante). Mesmas poses e mesmo esqueleto de corpo.py; muda o que se vê:
- corpo de uma peça só, com afinamento nos membros, preso a uma armação (sem bolas nas juntas);
- mão com dedos (punho ou aberta) e pé com forma;
- rosto com íris, pupila, brilho, pálpebras, boca e marcas de poder, tudo por números contínuos (ROSTOS).
Ator3 entra no lugar de Ator: por(f, t, treme, rosto). O rosto é uma malha recalculada por frame: chame Ator3.rosto_em(f) antes de cada render."""
import math, bisect
import numpy as np
import bpy
import cena as C
from cena import V, Matrix, Quaternion
from luta import chave, ver
import corpo as K

# ---------- malhas ----------
def capsula(vs, fs, a, b, ra, rb, achata=None, n=20, m=7):
    """Cápsula afunilada de a até b. achata = (eixo, fator)."""
    a, b = V(a), V(b); d = b - a; L = d.length; z = d.normalized() if L > 1e-6 else V((0, 0, 1)); x = z.orthogonal().normalized(); y = z.cross(x); i0 = len(vs); aneis = []
    for k in range(m + 1): t = math.pi / 2 * (k / m - 1); aneis.append((a + z * ra * math.sin(t), ra * math.cos(t)))
    for k in range(m + 1): t = math.pi / 2 * k / m; aneis.append((b + z * rb * math.sin(t), rb * math.cos(t)))
    for c, r in aneis:
        for i in range(n):
            w = 2 * math.pi * i / n; o = (x * math.cos(w) + y * math.sin(w)) * max(r, 1e-4)
            if achata: e = V(achata[0]); o -= e * o.dot(e) * (1 - achata[1])
            vs.append(c + o)
    for k in range(len(aneis) - 1):
        for i in range(n): p = i0 + k * n; j = (i + 1) % n; fs.append((p + i, p + j, p + n + j, p + n + i))
    fs.append(tuple(i0 + i for i in reversed(range(n)))); p = i0 + (len(aneis) - 1) * n; fs.append(tuple(p + i for i in range(n)))

def fundir(nome, vs, fs, voxel, alisa):
    """União sem emendas: voxel e alisamento, já aplicados."""
    o = C.obj_malha(nome, vs, fs, bpy.data.materials.get('vazio') or bpy.data.materials.new('vazio')); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = alisa; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = nome; bpy.data.objects.remove(o)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me

def mao(r, aberta, lado):
    """z segue o antebraço, y é o dorso, x é o lado do polegar (já espelhado por lado)."""
    vs, fs = [], []; c = lambda a, b, ra, rb, **k: capsula(vs, fs, [p * r * (lado if i == 0 else 1) for i, p in enumerate(a)], [p * r * (lado if i == 0 else 1) for i, p in enumerate(b)], ra * r, rb * r, **k)
    c((0, 0, -.9), (0, 0, .55), .60, .86)
    for i in range(4): x = .78 - i * .52; c((x * .55, .02, .3), (x, .10, 1.55 - .10 * abs(i - 1.2)), .50, .42)
    for i in range(4):
        x = .80 - i * .53; k = 1.62 - .10 * abs(i - 1.2); q = .34 - .03 * (i == 3)
        if aberta:
            e = (x - .25) * .28; c((x, .10, k), (x + e, -.06, k + .95), q, q * .9); c((x + e, -.06, k + .95), (x + e * 1.5, -.42, k + 1.65 - .18 * (i == 3)), q * .9, q * .72)
        else:
            c((x, .12, k), (x, -.62, k + .22), q * 1.06, q); c((x, -.62, k + .22), (x * .96, -.98, k - .45), q, q * .96); c((x * .96, -.98, k - .45), (x * .94, -.50, k - .72), q * .95, q * .9)
    if aberta: c((.60, -.05, .45), (1.38, -.30, 1.05), .46, .36); c((1.38, -.30, 1.05), (1.72, -.52, 1.62), .36, .28)
    else: c((.66, -.10, .40), (1.10, -.75, .85), .46, .38); c((1.10, -.75, .85), (.28, -1.34, 1.30), .37, .31)
    return fundir('mao', vs, fs, .085 * r, 3)

def tenis(r):
    """Duas malhas: cabedal e sola. y é a ponta do pé, z é para cima, origem no tornozelo."""
    up = V((0, 0, 1)); vs, fs = [], []; c = lambda a, b, ra, rb, k=1.: capsula(vs, fs, V(a) * r, V(b) * r, ra * r, rb * r, achata=(up, k) if k < 1 else None)
    c((0, -.42, -.10), (0, -.12, 1.0), 1.20, 1.10); c((0, -.55, -.10), (0, .6, -.05), 1.22, 1.22, .85); c((0, .6, -.10), (0, 2.05, -.28), 1.22, 1.16, .72); c((0, .1, .65), (0, 1.5, .10), .80, .70)
    cab = fundir('cabedal', vs, fs, .13 * r, 12); vs, fs = [], []
    for a, b, ra, rb in (((0, -.80, -.80), (0, .5, -.80), 1.34, 1.30), ((0, .5, -.80), (0, 2.15, -.74), 1.30, 1.30)): capsula(vs, fs, V(a) * r, V(b) * r, ra * r, rb * r, achata=(up, .27))
    for x in (-1, 1): capsula(vs, fs, V((x * .62, .72, .62)) * r, V((-x * .62, 1.02, .50)) * r, .13 * r, .13 * r); capsula(vs, fs, V((x * .62, 1.22, .40)) * r, V((-x * .62, 1.50, .26)) * r, .13 * r, .13 * r)
    return cab, fundir('sola', vs, fs, .09 * r, 2)

# ---------- rosto ----------
ROSTOS = dict(   # ab abertura, ba pálpebra de baixo, inc inclinação (raiva > 0), cor corte, ir íris, pu pupila, ox/oz olhar, bl largura da boca, ba_ab abertura da boca, bc curva, de dentes, mk marcas, fg brilho da íris
    calmo=dict(ab=.92, ba=1., inc=.10, cor=.17, ir=.135, pu=.5, bl=.16, bo=.0, bc=.02, de=0),
    medo=dict(ab=1.02, ba=1., inc=-.55, cor=.20, ir=.085, pu=.55, bl=.20, bo=.07, bc=-.05, de=1),
    susto=dict(ab=1.22, ba=1.1, inc=0, cor=.9, ir=.065, pu=.5, bl=.13, bo=.16, bc=-.01, de=0),
    raiva=dict(ab=1., ba=.86, inc=.72, cor=.07, ir=.12, pu=.42, bl=.25, bo=.075, bc=-.05, de=2),
    deboche=dict(ab=.95, ba=.8, inc=.22, cor=.02, ir=.105, pu=.5, bl=.27, bo=.07, bc=.09, de=2),
    foco=dict(ab=.95, ba=.75, inc=.42, cor=.06, ir=.145, pu=.36, bl=.12, bo=.0, bc=-.01, de=0),
    sopro=dict(ab=.9, ba=.8, inc=.30, cor=.03, ir=.13, pu=.4, bl=.07, bo=.055, bc=0, de=0),
    grito=dict(ab=1.1, ba=.9, inc=.62, cor=.12, ir=.085, pu=.4, bl=.26, bo=.20, bc=-.03, de=1),
    apagado=dict(ab=.80, ba=.8, inc=.62, cor=.06, ir=.028, pu=.5, bl=.15, bo=0, bc=-.05, de=0),
    fechado=dict(ab=.05, ba=.30, inc=.06, cor=-.16, ir=.10, pu=.4, bl=.12, bo=0, bc=.0, de=0),
    sopro_f=dict(ab=.05, ba=.30, inc=.12, cor=-.16, ir=.10, pu=.4, bl=.07, bo=.055, bc=0, de=0),
    gentil=dict(ab=.98, ba=.82, inc=-.10, cor=.17, ir=.14, pu=.52, bl=.19, bo=.0, bc=.055, de=0),
    dor=dict(ab=.35, ba=.35, inc=-.35, cor=.08, ir=.10, pu=.5, bl=.22, bo=.06, bc=-.06, de=2))
for _v in ROSTOS.values(): _v.setdefault('ox', 0); _v.setdefault('oz', 0); _v.setdefault('mk', 0); _v.setdefault('fg', 0)
def mistura(a, b, k): return {q: a[q] + (b[q] - a[q]) * k for q in a}
NA, NR = 48, 7
_rng = np.random.RandomState(5); MARCAS = []
for _s in (-1, 1):      # marcas que crescem a partir do canto do olho
    for _a, _L in ((-1.25, .55), (-.72, .62), (-.15, .50), (.45, .42)):
        p = np.array([_s * (.50 + .06 * math.cos(_a)), -.10 + .16 * math.sin(_a)]); a = _a; L = [p]
        for _ in range(9): a += _rng.uniform(-.75, .75) * (1 if len(L) % 2 else -1) * .8; p = p + np.array([_s * math.cos(a * .5 + _a * .5), math.sin(a * .5 + _a * .5)]) * _L / 9; L.append(p)
        MARCAS.append(np.array(L))

class Rosto:
    """Desenho chapado colado na cabeça, com cor por vértice."""
    def __init__(s, rc, mat_, iris=(.10, .22, .95), poder=(1, .10, .03)):
        s.rc, s.iris, s.poder = rc, np.array(iris), np.array(poder); s.claro = np.array([1.5, .72, .16]); s.fs = []; s.n = 0; s.lay = []
        for _ in range(2): [s._disco() for _ in range(5)]      # esclera, aro, íris, pupila, brilho
        [s._disco() for _ in range(3)]                          # lábio, boca, dentes
        for L in MARCAS: s._faixa(len(L))
        me = bpy.data.meshes.new('rosto'); me.from_pydata([(0, 0, 0)] * s.n, [], s.fs); me.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT'); me.materials.append(mat_); s.me = me
        s.o = bpy.data.objects.new('rosto', me); bpy.context.collection.objects.link(s.o)
    def _disco(s):
        i = s.n; s.n += 1 + NA * NR; s.fs += [(i, i + 1 + k, i + 1 + (k + 1) % NA) for k in range(NA)]
        for r in range(NR - 1):
            a = i + 1 + r * NA; s.fs += [(a + k, a + NA + k, a + NA + (k + 1) % NA, a + (k + 1) % NA) for k in range(NA)]
    def _faixa(s, n): i = s.n; s.n += 2 * n; s.fs += [(i + 2 * k, i + 2 * k + 1, i + 2 * k + 3, i + 2 * k + 2) for k in range(n - 1)]
    def por(s, p):
        P, Q = [], []; t = np.linspace(0, 2 * np.pi, NA, endpoint=False); ct, st = np.cos(t), np.sin(t); f = np.linspace(0, 1, NR + 1)[1:, None]; g = p['fg']
        def junta(x, z, cor, nivel):
            x, z = np.clip(x, -.93, .93), np.clip(z, -.93, .93); y = np.sqrt(np.maximum(.02, 1 - x * x - z * z)); P.append(np.stack([x, y, z], 1) * (1.010 + .004 * nivel) * s.rc); Q.append(np.broadcast_to(cor, (len(x), 3)) if np.ndim(cor) == 1 else cor)
        def disco(cx, cz, fx, fz): return np.r_[cx, (cx + (fx - cx) * f).ravel()], np.r_[cz, (cz + (fz - cz) * f).ravel()]
        for sg in (-1, 1):
            X0, Z0, W, H = sg * .37, .05, .225, .30; e = lambda x: np.sqrt(np.maximum(0, 1 - (x / W) ** 2))
            cima = lambda x: np.maximum(np.minimum(H * p['ab'] * e(x), p['cor'] + p['inc'] * x * sg), -H * p['ba'] * .98 * e(x)); baixo = lambda x: -H * p['ba'] * e(x)
            x = W * ct; z = np.where(st >= 0, cima(x), baixo(x)); mx, mz = x.mean(), z.mean(); X, Z = disco(mx, mz, x, z)
            som = np.clip((Z - (cima(X) - .075)) / .05, 0, 1)[:, None]; junta(X0 + X, Z0 + Z, np.array([1., 1., 1.]) * (1 - som) + np.array([.42, .40, .50]) * som, 0)     # sombra da pálpebra
            ix, iz = -sg * .035 + p['ox'] * .11, -.02 + p['oz'] * .10; r = p['ir']
            def redondo(r, cor, nv, cx=ix, cz=iz):
                X, Z = disco(cx, cz, cx + r * ct, cz + r * 1.16 * st); X = np.clip(X, -W * .995, W * .995); Z = np.minimum(np.maximum(Z, baixo(X)), cima(X)); junta(X0 + X, Z0 + Z, cor(X, Z) if callable(cor) else np.array(cor), nv)
            b = s.iris * (1 - g) + s.poder * g
            redondo(r * 1.0, b * .12, 1)
            def deg(X, Z): k = np.clip((iz + r * .25 - Z) / (r * 1.3), 0, 1)[:, None]; claro = (b * .75 + .42) * (1 - g) + s.claro * g; return b * (.35 + .15 * g) * (1 - k) + claro * k
            redondo(r * .82, deg, 2); redondo(r * p['pu'], (.004, .004, .008) if g < .6 else tuple(b * .10), 3); redondo(max(.010, r * .24), (1.5, 1.5, 1.5), 4, ix - r * .34, iz + r * .46)
        # boca
        w, a, c = p['bl'], p['bo'], p['bc']; z0 = -.47; x = w * ct; cu = c * ((x / w) ** 2 - .35) * 2.2; ee = np.sqrt(np.maximum(0, 1 - (x / w) ** 2)) ** .7; al = a + .008
        sup, inf = cu + al * .55 * ee, cu - al * ee; q = np.where(st >= 0, sup, inf); X, Z = disco(0, q.mean(), x * 1.10 + .012 * ct, q + .020 * np.where(st >= 0, 1, -1)); junta(X, z0 + Z, np.array([.20, .16, .18]) if a < .02 else np.array([.30, .20, .22]), 0)
        X, Z = disco(0, q.mean(), x, q); junta(X, z0 + Z, np.array([.20, .16, .18]) if a < .02 else np.array([.16, .008, .016]), 1)
        d = np.clip(p['de'], 0, 2); base = np.where(st >= 0, sup, sup - (sup - inf) * min(1, .36 * d + .22 * max(0, d - 1)) * (d > 0)) if a >= .02 else sup; X, Z = disco(0, base.mean() if a >= .02 else q.mean(), x * .94, base if a >= .02 else q)
        dente = np.ones((len(X), 3)) * .92
        if d > 1: dente[np.abs((X / w * 3.5 + .5) % 1 - .5) < .07] = .35
        junta(X, z0 + Z, dente if a >= .02 and d > 0 else np.array([.16, .008, .016]) if a >= .02 else np.array([.20, .16, .18]), 2)
        for L in MARCAS:      # cresce do olho para fora
            n = len(L); u = np.clip(p['mk'] * (n - 1), 0, n - 1); M = np.array([L[min(n - 1, int(min(k, u)))] + (L[min(n - 1, int(min(k, u)) + 1)] - L[min(n - 1, int(min(k, u)))]) * (min(k, u) % 1) for k in range(n)])
            tg = np.gradient(L, axis=0); nn = np.stack([-tg[:, 1], tg[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; e = np.array([.017 * max(0, 1 - k / max(.01, u + .4)) for k in range(n)])[:, None] if p['mk'] > .01 else np.zeros((n, 1))
            B = np.stack([M + nn * e, M - nn * e], 1).reshape(-1, 2); junta(B[:, 0], B[:, 1], s.poder * 1.7 + .12, -1)
        P, Q = np.concatenate(P), np.concatenate(Q); s.me.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.me.color_attributes['cor'].data.foreach_set('color', np.c_[Q, np.ones(len(Q))].astype(np.float32).ravel()); s.me.update()

def mat_rosto(nome, forca):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, e, a = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeEmission'), n.new('ShaderNodeAttribute'); a.attribute_name = 'cor'; e.inputs[1].default_value = forca
    l.new(a.outputs['Color'], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); return m

def mat_pele(nome, cor, borda, forca, rug=.36):
    """Pele acetinada: borda de luz colorida, verniz leve e um degradê bem fraco. Object Info > Color liga a borda de poder."""
    m = C.mat(nome, cor, rug, borda=borda, forca_borda=forca); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .22; b.inputs['Specular IOR Level'].default_value = .55; return m

# ---------- ator ----------
SEG = [('tronco0', 'q', 'e1', None), ('tronco1', 'e1', 'e2', 'tronco0'), ('tronco2', 'e2', 'pe', 'tronco1')]
for _k in 'ed': SEG += [('br' + _k, 'o' + _k, 'c' + _k, 'tronco2'), ('an' + _k, 'c' + _k, 'm' + _k, 'br' + _k), ('cx' + _k, 'h' + _k, 'j' + _k, 'tronco0'), ('pn' + _k, 'j' + _k, 'f' + _k, 'cx' + _k), ('pe' + _k, 'f' + _k, 'b' + _k, 'pn' + _k)]

class CurvaPlano:
    """Curva que não enxerga o plano vizinho: o adianto do quadril e o atraso da cabeça param no corte."""
    def __init__(s, c, cortes): s.c, s.cortes, s.lim = c, sorted(cortes), (-1e9, 1e9); s.v, s.t = c.v, c.t
    def plano(s, t): i = bisect.bisect_right(s.cortes, t + 1e-6); s.lim = (s.cortes[i - 1] if i else -1e9, s.cortes[i] - .03 if i < len(s.cortes) else 1e9)
    def __call__(s, t): return s.c(min(max(t, s.lim[0]), s.lim[1]))
    def onde(s, t): return s.c.onde(min(max(t, s.lim[0]), s.lim[1]))

class Ator3(K.Ator):
    def esqueleto(s, t):
        if isinstance(s.c, CurvaPlano): s.c.plano(t)
        return super().esqueleto(t)
    def __init__(s, alt, chaves, tau, pele, rosto, iris=(.10, .22, .95), poder=(1, .10, .03), esp=1., cab=1., calcado=None):
        super().__init__(alt, chaves, tau, None, None, (), esp, cab); r, a = s.r, alt
        # descanso: braços e pernas abertos, para os pesos não se misturarem
        q = V((0, 0, .50 * a)); R = dict(q=q, e1=q + V((0, 0, .10 * a)), e2=q + V((0, 0, .22 * a)), pe=q + V((0, 0, .34 * a)), cl=q + V((0, 0, .315 * a)))
        for k, g in (('e', -1), ('d', 1)):
            d = V((g * .86, 0, -.5)).normalized(); o = R['cl'] + V((g * .060 * a, 0, 0)); R.update({'o' + k: o, 'c' + k: o + d * .185 * a, 'm' + k: o + d * .375 * a})
            d = V((g * .22, 0, -1)).normalized(); h = q + V((g * .040 * a, 0, 0)); f = h + d * .47 * a; R.update({'h' + k: h, 'j' + k: h + d * .235 * a, 'f' + k: f, 'b' + k: f + V((g * .10, 1, -.28)).normalized() * .06 * a})
        s.R = R; vs, fs = [], []; c = lambda x, y, ra, rb, **kw: capsula(vs, fs, R[x] if isinstance(x, str) else x, R[y] if isinstance(y, str) else y, ra * r, rb * r, **kw)
        c('q', 'e1', 1.22, 1.08); c('e1', 'e2', 1.08, 1.26); c('e2', 'cl', 1.26, 1.30); c('cl', 'pe', 1.05, .92)
        for k in 'ed':
            c('cl', 'o' + k, 1.15, 1.16); m1 = R['o' + k].lerp(R['c' + k], .45); c('o' + k, m1, 1.14, 1.04); c(m1, 'c' + k, 1.04, .84); m2 = R['c' + k].lerp(R['m' + k], .32); c('c' + k, m2, .84, .98); c(m2, 'm' + k, .98, .74)
            c('q', 'h' + k, 1.2, 1.22); m1 = R['h' + k].lerp(R['j' + k], .35); c('h' + k, m1, 1.22, 1.26); c(m1, 'j' + k, 1.26, .94); m2 = R['j' + k].lerp(R['f' + k], .35); c('j' + k, m2, .94, 1.08); c(m2, 'f' + k, 1.08, .76)
            d = (R['b' + k] - R['f' + k]).normalized(); up = V((1, 0, 0)).cross(d).normalized() * -1; up = up if up.z > 0 else -up; cal = R['f' + k] - d * .75 * r - up * .22 * r; c(cal, R['b' + k] + d * (-.35 if calcado else .95) * r - up * .05 * r, .70 if calcado else .88, .62 if calcado else 1.02, achata=(up, .74))
        me = fundir('corpo', vs, fs, .17 * r, 9); s.corpo = bpy.data.objects.new('corpo', me); bpy.context.collection.objects.link(s.corpo); me.materials.clear(); me.materials.append(pele)
        n = len(me.vertices); X = np.empty(n * 3); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); D = []
        for nome, p, b, _ in SEG: A, B = np.array(R[p]), np.array(R[b]); d = B - A; t = np.clip(((X - A) @ d) / (d @ d), 0, 1); D.append(np.linalg.norm(X - A - t[:, None] * d, axis=1))
        W = 1 / (np.array(D).T + .15 * r) ** 7; cut = np.sort(W, 1)[:, -3][:, None]; W = np.where(W >= cut, W, 0); W /= W.sum(1)[:, None]
        arm = bpy.data.armatures.new('arm'); s.arm = bpy.data.objects.new('arm', arm); bpy.context.collection.objects.link(s.arm); bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for nome, p, b, _ in SEG: e = arm.edit_bones.new(nome); e.head, e.tail = R[p], R[b]; e.roll = 0
        bpy.ops.object.mode_set(mode='OBJECT')
        for i, (nome, *_) in enumerate(SEG):
            g = s.corpo.vertex_groups.new(name=nome)
            for v in np.nonzero(W[:, i] > .002)[0]: g.add([int(v)], float(W[v, i]), 'REPLACE')
        mo = s.corpo.modifiers.new('arm', 'ARMATURE'); mo.object = s.arm; mo.use_deform_preserve_volume = True; sb = s.corpo.modifiers.new('alisa', 'CORRECTIVE_SMOOTH'); sb.iterations = 6; sb.factor = .5; sb.use_only_smooth = True
        s.M0 = {nome: arm.bones[nome].matrix_local.copy() for nome, *_ in SEG}; s.s3 = s.arm.pose.bones
        for b in s.s3: b.rotation_mode = 'QUATERNION'
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=48); s.cabeca = bpy.context.object; bpy.ops.object.shade_smooth(); s.cabeca.data.materials.append(pele)
        s.maos = {}
        for k, g in (('e', -1), ('d', 1)):
            for ab in (0, 1): me = mao(r * 1.16, ab, -g); me.materials.clear(); me.materials.append(pele); o = bpy.data.objects.new('mao', me); bpy.context.collection.objects.link(o); s.maos[k, ab] = o
        s.pes = {}
        if calcado:
            for k in 'ed':
                for me, m in zip(tenis(r), calcado): me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new('tenis', me); bpy.context.collection.objects.link(o); s.pes.setdefault(k, []).append(o)
        s.rosto = Rosto(s.rc, rosto, iris, poder); s.faces = {}; s.partes = [s.corpo, s.cabeca, s.rosto.o, *s.maos.values()]; s.ult = {}

    def face(s, t):
        h = s.hum; i = max([k for k, (a, _) in enumerate(h) if a <= t + 1e-6] or [0]); b = ROSTOS[h[i][1]]
        corte = isinstance(s.c, CurvaPlano) and any(abs(h[i][0] - x) < .05 for x in s.c.cortes)      # no corte a expressão já começa pronta
        return b if i == 0 or corte else mistura(ROSTOS[h[i - 1][1]], b, min(1, max(0, (t - h[i][0]) / 2.2)))

    def por(s, f, t, treme=None, rosto=None, maos=(0, 0), some=False):
        J = s.esqueleto(t)
        if treme: J = {k: (v + treme if k != 'Rh' else v) for k, v in J.items()}
        s.J = J; Q = {}; lat0 = (J['hd'] - J['he']).normalized(); lat1 = (J['od'] - J['oe']).normalized()
        for nome, a, b, pai in SEG:
            d = (J[b] - J[a]).normalized(); r0 = (s.R[b] - s.R[a]).normalized()
            if nome.startswith('tronco'):      # frente definida pela bacia ou pelos ombros
                x = {'0': lat0, '1': (lat0 + lat1), '2': lat1}[nome[-1]]; x = (x - d * x.dot(d)).normalized(); m = Matrix((x, d.cross(x), d)).transposed(); q = m.to_quaternion()
            else: p = Q[pai]; q = (p @ r0).rotation_difference(d) @ p      # menor giro a partir do pai: sem torcer a malha
            Q[nome] = q; M = Matrix.Translation(J[a]) @ (q @ s.M0[nome].to_quaternion()).to_matrix().to_4x4(); B = s.M0[nome].inverted() @ M; pb = s.s3[nome]; qq = B.to_quaternion()
            if nome in s.ult and qq.dot(s.ult[nome]) < 0: qq = -qq
            s.ult[nome] = qq; pb.location = B.translation; pb.rotation_quaternion = qq; pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
        for n, k in enumerate('ed'):
            d = (J['m' + k] - J['c' + k]).normalized(); up = V(J['Rh'] @ V((0, 0, 1))); fr = V(J['Rh'] @ V((0, 1, 0))); y = up if abs(d.dot(up)) < .8 else fr; y = (y - d * y.dot(d)).normalized() * (-1 if maos[n] == 2 else 1); rot = Matrix((y.cross(d), y, d)).transposed().to_quaternion()
            for ab in (0, 1): o = s.maos[k, ab]; chave(o, f, J['m' + k], rot); ver(o, f, min(1, maos[n]) == ab and not some)      # 0 punho, 1 aberta, 2 aberta com a palma para cima
        for k, L in s.pes.items():
            d = (J['b' + k] - J['f' + k]).normalized(); can = (J['j' + k] - J['f' + k]).normalized(); z = can - d * can.dot(d); z = z.normalized() if z.length > .05 else d.orthogonal().normalized(); rot = Matrix((d.cross(z), d, z)).transposed().to_quaternion()
            for o in L: chave(o, f, J['f' + k] + z * .12 * s.r, rot); ver(o, f, not some)
        rot = J['Rh'].to_quaternion(); chave(s.cabeca, f, J['cab'], rot, (s.rc,) * 3); chave(s.rosto.o, f, J['cab'], rot)
        for o in (s.corpo, s.cabeca, s.rosto.o): ver(o, f, not some)
        s.faces[f] = rosto or s.face(t); return J

    def rosto_em(s, f): s.rosto.por(s.faces[f])
