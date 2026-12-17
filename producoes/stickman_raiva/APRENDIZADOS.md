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

## Luta v2 (10 s, 17/12): depois da avaliação "A luta precisa de mais ação"
11. **Pose segurada e travessia em 1 frame** (Estudo E da Bíblia). O gráfico do punho virou degrau, igual ao da referência; na v1 era rampa.
12. **Corpo novo** (`corpo.py`): bacia e peito giram separados, pé preso no mundo, quadril adiantado, cabeça atrasada.
13. **Nota de 1 a 3 por golpe** (`GOLPES` em `luta2.py`) decide câmera lenta, trava, zoom, tremor, faíscas e luz. Para mudar o peso de um golpe, mude só a nota.
14. **Fogo volumétrico do Eevee** com ruído que sobe, queimando só atrás do boneco. Muito melhor que chama em malha.
15. **Soco de zoom na lente com desfoque de movimento** já dá o desfoque radial, sem efeito extra.
16. **Esfera sobrando:** peça criada e nunca animada fica no centro da cena com raio 1. O dono viu num rascunho ("Que bola é essa?"). Criar só o número exato de peças.
17. **Tempos:** montagem ~3 min; 300 frames em 1080x1920 com 40 amostras em ~13 min.
18. **Ainda fraco:** perna do valentão cruza perto da câmera nos frames 205 a 211; no tornado, um dos valentões tampa o menino por alguns frames.

## Vídeo inteiro (44 a 48 s, 17/12)
19. **Coreografia em tempos da música, não em frames.** `h(n)` dá o frame do tempo n. Trocar de música é trocar dois números (`MUS` em `roteiro3.py`), e tudo se reajusta.
20. **Render em trechos que começam em corte.** Cada processo só anima o seu pedaço: cabe na memória, roda em paralelo e nada pula na emenda, porque a emenda é um corte.
21. **Sorteio próprio por efeito** (semente = frame do golpe). Sem isso, cada trecho sortearia faíscas e pedras diferentes.
22. **Teletransporte** = duas chaves quase no mesmo instante, com desfoque desligado nesses 2 frames e o cachecol transportado junto.
23. **Balão de fala preso à câmera, a 11 cm da lente:** nada passa na frente e o tamanho não muda com o zoom.
24. **Inimigo caído atrapalha o plano seguinte.** Antes de cada plano novo, tirar os corpos do caminho da câmera.
25. **Drama vem da altura da câmera:** a vítima vista do olho do agressor, o agressor visto do chão. No final, os mesmos dois enquadramentos trocam de dono.
26. **Conferir com prévia do vídeo inteiro a 34%** (22 min) antes do render final: mostra corpo na frente da lente, pedra gigante e brasa borrada que os frames soltos não mostravam.
27. **Vídeo 1 entregue (17/12/2026).** Royalty: 1430 frames, 47,67 s, −9,0 LUFS. TODO TERMINÓ: 1337 frames, 44,57 s, −10,7 LUFS. Render final de cerca de 30 min por versão, com 3 trechos em paralelo. O Blender avisou "Error: Shadow..." em alguns trechos da luta; nos 24 frames vizinhos olhados (505–516 e 608–619, royalty) não há falha visível. Ponto conhecido: no chute para o alto (royalty, frames 1040–1056) o céu perto do horizonte vira uma faixa lilás lisa.
