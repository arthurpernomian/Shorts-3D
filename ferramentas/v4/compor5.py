# Composição dos planos 5 e 6 (frames 266–468, tenda do capitão): céu e montanhas 2D pela abertura do fundo (girando com a
# câmera 3D), render do Blender, herói e capitão nas trilhas medidas, fusão com a muralha em 266–273, legenda.
# Uso: python3 ferramentas/v4/compor5.py RENDER_DIR SAIDA_DIR [f0 f1]
import cv2, numpy as np, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import compor2 as K
import atores

K.CAM = json.load(open(f'{K.RAIZ}/desmontagens/dados/samurai_camera5.json'))
FUSAO = (266, 274)
GANHO_TOPO = {}

def ganhos_topo(rdir, f0, f1):
    """Ganho próprio da metade de cima (lona do teto): topo do original ÷ topo do render, suavizado."""
    fs = [f for f in range(f0, f1 + 1) if os.path.exists(f'{rdir}/{f:05d}.png')]; g = []
    for f in fs:
        r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED); hh = r.shape[0]
        meu = r[:int(hh * 350 / K.H), :, :3].reshape(-1, 3).astype(np.float32).mean(0) + 1
        g.append(np.clip(np.array(K.COR[str(f)]['topo']) / meu, 0.4, 2.5))
    g = np.array(g)
    for i, f in enumerate(fs): GANHO_TOPO[f] = g[max(0, i - 4):i + 5].mean(0)          # fusão da muralha para a tenda, medida no original

def frame(rdir, sdir, f):
    r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (K.W, K.H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    gb = K.GANHO.get(f, np.ones(3)); gt = GANHO_TOPO.get(f, gb)
    w = np.clip((np.arange(K.H, dtype=np.float32) - 350) / 1150, 0, 1)[:, None, None]   # topo → baixo
    g = gt[None, None, :] * (1 - w) + gb[None, None, :] * w
    fr = K.ceu(f) * K.CEU_G
    a = r[..., 3:4] / 255; fr = fr * (1 - a) + r[..., :3] * g * a
    if f <= 372: atores.desenha(fr, [('heroi_tenda', True), ('capitao_tenda', False)], f)
    else: atores.desenha(fr, [('capitao_final', False), ('heroi_final', True)], f)
    if FUSAO[0] <= f < FUSAO[1] and os.path.exists(f'{sdir}/00265.jpg'):
        w = (f - FUSAO[0] + 1) / (FUSAO[1] - FUSAO[0] + 1); fr = cv2.imread(f'{sdir}/00265.jpg').astype(np.float32) * (1 - w) + fr * w
    return K.legenda(np.clip(fr, 0, 255).astype(np.uint8), f)

if __name__ == '__main__':
    rdir, sdir = sys.argv[1], sys.argv[2]; os.makedirs(sdir, exist_ok=True)
    f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (266, 468)
    K.calcula_ganhos(rdir, f0 - 4, f1 + 4); ganhos_topo(rdir, f0 - 4, f1 + 4)
    for f in range(f0, f1 + 1):
        if os.path.exists(f'{rdir}/{f:05d}.png'): cv2.imwrite(f'{sdir}/{f:05d}.jpg', frame(rdir, sdir, f), [cv2.IMWRITE_JPEG_QUALITY, 93])
