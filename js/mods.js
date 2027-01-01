/* Lista de mods do site. Pra adicionar um mod:
   1. põe a arte larga em images/mods/<id>.webp e a quadrada em images/mods/<id>-q.webp
   2. adiciona um bloco aqui embaixo (a ordem daqui é a ordem do site)
   3. adiciona o mesmo <id> no versions.json, com "added" e "updated" (AAAA-MM-DD). Em toda atualização, troque
      "version" e "updated": é isso que acende a bolinha de novidade e põe o mod em "Acabou de chegar"
   4. põe o .mcaddon na pasta arquivos/ (até 100 MB) e usa baixar: "arquivos/nome.mcaddon"
      Link de release do GitHub não mostra progresso no site: use a pasta.
   O <id> só pode ter letras minúsculas. Contador, bloco 3D, mural e página saem daqui sozinhos.

   cores: fundo (cor da página), topo (chão da ilha e lateral dos blocos), luz (botão e destaques)
   largo: true quando a arte é deitada e ocupa duas colunas no mural
   frase: uma linha, na capa. sobre: o que é, em 2 ou 3 frases. comeco: o primeiro passo dentro do jogo
   partes: [título, texto] de cada poder
   tipos: "armas", "transformacao", "dominio" ou "historia" (viram os filtros do mural)
   origem: "zero" (criado do zero), "versao" (versão em cima de outro mod) ou "parceiro" (mod de outro criador)
   receita: grade de 3 linhas com uma letra por espaço (espaço vazio = " ") e o nome e a cor de cada letra
   direitos: quem criou e o que cada um fez
   A escultura 3D fica em js/esculturas.js; sem ela o mod ganha um bloco com a cor dele. */
var MODS = {
  samuraisakura: {
    nome: "Samurai Sakura: Mil Pétalas", largo: true,
    cores: { fundo: "#5a1f3f", topo: "#e0709f", luz: "#ffc2da" },
    frase: "Vista o chapéu de palha e as pétalas de cerejeira obedecem a você.",
    sobre: "Você vira o mestre das pétalas. Luta com katana e respirações, chama uma maldição gigante de folhas, vira bicho, bloco ou colosso, e ainda comanda uma vila que cresce sozinha.",
    comeco: "Procure o minério de Sakura, rosa e brilhante, e faça o chapéu de palha. Quando você veste, um cristal preto aparece na sua mão: agache 2 vezes com ele pra abrir o painel de poderes.",
    tipos: ["armas", "transformacao", "dominio"],
    origem: "zero",
    receita: {"nome": "Chapéu de palha", "grade": ["ppp", "pcp", "fpf"], "itens": {"p": ["Palha celestial", "#e8c95a"], "c": ["Coração de cerejeira", "#ff8fc0"], "f": ["Fio do vazio", "#6a4bd6"]}, "obs": "As três peças também são feitas na bancada. Este é pra ser difícil mesmo."},
    direitos: {"quem": "@0neajx", "papel": "Criado do zero por @0neajx: ideia, código, modelos e animações."},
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
    sobre: "Cinquenta armas ficam flutuando em volta de você, viram pra onde você olha e atiram sozinhas no alvo. Quando a coisa aperta, dá pra chamar chuva de mísseis ou levar todo mundo pra uma dimensão com mil armas.",
    comeco: "Não tem receita. Entre no mundo e agache 3 vezes: a roda abre com as armas, os mísseis, o domínio e as roupas.",
    tipos: ["armas", "dominio"],
    origem: "zero",
    direitos: {"quem": "@0neajx", "papel": "Criado do zero por @0neajx: ideia, código, modelos e animações."},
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
    sobre: "Uma katana só, com treze técnicas dentro dela. Vai da esfera que apaga o que toca até três domínios que você abre quantas vezes quiser, sem esperar recarga.",
    comeco: "Faça a katana e segure na mão. Toque, segure ou use agachado: cada jeito solta uma técnica. Os selos deixam um poder em cada botão da barra.",
    tipos: ["armas", "dominio"],
    origem: "zero",
    receita: {"nome": "Katana Kurokami", "grade": [" o ", "cec", " s "], "itens": {"o": ["Olho do End", "#3fae86"], "c": ["Obsidiana chorona", "#7a2bd6"], "e": ["Estrela do Nether", "#f4f6ff"], "s": ["Espada de netherita", "#4b4148"]}},
    direitos: {"quem": "@0neajx", "papel": "Código, modelos, texturas, animações e sons feitos do zero por @0neajx. As ideias dos 13 poderes vêm do God Caster, de TheDemonTuan. Nenhum arquivo dele está no pacote."},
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
    sobre: "Tudo que bate em você ensina a roda. Apanhou de fogo, aprende fogo. Apanhou de explosão, aprende explosão. Chega uma hora em que aquilo não machuca mais, e aí o General Divino é você.",
    comeco: "Faça a roda e vista. Depois é só sobreviver: cada volta que ela dá tira 16% daquele tipo de dano, e na quinta você fica imune a ele.",
    tipos: ["transformacao"],
    origem: "versao",
    receita: {"nome": "Roda da Adaptação", "grade": ["geg", "ene", "geg"], "itens": {"g": ["Bloco de ouro", "#ffd84d"], "e": ["Fragmento de eco", "#1f6f78"], "n": ["Estrela do Nether", "#f4f6ff"]}},
    direitos: {"quem": "TheDemonTuan", "papel": "Mod original \"Mahoraga: Wheel of Adaptation\", de TheDemonTuan. A tradução pro português, o chefe em tamanho dobrado e os ajustes são de @0neajx."},
    partes: [
      ["Roda da Adaptação", "Cada golpe que você aguenta é estudado. São 16% a menos por volta e imunidade na quinta. Ela aprende lava, queda, raio, veneno, projétil e até ataque de chefe."],
      ["Contra-ataques", "Da sexta à oitava volta a adaptação evolui: a lava te cura, o raio carrega seu próximo golpe e a flecha volta pra quem atirou."],
      ["General Divino", "Com três adaptações completas você se transforma. Sem limite de tempo, com a espada do General e o Corte do Mundo."],
      ["Chefe com o dobro do tamanho", "Invoque o Mahoraga e ele luta sozinho. Você fica protegido enquanto isso e volta vivo se ele cair."],
      ["Armadura que aprende", "Sem escudo nenhum na tela: a proteção cresce junto com a adaptação, até virar netherita."]
    ],
    credito: "Baseado em \u201cMahoraga: Wheel of Adaptation\u201d, de TheDemonTuan. Tradução e adaptação de @0neajx.",
    idioma: "Português",
    minecraft: "1.21.70 ou mais novo",
    versao: "1.3.13 PT-BR", tamanho: 2939916,
    arquivo: "Mahoraga-Bedrock-1.3.13-PT-BR-ESCALA-2X.mcaddon",
    baixar: "arquivos/Mahoraga-Bedrock-1.3.13-PT-BR-ESCALA-2X.mcaddon"
  },
  hacknd: {
    nome: "Hacknd",
    cores: { fundo: "#332552", topo: "#5c4391", luz: "#c9a4ff" },
    frase: "Uma maldição de fumaça preta que obedece às suas ordens.",
    sobre: "Uma maldição de fumaça preta que entende ordem escrita. Mande virar helicóptero, erguer um castelo ou formar um exército, e ela vai lá e faz.",
    comeco: "Use o item Maldição pra invocar e toque nela pra conversar. Você também pode escrever no chat, por exemplo: /hacknd vira helicóptero.",
    tipos: ["armas", "transformacao"],
    origem: "zero",
    direitos: {"quem": "@0neajx", "papel": "Criado do zero por @0neajx: ideia, código, modelos e animações."},
    partes: [
      ["Invoque a maldição", "Ela surge do chão, gigante, e some quando você dispensa."],
      ["Ela vira o que você mandar", "Helicóptero, titã, torreta cravada no chão ou um exército que segue, protege e ataca na sua ordem."],
      ["Construtora", "Peça casa, loja, castelo com fosso, fazenda ou torre de mago. Ela ergue tudo pra você."],
      ["Ferramentas de sombra", "Espada, picareta, machado, pá, enxada e um martelo que você arremessa."],
      ["Katana amaldiçoada", "100 de dano e uma onda de combo."],
      ["Poderes de fumaça", "Escudo que não deixa nada te acertar, asas pra voar, muralha, escada de 24 blocos e a forma de fumaça, que atravessa tudo."]
    ],
    credito: "Criado do zero por @0neajx.",
    minecraft: "1.26.30 ou mais novo",
    idioma: "Português",
    versao: "3.4.0", tamanho: 3189730,
    arquivo: "Hacknd-v3.4.0.mcaddon",
    baixar: "arquivos/Hacknd-v3.4.0.mcaddon"
  },
  sukuna: {
    nome: "Sukuna", largo: true,
    cores: { fundo: "#431a17", topo: "#a5342a", luz: "#ffb59e" },
    frase: "O Rei das Maldições, com os 20 dedos e o Santuário Malevolente.",
    sobre: "Mahoragas com técnicas, item de comando, adaptação e Resistência II. Os dedos despertam o Rei — e os mobs despedaçados ficam pelo caminho.",
    comeco: "Agache 2 vezes pra abrir a roda de poderes. Cada dedo novo libera mais.",
    tipos: ["transformacao", "dominio"],
    origem: "versao",
    direitos: {"quem": "TheDemonTuan", "papel": "Criado por TheDemonTuan. Tradução para português por @0neajx. Sukuna é personagem de Jujutsu Kaisen, de Gege Akutami. Este é um mod de fã."},
    partes: [
      ["Mahoragas com técnicas", "Os guardiões Mahoraga agora lutam com técnicas próprias e constroem pelo caminho."],
      ["Item de comando", "Um item só pra comandar os Mahoragas e a adaptação."],
      ["Adaptação e Resistência II", "Quanto mais você apanha, mais resistente fica — até Resistência II."],
      ["Mobs despedaçados", "Os inimigos derrotados ficam despedaçados pelo chão."],
      ["Roda de 10 técnicas", "Desmantelar, Fatiar, Santuário Malevolente, Chama Divina, Corte Mundial, Flash Negro, Kamutoke e mais."],
      ["Os 20 dedos", "Cada dedo dá 2 corações a mais, 15% de dano e libera poderes."],
      ["Forma Verdadeira", "Quatro braços, quatro olhos, boca na barriga e a lança Hiten."],
      ["Santuário Malevolente", "O domínio dele. O voo também já vem incluso."]
    ],
    credito: "Criado por TheDemonTuan. Versão em português por @0neajx.",
    idioma: "Português", beta: true,
    aviso: "Esta versão substitui a v13.0.0 refeita do zero. Tire a versão antiga do mundo antes: os dedos dela não passam para cá.",
    minecraft: "1.21.70 ou mais novo",
    versao: "13.1.0", tamanho: 18918675,
    arquivo: "Sukuna-20-Dedos-v13.1.0-PT-BR.mcaddon",
    baixar: "arquivos/Sukuna-20-Dedos-v13.1.0-PT-BR.mcaddon"
  },
  demonblood: {
    nome: "Demon Blood Race", largo: true,
    cores: { fundo: "#4d0716", topo: "#c4162c", luz: "#ff9a8f" },
    frase: "Vista os Chifres de Sangue e vire um Oni.",
    sobre: "Um mod inteiro sobre sangue. Você vira Oni, escolhe sua raça e sobe de patente num mundo com castelo, reino, missões e centenas de técnicas. É o mais pesado do app, e dá pra ver por quê.",
    comeco: "Faça os Chifres de Sangue e vista.",
    tipos: ["transformacao", "armas", "dominio"],
    origem: "zero",
    receita: {"nome": "Chifres de Sangue", "grade": ["wnw", "geg", "rmr"], "itens": {"w": ["Crânio de esqueleto Wither", "#3a3a40"], "n": ["Estrela do Nether", "#f4f6ff"], "g": ["Lágrima de Ghast", "#d9f2f5"], "e": ["Fragmento de eco", "#1f6f78"], "r": ["Bloco de redstone", "#c41a10"], "m": ["Maçã dourada encantada", "#ffb640"]}},
    direitos: {"quem": "@0neajx", "papel": "Criado do zero por @0neajx: ideia, código, modelos e animações. Não pode ser repostado sem os créditos."},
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
    minecraft: "1.26.30 ou mais novo",
    idioma: "Português",
    versao: "8.1.0", tamanho: 62808538,
    arquivo: "Demon_Blood_Race_v8_1_0_0_bo6r.mcaddon",
    baixar: "arquivos/Demon_Blood_Race_v8_1_0_0_bo6r.mcaddon"
  },
  chastiefol: {
    nome: "7 Pecados NJ",
    cores: { fundo: "#1f4d2e", topo: "#6fae3f", luz: "#ffe45c" },
    frase: "King, Merlin e seis heróis novos, com gigante de 17 blocos e poder que quebra o cenário.",
    sobre: "Oito personagens num mod só. King luta com a lança que vira urso, girassol e escudo. Merlin tem dezesseis magias. E seis heróis novos entram na briga, com uma gigante que passa das árvores.",
    comeco: "Escolha o personagem pelo item da cabeça. Pra começar com o King, faça o cachecol: a lança chega junto. Agache 2 vezes com a arma na mão pra trocar de poder.",
    tipos: ["armas", "transformacao"],
    origem: "versao",
    receita: {"nome": "Cachecol do King", "grade": ["lll", "lel", "l l"], "itens": {"l": ["Lã verde", "#5f9a2f"], "e": ["Esmeralda", "#2fd66a"]}},
    direitos: {"quem": "Embermora Studio e @0neajx", "papel": "A lança Chastiefol vem do mod da Embermora Studio, com autorização do criador. Os seis heróis, a Merlin e o resto desta versão são de @0neajx. King e Merlin são inspirados em Nanatsu no Taizai."},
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
    sobre: "Uma manopla e seis joias espalhadas pelo mundo. Cada uma muda uma regra do jogo: tempo, espaço, mente, alma, realidade e poder. Junte todas e estale os dedos.",
    comeco: "Faça 3 Lingotes de Uru, cada um com 3 lingotes de netherita, 2 blocos de ouro e 2 de diamante, e leve até a Forja Estelar. Pra encaixar uma joia, segure ela na mão esquerda e use a manopla.",
    tipos: ["armas"],
    origem: "versao",
    direitos: {"quem": "Autor do Infinity Gauntlet", "papel": "Baseado no mod Infinity Gauntlet v5.0.0. A tradução e a adaptação são de @0neajx. As Joias do Infinito são da Marvel; este é um conteúdo de fã."},
    partes: [
      ["Seis joias, seis regras", "Tempo, Espaço, Realidade, Poder, Alma e Mente. Cada uma funciona sozinha e fica melhor com as outras."],
      ["Joia do Espaço", "Escreva um bioma, uma estrutura, um bicho ou uma coordenada e o portal abre na sua frente."],
      ["Joia da Mente", "Controla qualquer criatura que você olhar e tira conhecimento das estantes."],
      ["Parar o Tempo", "Liga e desliga na hora que você decidir, sem acabar."],
      ["Poder sem fim", "Sem tempo, sem limite e sem queimar a mão. Os poderes estão cerca de 2 vezes mais fortes que no original."],
      ["Modo Deus", "Com as seis juntas: aura colorida, resistência, força, voo e quase imortalidade."]
    ],
    credito: "Baseado no Infinity Gauntlet v5.0.0. Tradução e adaptação de @0neajx.",
    idioma: "Português",
    minecraft: "1.26.70 ou mais novo",
    versao: "3 PT-BR", tamanho: 10356323,
    arquivo: "InfinityGauntlet-3-PT-BR.mcaddon",
    baixar: "arquivos/InfinityGauntlet-3-PT-BR.mcaddon"
  },
  godcaster: {
    nome: "God Caster", largo: true,
    cores: { fundo: "#3f1752", topo: "#9a2f6b", luz: "#ffb070" },
    frase: "Treze artes no estilo Jujutsu Kaisen, cada uma com vários jeitos de usar.",
    sobre: "Um cajado e treze artes, cada uma caprichada como um golpe final. Tem buraco negro, santuário, chuva de espadas, domo de gelo e um arco de fogo que precisa ser puxado até o fim.",
    comeco: "Faça o cajado. Agache 2 vezes pra abrir a roda de artes e escolha qual vai pra sua mão.",
    tipos: ["armas", "dominio"],
    origem: "parceiro",
    receita: {"nome": "Cajado do God Caster", "grade": ["ede", "ana", "brb"], "itens": {"e": ["Fragmento de eco", "#1f6f78"], "d": ["Ovo de dragão", "#2a1640"], "a": ["Fragmento de ametista", "#b57bff"], "n": ["Estrela do Nether", "#f4f6ff"], "b": ["Lingote de netherita", "#5a4a4f"], "r": ["Vara de Blaze", "#ffae2b"]}},
    direitos: {"quem": "TheDemonTuan", "papel": "Criado por TheDemonTuan, com números e lógica adaptados do God Wand, de HyIsNoob (licença MIT). Os sons são de domínio público, do Freesound. Os créditos completos estão dentro do pacote."},
    partes: [
      ["Hollow Purple", "Solte a azul, acerte a vermelha nela e as duas viram a roxa. Se você segurar, abre o horizonte de eventos."],
      ["Crimson Shrine e Ice Domain", "Dois domínios: um corta tudo que entra, o outro congela o campo e para o tempo."],
      ["Fuga, Supernova e I am Atomic", "O arco de fogo, a estrela que explode e a explosão que levanta o chão num raio enorme."],
      ["Sword Rain e Silent Gate", "Espadas caem do céu, ou portões se abrem e esperam a sua ordem."],
      ["Block Dominion", "Arranca blocos do chão pra sua órbita. Com eles você atira, prende o alvo e faz asas."],
      ["Spatial Path, Earth Drill, Stone Cannon e Singularity", "Túnel no espaço, broca, canhão de pedra e um ponto que puxa o mundo."],
      ["Você escolhe o estrago", "Nos ajustes dá pra desligar a destruição do terreno, a câmera de cinema e a recarga."]
    ],
    idioma: "Inglês", beta: true,
    minecraft: "1.21.120 ou mais novo",
    credito: "Criado por TheDemonTuan.",
    versao: "1.0.17", tamanho: 50504582,
    arquivo: "godcaster-addon-pvp-players_2_h4oi.mcaddon",
    baixar: "arquivos/godcaster-addon-pvp-players_2_h4oi.mcaddon"
  },
  pactocelestial: {
    nome: "Pacto Celestial", largo: true,
    cores: { fundo: "#2c2660", topo: "#b98a3a", luz: "#ffe3a1" },
    frase: "O anjo e o Deus da Destruição num pacto só.",
    sobre: "Feito pra jogar em dupla. Um é o anjo, o outro é o Deus da Destruição, e a vida de um depende do outro. De brinde, cinquenta transformações com cabelo, aura e grito próprios.",
    comeco: "Um jogador faz a auréola e o outro faz o traje. Vestiram os dois, o pacto está firmado.",
    tipos: ["transformacao"],
    origem: "",
    receita: {"nome": "Auréola do Anjo", "grade": ["ggg", "gag", "ggg"], "itens": {"g": ["Lingote de ouro", "#f5c842"], "a": ["Fragmento de ametista", "#b57bff"]}, "obs": "O Traje do Deus da Destruição leva 6 obsidianas, 1 diamante e 1 lingote de ouro."},
    direitos: {"quem": "@0neajx", "papel": "Publicado por @0neajx. As transformações são uma homenagem a Dragon Ball, de Akira Toriyama. Este é um mod de fã."},
    partes: [
      ["Firme o pacto", "Um veste a Auréola do Anjo, o outro veste o Traje do Deus da Destruição. A vida do anjo passa a depender do deus."],
      ["50 transformações", "Do Super Saiyajin ao Instinto Superior, mais as abas Vegeta, Broly, Black, Fãs e Destruidor. O cabelo muda de verdade."],
      ["Golpes com nome", "Cada forma tem os dela: Kamehameha x100, Jaula Titânica, Fenda da Ruína, Último Silêncio e por aí vai."],
      ["Hakai", "O Destruidor apaga o alvo. Tem a versão fraca e a suprema."],
      ["Cajado Celestial", "Abre portais: sala branca, Nether, começo do mundo ou até onde está o seu deus. O orbe mostra os outros de longe."],
      ["96 sons próprios", "Grito em cada transformação e som em cada poder."]
    ],
    beta: true,
    minecraft: "1.26.20 ou mais novo",
    idioma: "Português",
    versao: "6.0.0", tamanho: 4310531,
    arquivo: "Pacto_Celestial_v6_0_0_5q97.mcaddon",
    baixar: "arquivos/Pacto_Celestial_v6_0_0_5q97.mcaddon"
  },
  heavenspell: {
    nome: "HEAVEN Spell",
    cores: { fundo: "#54290f", topo: "#b5651d", luz: "#ffcb5c" },
    frase: "Toque o violino e o céu responde.",
    sobre: "Seu violino é a arma. Cada música que você toca faz uma coisa: uma derruba o terreno inteiro, outra transforma os monstros em guarda-costas, outra para o tempo.",
    comeco: "Faça o violino e use pra tocar. Agache 2 vezes segurando ele pra trocar de música.",
    tipos: ["armas", "dominio"],
    origem: "versao",
    receita: {"nome": "Violino", "grade": [" t ", "psp", " t "], "itens": {"t": ["Graveto", "#8a6233"], "p": ["Tábuas", "#b88a4f"], "s": ["Linha", "#eeeeee"]}},
    direitos: {"quem": "yogamerz", "papel": "Criado por yogamerz, com edições de @0neajx. As músicas de Bach são de domínio público."},
    partes: [
      ["Música Padrão", "A sinfonia que destrói o terreno num raio de 90 blocos, com 1.000 de dano."],
      ["Música Demons", "Encanta todos os bichos num raio de 50 blocos. Eles ficam de olho roxo e viram seus guarda-costas pra sempre."],
      ["Mais oito músicas", "Atordoar, Manipulação, Onda de Choque, Grito Sônico, Titã, Super Velocidade, Parar o Tempo e a Expansão de Domínio. Cada uma com seu estilo, do jazz ao metal."],
      ["Santuário Celestial", "A Expansão de Domínio leva você e os bichos pra uma dimensão própria."],
      ["Sino Celestial", "Toque e a gravidade some: o mundo em volta sai flutuando."],
      ["Dá pra desfazer", "Agache e use o violino pra restaurar o terreno que você quebrou."]
    ],
    credito: "Criado por yogamerz, com edições de @0neajx. Músicas de Bach em domínio público.",
    beta: true,
    minecraft: "1.26.30 ou mais novo",
    versao: "12.2", tamanho: 5630826,
    arquivo: "Heaven-Spell-v12_2_9ytr.mcaddon",
    baixar: "arquivos/Heaven-Spell-v12_2_9ytr.mcaddon"
  },
  voidscythe: {
    nome: "Void Scythe",
    cores: { fundo: "#1b1650", topo: "#4c38b8", luz: "#b9a2ff" },
    frase: "Uma foice do vazio que fica mais forte a cada abate.",
    sobre: "Uma arma só, pra quem já zerou o jogo. Ela marca, puxa e explode, e vai ficando mais forte conforme você derruba gente.",
    comeco: "Junte os itens do End, faça a foice e deixe na mão: a visão noturna e a velocidade já começam.",
    tipos: ["armas"],
    origem: "parceiro",
    receita: {"nome": "Void Scythe", "grade": [" cn", "ebd", "s c"], "itens": {"c": ["Cristal do End", "#ff9ce0"], "n": ["Estrela do Nether", "#f4f6ff"], "e": ["Élitros", "#9a95b8"], "b": ["Lingote de netherita", "#5a4a4f"], "d": ["Cabeça de dragão", "#26222e"], "s": ["Espada de netherita", "#4b4148"]}},
    direitos: {"quem": "ytaun", "papel": "Criado por ytaun e distribuído aqui com o crédito do autor."},
    partes: [
      ["Void Reap", "Marca o inimigo que você acerta. No golpe seguinte a marca explode."],
      ["Abyssal Rift", "Abre uma fenda que puxa tudo pra dentro."],
      ["Soul Harvest", "Cada abate deixa você mais forte."],
      ["Void Collapse e Void Sever", "O vazio explode em volta de você, e depois vem o corte final."],
      ["Na mão", "16 de dano, 3.667 de durabilidade e aceita encantamento."]
    ],
    credito: "Criado por ytaun.",
    minecraft: "1.26.50 ou mais novo",
    versao: "0.0.1", tamanho: 67100,
    arquivo: "Void-Scythe-v0.0.1.mcaddon",
    baixar: "arquivos/Void-Scythe-v0.0.1.mcaddon"
  },
  villagernews: {
    nome: "Villager News dublado", largo: true,
    cores: { fundo: "#2b3a6b", topo: "#a3642f", luz: "#ffc06b" },
    frase: "Os aldeões de Oreville falam de verdade, e em português.",
    sobre: "A cidade de Oreville chega no seu mundo com prefeito, repórter e o Testificate Man. Eles andam, conversam e respondem, com a voz dublada em português.",
    comeco: "Junte 3 papéis na bancada pra fazer o Manual da Villager News. Ele mostra quem é quem.",
    tipos: ["historia"],
    origem: "parceiro",
    direitos: {"quem": "GUIZZ MODS e GUIZZ DUBLAGEM", "papel": "Mod e dublagem de GUIZZ MODS e GUIZZ DUBLAGEM (@Guihjzzz). Villager News é uma série do Element Animation."},
    partes: [
      ["Eles falam de verdade", "Mais de 2.200 áudios dublados em português."],
      ["O elenco", "Prefeito, Testificate Man, Villager número 5, número 9, o Intocável e a ovelha Wooly."],
      ["Vista a personagem", "Cartola do prefeito, bigode, nariz de aldeão, capacete do Testificate Man e microfone."],
      ["A série no seu mundo", "Recria a Villager News dentro do Minecraft, com diálogos e animações."]
    ],
    credito: "Por GUIZZ MODS e GUIZZ DUBLAGEM (@Guihjzzz).",
    idioma: "Português", beta: true,
    minecraft: "1.26.10 ou mais novo",
    versao: "1.0.9", tamanho: 73987049,
    arquivo: "Villager_News_dublado_em_portugu_s_4_nj08.mcaddon",
    baixar: "arquivos/Villager_News_dublado_em_portugu_s_4_nj08.mcaddon"
  },
  aottitans: {
    nome: "Titãs: Attack on Titan", largo: true,
    cores: { fundo: "#22384d", topo: "#5f7486", luz: "#ffb27d" },
    frase: "Vire um dos 9 Titãs, cada um com os poderes dele.",
    sobre: "Os nove Titãs estão aqui, e você pode ser qualquer um deles. Quem preferir ficar do tamanho normal tem o equipamento de manobra, duas lâminas e um gás que acaba na pior hora.",
    comeco: "Pra lutar como soldado, faça o equipamento ODM e as lâminas. Use o gancho num bloco e depois o lançamento pra sair voando.",
    tipos: ["transformacao", "armas"],
    origem: "parceiro",
    receita: {"nome": "Equipamento ODM", "grade": ["   ", "iie", "   "], "itens": {"i": ["Lingote de ferro", "#d8d8d8"], "e": ["Ejetor", "#8a8a8a"]}},
    direitos: {"quem": "Cody", "papel": "Criado por Cody. Attack on Titan é obra de Hajime Isayama; este é um mod de fã."},
    partes: [
      ["Os nove Titãs", "Ataque, Blindado, Bestial, Fêmea, Colossal, Berserk, Mandíbula, Martelo de Guerra e Carroça."],
      ["Habilidades de cada um", "Pancada no chão, varrida, rugido, arremesso de pedra, quebra de armadura e mais."],
      ["Equipamento ODM", "Crave o gancho, solte o cabo e voe entre os prédios. O gás acaba: leve um tanque junto."],
      ["Armas de fogo", "Revólver de 7 tiros e sniper de 4, com recarga."],
      ["Titãs Puros", "Eles vagam pelo mundo atrás de você."]
    ],
    credito: "Criado por Cody.",
    beta: true,
    minecraft: "1.20.0 ou mais novo",
    idioma: "Inglês",
    versao: "1.0.5", tamanho: 81084220,
    arquivo: "Aot-Codys-Titans-v1.0.5.mcaddon",
    baixar: "arquivos/Aot-Codys-Titans-v1.0.5.mcaddon"
  },
  legendaryfight: {
    nome: "Legendary Fight",
    cores: { fundo: "#47290c", topo: "#a35312", luz: "#ffb14a" },
    frase: "Quatro espadas lendárias e um combate com combo de verdade.",
    sobre: "Troca o combate do Minecraft por um de verdade: combo que encaixa, esquiva na hora certa, defesa que devolve o golpe. São quatro espadas, e cada uma luta de um jeito.",
    comeco: "Faça uma espada lendária e um boneco de treino. Acerte em sequência pra fazer combo, corra e use pra avançar, agache e use pro golpe especial.",
    tipos: ["armas"],
    origem: "versao",
    receita: {"nome": "Will of King", "grade": [" dd", "ood", "so "], "itens": {"d": ["Diamante", "#5fe3dc"], "o": ["Lingote de ouro", "#f5c842"], "s": ["Espada de netherita", "#4b4148"]}, "obs": "Pra Rage of Flame, troque os diamantes por pó de Blaze."},
    direitos: {"quem": "Autor do EpicFightAwaken", "papel": "Baseado no EpicFightAwaken. Os corações originais, as skins no multiplayer e os ajustes desta edição são de @0neajx."},
    partes: [
      ["Will of King", "Espada dourada. Avanço com trovão e o Julgamento do Rei."],
      ["Rage of Flame", "Espada de fogo. Avanço em chamas e a Tempestade de Fogo."],
      ["Darknight Pursuiters", "Feita com essência do End. Passo das sombras e gancho que puxa você até o alvo."],
      ["Blood Blade", "Corte a vácuo e uma sequência de golpes de sangue."],
      ["Lute com ritmo", "Toque em agachar na hora certa pra esquivar. Defendeu no tempo, você se cura e contra-ataca."],
      ["Roupas e treino", "Conjuntos de samurai, rei e cavaleiro, e um boneco pra praticar."],
      ["Cara de Minecraft", "Corações originais no lugar da barra verde, e cada um com a própria skin no multiplayer."]
    ],
    credito: "Baseado no EpicFightAwaken. Edição de @0neajx.",
    minecraft: "1.21.40 ou mais novo",
    idioma: "Inglês",
    versao: "1.0.0", tamanho: 998893,
    arquivo: "LegendaryFight-v1.0.0-Coracoes-Minecraft.mcaddon",
    baixar: "arquivos/LegendaryFight-v1.0.0-Coracoes-Minecraft.mcaddon"
  },
  demonvamp: {
    nome: "Demon Vamp",
    cores: { fundo: "#4a1210", topo: "#8f1f18", luz: "#ff9d7a" },
    frase: "Uma espada inquebrável que cresce devorando almas.",
    sobre: "Ela começa fraca, quase um galho. Só que lembra de tudo que matou, e cada alma deixa a lâmina mais afiada.",
    comeco: "O arquivo ainda não está no app. Quando ele entrar, um ponto brilhante aparece neste mod.",
    tipos: ["armas"],
    origem: "zero",
    direitos: {"quem": "@0neajx", "papel": "Criado do zero por @0neajx: ideia, código, modelos e animações."},
    partes: [
      ["De 1 a 30 de dano", "Ela começa fraca, coleta a alma de tudo que você mata e desbloqueia poderes."],
      ["Nível 100", "Libera o Cristal Demon e a Armadura Demoníaca completa."]
    ],
    credito: "Criado por @0neajx.",
    idioma: "Português",
    versao: "1.0.0",
    baixar: null
  }
};
