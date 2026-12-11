# Monta o Short: câmera sempre em movimento, chicotes com motion blur, legenda 2–4 palavras, som.
# Uso: python3 montar.py plano.json saida.mp4
import json, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

P = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
BASE = P["base"]; T = json.load(open(P["timing"]))
DUR = T["dur"]; N = int(round(DUR * FPS))
shots = P["shots"]
imgs = {}
def img(n):
    if n not in imgs:
        imgs[n] = cv2.imread(f"{BASE}/{n}", cv2.IMREAD_COLOR).astype(np.float32)
    return imgs[n]

ease = lambda u: u * u * (3 - 2 * u)

def view(s, t):
    """centro (x,y) e zoom no tempo t dentro do plano s (movimento interno suave)."""
    u = (t - s["t0"]) / (s["t1"] - s["t0"]); u = min(max(u, 0), 1)
    e = 0.15 * u + 0.85 * ease(u)  # quase linear: a câmera nunca para
    c = [s["c0"][i] + (s["c1"][i] - s["c0"][i]) * e for i in range(2)]
    z = s["z0"] + (s["z1"] - s["z0"]) * e
    return c, z

def render(s, c, z, dx=0.0, dz=1.0):
    im = img(s["img"]); h, w = im.shape[:2]
    sc = H / h * z * dz                     # px de saída por px da fonte
    M = np.float32([[sc, 0, W / 2 - c[0] * sc + dx], [0, sc, H / 2 - c[1] * sc]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

WA, WB, D = 0.17, 0.20, 210.0   # duração do chicote antes/depois do corte e deslocamento (px de saída)
def whip_offset(k, t):
    """deslocamento do chicote para o plano k no tempo t."""
    s = shots[k]; dx, dz = 0.0, 1.0
    out = s.get("out"); inn = shots[k - 1].get("out") if k > 0 else None
    if out and t > s["t1"] - WA:
        u = (t - (s["t1"] - WA)) / WA
        if out in ("L", "R"): dx += (-1 if out == "L" else 1) * D * u * u
        else: dz *= 1 + 0.35 * u * u
    if inn and t < s["t0"] + WB:
        u = 1 - (t - s["t0"]) / WB
        if inn in ("L", "R"): dx += (1 if inn == "L" else -1) * D * u * u
        else: dz *= 1 / (1 + 0.30 * u * u)
    return dx, dz

def frame(t):
    k = max(i for i, s in enumerate(shots) if s["t0"] <= t + 1e-9)
    s = shots[k]
    # motion blur: média de sub-amostras dentro do obturador de 1/60 s
    sub = []
    near = (t > s["t1"] - WA - 0.04) or (k > 0 and t < s["t0"] + WB + 0.04)
    n = 9 if near else 2
    for j in range(n):
        tt = t + (j / (n - 1) - 0.5) / (FPS * 2) if n > 1 else t
        kk = max(i for i, ss in enumerate(shots) if ss["t0"] <= tt + 1e-9) if tt >= 0 else 0
        ss = shots[kk]; c, z = view(ss, tt); dx, dz = whip_offset(kk, tt)
        sub.append(render(ss, c, z, dx, dz))
    f = np.mean(sub, axis=0)
    # efeitos pontuais (clarão, tremor)
    for fx in s.get("fx", []):
        if fx["t"] <= t < fx["t"] + fx["dur"]:
            u = (t - fx["t"]) / fx["dur"]
            if fx["tipo"] == "clarao": f = f + (255 - f) * (1 - u) * 0.55
            if fx["tipo"] == "tremor":
                a = fx["px"] * (1 - u); M = np.float32([[1, 0, a * math.sin(t * 90)], [0, 1, a * math.cos(t * 70)]])
                f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

# ---------- legenda ----------
FONT = ImageFont.truetype(P["fonte"], 84)
words = T["words"]; groups = []; cur = []
for i, w in enumerate(words):
    cur.append(w)
    end_punct = w["w"][-1] in ",.?!"
    if len(cur) >= 3 or end_punct or (len(cur) >= 2 and i + 1 < len(words) and words[i + 1]["s"] - w["e"] > 0.25):
        groups.append(cur); cur = []
if cur: groups.append(cur)
caps = []
for i, g in enumerate(groups):
    s0 = g[0]["s"]; s1 = groups[i + 1][0]["s"] if i + 1 < len(groups) else DUR
    txt = " ".join(x["w"] for x in g).rstrip(",")
    caps.append((s0, s1, txt))
def caption_layer(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=7); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) / 2 - bb[0], int(H * 0.78) - th / 2 - bb[1]
    d.text((x + 4, y + 6), txt, font=FONT, fill=(0, 0, 0, 140), stroke_width=7, stroke_fill=(0, 0, 0, 140))
    d.text((x, y), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    return np.asarray(lay).astype(np.float32)
cap_cache = {}

# ---------- vídeo ----------
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT + ".video.mp4"],
                      stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; f = frame(t)
    for s0, s1, txt in caps:
        if s0 <= t < s1:
            if txt not in cap_cache: cap_cache[txt] = caption_layer(txt)
            L = cap_cache[txt]; a = L[..., 3:4] / 255.0
            f = f * (1 - a) + L[..., [2, 1, 0]] * a
    ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()

# ---------- som ----------
SR = 48000; mix = np.zeros(int(DUR * SR) + SR)
def add(sig, t, g=1.0):
    a = int(t * SR); mix[a:a + len(sig)] += sig[:len(mix) - a] * g
for wav, t0 in T["parts"]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{P['voz_dir']}/{wav}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    add(np.frombuffer(raw, np.float32), t0)
rng = np.random.default_rng(7)
def whoosh(d=0.38):
    n = int(d * SR); x = rng.standard_normal(n); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    y = np.zeros(n); a = 0.0
    for j in range(n):  # passa-baixa com corte subindo (varredura)
        k = 0.02 + 0.25 * (j / n); a += k * (x[j] - a); y[j] = a
    return y * env / (np.abs(y).max() + 1e-9)
def tiro():
    n = int(0.6 * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n) * np.exp(-tt * 18)
    y = np.zeros(n); a = 0.0
    for j in range(n): a += 0.35 * (x[j] - a); y[j] = a
    boom = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 9)
    s = y / np.abs(y).max() + 0.8 * boom; return s / np.abs(s).max()
W1 = whoosh()
for s in shots[:-1]:
    if s.get("out"): add(W1, s["t1"] - 0.22, 0.10)
for s in shots:
    for fx in s.get("fx", []):
        if fx["tipo"] == "clarao": add(tiro(), fx["t"], 0.32)
mix = mix[:int(DUR * SR)]
mix.astype(np.float32).tofile(OUT + ".f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", OUT + ".f32", "-i", OUT + ".video.mp4",
                "-af", "loudnorm=I=-11:TP=-1:LRA=7", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-map", "1:v", "-map", "0:a", OUT], check=True)
print("ok", OUT, N, "frames", len(caps), "legendas")
