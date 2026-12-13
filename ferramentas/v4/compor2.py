# Composição do plano 2 (v4): céu 2D que gira com a câmera 3D + render do Blender (RGBA) + chama 2D + soldados lisos + legenda.
# Tudo amarrado à câmera resolvida no original (desmontagens/dados/samurai_camera2.json).
# Uso: python3 ferramentas/v4/compor2.py RENDER_DIR SAIDA_DIR [f0 f1]
import cv2, numpy as np, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import skia
from boneco import Boneco, Camada, compor, cor, cheio
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
CAM = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_camera2.json'))
LUA = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_lua.json'))
FPX = CAM['fpx']
COR = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_cor.json'))['bgr']   # média BGR do original, frame a frame
GANHO = {}

def calcula_ganhos(rdir, f0, f1):
    """Ganho BGR por frame para o render bater com a cor do chão do original (faixa de baixo), suavizado no tempo."""
    fs = [f for f in range(f0, f1 + 1) if os.path.exists(f'{rdir}/{f:05d}.png')]; g = []
    for f in fs:
        r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED); hh = r.shape[0]
        meu = r[int(hh * 1500 / H):, :, :3].reshape(-1, 3).astype(np.float32).mean(0) + 1
        g.append(np.clip(np.array(COR[str(f)]['baixo']) / meu, 0.4, 2.5))
    g = np.array(g); k = 4
    for i, f in enumerate(fs): GANHO[f] = g[max(0, i - k):i + k + 1].mean(0)
    # céu: topo do original ÷ topo do meu céu (média do plano)
    amostra = fs[::max(1, len(fs) // 5)]
    meu = np.mean([ceu(f)[:350].reshape(-1, 3).mean(0) for f in amostra], 0) + 1
    ori = np.mean([COR[str(f)]['topo'] for f in amostra], 0)
    CEU_G[:] = np.clip(ori / meu, 0.5, 2.0)

FONTE = ImageFont.truetype(f'{RAIZ}/assets/fontes/Nunito-Black.ttf', 76)
LEG = [(0, 4, 'He'), (5, 13, 'rolled'), (14, 16, 'the'), (17, 26, 'bomb'), (27, 31, 'into'), (32, 35, 'the'), (36, 44, 'enemy'), (45, 58, 'camp'),
       (59, 64, 'but'), (65, 71, 'made'), (72, 80, 'sure'), (81, 93, "it wouldn't"), (94, 110, 'go off.'), (111, 116, 'You'), (117, 125, 'see,'),
       (126, 153, '10,000'), (154, 173, 'Samurai'), (174, 178, 'are'), (179, 187, 'camped'),
       (188, 197, 'outside'), (198, 214, 'his city'), (215, 218, 'and'), (219, 240, 'they attack'), (241, 258, 'at sunrise.'),
       (259, 271, 'So'), (272, 289, 'he shows'), (290, 299, 'captain'), (300, 309, 'the bomb'), (310, 327, 'he built.'),
       (328, 348, 'captain'), (349, 359, 'tosses'), (360, 369, 'right'), (370, 385, 'back.'), (386, 399, 'A bomb'), (400, 406, 'that'),
       (407, 419, "doesn't"), (420, 439, 'explode?'), (440, 449, 'Get out'), (450, 468, 'of my tent.')]

# ------------------------------------------------------------------ câmera
def cam(f):
    ks = [int(x) for x in CAM['frames']]; k = str(min(max(f, min(ks)), max(ks))); d = CAM['frames'][k]; yaw, pit = d['yaw'], d['pitch']
    fw = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)])
    rt = np.array([math.cos(yaw), -math.sin(yaw), 0.0]); up = np.cross(rt, fw)
    return np.array(d['pos']), fw, rt, up

def proj(P, f):
    o, fw, rt, up = cam(f); d = np.asarray(P, float) - o; z = d @ fw
    return (W / 2 + FPX * (d @ rt) / z, H / 2 - FPX * (d @ up) / z), z

# ------------------------------------------------------------------ céu (F2a2, girando com a câmera)
_ceu = {}
def suaviza_ceu(ceu):
    """O céu do original é azul acinzentado e de pouco contraste: tira o roxo e baixa a saturação e o contraste."""
    lum = ceu.mean(2, keepdims=True); ceu = lum + (ceu - lum) * 0.4
    m = ceu.reshape(-1, 3).mean(0); return m + (ceu - m) * 0.7

def textura_ceu():
    if 'img' not in _ceu:
        im = cv2.imread(f'{RAIZ}/producoes/samurai15/imagens/F2a2.png').astype(np.float32)
        ceu = im[:740]                                      # céu + montanhas, até o horizonte da imagem (y ≈ 720)
        ceu = np.hstack([ceu[:, ::-1], ceu, ceu[:, ::-1]])  # espelha dos lados (cobre a guinada da câmera)
        ceu = suaviza_ceu(ceu)
        _ceu['img'] = ceu; _ceu['fx'] = 1050.0; _ceu['hz'] = 720.0; _ceu['cx'] = ceu.shape[1] / 2
        _ceu['topo'] = ceu[:40].reshape(-1, 3).mean(0)
    return _ceu

def ceu(f):
    t = textura_ceu(); o, fw, rt, up = cam(f)
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    dx = (xs - W / 2) / FPX; dy = -(ys - H / 2) / FPX
    D = fw[None, None, :] + dx[..., None] * rt[None, None, :] + dy[..., None] * up[None, None, :]
    az = np.arctan2(D[..., 0], D[..., 1]); el = np.arctan2(D[..., 2], np.hypot(D[..., 0], D[..., 1]))
    u = t['cx'] + t['fx'] * np.tan(np.clip(az, -1.2, 1.2)); v = t['hz'] - t['fx'] * np.tan(np.clip(el, -0.3, 1.2))
    img = cv2.remap(t['img'], u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    acima = np.clip((-v) / 500, 0, 1)[..., None]           # acima da imagem: funde no azul do topo
    return img * (1 - acima) + t['topo'][None, None, :] * 0.85 * acima

CEU_G = np.ones(3, np.float32)   # ganho do céu, recalculado por plano em calcula_ganhos (topo do original ÷ topo do meu céu)

def lua_o(f):
    ks = sorted(int(k) for k in LUA); f = min(max(f, ks[0]), ks[-1])
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f); t = 0 if a == b else (f - a) / (b - a)
    return [x + (y - x) * t for x, y in zip(LUA[str(a)], LUA[str(b)])]

def desenha_lua(fr, f):
    x, y, d = lua_o(f); r = d / 2
    g = np.zeros((H, W), np.float32); cv2.circle(g, (int(x), int(y)), int(r * 1.25), 1.0, -1)
    fr += cv2.GaussianBlur(g, (0, 0), r * 0.6)[..., None] * np.array([60, 52, 45], np.float32)
    cam_ = Camada(); c = cam_.c
    c.drawCircle(x, y, r, cheio(cor('#f1efe6')))
    p = skia.Paint(AntiAlias=True, Color=cor('#d8d6cf', 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.12))
    for (ox, oy, rr) in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.18), (-0.05, 0.35, 0.15), (0.35, -0.35, 0.1)):
        c.drawCircle(x + ox * r, y + oy * r, rr * r, p)
    compor(fr, cam_)

# ------------------------------------------------------------------ chama 2D
def chama(fr, f):
    P = CAM['fogo']; (x, y), z = proj([P[0], P[1], 0.12], f)
    if z < 0.3: return
    h = FPX * 0.55 / z; w = h * 0.5
    pisca = 0.85 + 0.15 * math.sin(f * 1.3) * math.sin(f * 0.7 + 1)
    # poça de luz da fogueira no chão: disco 3D de raio 2.6 m projetado
    poli = []
    for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        (qx, qy), qz = proj([P[0] + 2.6 * math.cos(a), P[1] + 2.6 * math.sin(a), 0.0], f)
        if qz > 0.1: poli.append((qx, qy))
    if len(poli) > 10:
        g = np.zeros((H, W), np.float32); cv2.fillPoly(g, [np.array(poli, np.int32)], 1.0)
        g = cv2.GaussianBlur(g, (0, 0), max(h * 0.9, 3))
        fr += g[..., None] * np.array([18, 62, 120], np.float32) * pisca
    # fumaça: coluna suave subindo da fogueira
    (sx, sy), _ = proj([P[0], P[1], 3.5], f)
    g = np.zeros((H, W), np.float32)
    cv2.line(g, (int(x), int(y - h)), (int(sx + math.sin(f * 0.05) * w * 0.3), int(sy)), 1.0, max(int(w * 0.5), 2))
    g = cv2.GaussianBlur(g, (0, 0), max(w * 0.35, 2)); fr[:] = fr * (1 - g[..., None] * 0.35) + g[..., None] * np.array([120, 105, 110], np.float32) * 0.35
    g = np.zeros((H, W), np.float32); cv2.ellipse(g, (int(x), int(y - h * 0.35)), (int(w * 1.1), int(h * 0.75)), 0, 0, 360, 1.0, -1)
    fr += cv2.GaussianBlur(g, (0, 0), max(h * 0.5, 2))[..., None] * np.array([40, 110, 200], np.float32) * pisca
    cm = Camada(); c = cm.c
    for k, (col, esc) in enumerate((('#f06a1e', 1.0), ('#ffae33', 0.78), ('#fff6c8', 0.55))):
        for j in range(3):
            fase = f * (0.9 + 0.37 * j) + j * 2.1 + k
            ox = (j - 1) * w * 0.35 * esc + math.sin(fase) * w * 0.06
            hh = h * esc * (0.75 + 0.25 * math.sin(fase * 1.7)) * (1.0 if j == 1 else 0.7)
            ww = w * esc * (0.55 if j == 1 else 0.38)
            pa = skia.Path(); bx, by = x + ox, y
            tip = (bx + math.sin(fase * 1.3) * ww * 0.6, by - hh)
            pa.moveTo(bx - ww, by); pa.cubicTo(bx - ww * 1.1, by - hh * 0.45, tip[0] - ww * 0.2, tip[1] + hh * 0.35, *tip)
            pa.cubicTo(tip[0] + ww * 0.2, tip[1] + hh * 0.35, bx + ww * 1.1, by - hh * 0.45, bx + ww, by); pa.close()
            c.drawPath(pa, cheio(cor(col, 235)))
    compor(fr, cm)

# ------------------------------------------------------------------ soldados
def expr_soldado(nome, f):
    tremor = f >= 76
    if nome == 's_vermelho':
        if f < 69: return dict(olhos='feliz', boca='sorriso', blush=True), 0.3
        if f < 72: return dict(olhos='ponto', boca='o'), 0.1
        return dict(olhos='susto', boca='aberta', tremor=tremor), 0.0
    if nome == 's_verde':
        if f < 66: return dict(olhos='tedio', boca='smirk'), -0.25
        if f < 69: return dict(olhos='tedio', boca='linha'), -0.1
        if f < 72: return dict(olhos='ponto', boca='o'), 0.0
        return dict(olhos='susto', boca='o', tremor=tremor), 0.0
    if f < 63: return dict(olhos='tedio', boca='smirk'), -0.3
    if f < 66: return dict(olhos='tedio', boca='linha'), -0.15
    if f < 72: return dict(olhos='ponto', boca='o'), 0.0
    return dict(olhos='susto', boca='aberta', tremor=tremor), 0.0

SOLD = [('s_vermelho', 'cab_vermelho', 'd_vermelho', 7), ('s_verde', 'cab_verde', None, 19), ('s_creme', 'cab_creme', None, 31)]

def soldados(fr, f, gb=np.ones(3)):
    if f < 40: return
    cm = Camada(); c = cm.c; itens = []
    for nome, kc, kd, sem in SOLD:
        P = np.array(CAM[kc]); dd = CAM[kd] if kd else CAM['cab_d']
        (x, y), z = proj(P, f)
        if z < 0.3: continue
        d = FPX * dd / z; ex, yaw = expr_soldado(nome, f)
        if ex.get('tremor'): x += math.sin(f * 2.7 + sem) * d * 0.015
        assento = 0.47 if nome != 's_vermelho' else 0.45
        quad = np.array([P[0], P[1], assento]); pes = []; joe = []
        for lado in (-1, 1):
            (px, py), _ = proj([P[0] + lado * dd * 0.18, P[1] - 0.32, 0.0], f); pes.append((px, py))
            (kx, ky), _ = proj([P[0] + lado * dd * 0.22, P[1] - 0.3, assento], f); joe.append((kx, ky))
        if f < 72: maos = [(joe[0][0] - d * 0.05, joe[0][1]), (joe[1][0] + d * 0.05, joe[1][1])]
        else:
            sobe = min((f - 72) / 4, 1.0)
            alto = [(x - d * 0.62, y + d * 0.2), (x + d * 0.62, y + d * 0.2)]
            maos = [(joe[i][0] + (alto[i][0] - joe[i][0]) * sobe, joe[i][1] + (alto[i][1] - joe[i][1]) * sobe) for i in range(2)]
        itens.append((z, nome, (x, y), d, maos, pes, ex, yaw, sem))
    for z, nome, cab, d, maos, pes, ex, yaw, sem in sorted(itens, key=lambda t: -t[0]):
        Boneco(nome).desenha(c, cab, d, 0, maos, pes, 'frente', yaw, ex, f + sem, lados_braco=(-1, 1), lados_perna=(1, -1))
    # luz: azul da lua com calor da fogueira (multiplicador BGR)
    compor(fr, cm, tom=(0.97, 0.96, 1.0))   # rostos brancos como no original (~248,245,249)

# ------------------------------------------------------------------ legenda
def legenda(img, f):
    l = next((x for x in LEG if x[0] <= f <= x[1]), None)
    if l is None: return img
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    txt = l[2]; w = d.textlength(txt, font=FONTE); x = W / 2 - w / 2; y = 1376 - 76 * 0.78
    sombra = Image.new('L', pil.size, 0); ds = ImageDraw.Draw(sombra)
    ds.text((x + 3, y + 6), txt, font=FONTE, fill=150, stroke_width=8, stroke_fill=150)
    pil.paste((0, 0, 0), (0, 0), sombra.filter(ImageFilter.GaussianBlur(6)))
    d.text((x, y), txt, font=FONTE, fill=(255, 255, 255), stroke_width=7, stroke_fill=(10, 10, 10))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

# ------------------------------------------------------------------ frame
def frame(rdir, f):
    r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    gb = GANHO.get(f, np.ones(3))
    fr = ceu(f) * CEU_G; desenha_lua(fr, f)
    a = r[..., 3:4] / 255; fr = fr * (1 - a) + r[..., :3] * gb * a
    chama(fr, f); soldados(fr, f, np.sqrt(gb))
    return legenda(np.clip(fr, 0, 255).astype(np.uint8), f)

if __name__ == '__main__':
    rdir, sdir = sys.argv[1], sys.argv[2]; os.makedirs(sdir, exist_ok=True)
    f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (25, 135)
    calcula_ganhos(rdir, f0 - 4, f1 + 4)
    for f in range(f0, f1 + 1):
        if os.path.exists(f'{rdir}/{f:05d}.png'): cv2.imwrite(f'{sdir}/{f:05d}.jpg', frame(rdir, f), [cv2.IMWRITE_JPEG_QUALITY, 92])
