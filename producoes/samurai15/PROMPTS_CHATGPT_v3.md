> **Nota do dono (14/12, depois do v4.1):** nos próximos prompts, a cabeça dos personagens deve ser **menor** e o tronco **um pouco maior**. Pernas retas.

# Samurai 15 s: prompts v3 (acampamento na distância medida)

**Por que refazer.** Na rodada v2, personagens, F2c, F3m e F3n entraram no vídeo. A F2m não entrou: o acampamento saiu mais perto que na F2b.

Medi no original, frame a frame, o centro do banco e o centro da fogueira (`ferramentas/v3/compor.py`, `MARCAS_ACAMP`):

| frame | banco (% largura, % altura) | fogueira | distância banco–fogueira |
|---|---|---|---|
| 45 | 58%, 43% | 68%, 43% | 11% da largura |
| 65 | 42%, 54% | 58%, 56% | 15% |
| 80 | 41%, 59% | 64%, 63% | 23% |
| 119 | 42%, 55% | 72%, 59% | 31% |

As imagens anteriores ficaram assim:

| imagem | distância banco–fogueira | o que dá para fazer |
|---|---|---|
| F2a | 6% | dá para usar, mas o banco está à DIREITA da fogueira, invertido em relação ao original |
| F2m | 40% | perto demais |
| F2b | 35% | serve a partir do frame 93 |

Do frame 56 ao 93, nenhuma imagem tem o acampamento na distância certa. É por isso que os soldados aparecem grandes demais nesse trecho do vídeo.

**Lição para os próximos prompts.** O ChatGPT ignora "a meia distância". Ele obedece melhor a posições em porcentagem e a tamanhos relativos à largura da imagem. Por isso este prompt dá números.

---

### F2m2: acampamento a meia distância (frames 56–93) · vertical 1024x1536
Anexe: `F2b_fogueira.png` + `esbocos/F2m_estrada_meio.jpg`
```
Vertical 1024x1536. The SAME enemy camp as the attached image, seen from MUCH FARTHER AWAY down the same dirt road, camera 40 cm above the road. EXACT LAYOUT (percent of image width/height): the wooden bench is SMALL, only 12% of the image width, its center at 43% width and 54% height, on the LEFT side of the road; the campfire with stone ring and iron tripod is SMALL, its center at 58% width and 56% height, on the RIGHT side of the road; the distance between the bench and the fire is only 15% of the image width. Behind them, white tents, crates, barrels and black banners with the white three-dot emblem, all small. The dirt road fills the bottom 40% of the image, running from the bottom center to the camp. Horizon at 45% of the image height. Night sky with clouds, NO MOON. Cool blue moonlight from the upper left, warm firelight. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light and shadows. No text, no logos, no watermark.
```

### F2a2 (recomendado): início da estrada, acampamento ao longe (frames 25–56) · vertical 1024x1536
Anexe: `F2a_estrada.png` + `esbocos/F2m_estrada_meio.jpg`
```
Vertical 1024x1536. The SAME road and camp as the attached image, but with the camp layout MIRRORED to match: the tiny wooden bench is on the LEFT of the road (center at 58% width, 43% height) and the tiny campfire on the RIGHT (center at 68% width, 43% height); the bench and fire are 10% of the image width apart. The dirt road starts wide at the bottom of the image and narrows to the camp. Horizon at 43% of the image height. Night sky with clouds, NO MOON. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials. No text, no logos, no watermark.
```

**"NO MOON".** A lua agora é desenhada por código, no ponto e no tamanho medidos em cada frame do original. Nas placas já recebidas, eu apago a lua. Nas próximas, é melhor ela já vir sem lua.
