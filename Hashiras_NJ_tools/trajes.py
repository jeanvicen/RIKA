"""Os dois Hashiras novos: traje do Anjo (capa do leão), traje do Véu (manto roxo e rosa), katana de lâmina branca e lâmina-véu de 5 blocos."""
from arte import *
K, DK, OU, OM, PR, PM, BR = "2b2f33", "62676a", "f5d67c", "b39a5e", "e3e8f0", "b6bdc9", "ffffff"
LEAO = ["..........KKKK", "........KKKggK", ".......KKGGggK", "......KKKGGGgK", "....KKKKDgGGgK", "...KKSSKKDggDK", "..KKSSSSKKKKKK", "..KSSSKKsSSSKD", "..KSSKKsSSSSSs", "..KsKKDsSWWWSs", ".KKsKDDsSWWWWS", ".KKKDDsWKWWWWS", "KKDgKDWKKKsWWW", "KDGGgKsWWKKKWW", "KDGGgKSsWWKKSW", "KgGGgKSSsWWSSW", "KDGGDKSSSSWsWW", "KKgGDKsSSSWsWW", "KKDgDKKsSSWSWW", "KKKKDDKsSSSKKK", "KKDgKDKKsSSSKK", "KDGGgKDKsSSSsK", "KDGGGKDKKsSKKS", ".KgGGgKDKKKKSS", ".KDGGgKsKKDKWW", ".KKgGDKsDKKKWW", "..KKgKDsDKDDKK", "..KKKKDsDKDggK", "...KKKKsDKgGGg", "....KKKKKKgGGG", "......KKKKDgGG", ".......KKKKgGG", ".........KKDgG", "..........KKKg", "............KK"]
PLEAO = {"K": K, "D": DK, "G": OU, "g": OM, "S": PR, "s": PM, "W": BR}
BRANCO, DOURO = "eef1f6", "c9a45c"

def barra_ouro(im, y, d=D, c=DOURO, passo=10):
    """a grega dourada dos punhos e da barra: faixa, degraus e dentes"""
    H, W = im.shape[:2]; cc = cor(c); im[y:y + 2] = cc; 
    for x in range(W):
        k = (x + 2) % passo
        if k < 6: im[y - 4:y - 2, x] = cc
        if k in (0, 5): im[y - 4:y, x] = cc
        if k > 5: im[y - 2:y, x] = cc * np.array([1, 1, 1, 1])
        if k in (2, 3): im[y - 7:y - 5, x] = cc * np.array([1.04, 1.02, .95, 1])
    im[min(H - 1, y + 2):min(H, y + 3), :, :3] *= 0.86; return im

def capa_leao():
    """a 3 pixels por unidade, como na folha: leão ocupando as costas, fios dourados nas bordas e cantos trançados"""
    W, H = 36, 66; im = lisa(W, H, "f8fafd"); x = np.arange(W)[None]; y = np.arange(H)[:, None]; im = tons(im, degrau(1 - .05 * (np.sin(x / 3.7) > .6) - .04 * (np.sin(x / 2.3 + 1) > .75) + (ruido(H, W, "capa", 6) - .5) * .06, 30)); c = cor(DOURO)
    for a, e in ((7, 4), (8, 6), (6, 9)): im[2:a, e:W - e, :3] *= .955
    cola(im, desenho(LEAO, PLEAO), (W - 28) // 2, 9)
    for e in (1, W - 3): im[40:H - 12, e:e + 2] = c
    im[H - 6:H - 4, 9:W - 9] = c; im[H - 11:H - 4, 9:11] = c; im[H - 11:H - 4, W - 11:W - 9] = c; im[H - 13:H - 11, 1:11] = c; im[H - 13:H - 11, W - 11:W - 1] = c
    for s in (0, 1):
        for dx, dy, w, h in ((1, 16, 2, 2), (5, 16, 2, 2), (3, 9, 2, 3), (0, 7, 2, 2), (6, 9, 2, 2), (5, 5, 3, 2), (2, 3, 2, 2), (14, 10, 2, 2)): a = dx if not s else W - dx - w; im[H - dy:H - dy + h, a:a + w] = c
    im[:, 0, :3] *= .86; im[:, -1, :3] *= .86; im[-1:, :, :3] *= .8; return im

def borda_ouro(im, dentro, larg=3):
    """recorta o pano pela máscara e costura o dourado no contorno de baixo e nas quinas"""
    m = np.asarray(dentro); e = m.copy()
    for k in range(1, larg + 1):
        for dy, dx in ((k, 0), (k, k), (k, -k), (0, k if larg > 9 else 0)): q = np.ones_like(m); H, W = m.shape; yy = np.clip(np.arange(H) + dy, 0, H - 1); xx = np.clip(np.arange(W) + dx, 0, W - 1); q = m[yy][:, xx] & (np.arange(H) + dy < H)[:, None]; e &= q
    f = m & ~e; im[f] = cor("dfa564"); cima = np.zeros_like(f); cima[1:] = f[1:] & e[:-1]; im[cima] = cor("ffdca0"); im[~m] = 0; return im

def traje_anjo(at):
    g = Geo(at, "roupa_angelico").esqueleto(); B = BRANCO
    def frente(f, w, h):
        if f != "north": return pano(w, h, B if f != "up" else "dfe4ea", "ja" + f, .35, .08)
        im = pano(w, h, "26262c", "colete", .5, .1); im = ret(im, w / 2 - .12, .8, w / 2 + .12, h, "17171b")
        for y in (2.6, 5.2, 7.8, 10.2): ret(im, w / 2 + .35, y, w / 2 + 1.05, y + .75, "d9a441"); ret(im, w / 2 + .35, y, w / 2 + .6, y + .25, "ffe08a"); ret(im, w / 2 + .35, y + .6, w / 2 + 1.05, y + .75, "8f6723")
        ret(im, w / 2 + 1.7, 3.6, w / 2 + 3.3, 4.5, "f2f5f8"); ret(im, w / 2 + 1.7, 4.3, w / 2 + 3.3, 4.5, "b9c1ca"); ret(im, w / 2 - 1.5, 0, w / 2 + 1.5, .8, "9aa6b2"); ret(im, w / 2 - .25, 0, w / 2 + .25, 1.5, "c9d2dc"); return im
    g.cubo("body", (-4, 12, -2), (8, 12, 4), frente, .27)
    cinto = lambda f, w, h: metal(w, h, "e4e8ee", seed="ci") if f in ("up", "down") else ret(ret(pano(w, h, "eceff4", "ci" + f, .9, .12), 0, 0, w, .2, "8d969f"), 0, h - .22, w, h, "8d969f")
    g.cubo("body", (-4.45, 11.5, -2.45), (8.9, 1.9, 4.9), cinto)
    def fivela(f, w, h): im = metal(w, h, "b9c2cc", seed="fi"); return ret(ret(im, .55, .5, w - .55, h - .5, "f4f6f8"), w / 2 - .1, .5, w / 2 + .15, h - .5, "8b949d") if f == "north" else im
    g.cubo("body", (-1.35, 11.3, -2.85), (2.7, 2.3, .5), fivela)
    # haori aberto: duas abas que descem até o joelho, com a borda dourada
    def aba(f, w, h, l):
        im = pano(w, h, B, f"aba{l}{f}", .45, .1)
        if f in ("north", "south"): e = 0 if (l < 0) == (f == "north") else 1; x = w - .75 if e == 0 else .25; ret(im, x, 0, x + .5, h, "c7ced8")
        return im
    def barra(f, w, h, l):
        im = pano(w, h, B, f"bar{l}{f}", .45, .1); 
        if f in ("north", "south", "east", "west"): barra_ouro(im, im.shape[0] - 4); x = .3 if (l < 0) != (f == "north") else w - .8; (f in ("north", "south")) and ret(im, x, 0, x + .45, h, DOURO)
        return im
    for l in (-1, 1):
        g.cubo("body", (-4.75 if l < 0 else 2.1, 12, -2.78), (2.65, 12.15, .5), lambda f, w, h: aba(f, w, h, l)); g.cubo("body", (-4.85 if l < 0 else 4.3, 12, -2.5), (.55, 12.1, 5.2), lambda f, w, h: pano(w, h, B, f"lat{l}", .4, .1))
        x = -3.45 * 1 if l < 0 else 3.45; n = "aba" + ("d" if l < 0 else "e"); ant = "body"
        for k, (y, h) in enumerate(((12.1, 3.1), (9, 2.6), (6.4, 2.6))):
            o = g.osso(f"{n}{k}", ant, (x, y, -2.5), (-3, 0, l * 3) if k == 0 else None); ant = o; p = (lambda f, w, h: barra(f, w, h, l)) if k == 2 else (lambda f, w, h: aba(f, w, h, l)); g.cubo(o, (x - 1.55, y - h, -2.8), (3.1, h + .15, .45), p)
            g.anim[o] = {"rotation": [f"-{.16 - k * .03:.2f}*v.cx-{1.1 + k * .7:.1f}*(1+v.cv*2)*math.sin(q.life_time*92-{k * 46 + l * 30})", 0, f"v.cz*{.1 + k * .05:.2f}+{.5 + k * .3:.1f}*math.sin(q.life_time*66-{k * 40 + l * 50})"]}
        x = l * 4.75; n = "lado" + ("d" if l < 0 else "e"); ant = "body"
        for k, (y, h) in enumerate(((12.1, 3.0), (9.1, 3.0))):
            o = g.osso(f"{n}{k}", ant, (x, y, 0), (0, 0, l * 5) if k == 0 else None); ant = o; g.cubo(o, (x - .22, y - h, -2.5), (.45, h + .15, 5.3), (lambda f, w, h: barra(f, w, h, l)) if k else (lambda f, w, h: pano(w, h, B, "ld", .4, .1)))
            g.anim[o] = {"rotation": [f"{.1 + k * .1:.1f}*v.cx", 0, f"{l}*(2+v.cv*5)*(1+math.sin(q.life_time*88-{k * 50 + l * 40}))"]}
    # gola alta e ombros
    for a in (-60, -30, 0, 30, 60): o = g.osso(f"gola{a}", "body", (0, 24, 0), (0, a, 0)); g.cubo(o, (-1.6, 23.7, 2.75), (3.2, 1.7, .5), lambda f, w, h: ret(pano(w, h, "dfe5ec", "gola", .3, .08), 0, 0, w, .3, DOURO), rot=(-10, 0, 0), piv=(0, 23.7, 2.9))
    # mangas largas com a grega dourada e a luva escura por baixo
    for l, br, x in ((-1, "rightArm", -8), (1, "leftArm", 4)):
        g.cubo(br, (x, 12, -2), (4, 2.4, 4), lambda f, w, h: pano(w, h, "4b4a4f", "luva", .5, .12), .2); g.cubo(br, (x, 14.2, -2), (4, 1.2, 4), lambda f, w, h: pano(w, h, "f3f5f8", "punho", .4, .06), .34)
        g.cubo(br, (x, 18.5, -2), (4, 5.6, 4), lambda f, w, h: pano(w, h, B, f"om{l}{f}", .35, .09, borda=f != "down"), .42)
        def manga(f, w, h): im = pano(w, h, B, f"mg{l}{f}", .4, .11); return barra_ouro(im, im.shape[0] - 4) if f not in ("up", "down") else im * np.array([.6, .6, .65, 1]) if f == "down" else im
        g.cubo(br, (x - .55, 14.9, -2.6), (5.1, 4.2, 5.2), manga, .05)
    manto(g, "capa", "body", capa_leao(), 0, 24.3, 2.95, 10.8, 21.4, 6, 9, D, abre=2.2, inc=4, mola=(.30, 1.25), curva=.25, larg2=12.6, corta=[0, 1, 0, 0, 1, 0])
    return g

def perna(at, nome, tom, risca, quad=None):
    """calça bufante listrada, fechada abaixo do joelho"""
    g = Geo(at, nome).esqueleto()
    def listra(f, w, h):
        im = pano(w, h, tom, nome + f, .55, .1)
        if f in ("up", "down"): return im * np.array([.8, .8, .83, 1])
        for x in np.arange(.5, w, 1.25): a = int(x * D); im[:, a:a + 2, :3] *= np.array(risca)
        im[-3:, :, :3] *= .86; return im
    for l, n, x in ((-1, "rightLeg", -3.9), (1, "leftLeg", -.1)):
        g.cubo(n, (x - .25 + (0 if l > 0 else -.1), 8.9, -2.3), (4.6 - .25, 3.3, 4.6), listra, .12); g.cubo(n, (x - .62 if l < 0 else x + .02, 5.4, -2.75), (4.6, 4, 5.5), listra, .12); g.cubo(n, (x - .3 if l < 0 else x + .05, 4.5, -2.4), (4.25, 1.2, 4.8), listra, .1)
    return g
def sandalia(at, nome, tipo):
    g = Geo(at, nome).esqueleto()
    def canela(f, w, h):
        im = pano(w, h, "e6e9ee", nome + f, .4, .06); H, W = im.shape[:2]
        if tipo == "xadrez":
            for y in range(H):
                for x in range(W):
                    k = (x // 3 + y // 3) % 2; im[y, x, :3] *= (.72 if (x // 3 * 7 + y // 3 * 3) % 5 < 2 else .84) if k else 1
        else:
            for y in range(H): im[y, :, :3] *= (.8, .95, 1, .97)[(y + (np.arange(W)[0] // 4)) % 4]
        return im
    def pe(f, w, h):
        if tipo == "xadrez":
            im = pano(w, h, "24252a", nome + "pe", .4, .08); H, W = im.shape[:2]
            if f in ("north", "east", "west", "up"):
                for x in range(W): y = abs((x % 10) - 5); im[max(0, H // 2 - 3 + y):H // 2 - 1 + y, x] = cor("e8ecf1")
            return im
        im = pano(w, h, "eceef4", nome + "pe", .4, .06); H, W = im.shape[:2]
        for x in range(W):
            for y in range(H):
                if (x // 3 + y // 3) % 2: im[y, x, :3] *= .74
        return im
    for l, n, x in ((-1, "rightLeg", -3.9), (1, "leftLeg", -.1)):
        g.cubo(n, (x, 1.7, -2), (4, 3.4, 4), canela, .22); g.cubo(n, (x, .5, -2.4), (4, 1.6, 4.5), pe, .28); g.cubo(n, (x - .32, -.05, -3), (4.64, .65, 5.7), lambda f, w, h: pano(w, h, "b8935f", "sola" + f, .8, .16))
    return g

ROXO = ["5b3a86", "6b4496", "7c4f9f", "96609f", "b46d97", "d07c8c", "e88f88", "f3a690"]
def capa_veu(W=92, H=100):
    im = np.stack([np.interp(np.linspace(0, 1, H), np.linspace(0, 1, 8), np.array([cor(c) for c in ROXO])[:, i]) for i in range(4)], -1)[:, None].repeat(W, 1); x = np.arange(W)[None]; y = np.arange(H)[:, None] / H
    k = 1 + .17 * np.sin(x / 3.1) * (.35 + .65 * y) + .09 * np.sin(x / 1.55 + 1) * y + (ruido(H, W, "veu", 7) - .5) * .2; im = tons(im, degrau(k, 14)); m = (ruido(H, W, "veu2", 9) + y * .5) > .98; im[m] = im[m] * np.array([1.12, 1.1, 1.06, 1])
    im[-4:-2] = im[-4:-2] * .25 + cor("ffc7a8") * .75; im[:, 0, :3] *= .8; im[:, -1, :3] *= .8; return np.clip(im, 0, 255)
def traje_veu(at):
    g = Geo(at, "roupa_veu").esqueleto(); B = "f0eff3"; R = np.array([1, .99, 1.02, 1])
    def frente(f, w, h):
        im = pano(w, h, B, "jv" + f, .3, .07)
        if f != "north": return im * R
        ret(im, w / 2 - .75, 1.3, w / 2 - .5, h, "b9b6c4"); ret(im, w / 2 - 1.1, 0, w / 2 + 1.1, .9, "c9c6d4"); ret(im, w / 2 - .25, 0, w / 2 + .25, 1.7, "a5a1b4"); ret(im, w / 2 + 1.5, 3.9, w / 2 + 3.5, 4.9, "a9a6b6"); ret(im, w / 2 + 1.7, 4.1, w / 2 + 3.3, 4.7, "fbfafd")
        for y in (2.3, 4.6, 7, 9.4): ret(im, w / 2 - .45, y, w / 2 + .4, y + .85, "d79a4e"); ret(im, w / 2 - .45, y, w / 2 - .1, y + .3, "ffd896"); ret(im, w / 2 - .45, y + .65, w / 2 + .4, y + .85, "93602a")
        return im
    g.cubo("body", (-4, 12, -2), (8, 12, 4), frente, .3)
    g.cubo("body", (-4.45, 11.5, -2.45), (8.9, 1.9, 4.9), lambda f, w, h: ret(ret(pano(w, h, "e9e8ee", "cv" + f, 1.1, .16), 0, 0, w, .2, "77738a"), 0, h - .22, w, h, "77738a"))
    g.cubo("body", (-1.3, 11.3, -2.85), (2.6, 2.3, .5), lambda f, w, h: ret(metal(w, h, "b6bcc0", seed="fv"), .5, .5, w - .5, h - .5, "eef3ec") if f == "north" else metal(w, h, "b6bcc0", seed="fv"))
    for l, br, x in ((-1, "rightArm", -8), (1, "leftArm", 4)):
        g.cubo(br, (x, 12, -2), (4, 2.3, 4), lambda f, w, h: pano(w, h, "3b3a42", "lv", .5, .14), .22); g.cubo(br, (x, 15.2, -2), (4, 8.8, 4), lambda f, w, h: pano(w, h, B, f"mv{l}{f}", .33, .09), .36)
        def punho(f, w, h): im = pano(w, h, "f6f5f9", "pv" + f, .4, .05); ret(im, 0, 0, w, .25, "8f8ba0"); return ret(im, w / 2 - .4, .6, w / 2 + .3, 1.2, "d79a4e") if f in ("east", "west") else im
        g.cubo(br, (x, 13.9, -2), (4, 1.6, 4), punho, .5)
        # a ombreira do manto, com a borda em degraus dourados
        def ombro(f, w, h):
            im = pano(w, h, "6a4496", f"ob{l}{f}", .4, .16); H, W = im.shape[:2]
            if f in ("up", "down"): return im if f == "up" else None
            u = np.arange(W) / W; u = u if (f == "north") == (l > 0) else 1 - u; d = np.zeros(W) if f in ("east", "west") else np.floor((1 - u) * 2.99) * 2; return borda_ouro(im, np.arange(H)[:, None] < H - 1 - d[None])
        g.cubo(br, (x - .1, 19.1, -2.5), (4.2, 5.3, 5), ombro, .5)
    for s, x in ((-1, -4.7), (1, 2.3)):
        def lapela(f, w, h):
            im = pano(w, h, "6a4496", f"lp{s}", .4, .15); H, W = im.shape[:2]
            if f != "north": return im
            u = np.arange(W) / W; u = u if s < 0 else 1 - u; return borda_ouro(im, np.arange(H)[:, None] < H - 1 - np.floor(u * 3.99)[None] * 4)
        g.cubo("body", (x, 19, -2.95), (2.4, 5.2, .45), lapela)
    G = lambda f, w, h: lisa(w * D, h * D, "ffdca0") if f == "up" else ret(ret(pano(w, h, "734a9b", "gv" + f, .3, .12), 0, 0, w, .65, "dfa564"), 0, 0, w, .25, "ffdca0")
    g.cubo("body", (-4.7, 23.6, 2.9), (9.4, 2.3, .6), G, rot=(-10, 0, 0), piv=(0, 23.6, 3))
    for q in (-1, 1): g.cubo("body", (4.35 if q > 0 else -4.95, 23.6, -2.3), (.6, 2.1, 5.6), G, rot=(0, 0, 10 * q), piv=(4.6 * q, 23.6, 0)); g.cubo("body", (3.3 if q > 0 else -4.6, 23.3, -2.9), (1.3, 1.9, .55), G, rot=(8, 0, 0), piv=(0, 23.3, -2.6))
    im = capa_veu(); manto(g, "manto", "body", im, 0, 24.2, 3.1, 14.5, 23.6, 8, 10, D, abre=5.5, inc=4, mola=(.27, 1.5), curva=.9, larg2=19.5, corta=[0] * 8, avesso=lambda p: p * np.array([.55, .5, .62, 1]))
    return g

# ---------- katanas ----------
def cabo(g, o, cx, y0, cz, cores):
    """pomo, punho trançado com losangos, guarda e colarinho. o fio começa em y0+8.3"""
    fio, los, met, hab = cores
    def punho(f, w, h):
        im = pano(w, h, fio, "punho" + fio, .3, .1, False); H, W = im.shape[:2]
        if f in ("up", "down"): return im
        for y in range(H):
            for x in range(W):
                k = abs((y % 8) - 4) + abs(x - (W - 1) / 2) * 1.15
                if k < 1.7: im[y, x] = cor(los) * np.array([1, 1, 1, 1]) * (1 if y % 8 < 4 else .84); im[y, x, 3] = 255
                elif k < 2.7: im[y, x, :3] *= .55
        return im
    M = lambda f, w, h: metal(w, h, met, seed="mt" + met)
    g.cubo(o, (cx - .62, y0 + .9, cz - .72), (1.24, 6.2, 1.44), punho); g.cubo(o, (cx - .78, y0 - .1, cz - .9), (1.56, 1.15, 1.8), M); g.cubo(o, (cx - .72, y0 + 6.5, cz - .84), (1.44, .6, 1.68), M)
    for a, b, h in ((3.9, 2.7, .55), (2.7, 3.9, .55), (3.3, 3.3, .62)): g.cubo(o, (cx - a / 2, y0 + 7.15 - (h - .55) / 2, cz - b / 2), (a, h, b), M)
    g.cubo(o, (cx - .5, y0 + 7.7, cz - .85), (1, 1.2, 1.7), lambda f, w, h: metal(w, h, hab, seed="hb" + hab))
def curva_de(u, c): return c * u * u
def lamina(g, o, cx, y0, cz, comp, c, pinta, n=13, larg=1.75, fino=.36):
    """segmentos pequenos girados: a curva da katana. fio para -z, dorso para +z"""
    h = comp / n
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n; z0, z1 = cz + curva_de(u0, c), cz + curva_de(u1, c); a = -math.degrees(math.atan2(z1 - z0, h)); w = larg * (1 if i < n - 2 else .82 if i == n - 2 else .5); dz = larg / 2 - w / 2
        g.cubo(o, (cx - fino / 2, y0 + i * h - .06, (z0 + z1) / 2 - w / 2 + dz), (fino, h + .14, w), lambda f, ww, hh: pinta(f, ww, hh, u0, u1), rot=(a, 0, 0))
def fio_branco(f, w, h, u0, u1):
    W, H = max(2, round(w * D)), max(3, round(h * D)); im = lisa(W, H, "dfe5ee")
    if f in ("east", "west"):
        for x in range(W): k = x / max(1, W - 1); k = 1 - k if f == "west" else k; im[:, x] = cor("ffffff", 120) if k > .8 else cor("f7f9fd") if k > .55 else cor("cfd6e1") if k > .42 else cor("e9edf4")
        y = np.arange(H); im[:, W // 2, :3] *= (1 - .06 * ((y + int(u0 * 90)) % 5 < 2))[:, None]
    elif f == "north": im[:] = cor("ffffff", 110)
    return im
def saya(g, o, cx, y0, cz, comp, c, pinta, met, n=9, larg=2.15, gros=1.5):
    h = comp / n
    for i in range(n):
        z0, z1 = cz + curva_de(i / n, c), cz + curva_de((i + 1) / n, c); a = -math.degrees(math.atan2(z1 - z0, h)); g.cubo(o, (cx - gros / 2, y0 + i * h - .05, (z0 + z1) / 2 - larg / 2), (gros, h + .12, larg), pinta, rot=(a, 0, 0))
    M = lambda f, w, h: metal(w, h, met, seed="sy"); g.cubo(o, (cx - gros / 2 - .18, y0 - .05, cz - larg / 2 - .18), (gros + .36, 1.3, larg + .36), M); z = cz + c * .97; a = -math.degrees(math.atan2(2 * c, comp)); q = (cx, y0 + comp, z)
    g.cubo(o, (cx - gros / 2 - .2, y0 + comp - 1.9, z - larg / 2 - .2), (gros + .4, 2.1, larg + .4), M, rot=(a, 0, 0), piv=q); g.cubo(o, (cx - gros / 2 - .25, y0 + comp - 2.7, z - larg / 2 - .25), (gros + .5, .9, .9), M, rot=(a, 0, 0), piv=q)
def laca(f, w, h): im = metal(w, h, "322f33", seed="lc" + f); return im
def no_preto(g, o, cx, y, cz):
    P = lambda f, w, h: pano(w, h, "29272b", "corda", 1.2, .2)
    for k in (0, .95): g.cubo(o, (cx - 1.05, y + k, cz - 1.35), (2.1, .75, 2.7), P)
    for a, s, t in ((38, -1, 3.3), (70, -1, 2.6), (-30, 1, 2.9)): g.cubo(o, (cx - .3, y + .4, cz - 1.3 - .3), (.6, t, .55), P, rot=(a * s, 0, 18 * s), piv=(cx, y + .6, cz - 1.3))
    g.cubo(o, (cx + .7, y + .2, cz - 1), (.7, 1.5, 1.6), P, rot=(0, 0, -14))

CAB_A = ("2a292e", "c6cdd6", "aeb7c1", "c3cbd4"); CAB_V = ("2b2a30", "6f707b", "a3adb5", "b98b45")
BAIN = dict(p=(-4.6, 23.2, 4.9), r=(0, 0, 141))
def bainha_costas(g, pai="body"):
    """nas costas, na diagonal: cabo no ombro direito, ponta no quadril esquerdo"""
    o = g.osso("bainha", pai, BAIN["p"], BAIN["r"]); return g.osso("bainha_g", o, BAIN["p"], (0, -90, 0)), BAIN["p"]
def guardada(g, qual, cheia):
    o, (x, y, z) = bainha_costas(g)
    if qual == "anjo": saya(g, o, x, y + .3, z, 27.5, 3.6, laca, "b4bdc7"); no_preto(g, o, x, y + 4.2, z + .1)
    else:
        saya(g, o, x, y + .3, z, 27.5, 1.2, lambda f, w, h: metal(w, h, "34323a", seed="lv" + f), "aab3bb"); V = lambda f, w, h: pano(w, h, "f1eef6", "fitav", .9, .14)
        g.cubo(o, (x - 1.15, y + 4.2, z - 1.45), (2.3, 2.5, 2.9), V); g.cubo(o, (x - 1.28, y + 5.1, z - 1.55), (2.56, .7, 3.1), lambda f, w, h: pano(w, h, "d9d3e4", "fitav2", .9, .1))
    if cheia: cabo(g, o, x, y - 8.9, z, CAB_A if qual == "anjo" else CAB_V)
    if qual == "veu":   # as duas pontas da fita ficam no osso do corpo, para cair reto
        for k, dx in enumerate((-.7, .8)):
            ant = "bainha_f" if "bainha_f" in g.b else g.osso("bainha_f", "bainha", (x, y + 5.4, z), (0, 0, -141)); px_, py = x + dx, y + 5.4
            for i in range(4): n = g.osso(f"fv{k}{i}", ant, (px_, py - i * 1.9, z + 1.2)); ant = n; g.cubo(n, (px_ - .55, py - (i + 1) * 1.9 - .08, z + 1.12), (1.1, 2, .16), lambda f, w, h: pano(w, h, "f4f1f8", f"ft{k}{i}", .8, .12)); g.anim[n] = {"rotation": [f"v.cx*.16+{2 + i * 1.4:.1f}*math.sin(q.life_time*105-{i * 48 + k * 70})", 0, f"v.cz*.3+{2 + i:.1f}*math.sin(q.life_time*77-{i * 44 + k * 50})"]}

def espada(at, qual):
    g = Geo(at, "katana_" + ("angelico" if qual == "anjo" else "veu"), (14, 12, 1)).esqueleto(); g.osso("rightItem", "rightArm", (-6, 15, 1)); g.osso("pose", "rightItem", (-6, 13, 0)); i = g.osso("item", "pose", (-6, 13, 0))
    guardada(g, qual, False); cabo(g, i, -6, 7.6, 0, CAB_A if qual == "anjo" else CAB_V)
    if qual == "anjo": lamina(g, i, -6, 16.3, 0, 27, 3.4, fio_branco); return g
    # o véu: 20 gomos de pano em corrente, 5 blocos. v.ve vai de 0 (flutua enrolado) a 1 (esticado no golpe)
    n, h = 20, 4.35; ant = i; y = 16.4
    def pano_veu(f, w, h_, k):
        W, H = max(1, round(w * D)), max(1, round(h_ * D)); im = lisa(W, H, "efe6ff"); x = np.arange(W)[None]; q = 1 + .08 * np.sin(x / 1.7 + k) - .1 * (ruido(H, W, f"vv{k}", 4) > .62); im = tons(im, np.broadcast_to(q, (H, W)))
        im[:, :, :3] = im[:, :, :3] * (1 - .28 * (k / n)) + cor("c9a6f5")[:3] * (.28 * k / n); im[..., 3] = 105
        if f in ("east", "west"): im[:, :2] = cor("ffffff", 40); im[:, -2:] = cor("c6a4ee", 90); im[::5, :, :3] *= .93
        if k == n - 1:
            for a in range(H): im[a, : int((1 - a / H) * W * .75)] = 0 if a < H * .8 else im[a, :1]
        return im
    for k in range(n):
        o = g.osso(f"veu{k}", ant, (-6, y + k * h, 0)); ant = o; larg = 2.9 + math.sin(k / n * 3.14) * 1.5
        g.cubo(o, (-6.09, y + k * h - .15, -larg / 2), (.18, h + .32, larg), lambda f, w, h_: pano_veu(f, w, h_, k))
        s = 1 if k else 0; f0 = k * 34
        solto = f"{[-16, 20, 24, 20, 10, -4, -18, -26, -26, -18, -6, 8, 18, 22, 18, 8, -6, -16, -20, -14][k]}+{5 + k * .5:.1f}*math.sin(q.life_time*80-{f0})"; est = f"{2 + k * .55:.1f}*math.sin(q.life_time*420-{k * 52})*v.vg"
        g.anim[o] = {"rotation": [f"({solto})*(1-v.ve)+({est})*v.ve-v.cx*{.05 if k else 0}*(1-v.ve)", f"({38 if not k else 0}+{9 if k else 0}*math.sin(q.life_time*46-{k * 25}))*(1-v.ve)", f"({6 + k * .4:.1f}*math.sin(q.life_time*63-{k * 30})+{-5 if k < 9 else 4})*(1-v.ve)+v.cz*.12"], "scale": [1, f"(0.62+0.38*v.ve)" if k == 0 else 1, 1]}
    return g
FIS_VEU = ["v.va=math.max(math.sin(math.clamp(c.owning_entity->v.attack_time,0,1)*180),math.clamp(q.cooldown_time_remaining('slot.weapon.mainhand')*5,0,1));", "v.ve=v.ve+(v.va-v.ve)*math.min(1,v.cd*(v.va>v.ve?26:5));", "v.vg=v.vg+((v.va>0.1?1:0.25)-v.vg)*math.min(1,v.cd*8);"]
