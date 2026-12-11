# Pelotão — prompts para o ChatGPT (v2)

Vídeo: "Choque e Porquê" × "Boneco no Mundo Real". Narração pronta (voz Matheus, 25,95 s).
Base: desmontagem frame a frame (todos os 804 frames do Zack "Blank Round" e todos os 3.641 frames dos dois do Rick), em `cerebro/desmontagens/`.

## Como usar

1. **Primeiro gere a folha de personagens** (prompt 0), anexando as imagens `BONECO_estilo_1` a `BONECO_estilo_5`. Se gostar, ela vira a referência fixa de todas as cenas.
2. **Para cada cena**, anexe:
   - a folha de personagens aprovada;
   - `BONECO_estilo_3` (mostra como o boneco pisa no chão e faz sombra);
   - o `Cxx_cenario_zack.jpg` da cena, que mostra a composição e a luz a copiar.
3. Peça sempre **imagem vertical 1024x1536**. Eu recorto para 9:16 e faço os movimentos de câmera e os chicotes no código, então **deixe ar nas bordas**.
4. Gere **uma imagem por mensagem**. Se uma cena tiver variações de expressão, peça a segunda na mesma conversa: "mesma imagem, só troque a expressão para…".
5. Me devolva as imagens com o nome da cena (C01, C02…) na pasta do Drive.

As imagens do Zack e do Rick servem só como referência de estilo e composição. Os prompts pedem personagens novos, sem legendas, logotipos ou nomes de canais.

---

## O que medi nos bonecos do Rick (o que faltou no meu primeiro prompt)

| Traço | Como é de verdade (frames em resolução cheia) | O que errei antes |
|---|---|---|
| Cabeça | grande, levemente oval, **≈1,3× mais larga que o tronco**, quase branco puro (p5 do brilho = 225); o cinza aparece só junto ao contorno, no lado da sombra | branca chapada, sem luz |
| Contorno | **grosso** (na cabeça, ~2× o que o ChatGPT fez na v1), preto-amarronzado, de nanquim, irregular | vetor uniforme |
| Rosto | sem nariz e sem orelha; sobrancelhas grossas, olhos em traço ou olhos brancos redondos com pupila; boca preta, às vezes com fileira de dentes brancos; gota de suor azul | olhos de ponto, boca de linha |
| Cabelo | **pintado, com textura de mechas** e volume | inexistente ou chapado |
| Corpo | **cápsula lisa e limpa**, uma cor base com sombra suave, no máximo 2–3 detalhes pequenos (botão, bandeira, crachá); sem bolsos nem cintos | retângulo de roupa |
| Braços | traço preto fino com **mão em bolinha escura** | — |
| Pernas | traço preto fino, **compridas (~metade da altura)**, sem sapato | com sapatos |
| Luz | recebe a luz da cena (luz azul de contorno à noite, sol de dia) e **projeta sombra no chão 3D** | sem luz e sem sombra |
| Animação | não há frame repetido nos 3.641 frames: tudo se mexe o tempo todo (corpo balança, expressões trocam em 1–3 frames) | — |

## Bloco de estilo (já está dentro de cada prompt)

> STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes: thick eyebrows; eyes as curved lines, or white round eyes with black outline and small pupils; a black mouth, sometimes showing a row of small white teeth. Hair, when present, is a painted, textured cap with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading, with small drawn details. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), with no shoes. Characters are lit by the scene's light, have a rim light matching the environment, and cast soft contact shadows on the 3D ground.
>
> STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic. Real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.

## Elenco (nosso, desenhado no estilo acima)

- **SOLDADO RAFA**: corpo-cápsula de camiseta tática camuflada cinza-oliva (camuflagem digital clara, como os uniformes do Zack), boné camuflado do mesmo padrão, cabelo castanho pintado aparecendo nas laterais, expressão neutra.
- **SOLDADOS 2, 3 e 4**: o mesmo uniforme e boné. Muda só o detalhe do rosto: bigode de traço grosso, sobrancelhas retas, ou cabelo preto aparecendo.
- **PRISIONEIRO**: corpo-cápsula de macacão laranja-tijolo (#C0573F), venda preta nos olhos, amarrado com corda grossa a um poste de madeira.
- **OFICIAL**: corpo-cápsula de farda verde-escura com botões dourados, quepe verde-escuro com distintivo dourado, bigode grosso, cara séria.

---

## Prompt 0 — Folha de personagens

Anexar: `BONECO_estilo_1` a `BONECO_estilo_5`.

```
Using the attached images ONLY as a reference for the drawing style (do not copy those specific characters, their clothes, name tags or text), create a character model sheet of 4 NEW characters in exactly that style, standing full body on a neutral light-grey studio floor with soft contact shadows, front 3/4 view, evenly spaced, vertical 1024x1536:

1) SOLDIER: capsule body = light grey-olive digital-camo tactical shirt (like modern army combat shirt), matching digital-camo soft cap, painted brown hair visible at the sides, neutral face.
2) SOLDIER WITH MUSTACHE: same uniform and cap, thick black stroke mustache, straight eyebrows.
3) PRISONER: capsule body = brick-orange jumpsuit (#C0573F), black blindfold over the eyes, painted black hair.
4) OFFICER: capsule body = dark green uniform with gold buttons, dark green peaked cap with a gold badge, thick mustache, stern face.

STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters. Large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on one side. No nose, no ears. Bold black-stroke expressions: thick eyebrows, curved-line eyes or white round eyes with small pupils, black mouth sometimes with a row of small white teeth. Hair is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. No text, no labels, no logos.
```

---

## Cenas

Formato: tempo · narração · referência · movimento que eu faço no código.

### C01 · 0,00–0,70 s · "Quando um pelotão"
Ref: `C01_cenario_zack.jpg` · Código: chicote lateral de entrada (pico de ~1.800 px/s), desacelera em 0,4 s.
```
Vertical 1024x1536. Low camera at chest height, slight wide angle, looking along a straight line of 4 soldiers standing side by side in a vast bright desert, rifles held diagonally across their bodies (port arms). The nearest soldier fills the left third of the frame, the others recede to the right. Clear pale-blue sky, sun high and to the left, long crisp blue-grey shadows on fine pale sand, soft haze on distant dunes. The soldiers are the SOLDIER characters from the attached model sheet; their rifles are photorealistic wooden bolt-action rifles held by their ball hands. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C02 · 0,70–1,70 s · "de fuzilamento"
Ref: `C02_cenario_zack.jpg` · Código: panorâmica lenta para a direita (~250 px/s).
```
Vertical 1024x1536. Same desert and same line of 4 soldiers as before, now seen from slightly further away and from the front-left, all four visible, standing at attention with rifles at port arms, serious faces. Bright midday sun from the left, long shadows to the right, pale sand, pale blue sky taking the top 40%. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C03 · 1,70–3,00 s · "atira num prisioneiro"
Ref: `C03_cenario_zack.jpg` · Código: avanço lento (~270 px/s). As balas são adicionadas em camada, voando em direção ao poste.
```
Vertical 1024x1536. A single thick weathered wooden post standing in the middle of an empty desert, low dunes behind. The PRISONER character from the model sheet is tied to the post with thick rope wrapped around his capsule body, blindfolded, worried mouth, legs dangling straight down. Camera at eye level, about 6 meters away, post centered, lots of pale sky above. Soft midday light, short shadow at the base. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C04 · 3,00–5,00 s · "uma das balas não é de verdade."
Ref: `C04_cenario_zack.jpg` · Código: câmera lenta acompanhando as balas (~40 px/s) e um leve tremor de calor.
```
Vertical 1024x1536. Extreme slow-motion: five copper rifle bullets flying left to right through the air against a clear pale-blue sky, staggered at different depths, with very subtle motion trails. One of them, in the middle, is visibly different: it is a blank cartridge with a crimped star-shaped paper-closed tip instead of a pointed bullet. Bottom of frame: soft out-of-focus tops of desert dunes. Photorealistic metal, sun glints on the copper. No characters. STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C05 · 5,00–5,90 s · "Veja, antes da"
Ref: `C05_cenario_zack.jpg` · Código: chicote lateral de entrada.
```
Vertical 1024x1536. First-person point of view looking down at the viewer's own cartoon arm: a thin black line arm ending in a dark round ball hand, palm area holding a single brass blank cartridge with a crimped closed tip, held up toward the camera. Behind, slightly out of focus: soldiers in digital camo standing in the bright desert. Shallow depth of field, cartridge in sharp focus. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C06 · 5,90–6,80 s · "execução,"
Ref: `C06_cenario_zack.jpg` · Código: chicote lateral.
```
Vertical 1024x1536. Close medium shot in the desert: the OFFICER character from the model sheet, seen from the side, discreetly handing one brass cartridge to a SOLDIER with his ball hand; the soldier holds a wooden bolt-action rifle with the bolt open. Officer's face stern, soldier's eyes looking sideways. Camera at shoulder height, very close, shallow depth of field, bright sun from behind-left creating a warm rim light on both characters. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C07 · 6,80–7,60 s · "um dos rifles"
Ref: `C07_cenario_zack.jpg` · Código: chicote.
```
Vertical 1024x1536. Close-up of a photorealistic wooden bolt-action rifle held diagonally, bolt pulled back, chamber open. A cartoon dark round ball hand on a thin black line arm pushes a brass cartridge into the chamber. Behind: blurred camo torso of a SOLDIER character and pale desert. Shallow depth of field, crisp metal and wood texture, bright sun. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C08 · 7,60–8,30 s · "é carregado"
Ref: `C08_cenario_zack.jpg` · Código: chicote e avanço curto.
```
Vertical 1024x1536. Over-the-shoulder shot from behind a SOLDIER character: his capsule camo body fills the left half, his ball hand closes the rifle bolt with a firm push. Other soldiers in the line are blurred in the background, desert and sky. Camera very close, slightly low. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C09 · 8,30–9,40 s · "com uma bala de festim."
Ref: `C09_cenario_zack.jpg` · Código: aproximação lenta (Ken Burns, ~120 px/s).
```
Vertical 1024x1536. Macro photograph-like 3D render: two brass rifle cartridges lying side by side on a weathered wooden ammunition crate in the desert sun. Left: a normal cartridge with a pointed copper bullet. Right: a blank cartridge with a crimped star-shaped closed tip and no bullet. Very shallow depth of field, both cartridges sharp, warm sunlight, soft shadow. No characters. STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C10 · 9,40–11,20 s · "Ela dispara e dá"
Ref: `C10_cenario_zack.jpg` · Código: panorâmica (~190 px/s). Clarão de disparo e fumaça adicionados em camada no código.
```
Vertical 1024x1536. Diagonal side view of the line of 4 SOLDIER characters aiming their wooden bolt-action rifles to the right, rifles shouldered, ball hands on the stock and trigger, one eye closed in concentration. Camera at shoulder height near the first soldier, the line receding into depth. Bright desert, long shadows. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```
Variação C10b (mesma conversa): "same image, but every rifle has a bright muzzle flash and a small puff of smoke, and the soldiers' bodies lean back from the recoil."

### C11 · 11,20–12,30 s · "o mesmo coice que as outras"
Ref: `C11_cenario_zack.jpg` · Código: tremor de recuo (8 frames) e avanço.
```
Vertical 1024x1536. Medium close shot of one SOLDIER character (with mustache) just after firing: rifle kicked back against his shoulder, his white head tilted back, eyes squeezed shut as thick black curved lines, mouth a tight black grimace. Bright desert sun, rim light. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C12 · 12,30–13,50 s · "quando o gatilho é puxado."
Ref: `C12_cenario_zack.jpg` · Código: avanço rápido no gatilho.
```
Vertical 1024x1536. Extreme close-up of a photorealistic rifle trigger and trigger guard, a cartoon thin black line finger (the hand is a dark round ball) pulling the trigger. Wood grain and worn blued steel in sharp focus, camo sleeve and desert out of focus behind. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C13 · 13,50–14,40 s · "Mas nenhum soldado"
Ref: `C13_cenario_zack.jpg` · Código: chicote de entrada.
```
Vertical 1024x1536. Two SOLDIER characters standing in the desert, rifles lowered, turning their heads to look at each other with suspicious side-eye expressions (eyes as white circles with pupils looking sideways, one eyebrow raised). Camera at chest height between them. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C14 · 14,40–15,20 s · "sabe qual é"
Ref: `C14_cenario_zack.jpg` · Código: chicote.
```
Vertical 1024x1536. Low angle close shot of one SOLDIER character holding his rifle vertically in front of him, staring at it with a confused face (eyebrows raised unevenly, small wavy mouth), a small blue sweat drop on his head. Bright pale sky behind. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C15 · 15,20–16,50 s · "o rifle com festim."
Ref: nenhuma (cena nova) · Código: panorâmica lateral ao longo das armas (~300 px/s).
```
Vertical 1024x1536. Four identical photorealistic wooden bolt-action rifles standing upright side by side in a simple wooden rifle rack in the desert, seen from a low angle, sun glinting on the metal. Impossible to tell which one is different. No characters. STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C16 · 16,50–19,60 s · "Então ninguém tem certeza de quem matou o prisioneiro."
Ref: `C16_cenario_zack.jpg` · Código: avanço lento em direção ao soldado.
```
Vertical 1024x1536. First-person point of view: the viewer's thin black line arm with a dark round ball hand points accusingly at a SOLDIER character standing in front of a parked military truck with a camo canvas cover in the desert. The soldier looks back nervously, eyes wide (white circles with small pupils), a blue sweat drop, rifle held loosely. Bright sun, long shadows. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C17 · 19,60–22,40 s · "E cada soldado pode voltar pra casa"
Ref: `C17_cenario_zack.jpg` · Código: panorâmica lenta para a direita.
```
Vertical 1024x1536. Inside the clean modern entrance of a small house, white wall with a row of metal coat hooks, light wood door frame, soft daylight through a window. The SOLDIER character stands in profile, still in his camo shirt, hanging his camo cap on a hook with his ball hand, tired relieved face (eyes half closed lines, small sigh mouth). Soft indoor light, gentle shadows. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```

### C18 · 22,40–25,95 s · "e dormir à noite, sabendo que talvez não tenha sido ele."
Ref: `C18_cenario_zack.jpg` · Código: avanço lento em direção ao rosto (~150 px/s) e troca de expressão em C18b.
```
Vertical 1024x1536. Night, dark bedroom. Top-down camera looking straight down at the SOLDIER character lying in bed, now wearing a plain grey long-sleeve shirt (capsule body), cap off, painted brown hair, his white head on a pillow with a black-and-white ornate patterned pillowcase, dark headboard with geometric pattern. Eyes open, staring at the ceiling, thoughtful. Very low-key moonlight from the side, deep shadows, cool tones. STYLE — CHARACTERS: hand-drawn 2D cartoon stick-figure characters placed inside a photorealistic 3D scene. Each character has a large, slightly egg-shaped WHITE head (about as wide as the torso, about one third of total height) with a thick hand-inked dark brown-black outline of uneven weight and soft grey shading on the side away from the scene's light. No nose, no ears. Expressions drawn with bold black strokes. Hair, when present, is painted and textured with visible strands. The torso is an elongated capsule/bean shape that IS the clothing, solid color with subtle painterly texture and soft shading. Arms are thin black lines ending in small dark round ball hands. Legs are thin black lines, long (about half the height), no shoes. Characters are lit by the scene's light with a matching rim light and cast soft contact shadows on the 3D ground.
STYLE — WORLD: photorealistic 3D render like an Unreal Engine 5 cinematic, real materials and textures, soft natural light, physically correct shadows, slight wide-angle lens, crisp detail. No text, no captions, no logos, no watermark. Vertical 1024x1536.
```
Variação C18b (mesma conversa): "same image, but his eyes are now closed as calm curved lines and he has a small relieved smile."

---

## O que fica igual ao Zack e o que muda

- **Igual (feito por mim no código)**: a câmera nunca para, os chicotes com motion blur a cada 0,4–1 s, avanços e panorâmicas nas velocidades medidas, legenda branca de 2 a 4 palavras a 78% da altura, recuo dos disparos e cor por cena.
- **Limite de imagem parada**: no Zack e no Rick **nenhum frame se repete**, porque os personagens se mexem o tempo todo. Com imagens do ChatGPT, o boneco só se mexe quando trocamos de variação (C10b, C18b). Para o boneco se mexer de verdade em cada frame, cada imagem precisa passar por um gerador de imagem-para-vídeo (Kling, Veo ou Runway). Isso é uma decisão sua: dá para montar a primeira versão só com imagens paradas e decidir depois.

---

## Revisões

### Folha de personagens v1 (ChatGPT) — 2026-12-11 — reprovada
Arquivo: `chatgpt/P0_folha_personagens_v1.png`. Certo: cabeça branca, cabelo pintado, corpo em cápsula, mão em bolinha, pernas sem sapato, sombra no chão. Errado: cabeça da largura do tronco (deveria ser ~1,3×), tronco com bolsos, cinto e camuflagem de pixel, contorno fino, rosto pequeno, cabeça cinza demais (erro do meu prompt) e bigode igual no soldado 2 e no oficial. A correção foi enviada ao dono para usar na mesma conversa.

---

## Padrão aprovado e cenas que faltam (2026-12-11)

O dono aprovou o padrão das imagens recebidas. Em toda cena nova, anexe `P0_folha_personagens_APROVADA.png` e `C14_duvida_rifle.png` e comece o prompt com:

> Same exact style, characters, rendering quality and lighting as the attached approved images. Do not change the character design.

**Faltam**: C07, C11, C12, C13 (na v1 estão como recortes provisórios), mais as variações C10b e C18b.

**Erro de história em 4 imagens aprovadas** (o estilo está certo, o conteúdo não): em C01, C02 e C10 o **prisioneiro (de venda) e o oficial aparecem na fila segurando rifles**, como se fossem atiradores. Em C08 o prisioneiro aparece armado ao fundo. Se quiser corrigir, mande na mesma conversa da imagem: "same image, but replace the blindfolded prisoner and the officer in the line with two more soldiers identical to the first two (camo uniform and cap, different faces). Nothing else changes."
