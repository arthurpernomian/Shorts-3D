# Câmera 2D acumulada a partir das medidas frame a frame (dx, dy, esc, rot entre frames consecutivos).
import json, numpy as np
FR = json.load(open('_trab/dados/samurai_frames.json'))['frames']
C = np.array([540.0, 960.0])

def delta(f):
    """Matriz 3x3 que leva pontos do frame f-1 para o frame f."""
    x = FR[f]
    s, a = x.get('esc', 1.0), np.radians(x.get('rot', 0.0))
    R = s * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    t = C + np.array([x.get('dx', 0.0), x.get('dy', 0.0)]) - R @ C
    M = np.eye(3); M[:2, :2] = R; M[:2, 2] = t
    return M

def cadeia(ref, f):
    """Matriz que leva pontos do frame ref para o frame f (mesmo plano)."""
    M = np.eye(3)
    if f > ref:
        for k in range(ref + 1, f + 1): M = delta(k) @ M
    elif f < ref:
        for k in range(ref, f, -1): M = np.linalg.inv(delta(k)) @ M
    return M

def info(M):
    s = np.hypot(M[0, 0], M[1, 0]); p = M @ [540, 960, 1]
    return round(float(s), 3), round(float(p[0]) - 540, 1), round(float(p[1]) - 960, 1), round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 2)

if __name__ == '__main__':
    for ref, fs in [(0, [0, 12, 24]), (25, [25, 45, 60, 70, 90, 104, 119, 125, 135, 144, 160, 180, 198]),
                    (199, [199, 218, 240, 265, 272]), (266, [266, 272, 290, 313, 340, 372]), (373, [373, 400, 430, 468])]:
        for f in fs: print(ref, f, info(cadeia(ref, f)), FR[f].get('spd'), FR[f].get('hd'))
