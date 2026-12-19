# Mahoraga NJ v1.0.0

Reconstrução fiel para **Bedrock (1.26.51+, celular)** do mod Java **Mahoraga Modulo (JJK) v0.4.3** (NeoForge 1.20.1, autor "L", modId `mahoraga`). Mesmas features, nomes e comportamentos — adaptados para touch. Não testado dentro do jogo: o teste no celular é o que confirma.

Análise completa do original: [`ANALYSIS.md`](ANALYSIS.md)

## O que é

> "Find the Eight-Handled Wheel, summon the Divine General alone, tame it, and become it: adaptation, the Sword of Extermination and the World Slash."

## Como jogar no celular (passo a passo)

**Nada aqui usa teclado. Tudo é por toque: segurar/usar item + menu (ActionForm).**

1. **Achar a Roda de Oito Cabos** — baús de masmorra, Portões de Sombra, Comerciante Errante, ou derrotando o Wither. (Para testar rápido: `/function maho/dar_itens`.)
2. **Invocar o General** — segure a roda e toque em **Usar**. No menu, toque em **Summon the General (Ritual)**. Os Cães Divinos e o Sapo tomam posição e, em 3 segundos, o Mahoraga desce.
   - ⚠️ **SOZINHO.** Ninguém pode ajudar: outros jogadores dentro de 20 blocos são empurrados para fora. Se você sair da arena, o ritual acaba e a roda se perde.
3. **Domar** — quando o corpo dele cair, a **RODA é o verdadeiro eu dele**: quebre a roda em **5 segundos**. Se demorar, um novo corpo cresce com 40% da vida e a luta continua. O Mahoraga também **se adapta a você**: bater 3 vezes do mesmo jeito faz ele resistir 25% mais a isso (até 100% = imune). Varie os ataques.
4. **Transformar** — domado, segure a roda, toque em **Usar** e depois em **TRANSFORM**. Você vira o Mahoraga por 60 segundos (energia amaldiçoada), precisa de pelo menos 25% para transformar e de 3 blocos livres acima.
   - Em forma: +20 de vida, +45% de velocidade, salto maior, resistência a fogo, respiração na água. Sua vida é a vida do Mahoraga.
   - A energia recarrega em 60 segundos fora da forma.
5. **Habilidades (em forma)** — segure a roda → **Usar** → **Skills**, ou segure a **Espada do Extermínio** e use-a:
   - **Divine Combo** — socos em arco na frente (sem cooldown).
   - **Sword of Extermination** — corte sagrado de 12 blocos; **3x de dano + fogo** contra mortos-vivos e amaldiçoados. Cooldown 6s.
   - **Punch Barrage** — chuva de punhos fantasmas por 5s e um golpe final. Cooldown 21s.
   - **Roar** — provoca todos os mobs hostis num raio de 32 blocos. Cooldown 15s.
   - **Shadow Dash** — avanço de 6 blocos, intangível por um instante. Cooldown 3s.
   - **Shadow Dive** — some na sombra e reapareça 10 blocos à frente, invisível por 3s. Cooldown 13s.
   - **Grab** — levante o que está na sua frente; use de novo para **arremessar**. Cooldown 1,5s.
   - **World Slash** — corte que fatiou o mundo: 64 blocos de comprimento, atravessa tudo. Desbloqueia quando você se adaptar **100% a cortes**; enche o medidor causando dano em forma (1% a cada 5 de dano). Cada uso: +5% de dano no próximo (até +50%).
   - **Forced Turn** — gasta 25% de energia e gira a roda na hora para o seu foco.
6. **Adaptação (a Roda)** — apanhar faz a roda girar. Cada tipo de dano (corte de espada, garra, punho, flecha, fogo, queda, explosão, raio, veneno, magia...) tem 4 estágios de 25% de resistência. **Estágio 4 = 100% = imunidade.** A roda guarda até 8 tipos; quando enche, ela esquece o mais fraco (ou o marcado para esquecer). No menu **Adaptation** você escolhe **Auto** (a roda trabalha no que mais te machucou) ou **Focus** (um tipo, x1.5).
   - Voto **Fast Wheel**: roda 50% mais rápida. **Quick Study**: progresso 2x.
7. **Black Flash** — 10% de chance em cada golpe em forma (2,5x de dano, "BLACK FLASH" na tela). O item **Black Flash Knuckle** (teste) liga 100%.
8. **Skins (33 + original)** — **Skin Roulette** (baús, Comerciante Errante): 50% sai sal (nada), senão rola uma skin (Comum peso 10, Rara 5, Lendária 2). Se já tiver a skin, a cápsula volta. No menu **Skins** você veste a skin — ela aparece no chefe, no aliado e na sua forma.
   - **Skin Master Key**: veste/trava todas as skins de uma vez.
9. **Aliado** — no menu, **Summon Ally**: o General luta ao seu lado (com a sua skin). Modos: **Passive** (não machuca ninguém), **Guard** (só o que te ataca), **Hostile** (todo monstro perto), **Berserk** (tudo perto, menos você). **Call the Divine Dogs + Toad** chama os shikigami.
10. **Portões de Sombra (Shadow Gates)** — à noite, a mais de 1500 blocos do spawn, 12% de chance a cada minuto de um portão abrir (máx. 2 abertos). Dentro dele, um Mahoraga selvagem com uma skin da raridade do portão. Vença (corpo + roda, igual ao ritual) e ganhe: a skin do portão, chance de Roleta (30/60/90%), chance da Roda (3/6/10%, se você ainda não tiver), chance de Talismã (2/5/7%) e +1 ponto de voto. Ao amanhecer, os portões fecham.
    - **Gate Seal** (Comum/Raro/Lendário): use o selo para abrir um portão na hora, na sua frente.
11. **Votos (Binding Vows)** — 1 ponto por: domar, vencer um Portão, adaptar 100% a algo. 8 votos: Fast Wheel, Thick Hide (+10 vida), Heavy Hand (+25% dano corpo a corpo), Fleet (+10% velocidade), Quick Study, Second Life (primeira queda em forma: levanta com metade da vida), Foresight (+25% resistência em forma), Relentless (+20% de dano com pouca vida). **Unbinding Talisman** devolve os pontos.
12. **Black Wheel** — use para **liberar o vínculo** e voltar a ser humano (adaptação e votos ficam salvos se domar de novo).

## Mapeamento PC → celular

| No Java (PC) | No Bedrock (celular) |
|---|---|
| Tecla de transformar | Usar a Roda → menu → TRANSFORM |
| Teclas de habilidades (1–8) | Usar a Roda → menu Skills → tocar na habilidade |
| Tecla de trocar foco da roda | Menu Adaptation → tocar no tipo |
| Tecla de guardar / agarrar | Skill Grab no menu (tocar 2x: pegar / arremessar) |
| Tecla de invocar aliado | Menu Ally → Call the General |
| Tecla de skin | Menu Skins → tocar na skin |
| Comandos `/mahoraga ...` | Não são o jeito principal; menu + itens. Funções: `/function maho/dar_itens`, `/function maho/ajuda` |

## O que tem no add-on

- `Mahoraga_NJ_BP/` — 8 entidades (`mahoraga`, `mahoraga_ally`, `mahoraga_form`, `wheel_body`, `divine_dog_black`, `divine_dog_white`, `toad`, `shadow_gate`), 13 itens (todos do original + Espada do Extermínio usável), `scripts/main.js` (ritual, doma, transformação, adaptação, skills, World Slash, Black Flash, skins, votos, portões, aliado), 2 funções.
- `Mahoraga_NJ_RP/` — modelos GeckoLib convertidos (Mahoraga, Cão Divino, Sapo, Roda), 68 animações, 35 texturas de skin (1024×1024, originais), 6 sons `.ogg` originais, `item_texture.json`.
- `build_nj.py` / `validate_nj.py` — build e validação estrutural (0 FAIL).
- Tamanho do `.mcaddon`: ~12 MB.

## Limites honestos (o que o Bedrock não faz igual)

- **Modelo do jogador em forma é um "fantoche"**: o Bedrock não troca o modelo do jogador. Em forma, você fica invisível e um Mahoraga (entidade) copia sua posição/rotação. Pode haver um pequeno atraso visual; a câmera continua sendo a do jogador.
- **Animações**: easings e catmullrom do GeckoLib foram descartados — o movimento é mais linear. 380 faces de cubo com `uv_size` negativo podem renderizar errado.
- **Física do original**: o salto duplo virou Jump Boost; o voo na lança/voo do domínio não existe aqui (não há lança); o "andar na parede" da aranha não existe no Bedrock.
- **Portões**: no original, o portão é uma estrutura com barreira e o chefe tem fases (66%/33%). Aqui, o portão é uma entidade marcadora + chefe selvagem com a mesma luta corpo→roda; sem mudança de fase por HP.
- **Dano por tipo**: o Bedrock não distingue "corte de espada" de "soco" nativamente — o tipo é inferido da causa e do item na mão do atacante.
- **Loot**: o original injeta itens em baús via loot tables do Java. No Bedrock, a injeção é aproximada: Wither derruba a Roda, Comerciante Errante às vezes carrega Roleta. Use `/function maho/dar_itens` para testar.
- **Sem shaders, sem Mixins, sem física Java**: tudo reescrito em script Bedrock + componentes.
- **Não testado dentro do jogo.** Validação estrutural: 0 FAIL. O teste no celular do Jean é o que confirma.

## Arquivos

- `ANALYSIS.md` — análise total do original (features, números, controles, limites).
- `Mahoraga-NJ-v1.0.0.mcaddon` — o add-on pronto para importar no Minecraft Bedrock.
- `converted/` — assets convertidos do .jar (geos, animações, texturas, sons, ícones).

## v1.0.1 — Correção: tudo invisível no celular (2026-12-19)

O Jean testou a v1.0.0 e nada aparecia: ovos, itens e entidades invisíveis, e a música com efeito ruim. Causas raiz (todas referências, nenhum arquivo faltando):

1. **Itens fora do inventário criativo** — todos os 13 itens usavam o grupo criativo `itemGroup.mahoraga`, que NÃO existe no Bedrock (o original Java tinha esse grupo no lang; no Bedrock os grupos são fixos do jogo). Item com grupo inexistente não aparece no criativo. Corrigido para `itemGroup.name.items` em todos os itens (e no gerador `gen_bp.py`).
2. **Mahoraga invisível** — o render controller `array.skins` referenciava `Texture.njmaho_plain` / `Texture.njmaho_skin_*`, que NÃO existem nas texturas da entidade (as chaves são `default`, `skin_red`, ...). Textura sem referência = entidade invisível. Corrigido para as chaves reais, na mesma ordem dos índices de variante (e no gerador `gen_rp.py`).
3. **Portão de Sombra invisível** — a entidade `njmaho:shadow_gate` não tinha bloco `geometry` e o render controller usa `Geometry.default`. Adicionado `geometry.njmaho_wheel`.
4. **Música com efeito ruim** — `sound_definitions.json` tinha `"njmaho.mahoraga_summon": ["sounds/mahoragasummon.ogg"]` (uma lista solta, não um objeto com `"sounds"`). Esse é o som de invocação/transformação, tocado em 8 lugares. Corrigido para `{"sounds": ["sounds/mahoragasummon.ogg"]}`.
5. **Validador endurecido** — a checagem de sons aceitava lista solta (foi o que deixou o bug passar). Novas checagens: grupo criativo válido, referências `Texture.*` do render controller resolvendo nas texturas da entidade, toda entidade com geometria existente, todo som bem-formado + arquivo .ogg válido, textura do ovo de spawn no `item_texture.json`.

Validação: 590 PASS / 0 FAIL (o validador novo reprova a v1.0.0 com os bugs acima).
**IMPORTANTE no celular: apague a v1.0.0 do mundo e dos pacotes antes de instalar a v1.0.1 — um RP antigo em cache pode continuar invisível mesmo com o arquivo novo.**
