# Recorta partes (rifle, braços) de cada boneco com SAM. Uso (venv): python partes_sam.py rig_acoes.json pasta_imgs saida
import json, sys, os, numpy as np, torch, cv2
from PIL import Image
from transformers import SamModel, SamProcessor
RIG, IMGS, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
R = {k: v for k, v in json.load(open(RIG)).items() if not k.startswith("_")}
m = SamModel.from_pretrained("facebook/sam-vit-large").eval(); proc = SamProcessor.from_pretrained("facebook/sam-vit-large")
def seg(im, emb, pts, neg=(), box=None):
    P = [list(p) for p in pts] + [list(p) for p in neg]; L = [1] * len(pts) + [0] * len(neg)
    kw = dict(input_points=[[P]], input_labels=[[L]], return_tensors="pt")
    if box: kw["input_boxes"] = [[box]]
    inp = proc(im, **kw)
    with torch.no_grad():
        o = m(image_embeddings=emb, input_points=inp["input_points"], input_labels=inp["input_labels"],
              input_boxes=inp.get("input_boxes"), multimask_output=True)
    mk = proc.image_processor.post_process_masks(o.pred_masks, inp["original_sizes"], inp["reshaped_input_sizes"])[0][0].numpy()
    sc = o.iou_scores[0, 0].numpy(); area = mk.reshape(3, -1).sum(1)
    # parte pequena: entre as máscaras boas, prefere a menor que contém os pontos
    ok = [i for i in range(3) if all(mk[i][int(y), int(x)] for x, y in pts)] or [int(np.argmax(sc))]
    return mk[min(ok, key=lambda i: area[i] - 1e6 * sc[i] * 0)].astype(np.uint8)
for nome, chars in R.items():
    im = Image.open(f"{IMGS}/{nome}.png").convert("RGB")
    with torch.no_grad(): emb = m.get_image_embeddings(proc(im, return_tensors="pt")["pixel_values"])
    for c in chars:
        a, b = np.array(c["coronha"]), np.array(c["cano"])
        rp = [tuple(a + (b - a) * f) for f in (0.12, 0.35, 0.6, 0.85)]
        x0, y0 = np.minimum(a, b) - 25; x1, y1 = np.maximum(a, b) + 25
        rif = seg(im, emb, rp, neg=c["maos"], box=[float(x0), float(y0), float(x1), float(y1)])
        cv2.imwrite(f"{OUT}/{nome}_{c['id']}_rifle.png", rif * 255)
        for k, (bp, hp) in enumerate(zip(c["bracos"], c["maos"])):
            br = seg(im, emb, [bp, hp], neg=rp[1:3])
            cv2.imwrite(f"{OUT}/{nome}_{c['id']}_braco{k}.png", br * 255)
        print(nome, c["id"], int(rif.sum()), flush=True)
