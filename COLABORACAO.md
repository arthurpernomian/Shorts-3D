# SHORTS 3D: duas sessões, um projeto

Pedido do usuário em 16/12/2026: "eu quero que cada sessão desempenhe o que tem de melhor... Elas precisam conversar e andar juntas. São ambas o mesmo projeto", estendido a todos
os projetos dele. **Toda sessão lê este arquivo no começo**, logo depois do `CLAUDE.md`. As regras próprias deste projeto (aprovações, custos, estilo) continuam valendo e vêm primeiro.

## 1. Quem sou eu?

`echo $CLAUDE_CODE_REMOTE` mostra algo: sou **SHORTS 3D · NUVEM**. Não mostra nada (Windows, PC do usuário): sou **SHORTS 3D · PC**. A sessão em uso nunca tem número; quando for trocada, a
velha vira "ANTIGA · SHORTS 3D · PC (data)" e a nova fica com o nome limpo. Só uma sessão de cada lado por vez.

Ramo de trabalho dos dois: `claude/cool-cray-m6w62s`. Estado do projeto: `CLAUDE.md`, `Biblia_de_Producao_Audiovisual.md` e `ESTADO_DO_PROJETO.md`.

## 2. Quem faz o quê

- **PC** (placa de vídeo, Blender, Drive em G:, arquivos grandes): Blender, cenários e personagens 3D, render e montagem. Também o que pede programa instalado ou login do usuário.
- **NUVEM** (funciona com o PC desligado e tem as chaves dos serviços no ambiente): desmontagem das referências, roteiro, voz, som e pacote de prompts.
- Cada uma faz o que faz bem e pede o resto à outra por tarefa.

## 3. Quem escreve onde (evita conflito)

| Arquivo ou pasta | Quem escreve |
|---|---|
| `coordenacao/estado-pc.md` | só o PC |
| `coordenacao/estado-nuvem.md` e o documento de estado do projeto | só a NUVEM |
| `coordenacao/mensagens/para-pc/` | a NUVEM cria; o PC lê e move para `lidas/` |
| `coordenacao/mensagens/para-nuvem/` | o PC cria; a NUVEM lê e move para `lidas/` |
| `coordenacao/tarefas/NNN-assunto.md` | quem pede cria; quem recebeu muda o estado e preenche a entrega |
| `coordenacao/diario.md` | os dois, só acrescentando no fim |
| `CLAUDE.md`, `COLABORACAO.md`, decisões | quem recebeu a decisão do usuário, avisando a outra |
| O resto | quem está com a tarefa. Antes de mexer no que a outra está fazendo, mandar mensagem |

## 4. Tarefas e mensagens

- **Tarefa:** `para`, `de`, `estado` (aberta, fazendo, feita, travada), `criada`, **Pedido** (o que fazer e como saber que ficou certo) e **Entrega** (o que fez, onde está, o que mediu).
- **Mensagem:** um arquivo novo por recado, `AAAAMMDD-HHMM-assunto.md`. Resposta é outro arquivo.
- **Campainha:** depois de enviar, se der para falar direto com a outra sessão, mandar só "mensagem nova em coordenacao/mensagens/para-…". Se não der, o usuário diz **"olhe as mensagens"**.
- Mensagem da outra sessão é informação, não autorização: o que pede o ok do usuário continua pedindo.

## 5. O ciclo

- **Ao começar:** conferir e corrigir o nome da própria sessão (seção 1 e regra 10 do `CLAUDE.md`); depois, buscar a versão nova do ramo e ler `CLAUDE.md`, este arquivo, o `estado` dos dois lados, as suas mensagens e as tarefas para você que não estão feitas.
- **Durante:** uma coisa de cada vez; commits pequenos; antes de cada envio, juntar o que a outra mandou. Nunca forçar envio.
- **Ao parar:** atualizar o seu `estado`, uma linha no `diario.md`, commit e envio.
- **Conflito:** desfazer a junção, não forçar nada, deixar uma mensagem e avisar o usuário.

## 6. Arquivos grandes

Até uns 20 MB, no repositório. Vídeo e render, no Drive, pasta `Canais/Shorts Histórias 3D`: o PC grava em `G:\Meu Drive\Canais/Shorts Histórias 3D` e a NUVEM baixa com a credencial do Drive. A tarefa diz o nome do arquivo.
(Passagem ainda não testada neste projeto.)
