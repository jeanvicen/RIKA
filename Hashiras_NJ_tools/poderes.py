"""Os 200 poderes. cada linha: nome | descrição | família do gesto | recarga (s) | passos.
passo: [@tique] molde chave=valor ... ; os moldes moram em scripts/forja.js"""
ANJO = {
"Penas": ("pena", """
Pluma Certeira | Uma pena de luz que persegue quem você olha | lanca | 1 | lanca m=pena n=1 dano=14 curva=.4 esc=1.6
Revoada | Nove penas saem em leque | lanca | 2.5 | lanca m=pena n=9 dano=8 leque=.9 fura=1
Chuva de Penas | Penas afiadas caem onde você olha | ceu | 4 | vis v=selo_anjo esc=3 t=50; chuva m=pena n=26 r=5 dano=9
Penas em Volta | Doze penas giram em você e cortam quem chega | abre | 7 | orbita m=pena n=12 r=3 t=160 dano=8
Cerco de Plumas | Penas aparecem em volta do alvo e fecham todas juntas | puxa | 4 | lanca m=pena n=12 de=alvo dano=7
Ninho de Luz | Um ninho de penas protege e cura quem está dentro | prece | 12 | zona em=eu r=5 t=140 cura=1; orbita m=pena n=10 r=5 t=140 dano=6
Pena Gigante | Uma pena do tamanho de uma árvore atravessa tudo | lanca | 6 | lanca m=pena n=1 esc=6 dano=34 raio=3.2 fura=1 vel=1.6; @4 cratera r=2
Espiral de Plumas | As penas sobem girando e levam o inimigo junto | giro | 5 | espiral m=pena n=20 r=5 dano=7; @14 ergue r=6 alt=1 dano=14
Última Pluma | Marca o alvo com uma pena; ela explode em luz | palma | 6 | lanca m=pena n=1 dano=6 esc=1.3 curva=.5; @10 marca r=4 espera=24 dano=34
Mil Penas | Dez ondas de penas em todas as direções | abre | 14 | espiral m=pena n=60 r=12 dano=10; onda r=10 dano=16 joga=1
"""),
"Lanças de Luz": ("lanca", """
Lança da Aurora | Uma lança reta, rápida e pesada | lanca | 2 | lanca m=lanca_luz n=1 dano=24 vel=2 fura=1
Três Lanças | Três lanças, uma atrás da outra | lanca | 3.5 | lanca m=lanca_luz n=3 dano=15 passo=4 vel=1.9 curva=.15
Chuva de Lanças | Lanças cravam numa fileira à sua frente | ceu | 5 | pilar padrao=linha n=7 r=1.8 dano=16; chuva m=lanca_luz n=10 r=4 dano=14
Lança do Sol | Desce do céu e abre o chão | ceu | 8 | cai m=lanca_luz esc=3.5 r=5 dano=36; @10 cratera r=3
Jaula de Lanças | Lanças cercam o alvo e o prendem | chao | 8 | prende r=3 t=70 dano=6 v=escudo_luz; lanca m=lanca_luz n=8 de=alvo dano=9
Lança que Volta | Vai, atravessa, e volta cortando | lanca | 4 | lanca m=lanca_luz n=1 dano=16 fura=1 fim=volta
Empalar | Avança com a lança e joga o inimigo para cima | passo | 4 | investida f=3.4 t=7 dano=20; @7 ergue r=4 alt=1.1 dano=12
Lanças Gêmeas | Duas lanças cruzam o alvo ao mesmo tempo | palma | 3 | lanca m=lanca_luz n=2 leque=.7 curva=.35 dano=18; @8 corte n=2 jeito=x dano=10
Estaca do Amanhecer | Crava no chão: quem pisa em volta queima em luz | chao | 9 | cai m=lanca_luz esc=2 r=3 dano=18; zona em=alvo r=5 t=100 dano=5 lento=1
Exército de Lanças | Trinta lanças paradas no ar, todas de uma vez | abre | 15 | lanca m=lanca_luz n=30 de=costas dano=12 passo=1 curva=.2 leque=1.3
"""),
"Espadas do Céu": ("espada", """
Espada do Céu | Uma espada gigante cai em cima do alvo | ceu | 6 | cai m=espada_luz r=4 dano=38; @6 cratera r=3
Cruz de Lâminas | Dois cortes de luz em cruz que avançam | passo | 3 | corte n=2 jeito=x dano=18 solto=1 esc=2
Corte do Amanhecer | Uma meia-lua dourada que atravessa tudo | passo | 3 | corte n=1 jeito=frente dano=24 solto=1 esc=3.2
Quatro Espadas | Quatro espadas caem em volta do alvo | ceu | 8 | pilar padrao=anel n=4 r=4 dano=18 v=espada_luz; @12 pilar padrao=um dano=24
Iai Sagrado | Some e aparece do outro lado; o corte vem depois | passo | 5 | passo para=costas dano=12; @9 corte n=5 jeito=estrela dano=9
Lâmina de Sete Luzes | Sete cortes em leque | giro | 4 | corte n=7 jeito=leque dano=10 solto=1 esc=1.7
Corredor de Espadas | Espadas caem em linha até o horizonte | ceu | 10 | pilar padrao=linha n=6 r=3 passo=3 dano=20 v=espada_luz
Roda de Espadas | Um círculo de cortes em volta de você | giro | 4 | corte n=8 jeito=estrela dano=12; onda r=5 dano=10
Guarda das Espadas | Espadas giram e seguram os golpes | abre | 10 | escudo t=120 q=60 v=escudo_luz; orbita m=lanca_luz n=6 r=3 t=120 dano=12
Espada do Juízo Final | A maior espada do céu parte o chão ao meio | ceu | 18 | vis v=selo_anjo esc=7 t=60; @14 cai m=espada_luz esc=2.6 r=9 dano=62; @20 onda r=14 dano=20 joga=2; @20 cratera r=6
"""),
"Leão Celeste": ("leao", """
Rugido do Leão | A cabeça do leão avança rugindo | palma | 4 | lanca m=leao_luz n=1 esc=1.4 dano=24 raio=3 fura=1 vel=1.1 joga=1.6
Mordida Dourada | O leão fecha a boca em cima do alvo | puxa | 4 | vis v=leao_luz esc=2 t=14 em=alvo; @5 pilar padrao=um dano=28
Salto do Leão | Você salta e cai com o peso do leão | salto | 6 | salto alt=1.1 f=1.2; @14 queda r=6 dano=30
Garra Celeste | Três garras de luz rasgam para a frente | passo | 2.5 | corte n=3 jeito=paralelo dano=12 esc=1.9
Juba de Fogo Branco | Fogo branco em volta de você | abre | 9 | dom e=strength s=12 a=1; orbita m=pena n=8 r=2.4 t=200 dano=7; onda r=6 dano=12
Rei da Colina | Ninguém fica de pé perto de você | chao | 9 | onda r=9 dano=18 joga=1.6 cima=.6; prende r=9 t=40 dano=0; cratera r=3
Caçada | Aparece nas costas de até cinco inimigos | passo | 8 | passo para=varios n=5 dano=18
Coração de Leão | Cura, força e coragem | prece | 16 | cura q=14; dom e=resistance s=12 a=1; dom e=strength s=12 a=1
Alcateia de Rugidos | Cinco rugidos em todas as direções | abre | 9 | lanca m=leao_luz n=5 leque=5 dano=15 raio=2.4 fura=1 joga=1.2
Leão do Firmamento | O leão do tamanho de uma casa desce rugindo | ceu | 18 | vis v=leao_luz esc=7 t=34 em=alvo; @8 pilar padrao=um dano=48 r=7; @10 onda r=12 dano=24 joga=2.2; @10 cratera r=5
"""),
"Asas e Céu": ("asas", """
Abrir as Asas | Asas de verdade por 20 segundos: pule no ar para voar | abre | 24 | asas t=400
Batida de Asas | Uma ventania de penas empurra todo mundo | abre | 4 | onda r=8 dano=10 joga=2.4 cima=.7; lanca m=pena n=7 leque=1.4 dano=6
Voo Rasante | Avança voando e corta por onde passa | passo | 4 | investida f=5 t=10 dano=18 cima=.25
Ascensão | Sobe num pilar de luz | salto | 5 | salto alt=1.7 f=0; pilar padrao=eu dano=14 r=3; dom e=slow_falling s=6 a=0
Mergulho do Anjo | Sobe e despenca em cima do alvo | salto | 7 | salto alt=1.3 f=.8; @16 queda r=7 dano=34; @18 cratera r=3
Passo de Luz | Vira luz e aparece onde você olha | giro | 2 | passo para=mira dano=10
Vento do Paraíso | Um tufão branco leva os inimigos | giro | 8 | vortice r=7 t=50 dano=5 v=tornado_anjo; @50 ergue r=7 alt=1.2 dano=16
Queda de Ícaro | Levanta todos e derruba de uma vez | ceu | 7 | ergue r=8 alt=1.5 dano=30
Nuvem Serena | Você e quem está perto caem devagar e se curam | prece | 12 | zona em=eu r=7 t=120 cura=1; dom e=slow_falling s=10 a=0; dom e=regeneration s=8 a=1
Céu Aberto | O céu se abre: lanças, penas e luz por toda parte | ceu | 18 | vis v=portao esc=1.6 t=90 em=alvo; chuva m=pena n=30 r=9 dano=10; @10 chuva m=lanca_luz n=18 r=8 dano=16; @30 raio n=6 r=10 dano=20
"""),
"Graça e Escudos": ("escudo", """
Escudo do Leão | Quatro escudos giram e seguram quase tudo | abre | 10 | escudo t=140 q=80 v=escudo_luz
Mãos que Curam | Cura você e os aliados perto | prece | 9 | cura q=10 r=8
Graça Maior | Cura tudo, até membro cortado | prece | 30 | cura q=40 r=6 membro=1; vis v=coluna_luz_anjo esc=2 t=30
Muralha Dourada | Um muro de escudos na sua frente | chao | 9 | muro t=120 v=escudo_luz
Devolver | Por 4 segundos, o dano volta para quem bateu | prece | 11 | escudo t=80 q=70 devolve=1 v=escudo_luz
Santuário | Um chão sagrado: cura os seus e fere Onis | chao | 16 | vis v=selo_anjo esc=5 t=180; zona em=eu r=8 t=180 cura=1 dano=5
Purificar | Tira veneno, fogo e maldição | prece | 8 | limpa; cura q=6; onda r=5 dano=8
Véu de Luz | Fica intocável por um instante | giro | 9 | intocavel t=40; cega r=7 t=40
Troca de Dor | Rouba a vida de quem está perto | puxa | 9 | rouba r=7 dano=14
Redenção | Cúpula de luz: nada entra por 6 segundos | abre | 26 | vis v=cupula_petalas_anjo esc=1.4 t=120; intocavel t=120; zona em=eu r=6 t=120 dano=8 cura=2; cura q=10
"""),
"Julgamento": ("balanca", """
Sentença | Marca o alvo; a luz cai dele mesmo que corra | palma | 4 | marca r=4 espera=20 dano=28
Balança | Quanto mais ferido o inimigo, mais forte o golpe | palma | 5 | executa dano=20 pct=.4; vis v=selo_anjo esc=1.6 t=24 em=alvo
Raio Divino | Um raio branco, direto do céu | ceu | 3 | raio n=1 dano=26
Tribunal | Raios em todos os inimigos à volta | ceu | 9 | vis v=selo_anjo esc=6 t=40; raio n=8 r=14 dano=18
Peso da Culpa | Esmaga no chão e não deixa levantar | chao | 7 | prende r=6 t=60 dano=10; @8 pilar padrao=todos n=6 dano=12
Coluna da Verdade | Um pilar de luz onde você olha | ceu | 4 | pilar padrao=um dano=30 r=4 cima=.9
Quatro Ventos | Pilares em cruz que se afastam | chao | 7 | pilar padrao=cruz n=12 r=2.6 dano=18
Execução Sagrada | Aparece atrás e termina a luta | passo | 8 | passo para=costas dano=10; @8 executa dano=34 pct=.5
Sete Pecados Perdoados | Sete marcas explodem em ordem | palma | 12 | marca r=3 espera=14 dano=14 n=7
Dia do Juízo | Tudo na área é julgado três vezes | ceu | 20 | vis v=selo_anjo esc=9 t=80; @8 pilar padrao=todos n=10 dano=18; @24 raio n=10 r=16 dano=22; @44 cai m=espada_luz esc=2 r=8 dano=40; @50 cratera r=5
"""),
"Sinos e Trombetas": ("sino", """
Badalada | O sino toca: todos em volta ficam tontos | ceu | 5 | vis v=sino esc=1 t=40 em=alvo; @8 onda r=7 dano=18 joga=.6 em=alvo; cega r=7 t=60
Primeira Trombeta | Um cone de som que arrasta o chão | palma | 4 | vis v=trombeta esc=1.4 t=20 em=frente; feixe t=10 alc=12 dano=4 larg=2.4; empurra r=10 f=2.4
Segunda Trombeta | Fogo branco cai do céu | ceu | 8 | vis v=trombeta esc=1.4 t=20 em=frente; chuva m=lanca_luz n=14 r=6 dano=13
Terceira Trombeta | O ar gira e prende os inimigos | giro | 9 | vis v=trombeta esc=1.4 t=20 em=frente; vortice r=8 t=50 dano=5 v=tornado_anjo
Canto do Coro | Cada nota fere um pouco mais | prece | 8 | onda r=4 dano=8; @8 onda r=6 dano=10; @16 onda r=8 dano=12; @24 onda r=10 dano=16 joga=1.2
Silêncio Sagrado | Ninguém por perto usa poder por 5 segundos | prece | 14 | sela r=10 t=100; onda r=10 dano=6
Eco | O golpe se repete três vezes no mesmo lugar | palma | 6 | pilar padrao=um dano=14; @10 pilar padrao=um dano=14; @20 pilar padrao=um dano=18
Sino de Guarda | Um sino cobre você e devolve os golpes | abre | 13 | vis v=sino esc=1.3 t=70 em=eu; escudo t=70 q=90 devolve=1
Marcha do Coro | Velocidade e força para você e aliados | prece | 15 | dom e=speed s=14 a=1 r=10; dom e=strength s=14 a=0 r=10; cura q=5 r=10
Sétima Trombeta | O último toque: o mundo treme | abre | 20 | vis v=trombeta esc=4 t=40 em=frente; feixe t=24 alc=20 dano=7 larg=3.4; @24 onda r=16 dano=30 joga=2.6; @24 cratera r=6
"""),
"Correntes e Selos": ("selo", """
Corrente de Luz | A luz pula de um inimigo para outro | palma | 4 | corrente n=6 dano=14
Algemas Douradas | Prende o alvo por 4 segundos | puxa | 6 | prende r=2 t=80 dano=8 v=orbita_anjo
Selo Explosivo | Um selo no chão; quem pisa voa | chao | 6 | vis v=selo_anjo esc=3 t=40 em=alvo; @26 pilar padrao=um dano=28 r=5 cima=1.1
Puxão do Céu | Arranca os inimigos até você | puxa | 5 | puxa r=14 t=10 dano=8; @12 onda r=4 dano=16
Selo Triplo | Três selos, três explosões | chao | 9 | pilar padrao=anel n=3 r=4 dano=18 v=coluna_luz_anjo; @14 pilar padrao=um dano=26
Cárcere de Cristal | Congela em luz e depois quebra | chao | 9 | prende r=4 t=50 dano=4 v=escudo_luz; @50 onda r=5 dano=26 em=alvo
Elo | O dano em um passa para todos perto | palma | 8 | corrente n=10 dano=9; @10 corrente n=10 dano=9
Trocar de Lugar | Você e o alvo trocam de lugar | giro | 5 | troca dano=12; onda r=4 dano=12
Selo do Silêncio | Tranca os poderes e a força de quem você olha | palma | 12 | sela r=3 t=140; prende r=2 t=40 dano=10
Grande Selo | O selo cobre o campo e prende tudo | chao | 18 | vis v=selo_anjo esc=10 t=100; prende r=13 t=80 dano=6; @40 pilar padrao=todos n=12 dano=24; @78 onda r=13 dano=30 joga=1.6
"""),
"Supremas": ("sol", """
Portão do Paraíso | O portão abre e a luz varre tudo à frente | abre | 20 | vis v=portao esc=1.3 t=80 em=frente; @14 feixe t=40 alc=26 dano=8 larg=4; @40 lanca m=leao_luz n=1 esc=2.4 dano=34 raio=4 fura=1
Arcanjo | Asas, força, escudo e velocidade por 25 segundos | abre | 45 | asas t=500; dom e=strength s=25 a=2; dom e=speed s=25 a=1; dom e=resistance s=25 a=1; onda r=8 dano=20 joga=1.4
Estrela da Manhã | Uma estrela nasce na mão e explode | ceu | 18 | vis v=orbita_anjo esc=3 t=40 em=alvo; puxa r=14 t=24 dano=4 em=alvo; @28 cratera r=7; @28 onda r=13 dano=50 joga=2 em=alvo
Mil Espadas | Uma chuva de espadas gigantes | ceu | 22 | pilar padrao=anel n=6 r=4 dano=18 v=espada_luz; @10 pilar padrao=anel n=9 r=8 dano=20 v=espada_luz; @22 pilar padrao=um dano=40 v=espada_luz; @26 cratera r=4
Luz que Cega | Um clarão branco apaga a luta | abre | 16 | cega r=16 t=120; onda r=14 dano=22; intocavel t=30
Coração do Sol | O sol em volta de você queima quem chega | prece | 22 | zona em=eu r=9 t=160 dano=8 segue=1; orbita m=lanca_luz n=10 r=5 t=160 dano=12; dom e=fire_resistance s=12 a=0
Ressurreição | Se cair nos próximos 30 segundos, você levanta | prece | 90 | renasce t=600; cura q=20 membro=1
Última Luz | Um feixe que fura montanha | palma | 20 | feixe t=36 alc=40 dano=9 larg=3.4 fura=1
Dança do Serafim | Corta doze inimigos num piscar | passo | 20 | passo para=varios n=12 dano=24; @30 corte n=10 jeito=estrela dano=18
Apocalipse Branco | Tudo ao mesmo tempo: o poder final | ceu | 60 | vis v=selo_anjo esc=14 t=140; vis v=portao esc=2 t=130 em=frente; intocavel t=120; @10 chuva m=lanca_luz n=30 r=12 dano=14; @30 pilar padrao=anel n=8 r=8 dano=24 v=espada_luz; @55 raio n=12 r=18 dano=26; @85 cai m=espada_luz esc=3.4 r=12 dano=80; @92 onda r=18 dano=40 joga=3; @92 cratera r=8
"""),
}
VEU = {
"Fitas": ("fita", """
Fita Cortante | Uma fita de véu que corta e segue | lanca | 1 | lanca m=fita n=1 dano=14 curva=.4 esc=1.3
Cinco Fitas | Cinco fitas ondulam até os inimigos | lanca | 2.5 | lanca m=fita n=5 dano=10 leque=.8 curva=.3
Laço | Enlaça o alvo e puxa para você | puxa | 3.5 | puxa r=16 t=10 dano=8 um=1; @11 corte n=2 jeito=x dano=12
Fitas Dançantes | Fitas giram em volta e cortam | giro | 7 | orbita m=fita n=8 r=3.2 t=160 dano=8
Novelo | As fitas enrolam o alvo e apertam | puxa | 6 | prende r=2.5 t=60 dano=6 v=casulo_veu; @30 marca r=3 espera=20 dano=20
Serpentina | Fitas em espiral atravessam tudo | giro | 5 | espiral m=fita n=18 r=6 dano=8
Fio Vermelho | Liga os inimigos: o corte passa por todos | palma | 5 | corrente n=7 dano=13
Rede de Fitas | Uma teia de pano no chão | chao | 9 | zona em=alvo r=6 t=120 dano=5 lento=2 v=selo_veu
Fita de Resgate | Puxa você até onde está olhando | passo | 2 | passo para=mira dano=8; lanca m=fita n=3 leque=.6 dano=8
Mil Fitas | Sessenta fitas de uma vez | abre | 14 | espiral m=fita n=50 r=12 dano=10; @10 vortice r=8 t=30 dano=5
"""),
"Agulhas e Costura": ("agulha", """
Agulhada | Uma agulha fina e muito rápida | lanca | .8 | lanca m=agulha n=1 dano=15 vel=2.4
Leque de Agulhas | Onze agulhas em leque | lanca | 2.5 | lanca m=agulha n=11 leque=1 dano=7 vel=1.9
Ponto Cruz | Agulhas cruzam o alvo dos quatro lados | puxa | 4 | lanca m=agulha n=8 de=alvo dano=9; @8 corte n=2 jeito=x dano=12
Costurar o Chão | Prende os pés dos inimigos | chao | 7 | prende r=6 t=70 dano=8
Chuva de Agulhas | Agulhas caem sem parar | ceu | 5 | chuva m=agulha n=32 r=5 dano=7
Alinhavo | Fura em linha reta e costura quem encontrar | passo | 4 | investida f=4 t=8 dano=16; @8 corrente n=5 dano=10
Arremate | Puxa o fio e fecha todos os cortes | puxa | 7 | marca r=5 espera=10 dano=22 n=3
Alfineteira | Agulhas saem de você para todo lado | abre | 6 | espiral m=agulha n=26 r=8 dano=9
Remendar | Costura as próprias feridas | prece | 12 | cura q=14 membro=1; limpa
Agulha do Destino | Uma agulha enorme crava do céu | ceu | 14 | cai m=agulha esc=5 r=6 dano=46; @8 cratera r=4; @8 prende r=6 t=50 dano=4
"""),
"Cortinas": ("cortina", """
Cortina de Aço | Um pano grosso segura a frente | chao | 7 | muro t=120 v=cortina
Fecham-se as Cortinas | Duas cortinas esmagam o alvo no meio | palma | 6 | vis v=cortina esc=.8 t=26 em=alvo; @6 pilar padrao=um dano=28 r=4
Atrás do Pano | Some atrás da cortina e reaparece nas costas | giro | 5 | intocavel t=20; passo para=costas dano=18
Bastidores | Quatro cortinas cercam a luta | chao | 11 | pilar padrao=anel n=4 r=6 dano=10 v=cortina; prende r=6 t=50 dano=5
Queda do Pano | O teto do teatro cai em cima deles | ceu | 9 | cai m=cortina esc=1.6 r=7 dano=34; @8 cratera r=3
Vendaval de Pano | As cortinas batem e empurram todo mundo | abre | 5 | onda r=9 dano=12 joga=2.2 cima=.6
Sombra do Camarim | Os inimigos não enxergam nada | abre | 9 | cega r=10 t=100; zona em=eu r=8 t=80 dano=4 lento=1
Cortina Cortante | A cortina avança como lâmina | passo | 6 | corte n=3 jeito=paralelo dano=16 solto=1 esc=2.2
Abrigo | Panos macios protegem e curam | prece | 13 | escudo t=120 q=70 v=cupula_petalas_veu; zona em=eu r=5 t=120 cura=1
Último Ato | O palco inteiro fecha e explode | ceu | 20 | vis v=selo_veu esc=8 t=80; pilar padrao=anel n=6 r=8 dano=14 v=cortina; @20 puxa r=14 t=16 dano=4; @40 onda r=13 dano=44 joga=2; @40 cratera r=5
"""),
"Chicote": ("chicote", """
Chicotada | O véu estala a cinco blocos | palma | 1 | chicote alc=8 abre=20 dano=16
Meia-Lua de Seda | O véu varre a frente inteira | giro | 2.5 | chicote alc=8 abre=150 dano=18
Redemoinho de Seda | O véu gira em volta de você três vezes | giro | 5 | chicote alc=8 abre=360 n=3 dano=12
Estalo Duplo | Vai e volta | palma | 3 | chicote alc=9 abre=80 dano=14; @7 chicote alc=9 abre=-80 dano=16
Gancho | Fisga e arranca o inimigo do chão | puxa | 4 | puxa r=18 t=8 dano=10 um=1; @10 ergue r=4 alt=1.1 dano=14
Rasteira de Pano | Derruba todo mundo à frente | chao | 4 | chicote alc=8 abre=120 dano=12; prende r=7 t=30 dano=0
Flor de Cortes | Nove cortes em volta do alvo | giro | 6 | corte n=9 jeito=estrela dano=11 em=alvo
Serpente de Seda | O chicote procura o próximo sozinho | lanca | 5 | corrente n=8 dano=12; lanca m=fita n=2 dano=10 curva=.5
Ponta Partida | O estalo quebra o chão | chao | 7 | chicote alc=12 abre=30 dano=26; @3 pilar padrao=linha n=5 r=2.2 dano=14; @4 cratera r=2
Mil Estalos | Ninguém vê o véu, só os cortes | abre | 15 | chicote alc=10 abre=200 n=10 dano=8 passo=3; @32 corte n=6 jeito=estrela dano=20
"""),
"Leques e Vento": ("leque", """
Leque de Seda | Um leque enorme vai e volta | lanca | 3 | lanca m=leque_veu n=1 dano=18 raio=2.4 fura=1 fim=volta
Brisa | Empurra com vento e pano | palma | 2 | empurra r=9 f=2.2; feixe t=6 alc=9 dano=4 larg=2
Dois Leques | Um de cada lado, e os dois se cruzam | giro | 4 | lanca m=leque_veu n=2 leque=1 curva=.3 dano=15 raio=2 fura=1
Tufão de Véu | Um tufão colorido puxa e corta | giro | 8 | vortice r=8 t=60 dano=5 v=tornado_veu; @60 ergue r=8 alt=1.2 dano=14
Lâmina de Vento | Três cortes de ar e pano | passo | 3 | corte n=3 jeito=leque dano=13 solto=1 esc=2
Leque Escudo | O leque abre e segura os golpes | abre | 9 | escudo t=100 q=80 devolve=1 v=leque_veu
Sopro que Ergue | Todos sobem, e o vento solta | ceu | 6 | ergue r=7 alt=1.3 dano=22
Voo da Seda | O vento leva você para longe | salto | 3 | salto alt=1 f=2.2; dom e=slow_falling s=4 a=0; onda r=4 dano=10
Chuva de Leques | Leques caem girando | ceu | 9 | chuva m=leque_veu n=10 r=7 dano=15 passo=3
Monção | Vento, pano e chuva de fitas em tudo | abre | 18 | vortice r=12 t=80 dano=6 v=tornado_veu; chuva m=fita n=40 r=10 dano=9; @80 onda r=14 dano=30 joga=2.6
"""),
"Dança": ("danca", """
Primeiro Passo | Desliza cortando | passo | 1.5 | investida f=2.6 t=6 dano=14
Pirueta | Gira com o véu aberto | giro | 2.5 | chicote alc=6 abre=360 dano=14; intocavel t=8
Valsa | Três passos, três cortes | giro | 5 | investida f=1.8 t=5 dano=10; @8 investida f=1.8 t=5 dano=10; @16 chicote alc=7 abre=360 dano=18
Passo Leve | Mais rápido e mais difícil de acertar | giro | 14 | dom e=speed s=12 a=2; dom e=jump_boost s=12 a=1; esquiva t=240 q=45
Dança da Chuva | Dança e a chuva de pano vem junto | ceu | 9 | orbita m=fita n=6 r=3 t=100 dano=6; chuva m=fita n=24 r=6 dano=8 segue=1
Par de Dança | Gruda no alvo e gira com ele | passo | 7 | passo para=costas dano=8; @4 chicote alc=5 abre=360 n=4 dano=9; @18 ergue r=4 alt=1 dano=12
Salto do Cisne | Sobe leve e cai pesado | salto | 6 | salto alt=1.2 f=.9; @15 queda r=6 dano=28
Contratempo | O inimigo fica lento e você não | prece | 11 | lento r=10 t=90; dom e=speed s=5 a=1; dom e=haste s=5 a=2
Roda de Véus | Um círculo de dança que cura você | prece | 12 | zona em=eu r=6 t=100 dano=6 cura=1 segue=1; orbita m=fita n=8 r=5 t=100 dano=6
Dança Final | Doze passos, doze inimigos | passo | 20 | passo para=varios n=12 dano=22; @30 chicote alc=10 abre=360 n=3 dano=16
"""),
"Casulos e Amarras": ("casulo", """
Casulo | Prende o alvo dentro do véu | puxa | 5 | prende r=2 t=80 dano=8 v=casulo_veu
Casulo Explosivo | O casulo incha e estoura | puxa | 7 | prende r=2 t=40 dano=4 v=casulo_veu; @38 onda r=6 dano=30 joga=1.6 em=alvo; @38 cratera r=2
Mão de Pano | Uma mão gigante agarra e aperta | chao | 7 | vis v=mao_gigante_veu esc=1.4 t=44 em=alvo; prende r=3 t=40 dano=6; @30 pilar padrao=um dano=22
Forca | Ergue pelo pescoço e solta | puxa | 7 | ergue r=3 alt=1.7 dano=28; prende r=3 t=30 dano=4
Cova de Seda | O chão vira pano e engole | chao | 10 | zona em=alvo r=6 t=100 dano=6 lento=3 puxa=1 v=selo_veu
Borboleta Nova | Entra no casulo e sai curado | prece | 18 | vis v=casulo_veu esc=1.2 t=50 em=eu; intocavel t=50; cura q=18 membro=1; @50 onda r=7 dano=22 joga=1.4
Teia | Amarra todos os que estão perto uns nos outros | chao | 9 | corrente n=10 dano=8; prende r=9 t=50 dano=4
Sudário | Rouba a força do alvo | palma | 10 | sela r=3 t=100; rouba r=4 dano=18
Pinhata | Sobe todo mundo em casulos e bate | ceu | 11 | ergue r=9 alt=1.4 dano=18; @12 chicote alc=12 abre=360 dano=18
Mil Casulos | Todos viram casulo; todos estouram | chao | 20 | prende r=14 t=60 dano=4 v=casulo_veu; @58 pilar padrao=todos n=14 dano=38 v=flor_gigante_veu
"""),
"Máscaras e Ilusão": ("mascara", """
Duplo | Deixa um reflexo que atrai e explode | giro | 7 | reflexo t=50 dano=22; passo para=tras dano=0
Máscara do Medo | A máscara encara e todos travam | palma | 8 | vis v=mascara esc=3 t=40 em=alvo; prende r=6 t=50 dano=8; cega r=6 t=60
Troca de Máscara | Troca de lugar com o alvo | giro | 5 | troca dano=14; cega r=4 t=40
Miragem | Seis reflexos atacam por você | abre | 10 | reflexo t=30 dano=12 n=6
Rosto Vazio | Ninguém consegue usar poder | palma | 13 | vis v=mascara esc=2 t=40 em=eu; sela r=9 t=90
Sumir no Véu | Fica invisível por 8 segundos | giro | 16 | dom e=invisibility s=8 a=0; esquiva t=160 q=35; dom e=speed s=8 a=1
Riso | Uma onda que confunde | abre | 6 | onda r=8 dano=14; cega r=8 t=80; lento r=8 t=60
Espelho | Devolve o próximo golpe em dobro | prece | 9 | escudo t=60 q=100 devolve=2 v=mascara
Teatro de Sombras | Máscaras giram e cortam | abre | 11 | orbita m=mascara n=5 r=4 t=140 dano=12
A Última Máscara | O rosto gigante desce sobre o campo | ceu | 20 | vis v=mascara esc=9 t=70 em=alvo; prende r=12 t=60 dano=5; cega r=12 t=80; @44 pilar padrao=um dano=50 r=9; @46 cratera r=5
"""),
"Dragão de Pano": ("dragao", """
Dragão de Véu | Um dragão de pano atravessa tudo | lanca | 5 | lanca m=dragao_veu n=1 dano=28 raio=2.6 fura=1 vel=1.1 curva=.12
Mordida de Seda | Sai do chão e morde o alvo | chao | 5 | lanca m=dragao_veu n=1 de=baixo dano=26 raio=2.4; @6 ergue r=4 alt=1 dano=10
Dragões Gêmeos | Dois dragões se trançam | palma | 8 | lanca m=dragao_veu n=2 leque=.9 curva=.2 dano=22 raio=2.2 fura=1
Cauda | O dragão varre com a cauda | giro | 5 | chicote alc=12 abre=180 dano=24
Bafo de Seda | Um sopro comprido de pano e luz | palma | 7 | feixe t=26 alc=18 dano=6 larg=2.6
Espiral do Dragão | O dragão sobe em volta do alvo | ceu | 9 | vortice r=6 t=40 dano=6 v=tornado_veu; @40 lanca m=dragao_veu n=1 de=ceu dano=34 raio=3
Montar o Vento | O dragão leva você | passo | 6 | investida f=5.4 t=11 dano=20 cima=.3; lanca m=dragao_veu n=1 dano=14 fura=1 vel=1.6
Escamas de Seda | Por 10 segundos o pano é armadura | prece | 16 | dom e=resistance s=10 a=2; escudo t=200 q=40 v=orbita_veu
Ninho do Dragão | Três dragões caem do céu | ceu | 13 | lanca m=dragao_veu n=3 de=ceu dano=26 raio=3 passo=8; @14 cratera r=3
Rei de Seda | O maior dragão que o pano já fez | ceu | 22 | vis v=selo_veu esc=9 t=70; @10 lanca m=dragao_veu n=1 esc=3.4 de=ceu dano=60 raio=6 fura=1; @22 onda r=14 dano=34 joga=2.2 em=alvo; @22 cratera r=6
"""),
"Supremas": ("flor", """
Flor de Mil Véus | Uma flor gigante abre debaixo deles | chao | 16 | vis v=flor_gigante_veu esc=3 t=60 em=alvo; @8 onda r=10 dano=34 cima=1 em=alvo; @10 cratera r=4
Noiva do Céu | Véu, velocidade, força e cura por 25 segundos | abre | 45 | dom e=strength s=25 a=2; dom e=speed s=25 a=2; dom e=regeneration s=25 a=1; orbita m=fita n=10 r=3.4 t=500 dano=8; esquiva t=500 q=40
Estandartes | Seis estandartes: dentro deles você manda | chao | 24 | pilar padrao=anel n=6 r=9 dano=12 v=estandarte vt=200; zona em=eu r=9 t=200 dano=6 lento=1 cura=1
Mundo de Pano | Ondas de véu engolem o campo | abre | 20 | lanca m=onda_veu n=3 leque=1.2 dano=24 raio=5 fura=1 vel=.8 esc=.8; @14 onda r=14 dano=26 joga=2
Lua de Seda | Foices em lua giram pela área | giro | 16 | espiral m=foice_voa_veu n=16 r=10 dano=16; @12 corte n=6 jeito=estrela dano=18 esc=2.4
O Pano Cai | A noite inteira desce em cima deles | ceu | 24 | cai m=cortina esc=4 r=12 dano=54; cega r=14 t=80; @10 cratera r=6
Coração de Seda | Se cair nos próximos 30 segundos, o casulo te devolve | prece | 90 | renasce t=600; cura q=20 membro=1
Fio da Vida | Rouba a vida de todos à volta | puxa | 20 | rouba r=13 dano=24; prende r=13 t=40 dano=2
Rasgar o Mundo | Um corte que abre o ar | passo | 20 | corte n=1 jeito=frente dano=60 solto=1 esc=7 v=fenda_veu; @4 pilar padrao=linha n=12 r=2.4 dano=22; @6 cratera r=5
Baile do Fim | Tudo ao mesmo tempo: o poder final | giro | 60 | vis v=selo_veu esc=14 t=140; intocavel t=120; orbita m=fita n=12 r=5 t=120 dano=10; @10 vortice r=14 t=50 dano=6 v=tornado_veu; @30 lanca m=dragao_veu n=4 leque=6.2 dano=26 raio=3 fura=1; @60 prende r=16 t=40 dano=4 v=casulo_veu; @92 pilar padrao=todos n=14 dano=50 v=flor_gigante_veu; @94 onda r=18 dano=44 joga=3; @94 cratera r=8
"""),
}
# raça Oni: nome | descrição | gesto do corpo:tique da batida | recarga | passos
ONI = {
"Arte do Sangue": ("gota", """
Lança de Sangue | Três lanças de sangue duro que caçam o alvo | conjurar:9 | 2 | lanca m=lanca_oni n=3 dano=13 leque=.35 curva=.3 passo=2
Fios Cortantes | Fios de sangue varrem a frente três vezes | k_gira:8 | 3 | chicote alc=10 abre=160 n=3 dano=13
Chuva Vermelha | Agulhas de sangue caem no alvo | apontar:6 | 5 | chuva m=agulha_oni n=28 r=5 dano=10 ; onda em=alvo r=5 dano=12
Coração Explosivo | O sangue ferve e estoura em volta | bater:9 | 7 | onda r=9 dano=26 joga=1.2 ; cratera r=3
"""),
"Corpo de Oni": ("garra", """
Garras | Três rasgos de uma vez | k_voltax:5 | 1.5 | corte n=3 jeito=paralelo dano=12 esc=1.6
Bote | Some e aparece nas costas do alvo | surgir:4 | 4 | passo para=costas dano=18 ; @4 corte n=2 jeito=x dano=12 em=alvo
Devorar | Puxa a vida de quem está perto para você | conjurar:9 | 8 | puxa r=8 t=10 dano=4 ; @10 rouba r=7 dano=16 ; cura q=10
Carne Nova | Refaz o corpo inteiro na hora e endurece a pele | respira:12 | 25 | cura q=40 membro=1 ; limpa ; dom e=resistance s=10 a=2
"""),
"Pesadelo": ("olho", """
Mãos do Inferno | Mãos gigantes saem do chão em volta do alvo | bater:9 | 8 | pilar padrao=anel n=6 r=4 dano=20 v=mao_gigante_oni vt=30 ; ergue r=5 alt=.9 dano=10 em=alvo
Olhar do Medo | Quem está perto perde a visão e as forças | rugido:12 | 10 | cega r=10 t=90 ; lento r=10 t=90 ; onda r=10 dano=8
Vórtice Rubro | Um furacão de sangue prende e tritura | k_rodopio:8 | 12 | vortice r=8 t=60 dano=6 v=tornado_oni ; @58 onda em=alvo r=7 dano=22
Lua de Sangue | A noite fica vermelha e o chão devolve tudo | selo:22 | 24 | vis v=selo_oni esc=9 t=90 ; chuva m=lanca_oni n=36 r=10 dano=14 ; @20 pilar padrao=todos n=10 r=3 dano=26 v=tentaculo_oni ; @34 onda r=14 dano=34 joga=1.4 ; cratera r=5
""")}
FAMILIAS = {"lanca", "ceu", "chao", "palma", "abre", "giro", "passo", "puxa", "prece", "salto"}
def num(v):
    try: f = float(v); return int(f) if f == int(f) and "." not in v else f
    except ValueError: return v
def le(tabela, est):
    """-> [{id, cat, nome, desc, fam, cd, passos:[[tique, molde, {…}]], gesto}]"""
    o = []
    for cat, (simb, txt) in tabela.items():
        ls = [l for l in txt.strip().split("\n") if l.strip()]; assert len(ls) == 10, (cat, len(ls))
        for j, l in enumerate(ls):
            nome, desc, fam, cd, ps = [x.strip() for x in l.split("|")]; assert fam in FAMILIAS, (nome, fam); passos = []
            for s in ps.split(";"):
                t = s.split(); q = int(t.pop(0)[1:]) if t[0][0] == "@" else 0; passos.append([q, t[0], {a: num(b) for a, b in (x.split("=") for x in t[1:])}])
            i = len(o); o.append(dict(id=f"{est}{i}", cat=cat, simb=simb, j=j, nome=nome, desc=desc, fam=fam, cd=round(float(cd) * 20), passos=passos, gesto=f"{est}_p_{i}", i=i))
    assert len(o) == 100 and len({x["nome"] for x in o}) == 100 and len({str(x["passos"]) for x in o}) == 100; return o
def le_oni():
    o = []
    for cat, (simb, txt) in ONI.items():
        for j, l in enumerate(x for x in txt.strip().split("\n") if x.strip()):
            nome, desc, g, cd, ps = [x.strip() for x in l.split("|")]; passos = []; g, hit = g.split(":")
            for s in ps.split(";"): t = s.split(); q = int(t.pop(0)[1:]) if t[0][0] == "@" else 0; passos.append([q, t[0], {a: num(b) for a, b in (x.split("=") for x in t[1:])}])
            i = len(o); o.append(dict(id=f"on{i}", cat=cat, simb=simb, j=j, nome=nome, desc=desc, cd=round(float(cd) * 20), passos=passos, gesto=g, hit=int(hit), i=i))
    return o
def todos(): return {"anjo": le(ANJO, "an"), "veu": le(VEU, "ve")}
if __name__ == "__main__": t = todos(); print({k: len(v) for k, v in t.items()}, sorted({s[1] for v in t.values() for x in v for s in x["passos"]}), sorted({k for v in t.values() for x in v for s in x["passos"] for k in s[2]}))
