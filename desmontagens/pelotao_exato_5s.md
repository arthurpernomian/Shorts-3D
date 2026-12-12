# Desmontagem frame a frame — `pelotao_exato_5s.mp4` (referência de ESTILO DE IMAGEM)

Vídeo do próprio projeto antigo (commit 849e808): 5 s do pelotão de fuzilamento, com imagens geradas no ChatGPT no padrão aprovado e animadas por código.
O dono entregou este vídeo como **o estilo de imagem que o projeto precisa**.

- **Arquivo:** 1080x1920, 29,97 fps, **150 frames** (0–149), AAC estéreo 48 kHz, 5,005 s.
- **Dados medidos, frame a frame** (em git):
  - `desmontagens/dados/pelotao_frames.json`: câmera dx, dy, escala, rotação e velocidade, brilho, contraste, saturação, temperatura e nitidez de todos os 150 frames.
  - `pelotao_audio_frames.json`: nível de cada faixa por frame e eventos com início e fim.
  - `pelotao.stt.json`: palavras.

## 1. Cortes e transições (troca de histograma)

Não há corte seco. São três chicotes de câmera (borrão de movimento) que levam de uma imagem à outra:

| Frames | O que acontece | Medida |
|---|---|---|
| 0–22 | Travelling ao longo da fila de soldados, que levantam o rifle | dx +686 px, escala 0,785 (recua), velocidade mediana 424 px/frame |
| **23–24** | Chicote para o ponto de vista sobre o ombro | velocidade 7.768 px/frame, nitidez cai para 199 |
| 25–32 | POV mirando o prisioneiro; tiro | dx +295 px, quase parada |
| **33–34** | Voo para a frente até o prisioneiro | escala 0,629, velocidade 6.115 px/frame |
| 35–64 | Prisioneiro no poste; balas chegando (bolinhas cobre de frente) | escala 1,813 (aproxima), dx +260 px |
| **65–69** | Órbita e subida para o céu | escala 0,46, velocidade 6.322 px/frame |
| 70–149 | Céu azul com balas de perfil voando; uma bala some (vira vidro) | quase parada (45 px/frame) |

## 2. Luz e cor por trecho (médias dos frames)

| Frames | Brilho | Saturação | Temperatura (R−B) | Nitidez | Leitura |
|---|---|---|---|---|---|
| 0–22 | 187 | 96 | +21 | 457 | sol alto atrás e à esquerda, sombras longas azul-acinzentadas, deserto quente |
| 25–32 | 184 | 85 | +6 | 467 | contraluz suave, céu azul-claro com halo do sol |
| 35–64 | 204 | 82 | +43 | 233 | fundo bem desfocado (profundidade de campo curta), areia quente |
| 70–149 | 216 | 84 | −61 | 204 | céu azul limpo, base com morros desfocados |

## 3. Ficha obrigatória (9 itens) aplicada ao estilo

1. **Esqueleto:**
   - Os braços são traço preto fino com mão em bolinha escura, desenhados por código.
   - No frame 15, os rifles saem de um ângulo de 45° e chegam a 0° na mira (curva medida no projeto antigo).
   - As pernas são dois traços pretos finos, retos, sem joelho visível.
2. **Rosto:**
   - Olhos: dois círculos brancos com pupila preta (de lado) ou traços horizontais (olhar entediado).
   - Sobrancelhas grossas, boca de traço curto e bigode pintado com textura.
   - Não há nariz nem orelha.
3. **Modelo dos personagens:**
   - Cabeça branca levemente ovalada, do tamanho do tronco, com cerca de 1/3 da altura.
   - Contorno a nanquim marrom-escuro, de espessura irregular (cerca de 2,5% da largura da cabeça), e sombra cinza suave no lado oposto à luz.
   - O tronco é uma cápsula que é a própria roupa: camuflado digital com bolsos, cinto de cartucheiras e textura pintada.
   - Cabelo pintado, com fios visíveis.
   - Pernas com cerca de metade da altura total. Sem sapatos, menos o prisioneiro, que usa tênis branco.
4. **Luz:**
   - Uma luz principal dura (sol) que gera sombra projetada longa e nítida no chão.
   - Luz de recorte nos personagens, que recebem a mesma luz do cenário.
   - Céu como preenchimento azul.
5. **Lente e acabamento:**
   - Grande angular leve.
   - Profundidade de campo curta nos planos médios (35–64: fundo muito desfocado).
   - Borrão de movimento forte nos chicotes (23–24, 33–34, 65–69).
   - Sem grão visível. Cor quente e saturada no deserto, azul limpo no céu.
6. **Câmera em 3D:**
   - Altura do peito.
   - Fila em diagonal da esquerda (primeiro plano) para a direita (fundo).
   - Horizonte em cerca de 44% da altura.
7. **Cenário:**
   - Deserto fotorrealista de areia clara e fina, com tufos secos, pedras e morros baixos ao longe.
   - Céu azul-pálido com névoa no horizonte.
   - Poste escuro de metal e projéteis de cobre fotorrealistas.
8. **Áudio** (faixas separadas, níveis integrados):
   - Voz -11,0 LUFS. Efeitos e percussão ("drums") -20,5 LUFS. Música ("other") -47,9 LUFS, quase inaudível.
   - A cama é feita só de efeitos (rajada no frame 32, assobios das balas 55–72, 84–98, 104–113, 117–139).
   - Andamento estimado de 86 BPM.
   - Palavras (frame de início–fim): Quando 5–10, um 11–13, pelotão 15–27, de 28–30, fuzilamento 32–51, atira 52–64, num 65–69, prisioneiro 70–86, uma 97–101, das 102–107, balas 110–119, não 125–131, é 133–134, de 136–138, verdade 139–149.
9. **Tempo da animação:**
   - Rifles sobem devagar e de forma contínua em cerca de 0,7 s; o soldado da frente acelera só no fim.
   - Chicotes de 2 a 5 frames.
   - Push-in lento no prisioneiro.
   - As balas andam cerca de 10 px/frame no céu.

**Legenda:**
- Nunito Black branca, com contorno escuro fino e sombra projetada suave.
- Blocos de 2 a 3 palavras, centralizados, com a base em cerca de y=1.520.
- No Rick Clips a legenda é uma palavra por vez, a base fica em y=1.376 e o contorno é mais grosso. Na recriação do Rick vale a legenda do Rick.

## 4. Como o estilo é produzido

- **Imagens:** são geradas no ChatGPT, uma por plano, com enquadramento pedido em porcentagens. A folha de personagens aprovada vai anexada.
- **Personagens:** vêm **sem braços** (e, quando precisam andar ou agachar, sem pernas), em fundo verde puro, ou já no cenário.
- **Animação por código:**
  - braços, pernas e rosto desenhados em cada frame;
  - câmera em camadas com paralaxe;
  - chicotes com borrão;
  - profundidade de campo;
  - legenda.
- **O que não sai sem essas imagens:** a textura pintada dos bonecos e o cenário fotorrealista. O 3D procedural (v1 e v2 do samurai) não chega nesse acabamento.
