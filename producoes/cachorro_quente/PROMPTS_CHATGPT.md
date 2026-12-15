# Cachorro-quente: prompts para o ChatGPT

> **Substituído pela v2** (`PROMPTS_CHATGPT_v2.md`): o dono achou as imagens desta versão "muito ruins".

**Como usar**
1. Abra uma conversa nova no ChatGPT e anexe a folha de estilo aprovada `assets/estilo/padrao_folha_personagens_pelotao.png`.
   - Ela serve **só como referência de estilo**: traço, forma de cápsula, cabeça branca e textura pintada.
   - Os personagens são **novos**. Nada do pelotão nem do samurai é reaproveitado.
2. Gere primeiro a **P0**. Depois, anexe a P0 gerada em todos os pedidos de personagem.
3. Os cenários vêm **vazios**. Os personagens entram por cima, animados por código.
4. **Notas do dono:**
   - cabeça menor e tronco um pouco maior que os do samurai;
   - pernas retas.

---

### P0: folha de personagens · horizontal 1536x1024
Anexe: `assets/estilo/padrao_folha_personagens_pelotao.png`
```
Horizontal 1536x1024. A clean character model sheet in EXACTLY the same art style as the attached sheet (hand-inked thick dark outline, painterly textured capsule-shaped bodies, round plain white heads, thin straight black stick legs, simple sneakers, soft studio light, plain light-grey background) — but these are BRAND-NEW characters, do not copy any character from the attached sheet. Proportions: the head is SMALL (head height = 30% of the body capsule height), the body capsule is TALL and wide, legs straight. Front view, full body, evenly spaced, each face blank white (no eyes, no mouth — faces are added later). NO arms (arms are added later). From left to right:
1) THE CUSTOMER: casual guy, light-blue hoodie body with a small pocket, short messy black hair, white sneakers.
2) LUCAS THE GRILL COOK: white cook jacket body with two rows of buttons, a red apron, a tall white chef toque on the head, a few grease stains, black clogs.
3) MARCOS THE HELPER: yellow polo shirt body with a small hot-dog logo patch, a backwards red baseball cap, curly brown hair, a green apron, worn sneakers.
4) BABY TWIN A: tiny baby version (half the size), white onesie, a tiny white chef toque like Lucas.
5) BABY TWIN B: tiny baby version (half the size), yellow onesie, a tiny backwards red cap like Marcos.
No text, no logos, no watermark.
```

### P1: cada personagem isolado em fundo verde · vertical 1024x1536 (um pedido por personagem)
Anexe: a P0 gerada
```
Vertical 1024x1536. Character number N from the attached sheet, ALONE, front view, full body, centered, identical design, blank white face, no arms, on a flat pure chroma-green background (#00FF00), no shadow on the background. No text.
```
Faça para N = 1, 2, 3, 4 e 5. Para o cliente, gere também uma versão **grávido**: o mesmo moletom azul, com a cápsula do corpo muito mais redonda embaixo, como uma barriga de 9 meses.

---

### C1: barraca de cachorro-quente à noite · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic night street scene in Brazil: a small street hot-dog stand (a metal cart with a striped awning, a flat steel griddle with steam, bottles of ketchup and mustard, a menu board with no readable text, string of warm bulbs) on a sidewalk. Camera at chest height, horizon at 45% of the image height. The stand occupies the upper-left half; the sidewalk in front of it (lower center) is EMPTY. Warm bulb light on the cart, cool blue street light from the right, wet asphalt reflections. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials, physically correct light and shadows. No text, no logos, no watermark.
```

### C2: atrás da barraca, a chapa (Lucas) · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic close view behind the counter of the same street hot-dog stand at night: a large flat steel griddle in the lower third with sausages and onions sizzling, steam and smoke rising, a metal spatula resting on the edge, squeeze bottles, a stack of buns. Camera at chest height, looking at the griddle from the customer side, the space BEHIND the griddle (center of the image) is EMPTY for a cook to be added. Warm bulb light. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic. No text, no logos, no watermark.
```

### C3: fundo da barraca (Marcos) · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic back area of the same street hot-dog stand at night: a small steel sink, plastic buckets of sauce, a crate of sausages, napkin boxes, a trash can, a tiled wall with grease marks. Camera at chest height. The center of the image is EMPTY for a helper to be added. Warm bulb light mixed with cool street light. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic. No text, no logos, no watermark.
```

### E1: cachorro-quente mordido · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic macro close-up of a Brazilian hot dog (soft bun, sausage, tomato sauce, corn, potato sticks) with a big bite taken out of it. In the bitten end, a translucent beige rubber ring of a rolled latex condom is visible stuck between the sausage and the bun, slightly stretched. Shallow depth of field, warm street-food light, dark blurred night background. No hands, no people. No text, no logos, no watermark.
```
Se o ChatGPT recusar, troque o anel por: "a small translucent beige rubber ring, like a rolled latex balloon".

### C4: quarto de maternidade · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic hospital maternity room by day: a hospital bed with white sheets in the center (the bed is EMPTY), a window with soft daylight on the left, a small "welcome baby" garland with blue and yellow flags (no readable text), a bassinet, a monitor, a vase of flowers, a few balloons. Camera at chest height, slightly wide. Soft warm daylight. EMPTY: no people.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic. No text, no logos, no watermark.
```

### C5: calendário (passagem de 9 meses) · vertical 1024x1536
```
Vertical 1024x1536. Photorealistic wall paper calendar hanging on a plain kitchen wall, big month pages (the month name area blank, only numbered day grid), a few pages lifting as if blown by wind. Soft daylight. No text other than day numbers, no logos, no watermark.
```
