#!/bin/bash
# Uso: [ROTULO=v2] [AUDIO=0|1] lado_a_lado.sh original.mp4 recriacao.mp4 saida.mp4  (AUDIO=1: som da recriação; 0: som do original)
ORIG="$1"; NOVO="$2"; OUT="$3"; F=/home/user/Shorts-3D/assets/fontes/Nunito-Black.ttf
ffmpeg -v error -y -i "$ORIG" -i "$NOVO" -filter_complex "\
[0:v]fps=30,scale=540:960,setsar=1,drawtext=fontfile=$F:text='ORIGINAL (Zack D Films)':x=(w-tw)/2:y=24:fontsize=30:fontcolor=white:borderw=4:bordercolor=black[a];\
[1:v]fps=30,scale=540:960,setsar=1,drawtext=fontfile=$F:text='RECRIACAO '"${ROTULO:-v1}":x=(w-tw)/2:y=24:fontsize=30:fontcolor=yellow:borderw=4:bordercolor=black[b];\
[a][b]hstack=inputs=2,drawtext=fontfile=$F:text='%{pts\:hms}':x=(w-tw)/2:y=h-50:fontsize=28:fontcolor=white:borderw=3:bordercolor=black[v]" \
-map "[v]" -map ${AUDIO:-1}:a -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "$OUT"
