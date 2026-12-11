"""Movimento por camadas (fundo x personagem), frame a frame, com fluxo óptico denso (DIS).

Câmera que anda (travelling/dolly) gera parallax: o fundo e o personagem andam diferente no quadro.
Para recriar em 2D com camadas, precisamos dos dois movimentos separados:
- fundo: transformação de similaridade (dx, dy, escala, rotação) ajustada só nos pixels fora dos corpos;
- frente: deslocamento mediano dentro das caixas dos corpos (pose do MediaPipe) e escala da caixa.

Uso: python camadas_movimento.py PASTA_FRAMES TUDO.json SAIDA.json
"""
import sys, json, glob, math
import numpy as np, cv2

pasta, tudo_p, saida = sys.argv[1:4]
frames = sorted(glob.glob(pasta + "/*.jpg"))
D = json.load(open(tudo_p))
W, H = 270, 480
S = 1080 / W
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
ys, xs = np.mgrid[4:H:6, 4:W:6]
grid = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)


def mask_corpos(corpos):
    m = np.zeros((H, W), np.uint8)
    for c in corpos:
        pts = np.array([[p[0] * W, p[1] * H] for p in c if p[3] > 0.3])
        if len(pts) < 3:
            continue
        x0, y0 = pts.min(0); x1, y1 = pts.max(0)
        px, py = (x1 - x0) * 0.35 + 6, (y1 - y0) * 0.15 + 6
        cv2.rectangle(m, (int(x0 - px), int(y0 - py * 2)), (int(x1 + px), int(y1 + py)), 255, -1)
    return m


out = []
prev = None
for i, fp in enumerate(frames):
    g = cv2.cvtColor(cv2.resize(cv2.imread(fp), (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    r = {"f": i, "fundo": None, "frente": None}
    if prev is not None and D[i]["plano"] == D[i - 1]["plano"]:
        fl = dis.calc(prev, g, None)
        m = mask_corpos(D[i - 1]["corpos"])
        v = fl[grid[:, 1].astype(int), grid[:, 0].astype(int)]
        fundo = m[grid[:, 1].astype(int), grid[:, 0].astype(int)] == 0
        if fundo.sum() > 30:
            M, inl = cv2.estimateAffinePartial2D(grid[fundo], grid[fundo] + v[fundo], method=cv2.RANSAC, ransacReprojThreshold=1.0)
            if M is not None:
                c = np.array([W / 2, H / 2]); c2 = M[:, :2] @ c + M[:, 2]
                r["fundo"] = {"dx": round(float((c2 - c)[0] * S), 2), "dy": round(float((c2 - c)[1] * S), 2),
                              "escala": round(float(math.hypot(M[0, 0], M[1, 0])), 5),
                              "rot": round(math.degrees(math.atan2(M[1, 0], M[0, 0])), 3),
                              "inliers": round(float(inl.mean()), 3)}
        if (~fundo).sum() > 10:
            vv = v[~fundo]
            r["frente"] = {"dx": round(float(np.median(vv[:, 0]) * S), 2), "dy": round(float(np.median(vv[:, 1]) * S), 2)}
    prev = g
    out.append(r)
json.dump(out, open(saida, "w"))
print("ok", len(out))
