"""As armas do v1.7: a Lamina Inversa (com corrente e o verme que guarda o arsenal), as Adagas Gemeas, o Martelo Colosso, a Foice da Lua e o Cajado das Estrelas.
Cada uma: modelo na mao, copia que voa, jeito proprio de ficar parado, andar e correr, e combos so dela."""
import math
from geo import *
from animacoes import laco, T as TT, L as LL, M as MM
import luta
L = 'q.life_time'
S_ = lambda vel, f=0, a=1: f"math.sin({L}*{r3(vel)}+{r3(f)})*{r3(a)}"
NOMES = dict(lamina_inversa=('Lâmina Inversa do Céu', 26), adagas_gemeas=('Adagas Gêmeas', 14), martelo_colosso=('Martelo Colosso', 40), foice_lua=('Foice da Lua', 28), cajado_estrelas=('Cajado das Estrelas', 20))
# ---------- pecas ----------
def bola(g, o, c, r, t, n=12, m=8):
    """esfera feita de aneis"""
    R = r if isinstance(r, (tuple, list)) else (r,) * 3
    for i in range(m):
        a0, a1 = -math.pi / 2 + i * math.pi / m, -math.pi / 2 + (i + 1) * math.pi / m
        g.cano(o, (c[0], c[1] + math.sin(a0) * R[1], c[2]), (c[0], c[1] + math.sin(a1) * R[1], c[2]), max(.01, math.cos(a0) * R[0]), max(.01, math.cos(a1) * R[0]), t, n, v0=i / m, v1=(i + 1) / m)
def aro(g, o, c, r, e, t, n=14, eixo='y', de=0, ate=360):
    P = lambda a: {'y': (c[0] + math.cos(a) * r, c[1], c[2] + math.sin(a) * r), 'x': (c[0], c[1] + math.cos(a) * r, c[2] + math.sin(a) * r), 'z': (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, c[2])}[eixo]
    for i in range(n): a, b = (math.radians(de + (ate - de) * k / n) for k in (i, i + 1)); g.cano(o, P(a), P(b), e, e, t, 5)
def folha(g, o, E, t, luz=None):
    """lamina de verdade ao longo de um caminho. E: [(ponto, direcao do fio (y,z), costas, fio, grossura)]"""
    X, Y = g.pos[t]; Q, U = g.canos.setdefault(o, ([], [])); V = []
    for (x, y, z), (fy, fz), b, e, h in E: P = lambda dx, d: (x + dx, y + fy * d, z + fz * d); V.append((P(0, -b), P(-h / 2, -b + (b + e) * .34), P(0, e), P(h / 2, -b + (b + e) * .34)))
    for i in range(len(V) - 1):
        A, B = V[i], V[i + 1]; v0 = Y + 31 - (i % 4) * 7.5; v1 = v0 - 7.5
        for (a, b), (x0, x1) in (((0, 1), (X + 1, X + 11)), ((1, 2), (X + 11, X + 31)), ((2, 3), (X + 31, X + 11)), ((3, 0), (X + 11, X + 1))): Q.append([A[a], A[b], B[b], B[a]]); U.append([(x0, v0), (x1, v0), (x1, v1), (x0, v1)])
    if luz:
        for i in range(len(E) - 1):
            (p, f, b, e, h), (p2, f2, b2, e2, h2) = E[i], E[i + 1]; k = lambda q, d, w: (q[0], q[1] + d[0] * w, q[2] + d[1] * w); g.cano(o, k(p, f, e), k(p2, f2, e2), .11, .11, luz, 4)
def cabo(g, o, c, y0, y1, r, t, fio=None, n=7, voltas=6):
    x, y, z = c; g.cano(o, (x, y + y0, z), (x, y + y1, z), r, r, t, n)
    if fio:
        for i in range(voltas): h = y0 + (y1 - y0) * (i + .5) / voltas; g.centro(o, (x, y + h, z), (r * 2.25, .34, r * 2.25), fio, rot=(16 if i % 2 else -16, 0, 0))
def corrente(g, o, pts, t='corrente', r=.55, e=.17):
    """elos deitados e em pe, um sim um nao"""
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; m = [(a[k] + b[k]) / 2 for k in range(3)]; d = [b[k] - a[k] for k in range(3)]; Ld = math.sqrt(sum(v * v for v in d)) or .01
        rot = (-math.degrees(math.asin(d[2] / Ld)), 90 if i % 2 else 0, math.degrees(math.atan2(d[0], d[1])))
        for s in (-1, 1): g.cubo(o, (m[0] + s * r * .62 - e, m[1] - Ld * .62, m[2] - e), (e * 2, Ld * 1.24, e * 2), t, rot=rot, piv=m)
        for s in (-1, 1): g.cubo(o, (m[0] - r * .62 - e, m[1] + s * Ld * .55 - e, m[2] - e), (r * 1.24 + e * 2, e * 2, e * 2), t, rot=rot, piv=m)
# ---------- os modelos. c: onde a mao segura ----------
def inversa(g, an, o, c, k=1):
    x, y, z = c; cabo(g, o, c, -3.4, 2.4, .62, 'couro_roxo', 'fita_osso', 8, 7); g.fecha(o, (x, y - 3.4, z), (0, -1, 0), .8, 'aco_frio', 7); aro(g, o, (x, y - 4.9, z), 1, .22, 'aco_frio', 9, 'x')
    g.centro(o, (x, y + 2.7, z + .3), (1.5, .8, 3.4), 'aco_escuro'); g.centro(o, (x, y + 3.2, z + .2), (1.1, .5, 2.7), 'aco_frio'); [g.centro(o, (x + s * .78, y + 2.7, z + .2), (.1, .9, .9), 'luz_inversa', rot=(45, 0, 0)) for s in (-1, 1)]
    # folha principal: reta, dois fios, a ponta em bico; o gancho de lado e o que prende a arma do outro
    folha(g, o, [((x, y + h, z - .3 + d), (0, 1), b, e, w) for h, b, e, w, d in ((3.3, 1, 1.05, .6, 0), (7, .95, 1.1, .56, 0), (12, .9, 1.05, .5, .05), (17, .85, 1, .44, .1), (20.5, .8, .95, .38, .1), (22.6, .5, .62, .3, .1), (24.6, .02, .04, .05, .1))], 'aco_frio', None)
    [g.cubo(o, (x + s * .27 - .03, y + 4.4, z - .42), (.06, 13.5, .3), 'luz_inversa') for s in (-1, 1)]
    folha(g, o, [((x, y + h, z + d), f, b, e, w) for h, d, f, b, e, w in ((3.6, 1.1, (.6, .8), .7, .4, .5), (5, 2.6, (.6, .8), .6, .5, .46), (6.6, 3.4, (.2, 1), .55, .55, .42), (9.6, 3.5, (0, 1), .5, .5, .36), (12.4, 3.2, (0, 1), .3, .3, .26), (14, 2.9, (0, 1), .02, .03, .05))], 'aco_escuro')
    # borla de penas claras no punho
    for i in range(3):
        q = g.osso(f'borla{i}', o if i == 0 else f'borla{i - 1}', (x, y - 5.6 - i * 2.1, z)); g.centro(q, (x, y - 6.6 - i * 2.1, z), (1.5 - i * .1, 2.3, .16), 'mecha_boneca' if i == 2 else 'fita_osso'); an[q] = {"rotation": [f"{S_(130, -i * 40, 8)}+v.nj_g2*{14 + i * 6}", 0, S_(95, -i * 50, 9)]}
def corpo_inversa(g, an):
    """a corrente que da a volta no braco e no peito, e o verme do arsenal enrolado no ombro"""
    b = g.osso('bainha', 'body', (0, 24, 0)); br = g.osso('bainha2', 'rightArm', (-5, 22, 0)); P = []
    for i in range(15): a = i * 1.25; P.append((-6 + math.cos(a) * 2.55, 13.4 + i * .42, math.sin(a) * 2.55))
    corrente(g, br, P, r=.42, e=.13); diag = [(-4.4 + i * .98, 14.2 + i * .98, -2.75 - (.35 if 2 < i < 8 else 0)) for i in range(10)]; corrente(g, b, diag, r=.5, e=.15); corrente(g, b, [(p[0], p[1], 2.75) for p in diag], r=.5, e=.15)
    # o verme: rabo no quadril, sobe pelas costas, passa por cima do ombro; o pescoco e livre
    C = [(-3.8, 11.6, 2.9), (-4.6, 13.6, 3.5), (-3.2, 15.8, 3.9), (-.8, 17.8, 4.1), (1.6, 19.8, 4.1), (3.8, 21.8, 3.7), (5.4, 23.8, 2.5), (6.4, 25.3, .6), (6.7, 25.4, -1.6)]
    for i in range(len(C) - 1):
        q = g.osso(f'verme{i}', b, C[i]); r0, r1 = (.45 + i * .2, .45 + (i + 1) * .2); r0, r1 = min(r0, 1.75), min(r1, 1.75); g.cano(q, C[i], C[i + 1], r0, r1, 'verme', 9, barriga='verme2'); g.fecha(q, C[i + 1], [C[i + 1][k] - C[i][k] for k in range(3)], r1 * .98, 'verme', 8)
        an[q] = {"scale": [f"1+{S_(150, -i * 46, .07)}", f"1+{S_(150, -i * 46, .07)}", f"1+{S_(150, -i * 46, .07)}"], "rotation": [0, S_(70, -i * 30, 2), S_(150, -i * 46, 1.6)]}
    pai, q = b, C[-1]
    for i, d in enumerate(((.5, 1.3, -1.7), (.1, 1.4, -1.6))): n = g.osso(f'vermen{i}', pai, q); e = tuple(q[k] + d[k] for k in range(3)); g.cano(n, q, e, 1.7 - i * .15, 1.55 - i * .1, 'verme', 9, barriga='verme2'); an[n] = {"rotation": [S_(66, -i * 40, 9), S_(47, -i * 35, 15), S_(58, i * 30, 8)]}; pai, q = n, e
    h = g.osso('vermec', pai, q); an[h] = {"rotation": [S_(53, 20, 9), S_(39, 60, 18), S_(71, 0, 10)]}; x, y, z = q; g.cano(h, (x, y - .2, z + .4), (x, y + .3, z - 1.6), 1.6, 2, 'verme', 10, barriga='verme2'); g.cano(h, (x, y + .3, z - 1.6), (x, y + .5, z - 3.4), 2, 1.3, 'verme', 10); g.fecha(h, (x, y + .5, z - 3.4), (0, 0, -1), 1.3, 'verme', 9)
    j = g.osso('vermeb', h, (x, y - .3, z - .6)); g.cano(j, (x, y - .8, z - .6), (x, y - 1, z - 3.3), 1.35, .9, 'verme2', 8, ey=.55); an[j] = {"rotation": [f"10+math.max(0,{S_(43, 0)}-0.3)*34+v.nj_s*30", 0, 0]}
    for s in (-1, 1): [g.cubo(h, (x + s * (.3 + w * .55) - .12, y - .7, z - 3.9 + w * .45), (.24, .8, .24), 'dente') for w in range(2)]; g.centro(h, (x + s * 1.35, y + 1.3, z - 2.2), (.9, .9, .9), 'luz_inversa', rot=(0, 45, 20)); g.centro(h, (x + s * 1.55, y + 1.35, z - 2.55), (.34, .5, .34), 'casco_escuro')
def adaga(g, an, o, c, lado, cor='luz_gemea'):
    """fio curvo para a frente, miolo de cristal aceso, argola no fim"""
    x, y, z = c; cabo(g, o, c, -2.2, 2.2, .52, 'couro_noite', 'fita_gemea', 7, 6); aro(g, o, (x, y - 3.2, z), .95, .2, 'aco_lua', 9, 'x'); g.centro(o, (x, y + 2.5, z), (1, .6, 2.6), 'aco_lua', rot=(8, 0, 0)); [g.haste(o, (x, y + 2.5, z + s * 1.2), (x, y + 3.4 + (s > 0), z + s * 2.3), .42, 'aco_lua') for s in (-1, 1)]
    E = []
    for i in range(9): u = i / 8; a = u * 1.05; R = 15; p = (x, y + 2.7 + math.sin(a) * R, z + .2 + (math.cos(a) - 1) * R * .9); f = (-math.sin(a) * -.8, -math.cos(a)); w = (1 - u ** 2.4); E.append((p, (f[0], f[1]), .55 * w + .02, 1.25 * w + .02, .5 * (1 - u * .7)))
    folha(g, o, E, 'aco_lua', cor); [g.cano(o, (E[i][0][0], E[i][0][1], E[i][0][2]), (E[i + 1][0][0], E[i + 1][0][1], E[i + 1][0][2]), .33 * (1 - i / 8), .33 * (1 - (i + 1) / 8), cor, 5) for i in range(1, 6)]
    for i in range(3): q = g.osso(f'tira{lado}{i}', o if i == 0 else f'tira{lado}{i - 1}', (x, y - 4 - i * 1.8, z)); g.centro(q, (x, y - 4.9 - i * 1.8, z), (.8 - i * .12, 2, .1), 'fita_gemea'); an[q] = {"rotation": [f"{S_(150, -i * 44, 10)}+v.nj_g2*{16 + i * 8}", 0, S_(110, -i * 40, 9)]}
def martelo(g, an, o, c):
    x, y, z = c; cabo(g, o, c, -13, 17, .78, 'madeira_velha', None, 8); [g.centro(o, (x, y + h, z), (2.1, 1, 2.1), 'ferro_ouro') for h in (-12.6, -5, 4.6, 12)]; [cabo(g, o, (x, y + h, z), -2.6, 2.6, .92, 'couro_rubro', 'fita_osso', 8, 5) for h in (0, -8.6)]; g.cano(o, (x, y - 13, z), (x, y - 16, z), 1.2, .05, 'ferro_ouro', 6)
    h = y + 21.5; n = 8      # a cabeca: bloco de pedra viva com nucleo aceso, cintas de ouro e a face batida
    for z0, z1, r0, r1, t in ((-5.4, 5.4, 4.6, 4.6, 'pedra_colosso'), (-6.6, -5.4, 5.4, 5.4, 'ferro_ouro'), (5.4, 6.6, 5.4, 5.4, 'ferro_ouro'), (-9.4, -6.6, 4.9, 5.3, 'pedra_colosso'), (6.6, 9.4, 5.3, 4.9, 'pedra_colosso'), (-10, -9.4, 4.2, 4.9, 'aco_escuro'), (9.4, 10, 4.9, 4.2, 'aco_escuro')): g.cano(o, (x, h, z + z0), (x, h, z + z1), r0, r1, t, n)
    for s in (-1, 1): g.cano(o, (x, h, z + s * 10), (x, h, z + s * 10.05), 4.2, .01, 'brasa_colosso', n); g.centro(o, (x + s * 4.35, h, z), (.5, 4.6, 4.6), 'runa_colosso'); aro(g, o, (x + s * 4.5, h, z), 3, .3, 'ferro_ouro', 12, 'x')
    for i in range(6): a = i * math.tau / 6 + .5; q = g.osso(f'brasa{i}', o, (x, h, z)); g.centro(q, (x + math.cos(a) * 7, h + math.sin(a) * 7, z + (i % 3 - 1) * 4), (.9 + i % 2 * .5,) * 3, 'pedra_colosso' if i % 2 else 'brasa_colosso', rot=(i * 40, i * 70, 0)); an[q] = {"rotation": [S_(60, i * 60, 8), 0, f"{L}*{36 if i % 2 else -28}"]}
    g.cano(o, (x, y + 16.4, z), (x, h - 4.2, z), 1.5, 2.2, 'ferro_ouro', 8); g.cano(o, (x, h + 4.4, z), (x, h + 7.6, z), 1.7, .05, 'ferro_ouro', 6)
def foice(g, an, o, c, pano=True):
    x, y, z = c; P = [(x, y - 15 + i * 5.2, z + math.sin(i * .62) * .9) for i in range(8)]; [g.cano(o, P[i], P[i + 1], .62, .62, 'madeira_noite', 7) for i in range(7)]; [cabo(g, o, (x, y + h, z + d), -2.2, 2.2, .78, 'couro_noite', 'fita_lua', 7, 5) for h, d in ((0, .5), (-8, .7))]; t = P[-1]; g.cano(o, P[0], (x, y - 18.4, z), .9, .04, 'aco_lua', 6)
    g.centro(o, (x, t[1] - .4, t[2]), (1.9, 3.4, 2.2), 'ferro_lua'); E = []       # lua crescente que e a propria lamina
    for i in range(13): u = i / 12; a = math.radians(96 + u * 118); R = 15.5; p = (x, t[1] - 13.6 + math.sin(a) * R + 1.4, t[2] + 1.4 + math.cos(a) * R * 1.18); w = math.sin(min(1, u * 3.4) * math.pi / 2) * (1 - u ** 3.2); E.append((p, (-math.sin(a), -math.cos(a)), 1.3 * w + .05, 2.5 * w + .05, .62 * (1 - u * .5)))
    folha(g, o, E, 'aco_lua', 'luz_lua2'); [g.haste(o, (x, t[1] + .8, t[2] + 1), (x, t[1] + 3.6 + s, t[2] + 4.4 - s * 2.2), .7 - s * .2, 'aco_lua') for s in (0, 1)]
    r = g.osso('lua', o, (x, t[1] + 1, t[2])); aro(g, r, (x, t[1] + 1, t[2]), 3.1, .26, 'luz_lua2', 14, 'x', 0, 300); an[r] = {"rotation": [f"{L}*40", 0, 0]}
    if pano:
        for i in range(5): q = g.osso(f'pano{i}', o if i == 0 else f'pano{i - 1}', (x, t[1] - 2.4 - i * 2.4, t[2] + .9)); g.centro(q, (x, t[1] - 3.6 - i * 2.4, t[2] + 1), (2.6 - i * .32, 2.7, .12), 'trapo' if i == 4 else 'pano_lua'); an[q] = {"rotation": [f"{S_(120, -i * 42, 9 + i * 2)}+12+v.nj_g2*{10 + i * 5}", 0, S_(84, -i * 50, 7 + i)]}
def cajado(g, an, o, c):
    x, y, z = c
    for f in (0, 180):      # dois galhos de madeira estelar trancados
        P = [(x + math.cos(math.radians(i * 46 + f)) * .5, y - 17 + i * 2.55, z + math.sin(math.radians(i * 46 + f)) * .5) for i in range(15)]; [g.cano(o, P[i], P[i + 1], .5, .5, 'madeira_estrela', 6) for i in range(14)]
    for h in (-9, 0, 9.4): g.centro(o, (x, y + h, z), (2, .7, 2), 'ouro_anjo', rot=(0, 45, 0))
    cabo(g, o, (x, y + .2, z), -2.4, 2.4, .98, 'couro_noite', 'fita_estrela', 8, 5); g.cano(o, (x, y - 17, z), (x, y - 21, z), 1, .04, 'luz_estrela', 6); k = y + 26.5
    for s in range(4):      # quatro garras seguram a galaxia
        a = s * math.pi / 2 + .4; P = [(x + math.cos(a) * r, y + h, z + math.sin(a) * r) for r, h in ((.5, 18), (2.6, 19.8), (4.6, 23), (5, 27), (3.8, 31.4), (1.8, 34))]; [g.cano(o, P[i], P[i + 1], .62 - i * .1, .62 - (i + 1) * .1, 'ouro_anjo', 6) for i in range(5)]
    q = g.osso('galaxia', o, (x, k, z)); bola(g, q, (x, k, z), 3, 'cosmos_vivo', 14, 9); an[q] = {"rotation": [18, f"{L}*46", 12], "scale": f"1+{S_(120, 0, .05)}"}
    for i, (R, e, t, vel, inc) in enumerate(((4.4, .16, 'luz_estrela', 70, 24), (6.6, .13, 'ouro_anjo', -48, -18), (8.4, .1, 'luz_nebula', 34, 38))):
        r = g.osso(f'anel{i}i', o, (x, k, z), (inc, 0, inc * .6)); r = g.osso(f'anel{i}', r, (x, k, z)); aro(g, r, (x, k, z), R, e, t, 18, 'y'); an[r] = {"rotation": [0, f"{L}*{vel}", 0]}; n = g.osso(f'plan{i}', r, (x + R, k, z)); bola(g, n, (x + R, k, z), (.95, 1.25, .8)[i], ('planeta_fogo', 'planeta_mar', 'planeta_gelo')[i], 9, 6); an[n] = {"rotation": [0, f"{L}*{vel * -2}", 0]}
        if i == 1: aro(g, n, (x + R, k, z), 2, .12, 'luz_estrela', 12, 'y')
    for i in range(7): a = i * 2.4; n = g.osso(f'est{i}', o, (x, k, z)); g.centro(n, (x + math.cos(a) * (5 + i * .7), k + (i % 4 - 1.5) * 2.2, z + math.sin(a) * (5 + i * .7)), (.42,) * 3, 'luz_estrela', rot=(45, 45, 0)); an[n] = {"rotation": [0, f"{L}*{(24, -32, 40)[i % 3]}", 0], "scale": f"1+{S_(260, i * 70, .5)}"}
def mao(n, pos):
    """a arma na mao direita (e o que mais ela poe no corpo)"""
    g = Geo(n, pos, 6, 6, 1); an = {}; o = de_mao(g); c = (-6, 13, 0)
    if n == 'lamina_inversa': inversa(g, an, o, c); corpo_inversa(g, an)
    if n == 'adagas_gemeas':
        adaga(g, an, o, c, 'd'); g.osso('leftArm', 'body', (5, 22, 0)); q = g.osso('bainha', 'leftArm', (6, 13, 0)); q = g.osso('gira_e', q, (6, 13, 0), (72, 0, 0)); q = g.osso('pose_e', q, (6, 13, 0)); adaga(g, an, q, (6, 13, 0), 'e', 'luz_gemea2'); an['gira_e'] = {"rotation": ["v.nj_ge", 0, 0]}
        b = g.osso('bainha2', 'body', (0, 24, 0)); [(g.cano(b, (s * 3.4, 12.4, 2.9), (-s * 1.6, 17.6, 3.2), .95, .6, 'couro_noite', 7), g.cano(b, (s * 3.7, 12.1, 2.9), (s * 3.3, 12.6, 2.9), 1.1, 1.1, 'aco_lua', 7)) for s in (-1, 1)]
    if n == 'martelo_colosso': martelo(g, an, o, c)
    if n == 'foice_lua': foice(g, an, o, c)
    if n == 'cajado_estrelas': cajado(g, an, o, c)
    return g, an
# o quanto a peca pendurada fica para tras: anda, corre, bate (contas feitas a cada quadro na peca vestida)
PRE = ["v.nj_mv = c.owning_entity->q.modified_move_speed;", "v.nj_s = c.owning_entity->v.attack_time;", "v.nj_s = math.sin((v.nj_s ?? 0) * 180);", "v.nj_q = math.clamp((v.nj_mv ?? 0) * 1.4 + v.nj_s, 0, 1.6);", "v.nj_g2 = (v.nj_g2 ?? 0) + (v.nj_q - (v.nj_g2 ?? 0)) * math.min(1, q.delta_time * 9);", "v.nj_ge = v.nj_s * -40;"]
# ---------- as que voam ----------
def solta(n, pos, f, larg, vira, centro=(0, 0, 0), deita=(0, 0, 0)):
    g = Geo(n, pos, larg, larg, 0); an = {}; g.osso('raiz'); o = g.osso('gira', 'raiz', centro); an[o] = {"rotation": vira}; q = g.osso('deita', o, centro, deita); f(g, an, q); return g, an
NEL = 40
def corrente_longa(pos):
    """corrente presa na mao: a propriedade tam diz quantos blocos ela tem; a lamina vai na ponta. Ondula inteira"""
    g = Geo('corrente_longa', pos, 60, 30, 0); an = {}; g.osso('raiz')
    for i in range(NEL):
        o = g.osso(f'elo{i}', 'raiz', (0, 0, -i * 16)); corrente(g, o, [(0, 0, -i * 16 - k * 4) for k in range(5)], r=1.5, e=.42); w = f"math.sin({L}*900-{i * 46})"; an[o] = {"scale": f"q.property('njsakura:tam')>{i}?1:0", "position": [f"{w}*{r3(min(6, i * .9))}*math.max(0,1-{L}*1.6)", f"math.cos({L}*760-{i * 40})*{r3(min(5, i * .8))}*math.max(0,1-{L}*1.6)", 0]}
    p = g.osso('ponta', 'raiz', (0, 0, 0)); an[p] = {"position": [0, 0, "-q.property('njsakura:tam')*16"], "rotation": [0, 0, f"{L}*720"], "scale": 1.7}; q = g.osso('deita', p, (0, 0, 0), (90, 0, 0)); inversa(g, an, q, (0, 5, 0)); return g, an
def tres_bastoes(pos):
    """o bastao de tres partes: tres varas vermelhas ligadas por corrente, cada uma chicoteia um pouco depois"""
    g = Geo('tres_bastoes', pos, 14, 10, 1); an = {}; pai = g.osso('raiz')
    for i in range(3):
        z = -i * 19; o = g.osso(f'b{i}', pai, (0, 0, z)); g.cano(o, (0, 0, z - 2), (0, 0, z - 16), 1.1, 1.1, 'laca_rubra', 8); [g.cano(o, (0, 0, z - a), (0, 0, z - b), 1.35, 1.35, 'ferro_ouro', 8) for a, b in ((2, 3.4), (8.4, 9.6), (14.6, 16))]; corrente(g, o, [(0, 0, z - 16 - k * 1.6) for k in range(3)] if i < 2 else [], r=.8, e=.24); pai = o
        an[o] = {"rotation": [f"math.sin({L}*620-{i * 70})*{12 + i * 20}", f"{L}*{-900 if i == 0 else 0}+math.sin({L}*540-{i * 60})*{0 if i == 0 else 34}", 0]}
    return g, an
def visuais(pos):
    O = (0, 0, 0); E = [solta('arma_inversa', pos, lambda g, a, o: inversa(g, a, o, (0, -8, 0)), 5, [0, 0, f"{L}*900"], deita=(90, 0, 0)), solta('arma_adaga', pos, lambda g, a, o: adaga(g, a, o, (0, -4, 0), 'd'), 5, [f"{L}*-1500", 0, 0]), solta('arma_adaga2', pos, lambda g, a, o: adaga(g, a, o, (0, -4, 0), 'd', 'luz_gemea2'), 5, [f"{L}*-1500", 0, 0]),
        solta('arma_martelo', pos, lambda g, a, o: martelo(g, a, o, (0, -14, 0)), 8, [f"q.property('njsakura:modo')==1?0:{L}*-1000", 0, 0]), solta('arma_foice', pos, lambda g, a, o: foice(g, a, o, (0, -6, 0), False), 9, [0, f"{L}*-1300", 0], deita=(0, 0, 90)), corrente_longa(pos), tres_bastoes(pos)]
    return {g.nome: (g, a) for g, a in E}
MIRA = {'arma_inversa', 'corrente_longa'}
def texturas(P, U):
    mar, luz, pel, ner, lava, cos = (U[k] for k in ('marmore', 'luz', 'pelagem', 'rachado', 'lava', 'cosmos')); from arte import base
    P('aco_frio', mar('#dfe6f2', '#8a94ac', 1401)); P('aco_escuro', mar('#3a3d4c', '#12131c', 1402)); P('couro_roxo', pel('#4a2a72', '#1e0f36', 1403)); P('fita_osso', mar('#efe6d2', '#b8a888', 1404)); P('luz_inversa', luz('#b45cff', '#ffffff')); P('corrente', mar('#9aa2b8', '#4a5068', 1405)); P('verme', ner('#6a4a96', '#2a1846', 1406, 7)); P('verme2', mar('#e0b8d8', '#a8709c', 1407))
    P('aco_lua', mar('#eef4ff', '#93a6d8', 1411)); P('couro_noite', pel('#262038', '#0e0a18', 1412)); P('fita_gemea', mar('#ff8cc4', '#c23a86', 1413)); P('luz_gemea', luz('#ff5ab0', '#ffffff')); P('luz_gemea2', luz('#49e0ff', '#ffffff'))
    P('madeira_velha', pel('#6a4528', '#3a2412', 1421)); P('ferro_ouro', mar('#e8b64a', '#8a5a14', 1422)); P('couro_rubro', pel('#8a1c1c', '#3e0a0a', 1423)); P('pedra_colosso', lava('#3a3640', '#ff7a1c', 1424)); P('brasa_colosso', luz('#ff7a1c', '#fff0b0', 40)); P('runa_colosso', lava('#5a2a0c', '#ffc040', 1425)); P('laca_rubra', mar('#c81c24', '#6e0a12', 1426))
    P('madeira_noite', pel('#2e2a4a', '#14122a', 1431)); P('fita_lua', mar('#cfd8ff', '#8a94d0', 1432)); P('ferro_lua', mar('#8fa0dc', '#3a4684', 1433)); P('luz_lua2', luz('#bcd0ff', '#ffffff', 50)); P('pano_lua', mar('#3a3a78', '#1c1c44', 1434))
    P('madeira_estrela', cos(1441)); P('fita_estrela', mar('#ffd98a', '#b8862c', 1442)); P('luz_estrela', luz('#fff2b8', '#ffffff', 30)); P('luz_nebula', luz('#ff7af0', '#ffffff', 40)); P('cosmos_vivo', cos(1443)); P('planeta_fogo', lava('#7a1c0c', '#ffb03a', 1444)); P('planeta_mar', mar('#2a7ad8', '#4ac07a', 1445)); P('planeta_gelo', mar('#c8f0ff', '#7aa8e8', 1446))
# ---------- os golpes ----------
Q = luta.poses
GOLPES = {   # adagas: duas maos, baixo e rapido
 'g_corte2': (Q(body=(10, 40, 0), head=(-8, -36, 0), rightArm=(-70, 64, 0), leftArm=(-120, -40, 0), rightLeg=(-30, 0, 4), leftLeg=(28, 0, -4), rightItem=(0, 30, 0)), Q(body=(18, -44, 0), head=(-12, 40, 0), rightArm=(-86, -58, 0), leftArm=(-40, -66, 0), rightLeg=(28, 0, 4), leftLeg=(-36, 0, -4), rightItem=(0, -30, 0))),
 'g_corte3': (Q(body=(14, -44, 0), head=(-10, 40, 0), rightArm=(-120, 40, 0), leftArm=(-70, -64, 0), rightLeg=(28, 0, 4), leftLeg=(-30, 0, -4)), Q(body=(18, 44, 0), head=(-12, -40, 0), rightArm=(-40, 66, 0), leftArm=(-86, 58, 0), rightLeg=(-36, 0, 4), leftLeg=(28, 0, -4))),
 'g_tesoura2': ({'root@': (0, -3, 0), **Q(body=(-4, 0, 0), rightArm=(-130, 70, 0), leftArm=(-130, -70, 0), rightLeg=(-40, 0, 8), leftLeg=(30, 0, -8))}, {'root@': (0, -3.6, -5), **Q(body=(34, 0, 0), head=(-26, 0, 0), rightArm=(-74, -62, 0), leftArm=(-74, 62, 0), rightLeg=(-62, 0, 8), leftLeg=(46, 0, -8))}),
 'g_piao': ({'root': (0, -40, 0), 'root@': (0, -3, 0), **Q(body=(18, 0, 0), rightArm=(-60, 0, 30), leftArm=(-60, 0, -30), rightLeg=(-40, 0, 8), leftLeg=(20, 0, -8))}, {'root': (0, 330, 0), 'root@': (0, -1, 0), **Q(body=(10, 0, 0), rightArm=(-90, 0, 84), leftArm=(-90, 0, -84), rightLeg=(-30, 0, 14), leftLeg=(24, 0, -14))}),
 'g_salta2': ({'root': (0, 0, 0), 'root@': (0, -2, 0), **Q(body=(30, 0, 0), rightArm=(30, 0, 30), leftArm=(30, 0, -30), rightLeg=(-50, 0, 0), leftLeg=(-40, 0, 0))}, {'root': (360, 0, 0), 'root@': (0, 6, -4), **Q(body=(30, 0, 0), head=(-20, 0, 0), rightArm=(-160, -20, 0), leftArm=(-160, 20, 0), rightLeg=(-60, 0, 6), leftLeg=(20, 0, -6))}),
 'g_fura2': (Q(body=(4, 40, 0), rightArm=(20, 40, 0), leftArm=(-90, 0, 0), rightLeg=(16, 0, 0), leftLeg=(-30, 0, 0)), {'root@': (0, -2, -5), **Q(body=(20, -20, 0), head=(-14, 18, 0), rightArm=(-92, -20, 0), leftArm=(-92, 20, 0), rightLeg=(-56, 0, 0), leftLeg=(46, 0, 0))}),
 # martelo: o corpo inteiro puxa o peso
 'g_marreta': ({'root@': (0, 3, 2), **Q(body=(-36, 16, 0), head=(20, -14, 0), rightArm=(-206, 6, 0), leftArm=(-196, 40, 0), rightLeg=(20, 0, 8), leftLeg=(-30, 0, -8), rightItem=(-40, 0, 0))}, {'root@': (0, -6.6, -5), **Q(body=(60, -10, 0), head=(-46, 10, 0), rightArm=(-24, -20, 0), leftArm=(-24, 22, 0), rightLeg=(-80, 0, 10), leftLeg=(46, 0, -10), rightItem=(30, 0, 0))}),
 'g_varre': (Q(body=(12, 80, 0), head=(-6, -72, 0), rightArm=(-66, 70, 0), leftArm=(-90, 40, 0), rightLeg=(-34, 0, 10), leftLeg=(34, 0, -10), rightItem=(0, 44, 0)), {'root@': (0, -3, 0), **Q(body=(22, -84, 0), head=(-14, 76, 0), rightArm=(-78, -60, 0), leftArm=(-70, -30, 0), rightLeg=(36, 0, 10), leftLeg=(-44, 0, -10), rightItem=(0, -40, 0))}),
 'g_volante': ({'root': (0, 60, 0), 'root@': (0, -3, 0), **Q(body=(16, 0, 0), rightArm=(-80, 30, 0), leftArm=(-80, 10, 0), rightLeg=(-30, 0, 12), leftLeg=(30, 0, -12))}, {'root': (0, -330, 0), 'root@': (0, -2, 0), **Q(body=(-8, 0, 0), rightArm=(-92, -10, 0), leftArm=(-92, 20, 0), rightLeg=(-40, 0, 16), leftLeg=(30, 0, -16), rightItem=(0, 0, 0))}),
 'g_sobe_m': ({'root@': (0, -5, 0), **Q(body=(44, 30, 0), head=(-34, -24, 0), rightArm=(24, 20, 0), leftArm=(-10, 40, 0), rightLeg=(-60, 0, 8), leftLeg=(40, 0, -8), rightItem=(40, 0, 0))}, {'root@': (0, 5, 0), **Q(body=(-28, -20, 0), head=(14, 16, 0), rightArm=(-196, -10, 0), leftArm=(-180, 30, 0), rightLeg=(-20, 0, 6), leftLeg=(24, 0, -6), rightItem=(-40, 0, 0))}),
 # foice: arcos largos por tras do corpo
 'g_ceifa': (Q(body=(6, 76, 0), head=(-2, -68, 0), rightArm=(-90, 76, 20), leftArm=(-110, 40, 0), rightLeg=(-26, 0, 6), leftLeg=(28, 0, -6), rightItem=(0, 60, 0)), {'root@': (0, -4, 0), **Q(body=(30, -76, 0), head=(-20, 70, 0), rightArm=(-70, -70, 0), leftArm=(-60, -40, 0), rightLeg=(34, 0, 8), leftLeg=(-60, 0, -8), rightItem=(0, -60, 0))}),
 'g_puxa': ({'root@': (0, 0, -3), **Q(body=(30, -10, 0), head=(-22, 8, 0), rightArm=(-110, -10, 0), leftArm=(-100, 24, 0), rightLeg=(-50, 0, 4), leftLeg=(40, 0, -4), rightItem=(30, 0, 0))}, {'root@': (0, -1, 5), **Q(body=(-26, 30, 0), head=(12, -26, 0), rightArm=(-40, 50, 0), leftArm=(-50, 40, 0), rightLeg=(34, 0, 6), leftLeg=(-40, 0, -6), rightItem=(-50, 0, 0))}),
 'g_roda_f': ({'root': (0, 40, 0), 'root@': (0, 2, 0), **Q(body=(-6, 0, 0), rightArm=(-150, 30, 0), leftArm=(-130, 0, -20), rightLeg=(-30, 0, 8), leftLeg=(20, 0, -8))}, {'root': (0, -330, 0), 'root@': (0, 7, 0), **Q(body=(16, 0, 0), rightArm=(-80, 0, 60), leftArm=(-60, 0, -60), rightLeg=(-60, 0, 10), leftLeg=(30, 0, -20), rightItem=(0, 40, 0))}),
 # cajado: a mao roda a haste, a outra conjura
 'g_bate_c': (Q(body=(-10, 30, 0), head=(4, -26, 0), rightArm=(-160, 20, 0), leftArm=(-60, 0, -40), rightLeg=(20, 0, 4), leftLeg=(-20, 0, -4), rightItem=(-20, 0, 0)), Q(body=(20, -30, 0), head=(-14, 26, 0), rightArm=(-60, -30, 0), leftArm=(-90, 10, 0), rightLeg=(-36, 0, 4), leftLeg=(30, 0, -4), rightItem=(20, 0, 0))),
 'g_helice': (Q(body=(4, 20, 0), rightArm=(-90, 10, 0), leftArm=(-40, 0, -50), rightLeg=(-14, 0, 6), leftLeg=(14, 0, -6)), Q(body=(6, -16, 0), head=(-4, 14, 0), rightArm=(-96, -12, 0), leftArm=(-70, 0, -70), rightLeg=(-24, 0, 6), leftLeg=(22, 0, -6), rightItem=(0, 0, 0))),
 'g_lanca_c': (Q(body=(0, 50, 0), head=(0, -44, 0), rightArm=(-10, 40, 0), leftArm=(-96, 10, 0), rightLeg=(16, 0, 4), leftLeg=(-24, 0, -4), rightItem=(60, 0, 0)), {'root@': (0, -1, -4), **Q(body=(12, -40, 0), head=(-8, 36, 0), rightArm=(-94, -26, 0), leftArm=(20, 0, -50), rightLeg=(-50, 0, 4), leftLeg=(42, 0, -4), rightItem=(16, 0, 0))}),
}
luta.G.update(GOLPES); luta.TEMPO.update(bruto=(.26, .4, .8, 1.24), dupla=(.05, .13, .34, .62), gira2=(.07, .26, .46, .8))
luta.FEITIO.update(g_corte2=('dupla', 3.4, .7, 10), g_corte3=('dupla', 3.4, .7, -12), g_tesoura2=('leve', 3.8, 1.2, 45), g_piao=('gira2', 3.8, 1, 4), g_salta2=('salto', 4, 1.6, 86), g_fura2=('dupla', 4.2, .9, 90), g_marreta=('bruto', 5, 2.6, -88), g_varre=('pesado', 5.4, 1.9, 6), g_volante=('giro', 5.6, 1.8, 0), g_sobe_m=('pesado', 4.8, 1.9, 84), g_ceifa=('medio', 5.8, 1.5, 4), g_puxa=('medio', 6, 1.3, 88), g_roda_f=('giro', 5.6, 1.6, -10), g_bate_c=('leve', 4.4, .9, -40), g_helice=('roda', 4.6, .9, 88), g_lanca_c=('leve', 5.4, 1, 90))
# arma->(cor dos cortes, forca, [(combo, golpes, fecho)])
COMBOS = dict(
 lamina_inversa=('noite', 1.25, [('Matador de Feiticeiros', 'degola* cotovelo degola silencio', 'raio'), ('Sem Energia', 'fura* lamina_nua giro_baixo fura', 'corte'), ('Corrente Solta', 'yin* cruza* rodopio lunge', 'vortice'), ('Caçada', 'lunge degola* degola* saltada', 'cruz')]),
 adagas_gemeas=('borboleta', 1., [('Dança Gêmea', 'g_corte2 g_corte3 g_corte2 g_piao', 'enxame'), ('Tesoura de Lua', 'g_tesoura2 g_corte2 g_salta2', 'cruz'), ('Mil Picadas', 'g_fura2 g_fura2 g_corte3 g_fura2 g_tesoura2', 'raio'), ('Redemoinho', 'g_piao g_corte3 g_piao g_salta2', 'vortice')]),
 martelo_colosso=('fogo', 1.45, [('Quebra-Serra', 'g_varre g_marreta', 'pilar'), ('Terremoto', 'g_sobe_m g_marreta g_volante', 'onda'), ('Sino do Mundo', 'g_volante g_varre g_marreta', 'pilar')]),
 foice_lua=('lua', 1.25, [('Colheita', 'g_ceifa g_puxa g_ceifa', 'leque'), ('Lua Minguante', 'g_puxa g_roda_f g_ceifa', 'onda'), ('Dança do Ceifeiro', 'g_roda_f g_ceifa g_roda_f g_puxa', 'vortice')]),
 cajado_estrelas=('mare', 1.05, [('Constelação', 'g_bate_c g_helice g_lanca_c', 'raio'), ('Órbita', 'g_helice g_bate_c g_helice g_lanca_c', 'flor'), ('Cadente', 'g_lanca_c g_bate_c g_helice', 'trovao')]))
# parado, andando e correndo: a pose de cada braco e o quanto ele balanca
JEITO = dict(
 lamina_inversa=dict(d=(-34, -10, 10), e=(-8, 0, -8), corpo=(6, -16, 0), alto=-.8, corre=(34, 60, 20), corree=(50, 0, -14)),
 adagas_gemeas=dict(d=(-58, 10, 12), e=(-58, -10, -12), corpo=(16, 0, 0), alto=-1.6, corre=(66, 0, 24), corree=(66, 0, -24)),
 martelo_colosso=dict(d=(-128, 22, 8), e=(-30, 24, 0), corpo=(4, 14, 0), alto=-.6, corre=(-134, 24, 8), corree=(-20, 0, -10)),
 foice_lua=dict(d=(-26, 0, 22), e=(-14, 0, -10), corpo=(3, -10, 0), alto=-.3, corre=(28, 10, 26), corree=(30, 0, -14)),
 cajado_estrelas=dict(d=(-46, 0, 14), e=(4, 0, -8), corpo=(0, -8, 0), alto=0, corre=(-40, 0, 18), corree=(20, 0, -18)))
def animacoes_():
    A = {}; s = f"math.sin({LL}*"; bob = f"math.cos({MM}*76)"; pas = f"math.sin({MM}*38.17)"; v3 = lambda b, m: tuple(f"{b[i]}+{m[i]}" if m[i] else b[i] for i in range(3))
    for n, j in JEITO.items():
        k = 'a_' + n.split('_')[0]; c = j['corpo']; pesa = n in ('martelo_colosso', 'cajado_estrelas'); G = lambda w: f"-({TT}*{r3(w)})"
        A[k + '_parado'] = laco(root=dict(p=(0, f"{j['alto']}+{s}80)*.2", 0)), body=dict(r=(f"{c[0]}+{s}80)*1.8", f"{c[1]}+{s}40)*2.4", 0)), head=dict(r=(f"{-c[0]}-{s}80)*1.8", f"{-c[1]}-{s}40)*2.4", 0)), rightArm=dict(r=v3(j['d'], (f"{s}80+20)*3", f"{s}40)*2", f"{s}80)*2"))), leftArm=dict(r=v3(j['e'], (f"{s}80-30)*3", 0, f"{s}80)*-2"))), rightLeg=dict(r=(-8 if c[0] > 8 else 3, 8, 4)), leftLeg=dict(r=(10 if c[0] > 8 else -5, -8, -4)))
        A[k + '_andar'] = laco(root=dict(p=(0, f"{j['alto']}+{bob}*.4", 0), r=(0, 0, f"{pas}*1.4")), body=dict(r=(f"{c[0] + 4}+{bob}*1.6", f"{r3(c[1] * .6)}+{pas}*6", 0)), head=dict(r=(f"{-c[0] - 4}-{bob}*1.6", f"{r3(-c[1] * .6)}-{pas}*6", 0)), rightArm=dict(r=v3(j['d'], (f"{G(.8)}+{bob}*3", 0, f"{bob}*2"))), leftArm=dict(r=v3(j['e'], (f"{bob}*3", 0, f"{bob}*-2"))), rightLeg=dict(r=(0, 0, 2)), leftLeg=dict(r=(0, 0, -2)))
        A[k + '_correr'] = laco(root=dict(p=(0, f"math.abs({pas})*1.4-1.4", 0), r=(6 if pesa else 9, 0, f"{pas}*3")), waist=dict(r=(f"{14 if pesa else 30}+{bob}*3", f"{pas}*6", 0)), head=dict(r=(f"{-18 if pesa else -36}-{bob}*3", f"-({pas}*6)", 0)), rightArm=dict(r=v3(j['corre'], (f"{G(1)}+{bob}*7", 0, f"{pas}*5"))), leftArm=dict(r=v3(j['corree'], (f"{G(-1 if n == 'adagas_gemeas' else 0)}+{bob}*6", 0, f"{pas}*-5"))), rightLeg=dict(r=(f"-({TT}*.25)-6", 0, 0)), leftLeg=dict(r=(f"{TT}*.25-6", 0, 0)))
        # tirar a arma: um floreio diferente para cada uma
        g = {'lamina_inversa': dict(body=[(.2, (6, 40, 0)), (.5, (4, -30, 0))], rightArm=[(.18, (-60, 80, 30)), (.45, (-120, -20, 0)), (.8, (-50, -14, 10))], rightItem=[(.18, (0, 0, 0)), (.7, (-720, 0, 0))], leftArm=[(.2, (-90, 30, 0)), (.6, (-20, 0, -30))]),
             'adagas_gemeas': dict(body=[(.15, (20, 0, 0)), (.5, (6, 0, 0))], rightArm=[(.15, (40, 50, 0)), (.4, (-100, -40, 0)), (.7, (-80, 40, 0))], leftArm=[(.15, (40, -50, 0)), (.4, (-100, 40, 0)), (.7, (-80, -40, 0))], rightItem=[(.3, (0, 0, 0)), (.8, (720, 0, 0))]),
             'martelo_colosso': dict(body=[(.3, (-20, 20, 0)), (.6, (26, 0, 0))], rightArm=[(.3, (-190, 10, 0)), (.6, (-40, 0, 0)), (.95, (-120, 20, 8))], leftArm=[(.3, (-170, 30, 0)), (.6, (-40, 30, 0))], rightLeg=[(.6, (-40, 0, 8))], leftLeg=[(.6, (30, 0, -8))]),
             'foice_lua': dict(body=[(.2, (0, 50, 0)), (.6, (6, -40, 0))], rightArm=[(.2, (-150, 50, 20)), (.6, (-60, -40, 30)), (.9, (-30, 0, 24))], rightItem=[(.2, (0, 0, 0)), (.8, (0, 0, 360))], leftArm=[(.4, (-40, 0, -50))]),
             'cajado_estrelas': dict(body=[(.3, (-8, 0, 0))], head=[(.3, (-14, 0, 0))], rightArm=[(.3, (-150, 0, 10)), (.7, (-150, 0, 10))], leftArm=[(.3, (-60, 0, -60)), (.7, (-80, 0, -80))], rightItem=[(.3, (0, 0, 0)), (.8, (0, 720, 0))])}[n]
        fim = {o: ks[-1][1] for o, ks in g.items() if o == 'rightItem'}; A[k + '_pega'] = luta.quadros(g, 1.15 if pesa else 1., fim=fim)
    for n, (_, _, cs) in COMBOS.items():
        for _, txt, _ in cs:
            ant = None
            for q, tempo in luta.lista(txt):
                for w in {None, ant}: A.setdefault(luta.nome_golpe(q, tempo, w), luta.golpe(q, tempo, luta.ultima(w) if w else None))
                ant = q
    # lancar com uma mao, girar a corrente por cima da cabeca, bater o cajado no chao, erguer
    A['ar_lanca'] = luta.quadros(dict(body=[(.16, (-6, 60, 0)), (.3, (20, -40, 0)), (.55, (14, -30, 0))], head=[(.16, (0, -54, 0)), (.3, (-14, 36, 0))], rightArm=[(.16, (-140, 60, 30)), (.3, (-84, -30, 0)), (.6, (-70, -20, 0))], leftArm=[(.16, (-90, 10, 0)), (.3, (30, 0, -40))], rightLeg=[(.3, (-40, 0, 4))], leftLeg=[(.3, (36, 0, -4))]), .8)
    A['ar_laco'] = luta.quadros({'body': [(.2, (-6, 14, 0)), (1.2, (-6, -14, 0))], 'rightArm': [(.2, (-176, 0, 16)), (.45, (-168, 0, -14)), (.7, (-176, 0, 16)), (.95, (-168, 0, -14)), (1.2, (-176, 0, 10))], 'leftArm': [(.2, (-20, 0, -44)), (1.2, (-26, 0, -50))], 'rightLeg': [(.2, (-14, 0, 10))], 'leftLeg': [(.2, (14, 0, -10))]}, 1.5)
    A['ar_crava'] = luta.quadros({'root@': [(.25, (0, 1.6, 0)), (.42, (0, -1.8, 0)), (.9, (0, -1.4, 0))], 'body': [(.25, (-12, 0, 0)), (.42, (12, 0, 0)), (.9, (8, 0, 0))], 'head': [(.25, (-10, 0, 0)), (.42, (6, 0, 0)), (.9, (-16, 0, 0))], 'rightArm': [(.25, (-150, 0, 0)), (.42, (-66, 0, 0)), (.9, (-70, 0, 0))], 'leftArm': [(.42, (-40, 0, -60)), (.9, (-70, 0, -84))], 'rightLeg': [(.42, (-20, 0, 6))], 'leftLeg': [(.42, (20, 0, -6))]}, 1.25)
    return A
def dados():
    r = {}
    for n, (cor, f, cs) in COMBOS.items():
        r[n] = dict(nome=NOMES[n][0], cor=cor, jeito='a_' + n.split('_')[0], combos=[])
        for nome, txt, fecho in cs:
            l = []
            for q, tempo in luta.lista(txt): a, b, h, d = luta.TEMPO[tempo]; _, alc, forca, inc = luta.FEITIO[q]; l.append([luta.nome_golpe(q, tempo), max(1, round(b * 20) - 1), round(h * 20), round((b + .12) * 20), alc, round(forca * f, 2), inc, q])
            r[n]['combos'].append([nome, fecho, l])
    return r
RECEITAS = dict(lamina_inversa=([' A ', 'FAF', ' N '], dict(A='aco_petalas', F='fio_vazio', N='minecraft:nether_star')), adagas_gemeas=(['A A', 'FCF', 'E E'], dict(A='aco_petalas', F='fio_vazio', C='coracao_cerejeira', E='minecraft:echo_shard')), martelo_colosso=(['AMA', 'ANA', ' F '], dict(A='aco_petalas', M='minecraft:mace', N='minecraft:nether_star', F='fio_vazio')),
 foice_lua=(['AAC', ' FA', 'F  '], dict(A='aco_petalas', C='coracao_cerejeira', F='fio_vazio')), cajado_estrelas=([' N ', 'FCF', 'EAE'], dict(N='minecraft:nether_star', F='fio_vazio', C='coracao_cerejeira', E='minecraft:end_crystal', A='aco_petalas')))
