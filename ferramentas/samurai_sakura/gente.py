"""O povo da Sakura: gente com corpo de jogador, skin 64x64 pintada uma a uma, homens e mulheres, cabelo solto de verdade e item do jogo na mao."""
import math, random
from PIL import Image, ImageDraw
from arte import mistura, rgb as _rgb
rgb = lambda c: c if isinstance(c, tuple) else _rgb(c)
PELES = [('#f6d2b4', '#e3ab86'), ('#eab88e', '#c98f62'), ('#c98d5f', '#9d673f'), ('#8f5b3a', '#694026'), ('#fbe0cc', '#ecb99c')]
CAB = dict(preto=('#17131c', '#3b3346'), castanho=('#3c2218', '#75462b'), loiro=('#a8742c', '#f0cf7a'), rosa=('#b8406f', '#ffa9c8'), prata=('#8f94ab', '#eef1fb'), ruivo=('#7a2412', '#d8662c'), azul=('#1c2b57', '#4d75c4'), vinho=('#3d0c22', '#8e2550'))
# tipo, pele, cabelo, penteado, olho, tecido, detalhe, calca, faixa, chapeu
ELES = [('t', 0, 'preto', 'curto', '#5a3b26', '#3c5a86', '#dfe6f2', '#2b3346', '#c9b48a', 0), ('t', 1, 'castanho', 'coque', '#3c6b3a', '#6b7f45', '#e8e2c4', '#4a3a2c', '#7a2b2b', 1), ('t', 2, 'preto', 'raspado', '#4a2d18', '#8d4a2f', '#f0d9a8', '#3a3230', '#e0c060', 0), ('t', 4, 'loiro', 'espetado', '#2f6fae', '#e9e4d6', '#4a78b8', '#39506e', '#4a78b8', 0), ('t', 3, 'preto', 'rabo', '#6b3f1c', '#c27a2c', '#fbe8bd', '#4b2c1c', '#5a1d2a', 0), ('t', 0, 'ruivo', 'curto', '#3a7a5a', '#3f6e5c', '#d9efe0', '#2e3b38', '#d8b25a', 1), ('t', 1, 'prata', 'coque', '#5b5f75', '#5b5168', '#cfc7dd', '#36304a', '#a9803e', 0),
        ('g', 0, 'preto', 'rabo', '#8a1f3c', '#1d1a24', '#e0527f', '#26212f', '#b98a3a', 0), ('g', 1, 'prata', 'espetado', '#2f7fc0', '#e8e8f0', '#27406e', '#232a40', '#27406e', 0), ('g', 2, 'castanho', 'coque', '#a86a1e', '#5a1424', '#f0b45a', '#241a1e', '#e8c06a', 0), ('g', 4, 'vinho', 'longo', '#b0305a', '#2a1f38', '#ff9cc0', '#1d1728', '#ff9cc0', 0),
        ('n', 0, 'preto', 'longo', '#3a2a5a', '#5b2a78', '#f0cf7a', '#2b1a3c', '#f0cf7a', 0), ('n', 1, 'prata', 'longo', '#4a90c0', '#f4f2f6', '#c22a4a', '#a31f38', '#e8c06a', 0), ('n', 4, 'castanho', 'curto', '#5a3b26', '#f6f0e2', '#3f8a78', '#2a5a50', '#e8c06a', 0)]
ELAS = [('t', 4, 'preto', 'longo', '#6a3a7a', '#e87ba4', '#fff0f5', '#7a2a4c', '#7a2a4c', 0), ('t', 0, 'castanho', 'rabo', '#3f7a4a', '#7fae6a', '#fdf6dc', '#4a5c34', '#c8574a', 1), ('t', 1, 'ruivo', 'trancas', '#3a8a6a', '#f0c060', '#fff6e0', '#8a4a24', '#b8432f', 0), ('t', 3, 'preto', 'coque', '#7a4a1c', '#d8603c', '#ffe2b0', '#5a2418', '#f0c060', 0), ('t', 0, 'azul', 'chanel', '#3a5fc0', '#5a86c8', '#eef6ff', '#2c3f6c', '#f4a8c4', 0), ('t', 2, 'castanho', 'longo', '#5a3b1c', '#4f9a94', '#e6fbf4', '#23504e', '#f2d06b', 1), ('t', 4, 'loiro', 'maria', '#3a86c0', '#b48ad8', '#fbf2ff', '#59388a', '#ffd27a', 0),
        ('g', 4, 'rosa', 'rabo', '#d03a78', '#1f1a28', '#ff8fb8', '#2a2232', '#ff8fb8', 0), ('g', 0, 'preto', 'longo', '#8a2038', '#f0eef4', '#b81f3c', '#b81f3c', '#1d1a24', 0), ('g', 1, 'prata', 'trancas', '#3a9ac0', '#28406c', '#cfe4ff', '#1c2740', '#e8c06a', 0), ('g', 3, 'vinho', 'coque', '#c0862a', '#4a1230', '#f0b45a', '#1f1420', '#f0b45a', 0),
        ('n', 4, 'preto', 'longo', '#a02a3a', '#fbf7f6', '#d0243c', '#c81f36', '#f0cf7a', 0), ('n', 0, 'rosa', 'maria', '#c83a7a', '#8a2f8e', '#ffd9ec', '#4a1a58', '#ffd27a', 0), ('n', 1, 'castanho', 'coque', '#5a3b26', '#b8324a', '#ffe0b0', '#5a1424', '#f0cf7a', 0)]
TODOS = [(m, *x) for m, l in ((0, ELES), (1, ELAS)) for x in l]
GRUPO = {k: [i for i, x in enumerate(ELES) if x[0] == k] for k in 'tgn'}
def lados(u, v, w, h, d): return dict(d=(u, v + d, d, h), f=(u + d, v + d, w, h), e=(u + d + w, v + d, d, h), c=(u + 2 * d + w, v + d, w, h), cima=(u + d, v, w, d), baixo=(u + d + w, v, w, d))
def skin(i):
    mulher, tipo, pl, cb, pent, olho, tec, det, cal, faixa, chap = TODOS[i]; im = Image.new('RGBA', (64, 64)); r = random.Random(900 + i); P = im.load(); A = 3 if mulher else 4; claro, escuro = PELES[pl]; c0, c1 = CAB[cb]
    def ponto(x, y, c, k=1.): c = rgb(c); P[x, y] = (*[max(0, min(255, int(v * k))) for v in c], 255)
    def face(q, c, cc=None, ruido=.05, fim=None):   # degrade de cima para baixo, luz na frente, sombra nas bordas
        x0, y0, w, h = q
        for y in range(h):
            for x in range(w):
                k = 1.05 - .16 * y / max(1, h - 1) + r.uniform(-ruido, ruido) - (.07 if x in (0, w - 1) and w > 3 else 0); ponto(x0 + x, y0 + y, mistura(rgb(c), rgb(cc or c), y / max(1, h - 1)) if cc else c, k)
    def corpo(L, c, cc=None, **o): [face(q, c, cc, **o) for q in L.values()]
    def fios(q, topo=False):
        x0, y0, w, h = q
        for x in range(w):
            k = r.uniform(.2, .9)
            for y in range(h): t = max(0, min(1, k + r.uniform(-.14, .14) + (.25 if (y in (1, 2) and not topo) else 0) - .3 * y / h)); ponto(x0 + x, y0 + y, mistura(rgb(c0), rgb(c1), t))
    cab, cha, tro, jaq = lados(0, 0, 8, 8, 8), lados(32, 0, 8, 8, 8), lados(16, 16, 8, 12, 4), lados(16, 32, 8, 12, 4); bd, md, be, me = lados(40, 16, A, 12, 4), lados(40, 32, A, 12, 4), lados(32, 48, A, 12, 4), lados(48, 48, A, 12, 4); pd, od, pe, oe = lados(0, 16, 4, 12, 4), lados(0, 32, 4, 12, 4), lados(16, 48, 4, 12, 4), lados(0, 48, 4, 12, 4)
    # rosto
    corpo(cab, claro, ruido=.02); [fios(cab[k], k == 'cima') for k in ('cima', 'c')]; fios(cab['d'][:3] + (3,)); fios(cab['e'][:3] + (3,)); X, Y = cab['f'][:2]; [ponto(X + x, Y + y, escuro) for x, y in ((0, 7), (7, 7), (1, 7), (6, 7))]
    for s, x in ((0, 1), (1, 5)):
        ponto(X + x + (0 if s == 0 else 1), Y + 4, '#ffffff'); ponto(X + x + (1 if s == 0 else 0), Y + 4, olho); ponto(X + x + (0 if s == 0 else 1), Y + 5, '#eef0f6'); ponto(X + x + (1 if s == 0 else 0), Y + 5, mistura(rgb(olho), (255, 255, 255), .3)); [ponto(X + x + k, Y + 3, mistura(rgb(c0), rgb(c1), .2)) for k in (0, 1)]
        if mulher: ponto(X + x + (0 if s == 0 else 1), Y + 3, '#120c14'); ponto(X + (0 if s == 0 else 7), Y + 4, '#241820'); ponto(X + (1 if s == 0 else 6), Y + 6, mistura(rgb(claro), (255, 120, 140), .45))
    [ponto(X + x, Y + 6, '#c4566a' if mulher else mistura(rgb(escuro), (110, 40, 40), .4)) for x in ((3, 4) if mulher else (3, 4))]; ponto(X + 3, Y + 5, escuro, 1.06); ponto(X + 4, Y + 5, claro, 1.03)
    franja = {'curto': (2, 2, 1, 2, 1, 2, 2, 3), 'coque': (2, 1, 1, 1, 1, 1, 1, 2), 'raspado': (1, 1, 1, 1, 1, 1, 1, 1), 'espetado': (3, 2, 3, 2, 1, 3, 2, 3), 'rabo': (4, 2, 2, 1, 1, 2, 3, 4), 'longo': (5, 3, 2, 2, 2, 2, 3, 5), 'trancas': (4, 3, 2, 1, 1, 2, 3, 4), 'chanel': (6, 3, 3, 3, 3, 3, 3, 6), 'maria': (4, 3, 3, 2, 3, 2, 3, 4)}[pent]
    for x, n in enumerate(franja): [ponto(X + x, Y + y, mistura(rgb(c0), rgb(c1), r.uniform(.25, .85))) for y in range(n if not (n > 3 and 0 < x < 7) else 3)]
    if pent != 'raspado':     # volume de cabelo na camada de fora
        fios(cha['cima'], True); fios(cha['c'][:3] + (8 if pent in ('longo', 'chanel', 'trancas', 'maria') else 5,)); X2, Y2 = cha['f'][:2]
        for L in ('d', 'e'): q = cha[L]; fios(q[:3] + (3,)); ini = 4 if L == 'd' else 0; fios((q[0] + (0 if L == 'd' else 4), q[1], 4, 7 if pent in ('longo', 'chanel', 'trancas', 'maria') else 5))
        for x, n in enumerate(franja): [ponto(X2 + x, Y2 + y, mistura(rgb(c0), rgb(c1), r.uniform(.35, 1))) for y in range(max(1, n - 1) if not (n > 3 and 0 < x < 7) else 2)]
    if tipo == 'g': [ponto(*q, faixa) for L in 'dfec' for q in [(cha[L][0] + x, cha[L][1] + 2) for x in range(8)]]; ponto(cha['f'][0] + 3, cha['f'][1] + 2, '#ffe08a'); ponto(cha['f'][0] + 4, cha['f'][1] + 2, '#ffe08a')
    if tipo == 't' and i % 3 == 0 and not mulher: [ponto(*q, '#f6f2ea' if (q[0] % 3) else faixa) for L in 'dfec' for q in [(cha[L][0] + x, cha[L][1] + 1) for x in range(8)]]
    # quimono: gola em V, faixa larga, padrao de flor, barra da manga
    corpo(tro, tec); X, Y = tro['f'][:2]
    for y in range(7):
        for s in (-1, 1): a = 3.5 + s * (3.2 - y * .5); ponto(X + int(round(a)), Y + y, det); [ponto(X + x, Y + y, claro if y < 5 else det) for x in range(int(3.5 - (2.6 - y * .5)) + 1, int(3.5 + (2.6 - y * .5)) + 1) if s > 0 and y < 5]
    for q in ('f', 'd', 'e', 'c'): x0, y0, w, _ = tro[q]; [ponto(x0 + x, y0 + y, faixa, 1.06 - .1 * (y - 7) + (.12 if x % 3 == 0 else 0)) for y in (7, 8, 9) for x in range(w)]
    ponto(X + 3, Y + 8, '#ffe9a8'); ponto(X + 4, Y + 8, '#ffe9a8'); [ponto(tro['c'][0] + x, tro['c'][1] + y, det) for x, y in ((2, 7), (3, 6), (4, 6), (5, 7), (3, 8), (4, 8))] if mulher else None
    def flores(q, n, c):
        for _ in range(n): x, y = r.randint(q[0] + 1, q[0] + q[2] - 2), r.randint(q[1] + 1, q[1] + q[3] - 2); [ponto(x + a, y + b, c, 1.02) for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1))]; ponto(x, y, '#ffe08a')
    flores((tro['c'][0], tro['c'][1], 8, 6), 1, det)
    # haori: capa leve por cima com barra desenhada
    if tipo != 't' or i % 2 == 0:
        for q in ('d', 'e', 'c'): x0, y0, w, h = jaq[q]; [ponto(x0 + x, y0 + y, det if y == h - 1 or (y == h - 2 and x % 2) else mistura(rgb(tec), (0, 0, 0), .22), 1.04 - .012 * y + r.uniform(-.03, .03)) for x in range(w) for y in range(h)]
        x0, y0 = jaq['f'][:2]; [ponto(x0 + x, y0 + y, det if x in (1, 6) or y == 11 else mistura(rgb(tec), (0, 0, 0), .22)) for x in (0, 1, 6, 7) for y in range(12)]; flores(jaq['c'], 2 if tipo == 'n' else 1, det); [ponto(x0 + x, jaq['cima'][1] + y, mistura(rgb(tec), (0, 0, 0), .15)) for x in range(8) for y in range(4)]
    if tipo == 'g': x0, y0 = jaq['f'][:2]; [ponto(x0 + x, y0 + y, '#2a2530' if y % 3 else faixa, 1.1 - .06 * (y % 3)) for x in range(1, 7) for y in range(1, 7)]; [ponto(x0 + x, y0 + y, '#ffc6da') for x, y in ((3, 3), (4, 3), (3, 4), (4, 4))]
    for L, M in ((bd, md), (be, me)):
        corpo(L, tec); [ponto(L[q][0] + x, L[q][1] + y, claro, 1 - .02 * (y - 9)) for q in 'dfec' for x in range(L[q][2]) for y in (9, 10, 11)]; [ponto(L['baixo'][0] + x, L['baixo'][1] + y, claro) for x in range(A) for y in range(4)]
        for q in 'dfec': x0, y0, w, h = M[q]; [ponto(x0 + x, y0 + y, det if y in (7, 8) else tec, 1.08 - .02 * y + r.uniform(-.03, .03)) for x in range(w) for y in range(0 if tipo != 't' else 3, 9)]
        [ponto(M['cima'][0] + x, M['cima'][1] + y, tec, 1.08) for x in range(A) for y in range(4)]; tipo == 'g' and [ponto(M[q][0] + x, M[q][1] + y, '#2a2530' if y % 2 else faixa) for q in 'dfec' for x in range(M[q][2]) for y in range(4)]
        if tipo == 'n' or mulher: flores(M['f' if L is bd else 'c'], 1, det)
    for L, M in ((pd, od), (pe, oe)):
        corpo(L, cal); [ponto(L[q][0] + x, L[q][1] + y, '#f3ece0' if y < 11 else '#b98f52') for q in 'dfec' for x in range(4) for y in (9, 10, 11)]; [ponto(L[q][0] + 1, L[q][1] + 9, '#3a2a26') for q in 'f']; [ponto(L['baixo'][0] + x, L['baixo'][1] + y, '#a67c42') for x in range(4) for y in range(4)]
        for q in 'dfec': x0, y0, w, h = M[q]; [ponto(x0 + x, y0 + y, det if y == 8 else cal, (1.12 if x % 2 else .94) - .02 * y) for x in range(w) for y in range(9)]
    return im
def modelo(i):
    """corpo de jogador + cabelo, saia e chapeu em 3d pintados com a propria skin"""
    mulher, tipo, pl, cb, pent, olho, tec, det, cal, faixa, chap = TODOS[i]; A = 3 if mulher else 4; B = []
    def osso(n, pai, piv, cubos=(), rot=None): b = {"name": n, "pivot": list(piv)}; pai and b.update(parent=pai); rot and b.update(rotation=list(rot)); cubos and b.update(cubes=list(cubos)); B.append(b); return n
    cx = lambda o, t, uv, inf=0, mir=False: {"origin": list(o), "size": list(t), "uv": list(uv), **({"inflate": inf} if inf else {}), **({"mirror": True} if mir else {})}
    def liso(o, t, uv, rot=None, piv=None, inf=0):   # todas as faces tiram a cor do mesmo pedaco da skin
        u, v, w, h = uv; c = {"origin": [round(x, 3) for x in o], "size": list(t), "uv": {f: {"uv": [u, v], "uv_size": [w, h]} for f in ('north', 'south', 'east', 'west', 'up', 'down')}}
        if rot: c.update(rotation=list(rot), pivot=list(piv or o))
        if inf: c['inflate'] = inf
        return c
    CAB_ = (24, 8, 8, 5); PONTA = (8, 0, 8, 7); TEC = (32, 20, 8, 6); BARRA = (32, 42, 8, 2); FX = (32, 27, 8, 3)
    osso('root', None, (0, 0, 0)); osso('waist', 'root', (0, 12, 0)); osso('body', 'waist', (0, 24, 0), [cx((-4, 12, -2), (8, 12, 4), (16, 16)), cx((-4, 12, -2), (8, 12, 4), (16, 32), .3)])
    osso('head', 'body', (0, 24, 0), [cx((-4, 24, -4), (8, 8, 8), (0, 0)), cx((-4, 24, -4), (8, 8, 8), (32, 0), .45)])
    for s, l, u, v in ((-1, 'right', (40, 16), (40, 32)), (1, 'left', (32, 48), (48, 48))):
        x = -4 - A if s < 0 else 4; osso(l + 'Arm', 'body', (s * 5, 21.5 if mulher else 22, 0), [cx((x, 12, -2), (A, 12, 4), u), cx((x, 12, -2), (A, 12, 4), v, .3)]); osso(l + 'Item', l + 'Arm', (s * 6 if not mulher else s * 5.5, 15, 1))
        osso(f'manga{s + 1}', l + 'Arm', (x + A / 2, 16, 2), [liso((x - .25, 11.2, 1.2), (A + .5, 5.6, 3.4), TEC), liso((x - .3, 10.7, 1.15), (A + .6, .9, 3.5), BARRA)]) if tipo == 'n' or mulher else None
    for s, l, u, v in ((-1, 'right', (0, 16), (0, 32)), (1, 'left', (16, 48), (0, 48))): x = -3.9 if s < 0 else -.1; osso(l + 'Leg', 'root', (s * 1.9, 12, 0), [cx((x, 0, -2), (4, 12, 4), u), cx((x, 0, -2), (4, 12, 4), v, .28)])
    if mulher and tipo != 'g':
        for k, (a, w, z) in enumerate(((0, 8.9, -2.55), (180, 8.9, -2.55), (90, 5.6, -4.45), (270, 5.6, -4.45))): osso(f'saia{k}', 'body', (0, 12.4, 0), [liso((-w / 2, 3.2, z - .4), (w, 9.6, .5), TEC, (4, 0, 0), (0, 12.4, z)), liso((-w / 2 - .1, 2.5, z - .5), (w + .2, .9, .7), BARRA, (4, 0, 0), (0, 12.4, z))], (0, a, 0))
        osso('laco', 'body', (0, 15, 2.6), [liso((-4.4, 13.4, 2.4), (4, 3.4, 1), FX, (0, 0, 14), (0, 15, 2.6)), liso((.4, 13.4, 2.4), (4, 3.4, 1), FX, (0, 0, -14), (0, 15, 2.6)), liso((-.9, 14, 2.3), (1.8, 2, 1.5), FX), liso((-2.4, 8.4, 2.6), (1.8, 5.6, .5), FX, (0, 0, -8), (-1.4, 14, 2.8)), liso((.6, 8.4, 2.6), (1.8, 5.6, .5), FX, (0, 0, 8), (1.4, 14, 2.8))])
    else: [osso(f'aba{k}', 'body', (0, 12.6, z), [liso((-4.3, 8.4, z - .3), (8.6, 4.6, .6), TEC), liso((-4.4, 7.9, z - .35), (8.8, .9, .7), BARRA)]) for k, z in enumerate((-2.5, 2.5))]
    corrente = lambda nome, x, y, z, segs, w, h, d, ang: [osso(f'{nome}{k}', 'head' if k == 0 else f'{nome}{k - 1}', (x, y - k * h, z), [liso((x - (w - k * .28) / 2, y - (k + 1) * h - .15, z - d / 2), (w - k * .28, h + .3, max(.6, d - k * .2)), CAB_)], (ang if k == 0 else -ang * .4, 0, 0)) for k in range(segs)]
    if pent in ('rabo',): corrente('cab', 0, 31.6, 4.6, 5, 2.6, 2.7, 2.2, 34); osso('no', 'head', (0, 31.4, 4.8), [liso((-1.2, 30.8, 4), (2.4, 1.4, 1.8), FX)])
    if pent == 'longo': [corrente('abc'[k] + 'cab', (k - 1) * 2.8, 26.4, 4.2, 4, 3, 2.9, 1.5, 5) for k in range(3)]
    if pent == 'trancas': [corrente(('a' if s < 0 else 'b') + 'cab', s * 3.9, 26, 1.6, 5, 1.7, 2.3, 1.7, 2) for s in (-1, 1)]
    if pent == 'maria': [corrente(('a' if s < 0 else 'b') + 'cab', s * 5, 30.4, 1.2, 5, 2, 2.6, 2, 4) for s in (-1, 1)]; osso('no', 'head', (0, 30, 1), [liso((s * 4.8 - .9, 29.7, .3), (1.8, 1.5, 1.8), FX) for s in (-1, 1)])
    if pent == 'coque': osso('coque', 'head', (0, 32, 2), [liso((-1.9, 31.6, .4), (3.8, 3.3, 3.8), CAB_), liso((-1.3, 31, 1), (2.6, 4.4, 2.6), CAB_), liso((-3.4, 33, 2), (6.8, .5, .5), (24, 28, 3, 1), (0, 0, 16), (0, 33, 2))])
    if pent == 'espetado': osso('espeto', 'head', (0, 31, 0), [liso((x - 1.3, 30.6, z - 1.3), (2.6, 3.4, 2.6), CAB_, (rx, 0, rz), (x, 31, z)) for x, z, rx, rz in ((-2.4, -2.4, 24, 22), (0, -3, 30, 0), (2.4, -2.4, 24, -22), (-2.8, .6, -4, 30), (0, 0, -8, 6), (2.8, .6, -4, -30), (-1.8, 3, -34, 16), (1.8, 3, -34, -16))])
    if pent == 'chanel': osso('chanel', 'head', (0, 28, 0), [liso((-4.7, 23.2, -2.2), (1, 5, 7), CAB_), liso((3.7, 23.2, -2.2), (1, 5, 7), CAB_), liso((-4.6, 23.2, 3.9), (9.2, 5, 1), CAB_)])
    if chap: osso('chapeu', 'head', (0, 31.5, 0), [liso((-r, 31.2 + k * 1.15, -r), (2 * r, 1.2, 2 * r), (20 + 4 * (k % 2), 28, 2, 1), (0, 22.5 * (k % 2), 0), (0, 31, 0)) for k, r in enumerate((7.4, 5.6, 3.9, 2.1))])
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.njsakura.gente_{i}", "texture_width": 64, "texture_height": 64, "visible_bounds_width": 3.5, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1.2, 0]}, "bones": B}]}
def arma(pos):
    """katana na mao e bainha na cintura, no mesmo esqueleto"""
    from geo import Geo
    g = Geo('gente_arma', pos, 4, 4, 1.2); g.osso('root'); g.osso('waist', 'root', (0, 12, 0)); g.osso('body', 'waist', (0, 24, 0)); g.osso('rightArm', 'body', (-5, 22, 0)); g.osso('rightItem', 'rightArm', (-6, 15, 1)); I = g.osso('katana', 'rightItem', (-6, 13, 0), (82, 0, 0))
    X, Y = -6, 13; g.cano(I, (X, Y - 3.4, 0), (X, Y + 2.4, 0), .55, .6, 'punho', 7); g.cano(I, (X, Y + 2.2, 0), (X, Y + 2.8, 0), 1.5, 1.5, 'ouro', 8)
    for k in range(9): g.cubo(I, (X - .14, Y + 2.7 + k * 2, -.65 + k * k * .035), (.28, 2.08, 1.3 - k * .05), 'aco_azul', f={'east': 'fio_guardia', 'west': 'fio_guardia'}, rot=(k * 1.6, 0, 0), piv=(X, Y + 2.7 + k * 2, k * k * .035))
    b = g.osso('bainha', 'body', (4.6, 13, 0), (62, 0, 0)); [g.cano(b, (4.7, 13 - k * 3 + 3, -k * k * .05), (4.7, 9.9 - k * 3 + 3, -(k + 1) ** 2 * .05), .75, .72, 'laca_trovao' if k else 'ouro', 7) for k in range(6)]
    return g
Q = lambda n: f"q.property('njsakura:{n}')"
L = 'q.life_time'; AC = Q('acao')
def anims():
    """tudo por acao: 1 bater com a ferramenta, 2 conversar, 3 sentar, 4 comer, 5 plantar, 6 montar peca, 7 festejar, 8 dormir, 9 mirar"""
    v = lambda n, e: f"({AC}=={n}?({e}):0)"; P, W = 'v.passo', 'v.anda'; G = 'v.golpe'; BA = f"math.sin(math.mod({L}*1.9,1)<0.55?math.mod({L}*1.9,1)*163:90-(math.mod({L}*1.9,1)-0.55)*200)"; FL = f"math.sin({L}*210)"
    o = {
     'root': {"position": [0, f"math.abs(math.cos(v.fase))*{W}*0.9+{v(3, '-9.4')}+{v(8, '-10.4')}+{v(7, f'math.abs(math.sin({L}*420))*2.6')}+{v(5, '-2')}", 0], "rotation": [v(8, '-90'), 0, 0]},
     'body': {"rotation": [f"{W}*5+math.sin({L}*90)*0.8+{v(1, f'{BA}*13')}+{v(5, f'34+math.sin({L}*160)*8')}+{v(6, '14')}+{G}*12", f"{P}*0.12+{v(1, f'{BA}*-13')}+{G}*-24+{v(2, f'math.sin({L}*70)*5')}", v(7, f"math.sin({L}*210)*5")]},
     'head': {"rotation": [f"q.target_x_rotation-{W}*4+{v(1, '12')}+{v(4, f'10+math.sin({L}*900)*5')}+{v(5, '-6')}+{v(6, f'22+math.sin({L}*150)*4')}+{v(2, f'math.sin({L}*260)*5')}+{v(3, f'8+math.sin({L}*40)*5')}+math.sin({L}*70)*1.2", f"q.target_y_rotation+{v(2, f'math.sin({L}*85)*9')}+(v.anda<0.05?math.clamp(math.sin({L}*23)*4-3,0,1)*22-math.clamp(math.sin({L}*19+90)*4-3,0,1)*22:0)", v(2, f"math.sin({L}*110)*4")]},
     'rightArm': {"rotation": [f"{P}*-1.0-{G}*118-{v(1, f'62+{BA}*52')}-{v(2, f'44+{FL}*20')}-{v(3, '34')}-{v(4, f'86+math.sin({L}*900)*9')}-{v(5, f'34+math.sin({L}*320)*34')}-{v(6, f'58+math.max(0,math.sin({L}*560))*34')}-{v(7, '164')}-{v(9, '90')}", f"-{G}*28-{v(4, '34')}-{v(6, '18')}-{v(9, '6')}", f"2.5+math.sin({L}*80)*1.6+{W}*3+{v(2, f'math.sin({L}*130)*8')}+{v(7, f'math.sin({L}*420)*16')}"]},
     'leftArm': {"rotation": [f"{P}*1.0-{v(1, '26')}-{v(2, f'38+math.sin({L}*170+80)*24')}-{v(3, '34')}-{v(5, f'40+math.sin({L}*320+180)*30')}-{v(6, '62')}-{v(7, '164')}-{v(9, f'78+math.max(0,math.sin({L}*150))*14')}", f"{v(6, '20')}+{v(9, '30')}", f"-2.5-math.sin({L}*80+30)*1.6-{W}*3-{v(7, f'math.sin({L}*420)*16')}"]},
     'rightLeg': {"rotation": [f"{P}*1.15-{v(3, '88')}+{v(5, '-26')}-{G}*18", v(3, '14'), 0]}, 'leftLeg': {"rotation": [f"{P}*-1.15-{v(3, '88')}+{v(5, '18')}+{G}*18", v(3, '-14'), 0]}}
    for n in ('cab', 'acab', 'bcab', 'ccab'):
        for k in range(5): o[f'{n}{k}'] = {"rotation": [f"math.sin({L}*96-{k * 46})*{4 + k * 1.5}+{W}*(18+math.sin({L}*420-{k * 50})*9)*{1 if k == 0 else .35}", 0, f"math.sin({L}*71-{k * 40}+{len(n) * 40 + ord(n[0])})*{4 + k}+{P}*0.1"]}
    for k in range(4): o[f'saia{k}'] = {"rotation": [f"-math.abs({P})*{(.55, .5, .06, .06)[k]}-{W}*2-math.sin({L}*85+{k * 60})*2-{v(3, '70' if k == 0 else '4')}", 0, 0]}
    o['aba0'] = {"rotation": [f"-math.abs({P})*0.62-{v(3, '76')}", 0, 0]}; o['aba1'] = {"rotation": [f"math.abs({P})*0.5+math.sin({L}*90)*2+{W}*6", 0, 0]}; o['laco'] = {"rotation": [f"math.sin({L}*100)*4+{W}*10", 0, f"{P}*0.1"]}
    for s in (0, 2): o[f'manga{s}'] = {"rotation": [f"math.sin({L}*105+{s * 60})*6+{W}*14", 0, 0]}
    return o
PRE = [f"v.anda=math.lerp(v.anda,{Q('andando')}?1:math.min(q.modified_move_speed*1.6,1),0.25);", f"v.fase=v.fase+q.delta_time*(520*({Q('andando')}?1:math.clamp(q.modified_move_speed*1.7,0,1.7)));", "v.passo=math.sin(v.fase)*36*v.anda;", "v.golpe=math.sin(math.clamp(v.attack_time,0,1)*180);"]
INI = ["v.anda=0;", "v.fase=0;"]
