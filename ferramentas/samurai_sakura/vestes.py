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
 'noite': dict(nome='Noite de Sakura', capa='longa', t={}, capa_t=['pano', 'pano', 'pano_petala', 'pano_petala', 'barra'], ombro='laca'),
 'primavera': dict(nome='Primavera Branca', capa='cachecol', t={'pano': 'pano_branco', 'barra': 'barra_branco', 'pano_petala': 'pano_branco_petala', 'obi': 'obi_ouro', 'gola': 'pano_rosa'}, capa_t=['pano_branco', 'pano_branco', 'pano_branco_petala', 'barra_branco'], ombro='laca_branca'),
 'carmesim': dict(nome='Lua Carmesim', capa='gola', t={'pano': 'pano_vinho', 'barra': 'barra_vinho', 'pano_petala': 'pano_vinho_petala', 'obi': 'obi_preto', 'gola': 'pano'}, capa_t=['pano_vinho', 'pano_vinho', 'pano_vinho_petala', 'pano_vinho_petala', 'barra_vinho'], ombro='laca_rosa'),
 'jade': dict(nome='Guardião de Jade', capa='cachecol', t={'pano': 'pano_verde', 'barra': 'barra_verde', 'pano_petala': 'pano_verde_petala', 'obi': 'obi_ouro', 'gola': 'pano_branco'}, capa_t=['pano_verde', 'pano_verde_petala', 'pano_verde_petala', 'barra_verde'], ombro='laca_verde', lenco='pano_branco'),
 'violeta': dict(nome='Tempestade Violeta', capa='longa', t={'pano': 'pano_roxo', 'barra': 'barra_roxo', 'pano_petala': 'pano_roxo_petala', 'obi': 'obi_preto', 'gola': 'pano'}, capa_t=['pano_roxo', 'pano_roxo', 'pano_roxo_petala', 'pano_roxo_petala', 'barra_roxo'], ombro='laca_roxa', extra='bandeiras'),
 'imperador': dict(nome='Imperador das Flores', capa='longa', t={'pano': 'pano_neve', 'barra': 'barra_ouro', 'pano_petala': 'pano_ouro_petala', 'obi': 'obi_vermelho', 'gola': 'pano_ouro', 'laca': 'laca_ouro'}, capa_t=['pano_neve', 'pano_neve', 'pano_ouro_petala', 'pano_ouro_petala', 'barra_ouro'], ombro='laca_ouro', extra='aureola'),
 'kitsune': dict(nome='Kitsune das Neves', capa='gola', t={'pano': 'pano_neve', 'barra': 'barra_neve', 'pano_petala': 'pano_neve_petala', 'obi': 'obi_vermelho', 'gola': 'pano_vinho', 'laca': 'laca_vermelha'}, capa_t=['pano_neve', 'pano_neve_petala', 'pano_neve_petala', 'pano_vinho_petala', 'barra_vinho'], ombro='laca_vermelha', extra='rabos'),
 'aurora': dict(nome='Hashira da Aurora', capa='dupla', t={'pano': 'pano_azul', 'barra': 'barra_azul', 'pano_petala': 'pano_azul_petala', 'obi': 'obi_ouro', 'gola': 'pano_branco'}, capa_t=['xadrez', 'xadrez', 'pano_azul_petala', 'barra_azul'], ombro='laca'),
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
def roupa(pos, chave):
    E = ESTILOS[chave]; g = Geo(f'roupa_{chave}', pos, 7, 6, 1.4, E['t']); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'rightArm', 'leftArm')]
    # quimono por baixo, gola cruzada e obi
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano', inf=.28, f={'up': None})
    for s in (-1, 1): g.cubo('body', (s * 1.55 - .75, 14.6, -2.62), (1.5, 9.6, .4), 'gola' if s < 0 else 'pano_branco', rot=(0, 0, s * -17), piv=(0, 14.6, -2.6))
    g.cubo('body', (-4.2, 12.4, -2.35), (8.4, 3.4, 4.7), 'obi', inf=.32); g.cubo('body', (-4.2, 13.7, -2.4), (8.4, .8, 4.8), 'ouro', inf=.42); g.centro('body', (0, 14.1, -3.1), (1.7, 1.7, .6), 'flor'); g.centro('body', (0, 14.1, -2.95), (2.1, 2.1, .4), 'ouro')
    g.cubo('body', (-1.8, 12.4, 2.6), (3.6, 3.6, 1.2), 'obi'); [g.cubo('body', (s * 2.6 - 1.7, 13.4, 2.8), (3.4, 2, .8), 'obi', rot=(0, 0, s * 24)) for s in (-1, 1)]
    for s in (-1, 1): fita(g, an, f'laco{s + 1}', 'body', (s * 1.2, 12.8, 3.3), 1.4, 4, 2.6, ['obi'], 5, 88, s * 50, 6, 18, 14, 3, .2, None, s * 5)
    # haori aberto: costas, laterais e abas que balancam
    g.cubo('body', (-4.5, 13, 2.35), (9, 11.2, .5), 'pano', inf=.2)
    for s in (-1, 1):
        g.cubo('body', (s * 3.75 - .95, 13, -2.85), (1.9, 11.1, .5), 'pano', inf=.16); g.cubo('body', (s * 2.72 - .28, 13, -3.02), (.55, 11, .5), 'ouro', inf=.03); g.cubo('body', (s * 4.55 - .25, 13, -2.5), (.5, 11, 5), 'pano', inf=.16)
        g.cubo('body', (s * 3 - 1.7, 23.9, -2.6), (3.4, .7, 5.2), 'pano', inf=.1)
        fita(g, an, f'aba{s + 1}', 'body', (s * 3.5, 13, -2.85), 2.9, 3, 3.4, ['pano', 'pano_petala', 'barra'], 3, 85, s * 40, -4, -8, -8, 1.5, .4, 3.4, s * 3)
        g.osso(f'ladoo{s + 1}', 'body', (s * 4.7, 13, 0)); g.cubo(f'ladoo{s + 1}', (s * 4.7 - .2, 9.6, -2.6), (.4, 3.6, 5.2), 'pano'); g.osso(f'lado{s + 1}', f'ladoo{s + 1}', (s * 4.7, 9.6, 0)); g.cubo(f'lado{s + 1}', (s * 4.7 - .2, 3.4, -2.8), (.4, 6.3, 5.6), 'barra'); an[f'ladoo{s + 1}'] = {"rotation": [0, 0, onda(1.5, 80, s * 60, s * 5)]}; an[f'lado{s + 1}'] = {"rotation": [onda(2, 90, s * 30, 0, 8), 0, onda(2.5, 80, s * 60 - 50, s * 3)]}
    for i, x in enumerate((-3, 0, 3)): fita(g, an, f'cauda{i}_', 'body', (x, 13, 2.8 + (i % 2) * .08), 3.3, 4, 3.1, ['pano', 'pano_petala', 'pano_petala', 'barra'], 4, 92, i * 40, 5, 16, 16, 1.5, .35, 3.9, (i - 1) * 3)
    # mangas largas penduradas
    for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
        x = s * 6; g.cubo(b, (x - 2, 12.6, -2), (4, 11.4, 4), 'pano', inf=.42); g.cubo(b, (x - 2.3, 13.6, -2.4), (4.6, 5, 5), 'pano_petala', inf=.45); g.cubo(b, (x - 2.4, 12.9, -2.4), (4.8, .8, 5.6), 'ouro', inf=.5)
        o = g.osso(f'manga{s + 1}', b, (x, 14, 2.8)); g.cubo(o, (x - 1.9, 7.8, 1.5), (3.8, 6.8, 1.9), 'barra', inf=.2); an[o] = {"rotation": [onda(5, 84, s * 70, 4, 14, 20), 0, onda(3, 70, s * 30)]}
        g.cubo(b, (x - 1.4, 12.2, -1.4), (2.8, 1.6, 2.8), 'laca', inf=.75)
        # ombreiras de laca, uma lamina sobre a outra
        if E['capa'] != 'longa':
            for i in range(3): g.cubo(b, (s * 7.2 + (0 if s > 0 else -2.4) + s * i * .35, 21.6 - i * 2.1, -2.9 - i * .15), (2.4, 2.6, 5.8 + i * .3), E['ombro'], rot=(0, 0, s * (24 - i * 5)), piv=(s * 7, 23.5, 0))
            g.centro(b, (s * 8.5, 24.2, 0), (2.4, 1, 5.4), 'ouro', rot=(0, 0, s * 26))
    # corda de santuario no ombro e bainha na cintura
    g.osso('bainha', 'body', (4.4, 13, -1), (58, 8, 0)); g.cubo('bainha', (4.7, -2.5, -1.7), (1.2, 19, 1.7), 'laca'); g.cubo('bainha', (4.55, 13, -1.85), (1.5, 1.2, 2), 'ouro'); g.cubo('bainha', (4.55, -3.2, -1.85), (1.5, 1.4, 2), 'ouro'); g.cubo('bainha', (4.6, 8.6, -1.8), (1.4, 2.2, 1.9), 'obi'); an['bainha'] = {"rotation": [onda(1.5, 70, 0, 0, 5), 0, 0]}
    c = E['capa']; t = E['capa_t']
    if c == 'longa':     # capa grande de tres panos que ondula, com gola alta e ombro de petalas
        for i, x in enumerate((-4.7, 0, 4.7)): fita(g, an, f'capa{i}_', 'body', (x, 24.2, 3.5 + (i % 2) * .12), 4.7, 5, 4.7, t, 5.5, 78, i * 55, 6, 26, 26, 1.6, .4, 7, (i - 1) * 4)
        g.cubo('body', (-7, 23.4, -2.8), (14, 1.5, 6.6), 'pano', inf=.15); g.cubo('body', (-7.1, 23, 3.1), (14.2, 1.5, .8), 'ouro'); gola(g, 'pano', 'pano_rosa')
        for s in (-1, 1):
            for i in range(4): g.centro('body', (s * (5.2 + i * .75), 24.8 - i * .35, -2 + i * 1.3), (4, 1, 4), 'petalas_claras' if i % 2 else 'petalas', rot=(i * 14 - 20, i * 30, s * 20))
        g.centro('body', (0, 23.8, -3.3), (2.6, 2.6, .5), 'ouro'); g.centro('body', (0, 23.8, -3.65), (2.2, 2.2, .2), 'flor')
    elif c == 'cachecol':  # cachecol comprido de duas pontas mais meia-capa no ombro
        L = E.get('lenco', 'pano_rosa'); g.cubo('body', (-4.6, 23, -3), (9.2, 2.6, 6.2), L, inf=.35); g.cubo('body', (-3.4, 21.4, -3.6), (4, 2.6, 1), L, rot=(0, 0, 14))
        for i, x in enumerate((-2.6, 1.6)): fita(g, an, f'ponta{i}_', 'body', (x, 24.2, 3.7 + i * .3), 3, 8, 3.7, [L, L, L, L, 'petalas_claras', 'petalas_claras', 'petalas', 'penugem'], 7, 105, i * 80, 16, 40, 22, 5, .3, 3.6, 4 - i * 8)
        for i in range(3): fita(g, an, f'meia{i}_', 'body', (4 + i * 2, 24.4, 3 - i * 1.6), 4.4, 4, 4, t, 5, 82, i * 50, 8, 20, 20, 2, .35, 5.6, 6 + i * 6)
    elif c == 'gola':     # casaco de gola alta aberto como petala, capa em duas metades
        for s in (-1, 1): fita(g, an, f'capa{s + 1}_', 'body', (s * 4, 24.2, 3.5 + (s + 1) * .06), 7.6, 5, 4.6, t, 5, 80, s * 45, 6, 24, 24, 2, .4, 10, s * 5)
        g.cubo('body', (-6, 23.2, -2.7), (12, 1.6, 6.4), 'pano', inf=.2)
        for a, w in ((-58, 5), (-24, 5.4), (8, 5.6), (40, 5.4), (72, 5)): o = g.osso(f'pet{a}', 'body', (0, 23.8, .4), (0, a - 8, 0)); g.cubo(o, (-w / 2, 23.8, 4.4), (w, 6.4, .4), 'barra', rot=(24, 0, 0), piv=(0, 23.8, 4.6), vira=True); g.cubo(o, (-w / 2 + .3, 24, 4.2), (w - .6, 5.8, .2), 'pano_rosa', rot=(24, 0, 0), piv=(0, 23.8, 4.6))
        g.centro('body', (0, 23.6, -3.4), (3, 1.2, .5), 'ouro'); [g.centro('body', (s * 1.6, 23.6, -3.7), (2, 2, .2), 'flor') for s in (-1, 1)]
    else:                 # haori de dois padroes: metade xadrez, metade petala, com capa curta por cima
        for i, x in enumerate((-4.5, 0, 4.5)): fita(g, an, f'capa{i}_', 'body', (x, 24.2, 3.4 + (i % 2) * .12), 4.6, 4, 4.4, t if i < 2 else ['pano_azul', 'pano_azul_petala', 'pano_azul_petala', 'barra_azul'], 5, 84, i * 60, 6, 24, 24, 1.6, .4, 6.4, (i - 1) * 4)
        for i, x in enumerate((-4.6, 0, 4.6)): fita(g, an, f'curta{i}_', 'body', (x, 24.7, 4 + (i % 2) * .12), 4.7, 2, 4.2, ['pano_branco', 'barra_branco'], 4, 90, i * 60, 8, 22, 22, 1.6, .35, 5.6, (i - 1) * 5)
        g.cubo('body', (-6.8, 23.4, -2.7), (13.6, 1.5, 6.6), 'pano_branco', inf=.18); gola(g, 'pano_azul', 'pano_branco'); g.centro('body', (0, 23.4, -3.3), (2.4, 2.4, .5), 'ouro'); g.centro('body', (0, 23.4, -3.6), (1.8, 1.8, .2), 'flor')
    x = E.get('extra')
    if x == 'bandeiras':     # duas flamulas de general nas costas
        for s in (-1, 1): p = g.osso(f'mastro{s + 1}', 'body', (s * 3.4, 18, 3.4), (-12, 0, s * 14)); g.cubo(p, (s * 3.4 - .3, 15, 3.4), (.6, 25, .6), 'laca'); g.centro(p, (s * 3.4, 40.4, 3.7), (1.3, 1.3, 1.3), 'ouro'); fita(g, an, f'flamula{s + 1}', p, (s * 3.4 + s * 2.2, 39.6, 3.7), 3.8, 4, 3.8, ['pano_roxo', 'pano_roxo_petala', 'barra_roxo', 'penugem'], 5, 100, s * 40, 6, 26, 12, 3, .25)
    elif x == 'aureola':     # roda dourada de flores girando atras da cabeca
        o = g.osso('aureola', 'body', (0, 28, 5)); g.centro(o, (0, 28, 5.6), (19, 19, .02), 'aro'); an[o] = {"rotation": [0, 0, "q.life_time*24"]}
        for i in range(8): r = g.osso(f'raio{i}', o, (0, 28, 5.6), (0, 0, i * 45)); g.cubo(r, (-.5, 34, 5.4), (1, 4.4, .4), 'ouro'); g.centro(r, (0, 39.2, 5.6), (2.8, 2.8, .02), 'flor')
    elif x == 'rabos':       # tres caudas de raposa
        for i in range(3):
            ant, z = 'body', 2.6
            for k in range(6): n = g.osso(f'rabo{i}_{k}', ant, (0, 12.6, z), ((22, (i - 1) * 34, 0) if k == 0 else (7 if k < 3 else -9, 0, 0))); w = (1.8, 2.8, 3.6, 3.8, 3.2, 2)[k]; g.cubo(n, (-w / 2, 12.6 - w / 2, z - .2), (w, w, 3.2), 'pelo_branco' if k < 4 else 'petalas_claras' if k == 4 else 'petalas'); an[n] = {"rotation": [onda(4, 85, -k * 40 + i * 50, 0, -4), onda(6, 70, -k * 40 + i * 70), 0]}; z += 3; ant = n
    asas(g, an); return g, an
def gola(g, fora, dentro):
    for a, w in ((-70, 3.6), (-35, 4), (0, 4.4), (35, 4), (70, 3.6)): o = g.osso(f'gola{a}', 'body', (0, 24.2, 0), (0, a, 0)); g.cubo(o, (-w / 2, 24.2, 4.5), (w, 3.4, .4), fora, rot=(12, 0, 0), piv=(0, 24.2, 4.6)); g.cubo(o, (-w / 2, 24.3, 4.3), (w, 3.1, .2), dentro, rot=(12, 0, 0), piv=(0, 24.2, 4.6))
def so_asas(pos): g = Geo('so_asas', pos, 8, 6, 1.5); an = {}; g.osso('body', None, (0, 24, 0)); asas(g, an); return g, an
def hakama(pos, chave):
    g = Geo(f'hakama_{chave}', pos, 4, 4, .8, ESTILOS[chave]['t']); an = {}; g.osso('body', None, (0, 24, 0)); g.cubo('body', (-4, 11.4, -2), (8, 1.6, 4), 'pano', inf=.35)
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
        x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, 5, -2), (4, 7, 4), 'pano', inf=.36); g.cubo(b, (x - 2.2, 2.6, -2.3), (4.4, 5.6, 4.6), 'pano_petala', inf=.5); g.cubo(b, (x - 2.35, 2.2, -2.5), (4.7, 2.4, 5), 'barra', inf=.62)
        for i in range(3): g.cubo(b, (x - 1.5 + i * 1.1, 4, -2.95), (.7, 7.6, .3), 'pano', inf=.05)
        o = g.osso(f'solta{s + 1}', b, (x, 7, 2.6)); g.cubo(o, (x - 2.1, 2.2, 2.6), (4.2, 5, .4), 'barra'); an[o] = {"rotation": [onda(4, 90, s * 50, 5, 18, 20), 0, 0]}
    return g, an
def tabi(pos, chave):
    g = Geo(f'tabi_{chave}', pos, 4, 3, .5, ESTILOS[chave]['t'])
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')):
        x = s * 1.95; g.osso(b, None, (s * 1.9, 12, 0)); g.cubo(b, (x - 2, .4, -2), (4, 3, 4), 'pano_branco', inf=.3); g.cubo(b, (x - 1.9, .5, -3.3), (3.8, 1.6, 1.4), 'pano_branco', inf=.25); g.cubo(b, (x - 2.3, -.3, -3.7), (4.6, .8, 6.2), 'palha', inf=.08); g.cubo(b, (x - 2, 3.2, -2), (4, 3.4, 4), 'laca', inf=.42)
        for k in (-1, 1): g.cubo(b, (x + k * .9 - .3, .9, -3.7), (.6, 1.6, 2.4), 'obi', rot=(-14, k * 18, 0))
        g.cubo(b, (x - 2.1, 2.7, -2.1), (4.2, .7, 4.2), 'obi', inf=.36)
    return g, {}

# ---------- armas (lamina sobe em +y a partir da mao) ----------
def lamina(g, pai, comp, larg, t, curva=1.3, segs=8, esp=.5, y0=15.6, ponta=True, luz='luz_rosa'):
    y, ant, z = y0, pai, 0
    for i in range(segs):
        n = g.osso(f'fio{i}', ant, (-6, y, 0), (curva, 0, 0) if i else None); h = comp / segs; w = larg * (1 if i < segs - 1 or not ponta else .8); g.cubo(n, (-6 - esp / 2, y - .02, -w / 2), (esp, h + .05, w), 'aco', f={'east': t, 'west': t}); g.cubo(n, (-6 - esp / 4, y, -w / 2 - .22), (esp / 2, h, .3), luz)
        if i == segs - 1 and ponta: g.cubo(n, (-6 - esp / 2, y + h - larg * .42, -larg * .34), (esp, larg * .7, larg * .7), 'aco', rot=(45, 0, 0), f={'east': t, 'west': t})
        y += h; ant = n
    return ant
def tsuba_flor(g, y, r=2.5):
    for i in range(5): a = i * math.tau / 5; o = g.osso(f'tsuba{i}', 'item', (-6, y, 0), (0, math.degrees(a), 0)); g.cubo(o, (-6 - r * .42, y - .3, -r), (r * .84, .6, r * .95), 'petalas_claras', f={'up': 'petala', 'down': 'petala'})
    g.centro('item', (-6, y, 0), (1.8, .9, 1.8), 'ouro')
def espada_base(g, cabo=6.2, t='punho', fim='ouro'):
    g.cubo('item', (-6.45, 15 - cabo, -.75), (.9, cabo, 1.5), t); g.cubo('item', (-6.55, 14.6 - cabo, -.85), (1.1, .7, 1.7), fim); g.cubo('item', (-6.5, 14.9, -.8), (1, .8, 1.6), 'ouro')
def espadas(pos):
    out = {}
    g = Geo('espada_sakura', pos, 5, 5, 1); an = {}; de_mao(g); espada_base(g, 7); tsuba_flor(g, 15.3); u = lamina(g, 'item', 25, 2, 'lamina_sakura', 1.7, 10)
    for s in (-1, 1): fita(g, an, f'fita{s + 1}', 'item', (-6 + s * .2, 8.3, .9), .9, 4, 1.9, ['obi', 'petalas_claras', 'petalas_claras', 'espalhadas'], 9, 110, s * 40, 10, 24, 10, 8, .1)
    petalas_soltas(g, an, 'item', (-6, 27, 0), 2.6, 7, tam=1.6, vel=100, alt=9); out['espada_sakura'] = (g, an)
    g = Geo('nodachi_noite', pos, 6, 6, 1); an = {}; de_mao(g); espada_base(g, 10, 'punho_preto'); g.centro('item', (-6, 15.4, 0), (3.6, .6, 3.6), 'ouro'); g.centro('item', (-6, 15.4, 0), (3, .8, 3), 'laca', rot=(0, 45, 0)); lamina(g, 'item', 36, 2.5, 'lamina_noite', 1.5, 12); fita(g, an, 'cordao', 'item', (-6, 5, .8), 1, 5, 2, ['obi', 'obi', 'petalas'], 8, 95, 0, 8, 22, 10, 6, .2); petalas_soltas(g, an, 'item', (-6, 32, 0), 3, 5, 'petala', 1.7, 80, 10); out['nodachi_noite'] = (g, an)
    g = Geo('tsurugi_aurora', pos, 5, 5, 1); an = {}; de_mao(g); espada_base(g, 6, 'pano_branco'); [g.cubo('item', (-6 - .4, 15, s * 1.9 - 1.4), (.8, 1.3, 2.8), 'ouro', rot=(s * -24, 0, 0)) for s in (-1, 1)]; g.centro('item', (-6, 15.7, 0), (1.3, 1.9, 1.9), 'verde_vivo'); g.centro('item', (-6, 26, 0), (.7, 21, 2.7), 'aco', f={'east': 'lamina_aurora', 'west': 'lamina_aurora'}); g.centro('item', (-6, 37, 0), (.7, 1.9, 1.9), 'aco', rot=(45, 0, 0), f={'east': 'lamina_aurora', 'west': 'lamina_aurora'}); [g.centro('item', (-6, 26, s * 1.45), (.3, 20, .3), 'luz_branca') for s in (-1, 1)]; petalas_soltas(g, an, 'item', (-6, 26, 0), 3, 5, 'flor', 1.7, 70, 8); out['tsurugi_aurora'] = (g, an)
    g = Geo('odachi_carmesim', pos, 6, 6, 1); an = {}; de_mao(g); espada_base(g, 9, 'punho', 'laca_rosa'); tsuba_flor(g, 15.3, 3.4); lamina(g, 'item', 27, 5, 'lamina_carmesim', .9, 7, 1); [g.centro('item', (-6, 19 + i * 5, 2.9), (.8, 3.4, 2.2), 'aco', rot=(35, 0, 0), f={'east': 'lamina_carmesim', 'west': 'lamina_carmesim'}) for i in range(4)]; fita(g, an, 'pano', 'item', (-6, 7, .9), 1.7, 5, 2.2, ['petalas', 'petalas_claras', 'petalas', 'espalhadas'], 8, 90, 0, 10, 24, 10, 6, .15); out['odachi_carmesim'] = (g, an)
    g = Geo('naginata_petala', pos, 7, 7, 1); an = {}; de_mao(g); g.cubo('item', (-6.5, -8, -.5), (1, 38, 1), 'laca'); g.cubo('item', (-6.7, -9, -.7), (1.4, 2, 1.4), 'ouro'); [g.cubo('item', (-6.65, y, -.65), (1.3, 1.2, 1.3), 'ouro') for y in (10, 16, 29)]; g.centro('item', (-6, 30.5, 0), (3, .7, 3), 'ouro', rot=(0, 45, 0)); g.centro('item', (-6, 31, 0), (3.6, 1.6, 3.6), 'petalas_claras'); lamina(g, 'item', 15, 2.8, 'lamina_sakura', 3.4, 6, .6, 31); [fita(g, an, f'tira{s + 1}', 'item', (-6 + s * .5, 30, .8), .9, 5, 2, ['obi', 'petalas_claras', 'espalhadas'], 9, 100, s * 50, 12, 26, 10, 8, .1) for s in (-1, 1)]; out['naginata_petala'] = (g, an)
    g = Geo('espada_viva', pos, 6, 6, 1); an = {}; de_mao(g); espada_base(g, 7.5, 'casca_flor', 'petalas'); tsuba_flor(g, 15.3, 3.4); y = 16
    for i in range(12): n = g.osso(f'pv{i}', 'item', (-6, 16 + i * 2.3, 0), (1.2 * i, 0, 0)); w = 3.6 - abs(i - 4) * .22; g.centro(n, (-6, 17 + i * 2.3, 0), (.7, 3.4, w), 'petalas_claras' if i % 2 else 'petalas', rot=(0, 0, 0), f={'north': 'luz_rosa', 'south': 'luz_rosa'}); g.centro(n, (-6, 17 + i * 2.3, 0), (0, 4.2, w + 1.6), 'penugem', rot=(0, 5 if i % 2 else -5, 0)); an[n] = {"rotation": [0, 0, f"math.sin(q.life_time*120-{i * 30})*1.5"]}
    g.centro('item', (-6, 30, 0), (.4, 27, .7), 'luz_branca'); g.centro('item', (-6, 15.6, -.95), (1.4, 1.4, .3), 'olho'); petalas_soltas(g, an, 'item', (-6, 28, 0), 4, 12, tam=1.8, vel=120, alt=11); out['espada_viva'] = (g, an)
    g = Geo('orbe', pos, 4, 4, 1); an = {}; de_mao(g); c = (-6, 13, 0); g.osso('bola', 'item', c); P = lambda a, b, R=2.6: (c[0] + math.sin(b) * math.sin(a) * R, c[1] + math.cos(a) * R, c[2] + math.cos(b) * math.sin(a) * R); q = []; U = []; x, yy = pos['cristal']
    for i in range(8):
        for k in range(12): a0, a1, b0, b1 = i * math.pi / 8, (i + 1) * math.pi / 8, k * math.tau / 12, (k + 1) * math.tau / 12; q.append([P(a1, b0), P(a1, b1), P(a0, b1), P(a0, b0)]); fu = lambda b: x + .5 + b / math.tau * 31; fv = lambda a: yy + .5 + a / math.pi * 31; U.append([(fu(b0), fv(a1)), (fu(b1), fv(a1)), (fu(b1), fv(a0)), (fu(b0), fv(a0))])
    g.malha('bola', q, uvs=U); g.osso('luzes', 'item', c); g.centro('luzes', c, (5.9, .3, .3), 'luz_rosa', rot=(0, 0, 20)); an['luzes'] = {"rotation": ["q.life_time*70", "q.life_time*50", 0]}; an['bola'] = {"rotation": [0, "q.life_time*40", 0], "position": [0, "math.sin(q.life_time*110)*0.35", 0]}; petalas_soltas(g, an, 'item', c, 4.1, 5, tam=1.5, vel=80, alt=1.4); g.centro('item', (-6, 13, 0), (0, 0, 0), 'cristal'); out['orbe'] = (g, an)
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
    petalas_soltas(g, E['chao'], 'body', (0, 14, 6), 22, 10, tam=2.2, vel=58, alt=10)
    for est in ('paira', 'plana', 'mergulho'): E[est].update({k: v for k, v in E['chao'].items() if k.startswith('solta')})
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
        asas(g, an)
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
