"""Os seis heróis originais do NJ: Serra, Zênite, Cinzal, Ciro, Íris e Aurora. Cabeças/formas, armas e roupas, tudo desenhado para este mod."""
from malha import *
from modelos_king import corpo
from modelos_cabecas import membros, tinta, calota, mecha, espeto, cadeia, anel, asas, pele_corpo, carnes, MOVE, V
from modelos_armas import nova, P, fundo
from modelos_trajes import Tela, traje, tubo_corpo, gola, saia, capa, ombreira, cano, punho_, clar
PEDRA, MUSGO, GEODO = (112, 118, 128), (74, 120, 78), (60, 214, 200)
COBRE, SOLC, TURQ = (176, 98, 58), (255, 150, 30), (30, 150, 160)
def pinta(a, T): [a.poe(k, T.A[y:y + h, x:x + w]) for k, (x, y, w, h) in T.c.items()]
def base(ident, cor, luz, sd, caixa=(5, 5, 1.6), **x): a = tinta(cor, luz, sd, x); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, caixa); corpo(m); return m
def pedra(h, w, sd=0, cor=PEDRA): t = osso_tex(h, w, cor, sd); n = ruido(h, w, sd + 9); t[n > .62, :3] = np.clip(t[n > .62, :3] * .4 + np.array(MUSGO) * .7, 0, 255); return t

# ---------------------------------------------------------------- Serra: tiara de rocha, chifres de montanha e crista de cristal
def serra(ident, geoda):
    m = base(ident, (44, 70, 84), (120, 190, 196), 11, rocha=pedra(64, 64, 4), geo=cristal(64, 32, (20, 130, 130), (170, 255, 240), 3, 150), luzg=brilho(32, 32, GEODO, (230, 255, 250))); h = "head"
    calota(m, h, lambda f, l: 31.6 if f > .5 else 28.4 if f < -.2 else 29.4)
    for i in range(7): z = -3.6 + i * 1.5; m.cristal(h, (0, 32.4, z), ((-1) ** i * .5, 36.4 + 2.6 * sen(i / 6 * PI) + geoda * 2, z + 1.2), 1.15, "geo", 6, .5)
    for s in (1, -1):
        m.tubo(h, [[s * 4.2, 31, .4], [s * 7, 32.2, .8], [s * 8.6, 35, .2], [s * 8, 38.4, -1.4]], [1.9, 1.6, 1.1, .15], "rocha", 7, (2, 1), facetas=True); anel(m, h, (s * 5.8, 31.7, .6), 1.85, .3, "ouro", "x", 14); m.rocha(h, 1.5, "rocha", (s * 4.6, 28.2, .2), 5 + s)
        cadeia(m, h, "tranca" + ("e" if s > 0 else "d"), [(s * 3.2, 29, 4.3), (s * 3.8, 25, 5.4), (s * 3.4, 20.5, 4.8)], lambda t: 1.05 + .28 * math.sin(t * 22), 3, 3)
    for i in range(5): x = -3.6 + i * 1.8; m.rocha(h, 1.15, "rocha", (x, 31.6 + .5 * cos(x * .5), -4.3), i)
    m.cristal(h, (0, 30.6, -4.9), (0, 33.6, -5.2), .9, "luzg", 6, .5)
    if geoda:
        m.osso("orbita", (0, 14, 0), "root"); [m.cristal("orbita", (9 * cos(t), 11 + 3 * sen(t * 2), 9 * sen(t)), (9.4 * cos(t), 17 + 3 * sen(t * 2), 9.4 * sen(t)), 1.3, "geo", 6, .5) for t in np.linspace(0, 2 * PI, 8)[:-1]]; MOVE.setdefault(m.id, []).append(("orbita", "gira", 46))
        membros(m); [m.cristal(o, (x, y, z), (x * 1.35, y + 4.4, z * 1.6), 1.1, "geo", 6, .4) for o, x in (("rightArm", -7), ("leftArm", 7)) for y, z in ((22, 1.4), (20, -1), (17.4, .8))]
    return m.salva()
# ---------------------------------------------------------------- Zênite: cabeça raspada, barba trançada e diadema solar; de dia vira uma muralha de músculo
def zenite(ident, fase):
    P_ = (150, 92, 60); m = base(ident, (70, 34, 26), (186, 92, 50), 21, (7, 6, 1.6), cobre=metal(48, 64, COBRE, 4), sol=brilho(48, 48, (255, 110, 10), (255, 246, 170)), pele=rgba(np.array(P_, float) * (.86 + ruido(64, 64, 5) * .3)[..., None]), veia=rgba(np.ones((16, 16, 3)) * (255, 170, 60), LUZ), turq=pano(48, 64, TURQ, 3)); h = "head"
    anel(m, h, (0, 31, 0), 5.1, .55, "cobre", "y", 28); m.esfera(h, 1, "sol", (0, 31.2, -5.2), 12, 8, estica=(1, 1, .6))
    for i in range(7): t = -PI / 2 + (i - 3) * .36; b = V(5.1 * cos(t), 31.3, 5.1 * sen(t)); m.cristal(h, b, b + V(cos(t) * .9, 3.4 - abs(i - 3) * .7, sen(t) * .9), .55, "cobre" if fase == 0 else "sol", 4, .3)
    for i, x in enumerate((-3, -1.5, 0, 1.5, 3)): mecha(m, h, [(x, 26.4, -4.1), (x * .95, 24.6, -5), (x * .6, 22.4 - (2 - abs(i - 2)) * .7, -4.9)], 1.05)
    cadeia(m, h, "barba", [(0, 23.6, -4.9), (0, 21, -5.4), (0, 18.4, -5)], lambda t: .95 + .22 * math.sin(t * 20), 2, 2); [mecha(m, h, [(s * 4.3, 29.4, -.8), (s * 4.7, 27, -1.8), (s * 3.6, 24.8, -4)], .8) for s in (1, -1)]
    if fase:   # torso nu: placas de músculo por cima da pele, com veias de luz
        membros(m); E = lambda o, r, c, e, cel="pele": m.esfera(o, r, cel, c, 14, 10, estica=e)
        E("body", 4, (0, 19.6, .1), (1.42, 1.18, .82)); E("body", 3.4, (0, 14, 0), (1.18, .95, .78))
        for s, L in ((1, "leftArm"), (-1, "rightArm")):
            E("body", 2.7, (s * 2.35, 20.8, -2.3), (1.05, .86, .62)); E("body", 2.3, (s * 2.9, 24, .5), (1.25, .8, .95)); [E("body", 1.02, (s * 1.12, y, -2.75), (1.1, .82, .55)) for y in (17.6, 15.9, 14.2)]; E("body", 2.6, (s * 3.4, 19, 2), (.9, 1.5, .6))
            E(L, 3.3, (s * 6.5, 22.2, 0), (1, .95, 1)); E(L, 2.75, (s * 6.5, 18.6, -.3), (.98, 1.2, 1.02)); E(L, 3.05, (s * 6.1, 15.4, 0), (1, 1.25, 1)); E(L, 2.95, (s * 6, 12.4, 0), (1, .95, 1)); m.tubo(L, [[s * 6.5, 21.4, -3.1], [s * 7.2, 19, -3], [s * 6.2, 16.6, -2.7], [s * 6.8, 13.6, -2.5]], .16, "veia", 4); m.tubo("body", [[s * .4, 22.6, -3.6], [s * 2.8, 21, -4.05], [s * 3.9, 18.6, -3.1]], .15, "veia", 4)
        tubo_corpo(m, 12.4, "cobre", .8, .7); [m.quad("waist", [V(x - 1.1, 12.4, -2.9), V(x + 1.1, 12.4, -2.9), V(x + .9 + .3 * (-1) ** i, 7.4 - (i % 3), -3.3), V(x - .5, 8.6 - (i % 2) * 1.6, -3.2)], "turq") for i, x in enumerate((-3.2, -1.1, 1.1, 3.2))]
    if fase == 2:
        m.osso("coroa", (0, 27, 6), "body"); anel(m, "coroa", (0, 27, 6), 8.4, .5, "sol", "z", 36); [m.cristal("coroa", V(8.6 * cos(t), 27 + 8.6 * sen(t), 6), V((12.4 if i % 2 else 10.8) * cos(t), 27 + (12.4 if i % 2 else 10.8) * sen(t), 6), .8, "sol", 4, .3) for i, t in enumerate(np.linspace(0, 2 * PI, 17)[:-1])]; MOVE.setdefault(m.id, []).append(("coroa", "gira_z", 20))
    return m.salva()
# ---------------------------------------------------------------- Cinzal: capuz de penas cinza e máscara de ave; o corpo renasce do osso
def cinzal(ident, fase):
    C = {k: v for k, v in carnes().items() if fase and k.split("_")[0] == ("ferido" if fase == "braco" else fase)}
    m = base(ident, (58, 62, 74), (170, 176, 190), 31, brasa=brilho(32, 48, (30, 200, 190), (220, 255, 250)), bico=metal(48, 48, (196, 160, 96), 6), oco=osso_tex(32, 32, (232, 222, 196), 2), sangue=carnes()["carne_braco"], membro=carnes()["osso_braco"], **C); h = "head"
    if fase in ("osso", "carne", "ferido"): pele_corpo(m, fase, .16 if fase == "ferido" else .22)
    if fase == "osso": return m.salva()
    calota(m, h, lambda f, l: 30.6 if f > .5 else 24.6)
    for j, (y, n, L) in enumerate(((32.2, 7, 3.6), (30.4, 9, 3.4), (28, 9, 3.2), (25.8, 9, 3))):   # penas em fileiras, para trás
        for i in range(n): t = PI * (i / (n - 1)) * 1.1 - .05 * PI; b = V(4.7 * cos(t), y, 4.7 * sen(t)); espeto(m, h, [(b, V(cos(t) * 1.3, -1.6, sen(t) * 1.3 + 1.2) * L * .5, 1.25)])
    m.tubo(h, [[0, 30.4, -4.3], [0, 29.4, -5.6], [0, 27.8, -7.2], [0, 26.2, -7.4]], [2.6, 2.1, 1.1, .12], "bico", 8, (2, 1), chato=.8); [m.esfera(h, .62, "brasa", (s * 2.1, 28.6, -4.9), 10, 6, estica=(1.3, .8, .6)) for s in (1, -1)]; [m.cristal(h, (s * 2.6, 30.6, -4), (s * 4.6, 34.4, -1.6), .7, "bico", 5, .3) for s in (1, -1)]
    if fase == "braco":   # braço direito arrancado: osso aparecendo e carne crescendo em volta
        membros(m); o = "rightArm"; m.caixa_(o, (-8, 18.4, -2), (4, 5.6, 4), dict.fromkeys("nsewud", "sangue"), .34); m.caixa_(o, (-8, 12, -2), (4, 7, 4), dict.fromkeys("nsewud", "membro"), .22)
        for i in range(5): m.tubo(o, [[-6 + 2.7 * cos(t * 6 + i * 1.26), 19.4 - t * 7.2, 2.7 * sen(t * 6 + i * 1.26)] for t in np.linspace(0, 1, 9)], [.62 * (1 - .85 * t) for t in np.linspace(0, 1, 9)], "sangue", 5)
        m.esfera(o, 1.3, "brasa", (-6, 18.8, 0), 10, 6, estica=(2.1, .35, 2.1))
    if fase == "fenix":
        asas(m, .92, "brasa", "fio"); [cadeia(m, "body", f"cauda{i}", [(x, 13, 2.6), (x * 1.6, 8, 4.6), (x * 2.4, 2, 6)], lambda t: .5 + 1.3 * t * (1 - t ** 6), 3, 4, "brasa", .4) for i, x in enumerate((-1.8, 0, 1.8))]
    return m.salva()
# ---------------------------------------------------------------- Ciro: topete azul-noite, venda de raio e manto de nuvem
def ciro(ident, q):
    m = base(ident, (24, 34, 74), (110, 150, 230) if q < 3 else (240, 250, 255), 41, raio=brilho(32, 48, (90, 170, 255), (245, 252, 255)), nuvem=rgba(mistura((70, 80, 104), (206, 216, 236), ruido(64, 64, 8) * 1.5)), aco=metal(48, 48, (120, 136, 170), 7)); h = "head"
    calota(m, h, lambda f, l: 31.2 if f > .5 else 29.6)
    espeto(m, h, [((x, 32.4, -3.4 + i * .5), (x * .5 + 1.2, 4.2 + q * .5 - abs(x) * .4, -1.6 + i * .5), 1.5) for i, x in enumerate((-2.8, -1.4, 0, 1.4, 2.8, -2, .4, 2.2))]); espeto(m, h, [((x, 31.6, 3), (x * .3, 2.2, 3.4), 1.3) for x in (-2.4, 0, 2.4)])
    m.tubo(h, [[4.4 * cos(t) * 1.06, 28.7, 4.4 * sen(t) * 1.06] for t in np.linspace(0, 2 * PI, 25)], .62, "aco", 6, fecha=True); m.tubo(h, [[-3.4, 28.4, -5], [-1.2, 29.2, -5.2], [-.4, 28.2, -5.2], [1.4, 29.3, -5.2], [3.4, 28.5, -5]], .24, "raio", 4)
    for i in range(6): t = PI * (i / 5) * 1.0; m.esfera("body", 1.9, "nuvem", (4.2 * cos(t), 23.8 + .4 * sen(i * 2), 1.6 + 2.2 * sen(t)), 9, 6, estica=(1.2, .8, 1))
    if q >= 1: [m.tubo("body", [V(s * 4.6, 23, 1) + V(s * (2.2 * k + (k % 2) * 1.1), 1.4 * k - (k % 2) * 1.8, .4 * k) for k in range(5)], [.5, .42, .34, .24, .08], "raio", 4) for s in (1, -1)]
    if q >= 2:   # asas de relâmpago: hastes quebradas em zigue-zague
        for l, s in (("e", 1), ("d", -1)):
            for p in (0, 1):
                r = V(s * 1.6, 21 - p * 4, 2.8); b = f"asa{p}_{l}"; k = (1 if q == 2 else 1.25) * (1 if p == 0 else .72); m.osso(b, tuple(r), "body"); meio = r + V(s * 9 * k, (7 - p * 9) * k, 1); m.osso(b + "p", tuple(meio), b)
                for i in range(4):
                    a = (.95 if p == 0 else -.25) - i * .3; D = V(s * cos(a), sen(a), .1); N = V(-s * sen(a), cos(a), 0); L = [r + D * k * 21 * t + N * k * (1.7 if j % 2 else -1.1) * (0 < j < 6) for j, t in enumerate(np.linspace(0, 1, 7))]; W = [k * (1.1 - .15 * j) for j in range(7)]; W[-1] = .06; m.tubo(b, L[:4], W[:4], "raio", 4, chato=.45, facetas=True, sobe=(0, 0, 1)); m.tubo(b + "p", L[3:], W[3:], "raio", 4, chato=.45, facetas=True, sobe=(0, 0, 1))
    if q == 3: m.osso("anel", (0, 38, 0), "head"); anel(m, "anel", (0, 38, 0), 5, .4, "raio"); [m.cristal("anel", (5 * cos(t), 38, 5 * sen(t)), (6.4 * cos(t), 40.4, 6.4 * sen(t)), .6, "raio", 4, .3) for t in np.linspace(0, 2 * PI, 7)[:-1]]; MOVE.setdefault(m.id, []).append(("anel", "gira", 90))
    return m.salva()
# ---------------------------------------------------------------- Íris: máscara de prisma, cabelo verde-água em leque de cristal
def iris(ident, q):
    m = base(ident, (22, 104, 92), (150, 240, 206), 51, prisma=cristal(64, 48, (120, 90, 220), (240, 250, 255), 5, 120), lima=brilho(32, 32, (150, 255, 120), (245, 255, 220)), casco=metal(64, 64, (52, 66, 92), 8)); h = "head"
    calota(m, h, lambda f, l: 31 if f > .5 else 25.6 if l > 0 else 28.6); [mecha(m, h, [(x, 31.8, -4), (x + 1.6, 30.4, -5), (x + 3, 27.6 - i * .5, -4.6 + i * .3)], 1.15) for i, x in enumerate((-1.6, -.2, 1.2))]
    m.placa(h, [(-4.4, 30, -4.7), (4.4, 30, -4.7), (3.2, 26.9, -5.3), (-3.2, 26.9, -5.3)], "prisma"); m.cristal(h, (0, 29.9, -5.1), (0, 32.8, -5.5), .8, "lima", 6, .5)
    for i in range(7): t = PI * (.1 + .8 * i / 6); m.cristal(h, V(4 * cos(t), 29 + 3 * sen(t), 4), V(9.5 * cos(t), 29 + 9.5 * sen(t), 6.2), .95, "prisma", 6, .45)
    if q == 1:
        membros(m); m.torno("body", [(3.4, 12.6), (4.6, 16), (5.2, 21), (3.6, 24.2)], "casco", (0, 0, 0), "y", 8, (3, 1), (1, .74), facetas=True); [(m.cristal(o, (x, 21, 0), (x * 1.5, 27.6, 0), 2.1, "prisma", 6, .4), m.torno(o, [(2.7, 12.4), (3, 15), (2.7, 17.8)], "casco", (x * .95, 0, 0), "y", 8, facetas=True)) for o, x in (("rightArm", -6.4), ("leftArm", 6.4))]; m.cristal("body", (0, 16.6, -4), (0, 21.8, -4.3), 1.5, "lima", 6, .5)
    if q == 2: m.osso("orbita", (0, 20, 0), "root"); [m.cristal("orbita", (10 * cos(t), 18, 10 * sen(t)), (10 * cos(t), 23, 10 * sen(t)), 1.1, "prisma" if i % 2 else "lima", 6, .5) for i, t in enumerate(np.linspace(0, 2 * PI, 9)[:-1])]; MOVE.setdefault(m.id, []).append(("orbita", "gira", 60))
    return m.salva()
# ---------------------------------------------------------------- Aurora: antenas e asas de mariposa, cabelo pêssego-lilás
def aurora(ident, desperta):
    n = 96; u, v = uvg(n, n); r = np.hypot(u - .62, v - .42); w = mistura((255, 150, 130), (150, 96, 220), v * 1.1); w = mistura(w, (255, 236, 190), np.clip(1 - np.abs(r - .2) * 14, 0, 1)); w[r < .1] = (50, 30, 90); w[(np.sin((u * 9 + v * 3) * PI) > .95)] = (255, 214, 190); al = np.where(np.abs(r - .2) < .04, LUZ, 235)
    m = base(ident, (196, 110, 140), (255, 206, 176), 61, (8, 6, 1.6) if desperta else (5, 5, 1.6), asa=rgba(w, al), felpa=pano(48, 48, (250, 226, 214), 4), alva=brilho(32, 32, (255, 170, 120), (255, 248, 226))); h = "head"
    calota(m, h, lambda f, l: 31 if f > .5 else 27); [mecha(m, h, [(s * .4, 32.6, -3.6), (s * 2.6, 31, -5), (s * 4.7, 27, -4.2), (s * 4.4, 24.6, -3.6)], 1.3) for s in (1, -1)]
    m.esfera(h, 2.5, "fio", (0, 33.6, 2.6), 14, 10, (2, 1), (1.1, .9, 1)); anel(m, h, (0, 32.6, 2.2), 2, .35, "ouro")
    for s in (1, -1):
        A = [V(s * 1.6, 32.4, -3), V(s * 2.6, 35.4, -4), V(s * 4.6, 38, -4.2), V(s * 7, 39, -3.4)]; m.tubo(h, A, [.28, .24, .2, .1], "ouro", 5)
        for i in range(8): t = .25 + i * .1; k = t * 3; j = min(2, int(k)); p = A[j] + (A[j + 1] - A[j]) * (k - j); [m.tubo(h, [p, p + V(s * .3, d * 1.3 * (1.2 - t), .5)], [.13, .03], "felpa", 4) for d in (1, -1)]
    [m.esfera("body", 1.7, "felpa", (4 * cos(t), 23.7, 2.9 * sen(t)), 9, 6, estica=(1.1, .8, 1)) for t in np.linspace(0, 2 * PI, 11)[:-1]]
    if desperta:
        for l, s in (("e", 1), ("d", -1)):
            for p, (L, H, y0, dy) in enumerate(((21, 19, 21, 11), (14, 17, 18, -10))):
                b = f"asa{p}_{l}"; r0 = V(s * 1.4, y0, 2.7); m.osso(b, tuple(r0), "body"); m.osso(b + "p", tuple(r0 + V(s * L * .5, dy * .4, .7)), b); f = lambda a, c: r0 + V(s * L * a, dy * a * (1.2 - .5 * a) + H * (c - .5) * math.sin(min(1, a * 1.15 + .06) * PI * .62) * (1 - .3 * a ** 6), .6 + 1.4 * math.sin(a * PI) + .2 * math.sin(c * 9))
                for o, a0, a1 in ((b, 0, .5), (b + "p", .5, 1)): m.grade(o, [[f(a, c) for c in np.linspace(0, 1, 9)] for a in np.linspace(a0, a1, 7)], "asa"); m.tubo(o, [f(a, 1) for a in np.linspace(a0, a1, 7)], .34, "alva", 5)
        m.osso("halo", (0, 30, 7), "head"); [m.cristal("halo", V(6 * cos(t), 30 + 6 * sen(t), 7), V(9 * cos(t), 30 + 9 * sen(t), 7), .6, "alva", 4, .4) for t in np.linspace(0, PI, 7)]
    return m.salva()

# ================================================================ armas
def pilao():     # Serra: pilar de basalto com veio de geodo
    a = fundo(rocha=pedra(96, 96, 7), geo=cristal(64, 32, (20, 130, 130), (170, 255, 240), 3, 150)); m = nova("pilao", a, (6, 8, 1.6)); q = "pose"; m.tubo(q, [P(0, y) for y in (-9, 0, 12)], [1, 1.05, 1.25], "couro", 8, (6, 1)); m.torno(q, [(1.6, 11), (4.4, 13), (5.2, 20), (4.6, 28), (3, 31), (.05, 32)], "rocha", tuple(P(0, 0)), "y", 6, (3, 2), facetas=True); [m.torno(q, [(5.3, y), (5.7, y + .8), (5.3, y + 1.6)], "ouro", tuple(P(0, 0)), "y", 6, facetas=True) for y in (15, 25)]
    for i in range(6): t = i * PI / 3 + .5; m.cristal(q, P(4 * cos(t), 18 + i % 3 * 2, 4 * sen(t)), P(7.6 * cos(t), 23 + i % 3 * 2, 7.6 * sen(t)), 1.3, "geo", 6, .45)
    m.rocha(q, 1.7, "rocha", tuple(P(0, -10)), 3); return m.salva()
def alvorada():  # Zênite: machadão de uma lâmina só, em forma de sol nascendo, com fogo vivo na crista
    a = fundo(cobre=metal(64, 96, COBRE, 5), turq=filigrana(64, 128, (255, 210, 120), TURQ, 8), sol=brilho(48, 48, (255, 110, 10), (255, 246, 170)), haste=madeira(48, 64, (92, 52, 38), 3)); m = nova("alvorada", a, (7, 8, 1.6)); q = "pose"
    m.tubo(q, [P(0, -13), P(.6, -4), P(-.5, 8), P(0, 20), P(1.4, 30)], [.9, 1, 1, 1.15, .7], "haste", 8, (5, 1)); [m.tubo(q, [P(0, y), P(0, y + 1.6)], [1.5, 1.5], "cobre", 8) for y in (-12, 2, 13)]; c = V(*P(-2.5, 21))
    for sz in (1, -1):
        for r0, r1, cel, e0, e1 in ((2.6, 8, "cobre", 1.5, 1.1), (8, 11.6, "turq", 1.1, .8), (11.6, 14.6, "sol", .8, .03)): m.grade(q, [[c + V(-r * cos(t), r * sen(t) * 1.05, sz * e) for r, e in ((r0, e0), (r1 + (.9 * math.cos(t * 14) if cel == "sol" else 0), e1))] for t in np.linspace(-1.05, 1.05, 25)], cel, fora=tuple(c + V(-8, 0, -sz * 30)), rep=(3, 1))
    m.esfera(q, 2.9, "sol", tuple(c), 16, 10, estica=(1, 1, .85)); anel(m, q, c, 3.2, .5, "cobre", "z", 22); m.cristal(q, P(2, 21), P(8.4, 24), 1.7, "cobre", 5, .4)
    for i in range(5): t = -.8 + i * .4; b = f"fogo{i}"; p = c + V(-14 * cos(t), 14.6 * sen(t), 0); m.osso(b, tuple(p), q); m.cristal(b, p, p + V(-3.6 * cos(t), 3.6 * sen(t) + 2.6, 0), .95, "sol", 5, .35); MOVE.setdefault(m.id, []).append((b, 9, i))
    return m.salva()
def ceifa():     # Cinzal: foice de pena com lâmina de osso
    a = fundo(oco=osso_tex(48, 96, (222, 214, 192), 3), brasa=brilho(32, 48, (30, 200, 190), (220, 255, 250)), fio=metal(48, 64, (66, 70, 84), 5)); m = nova("ceifa", a, (8, 8, 1.6)); q = "pose"; m.tubo(q, [P(1, -14), P(-.4, -4), P(.4, 8), P(0, 20), P(1.6, 26)], [.7, .85, .85, .95, .6], "fio", 7, (6, 1)); T = np.linspace(0, 1, 15); C = [P(-17 * t, 24 + 5 * math.sin(t * 2.3) - 9 * t * t) for t in T]
    for sz in (1, -1): m.grade(q, [[V(*p) + V(0, 1.5 * (1 - t), 0), V(*p) + V(0, -.6 * (1 - t), sz * .55 * (1 - t)), V(*p) + V(.6 * t, -3.4 * (1 - t ** 2) - .1, 0)] for p, t in zip(C, T)], "oco", fora=tuple(P(-8, 24, -sz * 30)))
    m.tubo(q, [V(*p) + V(.6 * t, -3.5 * (1 - t ** 2) - .1, 0) for p, t in zip(C, T)], .2, "brasa", 4); [mecha(m, q, [P(1, 24 - i), P(4 + i, 22 - i * 2.4), P(5 + i * .6, 17 - i * 3)], 1, "fio") for i in range(3)]; m.esfera(q, 1.5, "brasa", tuple(P(0, 23)), 10, 7); return m.salva()
def fulgor():    # Ciro: lâmina partida em zigue-zague, com vão de luz
    a = fundo(aco=metal(48, 96, (150, 168, 206), 5), raio=brilho(32, 48, (90, 170, 255), (245, 252, 255)), azul=pano(40, 48, (30, 44, 96), 5)); m = nova("fulgor", a, (5, 8, 1.6)); q = "pose"; m.tubo(q, [P(0, -5), P(0, 4)], [.75, .8], "azul", 8, (4, 1)); m.rocha(q, 1.1, "aco", tuple(P(0, -5.8)), 2); [m.cristal(q, P(0, 4.6), P(s * 5.4, 7.4 + s), 1.1, "aco", 4, .3) for s in (1, -1)]; Z = [(0, 5), (1.3, 11), (-.9, 13), (1.1, 20), (-.8, 22), (.3, 32)]
    for sx in (1, -1): [m.grade(q, [[V(*P(x + sx * .4, y)), V(*P(x + sx * 1.2, y, sz * .5)), V(*P(x + sx * (2.4 if y < 30 else .5), y + .8))] for x, y in Z], "aco", fora=tuple(P(0, 18, -sz * 30)), facetas=True) for sz in (1, -1)]
    m.tubo(q, [P(x, y) for x, y in Z], [.5, .45, .45, .4, .4, .08], "raio", 5); return m.salva()
def prisma():    # Íris: arco de cristal suspenso, sem madeira
    a = fundo(cris=cristal(64, 48, (120, 90, 220), (240, 250, 255), 5, 130), lima=brilho(32, 32, (150, 255, 120), (245, 255, 220)), casco=metal(48, 48, (52, 66, 92), 8)); m = nova("prisma", a, (5, 7, 1.6)); q = "pose"; m.tubo(q, [P(0, -3), P(0, 3)], [1, 1], "casco", 6); pts = [V(*P(0, 0, -3 + .045 * y * y + (0 if abs(y) > 2 else 3))) + V(0, y, 0) for y in (-16, -11.5, -7, -3, 3, 7, 11.5, 16)]
    for i in (0, 1, 2, 4, 5, 6): m.cristal(q, pts[i] + (pts[i + 1] - pts[i]) * .06, pts[i] + (pts[i + 1] - pts[i]) * .94, 1.25, "cris", 6, .5)
    [m.esfera(q, .7, "lima", tuple(p), 8, 6) for p in pts[1:-1]]; m.tubo(q, [pts[0], pts[-1]], .12, "lima", 4); return m.salva()
def lampiao():   # Aurora: cajado curto com lampião do amanhecer
    a = fundo(alva=brilho(32, 32, (255, 170, 120), (255, 248, 226)), rosa=metal(48, 48, (226, 150, 140), 4), haste=madeira(48, 64, (120, 84, 110), 3)); m = nova("lampiao", a, (4, 7, 1.6)); q = "pose"; m.tubo(q, [P(0, -12), P(0, 0), P(0, 12), P(2, 17), P(0, 20), P(-3, 18.6)], [.6, .7, .7, .6, .5, .3], "haste", 7, (5, 1)); m.osso("lamp", tuple(P(-3, 18.4)), q); c = tuple(P(-3, 0)); m.torno("lamp", [(.1, 18.2), (2, 17), (2.4, 16)], "rosa", c, "y", 6, facetas=True); m.torno("lamp", [(2.2, 10.4), (1.6, 9.6), (.1, 9.2)], "rosa", c, "y", 6, facetas=True); [m.tubo("lamp", [P(-3 + 2.2 * cos(t), 16, 2.2 * sen(t)), P(-3 + 2.1 * cos(t), 10.4, 2.1 * sen(t))], .2, "ouro", 4) for t in np.linspace(0, 2 * PI, 7)[:-1]]; m.esfera("lamp", 1.7, "alva", tuple(P(-3, 13.2)), 12, 8, estica=(1, 1.3, 1)); MOVE.setdefault(m.id, []).append(("lamp", 2, 0)); return m.salva()

# ================================================================ roupas (duas por herói)
OURO = (230, 180, 74)
def r_serra(ident, gala):
    A, C = ((86, 74, 66), (150, 132, 108)) if not gala else ((38, 58, 72), (60, 214, 200)); f = Tela(8, 12, A).p([(0, 0), (3, 0), (8, 7), (8, 10)], C).l([(3, 0), (8, 7)], OURO, .3); [f.costura(0, y, 8, y, clar(A, 1.5)) for y in (9.6, 11)]; br = Tela(4, 12, A).r(0, 3, 4, 3.5, OURO).r(0, 11, 4, 12, None); pe = Tela(4, 12, clar(A, .75)).l([(0, 4), (2, 5.5), (4, 4)], C, .35).l([(0, 6), (2, 7.5), (4, 6)], C, .3)
    def x(m):
        for o, s in (("rightArm", -1), ("leftArm", 1)): [m.rocha(o, 2.7 - i * .5, "rocha", (s * (6.4 + i * .8), 24 - i * 2.5, 0), i + 3 + s, estica=(1.1, .8, 1.1)) for i in range(2 + gala)]; [m.rocha(o, 1.5, "rocha", (s * 6 + 2.1 * cos(t), 14.6, 2.1 * sen(t)), i, estica=(.9, 1.5, .9)) for i, t in enumerate(np.linspace(0, 2 * PI, 7)[:-1])]
        tubo_corpo(m, 13, "couro_", .75); m.cristal("body", (0, 11.8, -2.9), (0, 14.4, -3), 1.2, "geo", 6, .5); saia(m, "couro_", 13, 7.4, 4.9, 6.6, "ouro", 14); cano(m, "rocha", 0, 6, 2.9, "ouro"); gala and capa(m, "manto", 23.6, 5, 4.6, 7.4, 4, "geo", 3)
    return traje(ident, dict(frente=f, costas=Tela(8, 12, A).p([(0, 7), (8, 0), (8, 3), (0, 10)], C), lado=Tela(4, 12, A), topo=Tela(8, 4, A), braco=br, perna=pe, couro_=Tela(6, 6, clar(A, .8)), manto=Tela(12, 6, (34, 74, 84)), rocha=pedra(64, 64, 4), geo=cristal(48, 32, (20, 130, 130), (170, 255, 240), 3, 150)), x, ("couro_",))
def r_zenite(ident, gala):
    T, K = (TURQ, (238, 224, 200)) if not gala else ((90, 26, 30), COBRE); f = Tela(8, 12, K).p([(0, 0), (4.6, 0), (1.6, 12), (0, 12)], T).l([(4.6, 0), (1.6, 12)], OURO, .35).o(5.8, 5, .9, SOLC, OURO); [f.l([(5.8 + 1.1 * cos(t), 5 + 1.1 * sen(t)), (5.8 + 1.7 * cos(t), 5 + 1.7 * sen(t))], OURO, .16) for t in np.linspace(0, 2 * PI, 9)]; br = Tela(4, 12, K).r(0, 5, 4, 12, None).r(0, 4.4, 4, 5, OURO); pe = Tela(4, 12, T).r(0, 9, 4, 12, (74, 44, 34)).l([(1.2, 0), (1.2, 9)], OURO, .25)
    def x(m): tubo_corpo(m, 13.4, "cobre", .8); m.esfera("body", 1.3, "sol", (0, 13.4, -3), 12, 7, estica=(1, 1, .45)); saia(m, "faixa", 13.4, 6.6, 4.9, 7, "ouro"); punho_(m, "cobre", 12.6, 16.6, 2.85, "ouro"); capa(m, "faixa", 23.8, 11 if not gala else 2.6, 3.6, 5.6 if not gala else 8.6, 3, "ouro", 2.9); gala and ombreira(m, "cobre", 24.4, 3.4); cano(m, "cobre", 1, 6, 2.8, "ouro")
    return traje(ident, dict(frente=f, costas=Tela(8, 12, K).p([(3.4, 0), (8, 0), (8, 12), (6.4, 12)], T), lado=Tela(4, 12, K), topo=Tela(8, 4, T), braco=br, perna=pe, faixa=Tela(12, 6, clar(T, .85)).l([(0, 5), (12, 5)], OURO, .25), cobre=metal(48, 64, COBRE, 4), sol=brilho(32, 32, (255, 110, 10), (255, 246, 170))), x)
def r_cinzal(ident, gala):
    A, G, L = ((48, 50, 60), (150, 154, 166), (30, 200, 190)); A = (22, 40, 48) if gala else A; f = Tela(8, 12, A); [f.p([(x, y), (x + 1.6, y), (x + .8, y + 2)], clar(A, 1.35 + .15 * ((x + y) % 2)), clar(A, .6)) for y in range(0, 7, 2) for x in np.arange(-.8 * (y % 4 // 2), 8, 1.6)]; f.l([(4, 7), (4, 12)], G, .3); [f.o(4, y, .3, G) for y in (8, 9.6, 11.2)]; br = Tela(4, 12, A).r(0, 7, 4, 11, G); [br.l([(0, 7.6 + i), (4, 8.2 + i)], clar(G, .6), .16) for i in range(4)]; br.r(0, 11, 4, 12, None); pe = Tela(4, 12, clar(A, .7)).r(0, 8.6, 4, 12, clar(A, 1.3))
    def x(m):
        for o, s in (("rightArm", -1), ("leftArm", 1)): [espeto(m, o, [((s * 6, 24.4, z), (s * 3.6, -1.4 - k, z * .5), 1.3)]) for k, z in enumerate((-1.6, 0, 1.6))]
        capa(m, "pena_", 23.6, 3 if gala else 9, 4.4, 8 if gala else 6.4, 4, "luz_" if gala else None, 2.9, 3.8); tubo_corpo(m, 13.2, "fio", .5); gola(m, "pena_", 2.4, 1.2, 3.5, 23.2, 1.4); punho_(m, "fio", 12.6, 14, 2.75)
    return traje(ident, dict(frente=f, costas=Tela(8, 12, A), lado=Tela(4, 12, A), topo=Tela(8, 4, A), braco=br, perna=pe, pena_=Tela(12, 6, clar(A, 1.15)), fio=metal(48, 48, (120, 124, 138), 4), luz_=brilho(32, 32, L, (225, 255, 250))), x)
def r_ciro(ident, gala):
    A, K, R = ((30, 44, 96), (214, 222, 238), (120, 190, 255)) if not gala else ((18, 20, 44), (90, 110, 170), (190, 225, 255)); f = Tela(8, 12, A).p([(2.2, 0), (5.8, 0), (6.6, 12), (1.4, 12)], K).l([(4.6, 1), (3.4, 5), (4.6, 5.4), (3.2, 11)], R, .4); br = Tela(4, 12, A).l([(1, 1), (2.6, 4), (1.4, 4.6), (3, 9)], R, .3).r(0, 11, 4, 12, None); pe = Tela(4, 12, K if not gala else A).r(0, 7, 4, 12, clar(A, .8)).l([(0, 7), (4, 7)], R, .3)
    def x(m): saia(m, "aba", 13.4, 5.4, 4.8, 7.4, "prata", 30); tubo_corpo(m, 13.6, "prata", .5); punho_(m, "prata", 12.4, 15.6, 2.8); ombreira(m, "prata" if gala else "aba", 23.8, 3, "prata"); cano(m, "prata", 2, 5.4, 2.75); gala and capa(m, "aba", 22.6, 3, 4.6, 8.4, 4, "prata", 3, 4)
    return traje(ident, dict(frente=f, costas=Tela(8, 12, A).l([(5, 1), (3.4, 5), (4.8, 5.6), (3, 11)], R, .4), lado=Tela(4, 12, A), topo=Tela(8, 4, A), braco=br, perna=pe, aba=Tela(12, 6, clar(A, 1.1)).l([(0, 5), (12, 5)], R, .2)), x)
def r_iris(ident, gala):
    A, V_, L = (52, 66, 92), (120, 90, 220), (150, 255, 120); A = (228, 236, 240) if gala else A; f = Tela(8, 12, A); [f.p(p, c, clar(A, .7)) for p, c in (([(4, 0), (8, 0), (4, 5)], V_), ([(4, 5), (8, 0), (8, 8)], clar(V_, .8)), ([(0, 12), (4, 5), (5, 12)], clar(V_, 1.2)))]; f.l([(4, 0), (4, 5), (0, 12)], L, .25).l([(4, 5), (8, 8)], L, .25); br = Tela(4, 12, A).p([(0, 0), (4, 0), (0, 6)], V_).l([(4, 0), (0, 6)], L, .25).r(0, 11, 4, 12, None); pe = Tela(4, 12, clar(A, .8)).p([(0, 12), (4, 12), (4, 6)], V_).l([(0, 12), (4, 6)], L, .25)
    def x(m): [m.cristal("waist", (4.6 * cos(t), 13.4, 2.8 * sen(t)), (7.2 * cos(t), 5.4 + (i % 2) * 2, 4.8 * sen(t)), 1.35, "cris", 5, .3) for i, t in enumerate(np.linspace(0, 2 * PI, 11)[:-1])] if gala else saia(m, "aba", 13.4, 8.4, 4.8, 6.4, "lima", 6); tubo_corpo(m, 13.6, "casco", .5); m.cristal("body", (0, 21.4, -2.8), (0, 24, -3), 1, "lima", 6, .5); [m.cristal(o, (s * 6.6, 23.4, 0), (s * 9.8, 26.4, 0), 1.5, "cris", 6, .4) for o, s in (("rightArm", -1), ("leftArm", 1))]; punho_(m, "casco", 12.4, 15, 2.8, "lima")
    return traje(ident, dict(frente=f, costas=Tela(8, 12, A).p([(0, 0), (4, 6), (0, 12)], V_), lado=Tela(4, 12, A), topo=Tela(8, 4, A), braco=br, perna=pe, aba=Tela(8, 6, A).p([(0, 6), (4, 0), (8, 6)], V_), casco=metal(48, 48, (52, 66, 92), 8), cris=cristal(48, 48, (120, 90, 220), (240, 250, 255), 5, 130), lima=brilho(32, 32, (150, 255, 120), (245, 255, 220))), x)
def r_aurora(ident, gala):
    A, B_, C = ((250, 226, 214), (226, 140, 140), (150, 96, 190)); f = Tela(8, 12, A).p([(0, 0), (2.6, 0), (4, 6), (2, 12), (0, 12)], B_).p([(8, 0), (5.4, 0), (4, 6), (6, 12), (8, 12)], B_).o(4, 7, .8, C, OURO).l([(2.6, 0), (4, 6), (5.4, 0)], OURO, .25); br = Tela(4, 12, B_ if not gala else None).r(0, 6, 4, 11, A).r(0, 5.6, 4, 6, OURO).r(0, 11, 4, 12, None); pe = Tela(4, 12, C).r(0, 7.6, 4, 12, A)
    def x(m): saia(m, "petala", 14.4, 7 if not gala else 2, 4.8, 7.6 if not gala else 9.4, "ouro", 24); saia(m, "alva_", 14.6, 10 if not gala else 7, 5, 7 if not gala else 8.4, "ouro", 12); tubo_corpo(m, 14.6, "ouro", .4); punho_(m, "alva_", 12.4, 14.4, 3.1, "ouro"); gala and capa(m, "petala", 23, 4, 3.8, 7.6, 4, "ouro", 3, 2.6); cano(m, "alva_", 0, 3.4, 2.75, "ouro")
    return traje(ident, dict(frente=f, costas=Tela(8, 12, B_), lado=Tela(4, 12, B_), topo=Tela(8, 4, A), braco=br, perna=pe, petala=Tela(12, 6, (190, 120, 190)).l([(0, 4.6), (12, 4.6)], (255, 214, 190), .3), alva_=Tela(8, 6, A)), x)
def gera():
    q = {}; L = [(serra, ("serra", "serra_geoda"), (0, 1)), (zenite, ("zenite", "zenite_dia", "zenite_unico"), (0, 1, 2)), (cinzal, ("cinzal", "cinzal_osso", "cinzal_carne", "cinzal_ferido", "cinzal_fenix", "cinzal_braco"), ("", "osso", "carne", "ferido", "fenix", "braco")), (ciro, ("ciro", "ciro_carga", "ciro_vendaval", "ciro_olho"), (0, 1, 2, 3)), (iris, ("iris", "iris_golem", "iris_coro"), (0, 1, 2)), (aurora, ("aurora", "aurora_alva"), (0, 1))]
    for f, ns, ks in L: q.update({n: f(n, k) for n, k in zip(ns, ks)})
    q.update({f.__name__: f() for f in (pilao, alvorada, ceifa, fulgor, prisma, lampiao)})
    for n, f in dict(serra=r_serra, zenite=r_zenite, cinzal=r_cinzal, ciro=r_ciro, iris=r_iris, aurora=r_aurora).items(): q["roupa_" + n] = f(n, 0); q["roupa_" + n + "_gala"] = f(n + "_gala", 1)
    return q
if __name__ == "__main__": print(gera())
