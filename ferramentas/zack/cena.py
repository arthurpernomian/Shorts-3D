"""Recriação de "How Stitches Work" (Zack D Films) no Blender: perna CC0 do MakeHuman, pele, pelos, câmera medida.
Uso: /tmp/blend/bin/python ferramentas/zack/cena.py INICIO FIM [--res 540] [--amostras 32] [--saida _trab/zack/r]
"""
import sys, os, json, math, argparse
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import mh
import ferida as FE
RAIZ = os.path.dirname(os.path.dirname(AQUI))

CAM = json.load(open(f'{RAIZ}/desmontagens/dados/stitches_camera.json'))['frames']
W0 = float(os.environ.get('W0', 0.25))         # largura visível no frame 0, em metros, no plano do corte (calibrada pela largura da perna)
LENTE = 50.0        # mm, sensor de 24 mm na largura (vertical 9:16)
SENSOR = 24.0

def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- perna
def perna():
    V, VT, F, FT, J = mh.carrega()
    V = V * 0.1                                  # dm -> m
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)  # Y para cima -> Z para cima; frente (+Z) -> -Y
    J = {k: np.array([v[0] * .1, -v[2] * .1, v[1] * .1]) for k, v in J.items()}
    # canela mais longa (proporção medida no frame 0: comprimento/largura da perna 4,6)
    kz = J['joint-l-knee'][2]; EST = float(os.environ.get('CANELA', 1.12))
    m = V[:, 2] < kz; V[m, 2] = kz - (kz - V[m, 2]) * EST
    for k, v in J.items():
        if v[2] < kz: v[2] = kz - (kz - v[2]) * EST
    z0 = V[:, 2].min(); V[:, 2] -= z0            # pés no chão
    for v in J.values(): v[2] -= z0
    me = bpy.data.meshes.new('perna')
    keepF = [i for i, f in enumerate(F) if V[f][:, 2].mean() < 0.95]
    usados = sorted({v for i in keepF for v in F[i]})
    mapa = {v: k for k, v in enumerate(usados)}
    me.from_pydata([tuple(V[v]) for v in usados], [], [[mapa[v] for v in F[i]] for i in keepF])
    uv = me.uv_layers.new(name='UV')
    k = 0
    for pi, i in enumerate(keepF):
        for j, t in enumerate(FT[i]):
            uv.data[k].uv = VT[t]; k += 1
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new('perna', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, V, J

def material_pele(ob):
    m = bpy.data.materials.new('pele'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    # cor: base bronzeada + manchas avermelhadas + variação fina
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 60; n1.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.50, 0.19, 0.11, 1); cr.color_ramp.elements[1].color = (0.60, 0.26, 0.16, 1)
    L.new(n1.outputs['Fac'], cr.inputs['Fac'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 900; n2.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    mr = N.new('ShaderNodeMix'); mr.data_type = 'RGBA'; mr.blend_type = 'MULTIPLY'; mr.inputs['Factor'].default_value = 0.25
    L.new(cr.outputs['Color'], mr.inputs['A']); L.new(n2.outputs['Color'], mr.inputs['B'])
    n4 = N.new('ShaderNodeTexNoise'); n4.inputs['Scale'].default_value = 140; n4.inputs['Detail'].default_value = 4; n4.inputs['Roughness'].default_value = 0.65
    L.new(tc.outputs['Object'], n4.inputs['Vector'])
    r4 = N.new('ShaderNodeValToRGB'); r4.color_ramp.elements[0].position = 0.5; r4.color_ramp.elements[1].position = 0.68
    L.new(n4.outputs['Fac'], r4.inputs['Fac'])
    mv = N.new('ShaderNodeMix'); mv.data_type = 'RGBA'; mv.blend_type = 'MIX'
    mv.inputs['B'].default_value = (0.58, 0.17, 0.12, 1)
    L.new(r4.outputs['Color'], mv.inputs['Factor']); L.new(mr.outputs['Result'], mv.inputs['A'])
    mf = N.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.55
    L.new(r4.outputs['Color'], mf.inputs[0]); L.new(mf.outputs['Value'], mv.inputs['Factor'])
    L.new(mv.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Subsurface Weight'].default_value = float(os.environ.get('SSS', 0.25))
    b.inputs['Subsurface Radius'].default_value = (0.010, 0.004, 0.002)
    b.inputs['Subsurface Scale'].default_value = 0.4
    b.inputs['Specular IOR Level'].default_value = 0.3
    # relevo: poros (voronoi) + pele fina
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2200; vo.feature = 'F1'
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    n3 = N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 400; n3.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], n3.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(vo.outputs['Distance'], ad.inputs[0]); L.new(n3.outputs['Fac'], ad.inputs[1])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = float(os.environ.get('RELEVO', 0.15)); bm.inputs['Distance'].default_value = 0.0004
    L.new(ad.outputs['Value'], bm.inputs['Height']); L.new(bm.outputs['Normal'], b.inputs['Normal'])
    # ---- corte: mapas de cor e relevo projetados pelo objeto vazio 'ferida'
    tf = N.new('ShaderNodeTexCoord'); tf.name = 'tc_ferida'
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(tf.outputs['Object'], sx.inputs[0])
    def lin(x, esc):
        a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'; a1.inputs[1].default_value = esc; a1.inputs[2].default_value = 0.5
        L.new(x, a1.inputs[0]); return a1.outputs[0]
    cx = N.new('ShaderNodeCombineXYZ')
    L.new(lin(sx.outputs['X'], 1 / (2 * FE.UM)), cx.inputs['X']); L.new(lin(sx.outputs['Y'], 1 / (2 * FE.VM)), cx.inputs['Y'])
    ic = N.new('ShaderNodeTexImage'); ic.name = 'img_cor'; ic.extension = 'EXTEND'; ic.interpolation = 'Cubic'
    ih = N.new('ShaderNodeTexImage'); ih.name = 'img_alt'; ih.extension = 'EXTEND'; ih.interpolation = 'Cubic'
    L.new(cx.outputs[0], ic.inputs['Vector']); L.new(cx.outputs[0], ih.inputs['Vector'])
    mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'
    L.new(ic.outputs['Alpha'], mc.inputs['Factor']); L.new(mv.outputs['Result'], mc.inputs['A']); L.new(ic.outputs['Color'], mc.inputs['B'])
    L.new(mc.outputs['Result'], b.inputs['Base Color'])
    mr2 = N.new('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = 0.55; mr2.inputs['To Max'].default_value = 0.6
    L.new(ic.outputs['Alpha'], mr2.inputs['Value']); L.new(mr2.outputs['Result'], b.inputs['Roughness'])
    dp = N.new('ShaderNodeDisplacement'); dp.inputs['Midlevel'].default_value = 0.5; dp.inputs['Scale'].default_value = 0.006
    L.new(ih.outputs['Color'], dp.inputs['Height']); L.new(dp.outputs[0], N['Material Output'].inputs['Displacement'])
    m.displacement_method = 'DISPLACEMENT'
    ob.data.materials.append(m)
    return m

def mapas_frame(f, pasta):
    import cv2
    H, rgb, al = FE.mapas(f)
    hv = (np.clip((H + 0.003) / 0.006, 0, 1) * 65535).astype(np.uint16)
    pc, ph = f'{pasta}/cor_{f:05d}.png', f'{pasta}/alt_{f:05d}.png'
    cv2.imwrite(ph, hv)
    cv2.imwrite(pc, (np.dstack([rgb[..., ::-1], al]) * 255).astype(np.uint8))
    m = bpy.data.materials['pele'].node_tree.nodes
    for nome, arq, cs in (('img_cor', pc, 'sRGB'), ('img_alt', ph, 'Non-Color')):
        nd = m[nome]
        if nd.image is None:
            nd.image = bpy.data.images.load(arq); nd.image.colorspace_settings.name = cs
            if nome == 'img_cor': nd.image.alpha_mode = 'STRAIGHT'
        else:
            nd.image.filepath = arq; nd.image.reload()
    return H

class Superficie:
    """Profundidade da pele (ao longo da normal do corte) em cada (u, v) local, por raios na malha avaliada."""
    def __init__(self, ob, C0, ex, ey, nn):
        from scipy.interpolate import RegularGridInterpolator
        self.C0, self.ex, self.ey, self.nn = C0, ex, ey, nn
        dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
        us = np.linspace(-FE.UM, FE.UM, 61); vs = np.linspace(-FE.VM, FE.VM, 131)
        D = np.zeros((61, 131))
        for i, u in enumerate(us):
            for j, v in enumerate(vs):
                o = C0 + ex * u + ey * v + nn * 0.08
                ok, loc, nor, idx = ev.ray_cast(o, -nn)
                D[i, j] = (loc - C0).dot(nn) if ok else 0.0
        self.f = RegularGridInterpolator((us, vs), D, bounds_error=False, fill_value=None)
    def ponto(self, u, v, h):
        d = float(self.f([[u, v]])[0])
        return self.C0 + self.ex * u + self.ey * v + self.nn * (d + h)

def fios(f, sup, H, mat):
    for o in [o for o in bpy.data.objects if o.name.startswith('fio')]:
        bpy.data.objects.remove(o, do_unlink=True)
    from scipy.interpolate import RegularGridInterpolator
    hi = RegularGridInterpolator((FE.v_ax[::-1], FE.u_ax), H[::-1], bounds_error=False, fill_value=0.0)
    for k, (pts, R) in enumerate(FE.pontos(f)):
        cu = bpy.data.curves.new(f'fio{k}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 4
        sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for i, (u, v, h) in enumerate(pts):
            hh = max(float(hi([[v, u]])[0]), 0.0)
            p = sup.ponto(u, v, h + hh + R * 0.6)
            sp.points[i].co = (p.x, p.y, p.z, 1); sp.points[i].radius = R
        o = bpy.data.objects.new(f'fio{k}', cu); o.data.materials.append(mat)
        bpy.context.scene.collection.objects.link(o)

# ---------------------------------------------------------------- tesoura (frames 158-197)
# chaves medidas no original, em px do frame (1080x1920): pivô x, y, direção das lâminas na imagem (graus, anti-horário
# a partir da direita), abertura (graus)
TESOURA = [(156, -350, 2250, 35, 34), (165, 660, 1580, 40, 34), (171, 642, 1535, 14, 30), (175, 640, 1530, 12, 2),
           (178, 636, 1545, 16, 2), (185, 610, 1755, 30, 2), (197, -420, 2350, 32, 2)]

def _metal():
    m = bpy.data.materials.new('metal'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.70, 0.76, 0.86, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.22
    return m

def cria_tesoura():
    mat = _metal(); partes = []
    for lado in (1, -1):
        raiz = bpy.data.objects.new(f'tes{lado}', None); bpy.context.scene.collection.objects.link(raiz)
        # lâmina: prisma achatado afinando até a ponta
        perfil = [(0.0, 0.0), (0.012, 0.0045), (0.05, 0.0012), (0.054, 0.0), (0.05, -0.0004), (0.0, -0.001),
                  (-0.022, -0.002), (-0.022, 0.004)]
        perfil = [(x, y * lado) for x, y in perfil]
        n = len(perfil); e = 0.0008
        V = [(x, y, -e * lado) for x, y in perfil] + [(x, y, e - e * lado) for x, y in perfil]
        F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        me = bpy.data.meshes.new('lamina'); me.from_pydata(V, [], F); me.materials.append(mat)
        lb = bpy.data.objects.new('lamina', me); bpy.context.scene.collection.objects.link(lb); lb.parent = raiz
        bv = lb.modifiers.new('bv', 'BEVEL'); bv.width = 0.0004; bv.segments = 2
        # argola
        cu = bpy.data.curves.new('argola', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0018; cu.bevel_resolution = 4
        sp = cu.splines.new('NURBS'); k = 16; sp.points.add(k - 1); sp.use_cyclic_u = True; sp.order_u = 4
        for i in range(k):
            a = 2 * math.pi * i / k
            sp.points[i].co = (-0.034 + 0.012 * math.cos(a), lado * (0.011 + 0.008 * math.sin(a)), 0, 1)
        cu.materials.append(mat)
        ar = bpy.data.objects.new('argola', cu); bpy.context.scene.collection.objects.link(ar); ar.parent = raiz
        partes.append(raiz)
    return partes

def poe_tesoura(partes, f, cam, C0, ex, ey, nn):
    fs = [t[0] for t in TESOURA]
    vis = fs[0] < f < fs[-1]
    for r in partes:
        for c in [r] + list(r.children): c.hide_render = not vis
    if not vis: return
    x, y, ang, ab = (float(np.interp(f, fs, [t[i] for t in TESOURA])) for i in (1, 2, 3, 4))
    # raio da câmera pelo pixel até o plano 8 mm acima da pele
    bpy.context.view_layer.update()
    cd = cam.data; mw = cam.matrix_world
    larg = cd.sensor_width; alt = larg * 1920 / 1080
    d = Vector(((x / 1080 - 0.5) * larg, (0.5 - y / 1920) * alt, -cd.lens))
    d = (mw.to_3x3() @ d).normalized(); o = mw.translation
    P0 = C0 + nn * 0.008
    t = (P0 - o).dot(nn) / d.dot(nn)
    piv = o + d * t
    # direção na imagem -> direção no plano (eixos da câmera projetados)
    cx = (mw.to_3x3() @ Vector((1, 0, 0))); cy = (mw.to_3x3() @ Vector((0, 1, 0)))
    a = math.radians(ang)
    dirx = (cx * math.cos(a) + cy * math.sin(a)); dirx = (dirx - nn * dirx.dot(nn)).normalized()
    diry = nn.cross(dirx)
    for r, lado in zip(partes, (1, -1)):
        b = math.radians(ab / 2) * -lado
        bx = dirx * math.cos(b) + diry * math.sin(b); by = nn.cross(bx)
        r.matrix_world = Matrix((list(bx) + [0], list(by) + [0], list(nn) + [0], [0, 0, 0, 1])).transposed()
        r.location = piv; r.scale = (0.72, 0.72, 0.72)

def material_fio():
    m = bpy.data.materials.new('fio'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.85, 0.86, 0.88, 1); b.inputs['Roughness'].default_value = 0.3
    b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.001, 0.001, 0.001)
    return m

def pelos(ob, J, n=int(os.environ.get('NPELOS', 90000)), semente=3, corte=None):
    """Pelos curtos fio a fio (curvas), da avaliação da malha com subdivisão: deitados para baixo, 3-7 mm."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    P = np.array([v.co for v in me.vertices]); Nn = np.array([v.normal for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    ob.evaluated_get(dg).to_mesh_clear()
    jz, az = J['joint-l-knee'][2], J['joint-l-ankle'][2]
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    cen = (a + b + c) / 3
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    w = area * ((cen[:, 2] > az + 0.075) & (cen[:, 2] < jz + 0.05)) * (1 + 0 * cen[:, 0])
    w = w * (np.abs(cen[:, 0]) > 0.03)
    if corte is not None:
        C0, ex, ey = (np.array(x) for x in corte)
        u = (cen - C0) @ ex; v = (cen - C0) @ ey
        perto = (v < FE.V_TOPO + 0.008) & (v > FE.V_BASE - 0.008) & (np.abs(u - FE.centro_u(np.clip(v, FE.V_BASE, FE.V_TOPO))) < 0.008)
        w = w * ~perto
    rng = np.random.default_rng(semente)
    ti = rng.choice(len(T), n, p=w / w.sum())
    u, v = rng.random(n), rng.random(n); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    raiz = a[ti] + (b[ti] - a[ti]) * u[:, None] + (c[ti] - a[ti]) * v[:, None]
    nr = Nn[T[ti, 0]] * (1 - u - v)[:, None] + Nn[T[ti, 1]] * u[:, None] + Nn[T[ti, 2]] * v[:, None]
    nr /= np.linalg.norm(nr, axis=1)[:, None]
    baixo = np.array([0, 0, -1.0]) - nr * (-nr[:, 2])[:, None]   # tangente para baixo
    baixo /= np.linalg.norm(baixo, axis=1)[:, None] + 1e-9
    lado = np.cross(nr, baixo)
    ang = rng.normal(0, 0.35, n)
    d = baixo * np.cos(ang)[:, None] + lado * np.sin(ang)[:, None]
    L = rng.uniform(0.003, 0.007, n)
    k = 4
    pts = np.zeros((n, k, 3))
    for i in range(k):
        t = i / (k - 1)
        pts[:, i] = raiz + d * (L * t)[:, None] + nr * (L * (0.28 * t - 0.12 * t * t))[:, None]
    hc = bpy.data.hair_curves.new('pelos')
    hc.add_curves([k] * n)
    hc.position_data.foreach_set('vector', pts.reshape(-1).astype(np.float32))
    rad = np.tile(np.linspace(0.000045, 0.00001, k), n).astype(np.float32)
    at = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    at.data.foreach_set('value', rad)
    mt = bpy.data.materials.new('pelo'); mt.use_nodes = True
    N = mt.node_tree.nodes; out = N['Material Output']
    for nn in list(N):
        if nn.type != 'OUTPUT_MATERIAL': N.remove(nn)
    hb = N.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'MELANIN'
    ent = {i.name: i for i in hb.inputs}
    ent['Melanin'].default_value = 0.9; ent['Roughness'].default_value = 0.35; ent['Random Color'].default_value = 0.3
    mt.node_tree.links.new(hb.outputs[0], out.inputs['Surface'])
    hc.materials.append(mt)
    o = bpy.data.objects.new('pelos', hc); bpy.context.scene.collection.objects.link(o)
    return o

# ---------------------------------------------------------------- roupa: bermuda, meia, tênis
def _mat_tecido(nome, cor, rug, escala_dobra, forca):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = cor + (1,); b.inputs['Roughness'].default_value = rug
    b.inputs['Specular IOR Level'].default_value = 0.25
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = escala_dobra; n1.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 900; n2.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.15
    L.new(n2.outputs['Fac'], ad.inputs[0]); L.new(n1.outputs['Fac'], ad.inputs[2])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = forca; bm.inputs['Distance'].default_value = 0.004
    L.new(ad.outputs['Value'], bm.inputs['Height']); L.new(bm.outputs['Normal'], b.inputs['Normal'])
    return m

def veste(ob, REP, nome, sel, desloca, mat, espessura=0.002, achata=None, alisa=0):
    """Peça de roupa a partir das faces da perna: escolhe faces pela posição de repouso, empurra pela normal."""
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices]); Nn = np.array([v.normal[:] for v in me.vertices])
    faces = [list(p.vertices) for p in me.polygons if all(sel(REP[i]) for i in p.vertices)]
    us = sorted({i for f in faces for i in f}); mp = {i: k for k, i in enumerate(us)}
    Q = np.array([P[i] + Nn[i] * desloca(REP[i]) for i in us])
    if achata is not None: Q[:, 2] = np.maximum(Q[:, 2], achata)
    m2 = bpy.data.meshes.new(nome); m2.from_pydata([tuple(q) for q in Q], [], [[mp[i] for i in f] for f in faces])
    m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons))
    o = bpy.data.objects.new(nome, m2); bpy.context.scene.collection.objects.link(o)
    if alisa:
        sm = o.modifiers.new('alisa', 'SMOOTH'); sm.factor = 1.0; sm.iterations = alisa
    so = o.modifiers.new('esp', 'SOLIDIFY'); so.thickness = espessura; so.offset = 1
    sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
    m2.materials.append(mat)
    return o

def roupas(ob, REP, J):
    kz = J['joint-l-knee'][2]; az = J['joint-l-ankle'][2]
    bainha = kz + float(os.environ.get('BAINHA', -0.005))
    # bermuda lilás-acinzentada (#DCCDD5 no original), larga na barra
    mb = _mat_tecido('bermuda', (0.50, 0.45, 0.58), 0.85, 9, 0.9)
    veste(ob, REP, 'bermuda', lambda r: r[2] > bainha,
          lambda r: 0.012 + 0.022 * np.clip((bainha + 0.12 - r[2]) / 0.12, 0, 1), mb, 0.003)
    # meia azul-clara
    mm = _mat_tecido('meia', (0.30, 0.38, 0.80), 0.95, 60, 0.25)
    veste(ob, REP, 'meia', lambda r: az - 0.05 < r[2] < az + 0.065, lambda r: 0.0028, mm, 0.0015)
    # tênis branco: pé inflado, sola achatada no chão
    mt = _mat_tecido('tenis', (0.80, 0.80, 0.78), 0.55, 30, 0.15)
    # sola: faixa bege-acinzentada na base (altura no repouso < 2,8 cm)
    nt = mt.node_tree; N = nt.nodes
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'sola'
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0.80, 0.80, 0.78, 1); mx.inputs['B'].default_value = (0.62, 0.58, 0.52, 1)
    nt.links.new(at.outputs['Fac'], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], N['Principled BSDF'].inputs['Base Color'])
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices]); Nn = np.array([v.normal[:] for v in me.vertices])
    for lado in (1, -1):
        idx = np.where((REP[:, 2] < az - 0.015) & (REP[:, 0] * lado > 0))[0]
        Q = P[idx] + Nn[idx] * 0.012
        bm = bmesh.new()
        vs = [bm.verts.new(tuple(q)) for q in Q]
        bmesh.ops.convex_hull(bm, input=vs)
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        m2 = bpy.data.meshes.new('tenis'); bm.to_mesh(m2); bm.free()
        # altura de repouso de cada vértice do casco = a do vértice do pé mais próximo
        H = np.array([v.co[:] for v in m2.vertices])
        from scipy.spatial import cKDTree
        _, j = cKDTree(Q).query(H)
        so = m2.attributes.new('sola', 'FLOAT', 'POINT')
        so.data.foreach_set('value', (REP[idx][j, 2] < 0.028).astype(np.float32))
        m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons))
        o = bpy.data.objects.new('tenis', m2); bpy.context.scene.collection.objects.link(o)
        rm = o.modifiers.new('re', 'REMESH'); rm.mode = 'SMOOTH'; rm.octree_depth = 6
        sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
        m2.materials.append(mt)

# ---------------------------------------------------------------- câmera, luz, mundo
def mundo():
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.35, 0.62, 1.0, 1); bg.inputs['Strength'].default_value = float(os.environ.get('MUNDO', 0.08))

def luzes(alvo):
    def area(nome, pos, cor, e, tam):
        l = bpy.data.lights.new(nome, 'AREA'); l.energy = e; l.color = cor; l.size = tam
        o = bpy.data.objects.new(nome, l); bpy.context.scene.collection.objects.link(o)
        o.location = pos
        d = Vector(alvo) - Vector(pos); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return o
    area('chave', (alvo[0] + 1.1, alvo[1] - 1.1, alvo[2] + 0.6), (1.0, 0.86, 0.72), float(os.environ.get('CHAVE', 120)), 0.25)
    area('preench', (alvo[0] + 1.2, alvo[1] + 0.9, alvo[2] + 0.2), (1.0, 0.80, 0.68), float(os.environ.get('PREENCH', 8)), 1.2)
    area('recorte', (alvo[0] - 0.6, alvo[1] + 1.2, alvo[2] + 0.4), (0.85, 0.88, 1.0), float(os.environ.get('RECORTE', 15)), 1.5)

def camera():
    c = bpy.data.cameras.new('cam'); c.lens = LENTE; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = SENSOR
    c.clip_start = 0.002; c.dof.use_dof = True
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o

_AJ = f'{RAIZ}/desmontagens/dados/stitches_camera_ajuste.json'
AJUSTE = json.load(open(_AJ)) if os.path.exists(_AJ) and os.environ.get('SEM_AJUSTE') != '1' else None

def cam_frame(f):
    """Câmera encadeada do frame f, corrigida pela régua dos pontos (stitches_camera_ajuste.json)."""
    r = dict(CAM[f])
    if AJUSTE:
        a = AJUSTE['frames'][f]
        r['esc'] *= a['k']; r['cx0'] += a['dx']; r['cy0'] += a['dy']
    return r

def poe_camera(o, f, C0, eixo_x, eixo_y, normal, r=None):
    r = r or cam_frame(f)
    k = W0 / 1080.0
    alvo = C0 + eixo_x * (r['cx0'] - 540) * k - eixo_y * (r['cy0'] - 960) * k
    D0 = (W0 / 2) / math.tan(math.atan(SENSOR / 2 / LENTE))
    D = D0 / r['esc']
    o.location = alvo + normal * D
    q = (-normal).to_track_quat('-Z', 'Y')
    rot = Matrix.Rotation(math.radians(-r['rol']), 4, (-normal))
    o.rotation_euler = (rot @ q.to_matrix().to_4x4()).to_euler()
    o.data.dof.focus_distance = D
    o.data.dof.aperture_fstop = float(os.environ.get('FSTOP', 5.6))
    return alvo

def projeta_pontos(cam, sup):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; bpy.context.view_layer.update()
    P = []
    for vp in FE.V_PONTOS:
        q = world_to_camera_view(sc, cam, sup.ponto(float(FE.centro_u(vp)), float(vp), 0.0))
        P.append((q.x * 1080, (1 - q.y) * 1920))
    return np.array(P)

def resolve_camera(cam, sup, C0, ex, ey, nn):
    """Para cada frame medido na régua, ajusta zoom e centro até os pontos projetados terem o mesmo passo e o
    mesmo centro (mediana dos pontos visíveis) que no original. Grava a correção suavizada."""
    from scipy.ndimage import median_filter, gaussian_filter1d
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    REG = json.load(open(f'{RAIZ}/desmontagens/dados/stitches_regua.json'))
    fs = sorted(int(k) for k in REG if int(k) <= 730)
    K, DX, DY = [], [], []
    for f in fs:
        o = REG[str(f)]; r = dict(CAM[f]); r0 = dict(r)
        Po = np.array(o['pts'])
        for _ in range(10):
            poe_camera(cam, f, C0, ex, ey, nn, r)
            P = projeta_pontos(cam, sup)
            # alinha a lista de pontos do original com a do modelo (deslocamento inteiro de índice)
            melhor = None
            for s0 in range(-len(Po) + 2, len(P) - 1):
                idx = [(i, i + s0) for i in range(len(Po)) if 0 <= i + s0 < len(P)]
                if len(idx) < max(3, len(Po) - 2): continue
                a = Po[[i for i, _ in idx]]; b = P[[j for _, j in idx]]
                d = a - b; err = float(np.mean(np.hypot(*(d - d.mean(0)).T)))
                tot = err + 0.02 * float(np.hypot(*d.mean(0)))
                if melhor is None or tot < melhor[0]: melhor = (tot, a, b)
            if melhor is None: break
            _, a, b = melhor
            pa = float(np.median(np.hypot(*np.diff(a, axis=0).T))); pb = float(np.median(np.hypot(*np.diff(b, axis=0).T)))
            r['esc'] *= pa / pb
            d = (b - a).mean(0)
            r['cx0'] += d[0] / r['esc']; r['cy0'] += d[1] / r['esc']
        K.append(r['esc'] / r0['esc']); DX.append(r['cx0'] - r0['cx0']); DY.append(r['cy0'] - r0['cy0'])
        print(f, round(K[-1], 3), round(DX[-1], 1), round(DY[-1], 1), flush=True)
    # fim (780-929): régua = extremos da cicatriz
    CIC = json.load(open(f'{RAIZ}/desmontagens/dados/stitches_cicatriz.json'))['frames']
    from bpy_extras.object_utils import world_to_camera_view
    for fk in sorted(CIC, key=int):
        f = int(fk); a = np.array(CIC[fk], float); r = dict(CAM[f]); r0 = dict(r)
        for _ in range(10):
            poe_camera(cam, f, C0, ex, ey, nn, r); bpy.context.view_layer.update()
            b = []
            for vv in (FE.V_TOPO - 0.004, FE.V_BASE + 0.004):
                q = world_to_camera_view(sc, cam, sup.ponto(float(FE.centro_u(vv)), float(vv), 0.0))
                b.append((q.x * 1080, (1 - q.y) * 1920))
            b = np.array(b)
            r['esc'] *= np.hypot(*(a[1] - a[0])) / np.hypot(*(b[1] - b[0]))
            dd = (b - a).mean(0); r['cx0'] += dd[0] / r['esc']; r['cy0'] += dd[1] / r['esc']
        fs.append(f); K.append(r['esc'] / r0['esc']); DX.append(r['cx0'] - r0['cx0']); DY.append(r['cy0'] - r0['cy0'])
        print(f, round(K[-1], 3), round(DX[-1], 1), round(DY[-1], 1), flush=True)
    fs = np.array(fs); n = len(CAM)
    def suaviza(a, neutro):
        a = np.array(a, float); m = fs <= 730
        a[m] = gaussian_filter1d(median_filter(a[m], 9, mode='nearest'), 3, mode='nearest')
        m2 = ~m   # leituras à mão da cicatriz: curva suave de 2º grau (a câmera do original recua sem tremer)
        a[m2] = np.polyval(np.polyfit(fs[m2], a[m2], 2), fs[m2])
        tudo = np.interp(np.arange(n), fs, a)
        w = np.clip((np.arange(n) - 60) / 40, 0, 1)   # antes do 60 vale o encadeado (frame 0 calibrado pela silhueta)
        return neutro + (tudo - neutro) * w
    k, dx, dy = suaviza(K, 1.0), suaviza(DX, 0.0), suaviza(DY, 0.0)
    json.dump({'nota': 'correção da câmera encadeada pela régua dos pontos: esc*k, cx0+dx, cy0+dy (px do frame 0)',
               'frames': [{'f': i, 'k': round(float(k[i]), 4), 'dx': round(float(dx[i]), 2), 'dy': round(float(dy[i]), 2)} for i in range(n)]},
              open(_AJ, 'w'))

def rot_x(P, c, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    q = P - c
    return np.stack([q[:, 0], q[:, 1] * ca - q[:, 2] * sa, q[:, 1] * sa + q[:, 2] * ca], 1) + c

def pose_perna_tras(ob, J, quadril=14.0, joelho=10.0, pe=30.0):
    """Perna de trás (direita do personagem, x<0) em passo: coxa para trás, joelho dobrado, pé em ponta."""
    P = np.array([v.co[:] for v in ob.data.vertices])
    m = P[:, 0] < -0.015
    h, k, t = (np.array(J[n]) for n in ('joint-r-upper-leg', 'joint-r-knee', 'joint-r-ankle'))
    def peso(z, zc, faixa): return np.clip((zc + faixa - z) / (2 * faixa), 0, 1)
    Q = P.copy()
    w = peso(P[:, 2], h[2], 0.06) * m
    Q = Q + (rot_x(Q, h, quadril) - Q) * w[:, None]
    k2 = rot_x(k[None], h, quadril)[0]; t2 = rot_x(rot_x(t[None], h, quadril), k2, joelho)[0]
    w = peso(P[:, 2], k[2], 0.04) * m
    Q = Q + (rot_x(Q, k2, joelho) - Q) * w[:, None]
    w = peso(P[:, 2], t[2], 0.03) * m
    Q = Q + (rot_x(Q, t2, -pe) - Q) * w[:, None]
    for i, v in enumerate(ob.data.vertices): v.co = Q[i]
    ob.data.update()

def deforma_silhueta(ob, cam, J, C0, ex, ey, nn):
    """Desloca a perna da frente, linha a linha da imagem do frame 0, para a borda medida no original."""
    from bpy_extras.object_utils import world_to_camera_view
    arq = f'{RAIZ}/desmontagens/dados/stitches_silhueta.json'
    if not os.path.exists(arq): return
    t = json.load(open(arq))['linhas']
    ys = np.array(sorted(int(y) for y in t)); M = np.array([t[str(y)] for y in ys], float)
    M = M[ys <= 1700]; ys = ys[ys <= 1700]
    poe_camera(cam, 0, C0, ex, ey, nn)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    jk, ja = J['joint-l-knee'][2], J['joint-l-ankle'][2]
    D = (cam.location - C0).length
    px_m = D * (SENSOR / LENTE) / 1080.0          # metros por px no plano do corte
    for v in ob.data.vertices:
        if v.co.x < 0.03 or not (ja - 0.03 < v.co.z < jk + 0.12): continue
        p = world_to_camera_view(sc, cam, v.co)
        X, Yp = p.x * 1080, (1 - p.y) * 1920
        if Yp < ys[0] - 80 or Yp > ys[-1] + 120: continue
        am, bm, ao, bo = [np.interp(Yp, ys, M[:, k]) for k in range(4)]
        Xn = ao + (X - am) * (bo - ao) / max(bm - am, 1)
        w = np.clip(min(Yp - (ys[0] - 80), ys[-1] + 120 - Yp) / 80, 0, 1)
        prof = (cam.location - v.co).dot(nn)
        v.co += ex * (Xn - X) * w * px_m * (prof / D)
    ob.data.update()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ini', type=int); ap.add_argument('fim', type=int)
    ap.add_argument('--res', type=int, default=540); ap.add_argument('--amostras', type=int, default=32)
    ap.add_argument('--saida', default=f'{RAIZ}/_trab/zack/r'); ap.add_argument('--passo', type=int, default=1)
    ap.add_argument('--frames', default='')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    limpa()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = a.amostras
    sc.cycles.use_denoising = True
    sc.render.resolution_x = a.res; sc.render.resolution_y = int(a.res * 16 / 9)
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    ob, V, J = perna()
    material_pele(ob)
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    REP = np.array([v.co[:] for v in ob.data.vertices])
    pose_perna_tras(ob, J)
    if os.environ.get('CAL') == '1':   # calibração da silhueta: só a perna da frente
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < 0.0], context='VERTS'); bm.to_mesh(ob.data); bm.free()
    # ponto do corte: lado externo da perna direita, meio da panturrilha
    # a perna da frente é a esquerda do personagem (ele anda para a esquerda da tela; câmera do lado esquerdo dele)
    jk, ja = Vector(J['joint-l-knee']), Vector(J['joint-l-ankle'])
    zc = jk.z - 0.36 * (jk.z - ja.z)
    vs = [v.co for v in ob.data.vertices if abs(v.co.z - zc) < 0.01 and v.co.x > 0.05]
    ys = [v.co.y for v in ob.data.vertices if abs(v.co.z - zc) < 0.01 and v.co.x > 0.03]; y0, y1 = min(ys), max(ys)
    ycorte = y0 + float(os.environ.get('FRAC', 0.62)) * (y1 - y0)
    lat = max((c for c in vs if abs(c.y - ycorte) < 0.012), key=lambda c: c.x)
    normal = Vector((1, 0.0, 0.0)).normalized()
    C0 = Vector((lat.x, ycorte, zc))
    eixo_y = Vector((0, 0, 1)); eixo_x = (-normal).cross(eixo_y).normalized()
    mundo(); luzes(tuple(C0))
    cam = camera()
    if os.environ.get('SILHUETA', '1') != '0':
        deforma_silhueta(ob, cam, J, C0, eixo_x, eixo_y, normal)
    if os.environ.get('ROUPA', '1') != '0': roupas(ob, REP, J)
    if os.environ.get('PELOS', '1') != '0': pelos(ob, J, corte=(C0, eixo_x, eixo_y))
    emp = bpy.data.objects.new('ferida', None); bpy.context.scene.collection.objects.link(emp)
    emp.matrix_world = Matrix((list(eixo_x) + [0], list(eixo_y) + [0], list(normal) + [0], [0, 0, 0, 1])).transposed()
    emp.location = C0
    bpy.data.materials['pele'].node_tree.nodes['tc_ferida'].object = emp
    sub.use_adaptive_subdivision = True; sub.adaptive_pixel_size = float(os.environ.get('DICE', 1.0))
    try: sc.cycles.feature_set = 'EXPERIMENTAL'
    except Exception: pass
    sup = Superficie(ob, C0, eixo_x, eixo_y, normal)
    if os.environ.get('RESOLVE') == '1':
        resolve_camera(cam, sup, C0, eixo_x, eixo_y, normal); return
    mfio = material_fio()
    pasta_m = f'{RAIZ}/_trab/zack/mapas'; os.makedirs(pasta_m, exist_ok=True)
    os.makedirs(a.saida, exist_ok=True)
    lst = [int(x) for x in a.frames.split(',')] if a.frames else range(a.ini, a.fim + 1, a.passo)
    tes = cria_tesoura()
    for f in lst:
        poe_camera(cam, f, C0, eixo_x, eixo_y, normal)
        poe_tesoura(tes, f, cam, C0, eixo_x, eixo_y, normal)
        H = mapas_frame(f, pasta_m)
        fios(f, sup, H, mfio)
        sc.render.filepath = f'{a.saida}/{f:05d}.png'
        bpy.ops.render.render(write_still=True)
        print('frame', f, flush=True)

if __name__ == '__main__':
    main()
