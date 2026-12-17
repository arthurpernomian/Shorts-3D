"""Prova animada: frames 240 a 401 do vídeo (8,0 s a 13,4 s), em volta do drop no frame 288.
Uso: blender -b --factory-startup -P ferramentas/stickman/luta.py -- [--frames 252,288] [--escala 67] [--amostras 32]
O tempo da ação (tau) corre separado do tempo do vídeo: RITMO diz a velocidade da ação em cada frame.
É daí que saem o speed ramping e o hit stop. As poses são marcadas em frames do vídeo e interpoladas em tau."""
import sys, os, math, random, argparse, bisect, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import cena as C
from cena import V, Matrix, Quaternion, mat, R, RAIZ
INI, FIM, DROP = 240, 401, 288

# ---------- speed ramping: (frame do vídeo, velocidade da ação) ----------
RITMO = [(240, 1), (246, 1), (248, .3), (251.9, .25), (252, 0), (255, 0), (255.1, 1.5), (262, 1), (270, .5), (287.9, .35),
         (288, 0), (290, 0), (290.1, 1.9), (295, 1.5), (299, .28), (318, .35), (324, 1),
         (334, 1.35), (337, .30), (341.9, .22), (342, 0), (345, 0), (345.1, 1.9), (352, 1.3),
         (355, .35), (359.9, .25), (360, 0), (363, 0), (363.1, 1.9), (369, 1.2),
         (372, .22), (377.9, .14), (378, 0), (382, 0), (382.1, 1.6), (387, .9), (392, .35), (402, .25)]

def ritmo(f):
    i = max(0, min(len(RITMO) - 2, bisect.bisect_right([a for a, _ in RITMO], f) - 1))
    (a, x), (b, y) = RITMO[i], RITMO[i + 1]
    return x + (y - x) * min(1, max(0, (f - a) / (b - a)))

SUB = 10
_T = [0.]
for k in range((FIM + 4 - INI) * SUB): _T.append(_T[-1] + ritmo(INI + (k + .5) / SUB) / SUB)

def tau(f):
    k = max(0, min(len(_T) - 2, (f - INI) * SUB)); i = int(k)
    return _T[i] + (_T[i + 1] - _T[i]) * (k - i)

def suave(a, b, x):
    x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)

def curva(chaves, t):
    """Interpolação de Hermite com tangentes limitadas: fluida, sem passar do ponto."""
    ts = [c[0] for c in chaves]; i = bisect.bisect_right(ts, t) - 1
    if i < 0: return chaves[0][1]
    if i >= len(ts) - 1: return chaves[-1][1]
    h = max(1e-6, ts[i + 1] - ts[i]); u = (t - ts[i]) / h; out = []
    for k in range(len(chaves[0][1])):
        d = lambda j: (chaves[j + 1][1][k] - chaves[j][1][k]) / max(1e-6, ts[j + 1] - ts[j])
        def m(j):
            if j == 0 or j == len(ts) - 1: return 0
            a, b = d(j - 1), d(j)
            return 0 if a * b <= 0 else 2 * a * b / (a + b)
        a, b = chaves[i][1][k], chaves[i + 1][1][k]
        out.append((2 * u ** 3 - 3 * u * u + 1) * a + (u ** 3 - 2 * u * u + u) * h * m(i) + (3 * u * u - 2 * u ** 3) * b + (u ** 3 - u * u) * h * m(i + 1))
    return out

# ---------- poses ----------
CAMPOS = ['quadril', 'pescoco', 'curva', 'cabeca', 'olhar', 'mao_e', 'mao_d', 'pe_e', 'pe_d', 'polo_mao_e', 'polo_mao_d', 'polo_pe_e', 'polo_pe_d', 'bico_e', 'bico_d']
PADRAO = dict(curva=(0, 0, 0), cabeca=(0, .15, 1), polo_mao_e=(-.6, -1, -.4), polo_mao_d=(.6, -1, -.4), polo_pe_e=(-.25, 1, .2), polo_pe_d=(.25, 1, .2), bico_e=(-.15, 1, 0), bico_d=(.15, 1, 0))
def plano(p):
    q = {**PADRAO, **p}; return [x for c in CAMPOS for x in q[c]]
def abrir(v): return {c: v[i * 3:i * 3 + 3] for i, c in enumerate(CAMPOS)}

ARMA = dict(quadril=(0, -.03, .45), pescoco=(0, -.02, .77), curva=(0, -.02, 0), cabeca=(0, .2, 1), olhar=(0, 1, -.5), mao_e=(-.12, .22, .62), mao_d=(.28, -.22, .92), polo_mao_d=(1, -.6, .5), polo_mao_e=(-1, 0, -.6), pe_e=(-.12, .18, .03), pe_d=(.14, -.22, .03))
BATE = dict(quadril=(0, .10, .40), pescoco=(-.02, .30, .66), curva=(0, -.02, .02), cabeca=(0, .6, 1), olhar=(0, 1, -.6), mao_e=(-.24, -.02, .62), mao_d=(.0, .56, .44), polo_mao_d=(1, 0, .3), polo_mao_e=(-1, -.6, 0), pe_e=(-.12, .18, .03), pe_d=(.14, -.22, .03))
LEVA = dict(C.CAIDO, quadril=(.04, -.04, .19), pescoco=(.05, .25, .33), cabeca=(.6, .3, .6), olhar=(.25, 1, -.15), mao_e=(-.14, .36, .03), mao_d=(.22, .36, .03))
ERGUE = dict(C.CAIDO, quadril=(0, 0, .24), pescoco=(0, .24, .52), cabeca=(0, .3, .95), olhar=(0, 1, .1))
CORRE = dict(quadril=(0, 0, .50), pescoco=(0, .22, .77), cabeca=(0, .5, 1), olhar=(0, 1, 0), mao_e=(-.16, .20, .62), mao_d=(.14, -.26, .62), polo_mao_d=(1, -.6, .2), pe_e=(-.08, -.32, .30), pe_d=(.08, -.12, .16), bico_e=(0, -.3, -1), bico_d=(0, .2, -1))
PREPARA = dict(quadril=(.02, -.02, .48), pescoco=(.05, .03, .81), cabeca=(0, .2, 1), olhar=(0, 1, 0), mao_e=(-.08, .32, .78), mao_d=(.24, -.26, .80), polo_mao_d=(1, -.5, .2), pe_e=(-.12, .22, .16), pe_d=(.14, -.28, .10))
DIRETO = dict(quadril=(-.02, .06, .47), pescoco=(-.05, .08, .80), cabeca=(0, -.05, 1), olhar=(0, 1, 0), mao_e=(-.22, -.02, .62), mao_d=(-.02, .60, .86), polo_mao_d=(1, 0, -.2), pe_e=(-.10, .28, .12), pe_d=(.12, -.32, .16), bico_d=(0, .3, -1))
GIRA = dict(quadril=(0, 0, .52), pescoco=(0, -.10, .84), cabeca=(0, .1, 1), olhar=(0, 1, 0), mao_e=(-.20, .10, .84), mao_d=(.22, .05, .76), pe_e=(-.05, .02, .08), pe_d=(.14, .10, .42), polo_pe_d=(.5, 1, .8), bico_d=(0, .4, -1))
CHUTE = dict(quadril=(0, .06, .54), pescoco=(0, -.16, .78), curva=(0, .03, 0), cabeca=(0, .0, 1), olhar=(0, 1, .05), mao_e=(-.28, -.12, .74), mao_d=(.28, -.20, .70), pe_e=(-.05, -.02, .08), pe_d=(.02, .52, .70), polo_pe_d=(0, .3, 1), bico_d=(0, .3, 1))
AGACHA = dict(quadril=(0, 0, .34), pescoco=(0, .14, .62), cabeca=(0, .3, 1), olhar=(0, 1, .4), mao_e=(-.16, .26, .62), mao_d=(.16, -.10, .26), polo_mao_d=(1, -.8, 0), pe_e=(-.14, .12, .06), pe_d=(.14, -.16, .04))
GANCHO = dict(quadril=(0, .06, .58), pescoco=(0, -.02, .91), curva=(0, .05, 0), cabeca=(0, -.3, 1), olhar=(0, 1, .7), mao_e=(-.24, -.05, .60), mao_d=(.03, .30, 1.12), polo_mao_d=(.6, 1, -.6), pe_e=(-.06, .10, .28), pe_d=(.10, -.10, .10), bico_e=(0, .3, -1), bico_d=(0, .2, -1))
TOPO = dict(C.PODER, mao_d=(.05, .10, 1.28), olhar=(0, 1, .5), cabeca=(0, -.1, 1))
GUARDA = dict(quadril=(0, 0, .44), pescoco=(0, .06, .76), cabeca=(0, .25, 1), olhar=(0, 1, -.1), mao_e=(-.10, .26, .74), mao_d=(.12, .18, .70), pe_e=(-.13, .14, .03), pe_d=(.14, -.14, .03))
DOBRA = dict(quadril=(0, -.10, .52), pescoco=(0, .12, .74), curva=(0, -.10, 0), cabeca=(0, .9, .6), olhar=(0, .8, -.7), mao_e=(-.22, .36, .62), mao_d=(.22, .36, .58), pe_e=(-.14, .28, .30), pe_d=(.14, .32, .22))

# ---------- boneco animável: peças rígidas com chave em todos os frames ----------
def malha(nome, criar):
    if nome not in bpy.data.meshes:
        criar(); o = bpy.context.object; me = o.data; me.name = nome
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(None); bpy.data.objects.remove(o)
    return bpy.data.meshes[nome]

def peca(me, m):
    o = bpy.data.objects.new('peca', me); bpy.context.collection.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o

def bola(m): return peca(malha('esf', lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)), m)
def osso(m): return peca(malha('cil', lambda: bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=24, end_fill_type='NOTHING')), m)

def chave(o, f, loc=None, rot=None, esc=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_mode = 'QUATERNION'
        if rot.dot(o.rotation_quaternion) < 0: rot = -rot
        o.rotation_quaternion = rot; o.keyframe_insert('rotation_quaternion', frame=f)
    if esc is not None:
        o.scale = esc; o.keyframe_insert('scale', frame=f)

def ver(o, f, sim):
    o.hide_render = not sim; o.keyframe_insert('hide_render', frame=f)

class Boneco:
    def __init__(s, alt, m, mo, humores, esp=1., cab=1.):
        s.alt, s.r, s.rc = alt, .034 * alt * esp, .125 * alt * cab
        s.ossos = [osso(m) for _ in range(12)]; s.juntas = [bola(m) for _ in range(17)]; s.cab = bola(m)
        s.olhos = {h: [C.olho(V((0, 0, 0)), s.rc, Matrix.Identity(3), k, h, mo) for k in (-1, 1)] for h in humores}

    def por(s, f, pos, giro, pose, humor, tomba=0.):
        p = abrir(pose); alt = s.alt; q0 = V(p['quadril']) * alt
        Rz = Matrix.Rotation(giro, 3, 'Z'); Rt = Rz @ Matrix.Rotation(tomba, 3, 'X')
        P = lambda v: V(pos) + Rz @ q0 + Rt @ (V(v) * alt - q0)
        D = lambda v: Rt @ V(v)
        q, pe = P(p['quadril']), P(p['pescoco']); lat = D((1, 0, 0)); meio = (q + pe) / 2 + D(p['curva']) * alt
        seg = [(q, meio, 1.15), (meio, pe, 1.15)]; jun = [(q, 1.15), (meio, 1.15), (pe, 1.15)]; omb = q + (pe - q) * .90
        for k, sg in (('e', -1), ('d', 1)):
            o = omb + lat * sg * .03 * alt
            j, m = C.ik(o, P(p['mao_' + k]), .185 * alt, .19 * alt, D(p['polo_mao_' + k]))
            seg += [(o, j, 1), (j, m, 1)]; jun += [(o, 1), (j, 1), (m, 1.35)]
            h = q + lat * sg * .025 * alt
            j, t = C.ik(h, P(p['pe_' + k]), .235 * alt, .235 * alt, D(p['polo_pe_' + k])); b = t + D(p['bico_' + k]).normalized() * .06 * alt
            seg += [(h, j, 1), (j, t, 1), (t, b, 1)]; jun += [(h, 1), (j, 1), (t, 1), (b, 1)]
        for o, (a, b, e) in zip(s.ossos, seg):
            d = b - a; chave(o, f, (a + b) / 2, d.to_track_quat('Z', 'Y'), (s.r * e, s.r * e, max(1e-4, d.length)))
        for o, (a, e) in zip(s.juntas, jun): chave(o, f, a, None, (s.r * e,) * 3)
        ol = D(p['olhar']).normalized(); dc = D(p['cabeca']).normalized(); c = pe + dc * s.rc * 1.05
        z = (dc - ol * dc.dot(ol)).normalized(); x = ol.cross(z); rot = Matrix((x, ol, z)).transposed().to_quaternion()
        chave(s.cab, f, c, rot, (s.rc,) * 3)
        for h, os_ in s.olhos.items():
            for o in os_: chave(o, f, c, rot); ver(o, f, h == humor)
        s.c, s.pescoco, s.q = c, pe, q

class Cachecol:
    """Duas pontas de pano: correntes de pontos com inércia e gravidade, calculadas no tempo da ação."""
    def __init__(s, m, compr, larg=.055):
        s.pontas = []; s.n = 9
        for L in compr:
            cu = bpy.data.curves.new('cach', 'CURVE'); cu.dimensions = '3D'; cu.extrude = larg; cu.bevel_depth = .006; cu.twist_mode = 'Z_UP'; cu.materials.append(m)
            sp = cu.splines.new('NURBS'); sp.points.add(s.n - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 6
            o = bpy.data.objects.new('cach', cu); bpy.context.collection.objects.link(o); s.pontas.append([cu, L / (s.n - 1), None, None])
        bpy.ops.mesh.primitive_torus_add(major_radius=.065, minor_radius=.038); s.anel = bpy.context.object
        s.anel.data.materials.append(m); bpy.ops.object.shade_smooth()

    def por(s, f, anc, dt, vento, t, piso=.05):
        chave(s.anel, f, anc)
        for k, c in enumerate(s.pontas):
            cu, L, p, v = c
            if p is None:
                p = [anc + V((.3, .5, -.35)).normalized() * L * i for i in range(s.n)]; v = [x.copy() for x in p]; passos, h = 60, 1.
            else:
                passos = max(1, math.ceil(dt * 3)); h = dt / passos
            for _ in range(passos):
                for i in range(1, s.n):
                    onda = V((math.sin(t * .35 + i * .9 + k * 2), .2, math.cos(t * .42 + i * 1.1 + k))) * .03 * vento.length
                    novo = p[i] + (p[i] - v[i]) * .90 ** h + (V((0, 0, -.0045)) + vento + onda) * h * h
                    v[i] = p[i]; p[i] = novo
                for _ in range(10):
                    p[0] = anc.copy()
                    for i in range(1, s.n):
                        d = p[i] - p[i - 1]; e = d.normalized() * (d.length - L)
                        p[i] -= e * (1 if i == 1 else .5)
                        if i > 1: p[i - 1] += e * .5
                        p[i].z = max(piso, p[i].z)
            c[2], c[3] = p, v
            for i, x in enumerate(p):
                pt = cu.splines[0].points[i]; pt.co = (*x, 1); pt.keyframe_insert('co', frame=f)

# ---------- roteiro da ação ----------
H_ALT = 1.32
def rumo(a, b): return math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2
def encostar(alvo, de, dist):
    d = alvo - de; d.z = 0; return alvo - d.normalized() * dist
PC, PD, PE = V((-1.25, 2.75, 0)), V((1.15, 3.6, 0)), V((-.25, 5.4, 0))      # onde cada valentão apanha
h0 = V((0, 0, 0)); hC = encostar(PC, h0, .80); hD = encostar(PD, hC, .84); hE = encostar(PE, hD, .62)
gC, gD, gE = rumo(h0, PC), rumo(hC, PD), rumo(hD, PE)
g0, gP = math.radians(212 - 360), math.radians(187 - 360)
em = lambda p, z: (p.x, p.y, z)
def espelho(p):
    """Troca esquerda e direita: o golpe sai do lado da câmera."""
    q = {**PADRAO, **p}; tr = {'_e': '_d', '_d': '_e'}
    return {(k[:-2] + tr[k[-2:]] if k[-2:] in tr else k): (-v[0], v[1], v[2]) for k, v in q.items()}
def olha(p, x): return dict(p, olhar=(x, *p['olhar'][1:]))
# (frame, pose, posição, giro, tombo)
HEROI = [
    (240, C.CAIDO, (0, 0, 0), g0, 0), (251, C.CAIDO, (0, 0, 0), g0, 0), (256, LEVA, (-.10, -.14, 0), g0 + .1, 0), (262, LEVA, (-.12, -.17, 0), g0 + .1, 0),
    (271, C.CAIDO, (-.12, -.17, 0), g0, 0), (281, ERGUE, (-.10, -.14, 0), gP, 0), (288, ERGUE, (-.08, -.12, 0), gP, 0),
    (297, dict(C.PODER, olhar=(0, 1, .5), cabeca=(0, -.2, 1)), (0, 0, .10), gP, 0), (308, C.PODER, (0, 0, .20), gP, 0), (320, C.PODER, (0, 0, .24), gP, 0),
    (327, AGACHA, (0, 0, .08), gC + .25, 0), (333, olha(espelho(CORRE), -.5), em(h0.lerp(hC, .45), .22), gC, -.25), (338, olha(espelho(PREPARA), -.6), em(h0.lerp(hC, .90), .38), gC, 0),
    (342, olha(espelho(DIRETO), -.5), em(hC, .40), gC, 0), (347, olha(espelho(DIRETO), -.5), em(hC, .38), gC - .2, 0),
    (352, GIRA, em(hC.lerp(hD, .6), .34), gD + 3.6, 0), (357, olha(GIRA, .6), em(hC.lerp(hD, .95), .34), gD + .9, 0), (360, olha(CHUTE, .6), em(hD, .32), gD, 0), (365, olha(CHUTE, .6), em(hD, .28), gD - .5, 0),
    (371, olha(espelho(AGACHA), -.6), em(hD.lerp(hE, .88), 0), gE, 0), (375, olha(espelho(AGACHA), -.6), em(hE, .02), gE, 0), (378, olha(espelho(GANCHO), -.7), em(hE, .12), gE, 0), (383, olha(espelho(GANCHO), -.7), em(hE, .34), gE, 0),
    (391, espelho(TOPO), em(hE, .95), gE + 1.2, 0), (401, espelho(TOPO), em(hE, 1.12), gE + 1.9, 0)]

VALENTOES = [
    dict(p=V((-1.05, .62, 0)), alt=1.78, pose=C.APONTA, h='deboche', hit=288, v=(-.075, .105, .075), w=.16),
    dict(p=V((.92, .50, 0)), alt=1.86, pose=ARMA, h='raiva', hit=288, v=(.085, .11, .085), w=.19),
    dict(p=V((-.25, 1.55, 0)), alt=1.72, pose=C.RINDO, h='deboche', hit=342, alvo=PC, de=h0, v=(-.07, .12, .05), w=.17, reage=C.VOANDO),
    dict(p=V((1.0, 1.95, 0)), alt=1.66, pose=C.RINDO, h='deboche', hit=360, alvo=PD, de=hC, v=(.13, .05, .055), w=.15, reage=DOBRA),
    dict(p=V((-1.5, 1.9, 0)), alt=1.70, pose=C.APONTA, h='raiva', hit=378, alvo=PE, de=hD, v=(.004, .045, .155), w=.20, reage=dict(C.VOANDO, cabeca=(0, -.8, .6)))]

def voo(p, v, t, g=.0058, chao=.0):
    """Arremesso com gravidade, no tempo da ação. Devolve posição e tempo de giro; para de girar no chão."""
    tq = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * (p[2] - chao)))) / g
    if t < tq: return V((p[0] + v[0] * t, p[1] + v[1] * t, p[2] + v[2] * t - g * t * t / 2)), t
    u = tq + 5 * (1 - math.exp(-(t - tq) / 10)); return V((p[0] + v[0] * u, p[1] + v[1] * u, chao)), tq

def estado_valentao(i, b, t):
    th = tau(b['hit']); p0 = b['p']; g = rumo(p0, h0); td = tau(DROP)
    if b['hit'] == DROP:
        ks = [(240, ARMA), (247, ARMA), (252, BATE), (257, BATE), (268, ARMA), (288, dict(ARMA, mao_d=(.30, -.28, 1.0)))] if i == 1 else \
             [(240, C.APONTA), (252, C.RINDO), (262, C.RINDO), (274, C.APONTA), (288, GUARDA)]
        pose = curva([(tau(a), plano(q)) for a, q in ks] + [(th + 7, plano(C.VOANDO))], t)
        if t <= th:
            passo = suave(tau(245), tau(252), t) - suave(tau(257), tau(268), t) if i == 1 else 0
            return p0 + V((-.20, -.22, 0)) * passo, g, pose, b['h'], 0.
        pos, tg = voo(p0, b['v'], t - th); return pos, g, pose, 'susto', b['w'] * tg
    cheg = b['hit'] - 5; gA = rumo(b['alvo'], b['de'])
    ks = [(tau(240), b['pose']), (tau(252), C.RINDO), (tau(272), b['pose']), (td, GUARDA), (td + 5, C.PROTEGE), (tau(312), C.PROTEGE), (tau(cheg - 8), GUARDA), (tau(cheg), ARMA),
          (th, ARMA), (th + 3, b['reage']), (th + 26, C.VOANDO)]
    pose = curva([(a, plano(q)) for a, q in ks], t)
    if t > th:
        pos, tg = voo(b['alvo'], b['v'], t - th); return pos, gA, pose, 'susto', b['w'] * tg
    u = 1 - math.exp(-max(0, t - td) / 7); vira = (gA - g + math.pi) % (2 * math.pi) - math.pi
    hum = b['h'] if t < td else 'raiva' if t > tau(318) else 'susto'
    return p0.lerp(b['alvo'], u), g + vira * suave(td, tau(b['hit'] - 8), t), pose, hum, 0.

# ---------- câmera: (frame, posição, alvo, lente, inclinação). Uma lista por plano ----------
def perfil(a, b, d, alt, zm=1.1, atras=.28):
    m = (a + b) / 2; u = (b - a).normalized(); n = V((u.y, -u.x, 0)); n = n if n.y < 0 else -n
    w = (n + V((0, -atras, 0))).normalized(); return m + w * d + V((0, 0, alt)), m + V((0, 0, zm))
cC, cD, cE = perfil(hC, PC, 2.5, .62), perfil(hD, PD, 2.5, .50), perfil(hE, PE, 2.7, .30, 1.25)
def mais(p, *d): return tuple(p + V(d))
CAM = [
    [(240, (.78, -3.2, 1.95), (.02, .15, .84), 27, -5), (251, (.62, -2.8, 1.70), (.0, .1, .74), 27, -7), (258, (.50, -2.6, 1.5), (-.02, .0, .66), 28, -8),
     (269, (.42, -2.3, 1.2), (-.05, -.1, .62), 30, -5), (287.9, (.10, -1.75, .66), (-.05, -.2, .83), 31, -1)],
    [(288, (.95, -2.7, .34), (0, .2, 1.36), 21, 8), (300, (.25, -2.75, .28), (0, .2, 1.32), 21, 5), (322, (-.85, -2.45, .34), (0, .3, 1.30), 22, -4),
     (330, (-.2, -1.6, .55), (-.4, 1.0, 1.15), 22, -6), (337, mais(cC[0], 0, 0, 0), mais(cC[1], 0, 0, 0), 24, -8), (346, mais(cC[0], .08, .1, 0), mais(cC[1], 0, 0, 0), 25, -9),
     (355, mais(cD[0], 0, 0, 0), mais(cD[1], 0, 0, 0), 24, 7), (364, mais(cD[0], -.1, .1, 0), mais(cD[1], 0, 0, 0), 25, 8),
     (372, mais(cE[0], 0, 0, 0), mais(cE[1], 0, 0, -.25), 24, -5), (380, mais(cE[0], 0, 0, 0), mais(cE[1], 0, 0, 0), 24, -7),
     (391, mais(cE[0], .1, -.2, -.08), mais(cE[1], 0, 0, .8), 21, -4), (402, mais(cE[0], .15, -.3, -.08), mais(cE[1], 0, 0, .9), 21, -3)]]
TREMOR = [(252, .045), (288, .12), (342, .06), (360, .06), (378, .11)]

def valor(entrada, ks):
    for f, v in ks:
        entrada.default_value = v; entrada.keyframe_insert('default_value', frame=f)

def montar():
    cena = bpy.context.scene
    # dois céus: fim de tarde e tempestade vermelha
    C.mundo(True); n, l = cena.world.node_tree.nodes, cena.world.node_tree.links; bg = n['Background']
    r2 = next(x for x in n if x.type == 'VALTORGB'); r1 = n.new('ShaderNodeValToRGB'); l.new(r2.inputs[0].links[0].from_socket, r1.inputs[0]); e = r1.color_ramp.elements
    e[0].position, e[1].position = 0, .7; e[0].color, e[1].color = (1, .42, .1, 1), (.045, .015, .035, 1)
    e.new(.14).color = (.85, .2, .035, 1); e.new(.36).color = (.28, .05, .035, 1)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(r1.outputs[0], mx.inputs[6]); l.new(r2.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], bg.inputs[0])
    valor(mx.inputs[0], ((268, 0), (286, .75), (288, 1))); valor(bg.inputs[1], ((268, 1.1), (286, .6), (288, .85)))
    C.escola()
    def luz(args, ks):
        o = C.luz(*args)
        for f, v in ks: o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
        return o
    luz(('SUN', (-9, 3.5, 5), (0, 0, 0), (1, .50, .22), 5, .02), ((268, 5), (286, 1.4), (288, .35)))
    luz(('AREA', (3, -5, 4), (0, .5, .6), (.5, .5, 1), 260, 4), ((268, 260), (286, 120), (288, 150)))
    luz(('AREA', (-3, 9, 6), (0, 3, 1), (1, .10, .05), 0, 4), ((287, 0), (288, 1500)))
    vermelha = luz(('POINT', (0, .55, 1.5), (0, 0, 0), (1, .03, .02), 0, .3), ((287, 0), (288, 1500), (294, 420), (330, 170), (402, 170)))
    frente = luz(('POINT', (0, -1, .5), (0, 0, 0), (1, .55, .5), 0, .5), ((288, 0), (290, 45), (402, 70)))
    # personagens
    her = mat('heroi', (.008, .007, .009), .42, borda=(1, .10, .06), forca_borda=1.6); bul = mat('valentao', (.085, .08, .095), .5, borda=(1, .2, .08), forca_borda=1.0)
    ob = mat('olho_branco', (1, 1, 1), .5, 1.6); oa = mat('olho_amarelo', (1, .62, .06), .5, 1.8); az = mat('cachecol', (.025, .10, .60), .75)
    H = Boneco(H_ALT, her, ob, ('medo', 'susto', 'raiva'), 1.05, 1.22); cach = Cachecol(az, (.85, .62))
    Bs = [(Boneco(b['alt'], bul, oa, {b['h'], 'susto', 'raiva'}), b) for b in VALENTOES]
    cam = C.camera((0, -3, 1), (0, 0, 1), 27); cam.data.clip_start = .05
    # barra de raiva: um texto por valor, de 80% a 100%
    br = C.barra(V((0, 0, 0)), .58, .999, cam); cor_barra = bpy.data.materials['barra_cor'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']
    fundo, branco = bpy.data.materials['barra_fundo'], bpy.data.materials['barra_aro']; h = .58 * .17; txt = {}
    for o in [x for x in br.children if x.data.name.startswith('txt') and '%' in x.data.body]: bpy.data.objects.remove(o)
    for v in range(80, 101):
        txt[v] = [C.texto(f'{v}%', h * .95, branco, 'RIGHT'), C.texto(f'{v}%', h * .95, fundo, 'RIGHT', contorno=.007)]
        for o, z in zip(txt[v], (.02, .014)): o.location = (.29, h * 1.35, z); o.parent = br
    enche = [o for o in br.children if o.data.materials[0].name in ('barra_cor', 'barra_brilho')]
    # objetos soltos: no chão antes do drop, levitando depois
    soltos = [(C.material_escolar((x, y, 0)), V((x, y, .03)), a) for x, y, a in ((.55, -.75, .62), (.2, -1.05, .25), (-.3, -.78, 1.75), (.95, -.35, 1.1), (-1.2, -.2, 2.0), (.8, .5, 2.1), (-.9, 1.2, 1.3), (1.6, 1.6, 1.0), (-.5, 2.2, 1.9), (1.9, 3.0, 1.6))]
    soltos.append((C.mochila((-.72, -.62, .12), (1.35, .1, .7)), V((-.72, -.62, .12)), .75))
    pm = mat('pedra', (.14, .10, .10), .9, borda=(1, .04, .02), forca_borda=1.0)
    for _ in range(80):
        a = R.uniform(0, 6.283); d = R.uniform(.8, 3.4); q = V((math.cos(a) * d, math.sin(a) * d + R.choice((.3, 2.6, 3.4)), -.2))
        if q.y > -1.2: soltos.append((C.pedra(q, R.uniform(.03, .12), pm), q, R.uniform(.35, 2.9)))
    soltos = [(o, p, a, o.rotation_euler.to_quaternion(), V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized(), R.uniform(.010, .035), R.uniform(0, 6)) for o, p, a in soltos]
    def atrapalha(p, a):
        q = p + V((0, 0, a))
        for f in range(298, FIM + 1, 3):
            c = curva([(k, [*x, *y]) for k, x, y, *_ in CAM[1]], f); o, m = V(c[:3]), V(c[3:6]); d = m - o; u = (q - o).dot(d) / d.length_squared
            e = d + V((0, 0, .75)); w = (q - o).dot(e) / e.length_squared
            if (q - o).length < 1.2 or (0 < u < 1.15 and (q - o - d * u).length < .18 + .62 * u) or (0 < w < 1.1 and (q - o - e * w).length < .15 + .4 * w): return True
        return False
    for x in [x for x in soltos if atrapalha(x[1], x[2])]:
        soltos.remove(x)
        if x[1].z < 0: bpy.data.objects.remove(x[0])      # pedras saem; livros ficam no chão
    # raio, rachaduras e aura
    def grupo(criar):
        antes = set(bpy.data.objects); criar(); L = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new('grupo', None); bpy.context.collection.objects.link(e)
        for o in L: o.parent = e
        return e, L
    raios = [grupo(lambda: C.raio(V((0, .1, 1.0)), V((R.uniform(-1.3, .6), 1.2, 7.5)))) for _ in range(5)]
    rach, _ = grupo(lambda: C.rachaduras((0, 0, 0), 2.8)); rach2, _ = grupo(lambda: C.rachaduras((0, 0, 0), 1.6))
    au, chamas = grupo(lambda: C.aura(dict(quadril=V((0, 0, 0))), H_ALT)); fases = [R.uniform(0, 6) for _ in chamas]
    for m in bpy.data.materials:      # transparente na borda: parece energia, e não pétala
        k0 = {'aura1': .20, 'aura2': .26, 'raio_halo': .30, 'raio': .9}.get(m.name.split('.')[0])
        if k0 is None: continue
        nn, ll = m.node_tree.nodes, m.node_tree.links; w = nn.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .5
        ops = []
        for op, idx, v in (('SUBTRACT', 0, 1), ('POWER', 1, 2.4), ('MULTIPLY', 1, k0)):
            x = nn.new('ShaderNodeMath'); x.operation = op; x.inputs[idx].default_value = v; ops.append(x)
        ll.new(w.outputs['Facing'], ops[0].inputs[1]); ll.new(ops[0].outputs[0], ops[1].inputs[0]); ll.new(ops[1].outputs[0], ops[2].inputs[0]); ll.new(ops[2].outputs[0], nn['Principled BSDF'].inputs['Alpha'])
    # impactos
    fx = mat('risco', (1, .55, .35), .5, 2.5); fx2 = mat('risco_branco', (1, .95, .9), .5, 2.0); onda = mat('onda', (1, .10, .05), .5, 1.6, alfa=.45)
    def estouro(tam, nr):
        e = bpy.data.objects.new('estouro', None); bpy.context.collection.objects.link(e)
        for i in range(nr):
            d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); a = R.uniform(.16, .3) * tam; b = a + R.uniform(.25, .9) * tam
            C.tubo([d * a, d * (a * .6 + b * .4), d * b], .016 * tam, fx if i % 2 else fx2, [.1, 1, .05]).parent = e
        return e
    def anel():
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.035, major_segments=64); o = bpy.context.object; o.data.materials.append(onda); return o
    impactos = {252: (estouro(.45, 12), None), 288: (None, anel()), 342: (estouro(.8, 22), anel()), 360: (estouro(.8, 22), anel()), 378: (estouro(.85, 26), anel())}; pontos = {}
    mb = mat('brasa', (1, .25, .06), .5, 2.5)
    brasas = [(bola(mb), V((R.uniform(-3, 3), R.uniform(-.8, 7), 0)), R.uniform(0, 3.5), R.uniform(.012, .04), R.uniform(0, 6), R.uniform(.004, .011)) for _ in range(130)]
    # letreiro preso à câmera
    let = []
    for tx, y in (('PODER', -.40), ('LIBERADO', -.505)):
        for m, of, z in ((mat('lt_sombra', (.10, 0, 0), .5, .4), .010, 0), (mat('lt', (1, .93, .88), .5, 1.1), 0, .004)):
            o = C.texto(tx, .116, m, contorno=of); o.parent = cam; o.data.shear = .18; let.append((o, y, z))

    HP = [(tau(f), plano(p)) for f, p, *_ in HEROI]; HX = [(tau(f), [*x, g, tb]) for f, _, x, g, tb in HEROI]; ant = None
    for f in range(INI, FIM + 2):
        t = tau(f); dt = 0 if ant is None else t - ant; ant = t; rng = random.Random(f * 13); poder = f >= DROP
        # herói
        x = curva(HX, t); pos = V(x[:3]); pos.z += suave(tau(297), tau(310), t) * (1 - suave(tau(322), tau(327), t)) * .03 * math.sin(t * .12)
        if 270 <= f < DROP: pos += V((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .006 * suave(270, 286, f)      # treme de raiva
        H.por(f, pos, x[3], curva(HP, t), 'medo' if f < 252 else 'susto' if f < 258 else 'medo' if f < 279 else 'raiva', x[4])
        cach.por(f, H.pescoco.copy(), dt, V((.0035, .0065, .0042)) if poder else V((.0004, .0003, 0)), t)
        if f == 252: pontos[252] = H.c + V((.1, .1, .05))
        # valentões
        for i, (B, b) in enumerate(Bs):
            pp, gg, pose, hum, tb = estado_valentao(i, b, t); B.por(f, pp, gg, pose, hum, tb)
            if f == b['hit'] != DROP: pontos[f] = B.q.lerp(B.pescoco, .7) if f == 360 else B.c.copy()
        # câmera
        cx = curva([(a, [*p, *q, mm, rr]) for a, p, q, mm, rr in CAM[poder]], f); tr = sum(a * math.exp(-(f - k) / 4.5) for k, a in TREMOR if f >= k)
        sac = lambda: V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * tr
        cp = V(cx[:3]) + sac() * .4; cp.z = max(.12, cp.z); q = (V(cx[3:6]) + sac() - cp).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(cx[7] + rng.uniform(-18, 18) * tr))
        chave(cam, f, cp, q); cam.data.lens = cx[6]; cam.data.keyframe_insert('lens', frame=f)
        # barra
        nv = .80 + .10 * suave(252, 257, f) + .09 * suave(259, 280, f) + .01 * suave(280, 285, f); some = 1 - suave(318, 324, f)
        tm = max(0, 1 - abs(f - 254) / 5) + (suave(272, 286, f) if f < 292 else 0)
        perto = min(1, max(.5, (cp - H.c).length / 2.5))      # no close a barra não pode estourar a tela
        chave(br, f, H.c + V((rng.uniform(-1, 1), 0, rng.uniform(-1, 1))) * .010 * tm + q @ V((0, H.rc + .05 + .08 * perto, .30 * perto)), q, (perto * max(.001, some) * (1 + .12 * max(0, 1 - abs(f - 285) / 4)),) * 3)
        for o in enche: chave(o, f, None, None, (nv, 1, 1))
        valor(cor_barra, ((f, (*V((1, .2, .01)).lerp(V((1, .008, .012)), suave(.86, .97, nv)), 1)),))
        for v, L in txt.items():
            for o in L: ver(o, f, v == round(nv * 100) and some > .02)
        # levitação
        tl = max(0, t - tau(DROP)); sob = suave(0, 1, 1 - math.exp(-tl / 9))
        for o, p, a, r0, ex, w, fa in soltos: chave(o, f, p + V((0, 0, (a + .07 * math.sin(tl * .08 + fa)) * sob)), Quaternion(ex, w * tl) @ r0)
        # raio, rachaduras, aura, luzes e brasas
        for k, (e, L) in enumerate(raios):
            for o in L: ver(o, f, DROP <= f < 306 and (f - DROP) // 3 % 5 == k)
        chave(rach, f, None, None, (max(.001, suave(287.5, 292, f)),) * 3); chave(rach2, f, hE, None, (max(.001, suave(377.5, 383, f)),) * 3)
        chave(au, f, V((H.q.x, H.q.y, max(0, H.q.z - .62 * H_ALT))), None, (max(.001, suave(289, 298, f)),) * 3)
        for o, k in zip(chamas, fases): chave(o, f, None, Quaternion((0, 0, 1), .10 * math.sin(f * .31 + k)), (1 + .10 * math.sin(f * .7 + k), 1, .72 + .30 * math.sin(f * .55 + k * 2)))
        chave(vermelha, f, H.q + V((0, .5, .3))); chave(frente, f, H.q + V((.1, -.9, 0)))
        for o, p, z, v, fa, tam in brasas: chave(o, f, p + V((.15 * math.sin(t * .04 + fa), 0, (z + v * t) % 3.6)), None, (tam if poder else tam * .6,) * 3)
        # letreiro: entra grande e assenta
        k = (1.9 - .9 * suave(291, 296, f)) * (1 - suave(321, 325, f)) * 21 / cx[6]
        for o, y, z in let: ver(o, f, 291 <= f < 325); chave(o, f, (rng.uniform(-1, 1) * .006 * (1 - suave(296, 302, f)), (-.40 + (y + .40) * max(1, k * cx[6] / 21)) * 21 / cx[6], -1.15 + z), None, (max(.001, k),) * 3)
    for f0, (e, a) in impactos.items():
        p = pontos.get(f0, V((0, 0, .06))); grande = {288: 5, 378: 3.2}.get(f0); eixo = {342: PC - h0, 360: PD - hC}.get(f0)
        for f in range(INI, FIM + 2):
            if e:
                u = (f - f0) / 7; c = min(1, max(0, u))
                for o in e.children: ver(o, f, 0 <= u < 1)
                chave(e, f, p, None, (.85 + 1.0 * (1 - (1 - c) ** 3),) * 3)
            if a:
                u = (f - f0) / (12 if grande else 8); c = min(1, max(0, u)); k = .15 + (grande or 1.3) * (1 - (1 - c) ** 2); ver(a, f, 0 <= u < 1)
                chave(a, f, p if eixo else V((p.x, p.y, .06)), eixo.to_track_quat('Z', 'Y') if eixo else Quaternion(), (k, k, max(.01, 1.4 - 1.3 * c) * (1 if eixo else 2.5)))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', default=''); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--amostras', type=int, default=32); ap.add_argument('--saida', default='_trab/stickman/luta')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    t0 = time.time(); montar(); print('MONTAGEM', round(time.time() - t0), 's', flush=True)
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = a.amostras; s.render.fps = 30; s.frame_start, s.frame_end = INI, FIM
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2 * round(5.40 * a.escala), 2 * round(9.60 * a.escala), 100
    s.view_settings.view_transform = 'Standard'; C.acabamento(.2)
    for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(INI, FIM + 1)):
        s.render.use_motion_blur = f not in (DROP - 1, DROP)      # no corte de câmera o desfoque misturaria os dois planos
        s.frame_set(f); s.render.filepath = os.path.join(RAIZ, a.saida, f'{f:05d}.png'); bpy.ops.render.render(write_still=True)
    print('FIM', round(time.time() - t0), 's', flush=True)
