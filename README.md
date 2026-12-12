# RIKAR 0neajx — v2.1.0

Add-on experimental para Minecraft Bedrock, com katana voxel e entidade inspirada nas referências de Rika. Inclui Behavior Pack (BP) e Resource Pack (RP).

## Compatibilidade declarada

- A ficha oficial do Minecraft Android no Google Play mostra a versão 26.70 (consulta em 12/12/2026).
- Os manifestos declaram `min_engine_version` 1.26.70.
- BP importa `@minecraft/server` 2.10.0 e `@minecraft/server-ui` 2.2.0. A documentação Microsoft consultada lista essas versões na trilha estável. Não usa manifesto v3/preview.
- Isso não prova importação ou funcionamento no cliente Android: esta compilação não foi executada dentro do Minecraft. Faça backup e teste numa cópia do mundo; habilite cheats.

## Recursos e limites

- Katana voxel customizada/attachable, dano configurado em 100.
- Cabeça abre painel com Invocar/Despedir, Seguir/Ficar, Montar, Gigante, Fúria opcional, Cura e Grito.
- Modelo de Rika com 15 ossos, 93 cubos, texturas, oito animações, controladores e partículas.
- O painel associa a invocação ao jogador por tag e chama a API de tameable owner. O painel seleciona apenas a Rika vinculada a esse jogador. O componente de tame pelo item katana também existe.
- A entidade tem 2000 pontos de vida configurados (1000 corações), não é invulnerável nem imortal.
- Cura: absorção temporária e regeneração; não concede corações permanentes. A interpretação como +20 corações por 10 min depende da exibição/consumo do jogo.
- Montaria usa o mecanismo `ride` do Bedrock; voo controlável completo não foi comprovado.
- Respawn após 20 s está implementado via evento de morte, desde que o dono esteja online; ainda precisa de teste de jogo.
- Fúria só ativa após confirmação. Dano em área e knockback indiscriminado foram removidos para reduzir risco a aliados e ao mundo; não destrói blocos.
- Ataque deliberado contra jogador agressor e proteção completa em multiplayer não estão comprovados. O script cancela dano da Rika a jogador não dono, mas IA/comportamento depende do runtime.
- Sons usam IDs do Minecraft, sem voz/áudio próprio. Aparência é interpretação voxel inspirada, não reprodução 3D fiel.

## Instalação (Android)

1. Baixe e abra o `.mcaddon` no Android usando Minecraft.
2. Em um mundo de teste, habilite os dois pacotes e cheats.
3. Obtenha itens no Criativo ou use `/function rika/dar_itens`.
4. Use a Cabeça da Rika para abrir o painel. Comece numa cópia/backup do mundo.

## Estrutura

- `RIKAR_BP/` — entidade, itens, receitas, funções e script do painel.
- `RIKAR_RP/` — modelo, texturas, animações, render controllers e partículas.
- `build_v21.py` e `build_v2.py` — scripts geradores; `validate.py` verifica estrutura e cria o `.mcaddon`.

## Verificações

O validador estrutural passou em 149 verificações: JSON, UUIDs, referências de geometria/animações/texturas, identificadores, manifestos e integridade ZIP. Isso não comprova execução do formulário, interações, efeitos, sons, animações, montaria ou respawn no Android. Não há screenshots capturadas dentro do jogo.

Jujutsu Kaisen e personagens/nome associados pertencem a seus titulares. Add-on de fã sem afiliação com Mojang/Microsoft ou titulares. Referências visuais foram usadas como guia.
