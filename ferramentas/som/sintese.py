# Síntese própria de música e efeitos (numpy/scipy), sem amostras de terceiros.
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)


def seg(dur):
    return np.zeros(int(dur * SR))


def env_ad(n, a, d):
    """ataque linear de `a` s e decaimento exponencial com constante `d` s"""
    t = np.arange(n) / SR
    e = np.exp(-np.maximum(t - a, 0) / d)
    na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na)
    return e


def passa_banda(x, lo, hi, ordem=2):
    sos = signal.butter(ordem, [lo, hi], 'bandpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)


def passa_baixa(x, f, ordem=2):
    sos = signal.butter(ordem, f, 'lowpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)


def passa_alta(x, f, ordem=2):
    sos = signal.butter(ordem, f, 'highpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)


def ruido_marrom(n):
    x = np.cumsum(rng.standard_normal(n)); x = passa_alta(x, 20); return x / (np.abs(x).max() + 1e-9)


def hz(nota):
    nomes = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
    n, o = nota[:-1], int(nota[-1]); return 440.0 * 2 ** ((nomes[n] + 12 * (o + 1) - 69) / 12)


def karplus(f0, dur, brilho=0.5, amort=0.996, pluck_lp=6000):
    """corda dedilhada (Karplus-Strong), processada por blocos de um período"""
    n = int(dur * SR); p = max(2, int(round(SR / f0)))
    buf = passa_baixa(rng.uniform(-1, 1, p * 4), pluck_lp)[-p:]
    out = np.zeros(n + p); out[:p] = buf
    for i in range(p, n + p, p):
        prev = out[i - p:i]; nxt = np.roll(prev, -1); nxt[-1] = prev[0]
        blk = amort * ((1 - brilho) * prev + brilho * 0.5 * (prev + nxt))
        m = min(p, n + p - i); out[i:i + m] = blk[:m]
    return out[:n]


def koto(nota, dur=1.6, vel=1.0):
    f = hz(nota); x = karplus(f, dur, brilho=0.55, amort=0.9985)
    t = np.arange(len(x)) / SR
    x = x + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.25)   # ataque metálico
    x = x + 0.6 * passa_banda(x, 700, 2500)                           # corpo
    return vel * x / (np.abs(x).max() + 1e-9) * env_ad(len(x), 0.002, dur * 0.45)


def baixo(nota, dur=0.9, vel=1.0):
    f = hz(nota); x = karplus(f, dur, brilho=0.25, amort=0.995, pluck_lp=1500)
    t = np.arange(len(x)) / SR
    x = x / (np.abs(x).max() + 1e-9) + 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.35)
    return vel * passa_baixa(x, 900) * env_ad(len(x), 0.003, 0.35)


def taiko(vel=1.0, grave=1.0):
    n = int(1.2 * SR); t = np.arange(n) / SR
    fq = (58 + 70 * np.exp(-t / 0.04)) * grave
    corpo = np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.exp(-t / 0.28)
    pele = passa_baixa(rng.standard_normal(n), 400) * np.exp(-t / 0.03) * 0.6
    return vel * (corpo + pele) / 1.3


def shime(vel=0.5):
    n = int(0.25 * SR); t = np.arange(n) / SR
    x = passa_banda(rng.standard_normal(n), 900, 3500) * np.exp(-t / 0.03) + 0.5 * np.sin(2 * np.pi * 520 * t) * np.exp(-t / 0.05)
    return vel * x / (np.abs(x).max() + 1e-9)


def sopro(nota, dur, vel=0.4):
    """flauta de bambu sintética: seno com vibrato + ar"""
    f = hz(nota); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.4, 0, 1)
    fase = 2 * np.pi * np.cumsum(f * vib) / SR
    tom = np.sin(fase) + 0.18 * np.sin(2 * fase) + 0.06 * np.sin(3 * fase)
    ar = passa_banda(rng.standard_normal(n), f * 0.8, f * 3) * 0.12
    e = np.clip(t / 0.12, 0, 1) * np.clip((dur - t) / 0.25, 0, 1)
    return vel * (tom + ar) * e


def sino(f=1320, dur=2.5, vel=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in [(1, 1, 1.2), (2.76, 0.5, 0.6), (5.4, 0.25, 0.3), (8.93, 0.12, 0.15)])
    return vel * x / 1.9


# ---------------- efeitos ----------------
def whoosh(dur, f_ini, f_fim, vel=0.6, largura=0.6):
    n = int(dur * SR); x = rng.standard_normal(n)
    f, tt, Z = signal.stft(x, SR, nperseg=1024)
    centro = np.geomspace(f_ini, f_fim, Z.shape[1])
    g = np.exp(-0.5 * (np.log(np.maximum(f[:, None], 1) / centro[None, :]) / largura) ** 2)
    _, y = signal.istft(Z * g, SR, nperseg=1024); y = y[:n]
    e = np.sin(np.pi * np.clip(np.arange(n) / n, 0, 1)) ** 1.5
    return vel * y / (np.abs(y).max() + 1e-9) * e


def impacto(vel=1.0, f=55, cauda=0.6):
    n = int((cauda + 0.6) * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t / 0.05)) / SR) * np.exp(-t / cauda)
    ruido = passa_baixa(rng.standard_normal(n), 1200) * np.exp(-t / 0.08)
    return vel * (sub + 0.5 * ruido) / 1.5


def baque(vel=0.6, f=90):
    n = int(0.4 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.07) + 0.4 * passa_baixa(rng.standard_normal(n), 600) * np.exp(-t / 0.02)
    return vel * x


def madeira(vel=0.5, f=780):
    n = int(0.3 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.04) + 0.6 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t / 0.025)
    return vel * x


def plip(vel=0.35):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return vel * np.sin(2 * np.pi * np.cumsum(np.linspace(800, 1900, n)) / SR) * np.exp(-t / 0.04)


def rolamento(dur, vel=0.5, taxa=None):
    """bomba de ferro rolando: ronco grave modulado + estalos de pedrinhas"""
    n = int(dur * SR); t = np.arange(n) / SR
    taxa = np.ones(n) if taxa is None else taxa
    ronco = passa_baixa(ruido_marrom(n), 180) * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(3.0 * taxa) / SR))
    est = np.zeros(n)
    for i in np.where(rng.random(n) < 25 * taxa / SR)[0]:
        m = min(n - i, 600); est[i:i + m] += rng.uniform(0.2, 1) * np.exp(-np.arange(m) / 80) * rng.standard_normal(m)
    est = passa_alta(est, 1500) * 0.25
    return vel * (ronco * taxa + est)


def fogueira(dur, vel=0.4):
    n = int(dur * SR)
    ronco = passa_baixa(ruido_marrom(n), 250) * 0.5
    est = np.zeros(n)
    for i in np.where(rng.random(n) < 14 / SR)[0]:
        m = min(n - i, 1500); est[i:i + m] += rng.uniform(0.1, 1) ** 2 * np.exp(-np.arange(m) / rng.uniform(40, 250)) * rng.standard_normal(m)
    return vel * (ronco + passa_alta(est, 900) * 0.9)


def grilos(dur, vel=0.12, quantos=5):
    n = int(dur * SR); t = np.arange(n) / SR; L = np.zeros(n); R = np.zeros(n)
    for k in range(quantos):
        f = rng.uniform(4200, 5600); per = rng.uniform(0.45, 0.9); fase = rng.uniform(0, per)
        trem = ((t + fase) % per) < 0.12
        pulso = (np.sin(2 * np.pi * 30 * t) > 0) & trem
        x = np.sin(2 * np.pi * f * t) * passa_baixa(pulso.astype(float), 200) * rng.uniform(0.4, 1)
        p = rng.uniform(0.1, 0.9); L += x * (1 - p); R += x * p
    return vel * np.stack([L, R])


def vento(dur, vel=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    x = passa_banda(rng.standard_normal(n), 180, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 1) * np.sin(2 * np.pi * 0.07 * t))
    return vel * x / (np.abs(x).max() + 1e-9)


def tecido(dur=0.35, vel=0.3):
    n = int(dur * SR); x = passa_banda(rng.standard_normal(n), 1200, 5000)
    e = np.abs(passa_baixa(rng.standard_normal(n), 25)); e = e / (e.max() + 1e-9) * np.sin(np.pi * np.arange(n) / n)
    return vel * x * e


def passo(vel=0.3):
    n = int(0.2 * SR); t = np.arange(n) / SR
    return vel * (np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.04) + 0.5 * passa_banda(rng.standard_normal(n), 800, 3000) * np.exp(-t / 0.03))


def reverb(x, dur=1.4, mix=0.25, brilho=3500):
    n = int(dur * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (dur / 5)); ir = passa_baixa(ir, brilho); ir /= np.sqrt(np.sum(ir ** 2))
    molhado = signal.fftconvolve(x, ir)[:len(x)]
    return (1 - mix) * x + mix * molhado


def colocar(buf, som, t, ganho=1.0, pan=0.0):
    """mistura `som` (mono ou estéreo) em `buf` (2 x n) no tempo t (s), com pan -1..1"""
    i = int(t * SR)
    if i >= buf.shape[1]: return
    if som.ndim == 1:
        a = np.sqrt((1 - pan) / 2); b = np.sqrt((1 + pan) / 2); som = np.stack([som * a, som * b])
    m = min(som.shape[1], buf.shape[1] - i); buf[:, i:i + m] += ganho * som[:, :m]
