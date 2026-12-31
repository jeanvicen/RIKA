"""Servos, maldicao, deuses, avatar e os efeitos feitos de petalas."""
import math, random
from geo import *
from vestes import fita, onda, petalas_soltas, asas, VEL
AND = "math.min(q.modified_move_speed,1)"
def passo(amp, fase, k=38): return f"math.sin(q.modified_distance_moved*{k}+{fase})*{amp}*{AND}"
SOCO = "math.sin(math.clamp(v.attack_time,0,1)*180)"   # nas entidades; na peca vestida o montar troca por v.nj_s
OLHA = {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}

def tufo(g, o, c, r, n, seed=1, t=('petalas', 'petalas_claras'), chato=.8):
    """nuvem de petalas: blocos girados em volta de um centro"""
    R = random.Random(seed)
    for i in range(n):
        a, b = R.random() * 6.28, R.random(); d = r * (.35 + .55 * b); p = (c[0] + math.cos(a) * d, c[1] + (R.random() - .5) * r * chato * 1.3, c[2] + math.sin(a) * d); s = r * R.uniform(.55, .95)
        g.centro(o, p, (s, s * .8, s), t[i % len(t)], rot=(R.uniform(-40, 40), R.uniform(0, 90), R.uniform(-40, 40)))
def galhada(g, o, base, s, tam=1., t='casca', flores=True):
    """chifre de galho de cerejeira: cada pedaco comeca onde o outro termina"""
    P = lambda x, y, z: (base[0] + s * x * tam, base[1] + y * tam, base[2] + z * tam)
    r, a, b, c, d, e, f = P(0, -.6, 0), P(2.6, 5.6, 1), P(3.4, 11, 3.2), P(6.6, 16, 3.6), P(7, 8.8, -1.4), P(1, 16.4, 5.4), P(9.4, 12.6, -1)
    for p, q, esp in ((r, a, 1.7), (a, b, 1.35), (b, c, 1), (a, d, 1.1), (b, e, .9), (d, f, .8)): g.haste(o, p, q, esp * tam, t)
    if flores:
        for i, (p, k) in enumerate(((c, 3.6), (e, 3.2), (f, 3), (d, 2.6), (b, 2.6))): g.centro(o, p, (k * tam, k * tam, .02), 'flor', rot=(0, i * 40, 0)); g.centro(o, p, (k * tam, .02, k * tam), 'flor', rot=(18, i * 30, 0)); g.centro(o, p, (k * tam * .5,) * 3, 'petalas_claras', rot=(20, i * 25, 30))

def guerreiro(g, an, pai, bracos=((0, 0),), faces=1, arma='katana', t=None, capa=True, mascara='mascara', elmo='laca', cabelo=True, base='pano', saia=True, nu=False, pre=''):
    """samurai de proporcao alta (52 unidades). bracos: lista de (desce, abre)"""
    P = lambda n: pre + n; T_ = t or {}; q = lambda n: T_.get(n, n)
    g.osso(P('quadril'), pai, (0, 23, 0)); g.osso(P('tronco'), P('quadril'), (0, 23, 0)); an[P('tronco')] = {"rotation": [f"math.sin(q.life_time*70)*1.2+{SOCO}*8", f"{SOCO}*-14", 0]}
    for s, n in ((-1, 'd'), (1, 'e')):
        a = g.osso(P('perna_' + n), P('quadril'), (s * 3.2, 23, 0)); b = g.osso(P('canela_' + n), a, (s * 3.4, 12, 0)); g.cubo(a, (s * 3.3 - 2.6, 11.5, -2.8), (5.2, 11.5, 5.6), q(base)); g.cubo(a, (s * 3.3 - 3, 13, -3.4), (6, 7.5, 1.2), q('laca')); g.cubo(b, (s * 3.4 - 2.2, 1.5, -2.3), (4.4, 10.8, 4.6), q('pano_petala')); g.cubo(b, (s * 3.4 - 2.5, 3, -3), (5, 8, 1.4), q('laca')); g.cubo(b, (s * 3.4 - 2.4, 0, -4.2), (4.8, 2, 7), 'palha')
        an[a] = {"rotation": [passo(34, 180 if s < 0 else 0), 0, s * -3]}; an[b] = {"rotation": [f"math.max(0,{passo(30, 270 if s < 0 else 90)})", 0, 0]}
    g.cubo(P('quadril'), (-5.6, 21, -3.6), (11.2, 3.6, 7.2), q('obi'))
    if saia:
        for i, (x, z, ry, w) in enumerate(((0, -3.8, 0, 5), (-4.4, -3.4, 25, 4.6), (4.4, -3.4, -25, 4.6), (-5.8, .4, 90, 6), (5.8, .4, -90, 6), (0, 3.8, 180, 6))):
            o = g.osso(P(f'saia{i}'), P('quadril'), (x, 22, z), (0, ry, 0)); [g.cubo(o, (x - w / 2 - .1 * k, 18.6 - k * 3, z - .5 - k * .12), (w + .2 * k, 3.6, .9), q('laca')) for k in range(3)]; g.cubo(o, (x - w / 2 - .3, 11.8, z - .7), (w + .6, 1.1, 1), 'ouro'); an[o] = {"rotation": [f"-8-math.abs({passo(16, i * 60)})", 0, 0]}
    g.cubo(P('tronco'), (-5.4, 23.5, -3.4), (10.8, 8, 6.8), 'porcelana' if nu else q(base)); g.cubo(P('tronco'), (-6.6, 30.5, -4), (13.2, 9.5, 8), 'porcelana' if nu else q(base))
    if not nu:
        for i in range(4): g.cubo(P('tronco'), (-6.2 + (.5 if i < 2 else 0), 24 + i * 3.6, -4.6), (12.4 - (1 if i < 2 else 0), 3.9, 1.4), q('laca'))
        g.cubo(P('tronco'), (-6.2, 25, 3.2), (12.4, 14, 1.2), q('laca')); g.centro(P('tronco'), (0, 35, -5.1), (5, 5, .4), 'ouro'); g.centro(P('tronco'), (0, 35, -5.4), (4.2, 4.2, .2), 'flor')
    else: [g.cubo(P('tronco'), (-1.6, 24, -4.3), (3.2, 15, .5), q('pano_petala'), rot=(0, 0, s * 28)) for s in (1,)]; g.centro(P('tronco'), (0, 33.5, -4.3), (8, 1.2, .5), 'ouro'); g.centro(P('tronco'), (0, 32, -4.5), (2, 2, .4), 'flor')
    for bi, (dy, ab) in enumerate(bracos):
        for s, n in ((-1, 'd'), (1, 'e')):
            k = f'{n}{bi}'; y = 38 - dy; a = g.osso(P('braco_' + k), P('tronco'), (s * 7, y, .6 * bi), (0, 0, s * ab)); b = g.osso(P('ante_' + k), a, (s * 8.6, y - 10, .6 * bi)); m = 'porcelana' if nu else q(base)
            g.cubo(a, (s * 8.6 - 2, y - 10, -2 + .6 * bi), (4, 11.4, 4), m); g.cubo(b, (s * 8.6 - 1.9, y - 20, -1.9 + .6 * bi), (3.8, 10.4, 3.8), m); g.cubo(b, (s * 8.6 - 2.3, y - 18.5, -2.4 + .6 * bi), (4.6, 6.5, 4.8), 'ouro' if nu else q('laca')); g.cubo(b, (s * 8.6 - 1.7, y - 23, -1.8 + .6 * bi), (3.4, 3.2, 3.6), 'porcelana')
            if bi == 0 and not nu: [g.cubo(a, (s * 9.6 - 2.6 + s * i * .4, y - 1 - i * 2.4, -3.6 - i * .15), (5.2, 2.8, 7.2 + i * .3), q('laca'), rot=(0, 0, s * (22 - i * 6)), piv=(s * 7, y + 1, 0)) for i in range(3)]; g.centro(a, (s * 9.4, y + 2.4, 0), (5, 1, 7), 'ouro', rot=(0, 0, s * 24))
            f = bi * 63 + (0 if s < 0 else 90); gol = f"-{SOCO}*{95 if s < 0 else 70}" if bi % 2 == 0 or s < 0 else f"-{SOCO}*60"
            an[a] = {"rotation": [f"-14-{bi * 9}+{passo(24, f + (0 if s < 0 else 90))}+math.sin(q.life_time*65+{f})*4{gol}", 0, f"math.sin(q.life_time*55+{f})*3"]}; an[b] = {"rotation": [f"-{34 + bi * 8}-math.sin(q.life_time*65+{f})*4", 0, 0]}
            tipo = arma[(bi * 2 + (0 if s < 0 else 1)) % len(arma)] if isinstance(arma, (list, tuple)) else (arma if s < 0 else None); h = (s * 8.6, y - 21.5, .6 * bi)
            if tipo == 'katana':
                w = g.osso(P('arma_' + k), b, h, (68, 0, 0)); g.centro(w, h, (1.4, 7, 1.8), 'punho'); g.centro(w, (h[0], h[1] + 3.8, h[2]), (3.4, .8, 3.4), 'ouro'); y0 = h[1] + 4; ant = w
                for i in range(6): e = g.osso(P(f'gume_{k}{i}'), ant, (h[0], y0, h[2]), (2.4, 0, 0)); g.cubo(e, (h[0] - .4, y0, h[2] - 1.2), (.8, 4.4, 2.4 if i < 5 else 1.6), 'aco', f={'east': 'lamina_sakura', 'west': 'lamina_sakura'}); g.cubo(e, (h[0] - .2, y0, h[2] - 1.5), (.4, 4.4, .5), 'luz_rosa'); y0 += 4.3; ant = e
            elif tipo == 'arco':
                w = g.osso(P('arma_' + k), b, h, (90, 0, 0))
                for sg in (-1, 1): g.cubo(w, (h[0] - .6, h[1] - (0 if sg > 0 else 9), h[2] - .6), (1.2, 9, 1.2), 'casca_flor', rot=(sg * 14, 0, 0), piv=h); p = (h[0], h[1] + sg * 8.7, h[2] + 2.1); g.cubo(w, (p[0] - .5, p[1] - (0 if sg > 0 else 6), p[2] - .5), (1, 6, 1), 'casca_flor', rot=(sg * 34, 0, 0), piv=p)
                g.centro(w, (h[0], h[1], h[2] + 4.6), (.2, 27, .2), 'luz_branca')
            elif tipo == 'flor': c = (h[0], h[1] - 3, h[2]); g.centro(b, c, (6, .02, 6), 'flor'); g.centro(b, (c[0], c[1] - .8, c[2]), (4, .02, 4), 'flor', rot=(0, 36, 0)); g.centro(b, (c[0], c[1] - 1.6, c[2]), (1.4, 1.4, 1.4), 'luz_rosa')
            elif tipo == 'leque': w = g.osso(P('arma_' + k), b, h, (60, 0, 0)); [g.cubo(w, (h[0] - 1.3, h[1], h[2] - .1 + i * .05), (2.6, 9, .1), 'petalas_claras' if i % 2 else 'petalas', rot=(0, 0, -60 + i * 20), piv=h) for i in range(7)]
    cab = g.osso(P('cabeca'), P('tronco'), (0, 40, 0)); an[cab] = OLHA; g.cubo(P('tronco'), (-1.8, 39.5, -1.8), (3.6, 2, 3.6), 'porcelana')
    g.cubo(cab, (-4, 41, -4), (8, 8.6, 8), 'porcelana', f={'north': mascara})
    if faces == 3: g.cubo(cab, (-6.6, 41.4, -2.6), (3, 7.6, 6.4), 'porcelana', f={'west': mascara, 'east': None}); g.cubo(cab, (3.6, 41.4, -2.6), (3, 7.6, 6.4), 'porcelana', f={'east': mascara, 'west': None})
    if elmo: g.cubo(cab, (-4.6, 47.4, -4.6), (9.2, 3, 9.2), q(elmo)); g.cubo(cab, (-3.4, 50, -3.4), (6.8, 1.6, 6.8), q(elmo)); [g.cubo(cab, (s * 5 - .5, 43.6, -2.2), (1, 5, 6.6), q(elmo), rot=(0, 0, s * 16)) for s in (-1, 1)]; g.cubo(cab, (-4.8, 43, 4), (9.6, 5, 1), q(elmo), rot=(16, 0, 0)); [g.cubo(cab, (s * 1.2 - .6, 49, -5.2), (1.2, 7, .8), 'ouro', rot=(0, 0, s * -34), piv=(s * 1.2, 49, -5)) for s in (-1, 1)]; g.centro(cab, (0, 49.4, -5.2), (3, 3, .4), 'flor')
    if cabelo: [fita(g, an, P(f'cabelo{i}_'), cab, (x, 46.5, 4.4), 3.4, 5, 5, ['pelo', 'pelo', 'petalas_claras', 'petalas', 'penugem'], 5, 70, i * 60, 8, 20, 16, 3, .8, 3.8, (i - 1) * 6) for i, x in enumerate((-2.6, 0, 2.6))]
    if capa: [fita(g, an, P(f'capa{i}_'), P('tronco'), (x, 39.4, 5), 6, 6, 5.6, ['pano', 'pano', 'pano_petala', 'pano_petala', 'barra', 'penugem'], 5, 72, i * 55, 8, 26, 20, 2, .5, 8.4, (i - 1) * 4) for i, x in enumerate((-5.4, 0, 5.4))]

# ---------- quadrupedes ----------
def quadrupede(pos, nome, corpo, perna, pescoco, cabeca, t, cauda, larg=5, pata=2.8, crina=None, orelha=None, focinho=None, chifre=False, extra=None):
    g = Geo(nome, pos, larg, 4, 1); an = {}; w, h, d = corpo; ph = perna; y = ph + h / 2; T1, T2, T3 = t
    g.osso('raiz'); g.osso('corpo', 'raiz', (0, y, 0)); g.centro('corpo', (0, y, -d * .2), (w + .8, h + 1, d * .56), T1); g.centro('corpo', (0, y - .3, d * .26), (w, h, d * .5), T1); g.centro('corpo', (0, y - h * .45, 0), (w * .7, h * .3, d * .85), T2); an['corpo'] = {"position": [0, f"math.abs({passo(1.2, 0)})", 0], "rotation": [passo(2.5, 45), 0, 0]}
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = sx * (w / 2 - pata * .35), sz * (d / 2 - pata * .7); a = g.osso(f'perna{i}', 'corpo', (x, y - h * .1, z)); b = g.osso(f'pe{i}', a, (x, ph * .52, z)); g.cubo(a, (x - pata * .62, ph * .5, z - pata * .75), (pata * 1.24, y - h * .1 - ph * .4, pata * 1.5), T1); g.cubo(b, (x - pata * .42, 0, z - pata * .45), (pata * .84, ph * .56, pata * .9), T2); g.cubo(b, (x - pata * .55, 0, z - pata * .8), (pata * 1.1, pata * .5, pata * 1.35), T3)
        f = (0, 180, 200, 20)[i]; an[a] = {"rotation": [passo(38, f), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{passo(34, f + 90)})", 0, 0]}
    nx, na = pescoco; na = -na; g.osso('pescoco', 'corpo', (0, y + h * .3, -d / 2 + 1), (na, 0, 0)); g.cubo('pescoco', (-w * .32, y + h * .1, -d / 2 - w * .2), (w * .64, nx, w * .7), T1); cy, cz = y + h * .1 + nx, -d / 2
    cw, ch, cd = cabeca; c = g.osso('cabeca', 'pescoco', (0, cy, cz), (-na, 0, 0)); g.cubo(c, (-cw / 2, cy - ch * .4, cz - cd * .7), (cw, ch, cd), T1); an[c] = OLHA; fz = cz - cd * .7
    fl, fa = focinho or (3, 2.6); m = g.osso('boca', c, (0, cy - ch * .2, fz)); g.cubo(c, (-fa / 2, cy - ch * .25, fz - fl), (fa, ch * .42, fl + .2), T2); g.cubo(m, (-fa / 2 + .2, cy - ch * .42, fz - fl + .4), (fa - .4, ch * .2, fl), T2); g.centro(c, (0, cy + ch * .1, fz - fl - .1), (fa * .5, .9, .5), 'carvao'); an[m] = {"rotation": [f"{SOCO}*32", 0, 0]}
    for s in (-1, 1):
        g.centro(c, (s * cw * .3, cy + ch * .28, fz - .1), (1.3, .9, .3), 'olho'); e, el = orelha or (3, 1.6); g.cubo(c, (s * cw * .32 - el / 2, cy + ch * .55, fz + cd * .55), (el, e, .7), T1, rot=(-8, 0, s * 14), piv=(s * cw * .32, cy + ch * .55, fz + cd * .55), f={'north': 'pano_rosa'})
        if chifre: galhada(g, c, (s * cw * .26, cy + ch * .5, fz + cd * .6), s, chifre)
    if crina: [g.centro('pescoco', (0, y + h * .2 + i * nx / crina, -d / 2 + w * .5 + .4), (w * .3 + (i % 2) * .8, nx / crina * 1.5, 3), 'petalas' if i % 2 else 'petalas_claras', rot=(20, 0, i * 25)) for i in range(crina + 1)]
    n, cl, ct = cauda; ant = 'corpo'; yy, zz = y + h * .25, d / 2
    for i in range(n): o = g.osso(f'cauda{i}', ant, (0, yy, zz), (-35 if i == 0 else 8, 0, 0)); k = cl * (1 + (.45 if i == 1 else 0) - i * .12); g.cubo(o, (-k / 2, yy - k / 2, zz - .4), (k, k, ct + .8), T1 if i < n - 1 else 'petalas_claras'); an[o] = {"rotation": [onda(4, 80, -i * 40), onda(9 + i * 4, 110, -i * 45), 0]}; zz += ct; ant = o
    if extra: extra(g, an, y, h, d, w, c, cy)
    petalas_soltas(g, an, 'corpo', (0, y + 2, 0), max(w, d) * .75, 6, tam=1.8, vel=50, alt=4); return g, an
def cavaleiro(pos): g = Geo('cavaleiro', pos, 5, 5, 1.6); an = {}; g.osso('raiz'); guerreiro(g, an, 'raiz'); petalas_soltas(g, an, 'raiz', (0, 26, 0), 13, 6, tam=2); return g, an
def arqueira(pos): g = Geo('arqueira', pos, 5, 5, 1.6); an = {}; g.osso('raiz'); guerreiro(g, an, 'raiz', arma=[None, 'arco'], t={'pano': 'pano_branco', 'pano_petala': 'pano_branco_petala', 'laca': 'laca_rosa', 'barra': 'barra_branco'}, elmo=None, capa=False); [g.cubo('cabeca', (s * 2.6 - 1, 49, -1), (2, 4, 1), 'porcelana', rot=(0, 0, s * 12), f={'north': 'pano_rosa'}) for s in (-1, 1)]; g.cubo('cabeca', (-4.3, 46, -4.3), (8.6, 4, 8.6), 'pelo'); petalas_soltas(g, an, 'raiz', (0, 26, 0), 12, 6, tam=2); return g, an
def golem(pos):
    g = Geo('golem', pos, 7, 7, 2); an = {}; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 22, 0)); an['corpo'] = {"rotation": [f"{SOCO}*14", 0, passo(4, 0)]}
    g.cubo('corpo', (-8, 20, -5.5), (16, 11, 11), 'casca'); g.cubo('corpo', (-11, 30, -7), (22, 14, 14), 'casca'); g.cubo('corpo', (-9, 26, -8), (18, 9, 2), 'casca_flor'); tufo(g, 'corpo', (0, 46, 2), 13, 12, 3); g.centro('corpo', (0, 37, -7.4), (6, 6, .8), 'luz_rosa'); g.centro('corpo', (0, 37, -8), (8, 8, .1), 'flor')
    c = g.osso('cabeca', 'corpo', (0, 42, -6)); g.cubo(c, (-4.5, 38, -12), (9, 9, 7), 'casca_clara'); [g.centro(c, (s * 2.2, 43, -12.2), (2, 1.6, .4), 'olho') for s in (-1, 1)]; g.cubo(c, (-3, 39, -12.3), (6, 1.4, .6), 'boca'); tufo(g, c, (0, 48, -8), 6, 5, 8); [galhada(g, c, (s * 3, 46, -8), s, .8) for s in (-1, 1)]; an[c] = OLHA
    for s, n in ((-1, 'd'), (1, 'e')):
        a = g.osso('braco_' + n, 'corpo', (s * 12, 40, 0)); b = g.osso('ante_' + n, a, (s * 14.5, 25, 0)); g.cubo(a, (s * 14.5 - 3.5, 24, -3.5), (7, 18, 7), 'casca'); tufo(g, a, (s * 14, 42, 0), 6, 5, 5 + s); g.cubo(b, (s * 14.5 - 4.5, 7, -4.5), (9, 18, 9), 'casca_flor'); [g.cubo(b, (s * 14.5 - 4 + i * 3, 3.6, -4.5), (2.4, 4.4, 3), 'casca_clara') for i in range(3)]; an[a] = {"rotation": [f"{passo(26, 0 if s < 0 else 180)}-{SOCO}*110", 0, s * -4]}; an[b] = {"rotation": [f"-12-{SOCO}*20", 0, 0]}
        l = g.osso('perna_' + n, 'raiz', (s * 5, 21, 0)); g.cubo(l, (s * 5 - 3.5, 3, -4), (7, 18, 8), 'casca'); g.cubo(l, (s * 5 - 4.4, 0, -6), (8.8, 4, 11), 'casca_flor'); an[l] = {"rotation": [passo(30, 180 if s < 0 else 0), 0, 0]}
    petalas_soltas(g, an, 'raiz', (0, 34, 0), 20, 8, tam=2.6, vel=40, alt=8); return g, an
def fenix(pos):
    g = Geo('fenix', pos, 8, 5, 1); an = {}; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 12, 0)); an['corpo'] = {"position": [0, "math.sin(q.life_time*160)*1.2", 0]}; g.centro('corpo', (0, 12, 0), (8, 8, 13), 'petalas'); g.centro('corpo', (0, 10.5, -1), (6.4, 6, 10), 'petalas_claras'); g.osso('pescoco', 'corpo', (0, 14, -6), (24, 0, 0)); g.cubo('pescoco', (-2, 13, -8), (4, 8, 4), 'petalas_claras')
    c = g.osso('cabeca', 'pescoco', (0, 20, -6), (-24, 0, 0)); g.centro(c, (0, 22, -6.6), (5, 5, 5.6), 'petalas_claras'); g.cubo(c, (-1, 20.6, -12.6), (2, 1.8, 3.6), 'ouro'); [g.centro(c, (s * 2.6, 22.8, -8), (.3, 1.2, 1.4), 'olho') for s in (-1, 1)]; an[c] = OLHA; [g.cubo(c, (-.2 + (i - 1) * .9, 24, -6), (.4, 7, 2.2), 'petalas' if i % 2 else 'luz_rosa', rot=(28 + i * 12, 0, (i - 1) * 16), piv=(0, 24, -5)) for i in range(3)]
    for s, n in ((-1, 'd'), (1, 'e')):
        a = g.osso('asa_' + n, 'corpo', (s * 3.6, 14.5, -2)); b = g.osso('ponta_' + n, a, (s * 14, 14.5, -2)); X = lambda x0, w: min(s * x0, s * (x0 + w)); g.cubo(a, (X(3.6, 11), 14, -4), (11, 1.4, 4), 'petalas_claras'); g.cubo(b, (X(14, 12), 14, -4), (12, 1.2, 3.4), 'petalas_claras')
        [g.cubo(a, (s * (5 + i * 2.6) - 1.7, 14.4 + i * .02, -1), (3.4, .02, 11 + i), 'pena', rot=(0, s * (2 + i * 3), 0), piv=(s * (5 + i * 2.6), 14.4, -1)) for i in range(4)]; [g.cubo(b, (s * (15 + i * 2.6) - 1.7, 14.42 + i * .02, -1), (3.4, .02, 14 - i * 1.4), 'pena', rot=(0, s * (12 + i * 9), 0), piv=(s * (15 + i * 2.6), 14.4, -1)) for i in range(5)]
        an[a] = {"rotation": [0, 0, f"{-s}*(8+math.sin(q.life_time*420)*38)"]}; an[b] = {"rotation": [0, 0, f"{-s}*(math.sin(q.life_time*420-60)*30)"]}
    for i, x in enumerate((-3, 0, 3)):
        ant = 'corpo'; z = 6
        for k in range(6): o = g.osso(f'cauda{i}_{k}', ant, (x, 12.5, z), (0, 0 if k else x * 5, 0)); g.cubo(o, (x - 1.5, 12.4, z - .3), (3, .5, 5.4), 'petalas_claras' if k % 2 else 'petalas'); an[o] = {"rotation": [onda(6, 130, -k * 45 + i * 50, 3), onda(5, 90, -k * 45 + i * 60), 0]}; z += 5; ant = o
        g.centro(ant, (x, 12.7, z + 1), (5, .02, 5), 'flor')
    petalas_soltas(g, an, 'corpo', (0, 12, 2), 11, 8, tam=2, vel=70, alt=5); return g, an

def cabeca_dragao(g, an, pai, c, k=1.):
    """cabeca oriental: focinho comprido, bigodes, galhada e juba"""
    x, y, z = c; o = g.osso('cabeca', pai, c); an['cabeca'] = OLHA; B = lambda a, b, t, **q: g.cubo(q.pop('o', o), (x + a[0] * k, y + a[1] * k, z + a[2] * k), tuple(v * k for v in b), t, **{**q, **({'piv': tuple(c[i] + q['piv'][i] * k for i in range(3))} if 'piv' in q else {})})
    B((-5, -4, -9), (10, 9, 10), 'escama'); B((-3.6, -2.5, -19), (7, 5, 10.5), 'escama'); B((-4.2, -.4, -20), (8.4, 2.6, 4), 'petalas_escuras'); [B((s * 2 - .7, 1.8, -19.8), (1.4, 1.2, 1.6), 'carvao') for s in (-1, 1)]
    q = g.osso('boca', o, (x, y - 3 * k, z - 6 * k)); B((-3.2, -5, -18), (6.4, 2.2, 12.5), 'ventre', o=q); B((-2.4, -3, -17), (4.8, .3, 11), 'boca', o=q); an['boca'] = {"rotation": [f"8+math.sin(q.life_time*60)*4+{SOCO}*34", 0, 0]}
    for s in (-1, 1):
        [B((s * 3.1 - .4, -4 - (i % 2) * .5, -18.6 + i * 3), (.8, 2.2, .9), 'dente') for i in range(4)]; [B((s * 2.7 - .4, -3.4, -17 + i * 3), (.8, 1.8, .8), 'dente', o=q) for i in range(4)]
        B((s * 4.6 - .5, 1.4, -8.4), (1, 2.2, 3), 'olho'); B((s * 4.4 - 1, 3.4, -9), (2, 1.2, 5), 'petalas', rot=(10, 0, 0)); galhada(g, o, (x + s * 3 * k, y + 4 * k, z - 1 * k), s, .95 * k, 'casca_clara'); B((s * 5 - .6, 1, -1), (1.2, 4, 6), 'pelo', rot=(0, s * 26, 0))
        ant = o; p = [x + s * 3.8 * k, y - .5 * k, z - 18 * k]
        for i in range(5): n = g.osso(f'bigode{s + 1}{i}', ant, p, (0, s * 18 if i else s * -70, 0)); g.cubo(n, (p[0] - .35 * k, p[1] - .35 * k, p[2]), (.7 * k, .7 * k, 4.4 * k), 'petalas_claras'); an[n] = {"rotation": [onda(8, 90, -i * 50), onda(8, 75, -i * 45 + s * 30), 0]}; p = [p[0], p[1], p[2] + 4.2 * k]; ant = n
    for i in range(7): a = -66 + i * 22; B((-2.2, 3 - abs(i - 3) * .3, -.5), (4.4, 7, 4), 'petalas' if i % 2 else 'petalas_claras', rot=(-38, 0, a), piv=(0, 0, 0))
    B((-3, -8, -8), (6, 4, 1.4), 'pelo', rot=(20, 0, 0)); return o
def dragao(pos):
    """dragao de petalas para montar e voar: corpo de serpente com quatro patas e asas"""
    g = Geo('dragao', pos, 24, 12, 3); an = {}; g.osso('raiz'); g.osso('voo', 'raiz', (0, 24, 0)); an['voo'] = {"position": [0, "math.sin(q.life_time*90)*2.5", 0]}; g.osso('meio', 'voo', (0, 24, 0)); g.centro('meio', (0, 24, 0), (15, 15, 20), 'escama'); g.centro('meio', (0, 17.4, 0), (11, 3, 19), 'ventre'); g.centro('meio', (0, 32, 0), (8, 1.6, 9), 'obi'); g.centro('meio', (0, 33, 4), (8, 3, 2), 'ouro')
    def espinha(o, y, z, k): g.cubo(o, (-1, y, z), (2, 5 * k, 4 * k), 'petalas_claras', rot=(-28, 0, 0)); g.cubo(o, (-3 * k, y - .5, z + 1), (6 * k, 1.4, 3), 'petalas')
    espinha('meio', 31, -8, 1); ant, z = 'meio', -9
    for i in range(5): k = 1 - i * .07; o = g.osso(f'pesc{i}', ant, (0, 24 + i * .2, z), (-9 if i < 3 else 8, 0, 0)); w = 13.5 * k; g.cubo(o, (-w / 2, 24 - w / 2, z - 8), (w, w, 8.6), 'escama'); g.cubo(o, (-w * .36, 24 - w / 2 - 1, z - 8), (w * .72, 2, 8.4), 'ventre'); espinha(o, 24 + w / 2 - .4, z - 5, k); an[o] = {"rotation": [onda(3, 85, i * 50), onda(4, 70, i * 50), 0]}; z -= 7.6; ant = o
    cabeca_dragao(g, an, ant, (0, 24.6, z - 1), 1.05); ant, z = 'meio', 9
    for i in range(10): k = 1 - i * .082; o = g.osso(f'cauda{i}', ant, (0, 24, z)); w = 14 * k; g.cubo(o, (-w / 2, 24 - w / 2, z - .6), (w, w, 9), 'escama'); g.cubo(o, (-w * .36, 24 - w / 2 - .8, z), (w * .72, 1.6, 8.6), 'ventre'); espinha(o, 24 + w / 2 - .4, z + 1, k); an[o] = {"rotation": [onda(5, 85, -i * 38), onda(7, 70, -i * 38), 0]}; z += 8.2; ant = o
    for i in range(6): a = i * 60; g.cubo(ant, (-2.6, 24, z - 2), (5.2, 13, .6), 'petalas' if i % 2 else 'petalas_claras', rot=(-68, 0, a), piv=(0, 24, z - 1))
    for j, (zz, pn) in enumerate(((-5, 'meio'), (7, 'cauda0'))):
        for s, n in ((-1, 'd'), (1, 'e')): a = g.osso(f'pata{j}{n}', pn, (s * 6.5, 21, zz), (18, 0, s * 16)); b = g.osso(f'garra{j}{n}', a, (s * 7.5, 12, zz), (-34, 0, 0)); g.cubo(a, (s * 7.5 - 2.6, 11, zz - 2.8), (5.2, 11, 5.6), 'escama'); g.cubo(b, (s * 7.5 - 1.9, 4, zz - 2), (3.8, 9, 4), 'escama'); [g.cubo(b, (s * 7.5 - 2.4 + i * 1.7, 2.6, zz - 5), (1.2, 1.6, 4), 'dente') for i in range(3)]; an[a] = {"rotation": [f"math.sin(q.life_time*80+{j * 90 + (0 if s < 0 else 60)})*9", 0, 0]}
    for s, n in ((-1, 'd'), (1, 'e')):
        a = g.osso('asa_' + n, 'meio', (s * 6, 30, -6)); b = g.osso('ponta_' + n, a, (s * 32, 30, -6)); X = lambda x0, w: min(s * x0, s * (x0 + w)); g.cubo(a, (X(6, 26), 29, -8), (26, 2.6, 3.4), 'casca_flor'); g.cubo(b, (X(32, 30), 29.3, -8), (30, 2, 2.8), 'casca_flor')
        [g.cubo(a, (s * (9 + i * 4.6) - 4, 30 + i * .05, -5), (8, .02, 26 + i * 2), 'pena', rot=(0, s * i * 2, 0), piv=(s * (9 + i * 4.6), 30, -5)) for i in range(6)]; [g.cubo(b, (s * (33 + i * 4.6) - 4, 30.03 + i * .05, -5), (8, .02, 36 - i * 2.4), 'pena', rot=(0, s * (10 + i * 7), 0), piv=(s * (33 + i * 4.6), 30, -5)) for i in range(7)]
        [g.centro(a if i < 4 else b, (s * (8 + i * 7), 30.8, -6.6), (6, 3, 5), 'petalas' if i % 2 else 'petalas_claras', rot=(0, i * 35, 0)) for i in range(7)]; an[a] = {"rotation": [0, 0, f"{-s}*(12+math.sin(q.life_time*190)*28)"]}; an[b] = {"rotation": [0, 0, f"{-s}*(math.sin(q.life_time*190-55)*26)"]}
    petalas_soltas(g, an, 'voo', (0, 26, 6), 30, 12, tam=3.4, vel=45, alt=14); return g, an

def maldicao(pos):
    """a maldicao: um bicho enorme de petalas, so da cintura para cima, com boca que abre a cara inteira"""
    g = Geo('maldicao', pos, 16, 16, 5); an = {}; g.osso('raiz'); g.osso('nuvem', 'raiz', (0, 4, 0)); tufo(g, 'nuvem', (0, 5, 2), 22, 16, 4, ('petalas', 'petalas_escuras', 'petalas_claras'), .5); an['nuvem'] = {"rotation": [0, "q.life_time*14", 0]}
    t = g.osso('tronco', 'raiz', (0, 6, 4)); an[t] = {"rotation": ["10+math.sin(q.life_time*60)*2.5", 0, "math.sin(q.life_time*42)*2"]}; g.cubo(t, (-9, 4, -4), (18, 14, 14), 'petalas_escuras'); g.cubo(t, (-12, 17, -6), (24, 13, 17), 'petalas'); g.cubo(t, (-15, 28, -7), (30, 13, 18), 'petalas'); g.cubo(t, (-8, 14, -7.5), (16, 22, 2), 'petalas_claras'); [g.cubo(t, (-7, 15 + i * 4.4, -8.4), (14, 1.6, 1.6), 'casca_clara') for i in range(5)]
    tufo(g, t, (0, 42, 4), 17, 14, 6); [g.cubo(t, (-1.5, 14 + i * 5, 10.5), (3, 9 + i, 4), 'casca_flor', rot=(-34, 0, 0)) for i in range(6)]
    c = g.osso('cabeca', t, (0, 42, -4)); an[c] = {"rotation": ["-6+math.sin(q.life_time*70)*3", "math.sin(q.life_time*48)*7", "math.sin(q.life_time*37)*3"]}
    g.cubo(c, (-10, 42, -20), (20, 11, 20), 'petalas'); g.cubo(c, (-8.5, 41, -24), (17, 8, 6), 'petalas_claras'); g.cubo(c, (-9, 40.6, -23), (18, 1.6, 20), 'boca'); m = g.osso('mandibula', c, (0, 41, -4)); an[m] = {"rotation": ["16+math.sin(q.life_time*70)*6", 0, 0]}
    g.cubo(m, (-9.6, 34.5, -23), (19.2, 5, 21), 'petalas'); g.cubo(m, (-8.6, 39.2, -22), (17.2, .8, 19), 'boca'); g.cubo(m, (-2.6, 39.6, -25), (5.2, 1.4, 18), 'pano_rosa', rot=(-8, 0, 0))
    for i in range(7): x = -8 + i * 2.67; h = 4.6 if i in (1, 5) else 3; g.cubo(c, (x - .9, 41.4 - h, -23.6), (1.8, h, 1.6), 'dente'); g.cubo(m, (x - .9 + (1 if i < 6 else 0), 39, -22.8), (1.7, 2.6 if i % 2 else 3.6, 1.6), 'dente')
    for s in (-1, 1):
        [g.cubo(c, (s * 8.9 - .7, 41.2 - 3 + (i % 2), -20 + i * 3.6), (1.4, 3, 1.6), 'dente') for i in range(4)]; [g.centro(c, (s * (4.4 + i * 2.4), 49.6 + i * 1.2 - (i == 2) * 3.6, -20.3 - (i == 0) * .2), (3.4 - i * .7, 2 - i * .3, .8), 'olho', rot=(0, 0, s * -14)) for i in range(3)]; g.cubo(c, (s * 5.5 - 3.6, 51.4, -21), (7.2, 1.6, 3), 'petalas_escuras', rot=(0, 0, s * -16)); galhada(g, c, (s * 6, 52, -9), s, 1.7)
    tufo(g, c, (0, 54, -8), 11, 10, 9); [fita(g, an, f'juba{i}_', c, (x, 50, 1), 6, 6, 6, ['petalas', 'petalas_claras', 'petalas', 'petalas_claras', 'penugem', 'penugem'], 7, 62, i * 45, 12, 6, 6, 4, 1.2, 7, (i - 2) * 7) for i, x in enumerate((-9, -4.5, 0, 4.5, 9))]
    for j, (y, esc, dz) in enumerate(((36, 1, 0), (22, .78, 4))):   # quatro bracos compridos com garra
        for s, n in ((-1, 'd'), (1, 'e')):
            k = f'{n}{j}'; x = s * (14 - j * 3); a = g.osso('braco_' + k, t, (x, y, 1 + dz), (-14, 0, s * (52 - j * 8))); b = g.osso('ante_' + k, a, (x + s * 1, y - 20 * esc, 1 + dz), (-62, 0, s * -22)); w = 7 * esc
            g.cubo(a, (x + s - w / 2, y - 20 * esc, 1 + dz - w / 2), (w, 22 * esc, w), 'petalas'); tufo(g, a, (x, y, 1 + dz), 7 * esc, 5, 11 + j); g.cubo(b, (x + s - w * .42, y - 42 * esc, 1 + dz - w * .42), (w * .84, 23 * esc, w * .84), 'petalas_escuras'); [g.cubo(b, (x + s - w * .5, y - (24 + i * 6) * esc, 1 + dz - w * .5), (w, 3 * esc, w), 'petalas_claras') for i in range(3)]
            h = g.osso('mao_' + k, b, (x + s, y - 42 * esc, 1 + dz), (20, 0, 0)); g.cubo(h, (x + s - w * .7, y - 49 * esc, 1 + dz - w * .35), (w * 1.4, 8 * esc, w * .7), 'petalas'); 
            for i in range(4): fx = x + s + (i - 1.5) * w * .38; d = g.osso(f'dedo_{k}{i}', h, (fx, y - 48 * esc, 1 + dz), (-24, 0, (i - 1.5) * 9)); g.cubo(d, (fx - 1 * esc, y - 56 * esc, dz), (2 * esc, 8.6 * esc, 2 * esc), 'petalas_claras'); g.cubo(d, (fx - .7 * esc, y - 61 * esc, .3 + dz), (1.4 * esc, 5.6 * esc, 1.4 * esc), 'dente', rot=(-22, 0, 0), piv=(fx, y - 56 * esc, 1 + dz))
            f = j * 70 + (0 if s < 0 else 100); an[a] = {"rotation": [f"math.sin(q.life_time*52+{f})*6", 0, f"math.sin(q.life_time*44+{f})*4"]}; an[b] = {"rotation": [f"math.sin(q.life_time*52+{f - 50})*8", 0, 0]}; an[h] = {"rotation": [f"math.sin(q.life_time*60+{f - 90})*10", 0, 0]}
    petalas_soltas(g, an, 'raiz', (0, 30, 0), 30, 14, tam=3.2, vel=48, alt=16); return g, an
def _k(**q): return {str(t): v for t, v in q.items()}
def golpes_maldicao():
    """animacoes por cima da pose parada"""
    A = lambda dur, ossos, fim=False: {"loop": "hold_on_last_frame" if fim else False, "animation_length": dur, "bones": ossos}
    R = lambda *ps: {"rotation": {f"{t:.2f}": v for t, v in ps}}; Z = [0, 0, 0]
    return {
     'surgir': A(1.1, {'raiz': {"scale": {"0.00": [.05, .02, .05], "0.45": [1.25, .7, 1.25], "0.75": [.92, 1.12, .92], "1.10": [1, 1, 1]}}, 'mandibula': R((0, Z), (.6, [44, 0, 0]), (1.1, Z))}),
     'rugir': A(1.6, {'mandibula': R((0, Z), (.3, [48, 0, 0]), (1.2, [44, 0, 0]), (1.6, Z)), 'cabeca': R((0, Z), (.3, [-26, 0, 0]), (.5, [-22, 0, 5]), (.7, [-24, 0, -5]), (.9, [-22, 0, 5]), (1.2, [-22, 0, 0]), (1.6, Z)), 'braco_d0': R((0, Z), (.35, [0, 0, -46]), (1.2, [0, 0, -44]), (1.6, Z)), 'braco_e0': R((0, Z), (.35, [0, 0, 46]), (1.2, [0, 0, 44]), (1.6, Z)), 'tronco': R((0, Z), (.3, [-14, 0, 0]), (1.6, Z))}),
     'morder': A(.9, {'tronco': R((0, Z), (.25, [-16, 0, 0]), (.45, [40, 0, 0]), (.6, [38, 0, 0]), (.9, Z)), 'cabeca': R((0, Z), (.25, [-20, 0, 0]), (.45, [-10, 0, 0]), (.9, Z)), 'mandibula': R((0, Z), (.3, [52, 0, 0]), (.44, [46, 0, 0]), (.52, [-16, 0, 0]), (.9, Z))}),
     'golpe': A(.9, {'tronco': R((0, Z), (.3, [-20, 0, 0]), (.5, [34, 0, 0]), (.9, Z)), **{f'braco_{n}0': R((0, Z), (.3, [-120, 0, 0]), (.5, [-34, 0, 0]), (.62, [-36, 0, 0]), (.9, Z)) for n in 'de'}, **{f'ante_{n}0': R((0, Z), (.3, [-20, 0, 0]), (.5, [40, 0, 0]), (.9, Z)) for n in 'de'}}),
     'varrer': A(.8, {'tronco': R((0, Z), (.22, [6, 48, 0]), (.45, [12, -56, 0]), (.8, Z)), 'braco_e0': R((0, Z), (.22, [-50, 40, 30]), (.45, [-70, -40, 20]), (.8, Z)), 'braco_d0': R((0, Z), (.22, [-40, 0, 0]), (.45, [-20, 0, -40]), (.8, Z)), 'ante_e0': R((0, Z), (.22, [30, 0, 0]), (.45, [50, 0, 0]), (.8, Z))}),
     'jogar': A(1.1, {'tronco': R((0, Z), (.3, [28, 0, 0]), (.6, [-30, 0, 0]), (.75, [22, 0, 0]), (1.1, Z)), 'braco_d0': R((0, Z), (.3, [-20, 0, 0]), (.6, [-190, 0, 0]), (.75, [-50, 0, 0]), (1.1, Z)), 'mandibula': R((0, Z), (.6, [40, 0, 0]), (1.1, Z))}),
     'abraco': A(.5, {'tronco': R((0, Z), (.5, [40, 0, 0])), 'cabeca': R((0, Z), (.5, [-14, 0, 0])), 'mandibula': R((0, Z), (.5, [-8, 0, 0])), 'braco_d0': R((0, Z), (.5, [-64, 34, 6])), 'braco_e0': R((0, Z), (.5, [-64, -34, -6])), 'braco_d1': R((0, Z), (.5, [-58, 44, 4])), 'braco_e1': R((0, Z), (.5, [-58, -44, -4])), **{f'ante_{n}{j}': R((0, Z), (.5, [18, 0, (1 if n == 'd' else -1) * 34])) for n in 'de' for j in (0, 1)}}, True),
     'sumir': A(.7, {'raiz': {"scale": {"0.00": [1, 1, 1], "0.25": [1.12, 1.15, 1.12], "0.70": [.02, .02, .02]}}}, True)}

# ---------- deuses (vestem o jogador, com os proprios ossos) ----------
def deus(nome, pos, f, larg=26, alt=24, off=8, troca=None):
    g = Geo('deus_' + nome, pos, larg, alt, off, troca); an = {}; g.osso('root'); g.osso('f_raiz', 'root'); f(g, an); return g, an
def _kannon(g, an):
    for a in range(3):   # flor de lotus aberta embaixo
        o = g.osso(f'lotus{a}', 'f_raiz', (0, 4, 0)); an[o] = {"rotation": [0, f"q.life_time*{(8, -6, 5)[a]}", 0]}
        for i in range(10): p = g.osso(f'lt{a}_{i}', o, (0, 3 + a, 0), (0, i * 36 + a * 18, 0)); L = 20 - a * 4; g.cubo(p, (-4 + a * .5, 3 + a, -L), (8 - a, .8, L - 2), 'petalas_claras' if (i + a) % 2 else 'petalas', rot=(-(14 + a * 20), 0, 0), piv=(0, 3 + a, -3), f={'up': 'petala', 'down': 'petala'})
    g.osso('corpo', 'f_raiz', (0, 6, 0)); an['corpo'] = {"position": [0, "math.sin(q.life_time*50)*1.4+4", 0]}
    for r_, n, R, t, dy in ((0, 14, 26, 1, 40), (1, 18, 34, .9, 40), (2, 22, 42, .8, 40)):   # os mil bracos em leque atras
        o = g.osso(f'leque{r_}', 'corpo', (0, dy, 6 + r_)); an[o] = {"rotation": [0, 0, f"math.sin(q.life_time*{26 - r_ * 6}+{r_ * 70})*{6 + r_ * 2}"]}
        for i in range(n): a = -118 + i * 236 / (n - 1); b = g.osso(f'mil{r_}_{i}', o, (0, dy, 6 + r_ * 1.2), (0, 0, a)); g.cubo(b, (-1.2 * t, dy + 8, 5 + r_ * 1.2), (2.4 * t, R - 12, 2), 'porcelana'); g.cubo(b, (-1.6 * t, dy + R - 9, 4.8 + r_ * 1.2), (3.2 * t, 1.6, 2.4), 'ouro'); g.cubo(b, (-1.9 * t, dy + R - 4.4, 4.9 + r_ * 1.2), (3.8 * t, 5, 1.8), 'porcelana'); g.centro(b, (0, dy + R - 1.6, 4.7 + r_ * 1.2), (1.6, 1.1, .3), 'olho'); (g.centro(b, (0, dy + R + 3, 5.6 + r_ * 1.2), (5, 5, .02), 'flor') if i % 3 == 0 else None); an[b] = {"rotation": [f"math.sin(q.life_time*60+{i * 34 + r_ * 50})*4-{SOCO}*{46 if i % 2 else 30}", 0, 0]}
    guerreiro(g, an, 'corpo', ((0, 6), (4, 22), (9, 40)), arma=['flor', 'flor', 'leque', 'leque', 'katana', 'katana'], nu=True, elmo=None, capa=False, cabelo=True, saia=False, t={'laca': 'ouro', 'pano': 'pano_branco', 'pano_petala': 'pano_branco_petala'})
    [g.cubo('cabeca', (s * i * 1.7 - .8, 49, -4.4), (1.6, 6.5 - i * 1.3, 1), 'ouro', rot=(-8, 0, s * -i * 12)) for i in range(3) for s in (-1, 1)]; g.cubo('cabeca', (-4.3, 47.5, -4.3), (8.6, 3, 8.8), 'pelo_escuro'); g.centro('cabeca', (0, 47.6, -4.2), (1.2, 1.2, .3), 'olho'); o = g.osso('aureola', 'corpo', (0, 45, 5)); g.centro(o, (0, 45, 5.4), (30, 30, .02), 'aro'); an[o] = {"rotation": [0, 0, "q.life_time*20"]}
    for s in (-1, 1): fita(g, an, f'faixa{s + 1}', 'corpo', (s * 7, 36, 4), 3.4, 8, 5, ['pano_branco', 'pano_rosa', 'petalas_claras', 'petalas', 'petalas_claras', 'petalas', 'penugem', 'penugem'], 9, 50, s * 60, 20, 20, 10, 6, .4, 4, s * 34)
def _ashura(g, an):
    g.osso('corpo', 'f_raiz', (0, 0, 0)); guerreiro(g, an, 'corpo', ((0, 10), (3, 34), (6, 62)), 3, ['katana'] * 6, nu=True, elmo=None, t={'laca': 'laca_rosa', 'pano': 'pano_vinho', 'pano_petala': 'pano_vinho_petala', 'barra': 'barra_vinho'}, capa=False)
    for i in range(7): a = -60 + i * 20; g.cubo('cabeca', (-1.6, 48, -1), (3.2, 9 - abs(i - 3), 3), 'petalas' if i % 2 else 'petalas_escuras', rot=(-6, 0, a), piv=(0, 46, 0))
    [galhada(g, 'cabeca', (s * 3, 49, -3), s, .7) for s in (-1, 1)]; o = g.osso('roda', 'corpo', (0, 36, 9)); an[o] = {"rotation": [0, 0, "q.life_time*34"]}; [g.cubo(g.osso(f'raio{i}', o, (0, 36, 9), (0, 0, i * 45)), (-3, 50, 8.6), (6, 12, .6), 'chama', f={'north': 'petala', 'south': 'petala', 'east': None, 'west': None, 'up': None, 'down': None}) for i in range(8)]; g.centro(o, (0, 36, 9.4), (34, 34, .02), 'aro')
    for i in range(3): fita(g, an, f'faixa{i}', 'tronco', ((i - 1) * 5, 38, 5), 4, 7, 5, ['pano_vinho', 'pano_vinho_petala', 'petalas', 'petalas_claras', 'petalas', 'penugem', 'penugem'], 9, 66, i * 60, 18, 26, 16, 5, .4, 5, (i - 1) * 16)
def _samurai(g, an):
    g.osso('corpo', 'f_raiz', (0, 0, 0)); guerreiro(g, an, 'corpo', ((0, 6), (5, 34)), 1, ['katana', None, 'katana', 'katana'], mascara='mascara_oni')
    [galhada(g, 'cabeca', (s * 4, 49, -2), s, 1.1, 'casca_clara') for s in (-1, 1)]; tufo(g, 'tronco', (-10, 41, 2), 5, 6, 3); tufo(g, 'tronco', (10, 41, 2), 5, 6, 4)
    for s in (-1, 1): p = g.osso(f'bandeira{s + 1}', 'tronco', (s * 5, 38, 6), (-10, 0, s * -8)); g.cubo(p, (s * 5 - .5, 32, 6), (1, 34, 1), 'laca'); fita(g, an, f'pano{s + 1}', p, (s * 5 + s * 3.4, 65, 6.5), 6, 5, 5, ['pano_rosa', 'petalas_claras', 'petalas', 'barra', 'penugem'], 6, 80, s * 40, 10, 24, 12, 3, .3)
def _raposa(g, an):
    y = 25; t = 'pelo_branco'; g.osso('corpo', 'f_raiz', (0, y, 0)); an['corpo'] = {"position": [0, f"math.abs({passo(2, 0, 22)})", 0]}; g.centro('corpo', (0, y, -5), (15, 15, 17), t); g.centro('corpo', (0, y - .6, 9), (13.4, 13, 16), t); tufo(g, 'corpo', (0, y + 1, -13), 9, 10, 2, ('pelo', 'pelo_branco', 'petalas_claras'))
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = sx * 5.6, sz * 11.5; a = g.osso(f'perna{i}', 'corpo', (x, y - 2, z)); b = g.osso(f'pe{i}', a, (x, 11, z)); g.cubo(a, (x - 3, 10, z - 3.6), (6, 15, 7.2), t); g.cubo(b, (x - 2.2, 1.6, z - 2.2), (4.4, 10, 4.4), 'pelo'); g.cubo(b, (x - 2.9, 0, z - 4.4), (5.8, 3, 7), 'petalas_claras'); [g.cubo(b, (x - 2.5 + k * 2, 0, z - 6), (1.2, 1.4, 2), 'dente') for k in range(3)]; f = (0, 180, 200, 20)[i]; an[a] = {"rotation": [f"{passo(34, f, 22)}" + (f"-{SOCO}*50" if i < 2 else ''), 0, 0]}; an[b] = {"rotation": [f"math.max(0,{passo(30, f + 90, 22)})", 0, 0]}
    g.osso('pescoco', 'corpo', (0, y + 4, -12), (30, 0, 0)); g.cubo('pescoco', (-4.6, y + 1, -17), (9.2, 12, 9), t); cy, cz = y + 13, -14; c = g.osso('cabeca', 'pescoco', (0, cy, cz), (-30, 0, 0)); an[c] = OLHA; g.cubo(c, (-6, cy - 4, cz - 9), (12, 10, 11), t); g.cubo(c, (-2.8, cy - 3.4, cz - 17), (5.6, 4.6, 8.4), 'pelo'); g.centro(c, (0, cy + 1, cz - 17.1), (2, 1.4, .8), 'carvao'); m = g.osso('boca', c, (0, cy - 3, cz - 8)); g.cubo(m, (-2.4, cy - 5.2, cz - 16), (4.8, 1.8, 8), 'pelo'); an[m] = {"rotation": [f"4+{SOCO}*36", 0, 0]}
    for s in (-1, 1): g.centro(c, (s * 3.6, cy + 2, cz - 9.1), (2.6, 1.4, .5), 'olho', rot=(0, 0, s * -16)); g.centro(c, (s * 3.4, cy - .2, cz - 9.1), (3.4, .7, .4), 'vermelho', rot=(0, 0, s * -10)); g.cubo(c, (s * 4 - 2, cy + 5, cz - 5), (4, 9, 1.6), t, rot=(-8, 0, s * 16), piv=(s * 4, cy + 5, cz - 5), f={'north': 'pano_rosa'}); [g.cubo(c, (s * 2 - .4, cy - 4.4, cz - 16.4 + k * 3), (.8, 1.6, .8), 'dente') for k in range(2)]
    g.centro(c, (0, cy + 4.4, cz - 9.2), (3, 3, .3), 'flor')
    for q in range(9):
        a = -76 + q * 19; ant = g.osso(f'rabo{q}', 'corpo', (0, y + 2, 16), (58 - abs(a) * .5, a * .95, 0)); z = 16
        for k in range(7): o = g.osso(f'rabo{q}_{k}', ant, (0, y + 2, z), (-6 if k > 2 else 5 if k else 0, 0, 0)); w = (4, 6.4, 8, 8.6, 8, 6.4, 4)[k]; g.cubo(o, (-w / 2, y + 2 - w / 2, z - .6), (w, w, 8), t if k < 4 else ('pelo' if k == 4 else 'petalas_claras' if k == 5 else 'petalas')); an[o] = {"rotation": [onda(4, 50, -k * 42 + q * 40), onda(6, 44, -k * 42 + q * 55), 0]}; z += 7.2; ant = o
def _ryujin(g, an):
    ant = g.osso('corpo', 'f_raiz', (0, 0, 0)); an['corpo'] = {"position": [0, "math.sin(q.life_time*46)*2+3", 0]}; pts = []
    for i in range(27):   # serpente enrolada que se levanta
        u = i / 26; a = u * 9.2; R = 24 * (1 - u) ** 1.1 + (0 if u > .72 else 2); pts.append((math.cos(a) * R, 5 + (u ** 1.5) * 62, math.sin(a) * R + (0 if u < .7 else -(u - .7) * 26)))
    for i in range(26):
        p, q = pts[i], pts[i + 1]; d = [q[k] - p[k] for k in range(3)]; L = math.sqrt(sum(v * v for v in d)); yaw = math.degrees(math.atan2(d[0], d[2])); pit = math.degrees(math.asin(d[1] / L)); u = i / 26; w = 6 + 9 * min(1, u * 2.2) - max(0, u - .8) * 14; o = g.osso(f's{i}', 'corpo', p, (pit, yaw, 0)); g.cubo(o, (p[0] - w / 2, p[1] - w / 2, p[2] - 1), (w, w, L + 2.4), 'escama'); g.cubo(o, (p[0] - w * .36, p[1] - w / 2 - .7, p[2] - 1), (w * .72, 1.6, L + 2), 'ventre'); g.cubo(o, (p[0] - 1, p[1] + w / 2 - .4, p[2]), (2, 4.6, 4), 'petalas_claras', rot=(-26, 0, 0)); g.cubo(o, (p[0] - 3, p[1] + w / 2 - .5, p[2] + 1), (6, 1.3, 3), 'petalas'); an[o] = {"position": [onda(.9, 60, -i * 30), onda(.8, 52, -i * 30), 0]}
    top = pts[-1]; t = g.osso('peito', 'corpo', top); an[t] = {"rotation": [f"math.sin(q.life_time*46-40)*3+{SOCO}*16", "math.sin(q.life_time*36)*4", 0]}; cabeca_dragao(g, an, t, (top[0], top[1] + 4, top[2] - 3), 1.35)
    for j in range(3):    # seis bracos
        P = pts[25 - j * 2]; f = 24 - j * 2
        for s, n in ((-1, 'd'), (1, 'e')): b0 = (P[0] + s * 6, P[1] - 4, P[2]); a = g.osso(f'braco{j}{n}', 'corpo', b0, (-20, 0, s * (44 + j * 10))); e = (b0[0] + s, b0[1] - 13, b0[2]); b = g.osso(f'ante{j}{n}', a, e, (-74, 0, s * -20)); g.cubo(a, (e[0] - 2.4, e[1], e[2] - 2.4), (4.8, 14.6, 4.8), 'escama'); g.cubo(b, (e[0] - 2, e[1] - 13, e[2] - 2), (4, 13.6, 4), 'escama'); g.cubo(b, (e[0] - 2.6, e[1] - 10, e[2] - 2.6), (5.2, 2.6, 5.2), 'ouro'); [g.cubo(b, (e[0] - 2.8 + k * 1.7, e[1] - 18, e[2] - 1.2 + (k == 1) * -.6), (1.2, 5.6, 1.4), 'dente', rot=(-16, 0, (k - 1.5) * 10)) for k in range(4)]; h = j * 60 + (0 if s < 0 else 80); an[a] = {"rotation": [f"math.sin(q.life_time*56+{h})*7-{SOCO}*{70 - j * 12}", 0, 0]}; an[b] = {"rotation": [f"math.sin(q.life_time*56+{h - 50})*7", 0, 0]}
    o = g.osso('perola', 'corpo', (0, 44, -30)); g.centro(o, (0, 44, -30), (6, 6, 6), 'luz_rosa', rot=(20, 30, 0)); g.centro(o, (0, 44, -30), (6, 6, 6), 'luz_branca', rot=(45, 0, 45)); g.centro(o, (0, 44, -30), (14, 14, .02), 'aro'); an[o] = {"rotation": ["q.life_time*30", "q.life_time*50", 0], "position": [0, "math.sin(q.life_time*80)*2", 0]}
    petalas_soltas(g, an, 'corpo', (0, 34, 0), 34, 14, tam=4, vel=36, alt=20)
DEUSES = {'kannon': ('Kannon das Mil Mãos', _kannon, 3.1), 'ashura': ('Ashura das Flores', _ashura, 3.4), 'ryujin': ('Ryūjin, o Rei Dragão', _ryujin, 2.5), 'raposa': ('Raposa Kyūbi Branca', _raposa, 3.2), 'samurai': ('Shōgun Colossal', _samurai, 3.6)}

TROCAS = {   # os mesmos efeitos nas cores de cada deus
 'ouro': {'petalas': 'folha_ouro', 'petalas_claras': 'marmore', 'petalas_escuras': 'ouro', 'petalas_brancas': 'marmore', 'petala': 'petala_ouro', 'flor': 'flor_ouro', 'aro': 'aro_ouro', 'luz_rosa': 'luz_ouro', 'penugem': 'petala_ouro', 'espalhadas': 'petala_ouro'},
 'fogo': {'petalas': 'rabo_c1', 'petalas_claras': 'rabo_c2', 'petalas_escuras': 'brasa', 'petalas_brancas': 'rabo_c2', 'petala': 'petala_fogo', 'flor': 'flor_fogo', 'aro': 'aro_fogo', 'luz_rosa': 'luz_fogo', 'penugem': 'petala_fogo', 'espalhadas': 'petala_fogo'},
 'mar': {'petalas': 'crina_mar', 'petalas_claras': 'crina_mar', 'petalas_escuras': 'escama_mar', 'petalas_brancas': 'rabo_l2', 'petala': 'petala_mar', 'flor': 'flor_mar', 'aro': 'aro_jade', 'luz_rosa': 'luz_jade', 'penugem': 'petala_mar', 'espalhadas': 'petala_mar'},
 'azul': {'petalas': 'rabo_l2', 'petalas_claras': 'rabo_l0', 'petalas_escuras': 'rabo_l3', 'petalas_brancas': 'rabo_l0', 'petala': 'petala_azul', 'flor': 'flor_azul', 'aro': 'aro_azul', 'luz_rosa': 'olho_azul', 'penugem': 'petala_azul', 'espalhadas': 'petala_azul'},
 'raio': {'petalas': 'pano_roxo', 'petalas_claras': 'luz_roxa', 'petala': 'flor_roxa', 'flor': 'flor_roxa', 'aro': 'aro_roxo', 'luz_rosa': 'luz_roxa'}}
TROCAS['osso'] = {'petalas': 'osso', 'petalas_claras': 'osso', 'petalas_escuras': 'kag_garra', 'petalas_brancas': 'osso', 'petala': 'osso', 'flor': 'osso', 'penugem': 'osso', 'espalhadas': 'osso'}
COLORIDOS = {'ouro': ('selo', 'mao_gigante'), 'fogo': ('selo', 'meteoro', 'tornado', 'flor_gigante'), 'osso': ('mao_gigante',), 'mar': ('selo', 'onda'), 'azul': ('selo', 'meteoro'), 'raio': ('selo',)}
def coloridos(pos):
    F = {}
    for cor, l in COLORIDOS.items():
        E = efeitos(pos, TROCAS[cor])
        for n in l: g, an = E[n]; g.nome = f'{n}_{cor}'; F[g.nome] = (g, an)
    return F
def avatar(pos):
    """a transformacao Sakura: o corpo vira cerejeira e petala, nos ossos do jogador para usar os golpes dele"""
    g = Geo('avatar', pos, 9, 7, 1.6); an = {}; corpo_jogador(g); g.cubo('head', (-4, 24, -4), (8, 8, 8), 'porcelana', inf=.35, f={'north': 'mascara'}); g.cubo('head', (-4.4, 29.6, -4.4), (8.8, 3, 8.8), 'pelo', inf=.2); [galhada(g, 'head', (s * 2.8, 31.5, -1), s, .85, 'casca_clara') for s in (-1, 1)]; tufo(g, 'head', (0, 33, .5), 4, 6, 3); g.centro('head', (0, 31.6, -4.8), (3.4, 3.4, .2), 'flor')
    for i, x in enumerate((-3, 0, 3)): fita(g, an, f'cabelo{i}_', 'head', (x, 30, 4.4), 3.4, 7, 3.4, ['pelo', 'pelo', 'pelo', 'petalas_claras', 'petalas_claras', 'petalas', 'penugem'], 7, 76, i * 55, 10, 30, 22, 3, .5, 4, (i - 1) * 6)
    g.cubo('body', (-4, 12, -2), (8, 12, 4), 'porcelana', inf=.3); g.cubo('body', (-4.5, 12, -2.5), (9, 5, 5), 'petalas', inf=.2); g.cubo('body', (-4.2, 16, -2.5), (8.4, 7.8, .5), 'casca_flor', inf=.1); g.centro('body', (0, 19.6, -3), (3.6, 3.6, .4), 'luz_rosa'); g.centro('body', (0, 19.6, -3.3), (5, 5, .02), 'flor')
    for i in range(10): a = i * 36; o = g.osso(f'saia{i}', 'body', (0, 12.6, 0), (0, a, 0)); g.cubo(o, (-2.1, 3.2, -3.8), (4.2, 10, .4), 'petalas_claras' if i % 2 else 'petalas', rot=(0, 0, 0), f={'north': 'petala', 'south': 'petala'} if i % 2 else None); an[o] = {"rotation": [f"-20-{VEL}*10+math.sin(q.life_time*80+{i * 70})*4", 0, 0]}
    for s, b in ((-1, 'rightArm'), (1, 'leftArm')):
        x = s * 6; g.cubo(b, (x - 2, 12, -2), (4, 12, 4), 'porcelana', inf=.3); tufo(g, b, (s * 7, 23.6, 0), 3.4, 5, 7 + s); g.cubo(b, (x - 2.2, 13, -2.2), (4.4, 5, 4.4), 'casca_flor', inf=.4); [g.cubo(b, (x - 1.8, 9, 1.6 + i * .3), (3.6, 7 - i, .3), 'petalas_claras' if i % 2 else 'petalas', rot=(18 + i * 10, 0, 0), piv=(x, 15, 2)) for i in range(3)]
    for s, b in ((-1, 'rightLeg'), (1, 'leftLeg')): x = s * 1.95; g.cubo(b, (x - 2, 0, -2), (4, 12, 4), 'porcelana', inf=.26); g.cubo(b, (x - 2.2, 0, -2.2), (4.4, 6.5, 4.4), 'casca_flor', inf=.36); g.centro(b, (x, .6, -3), (4.4, 1.6, 3), 'petalas_claras')
    o = g.osso('aureola', 'body', (0, 29, 5)); g.centro(o, (0, 29, 5.6), (24, 24, .02), 'aro'); [g.centro(g.osso(f'au{i}', o, (0, 29, 5.6), (0, 0, i * 45)), (0, 40, 5.6), (3.6, 3.6, .02), 'flor') for i in range(8)]; an[o] = {"rotation": [0, 0, "q.life_time*26"]}; petalas_soltas(g, an, 'body', (0, 16, 0), 13, 12, tam=2, vel=64, alt=9); return g, an

# ---------- efeitos ----------
CORES = {'': 'luz_rosa', '_noite': 'luz_roxa', '_aurora': 'luz_azul', '_carmesim': 'luz_rubra', '_vento': 'luz_jade', '_borboleta': 'luz_borboleta', '_trovao': 'luz_trovao', '_mare': 'luz_mare', '_lua': 'luz_lua', '_neve': 'luz_neve', '_fogo': 'luz_brasa', '_tao': 'luz_tao'}
TINTAS = dict(noite=[.42, .3, 1, 1], aurora=[.55, .88, 1, 1], carmesim=[1, .28, .3, 1], vento=[.5, 1, .8, 1], borboleta=[.86, .4, 1, 1], trovao=[1, .86, .3, 1], mare=[.24, .52, 1, 1], lua=[.84, .82, 1, 1], neve=[.92, .98, 1, 1], fogo=[1, .5, .12, 1], tao=[.72, 1, .42, 1])   # a cor das particulas de cada respiracao
def enxame_corpo(pos):
    """o corpo dele em petalas: parado e um redemoinho, andando estica como um cardume que ondula atras de quem guia"""
    g = Geo('forma_enxame', pos, 9, 6, 1.2); an = {}; R = random.Random(77); L = 'q.life_time'; V = 'math.min(q.modified_move_speed*1.2,1)'; g.osso('root'); g.osso('corpo', 'root', (0, 15, 0)); an['corpo'] = {"rotation": ["math.clamp(q.vertical_speed*-4,-42,42)", 0, "math.clamp(q.yaw_speed*-0.25,-24,24)"], "position": [0, f"math.sin({L}*70)*1.2", 0]}
    for i in range(104):
        r = 3 + 11 * R.random() ** .7; h = R.uniform(-13, 13); f = R.random() * 360; w = R.uniform(90, 210) * (1 if i % 5 else -1); atras = 62 * (i / 104) ** 1.25; t = ('petala', 'petala', 'penugem', 'petala', 'petala', 'flor', 'penugem')[i % 7]; e = R.uniform(2.2, 4.6) * (1.25 if t in ('flor', 'penugem') else 1); o = g.osso(f'e{i}', 'corpo', (0, 15, 0)); g.centro(o, (0, 15, 0), (e, e, .02), t)
        an[o] = {"position": [f"math.sin({L}*{r3(w)}+{r3(f)})*{r3(r)}*(1-{V}*0.5)+{V}*math.sin({L}*230-{r3(atras * 5)})*{r3(atras * .13)}", f"{r3(h)}*(1-{V}*0.62)+math.sin({L}*{r3(R.uniform(60, 130))}+{r3(f)})*2.4+{V}*math.cos({L}*190-{r3(atras * 5)})*{r3(atras * .09)}", f"math.cos({L}*{r3(w)}+{r3(f)})*{r3(r)}*(1+{V}*0.5)+{V}*{r3(atras - 12)}"], "rotation": [f"{L}*{r3(R.uniform(80, 260))}", f"{L}*{r3(R.uniform(60, 220))}", r3(f)]}
    return g, an
def nuvem(g, an, pai, c, r, n, t, tam, vel, alt, seed, pre='n', chato=1.):
    R = random.Random(seed)
    for i in range(n):
        q = r * R.uniform(.3, 1); h = (R.random() - .5) * alt; o = g.osso(f'{pre}{i}', pai, (c[0], c[1] + h, c[2]), (R.uniform(-22, 22) * chato, R.random() * 360, 0)); s = tam * R.uniform(.7, 1.3); p = g.osso(f'{pre}{i}p', o, (c[0], c[1] + h, c[2] - q)); g.centro(p, (c[0], c[1] + h, c[2] - q), (s, s, 0), t[i % len(t)], rot=(R.uniform(0, 90), R.uniform(0, 90), 0)); v = vel * R.uniform(.7, 1.4); an[o] = {"rotation": [0, f"q.life_time*{r3(v)}", 0], "position": [0, f"math.sin(q.life_time*{r3(60 + R.random() * 60)}+{i * 50})*{r3(alt * .16)}", 0]}; an[p] = {"rotation": [f"q.life_time*{r3(R.uniform(90, 220))}", 0, f"q.life_time*{r3(R.uniform(60, 180))}"]}
def efeitos(pos, troca=None):
    F = {}
    def novo(n, l=6, a=6, o=1): g = Geo(n, pos, l, a, o, troca); g.osso('raiz'); an = {}; F[n] = (g, an); return g, an
    g, an = novo('orbita', 8, 6); nuvem(g, an, 'raiz', (0, 16, 0), 30, 40, ('petala', 'petala', 'espalhadas'), 5, 110, 26, 9); [an[k].pop('position', None) for k in list(an) if False]
    g, an = novo('casulo', 6, 7, 1.4)
    for a in range(3):
        for i in range(7): o = g.osso(f'p{a}_{i}', 'raiz', (0, 0, 0), (0, i * 51.4 + a * 17, 0)); R = 17 - a * 2.6; b = g.osso(f'q{a}_{i}', o, (0, 1, -R * .5), None); w = 14 - a * 1.4; t = ('petalas', 'petalas_claras', 'petalas_brancas')[a]; g.cubo(b, (-w / 2, 0, -R), (w, 16, 1.2), t, rot=(14, 0, 0), piv=(0, 0, -R)); g.cubo(b, (-w / 2 + .6, 15, -R - 3.6), (w - 1.2, 14, 1.2), t, rot=(-14, 0, 0), piv=(0, 15, -R - 3.6)); g.cubo(b, (-w / 2 + 2.4, 27.6, -R - .6), (w - 4.8, 15, 1), t, rot=(-48, 0, 0), piv=(0, 27.6, -R - .6)); an[b] = {"rotation": [f"(1-math.min(q.life_time*2.6,1))*{78 + a * 8}+math.sin(q.life_time*60+{i * 50})*1.4", 0, 0]}
    g, an = novo('tornado', 24, 28, 10); R = random.Random(4)
    for k in range(13):
        y = k * 12; r = 7 + k ** 1.42 * 1.7; o = g.osso(f'an{k}', 'raiz', (0, y, 0)); an[o] = {"rotation": [f"math.sin(q.life_time*90+{k * 30})*4", f"q.life_time*{-(520 - k * 26)}", 0], "position": [f"math.sin(q.life_time*110-{k * 34})*{r3(k * .9)}", 0, f"math.cos(q.life_time*96-{k * 34})*{r3(k * .9)}"]}
        n = 9 + k // 2
        for i in range(n): b = g.osso(f'an{k}_{i}', o, (0, y, 0), (0, i * 360 / n + R.uniform(-9, 9), 0)); w = r * 6.283 / n * 1.15; g.cubo(b, (-w / 2, y - 3 + R.uniform(-3, 3), -r), (w, 13, .02), ('penugem', 'petalas_claras', 'penugem', 'petalas')[(i + k) % 4], rot=(-24, 12, 0))
    nuvem(g, an, 'raiz', (0, 70, 0), 74, 34, ('petala', 'flor', 'penugem'), 8, 230, 130, 6, 'z')
    g, an = novo('onda', 26, 14, 4)
    for i in range(16):
        x = -150 + i * 20; o = g.osso(f'w{i}', 'raiz', (x, 0, 0)); an[o] = {"position": [0, f"math.sin(q.life_time*170+{i * 47})*7", f"math.sin(q.life_time*120+{i * 47})*6"]}; c = ('petalas', 'petalas_claras', 'petalas', 'petalas_escuras')[i % 4]; g.cubo(o, (x - 11, -14, -6), (22, 46, 34), c); g.cubo(o, (x - 11, 30, -8), (22, 34, 22), 'petalas' if i % 2 else 'petalas_claras', rot=(14, 0, 0), piv=(x, 30, 8)); g.cubo(o, (x - 11, 58, -26), (22, 18, 26), 'petalas_claras' if i % 2 else 'petalas_brancas', rot=(34, 0, 0), piv=(x, 60, 0)); g.cubo(o, (x - 11, 46, -42), (22, 18, 12), 'petalas_brancas', rot=(24, 0, 0)); g.cubo(o, (x - 10, 26, -40), (20, 22, .02), 'penugem', rot=(10, 0, 0)); g.cubo(o, (x - 12, -10, -26), (24, 26, .02), 'penugem', rot=(-24, 0, 0))
    nuvem(g, an, 'raiz', (0, 60, -10), 150, 40, ('petala', 'penugem', 'flor'), 9, 14, 70, 8, 'z', .3)
    g, an = novo('tentaculo', 8, 10, 3); ant, y = 'raiz', 0
    for i in range(12): o = g.osso(f't{i}', ant, (0, y, 0)); w = 11 * (1 - i * .072); g.cubo(o, (-w / 2, y - 1, -w / 2), (w, 9.6, w), 'petalas' if i % 2 else 'petalas_claras', rot=(0, i * 22, 0)); g.cubo(o, (-w * .72, y + 2, -w * .72), (w * 1.44, 6, w * 1.44), 'penugem', rot=(0, i * 40, 0)); (g.cubo(o, (-1, y + 1, -w / 2 - 3), (2, 2, 4), 'dente', rot=(-30, 0, 0)) if i % 2 and i > 2 else None); an[o] = {"rotation": [f"math.sin(q.life_time*150-{i * 32})*{r3(4 + i * 1.1)}", 0, f"math.cos(q.life_time*120-{i * 32})*{r3(3 + i * .9)}"]}; y += 8.4; ant = o
    g.centro(ant, (0, y + 2, 0), (10, 10, .02), 'flor'); g.centro(ant, (0, y + 2, 0), (.02, 10, 10), 'flor')
    for cor, luz in CORES.items():   # rastro da lamina: nasce varrendo de uma ponta a outra. 'corte' voa; 'risco' evapora pela borda
        for nome, some in (('corte', False), ('risco', True)):
            g, an = novo(nome + cor, 10, 8); g.osso('lua', 'raiz', (0, 12, 0)); an['lua'] = {"rotation": [0, 0, "(q.property('njsakura:tam')>1?(q.property('njsakura:tam')-32)*6:0)"]}; x, yy = pos[luz]; x2, y2 = pos['luz_branca']; n = 18; L = 'q.life_time'
            for arco, (R0, gros, atraso, seg) in enumerate(((34, 9.5, 0, 1), (39, 1.5, .03, 2), (22, 2, .05, 2))):
                for k in range(n):
                    if arco and (k % 6) == 5: continue
                    a0, a1, am = [math.radians(-96 + (k + u) * 192 / n) for u in (0, 1.04, .5)]; esp = lambda a: gros * max(0, math.cos(a * .93)) ** .75; P = lambda a, d: (math.sin(a) * (R0 - d), 12 + arco * .05, -math.cos(a) * (R0 - d) + 20)
                    b = g.osso(f'z{arco}_{k}', 'lua', P(am, 0)); t = k / n * .12 + atraso; e = f"math.clamp(({L}-{t:.3f})*22,0.001,1)"; e += f"*math.clamp(1-({L}-{t + .13:.3f})*5.5,0.001,1)" if some else ''; an[b] = {"scale": e}; q, U = [], []
                    for d0, d1, (tx, ty) in ((0, .24, (x2, y2)), (.24, 1, (x, yy))) if not arco else ((0, 1, (x2, y2) if arco == 2 else (x, yy)),): q.append([P(a0, esp(a0) * d0), P(a1, esp(a1) * d0), P(a1, esp(a1) * d1), P(a0, esp(a0) * d1)]); U.append([(tx + 13, ty + 4), (tx + 19, ty + 4), (tx + 19, ty + 8), (tx + 13, ty + 8)] if d0 == 0 else [(tx + 11, ty + 2), (tx + 11, ty + 9), (tx + 3, ty + 9), (tx + 3, ty + 2)])
                    g.malha(b, q, uvs=U)
            for k in range(8):
                u = (k + .5) / 8; t = u * .12 + .02; a0 = math.radians(-84 + u * 168); d = 33 - (k % 3) * 4; p = (math.sin(a0) * d, 12, -math.cos(a0) * d + 20); b = g.osso(f'pt{k}', 'lua', p); g.centro(b, p, (4.4, 4.4, .02), 'petala', rot=(60, k * 40, 0)); f = f"math.max(0,{L}-{t:.3f})"
                an[b] = {"position": [f"{r3(math.sin(a0) * 46)}*{f}", f"{(k % 3 - 1) * 16}*{f}", f"{r3(-math.cos(a0) * 46)}*{f}"], "rotation": [f"{f}*{500 + k * 40}", f"{f}*300", 0], "scale": f"math.clamp({f}*20,0.001,1)" + (f"*math.clamp(1-({L}-{t + .22:.3f})*4,0.001,1)" if some else '')}
    g, an = novo('selo', 14, 3); g.osso('s1', 'raiz'); g.osso('s2', 'raiz'); g.centro('s1', (0, .6, 0), (32, .02, 32), 'aro'); [g.centro(g.osso(f'sf{i}', 's1', (0, 0, 0), (0, i * 45, 0)), (0, .7, -11), (6, .02, 6), 'flor') for i in range(8)]; g.centro('s2', (0, .8, 0), (20, .02, 20), 'aro'); [g.centro(g.osso(f'sp{i}', 's2', (0, 0, 0), (0, i * 72, 0)), (0, .9, -5), (6.5, .02, 9), 'petala') for i in range(5)]; an['s1'] = {"rotation": [0, "q.life_time*60", 0]}; an['s2'] = {"rotation": [0, "q.life_time*-90", 0]}
    g, an = novo('flor_gigante', 14, 8)
    for a in range(3):
        for i in range(6 + a): o = g.osso(f'f{a}_{i}', 'raiz', (0, 0, 0), (0, i * 360 / (6 + a) + a * 25, 0)); L = 20 + a * 9; b = g.osso(f'fb{a}_{i}', o, (0, 1, -2)); c = g.osso(f'fc{a}_{i}', b, (0, 1, -L * .55)); w = 11 + a * 2.6; t = ('petalas_brancas', 'petalas_claras', 'petalas')[a]; g.cubo(b, (-w / 2, .6, -L * .56), (w, 1.2, L * .5), t); g.cubo(c, (-w / 2 + 1, .6, -L), (w - 2, 1.1, L * .47), t); an[b] = {"rotation": [f"-(62-{a * 21})-(1-math.min(q.life_time*2.4,1))*{20 + a * 21}+math.sin(q.life_time*70+{i * 60})*2", 0, 0]}; an[c] = {"rotation": [f"18+math.sin(q.life_time*70+{i * 60})*2", 0, 0]}
    g.centro('raiz', (0, 5, 0), (7, 8, 7), 'ouro'); [g.cubo('raiz', (-.4, 8, -.4), (.8, 7, .8), 'luz_branca', rot=(22, i * 45, 0), piv=(0, 7, 0)) for i in range(8)]
    g, an = novo('parede', 10, 8, 2)
    for i in range(7): x = -36 + i * 12; o = g.osso(f'e{i}', 'raiz', (x, 0, 0), (0, (i - 3) * -9, 0)); z = -abs(i - 3) * -3.4; g.cubo(o, (x - 8, 0, z), (16, 34 - abs(i - 3) * 3, 2.4), 'petalas' if i % 2 else 'petalas_claras'); g.cubo(o, (x - 6, 30 - abs(i - 3) * 3, z - .4), (12, 14, 2), 'petalas_claras' if i % 2 else 'petalas', rot=(0, 0, 45), piv=(x, 34 - abs(i - 3) * 3, z)); g.centro(o, (x, 20, z - .8), (11, 11, .02), 'flor'); an[o] = {"position": [0, f"(1-math.min(q.life_time*4,1))*-40+math.sin(q.life_time*80+{i * 50})*.8", 0]}
    g, an = novo('mao_gigante', 14, 14, 4); g.osso('palma', 'raiz', (0, 10, 0)); g.cubo('palma', (-16, 0, -5), (32, 30, 11), 'petalas'); g.cubo('palma', (-14, -34, -5), (24, 36, 11), 'petalas_claras'); g.centro('palma', (0, 14, -5.4), (20, 20, .02), 'flor')
    for i in range(4): x = -12 + i * 8; a = g.osso(f'd{i}', 'palma', (x, 29, 0), (0, 0, (i - 1.5) * 6)); b = g.osso(f'e{i}', a, (x, 44, 0)); g.cubo(a, (x - 3.6, 28, -4), (7.2, 17, 8), 'petalas_claras' if i % 2 else 'petalas'); g.cubo(b, (x - 3, 44, -3.6), (6, 15, 7), 'petalas'); g.cubo(b, (x - 1.8, 57, -2.4), (3.6, 6, 3.6), 'dente'); an[a] = {"rotation": [f"-math.clamp(q.life_time*160-60,0,64)", 0, 0]}; an[b] = {"rotation": [f"-math.clamp(q.life_time*160-60,0,70)", 0, 0]}
    a = g.osso('polegar', 'palma', (15, 6, 0), (0, 0, -52)); g.cubo(a, (12, 4, -4), (8, 22, 8), 'petalas_claras'); an[a] = {"rotation": ["-math.clamp(q.life_time*160-60,0,50)", 0, 0]}
    g, an = novo('petala_lamina', 5, 5); g.osso('gira', 'raiz', (0, 6, 0)); g.centro('gira', (0, 6, 0), (.02, 14, 22), 'petala', rot=(90, 0, 0)); g.centro('gira', (0, 6, 0), (14, .02, 22), 'petala'); g.centro('gira', (0, 6, 0), (1, 1, 18), 'luz_rosa'); an['gira'] = {"rotation": [0, 0, "q.life_time*720"]}
    g, an = novo('raizes', 12, 8, 2); R = random.Random(12)
    for i in range(11): a = i * 32.7; o = g.osso(f'r{i}', 'raiz', (0, 0, 0), (0, a, 0)); d = 6 + (i % 3) * 9; b = g.osso(f'rb{i}', o, (0, 0, -d), (R.uniform(10, 32), 0, R.uniform(-18, 18))); g.cubo(b, (-2.6, -4, -d - 2.6), (5.2, 26, 5.2), 'casca'); c = g.osso(f'rc{i}', b, (0, 21, -d), (24, 0, 0)); g.cubo(c, (-1.8, 20, -d - 1.8), (3.6, 16, 3.6), 'casca_flor'); g.cubo(c, (-.8, 35, -d - .8), (1.6, 8, 1.6), 'casca_clara'); an[b] = {"position": [0, f"-46*math.max(0,1-math.max(0,q.life_time*4-{i * .1}))", 0]}
    g, an = novo('meteoro', 12, 12); g.osso('gira', 'raiz', (0, 0, 0)); an['gira'] = {"rotation": ["q.life_time*160", "q.life_time*90", 0]}
    for i in range(14): b = i * 2.4; h = 1 - 2 * (i + .5) / 14; r = math.sqrt(1 - h * h); g.centro('gira', (math.cos(b) * r * 17, h * 17, math.sin(b) * r * 17), (19, 19, 19), 'petalas' if i % 3 else 'petalas_escuras', rot=(i * 40, i * 70, 0))
    g.centro('gira', (0, 0, 0), (30, 30, 30), 'petalas_claras'); nuvem(g, an, 'raiz', (0, 0, 0), 44, 22, ('penugem', 'petala'), 12, 200, 40, 7, 'z')
    g, an = novo('guarda_chuva', 6, 6); g.osso('gira', 'raiz', (0, 0, 0)); an['gira'] = {"rotation": [0, "q.life_time*60", 0]}; g.centro('raiz', (0, 22, 0), (1.2, 44, 1.2), 'casca_clara')
    for i in range(12): o = g.osso(f'gc{i}', 'gira', (0, 44, 0), (0, i * 30, 0)); g.cubo(o, (-7, 43.6, -26), (14, .8, 26), 'petalas_claras' if i % 2 else 'petalas', rot=(20, 0, 0), piv=(0, 44, 0))
    # ---- a Lamina Viva fincada no chao: sobe girando, desce como um raio, treme e floresce em volta
    from vestes import viva
    g, an = novo('lamina_cravada', 8, 9, 1.5); L = 'q.life_time'; g.osso('eixo', 'raiz', (-6, 15, 0)); g.osso('item', 'eixo', (-6, 15, 0), (180, 0, 0)); va = {}; viva(g, va, L); an.update({k: {"rotation": v["rotation"]} for k, v in va.items() if k.startswith('pv')})
    for s in (-1, 1): g.centro('item', (-6 + s * .62, 15.4, 0), (.1, 1.5, 1.5), 'olho')
    g.canos = {o: ([[(p[0] + 6, p[1], p[2]) for p in q] for q in Q], U) for o, (Q, U) in g.canos.items()}
    for b in g.o:   # a arma nasce no eixo da mao; aqui ela vai para o centro
        if b['name'] == 'raiz': continue
        b['pivot'][0] = r3(b['pivot'][0] + 6)
        for c in b.get('cubes', []): c['origin'][0] = r3(c['origin'][0] + 6); (c['pivot'].__setitem__(0, r3(c['pivot'][0] + 6)) if 'pivot' in c else None)
    cai = f"math.clamp((0.95-{L})*7,0,1)"; treme = f"math.sin({L}*2400)*math.clamp(1.6-{L},0,0.6)*({L}>0.95?1:0)"
    an['eixo'] = {"position": [0, f"6+{cai}*(26+math.min(1,{L}*3)*20)+math.sin({L}*70)*({L}>1.6?0.6:0)", 0], "rotation": [f"{treme}*9", f"{cai}*{L}*-1500+({L}>1.6?({L}-1.6)*14:0)", f"{treme}*7"], "scale": f"math.min(1,{L}*4+0.05)"}
    for c, (n, r, t, w) in enumerate(((10, 15, 'petalas_claras', 7), (8, 9, 'petalas', 6))):
        for i in range(n): o = g.osso(f'fl{c}{i}', 'raiz', (0, 0, 0), (0, i * 360 / n + c * 20, 0)); q = g.osso(f'fq{c}{i}', o, (0, .4, -r * .45)); g.cubo(q, (-w / 2, .3 + c * .4, -r), (w, .5, r * .6), t, f={'up': 'petala'}); an[q] = {"rotation": [f"-{12 + c * 22}+math.sin({L}*80+{i * 50})*4", 0, 0], "scale": f"math.clamp(({L}-1-{i * .02:.2f})*5,0.001,1)"}
    o = g.osso('halo', 'raiz', (0, 0, 0)); g.centro(o, (0, .25, 0), (44, .02, 44), 'aro'); an[o] = {"rotation": [0, f"{L}*50", 0], "scale": f"math.clamp(({L}-0.95)*4,0.001,1)*(1+math.sin({L}*120)*0.05)"}
    for i in range(7): o = g.osso(f'gz{i}', 'raiz', (0, 0, 0)); h = 10 + i * 4.4; g.centro(g.osso(f'gp{i}', o, (0, h, -13 - i % 3 * 2)), (0, h, -13 - i % 3 * 2), (3.4, 3.4, .02), 'petala'); an[o] = {"rotation": [0, f"{L}*{70 + i * 9}+{i * 51}", 0], "position": [0, f"math.sin({L}*90+{i * 60})*2", 0], "scale": f"math.clamp(({L}-1.1)*3,0.001,1)"}; an[f'gp{i}'] = {"rotation": [f"{L}*{120 + i * 14}", 0, f"{L}*90"]}
    # ---- botao colossal: fecha em volta dele e abre do outro lado (modo 0 fecha, modo 1 ja nasce fechado e desabrocha)
    g, an = novo('botao', 30, 26, 8); g.osso('gira', 'raiz', (0, 0, 0)); an['gira'] = {"rotation": [0, f"{L}*26", 0]}
    for a, (n, R0, alt, t) in enumerate(((9, 30, 72, 'petalas'), (9, 26, 66, 'petalas_claras'), (6, 21, 58, 'petalas_brancas'))):
        for i in range(n):
            o = g.osso(f'b{a}_{i}', 'gira', (0, 0, 0), (0, i * 360 / n + a * 20, 0)); ant = g.osso(f'b{a}_{i}a', o, (0, 0, -R0 * .3)); w = 6.283 * R0 / n * 1.3; y = 0; z = -R0 * .3; d = a * .12 + i * .02
            f = f"(q.property('njsakura:modo')<0.5?math.clamp(1.05-({L}-{d:.2f})*1.05,0,1):math.clamp(({L}-{.55 + (2 - a) * .22 + i * .02:.2f})*0.85,0,1))"; f = f"(1-math.cos({f}*180))*0.5"
            for k in range(4):
                h = alt / 4; b = ant if k == 0 else g.osso(f'b{a}_{i}{"abcd"[k]}', ant, (0, y, z)); ww = w * (.72, 1.05, .9, .46)[k]; g.cubo(b, (-ww / 2, y - .4, z - .6), (ww, h + .8, 1.2), t if k < 3 else ('petalas_claras' if a else 'petalas')); (g.centro(b, (0, y + h * .5, z - .8), (ww * .7, h * .8, .02), 'penugem') if k == 1 else None)
                an[b] = {"rotation": [f"{(38, -26, -26, -24)[k]}+{f}*{(56, 22, 30, 34)[k]}+math.sin({L}*60+{i * 40 + k * 30})*1.2", 0, 0]}; ant = b; y += h
    # ---- borboletas de petala, um bando que passeia
    g, an = novo('borboletas', 12, 8, 2); R = random.Random(8)
    for i in range(9):
        o = g.osso(f'v{i}', 'raiz', (0, 0, 0)); r = R.uniform(18, 60); h = R.uniform(8, 60); vel = R.uniform(24, 46) * R.choice((-1, 1)); c = g.osso(f'c{i}', o, (0, h, -r), (0, -90 if vel > 0 else 90, 0)); an[o] = {"rotation": [0, f"{L}*{vel:.1f}+{i * 40}", 0], "position": [0, f"math.sin({L}*{R.uniform(60, 110):.0f}+{i * 47})*7", 0]}; g.centro(c, (0, h, -r), (.7, .7, 3.6), 'casca_flor'); an[c] = {"rotation": [f"-12+math.sin({L}*130+{i * 60})*14", 0, f"math.sin({L}*90+{i * 30})*16"]}
        for s in (-1, 1): q = g.osso(f'a{i}{"e" if s > 0 else "d"}', c, (0, h, -r)); g.cubo(q, (0 if s > 0 else -4.6, h, -r - 3), (4.6, .02, 5.4), 'petala' if i % 2 else 'flor', vira=s < 0); an[q] = {"rotation": [0, 0, f"{s}*(12+math.sin({L}*{R.uniform(900, 1300):.0f}+{i * 70})*58)"]}
    # ---- a coroa celeste: tres aneis de petalas enormes girando em volta da Arvore-Mae, e o rio que sobe por ela
    g, an = novo('coroa_celeste', 150, 150, 40); R = random.Random(12)
    for a, (r, n, h, inc, vel, tam) in enumerate(((58, 44, 44, 8, 3.4, 2.6), (66, 38, 62, -11, -2.6, 2.2), (54, 30, 88, 15, 4.6, 1.9))):
        o = g.osso(f'an{a}', 'raiz', (0, h, 0), (inc, a * 50, 0)); m = g.osso(f'am{a}', o, (0, h, 0)); an[m] = {"rotation": [0, f"{L}*{vel}", 0]}
        for i in range(n): u = R.uniform(-1, 1); q = g.osso(f'z{a}_{i}', m, (0, h, 0), (0, i * 360 / n + R.uniform(-3, 3), 0)); rr = r + u * 4; s = tam * R.uniform(.6, 1.35); p = g.osso(f'z{a}_{i}p', q, (0, h + R.uniform(-2, 2), -rr)); g.centro(p, (0, h, -rr), (s, s, .02), ('petala', 'petala', 'flor')[i % 3], rot=(R.uniform(20, 90), R.uniform(0, 90), 0)); an[p] = {"rotation": [f"{L}*{R.uniform(14, 40):.0f}", 0, f"{L}*{R.uniform(10, 30):.0f}"]}
    for i in range(46): q = g.osso(f'rio{i}', 'raiz', (0, 0, 0)); f = f"math.mod({L}*0.028+{i / 46:.3f},1)"; an[q] = {"rotation": [0, f"{f}*900+{i % 2 * 180}", 0], "position": [0, f"{f}*92", 0], "scale": f"math.clamp(math.sin({f}*180)*2.4,0.001,1)"}; s = R.uniform(1, 2); g.centro(q, (0, 2, -(34 + R.uniform(-4, 4))), (s, s, .02), 'petala', rot=(R.uniform(0, 80), R.uniform(0, 80), 0))
    return F
