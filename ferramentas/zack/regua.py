"""Mede, frame a frame no original, os pontos (fio branco) como régua: centro do corte (x, y) e espaçamento médio
entre pontos vizinhos (px). Saída: desmontagens/dados/stitches_regua.json"""
import cv2, json, numpy as np, sys
out = {}
for f in range(100, 770, 2):
    im = cv2.imread(f'_trab/frames/zack_stitches/{f:05d}.jpg')
    sm = cv2.resize(im, (540, 960)).astype(int)
    mn, mx = sm.min(2), sm.max(2)
    m = ((mn > 175) & (mx - mn < 45)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    ok = [(cen[i][0], cen[i][1], st[i][4]) for i in range(1, n) if st[i][4] > 12 and st[i][2] < 200]
    if len(ok) < 4: continue
    ok.sort(key=lambda c: c[1])
    P = np.array([(c[0], c[1]) for c in ok])
    d = np.hypot(*np.diff(P, axis=0).T)
    d = d[(d > 8)]
    if len(d) < 3: continue
    out[f] = {'x': round(float(np.median(P[:, 0])) * 2, 1), 'y': round(float(np.median(P[:, 1])) * 2, 1),
              'passo': round(float(np.median(d)) * 2, 1), 'n': len(ok)}
json.dump(out, open('desmontagens/dados/stitches_regua.json', 'w'))
for f in list(out)[::10]: print(f, out[f])
