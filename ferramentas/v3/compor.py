# Samurai 15 s, v3: compositor 2.5D frame a frame.
# Cenários e personagens são imagens geradas no ChatGPT, no padrão aprovado (producoes/samurai15/imagens).
# Câmera, trilhas de cabeça, tempo e legendas vêm das medidas do original (_trab/dados).
# Braços, pernas e rostos são desenhados por código em cada frame.
# Uso: python3 ferramentas/v3/compor.py SAIDA_DIR [a] [b] [passo] [escala]
import cv2, numpy as np, json, os, sys, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from camera import cadeia, FR

IM = 'producoes/samurai15/imagens'; RC = '_trab/v3/recortes'
W, H = 1080, 1920
TINTA = (14, 18, 28)          # BGR, marrom quase preto do traço
T = json.load(open('_trab/dados/samurai_trilhas.json'))
ESQ = json.load(open('desmontagens/dados/samurai_esqueleto.json'))['atores']
FONTE = ImageFont.truetype('assets/fontes/Nunito-Black.ttf', 76)
LEG = [(0,4,'He'),(5,13,'rolled'),(14,16,'the'),(17,26,'bomb'),(27,31,'into'),(32,35,'the'),(36,44,'enemy'),(45,58,'camp'),
 (59,64,'but'),(65,71,'made'),(72,80,'sure'),(81,93,"it wouldn't"),(94,110,'go off.'),(111,116,'You'),(117,125,'see,'),
 (126,153,'10,000'),(154,170,'Samurai'),(171,174,'are'),(175,184,'camped'),(185,196,'outside'),(197,211,'his city'),
 (212,215,'and'),(216,232,'they attack'),(233,255,'at sunrise.'),(256,267,'So'),(268,280,'he shows'),(281,285,'his'),
 (286,297,'captain'),(298,309,'the bomb'),(310,322,'he built.'),(323,329,'But the'),(330,344,'captain'),(345,356,'tosses'),
 (357,359,'it'),(360,368,'right'),(369,381,'back.'),(382,397,'A bomb'),(398,401,'that'),(402,410,"doesn't"),(411,416,'even'),
 (417,439,'explode?'),(440,449,'Get out'),(450,468,'of my tent.')]
FALA = [(386,388),(393,400),(402,405),(406,413),(414,418),(420,439),(444,448),(449,451),(452,453),(454,459),(461,469)]

# ---------------------------------------------------------------- utilidades
def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def kf(f, chaves, suave=True):
    """Interpola chaves [(frame, valor)] (valor escalar ou tupla)."""
    if f <= chaves[0][0]: return chaves[0][1]
    for (a, va), (b, vb) in zip(chaves, chaves[1:]):
        if a <= f <= b:
            t = (f - a) / (b - a); t = ease(t) if suave else t
            if isinstance(va, (tuple, list)): return tuple(x + (y - x) * t for x, y in zip(va, vb))
            return va + (vb - va) * t
    return chaves[-1][1]
def degrau(f, chaves):
    v = chaves[0][1]
    for a, x in chaves:
        if f >= a: v = x
    return v
def trilha(nome, f):
    d = T[nome]; ks = sorted(map(int, d)); f = min(max(f, ks[0]), ks[-1])
    if str(f) in d: return d[str(f)]
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f); t = (f - a) / (b - a)
    return [x + (y - x) * t for x, y in zip(d[str(a)], d[str(b)])]
def A3(M): return M if M.shape == (3, 3) else np.vstack([M, [0, 0, 1]])
def ap(M, p): q = M @ [p[0], p[1], 1.0]; return (q[0] / q[2], q[1] / q[2])
def esc_de(M): return float(np.hypot(M[0, 0], M[1, 0]))
def mat(s=1.0, ang=0.0, t=(0, 0), c=(0, 0)):
    a = math.radians(ang); R = s * np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    M = np.eye(3); M[:2, :2] = R; M[:2, 2] = np.array(t) - R @ np.array(c); return M

def carregar(p, rgba=False):
    return cv2.imread(p, cv2.IMREAD_UNCHANGED if rgba else cv2.IMREAD_COLOR)

def warp(img, M, borda=cv2.BORDER_REFLECT101):
    return cv2.warpAffine(img, A3(M)[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=borda)

def sobre(fundo, rgba, M, tinta=(1, 1, 1), alfa=1.0):
    """Compõe um RGBA transformado por M sobre o fundo (float32 BGR)."""
    o = cv2.warpAffine(rgba, A3(M)[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = o[..., 3:4].astype(np.float32) / 255 * alfa
    if a.max() == 0: return
    c = o[..., :3].astype(np.float32) * np.array(tinta, np.float32)
    fundo *= (1 - a); fundo += c * a

# ---------------------------------------------------------------- personagens
def achatar(rgba, y_pesc, fator):
    """Encurta o corpo abaixo do pescoço (a cabeça fica igual): aproxima a proporção do original."""
    if y_pesc >= rgba.shape[0] or fator == 1: return rgba
    top = rgba[:y_pesc]; corpo = rgba[y_pesc:]
    corpo = cv2.resize(corpo, (rgba.shape[1], max(1, int(corpo.shape[0] * fator))), interpolation=cv2.INTER_AREA)
    return np.vstack([top, corpo])

class Rig:
    def __init__(s, img, hc, hd, ombros, quadris, pesc, fator, yaw=0.0, corta_pernas=None, face=True):
        r = carregar(f'{RC}/{img}.png', True)
        if corta_pernas: r = r.copy(); r[corta_pernas:, :, 3] = 0
        f = lambda p: (p[0], p[1] if p[1] <= pesc else pesc + (p[1] - pesc) * fator)
        s.img = achatar(r, pesc, fator); s.hc = hc; s.hd = hd
        s.ombros = [f(p) for p in ombros]; s.quadris = [f(p) for p in quadris]; s.yaw = yaw; s.face = face

class RigV2:
    """Personagem das imagens v2 (cabeça e corpo separados). O corpo é reescalado em torno do pescoço até a
    proporção medida no original: alvo = distância centro da cabeça → quadril e larg = largura do corpo, em cabeças."""
    def __init__(s, img, hc, hd, pesc, alvo, larg, yaw=0.0, face=True, uniforme=False, esc=None):
        r = carregar(f'{RC}/{img}.png', True).astype(np.float32)
        h, w = r.shape[:2]; hc = np.array(hc, float); pesc = np.array(pesc, float)
        u = pesc - hc; u /= np.linalg.norm(u); v = np.array([u[1], -u[0]])
        yy, xx = np.mgrid[0:h, 0:w]; P = np.dstack([xx - pesc[0], yy - pesc[1]])
        al = P @ u; pe = P @ v
        verm = (r[..., 2] > 150) & (r[..., 1] < 0.3 * r[..., 2]) & (r[..., 0] < 0.3 * r[..., 2])   # faixa vermelha fica na cabeça
        al = np.where(verm & (al < 0.15 * hd), -1, al); corpo = (al > 0) & (r[..., 3] > 0)
        cm = corpo & (r[..., 3] > 128); L = al[cm].max(); Wc = np.ptp(pe[cm]); c_pe = (pe[cm].min() + pe[cm].max()) / 2
        sy = (alvo * hd - np.linalg.norm(pesc - hc)) / L; sx = sy if uniforme else larg * hd / Wc
        if esc: sx = sy = esc
        R = np.stack([v, u], 1); A = R @ np.diag([sx, sy]) @ R.T
        M = np.eye(3); M[:2, :2] = A; M[:2, 2] = pesc - A @ pesc
        cab = r.copy(); cab[al > 0] = 0; bod = r.copy(); bod[al <= 0] = 0; bod[verm] = 0
        bod = cv2.warpAffine(bod, M[:2], (w, h), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0))
        a = cab[..., 3:] / 255; o = bod.copy(); o[..., :3] = cab[..., :3] * a + bod[..., :3] * (1 - a)
        o[..., 3:] = 255 * (a + bod[..., 3:] / 255 * (1 - a))
        s.img = o.clip(0, 255).astype(np.uint8); s.hc = tuple(hc); s.hd = hd; s.yaw = yaw; s.face = face
        base = pesc + v * c_pe * sx + u * (sy * L - 0.05 * hd); s.quadris = [tuple(base - v * 0.14 * hd), tuple(base + v * 0.14 * hd)]
        om = pesc + v * c_pe * sx + u * (0.2 * sy * L); meia = sx * Wc / 2 - 0.05 * hd
        s.ombros = [tuple(om - v * meia), tuple(om + v * meia)]; s.escala = (sx, sy)

RIGS = {}
def rigs():
    if 'heroi' in RIGS: return RIGS
    # proporção medida no original (desmontagens/dados/samurai_esqueleto.json): herói 1,32 cabeça do centro ao quadril, capitão 1,45
    RIGS['heroi'] = RigV2('B1n', (577, 624), 348, (577, 826), 1.32, 0.78, yaw=0.10)
    RIGS['perfil'] = RigV2('B6n', (741, 745), 287, (630, 857), 0, 0, yaw=0.32, esc=0.62)
    RIGS['costas'] = RigV2('B2n', (512, 590), 520, (512, 840), 1.18, 0.70, face=False)
    RIGS['capitao'] = RigV2('B3n', (484, 682), 262, (484, 828), 1.45, 0.85, yaw=-0.08)
    RIGS['s_vermelho'] = Rig('soldn0', (219, 223), 232, [(100, 390), (335, 390)], [(170, 600), (265, 600)], 10000, 1)
    RIGS['s_verde'] = Rig('soldn1', (176, 258), 233, [(60, 430), (290, 430)], [(150, 585), (200, 585)], 10000, 1)
    RIGS['s_creme'] = Rig('soldn2', (167, 214), 231, [(50, 400), (285, 400)], [(150, 525), (200, 525)], 10000, 1)
    RIGS['s_roxo'] = Rig('soldn3', (178, 217), 234, [(55, 405), (300, 405)], [(165, 540), (215, 540)], 10000, 1)
    for n, j in [('s_verde', (184, 590)), ('s_creme', (180, 530)), ('s_roxo', (200, 545)), ('s_vermelho', (219, 690))]: RIGS[n].joelho = j
    return RIGS

def bomba_img():
    if 'bomba' not in RIGS:
        RIGS['bomba'] = carregar(f'{RC}/bomba0.png', True)   # esfera: centro (228, 387), diâmetro 417
    return RIGS['bomba']

def desenha_bomba(fr, c, d, ang=0.0, tinta=(1, 1, 1)):
    b = bomba_img(); M = mat(d / 417.0, ang, c, (228, 387)); sobre(fr, b, M, tinta)

def curva(p0, p1, p2, n=16):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2))

def membro(img, a, b, comp, larg, lado, cor=TINTA, mao=0.0, pe=None):
    """Braço ou perna: de a até b, com dobra (cotovelo/joelho) para o lado indicado, em traço contínuo."""
    a = np.array(a, float); b = np.array(b, float); v = b - a; dist = np.linalg.norm(v) + 1e-6
    meio = (a + b) / 2; n = np.array([-v[1], v[0]]) / dist
    dobra = math.sqrt(max(comp ** 2 - dist ** 2, 0)) / 2 * lado
    p = curva(a, meio + n * dobra * 2, b)
    S = 4; pts = (p * S).astype(np.int32)
    cv2.polylines(img, [pts], False, cor, max(1, int(larg)), cv2.LINE_AA, shift=2)
    if mao > 0: cv2.circle(img, (int(b[0] * S), int(b[1] * S)), int(mao * S), cor, -1, cv2.LINE_AA, shift=2)
    if pe is not None:
        q = b + np.array(pe); cv2.line(img, (int(b[0] * S), int(b[1] * S)), (int(q[0] * S), int(q[1] * S)), cor, max(1, int(larg * 1.15)), cv2.LINE_AA, shift=2)

def rosto(img, c, d, ang, e, f):
    """Rosto desenhado por código sobre a cabeça branca. e = dicionário de expressão."""
    if e is None: return
    cx, cy = c; R = mat(1, ang)
    def P(x, y):  # coordenadas em diâmetros de cabeça, no sistema da cabeça
        q = R[:2, :2] @ np.array([(x + e.get('yaw', 0)) * d, y * d]); return (cx + q[0], cy + q[1])
    S = 4; I = lambda p: (int(p[0] * S), int(p[1] * S))
    lw = max(2, int(d * 0.026)); olhar = e.get('olhar', (0, 0))
    pisca = e.get('pisca', False)
    for lado in (-1, 1):
        ox = 0.165 * lado; oy = -0.03
        tipo = e.get('olhos', 'normal')
        if pisca or tipo == 'fechado':
            pts = curva(P(ox - 0.075, oy), P(ox, oy + 0.035), P(ox + 0.075, oy))
            cv2.polylines(img, [(pts * S).astype(np.int32)], False, TINTA, lw, cv2.LINE_AA, shift=2)
        elif tipo == 'feliz':
            pts = curva(P(ox - 0.075, oy + 0.02), P(ox, oy - 0.07), P(ox + 0.075, oy + 0.02))
            cv2.polylines(img, [(pts * S).astype(np.int32)], False, TINTA, lw, cv2.LINE_AA, shift=2)
        else:
            r = {'normal': 0.085, 'arregalado': 0.11, 'semi': 0.085, 'pequeno': 0.07}.get(tipo, 0.085)
            pr = {'arregalado': 0.032, 'pequeno': 0.03}.get(tipo, 0.042)
            cv2.circle(img, I(P(ox, oy)), int(r * d * S), (250, 250, 250), -1, cv2.LINE_AA, shift=2)
            cv2.circle(img, I(P(ox, oy)), int(r * d * S), TINTA, lw, cv2.LINE_AA, shift=2)
            px, py = olhar
            cv2.circle(img, I(P(ox + px * r * 0.5, oy + py * r * 0.5)), int(pr * d * S), TINTA, -1, cv2.LINE_AA, shift=2)
            if tipo == 'semi':   # pálpebra caída: corta a metade de cima do olho
                pts = np.array([P(ox - r * 1.15, oy - r * 1.3), P(ox + r * 1.15, oy - r * 1.3), P(ox + r * 1.15, oy - r * 0.05), P(ox - r * 1.15, oy - r * 0.05)])
                cv2.fillPoly(img, [(pts * S).astype(np.int32)], (238, 240, 242), cv2.LINE_AA, shift=2)
                cv2.line(img, I(P(ox - r, oy - r * 0.05)), I(P(ox + r, oy - r * 0.05)), TINTA, lw, cv2.LINE_AA, shift=2)
        sb = e.get('sob')
        if sb is not None:   # graus: positivo = bravo (ponta de dentro para baixo)
            a = math.radians(sb) * lado; L = 0.09; by = oy - 0.15 + e.get('sob_y', 0)
            p1 = P(ox - L * math.cos(a) * lado * -1 * -1, by); p0 = P(ox - L * lado, by - math.sin(a) * L * lado * -1)
            q0 = P(ox - L * lado * -1 * -1, by);
            x0, x1 = ox - L, ox + L
            y_in = by + math.tan(math.radians(sb)) * L * 0.9   # lado de dentro (perto do nariz)
            y_out = by - math.tan(math.radians(sb)) * L * 0.9
            if lado < 0: a0, a1 = P(x0, y_out), P(x1, y_in)
            else: a0, a1 = P(x0, y_in), P(x1, y_out)
            cv2.line(img, I(a0), I(a1), TINTA, int(lw * 1.5), cv2.LINE_AA, shift=2)
    m = e.get('boca', 'linha'); my = 0.2; ab = e.get('abre', 0.0)
    if m == 'linha' and ab < 0.05:
        cv2.line(img, I(P(-0.06, my)), I(P(0.06, my)), TINTA, lw, cv2.LINE_AA, shift=2)
    elif m == 'sorriso':
        pts = curva(P(-0.12, my - 0.03), P(0, my + 0.12), P(0.12, my - 0.03))
        poly = np.vstack([pts, [P(-0.12, my - 0.03)]])
        cv2.fillPoly(img, [(poly * S).astype(np.int32)], (60, 40, 130), cv2.LINE_AA, shift=2)
        cv2.polylines(img, [(poly * S).astype(np.int32)], True, TINTA, lw, cv2.LINE_AA, shift=2)
    elif m == 'tremida':
        xs = np.linspace(-0.09, 0.09, 9); pts = np.array([P(x, my + 0.015 * (1 if i % 2 else -1)) for i, x in enumerate(xs)])
        cv2.polylines(img, [(pts * S).astype(np.int32)], False, TINTA, lw, cv2.LINE_AA, shift=2)
    elif m == 'dentes' or (m == 'linha' and ab >= 0.05) or m == 'aberta':
        a = max(ab, 0.35 if m != 'linha' else ab)
        w = 0.11 if m == 'dentes' else 0.075; h = 0.02 + 0.1 * a
        box = cv2.ellipse2Poly(I(P(0, my)), (int(w * d * S), int(h * d * S)), int(ang), 0, 360, 10)
        cv2.fillPoly(img, [box], (45, 30, 110) if m != 'dentes' else (245, 245, 245), cv2.LINE_AA, shift=2)
        if m == 'dentes':
            cv2.line(img, I(P(-w, my)), I(P(w, my)), TINTA, max(1, lw // 2), cv2.LINE_AA, shift=2)
            for x in np.linspace(-w * 0.6, w * 0.6, 4): cv2.line(img, I(P(x, my - h)), I(P(x, my + h)), TINTA, max(1, lw // 2), cv2.LINE_AA, shift=2)
        cv2.polylines(img, [box], True, TINTA, lw, cv2.LINE_AA, shift=2)
    if e.get('suor'):
        sx, sy = P(-0.33, -0.17); r = int(d * 0.045)
        pts = np.array([(sx, sy - r * 2.2), (sx + r * 0.95, sy - r * 0.1), (sx - r * 0.95, sy - r * 0.1)])
        cv2.circle(img, (int(sx * S), int(sy * S)), r * S, (230, 170, 60), -1, cv2.LINE_AA, shift=2)
        cv2.fillPoly(img, [(pts * S).astype(np.int32)], (230, 170, 60), cv2.LINE_AA, shift=2)
        cv2.circle(img, (int(sx * S), int(sy * S)), r * S, (120, 70, 20), max(1, lw // 2), cv2.LINE_AA, shift=2)

def piscando(f, fase=0):
    """Piscada de 3 frames a cada ~2,6 s."""
    return ((f + fase) % 78) in (0, 1, 2)

def personagem(fr, nome, cab, d, ang=0.0, maos=None, pes=None, expr=None, tinta=(1, 1, 1), bomba=None, f=0, sombra=None,
               lados_braco=(1, -1), lados_perna=(1, 1), braco_atras=(False, False), alfa=1.0, medida=None):
    """Desenha um personagem. cab = centro da cabeça na tela; maos/pes em pixels de tela (absolutos)."""
    r = rigs()[nome]; k = d / r.hd
    if medida is not None:   # pose medida no original: inclinação do corpo, mãos e pés
        ator, fm = medida; q = esq(ator, 'q', fm)
        if q is not None:
            hm = ((r.quadris[0][0] + r.quadris[1][0]) / 2 - r.hc[0], (r.quadris[0][1] + r.quadris[1][1]) / 2 - r.hc[1])
            a = math.degrees(math.atan2(q[1] - cab[1], q[0] - cab[0]) - math.atan2(hm[1], hm[0]))
            ang = max(-55, min(55, a))
        mm = [esq(ator, 'mE', fm), esq(ator, 'mD', fm)]
        if maos is not None: maos = [tuple(mm[i]) if mm[i] is not None else maos[i] for i in range(2)]
    M = mat(k, ang, cab, r.hc)
    if medida is not None and pes is not None:
        q = esq(ator, 'q', fm); pp = [esq(ator, 'pE', fm), esq(ator, 'pD', fm)]
        if q is not None:
            qu0 = [ap(M, p) for p in r.quadris]
            pes = [(qu0[i][0] + pp[i][0] - q[0] + (r.quadris[i][0] - (r.quadris[0][0] + r.quadris[1][0]) / 2) * k * 0, qu0[i][1] + pp[i][1] - q[1]) if pp[i] is not None else pes[i] for i in range(2)]
    om = [ap(M, p) for p in r.ombros]; qu = [ap(M, p) for p in r.quadris]
    larg_b = max(3, d * 0.05); larg_p = max(3, d * 0.058); mao = d * 0.068
    if sombra is not None:
        sx, sy, sw = sombra
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(sx), int(sy)), (int(sw), int(sw * 0.22)), 0, 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), sw * 0.18 + 1)[..., None] * 0.45 * alfa
        fr *= (1 - sh)
    camada = fr
    # membros atrás do corpo
    if pes is not None:
        for i in range(2):
            membro(fr, qu[i], pes[i], d * 1.05, larg_p, lados_perna[i], pe=((d * 0.11) * (1 if i else 1), d * 0.02))
    if maos is not None:
        for i in range(2):
            if braco_atras[i]: membro(fr, om[i], maos[i], d * 0.95, larg_b, lados_braco[i], mao=mao)
    sobre(fr, r.img, M, tinta, alfa)
    if r.face and expr is not None:
        e = dict(expr); e['yaw'] = e.get('yaw', r.yaw)
        if piscando(f, hash(nome) % 50) and e.get('olhos') not in ('feliz', 'fechado'): e['pisca'] = True
        rosto(fr, cab, d, ang * 0.6, e, f)
    if bomba is not None:
        desenha_bomba(fr, bomba[0], bomba[1], bomba[2] if len(bomba) > 2 else 0, tinta)
    if maos is not None:
        for i in range(2):
            if not braco_atras[i]: membro(fr, om[i], maos[i], d * 0.95, larg_b, lados_braco[i], mao=mao)
    return om, qu

# ---------------------------------------------------------------- cenários
_cache = {}
# lua de cada placa (x, y, diâmetro): é apagada da placa e redesenhada uma só vez, no ponto e no tamanho medidos no original
LUA_PD = {'F2a_estrada': (789, 371, 114), 'F2m': (580, 597, 81), 'F2b_fogueira': (730, 516, 65), 'F2c': (476, 457, 57),
          'F3a_exercito': (646, 452, 60), 'F3m': (692, 393, 61), 'F3n': (665, 479, 157), 'F3b_vila': (760, 392, 76)}
def placa(nome):
    if nome not in _cache:
        im = carregar(f'{IM}/{nome}.png')
        if nome in LUA_PD:
            x, y, d = LUA_PD[nome]; m = np.zeros(im.shape[:2], np.uint8)
            cv2.circle(m, (x, y), int(d * 0.85), 255, -1)
            im = cv2.inpaint(im, m, 25, cv2.INPAINT_TELEA)
            # brilho em volta da lua antiga: puxa para o céu do entorno
            mm = np.zeros(im.shape[:2], np.float32); cv2.circle(mm, (x, y), int(d * 1.6), 1.0, -1)
            mm = cv2.GaussianBlur(mm, (0, 0), d * 0.35)[..., None]
            im = (im * (1 - mm) + cv2.GaussianBlur(im, (0, 0), d * 0.6) * mm * 0.9 + im * mm * 0.1)
        _cache[nome] = im.astype(np.float32)
    return _cache[nome]

PAD = (600, 400, 260)   # cima, baixo, lados
def placa_ext(nome):
    """Placa com margem (céu em cima, chão embaixo, laterais): espelho desfocado, para a placa poder ser reduzida
    até a medida do original sem mostrar borda nem nuvem espelhada nítida."""
    k = 'ext_' + nome
    if k not in _cache:
        im = placa(nome); t, b_, l = PAD
        e = cv2.copyMakeBorder(im, t, b_, l, l, cv2.BORDER_REFLECT_101)
        bl = cv2.GaussianBlur(e, (0, 0), 45)
        h, w = im.shape[:2]; m = np.zeros(e.shape[:2], np.float32); m[t:t + h, l:l + w] = 1
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((61, 61), np.uint8)), (0, 0), 25)[..., None]
        _cache[k] = e * m + bl * (1 - m)
    return _cache[k]

def lua_img():
    if 'lua' not in _cache:
        im = carregar(f'{IM}/F3n.png'); x, y, r = 665, 479, 78
        c = im[y - r - 4:y + r + 5, x - r - 4:x + r + 5].astype(np.float32)
        yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]; dist = np.hypot(xx - r - 4, yy - r - 4)
        a = np.clip((r - dist) / 2.5, 0, 1)
        c = cv2.cvtColor(cv2.cvtColor(c.astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)
        c = np.clip((c - c[a > 0.9].mean()) * 0.35 + 238, 0, 255)          # lua quase lisa e clara, como a do original
        _cache['lua'] = (c, a, r)
    return _cache['lua']

def desenha_lua(fr, c, d):
    img, a, r = lua_img(); k = d / (2 * r)
    M = mat(k, 0, c, (r + 4, r + 4))
    o = cv2.warpAffine(img, M[:2], (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(a.astype(np.float32), M[:2], (W, H), flags=cv2.INTER_LINEAR)[..., None]
    g = np.zeros((H, W), np.float32); cv2.circle(g, (int(c[0]), int(c[1])), int(d * 0.62), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), d * 0.3)[..., None] * 38                 # halo
    fr += g * (1 - al); fr *= (1 - al); fr += o * al

def muro():
    """F4 separado em duas camadas: fundo (céu, lua, vila; campo da F3b abaixo da muralha) e muralha (frente)."""
    if 'muro' in _cache: return _cache['muro']
    f4 = carregar(f'{IM}/F4_muralha.png')
    f4 = cv2.copyMakeBorder(f4, 0, 320, 0, 0, cv2.BORDER_REFLECT101); h, w = f4.shape[:2]
    # tira a lua do lugar gerado e recoloca mais baixa (posição medida: centro (660, 630) na tela)
    lua = f4[478 - 130:478 + 130, 665 - 130:665 + 130].copy()
    ceu = f4[230 - 200:230 + 200, 820 - 200:820 + 200].astype(np.float32)
    mc = np.zeros((400, 400), np.float32); cv2.circle(mc, (200, 200), 180, 1.0, -1); mc = cv2.GaussianBlur(mc, (0, 0), 14)[..., None]
    reg = f4[478 - 200:478 + 200, 665 - 200:665 + 200].astype(np.float32)
    f4[478 - 200:478 + 200, 665 - 200:665 + 200] = (reg * (1 - mc) + ceu * mc).astype(np.uint8)
    ml = np.zeros(lua.shape[:2], np.float32); cv2.circle(ml, (130, 130), 118, 1.0, -1); ml = cv2.GaussianBlur(ml, (0, 0), 14)[..., None]
    y0, x0 = LUA_PLACA[1] - 130, LUA_PLACA[0] - 130
    reg = f4[y0:y0 + 260, x0:x0 + 260].astype(np.float32)
    f4[y0:y0 + 260, x0:x0 + 260] = (reg * (1 - ml) + np.maximum(reg, lua.astype(np.float32)) * ml).astype(np.uint8)
    poly = np.array([(0, 664), (121, 664), (121, 842), (958, 842), (958, 671), (1024, 671), (1024, h), (0, h)], np.int32)
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [poly], 255)
    m = cv2.GaussianBlur(m, (5, 5), 0)
    frente = np.dstack([f4, m])
    campo = carregar(f'{IM}/F3b_vila.png')[930:1536]
    campo = cv2.resize(campo, (w, h - 800))
    fundo = f4.copy(); fundo[800:] = campo
    sh = np.clip((np.arange(h) - 790) / 60.0, 0, 1)[:, None, None]
    fundo = (f4 * (1 - sh) + fundo * sh).astype(np.uint8)
    fundo = cv2.convertScaleAbs(fundo, alpha=0.8)
    _cache['muro'] = (fundo.astype(np.float32), frente)
    return _cache['muro']

SOBE_MURO = 250                       # px de tela: muralha e vila sobem para a altura do original
BASE_F4 = mat(1.3, 0, (-204, 9 - SOBE_MURO))
LUA_PLACA = (665, int((630 - (9 - SOBE_MURO)) / 1.3))   # onde a lua fica na placa para cair em (660, 630) na tela

def grade(fr, tom=(1, 1, 1), expo=1.0, vinheta=0.35, grao=3.0, f=0):
    fr *= np.array(tom, np.float32) * expo
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if 'vin' not in _cache:
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        _cache['vin'] = np.clip(r, 0, 1.2)[..., None]
    fr *= (1 - vinheta * _cache['vin'] ** 2)
    rng = np.random.default_rng(f); fr += rng.normal(0, grao, (H, W, 1)).astype(np.float32)

def borrao(fr, vx, vy):
    L = int(math.hypot(vx, vy))
    if L < 3: return fr
    k = np.zeros((L * 2 + 1, L * 2 + 1), np.float32)
    cv2.line(k, (L - int(vx / 2), L - int(vy / 2)), (L + int(vx / 2), L + int(vy / 2)), 1.0, 1)
    k /= k.sum(); return cv2.filter2D(fr, -1, k)

def legenda(img, f):
    l = next((x for x in LEG if x[0] <= f <= x[1]), None)
    if l is None: return img
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    txt = l[2]; w = d.textlength(txt, font=FONTE); x = W / 2 - w / 2; y = 1376 - 76 * 0.78
    sombra = Image.new('L', pil.size, 0); ds = ImageDraw.Draw(sombra)
    ds.text((x + 3, y + 6), txt, font=FONTE, fill=150, stroke_width=8, stroke_fill=150)
    from PIL import ImageFilter
    sombra = sombra.filter(ImageFilter.GaussianBlur(6))
    pil.paste((0, 0, 0), (0, 0), sombra)
    d.text((x, y), txt, font=FONTE, fill=(255, 255, 255), stroke_width=7, stroke_fill=(10, 10, 10))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- planos
NOITE = (0.97, 0.93, 0.9)       # tinta BGR para personagens sob a lua
FOGO = (0.86, 0.93, 1.0)
TENDA = (0.82, 0.93, 1.05)

def ponta(f, nome, ref):
    """Cabeça: posição medida no original (trilha) com diâmetro medido."""
    x, y, d = trilha(nome, f); return (x, y), d

def esq(ator, pt, f):
    """Ponto do esqueleto medido no original (pixels de tela) ou None."""
    return ESQ.get(ator, {}).get(pt, {}).get(str(f))

def rel(c, d, v): return (c[0] + v[0] * d, c[1] + v[1] * d)

def plano1(f):
    # 0–24: morro com lanterna. Câmera: cadeia medida a partir do frame 0.
    base = mat(2.1, 0, (-430, -110))
    C = cadeia(0, f) @ base
    fr = warp(placa('F1_morro'), C)
    fr = cv2.convertScaleAbs(fr, alpha=0.95).astype(np.float32)
    cab, d = ponta(f, 'heroi_p1', 0)
    ang = kf(f, [(0, 8), (8, 4), (11, 12), (14, 26), (17, 40), (24, 44)])
    expr = {'olhos': 'semi', 'sob': 14, 'boca': 'linha', 'olhar': (0.6, 0.3)}
    m0 = kf(f, [(0, (-1.05, 0.95)), (4, (-1.2, 0.62)), (8, (-1.3, 0.32)), (11, (-1.25, 0.7)), (14, (-1.0, 1.25)), (17, (-0.45, 1.45)), (24, (-0.35, 1.4))])
    m1 = kf(f, [(0, (0.85, 0.8)), (8, (1.0, 0.7)), (14, (0.75, 0.95)), (17, (0.55, 0.85)), (24, (0.6, 0.9))])
    r = rigs()['heroi']; k = d / r.hd; M = mat(k, ang, cab, r.hc); qu = [ap(M, p) for p in r.quadris]
    p0 = kf(f, [(0, (-0.55, 0.95)), (8, (-0.35, 0.95)), (14, (-0.55, 0.8)), (17, (-0.95, 0.55)), (24, (-0.95, 0.55))])
    p1 = kf(f, [(0, (0.4, 0.95)), (8, (0.3, 0.95)), (14, (0.55, 0.85)), (17, (0.45, 0.85)), (24, (0.4, 0.85))])
    pes = [rel(qu[0], d, p0), rel(qu[1], d, p1)]
    maos = [rel(cab, d, m0), rel(cab, d, m1)]
    chao = max(pes[0][1], pes[1][1])
    bomba = None; db = d * 0.42
    if f <= 14: bomba = (maos[0][0], maos[0][1] + db * 0.25, 0, db)
    # inclinação medida (cabeça → quadril): acima de 25° usa a vista de perfil inclinada (B6n)
    q = esq('heroi_p1', 'q', f); incl = math.degrees(math.atan2(cab[0] - q[0], q[1] - cab[1])) if q else 0
    nome = 'perfil' if incl > 25 else 'heroi'
    if nome == 'perfil': expr = dict(expr, olhar=(0.8, 0.4))
    personagem(fr, nome, cab, d, ang, maos, pes, expr, NOITE, f=f, sombra=((pes[0][0] + pes[1][0]) / 2, chao + 5, d * 0.9),
               lados_braco=(-1, 1), lados_perna=(1, 1), braco_atras=(False, True),
               bomba=None, medida=('heroi_p1', f))
    # bomba: posição medida no original (na mão até soltar no frame 14, depois rolando no chão)
    b = esq('heroi_p1', 'b', f) if f <= 21 else (1028 + (f - 21) * 125, 1470)
    db = d * (0.47 if f <= 14 else 0.5)
    giro = 0 if f <= 14 else -(b[0] - 312) / (db * 0.5) * 57.3
    desenha_bomba(fr, tuple(b), db, giro, NOITE)
    grade(fr, (1.0, 0.95, 0.92), 1.0, 0.4, 3, f)
    return fr

# ---- planos 2 e 3 (v3.2): placas intermediárias, lua travada na lua medida no original
LUA_O = {int(k): v for k, v in json.load(open('desmontagens/dados/samurai_lua.json')).items() if v}
for _k in sorted(LUA_O):   # descarta detecções erradas (saltos de mais de 60 px em relação aos vizinhos)
    _viz = [LUA_O[j] for j in range(_k - 4, _k + 5) if j != _k and LUA_O.get(j)]
    if _viz and np.hypot(LUA_O[_k][0] - np.median([v[0] for v in _viz]), LUA_O[_k][1] - np.median([v[1] for v in _viz])) > 60: LUA_O[_k] = None
LUA_O = {k: v for k, v in LUA_O.items() if v}
def lua_o(f):
    """Lua do original no frame f: (x, y, diâmetro) em pixels de tela."""
    ks = sorted(LUA_O); f = min(max(f, ks[0]), ks[-1])
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f); t = 0 if a == b else (f - a) / (b - a)
    return [x + (y - x) * t for x, y in zip(LUA_O[a], LUA_O[b])]
LUA_P = {'F2a_estrada': (789, 371), 'F2m': (580, 597), 'F2b_fogueira': (730, 516), 'F2c': (476, 457),
         'F3a_exercito': (646, 452), 'F3m': (692, 393), 'F3n': (665, 479), 'F3b_vila': (760, 392)}   # lua medida em cada placa
# coordenadas da placa F2b → coordenadas de cada placa onde aparece o banco (soldados e bomba ficam presos ao chão)
DE_F2B = {'F2b_fogueira': np.eye(3), 'F2m': mat(0.57, 0, (135, 865), (150, 830)), 'F2c': mat(0.92, -20.7, (100, 1120), (150, 830))}

def travada(nome, alvo, s):
    """Placa com a lua no ponto 'alvo' da tela e escala s (aumentada se preciso para cobrir a tela)."""
    px, py = LUA_P[nome]; tx, ty = alvo
    s = max(s, tx / px, (W - tx) / (1024 - px), ty / py, (H - ty) / (1536 - py))
    return mat(s, 0, (tx, ty), (px, py))

# acampamento medido no original, frame a frame (marcas à mão): centro do banco e centro da fogueira, em pixels de tela
MARCAS_ACAMP = {45: ((622, 825), (738, 822)), 55: ((510, 885), (675, 915)), 65: ((458, 1043), (622, 1077)), 75: ((450, 1145), (675, 1212)),
                85: ((442, 1137), (705, 1205)), 95: ((435, 1077), (735, 1182)), 105: ((430, 1044), (765, 1149)), 112: ((423, 1044), (765, 1149)),
                119: ((450, 1059), (780, 1134)), 128: ((420, 1120), (780, 1240)), 136: ((540, 1500), (700, 1620))}
# os mesmos dois pontos em cada placa
ACAMP_P = {'F2b_fogueira': ((461, 832), (800, 950)), 'F2m': ((312, 866), (720, 870)), 'F2c': ((368, 1021), (700, 1060))}
def acamp_o(f):
    ks = sorted(MARCAS_ACAMP); f = min(max(f, ks[0]), ks[-1])
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f); t = 0 if a == b else ease((f - a) / (b - a))
    return [np.array(MARCAS_ACAMP[a][i], float) * (1 - t) + np.array(MARCAS_ACAMP[b][i], float) * t for i in range(2)]
def ancorada(nome, f, smin=0.9):
    """Placa posicionada para o banco e a fogueira caírem onde estão no original (escala mínima smin para não sobrar borda)."""
    bo, fo = acamp_o(f); bp, fp = (np.array(p, float) for p in ACAMP_P[nome])
    s = max(smin, np.linalg.norm(fo - bo) / np.linalg.norm(fp - bp))
    return mat(s, 0, tuple((bo + fo) / 2), tuple((bp + fp) / 2))

def Ca(f): return cadeia(25, min(f, 119)) @ mat(1.35, 0, (-266, 0))
def Cb(f):
    C = ancorada('F2b_fogueira', min(f, 119))
    if f > 119:   # sobe a grua: o cenário desce e se afasta
        u = ease((f - 119) / 20); C = mat(1 - 0.12 * u, 0, (540, 960 + 520 * u ** 1.6), (540, 960)) @ C
    return C
def Cm(f):
    # F2m: a lua segue a lua da F2a na primeira fusão e a da F2b na segunda (sem lua dupla); escala pela câmera medida
    la = ap(Ca(f), LUA_P['F2a_estrada']); lb = ap(Cb(f), LUA_P['F2b_fogueira']); u = ease((f - 56) / 16)
    return travada('F2m', (la[0] + (lb[0] - la[0]) * u, la[1] + (lb[1] - la[1]) * u), 1.25 * esc_de(cadeia(60, min(f, 119))))

# voo (plano 3): placa, frame de entrada, frame de saída, frame âncora, escala na âncora, zoom por frame
VOO = [('F2b_fogueira', 119, 129, 119, 0, 0), ('F2c', 121, 139, 128, 1.25, -0.010), ('F3a_exercito', 131, 154, 144, 1.6, 0.012),
       ('F3m', 146, 168, 152, 1.25, 0.012), ('F3n', 160, 184, 170, 1.25, 0.015), ('F3b_vila', 176, 999, 176, 1.7, 0.008)]
def alvo_voo(f):
    p = lua_o(f)
    fim = lua_o(198); v = ease((f - 176) / 22)        # termina com a lua em (660, 630), onde está a lua da muralha
    return (p[0] + (660 - fim[0]) * v, p[1] + (630 - fim[1]) * v)
def C_voo(nome, f):
    if nome == 'F2b_fogueira': return Cb(f)
    if nome == 'F2c': return ancorada('F2c', f, 0.7)
    _, _, _, anc, s0, z = next(v for v in VOO if v[0] == nome)
    s = s0 * lua_o(f)[2] / lua_o(anc)[2] * (1 + z * (f - anc))
    return travada(nome, alvo_voo(f), s)
def pesos_voo(f):
    w = {}
    for i, (nome, a, b, *_) in enumerate(VOO):
        ent = 1.0 if i == 0 else ease((f - a) / 8); sai = 1 - ease((f - (b - 8)) / 8)
        if ent * sai > 0: w[nome] = ent * sai
    t = sum(w.values()); return {k: v / t for k, v in w.items()}

CF = {'F2a_estrada': Ca, 'F2m': Cm, 'F2b_fogueira': Cb}
def C_de(nome, f): return CF[nome](f) if nome in CF and f <= 119 else C_voo(nome, f)

def acampamento(fr, f, pesos):
    """Soldados e bomba presos ao chão das placas visíveis (média ponderada das placas que mostram o banco)."""
    pb = {k: v for k, v in pesos.items() if k in DE_F2B}
    tot = sum(pb.values())
    MB = sum(v / tot * (C_de(k, f) @ DE_F2B[k]) for k, v in pb.items()) if tot > 0 else None
    eb = esc_de(MB) if MB is not None else 1.0
    if f >= 56 and MB is not None:
        al = ease((f - 56) / 8) * tot ** 1.5
        # medido no original (frame 95): cabeça = 0,33 / 0,31 / 0,42 da distância banco–fogueira; x relativo ao banco −0,27 / +0,28 / −0,95
        assentos = [('s_verde', 369, 0.51), ('s_creme', 556, 0.48)]
        susto = f >= 97
        for i, (nome, px, s_esc) in enumerate(assentos):
            r = rigs()[nome]; sc = s_esc * eb
            Mp = mat(sc, 0, ap(MB, (px, 832)), ((r.quadris[0][0] + r.quadris[1][0]) / 2, r.quadris[0][1]))
            cab = ap(Mp, r.hc); d = r.hd * sc
            ex = {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.5 if i < 2 else -0.4, 0.2)}
            if susto and i == 0: ex = {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.6, 'sob': -12}
            if susto and i > 0: ex = {'olhos': 'arregalado', 'boca': 'linha', 'olhar': (-0.5, 0.4)}
            joelho = ap(Mp, r.joelho)
            maos = [(joelho[0] - d * 0.25, joelho[1]), (joelho[0] + d * 0.05, joelho[1] + d * 0.05)]
            personagem(fr, nome, cab, d, 0, maos, None, ex, FOGO, f=f + i * 17, lados_braco=(1, -1), braco_atras=(True, False), alfa=al)
        r = rigs()['s_vermelho']; sc = 0.65 * eb
        Mp = mat(sc, 0, ap(MB, (139, 942)), (219, 690)); cab = ap(Mp, r.hc); d = r.hd * sc
        ex = {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.6, 0)}
        if f >= 97: ex = {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.5, 'sob': -15, 'olhar': (0, 0.6)}
        om = [ap(Mp, p) for p in r.ombros]
        sobe = ease((f - 97) / 5) if f >= 97 else 0
        maos = [(om[0][0] - d * (0.2 + 0.25 * sobe), om[0][1] + d * (0.6 - 0.9 * sobe)), (om[1][0] + d * (0.2 + 0.25 * sobe), om[1][1] + d * (0.6 - 0.9 * sobe))]
        personagem(fr, 's_vermelho', cab, d, 0, maos, None, ex, FOGO, f=f + 31, lados_braco=(1, -1), alfa=al)
    # bomba rolando pela estrada até a fogueira (para no frame 104, entre o banco e o fogo)
    if f <= 140:
        inv119 = np.linalg.inv(mat(1.4, 0, (-318, -117)))
        S = kf(min(f, 70), [(25, (330, 1130, 520)), (30, (420, 1140, 450)), (35, (500, 1140, 370)), (45, (545, 1135, 290)), (60, (560, 1110, 175)), (70, (565, 1100, 125))], suave=False)
        q = kf(min(max(f, 60), 104), [(60, (560, 1330)), (80, (572, 1215)), (104, (578, 1150))])
        P = ap(MB @ inv119, q) if MB is not None else (0, 0); dP = 62 / 1.4 * eb
        w = ease((f - 62) / 10) if MB is not None else 0.0
        pos = (S[0] + (P[0] - S[0]) * w, S[1] + (P[1] - S[1]) * w); dd = S[2] + (dP - S[2]) * w
        giro = -(min(f, 104) - 25) * 14
        desenha_bomba(fr, pos, dd, giro, (0.9, 0.9, 1.0) if f < 70 else FOGO)

def mistura(f, pesos):
    fr = None
    for k, v in pesos.items():
        p = warp(placa_ext(k), C_de(k, f) @ mat(1, 0, (-PAD[2], -PAD[0]))) * v
        fr = p if fr is None else fr + p
    return fr

def pesos2(f):
    # a F2m saiu com o acampamento mais perto que a F2b: não serve para o meio do caminho (ver PROMPTS v3)
    wb = ease((f - 56) / 14)
    return {k: v for k, v in [('F2a_estrada', 1 - wb), ('F2b_fogueira', wb)] if v > 0}

def plano2(f):
    # 25–119: avanço contínuo pela estrada: F2a → F2b (fogueira), F2b presa ao banco e à fogueira medidos no original
    p = pesos2(f); fr = mistura(f, p) * 0.95
    o = lua_o(f); desenha_lua(fr, o[:2], o[2])
    acampamento(fr, f, p)
    return fr

def plano3(f):
    # 120–198: grua sobe da fogueira (F2b → F2c), voo sobre o exército (F3a → F3m), sobre o campo (F3n) e a vila (F3b)
    p = pesos_voo(f); fr = mistura(f, p) * 0.95
    desenha_lua(fr, alvo_voo(f), lua_o(f)[2])
    acampamento(fr, f, p)
    if 141 <= f <= 153:   # morro escuro passando rente à lente (frames 142–152 no original)
        t = (f - 141) / 12; cx = 1500 - 1900 * t; m = np.zeros((H, W), np.float32)
        cv2.ellipse(m, (int(cx), 2350), (900, 820), 0, 0, 360, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 30)[..., None]
        fr = fr * (1 - m) + np.array([22, 30, 28], np.float32) * m
    vy = kf(f, [(119, 0), (128, 5), (136, 12), (146, 16), (168, 12), (198, 0)])
    return borrao(fr, 0, vy)

def plano4(f):
    # 186–265: a muralha e o herói sobem na frente do céu com a lua (paralaxe); 238–262 a bomba eclipsa a lua.
    fundo, frente = muro()
    base = BASE_F4
    fr = warp(fundo, base)
    if f < 200:   # transição do voo para o fundo da muralha
        v = ease((f - 186) / 14); fr = plano3(min(f, 198)) * (1 - v) + fr * v
    # quanto a muralha está abaixo da posição final (curva medida pela trilha da cabeça do herói)
    if f >= 199: off = trilha('heroi_muralha', f)[1] - 576
    else: off = kf(f, [(186, 1700), (192, 1184), (195, 804), (197, 544), (199, 422)], suave=False)
    Mf = mat(1, 0, (0, off)) @ base
    sobre(fr, frente, Mf, (0.92, 0.92, 0.92))
    # herói
    if f >= 189:
        if f >= 199: x, y, d = trilha('heroi_muralha', f)
        else: x, y, d = 436 - (199 - f) * 18, 576 + off, 314 + (199 - f) * 8
        cab = (x, y); ang = kf(f, [(189, -12), (205, -8), (218, -3), (240, -2), (247, -6), (265, -5)])
        eleva = ease((f - 238) / 9)
        lua = ap(base, LUA_PLACA)
        r = rigs()['heroi']; M = mat(d / r.hd, ang, cab, r.hc); qu = [ap(M, p) for p in r.quadris]
        pes = [rel(qu[0], d, (-0.12, 1.0)), rel(qu[1], d, (0.15, 1.0))]
        mao_b = kf(f, [(189, (0.55, 1.35)), (218, (0.55, 1.4)), (238, (0.55, 1.4))])
        mb = rel(cab, d, mao_b)
        if f >= 238: mb = (mb[0] + (lua[0] - 8 - mb[0]) * eleva, mb[1] + (lua[1] + 4 - mb[1]) * eleva)
        maos = [rel(cab, d, (-0.55, 1.3)), mb]
        expr = {'olhos': 'semi', 'sob': 10, 'boca': 'linha', 'olhar': (0.6 if f < 236 else 0.9, -0.1 if f < 236 else -0.3)}
        personagem(fr, 'heroi', cab, d, ang, maos, pes, expr, NOITE, f=f, sombra=((pes[0][0] + pes[1][0]) / 2, pes[0][1] + 5, d * 0.8),
                   lados_braco=(1, -1), braco_atras=(True, False), medida=('heroi_muralha', f) if f >= 199 else None)
        db = d * 0.45
        b = esq('heroi_muralha', 'b', f) if f >= 199 else None
        desenha_bomba(fr, tuple(b) if b else (mb[0], mb[1] + db * 0.2 * (1 - eleva)), db, 0, NOITE)
    return fr

def tenda(f):
    # 266–372: tenda. Câmera: cadeia medida a partir do frame 266; enquadramento final (372) igual ao esboço F5.
    base = mat(1.32, 0, (-140, -60))
    C = cadeia(372, f) @ base
    fr = warp(placa('F5_tenda'), C)
    Cs = esc_de(C)
    # herói
    (hx, hy), hd = ponta(f, 'heroi_tenda', 266)
    # capitão
    cap = None
    if f >= 276: (cx, cy), cd = ponta(f, 'capitao_tenda', 276); cap = ((cx, cy), cd)
    else: (cx, cy), cd = ((1100 + (276 - f) * 40, 640), 290); cap = ((cx, cy), cd)
    # bomba: com o herói até 310, com o capitão até 357, no ar até 370, de volta ao herói
    rh = rigs()['heroi']; rc = rigs()['capitao']
    Mh = mat(hd / rh.hd, 0, (hx, hy), rh.hc); quh = [ap(Mh, p) for p in rh.quadris]
    Mc = mat(cd / rc.hd, 0, (cx, cy), rc.hc); quc = [ap(Mc, p) for p in rc.quadris]
    # mãos do herói (em diâmetros da cabeça, relativas à cabeça)
    hm0 = kf(f, [(266, (-0.35, 1.25)), (274, (0.15, 0.7)), (290, (0.25, 1.1)), (300, (0.45, 1.05)), (312, (0.55, 1.1)), (318, (0.2, 1.35)), (360, (0.2, 1.35)), (366, (0.45, 1.0)), (372, (0.35, 1.1))])
    hm1 = kf(f, [(266, (0.6, 0.45)), (274, (0.55, 0.15)), (290, (0.6, 1.0)), (300, (0.75, 1.0)), (312, (0.9, 1.0)), (318, (0.55, 1.35)), (360, (0.55, 1.35)), (366, (0.85, 0.95)), (372, (0.7, 1.05))])
    mh = [rel((hx, hy), hd, hm0), rel((hx, hy), hd, hm1)]
    cm0 = kf(f, [(276, (-0.6, 1.4)), (300, (-0.6, 1.4)), (310, (-0.85, 1.25)), (318, (-0.55, 1.05)), (345, (-0.5, 1.1)), (352, (-0.2, 1.35)), (357, (-0.95, 0.95)), (362, (-0.85, 1.2)), (372, (-0.55, 1.35))])
    cm1 = kf(f, [(276, (0.55, 1.4)), (300, (0.55, 1.4)), (310, (-0.45, 1.3)), (318, (-0.15, 1.1)), (345, (-0.1, 1.15)), (352, (0.15, 1.35)), (357, (-0.5, 1.0)), (362, (0.55, 1.35))])
    mc = [rel((cx, cy), cd, cm0), rel((cx, cy), cd, cm1)]
    bd = hd * 0.42
    if f < 310: bpos = ((mh[0][0] + mh[1][0]) / 2, (mh[0][1] + mh[1][1]) / 2 - bd * 0.15)
    elif f < 357: bpos = ((mc[0][0] + mc[1][0]) / 2, (mc[0][1] + mc[1][1]) / 2 - bd * 0.15)
    elif f < 371:
        t = (f - 357) / 14; a0 = ((mc[0][0] + mc[1][0]) / 2, (mc[0][1] + mc[1][1]) / 2)
        a1 = ((mh[0][0] + mh[1][0]) / 2, (mh[0][1] + mh[1][1]) / 2 - bd * 0.15)
        bpos = (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t - 4 * 160 * t * (1 - t))
    else: bpos = ((mh[0][0] + mh[1][0]) / 2, (mh[0][1] + mh[1][1]) / 2 - bd * 0.15)
    # posição da bomba medida no original, onde existe
    bh, bc = esq('heroi_tenda', 'b', f), esq('capitao_tenda', 'b', f)
    if f < 310 and bh: bpos = tuple(bh)
    elif 310 <= f <= 368 and bc: bpos = tuple(bc)
    elif 368 < f < 372:
        a0, a1 = esq('capitao_tenda', 'b', 368), esq('heroi_tenda', 'b', 372); t = (f - 368) / 4
        bpos = (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t)
    elif f >= 372: bpos = tuple(esq('heroi_tenda', 'b', 372))
    # expressões
    eh = degrau(f, [(266, {'olhos': 'feliz', 'boca': 'sorriso'}), (304, {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.8, -0.3), 'sob': -5}),
                    (348, {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.8, -0.2), 'sob': -12}), (360, {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.3, 'sob': -15, 'olhar': (0.5, -0.3)}),
                    (369, {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.7, 'sob': -18, 'olhar': (0.2, 0.5)})])
    ec = degrau(f, [(276, {'olhos': 'semi', 'boca': 'linha', 'sob': 6, 'olhar': (-0.8, 0.2)}), (316, {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.35, 'olhar': (-0.4, 0.7)}),
                    (330, {'olhos': 'arregalado', 'boca': 'tremida', 'sob': -14, 'olhar': (-0.3, 0.7), 'suor': True}),
                    (348, {'olhos': 'semi', 'boca': 'dentes', 'abre': 0.4, 'sob': 18, 'olhar': (-0.8, 0.1)})])
    cang = kf(f, [(276, 0), (310, -6), (318, -14), (340, -12), (350, -4), (357, -10), (365, -4)])
    hang = kf(f, [(266, 0), (274, 6), (300, 3), (318, 0), (366, -4), (372, 6)])
    hp = [rel(quh[0], hd, (-0.12, 1.0)), rel(quh[1], hd, (0.14, 1.0))]
    cp = [rel(quc[0], cd, (-0.18, 1.1)), rel(quc[1], cd, (0.16, 1.1))]
    cena = []
    personagem(fr, 'heroi', (hx, hy), hd, hang, mh, hp, eh, TENDA, f=f, sombra=((hp[0][0] + hp[1][0]) / 2, hp[0][1] + 4, hd * 0.85),
               lados_braco=(1, -1), braco_atras=(False, False),
               bomba=(bpos, bd, 0) if (f < 310 or f >= 371) else None, medida=('heroi_tenda', f))
    personagem(fr, 'capitao', (cx, cy), cd, cang, mc, cp, ec, TENDA, f=f + 23, sombra=((cp[0][0] + cp[1][0]) / 2, cp[0][1] + 4, cd * 0.9),
               lados_braco=(1, -1), bomba=(bpos, bd, (f - 357) * 25 if f >= 357 else 0) if 310 <= f < 371 else None,
               medida=('capitao_tenda', f) if f >= 276 else None)
    return fr

def final(f):
    # 373–468: a tenda por outro ângulo; herói em primeiro plano, capitão fala e expulsa.
    base = mat(1.6, 0, (-480, -260))   # caldeirão da placa fica fora do quadro (o herói não pode ficar "dentro" dele)
    C = cadeia(373, f) @ base
    fr = warp(placa('F6_tenda_b'), C)
    (cx, cy), cd = ponta(f, 'capitao_final', 373)
    (hx, hy), hd = ponta(f, 'heroi_final', 373)
    rc = rigs()['capitao']
    Mc = mat(cd / rc.hd, 0, (cx, cy), rc.hc); quc = [ap(Mc, p) for p in rc.quadris]
    fala = next((b - a for a, b in FALA if a <= f <= b), 0)
    abre = 0.0
    for a, b in FALA:
        if a <= f <= b: abre = 0.25 + 0.55 * abs(math.sin((f - a) * 1.3))
    ec = degrau(f, [(373, {'olhos': 'arregalado', 'boca': 'dentes', 'abre': 0.3, 'sob': -10, 'suor': True, 'olhar': (-0.6, 0.4)}),
                    (382, {'olhos': 'semi', 'boca': 'linha', 'sob': 10, 'olhar': (-0.7, 0.4)}),
                    (417, {'olhos': 'arregalado', 'boca': 'linha', 'sob': -10, 'olhar': (-0.7, 0.4)}),
                    (440, {'olhos': 'normal', 'boca': 'dentes', 'sob': 26, 'olhar': (-0.7, 0.3)})])
    ec = dict(ec);
    if abre > 0: ec['abre'] = abre; ec['boca'] = 'dentes' if f >= 440 else 'aberta'
    cang = kf(f, [(373, -4), (400, -2), (440, 0), (446, 6), (468, 4)])
    aponta = ease((f - 444) / 5)
    cm0 = kf(f, [(373, (-0.55, 1.35)), (440, (-0.55, 1.35))])
    cm1 = (0.5 + 1.0 * aponta, 1.35 - 0.95 * aponta)
    mc = [rel((cx, cy), cd, cm0), rel((cx, cy), cd, cm1)]
    cp = [rel(quc[0], cd, (-0.18, 1.1)), rel(quc[1], cd, (0.16, 1.1))]
    personagem(fr, 'capitao', (cx, cy), cd, cang, mc, cp, ec, TENDA, f=f + 23, sombra=((cp[0][0] + cp[1][0]) / 2, cp[0][1] + 4, cd * 0.9),
               lados_braco=(1, -1), medida=('capitao_final', f))
    # herói (visto frame a frame no original): de costas 373–404 e 441–457; rosto virado com suor 405–440; de frente indo embora 458–468
    frente = 405 <= f <= 440 or f >= 458
    nome = 'heroi' if frente else 'costas'
    r = rigs()[nome]; d = hd * (1.0 if frente else 1.12)
    ang = kf(f, [(373, -10), (390, -6), (404, -4), (443, -4), (452, 2), (468, 0)])
    M = mat(d / r.hd, ang, (hx, hy), r.hc); qu = [ap(M, p) for p in r.quadris]
    anda = f >= 452; fase = (f - 452) * 0.55
    pa = (-0.1 + (0.25 * math.sin(fase) if anda else 0), 1.0 - (0.12 * max(0, math.sin(fase)) if anda else 0))
    pb = (0.12 - (0.25 * math.sin(fase) if anda else 0), 1.0 - (0.12 * max(0, -math.sin(fase)) if anda else 0))
    pes = [rel(qu[0], hd, pa), rel(qu[1], hd, pb)]
    mh = [rel((hx, hy), hd, (0.2, 1.3)), rel((hx, hy), hd, (0.65, 1.3))]
    eh = {'olhos': 'normal', 'boca': 'tremida', 'sob': -16, 'suor': True, 'olhar': (0.7, -0.6)} if frente else None
    if f >= 458: eh = {'olhos': 'normal', 'boca': 'linha', 'sob': -6, 'olhar': (0.6, 0.1)}
    if 417 <= f <= 440: eh = {'olhos': 'fechado', 'boca': 'tremida', 'sob': -18, 'suor': True}
    bd = hd * 0.4
    personagem(fr, nome, (hx, hy), d, ang, mh, pes, eh, TENDA, f=f, sombra=((pes[0][0] + pes[1][0]) / 2, pes[0][1] + 4, hd * 0.85),
               lados_braco=(1, -1), braco_atras=(True, True) if not frente else (False, False),
               bomba=None, medida=('heroi_final', f))
    b = esq('heroi_final', 'b', f)
    if b and (frente or f >= 444): desenha_bomba(fr, tuple(b), bd, 0, TENDA)
    if not frente:   # de costas a bomba fica escondida na frente do corpo
        pass
    return fr

def frame(f):
    if f <= 24: fr = plano1(f)
    elif f <= 119: fr = plano2(f); grade(fr, (1.0, 0.96, 0.95), 1.0, 0.35, 3, f)
    elif f < 186: fr = plano3(f); grade(fr, (1.0, 0.97, 0.95), 1.0, 0.35, 3, f)
    elif f < 266: fr = plano4(f); grade(fr, (1.0, 0.97, 0.95), 1.0, 0.35, 3, f)
    elif f <= 372:
        fr = tenda(f)
        if f < 273:
            v = ease((f - 265) / 8); w = plano4(f); grade(w, (1.0, 0.97, 0.95), 1.0, 0.35, 3, f)
            grade(fr, (1, 1, 1), 1.0, 0.3, 3, f); fr = w * (1 - v) + fr * v
        else: grade(fr, (1, 1, 1), 1.0, 0.3, 3, f)
    else: fr = final(f); grade(fr, (1, 1, 1), 1.0, 0.3, 3, f)
    img = casar_luz(np.clip(fr, 0, 255).astype(np.uint8), f)
    return legenda(img, f)

def casar_luz(img, f):
    """Brilho, saturação e temperatura médios iguais aos medidos no frame do original (bri, sat, temp)."""
    alvo = FR[f]; hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    g = np.clip(alvo['bri'] / max(hsv[..., 2].mean(), 1), 0.6, 1.9)
    sg = np.clip(alvo['sat'] / max(hsv[..., 1].mean(), 1), 0.65, 1.35)
    hsv[..., 1] *= sg ** 0.8
    v = hsv[..., 2] / 255.0
    hsv[..., 2] = np.clip(255 * (1 - (1 - v) ** g if g > 1 else v * g), 0, 255) if False else np.clip(hsv[..., 2] * g, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    t = out[..., 2].mean() - out[..., 0].mean(); dt = (alvo['temp'] - t) * 0.5
    out[..., 2] += dt / 2; out[..., 0] -= dt / 2
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = sys.argv[1]; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else 468
    passo = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    os.makedirs(out, exist_ok=True)
    for f in range(a, b + 1, passo):
        cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(f, end=' ', flush=True)
