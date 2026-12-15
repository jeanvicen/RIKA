# MORPH NJ — v3.1.0 (dentro do RIKAR 0neajx)

O Morph é um **acréscimo** ao mod da Rika: nada da maldição foi tocado
(katana, cabeça, painel da Rika, entidade, receitas — tudo igual).

## O item

**Cristal Morph** (`rika:cristal_morph`):
- Criativo: aba de itens. Ou `/function rika/morph` (também vem junto no
  `/function rika/dar_itens`).
- Survival: receita sem formato — **Pérola do End + Diamante + Fragmento
  de Ametista** na mesa de trabalho.
- **Sem o cristal, o jogo é Minecraft normal.** Nada de morph, nada de
  painel, nada muda.

## Como usar

1. Segura o Cristal Morph e usa (botão direito no PC / toque longo no
   celular) — abre o painel com as categorias.
2. Escolhe a categoria e a forma. Você vira na hora.
3. Para voltar: usa o cristal de novo — o painel abre mostrando **APENAS
   o botão "Voltar ao normal"**.
4. Jogue em **3ª pessoa** para ver a sua forma. Em 1ª pessoa você só vê o
   mundo (sua mão some junto com você).

## Como a transformação funciona (de verdade, no Bedrock)

- Você fica **invisível** (efeito) e seu **nome some de cima** — ninguém
  sabe quem você é.
- Um **mob vanilla de verdade** aparece no seu lugar, com o modelo, a
  textura e as **animações vanilla** dele (andar, nadar, voar). Ele é
  levado até você com velocidade de verdade, por isso a animação de andar
  toca quando você anda.
- O mob fica um pouco **atrás** de você (nunca em cima): se ficasse em
  cima, os seus próprios socos bateriam sempre nele primeiro, como
  bater no seu próprio cachorro.
- O mob é cego, fraco e resistente a dano — a IA dele nunca ataca
  ninguém. O dano e as habilidades são os **seus** (do script), não dele.
- Blocos usam entidades próprias (cubo 1x1x1 com textura do bloco) que
  teleportam até você — bloco não anda, então não tem animação de andar.

## Vida, dano, habilidades e fraquezas

- **Vida:** formas com mais de 20 de vida ganham corações amarelos
  (Absorção, 4 de vida por nível). Formas com menos de 20 tomam dano
  extra quando são atingidas (fragilidade) — o Bedrock não deixa abaixar
  a vida máxima do jogador abaixo de 20 via script.
- **Dano:** o soco dá o dano do mob (valores da dificuldade Normal, wiki).
- **Habilidades:** no ataque (ou ao tomar dano / ao morrer, conforme a
  forma) — ver tabela.
- **Fraquezas:** morto-vivo queima no sol (céu aberto, de dia), Enderman /
  Blaze / Golem de Neve tomam dano na água, peixes e bichos aquáticos
  sufocam fora d'água depois de 5 segundos.

## Tabela de formas

| Forma | Categoria | ❤ Vida | ⚔ Dano | Efeitos | Habilidade | Fraqueza |
|---|---|---|---|---|---|---|
| Zumbi | Hostis | 20 | 3 | — | — | Queima no sol |
| Husk | Hostis | 20 | 3 | — | Fome no soco | — |
| Afogado | Hostis | 20 | 3 | water breathing | — | — |
| Zumbi Aldeão | Hostis | 20 | 3 | — | — | Queima no sol |
| Esqueleto | Hostis | 20 | 3 | — | Flecha | Queima no sol |
| Errante (Stray) | Hostis | 20 | 3 | — | Flecha de lentidão | Queima no sol |
| Encharcado (Bogged) | Hostis | 16 | 3 | — | Flecha de veneno | Queima no sol |
| Ressecado (Parched) | Hostis | 16 | 3 | — | Flecha | Queima no sol |
| Aranha | Hostis | 16 | 2 | jump boost 2, speed | — | — |
| Aranha das Cavernas | Hostis | 12 | 2 | jump boost 2 | Veneno no soco | — |
| Creeper | Hostis | 20 | 0 | — | Explode ao morrer | — |
| Enderman | Hostis | 40 | 7 | — | Teletransporta ao tomar dano | Água machuca |
| Endermite | Hostis | 8 | 2 | — | Teletransporta ao tomar dano | — |
| Traça (Silverfish) | Hostis | 8 | 1 | — | — | — |
| Blaze | Hostis | 20 | 5 | fire resistance | Bola de fogo | Água machuca |
| Ghast | Hostis | 10 | 6 | fire resistance | Bola de fogo | — |
| Cubo de Magma | Hostis | 16 | 4 | fire resistance, jump boost 2 | Põe fogo | — |
| Slime | Hostis | 16 | 4 | jump boost 2 | — | — |
| Bruxa | Hostis | 26 | 4 | regeneration | Veneno no soco | — |
| Saqueador (Pillager) | Hostis | 24 | 5 | — | Flecha | — |
| Vingador (Vindicator) | Hostis | 24 | 13 | strength | — | — |
| Invocador (Evoker) | Hostis | 24 | 6 | — | Invoca Vex | — |
| Vex | Hostis | 14 | 5 | — | — | — |
| Devastador (Ravager) | Hostis | 100 | 12 | strength | Urro (empurra tudo) | — |
| Piglin Bruto | Hostis | 50 | 7 | — | — | — |
| Hoglin | Hostis | 40 | 6 | — | Investida (empurra) | — |
| Zoglin | Hostis | 40 | 6 | — | Investida (empurra) | — |
| Esqueleto Wither | Hostis | 20 | 5 | fire resistance | Efeito Wither no soco | — |
| Guardião | Hostis | 30 | 6 | water breathing | Espinhos (dano de volta) | — |
| Guardião Ancião | Hostis | 80 | 8 | water breathing | Espinhos (dano de volta) | — |
| Shulker | Hostis | 30 | 4 | — | Levitação no soco | — |
| Fantasma (Phantom) | Hostis | 20 | 6 | — | — | Queima no sol |
| Brisa (Breeze) | Hostis | 30 | 3 | jump boost 2 | Rajada de vento | — |
| Rangente (Creaking) | Hostis | 30 | 3 | resistance | — | — |
| Warden | Hostis | 500 | 30 | strength 2, resistance | Grito sônico (10, ignora armadura) | — |
| Piglin | Hostis | 16 | 5 | — | — | — |
| Piglin Zumbi | Hostis | 20 | 5 | fire resistance | — | — |
| Dragão do End | Chefes | 200 | 10 | fire resistance, regeneration | Bola de fogo de dragão | — |
| Wither | Chefes | 300 | 8 | fire resistance, regeneration | Caveira Wither | — |
| Vaca | Passivos e Animais | 10 | 0 | — | — | — |
| Porco | Passivos e Animais | 10 | 0 | — | — | — |
| Ovelha | Passivos e Animais | 8 | 0 | — | — | — |
| Galinha | Passivos e Animais | 4 | 0 | — | — | — |
| Cavalo | Passivos e Animais | 20 | 0 | speed 2, jump boost 2 | — | — |
| Burro | Passivos e Animais | 20 | 0 | speed, jump boost | — | — |
| Mula | Passivos e Animais | 20 | 0 | speed, jump boost | — | — |
| Lhama | Passivos e Animais | 20 | 1 | — | Cuspe de lhama | — |
| Camelo | Passivos e Animais | 32 | 0 | speed, jump boost 2 | — | — |
| Cabra | Passivos e Animais | 10 | 2 | jump boost 2 | Investida (empurra) | — |
| Lobo | Passivos e Animais | 8 | 4 | speed | — | — |
| Gato | Passivos e Animais | 6 | 0 | speed | — | — |
| Jaguatirica | Passivos e Animais | 10 | 0 | speed | — | — |
| Raposa | Passivos e Animais | 10 | 2 | speed, jump boost | — | — |
| Coelho | Passivos e Animais | 3 | 0 | jump boost 3, speed | — | — |
| Tartaruga | Passivos e Animais | 30 | 0 | water breathing | — | — |
| Panda | Passivos e Animais | 20 | 0 | — | — | — |
| Urso Polar | Passivos e Animais | 30 | 6 | — | — | — |
| Papagaio | Passivos e Animais | 6 | 0 | — | — | — |
| Morcego | Passivos e Animais | 6 | 0 | night vision | — | — |
| Abelha | Passivos e Animais | 10 | 2 | — | Ferroada com veneno | — |
| Sapo | Passivos e Animais | 10 | 0 | jump boost 3 | — | — |
| Girino | Passivos e Animais | 6 | 0 | water breathing | — | Sufoca fora d'água |
| Axolote | Passivos e Animais | 14 | 2 | water breathing | — | Sufoca fora d'água |
| Farejador (Sniffer) | Passivos e Animais | 14 | 0 | — | — | — |
| Tatu | Passivos e Animais | 12 | 0 | resistance | — | — |
| Allay | Passivos e Animais | 20 | 0 | — | — | — |
| Aldeão | Passivos e Animais | 20 | 0 | — | — | — |
| Comerciante Errante | Passivos e Animais | 20 | 0 | — | — | — |
| Golem de Ferro | Passivos e Animais | 100 | 15 | strength 2, resistance | Soco que joga longe | — |
| Golem de Neve | Passivos e Animais | 4 | 0 | — | Bola de neve | Água machuca |
| Strider | Passivos e Animais | 20 | 2 | fire resistance | — | — |
| Cogumelo (Mooshroom) | Passivos e Animais | 10 | 0 | — | — | — |
| Cavalo Esqueleto | Passivos e Animais | 15 | 0 | speed 2, jump boost 2 | — | — |
| Cavalo Zumbi | Passivos e Animais | 15 | 0 | speed 2, jump boost 2 | — | — |
| Bacalhau | Aquáticos | 3 | 0 | water breathing | — | Sufoca fora d'água |
| Salmão | Aquáticos | 3 | 0 | water breathing | — | Sufoca fora d'água |
| Baiacu | Aquáticos | 3 | 0 | water breathing | Veneno em quem te bate | Sufoca fora d'água |
| Peixe Tropical | Aquáticos | 3 | 0 | water breathing | — | Sufoca fora d'água |
| Lula | Aquáticos | 10 | 0 | water breathing | Tinta (cegueira) em quem bate | Sufoca fora d'água |
| Lula Brilhante | Aquáticos | 10 | 0 | water breathing | Tinta (cegueira) em quem bate | Sufoca fora d'água |
| Golfinho | Aquáticos | 10 | 2 | water breathing, dolphins grace | — | Sufoca fora d'água |
| Bloco de Grama | Blocos | 10 | 0 | — | — | — |
| Pedra | Blocos | 20 | 0 | — | — | — |
| Tronco de Carvalho | Blocos | 10 | 0 | — | — | — |
| Tábuas de Carvalho | Blocos | 10 | 0 | — | — | — |
| TNT | Blocos | 4 | 0 | — | Explode ao morrer | — |
| Areia | Blocos | 5 | 0 | — | — | — |
| Vidro | Blocos | 5 | 0 | — | — | — |
| Obsidiana | Blocos | 50 | 0 | — | — | — |

## Limites honestos (o que NÃO é igual ao Java / ao que o Jean pediu)

- **Voo aproximado:** formas voadoras ganham pulo alto + queda lenta +
  levitação leve ao subir (pule várias vezes para ganhar altura). Não é
  voo livre como no Criativo — o survival do Bedrock não deixa o script
  dar voo de verdade.
- **Aranha não escala parede:** vira pulo alto + velocidade. Escalar
  parede não existe para o jogador no Bedrock.
- **Ender Dragon gigante:** o corpo fica bem atrás de você (ele tem 16
  blocos de envergadura) e os socos podem bater nele às vezes.
- **Creaking:** na vida real ele tem 1 de vida e é invulnerável; no morph
  ele tem 30 de vida + resistência, porque 1 de vida não dá pra jogar.
- **Parched (Ressecado):** mob novo do deserto — se a sua versão do jogo
  ainda não tiver ele, o painel avisa que a forma não existe.
- **Mobs hostis quase não te percebem** enquanto você está invisível —
  é o disfarce funcionando (e é por isso que virar zumbi no meio dos
  zumbis funciona).
- **Sua hitbox continua a do jogador** (como nos addons de morph
  publicados): o corpo do mob é visual — o que te acerta é o seu corpo
  de jogador.
- **Não testado dentro do jogo** — validação estrutural apenas. O teste
  no celular do Jean confirma o painel, o fantoche e as habilidades.
