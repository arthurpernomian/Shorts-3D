# Composição do plano 1 (frames 0–24): céu da F1_morro + render do Blender + herói liso no esqueleto medido frame a frame.
# Uso: python3 ferramentas/v4/compor1.py RENDER_DIR SAIDA_DIR [f0 f1]
import cv2, numpy as np, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from boneco import Boneco, Camada, compor, desenha_bomba
import compor2 as K

RAIZ = K.RAIZ; W, H = K.W, K.H
CAM1 = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_camera1.json'))
ESQ = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_esqueleto.json'))['atores']['heroi_p1']
TRI = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_trilhas.json'))['heroi_p1']

def usa_plano1():
    """Troca a câmera e o céu do módulo de composição para os do plano 1."""
    K.CAM = CAM1; K.FPX = CAM1['fpx']
    im = cv2.imread(f'{RAIZ}/producoes/samurai15/imagens/F1_morro.png').astype(np.float32)
    ceu = im[:430, 560:]                                   # céu e montanhas à direita da árvore (horizonte ≈ y 410)
    ceu = K.suaviza_ceu(np.hstack([ceu[:, ::-1], ceu, ceu[:, ::-1]]))
    K._ceu.clear(); K._ceu.update(img=ceu, fx=1000.0, hz=410.0, cx=ceu.shape[1] / 2, topo=ceu[:40].reshape(-1, 3).mean(0))

def ponto(nome, f):
    v = ESQ.get(nome, {}).get(str(f)); return tuple(v) if v else None

def heroi(fr, f, gb):
    x, y, d = TRI[str(f)]; cab = (x, y)
    q = ponto('q', f); ang = math.degrees(math.atan2(-(q[0] - x), q[1] - y)) if q else 0.0
    maos = [ponto('mE', f), ponto('mD', f)]; pes = [ponto('pE', f), ponto('pD', f)]
    if None in maos: maos = None
    if None in pes: pes = None
    cm = Camada(); c = cm.c
    # sombra no chão
    if pes:
        sh = np.zeros((H, W), np.float32); cx = (pes[0][0] + pes[1][0]) / 2; cy = max(pes[0][1], pes[1][1]) + d * 0.04
        cv2.ellipse(sh, (int(cx), int(cy)), (int(d * 0.75), int(d * 0.12)), 0, 0, 360, 1.0, -1)
        fr *= 1 - cv2.GaussianBlur(sh, (0, 0), d * 0.08)[..., None] * 0.45
    b = ponto('b', f); bomba = None
    if b and f <= 13: bomba = (b, d * 0.42, 0.0)
    Boneco('heroi').desenha(c, cab, d, ang, maos, pes, 'frente', 0.3, dict(olhos='tedio', boca='linha'), f,
                            braco_atras=(False, True), lados_braco=(1, -1), lados_perna=(1, -1), bomba=bomba)
    if b and f > 13: desenha_bomba(c, b, d * 0.42, giro=(f - 13) * 30)
    compor(fr, cm, tom=(0.97, 0.96, 1.0))   # rosto branco como no original

LANTERNA = (-0.69 + 0.24, 2.22, 1.6)     # mesma posição da luz em cena1.py

def lanterna(fr, f):
    """Lanterna de papel amarela com gomos e brilho, na posição 3D projetada."""
    import skia
    from boneco import cor, cheio, tinta
    (x, y), z = K.proj(LANTERNA, f)
    if z < 0.2: return
    r = K.FPX * 0.1 / z
    g = np.zeros((H, W), np.float32); cv2.circle(g, (int(x), int(y)), int(r * 1.4), 1.0, -1)
    fr += cv2.GaussianBlur(g, (0, 0), r * 0.9)[..., None] * np.array([30, 120, 200], np.float32)
    cm = Camada(); c = cm.c
    c.drawLine(x, y - r * 1.25, x, y - r * 2.2, tinta(r * 0.06))
    ov = skia.Rect.MakeXYWH(x - r, y - r * 1.2, 2 * r, 2.4 * r)
    c.drawOval(ov, cheio(cor('#f2c25a'))); c.save(); c.clipRRect(skia.RRect.MakeOval(ov), True)
    for k in range(-3, 4): c.drawOval(skia.Rect.MakeXYWH(x - abs(k) * r * 0.32 - r * 0.02, y - r * 1.2, 2 * (abs(k) * r * 0.32) + r * 0.04, 2.4 * r), tinta(r * 0.05, cor('#b07a2a')))
    c.drawOval(skia.Rect.MakeXYWH(x - r * 0.45, y - r * 0.7, r * 0.9, r * 1.4), cheio(cor('#fff1b0', 170))); c.restore()
    c.drawRect(skia.Rect.MakeLTRB(x - r * 0.45, y - r * 1.3, x + r * 0.45, y - r * 1.1), cheio(cor('#3a2a1a')))
    c.drawRect(skia.Rect.MakeLTRB(x - r * 0.45, y + r * 1.1, x + r * 0.45, y + r * 1.3), cheio(cor('#3a2a1a')))
    compor(fr, cm)

def frame(rdir, f):
    r = cv2.imread(f'{rdir}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    r = cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    gb = K.GANHO.get(f, np.ones(3))
    fr = K.ceu(f) * K.CEU_G
    a = r[..., 3:4] / 255; fr = fr * (1 - a) + r[..., :3] * gb * a
    lanterna(fr, f); heroi(fr, f, np.sqrt(gb))
    return K.legenda(np.clip(fr, 0, 255).astype(np.uint8), f)

if __name__ == '__main__':
    rdir, sdir = sys.argv[1], sys.argv[2]; os.makedirs(sdir, exist_ok=True)
    f0, f1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 24)
    usa_plano1(); K.calcula_ganhos(rdir, f0, f1)
    for f in range(f0, f1 + 1):
        if os.path.exists(f'{rdir}/{f:05d}.png'): cv2.imwrite(f'{sdir}/{f:05d}.jpg', frame(rdir, f), [cv2.IMWRITE_JPEG_QUALITY, 92])
