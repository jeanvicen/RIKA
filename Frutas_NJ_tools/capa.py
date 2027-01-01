"""Capa larga, capa quadrada e ícone: renders dos modelos do próprio mod, compostos aqui. Precisa de THREE_DIR (three + molangjs)."""
import json, math, os, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import mundo as M
R = Path(__file__).resolve().parent.parent; T = Path(sys.argv[1]); A = "textures/frutasnj/atlas.png"; T.mkdir(parents=True, exist_ok=True)
def it(g, t=A, an="mundo", p="models/entity/", **k): return {"geo": f"{p}{g}.geo.json", "geoId": f"geometry.frutasnj.{g}", "tex": t, "emis": True, "t": 1.3, "q": {"query.modified_move_speed": 0}, **({"anims": [[f"animations/{an}.animation.json", f"animation.frutasnj.v.{g}"]]} if an else {}), **k}
def cena(n, cam, olha, itens, w=700, h=700, fov=40, amb=2.1): return {"arq": str(T/f"{n}.png"), "w": w, "h": h, "cam": cam, "olha": olha, "itens": itens, "fundo": None, "fov": fov, "amb": amb}
g = M.novo("boneco")  # gente de pele e calça, só para a foto
for o, t in (("cabeca", "pele"), ("tronco", "pele"), ("bracoD", "pele"), ("bracoE", "pele"), ("pernaD", "pano_azul"), ("pernaE", "pano_azul")): M.cobre(g, o, t, 0)
[g.cubo("head", "pano_branco", (k * 2, 28.3, -4.05), (1.8, 1, .2)) for k in (1, -1)]; [g.cubo("head", "preto", (k * 1.7, 28.3, -4.15), (.9, 1, .2)) for k in (1, -1)]; [g.cubo("head", "barba", (k * 2, 29.6, -4.1), (2.2, .6, .3)) for k in (1, -1)]; g.cubo("head", "preto", (0, 25.8, -4.1), (2.6, .5, .2)).cubo("head", "barba", (0, 31.4, .4), (8.5, 2, 8.6)); g.salva(); BON = R/"Frutas_NJ_RP/models/entity/boneco.geo.json"
C = [cena("navio", [-11, 4.2, -11], [0, 4.2, 0], [it("navio")], 1000, 1000), cena("dragao", [-9, 1.5, -11], [0, 1.6, 2.6], [it("uo_completa", an="formas")], 1300, 1000, 42, 1.5)]
for n, f, x in (("gear5", "gomu_gear5", 1), ("mera", "mera_desperto", -1), ("goro", "goro_desperto", 1), ("gura", "gura_desperto", -1)): C.append(cena(n, [-1.5 * x, 1.1, -3.1], [0, 1.25, 0], [it("boneco", an=None), it(f, an="formas")]))
for i, f in M.FRUTAS.items(): C.append(cena("f_" + i, [-.9, 1., -1.3], [0, .5, 0], [it("fruta_" + f["forma"], f"textures/frutasnj/bloco/fruta_{i}.png", None, "models/blocks/")], 300, 300))
(T/"cenas.json").write_text(json.dumps({"raiz": str(R/"Frutas_NJ_RP"), "cenas": C}))
if "--so-montar" not in sys.argv: subprocess.run(["node", str(R/"Sete_Pecados_NJ_tools/visor.js"), str(T/"cenas.json")], check=True)
BON.unlink(missing_ok=True)
def px(n, h):
    m = Image.open(T/f"{n}.png").convert("RGBA"); m = m.crop(m.getbbox()); return m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
def brilho(tam, x, y, r, cor, f=1.):
    m = Image.new("L", tam, 0); ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=round(255 * f)); m = m.filter(ImageFilter.GaussianBlur(r * .55)); return Image.composite(Image.new("RGB", tam, cor), Image.new("RGB", tam), m)
def fundo(w, h, hz, sx):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); rnd = random.Random(7); q = 8
    ceu = [(0, (28, 22, 66)), (.45, (132, 46, 92)), (.8, (240, 112, 62)), (1, (255, 196, 104))]
    def cor(t):
        for (a, c), (b, e) in zip(ceu, ceu[1:]):
            if t <= b: k = (t - a) / (b - a); return tuple(round(c[i] + (e[i] - c[i]) * k) for i in range(3))
        return ceu[-1][1]
    for y in range(0, hz, q): d.rectangle((0, y, w, y + q), fill=cor(y / hz))
    for k in range(46):  # nuvens em blocos
        x, y = rnd.randrange(-60, w), rnd.randrange(20, hz - 40) // q * q; c = tuple(min(255, v + 34) for v in cor(y / hz)); l = rnd.randrange(6, 26) * q; d.rectangle((x // q * q, y, x // q * q + l, y + q), fill=c); d.rectangle((x // q * q + 3 * q, y - q, x // q * q + l - 2 * q, y), fill=c)
    im = ImageChops.screen(im, brilho((w, h), sx, hz - 40, 240, (255, 150, 70), .9)); d = ImageDraw.Draw(im); r = 112
    for y in range(-r, r, q): l = int(math.sqrt(max(0, r * r - y * y)) // q * q); d.rectangle((sx - l, hz - 46 + y, sx + l, hz - 46 + y + q), fill=(255, 236, 170))
    for y in range(hz, h, q):
        k = (y - hz) / (h - hz); b = (round(190 * (1 - k) ** 2 + 16), round(84 * (1 - k) ** 2 + 44), round(70 + 20 * (1 - k))); d.rectangle((0, y, w, y + q), fill=b)
        for _ in range(int(9 + 16 * k)): x = rnd.randrange(0, w) // q * q; d.rectangle((x, y, x + rnd.randrange(2, 9) * q, y + q // 2), fill=tuple(min(255, v + rnd.randrange(10, 42)) for v in b))
        l = int((60 + 150 * k) * rnd.uniform(.4, 1)); d.rectangle((sx - l, y, sx + l, y + q // 2), fill=(255, 190, 110))
    return im
def cola(im, s, cx, base, luz=None, r=16, f=.8):
    x, y = round(cx - s.width / 2), round(base - s.height)
    if luz: g = Image.new("L", im.size); g.paste(s.getchannel("A"), (x, y)); g = g.filter(ImageFilter.GaussianBlur(r)).point(lambda v: round(v * f)); im.paste(ImageChops.screen(im, Image.composite(Image.new("RGB", im.size, luz), Image.new("RGB", im.size), g)))
    im.paste(s, (x, y), s)
def tinta(s, cor, k): a = s.getchannel("A"); b = Image.blend(s.convert("RGB"), Image.new("RGB", s.size, cor), k); b.putalpha(a); return b
def vinheta(im):
    w, h = im.size; v = Image.new("L", (w, h), 90); ImageDraw.Draw(v).ellipse((-w * .12, -h * .2, w * 1.12, h * 1.15), fill=255); return ImageChops.multiply(im, Image.merge("RGB", [v.filter(ImageFilter.GaussianBlur(120))] * 3))
LUZ = {"gomu": (255, 240, 220), "mera": (255, 130, 40), "hie": (140, 220, 255), "goro": (255, 230, 90), "pika": (255, 245, 150), "yami": (140, 70, 220), "gura": (190, 225, 255), "ope": (90, 170, 255), "magu": (255, 80, 30), "uo": (70, 160, 220), "hana": (255, 150, 210), "suna": (230, 190, 120)}
def capa(w, h, larga):
    hz = round(h * .62); im = fundo(w, h, hz, round(w * .5)); cola(im, tinta(px("dragao", round(h * (.62 if larga else .5))), (110, 40, 90), .28), w * (.53 if larga else .52), h * (.5 if larga else .43), (90, 160, 255), 26, .6)
    nv = px("navio", round(h * .7)); cola(im, nv, w * .5, h * .83, (255, 190, 110), 18, .45); d = ImageDraw.Draw(im); rnd = random.Random(3)
    for k in range(90): x = w * .5 + rnd.gauss(0, nv.width * .3); y = h * .815 + rnd.randrange(-4, 14); d.rectangle((x, y, x + rnd.randrange(8, 34), y + 5), fill=rnd.choice([(240, 226, 214), (214, 190, 186), (150, 110, 120)]))
    lado = [("gear5", .075, .9, .56, (255, 250, 230)), ("mera", .915, .9, .56, (255, 140, 50)), *([("goro", .215, .8, .37, (255, 235, 110)), ("gura", .785, .8, .37, (200, 230, 255))] if larga else [])]
    for n, x, b, a, l in sorted(lado, key=lambda z: z[2]): cola(im, px(n, round(h * a * (1 if larga else .78))), w * x if larga else w * (.17 if x < .5 else .83), h * b, l, 20, .75)
    ids = list(M.FRUTAS)
    for k, i in enumerate(ids if larga else ids[::2] + ids[1::2]):
        n = len(ids); 
        if larga: x, b, a = w * (.045 + .91 * k / (n - 1)), h * (.975 - .035 * (k % 2)), .13
        else: lin = k // 6; x, b, a = w * (.1 + .8 * (k % 6) / 5), h * (.865 + .115 * lin), .115
        cola(im, px("f_" + i, round(h * a)), x, b, LUZ[i], 12, .95)
    return vinheta(im)
L = capa(1200, 640, True); L.save(R/"images/mods/frutasdodiabo.webp", quality=86); Q = capa(1024, 1024, False).resize((512, 512), Image.LANCZOS); Q.save(R/"images/mods/frutasdodiabo-q.webp", quality=88)
ic = fundo(256, 256, 170, 128); cola(ic, px("f_mera", 196), 128, 232, (255, 130, 40), 20, 1); d = ImageDraw.Draw(ic); [d.rectangle((k, k, 255 - k, 255 - k), outline=c) for k, c in ((0, "#2a1420"), (1, "#2a1420"), (2, "#ffc861"), (3, "#ffc861"), (4, "#ffc861"), (5, "#2a1420"))]
[ic.save(R/p/"pack_icon.png") for p in ("Frutas_NJ_BP", "Frutas_NJ_RP")]
