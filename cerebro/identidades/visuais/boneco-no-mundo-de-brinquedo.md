# Identidade visual — "Boneco no Mundo de Brinquedo" (nome provisório)

Status: rascunho. É uma identidade **nova**: não substitui "Boneco no Mundo Real".
Nasceu de: Rick Clips, 2 vídeos medidos frame a frame em 2026-12-12 (todos os frames na taxa nativa de 30 fps: 1.836 + 1.805 frames). Dados em `_trab/rick_*` (cortes, trocas, câmera, rostos, legenda, cor, som). Relatórios em `cerebro/desmontagens/relatorio_rick_*/RELATORIO.html`.
Outros nomes possíveis: "Traço no Jogo", "Cidade de Brinquedo".

1. **Essência** — bonecos 2D chapados, animados à mão, morando dentro de um mundo 3D de videogame colorido e cheio de placas que contam a história. **Colorido, cômico, legível.**

2. **Referências** — `_trab/frames/rick_flush_space/` e `_trab/frames/rick_spike_effect/`. Frames-chave: spike 300 (motorista de perto), 1000 (placa "DAYS SINCE LAST CRASH"), 1700 (rosto suado no carro); flush 400 (trio na estação), 600 (boneco flutuando), 1600 (trio na cúpula de vidro).

3. **Imagem**
   - **Mundo**: 3D estilizado de videogame (Unreal/Unity com materiais limpos), e não fotorrealista. Proporções de brinquedo, superfícies lisas com pouca sujeira, cores saturadas (prédio verde-água, tijolo vermelho, táxi amarelo), sol forte com sombras longas e suaves, bloom nas luzes. À noite, azul-marinho com néon.
   - **Placas e telas no cenário contam a história** (em todo vídeo, várias por minuto): "DAYS SINCE LAST CRASH" com contador, "NO FLUSHING TONIGHT", "OFF COURSE", "NO GO", caixa "STEEL SPIKES QTY 5,000", celular "No GPS Signal". Nas nossas produções, o texto é em português.
   - **Bonecos**: cabeça redonda branca (círculo um pouco achatado) com contorno preto grosso (~6 px em 1080) e quase sem sombreado. Olhos são pontos ou ovais pretos, ou traços de pálpebra. Sobrancelhas são traços grossos. Não têm nariz nem orelha. A boca é um traço, ou aberta com dentes em grade. O cabelo é uma forma de cor chapada com contorno e textura leve de fios. O corpo é um feijão chapado de uma cor só, com contorno preto e um detalhe que diz o papel (crachá "NEW GUY", estrela, colete refletivo, quepe). Braços e pernas são tubos pretos grossos (~14 px), as mãos são bolinhas e não há pés (a perna termina arredondada). O boneco segura objetos 3D reais.
   - **O boneco projeta sombra real no chão 3D** e recebe a cor da luz da cena (fica azulado à noite).
   - **Animação 2D frame a frame**: o rosto troca de expressão a cada 2 ou 3 frames (boca falando, sobrancelha, piscada) e o corpo e os braços se mexem o tempo todo (medido em spike f299–322 e flush f399–422). Boneco parado com só a câmera mexendo não existe.
   - **Planos mais usados**: médio do boneco de frente (cabeça no terço de cima), trio lado a lado, visão aérea da cidade, ponto de vista do motorista, objeto 3D em close (volante, privada, celular), boneco visto por janela ou vidro.

4. **Cor e textura** (k-means em 90 frames por vídeo)
   - Dia (spike): saturação média 82/255, brilho 133. Base cinza-lilás `#3f3642`, `#6a5862`, `#8a8089`, céu `#a3a9c2`, branco `#eae4de`, destaques verde-água `#30ba8b` e amarelo `#e2c43d`.
   - Noite/espaço (flush): saturação 130, brilho 86. Base `#050419` e `#222335`, `#3e4460`, branco `#ecf0f3`, destaques âmbar `#e1a940` e vermelho `#9b3d2e`.
   - Sem grão e sem vinheta. Um dia ou noite claro por cena; a passagem de tempo é por dissolve.

5. **Tipografia (legenda medida frame a frame)**
   - **1 ou 2 palavras por vez**. Palavra curta vai junto com a seguinte ("car had", "a spike", "on the").
   - Branca, sans-serif pesada e arredondada, em minúsculas (maiúscula só no começo de frase), mantendo vírgula e ponto. Contorno preto de ~6 px e sombra leve. Altura das maiúsculas de 53 px em 1080x1920 (corpo ~74 px; Nunito Black serve).
   - Centro em **x = 540, y = 1356 (70,6% da altura)**, igual nos 2 vídeos. Fica fixa, sem animação, e troca seco.
   - **Entra de 1 a 5 frames antes da palavra ser falada** (mediana de ~4). Medido em spike f0–119: "every" aparece em f6 e é falado em f10; "people" aparece em f81 e é falado em f86.
   - Há legenda em 100% dos frames.

6. **Montagem e ritmo (medido)**
   | | Flush | Spike |
   |---|---|---|
   | Trocas de plano | 33 | 37 |
   | Duração mediana do plano | 1,25 s | 1,40 s |
   | p10 – p90 | 0,38 – 3,81 s | 0,56 – 3,05 s |
   | Cortes secos | 18 | 20 |
   | Dissolves e transições de movimento | 15 | 17 |
   | Velocidade da câmera (mediana / p90) | 167 / 702 px/s | 203 / 1.025 px/s |
   | Frames com câmera parada | 4% | 4% |
   - **Corte seco** na troca de assunto dentro da mesma frase.
   - **Dissolve de 8 a 10 frames** para passar o tempo ou mudar de lugar: dia vira noite em spike f544–554; nave vira banheiro em flush f999–1007.
   - **Plano dentro de tela**: a imagem encolhe e vira o monitor de outro cenário (flush f117–133, o foguete vira a tela do controle da missão).
   - **Câmera 3D contínua**: avanço até o boneco (spike f16–28), grua descendo sobre a cidade (spike f198–214) e órbita lenta. Não há chicote borrado.

7. **Som** (flush, medido com separação de faixas)
   - Voz a -18 LUFS na faixa e dominante, ~23 dB acima do resto. Trilha baixa e constante o vídeo inteiro (faixa "resto" a -41 dB, sem variar com a fala).
   - Efeito curto a cada ~1,7 s (35 ataques em 61 s), nas ações e nas trocas.
   - Final do vídeo a **-14,1 LUFS** integrado, com LRA de 1,5–1,9 LU (som bem comprimido).

8. **Prompts de geração (ChatGPT)** — usar sempre a folha de personagens nova desta identidade.
   - Mundo: `stylized 3D video-game environment like a colorful Unreal Engine cartoon city (clean smooth materials, slightly toy-like proportions, saturated colors, strong sun with long soft shadows, light bloom), vertical 1024x1536, [lugar], with readable signs and screens that tell the story (text added later: leave blank sign panels)`.
   - Boneco: `flat 2D hand-drawn cartoon character with NO 3D volume: round white head with thick black outline and almost no shading, black dot or oval eyes, thick eyebrow strokes, no nose, no ears, simple mouth; flat solid-color bean body with thick black outline and one role detail (badge, cap, vest); thick black tube arms and legs, small black ball hands, no feet; standing inside the 3D scene, casting a real soft shadow on the 3D ground and tinted by the scene light`.
   - Proibido: rosto realista, volume 3D nos bonecos, cópia dos personagens do Rick (o novato de crachá "NEW GUY", o chefe de colete, os nomes e as naves dele), logotipo ou marca d'água.

9. **Checklist**
   - O cenário parece videogame colorido, e não foto?
   - O boneco é chapado (2D, contorno grosso, sem volume) e projeta sombra no chão 3D?
   - O rosto ou o corpo do boneco muda em pelo menos 1 de cada 3 frames?
   - Há placas ou telas no cenário contando a história, em português?
   - A legenda tem 1 ou 2 palavras, centro em y = 1356, branca com contorno, e entra de 1 a 5 frames antes da fala?
   - A mediana dos planos fica entre 1,2 e 1,4 s?
   - As transições são só corte seco, dissolve de 8 a 10 frames, plano dentro de tela ou movimento 3D contínuo, sem chicote borrado?
   - A câmera fica parada em no máximo 5% dos frames?
   - A voz está ~23 dB acima da trilha, com efeito a cada ~1,7 s e o final a -14 LUFS?
   - Não aparece nenhum personagem, nome ou marca do Rick?

10. **O que a diferencia** — "Boneco no Mundo Real" usa mundo quase fotorrealista, câmera do Zack com chicotes borrados e legenda de 2 a 4 palavras a 78% da altura. Esta usa mundo de videogame colorido, bonecos chapados animados frame a frame, corte seco e dissolve sem chicote, legenda de 1 ou 2 palavras a 70,6% da altura e placas no cenário que contam a história.
