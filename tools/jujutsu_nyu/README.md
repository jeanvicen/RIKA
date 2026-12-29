# Jujutsu Nyu v1.0.0

Add-on de batalha para Minecraft Bedrock no celular, **criado por @0neajx**. Clãs, técnicas, maldições, expansões, armas,
roupas, modelos, texturas e animações são originais.

- Pacotes: `JujutsuNyu_BP/` + `JujutsuNyu_RP/`
- Alvo: Bedrock 26.51 ou mais novo (testado no servidor oficial 26.70) · `@minecraft/server` 2.10.0 e `@minecraft/server-ui` 2.2.0, sem Beta
- Namespace: `nyu:`

## Instalar

1. Abra o `.mcaddon` no celular; o Minecraft importa os dois pacotes.
2. Crie um **mundo novo** com os dois pacotes ativos (o mod cria duas dimensões próprias; faça cópia antes de usar em mundo antigo).
3. Entre: cada jogador recebe o Pergaminho dos Clãs.

**Coloque o Nyu na cabeça antes de liberar o criativo para os outros: o primeiro que vestir vira o Rei.**

## Controles

| O que | Como |
|---|---|
| Abrir o painel de poderes | segurar a orbe e agachar 2 vezes |
| Soltar o poder escolhido | usar a orbe |
| Carregar energia | segurar a orbe e ficar agachado |
| Técnicas da arma | segurar a arma, agachar 2 vezes, escolher; depois usar a arma |
| Enfaixar | só segurar a faixa |
| Cadeira de rodas | usar o item; bater nela guarda de volta |

## O Rei (raça Demo)

Item **Nyu** no inventário criativo, vestido na cabeça (o resto da roupa fica livre). Entrega a Orbe Negra e abre: 22 poderes próprios,
todos os poderes dos clãs, as 12 expansões, voo, 6 fases de fúria até a Raposa das Cem Caudas, escudos de pétalas e de sangue, o Reino com trono,
arsenal com todos os itens do mod e da base do jogo e controle das pessoas (liberar poder, trocar clã, nível, virar maldição, missão, posto, matar servo).
O frasco com o sangue dele transforma quem bebe em maldição; mais doses, mais força.

Se o Rei perder o acesso, quem administra o mundo usa `/scriptevent nyu:soltar_rei`.

## Clãs

Um dono por clã; só o Rei troca. Sem Rei no mundo, os poderes abrem por nível.

| Clã | Tema | Expansão |
|---|---|---|
| Véu Astral | gravidade e constelações | Observatório Sem Fim |
| Tear Carmesim | fios que cortam tudo | Tear das Mil Lâminas |
| Domador de Máscaras | captura e invoca maldições | Teatro das Máscaras |
| Guardião do Carrilhão | adaptação; vira Colosso | Catedral dos Sinos |
| Escriba de Tinta | ordens que o mundo obedece | Biblioteca Submersa |
| Ferreiro Solar | fogo do meio-dia | Forja do Sol |
| Lâmina Errante | corpo sobre-humano, zero energia | Bosque da Lua |
| Lanterneiro | lobos de luz e lanternas | Festival das Lanternas |
| Sem Clã | o básico; sem limite de donos | nenhuma |

Só do Rei: Céu Espelho, Sakura Eterna, Santuário Invertido e Coração Carmesim.

## Corpo

- Golpe de corte pode decepar braço ou perna. Ferida aberta sangra até matar; a faixa estanca.
- Humano não regenera. Maldição regenera devagar.
- Sem as pernas rasteja; sem nada fica parado; sem os braços não usa técnica.
- Quem "morre" dentro de uma expansão continua de pé até ela fechar. Aí humano desaba e volta ao nível 1; maldição fica em pedaços e se refaz.
- Há teto de dano por golpe e por conjurada: nenhuma técnica mata sozinha quem está de vida cheia. Exceção: "Apagar da Existência", só do Rei.

## Mundo

8 maldições de classe C a Z, 6 estruturas grandes e raras (terra e água), 20 Brasas Ancestrais (poder por marco de 5, 10, 15 e 20, com pequena chance de
possessão), 10 armas com 3 técnicas cada, 4 trajes, comidas com efeito. Receitas usam o Núcleo, que cai das maldições.

## Mexer no projeto

```
python3 tools/jujutsu_nyu/gerar.py --sem-icones   # refaz modelos, texturas, animações, itens e entidades
python3 tools/jujutsu_nyu/conferir.py             # tudo que os scripts citam existe nos pacotes?
python3 tools/jujutsu_nyu/empacotar.py            # gera o .mcaddon
```

Os scripts em `JujutsuNyu_BP/scripts` são escritos à mão. Ao mudar algo, suba a versão nos dois `manifest.json`.

## Limites conhecidos

- Os testes foram feitos no servidor oficial com jogadores simulados. Primeira pessoa, posição das armas na mão, altura no trono/raposa e desempenho precisam ser vistos no celular.
- O Bedrock de celular não deixa add-on criar shader próprio: o brilho vem de textura emissiva, partículas, neblina e céu.
- O bonequinho do corpo fica junto da barra de energia. "Do lado dos corações" existe nos ajustes, como beta.
