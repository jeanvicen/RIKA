# Mahoraga NJ — Análise total do original (Java) + plano de conversão Bedrock

Fonte: `mahoraga-0.4.3_0_nqef.jar` (19 MB, 973 arquivos), extraído em `analysis/mahoraga-orig/`.
Decompilação: CFR 0.152 + Temurin JDK 17 (baixados para /tmp). Classes-chave lidas de verdade:
`MahoConfig`, `BalanceConfig`, `FormBalance`, `CombatBalance`, `RitualBalance`,
`GateBalance`, `Skills`, `WorldSlash`, `BossWorldSlash`, `Skins`, `MahoragaEntity`
(parcial), `lang/en_us.json` (1301 chaves, lidas todas), `sounds.json`, `jjc_moves.txt`.

## O original

- **Mahoraga Modulo (JJK) v0.4.3**, NeoForge (javafml, loader 47+), Minecraft 1.20.1,
  autor "L", modId `mahoraga`, licença All Rights Reserved. 785 classes em
  `com/madman/mahoraga/`. GeckoLib (modelos/anim) + 21 Mixins de servidor e 12 de
  cliente + shaders próprios (`fx_premul`, `fx_screen`).
- Descrição: "Find the Eight-Handled Wheel, summon the Divine General alone, tame
  it, and become it: adaptation, the Sword of Extermination and the World Slash."

## Como se joga no original (o loop)

1. **Achar a Roda de Oito Cabos (Eight-Handled Wheel)**: baús (chance x1.0),
   ou vencendo um Shadow Gate quando ninguém no grupo tem o poder (3/6/10%
   conforme a raridade), ou com a Black Wheel (1,5% por baú).
2. **Invocar (ritual)**: segurar a roda e usar — canto de 60 ticks, o General
   nasce numa cinemática (~590 ticks), dentro de uma barreira de 20 blocos.
   O ritual é SOLO: se outra pessoa entrar, ele fica "void" (não doma ninguém,
   o General luta com todos). Morrer no ritual = perde a roda. Sair da barreira
   = ritual quebrado, roda perdida.
3. **Domar**: derrubar o corpo do General — o corpo cai, mas a RODA é o
   verdadeiro eu dele (WHEEL_HP 30; boss 90). Quebrar a roda antes do corpo
   regredir (REGROW 100 ticks, máx. 340) = domado. Se o corpo regredir, luta
   de novo. Fases do boss: fase 2 com 66% de vida, fase 3 (enfurecido) com 33%.
4. **Transformar**: quem domou pode virar o Mahoraga (tecla Transform). Medidor
   de energia amaldiçoada: 60 s de forma com o medidor cheio, recarrega 60 s
   como humano, precisa de no mínimo 25% para transformar. Na forma: +20 de
   vida, +45% de velocidade, hitbox 1,4 x 3,6, olho a 3,3, modelo 5,2 blocos
   de altura (escala 1,5x), pulo duplo, queda segura até 6 blocos, dash.
   Morrer não tira o poder (config); a Black Wheel solta o vínculo.
5. **Invocar o aliado**: como humano, Shift + tecla = chamar o General
   domado para lutar ao lado (modos: Passivo, Guarda, Hostil, Berserk) ou
   mandar de volta. Ele pode carregar o jogador.

## Adaptação (o coração do mod)

- A roda tem **8 raios** (spokes) no máximo; cada coisa que machuca o jogador
  vira um raio. Cada raio tem **4 estágios** (25% de resistência por estágio);
  **100% = imunidade total** (sem dano, sem empurrão, sem recuo).
- Modo Auto (padrão): a roda trabalha no que mais machucou nos últimos 8 s,
  um por vez; o resto fica lembrado. Modo Foco: trava num alvo só (x1,5).
  Pins nunca são esquecidos; "drop-first" é esquecido primeiro quando a roda
  enche. Grupos irmãos: um a 100% faz os outros começarem com 25%.
- Bônus de ataque: cada volta dá +dano contra aquilo (até +50%, com retorno
  decrescente). Completar uma adaptação cura na hora (partes cortadas regredem).
- Tipos mapeados (kinds): slash (espada/garra/machado), blunt (punho/pesado/
  investida), pierce (flecha/magia/tridente), fire (+ soul fire), explosion
  (+ energy), fall, lightning, poison, freeze, knockback, magic (fangs/laser/
  potion/wither), sonic, thorns, drown, env (cold/dark/heat/ice/lava/snare/
  sticky/water), blood, curse, darkness, earth, energy, light, mind, shadow,
  bind, drain (armor/attack/attack_speed/heal/health/life/speed).
- Se voltar a humano, a adaptação é apagada (config `keepAdaptation` = false
  por padrão). World Slash é aprendido ao adaptar 100% a slashing.

## Habilidades (forma) — cooldowns em ticks (20 ticks = 1 s)

| Habilidade | Cooldown | Efeito (original) |
|---|---|---|
| Divine Combo | 0 | soco, jab, chute, corte; launcher; soco carregado; investida; varredura; combo aéreo; dive slam |
| Sword of Extermination | 120 (6 s) | corte sagrado largo; 3x dano + fogo contra mortos-vivos e amaldiçoados; Sprint = Piercing Thrust (~8 blocos); Shift = Spin Slash (~5 blocos) |
| Punch Barrage | 420 (21 s) | tempestade de punhos fantasmas, alvos presos, golpe final mais forte por punho acertado |
| Roar / Ground Pound | 200 (10 s) | provocação: mobs hostis num raio de 32 blocos (24 acima, 12 abaixo, através de até 3 blocos) viram contra você; 15 s de cooldown (config) |
| Shadow Dash | 60 (3 s) | dash rápido, intangível por 0,2 s; mais um no ar |
| Shadow Dive | 260 (13 s) | mergulho na sombra |
| Grab | 30 (1,5 s) | levanta o mob na frente (sem dano), arremessa ou bate no chão; gigante demais = monta nele |
| World Slash | 40 (2 s) + 100 de medidor | corte que atravessa o mundo: 64 blocos de comprimento, 48 de largura, dano base 40 + 4 por estágio; cada acerto +5% de dano e +5% de tamanho; errar tira 20% do bônus; céu se divide no corte |
| Black Flash | — | chance de um soco virar Black Flash (2,5x, vermelho/preto); o item Black Flash Knuckle liga 100% |
| Guarda/Parry/Clash | — | segurar guarda bloqueia 100% da frente; medidor de guarda; parry na janela de 5 ticks; clash quando os golpes se encontram |

Outros: Ruin Charge (investida de ombro ~10 blocos, custa 2 de 3 cargas de dash),
Ground Rip (arranca um pedaço do chão e arremessa), Wall Climb (escala paredes),
Riding (montar gigantes), Quick Cleave (corte pequeno, 12 blocos), Wheel of
Blades (giro com a espada), Flash Draw, Forced Turn (gastar medidor para girar
a roda agora), Counter Stance, Exorcising Slash, Rising Fist, Grab and Drag.

## Skins (33)

- **Comuns (peso 10)**: red, green, stone, wood, dirt, cherry, ice.
- **Raras (peso 5)**: gold, black, diamond, creeper, skeleton, glass, amethyst,
  netherite, kintsugi, ruin, villager, copper, ender, abyss, storm, shirotsuyu,
  obsidian.
- **Lendárias (peso 2)**: alienx, slime, zombie, fire, warden, majin, suit,
  knight, saltmoor.
- Skin Roulette: 4% por baú; girar = 50% de chance de "salt" (nada, cápsula
  gasta); skin repetida devolve a cápsula. Skin Master Key (criativo) libera
  todas. Troca de skin no menu (Settings), com preview 3D.

## Shadow Gates (portais sombrios)

- Nascem sozinhos à noite, a 1500+ blocos do spawn, 12% por rolagem de 60 s,
  no máximo 2 abertos; fecham ao amanhecer. Dentro há um General selvagem
  com uma skin da raridade do portal. Vencer = a skin + chance de Skin
  Roulette (30/60/90%) + chance da Roda (3/6/10% se ninguém tem o poder) +
  chance de Unbinding Talisman (2/5/7%). Gate Seals (criativo) abrem um
  portal da raridade na hora.

## Binding Vows (votos) — ~26

Ceaseless, Quick Climb, Fast Wheel, Fleet, Foresight, Forewarned (começa 50%
adaptado ao primeiro atacante), Guard Breaker, Heavy Hand, Last Stand, Long
Memory, Mending Turn, Pack King (+60% de vida por jogador extra), Piercer,
Quake, Quick Study, Relentless, Second Life (cai e levanta com metade da
vida), Shadow Twin, Steady Guard, Swift Slash, Thick Hide, Undying,
Unflinching, Unshakable, Mounting Wrath + Calamity Vows. Pontos de voto
ganhos no progresso; Unbinding Talisman reseta tudo.

## Shikigami

- **Divine Dogs** (preto e branco) e **sapo (toad)**: nascem no ritual
  (slots ao redor do invocador) e podem lutar ao lado. Modelos próprios
  (`divine_dog.json`, `toad.json`) com animações de nascer, uivar/coaxar,
  sentar e afundar na sombra.

## Itens (11)

`eight_handled_wheel`, `black_wheel`, `skin_roulette`, `skin_key` (teste),
`vow_reset` (Unbinding Talisman), `gate_seal_common/rare/legendary`,
`mahoraga_spawn_egg` (spawna o boss para lutar, sem dar poder), `op_wheel`
(teste: doma tudo, 100% em tudo, transforma), `op_plain_wheel` (teste:
transforma sem limite de tempo), `black_flash_test` (Black Flash Knuckle).

## Config (padrões, MahoConfig)

deathRemovesPower false; onePowerPerWorld false; keepAdaptation false;
pieceHeadMoves false; anonymousForm true; worldSlashNoGauge false;
landingDamage true; landingKnockbackOnly false; multiplicadores 1.0;
blackWheelChance 0.015; skinRouletteChance 0.04; salt 0.5; gates: enabled,
1500 blocos, 60 s, 0.12, máx. 2, wipe 5 s; fases 0.66 / 0.33.

## O que o Bedrock NÃO consegue fazer igual (e como foi adaptado)

- **Mixins (21 servidor + 12 cliente)**: impossível no Bedrock. Os efeitos
  deles (dano adaptado, anonimato, selo de inventário, câmera) foram
  recriados com Script API (`@minecraft/server` 2.10.0) e eventos.
- **Shaders próprios** (fx_premul/fx_screen: zoom de acerto, céu dividido):
  impossível. Substituído por partículas, títulos e sons.
- **Trocar o modelo do jogador**: o Bedrock não troca o modelo do player.
  A transformação usa um boneco (puppet) do Mahoraga sincronizado com o
  jogador (mesma técnica do Morph NJ): jogador invisível + entidade que
  copia posição/rotação, com o nome escondido.
- **HUD customizado** (barras, medidor de guarda, roda de adaptação): o
  Bedrock não tem HUD custom; usa actionbar, títulos e o painel ActionForm.
- **Teclas (keybinds)**: não existem no celular; habilidades vão para o
  painel e para o uso de itens (espada, roda).
- **Preview 3D de skin no menu**: ActionForm não mostra modelos 3D; a
  escolha é por nome/raridade e a skin aparece no boneco/boss.
- **Desmembramento por partes** (cabeça/torso/pernas cortados, regrow):
  simplificado para a fase da roda (corpo cai → roda com vida → quebra).
- **Montar gigantes com medidor de equilíbrio**: simplificado para Grab
  (levantar/arremessar) sem o minigame de equilíbrio.
- **Compat Jujutsu Craft** (`jjc_moves.txt`): não existe JJC no Bedrock;
  a tabela foi registrada e descartada.
- **Tailandês** (`th_th` + fonte thai): fora do escopo; textos em pt-BR.
- **Texturas 4096x4096**: reduzidas para 1024x1024 (UVs escaladas 2x) para
  caber no celular; o .mcaddon final fica com ~6-8 MB em vez de 19 MB.
- **Animações GeckoLib**: convertidas para o formato Bedrock 1.10.0; easings
  descartados (Bedrock não suporta), interpolação linear.
- **Dimensão Shadow Realm**: não recriada; o Shadow Gate vira uma arena
  com barreira no mundo normal (o General selvagem luta lá dentro).
- **Anonimato** (nome some, chat mostra "Divine General"): o Bedrock não
  muda o nome do jogador; o nome some só enquanto transformado (nameTag
  escondido no boneco).

## Controles: PC (original) → CELULAR (Mahoraga NJ) — regra do Jean

O mod roda NO CELULAR: nenhum controle pode depender de teclado de PC.
Tudo funciona por itens usáveis + ActionForm (menu real) + botões na tela.
Comandos de chat NÃO são o jeito principal de usar nada.

| Ação no original (PC) | Como se faz no celular (Mahoraga NJ) |
|---|---|
| Tecla Transform (transformar / voltar) | Usar a **Roda de Oito Cabos** abre o menu → botão **Transformar** / **Voltar ao normal** |
| Tecla Menu (status menu) | Usar a **Roda de Oito Cabos** abre o menu principal (Status, Transformação, Habilidades, Adaptação, Skins, Votos, Aliado, Portais) |
| Teclas 1-9 (habilidades) | Menu **Habilidades**: cada habilidade é um botão; tocar lança ela (se transformado e sem cooldown) |
| Tecla Adapt (roda de adaptação) | Menu **Adaptação**: botões Auto/Foco + lista dos tipos adaptados (tocar = focar, segurar não existe no touch — usar botões Fixar/Esquecer) |
| Shift + tecla (chamar o General aliado) | Menu **Aliado**: botões Chamar / Mandar de volta + modos (Passivo, Guarda, Hostil, Berserk) + Carregar |
| Tecla Roar | Menu **Habilidades** → botão **Rugido** |
| Segurar botão direito (guarda) | Menu **Habilidades** → botão **Guarda** (liga/desliga; enquanto ligada reduz o dano em 85%) — não há "segurar" no touch |
| Shift + mover (slide), pulo na parede | Botões no menu Habilidades: **Dash Sombrio**, **Investida Ruína**; escalar parede não tem equivalente de touch (fora do escopo v1.0.0) |
| Comandos (/mahoraga, /adapt) | Não são o jeito principal; só existem `/function maho/dar_itens` (dar os itens) e `/function maho/ajuda` como conveniência |
| Skin Roulette (usar o item) | Usar o item **Skin Roulette** (abre o resultado na tela) |
| Gate Seal (usar o item) | Usar o item **Selo do Portão** (abre o portal na frente) |
| Black Wheel (segurar para usar) | Usar o item **Black Wheel** (abre confirmação no menu) |
| OP Wheel (usar) | Usar o item: transforma na hora (criativo/operador) |
