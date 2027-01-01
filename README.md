# 7 Pecados NJ v3.0.0 — King, Merlin e seis heróis originais

Mesmos UUIDs do Chastiefol NJ: instalar por cima atualiza. A Chastiefol continua baseada no mod de
**Embermora Studio**, com autorização do criador.

- Arquivo final: `arquivos/Sete-Pecados-NJ-v3.0.0.mcaddon`
- API estável: `@minecraft/server` 2.10.0 + `@minecraft/server-ui` 2.2.0, `min_engine_version` 1.26.51

## Personagens

| Quem | O que faz | Item da cabeça (receita) | Arma |
|---|---|---|---|
| King | Chastiefol, asas, Disaster | 7 lãs verdes + 1 esmeralda (vão embaixo, no centro) | Lança do King |
| Merlin | 16 magias, Infinity | 4 lãs roxas + 1 fragmento de ametista | Morning Star Aldan |
| Serra | gigante de 1,8 a 17,5 blocos | pedra, esmeralda, pedra / pedra, vão, pedra | Pilão de Basalto |
| Zênite | de dia tem a altura de um Iron Golem (2,9) | cobre, girassol, cobre / cobre, vão, cobre | Machado Alvorada |
| Cinzal | o corpo sempre volta | bebe a Taça da Brasa Eterna: 5 ouros + 1 maçã dourada, em taça | Ceifa de Osso |
| Ciro | contra-ataque e raio | pena, para-raios, pena / 3 couros | Lâmina Fulgor |
| Íris | lê e embaralha a mente | ametista, vidro, ametista / 3 vidros | Arco Prisma |
| Aurora | cura e asas de luz | pena, vão, pena / lã, pó de glowstone, lã | Lampião do Amanhecer |

Agachar 2x com a arma na mão escolhe o poder; com a mão vazia abre tudo (formas, tamanho, roupas).
Os itens não se perdem ao morrer e voltam se forem apagados.

Operador: `/scriptevent nj7p:dar serra`, `nj7p:tirar serra`, `nj7p:esquiva 50`, `nj7p:destruir on` ou `off` (quebra do cenário).

## Limite conhecido

O tamanho usa um `player.json` próprio. Outro mod que também troque o `player.json` disputa o lugar: vale o que
estiver mais acima na lista de pacotes, e o gigante pode não crescer.

## Arquitetura

- `scripts/nucleo/`: itens, painéis, voo, esquiva, combate, estrago do cenário, tamanho, roupas e `kit.js` (a ficha de um personagem).
- `scripts/pecados/<nome>/`: só o que é daquele personagem. `_modelo.js` tem o passo a passo do próximo.
- `Sete_Pecados_NJ_tools/`: `herois_dados.py` e `modelos_herois.py` descrevem os heróis, `pacote.py` gera tudo,
  `icones_herois.js` faz os ícones e `valida.py` confere.

## Testes da v3.0.0

Servidor oficial do Bedrock (1.26.71) com jogadores simulados: itens, todos os poderes, formas, tamanhos medidos,
volta da morte e esquiva. **Falta o teste no jogo de verdade**: o servidor não mostra a parte visual.

---

# Monarca das Sombras NJ v1.0.0

Coroa, orbe e um exército de sombras que fica salvo no jogador. Autor: 0neajx. API estável, sem experimentos e sem `player.json`.

- Arquivo final: `arquivos/Monarca-das-Sombras-NJ-v1.0.0.mcaddon`
- `Monarca_NJ_BP/scripts/`: `arsenal.js` (o que fica salvo), `sombras.js` (nascer, obedecer, lutar), `levante.js`, `poderes.js`, `sistema.js`, `menu.js`, `cena.js`, `itens.js`. `dados.js` é gerado.
- `Monarca_NJ_tools/`: `gerar.py` faz entidades, modelos, peles, animações, partículas e ícones; `sons.py`, os sons; `capa.py`, as imagens; `valida.py` confere tudo; `pacote.py` fecha o arquivo.
- Pegadinha: nunca remova um grupo de componentes com `minecraft:movement` sem pôr outro no lugar. A criatura fica com velocidade zero.

# Histórico — Chastiefol NJ (até a v1.8.1)

O que está abaixo é da época do mod antigo. Onde houver diferença, vale o que está acima.

Versão NJ da Lança Espiritual Chastiefol (Os Sete Pecados Capitais), feita a partir
do mod original **Chastiefol v1.7.15, de Embermora Studio** — com autorização do
criador para criar uma versão por cima e devolver para ele atualizar.

- Pacotes: `Chastiefol_NJ_BP/` + `Chastiefol_NJ_RP/`
- Arquivo final: `Chastiefol-NJ-v1.8.0.mcaddon`
- Alvo: Minecraft Bedrock celular (Play Store), versão 26.70
- API: `@minecraft/server` 2.10.0 + `@minecraft/server-ui` 2.2.0 (estável, sem Beta)
- Namespace interno: `njking:` (o original usa `king:` — os dois podem ficar
  instalados juntos sem conflito)

## Novidades da v1.8.0 (urso 100% ORIGINAL + Flor do Tempo consertada, 2026-12-19)

1. **Urso de Musgo — RESTAURADO 100% AO ORIGINAL (o Jean pediu).** Depois de 7 versões tentando "consertar" o urso grudado, ele volta exatamente como no mod original do amigo dele: `moss_bear.json` original (com `follow_owner` — prioridade 5, velocidade 1,2, começa a 9 blocos, para a 3 — + `look_at_player` + `random_stroll` 0,6 + `tameable`) e todo o código do urso no `main.js` original (nasce a 2,5 blocos à frente com `safeFront`, coleira de 28 blocos com anel de retorno a 1,5 bloco, resgate do vazio para a posição do dono, respawn na morte no mesmo lugar). Todas as invenções NJ do urso foram removidas: `safeBearSpot`, guarda de visão, `avoid_mob_type`, `BEAR_LOST = 150`, `farBearSpot`, nudge/`applyImpulse`, resgate de sufoco. Nenhum outro sistema foi tocado (domo, domínio, Parar o Tempo e as outras formas intactos). **Limite honesto:** o "grudado" É o comportamento original por desenho — o urso é um pet seguidor que fica a 3-9 blocos do dono. Se ele continuar parecendo grudado, é assim que o mod original funciona.
2. **🌻 FLOR DO TEMPO CONSERTADA (causa raiz real).** O Jean disse que a flor gigante não aparecia ao ligar o Parar o Tempo. A causa: o spawn da flor chamava `summon(dim, T.flower, loc)` **SEM o 4º argumento (o jogador)** — aí o `bind()` quebrava com `TypeError` em `player.id` (o erro era engolido em silêncio pelo `try/catch`), a flor nascia **SEM a tag de dono** e a limpeza de órfãos (que apaga toda entidade de forma sem tag de dono, a cada 100 ticks) **apagava ela em até 5 segundos**. Pior: a checagem de 2 em 2 ticks procurava flores COM a tag, não achava nenhuma e spawnava outra — que também era apagada. Correção: os dois spawns agora passam o jogador (`summon(..., player)`), então a flor nasce com a tag `owner_<id>`, a limpeza deixa ela em paz, `st.flowerId` é registrado e ela some direito quando o tempo volta. De quebra, o `bind()` agora não quebra mais se alguém chamar `summon` sem dono. **Como testar:** ativa o Jardim de Pólen, usa o item Poderes do Domínio → ⏱ Parar o Tempo — a Flor do Tempo (girassol gigante com relógio de ponteiro girando) tem que estar no meio do domo, e ficar lá os 30 segundos inteiros até o tempo voltar.

## Novidades da v1.7.0 (urso pet livre NPC + Parar o Tempo com Flor do Relógio, 2026-12-18)

1. **Urso de Musgo — PET LIVRE NPC de verdade (causa raiz REAL, comparando com o MOD ORIGINAL).** O Jean testou a v1.6.0 e disse que NADA mudou — o urso continua preso nele — e pediu para pesquisar o mod original. A comparação direta, linha por linha, achou: **NO ORIGINAL o urso TEM `minecraft:behavior.follow_owner` (prioridade 5, velocidade 1,2, começa a 9 blocos, para a 3) + `tameable` + `tame()` no `bind()` + coleira de 28 blocos (anel a 5) + nasce a 2,5 blocos à frente.** Ou seja: no original o urso é, POR DESENHO, um pet seguidor que fica grudado a 3-9 blocos do dono — o "grudado" É o comportamento original. A NJ v1.1 tirou o `follow_owner` e a coleira foi para 80, mas o urso é um GIGANTE (modelo com ~2,8 blocos de comprimento, focinho a 1,8 blocos à frente / 3,0 evoluído, 2,1 blocos de altura / 3,6 evoluído, caixa de colisão 1,9×2,1 / 3,2×3,6) e o `random_stroll` só passeia ~10 blocos ao redor de onde ele está. Todas as medidas de distância eram da ORIGEM da entidade — um urso "a 6 blocos" está VISUALMENTE a 2-4 blocos, e na câmera de terceira pessoa do celular ele enche a tela. No campinho onde o Jean testa, o urso nunca sai de perto. Na v1.6.0 não restava NENHUM teleporte puxando o urso — o "grudado" era tamanho + passeio curto, não teleporte. **Correção estrutural (mecanismo vanilla, sem teleporte):** o urso agora tem `minecraft:behavior.avoid_mob_type` no `moss_bear.json` (prioridade 6, igual ao da jaguatirica) — quando NÃO está lutando, ele mesmo ANDA para longe de qualquer jogador a menos de 12 blocos; lutando, o `melee_attack` (prioridade 4) vence e ele ataca; sem alvo, o `avoid` (6) vence o `random_stroll` (8) e ele mantém distância. E a **coleira de script ACABOU para o urso**: sem anel de retorno, sem empurrão, sem nudge. Ele só é movido se estiver PERDIDO (mais de 150 blocos ou noutra dimensão — volta LONGE, a 25-30 blocos, num ponto livre fora do cone de visão, nunca perto) ou sufocando (sobe até o primeiro ponto livre; o resgate agora checa peito/cabeça, não o bloco dos pés, que é o chão). Resgate do vazio e respawn na morte continuam (longe do dono). O combate não mudou: passeia sozinho, ataca monstros por perto (`nearest_attackable_target` 20 blocos) e defende o Jean quando alguém ataca ele (`owner_hurt_by_target` / `owner_hurt_target`).
2. **NOVO — ⏱ PARAR O TEMPO (o Terremoto foi REMOVIDO por completo).** O Jean pediu: tira o terreno/terremoto, bota um poder que paralisa o tempo lá dentro. O item **Poderes do Domínio** continua, mas o menu agora tem só o **⏱ Parar o Tempo**. Ao ativar, o tempo PARA dentro do domo (25 blocos normal / 50 evoluído): **ninguém lá dentro consegue se mexer** — nem os outros jogadores, nem os mobs (lentidão/fraqueza/fadiga no máximo + a posição travada: se tentar andar, pular ou cair, volta para o ponto congelado; e jogador congelado não quebra nem coloca blocos). **SÓ o tempo do Jean continua:** ele anda, voa e bate normal. **Todo dano que ELE der durante a pausa fica GUARDADO:** o alvo não perde vida na hora (a vida volta na hora) e o dano é somado por alvo; **quando o tempo volta, tudo é aplicado de uma só vez** no alvo (os socos que ele der durante a pausa atingem de verdade quando o tempo resume). O poder é um alternar: ativa para parar, usa o item de novo para voltar o tempo — e **volta SOZINHO depois de 30 segundos** (segurança, para o tempo nunca ficar parado para sempre). Trocar de forma, morrer ou sair do mundo também volta o tempo. **Limites honestos:** os congelados ainda conseguem OLHAR ao redor (a câmera não trava pela API) e abrir inventário/chat — só o corpo para, não a tela; dano de ambiente (fogo, afogamento) continua valendo para os congelados, só o dano do Jean é guardado; o dano guardado só vale para alvos DENTRO do domo no momento do golpe.
3. **NOVO — 🌻 FLOR DO TEMPO (flor grandona com relógio de ponteiro no meio do domo).** Quando o Jean liga o Parar o Tempo, nasce no MEIO DO DOMO uma **Flor do Tempo** — entidade com modelo 3D próprio (`geometry.njking_flor_tempo`, 20 bones, 21 cubos, ~4,5 blocos de altura, textura 256×256): girassol dourado gigante com haste, folhas, 12 pétalas e um **relógio de ponteiro no centro do disco** (mostrador branco com aro dourado, 12 marcadores e números 12/3/6/9). **Os ponteiros GIRAM DE VERDADE** (animação: ponteiro dos minutos 6°/s — volta completa em 1 minuto — e o das horas 0,5°/s), a flor gira devagar (2°/s, mostrando o relógio para todos os lados), balança e pulsa (desabrochando). A flor some quando o tempo volta (e nasce outra se ela sumir no meio). **Limite honesto:** a flor "desabrocha" com partículas e som ao nascer e pulsa enquanto o tempo está parado — não há uma animação separada de crescimento do zero.

## Novidades da v1.6.0 (correções do teste do Jean em VÍDEO + Terremoto de verdade, 2026-12-18)

1. **Urso de Musgo — LIVRE de verdade (causa raiz final, confirmada pelo vídeo).** O Jean mandou um vídeo de 29 s andando num campo plano: o urso aparece colado de frente para a câmera (~14 s), some para longe (~20 s) e volta perto (~25 s) — aparecendo e sumindo ao redor dele. A causa era a guarda da v1.5.0: ela teleportava o urso para um ponto 9-10 blocos **perpendicular à direção do olhar** do jogador sempre que ele chegava a menos de 3,5 blocos ou ficava atrás do jogador. Como o ponto "do lado" é calculado a partir da câmera, o urso vivia sendo recolocado no **lado** do Jean — e quando ele virava a cabeça, o "lado" girava junto: grudado de lado, em loop. **A guarda de teleporte NÃO EXISTE mais:** o urso fica onde está — passeando, parado ou lutando — e só é movido se estiver muito longe (> 80 blocos, volta da coleira), noutra dimensão, no vazio, se morrer (respawn no lugar da morte) ou se estiver sufocando dentro de um bloco (resgate para cima, até o primeiro ponto livre). Se ele chegar perto demais do Jean (menos de 2,5 blocos), ele **ANDA para longe sozinho** com um impulso suave (`applyImpulse`, confirmado na documentação da API 2.10), sem teleporte. Lutando, não mexe nele de jeito nenhum. O `bearSideSpot` e o `bearGuardCool` foram apagados.
2. **NOVO — TERREMOTO de verdade (o Trono do Rei foi REMOVIDO por completo).** O Jean pediu: tira o trono, bota um terremoto que destrói tudo. O item **Poderes do Domínio** continua, mas o menu agora tem só o **⛰ Terremoto**. Ao ativar, por **~10 segundos** o chão do domo (25 blocos normal / 50 evoluído) racha e é destruído **de verdade**: 6 fissuras irregulares irradiam do centro até a borda + destruição aleatória espalhada (blocos da superfície somem com partículas de explosão, som e tremor de câmera), e os **mobs lá dentro tomam 10 de dano** a cada segundo. A destruição é **REAL e PERMANENTE** — os blocos destruídos não voltam. Não destrói bedrock, não destrói nada fora do domo, e o domo (entidade) não é afetado. Termina sozinho depois de ~10 s, ou antes com "Parar o Terremoto" no menu. Trocar de forma, morrer ou sair do mundo também para o tremor (a destruição já feita fica). **Limites honestos:** o tremor de câmera usa `/camerashake` via `runCommand` — só funciona se os comandos (cheats) estiverem ativados no mundo; sem cheats o terremoto acontece igual, só sem tremer a câmera. O terremoto não destrói os blocos a menos de 2,5 blocos do Jean (para ele não cair num buraco) nem a menos de 3 blocos do centro do domo (onde o domo está plantado). Arquivos do trono apagados (entidade, modelo 3D, textura, render controller) e todo o código do trono removido.

## Novidades da v1.5.0 (correções do teste do Jean + Trono celestial, 2026-12-18)

1. **Domo evoluído 100 → 50 blocos.** O Jean achou 50 já bem grande (e renderiza/dá para ver). Mudou a constante `DOME_RADIUS_EVO` (100 → 50) e tudo que depende dela: escala visual da cúpula recalculada (modelo de ~8,2 blocos de raio → escala **6,1×**, visual de ~50 blocos; era 12,2× / 100), anel de partículas, marcadores de borda, selo, domínio e voo. O domo normal continua 25 blocos (escala 3,05×).
2. **NOVO — Trono do Rei CELESTIAL (o terremoto foi removido).** O poder do item **Poderes do Domínio** agora se chama só **Trono do Rei** — sem os 16 blocos subindo e flutuando. O trono é uma entidade com modelo 3D próprio (`geometry.njking_trono_celestial`, 18 cubos, ~3,4 blocos de altura, textura 256×128): dourado e branco/cristal, com base de degraus, almofada, encosto alto com moldura, asas de cristal nas laterais e um grande cristal flutuando atrás. **O trono GIRA JUNTO com a cabeça do Jean:** um loop a cada 2 ticks lê o yaw do jogador montado (`rider.getRotation().y`) e aplica na rotação da entidade do trono — quando ele vira a cabeça, o trono vira também e ele vê tudo ao redor sentado nele. Sem ninguém montado, o trono gira devagar sozinho (0,5° por tick) para mostrar o modelo. **Limite honesto: só o yaw acompanha — o pitch (olhar para cima/baixo) NÃO inclina o trono**, porque inclinar a entidade junto com o olhar deixaria o Jean sentado deitado/para trás; a entidade continua sempre na vertical. Desligar continua sumindo com o trono e descendo o Jean com queda suave. Bônus: o assento agora fica a 1,05 bloco acima da base (antes o assento era uma entidade de escala 0,01 com o modelo do travesseiro, spawnada dentro do bloco do assento — provavelmente a causa da mensagem "Desconhecido sufocou-se em uma parede" que apareceu no print do Jean).
3. **Urso de Musgo — a causa raiz do "grudado" era a guarda de visão (v1.4.0).** Investigação de todos os caminhos: o `safeBearSpot`, o anel da coleira (80 blocos) e a guarda de distância estavam certos — o culpado era a guarda de visão da v1.4.0, que teleportava o urso **toda vez que ele estava no cone de visão até 10 blocos**, a cada 10 ticks. Como o jogador olha para o pet o tempo todo, o urso era puxado para o lado sem parar e nunca conseguia ANDAR de verdade: ele tentava passear (`random_stroll`) e era teleportado de volta, parecendo preso/arrastado ao dono. Correção: a guarda agora só age **muito perto (menos de 3,5 blocos)** ou na zona da câmera atrás (menos de 6 blocos), **no máximo 1 vez a cada 10 segundos por urso** (cooldown por urso), e em vez de empurrar radialmente ela manda o urso andar para o lado (9 blocos normal / 10 evoluído). O passeio também ficou mais rápido (`random_stroll` 0,6 → 1,0) para ele vagar de verdade. Um urso a 6–10 blocos na frente agora é um pet normal — não é teleportado. A coleira continua 80 blocos (só volta se estiver muito longe ou noutra dimensão) e lutando não mexe nele de jeito nenhum.

## Novidades da v1.4.0 (correções do teste do Jean + Domínio nos 2 modos + Terremoto/Trono, 2026-12-18)

1. **Urso de Musgo — NUNCA mais no cone de visão (causa raiz final).** A investigação profunda de TODOS os caminhos que colocavam o urso na frente da câmera achou o culpado: o `safeBearSpot` tentava a FRENTE primeiro, e como TODAS as correções eram radiais (empurrar ao longo da direção urso→dono, devolver para um anel centrado no dono), o urso ficava para sempre no cone de visão — nascer na frente + ser empurrado para frente = grudado na cara, e o `dh ~ 0` ainda empurrava PARA A FRENTE. O urso é gigante e a câmera do celular é perto, então qualquer urso na frente domina a tela — e atrás, a menos de 6 blocos, ele tampa a câmera de terceira pessoa. Verificado na documentação: o tame NÃO faz o urso seguir o dono sozinho — seguir é o behavior `follow_owner`, que o urso não tem. Correção: o urso nasce de LADO/ATRÁS (nunca à frente), a guarda de visão o manda PARA O LADO quando ele entra no cone de visão (até 10 blocos) ou na zona da câmera, e o anel de retorno da coleira pula os candidatos à frente. Lutando, não mexe nele de jeito nenhum — o combate é o trabalho dele.
2. **Domínio do Jardim — agora nos DOIS modos (normal 25 e evoluído 100 blocos).** Voo livre com pulo duplo dentro do domo evoluído também; buffs mais fortes — **Força V + Velocidade III** (era Força III + Velocidade II) para quem está dentro, e os inimigos lá dentro ficam com **Lentidão III + Fraqueza III** (era II); flores e plantações crescem bem mais rápido (32 tentativas evoluído / 20 normal, crescimento de +2 a +5 por vez); o chão dentro do domo é **indestrutível para quem está fora** (quebra e colocação de blocos canceladas, explosões não destroem blocos lá dentro) e o Jean **não toma dano de quem está fora** (a vida volta na hora — o número pode piscar e o empurrão ainda acontece); e **nenhum mob surge lá dentro** — monstros que aparecem dentro do raio são empurrados para fora, mesmo que já estivessem lá quando o domo foi ativado.
3. **NOVO — Item "Poderes do Domínio" + Terremoto / Trono do Rei.** Enquanto o domo está ativo (2 modos), o item **Poderes do Domínio** aparece no inventário. Usar abre o menu de poderes — por enquanto só o **Terremoto**: 16 blocos do chão ao redor do centro do domo sobem 8 blocos e flutuam, depois voltam ao chão, e um **Trono do Rei** (base dourada 3×3, assento de quartzo, encosto dourado e lanternas do mar) se ergue flutuando a 10 blocos do chão no centro do domo — o Jean senta nele automaticamente (assento montável). Usar o item de novo mostra **Desligar o Trono**: o trono some e o Jean desce com queda suave. Se trocar de forma, morrer ou sair, tudo é restaurado. Limites honestos: o terremoto move blocos REAIS por script guardando a permutação original de cada um (restaura ao fim; blocos de bedrock não são movidos, e se o Jean quebrar um bloco flutuante no meio ele não volta); o trono só coloca blocos onde o atual é ar (não destrói construção); o assento é uma entidade quase invisível (escala 0,01) com o modelo do travesseiro.

## Novidades da v1.3.0 (correções do teste do Jean + Domínio, 2026-12-18)

1. **Urso de Musgo — agora é um pet LIVRE.** A causa do "arrastado" era a coleira de 28 blocos: o dono anda mais rápido do que o urso passeia (~4,3 blocos/s contra ~3,8), então a cada 10 ticks o urso era teleportado de volta para um anel a 5 blocos DO DONO — recentralizado no jogador o tempo todo. Além disso o `look_at_player` fazia o urso virar a cara para o dono a menos de 8 blocos. Agora a coleira é de **80 blocos** (o urso só volta se estiver MUITO longe ou noutra dimensão), num anel a **10 blocos (12 evoluído)** num ponto livre; a guarda de distância só empurra se o urso estiver praticamente em cima do dono (menos de 2 blocos) e sem lutar — lutando, não mexe nele de jeito nenhum; e o `look_at_player` foi removido. Perto do dono ele fica por conta própria: passeia, luta sozinho e defende o dono. O combate não mudou.
2. **Jardim de Pólen — a parede agora aparece na beira do domo de 100 blocos.** A entidade do domo fica no centro e o cliente para de desenhá-la longe (a ~100 blocos da beira, além da distância de renderização de entidades), então o domo "sumia" mesmo estando lá. Agora, além do anel (mais denso no domo evoluído: 56 pontos), nasce uma **coluna vertical brilhante (end_rod) no ponto da parede mais próximo do jogador + um arco curto de partículas mostrando a curva da parede** — as partículas nascem perto do jogador e sempre aparecem. Vale para os dois modos (25 e 100 blocos).
3. **NOVO — Domínio do Jardim (só no domo NORMAL).** Dentro do domo normal o Jean controla tudo: **voo livre com pulo duplo** (espaço sobe, agachar desce — o mesmo voo da Yggdra Cloth), **Força III + Velocidade II + regeneração/resistência** para quem está dentro, e os **inimigos lá dentro ficam com Lentidão II e Fraqueza II**. O domínio só vale dentro do raio do domo normal e só enquanto ele estiver ativo — ao sair do domo ou trocar de forma, os efeitos somem (o voo desliga com queda suave). Com True Spirit Spear ligado o domo é evoluído e NÃO tem domínio, por enquanto.

## Novidades da v1.2.0 (correções do teste do Jean, 2026-12-18)

1. **Urso de Musgo — corrigido o "grudado" NA ATIVAÇÃO.** A v1.1.0 tinha arrumado a coleira, mas o problema estava no spawn: o urso nascia a 2,5 blocos à frente, mas o focinho do modelo fica a 2,4 blocos da origem (4,1 blocos evoluído) e o urso olha para o dono — o focinho já nascia colado na cara do jogador, e evoluído o corpo atravessava o jogador. Pior: se a frente estava bloqueada, o urso nascia na posição exata do jogador, e a guarda de distância ignorava esse caso. Agora o urso nasce com `safeBearSpot` — 6 blocos à frente (7 evoluído), num ponto livre com altura suficiente, nunca em cima do dono; o resgate do vazio e o respawn usam o mesmo ponto. A guarda de distância agora usa as medidas do focinho (mínimo 4 blocos normal / 6 evoluído, empurrão para 5 / 7) e corrige o urso mesmo lutando quando ele está em cima do dono. O anel da coleira foi para 5 blocos (7 evoluído). O combate não mudou.
2. **Jardim de Pólen — o desenho da cúpula agora cresce junto com a barreira.** O modelo visual do domo tem raio de ~8,2 blocos e ficava pequeno enquanto o selo já tinha 25/100 blocos. Agora a escala do modelo acompanha o raio real: **3,05× no modo normal (visual de 25 blocos)** e **12,2× com True Spirit Spear (visual de 100 blocos)**, aplicada por component groups (`njking:dome25` / `njking:evolved`) na hora de invocar. O anel de partículas douradas na borda continua como complemento. Atenção: o domo evoluído fica com ~99 blocos de altura (hemisfério de 100 blocos de raio) — é gigante mesmo, como o Jean pediu; a textura da treliça estica junto, mas como são linhas finas o visual continua sendo a treliça dourada.

## Novidades da v1.1.0 (pedidos do Jean, 2026-12-18)

1. **Girassol — recarga 5 s** (era 30 s). Só o cooldown mudou; dano, raio e a carga de 1,5 s continuam iguais.
2. **Urso de Musgo não gruda mais no dono.** Causa raiz: (a) a coleira do script teleportava o urso para 1,5 bloco do dono — ou para cima da posição exata dele quando o ponto era sólido — e (b) o `minecraft:behavior.follow_owner` do urso (comportamento vanilla de seguir o dono, que inclui teleportar o bicho para junto do dono quando ele se afasta). Correção: `follow_owner` removido do urso; a coleira agora o traz de volta num anel a 4 blocos do dono e nunca cai em cima dele; e se ele estiver a menos de 3 blocos do dono sem estar lutando, é afastado para 4 blocos. O combate não mudou (alcance 20 blocos, imortal, dano 18/42 evoluído).
3. **Jardim de Pólen — domo muito maior: raio 25 blocos** (era 8). Continua selado (ninguém entra nem sai), com cura de aliados, limpeza de efeitos ruins e crescimento de plantações. Como o modelo da cúpula é menor que a barreira nova, foi adicionado um anel de partículas douradas na borda do domo para mostrar onde a parede realmente está. (Com True Spirit Spear ligado, o raio vai para 100 blocos — ver item 5.)
4. **Alcance da Lança Guardiã — NÃO mudou** (continua 15 blocos). A primeira versão da v1.1.0 tinha aumentado a lança para 100 blocos, mas o Jean corrigiu: o "modo tesouro" é o toggle **True Spirit Spear**, e o que fica gigante é a barreira do Jardim de Pólen com ele ligado — ver item 5.
5. **Jardim de Pólen com True Spirit Spear — domo gigante de 100 blocos de raio.** Quando o modo True Spirit Spear está ligado, o domo do Jardim de Pólen passa de 25 para **100 blocos** de raio (cura, selo, limpeza de efeitos e crescimento de plantações valem dentro do raio inteiro; o anel de partículas marca a borda). Sem o True, continua 25 blocos (item 3).

## Como obter a lança

1. Importe o `.mcaddon` no Minecraft e crie um mundo com os dois pacotes ativos.
2. No Criativo, pegue o **Ovo de Invocação "Chastiefol"** (aba de ovos) e use no chão.
   Também funciona com `/summon njking:spear_guardian`.
3. A lança se vincula a você e entrega o item **"Lança do King"** (não some ao
   morrer, não dá para jogar fora).
4. **Usar o item** abre o menu de formas. **Agachar + usar** sobe na lança para voar.

Não precisa de receita nem de comando para jogar — só o ovo no criativo.
Ative as opções de jogabilidade experimental nas configurações do mundo
(como o original recomenda) para todas as habilidades funcionarem.

## As 9 formas (+ Verdadeira Lança Espiritual)

| Nº | Forma | O que faz | Dano / detalhe |
|----|-------|-----------|----------------|
| 1 | **Lança** (Lança Guardiã) | Flutua ao seu lado e ataca monstros sozinha até 15 blocos; dá para montar nela e voar | 20 (45 evoluída) |
| 2 | **Guardian** (Urso de Musgo) | Urso gigante que luta sozinho contra monstros (20 blocos); **imortal** — nada machuca ele, ele se cura e renasce se morrer | 18, 400 HP |
| 3 | **Fossilization** | Lança que petrifica quem é perfurado (lentidão/fraqueza/fadiga por 6 s, 12 s evoluída); quem morre por ela vira estátua de pedra | 14 (32 evoluída) |
| 4 | **Sunflower** (Girassol) | Planta um girassol gigante que mira sozinho (alvo que você atacou ou monstro mais próximo, 36 blocos) e dispara um raio dourado em área após 1,5 s de carga | 200 + 50% da vida máx. do alvo (500 + 90% evoluída), raio 7 blocos (11 evoluída), **recarga 5 s** |
| 5 | **Adagas** | 12 adagas flutuantes que atacam monstros sozinhas até 15 blocos | 8 cada (20 evoluída) |
| 6 | **Yggdra Cloth** | Veste a armadura leve do King (peitoral de verdade): velocidade, força e pulo; **pulo duplo = voo no survival** (espaço sobe, agachar desce, pulo duplo desliga) | efeitos II (IV evoluída) |
| 7 | **Luminosity** | Esfera luminosa que flutua com você e coloca luz (nível 15) onde ela passa; te dá visão noturna | ilumina o caminho |
| 8 | **Pollen Garden** | Domo selado de 25 blocos plantado onde você ativou (**50 blocos** com True Spirit Spear ligado): ninguém entra nem sai; cura aliados (regeneração + resistência + absorção), limpa veneno/fraqueza etc., e faz plantações/flores crescerem dentro como farinha de osso — **mais rápido na v1.4.0**. **Domínio nos 2 modos:** dentro do domo tu voa (pulo duplo), fica com Força V + Velocidade III, os inimigos ficam lentos e fracos, o chão é indestrutível para quem está fora, tu não toma dano de fora e nenhum mob surge lá dentro. O item **Poderes do Domínio** abre o menu do **⏱ Parar o Tempo** (ninguém lá dentro se mexe — só tu — e todo dano que tu deres fica guardado para cair quando o tempo voltar, com a Flor do Tempo no meio do domo) | cura, defesa e domínio em área |
| 9 | **Travesseiro** | Modo descanso: travesseiro flutua ao seu lado e te cura (regeneração; saturação quando evoluído) | cura passiva |
| 10 | **True Spirit Spear** | Botão no menu que liga/desliga a **Verdadeira Lança Espiritual**: todas as formas ficam evoluídas — maiores (escala 1,4×–3,4×), mais dano e efeitos mais fortes | toggle, não é uma forma separada |

## Como trocar de forma e voar

- **Trocar de forma:** segure a "Lança do King" e use (botão direito / toque longo).
  Abre o menu com as 9 formas + o botão da Verdadeira Lança. Só uma forma por vez.
- **Voar na lança:** forma 1 ativa, **agache + use** o item da lança — você monta
  nela e controla no ar (a lança voa com `flying_speed` 0,35). Descer dá queda suave.
- **Voar com a armadura:** forma 6 (Yggdra Cloth), **pulo duplo** no ar liga o voo
  também no survival; espaço sobe, agachar desce.
- Ao entrar no mundo, um poema de boas-vindas aparece e a sua última forma é restaurada.

## O que mudou do original para a versão NJ

- **Namespace `king:` → `njking:`** em todos os 48 arquivos de texto (257 referências),
  incluindo entidades, itens, propriedades, eventos, animações (`animation.njking.*`),
  geometrias, render controllers, partículas e propriedades dinâmicas; 19 texturas PNG
  renomeadas `king_*` → `njking_*`. Verificado: zero referências ao namespace antigo.
- **Novos UUIDs** nos dois manifests (BP, RP, módulos e dependência BP→RP).
- **Versão 1.0.0 NJ**, `min_engine_version` 1.26.51, nomes "Chastiefol NJ (BP)/(RP)",
  autores 0neajx + Embermora Studio, descrição com crédito ao original.
- **API atualizada:** `@minecraft/server` 1.16.0 → **2.10.0** e `server-ui` 1.3.0 → **2.2.0**
  (as APIs estáveis do Bedrock 26.70, as mesmas usadas no RIKAR v3). Nenhuma mecânica
  foi alterada por causa disso — o `main.js` usa apenas APIs que existem iguais nas
  duas versões (eventos, intervalos, propriedades dinâmicas, ActionForm).
- Textos do menu/poema: título "Chastiefol NJ", crédito "0neajx • baseado em Embermora Studio".
- **Nenhuma forma ou mecânica foi removida ou inventada.** Tudo igual ao original.

## Divergências página × código (achadas no estudo)

- A página do CurseForge lista as formas 1ª, 2ª, 3ª, 4ª, 5ª, **7ª Luminosidade**,
  **8ª Jardim de Pólen** e Travesseiro — ela **pula a 6ª forma (Yggdra Cloth)** na lista,
  mas o código tem a forma 6 completa (armadura + voo de pulo duplo). A versão NJ mantém as 9.
- A página não menciona o botão **True Spirit Spear (10ª opção)** nem o voo montado na
  lança — os dois existem no código e estão na versão NJ.
- O resto confere: nomes, descrições e ordem das formas são iguais no código.

## Validação

- `python3 validate_nj.py`: **142 PASS / 0 FAIL** (JSONs válidos, manifests, UUIDs,
  referências de geometria/textura/animação/render controller/partícula, itens,
  propriedades e eventos usados no script, as 9 formas + toggle, o item Poderes
  do Domínio, o assento do trono, as correções do urso e do domínio, estrutura do .mcaddon).
- `node --check` no `main.js`: OK.
- `build_nj.py` refaz a versão NJ do zero a partir do original em `~/workspace/chastiefol/`.

## Limites honestos

- **Não testado dentro do Minecraft** — a validação é estrutural (JSON, referências,
  sintaxe). O teste no celular do Jean confirma: ovo vinculando, menu abrindo,
  cada forma atacando, voo na lança e pulo duplo da armadura.
- O ovo de invocação é o ovo gerado pelo jogo para a entidade (não há um item de ovo
  separado no pacote — igual ao original).
- O upgrade de API 1.16 → 2.10 não mudou nenhuma chamada, mas só o jogo rodando
  confirma 100% que nada regrediu.

## Site NJ Mods — atualização automática (desde v1.7.0)

> **Site novo (v59 do cache):** os dados dos mods saíram do `index.html` e agora ficam em
> `js/mods.js`. Pra adicionar um mod: arte em `images/mods/<id>.webp` e `<id>-q.webp`
> (quadrada), um bloco no `js/mods.js` e o mesmo `<id>` no `versions.json`. O bloco 3D, o
> mural, a página e o contador se montam sozinhos. No `versions.json` dá pra incluir
> `size` (bytes) quando a versão muda. O que está abaixo sobre `versions.json` continua valendo.

O card do Chastiefol NJ no site NJ Mods (artefato `nj-mods` + cópia do GitHub Pages
em `index.html` na raiz do repo RIKA) se atualiza sozinho: toda vez que a página
abre, o JavaScript busca `https://raw.githubusercontent.com/jeanvicen/RIKA/main/versions.json`
(com anti-cache `?v=Date.now()` e `cache: "no-store"`) e atualiza no card a versão,
o botão de download (link + nome do arquivo) e as novidades. Se o fetch falhar
(sem internet, repo fora), o card continua mostrando os dados escritos no HTML
(v1.7.0) como fallback silencioso — nunca fica em branco.

**Download dentro do app (v60 do cache):** o `.mcaddon` fica na pasta `arquivos/` e o
`download_url` é o caminho dentro do site (`"arquivos/Nome-v1.0.0.mcaddon"`). Assim o app
mostra o progresso e ninguém cai numa página do GitHub. Limite de 100 MB por arquivo. Não use
link de release no `download_url`.

**Para lançar uma versão nova, basta atualizar o `versions.json` na raiz do repo
RIKA** (arquivo local: `~/workspace/versions.json`, para dar push junto com a
versão) — versão + `download_url` + `file_name` + `highlights` (até 4 itens):

```json
{
  "chastiefol": {
    "version": "1.7.0",
    "download_url": "https://muse.ai/files/.../Chastiefol-NJ-v1.7.0.mcaddon",
    "file_name": "Chastiefol-NJ-v1.7.0.mcaddon",
    "highlights": ["...", "...", "...", "..."]
  }
}
```

Não precisa editar o artefato nem re-compartilhar o link público: o site passa a
mostrar a versão nova na próxima abertura da página. Regras:

- O `download_url` atual é o link muse.ai da v1.7.0 (expira 2026-12-21 7:11 AM -03).
  O passo que falta para ficar 100% automático é trocar esse link pelo link
  **permanente do GitHub Release** (ex.: `https://github.com/jeanvicen/RIKA/releases/download/chastiefol-vX.Y.Z/Chastiefol-NJ-vX.Y.Z.mcaddon`)
  — aí o link nunca mais expira e o fluxo fica só: subir a versão + atualizar o
  `versions.json`.
- Não coloque uma chave `news`/`novidades`/`features` junto com `highlights` no
  JSON: por precedência no código do site, ela venceria e os `highlights` seriam
  ignorados. Use só `highlights`.
- Os cards do Hacknd e do NJ GP não são dinâmicos (ainda têm versão escrita no HTML).

## v1.8.1 — Correção: ícone do Poderes do Domínio invisível (2026-12-19)

Na auditoria da v1.0.1 do Mahoraga (tudo invisível no celular) o Chastiefol foi checado junto. O Chastiefol NÃO tem os bugs do Mahoraga (render controllers usam `Texture.default`/`Texture.evolved` que existem, todas as geometrias existem, sem sons customizados, ovo da lança funciona). Só 1 bug: o item **Poderes do Domínio** apontava no `item_texture.json` para `textures/items/nether_star`, e o arquivo **não existia** no RP — ícone invisível. Criada a textura `textures/items/nether_star.png` (estrela de 4 pontas, 32×32, núcleo branco → roxo).
**IMPORTANTE no celular: apague a v1.8.0 do mundo e dos pacotes antes de instalar a v1.8.1 — um RP antigo em cache pode continuar invisível mesmo com o arquivo novo.**

## Besouro-Serra NJ v1.0.0 (mod original, 2027-01-01)
- Pastas: `Motosserra_NJ_BP`, `Motosserra_NJ_RP` e `Motosserra_NJ_tools`. Tudo é gerado por código; o que cada poder faz e de onde veio está em `Motosserra_NJ_tools/DESENHO.md`.
- Gerar de novo: `python3 pacote.py`, `THREE_DIR=... node icones.js <temp>`, `python3 pacote.py fecha` e `python3 valida.py`. Capa do site: `THREE_DIR=... node arte.js <temp>`.
- API estável (`@minecraft/server` 2.10.0 e `server-ui` 2.2.0), sem experimentos e sem `player.json`.
