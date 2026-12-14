"""Malha CC0 do MakeHuman (base.obj + alvos) para numpy: vértices, faces do corpo, UVs, juntas.
Baixa os arquivos em _trab/mh/ se faltarem."""
import os, numpy as np, urllib.request
RAIZ = os.path.join(os.path.dirname(__file__), '..', '..', '_trab', 'mh')
URL = 'https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'

def baixa(rel):
    p = os.path.join(RAIZ, os.path.basename(rel))
    if not os.path.exists(p):
        os.makedirs(RAIZ, exist_ok=True)
        urllib.request.urlretrieve(URL + rel, p)
    return p

def carrega(alvos=(('targets/macrodetails/universal-male-young-maxmuscle-averageweight.target', 0.8),)):
    V, VT, F, FT, grupos = [], [], [], [], {}
    g = None
    for ln in open(baixa('3dobjs/base.obj')):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('vt '): VT.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith('g '): g = ln.split()[1]
        elif ln.startswith('f '):
            idx = [p.split('/') for p in ln.split()[1:]]
            vs = [int(p[0]) - 1 for p in idx]
            if g == 'body':
                F.append(vs); FT.append([int(p[1]) - 1 for p in idx])
            else:
                grupos.setdefault(g, set()).update(vs)
    V = np.array(V)
    for rel, w in alvos:
        for ln in open(baixa(rel)):
            if ln[0] in '#\n': continue
            i, x, y, z = ln.split()
            V[int(i)] += w * np.array([float(x), float(y), float(z)])
    juntas = {k: V[list(s)].mean(0) for k, s in grupos.items() if k.startswith('joint')}
    return V, np.array(VT), F, FT, juntas

if __name__ == '__main__':
    V, VT, F, FT, J = carrega()
    print(len(V), len(F), V.min(0), V.max(0))
    for k in ('joint-r-knee', 'joint-r-ankle', 'joint-r-upper-leg', 'joint-pelvis'): print(k, J[k])
