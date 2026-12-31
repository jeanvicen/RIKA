"""As duas outras furias, vestidas no corpo dele do nivel 1 ao 9: a serpente sobe pelos pes ate a cintura; o oni desce dos ombros ate as garras. O rosto fica livre."""
import math
from geo import *
import cauda2, corpos
from corpos import corno, bola, fogo, TROCA_SERPE
from deuses2 import onda
from raposa import loft
L = 'q.life_time'; G, Co, A_, S_, P_ = ['v.nj_' + k for k in 'gcasp']
ALTO = (0, 0, 0, 0, 2, 3, 4, 6, 8, 11)          # quanto o corpo dele sobe em cada nivel sem pernas
SEGS = (0, 0, 0, 0, 7, 9, 11, 13, 15, 17); NOS = 9
PRE_S = cauda2.PRE + corpos.corda_giro(NOS, 3.2)
def _base(nome, pos, larg=10, alt=8): g = Geo(nome, pos, larg, alt, 1.5, None); g.osso('root'); return g, {}
def _ossos(g, *nomes):
    for n in nomes: g.osso(n, None, ESPINHA[n][1])
def _crista(g, an, o, c, larg, comp, t, sobe, f, nome): q = g.osso(nome, o, c); g.cubo(q, (c[0] - larg / 2, c[1], c[2]), (larg, comp, 0), t, rot=(sobe, 0, 0), piv=c); an[q] = {"rotation": [onda(96, f, 8), 0, onda(70, f * 1.3, 6)]}
def serpe(pos, n):
    g, an = _base(f'furia_s{n}', pos, 14, 8); _ossos(g, 'body', 'head', 'rightArm', 'leftArm', 'rightLeg', 'leftLeg'); e, d, v = 'esc_noite', 'esc_dorso', 'ventre_rubro'
    if n < 4:       # os pes, depois as canelas, depois a perna toda viram couro de cobra
        alto = (0, 4.6, 8, 11.6)[n]
        for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
            x = s * 1.95; loft(g, b, [(alto, 0, 2.55, 2.55, e, x), (alto * .6, 0, 2.8, 2.8, e, x), (2, -.2, 2.7, 2.8, e, x), (.1, -.6, 2.6, 3.2, e, x)], 10, tampa=(0, 1)); loft(g, b, [(1.6, -2, 2, 1.3, d, x), (1, -4.4, 1.7, .9, d, x), (.5, -6, .5, .4, d, x)], 8)
            for k in range(1 + n): y = 1.6 + k * (alto - 2) / (1 + n); _crista(g, an, b, (x + s * 2.3, y, 1), 2.6, 4 + n * .5, 'petala_noite', 50, k * 60 + s * 40, f'barb{s + 1}{k}'); g.idx[f'barb{s + 1}{k}']['rotation'] = [0, s * 60, 0]
        if n > 1:       # uma cauda curta nasce no fim das costas
            ant = 'body'; y, z = 12.6, 2.; sg = 4 + n * 2
            for k in range(sg): u = k / sg; r = lambda t: (1.5 + n * .3) * (1 - t ** 1.4) + .1; o = g.osso(f'rabicho{k}', ant, (0, y, z), (28 if k == 0 else -5, 0, 0)); g.cano(o, (0, y, z), (0, y, z + 3.4), r(u), r(u + 1 / sg), e, 9, barriga=v); g.cubo(o, (0, y + r(u) * .7, z), (0, 2, 3.4), 'petala_noite'); an[o] = {"rotation": [onda(110, -k * 42, 5), f"{onda(84, -k * 44, 9)}+{Co}*math.sin({L}*420-{k * 50})*7", 0]}; z += 3.2; ant = o
    else:           # da cintura para baixo ele e serpente
        h, N_ = ALTO[n], SEGS[n]; R = 4.3 + n * .16; g.osso('cobra', 'root', (0, 12, 0)); an['cobra'] = {"rotation": [f"math.sin({L}*74)*2.4+{Co}*-7+{G}*6", f"math.sin({L}*92+40)*5+{Co}*math.sin({L}*430+40)*7", f"math.sin({L}*92+90)*3.2+{Co}*math.sin({L}*430+90)*5"]}
        # o tronco dela sobe do chao ate o quadril dele
        loft(g, 'cobra', [(13.4, .1, 4.5, 2.7, e), (11.6, .2, 4.4, 3.1, e), (8, 1, 4.2, 3.8, e), (3 - h * .4, 2, R * .98, R * .96, e), (-h * .8, 2.4, R * 1.04, R * 1.02, e), (R * .55 - h, 3.4, R * 1.06, R * .98, e)], 14, tampa=(0, 1))
        for k in range(5): y = 10.8 - k * (9 + h) / 5; g.cubo('cobra', (-2.5, y - 1.8, -3.2 + k * .9 - (.5 if k else 0)), (5, (9 + h) / 5 + .1, .7), v)
        for s in (-1, 1): [_crista(g, an, 'cobra', (s * 4.2, 13 - k * 1.7, .4), 4.4, 5.6 + n * .25, 'petala_noite', 0, k * 50 + s * 30, f'quadril{s + 1}{k}') or g.idx[f'quadril{s + 1}{k}'].update(rotation=[24, s * -10, s * -(112 + k * 20)]) for k in range(3)]
        ant = 'cobra'; y, z = R * .92 - h, 3.; P = 4.6 + n * .1; rr = lambda t: R * 1.05 * (1 - max(0, t - .12) ** 1.5 * 1.18) + .12
        for k in range(N_):
            u, w = k / N_, (k + 1) / N_; o = g.osso(f'gomo{k}', ant, (0, y, z)); y1 = y - (rr(u) - rr(w)) * .9; g.cano(o, (0, y, z), (0, y1, z + P * 1.14), rr(u), max(.1, rr(w)), e, 12, ey=.94, barriga=v); g.cubo(o, (-rr(u) * .34, y + rr(u) * .86, z), (rr(u) * .68, .4, P), d); g.cubo(o, (0, y + rr(u) * .7, z), (0, 2.4 + n * .22 - u * 1.6, P * 1.2), 'petala_noite', rot=(-14, 0, 0), piv=(0, y + rr(u), z))
            no = k * NOS // N_ + 1; par = sum(1 for q in range(N_) if q * NOS // N_ + 1 == no); fz = r3(k * 360 / 8.5); amp = r3(14 + 9 * u if k else 6)
            lado_ = f"math.sin({L}*92-{fz})*{amp}+math.sin({L}*37-{r3(k * 21)})*{r3(3 + 4 * u)}"; corre = f"{Co}*math.sin({L}*430-{fz})*{r3(12 + 8 * u if k else 5)}-{Co}*math.sin({L}*92-{fz})*{r3(amp * .8)}"
            an[o] = {"rotation": [f"math.sin({L}*74-{r3(k * 33)})*{r3(1.6 + 3.4 * u)}+{P_}*{r3(-7 * u)}+{Co}*math.sin({L}*430-{r3(fz + 90)})*{r3(1 + 2 * u)}", f"v.cg{no}/{par}+{lado_}+{corre}+{G}*{r3(16 + 10 * u) if k > 1 else 0}", f"math.sin({L}*92-{r3(fz + 60)})*{r3(3 + 5 * u)}+{Co}*math.sin({L}*430-{r3(fz + 60)})*5"]}; y = y1; z += P; ant = o
        for i in range(5): a = i * 72; q = g.osso(f'leque{i}', ant, (0, y, z), (0, 0, a)); g.cubo(q, (-1.6, y, z), (3.2, 0, 6 + n * .4), 'petala_noite', rot=(-30, 0, 0), piv=(0, y, z)); an[q] = {"rotation": [onda(120, i * 70, 10), 0, 0]}
    if n >= 5:      # escamas nos antebracos
        for s, b in ((-1, 'rightArm'), (1, 'leftArm')): x = s * 6; top = 17 if n < 7 else 21; loft(g, b, [(top, 0, 2.7, 2.7, e, x), (15, 0, 2.95, 2.95, e, x), (12.4, 0, 2.7, 2.7, e, x)], 10, tampa=(0, 0)); [corno(g, b, (x + i * 1.2, 12.4, -1.6), [(i * .3, -1.6, -.6), (0, -1.4, -.8)], .55, 'osso', 5) for i in (-1, 0, 1)]; _crista(g, an, b, (x + s * 2.6, 13.4, .6), 3, 6, 'petala_noite', 0, s * 70, f'nadadeira{s + 1}'); g.idx[f'nadadeira{s + 1}']['rotation'] = [10, s * 70, s * -18]
    if n >= 6:      # capuz de naja atras dos ombros, longe do rosto
        for s in (-1, 1):
            for k in range(3): c = (s * 1.4, 22.6 - k * 2.4, 2.3); _crista(g, an, 'body', c, 6.4, (11 + n * .8) * (1 - k * .16), 'petala_noite', 0, k * 45 + s * 30, f'capuz{s + 1}{k}'); g.idx[f'capuz{s + 1}{k}']['rotation'] = [-10, s * -8, s * -(24 + k * 30)]; an[f'capuz{s + 1}{k}']['rotation'][1] = f"{s}*({onda(64, k * 40, 6)}+{Co}*14-{S_}*26-{G}*10)"
        for k in range(5): corno(g, 'body', (0, 23 - k * 2.2, 2.2), [(0, 1.2, 1.8), (0, 1.4, 1)], .9 - k * .08, d, 6)
    if n >= 8:
        for s in (-1, 1): corno(g, 'head', (s * 2.4, 31.6, 1.4), [(s * 1, 1.6, 1.6), (s * .8, 1.2, 2.6), (s * .1, .4, 2.6)], .95, d, 7); [_crista(g, an, 'head', (s * (1 + k), 31.8, 2.2 + k * .5), 2.6, 5 - k * .6, 'petala_noite', -50, k * 60, f'tiara{s + 1}{k}') for k in range(2)]
    return g, an
def oni(pos, n):
    g, an = _base(f'furia_o{n}', pos, 10, 8); _ossos(g, 'body', 'head', 'rightArm', 'leftArm', 'rightLeg', 'leftLeg'); q, f_ = 'pele_oni', 'pele_oni2'; k_ = .5 + n * .075
    for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
        x = s * 6; topo = min(24.6, 13.6 + n * 1.5); loft(g, b, [(topo, 0, 2.6 + n * .05, 2.6 + n * .05, q, x), ((topo + 12.4) / 2, 0, 2.9 + n * .1, 2.9 + n * .1, q, x), (12.4, 0, 2.7 + n * .07, 2.7 + n * .07, q, x)], 10, tampa=(1 if n > 6 else 0, 1))
        for i in range(2 + n // 4): _crista(g, an, b, (x + s * 2.4, 13.6 + i * 2.2, .6 - i * .5), 3.4, 5 + n * .35, 'petala_fogo', 24, i * 80 + s * 50, f'chama{s + 1}{i}'); g.idx[f'chama{s + 1}{i}']['rotation'] = [0, s * 90, s * (18 + i * 14)]; an[f'chama{s + 1}{i}'] = {"rotation": [f"{onda(210, i * 90 + s * 40, 13)}-{Co}*26", 0, onda(150, i * 70, 12)]}
        for i in range(4): t = (i - 1.5) * 1.35; corno(g, b, (x + t, 12.6, -1.2 + abs(i - 1.5) * .4), [(t * .12, -1.6 - n * .16, -.5), (t * .06, -1.4 - n * .2, -1.1)], .62 + n * .035, 'osso', 6)
        if n >= 3: g.cano(b, (x, 17.4, 0), (x, 15, 0), 3.5 + n * .06, 3.3 + n * .06, 'ouro', 10)
        if n >= 4: [corno(g, b, (x + s * (.6 + k * .6), 23.6 - k * 1.7, 0), [(s * (1.2 + k * .5), 1.6 + n * .16, .4), (s * (.6 + k * .5), 1.8 + n * .2, .6)], 1.05 - k * .12, 'osso', 6) for k in range(1 + (n > 5) + (n > 7))]
        # so os chifres, no alto da cabeca, por cima do cabelo
        corno(g, 'head', (s * 2.3, 31.4, -1.4), [(s * .9, 1.2 + n * .2, -.6), (s * .5, 1.2 + n * .26, -.2), (s * -.3, 1 + n * .26, .4), (s * -.5, .7 + n * .16, .6)], .7 + n * .075, q if n > 4 else 'osso', 7)
        if n >= 6: l = 'rightLeg' if s < 0 else 'leftLeg'; xl = s * 1.95; loft(g, l, [(9 if n < 8 else 12, 0, 2.65, 2.65, q, xl), (5, .1, 2.9, 3, q, xl), (.6, -.4, 2.7, 3.2, q, xl)], 10, tampa=(0, 1)); [corno(g, l, (xl + i * 1.2, .9, -2.6), [(i * .2, -.2, -1.4), (0, -.4, -1.4)], .62, 'osso', 5) for i in (-1, 0, 1)]
    if n >= 2:
        for k in range(min(6, n)): o = g.osso(f'dorso{k}', 'body', (0, 23 - k * 2, 2.2)); corno(g, o, (0, 23 - k * 2, 2), [(0, 1.4 + n * .1, 1.6 + n * .1), (0, 1.4 + n * .12, .9)], .9 + n * .03, q, 6); an[o] = {"rotation": [f"{onda(90, k * 45, 6)}+{S_}*20", 0, 0]}
    if n >= 5: loft(g, 'body', [(22.4, 0, 4.7, 2.9, f_), (19.6, 0, 4.8, 3, f_), (17, 0, 4.5, 2.7, f_)], 12, tampa=(0, 0)); [g.haste('body', (s * 3.6, 22, -2.95), (s * .6, 18.4, -3.05), .7, 'luz_rubra') for s in (-1, 1)]
    if n >= 7:      # brasas que sobem das costas e dos punhos
        for i in range(3): c = ((i - 1) * 3.4, 20.6 - abs(i - 1) * 1.4, 2.8); fogo(g, an, g.osso(f'brasa{i}', 'body', c, (-56, 0, (i - 1) * -16)), f'fogo{i}_', c, 3.4, 5 + n * .7, 'fogo_a', 3, 320)
        for s, b in ((-1, 'rightArm'), (1, 'leftArm')): fogo(g, an, b, f'punho{s + 1}_', (s * 6, 17.6, 1.6), 3, 5.4, 'fogo_a', 3, 340)
    if n >= 8:      # um segundo par de bracos rasga as costas
        for s in (-1, 1):
            a = g.osso(f'extra{s + 1}', 'body', (s * 3.4, 19.6, 1.6), (0, 0, s * 78)); x = s * 3.6; loft(g, a, [(20.6, 1.6, 2, 2, q, x), (16, 1.6, 2.4, 2.4, q, x), (12.4, 1.6, 1.7, 1.7, q, x)], 9); b = g.osso(f'extrab{s + 1}', a, (x, 12.8, 1.6), (-58, 0, s * -40)); loft(g, b, [(13.4, 1.6, 1.7, 1.7, q, x), (10.4, 1.6, 2.2, 2.2, q, x), (5.6, 1.6, 1.5, 1.5, q, x)], 9); bola(g, b, (x, 4.8, 1.6), (1.9, 1.6, 1.6), q, 8); [corno(g, b, (x + i * 1.1, 4, 1), [(i * .3, -1.8, -.6), (0, -1.8, -1)], .62, 'osso', 5) for i in (-1.2, -.4, .4, 1.2)]
            an[a] = {"rotation": [f"{onda(70, s * 60, 9)}-{S_}*70+{Co}*20", f"{s}*({onda(54, 40, 8)}-{S_}*20)", f"{s}*{onda(62, 90, 7)}"]}; an[b] = {"rotation": [f"{onda(70, s * 60 - 60, 12)}+{S_}*34", 0, 0]}
    return g, an
def nascer(g):
    """tudo que e novo brota, passa do tamanho e assenta"""
    B = {}
    for i, b in enumerate(x for x in g.o if x['name'] not in ESPINHA and x['name'] != 'root' and x.get('parent') in (*ESPINHA, 'cobra', 'root')): t = min(.5, .03 * i); B[b['name']] = {"scale": {"0.0": [.01] * 3, f"{t + .02:.2f}": [.01] * 3, f"{t + .32:.2f}": [1.2, 1.2, 1.25], f"{t + .48:.2f}": [.94] * 3, f"{t + .62:.2f}": [1, 1, 1]}}
    return {"loop": "hold_on_last_frame", "animation_length": 1.2, "bones": B or {'root': {"scale": 1}}}
def tudo(pos): return {**{f's{i}': serpe(pos, i) for i in range(1, 10)}, **{f'o{i}': oni(pos, i) for i in range(1, 10)}}
