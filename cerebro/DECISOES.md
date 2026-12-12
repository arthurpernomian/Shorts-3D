# Decisões

## 2026-12-12 — O que "recriar o vídeo de referência" quer dizer (correção do dono)
- O dono corrigiu: eu tinha entendido errado. **Recriar = copiar do vídeo de referência a direção**: ângulo de câmera, movimento de câmera, movimento dos personagens, expressões faciais e o tempo de cada plano, de corte e de dissolve, frame a frame. **As imagens continuam as nossas** (padrão de imagem aprovado do ChatGPT, "o estilo de imagens é o mesmo"). Não é para trocar o estilo das imagens pelo do original.
- Teste aprovado para avaliação: 15 s do Rick "The Spike Effect" (f0–449) recriados com as imagens do cachorro-quente, lado a lado (`ferramentas/rick15.py`, `entrega/cachorro_quente/videos/rick15_lado_a_lado.mp4`, fora do git). O dono ainda não deu o veredito.
- Método (padrão a partir daqui):
  1. Mapear os planos do original frame a frame: cortes e dissolves (`ferramentas/cortes.py` e as trocas por janela de histograma), conferidos em tiras de todos os frames em volta de cada troca.
  2. Câmera: transformação do fundo medida por frame (`camadas_movimento.py`). Em movimento 3D grande, onde a medida falha (P1/P3 do spike), medir o zoom pelo tamanho de um objeto em cada frame (carro vermelho).
  3. Personagem: a cabeça é rastreada (CSRT) a partir de uma caixa vista à mão; o movimento relativo ao fundo vai para o nosso boneco na escala da nossa cabeça.
  4. Expressão: o rosto do original é recortado em todos os frames e cada troca é anotada no frame exato (ex.: chefe f223 falando, f229 gritando, f239 olhos apertados com dente trincado, f245 piscando com suor). No nosso boneco, o rosto original é apagado (LaMa) e redesenhado por código em cada frame com a mesma expressão (`rick15.py`, funções `rosto`/`EXP`/`LINHA`).
  5. Corpo: recortado com SAM sobre o fundo limpo com LaMa (`ferramentas/rick15_prep.py`).
- Limites atuais: braços e pernas não mudam de pose (só o corpo inteiro se mexe); o segundo personagem do quadro não troca expressão; em P1/P3 o movimento é aproximado (zoom medido, deslocamento visto).
- Afeta: toda recriação de referência (Zack, Rick ou outra).

## 2026-12-12 — Troca de sessão sem perder nada
- Os dados de medição saíram do `_trab/` (que some) e foram para o git: `cerebro/desmontagens/dados/frame_a_frame/` (câmera, esqueleto, trocas, planos de 4 vídeos), `cerebro/desmontagens/dados/rick15/` e `entrega/cachorro_quente/narracao/` (voz Jarnathan + tempos por palavra).
- O passo a passo para retomar está em `cerebro/PROXIMA_SESSAO.md`.

## 2026-12-12 — Identidades NOVAS no estilo do Rick Clips (cachorro-quente em diante)
- Decisão: o dono rejeitou o teste de 5 s do cachorro-quente no visual do Zack e pediu para recriar a **identidade de conteúdo e a identidade visual do Rick Clips**, medidas frame a frame nos vídeos do Rick (`_videos/rick_*.mp4`). Os personagens são nossos, sem copiar os do Rick.
- São **identidades novas**. "Choque e Porquê" e "Boneco no Mundo Real" continuam registradas e sem alteração; o dono proibiu sobrescrevê-las.
- Vocabulário obrigatório: sempre **"frame a frame"**, nunca "quadro a quadro" (regra no `CLAUDE.md` e em todas as skills).
- Afeta: o cachorro-quente e as produções que o dono indicar.

## 2026-12-12 — PADRÃO: recriação exata, ação medida frame a frame (sem easing inventado)
- Decisão: toda recriação segue o original frame a frame: mesmos planos, mesma câmera, mesmo tempo e o mesmo movimento de cada personagem. A curva de cada ação (por exemplo, o ângulo do rifle) é **medida no original em cada frame** e o boneco segue essa curva. Ela é suavizada só para tirar o ruído da medição (gaussiana de ~1 frame). É proibido inventar easing, estalo, antecipação ou "back-out".
- Exemplo medido (pelotão, f0–f23): os rifles sobem devagar e de forma contínua durante ~0,7 s. Os soldados de trás já começam mais altos, e todos chegam na mira juntos (f21–f22). O da frente vai de 45° a 0° em 11 frames, acelerando só no fim. A câmera só sai da fila depois da mira.
- Método: `ferramentas/extrair_tudo.py` e `camadas_movimento.py` (câmera, esqueleto, rosto, luz), relatório em `relatorio_frames.py`/`html_relatorio.py`, medição de objetos (rifles por retas de Hough, balas por cor) e montagem em camadas em `ferramentas/exato_5s.py` (SAM + LaMa + braços desenhados + borrão de 180°). As imagens vêm do ChatGPT, pedidas por plano exato do original (`entrega/pelotao/PROMPTS_5S_EXATO.md`).
- Por quê: o dono rejeitou a subida rápida dos braços: "se ele levantou o braço devagar, eu quero devagar; isso vira o nosso padrão".
- Afeta: Boneco no Mundo Real, Choque e Porquê, skill de desmontagem.

## 2026-12-11 — Voz Jarnathan expressivo, câmera na velocidade do Zack, ações por código, testes de 20 s
- Voz do narrador: Jarnathan (c6SfcYrb2t09NHXiT80T), modelo eleven_v4, stability 0.35, style 0.55, speaker boost, velocidade normal.
- Câmera: mesma velocidade do Zack (v3: mediana de 169 px/s contra 183, p90 de 868 contra 925).
- Ações dos bonecos: feitas por código, copiando o movimento de cada plano do Zack. Nada de OpenArt nem de imagem-para-vídeo. O método (peças, braços redesenhados, LaMa) está em `ferramentas/acoes.py`.
- Testes: mandar só 20 s de vídeo.

## 2026-12-11 — Pelotão v2: câmera rápida, bonecos animados, som profissional
- Decisão: a v2 usa as 21 imagens novas do ChatGPT (`entrega/pelotao/chatgpt/v2`). A câmera ficou cerca de 2x mais rápida (mediana de 295 px/s contra 183 do Zack). Os bonecos são animados por código: cada um é recortado com SAM (`ferramentas/recortar_bonecos.py`, `rig_v2.json`) e ganha balanço do corpo, respiração, cabeça, coice e mão apontando. Em C18 os olhos fecham (troca para C18b).
- Som: o áudio do Zack foi desmontado frame a frame em faixas (`cerebro/desmontagens/AUDIO.md`). Os efeitos reais do Mixkit entram sincronizados com as ações e nos níveis medidos. A trilha fica baixa e o final a -9,3 LUFS. As bibliotecas estão em `cerebro/BIBLIOTECA_SOM.md`.
- Por quê: o dono pediu câmera mais rápida, sons e trilhas como nas produções profissionais, bonecos 2D animados e a análise de áudio frame a frame (Bíblia de Produção Audiovisual).
- Limite: a animação por código mexe corpo e cabeça, mas não troca expressão nem mexe a boca. Para isso é preciso imagem-para-vídeo (pago, só com permissão) ou variações de expressão geradas no ChatGPT.

## 2026-12-11 — Padrão de imagem do ChatGPT aprovado como oficial
- Decisão: as 15 imagens do pelotão (folha de personagens + 14 cenas) viram o padrão obrigatório de qualidade e estilo. As produções seguintes seguem à risca e só podem melhorar.
- Detalhe: substitui as correções que pedi na folha v1 (cabeça maior, tronco limpo etc.). O dono preferiu manter como está.
- Afeta: Boneco no Mundo Real (seção "Padrão de imagem aprovado").

Próximo passo: o dono gera no ChatGPT a folha de personagens (prompt 0) e as cenas C01–C18 de `entrega/pelotao/PROMPTS_CHATGPT.md`, sobe no Drive e eu monto o vídeo (câmera, chicotes, legenda, som). Decidir depois se as imagens passam por imagem-para-vídeo.

## 2026-12-11 — Nada é gerado sem permissão
- Decisão: imagens, vídeos e áudio pagos só com "pode gerar" explícito do dono. As imagens o dono gera no ChatGPT; eu entrego os prompts.
- Por quê: gerei uma folha de personagens sem pedir, e ela saiu errada.
- Afeta: todas as skills.

## 2026-12-11 — Primeira folha de personagens rejeitada
- Contexto: eu escrevi o prompt olhando só miniaturas a 1 fps, contra a regra da skill de desmontagem.
- Decisão: a folha v1 (vetor chapado, sapatos, sem luz) foi rejeitada e guardada em `biblioteca-visual/rejeitado_folha_personagens_v1.png`. A v2 segue a tabela de traços medida em resolução cheia.
- Afeta: Boneco no Mundo Real; regra nova em `skills/desmontagem-de-video`.

## 2026-12-11 — Nomes, voz e primeiro vídeo
- Identidades: conteúdo "Choque e Porquê", visual "Boneco no Mundo Real".
- Voz: Matheus — Friendly and Energetic (ElevenLabs `36rVQA1AOIPwpA3Hg1tC`, eleven_v4, pt), 191 palavras/min, escolhida contra Victor Pinho (171) e Weverton (176).
- Primeiro vídeo: pelotão de fuzilamento (bala de festim), roteiro próprio em português, 25,95 s.

## 2026-12-11 — Combinação de identidades do canal
- Contexto: o dono quer recriar os vídeos do Zack D Films usando bonecos 2D no estilo do Rick Clips.
- Decisão: conteúdo, cenário 3D realista, câmera, ritmo e legenda vêm do Zack; só os personagens vêm do estilo Rick Clips, em bonecos próprios.
- Por quê: pedido do dono.
- Alternativas descartadas: usar o 3D de brinquedo do Rick (o dono quer a identidade visual do Zack).
- Afeta: Boneco no Mundo Real, Choque e Porquê.

## 2026-12-11 — Sem copiar marcas e personagens
- Decisão: não reproduzir marca d'água, nome de canal nem personagens específicos de Zack D Films ou Rick Clips. Os roteiros são reescritos com texto próprio.
- Por quê: os vídeos são de terceiros; o estilo pode ser seguido, a obra não.
