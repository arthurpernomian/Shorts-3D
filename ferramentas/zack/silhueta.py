"""Mede a borda da perna da frente, linha a linha, no frame 0 do original e num render de calibração (alfa),
e grava a tabela usada para deformar a malha até a silhueta coincidir.
Uso: python3 silhueta.py RENDER_00000.png  -> desmontagens/dados/stitches_silhueta.json"""
import sys, json, cv2, numpy as np
o = cv2.imread('_trab/frames/zack_stitches/00000.jpg').astype(int)
r = cv2.resize(cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED), (1080, 1920))
pele = o[..., 2] > o[..., 0] + 15
def trecho(m, y):
    xs = np.where(m[y])[0]
    if len(xs) == 0: return None
    x0 = x1 = xs[0]
    for x in xs[1:]:
        if x > x1 + 12: break
        x1 = x
    return int(x0), int(x1)
tab = {}
for y in range(480, 1920, 8):
    a = trecho(pele, y); b = trecho(r[..., 3] > 128, y)
    if a and b and a[1] - a[0] > 200 and b[1] - b[0] > 200:
        tab[y] = [b[0], b[1], a[0], a[1]]
ys = sorted(tab); M = np.array([tab[y] for y in ys], float)
Y = np.array(ys, float)
for k in range(4):   # ajuste polinomial com rejeição: tira a perna de trás e o pé encostados na borda
    ok = np.ones(len(Y), bool)
    for _ in range(6):
        c = np.polyfit(Y[ok], M[ok, k], 5); res = np.abs(M[:, k] - np.polyval(c, Y))
        ok = res < max(12, 2.5 * np.median(res[ok]))
    M[~ok, k] = np.interp(Y[~ok], Y[ok], M[ok, k])
tab = {int(y): [int(v) for v in M[i]] for i, y in enumerate(ys)}
json.dump({'nota': 'linha: [borda_frente_render, borda_tras_render, borda_frente_original, borda_tras_original] em px 1080x1920, frame 0', 'linhas': tab},
          open('desmontagens/dados/stitches_silhueta.json', 'w'))
print(len(tab), list(tab.items())[::20])
