"""Manequim estilo vitrine (referência do dono em 17/12): corpo masculino do pacote CC0 "Human Base Meshes" do Blender Studio,
cabeça lisa em forma de ovo (sem orelhas nem rosto), fundida ao pescoço por voxel, e material brilhante. Grava _trab/manequim/manequim.blend com o objeto 'manequim'.
Uso: blender -b --factory-startup --disable-autoexec -P ferramentas/stickman/manequim.py [-- --teste]   (--teste renderiza os dois, vermelho e branco)"""
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector as V
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PACOTE = os.path.join(RAIZ, '_videos/base_corpos/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'); SAIDA = os.path.join(RAIZ, '_trab/manequim')
suave = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

def corpo():
    with bpy.data.libraries.load(PACOTE, link=False) as (de, para): para.objects = ['GEO-body_male_realistic']
    o = para.objects[0]; bpy.context.collection.objects.link(o); o.parent = None
    for m in list(o.modifiers):
        if m.type == 'MULTIRES': m.levels = m.render_levels = min(m.total_levels, 2)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    o.data.transform(o.matrix_world); o.matrix_world.identity();
    X = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', X); X = X.reshape(-1, 3); lo, hi = X.min(0), X.max(0); X -= [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]; o.data.vertices.foreach_set('co', X.ravel()); o.data.update()      # pés no chão, no centro
    o.name = o.data.name = 'manequim'; cintura(o); return o

def cintura(o, z0=.98, meia=.16, aperto=.20):
    """Cintura mais fina (pedido do dono, 17/12): aperta o tronco em x e y em volta de z0, sem tocar nos braços."""
    X = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', X); X = X.reshape(-1, 3)
    faixa = (np.abs(X[:, 2] - z0) < .03) & (np.abs(X[:, 0]) < .10); yc = (X[faixa, 1].min() + X[faixa, 1].max()) / 2
    w = suave(0, 1, 1 - np.abs(X[:, 2] - z0) / meia) * (1 - suave(.15, .19, np.abs(X[:, 0])))
    X[:, 0] *= 1 - aperto * w; X[:, 1] = yc + (X[:, 1] - yc) * (1 - .55 * aperto * w); o.data.vertices.foreach_set('co', X.ravel()); o.data.update()

def cabeca_ovo(o):
    """Como nos manequins de loja: a cabeça original sai, o pescoço é fechado e uma cabeça em ovo, peça separada, encaixa por cima dele.
    Devolve o centro e os raios do ovo; o ovo fica em o['ovo'] (nome do objeto)."""
    me = o.data; X = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); topo = X[:, 2].max()
    pesc = X[(np.abs(X[:, 2] - (topo - .20)) < .012) & (np.abs(X[:, 0]) < .08)]; ny = (pesc[:, 1].min() + pesc[:, 1].max()) / 2      # centro do pescoço
    c = np.array([0, ny + .008, topo - .146]); r = np.array([.074, .094, .104])      # largura, fundo, altura (cabeça de gente: ~15 x 19 x 22 cm)
    corte = topo - .212; bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z > corte and abs(v.co.x) < .17 and abs(v.co.y - c[1]) < .21) or (v.co.z > corte - .045 and abs(v.co.x) < .075 and v.co.y < ny - .03)], context='VERTS')      # cabeça e a parte de baixo do queixo
    borda = [x for x in bm.edges if x.is_boundary and x.verts[0].co.z > corte - .06]; bmesh.ops.holes_fill(bm, edges=borda, sides=0)
    for v in bm.verts:      # topo do pescoço afunila para dentro da cabeça, sem degrau na nuca
        if v.co.z > corte - .09 and v.co.x ** 2 + (v.co.y - ny) ** 2 < .1 ** 2:
            t = min(1, max(0, (v.co.z - corte + .09) / .09)) ** 2; v.co.x *= 1 - .22 * t; v.co.y = ny + (v.co.y - ny) * (1 - .30 * t)
    lo = min(v.co.z for v in bm.verts); alt = max(v.co.z for v in bm.verts) - lo; zc = lo + .50 * alt      # quadril liso, como manequim de vitrine
    vf = [v for v in bm.verts if abs(v.co.z - zc) < .075 * alt and abs(v.co.x) < .075 and v.co.y < .02]
    for _ in range(60): bmesh.ops.smooth_vert(bm, verts=vf, factor=.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=96, radius=1.)
    for v in bm.verts:      # crânio redondo e cheio atrás; embaixo afina para um queixo à frente (frente = -y)
        e = V(v.co); bx = max(0, -e.z) ** 1.5
        x = e.x * r[0] * (1 + .05 * max(0, e.z) - .26 * bx)
        y = e.y * r[1] * ((1 + .10 * max(0, e.z)) if e.y > 0 else 1) * (1 - (.20 if e.y > 0 else .16) * bx) - .030 * bx
        z = e.z * r[2] * (1 + .06 * max(0, -e.z) * max(0, -e.y)); v.co = V((c[0] + x, c[1] + y, c[2] + z))
    mo = bpy.data.meshes.new('ovo'); bm.to_mesh(mo); bm.free(); mo.polygons.foreach_set('use_smooth', [True] * len(mo.polygons))
    ovo = bpy.data.objects.new('ovo', mo); bpy.context.collection.objects.link(ovo); ovo.parent = o; o['ovo'] = ovo.name
    return c, r

def material(nome, cor, brilho=.16):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = brilho
    b.inputs['Coat Weight'].default_value = .65; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Subsurface Weight'].default_value = .05; b.inputs['Subsurface Radius'].default_value = (.4, .2, .2); return m

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); o = corpo(); c, r = cabeca_ovo(o); print('MANEQUIM', len(o.data.vertices), 'vértices; altura', round(o.dimensions.z, 3), 'cabeça', c.round(3), r)
    o['cabeca'] = list(c); o['raios'] = list(r); os.makedirs(SAIDA, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, 'manequim.blend'))
    if '--teste' in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cena as C; s = bpy.context.scene
        C.mundo(True); s.world.node_tree.nodes['Background'].inputs[1].default_value = .35; C.escola()
        b = o.copy(); bpy.context.collection.objects.link(b); ob = bpy.data.objects[o['ovo']].copy(); bpy.context.collection.objects.link(ob); ob.parent = b; o.location = (-.45, 0, 0); b.location = (.45, 0, 0); o.rotation_euler.z = math.radians(25); b.rotation_euler.z = math.radians(-25)
        mb, mv = material('branco', (.80, .82, .88)), material('vermelho', (.55, .015, .012)); o.data.materials.append(mb); bpy.data.objects[o['ovo']].data.materials.append(mb); b.data = o.data.copy(); b.data.materials[0] = mv; ob.data = ob.data.copy(); ob.data.materials[0] = mv
        C.luz('AREA', (2.5, -3, 3.2), (0, 0, 1.1), (1, .92, .85), 420, 2.5); C.luz('AREA', (-2.5, 2.5, 2.5), (0, 0, 1.3), (.45, .6, 1), 600, 1.5); C.luz('AREA', (2.6, 2.2, 2), (0, 0, 1.3), (1, .25, .12), 600, 1.5)
        s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 48; s.render.resolution_x, s.render.resolution_y = 720, 1280; s.view_settings.view_transform = 'Standard'; C.acabamento(.2)
        o.location = (0, 0, 0); o.rotation_euler.z = 0; b.location = (3, 3, 0)      # um só, de frente e de lado
        for i, (p, a, mm) in enumerate((((0, -4.2, 1.0), (0, 0, .95), 35), ((4.2, 0, 1.0), (0, 0, .95), 35), ((0, -1.1, 1.55), (0, 0, 1.5), 50), ((1.1, -.3, 1.55), (0, -.03, 1.5), 50))):
            C.camera(p, a, mm); s.render.filepath = os.path.join(SAIDA, f'teste{i}.png'); bpy.ops.render.render(write_still=True)
