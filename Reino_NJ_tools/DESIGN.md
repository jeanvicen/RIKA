# Reino da Noite: documento de design

Autor do mod: **0neajx**. Alvo: Minecraft Bedrock no celular, 1.26.30 ou mais novo, API estável (`@minecraft/server` 2.8.0, `@minecraft/server-ui` 2.1.0), sem experimentos e sem `player.json`.

## A ideia em uma frase

O jogo anda e bate; o script pensa. O caminho, o pulo, a porta e o golpe ficam com o motor nativo, que é em C++ e barato. O script só decide **quem** persegue **o quê**, e quebra ou põe bloco quando o caminho nativo empaca.

## O que é nativo, o que é script, o que não dá

| Pedido | Como |
|---|---|
| Andar, nadar, subir degrau, abrir e quebrar porta | **Nativo**: `navigation.walk` (`can_break_doors`, `can_open_doors`) |
| Golpe, fuga, perseguição | **Nativo**: `melee_attack`, `avoid_mob_type`, `nearest_attackable_target`, ligados e desligados por evento |
| Armadura e arma visíveis | **Nativo** no desenho (`enable_attachables`), **script** na troca: mob não tem `equippable` na API, então entra por `replaceitem` |
| Queimar no sol, capacete protege | **Nativo**: `burns_in_daylight` |
| Visão sem atravessar parede | **Script**: raio da cabeça do mob à sua, com ângulo, luz e agachar. Vidro não tapa |
| Barulho, parede abafando, pegadas | **Script**. O nativo (`vibration_listener` + `suspect_tracking`) é o do Warden e não avisa o script nem deixa regular por ação |
| Esquadrão, memória, aviso, cerco | **Script** |
| Quebrar parede, ponte, pilar, escada, túnel | **Script**. `break_blocks` quebra tudo que encosta, sem tempo e sem escolha; `place_block` é o do Enderman, aleatório |
| Muito longe, só dados | **Script**: o esquadrão vira um registro de poucos números e volta com a mesma vida |
| Vilas, reinos, guerras, Nêmesis | **Script** (F3 e F4), com construções em `system.runJob` fatiado |
| Flecha prevendo movimento | **Script** calcula, projétil **nativo** (F2) |
| Cutscene de chefe | **Script**: `camera.setCamera`, com botão de pular (F4) |

### Impossível ou limitado na API estável

1. **Mandar o mob andar até um ponto.** Não existe `moveTo`. Contorno: uma entidade invisível ("isca") que ele persegue. Uma por esquadrão.
2. **Escolher o alvo direto.** Contorno: a etiqueta `reino_visto` no jogador. No multiplayer a etiqueta é uma só: quem já está caçando enxerga qualquer jogador marcado, mesmo que outro esquadrão o tenha visto.
3. **Rachadura no bloco enquanto o mob minera.** A API não desenha. Há som e animação no lugar.
4. **Ler o FPS.** O script só mede ticks (a simulação). Os quadros por segundo quem vê é você.
5. **Mob abrir inventário ou usar bancada de verdade.** Será simulado: gasta o recurso que ele juntou, com animação e som.
6. **IA por trás de chunk descarregado.** O padrão são 4 chunks (64 blocos) de simulação. Por isso a camada de dados.
7. **Centenas de mobs com IA completa no celular.** Não é o script que trava, é o pathfinding e o desenho. Por isso limite e ondas.

## Camadas

| Distância | O que roda | Frequência |
|---|---|---|
| até 32 | visão com 2 pares de olhos em rodízio, fuga, obras, cerco | a cada 10 ticks |
| 32 a 60 | visão com 1 par, memória, aviso | a cada 40 ticks |
| mais de 60 | sem corpo, só números | a cada 30 ticks |

Volta a ter corpo entre 20 e 46 blocos. A folga entre 46 e 60 evita ficar piscando entre camadas.

**Orçamento:** 3 ms por tick. Estourou, o resto do pensamento passa pro próximo tick e quem ficou pra trás vai primeiro. No máximo 4 obras ao mesmo tempo e 1 nascimento a cada 2 ticks.

## Estados do esquadrão

`patrulha` → ouviu, ou um aliado avisou → `investiga` → viu → `caca` → perdeu de vista → `investiga` (último lugar, depois as pegadas) → a memória acabou → `patrulha`.

Por cima disso, cada um decide sozinho: abaixo de 35% de vida recua, se cura e volta (o bruto não recua). O recado a aliados demora 1 segundo e leva o lugar, não a visão.

## Regras que não se quebram

- Bloco com inventário (baú, barril, fornalha, shulker) **nunca** é quebrado. O mob abre o buraco do lado.
- Destruição respeita o ajuste do menu e a regra `mobGriefing`.
- Nenhum mod existente, `player.json` ou mob do jogo é alterado.

## Fases

| Fase | Entrega | Está no protótipo? |
|---|---|---|
| **F0** | medir travamento | sim, é esta |
| **F1** | cérebro, zumbis, barulho | base pronta: 5 dos 8 zumbis. Faltam escalador, cuspidor, médico e furtivo (o soldado é extra), coletar recurso, escudo, poção, maçã |
| **F2** | esqueletos, creepers, aranhas | não |
| **F3** | construção e vilas | só obra de ataque (ponte, pilar, escada, túnel) |
| **F4** | reinos, Rei, chefes, Nêmesis, Lua de Sangue | não |
| **F5** | demais mobs, animais, novas criaturas | não |

"Todos os mobs" será por espécies próprias do Reino que tomam o lugar das do jogo quando nascem. Assim o mod não sobrescreve arquivos do jogo nem briga com os seus outros mods.

O resultado da medição no seu celular decide o limite padrão e quanto de cada fase cabe. Se ficar abaixo de 12 mobs lisos, o plano muda: menos corpos e mais simulação em dados.

## Referências

- Microsoft Learn: [componentes de entidade](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/), [system.run e runJob](https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/system-run-guide)
- [Bedrock Wiki: desempenho de add-on](https://wiki.bedrock.dev/meta/addon-performance)
- Mods estudados pela ideia, sem copiar código: [AI Improvements, Hivemind](https://www.curseforge.com/minecraft/mc-mods/ai-improvements-hivemind), [Swarm Mobs](https://www.curseforge.com/minecraft/mc-mods/swarm-mobs), [Automatas](https://www.curseforge.com/minecraft/mc-mods/automatas) (Java), [Smart AI Mobs Zephyr](https://www.curseforge.com/minecraft-bedrock/addons/smart-ai-mobs-zephyr), [Mob AI Tweaks](https://www.curseforge.com/minecraft-bedrock/addons/mob-ai-tweaks-bedrock-edition) (Bedrock)

## Ferramentas

- `gerar.py`: gera entidades, modelo, animações, sons e o `.mcaddon`. A textura do zumbi é a do próprio jogo, lida pelo caminho.
- `validar.py <bedrock-samples>`: schemas oficiais e referências cruzadas.
- `testes/rodar.py <bancada>`: cenários no servidor oficial, com jogador simulado. Os testes usam API beta só na bancada; não entram no pacote.
