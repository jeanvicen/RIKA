"""KUROKAMI - geometrias, animacoes e entidades de efeito (16 px = 1 bloco; frente do modelo = -Z)."""
import json, math, os
import numpy as np
from texturas import VARIA

NS = 'kurokami'
P = lambda n: f"q.property('{NS}:{n}')"


def r3(v):
    return [round(float(a), 3) for a in v]


class Geo:
    def __init__(s, id, tw, th, larg=8, alt=8, off=(0, 2, 0)):
        s.id, s.tw, s.th, s.b, s.vis = id, tw, th, [], (larg, alt, list(off))

    def osso(s, nome, pai=None, pivo=(0, 0, 0), rot=None, binding=None):
        o = {'name': nome, 'pivot': r3(pivo)}
        if pai:
            o['parent'] = pai
        if rot is not None:
            o['rotation'] = r3(rot)
        if binding:
            o['binding'] = binding
        o['cubes'] = []
        s.b.append(o)
        return Osso(o)

    def json(s):
        for o in s.b:
            if not o.get('cubes'):
                o.pop('cubes', None)
        return {'description': {'identifier': s.id, 'texture_width': s.tw, 'texture_height': s.th,
                                'visible_bounds_width': s.vis[0], 'visible_bounds_height': s.vis[1], 'visible_bounds_offset': s.vis[2]}, 'bones': s.b}


class Osso:
    def __init__(s, o):
        s.o = o

    def cubo(s, orig, tam, uv, pivo=None, rot=None):
        """uv: (u,v,w,h) para todas as faces, ou dict face->(u,v,w,h)."""
        if not isinstance(uv, dict):
            uv = {f: uv for f in ('north', 'south', 'east', 'west', 'up', 'down')}
        c = {'origin': r3(orig), 'size': r3(tam), 'uv': {f: {'uv': r3(q[:2]), 'uv_size': r3(q[2:])} for f, q in uv.items()}}
        if rot is not None:
            c['pivot'], c['rotation'] = r3(pivo if pivo is not None else [orig[i] + tam[i] / 2 for i in range(3)]), r3(rot)
        s.o['cubes'].append(c)
        return s

    def caixa(s, orig, tam, u, v):
        s.o['cubes'].append({'origin': r3(orig), 'size': r3(tam), 'uv': [u, v]})
        return s

    def plano(s, w, h, uv, centro=(0, 0, 0), rot=None, pivo=None):
        """Plano vertical virado para -Z (norte), visivel dos dois lados."""
        x, y, z = centro
        return s.cubo((x - w / 2, y - h / 2, z), (w, h, 0), {'north': uv, 'south': uv}, pivo or centro, rot)

    def chao(s, w, uv, y=0, rot=0):
        return s.plano(w, w, uv, (0, y, 0), (-90, 0, 0))

    def segmento(s, a, b, esp, uv):
        """Barra fina de a ate b (coordenadas do arquivo)."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        L = np.linalg.norm(d)
        m = (a + b) / 2
        yaw = math.degrees(math.atan2(-d[0], -d[2]))
        pit = math.degrees(-math.asin(max(-1, min(1, d[1] / L))))
        return s.cubo((m[0] - esp / 2, m[1] - esp / 2, m[2] - L / 2), (esp, esp, L), uv, m, (pit, yaw, 0))


def direcao(yaw, pit):
    y, p = math.radians(yaw), math.radians(pit)
    return np.array([-math.sin(y) * math.cos(p), -math.sin(p), -math.cos(y) * math.cos(p)])


def base(g, extra=True):
    """Esqueleto comum: raiz (yaw) > desl (posicao) > eixo (pitch/escala) > giro (roll)."""
    g.osso('raiz'); g.osso('desl', 'raiz'); g.osso('eixo', 'desl'); return g.osso('giro', 'eixo')


def esfera(g, pai, pref, R, nlon, nlat, uvf, centro=(0, 0, 0), lat0=-90, lat1=90, ossos=False, folga=1.02):
    c = np.array(centro, float)
    passo = (lat1 - lat0) / nlat
    alvo = None if ossos else g.osso(pref, pai, centro)
    info = []
    for j in range(nlat):
        lat = lat0 + passo * (j + .5)
        borda = min(abs(lat - passo / 2), abs(lat + passo / 2)) if abs(lat) > passo / 2 else 0
        h = 2 * R * math.tan(math.radians(passo / 2)) * folga
        w = 2 * R * math.tan(math.pi / nlon) * math.cos(math.radians(borda)) * folga
        for i in range(nlon):
            yaw = i * 360 / nlon + (180 / nlon if j % 2 else 0)
            d = direcao(yaw, -lat)
            m = c + d * R
            uv = uvf(i, j)
            q = {'north': uv, 'south': uv}
            if ossos:
                n = f'{pref}_{j}_{i}'
                g.osso(n, pai, m, (-lat, yaw, 0)).cubo((m[0] - w / 2, m[1] - h / 2, m[2]), (w, h, 0), q)
                info.append((n, d, i, j))
            else:
                alvo.cubo((m[0] - w / 2, m[1] - h / 2, m[2]), (w, h, 0), q, m, (-lat, yaw, 0))
    return info


def anel_seg(o, R, n, larg, prof, uv, z=0, alt=None, fase=0):
    """Anel de blocos no plano XY."""
    L = 2 * R * math.tan(math.pi / n) * 1.04
    for i in range(n):
        a = 360 * i / n + fase
        x, y = math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R
        o.cubo((x - L / 2, y - larg / 2, z - prof / 2), (L, larg, prof), uv(i) if callable(uv) else uv, (x, y, z), (0, 0, 90 - a))


GEOS, ANIMS, ENTS, RCS = {}, {}, {}, {}

RAIZ = {'raiz': {'rotation': [0, f"{P('yaw')} - q.body_y_rotation", 0]},
        'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': 'v.k'},
        'giro': {'rotation': [0, 0, P('roll')]}}


def entidade(nome, camadas, anim, entra=.4, sai=.4, pre=(), larg=40, alt=40, off=(0, 4, 0), cor=True):
    """camadas: lista de (Geo, textura, tipo, opcoes). tipo: solido | brilho | fantasma."""
    geo, tex, rcs, mats = {}, {}, [], {}
    for i, (g, t, tipo, *op) in enumerate(camadas):
        op = op[0] if op else {}
        g.vis = (larg, alt, list(off))
        GEOS.setdefault(nome, []).append(g.json())
        geo[f'g{i}'], tex[f't{i}'] = g.id, f'textures/entity/{NS}/{t}'
        rc = {'geometry': f'Geometry.g{i}', 'textures': [f'Texture.t{i}'], 'ignore_lighting': True}
        if t in VARIA and cor:
            for c in VARIA[t]:
                tex[f't{i}_{c}'] = f'textures/entity/{NS}/{t}_c{c}'
            rc['arrays'] = {'textures': {'Array.cor': [f'Texture.t{i}_{c}' if c in VARIA[t] else f'Texture.t{i}' for c in range(9)]}}
            rc['textures'] = [f"Array.cor[{P('cor')}]"]
        if tipo == 'normal':
            mats['normal'] = 'entity_alphatest'
            del rc['ignore_lighting']
        elif tipo == 'solido':
            mats['solido'] = 'entity_alphatest'
        elif tipo == 'brilho':
            mats['brilho'] = 'charged_creeper'
            rc['overlay_color'] = {'r': 1.0, 'g': 1.0, 'b': 1.0, 'a': 1.0}
            rc['uv_anim'] = {'offset': op.get('uv', [0.0, 0.0]), 'scale': [1.0, 1.0]}
        else:
            mats['fantasma'] = 'warden_bioluminescent_layer'
            rc['color'] = {'r': 1.0, 'g': 1.0, 'b': 1.0, 'a': op['alfa']}
        rc['materials'] = [{'*': f'Material.{tipo}'}]
        k = f'controller.render.{NS}.{nome}_{i}'
        RCS[k] = rc
        rcs.append(k)
    ossos = {}
    for d in (RAIZ, anim):
        for k, v in d.items():
            ossos.setdefault(k, {}).update(v)
    ANIMS[f'animation.{NS}.{nome}'] = {'loop': True, 'bones': ossos}
    ENTS[nome] = {'format_version': '1.10.0', 'minecraft:client_entity': {'description': {
        'identifier': f'{NS}:{nome}', 'materials': mats, 'textures': tex, 'geometry': geo,
        'scripts': {'initialize': ['v.ff = 0.0;'], 'pre_animation': [
            'v.t = q.life_time;', f"v.dur = {P('dur')};",
            f"v.ff = {P('fechar')} ? v.ff + q.delta_time : 0.0;",
            f'v.ab = 1.0 - math.pow(1.0 - math.clamp(v.t / {entra}, 0.0, 1.0), 3.0);',
            f'v.fe = math.min(math.clamp((v.dur - v.t) / {sai}, 0.0, 1.0), math.clamp(1.0 - v.ff / {sai}, 0.0, 1.0));',
            f"v.k = v.ab * v.fe * {P('escala')};", *pre], 'animate': ['vida']},
        'animations': {'vida': f'animation.{NS}.{nome}'}, 'render_controllers': rcs}}}


def G(nome, tw=64, th=64):
    return Geo(f'geometry.{NS}.{nome}', tw, th)


# voo em linha reta: `dist` blocos na direcao yaw/pitch durante a vida do efeito
FV = 'math.clamp(v.t / v.dur, 0.0, 1.0)'
VOO = {'position': [0, f"-{P('dist')} * 16.0 * math.sin({P('pitch')}) * {FV}", f"-{P('dist')} * 16.0 * math.cos({P('pitch')}) * {FV}"]}
SOL = (50, 2, 12, 12)            # energia solida (atlas lamina)


# ---------------------------------------------------------------- FENDA
def fenda():
    r = np.random.default_rng(1)
    g = G('fenda', 64, 128); o = base(g)
    o.plano(80, 160, (0, 0, 64, 128))
    for k, a in ((.86, 24), (.86, -24)):
        o.plano(80 * k, 160 * k, (0, 0, 64, 128), (0, 0, 0), (0, a, 0))
    b = G('fenda_brilho', 64, 128); q = base(b)
    q.plano(190, 240, (0, 0, 64, 128)); q.plano(150, 220, (0, 0, 64, 128), rot=(0, 50, 0)); q.plano(150, 220, (0, 0, 64, 128), rot=(0, -50, 0))
    c = G('fenda_cacos', 32, 32); base(c)
    an = {'giro': {'rotation': [0, 0, P('roll')]}, 'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': ["v.k * math.min(1.0, v.ab * v.ab * 1.15)", 'v.k', 'v.k']}}
    for i in range(12):
        y = r.uniform(-70, 70)
        s = r.choice([-1, 1])
        x = s * (30 * math.cos(y / 80 * 1.4) + r.uniform(4, 22))
        z = r.uniform(-16, 16)
        t = r.uniform(3, 8)
        n = f'caco{i}'
        c.osso(n, 'giro', (x, y, z), r.uniform(-40, 40, 3)).cubo((x - t / 2, y - t * .7, z - t * .3), (t, t * 1.4, t * .6), (0, 16, 16, 16) if i % 3 else (16, 16, 16, 16))
        f = r.uniform(0, 360)
        an[n] = {'position': [f'math.sin(v.t * 90.0 + {f:.0f}) * 3.0', f'math.cos(v.t * 70.0 + {f:.0f}) * 6.0', 0], 'rotation': [f'v.t * {r.uniform(20, 70):.0f}', f'v.t * {r.uniform(20, 70):.0f}', 0]}
    entidade('fenda', [(g, 'fenda', 'solido'), (c, 'blocos', 'normal'), (b, 'fenda_brilho', 'brilho')], an, .55, .45, larg=90, alt=90)


# ---------------------------------------------------------------- PORTAL
def portal():
    g = G('portal', 128, 128); base(g)
    g.osso('d0', 'giro').plano(80, 80, (0, 0, 64, 64), (0, 0, 0))
    g.osso('d1', 'giro').plano(62, 62, (64, 0, 64, 64), (0, 0, 9))
    g.osso('d2', 'giro').plano(46, 46, (0, 64, 64, 64), (0, 0, 19))
    g.osso('d3', 'giro').plano(78, 78, (0, 64, 64, 64), (0, 0, 21))
    a = g.osso('anel', 'giro')
    anel_seg(a, 42, 20, 7, 10, lambda i: {'north': (96, 64, 32, 16), 'south': (96, 80, 32, 16), 'up': (64, 80, 16, 16), 'down': (64, 80, 16, 16), 'east': (64, 80, 16, 16), 'west': (64, 80, 16, 16)})
    e = g.osso('anel2', 'giro')
    anel_seg(e, 50, 10, 2.5, 3, (82, 66, 12, 12), z=-3)
    for i in range(5):      # presas ao redor do anel
        an = 72 * i + 90
        x, y = math.cos(math.radians(an)) * 54, math.sin(math.radians(an)) * 54
        a.cubo((x - 3, y - 9, -3), (6, 18, 6), (64, 80, 16, 16), (x, y, 0), (0, 0, 90 - an))
        a.cubo((x - 1.2, y - 5, -4), (2.4, 10, 8), (82, 66, 12, 12), (x, y, 0), (0, 0, 90 - an))
    b = G('portal_selo', 256, 256); base(b)
    b.osso('selo', 'giro').plano(150, 150, (0, 0, 256, 256), (0, 0, 4))
    h = G('portal_halo'); base(h).plano(150, 150, (0, 0, 64, 64), (0, 0, -1)).plano(150, 150, (0, 0, 64, 64), (0, 0, 24))
    entidade('portal', [(g, 'portal', 'solido'), (b, 'circulo_0', 'brilho'), (h, 'halo', 'brilho')], {
        'd0': {'rotation': [0, 0, 'v.t * -170.0']}, 'd1': {'rotation': [0, 0, 'v.t * -250.0']}, 'd2': {'rotation': [0, 0, 'v.t * -340.0']}, 'd3': {'rotation': [0, 0, 'v.t * 90.0']},
        'anel': {'rotation': [0, 0, 'v.t * 24.0']}, 'anel2': {'rotation': [0, 0, 'v.t * -60.0'], 'scale': '1.0 + math.sin(v.t * 200.0) * 0.05'},
        'selo': {'rotation': [0, 0, 'v.t * -35.0'], 'scale': 'math.clamp(v.t * 1.6 - 0.3, 0.0, 1.0)'}}, .5, .4, larg=60, alt=60)


# ---------------------------------------------------------------- LAMINA
def lamina_geo(nome, brilho=False, pai=None):
    """Espada gigante. Ponta em y=0, cabo para cima."""
    oy = 0
    g = G(nome, 64, 128 if brilho else 64); o = base(g)
    if pai:
        o = g.osso('corpo', 'giro', rot=pai)
    if brilho:
        for a in (0, 60, 120):
            o.plano(56, 190, (0, 0, 64, 128), (0, 62 + oy, 0), (0, a, 0))
        return g
    for i in range(14):
        y0, y1 = (0, 5, 10, 16, 23, 32, 41, 50, 59, 68, 77, 86, 95, 104)[i], (5, 10, 16, 23, 32, 41, 50, 59, 68, 77, 86, 95, 104, 113)[i]
        w = (4, 8, 11, 13.5)[i] if i < 4 else 15
        c = ((113 - y0) / 113) ** 2 * -7                     # curvatura de katana
        x0 = -7.5 + c
        v0 = 64 - (y1 / 113 * 64)
        f = (0, v0, 16 * w / 15, (y1 - y0) / 113 * 64)
        o.cubo((x0, y0 + oy, -1.5), (w, y1 - y0, 3), {'north': (f[2], f[1], -f[2], f[3]), 'south': f, 'east': (50, 2, 4, 8), 'west': (50, 2, 4, 8), 'up': (4, 4, 8, 3), 'down': (50, 2, 8, 3)})
        o.cubo((x0 - 1.4, y0 + oy, -.5), (1.6, y1 - y0, 1), SOL)
    o.cubo((-17, 113 + oy, -6), (34, 5, 12), (32, 0, 16, 16)).cubo((-13, 118 + oy, -4), (26, 3, 8), SOL)
    for s in (-1, 1):
        o.cubo((s * 17 - (4 if s < 0 else 0), 107 + oy, -3), (4, 14, 6), (32, 0, 16, 16), None, (0, 0, s * 18))
    o.plano(17, 17, (32, 32, 32, 32), (0, 113 + oy, -7)).plano(17, 17, (32, 32, 32, 32), (0, 113 + oy, 7))
    o.cubo((-3, 121 + oy, -3), (6, 27, 6), (32, 0, 16, 16))
    for i in range(4):
        o.cubo((-3.5, 124 + i * 6 + oy, -3.5), (7, 2, 7), SOL)
    o.cubo((-4.5, 147 + oy, -4.5), (9, 5, 9), (32, 0, 16, 16))
    return g


# ---------------------------------------------------------------- ONDA
def onda():
    g = G('onda', 128, 64); o = base(g)
    for z, k in ((0, 1), (2.5, .9), (-2.5, .9)):
        o.plano(128 * k, 64 * k, (0, 0, 128, 64), (0, z, 0), (90, 0, 0))
    c = G('onda_fio'); f = base(c)
    pts = [(64 * X, 0, -(64 * (1 - (.06 + .86 * X * X)) - 32)) for X in np.linspace(-.97, .97, 13)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f.segmento(a, b, 2.2 + 3.4 * math.sin(math.pi * (i + .5) / 12), SOL)
    r = np.random.default_rng(7)
    an = {'desl': VOO,
          'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': [f"{P('escala')} * v.ab * (0.35 + 0.65 * v.fe)", f"{P('escala')} * v.fe", f"{P('escala')} * v.fe"]}}
    for i in range(8):
        x, z, t = r.uniform(-50, 50), r.uniform(6, 44), r.uniform(2, 5)
        c.osso(f'est{i}', 'giro', (x, 0, z), r.uniform(-60, 60, 3)).cubo((x - t / 2, -t / 2, z - t), (t, t, t * 2), SOL if i % 2 else (4, 0, 8, 16))
        an[f'est{i}'] = {'position': [f'math.sin(v.t * 400.0 + {i * 47}) * 8.0', f'math.cos(v.t * 500.0 + {i * 61}) * 8.0', f'math.mod(v.t * 90.0 + {i * 9}, 40.0)']}
    b = G('onda_brilho', 128, 64); q = base(b)
    q.plano(168, 100, (0, 0, 128, 64), (0, 0, -4), (90, 0, 0)); q.plano(150, 84, (0, 0, 128, 64), (0, 6, 0), (90, 0, 0)); q.plano(150, 84, (0, 0, 128, 64), (0, -6, 0), (90, 0, 0))
    entidade('onda', [(g, 'onda', 'solido'), (c, 'lamina', 'solido'), (b, 'onda_brilho', 'brilho')], an, .18, .22, larg=160, alt=80)


# ---------------------------------------------------------------- NUCLEO
def nucleo(nome='nucleo', tex='nucleo', disco='disco'):
    """nucleo = buraco escuro; orbe = esfera de energia clara. Com `dist` voa como projetil."""
    g = G(nome); base(g)
    esfera(g, 'giro', 'bola', 16, 12, 6, lambda i, j: (i % 4 * 16, j % 4 * 16, 16, 16))
    d = G(nome + '_disco', 128, 128); base(d)
    d.osso('disco', 'giro', rot=(14, 0, 10)).plano(110, 110, (0, 0, 128, 128), rot=(-90, 0, 0)).plano(96, 96, (0, 0, 128, 128), (0, 1.5, 0), (-90, 0, 0))
    d.osso('orb1', 'giro').plano(66, 66, (0, 0, 128, 128)); d.osso('orb2', 'giro').plano(72, 72, (0, 0, 128, 128), rot=(0, 90, 0))
    h = G(nome + '_halo'); o = base(h)
    for a in (0, 60, 120):
        o.plano(74, 74, (0, 0, 64, 64), rot=(0, a, 0))
    o.plano(74, 74, (0, 0, 64, 64), rot=(90, 0, 0))
    entidade(nome, [(g, tex, 'solido'), (d, disco, 'brilho'), (h, 'halo', 'brilho')], {'desl': VOO,
        'bola': {'rotation': [0, 'v.t * 140.0', 'v.t * 60.0'], 'scale': '1.0 + math.sin(v.t * 520.0) * 0.06'},
        'disco': {'rotation': [0, 'v.t * 420.0', 0]}, 'orb1': {'rotation': ['v.t * 130.0', 'v.t * 210.0', 0]}, 'orb2': {'rotation': ['v.t * -170.0', 'v.t * 90.0', 0]},
        'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': 'v.k'}}, .3, .15, larg=180, alt=140)


def orbe():
    nucleo('orbe', 'plasma')


# ---------------------------------------------------------------- CUPULA (barreira + ceu cosmico)
def cupula():
    g = G('cupula', 256, 256); base(g)
    inf = esfera(g, 'giro', 'p', 160, 12, 5, lambda i, j: ((i * 64) % 256, (j * 64) % 256, 64, 64), lat0=-9, lat1=90, ossos=True, folga=1.03)
    r = np.random.default_rng(12)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}, 'giro': {'rotation': [0, 'v.t * 1.2', 0]}}
    pre = [f'v.a{j} = math.clamp(v.t * 1.9 - {j * .27:.2f}, 0.0, 1.0); v.a{j} = 1.0 - math.pow(1.0 - v.a{j}, 3.0);' for j in range(5)]
    pre += [f'v.q{k} = math.clamp((math.max(v.t - v.dur + 1.5, v.ff) - {k * .13:.2f}) / 0.9, 0.0, 1.0); v.q{k} = v.q{k} * v.q{k};' for k in range(4)]
    for n, d, i, j in inf:
        k = int(r.integers(4))
        s = f'v.a{j} * (1.0 - v.q{k})'
        an[n] = {'scale': [s, s, 1], 'position': [f'{d[0] * 70:.1f} * v.q{k}', f'{d[1] * 70 + 20:.1f} * v.q{k}', f'{d[2] * 70:.1f} * v.q{k}'],
                 'rotation': [f'{r.uniform(-120, 120):.0f} * v.q{k}', 0, f'{r.uniform(-120, 120):.0f} * v.q{k}']}
    h = G('cupula_brilho', 256, 256); base(h)
    h.osso('selo', 'giro', (0, 146, 0)).plano(190, 190, (0, 0, 256, 256), (0, 146, 0), (90, 0, 0))
    an['selo'] = {'rotation': [0, 'v.t * 14.0', 0], 'scale': 'v.a4 * (1.0 - v.q1)'}
    entidade('cupula', [(g, 'ceu', 'solido'), (h, 'circulo_2', 'brilho')], an, 1, 1, pre, larg=260, alt=260, off=(0, 20, 0))


# ---------------------------------------------------------------- CIRCULO DIMENSIONAL
def circulo():
    g = G('circulo_chao', 256, 256); base(g); g.osso('chao', 'giro').chao(318, (0, 0, 256, 256), 1.2)
    cam = [(g, 'chao', 'solido')]
    an = {'chao': {'rotation': [0, 'v.t * -3.0', 0], 'scale': f"math.clamp(v.t * 1.3 - 0.9, 0.0, 1.0) * v.fe * ({P('var')} > 0.5 ? 0.0 : 1.0)"}}
    for i, (tam, y, vel, at) in enumerate(((316, 2.4, 9, 0), (236, 3.2, -14, .35), (112, 4, 22, .7))):
        b = G(f'circulo_{i}', 256, 256); base(b); b.osso(f'c{i}', 'giro').chao(tam, (0, 0, 256, 256), y)
        cam.append((b, f'circulo_{i}', 'brilho'))
        an[f'c{i}'] = {'rotation': [0, f'v.t * {vel}.0', 0], 'position': [0, f'math.sin(v.t * 80.0 + {i * 90}) * {i + 1}.0', 0], 'scale': f'(1.0 - math.pow(1.0 - math.clamp(v.t * 1.5 - {at}, 0.0, 1.0), 3.0))'}
    entidade('circulo', cam, an, .3, .5, larg=110, alt=30)


# ---------------------------------------------------------------- MIL CORTES
def milcortes():
    r = np.random.default_rng(55)
    an = {'orbita': {'rotation': [0, 'v.t * 260.0', 0]}, 'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}}
    cam = []
    for tx, k in (('onda', 1.0), ('onda_brilho', 1.25)):
        g = G('mil_' + tx, 128, 64); base(g); g.osso('orbita', 'giro', (0, 18, 0))
        q = np.random.default_rng(56)
        for i in range(18):
            n = f'c{i}'
            R = 18 + (i * 7 % 18) * 2.1
            o = g.osso(n, 'orbita', (0, 18, 0), (-58 + (i * 5 % 18) * 6.8, i * 137.5 % 360, q.uniform(-80, 80)))
            o.plano(100 * k, 50 * k, (0, 0, 128, 64), (0, 18, -R), (90, 0, 0))
        cam.append((g, tx, 'solido' if tx == 'onda' else 'brilho'))
    for i in range(18):
        f = (i * 11 % 18) / 36
        ph = f'math.mod(v.t + {f:.2f}, 0.5) * 2.0'
        an[f'c{i}'] = {'scale': [f'({ph} < 0.4 ? ({ph}) * 2.5 : 1.0) * v.fe', f'({ph} < 0.4 ? 1.0 : math.clamp(1.6 - ({ph}) * 1.6, 0.0, 1.0)) * v.fe', f'({ph} < 0.4 ? 1.0 : math.clamp(1.6 - ({ph}) * 1.6, 0.0, 1.0)) * v.fe'], 'rotation': [0, f'({ph}) * 70.0', 0]}
    entidade('milcortes', cam, an, .1, .25, larg=16, alt=16)


# ---------------------------------------------------------------- RAIO DIMENSIONAL (sai em -Z, comprimento = dist)
def raio():
    g = G('raio', 16, 64); base(g)
    an = {'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': ['v.k', 'v.k', f"{P('dist')} / 10.0"]}}
    r = np.random.default_rng(66)
    for v in range(3):
        o = g.osso(f'v{v}', 'giro')
        pts = [np.array([0, 0, 0.])] + [np.array([r.uniform(-9, 9), r.uniform(-9, 9), -160 * i / 9]) for i in range(1, 9)] + [np.array([0, 0, -160.])]
        for a, b in zip(pts, pts[1:]):
            o.segmento(a, b, 3.2, (0, 0, 16, 64))
        for _ in range(4):
            a = pts[int(r.integers(2, 8))]
            b = a + np.array([r.uniform(-26, 26), r.uniform(-26, 26), r.uniform(-30, -10)])
            o.segmento(a, b, 1.6, (0, 0, 16, 64))
        an[f'v{v}'] = {'scale': f'math.mod(math.floor(v.t * 16.0), 3.0) == {v}.0 ? 1.0 : 0.0'}
    h = G('raio_halo', 64, 128); q = base(h)
    for a in (0, 60, 120):
        q.plano(64, 230, (0, 0, 64, 128), (0, 0, -80), (90, 0, a))
    entidade('raio', [(g, 'raio', 'solido'), (h, 'fenda_brilho', 'brilho')], an, .06, .15, larg=120, alt=120)


# ---------------------------------------------------------------- EXPLOSAO COSMICA
def explosao():
    A = 'math.clamp(1.25 - v.p * 1.25, 0.0, 1.0)'
    pre = ['v.p = math.clamp(v.t / v.dur, 0.0, 1.0);', 'v.e = 1.0 - math.pow(1.0 - v.p, 3.0);']
    g = G('explosao'); base(g); esfera(g, 'giro', 'casca', 32, 12, 6, lambda i, j: (i % 4 * 16, j % 4 * 16, 16, 16))
    esfera(g, 'giro', 'casca2', 24, 10, 5, lambda i, j: (i % 2 * 32, j % 2 * 32, 32, 32))
    k = G('explosao_nucleo'); base(k); esfera(k, 'giro', 'caroco', 15, 10, 5, lambda i, j: (i % 4 * 16, j % 4 * 16, 16, 16))
    n = G('explosao_aneis'); base(n)
    n.osso('an0', 'giro').chao(64, (0, 0, 64, 64)); n.osso('an1', 'giro', rot=(24, 0, 12)).chao(64, (0, 0, 64, 64)); n.osso('an2', 'giro', rot=(-70, 40, 0)).chao(64, (0, 0, 64, 64))
    s = G('explosao_raios', 16, 64); base(s)
    r = np.random.default_rng(88)
    an = {}
    for i in range(16):
        y, p = r.uniform(0, 360), r.uniform(-70, 40)
        s.osso(f'r{i}', 'giro', rot=(p, y, 0)).cubo((-.7, -.7, -46), (1.4, 1.4, 40), (0, 0, 16, 64))
        an[f'r{i}'] = {'scale': [f'math.clamp(1.0 - v.p * {r.uniform(1.2, 2):.2f}, 0.0, 1.0)'] * 2 + [f'v.e * {r.uniform(.7, 1.5):.2f}']}
    an |= {'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}, 'casca': {'scale': 'v.e', 'rotation': [0, 'v.t * 50.0', 0]}, 'casca2': {'scale': 'v.e * 1.05', 'rotation': ['v.t * 40.0', 'v.t * -90.0', 0]},
           'caroco': {'scale': 'v.p < 0.18 ? v.p * 5.5 : math.clamp(1.0 - (v.p - 0.18) * 2.2, 0.0, 1.0)'},
           'an0': {'scale': 'v.e * 2.3'}, 'an1': {'scale': 'v.e * 1.7'}, 'an2': {'scale': 'v.e * 1.5'}}
    entidade('explosao', [(k, 'plasma', 'solido'), (s, 'raio', 'solido'), (g, 'energia_alfa', 'fantasma', {'alfa': A}), (n, 'anel_alfa', 'fantasma', {'alfa': A})], an, .05, .05, pre, larg=120, alt=120)


# ---------------------------------------------------------------- KATANA (attachable)
def katana():
    g = Geo(f'geometry.{NS}.katana', 64, 64, 6, 6, (0, 2, 0))
    k = g.osso('katana', None, (0, 24, 0), binding='q.item_slot_to_bone_name(c.item_slot)')
    CABO, MET, EN, CRI = (8, 0, 8, 20), (16, 0, 16, 16), (32, 0, 8, 8), (40, 0, 8, 8)
    k.cubo((-1, 15, -1.3), (2, 14, 2.6), {f: CABO for f in ('north', 'south', 'east', 'west')} | {'up': MET, 'down': MET})
    k.cubo((-1.3, 13.6, -1.6), (2.6, 1.6, 3.2), MET).cubo((-.7, 12.8, -.9), (1.4, .9, 1.8), CRI)
    # guarda em formato de olho: palpebra larga em Z com iris vertical
    k.cubo((-2.2, 29, -4.6), (4.4, 1.3, 9.2), MET).cubo((-1.4, 29.1, -6.2), (2.8, 1.1, 12.4), MET).cubo((-1.8, 29.35, -5.2), (3.6, .6, 10.4), EN)
    k.cubo((-1.25, 27.6, -2.6), (2.5, 5.2, 5.2), {f: (16, 16, 16, 16) for f in ('east', 'west')} | {f: MET for f in ('north', 'south', 'up', 'down')})
    # lamina curva em 12 segmentos inclinados (fio em -Z)
    CURVA = lambda y: ((y - 32) / 36) ** 2 * 3.4
    ys = np.linspace(32, 68, 13)
    for i in range(12):
        y0, y1 = ys[i], ys[i + 1]
        c, ang = (CURVA(y0) + CURVA(y1)) / 2, -math.degrees(math.atan2(CURVA(y1) - CURVA(y0), y1 - y0))
        w = 3.4 if i < 9 else (3.0, 2.3, 1.3)[i - 9]
        h = (y1 - y0) * 1.04
        v, dv = 40 - (i + 1) * 40 / 12, 40 / 12
        z, m = -1.7 + c + (3.4 - w), (0, (y0 + y1) / 2, c)
        k.cubo((-.4, m[1] - h / 2, z), (.8, h, w), {'west': (0, v, 6, dv), 'east': (6, v, -6, dv), 'north': (7, v, 1, dv), 'south': (6, v, 1, dv), 'up': (6, 0, 1, 3), 'down': (6, 0, 1, 3)}, m, (ang, 0, 0))
        k.cubo((-.16, m[1] - h / 2, z - .35), (.32, h, .45), (32, 0, 2, 5), m, (ang, 0, 0))
    r = np.random.default_rng(3)
    an = {}
    for i in range(6):      # cacos cosmicos orbitando a lamina
        y = 36 + i * 5.4
        a = i * 137.5
        x, z = math.cos(math.radians(a)) * 2.8, math.sin(math.radians(a)) * 3.6 + ((y - 32) / 36) ** 2 * 3.2
        t = r.uniform(.5, .95)
        g.osso(f'orb{i}', 'katana', (0, y, ((y - 32) / 36) ** 2 * 3.2))
        g.osso(f'caco{i}', f'orb{i}', (x, y, z), (20, 45, 30)).cubo((x - t / 2, y - t * .8, z - t / 2), (t, t * 1.6, t), CRI if i % 2 else EN)
        an[f'orb{i}'] = {'rotation': [0, f'q.life_time * {(-1) ** i * (60 + i * 13)}.0', 0], 'position': [0, f'math.sin(q.life_time * 90.0 + {i * 60}) * 1.2', 0]}
    GEOS['katana'] = [g.json()]
    carga = 'math.clamp(v.carga, 0.0, 1.0)'
    # poses calibradas pelo tridente vanilla (mesma ligacao rightItem, mao em y=24)
    ANIMS[f'animation.{NS}.katana.terceira'] = {'loop': True, 'bones': {'katana': {'position': [0, -3, -1.5], 'rotation': [72, 0, 0], 'scale': .74}, **an}}
    ANIMS[f'animation.{NS}.katana.primeira'] = {'loop': True, 'bones': {'katana': {'position': PRIM_POS, 'rotation': PRIM_ROT, 'scale': .8}, **an}}
    ANIMS[f'animation.{NS}.katana.carregar'] = {'loop': True, 'bones': {'katana': {
        'position': [f'math.sin(q.life_time * 1900.0) * 0.12 * {carga}', f'2.0 * {carga} + math.sin(q.life_time * 2300.0) * 0.12 * {carga}', 0], 'rotation': [0, 0, f'-14.0 * {carga}']},
        **{f'orb{i}': {'rotation': [0, f'q.life_time * 600.0 * {carga}', 0], 'scale': f'1.0 + 1.2 * {carga}'} for i in range(6)}}}
    RCS[f'controller.render.{NS}.katana'] = {'arrays': {'textures': {'Array.pulso': [f'Texture.k{i}' for i in range(4)]}}, 'geometry': 'Geometry.default',
                                             'materials': [{'*': 'Material.default'}], 'textures': ['Array.pulso[math.mod(math.floor(q.life_time * 7.0), 4.0)]']}
    return {'format_version': '1.10.0', 'minecraft:attachable': {'description': {
        'identifier': f'{NS}:katana', 'materials': {'default': 'entity_emissive_alpha', 'enchanted': 'entity_emissive_alpha'},
        'textures': {'default': f'textures/entity/{NS}/katana_0', **{f'k{i}': f'textures/entity/{NS}/katana_{i}' for i in range(4)}},
        'geometry': {'default': f'geometry.{NS}.katana'},
        'animations': {'primeira': f'animation.{NS}.katana.primeira', 'terceira': f'animation.{NS}.katana.terceira', 'carregar': f'animation.{NS}.katana.carregar'},
        'scripts': {'pre_animation': ['v.carga = q.main_hand_item_use_duration > 0.0 ? math.clamp((q.main_hand_item_max_duration - q.main_hand_item_use_duration) / 30.0, 0.0, 1.0) : 0.0;'],
                    'animate': [{'primeira': 'c.is_first_person'}, {'terceira': '!c.is_first_person'}, 'carregar']},
        'render_controllers': [f'controller.render.{NS}.katana']}}}


PRIM_POS, PRIM_ROT = [4.03, -1.53, 2.5], [83.1, 44.3, -87]


# ---------------------------------------------------------------- ESPADA (paira; com var=1 dispara `dist` blocos)
def espada():
    T = P('var') + ' > 0.5'
    f = 'math.clamp(v.tf / 0.28, 0.0, 1.0)'
    an = {'desl': {'position': [0, f"-{P('dist')} * 16.0 * math.sin({P('pitch')}) * {f} + ({T} ? 0.0 : math.sin(v.t * 150.0 + {P('roll')} * 7.0) * 3.0)", f"-{P('dist')} * 16.0 * math.cos({P('pitch')}) * {f}"]}}
    entidade('espada', [(lamina_geo('espada', False, (-90, 0, 0)), 'lamina', 'solido'), (lamina_geo('espada_brilho', True, (-90, 0, 0)), 'fenda_brilho', 'brilho')], an, .35, .25,
             [f"v.tf = {T} ? v.tf + q.delta_time : 0.0;"], larg=160, alt=120)
    ENTS['espada']['minecraft:client_entity']['description']['scripts']['initialize'].append('v.tf = 0.0;')


# ---------------------------------------------------------------- FOGO: arco e flecha
def fogo():
    BR, EN = (32, 0, 16, 16), SOL
    g = G('arco'); o = base(g)
    ch = G('arco_chama', 32, 64); c = base(ch)
    pts = [(0, math.sin(math.radians(a)) * 34, 16 - math.cos(math.radians(a)) * 26) for a in range(-78, 79, 13)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        e = 2.4 + 3 * math.sin(math.pi * (i + .5) / 12)
        o.segmento(a, b, e, EN)
        m = [(x + y) / 2 for x, y in zip(a, b)]
        for r in (0, 90):
            c.plano(10, 17, (0, 0, 32, 64), (m[0], m[1] + 3, m[2]), (0, r + 45, 0))
    o.cubo((-2.4, -7, -13), (4.8, 14, 5), BR)
    puxa = "4.0 + 22.0 * math.clamp(v.t / 1.6, 0.0, 1.0)"
    for s in (-1, 1):                    # corda que recua com a carga
        g.osso(f'corda{(s + 1) // 2}', 'giro', (0, s * 33.3, 10.6)).cubo((-.5, min(0, s * 33.3), 10.1), (1, 33.3, 1), EN)
    fl = g.osso('flecha', 'giro'); fl.cubo((-1.1, -1.1, -34), (2.2, 2.2, 44), EN)
    fl.cubo((-3.4, -3.4, -40), (6.8, 6.8, 8), EN, (0, 0, -36), (0, 0, 45)).cubo((-1.8, -1.8, -46), (3.6, 3.6, 7), EN, (0, 0, -42), (0, 0, 45))
    f2 = ch.osso('flecha', 'giro')
    for r in (0, 90):
        f2.plano(13, 44, (0, 0, 32, 64), (0, 0, -14), (90, 0, r))
    entidade('arco', [(g, 'lamina', 'solido'), (ch, 'chama', 'brilho', {'uv': [0.0, 'v.t * 1.4']})], {
        'flecha': {'position': [0, 0, puxa + ' + math.sin(v.t * 2000.0) * 0.4']},
        **{f'corda{k}': {'rotation': [f"{s} * math.atan2({puxa} - 2.0, 33.3)", 0, 0], 'scale': [1, f'math.sqrt(1.0 + math.pow(({puxa} - 2.0) / 33.3, 2.0))', 1]} for k, s in ((0, 1), (1, -1))}}, .35, .12, larg=10, alt=10)
    g = G('flecha'); o = base(g)
    o.cubo((-1.8, -1.8, -30), (3.6, 3.6, 52), EN)
    for k, w in enumerate((13, 9, 5)):
        o.cubo((-w / 2, -w / 2, -34 - k * 6), (w, w, 8), EN, (0, 0, -30 - k * 6), (0, 0, 45))
    ch = G('flecha_chama', 32, 64); c = base(ch)
    for r in (0, 60, 120):
        c.plano(26, 44, (0, 64, 32, -64), (0, 0, -8), (-90, 0, r)); c.plano(17, 60, (0, 64, 32, -64), (0, 0, 34), (-90, 0, r))
    ra = G('flecha_rastro', 64, 128); q = base(ra)
    for a in (0, 60, 120):
        q.plano(70, 260, (0, 0, 64, 128), (0, 0, 50), (90, 0, a))
    entidade('flecha', [(g, 'lamina', 'solido'), (ra, 'fenda_brilho', 'brilho'), (ch, 'chama', 'brilho', {'uv': [0.0, 'v.t * -2.6']})], {'desl': VOO, 'giro': {'rotation': [0, 0, 'v.t * 720.0']}}, .08, .08, larg=200, alt=160)
    # coluna/onda de fogo no chao
    g = G('labareda', 32, 64); o = base(g)
    for i in range(6):
        o.plano(34, 76, (0, 0, 32, 64), (0, 34, 0), (0, i * 30, 0))
    for i in range(5):
        a = math.radians(72 * i)
        o.plano(22, 44, (0, 0, 32, 64), (math.cos(a) * 15, 19, math.sin(a) * 15), (0, 72 * i, 0))
    entidade('labareda', [(g, 'chama', 'brilho', {'uv': [0.0, 'v.t * 1.7']})], {'eixo': {'rotation': [0, 0, 0], 'scale': [f"{P('escala')} * v.ab", f"{P('escala')} * v.ab * v.fe * (1.0 + math.sin(v.t * 900.0) * 0.08)", f"{P('escala')} * v.ab"]}}, .22, .35, larg=16, alt=20)


# ---------------------------------------------------------------- GELO: lanca, cristais e prisao
def cristal(o, base_, topo, esp, uv=(0, 0, 32, 32)):
    """Prisma pontudo de base_ ate topo."""
    b, t = np.array(base_, float), np.array(topo, float)
    for k, (a, c, e) in enumerate(((0, .62, 1), (.55, .84, .72), (.8, 1, .4))):
        o.segmento(b + (t - b) * a, b + (t - b) * c, esp * e, uv)


def gelo():
    r = np.random.default_rng(41)
    g = G('lanca', 32, 32); o = base(g)
    cristal(o, (0, 0, 26), (0, 0, -44), 8)
    for i in range(6):
        a = math.radians(60 * i)
        cristal(o, (math.cos(a) * 3, math.sin(a) * 3, 10), (math.cos(a) * 13, math.sin(a) * 13, 30), 3.4)
    h = G('lanca_halo', 64, 128); q = base(h)
    for a in (0, 60, 120):
        q.plano(40, 130, (0, 0, 64, 128), (0, 0, 6), (90, 0, a))
    entidade('lanca', [(g, 'cristal', 'solido'), (h, 'fenda_brilho', 'brilho')], {'desl': VOO, 'giro': {'rotation': [0, 0, 'v.t * 900.0']}}, .06, .06, larg=180, alt=120)
    g = G('cristais', 32, 32); base(g)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}}
    for i in range(9):
        a, d = i * 137.5, (0 if i == 0 else r.uniform(7, 17))
        x, z = math.cos(math.radians(a)) * d, math.sin(math.radians(a)) * d
        H = 46 if i == 0 else r.uniform(18, 34)
        o = g.osso(f'c{i}', 'giro', (x, 0, z))
        cristal(o, (x, -4, z), (x + (x * .6 if i else 2), H, z + (z * .6 if i else 1)), 11 if i == 0 else r.uniform(5, 8))
        an[f'c{i}'] = {'scale': ['v.fe', f'math.clamp(v.t * 5.0 - {i * .09:.2f}, 0.0, 1.0) * v.fe', 'v.fe']}
    h = G('cristais_halo'); q = base(h); q.chao(76, (0, 0, 64, 64), 1.5)
    for a in (0, 90):
        q.plano(62, 62, (0, 0, 64, 64), (0, 16, 0), (0, a, 0))
    entidade('cristais', [(g, 'cristal', 'solido'), (h, 'halo', 'brilho')], an, .15, .35, larg=16, alt=16)
    g = G('prisao', 32, 32); o = base(g)
    o.cubo((-13, 0, -13), (26, 36, 26), (0, 0, 32, 32))
    e = G('prisao_pontas', 32, 32); q = base(e)
    for i in range(10):
        a = math.radians(36 * i); y = r.uniform(0, 30)
        cristal(q, (math.cos(a) * 11, y, math.sin(a) * 11), (math.cos(a) * r.uniform(19, 25), y + r.uniform(3, 12), math.sin(a) * r.uniform(19, 25)), r.uniform(3.4, 5.6))
    entidade('prisao', [(e, 'cristal', 'solido'), (g, 'gelo_alfa', 'fantasma', {'alfa': 0.85})], {'eixo': {'rotation': [0, 0, 0], 'scale': [f"{P('escala')} * v.fe", f"{P('escala')} * v.ab * v.fe", f"{P('escala')} * v.fe"]}}, .16, .2, larg=8, alt=8)


# ---------------------------------------------------------------- TERRENO: esfera de blocos, broca, bloco solto, orbita e asas
TILE = lambda i: (i % 2 * 16, i // 2 * 16, 16, 16)
GRAMA = {**{f: TILE(1) for f in ('north', 'south', 'east', 'west', 'down')}, 'up': TILE(0)}


def pedacos():
    r = np.random.default_rng(23)
    # esfera de terreno: miolo + 2 cascas que giram em sentidos opostos
    g = G('terra', 32, 32); base(g)
    an = {'desl': VOO, 'giro': {'rotation': ['v.t * 40.0', 'v.t * 65.0', 0]}}
    m = g.osso('miolo', 'giro')
    for i in range(16):
        d = direcao(i * 137.5, math.degrees(math.asin(1 - 2 * (i + .5) / 16))) * 15
        t = r.uniform(13, 17)
        m.cubo(d - t / 2, (t, t, t), TILE(int(r.choice([1, 2, 2, 3]))), d, r.uniform(-40, 40, 3))
    for k, (R, n) in enumerate(((27, 14), (36, 12))):
        q = g.osso(f'casca{k}', 'giro')
        for i in range(n):
            d = direcao(i * 137.5 + k * 50, math.degrees(math.asin(1 - 2 * (i + .5) / n))) * R
            t = r.uniform(7, 12) - k * 2
            q.cubo(d - t / 2, (t, t, t), GRAMA if i % 3 == 0 else TILE(int(r.choice([1, 2, 3]))), d, r.uniform(-60, 60, 3))
        an[f'casca{k}'] = {'rotation': [f'v.t * {(90, -130)[k]}.0', f'v.t * {(-120, 90)[k]}.0', 0], 'scale': f'math.clamp(v.t * 2.2 - {k * .5}, 0.0, 1.0)'}
    entidade('terra', [(g, 'blocos', 'normal')], an, .5, .08, larg=180, alt=140)
    # rocha compacta do canhao
    g = G('rocha', 32, 32); base(g); m = g.osso('miolo', 'giro')
    for i in range(22):
        d = direcao(i * 137.5, math.degrees(math.asin(1 - 2 * (i + .5) / 22))) * 14
        t = r.uniform(12, 17)
        m.cubo(d - t / 2, (t, t, t), TILE(2 if i % 4 else 3), d, r.uniform(-45, 45, 3))
    entidade('rocha', [(g, 'blocos', 'normal')], {'desl': VOO, 'giro': {'rotation': ['v.t * -420.0', 'v.t * 90.0', 0]}}, .4, .06, larg=180, alt=140)
    # broca: aneis de blocos afunilando para -Z
    g = G('broca', 32, 32); base(g)
    an = {'desl': VOO, 'giro': {'rotation': [0, 0, 'v.t * 760.0']}}
    for k in range(7):
        R, z, n = 23 - k * 3.1, 26 - k * 11, 10 - k
        o = g.osso(f'a{k}', 'giro')
        for i in range(max(3, n)):
            a = 360 / max(3, n) * i + k * 17
            t = 13 - k * 1.1
            x, y = math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R
            o.cubo((x - t / 2, y - t / 2, z - t / 2), (t, t, t), GRAMA if k == 0 and i % 2 else TILE((1, 2, 3, 2)[(i + k) % 4]), (x, y, z), (18, 26, 45 - a))
        an[f'a{k}'] = {'scale': f'math.clamp(v.t * 4.0 - {k * .22:.2f}, 0.0, 1.0)', 'rotation': [0, 0, f'v.t * {k * 45}.0']}
    p = g.osso('ponta', 'giro'); p.cubo((-4, -4, -62), (8, 8, 20), TILE(2), (0, 0, -52), (0, 0, 45)).cubo((-2.2, -2.2, -74), (4.4, 4.4, 14), TILE(3), (0, 0, -66), (0, 0, 45)).cubo((-13, -13, -30), (26, 26, 52), TILE(2), (0, 0, -4), (0, 0, 20))
    entidade('broca', [(g, 'blocos', 'normal')], an, .25, .1, larg=180, alt=140)
    # um bloco so
    g = G('bloco', 32, 32); base(g).cubo((-7, -7, -7), (14, 14, 14), {**{f: TILE(1) for f in ('north', 'south', 'east', 'west', 'down')}, 'up': TILE(0)})
    entidade('bloco', [(g, 'blocos', 'normal')], {'desl': VOO, 'giro': {'rotation': ['v.t * 620.0', 'v.t * 300.0', 0]}}, .05, .05, larg=120, alt=90)
    # blocos em volta do jogador: `var` = quantos restam
    g = G('orbita', 32, 32); base(g)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}}
    for i in range(14):
        a, R, y = 360 / 14 * i, 27 + (i % 3) * 4, 14 + (i * 5 % 14) * 1.9
        x, z = math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R
        t = r.uniform(6.5, 9)
        g.osso(f'o{i}', 'giro'); g.osso(f'b{i}', f'o{i}', (x, y, z)).cubo((x - t / 2, y - t / 2, z - t / 2), (t, t, t), GRAMA if i % 3 == 0 else TILE(1 + i % 3))
        an[f'o{i}'] = {'rotation': [0, f'v.t * {80 + i % 3 * 14}.0', 0]}
        an[f'b{i}'] = {'rotation': [f'v.t * {50 + i * 9}.0', f'v.t * {90 - i * 5}.0', 0], 'position': [0, f'math.sin(v.t * 100.0 + {i * 50}) * 3.0', 0], 'scale': f"{P('var')} > {i} ? v.ab * v.fe : 0.0"}
    entidade('orbita', [(g, 'blocos', 'normal')], an, .5, .25, larg=10, alt=8)
    # asas de blocos
    g = G('asas', 32, 32); base(g)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': 'v.k'}}
    for s in (-1, 1):
        pai = 'giro'
        for k in range(3):                    # braco > antebraco > ponta
            n = f'asa{(s + 1) // 2}{k}'
            x0 = s * (3 + k * 17)
            o = g.osso(n, pai, (x0, 25, 6))
            for i in range(2):
                t = 9 - k * 1.2
                x = x0 + s * (i * 8.5 + 4.2)
                o.cubo((x - t / 2, 25 - t / 2, 6 - t / 2), (t, t, t), GRAMA if (i + k) % 2 else TILE(2), (x, 25, 6), (12 * i, 20, s * 9))
                for j in range(4 - k):        # penas: blocos que diminuem descendo
                    q, y = t * (.86 - j * .13), 25 - t * .5 - 3.4 - j * 7.2
                    o.cubo((x - q / 2, y - 3.6, 5 + j * .6), (q, 7.4, 3.4), TILE((1, 2, 3)[(i + j + k) % 3]), (x, 25, 6), (0, 0, s * (6 + k * 7 + i * 4)))
            an[n] = {'rotation': [0, f'{s} * (14.0 + math.sin(v.t * 480.0) * 10.0)' if k == 0 else 0, f'{s} * ({(-24, 14, 20)[k]} + math.sin(v.t * 480.0 - {k * 45}) * {(24, 14, 12)[k]})']}
            pai = n
    entidade('asas', [(g, 'blocos', 'normal')], an, .35, .25, larg=10, alt=8)


# ---------------------------------------------------------------- ATOMICO: malha de energia   | FEIXE vertical de luz
def malha():
    g = G('malha'); base(g)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}}
    for k, (R, n, rot) in enumerate(((44, 24, (0, 0, 0)), (44, 24, (90, 0, 0)), (44, 24, (0, 90, 0)), (58, 28, (62, 30, 0)), (58, 28, (-62, 30, 0)))):
        anel_seg(g.osso(f'aro{k}', 'giro', (0, 24, 0), rot), R, n, 1.5, 1.5, SOL)
        for c in g.b[-1]['cubes']:
            c['origin'][1] += 24; c['pivot'][1] += 24
        an[f'aro{k}'] = {'rotation': [f'v.t * {(40, 0, -55, 25, -30)[k]}.0', f'v.t * {(60, 90, 0, 70, -80)[k]}.0', 0], 'scale': f'math.clamp(v.t * 1.2 - {k * .35:.2f}, 0.0, 1.0) * v.fe'}
    r = np.random.default_rng(9)
    e = g.osso('linhas', 'giro')
    for i in range(10):                      # tracos que sobem do chao
        a = math.radians(36 * i + r.uniform(-9, 9)); R = r.uniform(50, 84)
        p = [np.array([math.cos(a) * R, 1.0, math.sin(a) * R])]
        for q in range(3):
            a += r.uniform(-.24, .24); R *= .72
            p.append(np.array([math.cos(a) * R, 1.0, math.sin(a) * R]))
        for u, v in zip(p, p[1:]):
            e.segmento(u, v, 1.4, SOL)
    an['linhas'] = {'scale': ['v.ab * v.fe', 1, 'v.ab * v.fe']}
    b = G('malha_brilho', 256, 256); q = base(b); b.osso('selo', 'giro').chao(190, (0, 0, 256, 256), 1.5)
    an['selo'] = {'rotation': [0, 'v.t * 30.0', 0], 'scale': 'v.ab * v.fe'}
    entidade('malha', [(g, 'lamina', 'solido'), (b, 'circulo_0', 'brilho')], an, .8, .3, larg=60, alt=50)
    g = G('feixe', 32, 32); o = base(g); m = G('feixe_nucleo', 16, 64); c = base(m)
    for a in (0, 60, 120):
        o.plano(48, 160, (0, 0, 32, 32), (0, 80, 0), (0, a, 0))
    c.cubo((-3.5, 0, -3.5), (7, 160, 7), (4, 0, 8, 64)).cubo((-3.5, 0, -3.5), (7, 160, 7), (4, 0, 8, 64), (0, 0, 0), (0, 45, 0))
    entidade('feixe', [(m, 'raio', 'solido'), (g, 'feixe', 'brilho', {'uv': [0.0, 'v.t * 2.0']})], {
        'eixo': {'rotation': [0, 0, 0], 'scale': ['v.k * (1.0 + math.sin(v.t * 1500.0) * 0.08)', f"{P('dist')} / 10.0 * math.clamp(v.t * 9.0, 0.0, 1.0)", 'v.k * (1.0 + math.sin(v.t * 1500.0) * 0.08)']}}, .1, .3, larg=60, alt=300, off=(0, 60, 0))


# ---------------------------------------------------------------- SANTUARIO CARMESIM
def santuario():
    MAD, LACA, OSSO, BRASA, TEL, FUNDO, OLHO = (0, 0, 16, 16), (16, 0, 16, 16), (32, 0, 16, 16), (48, 0, 16, 16), (0, 16, 16, 16), (16, 16, 16, 16), (32, 16, 32, 32)
    g = G('santuario'); o = base(g)
    for y, w, d in ((-10, 150, 116), (6, 132, 98), (14, 114, 80)):
        o.cubo((-w / 2, y, -d / 2), (w, 8 if y > 0 else 16, d), MAD); o.cubo((-w / 2 - .6, y + (6 if y > 0 else 14), -d / 2 - .6), (w + 1.2, 1.6, d + 1.2), LACA)
    for i in range(3):                      # escada
        o.cubo((-16, 0 + i * 7, -70 + i * 9), (32, 7, 12), LACA)
    for sx in (-1, 1):
        for z in (-30, 0, 30):
            o.cubo((sx * 46 - 4.5, 22, z - 4.5), (9, 62, 9), LACA).cubo((sx * 46 - 6, 22, z - 6), (12, 5, 12), MAD).cubo((sx * 46 - 6, 78, z - 6), (12, 6, 12), OSSO)
        o.cubo((sx * 22 - 2.5, 22, -30), (5, 62, 5), MAD)
    o.cubo((-42, 22, 24), (84, 62, 6), FUNDO)
    o.plano(64, 40, OLHO, (0, 54, 23.4))
    for s in (-1, 1):                       # mandibula: dentes de osso em cima e embaixo do vao
        for i in range(8):
            x = -35 + i * 10
            o.cubo((x - 3, (22 if s < 0 else 70), -33), (6, 14, 5), OSSO, (x, 22 if s < 0 else 84, -30), (0, 0, (i - 3.5) * 2)).cubo((x - 1.6, (35 if s < 0 else 64), -32), (3.2, 7, 3), OSSO)
    for y, w, d, h in ((84, 124, 92, 9), (112, 88, 64, 8)):
        o.cubo((-w / 2 + 8, y, -d / 2 + 8), (w - 16, 7, d - 16), LACA)
        for s in (-1, 1):                   # aguas do telhado curvo
            for k in range(4):
                z = s * (d / 2 - k * d / 8 - d / 16)
                o.cubo((-w / 2 + k * 3, y + 6 + k * h * .72, z - d / 14), (w - k * 6, 5, d / 7), TEL, None, (s * (12 + k * 9), 0, 0))
            for q in (-1, 1):               # pontas que sobem
                X, Z = q * (w / 2 - 2), s * (d / 2 - 3)
                o.segmento((X, y + 6, Z), (X + q * 9, y + 13, Z + s * 6), 5, OSSO).segmento((X + q * 9, y + 13, Z + s * 6), (X + q * 13, y + 24, Z + s * 8), 3.2, OSSO)
        o.cubo((-w / 2 + 14, y + 6 + h * 2.9, -4), (w - 28, 6, 8), LACA)
    o.cubo((-30, 98, -20), (60, 15, 40), FUNDO)
    for s in (-1, 1):                       # chifres
        pts = [(s * 26, 142, 0), (s * 40, 152, 0), (s * 48, 168, 0), (s * 46, 186, 0)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            o.segmento(a, b, 8 - i * 2.2, OSSO)
        for i in range(3):                  # laminas fincadas
            x, z, a = s * (64 + i * 9), -34 + i * 26, s * (-8 - i * 5)
            o.cubo((x - 1.6, 4, z - 4), (3.2, 58 - i * 9, 8), BRASA, (x, 4, z), (i * 6 - 6, 0, a)).cubo((x - 2.2, 4, z - 1.5), (4.4, 54 - i * 9, 5), MAD, (x, 4, z), (i * 6 - 6, 0, a))
    h = G('santuario_halo', 256, 256); base(h); h.osso('aur', 'giro', (0, 110, 44)).plano(230, 230, (0, 0, 256, 256), (0, 110, 44))
    f = G('santuario_fogo', 32, 64); q = base(f)
    for s in (-1, 1):
        for a in (0, 90):
            q.plano(20, 34, (0, 0, 32, 64), (s * 30, 38, -46), (0, a + 45, 0))
    entidade('santuario', [(g, 'templo', 'normal'), (h, 'circulo_0', 'brilho'), (f, 'chama', 'brilho', {'uv': [0.0, 'v.t * 1.2']})], {
        'desl': {'position': [0, f"-200.0 * {P('escala')} * (1.0 - v.ab * v.fe)", 0]}, 'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}, 'aur': {'rotation': [0, 0, 'v.t * 12.0']}}, 1.4, .8, larg=40, alt=50, off=(0, 8, 0))


# ---------------------------------------------------------------- ANIMACOES DO JOGADOR
def portao():
    """Portao Silencioso: portao duplo celeste (marmore e ouro) com asas de luz; abre sozinho e despeja luz."""
    OURO, MET, ENE, PED = (160, 0, 32, 32), (192, 0, 32, 32), (224, 0, 32, 32), (160, 32, 32, 32)
    g = G('portao_luz', 256, 256); base(g)
    lz = G('portao_luz_frisos', 256, 256); base(lz)
    an = {'eixo': {'rotation': [0, 0, 0], 'scale': 1.0}, 'giro': {'rotation': [0, 0, 0]}}
    for s, n in ((-1, 'folha_d'), (1, 'folha_e')):
        # no arquivo, +X aparece do lado esquerdo de quem olha a frente (-Z)
        o = g.osso(n, 'giro', (s * 40, 0, 0))
        x0 = -40 if s < 0 else 0
        u = 0 if s < 0 else 80
        F = {'north': (u, 0, 80, 224), 'south': (u + 80, 0, -80, 224), 'east': MET, 'west': MET, 'up': MET, 'down': MET}
        o.cubo((x0 + (.15 if s > 0 else 0), 0, -3), (39.85, 112, 6), F)
        for y in (3, 33, 78, 104):                                   # ferragens
            o.cubo((x0 + (0 if s < 0 else 3), y, -4.2), (37, 4, 8.4), OURO)
            for dx in (6, 16, 26):
                o.cubo((s * (40 - dx) - 1.5, y + .5, -5.4), (3, 3, 10.8), ENE if dx == 16 else MET)
        o.cubo((s * 38.5 - 1.5, 0, -4), (3, 112, 8), MET).cubo((s * 1.6 - 1.4, 0, -4), (2.8, 112, 8), OURO)
        for z in (-5.2, 5.2):                                        # argolas
            for a in range(8):
                an_ = a * 45
                px, py = s * 13 + math.cos(math.radians(an_)) * 4.6, 44 + math.sin(math.radians(an_)) * 4.6
                o.cubo((px - 2, py - .7, z - .7), (4, 1.4, 1.4), OURO, (px, py, z), (0, 0, 90 - an_))
        for z in (-6.2, 6.2):                                        # metade do olho
            f = 'north' if z < 0 else 'south'
            q = (160, 64, 48, 96) if s < 0 else (208, 64, 48, 96)
            if z > 0:
                q = (q[0] + 48, q[1], -48, 96)
            o.cubo((-24 if s < 0 else 0, 32 + 10, z), (24, 48, 0), {f: q})
            o.cubo((-14 if s < 0 else 0, 52, z * .72 - .8), (14, 28, 1.6), MET)
        l = lz.osso(n, 'giro', (s * 40, 0, 0))
        for z, f in ((-3.25, 'north'), (3.25, 'south')):
            l.cubo((x0, 0, z), (40, 112, 0), {f: (u, 0, 80, 224) if z < 0 else (u + 80, 0, -80, 224)})
            q = (160, 64, 48, 96) if s < 0 else (208, 64, 48, 96)
            l.cubo((-24 if s < 0 else 0, 42, z * 2), (24, 48, 0), {f: q if z < 0 else (q[0] + 48, q[1], -48, 96)})
        an[n] = {'rotation': [0, f'{s * 96}.0 * v.p2', 0]}
    m = g.osso('moldura', 'giro')
    k = lz.osso('moldura', 'giro')
    for s in (-1, 1):
        for z in (-1, 1):
            zc = z * 27
            m.cubo((s * 46 - 6, 0, zc - 4), (12, 112, 8), PED).cubo((s * 46 - 8, 0, zc - 6), (16, 8, 12), MET).cubo((s * 46 - 7, 8, zc - 5), (14, 3, 10), OURO)
            m.cubo((s * 46 - 8, 108, zc - 6), (16, 4, 12), OURO).cubo((s * 46 - 7, 104, zc - 5), (14, 4, 10), MET)
            for y in (30, 56, 82):
                m.cubo((s * 46 - 6.6, y, zc - 4.6), (13.2, 2, 9.2), OURO)
            k.cubo((s * 46 - 1.6, 14, zc + z * 4.2), (3.2, 86, 0), (224, 0, 32, 32))
            # arco ogival em gomos, com friso de energia
            pts = [(s * 46, 112), (s * 43, 128), (s * 35, 143), (s * 23, 156), (s * 11, 165), (0, 171)]
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                L = math.hypot(bx - ax, by - ay) * 1.12
                cx, cy = (ax + bx) / 2, (ay + by) / 2
                rot = (0, 0, -math.degrees(math.atan2(by - ay, bx - ax)))
                m.cubo((cx - L / 2, cy - 5, zc - 4), (L, 10, 8), PED, (cx, cy, zc), rot)
                m.cubo((cx - L / 2, cy - 1.2, zc - 5), (L, 2.4, 10), OURO, (cx, cy, zc), rot)
            # estandartes que balancam
            e = g.osso(f'est{(s + 1) // 2}{(z + 1) // 2}', 'giro', (s * 66, 104, zc))
            e.cubo((s * 66 - 11, 104, zc - 1), (22, 2.4, 2.4), OURO)
            f = 'north' if z < 0 else 'south'
            e.cubo((s * 66 - 9.5, 48, zc + z * .4), (19, 56, 0), {'north': (160, 160, 38, 96), 'south': (160, 160, 38, 96)})
            an[f'est{(s + 1) // 2}{(z + 1) // 2}'] = {'rotation': [f'{z} * (2.5 + math.sin(q.life_time * 70.0 + {s * 40 + z * 25}) * 2.5)', 0, 0]}
    for z in (-1, 1):
        zc = z * 28
        # florao: olho no fecho do arco + coroa de cristais
        f = 'north' if z < 0 else 'south'
        m.cubo((-15, 122, zc - 3), (30, 30, 6), MET, (0, 137, zc), (0, 0, 45))
        m.cubo((-13, 124, zc + z * 3.2 - .3), (26, 26, .6), OURO, (0, 137, zc), (0, 0, 45))
        m.cubo((-13, 124, zc + z * 4), (26, 26, 0), {f: (160, 64, 96, 96)}); k.cubo((-13, 124, zc + z * 4.2), (26, 26, 0), {f: (160, 64, 96, 96)})
        for i, (x, h) in enumerate(((0, 30), (-13, 20), (13, 20), (-24, 12), (24, 12))):
            k.cubo((x - 2.6, 172 - abs(x) * .45, zc - 2.6), (5.2, h, 5.2), (224, 32, 32, 32), (x, 172, zc), (0, 45, 0))
    b = G('portao_luz_selo', 256, 256); base(b)
    b.osso('selo_a', 'giro', (0, 104, 38)).plano(290, 290, (0, 0, 256, 256), (0, 104, 38))
    an['selo_a'] = {'rotation': [0, 0, 'v.t * 20.0'], 'scale': '0.92 + math.sin(v.t * 110.0) * 0.05 + v.p2 * 0.35'}
    h = G('portao_luz_brilho', 64, 128); q = base(h)
    vao = h.osso('vao', 'giro', (0, 60, 6))                       # luz que vaza pelo vao
    for z, w, a in ((8, 150, 210), (2, 110, 190), (-10, 84, 170)):
        vao.plano(w, a, (0, 0, 64, 128), (0, 66, z))
    for s in (-1, 1):                                             # asas: penas de luz em leque
        for i in range(7):
            n = f'pena{(s + 1) // 2}{i}'
            L = 150 - abs(i - 2) * 14
            h.osso(n, 'giro', (s * 48, 96, 20), (0, 0, s * (24 + i * 17))).plano(30, L, (0, 0, 64, 128), (s * 48, 96 + L * .5, 20 + i))
            an[n] = {'rotation': [0, 0, f'{s} * (math.sin(v.t * 70.0 - {i * 22}) * 4.0 - 60.0 * (1.0 - v.ab))'], 'scale': 'v.ab'}
    an['vao'] = {'scale': ['v.p2 * 1.1', '0.3 + v.p2 * 0.7', 1]}
    entidade('portao_luz', [(g, 'portao', 'normal'), (lz, 'portao_luz', 'solido'), (b, 'circulo_0', 'brilho'), (h, 'fenda_brilho', 'brilho')], an, .9, .6,
             ['v.p = math.clamp((v.t - 1.0) / 0.8, 0.0, 1.0);', 'v.p2 = v.p * v.p * (3.0 - 2.0 * v.p);'], larg=60, alt=60, off=(0, 6, 0))


def jogador():
    """So em 3a pessoa: em 1a pessoa os bracos ficam na pose vanilla (v.is_first_person)."""
    F = '(1.0 - v.is_first_person)'

    def an(nome, dur, ossos, loop=False):
        out = {}
        for o, canais in ossos.items():
            out[o] = {}
            for c, kf in canais.items():
                out[o][c] = {f'{t:g}': [(f'{v} * {F}' if v else 0.0) for v in val] for t, val in kf.items()} if isinstance(kf, dict) else [f'{v} * {F}' if v else 0.0 for v in kf]
        ANIMS[f'animation.{NS}.j.{nome}'] = {'loop': loop, 'animation_length': dur, 'override_previous_animation': False, 'bones': out}
    D, E_, C, H, PD, PE, R, I = 'rightArm', 'leftArm', 'body', 'head', 'rightLeg', 'leftLeg', 'root', 'rightItem'   # rightItem +108 = lamina alinhada com o braco
    an('carregar', 1, {D: {'rotation': {0: (-20, 0, 0), .3: (-115, 35, 10), 1: (-118, 38, 10)}}, E_: {'rotation': {0: (0, 0, 0), .3: (-88, -42, 0), 1: (-90, -44, 0)}},
                       C: {'rotation': {0: (0, 0, 0), .3: (8, 24, 0), 1: (9, 26, 0)}}, PD: {'rotation': {0: (0, 0, 0), .3: (24, 0, 6), 1: (24, 0, 6)}}, PE: {'rotation': {0: (0, 0, 0), .3: (-22, 0, -6), 1: (-22, 0, -6)}}}, 'hold_on_last_frame')
    FIM = 'hold_on_last_frame'
    Z = (0, 0, 0)
    an('gesto', .8, {E_: {'rotation': {0: Z, .15: (-96, 14, 0), .5: (-92, 10, 0), .8: Z}}, C: {'rotation': {0: Z, .15: (4, -22, 0), .5: (4, -20, 0), .8: Z}}})
    an('horizontal', .7, {I: {'rotation': {0: Z, .12: (70, 0, 0), .45: (70, 0, 0), .7: Z}}, D: {'rotation': {0: (-70, 60, 0), .1: (-88, 82, 0), .24: (-88, -74, 0), .45: (-84, -70, 0), .7: Z}}, E_: {'rotation': {0: Z, .24: (30, 0, -34), .7: Z}},
                         C: {'rotation': {0: (0, 24, 0), .1: (2, 38, 0), .24: (6, -38, 0), .45: (6, -34, 0), .7: Z}}})
    an('vertical', 1.0, {I: {'rotation': {0: Z, .28: (60, 0, 0), .75: (62, 0, 0), 1: Z}}, D: {'rotation': {0: (-120, 0, 0), .28: (-205, 0, -8), .42: (-28, 0, 0), .75: (-22, 0, 0), 1: Z}}, E_: {'rotation': {0: (-120, 0, 0), .28: (-200, 0, 10), .42: (-32, 18, 0), .75: (-28, 18, 0), 1: Z}},
                       C: {'rotation': {0: Z, .28: (-18, 0, 0), .42: (38, 0, 0), .75: (34, 0, 0), 1: Z}}, PD: {'rotation': {0: Z, .42: (30, 0, 0), .75: (30, 0, 0), 1: Z}}, PE: {'rotation': {0: Z, .42: (-34, 0, 0), .75: (-34, 0, 0), 1: Z}}})
    an('rajada', 1.3, {I: {'rotation': {0: (70, 0, 0), 1.15: (70, 0, 0), 1.3: Z}}, D: {'rotation': {0: (-90, 70, 0), .16: (-90, -70, 0), .32: (-120, 60, 0), .48: (-40, -60, 0), .64: (-90, 76, 0), .8: (-100, -72, 0), .96: (-150, 40, 0), 1.12: (-30, -40, 0), 1.3: Z}},
                      C: {'rotation': {0: (4, 30, 0), .16: (4, -30, 0), .32: (0, 26, 0), .48: (12, -26, 0), .64: (4, 32, 0), .8: (4, -30, 0), .96: (-6, 18, 0), 1.12: (18, -14, 0), 1.3: Z}}})
    an('erguer', 1, {I: {'rotation': {0: Z, .35: (100, 0, 0), 1: (100, 0, 0)}}, D: {'rotation': {0: Z, .35: (-166, 0, -20), 1: (-170, 0, -22)}}, E_: {'rotation': {0: Z, .35: (-166, 0, 20), 1: (-170, 0, 22)}}, H: {'rotation': {0: Z, .35: (-20, 0, 0), 1: (-22, 0, 0)}}, C: {'rotation': {0: Z, .35: (-6, 0, 0), 1: (-7, 0, 0)}}}, FIM)
    an('arremesso', .8, {I: {'rotation': {0: (100, 0, 0), .2: (40, 0, 0), .8: Z}}, D: {'rotation': {0: (-170, 0, -20), .18: (-60, 0, 0), .5: (-52, 0, 0), .8: Z}}, E_: {'rotation': {0: (-170, 0, 20), .18: (-74, 0, 0), .5: (-66, 0, 0), .8: Z}}, C: {'rotation': {0: (-8, 0, 0), .18: (24, 0, 0), .5: (20, 0, 0), .8: Z}}, PD: {'rotation': {0: Z, .18: (26, 0, 0), .5: (24, 0, 0), .8: Z}}, PE: {'rotation': {0: Z, .18: (-24, 0, 0), .5: (-22, 0, 0), .8: Z}}})
    an('arco', 1, {E_: {'rotation': {0: Z, .3: (-90, 4, 0), 1: (-90, 4, 0)}}, D: {'rotation': {0: Z, .3: (-88, -30, 0), 1: (-86, 44, 0)}}, C: {'rotation': {0: Z, .3: (0, 30, 0), 1: (0, 42, 0)}}, H: {'rotation': {0: Z, 1: Z}}, PD: {'rotation': {0: Z, .3: (18, 0, 8), 1: (18, 0, 8)}}, PE: {'rotation': {0: Z, .3: (-16, 0, -8), 1: (-16, 0, -8)}}}, FIM)
    an('tensao', 1.2, {I: {'rotation': {0: Z, .5: (92, 0, 0), 1.2: (92, 0, 0)}}, D: {'rotation': {0: Z, .5: (-46, 0, 46), 1.2: (-42, 0, 52)}}, E_: {'rotation': {0: Z, .5: (-46, 0, -46), 1.2: (-42, 0, -52)}}, C: {'rotation': {0: Z, .5: (16, 0, 0), 1.2: (14, 0, 0)}}, H: {'rotation': {0: Z, .5: (22, 0, 0), 1.2: (18, 0, 0)}},
                       R: {'position': {0: Z, .5: (0, -1.6, 0), 1.2: (0, -1.6, 0)}}, PD: {'rotation': {0: Z, .5: (-16, 0, 10), 1.2: (-16, 0, 10)}}, PE: {'rotation': {0: Z, .5: (18, 0, -10), 1.2: (18, 0, -10)}}}, FIM)
    an('cravar', 1.6, {I: {'rotation': {0: Z, .4: (110, 0, 0), .6: (150, 0, 0), 1.3: (148, 0, 0), 1.6: Z}}, D: {'rotation': {0: Z, .4: (-190, 0, 14), .6: (-52, -24, 0), 1.3: (-50, -24, 0), 1.6: Z}}, E_: {'rotation': {0: Z, .4: (-190, 0, -14), .6: (-52, 24, 0), 1.3: (-50, 24, 0), 1.6: Z}},
                       C: {'rotation': {0: Z, .4: (-10, 0, 0), .6: (20, 0, 0), 1.3: (18, 0, 0), 1.6: Z}}, R: {'position': {0: Z, .4: (0, 3, 0), .6: (0, -2, 0), 1.3: (0, -2, 0), 1.6: Z}}})
    an('dominio', 2.2, {I: {'rotation': {0: Z, .5: (106, 0, 0), 1.5: (106, 0, 0), 1.7: (50, 0, 0), 2.0: (50, 0, 0), 2.2: Z}}, D: {'rotation': {0: Z, .5: (-184, 0, -4), 1.5: (-182, 0, -4), 1.7: (-50, 0, 0), 2.0: (-46, 0, 0), 2.2: Z}}, E_: {'rotation': {0: Z, .5: (-92, -34, 0), 1.5: (-94, -38, 0), 1.7: (0, 0, -20), 2.2: Z}},
                        H: {'rotation': {0: Z, .5: (-14, 0, 0), 1.5: (-14, 0, 0), 1.7: (8, 0, 0), 2.2: Z}}, C: {'rotation': {0: Z, .5: (-8, 0, 0), 1.5: (-8, 0, 0), 1.7: (18, 0, 0), 2.0: (16, 0, 0), 2.2: Z}}})
    an('voo', 1, {D: {'rotation': {0: Z, .3: (24, 0, 26), 1: (24, 0, 26)}}, E_: {'rotation': {0: Z, .3: (24, 0, -26), 1: (24, 0, -26)}}, C: {'rotation': {0: Z, .3: (20, 0, 0), 1: (20, 0, 0)}}, PD: {'rotation': {0: Z, .3: (28, 0, 0), 1: (28, 0, 0)}}, PE: {'rotation': {0: Z, .3: (36, 0, 0), 1: (36, 0, 0)}}}, FIM)


def gravar(cam, obj):
    os.makedirs(os.path.dirname(cam), exist_ok=True)
    with open(cam, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')


def gerar(rp):
    for d in (GEOS, ANIMS, ENTS, RCS):
        d.clear()
    for f in (fenda, portal, espada, onda, nucleo, orbe, cupula, circulo, milcortes, raio, explosao, fogo, gelo, pedacos, malha, santuario, portao):
        f()
    at = katana()
    jogador()
    for n, gs in GEOS.items():
        gravar(f'{rp}/models/entity/{NS}/{n}.geo.json', {'format_version': '1.16.0', 'minecraft:geometry': gs})
    for n, e in ENTS.items():
        gravar(f'{rp}/entity/{NS}/{n}.entity.json', e)
    gravar(f'{rp}/attachables/{NS}_katana.json', at)
    J = {k: v for k, v in ANIMS.items() if '.j.' in k}
    K = {k: v for k, v in ANIMS.items() if '.katana.' in k}
    V = {k: v for k, v in ANIMS.items() if k not in J and k not in K}
    for n, d in (('jogador', J), ('katana', K), ('vfx', V)):
        gravar(f'{rp}/animations/{NS}_{n}.animation.json', {'format_version': '1.8.0', 'animations': d})
    gravar(f'{rp}/render_controllers/{NS}.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': RCS})
    return list(ENTS)
