"""As armas das dez furias do v1.7: o que elas jogam, abrem no ceu, fecham no chao. Tudo na folha de texturas delas."""
import math
from geo import *
import kakuja
from corpos import bola, corno, fogo, cos, sen
from colossos import curva, disco, anel, dentada, olho
from deuses2 import onda
L = 'q.life_time'; TAM = "q.property('njsakura:tam')"
def nasce(v=4, passa=.25): return f"math.max(0.001,math.min(1,{L}*{v})+math.sin(math.min(1,{L}*{v})*180)*{passa})"
def novo(n, pos, larg=16, alto=12, meio=4): g = Geo(n, pos, larg, alto, meio); g.osso('raiz'); return g, {}
def lanca(pos):
    g, an = novo('lanca_sangue', pos, 6, 6, 0); o = g.osso('gira', 'raiz', (0, 0, 0)); an[o] = {"rotation": [0, 0, f"{L}*700"]}
    g.cano(o, (0, 0, 22), (0, 0, -6), .5, 1, 'sangue3', 6); g.cano(o, (0, 0, -6), (0, 0, -9), 1, 2.6, 'osso_sangue', 6); g.cano(o, (0, 0, -9), (0, 0, -24), 2.6, .05, 'luz_sangue', 6)
    for a in range(0, 360, 90): q = g.osso(f'farpa{a}', o, (0, 0, 0), (0, 0, a)); curva(g, q, [(1.6, 0, -9), (3.6, 0, -6), (3.4, 0, -1)], .9, .05, 'sangue2', 5); curva(g, q, [(.6, 0, 8), (2.4, 0, 14), (1.4, 0, 24)], .5, .05, 'sangue', 5)
    return g, an
def relogio(pos):
    """o relogio deitado no chao, com os ponteiros andando para tras e colunas nas horas"""
    g, an = novo('relogio_chao', pos, 20, 10, 2); r = g.osso('disco', 'raiz', (0, 0, 0)); g.cubo(r, (-32, .4, -32), (64, 0, 64), 'relogio'); an['raiz'] = {"scale": nasce(3)}; an[r] = {"rotation": [0, f"{L}*7", 0]}
    for k, (c, w, v) in enumerate(((27, 2, 90), (19, 3, 9))): q = g.osso(f'ponteiro{k}', 'raiz', (0, 1 + k * .4, 0)); g.cano(q, (0, 1 + k * .4, 0), (0, 1 + k * .4, -c * .6), .7, w, 'ouro_anjo', 5, ey=.2); g.cano(q, (0, 1 + k * .4, -c * .6), (0, 1 + k * .4, -c), w, .05, 'ouro_anjo', 5, ey=.2); an[q] = {"rotation": [0, f"math.floor({L}*8)*{v / 8 if v > 9 else 1.5}", 0]}
    for i in range(12): a = i * 30; o = g.osso(f'hora{i}', 'raiz', (0, 0, 0), (0, a, 0)); g.cano(o, (0, 0, -30), (0, 9, -30), .9, .7, 'corrente', 6); g.centro(o, (0, 11, -30), (2, 3, 2), 'luz_alma2'); g.cubo(o, (-1.6, 10, -30), (3.2, 7, 0), 'fogo_noite'); an[o] = {"position": [0, f"{onda(90, i * 40, .8)}", 0]}
    return g, an
def olho_ceu(pos):
    """um olho imenso que abre no ceu e olha para baixo"""
    g, an = novo('olho_ceu', pos, 26, 14, 0); an['raiz'] = {"scale": nasce(2.4, .15)}; e = g.osso('globo', 'raiz', (0, 0, 0)); bola(g, e, (0, 0, 0), (13, 11, 13), 'ouro_anjo', 18); g.cubo(e, (-12, -11.4, -12), (24, 0, 24), 'globo_anjo'); an[e] = {"rotation": [onda(37, 0, 9), 0, onda(29, 50, 9)]}
    for s in (-1, 1): p = g.osso(f'tampa{s + 1}', 'raiz', (0, 0, 0)); bola(g, p, (0, 0, s * 1), (14.4, 12.6, 14), 'pena_anjo2', 14, (-90, -30)); an[p] = {"rotation": [f"{s}*(-20-math.min(1,{L}*1.6)*64)", 0, 0]}
    for k, R in enumerate((20, 27)):
        r = g.osso(f'anel{k}', 'raiz', (0, 0, 0)); an[r] = {"rotation": [onda(31, k * 90, 14), f"{L}*{(40, -30)[k]}", onda(26, k * 60, 14)]}; n = 16 + k * 4; h = 2 * R * math.tan(math.pi / n)
        for i in range(n): q = g.osso(f'anel{k}_{i}', r, (0, 0, 0), (0, i * 360 / n, 0)); g.cubo(q, (-h / 2 - .1, -2, -R - 1), (h + .2, 4, 2), 'ouro_anjo', f={'north': 'anel_olhos', 'south': 'anel_olhos'})
    for i in range(12): o = g.osso(f'raio{i}', 'raiz', (0, 0, 0), (0, i * 30, 0)); g.cubo(o, (-3.4, 0, -46), (6.8, 0, 26), 'raio_anjo'); an[o] = {"scale": [1, 1, f"1+{onda(130, i * 77, .16)}"]}
    return g, an
def coluna(pos):
    """coluna de luz que desce do ceu"""
    g, an = novo('coluna_luz', pos, 8, 40, 14); an['raiz'] = {"scale": [f"math.clamp({L}*9,0.001,1)*(1+math.sin({L}*900)*0.08)", 1, f"math.clamp({L}*9,0.001,1)*(1+math.sin({L}*900)*0.08)"]}
    for k, (r, t) in enumerate(((2, 'luz_anjo'), (3.4, 'luz_anjo'))): o = g.osso(f'tubo{k}', 'raiz', (0, 0, 0)); [g.cano(o, (0, y, 0), (0, y + 32, 0), r, r, t, 8) for y in range(0, 320, 32)]; an[o] = {"rotation": [0, f"{L}*{200 - k * 420}", 0]}
    o = g.osso('coroa', 'raiz', (0, 0, 0)); [g.cubo(o, (-3, .4, -13), (6, 0, 11), 'raio_anjo', rot=(0, a, 0), piv=(0, 0, 0)) for a in range(0, 360, 45)]; an[o] = {"rotation": [0, f"{L}*120", 0], "scale": f"1+{L}*0.8"}; return g, an
def sol(pos):
    g, an = novo('sol_negro', pos, 26, 18, 0); an['raiz'] = {"scale": nasce(1.6, .2)}; o = g.osso('nucleo', 'raiz', (0, 0, 0)); bola(g, o, (0, 0, 0), (12, 12, 12), 'buraco', 20)
    for k, (R, ei, v) in enumerate(((17, (12, 0, 8), 150), (22, (-20, 0, -14), -90))): b = g.osso(f'eixo{k}', 'raiz', (0, 0, 0), ei); r = g.osso(f'disco{k}', b, (0, 0, 0)); anel(g, r, (0, 0, 0), R, 1 - k * .3, 'luz_sol', 26, 'y', ey=.4); an[r] = {"rotation": [0, f"{L}*{v}", 0]}; [g.cubo(g.osso(f'chama{k}_{i}', r, (0, 0, 0), (0, i * 30, 0)), (-3, 0, -R - 13), (6, 0, 13), 'coroa_sol') for i in range(12)]
    r = g.osso('halo', 'raiz', (0, 0, 0)); an[r] = {"rotation": [0, 0, f"{L}*30"]}
    for i in range(14): q = g.osso(f'plasma{i}', r, (0, 0, 0), (0, 0, i * 360 / 14)); h = 9 + (i * 5) % 8; g.cubo(q, (-2.6, 12, 0), (5.2, h, 0), 'coroa_sol', rot=(0, 0, 180)); an[q] = {"scale": [1, f"1+{onda(170, i * 90, .2)}", 1]}
    for i in range(7): b = g.osso(f'orb{i}', 'raiz', (0, 0, 0), (i * 40, i * 51, 0)); q = g.osso(f'orbg{i}', b, (0, 0, 0)); bola(g, q, (0, 0, -27 - i % 3 * 3), (1.2 + i % 3,) * 3, 'rocha_astro', 7); an[q] = {"rotation": [0, f"{L}*{120 + i * 20}", 0]}
    return g, an
def cruz(pos):
    """a cruz de madeira la em cima e os fios descendo ate o chao"""
    g, an = novo('cruz_fios', pos, 16, 26, 12); c = g.osso('cruz', 'raiz', (0, 96, 0)); an[c] = {"position": [0, f"(1-math.min(1,{L}*3))*60", 0], "rotation": [onda(110, 0, 9), onda(47, 0, 14), onda(90, 70, 11)]}
    g.centro(c, (0, 96, 0), (44, 2.6, 3.6), 'madeira'); g.centro(c, (0, 97.6, 0), (3.6, 2.6, 38), 'madeira'); [g.centro(c, (x, 96.4, 0), (3, 3.8, 4.6), 'ouro_anjo') for x in (-21, 21)]
    for i, (x, z) in enumerate(((-21, 0), (21, 0), (0, -17), (0, 17), (-10, 0), (10, 0))): f = g.osso(f'fio{i}', c, (x, 95, z)); [(g.cubo(f, (x - .2, y, z), (.4, 32, 0), 'linha'), g.cubo(f, (x, y, z - .2), (0, 32, .4), 'linha')) for y in (-1, 31, 63)]; an[f] = {"rotation": [onda(150, i * 60, 1.6), 0, onda(130, i * 80, 1.6)]}
    for s in (-1, 1): q = g.osso(f'mao{s + 1}', c, (s * 12, 100, 0)); bola(g, q, (s * 12, 102, 2), (5.4, 3.6, 6.4), 'buraco', 9); [curva(g, q, [(s * (12 + k * 2.3), 102, -2), (s * (12 + k * 2.6), 100, -7), (s * (12 + k * 2.5), 95, -6)], 1.3, .1, 'buraco', 6) for k in (-1.5, -.5, .5, 1.5)]; an[q] = {"rotation": [f"math.round(math.sin({L}*200+{s * 80})*2)*4", 0, 0]}
    return g, an
def mandibula(pos):
    """uma boca do fundo do mar que abre no chao e fecha: abre ate 1.4 s, fecha de uma vez"""
    g, an = novo('mandibula', pos, 24, 24, 6); an['raiz'] = {"position": [0, f"(1-math.min(1,{L}*2.4))*-26-math.clamp(({L}-2.3)*3,0,1)*34", 0]}; g.cubo('raiz', (-15, .3, -15), (30, 0, 30), 'abi_boca')
    for s in (-1, 1):
        o = g.osso(f'queixo{s + 1}', 'raiz', (0, 0, 0), (0, 0 if s < 0 else 180, 0)); q = g.osso(f'fecha{s + 1}', o, (0, -2, 0)); an[q] = {"rotation": [f"-8+{onda(120, s * 40, 3)}+math.clamp(({L}-1.35)*9,0,1)*62", 0, 0]}
        for i in range(12): a = -88 + i * 16; b = a + 16; P = lambda a, y, r: (sen(a) * r, y, -cos(a) * r); g.cano(q, P(a, 0, 19), P(b, 0, 19), 4.4, 4.4, 'abi_pele', 8); g.cano(q, P(a, 6, 19.6), P(b, 6, 19.6), 3.4, 3.4, 'abi_pele2', 8); g.cano(q, P(a, 10, 19), P(b, 10, 19), 2, 2, 'abi_boca', 7)
        dentada(g, q, (0, 10, 0), 18.6, 18.6, 17, 13, 'dente_abi', -84, 84, 1.7, 1); dentada(g, q, (0, 8, 0), 15.4, 15.4, 9, 11, 'dente_abi', -76, 76, 1.1, 1)
        for k in (-52, -18, 18, 52): g.centro(q, (sen(k) * 23.6, 6, -cos(k) * 23.6), (2.4, 2.4, 2.4), 'luz_abi', rot=(45, 45, 0))
    return g, an
def voa(pos):
    g, an = novo('mariposa_voa', pos, 5, 5, 0); an['raiz'] = {"scale": 1}; g.cano('raiz', (0, 0, -4), (0, 0, 5), 1.1, .3, 'mar_pelo', 7); bola(g, 'raiz', (0, 0, -4.6), (1.2, 1.1, 1.2), 'mar_casca', 7); [g.centro('raiz', (s * .9, .3, -5.2), (.7, .7, .7), 'luz_mar') for s in (-1, 1)]
    for s in (-1, 1):
        for k, (w, z, t) in enumerate(((9, -4, 'asa_mar'), (6.4, 1.4, 'asa_mar2'))): o = g.osso(f'asa{s + 1}{k}', 'raiz', (s * .6, 0, 0)); g.cubo(o, (s * .6 - (w if s < 0 else 0), 0, z - (1.6 if k == 0 else 0)), (w, 0, w * .8), t, vira=s > 0); an[o] = {"rotation": [0, 0, f"{s}*(10+math.sin({L}*1500+{k * 50})*52)"]}
    an.pop('raiz'); return g, an
def estaca(pos):
    """gelo que fura o chao, cada ponta no seu tempo, e se quebra no fim"""
    g, an = novo('estaca_gelo', pos, 10, 14, 6)
    for i in range(11): a = i * 137.5; R = 1.6 * math.sqrt(i) * 1.7; x, z = sen(a) * R, cos(a) * R; h = 27 - i * 1.7; o = g.osso(f'e{i}', 'raiz', (x, 0, z)); curva(g, o, [(x, -1, z), (x * 1.35, h * .4, z * 1.35), (x * 2.1 + .3, h, z * 2.1)], 3 - i * .13, .05, 'gelo_vivo', 5); t = r3(i * .025); s = f"math.clamp(({L}-{t})*9,0.001,1)"; an[o] = {"scale": [s, f"{s}*(1+math.sin({s}*180)*0.3)", s]}
    bola(g, 'raiz', (0, .4, 0), (9, 1.4, 9), 'luz_gelo', 12); return g, an
def foice(pos):
    g, an = novo('foice_voa', pos, 14, 6, 0); o = g.osso('gira', 'raiz', (0, 0, 0)); an[o] = {"rotation": [0, f"{L}*-1500", 0]}; g.cano(o, (0, 0, 16), (0, 0, -16), .8, .9, 'madeira', 7); anel(g, o, (0, 0, -14), 1.7, .5, 'luz_alma2', 9); P = [(0, 0, -16), (-8, 0, -19.4), (-16, 0, -17.4), (-23, 0, -11.4), (-27, 0, -3)]
    for i in range(4): g.cano(o, P[i], P[i + 1], 3.6 - i * .84, 3.6 - (i + 1) * .88, 'foice', 6, ex=1.2, ey=.24); g.cano(o, (P[i][0], 0, P[i][2] + 3 - i * .7), (P[i + 1][0], 0, P[i + 1][2] + 3 - (i + 1) * .7), .4, .3, 'luz_alma2', 5)
    for k in range(3): q = g.osso(f'rastro{k}', o, (0, 0, 0), (0, 24 * (k + 1), 0)); g.cubo(q, (-24, 0, -20), (20, 0, 7), 'fogo_noite')
    return g, an
def poca(pos):
    g, an = novo('poca_acido', pos, 14, 5, 1); o = g.osso('caldo', 'raiz', (0, 0, 0)); an['raiz'] = {"scale": [nasce(3), f"math.min(1,{L}*3+0.001)", nasce(3)]}; bola(g, o, (0, -.4, 0), (15, 1.4, 15), 'luz_acido', 16); an[o] = {"scale": [f"1+{onda(130, 0, .05)}", 1, f"1+{onda(130, 90, .05)}"]}
    for i in range(11): a = i * 137.5; R = 3.4 * math.sqrt(i); p = (sen(a) * R, 1, cos(a) * R); q = g.osso(f'b{i}', 'raiz', p); bola(g, q, p, (1.5 + i % 3 * .5,) * 3, 'luz_acido', 7); f = f"math.mod({L}*{r3(.8 + i % 4 * .2)}+{r3((i * .37) % 1)},1)"; an[q] = {"position": [0, f"{f}*7", 0], "scale": f"math.max(0.001,math.sin({f}*180))"}
    return g, an
FEITIO = dict(sangue=('r', 'sangue', 'sangue2', 'sangue3', 'luz_sangue'), mutante=('k', 'mut_carne', 'mut_pele', 'mut_carne', 'mut_osso'), serafim=('r', 'ouro_anjo', 'pena_anjo2', 'ouro_anjo', 'luz_anjo'), wendigo=('k', 'wen_pelo', 'wen_pele', 'wen_osso', 'wen_osso'), abissal=('b', 'abi_pele', 'abi_pele2', 'abi_ventre', 'luz_abi'), boneco=('r', 'madeira', 'por', 'junta', 'por2'), mariposa=('b', 'mar_casca', 'mar_pelo', 'mar_casca', 'luz_mar'), ceifador=('b', 'corrente', 'osso_noite', 'corrente', 'luz_alma2'), eclipse=('k', 'cosmos', 'cosmos2', 'luz_sol', 'luz_sol'), hidra=('b', 'hid_esc', 'hid_esc2', 'hid_ventre', 'luz_acido'))
MIRA = {'lanca_sangue', 'mariposa_voa', 'foice_voa'}
def tudo(pos):
    E = {g.nome: (g, a) for g, a in (lanca(pos), relogio(pos), olho_ceu(pos), coluna(pos), sol(pos), cruz(pos), mandibula(pos), voa(pos), estaca(pos), foice(pos), poca(pos))}
    for k, (c, *t) in FEITIO.items(): m = {**{f'kag_{c}{i}': t[i] for i in range(4)}, 'kag_couraca': t[1]}; E['golpe_' + k] = kakuja.golpe(pos, c, 'golpe_' + k, m); E['guarda_' + k] = kakuja.casulo(pos, c, 'guarda_' + k, m)
    return E
