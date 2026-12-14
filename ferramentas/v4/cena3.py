# Plano 3 (frames 120–198) em Blender: a grua sobe do acampamento, voa sobre o exército (milhares de tendas e fogueiras),
# passa rente a um morro, cruza campos com estradas e árvores, desce sobre a vila e o campo de flores até a muralha.
# Orientação da câmera: vem da lua medida em cada frame (a lua está no infinito: az ≈ −1°, el ≈ 9,5°, validados no plano 2).
# Trajetória: pontos-chave desenhados a partir das alturas aparentes no original, ligados por spline; até o 127 é a câmera
# resolvida do plano 2 (continuidade exata).
# Uso: blend/bin/python ferramentas/v4/cena3.py [f0 f1] [--res 540] [--amostras 16] [--saida _trab/v4/p3]
import bpy, bmesh, math, json, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import cena2 as C2

RAIZ = C2.RAIZ; CAM2 = C2.CAM
LUA = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_lua.json'))
FPX = CAM2['fpx']; VFOV = CAM2['vfov']
AZ_LUA, EL_LUA = math.radians(-1.0), math.radians(9.5)
random.seed(11); np.random.seed(11)

# ------------------------------------------------------------------ câmera
# zonas (m, ao longo de +y): acampamento/exército -40..60, morro y 75 (sob a câmera no 148), campos 90–290,
# vila A 280–330 (sob a câmera no 168), flores 362–402, muralha 360.5, vila B 402–428; luzes distantes além de 560.
# 128–140 medidos pela cabeça do soldado vermelho (posição na tela + tamanho, orientação pela lua): a câmera RECUA e sobe.
CHAVES = [(127, (0.10, -7.6, 0.72)), (128, (0.10, -7.87, 1.18)), (130, (0.13, -8.38, 1.53)), (132, (0.17, -9.29, 2.12)),
          (134, (0.23, -10.8, 3.2)), (136, (0.5, -15.2, 5.9)), (140, (0.15, -21.9, 12.3)), (144, (0.5, 0.0, 22.0)),
          (148, (1.5, 45.0, 28.0)), (152, (2.0, 100.0, 30.0)), (156, (2.5, 135.0, 28.0)), (160, (3.0, 172.0, 25.0)),
          (164, (3.0, 222.0, 20.0)), (168, (2.0, 285.0, 14.0)), (172, (2.0, 322.0, 8.0)), (176, (1.5, 359.5, 5.2)),
          (182, (1.2, 360.4, 4.2)), (188, (1.0, 360.6, 3.4)), (192, (0.8, 358.5, 3.0)), (196, (0.5, 357.0, 2.75)), (198, (0.4, 356.6, 2.7))]
# fim do voo (176–198): a câmera quase para em cima da muralha (y 360.5), desce e recua um pouco para o adarve;
# a muralha só entra por baixo no 192 e as flores (fora, y 361–430) e a vila B (402–428) ficam do outro lado

# plano 4 (199–265): a lua fica parada na tela, então a câmera não gira; a posição sai da cabeça do herói
# (trilha heroi_muralha, cabeça 0.5 m, fixa em (-0.09, 358.55, 2.58)): recua um pouco e desce até ~0.8 m acima do adarve
CHAVES4 = [(198, (0.4, 356.6, 2.7)), (205, (0.36, 356.3, 2.31)), (211, (0.34, 356.19, 2.13)), (217, (0.34, 356.15, 2.08)),
           (241, (0.38, 356.09, 2.06)), (253, (0.48, 355.94, 2.02)), (265, (0.47, 355.96, 2.03))]

def pos4(f):
    ks = [k for k, _ in CHAVES4]; f = min(max(f, ks[0]), ks[-1]); i = max(j for j in range(len(ks)) if ks[j] <= f)
    if i == len(ks) - 1: return np.array(CHAVES4[i][1])
    t = (f - ks[i]) / (ks[i + 1] - ks[i]); t = t * t * (3 - 2 * t)
    return np.array(CHAVES4[i][1]) * (1 - t) + np.array(CHAVES4[i + 1][1]) * t

def catmull(f):
    ks = [k for k, _ in CHAVES]; ps = [np.array(p) for _, p in CHAVES]
    if f <= ks[0]: return ps[0]
    if f >= ks[-1]: return ps[-1]
    i = max(j for j in range(len(ks)) if ks[j] <= f); t = (f - ks[i]) / (ks[i + 1] - ks[i])
    p0 = ps[max(i - 1, 0)]; p1 = ps[i]; p2 = ps[i + 1]; p3 = ps[min(i + 2, len(ps) - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

def lua_xy(f):
    ks = sorted(int(k) for k in LUA if 100 <= int(k) <= 192); f = min(max(f, ks[0]), ks[-1])
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f); t = 0 if a == b else (f - a) / (b - a)
    return [x + (y - x) * t for x, y in zip(LUA[str(a)], LUA[str(b)])]

def orientacao(f):
    """Guinada e inclinação que põem a lua (direção fixa) no ponto medido da tela (sem rolagem)."""
    x, y, _ = lua_xy(f); mr = (x - 540) / FPX; mu = -(y - 960) / FPX; mf = 1.0
    n = math.sqrt(mr * mr + mu * mu + 1); mr, mu, mf = mr / n, mu / n, mf / n
    R = math.hypot(mf, mu); p = math.asin(max(-1, min(1, math.sin(EL_LUA) / R))) - math.atan2(mu, mf)
    h = mf * math.cos(p) - mu * math.sin(p); yaw = AZ_LUA - math.atan2(mr, h)
    return yaw, p

def camera_json():
    fr = {}
    for f in range(120, 266):
        if f >= 199:
            yaw, pit = orientacao(198); fr[str(f)] = dict(pos=pos4(f).tolist(), yaw=yaw, pitch=pit); continue
        if f <= 127:
            d = CAM2['frames'][str(f)]; fr[str(f)] = dict(pos=d['pos'], yaw=d['yaw'], pitch=d['pitch']); continue
        yaw, pit = orientacao(f); fr[str(f)] = dict(pos=catmull(f).tolist(), yaw=yaw, pitch=pit)
    for f in range(121, 128):   # funde a orientação resolvida com a da lua para não haver salto no 128
        w = (f - 120) / 8; y2, p2 = orientacao(f); d = fr[str(f)]
        d['yaw'] = d['yaw'] * (1 - w) + y2 * w; d['pitch'] = d['pitch'] * (1 - w) + p2 * w
    d = dict(vfov=VFOV, fpx=FPX, W=1080, H=1920, frames=fr)
    json.dump(d, open(f'{RAIZ}/desmontagens/dados/samurai_camera3.json', 'w'), indent=1); return d

# ------------------------------------------------------------------ peças instanciáveis
def colecao(nome):
    c = bpy.data.collections.new(nome); return c

def tenda_obj(mat):
    bm = bmesh.new(); L, P, A = 1.6, 2.0, 1.5
    v = [bm.verts.new(c) for c in ((-L, -P, 0), (L, -P, 0), (0, -P, A), (-L, P, 0), (L, P, 0), (0, P, A))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)): bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new('tenda_i'); bm.to_mesh(me); o = bpy.data.objects.new('tenda_i', me); o.data.materials.append(mat); return o

def arvore_obj(m_tronco, m_copa):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.25, radius2=0.18, depth=2.5, matrix=Matrix.Translation((0, 0, 1.25)))
    me = bpy.data.meshes.new('tronco'); bm.to_mesh(me); t = bpy.data.objects.new('tronco', me); t.data.materials.append(m_tronco)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.0, matrix=Matrix.Translation((0, 0, 3.6)) @ Matrix.Diagonal((1.3, 1.3, 0.75, 1)))
    me = bpy.data.meshes.new('copa'); bm.to_mesh(me); c = bpy.data.objects.new('copa', me); c.data.materials.append(m_copa)
    for p in c.data.polygons: p.use_smooth = True
    return [t, c]

def luz_obj(mat):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.35)
    me = bpy.data.meshes.new('luz_i'); bm.to_mesh(me); o = bpy.data.objects.new('luz_i', me); o.data.materials.append(mat); return o

def flor_obj(mat):
    bm = bmesh.new()
    for k in range(5):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.035, matrix=Matrix.Translation((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), random.uniform(0.7, 1.15))))
    me = bpy.data.meshes.new('flor_i'); bm.to_mesh(me); o = bpy.data.objects.new('flor_i', me); o.data.materials.append(mat); return o

def talos_obj(mat):
    bm = bmesh.new()
    for k in range(6):
        dx, dy = random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12); h = random.uniform(0.6, 1.1)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=0.03, radius2=0.004, depth=h,
                              matrix=Matrix.Translation((dx, dy, h / 2)) @ Matrix.Rotation(random.uniform(-0.25, 0.25), 4, 'X'))
    me = bpy.data.meshes.new('talos_i'); bm.to_mesh(me); o = bpy.data.objects.new('talos_i', me); o.data.materials.append(mat); return o

def espalha(nome, objs, pontos, esc=(0.8, 1.2)):
    """Instancia os objetos-fonte em muitos pontos de uma vez (instâncias nos vértices de uma malha: rápido)."""
    me = bpy.data.meshes.new(nome + '_pts'); me.from_pydata([tuple(p) for p in pontos], [], []); me.update()
    pai = bpy.data.objects.new(nome + '_pts', me); bpy.context.scene.collection.objects.link(pai)
    pai.instance_type = 'VERTS'
    s_ = sum(esc) / 2
    for o in objs:
        bpy.context.scene.collection.objects.link(o); o.parent = pai; o.scale = (s_, s_, s_)

# ------------------------------------------------------------------ terreno
def altura(x, y):
    """Relevo suave fora do acampamento (o acampamento e a estrada ficam planos)."""
    plano = np.clip((np.abs(y - 0) - 40) / 60, 0, 1) * np.clip(1 - (y - 260) / 20, 0, 1) + np.clip((y - 520) / 80, 0, 1)
    return np.clip((y - 560) * 0.07, 0, None) + plano * (3.0 * np.sin(x / 47) * np.sin(y / 61) + 1.5 * np.sin(x / 19 + y / 23))

def terreno():
    m = bpy.data.materials.new('campos'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 0.025
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].color = (0.07, 0.10, 0.06, 1); e[1].color = (0.15, 0.17, 0.12, 1); e.new(0.5).color = (0.10, 0.14, 0.08, 1)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.3
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(vo.outputs['Color'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.95
    n = 260; xs = np.linspace(-1500, 1500, n); ys = np.linspace(-300, 2600, n)
    X, Y = np.meshgrid(xs, ys); Z = altura(X, Y) - 0.02
    me = bpy.data.meshes.new('terreno'); verts = np.stack([X, Y, Z], -1).reshape(-1, 3)
    faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    me.from_pydata(verts.tolist(), [], faces); me.update(); o = bpy.data.objects.new('terreno', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    # estradas: faixas de malha que seguem o relevo
    estr = C2.mat_simples('estrada', (0.09, 0.075, 0.065), 0.95)
    for (x0, y0, x1, y1) in ((0, 60, 0, 340), (-300, 140, 300, 155), (-300, 215, 300, 230), (-30, 90, -120, 330), (40, 90, 140, 330), (-300, 290, 300, 298)):
        L = math.hypot(x1 - x0, y1 - y0); nn = int(L / 4); t = np.linspace(0, 1, nn)
        cx = x0 + (x1 - x0) * t; cy = y0 + (y1 - y0) * t; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        vs = []
        for sgn in (-1, 1):
            px, py = cx + sgn * nx * 2.5, cy + sgn * ny * 2.5; vs.append(np.stack([px, py, altura(px, py) + 0.12], -1))
        verts = np.concatenate(vs); faces = [(i, i + 1, nn + i + 1, nn + i) for i in range(nn - 1)]
        me = bpy.data.meshes.new('estrada'); me.from_pydata(verts.tolist(), [], faces); me.update()
        r = bpy.data.objects.new('estrada', me); bpy.context.scene.collection.objects.link(r); r.data.materials.append(estr)
    return o

def morros():
    mm = C2.mat_simples('morro3', (0.10, 0.14, 0.10), 0.9)
    for (x, y, r, h) in ((-10, 95, 16, 8), (-50, 80, 12, 6), (40, 200, 22, 12), (-40, 240, 20, 11), (90, 280, 30, 15), (-110, 190, 35, 18), (-250, 700, 60, 28), (260, 800, 70, 30), (-60, 1100, 80, 35)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=20, location=(x, y, 0)); o = bpy.context.object
        o.scale = (r, r, h); o.data.materials.append(mm); bpy.ops.object.shade_smooth()

def exercito():
    lona = C2.mat_simples('lona3', (0.22, 0.21, 0.19), 0.9); lona2 = C2.mat_simples('lona3b', (0.12, 0.13, 0.15), 0.9)
    fogo = C2.mat_simples('fogo3', (1, 0.6, 0.2), emis=(1.0, 0.45, 0.12), forca=6)
    pts = []
    while len(pts) < 700:
        x, y = random.uniform(-90, 90), random.uniform(-40, 62)
        if abs(x) < 10 and -15 < y < 14: continue              # o acampamento principal
        if math.hypot(x + 10, y - 95) < 17: continue  # o morro
        pts.append((x, y, float(altura(np.array(x), np.array(y)))))
    espalha('tenda', [tenda_obj(lona)], pts[:450], (0.5, 0.6)); espalha('tenda_b', [tenda_obj(lona2)], pts[450:], (0.5, 0.6))
    perto = [(x + random.uniform(-3, 3), y + random.uniform(-3, 3), z + 0.3) for x, y, z in random.sample(pts, 260)]
    espalha('luz', [luz_obj(fogo)], perto, (0.7, 1.4))
    bandeira = C2.mat_simples('bandeira3', (0.8, 0.8, 0.76), 0.8); haste = C2.mat_simples('haste3', (0.05, 0.04, 0.03), 0.9)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, 1.6)) @ Matrix.Diagonal((0.06, 0.06, 3.2, 1)))
    me = bpy.data.meshes.new('haste'); bm.to_mesh(me); h = bpy.data.objects.new('haste', me); h.data.materials.append(haste)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0.45, 0, 2.6)) @ Matrix.Diagonal((0.8, 0.03, 1.1, 1)))
    me = bpy.data.meshes.new('pano'); bm.to_mesh(me); pn = bpy.data.objects.new('pano', me); pn.data.materials.append(bandeira)
    espalha('bandeira', [h, pn], [p for p in random.sample(pts, 90)], (1, 1))
    for k in range(30):
        x, y, z = perto[k]; bpy.ops.object.light_add(type='POINT', location=(x, y, z + 1.5))
        L = bpy.context.object; L.data.energy = 300; L.data.color = (1, 0.5, 0.15); L.data.shadow_soft_size = 1
    # o "vale cheio de luzes" ao fundo, até as montanhas
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.6)
    me = bpy.data.meshes.new('luz_longe'); bm.to_mesh(me); ll = bpy.data.objects.new('luz_longe', me)
    ll.data.materials.append(C2.mat_simples('fogo_longe', (1, 0.6, 0.3), emis=(1.0, 0.55, 0.25), forca=1.2))
    longe = []
    while len(longe) < 2200:
        x, y = random.uniform(-1400, 1400), random.uniform(560, 2500)
        if abs(x) > 300 + (y - 560) * 0.6: continue
        longe.append((x, y, float(altura(np.array(x), np.array(y))) + 1))
    espalha('luz_longe', [ll], longe, (1, 1))

def campos_e_vila():
    tr = C2.mat_simples('tronco3', (0.08, 0.06, 0.04), 0.9); cp = C2.mat_simples('copa3', (0.06, 0.1, 0.06), 0.9)
    arv = []
    for k in range(500):
        x, y = random.uniform(-250, 250), random.uniform(90, 340)
        if math.hypot(x + 10, y - 95) < 18: continue
        arv.append((x, y, float(altura(np.array(x), np.array(y)))))
    for k in range(45):   # fileiras ao longo da estrada central
        y = 90 + k * 5.5; x = random.choice((-7, 7)) + random.uniform(-1, 1)
        arv.append((x, y, float(altura(np.array(x), np.array(y)))))
    for k in range(140):   # árvores em volta da vila B, atrás das flores
        x, y = random.uniform(-130, 130), random.uniform(398, 500); arv.append((x, y, float(altura(np.array(x), np.array(y)))))
    espalha('arvore', arv_objs := arvore_obj(tr, cp), arv, (0.7, 1.3))
    # vila: casas com telhado e janelas acesas
    parede = C2.mat_simples('parede', (0.45, 0.38, 0.28), 0.9); telha = C2.mat_simples('telha', (0.12, 0.13, 0.17), 0.7)
    jan = C2.mat_simples('janela', (1, 0.7, 0.3), emis=(1.0, 0.62, 0.2), forca=8)
    casas = [(random.uniform(-45, 45), random.uniform(280, 330)) for _ in range(14)] + \
            [(random.uniform(-40, 40), random.uniform(402, 428)) for _ in range(9)]
    for x, y in casas:
        z = float(altura(np.array(x), np.array(y)))
        if abs(x) < 6: x += 14
        w, p, h = random.uniform(6, 10), random.uniform(5, 7), random.uniform(3, 4)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2)); c = bpy.context.object; c.scale = (w, p, h); c.data.materials.append(parede)
        bm = bmesh.new(); vv = [bm.verts.new(q) for q in ((-w / 2 - 0.6, -p / 2 - 0.6, 0), (w / 2 + 0.6, -p / 2 - 0.6, 0), (0, -p / 2 - 0.6, 2.2), (-w / 2 - 0.6, p / 2 + 0.6, 0), (w / 2 + 0.6, p / 2 + 0.6, 0), (0, p / 2 + 0.6, 2.2))]
        for fc in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)): bm.faces.new([vv[i] for i in fc])
        me = bpy.data.meshes.new('telhado'); bm.to_mesh(me); t = bpy.data.objects.new('telhado', me); bpy.context.scene.collection.objects.link(t)
        t.location = (x, y, z + h); t.data.materials.append(telha); t.rotation_euler = (0, 0, random.choice((0, math.pi / 2)) * 0)
        for j in range(3):
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x - w / 3 + j * w / 3, y - p / 2 - 0.02, z + h * 0.5), rotation=(math.pi / 2, 0, 0))
            q = bpy.context.object; q.scale = (0.9, 0.9, 1); q.data.materials.append(jan)
    # campo de flores brancas até a muralha
    branco = C2.mat_simples('flor', (0.42, 0.43, 0.42), 0.8)   # no original as flores ficam cinza-claras na noite
    fl = [(random.uniform(-60, 60), random.uniform(362.5, 402), 0.0) for _ in range(26000)]
    fl = [(x, y, float(altura(np.array(x), np.array(y)))) for x, y, _ in fl]
    espalha('flor', [flor_obj(branco), talos_obj(C2.mat_simples('talo', (0.08, 0.12, 0.07), 0.9))], fl, (0.8, 1.4))

def muralha():
    """Muralha medida no plano 4: adarve (piso de lajes) em z 1.2, parapeito do lado de fora até 2.0 e ameias até 2.6."""
    def pedra_mat(nome, c1, c2, esc):
        m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = esc; br.inputs['Mortar Size'].default_value = 0.012
        br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (0.12, 0.11, 0.1, 1)
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
        nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85; return m
    piso = pedra_mat('lajes', (0.42, 0.38, 0.33), (0.36, 0.32, 0.28), 0.9)
    pedra = pedra_mat('pedra', (0.40, 0.36, 0.31), (0.33, 0.30, 0.26), 2.2)
    def caixa(loc, esc, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = esc; o.data.materials.append(m)
        bpy.ops.object.transform_apply(scale=True); return o
    caixa((0, 355.5, 0.6), (200, 11.0, 1.2), piso)            # adarve, de y 350 a 361
    caixa((0, 361.1, 1.6), (200, 1.0, 0.8), pedra)            # parapeito de fora (topo 2.0)
    caixa((0, 361.1, 2.04), (200, 1.12, 0.08), piso)          # capa do parapeito
    for k in range(-40, 41):                                   # ameias
        caixa((k * 2.6 + 1.3, 361.1, 2.38), (1.4, 1.05, 0.6), pedra)
        caixa((k * 2.6 + 1.3, 361.1, 2.71), (1.5, 1.15, 0.07), piso)
    # lanterna na muralha à esquerda: luz quente que lava as pedras (lida nas ameias do original)
    bpy.ops.object.light_add(type='POINT', location=(-3.2, 359.8, 2.9)); L = bpy.context.object
    L.data.energy = 120; L.data.color = (1.0, 0.55, 0.2); L.data.shadow_soft_size = 0.3

def mundo():
    w = bpy.data.worlds.new('noite3'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.3, 0.36, 0.55, 1); bg.inputs['Strength'].default_value = 0.25
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(80), 0, math.radians(181))); s = bpy.context.object
    s.data.energy = 0.8; s.data.color = (0.6, 0.7, 1.0); s.data.angle = math.radians(2)

def main():
    a = sys.argv[1:]; nums = [x for i, x in enumerate(a) if x.isdigit() and (i == 0 or not a[i - 1].startswith('--'))]
    f0, f1 = (int(nums[0]), int(nums[1])) if len(nums) >= 2 else (120, 198)
    res = int(a[a.index('--res') + 1]) if '--res' in a else 540
    am = int(a[a.index('--amostras') + 1]) if '--amostras' in a else 16
    saida = a[a.index('--saida') + 1] if '--saida' in a else f'{RAIZ}/_trab/v4/p3'
    os.makedirs(saida, exist_ok=True)
    CJ = camera_json()
    C2.limpa(); C2.render_cfg(res, am)
    # o capim também fica longe do caminho da grua (128–140), senão um tufo gigante entra na frente da câmera
    C2.CAMS_XY = np.vstack([C2.CAMS_XY, np.array([catmull(f)[:2] for f in range(128, 141)])])
    corr, base, u, v, _ = C2.chao(); b = C2.bomba(); C2.torroes(); C2.acampamento(); C2.capim()
    C2.sulco(corr, base, u, v, C2.S_F[104]); C2.poe_bomba(b, 104)
    terreno(); morros(); exercito(); campos_e_vila(); muralha(); mundo()
    # milhares de pontinhos emissivos não precisam ser amostrados como luz (era o que deixava o frame em ~3.5 min)
    for m in bpy.data.materials:
        if m.name.startswith(('fogo', 'janela', 'brasa', 'papel')): m.cycles.emission_sampling = 'NONE'
    sc = bpy.context.scene; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1
    bpy.context.scene.camera = None
    c = bpy.data.cameras.new('cam3'); c.sensor_fit = 'VERTICAL'; c.angle_y = VFOV; c.clip_start = 0.05; c.clip_end = 5000
    cam = bpy.data.objects.new('cam3', c); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    for f in range(f0, f1 + 1):
        d = CJ['frames'][str(f)]; yaw, pit = d['yaw'], d['pitch']
        fw = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)))
        rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw)
        cam.matrix_world = Matrix.Translation(Vector(d['pos'])) @ Matrix((rt, up, -fw)).transposed().to_4x4()
        bpy.context.scene.render.filepath = f'{saida}/{f:05d}.png'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)

if __name__ == '__main__':
    main()
