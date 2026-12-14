# RIKAR 0neajx — v2.1.1

Add-on experimental para Minecraft Bedrock, com katana voxel e entidade inspirada nas referências visuais fornecidas. Inclui Behavior Pack (BP) e Resource Pack (RP). Esta é uma versão de fã, sem afiliação com Mojang/Microsoft ou com os titulares da obra de inspiração.

## Compatibilidade

- A página oficial do Minecraft Android no Google Play informa a versão 26.70 (consulta em 13/12/2026); os manifestos declaram `min_engine_version` 1.26.70.
- BP usa `@minecraft/server` 2.10.0 e `@minecraft/server-ui` 2.2.0. São dependências declaradas no manifesto; a importação e compatibilidade no app Android não foram testadas aqui.
- Antes de usar, faça backup e teste numa cópia do mundo; o add-on pede cheats para funções e comandos.

## O que está incluído no pacote

- Katana attachable/modelada em geometria voxel, dano configurado em 100 e cabeça para abrir um formulário de controle.
- Entidade Rika com modelo de 15 ossos/93 cubos, animações e partículas definidas no Resource Pack.
- Menu com Invocar/Despedir, Seguir/Ficar, Montar, Gigante, Fúria, Cura e Grito.
- Modo Fúria requer ativação deliberada e não executa dano em área ou empurrão indiscriminado. Não há destruição de blocos.
- Vida configurada em 2000 pontos. A montaria usa o sistema `ride` do Bedrock; voo controlável não foi comprovado.
- Sons são IDs de sons incluídos no Minecraft. Não foram incluídos áudios proprietários externos.

## Correções desta revisão v2.1.1

- O validador agora usa a pasta do próprio repositório, sem depender de `~/workspace/rika-mod`.
- As texturas PNG e os ícones do pack foram restaurados ao código-fonte; o clone agora é recompilável sem depender de arquivos escondidos dentro do pacote antigo.
- Todos os manifestos e funções estão alinhados com v2.1.1.
- Os comandos de controle usam apenas a Rika mais próxima, em até 64 blocos e na mesma dimensão, evitando que um jogador controle a entidade de outro no multiplayer.

## Limites conhecidos

- **Painel:** corrigido nesta versão para usar `Entity.runCommand`, compatível com a mudança documentada na Script API 2.x, que removeu o método assíncrono. Ainda falta abrir e usar o formulário no Minecraft real.
- **Dono e multiplayer:** a entidade pode ser domada pela katana, mas a invocação do painel não estabelece associação persistente confiável com o jogador. Proteção individual contra jogadores, seleção correta do dono e comportamento em multiplayer não foram testados nem garantidos.
- **Respawn automático:** não está implementado. A tabela de loot pode deixar a cabeça para invocar novamente.
- **Cura:** a função configura absorção temporária por 600 segundos e regeneração breve; a quantidade efetiva exibida no jogo deve ser testada.
- **Animações/visual:** modelo e animações são uma interpretação voxel própria, não uma reprodução 3D fiel. Aparência, animações, spawn/retorno pelo solo e katana na mão precisam de inspeção in-game.
- Não foi executado no Minecraft Android, nem em Realm/servidor; os comportamentos acima não devem ser tratados como validação de runtime.

## Instalação Android

1. Baixe `RIKAR-0neajx-v2.1.1.mcaddon` e abra-o com Minecraft.
2. Em um mundo de teste, habilite BP e RP, faça backup e ligue cheats.
3. Use os itens do Criativo ou `/function rika/dar_itens`; use a Cabeça da Rika para abrir o formulário.

## Arquivos e validação

- `RIKAR_BP/` — entidade, itens, receitas, funções e script do formulário.
- `RIKAR_RP/` — modelo, texturas, animações, controladores e partículas.
- `RIKAR-0neajx-v2.1.1.zip` — fontes BP/RP, geradores, README e validador.
- `RIKAR-0neajx-v2.1.1.mcaddon` — BP/RP prontos para importar.
- `python3 validate.py` valida JSON, UUIDs, referências, texturas e o ZIP do add-on (testado nesta versão: 152 verificações).

A validação estrutural e o empacotamento não comprovam o funcionamento no Minecraft; ainda é necessário testar a importação e o painel dentro do Bedrock Android. Referências visuais/nome associados a Jujutsu Kaisen pertencem aos respectivos titulares; este projeto de fã não reivindica propriedade ou afiliação.

## Referências visuais

As imagens abaixo foram enviadas como **referências conceituais** para orientar a modelagem, poses e animações. Elas não são capturas do add-on em funcionamento e não representam recursos comprovadamente implementados.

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

> Referências visuais fornecidas por Jean. Personagens e nomes associados a Jujutsu Kaisen pertencem aos seus respectivos titulares; projeto de fã sem afiliação.
