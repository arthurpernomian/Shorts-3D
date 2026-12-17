#!/bin/bash
# Prova de 5,4 s: música, render, impact frames e montagem. Rodar na raiz do projeto, no Git Bash.
# SO_MONTAR=1 reaproveita o render que já está em _trab/stickman/luta.
set -e
BL="/c/Program Files/Blender Foundation/Blender 5.3"; T=_trab/stickman; S=entrega/stickman; mkdir -p $S
"$BL/5.3/python/bin/python.exe" ferramentas/stickman/musica.py $T/som
rm -rf $T/final; mkdir -p $T/final
if [ -z "$SO_MONTAR" ]; then
  rm -rf $T/luta
  "$BL/blender.exe" -b --factory-startup -P ferramentas/stickman/luta.py -- --escala ${ESCALA:-100} --amostras ${AMOSTRAS:-48} 2>&1 | grep -E "Error|line [0-9]|MONTAGEM|FIM"
fi
cp $T/luta/*.png $T/final/
# impact frames: um frame em negativo no raio (vermelho) e no golpe final (branco)
ffmpeg -v error -y -i $T/luta/00289.png -vf "hue=s=0,negate,eq=contrast=2.6:brightness=-.12,format=rgb24,colorchannelmixer=rr=1:gg=.10:bb=.12,format=rgba" $T/final/00289.png
ffmpeg -v error -y -i $T/luta/00379.png -vf "hue=s=0,negate,eq=contrast=2.8:brightness=-.12,format=rgba" $T/final/00379.png
# trecho da música a partir do frame 240 (8 s), com os efeitos
ffmpeg -v error -y -framerate 30 -start_number 240 -i $T/final/%05d.png -ss 8 -t 5.4 -i $T/som/phonk_video.wav -i $T/som/efeitos_prova.wav \
  -filter_complex "[1]volume=0.85[m];[2]volume=0.75[e];[m][e]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.80:level=false,afade=t=out:st=5.15:d=0.25[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -t 5.4 -movflags +faststart $S/03_prova_luta.mp4
for f in phonk_video phonk_completo; do ffmpeg -v error -y -i $T/som/$f.wav -b:a 320k $S/$f.mp3; done
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,nb_frames -of compact $S/03_prova_luta.mp4
ffmpeg -hide_banner -i $S/03_prova_luta.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +(I|Peak):"
