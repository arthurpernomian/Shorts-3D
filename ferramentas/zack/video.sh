#!/bin/bash
# Monta a recriação e o lado a lado (original | recriação) com o áudio do original.
# Uso: bash ferramentas/zack/video.sh [PASTA_COMP] [SEGUNDOS]
set -e
C=${1:-_trab/zack/comp}
T=${2:-31}
mkdir -p entrega/zack
ffmpeg -y -loglevel error -framerate 30000/1001 -start_number 0 -i $C/%05d.jpg -i _videos/zack/stitches.mp4 \
  -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t $T entrega/zack/stitches_recriacao.mp4
ffmpeg -y -loglevel error -i _videos/zack/stitches.mp4 -i entrega/zack/stitches_recriacao.mp4 -filter_complex \
  "[0:v]scale=540:960,drawtext=text='ORIGINAL':x=16:y=16:fontsize=34:fontcolor=yellow:box=1:boxcolor=black@0.5[a];\
   [1:v]scale=540:960,drawtext=text='RECRIACAO':x=16:y=16:fontsize=34:fontcolor=yellow:box=1:boxcolor=black@0.5[b];[a][b]hstack" \
  -map 0:a -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -t $T entrega/zack/stitches_lado_a_lado.mp4
ls -la entrega/zack
