# Compara trilhas candidatas com a trilha de fundo extraída (stems demucs) dos originais do Zack.
# Retrato de cada áudio: andamento, brilho (centróide), planura, densidade de ataques, peso dos graves,
# variação de volume e estabilidade tonal. Menor distância = mais parecida com a cama musical do Zack.
import sys, json, glob, os, numpy as np, librosa
SR = 22050
def retrato(y):
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=SR)[0])[0])
    if tempo > 140: tempo /= 2
    cent = np.median(librosa.feature.spectral_centroid(S=S, sr=SR))
    flat = np.median(librosa.feature.spectral_flatness(S=S))
    on = len(librosa.onset.onset_detect(y=y, sr=SR)) / (len(y) / SR)
    P = S ** 2; low = P[f < 150].sum() / P.sum()
    rms = librosa.feature.rms(S=S)[0]; dyn = np.std(20 * np.log10(rms + 1e-6))
    ch = librosa.feature.chroma_stft(S=S, sr=SR); ton = np.mean(ch.max(0) / (ch.sum(0) + 1e-9))
    return np.array([tempo / 20, np.log2(cent) * 2, flat * 40, on, low * 10, dyn / 2, ton * 10])
ref = []
for n, (a, b) in {"zack_blank_round": (13, 26), "zack_car_trunk": (0, 26), "zack_teenage_band": (0, 40)}.items():
    d = f"_trab/stems/htdemucs/{n}"
    y = sum(librosa.load(f"{d}/{s}.wav", sr=SR, offset=a, duration=b - a)[0] for s in ["other", "bass", "drums"])
    ref.append(retrato(y))
ref = np.array(ref); alvo = ref.mean(0); esc = ref.std(0) + 0.5
cat = json.load(open("_trab/biblioteca/catalogo_mixkit.json"))
res = []
for u, v in cat.items():
    if "/music/" not in u: continue
    p = "_trab/biblioteca/musica/" + u.split("/")[-1]
    if not os.path.exists(p): continue
    try: y = librosa.load(p, sr=SR, offset=8, duration=30)[0]
    except Exception: continue
    if len(y) < SR * 10: continue
    r = retrato(y); res.append((float(np.linalg.norm((r - alvo) / esc)), v["titulo"], u, r.round(2).tolist()))
res.sort()
print("alvo (Zack):", alvo.round(2).tolist())
for d, t, u, r in res[:20]: print(f"{d:5.2f}  {t:40s} {u.split('/')[-1]}  {r}")
json.dump(res, open("_trab/biblioteca/ranking_trilhas.json", "w"), ensure_ascii=False, indent=0)
