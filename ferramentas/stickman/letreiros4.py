"""Letreiros do vídeo 2, com fundo transparente: nomes e barras em cima, balões de fala e frase final.
Uso: blender -b --factory-startup -P ferramentas/stickman/letreiros4.py -- PASTA [--escala 100] [--frames 10,400]
Lê _trab/stickman/video4.json. Frames iguais ao anterior viram link, sem render novo."""
import sys, os, json, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cena as C
from cena import V, mat, RAIZ
ap = argparse.ArgumentParser(); ap.add_argument('pasta'); ap.add_argument('--escala', type=float, default=100); ap.add_argument('--frames', default=''); a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
d = json.load(open(os.path.join(RAIZ, '_trab/stickman/video4.json'))); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; AL = 16 / 9      # largura de -1 a 1, altura de -AL a AL
cam = C.camera((0, 0, 5), (0, 0, 0), 50); cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = 2 * AL
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
def cor(nome, c):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, e = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); l.new(e.outputs[0], o.inputs[0]); return m
BR, PR, VM, FU, CZ, GE, RS = cor('br', (1, 1, 1)), cor('pr', (.012, .012, .018)), cor('vm', (1, .035, .02)), cor('fu', (.03, .03, .045)), cor('cz', (.42, .42, .48)), cor('ge', (.72, .86, 1)), cor('rs', (1, .42, .32)); novos = []
def ret(x0, y, larg, alt, m, z, r=None): o = C.retangulo(larg, alt, 0, m, 0, 0, r); o.location = (x0, y, z); novos.append(o); return o
def txt(t, x, y, tam, m, z, al='CENTER', grosso=0): o = C.texto(t, tam, m, al, contorno=grosso); o.location = (x, y, z); novos.append(o); return o
def rotulo(t, x, y, tam, m, z, al='CENTER'): txt(t, x, y, tam, PR, z, al, tam * .085); txt(t, x, y, tam, m, z + .01, al)
def hud(f, k):
    """k = 1: nomes grandes da abertura; k = 0: placar da luta."""
    mo, co = (float(np.interp(f, [x for x, _ in d[n]], [y for _, y in d[n]])) for n in ('motivacao', 'constancia')); y = 1.35 - .05 * k; tam = .128 + .030 * k; larg = .86; alt = .066
    for lado, nome, v, m, b in ((-1, 'CONSTÂNCIA', co, BR, GE), (1, 'MOTIVAÇÃO', mo, VM, RS)):
        rotulo(nome, lado * .49, y, tam, m, .1); x0 = -.92 if lado < 0 else .06; yb = y - .125 - .01 * k; ret(x0 - .012, yb, larg + .024, alt + .024, BR, .0); ret(x0 - .004, yb, larg + .008, alt + .008, PR, .01)
        c = larg * max(0, min(1, v))
        if c > .012: ret(x0 if lado < 0 else x0 + larg - c, yb, c, alt, b if lado < 0 else VM, .02, min(alt / 2, c / 2)); ret((x0 if lado < 0 else x0 + larg - c) + min(.02, c / 4), yb + alt * .24, max(.004, c - min(.04, c / 2)), alt * .18, BR if lado < 0 else RS, .03)
def balao(quem, frase, x, y, tam):
    ls = frase.split('|'); h = .135 * tam; m = PR; ob = []; larg = 0
    for i, t in enumerate(ls): o = txt(t, x, y * AL + ((len(ls) - 1) / 2 - i) * h * 1.12, h, PR, .4); ob.append(o)
    bpy.context.view_layer.update(); larg = max(o.dimensions.x for o in ob) + .17; alt = h * 1.12 * len(ls) + .11; borda = VM if quem == 'motivacao' else PR
    x = max(-.94 + larg / 2, min(.94 - larg / 2, x))
    for o in ob: o.location.x = x
    ret(x - larg / 2 - .018, y * AL, larg + .036, alt + .036, borda, .30, .085); ret(x - larg / 2, y * AL, larg, alt, BR, .32, .075); top = y * AL + alt / 2; px = x + (.12 if quem == 'motivacao' else -.12)
    for e, z, mm in ((.022, .29, borda), (0, .33, BR)): novos.append(C.obj_malha('rabo', [(px - .065 - e, top - .02, z), (px + .065 + e, top - .02, z), (px + (.05 if quem == 'motivacao' else -.05), top + .13 + e * 1.8, z)], [(0, 1, 2)], mm))
def estado(f):
    nome = [p[0] for p in d['planos'] if p[1] <= f][-1]; e = []
    if nome not in d['sem_barra']: n1 = d['nomes'][1]; k = max(0., min(1., (n1 + 6 - f) / 6)); e.append(('hud', round(k, 2), *(round(float(np.interp(f, [x for x, _ in d[n]], [y for _, y in d[n]])), 3) for n in ('motivacao', 'constancia'))))
    for x in d['falas']:
        if x[0] <= f <= x[1]: e.append(('fala', x[2], x[3]))
    i, z, l1, l2 = d['final']
    if f >= i: e.append(('final', min(6, f - i), min(6, max(-1, f - i - 12))))
    return e
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 8; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 2 * round(5.4 * a.escala), 2 * round(9.6 * a.escala)
pasta = os.path.join(RAIZ, a.pasta); os.makedirs(pasta, exist_ok=True); ant = None; arq = None; feitos = 0
for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(d['fim'] + 1)):
    p = f'{pasta}/{f:05d}.png'; e = estado(f)
    if os.path.exists(p): os.unlink(p)
    if not e: ant = None; continue
    if e == ant: os.link(arq, p); continue
    for o in novos: bpy.data.objects.remove(o)
    novos.clear()
    for x in e:
        if x[0] == 'hud': hud(f, x[1])
        elif x[0] == 'fala': i = next(q for q in d['falas'] if q[0] <= f <= q[1]); balao(i[2], i[3], i[4][0], i[4][1], i[5])
        else:
            _, _, l1, l2 = d['final']
            for t, m, y, k in ((l1, VM, 1.30, x[1]), (l2, BR, 1.10, x[2])):
                if k >= 0: rotulo(t, 0, y, .190 * (1.15 - .15 * min(1, k / 4)), m, .5)
    s.render.filepath = p; bpy.ops.render.render(write_still=True); ant, arq = e, p; feitos += 1
print('LETREIROS', feitos, 'renders')
