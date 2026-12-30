# Samurai Sakura: Mil Pétalas (v1.2.0)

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
| Katana Sakura | Uma katana só, com cinco respirações: Sakura, Noite, Aurora, Carmesim e Vento |
| Corpo de Pétalas | Enxame, sumir, passo das pétalas, asas gigantes, véu de névoa, Transformação Sakura |
| Proteção | Cúpula, casulo, folhas ao longe, Espada Guardiã, Chapéu Guardião |
| Ataques | Tsunami, tornados, tentáculos, meteoro, flor devoradora |
| Instinto da Sakura | Ligado, os poderes saem sozinhos em quem ameaça você |
| Mil Pétalas | Rio de lâminas autônomo, prisão que implode, corredor de espadas, asas brancas, mar de flores |
| Serpente Imperial | Serpente colossal que luta sozinha, obedece e deixa montar |
| Virar | 88 bichos do jogo, qualquer bloco, Lâmina Viva e 5 deuses |
| Fúria | Níveis 1 a 10: uma cauda por nível; no 10, a raposa gigante |
| Maldição | O bichão que não deixa você morrer |
| Servos | Samurais, arqueiros e esquadrão (homens e mulheres), golem, fênix, dragão para montar e animais |
| Construir | De casa a castelo, formas livres e desfazer |
| Vila e Acampamento | Vila com 14 construções e moradores com ofício; acampamento de sobreviventes que constroem a vida do zero |
| Expansão de Domínio | O Jardim Eterno, com poderes que só existem lá dentro |
| Natureza, Aparência e Ajustes | Amigos da Floresta, clima, colheita, roupas, chapéu, amigos e força dos poderes |

## Controles

- **Katana:** fica na bainha. Bater saca cortando, bater em sequência emenda os golpes e, parado, ela volta sozinha para a bainha.
- **Respirações:** com a katana na mão, agache 2 vezes e escolha. Usar solta a próxima técnica; agachado, sai a suprema.
- **Aura de Pétalas:** as pétalas em volta do corpo só aparecem com ela ligada no painel.
- **Lâmina Viva:** você finca no chão em forma de katana. Quem encostar pega você, e cada golpe dele solta pétalas junto.
- **Voar:** com as asas, pule 2 vezes. Pular sobe, agachar desce, parar paira.
- **Voltar ao normal:** agache 2 vezes em qualquer corpo diferente.
- **Habilidade do bicho ou sopro do dragão:** use o cristal.
- **Desvio:** metade dos golpes nem encosta. Dá para desligar em Ajustes.

## O que mudou na 1.2.0

- Nenhum poder usa mais o modo espectador, e todo corpo diferente tem volta (painel, agachar 2 vezes ou `/njsakura:voltar`).
- Animações religadas em tudo: katana no braço, asas, caudas, orelhas, maldição, deuses e braços retos do zumbi.
- Virou monstro, os monstros do jogo ignoram você.
- Lâmina Viva: quem pega você faz um pacto. Você anda com o corpo dele, mexe no inventário e usa os poderes.
- Espada Guardiã menor, que luta sozinha e corta flechas. Proteções ficam ligadas até você desligar.
- Povo novo: 28 pessoas, homens e mulheres, com cotovelo, joelho, cabelo e pano que balançam com o movimento. Soldados emendam golpes, desviam e aparam.
- Acampamento de Sobreviventes: cortam árvore, mineram, erguem casa bloco por bloco, plantam, caçam, cozinham, trocam e dormem.
- Serpente Imperial com corpo que segue o caminho da cabeça, gomo por gomo.
- Amigos da Floresta: todo bicho em volta, até monstro, luta por você.
- Dez poderes novos em Mil Pétalas e o modo automático Instinto da Sakura.
- Roupas com as costas limpas.

## O que foi testado

No servidor oficial do Bedrock (1.26.71), com dois jogadores simulados: todos os poderes de ataque e proteção, os bichos, o disfarce contra 12 monstros, a fúria do 1 ao 10, o bloco, o pacto da Lâmina Viva, a Espada Guardiã, os Amigos da Floresta, a serpente, os soldados, a vila, o acampamento e a ida e volta do Jardim.

O que o servidor não mostra é a **imagem**: modelos, animações e partículas foram conferidos só em desenho fora do jogo. Falta o teste no celular.
