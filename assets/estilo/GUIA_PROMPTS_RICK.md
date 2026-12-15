# Guia fixo de prompts no estilo Rick Clips (ChatGPT)

**Vale para todos os próximos vídeos.** Criado em 15/12 depois que o dono rejeitou os prompts do cachorro-quente ("imagens muito ruins").

## O que o dono quer (palavras dele, 15/12)
- "Gosto do **contorno** dos bonecos."
- "Personagens **mais magros**, não muito bolinha."
- "Gosto de **textura e riqueza de detalhes**."
- Use **prints do vídeo do Rick Clips** como referência visual, anexados nos prompts.

Notas anteriores do dono, ainda em vigor:
- cabeça menor que a do samurai e tronco um pouco maior;
- pernas retas.

## Frames de referência (anexar nos prompts)
Os frames são tirados do vídeo do Rick Clips `_videos/rick_samurai_thunder.mp4` (fora do git) com este comando:
`ffmpeg -i _videos/rick_samurai_thunder.mp4 -vf "select=eq(n\,FRAME)" -frames:v 1 R_FRAME.jpg`
(ou copiados de `_trab/frames/rick_samurai_thunder/0FRAME.jpg`).

| Arquivo | Frame | Serve para |
|---|---|---|
| `R_1470.jpg` | 1470 | **Personagem de perto**: contorno, rosto, roupa com padrão e textura |
| `R_0420.jpg` | 420 | Dois personagens de corpo inteiro: proporção magra, braços e pernas de palito, roupa rica |
| `R_1170.jpg` | 1170 | Close de objeto com personagem atrás: riqueza de adereços |
| `R_0900.jpg` | 900 | Cenário externo à noite com personagem: luz quente e fria |
| `R_0330.jpg` | 330 | Cenário interno amplo e detalhado |
| `R_0720.jpg` | 720 | Cenário externo à noite, vazio de primeiro plano |

Use as referências **só para estilo**. Personagens, roupas e emblemas do canal não são copiados (`CLAUDE.md`, regra 3).

## Estilo medido nos frames
**Personagem** (medido em R_1470 e R_0420):
- **Cabeça:** círculo branco chapado, levemente creme, com sombra mínima. Contorno preto contínuo, grosso (cerca de 2% da largura da cabeça). A cabeça tem a largura do tronco.
- **Rosto** (só nas folhas de aprovação): sobrancelhas pretas em barra grossa, olhos ovais pretos ou meio fechados, boca em linha curva simples.
- **Tronco:** oval alongado, com altura de cerca de 1,6 vez a largura. Magro, não é uma bola. Contorno preto grosso.
- **Roupa:** padrões pintados à mão (faixas, rebites, gola, faixa com laço, bordados), sombreado em 2–3 tons, textura de tecido e de papel visível e dobras desenhadas.
- **Braços e pernas:** traços pretos finos e retos, com mãos e pés em pontas arredondadas pequenas.

**Mundo** (medido em R_0900, R_0330 e R_0720):
- Render 3D **estilizado**, de animação de alto nível, **não fotorrealista**.
- Iluminação global suave e cores ricas. Luz prática quente (lampião, fogo) contra luz fria de lua ou céu.
- Muitos adereços com textura (madeira, tecido, metal gasto) e profundidade de campo leve.

## Blocos de estilo (copiar no fim de cada prompt)
**STYLE — CHARACTER:**
```
STYLE — CHARACTER: match the attached reference frames exactly in rendering: flat 2D cartoon character with a THICK continuous black ink outline; a big flat off-white round head (same width as the torso), barely shaded; a SLIM tall oval torso about 1.6 times taller than wide (NOT a ball, NOT chubby); clothing painted with rich hand-made detail: patterned fabric bands, stitches, buttons, collars, sashes, small badges, 2–3 tone cel shading, visible fabric and paper grain texture, drawn folds; thin straight black stick arms and legs with small rounded nub hands and feet. Brand-new character, do not copy any character, costume or emblem from the references.
```

**STYLE — WORLD:**
```
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

## Regras dos pedidos
0. **Entrega ao dono:** arquivos soltos que o ChatGPT abre (pedido do dono, 15/12). O `.zip` e o `.md` não abriram no ChatGPT. Monte com `python3 ferramentas/prompts/pacote_gpt.py PROMPTS.md PASTA_REFS SAIDA`, que gera:
   - um `.txt` por prompt;
   - os `R_*.jpg` soltos;
   - um `00_GUIA.pdf` com a ordem e as miniaturas do que anexar.

   Nunca colar os prompts no chat.
1. **Folha de aprovação:** personagem com rosto, braços e pernas, para o dono aprovar o visual.
2. **Peças para animar:**
   - só cabeça e tronco;
   - **rosto em branco**, **sem braços e sem pernas** (o código desenha rosto, braços e pernas);
   - fundo verde chapado #00FF00.
3. **Cenários:**
   - **vazios**, sem personagens;
   - posição livre indicada em % da imagem;
   - câmera indicada em altura e horizonte (% da altura).
4. **Posição e tamanho sempre em números (% da imagem).** O ChatGPT ignora termos vagos como "a meia distância" (aprendizado do samurai).
