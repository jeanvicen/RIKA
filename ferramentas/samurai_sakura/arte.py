"""Pinta as texturas do Samurai Sakura (tudo desenhado por codigo, sem copiar nada)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

T = 32  # lado de cada ladrilho do atlas
N = 16  # ladrilhos por linha
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def mistura(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def ruido(w, h, escala, seed, oitavas=3, ladrilho=False):
    """ruido suave 0..1"""
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oitavas):
        n = max(2, int(max(w, h) / escala * (2 ** o))); g = r.random((n + 1, n + 1))
        if ladrilho: g[-1] = g[0]; g[:, -1] = g[:, 0]
        ys = np.linspace(0, n, h, endpoint=False); xs = np.linspace(0, n, w, endpoint=False)
        y0 = ys.astype(int); x0 = xs.astype(int); fy = ys - y0; fx = xs - x0
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[np.ix_(y0, x0)]; b = g[np.ix_(y0, x0 + 1)]; c = g[np.ix_(y0 + 1, x0)]; d = g[np.ix_(y0 + 1, x0 + 1)]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy[:, None]) + (c * (1 - fx) + d * fx) * fy[:, None]); tot += amp; amp *= .5
    return out / tot

ROSA = ['#8a2c55', '#c24a7e', '#e87aa4', '#f7a8c4', '#fdcfe0', '#fff0f6']
def petala(d, x, y, t, ang, cores, contorno=None):
    """uma petala com a pontinha partida, que nem a da cerejeira"""
    pts = [(0, -1), (.55, -.55), (.62, .15), (.28, .95), (0, .68), (-.28, .95), (-.62, .15), (-.55, -.55)]
    c, s = math.cos(ang), math.sin(ang); q = [(x + (px * c - py * s) * t, y + (px * s + py * c) * t) for px, py in pts]
    d.polygon(q, fill=cores[0], outline=contorno)
    d.line([(x + s * t * .8, y - c * t * .8), (x - s * t * .3, y + c * t * .3)], fill=cores[1])
def flor(d, x, y, t, giro=0., claro='#ffd3e4', escuro='#f08cb4', miolo='#ffe27a'):
    for k in range(5):
        a = giro + k * math.tau / 5
        petala(d, x - math.sin(a) * -t * .58, y - math.cos(a) * t * .58, t * .52, a, (claro, escuro))
    d.ellipse([x - t * .16, y - t * .16, x + t * .16, y + t * .16], fill=miolo)

class Atlas:
    def __init__(s): s.im = Image.new('RGBA', (T * N, T * N), (0, 0, 0, 0)); s.pos = {}; s.n = 0
    def troca(s, velho, novo, im): p = s.pos.pop(velho); s.pos[novo] = p; s.im.paste(im, p)      # reaproveita a casa de um ladrilho que ninguem mais usa
    def por(s, nome, im):
        x, y = (s.n % N) * T, (s.n // N) * T; s.im.paste(im.resize((T, T), Image.NEAREST) if im.size != (T, T) else im, (x, y)); s.pos[nome] = (x, y); s.n += 1
def base(cor, var=10, seed=1, escala=6):
    r = ruido(T, T, escala, seed, 3, True); g = np.random.default_rng(seed + 9).random((T, T)); c = np.array(rgb(cor), float)
    a = np.clip(c[None, None] + ((r - .5) * var * 3 + (g - .5) * var)[..., None], 0, 255)
    return Image.fromarray(np.dstack([a, np.full((T, T), 255)]).astype('uint8'), 'RGBA')
def alfa(im, v):
    a = np.array(im); a[..., 3] = np.where(a[..., 3] > 0, v, 0); return Image.fromarray(a)

def atlas():
    A = Atlas()
    def coberto(cores, seed, fundo):
        im = base(fundo, 8, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
        for i in range(46):
            c = cores[min(len(cores) - 1, int(r.random() * len(cores)))]; x, y, t, a = r.uniform(0, T), r.uniform(0, T), r.uniform(2.6, 4.6), r.uniform(0, 6.3)
            for ox in (-T, 0, T):
                for oy in (-T, 0, T): petala(d, x + ox, y + oy, t, a, (c, mistura(rgb(c), (120, 30, 75), .28)))
        return im
    A.por('petalas', coberto(ROSA[2:5], 3, '#c24a7e'))
    A.por('petalas_claras', coberto(ROSA[3:6], 4, '#ef93b8'))
    A.por('petalas_escuras', coberto(['#6d1f45', '#8f2f5c', '#b04275'], 5, '#4a1330'))
    A.por('petalas_brancas', coberto(['#fff7fa', '#ffe9f1', '#fbd6e4'], 6, '#eebfd2'))
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); r = random.Random(8)   # penugem: so as petalas, com vazio no meio
    for i in range(30): petala(d, r.uniform(2, 30), r.uniform(2, 30), r.uniform(2.8, 4.8), r.uniform(0, 6.3), (r.choice(ROSA[2:6]), '#d9608f'))
    A.por('penugem', im)
    im = Image.new('RGBA', (T * 4, T * 4)); d = ImageDraw.Draw(im); flor(d, 64, 66, 54); A.por('flor', im.resize((T, T), Image.LANCZOS).point(lambda v: v))
    a = np.array(A.im.crop((5 * T, 0, 6 * T, T))); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); A.im.paste(Image.fromarray(a), (5 * T, 0))
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); petala(d, 16, 16, 14, 0, ('#fbb6d0', '#e0709c')); petala(d, 16, 15, 9, 0, ('#ffd9e7', '#f39fbf')); A.por('petala', im)
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); r = random.Random(12)
    for i in range(9): petala(d, r.uniform(3, 29), r.uniform(3, 29), r.uniform(2.2, 3.6), r.uniform(0, 6.3), (r.choice(ROSA[3:6]), '#e57ba4'))
    A.por('espalhadas', im)
    # ---- madeira, laca, pano ----
    def casca(cor, seed):
        im = base(cor, 9, seed); a = np.array(im).astype(int); r = np.random.default_rng(seed)
        for x in range(0, T, 3): a[:, (x + r.integers(0, 2)) % T, :3] -= 22
        for _ in range(14): y, x, l = r.integers(0, T), r.integers(0, T), r.integers(3, 8); a[y, np.arange(x, x + l) % T, :3] += 26
        a[..., :3] = a[..., :3].clip(0, 255); return Image.fromarray(a.astype('uint8'))
    A.por('casca', casca('#4a2f3a', 21)); A.por('casca_clara', casca('#7d5561', 22))
    im = casca('#5a3a45', 23); d = ImageDraw.Draw(im); r = random.Random(24)
    for i in range(6): flor(d, r.uniform(3, 29), r.uniform(3, 29), r.uniform(3, 5), r.random() * 6)
    A.por('casca_flor', im)
    def laca(cor, borda, seed):
        im = base(cor, 5, seed); d = ImageDraw.Draw(im)
        for y in range(0, T, 8): d.line([(0, y), (T, y)], fill=borda); d.line([(0, y + 1), (T, y + 1)], fill=mistura(rgb(cor), (255, 255, 255), .22)); d.line([(0, y + 7), (T, y + 7)], fill=mistura(rgb(cor), (0, 0, 0), .5))
        for y in range(0, T, 8):
            for x in range(3, T, 8): d.rectangle([x, y + 3, x + 1, y + 5], fill='#e88ab0')
        return im
    A.por('laca', laca('#1a1620', '#c9a24b', 31)); A.por('laca_rosa', laca('#b03a6d', '#f0cd7a', 32)); A.por('laca_branca', laca('#e9dfe6', '#d8a94c', 33))
    def ouro():
        im = base('#d8a944', 12, 34); d = ImageDraw.Draw(im); d.rectangle([0, 0, 31, 31], outline='#8a6020'); d.line([(1, 1), (30, 1)], fill='#fff0b0'); d.line([(1, 1), (1, 30)], fill='#ffe797'); return im
    A.por('ouro', ouro())
    def pano(cor, seed, fio=.12):
        im = base(cor, 4, seed); a = np.array(im).astype(float)
        a[::2, ::2, :3] *= 1 + fio; a[1::2, 1::2, :3] *= 1 - fio; r = ruido(T, T, 14, seed + 1, 2, True)
        a[..., :3] *= (.86 + .28 * r)[..., None]; a[..., :3] = a[..., :3].clip(0, 255); return Image.fromarray(a.astype('uint8'))
    A.por('pano', pano('#17141c', 41)); A.por('pano_rosa', pano('#e88cb0', 42, .05)); A.por('pano_branco', pano('#f3ebf0', 43, .04))
    im = pano('#17141c', 44); a = np.array(im).astype(float); alvo = np.array(rgb('#f29bbd'), float)   # barra do haori: preto que vira rosa, com flores
    for y in range(T):
        k = max(0, (y - 8) / 23); k = min(1, k * k * 1.15); g = np.random.default_rng(y).random(T); m = (g < k)[:, None]; a[y, :, :3] = np.where(m, alvo * (.92 + .1 * g[:, None]), a[y, :, :3] * (1 - .35 * k) + alvo * .35 * k)
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(45)
    for i in range(7): x, y = r.uniform(2, 30), r.uniform(9, 30); flor(d, x, y, r.uniform(3.2, 4.8), r.random() * 6, '#fff4f8', '#f7b5cd')
    for i in range(7): petala(d, r.uniform(0, 31), r.uniform(0, 16), 2.2, r.random() * 6, ('#f7a8c4', '#c24a7e'))
    A.por('barra', im)
    im = pano('#17141c', 46); d = ImageDraw.Draw(im); r = random.Random(47)
    for i in range(6): petala(d, r.uniform(1, 31), r.uniform(1, 31), 2.1, r.random() * 6, ('#e98fb3', '#a03c69'))
    A.por('pano_petala', im)
    im = pano('#c9336a', 48, .05); d = ImageDraw.Draw(im); [d.line([(0, y), (31, y)], fill='#ffd27a') for y in (3, 4, 27, 28)]; [d.line([(x, 8), (x + 8, 22)], fill='#e9648f') for x in range(-8, 32, 6)]; A.por('obi', im)
    im = base('#1c1922', 3, 49); d = ImageDraw.Draw(im)   # punho trancado
    for y in range(0, T, 8): d.polygon([(16, y), (30, y + 4), (16, y + 8), (2, y + 4)], fill='#f6b5cd'); d.polygon([(16, y + 2), (23, y + 4), (16, y + 6), (9, y + 4)], fill='#fff2f7')
    A.por('punho', im)
    # ---- lamina ----
    im = base('#dfe3ee', 3, 51); d = ImageDraw.Draw(im); a = np.array(im)
    for y in range(T):
        o = 20 + 2.4 * math.sin(y * .8) + 1.3 * math.sin(y * 1.9)
        for x in range(T): a[y, x, :3] = (255, 255, 255) if abs(x - o) < 1 else ((250, 214, 228) if x > o else ((196, 200, 216) if x < 4 else a[y, x, :3]))
    A.por('lamina', Image.fromarray(a))
    a = np.array(base('#ff9cc4', 10, 52)); a[..., 3] = 60; a[:, 12:20, :3] = (255, 236, 245); A.por('luz_rosa', Image.fromarray(a))
    a = np.array(base('#fff1f7', 4, 53)); a[..., 3] = 60; A.por('luz_branca', Image.fromarray(a))
    for n, c, m in (('luz_roxa', '#7a4bff', (226, 210, 255)), ('luz_azul', '#6fd2ff', (238, 252, 255)), ('luz_rubra', '#ff3148', (255, 214, 206)), ('luz_jade', '#5ff0b8', (232, 255, 246)), ('luz_borboleta', '#c84dff', (252, 226, 255)), ('luz_trovao', '#ffcf2e', (255, 251, 214)), ('luz_mare', '#2a62ff', (190, 226, 255)), ('luz_lua', '#aaa6ee', (255, 255, 255)), ('luz_neve', '#cfeeff', (255, 255, 255))): a = np.array(base(c, 12, 60 + len(n) + ord(n[4]))); a[..., 3] = 60; a[:, 12:20, :3] = m; A.por(n, Image.fromarray(a))
    a = np.array(base('#ff3d86', 14, 54)); a[..., 3] = 70; A.por('olho', Image.fromarray(a))
    im = base('#3a0a22', 10, 55); d = ImageDraw.Draw(im); [d.line([(x, 0), (x + 3, 31)], fill='#5e1236') for x in range(0, 32, 5)]; A.por('boca', im)
    im = base('#f4e9dc', 6, 56); a = np.array(im).astype(int); a[22:, :, :3] -= 28; A.por('dente', Image.fromarray(a.clip(0, 255).astype('uint8')))
    im = base('#120d18', 6, 57); d = ImageDraw.Draw(im); [d.point((x, y), fill='#f39cc0') for x, y in [(6, 7), (20, 5), (25, 18), (11, 22), (17, 14)]]; d.ellipse([5, 3, 12, 8], fill='#51405e'); A.por('cristal', im)
    # ---- palha ----
    im = base('#d9b56b', 10, 61); a = np.array(im).astype(int)
    for y in range(T): a[y, :, :3] += (18 if y % 4 == 0 else -14 if y % 4 == 3 else 0)
    for x in range(0, T, 4): a[:, x, :3] -= 20
    A.por('palha', Image.fromarray(a.clip(0, 255).astype('uint8')))
    # ---- pele de deus, mascara, pelo, escama ----
    im = base('#f7e6ea', 4, 71); A.por('porcelana', im)
    im = base('#f7eef1', 3, 72); d = ImageDraw.Draw(im); d.polygon([(4, 9), (13, 13), (4, 15)], fill='#c4265f'); d.polygon([(27, 9), (18, 13), (27, 15)], fill='#c4265f'); d.line([(2, 6), (12, 9)], fill='#3a0a22', width=2); d.line([(29, 6), (19, 9)], fill='#3a0a22', width=2); d.line([(10, 25), (21, 25)], fill='#8a2c55', width=2); d.polygon([(15, 0), (18, 0), (16, 6)], fill='#e0709c'); A.por('mascara', im)
    im = base('#8e1f3f', 6, 172); d = ImageDraw.Draw(im); [d.polygon([(16 + k * 4, 13), (16 + k * 13, 8), (16 + k * 12, 14)], fill='#fff0c0') for k in (-1, 1)]; [d.line([(16 + k * 2, 11), (16 + k * 14, 4)], fill='#2a0712', width=2) for k in (-1, 1)]; d.rectangle([5, 20, 26, 27], fill='#2a0712'); [d.polygon([(6 + i * 4, 20), (9 + i * 4, 20), (7 + i * 4, 24)], fill='#f7ecd8') for i in range(5)]; [d.polygon([(5 + i * 5, 27), (8 + i * 5, 27), (6 + i * 5, 22)], fill='#fff') for i in range(5)]; d.rectangle([14, 13, 17, 17], fill='#5a1026'); A.por('mascara_oni', im)
    def pelo(c1, c2, seed):
        im = base(c1, 6, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
        for i in range(90): x, y = r.randint(0, 31), r.randint(-3, 31); d.line([(x, y), (x + r.choice([-1, 0, 1]), y + r.randint(2, 5))], fill=mistura(rgb(c1), rgb(c2), r.random()))
        return im
    A.por('pelo', pelo('#f3b9cd', '#fff2f7', 73)); A.por('pelo_escuro', pelo('#8a2c55', '#e87aa4', 74)); A.por('pelo_branco', pelo('#f1dfe6', '#ffffff', 75))
    im = base('#d2608f', 6, 76); d = ImageDraw.Draw(im)
    for y in range(0, 36, 6):
        for x in range(0, 40, 8): o = 4 if (y // 6) % 2 else 0; d.pieslice([x - 4 + o, y - 6, x + 4 + o, y + 5], 0, 180, fill='#ef94b7', outline='#8a2c55'); d.line([(x + o - 1, y + 2), (x + o + 1, y + 2)], fill='#ffd9e7')
    A.por('escama', im)
    im = base('#f6d5df', 4, 77); d = ImageDraw.Draw(im); [d.line([(0, y), (31, y)], fill='#dba4b8') for y in range(0, 32, 4)]; A.por('ventre', im)
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im)   # pena feita de petalas (asa)
    for i in range(11):
        y = 2 + i * 2.7; petala(d, 11 - i * .2, y, 4.4, 2.3, (ROSA[2 + i % 3], '#c24a7e')); petala(d, 21 + i * .2, y, 4.4, -2.3, (ROSA[3 + i % 3], '#d9608f'))
    d.line([(16, 0), (16, 31)], fill='#fff0f6', width=2); A.por('pena', im)
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); r = random.Random(80)   # borda rasgada de energia
    for x in range(T): h = 8 + int(12 * abs(math.sin(x * .55)) + r.random() * 6); d.line([(x, 31), (x, 31 - h)], fill=(*rgb(ROSA[3 + x % 3]), 90))
    A.por('chama', im)
    a = np.zeros((T, T, 4), 'uint8'); yy, xx = np.mgrid[0:T, 0:T]; r_ = np.hypot(xx - 15.5, yy - 15.5) / 16   # anel de luz
    m = (abs(r_ - .8) < .1) | (abs(r_ - .55) < .04); a[m] = (255, 190, 215, 60); A.por('aro', Image.fromarray(a))
    # variacoes de cor das roupas (branco, vinho e azul da aurora)
    def tinge(nome, novo, escuro, claro):
        a = np.array(A.im.crop((*A.pos[nome], A.pos[nome][0] + T, A.pos[nome][1] + T))).astype(float); lum = a[..., :3].mean(-1); m = (lum < 60)[..., None]; k = np.clip(lum / 45, 0, 1.2)[..., None]; n = np.array(rgb(escuro), float) + (np.array(rgb(claro), float) - np.array(rgb(escuro), float)) * k; a[..., :3] = np.where(m, n, a[..., :3]); A.por(novo, Image.fromarray(a.clip(0, 255).astype('uint8')))
    for s_, e_, c_ in (('branco', '#e7dbe4', '#ffffff'), ('vinho', '#5a0f2c', '#a5254f'), ('azul', '#26325c', '#5267a4')):
        tinge('pano_petala', f'pano_{s_}_petala', e_, c_); tinge('barra', f'barra_{s_}', e_, c_)
    A.por('pano_vinho', pano('#80183c', 91)); A.por('pano_azul', pano('#3b4b80', 92)); A.por('gola', pano('#f3a5c2', 93, .05))
    def cinto(cor, risco, fio): im = pano(cor, 94, .05); d = ImageDraw.Draw(im); [d.line([(0, y), (31, y)], fill=fio) for y in (3, 4, 27, 28)]; [d.line([(x, 8), (x + 8, 22)], fill=risco) for x in range(-8, 32, 6)]; return im
    A.por('obi_ouro', cinto('#d2a345', '#f3d78c', '#fff3cf')); A.por('obi_preto', cinto('#1c1822', '#5a4660', '#e0b050'))
    im = pano('#f1eaf0', 95, .03); d = ImageDraw.Draw(im); [d.rectangle([x * 8, y * 8, x * 8 + 7, y * 8 + 7], fill='#3b4b80' if (x + y) % 2 else '#f4c3d5') for x in range(4) for y in range(4) if (x + y) % 2 or x % 2]; A.por('xadrez', im)
    def lam(nome, corpo, fio, espinha, seed, flores=0):   # a folha inteira: espinha a esquerda, fio a direita
        im = base(corpo, 4, seed); a = np.array(im)
        for y in range(T):
            o = 19 + 2.2 * math.sin(y * math.tau / 16) + 1.4 * math.sin(y * math.tau / 8 + 1)
            for x in range(T): a[y, x, :3] = (255, 255, 255) if abs(x - o) < 1.1 else rgb(fio) if x > o else rgb(espinha) if x < 5 else a[y, x, :3]
        im = Image.fromarray(a); d = ImageDraw.Draw(im); r = random.Random(seed)
        for i in range(flores): petala(d, r.uniform(7, 18), r.uniform(2, 30), 2.6, r.random() * 6, ('#ffb7d2', '#c24a7e'))
        A.por(nome, im)
    lam('lamina_sakura', '#e9e3ef', '#ffc4da', '#b9a7bd', 101, 6); lam('lamina_noite', '#231d2d', '#ff6da5', '#0e0b14', 102, 4); lam('lamina_aurora', '#f7f3ff', '#bfe4ff', '#fff6dc', 103); lam('lamina_carmesim', '#8e1f43', '#ff9fbf', '#3d0a1d', 104, 6); lam('lamina_fogo', '#3a1216', '#ffa53a', '#16070a', 105); lam('lamina_raio', '#1d1a34', '#b9a2ff', '#0d0b1a', 106)
    A.por('aco', base('#d9d3e2', 5, 105)); im = base('#f6b5cd', 3, 106); d = ImageDraw.Draw(im)
    for y in range(0, T, 8): d.polygon([(16, y), (30, y + 4), (16, y + 8), (2, y + 4)], fill='#1c1922'); d.polygon([(16, y + 2), (23, y + 4), (16, y + 6), (9, y + 4)], fill='#3a3244')
    A.por('punho_preto', im)
    for s_, e_, c_ in (('verde', '#1f5a45', '#58a884'), ('roxo', '#3a1d5e', '#8456b8'), ('ouro', '#a8762a', '#f0cf86'), ('neve', '#d9dcef', '#fbfcff')):
        tinge('pano_petala', f'pano_{s_}_petala', e_, c_); tinge('barra', f'barra_{s_}', e_, c_)
    A.por('pano_verde', pano('#2f7a5c', 96)); A.por('pano_roxo', pano('#56308a', 97)); A.por('pano_ouro', pano('#d0a04a', 98, .08)); A.por('pano_neve', pano('#eceefa', 99, .03)); A.por('laca_ouro', laca('#c9973c', '#fff0be', 35)); A.por('laca_roxa', laca('#4a2a78', '#e8c56a', 36)); A.por('laca_verde', laca('#1f5f48', '#e8c56a', 37)); A.por('laca_vermelha', laca('#a3202f', '#f3d07c', 38))
    import arte2; A.por('pluma_corvo', arte2.pluma([(0, '#14121d'), (.45, '#24223a'), (.78, '#41398a'), (1, '#8a78ea')], 11, 255, '#6b6490')); A.por('obi_vermelho', cinto('#a3202f', '#dc5a64', '#f3d78c'))
    # cristal de sakura: facetas que brilham
    def gema(c1, c2, c3, seed, al=255):
        im = base(c2, 6, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
        for i in range(12): x, y = r.randint(-6, 30), r.randint(-6, 30); l = r.randint(6, 13); d.polygon([(x + l // 2, y), (x + l, y + l), (x, y + l)], fill=[c1, c2, c3][i % 3]); d.line([(x + l // 2, y), (x + l, y + l)], fill='#fff4f9')
        return alfa(im, al)
    A.por('gema', gema('#ff8fbd', '#ffb3d2', '#ffd9e8', 111)); A.por('gema_luz', gema('#ff8fbd', '#ffb3d2', '#ffe6f0', 112, 90)); A.por('gema_escura', gema('#a83a70', '#c9558a', '#e87aa4', 113))
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); d.polygon([(16, 1), (28, 12), (16, 31), (4, 12)], fill='#ff8fbd'); d.polygon([(16, 1), (20, 12), (16, 31), (12, 12)], fill='#ffe6f0'); d.line([(4, 12), (28, 12)], fill='#c24a7e'); A.por('joia', im)
    # gente da vila
    A.por('pele', base('#f0c8a4', 4, 121)); A.por('pele_morena', base('#b57d56', 4, 122)); A.por('avental', pano('#d9c9a8', 123, .06)); A.por('ferro', base('#8d8f9c', 6, 124)); A.por('couro', base('#7a4a30', 8, 125))
    for n_, c_, k_ in (('cabelo_preto', '#1d1720', '#3d3040'), ('cabelo_castanho', '#4a2c22', '#7d5038'), ('cabelo_rosa', '#e07aa4', '#ffc4da'), ('cabelo_branco', '#d5d0da', '#ffffff')): A.por(n_, pelo(c_, k_, 126 + len(n_)))
    def rosto(cor, iris, boca, sobr, barba=None, bochecha=None):
        im = base(cor, 3, 131); d = ImageDraw.Draw(im)
        for x in (6, 19): d.rectangle([x, 14, x + 6, 19], fill='#fbfbff'); d.rectangle([x + 2, 14, x + 5, 19], fill=iris); d.rectangle([x + 3, 15, x + 4, 17], fill='#1a1118'); d.point((x + 2, 14), fill='#ffffff'); d.line([(x - 1, 13), (x + 7, 13)], fill='#2a1a20', width=1); d.line([(x, 10), (x + 6, 10)], fill=sobr, width=2)
        d.line([(13, 25), (18, 25)], fill=boca, width=2); d.line([(15, 20), (16, 21)], fill=mistura(rgb(cor), (120, 60, 40), .3))
        if bochecha: d.rectangle([4, 21, 7, 22], fill=bochecha); d.rectangle([24, 21, 27, 22], fill=bochecha)
        if barba: d.rectangle([9, 23, 22, 24], fill=barba); d.rectangle([11, 27, 20, 31], fill=barba)
        return im
    A.por('rosto_h', rosto('#f0c8a4', '#6b4a8a', '#a35f50', '#2a1a20')); A.por('rosto_m', rosto('#f6d4b8', '#c2406f', '#d0506f', '#5a3a40', None, '#f3a59c')); A.por('rosto_v', rosto('#e4b48e', '#5a6a7a', '#8a5040', '#e8e4ec', '#e8e4ec')); A.por('rosto_c', rosto('#f6d4b8', '#3f7a5c', '#d0506f', '#5a3a40', None, '#f3a59c'))
    A.por('corda', pano('#e8d6c0', 82, .3)); A.por('folha', coberto(['#7fae55', '#9cc76b', '#c3dd8f'], 83, '#547f3a')); A.por('carvao', base('#241c28', 8, 84)); A.por('verde_vivo', base('#8fd08a', 10, 85))
    im = base('#ffffff', 2, 86); A.por('branco', im); A.por('vermelho', base('#c4265f', 10, 87))
    import arte2, insetos, kagune, arte3; arte2.junta(A); insetos.telas(A); kagune.telas(A); arte3.telas(A); arte3.trocas(A)
    return A

# ---------- chapeu ----------
def chapeu():
    S = 256; im = Image.new('RGBA', (S, S)); a = np.zeros((S, S, 4)); yy, xx = np.mgrid[0:S, 0:S]; c = S / 4
    def disco(cx, cy, cor, cor2, sombra):
        dx, dy = xx - cx, yy - cy; r = np.hypot(dx, dy) / (c - 1); th = np.arctan2(dy, dx); m = r <= 1
        aneis = np.sin(r * 74) * .5 + .5; raios = np.sin(th * 64 + np.floor(r * 12) * 1.7) * .5 + .5; n = np.random.default_rng(int(cx)).random((S, S))
        k = (.62 + .25 * aneis + .13 * raios) * (.9 + .16 * n) * (1 - .18 * sombra * (1 - r)); base_ = np.array(rgb(cor))[None, None] * k[..., None] + np.array(rgb(cor2))[None, None] * (1 - k[..., None]) * .55
        for q, larg in ((.98, .035), (.5, .012), (.76, .012)): base_ = np.where((abs(r - q) < larg)[..., None], np.array(rgb('#8d6530')) * (.9 + .2 * n[..., None]), base_)
        a[m] = np.dstack([base_, np.full((S, S), 255)])[m]
    disco(c, c, '#e9c67c', '#7a5426', 0); disco(3 * c, c, '#b98e4c', '#4f3418', 1)
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(5)
    for i in range(5): t = 2.2 + i * .13; flor(d, c + math.cos(t) * c * .82, c + math.sin(t) * c * .82, 7.5 if i % 2 else 9.5, i)   # raminho pintado na aba
    for i in range(9): t = r.random() * 6.28; q = r.uniform(.3, .9); petala(d, c + math.cos(t) * c * q, c + math.sin(t) * c * q, 3, t, ('#f7a8c4', '#d9608f'))
    return im

# ---------- ceu do dominio ----------
def ceu():
    F = 512; L = Image.new('RGBA', (F * 3, F * 2)); r = np.random.default_rng(7)
    P3 = r.random((40, 40, 40))
    def n3(p, e):
        q = p * e + 11.3; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                    out = out + w * P3[(i[..., 0] + dx) % 40, (i[..., 1] + dy) % 40, (i[..., 2] + dz) % 40]
        return out
    def fb(p, e, o=5):
        s, a, t = 0, 1., 0.
        for k in range(o): s = s + a * n3(p, e * 2 ** k); t += a; a *= .52
        return s / t
    g = (np.arange(F) + .5) / F * 2 - 1; u, v = np.meshgrid(g, -g)
    faces = {(0, 0): lambda: (u, v, -np.ones_like(u)), (2, 0): lambda: (-u, v, np.ones_like(u)), (1, 0): lambda: (-np.ones_like(u), v, -u), (0, 1): lambda: (np.ones_like(u), v, u), (1, 1): lambda: (u, np.ones_like(u), v), (2, 1): lambda: (u, -np.ones_like(u), -v)}
    cor = lambda h: np.array(rgb(h), float)
    for (fx, fy), f in faces.items():
        p = np.stack(f(), -1); p = p / np.linalg.norm(p, axis=-1, keepdims=True); y = p[..., 1:2]; h = np.clip(y, 0, 1)
        c = cor('#fff3f4') + (cor('#ffd9e6') - cor('#fff3f4')) * np.clip(h / .14, 0, 1); c = c + (cor('#cfe3ff') - c) * np.clip((h - .1) / .3, 0, 1); c = c + (cor('#8fc3ff') - c) * np.clip((h - .35) / .65, 0, 1)
        sol = np.array([.28, .42, -.86]); sol /= np.linalg.norm(sol); q = (p @ sol)[..., None]
        c = c + (cor('#fffdf2') - c) * (np.clip((q - .7) / .3, 0, 1) ** 3 * .75); c = np.where(q > .9965, cor('#fffef8'), c)
        esp = p * np.array([1, 2.6, 1]); w = np.stack([fb(p + 3, 2.2, 3), fb(p + 9, 2.2, 3), fb(p + 17, 2.2, 3)], -1) - .5
        n = fb(esp + w * .9, 2.0, 6); dens = np.clip((n - .47) / .2, 0, 1) * np.clip((y[..., 0] - .02) / .12, 0, 1); luz = np.clip((fb(esp + w * .9 + sol * .13, 2.0, 5) - n) * -5 + .62, 0, 1)
        nuv = cor('#f6b8d0') + (cor('#ffffff') - cor('#f6b8d0')) * (luz ** .8)[..., None]; c = c + (nuv - c) * (dens ** .75)[..., None]
        # serras de cerejeira no horizonte
        th = np.arctan2(p[..., 0], -p[..., 2])
        for i, (alt, k, tom) in enumerate([(.2, 3, '#d3d3f4'), (.135, 5, '#efc3de'), (.08, 9, '#f3a3c4')]):
            s = sum(math.sin(1.3 * i + j) * np.sin(th * (k + j * 2) + i * 2 + j) / (j + 1) for j in range(4)); linha = alt * (.75 + .22 * s); m = (y[..., 0] < linha) & (y[..., 0] > -.06)
            bruma = np.clip(1 - (y[..., 0] / np.maximum(linha, .01)), 0, 1)[..., None] * .65; c = np.where(m[..., None], cor(tom) + (cor('#fff0f3') - cor(tom)) * bruma, c)
        ab = np.clip(-y / .5, 0, 1); chao = cor('#ffe9ef') + (cor('#f4b2cb') - cor('#ffe9ef')) * ab + ((fb(p + 5, 9, 4) - .5) * 50)[..., None] * ab; c = np.where(y < 0, chao, c)
        L.paste(Image.fromarray(np.dstack([c.clip(0, 255), np.full((F, F), 26)]).astype('uint8'), 'RGBA'), (fx * F, fy * F))
    return L

# ---------- particulas ----------
def particulas():
    S = 32; im = Image.new('RGBA', (S * 8, S * 2)); 
    def cel(i, f, j=0): c = Image.new('RGBA', (S * 4, S * 4)); f(ImageDraw.Draw(c), c); im.paste(c.resize((S, S), Image.LANCZOS), (i * S, j * S))
    def girando(k):  # quatro quadros da petala virando no ar
        def f(d, c):
            t = Image.new('RGBA', (128, 128)); petala(ImageDraw.Draw(t), 64, 64, 54, .5, ('#fbb6d0', '#e0709c')); petala(ImageDraw.Draw(t), 64, 60, 32, .5, ('#ffe1ec', '#f6adc8')); w = [128, 92, 40, 92][k]; t = t.resize((w, 128)); c.paste(t, ((128 - w) // 2, 0))
        return f
    for k in range(4): cel(k, girando(k))
    cel(4, lambda d, c: flor(d, 64, 66, 54)); 
    yy, xx = np.mgrid[0:32, 0:32]; r = np.hypot(xx - 15.5, yy - 15.5) / 16
    g = np.zeros((32, 32, 4), 'uint8'); g[..., :3] = 255; g[..., 3] = (np.clip(1 - r, 0, 1) ** 2 * 255); im.paste(Image.fromarray(g), (5 * S, 0))
    g = np.zeros((32, 32, 4), 'uint8'); g[..., :3] = 255; e = np.clip(1 - r, 0, 1); cr = np.clip(1 - np.minimum(abs(xx - 15.5), abs(yy - 15.5)) / 1.6, 0, 1); g[..., 3] = np.clip(cr * e * 255 + e ** 4 * 255, 0, 255); im.paste(Image.fromarray(g), (6 * S, 0))
    g = np.zeros((32, 32, 4), 'uint8'); g[..., :3] = 255; g[..., 3] = np.clip(1 - abs(r - .8) / .13, 0, 1) * 235; im.paste(Image.fromarray(g), (7 * S, 0))
    n = ruido(64, 64, 20, 5, 4); yy, xx = np.mgrid[0:64, 0:64]; r = np.hypot(xx - 31.5, yy - 31.5) / 32; g = np.zeros((64, 64, 4), 'uint8'); g[..., :3] = (np.array([255, 236, 243]) * (.86 + .14 * n[..., None])); g[..., 3] = np.clip((1 - r) * 1.7 * (n * 1.7 - .35), 0, 1) * 190; nev = Image.fromarray(g)
    return im, nev
if __name__ == '__main__':
    import sys; p = sys.argv[1]; A = atlas(); A.im.resize((1024, 1024), Image.NEAREST).save(p + '/atlas.png'); chapeu().resize((768, 768)).save(p + '/chapeu.png'); ceu().convert('RGB').resize((1152, 768)).save(p + '/ceu.png'); print(A.n)
