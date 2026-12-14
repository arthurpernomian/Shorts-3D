# Estado do projeto: passagem de sessão

**Leia este arquivo logo depois do `CLAUDE.md` e da Bíblia, antes de qualquer trabalho.** Ele é reescrito no fim de cada sessão e diz onde o projeto parou, o que foi decidido e como continuar sem perder qualidade.

Última atualização: 14/12/2026 · branch `claude/cool-cray-m6w62s` · último trabalho: pele dos personagens no padrão aprovado (v4.1) e Bíblia 2.3.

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

## 2. Situação atual

**Samurai 15 s (recriação do Rick Clips): v4 entregue. Avaliação do dono: "quase perfeito". Depois: "os bonecos ainda não estão no padrão: muito simples, sem textura, sem contorno".**
- v4.1 (14/12): pele das imagens aprovadas aplicada e conferida em 7 frames de teste (12, 80, 170, 230, 320, 390, 420), com o antes e o depois enviados ao dono. Vídeo inteiro renderizado (469 frames, plano 2 com vala, bomba e chão corrigidos) e entregue: `entrega/samurai15/samurai15_v4.1.mp4` e `samurai15_v4.1_lado_a_lado.mp4` (939 frames, 31,3 s: áudio do original, depois o da recriação). O original foi baixado do Drive do dono (id 12jDPjIFffBaw8vDWRnV7inZXqFvRFmYz). Avaliação do dono (14/12): "A perna dos bonecos está torta. Quero pernas retas. Nos próximos prompts a cabeça deles deve ser menor e o tronco um pouco maior. Pontos que faltaram, mas não quero que você refaça o vídeo. Usou a imagem da bomba na última cena e não o modelo 3D." **O samurai fica como está**; o dono passou para a recriação de um vídeo do Zack D Films.
- Entregues: `entrega/samurai15/samurai15_v4.mp4` e `samurai15_v4_lado_a_lado.mp4` (fora do git; o dono já recebeu os dois).
- Diferenças que ainda restam, a atacar se o dono pedir ajustes:
  1. Céu com nuvens mais fortes que as do original (o original é azul-acinzentado, suave).
  2. Vale de luzes ao fundo do voo (plano 3): faixa clara em vez de cintilado esparso subindo até as montanhas.
  3. Adereços da tenda mais simples que os do original (armadura, biombo, braseiros).
  4. Áudio da recriação só tem música e efeitos: a narração precisaria de TTS pago (pedir permissão antes).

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

## 5. Próximos passos

- Mostrar ao dono o antes e o depois da pele e esperar a aprovação.
- Com o vídeo original em `_videos/`, extrair os frames (passo 2) e montar o lado a lado de cada frame de teste.
- Ler a avaliação do dono sobre o lado a lado v4.1 e ajustar o que ele apontar (candidatos: vala do plano 2 mais suave, luz noturna na roupa e no cabelo).
- Se o dono quiser os personagens mais integrados à luz da noite, testar um tom leve da cena só na roupa e no cabelo (o rosto continua branco).
- Próxima recriação: aplicar o Estudo D desde o início (levantamento → `METODO.md` → câmera → prova de um plano → vídeo inteiro).
