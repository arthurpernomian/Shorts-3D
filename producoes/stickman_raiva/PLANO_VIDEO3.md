# Vídeo 3: o vídeo 2 inteiro com os manequins

Decisão do dono (17/12/2026, noite): entre as duas aberturas (manequins e stickmen com Mixamo), "Manequins". O vídeo 3 refaz a história do vídeo 2 com os manequins.

## Regras
- Mesmos frames, mesmos cortes e mesmos golpes do vídeo 2 (`_trab/stickman/video4.json`): assim o `final4.py` reaproveita barras, falas, estouros, negativo e som sem mudar nada.
- Constância (branca) à esquerda, olhando para +x; Motivação (vermelha) à direita, olhando para -x ("Cada um do seu lado certo").
- Movimento: clipes do Mixamo costurados por segmentos com mapa de tempo; o golpe trava de 1 a 3 frames no impacto; quem apanha sente o golpe no corpo inteiro.
- Rosto: manequim não tem rosto. Os closes de rosto viram close da cabeça lisa com os olhos acendendo (a Constância acende na virada).
- Render: `ferramentas/stickman/video5.py` grava `_trab/manequim/video5_<escala>/NNNNN.png`; acabamento com `final4.py` (os mesmos letreiros 2K).

## Plano a plano (frames do vídeo 2)
| Plano | Frames | Constância (C) | Motivação (M) | Câmera |
|---|---|---|---|---|
| cara | 0–44 | guarda | provoca | dois de lado, aproximando |
| rosto_c | 44–55 | respira | fora | close da cabeça |
| rosto_m | 55–66 | fora | braço de raiva | close da cabeça, olhos vermelhos |
| investida, surra, voa | 66–161 | a abertura aprovada (`abertura5.py`) | | |
| ferido | 162–199 | no chão, começa a levantar | fora ("DESISTE!") | close baixo |
| ameaca | 199–228 | de joelhos | avança | por trás da C, M vindo |
| fecha | 228–258 | de joelhos, cabeça baixa | fora | close |
| sopra | 258–287 | levanta e respira | fora | meio corpo |
| acende | 287–309 | respira, olhos acendem | fora | close |
| raio | 309–339 | grito de poder, aura branca e raios | fora | baixo |
| chao | 339–361 | grito de poder | guarda ao fundo | rente ao chão |
| olhos | 361–372 | olhos (negativo no acabamento) | fora | close |
| punho | 372–383 | punho fechado | fora | close da mão |
| risco | 383–405 | combo em M (385, 392, 399) | apanha | perfil |
| troca | 405–442 | jab, direto, gancho, chute (409, 423, 430, 437) | defende, esquiva, apanha | perfil |
| cima | 442–464 | combo (446, 453, 460) | apanha | de cima |
| gigante | 464–486 | voadora | guarda | baixo |
| choque, choque2 | 486–523 | direto parado no contato | direto parado no contato | punhos no meio |
| estouro | 523–530 | (só acabamento) | | |
| separa | 530–552 | tropeça para trás | tropeça para trás | aberto |
| furia | 552–582 | fora | grito de poder, aura enorme | baixo |
| riscos2 | 582–626 | fora | fora | céu (só efeitos) |
| corrida | 626–655 | corre | fora | acompanha |
| corpo | 655–699 | esquiva e golpes (667, 675, 689) | apanha | perfil |
| sobe | 699–722 | fora | voa para cima | de baixo |
| marreta | 722–751 | no ar, desce batendo (738) | no ar | de lado |
| queda | 751–773 | fora | cai e bate no chão (757) | aberto |
| levanta | 773–803 | respira | levanta | aberto |
| frente | 803–832 | poder, de frente | fora | frente |
| mao, olho2, neg2 | 832–876 | mão e olho acesos | fora | close |
| cometa | 876–906 | corre e acerta | apanha | acompanha |
| estouro2 | 906–913 | (só acabamento) | | |
| pouso | 913–965 | guarda | caído | aberto |
| vencido | 965–1009 | de pé | sentado ("…") | baixo |
| estende | 1009–1053 | estende a mão | sentado | meio corpo |
| olhar | 1053–1082 | fora | sentado, olha para cima | close |
| fim | 1082–1149 | aperto de mão | aperto de mão | dois |
