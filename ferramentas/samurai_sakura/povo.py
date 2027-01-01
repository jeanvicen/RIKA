"""A gente da vila: um modelo por oficio, homem e mulher."""
import math
from geo import *
from vestes import fita, onda
# nome interno: (nome na tela, tecido, calca, cabeca, ferramenta)
OFICIOS = [
 ('lider', 'Líder da Vila', 'pano_vinho', 'pano', 'coque', 'cajado'),
 ('minerador', 'Minerador', 'couro', 'pano_azul', 'lanterna', 'picareta'),
 ('agricultor', 'Agricultor', 'pano_verde', 'avental', 'palha', 'enxada'),
 ('lenhador', 'Lenhador', 'pano_vinho', 'couro', 'faixa', 'machado'),
 ('ferreiro', 'Mestre Ferreiro', 'pano', 'couro', 'faixa', 'martelo'),
 ('construtor', 'Mestre Construtor', 'pano_azul', 'pano', 'faixa', 'martelo'),
 ('cozinheiro', 'Cozinheiro', 'pano_branco', 'pano_azul', 'gorro', 'colher'),
 ('pescador', 'Pescador', 'pano_azul', 'avental', 'palha', 'vara'),
 ('curandeiro', 'Guardião do Templo', 'pano_branco', 'pano_vinho', 'solto', 'gohei'),
 ('alfaiate', 'Alfaiate', 'pano_roxo', 'pano_roxo', 'coque', None),
 ('espadachim', 'Espadachim da Pétala', 'pano', 'pano', 'rabo', 'katana'),
 ('samurai', 'Samurai da Guarda', 'pano', 'pano_petala', 'kabuto', 'naginata'),
 ('arqueiro', 'Arqueiro da Vila', 'pano_branco', 'pano', 'rabo', 'arco'),
 ('crianca', 'Criança da Vila', 'pano_rosa', 'pano_branco', 'coque', None),
 ('sobrevivente', 'Sobrevivente', 'couro', 'pano', 'faixa', 'machado'),
 ('hashira', 'Hashira', 'pano', 'pano', 'rabo', 'katana'), ('professor', 'Mestre da Escola', 'pano_azul', 'pano', 'coque', None), ('mercador', 'Mercador Viajante', 'pano_vinho', 'pano', 'palha', None),
 ('musico', 'Músico', 'pano_roxo', 'pano', 'coque', None), ('aprendiz', 'Aprendiz de Hashira', 'pano', 'pano', 'faixa', 'katana'), ('bibliotecario', 'Guardião dos Livros', 'pano_verde', 'pano', 'coque', None),
]
def pessoa(pos, i, mulher):
    n, _, tec, cal, cab, fer = OFICIOS[i]; g = Geo(f'povo_{n}_{"m" if mulher else "h"}', pos, 3.5, 3.6, 1.2); an = {}; g.osso('raiz')
    guerra = n in ('samurai', 'espadachim', 'arqueiro'); velho = n in ('lider', 'ferreiro') and not mulher; pele = 'pele'; cabelo = 'cabelo_branco' if velho or (n == 'lider') else ('cabelo_rosa' if mulher and n in ('curandeiro', 'espadachim', 'crianca') else 'cabelo_castanho' if i % 2 == mulher else 'cabelo_preto')
    c = g.osso('corpo', 'raiz', (0, 12, 0)); g.cubo(c, (-4, 12, -2), (8, 12, 4), tec, inf=.25); g.cubo(c, (-4.1, 12.6, -2.2), (8.2, 3, 4.4), 'obi' if not guerra else 'obi_preto', inf=.35)
    for s in (-1, 1): g.cubo(c, (s * 1.5 - .7, 15.4, -2.6), (1.4, 8.8, .4), 'pano_branco' if s < 0 else 'gola', rot=(0, 0, s * -17), piv=(0, 15.4, -2.6))
    if mulher:         # quimono comprido com laco grande nas costas
        for k, (z, ry) in enumerate(((-2.4, 0), (2.4, 180))): o = g.osso(f'saia{k}', c, (0, 12.4, z), (0, ry, 0)); g.cubo(o, (-4.5, 2.4 if not guerra else 6, z - .4), (9, 10.4 if not guerra else 6.8, .8), 'pano_petala' if tec == 'pano' else 'barra_vinho' if tec == 'pano_vinho' else tec); an[o] = {"rotation": [f"-3-math.abs(v.passo)*{.5 if not guerra else .4}", 0, 0]}
        [g.cubo(c, (s * 2.4 - 2.2, 13, 2.4), (4.4, 3.6, 1.2), 'gola', rot=(0, 0, s * 18)) for s in (-1, 1)]
    else: [g.cubo(c, (-4.3, 9.4, z), (8.6, 3.6, .6), tec) for z in (-2.8, 2.2)]
    if tec in ('couro', 'pano_verde', 'pano_branco') and n != 'arqueiro' and n != 'curandeiro' or n == 'ferreiro': g.cubo(c, (-3.4, 6.4, -3), (6.8, 15, .5), 'avental' if n != 'ferreiro' else 'couro')
    if n in ('samurai', 'espadachim'): [g.cubo(c, (-4.3, 15.6 + k * 2.8, -2.6), (8.6, 3, 5.2), 'laca' if n == 'samurai' else 'pano_petala', inf=.3 + k * .05) for k in range(3)]
    if n == 'samurai': g.centro(c, (0, 20, -3.4), (3, 3, .4), 'ouro'); g.centro(c, (0, 20, -3.7), (2.6, 2.6, .1), 'flor')
    if n == 'espadachim': [fita(g, an, f'capa{k}_', c, ((k - .5) * 4, 24, 2.9), 4.4, 4, 4.4, ['pano', 'pano_petala', 'pano_petala', 'barra'], 4, 80, k * 60, 5, 20, 18, 1.5, .35, 5.2) for k in range(2)]
    if n == 'arqueiro': g.cubo(c, (-1, 14, 2.6), (3.4, 10, 2.4), 'couro', rot=(0, 0, 24)); [g.cubo(c, (-2.6 + k, 22, 3), (.4, 5, .4), 'aco', rot=(0, 0, 24), piv=(1, 18, 3)) for k in range(3)]
    if n == 'minerador': g.cubo(c, (-3.2, 14, 2.4), (6.4, 8, 3), 'couro'); g.centro(c, (0, 22, 4), (5, 2.4, 2.6), 'gema', rot=(10, 20, 8))
    if n == 'pescador': g.cubo(c, (2.6, 9, 1.6), (4, 5, 4), 'palha', rot=(0, 20, 0))
    # pernas
    for s, l in ((-1, 'd'), (1, 'e')):
        x = s * 1.95; p = g.osso('perna_' + l, 'raiz', (x, 12, 0)); g.cubo(p, (x - 2, 0, -2), (4, 12, 4), cal, inf=.08); g.cubo(p, (x - 2, 0, -2), (4, 3, 4), 'pano_branco', inf=.18); g.cubo(p, (x - 2.2, -.1, -3.2), (4.4, .8, 5.6), 'palha', inf=.05); (g.cubo(p, (x - 2.1, 2.6, -2.6), (4.2, 5, 1), 'laca', inf=.15) if guerra else None); an[p] = {"rotation": [f"v.passo*{s * 1}", 0, 0]}
        x = s * 6; b = g.osso('braco_' + l, c, (s * 5, 22, 0)); g.cubo(b, (x - 2, 12, -2), (4, 12, 4), pele); g.cubo(b, (x - 2, 15, -2), (4, 9, 4), tec, inf=.3); g.cubo(b, (x - 2.2, 12.8, -1.6), (4.4, 5, 5), 'pano_petala' if tec == 'pano' else tec, inf=.12)
        if n == 'samurai': [g.cubo(b, (s * 7 + (0 if s > 0 else -2.2) + s * k * .3, 21.6 - k * 2, -2.7), (2.2, 2.4, 5.4), 'laca', rot=(0, 0, s * (24 - k * 6)), piv=(s * 7, 23.5, 0)) for k in range(3)]
        an[b] = {"rotation": [f"v.passo*{s * -.8}+math.sin(q.life_time*60+{s * 40})*2", 0, f"{s * -2}+math.sin(q.life_time*50)*{s}"]}
    # cabeca
    h = g.osso('cabeca', c, (0, 24, 0)); an[h] = {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}; g.cubo(h, (-4, 24, -4), (8, 8, 8), pele, f={'north': 'rosto_v' if velho else 'rosto_c' if n == 'crianca' else 'rosto_m' if mulher else 'rosto_h'})
    g.cubo(h, (-4, 29.6, -4), (8, 2.6, 8), cabelo, inf=.4); g.cubo(h, (-4, 24.6 if not mulher else 22, .6), (8, 8 if not mulher else 10.4, 3.4), cabelo, inf=.38); [g.cubo(h, (s * 4 - .5, 26 if not mulher else 23, -3.4), (1, 5 if not mulher else 8, 5), cabelo, inf=.1) for s in (-1, 1)]; [g.cubo(h, (x, 28.8, -4.5), (2.2, 2.2, .5), cabelo, rot=(0, 0, r)) for x, r in ((-3.8, 8), (-1.4, -6), (1.4, 10))]
    if cab == 'coque': g.centro(h, (0, 34, 1.6), (3.4, 3.2, 3.4), cabelo); g.haste(h, (-3.4, 34.6, 1.6), (3.4, 33.4, 1.6), .5, 'ouro'); g.centro(h, (3.4, 33.4, 1.6), (2, 2, .02), 'flor', rot=(0, 40, 0))
    if cab == 'rabo' or (cab == 'solto' and mulher): fita(g, an, 'rabo', h, (0, 32 if cab == 'rabo' else 24, 4.4), 3, 5, 3, cabelo, 5, 80, 0, 14 if cab == 'rabo' else 3, 24, 16, 3, 1.4, 2); g.centro(h, (0, 32, 4.6), (2, 1.4, 1.6), 'obi')
    if cab == 'faixa': g.cubo(h, (-4, 28.6, -4), (8, 1.2, 8), 'pano_branco', inf=.52); g.centro(h, (0, 29.2, -4.7), (1.4, 1.4, .1), 'flor'); [fita(g, an, f'no{s + 1}', h, (s * .8, 29.4, 4.7), 1.1, 3, 2.2, 'pano_branco', 8, 100, s * 50, 20, 24, 10, 5, .1) for s in (-1, 1)]
    if cab == 'gorro': g.cubo(h, (-4, 31, -4), (8, 4, 8), 'pano_branco', inf=.55)
    if cab == 'lanterna': g.cubo(h, (-4, 30.4, -4), (8, 2.6, 8), 'couro', inf=.6); g.centro(h, (0, 31.6, -5.2), (2.4, 2.4, 1.4), 'ouro'); g.centro(h, (0, 31.6, -6), (1.8, 1.8, .3), 'luz_branca')
    if cab == 'palha': [g.cubo(h, (-r, 31.4 + k * 1.3, -r), (2 * r, 1.4, 2 * r), 'palha', rot=(0, 22.5 * (k % 2), 0), piv=(0, 31, 0)) for k, r in enumerate((8, 6, 4.2, 2.2))]
    if cab == 'kabuto': g.cubo(h, (-4, 29.6, -4), (8, 3.4, 8), 'laca', inf=.7); [g.cubo(h, (s * 5.2 - .5, 25.4, -3), (1, 5, 7), 'laca', rot=(0, 0, s * 18)) for s in (-1, 1)]; g.cubo(h, (-4.6, 25, 4.4), (9.2, 5, 1), 'laca', rot=(16, 0, 0)); [g.haste(h, (s * .8, 31.6, -5), (s * 4.4, 36.4, -5), .9, 'ouro') for s in (-1, 1)]; g.centro(h, (0, 31.6, -5.1), (2.2, 2.2, .3), 'flor')
    if velho: g.cubo(h, (-1.6, 19.6, -4.4), (3.2, 5, 1), 'cabelo_branco')
    # ferramenta na mao direita; so aparece quando esta trabalhando ou lutando se for de guerra
    f = g.osso('ferramenta', 'braco_d', (-6, 13, 0), (68, 0, 0)); F = lambda a, b, t, **k: g.cubo(f, (-6 + a[0], 13 + a[1], a[2]), b, t, **k)
    if fer in ('picareta', 'machado', 'enxada', 'martelo'):
        F((-.6, -5, -.6), (1.2, 17, 1.2), 'casca_clara')
        if fer == 'picareta': [g.haste(f, (-6, 24.4, 0), (-6, 21.6, s * 6), 1.6, 'gema') for s in (-1, 1)]
        elif fer == 'machado': F((-.8, 8, -5), (1.6, 5, 4.6), 'ferro'); F((-.4, 7.6, -6), (.8, 5.8, 1.2), 'aco')
        elif fer == 'enxada': F((-1.8, 11, -5), (3.6, 1, 5.4), 'ferro')
        else: F((-1.6, 10, -3.4), (3.2, 3.6, 6.8), 'ferro')
    elif fer == 'cajado': F((-.6, -10, -.6), (1.2, 32, 1.2), 'casca_flor'); g.centro(f, (-6, 36.6, 0), (3, 3, 3), 'gema', rot=(45, 0, 45)); g.centro(f, (-6, 36.6, 0), (7, .02, 7), 'aro')
    elif fer == 'colher': F((-.4, -2, -.4), (.8, 11, .8), 'casca_clara'); F((-1.4, 8.6, -1), (2.8, 3, 2), 'casca_clara')
    elif fer == 'vara': F((-.4, -4, -.4), (.8, 30, .8), 'casca_clara'); F((-.05, 6, -.6), (.1, 20, .1), 'branco')
    elif fer == 'gohei': F((-.4, -4, -.4), (.8, 18, .8), 'casca_clara'); [fita(g, an, f'papel{s + 1}', f, (-6 + s * 1.2, 26, 0), 1.6, 4, 2.4, 'pano_branco', 9, 90, s * 60, 0, 20, 10, 6, .1) for s in (-1, 1)]
    elif fer == 'katana': F((-.6, -4, -.8), (1.2, 6, 1.6), 'punho'); F((-1.6, 2, -1.6), (3.2, .6, 3.2), 'ouro'); [F((-.35, 2.6 + k * 4.4, -1 - k * k * .06), (.7, 4.5, 2), 'aco', f={'east': 'lamina_sakura', 'west': 'lamina_sakura'}) for k in range(5)]
    elif fer == 'naginata': F((-.5, -14, -.5), (1, 36, 1), 'laca'); F((-1.6, 21.4, -1.6), (3.2, 1, 3.2), 'petalas'); [F((-.35, 22.4 + k * 4, -1.2 - k * k * .16), (.7, 4.2, 2.4), 'aco', f={'east': 'lamina_sakura', 'west': 'lamina_sakura'}) for k in range(3)]
    elif fer == 'arco': [(g.haste(f, (-6, 13, 0), (-6, 13 + s * 8, 1.2), 1, 'casca_flor'), g.haste(f, (-6, 13 + s * 8, 1.2), (-6, 13 + s * 13, 4.4), .8, 'casca_flor')) for s in (-1, 1)]; g.centro(f, (-6, 13, 4.4), (.15, 26, .15), 'branco')
    return g, an
