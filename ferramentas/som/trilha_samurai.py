# Trilha e efeitos próprios para os frames 0-468 do vídeo do samurai, no mesmo eixo de tempo do original.
# A estrutura (andamento, escala, troca de harmonia, frames dos acentos e dos efeitos) vem da desmontagem
# frame a frame do áudio original (_trab/dados/samurai_audio_frames.json); as notas e os sons são próprios.
# Uso: python3 trilha_samurai.py VOZ.wav SAIDA_DIR
import sys, os, json
import numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, os.path.dirname(__file__))
from sintese import *

FPS = 30.0
DUR = 469 / FPS
fr = lambda f: f / FPS
voz_wav, saida = sys.argv[1], sys.argv[2]
os.makedirs(saida, exist_ok=True)
N = int(DUR * SR)

# ---------------- música ----------------
# grade de tempos medida no original: 92 BPM, primeira batida no frame 2 (19,57 frames por batida)
BAT = 30 * 60 / 92.0
bat = lambda b: 2 + b * BAT
# melodia própria na escala "in" de lá (A Bb D E F); na tenda, cor de dominante (E, G#, B); na bronca, Bb
MEL = ['A4', 'E5', 'D5', 'C5', 'A4', None, 'D5', 'E5',       # 0-7   (frames 2-139)  apresentação
       'A5', 'F5', 'E5', 'D5',                                # 8-11  (158-217)       o voo sobre o exército
       'E5', 'B4', 'G#4', 'B4',                               # 12-15 (237-296)       ele mostra a bomba
       'A4', 'C5', 'Bb4', 'A4',                               # 16-19 (315-374)       o capitão devolve
       'Bb4', 'F5', 'E5', 'D5', 'A4']                         # 20-24 (393-472)       bronca
BX = ['A2', 'A2', 'D2', 'A2', 'A2', 'A2', 'D2', 'E2',
      'F2', 'F2', 'D2', 'D2',
      'E2', 'E2', 'E2', 'E2',
      'A2', 'A2', 'Bb2', 'A2',
      'Bb1', 'Bb1', 'E2', 'D2', 'A2']
mus = np.zeros((2, N))
for b, (m, bx) in enumerate(zip(MEL, BX)):
    t = fr(bat(b))
    if t >= DUR: break
    if m: colocar(mus, koto(m, 1.8, 0.55), t, pan=0.25)
    colocar(mus, baixo(bx, 0.9, 0.7), t, pan=-0.15)
    # contratempo leve de shime a partir do voo
    if 8 <= b: colocar(mus, shime(0.12), fr(bat(b + 0.5)), pan=0.4)
# flauta longa no voo e na tenda (cor)
colocar(mus, sopro('E5', 3.2, 0.18), fr(150), pan=-0.3)
colocar(mus, sopro('A4', 2.6, 0.15), fr(300), pan=-0.3)
# acentos de taiko nos frames medidos no original ("they attack at sunrise")
for f, v in [(224, 0.9), (229, 0.6), (237, 0.9), (240, 0.7)]: colocar(mus, taiko(v), fr(f), pan=0.0)
mus[0] = reverb(mus[0], 1.6, 0.22); mus[1] = reverb(mus[1], 1.6, 0.22)

# ---------------- efeitos ----------------
fx = np.zeros((2, N))
# ambientes
amb = np.zeros((2, N))
colocar(amb, grilos(fr(265) + 0.3, 0.05), 0)
colocar(amb, vento(fr(265), 0.10), 0, pan=-0.2)
colocar(amb, fogueira(fr(120 - 25), 0.35), fr(25), pan=0.1)                 # fogueira do acampamento
sala = passa_baixa(ruido_marrom(int(fr(469 - 265) * SR)), 300) * 0.05       # tom de sala da tenda
colocar(amb, sala, fr(265)); colocar(amb, fogueira(fr(469 - 265), 0.12), fr(265), pan=-0.5)  # braseiro
# fade de troca de ambiente na fusão 265-272
k0, k1 = int(fr(265) * SR), int(fr(273) * SR)
# cena 1: balanço, soltura, bomba rolando
colocar(fx, whoosh(0.35, 700, 2500, 0.35), fr(5), pan=-0.3)
colocar(fx, baque(0.45, 85), fr(14), pan=0.1)
colocar(fx, rolamento(fr(10), 0.5), fr(14), pan=0.4)
# corte seco no frame 25: impacto grave + varredura (como o acento medido no original, frames 25-32)
colocar(fx, impacto(0.9, 50, 0.7), fr(25)); colocar(fx, whoosh(0.5, 3000, 300, 0.4, 0.8), fr(23))
# bomba rolando pela estrada até a fogueira (25-104), mais forte perto da câmera
taxa = np.clip(1 - np.arange(int(fr(80) * SR)) / (fr(80) * SR), 0.15, 1) ** 0.8
colocar(fx, rolamento(fr(80), 0.65, taxa), fr(25), pan=0.15)
colocar(fx, baque(0.3, 120), fr(46), pan=0.2)          # pulo na estrada (frames 45-48 no original)
colocar(fx, madeira(0.3, 520), fr(88), pan=0.25)       # bate numa pedra (frame 88 no original)
colocar(fx, baque(0.35, 100), fr(104), pan=0.25)       # para perto do fogo
# guindaste e voo (119-218)
colocar(fx, whoosh(1.0, 400, 3500, 0.5), fr(117))
colocar(fx, whoosh(2.6, 900, 250, 0.35, 0.9), fr(138), pan=-0.2)
colocar(fx, whoosh(0.7, 500, 2200, 0.35), fr(183), pan=0.3)
colocar(fx, whoosh(0.6, 2000, 400, 0.25), fr(205))
# a bomba sobe e eclipsa a lua (238-247): brilho subindo + sino
riser = whoosh(0.35, 1500, 6000, 0.2, 0.4) + sum(np.sin(2 * np.pi * f * np.arange(int(0.35 * SR)) / SR) for f in (1760, 2217)) * 0.03
colocar(fx, riser, fr(238), pan=0.3); colocar(fx, reverb(sino(1320, 2.5, 0.22), 2.0, 0.4), fr(247), pan=0.3)
# fusão para a tenda
colocar(fx, whoosh(0.4, 1200, 500, 0.15), fr(264))
# tenda: entrega da bomba, exame, arremesso, pegada
colocar(fx, tecido(0.4, 0.25), fr(296), pan=-0.2)
colocar(fx, baque(0.4, 110), fr(313), pan=0.2)          # bomba nas mãos do capitão (acento no frame 315)
colocar(fx, tecido(0.3, 0.18), fr(316), pan=0.25)
colocar(fx, madeira(0.15, 1500), fr(322), pan=0.2); colocar(fx, madeira(0.15, 1500), fr(326), pan=0.2)  # bate na bomba com o dedo
colocar(fx, tecido(0.3, 0.25), fr(354), pan=0.25)
colocar(fx, whoosh(0.5, 600, 2400, 0.45), fr(357), pan=0.0)
colocar(fx, impacto(0.75, 70, 0.35), fr(372), pan=-0.2)   # pega (acento grave no frame 372 do original)
colocar(fx, madeira(0.4, 420), fr(372), pan=-0.2)
colocar(fx, plip(0.3), fr(375), pan=0.3)                  # gota de suor
colocar(fx, plip(0.25), fr(406), pan=-0.3)
# "explode?" (acento no original em 420-425) e o grito "Get out" (440)
colocar(fx, taiko(0.6, 1.2), fr(420)); colocar(fx, impacto(0.5, 60, 0.4), fr(440))
for f in range(440, 469, 4): colocar(fx, tecido(0.08, 0.06), fr(f), pan=0.3)   # chacoalha o punho
for f in range(457, 469, 7): colocar(fx, passo(0.25), fr(f), pan=-0.3)          # passos para a saída

# ---------------- voz e mixagem ----------------
voz, sr_v = sf.read(voz_wav)
if voz.ndim == 1: voz = np.stack([voz, voz], 1)
voz = signal.resample_poly(voz, SR, sr_v, axis=0).T[:, :N]
voz = np.pad(voz, ((0, 0), (0, max(0, N - voz.shape[1]))))
# envelope da voz para abaixar a música por baixo da fala (cerca de -9 dB)
ev = np.sqrt(np.maximum(passa_baixa(np.mean(voz, 0) ** 2, 6), 0)); ev = np.clip(ev / (np.percentile(ev, 90) + 1e-9), 0, 1)
duck = 1 - 0.65 * passa_baixa(ev, 3)
# níveis medidos no original (frames 0-468): voz -13,6 LUFS; fundo (música + efeitos) -34 LUFS, ~20 dB abaixo
import pyloudnorm as pyln
med = pyln.Meter(SR)
def a_lufs(x, alvo): return x * 10 ** ((alvo - med.integrated_loudness(x.T)) / 20)
norm = lambda x: x / (np.abs(x).max() + 1e-9)
SEM_VOZ = np.abs(voz).max() < 1e-6      # sem narração (voz paga não autorizada): fundo sobe ~20 dB, mantendo o equilíbrio
voz_n = voz * 0 if SEM_VOZ else a_lufs(voz, -13.6)
if SEM_VOZ: duck = np.ones_like(duck)
mus_n = a_lufs(mus, -37.0) * duck
fx_n = a_lufs(fx, -36.0); amb_n = a_lufs(amb, -42.0)
mix = voz_n + mus_n + fx_n + amb_n
if SEM_VOZ: mix = a_lufs(mix, -16.0)
pico = np.abs(mix).max(); mix = mix / max(1.0, pico / 0.89)
print('LUFS mix', round(med.integrated_loudness(mix.T), 1), 'pico', round(20 * np.log10(np.abs(mix).max()), 1))
sf.write(os.path.join(saida, 'mix.wav'), mix.T, SR)
sf.write(os.path.join(saida, 'musica.wav'), (norm(mus) * 0.8).T, SR)
sf.write(os.path.join(saida, 'efeitos.wav'), (norm(fx + amb * 0.5) * 0.8).T, SR)
print('ok', mix.shape, DUR)
