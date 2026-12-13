# Recorta o fundo verde (#00FF00) das imagens geradas e mede cabeça (círculo branco) de cada personagem.
import cv2, numpy as np, json, os, sys
IM = 'producoes/samurai15/imagens'; OUT = '_trab/v3/recortes'; os.makedirs(OUT, exist_ok=True)

def chave(path):
    b = cv2.imread(path, cv2.IMREAD_COLOR).astype(np.float32)
    B, G, R = b[..., 0], b[..., 1], b[..., 2]
    ex = G - np.maximum(R, B)                      # excesso de verde
    a = np.clip(1 - (ex - 40) / 80, 0, 1)          # 40→opaco, 120→transparente
    a = cv2.GaussianBlur(a, (3, 3), 0)
    G2 = np.minimum(G, np.maximum(R, B) + 10)      # tira o vazamento de verde
    o = np.dstack([B, G2, R, a * 255]).clip(0, 255).astype(np.uint8)
    return o

def cabeca(rgba, box=None):
    x0, y0, x1, y1 = box or (0, 0, rgba.shape[1], rgba.shape[0])
    s = rgba[y0:y1, x0:x1]
    m = ((s[..., :3].min(2) > 200) & (s[..., 3] > 200)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    x, y, w, h = st[i, :4]
    return [float(x0 + x + w / 2), float(y0 + y + h / 2), float(w), float(h)]

def pecas(rgba, minarea=20000):
    m = (rgba[..., 3] > 128).astype(np.uint8)
    m = cv2.dilate(m, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    r = [tuple(st[i, :4]) for i in range(1, n) if st[i, 4] > minarea]
    return sorted(r)

med = {}
for nome in ['B1_heroi_frente', 'B2_heroi_costas', 'B3_capitao']:
    o = chave(f'{IM}/{nome}.png'); cv2.imwrite(f'{OUT}/{nome}.png', o)
    ys, xs = np.where(o[..., 3] > 128)
    med[nome] = {'cab': cabeca(o), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
for nome, pref in [('B4_soldados', 'sold'), ('E1_bomba', 'bomba')]:
    o = chave(f'{IM}/{nome}.png')
    for k, (x, y, w, h) in enumerate(pecas(o)):
        p = 12; x0, y0 = max(0, x - p), max(0, y - p); x1, y1 = min(o.shape[1], x + w + p), min(o.shape[0], y + h + p)
        c = o[y0:y1, x0:x1].copy(); cv2.imwrite(f'{OUT}/{pref}{k}.png', c)
        ys, xs = np.where(c[..., 3] > 128)
        med[f'{pref}{k}'] = {'cab': cabeca(c), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], 'tam': [c.shape[1], c.shape[0]]}
json.dump(med, open(f'{OUT}/medidas.json', 'w'), indent=1)
print(json.dumps(med, indent=1))

# ---- v2: personagens com a proporção do original (corpo curto)
def corpo(rgba, cab):
    """Mede o corpo abaixo da cabeça: topo, base, largura em cada altura."""
    cx, cy, w, h = cab
    a = rgba[..., 3] > 128
    y0 = int(cy + h / 2); lin = []
    for y in range(y0, a.shape[0]):
        xs = np.where(a[y])[0]
        if len(xs): lin.append((y, int(xs.min()), int(xs.max())))
    base = lin[-1][0] if lin else y0
    larg = max(l[2] - l[1] for l in lin) if lin else 0
    return {'base': base, 'larg': larg, 'meio': [(l[0], l[1], l[2]) for l in lin[::40]]}

med2 = {}
for nome in ['B1n', 'B2n', 'B3n', 'B6n']:
    o = chave(f'{IM}/{nome}.png'); cv2.imwrite(f'{OUT}/{nome}.png', o)
    ys, xs = np.where(o[..., 3] > 128)
    c = cabeca(o) if nome != 'B2n' else None
    med2[nome] = {'cab': c, 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
    if c: med2[nome]['corpo'] = corpo(o, c)
o = chave(f'{IM}/B4n.png')
for k, (x, y, w, h) in enumerate(pecas(o)):
    p = 12; x0, y0 = max(0, x - p), max(0, y - p); x1, y1 = min(o.shape[1], x + w + p), min(o.shape[0], y + h + p)
    c = o[y0:y1, x0:x1].copy(); cv2.imwrite(f'{OUT}/soldn{k}.png', c)
    ys, xs = np.where(c[..., 3] > 128); cb = cabeca(c)
    med2[f'soldn{k}'] = {'cab': cb, 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], 'tam': [c.shape[1], c.shape[0]], 'corpo': corpo(c, cb)}
json.dump(med2, open(f'{OUT}/medidas_v2.json', 'w'), indent=1)
for k, v in med2.items(): print(k, v['cab'], v['bbox'], v.get('corpo', {}).get('base'), v.get('corpo', {}).get('larg'))
