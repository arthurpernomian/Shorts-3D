# Pelotão — imagens para os 5 primeiros segundos, exatamente iguais ao Zack

Base: a ficha exata frame a frame (seção 5 do `cerebro/desmontagens/relatorio_zack_blank/RELATORIO.html`).

**Achado que muda tudo:** de 0,00 a 2,04 s o Zack não tem corte. É **um movimento de câmera só**: a câmera anda ao longo da fila, os soldados levantam o rifle, ela passa pelo ombro do último soldado, o tiro sai e a câmera voa até o prisioneiro. Depois há uma órbita até o céu, onde ficam as balas. Para refazer igual em 2D, eu monto em camadas: cenário, bonecos, braços, rifles, balas e borrão. Cada camada se mexe com as medidas de cada frame do Zack.

## Como pedir no ChatGPT

- Anexe sempre a **folha de personagens aprovada** (`chatgpt/v2/00_folha_personagens.png`) e a **referência do Zack** indicada em cada imagem (pasta `referencias/exato/`).
- Gere **uma imagem por mensagem** e use o tamanho pedido em cada uma.
- **Os braços e os rifles dos soldados ficam de fora (E1 e E2)**. No estilo do boneco, o braço é um traço preto fino com a mão em bolinha, e eu desenho isso por código seguindo o esqueleto do Zack frame a frame. É assim que o levantar do rifle fica exatamente igual.
- Me devolva com o nome do arquivo (E1, E2…).

Bloco de estilo, o mesmo aprovado, já está dentro de cada prompt.

---

### E1 — A fila de soldados (sem braços, sem rifles) · horizontal 1536x1024
Referência: `E1_fila_zack.jpg` e `E1_fila_mira_zack.jpg`
```
Horizontal 1536x1024. Use the attached character model sheet for the SOLDIER characters and the attached photo only for camera angle, light and composition. A straight line of 5 SOLDIER characters standing side by side, evenly spaced about one body-width apart, in a vast flat bright desert. Camera at chest height, slight wide angle, placed in front and to the left of the line, so we see the soldiers from a front three-quarter view (their front and their left side) and the line recedes diagonally from the left foreground to the right background. The nearest soldier is on the far left and fills about 70% of the image height (feet near the bottom edge, cap near the top third); each next soldier is smaller. Horizon at 44% of the image height. Clear pale-blue sky with soft haze near the horizon, low pale desert hills far away. Sun high behind-left of the soldiers: crisp long blue-grey shadows falling toward the bottom right on fine pale sand. IMPORTANT: draw the soldiers WITHOUT ARMS and WITHOUT RIFLES (the capsule bodies have no arms at all; arms will be added later), standing straight, looking toward the right. Leave empty desert space at the left and right edges.
STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark.
```

### E2 — O rifle sozinho · horizontal 1536x1024
```
Horizontal 1536x1024. One photorealistic old wooden bolt-action military rifle (like a classic Mauser 98: walnut wood stock, dark blued steel barrel, bolt handle on the right side, front sight at the muzzle), seen exactly from the side (pure profile, muzzle pointing to the RIGHT), perfectly horizontal, filling 90% of the image width, centered. Even soft daylight from the top-left. Solid flat pure green background (#00FF00), no shadow on the background, no other objects, no text.
```

### E3 — Ponto de vista sobre o ombro, mirando o prisioneiro · vertical 1024x1536
Referência: `E3_pov_zack.jpg`
```
Vertical 1024x1536. Use the attached model sheet for the characters and the attached photo only for camera angle, light and composition. First-person view from just behind the right shoulder of a SOLDIER who is aiming. The soldier's grey digital-camo capsule shoulder is very close and out of focus in the bottom-left corner. His thin black stick arm ends in a small dark ball hand holding a photorealistic wooden bolt-action rifle that points from the lower left toward the right-center of the image, slightly upward (the muzzle at about 60% of the width and 55% of the height). Far away, small, at about 87% of the width: the PRISONER character tied to a tall dark grey post, about 12% of the image height, standing on a vast flat pale desert. Horizon at 45% of the height, low pale desert hills along it, clear pale-blue sky. Bright sun, soft haze, slight wide-angle lens, shallow depth of field (the prisoner slightly soft).
PRISONER: same style as the model sheet: capsule body = bright orange prison jumpsuit with a few dark stencil letters on the chest, a black cloth hood bag covering the whole head, thick brown rope wrapped around the chest, waist and knees tying him to the post, thin black stick legs, white sneakers.
STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene, thick hand-inked dark outline, capsule body that IS the clothing, thin black line limbs with small dark ball hands, lit by the scene with soft contact shadows.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials, soft natural light, physically correct shadows. No text, no captions, no logos, no watermark.
```

### E4 — O prisioneiro no poste · vertical 1024x1536
Referência: `E4_prisioneiro_zack.jpg`
```
Vertical 1024x1536. Use the attached model sheet for the character style and the attached photo only for camera angle, light and composition. The PRISONER character tied to a tall dark grey metal post that sticks out above the frame, centered at 45% of the width, standing on a vast flat pale desert. Full body: feet at 72% of the image height, top of the hood at 38%; the post continues up to the top edge. Capsule body = bright orange prison jumpsuit with a few dark stencil letters on the chest; a black cloth hood bag covering the whole head and tied at the neck; thick brown rope wrapped twice around the chest, once around the waist and once around the knees, tying him to the post; thin black stick legs with white sneakers; no visible arms (tied behind the post). Camera at chest height, horizon at 24% of the height with big soft pale desert dunes and rocky hills behind (out of focus, shallow depth of field). Bright sun from the left, a crisp long blue-grey shadow falling to the left on the sand. Plenty of empty sand around him (I zoom in with code).
STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure character placed inside a photorealistic 3D scene, thick hand-inked dark brown-black outline of uneven weight, capsule body that IS the clothing with subtle painterly texture and soft shading, thin black line legs, lit by the scene with rim light and soft contact shadow.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials, soft natural light, physically correct shadows, slight wide-angle lens. No text, no captions, no logos, no watermark.
```

### E5 — A bala em três ângulos · horizontal 1536x1024
Referência: `E6_balas_34_zack.jpg`
```
Horizontal 1536x1024. Three identical photorealistic rifle bullets (copper full-metal-jacket, pointed spitzer tip, slightly worn polished copper with soft reflections, no casing, just the projectile), each large and clearly separated, on a solid flat pure green background (#00FF00), no shadows, no other objects, no text: LEFT: seen exactly from the front (the pointed tip toward the camera, it looks like a round copper ball). CENTER: three-quarter view, tip pointing toward the camera and to the right. RIGHT: exact side profile, tip pointing to the RIGHT. Same bright daylight from the top-left on all three.
```

### E6 — O céu das balas · vertical 1024x1536
Referência: `E6_ceu_balas_zack.jpg`
```
Vertical 1024x1536. Photorealistic low-angle view looking up into a clear cloudless sky: smooth gradient from deep saturated blue at the top to pale hazy light blue near the bottom. Only the bottom 15% of the image shows the tops of rocky pale desert hills, out of focus (shallow depth of field). Bright midday light. Nothing else in the sky: no bullets, no birds, no clouds, no text, no logos. Photorealistic 3D render like an Unreal Engine 5 cinematic.
```

---

## O que eu faço com elas (por código, frame a frame)

| Frames | Camadas | Movimento (medido no Zack) |
|---|---|---|
| f0–f18 | E1 (fundo e bonecos recortados com SAM e preenchidos com LaMa) + braços desenhados + E2 | travelling com parallax: bonecos a ~900 px/s, fundo mais devagar, ease-out; f13–f18 o rifle sobe ~35° seguindo os pulsos do esqueleto do Zack |
| f19–f26 | E1 → E3 | chicote com borrão de 9 subamostras |
| f27–f31 | E3 + clarão de 1 frame + fumaça | mão firme; clarão em f31 |
| f32–f36 | E3 → E4 | voo para a frente (push-in rápido com borrão radial) |
| f37–f61 | E4 + 6 balas E5 (de frente) | push-in lento: poste de x 37% → 56%; balas crescendo nas posições medidas |
| f62–f71 | E4 → E6 + balas trocando de frente → 3/4 → de lado | órbita: pan para a esquerda + tilt para cima, com borrão |
| f72–f150 | E6 + balas E5 de lado com brilho e rastro | quase parada; balas a ~10 px/s; uma bala vira rastro e some entre f100 e f130 |

Áudio: o mesmo do Zack em tempo (rajada, clique e assobio das balas), com a voz Jarnathan expressivo. Legendas no mesmo lugar e no mesmo tempo.
