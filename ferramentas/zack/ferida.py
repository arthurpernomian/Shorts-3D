"""Corte, pontos e cicatrização de "How Stitches Work", frame a frame.

Coordenadas locais do corte (metros): u = atravessado (positivo = direita da imagem no frame 0 = trás da perna),
v = ao longo (positivo = para cima), origem no centro do frame 0 (C0 na cena).
mapas(f) devolve relevo (m) e cor RGBA (sRGB, alfa = quanto a cor do corte cobre a pele), na grade
U em [-UM, UM], V em [-VM, VM]. pontos(f) devolve as curvas do fio (listas de (u, v, altura, raio)).
Tempos medidos no original (desmontagens/zack_stitches.md).
"""
import math, numpy as np
from scipy.ndimage import gaussian_filter

UM, VM = 0.03, 0.065
NU, NV = 384, 832                    # 0,156 mm por pixel
PXM = 0.0002315                      # metros por px no frame 0 (W0 = 0,25)
u_ax = np.linspace(-UM, UM, NU)
v_ax = np.linspace(VM, -VM, NV)      # linha 0 = alto
UU, VV = np.meshgrid(u_ax, v_ax)

# linha central medida no frame 0 (px a partir do centro): (y, x)
_LC = np.array([(745, 521), (760, 520), (800, 522), (860, 519), (900, 512), (940, 516), (980, 525),
                (1040, 538), (1100, 545), (1160, 556), (1180, 558)], float)
V_TOPO, V_BASE = (960 - 745) * PXM, (960 - 1180) * PXM
def centro_u(v):
    y = 960 - np.asarray(v) / PXM
    return (np.interp(y, _LC[:, 0], _LC[:, 1]) - 540) * PXM

N_PONTOS = 12   # contados no original (frames 280-400)
V_PONTOS = np.linspace(V_TOPO - 0.0008, V_BASE + 0.0008, N_PONTOS)   # passo 9 mm = 39 px no frame 0 (régua)

def suave(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)

def estado(f):
    """Parâmetros de cada fase no frame f."""
    s = {}
    # meia abertura do corte (m)
    s['abre'] = 0.0031 * (1 - suave(f, 108, 158)) + 0.0011 + 0.0006 * suave(f, 448, 530) * (1 - suave(f, 700, 770)) \
                - 0.0011 * suave(f, 700, 900)
    s['fundo'] = 0.0006 * (1 - suave(f, 108, 158)) + 0.0007
    s['incha'] = suave(f, 300, 345) * (1 - 0.7 * suave(f, 700, 800)) * (1 - suave(f, 800, 925))
    s['colageno'] = suave(f, 430, 465) * (1 - suave(f, 562, 600))
    s['vasos'] = suave(f, 572, 680)
    s['escurece'] = suave(f, 678, 705)
    s['preenche'] = suave(f, 695, 760)
    s['cicatriz'] = suave(f, 700, 780) * (1 - 0.75 * suave(f, 790, 925))
    s['n_pontos'] = int(np.clip((f - 6) / 7.3, 0, N_PONTOS)) if f < 110 else N_PONTOS
    s['alca'] = 1 - suave(f, 110, 126)          # alças soltas antes do aperto
    s['pontos_vis'] = 1 - suave(f, 764, 776)
    s['cauda'] = 1.0 if f < 176 else 0.0         # fio até a agulha, cortado pela tesoura no 176
    return s

_rng = np.random.default_rng(7)
_BORDA = (np.clip(np.minimum(UU + UM, UM - UU) / 0.006, 0, 1) * np.clip(np.minimum(VV + VM, VM - VV) / 0.006, 0, 1)) ** 2
_RUIDO = [gaussian_filter(_rng.standard_normal((NV, NU)), s) for s in (1.2, 4, 14)]
for r in _RUIDO: r /= r.std()

def _vasos(cresce):
    """Rede de vasos ramificada ao longo do corte (máscara 0-1); cresce de 0 a 1."""
    m = np.zeros((NV, NU), np.float32)
    if cresce <= 0: return m
    rng = np.random.default_rng(11)
    import cv2
    img = np.zeros((NV * 2, NU * 2), np.uint8)
    def px(u, v): return int((u + UM) / (2 * UM) * NU * 2), int((VM - v) / (2 * VM) * NV * 2)
    for k in range(9):
        v0 = V_TOPO - (k + 0.5) * (V_TOPO - V_BASE) / 9
        ramos = [(centro_u(v0), v0, rng.uniform(-1, 1) * 0.6 - math.pi / 2, 1.0)]
        comp = 0.0075 * cresce
        for _ in range(4):
            novos = []
            for (u, v, a, e) in ramos:
                u2, v2 = u + comp * math.cos(a) * 0.35, v + comp * math.sin(a)
                cv2.line(img, px(u, v), px(u2, v2), 255, max(3, int(34 * e)))
                novos.append((u2, v2, a + rng.uniform(-0.6, 0.6), e * 0.8))
                if rng.random() < 0.6: novos.append((u2, v2, a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2), e * 0.65))
            ramos = novos
            comp *= 0.8
        ramos = [(centro_u(v0), v0, math.pi / 2 + rng.uniform(-0.5, 0.5), 1.0)]
    m = cv2.resize(gaussian_filter(img.astype(np.float32) / 255, 1.0), (NU, NV), interpolation=cv2.INTER_AREA)
    return np.clip(m * 1.6, 0, 1)

def mapas(f):
    s = estado(f)
    du = UU - centro_u(VV)
    dentro = suave(VV, V_BASE - 0.002, V_BASE + 0.003) * (1 - suave(VV, V_TOPO - 0.003, V_TOPO + 0.002))
    # largura do corte afina nas pontas
    ponta = np.clip(np.minimum(VV - V_BASE, V_TOPO - VV) / 0.012, 0, 1) ** 0.5 * dentro
    a = s['abre'] * ponta + 1e-5
    # pontos apertam a pele: a abertura estreita junto de cada ponto
    junto = np.zeros_like(VV)
    for vp in V_PONTOS[:s['n_pontos']] if f < 160 else V_PONTOS:
        junto = np.maximum(junto, np.exp(-((VV - vp) / 0.0012) ** 2))
    a = a * (1 - 0.35 * junto * suave(f, 110, 160))
    sulco = -s['fundo'] * np.clip(1 - (du / a) ** 2, 0, 1) * ponta
    # lábios levemente elevados
    labio = 0.00025 * np.exp(-((np.abs(du) - a * 1.25) / 0.0009) ** 2) * ponta
    # inchaço em gomos entre os pontos
    gomos = np.zeros_like(VV)
    if s['incha'] > 0:
        fase = np.ones_like(VV)
        for vp in V_PONTOS: fase = np.minimum(fase, np.abs(VV - vp) / ((V_TOPO - V_BASE) / (N_PONTOS - 1) / 2))
        perfil = 0.72 + 0.28 * np.clip(fase, 0, 1) ** 0.7
        lado = np.exp(-((np.abs(du) - (a + 0.0026)) / 0.0032) ** 2) + 0.5 * np.exp(-(du / 0.004) ** 2)
        gomos = 0.0022 * s['incha'] * perfil * lado * dentro * (1 + 0.04 * _RUIDO[2])
    # tecido novo preenche o sulco
    enche = s['preenche'] * (-sulco) * 0.9
    H = sulco + labio + gomos + enche + 0.00001 * _RUIDO[0] * dentro
    H = H * _BORDA
    # ---------------- cor
    rgb = np.zeros((NV, NU, 3), np.float32); al = np.zeros((NV, NU), np.float32)
    fundo_m = np.clip(1.15 - (du / (a * 1.15)) ** 2, 0, 1) ** 0.35 * ponta
    vermelho = np.array([0.62, 0.10, 0.06]); escuro = np.array([0.45, 0.04, 0.03])
    c_fundo = vermelho * (1 - fundo_m[..., None]) + escuro * fundo_m[..., None]
    rgb += c_fundo * fundo_m[..., None]; al = np.maximum(al, fundo_m)
    # inflamação: vermelho-rosado nas bordas
    if s['incha'] > 0 or s['cicatriz'] > 0:
        # gomos rosados de borda nítida, mais largos entre os pontos (medido no original, frames 340-449)
        fase = np.ones_like(VV)
        for vp in V_PONTOS: fase = np.minimum(fase, np.abs(VV - vp) / ((V_TOPO - V_BASE) / (N_PONTOS - 1) / 2))
        larg = 0.0046 + 0.0018 * np.clip(fase, 0, 1) ** 0.8 + 0.0003 * _RUIDO[2]
        inf = np.clip(np.exp(-(du / larg) ** 6) * dentro * 1.25, 0, 1)
        cor_inf = np.array([0.78, 0.36, 0.36]) * (1 - s['incha']) + np.array([0.72, 0.20, 0.28]) * s['incha']
        cor_inf = cor_inf * (1 + 0.025 * _RUIDO[2][..., None])
        k = (inf * max(s['incha'], s['cicatriz'] * 0.7))[..., None]
        rgb = rgb * (1 - k) + cor_inf * k; al = np.maximum(al, k[..., 0])
        # halo amarelado na borda dos gomos
        halo = (np.exp(-((np.abs(du) - larg * 1.02) / 0.0011) ** 2) * dentro * 0.55 * s['incha'])[..., None]
        rgb = rgb * (1 - halo) + np.array([0.86, 0.62, 0.32]) * halo; al = np.maximum(al, halo[..., 0])
    # colágeno: faixa amarela no fundo do sulco
    if s['colageno'] > 0:
        k = (np.clip(1 - (du / (a * 0.8)) ** 2, 0, 1) ** 0.4 * ponta * s['colageno'])[..., None]
        amarelo = np.array([0.95, 0.68, 0.12]) * (1 + 0.06 * _RUIDO[0][..., None])
        rgb = rgb * (1 - k) + amarelo * k; al = np.maximum(al, k[..., 0])
    # depois do colágeno: rosa-pálido
    if f >= 560:
        k = (np.clip(1 - (du / (a * 1.1)) ** 2, 0, 1) ** 0.5 * ponta * suave(f, 560, 600) * (1 - s['escurece'] * 0.6))[..., None]
        rosa = np.array([0.88, 0.55, 0.50])
        rgb = rgb * (1 - k) + rosa * k; al = np.maximum(al, k[..., 0])
    if s['vasos'] > 0:
        vm = _vasos(s['vasos']) * np.exp(-(du / 0.006) ** 2)
        cor_v = np.array([1.0, 0.10, 0.0]) * (1 - s['escurece']) + np.array([0.45, 0.06, 0.08]) * s['escurece']
        k = vm[..., None] * (1 - 0.8 * s['preenche'])
        rgb = rgb * (1 - k) + cor_v * k; al = np.maximum(al, k[..., 0])
        H = H + 0.0002 * vm
        if s['escurece'] > 0:   # tecido vermelho-escuro granulado
            k = (np.exp(-(du / (a + 0.0012)) ** 2) * ponta * s['escurece'] * (1 - s['preenche'] * 0.5))[..., None]
            tec = np.array([0.40, 0.08, 0.10]) * (1 + 0.15 * _RUIDO[0][..., None])
            rgb = rgb * (1 - k) + tec * k; al = np.maximum(al, k[..., 0])
    if s['cicatriz'] > 0:
        k = (np.exp(-(du / 0.0022) ** 2) * dentro * s['cicatriz'])[..., None]
        cic = np.array([0.80, 0.38, 0.40])
        rgb = rgb * (1 - k) + cic * k; al = np.maximum(al, k[..., 0])
    al = al * _BORDA
    H = H * _BORDA   # de novo: o relevo dos vasos entra depois e vazava pela borda (EXTEND) como um sulco reto
    return H.astype(np.float32), np.clip(rgb, 0, 1), np.clip(al, 0, 1)

def pontos(f):
    """Curvas do fio em coordenadas locais (u, v, altura acima da pele, raio)."""
    s = estado(f)
    if s['pontos_vis'] <= 0: return []
    R = 0.0006 * s['pontos_vis']
    cur = []
    aperto = suave(f, 110, 158)
    meio = 0.0058 * (1 - aperto) + 0.0036 * aperto
    arco = 0.0022 * (1 - aperto) + 0.0019 * aperto
    n = s['n_pontos']
    for i in range(n):
        vp = V_PONTOS[i]; uc = float(centro_u(vp))
        # trecho visível: entra à esquerda acima, cruza o corte em arco, sai à direita abaixo
        pts = []
        for t in np.linspace(0, 1, 9):
            u = uc - meio + 2 * meio * t
            v = vp - 0.0032 + 0.0064 * t
            h = arco * math.sin(math.pi * t) ** 0.8 + 0.00005   # pontas na pele: fio sob a pele brilha pelo SSS
            pts.append((u, v, h))
        cur.append((pts, R))
        # alça solta pendurada à direita (até o aperto)
        if s['alca'] > 0 and i < n - 1:
            al = s['alca']
            u0, v0 = uc + meio, vp + 0.0032
            # no original a alça não volta por cima do corte: pende para a direita e entra na pele
            # do lado direito, junto do ponto seguinte (o resto passa por baixo, escondido)
            u1, v1 = float(centro_u(V_PONTOS[i + 1])) + meio * 0.7, V_PONTOS[i + 1] + 0.0025
            pts = []
            for t in np.linspace(0, 1, 18):
                b = math.sin(math.pi * t)
                u = u0 + (u1 - u0) * t + al * 0.018 * b ** 0.8
                v = v0 + (v1 - v0) * t - al * 0.008 * b ** 1.2
                pts.append((u, v, 0.00005 + 0.0005 * b))
            cur.append((pts, R * 0.75))
    # fio que segue para a agulha (sai do último ponto para a direita) até o corte da tesoura
    if n and s['cauda'] > 0 and f >= 100:
        vp = V_PONTOS[n - 1] + 0.0032; u0 = float(centro_u(vp)) + meio
        cur.append(([(u0 + 0.0008 * k, vp - 0.0004 * min(k, 3) / 3, 0.0004 + 0.00005 * k) for k in range(0, 80, 4)], R * 0.9))
    elif n and f >= 176:   # ponta cortada
        vp = V_PONTOS[n - 1] + 0.0032; u0 = float(centro_u(vp)) + meio
        cur.append(([(u0 + 0.0008 * k, vp, 0.0004) for k in range(0, 8)], R * 0.9))
    # antes de 100: fio sai do ponto atual para a esquerda (para a agulha, fora do quadro)
    if f < 100:
        if n == 0: u0, v0 = float(centro_u(V_TOPO)) - 0.003, V_TOPO - 0.002
        else: v0 = V_PONTOS[n - 1] - 0.0011; u0 = float(centro_u(v0)) + meio
        cur.append(([(u0 - 0.0016 * k, v0 + 0.0009 * k, 0.0006 + 0.0012 * k) for k in range(0, 60, 3)], R * 0.9))
    return cur

if __name__ == '__main__':
    import cv2, sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ferida'; os.makedirs(out, exist_ok=True)
    fs = [int(x) for x in sys.argv[2:]] or [0, 110, 240, 330, 470, 600, 700, 780, 900]
    tiles = []
    for f in fs:
        H, rgb, al = mapas(f)
        hv = np.clip((H + 0.003) / 0.006, 0, 1)
        c = (rgb * al[..., None] + np.array([0.55, 0.35, 0.28]) * (1 - al[..., None]))
        sh = np.clip(0.6 + 120 * np.gradient(H, axis=1)[..., None] * 1.0, 0.2, 1.4)
        t = np.hstack([np.dstack([hv] * 3), np.clip(c * sh, 0, 1)])
        t = (t[..., ::-1] * 255).astype(np.uint8); cv2.putText(t, str(f), (5, 25), 0, 0.8, (0, 255, 255), 2)
        tiles.append(cv2.resize(t, (t.shape[1] // 2, t.shape[0] // 2)))
    cv2.imwrite(f'{out}/ferida.jpg', np.hstack(tiles))
