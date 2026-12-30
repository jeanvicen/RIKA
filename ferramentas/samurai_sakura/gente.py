"""O povo da Sakura: gente com corpo de jogador, skin de 128x128 pintada uma a uma, cotovelo e joelho de verdade, homens e mulheres, cabelo solto de verdade e item do jogo na mao."""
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

K = 2   # a skin tem o dobro de pontos da do jogo; as contas do modelo continuam em 64
SAIA, MANGA, FAIXA, PELE_, FLOR_, OURO_, BARRA, PALHA, CAB_ = (56, 16, 8, 12), (56, 28, 8, 7), (56, 35, 8, 4), (56, 39, 4, 2), (56, 41, 4, 4), (60, 41, 4, 4), (56, 45, 8, 2), (0, 0, 8, 8), (24, 8, 8, 5)
ESTAMPA = ('flores', 'ondas', 'listras', 'folhas', 'xadrez', 'petalas', 'flores')
def lados(u, v, w, h, d): return {k: tuple(K * x for x in q) for k, q in dict(d=(u, v + d, d, h), f=(u + d, v + d, w, h), e=(u + d + w, v + d, d, h), c=(u + 2 * d + w, v + d, w, h), cima=(u + d, v, w, d), baixo=(u + d + w, v, w, d)).items()}
def skin(i):
    mulher, tipo, pl, cb, pent, olho, tec, det, cal, faixa, chap = TODOS[i]; im = Image.new('RGBA', (64 * K, 64 * K)); r = random.Random(900 + i); P = im.load(); A = 3 if mulher else 4; claro, escuro = PELES[pl]; c0, c1 = CAB[cb]; est = ESTAMPA[i % 7]
    mix = lambda a, b, t: mistura(rgb(a), rgb(b), max(0, min(1, t))); BR, PR = (255, 255, 255), (12, 8, 18)
    def ponto(x, y, c, k=1., a=1.):
        c = [max(0, min(255, int(v * k))) for v in rgb(c)]
        if a < 1 and P[x, y][3]: c = [int(p * (1 - a) + v * a) for p, v in zip(P[x, y], c)]
        P[x, y] = (*c, 255)
    def pano(q, c, dobra=.07, cc=None, tom=0.):     # tecido: dobras na vertical, luz em cima, sombra nas quinas
        x0, y0, w, h = q; f = [r.uniform(0, 6.3) for _ in range(3)]
        for y in range(h):
            for x in range(w):
                k = 1.09 + tom - .2 * y / max(1, h - 1) + dobra * (math.sin(x * 1.25 + f[0] + y * .05) * .7 + math.sin(x * .6 + f[1]) * .5) + r.uniform(-.012, .012) - (.09 if x in (0, w - 1) and w > 5 else 0); ponto(x0 + x, y0 + y, mix(c, cc, y / max(1, h - 1)) if cc else c, k)
    def pele(q, tom=0.):
        x0, y0, w, h = q; [ponto(x0 + x, y0 + y, mix(claro, escuro, .06 + tom + .3 * (y / max(1, h - 1)) ** 2 + (.22 if x in (0, w - 1) else 0) + r.uniform(-.02, .02))) for y in range(h) for x in range(w)]
    def fios(q, brilho=.32, ini=0, ondas=0.):   # cabelo: cada coluna e uma mecha, com o anel de luz no alto
        x0, y0, w, h = q; b = [r.uniform(.08, .5) for _ in range(w + 6)]
        for y in range(h):
            for x in range(w):
                t = b[x + int(ondas * math.sin(y * .7))] * .7 + b[(x // 2)] * .3; an = math.exp(-((y - h * brilho - 1.2 * math.sin(x * .9)) / max(1.4, h * .1)) ** 2); t = t * (1.05 - .45 * y / h) + an * .55; ponto(x0 + x, y0 + y, mix(c0, c1, t))
    def corta(q, y0=0, y1=0): return (q[0], q[1] + y0, q[2], (y1 or q[3]) - y0)
    def estampa(q, c, n=1, forca=.9):
        x0, y0, w, h = q; den = lambda x, y: 0 <= x < w and 0 <= y < h
        if est in ('flores', 'petalas'):
            for _ in range(n):
                x, y = r.randint(2, max(2, w - 3)), r.randint(2, max(2, h - 3)); miolo = '#ffe08a'
                if est == 'flores': [ponto(x0 + x + a, y0 + y + b, c, 1.04 if b < 0 else .94) for a, b in ((0, -1), (0, -2), (-1, -1), (1, -1), (-1, 0), (-2, 0), (1, 0), (2, 0), (0, 1), (-1, 1), (1, 1), (-1, 2), (1, 2)) if den(x + a, y + b)]; ponto(x0 + x, y0 + y, miolo)
                else: [ponto(x0 + x + a, y0 + y + b, c, 1 - .05 * k) for k, (a, b) in enumerate(((0, 0), (1, 0), (1, -1), (2, -1), (0, 1))) if den(x + a, y + b)]
        elif est == 'ondas': [ponto(x0 + x, y0 + y, c, 1, forca * .75) for y in range(h) for x in range(w) if (y + int(1.6 * math.sin(x * .8))) % 6 == 0]
        elif est == 'listras': [ponto(x0 + x, y0 + y, c, 1, .55) for y in range(h) for x in range(w) if x % 5 == 2]
        elif est == 'xadrez': [ponto(x0 + x, y0 + y, c, 1, .3) for y in range(h) for x in range(w) if (x // 3 + y // 3) % 2]
        elif est == 'folhas':
            for _ in range(n * 2): x, y = r.randint(1, max(1, w - 4)), r.randint(1, max(1, h - 4)); [ponto(x0 + x + a, y0 + y + b, c, .92 + .05 * a) for a, b in ((0, 2), (1, 1), (1, 2), (2, 0), (2, 1), (3, 0)) if den(x + a, y + b)]
    cab, cha, tro, jaq = lados(0, 0, 8, 8, 8), lados(32, 0, 8, 8, 8), lados(16, 16, 8, 12, 4), lados(16, 32, 8, 12, 4); bd, md, be, me = lados(40, 16, A, 12, 4), lados(40, 32, A, 12, 4), lados(32, 48, A, 12, 4), lados(48, 48, A, 12, 4); pd, od, pe, oe = lados(0, 16, 4, 12, 4), lados(0, 32, 4, 12, 4), lados(16, 48, 4, 12, 4), lados(0, 48, 4, 12, 4)
    FR = {'curto': (5, 5, 4, 5, 3, 4, 2, 3, 2, 4, 3, 5, 4, 5, 6, 6), 'coque': (4, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 3, 4), 'raspado': (2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2), 'espetado': (6, 5, 6, 3, 5, 4, 2, 5, 3, 2, 5, 4, 6, 3, 5, 6), 'rabo': (7, 6, 4, 4, 3, 2, 2, 1, 2, 2, 3, 3, 4, 5, 6, 7), 'longo': (12, 8, 5, 4, 5, 4, 4, 3, 4, 5, 4, 4, 5, 5, 8, 12), 'trancas': (9, 6, 5, 4, 3, 2, 1, 1, 1, 2, 3, 4, 4, 5, 6, 9), 'chanel': (12, 9, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 9, 12), 'maria': (8, 6, 5, 5, 4, 5, 4, 5, 4, 5, 4, 4, 5, 5, 6, 8)}[pent]
    if mulher and pent == 'coque': FR = (9, 6, 5, 4, 4, 3, 3, 2, 2, 1, 2, 3, 4, 5, 7, 9)
    if mulher and pent == 'rabo': FR = (10, 7, 5, 5, 4, 4, 3, 3, 4, 4, 5, 3, 4, 5, 7, 10)
    # ---- rosto: 16 x 16 pontos
    [pele(q) for q in cab.values()]; X, Y = cab['f'][:2]; F = lambda x, y, c, k=1., a=1.: ponto(X + x, Y + y, c, k, a)
    for y in range(16):
        for x in range(16): F(x, y, mix(claro, escuro, .02 + (.34 if x in (0, 15) else .1 if x in (1, 14) else 0) + (.18 if y > 13 else 0) + (.3 if y == 15 else 0) + (.16 if y in (5, 6) else 0)))
    if mulher: [F(x, 15, mix(claro, escuro, .75)) for x in (0, 1, 14, 15)]
    cor_ = mix(claro, (255, 96, 120), .5); lab = mix('#d8506c', escuro, .15 if pl < 3 else .4)
    [F(x if s == 0 else 15 - x, y, cor_, 1, (.55 if mulher else .2) * (1 if y == 11 else .6)) for s in (0, 1) for x in (1, 2, 3) for y in (11, 12)]
    iris0, iris1, sob = mix(olho, PR, .45), mix(olho, BR, .38), mix(c0, PR, .1)
    for s in (0, 1):
        E = lambda x, y, c, k=1., a=1.: F(x if s == 0 else 15 - x, y, c, k, a)
        if mulher:
            [E(x, 7, '#1a1018') for x in (2, 3, 4, 5)]; E(1, 8, '#1a1018'); E(1, 7, '#1a1018', 1, .55); E(1, 6, '#1a1018', 1, .4)
            [E(2, y, '#f7f4fb') for y in (8, 9)]; [E(3, y, c) for y, c in ((8, iris0), (9, olho), (10, iris1))]; [E(4, y, c) for y, c in ((8, mix(olho, PR, .8)), (9, mix(olho, PR, .5)), (10, iris1))]; [E(5, y, '#ece8f4') for y in (8, 9)]; ponto(X + (3 if s == 0 else 11), Y + 8, '#ffffff'); E(2, 10, mix(claro, escuro, .5)); E(5, 10, mix(claro, escuro, .35)); E(3, 11, mix(claro, escuro, .55), 1, .6); E(4, 11, mix(claro, escuro, .55), 1, .6)
            [E(x, 5 if x > 2 else 6, sob, 1.15, .75) for x in (2, 3, 4, 5) if max(FR[2:6] + FR[10:14]) < 5]
        else:
            [E(x, 7, mix('#1a1018', escuro, .15)) for x in (2, 3, 4, 5)]; E(2, 8, '#f3f0f6'); E(3, 8, iris0); E(4, 8, mix(olho, PR, .75)); E(5, 8, '#e6e2ec'); E(2, 9, '#e9e5ee'); E(3, 9, olho); E(4, 9, iris1); E(5, 9, '#dcd7e4'); ponto(X + (3 if s == 0 else 11), Y + 8, mix(olho, BR, .8)); [E(x, 10, mix(claro, escuro, .42)) for x in (3, 4)]
            [E(x, 5 + (x > 4), sob, 1.1) for x in (2, 3, 4, 5) if max(FR[2:6] + FR[10:14]) < 5]; E(2, 6, sob, 1, .6)
    F(7, 11, mix(claro, escuro, .45)); F(8, 11, mix(claro, escuro, .22)); F(8, 10, mix(claro, BR, .3)); F(7, 12, mix(claro, escuro, .3), 1, .5)
    if mulher: [F(x, 13, lab, .86 if x in (6, 9) else 1) for x in (6, 7, 8, 9)]; [F(x, 14, mix(lab, BR, .22)) for x in (7, 8)]
    else: [F(x, 13, mix(escuro, (90, 30, 30), .5)) for x in (6, 7, 8, 9)]; [F(x, 14, mix(claro, escuro, .55)) for x in (7, 8)]
    if not mulher and i in (4, 6, 9): [F(x, y, sob, 1.2, .55) for x, y in ((6, 15), (7, 15), (8, 15), (9, 15), (7, 14), (8, 14), (5, 12), (6, 12), (9, 12), (10, 12))]
    if tipo == 'g' and i % 14 == 9: [F(11, y, mix(claro, '#a8404a', .5), 1, .8) for y in (5, 6, 11, 12)]
    # ---- cabelo pintado: nuca, lados e franja em mechas
    longo = pent in ('longo', 'chanel', 'trancas', 'maria'); ras = pent == 'raspado'; [fios(cab[k], .4) for k in ('cima', 'c')]; [fios(corta(cab[k], 0, 7)) for k in 'de']
    X2, Y2 = cha['f'][:2]
    for x, n in enumerate(FR):
        t = r.uniform(.1, .5)
        for y in range(n): c = mix(c0, c1, t + (.5 if y in (2, 3) else 0) * (.6 + .4 * math.sin(x)) - .2 * (y == n - 1)); F(x, y, c); (not ras and y < n - (n > 3)) and ponto(X2 + x, Y2 + y, c, 1.06)
        if n < 10 and not ras: F(x, n, mix(claro, escuro, .5), 1, .6)
    if not ras:
        fios(cha['cima'], .45); fios(corta(cha['c'], 0, 16 if longo else 12), .3); [fios(corta(cha[k], 0, 7), .4) for k in 'de']; [fios((cha[k][0] + (0 if k == 'd' else 5), cha[k][1], 11, 15 if longo else 11), .3) for k in 'de']
        for k in 'de': [ponto(cha[k][0] + x, cha[k][1] + y, mix(c0, c1, r.uniform(.1, .4))) for x in ((13, 14, 15) if k == 'd' else (0, 1, 2)) for y in range(7, FR[0])]
    if tipo == 'g' or (tipo == 't' and i % 3 == 0 and not mulher): [ponto(cha[L][0] + x, cha[L][1] + y, faixa if tipo == 'g' else '#f6f2ea', 1.1 - .12 * (y - 3) + (.06 if x % 4 == 0 else 0)) for L in 'dfec' for x in range(16) for y in (3, 4, 5)]
    if tipo == 'g': [ponto(X2 + x, Y2 + y, '#ffe9a8' if (x + y) % 2 else '#e0a83c') for x in (6, 7, 8, 9) for y in (3, 4, 5)]
    # ---- quimono
    [pano(q, tec) for q in tro.values()]; X, Y = tro['f'][:2]; [estampa(corta(tro[k], 0, 13), det, 1, .8) for k in 'fc']; alt = 7 if mulher else 8
    for y in range(alt + 3):
        a = 4.6 - y * 4.6 / alt
        for x in range(16):
            dx = abs(x - 7.5)
            if dx < a - .4: ponto(X + x, Y + y, mix(claro, escuro, .12 + .3 * (y == 0) + (.2 if dx > a - 1.4 else 0)))
            elif dx < a + .8: ponto(X + x, Y + y, '#fbf7f2', .98)
            elif dx < a + 2.6: ponto(X + x, Y + y, det, 1.05 - .08 * (dx > a + 1.8))
    [ponto(X + x, Y + y, det, .96) for y in range(alt + 1, 14) for x in (8 + (y - alt) // 3, 9 + (y - alt) // 3)]
    for q in 'fdec':
        x0, y0, w, _ = tro[q]
        for y in range(13, 20): [ponto(x0 + x, y0 + y, faixa, 1.12 - .035 * (y - 13) + (.09 if (x + y) % 4 == 0 else 0) - (.18 if y in (13, 19) else 0)) for x in range(w)]
        [ponto(x0 + x, y0 + 16, det if mulher else mix(faixa, PR, .45), 1.05) for x in range(w)]
    [ponto(X + x, Y + y, '#ffe9a8' if y == 15 else '#d9a13c') for x in (7, 8) for y in (15, 16, 17)]
    if tipo != 't' or i % 2 == 0:     # haori aberto na frente, com barra desenhada
        manto = mix(tec, PR, .2) if tipo != 'g' else mix(tec, det, .08)
        for k in 'dec': q = jaq[k]; pano(q, manto, .06); estampa(corta(q, 2, 20), det, 2 if k == 'c' else 1); [ponto(q[0] + x, q[1] + y, det, 1.05 - .06 * (y - 21)) for x in range(q[2]) for y in (21, 23)]; [ponto(q[0] + x, q[1] + 22, mix(det, PR, .15 if (x // 2) % 2 else .5)) for x in range(q[2])]
        x0, y0 = jaq['f'][:2]; [ponto(x0 + x, y0 + y, det if x in (3, 12) else manto, 1.08 - .012 * y) for x in (0, 1, 2, 3, 12, 13, 14, 15) for y in range(24)]; pano(jaq['cima'], manto, .02)
        if tipo == 'n': cx, cy = jaq['c'][0] + 8, jaq['c'][1] + 6; [ponto(cx + a, cy + b, '#ffe08a' if a * a + b * b < 2 else det) for a in range(-3, 4) for b in range(-3, 4) if 1 < math.hypot(a, b) < 3.4 and (math.atan2(b, a) * 5 / 6.283) % 1 > .22 or a * a + b * b < 2]
    if tipo == 'g':     # peitoral de laminas atadas
        x0, y0 = jaq['f'][:2]; ferro = mix('#2a2530', tec, .2)
        for y in range(1, 13): [ponto(x0 + x, y0 + y, faixa if y % 4 == 0 else ferro, 1.25 - .16 * (y % 4) + (.1 if x % 3 == 0 and y % 4 == 1 else 0)) for x in range(3, 13)]
        [ponto(x0 + 8 + a, y0 + 5 + b, '#ffd9e6' if a * a + b * b else '#ffe08a') for a, b in ((0, 0), (0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, -1))]
    for L, M in ((bd, md), (be, me)):
        [pano(q, tec, .05) for q in L.values()]; [pele(corta(L[k], 18), .04) for k in 'dfec']; pele(L['baixo'], .1); [ponto(L[k][0] + x, L[k][1] + 23, mix(claro, escuro, .5)) for k in 'fc' for x in range(1, L[k][2], 2)]
        for k in 'dfec':
            q = M[k]; pano(corta(q, 0, 17), tec, .06, tom=.05); estampa(corta(q, 1, 14), det, 1); [ponto(q[0] + x, q[1] + y, det, 1.08 - .06 * (y - 15)) for x in range(q[2]) for y in (15, 17)]; [ponto(q[0] + x, q[1] + 16, mix(det, PR, .12 if (x // 2) % 2 else .45)) for x in range(q[2])]
            if tipo == 'g': [ponto(q[0] + x, q[1] + y, faixa if y % 3 == 2 else mix('#2a2530', tec, .2), 1.3 - .14 * (y % 3)) for x in range(q[2]) for y in range(9)]; [ponto(q[0] + x, q[1] + y, '#3a3542', 1.3 - .05 * (y - 12) + (.2 if x % 3 == 0 else 0)) for x in range(q[2]) for y in range(12, 18)]
        pano(M['cima'], tec if tipo != 'g' else '#2a2530', .02, tom=.1)
    for L, M in ((pd, od), (pe, oe)):
        [pano(q, cal, .1) for q in L.values()]
        for k in 'dfec': q = L[k]; [ponto(q[0] + x, q[1] + y, '#f7f1e6' if y < 22 else '#b98f52', 1.03 - .03 * (y - 18) - (.1 if x == 3 and k == 'f' else 0)) for x in range(q[2]) for y in range(18, 24)]; k == 'f' and [ponto(q[0] + x, q[1] + 20, '#b8324a' if mulher else '#3a2a26') for x in (1, 2, 5, 6)]
        [ponto(L['baixo'][0] + x, L['baixo'][1] + y, '#a67c42', .9 + .1 * (y % 2)) for x in range(8) for y in range(8)]
        for k in 'dfec':
            q = M[k]; [ponto(q[0] + x, q[1] + y, cal, (1.16 if x % 4 < 2 else .86) - .008 * y) for x in range(q[2]) for y in range(17)]; [ponto(q[0] + x, q[1] + 16, det) for x in range(q[2])]
            if tipo == 'g': [ponto(q[0] + x, q[1] + y, faixa if y in (11, 17) else '#3a3542', 1.3 - .04 * (y - 11) + (.2 if x % 3 == 0 else 0)) for x in range(q[2]) for y in range(11, 18)]
    # ---- retalhos usados pelas pecas em 3d
    R = lambda q: tuple(K * v for v in q); s_ = R(SAIA); pano(s_, tec, .09, mix(tec, det, .28)); estampa(corta(s_, 3, 22), det, 3); [ponto(s_[0] + x, s_[1] + y, det, 1.05) for x in range(16) for y in (22, 23)]
    m_ = R(MANGA); pano(m_, tec, .06, mix(tec, det, .3)); estampa(corta(m_, 2, 13), det, 2); [ponto(m_[0] + x, m_[1] + y, det, 1.05) for x in range(16) for y in (12, 13)]
    f_ = R(FAIXA); [ponto(f_[0] + x, f_[1] + y, faixa, 1.14 - .03 * y + (.1 if (x + y) % 4 == 0 else 0)) for x in range(16) for y in range(8)]; pele(R(PELE_)); q = R(FLOR_); fl = det if sum(rgb(det)) > 420 else '#ffb7d2'; [ponto(q[0] + x, q[1] + y, mix(fl, BR, .5 - .07 * y)) for x in range(8) for y in range(8)]; q = R(OURO_); [ponto(q[0] + x, q[1] + y, mix('#ffe9a8', '#c98a2a', y / 8 + (x % 3) * .08)) for x in range(8) for y in range(8)]; q = R(BARRA); [ponto(q[0] + x, q[1] + y, det, 1.06 - .05 * y) for x in range(16) for y in range(4)]
    q = R(PALHA); [ponto(x, y, mix('#e8c987', '#a87a3a', .25 + .35 * ((x + (y // 2) * 2) % 4 < 2) + r.uniform(-.1, .1) + (.25 if y % 4 == 3 else 0))) for x in range(16) for y in range(16)]
    return im
OMB = {0: 22, 1: 21.5}
def modelo(i):
    """corpo de jogador com cotovelo e joelho, e cabelo, saia, mangas, laco e chapeu soltos em 3d"""
    mulher, tipo, pl, cb, pent, olho, tec, det, cal, faixa, chap = TODOS[i]; A = 3 if mulher else 4; B = []
    def osso(n, pai, piv, cubos=(), rot=None): b = {"name": n, "pivot": [round(x, 3) for x in piv]}; pai and b.update(parent=pai); rot and b.update(rotation=list(rot)); cubos and b.update(cubes=list(cubos)); B.append(b); return n
    cx = lambda o, t, uv, inf=0: {"origin": list(o), "size": list(t), "uv": list(uv), **({"inflate": inf} if inf else {})}
    def parte(o, t, uv, de, ate, inf=0.):     # um pedaco (de..ate, contado de cima) de uma caixa da skin
        (x, y, z), (w, h, d), (u, v) = o, t, uv; a = ate - de; f = lambda u0, w0: {"uv": [u0, v + d + de], "uv_size": [w0, a]}
        return {"origin": [round(x - inf, 3), y + h - ate - (inf if ate == h else 0), round(z - inf, 3)], "size": [w + 2 * inf, a + (inf if ate == h else 0) + (inf if de == 0 else 0), d + 2 * inf], "uv": {"east": f(u, d), "north": f(u + d, w), "west": f(u + d + w, d), "south": f(u + 2 * d + w, w), "up": {"uv": [u + d, v] if de == 0 else [u + d, v + d + de], "uv_size": [w, d] if de == 0 else [w, 1]}, "down": {"uv": [u + d + w, v + d] if ate == h else [u + d, v + d + ate - 1], "uv_size": [w, -d] if ate == h else [w, 1]}}}
    def liso(o, t, uv, rot=None, piv=None):
        u, v, w, h = uv; c = {"origin": [round(x, 3) for x in o], "size": [round(x, 3) for x in t], "uv": {f: {"uv": [u, v], "uv_size": [w, h]} for f in ('north', 'south', 'east', 'west')}}; c['uv'].update({f: {"uv": [u, v], "uv_size": [w, min(h, 1)]} for f in ('up', 'down')})
        if rot: c.update(rotation=list(rot), pivot=[round(x, 3) for x in (piv or o)])
        return c
    osso('root', None, (0, 0, 0)); osso('waist', 'root', (0, 12, 0)); osso('body', 'waist', (0, 12, 0), [cx((-4, 12, -2), (8, 12, 4), (16, 16)), cx((-4, 12, -2), (8, 12, 4), (16, 32), .3)])
    osso('head', 'body', (0, 24, 0), [cx((-4, 24, -4), (8, 8, 8), (0, 0)), cx((-4, 24, -4), (8, 8, 8), (32, 0), .4)]); hp = 2 if mulher else 1.5
    osso('palpebra', 'head', (0, 28.5, -4), [liso((x, 28.5 - hp, -4.06), (2, hp, .05), PELE_) for x in (-3, 1)] + [liso((x, 28.5 - hp, -4.08), (2, .28, .05), (8, 8, 1, 1)) for x in (-3, 1)])
    for s, l, u, v in ((-1, 'right', (40, 16), (40, 32)), (1, 'left', (32, 48), (48, 48))):
        x = -4 - A if s < 0 else 4; meio = x + A / 2; o, t = (x, 12, -2), (A, 12, 4); Oy = OMB[mulher]
        osso(l + 'Arm', 'body', (s * 5, Oy, 0), [parte(o, t, u, 0, 6), parte(o, t, v, 0, 6, .28)] + ([liso((x - .7 if s < 0 else x + .1, 20.2 - k * 1.7, -2.7), (A + .6, 2, 5.4), (44, 36 + k * 1.5, 3, 1.5), (0, 0, s * -(9 + k * 7)), (meio, 22, 0)) for k in range(3)] if tipo == 'g' else []))
        osso(l + 'Fore', l + 'Arm', (meio, 18, 2), [parte(o, t, u, 6, 12), parte(o, t, v, 6, 9, .28)]); osso(l + 'Item', l + 'Fore', (s * (6 if not mulher else 5.5), 15, 1))
        if tipo == 'n' or (mulher and tipo == 't'): f = 7.4 if tipo == 'n' else 5.6; osso(f'manga{s + 1}', l + 'Fore', (meio, 16.6, .6), [liso((x - .3, 16.8 - f, -1.4), (A + .6, f, 3.9), MANGA)]); osso(f'mangab{s + 1}', f'manga{s + 1}', (meio, 16.8 - f, .6), [liso((x - .34, 16.8 - f - 2.2, -1.2), (A + .68, 2.3, 3.6), MANGA), liso((x - .4, 16.8 - f - 2.6, -1.25), (A + .8, .5, 3.7), BARRA)])
    for s, l, u, v in ((-1, 'right', (0, 16), (0, 32)), (1, 'left', (16, 48), (0, 48))): x = -3.9 if s < 0 else -.1; o, t = (x, 0, -2), (4, 12, 4); osso(l + 'Leg', 'root', (s * 1.9, 12, 0), [parte(o, t, u, 0, 6), parte(o, t, v, 0, 6, .26)]); osso(l + 'Shin', l + 'Leg', (s * 1.9, 6, -2), [parte(o, t, u, 6, 12), parte(o, t, v, 6, 9, .26)])
    if mulher and tipo != 'g':     # saia em quatro panos, cada um com duas dobras
        for k, (a, w, z) in enumerate(((0, 8.8, -2.5), (180, 8.8, -2.5), (90, 5.4, -4.4), (270, 5.4, -4.4))):
            osso(f'saia{k}', 'body', (0, 12.6, 0), [liso((-w / 2, 7.4, z - .4), (w, 5.6, .5), SAIA[:3] + (6,), (3, 0, 0), (0, 12.6, z))], (0, a, 0)); osso(f'saiab{k}', f'saia{k}', (0, 7.5, z), [liso((-w / 2 - .22, 2.6, z - .75), (w + .44, 5.1, .5), (56, 22, 8, 6), (5, 0, 0), (0, 7.6, z - .1)), liso((-w / 2 - .3, 2.1, z - .85), (w + .6, .7, .66), BARRA, (5, 0, 0), (0, 7.6, z - .1))])
        osso('laco', 'body', (0, 15.4, 2.4), [liso((-5, 13.8, 2.4), (4.6, 3.6, 1.1), FAIXA, (0, 0, 16), (0, 15.4, 2.6)), liso((.4, 13.8, 2.4), (4.6, 3.6, 1.1), FAIXA, (0, 0, -16), (0, 15.4, 2.6)), liso((-1, 14.3, 2.2), (2, 2.3, 1.7), FAIXA)]); [osso(f'lacofita{j}', 'laco', (j * 2.4 - 1.2, 14.4, 2.9), [liso((j * 2.4 - 2.2, 7.8, 2.7), (2, 6.8, .4), FAIXA), liso((j * 2.4 - 2.3, 7.3, 2.65), (2.2, .6, .5), BARRA)], (0, 0, 8 - j * 16)) for j in (0, 1)]
    else:
        for k, z in enumerate((-2.5, 2.5)): osso(f'aba{k}', 'body', (0, 12.6, z), [liso((-4.3, 8.4, z - .3), (8.6, 4.6, .6), SAIA[:3] + (6,))]); osso(f'abab{k}', f'aba{k}', (0, 8.5, z), [liso((-4.35, 4.8 if tipo != 't' else 6.4, z - .32), (8.7, 3.8 if tipo != 't' else 2.2, .6), (56, 22, 8, 6)), liso((-4.45, 4.3 if tipo != 't' else 5.9, z - .36), (8.9, .7, .72), BARRA)])
    # correntes que balancam: o numero e o gomo, o comeco do nome diz de que lado fica
    def corrente(nome, x, y, z, segs, w, h, d, ang, uv=CAB_, afina=.28, ponta=None):
        for k in range(segs):
            lw = max(.7, w - k * afina); o = [liso((x - lw / 2, y - (k + 1) * h - .2, z - d / 2), (lw, h + .4, max(.5, d - k * .16)), uv)]
            if ponta and k == segs - 1: o.append(liso((x - lw / 2 - .15, y - segs * h - .7, z - d / 2 - .1), (lw + .3, .8, d), ponta))
            osso(f'{nome}{k}', 'head' if k == 0 else f'{nome}{k - 1}', (x, y - k * h, z), o, (ang if k == 0 else -ang * .35, 0, 0))
    def flor(nome, x, y, z, ry, t=1.):     # enfeite de cabelo: cinco petalas e miolo de ouro
        osso(nome, 'head', (x, y, z), [liso((x - .8 * t, y + .3 * t, z - .2), (1.6 * t, 1.7 * t, .4), FLOR_, (0, 0, a * 72), (x, y, z)) for a in range(5)] + [liso((x - .5 * t, y - .5 * t, z - .4), (t, t, .8), OURO_)], (0, ry, 0))
    if mulher or pent in ('longo',): [corrente(p + 'frente', s * 4.15, 27.6, -3.7, 3, 1.3, 1.9 if pent != 'coque' else 1.4, 1, -3) for s, p in ((-1, 'a'), (1, 'b'))]
    if pent == 'rabo': corrente('cab', 0, 31.8, 4.8, 6, 3, 2.7, 2.3, 32, afina=.36); corrente('acab', -1, 31.4, 4.9, 4, 1.4, 2.6, 1.4, 40); corrente('bcab', 1, 31.4, 4.9, 4, 1.4, 2.6, 1.4, 40); osso('no', 'head', (0, 31.4, 4.8), [liso((-1.4, 30.8, 4), (2.8, 1.5, 2), FAIXA)])
    if pent == 'longo': [corrente('abc'[k] + 'cab', (k - 1) * 2.8, 27, 4.1, 5 if mulher else 4, 3.1, 2.9, 1.5, 4, afina=.22) for k in range(3)]
    if pent == 'trancas': [corrente(p + 'cab', s * 3.8, 26, 2.2, 6, 1.9, 2, 1.9, 2, afina=.12, ponta=FAIXA) for s, p in ((-1, 'a'), (1, 'b'))]
    if pent == 'maria': [corrente(p + 'cab', s * 5, 30.8, 1.4, 6, 2.4, 2.5, 2.2, 5, afina=.3) for s, p in ((-1, 'a'), (1, 'b'))]; osso('no', 'head', (0, 30, 1), [liso((s * 4.9 - 1, 30.2, .4), (2, 1.6, 2), FAIXA) for s in (-1, 1)])
    if pent == 'coque':
        osso('coque', 'head', (0, 32, 2), [liso((-2.1, 31.6, .4), (4.2, 3, 4), CAB_), liso((-1.5, 31.2, 1), (3, 4.4, 2.8), CAB_), liso((-1.7, 31.8, .1), (3.4, 1, 4.6), FAIXA), liso((-4, 33.2, 2), (8, .5, .5), OURO_, (0, 0, 14), (0, 33.2, 2))]); mulher and osso('pingente', 'head', (3.9, 34, 2.2), [liso((3.7, 31.4, 2), (.4, 2.6, .4), OURO_), liso((3.3, 30.4, 1.6), (1.2, 1.2, 1.2), FLOR_)])
        if not mulher: corrente('cab', 0, 31, 4.3, 3, 1.6, 2.2, 1.2, 14)
    if pent == 'espetado': osso('espeto', 'head', (0, 31, 0), [liso((x - 1.4, 30.4, z - 1.4), (2.8, h, 2.8), CAB_, (rx, 0, rz), (x, 31, z)) for x, z, rx, rz, h in ((-2.6, -2.6, 26, 24, 3.4), (0, -3, 32, 4, 3.9), (2.6, -2.6, 26, -24, 3.4), (-3, .4, -4, 34, 3.6), (0, 0, -8, 6, 3.9), (3, .4, -4, -34, 3.6), (-2, 3, -38, 18, 3.6), (2, 3, -38, -18, 3.6), (0, 3.4, -58, 0, 3.4))])
    if pent == 'chanel': osso('chanel', 'head', (0, 28, 0), [liso((-4.9, 23, -2.4), (1.1, 6, 7.2), CAB_), liso((3.8, 23, -2.4), (1.1, 6, 7.2), CAB_), liso((-4.8, 23, 3.9), (9.6, 6, 1.1), CAB_)])
    if mulher and not chap and i % 2 == 0: flor('enfeite', 4.6, 30, -1.6, 90, 1.1); [corrente(p + 'fio', 4.9, 29.2, z, 3, .5, 1.1, .5, 0, FLOR_, 0) for p, z in (('a', -2), ('b', -1.1))]
    if tipo == 'g': [corrente(p + 'tira', s * .9, 30, 4.7, 5, 1.1, 1.9, .3, 26, FAIXA, .06) for s, p in ((-1, 'a'), (1, 'b'))]; osso('notira', 'head', (0, 30, 4.6), [liso((-1, 29.3, 4.2), (2, 1.4, .9), FAIXA)])
    if chap:
        osso('chapeu', 'head', (0, 31.5, 0), [liso((-r_, 31 + k * .95, -r_), (2 * r_, 1, 2 * r_), PALHA, (0, 45 * (k % 2), 0), (0, 31, 0)) for k, r_ in enumerate((6.6, 5.6, 4.6, 3.5, 2.3, 1.1))]); [corrente(p + 'fio', s * 4.6, 31, 0, 4, .5, 2, .5, 0, FAIXA, 0) for s, p in ((-1, 'a'), (1, 'b'))]
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.njsakura.gente_{i}", "texture_width": 64, "texture_height": 64, "visible_bounds_width": 3.5, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1.2, 0]}, "bones": B}]}
def arma(pos):
    """katana na mao e bainha na cintura, no mesmo esqueleto"""
    from geo import Geo
    g = Geo('gente_arma', pos, 4, 4, 1.2); g.osso('root'); g.osso('waist', 'root', (0, 12, 0)); g.osso('body', 'waist', (0, 12, 0)); g.osso('rightArm', 'body', (-5, 22, 0)); g.osso('rightFore', 'rightArm', (-6, 18, 2)); g.osso('rightItem', 'rightFore', (-6, 15, 1)); I = g.osso('katana', 'rightItem', (-6, 13, 0), (82, 0, 0))
    X, Y = -6, 13; g.cano(I, (X, Y - 3.4, 0), (X, Y + 2.4, 0), .55, .6, 'punho', 7); g.cano(I, (X, Y + 2.2, 0), (X, Y + 2.8, 0), 1.5, 1.5, 'ouro', 8)
    n = 9; H = 19.; cv = lambda t: t * t * 2.4; lg = lambda t: 1.35 * (1 - .28 * t); quads = []; uvs = []
    P = lambda x, t, k: (X + x, Y + 2.7 + H * t, cv(t) + lg(t) * (.5 - k))
    for s in (-1, 1):
        for xa, ka, xb, kb, tx in ((.14, 0, .17, .4, 'aco'), (.17, .4, .02, 1, 'fio_guardia')):
            px, py = g.pos[tx]
            for i in range(n): a, b = i / n, (i + 1) / n; q = [P(s * xa, a, ka), P(s * xb, a, kb), P(s * xb, b, kb), P(s * xa, b, ka)]; v = [(px + 2, py + 2 + a * 28), (px + 28, py + 2 + a * 28), (px + 28, py + 2 + b * 28), (px + 2, py + 2 + b * 28)]; quads.append(q if s > 0 else q[::-1]); uvs.append(v if s > 0 else v[::-1])
        px, py = g.pos['aco']; bico = (X, Y + 2.7 + H + 2, cv(1) + .9); q = [P(s * .14, 1, 0), P(s * .02, 1, 1), bico, bico]; q = q if s > 0 else [q[1], q[0], bico, bico]; quads.append(q); uvs.append([(px + 2, py + 2), (px + 28, py + 2), (px + 16, py + 28), (px + 16, py + 28)])
    g.malha(g.osso('laminag', I, (X, Y + 2.7, 0)), quads, uvs=uvs)
    b = g.osso('bainha', 'body', (4.6, 13, 0), (62, 0, 0)); [g.cano(b, (4.7, 13 - k * 3 + 3, -k * k * .05), (4.7, 9.9 - k * 3 + 3, -(k + 1) ** 2 * .05), .75, .72, 'laca_trovao' if k else 'ouro', 7) for k in range(6)]
    return g
Q = lambda n: f"q.property('njsakura:{n}')"
L = '(q.life_time+v.r)'; AC = 'v.ac'
def anims():
    """a pose de cada hora e montada aqui; cabelo, mangas, saia e fitas seguem as molas calculadas em PRE
    1 bater com a ferramenta, 2 conversar, 3 sentar, 4 comer, 5 plantar, 6 montar peca, 7 festejar, 8 dormir, 9 mirar, 10 em guarda, 11 carregar, 12 acenar, 13 varrer"""
    v = lambda n, e: f"({AC}=={n}?({e}):0)"; W = 'v.anda'; G = 'v.golpe'; SF = 'math.sin(v.fase)'; CF = 'math.cos(v.fase)'
    BA = "v.bate"; s = lambda vel, f=0, a=1: f"math.sin({L}*{vel}+{f})*{a}"
    o = {
     'root': {"position": [0, f"math.abs({CF})*{W}*1.0-12*(1-math.cos(v.ag))+{v(3, '-9.6')}+{v(8, '-10.4')}+{v(7, f'math.abs(math.sin({L}*420))*2.6')}", 0], "rotation": [v(8, '-90'), 0, 0]},
     'body': {"rotation": [f"{W}*(4+v.corre*9)+{s(90, 0, .9)}+{v(1, f'6+{BA}*14')}+{v(5, f'38+{s(160, 0, 7)}')}+{v(6, '12')}+{v(10, '9')}+{v(11, '-5')}+{v(13, f'14+{s(200, 0, 4)}')}+{G}*14+v.m1*-0.12+v.ag*0.25", f"{SF}*{W}*-6+{v(1, f'{BA}*-15')}+{G}*-26+{v(2, s(70, 0, 5))}+{v(10, '-24')}+{v(13, s(200, 0, 16))}+{v(9, '-30')}", f"{v(7, s(210, 0, 5))}+v.lado*0.18+{v(2, s(48, 0, 2))}+(v.anda<0.05?{s(27, 0, 1.4)}:0)"]},
     'head': {"rotation": [f"q.target_x_rotation-{W}*(3+v.corre*7)+{v(1, '10')}+{v(4, f'10+{s(900, 0, 4)}')}+{v(5, '-4')}+{v(6, f'20+{s(150, 0, 4)}')}+{v(2, s(260, 0, 4))}+{v(3, f'6+{s(40, 0, 4)}')}+{v(10, '-7')}+{v(13, '12')}+{s(70, 40, 1.2)}", f"q.target_y_rotation+{v(2, s(85, 0, 9))}+{v(10, '22')}+{v(9, '28')}+(v.anda<0.05?v.olha:0)", f"{v(2, s(110, 0, 5))}+v.lado*-0.1+{v(12, '7')}"]},
     'rightArm': {"rotation": [f"{SF}*{W}*-(30+v.corre*22)-{G}*112-{v(1, f'70+{BA}*56')}-{v(2, f'34+{s(210, 0, 16)}')}-{v(3, '26')}-{v(4, f'52+{s(900, 0, 5)}')}-{v(5, f'38+{s(320, 0, 26)}')}-{v(6, f'44+math.max(0,math.sin({L}*560))*26')}-{v(7, f'150+{s(420, 0, 14)}')}-{v(9, '88')}-{v(10, '52')}-{v(11, '34')}-{v(12, '150')}-{v(13, f'46+{s(200, 0, 14)}')}", f"-{G}*28-{v(4, '30')}-{v(6, '18')}-{v(10, '26')}-{v(11, '12')}-{v(13, '20')}+{v(9, '30')}", f"3+{s(80, 0, 1.6)}+{W}*3+v.lado*0.25+math.abs(v.m2)*0.12+{v(2, s(130, 0, 8))}+{v(7, s(420, 0, 14))}+{v(12, f'14+{s(380, 0, 16)}')}"]},
     'rightFore': {"rotation": [f"-6-{W}*(16+v.corre*52+{SF}*8)-{v(1, f'46-{BA}*36')}-{v(2, f'46+{s(210, 60, 22)}')}-{v(3, '34')}-{v(4, f'72+{s(900, 0, 10)}')}-{v(5, '20')}-{v(6, f'58-math.max(0,math.sin({L}*560))*30')}-{v(7, '16')}-{v(10, '46')}-{v(11, '62')}-{v(12, '24')}-{v(13, '40')}+{G}*4", 0, 0]},
     'leftArm': {"rotation": [f"{SF}*{W}*(30+v.corre*22)-{v(1, f'44+{BA}*34')}-{v(2, f'26+{s(170, 80, 18)}')}-{v(3, '26')}-{v(5, f'42+{s(320, 180, 24)}')}-{v(6, '48')}-{v(7, f'150+{s(420, 90, 14)}')}-{v(9, f'64+math.max(0,math.sin({L}*150))*-14')}-{v(10, '46')}-{v(11, '34')}-{v(13, f'52+{s(200, 0, 14)}')}-{G}*20", f"{v(1, '24')}+{v(6, '20')}+{v(9, '34')}+{v(10, '40')}+{v(11, '12')}+{v(13, '34')}", f"-3-{s(80, 30, 1.6)}-{W}*3+v.lado*0.25-math.abs(v.m2)*0.12-{v(7, s(420, 0, 14))}-{v(12, '4')}"]},
     'leftFore': {"rotation": [f"-6-{W}*(16+v.corre*52-{SF}*8)-{v(1, f'52-{BA}*24')}-{v(2, f'40+{s(170, 140, 20)}')}-{v(3, '34')}-{v(5, '22')}-{v(6, '54')}-{v(7, '16')}-{v(9, f'math.max(0,math.sin({L}*150))*70')}-{v(10, '50')}-{v(11, '62')}-{v(13, '36')}-{G}*30", 0, 0]},
     'rightLeg': {"rotation": [f"{SF}*{W}*(30+v.corre*16)-v.ag-{v(3, '82')}-{G}*20-{v(1, '10')}-{v(10, '20')}+{v(9, '12')}", f"{v(3, '12')}+{v(10, '14')}", v(10, '3')]}, 'rightShin': {"rotation": [f"{W}*(5+math.max(0,-{CF})*(46+v.corre*40))+2*v.ag+{v(3, '84')}+{G}*18+{v(1, '14')}+{v(10, '22')}", 0, 0]},
     'leftLeg': {"rotation": [f"{SF}*{W}*-(30+v.corre*16)-v.ag-{v(3, '82')}+{G}*16+{v(1, '12')}+{v(10, '20')}-{v(9, '10')}", f"-{v(3, '12')}", f"-{v(10, '3')}"]}, 'leftShin': {"rotation": [f"{W}*(5+math.max(0,{CF})*(46+v.corre*40))+2*v.ag+{v(3, '84')}+{G}*14+{v(1, '4')}+{v(10, '6')}", 0, 0]},
     'palpebra': {"scale": [1, f"{AC}==8?1:v.pisca", 1]}}
    # cabelo: pende na vertical mesmo com a cabeca baixa, atrasa no andar, abre no giro e sobe na queda
    pend = "math.clamp(q.target_x_rotation+v.tronco,-30,50)"
    for n in ('cab', 'acab', 'bcab', 'ccab', 'atira', 'btira', 'afrente', 'bfrente', 'afio', 'bfio'):
        leve = 1.5 if 'tira' in n else 1.; f0 = len(n) * 40 + ord(n[0]) * 7; lim = 'math.max(-4,' if ('cab' in n or 'tira' in n) else '('
        for k in range(6):
            m = 'v.m1' if k < 1 else 'v.m2' if k < 3 else 'v.m3'; quanto = r3((.75 if k == 0 else .34) * leve * (.55 if 'frente' in n else 1)); base = f"-({pend})*{.8 if k == 0 else 0}" if k == 0 else '0'
            o[f'{n}{k}'] = {"rotation": [f"{lim}{base}+{m}*{quanto}+{s(96, -k * 46 + f0, r3((1.6 + k * .9) * leve))})", 0, f"v.lado{'' if k < 2 else '2'}*{r3((.5 if k == 0 else .26) * leve)}+{s(71, -k * 40 + f0, r3((1.4 + k * .7) * leve))}"]}
    for k in range(4): perna = (f"math.max(v.pd,v.pe)", f"math.max(-v.pd,-v.pe)", "0", "0")[k]; ld = (0, 0, 1, -1)[k]; o[f'saia{k}'] = {"rotation": [f"-math.max(0,({perna})*0.86)-{('v.m1*-0.18', 'math.max(-6,v.m1*0.5)', 'v.lado*0.4', 'v.lado*-0.4')[k]}-{s(85, k * 60, 1.8)}-{v(3, '78' if k == 0 else '2')}-math.abs(v.lado)*0.18", 0, 0]}; o[f'saiab{k}'] = {"rotation": [f"math.max(0,({perna})*0.5)-{('v.m2*-0.1', 'math.max(-4,v.m2*0.45)', 'v.lado2*0.4', 'v.lado2*-0.4')[k]}-{s(110, k * 80 + 50, 3)}+{v(3, '70' if k == 0 else '0')}-math.abs(v.lado2)*0.22", 0, 0]}
    o['aba0'] = {"rotation": [f"-math.max(0,math.max(v.pd,v.pe)*0.8)-{v(3, '78')}+v.m1*0.12", 0, "v.lado*0.12"]}; o['aba1'] = {"rotation": [f"math.max(0,math.max(-v.pd,-v.pe)*0.8)+math.max(-3,v.m1*0.5)+{s(90, 0, 2)}", 0, "v.lado*0.12"]}; o['abab0'] = {"rotation": [f"math.max(0,math.max(v.pd,v.pe)*0.45)+{v(3, '66')}+{s(120, 40, 2)}", 0, 0]}; o['abab1'] = {"rotation": [f"-math.max(0,math.max(-v.pd,-v.pe)*0.3)+math.max(-3,v.m2*0.4)+{s(120, 90, 3)}", 0, 0]}
    o['laco'] = {"rotation": [f"{s(100, 0, 3)}+v.m1*0.3", 0, "v.lado*0.2"]}; [o.__setitem__(f'lacofita{j}', {"rotation": [f"math.max(-2,v.m2*0.9)+{s(104, j * 70, 4)}", 0, f"v.lado2*0.5+{s(77, j * 90, 3)}"]}) for j in (0, 1)]
    # a manga comprida cai sempre para o chao, por mais que o braco suba
    for j, (b, c) in ((0, ('v.bd', 'v.cd')), (2, ('v.be', 'v.ce'))): o[f'manga{j}'] = {"rotation": [f"math.clamp(-({b}+{c}+v.tronco)*0.9,-20,120)+v.m1*0.5+{s(105, j * 60, 3)}", 0, f"v.lado*0.4+{s(83, j * 50, 3)}"]}; o[f'mangab{j}'] = {"rotation": [f"v.m2*0.45+{s(118, j * 60 - 50, 5)}", 0, f"v.lado2*0.3+{s(97, j * 50 - 40, 4)}"]}
    o['pingente'] = {"rotation": [f"v.m2*1.2-({pend})+{s(130, 0, 6)}", 0, f"v.lado2*0.9+{s(101, 0, 7)}"]}; o['chapeu'] = {"rotation": ["v.m1*-0.05", 0, "v.lado*0.06"]}; o['espeto'] = {"rotation": [f"v.m1*0.1+{s(120, 0, 1)}", 0, "v.lado*0.12"]}; o['coque'] = {"rotation": ["v.m1*0.05", 0, "v.lado*0.05"]}
    return o
r3 = lambda x: round(x, 3)
def golpes():
    """golpes e gestos que o jogo pede na hora: somam por cima da pose"""
    Z = [0, 0, 0]; R = lambda *ps: {"rotation": {f"{t:.2f}": p for t, p in ps}}; A = lambda dur, **b: {"loop": False, "animation_length": dur, "bones": b}
    return {'corte1': A(.6, body=R((0, Z), (.14, [-6, 34, 0]), (.28, [16, -38, 0]), (.6, Z)), rightArm=R((0, Z), (.14, [-118, 20, 30]), (.28, [-46, -44, -10]), (.38, [-30, -40, -8]), (.6, Z)), rightFore=R((0, Z), (.14, [-60, 0, 0]), (.28, [4, 0, 0]), (.6, Z)), leftArm=R((0, Z), (.14, [-70, 40, 0]), (.28, [20, 0, -20]), (.6, Z)), rightLeg=R((0, Z), (.28, [-26, 0, 0]), (.6, Z)), leftLeg=R((0, Z), (.28, [22, 0, 0]), (.6, Z))),
            'corte2': A(.6, body=R((0, Z), (.14, [6, -40, 0]), (.3, [4, 44, 0]), (.6, Z)), rightArm=R((0, Z), (.14, [-60, -70, 0]), (.3, [-84, 58, 10]), (.6, Z)), rightFore=R((0, Z), (.14, [-70, 0, 0]), (.3, [0, 0, 0]), (.6, Z)), leftArm=R((0, Z), (.3, [26, 0, -34]), (.6, Z)), leftLeg=R((0, Z), (.3, [-28, 0, 0]), (.6, Z)), rightLeg=R((0, Z), (.3, [20, 0, 0]), (.6, Z))),
            'corte3': A(.8, root={"position": {"0.0": Z, "0.25": [0, 7, 0], "0.45": Z}}, body=R((0, Z), (.25, [-20, 0, 0]), (.42, [34, 0, 0]), (.8, Z)), rightArm=R((0, Z), (.25, [-176, -8, 0]), (.42, [-40, -14, 0]), (.8, Z)), leftArm=R((0, Z), (.25, [-170, 16, 0]), (.42, [-40, 26, 0]), (.8, Z)), rightFore=R((0, Z), (.25, [-46, 0, 0]), (.42, Z)), leftFore=R((0, Z), (.25, [-50, 0, 0]), (.42, [-10, 0, 0]), (.8, Z)), rightLeg=R((0, Z), (.25, [-40, 0, 0]), (.42, [-34, 0, 0]), (.8, Z)), rightShin=R((0, Z), (.25, [70, 0, 0]), (.42, [40, 0, 0]), (.8, Z)), leftLeg=R((0, Z), (.42, [28, 0, 0]), (.8, Z))),
            'giro': A(.8, waist={"rotation": {"0.0": Z, "0.15": [0, 40, 0], "0.6": [0, -400, 0], "0.8": [0, -360, 0]}}, rightArm=R((0, Z), (.15, [-80, 50, 0]), (.6, [-86, 66, 0]), (.8, Z)), leftArm=R((0, Z), (.2, [-20, 0, -70]), (.6, [-20, 0, -70]), (.8, Z))),
            'esquiva': A(.5, waist={"rotation": {"0.0": Z, "0.16": [0, 0, 26], "0.5": Z}, "position": {"0.0": Z, "0.16": [-7, -1, 0], "0.5": Z}}, rightLeg=R((0, Z), (.16, [-10, 0, 24]), (.5, Z)), leftLeg=R((0, Z), (.16, [14, 0, 10]), (.5, Z))),
            'aparar': A(.5, rightArm=R((0, Z), (.1, [-96, -50, 0]), (.32, [-92, -46, 0]), (.5, Z)), rightFore=R((0, Z), (.1, [-54, 0, 0]), (.5, Z)), leftArm=R((0, Z), (.1, [-76, 40, 0]), (.32, [-74, 40, 0]), (.5, Z)), body=R((0, Z), (.1, [-8, 16, 0]), (.5, Z))),
            'dor': A(.4, body=R((0, Z), (.1, [-18, 12, 0]), (.4, Z)), head=R((0, Z), (.1, [-14, 0, 8]), (.4, Z)), rightArm=R((0, Z), (.1, [-20, 0, 24]), (.4, Z)), leftArm=R((0, Z), (.1, [-20, 0, -24]), (.4, Z))),
            'entregar': A(1.2, rightArm=R((0, Z), (.3, [-66, -14, 0]), (.9, [-66, -14, 0]), (1.2, Z)), leftArm=R((0, Z), (.3, [-66, 14, 0]), (.9, [-66, 14, 0]), (1.2, Z)), body=R((0, Z), (.35, [22, 0, 0]), (.9, [22, 0, 0]), (1.2, Z)), head=R((0, Z), (.35, [8, 0, 0]), (1.2, Z)))}
_m = lambda n, alvo, k, c: [f"v.{n}v=v.{n}v+(({alvo}-v.{n})*{k}-v.{n}v*{c})*v.dt;", f"v.{n}=v.{n}+v.{n}v*v.dt;"]
PRE = ["v.dt=math.clamp(q.delta_time,0.001,0.05);", f"v.ac={Q('acao')};", "v.b=q.body_y_rotation;", "v.vx=(q.position(0)-v.x0)/v.dt;", "v.vy=(q.position(1)-v.y0)/v.dt;", "v.vz=(q.position(2)-v.z0)/v.dt;", "v.gi=v.b-v.b0;", "v.gi=v.gi-360*math.floor((v.gi+180)/360);", "v.x0=q.position(0);", "v.y0=q.position(1);", "v.z0=q.position(2);", "v.b0=v.b;",
    # para a frente, para o lado, queda e giro do corpo, ja suavizados
    "v.fre=math.lerp(v.fre,math.clamp(v.vz*math.cos(v.b)-v.vx*math.sin(v.b),-9,9),math.min(1,v.dt*10));", "v.lat=math.lerp(v.lat,math.clamp(-v.vx*math.cos(v.b)-v.vz*math.sin(v.b),-9,9),math.min(1,v.dt*10));", "v.que=math.lerp(v.que,math.clamp(v.vy,-14,8),math.min(1,v.dt*12));", "v.gir=math.lerp(v.gir,math.clamp(v.gi/v.dt,-400,400),math.min(1,v.dt*9));",
    *_m('m1', 'math.clamp(v.fre*8-v.que*6,-24,96)', 120, 9), *_m('m2', 'v.m1', 80, 7), *_m('m3', 'v.m2', 60, 6), *_m('lado', 'math.clamp(v.gir*0.12+v.lat*7,-46,46)', 90, 7), *_m('lado2', 'v.lado', 60, 6),
    f"v.anda=math.lerp(v.anda,math.min(1,math.max(math.abs(v.fre)*0.45,{Q('andando')}?0.8:0)),math.min(1,v.dt*9));", "v.corre=math.lerp(v.corre,math.clamp((math.abs(v.fre)-3.6)*0.6,0,1),math.min(1,v.dt*7));", "v.fase=v.fase+v.dt*math.min(980,170+math.abs(v.fre)*125)*(v.anda>0.04);",
    "v.golpe=math.sin(math.clamp(v.attack_time,0,1)*180);", "v.r1=math.mod((q.life_time+v.r)*1.7,1);", "v.bate=v.r1<0.55?-math.sin(v.r1*163)*0.7:math.sin((v.r1-0.55)*400);",
    # pouso: a queda dobra os joelhos e volta com mola
    *_m('po', "(q.is_on_ground&&v.que<-3?52:0)+(v.ac==5?46:0)+(v.ac==10?8:0)", 110, 14), "v.ag=math.clamp(v.po,0,62);",
    "v.t=math.mod(q.life_time+v.r,3.7+math.mod(v.r,1.3));", "v.pisca=v.t<0.16?math.sin(v.t*1125):0;", "v.olha=math.clamp(math.sin((q.life_time+v.r)*23)*4-3,0,1)*22-math.clamp(math.sin((q.life_time+v.r)*19+90)*4-3,0,1)*22;",
    "v.pd=-math.sin(v.fase)*v.anda*(30+v.corre*16)+v.ag;", "v.pe=math.sin(v.fase)*v.anda*(30+v.corre*16)+v.ag;", "v.tronco=v.anda*(4+v.corre*9)+(v.ac==5?38:0)+(v.ac==6||v.ac==13?13:0)+(v.ac==1?8:0);",
    "v.bd=-math.sin(v.fase)*v.anda*30-v.golpe*112-(v.ac==1?70+v.bate*56:0)-(v.ac==2?34:0)-(v.ac==3?26:0)-(v.ac==4?52:0)-(v.ac==5?38:0)-(v.ac==6?44:0)-(v.ac==7||v.ac==12?150:0)-(v.ac==9?88:0)-(v.ac==10?52:0)-(v.ac==11?34:0)-(v.ac==13?46:0);", "v.cd=-6-v.anda*(16+v.corre*52)-(v.ac==1?46-v.bate*36:0)-(v.ac==2?46:0)-(v.ac==3?34:0)-(v.ac==4?72:0)-(v.ac==5?20:0)-(v.ac==6?58:0)-(v.ac==10?46:0)-(v.ac==11?62:0)-(v.ac==12?24:0)-(v.ac==13?40:0);",
    "v.be=math.sin(v.fase)*v.anda*30-(v.ac==1?44+v.bate*34:0)-(v.ac==2?26:0)-(v.ac==3?26:0)-(v.ac==5?42:0)-(v.ac==6?48:0)-(v.ac==7?150:0)-(v.ac==9?64:0)-(v.ac==10?46:0)-(v.ac==11?34:0)-(v.ac==13?52:0);", "v.ce=-6-v.anda*(16+v.corre*52)-(v.ac==1?52-v.bate*24:0)-(v.ac==2?40:0)-(v.ac==3?34:0)-(v.ac==5?22:0)-(v.ac==6?54:0)-(v.ac==10?50:0)-(v.ac==11?62:0)-(v.ac==13?36:0);"]
INI = ["v.r=math.random(0,300);", "v.x0=q.position(0);", "v.y0=q.position(1);", "v.z0=q.position(2);", "v.b0=q.body_y_rotation;"] + [f"v.{n}=0;" for n in 'fre lat que gir anda corre fase'.split()] + [f"v.{n}{k}=0;" for n in 'm1 m2 m3 lado lado2 po'.split() for k in ('', 'v')]
