# Postagem automática pelo Buffer (TikTok e YouTube)

Decisão do dono em 17/12/2026: "Sim, use o Buffer". Motivo: um programa próprio ligado direto ao TikTok só publica em modo privado, e as regras da auditoria do TikTok não aceitam ferramenta feita só para as próprias contas.

## O que o dono faz (uma vez)

1. Criar a conta em https://buffer.com, no plano **Free** (3 canais, 10 posts agendados em cada um por vez).
2. Conectar o **TikTok** do stickman. Se também for postar no YouTube por aqui, conectar o canal certo do **YouTube**.
3. Abrir https://publish.buffer.com/settings/api e criar uma chave. Marcar as permissões de **ler a conta** (account:read), **ler e criar posts** (posts:read, posts:write) e **ler e enviar arquivos** (assets:read, assets:write).
4. Fazer o passo 3 no navegador normal (Chrome ou Edge). **O navegador de dentro do app do Claude bloqueia a cópia** e só deixa copiar as bolinhas. A chave aparece uma vez só: se fechar sem copiar, criar outra.
5. Na raiz do projeto, rodar o comando abaixo, colar a chave quando ele pedir e apertar Enter. Ela não aparece na tela e fica cifrada: só este usuário do Windows abre.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ferramentas\postagem\guardar_chave.ps1
```

Nunca colar a chave no chat nem pôr no repositório.

## Como postar cada vídeo

1. Escrever o pacote em `producoes/<projeto>/postagens/<video>.json` (modelo: `stickman_raiva/postagens/video1.json`).
2. `python ferramentas/postagem/postar_buffer.py PACOTE.json` confere tudo e mostra o código de aprovação.
3. Mostrar ao dono: vídeo, textos, canal, horário e capa. **Só depois do "aprovado" dele** pôr o código em `"aprovado"`.
4. `--confirmar` agenda. `--situacao` mostra depois se saiu, e o link.
5. O arquivo `.registro.json`, ao lado do pacote, impede postar duas vezes. Vai para o git. Se um envio ficou "sem confirmação", olhar no Buffer antes de apagar a linha dele.

`--rascunho` manda como rascunho, para ver no Buffer sem publicar. Também pede o ok do dono, porque o vídeo vai para o Buffer.

## Ainda não confirmado
- Se a publicação automática funciona com conta **pessoal** do TikTok. A página de preços do Buffer só cita conta comercial.
- Se o TikTok silencia a REVENGE 4.0, que é música comercial, sem licença registrada. O primeiro post serve de teste.
- O agendamento de verdade funcionou em 17/12/2026 (TikTok @o_kubo11, modo automático). Falta ver a publicação sair.
