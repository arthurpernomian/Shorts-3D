# Shorts 3D

Antes de qualquer trabalho, leia este arquivo, a `Biblia_de_Producao_Audiovisual.md` e o `ESTADO_DO_PROJETO.md` (onde a última sessão parou e como retomar).

## Regras permanentes do dono

1. **Vocabulário.** Escreva sempre **"frame a frame"** e **"frame"**. Nunca "quadro a quadro", nunca "quadro" no sentido de frame, nunca "cena a cena" como substituto. Vale para o chat, os arquivos, os relatórios e os commits.
2. **Toda referência em vídeo é desmontada frame a frame.** Sempre que o dono entregar um vídeo de referência:
   - extraia **todos os frames**, na taxa nativa do vídeo (por exemplo, 30 fps = 30 frames por segundo), sem amostragem, sem pular frames e sem agrupar por plano ou por cena;
   - meça e registre cada frame: câmera (posição, escala, rotação, velocidade), personagens (posição, pose, expressão), luz e cor, cortes e transições, texto na tela;
   - desmonte o áudio no mesmo eixo de tempo (palavra a palavra e evento a evento), indicando em qual frame cada som começa e termina;
   - a medição de cada frame inclui obrigatoriamente os 11 itens abaixo (sem eles a recriação não sai igual ao original):
     1. **Esqueleto em cada frame:** posição de ombros, cotovelos, mãos, quadril, joelhos e pés, além da direção do corpo e da cabeça.
     2. **Rosto em cada frame:** sobrancelhas, olhos (incluindo os frames de piscada) e formato da boca em cada sílaba.
     3. **Modelo dos personagens em medidas:** proporção entre cabeça, corpo e membros, espessura do contorno, tipo de material (fosco ou brilhante) e paleta exata.
     4. **Luz em cada plano:** direção e cor da luz principal, de preenchimento e de recorte (lidas nas sombras e nos brilhos), dureza da sombra, força do brilho e exposição.
     5. **Lente e acabamento:** campo de visão real de cada plano, profundidade de campo, desfoque de movimento, vinheta, grão e curva de cor.
     6. **Câmera em 3D, não só na imagem:** trajetória, altura e orientação reais da câmera no espaço, e não apenas o deslocamento medido na imagem.
     7. **Cenário inventariado:** cada objeto com tamanho, posição, cor e textura, e um mapa de profundidade em cada frame.
     8. **Áudio separado em faixas desde o início:** voz, música e efeitos isolados; andamento, escala e grade de batidas em frames; nível relativo de cada faixa; lista de efeitos com frame de início e de fim.
     9. **Tempo da animação:** antecipação, pausas e curvas de aceleração de cada gesto, contadas em frames.
     10. **Movimento de cada objeto que muda, e não só dos personagens** (fio, ferramenta, líquido, tecido, desenho que se forma): trajetória da ponta e progresso por frame, em tabela, lidos em tiras de frames consecutivos. Anima-se por progresso contínuo, nunca trocando estados prontos.
     11. **Material de cada superfície, em recorte de tamanho real:** espessura relativa a uma medida conhecida, cor na luz e na sombra, brilho, translucidez, relevo, borda e o que cobre ou não cobre a superfície.
   - a conferência lado a lado tem quatro níveis, e a prova só passa nos quatro: frame congelado, recorte em tamanho real, tira de frames consecutivos e vídeo rodando (Bíblia, Estudo D, D7).
   - só depois desse levantamento completo, resuma em planos, cenas e padrões.
3. **Referência do projeto: canal Rick Clips.** A recriação segue os vídeos do Rick Clips, com a Bíblia aplicada a eles. Personagens, marcas d'água e nome do canal de terceiros não são copiados; recria-se a linguagem (câmera, movimento, tempo, som, estrutura) com material próprio.
4. **Referências complementares da Bíblia (S01 e S02, seção 5)** enriquecem a Bíblia, mas não são referência deste projeto.
5. Vídeos e frames ficam fora do git (pastas `_videos/`, `_trab/`, `entrega/` estão no `.gitignore`).
6. Commit e push no branch de trabalho depois de cada mudança.
7. **Recriar é chegar no resultado igual ao original.** Quando o dono pedir uma recriação, o resultado tem que sair igual à referência, porque ele vai usar isso em outros projetos.
   - Procure sempre o caminho que alcança esse resultado.
   - Se o caminho for gerar imagens em outra IA, use. Se precisar de modelos 3D mais complexos do que dá para fazer em código, gere em outro lugar. Se nada disso der, busque outras maneiras.
   - Registre o que aprendeu, para a próxima recriação sair melhor.
   - **Nunca gaste créditos pagos** (APIs, geradores, conectores) sem permissão explícita do dono.
   - As imagens no padrão aprovado (`assets/estilo/`) o dono gera no ChatGPT a partir dos prompts que eu entrego.
   - Todo prompt de imagem segue o guia fixo `assets/estilo/GUIA_PROMPTS_RICK.md`, com frames do Rick Clips anexados como referência visual. O dono quer: contorno preto grosso, personagens magros (não "bolinha"), textura e riqueza de detalhes, e o mundo em 3D estilizado (não fotorrealista).
   - **Prompts sempre em arquivo, junto com as imagens de referência, em formatos que o ChatGPT abre:** um `.txt` por prompt (só o texto do prompt), as referências como `.jpg` soltos e um `00_GUIA.pdf` com a ordem e as miniaturas do que anexar. Sem `.zip` e sem `.md`. Nunca colar os prompts no chat. Gerador: `python3 ferramentas/prompts/pacote_gpt.py PROMPTS.md PASTA_REFS SAIDA`.
8. **O método é decisão minha, tomada a partir do levantamento.** O dono pode não saber o método, e não precisa dizer. Em toda recriação:
   - depois do levantamento frame a frame, percorro a tabela de decisão do **Estudo D da Bíblia** (sinal medido → capacidade exigida → caminho) para cada plano;
   - escolho o caminho que cobre todos os sinais medidos, e não o mais rápido. Gravo a decisão e o porquê em `producoes/<projeto>/METODO.md` antes do primeiro render, e explico ao dono em poucas linhas;
   - meço a câmera antes de montar qualquer cenário e monto o mundo em volta da câmera medida;
   - provo primeiro o plano mais difícil, lado a lado com o original, e só depois faço o vídeo inteiro;
   - se o resultado for rejeitado, volto primeiro à decisão do método: a causa costuma ser um sinal medido e ignorado.
9. **Troca de sessão sem perda de qualidade.** Esta regra vale em qualquer sessão. Quando o dono disser "mude de sessão", "nova sessão", "vou trocar de sessão" ou algo equivalente, e também antes de a conversa ficar longa demais, faço a passagem completa **antes** de encerrar:
   1. **Decisões:** registro no `ESTADO_DO_PROJETO.md` toda decisão em vigor, com o motivo e o arquivo onde ela está aplicada. Decisões permanentes do dono também entram como regra neste `CLAUDE.md`.
   2. **Estado:** escrevo o que está pronto, o que foi entregue, o que ainda difere do objetivo e a avaliação mais recente do dono, com as palavras dele.
   3. **Aprendizados:** atualizo o `APRENDIZADOS.md` do projeto e, quando o aprendizado vale para qualquer produção, a Bíblia.
   4. **Retomada:** listo tudo o que fica fora do git (vídeos, frames, renders, ambiente) e os comandos exatos, já conferidos, para reconstruir cada item. Também anoto o tempo de cada etapa e o que precisa ser pedido ao dono.
   5. **Próximos passos:** escrevo em ordem, de modo que a próxima sessão comece sem perguntar nada que já foi respondido.
   6. **Git:** commit e push de tudo no branch de trabalho, e confirmação de que `git status` está limpo.
   7. **Resposta ao dono:** o que ficou salvo.
   8. **Eu abro a sessão nova, sempre.** "Eu quero que você abra a nova sessão sempre. Não é para eu abrir. quando voce encerrar essa, já abre outra" [usuário, 17/12/2026]. Depois de renomear a velha para "ANTIGA · …", chamo `start_session` (contexto "fresh", mesma pasta, sem worktree) com a mensagem de retomada como instrução, e dou ao dono o link da sessão nova. A sessão nova se renomeia para o nome limpo na primeira ação.
   - Uma sessão nova começa lendo `CLAUDE.md`, a Bíblia e o `ESTADO_DO_PROJETO.md`. Ela reconstrói o que for preciso e confere, com um frame de teste lado a lado com o original, que o resultado continua no nível da última entrega antes de avançar.

10. **Nome da sessão: fixo e padronizado.** "O nome das sessões precisa ser padronizado... preciso olhar e saber o que é a sessão e elas não podem mudar de nome com o tempo" [usuário, 17/12/2026].
   - O nome é sempre **SHORTS 3D · PC** ou **SHORTS 3D · NUVEM**: projeto e lado, nunca a tarefa do momento.
   - **Primeira ação de toda sessão nova, antes de ler o resto:** conferir o próprio nome e corrigir. O app dá um nome automático pela primeira mensagem, e ele está sempre errado. No PC: `set_session_title` com `session_id` "self".
   - Enquanto a sessão estiver em uso, o nome não muda, mesmo que o assunto mude.
   - A única troca permitida é na substituição: a sessão velha vira "ANTIGA · SHORTS 3D · PC (data)" antes de a nova receber o nome limpo. Nunca duas sessões com o mesmo nome.

## Duas sessões, um projeto

Desde 16/12/2026 o projeto roda em duas sessões que conversam pelo repositório: **SHORTS 3D · PC** e **SHORTS 3D · NUVEM** ("Criar a sessão em ambiente local e na nuvem que conversem entre si" [usuário]). Ler o `COLABORACAO.md` no começo de toda sessão, logo depois deste arquivo.
