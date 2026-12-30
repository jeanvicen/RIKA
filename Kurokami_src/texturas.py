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


# cor -> (matiz escuro, matiz claro). 0 = roxo original
PAL = {1: ((.08, .32, 1), (.25, .66, 1)), 2: ((.8, 0, .05), (1, .2, .15)), 3: ((.16, .6, 1), (.55, .92, 1)), 4: ((1, .13, 0), (1, .62, .1)), 5: ((1, .06, .45), (1, .5, .82)),
       6: ((.85, .45, .02), (1, .82, .28)), 7: ((.5, .72, 1), (.92, .97, 1)), 8: ((.02, .6, .36), (.4, 1, .68))}


def trocar(im, cor):
    """Troca so o matiz: a parte branca do pixel fica, a parte colorida vira a cor nova."""
    if not cor:
        return im
    a = np.asarray(im.convert('RGBA')).astype(float)
    c = a[..., :3]
    lo, hi = c.min(-1, keepdims=True), c.max(-1, keepdims=True)
    e, k = (np.array(x) for x in PAL[cor])
    a[..., :3] = lo + (hi - lo) * (e + (k - e) * hi / 255)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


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
TEMAS = 6      # 0 campo, 1 areia, 2 nether, 3 end, 4 neve, 5 profundezas


def blocos(tema, n=32):
    """4 tiles 16x16: superficie, miolo, pedra, detalhe."""
    im = Image.new('RGBA', (n, n))
    B = [((96, 148, 62), (134, 96, 67), (126, 126, 128), (104, 104, 106)), ((219, 207, 163), (214, 198, 146), (196, 172, 112), (182, 98, 44)), ((112, 38, 38), (98, 30, 32), (74, 68, 76), (255, 142, 40)),
         ((222, 226, 160), (206, 210, 146), (168, 122, 168), (40, 22, 54)), ((246, 250, 252), (150, 190, 246), (126, 126, 128), (118, 164, 240)), ((80, 80, 84), (66, 66, 72), (92, 92, 98), (74, 214, 232))][tema]
    for i, c in enumerate(B):
        r = np.random.default_rng(tema * 10 + i)
        g = ruido(16, 16, 4, 2, tema * 10 + i)[..., None] - .5
        t = np.array(c, float) * (1 + (r.random((16, 16, 1)) - .5) * .26 + g * .34)
        if i == 2:                                   # rejunte de pedregulho
            for _ in range(5):
                x, y = r.integers(0, 13), r.integers(0, 15)
                t[y, x:x + r.integers(2, 5)] *= .72
        if i == 3 and tema in (2, 5):                # veio incandescente / minerio
            m = ruido(16, 16, 5, 2, 90 + tema) < .54
            t[m] = np.array(B[2], float) * (.8 + r.random((16, 16, 1))[m] * .3)
        im.paste(img(t), (i % 2 * 16, i // 2 * 16))
    return im


def cristal(n=32):
    """Gelo facetado: metade clara, metade funda, riscos brancos."""
    x, y = grade(n, n)
    v = .5 + (x < .5) * .24 - y * .22 + (ruido(n, n, 4, 2, 61) - .5) * .3
    v = np.where(np.abs(x + y * .5 - .7) < .04, 1.1, v)
    v = np.where(np.abs(x - y * .35 - .2) < .025, 1.0, v)
    c = np.stack([np.interp(v, (0, .5, .85, 1), q) for q in ((24, 96, 196, 255), (92, 196, 246, 255), (196, 244, 255, 255))], -1)
    return img(np.round(c / 9) * 9)


def gelo_alfa(n=32):
    a = np.asarray(cristal(n)).copy()
    a[..., 3] = np.where(np.asarray(a[..., 0]) > 170, 235, 130)
    a[[0, -1], :, 3] = 245; a[:, [0, -1], 3] = 245
    return Image.fromarray(a, 'RGBA')


def plasma(n=64):
    """Superficie de esfera de energia: clara, com veios brancos."""
    a, b = ruido(n, n, 4, 4, 31), ruido(n, n, 5, 4, 32)
    v = .5 + (a - .5) * .9 + np.clip(1 - np.abs(a - b) * 11, 0, 1) * .42
    return img(rampa(quant(v, 12)))


def chama(w=32, h=64):
    """Lingua de fogo aditiva (rola na vertical)."""
    x, y = grade(w, h)
    n = ruido(w, h, 4, 3, 77)
    v = np.clip(1.15 - np.abs(x - .5) * 2.3, 0, 1) * np.clip(n * 2.1 - .55, 0, 1)
    v = quant(v, 10)
    c = np.stack([np.interp(v, (0, .3, .6, .85, 1), q) for q in ((0, 150, 250, 255, 255), (0, 24, 110, 210, 250), (0, 2, 10, 70, 200))], -1)
    return img(c)


def feixe(n=32):
    x, y = grade(n, n)
    v = quant(np.clip(1 - np.abs(x - .5) * 2.05, 0, 1) ** 1.7 * (.86 + .14 * np.sin(y * math.tau * 2)), 20)
    return img(rampa(v) * (v[..., None] ** .5) - 4)


def templo(n=64):
    """0,0 madeira negra | 16,0 laca vermelha | 32,0 osso | 48,0 brasa | 0,16 telha | 32,16 olho (32x32)."""
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))

    def t(x, y, c, var, sem, veio=0):
        r = ruido(16, 16, 4, 3, sem)[..., None] - .5
        g = np.array(c, float) * (1 + r * var)
        if veio:
            g *= (1 - veio * (np.sin(np.arange(16) * 1.9 + sem)[None, :, None] > .4))
        im.paste(img(g), (x, y))
    t(0, 0, (38, 22, 26), .9, 201, .3); t(16, 0, (150, 18, 24), .6, 202, .22); t(32, 0, (222, 208, 178), .35, 203); t(48, 0, (255, 74, 40), .5, 204); t(16, 16, (92, 10, 18), .5, 206)
    g = np.zeros((16, 16, 3)) + (30, 16, 22)
    g[::4] = (74, 40, 48); g[1::4, ::4] = (56, 28, 36); g[3::4] = (12, 6, 10)
    im.paste(img(g), (0, 16))
    d = ImageDraw.Draw(im)
    d.ellipse([33, 23, 62, 41], fill=(250, 226, 196), outline=(60, 4, 8), width=2); d.ellipse([40, 22, 55, 42], fill=(214, 16, 22)); d.ellipse([46, 23, 49, 41], fill=(14, 2, 4))
    return im


def marmore(im):
    """Portao da muralha antiga -> portao celeste: pedra escura vira marmore, roxo vira luz azulada, ouro fica."""
    a = np.asarray(im).astype(float)
    c = a[..., :3]
    ouro = (c[..., 0] > c[..., 2] + 24)[..., None]
    m = c.max(-1, keepdims=True)
    claro = 128 + m * .62
    b = np.concatenate([claro * .93, claro * .98, claro * 1.04], -1)
    a[..., :3] = np.where(ouro, c * 1.12 + 8, b)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


def icones():
    S = 4
    n = 64 * S
    B, K = (255, 250, 255, 255), (12, 8, 20, 255)
    P = lambda *a: [(x * S, y * S) for x, y in a]
    cor_h = lambda c, k: tuple(int(v * 255 * k) for v in (PAL[c][1] if c else (.73, .38, 1))) + (255,)
    out = {}

    def ic(nome, cor, desenha):
        x, y = grade(64, 64)
        r = np.hypot(x - .5, y - .5) * 2
        v = np.clip(.34 - r * .22 + (ruido(64, 64, 5, 3, 3) - .5) * .2, .02, 1)
        im = trocar(img(rampa(quant(v, 20)), np.where(r < .97, 255, 0)), cor).resize((n, n), Image.NEAREST)
        d = ImageDraw.Draw(im)
        L, V, E = cor_h(cor, 1), cor_h(cor, .66), cor_h(cor, .24)
        d.ellipse([6, 6, n - 7, n - 7], outline=V, width=3 * S); d.ellipse([6 + 3 * S, 6 + 3 * S, n - 7 - 3 * S, n - 7 - 3 * S], outline=E, width=S)
        desenha(d, L, V, E)
        out[nome] = im.resize((64, 64), Image.LANCZOS)
    bola = lambda d, x, y, r, f, o=None, w=2: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=f, outline=o, width=w * S)

    def roxo(d, L, V, E):
        bola(d, 23, 38, 11, (40, 120, 255, 255), (170, 214, 255, 255)); bola(d, 41, 38, 11, (232, 30, 44, 255), (255, 190, 180, 255)); bola(d, 32, 25, 12, (132, 44, 224, 255), B); bola(d, 32, 25, 5, B)

    def gelo(d, L, V, E):
        for i in range(6):
            a = i / 6 * math.tau
            p = lambda r, t=0: (32 + math.cos(a + t) * r, 32 + math.sin(a + t) * r)
            d.line(P(p(0), p(21)), fill=B, width=3 * S)
            for r in (10, 16):
                d.line(P(p(r + 5, .32), p(r), p(r + 5, -.32)), fill=L, width=2 * S)

    def templo_(d, L, V, E):
        d.polygon(P((9, 22), (15, 15), (49, 15), (55, 22), (50, 24), (14, 24)), fill=L, outline=B, width=S)
        for x in (18, 41):
            d.rectangle([x * S, 24 * S, (x + 5) * S, 51 * S], fill=V, outline=B, width=S)
        d.rectangle([14 * S, 29 * S, 50 * S, 33 * S], fill=L, outline=B, width=S)
        d.line(P((22, 54), (43, 36)), fill=B, width=2 * S); d.line(P((26, 37), (41, 53)), fill=B, width=2 * S)

    def arco(d, L, V, E):
        d.arc([14 * S, 12 * S, 54 * S, 52 * S], 95, 265, fill=L, width=4 * S)
        d.line(P((32, 13), (44, 32), (32, 51)), fill=B, width=S); d.line(P((12, 32), (50, 32)), fill=B, width=3 * S)
        d.polygon(P((7, 32), (18, 25), (16, 32), (18, 39)), fill=B)

    def atomo(d, L, V, E):
        for a in (0, 60, 120):
            p = [(32 + math.cos(t) * 21 * math.cos(math.radians(a)) - math.sin(t) * 8 * math.sin(math.radians(a)), 32 + math.cos(t) * 21 * math.sin(math.radians(a)) + math.sin(t) * 8 * math.cos(math.radians(a))) for t in np.linspace(0, math.tau, 50)]
            d.line(P(*p), fill=(L, B, V)[a // 60], width=2 * S)
        bola(d, 32, 32, 6, B, L)

    def estrela(d, L, V, E):
        p = [(32 + math.cos(i * math.pi / 8) * (22 if i % 4 == 0 else 7 if i % 2 else 13), 32 + math.sin(i * math.pi / 8) * (22 if i % 4 == 0 else 7 if i % 2 else 13)) for i in range(16)]
        d.polygon(P(*p), fill=L, outline=B, width=2 * S); bola(d, 32, 32, 6, B)

    def portal_(d, L, V, E):
        for x0, x1 in ((15, 30), (34, 49)):
            d.rectangle([x0 * S, 24 * S, x1 * S, 52 * S], fill=V, outline=B, width=S)
        d.pieslice([15 * S, 9 * S, 49 * S, 41 * S], 180, 360, fill=L, outline=B, width=S)
        d.polygon(P((30, 12), (34, 12), (37, 53), (27, 53)), fill=B)

    def espadas(d, L, V, E):
        for x, y, c in ((17, 12, L), (32, 8, B), (47, 12, L)):
            d.polygon(P((x - 3, y + 11), (x + 3, y + 11), (x + 2.6, y + 33), (x, y + 41), (x - 2.6, y + 33)), fill=c, outline=E, width=S)
            d.rectangle([(x - 6) * S, (y + 8) * S, (x + 6) * S, (y + 11) * S], fill=V); d.rectangle([(x - 1.4) * S, y * S, (x + 1.4) * S, (y + 8) * S], fill=c)

    def singular(d, L, V, E):
        r = np.random.default_rng(5)
        for i in range(12):
            a = i / 12 * math.tau; q = r.uniform(18, 22); t = r.uniform(2.4, 4.4); x, y = 32 + math.cos(a) * q, 32 + math.sin(a) * q
            d.rectangle([(x - t) * S, (y - t) * S, (x + t) * S, (y + t) * S], fill=((134, 96, 67, 255), (126, 126, 128, 255), (96, 148, 62, 255))[i % 3], outline=K, width=S)
        bola(d, 32, 32, 11, K, L, 3); bola(d, 32, 32, 4, B)

    def broca_(d, L, V, E):
        for i in range(6):
            w = 19 - i * 3.1
            d.polygon(P((32 - w, 13 + i * 6), (32 + w, 11 + i * 6), (32 + w - 2.4, 16 + i * 6), (32 - w + 2.4, 18.6 + i * 6)), fill=((134, 96, 67, 255), (170, 170, 172, 255))[i % 2], outline=K, width=S)
        d.polygon(P((28.6, 48), (35.4, 47), (32, 57)), fill=B)

    def canhao(d, L, V, E):
        for i, x in enumerate((9, 15, 21)):
            d.line(P((x, 49 - i * 1), (x + 12, 40 - i * 4)), fill=L, width=2 * S)
        d.polygon(P((26, 27), (34, 15), (47, 15), (54, 26), (51, 39), (40, 45), (28, 39)), fill=(126, 126, 128, 255), outline=K, width=2 * S)
        d.polygon(P((34, 15), (47, 15), (43, 26), (31, 27)), fill=(172, 172, 174, 255)); d.line(P((43, 26), (40, 45)), fill=(84, 84, 88, 255), width=S)

    def dominio_(d, L, V, E):
        for x, y, c in ((14, 28, (134, 96, 67)), (42, 24, (126, 126, 128)), (28, 42, (96, 148, 62)), (27, 11, (150, 150, 152))):
            d.rectangle([x * S, y * S, (x + 10) * S, (y + 10) * S], fill=c + (255,), outline=K, width=S); d.rectangle([x * S, y * S, (x + 10) * S, (y + 3) * S], fill=tuple(min(255, k + 40) for k in c) + (255,))
        d.arc([9 * S, 14 * S, 55 * S, 54 * S], 20, 160, fill=L, width=2 * S); d.arc([9 * S, 10 * S, 55 * S, 50 * S], 200, 340, fill=B, width=2 * S)

    def caminho(d, L, V, E):
        d.polygon(P((7, 50), (23, 17), (31, 31), (39, 20), (57, 50)), fill=E, outline=L, width=2 * S)
        d.ellipse([23 * S, 32 * S, 41 * S, 54 * S], fill=K, outline=B, width=2 * S)
        d.polygon(P((29, 53), (35, 53), (33, 41), (31, 41)), fill=L)
    for nome, cor, f in (('purple', 0, roxo), ('shrine', 2, templo_), ('fuga', 4, arco), ('ice', 3, gelo), ('path', 1, caminho), ('supernova', 5, estrela), ('singularity', 1, singular), ('atomic', 0, atomo),
                         ('gate', 7, portal_), ('swords', 6, espadas), ('drill', 6, broca_), ('cannon', 7, canhao), ('dominion', 8, dominio_)):
        ic(nome, cor, f)

    def menu_(d, L, V, E):
        for i in range(9):
            x, y = 18 + i % 3 * 10, 18 + i // 3 * 10
            d.rectangle([x * S, y * S, (x + 7) * S, (y + 7) * S], fill=(L, B, V)[(i + i // 3) % 3])

    def engre(d, L, V, E):
        for i in range(8):
            a = i / 8 * math.tau
            d.line(P((32, 32), (32 + math.cos(a) * 19, 32 + math.sin(a) * 19)), fill=L, width=6 * S)
        bola(d, 32, 32, 14, L); bola(d, 32, 32, 7, K, B, 1)

    def cubo_(d, L, V, E):
        d.polygon(P((14, 20), (32, 13), (50, 20), (50, 44), (32, 52), (14, 44)), outline=B, width=2 * S)
        d.line(P((14, 20), (32, 27), (50, 20)), fill=L, width=2 * S); d.line(P((32, 27), (32, 52)), fill=L, width=2 * S)

    def livro_(d, L, V, E):
        d.rectangle([17 * S, 12 * S, 47 * S, 52 * S], fill=(40, 12, 82, 255), outline=B, width=2 * S)
        for i in range(5):
            d.line(P((23, 20 + i * 6), (41 - (i % 2) * 6, 20 + i * 6)), fill=L, width=2 * S)

    def volta(d, L, V, E):
        d.arc([15 * S, 15 * S, 49 * S, 49 * S], 200, 500, fill=B, width=4 * S); d.polygon(P((9, 27), (24, 27), (16, 14)), fill=B)
    for nome, f in (('menu', menu_), ('config', engre), ('terreno', cubo_), ('livro', livro_), ('desfazer', volta)):
        ic(nome, 0, f)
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


TODAS = tuple(range(1, 9))
# textura -> cores alem do roxo (o modelo usa a mesma lista para montar o seletor)
VARIA = {'nucleo': (1,), 'plasma': TODAS, 'disco': TODAS, 'halo': TODAS, 'raio': TODAS, 'fenda_brilho': TODAS, 'energia_alfa': TODAS, 'anel_alfa': TODAS, 'onda': (2, 3), 'onda_brilho': (2, 3), 'lamina': (2, 3, 4, 6, 7),
         'feixe': TODAS, 'circulo_0': (1, 2, 3, 4, 5, 6, 7), 'circulo_1': (1, 2, 3, 4, 5, 6, 7), 'circulo_2': (1, 2, 3), 'chao': (1, 2, 3), 'ceu': (1, 3), 'portal': (1,), 'fenda': (2,), 'blocos': tuple(range(1, TEMAS))}


def gerar(rp):
    E, P, I, U = (os.path.join(rp, 'textures', p) for p in ('entity/kurokami', 'particle/kurokami', 'items/kurokami', 'ui/kurokami'))
    for p in (E, P, I, U):
        os.makedirs(p, exist_ok=True)

    def sv(im, pasta, nome):
        im.save(os.path.join(pasta, nome + '.png'), optimize=True)

    def ent(nome, im):
        sv(im, E, nome)
        for c in VARIA.get(nome, ()):
            sv(trocar(im, c), E, f'{nome}_c{c}')
    for i in range(4):
        sv(katana(i), E, f'katana_{i}')
    ent('ceu', ceu()); ent('chao', chao())
    for i in range(3):
        ent(f'circulo_{i}', circulo(512, i))
    esp = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    esp.paste(espiral(64, 3, 5.5, 1.0, .1, 2, .70), (0, 0)); esp.paste(espiral(64, 4, 7, .85, .16, 8, .66), (64, 0))
    esp.paste(espiral(64, 2, 8, .62, .22, 14), (0, 64))
    esp.paste(pilar().crop((32, 0, 64, 32)), (64, 64)); esp.paste(pilar().crop((0, 0, 32, 32)), (96, 64))
    ent('portal', esp); ent('halo', halo(64, .8, 2.0)); ent('fenda', fenda()); ent('fenda_brilho', fenda_brilho())
    ent('energia_alfa', com_alfa(energia())); ent('anel_alfa', com_alfa(halo(64, .95, 1.4, (.8, .2))))
    ent('onda', crescente()); ent('onda_brilho', crescente(brilho=True)); ent('lamina', lamina()); ent('raio', raio()); ent('nucleo', nucleo()); ent('plasma', plasma()); ent('disco', disco()); ent('feixe', feixe())
    pc, pl = portao()
    sv(marmore(pc), E, 'portao'); sv(trocar(pl, 7), E, 'portao_luz')
    sv(cristal(), E, 'cristal'); sv(gelo_alfa(), E, 'gelo_alfa'); sv(chama(), E, 'chama'); sv(templo(), E, 'templo')
    for t in range(TEMAS):
        sv(blocos(t), E, 'blocos' + (f'_c{t}' if t else ''))
    sv(atlas_particulas(), P, 'atlas'); sv(alfa_cinza(corte_flip()), P, 'corte'); sv(alfa_cinza(rachadura()), P, 'rachadura'); sv(alfa_cinza(anel()), P, 'anel')
    sv(icone_katana(), I, 'katana')
    for k, im in icones().items():
        sv(im, U, k)
        if k not in ('config', 'terreno', 'livro', 'desfazer'):
            sv(im.resize((32, 32), Image.LANCZOS), I, 'selo_' + k)
    capa().save(os.path.join(rp, 'pack_icon.png'), optimize=True)


def alfa_cinza(im):
    """Tira o roxo da particula: a cor passa a vir do script."""
    a = np.asarray(im).astype(float)
    a[..., :3] = a[..., :3].max(-1, keepdims=True)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
