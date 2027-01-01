"""Roupas que nao sao de samurai: ninja, o Vazio, o manto celestial, o encapuzado, o andarilho e o sobretudo. Cada uma tem o seu corte."""
import math
from geo import *
import vestes as V
from vestes import fita, capa, onda
ESTILOS = {
 'shinobi': dict(nome='Shinobi das Sombras', f='shinobi', calca='justa', t={'pano': 'pano_cinza', 'obi': 'obi_corda', 'laca': 'couro_ninja', 'pano_petala': 'pano_cinza', 'barra': 'pano_cinza', 'pano_branco': 'pano_cinza', 'palha': 'couro_ninja'}),
 'vazio': dict(nome='O Vazio', f='vazio', calca='solta', t={'pano': 'pano_vazio', 'obi': 'obi_corda', 'pano_petala': 'pano_vazio', 'barra': 'barra_fogo', 'laca': 'atadura', 'pano_branco': 'atadura', 'palha': 'couro_ninja'}),
 'celeste': dict(nome='Manto Celestial', f='celeste', calca='solta', t={'pano': 'pano_nuvem', 'obi': 'obi_ouro', 'pano_petala': 'pano_nuvem', 'barra': 'barra_nuvem', 'laca': 'laca_ouro', 'palha': 'ouro'}),
 'encapuzado': dict(nome='Encapuzado da Lua', f='encapuzado', calca='justa', t={'pano': 'pano_lunar', 'obi': 'couro_ninja', 'pano_petala': 'pano_lunar', 'barra': 'barra_lunar', 'laca': 'couro_ninja', 'pano_branco': 'pano_lunar', 'palha': 'couro_ninja'}),
 'andarilho': dict(nome='Andarilho do Outono', f='andarilho', calca='solta', t={'pano': 'pano_linho', 'obi': 'obi_corda', 'pano_petala': 'pano_poncho', 'barra': 'pano_poncho', 'laca': 'atadura', 'pano_branco': 'atadura'}),
 'sobretudo': dict(nome='Sobretudo Escarlate', f='sobretudo', calca='justa', t={'pano': 'pano_rubro', 'obi': 'couro_ninja', 'pano_petala': 'pano_rubro', 'barra': 'pano_rubro', 'laca': 'couro_ninja', 'pano_branco': 'couro_ninja', 'palha': 'couro_ninja'}),
}
def bainha(g, an):
    g.osso('bainha', 'body', (4.4, 13, -1), (58, 8, 0)); g.cubo('bainha', (4.7, -2.5, -1.7), (1.2, 19, 1.7), 'laca_roxa'); g.cubo('bainha', (4.55, 13, -1.85), (1.5, 1.2, 2), 'ouro'); g.cubo('bainha', (4.55, -3.2, -1.85), (1.5, 1.4, 2), 'ouro'); an['bainha'] = {"rotation": [onda(1.5, 70, 0, 0, 5), 0, 0]}
def braco(g, s, de=12, ate=24, t='pano', inf=.32): b = 'rightArm' if s < 0 else 'leftArm'; x = s * 6; g.cubo(b, (x - 2, de, -2), (4, ate - de, 4), t, inf=inf); return b, x
def ataduras(g, b, x, de, n, inf=.3):
    for i in range(n): g.cubo(b, (x - 2, de + i * 1.15, -2), (4, .9, 4), 'atadura', rot=(0, 0, 7 if i % 2 else -7), piv=(x, de + i * 1.15 + .5, 0), inf=inf + .04 * (i % 2))
def gola_v(g, t, t2='ouro'):
    for s in (-1, 1): g.cubo('body', (s * 1.6 - .8, 14.8, -2.62), (1.6, 9.5, .4), t, rot=(0, 0, s * -17), piv=(0, 14.8, -2.6)); t2 and g.cubo('body', (s * 1.95 - .18, 15, -2.74), (.36, 9.2, .4), t2, rot=(0, 0, s * -17), piv=(0, 14.8, -2.6))
def saia(g, an, t, comp, segs, n=4, base=8.6, barra=11):
    """abas soltas em volta: frente, costas e lados"""
    capa(g, an, 'atras', t, base, barra, comp, segs, 3, 12.6, 2.6, 13)
    for s in (-1, 1): fita(g, an, f'frente{s + 1}', 'body', (s * 2.4, 12.6, -2.7), 3.6, segs, comp / segs, t, 2.4, 85, s * 40, -4, -7, -6, .8, .35, 4, s * 3); o = g.osso(f'quadril{s + 1}', 'body', (s * 4.4, 12.6, 0)); g.cubo(o, (s * 4.5 - .2, 12.6 - comp * .8, -2.6), (.4, comp * .8, 5.2), t if isinstance(t, str) else t[0]); an[o] = {"rotation": [0, 0, onda(1.4, 80, s * 60, s * 5)]}
def shinobi(g, an):
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.27, f={'up': None}); g.cubo('body', (-2, 17.6, -2.36), (4, 6.4, .2), 'malha_ninja'); gola_v(g, 'pano', 'atadura'); g.cubo('body', (-4.2, 12.2, -2.3), (8.4, 2.4, 4.6), 'obi', inf=.3)
    for i, x in enumerate((-3.6, -2.4)): fita(g, an, f'no{i}_', 'body', (x, 12.8, -2.9), .8, 4, 1.7, 'obi', 5, 96, i * 50, 0, -6, -8, 4, .25)
    # peitoral de couro com tiras, porta-kunai nas costas
    g.cubo('body', (-4.1, 15, -2.55), (8.2, 3.6, .5), 'laca', inf=.1); g.cubo('body', (-.7, 13.6, -2.95), (1.4, 12.6, .35), 'laca', rot=(0, 0, 40), piv=(0, 19.4, -2.95)); g.cubo('body', (-.7, 13.6, 2.5), (1.4, 12.6, .4), 'laca', rot=(0, 0, -40), piv=(0, 19.4, 2.5))
    for i in range(3): g.osso(f'kunai{i}', 'body', (-1.6 + i * 1.6, 17.8, 3.2), (0, 0, -40)); g.cubo(f'kunai{i}', (-2 + i * 1.6, 16.4, 3), (.8, 3.4, .4), 'lamina_sakura'); g.cubo(f'kunai{i}', (-1.8 + i * 1.6, 19.8, 3), (.4, 1.8, .4), 'atadura'); g.centro(f'kunai{i}', (-1.6 + i * 1.6, 22, 3.2), (1, 1, .3), 'ouro')
    # cachecol curto e rasgado: dois rabos que cortam o vento
    g.cubo('body', (-4.4, 22.9, -2.9), (8.8, 2.1, 5.8), 'pano_vinho', inf=.3); g.cubo('body', (-4.6, 22.2, -3.1), (9.2, 1.1, 6.2), 'pano_vinho', inf=.06)
    for i, x in enumerate((-1.8, 1.2)): fita(g, an, f'rabo{i}_', 'body', (x, 23.8, 3.3 + i * .3), 2.4, 7, 2.5, 'pano_vinho', 5, 110, i * 80, 10, 16, 12, 3, .25, 1.4, 4 - i * 8)
    for s in (-1, 1): b, x = braco(g, s, 18.4); ataduras(g, b, x, 12.6, 5); g.cubo(b, (x - 2.1, 14, -2.3), (4.2, 3.2, 2), 'laca', inf=.3); [g.cubo(b, (x - .35, 14.2 + k * 1.1, -2.9), (.7, .7, .5), 'ouro') for k in range(3)]; g.cubo(b, (x - 2.1, 21.8, -2.2), (4.2, 1.9, 4.4), 'laca', inf=.4)
def vazio(g, an):
    # tunica preta sem mangas, fogo na barra, corda grossa na cintura e fumaca acesa nas costas
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.28, f={'up': None}); gola_v(g, 'pano_vinho', 'ouro'); g.cubo('body', (-1.5, 17.8, -2.4), (3, 6.2, .2), 'atadura')
    g.cubo('body', (-4.2, 12.3, -2.3), (8.4, 1.5, 4.6), 'obi', inf=.5); g.cubo('body', (-4.2, 14, -2.3), (8.4, 1, 4.6), 'obi', inf=.36); g.centro('body', (2.4, 13, -3.2), (2, 2, 1), 'obi')
    for i, x in enumerate((2, 3)): fita(g, an, f'corda{i}_', 'body', (x, 12.6, -3.2), .8, 5, 1.7, 'obi', 5, 90, i * 60, 0, -6, -8, 4, .5)
    saia(g, an, ['pano', 'pano', 'pano', 'barra'], 10.4, 4)
    # meia capa presa num ombro so, com a barra em chamas
    capa(g, an, 'capa', ['pano', 'pano', 'pano', 'pano', 'pano', 'barra'], 9, 15, 19, 6, 3, 24, 3.2, 14); g.cubo('body', (-5.6, 23.3, -2.6), (11.2, 1.3, 6), 'pano', inf=.14)
    for a, w in ((-52, 4.4), (-18, 4.8), (18, 4.8), (52, 4.4)): o = g.osso(f'pel{a}', 'body', (0, 23.8, .4), (0, a, 0)); g.cubo(o, (-w / 2, 23.6, 3.9), (w, 3.2, .5), 'pano', rot=(20, 0, 0), piv=(0, 23.8, 4.2)); g.cubo(o, (-w / 2, 26.6, 3.8), (w, .5, .6), 'pano_vinho', rot=(20, 0, 0), piv=(0, 23.8, 4.2))
    for s in (-1, 1): b, x = braco(g, s, 21, inf=.36); ataduras(g, b, x, 12.6, 6); g.cubo(b, (x - 2, 20.6, -2), (4, .8, 4), 'barra', inf=.5)
def celeste(g, an):
    # manto claro em camadas, mangas enormes e a fita celestial que flutua em volta
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.28, f={'up': None}); gola_v(g, 'pano_verde', 'ouro'); g.cubo('body', (-4.2, 12.4, -2.35), (8.4, 4, 4.7), 'obi', inf=.32); g.centro('body', (0, 14.4, -3.1), (2.8, 2.8, .4), 'ouro', rot=(0, 0, 45)); g.centro('body', (0, 14.4, -3.4), (1.8, 1.8, .3), 'luz_jade')
    saia(g, an, ['pano', 'pano', 'pano', 'barra'], 11.6, 4, barra=12.6)
    for s in (-1, 1): g.cubo('body', (s * 3.6 - 1.1, 13, -2.8), (2.2, 11, .5), 'pano', inf=.18); g.cubo('body', (s * 2.4 - .2, 13, -2.96), (.4, 11, .5), 'ouro'); g.cubo('body', (s * 4.4 - 1.7, 23.4, -2.8), (3.4, .8, 5.6), 'barra_nuvem', inf=.2, rot=(0, 0, s * -6))
    for s in (-1, 1):
        b, x = braco(g, s, 13.4, inf=.4); g.cubo(b, (x - 2.2, 13.2, -2.4), (4.4, 5, 5), 'pano', inf=.5); g.cubo(b, (x - 2.3, 12.7, -2.5), (4.6, .8, 5.2), 'ouro', inf=.5)
        fita(g, an, f'manga{s + 1}_', b, (x, 15.6, 3), 4.6, 4, 2.5, ['pano', 'pano', 'pano', 'barra'], 4, 80, s * 70, 4, 12, 14, 1.2, .5, 5.4)
    # a fita: um arco por cima da cabeca e duas pontas compridas
    N = 14; ant = None
    for i in range(N): a = math.pi * (i + .5) / N; o = g.osso(f'arco{i}', 'body', (0, 23, 5)); p = (math.cos(a) * 10.5, 22 + math.sin(a) * 13, 6 + math.sin(a) * 2); g.cubo(o, (p[0] - 1.75, p[1] - .15, p[2] - 1.3), (3.5, .3, 2.6), 'fita_celeste', rot=(0, 0, -math.degrees(a) - 90), piv=p); an[o] = {"position": [f"math.sin(q.life_time*70+{i * 30})*0.5", f"math.sin(q.life_time*82+{i * 34})*0.7", f"math.sin(q.life_time*64+{i * 26})*0.6"]}
    for s in (-1, 1): fita(g, an, f'ponta{s + 1}_', 'body', (s * 10.4, 22.4, 6), 2.6, 9, 2.7, 'fita_celeste', 5, 74, s * 80, 6, 16, 14, 4, .2, 2.2, s * -4)
def encapuzado(g, an):
    # capuz aberto (o rosto fica livre), capa comprida e rasgada, luas no peito
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.27, f={'up': None}); g.cubo('body', (-4.2, 12.2, -2.3), (8.4, 1.8, 4.6), 'obi', inf=.32); g.centro('body', (0, 13.1, -2.9), (2.2, 2.2, .4), 'laca_branca'); g.cubo('body', (-.6, 13.6, -2.8), (1.2, 12.2, .35), 'laca', rot=(0, 0, -38), piv=(0, 19.4, -2.8))
    g.osso('head', None, (0, 24, 0)); c = g.osso('capuz', 'head', (0, 24, 1)); an[c] = {"rotation": [onda(.8, 60, 0), 0, 0]}
    g.cubo(c, (-4.9, 24.4, 4.4), (9.8, 8.6, .9), 'pano'); g.cubo(c, (-4.9, 32.7, -4.4), (9.8, .9, 9.6), 'pano'); [g.cubo(c, (s * 4.75 - .45, 24.2, -3.6), (.9, 8.9, 8.6), 'pano') for s in (-1, 1)]; g.cubo(c, (-3.6, 33.4, -3.4), (7.2, 1, 8.6), 'pano', rot=(-6, 0, 0)); g.cubo(c, (-2.2, 32.4, 4.6), (4.4, 2, 2.2), 'pano', rot=(-28, 0, 0)); g.cubo(c, (-5.1, 32.6, -5), (10.2, 1.1, .8), 'barra', rot=(14, 0, 0)); [g.cubo(c, (s * 4.9 - .5, 24.2, -4.4), (1, 8.8, .8), 'barra') for s in (-1, 1)]
    g.cubo('body', (-6, 23.1, -2.8), (12, 1.4, 6.6), 'pano', inf=.16); capa(g, an, 'capa', ['pano', 'pano', 'pano', 'pano', 'pano', 'barra'], 11, 19, 23, 6, 4, 24, 3.5, 12)
    for s in (-1, 1): fita(g, an, f'estola{s + 1}_', 'body', (s * 3.9, 23.6, -3), 3.2, 5, 2.7, ['pano', 'pano', 'pano', 'pano', 'barra'], 2.4, 80, s * 40, -3, -6, -5, .8, .4, 3.6, s * 2); g.centro('body', (s * 2.6, 23.4, -3.4), (1.7, 1.7, .5), 'laca_branca', rot=(0, 0, 45)); b, x = braco(g, s, 13); g.cubo(b, (x - 2.1, 12.6, -2.1), (4.2, 4.6, 4.2), 'laca', inf=.36); g.cubo(b, (x - 2.1, 17, -2.1), (4.2, .6, 4.2), 'laca_branca', inf=.42)
    g.haste('body', (-2.6, 23.2, -3.6), (2.6, 23.2, -3.6), .35, 'laca_branca')
def andarilho(g, an):
    # poncho de lona listrada por cima de linho, cantil e sacola
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.26, f={'up': None}); g.cubo('body', (-4.2, 12.2, -2.3), (8.4, 1.6, 4.6), 'obi', inf=.32); [fita(g, an, f'nc{i}_', 'body', (-3 + i, 12.6, -3), .7, 4, 1.7, 'obi', 5, 94, i * 50, 0, -6, -8, 4, .4) for i in (0, 1)]
    g.cubo('body', (-5, 23.2, -3), (10, 1.6, 6), 'pano_poncho', inf=.2); g.cubo('body', (-3.4, 24.4, -3), (6.8, 1.7, 6.4), 'pano_vinho', inf=.12)
    for z, nome, b_, c_ in ((-3.2, 'pf', -5, -7), (3.2, 'pc', 5, 11)): [fita(g, an, f'{nome}{i}_', 'body', ((i - 1) * 3.7, 23.4, z + (i % 2) * .14), 4.4, 4, 3.3, 'pano_poncho', 2.6, 78, i * 18 + (0 if z < 0 else 60), b_, c_, 10 if z > 0 else -5, .7, .4, 5.4, (i - 1) * 5) for i in range(3)]
    for s in (-1, 1): b, x = braco(g, s, 13, inf=.28); fita(g, an, f'aba{s + 1}_', b, (x + s * .6, 24.2, 0), 5.6, 3, 3, 'pano_poncho', 2, 80, s * 50, 0, 6, 8, 1, 4.6, 5.8, s * 4); ataduras(g, b, x, 12.6, 3)
    g.cubo('body', (-6.2, 10.6, -1.6), (2.2, 3.6, 3.2), 'couro_ninja'); g.cubo('body', (-6.4, 13.2, -1.8), (2.6, 1.2, 3.6), 'couro_ninja'); o = g.osso('cantil', 'body', (-3, 12.6, 3)); g.centro(o, (-3, 10.4, 3.6), (2.6, 2.6, 1.8), 'laca_vermelha'); g.centro(o, (-3, 12.2, 3.6), (1.2, 1.2, 1.2), 'laca_vermelha'); an[o] = {"rotation": [onda(4, 90, 0, 0, 14), 0, onda(3, 80, 40)]}
def sobretudo(g, an):
    # casaco comprido de corte reto, gola alta, botoes duplos e correntes
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'couro_ninja', inf=.24, f={'up': None}); g.cubo('body', (-1.4, 14, -2.4), (2.8, 10, .3), 'pano_branco', f={'north': 'atadura'}); g.cubo('body', (-.45, 15, -2.7), (.9, 8.4, .3), 'laca_vermelha')
    g.cubo('body', (-4.4, 12, 2.1), (8.8, 12.2, .6), 'pano', inf=.2)
    for s in (-1, 1):
        g.cubo('body', (s * 3.1 - 1.7, 12, -2.75), (3.4, 12.2, .6), 'pano', inf=.18); g.cubo('body', (s * 1.75 - .2, 12, -3.1), (.4, 12, .3), 'ouro'); g.cubo('body', (s * 4.4 - .3, 12, -2.4), (.6, 12, 4.8), 'pano', inf=.16); [g.centro('body', (s * 3.1, 14.4 + k * 2.6, -3.3), (.9, .9, .4), 'ouro') for k in range(4)]; g.cubo('body', (s * 2.7 - 1.1, 19.4, -3.35), (2.2, 5, .4), 'couro_ninja', rot=(0, 0, s * -16))
        g.cubo('body', (s * 5.2 - 2, 23.6, -2.5), (4, .8, 5), 'pano', inf=.14); [g.cubo('body', (s * 6.4 - .3 + s * k * .1, 21.8, -2.2 + k * 1.1), (.6, 2.2, .4), 'ouro') for k in range(4)]
        b, x = braco(g, s, 12.6, inf=.36); g.cubo(b, (x - 2.1, 12.6, -2.1), (4.2, 3.4, 4.2), 'couro_ninja', inf=.42); g.cubo(b, (x - 2.1, 15.8, -2.1), (4.2, .5, 4.2), 'ouro', inf=.46); [g.centro(b, (x + s * 2.6, 13.4 + k * 1.1, -1), (.4, .7, .7), 'ouro') for k in range(2)]
    for a, w in ((-68, 3.8), (-34, 4.2), (0, 4.6), (34, 4.2), (68, 3.8)): o = g.osso(f'gola{a}', 'body', (0, 24.2, 0), (0, a, 0)); g.cubo(o, (-w / 2, 24, 4.6), (w, 4.4, .5), 'pano', rot=(9, 0, 0), piv=(0, 24.2, 4.7)); g.cubo(o, (-w / 2, 28.2, 4.5), (w, .45, .6), 'ouro', rot=(9, 0, 0), piv=(0, 24.2, 4.7))
    for i in range(2): o = g.osso(f'corrente{i}', 'body', (-2.4, 21 - i * 2, -3.5)); [g.centro(o, (-2.4 + k * .8, 21 - i * 2 - math.sin(k / 6 * math.pi) * (1.2 + i * .5), -3.55), (.6, .35, .3), 'ouro') for k in range(7)]; an[o] = {"rotation": [onda(3, 90, i * 60, 0, -6), 0, onda(2, 80, i * 40)]}
    g.cubo('body', (-4.3, 12, -2.5), (8.6, 1.6, 5), 'obi', inf=.4); g.centro('body', (0, 12.8, -3.2), (2.2, 1.8, .4), 'ouro')
    for s in (-1, 1): capa(g, an, f'rabo{s + 1}', 'pano', 5, 8.6, 13, 5, 2, 12.8, 2.9 + (s + 1) * .1, 14, s * 24, s * 2.6); fita(g, an, f'fr{s + 1}_', 'body', (s * 3.4, 12.8, -2.9), 3.4, 4, 3, 'pano', 2.4, 84, s * 40, -5, -8, -6, .8, .4, 4.2, s * 4)
def roupa(pos, k):
    E = ESTILOS[k]; g = Geo(f'roupa_{k}', pos, 8, 6, 1.4, E['t']); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'rightArm', 'leftArm')]; g.idx = {b['name']: b for b in g.o}; globals()[E['f']](g, an); bainha(g, an); return g, an
def calca(pos, k):
    """calca justa, enfaixada do joelho para baixo, com coldre na coxa"""
    g = Geo(f'hakama_{k}', pos, 4, 4, .8, V.ESTILOS[k]['t']); g.osso('body', None, (0, 24, 0)); g.cubo('body', (-4, 11.4, -2), (8, 1.6, 4), 'pano', inf=.3)
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
        x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, 5.6, -2), (4, 6.4, 4), 'pano', inf=.28)
        if k == 'sobretudo': g.cubo(b, (x - 2, 2, -2), (4, 4, 4), 'pano', inf=.28); g.cubo(b, (x + s * 2.2 - .15, 2, -.3), (.3, 9.6, .6), 'ouro')
        else: [g.cubo(b, (x - 2, 2.4 + i * 1.1, -2), (4, .85, 4), 'atadura' if k == 'shinobi' else 'couro_ninja', rot=(0, 0, 6 if i % 2 else -6), piv=(x, 2.9 + i * 1.1, 0), inf=.32) for i in range(3)]
        if s < 0: g.cubo(b, (x - 2.7, 7, -1.6), (.9, 3.2, 3), 'couro_ninja'); g.cubo(b, (x - 2.1, 8.4, -2.1), (4.2, .7, 4.2), 'couro_ninja', inf=.36)
    return g, {}
def bota(pos, k):
    """bota de couro de cano medio"""
    g = Geo(f'tabi_{k}', pos, 4, 3, .5, V.ESTILOS[k]['t'])
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')): x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, .3, -2), (4, 5.4, 4), 'couro_ninja', inf=.42); g.cubo(b, (x - 2, .2, -3.4), (4, 2, 1.6), 'couro_ninja', inf=.32); g.cubo(b, (x - 2.2, -.3, -3.7), (4.4, .6, 6), 'pano'); g.cubo(b, (x - 2.1, 5.2, -2.1), (4.2, .8, 4.2), 'ouro' if k == 'sobretudo' else 'atadura' if k == 'shinobi' else 'laca_branca', inf=.44); [g.cubo(b, (x - 1.4, 1.8 + i * 1.2, -2.7), (2.8, .4, .3), 'ouro' if k == 'sobretudo' else 'atadura') for i in range(3)]
    return g, {}
