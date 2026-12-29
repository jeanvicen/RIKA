"""Texturas dos blocos (o minerio e o cristal cintilam, em quadros), do cristal na mao, do icone do pacote e das particulas."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw
SAM = os.environ.get('BEDROCK_SAMPLES', '/home/user/mojang/bedrock-samples') + '/resource_pack/textures/'
def gemas(seed, n=16):
    """aglomerados de cristal facetado: (x, y) -> (brilho 0..1, fase da cintilada)"""
    R = random.Random(seed); M = {}
    for cx, cy, s in ((4, 4, 3), (11, 3, 2), (12, 10, 3.2), (5, 11, 2.6), (8, 7, 1.4)):
        f = R.random() * 8
        for y in range(n):
            for x in range(n):
                d = abs(x - cx) * .9 + abs(y - cy) * .75
                if d <= s: M[x, y] = (max(0, min(1, .5 + (cx - x) * .16 + (cy - y) * .2 + R.uniform(-.06, .06))), f + (x + y) * .5)
    return M
COR = [(122, 24, 74), (196, 54, 116), (238, 112, 164), (255, 172, 206), (255, 232, 242)]
def tom(b): i = b * (len(COR) - 1); k = min(len(COR) - 2, int(i)); u = i - k; return tuple(int(COR[k][c] + (COR[k + 1][c] - COR[k][c]) * u) for c in range(3))
def minerio(base, seed, quadros=16):
    st = Image.open(SAM + 'blocks/' + base).convert('RGBA').crop((0, 0, 16, 16)); M = gemas(seed); im = Image.new('RGBA', (16, 16 * quadros))
    for q in range(quadros):
        a = st.copy(); px = a.load()
        for (x, y) in M:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k = (x + dx, y + dy)
                if k not in M and 0 <= k[0] < 16 and 0 <= k[1] < 16: r = px[k]; px[k] = (int(r[0] * .55 + 30), int(r[1] * .5), int(r[2] * .55 + 16), 255)
        for (x, y), (b, f) in M.items(): g = max(0, math.cos((q / quadros * 8 - f) / 8 * math.tau)) ** 10; px[x, y] = tom(min(1, b + g * .7)) + (255,)
        im.paste(a, (0, q * 16))
    return im
def cristal(quadros=16):
    im = Image.new('RGBA', (16, 16 * quadros)); R = random.Random(5); P = [(R.randrange(16), R.randrange(16), R.uniform(.15, .8), R.random() * 8) for _ in range(9)]
    for q in range(quadros):
        for y in range(16):
            for x in range(16):
                d = sorted((min(abs(x - a), 16 - abs(x - a)) + min(abs(y - b), 16 - abs(y - b)) * 1.1, c, f) for a, b, c, f in P); b = d[0][1] + (.32 if d[1][0] - d[0][0] < 1.1 else 0) + max(0, math.cos((q / quadros * 8 - d[0][2]) / 8 * math.tau)) ** 8 * .3; im.putpixel((x, q * 16 + y), tom(max(0, min(1, b))) + (255,))
    return im
def grama():
    """grama de verdade por baixo, petalas e florzinhas por cima"""
    R = random.Random(8); n = 32; topo = Image.new('RGBA', (n, n)); V = [(98, 158, 74), (112, 176, 84), (128, 192, 96), (86, 142, 66)]; F = [(255, 183, 213), (255, 214, 230), (244, 140, 184), (255, 240, 247)]
    for y in range(n):
        for x in range(n): topo.putpixel((x, y), R.choice(V) + (255,))
    for _ in range(46): x, y, c = R.randrange(n), R.randrange(n), R.choice(F); topo.putpixel((x, y), c + (255,)); topo.putpixel(((x + 1) % n, y), c + (255,)); R.random() < .5 and topo.putpixel((x, (y + 1) % n), c + (255,))
    for _ in range(7):
        x, y, c = R.randrange(n), R.randrange(n), R.choice(F[1:])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): topo.putpixel(((x + dx) % n, (y + dy) % n), c + (255,))
        topo.putpixel((x, y), (250, 206, 84, 255))
    t = Image.open(SAM + 'blocks/dirt.png').convert('RGBA').resize((n, n), Image.NEAREST); lado = t.copy()
    for x in range(n):
        for y in range(6 + R.randrange(6)): lado.putpixel((x, y), topo.getpixel((x, y * 3 % n)))
        if R.random() < .3: lado.putpixel((x, 10 + R.randrange(6)), R.choice(F) + (255,))
    return topo, lado, t
def cristal_item():
    n = 32; im = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(im)
    for (x, y, w, h, g) in ((16, 3, 6, 25, 0), (8, 12, 4, 17, -3), (24, 10, 4, 19, 3)):
        d.polygon([(x + g, y), (x + w, y + 7), (x + w - 1, y + h), (x - w + 1, y + h), (x - w, y + 7)], fill=(122, 24, 74, 255)); d.polygon([(x + g, y + 1), (x + g, y + h - 1), (x - w + 2, y + h - 1), (x - w + 1, y + 7)], fill=(255, 196, 220, 255)); d.polygon([(x + g, y + 1), (x + w - 1, y + 7), (x + w - 2, y + h - 1), (x + g, y + h - 1)], fill=(236, 104, 158, 255)); d.line([(x + g, y + 2), (x + g, y + h - 2)], fill=(255, 244, 249, 255)); d.line([(x - w + 2, y + 9), (x - w + 3, y + h - 4)], fill=(255, 255, 255, 255))
    for x, y in ((5, 6), (27, 5), (29, 24)): [im.putpixel((x + a, y + b), (255, 236, 244, 255)) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    return im
def petala_item():
    im = Image.new('RGBA', (16, 16)); F = ['....11..........', '...1331.11......', '..133331331.....', '..133333331.....', '..1333333221....', '...13332221.....', '...1332221......', '....12221.......', '.....121........', '......1.........']
    for y, l in enumerate(F):
        for x, c in enumerate(l):
            if c != '.': im.putpixel((x + 2, y + 3), {'1': (190, 66, 122), '2': (244, 140, 184), '3': (255, 200, 222)}[c] + (255,))
    return im
def pacote(ceu, icones):
    """icone do pacote: ceu do jardim, chapeu, espada e petalas"""
    n = 256; c = ceu.convert('RGB').crop((0, 0, 512, 512)).resize((n, n), Image.LANCZOS).convert('RGBA'); sm = Image.new('RGBA', (n, n)); R = random.Random(3)
    for k, t, x, y, g in (('m_raposa', 236, 10, 0, 0), ('espada_sakura', 190, 58, 60, 0), ('chapeu', 176, 40, 128, 0)): i = Image.open(f'{icones}/{k}.png').resize((t, t), Image.LANCZOS); s = Image.new('RGBA', i.size, (90, 20, 60, 0)); s.putalpha(i.split()[3].point(lambda v: v // 3)); c.alpha_composite(s, (x + 5, y + 7)); c.alpha_composite(i, (x, y))
    d = ImageDraw.Draw(c)
    for _ in range(26): x, y, s = R.randrange(n), R.randrange(n), R.uniform(3, 7); d.ellipse((x, y, x + s * 1.6, y + s), fill=R.choice([(255, 200, 222), (255, 232, 242), (244, 150, 190)]) + (255,))
    d.rectangle((0, 0, n - 1, n - 1), outline=(122, 24, 74, 255), width=6); return c
if __name__ == '__main__':
    import arte, sys; W = Image.new('RGBA', (1200, 420), (60, 60, 70, 255)); a = arte.atlas(); T = [minerio('stone.png', 1).crop((0, 0, 16, 16)), minerio('deepslate/deepslate.png', 2).crop((0, 32, 16, 48)), cristal().crop((0, 0, 16, 16)), *grama()[:2], cristal_item(), petala_item()]
    [W.paste(t.resize((150, 150), Image.NEAREST), (i * 160 + 5, 5), t.resize((150, 150), Image.NEAREST)) for i, t in enumerate(T)]; W.paste(pacote(arte.ceu(), 'base/icones'), (5, 160)); W.save(sys.argv[1])
def tapete(seed, n):
    """petalas soltas vistas de cima, 32x32: cada uma com o recorte na ponta, sombra e brilho"""
    R = random.Random(seed); im = Image.new('RGBA', (32, 32)); px = im.load(); TONS = [(255, 214, 230), (252, 186, 212), (246, 158, 194), (255, 236, 244), (236, 132, 176)]
    for _ in range(n):
        cx, cy, a, t = R.uniform(0, 32), R.uniform(0, 32), R.random() * math.tau, R.choice(TONS); L, W = R.uniform(2.1, 3.1), R.uniform(1.3, 1.9); ca, sa = math.cos(a), math.sin(a)
        for y in range(-4, 5):
            for x in range(-4, 5):
                u, v = x * ca + y * sa, -x * sa + y * ca; d = (u / L) ** 2 + (v / W) ** 2
                if d > 1 or (u > L * .55 and abs(v) < W * .3): continue
                f = 1.0 + (.06 if v < 0 else -.07) - (.12 if d > .72 else 0) - (.1 if u < -L * .5 else 0); px[int(cx + x) % 32, int(cy + y) % 32] = tuple(max(0, min(255, int(c * f))) for c in t) + (255,)
    return im
