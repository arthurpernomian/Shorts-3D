"""Som e montagem do vídeo 1. Roda no Python do Blender.
efeitos3.py trechos JSON            -> trechos de render, um por linha, sempre entre cortes de câmera
efeitos3.py montar JSON PASTA_PNG   -> efeitos, impact frames, mistura com a música e os dois MP4"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from musica import SR, T, filtro, pico, soma, reverb, gravar, sopro, pancada, trovao, coracao, estrondo
d = json.load(open(sys.argv[2])); h = {float(k): v for k, v in d['ks'].items()}; DROP, EPI, FIM = d['drop'], d['epi'], d['fim']; rng = np.random.default_rng(5); H = lambda n: d['tempos'][n]

def trechos(n=110):
    ini = 0; c = d['cortes'] + [FIM + 1]
    for i, x in enumerate(c):
        prox = c[i + 1] if i + 1 < len(c) else None
        if prox is None or prox - ini > n: print(ini, x - 1); ini = x

def silaba(f0, dur, f1, f2, cai=.12, aspero=0.):
    """Sílaba sintética: pulso de voz passando por dois formantes. Não é fala, é o murmúrio do boneco."""
    t = T(dur); f = f0 * (1 + cai * (1 - t / dur) + .02 * np.sin(2 * np.pi * 6 * t)); p = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(p * k) / k ** .7 for k in range(1, 26) if f0 * k < 6000)
    if aspero: s = np.tanh(s * (1 + aspero * np.sin(p / 2)))
    x = filtro(s, f1 * .8, f1 * 1.2, 3) + .6 * filtro(s, f2 * .85, f2 * 1.15, 3); return pico(x * np.minimum(1, t * 70) * np.clip((dur - t) * 40, 0, 1))
VOG = {'A': (800, 1250), 'E': (480, 1900), 'I': (310, 2250), 'O': (480, 900), 'U': (330, 800)}
def fala(b, f, ate, quem, texto):
    v = [c for c in texto.upper().replace('Ã', 'A').replace('Ç', 'C') if c in VOG or c in '|,']; f0, dur, ganho, asp = dict(menino=(330, .105, .30, 0), chefe=(92, .15, .42, .5), heroi=(150, .17, .42, .35))[quem]; t = f / 30 + .05
    for i, c in enumerate(v):
        if c not in VOG: t += .14; continue
        if t > ate / 30 - .1: break
        tom = f0 * (1.18 if '!' in texto and i == 0 else 1) * 2 ** (rng.uniform(-1.2, 1.2) / 12) * (1 - .10 * i / len(v)); soma(b, silaba(tom, dur, *VOG[c], aspero=asp), t, ganho); t += dur * 1.12
    if quem == 'menino': soma(b, pico(filtro(rng.standard_normal(int(.28 * SR)), 900, 4000) * np.hanning(int(.28 * SR))), t + .06, .07)      # puxa o ar

def estalo(): t = T(.22); return pico(np.sin(2 * np.pi * np.cumsum(2600 * np.exp(-t * 16) + 180) / SR) * np.exp(-t * 18) + .6 * filtro(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 30))
def carga(dur): t = T(dur); u = t / dur; return pico((np.sin(2 * np.pi * np.cumsum(55 + 260 * u ** 2) / SR) * .8 + .5 * np.sin(2 * np.pi * np.cumsum(110 + 900 * u ** 3) / SR) + .7 * filtro(rng.standard_normal(len(t)), 300, 5000) * u) * u ** 1.5 * (1 + .25 * np.sin(2 * np.pi * (8 + 20 * u) * t)))
def ronco(dur): t = T(dur); return pico(filtro(rng.standard_normal(len(t)), 30, 160) * np.minimum(1, t * 3) * np.clip((dur - t) * 2, 0, 1))
def entulho(dur=1.1):
    b = np.zeros(int(dur * SR) + SR // 4)
    for _ in range(38): a = int(rng.beta(1.2, 3) * dur * SR); x = filtro(rng.standard_normal(int(.05 * SR)) * np.exp(-T(.05) * 90), rng.uniform(250, 900), 4500); b[a:a + len(x)] += x * rng.uniform(.2, 1)
    return pico(b)
def passo(): t = T(.12); return pico(filtro(rng.standard_normal(len(t)), 80, 900) * np.exp(-t * 45))
def baque(): t = T(.35); return pico(np.sin(2 * np.pi * np.cumsum(45 + 60 * np.exp(-t * 25)) / SR) * np.exp(-t * 12) + .5 * filtro(rng.standard_normal(len(t)), 150, 1800) * np.exp(-t * 28))

def efeitos():
    b = np.zeros((int((FIM + 1) / 30 * SR) + SR, 2)); s = lambda x, f, g, pan=0., adi=0.: soma(b, x, max(0, f / 30 - adi), g, pan)
    for i, (f, g) in enumerate(d['golpes']):
        if f == DROP: s(trovao(), f, 1); s(estrondo(1.6), f, .8); continue
        pan = (-.3, .3)[i % 2]; s(sopro(.26) if g < 3 else sopro(.45, 250, 2600), f, {1: .34, 2: .5, 3: .7}[g], pan, .20 if g < 3 else .36); s(pancada(1. if g < 3 else 2.2), f, {1: .55, 2: .78, 3: 1}[g], pan * .3)
        if g == 3: s(estrondo(1.6), f, .55)
    vento = filtro(rng.standard_normal(int(DROP / 30 * SR)), 200, 900) * .010; vento *= 1 + .5 * np.sin(2 * np.pi * .23 * np.arange(len(vento)) / SR); vento[:SR // 2] *= np.linspace(0, 1, SR // 2); b[:len(vento)] += vento[:, None]
    for f, g in ((20, .30), (23, .34), (25, .26), (28, .6), (33, .3), (276, .35), (347, .25)): s(baque(), f, g, rng.uniform(-.3, .3))
    for f in (194, 318): s(estrondo(1.2), f, .30)
    for k, f in enumerate((405, 416, 427, 438)): s(coracao(), f, .7 + .08 * k); s(coracao(), f + 5, .45 + .08 * k)
    for f in d['saltos']: s(estalo(), f, .42, rng.uniform(-.4, .4))
    s(trovao(), h[16], .6); s(ronco(3.2), h[16], .5); s(ronco(3.), h[30.4], .5); s(entulho(1.4), h[30.4], .4)
    for n in (32, 33, 34): s(entulho(.5), H(n), .5)
    s(entulho(), h[18], .6); s(entulho(1.4), h[48.5], .75); s(sopro(.7, 200, 3000), h[49.2], .6, 0, .1); s(sopro(.9, 300, 4500), h[50.5], .5)
    s(carga((h[58] - h[54]) / 30), h[54], .62); s(sopro(.6, 150, 3500), h[58], .8, 0, .15); s(trovao(), h[60], 1); s(estrondo(2.6), h[60], 1); s(entulho(2.4), h[60] + 6, .65); s(ronco(3.5), h[60], .55); s(baque(), h[63.6], .5)
    for i in range(4): s(passo(), EPI + 18 + i * 9, .5, .12 * (-1) ** i)
    s(estrondo(1.6), EPI + 56, .40); s(ronco(1.8), EPI + 58, .5); s(baque(), EPI + 120, .55); s(entulho(.7), EPI + 60, .3); s(baque(), EPI + 150, .35)
    for i in range(7): s(passo(), EPI + 198 + i * 10, .42 + .03 * i, .12 * (-1) ** i)
    for a, z, quem, texto in d['falas']: fala(b, a, z, quem, texto)
    return b + .12 * reverb(b, 1.3)

ABRE = dict(royalty=.95, todo=.72, revenge=.60); FECHA = dict(royalty=.50, todo=.50, revenge=1.3)
def trilha(mus, m, n):
    """Música montada sobre o vídeo, sempre tocando desde o frame 0. Cada emenda cai em começo de compasso, com cruzamento de 30 ms."""
    nome = os.path.basename(sys.argv[2])[6:-5]; s0 = m['drop'] - DROP / 30; partes = [(0., s0)]      # (segundo do vídeo, segundo da música)
    if nome == 'todo': L = 28 * d['h'] / 30; e = (DROP - 36 * d['h']) / 30; partes = [(0., s0 + L), (e, s0 + e)]      # a introdução é curta: abre logo depois da pausa dela e emenda no começo
    if nome == 'revenge': c = 8 * m['colcheia'] / 30; e = DROP / 30 + 11 * c; partes.append((e, m['drop'] + 16 * c))             # depois da explosão, a parte calma
    x = np.zeros((n, 2)); cz = int(.03 * SR)
    for i, (v, s) in enumerate(partes):
        a = int(v * SR); b = int(partes[i + 1][0] * SR) + cz if i + 1 < len(partes) else n; p = mus[round(s * SR):round(s * SR) + min(b, n) - a].copy(); r = np.linspace(0, 1, cz)[:, None]
        assert s >= 0 and len(p) == min(b, n) - a, ('música curta demais', i, s, len(p))
        if i: p[:cz] *= r
        else: p[:200] *= np.linspace(0, 1, 200)[:, None]
        if i + 1 < len(partes): p[-cz:] *= r[::-1]
        x[a:a + len(p)] += p
    return x

def montar(pasta):
    m = d['musica']; nome = os.path.basename(sys.argv[2])[6:-5]; n = int((FIM + 1) / 30 * SR); dur = (FIM + 1) / 30; tmp = os.path.dirname(sys.argv[2]); fx = efeitos()[:n]; fx /= np.abs(fx).max()
    raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{raiz}/_videos/stickman/{m["arq"]}', '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    mus = np.frombuffer(raw, np.float32).reshape(-1, 2); f = np.arange(n) / SR * 30; x = trilha(mus, m, n)
    # volume da música: presente desde o frame 0 (pedido do dono), some um instante antes do raio, cheia na luta, recua para as falas do fim
    v0, v1 = ABRE[nome], FECHA[nome]; vol = np.interp(f, [0, 432, DROP - 2, DROP - .5, h[60], EPI, EPI + 20, EPI + 180, EPI + 230, FIM - 24, FIM], [v0, v0, .16, .80, .80, .80, v1, v1, v1 * 1.4, v1 * 1.4, 0])
    for i, z, *_ in d['falas']: vol *= 1 - (.22 if i < DROP else .38 if i >= EPI else .25) * np.clip((f - i + 4) / 5, 0, 1) * np.clip((z + 4 - f) / 6, 0, 1)
    env = np.abs(fx).max(1); env = np.convolve(env, np.ones(2400) / 2400, 'same'); vol *= 1 - .30 * np.minimum(1, env * 3)      # os golpes abrem espaço na música
    g = np.interp(f, [0, DROP - 1, DROP, FIM], [1.35, 1.35, .95, .95]); y = x * vol[:, None] + fx * g[:, None]; fim = np.clip((FIM + 1 - f) / 8, 0, 1)[:, None]
    gravar(f'{tmp}/som/mistura3_{nome}.wav', np.tanh(y * 1.05) * fim, .88); gravar(f'{tmp}/som/so_efeitos3_{nome}.wav', np.tanh(fx * g[:, None] * 1.1) * fim, .85)
    fin = f'{tmp}/final3_{nome}'; os.makedirs(fin, exist_ok=True); faltam = [i for i in range(FIM + 1) if not os.path.exists(f'{pasta}/{i:05d}.png')]
    assert not faltam, f'faltam {len(faltam)} frames: {faltam[:20]}'
    neg = {DROP + 1: 1, H(10) + 1: 0, H(18) + 1: 1, H(37) + 1: 0, H(40) + 1: 1, H(47) + 1: 0, H(60) + 1: 1}
    for i in range(FIM + 1):
        o, q = f'{pasta}/{i:05d}.png', f'{fin}/{i:05d}.png'
        if os.path.exists(q): os.unlink(q)
        if i in neg: c = 'rr=1:gg=.10:bb=.12' if neg[i] else 'rr=1:gg=1:bb=1'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-vf', f'hue=s=0,negate,eq=contrast=2.6:brightness=-.12,format=rgb24,colorchannelmixer={c},format=rgba', q], check=True)
        else: os.link(o, q)
    for som, sai in (('mistura3', 'com_musica'), ('so_efeitos3', 'so_efeitos')):
        out = f'{raiz}/{os.environ.get("PREFIXO", "entrega/stickman/05")}_video_{nome}_{sai}.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{fin}/%05d.png', '-i', f'{tmp}/som/{som}_{nome}.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', f'{dur:.4f}', '-movflags', '+faststart', out], check=True); print('OK', out, round(dur, 2), 's')
trechos() if sys.argv[1] == 'trechos' else montar(sys.argv[3])
