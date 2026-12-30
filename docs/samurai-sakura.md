# Samurai Sakura: Mil Pétalas (v1.5.0)

Mod de Minecraft Bedrock por @0neajx. Alvo: celular, versão 26.70. Não precisa de Beta APIs.

- Pacotes prontos: `Samurai_Sakura_NJ_BP/` e `Samurai_Sakura_NJ_RP/`
- Fonte: `ferramentas/samurai_sakura/` (`python3 montar.py` refaz os dois pacotes e o `.mcaddon`; modelos, texturas, animações e construções nascem dali, então mexa na fonte e não nos pacotes)
- Precisa da pasta `bedrock-samples` da Mojang (variável `BEDROCK_SAMPLES`)

## Começar

1. Faça o chapéu de palha: 3 trigos embaixo e 1 muda de cerejeira em cima (ou pegue no criativo).
2. Vista. O cristal preto aparece na mão. Os poderes ficam para sempre, com ou sem chapéu.
3. Com o cristal na mão, **agache 2 vezes** para abrir o painel. Usar o cristal repete o último poder.

## O que tem no painel

| Parte | O que faz |
| --- | --- |
| Katana Sakura | Uma katana curva, com dez respirações e 50 combos que se misturam sozinhos |
| Supremos | Oito golpes gigantes com câmera de cinema |
| Insetos | Borboletas roxas que caçam com você, vespas, vaga-lumes e três insetos gigantes |
| Modo Instinto | Brilho branco colado no corpo: desvia de 100% dos golpes |
| Corpo de Pétalas | Enxame, sumir, passo das pétalas, asas gigantes, véu de névoa, Transformação Sakura |
| Proteção | Cúpula, casulo, folhas ao longe, Espada Guardiã, Chapéu Guardião |
| Ataques | Tsunami, tornados, tentáculos, meteoro, flor devoradora |
| Folhas Automáticas | Ligado, os poderes saem sozinhos em quem ameaça você |
| Mil Pétalas | Rio de lâminas autônomo, prisão que implode, corredor de espadas, asas brancas, mar de flores |
| Serpente Imperial | Serpente colossal que luta sozinha, obedece e deixa montar |
| Virar | 88 bichos do jogo, qualquer bloco, Lâmina Viva e 5 deuses |
| Fúria | Níveis 1 a 10: uma cauda por nível; no 10, a raposa gigante |
| Kagune | Ukaku, Koukaku, Rinkaku, Bikaku e Quimera, em seis ranks (C a SSS); no sétimo nível, o Dragão. Também chama a Centopeia Kakuja e a Coruja de Um Olho |
| Maldição | O bichão que não deixa você morrer |
| Servos | Samurais, arqueiros e esquadrão (homens e mulheres), golem, fênix, dragão para montar e animais |
| Construir | De casa a castelo, formas livres e desfazer |
| Vila e Acampamento | Vila com 14 construções e moradores com ofício; acampamento de sobreviventes que constroem a vida do zero |
| Expansão de Domínio | O Jardim Eterno, de 512 x 512 blocos: Árvore-Mãe, rio, pontes, serra nevada, ilhas no céu, castelo, pagode, templo e arena |
| Natureza, Aparência e Ajustes | Amigos da Floresta, clima, colheita, roupas, chapéu, amigos e força dos poderes |

## Controles

- **Katana:** fica na bainha. Bater saca cortando, bater em sequência emenda os golpes e, parado, ela volta sozinha para a bainha.
- **Respirações:** não precisa trocar, os combos misturam as dez. Para lutar com uma só, agache 2 vezes com a katana na mão e escolha. Usar solta a próxima técnica; agachado, sai a suprema.
- **Kagune:** escolha o tipo e o rank no painel. Os fios nascem das costas, atacam sozinhos quem ameaça você (de 8 blocos no Rank C a 40 no SSS) e, de pé, seguram parte dos golpes. Agachado, eles se enrolam no corpo e nenhum golpe passa. O rosto nunca muda.
- **Aura de Pétalas:** as pétalas em volta do corpo só aparecem com ela ligada no painel.
- **Lâmina Viva:** você finca no chão em forma de katana e quem encostar pega você. Quem carrega, na mão ou na mochila, ganha todos os seus poderes e defesas, anda e decide quando bater. Você solta os poderes pelo corpo dessa pessoa: o cristal repete o último, e agachar 2 vezes abre o painel inteiro, as transformações e a mochila dela. No fim do pacto ela volta a ser como era.
- **Baú:** abre e guarda itens de verdade. O que está dentro vai junto quando você anda ou é carregado, e cai no chão quando você volta ao normal.
- **Voar:** com as asas, pule 2 vezes. Pular sobe, agachar desce, parar paira.
- **Hashira:** correr contra a parede sobe, pular 2 vezes dá um mortal, agachar correndo dá rasteira e rasteja.
- **Voltar ao normal:** agache 2 vezes em qualquer corpo diferente.
- **Habilidade do bicho ou sopro do dragão:** use o cristal.
- **Desvio:** metade dos golpes nem encosta. Dá para desligar em Ajustes.

## O que mudou na 1.5.0

- Aba Kagune: cinco tipos, seis ranks e o Dragão, cada nível com mais fios, mais alcance e uma cena de nascer própria. Paradas, elas florescem, giram e abraçam o corpo; correndo, vão com o vento; agachado, viram casulo.
- Técnica própria de cada tipo, agarrar e arremessar, salto puxado pelos fios, Floresta de Espinhos e Mar de Espinhos.
- Dois monstros kakuja que lutam com você: a Centopeia (dá para montar) e a Coruja de Um Olho.
- Kagune e fúria não ficam ligadas juntas, e qualquer transformação recolhe a kagune e devolve o que estava na sua cabeça.

## O que mudou na 1.4.0

- Lâmina Viva: quem carrega ganha todos os poderes, mesmo com a espada só na mochila; a alma manda em todos eles, transforma a pessoa e mexe no inventário dela. A lâmina ficou mais forte.
- Dá para virar baú, baú com armadilha e baú do End, com os itens de verdade dentro.
- Transformado em bicho ou bloco, os monstros não escolhem mais você como alvo. O pacote de comportamento agora leva a ficha do jogador (`entities/njsakura_player.json`): se outro mod do mundo também trocar essa ficha, só uma vale, e aí fica o despiste antigo.

## O que mudou na 1.3.1

- O painel do cristal volta a mostrar os botões quando outro mod altera a lista de botões do jogo.
- Se ainda assim ele vier vazio, feche e abra de novo: depois de duas vezes ele troca para uma janela simples, sem ícones. O último botão volta ao painel com ícones.

## O que mudou na 1.3.0

- Dez respirações (entraram Borboleta, Trovão, Maré, Lua e Neve) e 50 combos, sem precisar trocar.
- Katana refeita: lâmina curva de verdade, com linha de têmpera.
- Supremos, Insetos e Modo Instinto.
- Desvio de 50% com 12 animações.
- Lâmina Viva: quem segura a espada não perde mais o controle do corpo.
- Jardim Eterno mais de sete vezes maior. O centro nasce primeiro e o resto cresce enquanto você já está lá.
- Folhas de proteção não ficam mais grudadas depois de desligadas dentro do Jardim.
- Raposa refeita, com transformação filmada: as caudas nascem uma a uma antes do corpo.
- Deuses sem rosa: cada um tem a própria cor nos golpes, nos poderes e na transformação.
- Níveis 1 a 9 da fúria: só caudas e orelhas, nenhum corpo de raposa.

Mundo antigo: o Jardim é plantado de novo uma vez, em outro lugar da dimensão dele.

## O que foi testado

No servidor oficial do Bedrock (1.26.71), com jogadores simulados: combos, técnicas, supremos, insetos, desvios, escalada, Lâmina Viva, os deuses, a raposa, as proteções dentro do Jardim e o plantio completo dele.

O que o servidor não mostra é a **imagem**: modelos, animações e partículas foram conferidos só em desenho fora do jogo. Rastejar em vão de 1 bloco também só dá para conferir no celular.
