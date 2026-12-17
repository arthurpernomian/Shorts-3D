"""Batida e drop de uma música: PYTHON_DO_BLENDER batida.py arquivo.f32 (mono, 22050 Hz, float32)."""
import numpy as np, sys
SR, HOP, N = 22050, 220, 1024; x = np.fromfile(sys.argv[1], np.float32); n = (len(x) - N) // HOP; w = np.hanning(N); S = np.empty((n, N // 2 + 1), np.float32)
for i in range(n): S[i] = np.abs(np.fft.rfft(x[i * HOP:i * HOP + N] * w))
f = np.fft.rfftfreq(N, 1 / SR); t = (np.arange(n) * HOP + N / 2) / SR; D = np.maximum(0, np.diff(np.log1p(20 * S), axis=0, prepend=np.log1p(20 * S[:1]))); on = D.sum(1); gr = D[:, f < 150].sum(1); fps = SR / HOP
def tempo(o):
    o = o - o.mean(); a = np.fft.irfft(np.abs(np.fft.rfft(o, 2 * len(o))) ** 2)[:len(o)]; b = np.arange(60, 180, .05); L = 60 * fps / b
    sc = sum(np.interp(k * L, np.arange(len(a)), a) / k ** .5 for k in (1, 2, 4, 8)) ; j = np.argsort(-sc); r = []
    for k in j:
        if all(abs(b[k] - q) > 3 for q, _ in r): r.append((round(float(b[k]), 2), round(float(sc[k] / sc.max()), 3)))
        if len(r) == 5: break
    return r
print('BPM todo:', tempo(on)); print('BPM grave:', tempo(gr))
rms = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6); low = lambda a, b: 10 * np.log10((S[(t >= a) & (t < b)][:, f < 120] ** 2).mean() + 1e-6)
T = len(x) / SR; print('seg: volume dB / grave dB'); print(' '.join(f'{s}:{rms(s, s + 1):.0f}/{low(s, s + 1):.0f}' for s in range(int(T))))
e = np.array([low(s / 10, s / 10 + 1) - low(max(0, s / 10 - 1), s / 10) if s > 10 else 0 for s in range(int(T * 10) - 11)]); j = []
for k in np.argsort(-e):
    if all(abs(k - q) > 20 for q in j): j.append(k)
    if len(j) == 6: break
print('saltos de grave (s, dB):', [(k / 10, round(float(e[k]), 1)) for k in j])
