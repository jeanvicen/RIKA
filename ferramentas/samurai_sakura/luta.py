"""Os golpes: uma katana, doze respiracoes. Cada uma tem a sua sequencia de cortes; o saque e a volta para a bainha sao os mesmos."""
from animacoes import quadros, laco, T, L, M
from bainhas import BAINHA, saque
O = 'body head rightArm leftArm rightLeg leftLeg rightItem'.split()
def poses(**k): return k
# cada golpe: (como arma, como bate). A mao gira junto: a lamina atrasa ao armar e estala ao bater
G = {
 'desce': (poses(body=(-6, 48, 0), head=(0, -42, 0), rightArm=(-172, 20, 36), leftArm=(-120, 40, 0), rightLeg=(26, 0, 4), leftLeg=(-26, 0, -4), rightItem=(-34, 0, 0)), poses(body=(16, -46, 0), head=(-10, 40, 0), rightArm=(-44, -56, 0), leftArm=(-12, 0, -46), rightLeg=(-30, 0, 2), leftLeg=(30, 0, -4), rightItem=(26, 0, 0))),
 'volta': (poses(body=(6, -58, 0), head=(-4, 52, 0), rightArm=(-86, -72, 0), leftArm=(-40, 0, -20), rightLeg=(-26, 0, 4), leftLeg=(26, 0, -4), rightItem=(0, -30, 0)), poses(body=(8, 56, 0), head=(-6, -48, 0), rightArm=(-84, 64, 0), leftArm=(16, 0, -64), rightLeg=(26, 0, 4), leftLeg=(-28, 0, -4), rightItem=(10, 26, 0))),
 'sobe': ({'root@': (0, -2.4, 0), **poses(body=(32, -22, 0), head=(-26, 16, 0), rightArm=(36, -22, 22), leftArm=(10, 0, -30), rightLeg=(-48, 0, 4), leftLeg=(32, 0, -4), rightItem=(34, 0, 0))}, {'root@': (0, 4.6, 0), **poses(body=(-22, 16, 0), head=(8, -10, 0), rightArm=(-192, 14, 0), leftArm=(26, 0, -54), rightLeg=(26, 0, 0), leftLeg=(-46, 0, 0), rightItem=(-24, 0, 0))}),
 'racha': ({'root@': (0, 3.4, 0), **poses(body=(-22, 0, 0), head=(8, 0, 0), rightArm=(-198, -14, 0), leftArm=(-198, 20, 0), rightLeg=(28, 0, 0), leftLeg=(32, 0, 0), rightItem=(-36, 0, 0))}, {'root@': (0, -2.8, 0), **poses(body=(40, 0, 0), head=(-32, 0, 0), rightArm=(-28, -16, 0), leftArm=(-28, 24, 0), rightLeg=(-54, 0, 5), leftLeg=(40, 0, -5), rightItem=(22, 0, 0))}),
 'gira': ({'root': (0, 44, 0), 'root@': (0, -1.6, 0), **poses(body=(14, 0, 0), rightArm=(-92, 62, 0), leftArm=(-20, 0, -30), rightLeg=(-20, 0, 6), leftLeg=(20, 0, -6))}, {'root': (0, -300, 0), 'root@': (0, 1.6, 0), **poses(body=(12, 0, 0), rightArm=(-88, 24, 72), leftArm=(0, 0, -84), rightLeg=(-24, 0, 8), leftLeg=(28, 0, -8), rightItem=(0, 20, 0))}),
 'fura': (poses(body=(2, 64, 0), head=(0, -58, 0), rightArm=(-20, 60, 40), leftArm=(-86, 30, 0), rightLeg=(12, 0, 0), leftLeg=(-8, 0, 0), rightItem=(20, 0, 0)), poses(body=(18, -40, 0), head=(-14, 38, 0), rightArm=(-93, -34, 0), leftArm=(34, 0, -36), rightLeg=(-54, 0, 0), leftLeg=(48, 0, 0), rightItem=(20, 0, 0))),
 'rente': ({'root@': (0, -3.6, 0), **poses(body=(24, 54, 0), head=(-18, -46, 0), rightArm=(-52, 64, 32), leftArm=(-60, 30, 0), rightLeg=(-56, 0, 8), leftLeg=(42, 0, -8), rightItem=(0, 24, 0))}, {'root@': (0, -4.6, 0), **poses(body=(28, -56, 0), head=(-22, 48, 0), rightArm=(-48, -64, 0), leftArm=(24, 0, -54), rightLeg=(-60, 0, 8), leftLeg=(48, 0, -8), rightItem=(0, -24, 0))}),
 'ergue': (poses(body=(20, -54, 0), head=(-12, 46, 0), rightArm=(-28, -62, 0), leftArm=(-30, 0, -20), rightLeg=(-34, 0, 4), leftLeg=(30, 0, -4), rightItem=(28, 0, 0)), poses(body=(-12, 50, 0), head=(6, -42, 0), rightArm=(-146, 50, 22), leftArm=(22, 0, -58), rightLeg=(24, 0, 4), leftLeg=(-26, 0, -4), rightItem=(-20, 0, 0))),
 'martelo': ({'root@': (0, 9, 0), **poses(body=(-28, 0, 0), head=(12, 0, 0), rightArm=(-206, -14, 0), leftArm=(-206, 20, 0), rightLeg=(-50, 0, 4), leftLeg=(38, 0, -4), rightItem=(-46, 0, 0))}, {'root@': (0, -5.4, 0), **poses(body=(52, 0, 0), head=(-40, 0, 0), rightArm=(-34, -16, 0), leftArm=(-34, 24, 0), rightLeg=(-72, 0, 6), leftLeg=(44, 0, -6), rightItem=(26, 0, 0))}),
 'mortal': ({'root': (0, 0, 0), 'root@': (0, 4, 0), **poses(body=(-12, 0, 0), rightArm=(-184, 0, 0), leftArm=(-184, 14, 0), rightLeg=(-50, 0, 0), leftLeg=(-40, 0, 0), rightItem=(-30, 0, 0))}, {'root': (360, 0, 0), 'root@': (0, -3.2, 0), **poses(body=(40, 0, 0), head=(-30, 0, 0), rightArm=(-32, -14, 0), leftArm=(-32, 22, 0), rightLeg=(-58, 0, 5), leftLeg=(42, 0, -5), rightItem=(20, 0, 0))}),
 'moinho': (poses(body=(4, 30, 0), head=(-2, -28, 0), rightArm=(-104, 20, 30), leftArm=(-70, 0, -10), rightLeg=(-18, 0, 5), leftLeg=(18, 0, -5)), poses(body=(8, -30, 0), head=(-4, 28, 0), rightArm=(-92, -26, 0), leftArm=(10, 0, -50), rightLeg=(-28, 0, 5), leftLeg=(26, 0, -5), rightItem=(-720, 0, 0))),
 'cruza': (poses(body=(-8, -54, 0), head=(2, 48, 0), rightArm=(-158, -64, 0), leftArm=(-96, 34, 0), rightLeg=(-24, 0, 4), leftLeg=(26, 0, -4), rightItem=(-34, -14, 0)), poses(body=(18, 48, 0), head=(-12, -42, 0), rightArm=(-46, 58, 18), leftArm=(18, 0, -56), rightLeg=(30, 0, 4), leftLeg=(-34, 0, -4), rightItem=(24, 0, 0))),
 'espiral': ({'root': (0, 40, 0), 'root@': (0, -4.4, 0), **poses(body=(30, 0, 0), rightArm=(-30, 40, 20), leftArm=(-20, 0, -24), rightLeg=(-52, 0, 6), leftLeg=(36, 0, -6), rightItem=(30, 0, 0))}, {'root': (0, -330, 0), 'root@': (0, 10, 0), **poses(body=(-14, 0, 0), rightArm=(-176, 0, 24), leftArm=(-30, 0, -96), rightLeg=(-64, 0, 4), leftLeg=(14, 0, -6), rightItem=(-10, 0, 0))}),
 'rodopio': ({'root': (0, 40, 0), 'root@': (0, -5, 0), **poses(body=(26, 0, 0), rightArm=(-40, 60, 0), leftArm=(-40, 0, -30), rightLeg=(-66, 0, 8), leftLeg=(30, 0, -8))}, {'root': (0, -310, 0), 'root@': (0, -6.4, 0), **poses(body=(34, 0, 0), rightArm=(-50, 0, 78), leftArm=(-24, 0, -80), rightLeg=(-80, 0, 10), leftLeg=(18, 0, -34), rightItem=(0, 24, 0))}),
 'recua': ({'root': (0, 0, 0), 'root@': (0, -3, 0), **poses(body=(28, -20, 0), rightArm=(20, -30, 10), leftArm=(-50, 20, 0), rightLeg=(-44, 0, 4), leftLeg=(34, 0, -4), rightItem=(30, 0, 0))}, {'root': (-360, 0, 0), 'root@': (0, 9, 0), **poses(body=(-18, 0, 0), rightArm=(-196, 10, 0), leftArm=(-60, 0, -60), rightLeg=(-58, 0, 0), leftLeg=(-40, 0, 0), rightItem=(-26, 0, 0))}),
 'roda': ({'root': (0, 0, 18), 'root@': (0, 0, 0), **poses(body=(6, 20, 0), rightArm=(-150, 20, 30), leftArm=(-120, 0, -30), rightLeg=(-10, 0, 10), leftLeg=(10, 0, -10))}, {'root': (0, 0, -330), 'root@': (0, 6, 0), **poses(body=(10, -16, 0), rightArm=(-130, -20, 40), leftArm=(-120, 0, -50), rightLeg=(-10, 0, 34), leftLeg=(10, 0, -34), rightItem=(10, 0, 0))}),
 'crava': ({'root@': (0, 8, 0), **poses(body=(-20, 0, 0), head=(16, 0, 0), rightArm=(-168, -22, 0), leftArm=(-168, 24, 0), rightLeg=(-70, 0, 6), leftLeg=(-54, 0, -6), rightItem=(96, 0, 0))}, {'root@': (0, -6.4, 0), **poses(body=(38, 0, 0), head=(-20, 0, 0), rightArm=(-62, -26, 0), leftArm=(-62, 30, 0), rightLeg=(-84, 0, 8), leftLeg=(30, 0, -8), rightItem=(112, 0, 0))}),
 'lunge': ({'root@': (0, -3, 3), **poses(body=(10, 70, 0), head=(-6, -64, 0), rightArm=(-60, 78, 20), leftArm=(-94, 20, 0), rightLeg=(28, 0, 6), leftLeg=(-46, 0, -4), rightItem=(24, 0, 0))}, {'root@': (0, -4.6, -9), **poses(body=(26, -58, 0), head=(-20, 54, 0), rightArm=(-100, -50, 0), leftArm=(46, 0, -52), rightLeg=(-78, 0, 4), leftLeg=(56, 0, -4), rightItem=(20, 0, 0))}),
 'ajoelha': ({'root@': (0, 1.6, 0), **poses(body=(-10, 56, 0), head=(4, -50, 0), rightArm=(-140, 60, 30), leftArm=(-100, 30, 0), rightLeg=(18, 0, 4), leftLeg=(-16, 0, -4), rightItem=(-20, 20, 0))}, {'root@': (0, -7, 0), **poses(body=(22, -52, 0), head=(-16, 46, 0), rightArm=(-66, -60, 0), leftArm=(30, 0, -60), rightLeg=(-88, 0, 6), leftLeg=(28, 0, -6), rightItem=(8, -20, 0))}),
 'arco': (poses(body=(-10, 62, 0), head=(4, -54, 0), rightArm=(-120, 74, 0), leftArm=(-130, 60, 0), rightLeg=(20, 0, 6), leftLeg=(-22, 0, -6), rightItem=(-10, 34, 0)), poses(body=(14, -66, 0), head=(-8, 60, 0), rightArm=(-88, -70, 0), leftArm=(-80, -40, 0), rightLeg=(-38, 0, 4), leftLeg=(34, 0, -4), rightItem=(8, -30, 0))),
 'reves': (poses(body=(10, -66, 0), head=(-6, 60, 0), rightArm=(-60, -84, 0), leftArm=(-20, 0, -40), rightLeg=(-30, 0, 4), leftLeg=(24, 0, -4), rightItem=(6, -40, 0)), {'root@': (0, 1, 0), **poses(body=(-8, 62, 0), head=(4, -56, 0), rightArm=(-112, 70, 20), leftArm=(-70, 0, -70), rightLeg=(30, 0, 6), leftLeg=(-24, 0, -6), rightItem=(-10, 34, 0))}),
 'pancada': ({'root@': (0, 2.4, 0), **poses(body=(-24, 30, 0), head=(8, -26, 0), rightArm=(-190, 24, 0), leftArm=(-186, 44, 0), rightLeg=(24, 0, 6), leftLeg=(-28, 0, -6), rightItem=(-50, 0, 0))}, {'root@': (0, -4.4, -4), **poses(body=(44, -30, 0), head=(-34, 26, 0), rightArm=(-26, -34, 0), leftArm=(-26, 12, 0), rightLeg=(-74, 0, 6), leftLeg=(48, 0, -6), rightItem=(20, 0, 0))}),
 'voa': ({'root@': (0, -4, 0), **poses(body=(30, 34, 0), head=(-20, -30, 0), rightArm=(-20, 60, 20), leftArm=(-40, 10, -10), rightLeg=(-54, 0, 5), leftLeg=(38, 0, -5), rightItem=(24, 0, 0))}, {'root@': (0, 12, -4), **poses(body=(-10, -44, 0), head=(2, 40, 0), rightArm=(-150, -40, 0), leftArm=(20, 0, -80), rightLeg=(-90, 0, 4), leftLeg=(40, 0, -4), rightItem=(-14, 0, 0))}),
 'passo': ({'root': (0, 30, 6), 'root@': (0, -2, 0), **poses(body=(12, 20, 0), rightArm=(-70, 70, 0), leftArm=(-40, 0, -24), rightLeg=(-20, 0, 10), leftLeg=(20, 0, -10))}, {'root': (0, 330, -8), 'root@': (0, 1, 0), **poses(body=(14, 0, 0), rightArm=(-96, 10, 60), leftArm=(-60, 0, -76), rightLeg=(-34, 0, 12), leftLeg=(28, 0, -14), rightItem=(0, 18, 0))}),
 'tesoura': (poses(body=(-6, 0, 0), head=(4, 0, 0), rightArm=(-150, 58, 0), leftArm=(-150, -58, 0), rightLeg=(16, 0, 8), leftLeg=(-16, 0, -8), rightItem=(-20, 0, 0)), poses(body=(30, 0, 0), head=(-22, 0, 0), rightArm=(-60, -46, 0), leftArm=(-60, 46, 0), rightLeg=(-48, 0, 8), leftLeg=(40, 0, -8), rightItem=(20, 0, 0))),
 'silencio': ({'root@': (0, -5, 0), **poses(body=(30, 62, 0), head=(-22, -56, 0), rightArm=(-34, 82, 0), leftArm=(-26, -10, 0), rightLeg=(-64, 0, 6), leftLeg=(42, 0, -6), rightItem=(10, 30, 0))}, {'root@': (0, -2, -6), **poses(body=(10, -72, 0), head=(-6, 66, 0), rightArm=(-92, -62, 40), leftArm=(40, 0, -46), rightLeg=(-52, 0, 4), leftLeg=(52, 0, -4), rightItem=(0, -30, 0))}),
 # ---- os do Vazio (secos, colados no alvo) e os do Tao (redondos, um puxa o outro)
 'degola': ({'root@': (0, -2.6, 2), **poses(body=(16, 58, 0), head=(-10, -52, 0), rightArm=(-104, 74, 10), leftArm=(-96, -10, 0), rightLeg=(20, 0, 6), leftLeg=(-34, 0, -4), rightItem=(0, 40, 0))}, {'root@': (0, -3.4, -7), **poses(body=(20, -62, 0), head=(-14, 56, 0), rightArm=(-98, -76, 0), leftArm=(30, 0, -40), rightLeg=(-58, 0, 4), leftLeg=(44, 0, -4), rightItem=(0, -46, 0))}),
 'lamina_nua': ({'root@': (0, -4, 0), **poses(body=(34, 40, 0), head=(-26, -34, 0), rightArm=(30, 40, 24), leftArm=(-70, 20, 0), rightLeg=(-62, 0, 6), leftLeg=(40, 0, -6), rightItem=(44, 0, 0))}, {'root@': (0, 2, -5), **poses(body=(-16, -34, 0), head=(6, 30, 0), rightArm=(-170, -30, 0), leftArm=(34, 0, -50), rightLeg=(-30, 0, 4), leftLeg=(38, 0, -4), rightItem=(-30, 0, 0))}),
 'cotovelo': ({'root@': (0, -2, 0), **poses(body=(10, -50, 0), head=(-6, 46, 0), rightArm=(-70, -60, 0), leftArm=(-110, 30, 0), rightLeg=(-24, 0, 4), leftLeg=(22, 0, -4), rightItem=(0, -60, 0))}, {'root@': (0, -2.6, -6), **poses(body=(16, 56, 0), head=(-12, -50, 0), rightArm=(-88, 84, 0), leftArm=(10, 0, -34), rightLeg=(30, 0, 4), leftLeg=(-48, 0, -4), rightItem=(0, 60, 0))}),
 'machado': ({'root@': (0, 4, 2), **poses(body=(-34, 20, 0), head=(20, -18, 0), rightArm=(-214, 6, 0), leftArm=(-210, 34, 0), rightLeg=(-64, 0, 6), leftLeg=(24, 0, -6), rightItem=(-60, 0, 0))}, {'root@': (0, -6, -6), **poses(body=(56, -16, 0), head=(-44, 14, 0), rightArm=(-20, -26, 0), leftArm=(-20, 18, 0), rightLeg=(-86, 0, 8), leftLeg=(50, 0, -8), rightItem=(26, 0, 0))}),
 'saltada': ({'root': (0, 0, 0), 'root@': (0, -5, 0), **poses(body=(36, 40, 0), rightArm=(-30, 60, 20), leftArm=(-30, 0, -30), rightLeg=(-70, 0, 6), leftLeg=(30, 0, -6), rightItem=(20, 0, 0))}, {'root': (0, 360, 0), 'root@': (0, 13, -4), **poses(body=(-6, -20, 0), rightArm=(-120, -40, 50), leftArm=(-60, 0, -90), rightLeg=(-100, 0, 4), leftLeg=(26, 0, -10), rightItem=(0, -20, 0))}),
 'giro_baixo': ({'root': (0, -40, 0), 'root@': (0, -6, 0), **poses(body=(38, 0, 0), rightArm=(-60, -60, 0), leftArm=(-50, 0, -20), rightLeg=(-84, 0, 8), leftLeg=(34, 0, -8), rightItem=(0, -20, 0))}, {'root': (0, 320, 0), 'root@': (0, -7, 0), **poses(body=(42, 0, 0), rightArm=(-64, 20, 64), leftArm=(-20, 0, -90), rightLeg=(-92, 0, 6), leftLeg=(10, 0, -46), rightItem=(0, 30, 0))}),
 'yin': ({'root': (0, 30, 0), 'root@': (0, -3, 0), **poses(body=(18, 40, 0), rightArm=(-60, 80, 0), leftArm=(-130, 50, 0), rightLeg=(-36, 0, 10), leftLeg=(28, 0, -10), rightItem=(20, 20, 0))}, {'root': (0, -330, 10), 'root@': (0, 1, 0), **poses(body=(-4, -20, 0), rightArm=(-120, -10, 60), leftArm=(-40, 0, -100), rightLeg=(-40, 0, 14), leftLeg=(20, 0, -20), rightItem=(-10, 0, 0))}),
 'yang': ({'root': (0, -30, 0), 'root@': (0, 2, 0), **poses(body=(-10, -44, 0), rightArm=(-150, -60, 0), leftArm=(-50, 20, 0), rightLeg=(-20, 0, 10), leftLeg=(24, 0, -10), rightItem=(-20, -20, 0))}, {'root': (0, 330, -10), 'root@': (0, -4, 0), **poses(body=(26, 20, 0), rightArm=(-54, 40, 40), leftArm=(-110, 0, -70), rightLeg=(-62, 0, 12), leftLeg=(30, 0, -18), rightItem=(20, 20, 0))}),
}
TEMPO = dict(leve=(.07, .17, .5, .84), medio=(.1, .21, .54, .92), pesado=(.17, .3, .66, 1.08), giro=(.09, .32, .56, .92), salto=(.12, .4, .66, 1.05), roda=(.08, .4, .6, .95))
TEMPO.update(fluxo=(.06, .15, .4, .74), iai=(.2, .27, .6, 1.02), voo=(.11, .26, .5, .86))
#       golpe: (tempo de sempre, alcance, forca, inclinacao do rastro)
FEITIO = dict(desce=('leve', 3.8, 1, -38), volta=('leve', 3.8, 1, 4), sobe=('leve', 3.9, 1.3, 78), ergue=('leve', 3.8, 1.2, 36), racha=('medio', 4.2, 1.5, -88), gira=('giro', 4.2, 1.5, 6), mortal=('salto', 4.9, 2.4, -90), rente=('medio', 4.4, 1.4, 0), fura=('leve', 5, 1.1, 90), martelo=('salto', 5.2, 3, -90), moinho=('roda', 4.8, 1.3, 88),
 cruza=('leve', 3.9, 1.1, 40), espiral=('giro', 4.4, 1.7, 70), rodopio=('giro', 4.6, 1.4, 0), recua=('salto', 4.4, 1.6, 88), roda=('giro', 4.4, 1.6, -80), crava=('salto', 4.2, 2.3, 90), lunge=('medio', 5.4, 1.5, 8), ajoelha=('medio', 4.4, 1.4, 4), arco=('medio', 4.5, 1.4, -8), reves=('leve', 4, 1.1, 14), pancada=('pesado', 4.6, 2.2, -70), voa=('voo', 4.4, 1.5, 60), passo=('giro', 4.2, 1.3, -6), tesoura=('medio', 4.4, 1.5, 45), silencio=('iai', 5.6, 2, 2),
 degola=('leve', 4, 1.4, 12), lamina_nua=('medio', 4.8, 1.4, 86), cotovelo=('leve', 3.4, 1.1, 20), machado=('pesado', 4.8, 2.5, -86), saltada=('salto', 4.6, 1.8, 50), giro_baixo=('giro', 4.6, 1.5, -4), yin=('giro', 4.6, 1.5, 24), yang=('giro', 4.6, 1.6, -30))
# doze respiracoes, cinco combos cada: sessenta. (nome, golpes, fecho). '*' no golpe: mais rapido
COMBOS = dict(
 sakura=[('Chuva de Primavera', 'desce volta sobe ergue mortal', 'flor'), ('Galho que Dança', 'volta* cruza* passo racha', 'onda'), ('Primeiro Botão', 'fura* lunge ergue gira', 'corte'), ('Mil Pétalas', 'cruza* desce* volta* ergue* espiral', 'chuva'), ('Fim do Inverno', 'ajoelha sobe recua crava', 'pilar')],
 noite=[('Sem Estrelas', 'silencio volta* rente gira', 'vortice'), ('Corvo da Meia-Noite', 'voa crava rodopio', 'onda'), ('Sombra Dupla', 'cruza* desce* passo silencio', 'cruz'), ('Lua Escondida', 'ergue arco reves* espiral', 'corte'), ('Último Suspiro', 'rente ajoelha sobe pancada', 'pilar')],
 aurora=[('Primeira Luz', 'fura* fura* fura* lunge', 'raio'), ('Asa Polar', 'voa volta* passo fura', 'corte'), ('Véu do Norte', 'arco reves* arco espiral', 'chuva'), ('Agulha Boreal', 'lunge recua fura* silencio', 'raio'), ('Coroa de Luz', 'tesoura sobe gira roda', 'flor')],
 carmesim=[('Terra Aberta', 'pancada ergue martelo', 'onda'), ('Sangue da Rosa', 'desce cruza racha crava', 'pilar'), ('Presas Rubras', 'tesoura tesoura* pancada', 'cruz'), ('Fornalha', 'rodopio pancada mortal', 'pilar'), ('Queda do Tirano', 'sobe voa martelo', 'onda')],
 vento=[('Moinho Alto', 'moinho volta* espiral', 'vortice'), ('Rasteira do Tufão', 'rente rodopio passo voa', 'vortice'), ('Folha Solta', 'reves* passo recua lunge', 'corte'), ('Três Rajadas', 'arco reves arco roda', 'leque'), ('Olho Calmo', 'silencio gira espiral mortal', 'onda')],
 borboleta=[('Asa Violeta', 'fura* cruza* fura* voa', 'enxame'), ('Pouso na Flor', 'recua lunge passo', 'enxame'), ('Dança do Casulo', 'passo gira passo* espiral', 'vortice'), ('Veneno Doce', 'reves* fura* ajoelha lunge', 'raio'), ('Mil Asas', 'cruza* volta* cruza* reves* roda', 'enxame')],
 trovao=[('Um Só Clarão', 'silencio silencio', 'trovao'), ('Seis Trovões', 'lunge silencio lunge fura*', 'trovao'), ('Céu Partido', 'sobe voa martelo', 'trovao'), ('Rastro do Raio', 'fura* desce* fura* volta* lunge', 'raio'), ('Nuvem Pesada', 'pancada roda crava', 'trovao')],
 mare=[('Onda que Volta', 'arco reves arco gira', 'leque'), ('Cachoeira', 'sobe recua martelo', 'pilar'), ('Redemoinho Fundo', 'rodopio passo rodopio*', 'vortice'), ('Dragão do Rio', 'passo gira espiral mortal', 'corte'), ('Água Parada', 'ajoelha silencio rente', 'onda')],
 lua=[('Lua Nova', 'arco cruza silencio', 'cruz'), ('Quarto Crescente', 'ergue* desce* arco roda', 'leque'), ('Lua Cheia', 'gira rodopio espiral mortal', 'flor'), ('Maré Alta', 'rente voa crava', 'onda'), ('Eclipse Prateado', 'tesoura reves* tesoura silencio', 'cruz')],
 fogo=[('Vazio de Iwagakure', 'degola* degola* silencio', 'pilar'), ('Brasa que Anda', 'lamina_nua giro_baixo pancada', 'onda'), ('Sem Coração', 'fura* cotovelo degola espiral', 'corte'), ('Aldeia em Chamas', 'machado rodopio machado', 'pilar'), ('Cinzas ao Vento', 'cruza* desce* saltada martelo', 'leque')],
 tao=[('Yin e Yang', 'yin yang gira', 'vortice'), ('Cinco Ventos', 'cotovelo giro_baixo yin lunge', 'cruz'), ('Peônia que Abre', 'saltada roda crava', 'flor'), ('Fluxo sem Forma', 'yang* reves* yin* arco', 'corte'), ('Porta do Lótus', 'lamina_nua espiral degola silencio', 'onda')],
 neve=[('Primeiro Floco', 'volta* reves* ajoelha', 'chuva'), ('Nevasca', 'cruza* desce* gira passo rodopio', 'vortice'), ('Lago Congelado', 'rente ajoelha crava', 'pilar'), ('Garça Branca', 'voa recua lunge', 'flor'), ('Silêncio Branco', 'silencio arco roda', 'onda')])
NOMES = dict(sakura='Respiração da Sakura', noite='Respiração da Noite', aurora='Respiração da Aurora', carmesim='Respiração Carmesim', vento='Respiração do Vento', borboleta='Respiração da Borboleta', trovao='Respiração do Trovão', mare='Respiração da Maré', lua='Respiração da Lua', neve='Respiração da Neve', fogo='Respiração do Vazio', tao='Respiração do Tao')
TREINO = dict(noite=(1.12, 1.05), aurora=(1.15, .95), carmesim=(1.08, 1.4), vento=(1.2, .95), borboleta=(1.05, .95), trovao=(1.15, 1.2), mare=(1.15, 1.05), lua=(1.18, 1.1), neve=(1.08, 1.05), fogo=(1.12, 1.35), tao=(1.2, 1.2))   # alcance e forca de cada respiracao
def nome_golpe(g, tempo, ant=None): return f"k_{g}{'' if tempo == FEITIO[g][0] else 'x'}" + (f'_{ant}' if ant else '')
def lista(txt): return [(q.rstrip('*'), 'fluxo' if q.endswith('*') else FEITIO[q][0]) for q in txt.split()]
KATANA = 'espada_sakura'   # uma katana so: as cinco respiracoes sao estilos dela
def ultima(g): return {o: v for o, v in G[g][1].items() if not (o == 'root' or o == 'rightItem' and abs(v[0]) > 300)}
ATRASO = {'body': -.022, 'root@': -.022, 'rightLeg': -.02, 'leftLeg': -.02, 'leftArm': .012, 'rightItem': .018}      # quem sai antes e quem chega depois
def golpe(g, tempo, ini=None):
    a, b, h, d = TEMPO[tempo]; arma, bate = G[g]; K = {}
    for o in {**arma, **bate, **(ini or {})}:
        z = (0, 0, 0); p, q = arma.get(o, z), bate.get(o, z)
        if o == 'root' and abs(q[0]) + abs(q[1]) >= 300: K[o] = [(a, p), (b, q), (min(h, b + .16), tuple(360 * (1 if v > 0 else -1) if abs(v) >= 300 else 0 for v in q)), (h, tuple(360 * (1 if v > 0 else -1) if abs(v) >= 300 else 0 for v in q))]
        elif o == 'root': continue
        elif o == 'rightItem' and abs(q[0]) > 300: K[o] = [(a, p), (b, tuple(v * .9 for v in q)), (h, q)]
        else:
            d_ = ATRASO.get(o, 0) * min(1, (b - a) / .1); passa = 1.1 if o in ('rightArm', 'rightItem', 'body') else 1.05 if '@' not in o else 1; ta, tb = max(.02, a + d_), b + d_
            K[o] = [(ta * .55, tuple(v * .82 for v in p)), (ta, p), (tb, q), (min(tb + .07, h - .02), tuple(v * passa for v in q)), (h, tuple(v * (1.02 if '@' not in o else 1) for v in q))]
    fim = {o: ks[-1][1] for o, ks in K.items() if o in ('root', 'rightItem') and max(abs(v) for v in ks[-1][1]) >= 360}
    return quadros(K, d, ini=ini, fim=fim)
REPOUSO = lambda w: (f"+{18 * w:.1f}+{T}*{.5 * w:.2f}", "", f"-{2.9 * w:.1f}")   # o jogo inclina o braco que segura algo; aqui isso e desfeito
def rampa(t, a, b, c, d): k = 0 if t <= 0 or t >= d else t / a if t < a else 1 if t <= b else max(0, 1 - (t - b) / (c - b)) if c > b else 0; return k * k * (3 - 2 * k)
FIM_SAQUE = {}
def sacar(n):
    """a mao busca o cabo, a lamina corre pela bainha e ja sai cortando"""
    lugar, y0 = BAINHA[n][:2]; cint = lugar == 'cintura'; ts = (.12, .26, .36) if cint else (.14, .32, .43); corte = (-90, -46, 58) if cint else (-46, -24, 0); S = saque(lugar, y0, 15 if cint else 17 if y0 < 20 else 12, corte, ts)
    a, b, c = ts; h, d = c + .3, c + .72
    S['rightArm'] += [(h, tuple(v * 1.04 for v in corte))]; S['rightItem'] += [(h, S['rightItem'][-1][1])]; S['rightItem@'] += [(h, (0, 0, 0))]
    if cint: K = {'root@': [(a, (0, -2.6, 0)), (b, (0, -3.4, 0)), (c, (0, -1.6, 0)), (h, (0, -1.6, 0))], 'body': [(a, (22, 40, 0)), (b, (24, 34, 0)), (c, (12, -58, 0)), (h, (12, -62, 0))], 'head': [(a, (-18, -36, 0)), (b, (-20, -30, 0)), (c, (-12, 52, 0)), (h, (-12, 54, 0))], 'leftArm': [(a, (-30, 4, 4)), (b, (-32, 6, 6)), (c, (22, 0, -40)), (h, (26, 0, -44))], 'rightLeg': [(a, (-46, 0, 6)), (c, (-48, 0, 6)), (h, (-48, 0, 6))], 'leftLeg': [(a, (34, 0, -6)), (c, (40, 0, -6)), (h, (40, 0, -6))]}
    else: K = {'root@': [(a, (0, .6, 0)), (b, (0, 1.6, 0)), (c, (0, -2.4, 0)), (h, (0, -2.6, 0))], 'body': [(a, (-6, 22, 0)), (b, (-12, 30, 0)), (c, (30, -30, 0)), (h, (32, -34, 0))], 'head': [(a, (0, -20, 0)), (b, (4, -26, 0)), (c, (-24, 28, 0)), (h, (-26, 30, 0))], 'leftArm': [(a, (-60, 20, 0)), (b, (-90, 24, 0)), (c, (-20, 0, -40)), (h, (-16, 0, -44))], 'rightLeg': [(a, (14, 0, 3)), (c, (-46, 0, 5)), (h, (-48, 0, 5))], 'leftLeg': [(a, (-14, 0, -3)), (c, (36, 0, -5)), (h, (38, 0, -5))]}
    FIM_SAQUE[n] = {o: tuple(v + (11 if o == 'rightArm' and i == 0 else 0) for i, v in enumerate(ks[-1][1])) for o, ks in {**S, **K}.items() if any(ks[-1][1]) and o not in ('rightItem', 'rightItem@')}
    fim = {'rightItem': S['rightItem'][-1][1]} if any(S['rightItem'][-1][1]) else None
    return quadros({**S, **K}, d, fim=fim, mais=lambda o, t: REPOUSO(rampa(t, a, b, c, d)) if o == 'rightArm' else None)
def guardar(n):
    """sacode a lamina, deita ela na boca da bainha e empurra ate o fim. A espada so troca de lugar quando ja esta la dentro"""
    lugar, y0 = BAINHA[n][:2]; cint = lugar == 'cintura'; S = saque(lugar, y0, 15 if cint else 17 if y0 < 20 else 12, (0, 0, 0)); t0, t1 = .16, .38; ini, entra, fim, d = .62, .92, .3, 1.7; out = {}
    for o, ks in S.items():
        ks = [k for k in ks if t0 <= k[0] <= t1 + .001]; out[o] = [(round(entra + (t1 - t) / (t1 - t0) * .42, 3), v) for t, v in reversed(ks)]; dentro = out[o][-1][1]
        if o == 'rightArm': out[o] = [(.16, (-96, -30, 30)), (.3, (-50, 40, 30)), (.44, (-52, 38, 28))] + out[o] + [(1.46, dentro)]
        elif o == 'rightItem': out[o] = [(.16, (-30, 0, 0)), (.3, (20, 0, 0)), (.44, (12, 0, 0))] + out[o] + [(1.46, dentro)]
        else: out[o] = [(.44, (0, 0, 0))] + out[o] + [(1.46, dentro)]
    K = {'body': [(.16, (2, -24, 0)), (.3, (4, 18, 0)), (entra, (10, 20, 0)), (1.34, (12, 14, 0)), (1.46, (10, 10, 0))], 'head': [(.16, (0, 20, 0)), (.44, (2, -14, 0)), (entra, (18, -24, 0)), (1.34, (22, -18, 0)), (1.46, (10, -6, 0))], 'leftArm': [(.3, (6, 0, -18)), (entra, (-30, 6, 4) if cint else (-10, 0, -10)), (1.46, (-30, 6, 4) if cint else (-8, 0, -8))], 'rightLeg': [(entra, (-10, 0, 4)), (1.46, (-10, 0, 4))], 'leftLeg': [(entra, (12, 0, -4)), (1.46, (12, 0, -4))]}
    # na bainha a espada muda de item: a mao volta ao normal sem levar a lamina junto
    e = out['rightItem'][-1][1]; return quadros({**out, **K}, d, mais=lambda o, t: REPOUSO(rampa(t, entra, 1.46, d, d)) if o == 'rightArm' else None), e
NA_BAINHA = 27   # tique em que a lamina ja entrou toda
def luta():
    A = {}; s = f"math.sin({L}*"; bob = f"math.cos({M}*76)"; pas = f"math.sin({M}*38.17)"
    A['saca_es'] = sacar(KATANA); A['guarda_es'] = guardar(KATANA)[0]
    A.update({'es2': golpe('sobe', 'leve'), 'es3': golpe('ergue', 'leve'), 'es5': golpe('gira', 'giro'), 'es6': golpe('mortal', 'salto'), 'nn2': golpe('rente', 'medio'), 'nn3': golpe('gira', 'giro'), 'ta0': golpe('fura', 'leve'), 'ta0c': golpe('fura', 'leve', ultima('gira')), 'ta5': golpe('fura', 'medio'), 'oc0': golpe('desce', 'pesado'), 'oc1c': golpe('ergue', 'pesado', ultima('desce')), 'oc2': golpe('racha', 'pesado'), 'oc2c': golpe('racha', 'pesado', ultima('ergue')), 'oc3': golpe('martelo', 'salto'), 'np0': golpe('moinho', 'roda'), 'np1': golpe('volta', 'medio'), 'np4': golpe('mortal', 'salto')})   # as que as tecnicas pedem pelo nome
    for combos in COMBOS.values():
        for _, txt, _ in combos:
            ant = None
            for g, tempo in lista(txt):
                for q in {None, ant}: A.setdefault(nome_golpe(g, tempo, q), golpe(g, tempo, ultima(q) if q else None))
                ant = g
            g, tempo = lista(txt)[0]; A.setdefault(nome_golpe(g, tempo, 'saque'), golpe(g, tempo, FIM_SAQUE[KATANA]))
    # de um combo para o outro na mesma respiracao; com todas misturadas o script escolhe um que emende
    for combos in COMBOS.values():
        for q in {lista(c[1])[-1][0] for c in combos}:
            for g, tempo in {lista(c[1])[0] for c in combos}: A.setdefault(nome_golpe(g, tempo, q), golpe(g, tempo, ultima(q)))
    # mao esquerda descansando na bainha, lamina guardada
    A['cint_parado'] = laco(root=dict(p=(0, f"{s}90)*.08", 0)), body=dict(r=(f"2+{s}90)*1.2", f"-11+{s}45)*1.5", 0)), head=dict(r=(f"-2-{s}90)*1.2", f"11-{s}45)*1.5", 0)), rightArm=dict(r=(f"10+{s}90+30)*2", 0, f"7+{s}90)*2")), leftArm=dict(r=(f"-27-{s}90)*1.4", 6, f"5+{s}90)*.8")), rightLeg=dict(r=(5, 9, 3)), leftLeg=dict(r=(-8, -9, -3)))
    A['cint_andar'] = laco(root=dict(p=(0, f"{bob}*.35", 0), r=(0, 0, f"{pas}*1.2")), body=dict(r=(f"4+{bob}*1.4", f"-6+{pas}*6", f"{pas}*-1.6")), head=dict(r=(f"-4-{bob}*1.4", f"6-{pas}*6", 0)), rightArm=dict(r=(f"{T}*-.2+14", 0, f"8+{bob}*2")), leftArm=dict(r=(f"-{T}-27+{bob}*1.5", 6, 5)), rightLeg=dict(r=(f"-{T}*.35", 0, 1.5)), leftLeg=dict(r=(f"{T}*.35", 0, -1.5)))
    A['cint_correr'] = laco(root=dict(p=(0, f"math.abs({pas})*1.2-1.2", 0), r=(7, 0, f"{pas}*2.4")), waist=dict(r=(f"28+{bob}*3", f"-8+{pas}*5", 0)), head=dict(r=(f"-32-{bob}*3", f"8-{pas}*5", 0)), rightArm=dict(r=(f"{T}*.5+72+{bob}*6", 0, f"18+{pas}*5")), leftArm=dict(r=(f"-{T}-30+{bob}*2", 6, 5)), rightLeg=dict(r=(f"-{T}*.3-6", 0, 0)), leftLeg=dict(r=(f"{T}*.3-6", 0, 0)))
    # o balanco padrao do jogo ao bater atrapalha os cortes; com a lamina na mao ele fica zerado (em primeira pessoa continua)
    q = "math.sin((1-math.pow(1-variable.attack_time,4))*180)"; w = f"({q}*1.2+math.sin(variable.attack_time*180))"
    A['sem_golpe'] = {"loop": True, "animation_length": 3600, "bones": {o: {"rotation": [0 if v == 0 else f"({v})*(1-variable.is_first_person)" for v in r]} for o, r in dict(body=(0, "-variable.attack_body_rot_y", 0), leftArm=(f"{w}*10", 0, 0), rightArm=(f"{w}*30", f"{q}?(-90*{q}+30):0", 0)).items()}}
    return A
def dados():
    """o que os scripts precisam saber: por respiracao, os combos [nome, fecho, [[animacao, tique do corte, ate quando emenda, trava, alcance, forca, inclinacao, golpe], ...]]"""
    r = {}
    for n, combos in COMBOS.items():
        ka, kf = TREINO.get(n, (1, 1)); r[n] = []
        for nome, txt, fecho in combos:
            l = []
            for i, (g, tempo) in enumerate(lista(txt)): a, b, h, d = TEMPO[tempo]; _, alc, forca, inc = FEITIO[g]; l.append([nome_golpe(g, tempo), max(1, round(b * 20) - 1), round(h * 20), round((b + .12) * 20), round(alc * ka, 2), round(forca * kf * (.85 if tempo == 'fluxo' and FEITIO[g][0] != 'fluxo' else 1), 2), inc, g])
            r[n].append([nome, fecho, l])
    assert sum(map(len, r.values())) == 60; return r
