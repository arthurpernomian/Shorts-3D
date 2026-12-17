# Estado do lado PC

Atualizado em 16/12/2026 pela primeira sessão SHORTS 3D · PC. Só conferência: nada foi instalado, renderizado nem gasto.

## O que este PC tem

| Item | Situação |
|---|---|
| Placa de vídeo | RTX 5060 Ti, 16 GB, driver 610.88 |
| Processador e memória | i5-12400F, 16 GB de RAM |
| Blender | 5.3, em `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (fora do PATH: chamar pelo caminho completo) |
| ffmpeg e ffprobe | 9.1, no PATH |
| Python | 3.12.10, **sem nenhuma biblioteca** além do pip. O Python de dentro do Blender tem numpy |
| Disco C: | 791 GB livres |
| Drive em G: | montado. A pasta `G:\Meu Drive\Canais\Shorts Histórias 3D` abre (leitura; gravação ainda não testada) |
| `_videos/`, `_trab/`, `entrega/` | não existem aqui. Os renders e entregas antigos ficaram na nuvem |

Originais que já estão no Drive, dentro dessa pasta (não precisa pedir ao dono):
- `Rick Clips/`: Why Samurai Feared The Flying Thunder, The Spike Effect, Why Astronauts Can't Flush in Space.
- `Zack D films/`: How Stitches Work e mais 3.

## O que falta para renderizar aqui

1. **Bibliotecas do Python:** numpy, opencv, scipy, pillow e skia-python. Falta o ok do usuário para instalar. As cenas também usam opencv e scipy de dentro do Blender, que roda Python 3.13 e não tem os dois: é preciso um ambiente que sirva para ele também.
2. **Scripts na placa de vídeo:** `ferramentas/zack/cena.py` (linha 534) e `ferramentas/v4/cena2.py` (linha 327) fixam `device = 'CPU'`. Conferir também as outras cenas do `v4`.
3. **Scripts no Windows:** os comandos do `ESTADO_DO_PROJETO.md` usam `/tmp/blend/bin/python`, que é da nuvem. Aqui é preciso adaptar a chamada e testar. O `cena.py` do Zack já aceita argumentos depois de `--`, como o Blender exige; as cenas do `v4` ainda não.
4. **Placa dividida:** em 16/12, às 9h57, outro projeto renderizava no Blender, com a placa em 100%. Antes de render longo, conferir com `nvidia-smi` e esperar a vez. Nunca fechar Blender que esta sessão não abriu.

## Feito
- Leitura dos documentos e conferência do PC.

## Fazendo
- **Stickman com barra de raiva** (prioridade do dono): luta v2 aprovada ("Gostei, mas o vídeo está muito curto"). Vídeo inteiro em `entrega/stickman/05_video_royalty_*.mp4` e `05_video_todo_*.mp4`, esperando a avaliação. Comando: `MUSICA=royalty bash ferramentas/stickman/video3.sh` (ou `MUSICA=todo`). O dono aceitou a TODO TERMINÓ Ultra Slowed e pediu o teste com a Royalty Funk (NCS). Detalhes em `producoes/stickman_raiva/`.

## Próximo (com o ok do usuário)
1. Instalar as bibliotecas num ambiente separado, só deste projeto.
2. Fazer os scripts rodarem no Windows com a placa de vídeo.
3. Copiar o original do Zack do Drive, extrair os frames, renderizar um frame de teste, comparar lado a lado com o original e medir o tempo por frame.
4. Depois disso, o que o usuário escolher: corrigir a sutura do Zack (fio contínuo) ou montar o cachorro-quente quando houver imagens aprovadas.

## Espero da NUVEM
- Pôr o **cachorro-quente** no `ESTADO_DO_PROJETO.md`: é o trabalho mais recente (14 e 15/12) e não aparece lá. Também falta a avaliação do dono sobre o Zack ("não ficou um movimento fluido"), que só está em `producoes/zack_stitches/APRENDIZADOS.md`.
- Pôr no Drive a `narracao_take2.mp3` do cachorro-quente, se ainda a tiver. Ela não está no repositório nem na pasta do projeto no Drive.

## Espero do usuário
- Ok para instalar as bibliotecas do Python.
- Dizer se já gerou no ChatGPT as imagens v2 do cachorro-quente (não estão no repositório nem na pasta do projeto no Drive).
- Dizer qual vem primeiro: Zack ou cachorro-quente.
