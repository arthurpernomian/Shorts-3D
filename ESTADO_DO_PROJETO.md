# Estado do projeto: passagem de sessão

**Leia este arquivo logo depois do `CLAUDE.md` e da Bíblia, antes de qualquer trabalho.** Ele é reescrito no fim de cada sessão e diz onde o projeto parou, o que foi decidido e como continuar sem perder qualidade.

Última atualização: 13/12/2026 · branch `claude/cool-cray-m6w62s` · último trabalho: recriação do samurai v4 e Bíblia 2.2.

---

## 1. Decisões em vigor (não reabrir sem pedido do dono)

| Decisão | Motivo | Onde está |
|---|---|---|
| Recriações seguem o método do **Estudo D da Bíblia**: o método é escolhido por mim a partir do levantamento, registrado em `producoes/<projeto>/METODO.md`, com a câmera medida primeiro e prova de um plano antes do vídeo inteiro | O dono não precisa saber o método; as versões v1–v3 falharam por método errado | Bíblia, Estudo D; `CLAUDE.md`, regra 8 |
| Samurai: **Blender com câmera 3D resolvida no original + personagens lisos 2D (skia) nas trilhas medidas** | Única combinação que reproduz o afastamento da câmera, o sulco da bomba e as expressões | `ferramentas/v4/`, `producoes/samurai15/APRENDIZADOS.md` |
| **Sem vídeo por IA** (Kling, Veo, Runway) e **sem gastar créditos** sem permissão explícita | Pedido do dono: gasta créditos e os personagens deformam | `CLAUDE.md`, regra 7 |
| Imagens no padrão aprovado: o dono gera no ChatGPT a partir dos meus prompts | Regra do dono | `CLAUDE.md`, regra 7; `producoes/samurai15/PROMPTS_CHATGPT*.md` |
| Personagens com **design próprio** no estilo do canal (rosto branco, contorno preto): herói de laranja com faixa vermelha, capitão de azul com chapéu largo | Não copiar personagens de terceiros | `ferramentas/v4/boneco.py` (`ELENCO`) |
| Vocabulário: sempre "frame" e "frame a frame" | Regra do dono | `CLAUDE.md`, regra 1 |

## 2. Situação atual

**Samurai 15 s (recriação do Rick Clips): v4 entregue. Avaliação do dono: "quase perfeito".**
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
3. **Ambiente:** o Python do sistema precisa de `skia-python opencv-python-headless numpy scipy pillow`. O Blender roda como módulo num venv próprio:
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

## 5. Próximos passos

- Esperar o retorno do dono sobre a v4 e corrigir a partir dos frames que ele apontar.
- Próxima recriação: aplicar o Estudo D desde o início (levantamento → `METODO.md` → câmera → prova de um plano → vídeo inteiro).
