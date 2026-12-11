# Desmontagem: Zack D Films (4 vídeos) + Rick Clips (2 vídeos)

Data: 2026-12-11. Fonte: Drive › Shorts Histórias 3D. Dados brutos em `dados/` (medição de todos os frames, transcrição com tempo por palavra).

Regra de honestidade: números vêm de medição (`ferramentas/medir.py`, `resumo.py`). O fluxo óptico foi calculado em 270x480 e a velocidade reescalada para pixels de 1080x1920. Olhei frames em folhas de 1 por segundo e em recortes de resolução cheia. **Fichas de cena completas, plano a plano, ainda não foram feitas**: entram quando cada vídeo for recriado.

## Vídeos

| Arquivo | Canal | Duração | fps | Palavras | Palavras/min | Trocas de plano | Plano mediano | Volume |
|---|---|---|---|---|---|---|---|---|
| Why One Shooter Gets A Blank Round | Zack | 26,9 s | 29,97 | 80 | 183 | 18 | 0,73 s | -8,5 LUFS |
| How To Escape A Car Trunk | Zack | 26,2 s | 29,97 | 81 | 189 | 13 | 0,90 s | -11,9 LUFS |
| How Stitches Work | Zack | 31,1 s | 29,97 | 77 | 151 | 0 (plano único) | 31 s | -12,0 LUFS |
| Teenage Sisters Forced To Form A Band | Zack | 40,8 s | 29,97 | 111 | 165 | 31 | 0,83 s | -10,9 LUFS |
| Why Astronauts Can't Flush in Space | Rick | 61,3 s | 30 | 204 | 201 | 34 | 1,13 s | -14,1 LUFS |
| The Spike Effect | Rick | 60,2 s | 30 | 224 | 224 | 37 | 1,23 s | -14,1 LUFS |

"Troca de plano" = corte seco detectado pelo histograma **ou** pico de movimento de câmera acima de 700 px/s (os dois canais quase não usam corte seco: trocam de lugar com um chicote borrado).

## Parte A — Visual

### Zack D Films
- **Imagem**: 3D quase fotorrealista (interpretação: Unreal Engine com personagens tipo MetaHuman). Pele com poros, tecidos com textura, luz do dia suave, sombras macias. Personagens humanos realistas com expressões exageradas.
- **Câmera nunca para**: apenas 0 a 9% dos frames estão parados (velocidade abaixo de 30 px/s). Velocidade mediana de 62 a 321 px/s e picos de 1.900 a 2.800 px/s.
- **Transição-assinatura**: a câmera acelera em curva suave até cerca de 2.000 px/s, o motion blur esconde a troca de cenário e ela desacelera no plano novo. Exemplo medido na banda, em 4,3–5,8 s: 200 → 2.079 → 159 px/s em 1,5 s, com componente radial positiva (avança "para dentro"). A maioria dos chicotes é lateral (lateral 11 / avanço 3 / recuo 2 no vídeo do pelotão).
- **Plano único** é a exceção: o vídeo dos pontos é um close contínuo de 31 s que mostra um processo (cicatrização) por camadas.
- **Recursos**: balão de pensamento com borda rasgada para flashback ou imaginação, câmera subjetiva (POV), objetos em câmera lenta (as balas), letreiros e capas com texto legível.
- **Cor**: muda por tema. Deserto claro (brilho 157, saturação 63), porta-malas azul-noite monocromático (brilho 114, saturação 202), palco verde-neon. Cada vídeo tem uma cor dominante.
- **Legenda**: 2 a 4 palavras por vez, branca, fonte sem serifa bem pesada e arredondada, com contorno preto fino e sombra. Fica centralizada, com o centro em cerca de 78% da altura. Troca no ritmo da fala, sem animação de entrada.
- **Marca**: o nome do canal aparece estampado em objetos (macacão do prisioneiro) e no último frame. Não copiar.

### Rick Clips
- **Imagem**: personagens 2D chapados dentro de cenários 3D estilizados (cidade de brinquedo, estação espacial). Os bonecos ficam em pé no mundo 3D e projetam sombra no chão.
- **Boneco**: cabeça redonda branca grande, contorno preto, olhos e boca simples bem expressivos (gota de suor, olhos esbugalhados, boca aberta). O corpo é a roupa em cor chapada (colete neon, macacão amarelo) e os braços e pernas são traços pretos finos. Acessórios marcam o papel: quepe, fone, crachá "NEW GUY".
- **Câmera e ritmo**: o mesmo princípio do Zack, ainda mais rápido no texto. Trocas a cada 1,1–1,2 s (mediana), picos de 2.700 a 3.000 px/s e 7% dos frames parados.
- **Legenda**: **1 palavra por vez**, branca, pesada, contorno preto, com o centro em cerca de 70% da altura.
- **Texto diegético**: placas e telas com texto grande ("NO FLUSHING TONIGHT", "OFF COURSE", "SEAT BELT CHECKPOINT") contam a história sem narração.

## Parte B — Conteúdo

### Zack D Films (a identidade pedida)
1. **Gancho = afirmação-choque completa na primeira frase** (0 a 4 s), sem "você sabia".
   - "When a firing squad shoots a prisoner, one of the bullets actually isn't real."
   - "He pulled his daughters out of school and forced them to play music from morning till night."
   - "If you're trapped in the trunk of a vehicle, you should immediately start searching for…"
   - Fórmulas: **"Quando X, Y surpreendente"**, **"Se você estiver em X, faça Y"**, **"Ele fez algo estranho com alguém"**.
2. **Virada "You see,"** logo depois do gancho (em 2 dos 4 do Zack e nos 2 do Rick): a frase avisa que a explicação começou.
3. **Explicação em 3 a 5 passos causais**, uma imagem por passo. Cada frase vira uma ação visível.
4. **Fecho = o porquê humano ou a consequência**, que ecoa o gancho ("…sleep at night knowing there was a chance that they weren't the one"). Não há chamada para ação, despedida ou pergunta: o vídeo acaba e recomeça (loop).
5. **Duração**: 26 a 41 s, com 77 a 111 palavras e 150 a 190 palavras por minuto.
6. **Narrador**: voz masculina neutra, segunda pessoa ("you") para tutorial e terceira para história, tempo presente ou passado simples. Sem piada, sem opinião, sem emoção exagerada.
7. **Tipos de tema**: fato curioso com procedimento real (pelotão), sobrevivência ("como escapar"), corpo humano (pontos) e história real bizarra (banda).

### Rick Clips (contraste)
Mesmo gancho-choque e "You see,", mas em uma **mini-história de 60 s** com personagem, conflito, reação do grupo e uma pergunta no meio ("But how do you get lost from one flush?") antes da explicação científica. Fica mais perto de 200 a 224 palavras por minuto.

## Parte C — Plano de recriação (resumo)

O que o dono pediu: **conteúdo e visual do Zack** com os **bonecos 2D no estilo do Rick Clips**.
- Cenários: 3D quase fotorrealista como no Zack (luz do dia suave, texturas reais), e não o 3D de brinquedo do Rick.
- Personagens: bonecos 2D próprios no estilo do Rick, de cabeça branca e membros de traço, **desenhados para o canal**, sem copiar os personagens dele. O contraste "boneco chapado em mundo realista" é o diferencial.
- Câmera, chicotes, legenda de 2 a 4 palavras e duração de 26 a 41 s seguem o Zack.
- Conteúdos de terceiros trocados: nada de marca d'água, nome de canal ou texto copiado. A história da banda (The Shaggs) é real e pode ser contada com roteiro próprio.
- Decisões pendentes estão em `../DECISOES.md`.
