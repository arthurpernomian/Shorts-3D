"""Efeitos sonoros da luta v2, a partir dos golpes gravados por luta2.py. Uso: PYTHON_DO_BLENDER efeitos2.py luta2.json SAIDA.wav"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from musica import efeitos, gravar
d = json.load(open(sys.argv[1])); ev = []
for f, g in d['golpes']:
    if f == d['drop']: ev += [(f, 'trovao', 1, 0), (f, 'boom', .8, 0)]; continue
    ev += [(f, 'sopro' if g < 3 else 'soprao', {1: .40, 2: .55, 3: .75}[g], (-.3, .3)[f % 2]), (f, 'pancada' if g < 3 else 'pancadao', {1: .60, 2: .80, 3: 1}[g], 0)]
    if g == 3: ev.append((f, 'boom', .55, 0))
ev += [(34, 'coracao', .9, 0), (44, 'coracao', .9, 0), (54, 'coracao', 1, 0), (248, 'trovao', .7, 0)]; gravar(sys.argv[2], efeitos(300, ev), .8)
