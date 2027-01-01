"""Capa do site, versão quadrada e ícone do pacote: cena montada com os modelos de verdade do mod. Mesmas variáveis do gerar.py."""
import tempfile
from gerar import *
from PIL import ImageFilter, ImageChops, ImageEnhance
W, H = 2400, 1142
def brilho(im, r, k=1.): a = im.split()[3]; l = ImageChops.multiply(im.convert("L"), a).point(lambda v: max(0, v - 95) * 2); g = Image.new("RGBA", im.size, (170, 84, 255, 0)); g.putalpha(l.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k)))); return g
def atores():
    q = dict(life_time=.6, modified_move_speed=0, property=1); L = [("vharun", "vida", .9, [28, 4], 1), ("bastiao", "vida", .6, [-16, 3], 0), ("quelix", "vida", .5, [30, 3], 0), ("ominar", "vida", .8, [-24, 3], 0), ("vesper", "vida", .7, [-20, 3], 0)] + [(m, "vida", .3 + i * .17, [(-22 + i * 9) % 40 - 20, 4], 0) for i, m in enumerate(("zombie", "skeleton", "wither_skeleton", "enderman", "iron_golem", "ravager", "warden", "wolf", "spider", "soldado"))]; it = []
    for m, a, t, ang, ar in L: _, gid, esc, r = arte(m); an = json.load(open(f"{RP}/animations/sombras/{m}.animation.json"))["animations"]; it.append(dict(geo=r["geo"], tex=f"{RP}/{TX}/sombras/{m}.png", esconde=r["esconde"], anims=[[an[f"animation.{NS}.{m}.{a}"], t]], q={**q, "is_on_ground": 0 if ar else 1}, ang=ang, amb=1.5))
    A_ = cena.anims()
    for n, ang in (("fx_circulo", [20, 14]), ("coroa", [20, 10])): _, g = cena.PECAS[n](); it.append(dict(geo=g, tex=f"{RP}/{TX}/pecas/{n}.png", anims=[[A_[cena.A(n)], 1.2]], q=dict(life_time=1.2, prop=99), ang=ang, amb=1.5)); L.append((n,))
    f = tempfile.mktemp(".png"); o = {}; px = 900
    for k in range(0, len(it), 6):
        im = foto(it[k:k + 6], 3, px, f, .8)
        for i in range(len(it[k:k + 6])): c = im.crop((i % 3 * px, i // 3 * px, i % 3 * px + px, i // 3 * px + px)); o[L[k + i][0]] = c.crop(c.getbbox())
    os.remove(f); return o
def ceu(w, h, cx, cy, r, sd=3):
    y, x = np.mgrid[0:h, 0:w].astype(float); d = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); t = y / h; c = np.array((9, 5, 20.)) * (1 - t)[..., None] + np.array((58, 24, 98.)) * t[..., None]; n = np.asarray(Image.fromarray((ruido(160, 320, sd, 5, 3) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    luz = np.exp(-np.maximum(d - r, 0) / (r * .5)); c += luz[..., None] * np.array((150, 70, 240.)) * (.5 + n[..., None] * .7); raio = np.clip(np.sin(a * 9 + np.sin(a * 5) * 2) * .5 + np.sin(a * 23) * .3, 0, 1) * np.exp(-np.maximum(d - r, 0) / (r * .95)) * (d > r); c += raio[..., None] * np.array((120, 60, 190.)); nu = np.clip((n - .48) * 3.2, 0, 1) * np.clip((d - r * 1.05) / r, 0, 1); c = c * (1 - .62 * nu[..., None]) + np.array((20, 9, 38.)) * .62 * nu[..., None]
    g = np.random.default_rng(sd); e = (g.random((h, w)) > .9994) & (t < .6) & (d > r * 1.3); c[e] = (225, 200, 255); aro = np.exp(-((d - r) / (r * .035)) ** 2); c += aro[..., None] * np.array((250, 225, 255.)) * (.55 + .45 * np.cos(a + .9))[..., None]; c[d < r * .985] = (4, 2, 9); return Image.fromarray(np.clip(c, 0, 255).astype("uint8")).convert("RGBA")
def poe(f, s, x, pe, alt, escuro=0, aura=14, espelha=False):
    """põe o ator com os pés em y=pe e altura alt"""
    k = alt / s.height; i = s.resize((max(1, int(s.width * k)), int(alt)), Image.LANCZOS); i = i.transpose(Image.FLIP_LEFT_RIGHT) if espelha else i; m = aura * 3; c = Image.new("RGBA", (i.width + 2 * m, i.height + 2 * m)); c.paste(i, (m, m))
    if escuro: rgb = ImageEnhance.Brightness(c.convert("RGB")).enhance(1 - escuro); z = np.asarray(c.convert("RGB")).max(2); mk = Image.fromarray(np.uint8(np.clip((z.astype(float) - 130) * 4, 0, 255))); rgb.paste(c.convert("RGB"), (0, 0), mk); rgb.putalpha(c.split()[3]); c = rgb
    halo = Image.new("RGBA", c.size, (120, 48, 220, 0)); halo.putalpha(c.split()[3].filter(ImageFilter.GaussianBlur(aura)).point(lambda v: int(v * .55))); p = (int(x - c.width / 2), int(pe - alt - m)); f.alpha_composite(halo, dest=(max(0, p[0]), max(0, p[1])), source=(max(0, -p[0]), max(0, -p[1]))); f.alpha_composite(c, dest=(max(0, p[0]), max(0, p[1])), source=(max(0, -p[0]), max(0, -p[1]))); b = brilho(c, aura, 1.3); f.alpha_composite(b, dest=(max(0, p[0]), max(0, p[1])), source=(max(0, -p[0]), max(0, -p[1])))
def nevoa(f, y0, h, al, sd, cor=(74, 30, 130)):
    n = np.asarray(Image.fromarray((ruido(60, 240, sd, 4, 3) * 255).astype("uint8")).resize((f.width, h), Image.BICUBIC), float) / 255; v = np.sin(np.linspace(0, PI, h))[:, None]; a = np.clip((n - .3) * 2, 0, 1) * v * al; i = np.dstack([np.broadcast_to(np.array(cor, float), (h, f.width, 3)), a]); f.alpha_composite(Image.fromarray(i.astype("uint8"), "RGBA"), (0, int(y0)))
def brasas(f, n, sd):
    g = np.random.default_rng(sd); c = Image.new("RGBA", f.size); d = ImageDraw.Draw(c)
    for _ in range(n): x, y, r = g.random() * f.width, f.height * (1 - g.random() ** 1.6 * .9), g.uniform(1.5, 5) * f.height / 1142; d.rectangle([x - r, y - r, x + r, y + r], fill=(214, 150, 255, int(g.uniform(110, 255))))
    f.alpha_composite(c.filter(ImageFilter.GaussianBlur(7))); f.alpha_composite(c)
def cena_(a, w, h, larga):
    cx, u = w / 2, h / 1142; f = ceu(w, h, cx, h * (.36 if larga else .34), h * (.25 if larga else .24)); g = np.random.default_rng(8); ch = h * .72; d = ImageDraw.Draw(f)
    for i in range(46): x = g.random() * w; q = g.uniform(20, 70) * u; A = g.uniform(30, 250) * u * (.25 + abs(x - cx) / w * 1.7); d.polygon([(x - q, ch + 20), (x - q * .8, ch - A), (x + q * .2, ch - A * g.uniform(.8, 1.2)), (x + q, ch + 20)], fill=(13, 7, 27, 255))
    gr = np.linspace(0, 1, h - int(ch))[:, None, None]; f.paste(Image.fromarray(np.uint8(np.broadcast_to(np.array((34, 15, 62.)) * (1 - gr) + np.array((6, 3, 12.)) * gr, (h - int(ch), w, 3)))), (0, int(ch))); nevoa(f, ch - 130 * u, int(260 * u), 190, 4)
    k = a["fx_circulo"]; k = k.resize((int(w * (.74 if larga else 1.1)), int(h * .34)), Image.LANCZOS); f.alpha_composite(brilho(k, 16, 1.2).resize(k.size), (int(cx - k.width / 2), int(h * .67))) if k.width <= w else None; f.alpha_composite(k.crop((max(0, (k.width - w) // 2), 0, min(k.width, (k.width + w) // 2), k.height)), (max(0, int(cx - k.width / 2)), int(h * .66)))
    T = {"zombie": 1, "skeleton": 1, "wither_skeleton": 1.2, "enderman": 1.45, "iron_golem": 1.4, "ravager": 1.15, "warden": 1.45, "wolf": .5, "spider": .45, "soldado": 1.08}
    for fila, (n, pe, alt, esc) in enumerate(((19, .735, 92, .8), (15, .765, 125, .66), (12, .805, 165, .5))):
        ms = list(T); g.shuffle(ms)
        for i in range(n):
            x = (i + .5 + (fila % 2) * .3) / n * w
            if abs(x - cx) < w * .05 * fila: continue
            m = ms[i % len(ms)]; poe(f, a[m], x, pe * h + g.uniform(-4, 4) * u, alt * T[m] * u, esc, 6, i % 2 == 0)
        nevoa(f, pe * h - 60 * u, int(130 * u), 120, 10 + fila)
    if larga: poe(f, a["vharun"], w * .2, h * .5, 470 * u, .1, 16); poe(f, a["bastiao"], w * .8, h * .93, 500 * u, .05, 16); poe(f, a["quelix"], w * .33, h * .95, 330 * u, 0, 16); poe(f, a["ominar"], w * .655, h * .93, 400 * u, 0, 16)
    else: poe(f, a["vharun"], w * .25, h * .42, 300 * u, .1, 14); poe(f, a["bastiao"], w * .84, h * .93, 400 * u, .05, 14); poe(f, a["quelix"], w * .17, h * .95, 270 * u, 0, 14)
    poe(f, a["vesper"], cx, h * .97, 560 * u, 0, 18); nevoa(f, h * .9, int(h * .14), 150, 21); brasas(f, 130 if larga else 80, 5); return f.convert("RGB")
if __name__ == "__main__":
    a = atores(); M = os.path.dirname(BP) + "/images/mods/monarcasombras"; cena_(a, W, H, True).resize((1200, 571), Image.LANCZOS).save(M + ".webp", quality=86, method=6); q = cena_(a, 1142, 1142, False); q.resize((512, 512), Image.LANCZOS).save(M + "-q.webp", quality=86, method=6)
    c = a["coroa"]; f = ceu(512, 512, 256, 226, 128, 6); poe(f, c, 256, 410, 250, 0, 16); f = f.resize((256, 256), Image.LANCZOS).convert("RGB")
    for r in (BP, RP): f.save(r + "/pack_icon.png", optimize=True)
