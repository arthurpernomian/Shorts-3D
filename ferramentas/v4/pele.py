# Pele dos personagens no padrão aprovado: cabelo, chapéu e roupa (textura, contorno grosso) recortados das imagens que o
# dono gerou no ChatGPT (producoes/samurai15/imagens/B*n.png, fundo verde). O boneco vetorial (boneco.py) continua dando
# pose, rosto e membros frame a frame; a pele é presa a ele: a cabeça pelo círculo do rosto, o corpo do pescoço ao quadril.
# Uso direto (confere a medição): python3 ferramentas/v4/pele.py  → _trab/v4/pele/conferencia.jpg
import os, json, math, numpy as np, cv2, skia

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = f'{RAIZ}/producoes/samurai15/imagens'
CACHE = f'{RAIZ}/_trab/v4/pele'
# personagem/vista → (imagem, índice do personagem na imagem da esquerda para a direita, espelhada?)
FONTES = {
    ('heroi', 'frente'): ('B1n', 0), ('heroi', 'costas'): ('B2n', 0), ('capitao', 'frente'): ('B3n', 0),
    ('s_vermelho', 'frente'): ('B4n', 0), ('s_verde', 'frente'): ('B4n', 1), ('s_creme', 'frente'): ('B4n', 2),
}

def recorta_verde(img):
    """BGR → RGBA com o verde #00FF00 removido, borda suave e sem franja verde."""
    f = img.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    verdice = g - np.maximum(r, b)                      # ~255 no fundo, <30 no personagem
    a = np.clip((150 - verdice) / 90, 0, 1)
    a = cv2.morphologyEx((a * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32) / 255
    g2 = np.minimum(g, np.maximum(r, b) + 10)           # tira o vazamento de verde da borda
    return np.dstack([r, g2, b, a * 255]).clip(0, 255).astype(np.uint8)

def _circulo(pts):
    A = np.c_[2 * pts, np.ones(len(pts))]; bb = (pts ** 2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, bb, rcond=None)[0]; return cx, cy, math.sqrt(c + cx * cx + cy * cy)

def _ransac(pts, rmin, rmax, it=3000, tol=3.0):
    """Círculo que passa pelo maior número de pontos do contorno: o arco do rosto vence as bordas do cabelo."""
    rng = np.random.default_rng(0); melhor, mc = -1, None
    for _ in range(it):
        a, b, c = pts[rng.choice(len(pts), 3, replace=False)]
        try: cx, cy, r = _circulo(np.array([a, b, c]))
        except Exception: continue
        if not (rmin < r < rmax): continue
        n = int((np.abs(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) - r) < tol).sum())
        if n > melhor: melhor, mc = n, (cx, cy, r)
    cx, cy, r = mc; dent = np.abs(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) - r) < tol
    return _circulo(pts[dent])

def mede(rgba):
    """Mede um personagem recortado: rosto (centro, raio), linha do pescoço, base do corpo, largura do corpo."""
    a = rgba[..., 3] > 128; ys, xs = np.nonzero(a); y0, y1 = ys.min(), ys.max()
    larg = a.sum(1).astype(float); h = y1 - y0
    # pescoço: a linha mais estreita entre 35% e 70% da altura
    faixa = np.arange(int(y0 + 0.35 * h), int(y0 + 0.70 * h)); pesc = int(faixa[np.argmin(larg[faixa])])
    # base do corpo: abaixo do pescoço, a 1ª linha (depois do mais largo) com menos da metade da largura máxima do corpo
    corpo = larg[pesc:y1 + 1]; imax = int(np.argmax(corpo)); base = y1
    for i in range(imax, len(corpo)):
        if corpo[i] < 0.5 * corpo[imax]: base = pesc + i; break
    # rosto: pixels brancos (claros e sem cor) acima do pescoço; círculo ajustado no contorno de baixo (o de cima é cabelo)
    rgb = rgba[..., :3].astype(int); br = (rgb.min(2) > 150) & (rgb.max(2) - rgb.min(2) < 45) & a
    br[pesc:] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(br.astype(np.uint8))
    if n > 1 and st[1:, 4].max() > 0.02 * a[:pesc].sum():
        k = 1 + int(np.argmax(st[1:, 4])); m = (lab == k).astype(np.uint8)
    else:                                               # de costas: o "rosto" é a bola do cabelo
        m = a[:pesc].astype(np.uint8); m = np.vstack([m, np.zeros((a.shape[0] - pesc, a.shape[1]), np.uint8)])
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=len)[:, 0].astype(float)
    # bordas esquerda e direita de cada linha da metade de baixo do rosto (o cabelo só cobre a de cima) → círculo
    ys = np.nonzero(m.any(1))[0]; yt, yb = ys.min(), ys.max(); pts = []
    for y in range(int(yt + 0.5 * (yb - yt)), yb + 1):
        xs = np.nonzero(m[y])[0]
        if len(xs): pts += [(xs.min(), y), (xs.max(), y)]
    cx, cy, r = _circulo(np.array(pts, float))
    lin = np.nonzero(a[base - 1])[0] if base > pesc else xs
    xc = float(np.median(np.nonzero(a[pesc + imax])[0]))
    return dict(rosto=[float(cx), float(cy), float(r)], pescoco=pesc, base=int(base), topo=int(y0),
                larg_corpo=float(corpo[imax]), xc_corpo=xc)

def _personagens(nome_img):
    img = cv2.imread(f'{IMG}/{nome_img}.png'); rgba = recorta_verde(img)
    n, lab, st, _ = cv2.connectedComponentsWithStats((rgba[..., 3] > 128).astype(np.uint8))
    ks = sorted([k for k in range(1, n) if st[k, 4] > 20000], key=lambda k: st[k, 0])
    out = []
    for k in ks:
        x, y, w, h = st[k, :4]; pad = 12
        x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(rgba.shape[1], x + w + pad), min(rgba.shape[0], y + h + pad)
        sub = rgba[y0:y1, x0:x1].copy(); dil = cv2.dilate((lab[y0:y1, x0:x1] == k).astype(np.uint8), np.ones((9, 9), np.uint8))
        sub[..., 3] = (sub[..., 3] * dil).astype(np.uint8); out.append(sub)
    return out

_PELES = {}
def pele(nome, vista):
    """Devolve (cabeça, corpo, medidas) já recortados, ou None se não houver imagem para esse personagem/vista."""
    ch = (nome, vista)
    if ch not in FONTES: return None
    if ch in _PELES: return _PELES[ch]
    os.makedirs(CACHE, exist_ok=True); arq = f'{CACHE}/{nome}_{vista}'
    if not os.path.exists(arq + '.json'):
        img, i = FONTES[ch]; sub = _personagens(img)[i]; M = mede(sub)
        if vista == 'costas':
            # de costas não há rosto: ajusta um círculo à bola do cabelo (metade de baixo) e põe o cabelo ~12% maior que o rosto
            a = (sub[..., 3] > 128).astype(np.uint8); a[M['pescoco']:] = 0
            cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=len)[:, 0].astype(float)
            yt, yb = c[:, 1].min(), c[:, 1].max(); bx, by, br = _circulo(c[c[:, 1] > yt + 0.55 * (yb - yt)])
            M['rosto'] = [float(bx), float(by), float(br / 1.12)]
        cv2.imwrite(arq + '.png', cv2.cvtColor(sub, cv2.COLOR_RGBA2BGRA)); json.dump(M, open(arq + '.json', 'w'))
    sub = cv2.cvtColor(cv2.imread(arq + '.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); M = json.load(open(arq + '.json'))
    p = M['pescoco']; sob = 6                            # a cabeça desce um pouco sobre a gola, sem emenda
    cab = sub.copy(); cab[p + sob:, :, 3] = 0
    cor = sub.copy(); cor[:p - sob, :, 3] = 0; cor[M['base'] + 4:, :, 3] = 0
    _PELES[ch] = (_skimg(cab), _skimg(cor), M); return _PELES[ch]

def _skimg(rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255; pm = np.dstack([(rgba[..., :3] * a).astype(np.uint8), rgba[..., 3]])
    return skia.Image.fromarray(np.ascontiguousarray(pm), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()

AMOSTRA = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def desenha_cabeca(c, nome, vista, cab, d, inclina, espelha):
    P = pele(nome, vista)
    if P is None: return False
    img, _, M = P; cx, cy, r = M['rosto']; s = d / (2 * r)
    c.save(); c.translate(*cab); c.rotate(inclina); c.scale(-s if espelha else s, s); c.translate(-cx, -cy)
    c.drawImage(img, 0, 0, AMOSTRA); c.restore(); return True

def desenha_corpo(c, nome, vista, cab, d, ang, larg, quadril, espelha):
    """Corpo do pescoço (0,42 d abaixo do centro da cabeça) até o quadril medido; largura proporcional à imagem."""
    P = pele(nome, vista)
    if P is None: return False
    _, img, M = P; cx, cy, r = M['rosto']
    topo, fim = 0.42 * d, (quadril + 0.06) * d
    sy = (fim - topo) / (M['base'] - M['pescoco'])
    sx = larg * d / M['larg_corpo']                     # largura medida no original (frame 230: corpo 0,70 d, cápsula mais alta que larga)
    c.save(); c.translate(*cab); c.rotate(ang); c.translate(0, topo); c.scale(-sx if espelha else sx, sy)
    c.translate(-M['xc_corpo'], -M['pescoco']); c.drawImage(img, 0, 0, AMOSTRA); c.restore(); return True

if __name__ == '__main__':
    tiras = []
    for (nome, vista) in FONTES:
        _, _, M = pele(nome, vista); sub = cv2.imread(f'{CACHE}/{nome}_{vista}.png', cv2.IMREAD_UNCHANGED)
        v = np.full(sub.shape[:2] + (3,), 128, np.uint8); al = sub[..., 3:4] / 255; v = (sub[..., :3] * al + v * (1 - al)).astype(np.uint8)
        cx, cy, r = M['rosto']; cv2.circle(v, (int(cx), int(cy)), int(r), (0, 0, 255), 3)
        for y, col in ((M['pescoco'], (255, 0, 0)), (M['base'], (0, 255, 255))): cv2.line(v, (0, y), (v.shape[1], y), col, 3)
        print(nome, vista, {k: (round(x, 1) if isinstance(x, float) else x) for k, x in M.items() if k != 'rosto'}, 'rosto', [round(x) for x in M['rosto']],
              'corpo/d', round((M['base'] - M['pescoco']) / (2 * r), 2), 'larg/d', round(M['larg_corpo'] / (2 * r), 2))
        tiras.append(cv2.resize(v, (int(v.shape[1] * 500 / v.shape[0]), 500)))
    cv2.imwrite(f'{CACHE}/conferencia.jpg', np.hstack(tiras))
