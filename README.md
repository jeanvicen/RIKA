# RIKAR 0neajx — v3.1.0

Add-on da **Rika** para **Minecraft Bedrock de celular** (Play Store).
Versão de fã, sem afiliação com Mojang/Microsoft ou com os titulares da obra de inspiração.

Baixar o pacote desta versão: [RIKAR-0neajx-v3.1.0.mcaddon](https://github.com/jeanvicen/RIKA/releases/latest)

## Por que a versão antiga não aparecia

O `.mcaddon` que estava no GitHub **não levava as texturas**. Sem o PNG, o Minecraft não desenha a entidade: a Rika podia existir e você não via nada. A katana 3D na mão também ficava invisível. A v3 coloca modelo, textura, brilho, partículas, ícones e o orbe **dentro** do arquivo.

A entidade também não andava: faltava `movement.basic` e `navigation.walk`. Isso entrou nesta versão.

## Compatibilidade

- Play Store, conferido em 13/12/2026: o Minecraft Android está na **v26.70**.
- O manifesto pede motor **1.26.51 ou mais novo**, para o pacote aparecer tanto no 26.52 quanto no 26.70.
- Script estável: `@minecraft/server` **2.10.0** e `@minecraft/server-ui` **2.2.0**. Sem Beta APIs.
- Não foi executado dentro do app Android nesta máquina. A estrutura do pacote foi validada (JSON, texturas, manifesto). O teste no celular é seu.

## Instalar no celular

1. Atualiza o Minecraft na Play Store até o canto da tela inicial mostrar **v26.70** (ou no mínimo 26.51). Mais velho que isso e o pacote nem entra na lista.
2. Se já importou uma RIKAR antiga: Configurações → Armazenamento → apaga o pacote de **comportamento** e o de **recursos** da RIKAR.
3. Baixa o `.mcaddon` e abre com o Minecraft. O jogo importa **dois** pacotes.
4. Mundo **Criativo**. Ativa os dois: comportamento **e** recursos. Se só um estiver ligado, ela não desenha.
5. No criativo:
   - aba de ovos: **Rika**
   - equipamentos: **Katana da Rika** (dano 100) e **Orbe da Rika**

Não tem receita. No sobrevivência não crafta. Só criativo, ou `/function rika/dar_itens` se as trapacas estiverem ligadas. O painel **não precisa** de trapaca.

**Exceção: o Cristal Morph tem receita no survival** (veja a seção Morph NJ abaixo) — é o único item do pacote com receita, a pedido do Jean.

**Exceção: o Cristal Morph tem receita no survival** (veja a seção Morph NJ abaixo) — é o único item do pacote com receita, a pedido do Jean.

**Exceção: o Cristal Morph tem receita no survival** (veja a seção Morph NJ abaixo) — é o único item do pacote com receita, a pedido do Jean.

## Como jogar

Segura a **Orbe da Rika** (bola com o rosto dela) e aperta usar / segurar. No celular é o botão de interagir.

| Botão | O que faz |
|---|---|
| Invocar | Ela sobe do chão, grita e te segue |
| Despedir | Afunda, abre um buraco de sculk e o buraco fecha |
| Guardiã | Vai no monstro, bate e come zumbi. Não apaga o mapa |
| Voo | Te carrega para onde você olha |
| Gigante | Fica 5 vezes maior, te põe em cima e esmaga o chão |
| Fúria | Onda que quebra terreno até 100 blocos. Não te acerta |
| Cura | +20 corações por 10 minutos |
| Grito | NINGUÉM MEXE COM ELE |

- Com ela viva, o dano em você é cancelado, menos o vazio.
- Se outro jogador te bater, ela vai atrás e quebra o caminho até ele.
- Se ela morrer, o script tenta trazê-la em 20 segundos.
- Vida: 2400 (1200 corações). Sem barra de chefe.
- A katana, na mão, sai da bainha e tem um fio de energia.


## MORPH NJ — novo na v3.1.0 (não mexe na Rika)

Vire qualquer mob, animal ou bloco do jogo com o **Cristal Morph**:

- **Item:** Cristal Morph — no Criativo, na aba de itens, ou com
  `/function rika/morph` (também vem no `/function rika/dar_itens`).
  Receita no survival (sem absurdo): **Pérola do End + Diamante +
  Fragmento de Ametista** (sem formato, na mesa de trabalho).
- **Usar:** segura o cristal e aperta botão direito (toque longo no
  celular) — abre o **painel de verdade** (formulário): categorias
  Hostis / Chefes / Passivos e Animais / Aquáticos / Blocos. Escolhe a
  forma e pronto — **sem o cristal, o jogo é Minecraft normal**, nada
  de morph, nada de painel.
- **Voltar ao normal:** usa o cristal de novo — o painel abre mostrando
  **APENAS o botão "Voltar ao normal"**.
- **Como vira de verdade:** você fica invisível e sem nome em cima, e um
  mob vanilla de verdade aparece no seu lugar, com as animações vanilla
  dele (andar, nadar, voar). Jogue em 3ª pessoa para ver a sua forma.
- **Cada forma dá o que o mob tem:** vida (corações amarelos de absorção
  quando passa de 20), dano do soco, habilidades (Enderman teletransporta,
  Blaze/Ghast soltam bola de fogo, Creeper explode ao morrer, Warden dá
  grito sônico, Esqueleto atira flecha, etc.) e fraquezas (morto-vivo
  queima no sol, Enderman/Blaze tomam dano na água, peixe sufoca fora
  d'água). Detalhes de todas as formas em `MORPH.md`.
- **Blocos:** Grama, Pedra, Tronco, Tábuas, TNT (explode ao morrer),
  Areia, Vidro e Obsidiana — parado, com a cara do bloco.
- **Limites honestos:** o voo é aproximado (pulo alto + queda lenta +
  levitação ao subir, não é voo livre); a aranha não escala parede
  (vira pulo alto); o Ender Dragon é gigante e o corpo fica atrás de
  você; formas com menos de 20 de vida tomam dano extra (o Bedrock não
  deixa abaixar a vida máxima do jogador); mobs hostis quase não te
  percebem enquanto você está invisível (é o disfarce funcionando).

## O que o Bedrock não faz

O modelo é voxel: cubo, osso e textura, no estilo das folhas de referência. Não vira um filme nem um corpo liso. A boca, os braços, a cauda, o surgimento, o voo e o grito são animações de osso. A katana é um modelo 3D pregado na mão do personagem do Minecraft; o jogo não troca o corpo inteiro do jogador como num jogo de luta.

## Pastas

- `RIKAR_BP/` comportamento, itens e script do painel
- `RIKAR_RP/` modelo, texturas, animações, orbe e katana
- `legado/receitas-sobrevivencia/` receitas antigas, de fora do pacote de propósito
- `docs/referencias/` as fotos que guiaram o modelo (não são print do jogo)
- `build_v3.py` aplica a correção da v3 em cima do visual da v2.1
- `build_morph.py` gera o Morph NJ (v3.1.0) em cima da v3.0.0
- `MORPH.md` lista todas as formas do Morph NJ com vida, dano, habilidade e fraqueza
- `build_morph.py` gera o Morph NJ (v3.1.0) em cima da v3.0.0
- `MORPH.md` lista todas as formas do Morph NJ com vida, dano, habilidade e fraqueza
- `build_morph.py` gera o Morph NJ (v3.1.0) em cima da v3.0.0
- `MORPH.md` lista todas as formas do Morph NJ com vida, dano, habilidade e fraqueza
- `python3 validate.py` confere JSON, UUIDs e se as texturas existem

Os geradores antigos (`build_v2.py`, `build_v21.py`, `build_part*.py`) continuam no repositório.

## Referências visuais

As imagens abaixo foram enviadas como **referências conceituais** para orientar a modelagem, poses e animações. Elas não são capturas do add-on em funcionamento.

### Katana de Yuta — forma e bainha

![Referência da katana de Yuta em várias vistas, com bainha e energia amaldiçoada](docs/referencias/01-katana.jpg)

### Rika — voo, ataques e guarda

![Referência de voo, descida, ataques com garras e posição de guarda da Rika](docs/referencias/02-voo-ataques.jpg)

### Rika — expressões e animação facial

![Referência de expressões faciais e abertura da boca da Rika](docs/referencias/03-expressoes.jpg)

### Rika — invocação e aparição

![Referência da Rika emergindo do chão e sendo invocada](docs/referencias/04-invocacao.jpg)

### Rika — proteção do jogador

![Referência da Rika como guardiã e protegendo o jogador](docs/referencias/05-protecao.jpg)

### Rika — modelo em várias vistas

![Referência da modelagem da Rika vista de frente, lados, costas, cima e baixo](docs/referencias/06-modelagem.jpg)
