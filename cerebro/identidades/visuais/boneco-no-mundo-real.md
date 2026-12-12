# Identidade visual — "Boneco no Mundo Real"

Status: rascunho. Nasceu de: desmontagem do Zack D Films (cenário, câmera, ritmo, legenda) + Rick Clips (personagens), em 2026-12-11. Outros nomes possíveis: "Traço no Real", "Cabeça Branca".

## PADRÃO DE IMAGEM APROVADO (2026-12-11) — seguir à risca

O dono aprovou as imagens do ChatGPT em `entrega/pelotao/chatgpt/` como **padrão oficial**. Toda produção nova segue esse padrão. Só pode mudar para melhor, nunca para pior.

Referências canônicas (anexar em todo prompt novo):
- `P0_folha_personagens_APROVADA.png` (elenco e traço)
- `C10_mirando.png` (bonecos no cenário de dia, sombras longas)
- `C14_duvida_rifle.png` (close com expressão e gota de suor)
- `C18_cama.png` (noite, luz azul)
- `C09_festim_vs_bala.png` (objeto 3D realista sem boneco)

O que define o padrão, como aparece nessas imagens:
- **Cenário**: render 3D fotorrealista, luz do sol forte com sombras longas e nítidas, materiais com textura real (madeira gasta, metal, areia com pedrinhas), céu azul limpo, profundidade de campo nos closes.
- **Bonecos**: cabeça branca grande com contorno escuro grosso, cabelo pintado com textura de pelos, corpo em cápsula com tecido texturizado (camuflagem digital, bolsos, cinto com bolsas). Braços e pernas são tubos escuros com volume, as mãos são bolas escuras e os pés são pequenos. Os bonecos têm volume 3D leve, recebem luz de contorno e projetam sombra.
- **Rostos**: olhos grandes brancos com pupila ou em traço, sobrancelhas grossas, boca pequena e expressiva, gota de suor azul.
- **Formato**: vertical 1024x1536, sem texto, logotipo ou marca d'água.
- O que o dono disse: "Mesmo que esteja um pouco diferente [da referência do Rick]. Mantenha assim."

1. **Essência** — bonecos 2D de traço vivendo dentro de um mundo 3D quase fotorrealista. Rápido, claro, divertido.
2. **Referências** — `../../biblioteca-visual/frames-chave/sheet_zack_*.jpg` (cenário e câmera) e `sheet_rick_*.jpg` (bonecos).
3. **Imagem**
   - Cenário 100% 3D realista: luz do dia suave, sombras macias, texturas reais e profundidade de campo leve.
   - Personagens 100% bonecos 2D próprios, no traço medido nos frames do Rick Clips em resolução cheia: cabeça grande, levemente oval, branca, **com sombreado cinza suave do lado oposto à luz**; contorno grosso preto-amarronzado de nanquim, com espessura irregular; sem nariz e sem orelha; sobrancelhas grossas, olhos em traço ou brancos com pupila, boca preta às vezes com dentes; **cabelo pintado com textura**; **corpo em cápsula comprida** que é a roupa, com textura e sombra leves; braços de traço com **mão em bolinha escura**; **pernas compridas de traço, sem sapato**. Recebem a luz da cena (inclusive luz de contorno colorida). Gota de suor azul, olhos arregalados e boca aberta servem de emoção.
   - Animação de referência: nenhum frame repetido. O corpo balança e as expressões trocam em 1 a 3 frames.
   - O boneco fica de pé no chão do cenário e **projeta sombra**. Escala humana coerente com o cenário.
   - Close de objetos e processos (bala, ferida, alça) é 3D realista, sem boneco.
   - Proibido: humanos realistas, personagens copiados do Rick Clips, marcas d'água ou nomes de canais.
4. **Cor e textura** — uma cor dominante por vídeo, escolhida pelo tema (deserto claro, azul-noite, neon). Os bonecos mantêm branco e preto puros para saltar do fundo. Sem grão, sem vinheta forte.
5. **Legenda** — 2 a 4 palavras por vez, branca, sem serifa extra-negrito arredondada, contorno preto de cerca de 3 px e sombra leve. Centralizada horizontalmente, com o centro a 78% da altura (y ≈ 1500 em 1920). Troca seca no ritmo da fala, sem animação.
6. **Montagem e ritmo**
   - A câmera nunca fica parada: no máximo 10% dos frames estáticos e velocidade típica de 150 a 300 px/s.
   - Troca de plano a cada 0,7 a 0,9 s (mediana) por **chicote com motion blur**: acelera em curva suave até 1.800–2.800 px/s, troca o cenário no pico e desacelera em cerca de 0,5 s. Lateral na maioria (~65%), avanço e recuo no resto.
   - Corte seco quase não aparece. Plano único contínuo só em vídeo de "processo".
   - Balão de pensamento de borda rasgada para lembrança ou imaginação.
7. **Som** — narração em primeiro plano, loudness final de -10 a -12 LUFS. Efeitos curtos nos chicotes (whoosh) e nas ações. Trilha baixa ou nenhuma.
8. **Prompts de geração**
   - Cenário: "photorealistic 3D render, Unreal Engine style, soft daylight, gentle shadows, shallow depth of field, vertical 9:16, [lugar], empty of people".
   - Boneco: "flat 2D cartoon stick figure, big round white head with thick black outline, simple expressive face, [roupa] as flat color block, thin black line arms and legs, transparent background, full body".
   - Composição: boneco recortado em camada sobre o render, com sombra de contato e leve inclinação de perspectiva.
9. **Checklist**
   - A câmera se move em mais de 90% dos frames?
   - Toda troca de lugar é por chicote borrado, e não por corte seco?
   - O plano mediano fica entre 0,6 e 1,2 s?
   - Todo personagem é boneco 2D próprio com sombra no chão?
   - O cenário é 3D realista, sem traço de desenho?
   - A legenda tem 2 a 4 palavras, branca com contorno, a cerca de 78% da altura?
   - Há uma cor dominante por vídeo?
   - Há algum nome ou marca de outro canal? (deve ser não)
10. **Diferença** — o Zack usa humanos 3D realistas e o Rick usa mundo 3D de brinquedo. Aqui o mundo é realista e as pessoas são de traço.

## Regra de movimento (padrão obrigatório, 2026-12-12)
- Cada ação do boneco (levantar o rifle, virar a cabeça, andar) segue a **curva medida no original, frame a frame**. Exemplo: ângulo do rifle por frame, medido por retas no vídeo do Zack.
- Suavização só para tirar o ruído da medição (~1 frame). Nada de easing, antecipação ou estalo inventados.
- Se no original o movimento é lento e contínuo, no nosso também é. Se vários personagens chegam juntos à pose final, chegam juntos aqui.
- A câmera só corta ou dá chicote no mesmo frame do original.
