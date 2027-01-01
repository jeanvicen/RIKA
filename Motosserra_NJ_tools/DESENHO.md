# Besouro-Serra NJ: documento do mod

Mod **original** de motosserra. Não é adaptação de mangá, anime ou jogo: herói, companheiro, inimigos, nomes, cores,
modelos e sons foram criados para este mod. Os pactos usam criaturas do **folclore brasileiro**, que é de todo mundo.

Cada item abaixo diz de onde vem: **[real]** é fato de bicho ou de máquina, **[folclore]** é como a lenda costuma ser contada
(muda de região para região) e **[mod]** é invenção nossa.

## A ideia em três linhas
- Um besouro-veado chamado **Ronco** nasceu dentro de um motor abandonado numa serraria. [mod]
- Quem veste o motor dele vira o **Besouro-Serra**: armadura de besouro verde-petróleo e cobre, com serra no lugar das mandíbulas. [mod]
- Motor precisa de combustível. O dele é **seiva rubra**, e os inimigos estão cheios dela. [mod]

## De onde vieram as peças
- Besouro-veado macho tem mandíbulas enormes, usadas para agarrar e virar o rival. [real] No mod viram duas motosserras. [mod]
- Besouro tem asas duras (élitros) que protegem as asas finas, e o adulto bebe seiva. [real] Daí vêm a asa que abre e a barra de seiva. [mod]
- Motosserra liga por corda de partida: às vezes engasga, depois pega. Em marcha lenta a embreagem quase não move a corrente; acelerou, ela corre. [real]
  É a ordem da transformação e é por isso que a corrente muda de velocidade quando você golpeia. [mod]

## Itens
| Item | O que faz |
|---|---|
| Motor do Ronco | Vai no peito e aparece nele. Ao vestir, surge o Orbe |
| Orbe Motosserra | Agachar 2x abre o painel. Usar: liga o motor; já ligado, solta o golpe escolhido |

Os dois ficam com você quando morre.

## Formas
| Forma | O que muda | Como libera |
|---|---|---|
| 1. Mandíbula | Serras na cabeça e nos braços | Desde o começo |
| 2. Patins | Discos de serra nas pernas: corre patinando e corta quem encosta | 15 inimigos |
| 3. Carapaça Completa | Lâminas maiores e asas: pulo duplo e planar | 40 inimigos |
| 4. Colosso da Seiva | 1,8x do tamanho, seis membros de serra, gasta seiva sem parar | vencer um chefe |

No criativo, ou com "Liberar tudo" no painel, todas abrem na hora.

## Golpes
Bater normal faz o **combo de quatro cortes**. Os outros são escolhidos no painel e saem no botão de usar.

| Golpe | Em português simples | Seiva |
|---|---|---|
| Investida | Dispara para a frente cortando tudo no caminho | 8 |
| Giro | Roda com os braços abertos e acerta em volta | 12 |
| Corte Aéreo | Sobe, mergulha e racha o chão | 14 |
| Corte Pesado | Carrega, e desce as duas serras: muito dano num alvo | 16 |
| Corrente | Em inimigo: puxa ele. Em bloco: puxa você, feito gancho | 5 |
| Beber Seiva | Morde o inimigo perto e troca a vida dele por vida e seiva | 0 |
| Finalização | Só em alvo com 35% da vida ou menos: corte de cinema | 10 |

**Barra de seiva:** 0 a 100. Enche ao derrotar inimigos e um pouco a cada acerto.
**Voltar da morte:** ligado e com 40 de seiva ou mais, o golpe fatal não mata: gasta 40 e o motor pega de novo. Recarga de 60 s.

## Pactos
Cada criatura cobra um preço de um tipo diferente.

| Criatura | A lenda [folclore] | No mod [mod] | Preço |
|---|---|---|---|
| Boitatá | Cobra de fogo que protege os campos de quem põe fogo | Serpente em chamas dá a volta em você e queima em volta | 6 de vida |
| Mapinguari | Gigante peludo da Amazônia, com a boca na barriga | Surge e esmaga a área na frente | 30 de seiva |
| Curupira | Guardião da mata, cabelo de fogo e pés virados para trás, que faz caçador se perder | Assobia: inimigos ficam tontos e são jogados para trás | 15 de seiva |
| Iara | Canta nas águas e atrai quem ouve | Redemoinho puxa os inimigos e cura você | recarga de 60 s |
| Mãe-do-Ouro | Bola de fogo que mostra onde há ouro | Meteoro dourado onde você mira | 8 de vida |
| Saci | Vive no redemoinho de vento; quem pega o gorro manda nele | Redemoinho te leva para a frente e levanta quem estiver no caminho | 10 de seiva |

## Quem enfrentar [mod]
- **Cupim de Ferro**: anda em bando e rói. Aparece à noite.
- **Vespa-Broca**: voa e fura. Aparece à noite, mais rara.
- **Dona Tesoura** (chefe): metade louva-a-deus, metade tesoura de poda. Rápida: avança e corta duas vezes.
- **Bate-Estaca** (chefe): metade besouro-rinoceronte, metade bate-estaca de obra. Lento: cada pancada faz onda no chão.

Os chefes são chamados pelo painel. Fraqueza da Tesoura: fica parada depois do corte duplo. Do Bate-Estaca: dá para pular a onda.

## Desempenho
- Partículas: no máximo 24 pedidos por tick no mundo inteiro.
- A corrente gira por osso animado no aparelho, sem custo para o script.
- Quebra de cenário vem **desligada**; ligada, tem teto de blocos por golpe.
