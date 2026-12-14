# Samurai 15 s: o que aprendi em cada versão

## v1 e v2 (rejeitadas: "está completamente diferente")
- Personagens e cenários foram modelados em código (Three.js). O resultado ficou simples, sem textura, e o estilo era outro.
- **Lição:** o visual do Rick e do padrão aprovado vem de imagens geradas por IA, e não de modelagem procedural. Código não chega nesse nível de textura nem de luz.

## v3 (`ferramentas/v3/`)
**Como foi feita:**
- As imagens foram geradas pelo dono no ChatGPT a partir de `PROMPTS_CHATGPT.md`.
- A animação é feita por código, frame a frame, com as medidas do original.

**Etapas do código:**
1. **Recorte** (`recortes.py`): tira o fundo verde #00FF00, que nas imagens do ChatGPT recorta limpo, e mede a cabeça branca de cada personagem para usar como âncora.
2. **Câmera** (`camera.py`): acumula as medidas de cada frame (dx, dy, escala, rotação). Cada cenário é posicionado no frame de referência do esboço e segue essa cadeia medida.
3. **Personagens:** a cabeça vai para a trilha medida no original (posição e diâmetro). Braços, pernas, mãos e rosto são desenhados por código em cada frame.
4. **Luz** (`casar_luz`): brilho, saturação e temperatura de cada frame são igualados às medidas do frame original (`bri`, `sat`, `temp`).
5. **Paralaxe:** no plano da muralha, o fundo (céu e lua) fica parado e a muralha sobe com o herói. A imagem foi separada em duas camadas pela linha do parapeito, e a curva da subida é a trilha da cabeça.
6. **Lua:** a lua gerada caiu fora da posição medida. Foi coberta com um pedaço de céu e recolocada no ponto medido.
7. **Trocas entre cenários:** a lua de um cenário fica alinhada com a lua do outro, para não aparecerem duas luas na fusão.

**Para a próxima recriação:**
- **Proporção dos personagens:** o ChatGPT gera corpos mais longos que os do original. O código encurta o corpo abaixo do pescoço; também vale pedir isso já no prompt: "body only as tall as the head".
- **Posição dos elementos:** pedir lua, horizonte e fogueira em porcentagem funciona só de forma aproximada. Conte com reposicionar por código.
- **Movimento contínuo de câmera:** quando a câmera atravessa vários lugares (grua da fogueira até o alto, depois voo sobre a vila), uma imagem por lugar não basta. Peça também a vista intermediária, ou a mesma cena em duas distâncias.
- **Personagens separados no fundo verde:** sem braços e com o rosto em branco, como foram pedidos, eles funcionaram bem. Braços e expressões saem iguais ao original porque são desenhados por código com as medidas.

## v3.1: esqueleto medido frame a frame
- `ferramentas/v3/esqueleto.py` mede mãos, pés, quadril e bomba de cada personagem. Usa sementes marcadas à mão e fluxo óptico (LK) para frente e para trás entre elas, com recurso linear se o rastreio fugir mais de 90 px. O resultado vai para `desmontagens/dados/samurai_esqueleto.json`.
- O compositor (`compor.py`) lê esse arquivo: a inclinação do corpo, as mãos, os pés e a bomba seguem a medição, e não mais poses estimadas.
- Proporção medida no original, em diâmetros de cabeça:
  - herói: do centro da cabeça ao quadril, 1,3; do quadril ao pé, 1,4;
  - capitão: do centro da cabeça ao quadril, 1,45.
  - O ChatGPT tende a fazer o corpo com 2+ cabeças. **Sempre anexe um guia desenhado com as medidas** (`anexos/G1`, `G2`) e dê os números no prompt.
- Câmera contínua (grua e voo): com uma imagem só em cada ponta, a fusão denuncia o corte. **Peça vistas intermediárias**, uma a cada ~15 frames de movimento grande, com a lua na mesma posição medida.

## v3.2: imagens v2 integradas
- **Proporção.** Mesmo com o guia desenhado e os números no prompt, o ChatGPT fez o corpo maior que o pedido: o herói ficou com 1,83 cabeça do centro ao quadril, contra 1,32 no original. A solução é a `RigV2` (`compor.py`):
  - corta a imagem no pescoço;
  - reescala só o corpo até a medida do original (centro→quadril e largura, em cabeças);
  - recalcula ombros e quadris pelo contorno.
  - **Corrigir no código vale mais que pedir outra rodada.**
- **Distância de cenário.** O ChatGPT não respeita "a meia distância" (a F2m saiu mais perto que a F2b). Peça posições em % da largura e da altura e a distância entre dois objetos em % da largura (ver PROMPTS v3).
- **Placas presas ao chão medido.** Marque à mão dois pontos do cenário em alguns frames do original (banco e fogueira, `MARCAS_ACAMP`). Cada placa é posicionada para esses pontos caírem no mesmo lugar (`ancorada()`). O rastreio automático por cor pega luzes erradas: marcar à mão é mais confiável.
- **Lua única.** A lua do original foi medida em todos os frames (`desmontagens/dados/samurai_lua.json`, com filtro de saltos). A lua é apagada de cada placa (inpaint) e desenhada uma vez só, no ponto e no tamanho medidos. Assim não há lua dupla nas fusões, e a lua fica igual à do original.
- **Margem desfocada.** Para reduzir uma placa até a escala medida sem borda vazia, use `placa_ext()`: espelho com desfoque forte. Espelho nítido mostra nuvens em "borboleta".
- **Elenco.** O original tem 3 soldados: o vermelho em pé e dois sentados. A posição e o tamanho de cada um vieram da medição do frame 95.
- **Rosto e costas no final.** Conferido frame a frame: costas em 373–404 e 441–457, rosto virado em 405–440, de frente a partir do 458.
- **Ferramenta de checagem:** `python3 ferramentas/v3/comparar.py SAIDA.jpg f1 f2 ...` monta original | recriação lado a lado.

## v4: Blender com câmera 3D resolvida no original + personagens lisos
**Por que mudou.** O dono rejeitou a v3.2 por três coisas que o 2,5D não resolve: o afastamento da câmera (sem paralaxe real), a bomba que deforma o chão (o sulco) e as expressões. Com fotos paradas não há como a câmera atravessar o espaço; com cenário 3D há.

**Câmera 3D resolvida no original** (`ferramentas/v4/resolver_camera2.py`):
- Observações frame a frame: cabeças dos 3 soldados (círculos brancos detectados automaticamente, `samurai_cabecas_acamp.json`), banco e fogueira marcados à mão, centro e diâmetro da bomba, e a **linha do sulco** em 8 frames.
- Incógnitas: posição (x, y, z), guinada e inclinação da câmera em cada frame; um campo de visão único; posições do acampamento; trilha da bomba. Mínimos quadrados com suavidade, limites físicos e Jacobiano esparso (sem ele o ajuste leva mais de 10 min; com ele, 2–4 min).
- **Lições:**
  - sem limites físicos o ajuste cai em soluções absurdas (lente de 147°, soldado a 200 m);
  - só as cabeças não fixam a lente: o custo quase não muda entre 70° e 85°. A **linha do sulco** (uma reta longa no chão) foi o que fixou a perspectiva e corrigiu a trilha da bomba, que tinha saído espelhada;
  - o brilho da fogueira entra como "cabeça" na detecção: filtrar por altura de tela;
  - cabeças distantes (20–40 px) precisam de limiares próprios; sem elas a guinada do início do plano fica extrapolada e o acampamento sai fora do lugar.
- Resultado: erro médio de 1–9 px por frame. A câmera começa a 0,2 m do chão e ~23 m antes do banco, sobe para ~0,6 m e para a ~7 m; de 120 em diante recua e sobe (o afastamento).

**Cenário** (`cena2.py`, `cena1.py`):
- Modelos CC0 do Poly Haven, baixados por `polyhaven.py` (o servidor recusa o User-Agent padrão do urllib: usar um genérico). Árvores do Poly Haven têm 0,5–1 GB: não servem. Tufos de capim ocupam vários metros: manter longe das posições da câmera.
- **Sulco:** uma faixa de malha fina em volta da trilha da bomba é deformada em cada frame só atrás da bomba (canal + bordas levantadas), com um atributo que escurece o fundo. A operação booleana para abrir o buraco no chão falhou; a solução foi uma faixa larga (±40 m) que cobre todo o chão visível, com um plano 1 cm abaixo para o resto.
- **Céu:** render com fundo transparente. O céu é composto em 2D com uma imagem aprovada (F2a2, F1_morro) projetada pela direção de cada pixel, então **gira junto com a câmera 3D**. A lua é desenhada na trilha medida.
- **Chamas e lanterna:** com AgX, emissão forte vira branco. Desenhar a chama e a lanterna em 2D na composição e deixar no Blender só a luz delas.
- **Cor por frame:** a cor média do original foi medida em todos os frames (`samurai_cor.json`: chão de baixo, meio, topo). O compositor aplica um ganho por canal, suavizado em 9 frames, para o chão bater com o original, e um ganho próprio para o céu de cada plano.

**Personagens lisos** (`boneco.py`, `rosto.py`):
- Desenho vetorial com skia, em unidades de diâmetro da cabeça; proporções medidas.
- No original, o rosto branco domina: cabelo e chapéu são uma calota pequena no topo. Olhos, boca e sobrancelhas são cerca de 30% maiores do que parece à primeira vista.
- Vocabulário de expressões medido frame a frame: tédio, feliz (^^), pontos, susto, aperto (> <), fechado, alívio, bravo. Bocas: linha, sorriso de canto, "o", aberta, sorriso com dentes, dentes em grade, grito. Extras: gota de suor, tremor e **veia de raiva vermelha em "#"** (quatro lóbulos cheios com contorno, que pulsam).
- Plano 1: o herói segue o esqueleto medido (mãos, quadril, pés, bomba) e a trilha da cabeça. Plano 2: os soldados ficam nos pontos 3D do acampamento resolvidos com a câmera, com a linha do tempo de expressões medida (riso → pontos → susto com tremor).

**Planos 3–6 (v4)**
- **Medir a câmera antes de montar o mundo.** A primeira versão do voo foi montada "de olho" numa escala de 1 km e saiu errada. Do 128 ao 140, a posição saiu da cabeça do soldado vermelho (posição na tela + diâmetro de 0,48 m, orientação pela lua). Resultado: a câmera **recua e sobe** (12 m de altura, 22 m atrás) antes de disparar para a frente. O mundo do original é compacto: morro a ~95 m, vila A a ~290 m, muralha a ~360 m.
- **Lua parada na tela = câmera sem giro.** No plano 4 a lua fica no mesmo pixel (686, 637) em todos os frames, então só a posição muda. A posição saiu da cabeça do herói (0,5 m). A câmera desce até ~0,8 m acima do adarve.
- **O detector da lua pega a cabeça do herói** (rosto branco redondo do mesmo tamanho): conferir a trilha nos frames em que o herói entra (193, 194, 198, 199).
- **Muralha medida:** adarve em z 1,2, parapeito até 2,0 e ameias até 2,6. O herói fica no adarve, com o parapeito atrás dele, e a câmera chega por cima do parapeito.
- **Tempo de render:** o log do Blender mostra o tempo **acumulado** desde o início, não por frame. A montagem do plano 3 (dezenas de milhares de instâncias) leva ~3 min; cada frame, ~12 s. Pontinhos emissivos em massa devem ter `material.cycles.emission_sampling = 'NONE'`.
- **Tenda (planos 5–6):** cenário no Blender (lona em duas águas com caibros, abertura no fundo, tapete desenhado em código, adereços simples). Personagens 2D nas trilhas e esqueletos medidos. Expressões levantadas em folhas de rostos a cada 3 frames (`rostos5`, `rostos6`). A boca do capitão abre e fecha com as palavras da transcrição.
- **Rostos brancos.** No original o rosto é branco (~248, 245, 249). Não multiplicar a cor dos personagens pelo ganho de cor do cenário.
- **Céu do original:** azul-acinzentado, de pouco contraste. A imagem aprovada tinha roxo e contraste forte: baixar a saturação para 40% e o contraste para 70% (`suaviza_ceu`).

## v4.1: pele dos personagens no padrão aprovado (`ferramentas/v4/pele.py`)
**Avaliação do dono sobre os bonecos lisos da v4:** "muito simples, sem textura, sem contorno". Ele perguntou o que faltou pedir. **Não faltou nada no pedido nem nos prompts:** as imagens B1n, B2n, B3n e B4n já estavam no padrão. O erro foi de método: a v4 redesenhou os personagens inteiros em código, repetindo o erro da v1/v2.
- **Regra:** o código controla pose, rosto e membros (o que precisa ser frame a frame). A aparência (cabelo, chapéu, roupa, textura, contorno) vem das imagens aprovadas.
- **Como funciona:** `pele.py` tira o verde, separa cada personagem e mede três coisas: o rosto (círculo ajustado às bordas da metade de baixo do rosto branco; o cabelo cobre a de cima), a linha do pescoço (a mais estreita entre 35% e 70% da altura) e a base do corpo (a largura cai à metade, onde começam as pernas desenhadas na imagem, que são cortadas).
  - A cabeça vai para o centro da cabeça medido, na escala em que o rosto mede `d`.
  - O corpo vai de 0,42 `d` até o quadril medido, com a largura medida no original (`larg` do ELENCO, ~0,7–0,8 `d`). Uma folga de 25% na largura deixou o corpo em forma de ovo, 37% mais largo que a cápsula do original (frame 230): a largura vem exata.
  - De costas não há rosto: ajusta-se um círculo à bola do cabelo, que fica cerca de 12% maior que o rosto.
  - A imagem espelha quando o personagem olha para a esquerda.
  - Medidas e recortes ficam em `_trab/v4/pele/`; a conferência é `python3 ferramentas/v4/pele.py`.
- **Membros no padrão:** tinta marrom-escura (30, 20, 18), com espessura de 0,085 `d` (antes 0,05), mãos em bola de 0,14 `d` e um brilho fosco ao longo do traço.
- `PELE=0` no ambiente volta ao boneco liso, para comparar.
- **Conferência obrigatória:** compare personagens e cenários também com o padrão aprovado (`assets/estilo/`), e não só com o vídeo de referência.

## v4.1: vala, bomba e chão do plano 2 (o dono: "a bomba não vai deformar o chão")
- **O defeito vinha da v4:** o plano de chão distante ficava a −1 cm e passava por cima da vala, que tem 10 cm de fundura. Só a borda levantada aparecia, e a vala parecia um rebaixo raso e claro.
  - **Correção:** o plano distante foi para −13 cm.
  - **Como achar:** um raio de cima para baixo no meio da vala (`scene.ray_cast`) mostra qual objeto a câmera vê de fato. Conferir assim toda deformação de malha.
- **O atributo de malha (`fundo`) não chegava ao render no Blender 5.** O escurecimento passou a vir da altura z no próprio material: fundo quase preto abaixo de −6 cm e parede marrom-avermelhada entre −0,5 e −3 cm.
- **Medido no original:**
  - a vala começa no frame 47 (no 44 a bomba ainda rola em chão plano);
  - largura ≈ 0,8 do raio da bomba (meia-largura 0,4 `RB`), fundura ≈ 1,15 `RB`;
  - paredes quase verticais, em blocos com largura própria;
  - torrões pequenos e esparsos dos dois lados.
- **Bomba do original:** ferro escuro brilhante, facetado e amassado, com uma placa quadrada rebitada. Não é uma esfera lisa.
- **Chão do original:** liso e escuro, quase sem textura. Textura de terra forte (Poly Haven) deixou o chão enrugado demais; ela entra com 22% de mistura e relevo de 0,15.
- **Lição geral:** conferir a **superfície** (textura, material, detalhe) lado a lado em recortes de tamanho real, e não só posição, câmera e cor média. A miniatura engana: uma vala tampada parece "fina".

## v4.1: avaliação do dono

- **Pernas tortas.** O joelho dobrado do esqueleto medido, desenhado com traço grosso, lê como perna torta. O padrão do canal é perna reta: ligar quadril ao pé numa linha só (ou travar o joelho na reta) mesmo quando a medição mostra dobra.
- **Proporção.** Nos próximos prompts de personagem: cabeça menor e tronco um pouco maior que nas imagens B1n a B4n.
- **Bomba da última cena (tenda) saiu da imagem aprovada, não do modelo 3D.** Depois que um objeto vira modelo 3D num plano, ele tem de ser o mesmo modelo em todos os planos. Conferir objeto por objeto, plano por plano, antes do render final.
