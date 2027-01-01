"""Seis trajes que vivem sozinhos: sensei, corvo, borboleta, dragao, ronin e espectro. Tudo respira parado e abre quando ele corre."""
import math
from geo import *
import vestes as V
from vestes import fita, capa, onda, VEL
from vestes2 import braco, ataduras, gola_v, saia
def T(pano, barra, **k): return {'pano': pano, 'barra': barra, 'pano_petala': pano, **k}
ESTILOS = {
 'sensei': dict(nome='Grande Sensei', f='sensei', calca='solta', t=T('pano_neve', 'barra_ouro', pano_petala='pano_ouro_petala', obi='obi_vermelho', laca='laca_ouro')),
 'corvo': dict(nome='Corvo da Meia-Noite', f='corvo', calca='justa', t=T('pano_vazio', 'barra_roxo', obi='obi_preto', laca='couro_ninja', pano_branco='pano_vazio', palha='couro_ninja')),
 'borboleta': dict(nome='Dança da Borboleta', f='borboleta', calca='solta', t=T('pano_lunar', 'barra_roxo', pano_petala='pano_roxo_petala', obi='pano_rosa', laca='laca_roxa')),
 'dragao': dict(nome='Senhor do Dragão', f='dragao', calca='solta', t=T('pano_vazio', 'barra_ouro', pano_petala='pano_vazio', obi='obi_ouro', laca='laca_ouro', pano_branco='pano_vazio', palha='ouro')),
 'ronin': dict(nome='Ronin da Tempestade', f='ronin', calca='solta', t=T('pano_azul', 'barra_azul', pano_petala='pano_azul_petala', obi='obi_corda', laca='atadura', pano_branco='atadura')),
 'espectro': dict(nome='Espectro da Lua', f='espectro', calca='solta', t=T('pano_lunar', 'barra_lunar', obi='obi_preto', laca='laca_branca', pano_branco='pano_lunar')),
}
tronco = lambda g, t='pano': g.cubo('body', (-4, 12, -2), (8, 12, 4), t, inf=.28, f={'up': None})
def cinto(g, h=2.2, t='obi', y=12.3): g.cubo('body', (-4.2, y, -2.3), (8.4, h, 4.6), t, inf=.34)
def abre(parado, correndo, vel, fase, amp): return f"{r3(parado)}+{VEL}*{r3(correndo)}+math.sin(q.life_time*{vel}+{r3(fase)})*{r3(amp)}"
def volta(a, rx, rz, z=0):
    """distancia do centro ate a borda de um corpo oval, no rumo a (0 = costas): pena e palha passam por fora dos bracos"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return 1 / math.sqrt((c / rz) ** 2 + (s / rx) ** 2)
def sensei(g, an):
    # haori comprido branco e ouro, contas de oracao que balancam e um halo de petalas girando atras
    tronco(g); gola_v(g, 'pano_vinho', 'ouro'); cinto(g, 3.4); g.centro('body', (0, 14, -3), (2.6, 2.6, .5), 'flor_ouro'); saia(g, an, ['pano', 'pano', 'pano_petala', 'barra'], 11.4, 4, barra=12.4)
    for s in (-1, 1):
        g.cubo('body', (s * 3.7 - 1, 12.4, -2.85), (2, 11.8, .5), 'pano', inf=.16); g.cubo('body', (s * 2.6 - .2, 12.4, -3), (.4, 11.8, .5), 'ouro')
        g.cubo('body', (s * 5.8 - 2.6, 23.2, -3), (5.2, 1, 6), 'pano_ouro', inf=.16, rot=(0, 0, s * -9), piv=(s * 3.2, 23.6, 0)); g.cubo('body', (s * 7.6 - .5, 22.2, -3.1), (1, 1.5, 6.2), 'ouro', rot=(0, 0, s * -9), piv=(s * 3.2, 23.6, 0))
        b, x = braco(g, s, 14, inf=.38); g.cubo(b, (x - 2.2, 13.6, -2.3), (4.4, 4.4, 4.8), 'pano', inf=.5); g.cubo(b, (x - 2.3, 13, -2.4), (4.6, .9, 5), 'barra', inf=.52); fita(g, an, f'manga{s + 1}_', b, (x, 15.8, 2.8), 4.8, 4, 2.6, ['pano', 'pano', 'pano_petala', 'barra'], 4, 76, s * 60, 4, 12, 14, 1.2, .5, 5.6)
        fita(g, an, f'estola{s + 1}_', 'body', (s * 2.9, 23.8, -3.3), 1.9, 6, 2.5, ['pano_ouro', 'pano_ouro', 'pano_ouro', 'pano_ouro', 'pano_ouro_petala', 'barra'], 2.2, 78, s * 50, -2, -6, -6, .6, .3, 2.2, s * 2)
    capa(g, an, 'capa', ['pano', 'pano', 'pano_petala', 'pano', 'pano', 'pano', 'barra'], 11, 18, 21, 7, 4, 24, 3.2, 12)
    c = g.osso('contas', 'body', (0, 23.6, -2)); an[c] = {"rotation": [onda(1.6, 80, 0, 0, -6), 0, onda(1.2, 64, 30)]}
    for i in range(15): a = math.pi * (i + .5) / 15; g.centro(c, (math.cos(a) * 4.2, 23.4 - math.sin(a) * 7.6, -3.4 - math.sin(a) * .7), (1.25, 1.25, 1.25) if i != 7 else (1.9, 1.9, 1.9), 'laca_vermelha' if i % 4 else 'ouro')
    fita(g, an, 'borla_', c, (0, 15, -4.3), .9, 3, 1.3, 'pano_vinho', 5, 90, 0, 0, -6, -6, 3, .4)
    h = g.osso('halo', 'body', (0, 23, 6.4)); an[h] = {"rotation": [0, 0, "q.life_time*26"], "position": [0, "math.sin(q.life_time*60)*0.5", 0]}
    for i in range(10): o = g.osso(f'halo{i}', h, (0, 23, 6.4), (0, 0, i * 36)); g.centro(o, (0, 31.2, 6.4), (2.6, 3.4, .5), 'petala_ouro'); g.centro(o, (0, 28.6, 6.4), (.9, 1.6, .6), 'ouro'); an[o] = {"scale": [1, f"1+math.sin(q.life_time*90+{i * 36})*0.08", 1]}
    k = g.osso('halo_dentro', 'body', (0, 23, 6.4)); an[k] = {"rotation": [0, 0, "q.life_time*-40"]}
    for i in range(16): o = g.osso(f'hd{i}', k, (0, 23, 6.4), (0, 0, i * 22.5)); g.centro(o, (0, 27.2, 6.4), (1.85, .5, .5), 'luz_ouro')
def corvo(g, an):
    # manto de penas em camadas: cada fileira abre quando ele corre, como asa de passaro
    tronco(g); gola_v(g, 'couro_ninja', 'laca_roxa'); cinto(g, 1.8); g.centro('body', (0, 13.2, -3), (1.8, 1.8, .6), 'gema'); g.cubo('body', (-.7, 13.4, -2.9), (1.4, 12.4, .35), 'laca', rot=(0, 0, 38), piv=(0, 19.4, -2.9))
    for n, (y, rx, comp, larg, q, ang, rz) in enumerate(((25.6, 6, 4.8, 3.6, 11, 250, 3.6), (25, 8.6, 8, 4.2, 11, 220, 3.9), (23.4, 7.4, 14.5, 4.2, 7, 112, 4.1), (21.6, 6.6, 19, 4.4, 5, 74, 4.3))):
        for i in range(q):
            a = (i - (q - 1) / 2) * ang / (q - 1); raio = volta(a, rx, rz) - 1; t = 'pluma_corvo'; m = g.osso(f'pn{n}_{i}', 'body', (0, y, 0), (0, a, 0)); o = g.osso(f'p{n}_{i}', m, (0, y, raio + 1)); meio = g.osso(f'q{n}_{i}', o, (0, y - comp * .5, raio + 1))
            g.cubo(o, (-larg / 2, y - comp * .5 - .2, raio + .9), (larg, comp * .5 + .5, .3), t); g.cubo(meio, (-larg / 2, y - comp, raio + .95), (larg, comp * .5 + .2, .2), t, vira=True)
            f = abs(a) * 2 + n * 40; an[o] = {"rotation": [abre((20, 15, 9, 6)[n], 20 + n * 5, 76, -f, 2.6), 0, f"math.sin(q.life_time*60+{r3(f)})*2"]}; an[meio] = {"rotation": [abre(-4, 10, 76, -f - 50, 3.2), 0, 0]}
    for s in (-1, 1):
        b, x = braco(g, s, 12.6, inf=.26); g.cubo(b, (x - 2.1, 12.4, -2.1), (4.2, 5, 4.2), 'laca', inf=.34); [g.cubo(b, (x - 2.1, 13 + k * 1.5, -2.1), (4.2, .4, 4.2), 'laca_roxa', inf=.42) for k in range(3)]; o = g.osso(f'omb{s + 1}', b, (x + s * .5, 23.6, 0)); an[o] = {"rotation": [0, 0, onda(1.6, 70, s * 40, s * 4, s * 5)]}
        for k in range(3): g.cubo(o, (x + s * (1.4 + k * .5) - 1.8, 19.6 - k * 1.3, -2.6 + k * .2), (3.4, 4.8, 5.2 - k * .4), 'couro_ninja', rot=(0, 0, s * (18 + k * 8)), piv=(x + s * .5, 23.6, 0))
    # bico de corvo no ombro esquerdo: o cranio olha para os lados
    c = g.osso('cranio', 'leftArm', (6.6, 25.4, -1)); an[c] = {"rotation": ["math.sin(q.life_time*50)*5", "math.sin(q.life_time*34)*22", "math.sin(q.life_time*41)*4"]}; g.centro(c, (6.6, 26.6, -1), (3, 2.8, 3.2), 'osso_velho'); g.cubo(c, (6, 25.7, -5.2), (1.2, 1.4, 2.8), 'osso_velho', rot=(-8, 0, 0)); g.cubo(c, (6.2, 25.3, -6.2), (.8, 1, 1.4), 'carvao', rot=(-26, 0, 0)); [g.centro(c, (6.6 + s * 1.2, 27, -2.3), (.8, .9, .6), 'luz_roxa') for s in (-1, 1)]
def borboleta(g, an):
    # a capa sao duas asas de borboleta: parada respira, correndo bate
    tronco(g); gola_v(g, 'pano_rosa', 'luz_borboleta'); cinto(g, 3.4, 'pano_roxo'); g.cubo('body', (-4.2, 13.6, -2.3), (8.4, .7, 4.6), 'ouro', inf=.42)
    for s in (-1, 1):
        for n, (y, larg, alto, rz, t) in enumerate(((23.6, 13.5, 13.5, 26, 'asa_roxa'), (17, 10.5, 12, -16, 'asa_roxa2'))):
            o = g.osso(f'asab{n}_{s + 1}', 'body', (s * .5, y, 3)); an[o] = {"rotation": [abre(5 + n * 3, 18, 64, n * 40, 2), f"{s}*({abre(-24 - n * 6, 14, 64, n * 50, 7)}+{VEL}*math.sin(q.life_time*420+{n * 40})*16)", s * rz * .4]}
            g.cubo(o, (min(0, s * larg) + s * .4, y - alto * (.68 if n == 0 else .95), 3), (larg, alto, 0), t, vira=s > 0)
        b, x = braco(g, s, 14.4, inf=.34); g.cubo(b, (x - 2.2, 13.8, -2.3), (4.4, 4, 4.7), 'pano_petala', inf=.46); g.cubo(b, (x - 2.3, 13.2, -2.4), (4.6, .8, 4.9), 'barra', inf=.5); fita(g, an, f'manga{s + 1}_', b, (x, 15.6, 2.6), 4.4, 4, 2.2, ['pano', 'pano_petala', 'pano_petala', 'barra'], 4, 84, s * 60, 4, 12, 14, 1.4, .4, 5.4)
        fita(g, an, f'laco{s + 1}_', 'body', (s * 1.5, 14.6, 3.2), 1.9, 6, 2.5, 'pano_rosa', 5, 88, s * 70, 6, 15, 13, 3, .3, 1.5, s * 9); g.centro('body', (s * 2.1, 15.2, 3.3), (3.6, 3, 1.3), 'pano_rosa', rot=(0, 0, s * 20)); g.cubo('body', (s * 5.2 - 2, 23.2, -2.6), (4, .9, 5.2), 'pano_petala', inf=.18, rot=(0, 0, s * -7))
    g.centro('body', (0, 15.2, 3.6), (1.5, 2, 1.5), 'pano_roxo'); saia(g, an, ['pano', 'pano_petala', 'barra'], 9.6, 3, barra=11.6)
    # tres borboletinhas que voam em volta
    for i in range(3):
        r = g.osso(f'voa{i}', 'body', (0, 20, 0)); m = g.osso(f'voam{i}', r, (0, 20, -11)); an[r] = {"rotation": [0, f"{i * 120}+q.life_time*{38 + i * 9}", 0], "position": [0, f"math.sin(q.life_time*{70 + i * 13}+{i * 90})*6", 0]}; g.centro(m, (0, 20, -11), (.5, .5, 1.8), 'carvao')
        for s in (-1, 1): w = g.osso(f'voa{i}_{s + 1}', m, (0, 20, -11)); g.cubo(w, (min(0, s * 2.4), 20, -12), (2.4, 0, 2.4), 'asa_roxa', vira=s > 0); an[w] = {"rotation": [0, 0, f"{s}*(20+math.sin(q.life_time*900+{i * 60})*48)"]}
def dragao(g, an):
    # um dragao de jade enrolado no corpo: o corpo dele ondula e a cabeca vigia por cima do ombro
    tronco(g); gola_v(g, 'pano_ouro', 'ouro'); cinto(g, 2.8); g.centro('body', (0, 13.7, -3), (2.4, 2.4, .6), 'gema'); saia(g, an, ['pano', 'pano_petala', 'pano', 'barra'], 11, 4, barra=12)
    for s in (-1, 1):
        b, x = braco(g, s, 12.8, inf=.3); g.cubo(b, (x - 2.1, 12.6, -2.1), (4.2, 5.2, 4.2), 'laca', inf=.4); g.cubo(b, (x - 2.2, 17.6, -2.2), (4.4, .7, 4.4), 'ouro', inf=.42)
        o = g.osso(f'omb{s + 1}', b, (x, 24, 0)); an[o] = {"rotation": [0, 0, onda(1.2, 70, s * 40, s * 2, s * 4)]}
        for k in range(4): g.cubo(o, (x + s * k * .55 - 2.7, 22.9 - k * 1.7, -3 + k * .1), (5.4, 2.1, 6 - k * .2), 'escama_jade' if k < 3 else 'ouro', rot=(0, 0, s * (12 + k * 6)), piv=(x, 24, 0))
        g.haste(o, (x + s * 2.4, 24.6, 0), (x + s * 5.4, 28, 0), .8, 'osso'); g.haste(o, (x + s * 5.4, 28, 0), (x + s * 5.9, 30.2, 0), .5, 'osso')
    capa(g, an, 'capa', ['pano', 'pano', 'pano_petala', 'pano', 'pano', 'barra'], 9, 15, 18, 6, 3, 23.8, 3.8, 13)
    N, ant, R = 22, 'body', 5.1; P = []
    for i in range(N + 1): u = i / N; a = math.radians(-60 + u * 760); r = R * (1 + .1 * math.sin(a * 2)); P.append((math.sin(a) * (r + .7), 11.6 + u * 13.4, -math.cos(a) * (r - .9)))
    for i in range(N):
        p, q = P[i], P[i + 1]; o = g.osso(f'dg{i}', 'body', p); e = 1.1 + 1. * math.sin(min(1, i / N * 1.25 + .05) * math.pi * .62); g.haste(o, p, q, e, 'escama_jade'); m = [(p[k] + q[k]) / 2 for k in range(3)]; d = math.hypot(m[0], m[2]) or 1
        g.centro(o, (m[0] + m[0] / d * e * .62, m[1] + .5, m[2] + m[2] / d * e * .62), (.5, 1.1, .5), 'ouro'); f = i * 34; an[o] = {"position": [f"math.sin(q.life_time*92-{f})*{r3(.35 * P[i][0] / 5)}", f"math.sin(q.life_time*92-{f})*0.45", f"math.sin(q.life_time*92-{f})*{r3(.35 * P[i][2] / 5)}"]}
    h0 = P[-1]; c = g.osso('dcab', 'body', h0); x, y, z = h0; h0 = (x, y, z); x0 = x; x = -7.6; an[c] = {"rotation": ["math.sin(q.life_time*46)*7-4", "math.sin(q.life_time*31)*24", "math.sin(q.life_time*38)*6"], "position": [0, "math.sin(q.life_time*92-748)*0.45", 0]}
    g.haste(c, h0, ((x0 + x) / 2, y + 2.4, z + 2), 2.1, 'escama_jade'); g.haste(c, ((x0 + x) / 2, y + 2.2, z + 2), (x, y + 3.4, z), 2.2, 'escama_jade'); y += 4; g.centro(c, (x, y, z - 1), (3.4, 2.8, 3.6), 'escama_jade'); g.centro(c, (x, y - .2, z - 4), (2.4, 1.7, 3.4), 'escama_jade'); g.centro(c, (x, y + .9, z - 5.2), (1.6, .7, 1), 'ouro')
    j = g.osso('dman', c, (x, y - 1, z - 2)); g.centro(j, (x, y - 1.5, z - 3.8), (2, .7, 3.2), 'escama_jade'); [g.centro(j, (x + s * .7, y - 1, z - 5), (.3, .8, .3), 'dente') for s in (-1, 1)]; an[j] = {"rotation": ["8+math.max(0,math.sin(q.life_time*44))*16", 0, 0]}
    for s in (-1, 1): g.centro(c, (x + s * 1.45, y + .6, z - 2.4), (.7, .8, .9), 'luz_ouro'); g.haste(c, (x + s * .9, y + 1.2, z), (x + s * 2.2, y + 3.4, z + 2.6), .55, 'osso'); fita(g, an, f'bigode{s + 1}_', c, (x + s * 1.3, y - .2, z - 5.2), .35, 5, 1.3, 'ouro', 9, 86, s * 60, 20, 14, 8, 6, .3, .2, s * 34)
    for k in range(4): g.centro(c, (x, y + 1.4 - k * .6, z + .8 + k * .5), (.6, 2, 1.6), 'crina_mar', rot=(-34, 0, 0))
def ronin(g, an):
    # so uma manga, capa de palha contra a chuva e cachecol rasgado
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'pano_linho', inf=.24, f={'up': None}); g.cubo('body', (-1.2, 12, -2.5), (5.6, 12.2, .5), 'pano', inf=.2); g.cubo('body', (-4.2, 12, 2), (8.4, 12.2, .5), 'pano', inf=.2); ataduras_c = [g.cubo('body', (-4, 13.6 + i * 1.5, -2), (8, 1.1, 4), 'atadura', rot=(0, 0, 8 if i % 2 else -8), piv=(0, 14 + i * 1.5, 0), inf=.27) for i in range(3)]
    cinto(g, 2); [fita(g, an, f'no{i}_', 'body', (2.4 + i, 12.9, -3), .9, 5, 1.8, 'obi', 5, 92, i * 50, 0, -6, -8, 4, .4) for i in (0, 1)]; saia(g, an, ['pano', 'pano_petala', 'barra'], 9.2, 3)
    for n, (y, q, comp, rz, ang, rx) in enumerate(((23.4, 8, 13, 4.2, 120, 7), (24.6, 11, 8.5, 4.1, 200, 8.4), (25.6, 11, 5.4, 3.8, 236, 6.4))):
        for i in range(q): a = (i - (q - 1) / 2) * ang / (q - 1); z = volta(a, rx, rz); m = g.osso(f'mi{n}_{i}', 'body', (0, y, 0), (0, a, 0)); o = g.osso(f'mino{n}_{i}', m, (0, y, z)); g.cubo(o, (-1.7, y - comp, z - .15), (3.4, comp + .4, .4), 'palha', rot=(0, 0, (i % 3 - 1) * 4), piv=(0, y, z)); an[o] = {"rotation": [abre(13, 20, 84, -abs(a) * 1.5 - n * 50, 3), 0, f"math.sin(q.life_time*70+{i * 40})*2"]}
    g.cubo('body', (-4.7, 23.4, -3.2), (9.4, 2.2, 6.4), 'pano_vermelho' if 0 else 'pano_rubro', inf=.24); g.cubo('body', (-4.9, 22.6, -3.5), (9.8, 1.3, 6.8), 'pano_rubro', inf=.05)
    for i, x in enumerate((-2, 1.4)): fita(g, an, f'rabo{i}_', 'body', (x, 24.4, 5 + i * .3), 2.6, 9, 2.5, 'pano_rubro', 6, 112, i * 80, 14, 18, 12, 4, .25, 1.2, 5 - i * 10)
    b, x = braco(g, 1, 13, inf=.34); g.cubo(b, (x - 2.2, 12.8, -2.3), (4.4, 4.4, 4.7), 'pano_petala', inf=.44); fita(g, an, 'manga_', b, (x, 15, 2.6), 4.4, 3, 2.3, ['pano', 'pano_petala', 'barra'], 4, 84, 40, 4, 12, 14, 1.4, .4, 5.2)
    b, x = braco(g, -1, 19.6, t='pano_linho', inf=.24); ataduras(g, b, x, 12.6, 6); g.cubo(b, (x - 2.4, 21, -2.6), (4.4, 3.6, 5.2), 'couro_ninja', inf=.2, rot=(0, 0, 8), piv=(x, 24, 0)); [g.centro(b, (x - 2.7, 21.8 + k * 1.2, -1.6 + k * 1.3), (.6, .6, .6), 'ouro') for k in range(3)]
    o = g.osso('cabaca', 'body', (-4.6, 13, 0)); g.centro(o, (-5.6, 9.8, .2), (3, 3.2, 3), 'laca_vermelha'); g.centro(o, (-5.6, 12, .2), (2, 1.8, 2), 'laca_vermelha'); g.centro(o, (-5.6, 13.2, .2), (.9, .9, .9), 'atadura'); g.centro(o, (-5.6, 10.9, .2), (2.3, .5, 2.3), 'obi'); an[o] = {"rotation": [onda(5, 90, 0, 0, 16), 0, onda(3, 76, 40)]}
def espectro(g, an):
    # farrapos de luar que nunca param e seis fogos-fatuos em orbita
    tronco(g); g.cubo('body', (-1.6, 16, -2.4), (3.2, 8, .25), 'pano_vazio'); gola_v(g, 'pano_neve', 'luz_lua'); cinto(g, 2); g.centro('body', (0, 13.3, -3), (2.2, 2.2, .5), 'face_lua')
    for s in (-1, 1):
        b, x = braco(g, s, 13, inf=.32); [fita(g, an, f'far{s + 1}{k}_', b, (x + (k - 1) * 1.5, 15, 1.4 + k * .5), 1.9, 5, 2.3, ['pano', 'pano', 'barra', 'teia', 'teia'], 7, 70, s * 60 + k * 50, 5, 13, 15, 4, .2, 1.2, s * (k * 3)) for k in range(3)]; g.cubo(b, (x - 2.2, 20.6, -2.3), (4.4, 3.8, 4.6), 'laca', inf=.36); g.cubo(b, (x - 2.3, 20.2, -2.4), (4.6, .6, 4.8), 'luz_lua', inf=.3)
    for i in range(9):
        a = (i - 4) * 24; m = g.osso(f'vm{i}', 'body', (0, 23.8, 0), (0, a, 0)); L = 7 if i % 2 else 9; fita(g, an, f'veu{i}_', m, (0, 23.8, 3.9), 3.1, L, 2.5, ['pano'] * (L - 4) + ['barra', 'barra', 'teia', 'teia'], 4.2, 62, i * 47, 6, 14, 12, 3, .22, 1.3)
    for i in range(6): a = (i - 2.5) * 52 + 180; m = g.osso(f'sm{i}', 'body', (0, 12.6, 0), (0, a, 0)); fita(g, an, f'barrado{i}_', m, (0, 12.6, 3), 4, 4, 2.6, ['pano', 'pano', 'barra', 'teia'], 3.4, 66, i * 70, 4, 9, 8, 2, .22, 2.6)
    for i in range(6):
        r = g.osso(f'fogo{i}', 'body', (0, 19, 0)); m = g.osso(f'fogom{i}', r, (0, 19, -12)); an[r] = {"rotation": [0, f"{i * 60}-q.life_time*{44 if i % 2 else 36}", 0], "position": [0, f"math.sin(q.life_time*58+{i * 77})*5", 0]}; an[m] = {"scale": [f"1+math.sin(q.life_time*240+{i * 50})*0.14", f"1+math.sin(q.life_time*300+{i * 50})*0.22", 1]}
        for k in (0, 90): g.cubo(m, (-1.5, 15.4, -12), (3, 4.4, 0), 'fogo_azul2', rot=(180, k, 0), piv=(0, 18.6, -12))
        g.centro(m, (0, 18.4, -12), (1.5, 1.5, 1.5), 'luz_lua'); g.centro(m, (0, 18.4, -12), (.8, .8, .8), 'luz_branca')
def roupa(pos, k):
    from vestes2 import bainha
    E = ESTILOS[k]; g = Geo(f'roupa_{k}', pos, 8, 6, 1.4, E['t']); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'rightArm', 'leftArm')]; g.idx = {b['name']: b for b in g.o}; globals()[E['f']](g, an); bainha(g, an); return g, an
