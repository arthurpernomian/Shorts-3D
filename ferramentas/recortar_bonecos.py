# Recorta cada boneco com SAM (caixa + pontos do rig) e salva máscara por boneco + fundo sem bonecos.
# Rodar no venv com torch/transformers.  Uso: python recortar_bonecos.py rig.json pasta_imgs pasta_saida
import json, sys, os, numpy as np, torch, cv2
from PIL import Image
from transformers import SamModel, SamProcessor
RIG, IMGS, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
R = {k: v for k, v in json.load(open(RIG)).items() if not k.startswith("_")}
m = SamModel.from_pretrained("facebook/sam-vit-large").eval(); proc = SamProcessor.from_pretrained("facebook/sam-vit-large")
for nome, chars in R.items():
    im = Image.open(f"{IMGS}/{nome}.png").convert("RGB"); W, H = im.size
    emb_in = proc(im, return_tensors="pt")
    with torch.no_grad(): emb = m.get_image_embeddings(emb_in["pixel_values"])
    masks = []
    for c in chars:
        pts = c.get("pts", []) + c.get("neg", []); lab = [1] * len(c.get("pts", [])) + [0] * len(c.get("neg", []))
        inp = proc(im, input_boxes=[[c["box"]]], input_points=[[pts]], input_labels=[[lab]], return_tensors="pt")
        with torch.no_grad():
            o = m(image_embeddings=emb, input_boxes=inp["input_boxes"], input_points=inp["input_points"],
                  input_labels=inp["input_labels"], multimask_output=True)
        mk = proc.image_processor.post_process_masks(o.pred_masks, inp["original_sizes"], inp["reshaped_input_sizes"])[0][0].numpy()
        sc = o.iou_scores[0, 0].numpy()
        # escolhe a máscara de maior nota que cobre os pontos positivos
        best = max(range(3), key=lambda i: sc[i] + sum(mk[i][int(y), int(x)] for x, y in c.get("pts", []) if 0 <= y < H and 0 <= x < W))
        masks.append(mk[best].astype(np.uint8))
    # quem está na frente (ordem do rig) fica com o pixel disputado
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)): masks[i][masks[j] > 0] = 0
    for i, mk in enumerate(masks):
        cv2.imwrite(f"{OUT}/{nome}_m{i}.png", mk * 255)
    uni = np.max(masks, axis=0) if masks else np.zeros((H, W), np.uint8)
    img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    fundo = cv2.inpaint(img, cv2.dilate(uni * 255, np.ones((15, 15), np.uint8)), 9, cv2.INPAINT_TELEA)
    cv2.imwrite(f"{OUT}/{nome}_fundo.png", fundo)
    print(nome, [int(mk.sum()) for mk in masks], flush=True)
