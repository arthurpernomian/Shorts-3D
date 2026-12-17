# Stickman com barra de raiva: prompt do teste em 3D

Teste de uma nova identidade, pedido pelo dono em 16/12/2026. Não muda as regras nem os outros projetos. O que está marcado com **[sugestão]** não veio do dono e pode ser trocado.

---

## O prompt

Crie um vídeo curto vertical de luta (9:16, 1080x1920, 30 fps, cerca de 24 s **[sugestão]**) em 3D no Blender, com stickmans simples, sem falas. A música é "TODO TERMINÓ (Super Slowed)", do DJ Asul, e a montagem inteira segue a batida dela.

**História em uma frase.** Um menino sofre bullying na escola e a barra de raiva sobre a cabeça dele vai enchendo. Quando ela chega a 100%, um raio vermelho desce do céu e o atinge, aparece "PODER LIBERADO" na tela e ele começa a lutar.

### Personagens
- **Menino (herói):** stickman 3D preto, mais baixo que os outros e com a cabeça maior, membros finos de espessura constante, só dois olhos brancos no rosto. A emoção vem do formato dos olhos e da pose. Cachecol azul, que mostra a velocidade dos movimentos **[sugestão]**.
- **Valentões:** 5 stickmans mais altos, em cinza e com olhos amarelos, para nunca se confundirem com o menino nem com o vermelho do poder **[sugestão]**.
- **Luz de recorte** forte no contorno de todos, para a silhueta se destacar do fundo.
- Desenho próprio. As duas imagens enviadas valem como referência de clima (céu laranja, brasas, silhueta preta, câmera inclinada), sem copiar os personagens.

### Barra de raiva
- Flutua acima da cabeça do herói, acompanha o corpo e está sempre virada para a câmera.
- Enche um pouco a cada golpe recebido, sempre numa batida da música, e treme quando sobe.
- Vai de amarelo a laranja e vermelho. Acima de 80%, pulsa e solta faíscas.
- Em 100%, fica vermelha e chama o raio.

### Modo fúria
- **Entrada:** o raio vermelho desce do céu e acerta o menino, o chão racha em brasa, os valentões são lançados e o letreiro "PODER LIBERADO" aparece.
- Poder psíquico no espírito de Mob Psycho 100, com visual próprio: aura vermelha e cachecol flutuando contra a gravidade.
- Pedras, livros, cadernos e a mochila se soltam e levitam ao redor dele.
- Ele flutua, some e reaparece, para golpes sem tocar, arremessa inimigos e pedras com um gesto e fecha com uma onda de choque.

### Cenário
- Pátio de escola em 3D simples: prédio, janelas acesas, cesta de basquete, grade, céu de fim de tarde. No poder, o céu escurece e tudo fica vermelho.
- Poucos objetos, todos úteis: cada um quebra, levita ou dá noção de velocidade.
- Contraste de cor: bullying em laranja, poder em vermelho.

### Movimento
- **Fluido e com peso:** preparação, golpe rápido, impacto, acompanhamento e recuperação. O corpo se move em arcos, com o golpe nascendo no quadril. Nada de pose trocando em saltos.
- **Speed ramping nos golpes principais:** velocidade normal na preparação, câmera lenta (20 a 30%) pouco antes do contato, impacto e volta acelerada. Usar em 3 ou 4 golpes, não em todos.
- **Hit stop:** a imagem congela de 2 a 4 frames no contato.
- **Impact frame:** 1 ou 2 frames de alto contraste nos golpes mais fortes, com no máximo 3 clarões por segundo.
- **Smear e desfoque de movimento** nos golpes muito rápidos.
- O inimigo reage na direção do golpe, e o chão racha ou levanta poeira.

### Câmera
- Estilo de filme de super-herói: perto da ação, grande-angular, ângulos baixos e inclinados.
- **Antes do drop:** câmera próxima, instável, um pouco de cima, para o herói parecer fraco.
- **Na virada:** órbita de 180° em volta dele em câmera lenta, descendo até ficar abaixo dele.
- **Depois do drop:** um plano contínuo que passa de um inimigo ao outro, seguindo os golpes, com chicotes de câmera.
- Tremor só no impacto. A qualquer momento dá para entender quem bate em quem e para onde vai.

### Música e som
- **Decisão do dono (16/12): usar a (1).** O phonk original fica de reserva. (1) "TODO TERMINÓ (Super Slowed)", do DJ Asul, comercial: falta o arquivo e a confirmação do direito de uso. (2) Phonk original do projeto, pedido pelo dono em 16/12 ("quero que faça uma versão do phonk da música royalt também"): sintetizado por `ferramentas/stickman/musica.py`, sem samples e sem a melodia da outra. 100 BPM, 1 batida = 18 frames, drop no frame 288 (9,6 s).
- Marcar na música os frames das batidas e do drop **antes** de animar. Os golpes importantes caem nessas marcas.
- Pouco antes do drop, a música some por cerca de meio segundo: só respiração e um zumbido grave.
- Efeitos sonoros: passagem de ar, impacto grave, pedras, energia. Eles reforçam o phonk sem encobrir a batida.

### Linha do tempo (ajustar à música escolhida)

| Tempo | O que acontece | Música | Barra |
|---|---|---|---|
| 0–2 s | Já começa com o menino sendo empurrado em câmera lenta e a mochila caindo. A barra aparece. | Entrada | 10% |
| 2–8 s | Os valentões cercam, riem, jogam os livros no chão e empurram. Ele tenta levantar e cai. | Batida cresce | 25% → 80% |
| 8–9,5 s | De joelhos, ele vê o valentão maior armar o soco. | Subida | 80% → 99% |
| 9,5–10 s | Tudo para. Close nos olhos. | Silêncio | 100% |
| **10 s** | **O raio vermelho desce, os valentões são lançados e aparece "PODER LIBERADO".** | **Drop** | 100% |
| 10–14 s | Sequência de socos e chutes, com teletransporte. | Um golpe por batida forte | — |
| 14–19 s | Pedras, livros e mochila levitam. Ele controla tudo com as mãos. | Segunda parte | — |
| 19–22 s | Golpe final: rampa de velocidade mais longa e onda de choque. | Último acento | — |
| 22–24 s | Ele pousa, a aura apaga, ele pega a mochila e sai. Um novo valentão aparece e a barra volta, vazia. | Corte seco | 0% → recomeça |

### Evitar
Golpes sem peso, pés deslizando, membros atravessando corpos, câmera tremendo o tempo todo, câmera lenta em todo golpe, efeitos cobrindo a ação, herói e inimigos parecidos.

### Entrega em etapas
1. Imagens paradas do bullying e do raio. **Feitas em 16/12. Avaliação do dono: "Os bonecos estão bons".** Gerador: `ferramentas/stickman/cena.py` (cabeçalho explica o uso; saída em `_trab/stickman/`, ~20 s por imagem na placa de vídeo, Blender 5.3, Eevee).
2. Prova de 5,4 s em volta do drop (frames 240 a 401): último golpe, silêncio, raio, letreiro e três golpes com speed ramping, sincronizada com a música. **Feita em 16/12, avaliação do dono: "A luta precisa de mais ação".** Comando: `bash ferramentas/stickman/prova.sh` (música, render, impact frames e montagem).
   Luta v2, de 10 s, refeita a partir de três referências (`desmontagens/luta_naruto.md`). **Avaliação do dono (17/12): "Gostei, mas o vídeo está muito curto".** Comando: `bash ferramentas/stickman/prova2.sh`.
3. Vídeo inteiro em versão simples (formas cinzas, sem efeitos), para aprovar luta e câmera.
4. Vídeo final com luz, efeitos e som.

   **Feito em 17/12 direto em versão final, por pedido do dono.** Comando: `bash ferramentas/stickman/video3.sh` (roteiro em `roteiro3.py`, cena em `luta3.py`, som em `efeitos3.py`).

### Decisões do dono em 17/12
- Duração de **30 a 50 segundos**.
- Mais drama no menino apanhando: ele **pede desculpas** e o outro boneco **manda ajoelhar**.
- Pode ficar a "TODO TERMINÓ" **Ultra Slowed**. Quer também **o teste com a música royalty**: "Royalty Funk", de LXNGVX e Maestro Chives (NCS), que ele pôs no Drive.

- Depois de ver o vídeo inteiro: **a música aparece desde o começo, sem fade in**; **a fala do valentão aparece no alto já no primeiro segundo**; testar também com a **"REVENGE 4.0" Super Slowed** (1HXSX), que está no Drive. As frases "ME DÁ A MOCHILA!" e "FRACOTE!" são [sugestão].

- **Música escolhida: REVENGE 4.0 Super Slowed** ("Pode ficar com a Revenge"). Vale sobre as escolhas anteriores.

- **Vídeo 1 aprovado pelo dono em 17/12, na versão 07 da REVENGE 4.0** ("Aprovado"). É o padrão de qualidade para os próximos.

### Linha do tempo do vídeo inteiro (vale esta, não a de cima)

| Frames | O que acontece | Barra |
|---|---|---|
| 0–61 | O chefe soca o menino; mochila e livros voam | 5 → 18% |
| 62–129 | No chão, dois chutes. "PARA... POR FAVOR..." | 36% |
| 130–184 | Visto de cima, chorando: "DESCULPA! EU NÃO FIZ NADA!" | 42% |
| 185–239 | O chefe visto de baixo: "AJOELHA." | 52% |
| 240–344 | Ele ajoelha: "ME DESCULPA..." / "NÃO OUVI!" | 62% |
| 345–377 | Testa no chão: "ME DESCULPA!!", e o chefe pisa na cabeça dele | 72% |
| 378–449 | Mais dois golpes e o olhar muda | 100% |
| **450** | **Drop: raio e "PODER LIBERADO"** | |
| tempos 4–20 | Luta v2, igual | |
| 20–28 | Teletransporte: um inimigo por tempo | |
| 28–38 | "PEGUEM ELE!"; pedras que voam; dois inimigos batidos um no outro | |
| 38–50 | Segura o soco do chefe, sequência de socos, chute até a parede da escola | |
| 50–64 | Gancho para o céu, esfera de energia, explosão no pátio | |
| 64 em diante (pausa da música) | O menino diz "AJOELHA.", o chefe pede desculpas, "NUNCA MAIS.", e ele vai embora | 100 → 0% |

1 tempo = 11,25 frames na royalty (drop em 48,17 s da música) e 9,7975 na TODO TERMINÓ (11,935 s). Nas duas, o trecho forte dura 64 tempos. Por isso a mesma coreografia serve para as duas. [sugestão] O final espelhado, as frases e o teletransporte são ideia minha.

Cada etapa só começa depois da aprovação da anterior. Não gastar créditos.

---

## Para a versão 2D, depois
Mantêm-se história, barra, linha do tempo, música e regras de movimento. Mudam o desenho (formas chapadas, como na segunda imagem) e a câmera (perspectiva desenhada, com mais smear e impact frames). Usar a mesma música e a mesma luta permite comparar só o visual.

## Vídeo 2 (pedido do dono em 17/12)
- "Vamos fazer outro vídeo do estilo boneco 3D lutando." Referência: Zenitsu contra Kaigaku (`desmontagens/luta_zenitsu.md`), com seis takes escolhidos por ele.
- Pedidos: foco na **expressão em momentos-chave, como na respiração**; **câmera dinâmica**, com muitos ângulos; **efeitos de poder, velocidade e movimento** da referência; **modelos um pouco mais polidos**.
- **Método:** 3D no Blender, porque a câmera se desloca e a luz do poder ilumina o corpo; rosto, raio, faixa e faísca são desenho chapado dentro do 3D; negativo, borda de pincel e estouro são feitos na montagem. Sem créditos.
- **Prova 08** (6,9 s, os seis takes em sequência): `bash ferramentas/stickman/prova4.sh 08`. Esperando a avaliação do dono.
- *Substituído pela história abaixo.* Roteiro proposto [sugestão], cerca de 40 s, REVENGE 4.0:** o chefe do vídeo 1 volta com poder próprio, azul e frio. O menino perde a primeira troca (take do perfil ferido). A barra de raiva não sobe: ele fecha os olhos e respira, e a barra vira **FOCO**. Olho acende, raio, negativo e disparo no drop. Luta de igual para igual, com troca de golpes, choque de punhos e estouro. Final: o chefe no chão, o menino estende a mão.

### História do vídeo 2: Motivação x Constância (decisão do dono, 17/12)
"Faça assim. Um é a constância e o outro a motivação. No começo a motivação começa ganhando, mas depois a constância vence. A primeira cena da luta são os dois cara a cara com raios vermelhos saindo de um e branco saindo do outro. Em cima o nome deles; motivação e constancia"

| Segundos | O que acontece |
|---|---|
| 0–2,2 | Cara a cara, raios vermelhos e brancos, nomes em cima. Close de cada um |
| 2,2–6,6 | A Motivação ataca primeiro e bate à vontade: "HOJE EU TÔ IMPARÁVEL!", "DESISTE!" |
| 6,6–9,6 | "AMANHÃ VOCÊ NEM VOLTA!" A Constância fecha os olhos, respira: "SÓ MAIS UM DIA." |
| 9,6–12,8 | Olho acende, raios brancos, câmera no chão, negativo |
| 12,8 | Virada da música: a Constância vira luz e acerta três vezes |
| 12,8–30 | Luta de igual para igual; último surto da Motivação ("AGORA VAI!!"); ela vai perdendo força; golpe final |
| 30–38 | "CANSEI..." A Constância estende a mão: "VEM COMIGO. TODO DIA." Frase final: "MOTIVAÇÃO COMEÇA. CONSTÂNCIA TERMINA." |

Vermelho para a Motivação e branco para a Constância segue a ordem da frase do dono. **[sugestão]** minhas: corpo vermelho da Motivação, as falas, as barras (a da Motivação começa cheia e acaba; a da Constância sobe igual em todo frame) e o final com a mão estendida.
Comando: `bash ferramentas/stickman/video4.sh` (coreografia em `roteiro4.py`, cena em `video4.py`, letreiros em `letreiros4.py`, acabamento e som em `final4.py`).
