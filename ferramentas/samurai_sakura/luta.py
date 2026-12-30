"""Os golpes: uma katana, cinco respiracoes. Cada uma tem a sua sequencia de cortes; o saque e a volta para a bainha sao os mesmos."""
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
}
TEMPO = dict(leve=(.07, .17, .5, .84), medio=(.1, .21, .54, .92), pesado=(.17, .3, .66, 1.08), giro=(.09, .32, .56, .92), salto=(.12, .4, .66, 1.05), roda=(.08, .4, .6, .95))
#          golpe    tempo     alcance forca inclinacao do rastro
SEQ = dict(
 sakura=[('desce', 'leve', 3.5, 1, -38), ('volta', 'leve', 3.5, 1, 4), ('sobe', 'leve', 3.7, 1.3, 78), ('ergue', 'leve', 3.6, 1.2, 36), ('racha', 'medio', 3.9, 1.4, -88), ('gira', 'giro', 4, 1.5, 6), ('mortal', 'salto', 4.8, 2.4, -90)],
 noite=[('ergue', 'medio', 4.4, 1.3, 34), ('desce', 'medio', 4.4, 1.3, -40), ('rente', 'medio', 4.6, 1.5, 0), ('gira', 'giro', 4.8, 1.8, 8), ('sobe', 'medio', 4.6, 2.2, 82)],
 aurora=[('fura', 'leve', 4.6, 1, 90), ('volta', 'leve', 3.6, .9, 6), ('fura', 'leve', 4.8, 1.1, 90), ('desce', 'leve', 3.6, 1, -36), ('gira', 'giro', 3.8, 1.3, 4), ('fura', 'medio', 5.6, 2, 90)],
 carmesim=[('desce', 'pesado', 4.4, 2, -40), ('ergue', 'pesado', 4.4, 2, 36), ('racha', 'pesado', 4.6, 2.6, -90), ('martelo', 'salto', 5.4, 3.8, -90)],
 vento=[('moinho', 'roda', 4.8, 1.3, 88), ('volta', 'medio', 5, 1.1, 4), ('rente', 'medio', 5.2, 1.3, 0), ('gira', 'giro', 5.4, 1.7, 8), ('mortal', 'salto', 5.4, 2.4, -90)])
CURTO = dict(sakura='es', noite='nn', aurora='ta', carmesim='oc', vento='np')
KATANA = 'espada_sakura'   # uma katana so: as cinco respiracoes sao estilos dela
def ultima(g): return {o: v for o, v in G[g][1].items() if not (o == 'root' or o == 'rightItem' and abs(v[0]) > 300)}
def golpe(g, tempo, ini=None):
    a, b, h, d = TEMPO[tempo]; arma, bate = G[g]; K = {}
    for o in {**arma, **bate, **(ini or {})}:
        z = (0, 0, 0); p, q = arma.get(o, z), bate.get(o, z)
        if o == 'root' and abs(q[0]) + abs(q[1]) >= 300: K[o] = [(a, p), (b, q), (min(h, b + .16), tuple(360 * (1 if v > 0 else -1) if abs(v) >= 300 else 0 for v in q)), (h, tuple(360 * (1 if v > 0 else -1) if abs(v) >= 300 else 0 for v in q))]
        elif o == 'root': continue
        elif o == 'rightItem' and abs(q[0]) > 300: K[o] = [(a, p), (b, tuple(v * .9 for v in q)), (h, q)]
        else: K[o] = [(a, p), (b, q), (h, tuple(v * (1.05 if '@' not in o else 1) for v in q))]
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
    for n, seq in SEQ.items():
        for i, (g, tempo, *_) in enumerate(seq): A[f'{CURTO[n]}{i}'] = golpe(g, tempo); A[f'{CURTO[n]}{i}c'] = golpe(g, tempo, ultima(seq[i - 1][0]))
        A[CURTO[n] + '0s'] = golpe(seq[0][0], seq[0][1], FIM_SAQUE[KATANA])
    # mao esquerda descansando na bainha, lamina guardada
    A['cint_parado'] = laco(root=dict(p=(0, f"{s}90)*.08", 0)), body=dict(r=(f"2+{s}90)*1.2", f"-11+{s}45)*1.5", 0)), head=dict(r=(f"-2-{s}90)*1.2", f"11-{s}45)*1.5", 0)), rightArm=dict(r=(f"10+{s}90+30)*2", 0, f"7+{s}90)*2")), leftArm=dict(r=(f"-27-{s}90)*1.4", 6, f"5+{s}90)*.8")), rightLeg=dict(r=(5, 9, 3)), leftLeg=dict(r=(-8, -9, -3)))
    A['cint_andar'] = laco(root=dict(p=(0, f"{bob}*.35", 0), r=(0, 0, f"{pas}*1.2")), body=dict(r=(f"4+{bob}*1.4", f"-6+{pas}*6", f"{pas}*-1.6")), head=dict(r=(f"-4-{bob}*1.4", f"6-{pas}*6", 0)), rightArm=dict(r=(f"{T}*-.2+14", 0, f"8+{bob}*2")), leftArm=dict(r=(f"-{T}-27+{bob}*1.5", 6, 5)), rightLeg=dict(r=(f"-{T}*.35", 0, 1.5)), leftLeg=dict(r=(f"{T}*.35", 0, -1.5)))
    A['cint_correr'] = laco(root=dict(p=(0, f"math.abs({pas})*1.2-1.2", 0), r=(7, 0, f"{pas}*2.4")), waist=dict(r=(f"28+{bob}*3", f"-8+{pas}*5", 0)), head=dict(r=(f"-32-{bob}*3", f"8-{pas}*5", 0)), rightArm=dict(r=(f"{T}*.5+72+{bob}*6", 0, f"18+{pas}*5")), leftArm=dict(r=(f"-{T}-30+{bob}*2", 6, 5)), rightLeg=dict(r=(f"-{T}*.3-6", 0, 0)), leftLeg=dict(r=(f"{T}*.3-6", 0, 0)))
    # o balanco padrao do jogo ao bater atrapalha os cortes; com a lamina na mao ele fica zerado (em primeira pessoa continua)
    q = "math.sin((1-math.pow(1-variable.attack_time,4))*180)"; w = f"({q}*1.2+math.sin(variable.attack_time*180))"
    A['sem_golpe'] = {"loop": True, "animation_length": 3600, "bones": {o: {"rotation": [0 if v == 0 else f"({v})*(1-variable.is_first_person)" for v in r]} for o, r in dict(body=(0, "-variable.attack_body_rot_y", 0), leftArm=(f"{w}*10", 0, 0), rightArm=(f"{w}*30", f"{q}?(-90*{q}+30):0", 0)).items()}}
    return A
def dados():
    """o que os scripts precisam saber de cada lamina: [animacao, tique do corte, ate quando emenda, trava, alcance, forca, inclinacao]"""
    r = {}
    for n, seq in SEQ.items():
        l = []
        for i, (g, tempo, alc, forca, inc) in enumerate(seq): a, b, h, d = TEMPO[tempo]; l.append([f'{CURTO[n]}{i}', max(1, round(b * 20) - 1), round(h * 20), round((b + .13) * 20), alc, forca, inc, g])
        r[n] = dict(c=CURTO[n], seq=l)
    return r
