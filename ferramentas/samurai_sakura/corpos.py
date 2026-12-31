"""Os corpos gigantes do v1.6: a serpente e o oni da furia, deuses-fera, o terror e os Tensen. Carne em malha redonda, nada de caixote."""
import math
from geo import *
import criaturas as C, deuses2 as D, monstros2 as M
from criaturas import passo, SOCO, OLHA, AND
from deuses2 import onda, mais, S, K, V0, V1, V2
from raposa import loft, fiapos
L = 'q.life_time'; cos, sen = lambda g: math.cos(math.radians(g)), lambda g: math.sin(math.radians(g))
RUGE = f"math.clamp(math.sin({L}*38)*3-1.3,0,1)"
def bola(g, o, c, r, t, n=10, corte=(-90, 90)):
    """elipsoide; corte: de que latitude ate qual"""
    p = 6; g_ = [corte[0] + (corte[1] - corte[0]) * i / p for i in range(p + 1)]; loft(g, o, [(c[1] + sen(a) * r[1], c[2], max(.05, cos(a) * r[0]), max(.05, cos(a) * r[2]), t, c[0]) for a in g_], n, tampa=(corte[0] > -90, corte[1] < 90))
def face(g, o, c, r, t, abre=74, alto=(-62, 66), n=6, m=7):
    """o ladrilho inteiro sobre a frente curva da cabeca"""
    P = lambda i, j: (lambda a, b: (c[0] + sen(a) * cos(b) * r[0], c[1] + sen(b) * r[1], c[2] - cos(a) * cos(b) * r[2]))(-abre + 2 * abre * i / n, alto[0] + (alto[1] - alto[0]) * j / m)
    Q, U = g.canos.setdefault(o, ([], [])); X, Y = g.pos[g.troca.get(t, t)]; u = lambda i, j: (X + .5 + 31 * i / n, Y + 31.5 - 31 * j / m)
    for i in range(n):
        for j in range(m): k = [(i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1)]; Q.append([P(*q) for q in k]); U.append([u(*q) for q in k])
def corno(g, o, p, passos, r, t, n=7):
    """chifre: segue os passos (dx, dy, dz) afinando ate a ponta"""
    for i, d in enumerate(passos): q = tuple(p[k] + d[k] for k in range(3)); r1 = r * (1 - (i + 1) / len(passos)) + .06; g.cano(o, p, q, r * (1 - i / len(passos)) + .06, r1, t, n, v0=i / len(passos), v1=(i + 1) / len(passos)); p = q
    return p
def petalona(g, o, p, larg, comp, t, sobe, vira, torce=0): return g.cubo(o, (p[0] - larg / 2, p[1], p[2]), (larg, comp, 0), t, rot=(sobe, vira, torce), piv=p)
def coroa(g, an, pai, nome, c, n, larg, comp, t, sobe, vel=60, amp=5, de=0, pula=0):
    """petalas grandes em roda, cada uma respirando"""
    for i in range(n):
        a = de + i * 360 / n
        if abs((a + 180) % 360 - 180) < pula: continue      # a frente fica aberta
        o = g.osso(f'{nome}{i}', pai, c, (0, a, 0)); g.cubo(o, (c[0] - larg / 2, c[1], c[2] - .02), (larg, comp, 0), t, rot=(sobe, 0, 0), piv=c); an[o] = {"rotation": [f"{onda(vel, i * 47, amp)}-{S}*{amp * 3}", 0, onda(vel * .7, i * 71, amp * .5)]}
def fogo(g, an, pai, nome, c, larg, alt, t, n=5, vel=300):
    """labareda: linguas finas de alturas diferentes, cada uma no seu ritmo"""
    for i in range(n): a = i * 180 / n; u = (i * 2.4) % 1; w = larg * (.5 + .3 * u); h = alt * (.62 + .5 * ((i * .618) % 1)); o = g.osso(f'{nome}{i}', pai, c, (0, a, 0)); g.cubo(o, (c[0] - w / 2 + (u - .5) * larg * .5, c[1], c[2]), (w, h, 0), t, rot=(0, 0, 180)); an[o] = {"rotation": [onda(vel, i * 77, 8), 0, onda(vel * .8, i * 59, 9)], "scale": [1, f"1+{onda(vel * 1.3, i * 91, .28)}", 1]}
def dedos(g, o, m, s, t, garra, k, n=4, comp=1.):
    for i in range(n): x = m[0] + (i - (n - 1) / 2) * 1.5 * k; a = (x, m[1] - 1.4 * k, m[2]); b = (x + (i - (n - 1) / 2) * .3 * k, a[1] - 2.6 * k * comp, a[2] - .9 * k); g.cano(o, a, b, .78 * k, .6 * k, t, 6); g.cano(o, b, (b[0], b[1] - 2.8 * k * comp, b[2] - 1.5 * k), .6 * k, .06, garra, 6)
    a = (m[0] - s * 1.9 * k, m[1], m[2] - .4 * k); b = (a[0] - s * 1.4 * k, a[1] - 2 * k, a[2] - 1.4 * k); g.cano(o, a, b, .8 * k, .55 * k, t, 6); g.cano(o, b, (b[0] + s * .2, b[1] - 2 * k, b[2] - .9 * k), .55 * k, .06, garra, 6)
def titan(g, an, pele, m=1., bracos=((0, 6),), pernas=True, garra='dente', barriga=None, braco_t=None, comp=1., cintura=1., pai='f_raiz', olho_nu=True):
    """corpo de carne: 52 de altura. bracos: (desce, abre). m: massa muscular; comp: comprimento dos bracos"""
    bt = braco_t or pele; g.osso('quadril', pai, (0, 23, 0)); g.osso('tronco', 'quadril', (0, 24, 0)); an['quadril'] = {"position": [0, f"math.abs({passo(1.6, 0)})", 0]}; an['tronco'] = {"rotation": [f"{SOCO}*8", f"{SOCO}*-14", 0]}
    q = cintura; loft(g, 'quadril', [(18.5, .2, 4.4 * q, 3.2 * q, pele), (21, .2, 5.7 * q, 4 * q, pele), (24.5, 0, 5 * q, 3.7 * q, pele)], 12)
    loft(g, 'tronco', [(22.5, 0, 5 * q, 3.7 * q, pele), (26, -.2, 4.9 * q, 3.7 * q, pele), (30, 0, 5.9 * m, 4.3 * m, pele), (34.5, .3, 7.5 * m, 5.2 * m, pele), (38, .6, 8 * m, 5.3 * m, pele), (41, .9, 6.6 * m, 4.4 * m, pele), (43, .8, 3.4 * m, 3.2 * m, pele), (46, .2, 2.6 * m, 2.7 * m, pele)], 14)
    b = barriga or pele
    for s in (-1, 1): bola(g, 'tronco', (s * 3.3 * m, 36.4, -3.6 * m), (3.5 * m, 2.5 * m, 2 * m), b, 8); [bola(g, 'tronco', (s * 1.7 * q, 31.6 - i * 2.9, -3.5 * (q if i else m)), (1.8, 1.5, 1.1), b, 6) for i in range(3)]; bola(g, 'tronco', (s * 4 * m, 41.4, 1), (3.4 * m, 2.4 * m, 3 * m), pele, 8)
    for bi, (dy, ab) in enumerate(bracos):
        for s, n in ((-1, 'd'), (1, 'e')):
            k = f'{n}{bi}'; y = 39.6 - dy; X = s * (8.2 * m); z = .8 + bi * 1.4; e = m * (.92 if bi else 1); a = g.osso('braco_' + k, 'tronco', (s * 7 * m, y, z), (0, 0, s * ab)); Y1, Y2 = y - 9.6 * comp, y - 19 * comp; j = g.osso('ante_' + k, a, (X, Y1, z))
            bola(g, a, (X, y - .4, z), (3.5 * e, 3.4 * e, 3.6 * e), bt, 9); loft(g, a, [(y - 1.5, z, 2.8 * e, 2.9 * e, bt, X), (y - 5 * comp, z - .4, 2.9 * e, 3 * e, bt, X), (Y1 - .6, z, 1.9 * e, 2 * e, bt, X)], 9)
            loft(g, j, [(Y1 + .9, z, 2 * e, 2.1 * e, bt, X), (Y1 - 3 * comp, z, 2.6 * e, 2.5 * e, bt, X), (Y2 + .2, z, 1.6 * e, 1.6 * e, bt, X)], 9); h = g.osso('mao_' + k, j, (X, Y2, z)); bola(g, h, (X, Y2 - 1.2 * e, z), (2.3 * e, 2.1 * e, 1.7 * e), bt, 8); dedos(g, h, (X, Y2 - 1.6 * e, z), s, bt, garra, e)
            f = bi * 63 + (0 if s < 0 else 90); gol = f"-{SOCO}*{95 if s < 0 else 70}"; an[a] = {"rotation": [f"-10-{bi * 9}+{passo(24, f + (0 if s < 0 else 90))}{gol}", 0, 0]}; an[j] = {"rotation": [f"-{30 + bi * 8}", 0, 0]}; an[h] = {"rotation": [onda(66, f - 90, 9), 0, 0]}
    if pernas:
        for s, n in ((-1, 'd'), (1, 'e')):
            x = s * 3.4 * max(q, .95); a = g.osso('perna_' + n, 'quadril', (x, 22, 0)); j = g.osso('canela_' + n, a, (x * 1.1, 12, 0)); mm = .55 + .45 * m
            loft(g, a, [(23, .2, 3.4 * mm, 3.8 * mm, pele, x), (18, -.2, 3.5 * mm, 3.7 * mm, pele, x * 1.04), (11.4, 0, 2.3 * mm, 2.5 * mm, pele, x * 1.1)], 10); loft(g, j, [(12.8, -.1, 2.4 * mm, 2.6 * mm, pele, x * 1.1), (8.6, .6, 2.6 * mm, 2.8 * mm, pele, x * 1.12), (3, .2, 1.6 * mm, 1.8 * mm, pele, x * 1.12)], 10)
            loft(g, j, [(1.8, 2, 1.5 * mm, 1.4 * mm, pele, x * 1.12), (1.9, -1, 2.2 * mm, 1.8 * mm, pele, x * 1.12), (1.3, -4.6, 2.3 * mm, 1.1 * mm, pele, x * 1.12)], 8); [g.cano(j, (x * 1.12 + i * 1.3 * mm, 1.1, -4.2), (x * 1.12 + i * 1.6 * mm, .2, -7.2), .65 * mm, .06, garra, 6) for i in (-1, 0, 1)]
            an[a] = {"rotation": [passo(34, 180 if s < 0 else 0), 0, s * -3]}; an[j] = {"rotation": [f"math.max(0,{passo(30, 270 if s < 0 else 90)})", 0, 0]}
    c = g.osso('cabeca', 'tronco', (0, 45.4, 0)); an[c] = {"rotation": [f"q.target_x_rotation-{RUGE}*14", "q.target_y_rotation", 0]}; return c
def cabelo(g, an, pai, c, r, n, comp, t, de=60, ate=300, sobe=-62, larg=None, vel=80, camadas=2):
    """cabeleira solta: mechas que caem e balancam"""
    for k in range(camadas):
        for i in range(n):
            a = de + (ate - de) * (i + .5 * k) / n; o = g.osso(f'cab{k}_{i}', pai, (c[0] - sen(a) * r * .7, c[1] - k * 1.4, c[2] - cos(a) * r * .7), (0, a, 0)); p = g.idx[o]['pivot']; w = larg or r * 1.1; g.cubo(o, (p[0] - w / 2, p[1] - comp * .55, p[2] - .1), (w, comp * .55, 0), t, rot=(sobe * .35, 0, 0), piv=p, vira=False); q = g.osso(o + 'p', o, (p[0], p[1] - comp * .5, p[2])); g.cubo(q, (p[0] - w / 2, p[1] - comp, p[2] - .3 - k * .2), (w, comp * .55, 0), t, rot=(sobe * .2, 0, 0), piv=p)
            f = i * 41 + k * 60; an[o] = {"rotation": [f"{onda(vel, f, 6)}-{AND}*18", 0, onda(vel * .7, f, 5)]}; an[q] = {"rotation": [f"{onda(vel, f - 60, 10)}-{AND}*16", 0, onda(vel * .7, f - 60, 7)]}
def boca(g, an, c, p, larg, fundo, abre, t='carne_viva', nome='boca', solta=0):
    """mandibula com duas fileiras de presas"""
    x, y, z = p; m = g.osso(nome, c, (x, y, z + fundo)); bola(g, m, (x, y - larg * .16, z + fundo * .42), (larg * .5, larg * .24, fundo * .62), t, 9, (-90, 20)); [g.cubo(m, (x - larg * .46, y - .2, z - .1), (larg * .92, larg * .3, 0), 'gengiva', rot=(8, 0, 180), piv=(x, y + larg * .06, z)), g.cubo(c, (x - larg * .46, y - larg * .3, z - .25), (larg * .92, larg * .34, 0), 'gengiva')]
    for s in (-1, 1): g.cubo(m, (x + s * larg * .44, y - .2, z), (0, larg * .24, fundo * .7), 'gengiva', rot=(180, 0, 0), piv=(x, y + larg * .05, z + fundo * .35)); g.cubo(c, (x + s * larg * .46, y - larg * .24, z), (0, larg * .26, fundo * .7), 'gengiva')
    an[m] = {"rotation": [f"4+{onda(70, solta, 3)}+{RUGE}*{abre}+math.max(0,{SOCO})*{abre}", 0, 0]}; return m
# ---------- furia: a serpente e o oni ----------
TROCA_SERPE = {'escama_serpente': 'esc_noite', 'escama_dorso': 'esc_dorso', 'ventre_perola': 'ventre_rubro', 'crina_serpente': 'mecha_sakura', 'pluma': 'petala_noite', 'pluma_meia': 'petala_noite', 'petalas_claras': 'esc_dorso', 'mecha_a': 'mecha_sakura', 'ouro': 'osso', 'petala': 'petala_noite', 'olho_serpente': 'luz_ouro', 'gema_luz': 'luz_rubra'}
def corda_giro(nos, base=2.4):
    """o corpo vestido nao sabe onde esta no mundo; ele lembra para onde cada gomo apontava. Ao virar, a curva desce do pescoco ate a cauda"""
    l = ["v.dt=math.clamp(q.life_time-(v.lt??q.life_time),0,0.1);", "v.lt=q.life_time;", "v.b=q.body_y_rotation;", "v.sp=v.nj_c;", f"v.rt=math.min(1,v.dt*({base}+v.sp*7));"]
    ant = 'v.b'
    for k in range(1, nos + 1): l += [f"v.h{k}=v.h{k}??v.b;", f"v.g={ant}-v.h{k};", "v.g=v.g-360*math.floor((v.g+180)/360);", f"v.g=math.clamp(v.g,-46,46)*(1-v.rt);", f"v.h{k}={ant}-v.g;", f"v.cg{k}=0-v.g;", f"v.ci{k}=0;"]; ant = f'v.h{k}'
    return l + ["v.cb=v.cb??v.b;", "v.g=v.b-v.cb;", "v.g=v.g-360*math.floor((v.g+180)/360);", "v.cb=v.cb+v.g*math.min(1,v.dt*3.2);", "v.cvira=(v.cvira??0)+(math.clamp(v.g,-60,60)-(v.cvira??0))*math.min(1,v.dt*8);", "v.cbate=(v.cbate??0)+(math.clamp(q.vertical_speed*1.4,-8,8)-(v.cbate??0))*math.min(1,v.dt*5);"]
def serpente_furia(pos):
    velho = M.Geo     # o mesmo esqueleto da Imperial, com pele, capuz e crista proprios
    M.Geo = lambda n, p, *a: velho(n, p, *a[:3], TROCA_SERPE)
    try: g, an = M.serpente(pos)
    finally: M.Geo = velho
    raiz = g.idx.get('raiz'); raiz['parent'] = 'f_raiz'; g.o.insert(0, {"name": "f_raiz", "parent": "root", "pivot": [0, 0, 0]}); g.o.insert(0, {"name": "root", "pivot": [0, 0, 0]})
    for k in range(7):      # andando ela abaixa e rasteja; agachado ela se ergue inteira
        r = (38, 24, 12, 0, -14, -26, -26)[k]; an[f'n{k}']['rotation'][0] = f"{an[f'n{k}']['rotation'][0]}+v.nj_c*{r3(r * .62)}-v.nj_g*{(34, 14, 4, -10, -14, -12, -8)[k]}+v.nj_s*{(16, 12, 8, 2, -6, -12, -10)[k]}"
        g.cubo(f'n{k}', (0, 18.5, -11.5 * (k + 1)), (0, 9 - abs(k - 3) * .7, 11), 'petala_noite', rot=(-24, 0, 0), piv=(0, 18, -11.5 * k))
        if k in (3, 4, 5):
            for s in (-1, 1): h = g.osso(f'capuz{k}{s + 1}', f'n{k}', (s * 6, 10, -11.5 * k)); w = (15, 18, 13)[k - 3]; g.cubo(h, (s * 6 - (0 if s > 0 else w), 10, -11.5 * k - 13), (w, 0, 15), 'petala_noite', rot=(0, s * -8, s * 8), piv=(s * 6, 10, -11.5 * k)); an[h] = {"rotation": [0, 0, f"{s}*({onda(80, k * 40, 7)}+v.nj_g*22+v.nj_s*26-v.nj_c*16)"]}
    for k in range(7, M.NS): an[f's{k}']['rotation'][1] += f"+(1-v.nj_c)*{r3(math.sin((k - 7) * .62) * 15)}"     # parada ela descansa em curvas
    an['boca']['rotation'][0] += "+math.max(0,v.nj_s)*44+v.nj_g*math.max(0,math.sin(q.life_time*90))*26"
    return g, an
def oni(g, an):
    c = titan(g, an, 'pele_oni2', 1.42, ((0, 10), (7, 30)), barriga='pele_oni', braco_t='pele_oni', comp=1.12, cintura=1.12)
    loft(g, c, [(45, 0, 3.4, 3.6, 'pele_oni2'), (47.5, -.8, 4.8, 4.9, 'pele_oni2'), (51, -.6, 5, 5.2, 'pele_oni2'), (54.4, 0, 4, 4.2, 'pele_oni2'), (56, .4, 1.6, 1.8, 'pele_oni2')], 12)
    boca(g, an, c, (0, 47.2, -5.4), 7, 5, 34, 'pele_oni2')
    for s in (-1, 1):
        g.cano(c, (s * 2.7, 46.6, -5.5), (s * 3.6, 50.8, -6.6), .8, .1, 'osso', 7); g.centro(c, (s * 2.3, 51, -5.6), (2.7, 1.3, .6), 'luz_rubra', rot=(0, s * -14, s * 22)); g.haste(c, (s * .6, 51.8, -5.5), (s * 4.4, 54, -4.6), 1.2, 'pele_oni2')
        corno(g, c, (s * 2.8, 54, -2.2), [(s * 2.4, 3.4, -1.4), (s * 1.8, 4.6, -.6), (s * -.4, 5, .8), (s * -1.6, 4.4, 1.8)], 1.7, 'pele_oni'); corno(g, c, (s * 4.4, 50, .4), [(s * 2.4, 1, 0), (s * 1.8, 2.6, -.8), (s * .4, 2.6, -1.2)], .95, 'osso')
        for k in range(4): corno(g, 'tronco', (s * (6.4 + k * 1.7), 43.4 - k * 1.1, 1.4), [(s * (1 + k * .5), 3, .8), (s * (1 + k * .6), 3.4 - k * .4, 1.2)], 1.5 - k * .12, 'osso', 6)
        g.cano('ante_%s0' % ('d' if s < 0 else 'e'), (s * 11.6, 28, .8), (s * 11.6, 23.6, .8), 4.3, 4, 'ouro', 10); g.cano('ante_%s1' % ('d' if s < 0 else 'e'), (s * 11.6, 21, 2.2), (s * 11.6, 17.6, 2.2), 3.9, 3.6, 'ouro', 10)
    cabelo(g, an, c, (0, 54.6, .6), 5, 9, 25, 'juba_branca', 62, 298, -70, 6.4); fiapos(g, c, (0, 47, -1), 4.4, 9, 7, 'juba_branca', -64, 4.4, 110, 250)
    for k in range(7): o = g.osso(f'espinho{k}', 'tronco', (0, 42 - k * 2.9, 5)); corno(g, o, (0, 42 - k * 2.9, 4.6), [(0, 2.6, 3.4), (0, 3 - k * .2, 2)], 1.3, 'pele_oni', 6); an[o] = {"rotation": [f"{onda(90, k * 40, 5)}+{S}*14", 0, 0]}
    for i in range(6): x = -6 + i * 2.4; o = g.osso(f'saia{i}', 'quadril', (x, 22, -3.6)); g.cubo(o, (x - 1.7, 11, -4.2 + abs(i - 2.5) * .5), (3.4, 11.6, .5), 'pano_vinho_petala' if i % 2 else 'pano_ouro'); an[o] = {"rotation": [f"-7-math.abs({passo(18, i * 60)})", 0, onda(70, i * 50, 3)]}
    g.cano('quadril', (0, 21.4, .2), (0, 24, .2), 7.2, 7, 'ouro', 14, ey=.74); g.centro('quadril', (0, 22.6, -5.4), (4, 4, 1), 'mascara_oni')
    # kanabo na mao da frente
    w = g.osso('arma', 'mao_d0', (-11.6, 17, .8), (76, 0, 0)); g.cano(w, (-11.6, 14, .8), (-11.6, 25, .8), .9, .9, 'punho', 8); g.cano(w, (-11.6, 25, .8), (-11.6, 47, .8), 1.7, 3.3, 'ferro', 10); g.fecha(w, (-11.6, 47, .8), (0, 1, 0), 3.3, 'ferro', 10)
    for k in range(5):
        for j in range(6): a = j * 60 + k * 30; r = 1.9 + k * .3; p = (-11.6 + cos(a) * r, 28 + k * 4.2, .8 + sen(a) * r); g.cano(w, p, (p[0] + cos(a) * 2, p[1] + .4, p[2] + sen(a) * 2), .7, .08, 'ouro', 5)
    for i in range(8): x = -9 + i * 2.6; o = g.osso(f'aura{i}', 'tronco', (x, 40, 5.4)); g.cubo(o, (x - 3, 40, 5.4 + i % 2), (6, 15 - abs(i - 3.5) * 1.4, 0), 'fogo_a', rot=(0, 0, 180), piv=(x, 46, 5.4)); an[o] = {"rotation": [f"-22+{onda(310, i * 57, 9)}", 0, onda(250, i * 83, 12)], "scale": [1, f"1+{onda(400, i * 61, .3)}", 1]}
    D.guerreiro_vivo(an, 2); mais(an, 'cabeca', (0, 0, onda(33, 0, 4)))
# ---------- deuses-fera ----------
def suzaku(g, an):
    o = g.osso('corpo', 'f_raiz', (0, 26, 0)); an[o] = {"position": [0, f"{onda(118, 0, 2.6)}", f"-{S}*9"], "rotation": [f"-14+{onda(118, 60, 3)}+{S}*24+{AND}*26", 0, onda(40, 0, 3)]}; t = 'penugem_rubra'
    loft(g, o, [(28, -12, 3.2, 4, t), (27.6, -8, 6, 7, t), (26, -2, 7.2, 7.6, t), (25, 5, 6, 6, t), (24.6, 11, 3.6, 3.4, t), (24.8, 15, 1.2, 1.2, t)], 14, 'folha_ouro')
    for z, r, n in ((-9, 6.6, 11), (-4, 7.4, 12), (1, 7, 11), (6, 5.8, 9)): fiapos(g, o, (0, 26.4, z), r, 7.5, n, 'pena_rubra', -14, 4.6)
    p = g.osso('pescoco', o, (0, 30, -10)); loft(g, p, [(28.6, -9, 4.4, 5, t), (33, -13, 3.4, 3.6, t), (38, -14.6, 2.7, 2.8, t), (43, -14.2, 2.5, 2.6, t)], 12, 'folha_ouro'); fiapos(g, p, (0, 33, -12), 3.6, 7, 9, 'pena_ouro', -40, 3.2); an[p] = {"rotation": [f"{onda(70, 40, 6)}+{S}*30", onda(36, 0, 8), 0]}
    q = g.osso('olha', p, (0, 43, -14)); an[q] = OLHA; c = g.osso('cabeca', q, (0, 43, -14)); an[c] = {"rotation": [f"{onda(70, -40, 5)}-{S}*18-{RUGE}*18", 0, onda(33, 0, 6)]}
    loft(g, c, [(43.6, -10.6, 1.6, 1.8, t), (44.4, -13, 3.2, 3.2, t), (44.2, -16.4, 2.9, 2.8, t), (43.4, -19, 1.7, 1.7, t)], 12, 'folha_ouro'); loft(g, c, [(43.8, -18.4, 1.7, 1.5, 'ouro'), (43.5, -21.6, 1.1, 1, 'ouro'), (42.2, -24.4, .3, .4, 'ouro')], 8); b = g.osso('boca', c, (0, 42.8, -17.6)); loft(g, b, [(42.4, -18, 1.4, .7, 'ouro'), (42, -22, .4, .3, 'ouro')], 8); an[b] = {"rotation": [f"{RUGE}*30+math.max(0,{S})*30", 0, 0]}
    for s in (-1, 1): g.centro(c, (s * 2.7, 44.8, -16.6), (.7, 1.3, 2), 'luz_ouro', rot=(0, 0, s * 12)); g.haste(c, (s * 2.4, 45.8, -18.4), (s * 3, 47, -14), .7, 'pena_rubra')
    for i in range(7): e = g.osso(f'crista{i}', c, (0, 46.6, -14)); w = 3 - abs(i - 3) * .2; g.cubo(e, (-w / 2, 46.4, -14), (w, 12 - abs(i - 3) * 1.6, 0), 'pena_ouro' if i % 2 else 'pena_rubra', rot=(180 - 34, 0, 0), piv=(0, 46.4, -14)); g.idx[e]['rotation'] = [-108, 0, 0]; an[e] = {"rotation": [f"{onda(96, i * 30, 8)}-{S}*24", 0, (i - 3) * 13]}
    for s, n in ((-1, 'd'), (1, 'e')):      # asas de tres juntas, tres fileiras de penas
        ant = o; x = s * 5.4; bate = [f"{-s}*({onda(118, -i * 48, (30, 24, 20)[i])}+{(6, -8, -6)[i]}-{S}*{(44, 20, 10)[i]})" for i in range(3)]
        for i, w in enumerate((15, 17, 14)):
            a = g.osso(f'asa{i}{n}', ant, (x, 30, -5)); an[a] = {"rotation": [0, f"{s}*({onda(118, 90 - i * 40, 6)}+{AND}*{(10, 8, 6)[i]})", bate[i]]}; g.cano(a, (x, 30, -5), (x + s * w, 30, -5 + i * 1.6), 2.3 - i * .5, 1.7 - i * .5, t, 8)
            for f, (n_, co, t_, y) in enumerate(((6, 26 - i * 2, 'pena_rubra', -.3), (6, 17 - i * 2, 'pena_ouro', .1), (5, 9.5, 'pena_rubra', .5))):
                for k in range(n_): X = x + s * w * (k + .5) / n_; j = g.osso(f'pena{n}{i}{f}{k}', a, (X, 30 + y, -4)); g.cubo(j, (X - 2.3, 30 + y, -4.4), (4.6, 0, co * (1 + (.34 * k / n_ if i == 2 else 0))), t_, rot=(0, s * ((k / n_) * (16 if i < 2 else 44) + i * 8), 0), piv=(X, 30 + y, -4)); an[j] = {"rotation": [onda(118, -i * 48 - k * 9 - 70, (7, 5, 2)[f] + 2 * i), 0, 0]}
            x += s * w; ant = a
        z = 6; l = g.osso(f'pata{n}', o, (s * 3, 22, z)); g.cano(l, (s * 3, 22, z), (s * 3.4, 14, z + 3), 1.6, .8, 'ouro', 7); [g.cano(l, (s * 3.4, 14, z + 3), (s * (3.4 + d * 1.6), 11.6, z + 3 - 3 + abs(d)), .7, .1, 'ouro', 6) for d in (-1, 0, 1)]; an[l] = {"rotation": [f"30+{onda(118, 90, 8)}-{S}*70", 0, 0]}
    for i in range(5):      # cauda de cinco plumas que ondulam
        ant = o; z = 13.; lado = i - 2
        for k in range(8): e = g.osso(f'rabo{i}_{k}', ant, (lado * .8, 25, z), (0 if k else abs(lado) * 4, lado * 13 if k == 0 else 0, 0)); g.cubo(e, (lado * .8 - 2.2, 25, z), (4.4, 0, 8.6), 'pena_ouro' if (k + i) % 2 else 'pena_rubra'); an[e] = {"rotation": [onda(104, -k * 38 + i * 44, 5 + k * .8), onda(66, -k * 34 + i * 60, 5 + k), 0]}; z += 7; ant = e
        g.centro(ant, (lado * .8, 25.1, z + 2), (7, .02, 8), 'flor_fogo')
    C.petalas_soltas(g, an, 'f_raiz', (0, 26, 0), 34, 14, 'petala_fogo', 3, 60, 18)
def byakko(g, an):
    t = 'tigre'; y = 27; o = g.osso('corpo', 'f_raiz', (0, y, -4)); an[o] = {"position": [0, f"math.abs({passo(3, 0, 20)})+{onda(70, 0, .6)}", f"-{S}*10"], "rotation": [f"{passo(6, 60, 20)}-{S}*12", 0, onda(35, 0, 1.6)]}
    loft(g, o, [(y + 4, -22, 5.6, 6, t), (y + 2, -18, 9.4, 10, t), (y + 1, -12, 10.6, 11.6, t), (y + 1.2, -5, 9.4, 10, t), (y + 2, 3, 8.4, 8.8, t)], 14, 'pelo_lunar'); g.osso('anca', o, (0, y + 2, 3)); an['anca'] = {"rotation": [f"{onda(70, 60, 2)}+{passo(8, 200, 20)}", onda(35, 40, 4), 0]}; loft(g, 'anca', [(y + 2, 0, 8.4, 9, t), (y + 2.4, 7, 8.6, 9.2, t), (y + 2.2, 13, 9, 9.6, t), (y + 2.2, 19, 6.4, 7, t), (y + 2.4, 22.6, 2.4, 2.8, t)], 14, 'pelo_lunar')
    for z in (-15, -10): fiapos(g, o, (0, y + 1, z), 10, 8, 11, 'juba_tigre', -14, 7, -140, 140, 11)
    for i, (s, tras) in enumerate(((-1, 0), (1, 0), (-1, 1), (1, 1))):
        f = (0, 180, 200, 20)[i]; x = s * 7; z = 14 if tras else -13; pai = 'anca' if tras else o; a = g.osso(f'perna{i}', pai, (x, y + 2, z)); b = g.osso(f'pe{i}', a, (x, 14, z - 1 + 1.5 * tras)); p = g.osso(f'pata{i}', b, (x, 3.4, z))
        loft(g, a, [(y + 6, z, 3.6, 6.4, t, x * .9), (y - 1, z, 5.2, 6.8, t, x), (y - 9, z - .6, 4, 4.6, t, x), (13, z, 3.2, 3.4, t, x)], 10); loft(g, b, [(15, z, 3.4, 3.6, t, x), (9, z + .6, 2.9, 3, t, x), (3, z, 2.8, 2.9, t, x)], 10); loft(g, p, [(2.6, z + 2.6, 2.4, 2, t, x), (2.6, z - 1, 3.8, 2.7, t, x), (2, z - 5, 3.9, 2, t, x), (1.6, z - 7, 2.4, 1.2, t, x)], 10); [g.cano(p, (x + k * 1.5, 1.6, z - 6), (x + k * 1.6, .2, z - 9.4), .8, .08, 'osso', 6) for k in (-1.4, -.5, .5, 1.4)]
        an[a] = {"rotation": [f"{passo(42, f, 20)}" + ('' if tras else f"-{S}*{70 if s < 0 else 40}"), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{passo(36, f + 90, 20)})", 0, 0]}; an[p] = {"rotation": [f"-math.max(0,{passo(22, f + 90, 20)})", 0, 0]}
        for k in range(3): e = g.osso(f'chama{i}{k}', b, (x, 6 + k * 3, z + 2)); g.cubo(e, (x - 3, 6 + k * 3, z + 2.4), (6, 0, 8), 'fogo_azul2', rot=(-30, 0, 0), piv=(x, 6 + k * 3, z + 2)); an[e] = {"rotation": [onda(280, k * 70 + i * 40, 12), 0, onda(210, k * 50, 14)]}
    p = g.osso('pescoco', o, (0, y + 5, -18)); an[p] = {"rotation": [f"{onda(66, 40, 4)}+{S}*22-{RUGE}*12", onda(33, 0, 6), 0]}; loft(g, p, [(y + 3, -16, 7.6, 8.4, t), (y + 8, -22, 7, 7.2, t), (y + 12, -26.6, 5.6, 5.8, t)], 12, 'pelo_lunar'); Y, Z = y + 13, -28
    for k, (yy, z, r, n, co) in enumerate(((y + 5, -18, 8, 13, 10), (y + 9, -22, 7.6, 13, 10), (y + 12.4, -25.6, 7, 12, 9))): q = g.osso(f'juba{k}', p, (0, yy, z)); fiapos(g, q, (0, yy, z), r, co, n, 'juba_tigre', -26, 6); an[q] = {"rotation": [f"{onda(110, k * 60, 3)}-{RUGE}*8", 0, 0]}
    g.osso('olha', p, (0, Y, Z + 2)); an['olha'] = OLHA; c = g.osso('cabeca', 'olha', (0, Y, Z + 2)); an[c] = {"rotation": [f"-{RUGE}*24-{S}*14", 0, onda(31, 0, 4)]}
    loft(g, c, [(Y, Z + 5, 3.6, 4, t), (Y + .8, Z + 2, 7, 6.6, t), (Y + 1, Z - 2.6, 7.4, 6.8, t), (Y + .3, Z - 6.4, 5.8, 5.2, t), (Y - 1, Z - 9.4, 4, 3.4, 'pelo_lunar'), (Y - 1.4, Z - 12.4, 3.2, 2.5, 'pelo_lunar'), (Y - 1.4, Z - 13.6, 1.6, 1.3, 'pelo_lunar')], 12, 'pelo_lunar'); g.centro(c, (0, Y - .1, Z - 13.4), (2.6, 1.6, 1.2), 'vermelho')
    b = g.osso('boca', c, (0, Y - 3, Z - 4)); loft(g, b, [(Y - 4, Z - 3, 4.2, 1.8, 'pelo_lunar'), (Y - 4.4, Z - 8, 3.4, 1.5, 'pelo_lunar'), (Y - 4.2, Z - 12, 2, 1, 'pelo_lunar')], 10); g.cubo(b, (-2.4, Y - 3.4, Z - 11.6), (4.8, .3, 8), 'boca'); g.cubo(b, (-1.3, Y - 3.1, Z - 11), (2.6, .5, 7), 'vermelho'); an[b] = {"rotation": [f"3+{onda(64, 0, 2)}+{RUGE}*40+math.max(0,{S})*34", 0, 0]}
    for s in (-1, 1):
        for z, h in ((-12, 3.6), (-9.4, 1.5), (-7.6, 1.5)): g.cano(c, (s * 2.4, Y - 2.8, Z + z), (s * 2.4, Y - 3 - h, Z + z), .62, .05, 'dente', 6); g.cano(b, (s * 2.1, Y - 3.6, Z + z + 1), (s * 2.1, Y - 3.4 + h * .6, Z + z + .9), .5, .05, 'dente', 6)
        r = (0, s * -30, s * 18); P = (s * 3.9, Y + 1.8, Z - 7.2); g.centro(c, P, (4.4, 2.2, .5), 'carvao', rot=r); g.centro(c, (P[0], P[1], P[2] - .4), (3, 1.4, .4), 'olho_azul', rot=r); bola(g, c, (s * 5.8, Y + 6.8, Z + .4), (2.4, 2.8, 1.2), t, 8); g.centro(c, (s * 5.8, Y + 6.8, Z - .8), (2.4, 2.8, .2), 'pano_azul')
        for k in range(3): e = g.osso(f'bochecha{s + 1}{k}', c, (s * 6.4, Y - 1, Z - 2)); g.cubo(e, (s * 6.4 - 2.6, Y - 1, Z - 2), (5.2, 0, 8), 'juba_tigre', rot=(0, s * 34, s * (-100 + k * 30)), piv=(s * 6.4, Y - 1, Z - 2)); an[e] = {"rotation": [onda(120, k * 60, 5), 0, 0]}
    g.centro(c, (0, Y + 6.6, Z - 3.4), (3.6, .3, 4.4), 'luz_azul', rot=(-16, 45, 0)); ant = 'anca'; z = 21.; yy = y + 3
    for k in range(9): e = g.osso(f'cauda{k}', ant, (0, yy, z), (-14 if k < 4 else 12, 0, 0)); g.cano(e, (0, yy, z), (0, yy, z + 5.6), 2 - k * .06, 1.9 - k * .06, t, 9); an[e] = {"rotation": [onda(84, -k * 40, 5 + k), onda(60, -k * 38, 7 + k * 1.2), 0]}; z += 5.2; ant = e
    g.fecha(ant, (0, yy, z), (0, 0, 1), 1.4, t, 9); fiapos(g, ant, (0, yy, z - 4), 1.6, 9, 6, 'fogo_azul2', -10, 4)
# ---------- terror ----------
def gasha(g, an):
    q = 'caveira'; g.osso('quadril', 'f_raiz', (0, 23, 0)); g.osso('tronco', 'quadril', (0, 23, 0)); an['quadril'] = {"position": [0, f"math.abs({passo(1.8, 0)})", 0]}; an['tronco'] = {"rotation": [f"8+{SOCO}*10", f"{SOCO}*-14", 0]}
    for s in (-1, 1): bola(g, 'quadril', (s * 3, 21.6, .6), (3.6, 3, 2), q, 8, (-40, 90)); g.cano('quadril', (s * 1, 19.6, -1), (s * 4.6, 23.4, 0), .9, 1.2, q, 7)
    for k in range(9): y = 23.6 + k * 2.2; bola(g, 'tronco', (0, y, 1.8 - math.sin(k * .5) * 1.1), (1.5, 1, 1.5), q, 7); corno(g, 'tronco', (0, y, 2.8), [(0, -.4, 2), (0, -.6, 1)], .6, q, 5)
    for k in range(6):       # costelas em arco, abrindo e fechando com a respiracao
        y = 41 - k * 2.5; w = (6.6, 7.8, 8.4, 8.2, 7.4, 6)[k]
        for s in (-1, 1):
            o = g.osso(f'costela{k}{s + 1}', 'tronco', (0, y, 2.6)); P = [(s * w * sen(a), y - 1.8 * (a / 165), 2.4 - (1 - cos(a)) * 3.6) for a in range(0, 166, 27)]; [g.cano(o, P[i], P[i + 1], .95 - i * .04, .92 - i * .04, q, 6) for i in range(len(P) - 1)]; an[o] = {"rotation": [0, f"{s}*({onda(64, k * 18, 3)}-{S}*7)", 0]}
    g.cano('tronco', (0, 41, -4.6), (0, 30, -5), 1.3, .6, q, 7, ey=.6); o = g.osso('alma', 'tronco', (0, 35, -1)); fogo(g, an, o, 'almaf', (0, 31, -1), 7, 12, 'fogo_alma', 6); g.centro(o, (0, 34, -1), (3, 3, 3), 'luz_alma', rot=(45, 45, 0)); an[o] = {"scale": [f"1+{onda(150, 0, .16)}+{S}*.5", f"1+{onda(330, 0, .2)}+{S}*.5", 1]}
    for s, n in ((-1, 'd'), (1, 'e')):
        g.cano('tronco', (s * 1, 42.4, -2.4), (s * 8, 42.6, 0), .7, .8, q, 6); bola(g, 'tronco', (s * 6, 40, 4), (2.6, 3.4, .8), q, 7); a = g.osso(f'braco_{n}0', 'tronco', (s * 8.8, 41.6, .4), (0, 0, s * 9)); b = g.osso(f'ante_{n}0', a, (s * 9, 28, .4)); h = g.osso(f'mao_{n}0', b, (s * 9, 14.6, .4)); X = s * 9
        bola(g, a, (X, 41.4, .4), (1.9, 1.8, 1.9), q, 7); g.cano(a, (X, 41, .4), (X, 29, .4), 1.15, .95, q, 7); bola(g, b, (X, 28.2, .4), (1.6, 1.5, 1.6), q, 7); [g.cano(b, (X + e, 27.6, .4), (X + e * 1.2, 15.6, .4), .7, .62, q, 6) for e in (-.75, .75)]; bola(g, h, (X, 14.2, .4), (1.9, 1.3, 1.2), q, 7)
        for i in range(5):
            x = X + (i - 2) * 1.35; d = g.osso(f'dedo{n}{i}', h, (x, 13.4, .4), (-8, 0, (i - 2) * 5)); g.cano(d, (x, 13.4, .4), (x, 9.4, .2), .55, .5, q, 5); d2 = g.osso(f'falange{n}{i}', d, (x, 9.4, .2), (-24, 0, 0)); g.cano(d2, (x, 9.4, .2), (x, 6, .2), .5, .42, q, 5); g.cano(d2, (x, 6, .2), (x, 2.6, -.4), .44, .06, 'osso_velho', 5); an[d] = {"rotation": [f"{onda(110, i * 44 + 60 * s, 12)}-{S}*30", 0, 0]}; an[d2] = {"rotation": [f"{onda(110, i * 44 - 50, 14)}-{S}*24", 0, 0]}
        f = 0 if s < 0 else 90; an[a] = {"rotation": [f"-12+{passo(24, f)}-{SOCO}*{95 if s < 0 else 70}", 0, 0]}; an[b] = {"rotation": ["-30", 0, 0]}; an[h] = {"rotation": [onda(66, f, 10), 0, 0]}
        l = g.osso('perna_' + n, 'quadril', (s * 4, 21, 0)); j = g.osso('canela_' + n, l, (s * 4.4, 11, -.4)); g.cano(l, (s * 4, 21, 0), (s * 4.4, 11.4, -.4), 1.3, 1.05, q, 7); bola(g, j, (s * 4.4, 11, -.6), (1.7, 1.6, 1.7), q, 7); g.cano(j, (s * 4.4, 11, -.4), (s * 4.4, 1.6, .4), 1.05, .8, q, 7); [g.cano(j, (s * 4.4, 1.2, .6), (s * 4.4 + i * 1.3, .5, -5), .8, .4, q, 5) for i in (-1, 0, 1)]; an[l] = {"rotation": [passo(34, 180 if s < 0 else 0), 0, 0]}; an[j] = {"rotation": [f"math.max(0,{passo(30, 270 if s < 0 else 90)})", 0, 0]}
    c = g.osso('cabeca', 'tronco', (0, 44, 0)); an[c] = {"rotation": [f"q.target_x_rotation-{RUGE}*16", "q.target_y_rotation", 0]}; loft(g, c, [(47, .6, 3.6, 4, q), (49, -.4, 5.4, 5.6, q), (53, .2, 6.6, 7, q), (57, .8, 5.8, 6.4, q), (59.6, 1.2, 2.6, 3, q)], 14); loft(g, c, [(46.6, -4, 3, 1.8, q), (49, -4.6, 3.8, 2, q)], 10)
    for s in (-1, 1): bola(g, c, (s * 2.7, 52.4, -5.2), (2, 2, 1.8), 'carvao', 9); g.centro(c, (s * 2.7, 52.3, -6.9), (1.5, 1.5, .5), 'luz_alma', rot=(0, 0, 45)); fogo(g, an, c, f'vista{s + 1}', (s * 3.1, 52.6, -6.6), 1.6, 4.6, 'fogo_alma', 3, 360); g.cano(c, (s * 4, 50, -4), (s * 5.8, 51, 0), .9, .8, q, 6); g.haste(c, (s * .7, 54.4, -6.6), (s * 4.8, 55.2, -5), 1.3, q)
    [g.haste(c, (s * .7, 49.4, -6.8), (0, 51.2, -6.9), .7, 'carvao') for s in (-1, 1)]; boca(g, an, c, (0, 47.6, -6.4), 6.6, 5.4, 36, q)
    cabelo(g, an, c, (0, 57.6, 1), 5.6, 7, 22, 'mecha_treva', 96, 264, -40, 5); [corno(g, 'tronco', (s * 6, 43.4, 2.4), [(s * 2, 4, 2), (s * 1.4, 5, .6)], 1.2, 'osso_velho', 6) for s in (-1, 1)]
    for i in range(6): a = i * 60; o = g.osso(f'fogofatuo{i}', 'f_raiz', (0, 26, 0), (0, a, 0)); e = g.osso(f'ff{i}', o, (0, 24 + (i % 3) * 9, -18)); g.centro(e, (0, 23 + (i % 3) * 9, -18), (2, 2, 2), 'luz_alma', rot=(45, 45, 0)); fogo(g, an, e, f'ffl{i}_', (0, 22 + (i % 3) * 9, -18), 4, 7, 'fogo_alma', 4); an[o] = {"rotation": [0, f"{L}*{30 + i * 5}", 0]}; an[e] = {"position": [0, onda(74, i * 80, 5), 0], "scale": [1, f"1+{onda(330, i * 70, .25)}", 1]}
    D.guerreiro_vivo(an, 1)
def jorogumo(g, an):
    t = 'quitina'; o = g.osso('aranha', 'f_raiz', (0, 17, 6)); an[o] = {"position": [0, f"{onda(90, 0, 1.2)}+math.abs({passo(1.8, 0, 30)})", f"-{S}*5"], "rotation": [f"{onda(60, 0, 2)}-{S}*14", 0, 0]}; bola(g, o, (0, 17, 4), (6.4, 5, 7.4), t, 12); a = g.osso('abdome', o, (0, 18.6, 10)); loft(g, a, [(18.6, 9, 3, 3, t), (20.6, 13, 8, 7.4, t), (23, 20, 11, 10.4, 'quitina_rubra'), (24, 27, 10, 9.4, t), (23, 33, 6, 5.6, 'quitina_rubra'), (21.6, 37, 1.6, 1.6, t)], 14); an[a] = {"rotation": [f"{onda(56, 40, 5)}-{S}*18", onda(40, 0, 4), 0]}; g.centro(a, (0, 33.6, 22), (7, .3, 11), 'luz_rubra', rot=(6, 0, 0)); fiapos(g, a, (0, 23, 16), 9, 8, 12, 'mecha_treva', -16, 5)
    for i in range(4):
        for s in (-1, 1):
            f = (i * 90 + (180 if s > 0 else 0)) % 360; ang = (52, 18, -18, -52)[i]; b = g.osso(f'pat{i}{s + 1}', o, (s * 5, 17.6, 4 + (i - 1.5) * 3), (0, s * ang, 0)); x0, z0 = s * 5, 4 + (i - 1.5) * 3; p1, p2, p3 = (s * 17, 33, z0), (s * 32, 15, z0), (s * 38, 0, z0); g.cano(b, (x0, 17.6, z0), p1, 2, 1.5, t, 8); bola(g, b, p1, (1.9,) * 3, 'quitina_rubra', 7); e = g.osso(f'can{i}{s + 1}', b, p1); g.cano(e, p1, p2, 1.5, 1.05, 'quitina_rubra', 8); e2 = g.osso(f'gar{i}{s + 1}', e, p2); g.cano(e2, p2, p3, 1.05, .1, t, 7); [corno(g, e, tuple(p1[k] + (p2[k] - p1[k]) * u for k in range(3)), [(s * .6, 2.6, 0)], .5, 'osso_velho', 5) for u in (.25, .5, .75)]
            an[b] = {"rotation": [0, f"{passo(17, f, 30)}+{onda(70, f, 2)}", f"{s}*(math.max(0,{passo(17, f + 90, 30)})+{onda(90, f, 1.5)}+{S}*{26 if i == 0 else 0})"]}; an[e] = {"rotation": [0, 0, f"{s}*(math.max(0,{passo(12, f + 90, 30)})-{S}*{34 if i == 0 else 0})"]}
    g.osso('talhe', o, (0, 18, 0)); an['talhe'] = {"position": [0, -4, -4]}; c = titan(g, an, 'pele_tensen', .8, ((0, 8), (6, 26)), pernas=False, garra='vermelho', comp=1.16, cintura=.72, pai='talhe')
    for k in range(3): coroa(g, an, 'quadril', f'saiote{k}_', (0, 25 - k * .8, 0), 9, 6.4, 12 + k * 3, 'pano_vinho_petala' if k % 2 else 'quitina_rubra', 180 - 34 - k * 14, 70, 4, k * 20)
    for s, n in ((-1, 'd'), (1, 'e')):       # quimono: gola cruzada, mangas largas abertas
        for bi in (0, 1): e = f'ante_{n}{bi}'; X = s * 8.2 * .8; y = 39.6 - bi * 6 - 9.6 * 1.16; z = .8 + bi * 1.4; m = g.osso(f'manga{n}{bi}', e, (X, y, z)); loft(g, m, [(y + 1, z, 2.6, 2.6, 'pano_vinho', X), (y - 5, z + 1.4, 4, 4.8, 'pano_vinho_petala', X), (y - 9, z + 2.6, 5, 7.4, 'pano_vinho_petala', X)], 10, tampa=(1, 0)); an[m] = {"rotation": [onda(80, bi * 60, 6), 0, onda(60, bi * 70, 5)]}
    loft(g, 'tronco', [(26, -.2, 4.4, 3.6, 'obi_preto'), (30.4, 0, 5.2, 4.2, 'obi_preto')], 14, tampa=(0, 0)); loft(g, 'tronco', [(30, 0, 5.2, 4.1, 'pano_vinho'), (34.5, .3, 6.5, 4.9, 'pano_vinho'), (38.4, .6, 7, 5, 'pano_vinho_petala'), (41.4, 1, 5.8, 4.2, 'pano_vinho')], 14, tampa=(0, 1)); [g.haste('tronco', (s * 4.4, 41.6, -2.4), (-s * 1.6, 31, -5), 1.3, 'pano_ouro') for s in (-1, 1)]; g.centro('tronco', (0, 28.4, 6), (8, 6, 3), 'obi_vermelho')
    bola(g, c, (0, 50.4, 0), (4.6, 5.8, 4.7), 'pele_tensen', 14); face(g, c, (0, 50.4, 0), (4.72, 5.9, 4.85), 'rosto_dama'); boca(g, an, c, (0, 46.9, -4.2), 4.6, 3.4, 40, 'pele_tensen'); [g.centro(c, (s * (1.5 + k * 1.3), 54.4 + (k == 1) * .9, -3.8 + k * .5), (.9, .7, .5), 'luz_rubra', rot=(-20, s * -20 * k, s * 20)) for s in (-1, 1) for k in range(2)]
    bola(g, c, (0, 52.4, 1.2), (5.4, 5.4, 5), 'cabelo_preto', 12, (-12, 90)); bola(g, c, (0, 58.6, 2), (3.4, 2.6, 2.8), 'cabelo_preto', 9); [g.haste(c, (s * 1, 58, 2), (s * 8, 61 + k * 2, 3), .5, 'ouro') for s in (-1, 1) for k in (0, 1)]; [g.centro(c, (s * 4.4, 57, 0), (3.6, 3.6, .3), 'flor_fogo', rot=(0, s * 30, 0)) for s in (-1, 1)]; cabelo(g, an, c, (0, 54, 1.6), 4.6, 7, 30, 'cabelo_preto', 100, 260, -30, 4.6)
    D.guerreiro_vivo(an, 2); q = g.osso('fio', a, (0, 22, 36)); g.cubo(q, (-9, 22, 36), (18, 0, 26), 'teia', rot=(-10, 0, 0), piv=(0, 22, 36)); an[q] = {"rotation": [onda(70, 0, 12), onda(50, 0, 14), 0]}
def devorador(g, an):
    t = 'carne_viva'; c = titan(g, an, t, 1.6, ((0, 14), (6, 30), (12, 44)), garra='osso_velho', comp=1.34, cintura=1.34, braco_t='quitina'); mais(an, 'tronco', (12, 0, 0))
    loft(g, c, [(45, 0, 4.4, 4.6, t), (48, -2.4, 6.6, 6.6, t), (52, -2.6, 7.2, 7, t), (56, -1.2, 5.4, 5.6, t), (58.4, 0, 1.8, 2, t)], 13); boca(g, an, c, (0, 48.4, -8.4), 11.4, 8, 46, t); [g.centro(c, (s * (2 + k * 1.6), 53 + (k % 2) * 1.8 - k * .5, -8.6 + k * .9), (1.6 - k * .2, 1.1, .6), 'luz_ouro', rot=(0, s * -16 * k, s * 14)) for s in (-1, 1) for k in range(3)]
    for i, (p, w, f) in enumerate((((0, 34, -7.4), 11, 5), ((0, 26.6, -5.4), 7.6, 4))): boca(g, an, 'tronco', p, w, f, 40, t, f'bocarra{i}', i * 90)
    for i in range(2):
        ant = f'bocarra{i}'; y, z = (34, 26.6)[i] - .6, (-6.4, -4.4)[i]
        for k in range(6): e = g.osso(f'ling{i}{k}', ant, (0, y, z)); g.cano(e, (0, y, z), (0, y, z - 4.4), 1.6 - k * .2, 1.4 - k * .2, 'vermelho', 7, ey=.6); an[e] = {"rotation": [f"-{14 if k else 0}+{onda(130, -k * 46 + i * 70, 14)}", onda(96, -k * 40, 13), 0]}; z -= 4.2; ant = e
    for s in (-1, 1):
        corno(g, c, (s * 5, 55, -1), [(s * 4, 2.6, 1), (s * 3, 5, -1.4), (s * -1, 5, -3)], 1.8, 'osso_velho'); bola(g, 'tronco', (s * 11, 44, 2), (5, 4.4, 5), t, 9); boca(g, an, 'tronco', (s * 11, 44.4, -2.6), 6, 4, 38, t, f'ombro{s + 1}', s * 60); [corno(g, 'tronco', (s * (8 + k * 2.4), 47.4 - k * .4, 3), [(s * .8, 3.6, 1), (s * 1.4, 3.4, 1.4)], 1.1, 'osso_velho', 6) for k in range(3)]
        for bi in range(3): n = 'd' if s < 0 else 'e'; h = f'mao_{n}{bi}'; p = g.idx[h]['pivot']; g.centro(h, (p[0], p[1] - 1.4, p[2] - 2.8), (2.4, 2.4, .6), 'kag_olho', rot=(0, 0, 45))
    for i in range(8): M.tentaculo(g, an, f'tent{i}_', 'tronco', ((i % 4 - 1.5) * 4, 40 - (i // 4) * 8, 6), ((34 - (i // 4) * 40), (i % 4 - 1.5) * 34, 0), 9, 6.4, 4.4, 'c', i * 47, 90, 12, 14, .1, f"{S}*-1")
    D.guerreiro_vivo(an, 3)
# ---------- Tensen ----------
def tensen(g, an, pele='pele_tensen', bracos=((0, 8),), petala='petala_peonia', m=.92, garra='ouro', pernas=False, cor='ouro', cab='juba_branca', rosto_t='rosto_tensen', saias=3, comp=1.06, joia_='luz_ouro', veste=None):
    """base comum: corpo de porcelana que nasce de uma flor"""
    c = titan(g, an, pele, m, bracos, pernas=pernas, garra=garra, comp=comp, cintura=.82); bola(g, c, (0, 50.4, 0), (4.7, 5.9, 4.8), pele, 14); face(g, c, (0, 50.4, 0), (4.82, 6, 4.95), rosto_t); bola(g, c, (0, 52.4, 1.2), (5.5, 5.5, 5.1), cab if cab.startswith('cabelo') else 'pelo_lunar', 12, (-10, 90)); an['quadril'] = {"position": [0, f"3+{onda(66, 0, 2.4)}", 0]}
    for k in range(saias): coroa(g, an, 'quadril', f'calice{k}_', (0, 24 - k * .6, 0), 9 + k, 9 + k * 2, 17 + k * 4, petala, 180 - (24 + k * 24), 58, 5, k * 18)
    loft(g, 'quadril', [(24, 0, 4.4, 3.6, cor), (26, 0, 4.8, 3.9, cor)], 14, tampa=(0, 0)); g.centro('tronco', (0, 37, -8 if veste else -5), (3, 3, 1), joia_, rot=(0, 0, 45))
    if veste:      # tunica celestial: corpo, gola cruzada e mangas que abrem no cotovelo
        p, b = veste; loft(g, 'tronco', [(24, 0, 5, 4.3, b), (28, -.2, 5.8, 5.6, p), (32, -.3, 7 * m, 6.4 * m, p), (36, -.6, 8.6 * m, 7.2 * m, p), (39, 0, 8.7 * m, 6.5 * m, p), (41.8, .8, 7 * m, 5 * m, p), (43.6, .7, 4.1 * m, 3.8 * m, b)], 16, tampa=(0, 0))
        for s in (-1, 1): g.cano('tronco', (s * 3.6 * m, 43.4, -3), (s * .9 * m, 37.6, -7.4 * m), .8, .8, b, 6); g.cano('tronco', (s * .9 * m, 37.6, -7.4 * m), (s * -2.6 * m, 30, -6.2 * m), .8, .7, b, 6)
        for q in [q for q in list(g.idx) if q.startswith('braco_')]: P = g.idx[q]['pivot']; X = P[0] * 8.2 / 7; loft(g, q, [(P[1] + 2.4, P[2], 3.4 * m, 3.5 * m, p, X), (P[1] - 2, P[2], 4.1 * m, 4.1 * m, p, X), (P[1] - 7, P[2], 4.3 * m, 4.4 * m, p, X), (P[1] - 10.5, P[2], 5.4 * m, 5.4 * m, b, X)], 12, tampa=(1, 0))
    return c
def mudan(g, an):
    c = tensen(g, an, 'raiz_viva', ((0, 10), (7, 30)), 'petala_peonia', 1.12, 'osso', cab='cabelo_preto', saias=4, comp=1.2); coroa(g, an, c, 'peonia', (0, 51, 3), 9, 12, 16, 'petala_peonia', 26, 62, 5); coroa(g, an, c, 'peoniab', (0, 50, 4), 11, 15, 23, 'petala_peonia', 48, 50, 5, 16); [petalona(g, g.osso(f'manto{i}', c, (0, 47, 4)), (0, 47, 4), 14, 29, 'petala_peonia', 74, 84 + i * 32) for i in range(7)]; [petalona(g, g.osso(f'folhas{i}', c, (0, 46, 4)), (0, 46, 4), 11, 30, 'folha_jade', 84, 78 + i * 34) for i in range(7)]
    boca(g, an, 'tronco', (0, 33.6, -5.2), 8, 4.4, 44, 'raiz_viva', 'boca_flor')
    for i in range(10): M.tentaculo(g, an, f'raiz{i}_', 'quadril', (sen(i * 36) * 4, 20, cos(i * 36) * 4), (-26, i * 36, 0), 7, 5.6, 3.2, 'a', i * 51, 70, 9, 12, .1)
    for i in range(6): a = i * 60; o = g.osso(f'semente{i}', 'f_raiz', (0, 34, 0), (0, a, 0)); g.centro(o, (0, 34 + (i % 2) * 8, -26), (5, 5, 5), 'raiz_viva', rot=(20, 30, 0)); petalona(g, o, (0, 36 + (i % 2) * 8, -26), 6, 8, 'folha_jade', 20, 40); an[o] = {"rotation": [0, f"{L}*26", 0], "position": [0, onda(60, i * 70, 5), 0]}
    D.guerreiro_vivo(an, 2)
def jufa(g, an):
    c = tensen(g, an, 'pele_tensen', ((0, 8), (5, 24), (10, 40)), 'petala_sol', 1.04, 'ouro', cab='cabelo_noite', saias=3, veste=('pano_nuvem', 'barra_nuvem')); g.idx[c]['rotation'] = [0, 14, 12]; g.idx[c]['pivot'] = [2.4, 44, 0]
    c2 = g.osso('cabeca2', 'tronco', (-2.4, 44, 0), (0, -14, -14)); an[c2] = {"rotation": ["q.target_x_rotation*0.8", "q.target_y_rotation*0.7", onda(36, 60, 5)]}; bola(g, c2, (0, 50.4, 0), (4.5, 5.7, 4.6), 'pele_tensen', 14); face(g, c2, (0, 50.4, 0), (4.62, 5.8, 4.75), 'rosto_dama'); bola(g, c2, (0, 52.4, 1.2), (5.3, 5.3, 5), 'cabelo_rosa', 12, (-10, 90))
    for k, (q, t, v) in enumerate(((c, 'petala_sol', 0), (c2, 'folha_jade', 1))): coroa(g, an, q, f'halo{k}_', (0, 50, 4.6), 8, 7, 13, t, 0, 60, 4); [g.idx[f'halo{k}_{i}'].update(rotation=[0, 0, i * 45]) for i in range(8)]
    cabelo(g, an, c, (0, 55, 1.6), 4.6, 6, 26, 'cabelo_noite', 100, 260, -36, 4.8)
    for i in range(12): a = i * 30; o = g.osso(f'chama{i}', 'tronco', (0, 36, 6), (0, 0, a)); f = i % 2; g.cubo(o, (-3.6, 48, 6 + f * .4), (7, 13 + f * 4, 0), 'fogo_a' if f else 'folha_jade', rot=(0, 0, 180), piv=(0, 55, 6)); an[o] = {"rotation": [onda(66, i * 30, 5), 0, f"{L}*{16 if f else -12}"], "scale": f"1+{onda(180, i * 60, .12)}+{S}*.35"}
    for s, n in ((-1, 'd'), (1, 'e')):
        for bi in range(3): h = f'mao_{n}{bi}'; p = g.idx[h]['pivot']; o = g.osso(f'orbe{n}{bi}', h, (p[0], p[1] - 6, p[2] - 2)); g.centro(o, (p[0], p[1] - 6, p[2] - 2), (2.6,) * 3, 'luz_fogo' if s < 0 else 'luz_jade', rot=(45, 45, 0)); fogo(g, an, o, f'orbf{n}{bi}', (p[0], p[1] - 7, p[2] - 2), 3.6, 6.4, 'fogo_a', 4) if s < 0 else [petalona(g, o, (p[0], p[1] - 6, p[2] - 2), 3, 5, 'folha_jade', 50, a) for a in range(0, 360, 90)]; an[o] = {"rotation": [0, f"{L}*160", 0], "scale": f"1+{onda(200, bi * 70, .2)}"}
    D.guerreiro_vivo(an, 3)
def guifa(g, an):
    c = tensen(g, an, 'aco_azul', ((0, 8), (6, 28)), 'petala_metal', 1.16, 'aco', pernas=True, cor='ferro', cab='pelo_lunar', saias=2, comp=1.1, joia_='olho_azul'); coroa(g, an, c, 'elmo', (0, 52, 2), 7, 5, 16, 'petala_metal', 34, 50, 3, 26)
    for s, n in ((-1, 'd'), (1, 'e')):
        for k in range(6): o = g.osso(f'asa{n}{k}', 'tronco', (s * 4, 38, 5), (-10, 0, s * (-(24 + k * 24)))); g.cubo(o, (s * 4 - 4.6, 40, 5 + k * .3), (9.2, 34 - k * 2.6, 0), 'petala_metal', rot=(0, 0, 0)); an[o] = {"rotation": [f"{onda(70, k * 30, 5)}+{S}*{16 + k * 5}", f"{s}*({onda(58, k * 26, 6)}-{S}*40)", f"{s}*({onda(64, k * 24, 4)}+{AND}*-10)"]}
        for bi in (0, 1): h = f'ante_{n}{bi}'; p = g.idx[h]['pivot']; o = g.osso(f'gume{n}{bi}', h, (p[0], p[1] - 8, p[2])); [g.cubo(o, (p[0] + s * 1.6 - .4 * j, p[1] - 27, p[2] - 2.4), (.5, 27, 5), 'aco', f={'east': 'fio_guardia', 'west': 'fio_guardia'}) for j in (0,)]; g.cano(o, (p[0], p[1] - 1, p[2]), (p[0], p[1] - 9, p[2]), 3.4, 2.7, 'laca_trovao', 10); an[o] = {"rotation": [f"-20-{S}*30", 0, 0]}
        for k in range(3): bola(g, 'tronco', (s * (9 + k * 1.6), 43 - k * 2.2, .8), (4.4 - k * .5, 1.5, 5 - k * .5), 'laca_trovao', 9)
    for i in range(8): a = i * 45; o = g.osso(f'lamina{i}', 'f_raiz', (0, 30, 0), (0, a, 0)); petalona(g, o, (0, 24 + (i % 3) * 8, -24), 5, 15, 'petala_metal', 12, 0); an[o] = {"rotation": [0, f"{L}*{70 if i % 2 else 56}", 0], "position": [0, onda(74, i * 60, 5), 0]}
    D.guerreiro_vivo(an, 2)
def rien(g, an):
    c = tensen(g, an, 'pele_tensen', ((0, 8), (5, 26), (10, 42), (14, 58)), 'petala_noite', 1.0, 'luz_roxa', joia_='luz_roxa', cab='pelo_branco', saias=4, veste=('pano_lunar', 'barra_lunar')); g.centro(c, (0, 54.4, -4.4), (2.2, 3.2, .8), 'luz_roxa', rot=(-20, 0, 45)); cabelo(g, an, c, (0, 55, 1.6), 4.8, 9, 34, 'juba_branca', 78, 282, -36, 5)
    for k, (n, r0, w, h, t, v) in enumerate(((12, 11, 8, 15, 'petala_noite', 14), (16, 22, 7, 13, 'petala_metal', -10))):
        for i in range(n): o = g.osso(f'roda{k}_{i}', 'tronco', (0, 44, 8 + k), (0, 0, i * 360 / n)); g.cubo(o, (-w / 2, 44 + r0, 8 + k), (w, h, 0), t); an[o] = {"rotation": [onda(60, i * 40, 4), 0, f"{L}*{v}"], "scale": f"1+{onda(90, i * 360 / n * 2, .06)}+{S}*.25"}
    for i in range(8): a = i * 45; o = g.osso(f'olho{i}', 'tronco', (0, 44, 7), (0, 0, a)); g.centro(o, (0, 63, 7.2), (5, 5, .6), 'kag_olho', rot=(0, 0, 45)); an[o] = {"rotation": [0, 0, f"{L}*22"]}
    for s, n in ((-1, 'd'), (1, 'e')):      # asas de borboleta da noite
        for k, (w, h, r, y) in enumerate(((26, 34, 58, 38), (20, 25, 112, 32))): o = g.osso(f'asa{n}{k}', 'tronco', (s * 2, y, 6)); g.cubo(o, (s * 2 - w / 2, y, 6.2 + k * .3), (w, h, 0), 'petala_noite', rot=(0, 0, s * -r), piv=(s * 2, y, 6)); an[o] = {"rotation": [0, f"{s}*({onda(150, k * 40, 24)}-14-{S}*30)", 0]}
    D.guerreiro_vivo(an, 3)
    for s, n in ((-1, 'd'), (1, 'e')): mais(an, f'braco_{n}3', (onda(48, 40 * s, 10), 0, onda(40, 70 * s, 8)))
# ---------- quem e quem: nome, modelo, escala, familia ----------
CORPOS = dict(oni=('Oni da Fúria', oni, 3.7, 'furia'), suzaku=('Suzaku, a Fênix do Sul', suzaku, 2.7, 'deus'), byakko=('Byakko, o Tigre Branco', byakko, 3.0, 'deus'), gasha=('Gashadokuro, a Fome dos Mortos', gasha, 4.3, 'terror'), jorogumo=('Jorōgumo, a Tecelã', jorogumo, 3.0, 'terror'), devorador=('O Devorador de Mil Bocas', devorador, 3.5, 'terror'), mudan=('Mu Dan, a Peônia da Terra', mudan, 3.1, 'tensen'), jufa=('Ju Fa e Tao Fa, os Fundidos', jufa, 3.3, 'tensen'), guifa=('Gui Fa, a Flor de Aço', guifa, 3.4, 'tensen'), rien=('Rien, o Primeiro Tensen', rien, 3.4, 'tensen'))
SERPE = ('Serpente da Fúria', 2.3)
TROCAS = dict(mudan={**{f'rabo_a{i}': 'raiz_viva' for i in range(4)}, 'mecha_a': 'folha_jade', 'mechap_a': 'folha_jade'})
def corpo(k, pos): g, an = C.deus(k, pos, CORPOS[k][1], 40, 34, 10, TROCAS.get(k)); return g, D.troca_soco(an)
