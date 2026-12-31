"""O que as kagunes viram fora do corpo dele: os golpes que se esticam, as lascas, as raizes, os monstros kakuja e o Dragao."""
import math
from geo import *
import kagune as K, criaturas as C, deuses2 as D
from raposa import loft
L = 'q.life_time'; TAM = "q.property('njsakura:tam')"; MODO = "q.property('njsakura:modo')"
def golpe(pos, cor, nome=None, troca=None):
    """um fio que sai das costas, faz a curva no ar e crava no alvo. tam: ate onde vai (blocos); modo: por que lado ele chega"""
    g = Geo(nome or 'kagune_golpe_' + cor, pos, 96, 60, 0, troca); an = {}; g.osso('raiz'); an['raiz'] = {"scale": f"({MODO}<5||q.distance_from_camera<1.3)?1:0.001"}      # modo 5 em diante: so quem esta em primeira pessoa ve, porque de fora aparece o fio das costas
    g.osso('mira', 'raiz', (0, 0, 0)); V = f"math.min(1,{L}*6.5)"; an['mira'] = {"rotation": ["-q.property('njsakura:inclina')", 0, 0]}
    g.osso('estica', 'mira', (0, 0, 0)); an['estica'] = {"scale": [1, 1, f"{TAM}*{V}"]}; N = 20; W = {'r': 3.6, 'k': 5.4, 'b': 4.4, 'u': 3}[cor]; F = K.FEITIO.get(cor, K.FEITIO['r']); curva = f"(1.1-{V}*0.55)*math.min({TAM},11)"
    def desvio(u): s = math.sin(u * math.pi); return [f"(math.sin({MODO}*72+18)*{curva}*{r3(4.6 * s)}+math.sin({L}*420-{r3(u * 480)})*{r3(1.7 * s)})", f"(math.abs(math.cos({MODO}*72+18))*{curva}*{r3(3.6 * s)}+math.cos({L}*360-{r3(u * 420)})*{r3(1.4 * s)})"]
    for k in range(N):
        u, v = k / N, (k + 1) / N; o = g.osso(f'c{k}', 'estica', (0, 0, 0)); q = (u * 4) % 1; g.cano(o, (0, 0, -16 * u), (0, 0, -16 * v - 1.1), W * .5 * K._perfil(F['perfil'], u), W * .5 * K._perfil(F['perfil'], v), f'kag_{cor}{min(3, int(u * 4))}', F['lados'], ex=F['ex'], ey=F['ey'], v0=q, v1=min(1, q + 4 / N)); an[o] = {"position": [*desvio((u + v) / 2), 0]}
    # a ponta nao estica junto: anda na frente do fio
    p = g.osso('ponta', 'mira', (0, 0, 0)); an[p] = {"position": [0, 0, f"-16*{TAM}*{V}"], "rotation": [0, 0, f"{L}*900" if cor == 'r' else 0]}; r = W * .5 * F['perfil'][-1]; q = g.osso('lanca', p, (0, 0, 0), (0, 180, 0)); K._ponta(g, q, (0, 0, -1), r * 1.5, cor, {'r': 'lanca', 'k': 'lamina', 'b': 'foice', 'u': 'lanca'}[cor], 6 if cor != 'k' else 7); return g, an
def lasca(pos):
    """cristal do Ukaku que voa girando"""
    g = Geo('kagune_lasca', pos, 4, 4, 0); an = {}; g.osso('raiz'); o = g.osso('gira', 'raiz', (0, 0, 0)); an[o] = {"rotation": [0, 0, f"{L}*720"]}; g.cano(o, (0, 0, 5), (0, 0, 0), .1, 1.5, 'kag_u1', 4, gira=0, ex=.7); g.cano(o, (0, 0, 0), (0, 0, -11), 1.5, .04, 'kag_u3', 4, gira=0, ex=.7); g.cano(o, (0, 0, 6), (0, 0, -4), .1, .55, 'kag_luz', 4, gira=0); return g, an
def raizes(pos):
    """espinhos que furam o chao em roda, um atras do outro, e murcham no fim (modo: 0 baixo, 1 alto)"""
    g = Geo('kagune_raizes', pos, 14, 8, 2); an = {}; g.osso('raiz')
    for i in range(15):
        a = i * 137.5; R = 5 + 3.6 * math.sqrt(i) * 1.9; t = i * .035; x, z = math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R; o = g.osso(f'e{i}', 'raiz', (x, 0, z), (0, -a, 0)); h = 24 - i * .7; ant = (x, -1.5, z)
        for k in range(4): v = (k + 1) / 4; p = (x + (v ** 2) * 7, h * v, z); g.cano(o, ant, p, 2.6 * (1 - k / 4) + .3, 2.6 * (1 - v) + (.3 if k < 3 else .04), f'kag_r{k}', 6, v0=0, v1=1); ant = p
        K._espinho(g, o, (x + .4, h * .34, z), (-4.2, 4.6, 0), .9, 'kag_r2'); s = f"math.clamp(({L}-{r3(t)})*7,0.001,1)*math.clamp((2.3-{L}+{r3(t)})*4,0.001,1)"; an[o] = {"scale": [f"0.4+0.6*{s}", f"{s}*(1+{MODO}*0.6)*(1+math.sin(math.clamp(({L}-{r3(t)})*7,0,1)*180)*0.35)", f"0.4+0.6*{s}"], "rotation": [f"math.sin({L}*300+{i * 50})*2", 0, 0]}
    return g, an
def casulo(pos, cor, nome=None, troca=None):
    """os fios fechados em volta dele quando seguram o golpe"""
    g = Geo(nome or 'kagune_casulo_' + cor, pos, 6, 6, 1.2, troca); an = {}; g.osso('raiz')
    for i in range(5):
        d = 1 if i % 2 else -1; y = 3 + i * 6.2; o = g.osso(f'volta{i}', 'raiz', (0, y, 0)); an[o] = {"rotation": [f"{d * 7}+math.sin({L}*160+{i * 80})*3", f"{d}*math.min({L}*1100,170)+{d}*{L}*30+{i * 90}", f"math.sin({L}*130+{i * 70})*4"], "scale": f"math.min(1,0.3+{L}*5)"}; ant = None
        for k in range(17):
            a = math.radians(d * k * 23); R = 11.5 - math.sin(i / 4 * math.pi) * -1.4; p = (math.sin(a) * R, y + k * .3, -math.cos(a) * R); r = 2.5 * (.35 + math.sin(min(1, (k + 1) / 15) * math.pi * .86))
            if ant: g.cano(o, ant[0], p, ant[1], r, f'kag_{cor}{min(3, k // 5)}', K.FEITIO.get(cor, K.FEITIO['r'])['lados'])
            if ant and k % 3 == 1: K._espinho(g, o, p, (p[0] * .22, 1.6, p[2] * .22), .7, f'kag_{cor}3')
            ant = (p, r)
    return g, an
def visuais(pos): return {'kagune_golpe_r': golpe(pos, 'r'), 'kagune_golpe_k': golpe(pos, 'k'), 'kagune_golpe_b': golpe(pos, 'b'), 'kagune_lasca': lasca(pos), 'kagune_raizes': raizes(pos), **{'kagune_casulo_' + c: casulo(pos, c) for c in 'rukb'}, 'golpe_serpe': golpe(pos, 'b', 'golpe_serpe', SERPE), 'guarda_serpe': casulo(pos, 'b', 'guarda_serpe', SERPE), 'golpe_oni': golpe(pos, 'k', 'golpe_oni', ONI), 'guarda_oni': casulo(pos, 'k', 'guarda_oni', ONI)}
# as mesmas pecas na pele das outras furias
SERPE = {'kag_b0': 'esc_noite', 'kag_b1': 'esc_dorso', 'kag_b2': 'esc_noite', 'kag_b3': 'ventre_rubro'}; ONI = {'kag_k0': 'pele_oni', 'kag_k1': 'pele_oni2', 'kag_k2': 'pele_oni', 'kag_k3': 'rocha_quente', 'kag_couraca': 'rocha_quente'}
MIRA = {'kagune_lasca'}
# ---------- os monstros ----------
VIVO = ["v.kg_g=0;", "v.kg_a=0;", "v.kg_h=0;", "v.kg_e=0;", "v.kg_c=math.clamp(q.modified_move_speed,0,1)*0.45;", "v.kg_s=math.sin(math.clamp(v.attack_time,0,1)*180);", "v.kg_p=math.clamp(math.sin(q.life_time*24)*2.4-1.3,0,1)*(1-v.kg_s);"]
S = 'v.kg_s'; M = 'q.modified_distance_moved'; onda = lambda v, f, a: f"math.sin({L}*{v}+{f})*{a}"
NOS, PASSO = 17, 9.
def centopeia(pos):
    """a Centopeia: couraca preta com brasa nas juntas, 34 patas em onda, queixo de foice e quatro rinkakus no rabo"""
    g = Geo('kagune_centopeia', pos, 34, 14, 3); g.fios = []; an = {}; g.osso('raiz'); Y = 11; g.osso('corpo', 'raiz', (0, Y, 0)); an['corpo'] = {"position": [0, f"{onda(90, 0, .5)}-v.cbate*0.4", 0]}; ant = 'corpo'; z = 0.
    R = lambda k: 6.4 * (1 - max(0, (k - 9) / 13) ** 1.4 * .62) * (.9 if k == 0 else 1)
    for k in range(NOS):
        r0 = R(k); o = g.osso(f's{k}', ant, (0, Y, z)); g.cano(o, (0, Y, z - 1), (0, Y, z + PASSO), r0 * .72, r0 * .66, 'kag_carne', 8, ey=.72); g.cano(o, (0, Y + .7, z - 1.6), (0, Y + .7, z + PASSO * .55), r0 * .82, r0 * 1.1, 'kag_couraca', 8, ex=1.15, ey=.72); g.cano(o, (0, Y + .7, z + PASSO * .55), (0, Y + .5, z + PASSO * .95), r0 * 1.1, r0 * .9, 'kag_r2', 8, ex=1.15, ey=.72)
        K._espinho(g, o, (0, Y + r0 * .78, z + 3), (0, r0 * .8, 5.4), r0 * .17, 'kag_r3' if k % 2 else 'kag_garra')
        for s in (-1, 1):       # par de patas: a onda corre da frente para tras
            f = r3((k * 38 + (0 if s < 0 else 180)) % 360); a = (s * r0 * .95, Y - 1, z + 4); b = (s * (r0 + 6.4), Y + 3.4, z + 3); c = (s * (r0 + 10.5), .4, z + 6); p = g.osso(f'p{k}{s + 1}', o, a); q = g.osso(f'q{k}{s + 1}', p, b); g.cano(p, a, b, 1.25, .95, 'kag_couraca', 5); g.cano(q, b, c, .95, .08, 'kag_garra' if k % 3 else 'kag_r2', 5)
            an[p] = {"rotation": [0, f"math.sin({M}*70+{f})*{s * 24}*math.min(1,q.modified_move_speed*4)+{onda(70, f, 3)}", f"{s}*(math.max(0,math.cos({M}*70+{f}))*20*math.min(1,q.modified_move_speed*4)+{onda(110, f, 2.5)})"]}; an[q] = {"rotation": [0, 0, f"{s}*{onda(95, r3(f + 60), 5)}"]}
        no = k; an[o] = {"rotation": [f"{onda(64, -k * 40, r3(1 + k * .12))}" + (f"+v.ci{no}" if k else ''), f"math.sin({L}*58+{M}*34-{k * 44})*{r3(3.5 + k * .28)}" + (f"+v.cg{no}" if k else ''), f"{onda(50, -k * 36, 3)}"]}; z += PASSO; ant = o
    for i, (sb, a) in enumerate(((44, 34), (44, -34), (14, 58), (14, -58))): K.fio(g, an, f'rabo{i}', (0, Y, z - 1), (sb, a, 0), 8, 5.4, 3.6, 'r', i, 1 if a > 0 else -1, (74, (1 if a > 0 else -1) * 18), 'lanca', pai=ant)
    # a cabeca se ergue do chao
    n = g.osso('pescoco', 'corpo', (0, Y, 0), (-34, 0, 0)); g.cano(n, (0, Y, 2), (0, Y, -9), 5.6, 5, 'kag_couraca', 8, ex=1.1, ey=.8); g.cano(n, (0, Y, -9), (0, Y, -11), 5, 5.6, 'kag_r2', 8, ex=1.1, ey=.8); an[n] = {"rotation": [f"{onda(56, 0, 4)}+{S}*30", f"{onda(41, 30, 7)}+v.cvira*0.2", 0]}
    cabeca(g, an, n, (0, Y, -10), 1., (26, 0, 0)); return g, an
def cabeca(g, an, pai, c, k, giro):
    """cranio de couraca, queixo que se abre em foices, seis olhos em brasa e antenas"""
    Y = c[1]; Z = c[2]; q3 = lambda x, y, z: (x * k, Y + y * k, Z + z * k); h = g.osso('cabeca', pai, c, giro); T_ = 'kag_couraca'
    an[h] = {"rotation": [f"{onda(72, 40, 4)}+q.target_x_rotation*0.4-{S}*26", "q.target_y_rotation*0.5", onda(37, 0, 6)]}; g.cano(h, q3(0, .4, 2), q3(0, 1, -5), 5.4 * k, 6.8 * k, T_, 10, ex=1.1, ey=.8); g.cano(h, q3(0, 1, -5), q3(0, 0, -11), 6.8 * k, 2.6 * k, T_, 10, ex=1.1, ey=.8); g.centro(h, q3(0, -1.6, -8.6), (6.4 * k, 3.2 * k, 5 * k), 'kag_boca')
    b = g.osso('boca', h, q3(0, -2.4, -2)); g.cano(b, q3(0, -3.6, -1), q3(0, -4.4, -10), 4.4 * k, 1.9 * k, T_, 8, ey=.42); [K._espinho(g, b, q3(s * (2.6 - j * .5), -3.4, -5 - j * 2), (0, 2.6 * k, -.6 * k), .5 * k, 'kag_garra') for j in range(3) for s in (-1, 1)]; an[b] = {"rotation": [f"6+math.max(0,{onda(47, 0, 10)})+{S}*32", 0, 0]}
    for s in (-1, 1):
        m = g.osso(f'foice{s + 1}', h, q3(s * 4, -1, -8)); ant = q3(s * 4, -1, -7.4); an[m] = {"rotation": [0, f"{s}*({onda(130, s * 40, 9)}+{S}*46-8)", 0]}
        for p, r0, r1 in ((q3(s * 7.4, -2, -12), 1.6, 1.4), (q3(s * 7.2, -3, -17), 1.4, 1), (q3(s * 3, -4, -21), 1, .05)): g.cano(m, ant, p, r0 * k, r1 * k, 'kag_garra', 6, ey=.8); ant = p
        for j in range(3): g.centro(h, q3(s * (2.2 + j * 1.8), 3.4 - j * 1.1, -9.4 + j * 2), ((2.1 - j * .4) * k,) * 3, 'kag_olho', rot=(30, s * 20, 0))
        t = g.osso(f'antena{s + 1}', h, q3(s * 3, 5, -5)); ant = q3(s * 3, 5, -5); an[t] = {"rotation": [onda(84, s * 50, 11), onda(66, s * 70, 12), 0]}
        for p in (q3(s * 6, 12, -7), q3(s * 10, 16, -13), q3(s * 13, 15, -21)): g.cano(t, ant, p, .7 * k, .4 * k, 'kag_r3', 5); ant = p
        [K._espinho(g, h, q3(s * (2 + j * 1.9), 5.6 - j * .9, -2), (s * (1 + j) * k, (5 - j) * k, 5.6 * k), .9 * k, 'kag_garra') for j in range(3)]
    return h
def coruja(pos):
    """a Coruja: kakuja completa, curvada, de um olho so. Braco de lamina, garras compridas e asas de cristal"""
    g = Geo('kagune_coruja', pos, 14, 12, 3); g.fios = []; an = {}; t = 'kag_couraca'; P = lambda a, f: f"math.sin({M}*42+{f})*{a}*math.min(1,q.modified_move_speed*3)"
    g.osso('raiz'); g.osso('quadril', 'raiz', (0, 24, 2)); an['quadril'] = {"position": [0, f"{onda(74, 0, .5)}+math.abs({P(1.6, 0)})", f"{S}*-5"], "rotation": [0, f"{P(5, 0)}", 0]}; g.cano('quadril', (0, 27, 2), (0, 20, 2), 6, 4.6, t, 8, ex=1.2)
    for s, n in ((-1, 'd'), (1, 'e')):
        f = 0 if s < 0 else 180; a = g.osso('coxa_' + n, 'quadril', (s * 5, 23, 2)); b = g.osso('canela_' + n, a, (s * 6.4, 14, -3)); c = g.osso('pe_' + n, b, (s * 6.4, 5, 3)); g.cano(a, (s * 5, 24, 2), (s * 6.4, 14, -3), 4.2, 3, t, 8); g.cano(b, (s * 6.4, 14.6, -3), (s * 6.4, 5, 3), 2.9, 1.8, 'kag_carne', 7); g.cano(b, (s * 6.4, 15, -4.4), (s * 6.4, 7, .4), 1.8, 1, t, 6); g.cano(c, (s * 6.4, 5.4, 3), (s * 6.4, 1.4, -2), 2, 2, t, 7); [K._espinho(g, c, (s * 6.4 + j * 1.9, 1.3, -2), (j * 1.4, -1, -6), 1, 'kag_garra') for j in (-1, 0, 1)]; K._espinho(g, b, (s * 6.4, 13, -4), (0, 5, -4), 1.2, 'kag_r3')
        an[a] = {"rotation": [P(34, f), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{P(30, f + 90)})", 0, 0]}; an[c] = {"rotation": [f"-math.max(0,{P(18, f + 90)})", 0, 0]}
    g.osso('tronco', 'quadril', (0, 26, 2), (26, 0, 0)); an['tronco'] = {"rotation": [f"{onda(74, 0, 2.4)}+{S}*24", f"{onda(37, 20, 3)}-{S}*30", onda(43, 60, 2)]}
    loft(g, 'tronco', [(25, 2, 6.4, 5, t), (31, 1, 7.6, 5.8, t), (38, 0, 10, 7.2, t), (43, 0, 9.4, 6.8, t), (46, 0, 4.6, 4.4, t)], 10)
    g.centro('tronco', (0, 33, -5.2), (6, 9, 2), 'kag_boca'); [g.cano('tronco', (s * 7.4, 40 - k * 3.2, -2), (s * 1.6, 38.6 - k * 3.2, -7), 1.2, .3, 'kag_garra', 6) for k in range(4) for s in (-1, 1)]; [K._espinho(g, 'tronco', (0, 44 - k * 3.6, 5.6), (0, 5 - k * .6, 6), 1.4, 'kag_r3' if k % 2 else 'kag_garra') for k in range(6)]
    for i, (gi, tm) in enumerate((((40, 52, 0), 36), ((40, -52, 0), 36), ((4, 66, 0), 27), ((4, -66, 0), 27))): s = 1 if gi[1] > 0 else -1; K.asa(g, an, f'asa{i}', (s * 4, 42 - (i > 1) * 6, 5), gi, s, tm, 4, i, pai='tronco')
    for s, n in ((-1, 'd'), (1, 'e')):
        a = g.osso('braco_' + n, 'tronco', (s * 10, 41, 0), (-14, 0, s * 16)); b = g.osso('ante_' + n, a, (s * 11.4, 28, 0), (-52, 0, 0)); [g.cano(a, (s * 8.4, 44 - k * 2, 0), (s * (14 - k * .6), 41 - k * 2.6, 0), 5 - k * .5, 3.4, t if k % 2 == 0 else 'kag_r1', 7, ey=.7) for k in range(3)]; [K._espinho(g, a, (s * 11.6, 45 - k * 2, -2 + k * 2), (s * (5 + k), 7 - k * 2, k), 1.3, 'kag_garra') for k in range(3)]; g.cano(a, (s * 10, 41, 0), (s * 11.4, 28, 0), 3.4, 2.7, 'kag_carne', 8); g.cano(b, (s * 11.4, 29, 0), (s * 11.4, 16, 0), 3.3, 2.6, t, 8)
        if s < 0:      # a lamina inteira no lugar da mao
            ant = (s * 11.4, 17, 0)
            for q, r0, r1 in (((s * 11.4, 10, -1), 3, 4.6), ((s * 11.4, -6, -3), 4.6, 3.8), ((s * 11.4, -20, -1), 3.8, .06)): g.cano(b, ant, q, r0, r1, 'kag_k2' if r1 > 1 else 'kag_k3', 4, ex=.28, ey=1.2, gira=0); ant = q
            [K._espinho(g, b, (s * 11.4, 12 - k * 7, 4 - k * .4), (0, 3, 5), 1.1, 'kag_k3') for k in range(3)]
        else: [g.cano(b, (s * 11.4 + (j - 1.5) * 1.7, 16.4, -.6), (s * 11.4 + (j - 1.5) * 2.7, 9, -2.4), 1.1, .9, t, 5) or K._espinho(g, b, (s * 11.4 + (j - 1.5) * 2.7, 9.4, -2.4), ((j - 1.5) * .6, -10, 1), .95, 'kag_garra') for j in range(4)]
        an[a] = {"rotation": [f"{P(-26, 0 if s < 0 else 180)}+{onda(74, 40, 4)}-{S}*{96 if s < 0 else 40}", 0, f"{s}*({onda(52, 0, 4)}+4)+{S}*{-20 if s < 0 else 0}"]}; an[b] = {"rotation": [f"{onda(74, 10, 6)}+{S}*{30 if s < 0 else -30}", 0, 0]}
    h = g.osso('cabeca', 'tronco', (0, 46, -2), (-26, 0, 0)); an[h] = {"rotation": [f"q.target_x_rotation+{onda(66, 0, 3)}", "q.target_y_rotation", f"{onda(31, 0, 9)}"]}; loft(g, h, [(43, -3, 4, 3.6, t), (47, -4, 6.6, 6, t), (52, -4, 6.8, 6.2, t), (56, -3, 4.4, 4.2, t), (58, -2, .6, .6, t)], 10)
    g.centro(h, (0, 51.6, -10.2), (7, 7, 1.2), 'kag_olho', rot=(0, 0, 45)); g.centro(h, (0, 45.8, -9), (9.6, 3.6, 3), 'kag_boca'); m = g.osso('queixo', h, (0, 45, -4)); g.cano(m, (0, 43.8, -3), (0, 43, -9.6), 4.2, 2.6, t, 8, ey=.5); an[m] = {"rotation": [f"6+math.max(0,{onda(43, 0, 12)})+{S}*30", 0, 0]}
    for s in (-1, 1): ant = (s * 4, 55, -3); q1, q2 = (s * 8, 62, -1), (s * 8.6, 69, -7); g.cano(h, ant, q1, 1.7, 1.3, 'kag_garra', 6); g.cano(h, q1, q2, 1.3, .05, 'kag_garra', 6); K._espinho(g, h, (s * 6, 50, -3), (s * 6, 2, 3), 1.2, 'kag_r3')
    return g, an
# ---------- nivel 7: o Dragao ----------
PRE = D.PRE + ["v.kg_g=0;", "v.kg_a=0;", "v.kg_h=0;", "v.kg_c=math.clamp(q.modified_move_speed,0,1)*0.3;", "v.kg_s=math.max(0,v.nj_s);", "v.kg_e=v.kg_s*0.6;", "v.kg_p=math.clamp(math.sin(q.life_time*30)*2.2-0.9,0,1)*(1-v.kg_s);"]
def dragao(pos):
    """uma centopeia colossal enrolada que se ergue: patas pelo corpo todo, seis bracos de garra e doze kagunes abertas atras da cabeca"""
    def faz(g, an):
        g.fios = []; g.osso('corpo', 'f_raiz', (0, 0, 0)); an['corpo'] = {"position": [0, onda(46, 0, 1.6), f"-{S}*12"], "rotation": [0, f"{onda(31, 0, 5)}", 0]}; pts = []; NN = 24
        for i in range(NN + 1): u = i / NN; a = u * 9.2; R = 25 * (1 - u) ** 1.1 + (0 if u > .72 else 2); pts.append((math.cos(a) * R, 7 + (u ** 1.5) * 58, math.sin(a) * R + (0 if u < .7 else -(u - .7) * 26)))
        W = lambda u: 3.4 + 6.4 * min(1, u * 2.4) - max(0, u - .72) * 8
        for i in range(NN):
            p, q = pts[i], pts[i + 1]; u = i / NN; w, w2 = W(u), W(u + 1 / NN); m = [(p[j] + q[j]) / 2 for j in range(3)]; d = [q[j] - p[j] for j in range(3)]; n_ = math.hypot(d[0], d[2]) or 1; lx, lz = d[2] / n_, -d[0] / n_; o = g.osso(f's{i}', 'corpo', p); e = [q[j] + d[j] * .16 for j in range(3)]
            an[o] = {"position": [onda(76, -i * 34, r3(1 + 2.4 * u)), onda(62, -i * 34, 1.2), onda(76, -i * 34 + 90, r3(.8 + 2 * u))], "rotation": [0, 0, onda(76, -i * 34, 3)]}; g.cano(o, p, e, w * .84, w2 * .84, 'kag_carne', 10); g.cano(o, [p[j] - d[j] * .12 for j in range(3)], m, w * .9, w * 1.14, 'kag_couraca', 10); g.cano(o, m, [q[j] - d[j] * .04 for j in range(3)], w * 1.14, w2 * .96, 'kag_r2', 10); fora = math.hypot(p[0], p[2]) or 1; K._espinho(g, o, (m[0] + m[0] / fora * w * .7, m[1] + w * .7, m[2] + m[2] / fora * w * .7), (m[0] / fora * 5, 6, m[2] / fora * 5), w * .2, 'kag_garra' if i % 2 else 'kag_r3')
            for s in (-1, 1): a = (m[0] + s * lx * w, m[1] - 1, m[2] + s * lz * w); b = (a[0] + s * lx * 8, a[1] + 5, a[2] + s * lz * 8); c = (b[0] + s * lx * 4, a[1] - 7, b[2] + s * lz * 4); q_ = g.osso(f'pata{i}{s + 1}', o, a); g.cano(q_, a, b, 1.7, 1.2, 'kag_couraca', 5); g.cano(q_, b, c, 1.2, .06, 'kag_garra', 5); an[q_] = {"rotation": [onda(150, -i * 40, 8), onda(120, -i * 40 + s * 60, 16), onda(96, -i * 40, 8)]}
            if i % 3 == 1: g.centro(o, (m[0] + m[0] / fora * w, m[1] + w * .3, m[2] + m[2] / fora * w), (4.4,) * 3, 'kag_olho', rot=(20, 35, 10))
        t = pts[-1]; pe = g.osso('peito', 'corpo', t); an[pe] = {"rotation": [f"{onda(58, 0, 5)}+{S}*40", f"{onda(41, 0, 10)}+{S}*{D.V1}*40-{S}*{D.V2}*40", onda(58, 60, 4)]}; g.cano(pe, (t[0], t[1] - 6, t[2] + 5), (t[0], t[1] + 4, t[2] - 2), 8, 6, 'kag_couraca', 10); g.cano(pe, (t[0], t[1] - 2, t[2] + 1), (t[0], t[1] + 1, t[2] - 1), 9, 8.2, 'kag_r2', 10); cabeca(g, an, pe, (t[0], t[1] + 5, t[2] - 4), 1.75, (4, 0, 0))
        for j in range(3):
            P = pts[NN - 1 - j * 2]
            for s, n in ((-1, 'd'), (1, 'e')):
                b0 = (P[0] + s * 7, P[1] - 2, P[2]); a = g.osso(f'braco{j}{n}', 'corpo', b0, (-20, 0, s * (48 + j * 12))); e = (b0[0] + s, b0[1] - 15, b0[2]); b = g.osso(f'ante{j}{n}', a, e, (-74, 0, s * -20)); g.cano(a, (b0[0], b0[1] + 2, b0[2]), e, 3.4, 2.5, 'kag_carne', 8); g.cano(a, (b0[0], b0[1] + 3, b0[2]), (b0[0] + s * .6, b0[1] - 5, b0[2]), 4.4, 2.9, 'kag_couraca', 8); g.cano(b, (e[0], e[1] + 1, e[2]), (e[0], e[1] - 14, e[2]), 2.9, 2.2, 'kag_couraca', 8); K._espinho(g, b, (e[0], e[1], e[2] + 1), (0, 5, 5), 1.4, 'kag_r3')
                for k in range(4): x = e[0] + (k - 1.5) * 1.8; g.cano(b, (x, e[1] - 13, e[2]), (x + (k - 1.5) * .8, e[1] - 18, e[2] - 1.6), 1.1, .8, 'kag_couraca', 5); K._espinho(g, b, (x + (k - 1.5) * .8, e[1] - 17.6, e[2] - 1.6), ((k - 1.5) * .8, -8, 2.4), .85, 'kag_garra')
                h = j * 60 + (0 if s < 0 else 80); an[a] = {"rotation": [f"{onda(64, h, 11)}-{S}*{76 - j * 12}", 0, f"{s}*{onda(51, h, 8)}"]}; an[b] = {"rotation": [f"{onda(64, h - 60, 13)}+{S}*30", 0, 0]}
        for i, (sb, a) in enumerate(K._leque(10, 108, 66)): s = 1 if a > 0 else -1; K.fio(g, an, f'kag{i}', (t[0] + s * 3, t[1] - 5 - (i % 2) * 5, t[2] + 5), (sb, a, 0), 9, 9.5, 7.4, 'r', i, s, (80 if sb > 18 else 10, s * 34), 'lanca', pai=pe)
    g, an = C.deus('kagune', pos, faz, larg=40, alt=34, off=10); return g, D.troca_soco(an)
