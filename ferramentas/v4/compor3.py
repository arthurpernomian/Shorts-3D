# Composição dos planos 3 e 4 (frames 128–265, grua + voo até a muralha): céu 2D girando com a câmera 3D, lua na trilha medida,
# render do Blender, fogueira e soldados do acampamento enquanto aparecem, herói subindo no quadro sobre a muralha (192–198).
# Uso: python3 ferramentas/v4/compor3.py RENDER_DIR SAIDA_DIR [f0 f1]
import cv2, numpy as np, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import compor2 as K
from boneco import Boneco, Camada, compor, desenha_bomba
import atores

C3 = json.load(open(f'{K.RAIZ}/desmontagens/dados/samurai_camera3.json'))
for k, v in K.CAM.items():            # estrutura do acampamento (fogueira, cabeças) continua a mesma do plano 2
    if k not in ('frames', 'vfov', 'fpx'): C3[k] = v
K.CAM = C3

# herói medido frame a frame no original (centro da cabeça x, y e diâmetro em px): sobe no quadro, desacelerando
HEROI = {192: (120, 1800, 420), 194: (210, 1440, 420), 196: (225, 1185, 430), 198: (285, 1035, 435)}

def heroi(fr, f):
    ks = sorted(HEROI)
    if f < ks[0]: return
    f2 = min(f, ks[-1]); a = max(k for k in ks if k <= f2); b = min(k for k in ks if k >= f2); t = 0 if a == b else (f2 - a) / (b - a)
    x, y, d = [u + (v - u) * t for u, v in zip(HEROI[a], HEROI[b])]
    bomba = (x + d * 0.62, y + d * 1.32)
    maos = [(bomba[0] - d * 0.18, bomba[1] - d * 0.12), (bomba[0] + d * 0.05, bomba[1] - d * 0.2)]
    pes = [(x - d * 0.2, y + d * 2.6), (x + d * 0.25, y + d * 2.6)]
    cm = Camada(); c = cm.c
    Boneco('heroi').desenha(c, (x, y), d, -6.0, maos, pes, 'frente', -0.35, dict(olhos='tedio', boca='o'), f,
                            lados_braco=(1, -1), lados_perna=(1, -1))
    desenha_bomba(c, bomba, d * 0.42, giro=0.0)
    compor(fr, cm, tom=(0.97, 0.96, 1.0))

def frame(rdir, f):
    r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (K.W, K.H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    gb = K.GANHO.get(f, np.ones(3))
    fr = K.ceu(f) * K.CEU_G; K.desenha_lua(fr, f)
    a = r[..., 3:4] / 255; fr = fr * (1 - a) + r[..., :3] * gb * a
    if f <= 146: K.chama(fr, f); K.soldados(fr, f, np.sqrt(gb))
    if f <= 198: heroi(fr, f)
    else: atores.desenha(fr, [('heroi_muralha', True)], f)      # plano 4: herói no adarve, trilha medida
    return K.legenda(np.clip(fr, 0, 255).astype(np.uint8), f)

if __name__ == '__main__':
    rdir, sdir = sys.argv[1], sys.argv[2]; os.makedirs(sdir, exist_ok=True)
    f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (128, 265)
    K.calcula_ganhos(rdir, f0 - 4, f1 + 4)
    for f in range(f0, f1 + 1):
        if os.path.exists(f'{rdir}/{f:05d}.png'): cv2.imwrite(f'{sdir}/{f:05d}.jpg', frame(rdir, f), [cv2.IMWRITE_JPEG_QUALITY, 93])
