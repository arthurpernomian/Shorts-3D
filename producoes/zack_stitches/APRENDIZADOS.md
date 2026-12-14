# Aprendizados: "How Stitches Work" (Zack D Films)

Estilo: render 3D quase fotográfico, um plano só (930 frames a 29,97 fps), câmera que se aproxima do corte até o macro e recua no fim, fundo azul infinito, pele real com pelos, cores didáticas nas fases da cicatrização.

## Câmera
1. **A câmera encadeada (semelhança frame a frame) acumula desvio de posição no macro.** A escala ficou certa (régua: passo dos pontos / esc ≈ 39 px constante do frame 100 ao 740); o que derivou foi o centro (~20 px do frame 0 para a direita, ~10 para baixo).
2. **Use objetos de tamanho fixo no mundo como régua.** Os 12 pontos da sutura têm passo fixo (9 mm). `ferramentas/zack/regua.py` acha o fio branco em cada frame. No macro, o limiar sobe de 175 para 225, porque o brilho da pele passa de 175. Também filtra blobs pequenos e longe da linha do corte e grava a lista de pontos.
3. **Resolva a câmera projetando o modelo 3D, sem renderizar.** O `RESOLVE=1` do `cena.py` faz isso para cada frame:
   - projeta os 12 pontos 3D;
   - alinha a lista com a do original (deslocamento inteiro de índice, porque os pontos entram e saem do frame);
   - corrige o zoom pela razão de passos e o centro pela média dos resíduos.

   A correção é suavizada (mediana de 9 frames mais gaussiana) e gravada em `stitches_camera_ajuste.json`. Roda em ~1 min para 340 frames.
4. **Mediana de pontos visíveis não serve como centro.** Ela pula quando um ponto entra ou sai do frame. O alinhamento por índice resolve isso.
5. **Quando os pontos somem (780–929), a régua é a cicatriz.** Os extremos foram lidos à mão numa folha com grade de 48 px, em 6 frames. Como são leituras à mão, foram ajustados por uma curva de 2º grau, para a câmera não tremer.

## Modelo e proporção
6. **Conte os elementos no original com o detector, não a olho.** O levantamento visual dizia 13 pontos; a régua mostrou 12 em todos os frames de 280 a 400. Com 13 pontos, o passo saiu 0,86× o do original.
7. **Confira a proporção da perna num plano aberto, além do frame 0.** O esticamento da canela de 1,3× deixava, no frame 900, a distância joelho→tornozelo 1,2× maior que no original; o correto é 1,12. Depois de mudar a malha, refaça a calibração da silhueta (`CAL=1 SILHUETA=0 ROUPA=0 PELOS=0`, depois `silhueta.py`) e a resolução da câmera.
8. **A roupa pode sair da própria malha.** Bermuda e meia: escolha as faces pela altura de repouso e empurre-as pela normal (a bermuda alarga na barra), mais solidify e subsurf. Para o tênis, alisar a malha inflada encolhe o tênis e deixa o pé aparecer. Funcionou o casco convexo do pé inflado 12 mm, com remesh suave e a sola marcada por atributo de altura.

## Ferida e fio
9. **Relevo que entra depois da máscara de borda vaza.** Com EXTEND, o relevo dos vasos, somado depois do `_BORDA`, aparecia como um sulco reto até o fim da perna. A máscara de borda tem de ser a última operação sobre H.
10. **Fio abaixo da pele brilha pelo SSS.** As pontas dos pontos ficam sobre a pele (h ≥ 0).
11. **Brilho e luz de recorte azul geram franjas brancas nos gomos.** O original é fosco: rugosidade 0,6 no corte e recorte quase branco com força 15.
12. **Medidas do fio no original:** espessura ~1,2 mm; o ponto cruza o corte subindo para a direita (±3,2 mm em v); meia largura de 3,6 mm depois de apertado.

## Cor e luz
13. **Calibre a pele amostrando o original em vários pontos.** O lado claro do original fica em ~(238,173,156) e o lado em sombra em ~(89,65,54), uma queda forte. Para chegar perto:
    - luz principal à frente e à esquerda;
    - preenchimento fraco (8);
    - mundo em 0,08;
    - albedo mais saturado.
14. **A composição casa a cor com o frame do original** (média e desvio em Lab, força 0,6). Isso corrige as diferenças de exposição de cada fase sem mexer na cena.

## Tempos (4 núcleos, CPU)
- Montagem da cena ~40 s (pelos 90k, subdivisão adaptativa).
- 540×960 com 16 amostras: ~15 s por frame, ~4 h para 930 frames. Teste a 270 px com 12 amostras: ~3–5 s por frame.

## 15. Inflamação: medir início e cor no original, frame a frame
- No primeiro corte de 15 s, a inflamação começava tarde e com uma cor escura demais. O valor sRGB da imagem de cor (0.55,0.15,0.24) ficava quase invisível por baixo dos pelos.
- O original mostra gomos já fortes no frame 340. Eles são rosados (~200,80,95), têm borda nítida, alargam entre os pontos e têm um halo amarelado.
- Correção: incha = suave(300,345); máscara exp(-(du/larg)^6), com larg mais larga entre os pontos; cor (0.72,0.20,0.28); halo (0.86,0.62,0.32).
- Lição: antes do render longo, conferir lado a lado um frame de cada fase (não só os frames de câmera).

## 16. Avaliação do dono do corte de 15 s: "não ficou um movimento fluido"
Comparação frame a frame dos frames 0–23, original × recriação:
- **Original:** o fio é um único fio contínuo. A ponta percorre a ferida: cruza por cima, entra na pele e sai embaixo.
  - Cada ponto é desenhado progressivamente, em cerca de 4–5 frames.
  - A sobra do fio pende em curva e balança.
  - No frame 23 já há 4 cruzamentos.
- **Recriação:** cada ponto aparece inteiro de uma vez a cada 7,3 frames (`n_pontos` inteiro), e a alça surge já no tamanho final.
  - A sobra do fio é uma reta parada.
  - No frame 23 há só 2 cruzamentos.
- **Causa:** do levantamento, medi a posição dos pontos e a câmera, mas não o item 9 (tempo de cada gesto) para o fio. Conferi frames isolados, nunca a sequência em movimento.
- **Regra:**
  - Todo objeto animado precisa da trajetória medida frame a frame (aqui, a ponta do fio).
  - A prova lado a lado inclui uma tira de frames consecutivos, não só frames soltos.

Outras diferenças, com a causa de cada uma:
- **Alças brancas e grossas:** a espessura do fio não foi medida em px em relação ao passo entre os pontos. O material é branco, com SSS. No original o fio é mais fino, cinza-azulado, e as alças de trás ficam na sombra.
- **Pelos sobre os gomos:** o sistema de pelos cobre a pele inteira, sem máscara da ferida. No original não há pelo no tecido inchado.
- **Gomos claros e uniformes:** a cor é chapada, com 2,5% de ruído. No original há relevo irregular, base vermelha mais escura e brilho úmido.
- **Ferida no início:** no original é estreita, escura e úmida, com reflexos. A recriação é larga, vermelha e fosca.
