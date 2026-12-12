"""Recria os 5 primeiros segundos do Zack "Blank Round" frame a frame, com os bonecos 2D.

Cada camada segue o que foi medido nos frames do Zack (relatório em cerebro/desmontagens/relatorio_zack_blank):
  f0–f18   fila de soldados (E1) em travelling com pull-out; os rifles (E2) sobem entre f11 e f18
  f19–f26  chicote da fila para o ponto de vista sobre o ombro (E3)
  f27–f31  ponto de vista; clarão no f31
  f32–f36  voo para a frente até o prisioneiro (E3 → E4)
  f37–f61  push-in lento no prisioneiro com as balas de frente (E5) chegando
  f62–f71  órbita para o céu (E4 → E6); as balas giram de frente → 3/4 → de lado
  f72–f149 céu com as balas em câmera lenta (trajetórias medidas por frame); a bala do meio vira rastro e some
Uso: python exato_5s.py SAIDA.mp4 [--quadros 0,10,30]
"""
import sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
W, H = 1080, 1920
FPS = 30000 / 1001
N = 150
D = "entrega/pelotao/chatgpt/exato/"; T = "_trab/exato/"
clamp = lambda x, a, b: max(a, min(b, x))
ease_io = lambda u: u * u * (3 - 2 * u)
ease_out = lambda u: 1 - (1 - u) ** 3
ease_in = lambda u: u ** 3
def back_out(u, s=1.2):
    u -= 1; return u * u * ((s + 1) * u + s) + 1
def interp(f, keys):  # keys: [(f, valor)], linear por partes
    fs, vs = zip(*keys); return float(np.interp(f, fs, vs))
def kp(f, keys, fn=ease_io):  # por partes com easing
    if f <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b: u = (f - a) / (b - a); return va + (vb - va) * fn(u)
    return keys[-1][1]

def rgba(img, mask, feather=1.5):
    a = mask.astype(np.float32)
    if feather: a = cv2.GaussianBlur(a, (0, 0), feather)
    return np.dstack([img.astype(np.float32), a * 255])

def chroma(img):
    f = img.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    verde = np.clip((g - np.maximum(r, b) - 25) / 60, 0, 1)
    a = 1 - verde
    g2 = np.minimum(g, np.maximum(r, b) * 1.05)  # tira o vazamento de verde
    out = np.dstack([b, g2, r, a * 255])
    return out

def crop_alpha(s):
    ys, xs = np.where(s[..., 3] > 4); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return s[y0:y1, x0:x1].copy(), (x0, y0)

# ---------------- recursos ----------------
E1 = cv2.imread(D + "E1_fila_sem_bracos_sem_rifles.png")
E1F = cv2.imread(T + "E1_fundo.png").astype(np.float32)
SOLD = []
for i in range(1, 6):
    m = cv2.imread(T + f"E1_s{i}.png", 0) > 127
    s, (x0, y0) = crop_alpha(rgba(E1, m))
    SOLD.append({"spr": s, "off": (x0, y0), "mask": m})
RIFLE, _ = crop_alpha(chroma(cv2.imread(D + "E2_rifle_isolado.png")))
E5 = chroma(cv2.imread(D + "E5_projetil_tres_angulos.png"))
w5 = E5.shape[1]
BAL = {}
def _cor_zack(sp):
    rgb = sp[..., :3]; cinza = rgb.mean(2, keepdims=True)
    rgb = cinza + (rgb - cinza) * 0.62  # menos saturado
    rgb = rgb * 0.62 + np.array([178, 196, 238], np.float32) * 0.38 * (sp[..., 3:4] > 0)  # pêssego claro do Zack
    # luz de contorno branca na borda de cima (sol alto)
    al = sp[..., 3] / 255.0; hh = sp.shape[0]
    topo = np.clip(al - np.vstack([np.zeros((max(2, hh // 14), al.shape[1])), al[:-max(2, hh // 14)]]), 0, 1)
    topo = cv2.GaussianBlur(topo.astype(np.float32), (0, 0), max(1.5, hh / 40))
    rgb += topo[..., None] * np.array([90, 90, 90], np.float32)
    sp[..., :3] = np.clip(rgb, 0, 255); return sp
for nome, (a, b) in {"frente": (0, 0.26), "34": (0.26, 0.56), "lado": (0.56, 1.0)}.items():
    BAL[nome], _ = crop_alpha(E5[:, int(a * w5):int(b * w5)].copy()); BAL[nome] = _cor_zack(BAL[nome])
BAL_FD = BAL['frente'].copy(); BAL_FD = cv2.GaussianBlur(BAL_FD, (0, 0), 2.5)
E3 = cv2.imread(D + "E3_pov_sobre_ombro.png").astype(np.float32)
E4 = cv2.imread(D + "E4_prisioneiro_no_poste.png")
E4m = cv2.imread(T + "E4_prisioneiro.png", 0) > 127
E6 = cv2.imread(D + "E6_ceu_das_balas.png").astype(np.float32)

# prisioneiro: recorte + poste prolongado para cima (o Zack mostra o topo do poste)
EXT = 300
pr = rgba(E4, E4m)
cols = np.where(E4m[5])[0]; px0, px1 = cols.min(), cols.max() + 1
faixa = pr[0:60, px0:px1]
topo = np.zeros((EXT, pr.shape[1], 4), np.float32)
for y in range(0, EXT, 60): topo[y:y + 60, px0:px1] = faixa[:min(60, EXT - y)]
capm = np.zeros((EXT, pr.shape[1]), np.uint8); capm[34:] = 1
cv2.ellipse(capm, ((int(px0) + int(px1)) // 2, 34), ((int(px1) - int(px0)) // 2, 10), 0, 180, 360, 1, -1)
topo[..., 3] *= capm.astype(np.float32)
PRIS = np.vstack([topo, pr])
PR_ANC = ((px0 + px1) / 2, 440 + EXT)  # centro do capuz (x do poste, y do capuz) em coords do recorte
PR_H = 1216 - 440  # capuz → pés em px do E4
POST_W = px1 - px0
# fundo do prisioneiro sem a sombra (a sombra é redesenhada presa aos pés)
E4F = cv2.imread(T + "E4_fundo_sem_sombra.png")
if E4F is None:
    sys.path.insert(0, "ferramentas"); from acoes import lama
    f0 = cv2.imread(T + "E4_fundo.png"); hsv = cv2.cvtColor(f0, cv2.COLOR_BGR2HSV)
    v = hsv[..., 2].astype(np.float32); ref = cv2.medianBlur(f0, 61); vr = cv2.cvtColor(ref, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32)
    som = (v < vr * 0.78); som[:700] = False
    som = cv2.dilate(cv2.morphologyEx(som.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((25, 25), np.uint8))
    E4F = lama(f0, som); cv2.imwrite(T + "E4_fundo_sem_sombra.png", E4F)
E4F = cv2.GaussianBlur(E4F.astype(np.float32), (0, 0), 5)  # profundidade de campo do Zack

def paste(can, spr, M, alpha=1.0):
    """Cola sprite RGBA em can (float BGR) com transformação afim M (2x3)."""
    out = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = out[..., 3:4] / 255.0 * alpha
    can *= (1 - a); can += out[..., :3] * a
    return can

def M_sc(s, ax, ay, tx, ty, ang=0.0):
    """Leva o ponto (ax, ay) da imagem para (tx, ty) na tela, com escala s e rotação ang (graus)."""
    ax, ay, tx, ty, ang, s = map(float, (ax, ay, tx, ty, ang, s))
    M = cv2.getRotationMatrix2D((ax, ay), ang, s); M[0, 2] += tx - ax; M[1, 2] += ty - ay; return M

def plate(img, M):
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)

INK = (24, 28, 34)
def braco(can, p0, p1, larg, curva):
    """Braço do boneco: traço preto fino (curva quadrática) e mão em bolinha escura."""
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
    c = (p0 + p1) / 2 + n * curva
    pts = [(1 - u) ** 2 * p0 + 2 * (1 - u) * u * c + u * u * p1 for u in np.linspace(0, 1, 24)]
    cv2.polylines(can, [np.int32(np.array(pts) * 4)], False, INK, max(1, int(larg)), cv2.LINE_AA, shift=2)
    cv2.circle(can, (int(p1[0] * 4), int(p1[1] * 4)), int(larg * 1.9 * 4), INK, -1, cv2.LINE_AA, shift=2)

# ---------------- f0–f26: a fila ----------------
# geometria de cada soldado em px do E1: centro x do corpo, topo do corpo (logo abaixo da cabeça), largura e altura do corpo
CORPO = [(322, 405, 230, 315), (642, 440, 175, 245), (903, 455, 135, 195), (1113, 470, 110, 160), (1297, 480, 95, 135)]
PERNA = [11, 9, 7.5, 6.5, 5.5]
# início da subida do rifle (o de trás primeiro, o da frente por último, como no Zack)
# Ângulo do rifle de cada soldado em cada frame, MEDIDO no Zack (retas do rifle por Hough, f0–f23; graus, + = cano para baixo).
# Regra do padrão: nada de easing inventado. A ação segue a curva medida, suavizada só para tirar o ruído da medição.
# O soldado 0 é o mais perto. Os de trás já começam mais altos, e todos chegam na mira juntos, perto de f21–f22.
RIFLE_ZACK = {
    0: [(0, 45), (11, 45), (12, 42), (13, 41.2), (14, 40.5), (15, 37.5), (16, 35.5), (17, 32.6), (18, 29.2), (19, 23.8), (20, 14.9), (21, 8), (22, 0), (23, -3)],
    1: [(0, 40), (5, 40), (6, 37.5), (11, 36), (12, 33), (14, 32.5), (15, 31), (16, 28.4), (17, 25.5), (18, 21.4), (19, 16.5), (20, 8.5), (21, 3.2), (22, 0), (23, -3)],
    2: [(0, 44.7), (1, 40.9), (2, 38.3), (3, 37), (7, 36.5), (8, 31), (9, 29.5), (10, 28.5), (11, 27.2), (12, 25.6), (13, 23.8), (14, 22.9), (15, 20.6), (16, 19.9), (17, 18.1), (18, 15.2), (19, 13.6), (20, 8.3), (21, 2), (22, 0), (23, -3)],
    3: [(0, 35.9), (2, 33.5), (4, 31.6), (5, 29.8), (7, 22), (9, 19), (10, 16), (11, 14.5), (13, 12.5), (16, 10.5), (17, 7), (18, 4.7), (19, 2.6), (20, 1.5), (21, 0), (23, -3)],
    4: [(0, 33), (5, 27), (9, 17), (13, 11), (17, 5), (20, 0), (23, -3)],
}
_ff = np.arange(-10, 40, 0.05)
def _suave(keys):
    v = np.interp(_ff, [k[0] for k in keys], [k[1] for k in keys])
    g = np.exp(-0.5 * (np.arange(-60, 61) * 0.05 / 1.2) ** 2); g /= g.sum()  # gaussiana de 1,2 frame
    return np.convolve(np.pad(v, 60, mode="edge"), g, mode="valid")
RIFLE_CURVA = {i: _suave(k) for i, k in RIFLE_ZACK.items()}
def ang_rifle(i, f): return float(np.interp(f, _ff, RIFLE_CURVA[i]))

def cam_fila(f):
    """Câmera da fila medida no Zack: a fila anda para a direita do quadro e afasta (pull-out ~23%)."""
    s = kp(f, [(0, 1.75), (6, 1.62), (12, 1.47), (18, 1.38), (26, 1.38)], lambda u: u)
    # x de tela do soldado 1 (o da frente): entra pela esquerda em f3 e assenta em ~0,33 em f18
    x1 = kp(f, [(0, -0.25), (6, 0.08), (12, 0.25), (18, 0.33)], ease_out) if f <= 18 else 0.33 + (f - 18) * 0.012 + ease_in(clamp((f - 20.5) / 3.0, 0, 1)) * 1.1
    y_lin = kp(f, [(0, 0.30), (18, 0.36), (26, 0.36)], ease_io)  # altura na tela da linha y=300 do E1
    return s, x1 * W, y_lin * H

def fila(f):
    s, X1, Y = cam_fila(f)
    # fundo: o céu e as montanhas andam mais devagar (parallax); o chão anda com os bonecos
    M = M_sc(s, CORPO[0][0], 300, X1, Y)
    chao = plate(E1F, M)
    s0, X0, Y0 = cam_fila(0)
    Mc = M_sc(s * 0.93, CORPO[0][0], 300, X0 + (X1 - X0) * 0.55, Y)
    ceu = plate(E1F, Mc)
    hz = Y + (480 - 300) * s
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    a = np.clip((yy - (hz - 25)) / 50, 0, 1)
    can = ceu * (1 - a) + chao * a
    for i in range(4, -1, -1):  # de trás para a frente
        sd = SOLD[i]; ox, oy = sd["off"]
        Ms = M_sc(s, CORPO[0][0] - ox, 300 - oy, X1, Y)
        can = paste(can, sd["spr"], Ms)
        cx, top, bw, bh = CORPO[i]
        # pose do rifle (coords E1): o ângulo vem da curva do Zack; coronha e mãos acompanham na mesma proporção
        L = bh * 1.75
        a_ini, a_fim = RIFLE_CURVA[i][0], -3.0
        ang = ang_rifle(i, f)
        k = clamp((a_ini - ang) / (a_ini - a_fim), 0, 1)
        cor0 = np.array([cx - bw * 0.30, top + bh * 0.22])
        cor1 = np.array([cx - bw * 0.05, top + bh * 0.06])
        cor = cor0 + (cor1 - cor0) * k
        d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        mao_t = cor + d * L * 0.20; mao_f = cor + d * L * 0.50
        omb_l = np.array([cx + bw * 0.18, top + bh * 0.16]); omb_p = np.array([cx - bw * 0.22, top + bh * 0.14])
        def tela(p): return (X1 + (p[0] - CORPO[0][0]) * s, Y + (p[1] - 300) * s)
        lw = PERNA[i] * s
        # braço de trás, rifle, braço da frente
        braco(can, tela(omb_l), tela(mao_t), lw, 14 * s * (1 - 2 * k))
        rs = L / RIFLE.shape[1]
        Mr = M_sc(rs * s, 0, RIFLE.shape[0] * 0.62, *tela(cor), ang=-ang)
        can = paste(can, RIFLE, Mr)
        braco(can, tela(omb_p), tela(mao_f), lw, -18 * s)
    return can

# ---------------- f19–f36: ponto de vista ----------------
def pov(f, zoom=1.0, alvo=None):
    s = 1.25 * zoom
    ax, ay = 922, 676  # prisioneiro no E3
    tx, ty = (0.88 * W, 0.44 * H) if alvo is None else alvo
    if f < 27:  # chegando do chicote: vem da esquerda e gira
        u = clamp((f - 22.4) / 4.6, 0, 1); k = ease_out(u)
        tx -= (1 - k) * 1100; ang = (1 - k) * -9
    else:
        ang = 0.0; tx += (f - 27) * -2.0; ty += (f - 27) * 1.5  # deriva mínima da mão
    return plate(E3, M_sc(s, ax, ay, tx, ty, ang))

def clarao(can, f):
    mx, my = 704 * 1.25 + (0.88 * W - 922 * 1.25) - 8, 730 * 1.25 + (0.44 * H - 676 * 1.25) + 6
    k = {31: 1.0, 32: 0.35}.get(int(f), 0.0)
    if k:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = (xx - mx) ** 2 + (yy - my) ** 2
        g = np.exp(-r2 / (2 * 70 ** 2)) + 0.5 * np.exp(-r2 / (2 * 190 ** 2))
        can += (g * k)[..., None] * np.array([210, 245, 255], np.float32)
    return can

# ---------------- f34–f61: prisioneiro ----------------
PR_KEYS = [  # (frame, x do capuz, y do capuz, altura capuz→pés) — frações da tela, medidas no Zack
    (33, 0.70, 0.42, 0.10), (34, 0.44, 0.45, 0.22), (37, 0.40, 0.445, 0.25), (38, 0.388, 0.446, 0.261), (40, 0.383, 0.434, 0.293),
    (42, 0.397, 0.437, 0.323), (44, 0.425, 0.426, 0.333), (46, 0.46, 0.428, 0.361), (48, 0.478, 0.432, 0.368), (50, 0.486, 0.431, 0.371),
    (52, 0.494, 0.439, 0.372), (54, 0.503, 0.438, 0.377), (56, 0.516, 0.442, 0.388), (58, 0.516, 0.447, 0.40), (60, 0.521, 0.472, 0.409),
    (61, 0.56, 0.49, 0.41)]

def prisioneiro(f, dx=0.0, dy=0.0):
    x = interp(f, [(k[0], k[1]) for k in PR_KEYS]) * W + dx
    y = interp(f, [(k[0], k[2]) for k in PR_KEYS]) * H + dy
    h = interp(f, [(k[0], k[3]) for k in PR_KEYS]) * H
    s = h / PR_H
    # fundo (morros grandes e desfocados, como na lente longa do Zack): anda menos que o prisioneiro
    sb = s * 2.3
    duna = 300  # topo das dunas no E4
    ydun = (0.20 - (f - 37) * 0.002) * H + dy * 0.6
    Mb = M_sc(sb, 422, duna, W / 2 + (x - W / 2) * 0.35 + dx * 0.6, ydun)
    can = plate(E4F, Mb)
    # sombra presa aos pés, para a esquerda (como no Zack)
    pe = (x, y + h)
    sh = np.zeros((H, W), np.float32)
    poly = np.array([[pe[0] + POST_W * s * 0.3, pe[1]], [pe[0] - h * 1.9, pe[1] - h * 0.10], [pe[0] - h * 1.9, pe[1] - h * 0.04], [pe[0] - POST_W * s * 0.3, pe[1] + h * 0.02]])
    cv2.fillPoly(sh, [np.int32(poly)], 1.0); sh = cv2.GaussianBlur(sh, (0, 0), 3 + s * 4)
    can *= (1 - 0.42 * sh[..., None] * np.array([1.0, 0.95, 0.85], np.float32))
    can = paste(can, PRIS, M_sc(s, PR_ANC[0], PR_ANC[1], x, y))
    return can

# balas de frente chegando (posições medidas nos frames do Zack, em px de tela)
BOLAS = [
    {"k": [(37, 540, 948, 70), (40, 570, 960, 88), (45, 672, 996, 105), (53, 762, 984, 120), (58, 786, 930, 128), (61, 840, 900, 132)]},
    {"k": [(39, 120, 560, 70), (40, 150, 552, 80), (45, 408, 528, 105), (53, 480, 600, 118), (58, 510, 600, 126), (61, 420, 612, 132)]},
    {"k": [(39, 140, 1290, 72), (40, 162, 1266, 80), (45, 192, 996, 104), (53, 312, 1080, 118), (58, 378, 1110, 126), (61, 300, 1110, 132)]},
    {"k": [(43, 330, 1240, 85), (45, 372, 1272, 100), (53, 450, 1422, 120), (58, 462, 1440, 128), (61, 470, 1450, 134)]},
]
def bola(can, b, f, dx=0.0, dy=0.0, tipo="frente", alpha=0.95):
    k = b["k"]
    if f < k[0][0]: return can
    x = interp(f, [(a[0], a[1]) for a in k]) + dx; y = interp(f, [(a[0], a[2]) for a in k]) + dy
    d = interp(f, [(a[0], a[3]) for a in k])
    spr = BAL[tipo]; s = d / spr.shape[0]
    if tipo == "frente": spr = BAL_FD
    return paste(can, spr, M_sc(s, spr.shape[1] / 2, spr.shape[0] / 2, x, y), alpha)

# ---------------- f62–f149: céu ----------------
with open(T + "zack_blobs.json") as fh: BLOBS = {int(k): v for k, v in json.load(fh).items()}
def trilha(x0, y0, f0, f1):
    tr = {}; x, y = x0, y0
    for f in range(f0, f1 + 1):
        cand = [b for b in BLOBS[f] if b[1] < 1770 and b[2] > 150 and abs(b[0] - x) < 90 and abs(b[1] - y) < 90]
        if cand:
            b = min(cand, key=lambda b: abs(b[0] - x) + abs(b[1] - y)); x, y = b[0], b[1]; tr[f] = (x, y, b[2])
    return tr
B1 = trilha(688, 247, 72, 160); B2 = trilha(400, 1580, 72, 160); B3 = trilha(557, 970, 72, 118)
def pos(tr, f, w_fix):
    fs = sorted(tr); f = clamp(f, fs[0], fs[-1])
    x = np.interp(f, fs, [tr[a][0] for a in fs]); y = np.interp(f, fs, [tr[a][1] for a in fs])
    return x, y, w_fix
WB = {1: lambda f: interp(f, [(72, 420), (100, 465), (150, 495)]), 2: lambda f: interp(f, [(72, 430), (100, 462), (150, 470)]),
      3: lambda f: 462.0, 4: lambda f: 480.0}
# B4: bala de baixo à direita, cortada pela borda (posição do canto esquerdo medida)
B4K = [(72, 860, 1700), (80, 831 + 240, 1666 + 55), (100, 783 + 240, 1809 + 55), (120, 764 + 240, 1846 + 55), (150, 760 + 240, 1915 + 55)]
CEU_Y = [(66, 0.62), (72, 0.80), (80, 0.86), (120, 0.90), (150, 0.92)]

def bala_lado(can, x, y, w, alpha=1.0, fantasma=0.0, aura=False):
    spr = BAL["lado"]; s = w / spr.shape[1]
    if aura:  # contorno azul-violeta da bala de festim (como no Zack)
        a = spr[..., 3]; borda = cv2.GaussianBlur(a, (0, 0), 6) * (1 - a / 255.0)
        g = np.zeros_like(spr); g[..., :3] = np.array([255, 120, 150], np.float32); g[..., 3] = np.clip(borda * 1.6, 0, 255)
        can = paste(can, g, M_sc(s, spr.shape[1] / 2, spr.shape[0] / 2, x, y), alpha * (1 - fantasma))
    if fantasma > 0:  # a bala que "não é de verdade": vira rastro de luz e some
        g = spr.copy(); g[..., :3] = g[..., :3] * (1 - fantasma) + np.array([255, 235, 215], np.float32) * fantasma
        lin = np.zeros_like(g[..., 3]); hh = g.shape[0]
        for yy in (int(hh * 0.30), int(hh * 0.55), int(hh * 0.72)): lin[yy - 3:yy + 3] = 255
        lin = cv2.GaussianBlur(lin, (0, 0), 3) * (g[..., 3] > 10)
        g[..., 3] = g[..., 3] * (1 - fantasma) * 0.9 + lin * fantasma * 0.8
        spr = g
    can = paste(can, spr, M_sc(s, spr.shape[1] / 2, spr.shape[0] / 2, x, y), alpha)
    return can

_z = cv2.imread("_trab/frames/zack_blank_round/00101.jpg").astype(np.float32)
_hz = cv2.cvtColor(_z.astype(np.uint8), cv2.COLOR_BGR2HSV)
CEU_Z = np.zeros((H, 1, 3), np.float32)
for _y in range(H):
    _ok = (_hz[_y, :, 0] > 90) & (_hz[_y, :, 0] < 135) & (_z[_y, :, 0] > _z[_y, :, 2] + 6) & (_hz[_y, :, 2] > 150)
    CEU_Z[_y, 0] = np.median(_z[_y][_ok], 0) if _ok.sum() > 50 else (CEU_Z[_y - 1, 0] if _y else _z[_y].mean(0))

def ceu(f, dx=0.0, dy=0.0):
    s = 1.8; hy = interp(f, CEU_Y) * H
    can = plate(E6, M_sc(s, 512, 1336, W / 2 + dx, hy + dy))
    # morros desfocados (profundidade de campo do Zack)
    yb = int(clamp(hy + dy - 40, 0, H));
    if yb < H: can[yb:] = cv2.GaussianBlur(can[yb:], (0, 0), 9) * 0.6 + np.array([222, 214, 222], np.float32) * 0.4  # névoa
    # céu com a mesma cor do Zack, linha a linha (medido no frame 100 do original)
    lim = int(clamp(hy + dy - 80, 0, H))
    if lim > 0:
        m = can[:lim].mean(1, keepdims=True)
        wgt = np.clip((lim - np.arange(lim, dtype=np.float32)) / 160, 0, 1)[:, None, None]  # emenda suave perto dos morros
        can[:lim] += (CEU_Z[:lim] - m) * wgt
    if f >= 72:
        x, y, _ = pos(B1, f, 0); can = bala_lado(can, x + dx, y + dy, WB[1](f))
        if f <= 140:
            x, y, _ = pos(B3, min(f, 112), 0); fa = clamp((f - 110) / 24, 0, 1) * 0.85
            can = bala_lado(can, x + dx, y + dy, WB[3](f), 1.0 - clamp((f - 128) / 12, 0, 1), fa, aura=True)
        x, y, _ = pos(B2, f, 0); can = bala_lado(can, x + dx, y + dy, WB[2](f))
        x = interp(f, [(a[0], a[1]) for a in B4K]); y = interp(f, [(a[0], a[2]) for a in B4K]); can = bala_lado(can, x + dx, y + dy, WB[4](f))
    return can

# ---------------- montagem ----------------
def cena(f):
    if f < 19: return fila(f)
    if f < 27:  # chicote: a fila sai acelerando para a direita, o ponto de vista entra pela esquerda freando
        a = clamp((f - 22.4) / 1.0, 0, 1)
        if a <= 0: return fila(f)
        if a >= 1: return pov(f)
        return fila(f) * (1 - a) + pov(f) * a
    if f < 32:
        c = pov(f); return clarao(c, f)
    if f < 34:  # voo: zoom rápido no prisioneiro
        u = (f - 31) / 3; z = 1 + 2.6 * ease_in(u)
        c = pov(f, z, (0.88 * W + (0.55 * W - 0.88 * W) * u, 0.44 * H))
        if f >= 32.5:
            a = clamp((f - 32.5) / 1.5, 0, 1); c = c * (1 - a) + prisioneiro(max(f, 33)) * a
        return clarao(c, f)
    if f < 62:
        c = prisioneiro(f)
        for b in BOLAS: c = bola(c, b, f)
        return c
    if f < 72:  # órbita: o mundo anda para a direita e para baixo; as balas giram
        u = (f - 62) / 10
        dxp, dyp = 1500 * ease_in(clamp(u / 0.5, 0, 1)), 900 * ease_in(clamp(u / 0.5, 0, 1))
        dxc, dyc = -1300 * (1 - ease_out(clamp((u - 0.35) / 0.65, 0, 1))), -700 * (1 - ease_out(clamp((u - 0.35) / 0.65, 0, 1)))
        a = clamp((u - 0.35) / 0.2, 0, 1)
        c = prisioneiro(61, dxp, dyp) * (1 - a) + ceu(f, dxc, dyc) * a
        tipo = "frente" if u < 0.3 else ("34" if u < 0.7 else "lado")
        alvos = [(B1, 1), (B3, 3), (B2, 2)]
        for b, (tr, n) in zip(BOLAS[1:], alvos):
            x0 = interp(61, [(q[0], q[1]) for q in b["k"]]) + dxp; y0 = interp(61, [(q[0], q[2]) for q in b["k"]]) + dyp
            x1, y1, _ = pos(tr, 72, 0); k = ease_io(u)
            x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k; w = 132 + (WB[n](72) - 132) * k
            spr = BAL[tipo]; s = w / (spr.shape[1] if tipo != "frente" else spr.shape[0])
            c = paste(c, spr, M_sc(s, spr.shape[1] / 2, spr.shape[0] / 2, x, y))
        return c
    return ceu(f)

def sub(f):  # quantas subamostras de borrão de movimento (180° de obturador)
    if 0 <= f < 27 or 31 <= f < 37 or 61 <= f < 74: return 9
    return 3

def borrao(img, L, ang):
    L = int(L)
    if L < 3: return img
    k = np.zeros((L, L), np.float32); c = (L - 1) / 2
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for t in np.linspace(-c, c, L * 2): k[int(round(c + dy * t)), int(round(c + dx * t))] = 1
    return cv2.filter2D(img, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT)

def frame(i):
    n = sub(i); acc = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        f = i - 0.25 + 0.5 * (k + 0.5) / n  # obturador de 180°
        acc += cena(max(f, 0))
    acc /= n
    # chicotes: rastro contínuo na direção do movimento (tamanho do deslocamento em meio frame)
    if 21 <= i <= 26: acc = borrao(acc, 150 * math.sin(math.pi * (i - 20.5) / 6.5), -4)
    if 62 <= i <= 71: acc = borrao(acc, 120 * math.sin(math.pi * (i - 61.5) / 10.5), 30)
    return acc

# ---------------- legendas (iguais ao Zack: brancas, embaixo, sem caixa) ----------------
TIM = json.load(open("entrega/pelotao/narracao/timing_jarnathan.json"))
FONT = ImageFont.truetype("/home/user/Shorts-3D/_trab/fontes/Nunito-Black.ttf", 70) if False else None
try:
    pl = json.load(open("entrega/pelotao/plano_v3.json")); FONT = ImageFont.truetype(pl["fonte"], 68)
except Exception:
    FONT = ImageFont.load_default()
GRUPOS = [("Quando um pelotão", 0.03), ("de fuzilamento", 1.07), ("atira num prisioneiro", 1.75), ("uma das balas", 3.25), ("não é de verdade", 4.17)]
def legenda(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=4); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) / 2 - bb[0], int(H * 0.78) - th / 2 - bb[1]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 3, y + 5), txt, font=FONT, fill=(0, 0, 0, 170), stroke_width=4, stroke_fill=(0, 0, 0, 170))
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(4)); lay = Image.alpha_composite(lay, sh); d = ImageDraw.Draw(lay)
    d.text((x, y), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(40, 40, 40, 255))
    return np.asarray(lay).astype(np.float32)
CAPS = [(t0, GRUPOS[i + 1][1] if i + 1 < len(GRUPOS) else 99, txt) for i, (txt, t0) in enumerate(GRUPOS)]
cc = {}
def com_legenda(img, t):
    for a, b, txt in CAPS:
        if a <= t < b:
            if txt not in cc: cc[txt] = legenda(txt)
            L = cc[txt]; al = L[..., 3:4] / 255.0; img = img * (1 - al) + L[..., [2, 1, 0]] * al
    return img

if "--quadros" in sys.argv:
    for q in sys.argv[sys.argv.index("--quadros") + 1].split(","):
        i = int(q); cv2.imwrite(f"{OUT}_{i:03d}.jpg", np.clip(com_legenda(frame(i), i / FPS), 0, 255).astype(np.uint8))
    sys.exit(0)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", OUT + ".video.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(np.clip(com_legenda(frame(i), i / FPS), 0, 255).astype(np.uint8).tobytes())
    if i % 25 == 0: print("frame", i, flush=True)
ff.stdin.close(); ff.wait()

# ---------------- som (igual ao Zack: voz + rajada em 1,14 s com cauda + ambiente baixo; sem trilha até 13 s) ----------------
SR = 48000; DUR = N / FPS; NS = int(DUR * SR); mix = np.zeros((2, NS + SR * 6))
def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).T.copy()
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
v = load(f"{pl['voz_dir']}/c01.wav", 1); a = int(0.15 * SR); mix[:, a:a + v.shape[1]] += v[0]
vl = [db(mix[0, i:i + 2400]) for i in range(0, NS - 2400, 2400)]; V = float(np.median([x for x in vl if x > -45]))
x = load(f"{pl['sfx_dir']}/1700.mp3"); m = np.abs(x).max(0); at = int(np.argmax(m > 0.3 * m.max()))
g = 10 ** ((V - 3 - db(x[:, at:at + int(0.25 * SR)])) / 20); a = int(1.14 * SR) - at
n = min(x.shape[1], mix.shape[1] - a); mix[:, a:a + n] += x[:, :n] * g
amb = load(f"{pl['sfx_dir']}/2495.mp3")
while amb.shape[1] < NS: amb = np.concatenate([amb, amb], 1)
amb = amb[:, :NS]; ga = 10 ** ((V - 32 - np.median([db(amb[:, i:i + SR]) for i in range(0, NS - SR, SR // 2)])) / 20)
env = np.ones(NS); fl = int(0.2 * SR); env[:fl] = np.linspace(0, 1, fl); env[-fl:] = np.linspace(1, 0, fl)
mix[:, :NS] += amb * ga * env
mix = mix[:, :NS]; mix.T.astype(np.float32).tofile(OUT + ".f32")
r = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1]); gain = -9.3 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-i", OUT + ".video.mp4",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=false", "-ar", "48000",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-map", "1:v", "-map", "0:a", OUT], check=True)
print("ok", OUT)
