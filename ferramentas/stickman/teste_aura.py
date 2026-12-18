import sys, os, math
sys.path.insert(0, 'C:/Users/Pichau/Desktop/Projetos/Shorts-3D/ferramentas/stickman')
import bpy, cena as C
from cena import V
from tinta import Tinta
from aura import aura, olhos
from manequim import material
bpy.ops.wm.open_mainfile(filepath='C:/Users/Pichau/Desktop/Projetos/Shorts-3D/_trab/manequim/manequim.blend', load_ui=False)
s = bpy.context.scene; o = bpy.data.objects['manequim']; ovo = bpy.data.objects[o['ovo']]; c, r = list(o['cabeca']), list(o['raios'])
b = o.copy(); bpy.context.collection.objects.link(b); ob = ovo.copy(); ob.data = ovo.data.copy(); bpy.context.collection.objects.link(ob); ob.parent = b
mb, mv = material('branco', (.80, .82, .88)), material('vermelho', (.55, .015, .012)); o.data.materials.append(mb); ovo.data.materials.append(mb); b.data = o.data.copy(); b.data.materials[0] = mv; ob.data.materials.append(mv)
o.location = (-.55, 0, 0); b.location = (.55, 0, 0); o.rotation_euler.z = math.radians(-14); b.rotation_euler.z = math.radians(14)
eb = olhos(ovo, c, r, 'branco', 'olhos_b'); ev = olhos(ob, c, r, 'vermelho', 'olhos_v'); eb.node_tree.nodes['Emission'].inputs[1].default_value = 9; ev.node_tree.nodes['Emission'].inputs[1].default_value = 9
C.mundo(True); s.world.node_tree.nodes['Background'].inputs[1].default_value = .3; C.escola()
C.luz('AREA', (0, -3, 3.2), (0, 0, 1.1), (1, .92, .85), 160, 2.5); C.luz('AREA', (-2.5, 2.5, 2.5), (0, 0, 1.3), (.55, .7, 1), 700, 1.5); C.luz('AREA', (2.6, 2.2, 2), (0, 0, 1.3), (1, .2, .1), 800, 1.5)
cam = C.camera((0, -3.6, 1.0), (0, 0, 1.0), 30); T, A = Tinta('t'), Tinta('a'); T.limpa(cam.location); A.limpa(cam.location)
def pts(ob_, dx):
    M = ob_.matrix_world; return [M @ V(p) for p in ((0, -.07, 1.57), (-.18, -.03, 1.40), (.18, -.03, 1.40), (-.30, -.03, 1.10), (.30, -.03, 1.10), (-.36, -.02, .85), (.36, -.02, .85), (0, -.02, 1.0), (-.1, 0, .5), (.1, 0, .5), (-.1, 0, .06), (.1, 0, .06))]
aura(T, A, cam.location, pts(o, 0), 'branco', 1., 4); aura(T, A, cam.location, pts(b, 0), 'vermelho', 1., 4); T.grava(); A.grava()
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 48; s.render.resolution_x, s.render.resolution_y = 720, 1280; s.view_settings.view_transform = 'Standard'; C.acabamento(.3)
s.render.filepath = 'C:/Users/Pichau/Desktop/Projetos/Shorts-3D/_trab/manequim/aura.png'; bpy.ops.render.render(write_still=True)
C.camera((-.62, -1.25, 1.50), (-.55, 0, 1.45), 40); s.render.filepath = 'C:/Users/Pichau/Desktop/Projetos/Shorts-3D/_trab/manequim/aura2.png'; bpy.ops.render.render(write_still=True)
