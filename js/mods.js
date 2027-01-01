/* Lista de mods do site. Pra adicionar um mod:
   1. põe a arte larga em images/mods/<id>.webp e a quadrada em images/mods/<id>-q.webp
   2. adiciona um bloco aqui embaixo (a ordem daqui é a ordem do site)
   3. adiciona o mesmo <id> no versions.json
   4. põe o .mcaddon na pasta arquivos/ (até 100 MB) e usa baixar: "arquivos/nome.mcaddon"
      Link de release do GitHub não mostra progresso no site: use a pasta.
   O <id> só pode ter letras minúsculas. Contador, bloco 3D, mural e página saem daqui sozinhos.

   cores: fundo (cor da página), topo (chão da ilha e lateral dos blocos), luz (botão e destaques)
   largo: true quando a arte é deitada e ocupa duas colunas no mural
   partes: [título, texto] de cada bloco da descrição */
var MODS = {
  samuraisakura: {
    nome: "Samurai Sakura: Mil Pétalas", largo: true,
    cores: { fundo: "#5a1f3f", topo: "#e0709f", luz: "#ffc2da" },
    frase: "Vista o chapéu de palha e as pétalas de cerejeira obedecem a você.",
    partes: [
      ["Tudo num cristal", "O chapéu coloca um cristal preto na sua mão. Agache 2 vezes com ele e o painel de poderes abre. Os poderes ficam mesmo sem o chapéu."],
      ["Katana Sakura", "Uma katana curva que sai da bainha cortando. São doze respirações e 60 combos que se misturam sozinhos enquanto você luta."],
      ["Espada do Samurai", "Ela corta bicho, árvore e parede, mas nada cai na hora. Quando a espada volta para a bainha, tudo desaba junto."],
      ["Arsenal", "Lâmina que corta poderes, adagas gêmeas, martelão, foice e um cajado que abre portal para onde você escrever, até para o espaço."],
      ["Supremos e Insetos", "Oito golpes gigantes com câmera de cinema, enxames de insetos próprios do mod e cobras que se enrolam em você e protegem."],
      ["Modo Instinto", "Um brilho branco cobre o corpo e você desvia de 100% dos golpes. Também dá para subir paredes correndo e dar mortal no ar."],
      ["Corpo de pétalas", "Vire um enxame de folhas que ninguém acerta, abra asas gigantes ou solte tsunami e tornados de pétalas."],
      ["Treze fúrias, do 1 ao 10", "Raposa, Serpente, Oni, Sangue, Mutante, Serafim, Hidra e mais. O corpo muda a cada nível e, no 10, você vira o colosso inteiro."],
      ["Kagune", "Cinco tipos que nascem das suas costas e lutam sozinhos. Vão do Rank C ao Dragão, e quando você agacha elas se fecham em volta e nada passa."],
      ["Expansão de Domínio", "Um botão de flor colossal fecha em volta de todos e abre num jardim de 512 blocos, com a Árvore-Mãe, rio, serra nevada, ilhas no céu e castelo."],
      ["Vire o que quiser", "88 bichos iguais aos do jogo, qualquer bloco, sete deuses gigantes ou uma katana viva: o amigo que carrega você ganha todos os seus poderes."],
      ["Vilas vivas", "Crianças vão pra escola, Hashiras treinam com você, o povo casa, faz festa, briga e constrói até a aldeia virar cidade. Pra você é tudo de graça."],
      ["Clãs de Onis", "Cinco classes que constroem, forjam, rezam e atacam mesmo longe de você. Uns fingem que se rendem, outros mudam de lado de verdade."]
    ],
    aviso: "Mod recém-lançado, ainda em teste no celular. Teste primeiro numa cópia do mundo.",
    credito: "Criado do zero por @0neajx.",
    idioma: "Português", minecraft: "1.26.30 ou mais novo", semExperimentos: true,
    versao: "1.7.0", tamanho: 13653363,
    arquivo: "Samurai_Sakura_NJ_v1.7.0.mcaddon",
    baixar: "arquivos/Samurai_Sakura_NJ_v1.7.0.mcaddon"
  },
  arsenal: {
    nome: "Arsenal Infinito NJ", largo: true,
    cores: { fundo: "#1d1a52", topo: "#6b3fd1", luz: "#ffd166" },
    frase: "Cinquenta armas flutuam em volta de você e miram em quem você olhar.",
    partes: [
      ["Arsenal de 50 armas", "Agache 3 vezes pra abrir a roda e escolher. As armas acompanham o alvo, dão recuo no tiro e nunca ficam paradas."],
      ["Chuva de mísseis", "48 mísseis caem do céu ao seu redor, com 50 de dano em cada impacto."],
      ["Expansão de Domínio", "Você e quem estiver perto vão pra uma dimensão própria com 1.000 armas. Um disparo manda todas de uma vez, 10 de dano por tiro."],
      ["Katana Voadora", "Uma cópia gigante da katana flutua do seu lado. Agache 2 vezes pra deitar nela e voar."],
      ["Cristal de Controle", "Toque no cristal pra virar o dono do Arsenal e liberar os poderes. Toque de novo pra esconder a katana e fechar os poderes."],
      ["10 roupas lendárias", "Capuzes, bandanas e tecidos que balançam enquanto você anda, corre e voa."]
    ],
    aviso: "Mod recém-lançado, ainda em teste no celular. Teste primeiro numa cópia do mundo.",
    credito: "Criado do zero por @0neajx.",
    idioma: "Português", minecraft: "1.26.51 ou mais novo",
    versao: "1.1.0", tamanho: 6009107,
    arquivo: "Arsenal-Infinito-NJ-v1.1.0_0_auui.mcaddon",
    baixar: "Arsenal-Infinito-NJ-v1.1.0_0_auui.mcaddon"
  },
  kurokami: {
    nome: "Kurokami: Deus do Vazio", largo: true,
    cores: { fundo: "#2e0f66", topo: "#8f35ff", luz: "#d3b0ff" },
    frase: "A katana voltou com 13 poderes novos.",
    partes: [
      ["Roxo Vazio", "Lance a esfera azul que puxa, a vermelha que explode, e junte as duas no Roxo que apaga tudo no caminho."],
      ["Três domínios", "Santuário Carmesim, Domo de Gelo e Horizonte. Sem recarga e sem limite de tempo."],
      ["Fogo e cosmos", "O arco da Fuga, a Supernova, a Singularidade, o Portão Silencioso e o Eu Sou Atômico, que é um exagero."],
      ["Terra e aço", "Chuva de Espadas, Broca de Terra, Canhão de Pedra e o Domínio dos Blocos, que até te dá asas pra voar."],
      ["Caminho Espacial", "Abra um túnel na montanha ou uma ponte de luz. Depois o terreno volta ao normal sozinho."],
      ["Fácil no toque", "Toque, segure ou use agachado: cada jeito solta uma técnica. Os selos deixam cada poder num botão da barra."],
      ["Sua construção fica de pé", "No modo padrão os poderes desviam do que você construiu, e dá pra desfazer a última destruição no menu."]
    ],
    aviso: "Versão recém-lançada, ainda em teste no celular. Teste primeiro numa cópia do mundo. Os poderes da versão 1 saíram.",
    credito: "Criado por @0neajx. Poderes inspirados no God Caster, de TheDemonTuan.",
    idioma: "Português", minecraft: "1.26.30 ou mais novo", semExperimentos: true,
    versao: "2.0.0", tamanho: 2389003,
    arquivo: "Kurokami-v2.0.0.mcaddon",
    baixar: "arquivos/Kurokami-v2.0.0.mcaddon"
  },
  mahoraga: {
    nome: "Mahoraga PT-BR",
    cores: { fundo: "#7a3350", topo: "#e08a4e", luz: "#ffe08a" },
    frase: "Aguente os golpes, adapte-se e vire o General Divino.",
    partes: [
      ["Roda da Adaptação", "Vista a roda. Cada golpe que você aguenta aumenta a adaptação, e a proteção cresce junto até virar netherite."],
      ["General Divino", "A transformação completa, sem limite de tempo."],
      ["Boss com o dobro do tamanho", "Invoque o Mahoraga e ele luta sozinho. Você fica protegido enquanto isso e volta vivo se ele cair."]
    ],
    credito: "Baseado em \u201cMahoraga: Wheel of Adaptation\u201d, de TheDemonTuan. Tradução e adaptação de @0neajx.",
    idioma: "Português",
    versao: "1.3.13 PT-BR", tamanho: 2939916,
    arquivo: "Mahoraga-Bedrock-1.3.13-PT-BR-ESCALA-2X.mcaddon",
    baixar: "arquivos/Mahoraga-Bedrock-1.3.13-PT-BR-ESCALA-2X.mcaddon"
  },
  hacknd: {
    nome: "Hacknd",
    cores: { fundo: "#332552", topo: "#5c4391", luz: "#c9a4ff" },
    frase: "Uma maldição de fumaça preta que obedece às suas ordens.",
    partes: [
      ["Invoque a maldição", "Ela surge do chão, gigante, e some quando você dispensa."],
      ["É só mandar", "Ela luta corpo a corpo, constrói, vira helicóptero, titã e até exército."],
      ["Katana amaldiçoada", "100 de dano e uma onda de combo."],
      ["Vire fumaça", "Voe e atravesse tudo, como um espectador."]
    ],
    credito: "Criado do zero por @0neajx.",
    versao: "3.4.0", tamanho: 3189730,
    arquivo: "Hacknd-v3.4.0.mcaddon",
    baixar: "arquivos/Hacknd-v3.4.0.mcaddon"
  },
  sukuna: {
    nome: "Sukuna", largo: true,
    cores: { fundo: "#431a17", topo: "#a5342a", luz: "#ffb59e" },
    frase: "Refeito do zero: coma os 20 dedos, acorde o Rei e suba no Trono de Ossos.",
    partes: [
      ["Roda de 10 poderes", "Coma um dedo e agache 2 vezes para abrir a roda: Desmantelar, Fatiar, Trono de Ossos, Teia da Ruína, Flecha Infernal, Corte do Fim, Soco do Eclipse, Chute do Abismo, Ira do Trovão e Sangue Renascido. Agachado, quatro deles viram outra versão."],
      ["Sentença", "Mecânica exclusiva deste mod. Acerte o mesmo alvo com 3 poderes diferentes em 10 segundos: o selo embaixo dele fecha, explode e prende."],
      ["Flecha Infernal", "O poder mais forte do mod, puxado num arco de fogo. Na carga máxima abre uma cratera de até 100 blocos de largura, com cena própria, coluna de fogo e tudo queimando no caminho."],
      ["Luta de mão vazia", "Cinco golpes em sequência: direto, gancho, joelhada, chute giratório e palma dupla. De 3 a 5 socos no mesmo alvo, Fatiar ou Desmantelar saem sozinhos."],
      ["Os 20 dedos", "Cada dedo dá 2 corações a mais, 15% de dano e libera poderes. Quem comeu um dedo também ganha outro jeito de andar, correr, pular e pousar."],
      ["Uniforme do Yuji", "Jaqueta escura, capuz vermelho, botão dourado e tênis vermelho, vestidos no primeiro dedo. Com os 20, as marcas aparecem por cima."],
      ["Forte, mas não imortal", "A vida volta 2% por vez e 5% de cada dano retorna na hora. Há 5% de chance de desviar e 5% de o golpe virar cura. Fogo não machuca."],
      ["Sukuna no controle", "Quase morrendo, ele desperta, cura seu corpo e assume por 50 segundos. Você não controla nada, não leva dano e assiste ele destruir tudo. Depois ele dorme por 3 minutos."],
      ["Forma Verdadeira", "Corpo novo, com cabelo, máscara, quimono e garras. Quatro braços que lutam junto, a boca da barriga, a Lança Rasga-Céu e uma tempestade de cortes em volta (agache e use a lança)."],
      ["Trono de Ossos", "O domínio: noite vermelha, lua de sangue e chão rachado em brasa. O trono sobe do chão com costelas abertas e um crânio de chifres e quatro olhos, e quem tenta fugir é puxado de volta."],
      ["Fornalha", "Use a Flecha Infernal com o trono aberto: o domínio inteiro pega fogo e explode de uma vez."],
      ["Choque de Domínios", "Dois tronos no mesmo lugar? O de quem tem mais dedos engole o outro. Com dedos iguais, é na sorte."]
    ],
    credito: "Mod criado do zero por @0neajx: código, modelos, animações, sons e efeitos. Sukuna é personagem de Jujutsu Kaisen; este é um mod de fã.",
    idioma: "Português", beta: false,
    aviso: "Esta versão foi refeita do zero. Tire a antiga do mundo antes: os dedos dela não passam para cá. Ainda em teste no celular, use uma cópia do mundo.",
    versao: "13.0.0", tamanho: 4265314,
    arquivo: "Sukuna-20-Dedos-v13.0.0.mcaddon",
    baixar: "arquivos/Sukuna-20-Dedos-v13.0.0.mcaddon"
  },
  demonblood: {
    nome: "Demon Blood Race", largo: true,
    cores: { fundo: "#4d0716", topo: "#c4162c", luz: "#ff9a8f" },
    frase: "Vista os Chifres de Sangue e vire um Oni.",
    partes: [
      ["Raça Sukuna", "O dom Carmesim dos cortes: 30 técnicas feitas à mão e um santuário sem paredes."],
      ["Katanas dos Hashiras", "Cada uma com 6 formas da sua respiração, tudo na luta, sem abrir menu."],
      ["Voo e missões", "Pule 2 vezes pra voar como no Criativo. O rei manda, o herdeiro cumpre e recebe doses do sangue."],
      ["Mundos dos domínios", "Cada expansão tem chão, plantas, um monumento e um guardião gigante só dela."],
      ["Poder do rei", "Modo Fúria, Marca do Hashira e tentáculos de sangue que batem em quem ameaça você."],
      ["O Vazio", "O rank proibido, com 7 formas e 310 técnicas."],
      ["E ainda tem", "Castelo Infinito, Celestiais, Raposa de Nove Caudas, Titã de Sangue, reino de NPCs e um catálogo com mais de 60 itens."]
    ],
    credito: "Criado por @0neajx.",
    beta: true,
    versao: "8.1.0", tamanho: 62808538,
    arquivo: "Demon_Blood_Race_v8_1_0_0_bo6r.mcaddon",
    baixar: "arquivos/Demon_Blood_Race_v8_1_0_0_bo6r.mcaddon"
  },
  chastiefol: {
    nome: "7 Pecados NJ",
    cores: { fundo: "#1f4d2e", topo: "#6fae3f", luz: "#ffe45c" },
    frase: "King, Merlin e seis heróis novos, com gigante de 17 blocos e poder que quebra o cenário.",
    partes: [
      ["King", "Crie o cachecol verde e a Lança do King chega junto. São as 9 formas da Chastiefol, com o urso guardião e o Parar o Tempo."],
      ["Asas do King", "Agache 2 vezes sem a lança na mão e abra as transformações. As asas voam de verdade, e com as Asas do Rei você usa 3 formas ao mesmo tempo."],
      ["Merlin", "Crie o chapéu e o Aldan flutua do seu lado. São 16 magias: agache 2 vezes com ele na mão, escolha uma e é só tocar pra usar."],
      ["Infinity", "Mantém suas magias ativas enquanto durar a mana. A Forma Infinity ainda deixa a Merlin voar."],
      ["Serra, a Colossa", "Vira gigante de até 17 blocos, uns 6 Iron Golems empilhados. Anda, corre, senta e minera em blocão."],
      ["Zênite", "Machado de sol. De dia rasga a roupa e fica do tamanho de um Iron Golem, só músculo."],
      ["Cinzal", "Beba a taça e o corpo sempre volta: do osso, para a carne, para a pele, na frente de todo mundo."],
      ["Ciro, Íris e Aurora", "Espada de raio, arco de cristal e asas de luz. Cada um com roupas, golpes e transformações."],
      ["Nada se perde", "Os itens ficam com você mesmo quando você morre."]
    ],
    aviso: "Versão recém-lançada, ainda em teste no celular. Teste numa cópia do mundo e sem outros mods que mexem no jogador, porque o gigante pode não crescer.",
    credito: "Chastiefol baseada no mod da Embermora Studio, com autorização do criador. Versão NJ de @0neajx.",
    idioma: "Português", minecraft: "1.26.51 ou mais novo",
    versao: "3.0.0", tamanho: 9305143,
    arquivo: "Sete-Pecados-NJ-v3.0.0.mcaddon",
    baixar: "arquivos/Sete-Pecados-NJ-v3.0.0.mcaddon"
  },
  gauntlet: {
    nome: "Manopla do Infinito",
    cores: { fundo: "#46205f", topo: "#c99a2b", luz: "#ffd84d" },
    frase: "As seis joias na mão, sem limite e sem queimar.",
    partes: [
      ["Poder sem fim", "Use quando quiser, sem tempo e sem limite. Os poderes estão cerca de 2 vezes mais fortes que no original."],
      ["Parar o Tempo", "Liga e desliga na hora que você decidir."],
      ["Modo Deus", "Com as seis joias juntas: aura colorida, resistência, força, voo e quase imortalidade."]
    ],
    credito: "Baseado no Infinity Gauntlet v5.0.0. Tradução e adaptação de @0neajx.",
    idioma: "Português",
    versao: "3 PT-BR", tamanho: 10356323,
    arquivo: "InfinityGauntlet-3-PT-BR.mcaddon",
    baixar: "arquivos/InfinityGauntlet-3-PT-BR.mcaddon"
  },
  godcaster: {
    nome: "God Caster", largo: true,
    cores: { fundo: "#3f1752", topo: "#9a2f6b", luz: "#ffb070" },
    frase: "Treze artes no estilo Jujutsu Kaisen, cada uma com vários jeitos de usar.",
    partes: [
      ["As grandes", "Hollow Purple, Crimson Shrine, Ice Domain, Fuga, I am Atomic e Supernova."],
      ["As outras sete", "Silent Gate, Sword Rain, Singularity, Earth Drill, Stone Cannon, Block Dominion e Spatial Path."],
      ["Quatro jeitos de soltar", "Toque, segure, agache ou agache e segure. Cada arte tem o próprio item."]
    ],
    idioma: "Inglês", beta: true,
    versao: "1.0.17", tamanho: 50504582,
    arquivo: "godcaster-addon-pvp-players_2_h4oi.mcaddon",
    baixar: "arquivos/godcaster-addon-pvp-players_2_h4oi.mcaddon"
  },
  pactocelestial: {
    nome: "Pacto Celestial", largo: true,
    cores: { fundo: "#2c2660", topo: "#b98a3a", luz: "#ffe3a1" },
    frase: "O anjo e o Deus da Destruição num pacto só.",
    partes: [
      ["Firme o pacto", "Um veste a Auréola do Anjo, o outro veste o Traje do Deus da Destruição. A vida do anjo passa a depender do deus."],
      ["50 transformações", "Do Super Saiyajin ao Instinto Superior, mais as abas Vegeta, Broly, Black, Fãs e Destruidor. O cabelo muda de verdade."],
      ["96 sons próprios", "Grito em cada transformação e som em cada poder."],
      ["Cajado Celestial", "Abre portais pra sala branca."]
    ],
    beta: true,
    versao: "6.0.0", tamanho: 4310531,
    arquivo: "Pacto_Celestial_v6_0_0_5q97.mcaddon",
    baixar: "arquivos/Pacto_Celestial_v6_0_0_5q97.mcaddon"
  },
  heavenspell: {
    nome: "HEAVEN Spell",
    cores: { fundo: "#54290f", topo: "#b5651d", luz: "#ffcb5c" },
    frase: "Toque o violino e o céu responde.",
    partes: [
      ["Música Padrão", "Destrói o terreno num raio de 90 blocos, com 1.000 de dano."],
      ["Música Demons", "Encanta todos os bichos num raio de 50 blocos. Eles ficam de olho roxo e viram seus guarda-costas pra sempre."],
      ["Trocar de música", "Segure o violino e agache 2 vezes. O Grito Sônico também fica no menu dele."],
      ["Sino Celestial", "Faz o mundo flutuar."],
      ["Santuário Celestial", "A Expansão de Domínio leva você e os mobs pra uma dimensão própria."]
    ],
    credito: "Criado por yogamerz, com edições de @0neajx. Músicas de Bach em domínio público.",
    beta: true,
    versao: "12.2", tamanho: 5630826,
    arquivo: "Heaven-Spell-v12_2_9ytr.mcaddon",
    baixar: "arquivos/Heaven-Spell-v12_2_9ytr.mcaddon"
  },
  voidscythe: {
    nome: "Void Scythe",
    cores: { fundo: "#1b1650", topo: "#4c38b8", luz: "#b9a2ff" },
    frase: "Uma foice do vazio que fica mais forte a cada abate.",
    partes: [
      ["Marcar e puxar", "Void Reap marca o inimigo e explode a marca. Abyssal Rift abre uma fenda que puxa tudo pra dentro."],
      ["Colher e explodir", "Soul Harvest deixa você mais forte a cada abate. Void Collapse explode o vazio ao seu redor. Void Sever completa os 5 poderes."],
      ["Na mão", "16 de dano, 3.667 de durabilidade e aceita encantamento. Segurar dá visão noturna e velocidade."],
      ["Receita de fim de jogo", "Cristal do End, estrela do Nether, elytra e cabeça de dragão."]
    ],
    credito: "Criado por ytaun.",
    versao: "0.0.1", tamanho: 67100,
    arquivo: "Void-Scythe-v0.0.1.mcaddon",
    baixar: "arquivos/Void-Scythe-v0.0.1.mcaddon"
  },
  villagernews: {
    nome: "Villager News dublado", largo: true,
    cores: { fundo: "#2b3a6b", topo: "#a3642f", luz: "#ffc06b" },
    frase: "Os aldeões de Oreville falam de verdade, e em português.",
    partes: [
      ["A série no seu mundo", "Recria a Villager News dentro do Minecraft, com diálogos e animações."],
      ["Mais de 2.200 áudios", "Tudo dublado em português."]
    ],
    credito: "Por GUIZZ MODS e GUIZZ DUBLAGEM (@Guihjzzz).",
    idioma: "Português", beta: true,
    versao: "1.0.9", tamanho: 73987049,
    arquivo: "Villager_News_dublado_em_portugu_s_4_nj08.mcaddon",
    baixar: "arquivos/Villager_News_dublado_em_portugu_s_4_nj08.mcaddon"
  },
  aottitans: {
    nome: "Titãs: Attack on Titan", largo: true,
    cores: { fundo: "#22384d", topo: "#5f7486", luz: "#ffb27d" },
    frase: "Vire um dos 9 Titãs, cada um com os poderes dele.",
    partes: [
      ["Os nove", "Ataque, Blindado, Bestial, Fêmea, Colossal, Berserk, Mandíbula, Martelo de Guerra e Carroça."],
      ["Equipamento ODM", "Voe entre os prédios."],
      ["Titãs Puros", "Eles vagam pelo mundo. Enfrente com as espadas, o revólver ou a sniper."]
    ],
    credito: "Criado por Cody.",
    beta: true,
    versao: "1.0.5", tamanho: 81084220,
    arquivo: "Aot-Codys-Titans-v1.0.5.mcaddon",
    baixar: "arquivos/Aot-Codys-Titans-v1.0.5.mcaddon"
  },
  legendaryfight: {
    nome: "Legendary Fight",
    cores: { fundo: "#47290c", topo: "#a35312", luz: "#ffb14a" },
    frase: "Quatro espadas lendárias e um combate com combo de verdade.",
    partes: [
      ["As quatro espadas", "Will of King, Rage of Flame, Darknight Pursuiters e Blood Blade."],
      ["Lute com ritmo", "Combos, dash, esquiva e um parry que cura. Tem boneco de treino pra praticar."],
      ["Cara de Minecraft", "Corações originais no lugar da barra verde, e cada um com a própria skin no multiplayer."]
    ],
    credito: "Baseado no EpicFightAwaken. Edição de @0neajx.",
    versao: "1.0.0", tamanho: 998893,
    arquivo: "LegendaryFight-v1.0.0-Coracoes-Minecraft.mcaddon",
    baixar: "arquivos/LegendaryFight-v1.0.0-Coracoes-Minecraft.mcaddon"
  },
  demonvamp: {
    nome: "Demon Vamp",
    cores: { fundo: "#4a1210", topo: "#8f1f18", luz: "#ff9d7a" },
    frase: "Uma espada inquebrável que cresce devorando almas.",
    partes: [
      ["De 1 a 30 de dano", "Ela começa fraca, coleta a alma de tudo que você mata e desbloqueia poderes."],
      ["Nível 100", "Libera o Cristal Demon e a Armadura Demoníaca completa."]
    ],
    credito: "Criado por @0neajx.",
    versao: "1.0.0",
    baixar: null
  }
};
