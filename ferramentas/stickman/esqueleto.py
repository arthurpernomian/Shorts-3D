"""Esqueleto Mixamo no manequim e transferência das animações (vídeo 3).
1. medir(o): juntas medidas na malha do manequim (pose A, frente para -y, esquerda em +x), por fatias em z.
2. armar(o, nome): armação com os 22 ossos principais do Y Bot (sem dedos), nas juntas medidas, com pesos automáticos; a cabeça (ovo) vai presa ao osso Head.
   A orientação de repouso de cada osso é a do Y Bot girada pelo menor giro que leva a direção do osso do Y Bot à do manequim.
   Assim, copiar a rotação do Y Bot no mundo, osso a osso, já faz o manequim apontar cada membro para o mesmo lado: a diferença
   entre a pose T (Y Bot) e a pose A (manequim) é absorvida pelo repouso.
3. clip(fbx): lê o FBX frame a frame e devolve as rotações locais (quaternions) de cada osso do manequim e a posição do quadril,
   na escala do manequim. Guarda em _trab/manequim/clips/<nome>.npz.
Uso: blender -b --factory-startup -P ferramentas/stickman/esqueleto.py   (mede, arma, converte os 30 clipes e grava _trab/manequim/manequim_rig.blend)"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MIX = os.path.join(RAIZ, '_videos/mixamo'); TRAB = os.path.join(RAIZ, '_trab/manequim'); CLIPS = os.path.join(TRAB, 'clips')
P = 'mixamorig:'
OSSOS = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [l + b for l in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
PAI = dict(Spine='Hips', Spine1='Spine', Spine2='Spine1', Neck='Spine2', Head='Neck')
for l in ('Left', 'Right'): PAI.update({l + 'Shoulder': 'Spine2', l + 'Arm': l + 'Shoulder', l + 'ForeArm': l + 'Arm', l + 'Hand': l + 'ForeArm', l + 'UpLeg': 'Hips', l + 'Leg': l + 'UpLeg', l + 'Foot': l + 'Leg', l + 'ToeBase': l + 'Foot'})

def _verts(o):
    X = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', X); return X.reshape(-1, 3)

def medir(o):
    """Cabeça e ponta de cada osso, em metros, no espaço do manequim."""
    X = _verts(o); c, r = np.array(o['cabeca']), np.array(o['raios'])
    def fatia(z, cond, w=.010):
        s = X[(np.abs(X[:, 2] - z) < w) & cond(X)]; return (s.min(0) + s.max(0)) / 2      # meio da caixa da fatia
    # braço esquerdo (+x): na fatia, o grupo de vértices mais de fora, separado do tronco por um vão
    def braco(z):
        s = X[(np.abs(X[:, 2] - z) < .008) & (X[:, 0] > 0)]; xs = np.sort(s[:, 0]); g = np.where(np.diff(xs) > .015)[0]
        x0 = xs[g[-1] + 1] if len(g) else xs[0]; a = s[s[:, 0] >= x0]; return (a.min(0) + a.max(0)) / 2
    zs = np.arange(.76, 1.17, .02); B = np.array([braco(z) for z in zs])
    cima = B[zs > 1.06]; k = np.polyfit(cima[:, 2], cima[:, 0], 1); ky = np.polyfit(cima[:, 2], cima[:, 1], 1)      # braço de cima, prolongado até o ombro
    ombro = np.array([np.polyval(k, 1.31) - .012, np.polyval(ky, 1.31), 1.31])
    em = lambda z: np.array([np.interp(z, zs, B[:, 0]), np.interp(z, zs, B[:, 1]), z])
    cotovelo, punho = em(1.03), em(.875); ponta = em(.76); ponta[2] = .725
    perna = lambda z: fatia(z, lambda X: (X[:, 0] > .005))
    quadril, joelho, tornoz = perna(.80), perna(.46), perna(.085)
    quadril[0] = .088; quadril[1] = .0
    J = {}
    J['Hips'] = ([0, .0, .86], [0, .0, .96]); J['Spine'] = ([0, .0, .96], [0, -.004, 1.07]); J['Spine1'] = ([0, -.004, 1.07], [0, -.006, 1.19]); J['Spine2'] = ([0, -.006, 1.19], [0, .004, 1.37])
    J['Neck'] = ([0, .004, 1.37], [0, -.004, 1.465]); J['Head'] = ([0, -.004, 1.465], [0, c[1], c[2] + r[2]])
    J['LeftShoulder'] = ([.045, -.004, 1.34], list(ombro)); J['LeftArm'] = (list(ombro), list(cotovelo)); J['LeftForeArm'] = (list(cotovelo), list(punho)); J['LeftHand'] = (list(punho), list(ponta))
    J['LeftUpLeg'] = (list(quadril), list(joelho)); J['LeftLeg'] = (list(joelho), list(tornoz))
    pe = [tornoz[0] + .005, -.065, .028]; J['LeftFoot'] = (list(tornoz), pe); J['LeftToeBase'] = (pe, [pe[0] - .002, -.140, .022])
    for b in list(J):
        if b.startswith('Left'):
            h, t = J[b]; J['Right' + b[4:]] = ([-h[0], h[1], h[2]], [-t[0], t[1], t[2]])
    return {b: (V(h), V(t)) for b, (h, t) in J.items()}

def punhos(o, J, corte=.032):
    """Mãos de manequim de vitrine: a mão aberta sai a partir de `corte` metros do punho e entra um punho liso, peça separada
    (caixa arredondada com os nós e o polegar), como a cabeça-ovo. Devolve {lado: objeto}; o objeto vai preso ao osso da mão em armar()."""
    import bmesh; X = _verts(o); saida = {}; tira = np.zeros(len(X), bool); quadro = {}
    for lado in ('Left', 'Right'):
        w0, tip = np.array(J[lado + 'Hand'][0]), np.array(J[lado + 'Hand'][1]); d = (tip - w0) / np.linalg.norm(tip - w0)
        rel = X - w0; t = rel @ d; perp = rel - np.outer(t, d); sel = (t > -.01) & (t < .2) & (np.linalg.norm(perp, axis=1) < .09) & (np.sign(X[:, 0]) == (1 if lado == 'Left' else -1))
        H = X[sel & (t > .02) & (t < .08)] - w0; H -= H.mean(0); _, _, vt = np.linalg.svd(H - np.outer(H @ d, d), full_matrices=False); n = vt[1]      # menor espessura = normal da palma
        n -= d * (n @ d); n /= np.linalg.norm(n); n *= -1 if n[0] * (1 if lado == 'Left' else -1) > 0 else 1      # palma olha para o corpo
        lat = np.cross(d, n); lat *= 1 if lat[1] < 0 else -1      # lat aponta para a frente (-y): lado do polegar
        tira |= sel & (t > corte); quadro[lado] = (w0, d, n, lat)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(tira)[0]], context='VERTS')
    borda = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z < 1.0 and abs(e.verts[0].co.x) > .3]; bmesh.ops.holes_fill(bm, edges=borda, sides=0); bm.to_mesh(o.data); bm.free(); o.data.update()
    for lado, (w0, d, n, lat) in quadro.items():
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.)
        c = w0 + d * .062 + n * .006; R = np.array([.050, .047, .036])      # comprido (dedos dobrados), largo (4 nós), grosso
        for v in bm.verts:
            e = np.array(v.co); e = e / (np.abs(e) ** 3.2).sum() ** (1 / 3.2)      # caixa arredondada
            k = e * R; nos = .006 * max(0, e[0]) ** 4 * (1 + .6 * np.cos(4 * np.pi * (e[1] - .25))) * max(0, -e[2])      # nós dos dedos, na ponta e no dorso
            p = c + d * (k[0] + nos) + lat * k[1] + n * k[2]; v.co = V(p)
        b2 = bmesh.new(); bmesh.ops.create_uvsphere(b2, u_segments=24, v_segments=16, radius=1.)      # polegar deitado sobre os dedos, do lado da frente
        for v in b2.verts:
            e = np.array(v.co); p = w0 + d * .062 + lat * .036 + n * .030 + (d * .034 * e[0] + lat * .015 * e[1] + n * .013 * e[2]); v.co = V(p)
        me = bpy.data.meshes.new('punho_' + lado); bm.to_mesh(me); bm.free(); m2 = bpy.data.meshes.new('pol'); b2.to_mesh(m2); b2.free()
        bm = bmesh.new(); bm.from_mesh(me); bm.from_mesh(m2); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(m2)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ob = bpy.data.objects.new('punho_' + lado, me); bpy.context.collection.objects.link(ob)
        sub = ob.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 1; saida[lado] = ob
    o['punhos'] = [x.name for x in saida.values()]; return saida

def ybot():
    """Importa o Y Bot e devolve {osso: rotação de repouso no mundo (Matrix 3x3)} e a altura do quadril. Apaga o que importou."""
    antes = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(MIX, 'ybot.fbx')); novos = [o for o in bpy.data.objects if o not in antes]
    a = next(o for o in novos if o.type == 'ARMATURE'); W = a.matrix_world
    R = {b: (W.to_3x3() @ a.data.bones[P + b].matrix_local.to_3x3()).normalized() for b in OSSOS}
    hz = (W @ a.data.bones[P + 'Hips'].head_local).z
    for o in novos: bpy.data.objects.remove(o)
    return R, hz

def armar(o, nome='rig', Rs=None):
    """Cria a armação nas juntas medidas e prende o manequim (pesos automáticos) e o ovo (osso Head)."""
    if Rs is None: Rs, _ = ybot()
    J = medir(o); pun = punhos(o, J); ad = bpy.data.armatures.new(nome); a = bpy.data.objects.new(nome, ad); bpy.context.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT'); E = {}
    for b in OSSOS:
        h, t = J[b]; e = ad.edit_bones.new(P + b); d = (t - h).normalized(); y0 = Rs[b].col[1]
        giro = y0.rotation_difference(d).to_matrix(); M = (giro @ Rs[b]).to_4x4(); M.translation = h
        e.head = h; e.tail = h + d * (t - h).length; e.matrix = M; e.length = (t - h).length; E[b] = e
    for b in OSSOS:
        if b in PAI: E[b].parent = E[PAI[b]]; E[b].use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    pesos(o, a)
    ovo = bpy.data.objects[o['ovo']]; mw = ovo.matrix_world.copy(); ovo.parent = a; ovo.parent_type = 'BONE'; ovo.parent_bone = P + 'Head'; ovo.matrix_world = mw
    for lado, ob in pun.items(): mw = ob.matrix_world.copy(); ob.parent = a; ob.parent_type = 'BONE'; ob.parent_bone = P + lado + 'Hand'; ob.matrix_world = mw
    for pb in a.pose.bones: pb.rotation_mode = 'QUATERNION'
    a['rest'] = {b: list(a.data.bones[P + b].matrix_local.to_quaternion()) for b in OSSOS}; a['quadril_z'] = J['Hips'][0].z
    return a

def pesos(o, a, voxel=.010, escala=10.):
    """O calor de ossos falha na malha original (várias ilhas, escala pequena). Faz uma cópia fechada por voxel, 10 vezes maior,
    calcula os pesos automáticos nela e passa para a malha real pelo vértice mais próximo (interpolado na face)."""
    sel = lambda *xs: ([x.select_set(False) for x in bpy.context.selected_objects], [x.select_set(True) for x in xs])
    px = o.copy(); px.data = o.data.copy(); px.name = 'proxy'; bpy.context.collection.objects.link(px); px.vertex_groups.clear()
    r = px.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; sel(px); bpy.context.view_layer.objects.active = px; bpy.ops.object.modifier_apply(modifier='r')
    a2 = a.copy(); a2.data = a.data.copy(); bpy.context.collection.objects.link(a2); a2.scale = px.scale = (escala,) * 3; bpy.context.view_layer.update()
    sel(px, a2); bpy.context.view_layer.objects.active = a2; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    print('PESOS proxy:', len(px.data.vertices), 'vértices,', sum(1 for v in px.data.vertices if v.groups), 'com grupo')
    px.parent = None; px.scale = (1, 1, 1); bpy.context.view_layer.update()
    o.vertex_groups.clear()
    for g in px.vertex_groups: o.vertex_groups.new(name=g.name)
    dt = o.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = px; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'; sel(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='dt')
    bpy.data.objects.remove(px); bpy.data.objects.remove(a2)
    o.parent = a; m = o.modifiers.new('arm', 'ARMATURE'); m.object = a; o.modifiers.move(len(o.modifiers) - 1, 0)

def clip(nome, Rt, quadril_t, Rs=None, hz_s=None, forca=False):
    """Converte _videos/mixamo/<nome>.fbx. Rt: {osso: Quaternion de repouso do manequim}. Devolve dict(q=[F, nb, 4], loc=[F, 3]) em espaço de armação do manequim."""
    arq = os.path.join(CLIPS, nome + '.npz')
    if os.path.exists(arq) and not forca: d = np.load(arq); return dict(q=d['q'], loc=d['loc'])
    if Rs is None: Rs, hz_s = ybot()
    antes = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(MIX, nome + '.fbx')); novos = [o for o in bpy.data.objects if o not in antes]
    a = next(o for o in novos if o.type == 'ARMATURE'); ac = a.animation_data.action; f0, f1 = (int(round(x)) for x in ac.frame_range)
    s = bpy.context.scene; k = quadril_t / hz_s; Rq = {b: Quaternion(Rt[b]) for b in OSSOS}; Q, L = [], []
    for f in range(f0, f1 + 1):
        s.frame_set(f); W = a.matrix_world; mundo = {b: (W.to_3x3() @ a.pose.bones[P + b].matrix.to_3x3()).normalized().to_quaternion() for b in OSSOS}
        q = []
        for b in OSSOS:
            if b in PAI: x = Rq[b].inverted() @ Rq[PAI[b]] @ mundo[PAI[b]].inverted() @ mundo[b]      # Basis = Rest⁻¹ · Rest_pai · R_pai⁻¹ · R
            else: x = Rq[b].inverted() @ mundo[b]
            q.append(list(x.normalized()))
        Q.append(q); L.append(list((W @ a.pose.bones[P + 'Hips'].head) * k))
    for o in novos: bpy.data.objects.remove(o)
    Q, L = np.array(Q, np.float32), np.array(L, np.float32)
    for i in range(1, len(Q)):      # sem saltos de sinal entre frames
        Q[i] *= np.where((Q[i] * Q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    os.makedirs(CLIPS, exist_ok=True); np.savez(arq, q=Q, loc=L); return dict(q=Q, loc=L)

def pousar(a, q, loc):
    """Aplica um frame: q [nb, 4] locais; loc posição do quadril no espaço da armação."""
    rest = a['rest']; pbs = a.pose.bones
    for i, b in enumerate(OSSOS): pbs[P + b].rotation_quaternion = Quaternion(q[i])
    h = pbs[P + 'Hips']; R0 = Quaternion(rest['Hips']).to_matrix(); h.location = R0.inverted() @ (V(loc) - h.bone.head_local)

def mistura(c1, i1, c2, i2, t):
    """Mistura de dois frames (t de 0 a 1), por slerp osso a osso."""
    q = np.array([list(Quaternion(a).slerp(Quaternion(b), t)) for a, b in zip(c1['q'][i1], c2['q'][i2])]); return q, c1['loc'][i1] * (1 - t) + c2['loc'][i2] * t

if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(TRAB, 'manequim.blend'), load_ui=False)
    o = bpy.data.objects['manequim']; Rs, hz = ybot(); a = armar(o, 'rig', Rs)
    for b in ('Hips', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot'):
        x = a.data.bones[P + b]; print('OSSO', b, tuple(round(v, 3) for v in x.head_local), tuple(round(v, 3) for v in x.tail_local))
    sem = [v.index for v in o.data.vertices if not v.groups]; print('PESOS sem grupo:', len(sem))
    Rt = {b: Quaternion(a['rest'][b]) for b in OSSOS}
    nomes = sorted(f[:-4] for f in os.listdir(MIX) if f.endswith('.fbx') and f != 'ybot.fbx')
    for n in nomes: c = clip(n, Rt, a['quadril_z'], Rs, hz, forca=True); print('CLIP', n, c['q'].shape[0], 'frames')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TRAB, 'manequim_rig.blend'))
