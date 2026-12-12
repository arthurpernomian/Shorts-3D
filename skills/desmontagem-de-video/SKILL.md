---
name: desmontagem-de-video
description: Use quando o usuário mandar um vídeo de referência (arquivo, link do Drive ou do YouTube) para analisar, "desmontar", "decupar" ou recriar. Analisa o vídeo frame a frame — TODOS os frames na taxa nativa (60 fps = 60 frames por segundo), em resolução cheia — cortes, transições, movimento e aproximação de câmera, luz, sombra, cor, grão, foco, efeitos, camadas, tipografia, animação, som — e produz uma ficha de recriação por cena para refazer o vídeo igual, com o mesmo estilo de imagem.
---

# Desmontagem de vídeo

**REGRA DE VOCABULÁRIO (permanente, vale para respostas no chat, arquivos, relatórios e commits):** escreva sempre **"frame a frame"** e **"frame"**. Nunca "quadro a quadro" nem "quadro" no sentido de frame. O dono já pediu isso mais de 10 vezes; errar de novo é falha grave.

**Objetivo: que a recriação saia igual ao original.** Mesmo tipo de imagem, mesma luz, mesmas sombras, mesmos movimentos, mesmos efeitos, mesmo ritmo. Só o conteúdo de terceiros (imagens com direitos, rosto de pessoas reais, texto copiado) é trocado por equivalente próprio **no mesmo estilo**.

Antes de começar, use `cerebro-do-projeto` para ler o contexto do canal.

## Erros que já aconteceram e não podem se repetir

- Olhar 1 frame por segundo em miniatura, ou animações em amostras de 4 a 10 frames por segundo. **Proibido.** Frame a frame quer dizer **todos** os frames na taxa nativa do vídeo: a 60 fps, cada segundo é dividido em 60 partes e as 60 são medidas; a 30 fps, 30. Toda pequena mudança de um frame para o seguinte (posição, escala, opacidade, cor, desfoque, letra que aparece, som) entra na ficha.
- Resumir medidas em médias de vários frames (ex.: janelas de 0,2 s) na hora de decidir. **Proibido.** Médias servem só para olhar a tendência; as decisões (onde entra um efeito, quando uma letra aparece, onde cai um impacto no som) usam a medida de cada frame.
- Escrever "quadro a quadro" ou chamar frame de "quadro". **Proibido.** O dono usa **frame a frame**: sempre "frame".
- Substituir fotos reais, filmagens e 3D por desenhos simples feitos em código. **Proibido.** Se o original usa foto, a recriação usa foto (de arquivo de domínio público, de banco de imagens ou gerada por IA fotorrealista). Se usa 3D, a recriação usa 3D ou IA com o mesmo visual. Código só para o que no original também é grafismo (texto, traço, gráfico) — e mesmo assim sobre as mesmas texturas reais.
- Descrever "papel envelhecido" sem ver que havia trechos de código, arcos de mira, faixas pretas, rasgo com papel por baixo. **Todo elemento visível em cada camada entra na ficha.**
- Ler um gráfico sem perceber que os eixos têm dados reais (ex.: escala de intensidade do telescópio). **Todo texto, número e rótulo na tela é transcrito.**

- Escrever prompt de personagem (ou gerar imagem) depois de ver o personagem só em miniatura de 1 frame por segundo. **Proibido.** Antes de qualquer prompt: ver o personagem em resolução cheia, em pelo menos 24 frames seguidos e em 3 situações de luz diferentes, e preencher a tabela "traço | como é | o que o prompt diz" (cabeça, contorno, rosto, cabelo, corpo, braços, mãos, pernas, pés, luz, sombra, animação). Erro real de 2026-12-11: a folha de personagens saiu vetor chapado porque o boneco de referência (sombreado, cabelo pintado, corpo-cápsula, pernas sem pé) não foi visto de perto.
- Gerar imagem, vídeo ou áudio pago sem permissão explícita do dono para aquela geração. **Proibido.** Entregar primeiro os prompts e o custo e esperar o "pode gerar".

## Regra de honestidade

Eu vejo frames extraídos e meço números; não assisto como uma pessoa. Toda afirmação vem de medida ou de frame visto. Interpretação é marcada como "interpretação:". O que não dá para saber é marcado "não verificável".

## 1. Obter o vídeo

- Drive: localizar com o conector; arquivos compartilhados por link baixam com `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`.
- Se o usuário pedir só um trecho, cortar o trecho (`ffmpeg -t`) mas analisar 2 s além do fim para ver a transição de saída.
- Dados em `cerebro/desmontagens/<slug>/`; vídeo fora do git.

## 2. Medição frame a frame (automática, todos os frames)

Para **cada frame** (todos, não amostra), salvar em `frames.json`:

| Medida | Como |
|---|---|
| Mudança de imagem | distância de histograma HSV entre frames consecutivos |
| Movimento de câmera | fluxo óptico (Farnebäck): velocidade em px/s, direção (dx, dy) e componente radial (aproximação/afastamento) |
| Brilho, saturação, cor média | HSV e RGB médios |

A partir disso, detectar e classificar **todo evento**:
- **Corte seco**: salto grande de histograma em 1 frame.
- **Corte dentro do mesmo cenário** (ex.: apresentador muda de plano médio para fechado): salto pequeno de histograma + salto da componente radial. Usar limiar baixo e conferir olhando os frames vizinhos.
- **Fusão / dissolve**: mudança gradual ao longo de vários frames com dois conteúdos sobrepostos.
- **Fade** de/para preto ou branco: brilho tendendo a 0 ou 255.
- **Transição com efeito**: desfoque, whip (movimento muito rápido), luz vazando, glitch, zoom de transição. Ver os frames um a um no intervalo.
- **Movimento interno**: aproximação lenta (Ken Burns), panorâmica, rolagem, tremor de câmera na mão, parallax (camadas se movendo em velocidades diferentes).

Gráficos alinhados na mesma linha do tempo: ritmo de cortes, velocidade de câmera, brilho, volume.

## 3. Grade de cor e textura por cena (automática, resolução cheia, 5 frames por cena)

- Ponto de preto (percentil 1), tom médio (mediana), ponto de branco (percentil 99) → contraste e se as sombras são "esmagadas" ou "levantadas".
- Cor das sombras (20% mais escuros) e das luzes (20% mais claros) → divisão de tons (ex.: sombras azul-esverdeadas, luzes quentes = teal/orange).
- Saturação média.
- Grão: desvio padrão da alta frequência em áreas lisas.
- Vinheta: brilho dos cantos ÷ centro.
- Profundidade de campo: nitidez (variância do Laplaciano) no centro ÷ bordas.
- Paleta dominante (k-means) e cor de destaque com valor hexadecimal exato.

## 4. Análise visual frame a frame (eu olhando)

Extrair em **1920x1080**:
- 1 frame no início, meio e fim de cada cena;
- **todos os frames** de cada transição (de 5 frames antes a 5 depois);
- **todos os frames, na taxa nativa,** nos trechos com animação ou movimento de câmera (texto aparecendo, traço sendo desenhado, zoom acelerando): a 60 fps são 60 frames por segundo, sem pular nenhum. A medida de cada frame vira uma curva (posição, escala, opacidade, velocidade por frame), e é essa curva que a recriação copia — no visual e no som (cada efeito sonoro é sincronizado ao frame exato do evento).

Para cada cena, preencher a **ficha de cena** (abaixo). Olhar camada por camada: fundo, textura, imagem principal, sobreposições, texto, efeitos de luz, grão. Ampliar recortes (crop 2x) quando houver detalhe pequeno.

### Ficha de cena (obrigatória, uma por cena)

```
Cena N — início–fim (duração) — entrada: <corte seco | fusão Xs | fade | desfoque | ...> — saída: <...>
TIPO DE IMAGEM: foto real | filmagem real | filmagem de banco | 3D | ilustração | scan de documento | grafismo | IA | apresentador
FONTE PROVÁVEL: arquivo histórico / banco de imagens / render 3D / gravação própria (interpretação)
CONTEÚDO: o que aparece, objeto por objeto
ENQUADRAMENTO: escala (plano geral → close → macro), ângulo (normal, contra-plongée, plongée), composição (terços, centro, simetria), altura da câmera
LENTE/FOCO: grande-angular/normal/tele (interpretação pela perspectiva), profundidade de campo (rasa/profunda), bokeh (forma, cor)
LUZ: tipo (dura/suave), direção da principal, preenchimento, contraluz/recorte, temperatura (quente/fria), luz prática em cena, razão de contraste
SOMBRA: onde caem, densidade, se o preto é puro ou levantado
COR: valores medidos (preto/meio/branco, sombras #, luzes #, saturação), estilo de grade (ex.: teal/orange, dessaturado, sépia, negativo)
TEXTURA/EFEITOS: grão, vinheta, sujeira, arranhões, rasgos, dobras, vazamento de luz, aberração cromática, desfoque, brilho
CAMADAS: lista de cada elemento sobreposto (texto, código, arcos, faixas, setas, molduras) com posição e opacidade
MOVIMENTO DE CÂMERA: tipo (parada, aproximação, afastamento, panorâmica, rolagem, tilt, câmera na mão, parallax) + velocidade medida em px/s + curva (linear, suavizada)
MOVIMENTO INTERNO: o que se mexe dentro da imagem (ponteiro, estrelas, mãos, partículas)
TEXTO NA TELA: transcrição exata, fonte (família/estilo), tamanho relativo, cor #, posição, animação (letra a letra a X letras/s, fade, desenho), tempo na tela
GRAFISMOS: traços desenhados (cor, espessura, tempo de desenho), gráficos (o que cada eixo representa — dados reais?)
ÁUDIO DA CENA: fala, música, efeitos sonoros, silêncio
COMO RECRIAR: fonte das imagens equivalentes, prompt de geração (se IA) com todos os atributos acima, e passos de montagem/animação com valores
```

## 5. Áudio

- Transcrição com tempo de cada palavra (ElevenLabs Scribe ou Whisper).
- Palavras por minuto em janelas de 10 s.
- Volume (LUFS integrado, variação) e nível nas pausas da fala (revela trilha por baixo).
- Efeitos sonoros em cortes e animações (olhar o pico de áudio em cada evento visual).

## 6. Relatório final (`relatorio.md`)

1. **Decupagem**: tabela de todas as cenas e eventos com tempo exato.
2. **Fichas de cena**: uma por cena, completas.
3. **Parte A — Identidade visual** (só forma): regras medidas e reproduzíveis.
4. **Parte B — Identidade de conteúdo** (só substância): usar a skill `roteirista`.
5. **Parte C — Plano de recriação**: para cada cena, de onde vem a imagem equivalente (arquivo público, banco, geração por IA com prompt completo, gravação), o que é animado em código e com quais valores, e o que precisa de decisão do usuário (ex.: apresentador).

## 7. Recriação

- Seguir as fichas, cena por cena, mantendo tempos, movimentos, grade de cor, textura e transições medidos.
- Imagens: domínio público ou arquivo histórico quando existir (citar a fonte); senão banco ou IA fotorrealista com prompt derivado da ficha (luz, lente, ângulo, cor, textura).
- Depois de montar, **medir a recriação com as mesmas ferramentas** e comparar número a número com o original (ritmo, grade, grão, vinheta, velocidades). Corrigir o que divergir antes de entregar.
- Entregar sempre um vídeo lado a lado sincronizado cena a cena e uma tabela de diferenças restantes.

Ao terminar, registrar identidades e decisões no cérebro do projeto.
