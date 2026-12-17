#!/bin/bash
# Vídeo 2 inteiro (Motivação x Constância). Rodar em qualquer pasta: bash ferramentas/stickman/video4.sh
# ESCALA=100 (1080x1920) ou 133.3333 (2K, 1440x2560)  AMOSTRAS=40  PREFIXO=entrega/stickman/09_motivacao_constancia  SO_MONTAR=1 (reaproveita o render)
cd "$(dirname "$0")/../.."; export ESCALA=${ESCALA:-100} AMOSTRAS=${AMOSTRAS:-40}; T=_trab/stickman; export O=$T/video4_$ESCALA; LT=$T/letras4_$ESCALA; PREFIXO=${PREFIXO:-entrega/stickman/09_motivacao_constancia}
BL="/c/Program Files/Blender Foundation/Blender 5.3"; export B="$BL/blender.exe"; mkdir -p $T/som entrega/stickman $O
if [ -z "$SO_MONTAR" ]; then
  # cada trecho começa em corte; 3 processos por vez
  printf "0 161\n162 286\n287 404\n405 529\n530 625\n626 750\n751 868\n869 1008\n1009 1148\n" | xargs -P 3 -L 1 bash -c '"$B" -b --factory-startup -P ferramentas/stickman/video4.py -- --inicio $0 --fim $1 --escala $ESCALA --amostras $AMOSTRAS --saida $O 2>&1 | grep -E "^MONT|^FIM|Error|line "'
fi
"$B" -b --factory-startup -P ferramentas/stickman/letreiros4.py -- $LT --escala $ESCALA 2>&1 | grep -E "LETR|Error|line "
"$BL/5.3/python/bin/python.exe" ferramentas/stickman/final4.py $O $LT $PREFIXO
# cópia em 1080p quando o render é maior
[ "$ESCALA" != 100 ] && ffmpeg -v error -y -i ${PREFIXO}_com_musica.mp4 -vf "scale=1080:1920:flags=lanczos" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart ${PREFIXO}_1080p.mp4
