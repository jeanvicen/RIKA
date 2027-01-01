"""Catálogo das Akuma no Mi canônicas (mangá, SBS, Vivre Card). Gera CATALOGO_FRUTAS.md e catalogo_frutas.json.
Linha: nome | em português | tipo | usuário | poderes e golpes mostrados | defesa e resistência | transformações | despertar | fraqueza própria | marca
tipo: P Paramecia, L Logia, Z Zoan, A Zoan Antiga, M Zoan Mítica. Campo vazio = a obra não mostrou (fica escrito assim).
marca: "?" = nome, tipo ou usuário ainda precisa ser conferido na wiki; "n" = o poder aparece, mas o nome da fruta nunca foi dito."""
import json
from dados import FRUTAS
T = {"P": "Paramecia", "L": "Logia", "Z": "Zoan", "A": "Zoan Antiga", "M": "Zoan Mítica", "Y": "Zoan de subtipo não dito", "X": "Tipo não dito na obra"}
LISTA = """
Hito Hito no Mi, Modelo: Nika (chamada de Gomu Gomu no Mi)|Fruta Humano-Humano, Nika|M|Monkey D. Luffy|@gomu|Borracha: imune a raio, resiste a pancada e queda|Gear 2, 3 e 4 (técnicas); Gear 5|Gear 5: o corpo e o que ele toca viram borracha|Corte fere normalmente|
Mera Mera no Mi|Fruta Fogo-Fogo|L|Sabo; antes Portgas D. Ace|@mera|Corpo de fogo, imune a fogo comum|Corpo em chamas||Magma vence o fogo|
Hie Hie no Mi|Fruta Gelo-Gelo|L|Kuzan|@hie|Corpo de gelo|Corpo de gelo|||
Goro Goro no Mi|Fruta Trovão-Trovão|L|Enel|@goro|Corpo de raio; reanima o próprio coração|Amaru (gigante de raio)||Borracha isola|
Pika Pika no Mi|Fruta Brilho-Brilho|L|Borsalino (Kizaru)|@pika|Corpo de luz|Corpo de luz|||
Yami Yami no Mi|Fruta Escuridão-Escuridão|L|Marshall D. Teach; antes Thatch a encontrou|@yami|Anula a fruta de quem toca||| Não fica intangível e sente mais dor|
Gura Gura no Mi|Fruta Tremor-Tremor|P|Marshall D. Teach; antes Edward Newgate|@gura|||||
Ope Ope no Mi|Fruta Operação-Operação|P|Trafalgar D. Water Law|@ope|||K-ROOM: reveste a lâmina e libera ondas de choque|Gasta muita energia do usuário|
Magu Magu no Mi|Fruta Magma-Magma|L|Sakazuki (Akainu)|@magu|Corpo de magma|Corpo de magma|||
Uo Uo no Mi, Modelo: Seiryu|Fruta Peixe-Peixe, Dragão Azul|M|Kaido|@uo|Escamas duríssimas e recuperação de Zoan|Híbrida e dragão oriental completo|Dragão em chamas na luta final (não foi chamado de despertar)||
Hana Hana no Mi|Fruta Flor-Flor|P|Nico Robin|@hana||Gigantesco Mano, Demonio Fleur||Dano nos membros brotados volta pra ela|
Suna Suna no Mi|Fruta Areia-Areia|L|Crocodile|@suna|Corpo de areia|Corpo de areia||Molhado, fica sólido|
Bara Bara no Mi|Fruta Separa-Separa|P|Buggy|Bara Bara Ho, Festival, Senbei, Carro|Imune a corte|Corpo em pedaços||Os pés precisam ficar no chão|
Sube Sube no Mi|Fruta Liso-Liso|P|Alvida|Ataques escorregam; desliza|Golpe e objeto escorregam na pele||||
Bomu Bomu no Mi|Fruta Bomba-Bomba|P|Mr. 5 (Ganzui Gem)|Nose Fancy Cannon, Breeze Breath Bomb, Zenshin Kibaku|Imune a explosão||||
Kiro Kiro no Mi|Fruta Quilo-Quilo|P|Miss Valentine (Mikita)|10.000 Kilo Press|Muda o próprio peso||||
Doru Doru no Mi|Fruta Cera-Cera|P|Mr. 3 (Galdino)|Candle Lock, Candle Wall, Candle Champion, chave de cera|Cera dura como ferro|Candle Champion||Fogo derrete a cera|
Baku Baku no Mi|Fruta Mastiga-Mastiga|P|Wapol|Come qualquer coisa; Baku Baku Shock, Factory|O corpo vira o que comeu|Wapol House||||
Mane Mane no Mi|Fruta Cópia-Cópia|P|Bentham (Mr. 2 Bon Clay); antes Kurozumi Higurashi|Copia o rosto e o corpo de quem tocou||Qualquer pessoa tocada|||
Supa Supa no Mi|Fruta Corta-Corta|P|Daz Bonez (Mr. 1)|Sparkling Daisy, Atomic Spurt, Spiral Hollow|Corpo de aço|Corpo de lâminas|||
Toge Toge no Mi|Fruta Espinho-Espinho|P|Miss Doublefinger (Zala)|Stinger Step, Sea Urchin Stinger, Stinger Hedgehog||Espinhos pelo corpo|||
Ori Ori no Mi|Fruta Jaula-Jaula|P|Hina|Prende em ferro quem atravessa o corpo dela|||||
Bane Bane no Mi|Fruta Mola-Mola|P|Bellamy|Spring Snipe, Spring Hopper, Spring Death Knock||Membros viram molas|||
Noro Noro no Mi|Fruta Lento-Lento|P|Foxy|Noro Noro Beam, Kyubi Rush|Deixa o alvo lento por 30 segundos|||Espelho devolve o raio|
Doa Doa no Mi|Fruta Porta-Porta|P|Blueno|Air Door, porta em qualquer coisa, Kaiten Door|||||
Awa Awa no Mi|Fruta Bolha-Bolha|P|Kalifa|Soap Sheep, Golden Hour, Relax Hour|Tira a força de quem ela lava|||Água lava a espuma|
Beri Beri no Mi|Fruta Baga-Baga|P|Very Good|O corpo se separa em bolinhas|Resiste a pancada|Corpo em esferas|||
Sabi Sabi no Mi|Fruta Ferrugem-Ferrugem|P|Shu|Enferruja metal com o toque|Espada enferruja ao encostar||||
Shari Shari no Mi|Fruta Roda-Roda|P|Sharinguru|Os membros viram rodas||Rodas|||
Yomi Yomi no Mi|Fruta Ressuscita-Ressuscita|P|Brook|Soul Solid, sair do corpo, frio do outro mundo|Volta à vida uma vez|Forma de alma|||
Kage Kage no Mi|Fruta Sombra-Sombra|P|Gecko Moria|Brick Bat, Doppelman, Kage Kakumei, Shadow's Asgard|Troca de lugar com a sombra|Shadow's Asgard||Sal solta as sombras|
Horo Horo no Mi|Fruta Oco-Oco|P|Perona|Negative Hollow, Mini Hollow, Kamikaze Rap|Projeção fantasma|Forma de espírito|||
Suke Suke no Mi|Fruta Transparente-Transparente|P|Shiryu; antes Absalom|Fica invisível e deixa invisível o que toca|||||
Nikyu Nikyu no Mi|Fruta Almofada-Almofada|P|Bartholomew Kuma|Pad Ho, Ursus Shock, Thrust Pad Cannon|Repele qualquer coisa, até dor||||
Shiro Shiro no Mi|Fruta Castelo-Castelo|P|Capone Bege|Guarda gente e canhões no corpo|Corpo de fortaleza|Big Father|||
Jiki Jiki no Mi|Fruta Ímã-Ímã|P|Eustass Kid|Repel, Punk Gibson, Damned Punk||Braço de sucata|Assign: transforma outras pessoas em ímãs|||
Oto Oto no Mi|Fruta Som-Som|P|Scratchmen Apoo|Scratch: BOOM, SHAN, DON||O corpo vira instrumentos||Quem não ouve não sofre|
Wara Wara no Mi|Fruta Palha-Palha|P|Basil Hawkins|Goma no So, cartas de tarô|Passa o dano para bonecos de palha|Espantalho gigante|||
Mero Mero no Mi|Fruta Encanto-Encanto|P|Boa Hancock|Mero Mero Mellow, Slave Arrow, Perfume Femur|||||
Doku Doku no Mi|Fruta Veneno-Veneno|P|Magellan|Hydra, Chloro Ball, Kinjite: Venom Demon|Imune a veneno|Venom Demon||O próprio veneno faz mal ao estômago|
Horu Horu no Mi|Fruta Hormônio-Hormônio|P|Emporio Ivankov|Emporio Onna Hormone, Emporio Chiyu Hormone, Emporio Tension Hormone, Death Wink||Face Growth|||
Choki Choki no Mi|Fruta Tesoura-Tesoura|P|Inazuma|Corta qualquer coisa como papel||Mãos de tesoura|||
Fuwa Fuwa no Mi|Fruta Flutua-Flutua|P|Shiki|Faz flutuar o que tocou|Voa|||Não funciona em gente|
Woshu Woshu no Mi|Fruta Lava-Lava|P|Tsuru|Lava e pendura pessoas, até o caráter|||||
Mato Mato no Mi|Fruta Alvo-Alvo|P|Vander Decken IX|O que ele arremessa persegue quem ele tocou|||||
Buki Buki no Mi|Fruta Arma-Arma|P|Baby 5|Espada Girl, Missile Girl||O corpo vira armas|||
Guru Guru no Mi|Fruta Gira-Gira|P|Buffalo|Gira como hélice|Voa|Partes viram hélices|||
Beta Beta no Mi|Fruta Gruda-Gruda|P|Trebol|Beta Beta Chain: Beta Betton Meteora|Muco envolve o corpo|||O muco pega fogo|
Hira Hira no Mi|Fruta Ondula-Ondula|P|Diamante|Hangetsu Glaive, Corrida Glaive, Army Bandera|Corpo plano como bandeira||||
Ishi Ishi no Mi|Fruta Pedra-Pedra|P|Pica|Funde-se com pedra, Charlestone|Some dentro da pedra|Gigante de pedra|||
Hobi Hobi no Mi|Fruta Brinquedo-Brinquedo|P|Sugar|Vira gente em brinquedo e o mundo esquece dela|||Desmaiou, desfaz tudo|
Bari Bari no Mi|Fruta Barreira-Barreira|P|Bartolomeo; antes Kurozumi Semimaru|Barrier Ball, Bari Bari no Pistol, Stairs|Barreira que nada quebra|||Tem limite de área|
Nui Nui no Mi|Fruta Costura-Costura|P|Leo|Costura gente e coisas|||||
Giro Giro no Mi|Fruta Encara-Encara|P|Violet|Vê a 4.000 km, lê pensamento, Dolphin de lágrimas|||||
Ato Ato no Mi|Fruta Arte-Arte|P|Jora|Transforma gente e coisas em arte|||||
Jake Jake no Mi|Fruta Jaqueta-Jaqueta|P|Kelly Funk|Vira jaqueta e controla quem veste||Jaqueta|||
Pamu Pamu no Mi|Fruta Estoura-Estoura|P|Gladius|Punk Rotten, incha e explode coisas|||||
Sui Sui no Mi|Fruta Nada-Nada|P|Señor Pink|Nada dentro de chão e parede|||||
Ton Ton no Mi|Fruta Tonelada-Tonelada|P|Machvise|10 Ton, 100 Ton Vise|Aumenta o próprio peso||||
Zushi Zushi no Mi|Fruta Pesa-Pesa|P|Issho (Fujitora)|Gravito, Moko, meteoros|Voa sobre pedras||||
Ito Ito no Mi|Fruta Fio-Fio|P|Donquixote Doflamingo|Tamaito, Goshikito, Overheat, Parasite, Torikago|Costura os próprios órgãos|Clone de fios|Transforma o cenário em fios||
Nagi Nagi no Mi|Fruta Calma-Calma|P|Donquixote Rosinante (Corazon)|Silent, Calm|Silêncio total||||
Chiyu Chiyu no Mi|Fruta Cura-Cura|P|Mansherry|Cura com lágrimas e dentes-de-leão|||Gasta a vida do usuário|
Kibi Kibi no Mi|Fruta Painço-Painço|P|Kurozumi Tama|Bolinhos que domam animais|||||
Juku Juku no Mi|Fruta Madura-Madura|P|Shinobu|Amadurece e apodrece coisas|||||
Toki Toki no Mi|Fruta Tempo-Tempo|P|Kozuki Toki|Viaja e manda pessoas para o futuro|||Só para a frente|
Maki Maki no Mi|Fruta Pergaminho-Pergaminho|P|Raizo|Guarda e devolve qualquer coisa em pergaminhos|||||
Fude Fude no Mi|Fruta Pincel-Pincel|P|Kurozumi Kanjuro|O que desenha ganha vida|||Água desmancha a tinta|
Soru Soru no Mi|Fruta Alma-Alma|P|Charlotte Linlin (Big Mom)|Life or Treat, Ikoku, Zeus, Prometheus, Napoleon, Misery||Com homies e com a própria alma|||
Mochi Mochi no Mi|Fruta Mochi-Mochi|P|Charlotte Katakuri|Mochi Thrust, Yaki Mochi, Zan Giri Mochi|Molda o corpo e se desvia como Logia (Paramecia especial)|Corpo de mochi|Transforma o cenário em mochi|Molhado, o mochi amolece|
Pero Pero no Mi|Fruta Lambe-Lambe|P|Charlotte Perospero|Candy Wall, Candy Wave, Candy Maiden|Parede de doce|||Calor derrete|
Bisu Bisu no Mi|Fruta Biscoito-Biscoito|P|Charlotte Cracker|Soldados de biscoito com cópias da espada Pretzel|Armadura de biscoito|||Água amolece|
Kuri Kuri no Mi|Fruta Creme-Creme|P|Charlotte Opera|Creme que queima e prende|||||
Buku Buku no Mi|Fruta Livro-Livro|P|Charlotte Mont-d'Or|Prende gente em livros, hipnose|||Fogo queima os livros|
Bata Bata no Mi|Fruta Manteiga-Manteiga|P|Charlotte Galette|Prende com manteiga|||Calor derrete|
Hoya Hoya no Mi|Fruta Gênio-Gênio|P|Charlotte Daifuku|Esfrega o corpo e solta um gênio com naginata|||||
Netsu Netsu no Mi|Fruta Calor-Calor|P|Charlotte Oven|Heat Denasshi, esquenta até o mar|||||
Shibo Shibo no Mi|Fruta Espreme-Espreme|P|Charlotte Smoothie|Espreme o líquido de gente e coisas||Cresce ao absorver líquido|||
Memo Memo no Mi|Fruta Memória-Memória|P|Charlotte Pudding|Puxa a memória como fita de filme, corta e cola com tesoura|||||
Mira Mira no Mi|Fruta Espelho-Espelho|P|Charlotte Brûlée|Mirro-World, Reflect, imitação|Devolve ataque pelo espelho|Cópia de outra pessoa|||
Kuku Kuku no Mi|Fruta Cozinha-Cozinha|P|Streusen|Transforma qualquer coisa em comida|||O gosto é ruim|
Kira Kira no Mi|Fruta Cintila-Cintila|P|Jozu|Brilliant Punk|Corpo de diamante|Corpo de diamante||Não fica intangível|
Toshi Toshi no Mi|Fruta Idade-Idade|P|Jewelry Bonney|Distorted Future, Age Shock||Muda a própria idade e imagina futuros|||
Kobu Kobu no Mi|Fruta Encoraja-Encoraja|P|Belo Betty|Desperta a força de quem ela anima|||||
Oshi Oshi no Mi|Fruta Empurra-Empurra|P|Morley|Empurra o chão como massinha|||||
Nori Nori no Mi|Fruta Monta-Monta|P|Bluegrass|Controla o que ela monta|||||
Gunyo Gunyo no Mi|Fruta Massinha-Massinha|X|Prince Grus|Cria e controla argila; golens de argila|||||
Shiku Shiku no Mi|Fruta Doença-Doença|P|Doc Q|Espalha doenças estranhas|||||
Riki Riki no Mi|Fruta Força-Força|P|Jesus Burgess|Força descomunal|||||
Wapu Wapu no Mi|Fruta Warp-Warp|P|Van Augur|Teleporta a si e aos outros|||||
Shima Shima no Mi|Fruta Ilha-Ilha|P|Avalo Pizarro|Funde-se com a ilha e a controla||A ilha inteira|||
Gabu Gabu no Mi|Fruta Birita-Birita|P|Vasco Shot|Poder ligado a bebida; a obra não detalhou|||||
Deka Deka no Mi|Fruta Enorme-Enorme|P|Sanjuan Wolf|Ficar gigantesco||Tamanho colossal|||
Nomi Nomi no Mi|Fruta Cérebro-Cérebro|P|Dr. Vegapunk|A cabeça cresce para guardar todo o conhecimento|||||
Tama Tama no Mi|Fruta Ovo-Ovo|Z|Baron Tamago|Ao ser quebrado, evolui|Volta depois de quebrado|Ovo, pinto (Visconde Hiyoko) e galinha (Conde Niwatori)|||
Poke Poke no Mi|Fruta Bolso-Bolso|P|Blamenco|Cria bolsos no corpo e guarda coisas bem maiores que eles|||||
Gocha Gocha no Mi|Fruta Mistura-Mistura|P|Charlotte Newshi|Funde várias pessoas numa só||Gigante feito dos dez irmãos||Sem aliados por perto, não serve|
Muchi Muchi no Mi|Fruta Chicote-Chicote|P|Kujaku|O que ela chicoteia obedece, até prédio|||||
Tsutsu Tsutsu no Mi|Fruta Cano-Cano|P|Urban|Dispara tiros de canhão pela cabeça||Partes viram canos de canhão|||
Aro Aro no Mi|Fruta Flecha-Flecha|P|Gunko|Flechas que mudam a direção das coisas|||||
Iba Iba no Mi|Fruta Espinheiro-Espinheiro|P|Shepherd Sommers|Espinheiros que ferem quem os outros amam|||||
Iku Iku no Mi|Fruta Cria-Cria|P|Biblo (coruja)|Faz crescer os objetos que estão no território dele|||||
Sem nome (Urouge)|Dano vira força|P|Urouge|Converte o dano que levou em músculo|||||n
Gasu Gasu no Mi|Fruta Gás-Gás|L|Caesar Clown|Gastanet, Gas Robe, Karakuni, Shinokuni|Corpo de gás|Shinokuni|||
Moku Moku no Mi|Fruta Fumaça-Fumaça|L|Smoker|White Blow, White Snake, White Launcher|Corpo de fumaça|Corpo de fumaça|||
Numa Numa no Mi|Fruta Pântano-Pântano|L|Caribou|Guarda gente e armas num pântano sem fundo|Corpo de lama|Corpo de pântano|||
Yuki Yuki no Mi|Fruta Neve-Neve|L|Monet|Kamakura, Tabira Yuki, Mannen Yuki|Corpo de neve|Corpo de neve||Calor|
Mori Mori no Mi|Fruta Floresta-Floresta|L|Aramaki (Ryokugyu)|Florestas inteiras, raízes que sugam|Corpo de planta|Floresta viva||Fogo, mas ele se protege|
Susu Susu no Mi|Fruta Fuligem-Fuligem|L|Karasu|Vira corvos e fuligem; conduz vozes|Corpo de fuligem|Bando de corvos|||
Hito Hito no Mi|Fruta Humano-Humano|Z|Tony Tony Chopper|Rumble Ball, Kokutei Roseo|Guard Point|Brain, Heavy, Walk, Horn, Arm, Guard e Monster Point|||
Hito Hito no Mi, Modelo: Daibutsu|Humano-Humano, Grande Buda|M|Sengoku|Onda de choque da palma|Corpo dourado gigante|Buda dourado|||
Hito Hito no Mi, Modelo: Onyudo|Humano-Humano, Onyudo|M|Onimaru (raposa de Ringo)|Vira o monge Gyukimaru, com naginata; dá inteligência humana||Onyudo|||
Ushi Ushi no Mi, Modelo: Bison|Boi-Boi, Bisão|Z|Dalton|Fiddle Banff||Híbrida e bisão|||
Ushi Ushi no Mi, Modelo: Girafa|Boi-Boi, Girafa|Z|Kaku|Rankyaku Amanedachi, Pasta Machine|Recuperação de Zoan|Híbrida e girafa|Forma desperta com nuvem preta||
Neko Neko no Mi, Modelo: Leopardo|Gato-Gato, Leopardo|Z|Rob Lucci|Rokuogan, Shigan, Rankyaku|Recuperação de Zoan|Híbrida e leopardo|Forma desperta com nuvem preta||
Inu Inu no Mi, Modelo: Lobo|Cão-Cão, Lobo|Z|Jabra|Jusshigan, Tekkai Kenpo|Tekkai em movimento|Híbrida e lobo|||
Inu Inu no Mi, Modelo: Chacal|Cão-Cão, Chacal|Z|Chaka|Meiga||Híbrida e chacal|||
Inu Inu no Mi, Modelo: Dachshund|Cão-Cão, Bassê|Z|Lassoo (arma do Mr. 4)|Cospe bolas explosivas||Cachorro-bazuca|||
Sem nome, dálmata|Cão-Cão, Dálmata|Z|Dalmatian|||Híbrida e dálmata|||n
Inu Inu no Mi, Modelo: Tanuki|Cão-Cão, Tanuki|Z|Bunbuku (chaleira)|A chaleira ganha vida como bicho de estimação||Tanuki||Como bicho, não pode mais ir ao fogo|
Inu Inu no Mi, Modelo: Cão de Caça|Cão-Cão, Cão de Caça|Z|Hound|||Cão de caça|||
Batto Batto no Mi|Morcego-Morcego|Z|Stussy|Suga sangue e faz dormir; voa||Híbrida e morcego|||
Rako Rako no Mi|Lontra-Lontra|Z|Pomsky|Rakko Hammer||Híbrida e lontra-marinha|||
Inu Inu no Mi, Modelo: Raposa de Nove Caudas|Cão-Cão, Kyubi no Kitsune|M|Catarina Devon|Copia a aparência de outros||Kyubi|||
Inu Inu no Mi, Modelo: Okuchi no Makami|Cão-Cão, Lobo Divino|M|Yamato|Namuji Hyoga|Armadura de gelo Mukkoryohan|Híbrida e lobo divino|||
Tori Tori no Mi, Modelo: Falcão|Pássaro-Pássaro, Falcão|Z|Pell|Tobizume|Voa|Híbrida e falcão|||
Tori Tori no Mi, Modelo: Fênix|Pássaro-Pássaro, Fênix|M|Marco|Ho-oin, Phoenix Brand|Chamas que curam; voa|Híbrida e fênix|||
Tori Tori no Mi, Modelo: Albatroz|Pássaro-Pássaro, Albatroz|Z|Morgans|Voa||Híbrida|||
Zou Zou no Mi|Elefante-Elefante|Z|Funkfreed (espada do Spandam)|Ivory Dart||Espada-elefante|||
Zou Zou no Mi, Modelo: Mamute|Elefante-Elefante, Mamute|A|Jack|Golpe de tromba, investida|Resistência absurda|Híbrida e mamute|||
Mogu Mogu no Mi|Toupeira-Toupeira|Z|Miss Merry Christmas (Drophy)|Mogura Banana, cava túneis||Híbrida|||
Hebi Hebi no Mi, Modelo: Anaconda|Cobra-Cobra, Anaconda|Z|Boa Sandersonia|||Híbrida|||
Hebi Hebi no Mi, Modelo: Cobra-Rei|Cobra-Cobra, Cobra-Rei|Z|Boa Marigold|Veneno e fogo||Híbrida|||
Hebi Hebi no Mi, Modelo: Yamata no Orochi|Cobra-Cobra, Yamata no Orochi|M|Kurozumi Orochi|Oito cabeças|Precisa perder todas as cabeças|Serpente de oito cabeças|||
Uma Uma no Mi|Cavalo-Cavalo|Z|Pierre|||Híbrido com asas|||
Uma Uma no Mi, Modelo: Pégaso|Cavalo-Cavalo, Pégaso|M|Stronger|Voa||Pégaso|||
Kame Kame no Mi|Tartaruga-Tartaruga|Z|Pekoms||Casco mais duro que diamante|Híbrida|||
Sara Sara no Mi, Modelo: Axolote|Salamandra-Salamandra, Axolote|Z|Smiley|Arma de gás viva||Axolote gigante de gás|||
Mushi Mushi no Mi, Modelo: Besouro-Rinoceronte|Inseto-Inseto, Besouro|Z|Kabu|||Híbrida|||
Mushi Mushi no Mi, Modelo: Vespa-Mandarina|Inseto-Inseto, Vespa|Z|Bian|Voa e ferroa||Híbrida|||
Kumo Kumo no Mi, Modelo: Rosamygale Grauvogeli|Aranha-Aranha, aranha antiga|A|Black Maria|Seda e teias||Híbrida|||
Ryu Ryu no Mi, Modelo: Allosaurus|Dragão-Dragão, Alossauro|A|X Drake|Mordida|Recuperação de Zoan|Híbrida e alossauro|||
Ryu Ryu no Mi, Modelo: Spinosaurus|Dragão-Dragão, Espinossauro|A|Page One|||Híbrida e espinossauro|||
Ryu Ryu no Mi, Modelo: Pachycephalosaurus|Dragão-Dragão, Paquicefalossauro|A|Ulti|Ul-Zugaku, Ul-Meteor|Crânio duríssimo|Híbrida e paquicefalossauro|||
Ryu Ryu no Mi, Modelo: Triceratops|Dragão-Dragão, Triceratope|A|Sasaki|Gira a gola e voa|Couro grosso|Híbrida e triceratope|||
Ryu Ryu no Mi, Modelo: Pteranodon|Dragão-Dragão, Pteranodonte|A|King (Alber)|Tempuraudon; estica e dispara a cabeça|Chamas de lunariano (raça, não fruta)|Híbrida e pteranodonte|||
Ryu Ryu no Mi, Modelo: Brachiosaurus|Dragão-Dragão, Braquiossauro|A|Queen|Brachio Bomber, Black Coffee|Corpo enorme|Híbrida, completa e Brachio Snakeus|||
Neko Neko no Mi, Modelo: Tigre-dentes-de-sabre|Gato-Gato, Dentes-de-sabre|A|Who's-Who|Gazan, Garuda||Híbrida e tigre|||
Ryu Ryu no Mi, Modelo: Kirin|Dragão-Dragão, Kirin|M|Rimoshifu Killingham|Põe gente para dormir e torna o sonho real||Kirin|Forma desperta com fumaça branca||
Ryu Ryu no Mi, Modelo: Nidhoggr|Dragão-Dragão, Nidhoggr|M|Loki|Sopro de raio, voo e garras que demoram a cicatrizar|Força colossal|O maior dragão do mundo|||
Risu Risu no Mi, Modelo: Ratatoskr|Esquilo-Esquilo, Ratatoskr|M|Ragnir (martelo)|Gelo que só derrete quando ele quer; cristais de gelo que geram raio||Esquilo de gelo|||
Sem nome, Modelo: Cérbero|Cão de três cabeças|M|Espada de Figarland Shamrock|A espada vira um cérbero e dispara as três cabeças||Cérbero|Forma desperta||n
Akuma no Mi (em katakana, só dela)|O Fruto do Diabo|X|Nerona Imu|Vira demônio; Omen; empresta o poder a outros em troca de controle (Covenant)||Três formas de demônio, cada uma maior|||
Fuku Fuku no Mi|Fruta Roupa-Roupa|P|Kin'emon|Veste qualquer um com pedras ou folhas na cabeça||Disfarce||Tirou a pedra, a roupa some|
Uo Uo no Mi, Modelo: Seiryu (artificial)|Dragão Azul artificial, rosa|M|Kozuki Momonosuke|Bolo Breath, nuvens de fogo|Escamas|Dragão oriental|||
Sem nome, Gyuki|Gyuki|M|Jaygarcia Saturn|Veneno e uma força invisível que sai dos olhos||Híbrida e Gyuki|Forma desperta com fumaça em chamas||n
Sem nome, Sandworm|Sandworm|M|Shepherd Ju Peter|Cava a terra e suga tudo com a boca||Híbrida e Sandworm|Forma desperta com fumaça em chamas||n
Sem nome, Bakotsu|Bakotsu|M|Ethanbaron V. Nusjuro|Cria gelo||Híbrida e Bakotsu|Forma desperta com fumaça em chamas||n
Sem nome, Itsumade|Itsumade|M|Marcus Mars|Voa e cospe raios de fogo||Híbrida e Itsumade|Forma desperta com fumaça em chamas||n
Sem nome, Fengxi|Fengxi|M|Topman Warcury|As presas viram lâminas||Híbrida e Fengxi|Forma desperta com fumaça em chamas||n
Sem nome, aranha|Aranha|Y|Onigumo|Braços extras||Híbrida de aranha|||n
Sem nome, lagarta|Lagarta|Y|Epoida|||Híbrida de lagarta|||n
Zoan despertos de Impel Down|Nomes não ditos|Z|Minotaurus, Minokoala, Minorhinoceros, Minozebra, Minochihuahua|Bestas carcereiras|Levantam quase na hora|Forma de besta|Estão sempre despertos|O despertar tomou a personalidade|n
SMILE (frutas artificiais, fora da contagem da wiki)|Zoan artificial|Z|Gifters do Kaido: Holdem (leão), Speed (cavalo), Sheepshead (carneiro), Ginrummy, Babanuki (elefante), Solitaire, Daifugo, Dobon, Briscola e outros|Parte do corpo vira bicho||Parcial, às vezes com vontade própria||Só 1 em 10 dá poder; o resto perde a expressão e só ri|
"""
COMUNS = "Não nada; mar e água parada tiram a força; Kairoseki anula; comer uma segunda fruta mata."
NAO = "não mostrado na obra"
CATALOGO = []
for l in LISTA.strip().split("\n"):
    c = [x.strip() for x in l.split("|")]; c += [""] * (10 - len(c)); m = c[-1] if c[-1] in ("?", "n") else ""; n, pt, t, u, g, d, tr, de, fr = c[:9]; d, tr, de, fr = (("" if x in ("?", "n") else x) for x in (d, tr, de, fr)); jogo = g[1:] if g[:1] == "@" else ""
    if jogo: g = ", ".join(x["nome"] for x in FRUTAS[jogo]["golpes"] if x["canon"])
    CATALOGO.append(dict(nome=n, pt=pt, tipo=T[t], usuario=u, golpes=g, defesas=d, transformacoes=tr, despertar=de, fraqueza=fr, marca=m, jogo=jogo))
FORA = ["Mini Mini no Mi (Lily Enstomach, Blyue): é de anime e jogo, não do mangá.", "Laffitte tem asas, mas a obra nunca disse que é Akuma no Mi.", "Zaza, o deus da chuva citado em Elbaph: só insinuado.", "Ficaram de fora as frutas de filme, filler, jogo e evento (Goru Goru, Gasha Gasha, Uta Uta, Modo Modo, Mosa Mosa, Moa Moa, Goe Goe, Hiso Hiso e outras).", "Despertar de Paramecia que a obra confirmou: só Ito Ito, Mochi Mochi, Ope Ope, Jiki Jiki e Gomu Gomu. Nas Logia nenhum foi confirmado: o despertar delas no jogo é adaptação."]
def gera():
    import os; from base import AQUI, grava
    c = lambda x: x or f"*{NAO}*"; n = len(CATALOGO); F = sum(bool(x["jogo"]) for x in CATALOGO); q = {t: sum(x["tipo"] == t for x in CATALOGO) for t in T.values()}; dv = sum(x["marca"] == "?" for x in CATALOGO)
    o = ["# Catálogo das Frutas do Diabo", "", f"Entradas: **{n}** ({', '.join(f'{v} {k}' for k, v in q.items())}). No mod: **{F}** (Lote 1). Faltam: **{n - F}**.", "", f"> Regras: nada foi inventado. Onde a obra não mostrou, está escrito. Nomes, tipos e usuários foram batidos com as listas canônicas da One Piece Wiki (onepiece.fandom.com, Paramecia, Logia e Zoan) em janeiro de 2027. **[sem nome]** = o poder aparece, o nome da fruta não.", "", f"**Fraquezas de todas:** {COMUNS}", ""]
    for t in T.values():
        o += [f"## {t}", "", "| | Fruta | Usuário | Poderes e golpes | Defesa e resistência | Transformações | Despertar | Fraqueza própria |", "|---|---|---|---|---|---|---|---|"]
        o += [f"| {'✅' if x['jogo'] else '⬜'} | **{x['nome']}**<br>{x['pt']}{' **[conferir]**' if x['marca'] == '?' else ' **[sem nome]**' if x['marca'] == 'n' else ''} | {x['usuario']} | {c(x['golpes'])} | {c(x['defesas'])} | {c(x['transformacoes'])} | {c(x['despertar'])} | {x['fraqueza'] or 'só as comuns'} |" for x in CATALOGO if x["tipo"] == t] + [""]
    o += ["## Fora da lista, e por quê", ""] + ["- " + x for x in FORA] + ["", "## Lote 1 no jogo: o que é da obra e o que é adaptação", "", "`obra` = golpe ou uso mostrado na obra. `adaptação` = criado para o mod, porque a obra não mostrou um equivalente. Números (dano, alcance, tempo, nível) são sempre adaptação.", ""]
    for i, f in FRUTAS.items(): o += [f"### {f['nome']}" + (f" ({f['real']})" if "real" in f else ""), "", f"{f['tipo']} · {f['usuario']}", "", f"Passiva: {f['passiva']}", "", "| Golpe | Aba | Nível | Origem | O que faz |", "|---|---|---|---|---|"] + [f"| {g['nome']} | {g['aba']} | {g['nivel']} | {'obra' if g['canon'] else 'adaptação'} | {g['desc']} |" for g in f["golpes"]] + [""]
    p = os.path.join(AQUI, "CATALOGO_FRUTAS.md"); open(p, "w", encoding="utf-8").write("\n".join(o)); grava(os.path.join(AQUI, "catalogo_frutas.json"), {"fraquezas_comuns": COMUNS, "frutas": [{k: (v or NAO) if k in ("golpes", "defesas", "transformacoes", "despertar") else v for k, v in x.items()} for x in CATALOGO]}); return n, q, dv
if __name__ == "__main__": print(gera())
