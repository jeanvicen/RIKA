"""O que protege o jogador o tempo todo, com ou sem furia: petalas em orbita, flor-escudo, galhos vivos, cupula e leque de laminas."""
import math, random
from geo import *
P = "q.property('njsakura:modo')"       # 0 calma  1 alerta (perigo perto)  2 tempestade (ordem dele)
def novo(F, n, l=6, a=6, o=1): g = Geo(n, F['pos'], l, a, o); g.osso('raiz'); an = {}; F[n] = (g, an); return g, an
def petala_curva(g, o, c, w, h, t, giro=0):
    """uma petala de sakura com volume: base, meio mais largo e as duas pontinhas"""
    x, y, z = c; g.cubo(o, (x - w * .28, y, z - .4), (w * .56, h * .34, .8), 'petalas_escuras'); g.cubo(o, (x - w / 2, y + h * .3, z - .4), (w, h * .46, .8), t); g.cubo(o, (x - w * .46, y + h * .72, z - .35), (w * .4, h * .28, .7), 'petalas_brancas' if t == 'petalas_claras' else 'petalas_claras'); g.cubo(o, (x + w * .06, y + h * .72, z - .35), (w * .4, h * .28, .7), 'petalas_brancas' if t == 'petalas_claras' else 'petalas_claras')
def tudo(pos):
    F = {'pos': pos}; R = random.Random(21); L = 'q.life_time'
    # ---- petalas da guarda: tres aneis cruzados + duas fitas em espiral + flores que respiram
    g, an = novo(F, 'guarda_petalas', 9, 7, 1.2); g.osso('tudo', 'raiz', (0, 16, 0)); an['tudo'] = {"scale": [f"1+({P}==1?-0.12:({P}==2?0.9:0))+math.sin({L}*70)*0.05"] * 3}
    for a, (incl, n, r, v) in enumerate(((16, 12, 21, 62), (-34, 10, 25, -78), (62, 9, 29, 54))):
        e = g.osso(f'eixo{a}', 'tudo', (0, 16, 0), (incl, a * 60, 0)); an[e] = {"rotation": [f"math.sin({L}*24+{a * 90})*12", f"{L}*{v / 4:.0f}", 0]}; o = g.osso(f'anel{a}', e, (0, 16, 0)); an[o] = {"rotation": [0, f"{L}*{v}+{P}*{L}*{v * 2}", 0]}
        for i in range(n):
            b = g.osso(f'a{a}_{i}', o, (0, 16, 0), (0, i * 360 / n, 0)); q = g.osso(f'a{a}_{i}p', b, (0, 16, -r)); s = R.uniform(2.4, 4); t = 'flor' if i % 4 == 0 else 'petala' if i % 3 else 'espalhadas'
            g.centro(q, (0, 16, -r), (s, s, 0), t, rot=(0, 20, 0)); an[q] = {"rotation": [f"{L}*{R.randint(60, 190)}", f"{L}*{R.randint(40, 130)}", R.randint(0, 90)], "position": [0, f"math.sin({L}*90+{i * 61})*2.6", f"math.sin({L}*64+{i * 83})*2.2"]}
    for d in (0, 1):
        o = g.osso(f'espiral{d}', 'tudo', (0, 0, 0), (0, d * 180, 0)); an[o] = {"rotation": [0, f"{L}*150", 0]}
        for i in range(12): b = g.osso(f'e{d}_{i}', o, (0, 0, 0), (0, i * -26, 0)); q = g.osso(f'e{d}_{i}p', b, (0, i * 2.9, -15 + abs(i - 5.5) * .7)); s = 2.8 * math.sin((i + 1) / 13 * math.pi) + .6; g.centro(q, (0, i * 2.9, -15 + abs(i - 5.5) * .7), (s, s, 0), 'petala' if i % 2 else 'penugem'); an[q] = {"rotation": [f"{L}*{80 + i * 9}", f"{L}*{120 - i * 7}", 0], "position": [0, f"math.sin({L}*110+{i * 34})*1.6", 0]}
    # ---- flor-escudo: abre entre ele e quem bate, petala por petala, e trinca de luz
    g, an = novo(F, 'flor_escudo', 8, 8, 1); g.osso('flor', 'raiz', (0, 0, 0)); an['flor'] = {"rotation": [0, 0, f"{L}*34"], "scale": f"math.min(1,{L}*5)*(1+math.max(0,0.3-{L})*0.8)"}
    for c, (n, r, w, h, t, z, ab) in enumerate(((5, 5, 15, 19, 'petalas_claras', 2, 14), (5, 4, 12, 14, 'petalas', -.5, 30), (6, 2.6, 7, 9, 'petalas_brancas', -2.6, 48))):
        for i in range(n): b = g.osso(f'c{c}_{i}', 'flor', (0, 0, z), (0, 0, i * 360 / n + c * 36)); q = g.osso(f'c{c}_{i}p', b, (0, r, z)); petala_curva(g, q, (0, r, z), w, h, t); an[q] = {"rotation": [f"-{ab}-math.max(0,1-math.max(0,{L}*4-{i * .16 + c * .2:.2f}))*{96 - ab}+math.sin({L}*120+{i * 60})*4", 0, 0]}
    g.centro('flor', (0, 0, -3.6), (6, 6, 2.4), 'ouro'); [g.cubo('flor', (-.35, 0, -7), (.7, 5.4, .7), 'luz_branca', rot=(24, 0, i * 45), piv=(0, 0, -4)) for i in range(8)]
    o = g.osso('halo', 'raiz', (0, 0, 5)); g.centro(o, (0, 0, 5), (60, 60, .02), 'aro'); an[o] = {"rotation": [0, 0, f"{L}*-70"], "scale": f"0.5+math.min(1,{L}*4)*0.6+math.sin({L}*300)*0.02"}
    # ---- galhos vivos: brotam do chao em volta e se curvam por cima dele, floridos
    g, an = novo(F, 'galhos_guarda', 8, 7, 1.4)
    for i in range(9):
        b = g.osso(f'g{i}', 'raiz', (0, 0, 0), (0, i * 40, 0)); ant, y, z = b, 0, -20
        for k in range(5):
            o = g.osso(f'g{i}_{k}', ant, (0, y, z), (10 if k == 0 else 0, 0, 0)); e = 3.4 - k * .55; g.cubo(o, (-e / 2, y - .6, z - e / 2), (e, 10, e), ('casca', 'casca', 'casca_flor', 'casca_flor', 'casca_clara')[k]); y += 9.2
            an[o] = {"rotation": [f"math.clamp({L}*3.2-{k * .22 + i * .04:.2f},0,1)*{(0, -16, -27, -34, -36)[k]}+math.sin({L}*70+{i * 40 + k * 30})*2.4", 0, f"math.sin({L}*52+{i * 47 + k * 40})*3"]} if k else {"position": [0, f"-50*math.max(0,1-{L}*3.4+{i * .05:.2f})", 0]}
            if k > 1: [g.centro(o, (R.uniform(-3, 3), y - R.uniform(1, 7), z + R.uniform(-2.4, 2.4)), (R.uniform(3, 5.4),) * 3, ('petalas', 'petalas_claras')[j % 2], rot=(R.uniform(0, 80), R.uniform(0, 80), 0)) for j in range(k + 1)]; g.centro(o, (0, y - 4, z + 3), (5, 5, .02), 'flor')
            ant = o
    # ---- cupula: gomos de petala que fecham de baixo para cima e giram em sentidos trocados
    g, an = novo(F, 'cupula_petalas', 12, 9, 2)
    for a in range(5):
        ang = a * 19; r = 50 * math.cos(math.radians(ang)); y = 50 * math.sin(math.radians(ang)); n = (16, 15, 13, 9, 5)[a]; o = g.osso(f'n{a}', 'raiz', (0, 0, 0)); an[o] = {"rotation": [0, f"{L}*{(26, -34, 42, -52, 64)[a]}", 0], "scale": f"math.clamp({L}*5-{a * .45:.2f},0.01,1)*(1+math.sin({L}*110-{a * 50})*0.018)"}
        for i in range(n): b = g.osso(f'n{a}_{i}', o, (0, 0, 0), (0, (i + a * .5) * 360 / n, 0)); q = g.osso(f'n{a}_{i}p', b, (0, y, -r)); w = 6.283 * r / n * .92; g.cubo(q, (-w / 2, y, -r), (w, 17, .02), ('penugem', 'petalas_claras', 'espalhadas', 'penugem')[(i + a) % 4], rot=(-ang - 8, 0, 0), piv=(0, y, -r)); (g.centro(q, (0, y + 8, -r - .6), (8, 8, .02), 'flor', rot=(-ang - 8, 0, 0)) if (i + a) % 3 == 0 else None)
    # ---- leque de laminas de petala as costas, prontas para voar
    g, an = novo(F, 'leque_laminas', 9, 7, 2); g.osso('leque', 'raiz', (0, 20, 12)); an['leque'] = {"position": [0, f"math.sin({L}*80)*1.6", 0]}
    for i in range(9):
        b = g.osso(f'l{i}', 'leque', (0, 20, 12), (0, 0, (i - 4) * 24)); q = g.osso(f'l{i}p', b, (0, 34, 12)); g.cubo(q, (-1.4, 26, 11.8), (2.8, 17, .5), 'lamina_sakura'); g.cubo(q, (-2.4, 24, 11.6), (4.8, 3, .9), 'petalas'); g.centro(q, (0, 25.4, 11.4), (5, 5, .02), 'flor')
        an[b] = {"rotation": [0, 0, f"{(4 - i) * 24}*(1-math.min(1,{L}*4))+math.sin({L}*60+{i * 40})*3"]}; an[q] = {"position": [0, f"math.sin({L}*130+{i * 40})*2", 0]}
    del F['pos']; return F
