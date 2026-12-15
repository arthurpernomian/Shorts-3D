# Cachorro-quente: prompts de imagem v2 (com frames do Rick Clips como referência)

**Por que v2.** O dono achou as imagens da v1 "muito ruins". Ele pediu:
- frames do Rick Clips como referência visual;
- o contorno dos bonecos;
- personagens mais magros, "não muito bolinha";
- textura e riqueza de detalhes.

O estilo vem do guia fixo `assets/estilo/GUIA_PROMPTS_RICK.md`.

**Anexos.** Os frames de referência são `R_*.jpg` (enviados junto). Em cada prompt, a linha "Anexe" diz quais anexar. Depois que a P0 for aprovada, anexe também a P0 nos pedidos de personagem.

**Ordem:**
1. P0
2. P1a–P1f
3. C1–C5
4. E1

---

## Personagens

### P0: folha dos personagens novos · horizontal 1536x1024
Anexe: `R_1470.jpg`, `R_0420.jpg`
```
Horizontal 1536x1024. Character design sheet of FIVE brand-new characters for a short comedy about a Brazilian street hot-dog stand, standing in a row, front view, full body, evenly spaced, on a plain warm-grey studio background with soft contact shadows. Each has a simple face drawn like the references (thick black bar eyebrows, black oval eyes, a short curved mouth line). From left to right:
1) THE CUSTOMER: young skinny guy, light-blue zip hoodie with a kangaroo pocket, drawstrings, ribbed cuffs and a small worn patch, short messy black hair drawn as a few spiky ink strokes on top of the head, white sneakers with grey soles.
2) LUCAS THE GRILL COOK: tall white double-breasted cook jacket with two rows of buttons, grease and ketchup stains, a red apron with a stitched pocket and a towel hanging from the waist string, a tall pleated white chef toque, thin moustache.
3) MARCOS THE HELPER: mustard-yellow polo shirt with a small embroidered hot-dog patch, a green apron with sauce splashes, a backwards red baseball cap, curly brown hair poking out, slightly sleepy eyes.
4) BABY TWIN A: tiny baby (one third of the adult height), white onesie with snaps, a tiny white chef toque like Lucas.
5) BABY TWIN B: tiny baby (one third of the adult height), mustard-yellow onesie, a tiny backwards red cap like Marcos.
Proportions for the adults: head width = torso width, torso height = 1.6 x torso width, legs as long as the torso, all slim.
STYLE — CHARACTER: match the attached reference frames exactly in rendering: flat 2D cartoon character with a THICK continuous black ink outline; a big flat off-white round head (same width as the torso), barely shaded; a SLIM tall oval torso about 1.6 times taller than wide (NOT a ball, NOT chubby); clothing painted with rich hand-made detail: patterned fabric bands, stitches, buttons, collars, sashes, small badges, 2–3 tone cel shading, visible fabric and paper grain texture, drawn folds; thin straight black stick arms and legs with small rounded nub hands and feet. Brand-new character, do not copy any character, costume or emblem from the references.
No text, no logos, no watermark.
```

### P1a–P1e: peças para animar, uma por personagem · vertical 1024x1536
Anexe: a P0 aprovada e `R_1470.jpg`
```
Vertical 1024x1536. Character number N from the attached approved sheet, ALONE, front view, centered, exactly the same design, outline and textures, showing ONLY the head and the torso (with clothes, hat and hair). BLANK white face: no eyes, no eyebrows, no mouth. NO arms and NO legs. Flat pure chroma-green background (#00FF00), no shadow, no floor.
STYLE — CHARACTER: match the attached reference frames exactly in rendering: flat 2D cartoon character with a THICK continuous black ink outline; a big flat off-white round head (same width as the torso), barely shaded; a SLIM tall oval torso about 1.6 times taller than wide (NOT a ball, NOT chubby); clothing painted with rich hand-made detail: patterned fabric bands, stitches, buttons, collars, sashes, small badges, 2–3 tone cel shading, visible fabric and paper grain texture, drawn folds; thin straight black stick arms and legs with small rounded nub hands and feet. Brand-new character, do not copy any character, costume or emblem from the references.
```
Faça um pedido para cada N = 1, 2, 3, 4 e 5.

### P1f: o cliente grávido · vertical 1024x1536
Anexe: a P0 aprovada e a P1a (cliente)
```
Vertical 1024x1536. The SAME customer from the attached image (light-blue zip hoodie, messy black hair), ALONE, front view, centered, head and torso only, but now 9 months pregnant: the lower half of the torso bulges into a big round belly, the hoodie stretched tight over it with the zipper straining and the pocket pulled sideways. BLANK white face, NO arms, NO legs. Flat pure chroma-green background (#00FF00), no shadow.
STYLE — CHARACTER: match the attached reference frames exactly in rendering: flat 2D cartoon character with a THICK continuous black ink outline; a big flat off-white round head (same width as the torso), barely shaded; a SLIM tall oval torso about 1.6 times taller than wide (NOT a ball, NOT chubby); clothing painted with rich hand-made detail: patterned fabric bands, stitches, buttons, collars, sashes, small badges, 2–3 tone cel shading, visible fabric and paper grain texture, drawn folds; thin straight black stick arms and legs with small rounded nub hands and feet. Brand-new character, do not copy any character, costume or emblem from the references.
```

---

## Cenários (vazios)

### C1: barraca de cachorro-quente à noite · vertical 1024x1536
Anexe: `R_0900.jpg`, `R_0720.jpg`
```
Vertical 1024x1536. A Brazilian street hot-dog stand on a city sidewalk at night: a metal food cart with a red-and-white striped awning, a steaming flat griddle, squeeze bottles of ketchup, mustard and mayo, a glass box of potato sticks, a stack of buns, a menu board with no readable text, a string of warm light bulbs, plastic stools, a trash can with napkins, a parked scooter in the background, building walls with graffiti-free posters, wet asphalt reflections. Camera at chest height (1.3 m), horizon at 45% of the image height. The cart occupies the upper-left 55% of the image; the sidewalk in front of it, from 30% to 75% of the width and 55% to 95% of the height, is EMPTY (a character will be added there, standing). Warm bulb light on the cart, cool blue street light from the right, light steam from the griddle.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

### C2: atrás do balcão, a chapa (Lucas) · vertical 1024x1536
Anexe: `R_0330.jpg`, `R_0900.jpg`
```
Vertical 1024x1536. The SAME hot-dog stand seen from the customer side, close: a big flat steel griddle across the bottom 30% of the image with sizzling sausages, onions and a burger patty, thick steam rising, a metal spatula, squeeze bottles, a roll of paper towels, a small radio, a stack of buns, a menu board behind (no readable text), warm light bulbs above. The space BEHIND the griddle, from 30% to 70% of the width and 25% to 70% of the height, is EMPTY (a cook will be added there). Camera at chest height, horizon at 50%.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

### C3: fundo da barraca (Marcos) · vertical 1024x1536
Anexe: `R_0330.jpg`, `R_0900.jpg`
```
Vertical 1024x1536. The back corner of the SAME hot-dog stand at night: a small dented steel sink with a dripping faucet, plastic buckets of tomato sauce, a crate of sausages, napkin boxes, a mop leaning on the wall, a tiled wall with grease marks, a calendar with blank pages, a hanging warm bulb. The center, from 30% to 70% of the width and 25% to 75% of the height, is EMPTY (a helper will be added there). Camera at chest height, horizon at 50%.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

### C4: quarto de maternidade · vertical 1024x1536
Anexe: `R_0330.jpg`
```
Vertical 1024x1536. A cheerful hospital maternity room by day: a hospital bed with white sheets and a light-blue blanket in the center (the bed is EMPTY, its pillow at 50% of the width and 52% of the height), a window with soft daylight and light curtains on the left, a garland of little blue and yellow flags (no readable text), a clear bassinet on the right, a heart-rate monitor, a vase of flowers, three balloons, a chair with a folded blanket. Camera at chest height, slightly wide, horizon at 50%. Soft warm daylight.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

### C5: calendário (passagem de 9 meses) · vertical 1024x1536
Anexe: `R_0330.jpg`
```
Vertical 1024x1536. A paper wall calendar hanging on a nail on a kitchen wall with old tiles, big pages showing only a grid of day numbers (no month names, no other text), a few pages lifting as if blown by wind, a small shelf with a coffee mug and a plant beside it. The calendar centered at 50% of the width and 45% of the height, about 55% of the image width. Soft daylight.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```

### E1: cachorro-quente mordido · vertical 1024x1536
Anexe: `R_1170.jpg`
```
Vertical 1024x1536. Close-up of a Brazilian street hot dog filling the center of the image (soft bun, sausage, tomato sauce, sweet corn, peas, potato sticks, grated cheese) with a big bite taken out of the right end; in the bite, a translucent beige rolled rubber ring of a latex condom is visible stuck between the sausage and the bun, slightly stretched. Warm street-food light, dark blurred night background with bokeh bulbs. No hands, no people.
STYLE — WORLD: match the attached reference frames in rendering: stylized high-end 3D animated-film look (Unreal Engine 5), NOT photorealistic: slightly simplified shapes with rich detail, many textured props (worn wood, fabric, scratched metal), soft global illumination, warm practical lights against cool ambient light, gentle depth of field, cinematic vertical composition. No text, no logos, no watermark, no subtitles.
```
Se o ChatGPT recusar, troque o anel por: "a small translucent beige rubber ring, like a rolled latex balloon".
