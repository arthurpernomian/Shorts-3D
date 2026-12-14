"""Folha lado a lado: original | render (sobre o fundo azul medido). Uso: python3 lado.py PASTA_RENDER SAIDA.jpg f1 f2 ..."""
import sys, cv2, numpy as np
pasta, saida, fs = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
def fundo(h, w):
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    r = np.sqrt((xx - 0.45) ** 2 + ((yy - 0.55) * 0.9) ** 2)
    c0, c1 = np.array([255, 229, 173]), np.array([255, 190, 110])   # BGR: centro claro, borda saturada
    t = np.clip(r / 0.75, 0, 1)[..., None]
    return (c0 * (1 - t) + c1 * t).astype(np.float32)
cols = []
for f in fs:
    o = cv2.resize(cv2.imread(f'_trab/frames/zack_stitches/{f:05d}.jpg'), (540, 960))
    r = cv2.imread(f'{pasta}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (540, 960)).astype(np.float32)
    a = r[..., 3:4] / 255.0
    c = r[..., :3] * a + fundo(960, 540) * (1 - a)
    par = np.hstack([o, c.astype(np.uint8)])
    cv2.putText(par, f'{f} original', (8, 30), 0, 0.8, (0, 255, 255), 2); cv2.putText(par, 'recriacao', (548, 30), 0, 0.8, (0, 255, 255), 2)
    cols.append(par)
cv2.imwrite(saida, np.vstack(cols) if len(cols) < 3 else np.hstack([np.vstack(cols[::2]), np.vstack(cols[1::2] + ([np.zeros_like(cols[0])] if len(cols) % 2 else []))]))
