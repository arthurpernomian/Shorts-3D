"""Trilhas de cabeça por personagem (frame a frame) para a recriação dos frames 0-468 do Samurai.
Entrada: dados/samurai_cabecas.json (detecção automática; cx, cy em px 1080x1920, tamanho em px de 540x960).
Saída: dados/samurai_trilhas.json -> {personagem: {frame: [cx, cy, diametro_px]}}."""
import json, numpy as np
D = {int(k): v for k, v in json.load(open('_trab/dados/samurai_cabecas.json')).items()}
def pick(a, b, rule):
    out = {}
    for f in range(a, b + 1):
        c = [h for h in D.get(f, []) if rule(h)]
        if c:
            h = max(c, key=lambda h: h[2]); out[f] = [h[0], h[1], h[2] * 2]
    return out
def fill(tr, a, b, manual=None):
    if manual: tr.update({k: list(v) for k, v in manual.items()})
    ks = sorted(tr)
    full = {}
    for f in range(a, b + 1):
        if f in tr: full[f] = tr[f]; continue
        lo = [k for k in ks if k < f]; hi = [k for k in ks if k > f]
        if lo and hi:
            k0, k1 = lo[-1], hi[0]; t = (f - k0) / (k1 - k0)
            full[f] = [tr[k0][j] + (tr[k1][j] - tr[k0][j]) * t for j in range(3)]
        else:
            full[f] = tr[lo[-1] if lo else hi[0]]
    # suavização leve (média móvel de 3 frames), preservando extremos
    arr = np.array([full[f] for f in range(a, b + 1)], float)
    sm = arr.copy(); sm[1:-1] = (arr[:-2] + arr[1:-1] + arr[2:]) / 3
    return {f: [round(x, 1) for x in sm[f - a]] for f in range(a, b + 1)}
T = {}
T['heroi_p1'] = fill(pick(0, 24, lambda h: h[2] > 100), 0, 24)
T['heroi_muralha'] = fill(pick(199, 265, lambda h: h[2] > 120), 199, 265)
T['heroi_tenda'] = fill(pick(272, 372, lambda h: h[0] < 560 and h[2] > 80), 266, 372)
T['capitao_tenda'] = fill(pick(278, 372, lambda h: h[0] > 560 and h[2] > 100), 276, 372,
                          {276: [1100, 640, 290]})
cap7 = pick(373, 468, lambda h: h[0] > 560 and h[2] > 120)
T['capitao_final'] = fill(cap7, 373, 468)
her7 = pick(405, 468, lambda h: h[0] < 560 and h[2] > 80)
her7 = {f: v for f, v in her7.items() if not 440 <= f <= 457}
T['heroi_final'] = fill(her7, 373, 468, {373: [470, 970, 352], 390: [402, 984, 382], 404: [246, 940, 411],
                                          444: [267, 793, 294], 452: [347, 852, 294]})
json.dump(T, open('_trab/dados/samurai_trilhas.json', 'w'))
for k, v in T.items():
    fs = sorted(v); print(k, fs[0], fs[-1], v[fs[0]], v[fs[len(fs) // 2]], v[fs[-1]])
