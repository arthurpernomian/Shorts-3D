# Desmontagem frame a frame: "How Stitches Work" (Zack D Films)

Fonte: Drive do dono, pasta "Zack D films", arquivo `How Stitches Work 😯 [ttuKeS5k4Uo].mp4` (id 1KslH6Bk6ZPlN7ikvJEjFWj9Wd1A9n9DT). Local: `_videos/zack/stitches.mp4`.
1080x1920, **29,97 fps, 930 frames**, 31,1 s. Todos os 930 frames extraídos (`_trab/frames/zack_stitches/00000.jpg` a `00929.jpg`) e vistos em folhas de 50 frames.

Dados (no git):
- `desmontagens/dados/stitches_frames.json`: por frame, câmera (dx, dy, escala, rotação, velocidade, componente radial), brilho, contraste, saturação, temperatura e nitidez.
- `stitches_audio_frames.json`: nível por frame de cada faixa (voz, bateria, baixo, outros), eventos, andamento e tom.
- `stitches.stt.json`: palavras com frame de início e de fim (whisper local, gratuito).

## Estrutura

**Um único plano, sem nenhum corte** (distância de histograma entre frames vizinhos nunca passa de 0,2). Não há legenda nem texto na tela. Toda a história é contada pela câmera, que entra na pele e sai dela.

| Fase | Frames | O que acontece | Câmera (escala acumulada) |
|---|---|---|---|
| A · sutura | 0–105 | Panturrilha direita de perfil, corte vermelho vivo. Uma agulha invisível passa o fio branco: um ponto a cada ~8 frames (0 pontos no frame 0, 5 no 40, 10 no 80, 13 no 105). As alças soltas ficam penduradas à direita do corte, com sombra na pele. | Aproximação contínua, 1,0 → 2,2 (frame 100), com desaceleração. |
| B · aperto | 105–160 | O fio é puxado (sai para a direita, linha reta até a borda): as alças somem entre 112 e 125, e as bordas do corte se fecham até virar uma linha escura (130–160). | Quase parada (2,2). |
| C · tesoura | 160–197 | Tesoura cromada entra pela esquerda de baixo (160), corta o fio no fim da sutura (~175) e sai pela esquerda (186–197), com sombra na pele. | Parada, leve recuo (2,2 → 2,18). |
| D · sutura fechada | 197–300 | Linha fechada com 13 pontos. Nada se move além da câmera. | Aproximação muito lenta (2,2 → 2,44). |
| E · inflamação | 300–440 | As bordas incham e ficam vermelho-rosadas (300–330), o inchaço cresce em gomos entre os pontos (330–440). | Aproximação acelera: 2,44 → 5,0 (frame 420). |
| F · colágeno | 440–565 | Macro: no vão entre os lábios aparece uma faixa amarela (colágeno) que engrossa (450–560); fio grosso e brilhante, pele com poros. | 5,0 → 9,2, deriva para cima (dy até −3,9 px/frame). |
| G · vasos | 565–700 | O amarelo vira rosa-pálido e surgem vasos vermelho-saturados (#FE2500) ramificados (575–680), que escurecem e viram tecido vermelho-escuro (680–700). | Para no máximo (9,8 no frame 660). |
| H · cicatrização e retirada dos pontos | 700–800 | Tecido preenche; recuo rápido (velocidade radial −450 px/s no frame 720) com rolagem de −0,1°/frame; o inchaço baixa; os pontos somem entre 765 e 775. | 9,8 → 1,1 (frame 780), curva de saída suave. |
| I · cicatriz e passo | 800–930 | Cicatriz rosada que vai clareando até quase sumir. Aparecem o short, a meia azul-clara e o tênis branco; a outra perna dá um passo ao fundo (840–930). | Recuo lento 1,1 → 0,58. |

## Os 9 itens

1. **Esqueleto:** só a perna direita, de perfil, joelho quase reto, pé no chão (fora do quadro até o 840). A perna esquerda, ao fundo e desfocada, está levantada no frame 0 (passo) e volta a andar de 840 em diante.
2. **Rosto:** não há rosto em nenhum frame.
3. **Modelo:** perna masculina realista (canela e panturrilha com pelos curtos escuros, poros, manchas avermelhadas), pele bronzeada clara (luz #E8A590, meio-tom #B87F68, sombra #4B382F). Short de moletom lilás-acinzentado (#DCCDD5), meia azul-clara e tênis branco de couro. Material da pele: subsuperfície e brilho fraco; fio: branco, brilhante, grosso. Sem contorno (3D realista).
4. **Luz:** principal morna, do alto à esquerda e um pouco de frente (lado esquerdo da panturrilha claro, brilho especular na pele); queda forte para a direita (o lado direito fica quase marrom-escuro); recorte azul do fundo nas bordas; sombras médias (alças do fio e tesoura com sombra nítida e curta).
5. **Lente e acabamento:** profundidade de campo rasa (fundo e perna de trás bem desfocados; no macro, as bordas superior e inferior desfocam); vinheta forte no macro (perfil horizontal do frame 240: 203 à esquerda → 66 à direita); grão leve; curva de cor saturada (saturação média 84 no aberto, 126 no macro).
6. **Câmera em 3D:** câmera virada para o lado da perna, quase horizontal, um pouco abaixo do centro da panturrilha olhando levemente para cima. Escala acumulada medida frame a frame (tabela acima). A aproximação é física (paralaxe: o fundo e a perna de trás crescem menos que a perna da frente), portanto é deslocamento da câmera e não zoom.
7. **Cenário:** fundo infinito azul em gradiente (céu claro #ADE5FF no meio, #7DCDFF no alto, mais saturado nas bordas), sem chão visível nem horizonte. Objetos: perna, short, perna de trás, tênis, fio, agulha (não aparece), tesoura.
8. **Áudio** (faixas separadas com demucs):
   - Voz: narração masculina contínua, nível de pico −8 a −15 dB, do frame 0 ao 911.
   - Música: cama suave em "outros", −26 a −45 dB, andamento ~103 BPM, tom estimado ré maior.
   - Efeitos: picos na bateria nos frames 135–141 (o fio esticado), 450–480 e 630–635.
   - Palavras com frame de início e fim estão em `stitches.stt.json`. Texto: "When you get stitches, a doctor threads a needle through your wound and pulls it tight to close the skin. As the stitches hold the edges together, the wound becomes inflamed as new cells begin to repair the tissue. Afterwards, connective tissues and collagen start to create skin. Then, blood vessels form to nourish these developing tissues, filling in the area. And over a few weeks, the wound will have healed together and the stitches are removed."
9. **Tempo da animação:**
   - A imagem segue a fala: "pulls it tight" (142–168) cai no aperto (105–160); "inflamed" (317–343) na inflamação (300–440); "collagen" (501–516) no colágeno (450–560); "blood vessels" (589–610) nos vasos (575–680); "stitches are removed" (869–911) vem depois da retirada (765–775) e do recuo.
   - Movimentos sem antecipação, com entrada e saída suaves.
   - O recuo de 700–800 é o único movimento rápido.

## Padrões do estilo (para outras recriações do canal)

- Um plano contínuo, câmera que mergulha no detalhe e volta, nada de cortes.
- 3D realista, fundo azul de estúdio, luz morna lateral, profundidade de campo rasa, vinheta forte no macro.
- Explicação "de dentro" com cores exageradas e didáticas (vermelho puro, amarelo puro).
- Narração contínua sobre música baixa. Neste vídeo não há legenda; em outros vídeos do canal há legenda branca de uma palavra.
