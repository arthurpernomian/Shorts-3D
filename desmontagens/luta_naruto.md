# Desmontagem: referências de luta do stickman (16/12/2026)

Referências do dono: "A luta precisa de mais ação [...] Até o efeito da camera, speed ramping, a fluidez dos movimentos [...] Os efeitos de poder realistas e chamativos".

| Ref. | Vídeo | Frames | Como foi examinado |
|---|---|---|---|
| T | Gravação de tela de uma edição (marca "TIMISE"), 1684x890, 30 fps | 525 | Todos medidos por programa e todos lidos em folhas de frames consecutivos |
| K | Naruto Storm 4, golpe em equipe da Akatsuki, 1080p, 30 fps | 1284 | Todos medidos por programa e todos lidos em folhas de frames consecutivos |
| S | Naruto Storm 4, luta em trio, 720p, 29,97 fps | 12638 | Todos medidos por programa; leitura visual só por amostra (1 a cada 12 s) |

Programa: `ferramentas/stickman/medir_luta.py`. Dados por frame em `dados/luta_timise.json`, `luta_akatsuki.json` e `luta_storm4.json` (câmera, ação, troca, brilho, saturação, corte, frame repetido). Gráficos: `producoes/stickman_raiva/GRAFICOS_MOVIMENTO.html`.
Personagens, nomes e marcas não são copiados. Só a linguagem de movimento, câmera e efeito.

## Os 11 itens da ficha

1. **Esqueleto.** Lido frame a frame à mão em um golpe (T, frames 199 a 222). Posição do punho, em % da largura: carregado em 63,5% do frame 213 ao 217; contato em 47% no 218; segura até o 222. Esqueleto completo de todos os frames: **não medido** (exige detector de pose, que não está instalado).
2. **Rosto.** T 17 a 21: sobrancelha baixa, boca fechada, depois dentes à mostra no avanço. K 500 a 530 e 980 a 1000: close só dos olhos, parado, antes do poder maior.
3. **Modelo.** Desenho com contorno; nada a aproveitar, porque o nosso boneco é próprio.
4. **Luz.** K: a luz do poder vira a luz principal. Brilho médio cai de 114 para 34 quando o fogo está no auge (frames 38 a 60): o cenário apaga, e só o fogo ilumina.
5. **Lente e acabamento.** Desfoque radial e borda escura nos 2 ou 3 primeiros frames de cada impacto; nítido logo depois. Separação de cores na borda só no golpe maior (T 355 a 358).
6. **Câmera.** T: altura do peito, plano da cintura para cima, o lado da luta troca a cada corte. Plano mediano de 15 frames (o detector marca alguns clarões como corte, então o valor real é um pouco maior). Trajetória 3D: **não resolvida**, porque os planos são curtos e desenhados.
7. **Cenário.** Simples e distante: campo, árvores, céu. Folhas, grama e poeira passam na frente e dão velocidade.
8. **Áudio.** T: batida medida em 124 BPM (ou 62). Faixas separadas: **não feito**, porque a música do nosso vídeo é outra.
9. **Tempo.** Carga segurada 5 a 6 frames → travessia em 1 frame → contato segurado 4 frames → recolhe em 3 ou 4. Em sequência, um golpe a cada 5 a 10 frames. Em 76% dos frames de T quase não há movimento do personagem; as rajadas duram 1 a 3 frames.
10. **Objetos que mudam.**
    - Rastro do golpe: meia-lua branca que nasce com o golpe e some em 3 a 5 frames.
    - Estrela de impacto: chapada, branca, 8 a 12 pontas irregulares; muda de desenho a cada frame e dura 3 a 5.
    - Aura (K 24 a 66): começa azul, explode branca no chão no frame 31, vira laranja no 37.
    - Explosão (K 534 a 575): branco total por 2 ou 3 frames → coluna branca fina → coluna se alarga em tornado.
    - Tornado: miolo amarelo-claro, faixas escuras que giram, fios brancos finos em volta.
    - Empurrão (K 975 a 1034): 25 frames de close com luz subindo por baixo, corte para plano bem aberto, branco que cresce por 40 frames, pedaços escuros passando pela câmera.
11. **Material.** Fogo: branco no miolo, amarelo, laranja, vermelho-escuro na ponta; borda difusa. O personagem fica em silhueta na frente dele.

## O que isso mudou no nosso boneco
Está em `ferramentas/stickman/corpo.py` e `luta2.py`. Nosso soco no frame 199, medido do mesmo jeito: parado em 0 até 2 frames antes, 0,15 no frame anterior, 1 no contato, seguro por 3 frames. Na versão 1 ele levava 5 frames para atravessar.
