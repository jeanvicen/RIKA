"""KUROKAMI - geometrias, animacoes e entidades de efeito (16 px = 1 bloco; frente do modelo = -Z)."""
import json, math, os
import numpy as np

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


def entidade(nome, camadas, anim, entra=.4, sai=.4, pre=(), larg=40, alt=40, off=(0, 4, 0)):
    """camadas: lista de (Geo, textura, tipo, opcoes). tipo: solido | brilho | fantasma."""
    geo, tex, rcs, mats = {}, {}, [], {}
    for i, (g, t, tipo, *op) in enumerate(camadas):
        op = op[0] if op else {}
        g.vis = (larg, alt, list(off))
        GEOS.setdefault(nome, []).append(g.json())
        geo[f'g{i}'], tex[f't{i}'] = g.id, f'textures/entity/{NS}/{t}'
        rc = {'geometry': f'Geometry.g{i}', 'textures': [f'Texture.t{i}'], 'ignore_lighting': True}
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
    c = G('fenda_cacos'); base(c)
    an = {'giro': {'rotation': [0, 0, P('roll')]}, 'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': ["v.k * math.min(1.0, v.ab * v.ab * 1.15)", 'v.k', 'v.k']}}
    for i in range(12):
        y = r.uniform(-70, 70)
        s = r.choice([-1, 1])
        x = s * (30 * math.cos(y / 80 * 1.4) + r.uniform(4, 22))
        z = r.uniform(-16, 16)
        t = r.uniform(3, 8)
        n = f'caco{i}'
        c.osso(n, 'giro', (x, y, z), r.uniform(-40, 40, 3)).cubo((x - t / 2, y - t * .7, z - t * .3), (t, t * 1.4, t * .6), (16, 16, 16, 16) if i % 3 else (32, 16, 16, 16))
        f = r.uniform(0, 360)
        an[n] = {'position': [f'math.sin(v.t * 90.0 + {f:.0f}) * 3.0', f'math.cos(v.t * 70.0 + {f:.0f}) * 6.0', 0], 'rotation': [f'v.t * {r.uniform(20, 70):.0f}', f'v.t * {r.uniform(20, 70):.0f}', 0]}
    entidade('fenda', [(g, 'fenda', 'solido'), (c, 'fragmentos', 'solido'), (b, 'fenda_brilho', 'brilho')], an, .55, .45, larg=90, alt=90)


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
def lamina_geo(nome, topo=False, brilho=False):
    """Espada gigante. Ponta em y=0 (cabo para cima) ou, com topo=True, cabo em y=0 e lamina para baixo."""
    oy = -150 if topo else 0
    g = G(nome, 64, 128 if brilho else 64); o = base(g)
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


def laminas():
    q = {'desl': {'position': [0, f"{P('dist')} * 16.0 * math.pow(1.0 - math.clamp(v.t / 0.42, 0.0, 1.0), 1.4) - 10.0 * {P('escala')}", 0]},
         'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': [f"{P('escala')} * v.fe", P('escala') + ' * (0.4 + 0.6 * v.fe)', f"{P('escala')} * v.fe"]},
         'giro': {'rotation': [0, 0, f"{P('roll')} + (v.t > 0.42 ? math.sin(v.t * 2200.0) * 5.0 * math.clamp(0.8 - v.t, 0.0, 1.0) : 0.0)"]}}
    entidade('lamina', [(lamina_geo('lamina'), 'lamina', 'solido'), (lamina_geo('lamina_brilho', brilho=True), 'fenda_brilho', 'brilho')], q, .2, .35, larg=50, alt=90, off=(0, 16, 0))
    # COLOSSAL: desce das nuvens (0-3 s), deita (3-4.6 s) e varre na horizontal (5-5.5 s)
    des, dei, var = 'v.p1', 'v.p2', 'v.p3'
    pre = ['v.p1 = 1.0 - math.pow(1.0 - math.clamp(v.t / 3.0, 0.0, 1.0), 3.0);',
           'v.p2 = math.clamp((v.t - 3.0) / 1.5, 0.0, 1.0);', 'v.p2 = v.p2 * v.p2 * (3.0 - 2.0 * v.p2);',
           'v.p3 = math.clamp((v.t - 5.0) / 0.5, 0.0, 1.0);', 'v.p3 = 1.0 - math.pow(1.0 - v.p3, 2.0);']
    an = {'desl': {'position': [0, f'(96.0 - {des} * 44.0 - {dei} * 48.0) * 16.0', f'-26.0 * 16.0 * (1.0 - {dei})']},
          'raiz': {'rotation': [0, f"{P('yaw')} - q.body_y_rotation + {dei} * 105.0 - {var} * 210.0", 0]},
          'eixo': {'rotation': [f'-90.0 * {dei} + math.sin(v.t * 60.0) * 1.5 * (1.0 - {dei})', 0, 0], 'scale': [f"{P('escala')} * v.fe * v.ab", P('escala'), f"{P('escala')} * v.fe * v.ab"]},
          'giro': {'rotation': [0, f'90.0 * {dei} + v.t * 25.0 * (1.0 - {dei}) * (v.t < 3.0 ? 1.0 : 0.0)', 0]}}
    entidade('lamina_colossal', [(lamina_geo('lamina_colossal', True), 'lamina', 'solido'), (lamina_geo('lamina_colossal_brilho', True, True), 'fenda_brilho', 'brilho')], an, 1.2, .5, pre, larg=220, alt=220, off=(0, 40, 0))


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
    an = {'desl': {'position': [0, 0, f"-{P('dist')} * 16.0 * math.clamp(v.t / v.dur, 0.0, 1.0)"]},
          'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': [f"{P('escala')} * v.ab * (0.35 + 0.65 * v.fe)", f"{P('escala')} * v.fe", f"{P('escala')} * v.fe"]}}
    for i in range(8):
        x, z, t = r.uniform(-50, 50), r.uniform(6, 44), r.uniform(2, 5)
        c.osso(f'est{i}', 'giro', (x, 0, z), r.uniform(-60, 60, 3)).cubo((x - t / 2, -t / 2, z - t), (t, t, t * 2), SOL if i % 2 else (4, 0, 8, 16))
        an[f'est{i}'] = {'position': [f'math.sin(v.t * 400.0 + {i * 47}) * 8.0', f'math.cos(v.t * 500.0 + {i * 61}) * 8.0', f'math.mod(v.t * 90.0 + {i * 9}, 40.0)']}
    b = G('onda_brilho', 128, 64); q = base(b)
    q.plano(168, 100, (0, 0, 128, 64), (0, 0, -4), (90, 0, 0)); q.plano(150, 84, (0, 0, 128, 64), (0, 6, 0), (90, 0, 0)); q.plano(150, 84, (0, 0, 128, 64), (0, -6, 0), (90, 0, 0))
    entidade('onda', [(g, 'onda', 'solido'), (c, 'lamina', 'solido'), (b, 'onda_brilho', 'brilho')], an, .18, .22, larg=160, alt=80)


# ---------------------------------------------------------------- NUCLEO
def nucleo():
    g = G('nucleo'); base(g)
    esfera(g, 'giro', 'bola', 16, 12, 6, lambda i, j: (i % 4 * 16, j % 4 * 16, 16, 16))
    d = G('nucleo_disco', 128, 128); base(d)
    d.osso('disco', 'giro', rot=(14, 0, 10)).plano(110, 110, (0, 0, 128, 128), rot=(-90, 0, 0)).plano(96, 96, (0, 0, 128, 128), (0, 1.5, 0), (-90, 0, 0))
    d.osso('orb1', 'giro').plano(66, 66, (0, 0, 128, 128)); d.osso('orb2', 'giro').plano(72, 72, (0, 0, 128, 128), rot=(0, 90, 0))
    h = G('nucleo_halo'); o = base(h)
    for a in (0, 60, 120):
        o.plano(74, 74, (0, 0, 64, 64), rot=(0, a, 0))
    o.plano(74, 74, (0, 0, 64, 64), rot=(90, 0, 0))
    entidade('nucleo', [(g, 'nucleo', 'solido'), (d, 'disco', 'brilho'), (h, 'halo', 'brilho')], {
        'bola': {'rotation': [0, 'v.t * 140.0', 'v.t * 60.0'], 'scale': '1.0 + math.sin(v.t * 520.0) * 0.06'},
        'disco': {'rotation': [0, 'v.t * 420.0', 0]}, 'orb1': {'rotation': ['v.t * 130.0', 'v.t * 210.0', 0]}, 'orb2': {'rotation': ['v.t * -170.0', 'v.t * 90.0', 0]},
        'eixo': {'rotation': [P('pitch'), 0, 0], 'scale': 'v.k * (1.0 + 0.5 * math.clamp(v.t / v.dur, 0.0, 1.0))'}}, .6, .22, larg=40, alt=40)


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


# ---------------------------------------------------------------- PILAR
def pilar():
    F = {f: (0, 0, 32, 64) for f in ('north', 'south', 'east', 'west')}
    F |= {'up': (32, 0, 16, 16), 'down': (32, 0, 16, 16)}
    PED = (32, 16, 16, 16)
    g = G('pilar'); o = base(g)
    o.cubo((-17, -30, -17), (34, 38, 34), PED).cubo((-14, 8, -14), (28, 6, 28), PED)
    for y, h, w in ((14, 60, 20), (74, 56, 17), (130, 44, 14)):
        o.cubo((-w / 2, y, -w / 2), (w, h, w), F)
        o.cubo((-w / 2 - 1.5, y + h - 4, -w / 2 - 1.5), (w + 3, 4, w + 3), PED)
    for sx in (-1, 1):
        for sz in (-1, 1):
            o.cubo((sx * 12 - 2, 8, sz * 12 - 2), (4, 44, 4), PED, None, (sz * -5, 0, sx * 5))
            o.cubo((sx * 7 - 1.5, 172, sz * 7 - 1.5), (3, 20, 3), PED, None, (sz * 9, 0, sx * -9))
    k = g.osso('cristal', 'giro', (0, 196, 0), (0, 45, 0))
    k.cubo((-5, 186, -5), (10, 20, 10), (48, 0, 16, 32)).cubo((-3, 180, -3), (6, 32, 6), (48, 0, 16, 32))
    for i in range(2):
        a = g.osso(f'anel{i}', 'giro', (0, 60 + i * 70, 0), (90, 0, 0))
        R = 19 - i * 3
        for s in range(10):
            an = 36 * s
            x, z = math.cos(math.radians(an)) * R, math.sin(math.radians(an)) * R
            a.cubo((x - 3.6, 60 + i * 70 + z - 1.2, -1.2), (7.2, 2.4, 2.4), (50, 0, 12, 32), (x, 60 + i * 70 + z, 0), (0, 0, 90 - an))
    h = G('pilar_halo', 64, 128); q = base(h)
    for a in (0, 60, 120):
        q.plano(80, 250, (0, 0, 64, 128), (0, 100, 0), (0, a, 0))
    entidade('pilar', [(g, 'pilar', 'solido'), (h, 'fenda_brilho', 'brilho')], {
        'desl': {'position': [0, f"-230.0 * {P('escala')} * (1.0 - v.ab * v.fe)", 0]}, 'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')},
        'cristal': {'position': [0, 'math.sin(v.t * 120.0) * 4.0', 0], 'rotation': [0, 'v.t * 130.0', 0]},
        'anel0': {'rotation': [0, 0, 'v.t * 70.0'], 'position': [0, 'math.sin(v.t * 60.0) * 18.0', 0]}, 'anel1': {'rotation': [0, 0, 'v.t * -90.0'], 'position': [0, 'math.cos(v.t * 60.0) * 18.0', 0]}}, 1.0, .7, larg=20, alt=50, off=(0, 8, 0))


# ---------------------------------------------------------------- FRAGMENTOS FLUTUANTES
def fragmentos():
    r = np.random.default_rng(31)
    g = G('fragmentos'); base(g)
    for k in range(3):
        g.osso(f'orb{k}', 'giro')
    an = {'orb0': {'rotation': [0, 'v.t * 9.0', 0]}, 'orb1': {'rotation': [0, 'v.t * -6.0', 0]}, 'orb2': {'rotation': [0, 'v.t * 4.0', 0]}, 'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')}}
    T = lambda i: (i % 4 * 16, i // 4 * 16, 16, 16)
    for i in range(30):
        k = i % 3
        R, a, y = r.uniform(90, 300), r.uniform(0, math.tau), r.uniform(40, 230)
        x, z, t = math.cos(a) * R, math.sin(a) * R, r.uniform(8, 20)
        o = g.osso(f'f{i}', f'orb{k}', (x, y, z), r.uniform(-30, 30, 3))
        tipo = int(r.choice([0, 0, 1, 1, 3, 5, 6, 7]))
        uv = T(tipo)
        if tipo == 3:
            uv = {f: T(4) for f in ('north', 'south', 'east', 'west')} | {'up': T(3), 'down': T(2)}
        o.cubo((x - t / 2, y - t / 2, z - t / 2), (t, t, t), uv)
        for _ in range(int(r.integers(1, 3))):
            s = t * r.uniform(.3, .6)
            p = np.array([x, y, z]) + r.uniform(-.6, .6, 3) * t
            o.cubo(p - s / 2, (s, s, s), T(int(r.choice([tipo if tipo != 3 else 2, 6]))))
        f = int(r.integers(360))
        an[f'f{i}'] = {'position': [0, f'math.sin(v.t * {r.uniform(30, 60):.0f} + {f}) * 10.0 - 160.0 * (1.0 - v.ab)', 0], 'rotation': [f'v.t * {r.uniform(-22, 22):.0f}', f'v.t * {r.uniform(-30, 30):.0f}', 0], 'scale': f'v.fe * math.clamp(v.t * 1.4 - {r.uniform(0, .6):.2f}, 0.0, 1.0)'}
    entidade('fragmentos', [(g, 'fragmentos', 'solido')], an, 1.8, .8, larg=60, alt=50, off=(0, 8, 0))


# ---------------------------------------------------------------- ECO (imagem fantasma)
def eco():
    g = G('eco'); base(g)
    g.osso('corpo', 'giro', (0, 24, 0), (14, 0, 0)).caixa((-4, 12, -2), (8, 12, 4), 16, 16)
    g.osso('cabeca', 'corpo', (0, 24, 0), (-6, 0, 0)).caixa((-4, 24, -4), (8, 8, 8), 0, 0)
    b = g.osso('braco_d', 'corpo', (-5, 22, 0), (-62, 22, 0)); b.caixa((-8, 12, -2), (4, 12, 4), 40, 16)
    b.cubo((-6.5, 11, -30), (1, 3.6, 30), (0, 40, 16, 16))
    g.osso('braco_e', 'corpo', (5, 22, 0), (38, 0, -14)).caixa((4, 12, -2), (4, 12, 4), 32, 48)
    g.osso('perna_d', 'giro', (-1.9, 12, 0), (-34, 0, 0)).caixa((-3.9, 0, -2), (4, 12, 4), 0, 16)
    g.osso('perna_e', 'giro', (1.9, 12, 0), (36, 0, 0)).caixa((-.1, 0, -2), (4, 12, 4), 16, 48)
    entidade('eco', [(g, 'eco', 'fantasma', {'alfa': 'math.clamp(1.0 - v.t / v.dur, 0.0, 1.0) * 0.8'})],
             {'eixo': {'rotation': [0, 0, 0], 'scale': f"{P('escala')} * (0.94 + 0.12 * math.clamp(v.t / v.dur, 0.0, 1.0))"}}, .05, .05, larg=5, alt=5)


# ---------------------------------------------------------------- MANTO (escudo)
def escudo():
    C = (0, 16, 0)
    g = G('escudo', 128, 128); base(g); esfera(g, 'giro', 'bolha', 27, 12, 6, lambda i, j: (i % 4 * 32, j % 4 * 32, 32, 32), C)
    p = G('escudo_placas'); base(p)
    for k in range(2):
        o = p.osso(f'placas{k}', 'giro', C)
        for i in range(4):
            y = 90 * i + 45 * k
            d = direcao(y, 12 if k else -16) * 31
            m = np.array(C) + d
            o.cubo(m - np.array([5, 7, .8]), (10, 14, 1.6), {'north': (32, 32, 32, 32), 'south': (32, 32, 32, 32), 'east': (50, 0, 8, 16), 'west': (50, 0, 8, 16), 'up': (50, 0, 8, 8), 'down': (50, 0, 8, 8)}, m, (12 if k else -16, y, 0))
    entidade('escudo', [(p, 'pilar', 'solido'), (g, 'hex', 'brilho', {'uv': ['v.t * 0.03', 'v.t * 0.05']})], {
        'placas0': {'rotation': [0, 'v.t * 80.0', 0]}, 'placas1': {'rotation': [0, 'v.t * -110.0', 0]}, 'bolha': {'scale': '1.0 + math.sin(v.t * 160.0) * 0.025'}}, .5, .3, larg=8, alt=8)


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
    entidade('explosao', [(k, 'nucleo', 'solido'), (s, 'raio', 'solido'), (g, 'energia_alfa', 'fantasma', {'alfa': A}), (n, 'anel_alfa', 'fantasma', {'alfa': A})], an, .05, .05, pre, larg=120, alt=120)


# ---------------------------------------------------------------- TRONO DO VAZIO
def trono():
    PED, RUN, EN, OLHO = (32, 16, 16, 16), (0, 0, 32, 64), (50, 0, 12, 32), (32, 32, 32, 32)
    g = G('trono'); o = base(g)
    o.cubo((-60, -40, -60), (120, 46, 110), PED).cubo((-48, 6, -44), (96, 8, 90), PED).cubo((-38, 14, -30), (76, 8, 72), PED)
    o.cubo((-60.5, 4, -60.5), (121, 1.6, 111), EN).cubo((-48.5, 12, -44.5), (97, 1.4, 91), EN)
    o.cubo((-18, 22, -14), (36, 14, 34), PED).cubo((-17, 36, -13), (34, 3, 30), EN)
    for s in (-1, 1):
        o.cubo((s * 22 - 4, 22, -16), (8, 30, 36), RUN).cubo((s * 22 - 5, 50, -18), (10, 5, 40), PED)
        o.cubo((s * 24 - 5, 22, 16), (10, 120, 10), RUN, None, (0, 0, s * -5))
        o.cubo((s * 34 - 3, 60, 18), (6, 110, 6), PED, None, (0, 0, s * -13)).cubo((s * 48 - 2.5, 70, 20), (5, 84, 5), PED, None, (0, 0, s * -24))
        o.cubo((s * 34 - 1, 66, 16.6), (2, 96, 1.6), EN, (s * 34, 115, 21), (0, 0, s * -13))
    o.cubo((-20, 36, 16), (40, 92, 8), RUN).cubo((-14, 128, 16), (28, 22, 8), PED).cubo((-7, 150, 17), (14, 26, 6), PED).cubo((-2.5, 176, 18), (5, 22, 4), EN)
    g.osso('olho', 'giro', (0, 118, 14)).plano(40, 40, OLHO, (0, 118, 13)).plano(40, 40, OLHO, (0, 118, 26))
    h = G('trono_halo', 256, 256); base(h); h.osso('aur', 'giro', (0, 118, 34)).plano(230, 230, (0, 0, 256, 256), (0, 118, 34))
    entidade('trono', [(g, 'pilar', 'solido'), (h, 'circulo_1', 'brilho')], {
        'desl': {'position': [0, f"-240.0 * {P('escala')} * (1.0 - v.ab * v.fe)", 0]}, 'eixo': {'rotation': [0, 0, 0], 'scale': P('escala')},
        'olho': {'scale': [1, 'math.mod(v.t, 4.0) > 3.8 ? 0.1 : 1.0', 1]}, 'aur': {'rotation': [0, 0, 'v.t * 16.0']}}, 1.6, .8, larg=30, alt=50, off=(0, 8, 0))


# ---------------------------------------------------------------- DISFARCES: CASA E ARVORE
def disfarces():
    T = lambda i: (i % 4 * 16, i // 4 * 16, 16, 16)
    TAB, TORA, TOPO, FOLHA, PEDRA, PORTA_C, PORTA_B, JANELA, TELHA, TERRA, FLOR, FOGO = (T(i) for i in range(12))
    pop = {'eixo': {'rotation': [0, 0, 0], 'scale': [f"{P('escala')} * v.k2 * (2.0 - v.k2)", f"{P('escala')} * v.k2", f"{P('escala')} * v.k2 * (2.0 - v.k2)"]}}
    # surge "quicando" como bloco colocado com forca
    pre = ['v.k2 = v.t < 0.45 ? math.sin(v.t / 0.45 * 90.0) * 1.0 + math.sin(v.t / 0.45 * 180.0) * 0.18 : 1.0;', 'v.k2 = v.k2 * v.fe;']
    TOR = {f: TORA for f in ('north', 'south', 'east', 'west')} | {'up': TOPO, 'down': TOPO}
    g = G('casa'); o = base(g)
    B = 16
    for x in range(5):                       # paredes bloco a bloco (textura nunca estica)
        for z in range(5):
            if 0 < x < 4 and 0 < z < 4:
                continue
            canto = x in (0, 4) and z in (0, 4)
            for y in range(4):
                p = ((x - 2.5) * B, y * B, (z - 2.5) * B)
                if z == 0 and x == 2 and y < 2:
                    o.cubo((p[0], p[1], p[2] + 1), (16, 16, 3), PORTA_B if y == 0 else PORTA_C)
                    continue
                jan = y == 2 and not canto and ((z in (0, 4) and x in (1, 3)) or (x in (0, 4) and z == 2))
                if jan and z in (0, 4):
                    o.cubo((p[0], p[1], p[2] + 5), (16, 16, 6), JANELA)
                elif jan:
                    o.cubo((p[0] + 5, p[1], p[2]), (6, 16, 16), JANELA)
                else:
                    o.cubo(p, (16, 16, 16), TOR if canto else (PEDRA if y == 0 else TAB))
    for k in range(4):                       # telhado em degraus, com beiral
        for s_ in (-1, 1):
            if k == 3 and s_ == 1:
                continue
            for z in range(7):
                x0 = -56 + k * 16 if s_ < 0 else 40 - k * 16
                x0 = -8 if k == 3 else x0
                o.cubo((x0, 56 + k * 12, (z - 3.5) * B), (16, 12, 16), TELHA)
    for z in (0, 4):                         # empenas
        for k in range(3):
            n = 5 - 2 * k
            for i in range(n):
                o.cubo(((i - n / 2) * B, 64 + k * 12, (z - 2.5) * B + 1), (16, 12, 14), TAB)
    for y in range(4):                       # chamine
        o.cubo((14, 72 + y * 12, 12), (12, 12, 12), PEDRA)
    o.cubo((16, 118, 14), (8, 4, 8), FOGO)
    for sx in (-1, 1):                       # canteiros e lampioes
        o.cubo((sx * 24 - 8, 0, -52), (16, 8, 10), TERRA).plano(16, 14, FLOR, (sx * 24, 15, -47))
        o.cubo((sx * 13 - 2.5, 27, -45), (5, 7, 5), FOGO)
    entidade('casa', [(g, 'disfarces', 'normal')], pop, .1, .25, pre, larg=10, alt=10, off=(0, 4, 0))
    g = G('arvore'); o = base(g)
    for y in range(5):
        o.cubo((-8, y * B, -8), (16, 16, 16), TOR)
    r = np.random.default_rng(8)
    copa = g.osso('copa', 'giro', (0, 56, 0))
    for y, R in ((3, 2), (4, 2), (5, 1), (6, 1)):
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                if (x, z) == (0, 0) and y < 5:
                    continue
                if abs(x) == R and abs(z) == R and (y == 6 or r.random() < .55):
                    continue
                if R == 2 and max(abs(x), abs(z)) < 2 and y == 3:
                    pass
                copa.cubo((x * B - 8, y * B, z * B - 8), (16, 16, 16), FOLHA)
    entidade('arvore', [(g, 'disfarces', 'normal')], {**pop, 'copa': {'rotation': ['math.sin(v.t * 50.0) * 0.6', 0, 'math.cos(v.t * 41.0) * 0.6']}}, .1, .25, pre, larg=10, alt=10, off=(0, 4, 0))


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


# ---------------------------------------------------------------- ANIMACOES DO JOGADOR
def portao():
    """Portao duplo da muralha: 5 blocos de largura x 7 de altura, arco gotico, estandartes e olho que se divide ao abrir."""
    OURO, MET, ENE, PED = (160, 0, 32, 32), (192, 0, 32, 32), (224, 0, 32, 32), (160, 32, 32, 32)
    g = G('portao', 256, 256); base(g)
    lz = G('portao_luz', 256, 256); base(lz)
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
    b = G('portao_brilho', 256, 256); base(b)
    b.osso('selo_a', 'giro', (0, 137, -33)).plano(84, 84, (0, 0, 256, 256), (0, 137, -33)); b.osso('selo_b', 'giro', (0, 137, 33)).plano(84, 84, (0, 0, 256, 256), (0, 137, 33))
    an['selo_a'] = {'rotation': [0, 0, 'q.life_time * 20.0'], 'scale': '0.92 + math.sin(q.life_time * 110.0) * 0.05 + v.p2 * 0.35'}
    an['selo_b'] = {'rotation': [0, 0, 'q.life_time * -20.0'], 'scale': '0.92 + math.sin(q.life_time * 110.0) * 0.05 + v.p2 * 0.35'}
    AB = f"q.property('{NS}:aberto')"
    entidade('portao', [(g, 'portao', 'normal'), (lz, 'portao_luz', 'solido'), (b, 'circulo_1', 'brilho')], an, .8, .8,
             [f'v.p = math.clamp(v.p + ({AB} ? q.delta_time : -q.delta_time) / 1.3, 0.0, 1.0);', 'v.p2 = v.p * v.p * (3.0 - 2.0 * v.p);'], larg=16, alt=20, off=(0, 6, 0))
    d = ENTS['portao']['minecraft:client_entity']['description']
    d['scripts']['initialize'].append(f'v.p = {AB} ? 1.0 : 0.0;')
    # a muralha nao usa as propriedades de efeito: so 'yaw' e 'aberto'
    d['scripts']['pre_animation'] = [x for x in d['scripts']['pre_animation'] if x.startswith('v.p')]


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
    an('corte_ceu', 1.1, {I: {'rotation': {0: (0, 0, 0), .25: (20, 0, 0), .42: (96, 0, 0), .7: (92, 0, 0), 1.1: (0, 0, 0)}}, D: {'rotation': {0: (30, 0, 0), .25: (55, 30, 0), .42: (-190, -10, 0), .7: (-178, 0, 0), 1.1: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .25: (30, 0, -20), .42: (-40, 0, -50), .7: (-36, 0, -48), 1.1: (0, 0, 0)}},
                          C: {'rotation': {0: (0, 0, 0), .25: (18, 34, 0), .42: (-14, -18, 0), .7: (-12, -14, 0), 1.1: (0, 0, 0)}}, H: {'rotation': {0: (0, 0, 0), .42: (-26, 0, 0), .7: (-26, 0, 0), 1.1: (0, 0, 0)}}})
    an('invocar', 1.3, {E_: {'rotation': {0: (0, 0, 0), .25: (-95, 20, 0), 1: (-92, 12, 0), 1.3: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .25: (20, 0, 40), 1: (20, 0, 42), 1.3: (0, 0, 0)}}, C: {'rotation': {0: (0, 0, 0), .25: (6, -26, 0), 1: (6, -24, 0), 1.3: (0, 0, 0)}}})
    an('mil_cortes', 2.6, {I: {'rotation': {0: (0, 0, 0), .15: (80, 0, 0), 2.45: (80, 0, 0), 2.6: (0, 0, 0)}}, D: {'rotation': {0: (-60, 0, 0), .15: (-120, 60, 0), 2.3: (-120, 60, 0), 2.45: (-40, -60, 0), 2.6: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .15: (-20, 0, -70), 2.3: (-20, 0, -70), 2.6: (0, 0, 0)}},
                           R: {'rotation': {0: (0, 0, 0), .15: (0, -30, 0), 2.3: (0, 1770, 0), 2.6: (0, 1800, 0)}}, C: {'rotation': {0: (0, 0, 0), .15: (16, 0, 0), 2.3: (16, 0, 0), 2.6: (0, 0, 0)}}})
    an('nucleo', 1.4, {I: {'rotation': {0: (0, 0, 0), .4: (100, 0, 0), .9: (100, 0, 0), 1.05: (30, 0, 0), 1.4: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .4: (-165, 0, -22), .9: (-165, 0, -22), 1.05: (-70, 0, 0), 1.4: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .4: (-165, 0, 22), .9: (-165, 0, 22), 1.05: (-85, 0, 0), 1.4: (0, 0, 0)}}, H: {'rotation': {0: (0, 0, 0), .4: (-22, 0, 0), .9: (-22, 0, 0), 1.4: (0, 0, 0)}}})
    an('passo', .55, {I: {'rotation': {0: (40, 0, 0), .18: (40, 0, 0), .55: (0, 0, 0)}}, D: {'rotation': {0: (50, 0, 20), .18: (60, 0, 30), .55: (0, 0, 0)}}, E_: {'rotation': {0: (40, 0, -20), .18: (50, 0, -30), .55: (0, 0, 0)}}, C: {'rotation': {0: (34, 0, 0), .18: (30, 0, 0), .55: (0, 0, 0)}}, PD: {'rotation': {0: (-40, 0, 0), .55: (0, 0, 0)}}, PE: {'rotation': {0: (46, 0, 0), .55: (0, 0, 0)}}})
    an('manto', 1.0, {I: {'rotation': {0: (0, 0, 0), .5: (70, 0, 0), .8: (70, 0, 0), 1: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .22: (-80, -45, 0), .5: (-30, 0, 78), .8: (-26, 0, 70), 1: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .22: (-80, 45, 0), .5: (-30, 0, -78), .8: (-26, 0, -70), 1: (0, 0, 0)}}})
    an('chuva', 1.5, {I: {'rotation': {0: (0, 0, 0), .3: (104, 0, 0), .85: (104, 0, 0), 1.05: (40, 0, 0), 1.5: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .3: (-178, 0, -8), .85: (-176, 0, -8), 1.05: (-40, 0, 0), 1.5: (0, 0, 0)}}, C: {'rotation': {0: (0, 0, 0), .3: (-10, 0, 0), .85: (-10, 0, 0), 1.05: (20, 0, 0), 1.5: (0, 0, 0)}}, H: {'rotation': {0: (0, 0, 0), .3: (-30, 0, 0), .85: (-30, 0, 0), 1.5: (0, 0, 0)}}})
    an('divisor', 1.0, {I: {'rotation': {0: (0, 0, 0), .28: (60, 0, 0), .42: (62, 0, 0), .75: (62, 0, 0), 1: (0, 0, 0)}}, D: {'rotation': {0: (-120, 0, 0), .28: (-205, 0, -8), .42: (-28, 0, 0), .75: (-22, 0, 0), 1: (0, 0, 0)}}, E_: {'rotation': {0: (-120, 0, 0), .28: (-200, 0, 10), .42: (-32, 18, 0), .75: (-28, 18, 0), 1: (0, 0, 0)}}, C: {'rotation': {0: (0, 0, 0), .28: (-18, 0, 0), .42: (38, 0, 0), .75: (34, 0, 0), 1: (0, 0, 0)}}, PD: {'rotation': {0: (0, 0, 0), .42: (30, 0, 0), .75: (30, 0, 0), 1: (0, 0, 0)}}, PE: {'rotation': {0: (0, 0, 0), .42: (-34, 0, 0), .75: (-34, 0, 0), 1: (0, 0, 0)}}})
    an('dominio', 3.2, {I: {'rotation': {0: (0, 0, 0), .5: (-20, 0, 0), 1.0: (106, 0, 0), 2.4: (106, 0, 0), 2.6: (50, 0, 0), 2.9: (50, 0, 0), 3.2: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .5: (-60, 30, 0), 1.0: (-184, 0, -4), 2.4: (-182, 0, -4), 2.6: (-50, 0, 0), 2.9: (-46, 0, 0), 3.2: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .5: (-60, -20, 0), 1.0: (-30, 0, -50), 2.4: (-34, 0, -58), 2.6: (0, 0, -20), 3.2: (0, 0, 0)}},
                        H: {'rotation': {0: (0, 0, 0), .5: (22, 0, 0), 1.0: (-24, 0, 0), 2.4: (-24, 0, 0), 2.6: (8, 0, 0), 3.2: (0, 0, 0)}}, C: {'rotation': {0: (0, 0, 0), 1.0: (-8, 0, 0), 2.4: (-8, 0, 0), 2.6: (18, 0, 0), 2.9: (16, 0, 0), 3.2: (0, 0, 0)}},
                        R: {'position': {0: (0, 0, 0), 1.0: (0, 5, 0), 2.4: (0, 7, 0), 2.6: (0, 0, 0), 3.2: (0, 0, 0)}}})
    an('apocalipse', 9.6, {I: {'rotation': {0: (0, 0, 0), .8: (106, 0, 0), 7.2: (106, 0, 0), 7.8: (84, 0, 0), 9.0: (84, 0, 0), 9.6: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .8: (-182, 0, -4), 7.2: (-182, 0, -4), 7.8: (-96, 88, 0), 8.0: (-96, 92, 0), 8.3: (-96, -88, 0), 9.0: (-90, -84, 0), 9.6: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .8: (-40, 0, -62), 7.2: (-46, 0, -70), 7.8: (-80, 60, 0), 8.3: (10, 0, -40), 9.6: (0, 0, 0)}},
                           C: {'rotation': {0: (0, 0, 0), .8: (-10, 0, 0), 7.2: (-10, 0, 0), 7.8: (4, 44, 0), 8.0: (4, 46, 0), 8.3: (8, -46, 0), 9.0: (8, -42, 0), 9.6: (0, 0, 0)}}, H: {'rotation': {0: (0, 0, 0), .8: (-30, 0, 0), 7.0: (-30, 0, 0), 7.6: (0, 0, 0), 9.6: (0, 0, 0)}},
                           R: {'position': {0: (0, 0, 0), 1.2: (0, 8, 0), 7.2: (0, 10, 0), 7.8: (0, 3, 0), 9.6: (0, 0, 0)}}, PD: {'rotation': {0: (0, 0, 0), 1.2: (12, 0, 4), 7.2: (12, 0, 4), 7.8: (34, 0, 0), 9.0: (34, 0, 0), 9.6: (0, 0, 0)}}, PE: {'rotation': {0: (0, 0, 0), 1.2: (-8, 0, -4), 7.2: (-8, 0, -4), 7.8: (-34, 0, 0), 9.0: (-34, 0, 0), 9.6: (0, 0, 0)}}})


    an('muralha', 1.6, {I: {'rotation': {0: (0, 0, 0), .4: (110, 0, 0), .6: (150, 0, 0), 1.3: (148, 0, 0), 1.6: (0, 0, 0)}}, D: {'rotation': {0: (0, 0, 0), .4: (-190, 0, 14), .6: (-52, -24, 0), 1.3: (-50, -24, 0), 1.6: (0, 0, 0)}}, E_: {'rotation': {0: (0, 0, 0), .4: (-190, 0, -14), .6: (-52, 24, 0), 1.3: (-50, 24, 0), 1.6: (0, 0, 0)}},
                        C: {'rotation': {0: (0, 0, 0), .4: (-10, 0, 0), .6: (20, 0, 0), 1.3: (18, 0, 0), 1.6: (0, 0, 0)}}, R: {'position': {0: (0, 0, 0), .4: (0, 3, 0), .6: (0, -2, 0), 1.3: (0, -2, 0), 1.6: (0, 0, 0)}}})

    # some com o corpo (disfarce): escala zero no osso raiz leva junto armadura e katana
    ANIMS[f'animation.{NS}.j.sumir'] = {'loop': True, 'bones': {'root': {'scale': 0.0}}}


def gravar(cam, obj):
    os.makedirs(os.path.dirname(cam), exist_ok=True)
    with open(cam, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')


def gerar(rp):
    for d in (GEOS, ANIMS, ENTS, RCS):
        d.clear()
    for f in (fenda, portal, laminas, onda, nucleo, cupula, circulo, pilar, fragmentos, eco, escudo, milcortes, raio, explosao, trono, disfarces, portao):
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
