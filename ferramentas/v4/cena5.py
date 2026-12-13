# Tenda do capitão (planos 5 e 6, frames 266–468) no Blender.
# Levantada no original: teto de lona em duas águas com caibros de bambu, abertura no fundo (muralha e montanhas lá fora),
# placa com emblema sobre a abertura, tapete vermelho com borda azul e medalhão, braseiro e baú vermelho à esquerda,
# armadura vermelha, planta e biombo à direita. Personagens entram na composição (2D, nas trilhas medidas).
# Uso: blender-python ferramentas/v4/cena5.py F0 F1 [--res 540] [--amostras 16] [--saida DIR] [--teste]
import bpy, bmesh, math, json, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import cena2 as C2

RAIZ = C2.RAIZ
random.seed(5)
VFOV = C2.CAM['vfov']; FPX = C2.CAM['fpx']
L_T, P_T, BEIRAL, CUME = 3.2, 5.0, 2.4, 4.6          # meia largura, meia profundidade, altura do beiral e do cume (m)

# ------------------------------------------------------------------ câmeras (posição, ponto mirado), por frame-chave
CAM5 = [(266, (0.2, -4.6, 1.35), (0.2, 4.0, 1.35)), (372, (0.2, -4.2, 1.35), (0.2, 4.0, 1.35))]
CAM6 = [(373, (-0.9, -1.8, 1.2), (1.0, 4.5, 1.45)), (468, (-0.8, -1.5, 1.2), (1.0, 4.5, 1.45))]

def camera_frame(f):
    ks = CAM5 if f <= 372 else CAM6
    a, b = ks[0], ks[-1]; t = (f - a[0]) / max(b[0] - a[0], 1); t = t * t * (3 - 2 * t)
    p = np.array(a[1]) * (1 - t) + np.array(b[1]) * t; m = np.array(a[2]) * (1 - t) + np.array(b[2]) * t
    d = m - p; yaw = math.atan2(d[0], d[1]); pit = math.atan2(d[2], math.hypot(d[0], d[1]))
    return p, yaw, pit

def camera_json():
    fr = {}
    for f in range(266, 469):
        p, yaw, pit = camera_frame(f); fr[str(f)] = dict(pos=p.tolist(), yaw=yaw, pitch=pit)
    d = dict(vfov=VFOV, fpx=FPX, W=1080, H=1920, frames=fr)
    json.dump(d, open(f'{RAIZ}/desmontagens/dados/samurai_camera5.json', 'w'), indent=1); return d

# ------------------------------------------------------------------ tapete (textura desenhada em código)
def textura_tapete(caminho):
    import cv2
    W, H = 1200, 1500; im = np.zeros((H, W, 3), np.uint8); im[:] = (40, 30, 150)          # vermelho (BGR)
    cv2.rectangle(im, (0, 0), (W - 1, H - 1), (70, 40, 30), 90)                           # borda azul-escura
    cv2.rectangle(im, (70, 70), (W - 71, H - 71), (60, 170, 225), 8)                       # filete dourado
    cv2.rectangle(im, (115, 115), (W - 116, H - 116), (60, 170, 225), 4)
    for k in range(0, W, 120):                                                             # florzinhas na borda
        for y in (45, H - 45): cv2.circle(im, (k + 60, y), 10, (60, 170, 225), -1)
    for k in range(0, H, 120):
        for x in (45, W - 45): cv2.circle(im, (x, k + 60), 10, (60, 170, 225), -1)
    cx, cy = W // 2, int(H * 0.55)
    pts = []                                                                               # medalhão recortado azul
    for a in np.linspace(0, 2 * math.pi, 400):
        r = 330 + 38 * math.cos(8 * a); pts.append((cx + r * math.cos(a), cy + r * 0.86 * math.sin(a)))
    cv2.fillPoly(im, [np.array(pts, np.int32)], (75, 45, 35)); cv2.polylines(im, [np.array(pts, np.int32)], True, (60, 170, 225), 6)
    cv2.ellipse(im, (cx, cy), (190, 165), 0, 0, 360, (40, 30, 150), -1); cv2.ellipse(im, (cx, cy), (190, 165), 0, 0, 360, (60, 170, 225), 8)
    for k in range(8):                                                                     # flor do centro
        a = k * math.pi / 4; cv2.ellipse(im, (int(cx + 80 * math.cos(a)), int(cy + 70 * math.sin(a))), (55, 28), math.degrees(a), 0, 360, (50, 140, 235), -1)
    cv2.circle(im, (cx, cy), 45, (40, 30, 150), -1); cv2.circle(im, (cx, cy), 45, (60, 170, 225), 5)
    for (x0, y0, x1, y1) in ((150, 150, 330, 380), (W - 150, 150, W - 330, 380), (150, H - 150, 330, H - 380), (W - 150, H - 150, W - 330, H - 380)):
        cv2.line(im, (x0, y0), (x1, y1), (60, 170, 225), 5); cv2.circle(im, (x1, y1), 14, (60, 170, 225), -1)
    cv2.imwrite(caminho, im)

def mat_imagem(nome, caminho, rough=0.9):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(caminho)
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; return m

# ------------------------------------------------------------------ peças
def caixa(loc, esc, m, rz=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rz)); o = bpy.context.object; o.scale = esc
    o.data.materials.append(m); bpy.ops.object.transform_apply(scale=True); return o

def cilindro(p0, p1, r, m, seg=10):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return o

def tenda():
    lona = C2.mat_simples('lona_t', (0.40, 0.37, 0.40), 0.95)
    bambu = C2.mat_simples('bambu', (0.55, 0.38, 0.12), 0.6)
    madeira = C2.mat_simples('madeira_t', (0.16, 0.08, 0.05), 0.7)
    azul = C2.mat_simples('faixa_azul', (0.05, 0.07, 0.16), 0.8)
    # piso e tapete
    caixa((0, 0, -0.02), (2 * L_T + 1, 2 * P_T + 1, 0.04), madeira)
    tp = f'{RAIZ}/_trab/v4/tapete.png'; textura_tapete(tp)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.3, 0.0, 0.005)); t = bpy.context.object; t.scale = (4.4, 7.0, 1)
    t.data.materials.append(mat_imagem('tapete', tp))
    # paredes laterais e faixa azul do beiral
    for s in (-1, 1):
        caixa((s * L_T, 0, BEIRAL / 2), (0.05, 2 * P_T, BEIRAL), lona)
        caixa((s * (L_T - 0.03), 0, BEIRAL - 0.12), (0.04, 2 * P_T, 0.24), azul)
    # fundo com abertura (x ±1.7, z 0.5–2.0)
    caixa((-(1.7 + (L_T - 1.7) / 2), P_T, BEIRAL / 2), (L_T - 1.7, 0.05, BEIRAL), lona)
    caixa(((1.7 + (L_T - 1.7) / 2), P_T, BEIRAL / 2), (L_T - 1.7, 0.05, BEIRAL), lona)
    caixa((0, P_T, 0.25), (3.4, 0.05, 0.5), lona); caixa((0, P_T, 2.2), (3.4, 0.05, 0.4), lona)
    caixa((0, P_T - 0.03, 2.03), (3.5, 0.06, 0.08), madeira); caixa((0, P_T - 0.03, 0.5), (3.5, 0.06, 0.06), madeira)
    for s in (-1, 1): caixa((s * 1.72, P_T - 0.03, 1.25), (0.07, 0.06, 1.55), madeira)
    # empena do fundo (triângulo acima do beiral)
    bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-L_T, P_T, BEIRAL), (L_T, P_T, BEIRAL), (0, P_T, CUME))]; bm.faces.new(v)
    me = bpy.data.meshes.new('empena'); bm.to_mesh(me); o = bpy.data.objects.new('empena', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(lona)
    # teto em duas águas
    for s in (-1, 1):
        bm = bmesh.new(); v = [bm.verts.new(q) for q in ((s * L_T, -P_T - 1, BEIRAL), (s * L_T, P_T, BEIRAL), (0, P_T, CUME), (0, -P_T - 1, CUME))]
        bm.faces.new(v); me = bpy.data.meshes.new('teto'); bm.to_mesh(me); o = bpy.data.objects.new('teto', me)
        bpy.context.scene.collection.objects.link(o); o.data.materials.append(lona)
    # caibros de bambu (do cume ao beiral), cumeeira e terças
    for y in np.arange(-P_T - 1, P_T + 0.01, 1.05):
        for s in (-1, 1): cilindro((0, y, CUME - 0.05), (s * L_T, y, BEIRAL - 0.05), 0.035, bambu)
    cilindro((0, -P_T - 1, CUME - 0.06), (0, P_T, CUME - 0.06), 0.05, bambu)
    for s in (-1, 1):
        for k in (0.35, 0.7): cilindro((s * L_T * k, -P_T - 1, CUME - (CUME - BEIRAL) * k - 0.08), (s * L_T * k, P_T, CUME - (CUME - BEIRAL) * k - 0.08), 0.03, bambu)
    # placa com emblema acima da abertura
    caixa((0, P_T - 0.06, 2.55), (1.3, 0.05, 0.5), madeira)
    caixa((0, P_T - 0.09, 2.55), (1.15, 0.02, 0.38), C2.mat_simples('placa', (0.55, 0.45, 0.3), 0.7))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.025, location=(0, P_T - 0.11, 2.55), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(madeira)

def fora():
    """O que se vê pela abertura: a muralha da cidade lá fora (o céu e as montanhas entram na composição)."""
    pedra = C2.mat_simples('pedra_f', (0.45, 0.40, 0.33), 0.85)
    caixa((0, P_T + 9, 0.8), (40, 1.2, 1.6), pedra)
    for k in range(-8, 9): caixa((k * 2.4, P_T + 9, 1.85), (1.3, 1.2, 0.5), pedra)
    caixa((0, P_T + 30, -0.02), (200, 60, 0.04), C2.mat_simples('chao_f', (0.12, 0.13, 0.1), 0.9))

def adereços():
    verm = C2.mat_simples('laca', (0.45, 0.04, 0.03), 0.35); ouro = C2.mat_simples('ouro', (0.8, 0.55, 0.15), 0.3, 0.8)
    madeira = C2.mat_simples('madeira_a', (0.18, 0.09, 0.05), 0.6); preto = C2.mat_simples('ferro', (0.04, 0.04, 0.045), 0.4, 0.6)
    brasa = C2.mat_simples('brasa', (1, 0.4, 0.1), emis=(1.0, 0.35, 0.08), forca=12)
    # baú/estante vermelha à esquerda, no fundo
    caixa((-2.55, 4.0, 0.55), (0.9, 0.7, 1.1), verm); caixa((-2.55, 4.0, 1.12), (0.95, 0.75, 0.05), ouro)
    for z in (0.35, 0.75): caixa((-2.55, 3.64, z), (0.8, 0.02, 0.03), ouro)
    # braseiro à esquerda, na frente do baú
    for (x, y) in ((-2.0, 2.0), (1.9, 1.0)):
        cilindro((x, y, 0), (x, y, 0.45), 0.04, preto)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=(x, y, 0.55)); b = bpy.context.object; b.scale = (1, 1, 0.35); b.data.materials.append(preto)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(x, y, 0.62)); b = bpy.context.object; b.scale = (1, 1, 0.18); b.data.materials.append(brasa)
        bpy.ops.object.light_add(type='POINT', location=(x, y, 0.9)); L = bpy.context.object; L.data.energy = 25; L.data.color = (1, 0.5, 0.18)
    # armadura vermelha num cavalete, à direita do fundo
    caixa((2.2, 4.1, 1.25), (0.55, 0.35, 0.7), verm); caixa((2.2, 4.1, 0.75), (0.6, 0.38, 0.35), verm)
    for s in (-1, 1): caixa((2.2 + s * 0.38, 4.1, 1.45), (0.25, 0.3, 0.3), verm)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(2.2, 4.1, 1.8)); bpy.context.object.data.materials.append(verm)
    cilindro((2.2, 4.1, 0), (2.2, 4.1, 0.6), 0.03, madeira)
    # planta (folhas verdes) e biombo à direita
    folha = C2.mat_simples('folha', (0.05, 0.3, 0.08), 0.6)
    for k in range(9):
        a = k * 0.7; cilindro((2.75, 3.0, 0.3), (2.75 + 0.5 * math.cos(a), 3.0 + 0.3 * math.sin(a), 1.3 + 0.3 * random.random()), 0.07, folha, seg=4)
    cilindro((2.75, 3.0, 0), (2.75, 3.0, 0.35), 0.18, C2.mat_simples('vaso', (0.25, 0.2, 0.15), 0.7))
    tela = C2.mat_simples('biombo', (0.75, 0.7, 0.55), 0.8)
    for k in range(4): caixa((1.4 + k * 0.45, 4.65 - k * 0.12, 0.9), (0.44, 0.03, 1.8), tela, rz=-0.25 * (k % 2))
    # mesinha baixa com pergaminho no meio-direita
    caixa((1.35, 1.3, 0.22), (0.7, 0.4, 0.06), madeira); caixa((1.35, 1.3, 0.1), (0.6, 0.32, 0.2), madeira)
    cilindro((1.05, 1.3, 0.28), (1.65, 1.3, 0.28), 0.04, C2.mat_simples('rolo', (0.8, 0.15, 0.1), 0.6))
    # lanternas de papel nos cantos do fundo
    papel = C2.mat_simples('papel', (1, 0.8, 0.5), emis=(1.0, 0.7, 0.35), forca=4)
    for x in (-2.9, 2.9):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(x, 4.5, 1.9)); o = bpy.context.object; o.scale = (1, 1, 1.3); o.data.materials.append(papel)
        bpy.ops.object.light_add(type='POINT', location=(x, 4.3, 1.9)); L = bpy.context.object; L.data.energy = 20; L.data.color = (1, 0.65, 0.3)

def luzes():
    w = bpy.data.worlds.new('noite5'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.3, 0.36, 0.55, 1); bg.inputs['Strength'].default_value = 0.12
    bpy.ops.object.light_add(type='AREA', location=(0, -1.0, 4.0)); L = bpy.context.object; L.data.energy = 25; L.data.size = 4
    L.data.color = (1.0, 0.82, 0.62)                                   # luz geral quente de dentro da tenda (vinda de cima)
    bpy.ops.object.light_add(type='AREA', location=(0, -5.5, 1.8), rotation=(math.radians(90), 0, 0)); L = bpy.context.object
    L.data.energy = 18; L.data.size = 3; L.data.color = (0.95, 0.85, 0.8)   # preenchimento frontal
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(180))); s = bpy.context.object
    s.data.energy = 0.6; s.data.color = (0.6, 0.7, 1.0)

def main():
    a = sys.argv[1:]; nums = [x for i, x in enumerate(a) if x.isdigit() and (i == 0 or not a[i - 1].startswith('--'))]
    f0, f1 = (int(nums[0]), int(nums[1])) if len(nums) >= 2 else (266, 468)
    res = int(a[a.index('--res') + 1]) if '--res' in a else 540
    am = int(a[a.index('--amostras') + 1]) if '--amostras' in a else 16
    saida = a[a.index('--saida') + 1] if '--saida' in a else f'{RAIZ}/_trab/v4/p5'
    passo = int(a[a.index('--passo') + 1]) if '--passo' in a else 1
    os.makedirs(saida, exist_ok=True)
    CJ = camera_json()
    C2.limpa(); C2.render_cfg(res, am)
    tenda(); fora(); adereços(); luzes()
    c = bpy.data.cameras.new('cam5'); c.sensor_fit = 'VERTICAL'; c.angle_y = VFOV; c.clip_start = 0.05; c.clip_end = 500
    cam = bpy.data.objects.new('cam5', c); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    for f in range(f0, f1 + 1, passo):
        d = CJ['frames'][str(f)]; yaw, pit = d['yaw'], d['pitch']
        fw = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)))
        rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw)
        cam.matrix_world = Matrix.Translation(Vector(d['pos'])) @ Matrix((rt, up, -fw)).transposed().to_4x4()
        bpy.context.scene.render.filepath = f'{saida}/{f:05d}.png'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)

if __name__ == '__main__':
    main()
