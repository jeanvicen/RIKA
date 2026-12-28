# Fúria Astral NJ v1.0.0

Add-on para Minecraft Bedrock 1.26.60 ou mais novo. Universo, nomes, modelos, sons e arte são originais.

## Instalar
Abra `Furia-Astral-NJ-v1.0.0.mcaddon`, ative os dois pacotes no mundo e entre. Não precisa de experimentos.

## Controles
| Ação | Como fazer |
|---|---|
| Escolher a raça | O painel abre na primeira entrada. Vale para sempre naquele mundo. |
| Abrir a roda | Com o Orbe na mão, agache 2 vezes seguidas |
| Usar o poder escolhido | Com o Orbe na mão, em pé, use/segure |
| Mudar de página | Setas dos lados da roda |
| Voltar ao normal | Na roda, toque no centro ou em "Destransformar" |
| Voar | Pule e aperte pular de novo no ar (ou "Voar" na roda). Pular sobe, agachar desce, correr acelera |
| Tirar/pôr o traje | Use o Bracelete Astral |
| Cor do traje, cenas, terreno, rivais | Roda > Ajustes |
| Cabelo do personagem aparecendo por baixo | Roda > Ajustes > Corpo completo |

## Formas dos Kharun, da mais fraca à mais forte
| # | Forma | Efeito próprio | Golpes |
|---|---|---|---|
| 1 | Centelha | nenhuma | Fagulhas, Estopim, Impulso |
| 2 | Ferrugem | mais resistência | Serra Rubra, Chuva de Sucata, Bigorna |
| 3 | Vendaval | muito mais rápido | Navalhas de Ar, Ciclone, Rastro |
| 4 | Musgo Ancestral | regeneração | Raízes, Seiva, Clareira |
| 5 | Âmbar Vivo | mais resistência | Enxame, Prisão de Resina, Ferrão |
| 6 | Maré Lunar | respira e enxerga na água | Vagalhão, Jato Abissal, Ressaca |
| 7 | Coroa Glacial | socos congelam | Estalactites, Sepulcro Branco, Agulha Zero |
| 8 | Tempestade | choca quem chega perto | Trovoada, Arco Voltaico, Descarga |
| 9 | Fantasma | desvia de 35% dos golpes | Ecos, Atravessar, Lamento |
| 10 | Casca de Titã | mais resistência, imune a fogo | Palma da Montanha, Muralha, Abalo |
| 11 | Abissal | respira e enxerga na água | Isca Luminosa, Tentáculos, Pressão |
| 12 | Sangue de Cometa | muito mais rápido | Queda do Cometa, Periélio, Poeira Rubra |
| 13 | Fera Ancestral | força enorme com pouca vida | Garras, Uivo, Caçada |
| 14 | Obsidiana | devolve metade do dano | Estilhaçar, Mil Lâminas, Espelho Negro |
| 15 | Miragem | desvia de 50% | Legião, Prisma, Caleidoscópio |
| 16 | Eclipse | à noite bate mais forte e regenera | Penumbra, Anel Solar, Totalidade |
| 17 | Destino Gêmeo | força enorme com pouca vida | União, Dupla Hélice, Polos |
| 18 | Coração de Pulsar | pulsa dano em volta | Batida, Farol, Ritmo Mortal |
| 19 | Véu Estelar | **desvia de tudo** | Constelação, Contragolpe, Noite Eterna |
| 20 | Supernova | socos queimam | Colapso, Ejeção, Chuva Estelar |
| 21 | Horizonte | prende quem chega perto | Buraco Negro, Força de Maré, Jato Polar |
| 22 | Aurora Soberana | regeneração | Cortina Boreal, Coroa Boreal, Amanhecer |
| 23 | Quasar | socos queimam | Feixe Quasar, Bombardeio, Passo Quasar |
| 24 | Singularidade Primordial | desvia de 60%, regenera, imune a fogo | Gênese, Última Luz, Queda do Firmamento |

Todas têm também: Disparo Astral, Casulo, Passo Astral, Concentrar, Sentir Presença.

## Soberano do Vazio
Apagar Ser, Apagar Lugar, Apagar Horizonte, Apagar Hostis, Devolver, Silêncio, Banir, Peso do Nada, Sem Chão, Boca do Vazio, Decreto do Céu, Selo de Existência, Sentinelas, Passo Nulo, Metade, Fim de Tudo.

## Zelador Celeste
- **Zelador (desvia de 35%)**: Rebobinar, Sopro de Vida, Lança de Luz, Chuva de Penas, Dobra de Luz, Santuário, Toque do Sono, Purificar
- **Arqui-Zelador (50%)**: Refazer Mundo, Viagem Astral, Astrolábio, Treino Celeste, Órbita Santa, Segunda Chance, Bênção da Terra, Conter
- **Grão-Zelador (100%)**: Hora Parada, Aurora Final, Juízo, Escolta, Anular Golpe, Decreto Celeste

## Os 9 Estilhaços de Aurora
1. Faça a Bússola de Aurora: uma bússola com 4 fragmentos de ametista em volta. Use para achar o próximo estilhaço; rivais também derrubam.
2. Faça a Cápsula das Auroras: diamante no centro, ametista nos 4 lados, obsidiana nos cantos.
3. Com os 9, use a cápsula a céu aberto. Cethyr, a Baleia das Auroras, realiza um desejo pronto ou escrito.

## Comandos (precisa de trapaças)
`/scriptevent nja:raca kharun|vazio|celeste` · `nja:forma <id>` · `nja:poder <id>` · `nja:rival errante|duelista|colosso|devorador` · `nja:desejo <texto>` · `nja:reset` (escolher raça de novo)

## Gerar de novo
`python3 construir.py` nesta pasta (precisa de numpy e Pillow). Ele apaga e refaz `Furia_Astral_NJ_BP`, `Furia_Astral_NJ_RP` e o `.mcaddon`.
