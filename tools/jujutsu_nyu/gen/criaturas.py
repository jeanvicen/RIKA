"""Maldições, formas e invocações originais do Jujutsu Nyu."""
import math
from base import Modelo, anim, q

ROSA, ROSA2, VINHO = 'ffc2dc', 'e8709f', '7a1f45'


def _cadeia(m, pre, pai, piv, n, compr, tam, mats, eixo='z', dim=.9, rot=(0, 0, 0), curva=None):
    """cadeia de ossos (cauda, pescoço, tentáculo). eixo z = para trás; y- = para baixo."""
    x, y, z = piv; ant = pai
    for i in range(n):
        t = tam * (dim ** i)
        nm = f'{pre}{i}'
        r = rot if i == 0 else (curva[(i - 1) % len(curva)] if curva else (0, 0, 0))
        m.osso(nm, ant, (x, y, z), r)
        mt = mats[min(i, len(mats) - 1)]
        if eixo == 'z':
            m.cubo(nm, (x - t / 2, y - t / 2, z), (t, t, compr + t * .25), mt, chave=f'{pre[:3]}{i}'); z += compr
        elif eixo == '-z':
            m.cubo(nm, (x - t / 2, y - t / 2, z - compr - t * .25), (t, t, compr + t * .25), mt, chave=f'{pre[:3]}{i}'); z -= compr
        elif eixo == '-y':
            m.cubo(nm, (x - t / 2, y - compr - t * .2, z - t / 2), (t, compr + t * .2, t), mt, chave=f'{pre[:3]}{i}'); y -= compr
        else:
            m.cubo(nm, (x - t / 2, y, z - t / 2), (t, compr + t * .2, t), mt, chave=f'{pre[:3]}{i}'); y += compr
        ant = nm
    return ant, (x, y, z)


# ---------------------------------------------------------------- Raposa de Dez Caudas (forma final do Migu)
def raposa():
    m = Modelo('raposa', dens=1.6, larg=512, limites=(16, 12, 4))
    pelo = ('pelo', '4a2a40', '1f0f1b', {'petalas': .01, 'pc': 'd9628f'})
    claro = ('pelo', 'f3d3df', 'b9788f')
    casca = ('madeira', '6b4a3f', '2b1a18')
    glow = ('brilho', 'ff8fc0', 'ff3f86')
    m.osso('root'); m.osso('corpo', 'root', (0, 30, 6))
    # tronco em seções facetadas (arredondado)
    for z, r, y in ((-16, 9.5, 31), (-9, 10.5, 31), (-1, 9.6, 30.5), (7, 9, 30), (14, 8, 30)):
        m.caixa('corpo', (0, y, z), (r * 1.7, r * 2, 9), pelo)
        m.caixa('corpo', (0, y, z), (r * 2, r * 1.4, 8.4), pelo)
        m.caixa('corpo', (0, y, z), (r * 1.55, r * 1.55, 8.7), pelo, rot=(0, 0, 45))
    m.caixa('corpo', (0, 20.6, -8), (9, 3, 20), claro)
    # dorso de casca viva com brotos luminosos
    for i in range(7):
        z = -18 + i * 5.4; h = 5 + 3 * math.sin(i * .9)
        m.caixa('corpo', (0, 41 + h * .25, z), (2.4, h, 3.4), casca, rot=(-28, 0, 0))
        m.caixa('corpo', (0, 42.6 + h * .5, z + 1.6), (1.2, 2.2, 1.2), glow, rot=(-28, 0, 0))
        for s in (-1, 1):
            m.caixa('corpo', (s * 5.2, 40, z), (1.6, h * .7, 2.4), casca, rot=(-24, 0, -s * 24))
    # juba de pétalas
    m.osso('juba', 'corpo', (0, 33, -18))
    for fila, (raio, z, comp, inc) in enumerate(((8.6, -19, 11, 38), (9.6, -15.5, 13, 28), (9.6, -11.5, 12, 18))):
        for k in range(11):
            a = (k + fila * .5) / 11 * 360; rad = math.radians(a); c = comp * (1 + .28 * ((k * 7 + fila * 3) % 3 - 1))
            x, y = math.sin(rad) * raio, 32 + math.cos(rad) * raio
            m.caixa('juba', (x, y, z + 2), (5.4, c, 1.6), ('pelo', ('ffe3ee', 'f29cc0', 'b8527f')[fila], ('e58fb0', 'a13d68', '5a2440')[fila]), rot=(inc + 26, 0, a), chave=f'juba{fila}')
    # pescoço + cabeça
    m.osso('pescoco', 'corpo', (0, 34, -18), (-8, 0, 0))
    m.caixa('pescoco', (0, 36, -22), (11, 11, 12), pelo)
    m.caixa('pescoco', (0, 36, -22), (8.6, 8.6, 12.4), pelo, rot=(0, 0, 45))
    m.osso('cabeca', 'pescoco', (0, 39, -27), (12, 0, 0))
    m.caixa('cabeca', (0, 40, -31), (12.5, 10, 9.5), pelo)
    m.caixa('cabeca', (0, 40.4, -30.5), (14.4, 7, 7.6), pelo)
    for s in (-1, 1):  # bochechas em tufos
        m.caixa('cabeca', (s * 7.4, 37, -29), (3, 7.5, 5), claro, rot=(0, s * 24, s * 22))
        m.caixa('cabeca', (s * 7.8, 34.6, -28), (2.4, 5.5, 3.6), claro, rot=(0, s * 30, s * 38))
    m.caixa('cabeca', (0, 38.6, -39), (6.6, 4.2, 9.5), pelo, rot=(5, 0, 0))
    m.caixa('cabeca', (0, 37.1, -38.4), (7, 2, 9.4), claro, rot=(5, 0, 0))
    m.caixa('cabeca', (0, 40.2, -43.9), (2.6, 2, 1.6), ('liso', '1a0d14', '000000'))
    for s in (-1, 1):
        m.caixa('cabeca', (s * 3.9, 41.6, -35.9), (3.8, 1.3, .8), glow, rot=(0, -s * 16, -s * 20))
        m.caixa('cabeca', (s * 4.4, 40.2, -35.8), (.7, 3.4, .5), ('brilho', 'ff5f9a', 'c4145a'), rot=(0, -s * 16, s * 14))
        m.caixa('cabeca', (s * 2.7, 35.4, -42), (.9, 2.6, .9), ('osso', 'fff7ec', 'd8c3a8'), rot=(8, 0, 0))
        m.caixa('cabeca', (s * 2.9, 35.8, -38.4), (.7, 1.6, .7), ('osso', 'fff7ec', 'd8c3a8'))
        m.osso(f'orelha{"E" if s > 0 else "D"}', 'cabeca', (s * 4.6, 44, -28), (-6, s * 14, -s * 14))
        o = f'orelha{"E" if s > 0 else "D"}'
        for i, (w, h) in enumerate(((5.4, 4), (4.2, 4), (2.9, 4), (1.6, 3.4))):
            m.caixa(o, (s * 4.8, 46 + i * 3.5, -28 + i * .5), (w, h, 2.2 - i * .3), pelo)
            if i < 3: m.caixa(o, (s * 4.8, 46 + i * 3.5, -29.2 + i * .6), (w * .55, h * .9, .5), ('pelo', 'ff9cc2', 'b63a6d'))
        # galhada de cerejeira (marca original da forma)
        g = f'galho{"E" if s > 0 else "D"}'
        m.osso(g, 'cabeca', (s * 2.4, 45, -31), (-34, 0, -s * 22))
        for i, (ln, w) in enumerate(((7, 1.8), (7, 1.4), (6, 1.0))):
            m.osso(f'{g}{i}', g if i == 0 else f'{g}{i-1}', (s * 2.4, 45 + sum((7, 7, 6)[:i]), -31), (0 if i == 0 else 16, 0, 0 if i == 0 else s * 20 * (-1) ** i))
            y0 = 45 + sum((7, 7, 6)[:i])
            m.cubo(f'{g}{i}', (s * 2.4 - w / 2, y0, -31 - w / 2), (w, ln, w), casca)
            m.caixa(f'{g}{i}', (s * 2.4 + s * 2, y0 + ln * .7, -31), (4, .9, .9), casca, rot=(0, 0, s * 35))
            for r in (0, 60, 120):
                m.caixa(f'{g}{i}', (s * 2.4 + s * 2.6, y0 + ln * .95, -31), (7 - i, 7 - i, .01), ('florada', ROSA, ROSA2), rot=(20, r, 0), faces=('north', 'south'), chave='flor')
    m.osso('mandibula', 'cabeca', (0, 36.6, -34), (4, 0, 0))
    m.caixa('mandibula', (0, 35.4, -38), (5.6, 1.6, 9), claro)
    m.caixa('mandibula', (0, 36.3, -37.6), (4, .5, 7.4), ('carne', 'd2507c', '8c1f47'))
    for s in (-1, 1): m.caixa('mandibula', (s * 2.2, 36.8, -41.4), (.7, 1.8, .7), ('osso', 'fff7ec', 'd8c3a8'))
    # patas em 3 segmentos
    for nome, x, z, tras in (('FE', 6.5, -14, 0), ('FD', -6.5, -14, 0), ('TE', 6, 15, 1), ('TD', -6, 15, 1)):
        s = 1 if x > 0 else -1
        m.osso(f'pata{nome}', 'root', (x, 28, z), (0, 0, 0))
        m.caixa(f'pata{nome}', (x, 25, z), (7, 14, 8.5 + tras * 2.5), pelo, rot=(-8 if not tras else 12, 0, 0))
        m.osso(f'canela{nome}', f'pata{nome}', (x, 18, z + (1 if not tras else -1)))
        m.caixa(f'canela{nome}', (x, 12, z + (1 if not tras else 2.5)), (4.6, 14, 5), pelo, rot=(6 if not tras else -20, 0, 0))
        m.osso(f'pe{nome}', f'canela{nome}', (x, 5, z + (1 if not tras else 4)))
        zz = z + (1 if not tras else 4)
        m.caixa(f'pe{nome}', (x, 3.6, zz), (4.4, 5, 4.4), ('pelo', 'f3d3df', 'b9788f', {'faixa': 'd2507c'}))
        m.caixa(f'pe{nome}', (x, 1.7, zz - 2.2), (6.2, 3.2, 8), claro)
        for k in (-1, 0, 1): m.caixa(f'pe{nome}', (x + k * 1.9, 1, zz - 6.6), (1, 1.4, 2.4), ('osso', '3b2029', '120910'))
    # dez caudas em leque, cada uma com 6 segmentos e ponta florida
    for k in range(10):
        lin = k % 2; f = (k - 4.5) / 4.5
        m.osso(f'cauda{k}', 'corpo', (f * 4.5, 32 + (1 - abs(f)) * 3 + lin * 1.5, 17))
        ax = 16 + (1 - abs(f)) * 42 + lin * 8; ay = f * 54
        tons = [pelo, pelo, ('pelo', '4a2134', '2a1622'), ('pelo', '9a3f66', '4a2134'), ('pelo', 'e58fb0', '9a3f66'), ('pelo', 'ffe3ee', 'f29cc0')]
        x, y, z = f * 4.5, 32 + (1 - abs(f)) * 3 + lin * 1.5, 17; ant = f'cauda{k}'
        for i, (t, c) in enumerate(((4.2, 9), (5.4, 9), (6.6, 9), (7, 9), (6, 8), (3.8, 7))):
            nm = f'c{k}_{i}'
            m.osso(nm, ant, (x, y, z), (ax, ay, 0) if i == 0 else (9 if i < 3 else -15, -f * 5, 0))
            m.cubo(nm, (x - t / 2, y - t / 2, z), (t, t, c + 1.5), tons[i], chave=f'cau{i}')
            m.cubo(nm, (x - t * .42, y - t * .42, z + .3), (t * .84, t * .84, c + 1), tons[i], rot=(0, 0, 45), chave=f'caub{i}')
            if i == 5:
                for r in (0, 90): m.caixa(nm, (x, y, z + 7), (11, 11, .01), ('florada', ROSA, ROSA2), rot=(0, r, 0), faces=('north', 'south'), chave='flor2')
            z += c; ant = nm
    n = m.gravar()
    # ---- animações
    caudas = {}
    for k in range(10):
        for i in range(6):
            amp = 3 + i * 1.6
            caudas[f'c{k}_{i}'] = {'rotation': [f'math.sin(query.life_time*95+{k*37-i*42})*{amp:.1f}', f'math.cos(query.life_time*70+{k*51-i*38})*{amp*.9:.1f}', 0]}
    anim('raposa', 'raposa.caudas', caudas)
    anim('raposa', 'raposa.parada', {
        'corpo': {'position': [0, 'math.sin(query.life_time*80)*0.5', 0]}, 'pescoco': {'rotation': ['math.sin(query.life_time*80-40)*2', 'math.sin(query.life_time*33)*5', 0]},
        'orelhaE': {'rotation': ['math.max(0,math.sin(query.life_time*140)-0.9)*120', 0, 0]}, 'mandibula': {'rotation': ['2+math.sin(query.life_time*80)*2', 0, 0]},
        'juba': {'scale': ['1+math.sin(query.life_time*80)*0.03'] * 3}})

    def passo(vel, a, dobra, corpo, f):
        d = f'query.modified_distance_moved*{vel}'
        o = {}
        for nm, fase in f.items():
            o['pata' + nm] = {'rotation': [f'math.sin({d}+{fase})*{a}*math.min(query.modified_move_speed*2,1)', 0, 0]}
            o['canela' + nm] = {'rotation': [f'(math.cos({d}+{fase})*{dobra}-{dobra*.4:.1f})*math.min(query.modified_move_speed*2,1)' if nm[0] == 'F' else f'({dobra*.4:.1f}-math.cos({d}+{fase})*{dobra})*math.min(query.modified_move_speed*2,1)', 0, 0]}
            o['pe' + nm] = {'rotation': [f'math.sin({d}+{fase}+70)*{a*.6:.1f}*math.min(query.modified_move_speed*2,1)', 0, 0]}
        o['corpo'] = {'rotation': [f'math.sin({d}*{corpo[1]})*{corpo[0]}*math.min(query.modified_move_speed*2,1)', 0, 0], 'position': [0, f'math.cos({d}*{corpo[1]})*{corpo[2]}*math.min(query.modified_move_speed*2,1)', 0]}
        o['pescoco'] = {'rotation': [f'-math.sin({d}*{corpo[1]}-30)*{corpo[0]}*math.min(query.modified_move_speed*2,1)', 0, 0]}
        return o
    anim('raposa', 'raposa.andar', passo(22, 26, 22, (2, 2, .8), {'FE': 0, 'TD': 20, 'FD': 180, 'TE': 200}))
    anim('raposa', 'raposa.correr', passo(17, 52, 40, (9, 1, 3), {'FE': 0, 'FD': 35, 'TE': 170, 'TD': 205}))
    anim('raposa', 'raposa.pulo', {'pataFE': q(r=[-50, 0, 0]), 'pataFD': q(r=[-44, 0, 0]), 'canelaFE': q(r=[50, 0, 0]), 'canelaFD': q(r=[46, 0, 0]),
                                   'pataTE': q(r=[48, 0, 0]), 'pataTD': q(r=[42, 0, 0]), 'corpo': q(r=[-12, 0, 0])})
    anim('raposa', 'raposa.rugido', {
        'pescoco': q(r={0: [0, 0, 0], .35: [22, 0, 0], .7: [-38, 0, 0], 2.1: [-34, 0, 0], 2.7: [0, 0, 0]}),
        'cabeca': q(r={0: [0, 0, 0], .35: [14, 0, 0], .7: [-6, 0, 0], .9: [-6, 0, 4], 1.1: [-6, 0, -4], 1.3: [-6, 0, 4], 1.5: [-6, 0, -4], 2.1: [0, 0, 0], 2.7: [0, 0, 0]}),
        'mandibula': q(r={0: [0, 0, 0], .5: [4, 0, 0], .75: [46, 0, 0], 2.1: [42, 0, 0], 2.6: [0, 0, 0]}),
        'corpo': q(r={0: [0, 0, 0], .35: [7, 0, 0], .7: [-6, 0, 0], 2.1: [-5, 0, 0], 2.7: [0, 0, 0]}),
        'juba': q(s={0: [1, 1, 1], .7: [1.35, 1.35, 1.1], 2.1: [1.3, 1.3, 1.1], 2.7: [1, 1, 1]})}, loop=False, dur=2.7)
    anim('raposa', 'raposa.patada', {
        'corpo': q(r={0: [0, 0, 0], .25: [-20, 14, 6], .45: [8, -12, -4], .8: [0, 0, 0]}),
        'pataFE': q(r={0: [0, 0, 0], .25: [-85, 0, -30], .45: [30, 0, 26], .8: [0, 0, 0]}), 'canelaFE': q(r={0: [0, 0, 0], .25: [55, 0, 0], .45: [0, 0, 0], .8: [0, 0, 0]}),
        'mandibula': q(r={0: [0, 0, 0], .3: [24, 0, 0], .8: [0, 0, 0]})}, loop=False, dur=.8)
    anim('raposa', 'raposa.mordida', {
        'pescoco': q(r={0: [0, 0, 0], .2: [-22, 0, 0], .4: [26, 0, 0], .8: [0, 0, 0]}), 'cabeca': q(p={0: [0, 0, 0], .4: [0, 0, -7], .8: [0, 0, 0]}),
        'mandibula': q(r={0: [0, 0, 0], .2: [44, 0, 0], .4: [0, 0, 0], .8: [0, 0, 0]})}, loop=False, dur=.8)
    anim('raposa', 'raposa.sopro', {
        'pescoco': q(r={0: [0, 0, 0], .5: [-30, 0, 0], .8: [12, 0, 0], 2: [10, 0, 0], 2.5: [0, 0, 0]}), 'mandibula': q(r={0: [0, 0, 0], .6: [6, 0, 0], .8: [40, 0, 0], 2: [38, 0, 0], 2.5: [0, 0, 0]}),
        'corpo': q(r={0: [0, 0, 0], .5: [-8, 0, 0], .8: [5, 0, 0], 2: [4, 0, 0], 2.5: [0, 0, 0]})}, loop=False, dur=2.5)
    esp = {f'cauda{k}': q(r={0: [0, 0, 0], .3: [-10, 0, 0], .6: [60 + k % 3 * 10, (4.5 - k) * 6, 0], 1.1: [0, 0, 0]}) for k in range(10)}
    anim('raposa', 'raposa.chicote', {**esp, 'corpo': q(r={0: [0, 0, 0], .3: [6, 0, 0], .6: [-14, 0, 0], 1.1: [0, 0, 0]})}, loop=False, dur=1.1)
    anim('raposa', 'raposa.nascer', {'root': q(s={0: [.05, .05, .05], .5: [.6, .8, .6], .9: [1.12, 1.05, 1.12], 1.2: [1, 1, 1]})}, loop=False, dur=1.2)
    return n



FLOR = ('florada', ROSA, ROSA2)


# ---------------------------------------------------------------- Colosso do Carrilhão (forma do Guardião / classe S)
def colosso():
    m = Modelo('colosso', dens=1.5, larg=512, limites=(7, 8, 3))
    br = ('metal', 'd8a24a', '5c3514', {'runas': '7ff5e0'}); esc = ('metal', '7d5a2e', '2b1a0e'); verd = ('metal', '4fae98', '1d4a44')
    glow = ('brilho', 'a9fff0', '2fd3b8'); pano = ('pano', '1f3b46', '0e1c22', {'faixa': 'd8a24a', 'fh': .08})
    m.osso('root'); m.osso('quadril', 'root', (0, 30, 0)); m.caixa('quadril', (0, 31, 0), (13, 7, 9), esc)
    m.caixa('quadril', (0, 25, -4.8), (8, 13, .8), pano); m.caixa('quadril', (0, 25, 4.8), (10, 14, .8), pano)
    m.osso('tronco', 'quadril', (0, 34, 0))
    m.caixa('tronco', (0, 38, 0), (11, 9, 8), esc)
    # peito em forma de sino, facetado
    for i, (r, y, h) in enumerate(((12.5, 42, 4), (11.4, 46, 5), (9.6, 50.5, 5), (7, 55, 4))):
        for rot in (0, 45): m.caixa('tronco', (0, y, 0), (r * 1.55, h, r * 1.55 * .8), br, rot=(0, rot, 0), chave=f'sino{i}')
    m.caixa('tronco', (0, 40.2, 0), (21, 1.6, 17), verd); m.caixa('tronco', (0, 40.2, 0), (21, 1.5, 17), verd, rot=(0, 45, 0))
    m.osso('badalo', 'tronco', (0, 49, -9.4)); m.caixa('badalo', (0, 46.6, -9.6), (4.4, 6, 1.4), glow); m.caixa('badalo', (0, 46.6, -9.5), (6.4, 3.6, 1.2), glow)
    m.osso('cabeca', 'tronco', (0, 57, 0))
    m.caixa('cabeca', (0, 61, 0), (8, 8, 8), esc); m.caixa('cabeca', (0, 61.4, -4.2), (6.4, 6.4, 1), ('osso', 'efe2c4', '9c8a66'))
    for s in (-1, 1):
        m.caixa('cabeca', (s * 1.7, 62, -4.9), (1.9, .8, .4), glow, rot=(0, 0, -s * 14))
        for i in range(4):  # chifres-diapasão
            m.caixa('cabeca', (s * (5.2 + i * 1.6 - (i > 2) * 1), 63 + i * 3.4, 0), (2.6 - i * .4, 4.4, 2.6 - i * .4), br, rot=(0, 0, -s * (48 - i * 18)))
    m.caixa('cabeca', (0, 66, 0), (5, 3, 6), br); m.caixa('cabeca', (0, 68.6, 0), (2, 3, 2), glow)
    for i in range(3): m.caixa('cabeca', (0, 58.6 - i * 1.4, -4.6), (4.4 - i, 1, .7), esc)
    for l, s in (('E', 1), ('D', -1)):
        b = f'braco{l}'; m.osso(b, 'tronco', (s * 11.5, 51, 0), (0, 0, -s * 6))
        for r in (0, 45): m.caixa(b, (s * 13, 52, 0), (8.6, 7.4, 8.6), br, rot=(0, r, s * 12), chave='ombro')
        m.caixa(b, (s * 13, 48, 0), (10, 1.4, 10), verd, rot=(0, 0, s * 12)); m.caixa(b, (s * 13, 43, 0), (5, 11, 5.4), esc)
        m.osso(f'ante{l}', b, (s * 13, 38, 0), (-14, 0, 0))
        m.caixa(f'ante{l}', (s * 13, 32, 0), (7, 12, 7.6), br); m.caixa(f'ante{l}', (s * 13, 32, 0), (5.6, 11, 9), br); m.caixa(f'ante{l}', (s * 13, 26.4, 0), (8.6, 1.4, 9), verd)
        m.osso(f'mao{l}', f'ante{l}', (s * 13, 25.5, 0)); m.caixa(f'mao{l}', (s * 13, 23, 0), (6, 5, 6.6), esc)
        for k in range(3): m.caixa(f'mao{l}', (s * 14.4, 19.4, -2.2 + k * 2.2), (1.8, 4.4, 1.7), esc, rot=(0, 0, -s * 10))
        m.caixa(f'mao{l}', (s * 10.6, 21, -2), (1.7, 4, 1.7), esc, rot=(0, 0, s * 20))
        p = f'perna{l}'; m.osso(p, 'root', (s * 4.6, 29, 0)); m.caixa(p, (s * 5, 23, 0), (6.6, 13, 7), esc); m.caixa(p, (s * 5.6, 25, -.4), (7, 7, 8), br)
        m.osso(f'canela{l}', p, (s * 5, 16.5, 0)); m.caixa(f'canela{l}', (s * 5, 9.5, 0), (7, 13, 7.4), br); m.caixa(f'canela{l}', (s * 5, 16.4, -3.4), (5, 4.6, 2.4), verd)
        m.caixa(f'canela{l}', (s * 5, 2, -1.2), (8, 4, 11), esc); m.caixa(f'canela{l}', (s * 5, 3.4, -5), (7, 1.6, 3), br)
    # arco de oito sininhos atrás
    m.osso('arco', 'tronco', (0, 54, 8))
    for k in range(9):
        a = math.radians(-100 + k * 25); x, y = math.sin(a) * 17, 54 + math.cos(a) * 15
        m.caixa('arco', (x, y, 8), (7, 1.4, 1.4), esc, rot=(0, 0, math.degrees(a)), chave='arc')
        if k % 1 == 0 and k < 9:
            m.osso(f'sin{k}', 'arco', (x, y, 8)); m.caixa(f'sin{k}', (x, y - 2.6, 8), (3, 3.4, 3), br, chave='s1'); m.caixa(f'sin{k}', (x, y - 4.2, 8), (4, .9, 4), verd, chave='s2'); m.caixa(f'sin{k}', (x, y - 5, 8), (1, 1, 1), glow, chave='s3')
    n = m.gravar()
    d = 'query.modified_distance_moved*30'; w = '*math.min(query.modified_move_speed*2,1)'
    sinos = {f'sin{k}': {'rotation': [0, 0, f'math.sin(query.life_time*120+{k*40})*9']} for k in range(9)}
    anim('colosso', 'colosso.parado', {**sinos, 'tronco': {'rotation': ['1+math.sin(query.life_time*60)*1.4', 0, 0]}, 'badalo': {'scale': ['1+math.sin(query.life_time*120)*0.07'] * 3},
        'bracoE': {'rotation': ['math.sin(query.life_time*60)*2', 0, 'math.sin(query.life_time*60)*-1.6']}, 'bracoD': {'rotation': ['math.sin(query.life_time*60)*2', 0, 'math.sin(query.life_time*60)*1.6']}})
    anim('colosso', 'colosso.andar', {'pernaE': {'rotation': [f'math.sin({d})*32{w}', 0, 0]}, 'pernaD': {'rotation': [f'-math.sin({d})*32{w}', 0, 0]},
        'canelaE': {'rotation': [f'(14+math.cos({d})*20){w}', 0, 0]}, 'canelaD': {'rotation': [f'(14-math.cos({d})*20){w}', 0, 0]},
        'bracoE': {'rotation': [f'-math.sin({d})*26{w}', 0, 0]}, 'bracoD': {'rotation': [f'math.sin({d})*26{w}', 0, 0]}, 'quadril': {'rotation': [f'6{w}', f'math.sin({d})*7{w}', 0], 'position': [0, f'math.cos({d}*2)*0.9{w}', 0]}})
    anim('colosso', 'colosso.soco', {'tronco': q(r={0: [0, 0, 0], .3: [-6, 32, 0], .5: [14, -36, 0], .9: [0, 0, 0]}), 'bracoD': q(r={0: [0, 0, 0], .3: [40, 0, -30], .5: [-96, 0, 6], .9: [0, 0, 0]}),
        'anteD': q(r={0: [0, 0, 0], .3: [-70, 0, 0], .5: [10, 0, 0], .9: [0, 0, 0]})}, loop=False, dur=.9)
    anim('colosso', 'colosso.pisao', {'tronco': q(r={0: [0, 0, 0], .5: [-26, 0, 0], .75: [42, 0, 0], 1.1: [36, 0, 0], 1.6: [0, 0, 0]}), 'root': q(p={0: [0, 0, 0], .5: [0, 5, 0], .75: [0, -3, 0], 1.6: [0, 0, 0]}),
        'bracoE': q(r={0: [0, 0, 0], .5: [-168, 0, 10], .75: [-52, 0, 0], 1.1: [-50, 0, 0], 1.6: [0, 0, 0]}), 'bracoD': q(r={0: [0, 0, 0], .5: [-168, 0, -10], .75: [-52, 0, 0], 1.1: [-50, 0, 0], 1.6: [0, 0, 0]})}, loop=False, dur=1.6)
    return n


# ---------------------------------------------------------------- Maldições
def pinguelo():
    m = Modelo('pinguelo', dens=3, larg=256, limites=(2, 2, 1))
    az = ('liso', '5fd1c4', '17605f'); m.osso('root'); m.osso('corpo', 'root')
    for w, h, y in ((10, 6, 3.6), (8.4, 8.6, 4.8), (6, 10.6, 6), (3.4, 12.6, 7.4)): m.caixa('corpo', (0, y, 0), (w, h, w), az); m.caixa('corpo', (0, y, 0), (w * .84, h * .9, w * .84), az, rot=(0, 45, 0))
    m.osso('ponta', 'corpo', (0, 13, 0), (0, 0, 14)); m.caixa('ponta', (0, 15, 0), (1.8, 4.4, 1.8), az); m.caixa('ponta', (0, 18.4, 0), (2.6, 2.6, 2.6), ('brilho', 'e9fff9', '5ff0d8'), rot=(45, 0, 45))
    m.osso('olho', 'corpo', (0, 6, -5)); m.caixa('olho', (0, 6.2, -4.9), (5.6, 4.6, 1), ('liso', 'fdfdf3', 'cfd6c0')); m.osso('iris', 'olho', (0, 6.2, -5.4)); m.caixa('iris', (0, 6.2, -5.6), (2.4, 3, .6), ('brilho', 'ffcf5c', 'e0662a')); m.caixa('iris', (0, 6.2, -5.95), (.9, 2.2, .3), ('liso', '14080a', '000000'))
    for s in (-1, 1): m.osso(f'pe{s}', 'root', (s * 2.4, 1.4, 0)); m.caixa(f'pe{s}', (s * 2.6, .7, -1.4), (3, 1.4, 4.4), ('liso', '17605f', '0c3535'))
    n = m.gravar(); d = 'query.modified_distance_moved*160'
    anim('maldicoes', 'pinguelo.vida', {'corpo': {'scale': ['1+math.sin(query.life_time*220)*0.05', '1-math.sin(query.life_time*220)*0.06', '1+math.sin(query.life_time*220)*0.05'], 'position': [0, f'math.abs(math.sin({d}))*3', 0]}, 'ponta': {'rotation': ['math.sin(query.life_time*220)*8', 0, 'math.cos(query.life_time*170)*14']}, 'iris': {'position': ['math.sin(query.life_time*60)*0.9', 'math.cos(query.life_time*83)*0.5', 0]}, 'pe-1': {'rotation': [f'math.sin({d})*40', 0, 0]}, 'pe1': {'rotation': [f'-math.sin({d})*40', 0, 0]}})
    return n


def larva():
    m = Modelo('larva', dens=3, larg=128, limites=(2, 1.5, .6)); c = ('carne', 'e8b3c0', '8c2f4e'); m.osso('root'); ant = 'root'
    for i, (t, z) in enumerate(((3.4, -5), (4.2, -2), (4.4, 1), (3.8, 4), (2.6, 6.6))):
        o = f's{i}'; m.osso(o, ant if i else 'root', (0, 2, z + 1.5)); ant = 'root'
        m.caixa(o, (0, t / 2, z), (t, t, 3.4), c); m.caixa(o, (0, t / 2, z), (t * .8, t * 1.12, 3), c)
        if i in (1, 2, 3): m.caixa(o, (0, t + .4, z), (1, 1.4, 1), ('brilho', 'ff6d8e', 'd01745'))
    m.caixa('s0', (0, 1.6, -7), (2.4, 2, .8), ('liso', '3a0a18', '14040a'))
    for s in (-1, 1): m.caixa('s0', (s * 1.2, 1.4, -7.6), (.5, .5, 2), ('osso', 'fff2df', 'c7ab85'), rot=(0, s * 22, 0)); m.caixa('s0', (s * 1.1, 3, -6.6), (.7, .7, .5), ('brilho', 'ffd36b', 'ff7a2a'))
    n = m.gravar(); anim('maldicoes', 'larva.vida', {f's{i}': {'position': [f'math.sin(query.life_time*420-{i*70})*0.5', f'math.max(0,math.sin(query.life_time*420-{i*70}))*1.2', 0], 'scale': [1, f'1+math.sin(query.life_time*420-{i*70})*0.09', 1]} for i in range(5)}); return n


def fiapo():
    """Aranha de carretéis e linha"""
    m = Modelo('fiapo', dens=2.5, larg=256, limites=(4, 3, 1)); li = ('pano', 'd13a4f', '5a0f22'); md = ('madeira', 'caa074', '5f3b22'); ag = ('metal', 'e6ecf2', '6a7687')
    m.osso('root'); m.osso('corpo', 'root', (0, 13, 0))
    for r in (0, 45): m.caixa('corpo', (0, 14, 5), (9, 9, 11), li, rot=(0, 0, r)); 
    for z in (-1, 11.4):
        for r in (0, 45): m.caixa('corpo', (0, 14, z), (11, 11, 1.4), md, rot=(0, 0, r))
    m.osso('cabeca', 'corpo', (0, 14, -2)); m.caixa('cabeca', (0, 14, -5), (7, 6, 6), md); m.caixa('cabeca', (0, 14, -5), (6, 7.4, 5), md)
    for x, y, t in ((-1.8, 15.4, 1.9), (1.8, 15.4, 1.9), (0, 13, 2.4), (-2.7, 13.2, 1.1), (2.7, 13.2, 1.1)): m.caixa('cabeca', (x, y, -8.2), (t, t, .7), ('brilho', 'fff0b8', 'ff9d3b'), rot=(0, 0, 45))
    for s in (-1, 1): m.osso(f'tes{s}', 'cabeca', (s * 1.6, 11.4, -7.4)); m.caixa(f'tes{s}', (s * 1.8, 10, -11), (.7, 1.8, 8), ag, rot=(14, s * 6, 0))
    for i in range(4):
        for s in (-1, 1):
            o = f'p{i}{"E" if s > 0 else "D"}'; z = -1 + i * 3.2; yaw = (-34 + i * 24) * s
            m.osso(o, 'corpo', (s * 4, 14, z), (0, -yaw, 0)); m.caixa(o, (s * 9, 18.6, z), (12, 1.3, 1.3), md, rot=(0, 0, s * -36), chave='pn'); m.osso(o + 'b', o, (s * 13.4, 22, z)); m.caixa(o + 'b', (s * 15.8, 11.6, z), (1, 22, 1), ag, rot=(0, 0, -s * 13), chave='pa')
    n = m.gravar(); an = {}
    for i in range(4):
        for s in ('E', 'D'):
            f = i * 90 + (180 if s == 'D' else 0); d = f'query.modified_distance_moved*90+{f}'
            an[f'p{i}{s}'] = {'rotation': [0, f'math.sin({d})*18', f'math.max(0,math.cos({d}))*{14 if s=="E" else -14}*math.min(1,query.modified_move_speed*3)+math.sin(query.life_time*90+{f})*1.5']}
    an['corpo'] = {'position': [0, 'math.sin(query.life_time*110)*0.5', 0]}; an['tes-1'] = {'rotation': [0, 'math.sin(query.life_time*300)*12', 0]}; an['tes1'] = {'rotation': [0, '-math.sin(query.life_time*300)*12', 0]}
    anim('maldicoes', 'fiapo.vida', an); return n


def carpideira():
    """Véu flutuante que chora"""
    m = Modelo('carpideira', dens=2, larg=256, limites=(3, 4, 1.6)); veu = ('pano', 'cfd6ee', '4b5380'); os = ('osso', 'f4efe4', 'a79b86'); gl = ('brilho', 'bfe6ff', '4d8bff')
    m.osso('root'); m.osso('corpo', 'root', (0, 26, 0)); m.caixa('corpo', (0, 25, 0), (8, 9, 5), veu)
    m.osso('cabeca', 'corpo', (0, 30, 0), (10, 0, 0)); m.caixa('cabeca', (0, 33.6, -.4), (6.4, 7.4, 5.6), os)
    m.caixa('cabeca', (0, 35, .4), (8.4, 9, 7), veu, faces=('east', 'west', 'south', 'up')); m.caixa('cabeca', (0, 38.4, -3.2), (8.8, 2, 1), veu)
    for s in (-1, 1):
        m.caixa('cabeca', (s * 1.6, 33.6, -3.4), (1.5, 1.1, .4), ('liso', '10101c', '000000')); m.caixa('cabeca', (s * 1.6, 31, -3.45), (.7, 4.2, .4), gl)
        m.caixa('cabeca', (s * 4.6, 33, -3.4), (1.2, 12, .8), veu)
        b = f'br{s}'; m.osso(b, 'corpo', (s * 4.6, 28.4, 0), (-46, 0, s * 8)); m.caixa(b, (s * 5, 24, 0), (3, 10, 3.4), veu); m.osso(b + 'b', b, (s * 5, 19.4, 0), (-34, 0, 0)); m.caixa(b + 'b', (s * 5, 15, 0), (1.6, 9, 1.6), os); m.caixa(b + 'b', (s * 5, 17.6, 0), (4.4, 6, 5), veu)
        for k in (-1, 0, 1): m.caixa(b + 'b', (s * 5 + k * .8, 8.4, 0), (.5, 5, .5), os, rot=(0, 0, k * 8))
    for k in range(8):  # saia em tiras que ondulam
        a = k * 45; r = math.radians(a); x, z = math.sin(r) * 3.4, math.cos(r) * 2.6; ant = 'corpo'
        for i in range(4):
            o = f'v{k}_{i}'; y = 21.5 - i * 5.4; m.osso(o, ant, (x, y, z), (0, 0, 0)); m.cubo(o, (x - 2.6 - i * .35, y - 5.8, z - .3), (5.2 + i * .7, 6, .6), (veu if i < 2 else ('pano', '8b95c8', '2b3060')), rot=(0, a, 0), piv=(x, y, z), chave=f'tira{i}'); ant = o
    m.osso('coroa', 'cabeca', (0, 41, 0))
    for k in range(7): a = math.radians(k / 7 * 360); m.caixa('coroa', (math.sin(a) * 5, 41.4, math.cos(a) * 5), (.8, 3.4, .8), gl, rot=(0, k / 7 * 360, 0), chave='cr')
    n = m.gravar(); an = {f'v{k}_{i}': {'rotation': [f'math.sin(query.life_time*110+{k*45-i*50})*{5+i*2}+query.modified_move_speed*12', 0, f'math.cos(query.life_time*90+{k*45-i*50})*{4+i*2}']} for k in range(8) for i in range(4)}
    an.update({'root': {'position': [0, '6+math.sin(query.life_time*90)*2', 0]}, 'coroa': {'rotation': [0, 'query.life_time*60', 0], 'position': [0, 'math.sin(query.life_time*120)*0.6', 0]}, 'br-1': {'rotation': ['math.sin(query.life_time*90)*8', 0, 0]}, 'br1': {'rotation': ['math.sin(query.life_time*90+60)*8', 0, 0]}, 'cabeca': {'rotation': [0, 0, 'math.sin(query.life_time*45)*7']}})
    anim('maldicoes', 'carpideira.vida', an); return n


def garganta():
    """Bocarra ambulante"""
    m = Modelo('garganta', dens=1.6, larg=512, limites=(4, 4, 1.5)); p = ('carne', '7b5aa6', '2b1840'); p2 = ('carne', 'b98be0', '54307c'); dn = ('osso', 'fff6e2', 'b89f74'); lg = ('carne', 'ff7f9f', '8c1f3f')
    m.osso('root'); m.osso('corpo', 'root', (0, 12, 4)); 
    for w, h, d in ((22, 12, 18), (18, 16, 16), (19, 11, 22)): m.caixa('corpo', (0, 13, 3), (w, h, d), p)
    m.caixa('corpo', (0, 11, -7.6), (16, 9, 3), ('carne', '8c1f3f', '2a0614'))
    m.osso('cima', 'corpo', (0, 19, 6), (-16, 0, 0)); 
    for w, h, d, y in ((23, 7, 21, 21), (19, 10, 18, 22.4), (14, 5, 13, 27)): m.caixa('cima', (0, y, 1), (w, h, d), p)
    for k in range(7): m.caixa('cima', (-9 + k * 3, 16.4 - (k % 2), -8.6), (2, 4.4 + (k % 2) * 1.6, 1.8), dn, chave=f'dt{k%2}')
    for x, y, t in ((-5.6, 28.6, 5), (5.4, 28, 4.2), (0, 30.4, 3.4), (-9, 25, 2.6), (9.4, 24.6, 2.8)):
        m.caixa('cima', (x, y, -4), (t, t, t), ('liso', 'fffbe8', 'd2c79c')); m.caixa('cima', (x, y, -4 - t / 2 - .1), (t * .45, t * .7, .3), ('brilho', 'ffb347', 'e0402a'))
    m.osso('baixo', 'corpo', (0, 9, 6)); m.caixa('baixo', (0, 7, 0), (22, 5, 20), p2)
    for k in range(8): m.caixa('baixo', (-9.4 + k * 2.7, 11, -8.8), (1.8, 3.4 + (k % 2) * 1.4, 1.6), dn, chave=f'db{k%2}')
    ant = 'baixo'
    for i in range(4): o = f'lin{i}'; m.osso(o, ant, (0, 10.4, -4 - i * 4.4)); m.caixa(o, (0, 10.4, -6.2 - i * 4.4), (7 - i * .9, 1.8, 5), lg); ant = o
    for i, (x, z) in enumerate(((9, -3), (-9, -3), (9, 9), (-9, 9))): o = f'pt{i}'; m.osso(o, 'root', (x, 8, z)); m.caixa(o, (x * 1.12, 5, z), (6, 9, 7), p); m.caixa(o, (x * 1.12, 1.2, z - 2), (7.4, 2.4, 9), p2)
    n = m.gravar(); d = 'query.modified_distance_moved*70'
    an = {f'lin{i}': {'rotation': [f'math.sin(query.life_time*150-{i*50})*9', f'math.cos(query.life_time*100-{i*50})*9', 0]} for i in range(4)}
    an.update({'cima': {'rotation': ['-8+math.sin(query.life_time*75)*8', 0, 0]}, 'corpo': {'scale': [1, '1+math.sin(query.life_time*75)*0.03', 1]}, **{f'pt{i}': {'rotation': [f'math.sin({d}+{(0,180,180,0)[i]})*30*math.min(1,query.modified_move_speed*3)', 0, 0]} for i in range(4)}})
    anim('maldicoes', 'garganta.vida', an); anim('maldicoes', 'garganta.morder', {'cima': q(r={0: [0, 0, 0], .2: [-40, 0, 0], .4: [18, 0, 0], .7: [0, 0, 0]}), 'corpo': q(p={0: [0, 0, 0], .2: [0, 2, 3], .4: [0, 0, -7], .7: [0, 0, 0]})}, loop=False, dur=.7); return n


def afogado():
    """Serpente abissal de lanternas"""
    m = Modelo('afogado', dens=1.5, larg=512, limites=(9, 5, 2)); e = ('escama', '1f7f8f', '072a3a'); b = ('escama', 'bfeee2', '3a8a86'); gl = ('brilho', 'd6fff2', '35e0c0'); nad = ('pano', '3fd0c0', '0f5a70')
    m.osso('root'); m.osso('corpo', 'root', (0, 14, -14)); ant = 'corpo'
    for i in range(10):
        t = 11 - abs(i - 2.5) * 1.05; z = -12 + i * 8.4; o = f's{i}'; m.osso(o, ant, (0, 14, z))
        m.caixa(o, (0, 14, z + 4.4), (t, t * .92, 9.6), e); m.caixa(o, (0, 14, z + 4.4), (t * .74, t * .74, 9.3), e, rot=(0, 0, 45)); m.caixa(o, (0, 14 - t * .42, z + 4.4), (t * .7, 1.6, 9), b)
        m.caixa(o, (0, 14 + t * .5 + 2, z + 4.4), (.6, 6 - i * .3, 8.6), nad)
        for s in (-1, 1):
            m.caixa(o, (s * t * .52, 14, z + 4.4), (.8, 1.8, 1.8), gl, rot=(45, 0, 0), chave='ln')
            if i in (1, 4): m.osso(f'nad{i}{s}', o, (s * t * .5, 13, z + 3)); m.caixa(f'nad{i}{s}', (s * (t * .5 + 6), 12, z + 6), (13, .7, 9), nad, rot=(0, s * -24, s * -16))
        ant = o
    m.osso('rabo', ant, (0, 14, 72)); m.caixa('rabo', (0, 16, 78), (.8, 16, 14), nad)
    m.osso('cabeca', 'corpo', (0, 14, -13)); m.caixa('cabeca', (0, 16, -19), (12, 8.6, 13), e); m.caixa('cabeca', (0, 16.6, -18), (14, 6, 10), e)
    m.osso('queixo', 'cabeca', (0, 12, -13), (16, 0, 0)); m.caixa('queixo', (0, 10.6, -20), (11, 3, 14), b)
    for k in range(6):
        m.caixa('queixo', (-4.6 + k * 1.84, 13.4, -26), (.7, 4.4 - (k % 2), .7), ('osso', 'eaffff', '7fb5b5')); m.caixa('cabeca', (-4.8 + k * 1.92, 10.8, -25), (.7, 3.6 + (k % 2), .7), ('osso', 'eaffff', '7fb5b5'))
    for s in (-1, 1): m.caixa('cabeca', (s * 6.6, 18, -21), (1.4, 3, 3), ('brilho', 'fff2a8', 'ff9a3b')); m.caixa('cabeca', (s * 7.4, 14, -14), (1, 9, 7), nad, rot=(0, s * 34, s * 20))
    m.osso('isca0', 'cabeca', (0, 20, -18), (-30, 0, 0)); m.cubo('isca0', (-.5, 20, -18.5), (1, 12, 1), e); m.osso('isca1', 'isca0', (0, 32, -18), (76, 0, 0)); m.cubo('isca1', (-.4, 32, -18.4), (.8, 9, .8), e)
    m.caixa('isca1', (0, 43, -18), (5, 5, 5), gl, rot=(45, 0, 45)); m.caixa('isca1', (0, 43, -18), (4, 4, 4), gl)
    n = m.gravar(); an = {f's{i}': {'rotation': [f'math.cos(query.life_time*70-{i*36})*3', f'math.sin(query.life_time*110-{i*36})*{8+i*.4}', 0]} for i in range(10)}
    an.update({'queixo': {'rotation': ['math.sin(query.life_time*80)*8', 0, 0]}, 'isca1': {'rotation': ['math.sin(query.life_time*90)*10', 0, 'math.cos(query.life_time*70)*12']}, 'root': {'position': [0, 'math.sin(query.life_time*60)*3', 0]}, 'rabo': {'rotation': [0, 'math.sin(query.life_time*110-360)*22', 0]}})
    for i in (1, 4):
        for s in (-1, 1): an[f'nad{i}{s}'] = {'rotation': [0, 0, f'math.sin(query.life_time*120-{i*30})*{s*16}']}
    anim('maldicoes', 'afogado.vida', an); return n


def rainha():
    """Rainha Oca - classe Z: corpo de porcelana rachada, saia de raízes e lua partida"""
    m = Modelo('rainha', dens=1.4, larg=512, limites=(9, 9, 4)); por = ('osso', 'f7f3ec', '8f86a0'); neg = ('liso', '241a35', '0b0714'); ou = ('metal', 'ffd980', '8a5a1c'); gl = ('brilho', 'f3c4ff', 'a53df0'); r = ('madeira', '4a3460', '150d22')
    m.osso('root'); m.osso('corpo', 'root', (0, 52, 0))
    m.caixa('corpo', (0, 60, 0), (13, 13, 8.4), por); m.caixa('corpo', (0, 52.5, 0), (8.6, 6, 6.4), neg); m.caixa('corpo', (0, 65.4, 0), (18, 3.6, 8), por); m.caixa('corpo', (0, 60, -4), (5, 8, 1.4), neg); m.osso('nucleo', 'corpo', (0, 60, -5)); m.caixa('nucleo', (0, 60, -4.9), (3.4, 3.4, 1.4), gl, rot=(0, 0, 45))
    for k in range(4): m.caixa('corpo', (0, 56 + k * 2.6, -4.5), (9 - k * .6, .7, .7), ou)
    m.osso('cabeca', 'corpo', (0, 68, 0)); m.caixa('cabeca', (0, 74.4, 0), (9, 11, 8.6), por); m.caixa('cabeca', (2.4, 74, -4.4), (4.4, 6.4, .6), neg); m.caixa('cabeca', (2.4, 75, -4.8), (1.6, 1.6, .5), gl, rot=(0, 0, 45)); m.caixa('cabeca', (-2.2, 74.6, -4.5), (2.6, .7, .4), neg); m.caixa('cabeca', (0, 70.6, -4.5), (2.4, .5, .4), ('liso', '7a1f45', '3a0a20'))
    for s in (-1, 1):
        for i in range(5): m.caixa('cabeca', (s * (4.6 + i * 2.7), 80 + i * 3.6 + (i > 2) * 1.4, 0), (2.4 - i * .3, 6, 2.4 - i * .3), r, rot=(0, 0, -s * (44 - i * 9)))
        for i in range(3): m.caixa('cabeca', (s * (8 + i * 3.6), 87 + i * 3.4, 0), (1, 7, 1), r, rot=(0, 0, s * 18))
        m.caixa('cabeca', (s * 5, 68, 2), (2.4, 18, 5), neg)
        for par, y0 in ((0, 65), (1, 60)):
            o = f'b{par}{s}'; m.osso(o, 'corpo', (s * 9, y0, 0), (-10 - par * 30, 0, s * (16 + par * 26))); m.caixa(o, (s * 10, y0 - 8, 0), (4, 17, 4), por); m.caixa(o, (s * 10, y0 - 16.6, 0), (5, 1.6, 5), ou); m.osso(o + 'a', o, (s * 10, y0 - 17, 0), (-30, 0, 0)); m.caixa(o + 'a', (s * 10, y0 - 25, 0), (3.2, 16, 3.2), por)
            for k in (-1, 0, 1): m.caixa(o + 'a', (s * 10 + k * 1.4, y0 - 36, -.4), (.9, 8, .9), neg, rot=(k * 4, 0, k * 9))
    m.osso('lua', 'corpo', (0, 72, 9))
    for k in range(13):
        a = math.radians(k / 13 * 300 + 30); m.caixa('lua', (math.sin(a) * 24, 72 + math.cos(a) * 24, 9), (12.4, 3 + 2 * math.sin(k * .5), 1.8), ou, rot=(0, 0, math.degrees(a)), chave=f'lua{k%3}')
        if k % 2: m.caixa('lua', (math.sin(a) * 28, 72 + math.cos(a) * 28, 9), (1.6, 5, 1.6), gl, rot=(0, 0, math.degrees(a)), chave='lg')
    for k in range(12):
        a = k * 30; ra = math.radians(a); x, z = math.sin(ra) * 4, math.cos(ra) * 3.4; ant = 'corpo'
        for i in range(5):
            o = f'r{k}_{i}'; y = 50 - i * 10; m.osso(o, ant, (x, y, z), ((-math.cos(ra) * 16, 0, math.sin(ra) * 16) if i == 0 else (math.cos(ra) * (-6 if i < 3 else 10), 0, math.sin(ra) * (6 if i < 3 else -10))))
            m.cubo(o, (x - (2.4 - i * .35), y - 10.6, z - (2.4 - i * .35)), (4.8 - i * .7, 11, 4.8 - i * .7), r if k % 3 else neg, chave=f'rz{i}{k%3==0}'); ant = o
    n = m.gravar(); an = {f'r{k}_{i}': {'rotation': [f'math.sin(query.life_time*70+{k*30-i*40})*{2+i*1.4:.1f}', 0, f'math.cos(query.life_time*60+{k*30-i*40})*{2+i*1.4:.1f}']} for k in range(12) for i in range(5)}
    an.update({'root': {'position': [0, '8+math.sin(query.life_time*50)*3', 0]}, 'lua': {'rotation': [0, 0, 'query.life_time*14']}, 'nucleo': {'scale': ['1.1+math.sin(query.life_time*160)*0.25'] * 3}, 'cabeca': {'rotation': ['math.sin(query.life_time*50)*3', 'math.sin(query.life_time*31)*8', 'math.sin(query.life_time*27)*5']}})
    for s in (-1, 1):
        for p in (0, 1): an[f'b{p}{s}'] = {'rotation': [f'math.sin(query.life_time*60+{p*70})*7', 0, f'math.cos(query.life_time*50+{p*50})*{s*5}']}
    anim('maldicoes', 'rainha.vida', an)
    anim('maldicoes', 'rainha.conjurar', {**{f'b{p}{s}': q(r={0: [0, 0, 0], .5: [-90 - p * 20, 0, s * 40], 1.2: [-86 - p * 20, 0, s * 46], 1.8: [0, 0, 0]}) for p in (0, 1) for s in (-1, 1)}, 'lua': q(s={0: [1, 1, 1], .6: [1.3, 1.3, 1], 1.2: [1.25, 1.25, 1], 1.8: [1, 1, 1]})}, loop=False, dur=1.8); return n


def lobo():
    """Lobo de papel e luz do Lanterneiro"""
    m = Modelo('lobo', dens=2.5, larg=256, limites=(3, 2.5, 1)); p = ('pano', 'fff1cf', 'd99a4a'); vm = ('madeira', '8f2f2a', '3c100f'); gl = ('brilho', 'fff0a8', 'ff9a2f'); m.osso('root'); m.osso('corpo', 'root', (0, 13, 0))
    for z in (-6, -1, 4): 
        m.caixa('corpo', (0, 13.5, z), (8.4 - abs(z) * .15, 8.4, 4.4), p); m.caixa('corpo', (0, 13.5, z), (6.2, 6.2, 4.3), p, rot=(0, 0, 45)); m.caixa('corpo', (0, 13.5, z + 2.5), (9, 9, .7), vm)
    m.osso('cabeca', 'corpo', (0, 16, -8)); m.caixa('cabeca', (0, 17.6, -11), (7, 6.4, 6), p); m.caixa('cabeca', (0, 16.2, -15.6), (3.6, 3, 4.4), p); m.caixa('cabeca', (0, 17.4, -17.8), (1.6, 1.2, .8), vm)
    for s in (-1, 1): m.caixa('cabeca', (s * 2, 18.6, -14.1), (1.6, .9, .4), gl, rot=(0, 0, -s * 18)); m.caixa('cabeca', (s * 2.6, 22, -10), (2.2, 4, 1.2), p, rot=(0, 0, -s * 14)); m.caixa('cabeca', (s * 2.6, 22, -10.7), (1.1, 2.6, .3), gl, rot=(0, 0, -s * 14))
    for i, (x, z) in enumerate(((2.8, -6), (-2.8, -6), (2.8, 5), (-2.8, 5))): m.osso(f'p{i}', 'root', (x, 10, z)); m.caixa(f'p{i}', (x, 5, z), (2.6, 10, 2.8), p); m.caixa(f'p{i}', (x, 1, z - .6), (3.2, 2, 4), vm)
    for i in range(4): m.osso(f'r{i}', 'corpo' if i == 0 else f'r{i-1}', (0, 15, 6.6 + i * 4), (34 if i == 0 else 6, 0, 0)); m.caixa(f'r{i}', (0, 15, 8.6 + i * 4), (3 + i * .5, 3 + i * .5, 4.4), p if i < 3 else gl)
    n = m.gravar(); d = 'query.modified_distance_moved*75'; anim('maldicoes', 'lobo.vida', {**{f'p{i}': {'rotation': [f'math.sin({d}+{(0,180,150,330)[i]})*42*math.min(1,query.modified_move_speed*2)', 0, 0]} for i in range(4)}, **{f'r{i}': {'rotation': ['math.sin(query.life_time*120)*4', f'math.sin(query.life_time*200-{i*40})*12', 0]} for i in range(4)}, 'corpo': {'scale': ['1+math.sin(query.life_time*90)*0.03'] * 3}, 'cabeca': {'rotation': ['math.sin(query.life_time*70)*4', 0, 0]}}); return n


TODAS = [raposa, colosso, pinguelo, larva, fiapo, carpideira, garganta, afogado, rainha, lobo]

if __name__ == '__main__':
    from base import gravar_anims
    [print(f.__name__, f()) for f in TODAS]; gravar_anims()
