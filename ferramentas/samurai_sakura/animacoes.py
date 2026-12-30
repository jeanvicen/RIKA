"""Animacoes do corpo do jogador: jeito de andar e correr, golpes de espada, poses dos poderes."""
P = 'animation.njsakura.j.'; F = '(1-variable.is_first_person)'; T = 'variable.tcos0'; L = 'q.life_time'
M = 'q.modified_distance_moved'
def x(v): return v if v == 0 else f"({v})*{F}"
def r(*v): return [x(k) for k in v]
def curva(ks):
    """passa pelos quadros sem tranco e sem passar do ponto (cubica monotona). ks: [(t, (x,y,z))] -> f(t)"""
    n = len(ks); ts = [k[0] for k in ks]; h = [max(1e-4, ts[i + 1] - ts[i]) for i in range(n - 1)]; M = []
    for c in range(3):
        v = [k[1][c] for k in ks]; d = [(v[i + 1] - v[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
        for i in range(1, n - 1):
            if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
        M.append((v, m))
    def f(t):
        if t <= ts[0]: return tuple(ks[0][1])
        if t >= ts[-1]: return tuple(ks[-1][1])
        i = max(k for k in range(n - 1) if ts[k] <= t); u = (t - ts[i]) / h[i]
        return tuple((2 * u ** 3 - 3 * u * u + 1) * v[i] + (u ** 3 - 2 * u * u + u) * h[i] * m[i] + (3 * u * u - 2 * u ** 3) * v[i + 1] + (u ** 3 - u * u) * h[i] * m[i + 1] for v, m in M)
    return f
def assa(ks, tol, passo=.03):
    """troca a curva por poucos quadros retos, com erro que o olho nao pega"""
    f = curva(ks); T0, T1 = ks[0][0], ks[-1][0]; ts = sorted({round(T0 + i * passo, 3) for i in range(int((T1 - T0) / passo) + 1)} | {round(k[0], 3) for k in ks}); P = [(t, f(t)) for t in ts]; fica = {0, len(P) - 1}
    def corta(a, b):
        if b - a < 2: return
        ta, tb = P[a][0], P[b][0]; pior, q = 0, None
        for i in range(a + 1, b): u = (P[i][0] - ta) / (tb - ta); e = max(abs(P[i][1][c] - (P[a][1][c] + (P[b][1][c] - P[a][1][c]) * u)) for c in range(3)); (pior, q) = (e, i) if e > pior else (pior, q)
        if pior > tol: fica.add(q); corta(a, q); corta(q, b)
    corta(0, len(P) - 1); return [P[i] for i in sorted(fica)]
CARREGA = ('body', 'waist', 'root')
def cabeca(ossos, dur, ini, fim):
    """no jogo a cabeca gira em relacao ao corpo INTEIRO, nao ao tronco (look_at_target usa relative_to entity). As poses aqui sao
    pensadas como se ela fosse presa ao tronco, entao somo o que o tronco girou: sem isso ela apontava para o ceu ao correr"""
    tem = [o for o in CARREGA if o in ossos or o in ini]; gira = any(abs(k) >= 60 for o in ('root',) for t, v in ossos.get(o, []) for k in v)
    if not tem or ('head' not in ossos and 'head' not in ini and not gira): return ossos, fim
    quais = tem if 'head' in ossos or 'head' in ini else ['root']; F = []
    for o in ['head', *quais]:
        ks = [(0., tuple(ini.get(o, (0, 0, 0))))] + [(t, tuple(v)) for t, v in ossos.get(o, []) if t > 0]; m = tuple((fim or {}).get(o, (0, 0, 0))); ks = [k for k in ks if k[0] < dur] + [(dur, m)]
        if o not in ossos: ks = [ks[0], (min(.13, dur * .5), (0, 0, 0)), (dur, m)]
        F.append(curva(ks))
    n = max(8, round(dur / .04)); ossos = {**ossos, 'head': [(dur * i / n, tuple(sum(f(dur * i / n)[c] for f in F) for c in range(3))) for i in range(1, n)]}
    soma = tuple(sum((fim or {}).get(o, (0, 0, 0))[c] for o in ['head', *quais]) for c in range(3)); fim = {**(fim or {}), 'head': soma} if any(soma) else fim
    ini['head'] = tuple(sum(ini.get(o, (0, 0, 0))[c] for o in ['head', *quais]) for c in range(3)); return ossos, fim
def quadros(ossos, dur, ini=None, fim=None, mais=None):
    """ossos: {osso: [(t, (x,y,z)), ...]} ('osso@' = posicao). Comeca na pose do jogo (ou em ini) e volta para ela.
    fim: giro completo com que o osso termina; vira 0 num quadro so, senao o jogo desenrola o corpo de volta. mais(osso, t) soma uma conta a cada quadro"""
    B = {}; ini = dict(ini or {}); ossos, fim = cabeca(ossos, dur, ini, fim); ossos = {**{o: [] for o in ini}, **ossos}
    for o, ks in ossos.items():
        pos = o.endswith('@'); n = o[:-1] if pos else o; meta = (fim or {}).get(o, (0, 0, 0)); a = ini.get(o, (0, 0, 0))
        ks = [(0., tuple(a))] + ([(.13, (0, 0, 0))] if not ks and dur > .14 else []) + [(t, tuple(v)) for t, v in ks if t > 0] + [(dur, tuple(meta))]; q = {}
        for t, v in assa(ks, .06 if pos else .8):
            v = [round(k, 2 if pos else 1) for k in v]; e = mais(o, t) if mais else None; q[f"{t:.2f}"] = [x(f"{k}{m}" if m else k) for k, m in zip(v, e or ('', '', ''))]
        if any(meta): u = f"{dur:.2f}"; q[u] = {"pre": q[u], "post": [0, 0, 0]}
        B.setdefault(n, {})['position' if pos else 'rotation'] = q
    return {"loop": False, "animation_length": dur, "bones": B}
def laco(**b): return {'laco': b}
def _cab(b):
    """o mesmo acerto da cabeca, para os lacos"""
    if 'r' not in b.get('head', {}): return b
    r_ = []
    for c in range(3): p = [str(b[o]['r'][c]) for o in ('head', *CARREGA) if 'r' in b.get(o, {}) and b[o]['r'][c] != 0]; r_.append('+'.join(f'({k})' for k in p) if p else 0)
    return {**b, 'head': {**b['head'], 'r': tuple(r_)}}
def _laco(b, peso): b = _cab(b); return {o: {('position' if k == 'p' else 'rotation'): [0 if v == 0 else f"({v})*{F}*{peso}" for v in w] for k, w in d.items()} for o, d in b.items()}
def abre_lacos(A):
    """cada laco entra e sai aos poucos: 'nome' cresce ate valer 1, 'nome_sai' parte de 1 e morre"""
    for k, v in list(A.items()):
        if 'laco' in v: A[k] = {"loop": True, "animation_length": 3600, "bones": _laco(v['laco'], 'math.min(1,q.anim_time*5)')}; A[k + '_sai'] = {"loop": False, "animation_length": .24, "bones": _laco(v['laco'], 'math.max(0,1-q.anim_time*5)')}
    return A
import math as _m
def mortal(ks, eixo=0, alto=0., c=17):
    """giro em volta do meio do corpo, e nao do pe. ks: [(t, graus)]; alto: quanto sobe no meio"""
    T0, T1 = ks[0][0], ks[-1][0]; f = curva([(a, (g, 0, 0)) for a, g in ks]); R, P = [], []
    for i in range(13):
        a = T0 + (T1 - T0) * i / 12; g = f(a)[0]; q = _m.radians(g); y = c * (1 - _m.cos(q)) + alto * _m.sin(_m.pi * i / 12); s = c * _m.sin(q); v = [0, 0, 0]; v[eixo] = g; R.append((round(a, 3), tuple(v))); P.append((round(a, 3), (0, y, s) if eixo == 0 else (-s, y, 0)))
    return {'root': R, 'root@': P}
ENCOLHE = dict(rightArm=(-64, 0, -14), leftArm=(-64, 0, 14), rightLeg=(-108, 0, 4), leftLeg=(-108, 0, -4), body=(26, 0, 0), head=(22, 0, 0))
def tudo():
    A = {}; s = f"math.sin({L}*"; bob = f"math.cos({M}*76)"; pas = f"math.sin({M}*38.17)"
    # ---- jeito de ficar, andar e correr
    A['parado'] = laco(root=dict(p=(0, f"{s}90)*.08", 0)), body=dict(r=(f"1.5+{s}90)*1.2", f"-7+{s}45)*1.5", 0)), head=dict(r=(f"-1.5-{s}90)*1.2", f"7-{s}45)*1.5", 0)), rightArm=dict(r=(f"-9+{s}90+30)*2", 0, f"7+{s}90)*2")), leftArm=dict(r=(f"-24+{s}90)*2", 0, f"-9-{s}90)*2")), rightLeg=dict(r=(3, 9, 3)), leftLeg=dict(r=(-5, -9, -3)))
    A['andar'] = laco(root=dict(p=(0, f"{bob}*.35", 0), r=(0, 0, f"{pas}*1.2")), body=dict(r=(f"4+{bob}*1.4", f"{pas}*7", f"{pas}*-1.6")), head=dict(r=(f"-4-{bob}*1.4", f"{pas}*-7", 0)), rightArm=dict(r=(f"{T}*.45-6", 0, f"7+{bob}*2")), leftArm=dict(r=(f"-{T}*.45-26", f"{pas}*10", f"-6-{bob}*2")), rightLeg=dict(r=(f"-{T}*.35", 0, 1.5)), leftLeg=dict(r=(f"{T}*.35", 0, -1.5)))
    A['correr'] = laco(root=dict(p=(0, f"math.abs({pas})*1.1-.8", 0), r=(f"6", 0, f"{pas}*2.4")), waist=dict(r=(f"24+{bob}*3", f"{pas}*6", 0)), head=dict(r=(f"-27-{bob}*3", f"{pas}*-6", 0)), rightArm=dict(r=(f"{T}+48+{bob}*6", 0, f"15+{pas}*5")), leftArm=dict(r=(f"-{T}+48-{bob}*6", 0, f"-15+{pas}*5")), rightLeg=dict(r=(f"{T}*.25-6", 0, 0)), leftLeg=dict(r=(f"-{T}*.25-6", 0, 0)))
    # ---- furia: corre de quatro, maos e pes no chao, como quem tem a fera dentro
    g = f"math.sin({M}*30)"; h = f"math.sin({M}*30-70)"
    A['quatro'] = laco(root=dict(p=(0, f"-5.5+math.max(0,{g})*3.4", 0), r=(f"{g}*7", 0, 0)), waist=dict(r=(f"72+{h}*9", 0, 0)), head=dict(r=(f"-66-{h}*9", 0, 0)), rightArm=dict(r=(f"{T}-78+{h}*46", 0, f"8")), leftArm=dict(r=(f"-{T}-78+math.sin({M}*30-95)*46", 0, "-8")), rightLeg=dict(r=(f"-{T}*1.4+14+math.sin({M}*30+110)*52", 0, 5)), leftLeg=dict(r=(f"{T}*1.4+14+math.sin({M}*30+80)*52", 0, -5)))
    A['quatro_parado'] = laco(root=dict(p=(0, f"-5.5+{s}110)*.3", 0)), waist=dict(r=(f"64+{s}110)*2.5", f"{s}50)*5", 0)), head=dict(r=(f"-58-{s}110)*2.5", f"{s}70)*9", f"{s}60)*5")), rightArm=dict(r=(f"-74+{s}110)*2", 0, 14)), leftArm=dict(r=(f"-60-{s}110)*2", 0, -14)), rightLeg=dict(r=(-46, 0, 12)), leftLeg=dict(r=(34, 0, -12)))
    A['rugido'] = quadros(dict(body=[(.3, (-24, 0, 0)), (1.2, (-22, 0, 0))], head=[(.3, (-30, 0, 0)), (.5, (-28, 6, 5)), (.7, (-30, -6, -5)), (.9, (-28, 6, 5)), (1.2, (-28, 0, 0))], rightArm=[(.3, (24, 0, 62)), (1.2, (20, 0, 58))], leftArm=[(.3, (24, 0, -62)), (1.2, (20, 0, -58))], rightLeg=[(.3, (0, 0, 14)), (1.2, (0, 0, 14))], leftLeg=[(.3, (0, 0, -14)), (1.2, (0, 0, -14))]), 1.6)
    # ---- espada
    A['estocada'] = quadros(dict(body=[(.14, (2, 62, 0)), (.24, (16, -38, 0)), (.42, (16, -40, 0))], head=[(.14, (0, -56, 0)), (.24, (-12, 36, 0)), (.42, (-12, 36, 0))], rightArm=[(.14, (-20, 60, 40)), (.24, (-92, -34, 0)), (.42, (-92, -34, 0))], leftArm=[(.14, (-80, 30, 0)), (.24, (30, 0, -34)), (.42, (30, 0, -34))], rightLeg=[(.14, (10, 0, 0)), (.24, (-50, 0, 0)), (.42, (-50, 0, 0))], leftLeg=[(.14, (0, 0, 0)), (.24, (46, 0, 0)), (.42, (46, 0, 0))]), .6)
    A['iai'] = quadros({'root@': [(.3, (0, -4, 0)), (.7, (0, -4.4, 0)), (.78, (0, -2, 0)), (1.1, (0, -2, 0))], 'body': [(.3, (30, 54, 0)), (.7, (34, 60, 0)), (.78, (14, -62, 0)), (1.1, (14, -64, 0))], 'head': [(.3, (-24, -48, 0)), (.7, (-28, -52, 0)), (.78, (-12, 54, 0)), (1.1, (-12, 54, 0))], 'rightArm': [(.3, (-36, 74, 0)), (.7, (-34, 80, 0)), (.78, (-92, -50, 60)), (1.1, (-88, -56, 66))], 'leftArm': [(.3, (-24, -10, 0)), (.7, (-24, -10, 0)), (.78, (34, 0, -40)), (1.1, (34, 0, -40))], 'rightLeg': [(.3, (-60, 0, 6)), (.7, (-62, 0, 6)), (.78, (-46, 0, 6)), (1.1, (-46, 0, 6))], 'leftLeg': [(.3, (40, 0, -6)), (.7, (42, 0, -6)), (.78, (44, 0, -6)), (1.1, (44, 0, -6))]}, 1.35)
    A['danca'] = quadros({'root': [(.15, (0, -120, 0)), (.3, (0, -300, 0)), (.45, (0, -480, 0)), (.6, (0, -660, 0)), (.75, (0, -720, 0)), (.9, (0, -720, 0))], 'root@': [(.3, (0, 4, 0)), (.6, (0, 5, 0)), (.75, (0, -1, 0))], 'rightArm': [(.15, (-90, 0, 70)), (.6, (-130, 0, 60)), (.75, (-40, -30, 0))], 'leftArm': [(.15, (-60, 0, -80)), (.6, (-100, 0, -70)), (.75, (20, 0, -50))], 'body': [(.3, (16, 0, 8)), (.6, (-10, 0, -8)), (.75, (30, 0, 0))], 'rightLeg': [(.3, (30, 0, 12)), (.6, (-30, 0, 10)), (.75, (-40, 0, 6))], 'leftLeg': [(.3, (-40, 0, -8)), (.6, (30, 0, -10)), (.75, (36, 0, -6))]}, 1., fim={'root': (0, -720, 0)})
    A['guarda'] = quadros(dict(body=[(.12, (4, 24, 0)), (.5, (4, 24, 0))], rightArm=[(.12, (-96, -46, 0)), (.5, (-96, -46, 0))], leftArm=[(.12, (-88, 40, 0)), (.5, (-88, 40, 0))], rightLeg=[(.12, (-14, 0, 6)), (.5, (-14, 0, 6))], leftLeg=[(.12, (16, 0, -6)), (.5, (16, 0, -6))]), .7)
    # ---- com a espada na mao: guarda, passo e corrida de espadachim
    A['esp_parado'] = laco(root=dict(p=(0, f"-.9+{s}80)*.18", 0)), body=dict(r=(f"5+{s}80)*1.4", f"-24+{s}40)*1.6", 0)), head=dict(r=(f"-4-{s}80)*1.4", f"23-{s}40)*1.6", 0)), rightArm=dict(r=(f"-52+{s}80+20)*2.4", f"-20+{s}40)*2", 6)), leftArm=dict(r=(f"-48+{s}80)*2.4", f"38", 0)), rightLeg=dict(r=(-20, 12, 5)), leftLeg=dict(r=(20, -16, -5)))
    A['esp_andar'] = laco(root=dict(p=(0, f"-.7+{bob}*.4", 0)), body=dict(r=(f"7+{bob}*1.6", f"-20+{pas}*5", 0)), head=dict(r=(f"-6-{bob}*1.6", f"19-{pas}*5", 0)), rightArm=dict(r=(f"{T}-34+{pas}*6", 4, f"16+{bob}*2")), leftArm=dict(r=(f"-{T}*.6-20", f"16", -10)), rightLeg=dict(r=(f"-{T}*.3-3", 4, 2)), leftLeg=dict(r=(f"{T}*.3+3", -4, -2)))
    A['esp_correr'] = laco(root=dict(p=(0, f"math.abs({pas})*1.4-1.8", 0), r=(8, 0, f"{pas}*3")), waist=dict(r=(f"31+{bob}*3", f"-14+{pas}*5", 0)), head=dict(r=(f"-36-{bob}*3", f"14-{pas}*5", 0)), rightArm=dict(r=(f"{T}+56+{bob}*7", -10, f"26+{pas}*6")), leftArm=dict(r=(f"-{T}+34-{bob}*6", 0, f"-34+{pas}*6")), rightLeg=dict(r=(f"-{T}*.35-8", 0, 2)), leftLeg=dict(r=(f"{T}*.35-8", 0, -2)))
    # ---- desvios
    A['desvio1'] = quadros({'root@': [(.08, (0, -2, 0)), (.3, (0, 15, 0)), (.5, (0, 2, 0)), (.6, (0, -3, 0))], 'root': [(.08, (0, 0, 0)), (.5, (-360, 0, 0)), (.7, (-360, 0, 0))], 'rightArm': [(.15, (-160, 0, -20)), (.45, (-150, 0, -30)), (.6, (-30, 0, 30))], 'leftArm': [(.15, (-160, 0, 20)), (.45, (-150, 0, 30)), (.6, (-30, 0, -30))], 'rightLeg': [(.3, (-70, 0, 0)), (.6, (-30, 0, 6))], 'leftLeg': [(.3, (-54, 0, 0)), (.6, (22, 0, -6))]}, .8, fim={'root': (-360, 0, 0)})   # mortal para tras
    A['desvio2'] = quadros({'root': [(.12, (0, 120, 10)), (.26, (0, 260, 12)), (.4, (0, 360, 0)), (.5, (0, 360, 0))], 'root@': [(.2, (0, 1.6, 0)), (.4, (0, -1.4, 0))], 'body': [(.12, (14, 0, 0)), (.4, (8, 0, 0))], 'rightArm': [(.2, (-20, 0, 74)), (.4, (-10, 0, 40))], 'leftArm': [(.2, (-20, 0, -74)), (.4, (-10, 0, -40))], 'rightLeg': [(.2, (-24, 0, 6))], 'leftLeg': [(.2, (28, 0, -6))]}, .6, fim={'root': (0, 360, 0)})   # giro de lado, manga voando
    A['desvio3'] = quadros({'root@': [(.14, (0, -3, -4)), (.5, (0, -3.4, -4))], 'waist': [(.14, (-68, 0, 0)), (.5, (-72, 0, 0))], 'head': [(.14, (-14, 0, 0)), (.5, (-16, 0, 0))], 'rightArm': [(.14, (-30, 0, 70)), (.5, (-36, 0, 80))], 'leftArm': [(.14, (-30, 0, -70)), (.5, (-36, 0, -80))], 'rightLeg': [(.14, (-28, 0, 8)), (.5, (-30, 0, 8))], 'leftLeg': [(.14, (-20, 0, -8)), (.5, (-22, 0, -8))]}, .85)   # dobra as costas e o golpe passa por cima
    A['desvio4'] = quadros({'root@': [(.1, (0, -7, 0)), (.42, (0, -7.4, 0))], 'root': [(.1, (-22, 28, 0)), (.42, (-24, 30, 0))], 'body': [(.1, (18, 0, 0)), (.42, (18, 0, 0))], 'rightArm': [(.1, (20, 0, 60)), (.42, (24, 0, 64))], 'leftArm': [(.1, (-50, 0, -30)), (.42, (-54, 0, -34))], 'rightLeg': [(.1, (-74, 0, 6)), (.42, (-76, 0, 6))], 'leftLeg': [(.1, (-24, 0, -20)), (.42, (-22, 0, -22))]}, .7)   # desliza por baixo
    A['desvio5'] = quadros({'root': [(.1, (0, 0, -24)), (.22, (0, 60, -30)), (.36, (0, 0, 14))], 'body': [(.1, (0, -30, 0)), (.3, (0, 24, 0))], 'head': [(.1, (0, 20, 20)), (.3, (0, -16, -10))], 'rightArm': [(.1, (-60, 0, 20)), (.3, (-20, 0, 34))], 'leftArm': [(.1, (-70, 30, 0)), (.3, (-20, 0, -30))], 'rightLeg': [(.1, (0, 0, 26)), (.3, (0, 0, 4))], 'leftLeg': [(.1, (0, 0, 4)), (.3, (0, 0, -22))]}, .5)   # passo fantasma
    A['aparar1'] = quadros(dict(body=[(.08, (2, 26, 0)), (.3, (4, 30, 0))], head=[(.08, (0, -22, 0)), (.3, (0, -24, 0))], rightArm=[(.08, (-116, -58, 0)), (.16, (-124, -66, 0)), (.3, (-112, -54, 0))], leftArm=[(.08, (-96, 34, 0)), (.3, (-98, 36, 0))], rightLeg=[(.08, (-22, 0, 6)), (.3, (-22, 0, 6))], leftLeg=[(.08, (24, 0, -6)), (.3, (24, 0, -6))]), .5)
    A['aparar2'] = quadros(dict(body=[(.08, (0, -34, 0)), (.3, (0, -38, 0))], head=[(.08, (0, 30, 0)), (.3, (0, 32, 0))], rightArm=[(.08, (-70, 30, 40)), (.16, (-60, 42, 50)), (.3, (-72, 30, 40))], leftArm=[(.08, (14, 0, -30)), (.3, (16, 0, -34))], rightLeg=[(.08, (20, 0, 6)), (.3, (20, 0, 6))], leftLeg=[(.08, (-24, 0, -6)), (.3, (-24, 0, -6))]), .5)
    # ---- pulo, queda e pouso
    A['pulo'] = quadros(dict(body=[(.12, (-12, 0, 0)), (.4, (6, 0, 0))], head=[(.12, (-10, 0, 0)), (.4, (-4, 0, 0))], rightArm=[(.12, (-58, 0, 34)), (.4, (-14, 0, 58))], leftArm=[(.12, (36, 0, -40)), (.4, (-8, 0, -62))], rightLeg=[(.12, (-64, 0, 4)), (.4, (-44, 0, 4))], leftLeg=[(.12, (30, 0, -4)), (.4, (18, 0, -4))]), .75)
    # ---- os desvios novos, mais soltos e com o corpo inteiro
    E_ = lambda a, b, **m: {k: [(a, v), (b, v)] for k, v in {**ENCOLHE, **m}.items()}
    A['desvio6'] = quadros({**mortal([(.06, 0), (.3, -200), (.5, -360)], 0, 6), 'waist': [(.14, (0, 90, 0)), (.32, (0, 230, 0)), (.5, (0, 360, 0))], 'rightArm': [(.14, (-150, 0, -10)), (.34, (-40, 0, -40)), (.56, (-20, 0, 60))], 'leftArm': [(.14, (-150, 0, 10)), (.34, (-40, 0, 40)), (.56, (-20, 0, -60))], 'rightLeg': [(.2, (-20, 0, 4)), (.56, (-46, 0, 8))], 'leftLeg': [(.2, (-12, 0, -4)), (.56, (24, 0, -8))]}, .82, fim={'root': (-360, 0, 0), 'waist': (0, 360, 0)})   # mortal para tras com parafuso
    A['desvio7'] = quadros({**mortal([(.05, 0), (.28, 190), (.46, 360)], 2, 3), 'rightArm': [(.1, (0, 0, 150)), (.4, (0, 0, 160)), (.54, (-10, 0, 40))], 'leftArm': [(.1, (0, 0, -150)), (.4, (0, 0, -160)), (.54, (-10, 0, -40))], 'rightLeg': [(.2, (0, 0, 50)), (.36, (0, 0, 44)), (.54, (-14, 0, 8))], 'leftLeg': [(.2, (0, 0, -50)), (.36, (0, 0, -44)), (.54, (18, 0, -8))]}, .74, fim={'root': (0, 0, 360)})   # estrela sem as maos
    A['desvio8'] = quadros({'root@': [(.1, (0, -8, 0)), (.44, (0, -8.4, 0)), (.6, (0, -2, 0))], 'root': [(.1, (0, 60, 0)), (.3, (0, 230, 0)), (.48, (0, 360, 0)), (.6, (0, 360, 0))], 'body': [(.1, (30, 0, -8)), (.44, (26, 0, 8))], 'head': [(.1, (-24, 0, 0)), (.44, (-20, 0, 0))], 'rightLeg': [(.1, (-88, 0, 34)), (.44, (-86, 0, 38))], 'leftLeg': [(.1, (-60, 24, -8)), (.44, (-58, 20, -8))], 'rightArm': [(.1, (30, 0, 74)), (.44, (24, 0, 84))], 'leftArm': [(.1, (-20, 0, -80)), (.44, (-10, 0, -70))]}, .78, fim={'root': (0, 360, 0)})   # gira colado no chao, perna esticada
    A['desvio9'] = quadros({'root@': [(.08, (0, -2, 0)), (.24, (0, 21, 0)), (.42, (0, 17, 0)), (.58, (0, -3, 0))], 'root': [(.16, (60, 0, 0)), (.24, (80, 0, 0)), (.42, (72, 0, 0)), (.58, (0, 0, 0))], 'waist': [(.1, (0, 0, 0)), (.27, (0, 180, 0)), (.46, (0, 360, 0)), (.58, (0, 360, 0))], 'rightArm': [(.2, (-24, 0, 12)), (.44, (-20, 0, 14)), (.58, (-34, 0, 60))], 'leftArm': [(.2, (-24, 0, -12)), (.44, (-20, 0, -14)), (.58, (-34, 0, -60))], 'rightLeg': [(.24, (6, 0, 3)), (.58, (-60, 0, 6))], 'leftLeg': [(.24, (-4, 0, -3)), (.58, (20, 0, -6))]}, .86, fim={'waist': (0, 360, 0)})   # deita no ar e gira como broca
    A['desvio10'] = quadros({'waist': [(.09, (-4, -52, 0)), (.34, (-6, -56, 0))], 'head': [(.09, (6, 34, 16)), (.34, (4, 38, 18))], 'root@': [(.09, (3, -1, 0)), (.34, (3.4, -1.2, 0))], 'rightArm': [(.09, (14, 0, 10)), (.34, (16, 0, 12))], 'leftArm': [(.09, (18, 0, -8)), (.34, (22, 0, -10))], 'rightLeg': [(.09, (16, 0, 8)), (.34, (16, 0, 8))], 'leftLeg': [(.09, (-14, 0, -6)), (.34, (-14, 0, -6))]}, .56)   # so um passo: o golpe passa rente ao rosto
    A['desvio11'] = quadros({'waist': [(.09, (-26, 24, 0)), (.32, (-30, 28, 0))], 'head': [(.09, (-10, -20, -10)), (.32, (-12, -24, -12))], 'root@': [(.09, (0, -1.4, 3)), (.32, (0, -1.6, 3.6))], 'rightArm': [(.09, (34, 0, -14)), (.32, (38, 0, -16))], 'leftArm': [(.09, (34, 0, 14)), (.32, (38, 0, 16))], 'rightLeg': [(.09, (-22, 0, 3)), (.32, (-24, 0, 3))], 'leftLeg': [(.09, (20, 0, -4)), (.32, (22, 0, -4))]}, .54)   # inclina com as maos nas costas
    A['desvio12'] = quadros({'root@': [(.12, (0, -11, 0)), (.42, (0, -11.4, 0)), (.6, (0, -3, 0))], 'waist': [(.12, (-34, 0, 0)), (.42, (-40, 14, 0)), (.6, (6, 0, 0))], 'head': [(.12, (18, 0, 0)), (.42, (20, 0, 0))], 'rightLeg': [(.12, (-86, 0, 5)), (.42, (-87, 0, 5)), (.6, (-40, 0, 5))], 'leftLeg': [(.12, (-66, 0, -26)), (.42, (-64, 0, -30)), (.6, (10, 0, -6))], 'rightArm': [(.12, (40, 0, 50)), (.42, (46, 0, 56))], 'leftArm': [(.12, (-120, 0, -20)), (.42, (-130, 0, -26))]}, .8)   # rasteira de joelho, espinha para tras
    # ---- subir, rastejar, mortais
    A['escalar'] = laco(body=dict(r=("14", f"{s}900)*9", f"{s}900)*4")), head=dict(r=("-34", 0, 0)), rightArm=dict(r=(f"-138+{s}900)*42", 0, 6)), leftArm=dict(r=(f"-138-{s}900)*42", 0, -6)), rightLeg=dict(r=(f"-46-{s}900)*46", 0, 5)), leftLeg=dict(r=(f"-46+{s}900)*46", 0, -5)))
    A['escala_fim'] = quadros({'body': [(.1, (40, 0, 0)), (.3, (18, 0, 0))], 'rightArm': [(.08, (-70, 0, 20)), (.26, (28, 0, 24))], 'leftArm': [(.08, (-70, 0, -20)), (.26, (28, 0, -24))], 'rightLeg': [(.14, (-104, 0, 10)), (.34, (-30, 0, 4))], 'leftLeg': [(.14, (-86, 0, -10)), (.34, (22, 0, -4))]}, .5)
    A['rastejar'] = laco(root=dict(r=("88", 0, f"math.sin({M}*150)*4"), p=(0, 2.6, 15)), head=dict(r=("-64", f"math.sin({M}*150)*8", 0)), rightArm=dict(r=(f"-158+math.sin({M}*150)*34", 0, "22")), leftArm=dict(r=(f"-158-math.sin({M}*150)*34", 0, "-22")), rightLeg=dict(r=(f"-6-math.sin({M}*150)*12", 0, f"16+math.sin({M}*150)*14")), leftLeg=dict(r=(f"-6+math.sin({M}*150)*12", 0, f"-16+math.sin({M}*150)*14")))
    A['rasteira'] = quadros({'root@': [(.1, (0, -10.5, 0)), (.5, (0, -11, 0))], 'waist': [(.1, (-46, 0, 0)), (.5, (-52, 0, 0))], 'head': [(.1, (34, 0, 0)), (.5, (36, 0, 0))], 'rightLeg': [(.1, (-88, 0, 4)), (.5, (-88, 0, 4))], 'leftLeg': [(.1, (-60, 0, -20)), (.5, (-58, 0, -22))], 'rightArm': [(.1, (36, 0, 40)), (.5, (40, 0, 44))], 'leftArm': [(.1, (30, 0, -46)), (.5, (34, 0, -50))]}, .7)
    A['mortal_frente'] = quadros({**mortal([(.04, 0), (.24, 200), (.46, 360)], 0, 4), **E_(.12, .32)}, .66, fim={'root': (360, 0, 0)})
    A['mortal_tras'] = quadros({**mortal([(.04, 0), (.26, -190), (.48, -360)], 0, 5), 'rightArm': [(.12, (-164, 0, -8)), (.4, (-90, 0, 20))], 'leftArm': [(.12, (-164, 0, 8)), (.4, (-90, 0, -20))], 'rightLeg': [(.16, (-30, 0, 3)), (.36, (-70, 0, 4))], 'leftLeg': [(.16, (-10, 0, -3)), (.36, (-52, 0, -4))], 'body': [(.14, (-20, 0, 0)), (.36, (12, 0, 0))]}, .7, fim={'root': (-360, 0, 0)})
    for n_, g_ in (('e', -360), ('d', 360)): A['mortal_' + n_] = quadros({**mortal([(.04, 0), (.25, g_ * .54), (.46, g_)], 2, 4), **E_(.12, .32, rightArm=(-30, 0, 70), leftArm=(-30, 0, -70), body=(14, 0, 0))}, .68, fim={'root': (0, 0, g_)})
    A['rolar'] = quadros({**mortal([(.03, 0), (.22, 190), (.42, 360)], 0, 0, 8), **E_(.05, .34)}, .64, fim={'root': (360, 0, 0)})
    A['pulo_duplo'] = quadros({'root': [(.06, (0, 0, 0)), (.42, (360, 0, 0)), (.5, (360, 0, 0))], 'root@': [(.2, (0, 12, 0)), (.42, (0, 2, 0))], 'body': [(.2, (34, 0, 0))], 'head': [(.2, (20, 0, 0))], 'rightArm': [(.2, (-70, 0, 0)), (.42, (-30, 0, 70))], 'leftArm': [(.2, (-70, 0, 0)), (.42, (-30, 0, -70))], 'rightLeg': [(.2, (-104, 0, 0)), (.42, (-20, 0, 6))], 'leftLeg': [(.2, (-104, 0, 0)), (.42, (20, 0, -6))]}, .62, fim={'root': (360, 0, 0)})
    A['queda'] = laco(body=dict(r=(f"10+{s}200)*2", 0, 0)), head=dict(r=("6", 0, 0)), rightArm=dict(r=(f"-20+{s}420)*7", 0, f"104+{s}360)*9")), leftArm=dict(r=(f"-20+{s}420+60)*7", 0, f"-104-{s}360)*9")), rightLeg=dict(r=(f"-34+{s}240)*8", 0, 5)), leftLeg=dict(r=(f"20-{s}240)*8", 0, -5)))
    A['pouso'] = quadros({'root@': [(.08, (0, -6, 0)), (.26, (0, -6, 0))], 'body': [(.08, (34, 0, 0)), (.26, (30, 0, 0))], 'head': [(.08, (-14, 0, 0)), (.26, (-24, 0, 0))], 'rightArm': [(.08, (-62, 0, 6)), (.26, (-58, 0, 6))], 'leftArm': [(.08, (40, 0, -50)), (.26, (36, 0, -46))], 'rightLeg': [(.08, (-70, 0, 6)), (.26, (-68, 0, 6))], 'leftLeg': [(.08, (34, 0, -6)), (.26, (34, 0, -6))]}, .55)   # um joelho no chao, mao aberta
    # ---- no ar
    A['pairar'] = laco(root=dict(p=(0, f"{s}100)*1.3", 0), r=(f"-4+{s}50)*2", 0, f"{s}62)*2")), body=dict(r=(f"-5+{s}100)*2", 0, 0)), head=dict(r=(f"4-{s}100)*2", 0, 0)), rightArm=dict(r=(f"{T}-14+{s}100+30)*4", -14, f"30+{s}100)*6")), leftArm=dict(r=(f"-{T}-14+{s}100+30)*4", 14, f"-30-{s}100)*6")), rightLeg=dict(r=(f"-{T}*1.4+12+{s}100)*5", 0, 4)), leftLeg=dict(r=(f"{T}*1.4-26+{s}100+50)*5", 0, -3)))
    A['voar_rapido'] = laco(root=dict(p=(0, f"{s}140)*.6", 0), r=(0, 0, f"-math.clamp(q.yaw_speed*.4,-26,26)")), waist=dict(r=(f"74+{s}140)*2", 0, 0)), head=dict(r=(f"-66-{s}140)*2", 0, 0)), rightArm=dict(r=(f"{T}+26+{s}260)*3", 0, f"14+{s}210)*3")), leftArm=dict(r=(f"-{T}+26+{s}260)*3", 0, f"-14-{s}210)*3")), rightLeg=dict(r=(f"-{T}*1.4+66+{s}230)*5", 0, 2)), leftLeg=dict(r=(f"{T}*1.4+66-{s}230)*5", 0, -2)))
    A['mergulho'] = laco(root=dict(r=(38, 0, 0)), waist=dict(r=(84, 0, 0)), head=dict(r=(-60, 0, 0)), rightArm=dict(r=(f"{T}+10", 0, 5)), leftArm=dict(r=(f"-{T}+10", 0, -5)), rightLeg=dict(r=(f"-{T}*1.4+82", 0, 1)), leftLeg=dict(r=(f"{T}*1.4+82", 0, -1)))
    A['pirueta'] = quadros({'root': [(.1, (0, 0, 40)), (.6, (0, 0, 360)), (.7, (0, 0, 360))], 'rightArm': [(.2, (0, 0, 12)), (.6, (0, 0, 60))], 'leftArm': [(.2, (0, 0, -12)), (.6, (0, 0, -60))]}, .8, fim={'root': (0, 0, 360)})
    A['abrir_asas'] = quadros({'root@': [(.25, (0, -4, 0)), (.45, (0, 3, 0)), (.9, (0, 1, 0))], 'body': [(.25, (34, 0, 0)), (.45, (-20, 0, 0)), (.9, (-14, 0, 0))], 'head': [(.25, (20, 0, 0)), (.45, (-20, 0, 0)), (.9, (-12, 0, 0))], 'rightArm': [(.25, (-64, -50, 0)), (.45, (-10, 0, 84)), (.9, (-6, 0, 70))], 'leftArm': [(.25, (-64, 50, 0)), (.45, (-10, 0, -84)), (.9, (-6, 0, -70))], 'rightLeg': [(.25, (-40, 0, 4)), (.45, (0, 0, 6))], 'leftLeg': [(.25, (30, 0, -4)), (.45, (0, 0, -6))]}, 1.2)
    A['nada'] = laco(rightItem=dict(r=(0, 0, 0)))
    # ---- poderes
    A['conjurar'] = quadros(dict(body=[(.2, (-8, 0, 0)), (.7, (-10, 0, 0))], head=[(.2, (-14, 0, 0)), (.7, (-16, 0, 0))], rightArm=[(.2, (-150, 0, -26)), (.7, (-156, 0, -34))], leftArm=[(.2, (-150, 0, 26)), (.7, (-156, 0, 34))]), 1.)
    A['apontar'] = quadros(dict(body=[(.12, (4, -24, 0)), (.45, (4, -24, 0))], head=[(.12, (-4, 22, 0)), (.45, (-4, 22, 0))], rightArm=[(.12, (-94, 10, 0)), (.45, (-92, 10, 0))], leftArm=[(.12, (20, 0, -18)), (.45, (20, 0, -18))]), .65)
    A['bater'] = quadros({'root@': [(.15, (0, 2, 0)), (.28, (0, -5, 0)), (.6, (0, -5, 0))], 'body': [(.15, (-14, 0, 0)), (.28, (46, 0, 0)), (.6, (44, 0, 0))], 'head': [(.28, (-34, 0, 0)), (.6, (-32, 0, 0))], 'rightArm': [(.15, (-150, 0, 20)), (.28, (-74, 0, 10)), (.6, (-74, 0, 10))], 'leftArm': [(.15, (-150, 0, -20)), (.28, (-74, 0, -10)), (.6, (-74, 0, -10))], 'rightLeg': [(.28, (-64, 0, 8)), (.6, (-64, 0, 8))], 'leftLeg': [(.28, (36, 0, -8)), (.6, (36, 0, -8))]}, .85)
    A['selo'] = quadros(dict(body=[(.2, (6, 0, 0)), (1.6, (6, 0, 0))], head=[(.2, (10, 0, 0)), (1.2, (10, 0, 0)), (1.5, (-14, 0, 0)), (1.8, (-14, 0, 0))], rightArm=[(.2, (-86, -38, 0)), (1.2, (-88, -38, 0)), (1.5, (-160, 0, -40)), (1.8, (-160, 0, -44))], leftArm=[(.2, (-86, 38, 0)), (1.2, (-88, 38, 0)), (1.5, (-160, 0, 40)), (1.8, (-160, 0, 44))]), 2.1)
    A['surgir'] = quadros({'root@': [(.08, (0, -7, 0)), (.3, (0, 2, 0))], 'root': [(.08, (0, 180, 0)), (.3, (0, 360, 0)), (.44, (0, 360, 0))], 'rightArm': [(.08, (0, 0, 20)), (.3, (-30, 0, 70))], 'leftArm': [(.08, (0, 0, -20)), (.3, (-30, 0, -70))]}, .45, fim={'root': (0, 360, 0)})
    # ele vira a propria lamina: junta as maos no alto, sobe girando e se desfaz
    A['virar_lamina'] = quadros({'root@': [(.16, (0, -5, 0)), (.5, (0, 9, 0)), (.86, (0, 20, 0))], 'root': [(.16, (0, -40, 0)), (.86, (0, 1080, 0))], 'body': [(.16, (24, 0, 0)), (.45, (-8, 0, 0))], 'head': [(.16, (16, 0, 0)), (.45, (-30, 0, 0))], 'rightArm': [(.16, (-40, -30, 0)), (.45, (-178, 0, -13))], 'leftArm': [(.16, (-40, 30, 0)), (.45, (-178, 0, 13))], 'rightLeg': [(.16, (-30, 0, 0)), (.45, (6, 0, -3))], 'leftLeg': [(.16, (30, 0, 0)), (.45, (6, 0, 3))]}, .9, fim={'root': (0, 1080, 0)})
    # trocar de respiracao: a katana em pe na frente do rosto, o folego entra, e um corte limpo de lado
    A['respira'] = quadros({'root@': [(.3, (0, -.6, 0)), (.8, (0, .5, 0)), (1.05, (0, -2, 0))], 'body': [(.3, (4, -12, 0)), (.8, (-8, -12, 0)), (1.02, (10, 40, 0)), (1.2, (10, 42, 0))], 'head': [(.3, (14, 10, 0)), (.8, (-8, 10, 0)), (1.02, (-8, -36, 0)), (1.2, (-8, -38, 0))], 'rightArm': [(.3, (-76, -34, 0)), (.8, (-86, -34, 0)), (1.02, (-60, 60, 30)), (1.2, (-56, 62, 34))], 'leftArm': [(.3, (-74, 40, 0)), (.8, (-84, 40, 0)), (1.02, (20, 0, -50)), (1.2, (22, 0, -52))], 'rightItem': [(.3, (-34, 0, 0)), (.8, (-34, 0, 0)), (1.02, (16, 0, 0)), (1.2, (16, 0, 0))], 'rightLeg': [(.8, (4, 0, 3)), (1.05, (22, 0, 5))], 'leftLeg': [(.8, (-4, 0, -3)), (1.05, (-26, 0, -5))]}, 1.6)
    # no chapeu voador (o jogo o senta: -81 nas pernas, 18 para fora, -36 nos bracos; aqui isso e desfeito para o corpo relaxar)
    resp = f"{s}55)"; bal = f"{s}38)"
    base = lambda y=0., z=-16.: dict(r=(-84, f"{bal}*1.5", f"{bal}*2.5"), p=(0, f"{y}+{resp}*.25", z))
    A['deitar'] = laco(root=base(), body=dict(r=(f"-3+{resp}*1.6", 0, 0)), head=dict(r=(f"26+{resp}*1.5", f"{bal}*5", 8)), rightArm=dict(r=("36-172", 22, 40)), leftArm=dict(r=("36-172", -22, -40)), rightLeg=dict(r=(f"81-24", -18, -3)), leftLeg=dict(r=(f"81-46+math.sin({L}*150)*5", 18, f"16+math.sin({L}*150)*4")))   # maos atras da cabeca, perna cruzada balancando o pe
    A['deitar_lado'] = laco(root=dict(r=(-84, 0, f"72+{bal}*2"), p=(0, f"1.6+{resp}*.25", -16)), body=dict(r=(f"10+{resp}*1.8", 0, 0)), head=dict(r=(f"16+{resp}*1.2", 0, 14)), rightArm=dict(r=("36-118", 40, 0)), leftArm=dict(r=(f"36-22+{resp}*2", 6, 8)), rightLeg=dict(r=(81 - 34, -18, 0)), leftLeg=dict(r=(81 - 62, 18, 0)))   # de ladinho, encolhido
    A['deitar_esparramado'] = laco(root=base(.4), body=dict(r=(f"-2+{resp}*2.2", 0, 0)), head=dict(r=(f"6+{resp}*1.2", 26, 12)), rightArm=dict(r=(f"36+8+{bal}*3", 0, f"78+{resp}*2")), leftArm=dict(r=(f"36+22+{bal}*5", 0, -96)), rightLeg=dict(r=(81 - 6, -18, 24)), leftLeg=dict(r=(f"81+8+{bal}*6", 18, -20)))   # todo largado, braco pendurado
    A['deitar_sentado'] = laco(root=dict(r=(-24, 0, f"{bal}*2"), p=(0, f"-3+{resp}*.2", -2)), body=dict(r=(f"-6+{resp}*1.2", 0, 0)), head=dict(r=(f"-10+{resp}*1.5", f"{s}26)*14", 5)), rightArm=dict(r=("36+48", 0, 20)), leftArm=dict(r=("36+44", 0, -20)), rightLeg=dict(r=(f"10", -10, 0)), leftLeg=dict(r=(f"44+math.sin({L}*95)*14", 0, 0)))   # recostado nas maos, uma perna balancando para fora
    A['deitar_bruco'] = laco(root=dict(r=(84, 0, f"{bal}*2"), p=(0, f"1+{resp}*.2", 15)), body=dict(r=(-14, 0, 0)), head=dict(r=(f"-58+{resp}*2", f"{s}30)*12", f"{s}44)*6")), rightArm=dict(r=("36-160", 0, 24)), leftArm=dict(r=("36-160", 0, -24)), rightLeg=dict(r=(f"81+34+math.sin({L}*120)*26", -18, 0)), leftLeg=dict(r=(f"81+34-math.sin({L}*120)*26", 18, 0)))   # de brucos, queixo na mao, pes balancando
    A['espreguica'] = quadros(dict(body=[(.6, (-14, 0, 0)), (1.6, (-16, 0, 4)), (2.2, (-10, 0, -4))], head=[(.6, (-22, 0, 0)), (1.6, (-26, 8, 0))], rightArm=[(.6, (-10, 0, -22)), (1.6, (-14, 0, -30))], leftArm=[(.6, (-10, 0, 22)), (1.6, (-14, 0, 30))], rightLeg=[(.6, (24, 0, 0)), (1.6, (28, 0, 0))], leftLeg=[(.6, (44, 0, 0)), (1.6, (48, 0, -8))]), 2.8)
    A['lancar_chapeu'] = quadros(dict(body=[(.14, (4, 58, 0)), (.26, (10, -50, 0)), (.42, (10, -52, 0))], head=[(.14, (0, -50, 0)), (.26, (-6, 46, 0)), (.42, (-6, 46, 0))], rightArm=[(.14, (-150, 60, 0)), (.26, (-88, -60, 0)), (.42, (-70, -66, 0))], leftArm=[(.14, (-30, 0, -30)), (.26, (24, 0, -50)), (.42, (24, 0, -50))], rightLeg=[(.26, (-30, 0, 0)), (.42, (-30, 0, 0))], leftLeg=[(.26, (30, 0, 0)), (.42, (30, 0, 0))]), .6)
    A['ajeitar_chapeu'] = quadros(dict(head=[(.3, (16, 0, 0)), (.9, (18, 0, 0)), (1.15, (-6, 0, 0))], rightArm=[(.3, (-152, -34, 0)), (.6, (-150, -36, 4)), (.9, (-154, -32, -2))], leftArm=[(.3, (6, 0, -8)), (.9, (6, 0, -8))]), 1.4)
    A['encostar'] = laco(root=dict(r=(-20, 0, 0), p=(0, f"-1.4", 3)), head=dict(r=(f"16+{s}50)*2", 0, f"4+{s}30)*2")), rightArm=dict(r=("36+14", 0, 20)), leftArm=dict(r=("36-64", 26, 0)), rightLeg=dict(r=(18, 0, 0)), leftLeg=dict(r=("-14", 0, 0)))
    from luta import luta; A.update(luta()); return {P + k: v for k, v in abre_lacos(A).items()}
if __name__ == '__main__': print(len(tudo()))
