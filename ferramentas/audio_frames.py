# Desmonta o áudio frame a frame (1 linha por frame de vídeo, 29,97/30 fps).
# Uso: python3 audio_frames.py video.mp4 stt.json saida.json [stems_dir]
# Mede por frame: nível RMS (dBFS), graves (<150 Hz), médios (150 Hz–4 kHz), agudos (>4 kHz),
# centróide espectral, força de ataque (onset), se há palavra falada naquele frame e,
# se houver stems (demucs), o nível de voz / música(other+bass) / percussão(drums) separados.
import json, sys, subprocess, numpy as np, librosa, os

VID, STT, OUT = sys.argv[1:4]
STEMS = sys.argv[4] if len(sys.argv) > 4 else None
fps_s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", VID], capture_output=True, text=True).stdout.strip()
a, b = fps_s.split("/"); FPS = float(a) / float(b)
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VID, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
y = np.frombuffer(raw, np.float32).copy()
hop = SR / FPS
nf = int(len(y) / hop)
words = json.load(open(STT))["words"]
words = [w for w in words if w.get("type", "word") == "word"]

def db(x): return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9))

N_FFT = 4096
S = np.abs(librosa.stft(y, n_fft=N_FFT, hop_length=int(hop), center=True)) ** 2
freqs = librosa.fft_frequencies(sr=SR, n_fft=N_FFT)
lo, mid, hi = freqs < 150, (freqs >= 150) & (freqs < 4000), freqs >= 4000
cent = librosa.feature.spectral_centroid(S=np.sqrt(S), sr=SR)[0]
onset = librosa.onset.onset_strength(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S, sr=SR)), sr=SR)
flat = librosa.feature.spectral_flatness(S=np.sqrt(S))[0]

stems = {}
if STEMS:
    for name in ["vocals", "drums", "bass", "other"]:
        p = os.path.join(STEMS, name + ".wav")
        if os.path.exists(p):
            s, _ = librosa.load(p, sr=SR, mono=True)
            stems[name] = s

rows = []
for i in range(nf):
    t0, t1 = i / FPS, (i + 1) / FPS
    seg = y[int(i * hop):int((i + 1) * hop)]
    j = min(i, S.shape[1] - 1)
    tot = S[:, j].sum() + 1e-12
    fala = any(w["start"] < t1 and w["end"] > t0 for w in words)
    r = {"f": i, "t": round(t0, 3), "rms_db": round(db(seg), 1),
         "graves_pct": round(100 * S[lo, j].sum() / tot, 1), "medios_pct": round(100 * S[mid, j].sum() / tot, 1),
         "agudos_pct": round(100 * S[hi, j].sum() / tot, 1), "centroide_hz": int(cent[j]),
         "planura": round(float(flat[j]), 3), "ataque": round(float(onset[min(j, len(onset) - 1)]), 2), "fala": fala}
    for name, s in stems.items():
        r[name + "_db"] = round(db(s[int(i * hop):int((i + 1) * hop)]), 1)
    rows.append(r)
json.dump({"video": os.path.basename(VID), "fps": FPS, "frames": rows}, open(OUT, "w"), default=float)
print(OUT, nf, "frames de áudio")
