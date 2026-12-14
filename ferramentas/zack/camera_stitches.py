"""Encadeia as similaridades medidas frame a frame (dx, dy, escala, rotação) e diz, para cada frame,
onde fica o centro da imagem em coordenadas do frame 0 (px), a largura visível em px do frame 0 e a rolagem acumulada.
Saída: desmontagens/dados/stitches_camera.json"""
import json, numpy as np
d = json.load(open('desmontagens/dados/stitches_frames.json'))['frames']
W, H = 1080, 1920
A = np.eye(3)  # frame0 -> frame t
out = []
for r in d:
    if 'esc' in r:
        s, a = r['esc'], np.radians(r['rot'])
        c, sn = s * np.cos(a), s * np.sin(a)
        # transformação em torno do centro, com deslocamento do centro (dx, dy)
        M = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]])
        T1 = np.array([[1, 0, -W / 2], [0, 1, -H / 2], [0, 0, 1]])
        T2 = np.array([[1, 0, W / 2 + r['dx']], [0, 1, H / 2 + r['dy']], [0, 0, 1]])
        A = T2 @ M @ T1 @ A
    inv = np.linalg.inv(A)
    cx, cy, _ = inv @ np.array([W / 2, H / 2, 1])
    esc = float(np.hypot(A[0, 0], A[1, 0]))
    rol = float(np.degrees(np.arctan2(A[1, 0], A[0, 0])))
    out.append({'f': r['f'], 'cx0': round(float(cx), 2), 'cy0': round(float(cy), 2), 'esc': round(esc, 5), 'rol': round(rol, 4)})
json.dump({'nota': 'centro do frame em px do frame 0; esc = ampliação acumulada; rol em graus', 'frames': out},
          open('desmontagens/dados/stitches_camera.json', 'w'))
for o in out[::60]: print(o)
