# Corte seco por diferença de histograma HSV entre frames consecutivos. Uso: python cortes.py PASTA_FRAMES SAIDA.json
import sys, json, glob, cv2, numpy as np
fs = sorted(glob.glob(sys.argv[1] + "/*.jpg")); prev = None; d = []
for f in fs:
    im = cv2.cvtColor(cv2.resize(cv2.imread(f), (270, 480)), cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([im], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
    d.append(0.0 if prev is None else float(cv2.compareHist(prev, h, cv2.HISTCMP_BHATTACHARYYA))); prev = h
d = np.array(d); med = np.median(d)
cortes = [int(i) for i in range(1, len(d)) if d[i] > max(0.35, med * 6) and d[i] >= d[max(0, i - 2):i + 3].max()]
planos = [[a, b] for a, b in zip([0] + cortes, cortes + [len(fs)])]
json.dump(planos, open(sys.argv[2], "w")); print(len(planos), "planos", cortes)
