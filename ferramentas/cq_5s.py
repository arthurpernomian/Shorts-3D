# Cachorro-quente: 5 primeiros segundos, câmera e tempos copiados do Zack "car trunk" (f0–149).
# Câmera = transformação acumulada medida no Zack (camadas.json, fundo), suavizada ~2 frames.
# Uso: python cq_5s.py SAIDA.mp4 [--quadros 0,30,60]
import json, math, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/user/Shorts-3D"
OUT = sys.argv[1]
W, H, FPS, N = 1080, 1920, 30000 / 1001, 150
IMG = {k: cv2.imread(f"{R}/entrega/cachorro_quente/chatgpt/{k}.png").astype(np.float32) for k in ["H01", "H02", "H03", "H04"]}

# ---------- câmera do Zack (fundo), acumulada e suavizada ----------
cam = json.load(open(f"{R}/_trab/zack_car_trunk_camadas.json"))
X = np.zeros(N); Y = np.zeros(N); S = np.ones(N); A = np.zeros(N)
for i in range(1, N):
    b = cam[i]["fundo"] or {"dx": 0, "dy": 0, "escala": 1, "rot": 0}
    if i in (10, 11):  # f10 é o corte da tampa para dentro: não acumula o salto do corte
        b = {"dx": 0, "dy": 0, "escala": 1, "rot": 0}
    X[i] = X[i - 1] + b["dx"]; Y[i] = Y[i - 1] + b["dy"]; S[i] = S[i - 1] * b["escala"]; A[i] = A[i - 1] + b["rot"]
def suave(v, s=1.6):
    k = np.exp(-0.5 * (np.arange(-5, 6) / s) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, 5, mode="edge"), k, "valid")
X, Y, S, A = suave(X), suave(Y), suave(S), suave(A)
def cv(v, f):  # valor contínuo (subframes)
    return float(np.interp(f, np.arange(N), v))

# ---------- tampa: borda inferior medida no Zack (fração da altura), f0–9 ----------
TAMPA = [0.123, 0.115, 0.209, 0.409, 0.561, 0.610, 0.604, 0.594, 0.590, 0.594]

def cover(img, f0, f, zoom0=1.0, cx=0.5, cy=0.5, k=1.0, ex=0.0, ey=0.0):
    """Plano com a câmera do Zack relativa ao frame f0 do segmento.
    k = fração da amplitude (mesma curva e mesmo tempo; só encolhe se a imagem não cobre o quadro).
    ex, ey = deslocamento extra (transição dentro do plano contínuo). A imagem nunca sai do quadro."""
    h, w = img.shape[:2]
    base = max(W / w, H / h) * zoom0
    s = base * (cv(S, f) / cv(S, f0)) ** k
    ang = (cv(A, f) - cv(A, f0)) * k
    tx = (cv(X, f) - cv(X, f0)) * k + ex; ty = (cv(Y, f) - cv(Y, f0)) * k + ey
    M = cv2.getRotationMatrix2D((float(w * cx), float(h * cy)), -ang, s)
    M[0, 2] += W / 2 - w * cx + tx; M[1, 2] += H / 2 - h * cy + ty
    if ex == 0 and ey == 0:  # prende: os 4 cantos do quadro têm que cair dentro da imagem
        Mi = cv2.invertAffineTransform(M)
        cs = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], np.float64) @ Mi.T
        sx = max(0, -cs[:, 0].min()) - max(0, cs[:, 0].max() - (w - 1))
        sy = max(0, -cs[:, 1].min()) - max(0, cs[:, 1].max() - (h - 1))
        # deslocar a amostragem na fonte em (sx, sy) = deslocar a saída em -M[:2,:2]·(sx, sy)
        d = M[:, :2] @ np.array([sx, sy]); M[0, 2] -= d[0]; M[1, 2] -= d[1]
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def tampa(can, f):
    y = H * float(np.interp(f, np.arange(10), TAMPA))
    y0 = int(H * 0.0)
    if y <= y0 + 2: return can
    # tampa de inox escovado do carrinho, vista de cima
    t = np.zeros((H, W, 3), np.float32)
    g = np.linspace(205, 150, H)[:, None]
    noise = cv2.GaussianBlur(np.random.RandomState(1).rand(H, W).astype(np.float32), (0, 0), sigmaX=40, sigmaY=0.8) * 60 - 30
    t[..., 0] = g + noise; t[..., 1] = g + noise + 2; t[..., 2] = g + noise + 4
    m = np.zeros((H, W), np.float32); m[: int(y)] = 1
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
    sh = np.zeros((H, W), np.float32); sh[int(y): int(y) + 60] = np.linspace(0.55, 0, min(60, H - int(y)))[:, None] if int(y) < H - 60 else 0
    can = can * (1 - sh[..., None])
    # borda com friso claro
    out = can * (1 - m) + t * m
    yy = int(y)
    if 4 < yy < H - 6: out[yy - 6: yy] = out[yy - 6: yy] * 0.5 + 255 * 0.5
    return out

def mistura(a, b, u, ang):
    """máscara suave que avança na direção do movimento (u 0→1)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    p = ((xx - W / 2) * dx + (yy - H / 2) * dy) / (abs(W * dx) + abs(H * dy)) + 0.5  # 0..1 ao longo da direção
    m = np.clip((p - (1 - u * 1.4)) / 0.4 + 0.5, 0, 1)[..., None]
    return a * (1 - m) + b * m

def sm(u): u = float(np.clip(u, 0, 1)); return u * u * (3 - 2 * u)

def cena(f):
    if f < 10:
        return tampa(cover(IMG["H01"], 0, f, zoom0=1.02, cx=0.5, cy=0.47), f)
    # plano contínuo (Zack f10–149): H02 → H03 → H04 ligados pelo movimento do próprio Zack
    if f < 44: return cover(IMG["H02"], 12, f, zoom0=1.0, cx=0.5, cy=0.62)
    if f < 60:  # o rosto entra pela direita (câmera do Zack vai para a direita em f44–60)
        u = sm((f - 44) / 14); L = W * 0.75
        a = cover(IMG["H02"], 12, f, zoom0=1.0, cx=0.5, cy=0.62, ex=-L * u)
        b = cover(IMG["H03"], 44, f, zoom0=1.08, cx=0.5, cy=0.42, k=0.6, ex=L * (1 - u))
        return mistura(a, b, u, 0)
    b = cover(IMG["H03"], 44, f, zoom0=1.08, cx=0.5, cy=0.42, k=0.6)
    if f < 81: return b
    c = cover(IMG["H04"], 99, f, zoom0=1.25, cx=0.45, cy=0.38, k=0.55)  # o pan do Zack (f126–135) traz o anel para o centro
    if f < 99:  # câmera do Zack vai para a direita e para cima: o rosto sai, o pão entra
        u = sm((f - 81) / 18)
        b2 = cover(IMG["H03"], 44, f, zoom0=1.08, cx=0.5, cy=0.42, k=0.6, ex=-W * 0.8 * u, ey=H * 0.35 * u)
        c2 = cover(IMG["H04"], 99, f, zoom0=1.25, cx=0.45, cy=0.38, k=0.55, ex=W * 0.8 * (1 - u), ey=-H * 0.35 * (1 - u))
        return mistura(b2, c2, u, -24)
    return c

def velocidade(i):
    return math.hypot(cv(X, i + 0.5) - cv(X, i - 0.5), cv(Y, i + 0.5) - cv(Y, i - 0.5))

def borrao(img, L, ang):
    L = int(L)
    if L < 3: return img
    k = np.zeros((L, L), np.float32); c = (L - 1) / 2
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for t in np.linspace(-c, c, L * 2): k[int(round(c + dy * t)), int(round(c + dx * t))] = 1
    return cv2.filter2D(img, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT)

def frame(i):
    n = 5 if 2 <= i <= 5 or 44 <= i <= 60 or 80 <= i <= 99 or 126 <= i <= 136 else 2
    acc = sum(cena(max(i - 0.25 + 0.5 * (k + 0.5) / n, 0)) for k in range(n)) / n
    v = velocidade(i)
    if 80 <= i <= 99: v = max(v, 90 * math.sin(math.pi * (i - 80) / 19))
    if 44 <= i <= 58: v = max(v, 50 * math.sin(math.pi * (i - 44) / 14))
    if v > 6:
        ang = math.degrees(math.atan2(cv(Y, i + 0.5) - cv(Y, i - 0.5), cv(X, i + 0.5) - cv(X, i - 0.5)))
        acc = borrao(acc, min(v * 0.5, 80), ang)
    return acc

# ---------- legenda (padrão: branca, contorno, y = 78%), troca no ritmo das palavras ----------
pl = json.load(open(f"{R}/entrega/pelotao/plano_v3.json")); FONT = ImageFont.truetype(pl["fonte"], 68)
st = json.load(open(f"{R}/_trab/cq/voz/f01.stt.json")); OFF = 0.08  # "Se" cai em 0,16 s como o "If" do Zack
wd = [(w["text"], w["start"] + OFF) for w in st["words"] if w["type"] == "word"]
GR = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12, 13, 14]]  # 1–2 palavras por vez, como o Zack
GRUPOS = [(" ".join(wd[j][0] for j in g).rstrip(".,"), wd[g[0]][1]) for g in GR]
def legenda(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=4); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) / 2 - bb[0], int(H * 0.78) - th / 2 - bb[1]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 3, y + 5), txt, font=FONT, fill=(0, 0, 0, 170), stroke_width=4, stroke_fill=(0, 0, 0, 170))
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

# ---------- som: voz + batida da tampa (f4 = 0,13 s) + ambiente baixo ----------
SR = 48000; NS = int(N / FPS * SR); mix = np.zeros((2, NS + SR * 8))
def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).T.copy()
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
v = load(f"{R}/_trab/cq/voz/f01.mp3", 1); a = int(OFF * SR); mix[:, a:a + v.shape[1]] += v[0]
vl = [db(mix[0, i:i + 2400]) for i in range(0, NS - 2400, 2400)]; V = float(np.median([x for x in vl if x > -45]))
x = load(f"{pl['sfx_dir']}/1143.mp3"); m = np.abs(x).max(0); at = int(np.argmax(m > 0.3 * m.max()))
g = 10 ** ((V - 6 - db(x[:, at:at + int(0.25 * SR)])) / 20); a = max(int(4 / FPS * SR) - at, 0)
n = min(x.shape[1] - (at - int(4 / FPS * SR) if a == 0 else 0), mix.shape[1] - a); s0 = at - int(4 / FPS * SR) if a == 0 else 0
mix[:, a:a + n] += x[:, s0:s0 + n] * g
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
