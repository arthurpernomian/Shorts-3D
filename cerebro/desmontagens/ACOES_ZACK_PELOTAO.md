# Ações dos personagens no Zack "blank round", plano a plano

Fonte: os 804 frames do original, vistos em sequência (8 frames por plano em `_trab/acoes_*.jpg`). Os tempos estão em segundos.

| Zack | Tempo | O que o personagem faz (observado) | Nossa cena | Imagem |
|---|---|---|---|---|
| Z01 | 0,00–0,23 | Fila de soldados parada, rifle em diagonal na frente do peito; a câmera desliza | C01 | C01.png |
| Z02 | 0,23–0,63 | Os soldados **levantam os rifles** da diagonal até a posição de mira, um depois do outro | C02 | C02.png |
| Z03 | 0,63–2,07 | Close no cano do rifle com clarão; depois o prisioneiro amarrado ao poste, com as balas chegando em câmera lenta ao redor dele | C03 | C03.png |
| Z04 | 2,07–5,61 | Balas voando em câmera lenta no céu; perto de 4,5 s **uma bala some** ("isn't real") | C04 | C04.png |
| Z05 | 5,61–6,34 | Ponto de vista: mão aberta com a bala de festim na palma; **os dedos se fecham** e a mão sai | C05 | C05.png |
| Z06 | 6,34–6,74 | A mão vai até o rifle de um soldado da fila | C06 | C06.png (o oficial entrega) |
| Z07 | 6,74–7,24 | A mão **coloca a bala na câmara** do rifle | C07 | C07.png |
| Z08 | 7,24–7,67 | A mão **puxa e fecha o ferrolho** | C08 | C08.png |
| Z09–Z10 | 7,67–8,68 | O soldado **recebe o rifle com as duas mãos** e vira para a fila | C09 | C09.png (as balas) |
| Z11 | 8,68–10,74 | A fila inteira **leva o rifle ao ombro, mira e dispara** (clarão e coice perto de 9,8 s) | C10 | C10.png |
| Z12 | 10,74–12,91 | O prisioneiro é atingido (sangue; não copiamos isso) | C10b/C11 | C10b.png, C11.png |
| Z13 | 12,91–13,75 | Os soldados mirando; um deles **abaixa o rifle e olha** | C12/C13 | C12.png, C13.png |
| Z14 | 13,75–14,28 | O soldado **se vira** segurando o rifle | C13 | C13.png |
| Z15 | 14,28–15,38 | O soldado **olha para o próprio rifle**, inclina a cabeça e fica em dúvida | C14 | C14.png |
| Z16 | 15,38–15,88 | Chicote para o deserto vazio | C15 | C15.png |
| Z17–Z18 | 15,88–19,52 | Ponto de vista com dedo apontando: o soldado **anda do caminhão até a câmera**, para e encara segurando o rifle | C16 | C16.png |
| Z19a | 19,52–20,90 | O soldado **chega em casa, abre a porta e entra** | C17 | C17.png |
| Z19b | 20,90–22,20 | Ele **pendura o boné no gancho** | C17 | C17.png |
| Z19c | 22,20–26,80 | Na cama: **puxa a cordinha da luz**, deita, olha para o lado, **fecha os olhos** e dorme | C18 | C18.png → C18b.png |

## Por que o código não basta
Essas ações mudam a pose: levantar o rifle, fechar a mão, virar o corpo, andar, abrir a porta, deitar. Com a imagem parada, o código só entorta o desenho que já existe (balanço, respiração, cabeça). Para fazer a ação de verdade, cada cena precisa virar vídeo com imagem-para-vídeo.

## Como copiar o movimento do Zack
Usar um modelo que aceite **imagem + vídeo de referência de movimento**, como Kling 4.0 / 4.0 Flash (element2video, até 5 clipes de referência) ou Seedance 2.x:
- Imagem: a nossa cena (estilo travado).
- Vídeo de referência: o trecho do Zack com o mesmo intervalo (tabela acima).
- Prompt: a ação descrita na tabela, mais a ordem de manter o desenho 2D, o contorno e as proporções e não mudar o estilo.
Depois o clipe gerado entra no `montar_v2.py` no lugar da imagem parada (com o mesmo corte, os chicotes e as legendas).
