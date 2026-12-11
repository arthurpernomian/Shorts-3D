"""Extração frame a frame de um vídeo de referência (rodar no venv com mediapipe).

Para cada frame mede:
- câmera: deslocamento global entre frames (fluxo óptico LK + RANSAC, transformação de similaridade):
  dx, dy (px na resolução 1080x1920), escala (zoom/dolly), rotação (roll), fração de inliers;
- borrão de movimento: nitidez (variância do Laplaciano) e direção dominante do gradiente;
- luz e cor: luminância média, contraste (desvio), saturação, temperatura (b - r), matiz dominante;
- horizonte: linha céu/chão (y normalizado) e inclinação, por máscara de céu;
- corpo: até 6 esqueletos (33 pontos, x/y/z/visibilidade);
- rosto: até 4 rostos com 52 blendshapes (expressão) e direção da cabeça (yaw/pitch/roll).

Uso: python extrair_tudo.py PASTA_FRAMES CORTES.json SAIDA.json MODELOS_DIR
"""
import sys, json, glob, math
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

pasta, cortes_p, saida, mdir = sys.argv[1:5]
frames = sorted(glob.glob(pasta + "/*.jpg"))
cortes = json.load(open(cortes_p))
shot_of = {}
for i, (a, b) in enumerate(cortes):
    for f in range(a, b):
        shot_of[f] = i

pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/pose_heavy.task"), num_poses=6,
    min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3, min_tracking_confidence=0.3))
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/face.task"), num_faces=4,
    output_face_blendshapes=True, output_facial_transformation_matrixes=True,
    min_face_detection_confidence=0.3))

S = 3.0  # análise em 360x640, resultado em px de 1080x1920


def euler(m):
    m = np.array(m)[:3, :3]
    yaw = math.degrees(math.atan2(-m[2, 0], math.hypot(m[0, 0], m[1, 0])))
    pitch = math.degrees(math.atan2(m[2, 1], m[2, 2]))
    roll = math.degrees(math.atan2(m[1, 0], m[0, 0]))
    return round(yaw, 1), round(pitch, 1), round(roll, 1)


def horizonte(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = [hsv[..., i].astype(np.float32) for i in range(3)]
    ceu = ((h > 90) & (h < 130) & (s > 40) & (v > 120)).astype(np.uint8)
    ceu = cv2.morphologyEx(ceu, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    H, W = ceu.shape
    if ceu.mean() < 0.03:
        return None, None, round(float(ceu.mean()), 3)
    ys = []
    for x in range(0, W, max(1, W // 24)):
        col = ceu[:, x]
        idx = np.where(col > 0)[0]
        ys.append(idx.max() / H if len(idx) else np.nan)
    ys = np.array(ys)
    ok = ~np.isnan(ys)
    if ok.sum() < 4:
        return None, None, round(float(ceu.mean()), 3)
    xs = np.linspace(0, 1, len(ys))[ok]
    k, b = np.polyfit(xs, ys[ok], 1)
    ang = math.degrees(math.atan(k * H / W))
    return round(float(np.median(ys[ok])), 4), round(ang, 2), round(float(ceu.mean()), 3)


out = []
prev = None
for i, fp in enumerate(frames):
    bgr = cv2.imread(fp)
    small = cv2.resize(bgr, (360, 640), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    r = {"f": i, "t": round(i * 1001 / 30000, 4), "plano": shot_of.get(i)}
    # câmera
    cam = None
    if prev is not None and shot_of.get(i) == shot_of.get(i - 1):
        p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8)
        if p0 is not None and len(p0) > 10:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(21, 21), maxLevel=4)
            okp = st.ravel() == 1
            if okp.sum() > 8:
                M, inl = cv2.estimateAffinePartial2D(p0[okp], p1[okp], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    sc = math.hypot(M[0, 0], M[1, 0])
                    rot = math.degrees(math.atan2(M[1, 0], M[0, 0]))
                    # translação do centro do quadro
                    c = np.array([180, 320])
                    c2 = M[:, :2] @ c + M[:, 2]
                    d = (c2 - c) * S
                    cam = {"dx": round(float(d[0]), 2), "dy": round(float(d[1]), 2), "escala": round(sc, 5),
                           "rot": round(rot, 3), "inliers": round(float(inl.mean()), 3), "n": int(okp.sum())}
    r["camera"] = cam
    prev = g
    # imagem
    lap = cv2.Laplacian(g, cv2.CV_64F)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    ex, ey = float((gx ** 2).mean()), float((gy ** 2).mean())
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB)
    hist = np.bincount((hsv[..., 0][hsv[..., 1] > 50] // 10).ravel(), minlength=18)
    hy, ha, ceu = horizonte(small)
    r["imagem"] = {"nitidez": round(float(lap.var()), 1), "grad_xy": round(ex / (ey + 1e-6), 3),
                   "lum": round(float(lab[..., 0].mean() / 2.55), 2), "contraste": round(float(lab[..., 0].std() / 2.55), 2),
                   "sat": round(float(hsv[..., 1].mean() / 2.55), 2), "temp": round(float(lab[..., 2].mean() - lab[..., 1].mean()), 2),
                   "matiz": int(hist.argmax() * 20) if hist.sum() else None,
                   "horizonte_y": hy, "horizonte_ang": ha, "ceu": ceu}
    # corpo e rosto
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    pr = pose.detect(im)
    r["corpos"] = [[[round(l.x, 4), round(l.y, 4), round(l.z, 4), round(l.visibility, 3)] for l in p] for p in pr.pose_landmarks]
    fr = face.detect(im)
    rostos = []
    for k, lm in enumerate(fr.face_landmarks):
        xs = [l.x for l in lm]; ys = [l.y for l in lm]
        bs = {b.category_name: round(b.score, 3) for b in fr.face_blendshapes[k]} if fr.face_blendshapes else {}
        ypr = euler(fr.facial_transformation_matrixes[k]) if fr.facial_transformation_matrixes else None
        rostos.append({"caixa": [round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)],
                       "yaw_pitch_roll": ypr, "expr": {k2: v for k2, v in bs.items() if v > 0.05}})
    r["rostos"] = rostos
    out.append(r)
    if i % 50 == 0:
        print(i, len(r["corpos"]), len(rostos), cam, flush=True)

json.dump(out, open(saida, "w"))
print("ok", len(out))
