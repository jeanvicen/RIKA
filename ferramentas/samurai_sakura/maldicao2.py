"""A Maldicao Florida: um espirito de cerejeira, comprido e solto no ar. Mascara de porcelana, galhada em flor, quatro bracos e cauda com fisica de corda."""
import math
from geo import *
import deuses2 as D, fisica
from corpos import titan, face, bola, cabelo, coroa, fogo, corno, petalona, sen, cos
from criaturas import galhada, petalas_soltas
from deuses2 import onda, mais
from raposa import loft, fiapos
L = 'q.life_time'; NOS = 7
PRE = ["v.nj_s=0;", "v.nj_k=0;", "v.nj_n=0;"] + fisica.corda(NOS, .62, torce=38, sobe=30, solta=9)
def modelo(pos):
    g = Geo('maldicao', pos, 34, 26, 6); an = {}; g.osso('raiz'); g.osso('voo', 'raiz', (0, 24, 0)); an['voo'] = {"position": [0, onda(62, 0, 2.6), 0], "rotation": [f"{onda(62, 80, 3)}+math.clamp(v.cbate*2,-12,12)", "v.cvira*0.12", f"{onda(41, 0, 3)}-v.cvira*0.34"]}
    c = titan(g, an, 'casca_flor2', 1.16, ((0, 12), (7, 34)), pernas=False, garra='osso', comp=1.42, cintura=.74, pai='voo'); an['quadril'] = {"rotation": [onda(62, -40, 3), 0, 0]}
    # costelas de galho e o coracao aceso no peito
    for s in (-1, 1): [g.cano('tronco', (s * 6.4, 37 - k * 2.6, -1), (s * 1.2, 35.6 - k * 2.8, -5.8), .8, .3, 'osso', 6) for k in range(4)]
    o = g.osso('coracao', 'tronco', (0, 34.6, -5.2)); bola(g, o, (0, 34.6, -5), (2, 2.3, 1.4), 'luz_rosa', 8); g.centro(o, (0, 34.6, -6.2), (6, 6, 0), 'flor'); an[o] = {"scale": f"1+math.pow(math.abs(math.sin({L}*70)),6)*0.35"}
    # cabeca: mascara, galhada, cabeleira e uma boca que se abre por baixo da mascara
    g.idx[c]['pivot'] = [0, 46, 0]; an[c] = {"rotation": [f"-4+{onda(58, 30, 4)}", f"{onda(37, 0, 9)}+v.cvira*0.3", onda(29, 60, 5)]}; bola(g, c, (0, 51.6, .6), (5.2, 6.4, 5.4), 'casca_flor2', 13); face(g, c, (0, 51.8, -.4), (5.6, 6.8, 5.8), 'mascara_flor', 70, (-46, 70))
    for s in (-1, 1): g.centro(c, (s * 2.5, 51.9, -6), (2.4, .8, .5), 'luz_rosa', rot=(0, s * -20, s * 18)); galhada(g, c, (s * 3.4, 57, .6), s, 1.12, 'casca_flor2'); corno(g, c, (s * 4.8, 47.6, -2.6), [(s * 1.4, -.6, -1.6), (s * .2, 1.8, -1.8), (s * -.4, 2.4, -.4)], .8, 'osso')
    m = g.osso('mandibula', c, (0, 47.4, .4)); loft(g, m, [(47.2, 1, 4.4, 1.6, 'casca_flor2'), (45.6, -3, 3.9, 2.2, 'casca_flor2'), (45.4, -6.4, 2.6, 1.5, 'casca_flor2')], 10); g.cubo(m, (-3.4, 45.8, -7), (6.8, 3.4, 0), 'gengiva', rot=(10, 0, 180), piv=(0, 47, -7)); [g.cubo(m, (s * 3.6, 45.8, -6.4), (0, 3, 5.6), 'gengiva', rot=(180, 0, 0), piv=(s * 3.6, 47, -3.6)) for s in (-1, 1)]; g.cubo(m, (-2.8, 46.9, -6.4), (5.6, .2, 6.4), 'boca'); g.cubo(c, (-3.5, 45.4, -6.2), (7, 2.8, 0), 'gengiva'); an[m] = {"rotation": [f"7+{onda(66, 0, 5)}", 0, 0]}
    cabelo(g, an, c, (0, 56.4, 1.4), 5, 9, 34, 'mecha_sakura', 70, 290, -58, 6.4, 72)
    # gola de petalas enormes e capa que respira
    coroa(g, an, 'tronco', 'gola', (0, 42.4, 1.2), 11, 9, 14, 'petala_grande', 52, 64, 6, 0, 58); coroa(g, an, 'tronco', 'golab', (0, 41.6, 1.6), 9, 11, 19, 'petala_grande', 80, 52, 7, 20, 40)
    for k in range(3): coroa(g, an, 'quadril', f'saia{k}_', (0, 25 - k, 0), 9, 8.4 + k, 13 + k * 5, 'petala_grande', 180 - (30 + k * 16), 56, 7, k * 20)
    # auras: uma roda de petalas atras das costas e aneis soltos
    for i in range(14): o = g.osso(f'aureola{i}', 'tronco', (0, 46, 8), (0, 0, i * 360 / 14)); g.cubo(o, (-3.4, 60 + (i % 2) * 3, 8 + (i % 2) * .3), (6.8, 12, 0), 'petala_grande'); an[o] = {"rotation": [onda(70, i * 50, 6), 0, f"{L}*13"], "scale": f"1+{onda(80, i * 51, .08)}"}
    for i in range(8): a = i * 45; o = g.osso(f'lanterna{i}', 'raiz', (0, 30, 0), (0, a, 0)); q = g.osso(f'lanternaf{i}', o, (0, 24 + (i % 4) * 9, -24 - (i % 2) * 5)); p = g.idx[q]['pivot']; bola(g, q, tuple(p), (1.7, 1.9, 1.7), 'luz_rosa', 7); [petalona(g, q, (p[0], p[1] - 1.6, p[2]), 4, 5, 'petala_grande', 24, r) for r in range(0, 360, 72)]; an[o] = {"rotation": [0, f"{L}*{22 + (i % 2) * 9}", 0]}; an[q] = {"position": [0, onda(56, i * 67, 5), 0], "rotation": [0, f"{L}*70", 0]}
    for s, n in ((-1, 'd'), (1, 'e')):
        for b in (0, 1): h = f'ante_{n}{b}'; p = g.idx[h]['pivot']; o = g.osso(f'manga{n}{b}', h, p); [petalona(g, o, (p[0], p[1] - 1, p[2] + .6), 7, 13, 'petala_grande', 180 - 28, r) for r in range(0, 360, 60)]; an[o] = {"rotation": [onda(74, b * 70, 6), 0, onda(60, b * 50 + 40, 6)]}
        bola(g, 'tronco', (s * 8.6, 41, .8), (4.4, 4, 4.4), 'petalas', 9); [petalona(g, 'tronco', (s * 8.6, 42, .8), 6, 8, 'petala_grande', 40, r) for r in range(0, 360, 60)]
        f = 0 if s < 0 else 100
        for b in (0, 1): mais(an, f'braco_{n}{b}', (onda(48, f + b * 70, 14), f"{s}*{onda(39, f + b * 50, 12)}", f"{s}*({onda(44, f + b * 60, 10)}+6)")); mais(an, f'ante_{n}{b}', (onda(48, f + b * 70 - 60, 18), 0, onda(40, f, 9)))
    # a cauda: some em petalas; dobra por onde ela passou
    ant = 'quadril'; y, z = 21., .6; P = 9.92
    for k in range(NOS * 2 - 2):
        u = k / (NOS * 2 - 2); r = lambda t: 4.6 * (1 - t) ** .8 + .25; o = g.osso(f'cauda{k}', ant, (0, y, z), ((-68, 7, 8, 9, 9, 8, 6)[k] if k < 7 else 3, 0, 0)); c_ = P / 2; g.cano(o, (0, y, z), (0, y, z + c_ * 1.1), r(u), r(u + 1 / (NOS * 2 - 2)), 'casca_flor2' if u < .6 else 'petalas', 10)
        for j in range(4): q = g.osso(f'franja{k}{j}', o, (0, y, z), (0, 0, j * 90 + k * 40)); g.cubo(q, (-2.6 * (1.2 - u), y + r(u) * .7, z), (5.2 * (1.2 - u), 0, 9), 'petala_grande' if k % 2 else 'mecha_sakura', rot=(-22, 0, 0), piv=(0, y + r(u), z)); an[q] = {"rotation": [onda(88, k * 40 + j * 80, 8), 0, 0]}
        no = min(NOS, k // 2 + 1); an[o] = {"rotation": [f"v.ci{no}/2+{onda(58, -k * 36, r3(3 + 4 * u))}", f"v.cg{no}/2+{onda(46, -k * 38, r3(4 + 8 * u))}", 0]}; z += c_; ant = o
    petalas_soltas(g, an, 'raiz', (0, 34, 0), 34, 16, 'petala', 3.4, 46, 20); return g, D.troca_soco(an)
def golpes():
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
