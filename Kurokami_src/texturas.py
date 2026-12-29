"""KUROKAMI - texturas procedurais (numpy + Pillow). Nada de asset de terceiros."""
import math, os
import numpy as np
from PIL import Image, ImageDraw

RNG = np.random.default_rng(9001)
RAMPA = [(0.0, (5, 2, 10)), (0.18, (20, 7, 40)), (0.38, (66, 20, 140)), (0.58, (132, 44, 224)),
         (0.76, (186, 98, 255)), (0.9, (228, 188, 255)), (1.0, (255, 248, 255))]


def rampa(v):
    v = np.clip(np.asarray(v, float), 0, 1)
    xs = [p[0] for p in RAMPA]
    return np.stack([np.interp(v, xs, [p[1][c] for p in RAMPA]) for c in range(3)], -1)


def grade(w, h):
    y, x = np.mgrid[0:h, 0:w]
    return (x + .5) / w, (y + .5) / h


def ruido(w, h, cel=8, oit=4, semente=0):
    """Value-noise que repete nas bordas (serve para uv_anim)."""
    r = np.random.default_rng(semente)
    out, amp, tot = np.zeros((h, w)), 1.0, 0
    c = cel
    for _ in range(oit):
        g = r.random((c, c))
        x, y = grade(w, h)
        fx, fy = x * c, y * c
        ix, iy = fx.astype(int), fy.astype(int)
        tx, ty = fx - ix, fy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        a = g[iy % c, ix % c] * (1 - tx) + g[iy % c, (ix + 1) % c] * tx
        b = g[(iy + 1) % c, ix % c] * (1 - tx) + g[(iy + 1) % c, (ix + 1) % c] * tx
        out += (a * (1 - ty) + b * ty) * amp
        tot += amp
        amp *= .5
        c *= 2
    return out / tot


def quant(v, n=9):
    return np.round(np.clip(v, 0, 1) * n) / n


def img(rgb, a=None):
    h, w = rgb.shape[:2]
    a = np.full((h, w), 255.0) if a is None else np.asarray(a, float)
    return Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), 'RGBA')


def estrelas(w, h, n, sem=1, brilho=(.6, 1)):
    r = np.random.default_rng(sem)
    v = np.zeros((h, w))
    for _ in range(n):
        x, y, b = r.integers(w), r.integers(h), r.uniform(*brilho)
        v[y, x] = max(v[y, x], b)
        if b > .92:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v[(y + dy) % h, (x + dx) % w] = max(v[(y + dy) % h, (x + dx) % w], b * .6)
    return v


def linha_raio(d, p0, p1, desvio, sem, larg, cor, ramos=0):
    r = np.random.default_rng(sem)
    pts = [p0, p1]
    while len(pts) < 33:
        n = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            o = r.uniform(-1, 1) * desvio
            n += [(mx - dy / L * o, my + dx / L * o), b]
        pts = n
        desvio *= .55
    d.line(pts, fill=cor, width=larg)
    for i in range(ramos):
        k = r.integers(4, len(pts) - 6)
        a = r.uniform(-1, 1) * 1.1 + math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * r.uniform(.15, .35)
        linha_raio(d, pts[k], (pts[k][0] + math.cos(a) * L, pts[k][1] + math.sin(a) * L), L * .15, sem * 31 + i, max(1, larg - 1), cor)
    return pts


# ------------------------------------------------------------------ entidades
def ceu(n=256):
    """Ceu cosmico: nebulosa, estrelas e rachaduras dimensionais. Repete nas bordas."""
    a, b = ruido(n, n, 3, 5, 11), ruido(n, n, 4, 5, 12)
    neb = np.clip((a - .40) * 2.6, 0, 1) * (.4 + 1.0 * b)
    v = quant(neb * .72, 14)
    rgb = rampa(v) * np.array([.95, .8, 1.0])
    rgb += (np.clip((b - .6) * 3, 0, 1) * 34)[..., None] * np.array([1.2, .1, .8])
    rgb = rgb * .8 + np.array([4, 1, 9])
    e = estrelas(n, n, 520, 3, (.35, 1))
    rgb = rgb * (1 - e[..., None]) + e[..., None] * np.array([240, 225, 255])
    im = img(rgb)
    d = ImageDraw.Draw(im)
    for i, (p, q) in enumerate([((20, 30), (110, 120)), ((150, 200), (240, 130)), ((160, 20), (205, 95)), ((40, 230), (95, 165))]):
        linha_raio(d, p, q, 26, 70 + i, 3, (92, 28, 180, 255), 3)
        linha_raio(d, p, q, 26, 70 + i, 1, (245, 222, 255, 255), 3)
    return im


def chao(n=256):
    x, y = grade(n, n)
    r = np.hypot(x - .5, y - .5) * 2
    nb = ruido(n, n, 5, 5, 21)
    ang = np.arctan2(y - .5, x - .5)
    esp = .5 + .5 * np.sin(ang * 3 + np.log(r + .05) * 7)
    v = np.clip((nb - .4) * 1.2, 0, 1) * (.25 + .5 * esp) * (1 - r * .35)
    rgb = rampa(quant(v * .7, 14)) * .8
    e = estrelas(n, n, 420, 5, (.3, .95))[..., None]
    rgb = rgb * (1 - e) + e * np.array([225, 205, 255])
    return img(rgb, np.where(r < .985, 255, 0))


def runa(d, cx, cy, t, ang, sem, cor, w=1):
    r = np.random.default_rng(sem)
    pts = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(p):
        x, y = p[0] * t * .6, p[1] * t
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    for _ in range(4):
        a, b = r.choice(9, 2, replace=False)
        d.line([tr(pts[a]), tr(pts[b])], fill=cor, width=w)


def circulo(n=512, camada=0):
    """Selo dimensional (fundo preto = aditivo). camada 0 = anel externo, 1 = estrela, 2 = olho."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    c = n / 2
    V, L, B = (124, 40, 214, 255), (190, 110, 255, 255), (246, 226, 255, 255)

    def circ(r, cor, w):
        d.ellipse([c - r, c - r, c + r, c + r], outline=cor, width=w)
    if camada == 0:
        for r, cor, w in ((.985, V, 5), (.955, B, 2), (.80, L, 3), (.775, V, 2)):
            circ(r * c, cor, w)
        for i in range(28):
            a = i / 28 * math.tau
            runa(d, c + math.cos(a) * c * .877, c + math.sin(a) * c * .877, n * .027, a + math.pi / 2, 100 + i, B if i % 4 == 0 else L, 3)
        for i in range(56):
            a = (i + .5) / 56 * math.tau
            d.line([(c + math.cos(a) * c * .955, c + math.sin(a) * c * .955), (c + math.cos(a) * c * .93, c + math.sin(a) * c * .93)], fill=V, width=2)
    elif camada == 1:
        for k, (lados, passo, r) in enumerate(((7, 3, .93), (7, 2, .93))):
            p = [(c + math.cos(i / lados * math.tau - math.pi / 2) * c * r, c + math.sin(i / lados * math.tau - math.pi / 2) * c * r) for i in range(lados)]
            for i in range(lados):
                d.line([p[i], p[(i + passo) % lados]], fill=(L, V)[k], width=4 - k)
        circ(.95 * c, L, 4)
        circ(.42 * c, V, 3)
        for i in range(7):
            a = i / 7 * math.tau - math.pi / 2
            x, y, r = c + math.cos(a) * c * .93, c + math.sin(a) * c * .93, n * .032
            d.ellipse([x - r, y - r, x + r, y + r], fill=(0, 0, 0, 255), outline=B, width=3)
            runa(d, x, y, n * .015, a, 300 + i, B, 2)
    else:
        circ(.97 * c, L, 6)
        pts = [(c + math.cos(t) * c * .86, c + math.sin(t) * abs(math.sin(t)) ** .7 * c * .5) for t in np.linspace(0, math.tau, 80)]
        d.line(pts + pts[:1], fill=B, width=7, joint='curve')
        d.ellipse([c - c * .36, c - c * .36, c + c * .36, c + c * .36], outline=L, width=9)
        d.ellipse([c - c * .1, c - c * .34, c + c * .1, c + c * .34], fill=B)
        for i in range(24):
            a = i / 24 * math.tau
            d.line([(c + math.cos(a) * c * .97, c + math.sin(a) * c * .97), (c + math.cos(a) * c * (.8 if i % 2 else .7), c + math.sin(a) * c * (.8 if i % 2 else .7))], fill=V, width=4)
    return im.resize((n // 2, n // 2), Image.LANCZOS)


def espiral(n=64, bracos=3, torce=5.5, esc=1.0, buraco=.12, sem=2, furo=0):
    x, y = grade(n, n)
    r = np.hypot(x - .5, y - .5) * 2
    a = np.arctan2(y - .5, x - .5)
    s = .5 + .5 * np.sin(a * bracos + np.log(r + .04) * torce)
    v = (s ** 1.6 * .8 + ruido(n, n, 6, 3, sem) * .25) * np.clip((r - buraco) * 2.2, 0, 1) * esc
    v = np.where(r > .82, v + (r - .82) * 2.2, v)
    rgb = rampa(quant(v, 11))
    e = estrelas(n, n, 26, sem + 5, (.5, .95))[..., None] * (r < .8)[..., None]
    rgb = rgb * (1 - e) + e * np.array([240, 220, 255])
    return img(rgb, np.where((r < .985) & (r >= furo), 255, 0))


def com_alfa(im, forca=1.6):
    a = np.asarray(im).astype(float)
    m = a[..., :3].max(-1)
    rgb = a[..., :3] / np.maximum(m, 1)[..., None] * 255
    return img(np.where(m[..., None] > 6, rgb, 160), np.clip(m * forca, 0, 255))


def halo(n=64, forca=1.0, expo=2.2, anel=None):
    x, y = grade(n, n)
    r = np.hypot(x - .5, y - .5) * 2
    v = np.clip(1 - r, 0, 1) ** expo if anel is None else np.clip(1 - np.abs(r - anel[0]) / anel[1], 0, 1) ** expo
    v = quant(v * forca, 24)
    return img(rampa(v) * (v[..., None] ** .5) - 4)


def fenda(w=64, h=128, sem=5):
    """Rasgo na realidade: lente irregular, vazio estrelado dentro e borda incandescente."""
    r = np.random.default_rng(sem)
    x, y = grade(w, h)
    k = np.sin(np.pi * np.clip(y, 0, 1)) ** .8
    ys = np.linspace(0, 1, 15)
    jl, jr = np.interp(y[:, 0], ys, r.uniform(-.09, .09, 15)), np.interp(y[:, 0], ys, r.uniform(-.09, .09, 15))
    meio = .5 + np.interp(y[:, 0], ys, r.uniform(-.07, .07, 15))
    L, R = (meio - .27 * k[:, 0] + jl * k[:, 0]), (meio + .27 * k[:, 0] + jr * k[:, 0])
    dist = np.minimum(x - L[:, None], R[:, None] - x) * w
    neb = np.clip((ruido(w, h, 4, 4, 33) - .42) * 1.6, 0, 1) * .6
    v = np.where(dist < 1.3, 1, np.where(dist < 2.6, .82, np.where(dist < 4.2, .6, neb)))
    rgb = rampa(quant(v, 14))
    e = (estrelas(w, h, 90, 34, (.4, 1)) * (dist > 4))[..., None]
    rgb = rgb * (1 - e) + e * np.array([245, 230, 255])
    return img(rgb, np.where(dist > 0, 255, 0))


def fenda_brilho(w=64, h=128):
    x, y = grade(w, h)
    k = np.sin(np.pi * y) ** 1.1
    d = np.abs(x - .5) / (.5 * k + 1e-3)
    v = np.clip(1 - d, 0, 1) ** 1.5 * k * .75
    n = ruido(w, h, 6, 3, 40)
    v = quant(v * (.6 + .7 * n), 20)
    return img(rampa(v) * (v[..., None] ** .5) - 4)


def energia(n=64, sem=50):
    a, b = ruido(n, n, 4, 4, sem), ruido(n, n, 5, 4, sem + 1)
    v = np.clip(1 - np.abs(a - b) * 9, 0, 1) ** 2 * .8 + np.clip(a - .55, 0, 1) * .5
    v = quant(v, 16)
    return img(rampa(v) * (v[..., None] ** .6) - 4)


def hexagonos(n=128):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    s = n / 4
    for j in range(-1, 6):
        for i in range(-1, 6):
            cx, cy = i * s + (j % 2) * s / 2, j * n / 4
            R = s * .56
            p = [(cx + math.cos(k / 6 * math.tau + math.pi / 6) * R, cy + math.sin(k / 6 * math.tau + math.pi / 6) * R * 1.16) for k in range(7)]
            b = 1 if (i % 4 * 3 + j % 4) % 5 == 0 else 0
            if b:
                d.polygon(p, fill=(26, 7, 52, 255))
            d.line(p, fill=(120, 52, 200, 255) if b else (54, 18, 104, 255), width=2)
    return im


def crescente(w=128, h=64, brilho=False):
    """Lua cortante; ponta da curva para CIMA da textura (= frente da onda)."""
    x, y = grade(w, h)
    X, Y = (x - .5) * 2, y
    ext = .06 + .86 * X ** 2
    inte = .52 + .44 * X ** 2 - .02
    d = (Y - ext) / np.maximum(inte - ext, 1e-3)
    dentro = (d > 0) & (d < 1) & (np.abs(X) < .985)
    if not brilho:
        n = ruido(w, h, 8, 3, 61)
        v = np.where(d < .12, 1, np.where(d < .28, .84, np.where(d < .5, .62, .36 - .3 * (d - .5) * 2 + (n - .5) * .35)))
        cor = dentro & ((d < .55) | (n > .3 + (d - .55) * .8))
        return img(rampa(quant(v, 14)), np.where(cor, 255, 0))
    v = np.clip(1 - np.abs(d - .3) / 1.1, 0, 1) ** 1.6 * np.clip(1 - np.abs(X), 0, 1) ** .4 * .8
    v = quant(v, 22)
    return img(rampa(v) * (v[..., None] ** .5) - 4)


def pilar(n=64):
    """Atlas 64x64: [0-31]x[0-63] face com runas; [32-47]x[0-15] topo; [32-47]x[16-31] pedra; [48-63] energia; [32-63]x[32-63] olho."""
    rn = ruido(n, n, 16, 3, 71)
    v = .1 + (rn - .5) * .16
    rgb = rampa(quant(v, 40))
    im = img(rgb * .9 + 5)
    d = ImageDraw.Draw(im)
    for y in range(0, 64, 16):
        d.line([(0, y), (31, y)], fill=(10, 4, 20, 255))
        d.line([(0, y + 1), (31, y + 1)], fill=(58, 34, 92, 255))
    d.line([(0, 0), (0, 63)], fill=(70, 42, 110, 255))
    d.line([(31, 0), (31, 63)], fill=(8, 3, 16, 255))
    for i in range(4):
        runa(d, 15.5, 8 + i * 16, 5, 0, 500 + i, (120, 40, 210, 255), 3)
        runa(d, 15.5, 8 + i * 16, 5, 0, 500 + i, (238, 200, 255, 255), 1)
    d.rectangle([48, 0, 63, 31], fill=(150, 62, 240, 255))
    d.rectangle([51, 0, 60, 31], fill=(206, 140, 255, 255))
    d.rectangle([54, 0, 57, 31], fill=(255, 246, 255, 255))
    d.ellipse([34, 38, 61, 57], fill=(18, 6, 34, 255), outline=(190, 110, 255, 255), width=2)
    d.ellipse([41, 40, 54, 55], fill=(132, 44, 224, 255))
    d.ellipse([46, 41, 49, 54], fill=(255, 246, 255, 255))
    return im


def fragmentos(n=64):
    """8 tiles 16x16: pedra, ardosia, terra, grama-topo, grama-lado, obsidiana, obsidiana chorona, ametista."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))

    def tile(ix, iy, base, var, sem, extra=None):
        r = np.random.default_rng(sem)
        t = np.zeros((16, 16, 3)) + np.array(base) + (r.random((16, 16, 1)) - .5) * var + (ruido(16, 16, 4, 2, sem)[..., None] - .5) * var
        if extra:
            extra(t, r)
        im.paste(img(t), (ix * 16, iy * 16))

    def choro(t, r):
        for _ in range(9):
            x, y = r.integers(1, 15), r.integers(1, 13)
            t[y:y + r.integers(1, 4), x] = (178, 84, 255)
            t[y, x] = (238, 190, 255)

    def lado(t, r):
        for x in range(16):
            h = r.integers(3, 6)
            t[:h, x] = np.array([88, 132, 60]) + r.integers(-16, 16)
    tile(0, 0, (122, 120, 126), 34, 1)
    tile(1, 0, (72, 70, 82), 34, 2)
    tile(2, 0, (128, 92, 66), 38, 3)
    tile(3, 0, (92, 140, 62), 40, 4)
    tile(0, 1, (128, 92, 66), 38, 5, lado)
    tile(1, 1, (22, 14, 36), 22, 6)
    tile(2, 1, (24, 12, 42), 20, 7, choro)
    tile(3, 1, (142, 92, 206), 66, 8)
    return im


def disfarces(n=64):
    """12 tiles 16x16 da casa e da arvore, no estilo dos blocos do jogo."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))

    def b(c, var, sem):
        r = np.random.default_rng(sem)
        return np.zeros((16, 16, 3)) + np.array(c, float) + (r.random((16, 16, 1)) - .5) * var

    def poe(i, t, a=None):
        im.paste(img(t, a), (i % 4 * 16, i // 4 * 16))
    r = np.random.default_rng(5)

    def tabua(c, sem):
        t = b(c, 18, sem)
        for y in (3, 7, 11, 15):
            t[y] *= .68
        for y, x in ((1, 5), (5, 12), (9, 3), (13, 9)):
            t[y - 1:y + 2, x] *= .72
        return t
    poe(0, tabua((166, 134, 80), 1))
    t = b((104, 82, 50), 22, 2)
    for x in range(0, 16, 3):
        t[:, x] *= .74
    poe(1, t)
    t = b((158, 128, 78), 14, 3)
    y, x = np.mgrid[0:16, 0:16]
    q = np.maximum(abs(x - 7.5), abs(y - 7.5)).astype(int)
    t[q % 2 == 0] *= .82
    t[q >= 7] = (96, 76, 46)
    poe(2, t)
    rr = r.random((16, 16))
    t = b((62, 116, 34), 10, 4) * (.62 + .62 * rr)[..., None]
    poe(3, t, np.where(rr < .13, 0, 255))
    t = b((128, 126, 128), 26, 5)
    for (x0, y0) in ((0, 0), (6, 0), (12, 1), (3, 5), (9, 5), (0, 10), (6, 10), (12, 9)):
        t[y0:y0 + 1, x0:x0 + 5] *= .6
        t[y0:y0 + 5, x0:x0 + 1] *= .6
    poe(4, t)
    for i, alto in ((5, True), (6, False)):
        t = tabua((140, 104, 60), 6 + i)
        t[:, 0] *= .55; t[:, 15] *= .55
        t[0 if alto else 15] *= .55
        if alto:
            for (x0, x1) in ((3, 7), (9, 13)):
                t[3:9, x0:x1] = (150, 196, 224); t[3, x0:x1] = (90, 64, 36); t[8, x0:x1] = (90, 64, 36); t[5, x0 + 1] = (230, 244, 250)
        else:
            t[1:3, 12:14] = (60, 52, 48)
        poe(i, t)
    t = b((250, 206, 112), 12, 9)
    t[:, (0, 15)] = (104, 78, 44); t[(0, 15), :] = (104, 78, 44); t[7:9, :] = (120, 92, 54); t[:, 7:9] = (120, 92, 54)
    poe(7, t)
    t = tabua((92, 60, 34), 10)
    t[::4, ::5] *= 1.2
    poe(8, t)
    poe(9, b((122, 86, 60), 30, 11))
    t, a = b((70, 140, 50), 30, 12), np.zeros((16, 16))
    for x0, c in ((2, (226, 70, 70)), (6, (250, 214, 80)), (10, (186, 98, 255)), (13, (246, 240, 250))):
        a[5:16, x0 + 1] = 255
        t[3:6, x0:x0 + 3] = c; a[3:6, x0:x0 + 3] = 255; t[4, x0 + 1] = (255, 240, 150)
    poe(10, t, a)
    t = b((255, 170, 60), 40, 13); t[5:11, 5:11] = (255, 240, 170)
    poe(11, t)
    return im


def lamina(n=64):
    """Lamina gigante. x0-15: fio+corpo (frente); 16-31: energia; 32-47: guarda; y32+: olho."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    a = np.asarray(ruido(64, 64, 8, 3, 81))
    t = np.zeros((64, 16, 3))
    for x in range(16):
        base = [1, .92, .74, .5, .2, .1, .06, .04, .04, .05, .08, .1, .13, .2, .3, .42][x]
        t[:, x] = rampa(np.clip(base + (a[:, x] - .5) * .1, 0, 1))
    im.paste(img(t), (0, 0))
    d = ImageDraw.Draw(im)
    for i in range(4):
        linha_raio(d, (5, 4 + i * 16), (14, 14 + i * 16), 4, 800 + i, 1, (206, 130, 255, 255), 0)
    im.paste(energia(64).crop((0, 0, 16, 64)), (16, 0))
    im.paste(pilar().crop((32, 16, 48, 32)), (32, 0))
    im.paste(Image.new('RGBA', (16, 16), (186, 98, 255, 255)), (48, 0))
    im.paste(pilar().crop((32, 32, 64, 64)), (32, 32))
    return im


def portao():
    """(corpo, luz) 256x256. [0-159]x[0-223] as duas folhas em 2x; coluna 160+: ouro, metal, energia, pedra, olho 96x96, estandarte 38x96."""
    n = 256
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lu = Image.new('RGBA', (n, n), (0, 0, 0, 0)); L = ImageDraw.Draw(lu)
    x, y = grade(160, 224)
    veio = ruido(160, 224, 10, 3, 401) * .5 + np.random.default_rng(4).random((1, 160)) * .5
    v = np.stack([26 + veio * 26, 18 + veio * 20, 38 + veio * 34], -1)
    im.paste(img(np.round(v / 4) * 4), (0, 0))
    OU, OC, OE = (214, 172, 96, 255), (252, 226, 160, 255), (120, 84, 44, 255)
    VI, CL, BR = (132, 44, 224, 255), (196, 116, 255, 255), (252, 238, 255, 255)
    for i in range(0, 160, 16):                                        # tabuas
        d.line([(i, 0), (i, 223)], fill=(8, 5, 14, 255), width=2); d.line([(i + 2, 0), (i + 2, 223)], fill=(74, 56, 100, 255))
    for m in (0, 80):                                                  # cada folha
        d.rectangle([m + 3, 3, m + 76, 220], outline=OE, width=4); d.rectangle([m + 4, 4, m + 75, 219], outline=OU, width=2)
        c = m + 40
        for y0, y1, w in ((30, 74, 24), (170, 204, 24)):               # paineis ogivais
            pts = [(c - w, y1)] + [(c - w * math.cos(t), y0 + 18 - 20 * math.sin(t) ** 1.0) for t in np.linspace(0, math.pi / 2, 9)] + [(c + w * math.cos(t), y0 + 18 - 20 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 9)] + [(c + w, y1)]
            d.polygon(pts, fill=(14, 8, 26, 255)); d.line(pts + [pts[0]], fill=OE, width=5); d.line(pts + [pts[0]], fill=OU, width=2)
            for k in (-1, 0, 1):
                runa(L, c + k * 14, (y0 + y1) / 2 + 5, 6, 0, 700 + m + y0 + k, VI, 3); runa(L, c + k * 14, (y0 + y1) / 2 + 5, 6, 0, 700 + m + y0 + k, BR, 1)
        for yy in range(16, 214, 11):                                  # runas correndo pela borda externa
            xx = m + 11 if m == 0 else m + 68
            runa(L, xx, yy, 3, 0, 800 + yy + m, CL, 1)
        for yy in (12, 211):
            for k in range(5):
                d.ellipse([m + 14 + k * 13 - 2, yy - 2, m + 14 + k * 13 + 2, yy + 2], fill=OC, outline=OE)
    # veios de energia saindo do olho
    for i in range(10):
        a = i / 10 * math.tau + .2
        linha_raio(L, (80 + math.cos(a) * 46, 92 + math.sin(a) * 46), (80 + math.cos(a) * 74, 92 + math.sin(a) * 96), 9, 1200 + i, 2, VI, 1)
        linha_raio(L, (80 + math.cos(a) * 46, 92 + math.sin(a) * 46), (80 + math.cos(a) * 74, 92 + math.sin(a) * 96), 9, 1200 + i, 1, CL)
    # materiais
    r = ruido(32, 32, 6, 3, 402)[..., None]
    X, Y = grade(32, 32)
    im.paste(img(np.array([232, 188, 106]) * (.62 + r * .55) + (Y[..., None] < .15) * 26), (160, 0))
    im.paste(img(np.array([58, 46, 78]) * (.55 + r * .9)), (192, 0))
    en = img(rampa(.62 + .38 * np.clip(1 - np.abs(X - .5) * 3, 0, 1)))
    im.paste(en, (224, 0)); lu.paste(en, (224, 0))
    lu.paste(img(rampa(.35 + .6 * np.clip(1.05 - Y - np.abs(X - .4) * .7 + (r[..., 0] - .5) * .4, 0, 1))), (224, 32))
    ped = np.array([48, 40, 62]) * (.6 + r * .9)
    ped[::16] *= .45; ped[8::16, :] *= .92; ped[:, ::32] *= .5
    im.paste(img(ped), (160, 32))
    # olho dimensional 96x96
    o = Image.new('RGBA', (96, 96), (0, 0, 0, 0)); q = ImageDraw.Draw(o)
    ol = Image.new('RGBA', (96, 96), (0, 0, 0, 0)); ql = ImageDraw.Draw(ol)
    for i in range(16):
        a = i / 16 * math.tau
        e = 47 if i % 2 == 0 else 41
        q.polygon([(48 + math.cos(a) * e, 48 + math.sin(a) * e), (48 + math.cos(a + .16) * 34, 48 + math.sin(a + .16) * 34), (48 + math.cos(a - .16) * 34, 48 + math.sin(a - .16) * 34)], fill=OU if i % 2 == 0 else OE)
    q.ellipse([10, 10, 85, 85], fill=OE); q.ellipse([12, 12, 83, 83], fill=OU); q.ellipse([17, 17, 78, 78], fill=(12, 6, 24, 255), outline=OE, width=2)
    am = [(48 + math.cos(t) * 28, 48 + math.sin(t) * abs(math.sin(t)) ** .6 * 17) for t in np.linspace(0, math.tau, 60)]
    ql.polygon(am, fill=(66, 20, 140, 255)); ql.line(am + [am[0]], fill=BR, width=2)
    ql.ellipse([34, 34, 62, 62], fill=VI); ql.ellipse([38, 38, 58, 58], fill=CL); ql.ellipse([45, 33, 51, 63], fill=(8, 3, 16, 255)); ql.ellipse([41, 38, 45, 42], fill=BR)
    im.paste(o, (160, 64)); lu.paste(ol, (160, 64))
    # estandarte com ponta em V
    e = Image.new('RGBA', (38, 96), (0, 0, 0, 0)); q = ImageDraw.Draw(e)
    q.polygon([(0, 0), (37, 0), (37, 80), (19, 95), (18, 95), (0, 80)], fill=(62, 20, 112, 255))
    q.line([(2, 0), (2, 79), (18, 92), (35, 79), (35, 0)], fill=OU, width=2)
    pq = Image.alpha_composite(o, ol).resize((30, 30), Image.LANCZOS)
    e.paste(pq, (4, 22), pq)
    for i in range(3):
        runa(q, 19, 60 + i * 8, 3, 0, 950 + i, OC, 1)
    ea = np.asarray(e).astype(float); ea[..., :3] *= (.82 + ruido(38, 96, 6, 3, 403) * .36)[..., None]; ea[..., 3] = (ea[..., 3] > 120) * 255
    im.paste(img(ea[..., :3], ea[..., 3]), (160, 160))
    for k in (im, lu):
        A = np.asarray(k).copy(); A[..., 3] = (A[..., 3] > 110) * 255; k.paste(Image.fromarray(A, 'RGBA'))
    return im, lu


def raio(w=16, h=64):
    x, y = grade(w, h)
    v = np.clip(1.15 - np.abs(x - .5) * 2.3, 0, 1)
    return img(rampa(quant(.55 + v * .45, 8)))


def eco(n=64):
    """Skin-holograma: silhueta roxa com linhas de energia e olhos brancos."""
    r = ruido(n, n, 16, 3, 91)
    x, y = grade(n, n)
    v = .42 + (r - .5) * .4 + .14 * (np.sin(y * n * 2.1) > .4)
    im = img(rampa(quant(v, 14)))
    d = ImageDraw.Draw(im)
    for x0 in (9, 13):
        d.rectangle([x0, 11, x0 + 1, 12], fill=(255, 250, 255, 255))
    return im


def nucleo(n=64):
    r = ruido(n, n, 8, 4, 95)
    v = np.clip((r - .56) * 2.2, 0, 1) * .8
    return img(rampa(quant(v, 14)))


def disco(n=128):
    x, y = grade(n, n)
    r = np.hypot(x - .5, y - .5) * 2
    a = np.arctan2(y - .5, x - .5)
    f = np.clip(1 - np.abs(r - .62) / .36, 0, 1) ** 1.2
    v = f * (.55 + .45 * np.sin(r * 46 + np.sin(a * 2) * 2)) * (.65 + .35 * np.sin(a * 2 + r * 9)) + np.clip(1 - np.abs(r - .33) / .06, 0, 1) * .9
    v = quant(v, 20)
    return img(rampa(v) * (np.clip(v, 0, 1)[..., None] ** .5) - 4)


# --- katana ------------------------------------------------------------------
def katana(fase=0, n=64):
    """Atlas da katana. Alfa 255 = iluminado normal; alfa baixo = emissivo (entity_emissive_alpha)."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    px = im.load()
    EM = 6  # alfa emissivo
    pul = .5 + .5 * math.sin(fase / 4 * math.tau)
    rn = np.random.default_rng(77)

    def cor(v):
        return tuple(int(c) for c in rampa(v))
    # lamina (x 0..5, y 0..39): fio claro na esquerda, corpo negro, costas roxo-escuras
    trinca = {}
    x = 3.0
    for y in range(40):
        x += rn.choice([-1, 0, 0, 1])
        x = min(4, max(1, x))
        trinca[y] = int(x)
    for y in range(40):
        for xx in range(6):
            if xx == 0:
                c, a = cor(.72 + .2 * pul), EM
            elif xx == trinca[y] and rn.random() < .8:
                v = .62 + .38 * max(0, math.sin((y / 40 * 2 - fase / 4) * math.tau))
                c, a = cor(v), EM
            else:
                b = 13 + (xx == 5) * 20 + (xx == 1) * 9 + int(rn.integers(0, 7))
                c, a = (b, int(b * .72), int(b * 1.55)), 255
            px[xx, y] = c + (a,)
    # espessura da lamina (x 6..7)
    for y in range(40):
        b = 26 + int(rn.integers(0, 8))
        px[6, y] = (b, int(b * .7), int(b * 1.6), 255)
        px[7, y] = cor(.7 + .2 * pul) + (EM,)
    # cabo trancado (x 8..15, y 0..19)
    for y in range(20):
        for xx in range(8):
            lo = (xx + y) % 4 == 0 or (xx - y) % 4 == 0
            c = (96, 40, 160) if lo else (20, 13, 32)
            j = int(rn.integers(0, 9))
            px[8 + xx, y] = (c[0] + j, c[1] + j, c[2] + j, 255)
    # metal da guarda (x 16..31, y 0..15)
    for y in range(16):
        for xx in range(16):
            b = 34 + int(rn.integers(0, 16)) + (18 if y in (0, 15) or xx in (0, 15) else 0)
            px[16 + xx, y] = (b, int(b * .78), int(b * 1.35), 255)
    # olho dimensional (x 16..31, y 16..31)
    for y in range(16):
        for xx in range(16):
            dx, dy = (xx - 7.5) / 7.5, (y - 7.5) / 7.5
            palp = 1 - abs(dx) ** 1.7
            r = math.hypot(dx, dy)
            if abs(dy) > palp * .82:
                c, a = (30, 20, 46), 255
            elif abs(dy) > palp * .62:
                c, a = cor(.7), EM
            elif abs(dx) < .13 and abs(dy) < .5:
                c, a = cor(.02), 255
            elif r < .5:
                c, a = cor(.66 + .3 * pul - r * .25), EM
            else:
                c, a = cor(.95), EM
            px[16 + xx, 16 + y] = tuple(c) + (a,)
    # energia solida (x 32..39, y 0..7) e cristal (x 40..47, y 0..7)
    for y in range(8):
        for xx in range(8):
            px[32 + xx, y] = cor(.6 + .35 * ((xx + y + fase) % 4) / 3) + (EM,)
            px[40 + xx, y] = cor(.4 + .4 * ((xx * 2 + y + fase) % 5) / 4) + (EM,)
    return im


def icone_katana(n=32):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    p = im.load()

    def s(x, y, c):
        if 0 <= x < n and 0 <= y < n:
            p[x, y] = c + (255,)
    for i in range(20):   # lamina curva
        x = 9 + i + (1 if i > 13 else 0)
        y = 21 - i + (1 if 5 < i < 15 else 0)
        s(x - 1, y - 1, (214, 150, 255)); s(x, y - 1, (120, 44, 214)); s(x, y, (16, 8, 28)); s(x + 1, y, (28, 15, 48)); s(x + 1, y + 1, (58, 30, 98))
        if i % 4 == 1:
            s(x, y, (190, 100, 255))
        if i % 8 == 5:
            s(x + 1, y, (250, 230, 255))
    s(30, 1, (250, 230, 255))
    for i in range(8):    # cabo
        x, y = 1 + i, 30 - i
        for dx, dy in ((0, 0), (1, 0), (0, -1)):
            s(x + dx, y + dy, (112, 48, 186) if i % 3 == 0 else (26, 16, 42))
    for (x, y) in ((5, 17), (6, 18), (6, 19), (7, 20), (8, 21), (9, 22), (10, 23), (11, 24), (12, 24), (13, 25), (7, 18), (11, 23), (12, 25)):
        s(x, y, (74, 50, 112))
    for (x, y) in ((8, 20), (9, 20), (8, 21), (9, 21), (10, 21), (9, 22), (10, 22), (8, 22)):
        s(x, y, (178, 92, 255))
    s(9, 21, (255, 250, 255))
    for x, y, c in ((3, 8, .8), (13, 4, .7), (24, 15, .75), (17, 27, .6), (27, 11, .9), (19, 21, .65)):
        s(x, y, tuple(int(v) for v in rampa(c)))
    return im


# --- particulas --------------------------------------------------------------
def alfa(v, cor=None):
    v = np.clip(v, 0, 1)
    rgb = np.full(v.shape + (3,), 255.0) if cor is None else np.zeros(v.shape + (3,)) + np.array(cor)
    return img(rgb, quant(v, 16) * 255)


def atlas_particulas():
    """128x64, celulas 32: 0 ponto, 1 estrela, 2 fumaca, 3 quadrado, 4 risco, 5 caco, 6 anel, 7 flash."""
    im = Image.new('RGBA', (128, 64), (255, 255, 255, 0))
    x, y = grade(32, 32)
    X, Y = (x - .5) * 2, (y - .5) * 2
    r = np.hypot(X, Y)
    f = [np.clip(1 - r, 0, 1) ** 1.6,
         np.clip(.09 / (np.abs(X * Y) * 9 + .07) - .35, 0, 1) * np.clip(1.05 - r, 0, 1) * 1.6,
         np.clip(1 - r, 0, 1) ** .8 * (.35 + ruido(32, 32, 5, 3, 7) * .9),
         ((np.abs(X) < .55) & (np.abs(Y) < .55)) * (.75 + .25 * (np.abs(X) < .3) * (np.abs(Y) < .3)),
         np.clip(1 - np.abs(X) * 6, 0, 1) * np.clip(1 - np.abs(Y), 0, 1) ** .7 * 1.3,
         ((np.abs(X) * 1.7 + np.abs(Y) * .9 + X * .35) < .8) * (.7 + .3 * (X < 0)),
         np.clip(1 - np.abs(r - .82) / .16, 0, 1) ** 1.3,
         np.clip(1 - r, 0, 1) ** 3 * 1.4 + np.clip(.05 / (np.abs(X) * 3 + .05), 0, 1) * np.clip(1 - np.abs(Y), 0, 1) * .8 + np.clip(.05 / (np.abs(Y) * 3 + .05), 0, 1) * np.clip(1 - np.abs(X), 0, 1) * .8]
    for i, v in enumerate(f):
        im.paste(alfa(v), ((i % 4) * 32, (i // 4) * 32))
    return im


def corte_flip(q=6, n=64):
    """Corte em arco, 6 quadros."""
    im = Image.new('RGBA', (n * q, n), (255, 255, 255, 0))
    x, y = grade(n, n)
    X, Y = (x - .5) * 2, (y - .5) * 2
    for i in range(q):
        t = (i + 1) / q
        r1, r2 = np.hypot(X, Y - .28), np.hypot(X, Y - .62)
        lua = np.clip((1.18 - r1) * 7, 0, 1) * np.clip((r2 - 1.22) * 7, 0, 1)
        ang = (np.arctan2(X, -(Y - .28)) / 1.05 + 1) / 2
        ini, fim = max(0, t * 1.6 - .8), min(1.05, t * 2.4)
        v = lua * np.clip((ang - ini) * 9, 0, 1) * np.clip((fim - ang) * 9, 0, 1)
        g = v * (1 - .3 * t)
        core = np.clip(1 - np.abs(r1 - 1.1) * 9, 0, 1)
        rgb = rampa(np.clip(.55 + core * .45, 0, 1))
        im.paste(img(rgb, quant(g, 12) * 255), (i * n, 0))
    return im


def rachadura(n=128):
    im = Image.new('RGBA', (n, n), (40, 10, 80, 0))
    d = ImageDraw.Draw(im)
    for esp, cor in ((7, (12, 3, 26, 255)), (4, (120, 40, 214, 255)), (2, (250, 226, 255, 255))):
        for i in range(7):
            a = i / 7 * math.tau + .3
            L = n * (.46 if i % 2 else .36)
            linha_raio(d, (n / 2, n / 2), (n / 2 + math.cos(a) * L, n / 2 + math.sin(a) * L), 13, 900 + i, esp if esp < 7 else 6, cor, 2 if esp > 2 else 1)
    return im


def anel(n=128):
    x, y = grade(n, n)
    r = np.hypot(x - .5, y - .5) * 2
    v = np.clip(1 - np.abs(r - .9) / .07, 0, 1) + np.clip(1 - (.9 - r) / .5, 0, 1) ** 2.5 * (r < .9) * .5
    a = np.arctan2(y - .5, x - .5)
    v *= .75 + .25 * np.sin(a * 24)
    return img(rampa(.62 + np.clip(1 - np.abs(r - .9) / .04, 0, 1) * .38), quant(v, 16) * 255)


# --- icones de poderes -------------------------------------------------------
def icones():
    S = 4
    n = 64 * S
    V, L, B, K = (112, 34, 204, 255), (186, 98, 255, 255), (250, 236, 255, 255), (12, 5, 24, 255)

    def base():
        x, y = grade(64, 64)
        r = np.hypot(x - .5, y - .5) * 2
        v = np.clip(.34 - r * .22 + (ruido(64, 64, 5, 3, 3) - .5) * .2, 0.02, 1)
        im = img(rampa(quant(v, 20)), np.where(r < .97, 255, 0)).resize((n, n), Image.NEAREST)
        d = ImageDraw.Draw(im)
        d.ellipse([6, 6, n - 7, n - 7], outline=V, width=3 * S)
        d.ellipse([6 + 3 * S, 6 + 3 * S, n - 7 - 3 * S, n - 7 - 3 * S], outline=(46, 14, 92, 255), width=S)
        return im, d
    P = lambda *a: [(x * S, y * S) for x, y in a]
    out = {}

    def fim(nome, im):
        out[nome] = im.resize((64, 64), Image.LANCZOS)
    # corte: rasgo no ceu + arco
    im, d = base()
    d.polygon(P((32, 8), (38, 22), (35, 32), (40, 44), (32, 57), (28, 42), (30, 31), (25, 20)), fill=K, outline=B, width=S)
    d.arc([10 * S, 22 * S, 54 * S, 62 * S], 200, 340, fill=L, width=3 * S)
    fim('corte', im)
    # portal: espiral
    im, d = base()
    for k in range(3):
        pts = [(32 + math.cos(t + k * math.tau / 3) * t * 5.4, 32 + math.sin(t + k * math.tau / 3) * t * 5.4) for t in np.linspace(.4, 4.1, 40)]
        d.line(P(*pts), fill=(L, B, V)[k], width=3 * S, joint='curve')
    d.ellipse([27 * S, 27 * S, 37 * S, 37 * S], fill=K, outline=B, width=S)
    fim('portal', im)
    # mil cortes
    im, d = base()
    r = np.random.default_rng(4)
    for i in range(9):
        a, o = r.uniform(0, math.pi), r.uniform(-9, 9)
        cx, cy = 32 - math.sin(a) * o, 32 + math.cos(a) * o
        L0 = 23 - abs(o) * .5
        dx, dy = math.cos(a), math.sin(a)
        w = 1.6
        d.polygon(P((cx - dx * L0, cy - dy * L0), (cx - dy * w, cy + dx * w), (cx + dx * L0, cy + dy * L0), (cx + dy * w, cy - dx * w)), fill=(L, B, V)[i % 3])
    fim('mil', im)
    # nucleo
    im, d = base()
    d.ellipse([8 * S, 25 * S, 56 * S, 39 * S], outline=L, width=3 * S)
    d.ellipse([20 * S, 20 * S, 44 * S, 44 * S], fill=K, outline=B, width=2 * S)
    d.arc([8 * S, 25 * S, 56 * S, 39 * S], 5, 175, fill=B, width=2 * S)
    fim('nucleo', im)
    # passo: silhuetas
    im, d = base()
    for i, c in enumerate(((54, 18, 110, 255), V, L, B)):
        x = 14 + i * 9
        d.ellipse([(x - 3.5) * S, 15 * S, (x + 3.5) * S, 22 * S], fill=c)
        d.polygon(P((x - 5, 24), (x + 5, 24), (x + 3, 37), (x + 6, 49), (x + 2, 49), (x, 40), (x - 4, 49), (x - 7, 47), (x - 3, 36)), fill=c)
    fim('passo', im)
    # manto: escudo
    im, d = base()
    d.polygon(P((32, 11), (49, 18), (47, 38), (32, 53), (17, 38), (15, 18)), fill=(40, 12, 82, 255), outline=B, width=2 * S)
    d.polygon(P((32, 19), (42, 24), (41, 36), (32, 45), (23, 36), (22, 24)), outline=L, width=2 * S)
    d.ellipse([28 * S, 27 * S, 36 * S, 36 * S], fill=B)
    fim('manto', im)
    # chuva de laminas
    im, d = base()
    for x, y, c in ((18, 14, L), (32, 20, B), (46, 13, L)):
        d.ellipse([(x - 7) * S, (y - 3) * S, (x + 7) * S, (y + 3) * S], fill=K, outline=V, width=2 * S)
        d.polygon(P((x - 2.5, y), (x + 2.5, y), (x + 2.5, y + 24), (x, y + 32), (x - 2.5, y + 24)), fill=c)
    fim('chuva', im)
    # divisor
    im, d = base()
    d.polygon(P((8, 50), (24, 40), (27, 44), (40, 26), (43, 30), (56, 12), (46, 36), (42, 33), (32, 50), (28, 47), (14, 56)), fill=K, outline=B, width=S)
    d.line(P((10, 40), (50, 10)), fill=L, width=2 * S)
    d.line(P((20, 58), (58, 26)), fill=V, width=2 * S)
    fim('divisor', im)
    # dominio: trono/olho
    im, d = base()
    for i in range(12):
        a = i / 12 * math.tau
        d.line(P((32 + math.cos(a) * 20, 32 + math.sin(a) * 20), (32 + math.cos(a) * 26, 32 + math.sin(a) * 26)), fill=L, width=2 * S)
    pts = [(32 + math.cos(t) * 19, 32 + math.sin(t) * abs(math.sin(t)) ** .7 * 12) for t in np.linspace(0, math.tau, 60)]
    d.polygon(P(*pts), fill=K, outline=B, width=2 * S)
    d.ellipse([24 * S, 24 * S, 40 * S, 40 * S], fill=L)
    d.ellipse([30 * S, 24 * S, 34 * S, 40 * S], fill=K)
    fim('dominio', im)
    # apocalipse: lamina colossal descendo
    im, d = base()
    for i in range(10):
        a = i / 10 * math.tau
        d.polygon(P((32, 40), (32 + math.cos(a) * 27, 40 + math.sin(a) * 18), (32 + math.cos(a + .16) * 24, 40 + math.sin(a + .16) * 16)), fill=V)
    d.polygon(P((28, 6), (36, 6), (36, 40), (32, 52), (28, 40)), fill=K, outline=B, width=2 * S)
    d.line(P((32, 9), (32, 44)), fill=L, width=S)
    d.ellipse([12 * S, 44 * S, 52 * S, 54 * S], outline=B, width=2 * S)
    fim('apocalipse', im)
    # disfarces
    im, d = base()
    d.polygon(P((10, 32), (32, 13), (54, 32)), fill=L, outline=B, width=2 * S)
    d.rectangle([17 * S, 32 * S, 47 * S, 51 * S], fill=(40, 12, 82, 255), outline=B, width=2 * S)
    d.rectangle([28 * S, 38 * S, 36 * S, 51 * S], fill=B)
    fim('casa', im)
    im, d = base()
    d.rectangle([28 * S, 34 * S, 36 * S, 54 * S], fill=B)
    for x, y, r_ in ((32, 20, 11), (21, 29, 9), (43, 29, 9), (32, 31, 10)):
        d.ellipse([(x - r_) * S, (y - r_) * S, (x + r_) * S, (y + r_) * S], fill=L, outline=B, width=S)
    fim('arvore', im)
    # muralha: ameias, torres e portao
    im, d = base()
    d.polygon(P((9, 50), (9, 22), (12, 22), (12, 26), (15, 26), (15, 22), (18, 22), (18, 30), (22, 30), (22, 26), (26, 26), (26, 30), (30, 30), (30, 26), (34, 26), (34, 30), (38, 30), (38, 26), (42, 26), (42, 30), (46, 30), (46, 22), (49, 22), (49, 26), (52, 26), (52, 22), (55, 22), (55, 50)), fill=(40, 12, 82, 255), outline=B, width=2 * S)
    d.polygon(P((24, 50), (24, 41), (27, 36), (32, 33), (37, 36), (40, 41), (40, 50)), fill=L, outline=B, width=S)
    d.line(P((32, 34), (32, 50)), fill=K, width=S)
    d.polygon(P((32, 11), (36, 17), (32, 23), (28, 17)), fill=B)
    fim('muralha', im)
    # utilitarios
    im, d = base()
    for i in range(8):
        a = i / 8 * math.tau
        d.line(P((32, 32), (32 + math.cos(a) * 19, 32 + math.sin(a) * 19)), fill=L, width=6 * S)
    d.ellipse([18 * S, 18 * S, 46 * S, 46 * S], fill=L)
    d.ellipse([25 * S, 25 * S, 39 * S, 39 * S], fill=K, outline=B, width=S)
    fim('config', im)
    im, d = base()
    d.polygon(P((14, 20), (32, 13), (50, 20), (50, 44), (32, 52), (14, 44)), outline=B, width=2 * S)
    d.line(P((14, 20), (32, 27), (50, 20)), fill=L, width=2 * S)
    d.line(P((32, 27), (32, 52)), fill=L, width=2 * S)
    fim('terreno', im)
    im, d = base()
    d.rectangle([17 * S, 12 * S, 47 * S, 52 * S], fill=(40, 12, 82, 255), outline=B, width=2 * S)
    for i in range(5):
        d.line(P((23, 20 + i * 6), (41 - (i % 2) * 6, 20 + i * 6)), fill=L, width=2 * S)
    fim('livro', im)
    return out


def capa(n=256):
    """pack_icon: olho dimensional rasgado por uma katana."""
    c = ceu(256).crop((0, 0, 256, 256)).convert('RGBA')
    x, y = grade(256, 256)
    r = np.hypot(x - .5, y - .5) * 2
    esc = np.clip(1.25 - r, 0.1, 1)[..., None]
    arr = np.asarray(c).astype(float)
    arr[..., :3] *= esc
    add = np.zeros((256, 256, 3))
    for k, s in ((0, 1.0), (1, .62)):
        im = circulo(512, k).resize((int(256 * .94 * s),) * 2, Image.LANCZOS)
        w = im.size[0]
        o = (256 - w) // 2
        add[o:o + w, o:o + w] += np.asarray(im)[..., :3] * (.75 if k == 0 else .5)
    arr[..., :3] = np.clip(arr[..., :3] + add, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    k = icone_katana().resize((192, 192), Image.NEAREST)
    br = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    br.paste(k, (32, 32), k)
    from PIL import ImageFilter
    g = np.asarray(br.filter(ImageFilter.GaussianBlur(9))).astype(float)[..., 3:] / 255
    o = np.asarray(out).astype(float)
    o[..., :3] = np.clip(o[..., :3] * (1 - g * .5) + g * np.array([150, 60, 240]) * .8, 0, 255)
    out = Image.fromarray(o.astype(np.uint8), 'RGBA')
    out.alpha_composite(br)
    return out


def gerar(rp):
    E, P, I, U = (os.path.join(rp, 'textures', p) for p in ('entity/kurokami', 'particle/kurokami', 'items/kurokami', 'ui/kurokami'))
    for p in (E, P, I, U):
        os.makedirs(p, exist_ok=True)

    def sv(im, pasta, nome):
        im.save(os.path.join(pasta, nome + '.png'), optimize=True)
    for i in range(4):
        sv(katana(i), E, f'katana_{i}')
    sv(ceu(), E, 'ceu')
    sv(chao(), E, 'chao')
    for i in range(3):
        sv(circulo(512, i), E, f'circulo_{i}')
    esp = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    esp.paste(espiral(64, 3, 5.5, 1.0, .1, 2, .70), (0, 0)); esp.paste(espiral(64, 4, 7, .85, .16, 8, .66), (64, 0))
    esp.paste(espiral(64, 2, 8, .62, .22, 14), (0, 64))
    esp.paste(pilar().crop((32, 0, 64, 32)), (64, 64)); esp.paste(pilar().crop((0, 0, 32, 32)), (96, 64))
    sv(esp, E, 'portal')
    sv(halo(64, .95, 1.6, (.8, .2)), E, 'halo_anel')
    sv(halo(64, .8, 2.0), E, 'halo')
    sv(fenda(), E, 'fenda'); sv(fenda_brilho(), E, 'fenda_brilho')
    sv(energia(), E, 'energia'); sv(hexagonos(), E, 'hex')
    sv(com_alfa(energia()), E, 'energia_alfa'); sv(com_alfa(halo(64, .95, 1.4, (.8, .2))), E, 'anel_alfa')
    sv(crescente(), E, 'onda'); sv(crescente(brilho=True), E, 'onda_brilho')
    sv(pilar(), E, 'pilar'); sv(fragmentos(), E, 'fragmentos'); sv(lamina(), E, 'lamina')
    pc, pl = portao()
    sv(pc, E, 'portao'); sv(pl, E, 'portao_luz')
    sv(disfarces(), E, 'disfarces'); sv(raio(), E, 'raio'); sv(eco(), E, 'eco'); sv(nucleo(), E, 'nucleo'); sv(disco(), E, 'disco')
    sv(atlas_particulas(), P, 'atlas'); sv(corte_flip(), P, 'corte'); sv(rachadura(), P, 'rachadura'); sv(anel(), P, 'anel')
    sv(icone_katana(), I, 'katana')
    ic = icones()
    for k, im in ic.items():
        sv(im, U, k)
        if k not in ('config', 'terreno', 'livro'):
            sv(im.resize((32, 32), Image.LANCZOS), I, 'selo_' + k)
    capa().save(os.path.join(rp, 'pack_icon.png'), optimize=True)
