# CHANGELOG — RIKAR 0neajx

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
