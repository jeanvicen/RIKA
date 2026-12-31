"""A Maldicao das Mil Folhas: uma fera colossal toda vestida de folhas de cerejeira. Juba em flor, galhada, quatro bracos com garras de lamina e cauda com fisica de corda."""
import math
from geo import *
import deuses2 as D, fisica
from corpos import bola
from criaturas import galhada
from deuses2 import onda, mais
from raposa import loft
L = 'q.life_time'; NOS = 7
PRE = ["v.nj_s=0;", "v.nj_k=0;", "v.nj_n=0;"] + fisica.corda(NOS, .8, torce=38, sobe=30, solta=9)
def _n(v): m = math.sqrt(sum(x * x for x in v)) or 1; return tuple(x / m for x in v)
def _m(a, b, k): return tuple(a[i] + b[i] * k for i in range(3))
def folha(g, o, p, d, fora, comp, larg, t, curva=.16, n=3):
    """uma folha de verdade: nasce em p, cresce para d e a ponta vira para fora. Duas faces, desenho de 64 pixels"""
    d, fora = _n(d), _n(fora); w = _n(cruz(d, fora)); X, Y = g.pos[t]; H = 64 if t in GRANDES else 32; Q, U = g.canos.setdefault(o, ([], [])); P = lambda u: _m(_m(p, d, comp * u), fora, comp * curva * u * u)
    for i in range(n):
        u, v = i / n, (i + 1) / n; a, b = P(u), P(v); h = larg / 2; q = [_m(a, w, -h), _m(a, w, h), _m(b, w, h), _m(b, w, -h)]; c0, c1 = Y + .5 + u * (H - 1), Y + .5 + v * (H - 1); uv = [(X + .5, c0), (X + H - .5, c0), (X + H - .5, c1), (X + .5, c1)]; Q.append(q); U.append(uv); Q.append(q[::-1]); U.append(uv[::-1])
def anel(g, an, pai, nome, c, eixo, r, n, comp, larg, t, abre, vel, fase, amp, setores=4, curva=.16, de=0):
    """uma volta de folhas em torno do eixo (elas crescem para onde ele aponta, abertas 'abre' graus). Cada quarto da volta balanca sozinho, e a onda corre o corpo"""
    e = _n(eixo); u = _n(cruz(e, (0, 0, 1) if abs(e[2]) < .8 else (1, 0, 0))); v = cruz(e, u); rx, rz = r if isinstance(r, tuple) else (r, r)
    for k in range(setores): o = g.osso(f'{nome}{k}', pai, c); an[o] = {"rotation": [onda(vel, fase + k * 80, amp), onda(vel * .7, fase + k * 60, amp * .5), onda(vel * .83, fase + k * 95 + 50, amp)]}
    for i in range(n):
        a = math.radians(de + i * 360 / n); f = tuple(u[j] * math.cos(a) + v[j] * math.sin(a) for j in range(3)); p = tuple(c[j] + u[j] * math.cos(a) * rx + v[j] * math.sin(a) * rz for j in range(3)); q = math.radians(abre + (i % 2) * 7); d = tuple(e[j] * math.cos(q) + f[j] * math.sin(q) for j in range(3))
        folha(g, f'{nome}{i * setores // n}', p, d, f, comp * (1 + .12 * (i % 3 == 0)), larg, t[i % len(t)] if isinstance(t, (list, tuple)) else t, curva)
def modelo(pos):
    g = Geo('maldicao', pos, 44, 36, 9); an = {}; F, C_, B = 'mal_folha', 'mal_clara', 'mal_noite'; g.osso('raiz'); g.osso('voo', 'raiz', (0, 40, 0)); an['voo'] = {"position": [0, onda(56, 0, 3.4), 0], "rotation": [f"{onda(56, 80, 3)}+math.clamp(v.cbate*2,-12,12)", "v.cvira*0.12", f"{onda(37, 0, 3)}-v.cvira*0.34"]}
    # ---- tronco: madeira por dentro, folhas por fora, e o coracao em flor acesso no peito
    q = g.osso('quadril', 'voo', (0, 38, 0)); an[q] = {"rotation": [onda(56, -40, 3), onda(41, 0, 3), 0]}; loft(g, q, [(31, 1.6, 4.4, 4, B), (38, 0, 6, 5, B), (43, 0, 6.6, 5.4, B)], 12)
    t = g.osso('tronco', q, (0, 42, 0)); an[t] = {"rotation": [f"{onda(56, 0, 3)}", onda(41, 40, 4), onda(37, 60, 3)]}; loft(g, t, [(41, 0, 6.4, 5.4, B), (50, -.6, 9, 6.6, B), (59, -.4, 13, 8.2, B), (65, .4, 13.4, 7.6, B), (70, .8, 7, 5.6, B), (74, .4, 4.6, 4.4, B)], 14)
    for i, (y, r, n, c, w) in enumerate(((41, (6.4, 5.6), 12, 17, 6.4), (46, (7.8, 6.2), 12, 15, 6.2), (51, (9.6, 7.2), 14, 14, 6), (56, (12, 8.2), 14, 13, 6.2), (61, (13.6, 8.6), 16, 12.5, 6.4), (66, (12, 8), 14, 13, 7), (71, (7.4, 6), 12, 13, 7.4), (74, (5.2, 4.8), 10, 10, 6))): anel(g, an, q if y < 43 else t, f'co{i}_', (0, y, 0), (0, -1, 0), r, n, c, w, (F, C_) if i % 2 else F, 20 + i * 3, 62, -i * 46, 4 + i * .4, de=i * 13)
    o = g.osso('coracao', t, (0, 57, -9)); bola(g, o, (0, 57, -8.6), (3, 3.4, 2), 'luz_rosa', 10); an[o] = {"scale": f"1+math.pow(math.abs(math.sin({L}*64)),6)*0.3"}
    for i in range(10): a = math.radians(i * 36); folha(g, o, (math.cos(a) * 1.6, 57 + math.sin(a) * 1.6, -9.6), (math.cos(a), math.sin(a), -.3), (0, 0, -1), 6.6 - (i % 2) * 1.6, 5, 'mal_petala', .2, 2)
    # ---- cabeca de fera: focinho comprido, folhas no lugar do pelo, olhos em brasa, galhada florida e uma boca que rasga ate a orelha
    c = g.osso('cabeca', t, (0, 73, 0)); an[c] = {"rotation": [f"2+{onda(52, 30, 4)}", f"{onda(33, 0, 9)}+v.cvira*0.3", onda(27, 60, 5)], "scale": 1.24}; g.cano(c, (0, 71, .6), (0, 80, -.6), 5, 5.6, B, 12)
    loft(g, c, [(82, 7, 3.6, 3.4, 'mal_osso'), (83.4, 3.6, 7.2, 6.2, 'mal_osso'), (83.8, -1.4, 8, 6.6, 'mal_osso'), (83, -6.4, 6.6, 5.2, 'mal_osso'), (81.6, -11.4, 4.8, 3.6, 'mal_osso'), (80.8, -16, 3.6, 2.6, 'mal_osso'), (80.6, -18.6, 2.2, 1.6, 'mal_osso')], 14)
    for s in (-1, 1):
        g.centro(c, (s * 1.2, 82.4, -18.4), (.9, .7, 1), 'boca'); bola(g, c, (s * 5.5, 85, -5.8), (1.9, 1.7, 2.6), 'luz_rosa', 8); g.centro(c, (s * 6.6, 85.2, -7.2), (6.4, 6.4, 0), 'flor', rot=(-14, s * -52, 0)); folha(g, c, (s * 6.4, 87.6, -5), (s * .75, .5, .35), (0, 1, -.5), 9, 4, C_, .1, 2); folha(g, c, (s * 5, 88.6, -7), (s * .5, .8, .2), (0, 1, -.5), 7, 3.4, F, .1, 2)
        for k in range(3): bola(g, c, (s * (4.9 - k * .8), 86.9 + k * .8, -7.4 - k * 1.5), (.75, .65, .8), 'luz_rosa', 6)
        galhada(g, c, (s * 4.4, 89, 1), s, 1.55, 'mal_osso')
        for k, (x, y, z, cc) in enumerate(((6.6, 87, 1, 15), (7.4, 85, 3, 18), (7, 82.6, 4.6, 16))): o = g.osso(f'orelha{k}{"de"[s > 0]}', c, (s * x, y, z)); folha(g, o, (s * x, y, z), (s * (1 - .1 * k), .55 - k * .4, .8), (0, 1, -.4), cc, 6.4 - k * .5, (F, C_, F)[k], .1); an[o] = {"rotation": [onda(74, k * 50 + s * 20, 7), f"{s}*{onda(66, k * 40, 7)}", f"{s}*{onda(83, k * 60, 6)}"]}
        for k in range(8): z = -17.4 + k * 1.9; x = 2.2 + k * .55; g.cano(c, (s * x, 79.6 + k * .1, z), (s * (x + .1), 79.6 - (3.4 if k in (1, 2) else 2) + k * .1, z - .3), .55, .06, 'osso', 5)
    for k in range(9): folha(g, c, (0, 90.4 - abs(k - 2) * .35, -9 + k * 1.9), (0, .55 + k * .02, .75), (0, 1, -.6), 9 + k * .7, 5.6, C_ if k % 2 else F, .1, 2)     # a crista
    m = g.osso('mandibula', c, (0, 79.6, 1.4)); loft(g, m, [(78.4, 3, 5, 2.4, B), (76.8, -3, 5.4, 2.2, 'mal_osso'), (76.4, -9.4, 4.2, 1.7, 'mal_osso'), (76.6, -15, 2.9, 1.3, 'mal_osso'), (77, -17.4, 1.6, .8, 'mal_osso')], 12); g.cubo(m, (-3.6, 78.1, -15), (7.2, .2, 16), 'boca'); an[m] = {"rotation": [f"9+{onda(60, 0, 5)}", 0, 0]}; l = g.osso('lingua', m, (0, 78.4, 0)); loft(g, l, [(78.6, 0, 2, .7, 'gengiva'), (78.8, -8, 1.8, .6, 'gengiva'), (78.6, -14.4, .7, .3, 'gengiva')], 8); an[l] = {"rotation": [onda(90, 0, 4), onda(70, 40, 6), 0]}
    for s in (-1, 1): [g.cano(m, (s * (1.9 + k * .5), 77.6, -15.6 + k * 1.9), (s * (1.9 + k * .5), 79.8 + (1.4 if k == 1 else 0), -15.9 + k * 1.9), .5, .06, 'osso', 5) for k in range(7)]
    for k in range(5): folha(g, m, (0, 76.6, -12 + k * 3), (0, -1, .7), (0, -1, -.6), 7 + k, 5, F if k % 2 else C_, .1, 2)     # a barba
    # ---- juba: tres voltas de folhas enormes, abertas como uma flor em volta do pescoco
    for i, (y, z, r, n, cc, w, ab) in enumerate(((80, 5.4, 6, 14, 19, 7.6, 62), (77, 6, 7, 16, 23, 8, 74), (73.4, 5, 8, 16, 24, 8.4, 92))): anel(g, an, c if i < 2 else t, f'juba{i}_', (0, y, z), (0, -.35, 1), (r, r), n, cc, w, (C_, F, 'mal_petala')[i], ab, 58 + i * 5, -i * 50, 5, 8, .2, i * 11)
    # ---- a flor colossal que gira devagar atras dela: cinco petalas por volta
    h = g.osso('aureola', t, (0, 70, 17)); an[h] = {"rotation": [0, 0, f"{L}*9"]}
    for vv, (r, cc, w, n) in enumerate(((7, 40, 27, 5), (5, 27, 18, 5), (3, 15, 10, 5))):
        for i in range(n): a = math.radians(i * 72 + vv * 36); o = g.osso(f'petala{vv}{i}', h, (math.cos(a) * r, 70 + math.sin(a) * r, 17)); folha(g, o, (math.cos(a) * r, 70 + math.sin(a) * r, 17 - vv * .8), (math.cos(a), math.sin(a), .1), (0, 0, -1), cc, w, 'mal_petala', .16, 4); an[o] = {"rotation": [onda(48, i * 72 + vv * 40, 5), onda(43, i * 60, 5), 0], "scale": f"1+{onda(52, i * 72 + vv * 60, .05)}"}
    # ---- quatro bracos: dois colossais, de manga em folhas e garras de lamina, e dois menores junto ao peito
    for s, l in ((-1, 'd'), (1, 'e')):
        f = 0 if s < 0 else 100
        for b, (x, y, z, a1, a2, r0, r1, garra, nf) in enumerate(((14.6, 65, .4, 27, 28, 4.8, 3.6, 21, 9), (8.6, 52, -5.6, 14, 14, 2.1, 1.6, 9, 6))):
            p = (s * x, y, z); o = g.osso(f'braco_{l}{b}', t, p); bola(g, o, p, (r0 * 1.25,) * 3, B, 10); g.cano(o, p, (s * x, y - a1, z), r0, r1 * 1.1, B, 10); q = g.osso(f'ante_{l}{b}', o, (s * x, y - a1, z)); bola(g, q, (s * x, y - a1, z), (r1 * 1.3,) * 3, B, 9); g.cano(q, (s * x, y - a1, z), (s * x, y - a1 - a2, z), r1 * 1.15, r1 * .8, B, 10); w = (s * x, y - a1 - a2, z); h = g.osso(f'mao_{l}{b}', q, w); bola(g, h, _m(w, (0, -1, 0), r1 * .7), (r1 * 1.3, r1 * 1.25, r1 * .8), 'mal_osso', 9)
            for k in range(4 if b == 0 else 2): anel(g, an, o, f'mg{b}{k}{l}_', (s * x, y + 4.6 - k * a1 / (4 if b == 0 else 2), z), (0, -1, 0), r0 * (1.15 - k * .06), nf, a1 * (.5 if b == 0 else .62), r0 * 1.7, F if k % 2 else C_, 26, 66, -k * 50 + f, 5, 3, de=k * 19)
            for k in range(4 if b == 0 else 2): anel(g, an, q, f'mf{b}{k}{l}_', (s * x, y - a1 + 1 - k * a2 / (4.4 if b == 0 else 2.2), z), (0, -1, 0), r1 * (1.2 - k * .06), nf, a2 * (.46 if b == 0 else .6), r1 * 2.1, F if k % 2 else 'mal_escura', 30, 66, -k * 50 - 90 + f, 6, 3, de=k * 23)
            for k in range(5):
                ang = (-1.15, -.42, .3, 1.02, s * -1.9)[k]; e = (w[0] + ang * r1 * .95, w[1] - r1 * 1.5, w[2] - (r1 * .5 if k == 4 else 0)); o2 = g.osso(f'dedo_{l}{b}{k}', h, e, (0, 0, ang * 21)); m_ = (e[0], e[1] - garra * .36, e[2] + .4); g.cano(o2, e, m_, r1 * .5, r1 * .4, 'mal_osso', 7); q2 = g.osso(f'garra_{l}{b}{k}', o2, m_); folha(g, q2, m_, (0, -1, -.14), (0, 0, -1), garra * .95, r1 * 1.5, 'mal_lamina', .3); folha(g, q2, m_, (0, -1, -.14), (1, 0, -.4), garra * .9, r1 * 1.1, 'mal_lamina', .04)
                an[o2] = {"rotation": [f"-8+{onda(61, k * 35 + f, 7)}", 0, 0]}; an[q2] = {"rotation": [f"-10+{onda(61, k * 35 + f - 50, 9)}", 0, 0]}
            mais(an, f'braco_{l}{b}', (f"{-6 if b == 0 else -34}+{onda(44, f + b * 70, 11)}", f"{s}*{onda(37, f + b * 50, 9)}", f"{-s}*({onda(41, f + b * 60, 8)}+{20 if b == 0 else 10})")); mais(an, f'ante_{l}{b}', (f"{-26 if b == 0 else -52}+{onda(44, f + b * 70 - 60, 12)}", 0, f"{s}*({onda(38, f, 7)}+{12 if b == 0 else 6})")); mais(an, f'mao_{l}{b}', (onda(47, f - 100, 12), 0, onda(40, f + 30, 8)))
    # ---- a cauda: gomos com fisica, vestidos de folhas, que se desfazem no vento
    ant = 'quadril'; y, z = 33., 1.; P = 9.92; N_ = NOS * 2 - 2
    for k in range(N_):
        u = k / N_; r = lambda v: 5.6 * (1 - v) ** .75 + .3; o = g.osso(f'cauda{k}', ant, (0, y, z), ((-72, 7, 8, 9, 9, 9, 7, 6)[k] if k < 8 else 2, 0, 0)); c_ = P / 2 * 1.3; g.cano(o, (0, y, z), (0, y, z + c_ * 1.12), r(u), r(u + 1 / N_), B, 10); anel(g, an, o, f'cf{k}_', (0, y, z + .6), (0, 0, 1), r(u) * 1.05, 10 if u < .5 else 7, (13 - 3 * u) * (1.25 if k == N_ - 1 else 1), 6.6 - 2.6 * u, (F, C_) if k % 2 else F, 24 + 10 * u, 78, -k * 40, 5 + 4 * u, 3, de=k * 17)
        no = min(NOS, k // 2 + 1); an[o] = {"rotation": [f"v.ci{no}/2+{onda(54, -k * 36, r3(3 + 4 * u))}", f"v.cg{no}/2+{onda(43, -k * 38, r3(4 + 8 * u))}", 0]}; z += c_; ant = o
    # ---- folhas soltas giram em volta em duas alturas
    for j, (alt, raio, n, v) in enumerate(((30, 30, 9, 26), (64, 40, 11, -19))):
        h = g.osso(f'vento{j}', 'raiz', (0, alt, 0)); an[h] = {"rotation": [onda(23, j * 90, 8), f"{L}*{v}", onda(19, j * 60, 8)]}
        for i in range(n): a = math.radians(i * 360 / n); p = (math.cos(a) * raio, alt + (i * 7 % 5 - 2) * 4, math.sin(a) * raio); o = g.osso(f'solta{j}{i}', h, p); folha(g, o, p, (math.sin(a), .3, -math.cos(a)), (0, 1, 0), 7, 4.6, (F, C_, 'mal_petala')[i % 3], .3, 2); an[o] = {"rotation": [f"{L}*{70 + i * 9}", onda(60, i * 50, 30), f"{L}*{40 + i * 7}"], "position": [0, onda(47, i * 63, 6), 0]}
    return g, D.troca_soco(an)
def texturas(P, G, A4):
    import numpy as np
    from PIL import Image
    from arte import rgb
    from arte2 import degrade, marmore
    def folha64(paradas, nervo, seed, al, forma=1.6, dente=.03, entalhe=0.):
        """folha inteira: contorno serrilhado, nervura central e laterais acesas"""
        S = 256; a = np.zeros((S, S, 4)); r = np.random.default_rng(seed); v = (np.arange(S) + .5) / S; w = .49 * np.sin(np.pi * np.clip(v * .97 + .015, 0, 1) ** (1 / forma)) ** .82; w *= 1 - dente * 2 * ((v * 17) % 1)
        for j in range(S):
            u = (np.arange(S) + .5) / S - .5; au = np.abs(u); m = w[j]; dentro = au < m
            if entalhe and v[j] > .9: dentro &= au > (v[j] - .9) * entalhe
            k = au / max(m, 1e-3); cor = np.array([degrade(paradas, min(1, max(0, x))) for x in (v[j] * .8 + k * .2)[::8]], float).repeat(8, 0)[:S]; lat = np.abs(((v[j] * 9 - au * 7) % 1) - .08) < .055; cor = cor * (1 + r.normal(0, .02)) * np.where(u > 0, 1.05, .93)[:, None]; cor[lat & (au < m * .9)] = cor[lat & (au < m * .9)] * .55 + np.array(rgb(nervo)) * .45; cor[au < .02 * (1.4 - v[j])] = rgb(nervo); borda = (k > .88); cor[borda] = cor[borda] * .55 + np.array(rgb(nervo)) * .45
            a[j, :, :3] = np.clip(cor, 0, 255); a[j, :, 3] = np.where(dentro, 255, 0)
        im = Image.fromarray(a.astype('uint8')).convert('RGBa').resize((64, 64), Image.LANCZOS).convert('RGBA'); b = np.array(im); ok = b[..., 3] > 120; y = np.linspace(0, 1, 64)[:, None]; b[..., 3] = np.where(ok, 255 - (255 - al) * np.clip((y - .3) / .7, 0, 1), 0); return Image.fromarray(b.astype('uint8'))
    G('mal_folha', folha64([(0, '#5a1038'), (.35, '#b02468'), (.7, '#ef5b9c'), (1, '#ffc2dc')], '#ffd9ea', 61, 120)); G('mal_clara', folha64([(0, '#a83468'), (.4, '#f48ab6'), (.75, '#ffd0e2'), (1, '#ffffff')], '#fffafc', 62, 140))
    G('mal_petala', folha64([(0, '#e8408c'), (.3, '#ff9cc4'), (.7, '#ffd9e8'), (1, '#fff6fa')], '#ffffff', 63, 110, .55, 0, 1.6)); G('mal_lamina', folha64([(0, '#3a0c24'), (.4, '#a81e5e'), (.8, '#ff8abc'), (1, '#fff0f8')], '#ffffff', 64, 70, 1.1, .05))
    e = folha64([(0, '#24081a'), (.5, '#5a1840'), (1, '#c04a86')], '#ffb0d2', 67, 170); P('mal_escura', e.resize((32, 32), Image.NEAREST)); INTEIROS.add('mal_escura')
    P('mal_noite', marmore('#3a1628', '#7a2450', 65)); P('mal_osso', marmore('#fff4ee', '#f0b8c8', 66))
def golpes():
    """braco que abre vai para fora do corpo: o giro de lado e o de volta trocam de sinal em todos os quadros"""
    A = _golpes()
    for a in A.values():
        for o, c in a['bones'].items():
            if o.startswith(('braco', 'ante')) and 'rotation' in c: c['rotation'] = {t: [v[0], -v[1], -v[2]] for t, v in c['rotation'].items()}
    return A
def _golpes():
    A = lambda dur, ossos, fim=False: {"loop": "hold_on_last_frame" if fim else False, "animation_length": dur, "bones": ossos}
    R = lambda *ps: {"rotation": {f"{t:.2f}": list(v) for t, v in ps}}; Z = (0, 0, 0); ts = lambda ps: R((0, Z), *ps)
    def par(j, de): return {f'{o}_{n}{j}': ts([(t, (v[0], v[1] * s, v[2] * s)) for t, v in ps]) for o, ps in de.items() for n, s in (('d', 1), ('e', -1))}
    cresce = {"scale": {"0.00": [.02] * 3, "0.50": [1.18, .84, 1.18], "0.90": [.94, 1.1, .94], "1.30": [1, 1, 1]}}
    return {
     'surgir': A(1.8, {'raiz': cresce, 'voo': {"rotation": {"0.00": [0, -540, 0], "1.10": [0, 20, 0], "1.50": [0, 0, 0]}, "position": {"0.00": [0, -30, 0], "0.90": [0, 9, 0], "1.50": [0, 0, 0]}}, 'mandibula': ts([(.9, (8, 0, 0)), (1.2, (44, 0, 0)), (1.8, Z)]), **par(0, dict(braco=[(.5, (-30, 0, 20)), (1.2, (-24, 0, -78)), (1.8, Z)])), **par(1, dict(braco=[(.5, (-20, 0, 30)), (1.25, (-10, 0, -60)), (1.8, Z)]))}),
     'rugir': A(2.0, {'mandibula': ts([(.35, (54, 0, 0)), (1.5, (48, 0, 0)), (2, Z)]), 'cabeca': ts([(.35, (-34, 0, 0)), (.55, (-28, 10, 6)), (.8, (-32, -10, -6)), (1.05, (-28, 10, 6)), (1.5, (-28, 0, 0)), (2, Z)]), 'tronco': ts([(.35, (-22, 0, 0)), (1.5, (-16, 0, 0)), (2, Z)]), **par(0, dict(braco=[(.4, (-16, 0, -84)), (1.5, (-14, 0, -80)), (2, Z)], ante=[(.4, (-40, 0, 0)), (1.5, (-36, 0, 0)), (2, Z)])), **par(1, dict(braco=[(.45, (-6, 0, -58)), (1.5, (-6, 0, -56)), (2, Z)]))}),
     'morder': A(1.0, {'voo': {"position": {"0.00": [0, 0, 0], "0.28": [0, 5, 10], "0.46": [0, -7, -20], "0.62": [0, -6, -17], "1.00": [0, 0, 0]}}, 'tronco': ts([(.28, (-22, 0, 0)), (.46, (50, 0, 0)), (.62, (46, 0, 0)), (1, Z)]), 'cabeca': ts([(.28, (-26, 0, 0)), (.46, (-34, 0, 0)), (1, Z)]), 'mandibula': ts([(.3, (58, 0, 0)), (.45, (54, 0, 0)), (.52, (-10, 0, 0)), (1, Z)]), **par(0, dict(braco=[(.28, (40, 0, -40)), (.46, (-70, 0, -20)), (1, Z)]))}),
     'golpe': A(1.0, {'tronco': ts([(.32, (-30, 0, 0)), (.52, (44, 0, 0)), (.66, (40, 0, 0)), (1, Z)]), **par(0, dict(braco=[(.32, (-160, 0, 14)), (.52, (-40, 0, -8)), (.66, (-38, 0, -8)), (1, Z)], ante=[(.32, (-40, 0, 0)), (.52, (30, 0, 0)), (1, Z)])), **par(1, dict(braco=[(.38, (-140, 0, 20)), (.6, (-30, 0, -6)), (1, Z)]))}),
     'varrer': A(1.0, {'voo': {"rotation": {"0.00": [0, 0, 0], "0.24": [0, 40, 0], "0.62": [0, -360, 0], "0.63": [0, 0, 0]}}, 'tronco': ts([(.24, (8, 30, 0)), (.5, (16, -30, 0)), (1, Z)]), **par(0, dict(braco=[(.24, (-50, 0, -60)), (.62, (-40, 0, -86)), (1, Z)])), **par(1, dict(braco=[(.24, (-40, 0, -50)), (.62, (-30, 0, -70)), (1, Z)]))}),
     'jogar': A(1.2, {'tronco': ts([(.3, (34, 0, 0)), (.65, (-34, 0, 0)), (.82, (26, 0, 0)), (1.2, Z)]), 'braco_d0': ts([(.3, (-24, 0, 0)), (.65, (-196, 0, 0)), (.82, (-50, 0, 0)), (1.2, Z)]), 'braco_d1': ts([(.3, (-20, 0, 0)), (.65, (-170, 0, 0)), (.82, (-40, 0, 0)), (1.2, Z)]), 'mandibula': ts([(.65, (44, 0, 0)), (1.2, Z)])}),
     'garras': A(1.3, {'tronco': ts([(.18, (8, 34, 0)), (.32, (14, -34, 0)), (.5, (14, 34, 0)), (.68, (14, -34, 0)), (.86, (20, 0, 0)), (1.3, Z)]), 'braco_d0': ts([(.18, (-150, 0, 0)), (.32, (-40, -30, 0)), (.86, (-60, 0, 0)), (1.3, Z)]), 'braco_e0': ts([(.32, (-150, 0, 0)), (.5, (-40, 30, 0)), (.86, (-60, 0, 0)), (1.3, Z)]), 'braco_d1': ts([(.5, (-140, 0, 0)), (.68, (-34, -30, 0)), (1.3, Z)]), 'braco_e1': ts([(.68, (-140, 0, 0)), (.86, (-34, 30, 0)), (1.3, Z)])}),
     'danca': A(3.6, {'voo': {"rotation": {"0.00": [0, 0, 0], "0.60": [-8, 60, 10], "1.80": [6, 200, -10], "3.00": [-4, 330, 6], "3.60": [0, 360, 0]}, "position": {"0.00": [0, 0, 0], "0.90": [0, 9, 0], "1.80": [0, 2, 0], "2.70": [0, 10, 0], "3.60": [0, 0, 0]}}, 'cabeca': ts([(.9, (-22, 0, 14)), (1.8, (10, 0, -14)), (2.7, (-22, 0, 10)), (3.6, Z)]), 'braco_d0': ts([(.6, (-120, 0, -30)), (1.5, (-30, 0, -84)), (2.6, (-160, 0, -10)), (3.6, Z)]), 'braco_e0': ts([(.6, (-30, 0, 84)), (1.5, (-150, 0, 14)), (2.6, (-40, 0, 80)), (3.6, Z)]), 'braco_d1': ts([(1.2, (-60, 0, -70)), (2.4, (-20, 0, -40)), (3.6, Z)]), 'braco_e1': ts([(1.2, (-20, 0, 40)), (2.4, (-60, 0, 70)), (3.6, Z)])}),
     'olhar': A(3.0, {'cabeca': ts([(.5, (14, 34, 10)), (1.3, (12, 34, 12)), (1.8, (8, -36, -10)), (2.5, (8, -34, -12)), (3, Z)]), 'tronco': ts([(.5, (8, 14, 0)), (1.8, (8, -14, 0)), (3, Z)]), 'mandibula': ts([(1.3, Z), (1.45, (18, 0, 0)), (1.6, Z)])}),
     'escudo': A(.9, {'tronco': ts([(.12, (26, 0, 0)), (.5, (24, 0, 0)), (.9, Z)]), **par(0, dict(braco=[(.12, (-86, 40, 0)), (.5, (-84, 38, 0)), (.9, Z)], ante=[(.12, (-20, 0, 46)), (.5, (-20, 0, 44)), (.9, Z)]))}),
     'abraco': A(.6, {'tronco': R((0, Z), (.6, (46, 0, 0))), 'cabeca': R((0, Z), (.6, (-10, 0, 0))), 'mandibula': R((0, Z), (.6, (-7, 0, 0))), **{k: {"rotation": {t: v for t, v in q['rotation'].items()}} for j, a in ((0, 40), (1, 52)) for k, q in par(j, dict(braco=[(.6, (-74, a, 6))], ante=[(.6, (-10, 0, 52))])).items()}}, True),
     'sumir': A(.9, {'raiz': {"scale": {"0.00": [1, 1, 1], "0.30": [1.1, 1.16, 1.1], "0.90": [.01] * 3}}, 'voo': {"rotation": {"0.00": [0, 0, 0], "0.90": [0, 420, 0]}}}, True)}
