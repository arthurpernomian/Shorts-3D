"""Prepara as imagens do cachorro-quente para a recriação dos 15 s do Rick (spike effect):
- recorta o boneco (SAM) e gera o fundo limpo atrás dele (LaMa), para o corpo poder se mexer;
- apaga os traços do rosto (olhos, sobrancelhas, boca) com LaMa, para o rosto ser redesenhado frame a frame.
Saída: _trab/rick15/<IMG>_boneco.png (máscara), _fundo.png, _semrosto.png."""
import numpy as np, cv2, torch, sys
from PIL import Image
from transformers import SamModel, SamProcessor
sys.path.insert(0, "ferramentas")
from acoes import lama
m = SamModel.from_pretrained("facebook/sam-vit-large").eval(); proc = SamProcessor.from_pretrained("facebook/sam-vit-large")
D = "entrega/cachorro_quente/chatgpt/"; O = "_trab/rick15/"

def sam(img, box, pts=None, labels=None):
    kw = dict(input_boxes=[[box]])
    if pts: kw.update(input_points=[[pts]], input_labels=[[labels]])
    inp = proc(Image.fromarray(img[..., ::-1]), return_tensors="pt", **kw)
    with torch.no_grad(): o = m(**inp, multimask_output=True)
    mk = proc.image_processor.post_process_masks(o.pred_masks, inp["original_sizes"], inp["reshaped_input_sizes"])[0][0].numpy()
    return mk[int(np.argmax(o.iou_scores[0, 0].numpy()))]

# boneco: caixa, pontos +/-; rosto: retângulos onde os traços pretos são apagados; exclui: retângulos protegidos (bigode, mão)
CFG = {
    "H08": dict(box=[260, 240, 1015, 1030], pts=[[700, 700], [731, 930]], lab=[1, 0],
                rosto=[(440, 470, 960, 800), (530, 760, 640, 860)], exclui=[]),
    "H07": dict(box=[20, 370, 470, 1090], pts=[[300, 620]], lab=[1],
                rosto=[(165, 530, 450, 650), (300, 690, 420, 740)], exclui=[(175, 600, 455, 705)], forca=[(352, 588, 428, 642), (318, 676, 372, 700)]),
    "H03": dict(box=[150, 150, 1000, 1100], pts=[[600, 600]], lab=[1],
                rosto=[(260, 380, 830, 1000)], exclui=[]),
    "H15": dict(box=[120, 380, 480, 1060], pts=[[330, 660]], lab=[1],
                rosto=[(330, 570, 475, 668), (345, 712, 455, 780)], exclui=[(285, 650, 490, 724)]),
}
for k, c in CFG.items():
    if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
    img = cv2.imread(D + k + ".png")
    mk = sam(img, c["box"], c["pts"], c["lab"]).astype(np.uint8)
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cv2.imwrite(O + k + "_boneco.png", mk * 255)
    cv2.imwrite(O + k + "_fundo.png", lama(img, cv2.dilate(mk, np.ones((25, 25), np.uint8))))
    # traços do rosto: pixels escuros (preto/marrom-escuro) dentro dos retângulos do rosto, fora das áreas protegidas
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    esc = (hsv[..., 2] < 95).astype(np.uint8)
    # gota de suor azul (H03) também sai
    azul = ((hsv[..., 0] > 85) & (hsv[..., 0] < 125) & (hsv[..., 1] > 60)).astype(np.uint8)
    reg = np.zeros_like(esc)
    for (x0, y0, x1, y1) in c["rosto"]: reg[y0:y1, x0:x1] = 1
    # protege só o bigode (marrom saturado) dentro dos retângulos "exclui"; o preto dos olhos ali dentro sai
    marrom = ((hsv[..., 0] < 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 25)).astype(np.uint8)
    prot = np.zeros_like(esc)
    for (x0, y0, x1, y1) in c["exclui"]: reg[y0:y1, x0:x1] = 1; prot[y0:y1, x0:x1] = 1
    bigode = cv2.morphologyEx(marrom & prot, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    nb, lb_, stb, _ = cv2.connectedComponentsWithStats(bigode)
    bigode = (lb_ == 1 + int(np.argmax(stb[1:, 4]))).astype(np.uint8) if nb > 1 else bigode  # só o maior pedaço marrom = bigode
    bigode = cv2.dilate(bigode, np.ones((5, 5), np.uint8))
    verm = (((hsv[..., 0] < 10) | (hsv[..., 0] > 160)) & (hsv[..., 1] > 60)).astype(np.uint8)
    tr = (((esc | azul | verm) & reg) & (1 - bigode)).astype(np.uint8)
    for (x0, y0, x1, y1) in c.get("forca", []): tr[y0:y1, x0:x1] |= esc[y0:y1, x0:x1]
    tr = cv2.morphologyEx(tr, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    tr = cv2.dilate(tr, np.ones((9, 9), np.uint8)) & reg
    cv2.imwrite(O + k + "_tracos.png", tr * 255)
    cv2.imwrite(O + k + "_semrosto.png", lama(img, tr, pad=60))
    print(k, "boneco", int(mk.sum()), "traços", int(tr.sum()))
