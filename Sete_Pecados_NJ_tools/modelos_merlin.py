"""Modelos da Merlin (Pecado da Gula): chapéu, forma Infinity, Aldan e as peças das magias."""
from malha import *
from modelos_king import corpo

def disco(m, osso, r0, r1, y, cel, seg=32):
    """anel deitado que lê a textura redonda inteira (runas); a face é vista dos dois lados"""
    b = m.o[osso].setdefault("poly_mesh", {"normalized_uvs": True, "positions": [], "normals": [], "uvs": [], "polys": []}); b["normals"].append([0, 1, 0]); n = len(b["normals"]) - 1
    def pt(r, i, R): t = 2 * PI * i / seg; b["positions"].append([round(r * cos(t), 3), y, round(r * sen(t), 3)]); b["uvs"].append(m.a.uv(cel, .5 + r / R * .5 * cos(t), .5 + r / R * .5 * sen(t))); return [len(b["positions"]) - 1, n, len(b["uvs"]) - 1]
    for i in range(seg): b["polys"].append([pt(r0, i, m.R), pt(r0, i + 1, m.R), pt(r1, i + 1, m.R), pt(r1, i, m.R)]); m.q += 1

def atlas_chapeu(inf):
    a = Atlas(512); a.poe("pano", pano(128, 192, (74, 40, 118) if not inf else (40, 22, 92), 1)); a.poe("aba", cosmos(128, 192, (30, 14, 58), (92, 40, 150), (190, 70, 170), 2, .012, 150 if not inf else 60)); a.poe("fora", pano(128, 128, (58, 30, 96), 3, 4, .7) if not inf else cosmos(128, 128, (12, 8, 40), (56, 40, 170), (210, 80, 190), 4, .02, 40))
    a.poe("ouro", metal(48, 96, (238, 186, 74), 5)); a.poe("fili", filigrana(64, 192, (255, 214, 110), (62, 20, 92), 6)); a.poe("gema", gema(64, 64, (226, 70, 200))); a.poe("luz", brilho(48, 48, (214, 130, 255))); a.poe("luzo", brilho(48, 48, (255, 216, 120))); a.poe("cristal", cristal(64, 64, (150, 80, 230), (246, 220, 255), 7))
    a.poe("manto", cosmos(160, 192, (16, 8, 44), (70, 34, 160), (206, 66, 176), 8, .016, 60)); return a
def chapeu(A, ident, inf):
    m = Modelo(ident, A, (6, 5, 1.6)); corpo(m); m.osso("chapeu", (0, 31, 0), "head", (-7, 0, 4)); c = "chapeu"; ab = lambda t, r: (.95 * cos(t * 2 + .6) + .5 * sen(t * 3)) * max(0, (r - 5) / 6) ** 1.4
    m.torno(c, [(4.9, 31.35), (7.5, 31.0), (10.2, 30.75), (11.6, 31.0)], "fora", (0, 0, 0), "y", 32, (3, 1), onda=ab); m.torno(c, [(4.6, 31.0), (7.5, 30.7), (10.2, 30.45), (11.6, 30.95)], "aba", (0, 0, 0), "y", 32, (2, 1), onda=ab)
    m.tubo(c, [[11.65 * cos(t), 31 + ab(t, 11.65), 11.65 * sen(t)] for t in np.linspace(0, 2 * PI, 41)], .26, "ouro", 6, (6, 1), True)
    # copa torta com dobras de tecido
    P = [(0, 30.8, 0, 5.05), (0, 32.6, .1, 4.95), (.1, 34.6, .4, 4.35), (.3, 36.6, .9, 3.6), (.8, 38.5, 1.8, 2.85), (1.7, 40.1, 3.1, 2.1), (2.9, 41.1, 4.8, 1.45), (4.1, 41.2, 6.5, .85), (4.9, 40.4, 7.8, .35), (5.1, 39.6, 8.4, .02)]
    G = [];  s_ = 20
    C = np.array([p[:3] for p in P], float); T = np.gradient(C, axis=0)
    for i, p in enumerate(P):
        t = T[i] / np.linalg.norm(T[i]); r_ = np.array([1, 0, 0.]) - t * t[0]; r_ /= np.linalg.norm(r_); f = np.cross(t, r_); G.append([C[i] + p[3] * (1 + .055 * sen(3 * a + i * 1.7) * (i > 1)) * (r_ * cos(a) + f * sen(a)) for a in [2 * PI * (k % s_) / s_ for k in range(s_ + 1)]])
    G = np.array(G); ce = C.mean(0); m.grade(c, G.transpose(1, 0, 2), "pano", rep=(2, 1)); N = m.o[c]["poly_mesh"]
    k0 = len(N["normals"]) - 4 * s_ * (len(P) - 1); k = k0
    for a in range(s_):      # normais para fora do eixo da copa
        for i in range(len(P) - 1):
            for (x, y) in ((a, i), (a + 1, i), (a + 1, i + 1), (a, i + 1)):
                if np.dot(N["normals"][k], G[y, x] - C[y]) < 0: N["normals"][k] = [-q for q in N["normals"][k]]
                k += 1
    m.torno(c, [(5.12, 31.2), (5.3, 31.4), (5.2, 33.1), (5.0, 33.3)], "fili", (0, 0, 0), "y", 24, (3, 1)); [m.tubo(c, [[r * cos(t), h, r * sen(t)] for t in np.linspace(0, 2 * PI, 29)], .2, "ouro", 5, (4, 1), True) for r, h in ((5.3, 31.35), (5.15, 33.2))]
    m.esfera(c, 1.05, "gema", (0, 32.4, -5.3), 14, 8, estica=(1, 1.15, .6)); m.tubo(c, [[1.15 * cos(t), 32.4 + 1.3 * sen(t), -5.35] for t in np.linspace(0, 2 * PI, 21)], .24, "ouro", 6, fecha=True, sobe=(0, 0, 1))
    for sx in (1, -1): m.tubo(c, [[sx * (1.2 + 2.6 * t), 32.4 + 1.7 * sen(t * PI) * .7, -5.3 + 1.6 * t * t] for t in np.linspace(0, 1, 8)], [.3 * (1 - j / 8) + .04 for j in range(8)], "ouro", 5)
    m.osso("pingente", (5.1, 39.8, 8.3), c); m.tubo("pingente", [[5.1, 39.8, 8.3], [5.1, 38.4, 8.3]], .09, "ouro", 4); m.cristal("pingente", (5.1, 38.5, 8.3), (5.1, 35.9, 8.3), .62, "cristal", 6, .4)
    if inf:
        m.osso("halo", (0, 27, 9), "body"); 
        for r, w, g in ((13, .34, "luzo"), (11.4, .2, "luz")): m.tubo("halo", [[r * cos(t), 27 + r * sen(t), 9] for t in np.linspace(0, 2 * PI, 49)], w, g, 6, fecha=True, sobe=(0, 0, 1))
        for i in range(12): t = 2 * PI * i / 12; q = np.array([cos(t), sen(t), 0]); o = np.array([0, 27, 9.]); m.cristal("halo", o + q * 12.6, o + q * (17.5 if i % 3 == 0 else 15), .8 if i % 3 == 0 else .5, "cristal" if i % 3 == 0 else "luz", 4, .35)
        m.osso("infinito", (0, 27, 9), "body"); m.tubo("infinito", [[7.6 * cos(t) / (1 + sen(t) ** 2), 27 + 7.6 * sen(t) * cos(t) / (1 + sen(t) ** 2), 9.2] for t in np.linspace(0, 2 * PI, 61)], [.42 + .22 * cos(t * 2) for t in np.linspace(0, 2 * PI, 61)], "luz", 6, fecha=True, sobe=(0, 0, 1))
        larg = lambda v: 5.0 + 4.2 * v       # manto em três dobras
        for k in range(3):
            y0, y1 = 24.2 - k * 7.4, 24.2 - (k + 1) * 7.4; n = f"manto{k}"; m.osso(n, (0, y0, 2.4 + k * .35), f"manto{k-1}" if k else "body"); f = lambda u, v: [larg((k + v) / 3) * u, y0 + (y1 - y0) * v + (.9 * abs(u) ** 2 if k == 2 and v == 1 else 0), 2.5 + (k + v) * .45 + .55 * (k + v) / 3 * sen(u * 9)]; m.grade(n, [[f(u, v) for v in (0, .5, 1)] for u in np.linspace(-1, 1, 17)], "manto")
            m.tubo(n, [f(u, 1) for u in np.linspace(-1, 1, 17)], .16, "ouro", 4) if k == 2 else None
        for sx in (1, -1): m.torno("body", [(1.9, 0), (2.5, .5), (2.2, 1.2), (.05, 1.7)], "fili", (sx * 5.4, 23.4, 0), "y", 12, (1, 1), (1.05, 1.1)); m.esfera("body", .7, "gema", (sx * 3.6, 22.6, -2.5), 10, 6, estica=(1, 1, .6))
        m.tubo("body", [[-3.6, 22.6, -2.6], [-1.6, 21.7, -2.9], [0, 21.4, -3], [1.6, 21.7, -2.9], [3.6, 22.6, -2.6]], .22, "ouro", 5)
    return m.salva()

def atlas_aldan():
    a = Atlas(256); a.poe("cosmos", cosmos(96, 160, (26, 10, 66), (110, 50, 210), (232, 96, 200), 11, .02, 30)); a.poe("ouro", metal(48, 64, (244, 196, 86), 12)); a.poe("fili", filigrana(48, 128, (255, 218, 120), (70, 22, 104), 13)); a.poe("luz", brilho(48, 48, (206, 120, 255))); a.poe("luzo", brilho(48, 48, (255, 216, 120))); a.poe("cristal", cristal(48, 48, (168, 86, 240), (250, 226, 255), 14)); a.poe("casca", trama(96, 160, (222, 150, 255), 5)); return a
def aldan(A, ident, mao):
    """Morning Star Aldan: globo com nebulosa por dentro, casca rendada e três arcos de ouro"""
    m = Modelo(ident, A, (3, 3, .5)); y = 8; m.osso("root")
    if mao: corpo(m); m.osso("rightArm", (-5, 22, 0), "body"); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); x, y, z, pai = -6, 13, 0, "pose"
    else: x, z, pai = 0, 0, "root"
    c = (x, y, z); O = np.array(c, float); m.osso("orb", c, pai); m.esfera("orb", 3.5, "cosmos", c, 22, 12); m.osso("casca", c, pai); m.esfera("casca", 3.95, "casca", c, 20, 10, (2, 1))
    for i, (r, w, cel, rot) in enumerate(((5.3, .34, "fili", (18, 0, 12)), (6.2, .26, "ouro", (74, 0, -20)), (7.0, .16, "luzo", (40, 0, 58)))):
        n = f"arco{i}"; m.osso(n + "p", c, pai, rot); m.osso(n, c, n + "p"); m.tubo(n, [[x + r * cos(t), y, z + r * sen(t)] for t in np.linspace(0, 2 * PI, 41)], w, cel, 6, (3, 1), True, 1.5)
        for k in range(4 - i): t = 2 * PI * k / (4 - i); q = np.array([cos(t), 0, sen(t)]); m.cristal(n, O + q * (r - .5), O + q * (r + 1.7 - i * .3), .55, "cristal" if k % 2 == 0 else "ouro", 4, .4)
    m.osso("estrela", c, pai)
    for q in ((0, 1, 0), (0, -1, 0)): q = np.array(q, float); m.cristal("estrela", O + q * 3.4, O + q * 7.8, .8, "ouro", 4, .22); m.cristal("estrela", O + q * 3.6, O + q * 5.6, 1.15, "cristal", 5, .25)
    return m.salva()
def trama(h, w, cor, n=6):
    """rede luminosa de hexágonos/losangos: o resto é furo"""
    S = 4; m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m); p = w * S / n
    for i in range(-1, n + 1):
        for j in range(-1, int(h * S / (p * .86)) + 2):
            cx, cy = (i + .5 * (j % 2) + .5) * p, j * p * .86; P = [(cx + p * .5 * cos(a), cy + p * .5 * sen(a)) for a in np.linspace(PI / 6, 2 * PI + PI / 6, 7)]; d.line(P, fill=255, width=S * 2); d.ellipse([cx - S * 1.3, cy - S * 1.3, cx + S * 1.3, cy + S * 1.3], fill=255) if (i + j) % 3 == 0 else None
    k = np.asarray(m.resize((w, h), Image.LANCZOS), float) / 255; return rgba(mistura(cor, (255, 255, 255), k * .8), np.where(k > .3, LUZ, 0))

CORES = dict(roxo=((190, 70, 255), (246, 214, 255)), fogo=((255, 96, 20), (255, 236, 150)), gelo=((70, 170, 255), (230, 250, 255)), raio=((255, 206, 40), (255, 253, 214)), veneno=((104, 210, 40), (230, 255, 150)), sangue=((224, 24, 64), (255, 190, 190)),
    terra=((128, 92, 62), (196, 160, 118)), treva=((34, 8, 52), (168, 70, 240)), luz=((255, 206, 110), (255, 252, 236)), rosa=((255, 70, 170), (255, 220, 242)), sol=((255, 120, 10), (255, 240, 150)))
def atlas_terra():
    """mesmas células da magia, em pedra e areia: nada brilha"""
    a = Atlas(256); T = lambda h, w, c, s: osso_tex(h, w, c, s); a.poe("luz", T(48, 48, (206, 168, 126), 31)); a.poe("nucleo", T(48, 48, (232, 204, 164), 32)); a.poe("cristal", T(64, 64, (178, 156, 138), 33)); a.poe("casca", T(64, 96, (160, 130, 100), 34)); a.poe("trama", T(128, 128, (168, 142, 116), 35)); a.poe("nebula", T(96, 128, (170, 130, 92), 36))
    n = ruido(64, 128, 37); u, v = uvg(64, 128); f = np.abs(((u * 2 + v * 1.2 + n * .9) % .5) - .25) < .1 + .06 * n; a.poe("fluxo", rgba(mistura((150, 112, 70), (224, 190, 132), n * 1.5 - .2), np.where(f, 255, 0))); a.poe("escama", T(64, 64, (150, 124, 102), 38)); a.poe("ouro", metal(48, 64, (150, 140, 130), 24)); return a
def atlas_magia(cor):
    if cor == "terra": return atlas_terra()
    c, l = CORES[cor]; a = Atlas(256); e = tuple(int(q * .35) for q in c); a.poe("luz", brilho(48, 48, c, l)); a.poe("nucleo", brilho(48, 48, l, (255, 255, 255))); a.poe("cristal", cristal(64, 64, c, l, 21, 50)); a.poe("casca", trama(64, 96, l, 4)); a.poe("trama", trama(128, 128, c, 7)); a.poe("nebula", cosmos(96, 128, e, c, l, 22, .01, 26))
    n = ruido(64, 128, 23, 6); u, v = uvg(64, 128); f = np.abs(((u * 2 + v * 1.2 + n * .9) % .5) - .25) < .07 + .06 * n; a.poe("fluxo", rgba(mistura(c, l, n * 1.5 - .2), np.where(f, LUZ, 0)))
    y, x = np.mgrid[0:64, 0:64].astype(float); r = np.hypot(((x + (y // 8 % 2) * 4) % 8) - 4, y % 8) / 6; a.poe("escama", rgba(mistura(l, e, r * 1.2), 60)); a.poe("ouro", metal(48, 64, (240, 190, 80), 24)); return a

def circulo(A):
    m = Modelo("nj7p.circulo", A, (12, 12, 0)); m.R = 24; m.osso("root"); m.osso("pose", (0, 0, 0), "root"); m.osso("fora", (0, 0, 0), "pose"); m.osso("dentro", (0, 0, 0), "pose"); disco(m, "fora", 24 * .735, 24, .3, "c", 40); disco(m, "dentro", 0, 24 * .735, .7, "c", 40); return m.salva()
def selo(A): m = Modelo("nj7p.selo", A, (4, 4, 1)); m.R = 12; m.osso("root"); m.osso("pose", (0, 16, 0), "root", (90, 0, 0)); m.osso("fora", (0, 16, 0), "pose"); m.osso("dentro", (0, 16, 0), "pose"); disco(m, "fora", 12 * .735, 12, 16, "c", 32); disco(m, "dentro", 0, 12 * .735, 16.4, "c", 32); return m.salva()
def cubo(A):
    m = Modelo("nj7p.cubo", A, (8, 8, 2)); m.osso("root"); R = 40; Y = R; m.osso("casca", (0, Y, 0), "root")
    for ax in range(3):
        for s in (1, -1): q = [1, 1, 1]; f = lambda a, b: (lambda v: [v[0], v[1] + Y, v[2]])([s * R if k == ax else (a if k == (ax + 1) % 3 else b) for k in range(3)]); L = (-R, 0, R); m.grade("casca", [[f(a, b) for b in L] for a in L], "trama", facetas=True, rep=(2, 2))
    m.osso("quinas", (0, Y, 0), "root")
    for a in (-1, 1):
        for b in (-1, 1):
            for P in ([[-R, a * R, b * R], [R, a * R, b * R]], [[a * R, -R, b * R], [a * R, R, b * R]], [[a * R, b * R, -R], [a * R, b * R, R]]): m.tubo("quinas", [[p[0], p[1] + Y, p[2]] for p in P], .7, "luz", 4)
            for c in (-1, 1): p = np.array([a * R, b * R + Y, c * R], float); d = np.array([a, b, c]) * 1.; m.cristal("quinas", p - d * 2, p + d * 3, 1.8, "cristal", 5, .4)
    return m.salva()
def caixao(A):
    m = Modelo("nj7p.caixao", A, (5, 5, 1)); m.osso("root"); m.osso("gelo", (0, 0, 0), "root"); g = np.random.default_rng(5)
    for i in range(10): t = 2 * PI * i / 10 + .15; r = 12.5 + g.random() * 2; b = np.array([r * cos(t), -1, r * sen(t)]); m.cristal("gelo", b, b + [-3.6 * cos(t), 25 + g.random() * 14, -3.6 * sen(t)], 2.3 + g.random() * 1.3, "cristal", 6, .7); t += .3; b = np.array([(r + 3) * cos(t), -1, (r + 3) * sen(t)]); m.cristal("gelo", b, b + [3 * cos(t), 8 + g.random() * 6, 3 * sen(t)], 1.6, "cristal", 5, .5)
    for n, y, r in (("aro0", 10, 19), ("aro1", 22, 17.5), ("aro2", 34, 15)):
        m.osso(n, (0, y, 0), "root"); m.tubo(n, [[r * cos(t), y, r * sen(t)] for t in np.linspace(0, 2 * PI, 41)], .4, "ouro" if n == "aro1" else "luz", 5, (4, 1), True, 1.6)
        for i in range(12): t = 2 * PI * i / 12; q = np.array([cos(t), 0, sen(t)]); o = np.array([0, y, 0.]); m.cristal(n, o + q * (r - 1.6), o + q * (r + (2.4 if i % 3 == 0 else 1.1)), .6 if i % 3 == 0 else .35, "luz", 4, .5)
    return m.salva()
def esfera(A):
    m = Modelo("nj7p.esfera", A, (3, 3, .5)); m.osso("root"); c = (0, 8, 0); m.osso("orb", c, "root"); m.esfera("orb", 3, "nebula", c, 18, 10); m.osso("casca", c, "root"); m.esfera("casca", 4, "casca", c, 16, 8, (2, 1)); O = np.array(c, float)
    for i in range(3):
        n = f"arco{i}"; m.osso(n + "p", c, "root", (i * 60, 0, i * 48 + 15)); m.osso(n, c, n + "p"); m.tubo(n, [[5.2 * cos(t), 8, 5.2 * sen(t)] for t in np.linspace(i, i + 3.6, 16)], [.55 * sen(PI * j / 15) + .03 for j in range(16)], "luz", 5)
    for i in range(6): t = i * 2.4; h = 1 - 2 * (i + .5) / 6; r = math.sqrt(1 - h * h); q = np.array([r * cos(t), h, r * sen(t)]); m.cristal("casca", O + q * 3.6, O + q * 6.3, .6, "cristal", 5, .3)
    return m.salva()
def agulha(A):
    m = Modelo("nj7p.agulha", A, (3, 2, .5)); m.osso("root"); m.osso("pose", (0, 8, 0), "root"); m.osso("corpo", (0, 8, 0), "pose"); O = (0, 8, 0); m.lamina("corpo", [(9, .02, .02), (2, 1, .5), (0, 1.5, .8), (-14, .02, .02)], "cristal", O); m.lamina("corpo", [(6, .02, .02), (0, .5, 1.3), (-16, .02, .02)], "nucleo", O)
    for k in range(2): m.tubo("corpo", [[(2.2 - j * .06) * cos(j * .7 + k * PI), 8 + (2.2 - j * .06) * sen(j * .7 + k * PI), -9 + j * .8] for j in range(24)], [.24 * sen(PI * j / 23) + .02 for j in range(24)], "luz", 4)
    return m.salva()
def raio(A):
    """1 bloco de comprimento para -z; a animação estica em z"""
    m = Modelo("nj7p.raio", A, (4, 4, .5)); m.osso("root"); m.osso("pose", (0, 8, 0), "root"); m.osso("feixe", (0, 8, 0), "pose"); O = (0, 8, 0); m.torno("feixe", [(2, 0), (2, -16)], "nucleo", O, "z", 12); m.osso("fluxo", (0, 8, 0), "feixe"); m.torno("fluxo", [(4, 0), (4, -16)], "fluxo", O, "z", 14, (2, 1)); m.osso("espiral", (0, 8, 0), "feixe")
    for k in range(3): m.tubo("espiral", [[5 * cos(k * 2.094 + t * 2 * PI), 8 + 5 * sen(k * 2.094 + t * 2 * PI), -16 * t] for t in np.linspace(0, 1, 17)], .42, "luz", 4)
    m.osso("boca", (0, 8, 0), "pose"); m.esfera("boca", 5, "nebula", O, 16, 8); m.esfera("boca", 6.4, "casca", O, 14, 8, (2, 1)); return m.salva()
def gelo(A):
    m = Modelo("nj7p.gelo", A, (6, 6, 1.5)); m.osso("root"); g = np.random.default_rng(9)
    for k, (n, r, h, w) in enumerate(((1, 0, 58, 6), (6, 8, 38, 4.2), (9, 16, 22, 3.2), (11, 23, 11, 2.2))):
        m.osso(f"anel{k}", (0, 0, 0), "root")
        for i in range(n): t = 2 * PI * i / n + k; b = np.array([r * cos(t), -2, r * sen(t)]); a = h * (.8 + .4 * g.random()); m.cristal(f"anel{k}", b, b + [cos(t) * a * .16 * (k > 0), a, sen(t) * a * .16 * (k > 0)], w, "cristal", 6, .55)
    return m.salva()
def tornado(A):
    m = Modelo("nj7p.tornado", A, (7, 8, 3)); m.osso("root")
    for i in range(8):
        y = 3 + i * 8.5; r = 4 + i ** 1.35 * 1.75; n = f"volta{i}"; m.osso(n, (0, y, 0), "root", (4 * sen(i * 2), 0, 4 * cos(i * 2))); m.torno(n, [(r * .8, y - 4.6), (r, y), (r * 1.16, y + 4.6)], "fluxo", (0, 0, 0), "y", 18, (2, 1)); m.tubo(n, [[r * 1.12 * cos(t), y + t * .7, r * 1.12 * sen(t)] for t in np.linspace(0, 5, 20)], [.7 * sen(PI * j / 19) + .02 for j in range(20)], "luz", 5)
    return m.salva()
def dragao(A):
    m = Modelo("nj7p.dragao", A, (9, 5, .5)); y = 8; m.osso("root"); m.osso("pose", (0, y, 0), "root"); m.osso("cabeca", (0, y, 0), "pose"); O = (0, y, 0); c = "cabeca"
    m.torno(c, [(3.4, 4), (4.6, 0), (4.4, -5), (3, -10), (2.2, -14), (.1, -16)], "escama", (0, y + .8, 0), "z", 14, (2, 2), (1, .74)); m.osso("queixo", (0, y - 1.4, -1), c, (24, 0, 0)); m.torno("queixo", [(2.6, 1), (3, -4), (1.7, -11), (.1, -13)], "escama", (0, y - 2, 0), "z", 12, (1, 1), (1, .42))
    for sx in (1, -1):
        m.esfera(c, .95, "nucleo", (sx * 3.3, y + 2.7, -5), 10, 6); m.tubo(c, [[sx * (2.4 + 3.5 * t), y + 3.4 + 7 * t - 2 * t * t, 1 + 13 * t] for t in np.linspace(0, 1, 9)], [1.1 * (1 - j / 8) + .03 for j in range(9)], "ouro", 7); m.tubo(c, [[sx * (2 + 4 * sen(t * 2.4)), y - .4 + 2 * sen(t * 5), -13 + 22 * t] for t in np.linspace(0, 1, 14)], [.34 * (1 - j / 14) + .03 for j in range(14)], "luz", 5)
        for k in range(4): z = -5 - k * 2.6; m.cristal(c, (sx * (2.9 - k * .35), y - .4, z), (sx * (2.7 - k * .35), y - 2.7, z - .5), .42, "nucleo", 4); m.tubo(c, [[sx * 3.6, y + 1 - k, 2], [sx * (7 - k), y + 2.4 - k * 2, 6 + k]], [.7, .03], "cristal", 5)
    pai = c
    for i in range(9):
        z = 3 + i * 8.2; n = f"seg{i}"; m.osso(n, (0, y, z), pai); pai = n; r0, r1 = 3.9 * (1 - i / 9.6), 3.9 * (1 - (i + 1) / 9.6); m.torno(n, [(r0, z - 1.4), (r0 * 1.06, z + 3), (max(.05, r1), z + 8.6)], "escama", O, "z", 12, (2, 1)); m.cristal(n, (0, y + r0 * .8, z + 2), (0, y + r0 + 3.4, z + 6), r0 * .32, "luz", 4, .3); m.torno(n, [(r0 * 1.35, z + 6), (r0 * 1.35, z - 1)], "fluxo", O, "z", 10, (1, 1))
    return m.salva()

def gera():
    q = {}
    for inf, n in ((0, "chapeu"), (1, "chapeu_infinity")): a = atlas_chapeu(inf); a.salva("nj7p/" + n); q[n] = chapeu(a, "nj7p." + n, inf)
    a = atlas_aldan(); a.salva("nj7p/aldan"); q["aldan"] = aldan(a, "nj7p.aldan", 0); q["aldan_mao"] = aldan(a, "nj7p.aldan_mao", 1)
    for c in CORES: A = atlas_magia(c); A.salva("nj7p/magia_" + c); A6 = A if c == "sangue" else (A6 if c in list(CORES)[6:] else None)
    for i, (cor, claro, modo) in enumerate((((178, 70, 255), (255, 230, 255), 0), ((255, 190, 50), (255, 252, 214), 1), ((60, 220, 120), (236, 255, 214), 2), ((232, 26, 60), (255, 206, 206), 3), ((60, 160, 255), (230, 250, 255), 0), ((255, 196, 80), (255, 252, 230), 4), ((255, 120, 10), (255, 244, 170), 5), ((255, 70, 170), (255, 226, 244), 0), ((214, 130, 50), (255, 226, 170), 6), ((110, 24, 180), (220, 150, 255), 3))): C = Atlas(256); C.poe("c", runas(256, cor, claro, modo)); C.salva(f"nj7p/circulo{i}")
    q["circulo"] = circulo(C); q["selo"] = selo(C)
    for f in (cubo, caixao, esfera, agulha, raio, gelo, tornado, dragao): q[f.__name__] = f(A6)
    return q
if __name__ == "__main__": print(gera())
