# Desmontagem do áudio frame a frame (30 fps): nível de cada faixa separada (voz, bateria, baixo, outros),
# eventos (ataques) por faixa com frame de início e fim, andamento e tom da música.
# Uso: python3 audio_frames.py PASTA_STEMS SAIDA.json [fps]
import sys, json, numpy as np, librosa
pasta, saida = sys.argv[1], sys.argv[2]; fps = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
sr = 44100; hop = int(sr / fps)
stems = {k: librosa.load(f'{pasta}/{k}.wav', sr=sr, mono=True)[0] for k in ('vocals', 'drums', 'bass', 'other')}
n = min(len(v) for v in stems.values()) // hop
db = lambda x: float(20 * np.log10(max(x, 1e-6)))
frames = []
for i in range(n):
    q = {k: v[i * hop:(i + 1) * hop] for k, v in stems.items()}
    row = {'f': i}
    for k, x in q.items(): row[k] = round(db(np.sqrt(np.mean(x ** 2))), 1)
    mus = q['other'] + q['bass']
    if np.any(mus):
        S = np.abs(np.fft.rfft(mus * np.hanning(len(mus)))); fr = np.fft.rfftfreq(len(mus), 1 / sr)
        row['centro_hz'] = int(np.sum(S * fr) / (np.sum(S) + 1e-9))
    frames.append(row)
# eventos por faixa: ataques detectados com fim quando o nível cai 12 dB abaixo do pico
eventos = {}
for k, v in stems.items():
    on = librosa.onset.onset_detect(y=v, sr=sr, hop_length=256, backtrack=True, units='samples', delta=0.08)
    lst = []
    for s in on:
        f0 = int(s / hop); pico = max(frames[j][k] for j in range(f0, min(f0 + 6, n)))
        if pico < -45: continue
        f1 = f0
        while f1 + 1 < n and frames[f1 + 1][k] > pico - 12: f1 += 1
        lst.append({'ini': f0, 'fim': f1, 'pico_db': pico})
    eventos[k] = lst
mus = stems['other'] + stems['bass'] + stems['drums']
tempo, beats = librosa.beat.beat_track(y=mus, sr=sr, hop_length=512)
beats_f = [round(float(b) * 512 / sr * fps, 1) for b in beats]
chroma = librosa.feature.chroma_cqt(y=stems['other'] + stems['bass'], sr=sr).mean(axis=1)
notas = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
ordem = [notas[i] for i in np.argsort(chroma)[::-1]]
maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
sc = [(np.corrcoef(np.roll(maj, i), chroma)[0, 1], notas[i] + ' maior') for i in range(12)] + [(np.corrcoef(np.roll(mnr, i), chroma)[0, 1], notas[i] + ' menor') for i in range(12)]
tom = max(sc)[1]
json.dump({'fps': fps, 'frames': frames, 'eventos': eventos, 'andamento_bpm': float(np.atleast_1d(tempo)[0]), 'batidas_frame': beats_f,
           'tom_estimado': tom, 'notas_mais_presentes': ordem[:7]}, open(saida, 'w'))
print('bpm', np.atleast_1d(tempo)[0], 'tom', tom, 'notas', ordem[:7])
for k, l in eventos.items(): print(k, len(l), [(e['ini'], e['fim'], e['pico_db']) for e in l][:40])
