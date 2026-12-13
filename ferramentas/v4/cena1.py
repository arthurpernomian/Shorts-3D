# Plano 1 (frames 0–24) em Blender: morro com capim à esquerda, caminho de terra, poste com lanterna perto da câmera.
# Câmera medida no original: a lanterna (a ~2,3 m) anda ~22 px por frame → travelling de 0,026 m/frame para a direita;
# cabeça do herói 284→344 px (cabeça de 0,5 m a ~2,9 m); crista do morro de (0,360) a (760,1000) na tela no frame 0.
# Uso: blend/bin/python ferramentas/v4/cena1.py [f0 f1] [--res 540] [--amostras 16] [--saida _trab/v4/p1]
import bpy, bmesh, math, json, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import cena2 as C2

RAIZ = C2.RAIZ
VFOV = math.radians(60.0); FPX = 960 / math.tan(VFOV / 2); ALT = 1.05; PIT = math.radians(-4.0)
random.seed(3)

def camera_json():
    fr = {str(f): dict(pos=[0.026 * f, 0.0, ALT], yaw=0.0, pitch=PIT) for f in range(0, 25)}
    d = dict(vfov=VFOV, fpx=FPX, W=1080, H=1920, frames=fr)
    json.dump(d, open(f'{RAIZ}/desmontagens/dados/samurai_camera1.json', 'w'), indent=1); return d

def morro(m_capim):
    """Elevação ao fundo: crista de (-9; 13; 7) descendo até o chão em (1,5; 11,5), medida pela silhueta no frame 0."""
    bm = bmesh.new(); n = 30; ts = np.linspace(0, 1, n)
    cr = [(-6 + 7.5 * t, 12.5 - 1.0 * t, 6.0 * (1 - t)) for t in ts] + [(-14, 13.5, 9.0)]
    ts = list(ts) + [1.1]; n = len(cr)
    fr = [(x + 1.0, y - 4.5, 0.0) for x, y, z in cr]; tr = [(x - 2.0, y + 7.0, 0.0) for x, y, z in cr]
    A = [bm.verts.new(v) for v in fr]; B = [bm.verts.new(v) for v in cr]; Cc = [bm.verts.new(v) for v in tr]
    for i in range(n - 1):
        bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])); bm.faces.new((B[i], B[i + 1], Cc[i + 1], Cc[i]))
    me = bpy.data.meshes.new('morro'); bm.to_mesh(me); o = bpy.data.objects.new('morro', me); bpy.context.scene.collection.objects.link(o)
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 2; sub.render_levels = 2
    o.data.materials.append(m_capim)
    return fr, cr

def poste():
    madeira = C2.mat_simples('poste', (0.03, 0.025, 0.02), 0.7)
    x, y = -0.69, 2.22
    bpy.ops.mesh.primitive_cylinder_add(radius=0.028, depth=1.95, location=(x, y, 0.975)); bpy.context.object.data.materials.append(madeira)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.3, location=(x + 0.13, y, 1.88), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(madeira)
    # a lanterna em si é desenhada em 2D na composição (compor1.lanterna); aqui fica só a luz dela
    bpy.ops.object.light_add(type='POINT', location=(x + 0.24, y, 1.58)); L = bpy.context.object; L.data.energy = 60; L.data.color = (1.0, 0.6, 0.25); L.data.shadow_soft_size = 0.15

def cena():
    C2.limpa(); C2.render_cfg(540, 16)
    terra = C2.mat_simples('terra1', (0.26, 0.17, 0.11), 0.95)
    capim_m = bpy.data.materials.new('capim'); capim_m.use_nodes = True; nt = capim_m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; nz.inputs['Detail'].default_value = 10
    cr_ = nt.nodes.new('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].color = (0.06, 0.09, 0.06, 1); cr_.color_ramp.elements[1].color = (0.2, 0.25, 0.16, 1)
    nt.links.new(nz.outputs['Fac'], cr_.inputs['Fac']); nt.links.new(cr_.outputs['Color'], b.inputs['Base Color'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.6; nt.links.new(nz.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 200, 0)); bpy.context.object.data.materials.append(terra)
    pe, cr = morro(capim_m); poste()
    g1 = C2.importa('grass_medium_01', alvo=0.7); g2 = C2.importa('grass_medium_02', alvo=0.7); g1.location = g2.location = (0, -300, 0)
    for k in range(70):      # capim na base do morro
        i = random.randrange(len(pe) - 1); s_ = random.uniform(0.0, 0.25)
        q = np.array(pe[i]) + (np.array(cr[i]) - np.array(pe[i])) * s_
        C2.duplica(random.choice((g1, g2)), tuple(q), random.uniform(0, 6.3), random.uniform(0.8, 1.2))
    for k in range(140):     # capim alto à direita, atrás do herói (tela x 700–1080, profundidade 5–9 m)
        q = (random.uniform(1.3, 5.5), random.uniform(5, 10), 0)
        C2.duplica(random.choice((g1, g2)), q, random.uniform(0, 6.3), random.uniform(0.9, 1.3))
    w = bpy.data.worlds.new('noite1'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.3, 0.36, 0.55, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(20))); s = bpy.context.object
    s.data.energy = 0.7; s.data.color = (0.6, 0.7, 1.0)
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.angle_y = VFOV; c.clip_start = 0.05
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    return o

def main():
    a = sys.argv[1:]; nums = [x for i, x in enumerate(a) if x.isdigit() and (i == 0 or not a[i - 1].startswith('--'))]
    f0, f1 = (int(nums[0]), int(nums[1])) if len(nums) >= 2 else (0, 24)
    res = int(a[a.index('--res') + 1]) if '--res' in a else 540
    am = int(a[a.index('--amostras') + 1]) if '--amostras' in a else 16
    saida = a[a.index('--saida') + 1] if '--saida' in a else f'{RAIZ}/_trab/v4/p1'
    os.makedirs(saida, exist_ok=True)
    CJ = camera_json(); cam = cena(); C2.render_cfg(res, am)
    for f in range(f0, f1 + 1):
        d = CJ['frames'][str(f)]; yaw, pit = d['yaw'], d['pitch']
        fw = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)))
        rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw)
        cam.matrix_world = Matrix.Translation(Vector(d['pos'])) @ Matrix((rt, up, -fw)).transposed().to_4x4()
        bpy.context.scene.render.filepath = f'{saida}/{f:05d}.png'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)

if __name__ == '__main__':
    main()
