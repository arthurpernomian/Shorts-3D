"""Máscaras SAM das imagens E1 (5 soldados) e E4 (prisioneiro + poste) e fundos limpos com LaMa."""
import numpy as np, cv2, torch, json, sys
from PIL import Image
from transformers import SamModel, SamProcessor
sys.path.insert(0, "ferramentas")
from acoes import lama
m = SamModel.from_pretrained("facebook/sam-vit-large").eval(); proc = SamProcessor.from_pretrained("facebook/sam-vit-large")
D = "entrega/pelotao/chatgpt/exato/"; O = "_trab/exato/"

def sam(img, box, pts=None, labels=None):
    kw = dict(input_boxes=[[box]])
    if pts: kw.update(input_points=[[pts]], input_labels=[[labels]])
    inp = proc(Image.fromarray(img[..., ::-1]), return_tensors="pt", **kw)
    with torch.no_grad(): o = m(**inp, multimask_output=True)
    mk = proc.image_processor.post_process_masks(o.pred_masks, inp["original_sizes"], inp["reshaped_input_sizes"])[0][0].numpy()
    sc = o.iou_scores[0, 0].numpy(); k = int(np.argmax(sc + mk.reshape(3, -1).mean(1) * 0.0))
    return mk[k]

E1 = cv2.imread(D + "E1_fila_sem_bracos_sem_rifles.png")
caixas = [[165, 85, 478, 948], [520, 168, 768, 848], [805, 245, 1000, 792], [1035, 300, 1192, 742], [1220, 338, 1356, 712]]
todas = np.zeros(E1.shape[:2], bool)
for i, b in enumerate(caixas):
    mk = sam(E1, b)
    # pernas finas: pixels escuros dentro da caixa, abaixo do corpo
    x0, y0, x1, y1 = b
    esc = (E1.max(2) < 80); faixa = np.zeros_like(mk); faixa[y0:y1 + 4, x0:x1] = True
    ys = np.where(mk.any(1))[0]; corpo_baixo = ys.max() if len(ys) else y0
    pernas = esc & faixa; pernas[:int(y0 + (y1 - y0) * 0.6)] = False
    mk = mk | pernas
    mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    cv2.imwrite(O + f"E1_s{i+1}.png", mk.astype(np.uint8) * 255); todas |= mk
    print("soldado", i + 1, mk.sum())
dil = cv2.dilate(todas.astype(np.uint8), np.ones((15, 15), np.uint8))
cv2.imwrite(O + "E1_fundo.png", lama(E1, dil))

E4 = cv2.imread(D + "E4_prisioneiro_no_poste.png")
mk = sam(E4, [270, 0, 590, 1235])
cv2.imwrite(O + "E4_prisioneiro.png", mk.astype(np.uint8) * 255); print("prisioneiro", mk.sum())
dil = cv2.dilate(mk.astype(np.uint8), np.ones((21, 21), np.uint8))
cv2.imwrite(O + "E4_fundo.png", lama(E4, dil))
