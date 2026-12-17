#!/bin/bash
# Prova 08 inteira, na raiz do projeto: bash ferramentas/stickman/prova4.sh 08
mkdir -p _trab/stickman/som entrega/stickman; BL="/c/Program Files/Blender Foundation/Blender 5.3"; S=_trab/stickman/prova4
printf "0 65\n66 131\n132 206\n" | xargs -P 3 -L 1 bash -c '"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P ferramentas/stickman/prova4.py -- --inicio $0 --fim $1 --escala 100 --amostras 40 --saida _trab/stickman/prova4 2>&1 | grep -E "MONT|FIM|Error|line"'
"$BL/5.3/python/bin/python.exe" ferramentas/stickman/prova4_final.py $S entrega/stickman/${1:-08}_prova_takes.mp4
