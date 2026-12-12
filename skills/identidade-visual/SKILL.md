---
name: identidade-visual
description: Use para criar, documentar, comparar ou aplicar uma identidade visual de canal — estilo de imagem, cor, tipografia, transições, ritmo de cortes, duração de cenas e som. Transforma desmontagens e vídeos de referência em uma "bíblia visual" reproduzível. Não trata de assunto, roteiro ou argumento (isso é da skill roteirista).
---

# Identidade visual

**REGRA DE VOCABULÁRIO (permanente, vale para respostas no chat, arquivos, relatórios e commits):** escreva sempre **"frame a frame"** e **"frame"**. Nunca "quadro a quadro" nem "quadro" no sentido de frame. O dono já pediu isso mais de 10 vezes; errar de novo é falha grave.

Uma identidade visual é um conjunto de **regras verificáveis** que fazem qualquer vídeo parecer do mesmo autor, seja qual for o assunto. Ela não fala do que o vídeo diz, só de como ele aparece e soa.

Antes de começar, use `cerebro-do-projeto` para ler as identidades que já existem e evitar duplicar uma delas.

## Entradas

- Relatórios de `desmontagem-de-video` (Parte A)
- Vídeos e cenas de referência que o usuário enviar pelo Drive: catalogar cada um em `cerebro/biblioteca-visual/INDICE.md` com link, o que tem de útil e em qual identidade entra

## Bíblia visual (`cerebro/identidades/visuais/<nome>.md`)

1. **Essência** — uma frase e três adjetivos. Ex.: "documento antigo que ganha vida; granulado, sóbrio, misterioso".
2. **Referências** — links da biblioteca visual e frames-chave que definem o estilo.
3. **Imagem** — tipos de imagem permitidos e proibidos, com proporção aproximada; escalas de plano e composição preferidas; movimentos de câmera (ou simulados, como zoom lento em foto).
4. **Cor e textura** — paleta em hexadecimal, tratamento (contraste, saturação, grão, vinheta), color script típico (como a cor muda ao longo de um vídeo).
5. **Tipografia e grafismos** — fontes, tamanhos, posição, animação de entrada e saída, quanto tempo o texto fica na tela.
6. **Montagem e ritmo** — duração média de plano por trecho do vídeo (abertura, meio, clímax, final), tipos de transição e quando cada uma é usada.
7. **Som** — tipo de trilha, efeitos, uso de silêncio, nível da voz em relação à música.
8. **Prompts de geração** — modelos de prompt para gerar imagens e vídeos nesse estilo, com o que deve sempre aparecer e o que deve ser evitado.
9. **Checklist de conformidade** — 8 a 12 perguntas de sim ou não para conferir se um vídeo pronto respeita a identidade.
10. **O que a diferencia** — em que ela é diferente de cada outra identidade visual registrada.

## Regras

- Toda regra precisa ser medível ou visível num frame ("plano de 2 a 4 s", "no máximo 2 fontes"), nunca vaga ("dinâmico", "moderno").
- Ao propor uma identidade nova, ofereça 2 ou 3 nomes evocativos (sem números) e deixe o usuário escolher.
- Registre a identidade e as decisões em `cerebro-do-projeto`.
