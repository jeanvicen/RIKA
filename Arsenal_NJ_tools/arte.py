"""Texturas procedurais do Arsenal NJ (numpy + PIL)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import math

C = 64  # lado de cada célula do atlas

BRILHOS = {  # nome -> cor (RGB)
    "ciano": (60, 235, 255), "azul": (50, 110, 255), "roxo": (175, 70, 255), "rosa": (255, 70, 200),
    "vermelho": (255, 45, 45), "laranja": (255, 140, 30), "amarelo": (255, 225, 70), "verde": (70, 255, 110),
    "lima": (185, 255, 50), "branco": (235, 245, 255), "gelo": (165, 225, 255), "dourado": (255, 195, 60),
}
NB = list(BRILHOS)

METAIS = {
    "aco": (92, 98, 110), "aco_claro": (168, 176, 188), "preto": (34, 35, 42), "ouro": (222, 168, 52),
    "cobre": (184, 104, 62), "ceramica": (226, 230, 236), "carbono": (48, 50, 58), "militar": (84, 98, 62),
    "vermelho": (166, 34, 38), "azul": (38, 74, 158), "roxo": (92, 44, 140), "laranja": (212, 104, 28),
    "amarelo": (218, 184, 44), "madeira": (118, 76, 44), "prata": (200, 206, 216), "rocha": (62, 48, 46),
    "gelo": (150, 200, 232), "vidro": (28, 44, 66), "perigo": (226, 182, 30), "grade": (58, 62, 72),
    "tech": (70, 80, 98), "escama": (44, 92, 74), "bronze": (142, 102, 58), "rosa": (206, 60, 140),
}
NM = list(METAIS)

def rng(s): return np.random.default_rng(s)

def ruido(n, s, oit=4):
    r = rng(s); out = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(oit):
        k = 2 ** (o + 2)
        g = r.random((k, k)); g = np.pad(g, ((0, 1), (0, 1)), mode="wrap")
        im = Image.fromarray((g * 255).astype("uint8")).resize((n + n // k, n + n // k), Image.BICUBIC)
        out += np.asarray(im, float)[:n, :n] / 255 * amp; tot += amp; amp *= .55
    return out / tot

def chanfro(a, b=4, forte=.38):
    """borda iluminada em cima/esquerda e sombra embaixo/direita: dá volume a cada cubo"""
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n]
    luz = np.clip((b - np.minimum(x, y)) / b, 0, 1) * forte
    som = np.clip((b - np.minimum(n - 1 - x, n - 1 - y)) / b, 0, 1) * forte
    k = 1 + luz - som
    return np.clip(a * k[..., None], 0, 255)

def cel_metal(nome, i):
    n = C; cor = np.array(METAIS[nome], float); r = rng(100 + i)
    a = np.ones((n, n, 3)) * cor
    esc = np.repeat(r.normal(0, 1, (n, 1)), n, 1) * .035            # escovado
    a *= (1 + esc + (ruido(n, i + 7) - .5) * .28)[..., None]
    g = np.linspace(1.14, .84, n)[:, None, None]; a = a * g
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    esc_c = tuple(int(c * .55) for c in cor); cla = tuple(min(255, int(c * 1.35 + 12)) for c in cor)
    if nome == "madeira":
        for k in range(9):
            y = int(r.integers(4, 60)); d.line([(4, y), (24, y + int(r.integers(-2, 3))), (60, y)], fill=esc_c)
    elif nome == "perigo":
        for k in range(-64, 64, 20): d.polygon([(k, 64), (k + 10, 64), (k + 74, 0), (k + 64, 0)], fill=(24, 24, 26))
    elif nome == "grade":
        for y in range(8, 60, 8): d.rectangle([7, y, 56, y + 3], fill=(16, 17, 21)); d.line([(7, y + 4), (56, y + 4)], fill=cla)
    elif nome == "carbono":
        for y in range(0, 64, 4):
            for x in range(0, 64, 4):
                if (x + y) // 4 % 2: d.rectangle([x, y, x + 3, y + 3], fill=(36, 38, 45))
    elif nome == "escama":
        for y in range(0, 70, 9):
            for x in range(-6, 70, 12):
                X = x + (6 if (y // 9) % 2 else 0); d.pieslice([X, y - 8, X + 12, y + 8], 0, 180, fill=esc_c, outline=cla)
    elif nome == "rocha":
        for k in range(7):
            p = [(int(v[0]), int(v[1])) for v in r.integers(4, 60, (4, 2))]; d.line(p, fill=(24, 16, 16), width=2)
    elif nome == "vidro":
        d.polygon([(8, 50), (36, 8), (46, 8), (18, 50)], fill=(70, 110, 150)); d.polygon([(28, 54), (54, 16), (57, 20), (34, 54)], fill=(52, 84, 120))
    elif nome == "gelo":
        for k in range(8):
            p = [(int(v[0]), int(v[1])) for v in r.integers(4, 60, (2, 2))]; d.line(p, fill=(222, 244, 255), width=1)
    else:                                                            # painéis + parafusos
        d.rectangle([9, 9, 54, 54], outline=esc_c); d.line([(10, 55), (55, 55), (55, 10)], fill=cla)
        if nome in ("tech", "aco", "ceramica", "azul", "roxo", "vermelho"):
            d.line([(9, 38), (30, 38), (38, 30), (54, 30)], fill=esc_c); d.rectangle([14, 14, 24, 20], outline=esc_c)
        for x, y in ((13, 13), (50, 13), (13, 50), (50, 50)):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=esc_c); d.point((x - 1, y - 1), fill=cla)
    a = chanfro(np.asarray(im, float))
    return np.dstack([a, np.full((n, n), 255.)])

def cel_brilho(cor, i):
    n = C; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    d = np.maximum(abs(x), abs(y)); k = np.clip(1.15 - d ** 2 * .75, 0, 1) + (ruido(n, 300 + i) - .5) * .25
    c = np.array(cor, float); a = c * (.62 + .38 * k[..., None]) + (255 - c) * np.clip(k - .55, 0, 1)[..., None] * 1.3
    return np.dstack([np.clip(a, 0, 255), np.full((n, n), 12.)])    # alpha baixo = emissivo

def cel_circuito(cor, i):
    base = cel_metal("preto", 40 + i); im = Image.new("L", (C, C), 0); d = ImageDraw.Draw(im); r = rng(500 + i)
    d.rectangle([5, 5, 58, 58], outline=255, width=2); d.line([(5, 32), (58, 32)], fill=255, width=3)
    for k in range(5):
        x = int(r.integers(10, 54)); d.line([(x, 32), (x, int(r.choice([10, 54])))], fill=255, width=2)
    m = np.asarray(im, float) / 255; h = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), float) / 255
    a = base[..., :3] * (1 - m[..., None]) + np.array(cor) * m[..., None] + np.array(cor) * h[..., None] * .5
    return np.dstack([np.clip(a, 0, 255), np.where(m > .5, 10, 255 - h * 120)])

def circulo_magico(n, cor=(255, 200, 80), semente=1, alfa=True):
    S = n * 4; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); c = S / 2
    def an(r, w): d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=int(w))
    R = c * .97; an(R, S * .012); an(R * .92, S * .006); an(R * .74, S * .01); an(R * .7, S * .004); an(R * .34, S * .01); an(R * .28, S * .004)
    for q, off in ((3, 0), (3, 60)):
        p = [(c + R * .72 * math.cos(math.radians(a * 360 / q + off - 90)), c + R * .72 * math.sin(math.radians(a * 360 / q + off - 90))) for a in range(q)]
        d.polygon(p, outline=255, width=int(S * .008))
    r = rng(semente)
    for k in range(36):                                              # runas
        a = math.radians(k * 10); rr = R * .83
        x, y = c + rr * math.cos(a), c + rr * math.sin(a); s = R * .045
        pts = [(x + float(u) * s, y + float(v) * s) for u, v in r.uniform(-1, 1, (4, 2))]; d.line(pts, fill=255, width=int(S * .006))
    for k in range(12):
        a = math.radians(k * 30); d.line([(c + R * .36 * math.cos(a), c + R * .36 * math.sin(a)), (c + R * .48 * math.cos(a), c + R * .48 * math.sin(a))], fill=255, width=int(S * .008))
        x, y = c + R * .58 * math.cos(a), c + R * .58 * math.sin(a); s = R * .035; d.ellipse([x - s, y - s, x + s, y + s], outline=255, width=int(S * .006))
    an(R * .1, S * .02)
    m = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255
    h = np.asarray(im.filter(ImageFilter.GaussianBlur(S * .012)).resize((n, n), Image.LANCZOS), float) / 255
    v = np.clip(m * 1.3 + h * .8, 0, 1); co = np.array(cor, float)
    rgb = co * np.clip(v * 1.5, .5, 1)[..., None] + (255 - co) * (m ** 2)[..., None] * .7
    a = np.where(v > .28, 10, 0) if alfa else v * 255               # recorte + emissivo
    out = np.dstack([np.clip(rgb, 0, 255), a]); out[out[..., 3] == 0] = 0
    return out

def estrela(n, cor):
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x, y); t = np.arctan2(y, x)
    lim = .28 + .68 * np.abs(np.cos(t * 4)) ** 10 * (.75 + .25 * np.cos(t * 2) ** 2)
    v = np.clip(1.4 - r / lim, 0, 1); c = np.array(cor, float)
    a = c + (255 - c) * np.clip(v * 1.6 - .5, 0, 1)[..., None]
    out = np.dstack([a, np.where(v > .22, 8, 0)]); out[out[..., 3] == 0] = 0; return out

def cel_olho():
    n = C; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x, y); t = np.arctan2(y, x)
    a = np.zeros((n, n, 3)) + np.array([24, 6, 10]); ir = r < .8
    a[ir] = (np.array([255, 60, 20]) * (.55 + .45 * np.abs(np.sin(t * 9 + r * 6)))[..., None])[ir]; a[r < .52] = (255, 190, 60)
    a[(abs(x) < .13 * (1 - (y / .62) ** 2).clip(0)) & (abs(y) < .62)] = (8, 0, 4)
    return np.dstack([a, np.where(ir, 8, 255)])

def cel_galaxia(s=9):
    n = C; r = rng(s); v = ruido(n, s, 5); w = ruido(n, s + 1, 5)
    a = np.dstack([40 + 190 * v ** 2, 10 + 60 * w ** 2, 70 + 180 * w]); 
    for k in range(40): yy, xx = r.integers(0, n, 2); a[yy, xx] = 255
    return np.dstack([a, np.full((n, n), 10.)])

ESPECIAIS = ["circ", "circ", "olho", "galaxia", "vazio", "chama", "lamina", "nuvem"]
CEL = {}
def atlas_armas():
    A = np.zeros((512, 512, 4)); i = 0
    def poe(nome, img):
        nonlocal i
        y, x = divmod(i, 8); A[y * C:(y + 1) * C, x * C:(x + 1) * C] = img; CEL[nome] = (x * C, y * C, C, C); i += 1
    for k, m in enumerate(NM): poe(m, cel_metal(m, k))
    for k, b in enumerate(NB): poe("b_" + b, cel_brilho(BRILHOS[b], k))
    for k, b in enumerate(NB): poe("c_" + b, cel_circuito(BRILHOS[b], k))
    A[384:512, 0:128] = circulo_magico(128); CEL["circulo"] = (0, 384, 128, 128)
    ox = 128
    for k, (nome, img) in enumerate([("olho", cel_olho()), ("galaxia", cel_galaxia()), ("vazio", np.dstack([np.zeros((C, C, 3)) + 3, np.full((C, C), 255.)])),
                                     ("chama", None), ("flash_quente", estrela(C, (255, 170, 50))), ("flash_frio", estrela(C, (90, 210, 255)))]):
        x = 128 + k * C
        if img is None:
            v = np.linspace(1, 0, C)[:, None] * np.ones((1, C)) ; q = ruido(C, 77)
            img = np.dstack([np.full((C, C), 255.), 60 + 190 * v * (.6 + .4 * q), 20 + 150 * v ** 3, np.full((C, C), 8.)])
        A[384:448, x:x + C] = img; CEL[nome] = (x, 384, C, C)
    for k, (nome, cor) in enumerate([("flash_roxo", (190, 80, 255)), ("flash_verde", (120, 255, 90)), ("flash_vermelho", (255, 60, 50)), ("flash_branco", (225, 235, 255))]):
        x = 128 + k * C; A[448:512, x:x + C] = estrela(C, cor); CEL[nome] = (x, 448, C, C)
    return Image.fromarray(np.clip(A, 0, 255).astype("uint8"), "RGBA")
atlas = atlas_armas()
