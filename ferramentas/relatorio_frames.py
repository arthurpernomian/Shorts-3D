"""Relatório completo da extração frame a frame (câmera, curvas de movimento, ângulo, enquadramento,
personagens, expressão, luz e cor). Lê o JSON do extrair_tudo.py e gera gráficos PNG + dados por plano.

Uso: python relatorio_frames.py TUDO.json CORTES.json STT.json PASTA_SAIDA
"""
import sys, json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

tudo_p, cortes_p, stt_p, outd = sys.argv[1:5]
os.makedirs(outd, exist_ok=True)
D = json.load(open(tudo_p))
cortes = json.load(open(cortes_p))
stt = json.load(open(stt_p))
FPS = 30000 / 1001
N = len(D)
t = np.array([d["t"] for d in D])
words = [w for w in stt["words"] if w["type"] == "word"]

BLUE, ORANGE, AQUA, YELLOW, MAG = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})

# ---------- câmera ----------
dx = np.array([d["camera"]["dx"] if d["camera"] else np.nan for d in D])
dy = np.array([d["camera"]["dy"] if d["camera"] else np.nan for d in D])
sc = np.array([d["camera"]["escala"] if d["camera"] else np.nan for d in D])
rot = np.array([d["camera"]["rot"] if d["camera"] else np.nan for d in D])
inl = np.array([d["camera"]["inliers"] if d["camera"] else np.nan for d in D])
vel = np.hypot(dx, dy) * FPS                     # px/s (em 1080x1920)
zoomv = (sc - 1) * FPS * 100                     # %/s
nit = np.array([d["imagem"]["nitidez"] for d in D])
lum = np.array([d["imagem"]["lum"] for d in D])
sat = np.array([d["imagem"]["sat"] for d in D])
temp = np.array([d["imagem"]["temp"] for d in D])
cont = np.array([d["imagem"]["contraste"] for d in D])
# horizonte refeito pela borda céu/areia (zack_horizonte.json) e câmera por camadas (zack_camadas.json), se existirem
_hp = tudo_p.replace("_tudo.json", "_horizonte.json")
if os.path.exists(_hp):
    _H = json.load(open(_hp))
    hor = np.array([h[0] if h else np.nan for h in _H]); hang = np.array([h[1] if h else np.nan for h in _H])
else:
    hor = np.array([d["imagem"]["horizonte_y"] if d["imagem"]["horizonte_y"] is not None else np.nan for d in D])
    hang = np.array([d["imagem"]["horizonte_ang"] if d["imagem"]["horizonte_ang"] is not None else np.nan for d in D])
_cp = tudo_p.replace("_tudo.json", "_camadas.json")
if os.path.exists(_cp):
    C = json.load(open(_cp))
    for i, c in enumerate(C):
        fu = c["fundo"]
        if fu and (np.isnan(inl[i]) or fu["inliers"] > inl[i]):
            dx[i], dy[i], sc[i], rot[i], inl[i] = fu["dx"], fu["dy"], fu["escala"], fu["rot"], fu["inliers"]
    fx = np.array([c["frente"]["dx"] if c["frente"] else np.nan for c in C])
    fy = np.array([c["frente"]["dy"] if c["frente"] else np.nan for c in C])
else:
    fx = fy = np.full(N, np.nan)
sc = np.clip(sc, 0.9, 1.1)
vel = np.hypot(dx, dy) * FPS
zoomv = (sc - 1) * FPS * 100
velf = np.hypot(fx, fy) * FPS
ncorp = np.array([len(d["corpos"]) for d in D])
nrost = np.array([len(d["rostos"]) for d in D])

EASES = {
    "linear (velocidade constante)": lambda u: u,
    "ease-in (acelera)": lambda u: u ** 2,
    "ease-out (freia)": lambda u: 1 - (1 - u) ** 2,
    "ease-in-out (acelera e freia)": lambda u: 3 * u ** 2 - 2 * u ** 3,
    "ease-out forte (chicote que freia)": lambda u: 1 - (1 - u) ** 4,
    "ease-in forte (dispara no fim)": lambda u: u ** 4,
}


def tamanho_plano(corpos):
    """Classifica o enquadramento pelo maior corpo visível (pontos do MediaPipe)."""
    if not corpos:
        return None, None
    best = None
    for c in corpos:
        vis = [p for p in c if p[3] > 0.5]
        if len(vis) < 4:
            continue
        ys = [p[1] for p in vis]
        h = max(ys) - min(ys)
        tem = lambda ids: all(c[i][3] > 0.5 and 0 <= c[i][1] <= 1 for i in ids)
        if tem([27, 28]):
            nome = "geral (corpo inteiro pequeno)" if h < 0.35 else "plano inteiro (corpo todo)"
        elif tem([25, 26]):
            nome = "plano americano (até o joelho)"
        elif tem([23, 24]):
            nome = "plano médio (até a cintura)"
        elif tem([11, 12]):
            nome = "primeiro plano (peito para cima)"
        else:
            nome = "close"
        if best is None or h > best[1]:
            best = (nome, h)
    return best if best else (None, None)


def angulo_camera(hy):
    if hy is None or np.isnan(hy):
        return "sem horizonte visível"
    # câmera nivelada: horizonte no meio. Horizonte baixo => câmera olha para cima (contra-plongée).
    if hy > 0.60:
        return "câmera baixa, olhando para cima (contra-plongée)"
    if hy < 0.30:
        return "câmera alta, olhando para baixo (plongée)"
    return "altura do olhar (câmera quase nivelada)"


planos = []
for i, (a, b) in enumerate(cortes):
    idx = np.arange(a + 1, b)
    ok = idx[~np.isnan(dx[idx])]
    p = {"plano": f"Z{i+1:02d}", "frames": [a, b - 1], "inicio": round(a / FPS, 3), "fim": round(b / FPS, 3),
         "duracao_s": round((b - a) / FPS, 3), "n_frames": b - a}
    p["narracao"] = " ".join(w["text"] for w in words if w["start"] < b / FPS and w["end"] > a / FPS)
    if len(ok):
        cx, cy = np.nancumsum(dx[ok]), np.nancumsum(dy[ok])
        cz = np.nancumprod(sc[ok])
        v = vel[ok]
        dist = np.nancumsum(np.hypot(dx[ok], dy[ok]))
        p["camera"] = {
            "desloc_x_px": round(float(cx[-1]), 1), "desloc_y_px": round(float(cy[-1]), 1),
            "caminho_px": round(float(dist[-1]), 1), "zoom_total_pct": round(float((cz[-1] - 1) * 100), 2),
            "roll_total_graus": round(float(np.nansum(rot[ok])), 2),
            "vel_media_px_s": round(float(np.nanmean(v)), 1), "vel_mediana_px_s": round(float(np.nanmedian(v)), 1),
            "vel_pico_px_s": round(float(np.nanmax(v)), 1), "pico_em_pct_do_plano": round(float((ok[np.nanargmax(v)] - a) / (b - a) * 100), 1),
            "confianca_inliers": round(float(np.nanmean(inl[ok])), 2),
        }
        mx = max(abs(cx[-1]), abs(cy[-1]))
        z = (cz[-1] - 1) * 100
        tipos = []
        if np.nanmax(v) > 1500:
            tipos.append("chicote (whip)")
        if abs(z) > 4:
            tipos.append("push-in / zoom para dentro" if z > 0 else "pull-out / afasta")
        if abs(cx[-1]) > 60:
            tipos.append("pan/travelling para a " + ("esquerda" if cx[-1] > 0 else "direita"))
        if abs(cy[-1]) > 60:
            tipos.append("tilt/pedestal para " + ("cima" if cy[-1] > 0 else "baixo"))
        if abs(np.nansum(rot[ok])) > 2:
            tipos.append("roll (gira)")
        if not tipos:
            tipos.append("quase parada (só micro-movimento)" if p["camera"]["caminho_px"] > 15 else "parada")
        p["camera"]["tipo"] = tipos
        # curva de movimento (easing) — progresso normalizado do caminho
        if dist[-1] > 20 and len(dist) >= 4:
            u = np.linspace(0, 1, len(dist) + 1)[1:]
            s = dist / dist[-1]
            erros = {k: float(np.sqrt(np.mean((f(u) - s) ** 2))) for k, f in EASES.items()}
            k = min(erros, key=erros.get)
            p["camera"]["curva"] = k
            p["camera"]["curva_erro"] = round(erros[k], 3)
            p["_curva"] = (u.tolist(), s.tolist())
    else:
        p["camera"] = None
    # imagem
    rr = slice(a, b)
    p["imagem"] = {"nitidez_media": round(float(nit[rr].mean()), 1), "nitidez_min": round(float(nit[rr].min()), 1),
                   "lum": round(float(lum[rr].mean()), 1), "contraste": round(float(cont[rr].mean()), 1),
                   "sat": round(float(sat[rr].mean()), 1), "temp": round(float(temp[rr].mean()), 1)}
    hy = np.nanmedian(hor[rr]) if np.any(~np.isnan(hor[rr])) else None
    p["horizonte_y"] = round(float(hy), 3) if hy is not None else None
    p["horizonte_inclinacao"] = round(float(np.nanmedian(hang[rr])), 1) if np.any(~np.isnan(hang[rr])) else None
    p["angulo"] = angulo_camera(hy)
    # enquadramento
    tams = [tamanho_plano(D[f]["corpos"]) for f in range(a, b)]
    nomes = [x[0] for x in tams if x[0]]
    p["enquadramento"] = {"inicio": tams[0][0], "fim": tams[-1][0],
                          "mais_comum": max(set(nomes), key=nomes.count) if nomes else "sem pessoa detectada"}
    p["corpos_detectados_max"] = int(ncorp[rr].max())
    p["frames_com_corpo_pct"] = round(float((ncorp[rr] > 0).mean() * 100), 1)
    # posição do personagem principal (centro do quadril) no início e no fim
    def centro(f):
        cs = D[f]["corpos"]
        if not cs:
            return None
        c = max(cs, key=lambda c: (max(q[1] for q in c) - min(q[1] for q in c)))
        return [round((c[11][0] + c[12][0]) / 2, 3), round((c[0][1]), 3)]
    p["personagem_pos_inicio"] = centro(a)
    p["personagem_pos_fim"] = centro(b - 1)
    # expressão
    ex = {}
    yaws = []
    for f in range(a, b):
        for r in D[f]["rostos"]:
            for k2, v2 in r["expr"].items():
                if k2 == "_neutral":
                    continue
                ex[k2] = max(ex.get(k2, 0), v2)
            if r["yaw_pitch_roll"]:
                yaws.append(r["yaw_pitch_roll"])
    p["rostos_frames_pct"] = round(float((nrost[rr] > 0).mean() * 100), 1)
    p["expressoes_top"] = sorted(ex.items(), key=lambda x: -x[1])[:6]
    if yaws:
        y = np.array(yaws)
        p["cabeca_yaw"] = [round(float(y[:, 0].min()), 1), round(float(y[:, 0].max()), 1)]
        p["cabeca_pitch"] = [round(float(y[:, 1].min()), 1), round(float(y[:, 1].max()), 1)]
    planos.append(p)

# ---------- ritmo de montagem ----------
dur = np.array([p["duracao_s"] for p in planos])
ritmo = {"planos": len(planos), "duracao_media_s": round(float(dur.mean()), 2), "mediana_s": round(float(np.median(dur)), 2),
         "menor_s": round(float(dur.min()), 2), "maior_s": round(float(dur.max()), 2),
         "cortes_por_minuto": round(len(planos) / (N / FPS) * 60, 1),
         "cortes_nos_primeiros_3s": int(sum(1 for a, b in cortes if 0 < a / FPS <= 3))}

# ---------- gráficos ----------
def faixas(ax):
    for i, (a, b) in enumerate(cortes):
        if i % 2:
            ax.axvspan(a / FPS, b / FPS, color="#f3f3f3", zorder=0, lw=0)
        ax.text((a + b) / 2 / FPS, 1.01, f"Z{i+1}", transform=ax.get_xaxis_transform(), ha="center", fontsize=7, color=INK2)


def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(f"{outd}/{nome}.png")
    plt.close(fig)


fig, ax = plt.subplots(figsize=(13, 3.6))
faixas(ax)
ax.plot(t, vel, color=BLUE, lw=1.6, label="fundo (câmera)")
ax.plot(t, velf, color=ORANGE, lw=1.2, label="personagem no quadro")
ax.legend(loc="upper right", frameon=False)
ax.set_ylabel("velocidade (px/s)")
ax.set_xlabel("tempo (s)")
ax.set_yscale("symlog", linthresh=100)
ax.set_title("1. Velocidade da câmera frame a frame (fundo cinza alternado = planos)", loc="left", color=INK)
salvar(fig, "01_velocidade_camera")

fig, axs = plt.subplots(3, 1, figsize=(13, 7.5), sharex=True)
for ax in axs:
    faixas(ax)
axs[0].plot(t, dx * FPS, color=BLUE, lw=1.4); axs[0].set_ylabel("horizontal px/s\n(+ = imagem vai p/ direita)")
axs[1].plot(t, dy * FPS, color=BLUE, lw=1.4); axs[1].set_ylabel("vertical px/s\n(+ = imagem desce)")
axs[2].plot(t, zoomv, color=BLUE, lw=1.4); axs[2].set_ylabel("zoom %/s\n(+ = aproxima)")
axs[2].set_xlabel("tempo (s)")
for ax in axs[:2]:
    ax.set_yscale("symlog", linthresh=100)
axs[0].set_title("2. Componentes do movimento: horizontal, vertical e zoom", loc="left", color=INK)
salvar(fig, "02_componentes")

# curvas por plano (graph editor)
com = [p for p in planos if "_curva" in p]
cols = 5
rows = math.ceil(len(com) / cols)
fig, axs = plt.subplots(rows, cols, figsize=(14, 2.6 * rows))
axs = np.array(axs).ravel()
for ax, p in zip(axs, com):
    u, s = p["_curva"]
    ax.plot([0] + u, [0] + s, color=BLUE, lw=2)
    f = EASES[p["camera"]["curva"]]
    uu = np.linspace(0, 1, 50)
    ax.plot(uu, f(uu), color=INK2, lw=1, ls="--")
    ax.set_title(f'{p["plano"]}  {p["duracao_s"]:.2f}s\n{p["camera"]["curva"].split(" (")[0]}', fontsize=9, color=INK)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
for ax in axs[len(com):]:
    ax.axis("off")
fig.suptitle("3. Curva de movimento de cada plano (azul = medido, tracejado = curva padrão mais próxima)", x=0.01, ha="left", color=INK)
salvar(fig, "03_curvas_easing")

fig, axs = plt.subplots(3, 1, figsize=(13, 7), sharex=True)
for ax in axs:
    faixas(ax)
axs[0].plot(t, lum, color=BLUE, lw=1.4); axs[0].set_ylabel("luminância (0–100)")
axs[1].plot(t, sat, color=BLUE, lw=1.4); axs[1].set_ylabel("saturação (0–100)")
axs[2].plot(t, nit, color=BLUE, lw=1.4); axs[2].set_ylabel("nitidez\n(baixa = borrão)"); axs[2].set_yscale("log")
axs[2].set_xlabel("tempo (s)")
axs[0].set_title("4. Luz, cor e borrão de movimento", loc="left", color=INK)
salvar(fig, "04_luz_cor_borrao")

fig, ax = plt.subplots(figsize=(13, 3.2))
faixas(ax)
ax.plot(t, hor, color=BLUE, lw=1.6, label="altura do horizonte")
ax.axhline(0.5, color=INK2, lw=1, ls="--")
ax.text(t[-1], 0.5, " meio do quadro", va="center", fontsize=8, color=INK2)
ax.set_ylim(1, 0); ax.set_ylabel("horizonte (0 = topo, 1 = base)"); ax.set_xlabel("tempo (s)")
ax.set_title("5. Linha do horizonte: abaixo do meio = câmera baixa olhando para cima", loc="left", color=INK)
salvar(fig, "05_horizonte")

fig, ax = plt.subplots(figsize=(13, 3))
cores = [BLUE if i % 2 == 0 else ORANGE for i in range(len(planos))]
ax.bar([p["plano"] for p in planos], dur, color=BLUE, width=0.7)
for i, d in enumerate(dur):
    ax.text(i, d + 0.05, f"{d:.2f}", ha="center", fontsize=8, color=INK)
ax.set_ylabel("duração (s)")
ax.set_title("6. Ritmo de montagem: duração de cada plano", loc="left", color=INK)
salvar(fig, "06_duracao_planos")

# 7. trajetória do personagem principal (cabeça e pulsos)
def maior(cs):
    return max(cs, key=lambda c: (max(q[1] for q in c) - min(q[1] for q in c))) if cs else None
nx, ny, lwy, rwy = [], [], [], []
for d in D:
    c = maior(d["corpos"])
    if c is None:
        nx.append(np.nan); ny.append(np.nan); lwy.append(np.nan); rwy.append(np.nan); continue
    nx.append(c[0][0]); ny.append(c[0][1]); lwy.append(c[15][1] if c[15][3] > 0.4 else np.nan); rwy.append(c[16][1] if c[16][3] > 0.4 else np.nan)
fig, axs = plt.subplots(2, 1, figsize=(13, 5.5), sharex=True)
for ax in axs:
    faixas(ax)
axs[0].scatter(t, nx, s=6, color=BLUE, label="cabeça x"); axs[0].scatter(t, ny, s=6, color=ORANGE, label="cabeça y")
axs[0].set_ylabel("posição no quadro (0–1)"); axs[0].legend(frameon=False, loc="upper right")
axs[1].scatter(t, lwy, s=6, color=AQUA, label="pulso esquerdo y"); axs[1].scatter(t, rwy, s=6, color=MAG, label="pulso direito y")
axs[1].set_ylabel("altura do pulso (0 = topo)"); axs[1].invert_yaxis(); axs[1].legend(frameon=False, loc="upper right")
axs[1].set_xlabel("tempo (s)")
axs[0].set_title("7. Personagem principal: cabeça e mãos frame a frame (esqueleto MediaPipe)", loc="left", color=INK)
salvar(fig, "07_personagem")

json.dump({"ritmo": ritmo, "planos": [{k: v for k, v in p.items() if not k.startswith("_")} for p in planos]},
          open(f"{outd}/planos.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(ritmo, ensure_ascii=False))
for p in planos:
    c = p["camera"] or {}
    print(p["plano"], p["duracao_s"], c.get("tipo"), c.get("curva"), c.get("vel_pico_px_s"), c.get("zoom_total_pct"),
          p["angulo"], p["enquadramento"]["mais_comum"], p["corpos_detectados_max"], p["rostos_frames_pct"], p["expressoes_top"][:2])
