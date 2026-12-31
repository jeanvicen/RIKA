"""Os dez colossos do v1.7: o nivel 10 de cada furia nova. Cada um tem esqueleto, silhueta e jeito de se mexer proprios."""
import math
from geo import *
import geo, criaturas as C, deuses2 as D, monstros2 as M
from criaturas import passo, SOCO, OLHA, AND
from deuses2 import onda, mais, S, K, V1, V2
from raposa import loft, fiapos
from corpos import bola, corno, titan, boca, cabelo, coroa, fogo, RUGE, cos, sen
L = 'q.life_time'
# ---------- pecas comuns ----------
def curva(g, o, P, r0, r1, t, n=7, ex=1., ey=1.):
    """tubo que passa por todos os pontos, afinando"""
    m = len(P) - 1
    for i in range(m): g.cano(o, P[i], P[i + 1], r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m, t, n, ex=ex, ey=ey, v0=(i % 4) / 4, v1=(i % 4 + 1) / 4)
def disco(g, o, c, tam, t, rot=None): return g.cubo(o, (c[0] - tam / 2, c[1] - tam / 2, c[2]), (tam, tam, 0), t, rot=rot, piv=c)
def olho(g, an, pai, nome, c, r, t, giro=(0, 0, 0), f=0, casca=None):
    """olho que olha em volta e pisca; a iris e um desenho de 64 na frente do globo"""
    o = g.osso(nome, pai, c, giro); q = g.osso(nome + 'v', o, c); bola(g, q, c, (r, r, r * .8), casca or 'osso_sangue', 8); disco(g, q, (c[0], c[1], c[2] - r * .86), r * 1.9, t); an[q] = {"rotation": [onda(47, f, 11), onda(61, f * 1.7, 16), 0]}; an[o] = {"scale": [1, f"1-math.clamp(math.sin({L}*{r3(83 + f % 23)}+{r3(f)})*26-25,0,1)*0.9", 1]}; return o
def anel(g, o, c, R, r, t, n=20, eixo='z', de=0, ate=360, lados=6, ex=1., ey=1.):
    """argola de tubo"""
    def P(a): u, v = cos(a) * R, sen(a) * R; return (c[0] + u, c[1] + v, c[2]) if eixo == 'z' else (c[0] + u, c[1], c[2] + v) if eixo == 'y' else (c[0], c[1] + u, c[2] + v)
    for i in range(n): g.cano(o, P(de + (ate - de) * i / n), P(de + (ate - de) * (i + 1) / n), r, r, t, lados, ex=ex, ey=ey)
def galho(g, o, p, s, k, t, r=1.5):
    """chifre de cervo: haste que abre e volta, com pontas para cima"""
    P = [p]; [P.append((P[-1][0] + s * a * k, P[-1][1] + b * k, P[-1][2] + c * k)) for a, b, c in ((4, 3.4, 1.4), (4.4, 4.2, .6), (3, 5.4, -1.2), (.6, 6.4, -2), (-1.4, 5.6, -1.6))]; curva(g, o, P, r * k, .12, t, 7)
    for i, (a, b, c) in ((1, (.6, 6.6, -3.4)), (2, (4.6, 5.2, -2.6)), (2, (-1.6, 7.4, 1)), (3, (4.4, 4.4, .6)), (4, (3, 3.6, -2))): q = P[i]; curva(g, o, [q, (q[0] + s * a * .5 * k, q[1] + b * .42 * k, q[2] + c * .5 * k), (q[0] + s * a * k * .8, q[1] + b * k, q[2] + c * k)], r * .62 * k, .08, t, 6)
def costelas(g, an, o, topo, n, larg, t, passo_=2.5, fundo=3.6, z=2.6, esp=.95):
    for k in range(n):
        y = topo - k * passo_; w = larg * (.8, .95, 1.02, 1, .9, .74, .6)[k]
        for s in (-1, 1): q = g.osso(f'costela{k}{s + 1}', o, (0, y, z)); curva(g, q, [(s * w * sen(a), y - 1.8 * a / 165, z - (1 - cos(a)) * fundo) for a in range(0, 160, 26)], esp, esp * .5, t, 6); an[q] = {"rotation": [0, f"{s}*({onda(64, k * 18, 4)}-{S}*12-{RUGE}*10)", 0]}
def orbita(g, an, pai, nome, c, R, n, f, vel=40, sobe=4):
    """n coisas em roda; f(osso, ponto, i) desenha cada uma"""
    for i in range(n): o = g.osso(f'{nome}{i}', pai, c, (0, i * 360 / n, 0)); p = (c[0], c[1], c[2] - R); q = g.osso(f'{nome}{i}p', o, p); f(q, p, i); an[o] = {"rotation": [0, f"{L}*{vel}", 0], "position": [0, onda(70, i * 83, sobe), 0]}
def asa_penas(g, an, pai, nome, p, s, n, comp, larg, t, abre0, abre1, vel=96, f0=0, amp=16, t2=None, olho_=None):
    """asa em leque: cada pena e um osso, a onda corre da primeira a ultima"""
    a = g.osso(nome, pai, p); an[a] = {"rotation": [f"{onda(vel, f0 + 90, 5)}+{S}*10", f"{s}*({onda(vel, f0, amp)}-{S}*34+{RUGE}*22-6)", f"{s}*({onda(vel * .5, f0, 4)})"]}
    for i in range(n):
        u = i / max(1, n - 1); ang = abre0 + (abre1 - abre0) * u; h = comp * (1 - .34 * u) * (1 if i % 2 == 0 else .9); o = g.osso(f'{nome}_{i}', a, p, (0, 0, -s * ang)); g.cubo(o, (p[0] - larg / 2, p[1] + 1, p[2] + i * .22), (larg, h, 0), t if i % 2 == 0 or not t2 else t2, rot=(0, 0, 180), piv=(p[0], p[1] + 1 + h / 2, p[2] + i * .22)); an[o] = {"rotation": [0, 0, f"{s}*({onda(vel, f0 - i * 24, 3 + u * 5)}-{RUGE}*{r3(6 * u)})"]}
        if olho_ and i % 2 == 0: disco(g, o, (p[0], p[1] + h * .66, p[2] + i * .22 - .3), larg * .72, olho_)
    return a
def dentada(g, o, c, rx, rz, h, n, t, de, ate, r=.7, sobe=-1):
    """fileira de presas em arco"""
    for i in range(n): a = de + (ate - de) * i / (n - 1); p = (c[0] + sen(a) * rx, c[1], c[2] - cos(a) * rz); k = h * (.62 + .38 * ((i * .618) % 1)); g.cano(o, p, (p[0] * .94, p[1] + sobe * k, p[2] - .3), r, .06, t, 5)
def flutua(an, y=2.6, vel=64): an['quadril'] = {"position": [0, f"4+{onda(vel, 0, y)}", 0], "rotation": [f"{AND}*16", 0, 0]}
# ---------- 1. Sangue ----------
def sangue(g, an):
    c = titan(g, an, 'sangue2', 1.2, ((0, 10), (7, 34)), pernas=False, garra='osso_sangue', barriga='sangue3', braco_t='sangue', comp=1.2, cintura=.86); flutua(an)
    # da cintura para baixo ele e um redemoinho que escorre
    for k in range(5):
        y = 20 - k * 4.4; o = g.osso(f'poca{k}', 'quadril', (0, y, 0)); r = 5 + k * k * .62; loft(g, o, [(y + 3.4, 0, r * .84, r * .8, 'sangue'), (y, 0, r, r, 'sangue3'), (y - 3, 0, r * 1.3, r * 1.26, 'sangue')], 14, tampa=(0, 0)); an[o] = {"rotation": [onda(60, k * 50, 3), f"{L}*{150 - k * 22}", onda(72, k * 60, 3)], "scale": [f"1+{onda(140, k * 60, .06)}", 1, f"1+{onda(140, k * 60 + 90, .06)}"]}
    for i in range(9): M.tentaculo(g, an, f'veia{i}_', 'quadril', (sen(i * 40) * 5, 16, cos(i * 40) * 5), (28 - (i % 3) * 16, i * 40, 0), 8, 5.4, 2.6, 'c', i * 47, 96, 13, 15, .06)
    # peito aberto: costelas de fora e o coracao batendo
    costelas(g, an, 'tronco', 41.4, 6, 9.4, 'osso_sangue', fundo=5.4, z=2.6, esp=1); h = g.osso('coracao', 'tronco', (0, 35, -4.6)); bola(g, h, (0, 35, -4.6), (3.2, 3.8, 2.6), 'luz_sangue', 10); [curva(g, h, [(0, 37, -4.6), (s * 2, 40, -4), (s * 5, 42.6, -1)], 1, .5, 'sangue3', 6) for s in (-1, 1)]; an[h] = {"scale": f"1+math.pow(math.max(0,math.sin({L}*210)),6)*0.34+{S}*0.3"}
    loft(g, c, [(45, .4, 2.8, 3, 'sangue2'), (47.6, -1.2, 4, 4.4, 'osso_sangue'), (51, -.8, 5, 5.2, 'osso_sangue'), (55, 0, 4.4, 4.8, 'osso_sangue'), (57.4, .6, 1.8, 2, 'osso_sangue')], 13); boca(g, an, c, (0, 47.2, -5), 6.2, 4.8, 40, 'osso_sangue')
    for s in (-1, 1): bola(g, c, (s * 2.2, 51.4, -5), (1.7, 1.3, 1.2), 'buraco', 8); g.centro(c, (s * 2.2, 51.4, -6.1), (1.1, 1, .4), 'luz_sangue', rot=(0, 0, 45)); g.cubo(c, (s * 2.2 - .8, 44.4, -6.1), (1.6, 6.8, 0), 'gota')
    for i in range(9): a = -100 + i * 25; q = g.osso(f'coroa{i}', c, (0, 55, .6), (0, 0, a * .74)); corno(g, q, (0, 58.4, .6), [(0, 5 - abs(i - 4) * .3, 0), (.6, 5.6, .8), (-.6, 4, 1.4)], 1.05, 'sangue3' if i % 2 else 'osso_sangue', 6); an[q] = {"rotation": [onda(80, i * 40, 3), 0, 0]}
    cabelo(g, an, c, (0, 54.6, 1), 5.2, 9, 30, 'mecha_sangue', 74, 286, -44, 6)
    for s, n in ((-1, 'd'), (1, 'e')):
        asa_penas(g, an, 'tronco', 'asa' + n, (s * 3, 38, 6), s, 9, 46, 10.5, 'pena_sangue', 26, 142, 92, 0, 18); w = g.osso('veio' + n, 'asa' + n, (s * 3, 38, 6)); [curva(g, w, [(s * 3, 38, 5.6), (s * (3 + sen(a) * 13), 38 + cos(a) * 13, 5), (s * (3 + sen(a + 6) * 26), 38 + cos(a + 6) * 26, 5.4)], 1.3, .2, 'sangue3', 6) for a in (30, 62, 94, 126)]
    def lanca(q, p, i): g.cano(q, (p[0], p[1] - 9, p[2]), (p[0], p[1] + 5, p[2]), .5, 1, 'sangue3', 6); g.cano(q, (p[0], p[1] + 5, p[2]), (p[0], p[1] + 15, p[2]), 1.9, .06, 'luz_sangue', 5)
    orbita(g, an, 'f_raiz', 'lanca', (0, 40, 0), 30, 8, lanca, 46); o = g.osso('auro', 'tronco', (0, 48, 9)); anel(g, o, (0, 48, 9), 15, .8, 'sangue3', 24); [corno(g, o, (sen(a) * 15, 48 + cos(a) * 15, 9), [(sen(a) * 3, cos(a) * 3, 0), (sen(a) * 3.4, cos(a) * 3.4, 0)], .9, 'luz_sangue', 5) for a in range(0, 360, 30)]; an[o] = {"rotation": [0, 0, f"{L}*26"], "scale": f"1+{onda(105, 0, .05)}+{S}*.3"}
    D.guerreiro_vivo(an, 2)
# ---------- 2. Mutante ----------
def mutante(g, an):
    t = 'mut_pele'; c = titan(g, an, t, 1.34, ((0, 14),), garra='mut_osso', barriga='mut_carne', braco_t=t, comp=1.14, cintura=1.2); mais(an, 'tronco', (16, f"{S}*-26", 5)); mais(an, 'cabeca', (-14, 0, 0)); an['quadril'] = {"position": [f"{passo(1.6, 90, 19)}", f"-1.6-math.abs({passo(2.4, 0, 19)})", 0]}
    # o braco esquerdo cresceu demais
    a, j, h = 'braco_e0', 'ante_e0', 'mao_e0'; X, y1, y2 = [g.idx[h]['pivot'][0]] + [g.idx[q]['pivot'][1] for q in (j, h)]
    loft(g, a, [(47, 1, 5, 5.6, 'mut_carne', 11), (43, .6, 9, 9, t, 13), (36, .6, 8, 8, t, X + 1), (y1 + 1, .8, 5.6, 5.8, 'mut_carne', X + 1)], 12); loft(g, j, [(y1 + 3, .8, 6, 6.2, 'mut_carne', X + 1), (y1 - 3, .6, 8.6, 8.4, t, X + 1), (y2 + 1, .8, 6.6, 6.4, t, X + 1), (y2 - 3, .8, 7, 6, 'mut_carne', X + 1)], 12)
    for i in range(5): x = X + 1 + (i - 2) * 3.2; curva(g, h, [(x, y2 - 3, -1), (x + (i - 2) * .8, y2 - 9, -4), (x + (i - 2) * .9, y2 - 16, -5), (x + (i - 2) * .5, y2 - 24, -1)], 2, .1, 'mut_osso', 7, ey=.7)
    mais(an, a, (-8, 0, 0)); olho(g, an, 'tronco', 'olhao', (12.6, 43.4, -7.4), 5.4, 'globo_mut', (-8, -14, 0), 20, 'mut_carne')
    for i, (o, p, r, gi) in enumerate(((j, (X + 1.4, y1 - 3, -7.6), 2.6, 0), (j, (X + 8.6, y1 - 5, 0), 2.2, -80), ('tronco', (-6, 40, -6.4), 2, 14), ('tronco', (3.4, 30, -6), 1.8, 0), (a, (X + 6, 38, -5.6), 1.9, -40))): olho(g, an, o, f'olho{i}', p, r, 'globo_mut', (0, gi, 0), i * 71 + 40, 'mut_carne')
    for i in range(9): p = (-9 + i * 2.4 + (3 if i > 5 else 0), 46 - abs(i - 6) * .8, 4 + (i % 2) * 2); q = g.osso(f'ferrao{i}', 'tronco', p); corno(g, q, p, [((i - 4) * .5, 5, 3), ((i - 4) * .7, 6 + (i % 3) * 2, 2), ((i - 4) * .2, 5, -1)], 1.9, 'mut_osso', 6); an[q] = {"rotation": [f"{onda(88, i * 41, 5)}+{S}*16", 0, onda(70, i * 60, 4)]}
    # cabeca meio engolida pelo pescoco e a segunda que brota no ombro
    loft(g, c, [(43, 1, 5, 5, t), (47, -1.6, 5.4, 5.6, t), (51, -2, 5.2, 5.4, t), (54.4, -.6, 4, 4.4, t), (56.4, .6, 1.4, 1.6, t)], 12); boca(g, an, c, (0, 47, -7), 8, 6, 44, t); g.centro(c, (-2.4, 51.4, -7), (2.4, 1.2, .6), 'mut_pus', rot=(0, 12, 14)); olho(g, an, c, 'olhoc', (2.4, 51.4, -6.4), 2.1, 'globo_mut', (0, -8, 0), 10, 'mut_carne')
    n = g.osso('nuca2', 'tronco', (-9, 43, 0), (0, 0, 26)); an[n] = {"rotation": [f"{onda(150, 0, 9)}-{S}*24", onda(110, 40, 16), onda(130, 90, 9)]}; loft(g, n, [(42, 0, 3, 3, 'mut_carne', -9), (47, -1, 2.4, 2.6, 'mut_carne', -9), (50, -2, 3.8, 4, t, -9), (54, -1.6, 3.6, 4, t, -9), (56.6, 0, 1.4, 1.6, t, -9)], 10); boca(g, an, n, (-9, 49.4, -5.4), 5.4, 4, 50, t, 'boca2', 120); [g.centro(n, (-9 + s * 1.7, 52.6, -5.4), (1.4, 1.2, .5), 'mut_pus') for s in (-1, 1)]
    boca(g, an, 'tronco', (0, 34.4, -7.6), 10, 5, 46, 'mut_carne', 'bocarra', 60)
    for i in range(5): M.tentaculo(g, an, f'tent{i}_', 'tronco', ((i - 2) * 3.4, 38 - (i % 2) * 5, 7), (36 - (i % 2) * 40, (i - 2) * 30, 0), 9, 6, 4, 'c', i * 63, 100, 13, 15, .12, f"{S}*-1"); q = f'tent{i}_8'; p = g.idx[q]['pivot']; g.cano(q, (p[0], p[1], p[2] + 5), (p[0], p[1], p[2] + 20), 2.4, .06, 'mut_osso', 5, ex=.5, ey=1.2)
    for i in range(12): a_ = i * 137.5; p = (sen(a_) * 8.4, 27 + i * 1.5, 1 + cos(a_) * 6.4); q = g.osso(f'pus{i}', 'tronco', p); bola(g, q, p, (1.6, 1.5, 1.4), 'mut_pus', 6); an[q] = {"scale": f"0.8+{onda(120 + i * 9, i * 50, .34)}"}
    for s in (-1, 1): q = g.osso(f'bracinho{s + 1}', 'tronco', (s * 6, 30, -5)); curva(g, q, [(s * 6, 30, -5), (s * 9, 27, -10), (s * 6, 25, -15)], 1.3, .8, 'mut_carne', 6); [curva(g, q, [(s * 6, 25, -15), (s * 6 + k, 24, -18), (s * 6 + k * .8, 22, -19)], .5, .05, 'mut_osso', 5) for k in (-1.2, 0, 1.2)]; an[q] = {"rotation": [onda(260, s * 50, 14), onda(210, 0, 12), 0]}
    D.guerreiro_vivo(an, 1)
# ---------- 3. Serafim ----------
def serafim(g, an):
    Y = 46; o = g.osso('corpo', 'f_raiz', (0, Y, 0)); an[o] = {"position": [0, onda(56, 0, 3), f"-{S}*8"], "rotation": [f"{AND}*12", 0, onda(31, 0, 3)]}
    q = g.osso('olha', o, (0, Y, 0)); an[q] = OLHA; e = g.osso('olho', q, (0, Y, 0)); bola(g, e, (0, Y, 0), (10, 10, 9.4), 'ouro_anjo', 18); [disco(g, e, (0, Y, z), w, 'globo_anjo') for z, w in ((-9.6, 17.6),)]; an[e] = {"rotation": [onda(43, 20, 7), onda(37, 80, 12), 0], "scale": f"1+{S}*.22+{RUGE}*.12"}
    for s in (-1, 1):       # palpebras de ouro
        p = g.osso(f'palpebra{s + 1}', q, (0, Y, 0)); bola(g, p, (0, Y, 0), (11, 11, 10.8), 'ouro_anjo', 18, (46, 90) if s > 0 else (-90, -46)); [g.cubo(p, (x - 1.6, Y + s * 6, -10 + abs(x) * .3), (3.2, 7, 0), 'raio_anjo', rot=(0 if s < 0 else 180, 0, x * 3 * s), piv=(x, Y + s * 6, -10 + abs(x) * .3)) for x in range(-8, 9, 4)]; an[p] = {"rotation": [f"{s}*(math.clamp(math.sin({L}*61)*24-23,0,1)*-34+{RUGE}*16+{S}*14+{onda(50, 0, 3)})", 0, 0]}
    for k, (R, w, vel, ei) in enumerate(((19, 4.4, 34, (0, 0, 0)), (25, 4.8, -27, (62, 20, 0)), (31, 5, 21, (-54, 58, 0)))):       # rodas dentro de rodas, cheias de olhos
        b = g.osso(f'eixo{k}', o, (0, Y, 0), ei); an[b] = {"rotation": [onda(23 + k * 5, k * 70, 14), f"{L}*{(9, -13, 11)[k]}", onda(19, k * 50, 12)]}; r = g.osso(f'roda{k}', b, (0, Y, 0)); an[r] = {"rotation": [0, 0, f"{L}*{vel}+{S}*70"]}; n = 14 + k * 4; h = 2 * R * math.tan(math.pi / n)
        for i in range(n): s_ = g.osso(f'aro{k}_{i}', r, (0, Y, 0), (0, 0, i * 360 / n)); g.cubo(s_, (-h / 2 - .1, Y + R - w / 2, -1.5), (h + .2, w, 3), 'ouro_anjo', f={'north': 'anel_olhos', 'south': 'anel_olhos'}); g.cano(s_, (0, Y + R + w / 2, 0), (0, Y + R + w / 2 + 3.4, 0), .8, .05, 'luz_anjo', 5)
    for k, (y, a0, a1, h, f0, z) in enumerate(((6, 8, 74, 58, 0, 8), (0, 76, 116, 50, 60, 10), (-5, 124, 176, 46, 120, 12))):
        for s, n in ((-1, 'd'), (1, 'e')): asa_penas(g, an, o, f'asa{k}{n}', (s * 7, Y + y, z), s, 8, h, 12, 'pena_anjo', a0, a1, 74, f0, (20, 13, 16)[k], 'pena_anjo2', 'globo_anjo')
    for i in range(14): a = i * 360 / 14; r = g.osso(f'raio{i}', o, (0, Y, 14), (0, 0, a)); g.cubo(r, (-3, Y + 12, 14), (6, 34 - (i % 2) * 12, 0), 'raio_anjo', rot=(0, 0, 180), piv=(0, Y + 29 - (i % 2) * 6, 14)); an[r] = {"rotation": [0, 0, f"{L}*-9"], "scale": [1, f"1+{onda(130, i * 77, .2)}+{S}*.4", 1]}
    orbita(g, an, 'f_raiz', 'vigia', (0, Y - 4, 0), 44, 7, lambda q, p, i: (bola(g, q, p, (2.6, 2.6, 2.4), 'ouro_anjo', 8), disco(g, q, (p[0], p[1], p[2] - 2.5), 4.8, 'globo_anjo'), [g.cubo(q, (p[0] + s * 2 - (6 if s < 0 else 0), p[1] - 1, p[2] + 1), (6, 3.4, 0), 'pena_anjo', rot=(0, s * -20, s * 24)) for s in (-1, 1)]), 24, 9)
    f = g.osso('chama', o, (0, Y - 12, 0)); fogo(g, an, f, 'brasa', (0, Y - 11, 0), 9, 18, 'raio_anjo', 7, 260); g.idx[f]['rotation'] = [180, 0, 0]
    h = g.osso('halo', o, (0, Y + 34, 0)); anel(g, h, (0, Y + 34, 0), 13, 1, 'luz_anjo', 22, 'y'); [g.cano(h, (sen(a) * 13, Y + 34, cos(a) * 13), (sen(a) * 13, Y + 42 - (a // 30 % 2) * 3, cos(a) * 13), .9, .06, 'ouro_anjo', 5) for a in range(0, 360, 30)]; an[h] = {"rotation": [onda(40, 0, 5), f"{L}*-40", onda(33, 0, 5)]}
# ---------- 4. Wendigo ----------
def wendigo(g, an):
    p_ = 'wen_pele'; c = titan(g, an, p_, .84, ((0, 9),), garra='wen_osso', comp=1.62, cintura=.62, pernas=False); mais(an, 'tronco', (22, 0, 0)); mais(an, 'cabeca', (-20, 0, 0)); an['quadril'] = {"position": [0, f"math.abs({passo(2.6, 0, 22)})", 0]}
    for s, n in ((-1, 'd'), (1, 'e')):       # pernas de cervo: tres juntas
        f = 180 if s < 0 else 0; x = s * 4; a = g.osso('coxa_' + n, 'quadril', (x, 22, 0)); b = g.osso('canela_' + n, a, (x * 1.2, 13, -4.4)); d = g.osso('pe_' + n, b, (x * 1.2, 6, 3.6)); loft(g, a, [(24, .6, 3.6, 4.6, 'wen_pelo', x), (18, -1, 3.6, 4.4, 'wen_pelo', x * 1.1), (13, -4.4, 1.9, 2.1, 'wen_pelo', x * 1.2)], 9); curva(g, b, [(x * 1.2, 13, -4.4), (x * 1.2, 9, .4), (x * 1.2, 6, 3.6)], 1.9, 1.2, 'wen_pelo', 8); curva(g, d, [(x * 1.2, 6, 3.6), (x * 1.2, 2.4, .6)], 1.2, 1.3, p_, 8); [g.cano(d, (x * 1.2 + e, 2.8, .6), (x * 1.2 + e * 1.5, 0, -2.6), 1.1, .9, 'wen_chifre', 6) for e in (-.8, .8)]; fiapos(g, a, (x, 20, 0), 3.4, 8, 8, 'juba_wen', 60, 3.4)
        an[a] = {"rotation": [passo(38, f, 22), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{passo(32, f + 90, 22)})", 0, 0]}; an[d] = {"rotation": [f"-math.max(0,{passo(24, f + 90, 22)})", 0, 0]}
    costelas(g, an, 'tronco', 41, 7, 7.4, 'wen_osso', 2.2, 4.4, 2.6, .78); h = g.osso('fome', 'tronco', (0, 34, -2)); fogo(g, an, h, 'fomef', (0, 30, -2), 6, 11, 'fogo_azul2', 6); g.centro(h, (0, 33.4, -2), (3, 3, 3), 'luz_gelo', rot=(45, 45, 0)); an[h] = {"scale": f"1+{onda(130, 0, .2)}+{S}*.5"}
    for k in range(3): q = g.osso(f'gola{k}', 'tronco', (0, 43 - k * 2.4, 2)); fiapos(g, q, (0, 42 - k * 2.6, 2.4), 7 + k * .8, 13, 15, 'juba_wen', 24 - k * 10, 6.4, 0, 360, 5.4); an[q] = {"rotation": [onda(74, k * 50, 4), 0, onda(53, k * 70, 3)]}
    # cranio de cervo
    b = 'wen_osso'; loft(g, c, [(45, 1.4, 2.8, 3, p_), (49, 1, 3.2, 3.4, p_)], 10); loft(g, c, [(52, 4.4, 3, 3.4, b), (52.4, 1, 4.6, 4.8, b), (51.4, -3.4, 4.4, 4.4, b), (49.4, -8, 2.8, 3, b), (47.8, -12.6, 2.1, 2, b), (47.2, -15.4, 1.8, 1.4, b)], 12); m = g.osso('boca', c, (0, 48, -1)); loft(g, m, [(47, -2, 3, 1.4, b), (45.4, -8, 2, 1.1, b), (45, -14, 1.3, .8, b)], 9); an[m] = {"rotation": [f"6+{onda(60, 0, 3)}+{RUGE}*42+math.max(0,{S})*36", 0, 0]}
    dentada(g, c, (0, 47.2, -8), 2.6, 7, 2.4, 13, b, -100, 100, .42); dentada(g, m, (0, 45.6, -8), 2, 6, 2, 11, b, -100, 100, .38, 1)
    for s in (-1, 1):
        bola(g, c, (s * 3.4, 51.8, -4.2), (1.5, 1.9, 2.1), 'buraco', 8); g.centro(c, (s * 4.2, 51.8, -4.8), (1, 1, 1), 'luz_gelo', rot=(45, 45, 0)); fogo(g, an, c, f'vista{s + 1}', (s * 4.4, 52, -4.8), 1.5, 5, 'fogo_azul2', 3, 380); bola(g, c, (s * 1, 48.6, -15), (.6, .9, .7), 'buraco', 6); q = g.osso(f'chifre{s + 1}', c, (s * 2.6, 55, 2)); galho(g, q, (s * 2.4, 55, 2), s, 1.35, 'wen_chifre', 1.5); an[q] = {"rotation": [onda(40, 0, 1.6), 0, onda(31, 40, 1.6)]}
        for k in range(3): z = g.osso(f'trapo{s + 1}{k}', q, (s * (12 + k * 4), 66 + k * 5, 3)); g.cubo(z, (s * (12 + k * 4) - 2, 54 + k * 5, 3), (4, 12, 0), 'trapo', rot=(0, k * 50, 0)); an[z] = {"rotation": [f"{onda(90, k * 70, 14)}-{AND}*30", 0, onda(70, k * 50, 9)]}
        o = g.osso(f'orelha{s + 1}', c, (s * 4, 53, 3)); g.cubo(o, (s * 4 - 1.6, 53, 3), (3.2, 8, 0), 'juba_wen', rot=(0, 0, 180 - s * 66), piv=(s * 4, 53, 3)); an[o] = {"rotation": [0, onda(140, s * 60, 12), onda(170, s * 40, 9)]}
    cabelo(g, an, c, (0, 53, 3), 4.4, 7, 26, 'juba_wen', 84, 276, -40, 5)
    for i in range(10): p = (-7 + (i % 5) * 3.5, 43 - (i // 5) * 7, 6); q = g.osso(f'gelo{i}', 'tronco', p); corno(g, q, p, [((i % 5 - 2) * .7, 5, 4), ((i % 5 - 2) * .9, 7 - (i // 5) * 2, 3)], 1.7, 'gelo_vivo', 5); an[q] = {"scale": f"1+{onda(70, i * 50, .06)}"}
    for i in range(8): x = -6 + i * 1.7; q = g.osso(f'saia{i}', 'quadril', (x, 24, -3 if i % 2 else 3)); g.cubo(q, (x - 2.2, 11, -3 if i % 2 else 3), (4.4, 13, 0), 'trapo'); an[q] = {"rotation": [f"{onda(80, i * 40, 6)}-{AND}*20", 0, 0]}
    orbita(g, an, 'f_raiz', 'lasca', (0, 26, 0), 27, 10, lambda q, p, i: (g.cano(q, (p[0], p[1] - 4 + i % 3 * 8, p[2]), (p[0], p[1] + i % 3 * 8, p[2]), .08, 1.5, 'gelo_vivo', 5), g.cano(q, (p[0], p[1] + i % 3 * 8, p[2]), (p[0], p[1] + 7 + i % 3 * 8, p[2]), 1.5, .05, 'gelo_vivo', 5)), 34, 6); D.guerreiro_vivo(an, 1)
# ---------- 5. Abissal ----------
def abissal(g, an):
    t, v = 'abi_pele', 'abi_ventre'; Y = 34; o = g.osso('corpo', 'f_raiz', (0, Y, 0)); an[o] = {"position": [0, onda(52, 0, 3.4), f"-{S}*14"], "rotation": [f"{onda(52, 60, 4)}-{S}*10+math.clamp(q.vertical_speed*-3,-24,24)", onda(37, 0, 5), onda(31, 0, 4)]}
    loft(g, o, [(Y + 6, -15, 12, 9, t), (Y + 4, -10, 16, 15, t), (Y + 1, -2, 17.4, 17, t), (Y, 7, 15, 14.6, t), (Y + .4, 16, 11, 10.6, t)], 18, v); r = 'abi_boca'; bola(g, o, (0, Y - 1, -8), (13.4, 9.6, 8), r, 14)
    m = g.osso('boca', o, (0, Y - 6, 2)); loft(g, m, [(Y - 9, 2, 15, 8, v), (Y - 12, -8, 15.4, 7, v), (Y - 12, -17, 12.4, 5, v), (Y - 11, -21, 7, 2.6, v)], 16); g.cubo(m, (-11, Y - 7.4, -18), (22, .4, 20), r); an[m] = {"rotation": [f"8+{onda(44, 0, 5)}+{RUGE}*30+math.max(0,{S})*34-math.max(0,-{S})*10", 0, 0]}
    dentada(g, o, (0, Y + 1, -4), 14.4, 15, 13, 17, 'dente_abi', -92, 92, 1.1); dentada(g, m, (0, Y - 8.6, -6), 13.4, 15, 15, 15, 'dente_abi', -92, 92, 1.1, 1); dentada(g, o, (0, Y, -3), 11, 11, 7, 11, 'dente_abi', -84, 84, .7)
    for s in (-1, 1):
        for k, (x, y, z, q) in enumerate(((10.4, 12, -11, 3), (14.4, 7.6, -7.4, 1.9), (12.6, 13.6, -4, 1.5))): olho(g, an, o, f'olho{s + 1}{k}', (s * x, Y + y, z), q, 'globo_eclipse' if k else 'globo_anjo', (0, s * -(26 + k * 24), 0), k * 60 + s * 40, 'abi_pele2')
        for k in range(8): g.centro(o, (s * (16.6 - k * .3), Y + 4 - (k % 2) * 5, -4 + k * 2.6), (1.4, 1.4, 1.4), 'luz_abi', rot=(45, 45, 0))
        ant = g.osso(f'nada{s + 1}0', o, (s * 15, Y - 2, 2)); x = s * 15       # nadadeiras largas em tres juntas
        for k in range(3): w = (16, 14, 11)[k]; b = ant if k == 0 else g.osso(f'nada{s + 1}{k}', ant, (x, Y - 2, 2)); h = (24, 21, 15)[k]; g.cubo(b, (x if s > 0 else x - w, Y - 2, 2 - h * .3), (w, 0, h), 'abi_nad', rot=(0, s * -(8 + k * 9), 0), piv=(x, Y - 2, 2)); g.cano(b, (x, Y - 2, 2 - h * .3), (x + s * w, Y - 2, 2 - h * .3 + (3 + k)), 1.7 - k * .4, 1.2 - k * .4, 'abi_pele2', 7); an[b] = {"rotation": [onda(74, -k * 40, 6), f"{s}*{AND}*{8 + k * 4}", f"{s}*({onda(74, -k * 52, 15 + k * 5)}-{S}*24)"]}; x += s * w; ant = b
    ant = o; z = 15.         # cauda de peixe-serpente
    for k in range(9): e = g.osso(f'cauda{k}', ant, (0, Y, z)); r0, r1 = 11 * (1 - k / 9) ** .8 + .6, 11 * (1 - (k + 1) / 9) ** .8 + .6; g.cano(e, (0, Y, z), (0, Y, z + 7.4), r0, r1, t, 12, ex=.86, barriga=v); g.cubo(e, (0, Y + r0 * .8, z), (0, 12 - k * .7, 7.4), 'abi_nad', rot=(0, 0, 180), piv=(0, Y + r0 * .8 + 6 - k * .35, z + 3.7)); an[e] = {"rotation": [onda(66, -k * 38, 3), f"{onda(66, -k * 42, 6 + k)}", 0]}; z += 7; ant = e
    [g.cubo(ant, (0, Y - (0 if s > 0 else 20), z), (0, 20, 15), 'abi_nad', rot=(s * -24 + (180 if s > 0 else 0), 0, 0), piv=(0, Y + s * 10, z + 7)) for s in (-1, 1)]
    for k in range(7): p = (0, Y + 16.4 - abs(k - 2) * .7, -8 + k * 4); q = g.osso(f'espinho{k}', o, p); g.cano(q, p, (0, p[1] + 17 - k, p[2] + 7), 1.1, .1, 'dente_abi', 6); g.cubo(q, (0, p[1] - 1, p[2]), (0, 14 - k, 7), 'abi_nad', rot=(180, 0, 0), piv=(0, p[1] + 6 - k / 2, p[2] + 3.5)); an[q] = {"rotation": [f"{onda(70, k * 36, 5)}-{S}*16", 0, onda(58, k * 40, 5)]}
    ant = g.osso('isca0', o, (0, Y + 15, -9)); p = (0, Y + 15, -9)             # a isca que chama
    for k, d in enumerate(((0, 9, -2), (0, 8, -7), (0, 3, -10), (0, -4, -8), (0, -8, -3))): n = (p[0], p[1] + d[1], p[2] + d[2]); b = ant if k == 0 else g.osso(f'isca{k}', ant, p); g.cano(b, p, n, 1.4 - k * .16, 1.24 - k * .16, 'abi_pele2', 7); an[b] = {"rotation": [f"{onda(58, -k * 44, 6)}+{S}*8", onda(43, -k * 40, 9), 0]}; ant, p = b, n
    q = g.osso('luz', ant, p); bola(g, q, p, (3.8, 4.2, 3.8), 'luz_abi', 10); [g.cubo(q, (p[0] - 1.6, p[1] - 12, p[2]), (3.2, 10, 0), 'fogo_azul2', rot=(0, a, 0), piv=p) for a in (0, 60, 120)]; an[q] = {"scale": f"1+{onda(150, 0, .16)}+{S}*.6"}
    for i in range(10): M.tentaculo(g, an, f'braco{i}_', o, (sen(i * 36) * 10, Y - 9, 6 + cos(i * 36) * 7), (62 - (i % 3) * 14, i * 36, 0), 11, 6.4, 5, 'b', i * 47, 78, 10, 13, .08, f"{S}*-1")
# ---------- 6. Marionete ----------
def boneco(g, an):
    por, jun = 'por', 'junta'; pulo = lambda v, f, a: f"math.round(math.sin({L}*{v}+{f})*2.4)/2.4*{a}"        # movimento de corda: anda aos trancos
    g.osso('quadril', 'f_raiz', (0, 26, 0)); an['quadril'] = {"position": [0, f"5+{pulo(70, 0, 1.6)}", 0], "rotation": [f"{AND}*14", 0, pulo(53, 0, 4)]}; bola(g, 'quadril', (0, 25, 0), (5, 4, 4), por, 12); bola(g, 'quadril', (0, 29.4, 0), (3, 2.6, 2.8), jun, 10); g.osso('tronco', 'quadril', (0, 29.4, 0)); an['tronco'] = {"rotation": [f"{pulo(61, 40, 5)}+{S}*22", f"{pulo(47, 90, 9)}+{S}*{V1}*40", pulo(39, 0, 5)]}
    loft(g, 'tronco', [(30.4, 0, 4, 3.4, por), (34, 0, 5.4, 4.4, por), (39, .2, 7.4, 5.2, por), (43, .4, 6.4, 4.4, por), (45, .4, 2.6, 2.6, por)], 14); g.centro('tronco', (0, 38.4, -5.4), (5, 6.4, 1), 'buraco'); h = g.osso('engrena', 'tronco', (0, 38.4, -5)); anel(g, h, (0, 38.4, -5.6), 2.4, .5, 'ouro_anjo', 10); [g.haste(h, (0, 38.4, -5.6), (sen(a) * 3, 38.4 + cos(a) * 3, -5.6), .6, 'ouro_anjo') for a in range(0, 360, 60)]; an[h] = {"rotation": [0, 0, f"math.floor({L}*4)*30"]}
    for bi, (y, ab, z) in enumerate(((42, 26, 0), (39, 58, 2.4), (36, 92, 4))):
        for s, n in ((-1, 'd'), (1, 'e')):
            X = s * (8 + bi * .4); a = g.osso(f'braco_{n}{bi}', 'tronco', (X, y, z), (0, 0, s * ab)); b = g.osso(f'ante_{n}{bi}', a, (X, y - 13, z)); m = g.osso(f'mao_{n}{bi}', b, (X, y - 26, z)); bola(g, a, (X, y, z), (2.6,) * 3, jun, 9); loft(g, a, [(y - 1.6, z, 1.9, 1.9, por, X), (y - 5, z, 2.4, 2.4, 'por2', X), (y - 11, z, 1.6, 1.6, por, X)], 9); bola(g, b, (X, y - 13, z), (2.1,) * 3, jun, 9); loft(g, b, [(y - 14.4, z, 1.7, 1.7, por, X), (y - 18, z, 2.2, 2.2, 'por2', X), (y - 24, z, 1.3, 1.3, por, X)], 9); bola(g, m, (X, y - 26, z), (1.7,) * 3, jun, 8); bola(g, m, (X, y - 28.4, z), (2, 2, 1.2), por, 8)
            [curva(g, m, [(X + k * 1.1, y - 29.6, z), (X + k * 1.7, y - 33, z - .8), (X + k * 1.9, y - 36.6, z - .2), (X + k * 1.7, y - 41, z + 1.4)], .62, .05, 'por2' if k % 2 else 'por', 6) for k in (-1.5, -.5, .5, 1.5)]
            f = bi * 100 + (0 if s < 0 else 60); u = f"math.sin(math.clamp({K}*1.6-{r3(bi * .18 + (0 if s < 0 else .1))},0,1)*180)"; an[a] = {"rotation": [f"-14+{pulo(58 + bi * 7, f, 16)}-{u}*{104 - bi * 14}", 0, f"{s}*{pulo(43, f, 9)}"]}; an[b] = {"rotation": [f"-34+{pulo(66, f + 50, 18)}+{u}*20", 0, 0]}; an[m] = {"rotation": [pulo(90, f, 20), 0, 0]}
    c = g.osso('cabeca', 'tronco', (0, 45, .4)); an[c] = {"rotation": [f"{pulo(49, 0, 9)}+q.target_x_rotation*0.5", "q.target_y_rotation*0.7", f"{pulo(37, 60, 16)}+math.floor(math.clamp(math.sin({L}*23)*6-5,0,1)*3)*30"]}; bola(g, c, (0, 46.4, .4), (2, 1.8, 2), jun, 8)
    bola(g, c, (0, 54, .8), (6.6, 7.4, 5.6), 'por2', 14); bola(g, c, (0, 53.4, -1.6), (5.4, 6, 4), 'buraco', 12); m = g.osso('boca', c, (0, 53, -4)); dentada(g, m, (0, 58.4, -1), 4.6, 4.6, 4.6, 9, 'osso_sangue', -86, 86, .7); dentada(g, m, (0, 48.6, -1), 4.4, 4.6, 5, 9, 'osso_sangue', -86, 86, .7, 1); olho(g, an, m, 'dentro', (0, 53.6, -4.6), 2.2, 'globo_sangue', (0, 0, 0), 30, 'sangue')
    for s in (-1, 1):        # o rosto pintado e uma porta de duas folhas
        q = g.osso(f'mascara{s + 1}', c, (s * 6.2, 53.8, -3)); x0 = 0 if s > 0 else -6.4; X_, Y_ = g.pos['boneca']; u = 32 if s > 0 else 0; g.idx[q].setdefault('cubes', []).append({"origin": [x0, 47, -6.6], "size": [6.4, 13.4, .8], "uv": {"north": {"uv": [X_ + u, Y_], "uv_size": [32, 64]}, **{f: {"uv": list(g.pos['por']), "uv_size": [12, 26]} for f in ('south', 'east', 'west', 'up', 'down')}}}); an[q] = {"rotation": [0, f"{s}*-(math.max(0,{S})*104+{RUGE}*112+math.max(0,{onda(90, 0, 3)}))", 0]}
    cabelo(g, an, c, (0, 58, 1.4), 6, 9, 30, 'mecha_boneca', 70, 290, -30, 6.6); [disco(g, c, (s * 6.4, 58, -1), 6, 'flor_fogo', (0, s * 50, 0)) for s in (-1, 1)]
    for k in range(3):
        for i in range(10): a = i * 36 + k * 18; q = g.osso(f'saia{k}_{i}', 'quadril', (0, 27, 0), (0, a, 0)); w = 6.4 + k * 1.4; h = 14 + k * 5; g.cubo(q, (-w / 2, 26 - h, -3.6 - k * .4), (w, h, 0), 'pano_teatro', rot=(26 + k * 8, 0, 0), piv=(0, 26, -3.6)); an[q] = {"rotation": [f"{onda(70, i * 40 + k * 50, 6)}+{S}*14", 0, onda(55, i * 60, 4)]}
    for s, n in ((-1, 'd'), (1, 'e')): a = g.osso('perna_' + n, 'quadril', (s * 3.4, 23, 0)); b = g.osso('canela_' + n, a, (s * 3.6, 13, 0)); bola(g, a, (s * 3.4, 23, 0), (2.2,) * 3, jun, 8); g.cano(a, (s * 3.4, 22, 0), (s * 3.6, 14, 0), 2, 1.5, por, 9); bola(g, b, (s * 3.6, 13, 0), (1.9,) * 3, jun, 8); g.cano(b, (s * 3.6, 12, 0), (s * 3.6, 3, 0), 1.7, 1, 'por2', 9); g.cano(b, (s * 3.6, 3, 0), (s * 3.6, -1, -3), 1.2, .4, jun, 7); an[a] = {"rotation": [f"{pulo(64, s * 90, 16)}", 0, pulo(41, s * 60, 7)]}; an[b] = {"rotation": [f"14+{pulo(72, s * 70, 14)}", 0, 0]}
    z = g.osso('cruz', 'f_raiz', (0, 92, 0)); an[z] = {"position": [0, onda(70, 0, 2), 0], "rotation": [onda(49, 0, 8), onda(33, 0, 14), f"{onda(41, 60, 9)}-{S}*16"]}; g.centro(z, (0, 92, 0), (46, 2.4, 3.4), 'madeira'); g.centro(z, (0, 93.4, 0), (3.4, 2.4, 40), 'madeira'); g.centro(z, (0, 92, -14), (24, 1.8, 2.6), 'madeira'); [g.centro(z, (x, 92.4, 0), (2.6, 3.4, 4.2), 'ouro_anjo') for x in (-22, 22)]
    for i, (x, zz, b) in enumerate(((-22, 0, 'mao_d0'), (22, 0, 'mao_e0'), (-11, -14, 'mao_d1'), (11, -14, 'mao_e1'), (-8, 0, 'mao_d2'), (8, 0, 'mao_e2'), (0, -18, 'c'), (0, 18, 't'))):        # os fios descem da cruz ate perto de cada mao
        f_ = g.osso(f'fio{i}', z, (x, 91, zz)); y = 60 if b in 'ct' else 44; g.cubo(f_, (x - .14, y, zz), (.28, 91 - y, 0), 'linha'); g.cubo(f_, (x, y, zz - .14), (0, 91 - y, .28), 'linha'); an[f_] = {"rotation": [pulo(58, i * 47, 3), 0, pulo(43, i * 60, 3)]}
    for s in (-1, 1):        # as maos de quem segura a cruz
        q = g.osso(f'dono{s + 1}', z, (s * 13, 96, 0)); bola(g, q, (s * 13, 98, 2), (5, 3.4, 6), 'buraco', 9); [curva(g, q, [(s * (13 + k * 2.2), 98, -2), (s * (13 + k * 2.5), 96, -7), (s * (13 + k * 2.4), 91, -6)], 1.2, .1, 'buraco', 6) for k in (-1.5, -.5, .5, 1.5)]; an[q] = {"rotation": [pulo(66, s * 80, 5), 0, 0]}
# ---------- 7. Mariposa ----------
def mariposa(g, an):
    t = 'mar_pelo'; c = titan(g, an, 'mar_casca', .86, ((0, 14), (8, 34)), pernas=False, garra='osso', braco_t='mar_casca', comp=1.3, cintura=.66); an['quadril'] = {"position": [0, f"10+{onda(150, 0, 2.4)}", 0], "rotation": [f"{AND}*28", 0, onda(40, 0, 3)]}
    for k in range(4): q = g.osso(f'gola{k}', 'tronco', (0, 44 - k * 3, 1)); fiapos(g, q, (0, 43 - k * 3, 1), 5.6 + k * .7, 10, 14, 'juba_mar', 44 - k * 14, 5.4, 0, 360, 4.6); an[q] = {"rotation": [onda(82, k * 50, 4), 0, onda(63, k * 40, 3)]}
    ant = 'quadril'; y, z = 24., 1.          # abdome em gomos que se curva para a frente
    for k in range(9): e = g.osso(f'gomo{k}', ant, (0, y, z), (16 if k == 0 else -5, 0, 0)); r = 5.4 * math.sin((k + 2.4) / 11.4 * math.pi) + .9; bola(g, e, (0, y - 2, z), (r, 3, r * .94), t if k % 2 else 'mar_casca', 11); fiapos(g, e, (0, y - 1, z), r * .9, 5, 9, 'juba_mar', 66, 3.4); k % 2 == 0 and [g.centro(e, (s * r * .8, y - 2, z - r * .5), (1.2, 1.2, 1.2), 'luz_mar', rot=(45, 45, 0)) for s in (-1, 1)]; an[e] = {"rotation": [f"{onda(88, -k * 30, 4)}-{S}*7", onda(66, -k * 34, 3), 0]}; y -= 4; ant = e
    corno(g, ant, (0, y + 1, z), [(0, -4, -1), (0, -4, -3)], 1.5, 'osso', 6); loft(g, c, [(45, .6, 2.6, 2.8, t), (48, -.6, 4.4, 4.6, t), (51.6, -.6, 5.4, 5.4, t), (55, 0, 4.4, 4.6, t), (57, .6, 1.8, 2, t)], 13); boca(g, an, c, (0, 47.6, -4.8), 4, 3.6, 46, 'mar_casca')
    for s in (-1, 1):
        q = g.osso(f'vista{s + 1}', c, (s * 3.8, 52, -3.4)); bola(g, q, (s * 3.8, 52, -3.4), (3, 3.6, 2.8), 'luz_mar', 11); g.centro(q, (s * 3.9, 52, -6.2), (1.2, 4, .4), 'buraco'); an[q] = {"scale": f"1+{onda(110, 0, .05)}+{S}*.24"}
        e = g.osso(f'antena{s + 1}', c, (s * 1.8, 56, -2)); P = [(s * 1.8, 56, -2), (s * 5, 63, -6), (s * 10, 69, -9), (s * 16, 72, -9)]; curva(g, e, P, .7, .3, 'mar_casca', 5); [g.cubo(e, (p[0] - 3.4, p[1], p[2]), (6.8, 6.4 - i, 0), 'antena', rot=(180, 0, s * -(28 + i * 16)), piv=(p[0], p[1] + 2, p[2])) for i, p in enumerate(((s * 3.4, 59, -4), (s * 7, 66, -7.4), (s * 12.6, 70, -9)))]; an[e] = {"rotation": [f"{onda(94, s * 40, 9)}-{S}*24", 0, onda(76, s * 70, 8)]}
    for s, n in ((-1, 'd'), (1, 'e')):        # quatro asas inteiras, de olho aberto
        for k, (w, h, r, y, tt, a) in enumerate(((54, 62, 52, 40, 'asa_mar', 34), (42, 48, 122, 34, 'asa_mar2', 28))):
            o = g.osso(f'asa{n}{k}', 'tronco', (s * 2.4, y, 5 + k)); b = g.osso(f'asa{n}{k}p', o, (s * 2.4, y, 5 + k), (0, 0, -s * r)); g.cubo(b, (s * 2.4 - w / 2, y, 5 + k), (w, h, 0), tt, vira=s > 0); g.cano(b, (s * 2.4, y, 5 + k), (s * (2.4 + w * .16), y + h * .8, 5 + k), 1, .2, 'mar_casca', 6); an[o] = {"rotation": [f"{onda(150, k * -40 + 90, 7)}", f"{s}*({onda(150, k * -40, a)}-6-{S}*46+{RUGE}*20)", 0]}; an[b] = {"rotation": [0, 0, f"{s}*({onda(75, k * 50, 5)}+{AND}*{-14 if k else 10})"]}
    g.centro('tronco', (0, 38, -5.4), (7, 7.6, .4), 'caveira'); [bola(g, 'tronco', (s * 1.8, 38.8, -5.8), (1.2, 1.4, .8), 'buraco', 7) for s in (-1, 1)]; dentada(g, 'tronco', (0, 35, -3.8), 2.4, 2, 2, 6, 'osso', -60, 60, .4)
    C.petalas_soltas(g, an, 'f_raiz', (0, 30, 0), 36, 16, 'luz_mar', 1.4, 60, 22)
    orbita(g, an, 'f_raiz', 'filha', (0, 34, 0), 34, 7, lambda q, p, i: [g.cubo(q, (p[0] - (6 if s < 0 else 0), p[1] - 3 + i % 3 * 7, p[2]), (6, 6, 0), 'asa_mar', rot=(0, s * 34, s * -20), vira=s > 0, piv=(p[0], p[1] + i % 3 * 7, p[2])) for s in (-1, 1)], 52, 9); D.guerreiro_vivo(an, 2)
# ---------- 8. Ceifador ----------
def ceifador(g, an):
    m1, m2, b = 'manto', 'manto2', 'osso_noite'; c = titan(g, an, m2, .92, ((0, 14),), pernas=False, garra=b, braco_t=b, comp=1.34, cintura=.8); flutua(an, 3, 48)
    loft(g, 'quadril', [(30, 0, 5.4, 4.6, m2), (22, 0, 7, 6.4, m2), (12, 1, 9.4, 9, m2), (4, 2.6, 11.4, 11.4, m2)], 16, tampa=(0, 0))
    for k in range(2):
        for i in range(14): a = i * 360 / 14 + k * 13; r = 6.4 + k * 2; q = g.osso(f'barra{k}_{i}', 'quadril', (0, 18 - k * 4, 1), (0, a, 0)); g.cubo(q, (-3.4, -14 + k * 4, -r - 2), (6.8, 30, 0), m1, rot=(14, 0, 0), piv=(0, 16, -r - 2)); an[q] = {"rotation": [f"{onda(64, i * 47 + k * 80, 7)}+{AND}*-12", 0, onda(51, i * 60, 5)]}
    loft(g, 'tronco', [(27, 0, 5.4, 4.6, m2), (33, .2, 7, 5.8, m2), (39, .6, 9, 6.6, m2), (43, .8, 7.4, 5.4, m2), (46, .6, 3.8, 3.6, m2)], 14, tampa=(0, 0)); costelas(g, an, 'tronco', 41, 5, 7.6, b, 2.4, 5.2, 2.6, .8)
    for s, n in ((-1, 'd'), (1, 'e')):
        bola(g, 'tronco', (s * 8, 42, 1), (4.8, 3.4, 5), m2, 10); P = g.idx[f'braco_{n}0']['pivot']; X = P[0] * 8.2 / 7; loft(g, f'braco_{n}0', [(P[1] + 2, P[2], 3.6, 3.8, m2, X), (P[1] - 8, P[2], 3.6, 3.8, m2, X), (P[1] - 13, P[2], 4.6, 5, m2, X)], 11, tampa=(0, 0)); Y = g.idx[f'ante_{n}0']['pivot'][1]; [g.cubo(g.osso(f'manga{n}{i}', f'ante_{n}0', (X, Y, .8)), (X - 3, Y - 13, .8 + (i - 1) * 3.6), (6, 16, 0), m1, rot=(0, i * 60, 0)) for i in range(3)]
        for i in range(3): an[f'manga{n}{i}'] = {"rotation": [f"24+{onda(80, i * 50, 8)}", 0, onda(66, i * 70, 6)]}
        for k in range(4): q = g.osso(f'capa{n}{k}', 'tronco', (s * (3 + k * 2.4), 43, 6)); g.cubo(q, (s * (3 + k * 2.4) - 4.4, 7 + k * 3, 6.4 + k * .3), (8.8, 37, 0), m1); an[q] = {"rotation": [f"16+{onda(58, k * 40, 7)}+{AND}*30-{S}*20", 0, f"{s}*({k * 5}+{onda(47, k * 60, 4)})"]}
    # capuz fundo com a caveira la dentro
    bola(g, c, (0, 52.4, 1.6), (6.8, 8, 6.4), m2, 14); [g.haste(c, (s * 5.2, 45.6, -4), (s * 4.4, 57.4, -5), 2.2, m2) for s in (-1, 1)]; g.haste(c, (-4.4, 57.6, -4.8), (0, 61.6, -5.6), 2.4, m2); g.haste(c, (4.4, 57.6, -4.8), (0, 61.6, -5.6), 2.4, m2); corno(g, c, (0, 59, 2), [(0, 2.4, 4), (0, -.6, 5), (0, -3, 4)], 4, m2, 9); bola(g, c, (0, 52, -2.8), (4.2, 5.2, 3), 'buraco', 10); bola(g, c, (0, 52.2, -4.2), (3.3, 3.9, 2.4), b, 11); boca(g, an, c, (0, 49.4, -5.2), 3.8, 3, 40, b)
    for s in (-1, 1): bola(g, c, (s * 1.5, 52.6, -6.3), (1.05, 1.15, .7), 'buraco', 7); g.centro(c, (s * 1.5, 52.6, -6.9), (.9, .9, .3), 'luz_alma2', rot=(0, 0, 45)); fogo(g, an, c, f'vista{s + 1}', (s * 1.7, 52.8, -6.9), 1.2, 4.4, 'fogo_noite', 3, 360)
    # a foice
    h = g.osso('foice', 'mao_d0', (g.idx['mao_d0']['pivot'][0], g.idx['mao_d0']['pivot'][1] - 1.5, .8), (58, 0, 0)); x, y, z = g.idx[h]['pivot']; curva(g, h, [(x, y - 22, z), (x, y, z + .8), (x, y + 24, z), (x, y + 40, z - 1)], 1, 1.1, 'madeira', 8); anel(g, h, (x, y + 38, z), 2, .6, 'luz_alma2', 10, 'y'); P = [(x, y + 40, z), (x, y + 45, z - 9), (x, y + 45, z - 19), (x, y + 41, z - 29), (x, y + 33, z - 38), (x, y + 23, z - 44)]
    for i in range(5): g.cano(h, P[i], P[i + 1], 4.6 - i * .86, 4.6 - (i + 1) * .9, 'foice', 6, ex=.2, ey=1.3); g.cano(h, (x, P[i][1] - 4.4 + i * .8, P[i][2] + .4), (x, P[i + 1][1] - 4.4 + (i + 1) * .8, P[i + 1][2] + .4), .5, .4, 'luz_alma2', 5)
    corno(g, h, (x, y + 40, z), [(0, 3, 5), (0, 0, 6)], 2, 'foice', 6)
    # o relogio atras dele, contando ao contrario
    r = g.osso('hora', 'tronco', (0, 50, 12)); disco(g, r, (0, 50, 12), 46, 'relogio'); an[r] = {"rotation": [0, 0, f"{L}*-6"], "scale": f"1+{onda(60, 0, .03)}+{S}*.14"}
    for k, (cc, w, v) in enumerate(((16, 3, 220), (20, 1.8, 40))): q = g.osso(f'ponteiro{k}', 'tronco', (0, 50, 11.4)); g.cano(q, (0, 50, 11.4), (0, 50 + cc * .5, 11.4), .7, w * .5, 'ouro_anjo', 5, ey=.3); g.cano(q, (0, 50 + cc * .5, 11.4), (0, 50 + cc, 11.4), w * .5, .05, 'ouro_anjo', 5, ey=.3); an[q] = {"rotation": [0, 0, f"math.floor({L}*{4 if k == 0 else 1})*{6 if k == 0 else 30}"]}
    for i in range(6):        # correntes com lanternas de alma
        a = i * 60; o = g.osso(f'corr{i}', 'quadril', (0, 24, 0), (0, a, 0)); ant = o; p = (0, 24, -8)
        for k in range(6): e = g.osso(f'elo{i}_{k}', ant, p); anel(g, e, (p[0], p[1] - 1.8, p[2]), 1.6, .4, 'corrente', 8, 'z' if k % 2 else 'x', lados=5); an[e] = {"rotation": [f"{onda(70, -k * 40 + i * 50, 8)}+{8 if k < 3 else 4}", 0, onda(56, -k * 36, 7)]}; p = (p[0], p[1] - 3, p[2]); ant = e
        g.centro(ant, (p[0], p[1] - 2, p[2]), (2.6, 3.4, 2.6), 'luz_alma2'); fogo(g, an, ant, f'alma{i}', (p[0], p[1] - 1, p[2]), 3, 6, 'fogo_noite', 3)
    D.guerreiro_vivo(an, 1)
# ---------- 9. Eclipse ----------
def eclipse(g, an):
    t = 'cosmos'; c = titan(g, an, t, 1.24, ((0, 12), (7, 34)), garra='luz_sol', barriga='cosmos2', comp=1.18, cintura=.86)
    h = g.osso('vazio', 'tronco', (0, 35.4, -5.6)); bola(g, h, (0, 35.4, -5), (4.4, 4.4, 2.6), 'buraco', 14); anel(g, h, (0, 35.4, -7), 5, .8, 'luz_sol', 20); an[h] = {"rotation": [0, 0, f"{L}*70"], "scale": f"1+{onda(100, 0, .07)}+{S}*.5"}
    for i in range(10): q = g.osso(f'suga{i}', h, (0, 35.4, -7), (0, 0, i * 36)); g.cubo(q, (-1.6, 40, -7), (3.2, 9, 0), 'coroa_sol', rot=(0, 0, 180 + 24), piv=(0, 44.4, -7)); an[q] = {"scale": [1, f"1+{onda(210, i * 66, .34)}", 1]}
    bola(g, c, (0, 50.4, 0), (6, 6.8, 6), 'buraco', 16); anel(g, c, (0, 50.4, 0), 6.6, .5, 'luz_sol', 22); [g.centro(c, (s * 2.2, 51, -5.8), (2.6, .7, .5), 'luz_sol', rot=(0, s * -16, s * 14)) for s in (-1, 1)]; g.centro(c, (0, 53.6, -5.4), (.8, 2.6, .5), 'luz_sol'); loft(g, c, [(43, .6, 3, 3, t), (46, .2, 3.4, 3.4, t)], 10)
    # o sol apagado atras da cabeca
    o = g.osso('sol', 'tronco', (0, 52, 14)); an[o] = {"scale": f"1+{onda(46, 0, .03)}+{S}*.22+{RUGE}*.2"}; bola(g, o, (0, 52, 15), (15, 15, 2.4), 'buraco', 28); anel(g, o, (0, 52, 14), 15.6, .8, 'luz_sol', 30); disco(g, o, (0, 52, 17.8), 23, 'globo_eclipse')
    for k, (n, h_, w, v) in enumerate(((20, 13, 6.4, 5), (14, 23, 5.6, -8))):
        r = g.osso(f'coroa{k}', o, (0, 52, 15 + k)); an[r] = {"rotation": [0, 0, f"{L}*{v}"]}
        for i in range(n): q = g.osso(f'plasma{k}_{i}', r, (0, 52, 15 + k), (0, 0, i * 360 / n)); hh = h_ * (.62 + .38 * ((i * .618) % 1)); g.cubo(q, (-w / 2, 66, 15 + k), (w, hh, 0), 'coroa_sol', rot=(0, 0, 180), piv=(0, 66 + hh / 2, 15 + k)); an[q] = {"rotation": [0, 0, onda(120, i * 71, 7)], "scale": [1, f"1+{onda(140 + k * 30, i * 97, .12)}", 1]}
    for s, n in ((-1, 'd'), (1, 'e')):
        for k in range(3): corno(g, 'tronco', (s * (7 + k * 2.4), 44 - k * 1.6, 1), [(s * (1.6 + k), 4.4, 0), (s * (2 + k), 5 - k, 1)], 1.7 - k * .2, 'luz_sol' if k == 1 else 'cosmos2', 6)
        for bi in (0, 1): p = g.idx[f'ante_{n}{bi}']['pivot']; [anel(g, f'ante_{n}{bi}', (p[0], p[1] - 3 - k * 3.4, p[2]), 3.3 - k * .3, .4, 'luz_sol', 14, 'y') for k in range(2)]; a = g.osso(f'astro{n}{bi}', f'mao_{n}{bi}', (p[0], p[1] - 20, p[2] - 3)); bola(g, a, (p[0], p[1] - 20, p[2] - 3), (2.2,) * 3, 'luz_sol' if (bi + (s > 0)) % 2 else 'rocha_astro', 9); anel(g, a, (p[0], p[1] - 20, p[2] - 3), 3.8, .3, 'luz_roxa', 14, 'y', ey=.4); an[a] = {"rotation": [20, f"{L}*130", 14], "scale": f"1+{onda(140, bi * 80, .14)}+{S}*.5"}
        for k in range(5): q = g.osso(f'manto{n}{k}', 'tronco', (s * (1.6 + k * 2), 43, 6)); g.cubo(q, (s * (1.6 + k * 2) - 4.4, 4 + k * 3, 6.4 + k * .4), (8.8, 39 - k * 2, 0), 'mecha_astro'); an[q] = {"rotation": [f"14+{onda(62, k * 44, 7)}+{AND}*32-{S}*18", 0, f"{s}*({k * 6}+{onda(50, k * 60, 4)})"]}
    cabelo(g, an, c, (0, 55, 1), 5.4, 8, 28, 'mecha_astro', 80, 280, -20, 6)
    orbita(g, an, 'f_raiz', 'planeta', (0, 34, 0), 36, 8, lambda q, p, i: (bola(g, q, p, ((2.2, 3.6, 1.6, 2.8)[i % 4],) * 3, 'rocha_astro' if i % 2 else 'cosmos2', 8), i % 4 == 1 and anel(g, q, p, 5.6, .5, 'luz_sol', 16, 'y', ey=.3)), 26, 12); D.guerreiro_vivo(an, 2)
# ---------- 10. Hidra ----------
def hidra(g, an):
    t, v = 'hid_esc', 'hid_ventre'; Y = 24; o = g.osso('corpo', 'f_raiz', (0, Y, 0)); an[o] = {"position": [0, f"math.abs({passo(2.4, 0, 20)})+{onda(60, 0, .8)}", f"-{S}*8"], "rotation": [f"{passo(4, 60, 20)}-{S}*10", 0, onda(33, 0, 1.6)]}
    loft(g, o, [(Y + 9, -15, 7, 7, t), (Y + 6, -11, 11, 11, t), (Y + 3, -3, 12.4, 12.4, t), (Y + 2, 7, 11.6, 11.4, t), (Y + 2, 16, 7.6, 7.4, t)], 16, v)
    for i, (s, tras) in enumerate(((-1, 0), (1, 0), (-1, 1), (1, 1))):
        f = (0, 180, 200, 20)[i]; x = s * 9.6; z = 11 if tras else -9; a = g.osso(f'perna{i}', o, (x, Y + 1, z)); b = g.osso(f'pe{i}', a, (x * 1.16, 11, z + (3 if tras else -2))); loft(g, a, [(Y + 5, z, 5.4, 7, t, x * .92), (18, z, 5.6, 6.4, t, x * 1.08), (10.6, z + (3 if tras else -2), 3.8, 4, t, x * 1.16)], 11); loft(g, b, [(12, z + (3 if tras else -2), 3.9, 4, t, x * 1.16), (5, z + 1, 3, 3.2, t, x * 1.16), (1.8, z - 1, 4.4, 4.6, t, x * 1.16), (.2, z - 2, 4.6, 5, t, x * 1.16)], 11); [curva(g, b, [(x * 1.16 + k, 2, z - 5), (x * 1.16 + k * 1.2, 2.4, z - 8), (x * 1.16 + k * 1.2, 0, z - 11)], 1.1, .08, 'hid_osso', 6) for k in (-3, 0, 3)]; an[a] = {"rotation": [f"{passo(34, f, 20)}" + ('' if tras else f"-{S}*20"), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{passo(28, f + 90, 20)})", 0, 0]}
    N = 7
    for h, (px, py, gx, gy, k) in enumerate(((0, 9, -68, 0, 1.2), (-5, 8, -56, 26, 1), (5, 8, -56, -26, 1), (-8.4, 5, -38, 54, .86), (8.4, 5, -38, -54, .86))):       # cinco pescocos, cinco cabecas, cada uma com a propria vontade
        ant = o; p = (px, Y + py, -13 + abs(px) * .5); f0 = h * 73; bate = f"math.sin(math.clamp({K}*1.7-{r3(h * .14)},0,1)*180)"
        for i in range(N): e = g.osso(f'pesc{h}_{i}', ant, p, (gx, gy, 0) if i == 0 else ((9 if i > 2 else 2), 0, 0)); r0, r1 = (4.4 - i * .28) * k, (4.4 - (i + 1) * .28) * k; g.cano(e, p, (p[0], p[1], p[2] - 6.6 * k), r0, r1, t, 11, barriga=v); q = (p[0], p[1] + r0 * .8, p[2] - 3 * k); g.cubo(e, (p[0], q[1] - .6, p[2] - 6 * k), (0, 5 * k, 6.4 * k), 'hid_crista', rot=(200, 0, 0), piv=(p[0], q[1] + 1.8, p[2] - 3 * k)); an[e] = {"rotation": [f"{onda(56 + h * 5, f0 - i * 34, 5 + i * .5)}+{bate}*{(26, 12, 4, -8, -12, -12, -10)[i]}", f"{onda(43 + h * 4, f0 * 1.4 - i * 30, 6 + i * .7)}{f'-{bate}*{r3(gy * .13)}' if gy else ''}", 0]}; p = (p[0], p[1], p[2] - 6.2 * k); ant = e
        c = g.osso(f'cab{h}', ant, p, (12, 0, 0)); an[c] = {"rotation": [f"{onda(61, f0, 8)}-{bate}*18", onda(47, f0 + 50, 12), onda(37, f0, 6)]}; x, y, z = p; q3 = lambda a, b_, d: (x + a * k, y + b_ * k, z + d * k); R = lambda b_, d, rx, ry, tt=t: (y + b_ * k, z + d * k, rx * k, ry * k, tt, x)
        loft(g, c, [R(0, 1.4, 3.4, 3.4), R(1, -2.6, 5, 4.4), R(1, -6.6, 4.6, 3.6), R(.3, -11, 3.2, 2.6), R(-.1, -14.4, 2.5, 2), R(-.4, -16, 1, .9)], 12); m = g.osso(f'boca{h}', c, q3(0, -1.6, -2)); loft(g, m, [R(-3, -1, 4, 1.8, v), R(-3.4, -7, 3.4, 1.6, v), R(-3, -14, 2, 1, v)], 10); g.cubo(m, (x - 2.4 * k, y - 2.1 * k, z - 13 * k), (4.8 * k, .3, 11 * k), 'abi_boca'); an[m] = {"rotation": [f"6+{onda(66, f0, 5)}+{RUGE}*38+{bate}*42", 0, 0]}
        for s in (-1, 1):
            g.centro(c, q3(s * 4, 2.4, -6), (1.4 * k, 1.5 * k, 2.4 * k), 'luz_acido', rot=(0, s * 10, s * 16)); curva(g, c, [q3(s * 2.8, 4, -1.4), q3(s * 4.6, 7.4, 2.4), q3(s * 5, 9, 7), q3(s * 4, 12.4, 10)], 1.25 * k, .08, 'hid_osso', 7); curva(g, c, [q3(s * 4.2, .6, 0), q3(s * 7, 1.6, 3), q3(s * 8, 3.6, 6)], .9 * k, .06, 'hid_osso', 6)
            for d, hh in ((-14, 4), (-11.6, 2), (-9.4, 2.6), (-7, 1.8)): g.cano(c, q3(s * 2.2, -.8, d), q3(s * 2.2, -.8 - hh, d), .55 * k, .05, 'dente', 5); g.cano(m, q3(s * 1.8, -2.4, d + 1), q3(s * 1.8, -2.4 + hh * .6, d + 1), .46 * k, .05, 'dente', 5)
        ant2 = m; pp = q3(0, -1.8, -12)
        for i in range(3): l = g.osso(f'ling{h}_{i}', ant2, pp); g.cubo(l, (pp[0] - .5 * k, pp[1], pp[2] - 4 * k), (1 * k, .2, 4 * k), 'luz_acido'); an[l] = {"rotation": [onda(320, f0 - i * 60, 16), onda(260, f0 - i * 50, 12), 0]}; pp = (pp[0], pp[1], pp[2] - 3.8 * k); ant2 = l
    ant = o; z = 14.
    for k in range(12): e = g.osso(f'cauda{k}', ant, (0, Y + 2, z), (-5 if k < 3 else 2.4, 0, 0)); r0, r1 = 7.6 * (1 - k / 12) ** .9 + .5, 7.6 * (1 - (k + 1) / 12) ** .9 + .5; g.cano(e, (0, Y + 2, z), (0, Y + 2, z + 6), r0, r1, t, 11, barriga=v); corno(g, e, (0, Y + 2 + r0 * .8, z + 2), [(0, 2.8, 1.4), (0, 2.4, 2.4)], 1.1, 'hid_osso', 5); an[e] = {"rotation": [onda(58, -k * 30, 2.4), f"{onda(52, -k * 32, 5 + k * .5)}+{S}*{r3(1.4 * k)}", 0]}; z += 5.7; ant = e
    for s in (-1, 0, 1): corno(g, ant, (s, Y + 2, z), [(s * 3, 1.4, 4), (s * 2, 2, 5)], 1.4, 'hid_osso', 6)
    for i in range(9): p = (0, Y + 13.4 - abs(i - 3) * .5, -9 + i * 2.8); q = g.osso(f'crista{i}', o, p); g.cubo(q, (0, p[1] - 1, p[2]), (0, 13 - abs(i - 3), 6), 'hid_crista', rot=(200, 0, 0), piv=(0, p[1] + 5, p[2] + 2)); an[q] = {"rotation": [onda(74, i * 40, 5), 0, onda(60, i * 50, 5)]}
    for i in range(8): a = i * 137; p = (sen(a) * 11.6, Y + 5 + cos(a) * 4, -6 + i * 2.8); q = g.osso(f'bolha{i}', o, p); bola(g, q, p, (1.9, 1.7, 1.9), 'luz_acido', 7); an[q] = {"scale": f"0.9+{onda(110 + i * 13, i * 60, .3)}"}
# ---------- quem e quem: nome, modelo, escala, trocas ----------
_T = lambda c, *t: {**{f'rabo_{c}{i}': t[min(i, len(t) - 1)] for i in range(4)}, f'mecha_{c}': t[-1], f'mechap_{c}': t[-1]}
COLOSSOS = dict(
    sangue=('O Rei Carmesim', sangue, 3.7, {'rabo_c0': 'sangue', 'rabo_c1': 'sangue2', 'rabo_c2': 'sangue3', 'rabo_c3': 'sangue3', 'mecha_c': 'mecha_sangue', 'mechap_c': 'mecha_sangue'}),
    mutante=('Espécime Zero', mutante, 3.8, {'rabo_c0': 'mut_carne', 'rabo_c1': 'mut_pele', 'rabo_c2': 'mut_carne', 'rabo_c3': 'mut_pele2', 'mecha_c': 'mecha_mut', 'mechap_c': 'mecha_mut'}),
    serafim=('O Serafim de Mil Olhos', serafim, 2.7, {}), wendigo=('Wendigo, a Fome Branca', wendigo, 3.9, {}),
    abissal=('O Leviatã Abissal', abissal, 2.7, {'rabo_b0': 'abi_pele', 'rabo_b1': 'abi_pele2', 'rabo_b2': 'abi_ventre', 'rabo_b3': 'luz_abi', 'mecha_b': 'abi_nad', 'mechap_b': 'abi_nad'}),
    boneco=('A Marionete Sem Dono', boneco, 3.5, {}), mariposa=('A Mariposa da Morte', mariposa, 3.1, {}), ceifador=('O Ceifador das Horas', ceifador, 4.2, {}), eclipse=('Eclipse, o Devorador de Sóis', eclipse, 3.9, {}), hidra=('A Hidra de Cinco Vontades', hidra, 3.1, {}))
def colosso(k, pos): _, f, _, t = COLOSSOS[k]; g, an = C.deus(k, pos, f, 60, 50, 14, t); return g, D.troca_soco(an)
