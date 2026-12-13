# Compara frames da recriação com o original lado a lado (pares ORIGINAL | RECRIAÇÃO), em uma folha.
# Uso: python3 ferramentas/v3/comparar.py SAIDA.jpg f1 f2 ...
import sys, os, cv2, numpy as np, importlib.util
spec = importlib.util.spec_from_file_location('c', 'ferramentas/v3/compor.py'); c = importlib.util.module_from_spec(spec)
sys.argv, args = ['x'], sys.argv[1:]; spec.loader.exec_module(c)
saida, fs = args[0], [int(x) for x in args[1:]]
cel = []
for f in fs:
    o = cv2.imread(f'_trab/frames/rick_samurai_thunder/{f:05d}.jpg'); r = c.frame(f)
    par = np.hstack([cv2.resize(o, (360, 640)), cv2.resize(r, (360, 640))])
    cv2.putText(par, str(f), (10, 40), 0, 1.2, (0, 255, 255), 3); cel.append(par)
lin = [np.hstack(cel[i:i + 3] + [np.zeros_like(cel[0])] * (3 - len(cel[i:i + 3]))) for i in range(0, len(cel), 3)]
cv2.imwrite(saida, np.vstack(lin), [cv2.IMWRITE_JPEG_QUALITY, 85])
