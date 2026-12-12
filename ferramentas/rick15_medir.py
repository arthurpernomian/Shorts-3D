# Mede no Rick (spike effect, f0–449), frame a frame: câmera (camadas.json), cabeça do boneco principal de cada plano
# (rastreio CSRT a partir de uma caixa inicial vista à mão) e o estado do rosto (olho aberto/fechado, boca aberta).
import json, cv2, numpy as np
R = "/home/user/Shorts-3D"
F = R + "/_trab/frames/rick_spike_effect/%05d.jpg"
# plano: (f0, f1, frame da caixa inicial, caixa x0,y0,x1,y1 na resolução cheia)
PLANOS = {
    "P2": (28, 65, 28, (450, 570, 830, 950)),
    "P4": (206, 280, 240, (610, 950, 735, 1075)),
    "P5": (281, 319, 281, (130, 650, 510, 1040)),
    "P6": (321, 379, 321, (225, 825, 415, 1015)),
    "P7": (383, 449, 383, (465, 850, 590, 970)),
}
def rastreia(f0, f1, fi, box):
    out = {}
    for passo, rng in ((1, range(fi, f1 + 1)), (-1, range(fi, f0 - 1, -1))):
        tr = cv2.TrackerCSRT_create(); im = cv2.imread(F % (fi + 1))
        x0, y0, x1, y1 = box; tr.init(im, (x0, y0, x1 - x0, y1 - y0))
        for f in rng:
            if f == fi: out[f] = [x0, y0, x1 - x0, y1 - y0]; continue
            ok, b = tr.update(cv2.imread(F % (f + 1)))
            out[f] = [float(v) for v in b] if ok else out[f - passo]
    return out
def rosto(im, b):
    x, y, w, h = [int(v) for v in b]
    c = cv2.resize(im[max(y, 0):y + h, max(x, 0):x + w], (96, 96)); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
    esc = (g < 70).astype(np.float32)
    olhos = float(esc[28:55, 15:81].mean()); boca = float(esc[58:85, 25:71].mean())
    return olhos, boca, g
med = {"planos": {}}
for k, (f0, f1, fi, box) in PLANOS.items():
    tr = rastreia(f0, f1, fi, box); linhas = []; prev = None
    for f in range(f0, f1 + 1):
        im = cv2.imread(F % (f + 1)); o, b, g = rosto(im, tr[f])
        dif = 0.0 if prev is None else float(np.abs(g.astype(float) - prev).mean()); prev = g.astype(float)
        x, y, w, h = tr[f]
        linhas.append({"f": f, "cx": x + w / 2, "cy": y + h / 2, "r": (w + h) / 4, "olhos": o, "boca": b, "mudanca": dif})
    med["planos"][k] = linhas
    print(k, "ok", len(linhas))
cam = json.load(open(R + "/_trab/rick_spike_effect_camadas.json"))
med["camera"] = [c["fundo"] or {"dx": 0, "dy": 0, "escala": 1, "rot": 0, "inliers": 0} for c in cam[:450]]
json.dump(med, open(R + "/_trab/rick15/medidas.json", "w"))
