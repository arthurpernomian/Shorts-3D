#!/bin/bash
# Vídeo 1 inteiro. Rodar na raiz do projeto, no Git Bash.
# MUSICA=royalty|todo  ESCALA=100  AMOSTRAS=40  PARALELO=3  SO_MONTAR=1 (reaproveita o render)  SAIDA=pasta do render
# Não apaga nada: frames antigos são sobrescritos.
# As músicas ficam fora do git, em _videos/stickman/ (cópias do Drive, pasta Canais/Shorts Histórias 3D).
set -e
export MUSICA=${MUSICA:-royalty} ESCALA=${ESCALA:-100} AMOSTRAS=${AMOSTRAS:-40}
BL="/c/Program Files/Blender Foundation/Blender 5.3"; PY="$BL/5.3/python/bin/python.exe"; T=_trab/stickman
export SAIDA=${SAIDA:-$T/luta3_$MUSICA}; mkdir -p entrega/stickman $T/som "$SAIDA"
if [ -z "$SO_MONTAR" ]; then
  # sonda de 1 frame: grava o JSON com os cortes
  "$BL/blender.exe" -b --factory-startup -P ferramentas/stickman/luta3.py -- --frames 450 --escala 10 --amostras 1 --saida $T/sonda 2>&1 | grep -E "Traceback|Error:" | grep -v Shadow || true
  "$PY" ferramentas/stickman/efeitos3.py trechos $T/luta3_$MUSICA.json | tr -d '\r' > $T/trechos_$MUSICA.txt
  xargs -P ${PARALELO:-3} -L 1 bash ferramentas/stickman/trecho3.sh < $T/trechos_$MUSICA.txt
fi
"$PY" ferramentas/stickman/efeitos3.py montar $T/luta3_$MUSICA.json "$SAIDA"
