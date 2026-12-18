"""A luta do Mixamo nos stickmen do vídeo 2: converte as juntas da abertura dos manequins (abertura5.py --juntas) em chaves de pose
do corpo.py (uma chave por frame), para o roteiro4.py usar no lugar das poses feitas à mão.
Mundo: o mesmo da abertura dos manequins, deslocado para a Constância começar em x = 0 (Motivação à direita, Constância à esquerda).
Pose: frações da altura do boneco, em volta da posição do quadril no chão, com giro 0 (os eixos da pose são os do mundo)."""
import os, math
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARQ = os.path.join(RAIZ, '_trab/manequim/juntas_abertura.npz'); DX = .45
_d = None
def dados():
    global _d
    if _d is None:
        z = np.load(ARQ); _d = dict(inicio=int(z['inicio']), nomes=[str(x) for x in z['nomes']], M=z['M'].copy(), C=z['C'].copy())
        for k in ('M', 'C'): _d[k][..., 0] += DX
    return _d

def _ang(dir_dir, cima):
    """Giro (em z), inclinação para a frente e para o lado, no formato rz(a0) rx(-a1) ry(a2) do corpo.py."""
    a0 = math.atan2(dir_dir[1], dir_dir[0]); c, s = math.cos(-a0), math.sin(-a0); u = np.array([c * cima[0] - s * cima[1], s * cima[0] + c * cima[1], cima[2]]); u /= np.linalg.norm(u)
    return a0, math.atan2(u[1], u[2]), math.asin(max(-1, min(1, u[0])))

def chaves(quem, f0, f1, alt, humor, plano0):
    """quem: 'M' (Motivação) ou 'C' (Constância). Uma chave por frame de f0 a f1 (frames do vídeo), com tempo local ao plano que começa em plano0.
    humor: função frame -> humor do rosto."""
    d = dados(); A = d[quem]; N = {n: i for i, n in enumerate(d['nomes'])}; J = lambda f, n: A[f - d['inicio'], N[n]].astype(float)
    ks, ang = [], []
    for f in range(f0, f1 + 1):
        q = (J(f, 'LeftUpLeg') + J(f, 'RightUpLeg')) / 2; pos = np.array([q[0], q[1], 0.]); p = lambda n: tuple(((J(f, n) - pos) / alt).round(4))
        dp = J(f, 'RightUpLeg') - J(f, 'LeftUpLeg'); up = J(f, 'Spine2') - J(f, 'Hips'); pel = _ang(dp, up / np.linalg.norm(up))
        dt = J(f, 'RightArm') - J(f, 'LeftArm'); ut = J(f, 'Neck') - J(f, 'Spine2'); tor = _ang(dt, ut / np.linalg.norm(ut))
        uh = J(f, 'HeadTop') - J(f, 'Head'); cab = _ang(dt, uh / np.linalg.norm(uh))
        def polo(a, b, c):
            m = J(f, c) - (J(f, a) + J(f, b)) / 2; n = np.linalg.norm(m); return tuple((m / n).round(4)) if n > 1e-4 else None
        pose = dict(q=p('LeftUpLeg') if False else tuple(((q - pos) / alt).round(4)), me=p('LeftFist'), md=p('RightFist'), fe=tuple(((J(f, 'LeftFoot') - pos - [0, 0, .05]) / alt).round(4)), fd=tuple(((J(f, 'RightFoot') - pos - [0, 0, .05]) / alt).round(4)))
        # no corpo.py, 'e' é a esquerda do boneco; o Left do Mixamo é a esquerda do personagem: mesma coisa
        for k, (a, b, c) in dict(pme=('LeftArm', 'LeftHand', 'LeftForeArm'), pmd=('RightArm', 'RightHand', 'RightForeArm'), pfe=('LeftUpLeg', 'LeftFoot', 'LeftLeg'), pfd=('RightUpLeg', 'RightFoot', 'RightLeg')).items():
            v = polo(a, b, c)
            if v: pose[k] = v
        for k, (a, b) in dict(be=('LeftFoot', 'LeftToeEnd'), bd=('RightFoot', 'RightToeEnd')).items():
            v = J(f, b) - J(f, a); v[2] *= .5; pose[k] = tuple((v / np.linalg.norm(v)).round(4))
        ang.append([pel, tor, cab]); ks.append([f - plano0, pose, (float(pos[0]), float(pos[1]), 0.), 0, humor(f)])
    # ângulos contínuos (sem saltos de 360°) e em graus; o giro da bacia e do peito é relativo ao giro 0 do boneco: frente = +y, direita = +x
    an = np.unwrap(np.array([[x[0] for x in a] + [x[1] for x in a] + [x[2] for x in a] for a in ang]), axis=0)
    for k, a in zip(ks, an):
        g = np.degrees(a); k[1]['pel'] = (round(g[0], 2), round(g[3], 2), round(g[6], 2)); k[1]['tor'] = (round(g[1], 2), round(g[4], 2), round(g[7], 2)); k[1]['cab'] = (round(g[2], 2), round(g[5], 2))
    return [tuple(k) for k in ks]
