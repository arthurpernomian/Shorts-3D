#!/bin/bash
# Renderiza um trecho (início fim). Chamado por video3.sh, que define MUSICA, ESCALA, AMOSTRAS e SAIDA.
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P ferramentas/stickman/luta3.py -- --inicio $1 --fim $2 --escala $ESCALA --amostras $AMOSTRAS --saida "$SAIDA" 2>&1 | grep -E "^MONTAGEM|^FIM|Traceback|Error:" | grep -v Shadow
exit 0
