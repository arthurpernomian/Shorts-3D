#!/bin/bash
# Luta v2 (10 s): render, impact frames, efeitos e montagem. Rodar na raiz do projeto, no Git Bash.
# A música é comercial e fica fora do git: _videos/stickman/todo_termino.mp4 (Drive, Canais/Shorts Histórias 3D).
# SO_MONTAR=1 reaproveita o render pronto.
set -e
BL="/c/Program Files/Blender Foundation/Blender 5.3"; T=_trab/stickman; S=entrega/stickman; mkdir -p $S; rm -rf $T/final2; mkdir -p $T/final2
if [ -z "$SO_MONTAR" ]; then
  rm -rf $T/luta2
  "$BL/blender.exe" -b --factory-startup -P ferramentas/stickman/luta2.py -- --escala ${ESCALA:-100} --amostras ${AMOSTRAS:-40} 2>&1 | grep -E "^MONTAGEM|^FIM|Traceback|Error:" | grep -v Shadow
fi
"$BL/5.3/python/bin/python.exe" ferramentas/stickman/efeitos2.py $T/luta2.json $T/som/efeitos2.wav
cp $T/luta2/*.png $T/final2/
neg(){ ffmpeg -v error -y -i $T/luta2/$1.png -vf "hue=s=0,negate,eq=contrast=2.6:brightness=-.12,format=rgb24,colorchannelmixer=$2,format=rgba" $T/final2/$1.png; }
neg 00073 rr=1:gg=.10:bb=.12; neg 00171 rr=1:gg=1:bb=1; neg 00249 rr=1:gg=.10:bb=.12
A="[1]volume=0.80[m];[2]volume=0.62[e];[m][e]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.82:level=false,afade=t=out:st=9.7:d=0.3[a]"
V="-c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -t 10 -movflags +faststart"
ffmpeg -v error -y -framerate 30 -i $T/final2/%05d.png -ss 9.513 -t 10 -i _videos/stickman/todo_termino.mp4 -i $T/som/efeitos2.wav -filter_complex "$A" -map 0:v -map "[a]" $V $S/04_luta_com_musica.mp4
ffmpeg -v error -y -framerate 30 -i $T/final2/%05d.png -i $T/som/efeitos2.wav -map 0:v -map 1:a $V $S/04_luta_so_efeitos.mp4
for f in com_musica so_efeitos; do ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of compact $S/04_luta_$f.mp4; ffmpeg -hide_banner -i $S/04_luta_$f.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +(I|Peak):"; done
