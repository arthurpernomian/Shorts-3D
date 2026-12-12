# Samurai 15 s: prompts v2 (proporção do Rick e vistas intermediárias)

**Para que servem:**
1. **Personagens com a proporção medida no original.** Medi no esqueleto, frame a frame (`desmontagens/dados/samurai_esqueleto.json`):
   - **herói:** do centro da cabeça ao quadril, 1,3 cabeça; do quadril ao pé, 1,4 cabeça;
   - **capitão:** do centro da cabeça ao quadril, 1,45 cabeça.

   Os personagens da primeira rodada têm o corpo com 2,15 cabeças, por isso ficaram compridos.
2. **Vistas intermediárias** para a câmera andar sem cortes:
   - da estrada até a fogueira;
   - da fogueira subindo até o alto;
   - do exército até a vila.

**Como pedir:**
- Use a mesma conversa do ChatGPT onde as imagens anteriores foram feitas, se ainda existir. Assim o estilo fica igual.
- Gere uma imagem por mensagem e me devolva com o nome (B1n, B2n…).

**Anexos:**
- **Guias de proporção:** `producoes/samurai15/anexos/G1_proporcao_heroi.png` e `G2_proporcao_capitao.png`.
- **Imagens da rodada anterior:** `producoes/samurai15/imagens/`.
- **Esboços de enquadramento:** `producoes/samurai15/anexos/esbocos/`. São o frame do original desfocado, com marcações.

---

## Personagens (fundo verde, sem braços, sem pernas, rosto em branco)

### B1n: herói de frente · vertical 1024x1536
Anexe: `B1_heroi_frente.png` (anterior) + `G1_proporcao_heroi.png`
```
Vertical 1024x1536. The SAME hero as the first attached image (same hair, topknot, red headband, amber striped robe, brown sash, same hand-inked outline and painterly texture), but RE-PROPORTIONED exactly like the attached proportion guide: the capsule body is SHORT and ROUND — its height is only 0.9 times the head diameter and its width 0.85 times the head diameter (like a small egg under a big head). Front three-quarter view turned slightly to the right. WITHOUT ARMS, WITHOUT LEGS (the body ends at the rounded bottom), BLANK FACE (plain white head, no eyes, no mouth). Solid flat pure green background (#00FF00), no shadow. Lit from the upper left. The head diameter must be 360 px, centered horizontally, head center at 40% of the image height. No text.
```

### B2n: herói de costas · vertical 1024x1536
Anexe: `B2_heroi_costas.png` + `G1_proporcao_heroi.png`
```
Vertical 1024x1536. The SAME hero seen from behind as the first attached image (hair, topknot, red headband knot, striped robe, sash knot), RE-PROPORTIONED like the attached guide: SHORT ROUND body, height 0.9 times the head diameter, width 0.85 times. WITHOUT ARMS, WITHOUT LEGS. Solid flat pure green background (#00FF00), no shadow. Head diameter 400 px (including hair), centered, head center at 40% of the image height. No text.
```

### B6n: herói de perfil, inclinado para frente (para o arremesso do plano 1) · vertical 1024x1536
Anexe: `B1_heroi_frente.png` + `G1_proporcao_heroi.png`
```
Vertical 1024x1536. The SAME hero, same proportions as the attached guide (short round body 0.9 head tall), seen from the SIDE facing RIGHT, the whole figure leaning forward about 35 degrees as if crouching to bowl a ball. WITHOUT ARMS, WITHOUT LEGS, BLANK FACE (white head, no features). Solid flat pure green background (#00FF00), no shadow. Head diameter 340 px. No text.
```

### B3n: capitão de frente · vertical 1024x1536
Anexe: `B3_capitao.png` + `G2_proporcao_capitao.png`
```
Vertical 1024x1536. The SAME captain as the first attached image (wide navy hat with gold rim, golden dome and white plume, dark hair at the sides, deep-blue robe with gold trim, epaulettes, golden sash and bow, gold wave pattern at the hem), RE-PROPORTIONED like the attached guide: the capsule body is SHORT — its height 1.05 times the head diameter and its width 0.9 times. Front three-quarter view turned slightly to the left. WITHOUT ARMS, WITHOUT LEGS, BLANK FACE (plain white head, no eyes, no mouth, no mustache). Solid flat pure green background (#00FF00), no shadow. Head diameter 300 px (white part, without the hat), centered, head center at 42% of the image height. No text.
```

### B4n: os quatro soldados · horizontal 1536x1024
Anexe: `B4_soldados.png` + `G1_proporcao_heroi.png`
```
Horizontal 1536x1024. The SAME four soldiers as the first attached image (red padded one, green, cream, purple; same caps, headbands and sashes), RE-PROPORTIONED like the attached guide: SHORT ROUND bodies, 0.9 times the head diameter. The red one STANDING, the other three SITTING on an invisible bench with thin black stick legs bent at the knee. WITHOUT ARMS, BLANK FACES. Clearly separated, solid flat pure green background (#00FF00), no shadows, lit warm from the right (campfire) with a cool blue rim from behind. Each head 190 px wide. No text.
```

---

## Vistas intermediárias (cenário vazio, sem personagens)

### F2m: estrada, acampamento a meia distância (frames 55–75) · vertical 1024x1536
Anexe: `F2a_estrada.png` + `F2b_fogueira.png` + `F2m_estrada_meio.jpg`
```
Vertical 1024x1536. The SAME road and the SAME enemy camp as the two attached images, at a distance BETWEEN them: camera 40 cm above the dirt road, the camp now at medium distance, filling the middle third of the image — the wooden bench on the left of the road, the campfire with its stone ring and iron tripod on the right, white tents, crates, barrels and the black banners with the white three-dot emblem behind. Horizon at 42% of the image height. Full moon at 49% of the width and 38% of the height. Same night light: cool blue moonlight, warm firelight. EMPTY: no people, no characters, nothing on the road. Use the attached sketch only for the camera angle.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials, physically correct light and shadows. No text, no logos, no watermark.
```

### F2c: a fogueira vista de cima, com a câmera subindo (frames 119–136) · vertical 1024x1536
Anexe: `F2b_fogueira.png` + `F2c_fogueira_de_cima.jpg`
```
Vertical 1024x1536. The SAME campfire, bench, tents and banners as the attached image, now seen from 6 meters high, camera tilted down 30 degrees, as a crane shot rising: the bench at 30% of the width and 55% of the height, the campfire at 66% of the width and 60% of the height, the camp's tents, crates and banners around them, and beyond the camp the beginning of a huge army camp with more fires toward the horizon. Horizon at 30% of the image height, full moon at 46% of the width and 36% of the height. EMPTY: no people. Same night light. Use the attached sketch only for the camera angle.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials. No text, no logos, no watermark.
```

### F3m: do fim do exército para o campo, voo a 25 m (frames 146–162) · vertical 1024x1536
Anexe: `F3a_exercito.png` + `F3b_vila.png` + `F3m_exercito_ao_campo.jpg`
```
Vertical 1024x1536. Aerial night view from 25 meters high, camera tilted down 20 degrees, flying forward: in the bottom third, the last tents and campfires of the SAME army camp as the first attached image; in the middle, the camp ends and dark grain fields begin, crossed by a dirt road; far away, the SAME village as the second attached image with a few warm windows, round trees and low mountains. Horizon at 38% of the image height, full moon at 60% of the width and 30% of the height. No people close to the camera. Use the attached sketch only for the camera angle.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, slight haze in the distance. No text, no logos, no watermark.
```

### F3n: voo baixo sobre o capim, rumo à vila (frames 166–190) · vertical 1024x1536
Anexe: `F3b_vila.png` + `F4_muralha.png` + `F3n_campo_rumo_a_vila.jpg`
```
Vertical 1024x1536. Low night flight 4 meters above a field of tall silver grass that fills the bottom half of the image, the SAME village as the first attached image now at medium distance in the center (warm lit windows, thatched and tiled roofs, round trees), the dark plain and low mountains beyond. Horizon at 42% of the image height, full moon at 61% of the width and 32% of the height, the same size and the same clouds as the moon in the second attached image. EMPTY: no people. Use the attached sketch only for the camera angle.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic at night, real materials. No text, no logos, no watermark.
```

---

## O que eu faço quando as imagens chegarem
- **Personagens:**
  - entram no lugar dos atuais com a proporção do original;
  - braços e pernas vêm do esqueleto medido frame a frame (`ferramentas/v3/esqueleto.py`), e não mais de poses estimadas;
  - o B6n entra no arremesso do plano 1, quando o herói se inclina 35° para frente.
- **Cenários:**
  - F2a → F2m → F2b viram um avanço contínuo pela estrada, com fusões curtas e a câmera medida;
  - F2b → F2c → F3a → F3m → F3n → muralha viram a subida da grua e o voo, com a lua no mesmo ponto em todas as trocas.
