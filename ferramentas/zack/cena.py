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
    kz = J['joint-l-knee'][2]; EST = float(os.environ.get('CANELA', 1.3))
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
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.36, 0.15, 0.085, 1); cr.color_ramp.elements[1].color = (0.46, 0.21, 0.12, 1)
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
    mv.inputs['B'].default_value = (0.42, 0.11, 0.07, 1)
    L.new(r4.outputs['Color'], mv.inputs['Factor']); L.new(mr.outputs['Result'], mv.inputs['A'])
    mf = N.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.55
    L.new(r4.outputs['Color'], mf.inputs[0]); L.new(mf.outputs['Value'], mv.inputs['Factor'])
    L.new(mv.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Subsurface Weight'].default_value = 0.25
    b.inputs['Subsurface Radius'].default_value = (0.010, 0.004, 0.002)
    b.inputs['Subsurface Scale'].default_value = 0.4
    b.inputs['Specular IOR Level'].default_value = 0.45
    # relevo: poros (voronoi) + pele fina
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2200; vo.feature = 'F1'
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    n3 = N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 400; n3.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], n3.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(vo.outputs['Distance'], ad.inputs[0]); L.new(n3.outputs['Fac'], ad.inputs[1])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.35; bm.inputs['Distance'].default_value = 0.0004
    L.new(ad.outputs['Value'], bm.inputs['Height']); L.new(bm.outputs['Normal'], b.inputs['Normal'])
    ob.data.materials.append(m)
    return m

def pelos(ob, J, n=int(os.environ.get('NPELOS', 30000)), semente=3):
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
    w = area * ((cen[:, 2] > az + 0.03) & (cen[:, 2] < jz + 0.05)) * (1 + 0 * cen[:, 0])
    w = w * (np.abs(cen[:, 0]) > 0.03)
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

# ---------------------------------------------------------------- câmera, luz, mundo
def mundo():
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.35, 0.62, 1.0, 1); bg.inputs['Strength'].default_value = 0.15

def luzes(alvo):
    def area(nome, pos, cor, e, tam):
        l = bpy.data.lights.new(nome, 'AREA'); l.energy = e; l.color = cor; l.size = tam
        o = bpy.data.objects.new(nome, l); bpy.context.scene.collection.objects.link(o)
        o.location = pos
        d = Vector(alvo) - Vector(pos); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return o
    area('chave', (alvo[0] + 0.3, alvo[1] - 1.5, alvo[2] + 0.7), (1.0, 0.86, 0.72), float(os.environ.get('CHAVE', 150)), 0.8)
    area('recorte', (alvo[0] - 0.6, alvo[1] + 1.2, alvo[2] + 0.4), (0.55, 0.75, 1.0), 40, 1.5)

def camera():
    c = bpy.data.cameras.new('cam'); c.lens = LENTE; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = SENSOR
    c.clip_start = 0.002; c.dof.use_dof = True
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o

def poe_camera(o, f, C0, eixo_x, eixo_y, normal):
    r = CAM[f]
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
    if os.environ.get('PELOS', '1') != '0': pelos(ob, J)
    os.makedirs(a.saida, exist_ok=True)
    lst = [int(x) for x in a.frames.split(',')] if a.frames else range(a.ini, a.fim + 1, a.passo)
    for f in lst:
        poe_camera(cam, f, C0, eixo_x, eixo_y, normal)
        sc.render.filepath = f'{a.saida}/{f:05d}.png'
        bpy.ops.render.render(write_still=True)
        print('frame', f, flush=True)

if __name__ == '__main__':
    main()
