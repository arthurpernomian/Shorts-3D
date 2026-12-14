"""Desmontagem frame a frame: mede TODOS os frames de um vídeo, na taxa nativa.

Por frame:
- corte: distância de histograma HSV ao frame anterior (hd) e diferença de pixels (pix);
- câmera: transformação de similaridade entre o frame anterior e o atual (LK + RANSAC), em px de 1080x1920:
  dx, dy, escala (zoom/dolly), rotação em graus (roll), fração de pontos coerentes (inl);
- fluxo denso (DIS): velocidade média (spd, px/s) e componente radial (rad, + = avança);
- imagem: brilho, contraste, saturação, temperatura (R-B), nitidez (variância do Laplaciano);
- legenda: caixa (x0,y0,x1,y1) do texto branco com contorno preto na faixa da legenda.
Uso: python3 medir_frames.py PASTA_FRAMES SAIDA.json [inicio] [fim]
"""
import sys, glob, json
import cv2
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from legenda import caixa_legenda

pasta, saida = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(pasta + '/*.jpg'))
a = int(sys.argv[3]) if len(sys.argv) > 3 else 0
b = int(sys.argv[4]) if len(sys.argv) > 4 else len(fs)
FPS = float(__import__("os").environ.get("FPS", "30"))
W, H = 540, 960
K = 1080 / W
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
yy, xx = np.mgrid[0:H // 2, 0:W // 2]
rx, ry = xx - W / 4, yy - H / 4
rn = np.sqrt(rx ** 2 + ry ** 2) + 1e-6
rows, prev = [], None
for i in range(a, b):
    im = cv2.imread(fs[i])
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
    g = cv2.cvtColor(cv2.resize(im, (W, H)), cv2.COLOR_BGR2GRAY)
    gs = cv2.resize(g, (W // 2, H // 2))
    bgr = im.reshape(-1, 3).mean(0)
    r = {'f': i, 't': round(i / FPS, 4), 'bri': round(float(hsv[..., 2].mean()), 1),
         'con': round(float(hsv[..., 2].std()), 1), 'sat': round(float(hsv[..., 1].mean()), 1),
         'temp': round(float(bgr[2] - bgr[0]), 1),
         'sharp': round(float(cv2.Laplacian(g, cv2.CV_32F).var()), 1),
         'leg': caixa_legenda(im)}
    if prev is not None:
        ph, pg, pgs = prev
        r['hd'] = round(float(cv2.compareHist(ph, h, cv2.HISTCMP_BHATTACHARYYA)), 4)
        r['pix'] = round(float(np.abs(g.astype(int) - pg.astype(int)).mean()), 2)
        pts = cv2.goodFeaturesToTrack(pg, 400, 0.01, 8)
        if pts is not None and len(pts) >= 8:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(pg, g, pts, None, winSize=(21, 21), maxLevel=4)
            ok = st.ravel() == 1
            if ok.sum() >= 8:
                M, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    s = float(np.hypot(M[0, 0], M[1, 0]))
                    ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                    # deslocamento do centro da imagem
                    cx, cy = W / 2, H / 2
                    ncx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2]
                    ncy = M[1, 0] * cx + M[1, 1] * cy + M[1, 2]
                    r.update(dx=round((ncx - cx) * K, 2), dy=round((ncy - cy) * K, 2), esc=round(s, 5),
                             rot=round(ang, 4), inl=round(float(inl.mean()), 3))
        fl = dis.calc(pgs, gs, None)
        fx, fy = fl[..., 0] * 2 * K, fl[..., 1] * 2 * K
        r['spd'] = round(float(np.sqrt(fx ** 2 + fy ** 2).mean() * FPS), 1)
        r['rad'] = round(float(((fx * rx + fy * ry) / rn).mean() * FPS), 1)
    rows.append(r)
    prev = (h, g, gs)
json.dump({'fps': FPS, 'frames': rows}, open(saida, 'w'))
print(saida, len(rows), 'frames')
