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
