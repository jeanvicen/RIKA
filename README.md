# RIKAR 0neajx — v2.1.0

A maldição **RIKA** (Jujutsu Kaisen) no Minecraft Bedrock: a **Katana da Rika** 3D
e a **Rika invocável** que te segue, te protege, voa com você e grita
"NINGUÉM MEX E COM ELE!".

Feito para **Minecraft Bedrock 26.70** (Deep Freeze). O painel usa a
Scripting API **estável** (@minecraft/server 2.10.0 + @minecraft/server-ui
2.2.0) — **não precisa de Beta APIs**. Cheats precisam estar ligados para
as funções e para os botões do painel funcionarem.

## O que vem no addon

- **Katana da Rika** — 3D (cabo vermelho com faixa, guarda dourada com aro,
  lâmina prateada com fio brilhante, saya preta com cordão branco). Dano **100**.
- **Cabeça da Rika (controle remoto)** — botão direito no PC / toque longo
  no celular abre o **Painel da Rika de verdade** (formulário com botões):
  Invocar, Despedir, Seguir/Ficar, Voar comigo, Modo Gigante, Modo Fúria,
  Curar, Grito. Abre **quantas vezes quiser** — só a invocação tem 20 s
  de recarga, e o item nunca é consumido.
- **Rika** — vida **2000** (1000 corações), dano 60, imune a fogo, voa,
  te segue e protege você de monstros. Domar com a katana; domada, dá pra
  montar nela e voar.
- **Modo Gigante** (2.5x, 4000 de vida, dano 150) e **Modo Fúria**
  (dano 200 + rugido que empurra tudo).
- **Cura** — +20 corações de absorção por 10 minutos.
- **Visual v2.1.0** — modelo refeito com mais detalhe (núcleo roxo no peito,
  dentes em cima e embaixo, pontas de chifre e de garra, cauda em 3 partes,
  base enrolada), textura **256x256** com sombreamento, camada de **brilho**
  que acende no escuro (olhos vermelhos, núcleo e veias roxas), partículas
  de energia amaldiçoada roxa ao invocar/gritar/atacar, animações suaves
  com transições, e sons em camadas (ghast + ender dragon + wither + warden).

## Como usar

```
/function rika/dar_itens   — recebe a katana e a cabeça
/function rika/invocar     — invoca a Rika
/function rika/painel      — mostra todos os comandos na tela
/function rika/curar       — +20 corações por 10 min
/function rika/furia       — Modo Fúria (dano 200)
/function rika/gigante     — Modo Gigante (2.5x)
/function rika/grito       — o grito da Rika
/function rika/normal      — volta ao normal
/function rika/despedir    — Rika volta para a sombra
```

- **Abrir o painel:** cabeça na mão + botão direito (toque longo no celular).
- **Invocar:** botão "Invocar a Rika" no painel (ou /function rika/invocar).
- **Despedir:** cabeça na mão + pressionar e segurar na Rika.
- **Domar:** usa a Katana da Rika nela. Domada, interage nela para montar e voar.
- **Katana na mão:** a katana 3D agora usa o sistema de attachable com
  binding + animações de segurar (1ª e 3ª pessoa) — antes ela não era
  presa ao osso da mão e sumia da tela. A saya não aparece na mão: a
  katana é segurada desembainhada, como no combate.
- **Sobrevivência:** as receitas são MUITO difíceis de propósito
  (Netherite + Estrela do Nether + Totem + Cabeça de Dragão). No Criativo é só
  pegar com `/function rika/dar_itens`.

## Arquivos

- `RIKAR_BP/` — comportamento (entidade, itens, receitas, funções,
  `scripts/main.js` — o painel de verdade, Scripting API estável)
- `RIKAR_RP/` — recursos (modelos, texturas 256x256, animações,
  `particles/` com `rika:cursed_flame` e `rika:cursed_burst`)
- `build_v2.py` — gerador da v2.1.0 (geometria, texturas, animações, funções)
- `build_part1.py` … `build_part4.py` — geradores originais da v1.0.x (histórico)
- `validate.py` — validação estrutural (JSON, referências, texturas, partículas,
  sons, .mcaddon). Rodar com `python3 validate.py`.
- `RIKAR-0neajx-v1.0.1.mcaddon` — versão anterior, guardada.
- `RIKAR-0neajx-v2.1.0.mcaddon` — versão atual.

## Screenshots

> ⚠️ **Ainda não há screenshots dentro do jogo.** Nenhuma imagem desta seção
> foi capturada ainda — quando o Jean testar no celular, as fotos reais vão
> aqui. Nada aqui é imagem gerada ou fake.

- [ ] Rika invocada de dia
- [ ] Rika à noite (brilho roxo/vermelho no escuro)
- [ ] Katana na mão (1ª e 3ª pessoa)
- [ ] Modo Gigante e Modo Fúria
- [ ] Painel `/function rika/painel` na tela

## Limites honestos (Bedrock)

- A camada de brilho **não ilumina** os blocos ao redor — só a própria Rika
  brilha no escuro (como os olhos do enderman).
- O som do grito usa sons originais do Minecraft em camadas; não dá pra
  importar áudio customizado sem arquivos de som próprios.
- A animação de grito toca quando a Rika ruge no Modo Fúria
  (`query.is_roaring`); o comando `/function rika/grito` toca os sons e as
  partículas na hora.
- A animação de afundar (`despawn`) existe, mas a despedida usa
  `instant_despawn` — ela some na hora, com partículas roxas cobrindo a saída.
- Partículas e brilho precisam de teste no celular: se algo não aparecer,
  o jogo ignora silenciosamente (não quebra o addon).

## Changelog

Ver `CHANGELOG.md`.
