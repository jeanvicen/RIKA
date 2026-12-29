"""10 roupas lendárias: modelo de corpo inteiro + textura pintada por painel + pano com física em Molang."""
from base import *
import numpy as np, arte
from PIL import Image, ImageDraw, ImageFilter
from modelos_armas import controle
T, DEN = 512, 6
# (id, nome, base, base2, acento, metal, brilho, estampa)
ROUPAS = [
    ("preta", "Manto da Bandana Negra", (26, 26, 32), (44, 44, 54), (168, 22, 38), (178, 184, 196), (255, 50, 60), "chamas"),
    ("vermelha", "Capuz Carmesim", (142, 18, 28), (62, 10, 18), (236, 78, 40), (226, 172, 58), (255, 120, 40), "chamas"),
    ("azul", "Traje Neon Futurista", (24, 48, 116), (14, 22, 48), (60, 130, 235), (150, 172, 205), (60, 235, 255), "circuito"),
    ("branca", "Vestes Celestiais", (236, 238, 246), (198, 208, 232), (160, 200, 255), (232, 184, 78), (255, 232, 150), "estrelas"),
    ("roxa", "Manto das Sombras", (58, 24, 94), (24, 12, 40), (122, 44, 190), (92, 88, 112), (200, 80, 255), "runas"),
    ("verde", "Guardião de Esmeralda", (20, 104, 66), (12, 52, 40), (60, 190, 110), (206, 168, 74), (90, 255, 150), "folhas"),
    ("dourada", "Armadura Divina do Sol", (214, 156, 44), (246, 238, 220), (255, 214, 110), (255, 200, 80), (255, 240, 150), "sois"),
    ("lunar", "Viajante Lunar", (172, 182, 204), (70, 82, 118), (112, 132, 190), (226, 232, 244), (190, 220, 255), "luas"),
    ("fenix", "Traje da Fênix", (226, 96, 22), (92, 22, 14), (255, 176, 40), (240, 170, 50), (255, 190, 60), "penas"),
    ("galactica", "Imperador do Arsenal Infinito", (30, 20, 66), (12, 10, 26), (106, 58, 200), (226, 180, 72), (120, 210, 255), "galaxia")]

def _poly_estrela(d, x, y, r, cor, n=5, k=.42):
    d.polygon([(x + (r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n), y - (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n)) for i in range(2 * n)], fill=cor)
class Pintor:
    def __init__(s, r): s.r = r; s.A = np.zeros((T, T, 4), "uint8"); s.x = s.y = s.h = 0; s.c = {}
    def cel(s, estilo, w, h):
        W, H = max(4, round(w * DEN)), max(4, round(h * DEN)); k = (estilo, W, H)
        if k not in s.c:
            if s.x + W > T: s.x, s.y, s.h = 0, s.y + s.h, 0
            assert s.y + H <= T, ("atlas cheio", s.r[0])
            s.A[s.y:s.y + H, s.x:s.x + W] = s.pinta(estilo, W, H, (len(estilo) * 31 + W * 7 + H) % 1000); s.c[k] = (s.x, s.y, W, H); s.x += W; s.h = max(s.h, H)
        return s.c[k]
    def pinta(s, e, W, H, sd):
        _, _, b, b2, ac, me, br, est = s.r; y, x = np.mgrid[0:H, 0:W].astype(float); u, v = x / max(1, W - 1), y / max(1, H - 1)
        n = np.asarray(Image.fromarray((arte.ruido(64, sd + 3, 4) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) / 255
        if e == "brilho" or e == "gema":
            c = np.array(br, float); k = np.clip(1.1 - np.hypot(u - .5, v - .5) * 1.3, 0, 1)[..., None]; a = c * (.6 + .4 * k) + (255 - c) * np.clip(k - .45, 0, 1) * 1.3
            if e == "gema": a *= (.75 + .35 * (np.abs(((u + v) * 3) % 1 - .5) * 2))[..., None]
            return np.dstack([np.clip(a, 0, 255), np.full((H, W), 12)])
        if e == "vazio": return np.dstack([np.full((H, W, 3), 6), np.full((H, W), 255)])
        cor = {"pano": b, "pano2": b2, "acento": ac, "metal": me, "capa": b, "saia": b, "peito": b, "costas": b, "manga": b, "calca": b2, "bota": b2, "pena": b if est != "estrelas" else (248, 250, 255), "couro": tuple(int(q * .6 + 20) for q in b2)}[e]
        cor = np.array(cor, float); al = np.full((H, W), 255.)
        if e == "metal":
            a = cor * (1.22 - .5 * v + (n - .5) * .22)[..., None]; a += 70 * np.exp(-((u + v * .5 - .5) / .09) ** 2)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
            if W > 16 and H > 16: d.rectangle([3, 3, W - 4, H - 4], outline=tuple(int(q * .55) for q in cor)); d.rectangle([4, 4, W - 5, H - 5], outline=tuple(int(min(255, q * 1.2 + 10)) for q in cor))
            return np.dstack([np.clip(arte.chanfro_r(np.asarray(im, float)), 0, 255), al])
        dob = np.sin(u * W / 5.5 + np.sin(v * 5 + sd) * 1.6 + n * 5); a = cor * (1.06 - .26 * v + dob * .085 + (n - .5) * .2)[..., None]      # dobras do tecido
        a *= (1 + .035 * (((x + y) % 2) * 2 - 1))[..., None]                                                                               # trama
        if e == "capa" or e == "saia": a = a * (1 - (v ** 2 * .75)[..., None]) + np.array(ac) * (1.0 + dob * .1)[..., None] * (v ** 2 * .75)[..., None]
        if est == "galaxia" and e in ("capa", "saia", "pano", "costas"):
            q = np.asarray(Image.fromarray((arte.ruido(64, sd + 9, 5) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) / 255
            a = a * .55 + np.array([150, 40, 200.]) * (np.clip(n - .42, 0, 1) * 1.9)[..., None] + np.array([20, 110, 230.]) * (np.clip(q - .45, 0, 1) * 2)[..., None]; al = 255 - np.clip(n - .4, 0, 1) * 330
            m = np.random.default_rng(sd).random((H, W)) > .988; a[m] = 255; al[m] = 10
        im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")); d = ImageDraw.Draw(im); g = Image.new("L", (W, H), 0); dg = ImageDraw.Draw(g); r = np.random.default_rng(sd); M = tuple(me); E = tuple(int(q * .5) for q in cor)
        def trim(y0, larg=3): d.rectangle([0, y0, W, y0 + larg], fill=M); d.line([(0, y0 + larg + 1), (W, y0 + larg + 1)], fill=E)
        def motivo(cx, cy, R):
            if est == "estrelas": _poly_estrela(dg, cx, cy, R, 255, 4, .3)
            elif est == "sois": dg.ellipse([cx - R * .45, cy - R * .45, cx + R * .45, cy + R * .45], fill=255); [dg.line([(cx + R * .6 * math.cos(t), cy + R * .6 * math.sin(t)), (cx + R * math.cos(t), cy + R * math.sin(t))], fill=255, width=max(1, int(R / 5))) for t in np.arange(0, 6.28, .7854)]
            elif est == "luas": dg.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255); dg.ellipse([cx - R * .4, cy - R * 1.1, cx + R * 1.4, cy + R * .7], fill=0)
            elif est == "folhas": dg.polygon([(cx, cy - R), (cx + R * .55, cy), (cx, cy + R), (cx - R * .55, cy)], fill=255); dg.line([(cx, cy - R), (cx, cy + R)], fill=60, width=1)
            elif est == "circuito": dg.line([(cx - R, cy), (cx, cy), (cx + R * .5, cy - R * .6), (cx + R * .5, cy - R)], fill=255, width=max(1, int(R / 5))); dg.ellipse([cx - R * .25, cy - R * .25, cx + R * .25, cy + R * .25], fill=255)
            elif est == "runas": dg.line([(cx, cy - R), (cx, cy + R)], fill=255, width=max(1, int(R / 5))); dg.line([(cx - R * .6, cy - R * .4), (cx, cy), (cx + R * .6, cy - R * .5)], fill=255, width=max(1, int(R / 6)))
            elif est == "galaxia": _poly_estrela(dg, cx, cy, R, 255, 6, .45); dg.ellipse([cx - R * .3, cy - R * .3, cx + R * .3, cy + R * .3], fill=0)
            else: dg.polygon([(cx, cy - R), (cx + R * .3, cy - R * .2), (cx + R * .75, cy - R * .5), (cx + R * .5, cy + R * .6), (cx, cy + R), (cx - R * .5, cy + R * .6), (cx - R * .7, cy - R * .2), (cx - R * .2, cy)], fill=255); dg.ellipse([cx - R * .2, cy + R * .1, cx + R * .2, cy + R * .7], fill=0)
        if e == "peito":
            c = W / 2; d.polygon([(c - W * .2, 0), (c + W * .2, 0), (c, H * .42)], fill=tuple(b2)); d.line([(c - W * .24, 0), (c, H * .46), (c + W * .24, 0)], fill=M, width=3); d.line([(c, H * .46), (c, H)], fill=M, width=2)
            for k in range(3): yy = H * (.55 + k * .12); d.line([(c - W * .2, yy), (c + W * .2, yy)], fill=M, width=2); d.ellipse([c - 3, yy - 3, c + 3, yy + 3], fill=tuple(ac), outline=M)
            motivo(W * .23, H * .3, W * .1); motivo(W * .77, H * .3, W * .1); trim(H - 5)
        elif e == "costas": d.ellipse([W * .16, H * .16, W * .84, H * .16 + W * .68], outline=M, width=2); motivo(W / 2, H * .16 + W * .34, W * .24); trim(H - 5)
        elif e == "capa":
            motivo(W / 2, H * .5, min(W, H) * .3); [motivo(W * (.12 + .19 * k), H * .87, W * .045) for k in range(5)]; d.rectangle([0, 0, 2, H], fill=M); d.rectangle([W - 3, 0, W, H], fill=M); trim(H - 5, 4)
        elif e == "saia": motivo(W * .5, H * .62, min(W * .3, H * .2)); d.rectangle([0, 0, 1, H], fill=M); d.rectangle([W - 2, 0, W, H], fill=M); trim(H - 5, 4)
        elif e == "manga": trim(H * .3, 2); motivo(W / 2, H * .55, W * .24); trim(H - 6)
        elif e == "calca": d.line([(W * .5, 0), (W * .5, H)], fill=E, width=1); dg.line([(W * .8, H * .1), (W * .8, H * .9)], fill=170, width=1); trim(H * .62, 1)
        elif e == "bota": trim(1, 3); [d.line([(W * .2, H * q), (W * .8, H * (q + .1))], fill=M, width=1) for q in (.4, .6, .8)]
        elif e == "couro": [d.line([(2, q), (W - 2, q)], fill=E) for q in (2, H - 3)]
        elif e == "pena":
            for k in range(0, H, 5): d.line([(W / 2, k), (0, k + W * .35)], fill=tuple(int(q * .8) for q in cor)); d.line([(W / 2, k), (W, k + W * .35)], fill=tuple(int(q * .8) for q in cor))
            d.line([(W / 2, 0), (W / 2, H)], fill=M, width=2); dg.rectangle([0, H - max(3, H // 7), W, H], fill=255)
        a = np.asarray(im, float); m = np.asarray(g, float)[..., None] / 255; h = np.asarray(g.filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255; B = np.array(br, float)
        a = a * (1 - m) + (B * .8 + 51) * m + B * h * .25 * (1 - m); al = np.where(m[..., 0] > .5, 10, al)
        return np.dstack([np.clip(a, 0, 255), al])
def _ch(a):
    H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; b = 2; k = 1 + np.clip((b - np.minimum(x, y)) / b, 0, 1) * .3 - np.clip((b - np.minimum(W - 1 - x, H - 1 - y)) / b, 0, 1) * .35; return a * k[..., None]
arte.chanfro_r = _ch

PIV = {"body": (0, 24, 0), "head": (0, 24, 0), "rightArm": (-5, 22, 0), "leftArm": (5, 22, 0), "rightLeg": (-1.9, 12, 0), "leftLeg": (1.9, 12, 0)}
class Roupa:
    def __init__(s, r): s.p = Pintor(r); s.o = {k: {**osso(k, v), "cubes": []} for k, v in PIV.items()}; s.an = {}
    def b(s, n, piv, pai, rot=None): s.o[n] = {**osso(n, piv, pai), "cubes": []}; s.o[n].update({"rotation": rot} if rot else {}); return s
    def c(s, o, e, c, t, rot=None, piv=None, frente=None, tras=None):
        w, h, l = t; uv = {}
        for f, (a, b_) in {"north": (w, h), "south": (w, h), "east": (l, h), "west": (l, h), "up": (w, l), "down": (w, l)}.items():
            if min(a, b_) < .05: continue
            es = frente if f == "north" and frente else tras if f == "south" and tras else (e if f not in ("up", "down") or e in ("metal", "brilho", "gema", "vazio", "couro", "pena") else "pano2" if e in ("bota", "calca") else "pano"); x, y, W, H = s.p.cel(es, a, b_); uv[f] = {"uv": [x, y], "uv_size": [W, H]}
        q = {"origin": [c[k] - t[k] / 2 for k in range(3)], "size": list(t), "uv": uv}
        if rot: q["rotation"] = list(rot); q["pivot"] = list(piv or c)
        s.o[o]["cubes"].append(q); return s
    # ---- peças
    def base(s, manga="manga", luva="couro"):
        s.c("body", "pano", (0, 18, 0), (9, 12.4, 5.1), frente="peito", tras="costas").c("body", "couro", (0, 12.8, 0), (9.4, 1.8, 5.5)).c("body", "metal", (0, 12.8, -2.8), (2.6, 2.4, .5)).c("body", "gema", (0, 12.8, -3.05), (1.2, 1.2, .3), (0, 0, 45))
        for k, a, l in ((-1, "rightArm", "rightLeg"), (1, "leftArm", "leftLeg")):
            s.c(a, manga, (k * 6, 18.6, 0), (5, 7.6, 5)).c(a, luva, (k * 6, 13.6, 0), (4.7, 4, 4.7)).c(a, "metal", (k * 6, 15.2, 0), (5.3, .9, 5.3)); s.c(l, "calca", (k * 2, 8.2, 0), (4.5, 8, 4.5)).c(l, "bota", (k * 2, 2.6, 0), (4.8, 5.4, 4.9)).c(l, "metal", (k * 2, 5.4, 0), (5.1, .9, 5.2)).c(l, "metal", (k * 2, .8, -2), (4.4, 1.7, 1.6))
        return s
    def saia(s, comp=9, abre=True, e="saia"):
        for k, sx in ((0, -1), (1, 1)):
            s.b(f"st{k}", (sx * 2.3, 12.4, 2.6), "body").c(f"st{k}", e, (sx * 2.35, 12.4 - comp / 2, 2.7), (4.6, comp, .3)); s.b(f"sl{k}", (sx * 4.5, 12.4, 0), "body").c(f"sl{k}", e, (sx * 4.6, 12.4 - comp / 2, 0), (.3, comp, 5))
            s.b(f"sf{k}", (sx * 3, 12.4, -2.6), "body").c(f"sf{k}", e, (sx * (3.3 if abre else 2.3), 12.4 - comp / 2, -2.7), (2.6 if abre else 4.6, comp, .3))
        return s
    def capa(s, larg=10, comps=(7, 7, 7), e="capa", z=3.0):
        y, pai = 23.4, "body"
        for i, h in enumerate(comps):
            n = f"capa{i}"; s.b(n, (0, y, z), pai).c(n, "pano" if i < 1 else ("pano2" if e != "capa" else "pano") if i < len(comps) - 1 else e, (0, y - h / 2, z), (larg + i * 1.1, h + .3, .35), tras=("capa" if i == 1 else None)); y -= h; pai = n
        for k in (-1, 1): s.c("body", "metal", (k * 4, 23.4, 1.4), (2.4, 1.6, 3.6))
        return s
    def ombreira(s, e="metal", n=3, esp=False):
        for k, a in ((-1, "rightArm"), (1, "leftArm")):
            for i in range(n): s.c(a, e if i % 2 == 0 else "acento", (k * (6.2 + i * .45), 24 - i * 1.7, 0), (5.6 - i * .2, 1.3, 6 - i * .3), (0, 0, k * (-14 - i * 8)))
            s.c(a, "gema", (k * 8.4, 23.4, 0), (1.3, 1.6, 1.6), (45, 0, 0))
            if esp:
                for z in (-1.6, 1.2): s.c(a, "metal", (k * 7.4, 26.6, z), (.9, 4.4, .9), (0, 0, k * -24))
        return s
    def gola(s, e="acento", h=2.6): return s.c("body", e, (0, 24.6, 2.6), (8.6, h + 1.4, .6), (-10, 0, 0)).c("body", e, (-4.2, 24.4, .4), (.6, h, 4.6), (0, 0, 9)).c("body", e, (4.2, 24.4, .4), (.6, h, 4.6), (0, 0, -9))
    def capuz(s, e="pano", ponta=True):
        s.b("capuz", (0, 24, 1), "head").c("capuz", e, (0, 33, .3), (9.8, 1, 9.6)).c("capuz", e, (0, 28.3, 4.9), (9.8, 9.6, 1)).c("capuz", e, (-4.9, 28.3, .3), (.9, 9.6, 9.6)).c("capuz", e, (4.9, 28.3, .3), (.9, 9.6, 9.6))
        s.c("capuz", "metal", (0, 32.9, -4.7), (10.4, .9, .7)).c("capuz", "metal", (-4.95, 28.4, -4.7), (.8, 9.4, .7)).c("capuz", "metal", (4.95, 28.4, -4.7), (.8, 9.4, .7)).c("capuz", e, (0, 34, 1.6), (7, 1.6, 6.4)).c("capuz", e, (0, 23.8, 3), (10.6, 1.6, 5))
        if ponta: s.b("ponta", (0, 33, 4), "capuz").c("ponta", e, (0, 32.4, 6), (5.6, 4.4, 4), (24, 0, 0)).c("ponta", e, (0, 30.6, 8.6), (3.2, 3.2, 4), (44, 0, 0)).c("ponta", "gema", (0, 28.8, 10.4), (1.2, 1.2, 1.2), (45, 0, 45))
        return s
    def bandana(s, e="acento", y=29.6, comp=5):
        s.c("head", e, (0, y, -4.35), (9, 2.2, .5)).c("head", e, (0, y, 4.35), (9, 2.2, .5)).c("head", e, (-4.35, y, 0), (.5, 2.2, 8.6)).c("head", e, (4.35, y, 0), (.5, 2.2, 8.6)).c("head", "metal", (0, y, -4.75), (4.2, 1.7, .4)).c("head", "gema", (0, y, -4.95), (1, 1, .3), (0, 0, 45)).c("head", e, (0, y, 4.9), (1.8, 1.8, 1.2))
        for k, sx in ((0, -1), (1, 1)):
            pai = "head"
            for i in range(4): n = f"fita{k}{i}"; s.b(n, (sx * .5, y - i * .1, 5 + i * comp * .8), pai).c(n, e, (sx * .7, y - i * .1, 5 + (i + .5) * comp * .8), (.35, 2 - i * .2, comp * .82)); pai = n
        return s
    def touca(s, e="pano2"):
        s.c("head", e, (0, 31.6, 0), (9.2, 2.6, 9.2)).c("head", "metal", (0, 30.2, 0), (9.6, 1.1, 9.6)).c("head", "acento", (0, 33.6, .4), (8, 1.8, 8)); s.b("ponta", (0, 34, 2), "head").c("ponta", e, (0, 34.6, 3.2), (5.6, 2.4, 6), (-14, 0, 0)).c("ponta", e, (0, 33.6, 7), (3.6, 2.6, 4.4), (22, 0, 0)).c("ponta", "gema", (0, 31.6, 9.6), (2, 2, 2), (45, 0, 45)); return s
    def coroa(s, n=8, h=3.2):
        for i in range(n): a = i * 360 / n; s.c("head", "metal", (0, 33 + h * .25, -4.7), (3.8, 1.4, .6), (0, a, 0), (0, 33, 0)).c("head", "metal", (0, 34.4 + (h * .3 if i % 2 == 0 else 0), -4.8), (1, h * (1 if i % 2 == 0 else .6), .5), (0, a, 0), (0, 33, 0)); i % 2 == 0 and s.c("head", "gema", (0, 33.4, -5.1), (.9, .9, .3), (0, a, 0), (0, 33, 0))
        return s
    def halo(s, R=6.4, y=37, e="brilho", n=12):
        s.b("halo", (0, y, 0), "head"); [s.c("halo", e, (0, y, -R), (R * .56, .7, .7), (0, i * 360 / n, 0), (0, y, 0)) for i in range(n)]; [s.c("halo", "metal", (0, y, -R - 1), (.7, .5, 2), (0, i * 90, 0), (0, y, 0)) for i in range(4)]; return s
    def asas(s, e="pena", n=5, comp=15, y=21, fogo=False):
        for k, sx in ((0, -1), (1, 1)):
            s.b(f"asa{k}", (sx * 1.6, y, 3), "body", [0, sx * -28, 0]).c(f"asa{k}", "metal", (sx * 4.6, y + .6, 3.2), (6.4, 1.6, 1), (0, 0, sx * -20))
            for i in range(n): p = f"pen{k}{i}"; b_ = (sx * (3 + i * 1.75), y + i * .75, 3.2); s.b(p, b_, f"asa{k}", [0, 0, sx * (12 + i * 17)]); L = comp * (.62 + .1 * i); s.c(p, e, (b_[0], b_[1] - L / 2, b_[2] + i * .12), (2.8, L, .4)); fogo and s.c(p, "brilho", (b_[0], b_[1] - L - .8, b_[2] + i * .12), (1.5, 2.6, .5), (0, 0, 0))
        return s
    def visor(s, e="brilho"): return s.c("head", e, (0, 28.4, -4.4), (8.4, 1.7, .5)).c("head", "metal", (0, 29.7, -4.4), (9, .8, .8)).c("head", "metal", (-4.5, 28.6, -1), (.7, 3, 4)).c("head", "metal", (4.5, 28.6, -1), (.7, 3, 4)).c("head", e, (-4.95, 28.6, -1), (.3, 1.2, 2)).c("head", e, (4.95, 28.6, -1), (.3, 1.2, 2))
    def orbita(s, n=4, R=11, y=21, e="gema", mod=None):
        s.b("orbita", (0, y, 0), "body")
        for i in range(n):
            a = i * 360 / n; pv = (0, y, 0)
            if mod == "arma": s.c("orbita", "metal", (0, y, -R), (2, 2, 4), (0, a, 0), pv).c("orbita", "metal", (0, y + .2, -R - 3), (.9, .9, 3), (0, a, 0), pv).c("orbita", "brilho", (0, y + .2, -R - 4.6), (1.1, 1.1, .4), (0, a, 0), pv).c("orbita", "acento", (0, y - 1.5, -R + .8), (1, 1.6, 1.2), (0, a, 0), pv)
            else: s.c("orbita", e, (0, y, -R), (1.6, 2.6, 1.6), (0, a, 0), pv)
        return s

def faz(i):
    s = Roupa(ROUPAS[i]).base(); n = ROUPAS[i][0]
    if n == "preta": s.saia(11).bandana("acento", comp=6).gola("pano").ombreira("couro", 2).c("body", "acento", (0, 18, 0), (1.6, 14.5, 5.5), (0, 0, 38)).capa(9, (6, 6, 7), "capa")
    elif n == "vermelha": s.capuz("pano").capa(10.4, (7, 7, 7)).saia(8).ombreira("metal", 2).c("body", "gema", (0, 22, -2.9), (1.8, 1.8, .6), (0, 0, 45))
    elif n == "azul":
        s.visor().ombreira("metal", 3).c("body", "metal", (0, 20.4, -2.8), (7.6, 5, .8)).c("body", "brilho", (0, 20.4, -3.3), (2.6, 2.6, .4), (0, 0, 45)).c("body", "metal", (0, 19, 3.8), (6.4, 8, 2.4)).c("body", "brilho", (0, 19, 5.1), (1.6, 6, .4)).saia(5, True, "metal")
        for k, sx in ((0, -1), (1, 1)): s.b(f"asa{k}", (sx * 2.4, 21, 5), "body", [0, sx * -20, 0]).c(f"asa{k}", "metal", (sx * 6, 23, 5.6), (8, 1.8, .8), (0, 0, sx * 28)).c(f"asa{k}", "brilho", (sx * 6.6, 21.6, 5.6), (7, .7, .5), (0, 0, sx * 28)).c(f"asa{k}", "metal", (sx * 5.2, 17.8, 5.6), (6, 1.4, .7), (0, 0, sx * -20)).c(f"asa{k}", "brilho", (sx * 5.6, 16.8, 5.6), (5, .5, .4), (0, 0, sx * -20))
        for k, a in ((-1, "rightArm"), (1, "leftArm")): s.c(a, "brilho", (k * 8.55, 18, 0), (.3, 5, 1)).c(a, "metal", (k * 6, 13.8, -2.6), (3.6, 4, .7))
    elif n == "branca": s.halo().asas("pena", 6, 17).saia(11, False).capa(8, (6, 6), "capa", 2.8).ombreira("metal", 2).gola("pano").c("body", "gema", (0, 21.4, -2.9), (1.6, 2.6, .6))
    elif n == "roxa":
        s.capuz("pano2").capa(11, (7, 7, 8)).saia(10).ombreira("metal", 3, True).c("head", "brilho", (-2, 28.4, -4.3), (2, .8, .3), (0, 0, -12)).c("head", "brilho", (2, 28.4, -4.3), (2, .8, .3), (0, 0, 12)).c("head", "vazio", (0, 28, -4.15), (8.3, 7, .1))
        for k in (-1, 1): s.c("capuz", "metal", (k * 5.2, 34.4, -1.6), (1.5, 4.4, 1.5), (-18, 0, k * -26)).c("capuz", "metal", (k * 6.6, 37.6, -2.8), (1, 3.4, 1), (-34, 0, k * -8)).c("capuz", "brilho", (k * 6.7, 39.2, -3.9), (.6, 1.2, .6), (-34, 0, 0))
    elif n == "verde":
        s.capuz("pano", False).capa(10, (6, 7, 7)).saia(8).c("body", "couro", (0, 18, 0), (1.5, 14.5, 5.6), (0, 0, -38)).ombreira("acento", 3).orbita(5, 10, 14, "gema"); s.c("body", "couro", (3, 20, 4.6), (2.8, 9, 2.8), (0, 0, -18)); [s.c("body", "acento", (4.6 + k * .7, 26, 4.2 + (k % 2)), (.5, 4, .5), (0, 0, -18)) for k in range(3)]
        for k in (-1, 1): s.c("capuz", "acento", (k * 5.4, 31, 1), (.4, 2.4, 4.6), (20, 0, k * -20)).c("capuz", "gema", (k * 5.5, 29.6, -3), (.5, 1.2, 1.2), (45, 0, 0))
    elif n == "dourada":
        s.coroa(8, 4).ombreira("metal", 4).capa(11, (7, 7, 8)).saia(8, False, "metal").c("body", "metal", (0, 20.6, -2.8), (8, 5.6, .9)).c("body", "gema", (0, 20.6, -3.4), (2.4, 2.4, .6), (0, 0, 45)); s.b("halo", (0, 25, 6), "body")
        [s.c("halo", "metal", (0, 25 + 8, 6), (1.3, 4.4 if k % 2 else 7, .6), (0, 0, k * 22.5), (0, 25, 6)) for k in range(16)]; [s.c("halo", "brilho", (0, 25 + 6, 6), (2.6, .8, .7), (0, 0, k * 22.5), (0, 25, 6)) for k in range(16)]
    elif n == "lunar": s.touca("pano2").capa(10, (6, 6, 6)).saia(9).gola("acento", 1.6).orbita(3, 11, 25, "gema").ombreira("metal", 2).c("body", "acento", (0, 23.6, 0), (9.6, 2.6, 6.2)); s.b("cach0", (-2, 23, -3), "body").c("cach0", "acento", (-2.2, 20.4, -3.2), (2.4, 5.6, .6)); s.b("cach1", (-2, 17.6, -3.2), "cach0").c("cach1", "acento", (-2.2, 15.4, -3.2), (2.2, 4.8, .5))
    elif n == "fenix": s.asas("pena", 6, 15, fogo=True).bandana("metal", 30, 4).saia(10, True, "pena").ombreira("metal", 3).gola("acento").c("body", "gema", (0, 21, -2.9), (2, 2, .6), (0, 0, 45)); [s.c("head", "pena", (0, 34 + k * .8, -2 + k * 2.4), (1.2, 4.6, 2), (-28 - k * 14, 0, 0)) for k in range(4)]
    else: s.capuz("pano").coroa(10, 3.4).capa(12, (7, 8, 8)).saia(10).ombreira("metal", 4, True).orbita(6, 14, 24, mod="arma").gola("acento", 3).c("body", "gema", (0, 21, -2.9), (2.6, 2.6, .7), (0, 0, 45)).c("body", "metal", (0, 21, -2.7), (3.6, 3.6, .5), (0, 0, 45))
    return s

def anim():
    B, m, f = {}, "v.rm", "v.fr"                                           # rm = quanto está correndo/voando, fr = 1 em pé, 0 deitado no travesseiro
    for i in range(3): B[f"capa{i}"] = {"rotation": [f"(({(7, 3, 2)[i]}+{m}*{(38, 11, 9)[i]}-v.rv*{(26, 12, 10)[i]})+math.sin(q.life_time*(110+{m}*230)-{i * 62})*({1.8 + i * 1.6}+{m}*{4 + i * 3}))*{f}", f"math.sin(q.life_time*73-{i * 50})*{1.2 + i}*{f}", f"math.sin(q.life_time*58-{i * 45})*{1 + i * .8}*{f}"]}
    for k, sx in ((0, -1), (1, 1)):
        B[f"st{k}"] = {"rotation": [f"(5+{m}*34-v.rv*22+math.sin(q.life_time*(130+{m}*240)+{k * 70})*(2+{m}*7))*{f}", 0, f"{sx * 2}*{f}"]}; B[f"sf{k}"] = {"rotation": [f"(-5+{m}*9+v.rv*16-math.abs(math.cos(q.modified_distance_moved*38.17))*{m}*30+math.sin(q.life_time*124+{k * 90})*2)*{f}", 0, f"{sx * 3}*{f}"]}
        B[f"sl{k}"] = {"rotation": [f"{m}*22*{f}", 0, f"({sx}*(6+{m}*8-v.rv*20)+math.sin(q.life_time*(118+{m}*200)+{k * 120})*(2+{m}*4))*{f}"]}
        for i in range(4): B[f"fita{k}{i}"] = {"rotation": [f"{(-52, -9, -5, -3)[i]}*(1-{m}*0.75)-v.rv*9+math.sin(q.life_time*(150+{m}*330)-{i * 58}+{k * 75})*({4 + i * 2}+{m}*9)", f"{sx * (9, 2, 1, 1)[i]}+math.sin(q.life_time*(105+{m}*200)-{i * 50}+{k * 60})*{5 + i * 2}", 0]}
        B[f"asa{k}"] = {"rotation": [0, f"{sx}*(8+math.sin(q.life_time*(82+{m}*330))*(9+{m}*16)-{m}*14)*(0.3+0.7*{f})", f"{sx}*(math.sin(q.life_time*(82+{m}*330)+40)*(5+{m}*13)+v.rv*14)"]}
        for i in range(6): B[f"pen{k}{i}"] = {"rotation": [0, 0, f"{sx}*(math.sin(q.life_time*(82+{m}*330)-{i * 22})*{2 + i * .9}+{m}*{i * 2.5})"]}
    B["capuz"] = {"rotation": [f"math.sin(q.life_time*92)*0.7-{m}*2", 0, 0]}; B["ponta"] = {"rotation": [f"math.sin(q.life_time*(105+{m}*190))*(4+{m}*7)-{m}*18-v.rv*16", f"math.sin(q.life_time*78)*5", 0]}
    B["halo"] = {"position": [0, "math.sin(q.life_time*100)*0.5", 0], "rotation": ["v.ro?0:math.sin(q.life_time*70)*4", "v.ro?0:q.life_time*46", "v.ro?q.life_time*32:0"]}
    B["orbita"] = {"position": [0, "math.sin(q.life_time*88)*1.3", 0], "rotation": ["math.sin(q.life_time*47)*7", "q.life_time*62", "math.cos(q.life_time*53)*7"]}
    for i in range(2): B[f"cach{i}"] = {"rotation": [f"(-4-{m}*{(26, 12)[i]}+math.sin(q.life_time*(112+{m}*200)-{i * 60})*({3 + i * 2}+{m}*5))", "0", f"math.sin(q.life_time*80-{i * 50})*4"]}
    return {"loop": True, "bones": B}

def tudo():
    tot = 0
    for i, r in enumerate(ROUPAS):
        s = faz(i); os_ = [o if o["cubes"] else {k: v for k, v in o.items() if k != "cubes"} for o in s.o.values()]; n = r[0]; q = sum(len(o.get("cubes", [])) for o in os_); tot += q
        grava(RP + f"/models/entity/{NS}/roupa_{n}.geo.json", geo(f"geometry.{NS}.roupa_{n}", os_, T, T, (5, 4, (0, 1.4, 0))), True); img(RP + f"/textures/entity/{NS}/roupa_{n}.png", Image.fromarray(s.p.A, "RGBA"))
        grava(RP + f"/attachables/{NS}_roupa_{n}.attachable.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{NS}:roupa_{n}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"},
            "textures": {"default": f"textures/entity/{NS}/roupa_{n}", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{NS}.roupa_{n}"}, "animations": {"pano": f"animation.{NS}.pano"},
            "scripts": {"parent_setup": "variable.chest_layer_visible = 0.0;", "initialize": ["v.rm=0;", "v.rv=0;", "v.fr=1;", f"v.ro={int(n == 'dourada')};"], "pre_animation": ["v.rk=math.min(1,q.delta_time*7);", "v.rm=v.rm+(math.clamp(q.modified_move_speed,0,1.2)-v.rm)*v.rk;",
                "v.rv=v.rv+(math.clamp(q.vertical_speed*0.09,-1.6,1)-v.rv)*v.rk;", "v.fr=v.fr+((q.is_riding?0.12:1)-v.fr)*v.rk;"], "animate": ["pano"]}, "render_controllers": [f"controller.render.{NS}.padrao"]}}})
    print("roupas:", tot, "cubos no total"); grava(RP + f"/animations/{NS}_roupas.animation.json", {"format_version": "1.8.0", "animations": {f"animation.{NS}.pano": anim()}}, True)
