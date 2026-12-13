#!/bin/bash
# Monta a recriação v3 e o lado a lado com o original (2 passadas: áudio do original, depois áudio da recriação).
set -e
cd "$(dirname "$0")/../.."
F=_trab/v3/frames; S=entrega/samurai15; M=_trab/v3/montagem; mkdir -p $S $M
ffmpeg -y -v error -framerate 30 -i $F/%05d.jpg -i _trab/audio/recriacao/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $S/samurai15_v3_2.mp4
FT=assets/fontes/Nunito-Black.ttf
V="[0:v]trim=end_frame=469,setpts=PTS-STARTPTS,scale=540:960,drawtext=fontfile=$FT:text='ORIGINAL':x=20:y=20:fontsize=34:fontcolor=white:borderw=3[a];[1:v]scale=540:960,drawtext=fontfile=$FT:text='RECRIACAO v3.2':x=20:y=20:fontsize=34:fontcolor=white:borderw=3[b];[a][b]hstack[v]"
ffmpeg -y -v error -i _videos/rick_samurai_thunder.mp4 -framerate 30 -i $F/%05d.jpg -filter_complex "$V" -map '[v]' -map 0:a -t 15.633 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $M/passo1.mp4
ffmpeg -y -v error -i _videos/rick_samurai_thunder.mp4 -framerate 30 -i $F/%05d.jpg -i _trab/audio/recriacao/mix.wav -filter_complex "$V" -map '[v]' -map 2:a -t 15.633 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $M/passo2.mp4
printf "file 'passo1.mp4'\nfile 'passo2.mp4'\n" > $M/lista.txt
ffmpeg -y -v error -i $M/passo1.mp4 -i $M/passo2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k $S/samurai15_v3_2_lado_a_lado.mp4
ls -la $S/samurai15_v3*.mp4
