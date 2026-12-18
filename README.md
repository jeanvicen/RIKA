# Chastiefol NJ v1.0.0 — Lança Espiritual do King (versão do 0neajx)

Versão NJ da Lança Espiritual Chastiefol (Os Sete Pecados Capitais), feita a partir
do mod original **Chastiefol v1.7.15, de Embermora Studio** — com autorização do
criador para criar uma versão por cima e devolver para ele atualizar.

- Pacotes: `Chastiefol_NJ_BP/` + `Chastiefol_NJ_RP/`
- Arquivo final: `Chastiefol-NJ-v1.0.0.mcaddon` (880 KB, 82 arquivos)
- Alvo: Minecraft Bedrock celular (Play Store), versão 26.70
- API: `@minecraft/server` 2.10.0 + `@minecraft/server-ui` 2.2.0 (estável, sem Beta)
- Namespace interno: `njking:` (o original usa `king:` — os dois podem ficar
  instalados juntos sem conflito)

## Como obter a lança

1. Importe o `.mcaddon` no Minecraft e crie um mundo com os dois pacotes ativos.
2. No Criativo, pegue o **Ovo de Invocação "Chastiefol"** (aba de ovos) e use no chão.
   Também funciona com `/summon njking:spear_guardian`.
3. A lança se vincula a você e entrega o item **"Lança do King"** (não some ao
   morrer, não dá para jogar fora).
4. **Usar o item** abre o menu de formas. **Agachar + usar** sobe na lança para voar.

Não precisa de receita nem de comando para jogar — só o ovo no criativo.
Ative as opções de jogabilidade experimental nas configurações do mundo
(como o original recomenda) para todas as habilidades funcionarem.

## As 9 formas (+ Verdadeira Lança Espiritual)

| Nº | Forma | O que faz | Dano / detalhe |
|----|-------|-----------|----------------|
| 1 | **Lança** (Lança Guardiã) | Flutua ao seu lado e ataca monstros sozinha até 15 blocos; dá para montar nela e voar | 20 (45 evoluída) |
| 2 | **Guardian** (Urso de Musgo) | Urso gigante que luta sozinho contra monstros (20 blocos); **imortal** — nada machuca ele, ele se cura e renasce se morrer | 18, 400 HP |
| 3 | **Fossilization** | Lança que petrifica quem é perfurado (lentidão/fraqueza/fadiga por 6 s, 12 s evoluída); quem morre por ela vira estátua de pedra | 14 (32 evoluída) |
| 4 | **Sunflower** (Girassol) | Planta um girassol gigante que mira sozinho (alvo que você atacou ou monstro mais próximo, 36 blocos) e dispara um raio dourado em área após 1,5 s de carga | 200 + 50% da vida máx. do alvo (500 + 90% evoluída), raio 7 blocos (11 evoluída), **recarga 30 s** |
| 5 | **Adagas** | 12 adagas flutuantes que atacam monstros sozinhas até 15 blocos | 8 cada (20 evoluída) |
| 6 | **Yggdra Cloth** | Veste a armadura leve do King (peitoral de verdade): velocidade, força e pulo; **pulo duplo = voo no survival** (espaço sobe, agachar desce, pulo duplo desliga) | efeitos II (IV evoluída) |
| 7 | **Luminosity** | Esfera luminosa que flutua com você e coloca luz (nível 15) onde ela passa; te dá visão noturna | ilumina o caminho |
| 8 | **Pollen Garden** | Domo selado de 8 blocos plantado onde você ativou: ninguém entra nem sai; cura aliados (regeneração + resistência + absorção), limpa veneno/fraqueza etc., e faz plantações/flores crescerem dentro como farinha de osso | cura e defesa em área |
| 9 | **Travesseiro** | Modo descanso: travesseiro flutua ao seu lado e te cura (regeneração; saturação quando evoluído) | cura passiva |
| 10 | **True Spirit Spear** | Botão no menu que liga/desliga a **Verdadeira Lança Espiritual**: todas as formas ficam evoluídas — maiores (escala 1,4×–3,4×), mais dano e efeitos mais fortes | toggle, não é uma forma separada |

## Como trocar de forma e voar

- **Trocar de forma:** segure a "Lança do King" e use (botão direito / toque longo).
  Abre o menu com as 9 formas + o botão da Verdadeira Lança. Só uma forma por vez.
- **Voar na lança:** forma 1 ativa, **agache + use** o item da lança — você monta
  nela e controla no ar (a lança voa com `flying_speed` 0,35). Descer dá queda suave.
- **Voar com a armadura:** forma 6 (Yggdra Cloth), **pulo duplo** no ar liga o voo
  também no survival; espaço sobe, agachar desce.
- Ao entrar no mundo, um poema de boas-vindas aparece e a sua última forma é restaurada.

## O que mudou do original para a versão NJ

- **Namespace `king:` → `njking:`** em todos os 48 arquivos de texto (257 referências),
  incluindo entidades, itens, propriedades, eventos, animações (`animation.njking.*`),
  geometrias, render controllers, partículas e propriedades dinâmicas; 19 texturas PNG
  renomeadas `king_*` → `njking_*`. Verificado: zero referências ao namespace antigo.
- **Novos UUIDs** nos dois manifests (BP, RP, módulos e dependência BP→RP).
- **Versão 1.0.0 NJ**, `min_engine_version` 1.26.51, nomes "Chastiefol NJ (BP)/(RP)",
  autores 0neajx + Embermora Studio, descrição com crédito ao original.
- **API atualizada:** `@minecraft/server` 1.16.0 → **2.10.0** e `server-ui` 1.3.0 → **2.2.0**
  (as APIs estáveis do Bedrock 26.70, as mesmas usadas no RIKAR v3). Nenhuma mecânica
  foi alterada por causa disso — o `main.js` usa apenas APIs que existem iguais nas
  duas versões (eventos, intervalos, propriedades dinâmicas, ActionForm).
- Textos do menu/poema: título "Chastiefol NJ", crédito "0neajx • baseado em Embermora Studio".
- **Nenhuma forma ou mecânica foi removida ou inventada.** Tudo igual ao original.

## Divergências página × código (achadas no estudo)

- A página do CurseForge lista as formas 1ª, 2ª, 3ª, 4ª, 5ª, **7ª Luminosidade**,
  **8ª Jardim de Pólen** e Travesseiro — ela **pula a 6ª forma (Yggdra Cloth)** na lista,
  mas o código tem a forma 6 completa (armadura + voo de pulo duplo). A versão NJ mantém as 9.
- A página não menciona o botão **True Spirit Spear (10ª opção)** nem o voo montado na
  lança — os dois existem no código e estão na versão NJ.
- O resto confere: nomes, descrições e ordem das formas são iguais no código.

## Validação

- `python3 validate_nj.py`: **52 PASS / 0 FAIL** (JSONs válidos, manifests, UUIDs,
  referências de geometria/textura/animação/render controller/partícula, itens,
  propriedades e eventos usados no script, as 9 formas + toggle, estrutura do .mcaddon).
- `node --check` no `main.js`: OK.
- `build_nj.py` refaz a versão NJ do zero a partir do original em `~/workspace/chastiefol/`.

## Limites honestos

- **Não testado dentro do Minecraft** — a validação é estrutural (JSON, referências,
  sintaxe). O teste no celular do Jean confirma: ovo vinculando, menu abrindo,
  cada forma atacando, voo na lança e pulo duplo da armadura.
- O ovo de invocação é o ovo gerado pelo jogo para a entidade (não há um item de ovo
  separado no pacote — igual ao original).
- O upgrade de API 1.16 → 2.10 não mudou nenhuma chamada, mas só o jogo rodando
  confirma 100% que nada regrediu.
