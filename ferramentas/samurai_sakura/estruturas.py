"""Construcoes, vila e o jardim da expansao, gravados no formato .mcstructure."""
import struct, math, random
import numpy as np
VERSAO = (1 << 24) | (21 << 16) | (90 << 8)
# ---------- NBT ----------
def _n(t, n): b = n.encode(); return bytes([t]) + struct.pack('<H', len(b)) + b
def _s(v): b = v.encode(); return struct.pack('<H', len(b)) + b
def _val(v):
    if isinstance(v, bool): return 1, struct.pack('<b', int(v))
    if isinstance(v, int): return 3, struct.pack('<i', v)
    if isinstance(v, str): return 8, _s(v)
    if isinstance(v, dict): return 10, b''.join(_n(_val(x)[0], k) + _val(x)[1] for k, x in v.items()) + b'\0'
    if isinstance(v, np.ndarray): return 9, bytes([3]) + struct.pack('<i', v.size) + v.astype('<i4').tobytes()
    if isinstance(v, list):
        if not v: return 9, bytes([0]) + struct.pack('<i', 0)
        t = _val(v[0])[0]; return 9, bytes([t]) + struct.pack('<i', len(v)) + b''.join(_val(x)[1] for x in v)
    raise TypeError(type(v))
E3 = {'x+': 0, 'x-': 1, 'z+': 2, 'z-': 3}   # para onde a escada sobe
# ---------- blocos ----------
def tora(a='y', t='cherry_log'): return (t, {'pillar_axis': a})
def esc(t, d, cima=False): return (t + '_stairs', {'weirdo_direction': E3[d], 'upside_down_bit': cima})
def laje(t, alta=False): return (t + '_slab', {'minecraft:vertical_half': 'top' if alta else 'bottom'})
FOLHA = ('cherry_leaves', {'persistent_bit': True, 'update_bit': False}); PET = 'njsakura:petalas'; PETC = 'njsakura:petalas_claras'; GRAMA = 'njsakura:grama_florida'
LUZ = 'pearlescent_froglight'; PAPEL = 'white_concrete'; TAB = 'cherry_planks'; ESC = 'spruce_planks'; TELHA = 'deepslate_tile'; TIJ = 'polished_blackstone_bricks'
def lamp(pend=False): return ('lantern', {'hanging': pend})
def petchao(n=3): return f'njsakura:petals_chao_{max(1, min(3, n - 1))}'
def _norm(b):
    if b is None: return ('minecraft:air', ())
    n, e = (b, {}) if isinstance(b, str) else b
    if n in ('pearlescent_froglight', 'hay_block') and not e: e = {'pillar_axis': 'y'}
    if n == 'hay_block': e = {**e, 'deprecated': 0}
    return (n if ':' in n else 'minecraft:' + n, tuple(sorted(e.items())))
class Obra:
    def __init__(s, w, h, d): s.t = (w, h, d); s.v = np.full((w, h, d), -1, np.int32); s.pal = []; s.idx = {}
    def i(s, b):
        k = _norm(b)
        if k not in s.idx: s.idx[k] = len(s.pal); s.pal.append(k)
        return s.idx[k]
    def p(s, x, y, z, b, so_vazio=False):
        x, y, z = int(round(x)), int(round(y)), int(round(z))
        if 0 <= x < s.t[0] and 0 <= y < s.t[1] and 0 <= z < s.t[2] and not (so_vazio and s.v[x, y, z] >= 0): s.v[x, y, z] = s.i(b)
    def c(s, x0, y0, z0, x1, y1, z1, b):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); s.v[max(0, x0):x1 + 1, max(0, y0):y1 + 1, max(0, z0):z1 + 1] = s.i(b)
    def quadro(s, x0, y0, z0, x1, y1, z1, b): s.c(x0, y0, z0, x1, y1, z0, b); s.c(x0, y0, z1, x1, y1, z1, b); s.c(x0, y0, z0, x0, y1, z1, b); s.c(x1, y0, z0, x1, y1, z1, b)
    def mascara(s, m, b, so_vazio=False): m = m & (s.v < 0) if so_vazio else m; s.v[m] = s.i(b)
    def cola(s, o, x, y, z):
        w, h, d = o.t; tr = np.array([s.i((n, dict(e))) for n, e in o.pal] + [-1], np.int32); a = tr[o.v]; X, Y, Z = min(w, s.t[0] - x), min(h, s.t[1] - y), min(d, s.t[2] - z); alvo = s.v[x:x + X, y:y + Y, z:z + Z]; m = a[:X, :Y, :Z] >= 0; alvo[m] = a[:X, :Y, :Z][m]
    def nbt(s, corte=None):
        v = s.v if corte is None else s.v[corte]; us = [int(u) for u in np.unique(v) if u >= 0]; m = np.full(len(s.pal) + 1, -1, np.int32); m[us] = range(len(us))   # o ultimo indice serve ao -1
        idx = m[v].reshape(-1); vazio = np.full(idx.size, -1, np.int32); pal = [{"name": s.pal[u][0], "states": dict(s.pal[u][1]), "version": VERSAO} for u in us]
        raiz = {"format_version": 1, "size": [int(q) for q in v.shape], "structure": {"block_indices": [idx, vazio], "entities": [], "palette": {"default": {"block_palette": pal, "block_position_data": {}}}}, "structure_world_origin": [0, 0, 0]}
        # lista de listas: cada camada e uma lista de inteiros
        return _n(10, '') + _val(raiz)[1]
# ---------- telhado japones ----------
def telhado(o, x0, y, z0, x1, z1, t=TELHA, beiral=2, passos=None, quina=True, cume=True, forro=TAB, luz=False):
    """agua dos quatro lados com as pontas viradas para cima"""
    x0 -= beiral; z0 -= beiral; x1 += beiral; z1 += beiral; k = 0
    if quina:
        for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): o.p(x, y, z, t + 's'); o.p(x, y + 1, z, laje(t)); [o.p(x + dx * (1 if x == x0 else -1), y, z + dz * (1 if z == z0 else -1), laje(t, True)) for dx, dz in ((1, 0), (0, 1))]
        if luz:
            for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): o.p(x, y - 1, z, lamp(True))
    n = passos or 99
    while x1 - x0 >= 0 and z1 - z0 >= 0 and k < n:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            if cume: o.c(x0, y, z0, x1, y, z1, t + 's'); (o.c(x0, y + 1, (z0 + z1) // 2, x1, y + 1, (z0 + z1 + 1) // 2, laje(t)) if x1 - x0 > z1 - z0 else o.c((x0 + x1) // 2, y + 1, z0, (x0 + x1 + 1) // 2, y + 1, z1, laje(t)))
            break
        for x in range(x0 + 1, x1): o.p(x, y, z0, esc(t, 'z+'), k == 0 and quina and x in (x0 + 1, x1 - 1)); o.p(x, y, z1, esc(t, 'z-'), k == 0 and quina and x in (x0 + 1, x1 - 1))
        for z in range(z0 + 1, z1): o.p(x0, y, z, esc(t, 'x+'), k == 0 and quina and z in (z0 + 1, z1 - 1)); o.p(x1, y, z, esc(t, 'x-'), k == 0 and quina and z in (z0 + 1, z1 - 1))
        if k or not quina: [o.p(x, y, z, t + 's') for x in (x0, x1) for z in (z0, z1)]
        o.quadro(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, forro) if x1 - x0 > 2 and z1 - z0 > 2 else None
        x0 += 1; z0 += 1; x1 -= 1; z1 -= 1; y += 1; k += 1
    return y, (x0, z0, x1, z1)
def sala(o, x0, y0, z0, x1, z1, h, porta='s', madeira='cherry_log', piso=TAB, larg=1, parede=PAPEL):
    """paredes de papel com moldura de cerejeira, janelas acesas e porta aberta"""
    o.c(x0, y0, z0, x1, y0, z1, piso); o.c(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y0 + h, z1 - 1, None); o.quadro(x0, y0 + 1, z0, x1, y0 + h, z1, parede)
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            r = (x - x0) % 4 == 0 or x in (x0, x1)
            if r: o.c(x, y0 + 1, z, x, y0 + h, z, tora('y', madeira))
            elif (x - x0) % 4 == 2 and h > 2: o.c(x, y0 + 2, z, x, y0 + h - 1, z, LUZ)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            r = (z - z0) % 4 == 0 or z in (z0, z1)
            if r: o.c(x, y0 + 1, z, x, y0 + h, z, tora('y', madeira))
            elif (z - z0) % 4 == 2 and h > 2: o.c(x, y0 + 2, z, x, y0 + h - 1, z, LUZ)
    for x in range(x0, x1 + 1): [o.p(x, y0 + h, z, tora('x', madeira)) for z in (z0, z1)]
    for z in range(z0, z1 + 1): [o.p(x, y0 + h, z, tora('z', madeira)) for x in (x0, x1)]
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    for l in porta:
        if l in 'sn': o.c(mx - larg + (larg == 1), y0 + 1, z1 if l == 's' else z0, mx + larg, y0 + 3, z1 if l == 's' else z0, None)
        else: o.c(x1 if l == 'l' else x0, y0 + 1, mz - larg + (larg == 1), x1 if l == 'l' else x0, y0 + 3, mz + larg, None)
def base(o, x0, z0, x1, z1, y=0, h=1, t='stone_bricks'): o.c(x0, y, z0, x1, y + h - 1, z1, t)
def degraus(o, x0, x1, y, z, n, t='stone_brick', d='z-'):
    for i in range(n): [o.p(x, y - i, z + i, esc(t, d)) for x in range(x0, x1 + 1)]; (o.c(x0, 0, z + i, x1, y - i - 1, z + i, 'stone_bricks') if y - i - 1 >= 0 else None)
# ---------- arvores ----------
def bola(o, c, r, b, seed=0, chato=.7, falha=.0, oco=False):
    cx, cy, cz = c; R = int(r + 2); X0, Y0, Z0 = [max(0, int(q - R)) for q in c]; X1, Y1, Z1 = min(o.t[0], int(cx + R + 1)), min(o.t[1], int(cy + R + 1)), min(o.t[2], int(cz + R + 1))
    if X1 <= X0 or Y1 <= Y0 or Z1 <= Z0: return
    x, y, z = np.mgrid[X0:X1, Y0:Y1, Z0:Z1]; rn = np.random.default_rng(seed); ang = np.arctan2(z - cz, x - cx); ond = 1 + .13 * np.sin(ang * 5 + seed) + .09 * np.sin(ang * 9 + seed * 2) + .06 * (rn.random(x.shape) - .5); d = np.sqrt((x - cx) ** 2 + ((y - cy) / chato) ** 2 + (z - cz) ** 2) / (r * ond); m = d <= 1
    if oco: m &= d > .72 - 1.2 / r
    if falha: m &= rn.random(x.shape) > falha
    s = o.v[X0:X1, Y0:Y1, Z0:Z1]; s[m & (s < 0)] = o.i(b)
def galho(o, a, b, r0, r1, t='cherry_wood', curva=0., sob=False):
    """tronco ou galho grosso entre dois pontos"""
    n = int(max(abs(b[i] - a[i]) for i in range(3)) * 1.5) + 2
    for i in range(n + 1):
        u = i / n; p = [a[k] + (b[k] - a[k]) * u for k in range(3)]; p[1] += math.sin(u * math.pi) * curva; r = r0 + (r1 - r0) * u; R = int(r + 1)
        if r < .8: o.p(*p, tora('y', t)); continue
        X, Y, Z = [int(round(q)) for q in p]; x0, x1, y0, y1, z0, z1 = max(0, X - R), min(o.t[0], X + R + 1), max(0, Y - R), min(o.t[1], Y + R + 1), max(0, Z - R), min(o.t[2], Z + R + 1)
        if x0 >= x1 or y0 >= y1 or z0 >= z1: continue
        x, y, z = np.ogrid[x0:x1, y0:y1, z0:z1]; m = (x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2 <= r * r; s = o.v[x0:x1, y0:y1, z0:z1]; s[m] = o.i(tora('y', t))
def pingentes(o, R, n, comp, b=FOLHA, chance=1.):
    """cachos de flor pendurados embaixo da copa"""
    f = o.idx.get(_norm(FOLHA)); 
    if f is None: return
    pts = np.argwhere((o.v[:, 1:, :] == f) & (o.v[:, :-1, :] < 0))
    if not len(pts): return
    for j in R.sample(range(len(pts)), min(n, len(pts))):
        x, y, z = pts[j]
        for k in range(R.randint(1, comp)): o.p(x, y - k, z, b, True)
def arvore(alt=14, seed=1, raio=None, w=None):
    R = random.Random(seed); r = raio or alt * .5; W = int(w or r * 2.6 + 6); o = Obra(W, int(alt * 1.5 + r * .6), W); c = W / 2 - .5; gross = max(.6, alt / 13); topo = (c + R.uniform(-2, 2), alt * .72, c + R.uniform(-2, 2)); meio = (c + R.uniform(-1.6, 1.6), alt * .36, c + R.uniform(-1.6, 1.6))
    galho(o, (c, 0, c), meio, gross * 1.25, gross); galho(o, meio, topo, gross, gross * .7); n = 5 if alt < 18 else 8; cop = [(topo, r * .62)]
    if gross > 1: [galho(o, (c, 1.5, c), (c + math.cos(a) * gross * 3, 0, c + math.sin(a) * gross * 3), gross * .7, .6) for a in (R.random() + i * 1.26 for i in range(5))]
    for i in range(n): a = i * math.tau / n + R.uniform(-.3, .3); L = r * R.uniform(.55, .82); y = topo[1] + R.uniform(-.12, .16) * alt; q = (c + math.cos(a) * L, y, c + math.sin(a) * L); galho(o, (topo[0], topo[1] - alt * R.uniform(.08, .26), topo[2]), q, gross * .55, .5, curva=alt * .03); cop.append((q, r * R.uniform(.42, .56)))
    for i, (q, k) in enumerate(cop): bola(o, (q[0], q[1] + k * .3, q[2]), k, FOLHA, seed * 31 + i, .72, .02)
    pingentes(o, R, int(r * r * .9), max(2, int(alt / 6))); return o
def colossal(alt=112, seed=5):
    """a arvore-mae da expansao: tronco com raizes onde da para encostar, copa que cobre o ceu"""
    R = random.Random(seed); W = 128; o = Obra(W, alt + 14, W); c = 63.5
    pts = [(c, -3, c), (c + 2, 16, c - 1), (c - 2, 34, c + 2), (c + 1, 52, c), (c, 66, c - 1)]; gr = [12, 9.4, 8, 7, 5.4]
    for i in range(4): galho(o, pts[i], pts[i + 1], gr[i], gr[i + 1])
    for i in range(13):   # raizes
        a = i * math.tau / 13 + R.uniform(-.12, .12)
        if abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < .3: continue     # o lado da frente fica livre para o assento
        L = R.uniform(17, 29); q = (c + math.cos(a) * L, 0, c + math.sin(a) * L); m = (c + math.cos(a) * L * .5, 4.2, c + math.sin(a) * L * .5); galho(o, (c + math.cos(a) * 6, 9, c + math.sin(a) * 6), m, 4.4, 2.6); galho(o, m, q, 2.6, 1)
    cop = [((c, alt * .8, c), 27)]
    for j, (y, n, L, k) in enumerate(((40, 5, 34, 13), (52, 7, 46, 16), (62, 8, 44, 17), (70, 6, 28, 17))):
        for i in range(n):
            a = i * math.tau / n + j * .5 + R.uniform(-.15, .15); l = L * R.uniform(.86, 1.05); q = (c + math.cos(a) * l, y + R.uniform(8, 17), c + math.sin(a) * l); m = (c + math.cos(a + .12) * l * .5, y + 7, c + math.sin(a + .12) * l * .5); galho(o, (c, y - 3, c), m, 3.8 - j * .4, 2.4); galho(o, m, q, 2.4, 1); cop.append((q, k * R.uniform(.85, 1.08)))
            for e in (-1, 1): b = a + e * .34; z = (c + math.cos(b) * l * .86, q[1] - R.uniform(1, 6), c + math.sin(b) * l * .86); galho(o, m, z, 1.7, .8); cop.append((z, k * .62))
    for i, (q, k) in enumerate(cop): bola(o, (q[0], q[1] + k * .25, q[2]), k, FOLHA, seed * 17 + i, .62, .02, True)
    pingentes(o, R, 1500, 12); luz = o.idx[_norm(FOLHA)]; pts = np.argwhere(o.v == luz)
    for j in R.sample(range(len(pts)), 260): x, y, z = pts[j]; o.v[x, y, z] = o.i(LUZ)
    return o
# ---------- construcoes ----------
def lampiao(o, x, y, z, alto=2): o.p(x, y, z, 'chiseled_stone_bricks'); [o.p(x, y + 1 + i, z, 'stone_brick_wall') for i in range(alto - 1)]; o.p(x, y + alto, z, LUZ); o.p(x, y + alto + 1, z, laje(TELHA))
def casa(var=0):
    o = Obra(17, 15, 17); base(o, 1, 1, 15, 15); o.c(2, 0, 2, 14, 0, 14, 'stone_bricks'); sala(o, 3, 1, 3, 13, 13, 4, 'sn' if var else 's'); [o.c(x, 1, 1, x, 1, 15, laje('spruce')) for x in (1, 2, 14, 15)]; [o.c(1, 1, z, 15, 1, z, laje('spruce')) for z in (1, 2, 14, 15)]
    [o.c(x, 1, z, x, 5, z, tora('y')) for x in (1, 15) for z in (1, 15)]; telhado(o, 1, 6, 1, 15, 15, TELHA if var else 'cherry_plank' if False else TELHA, 0 if False else 1, luz=False) if False else telhado(o, 2, 6, 2, 14, 14, luz=True)
    o.c(4, 2, 4, 6, 2, 5, 'pink_wool'); o.c(4, 2, 4, 4, 2, 5, 'white_wool'); o.p(12, 2, 4, 'crafting_table'); o.p(12, 2, 5, 'bookshelf'); o.p(12, 3, 5, 'bookshelf'); o.p(8, 2, 8, 'cherry_fence'); o.p(8, 3, 8, ('cherry_pressure_plate', {'redstone_signal': 0})); o.p(8, 5, 8, lamp(True)); [o.p(x, 2, z, 'pink_carpet') for x, z in ((7, 8), (9, 8), (8, 7), (8, 9))]; o.c(4, 2, 11, 4, 3, 12, 'barrel' if False else 'bookshelf'); return o
def sobrado():
    o = Obra(23, 24, 21); base(o, 1, 1, 21, 19); sala(o, 3, 0, 3, 19, 17, 5, 's', larg=1); telhado(o, 3, 6, 3, 19, 17, passos=2, luz=True); o.c(4, 7, 4, 18, 7, 16, TAB); sala(o, 6, 7, 6, 16, 14, 4, 's', larg=1); [o.p(x, 8, z, 'cherry_fence') for x in range(4, 19) for z in (4, 16)]; [o.p(x, 8, z, 'cherry_fence') for z in range(4, 17) for x in (4, 18)]; telhado(o, 6, 12, 6, 16, 14, luz=True)
    for i in range(7): o.p(17, 1 + i, 14 - i, esc('cherry', 'z-')); o.c(17, 6, 14 - i, 17, 7, 14 - i, None)
    o.c(8, 8, 7, 10, 8, 8, 'pink_wool'); o.p(11, 11, 10, lamp(True)); o.p(8, 5, 8, lamp(True)); o.p(13, 5, 12, lamp(True)); o.c(4, 1, 4, 7, 1, 4, 'bookshelf'); o.c(4, 2, 4, 7, 2, 4, 'bookshelf'); o.p(4, 1, 6, 'crafting_table'); return o
def torii(L=17, A=16, t='red_nether_brick', g=1):
    o = Obra(L + 8, A + 6, 5 + g * 2); z = 2 + g; v = 'red_concrete'; xs = (4 + g, L + 3 - g)
    for x in xs: o.c(x - g, 0, z - g, x + g, 1, z + g, 'polished_blackstone'); o.c(x - g + (g > 1), 2, z - g + (g > 1), x + g - (g > 1), A, z + g - (g > 1), v)
    o.c(1 + g, A - 4, z, L + 6 - g, A - 3, z, v); o.c(L // 2 + 3, A - 3, z, L // 2 + 4, A, z, v); o.c(1, A, z - g, L + 6, A + 1, z + g, v); o.c(0, A + 2, z - g - 1, L + 7, A + 2, z + g + 1, 'polished_blackstone'); [o.c(x, A + 3, z - g - 1, x, A + 3, z + g + 1, laje('polished_blackstone')) for x in (0, 1, 2, L + 5, L + 6, L + 7)]; [o.p(x, A - 5, z, lamp(True)) for x in (xs[0] + 3, xs[1] - 3)]
    if g > 1: o.c(L // 2 + 1, A - 3, z - 1, L // 2 + 6, A - 1, z + 1, PET); [o.p(x, y, z + dz, LUZ) for x in range(L // 2 + 2, L // 2 + 6) for y in (A - 2,) for dz in (-1, 1)]
    return o
def templo():
    o = Obra(35, 32, 35); base(o, 1, 1, 33, 33, 0, 2); o.c(2, 2, 2, 32, 2, 32, 'polished_andesite'); degraus(o, 14, 20, 2, 32, 3); sala(o, 7, 2, 7, 27, 27, 7, 'sn', larg=2, madeira='cherry_log')
    for x in range(4, 31, 13): [o.c(x, 3, z, x, 9, z, 'red_concrete') for z in (4, 30)]; 
    for z in range(4, 31, 13): [o.c(x, 3, z, x, 9, z, 'red_concrete') for x in (4, 30)]
    telhado(o, 5, 10, 5, 29, 29, passos=5, luz=True); o.c(9, 14, 9, 25, 14, 25, TAB); sala(o, 10, 14, 10, 24, 24, 4, '', larg=1); telhado(o, 10, 19, 10, 24, 24, luz=True)
    o.c(14, 3, 9, 20, 3, 11, 'polished_blackstone'); o.c(15, 4, 9, 19, 4, 10, PET); o.c(16, 5, 9, 18, 7, 9, 'gold_block'); o.p(17, 8, 9, LUZ); [lampiao(o, x, 3, z, 2) for x in (12, 22) for z in (10, 20)]; o.c(15, 3, 12, 19, 3, 27, 'red_carpet'); [o.p(x, 9, z, lamp(True)) for x in (12, 17, 22) for z in (13, 19)]; [lampiao(o, x, 3, 31, 2) for x in (12, 22)]; return o
def pagode(andares=7, w=25):
    H = 8 + andares * 8; o = Obra(w + 10, H + 16, w + 10); c = (w + 9) // 2; base(o, 1, 1, w + 8, w + 8, 0, 2); r = (w - 1) // 2; y = 1; degraus(o, c - 2, c + 2, 1, w + 8, 2)
    for a in range(andares):
        k = r - a * (r - 4) // max(1, andares - 1) if andares > 1 else r; k = max(4, k); sala(o, c - k, y, c - k, c + k, c + k, 5, 'snlo' if a == 0 else '', larg=1); [o.p(c + dx, y + 5, c + dz, lamp(True)) for dx, dz in ((-2, 0), (2, 0), (0, 2), (0, -2))]
        [o.p(x, y + 1, z, 'cherry_fence') for x, z in ()]; telhado(o, c - k, y + 6, c - k, c + k, c + k, TELHA, 3, passos=3 if a < andares - 1 else None, luz=True)
        if a: o.c(c + k - 2, y, c - 1, c + k - 1, y, c + 1, None)
        for i in range(8): o.p(c + (k - 2 if k > 5 else 2), y + 1 + i, c - 3 + i if i < 7 else c + 3, ('ladder', {'facing_direction': 4}), False) if False else None
        [o.p(c, y + 1 + i, c, 'scaffolding' if False else tora('y')) for i in range(8 if a < andares - 1 else 5)]; y += 8
    y = y + 2 + max(0, 0); o.c(c, y, c, c, min(H + 14, y + 12), c, 'gold_block'); [o.c(c - q, y + 2 + i * 2, c - q, c + q, y + 2 + i * 2, c + q, 'gold_block') for i, q in enumerate((1, 1, 1))]; o.p(c, min(H + 15, y + 13), c, LUZ); return o
def castelo():
    o = Obra(63, 60, 63); c = 31
    for i in range(12): k = 30 - i // 2; o.c(c - k, i, c - k, c + k, i, c + k, 'stone_bricks' if i % 4 else 'polished_andesite')   # base de pedra inclinada
    o.c(c - 24, 12, c - 24, c + 24, 12, c + 24, 'polished_andesite'); [o.p(x, 13, z, TIJ) for x in range(c - 24, c + 25) for z in (c - 24, c + 24)]; [o.p(x, 13, z, TIJ) for z in range(c - 24, c + 25) for x in (c - 24, c + 24)]; [o.p(x, 14, z, laje(TELHA)) for x in range(c - 24, c + 25) for z in (c - 24, c + 24)]; [o.p(x, 14, z, laje(TELHA)) for z in range(c - 24, c + 25) for x in (c - 24, c + 24)]
    for i in range(13): o.c(c - 3, 12 - i if i else 12, c + 19 + i, c + 3, 20, c + 19 + i, None) if i > 4 else o.c(c - 3, 13, c + 19 + i, c + 3, 18, c + 19 + i, None); [o.p(x, 12 - i, c + 18 + i + 1, esc('stone_brick', 'z-')) for x in range(c - 3, c + 4)]; (o.c(c - 3, 0, c + 19 + i, c + 3, 11 - i, c + 19 + i, 'stone_bricks') if i < 12 else None)
    for s in (-1, 1): [o.c(c + s * 4, 0, c + 18 + i, c + s * 4, 13 - i, c + 18 + i, TIJ) for i in range(1, 13)]
    y = 12
    for a, k in enumerate((17, 14, 11, 8)): sala(o, c - k, y, c - k + 2, c + k, c + k - 2, 6, 's' if a == 0 else '', larg=2, madeira='dark_oak_log' if a % 2 else 'cherry_log'); telhado(o, c - k, y + 7, c - k + 2, c + k, c + k - 2, TELHA, 3, passos=4 if a < 3 else None, luz=True); [o.p(c + x, y + 6, c + z, lamp(True)) for x in (-5, 0, 5) for z in (-4, 4)]; (o.c(c - 3, y + 8, c + k, c + 3, y + 9, c + k, PETC), o.p(c, y + 9, c + k, LUZ)) if a < 3 else None; y += 10
    for s in (-1, 1): [o.p(c + s * 6, y + 5 + i, c, 'gold_block') for i in range(3)]; o.p(c + s * 7, y + 8, c, 'gold_block'); o.p(c + s * 5, y + 7, c, 'gold_block')
    o.c(c - 6, 13, c - 13, c + 6, 13, c - 10, PET); o.c(c - 1, 14, c - 13, c + 1, 17, c - 13, 'gold_block'); o.c(c, 14, c - 12, c, 14, c - 12, esc('cherry', 'z-')); o.c(c - 1, 13, c - 9, c + 1, 13, c + 14, 'red_carpet')
    for s in (-1, 1):      # torres dos cantos
        for z in (-20, 20): x = c + s * 20; sala(o, x - 3, 12, c + z - 3, x + 3, c + z + 3, 5, '', larg=1); telhado(o, x - 3, 18, c + z - 3, x + 3, c + z + 3, luz=True)
    return o
def ponte(L=35):
    o = Obra(L, 14, 9)
    for x in range(L):
        u = (x + .5) / L; y = round(math.sin(u * math.pi) * 6); y2 = round(math.sin((x + 1.5) / L * math.pi) * 6); y0 = round(math.sin((x - .5) / L * math.pi) * 6) if x else 0
        b = esc('cherry', 'x+') if y > y0 and x < L / 2 else esc('cherry', 'x-') if y > y2 and x > L / 2 else TAB; [o.p(x, y, z, b) for z in range(1, 8)]; (o.c(x, y - 1, 1, x, y - 1, 7, tora('x')) if y else None); [o.p(x, y + (1 if b == TAB else 1), z, 'red_nether_brick_wall' if False else 'cherry_fence') for z in (0, 8)]; [o.p(x, y, z, 'red_concrete') for z in (0, 8)]
        if x % 8 == 1 or x == L - 1: [(o.c(x, y + 1, z, x, y + 3, z, 'red_concrete'), o.p(x, y + 4, z, LUZ), o.p(x, y + 5, z, laje(TELHA))) for z in (0, 8)]
        if x % 8 == 4 and y > 1: [o.c(x, 0, z, x, y - 1, z, tora('y')) for z in (1, 7)]
    return o
def dojo():
    o = Obra(31, 17, 23); base(o, 1, 1, 29, 21); o.c(2, 1, 2, 28, 1, 20, laje('spruce')); sala(o, 4, 1, 4, 26, 18, 5, 's', larg=2, piso='bamboo_planks'); telhado(o, 4, 7, 4, 26, 18, luz=True); [o.p(x, 6, z, lamp(True)) for x in (9, 15, 21) for z in (8, 14)]
    [(o.p(x, 2, 6, tora('y', 'stripped_cherry_log')), o.p(x, 3, 6, 'hay_block'), o.p(x, 4, 6, 'carved_pumpkin' if False else 'hay_block')) for x in (8, 12, 18, 22)]; o.c(14, 3, 5, 16, 4, 5, PETC); o.p(15, 4, 5, LUZ); return o
def ferraria():
    o = Obra(17, 14, 15); base(o, 1, 1, 15, 13); [o.c(x, 1, z, x, 5, z, tora('y')) for x in (2, 8, 14) for z in (2, 12)]; o.c(2, 1, 2, 14, 4, 2, 'stone_bricks'); telhado(o, 2, 6, 2, 14, 12, luz=True); o.c(3, 1, 3, 5, 3, 4, 'deepslate_bricks'); o.p(4, 1, 4, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); o.c(4, 4, 3, 4, 11, 3, 'deepslate_bricks'); o.p(8, 1, 7, ('anvil', {'minecraft:cardinal_direction': 'south'})); o.p(11, 1, 3, 'njsakura:cristal'); o.p(12, 1, 3, 'njsakura:cristal'); o.p(12, 2, 3, 'njsakura:cristal'); o.p(13, 1, 3, 'iron_block'); o.p(11, 1, 9, 'crafting_table'); o.p(12, 1, 9, 'smithing_table'); o.p(8, 5, 7, lamp(True)); return o
def mercado():
    o = Obra(27, 9, 13)
    for i, (cor, itens) in enumerate((('pink', ('melon_block', 'pumpkin', 'hay_block')), ('red', ('njsakura:cristal', 'gold_block', 'iron_block')), ('white', ('bookshelf', 'pink_wool', 'white_wool')))):
        x = 1 + i * 9; o.c(x, 0, 2, x + 6, 0, 9, TAB); [o.c(q, 1, z, q, 4, z, 'cherry_fence') for q in (x, x + 6) for z in (2, 9)]; o.c(x, 1, 6, x + 6, 1, 6, 'barrel' if False else tora('x', 'stripped_cherry_log')); [o.p(x + 1 + k * 2, 2, 6, b) for k, b in enumerate(itens)]
        for z in range(1, 11): [o.p(q, 5 + (1 if 3 < z < 8 else 0), z, cor + '_wool' if (q - x) % 2 == 0 else 'white_wool' if cor != 'white' else 'pink_wool') for q in range(x - (1 if i == 0 else 0), x + 7)]
        o.p(x + 3, 5, 5, lamp(True))
    return o
def torre():
    o = Obra(13, 30, 13); base(o, 1, 1, 11, 11, 0, 2); [o.c(x, 2, z, x, 17, z, tora('y')) for x in (3, 9) for z in (3, 9)]; o.quadro(4, 2, 3, 8, 6, 9, PAPEL); [o.quadro(3, y, 3, 9, y, 9, tora('x')) for y in (7, 12)]; o.c(2, 18, 2, 10, 18, 10, TAB); [o.p(x, 19, z, 'cherry_fence') for x in range(2, 11) for z in (2, 10)]; [o.p(x, 19, z, 'cherry_fence') for z in range(2, 11) for x in (2, 10)]; [o.c(x, 19, z, x, 22, z, tora('y')) for x in (2, 10) for z in (2, 10)]; telhado(o, 2, 23, 2, 10, 10, luz=True); o.p(6, 22, 6, lamp(True)); [o.p(6, y, 4, ('ladder', {'facing_direction': 3})) for y in range(2, 19)]; [o.p(6, y, 3, tora('y')) for y in range(2, 19)]; o.c(5, 2, 9, 7, 4, 9, None); return o
def fazenda():
    o = Obra(19, 5, 19); o.c(0, 0, 0, 18, 0, 18, 'dirt'); o.c(1, 0, 1, 17, 0, 17, ('farmland', {'moisturized_amount': 7})); [o.c(x, 0, 1, x, 0, 17, 'water') for x in (5, 13)]
    for i, (a, b, t) in enumerate(((1, 4, 'wheat'), (6, 8, 'carrots'), (10, 12, 'potatoes'), (14, 17, 'wheat'))): o.c(a, 1, 1, b, 1, 17, (t, {'growth': 7 if i % 2 == 0 else 4}))
    o.c(9, 0, 1, 9, 0, 17, 'packed_mud'); o.c(9, 1, 1, 9, 1, 17, None)
    for k in range(19): [o.p(x, 1, z, 'cherry_fence') for x, z in ((k, 0), (k, 18), (0, k), (18, k))]; [o.p(x, 0, z, tora('x')) for x, z in ((k, 0), (k, 18))]; [o.p(x, 0, z, tora('z')) for x, z in ((0, k), (18, k))]
    o.p(9, 1, 18, None); o.p(9, 1, 0, None); [(o.p(x, 2, z, LUZ), o.p(x, 3, z, laje('cherry'))) for x in (0, 18) for z in (0, 18)]; o.p(5, 1, 9, 'cherry_fence'); o.p(5, 2, 9, 'cherry_fence'); o.p(5, 3, 9, 'hay_block'); return o
def poco():
    o = Obra(9, 9, 9); o.c(1, 0, 1, 7, 0, 7, 'polished_andesite'); o.quadro(3, 1, 3, 5, 1, 5, 'stone_brick_wall'); o.p(4, 0, 4, 'water'); o.p(4, 1, 4, None); [o.c(x, 1, z, x, 4, z, 'cherry_fence') for x in (2, 6) for z in (2, 6)]; telhado(o, 2, 5, 2, 6, 6, beiral=1); o.p(4, 4, 4, lamp(True)); return o
def jardim():
    o = Obra(41, 24, 41); o.c(0, 0, 0, 40, 0, 40, GRAMA); x, z = np.mgrid[0:41, 0:41]; lago = ((x - 25) / 9.) ** 2 + ((z - 22) / 7.) ** 2 + .16 * np.sin(np.arctan2(z - 22, x - 25) * 3) <= 1; borda = (((x - 25) / 10.4) ** 2 + ((z - 22) / 8.4) ** 2 + .16 * np.sin(np.arctan2(z - 22, x - 25) * 3) <= 1) & ~lago; o.v[:, 0, :][borda] = o.i('mossy_cobblestone'); o.v[:, 0, :][lago] = o.i('water'); R = random.Random(4)
    for a in range(41): q = 9 + round(math.sin(a / 6) * 3); [o.p(q + k, 0, a, 'polished_andesite') for k in range(3)]
    for (a, b, s, h) in ((1, 1, 2, 13), (24, 0, 3, 14), (22, 24, 4, 12), (0, 23, 6, 11)): t = arvore(h, s); o.cola(t, a, 1, b)
    [lampiao(o, a, 1, b, 2) for a, b in ((6, 20), (15, 12), (15, 30), (36, 10), (36, 34))]
    for i in range(330):
        a, b = R.randrange(41), R.randrange(41)
        if o.v[a, 1, b] < 0 and o.v[a, 0, b] == o.i(GRAMA): o.p(a, 1, b, petchao(R.randint(1, 4)) if R.random() < .7 else R.choice(['pink_tulip', 'white_tulip', 'lily_of_the_valley', 'azure_bluet']))
        elif lago[a, b] and i % 5 == 0: o.p(a, 1, b, 'waterlily')
    return o
def navio():
    """barco voador de cerejeira, com uma arvore no lugar da vela"""
    o = Obra(23, 44, 61)
    for z in range(4, 57):
        u = (z - 4) / 52; w = 8.6 * math.sin(min(1, (.16 + u * .95)) * math.pi) ** .55 if u < .96 else 1.2; sobe = max(0, (.22 - u) * 26) + max(0, (u - .74) * 20)
        for y in range(9):
            k = w * (1 - (1 - y / 8) ** 2.2); Y = y + 6 + int(sobe)
            if k > .4: [o.p(11 + x, Y, z, TAB if y not in (3, 7) else 'red_concrete') for x in range(-int(k), int(k) + 1) if abs(x) > k - 1.4 or y < 2]
        o.c(11 - int(w) + 1, 12 + int(sobe), z, 11 + int(w) - 1, 12 + int(sobe), z, ESC); [o.p(11 + s * int(w), 15 + int(sobe), z, 'cherry_fence') for s in (-1, 1)]; [o.p(11 + s * int(w), 15 + int(sobe), z, LUZ) for s in (-1, 1) if z % 9 == 0]
    t = arvore(20, 9, 10, 23); o.cola(t, 0, 13, 20); sala(o, 7, 16, 44, 15, 53, 4, 'n', larg=1); telhado(o, 7, 21, 44, 15, 53, luz=True); [bola(o, (11 + a, 4 + b, z), 5, PETC, z, .5) for z, a, b in ((14, -5, 0), (26, 5, 0), (38, -4, 0), (50, 4, 1), (32, 0, -1))]; return o
def arena():
    o = Obra(63, 26, 63); x, z = np.mgrid[0:63, 0:63]; r = np.sqrt((x - 31) ** 2 + (z - 31) ** 2); o.v[:, 0, :][r <= 31] = o.i('stone_bricks'); o.v[:, 1, :][r <= 17.5] = o.i('smooth_sandstone' if False else 'polished_andesite'); o.v[:, 1, :][r <= 6] = o.i(PET); o.v[:, 1, :][r <= 2] = o.i(LUZ)
    for i in range(10): m = (r > 18 + i) & (r <= 31); o.v[:, 1 + i, :][m] = o.i('stone_bricks'); m = (r > 18 + i) & (r <= 19 + i); o.v[:, 1 + i, :][m] = o.i(TAB if i % 2 else 'polished_andesite')
    for i in range(16):
        a = i * math.tau / 16; X, Z = 31 + math.cos(a) * 29.4, 31 + math.sin(a) * 29.4; bola(o, (X, 11, Z), 1.2, 'red_concrete', 1); o.c(round(X), 11, round(Z), round(X), 20, round(Z), 'red_concrete'); o.p(X, 21, Z, LUZ)
        for k in range(24): b = a + k * math.tau / 16 / 24; o.p(31 + math.cos(b) * 29.4, 19, 31 + math.sin(b) * 29.4, 'red_concrete'); o.p(31 + math.cos(b) * 29.4, 20, 31 + math.sin(b) * 29.4, laje(TELHA)); (o.p(31 + math.cos(b) * 28.4, 18 - abs(k % 8 - 4) // 2, 31 + math.sin(b) * 28.4, FOLHA))
    for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for k in range(17, 32): [o.c(31 + dx * k + (q if dz else 0), 2, 31 + dz * k + (q if dx else 0), 31 + dx * k + (q if dz else 0), 6, 31 + dz * k + (q if dx else 0), None) for q in (-2, -1, 0, 1, 2)]
    return o
def muralha():
    o = Obra(41, 20, 9); o.c(0, 0, 1, 40, 9, 7, 'stone_bricks'); o.c(0, 0, 0, 40, 1, 8, 'polished_andesite'); o.c(0, 10, 1, 40, 10, 7, TAB); [o.p(x, 11, z, PAPEL if x % 4 else tora('y')) for x in range(41) for z in (1, 7)]; [(o.p(x, 12, 1, laje(TELHA)), o.p(x, 12, 7, laje(TELHA))) for x in range(41)]; o.c(16, 0, 0, 24, 7, 8, None); o.c(16, 0, 1, 24, 0, 7, 'polished_andesite'); [o.c(x, 0, 0, x, 9, 8, 'red_concrete') for x in (15, 25)]; o.c(15, 8, 0, 25, 9, 8, 'red_concrete'); sala(o, 14, 10, 1, 26, 7, 4, '', larg=1); telhado(o, 14, 15, 1, 26, 7, beiral=1, luz=True); [o.p(x, 7, 4, lamp(True)) for x in (18, 22)]; return o
def dominio():
    """o jardim eterno: 192x192, chao todo florido, bosque em volta e a arvore-mae ao norte"""
    N = 192; H = 142; o = Obra(N, H, N); R = random.Random(21); x, z = np.mgrid[0:N, 0:N].astype(float); cx, cz = 96, 72; d = np.hypot(x - cx, z - cz); b = np.hypot(x - 96, z - 96)
    h = 7 + 1.6 * np.sin(x / 17) * np.cos(z / 21) + 1.1 * np.sin(x / 9 + 2) * np.sin(z / 11) ; k = np.clip((d - 26) / 14, 0, 1); h = h * k + 9 * (1 - k); cam = np.abs(x - 96 - np.sin(z / 14) * 5 * np.clip((z - 100) / 30, 0, 1) * np.clip((186 - z) / 14, 0, 1)); q = np.clip((cam - 4) / 8, 0, 1); q = np.where(z > 80, q, 1); h = h * q + (8 + np.clip((100 - z) / 20, 0, 1)) * (1 - q); w = np.clip((np.maximum(np.abs(x - 95.5), np.abs(z - 95.5)) - 72) / 22, 0, 1); w = w * w * (3 - 2 * w); rio = campo()[2][160:352, 160:352]; w = np.maximum(w, np.clip((20 - rio) / 8, 0, 1)); h = h * (1 - w) + campo()[0][160:352, 160:352] * w; h = np.round(h).astype(int)
    ys = np.arange(H)[None, :, None]; alt = h[:, None, :]; o.v[np.broadcast_to((ys < alt) & (ys > 0), o.v.shape)] = o.i('dirt'); o.v[:, 0, :] = o.i('bedrock'); m = np.broadcast_to(ys == alt, o.v.shape); o.v[m] = o.i(GRAMA)
    # o rio de fora passa pelos quatro cantos
    X, Z = np.nonzero(rio < 8.6); o.v[X, h[X, Z], Z] = np.where(rio[X, Z] < 7, o.i('smooth_sandstone'), o.i('mossy_cobblestone')); X, Z = np.nonzero(rio < 7)
    for y in range(3, 7): q = h[X, Z] < y; o.v[X[q], y, Z[q]] = o.i('water')
    tr = (cam < 2.4) & (z > 92); sorte = np.random.default_rng(3).random((N, N))
    for a, c in np.argwhere(tr): o.v[a, h[a, c], c] = o.i('polished_andesite' if sorte[a, c] < .55 else 'stone_bricks' if sorte[a, c] < .8 else PETC)
    g = colossal(); o.cola(g, 32, 9, 8); y0 = 10      # centro em (95.5, 71.5)
    # o cantinho dele: um colchao de petalas encostado no tronco, virado para o jardim
    zf = 72 + 10
    while o.v[96, y0 + 1, zf] >= 0 and zf < 100: zf += 1
    for dx in range(-4, 5):
        for dz in range(0, 6):
            if abs(dx) + dz < 8: o.p(96 + dx, 9, zf + dz, PET if (dx + dz) % 3 else PETC); o.c(96 + dx, 10, zf + dz, 96 + dx, 18, zf + dz, None)
    o.c(94, 10, zf - 1, 98, 14, zf - 1, ('cherry_wood', {'pillar_axis': 'y'})); [lampiao(o, 96 + s * 6, 10, zf + 3, 2) for s in (-1, 1)]; [o.p(96 + dx, 10, zf + 4, petchao(4)) for dx in (-3, -2, 2, 3)]; assento = (96.5, 10, zf + .8)
    pos = []
    for i in range(400):
        a, c = R.uniform(8, 184), R.uniform(8, 184); q = math.hypot(a - 96, c - 96); s = math.hypot(a - cx, c - cz)
        if s < 40 or (abs(a - 96 - math.sin(c / 14) * 5 * min(1, max(0, (c - 100) / 30))) < 11 and c > 80) or any(math.hypot(a - A, c - C) < 15 for A, C in pos): continue
        if rio[int(a), int(c)] < 11: continue
        pos.append((a, c)); t = arvore(R.choice([12, 14, 16, 19, 23]) + (6 if q > 72 else 0), 100 + i); W = t.t[0]; X, Z = int(a - W / 2), int(c - W / 2)
        if X >= 0 and Z >= 0: o.cola(t, X, int(h[int(a), int(c)]), Z)
    for zz, L, A, gr in ((172, 17, 15, 1), (148, 17, 15, 1), (124, 21, 18, 1)): t = torii(L, A, g=gr); X = int(96 + math.sin(zz / 14) * 5 * min(1, max(0, (zz - 100) / 30)) - t.t[0] / 2 + .5); o.cola(t, X, 8, zz)
    for zz in range(100, 176, 12): c0 = 96 + math.sin(zz / 14) * 5 * min(1, max(0, (zz - 100) / 30)); [lampiao(o, c0 + s * 5, h[int(c0 + s * 5), zz] + 1, zz, 2) for s in (-1, 1)]
    gi = o.i(GRAMA); fl = [petchao(4), petchao(3), petchao(2), 'pink_tulip', 'white_tulip', 'lily_of_the_valley', 'allium', 'azure_bluet', 'oxeye_daisy']; man = np.sin(x / 8) * np.sin(z / 7 + 1) + np.sin((x + z) / 13)
    for a in range(N):
        for c in range(N):
            y = h[a, c]
            if y + 1 < H and o.v[a, y, c] == gi and o.v[a, y + 1, c] < 0 and sorte[a, c] < .56: r = R.random(); o.v[a, y + 1, c] = o.i(fl[0 if r < .3 else 1 if r < .5 else 2 if r < .66 else 3 + int((man[a, c] + 2) / 4 * 5.99)])
    # ilhas no ceu: cada uma com a sua cerejeira, flores penduradas e uma lanterna
    Q = random.Random(77)
    for k, (a, y, c, r) in enumerate(((40, 60, 150, 11), (153, 68, 148, 12), (22, 54, 106, 9), (171, 62, 104, 10), (62, 84, 172, 8), (131, 88, 173, 8), (21, 76, 62, 9), (171, 80, 60, 10))):
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                q = math.hypot(dx, dz) + Q.uniform(-.7, .7) + math.sin(math.atan2(dz, dx) * 3 + k) * 1.1
                if q > r: continue
                fundo = int((1 - q / r) ** .8 * r * 1.25 + Q.uniform(0, 2)) + 1
                for h_ in range(fundo): o.p(a + dx, y - h_, c + dz, GRAMA if h_ == 0 else 'dirt' if h_ < 3 else 'cherry_wood' if (dx * 3 + dz * 5 + h_) % 7 == 0 else 'stone' if h_ < fundo - 2 else 'calcite')
                if q > r - 1.6 and Q.random() < .5: [o.p(a + dx, y - 1 - j, c + dz, FOLHA) for j in range(Q.randint(2, 7))]
                elif Q.random() < .6: o.p(a + dx, y + 1, c + dz, Q.choice(fl))
        t = arvore(Q.choice([11, 12, 13]), 900 + k); w = t.t[0]; o.cola(t, a - w // 2, y, c - w // 2)
        o.p(a, y - int(r * 1.25) - 3, c, lamp(True))
    return o, dict(tam=N, alt=H, assento=assento, chegada=(96.5, 9, 168.5), arvore=(96, 9, 72))
# ---------- o resto do jardim: 512x512 em volta do centro, com simetria de quarto de volta (so um quarto vai no pacote) ----------
G = 512
MARCOS = [('castelo', 128, 128, 0), ('pagode', 384, 128, 0), ('arena', 384, 384, 2), ('templo', 128, 384, 2)]   # nas quatro pracas redondas: nome, x, z, voltas
def _roda(a): return a.T[::-1] if a.ndim == 2 else a.transpose(2, 1, 0)[::-1]
_CAMPO = []
def campo():
    """alturas e zonas do terreno grande, iguais nas quatro voltas"""
    if _CAMPO: return _CAMPO[0]
    x, z = np.mgrid[0:G, 0:G].astype(float); c = (G - 1) / 2; X, Z = x - c, z - c; r = np.hypot(X, Z); a = np.arctan2(Z, X)
    def quatro(f): p = [f]; [p.append(_roda(p[-1])) for _ in range(3)]; return sum(p) / 2
    onda = quatro(np.sin(x / 23 + 1) * np.cos(z / 19) + .6 * np.sin((x + z) / 31) + .4 * np.sin(x / 11 + 2) * np.sin(z / 13)); crista = quatro(np.abs(np.sin(x / 17 + np.sin(z / 29) * 1.7)) + .7 * np.abs(np.cos(z / 13 + x / 37)) + .4 * np.sin(x / 7) * np.sin(z / 6)); crista = (crista - crista.min()) / (crista.max() - crista.min())
    h = 9.6 + onda * 1.7; rio = np.abs(r - 128 - 5 * np.sin(a * 8)); eixo = np.minimum(np.abs(X), np.abs(Z)); d = np.minimum.reduce([np.hypot(np.abs(X) - 128, np.abs(Z) - 128)]); lugar = np.clip((d - 38) / 14, 0, 1)
    k = np.clip((eixo - 5) / 9, 0, 1); h = h * k + 8 * (1 - k); h = h * lugar + 9 * (1 - lugar)
    m = np.clip((r - 208) / 40, 0, 1) ** 1.35 * (24 + 44 * crista) * np.clip((d - 40) / 22, 0, 1); h = h + m
    b = np.clip((rio - 7) / 9, 0, 1); h = np.maximum(h * b + 7 * (1 - b), 7); leito = rio < 7; h = np.where(leito, 2.4 + rio * .5, h); _CAMPO.append((h, r, rio, eixo, d, leito, crista)); return _CAMPO[0]
def girar(o):
    """a obra virada um quarto de volta (x+ vira z+), com toras e escadas acompanhando"""
    w, h, d = o.t; n = Obra(d, h, w); tr = []
    for nome, est in o.pal:
        e = dict(est)
        if e.get('pillar_axis') in ('x', 'z'): e['pillar_axis'] = 'z' if e['pillar_axis'] == 'x' else 'x'
        if 'weirdo_direction' in e: e['weirdo_direction'] = {0: 2, 2: 1, 1: 3, 3: 0}[e['weirdo_direction']]
        tr.append(n.i((nome, e)))
    n.v = np.array(tr + [-1], np.int32)[_roda(o.v)]; return n
def ponte_grande():
    """ponte em arco para a avenida, no sentido z"""
    L = 33; o = Obra(13, 16, L)
    for z in range(L):
        y = round(math.sin((z + .5) / L * math.pi) * 6); [o.p(x, y, z, 'red_concrete' if x in (0, 12) else TAB) for x in range(13)]; [o.p(x, y - 1, z, ESC) for x in range(1, 12) if y > 0]; [o.p(x, y + 1, z, 'cherry_fence') for x in (0, 12)]
        if z % 8 == 0: [(o.c(x, y + 1, z, x, y + 3, z, 'red_concrete'), o.p(x, y + 4, z, LUZ), o.p(x, y + 5, z, laje(TELHA))) for x in (0, 12)]
    return o
def vastidao():
    """-> [(arquivo, i, j, bytes)] do quarto de cima a esquerda, em pedacos de 32 com a altura justa"""
    h_, r, rio, eixo, d, leito, crista = campo(); h = np.round(h_).astype(int); H = 118; o = Obra(G, H, G); R = random.Random(31); rn = np.random.default_rng(8); ys = np.arange(H)[None, :, None]; alt = h[:, None, :]; Q = 288
    vale_ = r < 254; o.v[np.broadcast_to((ys < alt) & (ys > 0) & vale_[:, None, :], o.v.shape)] = o.i('dirt'); o.v[np.broadcast_to((ys < alt) & (ys > alt - 9) & (vale_ & (h > 20))[:, None, :], o.v.shape)] = o.i('calcite'); s1 = rn.random((G, G)); alto = h > 34; topo = np.full((G, G), o.i(GRAMA)); topo[alto & (s1 < .55)] = o.i('calcite'); topo[alto & (s1 < .25)] = o.i(PETC); topo[h > 52] = o.i('calcite'); topo[(h > 52) & (s1 < .35)] = o.i('snow'); topo[leito] = o.i('smooth_sandstone'); topo[(rio >= 7) & (rio < 8.6)] = o.i('mossy_cobblestone')
    av = (eixo < 3) & (r < 232) & ~leito; topo[av] = o.i('polished_andesite'); topo[av & (s1 < .4)] = o.i('stone_bricks'); topo[av & (s1 < .16)] = o.i(PETC); praca = (d < 37) & (d > 34.6); topo[praca] = o.i('polished_andesite')
    X, Z = np.nonzero(vale_); o.v[X, h[X, Z], Z] = topo[X, Z]; o.v[X, 0, Z] = o.i('bedrock'); la = leito & vale_
    for y in range(3, 7): q = la & (h < y); o.v[:, y, :][q] = o.i('water')
    # encosta: pedra onde o morro cai de repente
    ing = np.maximum.reduce([np.abs(np.roll(h, 1, 0) - h), np.abs(np.roll(h, 1, 1) - h)]); X, Z = np.nonzero(vale_ & (ing > 4)); o.v[X, h[X, Z], Z] = o.i('calcite')
    def cola4(b, x, y, z):
        for _ in range(4):
            w, _h, t = b.t
            if x < Q and z < Q and x + w > 0 and z + t > 0 and x >= 0 and z >= 0: o.cola(b, x, y, z)
            x, z = G - z - t, x; b = girar(b)
    c = G // 2; cola4(ponte_grande(), c - 6, 8, 112); cola4(torii(35, 34, g=2), c - 21, 8, 60); cola4(torii(21, 18, g=1), c - 14, 8, 96); cola4(torii(21, 18, g=1), c - 14, 8, 32)
    for zz in range(28, 158, 12):
        if 108 < zz < 148: continue
        L = Obra(1, 5, 1); lampiao(L, 0, 0, 0, 3); [cola4(L, c - 1 + s, 9 if h[c - 1 + s, zz] >= 8 else 8, zz) for s in (-6, 7)]
    # cerejeiras: fileiras na avenida, bosque solto no resto, anas agarradas na serra
    pos = []
    def planta(a, b, alt_, seed, folga):
        if any(math.hypot(a - A, b - B) < folga for A, B in pos): return
        t = arvore(alt_, seed); W = t.t[0]; x, z = int(a - W / 2), int(b - W / 2)
        if x < 0 or z < 0 or x + W > 256 or z + W > 256 or (x + W > 160 and z + W > 160): return
        if h[int(a), int(b)] + t.t[1] >= H: return
        pos.append((a, b)); o.cola(t, x, h[int(a), int(b)], z)
    for k, zz in enumerate(range(36, 156, 15)):
        if 106 < zz < 150: continue
        planta(c - 17, zz, 15, 700 + k % 3, 9); planta(zz, c - 17, 15, 703 + k % 3, 9)
    for k, (a, b) in enumerate(((60, 176), (176, 60), (178, 128), (128, 184))): planta(a, b, 32, 40 + k, 20)
    for k in range(1500):
        a, b = R.uniform(8, 248), R.uniform(8, 248); u, w = int(a), int(b)
        if r[u, w] > 243 or rio[u, w] < 11 or eixo[u, w] < 13 or d[u, w] < 48: continue
        serra = h[u, w] > 24; planta(a, b, R.choice([10, 11, 12]) if serra else R.choice([13, 15, 17, 20, 24]), 400 + k % 60, 11 if serra else 15)
    # flores: faixas de cor nos campos, soltas no resto
    gi = o.i(GRAMA); FA = [petchao(4), 'allium', petchao(4), 'white_tulip', 'pink_tulip', petchao(3), 'cornflower', 'lily_of_the_valley']; SO = [petchao(4), petchao(3), petchao(2), 'pink_tulip', 'white_tulip', 'azure_bluet', 'oxeye_daisy']
    for a in range(256):
        for b in range(256):
            y = h[a, b]
            if not vale_[a, b] or o.v[a, y, b] != gi or o.v[a, y + 1, b] >= 0: continue
            campina = 138 < r[a, b] < 206 and d[a, b] > 38; f = FA[int((a * .8 - b * .5 + 5 * math.sin((a + b) / 17)) / 6) % 8] if campina else R.choice(SO)
            if s1[a, b] < (.82 if campina else .5): o.v[a, y + 1, b] = o.i(f)
    for a, b in np.argwhere(la[:256, :256] & (s1[:256, :256] < .05)): o.p(a, 7, b, 'waterlily')
    # ilhas do ceu, maiores que as do centro
    I = random.Random(5); fl = [petchao(4), petchao(3), 'pink_tulip', 'white_tulip', 'allium']
    for k, (a, y, b, t) in enumerate(((214, 74, 112, 15), (110, 82, 214, 17), (150, 62, 150, 12), (70, 78, 120, 13), (190, 88, 44, 11))):
        for dx in range(-t - 1, t + 2):
            for dz in range(-t - 1, t + 2):
                q = math.hypot(dx, dz) + I.uniform(-.7, .7) + math.sin(math.atan2(dz, dx) * 3 + k) * 1.4
                if q > t: continue
                fundo = int((1 - q / t) ** .8 * t * 1.3 + I.uniform(0, 2)) + 1
                for n in range(fundo): o.p(a + dx, y - n, b + dz, GRAMA if n == 0 else 'dirt' if n < 3 else 'stone' if n < fundo - 2 else 'calcite')
                if q > t - 1.6 and I.random() < .5: [o.p(a + dx, y - 1 - j, b + dz, FOLHA) for j in range(I.randint(3, 11))]
                elif I.random() < .6: o.p(a + dx, y + 1, b + dz, I.choice(fl))
        t_ = arvore(13 if t < 15 else 16, 950 + k); w = t_.t[0]; o.cola(t_, a - w // 2, y, b - w // 2); o.p(a, y - int(t * 1.3) - 3, b, lamp(True))
    o.v = o.v[:256, :, :256]; o.t = (256, H, 256); firmar(o); r_ = r[:256, :256]; T = []
    for i in range(8):
        for j in range(8):
            if i >= 5 and j >= 5: continue
            v = o.v[i * 32:i * 32 + 32, :, j * 32:j * 32 + 32]; n = np.nonzero((v >= 0).any((0, 2)))[0]
            if not len(n): continue
            T.append((f'vastidao_{i}_{j}', i, j, o.nbt(np.s_[i * 32:i * 32 + 32, 0:int(n[-1]) + 1, j * 32:j * 32 + 32])))
    return T
CATALOGO = {   # chave: (nome no painel, grupo, funcao)
 'casa': ('Casa de Cerejeira', 'casas', casa), 'sobrado': ('Sobrado com Varanda', 'casas', sobrado), 'dojo': ('Dojo de Treino', 'casas', dojo), 'ferraria': ('Ferraria', 'casas', ferraria), 'mercado': ('Mercado', 'casas', mercado), 'fazenda': ('Plantação', 'casas', fazenda), 'poco': ('Poço', 'casas', poco),
 'templo': ('Templo das Pétalas', 'grandes', templo), 'pagode': ('Pagode de 7 Andares', 'grandes', pagode), 'castelo': ('Castelo Colossal', 'grandes', castelo), 'arena': ('Arena dos Samurais', 'grandes', arena), 'navio': ('Navio Voador', 'grandes', navio), 'muralha': ('Muralha com Portão', 'grandes', muralha), 'ponte': ('Ponte em Arco', 'grandes', ponte), 'torre': ('Torre de Vigia', 'grandes', torre),
 'torii': ('Portal Torii', 'natureza', torii), 'torii_grande': ('Torii Colossal', 'natureza', lambda: torii(35, 34, g=2)), 'jardim': ('Jardim com Lago', 'natureza', jardim), 'arvore': ('Cerejeira', 'natureza', lambda: arvore(14, 3)), 'arvore_grande': ('Cerejeira Antiga', 'natureza', lambda: arvore(30, 7)), 'arvore_gigante': ('Cerejeira Colossal', 'natureza', lambda: arvore(48, 11, 23, 63))}
FLORES = ('tulip', 'lily_of', 'allium', 'bluet', 'daisy', 'dandelion', 'poppy', 'orchid', 'cornflower', 'sapling', 'short_grass', 'fern', 'rose', 'peony', 'lilac')
def firmar(o):
    """flor do jogo so para em pe na terra dele: poe grama de verdade embaixo; onde nao da, vira petala. Sem isto caem milhares de itens"""
    # lanterna pendurada sem teto encostado: desce uma corrente ate ela
    for k, p in list(enumerate(o.pal)):
        if p[0] == 'minecraft:lantern' and dict(p[1]).get('hanging'):
            for x, y, z in np.argwhere(o.v == k):
                a = y + 1
                while a < o.v.shape[1] and (o.v[x, a, z] < 0 or o.pal[o.v[x, a, z]][0] == 'minecraft:air'): a += 1
                if a < o.v.shape[1]: o.v[x, y + 1:a, z] = o.i(('iron_chain', {'pillar_axis': 'y'}))
    nomes = [p[0] for p in o.pal]; flor = [k for k, n in enumerate(nomes) if n.startswith('minecraft:') and any(f in n for f in FLORES)]; solo = [k for k, n in enumerate(nomes) if n in (GRAMA, 'minecraft:grass_block', 'minecraft:dirt', 'minecraft:moss_block')]
    if not flor: return
    m = np.isin(o.v, flor); baixo = np.zeros_like(m); baixo[:, :-1] = m[:, 1:]; ok = np.isin(o.v, solo); g = o.i('grass_block'); troca = m.copy(); troca[:, 1:] &= ~ok[:, :-1]; o.v[baixo & ok] = g; o.v[troca] = o.i(petchao(3))
def partes(o, nome, K=64):
    """corta em pedacos de K no maximo; -> [(arquivo, dx, dz, bytes)]"""
    firmar(o); W, H, D = o.t; return [(nome if W <= K and D <= K else f'{nome}_{a // K}_{c // K}', a, c, o.nbt(np.s_[a:a + K, :, c:c + K])) for a in range(0, W, K) for c in range(0, D, K)]
