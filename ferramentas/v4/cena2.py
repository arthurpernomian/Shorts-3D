# Plano 2 em Blender: estrada de terra, bomba rolando e cavando o sulco frame a frame, acampamento com fogueira.
# A câmera vem de desmontagens/dados/samurai_camera2.json (resolvida no original, ver resolver_camera2.py).
# Uso: blend/bin/python ferramentas/v4/cena2.py [f0 f1 [passo]] [--res 540] [--amostras 24] [--saida _trab/v4/p2]
import bpy, bmesh, math, json, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PH = f'{RAIZ}/_trab/ph'
CAM = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_camera2.json'))
RB = CAM['bomba_r']
random.seed(7); np.random.seed(7)

# ------------------------------------------------------------------ utilidades
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat_simples(nome, cor, rough=0.8, metal=0.0, emis=None, forca=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = forca
    return m

def importa(nome, alvo=None, eixo=2, pos=(0, 0, 0), rz=0.0, esc=None):
    """Importa um glTF do Poly Haven, agrupa sob um vazio e escala para a medida-alvo (metros) no eixo pedido."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{nome}/{nome}.gltf')
    novos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(f'{nome}_g', None); bpy.context.scene.collection.objects.link(raiz)
    for o in novos:
        if o.parent is None: o.parent = raiz
    bpy.context.view_layer.update()
    if esc is None and alvo:
        lo = np.full(3, 1e9); hi = np.full(3, -1e9)
        for o in novos:
            if o.type != 'MESH': continue
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); lo = np.minimum(lo, w); hi = np.maximum(hi, w)
        esc = alvo / max(hi[eixo] - lo[eixo], 1e-6)
    raiz.scale = (esc or 1,) * 3; raiz.location = pos; raiz.rotation_euler = (0, 0, rz)
    return raiz

def duplica(raiz, pos, rz=0.0, esc=1.0):
    """Cópia ligada (mesma malha) de um grupo importado."""
    nova = bpy.data.objects.new(raiz.name + '_c', None); bpy.context.scene.collection.objects.link(nova)
    for o in raiz.children:
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = nova
    nova.scale = tuple(s * esc for s in raiz.scale); nova.location = pos; nova.rotation_euler = (0, 0, rz)
    return nova

# ------------------------------------------------------------------ trajetória da bomba
def trajetoria():
    fs = sorted(int(k) for k in CAM['frames']); xy = np.array([CAM['frames'][str(f)]['bomba'] for f in fs])
    d = xy[10] - xy[0]; d /= np.linalg.norm(d)
    tras = [xy[0] - d * t for t in np.linspace(25, 0.2, 60)]       # o sulco começa bem antes (a bomba rola desde o plano 1)
    pts = np.vstack([tras, xy]); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s_f = {f: float(seg[60 + i]) for i, f in enumerate(fs)}
    return pts, seg, s_f

PTS, SEG, S_F = trajetoria()

def no_caminho(s):
    x = np.interp(s, SEG, PTS[:, 0]); y = np.interp(s, SEG, PTS[:, 1])
    x2 = np.interp(s + 0.05, SEG, PTS[:, 0]); y2 = np.interp(s + 0.05, SEG, PTS[:, 1])
    t = np.stack([x2 - x, y2 - y], -1); t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-9
    return np.stack([x, y], -1), t

# ------------------------------------------------------------------ chão + corredor do sulco
def dist_min(pc, x, y):
    return float(np.sqrt(((pc[:, 0] - x) ** 2 + (pc[:, 1] - y) ** 2).min()))

LARG = 0.7          # meia-largura do corredor deformável
NU = 1600

def chao():
    m_terra = bpy.data.materials.new('terra'); m_terra.use_nodes = True; nt = m_terra.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.95
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 9; nz2.inputs['Detail'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.12, 0.10, 0.09, 1); cr.color_ramp.elements[1].color = (0.22, 0.18, 0.15, 1)
    mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = 0.35
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
    nt.links.new(nz2.outputs['Fac'], mix.inputs[0]); nt.links.new(nz.outputs['Fac'], mix.inputs[2])
    nt.links.new(mix.outputs[0], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    # fundo da vala escuro pela profundidade (z abaixo de −6 cm); o atributo de malha não chegava ao render no Blender 5
    sxyz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sxyz.inputs['Vector'])
    atr = nt.nodes.new('ShaderNodeMapRange'); atr.inputs['From Min'].default_value = -0.06; atr.inputs['From Max'].default_value = -0.09
    nt.links.new(sxyz.outputs['Z'], atr.inputs['Value'])
    esc = nt.nodes.new('ShaderNodeMix'); esc.data_type = 'RGBA'; esc.blend_type = 'MULTIPLY'
    esc.inputs[7].default_value = (0.10, 0.055, 0.035, 1)   # vala: marrom quase preto, como no original
    nt.links.new(atr.outputs['Result'], esc.inputs['Factor'])
    # paredes da vala: terra revirada marrom-avermelhada (lida no original), entre 0,5 e 3 cm de fundura
    par = nt.nodes.new('ShaderNodeMapRange'); par.inputs['From Min'].default_value = -0.005; par.inputs['From Max'].default_value = -0.03
    nt.links.new(sxyz.outputs['Z'], par.inputs['Value'])
    pm = nt.nodes.new('ShaderNodeMix'); pm.data_type = 'RGBA'; pm.blend_type = 'MULTIPLY'; pm.inputs[7].default_value = (0.95, 0.62, 0.48, 1)
    nt.links.new(par.outputs['Result'], pm.inputs['Factor']); nt.links.new(esc.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    nt.links.new(nz2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # textura real de terra (Poly Haven, CC0): manchas, pedrinhas e relevo; ~3 m por repetição, misturada à cor medida
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import polyhaven
    T = polyhaven.textura('forest_ground_04')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 3.0, 1 / 3.0, 1 / 3.0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(arq, cor=True):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(arq)
        if not cor: n.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    tcor, tnor, trou = img(T['cor']), img(T['normal'], False), img(T['aspereza'], False)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 0.22
    nt.links.new(cr.outputs['Color'], mx.inputs[6]); nt.links.new(tcor.outputs['Color'], mx.inputs[7])
    nt.links.new(mx.outputs[2], pm.inputs[6]); nt.links.new(pm.outputs[2], esc.inputs[6])     # terra → parede → fundo
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.15
    nt.links.new(tnor.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bump.inputs['Normal'])
    nt.links.new(trou.outputs['Color'], b.inputs['Roughness'])
    # chão distante, 13 cm abaixo (fora do alcance da câmera); a faixa larga em volta do caminho cobre tudo o que a câmera vê de perto
    bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 100, -0.13)); pl = bpy.context.object; pl.name = 'chao'; pl.data.materials.append(m_terra)   # abaixo do fundo da vala: a -0,01 ele tampava a vala
    me = bpy.data.meshes.new('corredor'); u = np.linspace(SEG[0], SEG[-1] + 70, NU)
    vf = np.linspace(-0.35, 0.35, 141); vg = 0.35 * np.exp(np.linspace(0, math.log(40 / 0.35), 30))[1:]
    v = np.concatenate([-vg[::-1], vf, vg])
    nv = len(v); faces = []
    for i in range(NU - 1):
        for j in range(nv - 1):
            k = i * nv + j; faces.append((k, k + 1, k + nv + 1, k + nv))
    me.from_pydata(np.zeros((NU * nv, 3)).tolist(), [], faces); me.update()
    ob = bpy.data.objects.new('corredor', me); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(m_terra)
    for pgn in me.polygons: pgn.use_smooth = True
    p, t = no_caminho(np.minimum(u, SEG[-1])); n = np.stack([-t[:, 1], t[:, 0]], -1)
    base = p[:, None, :] + n[:, None, :] * v[None, :, None]
    extra = np.maximum(u - SEG[-1], 0); base += t[:, None, :] * extra[:, None, None]
    return ob, base.reshape(-1, 2), u, v, m_terra

INICIO_SULCO = 47    # medido no original: no 44 a bomba ainda rola no chão plano; no 52 a vala já aparece atrás dela

def sulco(corr, base, u, v, s_bomba):
    """Vala medida no original: estreita (~0,8 do raio da bomba de cada lado), funda, de paredes quase verticais e em
    degraus (blocos com largura e fundura próprias), borda levantada e viva; só existe onde a bomba já passou, depois do 47."""
    blk = np.floor(u / (RB * 1.7)).astype(int); rr = np.random.default_rng(11).random((blk.max() + 2, 2))
    bw = (0.88 + 0.24 * rr[blk, 0])[:, None]; bd = (0.85 + 0.3 * rr[blk, 1])[:, None]
    w = RB * 0.4 * bw; prof = RB * 1.15 * bd   # meia-largura medida no original, comparando lado a lado nos frames 56, 70 e 104
    av = np.abs(v)[None, :]
    canal = -prof * np.clip(1 - (av / w) ** 10, 0, 1)
    borda = RB * 0.12 * np.exp(-((av - w * 1.15) / (RB * 0.12)) ** 2)
    atras = np.clip((s_bomba - RB * 0.4 - u) / 0.05, 0, 1)[:, None] * (u >= S_F[INICIO_SULCO])[:, None]
    z = (canal + borda) * atras
    co = np.zeros((len(u) * len(v), 3)); co[:, :2] = base; co[:, 2] = z.ravel()
    corr.data.vertices.foreach_set('co', co.ravel())
    corr.data.update()
    for tr, ut in TORROES: tr.hide_render = not (ut < s_bomba - RB)

TORROES = []
def torroes(n=90):
    """Terra revirada: torrões pequenos dos dois lados da vala, que aparecem quando a bomba passa."""
    m = mat_simples('torrao', (0.11, 0.07, 0.05), rough=0.9); rng = np.random.default_rng(5)
    us = rng.uniform(S_F[INICIO_SULCO], S_F[104], n)
    for k, uu in enumerate(us):
        lado = rng.choice((-1, 1)); vv = lado * (RB * 0.85 + rng.exponential(RB * 1.6))
        p, t = no_caminho(np.array([uu])); p, t = p[0], t[0]; nrm = np.array([-t[1], t[0]])
        r = RB * rng.uniform(0.06, 0.18)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(*(p + nrm * vv), r * 0.4))
        o = bpy.context.object; o.scale = (1, rng.uniform(0.6, 1), rng.uniform(0.5, 0.8)); o.rotation_euler = tuple(rng.uniform(0, 3, 3))
        o.data.materials.append(m); TORROES.append((o, uu))

# ------------------------------------------------------------------ bomba
def bomba():
    """Bomba do original: ferro escuro brilhante, facetada e amassada, com uma placa quadrada rebitada na lateral."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=RB, subdivisions=3); b = bpy.context.object; b.name = 'bomba'
    tx = bpy.data.textures.new('amassado', 'CLOUDS'); tx.noise_scale = 0.35
    dm = b.modifiers.new('amassa', 'DISPLACE'); dm.texture = tx; dm.strength = RB * 0.06; dm.mid_level = 0.5
    m = bpy.data.materials.new('ferro'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value = 0.85
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 6
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.025, 0.025, 0.03, 1); cr.color_ramp.elements[1].color = (0.09, 0.08, 0.075, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.22; rg.inputs['To Max'].default_value = 0.5
    nt.links.new(nz.outputs['Fac'], rg.inputs['Value']); nt.links.new(rg.outputs['Result'], bs.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    b.data.materials.append(m)
    # placa quadrada encostada na lateral, com 4 rebites
    bpy.ops.mesh.primitive_cube_add(size=1, location=(RB * 0.97, 0, 0)); pl = bpy.context.object
    pl.scale = (RB * 0.07, RB * 0.62, RB * 0.62); pl.rotation_euler = (0.6, 0, 0); pl.data.materials.append(m); pl.parent = b
    bv = pl.modifiers.new('chanfro', 'BEVEL'); bv.width = RB * 0.03; bv.segments = 2
    for sy in (-1, 1):
        for sz in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=RB * 0.05, location=(RB * 1.02, 0, 0)); rb = bpy.context.object
            rb.parent = pl; rb.location = (0.6, sy * 0.36, sz * 0.36); rb.scale = (1 / (RB * 0.07), 1 / (RB * 0.62), 1 / (RB * 0.62))   # desfaz a escala da placa
            rb.data.materials.append(m)
    return b

# ------------------------------------------------------------------ acampamento
def prisma_tenda(pos, larg, prof, alt, rz, cor):
    bm = bmesh.new(); L, P, A = larg / 2, prof / 2, alt
    v = [bm.verts.new(c) for c in ((-L, -P, 0), (L, -P, 0), (0, -P, A), (-L, P, 0), (L, P, 0), (0, P, A))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)): bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new('tenda'); bm.to_mesh(me); o = bpy.data.objects.new('tenda', me); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (0, 0, rz); o.data.materials.append(cor); return o

def bandeira(pos, alt, cor_p, cor_b):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=alt, location=(pos[0], pos[1], alt / 2)); bpy.context.object.data.materials.append(cor_p)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(pos[0] + 0.25, pos[1], alt - 0.9)); f = bpy.context.object
    f.scale = (0.45, 0.02, 1.5); f.data.materials.append(cor_b)

def acampamento():
    madeira = mat_simples('madeira', (0.33, 0.2, 0.1), 0.7)
    lona = mat_simples('lona', (0.18, 0.2, 0.26), 0.9); lona2 = mat_simples('lona2', (0.28, 0.27, 0.25), 0.9)
    preto = mat_simples('bandeira', (0.02, 0.02, 0.03), 0.6); feno = mat_simples('feno', (0.62, 0.45, 0.16), 0.85)
    tab = mat_simples('tabua', (0.5, 0.31, 0.12), 0.75)
    for (sx, sy, sz, px, py, pz) in ((1.7, 0.34, 0.06, 0, 0.05, 0.45), (0.06, 0.3, 0.42, -0.72, 0.05, 0.21), (0.06, 0.3, 0.42, 0.72, 0.05, 0.21), (1.5, 0.04, 0.06, 0, 0.05, 0.18)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, py, pz)); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(tab)
    importa('wooden_stool_01', alvo=0.45, pos=(CAM['cab_vermelho'][0], CAM['cab_vermelho'][1] + 0.1, 0))
    fx, fy = CAM['fogo'][:2]
    importa('stone_fire_pit', alvo=0.9, eixo=0, pos=(fx, fy, 0))
    # tripé com caldeirão
    for k in range(3):
        a = math.radians(90 + 120 * k); px, py = fx + math.cos(a) * 0.5, fy + math.sin(a) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=1.25); t = bpy.context.object; t.data.materials.append(preto)
        t.location = ((px + fx) / 2, (py + fy) / 2, 0.55); d = Vector((fx - px, fy - py, 1.1)); t.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    pot = importa('pot_enamel_01', alvo=0.38, eixo=0, pos=(fx, fy, 0.38)); ferro = mat_simples('ferro', (0.025, 0.025, 0.03), 0.45, 0.5)
    for o in pot.children:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(ferro)
    # fogo: luz pontual laranja + chamas emissivas
    bpy.ops.object.light_add(type='POINT', location=(fx, fy, 0.45)); L = bpy.context.object; L.name = 'fogo_luz'
    L.data.energy = 270; L.data.color = (1.0, 0.45, 0.12); L.data.shadow_soft_size = 0.25
    # barris, caixotes, feno atrás do banco
    importa('wooden_barrels_01', alvo=1.0, pos=(1.25, 0.85, 0), rz=0.4)
    importa('wine_barrel_01', alvo=0.8, pos=(0.85, 0.35, 0), rz=0.2)
    cx = importa('old_military_crate', alvo=0.9, eixo=0, pos=(2.3, 1.4, 0), rz=0.3)
    importa('wooden_crate_01', alvo=0.6, pos=(-1.9, 1.2, 0), rz=-0.2)
    importa('wooden_crate_02', alvo=0.5, pos=(2.8, 0.2, 0), rz=0.9)
    importa('wooden_bucket_01', alvo=0.35, pos=(1.65, -0.6, 0))
    importa('wicker_basket_01', alvo=0.4, pos=(-1.6, -0.2, 0))
    for (x, y, rz) in ((1.9, 2.1, 0.1), (2.6, 2.4, 0.3), (-2.6, 2.6, -0.2), (3.4, 1.6, 0.6)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.75, location=(x, y, 0.28)); h = bpy.context.object
        h.rotation_euler = (0, math.pi / 2, rz); h.data.materials.append(feno)
    # tendas e bandeiras ao fundo
    for (x, y, l, p, a, rz) in ((-3.5, 6, 3.2, 3.5, 2.2, 0.2), (1.5, 8, 3.5, 4, 2.4, -0.1), (5.5, 6.5, 3, 3.2, 2.1, 0.4), (-7, 9, 4, 4, 2.6, 0.1),
                                 (8.5, 11, 4, 4, 2.6, -0.3), (-1.5, 14, 4, 4.5, 2.8, 0), (-12, 14, 4, 4, 2.6, 0.3), (12, 16, 4, 4, 2.7, 0.2),
                                 (4, 20, 4.5, 5, 3, 0.1), (-6, 22, 4.5, 5, 3, -0.2)):
        prisma_tenda((x * 1.3, y + 4.0, 0), l * 0.8, p * 0.8, a * 0.72, rz, lona if (x + y) % 2 < 1 else lona2)   # original: tendas menores e mais atrás
    for (x, y, h) in ((-2.4, 3.5, 5.5), (3.6, 4.5, 6.0), (-5.5, 7.5, 6.5), (6.5, 9, 7.0), (0.5, 12, 7.5), (-9, 12, 7), (9.5, 14, 7.5)):
        bandeira((x, y), h, madeira, preto)
    importa('wooden_lantern_01', alvo=0.35, pos=(-2.4, 3.3, 1.5))

CAMS_XY = np.array([CAM['frames'][k]['pos'][:2] for k in CAM['frames']])
def perto_cam(q, r=8.0): return np.min(np.hypot(CAMS_XY[:, 0] - q[0], CAMS_XY[:, 1] - q[1])) < r

def capim():
    """Tufos de capim dos dois lados da estrada (instâncias ligadas do glTF)."""
    g1 = importa('grass_medium_01', alvo=0.55); g2 = importa('grass_medium_02', alvo=0.55)
    g1.location = g2.location = (0, -200, 0)
    s = np.linspace(SEG[0], SEG[-1] + 2, 140); p, t = no_caminho(np.minimum(s, SEG[-1])); n = np.stack([-t[:, 1], t[:, 0]], -1)
    for i in range(len(s)):
        for lado in (-1, 1):
            for k in range(2):
                off = lado * random.uniform(3.2, 9.0) if lado < 0 else random.uniform(4.0, 9.0); q = p[i] + n[i] * off
                if np.hypot(q[0], q[1] - 0.5) < 4 or perto_cam(q): continue            # acampamento e câmera livres
                duplica(random.choice((g1, g2)), (q[0], q[1], 0), random.uniform(0, 6.28), random.uniform(0.7, 1.3))
    for k in range(260):
        q = (PTS[-1][0] - random.uniform(3.5, 14), random.uniform(-22, 6))
        if np.hypot(q[0], q[1] - 0.5) < 4 or perto_cam(q): continue
        duplica(random.choice((g1, g2)), (q[0], q[1], 0), random.uniform(0, 6.28), random.uniform(1.0, 2.0))
    for k in range(170):   # capim alto logo atrás do banco e da fogueira (no original passa da altura dos joelhos)
        q = (random.uniform(-7, 7), random.uniform(0.3, 7))
        if (abs(q[0]) < 3.2 and q[1] < 1.6) or perto_cam(q, 6.0): continue
        duplica(random.choice((g1, g2)), (q[0], q[1], 0), random.uniform(0, 6.28), random.uniform(1.3, 2.0))
    for k in range(0):
        importa('rock_07', alvo=random.uniform(0.15, 0.4), eixo=0, pos=(random.choice((-1, 1)) * random.uniform(1.0, 2.5) + PTS[-1][0], random.uniform(-20, -2), 0), rz=random.uniform(0, 6))

def fundo():
    """Montanhas azuladas e céu noturno com nuvens (a lua é posta na composição, na trilha medida)."""
    w = bpy.data.worlds.new('noite'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.07, 0.13, 1); cr.color_ramp.elements[1].color = (0.012, 0.02, 0.05, 1)
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.6
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    nub = nt.nodes.new('ShaderNodeValToRGB'); nub.color_ramp.elements[0].position = 0.5; nub.color_ramp.elements[1].position = 0.75
    nub.color_ramp.elements[0].color = (0, 0, 0, 1); nub.color_ramp.elements[1].color = (0.11, 0.13, 0.2, 1)
    ad = nt.nodes.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], cr.inputs['Fac'])
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], nub.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], ad.inputs[6]); nt.links.new(nub.outputs['Color'], ad.inputs[7]); nt.links.new(ad.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs['Color'].default_value = (0.30, 0.36, 0.55, 1); amb.inputs['Strength'].default_value = 0.25
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes['World Output']
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return
    # montanhas: faixa de picos a 150–250 m (desligado: o céu da composição traz as montanhas)
    mm = mat_simples('montanha', (0.07, 0.1, 0.17), 1.0, emis=(0.045, 0.05, 0.075), forca=1.0)
    bm = bmesh.new(); xs = np.linspace(-260, 260, 160)
    alt = 18 + 14 * np.sin(xs / 37) + 9 * np.sin(xs / 13 + 1) + 5 * np.sin(xs / 5.3)
    top = [bm.verts.new((x, 210 + 20 * math.sin(x / 50), h)) for x, h in zip(xs, alt)]
    bot = [bm.verts.new((x, 210 + 20 * math.sin(x / 50), -2)) for x in xs]
    for i in range(len(xs) - 1): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    me = bpy.data.meshes.new('montanhas'); bm.to_mesh(me); o = bpy.data.objects.new('montanhas', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mm)

def luzes():
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(200))); s = bpy.context.object
    s.data.energy = 0.7; s.data.color = (0.6, 0.7, 1.0); s.data.angle = math.radians(3)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(70), 0, math.radians(20))); s2 = bpy.context.object
    s2.data.energy = 0.25; s2.data.color = (0.5, 0.6, 1.0)

def camera():
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.angle_y = CAM['vfov']; c.clip_start = 0.02; c.clip_end = 1000
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o

def poe_camera(o, f):
    k = str(max(min(f, max(int(x) for x in CAM['frames'])), min(int(x) for x in CAM['frames'])))
    d = CAM['frames'][k]; yaw, pit = d['yaw'], d['pitch']
    fw = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)))
    rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw)
    M = Matrix((rt, up, -fw)).transposed()   # colunas: x=direita, y=cima, z=-frente
    o.matrix_world = Matrix.Translation(Vector(d['pos'])) @ M.to_4x4()

def poe_bomba(b, f):
    k = str(max(min(f, 135), 25)); s = S_F[int(k)]
    p, t = no_caminho(np.array([s])); p, t = p[0], t[0]
    b.location = (p[0], p[1], RB * 0.95)
    eixo = Vector((-t[1], t[0], 0)).normalized() * -1
    b.rotation_mode = 'AXIS_ANGLE'; b.rotation_axis_angle = (s / RB, eixo.x, eixo.y, eixo.z)
    return s

def render_cfg(res, amostras):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = amostras
    sc.cycles.use_denoising = True; sc.render.resolution_x = res; sc.render.resolution_y = int(res * 16 / 9); sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.3
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
    sc.cycles.use_adaptive_sampling = True

def main():
    a = sys.argv[1:]; nums = [x for i, x in enumerate(a) if x.isdigit() and (i == 0 or not a[i - 1].startswith('--'))]
    f0, f1 = (int(nums[0]), int(nums[1])) if len(nums) >= 2 else (25, 135); passo = int(nums[2]) if len(nums) >= 3 else 1
    res = int(a[a.index('--res') + 1]) if '--res' in a else 540
    amostras = int(a[a.index('--amostras') + 1]) if '--amostras' in a else 24
    saida = a[a.index('--saida') + 1] if '--saida' in a else f'{RAIZ}/_trab/v4/p2'
    os.makedirs(saida, exist_ok=True)
    limpa(); render_cfg(res, amostras)
    corr, base, u, v, _ = chao(); b = bomba(); torroes(); acampamento(); capim(); fundo(); luzes(); cam = camera()
    if '--salva' in a: bpy.ops.wm.save_as_mainfile(filepath=f'{saida}/cena2.blend')
    L = bpy.data.objects['fogo_luz']
    for f in range(f0, f1 + 1, passo):
        poe_camera(cam, f); s = poe_bomba(b, f); sulco(corr, base, u, v, s)
        L.data.energy = 270 * (1 + 0.15 * math.sin(f * 1.7) + 0.08 * math.sin(f * 4.1))
        bpy.context.scene.render.filepath = f'{saida}/{f:05d}.png'
        bpy.ops.render.render(write_still=True)
        print('frame', f, flush=True)

if __name__ == '__main__':
    main()
