"""FONTE ÚNICA do Lote 1. Cada fruta: cor das peças 3D, cores, tipo, e a lista de golpes.
Golpe: id | nome | aba | nível | recarga (s) | animação | som (camadas) | tremor "força duração" | ícone | canon (c) ou adaptação (a) | descrição
abas: a ataque, d defesa, m movimento, t transformação, x despertar. Canon = a obra mostrou este golpe ou uso.
animação: família[:lado]   som: camada[*volume][@atraso] separadas por espaço"""

CORES = ["borracha", "fogo", "gelo", "raio", "luz", "treva", "tremor", "sala", "magma", "dragao", "petala", "areia", "haki", "nuvem", "agua", "sangue", "ouro", "pedra"]   # índice = propriedade "cor"

FRUTAS = {
 "gomu": dict(nome="Gomu Gomu no Mi", pt="Fruta da Borracha", real="Hito Hito no Mi, Modelo: Nika", tipo="Zoan Mítica", cor="#d23b8f", giro="#7a1f6b", cabo="#4c9a3a", forma="melao", glifo="espiral", usuario="Monkey D. Luffy",
  passiva="Borracha: raio não pega em você, queda não machuca e pancada dói a metade. Corte ainda dói.", golpes="""
pistol|Gomu Gomu no Pistol|a|1|1.5|soco:r|borracha impacto*.7@.12|.25 .2|punho|c|O braço estica 14 blocos e acerta o primeiro na frente.
gatling|Gomu Gomu no Gatling|a|3|7|gatling|borracha*.6 impacto*.5@.1 impacto*.5@.25 impacto*.5@.4 impacto*.6@.55|.2 1.6|punho|c|Chuva de socos por 2 segundos em tudo que estiver na sua frente.
bazooka|Gomu Gomu no Bazooka|a|8|7|palmas|borracha impacto@.15 boom*.6@.15|.5 .4|palma|c|As duas palmas voltam juntas e mandam o alvo longe.
redhawk|Gomu Gomu no Red Hawk|a|18|10|soco:l|borracha*.6 fogo@.1 boom*.8@.16|.6 .5|chama|c|Soco tão rápido que pega fogo e explode por dentro.
elephant|Gomu Gomu no Elephant Gun|a|26|14|martelo|borracha grave@.1 boom@.3|.9 .7|punho|c|Gear 3 com Haki: um punho de gigante que abre cratera.
fusen|Gomu Gomu no Fusen|d|4|12|abre|borracha vento*.6|.1 .2|escudo|c|Infla a barriga: por 5 s devolve flecha e bola de fogo e joga pra trás quem bater.
rocket|Gomu Gomu no Rocket|m|1|3|estilingue|borracha vento@.1|.2 .25|bota|c|Estica os braços e se atira pra onde você olha.
gear2|Gear 2|t|12|8|posto|batida batida*.8@.2 vapor@.3|.3 .4|vapor|c|Sangue acelerado: mais velocidade, mais força e vapor saindo do corpo.
gear4|Gear 4: Boundman|t|30|20|infla|borracha grave@.2 boom*.7@.5|.6 .8|coroa|c|Músculo de borracha com Haki: bate muito mais forte, pula alto e cai sem dano.
gear5|Gear 5|x|50|150|risada|batida batida@.5 batida@1. riso@1.2 sino*.5@1.5|.5 1.5|coroa|c|Os Tambores da Libertação. 90 segundos como Nika, com o corpo e o chão virando borracha.
kaminari|Gomu Gomu no Kaminari|x|52|9|arremessa|raio batida@.1 boom@.4|.7 .5|raio|c|Só no Gear 5: agarra um raio do céu e arremessa.
bajrang|Gomu Gomu no Bajrang Gun|x|55|40|martelo2|batida grave@.3 borracha@.5 boom@1.1 boom@1.3|1.4 1.6|punho|c|Só no Gear 5: o punho do tamanho de uma ilha."""),
 "mera": dict(nome="Mera Mera no Mi", pt="Fruta do Fogo", tipo="Logia", cor="#ff7a1c", giro="#c2300a", cabo="#6b4a1e", forma="chama", glifo="chama", usuario="Sabo (antes: Portgas D. Ace)",
  passiva="Logia de fogo: golpe comum atravessa você. Fogo e lava não machucam. Magma vence o fogo.", golpes="""
hiken|Hiken|a|1|3|soco:r|fogo boom*.6@.15|.45 .35|punho|c|Punho de Fogo: uma coluna de chamas que varre tudo pela frente.
higan|Higan|a|3|4|aponta|fogo*.5 estalo*.6 estalo*.6@.1 estalo*.6@.2 estalo*.6@.3|.15 .5|mira|c|Os dedos viram pistolas e disparam balas de fogo.
hidaruma|Hotarubi: Hidaruma|a|8|9|conjura|sino*.4 fogo*.5 boom*.7@.9|.4 .5|brilho|c|Vaga-lumes de fogo cercam o alvo e explodem juntos.
jujika|Jujika|a|16|8|cruza|fogo corte*.6@.1 boom*.5@.25|.45 .4|cruz|c|Uma cruz de fogo que voa reto e queima quem encosta.
hibashira|Enkai: Hibashira|a|24|12|ergue|fogo grave*.7 boom*.7@.2|.6 .7|pilar|c|Um pilar de fogo sobe debaixo de você e leva todo mundo em volta.
entei|Dai Enkai: Entei|a|38|25|arremessa2|fogo grave fogo@.6 boom@1.3|1.1 1.1|sol|c|O Imperador das Chamas: um sol pequeno na sua mão. Depois na cara deles.
enjomo|Enjomo|d|4|14|abre|fogo*.9 vento*.5|.2 .3|escudo|c|Círculo de fogo em volta de você: quem entra queima e flecha vira cinza.
voo|Voo de Fogo|m|2|2|decola|fogo vento*.7|.15 .2|asa|a|Chamas nos pés. Liga e desliga o voo.
corpo|Corpo de Fogo|t|12|6|posto|fogo fogo*.6@.3|.3 .4|chama|c|O corpo vira chama: voa, queima quem chega perto e bate mais forte.
despertar|Despertar: Mar de Chamas|x|50|150|explode|grave fogo@.4 fogo@.8 boom@1.4|.8 1.6|coroa|a|O chão em volta pega fogo e obedece a você por 90 segundos.
imperador|Imperador das Chamas|x|55|40|arremessa2|fogo grave@.2 fogo@.7 boom@1.5 boom@1.8|1.4 1.6|sol|a|Só desperto: um sol de verdade desce do céu."""),
 "hie": dict(nome="Hie Hie no Mi", pt="Fruta do Gelo", tipo="Logia", cor="#8fdcff", giro="#2b7fc4", cabo="#3c6f4a", forma="pera", glifo="floco", usuario="Kuzan (Aokiji)",
  passiva="Logia de gelo: golpe comum atravessa você, frio não machuca e a água congela debaixo do seu pé.", golpes="""
saber|Ice Saber|a|1|2|varre:r|gelo*.7 corte|.2 .2|espada|c|Uma espada de gelo feita de grama e ar. Corta e deixa lento.
partisan|Ice Block: Partisan|a|3|5|arremessa|gelo lanca@.1 lanca@.2 cristal*.7@.4|.3 .4|lanca|c|Tridentes de gelo que voam e pregam o alvo.
icetime|Ice Time|a|8|9|palma:r|gelo cristal@.15|.3 .3|floco|c|Encosta e congela por dentro: o alvo fica preso por 4 segundos.
pheasant|Ice Block: Pheasant Beak|a|14|10|ergue|gelo ave@.1 boom*.6@.4|.5 .5|ave|c|Um faisão gigante de gelo avança e congela o caminho.
capsule|Ice Time Capsule|a|20|11|bate|gelo grave*.5 cristal@.3|.5 .6|onda|c|O gelo corre pelo chão até o inimigo e fecha nele.
iceage|Ice Age|a|32|26|bate2|gelo vento gelo@.4 cristal@.8 grave@.2|.9 1.2|floco|c|Congela o mar e tudo que respira em 16 blocos.
muralha|Muralha de Gelo|d|4|12|ergue|gelo grave*.6|.35 .4|escudo|a|Espinhos grossos sobem em arco e seguram golpe e projétil.
estrada|Estrada de Gelo|m|2|4|patina|gelo*.7 vento*.6|.1 .2|bota|c|Por 20 segundos a água congela na sua frente e você desliza rápido.
corpo|Corpo de Gelo|t|12|6|posto|gelo cristal@.3|.25 .4|floco|c|O corpo vira gelo: resiste mais e congela quem bater em você.
despertar|Despertar: Era Glacial|x|50|150|explode|gelo grave@.4 gelo@.7 cristal@1.3|.8 1.6|coroa|a|Neve no mundo em volta: tudo perto de você desacelera por 90 segundos.
inverno|Inverno Sem Fim|x|55|40|bate2|gelo ave@.3 boom@1. cristal@1.2 cristal@1.5|1.3 1.5|floco|a|Só desperto: lanças de gelo do tamanho de torres saem do chão."""),
 "goro": dict(nome="Goro Goro no Mi", pt="Fruta do Trovão", tipo="Logia", cor="#ffe14a", giro="#3a7be0", cabo="#7a5a20", forma="abacaxi", glifo="raio", usuario="Enel",
  passiva="Logia de raio: golpe comum atravessa você e raio cura. Borracha não sente nada.", golpes="""
vari|Vari|a|1|2.5|palma:r|raio*.8 estalo*.5@.08|.2 .25|raio|c|Descarga de contato que pula para até 4 inimigos perto.
hino|30.000.000 Volts: Hino|a|3|5|arremessa|raio*.6 ave@.1 raio*.7@.4|.35 .35|ave|c|Uma ave de trovão que voa até o alvo.
kiten|30.000.000 Volts: Kiten|a|8|7|aponta|raio*.7 rugido*.6@.1 raio*.7@.35|.4 .4|fera|c|Uma fera de raio corre pelo chão mordendo quem estiver na frente.
jamboule|60.000.000 Volts: Jamboule|a|16|10|ergue|raio rugido@.15 boom*.7@.5|.6 .6|fera|c|O dragão de raio. Explode em trovão no fim.
elthor|El Thor|a|24|13|aponta2|grave*.6 raio@.5 boom@.55|.9 .8|pilar|c|Aponta e um pilar de raio desce do céu.
mamaragan|Mamaragan|a|36|28|ergue2|grave raio@.3 raio@.7 raio@1.1 boom*.7@1.2|.7 3|chuva|c|Tempestade: dezenas de raios caem em volta por 5 segundos.
kari|60.000.000 Volts: Kari|d|4|12|abre|raio boom*.7@.1|.5 .4|escudo|c|O corpo inteiro descarrega: empurra todos e deixa você eletrizado por 5 s.
relampago|Passo do Relâmpago|m|1|2|investe|raio*.9 vento*.4|.2 .2|bota|c|Vira raio e aparece até 24 blocos à frente.
amaru|200.000.000 Volts: Amaru|t|12|10|explode|raio grave raio@.4|.6 .8|raio|c|O gigante de raio com os tambores nas costas. Voa.
despertar|Despertar: Deus do Trovão|x|50|150|explode|grave raio@.4 raio@.8 boom@1.4|.9 1.6|coroa|a|Nuvem negra em cima de você: raios caem sozinhos nos inimigos por 90 segundos.
raigo|Raigo|x|55|45|ergue2|grave grave@.6 raio@1.2 boom@1.8 boom@2.1|1.6 2.2|esfera|c|Só desperto: a esfera de nuvem de trovão que apaga uma ilha."""),
 "pika": dict(nome="Pika Pika no Mi", pt="Fruta da Luz", tipo="Logia", cor="#fff27a", giro="#e0a419", cabo="#8a7a2a", forma="estrela", glifo="estrela", usuario="Borsalino (Kizaru)",
  passiva="Logia de luz: golpe comum atravessa você. Correr é absurdamente rápido.", golpes="""
laser|Raio Laser|a|1|1.5|aponta|laser boom*.3@.15|.2 .2|mira|c|Um feixe sai do dedo e explode onde bate.
chute|Chute na Velocidade da Luz|a|3|5|chute|laser*.7 boom*.8@.12|.6 .4|bota|c|Um chute que chega antes do próprio barulho.
ama|Ama no Murakumo|a|8|4|varre:r|luz corte laser*.3@.1|.25 .25|espada|c|A espada de luz corta em arco e atravessa todo mundo.
yasakani|Yasakani no Magatama|a|20|14|ergue2|luz laser*.5@.3 laser*.5@.5 laser*.5@.7 boom*.6@.9|.4 2|chuva|c|Uma chuva de balas de luz na direção que você olha.
explosao|Explosão Solar|a|30|16|palmas|luz grave*.5 boom@.5|.8 .7|sol|a|Junta luz nas mãos e estoura em 8 blocos.
clarao|Clarão|d|4|12|abre|luz sino*.6|.1 .2|escudo|a|Cega todos em 12 blocos por 5 s e te deixa intocável por 3 s.
yata|Yata no Kagami|m|1|2|investe|luz laser*.4@.08|.15 .15|espelho|c|Vira reflexo de luz e aparece onde você está olhando, até 40 blocos.
corpo|Corpo de Luz|t|12|6|posto|luz sino*.5@.2|.2 .4|estrela|c|O corpo vira luz: voa rápido e cada soco estoura.
despertar|Despertar: Aurora|x|50|150|explode|luz sino@.4 luz@.9 boom@1.4|.7 1.6|coroa|a|Espelhos de luz giram em volta de você e atiram sozinhos por 90 segundos.
milsois|Mil Sóis|x|55|40|ergue2|luz grave@.4 laser@.8 laser@1. boom@1.4 boom@1.7|1.2 2|sol|a|Só desperto: feixes do tamanho de torres varrem o campo."""),
 "yami": dict(nome="Yami Yami no Mi", pt="Fruta das Trevas", tipo="Logia", cor="#4a2a78", giro="#120818", cabo="#2e2a3a", forma="uvas", glifo="espiral", usuario="Marshall D. Teach (Barba Negra)",
  passiva="Logia diferente: NADA atravessa você e todo dano dói 25% a mais. Em troca, seu toque anula a fruta dos outros.", golpes="""
kurouzu|Kurouzu|a|1|4|puxa|suga grave*.6@.1|.35 .5|espiral|c|Puxa o alvo pra sua mão e anula a fruta dele por 8 segundos.
blackhole|Black Hole|a|3|9|bate|suga grave|.5 1|buraco|c|A treva se espalha no chão, engole e esmaga quem estiver em cima.
liberation|Liberation|a|8|10|ergue|grave boom@.2 pedra@.3|.8 .7|pilar|c|Cospe de volta tudo que o buraco engoliu, moído.
punhovazio|Punho do Vazio|a|14|7|soco:r|suga*.6 impacto@.15 boom*.7@.2|.6 .4|punho|a|Puxa e soca ao mesmo tempo. Dói mais em quem está com a fruta anulada.
pantano|Pântano Negro|a|22|13|bate2|suga grave@.3|.4 1|onda|a|Mãos de treva prendem todos em 8 blocos por 4 segundos.
estrela|Estrela Negra|a|34|22|arremessa2|suga grave boom@.9|1 1|esfera|a|Uma esfera que arrasta tudo no caminho e estoura no fim.
manto|Manto Negro|d|4|12|cruza|suga*.8 vento*.4|.15 .3|escudo|a|Por 5 s a treva engole projétil e metade do dano.
passo|Passo da Sombra|m|2|3|investe|suga*.7|.15 .2|bota|a|Afunda no chão e sai atrás do alvo.
corpo|Corpo de Trevas|t|12|6|posto|suga grave*.6@.3|.3 .5|buraco|c|A fumaça negra toma o corpo: puxa quem está perto e bate mais forte.
despertar|Despertar: Noite Eterna|x|50|150|explode|suga grave@.5 suga@.9 boom@1.4|.9 1.6|coroa|a|O chão vira noite em 14 blocos: ninguém foge andando e frutas falham.
singularidade|Singularidade|x|55|42|ergue2|suga grave@.4 suga@.9 boom@1.9 boom@2.1|1.5 2.4|buraco|a|Só desperto: um buraco negro no céu puxa tudo, e depois devolve."""),
 "gura": dict(nome="Gura Gura no Mi", pt="Fruta do Terremoto", tipo="Paramecia", cor="#e8f4ff", giro="#7d9ab8", cabo="#8a6a42", forma="maca", glifo="rachadura", usuario="Marshall D. Teach (antes: Edward Newgate, o Barba Branca)",
  passiva="Pés firmes: nada te empurra. Dizem que é a Paramecia mais forte de todas.", golpes="""
gekishin|Gekishin|a|1|3|soco:r|vidro boom*.8@.08|.6 .5|rachadura|c|Soca o ar e o ar racha. Todo mundo num cone de 10 blocos voa.
bolha|Punho da Bolha Sísmica|a|3|5|soco:l|grave*.6 vidro@.15 boom@.18|.7 .5|punho|c|A bolha de tremor em volta do punho explode no alvo.
lamina|Lâmina Sísmica|a|10|7|varre:r|corte grave*.6 vidro@.15|.5 .5|espada|c|O tremor na ponta da lâmina sai num corte que racha o chão.
kaishin|Kaishin|a|18|13|palmas|vidro grave boom@.3 pedra@.5|1 1.2|onda|c|Duas palmas no ar e uma onda de choque corre 24 blocos.
shima|Shima Yurashi|a|26|18|agarra|grave grave@.4 pedra@.6 boom@.8|1.2 1.8|rachadura|c|Agarra o ar e puxa: a ilha vira e ninguém fica de pé.
tsunami|Tsunami|a|36|26|ergue2|agua grave agua@.6 boom*.7@.9|1 2|onda|c|Puxa o mar: uma parede de água varre 30 blocos.
parede|Parede de Ar Rachado|d|4|12|palma:l|vidro grave*.4|.3 .3|escudo|a|O ar racha na sua frente e segura tudo por 4 segundos.
salto|Salto Sísmico|m|2|5|salto|grave boom*.7@.1|.5 .4|bota|a|Racha o chão pra pular alto; na queda, tremor.
punhos|Punhos Sísmicos|t|12|8|posto|grave vidro@.3|.5 .6|punho|c|As bolhas ficam nos dois punhos: todo soco seu solta um tremor.
despertar|Despertar: Mundo Partido|x|50|150|explode|vidro grave@.4 pedra@.7 boom@1.3|1.1 1.8|coroa|a|O espaço em volta fica rachado: cada golpe seu se repete em eco por 90 s.
fim|O Fim do Mundo|x|55|42|martelo2|grave vidro@.5 boom@1. pedra@1.2 boom@1.5|1.8 2.6|rachadura|a|Só desperto: um soco no planeta. Fendas em todas as direções."""),
 "ope": dict(nome="Ope Ope no Mi", pt="Fruta da Cirurgia", tipo="Paramecia", cor="#ff5a5a", giro="#a01830", cabo="#4a8a40", forma="coracao", glifo="cruz", usuario="Trafalgar D. Water Law",
  passiva="Corpo livre: dentro da sua ROOM os golpes saem com metade da recarga e mais dano.", golpes="""
room|ROOM|a|1|10|palma:l|sala|.1 .3|cupula|c|Abre a sala de operação: 12 blocos por 25 segundos. Seus golpes ficam mais fortes lá dentro.
mes|Mes|a|3|7|palma:r|sala*.6 corte*.7@.08 batida@.3|.25 .3|coracao|c|Tira o coração do alvo num cubo: 10 segundos tomando dano sem poder fugir.
tact|Tact|a|6|8|ergue|sala*.7 pedra@.2 boom*.6@.7|.5 .7|seta|c|Levanta inimigos e pedaços do chão e larga tudo de uma vez.
injection|Injection Shot|a|10|6|estoca|sala*.5 corte laser*.6@.08|.35 .3|agulha|c|Uma estocada fina que atravessa em linha reta.
counter|Counter Shock|a|16|9|palmas|raio*.9 batida@.05 boom*.5@.1|.5 .4|raio|c|O desfibrilador. Só que no sentido contrário.
radio|Radio Knife|a|22|11|varre2|sala*.5 corte corte@.12 corte@.24 vidro*.5@.35|.4 .5|espada|c|Corta a sala inteira em fatias. Ninguém se regenera por 8 s.
gamma|Gamma Knife|a|32|16|estoca|sala laser@.15 grave@.2|.6 .5|agulha|c|Destrói por dentro: ignora armadura e continua doendo.
cirurgia|Cirurgia|d|4|20|conjura|sala*.6 sino@.2|.05 .1|cruz|c|Opera você e quem estiver por perto: cura e tira veneno.
shambles|Shambles|m|1|2|gesto|sala*.7 estalo@.1|.1 .15|troca|c|Troca de lugar com quem você olha. Sem alvo, vai pro ponto da mira.
aura|Jaleco da Sala|t|12|8|posto|sala sino*.5@.3|.1 .3|cupula|a|A sala anda com você, pequena, e esquiva sozinha de projétil.
kroom|K-ROOM|x|50|150|estoca2|sala grave@.3 sala@.7 sino*.6@1.2|.5 1.4|coroa|c|A sala agora reveste a lâmina: 90 s com golpes que atravessam tudo.
shock|Shock Wille|x|52|10|estoca|sala*.6 raio@.15 boom@.2|.8 .6|raio|c|Só desperto: a lâmina entra e solta a onda de choque por dentro.
puncture|Puncture Wille|x|55|35|estoca2|sala grave@.3 laser@.7 boom@.9 pedra@1.1|1.4 1.5|agulha|c|Só desperto: uma estocada que atravessa até o fundo da terra."""),
 "magu": dict(nome="Magu Magu no Mi", pt="Fruta do Magma", tipo="Logia", cor="#d4380d", giro="#3a1210", cabo="#3f3a30", forma="abacate", glifo="gota", usuario="Sakazuki (Akainu)",
  passiva="Logia de magma: golpe comum atravessa você, fogo e lava não machucam, e você queima até o fogo.", golpes="""
punho|Punho de Magma|a|1|2|soco:r|magma impacto*.7@.1|.35 .3|punho|c|Um soco que atravessa e deixa queimando.
daifunka|Dai Funka|a|3|6|martelo|magma boom@.25|.7 .6|punho|c|Grande Erupção: um punho gigante de magma.
inugami|Inugami Guren|a|12|10|arremessa|magma rugido@.1 boom*.7@.5|.6 .6|fera|c|O cão de magma corre e morde quem estiver na frente.
meigo|Meigo|a|20|9|palma:r|magma grave*.6 impacto@.1|.6 .4|palma|c|A mão de magma atravessa o peito. Ignora armadura.
ryusei|Ryusei Kazan|a|30|24|ergue2|magma grave boom@.7 boom*.8@1. boom*.8@1.4|.9 3|meteoro|c|Vulcões no céu: chuva de punhos de magma por 4 segundos.
marlava|Mar de Lava|a|38|18|bate2|magma grave@.2 magma@.5|.7 1.2|onda|a|O chão derrete em 9 blocos por 6 segundos.
couraca|Couraça de Magma|d|4|12|cruza|magma*.8 pedra*.6@.1|.2 .3|escudo|a|Por 5 s derrete projétil e queima quem bate.
jato|Jato de Magma|m|2|4|decola|magma vento*.6 boom*.5@.05|.35 .3|bota|a|Explode o chão e se atira pra frente.
corpo|Corpo de Magma|t|12|6|posto|magma grave*.6@.3|.4 .5|gota|c|Meio corpo vira magma: soca com fogo e deixa rastro quente.
despertar|Despertar: Ilha Vulcão|x|50|150|explode|grave magma@.4 boom@1. magma@1.3|1.1 1.8|coroa|a|Erupções nascem sozinhas debaixo dos inimigos por 90 segundos.
erupcao|Erupção Total|x|55|42|martelo2|grave magma@.4 boom@1. boom@1.3 boom@1.7|1.8 2.6|meteoro|a|Só desperto: um vulcão inteiro explode onde você mirar."""),
 "uo": dict(nome="Uo Uo no Mi, Modelo: Seiryu", pt="Fruta do Dragão Azul", tipo="Zoan Mítica", cor="#2f7fd1", giro="#163a7a", cabo="#c8a04a", forma="escama", glifo="dragao", usuario="Kaido",
  passiva="Couro de dragão: você aguenta mais e se recupera mais rápido que todo mundo.", golpes="""
bolo|Bolo Breath|a|1|5|sopro|rugido*.7 fogo@.15 boom*.6@.4|.6 .6|sopro|c|O sopro de calor que apaga montanha. Nas formas de dragão sai maior.
kaifu|Kaifu|a|3|4|varre:r|rugido*.4 vento corte@.1|.35 .4|corte|c|Lâminas de vento da boca do dragão.
tatsumaki|Tatsumaki|a|10|12|gira|vento rugido*.6 vento@.4|.5 1.5|tornado|c|Tornados que andam e levantam tudo.
raimei|Raimei Hakke|a|16|9|investe2|raio*.8 impacto@.12 boom@.16|.9 .5|raio|c|Passa pelo inimigo com a kanabo. O trovão chega depois.
ragnaraku|Ragnaraku|a|28|14|martelo|grave raio@.3 boom@.4|1.1 .9|porrete|c|A kanabo desce com o corpo inteiro.
escamas|Escamas de Dragão|d|4|12|cruza|pedra*.7 rugido*.5|.2 .3|escudo|c|Por 6 s quase nada passa pelo couro.
homura|Homura Gumo|m|2|2|decola|fogo*.5 vento|.1 .2|nuvem|c|Nuvens de fogo debaixo dos pés. Liga e desliga o voo.
hibrida|Forma Híbrida|t|8|8|transforma|rugido grave*.7@.2 fogo*.5@.4|.7 .8|dragao|c|Homem-dragão: chifres, escamas, cauda e muito mais força.
completa|Forma Completa: Dragão Azul|t|20|12|transforma2|rugido grave rugido@.5 vento@.6|1 1.4|dragao|c|O dragão oriental inteiro. Voa, e os golpes saem gigantes.
daiko|Dragão em Chamas|x|50|150|transforma2|rugido fogo@.4 grave@.5 fogo@1. rugido@1.2|1.1 1.8|coroa|a|O dragão vestido de fogo que derrete o que encosta. 90 segundos.
hakke|Shoryu: Kaen Hakke|x|55|40|investe2|rugido fogo@.3 raio@.9 boom@1. boom@1.3|1.7 2|dragao|c|Só desperto: o dragão de fogo desce inteiro em cima de alguém."""),
 "hana": dict(nome="Hana Hana no Mi", pt="Fruta da Flor", tipo="Paramecia", cor="#e87ac0", giro="#8a3fa0", cabo="#4c9a3a", forma="flor", glifo="flor", usuario="Nico Robin",
  passiva="Braços sobrando: você recolhe itens do chão de mais longe.", golpes="""
clutch|Seis Fleur: Clutch|a|1|3|cruza|flor estalo@.25 impacto*.6@.28|.25 .2|mao|c|Seis braços brotam no alvo e torcem.
delphinium|Cien Fleur: Delphinium|a|5|7|conjura|flor flor*.7@.15 vento*.5@.2|.3 .6|onda|c|Cem mãos no chão carregam os inimigos pra longe.
stomp|Gigantesco Pierna: Stomp|a|14|10|martelo|flor grave@.2 boom@.35|.9 .7|pe|c|Mil pernas viram uma só, gigante. Ela pisa.
spank|Gigantesco Mano: Spank|a|20|10|varre2|flor grave@.2 impacto@.3 boom*.7@.32|.8 .6|mao|c|A mão gigante desce no tapa.
jardim|Mil Fleur: Campo de Flores|a|30|20|abre|flor flor@.2 flor@.4 estalo@.8 boom*.5@.9|.5 2|flor|a|Um jardim de braços agarra todos em 10 blocos.
calendula|Veinte Fleur: Calendula|d|4|12|cruza|flor sino*.5|.1 .2|escudo|c|Vinte mãos formam um escudo giratório por 5 s.
spider|Spider Net|d|10|11|palmas|flor vento*.5|.15 .2|rede|c|Rede de braços que apara queda e prende quem encostar.
wing|Cien Fleur: Wing|m|2|2|decola|flor vento|.1 .2|asa|c|Asas de braços. Liga e desliga o voo.
ojos|Ojos Fleur|m|8|15|gesto|flor sino*.6@.2|0 0|olho|c|Olhos brotam por aí: você vê todo mundo num raio de 40 blocos por 15 s.
cuerpo|Cuerpo Fleur|t|12|12|conjura|flor sino@.2 flor@.3|.1 .3|flor|c|Sua cópia de pétalas aparece e luta do seu lado por 30 segundos.
demonio|Demonio Fleur|x|50|150|explode|flor grave@.4 rugido@.9 boom@1.3|.9 1.6|coroa|a|A forma demônio com asas e chifres, por 90 segundos.
jacuzzi|Gran Jacuzzi Clutch|x|55|38|abraca|flor grave@.3 estalo@.9 estalo@1.1 boom@1.3|1.3 1.5|mao|c|Só na forma demônio: dois braços gigantes abraçam. E torcem."""),
 "suna": dict(nome="Suna Suna no Mi", pt="Fruta da Areia", tipo="Logia", cor="#e0bd72", giro="#9a6a2a", cabo="#7a5a30", forma="cacto", glifo="tornado", usuario="Crocodile",
  passiva="Logia de areia: golpe comum atravessa você. Chuva e água te deixam sólido, então cuidado.", golpes="""
spada|Desert Spada|a|1|3|varre:r|areia corte@.1|.35 .35|corte|c|Lâmina de areia que corre pelo chão cortando.
barchan|Barchan|a|3|5|varre:l|areia*.8 corte*.6 suga*.5@.1|.25 .3|lua|c|A meia-lua de areia seca o que toca: o alvo perde a força.
sables|Sables|a|7|10|palma:r|areia vento vento@.4|.4 1.4|tornado|c|Uma tempestade de areia nasce na palma da mão e leva todos.
laspada|Desert La Spada|a|12|8|bate|areia corte@.15 corte@.22 corte@.3|.5 .5|espinhos|c|Quatro lâminas de areia dura saem do chão.
girasole|Desert Girasole|a|18|13|bate2|areia grave suga*.6@.3|.6 1|buraco|c|Areia movediça: o chão engole quem estiver em cima.
secco|Ground Secco|a|26|15|bate|areia pedra@.2 boom*.6@.3|.8 .9|rachadura|c|O chão resseca e racha em linha até longe.
death|Ground Death|a|36|24|bate2|areia grave@.2 suga@.4 areia@.8|.8 1.6|caveira|c|Tudo em 12 blocos perde a água. Planta vira pó, gente quase.
muralha|Muralha de Areia|d|4|12|ergue|areia grave*.5|.3 .4|escudo|a|Paredes de areia giram em volta de você por 5 s.
voo|Voo de Areia|m|2|2|decola|areia vento*.8|.1 .2|asa|c|Vira areia da cintura pra baixo. Liga e desliga o voo.
corpo|Corpo de Areia|t|12|6|posto|areia vento*.6@.3|.3 .5|tornado|c|O corpo se desfaz: voa, seca quem bate em você e luta com o gancho de areia.
despertar|Despertar: O Deserto Engole Tudo|x|50|150|explode|areia grave@.4 vento@.8 boom@1.3|.9 1.6|coroa|a|O chão em volta vira deserto e lâminas sobem sozinhas por 90 s.
semfim|Tempestade Sem Fim|x|55|40|ergue2|areia vento@.3 grave@.5 vento@1. boom@1.5|1.3 2.6|tornado|a|Só desperto: um furacão de areia de 30 blocos de altura."""),
}
ABAS = {"a": "ataque", "d": "defesa", "m": "movimento", "t": "transformacao", "x": "despertar"}
for _f in FRUTAS.values():
    gs = []
    for l in _f["golpes"].strip().split("\n"):
        i, nome, aba, nv, cd, anim, som, tremor, icone, canon, desc = l.split("|"); fo, du = map(float, tremor.split())
        gs.append(dict(id=i, nome=nome, aba=ABAS[aba], nivel=int(nv), cd=float(cd), anim=anim, som=som, tremor=[fo, du], icone=icone, canon=canon == "c", desc=desc))
    _f["golpes"] = gs

# golpes de espada, Haki e piratas: mesma ficha, sem nível
EXTRAS = {
 "espada": """
sabre_a|Estocada do Corsário||0|2|estoca|corte*.8 metal*.5@.05|.15 .15|espada|a|
sabre_b|Roda de Lâminas||0|6|gira|corte corte*.7@.15 metal*.5@.2|.25 .3|espada|a|
wado_a|Iai: Shishi Sonson||0|4|saque|metal*.6 corte@.12 sino*.4@.2|.35 .25|espada|c|
wado_b|Sanjuroku Pound Ho||0|9|varre:r|corte vento@.1 boom*.4@.3|.4 .4|corte|c|
enma_a|Corte do Purgatório||0|5|varre:l|corte suga*.5 fogo*.5@.1|.5 .4|corte|a|
enma_b|Hiryu: Kaen||0|12|saque|metal corte@.1 rugido*.5@.15 fogo@.25|.7 .6|dragao|c|
yoru_a|Lâmina Negra||0|5|varre:r|corte grave*.6 vento@.15|.6 .5|corte|c|
yoru_b|Corte que Parte o Mar||0|16|martelo|corte grave boom@.3 vento@.4|1.1 1|cruz|a|
shusui_a|Kokujo: O Tatsumaki||0|8|gira|corte vento vento*.7@.3|.5 1|tornado|c|
shusui_b|Lâmina Pesada||0|6|martelo|metal corte@.15 pedra*.6@.2|.5 .4|espada|a|""",
 "haki": """
armamento|Haki do Armamento||0|1|cruza|metal*.7 grave*.5|.15 .2|punho|c|
observacao|Haki da Observação||0|1|gesto|sino vento*.3|0 0|olho|c|
esquiva|Esquiva||0|0|esquiva|vento*.8|0 0|olho|c|
rei|Haki do Rei||0|25|explode|grave raio*.6@.2 boom*.8@.3|1.3 1.6|coroa|c|""",
 "pirata": """
comer|Comer a fruta||0|0|comer|estalo suga*.5@.2 sino@.6|.3 .6|flor|c|
berries|Berries||0|0|-|moeda|0 0|moeda|c|
mapa|Mapa do tesouro||0|0|-|papel|0 0|mapa|c|
bau|Baú||0|0|-|madeira sino@.2 moeda@.4|0 0|bau|c|
algema|Algema de Kairoseki||0|3|soco:r|metal metal*.7@.1|.2 .2|algema|c|
chefe|Chefe pirata||0|0|-|sino grave@.2 rugido*.5@.4|.4 .8|caveira|a|
navio|Navio||0|0|-|madeira agua@.1|0 0|navio|c|
canhao|Canhão||0|0|-|boom estalo*.5|.6 .4|canhao|c|""" }
_e = {}
for g, t in EXTRAS.items():
    for l in t.strip().split("\n"):
        i, nome, _, _, cd, anim, som, tremor, icone, canon, _ = l.split("|"); fo, du = map(float, tremor.split()); _e[f"{g}_{i}"] = dict(id=i, nome=nome, cd=float(cd), anim=anim, som=som, tremor=[fo, du], icone=icone, canon=canon == "c")
EXTRAS = _e
if __name__ == "__main__": print({k: len(f["golpes"]) for k, f in FRUTAS.items()}, sum(len(f["golpes"]) for f in FRUTAS.values()))
