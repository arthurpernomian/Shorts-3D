"""Composição 2D da recriação de "How Stitches Work", frame a frame:
render RGBA -> 1080x1920 sobre o fundo azul medido -> cor casada com o frame do original (média e desvio em Lab)
-> vinheta leve. Uso: python3 compoe.py PASTA_RENDER PASTA_SAIDA [ini fim] [--forca 0.6]
"""
import sys, os, cv2, numpy as np
args = [a for a in sys.argv[1:] if not a.startswith('--')]
FORCA = float(sys.argv[sys.argv.index('--forca') + 1]) if '--forca' in sys.argv else 0.6
if '--forca' in sys.argv: args.remove(sys.argv[sys.argv.index('--forca') + 1])
ent, sai = args[0], args[1]
ini, fim = (int(args[2]), int(args[3])) if len(args) > 3 else (0, 929)
os.makedirs(sai, exist_ok=True)
W, H = 1080, 1920

def fundo():
    # céu claro #ADE5FF no meio, #7DCDFF no alto, mais saturado nas bordas (desmontagens/zack_stitches.md item 7)
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    r = np.sqrt((xx - 0.45) ** 2 + ((yy - 0.55) * 0.9) ** 2)
    c0, c1 = np.array([255, 229, 173]), np.array([255, 190, 110])
    t = np.clip(r / 0.75, 0, 1)[..., None]
    alto = np.clip(1 - yy / 0.35, 0, 1)[..., None] * 0.5
    c = c0 * (1 - t) + c1 * t
    return (c * (1 - alto) + np.array([255, 205, 125]) * alto).astype(np.float32)
FUNDO = fundo()
yy, xx = np.mgrid[0:H, 0:W]
VIN = (1 - 0.22 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)

def casa_cor(img, ref, forca):
    a = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    b = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    ma, sa = a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0) + 1e-3
    mb, sb = b.reshape(-1, 3).mean(0), b.reshape(-1, 3).std(0) + 1e-3
    k = 1 + (np.clip(sb / sa, 0.7, 1.4) - 1) * forca
    m = ma + (mb - ma) * forca
    c = (a - ma) * k + m
    return cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

for f in range(ini, fim + 1):
    p = f'{ent}/{f:05d}.png'
    if not os.path.exists(p): continue
    r = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    al = np.clip(r[..., 3:4] / 255.0, 0, 1)
    c = r[..., :3] * al + FUNDO * (1 - al)
    c = c * VIN
    ref = cv2.imread(f'_trab/frames/zack_stitches/{f:05d}.jpg')
    c = casa_cor(c, ref, FORCA)
    cv2.imwrite(f'{sai}/{f:05d}.jpg', c, [cv2.IMWRITE_JPEG_QUALITY, 93])
