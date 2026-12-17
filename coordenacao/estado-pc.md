# Estado do lado PC

Atualizado em 17/12/2026, na segunda sessão SHORTS 3D · PC. Nada foi instalado e nenhum crédito foi gasto.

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
| `_videos/`, `_trab/`, `entrega/` | aqui só têm o stickman. Os renders e entregas antigos dos outros projetos ficaram na nuvem |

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

## Fazendo: stickman com barra de raiva (prioridade do dono)

**Ler primeiro:** `producoes/stickman_raiva/PROMPT_3D.md` (decisões e linha do tempo) e `APRENDIZADOS.md` (mesma pasta).

### Avaliação mais recente do dono (17/12, com as palavras dele)
- Sobre a luta v2: "Gostei, mas o vídeo está muito curto".
- Sobre o vídeo inteiro (05): "A música já precisa aparecer no começo do vídeo. Parece que tem um fade in dela. Quero testar com outro phonk também. Revenge 4.0 super slowed".
- "Precisa no primeiro segundo aparecer a fala do personagem. Em cima o valentão tem que ter alguma legenda já na começo do vídeo."
- Depois: "Termine suas tarefas e mude de sessão".

### O que foi entregue
**Versão que vale agora: `entrega/stickman/07_video_revenge_com_musica.mp4`** (também `_so_efeitos` e `07_celular_revenge.mp4`). É a 06 com a abertura corrigida: a barra de raiva aparece inteira, abaixo do balão (frames 0 a 61). Dos frames 62 em diante, imagem e som são idênticos aos da 06. 44,53 s. **Avaliação do dono (17/12): "Aprovado".** O vídeo 1 está fechado; ele não disse se já postou. Render em `_trab/stickman/luta3_revenge_07`.

Entrega anterior:
`entrega/stickman/06_video_<musica>_com_musica.mp4` e `_so_efeitos.mp4`, para `royalty`, `todo` e `revenge`. **O dono escolheu a REVENGE 4.0 em 17/12: "Pode ficar com a Revenge".** Versão da época: `06_video_revenge_com_musica.mp4`. Ele não pediu mudança na imagem nem disse que já postou.
Conferidos: 1080x1920, 30 fps. Royalty 47,67 s e −8,5 LUFS; TODO TERMINÓ 44,57 s; REVENGE 44,53 s e −9,9 LUFS. REVENGE vista em 1 a cada 8 frames; nas outras, só a abertura mudou. Cópias leves para celular: `06_celular_<musica>.mp4`.

### Decisões em vigor
| Decisão | Onde está aplicada |
|---|---|
| Vídeo de 30 a 50 s | `roteiro3.py` |
| Fala do valentão em balão, no alto, já no frame 0 ("ME DÁ A MOCHILA!") | `FALAS` em `roteiro3.py` |
| Música cheia desde o frame 0, sem fade in | `trilha()` e `ABRE` em `efeitos3.py` |
| Menino pede desculpas e o valentão manda ajoelhar | `FALAS` e roteiros em `roteiro3.py` |
| Música: **REVENGE 4.0 Super Slowed** (Royalty Funk e TODO TERMINÓ ficam de reserva) | `MUS` em `roteiro3.py` |
| Não gastar créditos (voz real só com o ok do dono); não publicar nada | regra 7 do `CLAUDE.md` |

### Como retomar (fora do git: `_videos/`, `_trab/`, `entrega/`; todos estão neste PC)
- **Músicas:** em `_videos/stickman/`. Se sumirem, copiar de `G:\Meu Drive\Canais\Shorts Histórias 3D\Músicas` como `royalty_funk.mp4`, `todo_termino.mp4` e `revenge.mp4`.
- **Vídeo inteiro:** no Git Bash, na raiz, `MUSICA=revenge PARALELO=3 bash ferramentas/stickman/video3.sh` (cerca de 30 min por música).
- **Só refazer um trecho:** `MUSICA=todo ESCALA=100 AMOSTRAS=40 SAIDA=_trab/stickman/luta3_todo bash ferramentas/stickman/trecho3.sh 0 61`. Início e fim têm de ser um par de `_trab/stickman/trechos_todo.txt`.
- **Só remontar som e vídeo:** `SO_MONTAR=1 PREFIXO=entrega/stickman/07 MUSICA=revenge SAIDA=_trab/stickman/luta3_revenge_07 bash ferramentas/stickman/video3.sh` (cerca de 2 min).
- **Mudou fala, golpe ou tempo:** o JSON `_trab/stickman/luta3_<musica>.json` precisa ser regravado antes de remontar. Basta renderizar 1 frame com `luta3.py`.
- **Git:** o PC não tem autor configurado. Passar `GIT_AUTHOR_NAME=Claude GIT_AUTHOR_EMAIL=noreply@anthropic.com` e os `GIT_COMMITTER_*` iguais só no comando.
- **Não editar `ferramentas/stickman/` com render em andamento**, e não fechar Blender que a sessão não abriu.

### O que ainda falta ou pode melhorar
- Som conferido só por medição; nunca ouvido. Na TODO TERMINÓ há uma pausa de meio segundo aos 8,5 s do vídeo, que é da própria música.
- Na royalty e na TODO, o balão ainda cobre a barra entre os frames 8 e 20. Corrigido no código e na REVENGE (07).
- Na royalty e na TODO, no chute para o alto (frames 1040–1056 e 970–978), o céu vira uma faixa lilás lisa. Já corrigido no código; só aparece se esse trecho for renderizado de novo (a REVENGE já saiu corrigida).

### Postagem automática (pedido do dono em 17/12)
- "Quero automatizar com o tiktok também" e "Sim, use o Buffer". Programa e passo a passo em `ferramentas/postagem/` (`postar_buffer.py`, `GUIA_BUFFER.md`); pacote do vídeo 1 em `producoes/stickman_raiva/postagens/video1.json`.
- Chave guardada neste PC, cifrada (vence em até 30 dias se o dono deixou o prazo padrão). Testada com envio de verdade.
- **Vídeo 1 agendado para 17/12/2026, 18:00, no TikTok @o_kubo11** ("Hoje as 18:00"). Conferir com `python ferramentas/postagem/postar_buffer.py producoes/stickman_raiva/postagens/video1.json --situacao`. Ver também se a REVENGE não foi silenciada.
- **O TikTok do KuBo vira o do stickman:** o dono vai trocar o nome da conta ("eu vou renomear a conta. Em vez de KuBo trocar o nome"). Depois da troca, usar `--canais` para ver o nome novo e pô-lo nos próximos pacotes.
- Texto do vídeo 1 trocado pelo de SEO, com ok do dono. Pesquisa e receita em `producoes/stickman_raiva/SEO.md`; fazer a mesma pesquisa para cada vídeo.
- O conector **Buffer** do Claude também funciona nesta conta (editar, apagar e listar posts), sem precisar da chave. O programa continua útil pela trava de aprovação e pelo envio do arquivo.
- YouTube não está conectado no Buffer; textos guardados em `para_depois`, no pacote.

### Próximos passos, em ordem
1. Vídeo 1 aprovado na versão 07: não mexer sem pedido do dono.
2. Perguntar o que vem agora: segundo vídeo em 3D ou a versão 2D.
3. Se for a 2D: versão 2D da mesma história (fim do `PROMPT_3D.md`).

## Outros trabalhos, parados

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
