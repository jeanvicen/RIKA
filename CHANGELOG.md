# CHANGELOG — RIKAR 0neajx

## v3.1.0 — 2026-12-15
MORPH NJ — acréscimo, sem tocar em nada da maldição da Rika:
- **Cristal Morph** (item novo): no Criativo ou com `/function rika/morph`;
  receita survival Pérola do End + Diamante + Fragmento de Ametista.
- **Painel de verdade** (ActionForm, igual ao da Rika): categorias Hostis /
  Chefes / Passivos e Animais / Aquáticos / Blocos; usando o cristal de novo
  já virado, o painel mostra APENAS "Voltar ao normal".
- **89 formas**: 37 hostis, 2 chefes (Dragão do End, Wither), 35 passivos e
  animais, 7 aquáticos e 8 blocos (Grama, Pedra, Tronco, Tábuas, TNT,
  Areia, Vidro, Obsidiana). Tabela completa em `MORPH.md`.
- **Transformação de verdade**: jogador invisível + sem nametag, e um mob
  vanilla de verdade acompanha o jogador (velocidade de verdade, então as
  animações vanilla tocam). O fantoche fica um pouco atrás do jogador para
  os seus próprios socos não baterem nele primeiro.
- **Vida, dano, habilidades e fraquezas por forma**: absorção acima de 20
  de vida, fragilidade abaixo de 20, dano do mob no soco, habilidades no
  ataque (bola de fogo, flecha, veneno, teletransporte, explosão, grito
  sônico, etc.) e fraquezas (sol, água, fora d'água).
- Manifestos 3.0.0 -> 3.1.0 (UUIDs mantidos, motor mínimo continua 1.26.51).
  Nada da Rika foi alterado.


## v3.0.0 — 2026-12-14
A Rika não aparecia no celular quando o pacote ia sem textura, e a entidade não tinha navegação. Esta versão sobe em cima da v2.1.1 (texturas restauradas no repositório, validador e referências visuais) sem apagar essas pastas.

- Texturas da Rika, brilho, katana, ícones, orbe e partícula entram no `.mcaddon`.
- `movement.basic`, `navigation.walk`, `physics` e `jump` — ela anda, segue e bate.
- Família `monster` removida para ela não se atacar.
- Vida 2400 (1200 corações), sem barra de chefe. Se morrer, o script tenta trazê-la em 20 s.
- Orbe da Rika: bola 3D com o rosto, ícone redondo, abre o painel sem trapaca.
- Katana mais grossa: guarda, cabo, fio, energia e bainha que sai ao desembainhar. Dano 100.
- Painel: invocar, despedir no buraco de sombra, guardiã, voo olhando, gigante 5x, fúria em onda até 100 blocos, cura de 20 corações por 10 min, grito.
- Com ela viva, dano no dono é cancelado (exceto vazio). Outro jogador que bate é perseguido.
- Receitas tiradas do pacote e guardadas em `legado/`. Só criativo.
- Manifesto limpo, UUIDs iguais aos da v2 para o jogo atualizar o pacote velho. Motor mínimo 1.26.51. API 2.10.0 e server-ui 2.2.0.
- As fotos de referência em `docs/referencias/` ficam no repositório.

## v2.1.1 — 2026-12-14
- Corrigido `validate.py`, que apontava para um diretório inexistente fora do clone.
- Restauradas no repositório as texturas PNG, ícones e textura de partículas usados pelo Resource Pack.
- Alinhados manifestos, funções e pacote final em v2.1.1.
- Comandos do painel e das funções passaram a limitar a seleção à Rika mais próxima em um raio de 64 blocos.
- O script passou a contar apenas entidades Rika na mesma dimensão e próximas do jogador.

## v2.1.0 — 2026-12-12
Corrige os 3 problemas que o Jean achou testando no celular:
- **PROBLEMA 1 — modelo "quadrado e feio":** Rika de 55 → **~93 cubos** —
  queixo em 3 degraus, costelas nas costas, espinhos nas bochechas, ombros
  e cotovelos, 3º segmento de chifre com ponta roxa brilhante, moldura
  brilhante no núcleo do peito, pontas de garra estendidas, barbatanas na
  cauda. Honesto: o Minecraft Bedrock é voxel (não tem curva lisa) — o
  detalhe vem de muitos cubos pequenos + sombreamento por face.
- **PROBLEMA 2 — katana sumia na mão:** a causa era o attachable sem
  binding e sem animações de segurar — o modelo nunca era preso ao osso
  da mão e flutuava na origem da entidade (invisível em 1ª pessoa).
  Correção pelo método 2 da doc oficial (model binding): osso raiz
  "katana" com binding `q.item_slot_to_bone_name(context.item_slot)`,
  animações `hold_first_person` / `hold_third_person` (posições do exemplo
  oficial do wiki), `scripts.animate` por `is_first_person`, offsets
  neutros, geometria recentrada no punho (lâmina +Y, cabo -Y). A saya
  saiu do modelo segurado (katana desembainhada no combate).
- **PROBLEMA 3 — painel de verdade:** agora existe de fato — Scripting API
  estável (@minecraft/server 2.10.0 + @minecraft/server-ui 2.2.0, sem
  Beta APIs): `scripts/main.js` abre um formulário `ActionFormData` ao
  usar a Cabeça da Rika, com botões Invocar, Despedir, Seguir/Ficar,
  Voar comigo, Modo Gigante (liga/desliga), Modo Fúria (liga/desliga),
  Curar, Grito. Abre quantas vezes quiser; só a invocação tem 20 s de
  recarga; o item nunca é consumido (sem `entity_placer`, sem `cooldown`).
  Novos eventos `rika:stay` / `rika:follow` / `rika:ungiant` /
  `rika:unrage` e funções `rika/seguir`, `rika/ficar`, `rika/voar`.
  O `/function rika/painel` virou só a lista de comandos em texto.
- Manifestos em **2.1.0** (UUIDs mantidos; novo UUID só pro módulo script).

## v2.0.0 — 2026-12-12
Rebuild visual completo ("polish pass") sobre a v1.0.1, sem regredir nenhum fix:
- **Modelo da Rika refeito**: 14 → 15 ossos, 29 → 55 cubos — núcleo de energia
  amaldiçoada no peito, espinhos nos ombros, dentes superiores e inferiores,
  presa no queixo, pontas de chifre e de garra, cauda em 3 segmentos com
  ponta, anel na base enrolada. Proporções e orientação iguais às da v1.0.1.
- **Textura 256x256** (era 128x128): pintura por face com sombreamento,
  veias roxas, olhos vermelhos com pupila quente, boca escura.
- **Camada de brilho (emissive)**: segunda textura `rika_glow.png` com
  material `entity_emissive_alpha` (padrão olhos-do-enderman) — núcleo,
  olhos, pontas de chifre/garra, veias da cauda e anel da base brilham no escuro.
- **Katana refeita**: pomo dourado, faixas no cabo, aro dourado na guarda,
  fio da lâmina (hamon), cordão branco na saya; textura 64x64; novos
  offsets de mão (1ª pessoa rotação -90°, escala 1.0).
- **Ícones 32x32** redesenhados (katana e cabeça) e **pack_icon novo**
  (rosto da Rika + katana + título).
- **Animações reescritas**: `catmullrom` (suavização) nos loops, movimento
  secundário (chifres, cauda em 3 partes, garras), `emerge` em 3.5 s com
  subida em estágios (base → cauda → corpo), grito com braços erguidos +
  tremor, ataque com preparação e recuo, `blend_transition` em todos os
  estados do controlador. Grito agora toca de verdade quando a Rika ruge
  no Modo Fúria (`query.is_roaring`).
- **Partículas customizadas**: `rika:cursed_flame` (brasas roxas subindo) e
  `rika:cursed_burst` (explosão roxa), ligadas às animações (invocar, grito,
  ataque, despedir) via locators e às funções via `/particle`.
- **Sons em camadas**: wither + ghast + ender dragon + warden nas funções;
  sons também nas animações (invocar, grito, ataque, despedir).
- **Painel refeito**: `/function rika/painel` com seções, símbolos ◆ ★ ● e cores.
- **Correção herdada da v1**: `minecraft:obsidian_glow_dust` não existe —
  o nome certo é `minecraft:obsidian_glow_dust_particle` (a v1.0.1 chamava
  o nome errado e a partícula simplesmente não aparecia).
- Manifestos em **2.0.0** (UUIDs mantidos). `.mcaddon` novo:
  `RIKAR-0neajx-v2.0.0.mcaddon` (o v1.0.1 continua guardado).

## v1.0.1 — 2026-12-12
Correção dos itens invisíveis / sem funcionar (testado no celular do Jean na v1.0.0):
- **ERRO 1 — `item_texture.json` no lugar errado**: estava na raiz do pacote de recursos; o Bedrock só lê `textures/item_texture.json`. Os ícones `rika_katana` e `rika_cabeca` nunca eram registrados — por isso os dois itens eram invisíveis no inventário, na hotbar e na mão. Movido para o lugar certo.
- **ERRO 2 — `minecraft:creative_category` inválido**: componente da era 1.16.100 que não existe no formato 1.20.80 — o item era rejeitado por inteiro (nem `/give` funcionava). Removido dos dois itens; o `menu_category` da descrição já coloca eles no Criativo.
- **ERRO 3 — `minecraft:spawn_egg` inválido**: componente que não existe no formato atual — a cabeça não invocava nada. Trocado por `minecraft:entity_placer` (o jeito atual de ovo de invocação), com evento de invocação próprio.
- **Controle remoto da cabeça (novo)**: usar a cabeça no chão invoca a Rika e mostra o painel de controle na tela; segurar a cabeça na mão e pressionar e segurar na Rika despede ela (ela afunda na sombra). Nova função `/function rika/painel` mostra todos os comandos na tela.
- **Rika não some mais de longe**: adicionado `minecraft:persistent` (ela é da família "monstro" e despawnava quando o jogador se afastava).
- **Entidade atualizada para o formato 1.20.60** (o `queue_command` usado pelo painel só saiu do experimental nessa versão).
- **Adicionado `texts/languages.json`** (sem ele os arquivos .lang podiam não carregar).
- Itens agora usam o ícone 2D garantido no inventário/hotbar; a katana 3D continua no attachable na mão.
- Não precisa mais ligar "Holiday Creator Features" — o formato usado é estável. Cheats continuam necessários para as funções.

# CHANGELOG — RIKAR 0neajx

## v1.0.0 — 2026-12-12
Primeira versão completa, para Minecraft Bedrock 26.70 (Deep Freeze).
- Katana da Rika 3D (cabo vermelho 12v, guarda dourada 4x4, lâmina 28v, saya preta, 42v/1,2 m) — dano 100.
- Cabeça da Rika — invoca a Rika (recarga 20 s).
- Rika: vida 2000 (1000 corações), dano 60, imune a fogo, voa, te segue e te protege de mobs e jogadores.
- Animações: idle, andar, voar, ataque de garra, grito, emergir do chão, guarda enrolada, afundar.
- Domar com a katana; montar nela (voo/carregar); Modo Gigante (2.5x, 4000 de vida, dano 150); Modo Fúria (dano 200 + rugido).
- Cura: +20 corações de absorção por 10 minutos (`/function rika/curar`).
- Receitas de sobrevivência muito difíceis (Netherite + Estrela do Nether + Totem + Cabeça de Dragão).
- Rika dropa a cabeça ao morrer (dá pra invocar de novo).
- Sons: apenas sons originais do Minecraft (`mob.ghast.scream`, `mob.enderdragon.growl`, `mob.ghast.moan`, `mob.wither.spawn`).
