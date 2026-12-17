"""Stickman com barra de raiva: personagens, escola e as duas imagens de prova.
Uso: blender -b --factory-startup -P ferramentas/stickman/cena.py -- bullying|raio [--escala 50] [--saida _trab/stickman]
Medidas em metros. Cada boneco é descrito por alvos (mãos, pés, quadril); cotovelo e joelho saem por IK,
para os membros manterem sempre o mesmo comprimento. Serve também para animar depois."""
import bpy, math, random, sys, os, argparse
from mathutils import Vector as V, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = random.Random(7)

# ---------- materiais ----------
def mat(nome, cor, rug=.7, emi=0, borda=None, forca_borda=0, ruido=0, alfa=1):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug
    if emi: b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = emi
    if borda:   # contorno de luz garantido na silhueta
        w = n.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .5
        p = n.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 5
        k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = forca_borda
        l.new(w.outputs['Facing'], p.inputs[0]); l.new(p.outputs[0], k.inputs[0]); l.new(k.outputs[0], b.inputs['Emission Strength'])
        b.inputs['Emission Color'].default_value = (*borda, 1)
    if ruido:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = ruido; t.inputs['Detail'].default_value = 8
        g = n.new('ShaderNodeNewGeometry'); l.new(g.outputs['Position'], t.inputs['Vector'])
        c = n.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = .3; c.color_ramp.elements[1].position = .7
        c.color_ramp.elements[0].color = (*[x * .8 for x in cor], 1); c.color_ramp.elements[1].color = (*[min(1, x * 1.15) for x in cor], 1)
        l.new(t.outputs[0], c.inputs[0]); l.new(c.outputs[0], b.inputs['Base Color'])
    if alfa < 1:
        b.inputs['Alpha'].default_value = alfa; m.surface_render_method = 'BLENDED'
    return m

# ---------- geometria ----------
def obj_malha(nome, vs, fs, m, liso=False):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if liso: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o

def caixa(c, t, m, rot=(0, 0, 0), bisel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object
    o.scale = t; bpy.ops.object.transform_apply(location=False, rotation=False); o.data.materials.append(m)
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 3
    return o

def esfera(c, r, m, esc=(1, 1, 1), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=seg, ring_count=seg // 2); o = bpy.context.object
    o.scale = esc; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def tubo(pts, raio, m, raios=None, suave=False, nome='tubo'):
    cu = bpy.data.curves.new(nome, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = raio; cu.bevel_resolution = 8; cu.use_fill_caps = True
    s = cu.splines.new('NURBS' if suave else 'POLY'); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = raios[i] if raios else 1
    if suave: s.order_u = 4; s.use_endpoint_u = True; s.resolution_u = 10
    o = bpy.data.objects.new(nome, cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o

def ik(a, b, l1, l2, polo):
    """Junta do meio entre a e b; devolve (junta, ponta alcançável)."""
    d = b - a; L = max(1e-4, min(d.length, (l1 + l2) * .999)); u = d.normalized(); b = a + u * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x))
    p = polo - u * polo.dot(u); p = p.normalized() if p.length > 1e-4 else u.orthogonal().normalized()
    return a + u * x + p * h, b

def olho(centro, r, Mrot, lado, humor, m):
    """Desenho do olho projetado na cabeça. humor: medo, raiva, susto."""
    cx, cz, rx, rz = lado * .36, .06, .20, .29
    if humor == 'susto': rx, rz = .2, .33
    corte = {'raiva': (.08, -.80), 'medo': (.12, .70), 'susto': (9, 0), 'deboche': (.02, -.15), 'calmo': (.16, -.08)}[humor]
    cont = []
    for i in range(40):
        t = 2 * math.pi * i / 40; x, z = rx * math.cos(t), rz * math.sin(t)
        # x*lado > 0 é o canto externo; a pálpebra inclinada dá a expressão
        z = min(z, corte[0] * rz / .29 - corte[1] * x * lado)
        cont.append((x, z))
    mx = sum(p[0] for p in cont) / 40; mz = sum(p[1] for p in cont) / 40
    vs, fs = [], []
    def proj(x, z):
        X, Z = cx + x, cz + z; Y = math.sqrt(max(.01, 1 - X * X - Z * Z)); return centro + Mrot @ (V((X, Y, Z)) * r * 1.015)
    vs.append(proj(mx, mz)); aneis = 6
    for k in range(1, aneis + 1):
        for x, z in cont: f = k / aneis; vs.append(proj(mx + (x - mx) * f, mz + (z - mz) * f))
    for i in range(40): fs.append((0, 1 + i, 1 + (i + 1) % 40))
    for k in range(aneis - 1):
        for i in range(40):
            a = 1 + k * 40; j = (i + 1) % 40; fs.append((a + i, a + 40 + i, a + 40 + j, a + j))
    return obj_malha('olho', vs, fs, m, True)

def boneco(pos, giro, alt, pose, m, molho, humor, esp=1.0, cab=1.0):
    """pose em unidades da altura, no espaço do boneco: x direita, y frente, z cima."""
    G = Matrix.Rotation(giro, 3, 'Z'); P = lambda v: V(pos) + G @ (V(v) * alt)
    D = lambda v: G @ V(v)
    q, pe = P(pose['quadril']), P(pose['pescoco']); r = .034 * alt * esp
    eixo = (pe - q).normalized(); lat = D((1, 0, 0)); ombro = q + (pe - q) * .90
    tubo([q, (q + pe) / 2 + D(pose.get('curva', (0, 0, 0))) * alt, pe], r * 1.15, m, suave=True); esfera(q, r * 1.15, m)
    rc = .125 * alt * cab
    olhar = D(pose['olhar']).normalized(); dc = D(pose.get('cabeca', (0, .15, 1))).normalized(); c = pe + dc * rc * 1.05
    z = (dc - olhar * dc.dot(olhar)).normalized(); x = olhar.cross(z); Mr = Matrix((x, olhar, z)).transposed()
    esfera(c, rc, m, seg=64)
    for s in (-1, 1): olho(c, rc, Mr, s, humor, molho)
    for s, k in ((-1, 'e'), (1, 'd')):
        o = ombro + lat * s * .03 * alt
        j, mao = ik(o, P(pose['mao_' + k]), .185 * alt, .19 * alt, D(pose.get('polo_mao_' + k, (s * .6, -1, -.4))))
        tubo([o, j, mao], r, m); [esfera(p, r * f, m) for p, f in ((o, 1), (j, 1), (mao, 1.35))]
        h = q + lat * s * .025 * alt
        j, p = ik(h, P(pose['pe_' + k]), .235 * alt, .235 * alt, D(pose.get('polo_pe_' + k, (s * .25, 1, .2))))
        tubo([h, j, p], r, m); [esfera(a, r, m) for a in (h, j, p)]
        bico = p + D(pose.get('bico_' + k, (s * .15, 1, 0))).normalized() * .06 * alt; tubo([p, bico], r, m); esfera(bico, r, m)
    return dict(cabeca=c, rc=rc, pescoco=pe, quadril=q, G=G)

def fita(pts, larg, m, normal):
    """Tira de tecido com torção e dobras."""
    cu = [V(p) for p in pts]; vs, fs, N = [], [], 60
    def cat(t):
        t *= len(cu) - 1; i = min(int(t), len(cu) - 2); f = t - i; g = lambda k: cu[max(0, min(len(cu) - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    for i in range(N + 1):
        t = i / N; p = cat(t); tg = (cat(min(1, t + .01)) - cat(max(0, t - .01))).normalized()
        n = V(normal).cross(tg).normalized(); n = Quaternion(tg, .5 * math.sin(t * 7)) @ n
        for k in range(5): vs.append(p + n * larg * (.7 + .5 * t) * (k / 4 - .5) + tg.cross(n) * .012 * math.sin(k * 1.6 + t * 14))
    for i in range(N):
        for k in range(4): a = i * 5 + k; fs.append((a, a + 1, a + 6, a + 5))
    o = obj_malha('cachecol', vs, fs, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .012; return o

# ---------- barra de raiva ----------
def retangulo(w, h, e, m, x0=0, y=0, rr=None):
    cu = bpy.data.curves.new('ret', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = e
    s = cu.splines.new('POLY'); r = min(rr or h / 2, w / 2, h / 2); pts = []
    for cx, cy, a in ((w - r, h / 2 - r, 0), (r, h / 2 - r, 90), (r, -h / 2 + r, 180), (w - r, -h / 2 + r, 270)):
        pts += [(x0 + cx + r * math.cos(math.radians(a + k * 9)), cy + r * math.sin(math.radians(a + k * 9))) for k in range(11)]
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 0, 1)
    s.use_cyclic_u = True; o = bpy.data.objects.new('ret', cu); bpy.context.collection.objects.link(o); cu.materials.append(m); o.location.z = y; return o

def texto(t, tam, m, alinha='CENTER', extr=.0, contorno=0):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = t; cu.size = tam; cu.align_x = alinha; cu.align_y = 'CENTER'; cu.extrude = extr; cu.offset = contorno
    cu.font = bpy.data.fonts.load(os.path.join(RAIZ, 'assets/fontes/Nunito-Black.ttf'), check_existing=True)
    o = bpy.data.objects.new('txt', cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o

def barra(centro, w, nivel, cam):
    h = w * .17; cor = (1, .55, .02) if nivel < .5 else (1, .2, .01) if nivel < .9 else (1, .01, .015)
    e = bpy.data.objects.new('barra', None); bpy.context.collection.objects.link(e)
    esc = mat('barra_fundo', (.01, .01, .012), .5); bra = mat('barra_aro', (.9, .9, .9), .5, 1.0); ch = mat('barra_cor', cor, .5, 1.1)
    ps = [retangulo(w + h * .5, h * 1.5, .004, bra, -h * .25, 0), retangulo(w + h * .28, h * 1.28, .004, esc, -h * .14, .01)]
    ps.append(retangulo(max(h, w * nivel), h, .004, ch, 0, .02))
    br = mat('barra_brilho', (1, .6, .4), .5, 1.0); ps.append(retangulo(max(h, w * nivel) - h * .7, h * .16, .002, br, h * .35, .03)); ps[-1].location.y = h * .25
    for p in ps: p.location.x = -w / 2; p.parent = e
    t = texto('RAIVA', h * .95, bra, 'LEFT'); t.location = (-w / 2, h * 1.35, .02); t.parent = e
    t = texto(f'{round(nivel * 100)}%', h * .95, ch if nivel >= .9 else bra, 'RIGHT'); t.location = (w / 2, h * 1.35, .02); t.parent = e
    for o in [x for x in e.children if x.data.name.startswith('txt')]:
        c = texto(o.data.body, o.data.size, esc, o.data.align_x, contorno=.007); c.location = o.location - V((0, 0, .006)); c.parent = e
    e.location = centro; e.rotation_euler = cam.rotation_euler; return e

# ---------- mundo ----------
def mundo(raio):
    w = bpy.data.worlds.new('ceu'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']; g = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Generated'], s.inputs[0])
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 6); l.new(g.outputs['Generated'], mp.inputs[0])
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.2; t.inputs['Detail'].default_value = 7; t.inputs['Distortion'].default_value = .6; l.new(mp.outputs[0], t.inputs['Vector'])
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .55; k.inputs[2].default_value = -.27; l.new(t.outputs[0], k.inputs[0])
    a = n.new('ShaderNodeMath'); l.new(k.outputs[0], a.inputs[0]); l.new(s.outputs['Z'], a.inputs[1])
    c = n.new('ShaderNodeValToRGB'); l.new(a.outputs[0], c.inputs[0]); l.new(c.outputs[0], bg.inputs[0]); cr = c.color_ramp
    cores = [(0, (1, .42, .1)), (.14, (.85, .2, .035)), (.36, (.28, .05, .035)), (.7, (.045, .015, .035))] if not raio else \
            [(0, (.75, .12, .03)), (.12, (.42, .03, .015)), (.34, (.11, .008, .012)), (.7, (.015, .004, .01))]
    cr.elements[0].position, cr.elements[0].color = cores[0][0], (*cores[0][1], 1); cr.elements[1].position, cr.elements[1].color = cores[-1][0], (*cores[-1][1], 1)
    for p, cor in cores[1:-1]: cr.elements.new(p).color = (*cor, 1)
    bg.inputs[1].default_value = .8 if raio else 1.1

def escola():
    piso = mat('piso', (.16, .13, .13), .85, ruido=1.3); caixa((0, 0, -.1), (80, 80, .2), piso)
    junta = mat('junta', (.035, .03, .035), .9); linha = mat('linha', (.55, .5, .42), .8, ruido=3)
    for i in range(-12, 13):
        caixa((i * 2, 0, .001), (.035, 50, .004), junta); caixa((0, i * 2, .001), (50, .035, .004), junta)
    tubo([(3.6 * math.cos(a * math.pi / 40), 3.6 * math.sin(a * math.pi / 40), -.045) for a in range(81)], .05, linha)   # quadra
    par = mat('parede', (.30, .13, .09), .85, ruido=1.1); lage = mat('laje', (.13, .085, .08), .8); esc = mat('vidro', (.03, .03, .045), .25); ac = mat('vidro_aceso', (1, .55, .18), .5, 1.6)
    caixa((0, 15, 3.6), (30, 3, 7.2), par); caixa((0, 14.6, 7.35), (31, 4.2, .35), lage); caixa((0, 13.4, 3.55), (30, .3, .25), lage)
    for a in range(2):
        for i in range(-6, 7):
            if a == 0 and abs(i) < 1: continue
            x = i * 2.2; z = 1.9 + a * 3.3
            caixa((x, 13.46, z), (1.6, .14, 1.75), lage); caixa((x, 13.38, z), (1.4, .06, 1.55), ac if R.random() < .3 else esc)
            caixa((x, 13.33, z), (.07, .06, 1.6), lage); caixa((x, 13.33, z + .15), (1.45, .06, .07), lage)
    caixa((0, 13.3, 1.35), (2.4, .2, 2.7), lage); caixa((-.53, 13.2, 1.25), (.95, .1, 2.4), esc); caixa((.53, 13.2, 1.25), (.95, .1, 2.4), esc)
    t = texto('ESCOLA', .85, mat('letreiro', (1, .8, .55), .6, .7), extr=.06); t.location = (0, 13.15, 3.55); t.rotation_euler = (math.pi / 2, 0, 0)
    fe = mat('ferro', (.05, .045, .055), .5); aro = mat('aro', (.7, .12, .03), .5); tab = mat('tabela', (.6, .55, .5), .7)
    for s in (-1, 1):   # cesta e grade
        caixa((s * 6, 8.5, 1.7), (.16, .16, 3.4), fe); caixa((s * 6, 8.25, 3.5), (1.9, .08, 1.2), tab, bisel=.02); caixa((s * 6, 8.2, 3.35), (.7, .03, .5), aro)
        bpy.ops.mesh.primitive_torus_add(location=(s * 6, 7.85, 3.05), major_radius=.26, minor_radius=.022); bpy.context.object.data.materials.append(aro)
        for i in range(20): caixa((s * 10, -7 + i, 1.2), (.06, .06, 2.4), fe)
        for z in (.3, 1.3, 2.35): caixa((s * 10, 2.5, z), (.05, 20, .06), fe)

def material_escolar(pos, centro=None, alto=0):
    """Caderno ou livro. Com alto > 0 ele levita."""
    c = R.choice([(.05, .16, .42), (.5, .09, .06), (.6, .38, .05), (.07, .28, .16)])
    z = R.uniform(0, 6.3); rot = (R.uniform(-.9, .9), R.uniform(-.9, .9), z) if alto else (0, 0, z)
    p = V(pos) + V((0, 0, alto + .03)); M = Matrix.Translation(p) @ V((0, 0, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    capa = mat('capa', c, .6); pap = mat('papel', (.75, .7, .62), .8); e = bpy.data.objects.new('livro', None); bpy.context.collection.objects.link(e)
    for o in (caixa((0, 0, .022), (.22, .3, .008), capa), caixa((0, 0, -.022), (.22, .3, .008), capa), caixa((.004, 0, 0), (.2, .285, .036), pap), caixa((-.108, 0, 0), (.008, .3, .05), capa)): o.parent = e
    e.location = p; e.rotation_euler = rot; return e

def mochila(pos, rot):
    a = mat('mochila', (.04, .14, .42), .7, ruido=9); b = mat('mochila2', (.02, .06, .2), .7); e = bpy.data.objects.new('mochila', None); bpy.context.collection.objects.link(e)
    ps = [caixa((0, 0, 0), (.34, .18, .42), a, bisel=.07), caixa((0, -.11, -.07), (.25, .08, .2), b, bisel=.03), tubo([(-.06, .0, .2), (-.04, 0, .28), (.04, 0, .28), (.06, 0, .2)], .012, b, suave=True)]
    for s in (-1, 1): ps.append(tubo([(s * .1, .08, .18), (s * .13, .2, .1), (s * .12, .2, -.08), (s * .12, .08, -.18)], .02, b, suave=True))
    for o in ps: o.parent = e
    e.location = pos; e.rotation_euler = rot; return e

def pedra(p, r, m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=p); o = bpy.context.object
    for v in o.data.vertices: v.co *= R.uniform(.68, 1.15)
    o.scale = (1, R.uniform(.6, 1), R.uniform(.5, .9)); o.rotation_euler = [R.uniform(0, 6) for _ in range(3)]; o.data.materials.append(m); return o

def zigue(a, b, n, amp):
    pts = [V(a)]
    for i in range(1, n):
        f = i / n; env = min(1, 4 * (1 - f)) ; pts.append(V(a).lerp(V(b), f) + V((R.uniform(-1, 1), R.uniform(-.4, .4), R.uniform(-.25, .25))) * amp * env)
    return pts + [V(b)]

def raio(alvo, topo):
    nuc = mat('raio_nucleo', (1, .72, .68), .5, 3); cor = mat('raio', (1, .02, .03), .5, 1.6, alfa=.55); halo = mat('raio_halo', (1, .0, .01), .5, 1, alfa=.05)
    pts = zigue(topo, alvo, 12, .42)
    for r, m in ((.035, nuc), (.085, cor), (.17, halo)): tubo(pts, r, m)
    for i in (2, 4, 5, 7, 9):
        s = R.choice((-1, 1)); f = pts[i] + V((s * R.uniform(1.2, 2.6), R.uniform(-.6, .6), -R.uniform(.9, 2.0))); g = zigue(pts[i], f, 7, .28); n = len(g)
        rs = [1 - .85 * k / (n - 1) for k in range(n)]
        for r, m in ((.016, nuc), (.042, cor)): tubo(g, r, m, rs)
        h = zigue(g[3], g[3] + V((s * .7, 0, -.8)), 5, .16); tubo(h, .018, cor, [1, .8, .6, .4, .25, .1])

def rachaduras(c, raio_max):
    m = mat('rachadura', (1, .05, .02), .5, 2.2); e = mat('rachadura_borda', (.015, .008, .01), .9)
    for i in range(13):
        a = i / 13 * 6.283 + R.uniform(-.15, .15); L = R.uniform(.55, 1) * raio_max; pts = [V(c)]
        for k in range(1, 8): a += R.uniform(-.28, .28); pts.append(pts[-1] + V((math.cos(a), math.sin(a), 0)) * L / 7)
        rs = [1.2 - 1.15 * k / 7 for k in range(8)]
        for r, mm, z in ((.065, e, -.035), (.028, m, .0)): tubo([p + V((0, 0, z)) for p in pts], r, mm, rs)
        k = R.randint(2, 4); b = a + R.choice((-1, 1)) * .9; tubo([pts[k], pts[k] + V((math.cos(b), math.sin(b), 0)) * L * .28], .02, m, [1, .1])

def aura(b, alt):
    ms = [mat('aura1', (1, .02, .02), .5, 1.3, alfa=.22), mat('aura2', (1, .07, .03), .5, 1.4, alfa=.22)]
    c = V((b['quadril'].x, b['quadril'].y, 0))
    for i in range(34):
        a = math.radians(R.uniform(-8, 188)); r0 = alt * R.uniform(.20, .34); H = alt * R.uniform(.55, 1.15); z0 = R.uniform(.02, .55) * alt; pts = []
        for k in range(7):
            f = k / 6; w = a + .22 * math.sin(f * 6 + i); r = r0 * (.55 + 1.5 * f - 1.75 * f * f) * (1 + .18 * math.sin(f * 9 + i)); pts.append(c + V((math.cos(w) * r, math.sin(w) * r, z0 + f * H)))
        tubo(pts, .05 * alt, ms[i % 2], [.05, .6, 1, .9, .6, .3, .02], suave=True)

def faiscas(c, n, r, cor, forca=9):
    m = mat('faisca', cor, .5, forca)
    for _ in range(n):
        p = V(c) + V((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, .9)))) * r
        if p.y < -.9: continue
        d = V((R.uniform(-.3, .3), R.uniform(-.3, .3), 1)).normalized() * R.uniform(.01, .05); tubo([p, p + d], R.uniform(.003, .008), m)

def luz(tipo, pos, alvo, cor, f, tam=1):
    d = bpy.data.lights.new('l', tipo); d.color = cor; d.energy = f
    if tipo == 'AREA': d.size = tam
    elif tipo == 'SUN': d.angle = tam
    else: d.shadow_soft_size = tam
    o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (V(alvo) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); return o

def camera(pos, alvo, mm, rol=0):
    c = bpy.data.cameras.new('c'); c.lens = mm; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = pos
    o.rotation_euler = ((V(alvo) - V(pos)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(rol))).to_euler(); bpy.context.scene.camera = o; return o

# ---------- poses ----------
CAIDO = dict(quadril=(0, 0, .22), pescoco=(0, .27, .48), curva=(0, -.05, .06), cabeca=(0, .5, .75), olhar=(.1, 1, .25), mao_e=(-.16, .36, .04), mao_d=(.19, .33, .04),
             pe_e=(-.12, -.22, .03), pe_d=(.12, -.22, .03), polo_pe_e=(-.2, 1, -1), polo_pe_d=(.2, 1, -1), bico_e=(0, -1, 0), bico_d=(0, -1, 0))
APONTA = dict(quadril=(0, 0, .47), pescoco=(0, .07, .80), cabeca=(0, .3, 1), olhar=(0, 1, -.45), mao_e=(-.16, .05, .46), mao_d=(.05, .46, .66), polo_mao_d=(1, 0, -.6), polo_mao_e=(-1, -.6, 0), pe_e=(-.14, -.04, .03), pe_d=(.14, .10, .03))
RINDO = dict(quadril=(0, 0, .47), pescoco=(0, -.06, .80), curva=(0, .03, 0), cabeca=(.1, -.25, 1), olhar=(0, 1, -.15), mao_e=(-.06, .09, .60), mao_d=(.09, .09, .55), polo_mao_e=(-1, -.2, 0), polo_mao_d=(1, -.2, 0), pe_e=(-.14, 0, .03), pe_d=(.14, 0, .03))
SOCO = dict(quadril=(0, .02, .43), pescoco=(.0, .16, .74), cabeca=(0, .4, 1), olhar=(0, 1, -.4), mao_e=(-.16, .24, .66), mao_d=(.25, -.14, .90), polo_mao_d=(1, -.5, .4), polo_mao_e=(-1, 0, -.6), pe_e=(-.12, .24, .03), pe_d=(.14, -.22, .03))
PODER = dict(quadril=(0, 0, .60), pescoco=(0, .05, .95), curva=(0, .05, 0), cabeca=(0, .12, 1), olhar=(0, 1, -.22), mao_e=(-.30, .03, .60), mao_d=(.30, .03, .60), polo_mao_e=(-1, -.8, .2), polo_mao_d=(1, -.8, .2),
             pe_e=(-.13, -.10, .19), pe_d=(.12, .06, .14), bico_e=(-.1, .5, -1), bico_d=(.1, .5, -1))
VOANDO = dict(quadril=(0, -.05, .62), pescoco=(0, -.33, .78), curva=(0, -.03, -.05), cabeca=(0, -.35, 1), olhar=(0, 1, .25), mao_e=(-.33, .02, 1.0), mao_d=(.32, .0, .92), pe_e=(-.16, .36, .74), pe_d=(.15, .40, .52))
PROTEGE = dict(quadril=(0, -.05, .40), pescoco=(0, -.16, .71), cabeca=(0, 0, 1), olhar=(0, 1, .1), mao_e=(-.04, .10, .96), mao_d=(.10, .12, .80), polo_mao_e=(-1, 0, -.4), polo_mao_d=(1, 0, -.4), pe_e=(-.12, .18, .03), pe_d=(.14, -.28, .03))

def cena_bullying():
    mundo(False); escola()
    cam = camera((.75, -3.2, 1.95), (.02, .15, .86), 27, -5)
    her = mat('heroi', (.008, .008, .010), .42, borda=(1, .45, .16), forca_borda=1.3); bul = mat('valentao', (.085, .085, .10), .5, borda=(1, .35, .1), forca_borda=.7)
    ob = mat('olho_branco', (1, 1, 1), .5, 2.2); oa = mat('olho_amarelo', (1, .62, .06), .5, 2.4)
    b = boneco((0, 0, 0), math.radians(212), 1.32, CAIDO, her, ob, 'medo', 1.05, 1.22)
    az = mat('cachecol', (.025, .10, .55), .75, ruido=14); bpy.ops.mesh.primitive_torus_add(location=b['pescoco'], major_radius=.065, minor_radius=.038); bpy.context.object.data.materials.append(az); bpy.ops.object.shade_smooth()
    p = b['pescoco']; fita([p, p + V((.16, .05, -.10)), p + V((.28, .13, -.36)), p + V((.46, .10, -.60)), p + V((.72, .16, -.61))], .10, az, (0, 0, 1))
    for pos, pose, alt, h in (((-1.05, .62), APONTA, 1.78, 'deboche'), ((1.12, .55), SOCO, 1.86, 'raiva'), ((-.25, 1.55), RINDO, 1.72, 'deboche'), ((1.0, 1.95), RINDO, 1.66, 'deboche'), ((-1.5, 1.9), APONTA, 1.7, 'raiva')):
        ang = math.atan2(-pos[1], -pos[0]) - math.pi / 2; boneco((*pos, 0), ang + (.35 if pos[1] > 1 else 0), alt, pose, bul, oa, h)
    barra(b['cabeca'] + V((0, -.12, .44)), .62, .8, cam)
    mochila((-.72, -.62, .12), (1.35, .1, .7))
    for q in ((.55, -.75), (.2, -1.05), (-.3, -.78), (.95, -.35), (-1.2, -.2)): material_escolar((*q, 0))
    luz('SUN', (-9, 3.5, 5), (0, 0, 0), (1, .50, .22), 5, .02); luz('AREA', (3, -5, 4), (0, .5, .6), (.50, .50, 1), 260, 4)
    faiscas((0, 1, .2), 60, 1.8, (1, .3, .05), 5)

def cena_raio():
    mundo(True); escola()
    cam = camera((.5, -2.75, .34), (.0, .2, 1.30), 21, 6)
    her = mat('heroi', (.008, .006, .008), .42, borda=(1, .05, .04), forca_borda=3.5); bul = mat('valentao', (.085, .075, .085), .5, borda=(1, .06, .04), forca_borda=1.4)
    ov = mat('olho_fogo', (1, .25, .18), .5, 9); oa = mat('olho_amarelo', (1, .62, .06), .5, 2.4)
    b = boneco((0, 0, 0), math.radians(187), 1.32, PODER, her, ov, 'raiva', 1.05, 1.22)
    az = mat('cachecol', (.03, .12, .65), .75, ruido=14); bpy.ops.mesh.primitive_torus_add(location=b['pescoco'], major_radius=.065, minor_radius=.038); bpy.context.object.data.materials.append(az); bpy.ops.object.shade_smooth()
    p = b['pescoco']
    fita([p, p + V((.2, .12, .10)), p + V((.46, .16, .02)), p + V((.72, .2, .26)), p + V((1.0, .22, .30))], .12, az, (0, 1, 0)); fita([p, p + V((.16, .14, -.04)), p + V((.40, .2, -.16)), p + V((.62, .22, -.06)), p + V((.82, .24, -.12))], .10, az, (0, 1, 0))
    topo = V((-1.0, .9, 6.6)); raio(b['cabeca'] + V((-.05, .22, b['rc'] * .6)), topo); rachaduras((0, 0, .0), 2.6); aura(b, 1.32)
    for pos, z, pose, alt, h in (((-1.22, 2.3), .95, VOANDO, 1.78, 'susto'), ((1.38, 2.5), 1.25, VOANDO, 1.86, 'susto'), ((-1.75, 4.2), 0, PROTEGE, 1.72, 'susto'), ((2.1, 4.6), 0, PROTEGE, 1.7, 'susto')):
        boneco((*pos, z), math.atan2(-pos[1], -pos[0]) - math.pi / 2 - (.5 if pos[0] > 0 else -.5), alt, pose, bul, oa, h)
    barra(b['cabeca'] + V((.02, -.5, .33)), .56, 1.0, cam)
    pm = mat('pedra', (.14, .10, .10), .9, borda=(1, .04, .02), forca_borda=1.2)
    for _ in range(46):
        a = R.uniform(0, 6.283); d = R.uniform(.75, 3); q = V((math.cos(a) * d, math.sin(a) * d * .9 + .3, R.uniform(.05, 2.4)))
        if q.y < -1.1 or (abs(q.x) < .55 and q.y < .5): continue
        pedra(q, R.uniform(.03, .13), pm)
    mochila((-.88, -.45, .42), (.5, .4, .5))
    for q in ((.80, -.4, .62), (-.95, .2, 1.72), (1.15, .5, 1.05), (.95, .6, 2.1), (.62, -.9, .25)): material_escolar((q[0], q[1], 0), alto=q[2])
    luz('POINT', (0, .55, 1.5), (0, 0, 0), (1, .03, .02), 420, .3); luz('POINT', (0, -.1, .12), (0, 0, 0), (1, .05, .02), 60, .3); luz('AREA', (-3, 6, 5), (0, 0, 1), (1, .12, .06), 900, 3); luz('AREA', (2, -4.5, 2.5), (0, 0, 1), (.55, .35, .7), 170, 3)
    faiscas((0, .2, .1), 260, 1.4, (1, .12, .03), 10)
    # letreiro preso à câmera
    d = 1.15
    for tx, y, t in (('PODER', -.43, .135), ('LIBERADO', -.535, .135)):
        for m, of, z in ((mat('lt_sombra', (.10, 0, 0), .5, .4), .010, 0), (mat('lt', (1, .93, .88), .5, 1.5), 0, .004)):
            o = texto(tx, t * .86, m, contorno=of); o.parent = cam; o.location = (0, y, -d + z); o.data.shear = .18

def acabamento(brilho):
    s = bpy.context.scene; t = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); s.compositing_node_group = t
    t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); n, l = t.nodes, t.links
    rl = n.new('CompositorNodeRLayers'); g = n.new('CompositorNodeGlare'); o = n.new('NodeGroupOutput')
    g.inputs['Type'].default_value = 'Bloom'; g.inputs['Threshold'].default_value = 1.2; g.inputs['Strength'].default_value = brilho; g.inputs['Size'].default_value = .55
    l.new(rl.outputs['Image'], g.inputs['Image']); l.new(g.outputs['Image'], o.inputs[0])

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cena'); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--saida', default='_trab/stickman')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    {'bullying': cena_bullying, 'raio': cena_raio}[a.cena]()
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 64
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, a.escala
    s.view_settings.view_transform = 'Standard'
    acabamento(.22 if a.cena == 'raio' else .15)
    s.render.filepath = os.path.join(RAIZ, a.saida, a.cena + '.png'); bpy.ops.render.render(write_still=True); print('OK', s.render.filepath)
