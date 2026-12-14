# Método: recriação de "How Stitches Work" (Zack D Films)

Decidido em 14/12/2026, depois do levantamento frame a frame (`desmontagens/zack_stitches.md`), pela tabela D2 da Bíblia.

## Sinais medidos → caminho

| Sinal | Onde | Capacidade exigida | Caminho |
|---|---|---|---|
| Câmera que se desloca (aproximação física com paralaxe, escala 1 → 9,8 → 0,58) | plano inteiro | geometria real e câmera 3D com trajetória | **Blender, câmera dirigida pela escala, deslocamento e rolagem medidos frame a frame** |
| Deformação da superfície (corte que se fecha, bordas que incham, tecido que cresce) | 105–800 | malha deformável | corte modelado na malha da perna com chaves de forma por fase |
| Objetos 3D com sombra e contato (fio, alças, tesoura) | 0–200 | objetos 3D animados | fio como curva com espessura; alças animadas; tesoura modelada em código |
| Personagem 3D realista (perna, short, tênis, perna de trás) | 0–60 e 780–930 | modelo 3D com pele realista | **malha CC0 do MakeHuman** (base + alvo masculino musculoso), recortada da cintura para baixo; pele com subsuperfície, poros e pelos (partículas de cabelo) |
| Profundidade de campo rasa e vinheta | plano inteiro | lente física | profundidade de campo do Cycles com foco no corte; vinheta na composição |
| Cores didáticas (vermelho puro dos vasos, amarelo do colágeno) | 440–700 | materiais emissivos/saturados controlados | materiais próprios por fase |
| Fundo azul de estúdio sem horizonte | plano inteiro | fundo sem paralaxe | fundo do mundo em gradiente medido |
| Cor que muda com o enquadramento | plano inteiro | correção por frame | ganho por canal medido no original (como no samurai) |
| Sem texto na tela | — | — | nenhuma legenda |

Não serve: 2,5D ou imagem parada (a câmera anda 10 vezes para dentro e há paralaxe); vídeo por IA (não autorizado e sem controle frame a frame).
Créditos: nenhum. MakeHuman (CC0), Poly Haven (CC0), whisper e demucs locais.

## Ordem

1. Câmera: transformar escala, deslocamento e rolagem acumulados em distância e posição da câmera em relação ao corte.
2. Perna: malha MakeHuman, só a perna direita em primeiro plano e a esquerda ao fundo; corte e pontos.
3. **Prova:** frames 110, 240, 330 e 470 lado a lado com o original (pele, pelos, fio, luz, profundidade de campo, inflamação e colágeno). Passa quando a pele e o fio lerem como o original em recorte de tamanho real.
4. Vídeo inteiro, lado a lado, registro do aprendido.

## Áudio

A voz do original não pode ser copiada. A narração própria exigiria TTS (pago: pedir permissão) ou a voz do dono. A música e os efeitos são feitos por síntese própria (`ferramentas/som/`). O lado a lado é tocado com o áudio do original.
