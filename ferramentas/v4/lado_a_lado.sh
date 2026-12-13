#!/bin/bash
# Monta a recriação v4 e o lado a lado com o original (2 passadas: áudio do original, depois áudio da recriação).
# Uso: ferramentas/v4/lado_a_lado.sh [ULTIMO_FRAME] [ROTULO]   (padrão: 468, "RECRIACAO v4")
set -e
cd "$(dirname "$0")/../.."
N=${1:-468}; ROT=${2:-RECRIACAO v4}; NOME=$(echo "$ROT" | tr 'A-Z ' 'a-z_' | sed 's/recriacao_//')
F=_trab/v4/frames; S=entrega/samurai15; M=_trab/v4/montagem; mkdir -p $S $M
QF=$((N + 1)); T=$(python3 -c "print(round($QF/30, 3))")
ffmpeg -y -v error -framerate 30 -i $F/%05d.jpg -i _trab/audio/recriacao/mix.wav -map 0:v -map 1:a -frames:v $QF -t $T \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k $S/samurai15_$NOME.mp4
FT=assets/fontes/Nunito-Black.ttf
V="[0:v]trim=end_frame=$QF,setpts=PTS-STARTPTS,scale=540:960,drawtext=fontfile=$FT:text='ORIGINAL':x=20:y=20:fontsize=34:fontcolor=white:borderw=3[a];[1:v]trim=end_frame=$QF,setpts=PTS-STARTPTS,scale=540:960,drawtext=fontfile=$FT:text='$ROT':x=20:y=20:fontsize=34:fontcolor=white:borderw=3[b];[a][b]hstack[v]"
ffmpeg -y -v error -i _videos/rick_samurai_thunder.mp4 -framerate 30 -i $F/%05d.jpg -filter_complex "$V" -map '[v]' -map 0:a -t $T -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $M/passo1.mp4
ffmpeg -y -v error -i _videos/rick_samurai_thunder.mp4 -framerate 30 -i $F/%05d.jpg -i _trab/audio/recriacao/mix.wav -filter_complex "$V" -map '[v]' -map 2:a -t $T -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $M/passo2.mp4
ffmpeg -y -v error -i $M/passo1.mp4 -i $M/passo2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $S/samurai15_${NOME}_lado_a_lado.mp4
ls -la $S/samurai15_${NOME}*.mp4
