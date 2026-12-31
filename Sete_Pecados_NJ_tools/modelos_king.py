"""Modelos do King (Pecado da Preguiça): Chastiefol, cachecol e asas."""
from malha import *

def pinta_asa(R, base, meio, ponta, nervura, sd, tipo):
    """asa de fada pintada: contorno orgânico, nervuras que brilham e furos entre as células"""
    S = 3; T = R * S; m = Image.new("L", (T, T), 0); d = ImageDraw.Draw(m); X = lambda x, y: (x * T, y * T)
    def curva(ps, n=26):
        ps = [ps[0]] + ps + [ps[-1]]; o = []
        for a, b, c, e in zip(ps, ps[1:], ps[2:], ps[3:]):
            for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
        return o + [ps[-1]]
    C = {"cima": [(.0, .93), (.05, .72), (.2, .42), (.45, .16), (.74, .03), (.95, .03), (.99, .14), (.93, .3), (.86, .4), (.83, .5), (.7, .62), (.6, .68), (.55, .76), (.36, .87), (.15, .96), (0, .98)],
         "baixo": [(.0, .05), (.18, .02), (.45, .05), (.7, .14), (.8, .28), (.76, .4), (.7, .46), (.72, .6), (.66, .78), (.55, .97), (.46, .86), (.42, .72), (.3, .6), (.16, .42), (.04, .22), (0, .12)]}[tipo]
    c = curva(C); d.polygon([X(*p) for p in c], fill=255); borda = Image.new("L", (T, T), 0); db = ImageDraw.Draw(borda); db.line([X(*p) for p in c], fill=255, width=int(T * .016))
    raiz = (.0, .95) if tipo == "cima" else (.0, .08); nv = Image.new("L", (T, T), 0); dn = ImageDraw.Draw(nv)
    alvos = [(.95, .06), (.97, .17), (.88, .36), (.8, .52), (.62, .67), (.4, .85)] if tipo == "cima" else [(.78, .2), (.76, .38), (.7, .55), (.64, .78), (.55, .95), (.3, .55)]
    g = np.random.default_rng(sd)
    for i, a in enumerate(alvos):
        k = (.28 - .1 * i) if tipo == "cima" else (.16 - .07 * i); mid = ((raiz[0] + a[0]) / 2 - k * .35, (raiz[1] + a[1]) / 2 - k * .5); L = curva([raiz, mid, a]); dn.line([X(*p) for p in L], fill=255, width=int(T * .011))
        for q in (.38, .52, .66, .8, .9):
            p = L[int(q * (len(L) - 1))]
            for s in (1, -1): t = math.atan2(a[1] - raiz[1], a[0] - raiz[0]) + s * .75; r = .1 * (1.1 - q * .5); dn.line([X(*p), X(p[0] + r * .5 * cos(t) , p[1] + r * .5 * sen(t)), X(p[0] + r * cos(t - s * .35), p[1] + r * sen(t - s * .35))], fill=170, width=int(T * .005))
    f = lambda i: np.asarray(i.resize((R, R), Image.LANCZOS), float) / 255; M, B, V = f(m), f(borda), f(nv); H = np.asarray(nv.filter(ImageFilter.GaussianBlur(T / 70)).resize((R, R)), float) / 255; u, v = uvg(R, R); q = np.hypot(u - raiz[0], v - raiz[1]) / 1.25; n = ruido(R, R, sd, 5)
    a = mistura(mistura(np.ones((R, R, 3)) * np.array(base, float), meio, q * 2.1 + (n - .5) * .5), ponta, (q - .5) * 2.2 + (n - .5) * .5); a += np.sin((q * 9 + n * 2) * PI)[..., None] * np.array([6, 12, 10.])
    a = mistura(a, nervura, np.clip(H * 1.1, 0, .6)); a = mistura(a, (255, 255, 236), np.clip(V, 0, 1)); a = mistura(a, nervura, B); al = np.where(M > .5, 120 - 40 * q, 0.); al = np.where((M > .5) & ((V > .35) | (B > .4)), LUZ, al)
    for x, y, r in (((.9, .12, .05), (.84, .28, .04), (.72, .5, .032), (.6, .62, .024)) if tipo == "cima" else ((.6, .74, .055), (.68, .48, .036), (.72, .26, .028))):   # ocelos
        k = np.hypot(u - x, v - y) / r; an = (k < 1) & (M > .9); a[an] = mistura(np.ones_like(a) * np.array(ponta, float) * .7, (255, 250, 214), 1.2 - k * 1.3)[an]; al[an & ((k < .45) | (k > .82))] = LUZ
    return rgba(a, al)

def atlas_king(evo):
    a = Atlas(512); o = (232, 176, 58) if not evo else (255, 208, 84)
    a.poe("ouro", metal(48, 64, o, 1)); a.poe("fili", filigrana(48, 96, (255, 214, 104), (26, 92, 62) if not evo else (150, 40, 60), 2)); a.poe("aco", metal(48, 96, (198, 214, 222) if not evo else (255, 238, 196), 3, False)); a.poe("verde", trico(48, 48, (22, 96, 58), (70, 178, 104), 4, 5) if not evo else trico(48, 48, (120, 24, 40), (226, 84, 84), 4, 5)); a.poe("gema", gema(48, 48, (40, 214, 130) if not evo else (255, 150, 40))); a.poe("luz", brilho(48, 48, (90, 255, 170) if not evo else (255, 196, 60))); a.poe("luzo", brilho(48, 48, (255, 214, 96)))
    a.poe("fio", metal(48, 48, (240, 250, 252), 7, False)); a.poe("cabo", madeira(64, 64, (92, 58, 36), 8)); a.poe("osso", osso_tex(64, 128, (222, 208, 176) if not evo else (255, 226, 160), 9)); a.poe("pedra", osso_tex(64, 64, (142, 136, 128), 10)); a.poe("branco", brilho(64, 64, (255, 246, 190), (255, 255, 250))); a.poe("cristal", cristal(64, 64, (56, 190, 130) if not evo else (255, 170, 70), (214, 255, 232), 11)); a.poe("folha", rgba(mistura((34, 104, 44), (128, 206, 84), ruido(64, 64, 12, 5) * 1.3 - .1)))
    # travesseiro: pelúcia verde de musgo com bordado
    n = ruido(128, 128, 13, 6); t = mistura((52, 118, 48), (150, 206, 92), n * 1.7 - .35) if not evo else mistura((150, 96, 24), (255, 224, 120), n * 1.7 - .35); u, v = uvg(128, 128); im = Image.fromarray(np.clip(t, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for k in range(8): p = 2 * PI * k / 8; x, y = 64 + 26 * sen(p), 64 - 26 * cos(p); d.line([(64 + 9 * sen(p), 64 - 9 * cos(p)), (x, y)], fill=(238, 206, 110), width=2); d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(238, 206, 110), width=2)
    d.ellipse([54, 54, 74, 74], outline=(238, 206, 110), width=3); a.poe("almofada", rgba(np.asarray(im, float))); a.poe("relogio", relogio(128)); a.poe("petala", petala(64, 128)); a.poe("miolo", rgba(mistura((74, 40, 14), (196, 120, 34), ruido(64, 64, 15, 6) * 1.5 - .2))); a.poe("haste", rgba(np.array((52, 128, 50.)) * (.7 + .5 * np.sin(uvg(64, 64)[0] * PI * 6) ** 2 * .5 + ruido(64, 64, 16) * .3)[..., None])); return a
def relogio(R):
    S = 4; T = R * S; c = T / 2; im = Image.new("RGB", (T, T), (250, 236, 196)); d = ImageDraw.Draw(im); d.ellipse([0, 0, T, T], fill=(252, 240, 206), outline=(150, 98, 26), width=T // 24); d.ellipse([T * .28, T * .28, T * .72, T * .72], outline=(196, 142, 52), width=T // 80)
    for i in range(60): t = 2 * PI * i / 60; f = i % 5 == 0; a = c * (.76 if f else .84); d.line([(c + a * sen(t), c - a * cos(t)), (c + c * .89 * sen(t), c - c * .89 * cos(t))], fill=(84, 50, 14), width=T // (40 if f else 130))
    for i in range(12): t = 2 * PI * i / 12; x, y = c + c * .64 * sen(t), c - c * .64 * cos(t); w = T // 46; [d.line([(x + (k - (i % 3) / 2) * w * 1.4 - w, y - w * 2), (x + (k - (i % 3) / 2) * w * 1.4 - w, y + w * 2)], fill=(110, 66, 18), width=w // 2) for k in range(i % 3 + 1)]
    return rgba(np.asarray(im.resize((R, R), Image.LANCZOS), float), 130)
def petala(w, h): u, v = uvg(h, w); a = mistura(mistura(np.ones((h, w, 3)) * np.array((255, 236, 120.)), (250, 176, 26), v * 1.25), (190, 90, 10), (v - .72) * 3); a *= (1 - .22 * np.abs(np.sin(u * PI * 5)) ** 6)[..., None]; a[np.abs(u - .5) < .03] *= .8; return rgba(a, 170)

def lanca(A, ident, verd):
    m = Modelo(ident, A, (8, 5, .5)); y = 8; c = (0, y, 0); m.osso("spear", (0, 8, 0), locators={"ponta": [0, 8, -34]}); s = "spear"
    m.torno(s, [(.95, -9), (.8, 0), (.95, 9), (.8, 18), (.9, 26)], "cabo", c, "z", 10, (1, 3)); m.tubo(s, [[0, y, z] for z in np.linspace(6, 17, 8)], 1.12, "verde", 10, (3, 1))
    for z, r in ((5.4, 1.5), (17.4, 1.5), (-8.8, 1.9), (26, 1.5)): m.torno(s, [(r * .75, z - .9), (r, z - .5), (r, z + .5), (r * .75, z + .9)], "ouro", c, "z", 12, facetas=False)
    m.torno(s, [(1.1, -8), (1.7, -5), (1.2, -1), (1.45, 1.4), (1, 3.6)], "fili", c, "z", 14, (2, 1))
    for g in range(3):     # espirais de ouro pela haste
        m.tubo(s, [[cos(t + g * 2.094) * 1.08, y + sen(t + g * 2.094) * 1.08, 18 + t * .62] for t in np.linspace(0, 12, 40)], .2, "luzo", 4)
    # cabeça: lâmina grande em folha + fio claro + nervura que brilha
    L = [(-9.5, 1.6, 1.15), (-11.5, 3.6, 1.25), (-14, 5, 1.2), (-17, 5.3, 1.05), (-21, 4.5, .9), (-26, 3.1, .7), (-31, 1.6, .45), (-36, .02, .05)]; m.lamina(s, [(z, w * .82, e) for z, w, e in L], "aco", c); m.lamina(s, [(z - .4, w, e * .3) for z, w, e in L], "fio", c); m.lamina(s, [(z, w * .17 + .05, e * 1.22) for z, w, e in L[1:]], "luz", c)
    m.lamina(s, [(z, w * .52, e * 1.1) for z, w, e in L[1:5]], "fili", c)
    for sx in (1, -1):     # guarda em asas de folha
        for k, (ab, comp, r) in enumerate(((.55, 10, 1.05), (1.0, 8.5, .9), (1.55, 7, .75))):
            P = [[sx * (1 + comp * sen(ab) * t + (t * t) * 1.6), y, -8.4 - comp * cos(ab) * t * 1.15 - (1.5 if k == 0 else -t * 2.4) * t] for t in np.linspace(0, 1, 9)]; m.tubo(s, P, [r * (1 - (j / 8) ** 2.2) + .03 for j in range(9)], "ouro" if k != 1 else "fili", 8, chato=.5)
    for sy in (1, -1): m.esfera(s, 1.25, "gema", (0, y + sy * 1.35, -9.8), 12, 8, estica=(1, .55, 1.25)); m.torno(s, [(1.3, .1 * sy), (1.75, .35 * sy), (1.6, -.3 * sy)], "ouro", (0, y + sy * 1.35, -9.8), "y", 12)
    # pomo: anel e cristal suspenso
    m.osso("pomo", (0, 8, 32), "spear"); m.tubo("pomo", [[0, y + 3.5 * sen(t), 31 + 3.5 * cos(t)] for t in np.linspace(0, 2 * PI, 25)], [.42 + .3 * abs(sen(t * 1)) for t in np.linspace(0, 2 * PI, 25)], "ouro", 8, fecha=True, sobe=(1, 0, 0)); m.cristal("pomo", (0, y, 29.4), (0, y, 33.4), 1.15, "gema", 6, .5); m.tubo(s, [[0, y, 26], [0, y, 27.6]], .6, "ouro", 8)
    for k, sx in enumerate((1, -1)):     # fitas de tecido que ondulam
        pai = "spear"
        for j in range(4): n = f"fita{k}{j}"; z0 = 27 + j * 4.2; m.osso(n, (sx * .9, 8, z0), pai); pai = n; m.grade(n, [[[sx * (.9 + .5 * j * .4), y - 1 + 2 * u, z0 + 4.4 * v] for v in (0, .5, 1)] for u in (0, 1)], "verde", facetas=True)
    return m.salva("spear_guardian.geo")
def adaga(A):
    m = Modelo("spear_dagger", A, (3, 3, .5)); y = 8; c = (0, y, 0); m.osso("dagger", (0, 8, 0)); m.osso("blade_root", (0, 8, 0), "dagger", locators={"tip": [0, 8, -12], "mid": [0, 8, -4]}); b = "blade_root"; L = [(-1.2, .9, .6), (-2.6, 2.3, .72), (-4.6, 2.6, .66), (-8, 1.8, .5), (-13, .02, .04)]
    m.lamina(b, [(z, w * .8, e) for z, w, e in L], "aco", c); m.lamina(b, [(z - .2, w, e * .3) for z, w, e in L], "fio", c); m.lamina(b, [(z, w * .2 + .04, e * 1.25) for z, w, e in L[1:]], "luz", c)
    m.torno(b, [(.62, -1), (.55, 3), (.7, 7)], "verde", c, "z", 8, (1, 2)); [m.torno(b, [(.6, z - .4), (.95, z), (.6, z + .4)], "ouro", c, "z", 8) for z in (-.8, 3, 7)]; m.cristal(b, (0, y, 7), (0, y, 10.5), .85, "gema", 6, .45)
    for sx in (1, -1): m.tubo(b, [[sx * (.4 + 3.4 * t), y, -1 - 2.6 * t * t] for t in np.linspace(0, 1, 6)], [.62 * (1 - (j / 5) ** 2) + .03 for j in range(6)], "ouro", 6, chato=.6)
    return m.salva("spear_dagger.geo")
def fossil(A):
    m = Modelo("njking_fossil_spear", A, (9, 5, .5)); y = 8; c = (0, y, 0); m.osso("root"); s = m.osso("spear", (0, 8, 0), "root"); g = np.random.default_rng(3)
    Z = np.linspace(-24, 34, 30); m.tubo(s, [[.25 * sen(z * .6), y + .25 * cos(z * .5), z] for z in Z], [1.05 + .42 * abs(sen(z * .55)) for z in Z], "osso", 10, (1, 6))
    for z in range(-20, 33, 5):      # vértebras com espinhos
        m.torno(s, [(1.2, z - .9), (2, z - .2), (1.9, z + .5), (1.2, z + 1)], "pedra", c, "z", 10); [m.cristal(s, (0, y + sy * 1.4, z), (0, y + sy * (3.3 if abs(z) < 15 else 2.6), z + 2.2), .5, "osso", 5) for sy in (1, -1)]
    m.torno(s, [(1.6, -26), (2.6, -24), (2, -21)], "ouro", c, "z", 12)
    for sx in (1, -1):               # pinça dupla de presa com pontas cristalizadas
        P = [[sx * (1.4 + 7.4 * sen(t * 2.35) * (1 - t * .25)), y, -24 - 31 * t] for t in np.linspace(0, 1, 16)]; m.tubo(s, P, [1.75 * (1 - (j / 15) ** 1.8) + .04 for j in range(16)], "osso", 9, (1, 3), chato=.72); m.tubo(s, P[1:], [.5 * (1 - (j / 14) ** 2) + .05 for j in range(15)], "luz", 5, chato=4)
        for j in range(3, 13, 2): p = np.array(P[j]); m.cristal(s, p, p + [-sx * 2.1, 0, -1.5], .62, "osso", 5)
        m.tubo(s, [[sx * (1.2 + 4.2 * sen(t * 2.6)), y, 33 + 13 * t] for t in np.linspace(0, 1, 9)], [1.15 * (1 - (j / 8) ** 2) + .04 for j in range(9)], "osso", 8)
    m.osso("nucleo", (0, 8, -33), "spear"); m.cristal("nucleo", (0, y, -29.4), (0, y, -37), 1.7, "cristal", 6, .5); return m.salva("king_fossil_spear.geo")
def esfera(A):
    m = Modelo("njking_luminosity_orb", A, (4, 4, .5)); m.osso("root"); m.osso("orb", (0, 8, 0), "root"); m.esfera("orb", 4.3, "branco", (0, 8, 0), 20, 12); n = 14
    for i in range(n): h = 1 - 2 * (i + .5) / n; t = i * 2.39996; r = math.sqrt(1 - h * h); v = np.array([r * cos(t), h, r * sen(t)]); m.cristal("orb", np.array([0, 8, 0]) + v * 4, np.array([0, 8, 0]) + v * (7.4 if i % 2 else 6), .75, "luzo", 5, .25)
    m.osso("ring", (0, 8, 0), "root"); R = 10.5; cam = [[R * cos(t), 8, R * sen(t)] for t in np.linspace(0, 2 * PI, 41)]; m.tubo("ring", cam, [.55 + .25 * abs(cos(t * 4)) for t in np.linspace(0, 2 * PI, 41)], "fili", 8, (1, 1), True, .6)
    for i in range(8): t = 2 * PI * i / 8; p = np.array([cos(t), 0, sen(t)]); m.cristal("ring", np.array([0, 8, 0]) + p * 9.4, np.array([0, 8, 0]) + p * (13.4 if i % 2 == 0 else 12), .8, "gema" if i % 2 == 0 else "ouro", 4, .4)
    m.osso("ring2", (0, 8, 0), "root", (68, 0, 24)); m.tubo("ring2", [[8 * cos(t), 8, 8 * sen(t)] for t in np.linspace(0, 2 * PI, 33)], .28, "luzo", 5, fecha=True); return m.salva("king_luminosity_orb.geo")
def travesseiro(A):
    m = Modelo("njking_pillow", A, (4, 3, .5)); m.osso("root"); m.osso("cushion", (0, 8, 0), "root"); W, H, D, n = 10.5, 7.6, 4.4, 14
    for s in (1, -1):
        G = [[[W * (2 * i / n - 1) * (1 - .1 * (1 - (2 * j / n - 1) ** 2) * 0 - .085 * cos((2 * j / n - 1) * PI / 2)), 8 + H * (2 * j / n - 1) * (1 - .1 * cos((2 * i / n - 1) * PI / 2)), s * D * (max(0, (1 - (2 * i / n - 1) ** 4) * (1 - (2 * j / n - 1) ** 4)) ** .42) * (1 - .24 * math.exp(-((2 * i / n - 1) ** 2 + (2 * j / n - 1) ** 2) * 9))] for j in range(n + 1)] for i in range(n + 1)]; m.grade("cushion", G, "almofada", fora=(0, 8, 0))
    b = [];  [b.append([W * x * (1 - .085 * cos(y * PI / 2)), 8 + H * y * (1 - .1 * cos(x * PI / 2)), 0]) for x, y in [(-1 + 2 * k / 9, -1) for k in range(9)] + [(1, -1 + 2 * k / 9) for k in range(9)] + [(1 - 2 * k / 9, 1) for k in range(9)] + [(-1, 1 - 2 * k / 9) for k in range(10)]]; m.tubo("cushion", b, .5, "ouro", 6, (1, 6), True, sobe=(0, 0, 1)); m.esfera("cushion", 1, "gema", (0, 8, -3.35), 10, 6, estica=(1, 1, .5)); m.esfera("cushion", 1, "gema", (0, 8, 3.35), 10, 6, estica=(1, 1, .5))
    for nm, x, y in (("tl", -1, 1), ("tr", 1, 1), ("bl", -1, -1), ("br", 1, -1)):
        px, py = x * W, 8 + y * H; m.osso("tassel_" + nm, (px, py, 0), "cushion"); m.esfera("tassel_" + nm, .95, "ouro", (px + x * .5, py - .3, 0), 8, 6); m.torno("tassel_" + nm, [(.35, -1), (.95, -2), (1.15, -4.8), (.9, -5)], "luzo" if 0 else "verde", (px + x * .5, py, 0), "y", 8, (2, 1))
    return m.salva("king_pillow.geo")
def flor(A):
    m = Modelo("njking_flor_tempo", A, (10, 10, 3)); m.osso("root"); m.osso("haste", (0, 0, 0), "root"); P = [[3 * sen(t * 2.6), 58 * t, 3 * sen(t * PI) + 1.5] for t in np.linspace(0, 1, 14)]; m.tubo("haste", P, [2.9 - 1.1 * t for t in np.linspace(0, 1, 14)], "haste", 10, (1, 3), sobe=(0, 0, 1))
    for i in range(7): t = 2 * PI * i / 7; m.tubo("haste", [[0, 3, 0], [6 * cos(t), 2.6, 6 * sen(t)], [12 * cos(t), .4, 12 * sen(t)], [16 * cos(t), -1.5, 16 * sen(t)]], [1.7, 1.2, .8, .2], "cabo", 6)
    for n, sx, y in (("folha_dir", 1, 16), ("folha_esq", -1, 27)):
        m.osso(n, (sx * 2, y, 1), "root", (0, sx * 12, -sx * 24)); m.grade(n, [[[sx * (2 + 21 * t), y + 3.4 * sen(t * PI) - 1.3 * (1 - abs(k)) * sen(t * PI), 1 + k * 5.6 * sen(min(1, t * 1.08) * PI) ** .75] for k in (-1, -.5, 0, .5, 1)] for t in np.linspace(0, 1, 9)], "folha")
    y = 60; m.osso("cabeca", (0, y, 0), "root", (0, 0, 0)); m.osso("disco", (0, y, -2.4), "cabeca")
    for camada, (np_, r0, r1, larg, z, ab) in enumerate(((14, 12, 31, 4.6, -.4, 4), (14, 11, 26, 4.2, -1.8, 7.5))):
        for i in range(np_):
            t = 2 * PI * (i + camada * .5) / np_; q = lambda r, l, zz: [r * cos(t) - l * sen(t), y + r * sen(t) + l * cos(t), zz]; nome = f"petala_{camada}_{i}"; m.osso(nome, q(r0, 0, z), "cabeca")
            m.grade(nome, [[q(r0 + (r1 - r0) * v, k * larg * (sen(max(.06, v) ** .62 * PI) ** .6 if v < 1 else 0), z - ab * v * v + 1.3 * abs(k) * sen(v * PI)) for v in np.linspace(0, 1, 7)] for k in (-1, 0, 1)], "petala")
    m.torno("cabeca", [(.1, 3.4), (8, 3), (13, 1.2), (13.6, -.6), (12.4, -2)], "folha", (0, y, 0), "z", 20, (3, 1)); m.torno("cabeca", [(13.4, -1), (13.8, -2.6), (12.6, -3.4), (11.6, -2.6)], "ouro", (0, y, 0), "z", 28, (4, 1))
    G = [[[-r * cos(2 * PI * (i % 24) / 24), y + r * sen(2 * PI * (i % 24) / 24), -2.5] for r in (0, 6, 12)] for i in range(25)]; b0 = m.o["disco"].setdefault("poly_mesh", {"normalized_uvs": True, "positions": [], "normals": [[0, 0, -1]], "uvs": [], "polys": []})
    for i in range(24):
        f = []
        for a, r in ((i, 0), (i + 1, 12), (i, 12), (i, 0)): t = 2 * PI * a / 24; b0["positions"].append([round(r * cos(t), 3), round(y + r * sen(t), 3), -2.5]); b0["uvs"].append(A.uv("relogio", .5 - r / 24 * cos(t), .5 - r / 24 * sen(t))); f.append([len(b0["positions"]) - 1, 0, len(b0["uvs"]) - 1])
        b0["polys"].append(f)
    for n, comp, r, z, cel in (("ponteiro_min", 10, .55, -3.6, "cabo"), ("ponteiro_hora", 6.6, .8, -4.3, "ouro")): m.osso(n, (0, y, z), "disco"); m.tubo(n, [[0, y - 1.8, z], [0, y, z], [0, y + comp * .7, z], [0, y + comp * .78, z], [0, y + comp, z]], [r * .6, r, r * .7, r * 1.9, .05], cel, 6, chato=.5, sobe=(0, 0, 1))
    m.esfera("disco", 1.5, "gema", (0, y, -4.4), 12, 8, estica=(1, 1, .7)); return m.salva("king_flor_tempo.geo")

def corpo(m): m.osso("root"); m.osso("waist", (0, 12, 0), "root"); m.osso("body", (0, 24, 0), "waist"); m.osso("head", (0, 24, 0), "body")
def cachecol(A, ident, asa):
    """cachecol tricotado no rosto; asa: None, 1 (nascentes) ou 2 (completas)"""
    m = Modelo(ident, A, (14, 8, 1.6) if asa else (4, 4, 1.6)); corpo(m); m.osso("cachecol", (0, 24, 0), "head"); n = 36
    def volta(y0, rx, rz, r, inc, fase, ch):    # laço que abraça a cabeça quadrada (superelipse)
        P, R = [], []
        for i in range(n + 1):
            t = 2 * PI * (i % n) / n; c, s = cos(t), sen(t); k = (abs(c) ** 4.5 + abs(s) ** 4.5) ** (-1 / 4.5); P.append([rx * k * c, y0 - inc * s + .22 * sen(t * 3 + fase), rz * k * s]); R.append(r * (1 + .1 * sen(t * 5 + fase)))
        m.tubo("cachecol", P, R, "la", 10, (2, 9), True, ch, sobe=(0, 1, 0))
    volta(24.35, 4.75, 4.7, 1.15, .5, 0, 1.25); volta(25.9, 4.62, 4.55, .98, .35, 2, 1.3); volta(23.1, 5.15, 4.1, 1.05, .2, 4, 1.05)
    m.esfera("cachecol", 1.5, "la", (2.7, 23.6, 4.9), 12, 8, (2, 2), (1.15, .95, .9))
    for k, (x, comp, ry) in enumerate(((3.4, 4, 5), (1.5, 3, -5))):   # pontas nas costas
        pai = "body"; y = 23.6
        for j in range(comp): nm = f"ponta{k}{j}"; m.osso(nm, (x, y, 4.6 + .2 * k), pai, (0, 0, 0) if j else (6, ry, -ry * .6)); pai = nm; w = 1.45 + .12 * j; m.torno(nm, [(.9 if j == 0 else 1, .3), (1, 0), (1.03, -1.8), (1, -3.7)], "la", (x, y, 4.6 + .2 * k), "y", 10, (2, 1), (w, .55)); y -= 3.5
        for q in range(5): m.torno(pai, [(.22, 0), (.26, -1.4), (.05, -2)], "la", (x + (q - 2) * .66, y - .1, 4.6 + .2 * k), "y", 5)
    if asa:
        F = 1.0 if asa == 2 else .56
        for lado, sx in (("e", 1), ("d", -1)):
            for par, (cel, w, h, y0, x0, inc, yaw) in enumerate((("asa_cima", 34, 30, 20.4, 1.2, 6, 24), ("asa_baixo", 25, 28, 18.8, 1.2, -4, 32))):
                w, h = w * F, h * F; nm = f"asa{par}_{lado}"; piv = (sx * x0, y0, 2.6); m.osso(nm, piv, "body", (0, -sx * yaw, sx * inc)); nu, nv = 8, 6; y1 = y0 - h * (.05 if par == 0 else .92)
                for metade in range(2):      # meia asa interna + ponta com dobra própria
                    o = nm if metade == 0 else nm + "p"
                    if metade: m.osso(o, (sx * (x0 + w * .5), y0 + (h * .3 if par == 0 else -h * .3), 2.6 + 1.95 * F + par * .5), nm)
                    G = [[[sx * (x0 + w * (metade * .5 + i / nu * .5)), y1 + h * (1 - j / nv), 2.6 + 2.6 * F * sen((metade * .5 + i / nu * .5) * PI) * (1 - .5 * j / nv) + par * .5 + .35 * sen(j * 1.4)] for j in range(nv + 1)] for i in range(nu + 1)]; m.grade(o, G, (cel, metade))
            m.osso(f"raiz_{lado}", (sx * 1.2, 20, 2.4), "body"); m.esfera(f"raiz_{lado}", 1.15 * (F + .25), "gemaa", (sx * 1.4, 19.8, 2.9), 10, 6, estica=(1, 1.3, .6))
    return m.salva()
class AtlasAsa(Atlas):
    """células de asa podem ser lidas em metades: ('asa', 0) e ('asa', 1)"""
    def uv(s, nome, u, v): return super().uv(nome[0], nome[1] * .5 + u * .5, v) if isinstance(nome, tuple) else super().uv(nome, u, v)
def atlas_cachecol(tipo):
    a = AtlasAsa(512); a.poe("la", trico(96, 96, (18, 110, 54), (112, 222, 118), 21, 6)); a.poe("gemaa", gema(48, 48, (120, 255, 190), 30)); a.poe("luza", brilho(48, 48, (190, 255, 150) if tipo == 1 else (255, 226, 120)))
    if tipo: cs = ((196, 255, 190), (72, 206, 140), (32, 150, 150), (214, 255, 160)) if tipo == 1 else ((255, 244, 178), (96, 226, 150), (38, 132, 196), (255, 226, 120)); a.x, a.y, a.h = 0, 100, 0; a.poe("asa_cima", pinta_asa(256, *cs, 5, "cima")); a.poe("asa_baixo", pinta_asa(256, *cs, 6, "baixo"))
    return a

def gera():
    A = atlas_king(0); A.salva("nj7p/king"); atlas_king(1).salva("nj7p/king_evo"); q = dict(lanca=lanca(A, "spear_guardian", 0), adaga=adaga(A), fossil=fossil(A), esfera=esfera(A), travesseiro=travesseiro(A), flor=flor(A))
    for t, n in ((None, "cachecol"), (1, "cachecol_asas"), (2, "cachecol_rei")): a = atlas_cachecol(t); a.salva("nj7p/" + n); q[n] = cachecol(a, "nj7p." + n, t)
    return q
if __name__ == "__main__": print(gera())
