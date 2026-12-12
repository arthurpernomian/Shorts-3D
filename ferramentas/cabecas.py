"""Rastreia cabeças brancas com contorno preto (estilo Rick Clips) em cada frame.
Saída: por frame, lista de [cx, cy, raio] em px de 1080x1920 (exclui a lua: sem contorno escuro)."""
import sys, glob, json
import cv2, numpy as np
pasta, saida, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = sorted(glob.glob(pasta + '/*.jpg'))
out = {}
for i in range(a, b):
    im = cv2.imread(fs[i]); sm = cv2.resize(im, (540, 960))
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] > 200) & (hsv[..., 1] < 45)).astype(np.uint8)
    white[620:700] = 0  # faixa da legenda (y 1240-1400 em resolução cheia)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    dark = (hsv[..., 2] < 60).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white)
    heads = []
    for k in range(1, n):
        x, y, w, h, area = st[k]
        if area < 120 or w < 10 or h < 10: continue
        fill = area / (w * h)
        if fill < 0.55 or not 0.6 < w / h < 1.6: continue
        ring = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8)) - (lab == k).astype(np.uint8)
        dk = dark[ring > 0].mean()
        if dk < 0.25: continue  # lua e luzes não têm contorno preto
        heads.append([int(cen[k][0] * 2), int(cen[k][1] * 2), int(max(w, h))])
    out[i] = sorted(heads, key=lambda h: -h[2])[:6]
json.dump(out, open(saida, 'w'))
