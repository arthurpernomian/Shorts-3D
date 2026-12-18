# Estado do projeto: passagem de sessão

**Leia este arquivo logo depois do `CLAUDE.md` e da Bíblia, antes de qualquer trabalho.** Ele é reescrito no fim de cada sessão e diz onde o projeto parou, o que foi decidido e como continuar sem perder qualidade.

Última atualização: 17/12/2026, noite · branch `claude/cool-cray-m6w62s` · último trabalho: **stickman, vídeo 3 (manequins com movimento do Mixamo)**. A frente ativa é a seção 0; as seções 1 a 5 são das frentes anteriores (samurai, Zack), que estão paradas.

---

## 0. Stickman de luta: frente ativa (17/12)

### Decisões em vigor
| Decisão | Motivo (palavras do dono) | Onde está |
|---|---|---|
| Vídeo 3: bonecos **estilo manequim de vitrine**, brilhantes e musculosos, **Motivação vermelha** e **Constância branca** | "Faça os bonecos estilo manequim fern. Um vermelho e o outro branco." + foto de manequim de loja | `ferramentas/stickman/manequim.py` |
| Cabeça lisa, **crânio humano** (não ovo comprido), encaixada no pescoço sem degrau; **cintura fina** | "Mude a cabeça dos bonecos. está num formato estraho. deixe a cintura deles mais fina" | `manequim.py` (`cabeca_ovo`, `cintura`) |
| Rosto liso com **olhos que acendem** na cor de cada um quando o poder sobe | escolha do dono | `ferramentas/stickman/aura.py` (`olhos`; anima por `Emission` entrada 1) |
| **Aura estilo Super Saiyajin** na cor de cada um: vermelha e branca prateada, chamas em pontas e raios finos, **sem contorno preto** nos raios | "A aura tem que ser estilo goku super sayjin" | `aura.py`, `tinta.py` (`raio(..., preto=0)`) |
| Movimento **capturado de pessoas (Mixamo)**, não pose a pose | "O movimento dos bonecos ainda está duro e não parece muito humano" | `_videos/mixamo/` (31 FBX); `producoes/stickman_raiva/GUIA_MIXAMO.md` |
| **Dano de corpo inteiro** em cada golpe (cabeça e tronco para trás, passo para não cair, joelho cede, instante parado, tremor, poeira e onda de choque) | "eu preciso que os bonecos sintam o dano" | a fazer |
| **Câmera presa ao punho** de quem bate nos golpes maiores, mostrando o ponto do impacto | "quero que a camera as vezes pareça estar na mão dos bonecos mostrando o lugar do impacto do soco" | a fazer |
| Trecho a refazer primeiro: **abertura da luta** (socos da Motivação na Constância e a Constância voando), que o dono achou "tosca e simples" | gravação dele: `_videos/stickman/gravacao_dono_1954.mp4` | a fazer |
| História do vídeo 2 continua: "Um é a constância e o outro a motivação. No começo a motivação começa ganhando, mas depois a constância vence." | dono | `ferramentas/stickman/roteiro4.py` |
| TikTok sempre na **melhor qualidade**: envio direto pelo TikTok Studio (não pelo Buffer até testar), 2K com cópia 1080p, nunca deixar vídeo tocando no navegador do app | "Meu vídeo no tiktok tem que estar na melhor qualidade possivel" | memória `qualidade-tiktok.md`; `producoes/stickman_raiva/SEO.md` |

### Estado
- **Vídeo 1** (REVENGE 4.0, versão 07): postado pelo Buffer no TikTok em 17/12, 18:00, conta `@animated_stickerboy`. O TikTok só serve 540p a 825 kb/s (última leitura: 18:55, 30 visualizações). A checagem `qualidade_tiktok.py --espera` rodava nesta sessão e **morre com ela**: refazer na sessão nova se o dono quiser. O arquivo certo para repostar à mão está em `entrega/stickman/VIDEO1_PARA_TIKTOK_1080x1920.mp4`.
- **Vídeo 2** (Motivação x Constância): entregue em 2K e 1080p (`entrega/stickman/09_*`), com capa e texto. Ainda não está postado; aguarda o dono postar pelo TikTok Studio.
- **Vídeo 3** (manequins):
  - manequim pronto (corpo CC0, cabeça nova, cintura fina, brilho com verniz), olhos e aura prontos;
  - últimas imagens enviadas: `entrega/stickman/10_manequins_teste.jpg` e `11_manequins_cabeca_cintura.jpg`. Ainda sem avaliação do dono sobre a 11;
  - Mixamo: 31 arquivos baixados e conferidos (o mesmo esqueleto de 65 ossos, 30 fps);
  - **feito em 17/12, noite:** esqueleto encaixado (`ferramentas/stickman/esqueleto.py` grava `_trab/manequim/manequim_rig.blend` e os 30 clipes em `_trab/manequim/clips/*.npz`), punhos de manequim (peça lisa presa ao osso da mão, como a cabeça), abertura montada (`abertura5.py`, acabamento `post5.py`).
  - **entregue ao dono (17/12, noite), em baixa e depois em 2K:** `entrega/stickman/12_abertura_manequins_2K(_lado_a_lado).mp4` e `13_abertura_stickman_mixamo_2K(_lado_a_lado).mp4`. Ainda sem avaliação do dono.
  - **Escolha do dono (17/12, noite): "Manequins".** O vídeo 3 é o vídeo 2 inteiro refeito com os manequins: `ferramentas/stickman/video5.py` (plano a plano em `producoes/stickman_raiva/PLANO_VIDEO3.md`), mesmos frames, cortes e golpes; acabamento pelo `final4.py` (barras, falas, estouros, negativo, som). Teste em baixa enviado: `entrega/stickman/14_video3_manequins_TESTE_baixa_com_musica.mp4`. A 2K estava renderizando em `_trab/manequim/video5_100/` e sai em `entrega/stickman/14_video3_manequins_2K_com_musica.mp4` (e `_1080p`). Refazer: `printf "0 290\n291 580\n581 870\n871 1148\n" | xargs -P 4 -L 1 bash -c '"$B" -b --factory-startup --disable-autoexec -P ferramentas/stickman/video5.py -- --inicio $0 --fim $1 --escala 100 --amostras 40 --saida _trab/manequim/video5_100'` (~1 h) e depois `MUSICA=revenge PYTHON_DO_BLENDER ferramentas/stickman/final4.py _trab/manequim/video5_100 _trab/stickman/letras4_133.3333 entrega/stickman/14_video3_manequins_2K`.
  - **Pontos fracos do vídeo 3 que eu vi:** no plano "vencido" a Motivação aparece deitada em vez de sentada; os closes de rosto são só a cabeça lisa com os olhos; o plano "riscos2" é só o céu com riscos.
  - **Decisões do dono nesta rodada:** "A motivação o texto está na direita e o boneco está na esquerda, inverta. Cada um do seu lado certo" → Motivação à direita, Constância à esquerda (`abertura5.py`, `GIRO`). "coloque esses movimentos nos nossos bonecos também" → a mesma luta nos stickmen do vídeo 2: `abertura5.py --juntas` grava `_trab/manequim/juntas_abertura.npz`, `mixamo_stick.py` converte em chaves do `corpo.py`, e `roteiro4.py` usa isso com `MIXAMO=1` (sem a variável, o vídeo 2 continua igual ao entregue).
  - **pontos fracos que eu vi:** a câmera no punho (frames 119–127) fica confusa, com aura e estrela tapando a imagem; os pés da Motivação escorregam entre golpes (a âncora muda para o punho acertar o alvo); aura ainda é a de fitas chapadas.

### Fora do git e como reconstruir
| Item | Onde | Como refazer | Tempo |
|---|---|---|---|
| Corpos CC0 do Blender Studio | `_videos/base_corpos/x/human-base-meshes-bundle-v1.4.1/` | baixar `https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip` (50,6 MB, CC0, já autorizado) e extrair com Python `zipfile` em `_videos/base_corpos/x/` | 1 min |
| Manequim | `_trab/manequim/manequim.blend` | `"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --disable-autoexec -P ferramentas/stickman/manequim.py -- --teste` (grava o .blend e 4 vistas `teste0..3.png`) | 20 s |
| Teste com aura e olhos | `_trab/manequim/aura.png`, `aura2.png` | mesmo Blender com `-P ferramentas/stickman/teste_aura.py` (precisa do manequim.blend) | 10 s |
| Mixamo (Y Bot + 30 animações) | `_videos/mixamo/*.fbx` | precisa do login do dono no navegador do app (mixamo.com); passo a passo e lista de ids em `GUIA_MIXAMO.md`. **Pedir ao dono para entrar** | 15 min |
| Vídeos 1 e 2 e entregas | `entrega/stickman/`, `_trab/stickman/` | `bash ferramentas/stickman/video4.sh` (ESCALA=133.3333 para 2K); ver o cabeçalho | ~1 h em 2K |

### Próximos passos (em ordem)
1. ~~Encaixar o esqueleto~~ (feito). **Como ficou:** as juntas são medidas em fatias (`medir`); a orientação de repouso de cada osso é a do Y Bot girada pelo menor giro até a direção do osso do manequim, e a rotação do Y Bot no mundo é copiada direto (a fórmula com desvio de repouso abaixo estava errada para pose T → pose A). Pesos: o calor de ossos falha na malha original, então os pesos são calculados numa cópia por voxel 10x maior e passados à malha. Plano original: O pacote de corpos não traz esqueleto pronto; só o modelo do esqueleto ósseo, sem ossos de animação. Plano:
   - medir as juntas na malha do manequim (fatias em z: ombro, cotovelo, punho, quadril, joelho, tornozelo). O script `medir.py` estava pronto na pasta temporária, mas é fácil refazer: o manequim está em pose A, com braços a ~45°, frente para -y;
   - copiar a armação do `ybot.fbx` e mover a cabeça de cada osso para a junta medida, mantendo nomes e hierarquia;
   - pesos automáticos, mais a cabeça-ovo presa ao osso `mixamorig:Head`.
2. **Transferir as animações por rotação no mundo com desvio de repouso:** por osso, `R_alvo(f) = R_origem(f) · (R_origem_repouso⁻¹ · R_alvo_repouso)`, gravado frame a frame em ordem de hierarquia. O quadril anda na escala da altura (manequim 1,69 m; Y Bot ~1,8 m). Isso resolve a diferença de pose T (Y Bot) para pose A (manequim). Testar com `03_direto.fbx` e `08_leva_rosto.fbx` lado a lado com o Y Bot.
3. **Abertura da luta**, em 2K e com o mesmo tempo da gravação do dono (seção "surra" e "voa" do `roteiro4.py`):
   - golpes: `23_combo`, `03_direto`, `04_gancho_lado`, `05_gancho_baixo`, `07_voadora`;
   - reações: `08`, `09`, `24`, `25`, `11`/`26`, `10`, `12_voa_para_tras`, `27_derrubado`, `13_levanta`;
   - por cima do Mixamo: um instante parado no impacto, tremor de câmera, poeira, onda de choque, olhos acendendo e aura crescendo;
   - câmera no punho (filha do osso `mixamorig:RightHand`) em 1 ou 2 golpes.
4. (Feito em baixa; a 2K estava em render.) Provar a abertura lado a lado com a versão antiga e mandar ao dono **antes** de refazer o resto.
5. Depois da aprovação, refazer o vídeo inteiro com os manequins.

---

## 1. Decisões em vigor (não reabrir sem pedido do dono)

| Decisão | Motivo | Onde está |
|---|---|---|
| Recriações seguem o método do **Estudo D da Bíblia**: o método é escolhido por mim a partir do levantamento, registrado em `producoes/<projeto>/METODO.md`, com a câmera medida primeiro e prova de um plano antes do vídeo inteiro | O dono não precisa saber o método; as versões v1–v3 falharam por método errado | Bíblia, Estudo D; `CLAUDE.md`, regra 8 |
| Samurai: **Blender com câmera 3D resolvida no original + personagens lisos 2D (skia) nas trilhas medidas** | Única combinação que reproduz o afastamento da câmera, o sulco da bomba e as expressões | `ferramentas/v4/`, `producoes/samurai15/APRENDIZADOS.md` |
| **Sem vídeo por IA** (Kling, Veo, Runway) e **sem gastar créditos** sem permissão explícita | Pedido do dono: gasta créditos e os personagens deformam | `CLAUDE.md`, regra 7 |
| Imagens no padrão aprovado: o dono gera no ChatGPT a partir dos meus prompts | Regra do dono | `CLAUDE.md`, regra 7; `producoes/samurai15/PROMPTS_CHATGPT*.md` |
| **Pele dos personagens vem das imagens aprovadas** (B1n, B2n, B3n, B4n), presa ao esqueleto; código só para pose, rosto e membros (traço grosso marrom-escuro) | O dono rejeitou os bonecos lisos: "muito simples, sem textura, sem contorno" | `ferramentas/v4/pele.py`, `boneco.py` (`PELE_ON`, `ESP_MEMBRO`) |
| Personagens com **design próprio** no estilo do canal (rosto branco, contorno preto): herói de laranja com faixa vermelha, capitão de azul com chapéu largo | Não copiar personagens de terceiros | `ferramentas/v4/boneco.py` (`ELENCO`) |
| **Pernas dos bonecos retas** (sem joelho dobrado) | Avaliação do dono do v4.1: "a perna dos bonecos está torta" | a aplicar em `ferramentas/v4/boneco.py` (`membro()`) quando o samurai for retomado |
| **Próximos prompts de personagem: cabeça menor e tronco um pouco maior** | Pedido do dono depois do v4.1 | `producoes/samurai15/PROMPTS_CHATGPT_v3.md` (nota no topo) |
| Vocabulário: sempre "frame" e "frame a frame" | Regra do dono | `CLAUDE.md`, regra 1 |
| Zack D Films: recriar **"How Stitches Work"** (dos 4 vídeos no Drive, pasta 1BLVgwFG6Ha8AR53TD_490796g0VUqPUb) | Quase sem gente: dá para fazer inteiro no Blender com perna CC0; os outros 3 exigem humanos inteiros realistas | `producoes/zack_stitches/METODO.md` |
| Zack: **Blender, perna MakeHuman CC0, câmera encadeada corrigida pela régua dos pontos e da cicatriz, ferida por mapas frame a frame, composição 2D com cor casada ao original** | Cobre todos os sinais medidos (Estudo D) | `ferramentas/zack/`, `producoes/zack_stitches/APRENDIZADOS.md` |
| Zack: lado a lado com o **áudio do original**; narração própria só com permissão (TTS pago) ou voz do dono | Regra dos créditos | `producoes/zack_stitches/METODO.md` |

## 2. Situação atual

**Samurai 15 s (recriação do Rick Clips): v4 entregue. Avaliação do dono: "quase perfeito". Depois: "os bonecos ainda não estão no padrão: muito simples, sem textura, sem contorno".**
- v4.1 (14/12): pele das imagens aprovadas aplicada e conferida em 7 frames de teste (12, 80, 170, 230, 320, 390, 420), com o antes e o depois enviados ao dono. Vídeo inteiro renderizado (469 frames, plano 2 com vala, bomba e chão corrigidos) e entregue: `entrega/samurai15/samurai15_v4.1.mp4` e `samurai15_v4.1_lado_a_lado.mp4` (939 frames, 31,3 s: áudio do original, depois o da recriação). O original foi baixado do Drive do dono (id 12jDPjIFffBaw8vDWRnV7inZXqFvRFmYz). Avaliação do dono (14/12): "A perna dos bonecos está torta. Quero pernas retas. Nos próximos prompts a cabeça deles deve ser menor e o tronco um pouco maior. Pontos que faltaram, mas não quero que você refaça o vídeo. Usou a imagem da bomba na última cena e não o modelo 3D." **O samurai fica como está**; o dono passou para a recriação de um vídeo do Zack D Films.
- Entregues: `entrega/samurai15/samurai15_v4.mp4` e `samurai15_v4_lado_a_lado.mp4` (fora do git; o dono já recebeu os dois).
- Diferenças que ainda restam, a atacar se o dono pedir ajustes:
  1. Céu com nuvens mais fortes que as do original (o original é azul-acinzentado, suave).
  2. Vale de luzes ao fundo do voo (plano 3): faixa clara em vez de cintilado esparso subindo até as montanhas.
  3. Adereços da tenda mais simples que os do original (armadura, biombo, braseiros).
  4. Áudio da recriação só tem música e efeitos: a narração precisaria de TTS pago (pedir permissão antes).

**Zack D Films · "How Stitches Work" (em andamento, 14/12).**
- Levantamento frame a frame completo (`desmontagens/zack_stitches.md`, dados em `desmontagens/dados/stitches_*.json`).
- Frames de prova conferidos lado a lado: 0, 110, 175, 240, 330, 470, 540, 620, 700, 780, 840, 900 e 929.
- Render completo disparado: `_trab/zack/final/` (540×960, 16 amostras).
- O que ainda difere do original:
  1. Tênis simplificado (casco liso, sem cadarço nem costura).
  2. Alças do fio no frame 110 mais regulares que as do original.
  3. Pele dos planos abertos mais rosada e lisa (a composição compensa parte disso).
  4. Tecido escuro do frame 700 mais suave que o granulado do original.
  5. Sem narração própria.

## 3. Mapa do trabalho

| Plano | Frames | Cena (Blender) | Composição | Câmera |
|---|---|---|---|---|
| 1 · herói no morro | 0–24 | `cena1.py` | `compor1.py` | `samurai_camera1.json` |
| 2 · bomba rolando até o acampamento | 25–127 | `cena2.py` | `compor2.py` | `samurai_camera2.json` (resolvida por `resolver_camera2.py`) |
| 3 · grua e voo até a muralha | 128–198 | `cena3.py` | `compor3.py` | `samurai_camera3.json` (gerada por `cena3.py`) |
| 4 · herói no adarve | 199–265 | `cena3.py` | `compor3.py` + `atores.py` | `samurai_camera3.json` |
| 5–6 · tenda do capitão | 266–468 | `cena5.py` | `compor5.py` + `atores.py` | `samurai_camera5.json` (gerada por `cena5.py`) |

Dados medidos (no git): `desmontagens/dados/samurai_*.json` (trilhas, esqueletos, lua, cor por frame, cabeças, transcrição com tempo por palavra).

## 4. Como retomar numa sessão nova

O que está **fora do git** se perde quando o contêiner é reciclado: `_videos/`, `_trab/` e `entrega/`. Para reconstruir:

1. **Vídeo original:** pedir ao dono `rick_samurai_thunder.mp4` e salvar em `_videos/`.
2. **Frames do original** (necessários para as composições, que medem a cor e comparam com o original):
   `mkdir -p _trab/frames/rick_samurai_thunder && ffmpeg -i _videos/rick_samurai_thunder.mp4 -start_number 0 -q:v 2 _trab/frames/rick_samurai_thunder/%05d.jpg`
3. **Ambiente:** `apt-get install -y libegl1 libgl1` (sem isso o skia falha com `libEGL.so.1`). O Python do sistema precisa de `skia-python opencv-python-headless numpy scipy pillow`. O Blender roda como módulo num venv próprio:
   `python3 -m venv /tmp/blend && /tmp/blend/bin/pip install bpy==5.3.1 numpy opencv-python-headless`
4. **Modelos do Poly Haven** (baixa em `_trab/ph/`): `python3 ferramentas/v4/polyhaven.py stone_fire_pit wooden_barrels_01 wine_barrel_01 wooden_crate_01 wooden_crate_02 old_military_crate wooden_stool_01 painted_wooden_bench grass_medium_01 grass_medium_02 rock_07 pot_enamel_01 wooden_bucket_01 wooden_lantern_01 tree_stump_01 wicker_basket_01`
5. **Renders** (CPU, 4 núcleos; montagem da cena ~3 min, depois ~12 s por frame):
   - `/tmp/blend/bin/python ferramentas/v4/cena1.py --saida _trab/v4/p1`
   - `/tmp/blend/bin/python ferramentas/v4/cena2.py 25 127 --res 540 --amostras 16 --saida _trab/v4/p2`
   - `/tmp/blend/bin/python ferramentas/v4/cena3.py 128 265 --res 540 --amostras 16 --saida _trab/v4/p3`
   - `/tmp/blend/bin/python ferramentas/v4/cena5.py 266 468 --res 540 --amostras 16 --saida _trab/v4/p5`
6. **Composição:** `python3 ferramentas/v4/compor1.py _trab/v4/p1 _trab/v4/frames`, depois `compor2.py … 25 127`, `compor3.py … 128 265` e `compor5.py … 266 468`, sempre com `_trab/v4/pN _trab/v4/frames`.
7. **Áudio da recriação:** `python3 ferramentas/som/trilha_samurai.py VOZ.wav _trab/audio/recriacao` gera `mix.wav`. Veja no cabeçalho do script de onde vem o `VOZ.wav` antes de rodar.
8. **Vídeo e lado a lado:** `bash ferramentas/v4/lado_a_lado.sh 468 "RECRIACAO v4"`.

Antes de rodar, confira os argumentos aceitos no `main()` de cada script.

**Tempos medidos (14/12, 4 núcleos):** ambiente ~2 min; modelos do Poly Haven ~1 min; um frame de teste por plano: p1 ~12 s, p2 ~20 s, p3 ~5 min cada (montagem), p5 ~30 s. O `cena5.py` aceita `--passo N`. Os recortes da pele (`_trab/v4/pele/`) se refazem sozinhos no primeiro uso. Para comparar com o boneco liso antigo, use `PELE=0` antes do compositor.

### Zack D Films (fora do git: `_videos/zack/`, `_trab/frames/zack_stitches/`, `_trab/audio/stitches/`, `_trab/mh/`, `_trab/zack/`)
1. Vídeo: baixar do Drive do dono (id 1KslH6Bk6ZPlN7ikvJEjFWj9Wd1A9n9DT) para `_videos/zack/stitches.mp4`.
2. Frames: `mkdir -p _trab/frames/zack_stitches && ffmpeg -i _videos/zack/stitches.mp4 -start_number 0 -q:v 2 _trab/frames/zack_stitches/%05d.jpg` (930 frames).
3. Ambiente: venv do Blender como no samurai, mais `/tmp/blend/bin/pip install scipy`. Áudio: `pip install demucs openai-whisper librosa`. O MakeHuman baixa sozinho em `_trab/mh/` no primeiro uso.
4. Câmera: os dados já estão no git (`stitches_camera.json`, `stitches_camera_ajuste.json`, `stitches_silhueta.json`). Para refazer a correção:
   - `python3 ferramentas/zack/regua.py`
   - `RESOLVE=1 SEM_AJUSTE=1 PELOS=0 ROUPA=0 /tmp/blend/bin/python ferramentas/zack/cena.py 0 0`
5. Render: `/tmp/blend/bin/python ferramentas/zack/cena.py 0 929 --res 540 --amostras 16 --saida _trab/zack/final`. Leva ~4 h; um teste rápido é `--frames 0,470,900 --res 270 --amostras 12`.
6. Composição: `python3 ferramentas/zack/compoe.py _trab/zack/final _trab/zack/comp`.
7. Vídeo e lado a lado: veja `ferramentas/zack/video.sh`.

## 5. Próximos passos

- Mostrar ao dono o antes e o depois da pele e esperar a aprovação.
- Com o vídeo original em `_videos/`, extrair os frames (passo 2) e montar o lado a lado de cada frame de teste.
- Ler a avaliação do dono sobre o lado a lado v4.1 e ajustar o que ele apontar (candidatos: vala do plano 2 mais suave, luz noturna na roupa e no cabelo).
- Se o dono quiser os personagens mais integrados à luz da noite, testar um tom leve da cena só na roupa e no cabelo (o rosto continua branco).
- Zack: terminar o render, compor, montar `entrega/zack/stitches_recriacao.mp4` e o lado a lado (áudio do original) e enviar ao dono.
- Zack: ler a avaliação do dono e atacar as diferenças listadas na seção 2.

### Zack stitches: entrega de 15 s (14/12)
- Entregue: `entrega/zack/stitches_lado_a_lado.mp4` e `stitches_recriacao.mp4`, com os frames 0–449 (540 px, 16 amostras, áudio original). Aguardando a avaliação do dono.
- Renders em `_trab/zack/final` e composição em `_trab/zack/comp`, frames 0–449.
- Os frames 0–125 usam as alças novas; os frames 298–449 usam a inflamação nova (ferida.py: incha suave(300,345), gomos rosados com halo).
- Para o vídeo inteiro: `/tmp/blend/bin/python ferramentas/zack/cena.py 450 929 --res 540 --amostras 16 --saida _trab/zack/final` (~3 h). Depois, `compoe.py ... 450 929` e `video.sh _trab/zack/comp` (31 s).
- Diferenças que ainda restam:
  - alças do fio mais brancas e grossas que no original;
  - pelos por cima dos gomos (no original os gomos não têm pelo);
  - gomos um pouco mais claros e uniformes.

### Render na placa de vídeo do PC do dono (pedido de 14/12)
- PC: PICHAUP-GJ8S4KT, com a pasta Kromo3D no Remote Control. Em 14/12 a pasta aparece, mas não é oferecida a sessões na nuvem.
- Causas prováveis:
  - app do Claude no Windows desatualizado;
  - pasta dentro de uma pasta oculta;
  - comandos de sessões na nuvem não permitidos no PC.
- Toda sessão nova faz o mesmo: chama `list_computer_folders`; se a pasta estiver em `folders` e online, chama `request_computer_folder`. O dono aprova a conexão em cada sessão.
- Depois de conectar, no PC:
  1. conferir a GPU (`nvidia-smi`), o Blender (5.x) e o repositório;
  2. no `cena.py`, ligar Cycles em GPU (OPTIX/CUDA) por variável de ambiente;
  3. trazer `_trab/frames` e `_videos` (estão fora do git).
