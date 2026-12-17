"""Phonk original do stickman, sintetizado do zero (sem samples e sem melodia de terceiros).
Uso: "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" ferramentas/stickman/musica.py SAIDA
100 BPM: 1 batida = 18 frames e 1 compasso = 72 frames a 30 fps. Drop no frame 288 (9,6 s).
Grava phonk_video.wav (24 s, com o silêncio antes do drop), phonk_completo.wav (57,6 s) e efeitos_prova.wav."""
import numpy as np, wave, sys, os
SR = 48000; BEAT = .6; S16 = BEAT / 4; BAR = BEAT * 4; rng = np.random.default_rng(11)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR

def filtro(x, lo=0, hi=None, ordem=2):
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 4800))); f = np.fft.rfftfreq(m, 1 / SR); H = np.ones_like(f)
    if lo: H *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * ordem))
    if hi: H *= 1 / np.sqrt(1 + (f / hi) ** (2 * ordem))
    return np.fft.irfft(np.fft.rfft(x, m) * H, m)[:n]
def pico(x): return x / (np.abs(x).max() + 1e-9)
def soma(b, x, t, g=1., pan=0.):
    i = int(round(t * SR)); x = x[:max(0, len(b) - i)]
    if i < 0 or not len(x): return
    b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def reverb(b, seg, hi=5000):
    t = T(seg); out = np.zeros_like(b); m = 1 << int(np.ceil(np.log2(len(b) + len(t))))
    for c in range(2):
        ir = filtro(rng.standard_normal(len(t)) * np.exp(-6.2 * t / seg), 180, hi); ir /= np.sqrt((ir ** 2).sum())
        out[:, c] = np.fft.irfft(np.fft.rfft(b[:, c], m) * np.fft.rfft(ir, m), m)[:len(b)]
    return out

def bumbo():
    t = T(.42); f = 46 + 130 * np.exp(-t * 38); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    x[:240] += rng.standard_normal(240) * np.linspace(.5, 0, 240); return pico(np.tanh(x * 3))
def palma():
    t = T(.28); e = sum(np.where(t >= a, np.exp(-(t - a) * k), 0) for a, k in ((0, 130), (.011, 130), (.023, 17))); return pico(np.tanh(filtro(rng.standard_normal(len(t)) * e, 900, 6500) * 1.6))
def prato(d): t = T(d); return pico(filtro(rng.standard_normal(len(t)) * np.exp(-t * 5 / d), 7500, 15000))
def sino(m, d=.5):     # cowbell afinado: duas ondas quadradas em quinta, com ataque metálico
    t = T(d); f = hz(m); q = lambda f: sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7, 9) if f * k < 15000)
    x = q(f) + .62 * q(f * 1.498) + .25 * q(f * 2.005); x = x * (np.exp(-t * 7) + .55 * np.exp(-t * 45)) * np.minimum(1, t * 1500) * np.clip((d - t) * 60, 0, 1); return pico(np.tanh(filtro(x, 420, 7500) * 2.2))
def grave(m, d, m0=None):
    t = T(d); f = hz(m) * np.ones_like(t)
    if m0: f = hz(m) + (hz(m0) - hz(m)) * np.exp(-t * 22)
    p = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(p) + .45 * np.sin(2 * p) + .2 * np.sin(3 * p); x = np.tanh(x * 3.4) * np.exp(-t * .9) * np.minimum(1, t * 250) * np.clip((d - t) * 50, 0, 1)
    return pico(filtro(x, 30, 1500))
def cama(ms, d):
    t = T(d); x = 0
    for m in ms:
        for c in (-.09, 0, .08): f = hz(m + c); x = x + sum(np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) / k for k in range(1, 9))
    return pico(filtro(x, 110, 900) * np.minimum(1, t * 3) * np.clip((d - t) * 4, 0, 1))
def coro(m, d):        # voz sintética "ah": pulso com formantes
    t = T(d); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5 * t)); p = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(p * k) / k ** .6 for k in range(1, 22))
    x = filtro(s, 600, 900, 4) + .6 * filtro(s, 1050, 1350, 4) + .2 * filtro(s, 2500, 3000, 4); return pico(x * np.minimum(1, t * 25) * np.exp(-t * 2.2) * np.clip((d - t) * 25, 0, 1))
def subida(d): t = T(d); u = t / d; x = rng.standard_normal(len(t)); return pico((filtro(x, 400, 1800) * (1 - u) + filtro(x, 2500, 11000) * u) * u ** 2.4 + .35 * np.sin(2 * np.pi * np.cumsum(90 + 600 * u ** 3) / SR) * u ** 2)
def estrondo(d=2.6): t = T(d); return pico(np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t * 1.7) + .7 * filtro(rng.standard_normal(len(t)), 60, 900) * np.exp(-t * 4)))

# melodia original, fá sustenido menor (semicolcheia, nota)
MEL = [[(0, 66), (3, 69), (6, 73), (8, 72), (11, 69), (14, 68)], [(0, 66), (3, 69), (6, 74), (8, 73), (10, 69), (12, 68), (14, 65)],
       [(0, 66), (3, 69), (6, 73), (8, 76), (11, 74), (14, 73)], [(0, 74), (2, 73), (4, 69), (6, 68), (8, 65), (11, 68), (14, 66)]]
RAIZ = [30, 30, 38, 37]; ACORDE = [(54, 57, 61), (54, 57, 61), (50, 57, 62), (49, 56, 61)]

def montar(plano):
    """plano: um modo por compasso. i = entrada abafada, s = subida, p = subida com pausa no fim, d = drop, v = drop com a voz, f = final."""
    n = int((len(plano) * BAR + 2.5) * SR); bat, mel, bas, amb = (np.zeros((n, 2)) for _ in range(4)); duck = np.ones(n)
    B, P = bumbo(), palma(); pausa = []
    for c, modo in enumerate(plano):
        t0 = c * BAR; k = c % 4; corte = 12 if modo == 'p' else 16     # a pausa é a última batida
        for s, m in MEL[k]:
            if s >= corte: continue
            x = sino(m, .55 if modo in 'dvf' else .7)
            if modo in 'isp': x = filtro(x, 0, 900 if modo == 'i' else 2200)
            soma(mel, x, t0 + s * S16, .34 if modo in 'isp' else .42, -.15)
            if modo in 'dvf': soma(mel, sino(m - 12, .4), t0 + s * S16, .16, .25)
        soma(amb, cama(ACORDE[k], S16 * corte), t0, .20 if modo in 'isp' else .13)
        if modo in 'dvf':
            for s in (0, 4, 8, 12) + ((15,) if k == 3 else ()):
                soma(bat, B, t0 + s * S16, .95); i = int((t0 + s * S16) * SR); r = T(.26); duck[i:i + len(r)] = np.minimum(duck[i:i + len(r)], .25 + .75 * (r / .26) ** 1.5)
            for s in (3, 6, 11, 14): soma(bat, P, t0 + s * S16, .50 if s in (6, 14) else .36, .08)
            for s in range(0, 16, 2): soma(bat, prato(.06 if s % 4 else .035), t0 + s * S16, .10, .35 if s % 4 else -.35)
            r = RAIZ[k]
            for s, d, m, g in ((0, 3, r, None), (3, 3, r, None), (6, 4, r, r + 12), (10, 2, r + 12, None), (12, 4, r, r + 7)): soma(bas, grave(m, d * S16 * .96, g), t0 + s * S16, .50)
            if modo == 'v':
                for s, m in ((0, 54), (6, 57), (12, 56)): soma(amb, coro(m, .55), t0 + s * S16, .22, (-.4, .4, 0)[s // 6])
        elif modo in 'sp':
            for s in (range(0, corte, 4) if modo == 's' else range(0, corte, 2)): soma(bat, filtro(B, 0, 260), t0 + s * S16, .34 + .02 * s)
            for s in ((6, 14) if modo == 's' else (4, 6, 8, 9, 10, 11)): soma(bat, P, t0 + s * S16, .13 + .015 * s)
            if modo == 'p': soma(amb, subida(BAR * .75), t0, .36); pausa.append((t0 + 12 * S16, t0 + BAR))
        if modo in 'dv' and (c == 0 or plano[c - 1] in 'isp'): soma(bat, estrondo(), t0, .75); soma(bat, prato(1.6), t0, .28)
    soma(bat, estrondo(), len(plano) * BAR, .7); soma(mel, sino(66, 1.1), len(plano) * BAR, .4)
    chi = filtro(rng.standard_normal(n), 900, 5000) * .0035; amb += chi[:, None]       # chiado de fita
    x = bat + (bas + (mel + amb) * 1.0 + .30 * reverb(mel, 2.2) + .25 * reverb(amb, 2.6)) * duck[:, None] + .07 * reverb(bat, .9)
    t = np.arange(n) / SR
    for a, b in pausa: x *= (1 - .985 * np.clip((t - a) / .06, 0, 1) * np.clip((b - t) / .004, 0, 1))[:, None]
    forca = {'i': .60, 's': .68, 'p': .76}; g = np.ones(n)       # a entrada é bem mais baixa, para o drop pesar
    for c, modo in enumerate(plano): g[int(c * BAR * SR):int((c + 1) * BAR * SR)] = forca.get(modo, 1)
    g = np.convolve(np.pad(g, 600, 'edge'), np.ones(1200) / 1200, 'same')[600:-600]
    return np.tanh(x * g[:, None] * .95)

def gravar(p, x, alvo=.70):
    x = x * alvo / np.abs(x).max(); d = (x * 32767).astype('<i2')
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

# ---------- efeitos sonoros (tempo em frames do vídeo) ----------
def sopro(d, f0=500, f1=3500): t = T(d); u = t / d; x = rng.standard_normal(len(t)); return pico((filtro(x, f0, f0 * 3) * (1 - u) + filtro(x, f1 * .5, f1) * u) * np.sin(np.pi * u ** 1.6) ** 2)
def pancada(g=1.): t = T(.5); return pico(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(50 + 150 * np.exp(-t * 30)) / SR) * np.exp(-t * 10 / g) + 1.1 * filtro(rng.standard_normal(len(t)), 300, 3800) * np.exp(-t * 32 / g)))
def trovao(): t = T(2.8); x = rng.standard_normal(len(t)); return pico(1.5 * filtro(x, 700, 9000) * np.exp(-t * 14) * (1 + .8 * np.sign(np.sin(2 * np.pi * 47 * t))) + 1.6 * filtro(x, 35, 320) * np.exp(-t * 1.6) * (1 + .5 * np.sin(2 * np.pi * 7 * t)))
def coracao(): t = T(.2); return pico(np.sin(2 * np.pi * 52 * t) * np.exp(-t * 22))
def efeitos(nf, eventos):
    b = np.zeros((int(nf / 30 * SR) + SR, 2))
    for f, tipo, g, pan in eventos:
        x = dict(sopro=lambda: sopro(.26), soprao=lambda: sopro(.45, 250, 2600), pancada=pancada, pancadao=lambda: np.concatenate([pancada(2.2), np.zeros(1)]), trovao=trovao, coracao=coracao, boom=lambda: estrondo(1.6))[tipo]()
        adi = {'sopro': .20, 'soprao': .36}.get(tipo, 0); soma(b, x, f / 30 - adi, g, pan)
    return b + .12 * reverb(b, 1.3)

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    v = montar('iispddvvdf')[:24 * SR]; v[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; gravar(os.path.join(out, 'phonk_video.wav'), v)
    gravar(os.path.join(out, 'phonk_completo.wav'), montar('iispddvvdddviispddvvvvdf'))
    # efeitos da prova: frames 240 a 401 do vídeo, contados a partir de 240
    ev = [(252, 'sopro', .5, .3), (252, 'pancada', .75, .1), (272, 'coracao', .9, 0), (279, 'coracao', .9, 0), (288, 'trovao', 1., 0), (342, 'soprao', .6, -.3), (342, 'pancada', .8, -.2), (360, 'sopro', .6, .3), (360, 'pancada', .8, .2), (378, 'soprao', .7, 0), (378, 'pancadao', 1., 0), (378, 'boom', .7, 0)]
    gravar(os.path.join(out, 'efeitos_prova.wav'), efeitos(162, [(f - 240, *r) for f, *r in ev]), .8)
