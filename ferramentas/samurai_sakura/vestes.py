"""Chapeu, roupas com capa ao vento, asas, espadas e a bola de cristal."""
import math
from geo import *
VEL = "math.min(q.modified_move_speed,1)"
def onda(amp, vel, fase, base=0, corre=0, sobe=0):
    e = f"{r3(base)}+math.sin(q.life_time*{vel}+{r3(fase)})*{r3(amp)}"
    if corre: e += f"+{VEL}*({r3(corre)}+math.sin(q.life_time*{vel * 3}+{r3(fase * 1.5)})*{r3(amp * 1.4)})"
    if sobe: e += f"+math.clamp(q.vertical_speed*-6,-0.3,1)*{r3(sobe)}"
    return e
def fita(g, an, nome, pai, topo, larg, segs, comp, tiles, amp=4, vel=95, fase=0, base=0, corre=9, sobe=14, abre=0, prof=.35, larg2=None, lado=0, vira=False):
    """tecido pendurado: uma corrente de pedacos, cada um balanca um pouco depois do outro"""
    x, y, z = topo; ant = pai
    for i in range(segs):
        n = f"{nome}{i}"; g.osso(n, ant, (x, y, z), (base if i == 0 else 0, 0, lado if i == 0 else 0)); w = larg + ((larg2 or larg) - larg) * (i + .5) / segs
        t = tiles[min(i, len(tiles) - 1)] if isinstance(tiles, list) else tiles
        g.cubo(n, (x - w / 2, y - comp - .25, z - prof / 2), (w, comp + .3, prof), t, vira=vira)
        s = (.5 + i * .28); k = [onda(amp * s, vel, fase - i * 46, 0, corre * (1 - i / segs * .55), sobe * (1 - i / segs * .6)), 0, 0 if not abre else onda(abre * s, vel * .7, fase - i * 50)]
        an[n] = {"rotation": k}; y -= comp; ant = n
    return ant
def petalas_soltas(g, an, pai, c, raio, n, t='petala', tam=2.2, vel=60, alt=3, pre='solta'):
    for i in range(n):
        o = g.osso(f"{pre}{i}", pai, c); a = i * 360 / n; q = g.osso(f"{pre}{i}p", o, (c[0], c[1], c[2] - raio)); g.centro(q, (c[0], c[1], c[2] - raio), (tam, tam, 0), t)
        an[o] = {"rotation": [0, f"{r3(a)}+q.life_time*{vel}", 0], "position": [0, f"math.sin(q.life_time*{vel}+{i * 77})*{alt}", 0]}; an[q] = {"rotation": [f"q.life_time*{90 + i * 13}", f"q.life_time*{70 + i * 9}", 30]}

# ---------- chapeu ----------
def chapeu(pos, costas=False):
    g = Geo('chapeu_costas' if costas else 'chapeu', pos, 5, 5, 1.8); g.d["texture_width"] = g.d["texture_height"] = 256; an = {}
    if costas:
        g.osso('body', None, (0, 24, 0)); r = g.osso('aba', 'body', (0, 22, 3.4), (82, 0, 0)); an['aba'] = {"rotation": [onda(1.2, 80, 0, 0, 5, 0), 0, onda(1, 60, 30)]}; cy = 22; cz = 3.4
    else: g.osso('head', None, (0, 24, 0)); r = g.osso('aba', 'head', (0, 31, 0), (-4, 0, 0)); cy = 29.2; cz = 0
    # perfil do cone: aba larga e levemente curvada, ponta arredondada
    perfil = [(0, 8.2), (1.6, 7.9), (4.2, 6.6), (8, 4.1), (11.6, 1.7), (14.2, .2), (14.8, -.35)]; N = 28; quads, uvs = [], []
    P = lambda R, h, k: (math.sin(k * math.tau / N) * R, cy + h, cz + math.cos(k * math.tau / N) * R)
    def U(R, k, baixo): c = 192 if baixo else 64; return (c + math.sin(k * math.tau / N) * R / 14.8 * 62.5, 64 + math.cos(k * math.tau / N) * R / 14.8 * 62.5)
    for baixo in (0, 1):
        for (R0, h0), (R1, h1) in zip(perfil, perfil[1:]):
            d = .35 if baixo else 0
            for k in range(N):
                q = [P(R1, h1 - (0 if R1 > 14.5 else d), k), P(R1, h1 - (0 if R1 > 14.5 else d), k + 1), P(R0, h0 - d, k + 1), P(R0, h0 - d, k)]; u = [U(R1, k, baixo), U(R1, k + 1, baixo), U(R0, k + 1, baixo), U(R0, k, baixo)]
                if baixo: q, u = q[::-1], u[::-1]
                if R0 == 0: q, u = ([q[0], q[1], q[2]], [u[0], u[1], u[2]]) if not baixo else ([q[1], q[2], q[3]], [u[1], u[2], u[3]])
                quads.append(q); uvs.append(u)
    g.osso('palha', r, (0, cy, cz)); g.malha('palha', quads, uvs=uvs); return g, an
def chapeu_enfeites(pos, costas=False):
    """flores, corda e fitas vao num modelo separado do atlas"""
    g = Geo('chapeu_costas_enfeite' if costas else 'chapeu_enfeite', pos, 5, 5, 1.8); an = {}
    if costas: g.osso('body', None, (0, 24, 0)); r = g.osso('aba', 'body', (0, 22, 3.4), (82, 0, 0)); an['aba'] = {"rotation": [onda(1.2, 80, 0, 0, 5, 0), 0, onda(1, 60, 30)]}; cy, cz = 22, 3.4
    else: g.osso('head', None, (0, 24, 0)); r = g.osso('aba', 'head', (0, 31, 0), (-4, 0, 0)); cy, cz = 29.2, 0
    for i, (a, R, t) in enumerate([(2.3, 9.4, 4.6), (2.62, 10.6, 3.6), (1.98, 10.8, 3.4), (2.38, 12.6, 2.8)]):
        x, z = math.sin(a) * R, math.cos(a) * R; h = (14.4 - R) * .66 + .55; o = g.osso(f'fl{i}', r, (x, cy + h, cz + z), (-math.cos(a) * 33, 0, math.sin(a) * 33)); g.centro(o, (x, cy + h, cz + z), (t, .01, t), 'flor'); g.centro(o, (x, cy + h + .5, cz + z), (t * .6, .01, t * .6), 'flor', rot=(0, 36, 0)); g.centro(o, (x, cy + h - .2, cz + z), (t * 1.5, .01, t * 1.5), 'penugem', rot=(0, 20, 0))
    g.centro(r, (0, cy + 8.2, cz), (1.6, 1, 1.6), 'obi')
    if not costas:
        for s in (-1, 1): fita(g, an, f'corda{s + 1}', r, (s * 4.7, cy + 1.2, -.6), .8, 3, 2.4, 'obi', 4, 90, s * 40, 0, 4, 6, 3, .3)
        fita(g, an, 'fitaa', r, (7.6, cy + .4, 9), 1.5, 5, 2.6, ['obi', 'petalas_claras', 'petalas_claras', 'espalhadas'], 6, 100, 0, 8, 26, 14, 5, .1); fita(g, an, 'fitab', r, (5.2, cy + .4, 10.4), 1.3, 4, 2.6, ['obi', 'petalas', 'petalas', 'espalhadas'], 6, 100, 60, 10, 26, 14, 5, .1)
    return g, an

# ---------- roupas ----------
ESTILOS = {
 'noite': dict(nome='Noite de Sakura', capa='longa', t={}, capa_t=['pano', 'pano', 'pano_petala', 'pano', 'pano'], ombro='laca'),
 'primavera': dict(nome='Primavera Branca', capa='cachecol', t={'pano': 'pano_branco', 'barra': 'barra_branco', 'pano_petala': 'pano_branco_petala', 'obi': 'obi_ouro', 'gola': 'pano_rosa'}, capa_t=['pano_branco', 'pano_branco', 'pano_branco_petala', 'pano_branco'], ombro='laca_branca'),
 'carmesim': dict(nome='Lua Carmesim', capa='casaca', t={'pano': 'pano_vinho', 'barra': 'barra_vinho', 'pano_petala': 'pano_vinho_petala', 'obi': 'obi_preto', 'gola': 'pano'}, capa_t=['pano_vinho', 'pano_vinho', 'pano_vinho_petala', 'pano_vinho', 'pano_vinho'], ombro='laca_rosa'),
 'jade': dict(nome='Guardião de Jade', capa='haori', t={'pano': 'pano_verde', 'barra': 'barra_verde', 'pano_petala': 'pano_verde_petala', 'obi': 'obi_ouro', 'gola': 'pano_branco'}, capa_t=['pano_verde', 'pano_verde_petala', 'pano_verde', 'pano_verde'], ombro='laca_verde', mon='obi_ouro'),
 'violeta': dict(nome='Tempestade Violeta', capa='haori', t={'pano': 'pano_roxo', 'barra': 'barra_roxo', 'pano_petala': 'pano_roxo_petala', 'obi': 'obi_preto', 'gola': 'pano'}, capa_t=['pano_roxo', 'pano_roxo', 'pano_roxo_petala', 'pano_roxo', 'pano_roxo'], ombro='laca_roxa', faixas='pano_rosa'),
 'imperador': dict(nome='Imperador das Flores', capa='longa', t={'pano': 'pano_neve', 'barra': 'barra_ouro', 'pano_petala': 'pano_ouro_petala', 'obi': 'obi_vermelho', 'gola': 'pano_ouro', 'laca': 'laca_ouro'}, capa_t=['pano_neve', 'pano_neve', 'pano_neve', 'pano_neve', 'pano_ouro'], ombro='laca_ouro'),
 'kitsune': dict(nome='Kitsune das Neves', capa='haori', t={'pano': 'pano_neve', 'barra': 'barra_neve', 'pano_petala': 'pano_neve_petala', 'obi': 'obi_vermelho', 'gola': 'pano_vinho', 'laca': 'laca_vermelha'}, capa_t=['pano_neve', 'pano_neve_petala', 'pano_neve', 'pano_neve', 'pano_vinho'], ombro='laca_vermelha'),
 'aurora': dict(nome='Hashira da Aurora', capa='haori', t={'pano': 'pano_azul', 'barra': 'barra_azul', 'pano_petala': 'pano_azul_petala', 'obi': 'obi_ouro', 'gola': 'pano_branco'}, capa_t=['xadrez', 'xadrez', 'pano_azul_petala', 'xadrez'], ombro=None, meio='xadrez'),
}
def asas(g, an, pai='body'):
    """asas de petalas; a animacao de quem nao tem asas encolhe o osso"""
    g.osso('asas', pai, (0, 21, 2.4))
    for s, l in ((-1, 'd'), (1, 'e')):
        a = g.osso(f'asa_{l}', 'asas', (s * 1.5, 21, 2.6)); b = g.osso(f'asa_{l}2', a, (s * 12, 25, 3)); c = g.osso(f'asa_{l}3', b, (s * 22, 23, 3.4))
        g.cubo(a, (min(s * 1.5, s * 12.5), 20.6, 2.3), (11, 1.4, 1.1), 'casca_flor', rot=(0, 0, s * -20), piv=(s * 1.5, 21, 2.6)); g.cubo(b, (min(s * 12, s * 22), 24.4, 2.6), (10, 1.1, .9), 'casca_flor', rot=(0, 0, s * 12), piv=(s * 12, 25, 3))
        for i in range(6): x = s * (3 + i * 1.8); h = 11 + i * 1.6; g.cubo(a, (x - 2, 21 + i * .6 - h, 2.7 + (i % 2) * .16), (4.4, h, 0), 'pena', rot=(0, 0, s * (6 + i * 3)), piv=(x, 21 + i * .6, 2.7))
        for i in range(6): x = s * (12.5 + i * 1.7); h = 19 - i * .3; g.cubo(b, (x - 2.1, 25 - i * .25 - h, 2.95 + (i % 2) * .16), (4.6, h, 0), 'pena', rot=(0, 0, s * (24 + i * 5)), piv=(x, 25 - i * .25, 3))
        for i in range(5): h = 18 - i * 1.6; g.cubo(c, (s * 22 - 2.2, 23 - h, 3.2 + (i % 2) * .16), (4.4, h, 0), 'pena', rot=(0, 0, s * (54 + i * 13)), piv=(s * 22, 23, 3.4))
        for i in range(9): x = s * (2.5 + i * 2); g.centro(a if i < 5 else b, (x, 22.2 + min(i, 5) * .55, 2.5), (3.6, 3.2, 1.2), 'petalas_claras' if i % 2 else 'petalas', rot=(0, 0, i * 25))
def capa(g, an, nome, t, topo, barra, comp, segs, cols, y=24.2, z=3.4, corre=11, fase=0, meio=0):
    """um pano inteiro: as colunas ficam sobrepostas e ondulam quase juntas, entao nunca vira tirinha solta"""
    w, w2 = topo / cols * 1.14, barra / cols * 1.2
    for i in range(cols):
        k = i - (cols - 1) / 2; fita(g, an, f'{nome}{i}_', 'body', (meio + k * topo / cols, y, z + (i % 2) * .16), w, segs, comp / segs, t, 3.2, 74, fase + i * 16, 5, corre, 13, .5, .35, w2, k * (barra - topo) / cols / comp * 57)
def roupa(pos, chave):
    if 'f' in ESTILOS[chave]: import vestes2, vestes3; return (vestes3 if chave in vestes3.ESTILOS else vestes2).roupa(pos, chave)
    E = ESTILOS[chave]; g = Geo(f'roupa_{chave}', pos, 7, 6, 1.4, E['t']); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'rightArm', 'leftArm')]
    c, t = E['capa'], E['capa_t']; lado = lambda s, n='pano': E['meio'] if E.get('meio') and s < 0 and n == 'pano' else n
    # quimono por baixo, gola cruzada em duas camadas e obi com cordao e pingente
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.28, f={'up': None})
    for s in (-1, 1): g.cubo('body', (s * 1.55 - .75, 14.6, -2.62), (1.5, 9.6, .4), 'gola' if s < 0 else 'pano_branco', rot=(0, 0, s * -17), piv=(0, 14.6, -2.6)); g.cubo('body', (s * 1.9 - .2, 14.8, -2.72), (.4, 9.4, .4), 'ouro', rot=(0, 0, s * -17), piv=(0, 14.6, -2.6))
    g.cubo('body', (-4.2, 12.4, -2.35), (8.4, 3.4, 4.7), 'obi', inf=.32); g.cubo('body', (-4.2, 13.7, -2.4), (8.4, .7, 4.8), 'ouro', inf=.42); g.centro('body', (0, 14.05, -3.05), (2.5, 2.5, .3), 'ouro', rot=(0, 0, 45)); g.centro('body', (0, 14.05, -3.28), (2.3, 2.3, .1), 'flor')
    for i in (0, 1): fita(g, an, f'pingente{i}_', 'body', (-1.9 - i * .7, 13.6, -3.1), .55, 3, 1.5 + i * .4, ['obi', 'obi', 'petalas_claras'], 5, 96, i * 50, 0, -6, -8, 4, .2)
    # haori: costas, frente aberta com friso dourado, ombros e abas presas na cintura
    g.cubo('body', (-4.5, 13, 2.3), (4.5, 11.2, .5), lado(-1), inf=.2); g.cubo('body', (0, 13, 2.3), (4.5, 11.2, .5), lado(1), inf=.2)
    for s in (-1, 1):
        P = lado(s); g.cubo('body', (s * 3.75 - .95, 13, -2.8), (1.9, 11.1, .5), P, inf=.16); g.cubo('body', (s * 2.72 - .24, 13, -2.95), (.48, 11, .5), 'ouro', inf=.03); g.cubo('body', (s * 4.5 - .25, 13, -2.5), (.5, 11, 5), P, inf=.14); g.cubo('body', (s * 3 - 1.7, 23.9, -2.6), (3.4, .6, 5.2), P, inf=.1)
        fita(g, an, f'aba{s + 1}', 'body', (s * 3.45, 13.1, -2.75), 2.7, 3, 3.3, [P, 'pano_petala', 'barra'], 2.4, 85, s * 40, -5, -7, -6, .8, .35, 3.1, s * 3)
        g.osso(f'ladoo{s + 1}', 'body', (s * 4.6, 13, 0)); g.cubo(f'ladoo{s + 1}', (s * 4.6 - .2, 9.6, -2.6), (.4, 3.6, 5.2), P); g.osso(f'lado{s + 1}', f'ladoo{s + 1}', (s * 4.6, 9.6, 0)); g.cubo(f'lado{s + 1}', (s * 4.6 - .2, 3.6, -2.8), (.4, 6.1, 5.6), 'barra'); an[f'ladoo{s + 1}'] = {"rotation": [0, 0, onda(1.2, 80, s * 60, s * 5)]}; an[f'lado{s + 1}'] = {"rotation": [onda(1.6, 90, s * 30, 0, 6), 0, onda(1.8, 80, s * 60 - 50, s * 3)]}
    capa(g, an, 'cauda', ['pano', 'pano', 'pano_petala', 'pano'], 8.8, 10.4, 11.6 if c == 'haori' else 9.6, 4, 3, 13.1, 2.7, 13)
    # laco nas costas so aparece quando nao ha capa por cima
    if c in ('haori', 'cachecol'):
        g.cubo('body', (-1.3, 12.7, 2.9), (2.6, 2.8, 1), 'obi'); [g.cubo('body', (s * 2.5 - 1.6, 13.1, 3), (3.2, 2, .7), 'obi', rot=(0, 0, s * 20)) for s in (-1, 1)]
        for s in (-1, 1): fita(g, an, f'laco{s + 1}', 'body', (s * 1.1, 12.8, 3.5), 1.3, 4, 2.3, ['obi'], 4, 88, s * 40, 5, 13, 12, 2, .2, None, s * 6)
        # brasao de cinco petalas nas costas
        g.centro('body', (0, 19.6, 3.12), (6.6, 6.6, .02), 'aro'); g.centro('body', (0, 19.6, 3.2), (4, 4, .02), 'flor')
    # mangas largas: abrem no pulso, com o bolso pendurado atras
    for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
        x = s * 6; P = lado(s); g.cubo(b, (x - 2, 13.4, -2), (4, 10.6, 4), P, inf=.42); g.cubo(b, (x - 2.2, 14, -2.3), (4.4, 4.6, 4.8), 'pano_petala' if P == 'pano' else P, inf=.4); g.cubo(b, (x - 2.25, 13.5, -2.35), (4.5, .6, 5), 'ouro', inf=.44)
        o = g.osso(f'manga{s + 1}', b, (x, 15, 2.6)); g.cubo(o, (x - 2.1, 10, 1.7), (4.2, 5.4, 1.5), 'barra', inf=.12); an[o] = {"rotation": [onda(4, 84, s * 70, 3, 10, 14), 0, onda(2, 70, s * 30)]}
        g.cubo(b, (x - 2, 12.9, -2), (4, 1.6, 4), 'laca', inf=.26)
        if E['ombro'] and c != 'longa':     # ombreiras de laca, uma lamina sobre a outra
            for i in range(3): g.cubo(b, (s * 7.2 + (0 if s > 0 else -2) + s * i * .3, 21.7 - i * 1.9, -2.8 - i * .12), (2, 2.4, 5.6 + i * .24), E['ombro'], rot=(0, 0, s * (22 - i * 6)), piv=(s * 7, 23.5, 0))
            g.centro(b, (s * 8.1, 24.1, 0), (2, .6, 5.6), 'ouro', rot=(0, 0, s * 24)); g.centro(b, (s * 9.05, 21.6, 0), (.1, 2.6, 2.6), 'flor', rot=(0, 0, s * 20))
    # bainha na cintura
    g.osso('bainha', 'body', (4.4, 13, -1), (58, 8, 0)); g.cubo('bainha', (4.7, -2.5, -1.7), (1.2, 19, 1.7), 'laca'); g.cubo('bainha', (4.55, 13, -1.85), (1.5, 1.2, 2), 'ouro'); g.cubo('bainha', (4.55, -3.2, -1.85), (1.5, 1.4, 2), 'ouro'); g.cubo('bainha', (4.6, 8.6, -1.8), (1.4, 2.2, 1.9), 'obi'); an['bainha'] = {"rotation": [onda(1.5, 70, 0, 0, 5), 0, 0]}
    broche = lambda y, z: (g.centro('body', (0, y, z), (2.6, 2.6, .4), 'ouro', rot=(0, 0, 45)), g.centro('body', (0, y, z - .28), (2.4, 2.4, .1), 'flor'))
    if c == 'longa':       # capa grande de um pano so, gola alta e ombros de petala
        capa(g, an, 'capa', t, 11, 18, 22.5, 6, 4); g.cubo('body', (-6.2, 23.5, -2.7), (12.4, 1.2, 6.4), 'pano', inf=.15); g.cubo('body', (-6.3, 23.1, 3), (12.6, 1.2, .8), 'ouro'); gola(g, 'pano', 'pano_rosa'); broche(23.4, -3.3)
        for s in (-1, 1):
            g.cubo('body', (s * 3.1 - 2.6, 23.2, -3.12), (5.2, .5, .5), 'ouro', rot=(0, 0, s * 7))
            for i in range(4): g.centro('body', (s * (5 + i * .55), 24.7 - i * .3, -1.8 + i * 1.2), (3.4, .7, 3.4), 'petalas_claras' if i % 2 else 'petalas', rot=(i * 12 - 18, i * 30, s * 18))
    elif c == 'casaca':    # casaca de gola em petala, capa partida em duas que cruza atras
        for s in (-1, 1): capa(g, an, f'capa{s + 1}', t, 6, 10, 21, 6, 2, 24.2, 3.4 + (s + 1) * .12, 12, s * 20, s * 3.1)
        g.cubo('body', (-6, 23.4, -2.7), (12, 1.3, 6.4), 'pano', inf=.18)
        for a, w in ((-58, 5), (-24, 5.4), (8, 5.6), (40, 5.4), (72, 5)): o = g.osso(f'pet{a}', 'body', (0, 23.8, .4), (0, a - 8, 0)); g.cubo(o, (-w / 2, 23.8, 4.4), (w, 5, .4), 'pano', rot=(24, 0, 0), piv=(0, 23.8, 4.6)); g.cubo(o, (-w / 2 + .3, 24, 4.2), (w - .6, 4.5, .2), 'pano_rosa', rot=(24, 0, 0), piv=(0, 23.8, 4.6)); g.cubo(o, (-w / 2, 28.6, 4.35), (w, .5, .5), 'ouro', rot=(24, 0, 0), piv=(0, 23.8, 4.6))
        broche(23.3, -3.2)
    elif c == 'cachecol':  # cachecol enrolado, com duas pontas compridas ao vento
        L = E.get('lenco', 'pano_rosa'); g.cubo('body', (-4.5, 23.1, -3), (9, 2.2, 6), L, inf=.32); g.cubo('body', (-4.7, 22.3, -3.2), (9.4, 1.2, 6.4), L, inf=.1); g.cubo('body', (-3, 20.4, -3.5), (3, 3, .8), L, rot=(0, 0, 14))
        for i, x in enumerate((-2.2, 1.4)): fita(g, an, f'ponta{i}_', 'body', (x, 23.9, 3.5 + i * .3), 2.8, 8, 2.7, [L, L, L, L, L, 'petalas_claras', 'petalas_claras', 'petalas'], 4.5, 98, i * 70, 8, 13, 12, 2.4, .3, 3.3, 3 - i * 6)
    if E.get('faixas'):    # duas faixas finas cruzando o peito e soltas nas costas
        L = E['faixas']; g.cubo('body', (-.6, 13.6, -3), (1.2, 12.4, .3), L, rot=(0, 0, 38), piv=(0, 19.4, -3)); g.cubo('body', (-.6, 13.6, 2.95), (1.2, 12.4, .3), L, rot=(0, 0, -38), piv=(0, 19.4, 3))
        for i, x in enumerate((3, 4.2)): fita(g, an, f'faixa{i}_', 'body', (x, 23.6, 3.2 + i * .25), 1.2, 6, 2.6 + i * .3, [L, L, L, L, 'petalas_claras', 'petalas'], 5, 100, i * 60, 7, 14, 12, 3, .2, 1.7, 5)
        broche(19.6, -3.2)
    x = E.get('extra')
    if x == 'aureola':     # roda dourada de flores girando atras da cabeca
        o = g.osso('aureola', 'body', (0, 28, 5)); g.centro(o, (0, 28, 5.6), (17, 17, .02), 'aro'); an[o] = {"rotation": [0, 0, "q.life_time*24"]}
        for i in range(8): r = g.osso(f'raio{i}', o, (0, 28, 5.6), (0, 0, i * 45)); g.cubo(r, (-.4, 34, 5.4), (.8, 3.2, .4), 'ouro'); g.centro(r, (0, 38, 5.6), (2.6, 2.6, .02), 'flor')
    elif x == 'rabos':     # tres caudas de raposa: descem do quadril e a ponta sobe
        for i in range(3):
            ant, z = 'body', 2.8
            for k in range(8): n = g.osso(f'rabo{i}_{k}', ant, (0, 12.4, z), ((-46 + abs(i - 1) * 6, (i - 1) * 30, 0) if k == 0 else (15 if k > 1 else 5, (i - 1) * -3, 0))); w = (1.6, 2.4, 3.1, 3.6, 3.8, 3.5, 2.7, 1.5)[k]; g.cubo(n, (-w / 2, 12.4 - w / 2, z - .3), (w, w, 2.7), 'pelo_branco' if k < 5 else 'petalas_claras' if k < 7 else 'petalas'); an[n] = {"rotation": [onda(3, 85, -k * 34 + i * 50, 0, 3), onda(4.5, 70, -k * 34 + i * 70), 0]}; z += 2.3; ant = n
    return g, an
def gola(g, fora, dentro):
    for a, w in ((-70, 3.6), (-35, 4), (0, 4.4), (35, 4), (70, 3.6)): o = g.osso(f'gola{a}', 'body', (0, 24.2, 0), (0, a, 0)); g.cubo(o, (-w / 2, 24.2, 4.5), (w, 3.4, .4), fora, rot=(12, 0, 0), piv=(0, 24.2, 4.6)); g.cubo(o, (-w / 2, 24.3, 4.3), (w, 3.1, .2), dentro, rot=(12, 0, 0), piv=(0, 24.2, 4.6))
def so_asas(pos): g = Geo('so_asas', pos, 8, 6, 1.5); an = {}; g.osso('body', None, (0, 24, 0)); asas(g, an); return g, an
def hakama(pos, chave):
    if ESTILOS[chave].get('calca') == 'justa': import vestes2; return vestes2.calca(pos, chave)
    g = Geo(f'hakama_{chave}', pos, 4, 4, .8, ESTILOS[chave]['t']); an = {}; g.osso('body', None, (0, 24, 0)); g.cubo('body', (-4, 11.4, -2), (8, 1.6, 4), 'pano', inf=.32)
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
        x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, 6.4, -2), (4, 5.6, 4), 'pano', inf=.32); g.cubo(b, (x - 2.1, 3.8, -2.2), (4.2, 4, 4.4), 'pano_petala', inf=.42); g.cubo(b, (x - 2.2, 2.3, -2.4), (4.4, 2, 4.8), 'barra', inf=.55); g.cubo(b, (x - 2.2, 4.1, -2.4), (4.4, .35, 4.8), 'ouro', inf=.5)
        for i in range(4): g.cubo(b, (x - 1.75 + i * .98, 4.4, -2.78), (.5, 7.2, .3), 'pano', inf=.05)
        o = g.osso(f'solta{s + 1}', b, (x, 7, 2.5)); g.cubo(o, (x - 2.1, 2.4, 2.5), (4.2, 4.8, .35), 'barra'); an[o] = {"rotation": [onda(2.5, 90, s * 50, 4, 10, 12), 0, 0]}
    return g, an
def tabi(pos, chave):
    if ESTILOS[chave].get('calca') == 'justa': import vestes2; return vestes2.bota(pos, chave)
    g = Geo(f'tabi_{chave}', pos, 4, 3, .5, ESTILOS[chave]['t'])
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
        x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, .4, -2), (4, 3, 4), 'pano_branco', inf=.3); g.cubo(b, (x - 1.9, .5, -3.3), (3.8, 1.6, 1.4), 'pano_branco', inf=.25); g.cubo(b, (x - 2.3, -.3, -3.7), (4.6, .8, 6.2), 'palha', inf=.08); g.cubo(b, (x - 2, 3.2, -2), (4, 3.4, 4), 'laca', inf=.42)
        for k in (-1, 1): g.cubo(b, (x + k * .9 - .3, .9, -3.7), (.6, 1.6, 2.4), 'obi', rot=(-14, k * 18, 0))
        g.cubo(b, (x - 2.1, 2.7, -2.1), (4.2, .7, 4.2), 'obi', inf=.36)
    return g, {}

# ---------- armas (lamina sobe em +y a partir da mao) ----------
# ---- a katana de verdade: folha curva feita ponto a ponto, com espinha, vinco, tempera em onda e ponta cortada
SORI = 25   # graus de curva do cabo ate a ponta
def curva_da_lamina(comp, sori, u, y0, z0=0., x0=-6.):
    """ponto e inclinacao da linha do meio: um arco so, como a lamina curva para tras. u de 0 a 1"""
    a = math.radians(sori); R = comp / a; t = a * u; return (x0, y0 + math.sin(t) * R, z0 + (1 - math.cos(t)) * R), t
def _poe(g, o, q, uv): Q, U = g.canos.setdefault(o, ([], [])); Q.append(q); U.append(uv)
def lamina(g, o, comp, larg, t, y0=15.6, esp=.36, sori=SORI, segs=16, luz='luz_rosa'):
    X, Y = g.pos[t]; LX, LY = g.pos[luz]; E = []
    for i in range(segs + 1):
        u = i / segs; (x, y, z), a = curva_da_lamina(comp, sori, u, y0); w = larg * (1 - .16 * u); k = max(0, (u - .9) / .1); f, tr = (math.sin(a), -math.cos(a)), -w / 2; corta = 1 - k ** 1.7   # na ponta o fio sobe ate a espinha
        P = lambda dx, d: (x + dx, y + f[0] * d, z + f[1] * d); e = esp * (1 - .35 * u) / 2; vinco = tr + w * .36 * (1 - k * .5); E.append((P(-e * .5, tr), P(e * .5, tr), P(-e, vinco * corta + tr * (1 - corta)), P(e, vinco * corta + tr * (1 - corta)), P(0, tr + w * corta), P(0, tr + w * corta + .16 * corta), P(0, tr - .1)))
    for i in range(segs):
        A, B = E[i], E[i + 1]; v0, v1 = Y + 31.5 - (i % 2) * 15.5, Y + 31.5 - (i % 2) * 15.5 - 15.5
        for m, r, lado in ((0, 2, -1), (1, 3, 1)):
            for a, b, x0, x1 in ((m, r, X + .5, X + 10), (r, 4, X + 10, X + 31.5)):
                q, uv = [A[a], A[b], B[b], B[a]], [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]
                if lado > 0: q.reverse(); uv.reverse()
                _poe(g, o, q, uv)
        for a, b in ((0, 6), (6, 1)): _poe(g, o, [A[b], A[a], B[a], B[b]], [(X + 1, v0), (X + 4, v0), (X + 4, v1), (X + 1, v1)])
        for d in (1, -1): q = [A[4], A[5], B[5], B[4]]; _poe(g, o, q if d > 0 else q[::-1], [(LX + 13, LY + 4), (LX + 19, LY + 4), (LX + 19, LY + 8), (LX + 13, LY + 8)])
def saia_da_lamina(g, o, y0, larg, t='ouro'):
    """habaki: a peca de metal que prende a folha na guarda"""
    g.cubo(o, (-6.34, y0 - .3, -larg / 2 - .12), (.68, 1.5, larg + .24), t); g.cubo(o, (-6.28, y0 + 1.2, -larg / 2 - .06), (.56, .3, larg + .12), 'gola')
def tsuba(g, an, y, r, t='petalas', aro='ouro', gira=0):
    """guarda em flor de cerejeira: cinco petalas com a pontinha partida, borda de metal e um relevo claro por cima"""
    b = g.osso('guarda', 'item', (-6, y, 0)); n = 50
    if gira: an['guarda'] = {"rotation": [0, f"q.life_time*{gira}", 0]}
    def raio(i, k): f = (i / n * 5) % 1; d = abs(f - .5) * 2; return r * k * (.62 + .38 * (1 - d ** 2.6)) * (1 - .13 * max(0, 1 - abs(f - .5) * 9))
    P = lambda i, k, h: (-6 + math.sin(i / n * math.tau) * raio(i, k), y + h, math.cos(i / n * math.tau) * raio(i, k))
    def disco(k, h, tile, cima):
        X, Y = g.pos[tile]; U = lambda i: (X + 16 + math.sin(i / n * math.tau) * 15 * raio(i, 1) / r, Y + 16 + math.cos(i / n * math.tau) * 15 * raio(i, 1) / r)
        for i in range(n): q, uv = [(-6, y + h, 0), P(i, k, h), P(i + 1, k, h), P(i + 1, k, h)], [(X + 16, Y + 16), U(i), U(i + 1), U(i + 1)]; _poe(g, b, q if cima else [q[0], q[2], q[1], q[1]], uv if cima else [uv[0], uv[2], uv[1], uv[1]])
    def borda(k0, h0, k1, h1, tile):
        X, Y = g.pos[tile]
        for i in range(n): _poe(g, b, [P(i, k0, h0), P(i + 1, k0, h0), P(i + 1, k1, h1), P(i, k1, h1)], [(X + 2 + i % 7 * 4, Y + 28), (X + 5 + i % 7 * 4, Y + 28), (X + 5 + i % 7 * 4, Y + 20), (X + 2 + i % 7 * 4, Y + 20)])
    borda(1, -.22, 1, .22, aro); borda(1, .22, .86, .3, aro); borda(.86, -.3, 1, -.22, aro); disco(.86, .3, t, True); disco(.86, -.3, t, False)
    borda(.5, .3, .46, .52, 'petalas_claras'); disco(.46, .52, 'petalas_claras', True); borda(.46, -.52, .5, -.3, 'petalas_claras'); disco(.46, -.52, 'petalas_claras', False)
def cabo(g, y=15., comp=7.8, t='punho', fim='ouro'):
    """punho oval com o cordao trancado, um tico curvo, tampa e aro de metal"""
    n = 6
    for i in range(n): a, b = i / n, (i + 1) / n; z = lambda k: .22 * math.sin(k * math.pi * .5) ** 2; g.cano('item', (-6, y - comp * a, z(a)), (-6, y - comp * b, z(b)), .82 - .06 * math.sin(a * math.pi), .82 - .06 * math.sin(b * math.pi), t, 10, ex=.66, ey=1.06, v0=(i % 2) * .5, v1=(i % 2) * .5 + .5)
    g.cano('item', (-6, y + .1, 0), (-6, y - .6, 0), .96, .92, fim, 10, ex=.68, ey=1.08); g.cano('item', (-6, y - comp + .5, .22), (-6, y - comp - .25, .24), .9, .84, fim, 10, ex=.7, ey=1.1); g.fecha('item', (-6, y - comp - .25, .24), (0, -1, 0), .62, fim, 10)
def florida(g, pai, comp, larg, y0, n, tam=1.5, ate=.6):
    """um ramo gravado na folha, que floresce perto da guarda e rareia ate sumir"""
    for i in range(n):
        u = .05 + (i + .5) / n * ate; (x, y, z), a = curva_da_lamina(comp, SORI, u, y0); z += (.2 if i % 2 else -.12) * larg; d = tam * (1 - i / n * .5); gr = math.degrees(a)
        for s in (-1, 1):
            g.centro(pai, (x + s * .2, y, z), (.02, comp * ate / n * 1.05, .16), 'casca_flor', rot=(gr + (16 if i % 2 else -16), 0, 0)); g.centro(pai, (x + s * .24, y + .3, z), (.02, d, d), 'flor', rot=(i * 31, 0, 0))
            if i % 2 == 0: g.centro(pai, (x + s * .22, y + 1.1, z + .2), (.02, d * .6, d * .6), 'petala', rot=(40 + i * 24, 0, 0))
def viva(g, an, L, gira=0):
    """o corpo da Lamina Viva: folha larga, ramo em flor e plumas na espinha que respiram"""
    cabo(g, 15, 8, 'casca_flor', 'petalas'); tsuba(g, an, 15.3, 3.6, gira=gira); saia_da_lamina(g, 'item', 15.6, 2.4, 'petalas'); g.osso('fio0', 'item', (-6, 15.6, 0)); lamina(g, 'fio0', 28, 2.4, 'lamina_sakura', esp=.5); florida(g, 'fio0', 28, 2.4, 15.6, 9, 1.9, .8)
    for i in range(10):
        (x, y, z), a = curva_da_lamina(28, SORI, .04 + i * .088, 15.6); z += 1.2; o = g.osso(f'pv{i}', 'fio0', (x, y, z)); g.centro(o, (x, y, z + .7), (.02, 3.2, 2.2), 'pena', rot=(math.degrees(a) - 24, 0, 0)); an[o] = {"rotation": [f"math.sin({L}*140-{i * 34})*9", 0, 0], "scale": f"1+math.sin({L}*140-{i * 34})*0.16"}
def espadas(pos):
    out = {}
    # a Katana Sakura: aco rosado com um galho florido subindo pela lamina
    g = Geo('espada_sakura', pos, 5, 5, 1); an = {}; de_mao(g); cabo(g); tsuba(g, an, 15.3, 2.7); saia_da_lamina(g, 'item', 15.6, 1.7); g.osso('fio0', 'item', (-6, 15.6, 0)); lamina(g, 'fio0', 28, 1.7, 'lamina_sakura'); florida(g, 'fio0', 28, 1.7, 15.6, 6, 1.35, .42)
    for s in (-1, 1): g.centro('item', (-6 + s * .58, 11.2, .1), (.1, 1.5, 1.5), 'ouro', rot=(45, 0, 0)); g.centro('item', (-6 + s * .66, 11.2, .1), (.02, 1.5, 1.5), 'flor')
    for s in (-1, 1): fita(g, an, f'fita{s + 1}', 'item', (-6 + s * .2, 7.4, 1.), .9, 5, 1.8, ['obi', 'obi', 'petalas_claras', 'petalas_claras', 'espalhadas'], 8, 110, s * 40, 8, 18, 10, 7, .1)
    out['espada_sakura'] = (g, an)
    # a Lamina Viva: ele mesmo em forma de katana. A lamina respira, os botoes abrem e fecham
    g = Geo('espada_viva', pos, 6, 6, 1); an = {}; de_mao(g); viva(g, an, 'q.life_time', 18)
    for s in (-1, 1): g.centro('item', (-6 + s * .62, 15.4, 0), (.1, 1.5, 1.5), 'olho'); fita(g, an, f'fita{s + 1}', 'item', (-6 + s * .3, 7.3, .9), 1.1, 6, 1.9, ['petalas', 'petalas_claras', 'petalas', 'petalas_claras', 'penugem', 'espalhadas'], 10, 120, s * 40, 8, 18, 10, 9, .1)
    out['espada_viva'] = (g, an)
    import samurai, sys; g = Geo('espada_samurai', pos, 5, 5, 1); an = {}; de_mao(g); samurai.espada(g, an, sys.modules[__name__]); out['espada_samurai'] = (g, an)
    g = Geo('orbe', pos, 4, 4, 1); an = {}; de_mao(g); c = (-6, 13, 0); g.osso('bola', 'item', c); P = lambda a, b, R=2.6: (c[0] + math.sin(b) * math.sin(a) * R, c[1] + math.cos(a) * R, c[2] + math.cos(b) * math.sin(a) * R); q = []; U = []; x, yy = pos['cristal']
    for i in range(8):
        for k in range(12): a0, a1, b0, b1 = i * math.pi / 8, (i + 1) * math.pi / 8, k * math.tau / 12, (k + 1) * math.tau / 12; q.append([P(a1, b0), P(a1, b1), P(a0, b1), P(a0, b0)]); fu = lambda b: x + .5 + b / math.tau * 31; fv = lambda a: yy + .5 + a / math.pi * 31; U.append([(fu(b0), fv(a1)), (fu(b1), fv(a1)), (fu(b1), fv(a0)), (fu(b0), fv(a0))])
    g.malha('bola', q, uvs=U); g.osso('luzes', 'item', c); g.centro('luzes', c, (5.9, .3, .3), 'luz_rosa', rot=(0, 0, 20)); an['luzes'] = {"rotation": ["q.life_time*70", "q.life_time*50", 0]}; an['bola'] = {"rotation": [0, "q.life_time*40", 0], "position": [0, "math.sin(q.life_time*110)*0.35", 0]}; g.centro('item', (-6, 13, 0), (0, 0, 0), 'cristal'); out['orbe'] = (g, an)
    return out

# ---------- asas gigantes ----------
def asas_gigantes(pos):
    """asas de sakura maiores que ele: ombro, braco e ponta, com penas-petala em tres camadas. -> (modelo, {estado: animacao})"""
    g = Geo('asas_gigantes', pos, 16, 11, 1.8); g.osso('body', None, (0, 24, 0)); E = {k: {} for k in ('chao', 'paira', 'plana', 'mergulho')}; L = 'q.life_time'
    V = dict(chao=(46, 0), paira=(330, 1), plana=(150, .32), mergulho=(700, .06))
    for s, l in ((1, 'e'), (-1, 'd')):
        x, y, z = s * 1.6, 20.5, 2.6; pai = 'body'; mx = x
        for k, (comp, sobe, n) in enumerate(((13, 24, 3), (17, 4, 4), (14, -26, 6))):
            b = g.osso(f'g{k}_{l}', pai, (mx, y, z), (0, 0, s * -sobe if k == 0 else s * (24 if k == 1 else 22))); e = 2.4 - k * .5
            g.cubo(b, (min(mx, mx + s * comp), y - e / 2, z - e / 2), (comp, e, e), ('casca_flor', 'casca_flor', 'casca_clara')[k]); g.centro(b, (mx + s * comp * .5, y + .8, z), (comp * .9, 2.2, 3), 'petalas_claras' if k % 2 else 'petalas', rot=(20, 0, 0)); g.centro(b, (mx, y + .4, z), (4.6 - k * .7,) * 3, 'petalas', rot=(20, 40, 10)); g.centro(b, (mx + s * comp * .3, y + 1, z - 1.6), (5.4, 5.4, .02), 'flor', rot=(-10, 0, s * 20))
            for i in range(n):
                px = mx + s * comp * (i + .6) / n; c = (15, 23, 31)[k] - (abs(i - 2) * 1.6 if k == 2 else 0) + i * (1.4 if k < 2 else 0); ab = s * (i / n * 12 + (0, 8, 14)[k] + (i * 11 if k == 2 else 0)); w = (5, 6, 6.4)[k]
                q = g.osso(f'p{k}{i}_{l}', b, (px, y, z + .4 + (i % 2) * .5), (0, 0, ab)); zz = z + .4 + (i % 2) * .5; m = c * .5
                g.cubo(q, (px - w * .36, y - m, zz - .25), (w * .72, m + .6, .5), 'petalas' if (i + k) % 2 else 'petalas_escuras'); t = g.osso(f'q{k}{i}_{l}', q, (px, y - m, zz)); g.cubo(t, (px - w / 2, y - c * .86, zz - .2), (w, c * .36 + .4, .4), 'petalas_claras'); g.cubo(t, (px - w * .38, y - c, zz - .15), (w * .76, c * .16, .3), 'petalas_brancas')
                if k < 2 or i % 2 == 0: g.centro(q, (px, y - 2.6, zz - .7), (w * 1.05, c * .34, .02), 'penugem')
                for est, (vel, f) in V.items():
                    at = -40 - k * 26 - i * 9; E[est][q] = {"rotation": [f"{(4, 0, -26, -52)[list(V).index(est)]}+math.sin({L}*{vel}+{at})*{r3(3 + f * (9 + k * 3))}", 0, f"{s * (-9 if est == 'chao' else 5 if est == 'plana' else 0)}+math.sin({L}*{r3(vel * .5)}+{i * 24})*2"]}; E[est][t] = {"rotation": [f"{(3, 0, -10, -14)[list(V).index(est)]}+math.sin({L}*{vel}+{at - 50})*{r3(4 + f * (15 + k * 4))}", 0, 0]}
            for est, (vel, f) in V.items():
                z0 = dict(chao=(-34, -30, -36), paira=(-20, -8, -4), plana=(-8, 2, 5), mergulho=(-16, -10, -8))[est][k]; y0 = dict(chao=(-34, -18, -10), paira=(-14, -4, 0), plana=(-20, -6, -6), mergulho=(-60, -12, -6))[est][k]; amp = (30, 17, 21)[k] * f + (2.4, 2, 2)[k]
                E[est][b] = {"rotation": [0, f"{s * y0}+{s}*math.sin({L}*{vel}+{60 - k * 40})*{r3(3 + f * 9)}", f"{s * z0}+{s}*math.sin({L}*{vel}-{k * 52})*{r3(amp)}"]}
            mx += s * comp; pai = b
    return g, E
ABRIR_ASAS = {**{f'g{k}_{l}': {"scale": {"0.0": [.05] * 3, "0.25": [.3] * 3, f"{.5 + k * .06:.2f}": [1.14] * 3, "0.80": [1] * 3}} for k in range(1) for l in 'ed'}}
# ---------- armadura de cristal de sakura ----------
def armadura(pos, peca):
    """conjunto feito do minerio: placas de laca escura com cristal por cima"""
    g = Geo(f'cristal_{peca}', pos, 6, 5, 1.4); an = {}
    if peca == 'elmo':
        g.osso('head', None, (0, 24, 0)); h = 'head'; g.cubo(h, (-4, 28.6, -4), (8, 4, 8), 'laca', inf=.55); g.cubo(h, (-3, 33, -3), (6, 1.4, 6), 'gema', inf=.2); g.centro(h, (0, 35, 0), (1.6, 2, 1.6), 'ouro')
        for a in (-100, -60, 60, 100, 140, 180, 220): o = g.osso(f'nuca{a}', h, (0, 28.6, 0), (0, a, 0)); [g.cubo(o, (-2.9 - i * .3, 26.4 - i * 1.8, -4.8 - i * .7), (5.8 + i * .6, 2.3, .6), 'laca' if i < 2 else 'gema_escura', rot=(-14, 0, 0)) for i in range(3)]
        g.cubo(h, (-4.4, 28.2, -5.4), (8.8, .7, 1.6), 'ouro', rot=(12, 0, 0)); g.centro(h, (0, 31, -4.9), (2.6, 2.6, .5), 'ouro'); g.centro(h, (0, 31, -5.3), (2.4, 2.4, .1), 'flor')
        for s in (-1, 1): g.haste(h, (s * 1.4, 31.6, -4.8), (s * 4.6, 36, -5), 1.1, 'gema'); g.haste(h, (s * 4.6, 36, -5), (s * 4.2, 41.4, -4.4), .8, 'gema_luz'); g.haste(h, (s * 4.7, 36, -5), (s * 7.2, 38.6, -4.6), .6, 'gema_luz')
        [fita(g, an, f'crina{i}_', h, ((i - 1) * 1.6, 34.4, 2.6), 1.9, 5, 3, ['pelo', 'pelo', 'petalas_claras', 'petalas', 'penugem'], 7, 90, i * 50, 24, 26, 16, 3, .4) for i in range(3)]
    elif peca == 'peito':
        corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'rightArm', 'leftArm')]; g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.3)
        for i in range(4): g.cubo('body', (-4.3, 12.4 + i * 2.7, -2.7), (8.6, 3, 5.4), 'laca' if i % 2 else 'gema_escura', inf=.2 + i * .07)
        g.cubo('body', (-4.6, 12, -2.8), (9.2, 1.6, 5.6), 'obi', inf=.25); g.centro('body', (0, 20, -3.6), (4.4, 4.4, .6), 'ouro', rot=(0, 0, 45)); g.centro('body', (0, 20, -4), (3, 4, .5), 'joia', f={'north': 'joia'})
        for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
            x = s * 6; g.cubo(b, (x - 2, 12, -2), (4, 12, 4), 'pano', inf=.32); g.cubo(b, (x - 2.1, 13, -2.1), (4.2, 5, 4.2), 'laca', inf=.45); [g.cubo(b, (s * 7.2 + (0 if s > 0 else -2.6) + s * i * .4, 21.6 - i * 2, -3 - i * .2), (2.6, 2.6, 6 + i * .4), 'laca' if i % 2 else 'gema', rot=(0, 0, s * (28 - i * 6)), piv=(s * 7, 23.5, 0)) for i in range(4)]
            for k, (y, h_) in enumerate(((25, 6), (24, 4.4), (23, 3.2))): g.haste(b, (s * (6.6 + k * 1.3), y - 1.4, -1 + k * .9), (s * (8 + k * 2), y + h_ - 1, -1.6 + k * 1.8), 1.4 - k * .25, 'gema_luz' if k % 2 else 'gema')
        for i in range(5): x = (i - 2) * 1.9; o = g.osso(f'saia{i}', 'body', (x, 12.6, -2.9 if abs(i - 2) < 2 else -2)); [g.cubo(o, (x - 1.1, 9.8 - k * 2.4, -3.3 - k * .1), (2.2, 2.7, .5), 'laca' if k % 2 else 'gema_escura') for k in range(2)]; an[o] = {"rotation": [onda(2, 90, i * 40, -4, -8), 0, 0]}
        for i, x in enumerate((-3.4, 0, 3.4)): fita(g, an, f'capa{i}_', 'body', (x, 24, 3.3 + (i % 2) * .1), 3.6, 6, 3.8, ['pano_petala', 'pano_petala', 'petalas_escuras', 'petalas', 'petalas_claras', 'penugem'], 5.5, 82, i * 55, 6, 26, 24, 1.6, .35, 5, (i - 1) * 4)
    elif peca == 'calca':
        g.osso('body', None, (0, 24, 0)); g.cubo('body', (-4, 11.4, -2), (8, 1.6, 4), 'pano', inf=.35)
        for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')): x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, 3.4, -2), (4, 8.6, 4), 'pano_petala', inf=.34); g.cubo(b, (x - 2.1, 7, -2.7), (4.2, 4.4, 1), 'laca', inf=.2); g.centro(b, (x, 6.4, -2.9), (2.2, 2.2, .8), 'gema', rot=(0, 0, 45)); g.cubo(b, (s * 3.7 - .4, 5.6, -2.2), (.9, 6, 4.4), 'gema_escura', inf=.12)
    else:
        for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')): x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, 0, -2), (4, 5, 4), 'laca', inf=.5); g.cubo(b, (x - 2, 0, -4), (4, 2, 2.4), 'laca', inf=.4); g.cubo(b, (x - 1.2, 1, -3.1), (2.4, 5, .9), 'gema', rot=(-8, 0, 0)); g.haste(b, (x + s * 2.4, 2.4, .6), (x + s * 3.8, 6, 2.6), .9, 'gema_luz'); g.cubo(b, (x - 2.2, 4.2, -2.2), (4.4, 1, 4.4), 'ouro', inf=.42)
    return g, an
PECAS = ('elmo', 'peito', 'calca', 'bota')

# ---------- chapeu voador e espada guardia (entidades) ----------
def chapeu_voador(pos):
    """o chapeu cresce, vira de boca para cima e vira uma rede que flutua"""
    g, _ = chapeu(pos); g.nome = 'chapeu_voador'; g.d['identifier'] = 'geometry.njsakura.chapeu_voador'; g.d['visible_bounds_width'] = 6; g.d['visible_bounds_height'] = 6
    MV = "q.property('njsakura:modo')"; m = g.idx['palha']['poly_mesh']; k = 1.52; cy = 29.2
    m['positions'] = [[r3(x * k), r3((8.2 - (y - cy)) * k * .5), r3(z * k)] for x, y, z in m['positions']]; m['normals'] = [[a, r3(-b), c] for a, b, c in m['normals']]; m['polys'] = [p[::-1] for p in m['polys']]
    g.o = [{"name": "raiz", "pivot": [0, 0, 0]}, {"name": "disco", "parent": "raiz", "pivot": [0, 4, 0], "poly_mesh": m}]; an = {'raiz': {"position": [0, "math.sin(q.life_time*70)*1.1", 0], "rotation": [f"math.sin(q.life_time*52)*({MV}==1?7:1.8)-math.min(q.ground_speed,8)*0.9", f"({MV}==2?q.life_time*22:({MV}==3?math.sin(q.life_time*30)*26:0))", f"math.sin(q.life_time*{43})*({MV}==1?9:1.8)"]}}
    e = Geo('chapeu_voador_enfeite', pos, 6, 5, .8); e.osso('raiz', None, (0, 0, 0)); ae = dict(an); R = 14.4 * k
    for i in range(20): a = i * math.tau / 20; c = (math.sin(a) * R, 6.6 + (i % 3) * .3, math.cos(a) * R); s = 2.8 + (i * 7 % 5) * .45; e.centro('raiz', c, (s, s * .55, s), 'petalas' if i % 3 else 'petalas_claras', rot=(i * 23 % 40 - 20, i * 37, 0)); (e.centro('raiz', (c[0], c[1] + 1.3, c[2]), (4.4, .02, 4.4), 'flor', rot=(i * 13 % 30 - 15, i * 40, 0)) if i % 2 else None)
    for i in range(13): a = i * 2.4; r = 3.4 * math.sqrt(i); e.centro('raiz', (math.sin(a) * r, 1.9 + r * .16, math.cos(a) * r), (7.4, 2.4, 7.4), ('pano_rosa', 'petalas_brancas', 'petalas_claras')[i % 3], rot=(0, i * 29, 0))
    e.centro('raiz', (0, 5.4, 13.4), (10, 3, 5), 'pano_branco', rot=(16, 0, 0)); e.centro('raiz', (0, 5.4, 13.4), (10.4, .8, 5.3), 'ouro', rot=(16, 0, 0))
    for i in range(6): a = i * math.tau / 6 + .5; o = e.osso(f'pend{i}', 'raiz', (math.sin(a) * R, 6, math.cos(a) * R), (0, math.degrees(a), 0)); fita(e, ae, f'fita{i}_', o, (math.sin(a) * R, 6, math.cos(a) * R), 1.9, 5, 3.2, ['obi', 'petalas_claras', 'petalas', 'petalas_claras', 'penugem'], 8, 95, i * 60, 6, 26, 14, 5, .15)
    petalas_soltas(e, ae, 'raiz', (0, 7, 0), 29, 10, tam=2.4, vel=40, alt=6); return (g, an), (e, ae)
def chapeu_guarda(pos):
    """o chapeu solto: gira no ar em volta dele, vira disco cortante no ataque e escudo na defesa (njsakura:modo 0 ronda, 1 ataque, 2 escudo)"""
    M = "q.property('njsakura:modo')"; g, _ = chapeu(pos); g.nome = 'chapeu_guarda'; g.d['identifier'] = 'geometry.njsakura.chapeu_guarda'; g.d['visible_bounds_width'] = 7; g.d['visible_bounds_height'] = 6; m = g.idx['palha']['poly_mesh']; m['positions'] = [[x, r3(y - 29.2 + 6), z] for x, y, z in m['positions']]
    g.o = [{"name": "raiz", "pivot": [0, 0, 0]}, {"name": "tomba", "parent": "raiz", "pivot": [0, 6, 0]}, {"name": "disco", "parent": "tomba", "pivot": [0, 6, 0], "poly_mesh": m}]
    an = {'raiz': {"position": [0, "math.sin(q.life_time*110)*1.6", 0], "rotation": [f"-q.property('njsakura:inclina')*({M}==1)", 0, 0]}, 'tomba': {"rotation": [f"({M}==2?78:({M}==1?10:math.sin(q.life_time*64)*12))", 0, f"({M}==0?math.sin(q.life_time*82)*14:0)"], "scale": f"({M}==2?1.7:({M}==1?1.35:1))"}, 'disco': {"rotation": [0, f"q.life_time*({M}==1?1440:({M}==2?260:150))", 0]}}
    e = Geo('chapeu_guarda_enfeite', pos, 7, 6, 1); e.osso('raiz'); e.osso('tomba', 'raiz', (0, 6, 0)); e.osso('disco', 'tomba', (0, 6, 0)); ae = dict(an); R = 15
    for i in range(9): a = i * 40; b = e.osso(f'lam{i}', 'disco', (0, 6, 0), (0, a, 0)); q = e.osso(f'lam{i}p', b, (0, 6, -R)); e.cubo(q, (-2.2, 5.6, -R - 9), (4.4, .6, 10), 'lamina_sakura', rot=(0, 34, 0), piv=(0, 6, -R)); ae[q] = {"scale": f"({M}==1?1:0.01)"}; e.centro(b, (0, 6.4, -R + .6), (3.4, 1.8, 3.4), 'petalas' if i % 2 else 'petalas_claras', rot=(0, i * 30, 0))
    e.centro('disco', (6.5, 9, -5.5), (6.4, .02, 6.4), 'flor', rot=(-30, 0, -28)); e.centro('disco', (-5, 9.6, 5), (5, .02, 5), 'flor', rot=(28, 0, 24)); petalas_soltas(e, ae, 'raiz', (0, 6, 0), 19, 8, tam=2.4, vel=170, alt=4); return (g, an), (e, ae)
def espada_guardia(pos):
    """espada que flutua: a lamina aponta para a frente (-z) e o osso mira decide para onde ela olha"""
    g = Geo('espada_guardia', pos, 7, 7, 1); an = {}; g.osso('raiz', None, (0, 16, 0)); g.osso('mira', 'raiz', (0, 16, 0)); g.osso('item', 'mira', (0, 16, 0), (90, 0, 0)); I = 'item'
    g.cubo(I, (-.7, 3, -1.1), (1.4, 8, 2.2), 'punho'); g.cubo(I, (-.9, 1.6, -1.3), (1.8, 1.6, 2.6), 'gema'); g.cubo(I, (-.8, 10.4, -1.2), (1.6, 1.4, 2.4), 'ouro')
    for i in range(6): o = g.osso(f'pt{i}', I, (0, 12, 0), (0, i * 60, 0)); g.cubo(o, (-1.9, 11.7, -5.4), (3.8, .7, 5), 'petalas_claras', f={'up': 'petala', 'down': 'petala'}, rot=(-16, 0, 0), piv=(0, 12, 0))
    g.centro(I, (0, 12.4, 0), (3, 1.6, 3), 'ouro', rot=(0, 45, 0)); g.centro(I, (0, 13.4, 0), (1.4, 3, 3.2), 'joia', f={'east': 'joia', 'west': 'joia'})
    for i in range(12): w = 4.6 - i * .16 + (1.4 if i == 0 else 0); y = 13.6 + i * 3; g.cubo(I, (-.45, y, -w / 2), (.9, 3.06, w), 'aco', f={'east': 'lamina_sakura', 'west': 'lamina_sakura'}); g.centro(I, (0, y + 1.5, 0), (1.1, 3.06, .8), 'gema_luz'); [g.centro(I, (0, y + 1.5, s * (w / 2 + .2)), (.4, 3.06, .5), 'luz_rosa') for s in (-1, 1)]
    g.centro(I, (0, 49.6, 0), (.9, 2.2, 2.2), 'aco', rot=(45, 0, 0), f={'east': 'lamina_sakura', 'west': 'lamina_sakura'})
    for s in (-1, 1):      # guarda em forma de asa, dos dois lados do fio
        for i in range(4): g.cubo(I, (-.4, 12.6, min(0, s * (8.6 - i * 1.7))), (.8, 1.7, 8.6 - i * 1.7), ('ouro', 'petalas_claras', 'petalas', 'gema')[i], rot=(s * -(14 + i * 17), 0, 0), piv=(0, 13, 0))
        fita(g, an, f'fita{s + 1}', I, (s * .4, 3, 0), 1.8, 6, 3.2, ['obi', 'petalas_claras', 'petalas_claras', 'petalas', 'petalas', 'penugem'], 10, 120, s * 60, 8, 20, 8, 8, .15)
    o = g.osso('halo', I, (0, 16, 0)); g.centro(o, (0, 16, 0), (19, .02, 19), 'aro'); an[o] = {"rotation": [0, "q.life_time*110", 0]}; petalas_soltas(g, an, I, (0, 30, 0), 6.4, 12, tam=2.6, vel=170, alt=14)
    return g, an
import vestes2, vestes3; ESTILOS.update(vestes2.ESTILOS); ESTILOS.update(vestes3.ESTILOS)
