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

RIGS = {}
def rigs():
    if RIGS: return RIGS
    RIGS['heroi'] = Rig('B1_heroi_frente', (576, 518), 344, [(392, 790), (668, 790)], [(478, 1395), (578, 1395)], 700, 0.58, yaw=0.10)
    RIGS['costas'] = Rig('B2_heroi_costas', (508, 486), 400, [(372, 800), (648, 800)], [(470, 1400), (556, 1400)], 712, 0.58, face=False)
    RIGS['capitao'] = Rig('B3_capitao', (481, 505), 276, [(362, 748), (632, 748)], [(445, 1165), (552, 1165)], 655, 0.85, yaw=-0.08, corta_pernas=1185)
    RIGS['s_vermelho'] = Rig('sold0', (204, 205), 200, [(108, 372), (288, 372)], [(170, 680), (232, 680)], 10000, 1)
    RIGS['s_verde'] = Rig('sold1', (163, 250), 205, [(62, 420), (240, 420)], [(150, 660), (200, 660)], 10000, 1)
    RIGS['s_creme'] = Rig('sold2', (157, 240), 200, [(60, 385), (245, 385)], [(150, 630), (200, 630)], 10000, 1)
    RIGS['s_roxo'] = Rig('sold3', (168, 245), 200, [(62, 395), (252, 395)], [(150, 630), (200, 630)], 10000, 1)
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
def placa(nome):
    if nome not in _cache: _cache[nome] = carregar(f'{IM}/{nome}.png').astype(np.float32)
    return _cache[nome]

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
    personagem(fr, 'heroi', cab, d, ang, maos, pes, expr, NOITE, f=f, sombra=((pes[0][0] + pes[1][0]) / 2, chao + 5, d * 0.9),
               lados_braco=(-1, 1), lados_perna=(1, 1), braco_atras=(False, True),
               bomba=None, medida=('heroi_p1', f))
    # bomba: posição medida no original (na mão até soltar no frame 14, depois rolando no chão)
    b = esq('heroi_p1', 'b', f) if f <= 21 else (1028 + (f - 21) * 125, 1470)
    db = d * (0.47 if f <= 14 else 0.5)
    giro = 0 if f <= 14 else -(b[0] - 312) / (db * 0.5) * 57.3
    desenha_bomba(fr, tuple(b), db, giro, NOITE)
    grade(fr, (1.0, 0.95, 0.92), 1.0, 0.4, 3, f)
    return fr

def plano2(f):
    # 25–119 estrada → fogueira; 119–198 subida e voo (montados por mim, com as velocidades medidas).
    a = placa('F2a_estrada'); b = placa('F2b_fogueira')
    Ca = cadeia(25, min(f, 119)) @ mat(1.35, 0, (-266, 0))
    Cb = cadeia(119, min(f, 119)) @ mat(1.4, 0, (-318, -117))
    if f > 119:   # sobe a grua: o cenário desce e se afasta
        u = ease((f - 119) / 20)
        Cb = mat(1 - 0.12 * u, 0, (540, 960 + 520 * u ** 1.6), (540, 960)) @ Cb
    fa = warp(a, Ca) if f < 80 else None
    fb = warp(b, Cb) if f >= 52 else None
    x = ease((f - 58) / 12)
    if fa is None: fr = fb
    elif fb is None: fr = fa
    else: fr = fa * (1 - x) + fb * x
    fr = fr * 0.95
    # soldados presos à placa da fogueira (coordenadas da placa F2b)
    if f >= 62:
        al = ease((f - 62) / 8)
        s_esc = 0.4
        assentos = [('s_verde', 370), ('s_creme', 462), ('s_roxo', 552)]
        susto = f >= 97
        for i, (nome, px) in enumerate(assentos):
            r = rigs()[nome]; hip = (px, 832)
            Mp = Cb @ mat(s_esc, 0, hip, ((r.quadris[0][0] + r.quadris[1][0]) / 2, r.quadris[0][1]))
            cab = ap(Mp, r.hc); d = r.hd * s_esc * esc_de(Cb)
            ex = {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.5 if i < 2 else -0.4, 0.2)}
            if susto and i == 0: ex = {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.6, 'sob': -12}
            if susto and i > 0: ex = {'olhos': 'arregalado', 'boca': 'linha', 'olhar': (-0.5, 0.4)}
            om = [ap(Mp, p) for p in r.ombros]
            joelho = ap(Mp, (240, 640 if i == 0 else 600))
            maos = [(joelho[0] - d * 0.25, joelho[1]), (joelho[0] + d * 0.05, joelho[1] + d * 0.05)]
            personagem(fr, nome, cab, d, 0, maos, None, ex, FOGO, f=f + i * 17, lados_braco=(1, -1), braco_atras=(True, False), alfa=al)
        r = rigs()['s_vermelho']
        Mp = Cb @ mat(0.4, 0, (262, 905), (200, 905)); cab = ap(Mp, r.hc); d = r.hd * 0.4 * esc_de(Cb)
        ex = {'olhos': 'normal', 'boca': 'linha', 'olhar': (0.6, 0)}
        if f >= 97: ex = {'olhos': 'arregalado', 'boca': 'aberta', 'abre': 0.5, 'sob': -15, 'olhar': (0, 0.6)}
        om = [ap(Mp, p) for p in r.ombros]
        sobe = ease((f - 97) / 5) if f >= 97 else 0
        maos = [(om[0][0] - d * (0.2 + 0.25 * sobe), om[0][1] + d * (0.6 - 0.9 * sobe)), (om[1][0] + d * (0.2 + 0.25 * sobe), om[1][1] + d * (0.6 - 0.9 * sobe))]
        personagem(fr, 's_vermelho', cab, d, 0, maos, None, ex, FOGO, f=f + 31, lados_braco=(1, -1), alfa=al)
    # bomba rolando pela estrada até a fogueira (para no frame 104, entre o banco e o fogo)
    if f <= 140:
        base119 = mat(1.4, 0, (-318, -117)); inv119 = np.linalg.inv(base119)
        S = kf(min(f, 70), [(25, (330, 1130, 520)), (30, (420, 1140, 450)), (35, (500, 1140, 370)), (45, (545, 1135, 290)), (60, (560, 1110, 175)), (70, (565, 1100, 125))], suave=False)
        q = kf(min(max(f, 60), 104), [(60, (560, 1330)), (80, (572, 1215)), (104, (578, 1150))])
        P = ap(Cb @ inv119, q); dP = 62 / 1.4 * esc_de(Cb)
        w = ease((f - 62) / 10)
        pos = (S[0] + (P[0] - S[0]) * w, S[1] + (P[1] - S[1]) * w); dd = S[2] + (dP - S[2]) * w
        giro = -(min(f, 104) - 25) * 14
        desenha_bomba(fr, pos, dd, giro, (0.9, 0.9, 1.0) if f < 70 else FOGO)
    return fr

def plano3(f):
    # 120–198: grua sobe da fogueira, voo sobre o exército (F3a) e sobre a vila (F3b). Montagem a partir das velocidades medidas.
    if f < 136:
        fr = plano2(f); vy = kf(f, [(119, 0), (126, 12), (132, 30), (136, 40)])
        if f >= 128:
            u = ease((f - 128) / 8)
            C = mat(1.6 - 0.45 * u, 0, (540, 960 - 900 * (1 - u)), (512, 768))
            fa = warp(placa('F3a_exercito'), C)
            fr = fr * (1 - u) + fa * u
        return borrao(fr, 0, vy)
    if f < 168:
        u = (f - 136) / 32
        fr = warp(placa('F3a_exercito'), C_F3A(f)) * 0.95
        # morro escuro passando rente à lente (frames 142–152 no original)
        if 141 <= f <= 153:
            t = (f - 141) / 12; cx = 1500 - 1900 * t; m = np.zeros((H, W), np.float32)
            cv2.ellipse(m, (int(cx), 2350), (900, 820), 0, 0, 360, 1.0, -1)
            m = cv2.GaussianBlur(m, (0, 0), 30)[..., None]
            fr = fr * (1 - m) + np.array([22, 30, 28], np.float32) * m
        if f >= 158:
            v = ease((f - 158) / 10)
            fr = fr * (1 - v) + warp(placa('F3b_vila'), C_F3B(f)) * v
        return borrao(fr, 0, 30)
    # 168–198: voo sobre a vila, desacelerando; a lua vai para (660, 630), onde está a lua da muralha
    u = ease((f - 168) / 30)
    return borrao(warp(placa('F3b_vila'), C_F3B(f)), 0, 20 * (1 - u))

LUA_F3A = (645, 450); LUA_F3B = (757, 383)
def C_F3A(f):
    u = (min(f, 168) - 136) / 32
    return mat(1.46 + 0.3 * u, 0, (540, 700 + 60 * u), (512, 700))
def C_F3B(f):
    # a lua da F3b fica sempre sobre a lua da F3a na troca, e termina em (660, 630) com o tamanho da lua da muralha
    p0 = ap(C_F3A(168), LUA_F3A)
    u = ease((max(f, 168) - 168) / 30)
    if f < 168: p0 = ap(C_F3A(f), LUA_F3A)
    return mat(1.7 + 0.35 * u, 0, (p0[0] + (660 - p0[0]) * u, p0[1] + (630 - p0[1]) * u), LUA_F3B)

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
    base = mat(1.3, 0, (-150, -40))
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
    # herói: de costas (373–403 e 444–468), de frente com suor (404–443); sai andando no fim
    frente = 404 <= f <= 443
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
    if 417 <= f <= 443: eh = {'olhos': 'fechado', 'boca': 'tremida', 'sob': -18, 'suor': True}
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
