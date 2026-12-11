# Bibliotecas de som e trilha

| Biblioteca | Licença | Acesso daqui | Uso |
|---|---|---|---|
| **Mixkit** (mixkit.co) | Mixkit Free License: uso comercial, inclusive YouTube monetizado, sem atribuição | ✅ download direto | **principal**: catálogo de 750 itens em `cerebro/desmontagens/dados/catalogo_mixkit.json` |
| Freesound (freesound.org) | varia por som (usar só CC0) | site abre; download exige chave de API | reserva para sons específicos (ferrolho de rifle real) |
| Incompetech (Kevin MacLeod) | CC-BY: exige crédito na descrição | ✅ | reserva para trilhas |
| ElevenLabs Sound Effects / Music | paga (créditos) | ✅ | **só com "pode gerar" do dono**; serve para sons sob medida |
| Pixabay, ZapSplat, Sonniss, Uppbeat | — | ❌ bloqueado daqui (403/429) | o dono pode baixar e subir no Drive |
| YouTube Audio Library | livre no YouTube | exige login | o dono baixa |

Como escolher a trilha: `ferramentas/comparar_trilhas.py` mede andamento, brilho, ataques, graves, dinâmica e tonalidade e compara com a cama musical extraída dos vídeos do Zack. Em seguida, filtro pelo clima (tension, suspenseful, mysterious, ominous). O ranking fica em `dados/ranking_trilhas.json`.
Arquivos baixados ficam em `_trab/biblioteca/` (fora do git) e devem ir para o Drive.
