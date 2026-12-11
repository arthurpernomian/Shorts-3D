# Desmontagem do áudio frame a frame (Bíblia de Produção, Estudo B)

Material: o áudio completo de 4 Zack (blank round 26,9 s, car trunk 26,2 s, teenage band 40,8 s, stitches 31,1 s) e de 1 Rick (flush space 61,3 s). Tudo em estéreo, 48 kHz.
Método:
- **Medido:** cada vídeo separado em 4 faixas com o demucs htdemucs (voz, percussão, graves, resto). Cada frame de vídeo (1/29,97 s) tem nível, graves, médios, agudos, centróide, planura, força de ataque, se há palavra falada e o nível de cada faixa. Os dados estão em `dados/*.audio.json` (`ferramentas/audio_frames.py`).
- **Visto:** o espectrograma das faixas está em `espectro_zack_blank_round.png`.
- **Inferido:** o que está marcado assim abaixo. Eu não ouço o áudio; trabalho com medição e espectro.

## Volume de cada camada (LUFS integrado por faixa separada)
| Vídeo | Voz | Percussão | Graves | Resto (trilha + efeitos tonais) |
|---|---|---|---|---|
| Zack blank round | -8,7 | -23,4 | -62,6 | -25,9 |
| Zack car trunk | -12,1 | -23,3 | -31,8 | -32,1 |
| Zack teenage band | -11,0 | -30,8 | -37,6 | -30,8 |
| Zack stitches | -12,1 | -46,1 | -66,8 | -31,8 |
| Rick flush space | -14,2 | -30,4 | -41,4 | -36,9 |

A voz é sempre a camada dominante, de 11 a 17 LU acima de tudo o resto.

## Mapa sonoro — Zack "blank round" (o vídeo que recriamos)
| Tempo | Imagem | Som | Nível e evolução | Função | Evidência |
|---|---|---|---|---|---|
| 0–0,5 s | gancho, fila | voz entra seca, sem som antes | voz -8 dBFS | atenção imediata | medido |
| 1,14 s | pelotão atira | rajada grave (centróide 197 Hz, 56% graves) | -14,5 dB (≈3 dB abaixo da voz), cauda de 3,5 s com ecos até ~5,6 s | impacto do gancho, escala do lugar | medido + espectro |
| 6,78 s / 7,43 s | rifle sendo carregado | 2 cliques metálicos curtos (1,9–2,3 kHz, 0,16–0,26 s) | -29 a -30 dB (≈18 dB abaixo da voz) | foley do ferrolho, sincronizado com "rifles is loaded" | medido |
| 9,73 s | o rifle dispara | tiro grave (328 Hz) | -17 dB (≈5,5 dB abaixo da voz), cauda de 1,2 s | ação descrita pela voz ("fires") | medido |
| 11,10 s | o coice | estalo seco agudo (2,3 kHz, 1% graves) | -20 dB, 0,44 s | coice no "kicks back" | medido |
| 13 s → fim | dúvida e consequência | trilha tonal sustentada (linhas horizontais de 256–1.024 Hz) com pulso grave suave | ~30 dB abaixo da voz, constante | clima de reflexão na virada moral | espectro + medido |
| 19,9 s | soldado (consequência) | evento suave de 3,6 s | -37 dB | marca a virada final | medido |
| 26,5 s | fim | tudo some junto com a voz | — | fim seco | medido |

## 20 fundamentos (resumo do que vale para o canal)
1. **Desenho de som:** o mundo soa realista (tiros, metal, areia), nunca cartunesco. Medido.
2. **Edição de diálogos:** fala contínua sem respiração audível, com pausas curtas entre frases. Medido: voz em 95–98% dos frames.
3. **Interpretação:** narrador rápido e seguro, 150–189 ppm. Medido.
4. **Foley:** só nas ações citadas pela voz (ferrolho, coice). Não há passos nem roupa. Medido.
5. **Ambiente:** quase inaudível. Observado.
6. **Room tone:** não há fundo contínuo fora da trilha. Medido.
7. **Efeitos:** ataque forte; tiros com cauda longa e cliques secos. Medido.
8. **Camadas:** tiro mais eco. Inferido pela cauda de 3,5 s.
9. **Trilha:** cama tonal baixa, entra ou fica audível na virada (13 s). Andamento estimado em 86 BPM, com pouca confiança.
10. **Leitmotiv:** não se aplica a vídeos de 30 s.
11. **Faixa dinâmica:** os maiores picos ficam no gancho (tiro 1 s) e na ação (9,7 s); depois a dinâmica é plana. Medido.
12. **Silêncio:** não há silêncio, a voz é contínua. Medido.
13. **Espaço:** estéreo, com a voz no centro. Medido.
14. **Perspectiva:** os tiros soam distantes no plano geral e próximos no detalhe. Inferido.
15. **Reverberação:** eco longo só no tiro do deserto. Medido.
16. **Transições:** o som não marca os cortes. Dos 18 cortes, só 5 têm evento agudo, e todos são ações. **O whoosh não é um padrão do Zack.** Medido.
17. **Frequências:** a voz ocupa os médios; os graves aparecem só nos tiros. Medido.
18. **Automação:** a trilha não abaixa durante a fala (diferença de ~1 dB). Medido.
19. **Mixagem:** voz, depois efeito de ação a -3 a -18 dB, depois trilha a ~-30 dB. Medido.
20. **Finalização:** -8,5 a -12 LUFS, com picos até +1,3 dBFS (sem limitador rígido). Medido.

## Receita aplicada na v2 (`entrega/pelotao/plano_v2.json`)
- Efeitos reais do Mixkit, sincronizados com a palavra da ação: rajada com eco no "atira", cliques no "carregado", tiro mais eco no "dispara", baque no "coice", gatilho mais tiro no "puxado".
- Os níveis relativos à voz copiam os medidos no Zack.
- Trilha baixa ("Greed", Mixkit) com subida de +3 dB na virada dos 13,5 s e de +5 dB no final.
- Ambiente de deserto bem baixo até a cena da casa. A partir dela entra o room tone do interior (no Zack o ambiente é quase inaudível; mantive o nosso muito baixo).
- Whoosh só em 8 dos 17 chicotes, com 3 sons diferentes e panorâmica na direção do chicote. Fica abaixo do Zack, que quase não usa whoosh.
- Final a -9,3 LUFS, com pico abaixo de 0 dBFS.
