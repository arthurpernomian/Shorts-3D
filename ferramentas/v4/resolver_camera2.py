# Resolve a câmera 3D do plano 2 (frames 25–135) a partir do original, frame a frame.
# Observações: cabeças dos 3 soldados (detecção automática de círculos brancos), banco e fogueira (marcados à mão),
# centro e diâmetro da bomba (medidos na grade). Ajuste conjunto: câmera por frame (x, y, z, guinada, inclinação),
# campo de visão único, posições do acampamento e trajetória da bomba. Saída: desmontagens/dados/samurai_camera2.json
# Mundo em metros, z para cima, a estrada corre em +y. Escala: cabeça dos personagens = 0,40 m, bomba = 0,17 m.
import json, math, numpy as np, os
from scipy.optimize import least_squares

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920; F0, F1 = 25, 135; N = F1 - F0 + 1
CAB_D = 0.40; RB = 0.085

# --- observações
BOMBA = {25: (425, 1150, 500), 28: (437, 1150, 475), 33: (437, 1125, 410), 38: (412, 1125, 350), 42: (412, 1112, 270), 47: (487, 1190, 255),
         52: (505, 1187, 165), 57: (507, 1175, 110), 62: (512, 1162, 62), 68: (512, 1287, 60), 74: (512, 1275, 60), 80: (525, 1237, 55),
         86: (532, 1207, 50), 92: (537, 1182, 50), 98: (537, 1157, 50), 104: (537, 1150, 50), 110: (542, 1137, 50), 116: (545, 1125, 50),
         122: (555, 1180, 50), 128: (600, 1245, 48)}
MARCAS = {45: ((622, 825), (738, 822)), 55: ((510, 885), (675, 915)), 65: ((458, 1043), (622, 1077)), 75: ((450, 1145), (675, 1212)),
          85: ((442, 1137), (705, 1205)), 95: ((435, 1077), (735, 1182)), 105: ((430, 1044), (765, 1149)), 112: ((423, 1044), (765, 1149)),
          119: ((450, 1059), (780, 1134)), 128: ((420, 1120), (780, 1240))}

# linha central do sulco (ponto junto à bomba → ponto na borda de baixo), medida na grade frame a frame
SULCO = {38: ((375, 1285), (90, 1810)), 47: ((450, 1300), (330, 1900)), 55: ((495, 1180), (345, 1900)), 62: ((495, 1240), (435, 1900)),
         75: ((540, 1270), (600, 1900)), 90: ((585, 1220), (720, 1900)), 105: ((555, 1175), (840, 1900)), 120: ((555, 1180), (900, 1900))}

def trilhas_cabecas(det):
    """Separa as detecções em vermelho / verde / creme (as 3 maiores fora da legenda, ordenadas em x)."""
    T = {}
    for f, bl in det.items():
        f = int(f)
        if f < 52: bl = [b for b in bl if 650 < b[1] < 800 and b[2] >= 20 and 300 < b[0] < 900]
        else: bl = [b for b in bl if 600 < b[1] < (1300 if f >= 128 else 1100) and b[2] >= 38]
        if len(bl) < 3: continue
        bl = sorted(sorted(bl, key=lambda b: -b[2])[:3], key=lambda b: b[0])
        T[f] = bl
    return T

def rot(yaw, pit):
    fw = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)])
    rt = np.array([math.cos(yaw), -math.sin(yaw), 0.0]); up = np.cross(rt, fw)
    return fw, rt, up

def proj(P, cam, fpx):
    fw, rt, up = rot(cam[3], cam[4]); d = P - cam[:3]; z = d @ fw
    return np.array([W / 2 + fpx * (d @ rt) / z, H / 2 - fpx * (d @ up) / z]), z

def main():
    det = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_cabecas_acamp.json'))
    TC = trilhas_cabecas(det)
    bf = sorted(BOMBA); bomba_obs = {f: np.interp(f, bf, [BOMBA[k][i] for k in bf]) for f in range(F0, 129) for i in [0]}
    BO = {f: np.array([np.interp(f, bf, [BOMBA[k][i] for k in bf]) for i in range(3)]) for f in range(F0, 129)}
    # parâmetros: [vfov] + estrutura + câmeras + bomba(x,y por frame)
    # estrutura: fogo(x,y), cab_verm(x,y,z,d), cab_verde(x,y,z), cab_creme(x,y,z); banco fixo em (0,0,0.45)
    ns = 1 + 2 + 4 + 3 + 3
    def desempacota(p):
        vf = p[0]; s = p[1:ns]
        fogo = np.array([s[0], s[1], 0.15]); verm = np.array(s[2:5]); dverm = s[5]
        verde = np.array(s[6:9]); creme = np.array(s[9:12])
        cams = p[ns:ns + 5 * N].reshape(N, 5); bxy = p[ns + 5 * N:].reshape(N, 2)
        return vf, fogo, verm, dverm, verde, creme, cams, bxy
    banco = np.array([0.0, 0.0, 0.45])
    G = list(range(ns)); CI = lambda i: list(range(ns + 5 * i, ns + 5 * i + 5)); BI = lambda i: list(range(ns + 5 * N + 2 * i, ns + 5 * N + 2 * i + 2))
    def resid(p, dep=None):
        vf, fogo, verm, dverm, verde, creme, cams, bxy = desempacota(p)
        fpx = (H / 2) / math.tan(vf / 2); r = []
        def add(vals, idx):
            r.extend(vals)
            if dep is not None: dep.extend([idx] * len(vals))
        for i in range(N):
            f = F0 + i; c = cams[i]
            if f in TC:
                for P, dd, o in ((verm, dverm, TC[f][0]), (verde, CAB_D, TC[f][1]), (creme, CAB_D, TC[f][2])):
                    uv, z = proj(P, c, fpx); add(list((uv - o[:2]) / 6) + [(fpx * dd / z - o[2]) / 6], G + CI(i))
            if f in MARCAS:
                for P, o in ((banco, MARCAS[f][0]), (fogo, MARCAS[f][1])):
                    uv, z = proj(P, c, fpx); add(list((uv - np.array(o)) / 12), G + CI(i))
            if f in BO:
                Pb = np.array([bxy[i][0], bxy[i][1], RB]); uv, z = proj(Pb, c, fpx); o = BO[f]
                add(list((uv - o[:2]) / 15) + [(fpx * 2 * RB / z - o[2]) / (5 + 0.05 * o[2])], [0] + CI(i) + BI(i))
        for g, (pa, pb) in SULCO.items():
            ig = g - F0; c = cams[ig]; pa = np.array(pa, float); pb = np.array(pb, float); dl = (pb - pa) / np.linalg.norm(pb - pa)
            for k in range(0, ig - 2, 2):
                Pk = np.array([bxy[k][0], bxy[k][1], 0.0]); uv, z = proj(Pk, c, fpx)
                if z < 0.4 or uv[1] < pa[1] - 20: add([0.0], [0] + CI(ig) + BI(k)); continue
                e = uv - pa; add([(e[0] * dl[1] - e[1] * dl[0]) / 10], [0] + CI(ig) + BI(k))
        for i in range(1, N - 1):
            d2 = cams[i + 1] - 2 * cams[i] + cams[i - 1]
            add(list(d2[:3] / 0.02) + list(d2[3:] / 0.004), CI(i - 1) + CI(i) + CI(i + 1))
            b2 = bxy[i + 1] - 2 * bxy[i] + bxy[i - 1]; add(list(b2 / 0.01), BI(i - 1) + BI(i) + BI(i + 1))
        for i in range(1, N):
            add([min(bxy[i, 1] - bxy[i - 1, 1], 0) / 0.002], BI(i - 1) + BI(i))
        i104 = 104 - F0
        for i in range(i104 + 1, N): add(list((bxy[i] - bxy[i104]) / 0.01), BI(i104) + BI(i))
        add([(vf - math.radians(42)) / math.radians(15)], [0])
        for i in range(N): add([(cams[i, 2] - 1.0) / 3.0], CI(i))
        return np.array(r)
    # chute inicial: câmera indo de y=-14 a y=-3, altura 1 m
    p0 = [math.radians(40), 1.4, 0.4, -1.5, 0.3, 1.3, 0.45, -0.4, 0.0, 1.0, 0.45, 0.0, 1.0]
    cams0 = []; b0 = []
    for i in range(N):
        f = F0 + i; t = min(max((f - 45) / 60, 0), 1)
        cams0.append([0.6, -14 + 10 * t, 0.9, 0.0, -0.02]); b0.append([0.4, -13 + 11.5 * min(max((f - 25) / 79, 0), 1)])
    p0 = np.array(p0 + list(np.array(cams0).ravel()) + list(np.array(b0).ravel()))
    from scipy.sparse import lil_matrix
    dep = []; r0 = resid(p0, dep); J = lil_matrix((len(r0), len(p0)), dtype=int)
    for k, idx in enumerate(dep): J[k, idx] = 1
    R = math.radians; inf = np.inf
    lo = [R(25), 0.8, -1.5, -3.5, -2.0, 0.7, 0.3, -1.2, -1.2, 0.75, -0.2, -1.2, 0.75]
    hi = [R(100), 4.0, 2.0, -0.3, 2.0, 2.0, 0.8, 1.2, 1.5, 1.3, 2.0, 1.5, 1.3]
    lo += [-6, -40, 0.05, R(-60), R(-35)] * N + [-3, -40] * N
    hi += [8, 2, 4.0, R(60), R(40)] * N + [4, 0] * N
    p0 = np.clip(p0, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
    sol = least_squares(resid, p0, bounds=(lo, hi), loss='soft_l1', f_scale=3, max_nfev=500, x_scale='jac', jac_sparsity=J, verbose=1)
    vf, fogo, verm, dverm, verde, creme, cams, bxy = desempacota(sol.x)
    fpx = (H / 2) / math.tan(vf / 2)
    # erros por frame (px)
    err = {}
    for i in range(N):
        f = F0 + i; e = []
        if f in TC:
            for P, o in ((verm, TC[f][0]), (verde, TC[f][1]), (creme, TC[f][2])): e.append(np.linalg.norm(proj(P, cams[i], fpx)[0] - o[:2]))
        if f in BO: e.append(np.linalg.norm(proj(np.array([*bxy[i], RB]), cams[i], fpx)[0] - BO[f][:2]))
        if e: err[f] = round(float(np.mean(e)), 1)
    print('vfov', round(math.degrees(vf), 1), 'custo', round(sol.cost, 1))
    print('fogo', fogo.round(2), 'verm', verm.round(2), round(dverm, 2), 'verde', verde.round(2), 'creme', creme.round(2))
    for f in range(F0, F1 + 1, 6):
        i = f - F0; print(f, 'cam', cams[i][:3].round(2), 'yaw', round(math.degrees(cams[i][3]), 1), 'pit', round(math.degrees(cams[i][4]), 1),
                          'bomba', bxy[i].round(2), 'err', err.get(f))
    out = dict(vfov=float(vf), fpx=float(fpx), W=W, H=H, banco=banco.tolist(), fogo=fogo.tolist(), cab_vermelho=verm.tolist(), d_vermelho=float(dverm),
               cab_verde=verde.tolist(), cab_creme=creme.tolist(), cab_d=CAB_D, bomba_r=RB,
               frames={str(F0 + i): dict(pos=cams[i][:3].tolist(), yaw=float(cams[i][3]), pitch=float(cams[i][4]), bomba=bxy[i].tolist()) for i in range(N)},
               erro_px=err)
    json.dump(out, open(f'{RAIZ}/desmontagens/dados/samurai_camera2.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
