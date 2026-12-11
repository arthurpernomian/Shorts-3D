# Monta o Short v2: câmera rápida, bonecos animados (rig + máscaras SAM), som em camadas.
# Uso: python3 montar_v2.py plano_v2.json saida.mp4
import json, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

P = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
BASE = P["base"]; T = json.load(open(P["timing"]))
DUR = T["dur"]; N = int(round(DUR * FPS))
shots = P["shots"]
RIG = {k: v for k, v in json.load(open(P["rig"])).items() if not k.startswith("_")}
ease = lambda u: u * u * (3 - 2 * u)
TAU = 2 * math.pi

# ---------- bonecos ----------
COICE = next((fx["t"] for s in shots if s["id"] == "C11" for fx in s.get("fx", []) if fx["tipo"] == "tremor"), 11.28)
TIROS = sorted(fx["t"] for s in shots for fx in s.get("fx", []) if fx["tipo"] == "clarao")

class Img:
    def __init__(self, nome):
        self.src = cv2.imread(f"{BASE}/{nome}", cv2.IMREAD_COLOR).astype(np.float32)
        key = nome.rsplit(".", 1)[0]; self.chars = []
        self.fundo = self.src
        if key in RIG:
            self.fundo = cv2.imread(f"{P['rig_dir']}/{key}_fundo.png").astype(np.float32)
            h, w = self.src.shape[:2]
            for i, c in enumerate(RIG[key]):
                m = cv2.imread(f"{P['rig_dir']}/{key}_m{i}.png", 0)
                if m is None or m.sum() == 0: continue
                a = cv2.GaussianBlur(m.astype(np.float32) / 255, (5, 5), 0)
                ys, xs = np.nonzero(m); mg = 60
                x0, x1 = max(xs.min() - mg, 0), min(xs.max() + mg, w); y0, y1 = max(ys.min() - mg, 0), min(ys.max() + mg, h)
                pesc = c.get("pescoco")
                nx = float(xs[np.abs(ys - pesc) < 25].mean()) if pesc is not None and (np.abs(ys - pesc) < 25).any() else float(xs.mean())
                gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
                self.chars.append(dict(c=c, k=i, box=(x0, y0, x1, y1), a=a[y0:y1, x0:x1], col=self.src[y0:y1, x0:x1],
                                       gx=gx, gy=gy, neck=(nx, pesc), cx=float(xs.mean()), cy=float(ys.mean())))

    def anim(self, t):
        if not self.chars: return self.src
        out = self.fundo.copy()
        for ch in self.chars:
            p = pose(ch["c"]["estilo"], t, ch["k"])
            px, py = ch["c"]["pivo"]; gx, gy = ch["gx"], ch["gy"]
            th = math.radians(p["th"]); ct, st = math.cos(th), math.sin(th)
            dx, dy = gx - px, (gy - py) * (1 + p["s"])
            bx = px + ct * dx - st * dy + p["tx"] - gx; by = py + st * dx + ct * dy + p["ty"] - gy
            nx, ny = ch["neck"]
            if ny is not None and p["al"]:
                wgt = np.clip((ny + 30 - gy) / 70, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)
                al = math.radians(p["al"]); ca, sa = math.cos(al), math.sin(al)
                hx, hy = gx - nx, gy - ny
                bx += wgt * (ca * hx - sa * hy - hx); by += wgt * (sa * hx + ca * hy - hy)
            for hcx, hcy, hneck in ch["c"].get("cabecas", []):
                al = math.radians(p["al"] * 1.0 + 1.2 * math.sin(TAU * 0.9 * t + hcx))
                r = np.sqrt((gx - hcx) ** 2 + (gy - hcy) ** 2)
                wgt = np.clip(1 - r / 120, 0, 1) * (gy < hneck)
                ca, sa = math.cos(al), math.sin(al); hx, hy = gx - hcx, gy - hneck
                bx += wgt * (ca * hx - sa * hy - hx); by += wgt * (sa * hx + ca * hy - hy)
            mx, my = (gx - bx).astype(np.float32), (gy - by).astype(np.float32)
            x0, y0, x1, y1 = ch["box"]
            col = cv2.remap(self.src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            a = cv2.remap(ch["afull"] if "afull" in ch else self._afull(ch), mx, my, cv2.INTER_LINEAR, borderValue=0)[..., None]
            reg = out[y0:y1, x0:x1]; out[y0:y1, x0:x1] = reg * (1 - a) + col * a
        return out

    def _afull(self, ch):
        h, w = self.src.shape[:2]; A = np.zeros((h, w), np.float32)
        x0, y0, x1, y1 = ch["box"]; A[y0:y1, x0:x1] = ch["a"]; ch["afull"] = A; return A

def recuo(t):
    v = 0.0
    for ts in TIROS:
        if 0 <= t - ts < 0.6: v += math.exp(-(t - ts) / 0.10)
    return v

def pose(est, t, k):
    f = k * 1.7  # fase diferente por boneco
    p = dict(th=0.0, s=0.0, al=0.0, tx=0.0, ty=0.0)
    S = math.sin
    if est == "parado":
        p.update(th=1.3 * S(TAU * 0.55 * t + f), s=0.011 * S(TAU * 0.9 * t + f), al=2.8 * S(TAU * 0.75 * t + f + 1))
    elif est == "falando":
        p.update(th=1.5 * S(TAU * 0.7 * t + f), s=0.012 * S(TAU * 1.0 * t + f), al=3.5 * S(TAU * 1.7 * t + f) + 1.5 * S(TAU * 0.5 * t))
    elif est == "duvida":
        p.update(th=1.0 * S(TAU * 0.5 * t + f), s=0.010 * S(TAU * 0.8 * t), al=4.0 * S(TAU * 0.35 * t + f) + 1.5 * S(TAU * 1.1 * t))
    elif est == "amarrado":
        p.update(th=0.4 * S(TAU * 0.8 * t), s=0.016 * S(TAU * 1.2 * t), al=3.0 * S(TAU * 0.9 * t + 0.5))
    elif est == "mao":
        p.update(th=1.5 * S(TAU * 0.8 * t), tx=7 * S(TAU * 1.1 * t), ty=9 * S(TAU * 0.9 * t + 1))
    elif est == "maos":
        p.update(th=0.8 * S(TAU * 0.6 * t), ty=6 * S(TAU * 0.9 * t), al=1.5 * S(TAU * 0.7 * t))
    elif est == "apontando":
        p.update(th=3.5 * S(TAU * 2.2 * t))
    elif est == "mirando":
        r = recuo(t)
        p.update(th=0.25 * S(TAU * 0.6 * t) - 1.2 * r, s=0.006 * S(TAU * 0.9 * t), al=1.0 * S(TAU * 0.8 * t), tx=-14 * r, ty=-8 * r)
    elif est == "coice":
        d = math.exp(-max(t - COICE, 0) / 0.35) if t >= COICE else 0.0
        p.update(th=1.2 * S(TAU * 0.6 * t) + 3.0 * d * S(TAU * 9 * t), s=0.012 * S(TAU * 1.0 * t),
                 al=2.5 * S(TAU * 0.8 * t) + 4.5 * d * S(TAU * 6 * t + 1), ty=-10 * d)
    elif est == "assustado":
        p.update(th=1.0 * S(TAU * 0.6 * t) + 0.7 * S(TAU * 6.5 * t), s=0.012 * S(TAU * 1.4 * t), al=2.5 * S(TAU * 1.3 * t))
    elif est == "respirando":
        p.update(s=0.018 * S(TAU * 0.3 * t), al=0.0)
    return p

imgs = {}
RA = json.load(open(P["rig_acoes"])) if P.get("rig_acoes") else {}
def img(n):
    if n not in imgs:
        key = n.rsplit(".", 1)[0]
        if key in RA:
            sys.path.insert(0, __file__.rsplit("/", 1)[0]); from acoes import AcaoImg
            imgs[n] = AcaoImg(f"{BASE}/{n}", key, RA, P["partes_dir"])
        else: imgs[n] = Img(n)
    return imgs[n]

def view(s, t):
    u = (t - s["t0"]) / (s["t1"] - s["t0"]); u = min(max(u, 0), 1)
    e = 0.30 * u + 0.70 * ease(u)
    c = [s["c0"][i] + (s["c1"][i] - s["c0"][i]) * e for i in range(2)]
    z = s["z0"] + (s["z1"] - s["z0"]) * e
    return c, z

def source(s, t):
    im = img(s["img"]).anim(t)
    if "img2" in s:
        t0, d = s["troca"]; u = min(max((t - t0) / d, 0), 1)
        if u > 0: im = im * (1 - u) + img(s["img2"]).anim(t) * u
    return im

def render(s, t, c, z, dx=0.0, dz=1.0):
    im = source(s, t); h, w = im.shape[:2]
    sc = H / h * z * dz
    hw, hh = W / (2 * sc), H / (2 * sc)
    cx = min(max(c[0], hw), w - hw) if hw < w / 2 else w / 2
    cy = min(max(c[1], hh), h - hh) if hh < h / 2 else h / 2
    M = np.float32([[sc, 0, W / 2 - cx * sc + dx], [0, sc, H / 2 - cy * sc]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

WA, WB, D = 0.17, 0.20, float(P.get("chicote_px", 260))
def whip_offset(k, t):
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

def shot_at(t): return max(i for i, s in enumerate(shots) if s["t0"] <= t + 1e-9)

def frame(t):
    k = shot_at(t); s = shots[k]
    near = (t > s["t1"] - WA - 0.04) or (k > 0 and t < s["t0"] + WB + 0.04)
    n = 9 if near else 3
    sub = []
    for j in range(n):
        tt = max(t + (j / (n - 1) - 0.5) / (FPS * 2), 0)
        kk = shot_at(tt); ss = shots[kk]; c, z = view(ss, tt); dx, dz = whip_offset(kk, tt)
        sub.append(render(ss, tt, c, z, dx, dz))
    f = np.mean(sub, axis=0)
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
    if len(cur) >= 3 or w["w"][-1] in ",.?!" or (len(cur) >= 2 and i + 1 < len(words) and words[i + 1]["s"] - w["e"] > 0.25):
        groups.append(cur); cur = []
if cur: groups.append(cur)
caps = [(g[0]["s"], groups[i + 1][0]["s"] if i + 1 < len(groups) else DUR, " ".join(x["w"] for x in g).rstrip(",")) for i, g in enumerate(groups)]
def caption_layer(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=7); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) / 2 - bb[0], int(H * 0.78) - th / 2 - bb[1]
    d.text((x + 4, y + 6), txt, font=FONT, fill=(0, 0, 0, 140), stroke_width=7, stroke_fill=(0, 0, 0, 140))
    d.text((x, y), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    return np.asarray(lay).astype(np.float32)
cap_cache = {}

if "--quadros" in sys.argv:
    ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
    for t in ts: cv2.imwrite(f"{OUT}_{t:05.2f}.jpg", np.clip(frame(t), 0, 255).astype(np.uint8))
    sys.exit(0)
if "--so-audio" not in sys.argv:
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
        if i % 100 == 0: print("frame", i, "/", N, flush=True)
    ff.stdin.close(); ff.wait()

# ---------- som (estéreo, em camadas) ----------
SR = 48000; NS = int(DUR * SR); mix = np.zeros((2, NS + SR * 8))
def load(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).T.copy()
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def add(sig, t, g_db=0.0, pan=0.0):
    a = int(round(t * SR)); g = 10 ** (g_db / 20)
    if a < 0: sig = sig[:, -a:]; a = 0
    n = min(sig.shape[1], mix.shape[1] - a)
    gl, gr = math.cos((pan + 1) * math.pi / 4) * math.sqrt(2), math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
    mix[0, a:a + n] += sig[0, :n] * g * gl; mix[1, a:a + n] += sig[1, :n] * g * gr

voz = np.zeros((2, NS + SR * 8))
for wav, t0 in T["parts"]:
    v = load(f"{P['voz_dir']}/{wav}", 1); a = int(t0 * SR); voz[:, a:a + v.shape[1]] += v[0]
win = int(0.05 * SR); vl = [db(voz[0, i:i + win]) for i in range(0, NS - win, win)]
V = float(np.median([x for x in vl if x > -45]))  # nível típico da voz falando
mix += voz
print("voz típica", round(V, 1), "dBFS")

def ataque(x):
    m = np.abs(x).max(0); return int(np.argmax(m > 0.3 * m.max()))
def nivel_ataque(x, a): return db(x[:, a:a + int(0.25 * SR)])

for s in P["sons"]:
    x = load(f"{P['sfx_dir']}/{s['arq']}"); a = ataque(x)
    g = V + s["rel_db"] - nivel_ataque(x, a)
    x = x.copy(); fl = int(0.004 * SR); x[:, :fl] *= np.linspace(0, 1, fl)
    add(x, s["t"] - a / SR, g, s.get("pan", 0.0))

wo = P.get("whoosh")
if wo:
    k = 0
    for s in shots[:-1]:
        if s["id"] in wo["so_em"] and s.get("out"):
            x = load(f"{P['sfx_dir']}/{wo['arqs'][k % len(wo['arqs'])]}"); k += 1
            env = np.array([db(x[:, i:i + 2400]) for i in range(0, x.shape[1] - 2400, 2400)]); pk = int(np.argmax(env)) * 2400 + 1200
            g = V + wo["rel_db"] - db(x[:, max(pk - 6000, 0):pk + 6000])
            pan = {"L": -0.6, "R": 0.6}.get(s["out"], 0.0)
            add(x, s["t1"] - pk / SR, g, pan)

def bed(path, t0, t1, rel, fade, auto=None, inicio=0.0):
    x = load(path); n = int((t1 - t0) * SR)
    a0 = int(inicio * SR); x = x[:, a0:]
    while x.shape[1] < n: x = np.concatenate([x, x], 1)
    x = x[:, :n].copy()
    lv = np.median([db(x[:, i:i + SR]) for i in range(0, max(n - SR, 1), SR // 2)])
    g = 10 ** ((V + rel - lv) / 20); fl = max(int(fade * SR), 1)
    env = np.ones(n); env[:fl] = np.linspace(0, 1, fl); env[-fl:] = np.minimum(env[-fl:], np.linspace(1, 0, fl))
    if auto:
        tt = np.arange(n) / SR + t0; ts, ds = zip(*auto); env *= 10 ** (np.interp(tt, ts, ds) / 20)
    a = int(t0 * SR); mix[:, a:a + n] += x * g * env

for amb in P.get("ambientes", []):
    bed(f"{P['sfx_dir']}/{amb['arq']}", amb["t0"], amb["t1"], amb["rel_db"], amb.get("fade", 0.2))
tr = P.get("trilha")
if tr: bed(f"{P['musica_dir']}/{tr['arq']}", 0.0, DUR, tr["rel_db"], 0.05, tr.get("automacao"), tr.get("inicio", 0.0))

mix = mix[:, :NS]
mix.T.astype(np.float32).tofile(OUT + ".f32")
# volume final: mede (EBU R128) e aplica ganho linear até o alvo, com limitador no pico
m = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
I = float([l for l in m.splitlines() if l.strip().startswith("I:")][-1].split()[1])
gain = P.get("lufs", -9) - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", OUT + ".f32", "-i", OUT + ".video.mp4",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=false", "-ar", "48000",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-map", "1:v", "-map", "0:a", OUT], check=True)
print("ok", OUT, N, "frames", len(caps), "legendas; ganho final", round(gain, 1), "dB")
