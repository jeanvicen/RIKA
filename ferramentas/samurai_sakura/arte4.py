"""A folha de texturas das dez furias do v1.7. O que ja existe na folha antiga e copiado para ca so quando alguem usa."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import geo
from arte import T, N, Atlas, rgb, mistura, base, ruido
from arte2 import pluma, pelagem, mecha, escama, marmore, lava, luz
from arte3 import folhao, dentes
class Casas(dict):
    """nome -> casa na folha; o ladrilho que falta vem da folha antiga na hora"""
    def __init__(s, nova, velha): super().__init__(); s.nova, s.velha = nova, velha
    def __missing__(s, k): x, y = s.velha.pos[k]; s.nova.por(k, s.velha.im.crop((x, y, x + T, y + T))); return s[k]
def grande(f, K=4):
    """desenho de 64 pixels feito maior e reduzido, para a curva sair lisa"""
    S = 2 * T; im = Image.new('RGBA', (S * K, S * K)); f(ImageDraw.Draw(im), K, S); a = np.array(im.convert('RGBa').resize((S, S), Image.LANCZOS).convert('RGBA')); a[..., 3] = np.where(a[..., 3] > 120, 255, 0); return Image.fromarray(a)
def brilha(im, cor, al=70):
    """os pontos dessa cor acendem"""
    a = np.array(im).astype(int); m = (np.abs(a[..., :3] - np.array(rgb(cor))).sum(-1) < 90) & (a[..., 3] > 0); a[m, 3] = al; return Image.fromarray(a.astype('uint8'))
def globo(branco, iris, veia, seed, fenda=False):
    """um olho vivo: branco sujo, veias, iris raiada e pupila"""
    def f(d, K, S):
        r = random.Random(seed); C = S * K / 2; R = C * .98; d.ellipse([C - R, C - R, C + R, C + R], fill=branco)
        for _ in range(26):
            a = r.random() * 6.28; p = (C + math.cos(a) * R, C + math.sin(a) * R)
            for k in range(5): a += r.uniform(-.12, .12); q = (C + math.cos(a) * R * (1 - (k + 1) * .1), C + math.sin(a) * R * (1 - (k + 1) * .1)); d.line([p, q], fill=veia, width=max(1, int((5 - k) * K * .28))); p = q
        q = R * .54; d.ellipse([C - q, C - q, C + q, C + q], fill=tuple(int(v * .35) for v in rgb(iris)))
        for i in range(60): a = i * math.tau / 60; k = r.uniform(.8, 1); d.line([(C + math.cos(a) * q * .3, C + math.sin(a) * q * .3), (C + math.cos(a) * q * .92 * k, C + math.sin(a) * q * .92 * k)], fill=mistura(rgb(iris), (255, 255, 255), r.uniform(0, .45)), width=int(K * .8))
        w, h = (q * .2, q * .86) if fenda else (q * .4, q * .4); d.ellipse([C - w, C - h, C + w, C + h], fill='#050208'); d.ellipse([C - q * .62, C - q * .66, C - q * .28, C - q * .32], fill='#ffffff')
    return grande(f)
def asa(c0, c1, borda, olho, seed, baixo=False):
    """asa inteira de mariposa: base embaixo no meio, nervuras, ocelo que parece um olho aberto e franja"""
    def f(d, K, S):
        W = S * K; P = [(.44, .99), (.2, .8), (.05, .5), (.03, .22), (.14, .05), (.4, .02), (.7, .06), (.93, .2), (.98, .42), (.86, .62), (.72, .78), (.56, .99)] if not baixo else [(.42, .99), (.16, .86), (.05, .62), (.1, .36), (.26, .2), (.36, .02), (.46, .2), (.68, .16), (.9, .36), (.95, .62), (.8, .86), (.58, .99)]
        L = []
        for i in range(len(P)):      # contorno curvo
            a, b, c, e = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
            for k in range(8): u = k / 8; L.append(tuple(W * .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * u ** 3) for j in (0, 1)))
        c = (W * .5, W * .52); z = lambda k: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in L]
        for k, cor in ((1, borda), (.93, c0), (.8, mistura(rgb(c0), rgb(c1), .5)), (.66, c1), (.5, mistura(rgb(c0), rgb(c1), .7))): d.polygon(z(k), fill=cor)
        for i in range(0, len(L), 5): d.line([(W * .5, W * .97), L[i]], fill=borda, width=int(K * .7))
        o = (W * .54, W * (.36 if not baixo else .5)); [d.ellipse([o[0] - W * q, o[1] - W * q * .82, o[0] + W * q, o[1] + W * q * .82], fill=cor) for q, cor in ((.19, '#0c0610'), (.165, borda), (.14, olho), (.075, '#08040c'))]; d.ellipse([o[0] - W * .07, o[1] - W * .08, o[0] - W * .03, o[1] - W * .04], fill='#ffffff')
        r = random.Random(seed); [d.ellipse([x - K, y - K, x + K, y + K], fill=olho) for x, y in (z(.87)[i] for i in range(2, len(L), 4))]; del r
    return brilha(grande(f), olho)
def relogio():
    def f(d, K, S):
        C = S * K / 2; R = C * .99; [d.ellipse([C - R * q, C - R * q, C + R * q, C + R * q], fill=c) for q, c in ((1, '#1a1426'), (.95, '#c9a24a'), (.9, '#1c1530'), (.62, '#c9a24a'), (.59, '#120d20'))]
        for i in range(60): a = i * math.tau / 60; r = .8 if i % 5 else .7; d.line([(C + math.cos(a) * R * r, C + math.sin(a) * R * r), (C + math.cos(a) * R * .87, C + math.sin(a) * R * .87)], fill='#e9d49a' if i % 5 else '#a58cff', width=int(K * (.6 if i % 5 else 1.6)))
        for i in range(12): a = i * math.tau / 12; d.line([(C + math.cos(a) * R * .16, C + math.sin(a) * R * .16), (C + math.cos(a + .5) * R * .56, C + math.sin(a + .5) * R * .56)], fill='#6a52c8', width=int(K * .8))
    return brilha(grande(f), '#a58cff')
def boneca(metade=0):
    """rosto de porcelana rachada, pintado como boneca, com lagrimas pretas"""
    def f(d, K, S):
        W = S * K; r = random.Random(9); d.rectangle([0, 0, W, W], fill='#f3ece6'); X = lambda s, v: W * (.5 + s * v)
        for s in (-1, 1):
            d.ellipse([X(s, .27) - W * .09, W * .6, X(s, .27) + W * .09, W * .74], fill='#eebcc0'); e = X(s, .21); d.ellipse([e - W * .115, W * .36, e + W * .115, W * .56], fill='#0a0710'); d.ellipse([e - W * .06, W * .4, e + W * .06, W * .52], fill='#d8203c'); d.ellipse([e - W * .022, W * .43, e + W * .022, W * .49], fill='#ffffff')
            [d.line([(e + (k - 2) * W * .042, W * .37), (e + (k - 2) * W * .06, W * .3)], fill='#0a0710', width=int(K * .9)) for k in range(5)]; d.line([(e, W * .55), (e + s * W * .01, W * .92)], fill='#1a0c18', width=int(K * 1.6)); d.arc([e - W * .13, W * .22, e + W * .13, W * .36], 190, 350, fill='#3a2028', width=int(K * 1.2))
        d.polygon([(W * .4, W * .8), (W * .46, W * .765), (W * .5, W * .785), (W * .54, W * .765), (W * .6, W * .8), (W * .5, W * .86)], fill='#a80f28'); [d.line([(X(s, .1), W * .8), (X(s, .3), W * .7)], fill='#7a1224', width=int(K * .8)) for s in (-1, 1)]
        for x0, y0 in ((.5, 0), (.95, .3), (.06, .52), (.8, .98)):
            p = (W * x0, W * y0); a = math.atan2(W * .5 - p[1], W * .5 - p[0])
            for k in range(7): a += r.uniform(-.7, .7); q = (p[0] + math.cos(a) * W * .06, p[1] + math.sin(a) * W * .06); d.line([p, q], fill='#4a3a44', width=max(1, int(K * (1.1 - k * .12)))); p = q
    return brilha(grande(f), '#d8203c')
def cosmos(seed):
    n = ruido(T, T, 10, seed, 4, True); a = np.zeros((T, T, 4)); a[..., :3] = np.array(rgb('#07040f'))[None, None] + np.clip(n - .5, 0, 1)[..., None] * 3.2 * np.array(rgb('#4a1f7a')); a[..., 3] = 255; im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(26): x, y = r.randint(0, 31), r.randint(0, 31); d.point((x, y), fill=(*r.choice(((255, 255, 255), (255, 214, 140), (190, 170, 255))), 60))
    return im
def rasgado(c0, c1, seed, brilho=None):
    """pano velho: em baixo ele se desfaz em tiras"""
    im = base(c0, 6, seed); a = np.array(im); r = random.Random(seed); ruga = ruido(T, T, 7, seed, 3)
    for x in range(T):
        w = .75 + .4 * math.sin(x * .8 + ruga[0, x] * 6); a[:, x, :3] = np.clip(a[:, x, :3] * w, 0, 255)
    for y in range(T): a[y, :, :3] = [mistura(tuple(int(v) for v in a[y, x, :3]), rgb(c1), (y / T) ** 2 * .7) for x in range(T)]
    h = [18 + 13 * abs(math.sin(x * .55 + seed)) * r.uniform(.6, 1) for x in range(T)]
    for x in range(T):
        a[int(h[x]):, x, 3] = 0
        if brilho and int(h[x]) < T: a[max(0, int(h[x]) - 2):int(h[x]), x] = (*rgb(brilho), 70)
    return Image.fromarray(a)
def rachado(cor, risco, seed, n=5):
    im = marmore(cor, risco, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(n):
        p = (r.randint(0, 31), r.randint(0, 31)); a = r.random() * 6.28
        for _ in range(6): a += r.uniform(-.8, .8); q = (p[0] + math.cos(a) * 4, p[1] + math.sin(a) * 4); d.line([p, q], fill=risco); p = q
    return im
def anel_olhos():
    im = base('#d9aa3c', 8, 801); d = ImageDraw.Draw(im); d.rectangle([0, 0, 31, 3], fill='#fff0b0'); d.rectangle([0, 28, 31, 31], fill='#8a5c14')
    d.ellipse([3, 7, 29, 25], fill='#fffaf0'); d.ellipse([10, 8, 22, 24], fill=(70, 150, 255, 80)); d.ellipse([13, 12, 19, 20], fill='#060412'); d.arc([3, 7, 29, 25], 180, 360, fill='#8a5c14'); return im
def barbatana(c0, c1, raio, seed):
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); a = np.array(im); r = random.Random(seed)
    for x in range(T):
        h = 31 - int(9 * abs(math.sin(x * math.pi / 8))) - r.randint(0, 1)
        for y in range(h): a[y, x] = (*mistura(rgb(c0), rgb(c1), y / 31), 255)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, 31)], fill=(*rgb(raio), 90)) for x in range(4, 32, 8)]; return im
def tudo(A):
    B = Atlas(); pos = Casas(B, A); B.pos = pos; P = B.por
    def G(nome, im, i):      # os grandes moram nas primeiras linhas
        x, y = (i % 8) * 64, (i // 8) * 64; B.im.paste(im, (x, y)); pos[nome] = (x, y); geo.GRANDES.add(nome)
    g = [('globo_sangue', globo('#f2e2d8', '#d8142c', '#b02030', 1)), ('globo_mut', globo('#e8e4a8', '#5fd12a', '#a03038', 2, True)), ('globo_anjo', globo('#fffaf2', '#3f8dff', '#e0b060', 3)), ('globo_eclipse', globo('#0a0612', '#ffb03a', '#5a2a8a', 4)), ('asa_mar', asa('#3a2a30', '#a8743c', '#160c14', '#ff5a3c', 5)), ('asa_mar2', asa('#2c2230', '#8a5a48', '#160c14', '#ff5a3c', 6, True)), ('relogio', relogio()), ('boneca', boneca())]
    [G(n, im, i) for i, (n, im) in enumerate(g)]; B.n = 4 * N; import asas, maldicao2; vez = iter(range(8, 16)); [m.texturas(P, lambda n, im: G(n, im, next(vez)), globals()) for m in (asas, maldicao2)]
    P('sangue', lava('#4a040c', '#ff2030', 811)); P('sangue2', marmore('#8e0814', '#2c0006', 812)); P('sangue3', marmore('#c81424', '#6a000c', 813)); P('luz_sangue', luz('#ff1a2c', '#ffc0a0')); P('mecha_sangue', mecha('#ff4a54', '#4a0008', 814)); P('pena_sangue', pluma([(0, '#2c0006'), (.45, '#a00a18'), (.8, '#ff2a3a'), (1, '#ffb0a0')], 815, 235, '#ff8a80')); P('osso_sangue', rachado('#e6d0bc', '#a01020', 816)); P('gota', folhao('#5a0008', '#e0182a', '#ff9a90', 817, '#ffc0b8'))
    P('mut_pele', marmore('#7a8466', '#8a3038', 821)); P('mut_pele2', rachado('#59634c', '#2c1a20', 822, 7)); P('mut_carne', lava('#5a2028', '#e0606a', 823)); P('mut_pus', luz('#9adf3a', '#f4ffb0', 90)); P('mut_osso', rachado('#dfd6ae', '#7a6a48', 824)); P('mecha_mut', mecha('#c8505a', '#3a1018', 825))
    P('pena_anjo', pluma([(0, '#c89a3c'), (.25, '#fff0c8'), (.8, '#ffffff'), (1, '#cfe6ff')], 831, 235, '#ffd870')); P('pena_anjo2', pluma([(0, '#a87420'), (.4, '#ffd36a'), (1, '#fff8dc')], 832, 200, '#fff4c0')); P('anel_olhos', anel_olhos()); P('ouro_anjo', marmore('#f0c050', '#fff6cc', 833)); P('luz_anjo', luz('#ffe9a0', '#ffffff', 50)); P('raio_anjo', mecha('#fff8d8', '#ffc850', 834, 70))
    P('wen_pelo', pelagem('#4c4238', '#1c1712', 841)); P('juba_wen', mecha('#8a7c6a', '#1a1510', 842)); P('wen_osso', rachado('#e8dfc8', '#6a5638', 843, 6)); P('wen_pele', marmore('#5a5450', '#2a2220', 844)); P('wen_chifre', marmore('#6a4e34', '#3a2818', 845)); P('trapo', rasgado('#5a4a3a', '#1c1410', 846)); P('gelo_vivo', marmore('#bfe8ff', '#ffffff', 847)); P('luz_gelo', luz('#8fe0ff', '#ffffff'))
    P('abi_pele', escama('#0e2436', '#1c4a62', '#050f1a', 851, '#5af0ff')); P('abi_pele2', marmore('#12202e', '#2c6a86', 852)); P('abi_ventre', marmore('#7a94a0', '#3a5a6a', 853)); P('abi_nad', barbatana('#123a50', '#3ab0c8', '#8affff', 854)); P('luz_abi', luz('#3af0ff', '#f0ffff', 50)); P('abi_boca', lava('#3a0c24', '#a02a5a', 855)); P('dente_abi', marmore('#d8f0e8', '#8ab0a8', 856))
    P('por', rachado('#f1e9e3', '#5a4a54', 861, 4)); P('por2', rachado('#e2d5cf', '#3a2a34', 862, 9)); P('madeira', pelagem('#8a5c34', '#5a3820', 863)); P('junta', marmore('#3a2a2e', '#8a6a4a', 864)); P('linha', luz('#fff4e0', '#ffffff', 120)); P('pano_teatro', rasgado('#8e1226', '#2c0410', 865, '#e8b84a')); P('mecha_boneca', mecha('#3a1420', '#0e0408', 866))
    P('mar_pelo', pelagem('#c8a888', '#5a3c34', 871)); P('juba_mar', mecha('#f0dcc0', '#7a5444', 872)); P('mar_casca', marmore('#2a1c24', '#8a4a34', 873)); P('luz_mar', luz('#ff4a30', '#ffd0a0', 60)); P('antena', barbatana('#e8c8a0', '#6a4030', '#ff9a6a', 874))
    P('manto', rasgado('#2c2146', '#5a3aa0', 881, '#8a6aff')); P('manto2', marmore('#251c3c', '#4a3a78', 882)); P('foice', marmore('#b8c0d8', '#6a5aa8', 883)); P('luz_alma2', luz('#8a6aff', '#f0eaff', 60)); P('corrente', marmore('#5a5668', '#a8a0c0', 884)); P('fogo_noite', mecha('#e0d4ff', '#5a34e0', 885, 80)); P('osso_noite', rachado('#cfc8dc', '#4a3a6a', 886))
    P('cosmos', cosmos(891)); P('cosmos2', cosmos(892)); P('coroa_sol', mecha('#fffbe8', '#ff9a1a', 893, 60)); P('luz_sol', luz('#ffb83a', '#fffdf0', 50)); P('buraco', base('#020104', 1, 894)); P('mecha_astro', mecha('#c8a0ff', '#160828', 895)); P('rocha_astro', lava('#1c1626', '#ffa83a', 896))
    P('hid_esc', escama('#143a2c', '#2c7a56', '#06180f', 901, '#a8ffb0')); P('hid_esc2', escama('#0c2820', '#1c5a48', '#04120c', 902)); P('hid_ventre', marmore('#a8b878', '#5a7a4a', 903)); P('hid_crista', barbatana('#1c5a40', '#7adf6a', '#d8ffb0', 904)); P('luz_acido', luz('#8aff3a', '#f8ffc8', 60)); P('hid_osso', rachado('#d8d8b0', '#4a5a3a', 905))
    import fauna; fauna.texturas(P, globals()); geo.INTEIROS.update(fauna.INTEIROS_)
    import armas; armas.texturas(P, globals())
    return B
