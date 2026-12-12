# Próxima sessão — retomar sem perder nada

Atualizado em 2026-12-12. Leia isto **depois** do `CLAUDE.md`, de `cerebro/CANAL.md`, de `cerebro/IDENTIDADES.md` e das 10 decisões mais recentes de `cerebro/DECISOES.md`.

## Regras do dono que não podem ser quebradas
1. Escrever sempre **"frame a frame"** e **"frame"**, nunca "quadro a quadro". Vale no chat, nos arquivos e nos commits.
2. **Nada de geração paga** (imagem, vídeo, voz) sem um "pode gerar" explícito. As imagens são geradas pelo dono no ChatGPT a partir dos prompts que eu escrevo. Nada de OpenArt nem de imagem-para-vídeo: a animação é feita por código.
3. **Padrão de imagem aprovado**: o das imagens do ChatGPT (`entrega/pelotao/chatgpt/`, `entrega/cachorro_quente/chatgpt/`). A qualidade só pode subir.
4. **Recriar uma referência** = copiar dela, frame a frame, o ângulo e o movimento de câmera, o movimento dos personagens, as expressões e o tempo de cortes e dissolves, **com as nossas imagens** (ver a decisão de 2026-12-12 em `DECISOES.md`). Movimento sem easing inventado, seguindo a curva medida.
5. Não sobrescrever identidades que já existem: as novas são criadas à parte.
6. Vídeos ficam no Drive (pasta "Shorts Histórias 3D") e em `entrega/*/videos/` local, nunca no git.
7. Testes curtos (5 s, 15 s) e lado a lado com o original antes do vídeo inteiro.
8. Commit e push no branch de trabalho depois de cada mudança.
9. Voz: Jarnathan expressivo (voice_id `c6SfcYrb2t09NHXiT80T`, eleven_v4, stability 0.35, similarity 0.8, style 0.55, speaker boost). A conta já está ligada pelo proxy em `api.elevenlabs.io`.
10. O nome do canal **não** muda (o dono cancelou a troca para "TTC").

## Onde paramos
- **Aguardando o veredito do dono** sobre `entrega/cachorro_quente/videos/rick15_lado_a_lado.mp4`: 15 s do Rick "spike effect" recriados com as imagens do cachorro-quente.
  - Se aprovar: aplicar o mesmo método ao vídeo inteiro escolhido pelo dono.
  - Se reprovar: ver o que ele aponta e corrigir no `ferramentas/rick15.py`.
- **Prompts R00–R15** (`entrega/cachorro_quente/PROMPTS_RICK.md`), roteiro de 58 s: o dono ainda não gerou as imagens. Depois da correção de 2026-12-12 ("use as imagens que você já tem"), confirme com ele se esses prompts ainda valem.
- **Identidades novas** (rascunho, os nomes são provisórios e o dono escolhe): "Historinha com Porquê" (conteúdo) e "Boneco no Mundo de Brinquedo" (visual).
- Já entregue: o pelotão (5 s exatos do Zack, com rifles medidos) e o teste de 5 s do cachorro-quente no molde do Zack, que foi rejeitado.

## Arquivos-chave
| O quê | Onde |
|---|---|
| Recriação de 15 s do Rick | `ferramentas/rick15.py` (render), `rick15_medir.py` (medidas), `rick15_prep.py` (SAM + LaMa) |
| Medidas do Rick f0–449 | `cerebro/desmontagens/dados/rick15/medidas.json`, `carro.json` |
| Medidas frame a frame de 4 vídeos | `cerebro/desmontagens/dados/frame_a_frame/` (`*_tudo.json`, `*_camadas.json`, `*_trocas.json`, `*_shots.json`) |
| Relatórios HTML | `cerebro/desmontagens/relatorio_*/RELATORIO.html` |
| Voz do cachorro-quente (7 frases) | `entrega/cachorro_quente/narracao/f01..f07.mp3` + `.stt.json` |
| Imagens do cachorro-quente | `entrega/cachorro_quente/chatgpt/H00..H15.png` |
| Pelotão exato | `ferramentas/exato_5s.py`, `entrega/pelotao/` |

## Como refazer o ambiente (a máquina é nova a cada sessão)
```bash
# 1) pacotes do sistema (MediaPipe precisa de EGL)
apt-get install -y libegl1 libgles2 libgl1
# 2) Python
python3 -m venv $SCRATCH/venv && $SCRATCH/venv/bin/pip install mediapipe==1.4.0 opencv-contrib-python numpy pillow matplotlib onnxruntime torch transformers
# 3) modelos
mkdir -p $SCRATCH/modelos $SCRATCH/lama
curl -L -o $SCRATCH/modelos/pose_heavy.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task
curl -L -o $SCRATCH/modelos/face.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
curl -L -o $SCRATCH/lama/lama_fp32.onnx https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx
# SAM (facebook/sam-vit-large) baixa sozinho pelo transformers na primeira execução
```
- `$SCRATCH` é a pasta de rascunho da sessão. O caminho do LaMa está fixo em `ferramentas/acoes.py` (variável `LAMA`): atualize-o para o novo `$SCRATCH`.
- **Vídeos de referência** (`_videos/*.mp4`): baixar do Drive, pasta "Shorts Histórias 3D", com o conector do Google Drive.
- **Frames**: `mkdir -p _trab/frames/<video> && ffmpeg -i _videos/<video>.mp4 -q:v 2 _trab/frames/<video>/%05d.jpg`.
- **Imagens sem rosto e fundos limpos** (`_trab/rick15/*`): rodar `python ferramentas/rick15_prep.py` (~4 min).
- **Biblioteca de som** (`_trab/biblioteca/`): os links estão em `cerebro/desmontagens/dados/catalogo_mixkit.json` e o guia em `cerebro/BIBLIOTECA_SOM.md`. O `rick15.py` usa a trilha `musica/1081.mp3` e o `exato_5s.py` usa `sfx/1700.mp3` e `sfx/2495.mp3`.
- **Fonte**: `assets/fontes/Nunito-Black.ttf` (no git).
