"""Monta o relatório HTML (autossuficiente, gráficos embutidos) da desmontagem frame a frame.
Uso: python html_relatorio.py PASTA_RELATORIO SAIDA.html
"""
import sys, json, base64, html, os

pasta, saida = sys.argv[1:3]
R = json.load(open(f"{pasta}/planos.json"))
img = lambda n: "data:image/png;base64," + base64.b64encode(open(f"{pasta}/{n}.png", "rb").read()).decode()
e = html.escape

# O que acontece em cada plano, visto frame a frame por mim (o detector de corte separa Z01–Z03, mas é um movimento só)
VISTO = {
    "Z01": "Fila de soldados de perfil 3/4, rifle na diagonal (posição 'apresentar armas'). Câmera na altura do peito anda de lado (travelling) ao longo da fila: os soldados deslizam para a DIREITA do quadro e um terceiro soldado entra pela esquerda (f3–f6).",
    "Z02": "Continuação do mesmo travelling (não há corte de verdade). De f13 a f18 os soldados LEVANTAM os rifles da diagonal até a mira na horizontal, quase juntos (o da frente um pouco depois).",
    "Z03": "Mesmo movimento contínuo: a câmera passa pelo soldado da frente e gira para trás do ombro dele (f19–f26, borrão forte), vira ponto de vista sobre o rifle com o prisioneiro pequeno ao fundo (f27–f30), clarão na boca do cano (f31) e voa para a frente até o prisioneiro no poste (f32–f36). De f37 a f61 é push-in lento no prisioneiro encapuzado com as balas (vistas de frente, como bolinhas) chegando ao redor dele.",
    "Z04": "Órbita rápida para a esquerda e para cima (f62–f70): as balas giram de 'de frente' para 'de lado'. Depois câmera quase parada no céu (f72–f160) acompanhando as balas em câmera lenta; perto de f100–f130 uma bala vira só rastro e some ('isn't real'). Chicote para baixo no fim (f161–f167).",
    "Z05": "Ponto de vista: mão aberta com a bala de festim na palma; os dedos se fecham e a mão sai.",
    "Z06": "A mão vai até o rifle de um soldado da fila.",
    "Z07": "A mão coloca a bala na câmara do rifle.",
    "Z08": "A mão puxa e fecha o ferrolho.",
    "Z09": "O soldado recebe o rifle com as duas mãos.",
    "Z10": "O soldado vira para a fila segurando o rifle.",
    "Z11": "A fila inteira leva o rifle ao ombro, mira e dispara (clarão e coice perto de 9,8 s).",
    "Z12": "O prisioneiro é atingido (sangue: não copiamos).",
    "Z13": "Soldados mirando; um deles abaixa o rifle e olha.",
    "Z14": "O soldado se vira segurando o rifle.",
    "Z15": "O soldado olha para o próprio rifle, inclina a cabeça, fica em dúvida.",
    "Z16": "Chicote para o deserto vazio.",
    "Z17": "Ponto de vista com dedo apontando; o soldado anda do caminhão até a câmera.",
    "Z18": "O soldado para e encara segurando o rifle.",
    "Z19": "Em casa: abre a porta, pendura o boné, deita, puxa a cordinha da luz, fecha os olhos e dorme.",
}

rows = []
for p in R["planos"]:
    c = p["camera"] or {}
    expr = ", ".join(f"{k} {v:.2f}" for k, v in p["expressoes_top"][:3]) or "—"
    rows.append(f"""<tr><td><b>{p['plano']}</b><br>{p['inicio']:.2f}–{p['fim']:.2f}s<br>{p['n_frames']} frames</td>
<td>{e(p['narracao'])}</td><td>{e(VISTO.get(p['plano'], ''))}</td>
<td>{e(p['enquadramento']['mais_comum'] or '—')}<br><small>início: {e(str(p['enquadramento']['inicio']))}<br>fim: {e(str(p['enquadramento']['fim']))}</small></td>
<td>{e(p['angulo'])}<br><small>horizonte {p['horizonte_y']}</small></td>
<td>{e(', '.join(c.get('tipo', [])))}<br><small>pico {c.get('vel_pico_px_s','—')} px/s · mediana {c.get('vel_mediana_px_s','—')} px/s<br>zoom {c.get('zoom_total_pct','—')}% · roll {c.get('roll_total_graus','—')}°<br>confiança {c.get('confianca_inliers','—')}</small></td>
<td>{e(c.get('curva','—'))}</td>
<td><small>luz {p['imagem']['lum']} · contraste {p['imagem']['contraste']}<br>saturação {p['imagem']['sat']} · temp {p['imagem']['temp']}<br>nitidez mín {p['imagem']['nitidez_min']}</small></td>
<td><small>corpos máx {p['corpos_detectados_max']} · com corpo {p['frames_com_corpo_pct']}%<br>rosto em {p['rostos_frames_pct']}% dos frames<br>{e(expr)}</small></td></tr>""")

r = R["ritmo"]
FICHA = [
    ("f0–f6 (0,00–0,20 s)", "Fila de soldados em perfil 3/4 (vemos frente e lado esquerdo), câmera na altura do peito, horizonte em 44% da altura (levemente abaixo do olhar = câmera um pouco baixa). Soldado da frente ocupa 67% da altura do quadro. Travelling lateral: os soldados andam ~900 px/s para a direita; um novo soldado entra pela esquerda em f3. Borrão de movimento forte no soldado mais perto (parallax: perto anda mais que o fundo).", "Rifle na diagonal à frente do peito; corpos parados; só a câmera anda."),
    ("f7–f18 (0,23–0,60 s)", "O travelling continua, desacelerando (curva ease-out). O horizonte sobe para 37–39% (a câmera inclina um pouco para baixo).", "f13–f18: os 4 soldados levantam o rifle da diagonal para a horizontal de mira, em 6 frames (0,2 s), quase juntos. O rifle gira ~35° em torno da mão de trás."),
    ("f19–f26 (0,63–0,87 s)", "A câmera passa pelo soldado da frente e gira para trás do ombro dele: borrão de chicote (até ~8.000 px/s).", "Soldados parados mirando."),
    ("f27–f30 (0,90–1,00 s)", "Ponto de vista sobre o ombro: ombro camuflado desfocado no canto de baixo à esquerda, mão segurando o rifle que aponta para o centro-direita, prisioneiro pequeno no poste ao fundo (x ≈ 87%, 30% da altura).", "Mão firme no rifle."),
    ("f31 (1,03 s)", "Clarão branco-amarelado na ponta do cano (1 frame) e fumaça.", "Disparo."),
    ("f32–f36 (1,07–1,20 s)", "A câmera voa para a frente até o prisioneiro (push-in muito rápido, com borrão).", "—"),
    ("f37–f61 (1,23–2,04 s)", "Push-in lento e contínuo: poste de x 37% → 56%, topo do poste de 25% → 18% da altura; o prisioneiro cresce ~40%. Fundo desfocado (profundidade de campo rasa).", "Prisioneiro parado, encapuzado, amarrado. 6 balas (vistas de frente, bolinhas de cobre) chegam devagar ao redor dele e crescem."),
    ("f62–f71 (2,07–2,37 s)", "Órbita: pan rápido para a esquerda + tilt para cima, com borrão. O prisioneiro sai pela direita; o céu entra. As balas giram de 'de frente' para 'de lado'.", "—"),
    ("f72–f150 (2,40–5,00 s)", "Câmera baixa olhando para cima (horizonte em 70–80% da altura, só uma faixa de morros desfocados embaixo). Quase parada: deriva de 1–2 px por frame. Balas em câmera lenta andando ~10 px/s para a direita.", "Uma bala do meio se desfaz em rastro de luz entre f100 e f130 e some (\"isn't real\")."),
]
ficha = "".join(f"<tr><td><b>{e(a)}</b></td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in FICHA)

graf = [("01_velocidade_camera", "Azul = velocidade do fundo (a câmera). Laranja = velocidade do personagem dentro do quadro. Os picos acima de 1.000 px/s são os chicotes; os vales, os momentos de respiro. A escala é logarítmica: cada linha é 10× a de baixo."),
        ("02_componentes", "O mesmo movimento separado em horizontal, vertical e zoom. Mostra para que lado cada chicote vai."),
        ("03_curvas_easing", "O 'graph editor' de cada plano: quanto do caminho a câmera já percorreu (0 a 1) ao longo do plano (0 a 1). Reta = velocidade constante; curva que sobe rápido e achata = freia no fim (ease-out); curva que começa achatada = acelera."),
        ("04_luz_cor_borrao", "Luz, saturação e nitidez. As quedas de nitidez marcam o borrão de movimento dos chicotes."),
        ("05_horizonte", "Onde está a linha céu/terra. Abaixo do meio = câmera baixa olhando para cima (as balas no céu); acima = câmera alta olhando para baixo."),
        ("06_duracao_planos", "Quanto dura cada plano (ritmo de montagem)."),
        ("07_personagem", "Cabeça e mãos do personagem principal frame a frame, medidas pelo esqueleto. Mostra quando ele levanta o rifle, vira e se mexe.")]
graficos = "".join(f'<figure><img src="{img(n)}"><figcaption>{e(t)}</figcaption></figure>' for n, t in graf)

doc = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Desmontagem frame a frame — Zack "Blank Round"</title>
<style>
body{{font-family:-apple-system,system-ui,Segoe UI,Roboto,sans-serif;color:#191919;background:#fff;margin:0;line-height:1.5}}
main{{max-width:1100px;margin:auto;padding:20px}}
h1{{font-size:26px;margin:.2em 0}} h2{{font-size:20px;margin-top:2em;border-bottom:1px solid #e6e6e6;padding-bottom:4px}}
.kpi{{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}} .kpi div{{border:1px solid #e6e6e6;border-radius:8px;padding:10px 14px;min-width:120px}}
.kpi b{{display:block;font-size:22px}} .kpi span{{color:#666;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} td,th{{border-bottom:1px solid #eee;padding:6px;vertical-align:top;text-align:left}}
th{{background:#fafafa;position:sticky;top:0}} .scroll{{overflow-x:auto}}
figure{{margin:16px 0}} figure img{{width:100%;border:1px solid #eee;border-radius:6px}} figcaption{{color:#666;font-size:13px}}
.nota{{background:#f6f8fb;border-left:3px solid #257de0;padding:10px 14px;border-radius:4px}}
small{{color:#555}}
</style></head><body><main>
<h1>Desmontagem frame a frame — Zack D Films, "Why One Shooter Gets A Blank Round"</h1>
<p>804 frames · 29,97 fps · 1080×1920 · 26,8 s. Cada frame medido por código; os primeiros 5 s também conferidos por mim frame a frame.</p>

<h2>1. O que foi medido e como</h2>
<ul>
<li><b>Câmera</b>: fluxo óptico denso (DIS) e pontos rastreados (Lucas-Kanade) entre cada par de frames, com RANSAC. Os corpos são retirados do cálculo para medir só o fundo. Saem: deslocamento horizontal e vertical em px/s, zoom (%/s), rotação (roll) e a confiança.</li>
<li><b>Personagem no quadro</b>: o deslocamento dentro das caixas dos corpos. A diferença entre fundo e personagem é o <i>parallax</i>, que diz se a câmera <i>anda</i> (travelling/dolly) ou só <i>gira</i> (pan/tilt).</li>
<li><b>Curva de movimento</b> (graph editor): progresso do caminho da câmera em cada plano, comparado a 6 curvas padrão (linear, ease-in, ease-out, ease-in-out e as versões fortes).</li>
<li><b>Ângulo de câmera</b>: altura da linha céu/terra no quadro. No meio = câmera nivelada; embaixo = câmera baixa olhando para cima (contra-plongée); em cima = câmera alta (plongée).</li>
<li><b>Enquadramento</b>: quais partes do corpo aparecem (pés, joelhos, quadril, ombros), pelo esqueleto de 33 pontos do MediaPipe. Daí vêm plano geral, inteiro, americano, médio, primeiro plano e close.</li>
<li><b>Ação e expressão</b>: até 6 esqueletos por frame (cabeça, ombros, cotovelos, pulsos, quadril, joelhos, pés), até 4 rostos com 52 medidas de expressão (olhos, sobrancelhas, boca) e a direção da cabeça.</li>
<li><b>Luz e cor</b>: luminância, contraste, saturação, temperatura (quente/frio) e nitidez (a queda de nitidez mostra o borrão de movimento).</li>
<li><b>Ritmo</b>: duração de cada plano, cortes por minuto, sincronia com a narração (tempo de cada palavra pelo Scribe).</li>
</ul>
<div class="nota"><b>Limites (honestidade):</b> os personagens do Zack são 3D estilizados. O detector de rosto só pega o rosto em poucos planos (Z05, Z10, Z18, Z19), então a expressão dos outros planos foi lida por mim, olhando os frames. Nos chicotes, o borrão derruba a confiança da câmera para menos de 0,3; ali o número de pico é aproximado e o zoom acumulado pode errar. Por isso os 5 primeiros segundos foram conferidos frame a frame no olho (seção 5). Na cena das balas, o detector de corpo confunde balas com pessoas; esses "corpos" não valem.</div>

<h2>2. Teoria usada para ler o vídeo</h2>
<ul>
<li><b>Tamanho de plano</b>: geral → inteiro → americano → médio → primeiro plano → close → detalhe. Quanto mais perto, mais emoção e menos contexto.</li>
<li><b>Ângulo</b>: contra-plongée (de baixo) engrandece e dá tensão; plongée (de cima) diminui; altura do olhar é neutra. O Zack usa a câmera baixa no céu das balas para dar escala e peso.</li>
<li><b>Movimentos</b>: pan e tilt (a câmera gira no lugar, sem parallax); travelling e dolly (a câmera anda, com parallax); push-in e pull-out (aproxima e afasta); órbita (gira em volta do objeto); roll (inclina o horizonte); chicote/whip (pan tão rápido que borra e serve de transição).</li>
<li><b>Curvas de animação</b> (12 princípios da animação, "slow in / slow out"): nada real começa ou para de uma vez. Ease-out = chega freando; ease-in = sai acelerando. Chicote bom acelera forte e freia forte. Antecipação = um movimento pequeno ao contrário antes da ação; follow-through = o que balança depois que a ação para.</li>
<li><b>Borrão de movimento</b>: com o obturador a 180° (1/60 s a 30 fps), o borrão tem o tamanho de meio frame de deslocamento. Os frames de chicote do Zack mostram esse rastro, e é ele que faz o corte parecer contínuo.</li>
<li><b>Plano-sequência disfarçado</b>: Z01→Z03 é <i>um movimento só</i> (fila → rifle → disparo → voo até o prisioneiro). O detector achou 3 cortes, mas são picos de borrão. É assim que o Zack prende a atenção no primeiro segundo.</li>
<li><b>Ritmo</b>: duração média do plano (ASL) e cortes por minuto. Planos curtos no gancho e mais longos quando a ideia precisa assentar (o céu das balas e o final na cama).</li>
</ul>

<h2>3. Ritmo de montagem</h2>
<div class="kpi">
<div><b>{r['planos']}</b><span>planos (o detector conta 19; Z01–Z03 são um movimento só)</span></div>
<div><b>{r['duracao_media_s']} s</b><span>duração média</span></div>
<div><b>{r['mediana_s']} s</b><span>mediana</span></div>
<div><b>{r['menor_s']}–{r['maior_s']} s</b><span>menor e maior</span></div>
<div><b>{r['cortes_por_minuto']}</b><span>cortes por minuto</span></div>
</div>

<h2>4. Gráficos de movimento, ângulo, luz e personagem</h2>
{graficos}

<h2>5. Ficha exata dos primeiros 5 segundos (o teste que você vai ver)</h2>
<p>Conferida frame a frame (f = número do frame; 30 frames ≈ 1 s).</p>
<div class="scroll"><table><tr><th>Frames</th><th>Câmera e composição</th><th>Personagem / objeto</th></tr>{ficha}</table></div>

<h2>6. Plano a plano (medido)</h2>
<div class="scroll"><table>
<tr><th>Plano</th><th>Narração</th><th>O que acontece (visto)</th><th>Enquadramento</th><th>Ângulo</th><th>Movimento de câmera</th><th>Curva</th><th>Luz e cor</th><th>Corpo e rosto</th></tr>
{''.join(rows)}
</table></div>
<p><small>Dados brutos: <code>_trab/zack_tudo.json</code> (por frame), <code>_trab/zack_camadas.json</code>, <code>cerebro/desmontagens/relatorio_zack_blank/planos.json</code>. Ferramentas: <code>ferramentas/extrair_tudo.py</code>, <code>camadas_movimento.py</code>, <code>relatorio_frames.py</code>.</small></p>
</main></body></html>"""
open(saida, "w").write(doc)
print("ok", os.path.getsize(saida))
