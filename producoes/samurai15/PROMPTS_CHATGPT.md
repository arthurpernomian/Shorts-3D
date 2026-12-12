# Samurai 15 s (frames 0–468) — imagens no padrão aprovado para o ChatGPT

**Objetivo:** recriar o trecho do Rick Clips igual, frame a frame.
- Câmera, tempo, cortes, fusão, movimento, expressões e legendas seguem as medidas de `desmontagens/dados/samurai_*.json`.
- A imagem segue o **padrão aprovado do pelotão** (`desmontagens/pelotao_exato_5s.md`): bonecos 2D com traço a nanquim dentro de um mundo fotorrealista.
- O Rick Clips usa esse mesmo tipo de imagem, por isso é o caminho para ficar igual.
- Os personagens são nossos: nada do Rick é copiado.

## Como pedir

1. Abra uma conversa nova no ChatGPT e anexe a **folha de estilo aprovada** (`assets/estilo/padrao_folha_personagens_pelotao.png`) junto com o prompt **P0**. Depois disso, anexe a **folha P0 gerada** em todos os pedidos seguintes.
2. Nos cenários (F1–F6), anexe também o **esboço de enquadramento** do mesmo nome (`entrega/samurai15/referencias/`).
   - É o frame do original desfocado, com as marcações.
   - Serve só para câmera, horizonte, luz e posição da lua e dos personagens.
3. Gere **uma imagem por mensagem**, no tamanho pedido, e devolva com o nome (P0, F1, F2a…).

**Por que os personagens vêm separados, sem braços e sem rosto:**
- Eu desenho por código em cada frame os braços, as pernas do herói e o rosto (olhos, sobrancelhas, boca, suor, piscada).
- Isso copia as expressões e os gestos medidos no original no frame exato.
- Os cenários vêm **vazios**, e os personagens entram por cima, na posição e no tamanho medidos.

---

### P0 — Folha de personagens · horizontal 1536x1024
```
Horizontal 1536x1024. A clean character model sheet, in EXACTLY the same style as the attached approved sheet (same head shape, same hand-inked outline, same painterly textured capsule bodies, same thin black stick legs, same soft studio light on a plain light-grey background). Six characters standing in a row, front view, full body, evenly spaced, each with a neutral calm face (two black dot eyes, a short straight mouth line):
1. HERO: young feudal-Japan engineer; capsule body = amber-orange kimono-like robe with thin darker vertical stripes and a dark-brown cloth sash; dark-brown painted hair with a small topknot on top and a red cloth headband.
2. CAPTAIN: older officer; capsule body = deep-blue robe with a golden sash; thick black painted mustache; a wide flat navy-blue round hat with a golden dome on top and a curved white plume.
3. SOLDIER A: capsule body = dark-red padded robe with a cream sash; brown cloth cap.
4. SOLDIER B: capsule body = green robe with a white sash; black topknot.
5. SOLDIER C: capsule body = cream robe with a brown sash; red cloth headband.
6. SOLDIER D: capsule body = purple robe with a yellow sash; brown cloth cap.
All have large slightly egg-shaped WHITE heads about as wide as the torso (one third of total height), thick uneven dark brown-black ink outline, soft grey shading on the side away from the light, no nose, no ears, thin black stick arms ending in small dark ball hands, thin black stick legs, no shoes. No text, no labels, no logos, no watermark.
```

### F1 — Morro à noite com lanterna (plano 1, frames 0–24) · horizontal 1536x1024
Anexe: P0 + `F1_morro.jpg`
```
Horizontal 1536x1024. Use the attached sketch only for camera angle, horizon and light. Photorealistic night scene, feudal Japan countryside: a dirt path at the foot of a grassy hill. On the LEFT, a thin dark wooden post with a curved arm holding a glowing yellow paper lantern (warm light, soft glow). The hill rises on the left behind tall wild grass; on the right, the path continues into a dark valley with distant low hills. Camera at chest height, horizon at 42% of the image height. Overcast night sky with large soft blue-grey clouds lit by the moon (the moon itself out of frame). Cool blue moonlight from the upper right, warm lantern light on the left. EMPTY scene: no people, no characters, no objects on the path. The central and right parts of the image must be clear (a character will be added later at the center).
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no logos, no watermark.
```

### F2a — Estrada até o acampamento inimigo, aberto (plano 2, frame 25) · vertical 1024x1536
Anexe: P0 + `F2a_estrada_inicio.jpg`
```
Vertical 1024x1536. Use the attached sketch only for camera angle, horizon and light. Photorealistic night scene, feudal Japan: low camera almost on the ground (30 cm high) looking down a straight dirt road that leads to an enemy army camp far away. Horizon at 41% of the image height. Along the road, tall dry grass on both sides. At the end of the road, small and far: a campfire with an orange glow, a wooden bench, white canvas tents, wooden crates, and several tall black vertical war banners on poles with a white circle emblem of three dots. Full moon in the sky at 74% of the width and 31% of the height, big soft blue-grey clouds around it. Cool blue moonlight, warm orange glow of the fire. EMPTY: no people, no characters on the road or in the camp. Leave the foreground road clear (a rolling iron bomb will be added later).
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light and shadows, slight wide-angle lens. No text, no logos, no watermark.
```

### F2b — A fogueira do acampamento, perto (plano 2, frame 119) · vertical 1024x1536
Anexe: P0 + `F2b_fogueira_fim.jpg`
```
Vertical 1024x1536. Same enemy camp as before, now close: camera at knee height on the dirt road, horizon at 40% of the image height. On the right, a campfire inside a ring of round stones (center of the fire at 72% of the width and 60% of the height), bright orange flames and sparks, a small iron cooking tripod. On the left, a long simple wooden bench (its seat at 52% of the height, from 0% to 55% of the width). Behind: white canvas tents, wooden crates and barrels, tall black war banners with a white three-dot circle emblem, a weapon rack. Full moon at 68% of the width and 38% of the height, big blue-grey clouds. Warm firelight on the ground and objects, cool blue moonlight from behind. EMPTY: no people, no characters (four soldiers will be added later on and beside the bench).
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light and shadows. No text, no logos, no watermark.
```

### F3a — O exército visto do alto (plano 3, frame 144) · vertical 1024x1536
Anexe: P0 + `F3a_exercito_do_alto.jpg`
```
Vertical 1024x1536. Photorealistic aerial night view from about 40 m high, camera tilted down 25 degrees, over a gigantic feudal-Japan army camp spread across a wide plain: thousands of small campfires (tiny warm orange dots), countless white canvas tents, banners, paths between them, the camp continuing to the horizon. Horizon at 40% of the image height with dark low mountains; full moon at 53% of the width and 31% of the height, soft blue-grey clouds. Cool moonlight, warm fire dots. No close-up characters. No text, no logos, no watermark.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, slight haze in the distance.
```

### F3b — Voo sobre a plantação e a vila (plano 3, frame 180) · vertical 1024x1536
Anexe: P0 + `F3b_campos_e_vila.jpg`
```
Vertical 1024x1536. Photorealistic night view from about 8 m high, camera tilted down 15 degrees: in the foreground a field of tall pale grain lit by the moon; in the middle, a small feudal-Japan village of wooden houses with thatched and tiled roofs and warm lit windows (main house at 60% of the width and 48% of the height), scattered round trees; beyond it, dark plains and low mountains; horizon at 40% of the image height. Full moon at 73% of the width and 29% of the height, soft clouds. No people. No text, no logos, no watermark.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light.
```

### F4 — Alto da muralha com a lua (plano 4, frames 218–265) · vertical 1024x1536
Anexe: P0 + `F4_muralha_lua.jpg`
```
Vertical 1024x1536. Use the attached sketch only for camera angle and the exact moon position. Photorealistic night scene on top of a feudal-Japan city wall: the stone walkway in the foreground (light warm-grey stone slabs), a crenellated stone parapet crossing the image horizontally with its top at 40% of the image height, square merlons on the left and right edges. Beyond the wall, below: roofs of a village with warm lit windows, trees, a dark plain and distant mountains. A big bright FULL MOON centered at 61% of the width and 33% of the height (diameter about 18% of the image width), with a soft halo, blue-grey clouds around. Cool moonlight from the moon, warm torch light from the lower left on the walkway. EMPTY walkway: no people, no characters (the hero will be added later standing at 40% of the width).
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light and shadows, slight wide-angle lens. No text, no logos, no watermark.
```

### F5 — Interior da tenda do capitão (plano 6, frames 266–372) · vertical 1024x1536
Anexe: P0 + `F5_tenda.jpg`
```
Vertical 1024x1536. Use the attached sketch only for camera angle and light. Photorealistic interior of a large feudal-Japan commander's tent, warm evening light: cream fabric walls with subtle vertical stripes and folds, golden poles running up to the center of the pitched roof (the roof fills the top 40% of the image), a big red rug with a navy-blue border and a gold medallion on the floor, a wide opening in the back wall showing blue mountains in the distance (center at 40% of the width and 47% of the height), a wooden sign board with a round emblem above the opening, lacquered red chests, a red samurai armor on a stand at the right, a bronze brazier with a small fire on the left, potted plants, oil lamps. Camera at chest height, slight wide-angle. EMPTY: no people, no characters (two characters will be added later in the middle).
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials, warm soft light with physically correct shadows. No text, no logos, no watermark.
```

### F6 — A mesma tenda, outro ângulo (plano 7, frames 373–468) · vertical 1024x1536
Anexe: P0 + F5 gerada + `F6_tenda_outro_angulo.jpg`
```
Vertical 1024x1536. The SAME tent interior as the attached tent image (same rug, walls, poles, furniture), seen from another angle: the camera is now near the left wall at chest height, looking toward the back-right corner. The back wall with the wide opening and the wooden sign board with the round emblem is at the upper center (sign at 45% of the width and 29% of the height); the red armor on its stand and green potted plants on the right edge; a bronze brazier with fire on the far left; the red rug with the gold medallion covers the lower half. Warm evening light. EMPTY: no people, no characters.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials, warm soft light. No text, no logos, no watermark.
```

---

### B1 — Herói de frente, sem braços, sem pernas, sem rosto · vertical 1024x1536
```
Vertical 1024x1536. The HERO from the attached model sheet, same style, full body seen from a front three-quarter view (turned slightly to the right), standing, on a solid flat pure green background (#00FF00), no shadow on the background. IMPORTANT: draw him WITHOUT ARMS, WITHOUT LEGS (just the capsule robe body ending at the bottom), and with a BLANK FACE (plain white head, no eyes, no eyebrows, no mouth) — these will be added later. Keep the hair, topknot and red headband. Lit from the upper left with soft shading and the thick hand-inked outline. Centered, filling 80% of the image height. No text.
```

### B2 — Herói de costas · vertical 1024x1536
```
Vertical 1024x1536. The HERO from the attached model sheet, seen exactly FROM BEHIND (back of the head with the painted hair, topknot and the knot of the red headband; back of the amber striped robe with the sash knot), WITHOUT ARMS and WITHOUT LEGS, on a solid flat pure green background (#00FF00), no shadow. Same style, same lighting from the upper left. Centered, filling 80% of the image height. No text.
```

### B3 — Capitão, sem braços, sem rosto · vertical 1024x1536
```
Vertical 1024x1536. The CAPTAIN from the attached model sheet, full body, front three-quarter view (turned slightly to the left), standing, WITHOUT ARMS and with a BLANK FACE (plain white head, no eyes, no eyebrows, no mouth, NO mustache — these will be added later); keep the wide navy hat with the golden dome and the white plume, the blue robe and golden sash, and the thin black stick legs. Solid flat pure green background (#00FF00), no shadow. Lit from the upper left. Centered, filling 85% of the image height. No text.
```

### B4 — Os quatro soldados do acampamento · horizontal 1536x1024
```
Horizontal 1536x1024. SOLDIERS A, B, C and D from the attached model sheet, side by side and clearly separated, on a solid flat pure green background (#00FF00), no shadows: SOLDIER A standing; SOLDIERS B, C and D SITTING (as if on an invisible bench: knees bent forward, thin black stick legs). All WITHOUT ARMS and with BLANK FACES (plain white heads, no eyes, no mouth). Same style, lit from the upper right by a warm fire light with cool blue rim light from behind. No text.
```

### E1 — A bomba em três ângulos · horizontal 1536x1024
```
Horizontal 1536x1024. Three identical photorealistic round black cast-iron bombs (heavy sphere with a slightly rough dark metal surface, soft reflections, a short brass neck on top with a short twisted fuse), large and clearly separated, on a solid flat pure green background (#00FF00), no shadows, no text: LEFT seen from the side; CENTER seen from slightly above; RIGHT rotated 90 degrees (fuse pointing to the right). Same soft light from the upper left.
```

---

## O que eu faço com elas (por código, frame a frame)

| Frames | Imagens | Movimento (medido no original) |
|---|---|---|
| 0–24 | F1 + B1 + E1 | Pan para a direita (dx −435 px), escala 0,93. O herói segue a trilha da cabeça. Braços e pernas desenhados no balanço e na soltura (frame 14), e a bomba rola para a direita. |
| 25 | corte seco | — |
| 25–119 | F2a → F2b (troca na mesma escala) + B4 + E1 | Avanço de 2,4x (dy +200 px). A bomba rola pela estrada até a fogueira e para no frame 104. O soldado 1 se assusta no frame 97. |
| 120–218 | F2b → F3a → F3b → F4 | Subida e voo com as velocidades medidas por frame. Trocas com borrão de movimento; o morro cobre a lente nos frames 144–147. |
| 218–265 | F4 + B1 + E1 | Câmera parada. O herói ergue a bomba de 238 a 247 e cobre a lua. |
| 265–272 | fusão de 8 frames | — |
| 266–372 | F5 + B1 + B3 + E1 | Câmera faz travelling para a direita e recua (escala 0,656). Entrega da bomba (298–313), o capitão examina (316–330) e devolve a bomba no frame 357; ela cai nas mãos do herói no frame 372. |
| 373–468 | F6 + B1/B2 + B3 + E1 | Câmera com dx +341 px, rotação de 12° e escala 0,8. O herói fica de costas (373–404), de frente com suor (405–443), de costas de novo e sai andando (456–468). O capitão fala com a boca sincronizada palavra a palavra. |

Legenda do Rick: uma palavra por vez, Nunito Black, base em y=1.376 e nos frames medidos.
Áudio: trilha e efeitos próprios da v2, mais a voz.
