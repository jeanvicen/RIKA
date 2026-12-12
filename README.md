# RIKAR 0neajx — Addon de Minecraft Bedrock

**A maldição Rika, de Jujutsu Kaisen, dentro do seu Minecraft de celular.**
Rika Orimoto, o espírito amaldiçoado que protege o Yuta Okkotsu, virou um addon completo:
a **Katana da Rika** (100 de dano) e a **Cabeça da Rika**, o item que invoca a própria maldição.

> Feito por Jean (@0neajx) — repositório `jeanvicen/RIKA`.
> Versão do addon: **1.0.1** | Minecraft alvo: **Bedrock 26.70 (Deep Freeze)**, lançado em 8 de dezembro de 2026 (Play Store).

## O que tem no addon

### 1. Katana da Rika — `rika:katana_rika`
Modelo 3D igual à ficha de referência: **cabo vermelho (12v), guarda dourada 4x4, lâmina 28v, bainha (saya) preta — 42 voxels / 1,2 m**.
- **Dano: 100** por golpe. Durabilidade 1561. Pode ir na mão esquerda.
- No Criativo: está no inventário (grupo Espadas) ou `/function rika/dar_itens`.
- No Sobrevivência: **muito difícil de propósito** — receita na bancada de trabalho:
  `Netherite + Estrela do Nether + Fragmento de Eco + Espada de Netherite` (padrão `NSN / EKE / NSN`).

### 2. Cabeça da Rika — `rika:cabeca_rika`
- **Usar o item no chão invoca a Rika**: ela **explode do chão** (animação de emergir, se puxando com os braços), com grito e partículas de energia amaldiçoada roxa. **Na hora que ela surge, aparece o painel de controle dela na tela** (texto com todos os comandos).
- **Controle remoto**: a cabeça é o controle dela — **usar de novo no chão invoca outra Rika; para despedir, segura a cabeça na mão e pressiona e segura na Rika** (ela afunda na sombra e some). Se ela estiver domada e abrir a opção de montar em vez de despedir, usa `/function rika/despedir`.
- **Painel de controle**: `/function rika/painel` — mostra na tela todos os comandos dela (curar, fúria, gigante, normal, grito, despedir). O Bedrock não tem menu/GUI de addon, então o painel é esse texto na tela — funciona de verdade.
- Depois de invocar, o item entra em **recarga de 20 segundos** (é o tempo de "ressurreição" dela: se ela morrer, usa a cabeça de novo depois de 20 s).
- No Sobrevivência: receita dificílima — `Cabeça de Dragão + Estrela do Nether + Totem da Imortalidade + Caveira de Esqueleto Wither`.
- Quando a Rika morre, ela **dropa a própria cabeça** — dá pra invocar de novo.

### 3. A Rika — `rika:rika`
Modelada a partir das 6 fotos de referência do Jean (frente / esquerda / trás / direita / topo / baixo):
corpo pálido com costelas, cabeça enorme com mandíbula dentada, chifres, garras longas,
parte de baixo escura em forma de cauda enrolada, olho vermelho (Rainha Desperta) e energia roxa.

- **Vida: 2000 (1000 corações)**. Dano corpo a corpo: **60**. Imune a fogo. Não se afoga.
- **Animações**: idle (respirando, mandíbula abrindo/fechando), andar, **voar** (braços abertos, corpo inclinado),
  ataque de garra (slash), **grito** (mandíbula abre, braços levantam), **emergir do chão**, guarda enrolada (coil) e afundar.
- **Te protege de tudo**: ataca monstros hostis sozinha; se alguém (mob **ou jogador**) bater em você, ela vai atrás dele.
  Ela segura os mobs com as garras (dano + empurrão) — comer os inimigos é o ataque corpo a corpo dela com dano alto.
- **Te segue** para onde você for e **voa** (ela flutua e te acompanha no ar).
- **Domar**: depois de invocar, **usa a Katana da Rika nela** — aí ela vira sua (te segue, te defende e você pode montar nela).
- **Montar / voar com ela**: depois de domada, interage com ela para montar — ela te carrega (assento no alto do corpo dela).
- **Te cura quando você está morrendo**: `/function rika/curar` — ela te abraça e te dá **+20 corações vermelhos (absorção) por 10 minutos** + regeneração.
- **Modo Gigante**: `/function rika/gigante` — ela fica **2.5x maior**, 4000 de vida, dano 150. `/function rika/normal` volta ao normal.
- **Modo Fúria**: `/function rika/furia` — dano **200**, rugido que joga tudo longe, ataque em área. Ela **nunca** te machuca.
- **Grito**: `/function rika/grito` — "NINGUÉM MEXE COM ELE!" com o grito dela.
- **Despedir**: `/function rika/despedir` — ela afunda na sombra (partículas de portal + som) e some.

### Funções prontas (digita no chat, com cheats ligados)
| Função | O que faz |
|---|---|
| `/function rika/dar_itens` | Dá a katana + a cabeça (Criativo) |
| `/function rika/invocar` | Invoca a Rika com grito e explosão de partículas |
| `/function rika/despedir` | Rika afunda na sombra e some |
| `/function rika/curar` | +20 corações por 10 min + regeneração |
| `/function rika/furia` | Modo Fúria (dano 200 + rugido) |
| `/function rika/gigante` | Modo Gigante (2.5x, 4000 de vida) |
| `/function rika/normal` | Volta ao normal |
| `/function rika/grito` | Grito da Rika |
| `/function rika/painel` | Painel de controle da Rika na tela |

## Como instalar no celular (Android / Play Store)

1. Baixa o arquivo **`RIKAR-0neajx-v1.0.1.mcaddon`** aqui do repositório.
2. Toca no arquivo — o Minecraft abre e importa os dois pacotes (comportamento + recursos).
3. Cria um mundo novo (ou edita um existente) e ativa **os dois pacotes**: `RIKAR 0neajx — Comportamento` e `RIKAR 0neajx — Recursos`.
4. **Não precisa ligar nenhum Experimento** — itens e entidades desse addon usam formato estável (1.20.80). Se os pacotes não aparecerem na lista, aí sim liga "Holiday Creator Features" e tenta de novo.
5. Liga **cheats** (precisa para usar as funções `/function rika/...`).
6. No Criativo, pega a katana e a cabeça no inventário (ou `/function rika/dar_itens`).

> O addon foi feito para o **Minecraft Bedrock 26.70**. Se o seu jogo estiver numa versão mais antiga, atualiza na Play Store primeiro.

## Estrutura do repositório

```
RIKAR_BP/                 Pacote de comportamento (o que as coisas FAZEM)
  manifest.json
  entities/rika.json      A Rika: vida 2000, dano, domar, montar, fúria, gigante
  items/katana_rika.json  Katana: dano 100
  items/cabeca_rika.json  Cabeça: invoca a Rika (recarga 20 s)
  recipes/                Receitas de sobrevivência (muito difíceis)
  functions/rika/         Comandos prontos (invocar, curar, fúria, gigante...)
  loot_tables/            Rika dropa a cabeça ao morrer
RIKAR_RP/                 Pacote de recursos (o que as coisas PARECEM)
  manifest.json
  models/entity/rika.geo.json    Modelo 3D da Rika (14 ossos)
  models/item/katana_rika.geo.json  Katana 3D (42v: cabo 12, guarda 4x4, lâmina 28)
  attachables/katana_rika.json   Katana 3D na mão do jogador
  animations/rika.animation.json  idle, andar, voar, ataque, grito, emergir, coil
  animation_controllers/rika.controller.json
  entity/rika.entity.json        Textura, geometria, sons, ovo
  textures/               Texturas da Rika, da katana e dos ícones
RIKAR-0neajx-v1.0.1.mcaddon     Arquivo pronto para instalar no celular
```

## Sons (todos sons originais do Minecraft, nada inventado)
- Grito da Rika: `mob.ghast.scream`
- Rugido: `mob.enderdragon.growl`
- Ambiente / gemido: `mob.ghast.moan`
- Fúria: `mob.wither.spawn`

## Limites honestos (o que o Bedrock não deixa fazer)
- **Não existe painel/GUI customizado em addon Bedrock sem scripting** — o "painel" de controle da v1.0.1 é: a cabeça como controle remoto (usar no chão invoca, segurar na Rika despede), o texto do painel que aparece quando ela surge (`/function rika/painel`) e as funções `/function rika/...`. Não inventamos uma tela que não existe.
- **Destruição em raio de 100 blocos não existe como comportamento de entidade** no Bedrock — o Modo Fúria dá dano 200 + rugido com empurrão + ataque em área de 5 blocos. Quebrar o mapa inteiro não foi implementado para não destruir o mundo do jogador.
- **A animação de emergir/afundar é animação + partículas**, não deformação real do terreno (o buraco assombrado é efeito visual de partículas).
- **"Comer" os mobs** é o ataque corpo a corpo dela (dano alto + agarrar com as garras) — não existe animação de devorar no Bedrock.
- **Voar montado**: você monta nela e ela flutua/carrega você, mas o Bedrock não dá controle total de direção como um avião — ela se move com os comportamentos dela.
- **Cura automática ao quase morrer não existe sem scripting** — a cura é pela função `/function rika/curar` (ou peça para ela com o item, no futuro com script).
- A textura da Rika é **estilizada** (pálido + escuro + roxo + olho vermelho), não uma réplica pixel a pixel das imagens de referência — o modelo 3D segue as proporções das fotos.

## Créditos
- Personagens: **Rika Orimoto / Yuta Okkotsu — Jujutsu Kaisen** (Gege Akutami). Fan-made, sem fins comerciais.
- Modelos de referência: fichas enviadas pelo Jean (katana 42v, Rika 6 vistas, keyframes faciais, painéis de voo/ataque/guarda).
- Addon construído por Muse para Jean — **RIKAR 0neajx**.
