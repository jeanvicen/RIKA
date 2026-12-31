"""Peças da cabeça (cabelo, óculos, bainha, asas) e corpo por cima da pele: Diane, Gowther, Ban, Meliodas, Elizabeth e Escanor.
Cada função devolve também os ossos que balançam: MOVE[ident] = [(osso, força, atraso)]."""
from malha import *
from modelos_king import corpo
V = lambda *a: np.array(a, float); MOVE = {}

def membros(m):
    m.osso("rightArm", (-5, 22, 0), "body"); m.osso("leftArm", (5, 22, 0), "body"); m.osso("rightLeg", (-1.9, 12, 0), "root"); m.osso("leftLeg", (1.9, 12, 0), "root")
def fios(h, w, cor, luz, sd=0, longo=False):
    """mechas: risco ao longo de u"""
    u, v = uvg(h, w); g = np.random.default_rng(sd); r = np.asarray(Image.fromarray((g.random((h // 3 + 1, 3)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255; n = ruido(h, w, sd + 1); k = .22 + r * .7 + (n - .5) * .25 + (0 if longo else .3 * np.exp(-((u - .3) / .12) ** 2)); a = mistura(np.array(cor) * .85, luz, k * .95); return rgba(np.clip(a * (1.12 - (0 if longo else .18) * u[..., None]), 0, 255), 215)
def tinta(cor, luz, sd=0, extra=None, n=512):
    a = Atlas(n); f = fios(96, 96, cor, luz, sd); a.poe("fio", f); a.poe("longo", fios(96, 96, cor, luz, sd + 5, True)); a.poe("cap", np.transpose(f, (1, 0, 2))[:, ::-1]); a.poe("ouro", metal(40, 60, (240, 192, 84), 3)); a.poe("prata", metal(40, 60, (206, 212, 224), 4)); a.poe("luz", brilho(32, 32, (255, 196, 90), (255, 250, 220)))
    for n, x in (extra or {}).items(): a.poe(n, x)
    return a
def calota(m, o, baixo, r=4.7, topo=33.0, n=36, cel="cap"):
    """cabelo colado na cabeça; baixo(frente, lado) diz até onde desce (frente: 1 testa, -1 nuca)"""
    G = []; sg = lambda x, p: math.copysign(abs(x) ** p, x)
    for i in range(n + 1):
        t = 2 * PI * (i % n) / n; x, z = r * sg(cos(t), .42), r * sg(sen(t), .42); y = baixo(-sen(t), cos(t)); G.append([[0, topo + .5, 0], [x * .55, topo + .35, z * .55], [x * .9, topo - .1, z * .9], [x, topo - 1.1, z], [x * 1.02, (topo - 1.1 + y) / 2, z * 1.02], [x * .985, y, z * .985]])
    m.grade(o, G, cel, fora=(0, 28.5, 0), rep=(5, 1))
def mecha(m, o, P, w, cel="fio", chato=.5, ponta=.04, sobe=(0, 0, 1)):
    n = 9; P = np.array(P, float); t = np.linspace(0, 1, n); k = np.linspace(0, 1, len(P)); C = np.stack([np.interp(t, k, P[:, i]) for i in range(3)], 1); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; m.tubo(o, C, [w * (.72 + .5 * x) * (1 - x ** 2.4) + ponta for x in t], cel, 7, chato=chato, sobe=sobe)
def franja(m, o, L, y0=32.4, z=-4.7, w=1.25):
    for x0, x1, y1 in L: mecha(m, o, [(x0 * .7, y0, z + 1.3), (x0, y0 - 1.1, z - .3), ((x0 + x1) / 2, (y0 + y1) / 2, z - .55), (x1, y1, z - .2)], w)
def espeto(m, o, L):
    for (x, y, z), (dx, dy, dz), w in L: b = V(x, y, z); d = V(dx, dy, dz); mecha(m, o, [b, b + d * .45, b + d * .8 + [0, -.3, .3], b + d], w, chato=.75, sobe=(0, 1, .01))
def cadeia(m, pai, nome, P, w, n, forca=3, cel="longo", chato=.7):
    """rabo longo dividido em n ossos, para balançar"""
    P = np.array(P, float); q = 6; tot = n * q; k = np.linspace(0, 1, len(P)); C = np.stack([np.interp(np.linspace(0, 1, tot + 1), k, P[:, i]) for i in range(3)], 1)
    for _ in range(3): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    R = [w(x) if callable(w) else w * (1 - x ** 3) + .05 for x in np.linspace(0, 1, tot + 1)]
    for j in range(n):
        b = f"{nome}{j}"; m.osso(b, tuple(round(float(x), 3) for x in C[j * q]), f"{nome}{j-1}" if j else pai); a, z = j * q, (j + 1) * q; m.tubo(b, C[max(0, a - 1):z + 1], R[max(0, a - 1):z + 1], cel, 8, chato=chato, sobe=(0, 0, 1)); MOVE.setdefault(m.id, []).append((b, forca if j else forca * 1.6, j))
def anel(m, o, c, r, w, cel, eixo="y", n=20, amassa=(1, 1)):
    f = {"y": lambda t: [r * cos(t) * amassa[0], 0, r * sen(t) * amassa[1]], "z": lambda t: [r * cos(t) * amassa[0], r * sen(t) * amassa[1], 0], "x": lambda t: [0, r * cos(t), r * sen(t)]}[eixo]; m.tubo(o, [V(*c) + f(t) for t in np.linspace(0, 2 * PI, n + 1)], w, cel, 6, (3, 1), True, sobe={"y": (0, 1, 0), "z": (0, 0, 1), "x": (1, 0, 0)}[eixo])
def pena(m, o, a, b, w, cel, esp=.18):
    """pena/lâmina chata de a até b, virada para trás"""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); d = d / L; l = np.cross(d, [0, 0, 1.]); l /= np.linalg.norm(l) or 1; T = np.linspace(0, 1, 7)
    for s in (1, -1): m.grade(o, [[a + d * L * t + l * k * w * (.55 + 1.5 * t - 1.98 * t ** 2.6) + V(0, 0, s * esp * (1 - abs(k))) for k in (-1, 0, 1)] for t in T], cel, fora=tuple((a + b) / 2 - V(0, 0, s * 20)))
def asas(m, tam, cel, ponta, quatro=True, tras=2.6):
    """asas de penas em 3 camadas; ossos com os nomes que o controlador de voo já anima"""
    for l, s in (("e", 1), ("d", -1)):
        for p in ((0, 1) if quatro else (0,)):
            k = tam * (1 if p == 0 else .68); y0 = 21.5 - p * 4; ab = .62 if p == 0 else -.2; r = V(s * 1.6, y0, tras); b, bp = f"asa{p}_{l}", f"asa{p}_{l}p"; arm = lambda t: r + V(s * k * 15 * t, k * (11 * sen(t * 1.9) * ab + (2 if p == 0 else -3) * t), .5 + 1.2 * t); meio = arm(.5); m.osso(b, tuple(r), "body"); m.osso(bp, tuple(np.round(meio, 3)), b)
            for o, t0, t1 in ((b, 0, .52), (bp, .48, 1)): T = np.linspace(t0, t1, 8); m.tubo(o, [arm(t) for t in T], [k * (1.05 - .7 * t) for t in T], ponta, 7)
            for cam, (n, c, w, dz, ce) in enumerate(((11, 15, 1.75, .5, cel), (10, 9.5, 1.6, 0, cel), (9, 5, 1.4, -.5, ponta))):
                for i in range(n): t = (i + .4) / n; q = arm(t) + V(0, 0, dz); a = -PI / 2 + (t ** 1.4) * 1.5 * (1 if p == 0 else .55); e = q + V(s * cos(a), sen(a), .12) * k * c * (.62 + .6 * sen(t * PI * .8)); pena(m, bp if t > .5 else b, q, e, k * w, ce)
def trevas_asas(m, tam, cel, borda):
    """asas de sombra: línguas que se enrolam"""
    for l, s in (("e", 1), ("d", -1)):
        r = V(s * 1.6, 20.5, 2.6); m.osso(f"asa0_{l}", tuple(r), "body"); m.osso(f"asa0_{l}p", tuple(r + V(s * 8 * tam, 5 * tam, 1)), f"asa0_{l}"); m.osso(f"asa1_{l}", tuple(r - V(0, 4, 0)), "body"); m.osso(f"asa1_{l}p", tuple(r + V(s * 6 * tam, -7 * tam, 1)), f"asa1_{l}")
        for i in range(9):
            a = 1.25 - i * .29; L = tam * (24 - abs(i - 2) * 1.9); o = f"asa{0 if i < 5 else 1}_{l}"; P = [r + V(s * L * t * cos(a), L * t * sen(a) + 3 * tam * sen(t * 3.2), 1.5 * t) for t in np.linspace(0, .8, 9)]; c = P[-1]; g = a - .3
            P += [c + V(s * tam * 3.4 * (sen(q) * (1 - q / 7)), tam * 3.4 * ((1 - cos(q)) * (1 - q / 7)) * (1 if i < 5 else -1), .2 * q) for q in np.linspace(.4, 5.4, 11)]; W = [tam * (2.4 * sen(PI * min(1, .18 + .82 * j / 19)) ** .8) * (1 - .55 * j / 19) + .05 for j in range(20)]; P, W = P[::2] + [P[-1]], W[::2] + [W[-1]]; m.tubo(o, P, W, cel, 6, chato=.4, sobe=(0, 0, 1)); m.tubo(o, [p + V(0, 0, -.7) for p in P], [w * .3 for w in W], borda, 4)
def pele_corpo(m, cel, inf=.12, partes="cabdepf", rosto=True):
    """segunda pele no corpo todo (osso, músculo, cortes)"""
    membros(m); f = dict.fromkeys("nsewud", cel); m.caixa_("head", (-4, 24, -4), (8, 8, 8), {**f, "n": cel + "_rosto" if rosto else cel}, inf); m.caixa_("body", (-4, 12, -2), (8, 12, 4), {**f, "n": cel + "_peito", "s": cel + "_peito"}, inf)
    for o, x in (("rightArm", -8), ("leftArm", 4)): m.caixa_(o, (x, 12, -2), (4, 12, 4), dict.fromkeys("nsewud", cel + "_braco"), inf)
    for o, x in (("rightLeg", -3.9), ("leftLeg", -.1)): m.caixa_(o, (x, 0, -2), (4, 12, 4), dict.fromkeys("nsewud", cel + "_braco"), inf)

# ---------------------------------------------------------------- Diane
def diane(ident, danca):
    a = tinta((98, 54, 30), (190, 124, 76), 41, dict(fita=pano(48, 64, (244, 128, 30), 5), brilha=brilho(32, 32, (255, 140, 30), (255, 230, 170)), terra=osso_tex(48, 48, (168, 126, 84), 6))); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (5, 5, 1.5)); corpo(m); h = "head"
    calota(m, h, lambda f, l: 30.6 if f > .55 else 25.2 if f < -.3 else 27.5); franja(m, h, [(-3.6, -4.3, 26.6), (-2.4, -2.9, 28.2), (-1.1, -1.2, 28.7), (.3, .1, 28.9), (1.6, 1.7, 28.5), (2.9, 3.3, 28), (3.8, 4.4, 26.4)])
    for s, l in ((1, "e"), (-1, "d")):
        cadeia(m, h, "rabo" + l, [(s * 4.4, 30.4, 1), (s * 7.4, 31, 1.8), (s * 8.6, 27, 2.2), (s * 8.2, 21, 2.2), (s * 7.4, 15, 1.6), (s * 7, 11.6, .8)], lambda t: 2.15 * (.55 + 1.5 * t) * (1 - t) ** .55 + .06, 4, 4); cadeia(m, h, "pont" + l, [(s * 6.4, 31, 2.4), (s * 9.6, 28, 3), (s * 9.4, 22, 3.2), (s * 8.8, 17, 2.6)], lambda t: 1.1 * (1 - t ** 2) + .05, 3, 5)
        anel(m, h, (s * 5.5, 30.8, 1.4), 1.55, .55, "fita", "x"); mecha(m, h, [(s * 4.4, 30, -2.6), (s * 5, 27, -3.4), (s * 4.7, 23.4, -3.6), (s * 4.3, 21.2, -3.4)], .95)
        for k in (1, -1): mecha(m, h, [(s * 5.6, 32.2, 1.4), (s * 6.4, 34, 1.4 + k * 1.4), (s * 7.6, 34.2, 1.4 + k * 2.6), (s * 8, 33, 1.4 + k * 3)], 1.0, "fita", .35)
    if danca:   # Dança do Drole: marcas de luz e pedras em volta
        membros(m); m.osso("orbita", (0, 14, 0), "body")
        for i in range(9): t = i * .698; m.rocha("orbita", 1.3 + (i % 3) * .5, "terra", (13 * cos(t), 14 + 5 * sen(i * 2.1), 13 * sen(t)), i, 6, 4)
        for r, y in ((11, 9), (13.5, 20)): anel(m, "orbita", (0, y, 0), r, .22, "brilha", n=40)
        for o, x in (("rightArm", -6), ("leftArm", 6)): [anel(m, o, (x, y, 0), 2.75, .24, "brilha", amassa=(1, 1)) for y in (13, 14.4, 19)]
        MOVE[m.id].append(("orbita", "gira", 70))
    return m.salva()
# ---------------------------------------------------------------- Gowther
def gowther(ident, qual):
    olho = brilho(32, 32, (255, 60, 190), (255, 230, 250)); a = tinta((236, 96, 152), (255, 196, 220), 51, dict(lente=rgba(np.ones((24, 24, 3)) * (255, 214, 240), LUZ), rosa=olho, placa=metal(64, 96, (150, 156, 176), 8), fili=filigrana(48, 128, (236, 200, 120), (92, 70, 110), 9), escuro=metal(48, 64, (62, 58, 76), 10), roxo=brilho(32, 32, (150, 50, 255), (240, 210, 255)))); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (5, 5, 1.5)); corpo(m); h = "head"
    if qual != 1:
        calota(m, h, lambda f, l: 30.4 if f > .6 else 23.8 if f < -.2 else 25.4, 4.85); franja(m, h, [(-3.8, -4.4, 25), (-2.7, -3.4, 27.6), (-1.5, -1.9, 28.4), (-.2, -.2, 28.8), (1.1, 1.5, 28.6), (2.4, 3, 27.8), (3.7, 4.4, 25)], w=1.3)
        for s in (1, -1):
            for z, y in ((-3.6, 23), (-1.6, 22.4), (.6, 22.2), (2.8, 22.2)): mecha(m, h, [(s * 4.7, 29, z), (s * 5.3, 26, z), (s * 5.2, 24, z - .2), (s * 4.5, y, z - .7)], 1.45, sobe=(1, 0, 0))
        for x in (-3.2, -1, 1.2, 3.3): mecha(m, h, [(x, 29, 4.7), (x * 1.05, 26, 5.4), (x * 1.05, 24, 5.3), (x * .95, 22.2, 4.6)], 1.5)
        for s in (1, -1): anel(m, h, (s * 2.15, 27.7, -4.75), 1.6, .2, "ouro", "z", 22, (1.08, .92)); m.tubo(h, [[s * 3.85, 28, -4.7], [s * 4.95, 28, -3.6], [s * 5, 27.8, 1]], .15, "ouro", 5); m.tubo(h, [[s * 1.1 - .55, 28.6, -4.95], [s * 1.1 + .55, 28.95, -4.95]], .1, "lente", 4)
        m.tubo(h, [[-.55, 27.9, -4.85], [0, 28.2, -5], [.55, 27.9, -4.85]], .15, "ouro", 5)
    if qual == 2:
        for s in (1, -1): m.esfera(h, .62, "roxo", (s * 2.15, 27.6, -4.35), 10, 6, estica=(1.3, 1, .5))
        m.osso("aura", (0, 28, 5), "head"); anel(m, "aura", (0, 28, 6), 9, .28, "roxo", "z", 40); anel(m, "aura", (0, 28, 6), 7.4, .16, "rosa", "z", 40)
        for i in range(10): t = i * .628; q = V(cos(t), sen(t), 0); m.cristal("aura", V(0, 28, 6) + q * 8.6, V(0, 28, 6) + q * (12.6 if i % 2 else 10.8), .55, "roxo", 4, .3)
        MOVE.setdefault(m.id, []).append(("aura", "gira_z", 30))
    if qual == 1:   # a armadura enorme
        membros(m); m.torno(h, [(4.9, 23.4), (5.6, 24.6), (5.9, 28), (5.4, 31.4), (3.6, 33.6), (.05, 34.6)], "placa", (0, 0, 0), "y", 20, (3, 1)); m.torno(h, [(5.7, 26.2), (6.15, 26.5), (6.05, 29.2), (5.7, 29.6)], "fili", (0, 0, 0), "y", 20, (3, 1))
        m.tubo(h, [[-3.6, 28, -5.2], [0, 28.1, -6.35], [3.6, 28, -5.2]], .42, "rosa", 6); m.lamina(h, [(-1, .02, .02), (-4, .9, 1.6), (4, .7, 2.2), (6.5, .02, .02)], "fili", (0, 34.4, 0)); [m.tubo(h, [[s * 5.2, 31, 0], [s * 8.4, 33, .4], [s * 9.4, 37, 1], [s * 8, 40, 1.4]], [1.5, 1.3, .8, .05], "escuro", 8) for s in (1, -1)]
        m.torno("body", [(5, 11.4), (6.1, 13), (6.7, 18), (6.9, 22), (5.2, 24.6)], "placa", (0, 0, 0), "y", 20, (3, 1), (1, .74)); m.torno("body", [(6.5, 11.8), (6.9, 12.4), (6.9, 14), (6.4, 14.6)], "fili", (0, 0, 0), "y", 20, (4, 1), (1, .74)); m.esfera("body", 1.3, "rosa", (0, 19.4, -5.2), 12, 8, estica=(1, 1.3, .5)); anel(m, "body", (0, 19.4, -5.25), 1.6, .3, "ouro", "z", 18, (1, 1.3))
        for o, x in (("rightArm", -6), ("leftArm", 6)): m.torno(o, [(2.9, 11.6), (3.2, 13), (3.1, 17), (2.8, 20)], "placa", (x, 0, 0), "y", 14, (2, 1)); m.torno(o, [(4.7, 19.6), (4.9, 21), (4.1, 24), (.05, 25.6)], "fili", (x * 1.12, 0, 0), "y", 16, (3, 1)); m.torno(o, [(3.5, 12.2), (3.7, 13), (3.5, 14)], "escuro", (x, 0, 0), "y", 14)
        for o, x in (("rightLeg", -2.1), ("leftLeg", 2.1)): m.torno(o, [(3, -.2), (3, 2), (2.7, 6), (2.9, 11.6)], "placa", (x, 0, 0), "y", 14, (2, 1)); m.torno(o, [(3.2, 5), (3.4, 6), (3.1, 7.4)], "fili", (x, 0, 0), "y", 14, (2, 1)); m.esfera(o, 2.6, "escuro", (x, .8, -1.4), 12, 6, estica=(1, .6, 1.4))
    return m.salva()
# ---------------------------------------------------------------- Ban
def carnes():
    """células das três fases da regeneração"""
    def tela(w, h): im = Image.new("RGBA", (w * 8, h * 8), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), lambda *b: [x * 8 for x in b]
    O, OS, E_ = (232, 222, 196, 255), (178, 164, 134, 255), (30, 8, 12, 255); q = {}
    im, d, R = tela(8, 8); d.rectangle([0, 0, 64, 64], fill=E_); d.ellipse(R(.4, .1, 7.6, 6), fill=O); d.rectangle(R(1.9, 5, 6.1, 7.6), fill=O); [d.ellipse(R(x, 2.9, x + 2, 4.9), fill=E_, outline=OS, width=3) for x in (1.3, 4.7)]; [d.ellipse(R(x + .7, 3.6, x + 1.3, 4.2), fill=(255, 40, 40, LUZ)) for x in (1.3, 4.7)]; d.polygon(R(4, 4.6, 3.5, 5.6, 4.5, 5.6), fill=E_); [d.line(R(2.1 + i * .55, 5.9, 2.1 + i * .55, 7.3), fill=OS, width=2) for i in range(8)]; d.line(R(1.9, 6.6, 6.1, 6.6), fill=OS, width=3); q["osso_rosto"] = np.asarray(im)
    im, d, R = tela(8, 12); d.rectangle([0, 0, 64, 96], fill=E_); [d.rounded_rectangle(R(3.4, y, 4.6, y + .9), 3, fill=O, outline=OS) for y in np.arange(.2, 11.6, 1.1)]; [d.arc(R(.6 + k * .1, .4 + k * 1.35, 7.4 - k * .1, 3.2 + k * 1.35), a, b, fill=O, width=6) for k in range(5) for a, b in ((100, 200), (340, 80))]; d.polygon(R(.8, 9.4, 3, 10, 4, 11.6, 5, 10, 7.2, 9.4, 6.4, 11.8, 1.6, 11.8), fill=O, outline=OS); q["osso_peito"] = np.asarray(im)
    im, d, R = tela(4, 12); d.rectangle([0, 0, 32, 96], fill=E_); d.rounded_rectangle(R(1.3, .3, 2.7, 5.4), 6, fill=O, outline=OS); d.ellipse(R(.9, 4.9, 3.1, 6.4), fill=O, outline=OS); [d.rounded_rectangle(R(x, 6, x + .8, 10), 4, fill=O, outline=OS) for x in (1, 2.2)]; [d.rounded_rectangle(R(.6 + i * .8, 10, 1.1 + i * .8, 11.8), 3, fill=O) for i in range(4)]; q["osso_braco"] = np.asarray(im)
    q["osso"] = osso_tex(48, 48, (214, 202, 172), 3)
    def musculo(h, w, sd):
        n = ruido(h, w, sd); u, v = uvg(h, w); f = np.sin((u * 9 + np.sin(v * 5) * 1.3 + n * 3) * PI); a = mistura((104, 8, 16), (222, 54, 52), f * .5 + .5); t = np.abs(((v * 3 + n) % 1) - .5) < .05; a[t] = (244, 190, 176); g = np.random.default_rng(sd).random((h, w)); al = np.where((f > .9) & (n > .5), LUZ, 255); return rgba(a, al)
    for k, (h, w) in dict(carne=(64, 64), carne_rosto=(64, 64), carne_peito=(96, 64), carne_braco=(96, 32)).items(): q[k] = musculo(h, w, len(k) + w)
    r = q["carne_rosto"].copy(); [r.__setitem__((slice(28, 36), slice(x, x + 12)), (250, 250, 240, 255)) or r.__setitem__((slice(30, 35), slice(x + 4, x + 9)), (200, 20, 30, LUZ)) for x in (12, 40)]; r[48:53, 20:44] = (246, 238, 220, 255); r[50, 20:44] = (90, 10, 16, 255); q["carne_rosto"] = r
    def cortes(h, w, sd, k):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(sd)
        for _ in range(k):
            x, y, a, l = g.random() * w, g.random() * h, g.random() * PI, 10 + g.random() * 14; X, Y = x + cos(a) * l, y + sen(a) * l; nx, ny = -sen(a), cos(a); P = lambda e: [(x, y), ((x + X) / 2 + nx * e, (y + Y) / 2 + ny * e), (X, Y), ((x + X) / 2 - nx * e, (y + Y) / 2 - ny * e)]; d.polygon(P(4.6), fill=(96, 6, 14, 255)); d.polygon(P(2.6), fill=(235, 40, 44, 255)); d.polygon(P(1), fill=(255, 236, 190, LUZ)); [d.line([(x + (X - x) * t + nx * 5, y + (Y - y) * t + ny * 5), (x + (X - x) * t - nx * 5, y + (Y - y) * t - ny * 5)], fill=(255, 150, 130, LUZ), width=1) for t in (.3, .5, .7)]
        return np.asarray(im)
    for n, (h, w, k) in dict(ferido=(64, 64, 2), ferido_rosto=(64, 64, 2), ferido_peito=(96, 64, 5), ferido_braco=(96, 32, 3)).items(): q[n] = cortes(h, w, len(n) * 3 + 1, k)
    return q
def ban(ident, fase):
    C = carnes() if fase in ("osso", "carne", "ferido") else {}; a = Atlas(512); T = tinta((150, 190, 214), (240, 250, 255), 61); [a.poe(k, T.A[y:y + h, x:x + w]) for k, (x, y, w, h) in T.c.items()]; a.poe("rubi", gema(32, 32, (220, 20, 50))); a.poe("rubro", brilho(32, 32, (255, 30, 50), (255, 200, 200))); a.poe("marca", rgba(np.ones((16, 16, 3)) * (196, 24, 40)))
    if fase: [a.poe(k, x) for k, x in C.items() if k.split("_")[0] == fase]
    a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (5, 5, 1.5)); corpo(m); h = "head"
    if fase in ("osso", "carne", "ferido"): pele_corpo(m, fase, .22 if fase != "ferido" else .16)
    if fase == "osso": return m.salva()
    calota(m, h, lambda f, l: 30.8 if f > .55 else 25.4 if f < -.2 else 27.6); g = np.random.default_rng(6); k = .55 if fase == "carne" else 1; L = []
    for i in range(30):   # espetado para cima e para trás
        t = i * 2.4; r = 4.3 * math.sqrt((i + .5) / 30); x, z = r * cos(t), r * sen(t); L.append(((x * .95, 32.6 - r * .22, z * .95), (x * .75 * k, (5.2 - r * .55 + g.random() * 1.6) * k, (z * .6 + 1.4) * k), 1.35))
    espeto(m, h, L); franja(m, h, [(-3.7, -4.5, 27.4), (-2.6, -3.7, 28.6), (-1.2, -2, 29.6), (.4, .9, 29.9), (1.8, 2.8, 29.3), (3.2, 4.4, 27.8)], w=1.05)
    for s in (1, -1): espeto(m, h, [((s * 4.5, 30, 0), (s * 3, .6, 1.4), 1.3), ((s * 4.6, 28.6, 1.6), (s * 2.2, -1.4, 2), 1.2), ((s * 4.6, 28.4, -2.6), (s * .9, -4, -.6), .9)])
    for x in (-3, -1, 1.2, 3.2): espeto(m, h, [((x, 28.6, 4.4), (x * .35, -2.4, 2.6), 1.4)])
    m.tubo(h, [[4.75, 26, .2], [4.9, 24.2, .2]], .1, "ouro", 4); m.cristal(h, (4.9, 24.4, .2), (4.9, 22.3, .2), .5, "rubi", 5, .45)
    if fase == "purgatorio":   # cabelo comprido, barba por fazer e aura
        for i, x in enumerate((-3.6, -1.8, 0, 1.8, 3.6)): cadeia(m, h, f"longo{i}", [(x, 30, 4.4), (x * 1.2, 26, 5.8), (x * 1.3, 21, 6), (x * 1.15, 16 - (i % 2), 5.2)], lambda t: 1.5 * (1 - t ** 2.2) + .05, 3, 4)
        for i in range(7): x = -3 + i; mecha(m, h, [(x, 25.2, -4.2), (x * .95, 24.4, -4.7), (x * .8, 23.2, -4.6)], .5)
        for s in (1, -1): m.esfera(h, .5, "rubro", (s * 2, 27.7, -4.1), 8, 6, estica=(1.5, .7, .5))
        for i in range(9): t = i * .7; b = V(6 * cos(t), 12 + (i % 3) * 4, 1.4 + 2.4 * abs(sen(t))); m.osso(f"brasa{i}", tuple(b), "body"); m.cristal(f"brasa{i}", b, b + V(cos(t) * 2.6, 5, abs(sen(t)) * 2.6), .7, "rubro", 4, .3); MOVE.setdefault(m.id, []).append((f"brasa{i}", 9, i))
    return m.salva()
# ---------------------------------------------------------------- Meliodas
def cabo_dragao(m, o, f, k=1):
    """punho de cabeça de dragão; f leva (x, y, z) locais (y = para o pomo) ao lugar certo"""
    m.tubo(o, [f(0, y, 0) for y in (0, 2, 4.4)], [.62 * k, .74 * k, .62 * k], "couro", 8, (3, 1)); m.tubo(o, [f(x, .1 + abs(x) * .16, 0) for x in np.linspace(-2.6, 2.6, 9)], [.2 * k, .5 * k, .62 * k, .72 * k, .8 * k, .72 * k, .62 * k, .5 * k, .2 * k], "verde", 7); m.tubo(o, [f(0, 4.2, 0), f(0, 5.4, 0), f(0, 6.4, -.5), f(0, 6.7, -1.9), f(0, 6.4, -3)], [.75 * k, 1.05 * k, 1.1 * k, .8 * k, .3 * k], "verde", 8)
    for s in (1, -1): m.esfera(o, .26 * k, "olho", f(s * .72, 6.9, -1), 8, 5); m.tubo(o, [f(s * .6, 6.8, 0), f(s * 1.2, 7.8, .8), f(s * 1.1, 8.6, 2)], [.34 * k, .24 * k, .03], "osso", 5)
def meliodas(ident, q):
    pret = lambda h, w: rgba(mistura((8, 4, 16), (54, 20, 92), ruido(h, w, 5, 5) * 1.4 - .3)); rx = brilho(32, 32, (140, 40, 230), (236, 190, 255)); a = tinta((240, 192, 74), (255, 246, 186), 71, dict(verde=osso_tex(48, 48, (52, 118, 70), 4), couro=pano(40, 48, (110, 66, 40), 7), olho=brilho(16, 16, (255, 60, 40), (255, 230, 160)), osso=osso_tex(32, 32, (226, 216, 190), 8), trevas=pret(64, 96), borda=rx, preto=rgba(np.ones((16, 16, 3)) * (10, 4, 18)))); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (12, 8, 1.6) if q >= 2 else (5, 5, 1.5)); corpo(m); h = "head"
    calota(m, h, lambda f, l: 30.6 if f > .55 else 25.2 if f < -.2 else 27.2); g = np.random.default_rng(9); L = []
    for i in range(26): t = i * 2.4; r = 4.2 * math.sqrt((i + .5) / 26); x, z = r * cos(t), r * sen(t); L.append(((x, 32.7 - r * .25, z), (x * .62, 2.4 - r * .18 + g.random() * 1.2, z * .55 + .5), 1.5))
    espeto(m, h, L); franja(m, h, [(-3.8, -4.6, 26.4), (-2.8, -3.6, 28), (-1.6, -1.2, 28.6), (-.4, -.9, 29.3), (.8, 1.4, 28.4), (2, 3, 28.4), (3.4, 4.5, 26.4)], w=1.35)
    for s in (1, -1): espeto(m, h, [((s * 4.5, 30, z), (s * 2.2, -2 - abs(z) * .2, z * .3), 1.4) for z in (-2.6, -.6, 1.6, 3.4)]); espeto(m, h, [((s * 4.6, 27.8, z), (s * 1.2, -2.4, z * .2), 1.2) for z in (-1.6, .6, 2.8)])
    for x in (-3.2, -1.2, 1, 3.1): espeto(m, h, [((x, 29, 4.4), (x * .3, -3, 2), 1.5), ((x, 26.6, 4.6), (x * .2, -2.6, .8), 1.3)])
    # bainha atravessada nas costas; o cabo some quando a espada está na mão
    e = V(5.2, 23.6, 3.2); d = V(-9.2, -13.4, .3); d /= np.linalg.norm(d); l = np.cross(d, [0, 0, 1.]); f = lambda x, y, z: list(e - d * y + l * x + V(0, 0, z)); m.tubo("body", [e, e + d * 1, e + d * 13, e + d * 15.4], [1.15, 1.25, 1.05, .3], "couro", 8, (3, 1), chato=.55, sobe=(0, 0, 1)); [m.tubo("body", [e + d * y, e + d * (y + 1.1)], [1.36, 1.36], "ouro", 8, chato=.6, sobe=(0, 0, 1)) for y in (.1, 6, 12.6)]
    m.tubo("body", [[4.6, 23.4, 2.4], [4.4, 24.3, 0], [3.4, 22.6, -2.5], [-1, 18, -2.6], [-4.4, 13.8, -2.3], [-4.6, 13.2, 0], [-3.6, 13.4, 2.4]], .42, "couro", 6, chato=1.4); m.esfera("body", .75, "ouro", (.8, 20, -2.8), 10, 6, estica=(1, 1, .5)); m.osso("cabo", tuple(e), "body"); cabo_dragao(m, "cabo", f)
    if q >= 1:   # marca do demônio, olhos negros
        for s in (1, -1): m.esfera(h, .72, "preto", (s * 2, 27.6, -4.02), 10, 6, estica=(1.35, .8, .25)); m.esfera(h, .24, "borda", (s * 2, 27.6, -4.25), 8, 5, estica=(1, 1.3, .3))
        esp = lambda cx, cy, r, v, s=1, z=-4.3: [[cx + s * r * (1 - t) * cos(v * t * 6.28), cy + r * (1 - t) * sen(v * t * 6.28), z] for t in np.linspace(0, .9, 26)]; m.tubo(h, esp(1.6, 30.2, 1.7, 1.5), [.34 * (1 - .6 * j / 25) for j in range(26)], "preto", 5); m.tubo(h, [[3.1, 30, -4.3], [3.8, 28.6, -4.35], [3.5, 26.6, -4.35], [3.9, 25.2, -4.2]], [.34, .4, .3, .04], "preto", 5); m.osso("fumo", (0, 24, 0), "body"); g = np.random.default_rng(3)
        for i in range(7 + q * 3): t = i * 2.4; b = V(5.2 * cos(t), 12 + 9 * g.random(), 1.6 + 2 * abs(sen(t))); n = f"fumo{i}"; m.osso(n, tuple(b), "fumo"); m.tubo(n, [b + V(cos(t) * k * 3 + sen(k * 5) * .8, 6 * k, abs(sen(t)) * k * 3) for k in np.linspace(0, 1, 9)], [1.05 * sen(PI * min(1, .15 + .85 * k)) + .03 for k in np.linspace(0, 1, 9)], "trevas", 6); MOVE.setdefault(m.id, []).append((n, 10, i))
    if q >= 2: trevas_asas(m, .92 if q == 2 else 1.25, "trevas", "borda"); membros(m); [m.tubo(o, [[x + 2.35 * cos(t * 7), 21 - 8.6 * t, 2.35 * sen(t * 7)] for t in np.linspace(0, 1, 26)], .3, "preto", 5) for o, x in (("rightArm", -6), ("leftArm", 6))]
    if q == 3:
        for s in (1, -1): m.tubo(h, [[s * 3.4, 31.6, -1.4], [s * 6, 34, -2.2], [s * 6.6, 38, -1.6], [s * 4.8, 41.4, .4]], [1.25, 1.1, .75, .04], "trevas", 8); m.tubo(h, [[s * 3.6, 31.8, -2.2], [s * 6.2, 34.2, -3], [s * 6.8, 38, -2.1], [s * 4.9, 41, .1]], [.3, .3, .2, .03], "borda", 5); m.torno("body", [(2.4, 0), (3.6, .8), (3.1, 2.2), (.05, 3.4)], "trevas", (s * 6, 23, 0), "y", 12, (1, 1)); [m.cristal("body", (s * (6 + k), 25, k - 1), (s * (9 + k * 2), 30 - k, k), .8, "borda", 4, .3) for k in range(3)]
        m.osso("coroa", (0, 30, 5), "head"); anel(m, "coroa", (0, 30, 6), 10, .5, "borda", "z", 40); [m.cristal("coroa", V(0, 30, 6) + V(cos(t), sen(t), 0) * 9.6, V(0, 30, 6) + V(cos(t), sen(t), 0) * (16 if i % 2 else 12.6), 1, "trevas" if i % 2 else "borda", 4, .3) for i, t in enumerate(np.linspace(0, 2 * PI, 14, endpoint=False))]; MOVE[m.id].append(("coroa", "gira_z", -22))
    return m.salva()
# ---------------------------------------------------------------- Elizabeth
def elizabeth(ident, deusa):
    tri = runas(96, (255, 140, 20), (255, 240, 170), 4); a = tinta((178, 188, 214), (250, 252, 255), 81, dict(azul=gema(32, 32, (60, 130, 240)), pena=rgba(mistura((226, 232, 250), (255, 255, 255), ruido(64, 48, 3) * 1.2), 120), dourada=rgba(mistura((255, 214, 120), (255, 250, 214), ruido(48, 48, 4) * 1.3), 60), tri=tri, laranja=brilho(32, 32, (255, 140, 20), (255, 246, 180)))); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (13, 9, 1.6) if deusa else (5, 5, 1.5)); corpo(m); h = "head"
    calota(m, h, lambda f, l: 30.6 if f > .55 else 24.2 if f < -.2 else 26, 4.8); franja(m, h, [(-3.9, -4.7, 24), (-3.2, -3.6, 25), (-2.2, -2.4, 25.8), (-1.2, -1.1, 26.8), (0, .2, 28.6), (1.4, 1.8, 28.8), (2.8, 3.4, 28), (3.9, 4.6, 24.6)], w=1.35)
    for i, x in enumerate((-4, -2.4, -.8, .8, 2.4, 4)): cadeia(m, h, f"longo{i}", [(x * .95, 31, 4), (x * 1.12, 27, 5.6), (x * 1.25, 21, 5.8), (x * 1.3, 14, 5), (x * 1.1 + sen(i * 2) * .8, 7.6 + (i % 2) * 1.2, 4.2)], lambda t: 1.75 * (.8 + .5 * t) * (1 - t ** 3) + .05, 4, 2.6)
    for s in (1, -1): cadeia(m, h, "lado" + ("e" if s > 0 else "d"), [(s * 4.6, 29, -2.4), (s * 5.4, 25, -3), (s * 5.1, 19, -3), (s * 4.4, 14, -2.6)], lambda t: 1.15 * (1 - t ** 2.4) + .05, 3, 2.4)
    m.tubo(h, [[4.9, 25.8, -.6], [5.1, 24.4, -.6]], .09, "ouro", 4); m.esfera(h, .72, "azul", (5.1, 23.7, -.6), 10, 7); anel(m, h, (5.1, 23.7, -.6), .86, .12, "ouro", "z", 14)
    if deusa:
        asas(m, 1.08, "pena", "dourada"); m.osso("halo", (0, 35.6, .5), "head"); anel(m, "halo", (0, 35.8, .5), 4.6, .3, "laranja", "y", 32); anel(m, "halo", (0, 35.8, .5), 5.6, .12, "dourada", "y", 32); MOVE[m.id].append(("halo", "gira", 40))
        for s in (1, -1): m.esfera(h, .66, "laranja", (s * 2, 27.6, -4), 10, 6, estica=(1.3, .95, .3))
        m.osso("selo_", (0, 21, 9), "body"); m.quad("selo_", [(9, 32, 9.4), (-9, 32, 9.4), (-9, 14, 9.4), (9, 14, 9.4)], "tri"); MOVE[m.id].append(("selo_", "pulsa", 5))
    return m.salva()
# ---------------------------------------------------------------- Escanor
def escanor(ident, q):
    fogo = brilho(48, 48, (255, 110, 10), (255, 244, 170)); a = tinta((206, 98, 26), (255, 178, 84), 91, dict(fogo=fogo, sol=rgba(mistura((255, 196, 60), (255, 255, 220), ruido(48, 48, 3) * 1.3), LUZ), raio=runas(128, (255, 120, 10), (255, 246, 180), 5), lente=rgba(np.ones((16, 16, 3)) * (214, 236, 255), LUZ)), 512); a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, (6, 6, 1.7)); corpo(m); h = "head"
    calota(m, h, lambda f, l: 31.2 if f > .5 else 25.6 if f < -.2 else 27.8, 4.6, 32.8 if not q else 33); g = np.random.default_rng(4); n = 14 if not q else 24
    for i in range(n): t = i * 2.4; r = 4 * math.sqrt((i + .5) / n); x, z = r * cos(t), r * sen(t); espeto(m, h, [((x, 32.7 - r * .22, z), ((x * .3, .9, z * .2 + 1.6) if not q else (x * .5, 2.6 + g.random() * (1.4 + q), z * .35 + 1.8)), 1.45)])
    for s in (1, -1):   # costeletas e bigode
        mecha(m, h, [(s * 4.4, 29.5, -2.6), (s * 4.7, 27, -3), (s * 4.5, 25.2, -3.4)], .85); k = 1 if q else .72; mecha(m, h, [(s * .2, 25.9, -4.35), (s * 1.5 * k, 26.1, -4.9), (s * 2.9 * k, 25.5, -5), (s * 4.3 * k, 26.6 if q else 25.2, -4.7)], .78 * k, chato=.8); m.tubo(h, [[s * .9, 28.9, -4.3], [s * 2, 29.2, -4.4], [s * 3.2, 28.9, -4.2]], [.2, .36, .1], "fio", 5)
        if not q: anel(m, h, (s * 2.05, 27.7, -4.6), 1.35, .17, "prata", "z", 20); m.tubo(h, [[s * 3.4, 28, -4.6], [s * 4.75, 28, -3.4], [s * 4.8, 27.8, .6]], .12, "prata", 5); m.tubo(h, [[s * 2 - .5, 28.3, -4.75], [s * 2 + .4, 28.6, -4.75]], .09, "lente", 4)
    if not q: m.tubo(h, [[-.7, 27.9, -4.7], [0, 28.1, -4.8], [.7, 27.9, -4.7]], .12, "prata", 5)
    if q:
        m.osso("juba", (0, 30, 3), "head")
        for i in range(13): t = -1.9 + i * .317; b = V(4.4 * sen(t), 29 + 3 * cos(t), 3.6); n_ = f"juba{i}"; m.osso(n_, tuple(b), "juba"); L = 3.4 + 2.6 * (q - 1) + (i % 2) * 1.2; m.tubo(n_, [b + V(sen(t) * L * k + sen(k * 6 + i) * .5, cos(t) * L * k + .8 * k, 1.6 * k) for k in np.linspace(0, 1, 9)], [1.15 * (.5 + 1.3 * k - 1.78 * k * k) + .02 for k in np.linspace(0, 1, 9)], "fogo", 6); MOVE.setdefault(m.id, []).append((n_, 8, i))
    if q == 2:
        membros(m); m.osso("disco", (0, 25, 7), "body"); m.quad("disco", [(17, 42, 7.5), (-17, 42, 7.5), (-17, 8, 7.5), (17, 8, 7.5)], "raio"); MOVE[m.id].append(("disco", "gira_z", 24)); m.osso("solzinho", (0, 44, 2), "body"); m.esfera("solzinho", 3.4, "sol", (0, 44, 2), 16, 10); [m.cristal("solzinho", V(0, 44, 2) + V(cos(t), sen(t), 0) * 3.4, V(0, 44, 2) + V(cos(t), sen(t), 0) * (6.6 if i % 2 else 5.2), .8, "fogo", 4, .3) for i, t in enumerate(np.linspace(0, 2 * PI, 12, endpoint=False))]; MOVE[m.id].append(("solzinho", "gira_z", -40))
        for o, x in (("rightArm", -6), ("leftArm", 6)):
            for i in range(6): t = i * 1.047; b = V(x + 2.4 * cos(t), 13 + (i % 3) * 3, 2.4 * sen(t)); n_ = f"brasa{o}{i}"; m.osso(n_, tuple(b), o); m.tubo(n_, [b + V(cos(t) * k * 1.6, 4.6 * k, sen(t) * k * 1.6) for k in np.linspace(0, 1, 7)], [.8 * (.5 + 1.3 * k - 1.78 * k * k) + .02 for k in np.linspace(0, 1, 7)], "fogo", 5); MOVE[m.id].append((n_, 9, i))
        for s in (1, -1): m.esfera(h, .55, "sol", (s * 2, 27.6, -4), 8, 6, estica=(1.4, .8, .3))
    return m.salva()

def gera():
    q = dict(diane=diane("diane", 0), diane_danca=diane("diane_danca", 1))
    for i, n in enumerate(("gowther", "gowther_armadura", "gowther_altruismo")): q[n] = gowther(n, i)
    for n, f in (("ban", ""), ("ban_osso", "osso"), ("ban_carne", "carne"), ("ban_ferido", "ferido"), ("ban_purgatorio", "purgatorio")): q[n] = ban(n, f)
    for i, n in enumerate(("meliodas", "meliodas_marca", "meliodas_assalto", "meliodas_rei")): q[n] = meliodas(n, i)
    q["elizabeth"] = elizabeth("elizabeth", 0); q["elizabeth_deusa"] = elizabeth("elizabeth_deusa", 1)
    for i, n in enumerate(("escanor", "escanor_dia", "escanor_unico")): q[n] = escanor(n, i)
    return q
if __name__ == "__main__": print(gera())
