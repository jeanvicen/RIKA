"""O que o Vazio e os Tensen poem no mundo: rocha em brasa, arvore de espinhos em chamas, o manto de fogo que nao queima nada, a roda do Tao e a peonia que devora."""
import math, random
from geo import *
from corpos import bola, fogo, corno
from vestes import onda
L = 'q.life_time'; NASCE = f"math.min(1,0.05+{L}*5)"
def _novo(n, pos, l=8, a=8, o=2): g = Geo(n, pos, l, a, o); g.osso('raiz'); return g, {}
def rocha(pos):
    """rocha arrancada do chao, rachada de brasa, com a labareda puxada para tras"""
    g, an = _novo('rocha_fogo', pos, 10, 10, 0); g.osso('gira', 'raiz', (0, 0, 0)); an['gira'] = {"rotation": [f"{L}*140", f"{L}*95", 0]}; r = random.Random(5); bola(g, 'gira', (0, 0, 0), (9, 8, 8.6), 'rocha_quente', 9)
    for i in range(13): a, b = r.uniform(0, math.tau), r.uniform(-1.2, 1.2); c = (math.cos(a) * math.cos(b) * 7, math.sin(b) * 6.6, math.sin(a) * math.cos(b) * 7); k = r.uniform(4, 7); g.centro('gira', c, (k, k * .8, k), 'rocha_quente', rot=(r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))
    for i in range(5): a = i * 72; q = math.radians(a); o = g.osso(f'lab{i}', 'raiz', (math.cos(q) * 6, math.sin(q) * 6, 2), (-62, 0, a - 90)); fogo(g, an, o, f'l{i}_', (math.cos(q) * 6, math.sin(q) * 6, 2), 9, 20, 'fogo_vazio', 3, 330)
    fogo(g, an, 'raiz', 'topo', (0, 3, 0), 12, 22, 'fogo_vazio', 5, 300); return g, an
def arvore(pos):
    """arvore seca que rasga o chao, cheia de espinhos, ja pegando fogo. Cresce para a frente (dir), entao serve de pe ou como arma"""
    g, an = _novo('arvore_fogo', pos, 26, 26, 6); g.osso('mira', 'raiz', (0, 0, 0)); an['mira'] = {"rotation": ["-q.property('njsakura:inclina')", 0, 0], "scale": [NASCE, NASCE, f"math.min(1,0.02+{L}*4)*(1+math.sin(math.clamp({L}*4,0,1)*180)*0.18)"]}; r = random.Random(11); ant, ra = (0, 0, 3), 4.6; nos = []
    for k in range(7): p = (math.sin(k * 1.3) * 2.6, math.cos(k * 1.7) * 2.2, -7.5 * (k + 1)); q = 4.6 * (1 - (k + 1) / 8.4); g.cano('mira', ant, p, ra, q, 'casca' if k % 2 else 'rocha_quente', 7); nos.append((p, q)); ant, ra = p, q
    for i in range(16):
        p, q = nos[1 + i % 6]; a = i * 2.4; c = 9 + r.uniform(0, 9) * (1 - (i % 6) / 9); o = g.osso(f'galho{i}', 'mira', p); an[o] = {"rotation": [onda(90, i * 47, 3), onda(76, i * 61, 3), 0]}; m = (p[0] + math.cos(a) * c * .55, p[1] + math.sin(a) * c * .55, p[2] - c * .3); f = (p[0] + math.cos(a + .3) * c, p[1] + math.sin(a + .3) * c, p[2] - c * .85); g.cano(o, p, m, q * .5, q * .34, 'casca', 5); g.cano(o, m, f, q * .34, .05, 'rocha_quente', 5)
        for j in range(2): e = tuple(m[x] + (f[x] - m[x]) * j * .4 for x in range(3)); g.cano(o, e, (e[0] + math.cos(a + 1.5 + j * 3) * 3, e[1] + math.sin(a + 1.5 + j * 3) * 3, e[2] - 1), .5, .04, 'casca', 4)
        if i % 2 == 0: w = g.osso(f'fogo{i}', o, m, (-74, 0, 0)); fogo(g, an, w, f'f{i}_', m, 6, 13, 'fogo_vazio', 3, 310 + i * 6)
    return g, an
def manto(pos):
    """o Hiboshi: o fogo sobe dos ombros, das costas e dos punhos. Quem esta em primeira pessoa nao ve, para nao tapar a mira"""
    g, an = _novo('manto_fogo', pos, 6, 7, 1.6); an['raiz'] = {"scale": f"q.distance_from_camera<1.4?0.001:{NASCE}"}
    for i, (x, y, z, w, h) in enumerate(((-6.4, 21, .5, 4.6, 11), (6.4, 21, .5, 4.6, 11), (-3, 19, 3.6, 5.4, 15), (3, 19, 3.6, 5.4, 15), (0, 15, 4, 6.4, 18), (-7.6, 11, 0, 3.4, 8), (7.6, 11, 0, 3.4, 8), (-3, 2, 2.6, 4, 9), (3, 2, 2.6, 4, 9))): o = g.osso(f'c{i}', 'raiz', (x, y, z), (-14 if z > 2 else 0, 0, x * -1.6)); fogo(g, an, o, f'f{i}_', (x, y, z), w, h, 'fogo_vazio', 3, 280 + i * 17)
    for i in range(10): a = i * 36; o = g.osso(f'b{i}', 'raiz', (0, 0, 0)); u = f"math.mod({L}*0.7+{r3(i * .37)},1)"; an[o] = {"rotation": [0, f"{L}*90+{a}", 0], "position": [0, f"{u}*34", 0], "scale": f"1-{u}"}; g.centro(o, (9, 2, 0), (.9, .9, .9), 'luz_brasa', rot=(45, 0, 45))
    return g, an
def roda(pos):
    """a roda do Tao: yin e yang no meio, cinco flores (madeira, fogo, terra, metal, agua) e o rio de energia que liga uma a outra"""
    g, an = _novo('roda_tao', pos, 8, 8, 1); g.osso('mira', 'raiz', (0, 0, 0)); an['mira'] = {"rotation": ["-q.property('njsakura:inclina')", 0, 0], "scale": NASCE}; g.osso('aro', 'mira', (0, 0, 0)); an['aro'] = {"rotation": [0, 0, f"{L}*36"]}; g.osso('meio', 'mira', (0, 0, 0)); an['meio'] = {"rotation": [0, 0, f"{L}*-80"]}
    for i in range(40): a = math.radians(i * 9); g.centro('aro', (math.cos(a) * 17, math.sin(a) * 17, 0), (.7, 2.8, .5), 'luz_tao', rot=(0, 0, i * 9)); i % 2 or g.centro('aro', (math.cos(a) * 14.4, math.sin(a) * 14.4, 0), (.35, 4.7, .3), 'ouro', rot=(0, 0, i * 9))
    for i, t in enumerate(('flor_azul', 'flor_fogo', 'flor_ouro', 'flor', 'flor_mar')): a = math.radians(i * 72 + 90); o = g.osso(f'flor{i}', 'aro', (math.cos(a) * 17, math.sin(a) * 17, 0)); an[o] = {"rotation": [0, 0, f"{L}*-90"], "scale": f"1+math.sin({L}*160+{i * 72})*0.14"}; [g.centro(o, (math.cos(a) * 17, math.sin(a) * 17, z), (7, 7, 0), t, rot=(0, 0, i * 20)) for z in (-.5, .5)]; b = math.radians((i + 2) * 72 + 90); g.haste('aro', (math.cos(a) * 15, math.sin(a) * 15, 0), (math.cos(b) * 15, math.sin(b) * 15, 0), .4, 'luz_tao')
    def meia(s, t):
        q = [(math.cos(k * math.pi / 14) * 8 * 1, math.sin(k * math.pi / 14) * 8 * s) for k in range(15)] + [(-4 + math.cos(math.pi - k * math.pi / 8) * 4, -s * math.sin(k * math.pi / 8) * 4) for k in range(1, 9)] + [(4 + math.cos(math.pi - k * math.pi / 8) * 4, s * math.sin(k * math.pi / 8) * 4) for k in range(1, 9)]
        c = (3 * -s, 3.4 * s); o = g.osso('meia' + t, 'meio', (0, 0, 0)); g.malha(o, [[(*c, 0), (*c, 0), (*q[k], 0), (*q[(k + 1) % len(q)], 0)] for k in range(len(q))], t)
    meia(1, 'luz_tao'); meia(-1, 'pano_noite' if 'pano_noite' in pos else 'laca'); g.centro('meio', (4, 0, -.2), (2, 2, .3), 'laca', rot=(0, 0, 45)); g.centro('meio', (-4, 0, -.2), (2, 2, .3), 'luz_tao', rot=(0, 0, 45)); return g, an
def tudo(pos): return {'rocha_fogo': rocha(pos), 'arvore_fogo': arvore(pos), 'manto_fogo': manto(pos), 'roda_tao': roda(pos)}
