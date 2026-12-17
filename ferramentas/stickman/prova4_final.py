"""Acabamento da prova4: negativo, borda de pincel, estouro em 8 desenhos, cor por plano, som e MP4.
Uso: PYTHON_DO_BLENDER prova4_final.py PASTA_PNG SAIDA.mp4 [frames soltos, só para ver]"""
import sys, os, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from musica import SR, T, filtro, pico, soma, reverb, gravar, sopro, pancada, trovao, coracao, estrondo
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); pasta, saida = sys.argv[1:3]; FIM, DROP = 206, 88
p0 = [x for x in sorted(os.listdir(pasta)) if x.endswith('.png') and x[0] == '0'][0]
W, H = (int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{pasta}/{p0}'], capture_output=True, text=True).stdout.strip().split(','))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); U, Vv = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)      # unidades de meia largura
VIN = (1 - .30 * np.clip((U ** 2 + (Vv * .5625) ** 2 - .55) / 1.2, 0, 1))[..., None]

def ler(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{pasta}/{f:05d}.png', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
def borra(g, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(g, [(r + 1, r) if i == ax else (0, 0) for i in range(g.ndim)], 'edge'), ax); g = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return g
def negativo(im, cor=(1., .16, .03), inverte=True):
    """Desenho em uma cor e preto: contornos grossos e riscos, sem meio-tom."""
    g = borra(im.mean(2), 2); gx, gy = np.abs(np.roll(g, 3, 1) - np.roll(g, -3, 1)), np.abs(np.roll(g, 3, 0) - np.roll(g, -3, 0)); tra = np.clip((gx + gy - .10) * 9, 0, 1); risco = .5 + .5 * np.sin(np.arctan2(Vv, U) * 90 + np.sin(np.hypot(U, Vv) * 9) * 3)
    cheio = np.clip((g - .42) * 8, 0, 1); corpo = np.clip((np.hypot(U, Vv) - .75 + .35 * risco) * 5, 0, 1) if inverte else 0 * g; luz = np.maximum(np.maximum(tra, cheio), corpo); c = np.array(cor)
    return luz[..., None] * c + (np.clip(luz * 1.6 - 1.0, 0, 1) * np.clip(cheio + tra * .5, 0, 1))[..., None] * np.array([.0, .62, .25])
def pincel(im, f):
    """Borda de tinta preta em cima e embaixo, refeita a cada 2 frames."""
    r = np.random.RandomState(f // 2 * 7 + 1); n = H // 3; lin = r.uniform(0, 1, (H, 1)); lin = .5 * lin + .5 * np.repeat(r.uniform(0, 1, (H // 14 + 1, 1)), 14, 0)[:H]; ruido = np.repeat(np.repeat(r.uniform(0, 1, (H // 3 + 1, W // 70 + 2)), 3, 0)[:H], 70, 1)[:, :W]; ruido = (ruido + np.roll(ruido, 23, 1) + np.roll(ruido, 47, 1)) / 3
    b = np.minimum(yy, H - 1 - yy) / H; m = np.clip((.105 * lin + .075 * ruido + .018 - b) * 90, 0, 1); return im * (1 - m[..., None])
def radial(im, k, n=9):
    r = np.zeros_like(im)
    for i in range(n): z = 1 - k * i / n; ys, xs = (H / 2 + (np.arange(H) - H / 2) * z).astype(int), (W / 2 + (np.arange(W) - W / 2) * z).astype(int); r += im[ys][:, xs]
    return r / n
def estouro(i):
    """8 desenhos: desfoque, silhueta no preto, riscos, bola com anel, arco, silhueta preta no branco, branco, saída."""
    r = np.random.RandomState(40 + i); R = np.hypot(U, Vv * .92); A = np.arctan2(Vv, U); cor = lambda m, c: np.clip(m, 0, 1)[..., None] * np.array(c, np.float32); q = np.interp(A, np.linspace(-np.pi, np.pi, 121), np.r_[(v := r.uniform(0, 1, 120)), v[0]])
    fino = np.interp(A, np.linspace(-np.pi, np.pi, 241), np.r_[(v := r.uniform(0, 1, 240) ** 3), v[0]]); bola = lambda ra, se: np.clip((ra * (1 + se * (q - .5)) - R) * 40, 0, 1)
    if i == 0: return np.clip(radial(ler(154), .45) * 1.35, 0, 1)
    if i == 1: return cor(np.exp(-(R / .30) ** 2) * .8, (1, .22, .03)) + cor(bola(.16, 1.1), (1, .85, .4))
    if i == 2: return cor(np.clip(fino * 3 - 1.6, 0, 1) * np.clip((R - .2) * 4, 0, 1), (1, .55, .2)) + cor(bola(.26, 1.2), (1, 1, .9)) + cor(np.exp(-(R / .5) ** 2) * .6, (1, .12, .02))
    if i == 3: return cor(bola(.50, .7), (1, 1, .92)) + cor(np.exp(-((R - .86 - .05 * q) / .05) ** 2), (1, .72, .35)) + cor(np.exp(-((R - .86) / .16) ** 2) * .8, (1, .10, .02)) + cor(np.clip(fino * 3 - 2, 0, 1) * (R > .95), (1, .5, .2))
    if i == 4: return cor(bola(1.02, .45), (1, 1, .95)) + cor(np.exp(-((R - 1.12 - .1 * q) / .10) ** 2), (1, .18, .03)) + cor(np.clip(fino * 4 - 2.6, 0, 1) * (R > 1.15), (1, .3, .08))
    if i == 5: return np.clip(1 - cor(bola(.36, 1.5), (1, 1, 1)) - cor(np.clip(fino * 3 - 2.1, 0, 1) * (R > .34) * (R < 1.2), (1, 1, 1)), 0, 1)
    if i == 6: return np.ones((H, W, 3), np.float32) * np.array([1, .98, .94])
    return np.clip(ler(163) * .5 + .55 * np.array([1, .86, .66]), 0, 1)

def frame(f):
    if 155 <= f < 163: return estouro(f - 155)
    if f == 84: return np.zeros((H, W, 3), np.float32)
    im = ler(f)
    if f < 22:
        g = im.mean(2, keepdims=True); im = pincel((g + (im - g) * .62) * np.array([.92, 1, 1.12]), f)
    elif 44 <= f < 66:      # o mundo perde a cor; só o vermelho fica
        g = im.mean(2, keepdims=True); k = np.clip((im[..., :1] - im[..., 1:].max(2, keepdims=True) - .10) * 4, 0, 1); im = (g * .80) * (1 - k) + im * k
    elif 81 <= f < 84 or 85 <= f < 88: im = negativo(im)
    for g, k in ((90, .16), (97, .16), (104, .18), (131, .22), (132, .14), (163, .16)):
        if g <= f < g + 3: im = radial(im, k * (1 - (f - g) / 3))
    return np.clip(im * VIN, 0, 1)

def som():
    rng = np.random.default_rng(5); n = int((FIM + 1) / 30 * SR); fx = np.zeros((n + 3 * SR, 2)); s = lambda x, f, g, pan=0., adi=0.: soma(fx, x, max(0, f / 30 - adi), g, pan)
    def zap(d=.16): t = T(d); return pico(filtro(rng.standard_normal(len(t)), 1800, 9000) * (np.sign(np.sin(2 * np.pi * rng.uniform(60, 130) * t)) * .5 + .5) * np.exp(-t * 16) + .4 * np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-t * 20) + 90) / SR) * np.exp(-t * 14))
    def ar(d, lo, hi): x = filtro(rng.standard_normal(int(d * SR)), lo, hi); return pico(x * np.hanning(len(x)))
    def carga(d): t = T(d); u = t / d; return pico((np.sin(2 * np.pi * np.cumsum(55 + 260 * u ** 2) / SR) * .8 + .7 * filtro(rng.standard_normal(len(t)), 300, 5000) * u) * u ** 1.5)
    s(ar(.55, 700, 3200), 2, .16); s(coracao(), 4, .8); s(coracao(), 9, .5); s(coracao(), 18, .8); s(ar(.75, 900, 5200), 23, .34)      # puxa o ar antes do olho acender
    s(pancada(1.4), 29, .4); s(carga(1.9), 30, .45)
    for f in range(44, 82, 3): s(zap(rng.uniform(.08, .2)), f, rng.uniform(.18, .40), rng.uniform(-.6, .6))
    s(estrondo(1.4), 44, .6); s(estrondo(1.2), 66, .4); s(zap(.25), 81, .6); s(zap(.25), 85, .6)
    s(trovao(), DROP, .9)
    for f, p in ((88, -.5), (95, .5), (102, -.5)): s(sopro(.30, 400, 5200), f + 1, .75, p, .10); s(pancada(1.6), f + 2, .95, -p * .3); s(zap(.3), f + 2, .5, p)
    s(sopro(.75, 200, 1800), 112, .4); s(sopro(.40, 300, 4500), 128, .7, -.3, .05); s(pancada(2.4), 132, 1); s(estrondo(1.6), 132, .6)
    for f in range(134, 154, 2): s(zap(.10), f, .30, rng.uniform(-.2, .7))
    s(carga(.75), 133, .55); s(trovao(), 157, 1); s(estrondo(2.4), 158, 1); s(pancada(2.6), 163, .7); s(sopro(.5, 200, 2500), 165, .5); s(pancada(2.2), 174, .85, -.2); s(estrondo(1.6), 174, .6); s(ar(.9, 500, 2400), 186, .30)
    fx = (fx + .12 * reverb(fx, 1.3))[:n]; fx /= np.abs(fx).max()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{24.135 - DROP / 30:.4f}', '-i', f'{RAIZ}/_videos/stickman/revenge.mp4', '-vn', '-ac', '2', '-ar', str(SR), '-t', f'{n / SR + .1:.3f}', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    mus = np.frombuffer(raw, np.float32).reshape(-1, 2)[:n]; t = np.arange(n) / SR * 30; vol = np.interp(t, [0, 80, 82, 87.4, 88, 154, 156, 158, 196, 206], [.60, .60, .20, .20, .85, .85, .35, .85, .8, .0]); env = np.convolve(np.abs(fx).max(1), np.ones(2400) / 2400, 'same'); vol = vol * (1 - .30 * np.minimum(1, env * 3))
    gravar(f'{os.path.dirname(pasta.rstrip("/"))}/som/prova4.wav', np.tanh((mus * vol[:, None] + fx * .95) * 1.05) * np.clip((FIM + 1 - t) / 8, 0, 1)[:, None], .88); return f'{os.path.dirname(pasta.rstrip("/"))}/som/prova4.wav'

if len(sys.argv) > 3: lista, entra = [int(x) for x in sys.argv[3].split(',')], []
else: lista, entra = range(FIM + 1), ['-i', som(), '-c:a', 'aac', '-b:a', '256k']
cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', '30', '-i', '-'] + entra + (['-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida] if entra else ['-vf', f'scale=270:-1,tile={min(8, len(lista))}x{-(-len(lista) // 8)}', '-frames:v', '1', saida])
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in lista: p.stdin.write((np.clip(frame(f), 0, 1) * 255 + .5).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('OK', saida, len(lista), 'frames')
