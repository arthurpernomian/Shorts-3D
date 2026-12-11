# Animação de ações por código: o boneco vira peças (corpo fixo, rifle solto, braços redesenhados como
# tubos com mão em bola), o buraco é preenchido com LaMa e o rifle/braços seguem quadros-chave da ação do Zack.
import json, math, numpy as np, cv2, onnxruntime as ort
LAMA = "/tmp/claude-0/s/816057425807/scratchpad/lama/lama_fp32.onnx"
_sess = None
def lama(img, mask, pad=40):
    """Preenche mask (uint8>0) em img (BGR uint8) por regiões, com LaMa 512x512."""
    global _sess
    if _sess is None: _sess = ort.InferenceSession(LAMA)
    out = img.copy(); n, lab, st, _ = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8))
    H, W = mask.shape
    for i in range(1, n):
        x, y, w, h = st[i, :4]; s = max(w, h) + 2 * pad
        cx, cy = x + w // 2, y + h // 2; x0, y0 = max(cx - s // 2, 0), max(cy - s // 2, 0); x1, y1 = min(x0 + s, W), min(y0 + s, H)
        crop = out[y0:y1, x0:x1]; mk = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
        a = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA)[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255
        m = (cv2.resize(mk, (512, 512), interpolation=cv2.INTER_NEAREST) > 0)[None, None].astype(np.float32)
        r = _sess.run(None, {"image": a, "mask": m})[0][0].transpose(1, 2, 0)
        r = r if r.max() > 2 else r * 255
        r = cv2.resize(np.clip(r, 0, 255).astype(np.uint8)[..., ::-1], (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
        mm = cv2.GaussianBlur(cv2.dilate(mk, np.ones((3, 3))).astype(np.float32), (5, 5), 0)[..., None]
        out[y0:y1, x0:x1] = (crop * (1 - mm) + r * mm).astype(np.uint8)
    return out

def corredor(shape, pts, larg):
    m = np.zeros(shape, np.uint8); cv2.polylines(m, [np.int32(pts)], False, 255, larg); return m

ease = lambda u: u * u * (3 - 2 * u)
def back_out(u, s=1.6):
    u -= 1; return u * u * ((s + 1) * u + s) + 1

class AcaoImg:
    def __init__(self, path, nome, rig, partes_dir):
        self.src8 = cv2.imread(path); self.src = self.src8.astype(np.float32); H, W = self.src8.shape[:2]
        self.bon = rig[nome]; self.acoes = rig.get("_acoes", {}).get(nome, [])
        rem = np.zeros((H, W), np.uint8)
        dark = (self.src8.max(2) < 75).astype(np.uint8) * 255
        for c in self.bon:
            rif = cv2.imread(f"{partes_dir}/{nome}_{c['id']}_rifle.png", 0)
            for (hx, hy), r in zip(c["maos"], c["raio_mao"]): cv2.circle(rif, (hx, hy), r + 2, 255, -1)  # mãos vão junto
            c["_rif_a"] = cv2.GaussianBlur((rif > 0).astype(np.float32), (3, 3), 0)
            braco = cv2.bitwise_and(corredor((H, W), c["braco_perto"], 26), dark)
            braco = cv2.dilate(braco, np.ones((5, 5), np.uint8))
            c["_cor_braco"] = np.median(self.src8[(braco > 0) & (dark > 0)], axis=0) if (braco > 0).any() else np.array([20, 24, 30])
            rem |= cv2.dilate(rif, np.ones((7, 7), np.uint8)) | braco
            a, b = np.float32(c["coronha"]), np.float32(c["cano"]); c["_ang0"] = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        self.base = lama(self.src8, rem).astype(np.float32)
        self.rem = rem

    def rifle_pose(self, c, t):
        """retorna (u_mira 0..1+, ângulo, coronha) no tempo t."""
        u = 0.0
        for ac in self.acoes:
            if ac["tipo"] != "mirar": continue
            t0 = ac["t0"] + ac["atraso"].get(c["id"], 0); d = ac["dur"]
            antec = 0.10  # antecipação: abaixa um pouco antes de subir
            if t < t0: u = 0.0
            elif t < t0 + antec: u = -0.08 * math.sin(math.pi * (t - t0) / antec)
            else: u = back_out(min((t - t0 - antec) / d, 1.0))
            ang1 = ac["angulo_mira"]
        if u == 0.0: return 0.0, c["_ang0"], np.float32(c["coronha"])
        ang = c["_ang0"] + (ang1 - c["_ang0"]) * u
        cor = np.float32(c["coronha"]) + (np.float32(c["mira_coronha"]) - np.float32(c["coronha"])) * u
        return u, ang, cor

    def anim(self, t):
        out = self.base.copy(); H, W = out.shape[:2]
        for c in self.bon:
            u, ang, cor = self.rifle_pose(c, t)
            th = math.radians(ang - c["_ang0"]); a0 = np.float32(c["coronha"])
            # respiração leve sem ação
            br = 1.5 * math.sin(2 * math.pi * 0.9 * t + hash(c["id"]) % 7)
            cor = cor + np.float32([0, br])
            R = np.float32([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
            M = np.hstack([R, (cor - R @ a0)[:, None]]).astype(np.float32)
            mao = [R @ np.float32(m) + (cor - R @ a0) for m in c["maos"]]
            lay = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), np.uint8)
            col = tuple(int(x) for x in c["_cor_braco"]); lw = 11
            def tubo(p0, p1, curva):
                p0, p1 = np.float32(p0), np.float32(p1); mid = (p0 + p1) / 2 + np.float32([0, curva])
                pts = [(1 - s) ** 2 * p0 + 2 * (1 - s) * s * mid + s ** 2 * p1 for s in np.linspace(0, 1, 24)]
                cv2.polylines(lay, [np.int32(np.round(pts))], False, col, lw, cv2.LINE_AA)
                cv2.polylines(al, [np.int32(np.round(pts))], False, 255, lw, cv2.LINE_AA)
            # braço de trás (longe) antes do rifle
            tubo(c["ombro_longe"], mao[1], 18)
            out = out * (1 - al[..., None] / 255.0) + lay * (al[..., None] / 255.0); lay[:] = 0; al[:] = 0
            # rifle (com as mãos originais)
            rc = cv2.warpAffine(self.src, M, (W, H), flags=cv2.INTER_LINEAR)
            ra = cv2.warpAffine(c["_rif_a"], M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
            out = out * (1 - ra) + rc * ra
            # braço da frente por cima, terminando na mão
            tubo(c["braco_perto"][0], mao[0], 16)
            out = out * (1 - al[..., None] / 255.0) + lay * (al[..., None] / 255.0)
        return out
