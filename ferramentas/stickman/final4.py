"""Acabamento do vídeo 2: negativo, borda de pincel, estouros, cor por plano, letreiros, som e os dois MP4.
Uso: PYTHON_DO_BLENDER final4.py PASTA_PNG PASTA_LETREIROS PREFIXO            -> PREFIXO_com_musica.mp4 e PREFIXO_so_efeitos.mp4
     PYTHON_DO_BLENDER final4.py PASTA_PNG PASTA_LETREIROS FOLHA.jpg 10,40,80  -> só uma folha desses frames"""
import sys, os, subprocess, json, math
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
from musica import SR, T, filtro, pico, soma, reverb, gravar, sopro, pancada, trovao, coracao, estrondo
RAIZ = os.path.dirname(os.path.dirname(AQUI)); pasta, letras, saida = sys.argv[1:4]; d = json.load(open(f'{RAIZ}/_trab/stickman/video4.json')); FIM, DROP = d['fim'], d['drop']; PL = d['planos']; ini = {p[0]: p[1] for p in PL}; ate = {p[0]: p[2] for p in PL}; COL = 7.3631
plano = lambda f: [p for p in PL if p[1] <= f][-1]
p0 = [x for x in sorted(os.listdir(pasta)) if x.endswith('.png') and x[0] == '0'][0]
W, H = (int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{pasta}/{p0}'], capture_output=True, text=True).stdout.strip().split(','))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); U, Y = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2); VIN = (1 - .30 * np.clip((U ** 2 + (Y * .5625) ** 2 - .55) / 1.2, 0, 1))[..., None].astype(np.float32)
def arq(c, n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgba' if n == 4 else 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(H, W, n).astype(np.float32) / 255
def ler(f): return arq(f'{pasta}/{f:05d}.png', 3)
def borra(g, r):
    for ax in (0, 1): c = np.cumsum(np.pad(g, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], 'edge'), ax); g = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return g
ESC = W / 1080
def negativo(im, cor=(.50, .74, 1.)):
    k = max(1, round(3 * ESC)); g = borra(im.mean(2), max(1, round(2 * ESC))); tra = np.clip((np.abs(np.roll(g, k, 1) - np.roll(g, -k, 1)) + np.abs(np.roll(g, k, 0) - np.roll(g, -k, 0)) - .10) * 9, 0, 1); risco = .5 + .5 * np.sin(np.arctan2(Y, U) * 90 + np.sin(np.hypot(U, Y) * 9) * 3)
    cheio = np.clip((g - .42) * 8, 0, 1); corpo = np.clip((np.hypot(U, Y) - .75 + .35 * risco) * 5, 0, 1); luz = np.maximum(np.maximum(tra, cheio), corpo)[..., None]; return luz * np.array(cor) + np.clip(cheio + tra * .5, 0, 1)[..., None] * (1 - np.array(cor)) * .9
def pincel(im, f):
    r = np.random.RandomState(f // 2 * 7 + 1); b14, b3, b70 = max(2, round(14 * ESC)), max(1, round(3 * ESC)), max(4, round(70 * ESC)); lin = .5 * r.uniform(0, 1, (H, 1)) + .5 * np.repeat(r.uniform(0, 1, (H // b14 + 1, 1)), b14, 0)[:H]; ru = np.repeat(np.repeat(r.uniform(0, 1, (H // b3 + 1, W // b70 + 2)), b3, 0)[:H], b70, 1)[:, :W]; ru = (ru + np.roll(ru, b70 // 3, 1) + np.roll(ru, 2 * b70 // 3, 1)) / 3
    b = np.minimum(yy, H - 1 - yy) / H; return im * (1 - np.clip((.105 * lin + .075 * ru + .018 - b) * 90, 0, 1)[..., None])
def radial(im, k, n=9):
    r = np.zeros_like(im)
    for i in range(n): z = 1 - k * i / n; r += im[(H / 2 + (np.arange(H) - H / 2) * z).astype(int)][:, (W / 2 + (np.arange(W) - W / 2) * z).astype(int)]
    return r / n
def estouro(i, a, b, branco):
    """8 desenhos: desfoque, silhueta no preto, riscos, bola com anel, arco, silhueta preta no branco, branco, saída."""
    r = np.random.RandomState(40 + i + a); R = np.hypot(U, Y * .92); A = np.arctan2(Y, U); m = lambda x, c: np.clip(x, 0, 1)[..., None] * np.array(c, np.float32); q = np.interp(A, np.linspace(-np.pi, np.pi, 121), np.r_[(v := r.uniform(0, 1, 120)), v[0]]); fino = np.interp(A, np.linspace(-np.pi, np.pi, 241), np.r_[(v := r.uniform(0, 1, 240) ** 3), v[0]]); bola = lambda ra, se: np.clip((ra * (1 + se * (q - .5)) - R) * 40, 0, 1)
    C, M, L = ((.30, .55, 1), (.62, .82, 1), (1, 1, 1)) if branco else ((1, .12, .02), (1, .55, .2), (1, 1, .92))
    if i == 0: return np.clip(radial(ler(a - 1), .45) * 1.35, 0, 1)
    if i == 1: return m(np.exp(-(R / .30) ** 2) * .8, C) + m(bola(.16, 1.1), L)
    if i == 2: return m(np.clip(fino * 3 - 1.6, 0, 1) * np.clip((R - .2) * 4, 0, 1), M) + m(bola(.26, 1.2), L) + m(np.exp(-(R / .5) ** 2) * .6, C)
    if i == 3: return m(bola(.50, .7), L) + m(np.exp(-((R - .86 - .05 * q) / .05) ** 2), M) + m(np.exp(-((R - .86) / .16) ** 2) * .8, C) + m(np.clip(fino * 3 - 2, 0, 1) * (R > .95), M)
    if i == 4: return m(bola(1.02, .45), L) + m(np.exp(-((R - 1.12 - .1 * q) / .10) ** 2), C) + m(np.clip(fino * 4 - 2.6, 0, 1) * (R > 1.15), M)
    if i == 5: return 1 - m(bola(.36, 1.5), (1, 1, 1)) - m(np.clip(fino * 3 - 2.1, 0, 1) * (R > .34) * (R < 1.2), (1, 1, 1))
    if i == 6: return np.ones((H, W, 3), np.float32) * .96
    return np.clip(ler(b) * .5 + .52, 0, 1)
FORTES = [(f, {1: 0, 2: .12, 3: .22}[g]) for f, g, _ in d['golpes'] if g > 1] + [(DROP, .16)] + [(ate[x], .16) for x in ('estouro', 'estouro2')]
def frame(f):
    nome, a, b, pos = plano(f)
    if pos == 'estouro': im = estouro(min(7, f - a), a, b, nome == 'estouro2')
    elif pos == 'neg_preto' and f == a: im = np.zeros((H, W, 3), np.float32)
    else:
        im = ler(f); g = im.mean(2, keepdims=True)
        if pos == 'ferido': im = pincel((g + (im - g) * .62) * np.array([.92, 1, 1.12]), f)
        elif pos == 'cinza': im = (g * .88 + (im - g) * .20) * np.array([.86, .96, 1.14])
        elif pos.startswith('neg'): im = negativo(im)
        for x, k in FORTES:
            if k and x <= f < x + 3: im = radial(im, k * (1 - (f - x) / 3))
        im = im * VIN
    c = f'{letras}/{f:05d}.png'
    if os.path.exists(c): l = arq(c, 4); im = im * (1 - l[..., 3:]) + l[..., :3] * l[..., 3:]
    return np.clip(im, 0, 1)

def som():
    rng = np.random.default_rng(5); n = int((FIM + 1) / 30 * SR); fx = np.zeros((n + 3 * SR, 2)); s = lambda x, f, g, pan=0., adi=0.: soma(fx, x, max(0, f / 30 - adi), g, pan)
    voz = {}; fonte = open(f'{AQUI}/efeitos3.py', encoding='utf-8').read(); exec('import numpy as np\nfrom musica import *\nfrom musica import filtro, pico, soma, SR, T\nrng = np.random.default_rng(5)\n' + fonte[fonte.index('def silaba'):fonte.index('def efeitos()')], voz)      # murmúrio das falas, carga, entulho etc.
    def zap(dur=.16): t = T(dur); return pico(filtro(rng.standard_normal(len(t)), 1800, 9000) * (np.sign(np.sin(2 * np.pi * rng.uniform(60, 130) * t)) * .5 + .5) * np.exp(-t * 16) + .4 * np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-t * 20) + 90) / SR) * np.exp(-t * 14))
    def ar(dur, lo, hi): x = filtro(rng.standard_normal(int(dur * SR)), lo, hi); return pico(x * np.hanning(len(x)))
    def zaps(nome, passo, g):
        for f in range(ini[nome], ate[nome], passo): s(zap(rng.uniform(.08, .2)), f, g * rng.uniform(.6, 1.2), rng.uniform(-.7, .7))
    for nome, passo, g in (('cara', 4, .30), ('raio', 3, .30), ('chao', 4, .25), ('furia', 3, .34), ('levanta', 4, .26), ('frente', 6, .20), ('mao', 4, .30), ('choque', 2, .28), ('choque2', 2, .30)): zaps(nome, passo, g)
    s(trovao(), 0, .55); s(estrondo(1.4), 0, .6)
    for i, (f, g, q) in enumerate(d['golpes']): pan = (-.3, .3)[i % 2]; s(sopro(.26) if g < 3 else sopro(.42, 250, 2600), f, {1: .34, 2: .5, 3: .7}[g], pan, .20 if g < 3 else .34); s(pancada({1: 1., 2: 1.5, 3: 2.4}[g]), f, {1: .55, 2: .8, 3: 1.}[g], pan * .3); (s(estrondo(1.5), f, .55) if g == 3 else None)
    for f, sx, _ in d['riscos']: s(sopro(.30, 400, 5200), f + 1, .7, -.5 * sx, .10); s(zap(.25), f + 2, .4, .5 * sx)
    for f in d['saltos']: s(voz['estalo'](), f, .42, rng.uniform(-.4, .4))
    a = ini['ferido']; s(ar(.8, 500, 2400), a, .22)
    for k in (3, 20): s(coracao(), a + k, .75); s(coracao(), a + k + 5, .5)
    for i, f in enumerate((0, 9, 18)): s(voz['passo'](), ini['ameaca'] + f, .6, .1)
    a = ini['fecha']; s(coracao(), a + 4, .8); s(coracao(), a + 9, .55); s(coracao(), a + 22, .8); s(coracao(), a + 27, .55); s(ar(.9, 900, 5000), a + 12, .36)      # puxa o ar
    s(ar(.95, 500, 2600), ini['sopra'] + 10, .42); s(pancada(1.4), ini['acende'] + 7, .45); s(voz['carga'](2.2), ini['acende'] + 6, .42); s(estrondo(1.4), ini['raio'], .6)
    for x in ('olhos', 'punho', 'neg2'): s(zap(.25), ini[x], .6)
    s(trovao(), DROP, .85); s(voz['carga'](.7), ini['choque'] + 10, .5)
    for x in ('estouro', 'estouro2'): s(trovao(), ini[x] + 2, 1); s(estrondo(2.4), ini[x] + 3, 1)
    s(voz['carga'](.5), ini['furia'], .5); s(trovao(), ini['furia'] + 15, .8)
    for i in range(1, 7): f = ini['riscos2'] + round(i * COL); s(pancada(1.8), f, .8, (-.5, .5)[i % 2]); s(sopro(.25, 500, 5000), f, .5, (.5, -.5)[i % 2], .12); s(zap(.2), f, .4)
    for i in range(8): s(voz['passo'](), ini['corrida'] + i * 3.6, .55)
    s(sopro(.9, 200, 3200), ini['corrida'] + 16, .5, 0, .4); s(sopro(.7, 300, 4600), ini['sobe'] + 8, .6, 0, .3); s(voz['entulho'](1.2), ini['queda'] + 6, .7); s(voz['entulho'](.8), ini['levanta'] + 2, .35)
    s(ar(1.1, 200, 900), ini['frente'], .25); s(voz['baque'](), ini['mao'] + 6, .7); s(coracao(), ini['olho2'] + 2, .9); s(coracao(), ini['olho2'] + 8, .7); s(sopro(1., 150, 4200), ini['cometa'] + 14, .9, 0, .5); s(voz['carga'](.9), ini['cometa'], .6)
    a = ini['pouso']; s(sopro(.5, 200, 2500), a + 1, .5); s(voz['baque'](), a + 34, .55); s(voz['baque'](), a + 43, .6); s(ar(.95, 500, 2400), a + 41, .30); s(voz['passo'](), ini['estende'] + 8, .5); s(voz['passo'](), ini['estende'] + 17, .5); s(voz['baque'](), ini['fim'] + 2, .35); s(voz['baque'](), ini['fim'] + 12, .5); s(voz['baque'](), ini['fim'] + 24, .6)
    for i, z, q, fr_, *_ in d['falas']: voz['fala'](fx, i, z, dict(motivacao='chefe', constancia='heroi')[q], fr_)
    fx = (fx + .12 * reverb(fx, 1.3))[:n]; fx /= np.abs(fx).max()
    # música: introdução até a virada, 9 compassos de luta e, no começo de um compasso, a parte calma dela
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{RAIZ}/_videos/stickman/revenge.mp4', '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; mus = np.frombuffer(raw, np.float32).reshape(-1, 2); c = 8 * COL / 30; e = DROP / 30 + 9 * c; cz = int(.03 * SR); ie = int(e * SR); a0 = round((24.135 - DROP / 30) * SR); a1 = round((24.135 + 16 * c) * SR)
    x = np.zeros((n, 2)); x[:ie + cz] = mus[a0:a0 + ie + cz]; r = np.linspace(0, 1, cz)[:, None]; x[ie:ie + cz] *= 1 - r; y = mus[a1:a1 + n - ie].copy(); y[:cz] *= r; x[ie:] += y; f = np.arange(n) / SR * 30
    vol = np.interp(f, [0, DROP - 16, DROP - 14, DROP - .5, DROP, ini['estouro'], ini['estouro'] + 2, ini['estouro'] + 4, ini['mao'] - 2, ini['mao'], ini['cometa'], ini['estouro2'] + 1, ini['estouro2'] + 3, ini['pouso'] + 20, FIM - 22, FIM], [.62, .62, .20, .20, .82, .82, .35, .82, .82, .55, .82, .30, .80, 1.1, 1.15, 0])
    for i, z, *_ in d['falas']: vol *= 1 - .24 * np.clip((f - i + 4) / 5, 0, 1) * np.clip((z + 4 - f) / 6, 0, 1)
    env = np.convolve(np.abs(fx).max(1), np.ones(2400) / 2400, 'same'); vol *= 1 - .30 * np.minimum(1, env * 3); g = np.interp(f, [0, DROP - 1, DROP, FIM], [1.15, 1.15, .95, .95])[:, None]; fim = np.clip((FIM + 1 - f) / 8, 0, 1)[:, None]; pa = f'{RAIZ}/_trab/stickman/som'; os.makedirs(pa, exist_ok=True)
    gravar(f'{pa}/mistura4.wav', np.tanh((x * vol[:, None] + fx * g) * 1.05) * fim, .88); gravar(f'{pa}/efeitos4.wav', np.tanh(fx * g * 1.1) * fim, .85); return f'{pa}/mistura4.wav', f'{pa}/efeitos4.wav'

if len(sys.argv) > 4: lista = [int(x) for x in sys.argv[4].split(',')]; cmd = ['-vf', f'scale=270:-1,tile={min(10, len(lista))}x{-(-len(lista) // 10)}', '-frames:v', '1', '-q:v', '3', saida]
else: lista = range(FIM + 1); mistura, so = som(); cmd = ['-i', mistura, '-c:a', 'aac', '-b:a', '256k', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{saida}_com_musica.mp4']
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', '30', '-i', '-'] + cmd, stdin=subprocess.PIPE)
from concurrent.futures import ThreadPoolExecutor
faz = lambda f: (frame(f) * 255 + .5).astype(np.uint8).tobytes()
with ThreadPoolExecutor(3) as ex:      # em ordem, três de cada vez
    for i in range(0, len(lista), 9):
        for b in ex.map(faz, lista[i:i + 9]): p.stdin.write(b)
p.stdin.close(); p.wait()
if len(sys.argv) <= 4: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{saida}_com_musica.mp4', '-i', so, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{saida}_so_efeitos.mp4'], check=True)
print('OK', saida, len(lista), 'frames')
