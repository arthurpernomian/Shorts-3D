# O que baixar do Mixamo (vídeo 3: manequins)

Site: mixamo.com, entrando com a sua conta Adobe, que é grátis. O uso comercial é permitido.
Salve tudo em `C:\Users\Pichau\Desktop\Projetos\Shorts-3D\_videos\mixamo\`. Essa pasta fica fora do git.

## 1. O boneco
1. Na aba **Characters**, procure **Y Bot** (o manequim cinza com juntas).
2. Clique em **Download**: Format **FBX Binary (.fbx)**, Pose **T-pose**.
3. Salve como `ybot.fbx`.

## 2. Os movimentos (aba Animations, com o Y Bot selecionado)
Configuração de cada download: **FBX Binary (.fbx)**, Skin **Without Skin**, Frames per Second **30**, Keyframe Reduction **none**.
Quando existir a caixa **In Place**, deixe **desmarcada**, para o corpo andar de verdade.
Se o nome exato não existir, escolha o mais parecido e use o nome de arquivo da lista.

| Nº | Procure por | Salvar como |
|---|---|---|
| 1 | Fight Idle (ou Boxing Idle) | 01_guarda.fbx |
| 2 | Lead Jab | 02_jab.fbx |
| 3 | Cross Punch | 03_direto.fbx |
| 4 | Hook Punch | 04_gancho_lado.fbx |
| 5 | Uppercut | 05_gancho_baixo.fbx |
| 6 | Mma Kick (ou Roundhouse Kick) | 06_chute.fbx |
| 7 | Flying Knee Punch Combo (ou Flying Kick) | 07_voadora.fbx |
| 8 | Head Hit (ou Big Hit To Head) | 08_leva_rosto.fbx |
| 9 | Stomach Hit (ou Hit To Body) | 09_leva_barriga.fbx |
| 10 | Receiving An Uppercut | 10_leva_gancho.fbx |
| 11 | Standing React Large From Front | 11_cambaleia.fbx |
| 12 | Flying Back Death (ou Falling Back Death) | 12_voa_para_tras.fbx |
| 13 | Getting Up (ou Stand Up) | 13_levanta.fbx |
| 14 | Kneeling Idle (ou Kneeling) | 14_de_joelhos.fbx |
| 15 | Body Block (ou Center Block) | 15_defende.fbx |
| 16 | Dodging (ou Dodge Right) | 16_esquiva.fbx |
| 17 | Fast Run (ou Running) | 17_corre.fbx |
| 18 | Taunt (ou Taunt Gesture) | 18_provoca.fbx |
| 19 | Breathing Idle (ou Exhausted Idle) | 19_respira.fbx |
| 20 | Power Up (ou Charge, Yelling, Angry Gesture) | 20_poder.fbx |
| 21 | Sitting Idle (ou Sitting Disbelief) | 21_sentado.fbx |
| 22 | Shaking Hands | 22_aperto.fbx |

Quando terminar, é só avisar. Eu confiro os arquivos, monto os dois manequins (vermelho e branco, com olhos que acendem) e refaço a luta.

## Decisões do dono para o vídeo 3 (17/12)
- "O movimento dos bonecos ainda está duro e não parece muito humano." Resposta: movimento capturado de pessoas (Mixamo), escolhido por ele.
- "Faça os bonecos estilo manequim fern. Um vermelho e o outro branco." Rosto liso; **os olhos acendem** na cor de cada um quando o poder sobe.
- "A aura tem que ser estilo goku super sayjin." Forma de chama em pontas e raios, **na cor de cada um**: vermelha (Motivação) e branca prateada (Constância).
- "eu preciso que os bonecos sintam o dano": reação de corpo inteiro a cada golpe.
- "quero que a camera as vezes pareça estar na mão dos bonecos mostrando o lugar do impacto do soco": câmera presa ao punho nos golpes maiores.
- Trecho que ele achou simples: a abertura da luta (gravação de tela `_videos/stickman/gravacao_dono_1954.mp4`, 4 s): os socos da Motivação na Constância e a Constância voando.

## Baixado em 17/12 (por mim, com o login do dono no navegador do app)
- Os 22 da lista, mais 8 extras: 23_combo (Punch Combo), 24_leva_barriga_forte (Big Stomach Hit), 25_leva_cabeca_direita (Big Hit To Head, direita), 26_cambaleia_direita (Standing React Large From Right), 27_derrubado (Stunned), 28_chute_giro (Spinning Back Kick Advancing), 29_braco_raiva (Angry Gesture, punhos), 30_tropeca (Stumble Backwards).
- Escolhas: 02 = Long Head Jab; 05 = Standing Left Uppercut; 06 = Mma Roundhouse Kick; 10 = Receiving A Big Uppercut; 11 = Standing React Large From Left; 13 = Getting Up From Being Knocked Down; 16 = Boxing Dodge Advance; 18 = Boxing Taunt; 20 = Yelling In Anger (não existe "Power Up" sem espada); 21 = Sitting On The Floor; 22 = Shaking Hands 2 (homem).
- Conferido no Blender: os 31 abrem com o mesmo esqueleto de 65 ossos, 30 fps, sem malha (só o ybot.fbx tem malha).
- Como baixar de novo sem clicar um por um: na aba do Mixamo logada, os mesmos pedidos do site (`/api/v1/products/<id>` → `/api/v1/animations/export` → `/api/v1/characters/<id>/monitor`) devolvem um link de 5 minutos, baixado com curl. O Mixamo limita a frequência (erro 429): um pedido a cada ~10 s funciona. O site bloqueia buscar o arquivo direto pela página.
