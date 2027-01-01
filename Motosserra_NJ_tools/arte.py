import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
T, R = sys.argv[1:]; G = np.random.default_rng(11); L, A = 1200, 675; K = 2; W, H = L * K, A * K
y, x = np.mgrid[:H, :W].astype("float32"); t = (y / H)[..., None]; cs = [(0, (9, 30, 40)), (.45, (24, 78, 84)), (.7, (196, 104, 40)), (.82, (255, 176, 74)), (1, (60, 34, 20))]
ceu = np.stack([np.interp(t[..., 0], [a for a, _ in cs], [c[i] for _, c in cs]) for i in range(3)], -1); sx, sy = W * .5, H * .66; d = np.hypot(x - sx, (y - sy) * 1.1); ceu += (np.exp(-(d / (H * .34)) ** 2)[..., None] * np.array([150, 100, 40])); im = Image.fromarray(ceu.clip(0, 255).astype("uint8")).convert("RGBA")
dr = ImageDraw.Draw(im); dr.ellipse([sx - 250, sy - 250, sx + 250, sy + 250], fill=(255, 214, 128, 255))
def mata(cor, base, alt, n, larg, sem):
    g = np.random.default_rng(sem); c = Image.new("RGBA", (W, H)); q = ImageDraw.Draw(c)
    for i in range(n):
        cx = int(i * W / n + g.integers(-40, 40)); 
        if abs(cx - W / 2) < W * .13 and sem > 1: continue
        h = int(alt * g.uniform(.7, 1.25)); w = int(larg * g.uniform(.7, 1.2)); q.rectangle([cx - w // 2, base - h, cx + w // 2, H], fill=cor)
        for _ in range(7): bx = cx + int(g.uniform(-3.4, 3.4) * w); by = base - h + int(g.uniform(-.1, .34) * h); s = int(w * g.uniform(1, 2.3)); q.rectangle([bx - s, by - s // 2, bx + s, by + s // 2], fill=cor)
    q.rectangle([0, base, W, H], fill=cor); return c
im.alpha_composite(mata((42, 84, 78, 255), int(H * .8), 560, 20, 34, 1)); nev = Image.new("RGBA", (W, H), (255, 170, 80, 46)); im.alpha_composite(nev); im.alpha_composite(mata((16, 48, 52, 255), int(H * .86), 840, 11, 62, 2))
def poe(arq, alt, cx, base, silh=None, contorno=True):
    i = Image.open(f"{T}/{arq}.png").convert("RGBA"); i = i.crop(i.getbbox()); i = i.resize((int(i.width * alt / i.height), alt), Image.LANCZOS); p = (int(cx - i.width / 2), int(base - alt)); a = i.getchannel("A")
    if silh: im.alpha_composite(Image.composite(Image.new("RGBA", i.size, silh), Image.new("RGBA", i.size), a), p) if False else None; f = Image.blend(i.convert("RGB"), Image.new("RGB", i.size, silh[:3]), silh[3] / 255).convert("RGBA"); f.putalpha(a); i = f
    if contorno:
        tela = Image.new("L", (W, H)); tela.paste(a, p); luz = tela.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .75)); g = Image.new("RGBA", (W, H), (255, 176, 70, 0)); g.putalpha(luz); im.alpha_composite(g)
    im.alpha_composite(i, (max(0, p[0]), max(0, p[1])) if min(p) >= 0 else (0, 0), (max(0, -p[0]), max(0, -p[1]))) if min(p) < 0 else im.alpha_composite(i, p)
poe("a_tesoura", 860, W * .17, H * .9, (14, 44, 50, 150), False); poe("a_estaca", 900, W * .84, H * .9, (14, 44, 50, 150), False)
im.alpha_composite(mata((8, 26, 30, 255), int(H * .9), 0, 1, 1, 1)); q = ImageDraw.Draw(im)
for i in range(64): bx = int(G.uniform(0, W)); s = int(G.uniform(10, 34)); by = int(H * .9 - G.uniform(0, 14)); q.rectangle([bx, by - s // 2, bx + s * 2, H], fill=(8, 26, 30, 255))
poe("a_heroi", 1130, W * .5, H * .955); poe("a_ronco", 250, W * .73, H * .965)
f = Image.new("RGBA", (W, H)); q = ImageDraw.Draw(f)
for _ in range(210):
    a = G.uniform(0, 2 * math.pi); r = 260 + G.exponential(300); px, py = W * .5 + math.cos(a) * r * 1.35, H * .5 + math.sin(a) * r * .8; c = G.uniform(8, 42); e = G.uniform(2, 6); q.line([px, py, px + math.cos(a) * c, py + math.sin(a) * c], fill=(255, int(G.uniform(150, 235)), 90, 235), width=int(e))
im.alpha_composite(f.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(f); v = (1 - .55 * ((x / W - .5) ** 2 + (y / H - .5) ** 2) * 2)[..., None]; fim = Image.fromarray((np.asarray(im.convert("RGB")) * v).clip(0, 255).astype("uint8"))
fim.resize((L, A), Image.LANCZOS).save(f"{R}/images/mods/besouroserra.webp", quality=84, method=6); l = int(H * .98); c0 = int(W * .5 - l / 2); fim.crop((c0, H - l, c0 + l, H)).resize((512, 512), Image.LANCZOS).save(f"{R}/images/mods/besouroserra-q.webp", quality=84, method=6)
