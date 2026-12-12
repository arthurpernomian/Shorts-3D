"""Recriação dos 15 primeiros segundos do Rick Clips "The Spike Effect" (f0–449, 30 fps) com as nossas imagens.
Copia do Rick, frame a frame: os planos e os frames de corte e dissolve; o movimento de câmera (medido pelo fundo;
em P1 e P3, que são movimentos 3D grandes, o zoom vem do tamanho do carro vermelho em cada frame); o movimento do
boneco (cabeça rastreada em relação ao fundo); e a troca de expressão no mesmo frame (anotada frame a frame).
Uso: python rick15.py SAIDA.mp4 [--quadros 0,40,...]
"""
import json, math, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/user/Shorts-3D"; T = R + "/_trab/rick15/"; C = R + "/entrega/cachorro_quente/chatgpt/"
OUT = sys.argv[1]; W, H, FPS, N = 1080, 1920, 30.0, 450
DADOS = R + "/cerebro/desmontagens/dados/rick15/"  # medidas versionadas no git (o _trab some ao trocar de sessão)
MED = json.load(open(DADOS + "medidas.json")); CAM = MED["camera"]; CARRO = {int(k): v for k, v in json.load(open(DADOS + "carro.json")).items()}

def suave(v, s=1.2):
    v = np.asarray(v, float); k = np.exp(-0.5 * (np.arange(-4, 5) / s) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, 4, mode="edge"), k, "valid")

# ---------------- planos (frames do Rick) ----------------
PL = [  # nome, f0, f1, imagem, personagem
    ("P1", 0, 27, "H01", None), ("P2", 28, 65, "H08", "H08"), ("P3", 66, 208, "H06", None),
    ("P4", 204, 281, "H07", "H07"), ("P5", 280, 322, "H03", "H03"), ("P6", 319, 384, "H07", "H07"), ("P7", 379, 449, "H15", "H15")]
DISS = [(204, 208), (280, 281), (319, 322), (379, 384)]  # dissolves medidos no Rick

# câmera medida (fundo), acumulada por plano a partir do f0 do plano
def acumula(f0, f1):
    X, Y, S, A = [0.0], [0.0], [1.0], [0.0]
    for f in range(f0 + 1, f1 + 1):
        c = CAM[f]; X.append(X[-1] + c["dx"]); Y.append(Y[-1] + c["dy"]); S.append(S[-1] * c["escala"]); A.append(A[-1] + c["rot"])
    return [suave(v) for v in (X, Y, S, A)]
CAMP = {n: acumula(a, b) for n, a, b, _, _ in PL}

# P1 e P3: zoom pelo tamanho do carro vermelho (raiz da área), medido frame a frame
z1 = [math.sqrt(CARRO[f][0] / CARRO[0][0]) for f in range(0, 24)] + [2.8, 3.2, 3.5, 3.7]
Z1 = suave(np.minimum(z1, 3.0), 0.8)
z3 = {66: 3.4, 67: 3.35, 68: 3.3, 69: 3.25}
for f in range(70, 76): z3[f] = max(1.0, 3.4 * math.sqrt(CARRO[f][0] / CARRO[67][0]))
Z3 = suave([z3.get(f, 1.0) for f in range(66, 209)], 0.8)

# enquadramento: ponto da imagem (px) que cai no ponto da tela (px) no início do plano, com zoom inicial
QUADRO = {  # img_pt, tela_pt, zoom0, k (fração da amplitude medida)
    "P1": ((500, 420), (560, 900), 1.0, 1.0),
    "P2": ((700, 700), (640, 800), 1.0, 1.0),
    "P3": ((260, 760), (540, 900), 1.0, 1.0),
    "P4": ((300, 640), (672, 1013), 1.0, 0.45),
    "P5": ((560, 640), (420, 860), 1.0, 1.0),
    "P6": ((300, 640), (330, 920), 1.0, 1.0),
    "P7": ((330, 660), (527, 910), 1.0, 0.8),
}

IMG = {k: cv2.imread(C + k + ".png").astype(np.float32) for k in ["H01", "H08", "H06", "H07", "H03", "H15"]}
for k in ["H08", "H07", "H03", "H15"]:
    IMG[k + "_semrosto"] = cv2.imread(T + k + "_semrosto.png").astype(np.float32)
    IMG[k + "_fundo"] = cv2.imread(T + k + "_fundo.png").astype(np.float32)
    m = cv2.imread(T + k + "_boneco.png", 0).astype(np.float32) / 255
    IMG[k + "_m"] = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]

# ---------------- rosto: âncoras e expressões ----------------
ROSTO = {  # olhos (esq, dir), raio do olho, sobrancelha acima, boca, largura da boca, traço, inclinação (graus)
    "H08": dict(oe=(611, 668), od=(800, 618), ro=50, sb=95, boca=(752, 745), lb=80, t=11, inc=-15),
    "H07": dict(oe=(312, 590), od=(384, 612), ro=23, sb=42, boca=(350, 718), lb=52, t=7, inc=17),
    "H03": dict(oe=(408, 733), od=(592, 583), ro=95, sb=150, boca=(610, 905), lb=90, t=13, inc=-39),
    "H15": dict(oe=(382, 620), od=(434, 620), ro=24, sb=40, boca=(397, 748), lb=50, t=7, inc=0),
}
EXP = {  # olho_e, olho_d, tamanho, pupila, sobrancelha (ângulo, subida), boca, gota
    "medo": ("redondo", "redondo", 1.1, 0.22, (-14, 0.35), "ondulada", True),
    "serio": ("estreito", "estreito", 0.9, 0.36, (6, 0.0), "linha", False),
    "bravo": ("estreito", "estreito", 0.9, 0.36, (24, -0.1), "linha_baixa", False),
    "fala": ("redondo", "redondo", 0.95, 0.32, (10, 0.05), "aberta", False),
    "grita": ("redondo", "redondo", 0.95, 0.22, (30, -0.1), "grita", False),
    "aperta": ("aperta", "aperta", 1.0, 0.0, (26, -0.1), "dentes", False),
    "pisca_gota": ("fechado", "fechado", 1.0, 0.0, (8, 0.0), "pequena", True),
    "tedio": ("meio", "meio", 0.95, 0.34, (0, -0.05), "linha", False),
    "surpreso": ("redondo", "redondo", 1.15, 0.2, (-6, 0.45), "o", False),
    "debochado": ("meio", "redondo", 0.95, 0.32, (0, 0.0), "deboche", False),
    "sorriso": ("feliz", "feliz", 1.0, 0.0, (-4, 0.2), "sorriso_dentes", False),
    "contente": ("feliz", "feliz", 1.0, 0.0, (-4, 0.15), "sorriso", False),
    "preocupado": ("redondo", "redondo", 1.0, 0.26, (-10, 0.2), "ondulada", False),
}
# linha do tempo de expressão, anotada frame a frame no Rick (frame inicial -> expressão); "pisca" mantém a boca anterior
LINHA = {
    "P2": [(28, "medo"), (58, "pisca"), (60, "medo")],
    "P4": [(204, "bravo"), (223, "fala"), (228, "pisca"), (229, "grita"), (239, "aperta"), (245, "pisca_gota"),
           (246, "serio"), (256, "tedio"), (266, "bravo")],
    "P5": [(280, "surpreso"), (284, "pisca"), (285, "bravo"), (297, "pisca"), (299, "bravo"), (316, "debochado"), (319, "sorriso")],
    "P6": [(319, "sorriso"), (345, "pisca"), (347, "sorriso"), (352, "contente"), (363, "preocupado")],
    "P7": [(379, "serio"), (401, "pisca"), (404, "fala"), (409, "debochado"), (420, "serio"), (432, "pisca"), (434, "serio")],
}
def expressao(p, f):
    atual, antes = None, None
    for f0, e in LINHA[p]:
        if f >= f0:
            if e != "pisca": antes = e
            atual = e
    if atual == "pisca": return EXP[antes][:0] + ("fechado", "fechado") + EXP[antes][2:]
    return EXP[atual]

TINTA = (22, 18, 20)
def P(x, y): return (int(round(x * 4)), int(round(y * 4)))  # subpixel (shift=2)
def rosto(img, k, exp, d):
    """desenha o rosto em img (float BGR, coordenadas da imagem), deslocado por d=(dx,dy)"""
    a = ROSTO[k]; t = a["t"]; ang = math.radians(a["inc"]); ca, sa = math.cos(ang), math.sin(ang)
    def loc(cx, cy, u, v):  # ponto local (u,v) girado pela inclinação do rosto
        return cx + u * ca - v * sa + d[0], cy + u * sa + v * ca + d[1]
    oe, od, ro = a["oe"], a["od"], a["ro"]
    tipo_e, tipo_d, tam, pup, (sang, ssub), boca, gota = exp
    can = np.clip(img, 0, 255).astype(np.uint8).copy()
    pele = tuple(int(v) for v in cv2.GaussianBlur(np.clip(img, 0, 255).astype(np.uint8), (0, 0), 6)[int(oe[1] + d[1]), int((oe[0] + od[0]) / 2 + d[0])])
    for lado, (cx, cy), tipo in ((-1, oe, tipo_e), (1, od, tipo_d)):
        r = ro * tam
        if tipo in ("redondo", "estreito", "meio"):
            ry = r * (0.7 if tipo == "estreito" else 1.0)
            c = loc(cx, cy, 0, 0)
            cv2.ellipse(can, P(*c), P(r, ry), a["inc"], 0, 360, (250, 250, 250), -1, cv2.LINE_AA, 2)
            cv2.ellipse(can, P(*c), P(r, ry), a["inc"], 0, 360, TINTA, t, cv2.LINE_AA, 2)
            pc = loc(cx, cy, 0, ry * 0.1)
            cv2.circle(can, P(*pc), int(r * pup * 4), TINTA, -1, cv2.LINE_AA, 2)
            if tipo == "meio":  # pálpebra caída: metade de cima com a cor da pele
                pts = [loc(cx, cy, r * math.cos(q), -ry * abs(math.sin(q))) for q in np.linspace(0, math.pi, 20)]
                pts = np.int32([[x * 4, y * 4] for x, y in pts])
                cv2.fillPoly(can, [pts], pele, cv2.LINE_AA, 2)
                cv2.line(can, P(*loc(cx, cy, -r * 1.05, 0)), P(*loc(cx, cy, r * 1.05, 0)), TINTA, t, cv2.LINE_AA, 2)
        elif tipo == "fechado":
            pts = np.int32([[x * 4, y * 4] for x, y in [loc(cx, cy, u, 0.18 * r * (1 - (u / r) ** 2)) for u in np.linspace(-r, r, 14)]])
            cv2.polylines(can, [pts], False, TINTA, t, cv2.LINE_AA, 2)
        elif tipo == "feliz":
            pts = np.int32([[x * 4, y * 4] for x, y in [loc(cx, cy, u, -0.45 * r * (1 - (u / r) ** 2)) for u in np.linspace(-r * 0.9, r * 0.9, 14)]])
            cv2.polylines(can, [pts], False, TINTA, t, cv2.LINE_AA, 2)
        elif tipo == "aperta":
            s = -lado  # ">" no olho esquerdo, "<" no direito
            pts = np.int32([[x * 4, y * 4] for x, y in [loc(cx, cy, -s * r * 0.7, -r * 0.5), loc(cx, cy, s * r * 0.6, 0), loc(cx, cy, -s * r * 0.7, r * 0.5)]])
            cv2.polylines(can, [pts], False, TINTA, t, cv2.LINE_AA, 2)
        # sobrancelha: ângulo positivo = ponta de dentro para baixo (bravo)
        sb = a["sb"] * (1 + ssub)
        q = math.radians(sang) * (-lado)
        u0, u1 = -r * 0.9, r * 0.9
        p0 = loc(cx, cy, u0, -sb + u0 * math.tan(q)); p1 = loc(cx, cy, u1, -sb + u1 * math.tan(q))
        cv2.line(can, P(*p0), P(*p1), TINTA, int(t * 1.5), cv2.LINE_AA, 2)
    bx, by = a["boca"]; lb = a["lb"]
    def poly(pts, fechado=False, cor=TINTA, esp=t):
        pp = np.int32([[x * 4, y * 4] for x, y in pts])
        if fechado: cv2.fillPoly(can, [pp], cor, cv2.LINE_AA, 2)
        else: cv2.polylines(can, [pp], False, cor, esp, cv2.LINE_AA, 2)
    us = np.linspace(-0.5, 0.5, 16)
    if boca == "linha": poly([loc(bx, by, u * lb, 0) for u in us])
    elif boca == "linha_baixa": poly([loc(bx, by, u * lb, 0.12 * lb * (abs(u) * 2) ** 2) for u in us])
    elif boca == "pequena": poly([loc(bx, by, u * lb * 0.5, 0) for u in us])
    elif boca == "ondulada": poly([loc(bx, by, u * lb * 0.8, 0.07 * lb * math.sin(u * 6 * math.pi)) for u in us * 1.0])
    elif boca == "deboche": poly([loc(bx, by, u * lb, -0.18 * lb * max(0, u + 0.1) * 2) for u in us])
    elif boca == "sorriso": poly([loc(bx, by, u * lb, 0.22 * lb * (1 - (2 * u) ** 2)) for u in us])
    elif boca in ("o", "aberta", "grita"):
        rx, ry = {"o": (0.16, 0.2), "aberta": (0.3, 0.22), "grita": (0.38, 0.42)}[boca]
        c = loc(bx, by, 0, ry * lb * 0.5)
        cv2.ellipse(can, P(*c), P(rx * lb, ry * lb), a["inc"], 0, 360, (40, 30, 120), -1, cv2.LINE_AA, 2)
        if boca == "grita":
            cv2.ellipse(can, P(*loc(bx, by, 0, ry * lb * 1.05)), P(rx * lb * 0.6, ry * lb * 0.35), a["inc"], 180, 360, (90, 80, 215), -1, cv2.LINE_AA, 2)
        cv2.ellipse(can, P(*c), P(rx * lb, ry * lb), a["inc"], 0, 360, TINTA, t, cv2.LINE_AA, 2)
    elif boca in ("dentes", "sorriso_dentes"):
        hgt = 0.32 if boca == "dentes" else 0.4
        if boca == "dentes":
            pts = [loc(bx, by, u * lb * 0.9, -hgt * lb * 0.5) for u in us] + [loc(bx, by, u * lb * 0.9, hgt * lb * 0.5) for u in us[::-1]]
        else:
            pts = [loc(bx, by, u * lb, 0) for u in us] + [loc(bx, by, u * lb, hgt * lb * (1 - (2 * u) ** 2) ** 0.5) for u in us[::-1]]
        poly(pts, True, (245, 245, 245)); poly(pts + [pts[0]], False)
        for u in (-0.25, 0, 0.25):  # grade dos dentes
            poly([loc(bx, by, u * lb, -hgt * lb * 0.5 if boca == "dentes" else 0), loc(bx, by, u * lb, hgt * lb * 0.5 if boca == "dentes" else hgt * lb * 0.8)], esp=max(2, t // 2))
        poly([loc(bx, by, -0.45 * lb, (0 if boca == "dentes" else hgt * lb * 0.35)), loc(bx, by, 0.45 * lb, (0 if boca == "dentes" else hgt * lb * 0.35))], esp=max(2, t // 2))
    if gota:
        gx, gy = loc(od[0], od[1], ro * 1.3, -a["sb"] * 1.1)
        r = ro * 0.35
        pts = np.int32([[gx * 4, (gy - r * 1.8) * 4]] + [[(gx + r * math.cos(q)) * 4, (gy + r * math.sin(q)) * 4] for q in np.linspace(-0.25, math.pi + 0.25, 16)])
        cv2.fillPoly(can, [pts], (235, 190, 120), cv2.LINE_AA, 2); cv2.polylines(can, [pts], True, (150, 90, 40), max(2, t // 2), cv2.LINE_AA, 2)
    return can.astype(np.float32)

# movimento do boneco: cabeça do Rick em relação ao fundo, na escala da nossa cabeça
MOV = {}
for p in ["P2", "P4", "P5", "P6", "P7"]:
    L = MED["planos"][p]; f0 = L[0]["f"]; X, Y, S, A = CAMP[[q for q in PL if q[0] == p][0][0]] if False else (None,) * 4
    # câmera acumulada a partir do primeiro frame rastreado
    cx = [l["cx"] for l in L]; cy = [l["cy"] for l in L]; r0 = np.median([l["r"] for l in L])
    camx, camy = [0.0], [0.0]
    for l in L[1:]:
        c = CAM[l["f"]]; camx.append(camx[-1] + c["dx"]); camy.append(camy[-1] + c["dy"])
    rx = suave(np.array(cx) - cx[0] - np.array(camx), 1.5); ry = suave(np.array(cy) - cy[0] - np.array(camy), 1.5)
    nosso_r = {"P2": 260, "P4": 120, "P5": 280, "P6": 120, "P7": 125}[p]
    g = nosso_r / r0; lim = 0.25 * nosso_r
    MOV[p] = {l["f"]: (float(np.clip(rx[i] * g, -lim, lim)), float(np.clip(ry[i] * g, -lim, lim))) for i, l in enumerate(L)}

def camera(p, f):
    n, a, b, k, _ = [q for q in PL if q[0] == p][0]
    ip, tp, z0, kk = QUADRO[p]
    img = IMG[k]; h, w = img.shape[:2]; base = max(W / w, H / h)
    i = int(np.clip(round(f) - a, 0, b - a)); X, Y, S, A = CAMP[p]
    if p == "P1": s = base * float(np.interp(f, np.arange(28), Z1)); tx = ty = ang = 0.0
    elif p == "P3":
        s = base * float(np.interp(f, np.arange(66, 209), Z3)); u = np.clip((f - 76) / 130, 0, 1)
        tx, ty, ang = 0.0, 260 * u * u * (3 - 2 * u), 0.0  # grua subindo: a cena desce (visto frame a frame)
    else:
        s = base * z0 * float(np.interp(f - a, np.arange(len(S)), S)) ** kk
        tx = float(np.interp(f - a, np.arange(len(X)), X)) * kk; ty = float(np.interp(f - a, np.arange(len(Y)), Y)) * kk
        ang = float(np.interp(f - a, np.arange(len(A)), A)) * kk
    M = cv2.getRotationMatrix2D((float(ip[0]), float(ip[1])), -ang, s)
    M[0, 2] += tp[0] - ip[0] + tx; M[1, 2] += tp[1] - ip[1] + ty
    Mi = cv2.invertAffineTransform(M)  # prende: os cantos da tela dentro da imagem
    cs = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], np.float64) @ Mi.T
    sx = max(0, -cs[:, 0].min()) - max(0, cs[:, 0].max() - (w - 1)); sy = max(0, -cs[:, 1].min()) - max(0, cs[:, 1].max() - (h - 1))
    dd = M[:, :2] @ np.array([sx, sy]); M[0, 2] -= dd[0]; M[1, 2] -= dd[1]
    return M

def plano(p, f):
    n, a, b, k, per = [q for q in PL if q[0] == p][0]
    if per:
        fi = int(np.clip(round(f), min(MOV[p]), max(MOV[p]))); d = MOV[p][fi]
        dx, dy = d
        fundo = IMG[k + "_fundo"]; bon = IMG[k + "_semrosto"]; m = IMG[k + "_m"]
        Md = np.float32([[1, 0, dx], [0, 1, dy]])
        bon_d = cv2.warpAffine(bon, Md, (bon.shape[1], bon.shape[0]), borderMode=cv2.BORDER_REPLICATE)
        m_d = cv2.warpAffine(m, Md, (bon.shape[1], bon.shape[0]))[..., None]
        comp = fundo * (1 - m_d) + bon_d * m_d
        comp = rosto(comp, per, expressao(p, f), (dx, dy))
    else:
        comp = IMG[k]
    return cv2.warpAffine(comp, camera(p, f), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def ativos(f):
    fr = int(np.clip(round(f), 0, N - 1))
    return [q[0] for q in PL if q[1] <= fr <= q[2]]

def cena(f):
    at = ativos(f)
    if len(at) == 1: return plano(at[0], f)
    for a, b in DISS:
        if a <= f <= b:
            u = (f - a) / max(b - a, 1)
            return plano(at[0], f) * (1 - u) + plano(at[-1], f) * u
    return plano(at[-1], f)

def frame(i):
    # borrão de movimento (obturador de 180°) só onde o Rick tem movimento rápido: avanço de P1 e recuo de P3
    n = 5 if (14 <= i <= 27 or 66 <= i <= 76) else 1
    if n == 1: return cena(i)
    return sum(cena(i - 0.25 + 0.5 * (k + 0.5) / n) for k in range(n)) / n

# ---------------- legenda no padrão Rick (medido): 1–2 palavras, y = 1356, entra 4 frames antes ----------------
FONT = ImageFont.truetype(R + "/assets/fontes/Nunito-Black.ttf", 76)
VOZ = [("f01", 0.10), ("f02", 5.85), ("f03", 9.35)]
pal = []
for arq, t0 in VOZ:
    st = json.load(open(R + f"/entrega/cachorro_quente/narracao/{arq}.stt.json"))
    pal += [(w["text"], w["start"] + t0) for w in st["words"] if w["type"] == "word"]
GR = []; i = 0
while i < len(pal):
    if len(pal[i][0].strip(".,")) <= 3 and i + 1 < len(pal) and not pal[i][0].endswith((",", ".")):
        GR.append((pal[i][0] + " " + pal[i + 1][0], pal[i][1])); i += 2
    else:
        GR.append((pal[i][0], pal[i][1])); i += 1
CAPS = [(t0 - 4 / FPS, GR[j + 1][1] - 4 / FPS if j + 1 < len(GR) else 99, txt) for j, (txt, t0) in enumerate(GR)]
cc = {}
def legenda(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=7); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) / 2 - bb[0], 1356 - th / 2 - bb[1]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 2, y + 4), txt, font=FONT, fill=(0, 0, 0, 150), stroke_width=7, stroke_fill=(0, 0, 0, 150))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(3))); d = ImageDraw.Draw(lay)
    d.text((x, y), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    return np.asarray(lay).astype(np.float32)
def com_legenda(img, t):
    for a, b, txt in CAPS:
        if a <= t < b:
            if txt not in cc: cc[txt] = legenda(txt)
            L = cc[txt]; al = L[..., 3:4] / 255.0; return img * (1 - al) + L[..., [2, 1, 0]] * al
    return img

if "--quadros" in sys.argv:
    for q in sys.argv[sys.argv.index("--quadros") + 1].split(","):
        i = int(q); cv2.imwrite(f"{OUT}_{i:03d}.jpg", np.clip(com_legenda(frame(i), i / FPS), 0, 255).astype(np.uint8))
    sys.exit(0)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", OUT + ".video.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(np.clip(com_legenda(frame(i), i / FPS), 0, 255).astype(np.uint8).tobytes())
    if i % 50 == 0: print("frame", i, flush=True)
ff.stdin.close(); ff.wait()

# ---------------- som no padrão Rick (medido): voz dominante, trilha ~23 dB abaixo, final -14 LUFS ----------------
SR = 48000; NS = int(N / FPS * SR); mix = np.zeros((2, NS + SR * 8))
def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).T.copy()
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for arq, t0 in VOZ:
    v = load(R + f"/entrega/cachorro_quente/narracao/{arq}.mp3", 1); a = int(t0 * SR); n = min(v.shape[1], mix.shape[1] - a); mix[:, a:a + n] += v[0, :n]
V = db(mix[0, :NS][np.abs(mix[0, :NS]) > 1e-4])
mus = load(R + "/_trab/biblioteca/musica/" + sys.argv[sys.argv.index("--musica") + 1] if "--musica" in sys.argv else R + "/_trab/biblioteca/musica/1081.mp3")
while mus.shape[1] < NS: mus = np.concatenate([mus, mus], 1)
mus = mus[:, :NS] * 10 ** ((V - 23 - db(mus[:, :NS])) / 20)
env = np.ones(NS); fl = int(0.3 * SR); env[-fl:] = np.linspace(1, 0, fl)
mix[:, :NS] += mus * env
mix = mix[:, :NS]; mix.T.astype(np.float32).tofile(OUT + ".f32")
r = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1]); gain = -14.1 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-i", OUT + ".video.mp4",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=false", "-ar", "48000",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-map", "1:v", "-map", "0:a", OUT], check=True)
print("ok", OUT)
