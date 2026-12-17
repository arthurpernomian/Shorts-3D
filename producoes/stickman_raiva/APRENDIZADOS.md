# Stickman com barra de raiva: aprendizados

1. **Dois relógios.** O tempo da ação corre separado do tempo do vídeo (`RITMO` em `luta.py`). Speed ramping e hit stop saem de uma tabela só, e valem para bonecos, pano e objetos ao mesmo tempo. Câmera, tremor e letreiro seguem o tempo do vídeo.
2. **Música em grade de frames.** Com 100 BPM a 30 fps, a batida tem 18 frames exatos. Cada golpe é marcado na batida, sem arredondar.
3. **O golpe precisa sair do lado da câmera.** Se o braço que bate está do lado oposto, a cabeça do adversário esconde o punho. `espelho()` troca o lado da pose.
4. **Corpo reto no soco.** Inclinar demais o tronco junta as duas cabeças e some com o punho.
5. **Nada solto entre a câmera e a luta.** `atrapalha()` tira as pedras e mantém no chão os livros que passariam na frente.
6. **Desfoque de movimento no corte de câmera** mistura os dois planos: ele é desligado nos frames 287 e 288.
7. **Aura:** transparente na borda parece energia; com borda dura parece pétala ou saia.
8. **Tempos neste PC (RTX 5060 Ti, Eevee):** montagem ~20 s; ~1,5 s por frame a 720 px com 48 amostras.
9. **Render final da prova:** 1080x1920 com 48 amostras levou 338 s para 162 frames, com a placa livre. O Eevee avisou "Shadow buffer full" perto dos frames 294 a 298 (muitos objetos com sombra); nada visível na folha de conferência, mas no vídeo inteiro convém tirar a sombra das pedras pequenas e das brasas.
10. **Áudio conferido só por medição** (volume, pico e posição dos eventos na onda). O timbre do phonk depende do ouvido do dono.
