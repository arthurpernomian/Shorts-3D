---
name: cerebro-do-projeto
description: Use no início e no fim de toda sessão de um projeto de canal ou de produção audiovisual, e sempre que uma decisão for tomada ou uma identidade (visual ou de conteúdo) for criada ou alterada. Cria, lê e mantém o "cérebro" do projeto (decisões, registro de identidades, biblioteca visual) para que a qualidade e as escolhas sobrevivam à troca de sessão.
---

# Cérebro do projeto

**REGRA DE VOCABULÁRIO (permanente, vale para respostas no chat, arquivos, relatórios e commits):** escreva sempre **"frame a frame"** e **"frame"**. Nunca "quadro a quadro" nem "quadro" no sentido de frame. O dono já pediu isso mais de 10 vezes; errar de novo é falha grave.

Cada projeto tem memória própria, guardada em arquivos dentro do repositório. Nenhuma sessão começa do zero e nenhuma decisão fica só na conversa.

## Estrutura obrigatória

```
CLAUDE.md                      ← carregado automaticamente; aponta para o cérebro
cerebro/
  CANAL.md                     ← quem é o canal: público, promessa, objetivos, tom geral
  IDENTIDADES.md               ← registro de todas as identidades (ver regras abaixo)
  DECISOES.md                  ← registro de decisões, mais recente no topo
  identidades/
    visuais/<nome>.md          ← bíblia de cada identidade visual
    conteudo/<nome>.md         ← bíblia de cada identidade de conteúdo
  desmontagens/<slug-do-video>/ ← relatório e dados de cada vídeo analisado
  biblioteca-visual/
    INDICE.md                  ← o que existe, onde está (link do Drive), para que serve
    paletas/ frames-chave/ referencias/   ← só arquivos leves; vídeos ficam no Drive
  roteiros/<slug>.md
```

Se o projeto ainda não tiver essa estrutura, crie-a e escreva em `CLAUDE.md`:

> Antes de qualquer trabalho, leia `cerebro/CANAL.md`, `cerebro/IDENTIDADES.md` e as 10 entradas mais recentes de `cerebro/DECISOES.md`. Use a skill `cerebro-do-projeto` para registrar decisões e identidades.

## Ritual de início de sessão

1. Ler `CANAL.md`, `IDENTIDADES.md` e as decisões recentes.
2. Dizer ao usuário em 3 a 5 linhas onde o projeto parou e qual é o próximo passo provável.
3. Se o pedido conflitar com uma decisão registrada, apontar o conflito e perguntar antes de seguir.

## Registro de identidades (`IDENTIDADES.md`)

Regras de nome:
- Nunca usar números ou rótulos genéricos ("Identidade de conteúdo 1", "Visual A").
- O nome precisa evocar a identidade e ser fácil de lembrar daqui a meses: 2 a 4 palavras. Exemplos de formato: "Arquivo Noturno", "Lousa Viva", "Detetive de Mapas".
- Visual e conteúdo são registrados separadamente e combinados livremente: um vídeo = 1 identidade de conteúdo + 1 identidade visual.

Formato de cada entrada:

```markdown
### <Nome> — <visual | conteúdo>
- Em uma frase: <o que é>
- Reconhece-se por: <3 traços que a distinguem das outras>
- Nasceu de: <vídeo de referência / desmontagem> — <data>
- Combina bem com: <nomes de identidades do outro tipo>
- Status: rascunho | em teste | aprovada | aposentada
- Bíblia: identidades/<visuais|conteudo>/<arquivo>.md
```

No topo do arquivo, mantenha uma tabela de uma linha por identidade (nome, tipo, frase, status) para leitura rápida.

## Registro de decisões (`DECISOES.md`)

Registre toda escolha que um futuro colaborador precisaria respeitar: estilo, ritmo, voz, ferramenta, formato, o que foi rejeitado.

```markdown
## AAAA-MM-DD — <decisão em uma linha>
- Contexto: <o que estava em jogo>
- Decisão: <o que ficou definido, com valores concretos quando houver>
- Por quê: <motivo>
- Alternativas descartadas: <e por quê>
- Afeta: <identidades, roteiros, ferramentas>
```

Decisões não são apagadas. Se mudar de ideia, crie uma nova entrada que diga "substitui a de AAAA-MM-DD".

## Ritual de fim de sessão

1. Registrar as decisões tomadas na sessão.
2. Atualizar identidades alteradas e o `IDENTIDADES.md`.
3. Atualizar `biblioteca-visual/INDICE.md` com qualquer referência nova.
4. Escrever no topo de `DECISOES.md` uma linha "Próximo passo:".
5. Fazer commit (se o usuário permitir) para que a próxima sessão encontre tudo.
