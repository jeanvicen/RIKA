"""Suzaki NJ: traje, lâminas, orbe e peças de efeito. Personagem original (nome, forma, cores e símbolos próprios).
Usa o motor de malha do 7 Pecados (mesmo autor). x+ = esquerda do personagem, y+ = cima, z- = frente."""
import os, sys
import numpy as np
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ + "/Sete_Pecados_NJ_tools")
import malha
from malha import *
BP, RP = RAIZ + "/Suzaki_NJ_BP", RAIZ + "/Suzaki_NJ_RP"
malha.RP, malha.BP, malha.NS = RP, BP, "njsz"
N = "njsz:"
PETROLEO, NOITE, COBRE, AMBAR = (26, 66, 82), (15, 28, 38), (196, 112, 62), (232, 168, 74)
# energia: nome -> (borda, centro)
CORES = {"brasa": ((24, 120, 255), (206, 246, 255)), "furia": ((255, 46, 20), (255, 226, 150)), "jade": ((20, 200, 130), (226, 255, 236)),
         "ouro": ((255, 176, 30), (255, 250, 214)), "sombra": ((40, 16, 78), (150, 96, 255)), "vidro": ((120, 206, 236), (255, 255, 255))}

# ------------------------------------------------------------ ajudas de forma
def anel_super(cx, y, cz, hx, hz, p=6, seg=20, abre=None):
    """anel arredondado que envolve um corpo quadrado de Minecraft sem deixar a pele furar"""
    L = []
    for i in range(seg + 1):
        t = 2 * PI * (i % seg) / seg; c, s = cos(t), sen(t); f = lambda q: math.copysign(abs(q) ** (2 / p), q)
        L.append([cx + hx * f(c), y + (abre(t) if abre else 0), cz + hz * f(s)])
    return L
def casca(m, osso, sec, cel, p=6, seg=20, rep=(1, 1), abre=None):
    """sec = [(y, cx, cz, meia largura x, meia largura z)]"""
    A = [anel_super(cx, y, cz, hx, hz, p, seg, abre if i in (0,) else None) for i, (y, cx, cz, hx, hz) in enumerate(sec)]
    G = [[A[j][i] for j in range(len(A))] for i in range(seg + 1)]
    n = len(sec); m.grade(osso, G, cel, fora=(sum(s[1] for s in sec) / n, sum(s[0] for s in sec) / n, sum(s[2] for s in sec) / n), rep=rep)
def tampa(m, osso, sec, cel, p=6, seg=20):
    y, cx, cz, hx, hz = sec; A = anel_super(cx, y, cz, hx, hz, p, seg)
    m.grade(osso, [[[cx, y, cz], a] for a in A], cel)
def caixa(m, osso, c, t, cel, rot=0):
    """placa chanfrada"""
    hx, hy, hz = [q / 2 for q in t]; b = min(hx, hy, hz) * .5
    sec = [(c[1] - hy, c[0], c[2], hx - b, hz - b), (c[1] - hy + b, c[0], c[2], hx, hz), (c[1] + hy - b, c[0], c[2], hx, hz), (c[1] + hy, c[0], c[2], hx - b, hz - b)]
    casca(m, osso, sec, cel, 12, 8); tampa(m, osso, sec[-1], cel, 12, 8); tampa(m, osso, sec[0], cel, 12, 8)
def fita(m, pre, pai, ini, larg, seg, comp, cel, dirz=.12, curva=0, esp=.12, ponta=False, eixo="x"):
    """tira de pano em ossos encadeados: cada pedaço balança sozinho"""
    ant = pai; x, y, z = ini
    for i in range(seg):
        n = f"{pre}{i}"; m.osso(n, (x, y, z), ant); w0 = larg * (1 + curva * i / seg); w1 = larg * (1 + curva * (i + 1) / seg)
        y1, z1 = y - comp, z + dirz * comp; pt = ponta and i == seg - 1; G = []
        for k in range(5):
            u = k / 4 * 2 - 1; bo = esp * 2.2 * (1 - u * u); L = []
            for q in range(4):
                v = q / 3; w = (w0 + (w1 - w0) * v) / 2 * (1 - .55 * v if pt else 1); yy = y + (y1 - y) * v - (abs(u) * -.8 * v if pt else 0); a, b = u * w, z + (z1 - z) * v + bo
                L.append([x + a, yy, b] if eixo == "x" else [x + b - z, yy, z + a])
            G.append(L)
        A = m.a; c = A.c[cel]; m.grade(n, G, f"{cel}_{i}" if f"{cel}_{i}" in A.c else cel, facetas=False); ant = n; y, z = y1, z1

# ------------------------------------------------------------ texturas do traje
def tecido(h, w, cor, sd, barra=None, fios=0, gasto=.12):
    """pano trançado com dobras, costura e fios soltos claros"""
    a = pano(h, w, cor, sd)[..., :3].astype(float); y, x = np.mgrid[0:h, 0:w]; n = ruido(h, w, sd + 3, 5)
    a *= (1 + ((x // 2 + y // 2) % 2) * .09)[..., None]; a = mistura(a, np.array(cor) * 1.75 + 14, np.clip((n - .68) * 4, 0, 1) * gasto * 4)
    g = np.random.default_rng(sd)
    for _ in range(fios):
        x0, y0, t = g.integers(0, w), g.integers(0, h), g.integers(5, 14)
        for k in range(t): a[(y0 + k) % h, (x0 + int(1.6 * sen(k * .5))) % w] = np.array(cor) * 1.9 + 22
    if barra is not None:
        b = max(3, h // 9); a[-b:] = metal(b, w, barra, sd, False)[..., :3] * .9; a[-b - 1] *= .4
        for q in range(0, w, 6): a[-b - 4:-b - 2, q:q + 3] = np.array(barra) * .95
    return rgba(a)
def bandagem(h, w, cor, sd):
    y, x = np.mgrid[0:h, 0:w].astype(float); f = ((y + x * .35) % 9) / 9; n = ruido(h, w, sd, 5); return rgba(np.array(cor, float) * (.62 + .42 * np.sin(f * PI) + (n - .5) * .3)[..., None])
def placa_tex(h, w, cor, sd, energia=None):
    a = metal(h, w, cor, sd).astype(float); y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h
    for q in (.12, .88):
        for r_ in (.14, .86): d = np.hypot((u - q) * w, (v - r_) * h); a[d < 2.4, :3] = np.array(cor) * 1.35; a[(d >= 2.4) & (d < 3.4), :3] *= .4
    if energia is not None:   # emblema: duas brasas em gancho girando uma na outra
        m = np.zeros((h, w), bool)
        for s in (0, PI):
            for t in np.linspace(0, 3.5, 70): cx, cy = .5 + cos(t + s) * (.05 + t * .075), .5 + sen(t + s) * (.05 + t * .075); m |= np.hypot((u - cx) * w, (v - cy) * h) < (.07 - t * .013) * h
        a[m, :3] = energia; a[m, 3] = LUZ
    return np.clip(a, 0, 255).astype("uint8")
def atlas_traje(energia, tinta):
    a = Atlas(512); E1, E2 = CORES[energia]; P_ = tuple(int(x) for x in np.array(PETROLEO) * .55 + np.array(tinta) * .45) if tinta else PETROLEO
    a.poe("capuz", tecido(96, 128, P_, 1, None, 16)); a.poe("jaqueta", tecido(96, 128, P_, 2, None, 18)); a.poe("escuro", tecido(96, 96, NOITE, 3, None, 14)); a.poe("calca", tecido(96, 96, NOITE, 4, None, 16))
    a.poe("manga", tecido(96, 96, P_, 5, COBRE, 10)); a.poe("faixa", bandagem(48, 96, (196, 184, 160), 6)); a.poe("saia", tecido(72, 64, P_, 7, COBRE, 12)); a.poe("saia_l", tecido(72, 64, NOITE, 8, COBRE, 12)); a.poe("cobre", metal(32, 64, COBRE, 9)); a.poe("cinto", filigrana(32, 64, AMBAR, NOITE, 10))
    a.poe("placa", placa_tex(64, 64, COBRE, 11)); a.poe("emblema", placa_tex(64, 64, COBRE, 12, E2)); a.poe("ferro", metal(32, 48, (78, 88, 98), 13)); a.poe("vazio", rgba(np.zeros((16, 16, 3)) + 7)); a.poe("olho", brilho(16, 32, E1, E2)); a.poe("fio", brilho(8, 32, E1, E2, 90)); a.poe("fio_pano", rgba(np.zeros((8, 32, 3)) + np.array(P_) * 1.7)); a.poe("corda", bandagem(16, 64, (120, 78, 44), 14)); a.poe("couro", pano(32, 48, (62, 40, 30), 15)); a.poe("bainha", metal(32, 64, (24, 44, 56), 16))
    for i in range(6):   # cachecol: petróleo que vira cobre e termina em brasa
        k = i / 5; c = np.array(P_) * (1 - k) * 1.15 + np.array(COBRE) * k; t = tecido(48, 40, c, 20 + i, None, 6).astype(float)
        if i == 5: v = np.linspace(0, 1, 48); nz = ruido(48, 40, 33, 5); q = v[:, None] + (nz - .5) * .7 > .72; t[q, :3] = np.where(nz[q][:, None] > .5, E2, E1); t[q, 3] = LUZ
        a.poe(f"cachecol_{i}", t.astype("uint8"))
    a.poe("cachecol", tecido(32, 96, np.array(P_) * 1.15, 40, None, 8)); return a

CORPO = (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("leftArm", (5, 22, 0), "body"), ("rightLeg", (-1.9, 12, 0), "root"), ("leftLeg", (1.9, 12, 0), "root"))
def traje(a, ident):
    m = Modelo(ident, a, (4, 4, 1))
    for n, p, q in CORPO: m.osso(n, p, q)
    # ---- cabeça: capuz pontudo com abertura, meia-máscara de cobre e fresta dos olhos
    h = "head"; seg = 24
    sec = [(23.4, 0, .1, 4.5, 4.5), (25, 0, .1, 4.62, 4.62), (28, 0, .15, 4.7, 4.72), (31, 0, .2, 4.72, 4.75), (32.35, 0, .2, 4.7, 4.75), (33.4, 0, .7, 3.9, 4.1), (34.1, 0, 1.6, 2.1, 2.4), (34.35, 0, 2.2, .01, .01)]
    A = [anel_super(cx, y, cz, hx, hz, 6 if y < 33 else 3.4, seg) for y, cx, cz, hx, hz in sec]
    m.grade(h, [[A[j][i] for j in range(len(A))] for i in range(seg + 1)], "capuz", fora=(0, 28, 0))
    # sombra do rosto e olhos acesos
    f = -4.86; m.grade(h, [[[x, y, f - .02 * (4 - abs(x))] for y in (30.6, 27.1)] for x in np.linspace(-3.9, 3.9, 7)], "vazio", fora=(0, 28, 0))
    for s in (-1, 1): m.grade(h, [[[s * (1.0 + u * 2.2), 28.55 + u * .75 + d * (.5 - .32 * u), f - .16] for d in (1, -1)] for u in (0, .33, .66, 1)], "olho", fora=(0, 28, 0))
    # borda do capuz
    m.tubo(h, [(-4.1, 26.8, f), (-4.3, 29, f - .1), (-3.9, 30.8, f - .25), (-2, 31.5, f - .5), (0, 31.9, f - .75), (2, 31.5, f - .5), (3.9, 30.8, f - .25), (4.3, 29, f - .1), (4.1, 26.8, f)], .42, "cinto", 6, rep=(1, 1))
    # meia-máscara facetada, com respiros e queixo em quilha
    for s in (-1, 1):
        P = [[(0, 27.6, f - 1.0), (0, 25.6, f - 1.35), (0, 23.5, f - .75)], [(s * 1.7, 27.35, f - .62), (s * 1.7, 25.4, f - .82), (s * 1.5, 23.4, f - .4)], [(s * 3.3, 27.5, f - .22), (s * 3.3, 25.5, f - .3), (s * 2.9, 23.6, f - .1)], [(s * 4.85, 28.3, f + 1.2), (s * 4.85, 26.2, f + 1.2), (s * 4.75, 24.4, f + 1.4)], [(s * 5.0, 28.6, f + 4.2), (s * 5.0, 27.1, f + 4.2), (s * 5.0, 26.3, f + 4.0)]]
        m.grade(h, P, "placa", fora=(0, 26, 0), facetas=True)
        for k in range(3): m.tubo(h, [(s * (1.1 + k * .1), 26.35 - k * .7, f - .98 + k * .06), (s * 2.7, 26.75 - k * .7, f - .52)], .13, "olho", 4)
        m.cristal(h, (s * 4.9, 27.6, f + 3.4), (s * 6.3, 30.6, f + 5.6), .62, "cobre", 5, .3)
    m.placa(h, [(-1.25, 33.6, -4.75), (1.25, 33.6, -4.75), (1.0, 31.7, -5.75), (-1.0, 31.7, -5.75)], "emblema")
    # ---- tronco
    b = "body"; casca(m, b, [(11.6, 0, 0, 4.42, 2.5), (14, 0, 0, 4.36, 2.46), (18, 0, 0, 4.5, 2.6), (22, 0, 0, 4.6, 2.62), (24.15, 0, 0, 4.35, 2.45)], "jaqueta", 7, 24); tampa(m, b, (24.15, 0, 0, 4.35, 2.45), "jaqueta", 7, 24)
    for s, z in ((1, -2.86), (-1, -2.76)): m.grade(b, [[[s * 4.2 * (1 - v) - s * .9 * v + d * 1.05, 23.9 - v * 9.6, z - .12 * sen(v * PI)] for v in np.linspace(0, 1, 6)] for d in (-1, 0, 1)], "escuro", fora=(0, 18, 0))   # transpasse
    m.grade(b, [[[x, y, -2.98 - .35 * (1 - (x / 2.6) ** 2)] for y in (22.4, 20.4, 18.2)] for x in (-2.6, -1.3, 0, 1.3, 2.6)], "placa", fora=(0, 18, 0), facetas=True)
    casca(m, b, [(11.9, 0, 0, 4.62, 2.74), (12.3, 0, 0, 4.78, 2.9), (13.9, 0, 0, 4.78, 2.9), (14.3, 0, 0, 4.6, 2.72)], "cinto", 7, 24, (4, 1)); m.torno(b, [(.01, -.5), (1.1, -.42), (1.35, 0), (1.1, .3), (.01, .3)], "cobre", (0, 13.1, -3.1), "z", 10); m.esfera(b, .62, "olho", (0, 13.1, -3.55), 10, 6)
    m.tubo(b, [(-4.5, 23.2, -2.3), (-1, 19, -3.35), (3.2, 14.4, -3)], .32, "corda", 6, (1, 4)); m.tubo(b, [(4.6, 21.5, 2.2), (0, 18.5, 2.95), (-4.4, 14.5, 2.4)], .32, "corda", 6, (1, 4))
    for i in range(4): t = i / 3; c = (-2.9 + t * 4.4, 21.2 - t * 5.1, -3.62); m.lamina(b, [(-.1, .3, .12), (.1, .3, .12)], "ferro", c); m.cristal(b, (c[0], c[1] + 1.1, c[2]), (c[0] - .2, c[1] - 1.5, c[2]), .3, "ferro", 4, .55)   # agulhas na bandoleira
    for s in (-1, 1): m.torno(b, [(.01, -.3), (.55, -.3), (.62, 0), (.55, .3), (.01, .3)], "couro", (s * 3.6, 12.6, -3.0), "x", 8)
    # bainhas nas costas: a longa na diagonal e as duas curtas cruzadas na cintura
    m.osso("costas", (0, 18, 2.8), b)
    def bainha(p0, p1, r, cab=True):
        A, B = np.array(p0, float), np.array(p1, float); d = (B - A); q = [A + d * t + np.array([0, 0, .55 * sen(t * PI)]) for t in np.linspace(0, 1, 9)]; m.tubo("costas", q, [r * .8] + [r] * 7 + [r * .6], "bainha", 8, (1, 2), chato=.55); [m.tubo("costas", [A + d * t + np.array([0, 0, .55 * sen(t * PI)]) for t in (t0, t0 + .035)], r * 1.22, "cobre", 8, chato=.62) for t0 in (.02, .3, .62, .94)]
    bainha((4.6, 25.8, 3.5), (-6.2, 8.4, 3.9), .82); bainha((-5.4, 14.6, 3.2), (2.6, 11.4, 3.5), .56); bainha((5.4, 14.6, 3.6), (-2.6, 11.4, 4.0), .56)
    # ---- braços: manga, ombreira em lâminas, bandagem e manopla
    for s, o in ((-1, "rightArm"), (1, "leftArm")):
        c = s * 6; casca(m, o, [(15.8, c, 0, 2.62, 2.62), (17, c, 0, 2.5, 2.5), (20, c, 0, 2.4, 2.4), (23, c, 0, 2.42, 2.42), (24.3, c, 0, 2.2, 2.2)], "manga", 6); tampa(m, o, (24.3, c, 0, 2.2, 2.2), "manga")
        casca(m, o, [(12.6, c, 0, 2.3, 2.3), (14.5, c, 0, 2.32, 2.32), (16.4, c, 0, 2.34, 2.34)], "faixa", 6, 20, (2, 1)); casca(m, o, [(11.75, c, 0, 2.32, 2.32), (13.2, c, 0, 2.36, 2.36)], "couro", 6); tampa(m, o, (11.75, c, 0, 2.32, 2.32), "couro")
        m.grade(o, [[[c + s * (2.55 + .3 * (1 - abs(z) / 2)), y, z * (1 - .1 * k)] for z in (-2, -.7, .7, 2)] for k, y in enumerate((16.9, 15.2, 13.2))], "placa", fora=(c, 15, 0), facetas=True)
        for k in range(3): y = 24.7 - k * 1.45; e = 2.75 + k * .32; m.grade(o, [[[c + s * (e * cos(t) * .62 + .55 + (0 if q == 0 else .5)), y + (.55 * cos(t) if q == 0 else -1.45), 2.95 * sen(t)] for q in (0, 1)] for t in np.linspace(-PI / 2, PI / 2, 8)], "cobre" if k % 2 == 0 else "placa", fora=(c - s * 2, y - 1, 0), facetas=True)
        for k in range(2):     # fios soltos da manga
            m.osso(f"fio{'de'[s > 0]}{k}", (c + s * 1.4, 16, 2.2 - k * 3.6), o); m.tubo(f"fio{'de'[s > 0]}{k}", [(c + s * 1.4, 16, 2.4 - k * 3.9), (c + s * 1.7, 14.2, 2.9 - k * 4.4), (c + s * 1.3, 12.4, 3.1 - k * 4.8)], [.09, .07, .03], "fio_pano", 4)
    # ---- pernas: calça larga presa na canela, joelheira e tabi
    for s, o in ((-1, "rightLeg"), (1, "leftLeg")):
        c = s * 1.9; casca(m, o, [(5.2, c, 0, 2.3, 2.34), (5.9, c, 0, 2.72, 2.86), (8, c, 0, 2.6, 2.74), (10.5, c, 0, 2.4, 2.5), (12.2, c, 0, 2.3, 2.36)], "calca", 6)
        casca(m, o, [(1.4, c, 0, 2.24, 2.28), (3.2, c, 0, 2.28, 2.32), (5.5, c, 0, 2.3, 2.36)], "faixa", 6, 20, (2, 1)); casca(m, o, [(-.02, c, -.35, 2.3, 2.75), (.5, c, -.35, 2.36, 2.85), (1.2, c, -.2, 2.34, 2.6), (1.9, c, 0, 2.3, 2.34)], "couro", 6); tampa(m, o, (.0, c, -.35, 2.3, 2.75), "couro")
        m.grade(o, [[[c + x, y, -2.72 - .5 * (1 - (x / 1.7) ** 2) - (.35 if k == 1 else 0)] for x in (-1.7, -.6, .6, 1.7)] for k, y in enumerate((8.6, 7.0, 5.2))], "placa", fora=(c, 7, 0), facetas=True); m.grade(o, [[[c + x, y, -2.4 - .3 * (1 - (x / 1.5) ** 2)] for x in (-1.5, 0, 1.5)] for y in (4.8, 2.0)], "cobre", fora=(c, 3, 0), facetas=True)
    # ---- panos que se mexem: saiote em quatro abas, cachecol duplo comprido e fios de brasa
    fita(m, "abaf", "waist", (0, 12.4, -2.95), 4.6, 3, 2.5, "saia", -.08, .18, .2); fita(m, "abat", "waist", (0, 12.4, 2.8), 6.4, 4, 2.4, "saia", .1, .3, .3)
    for s, n in ((-1, "d"), (1, "e")): fita(m, "aba" + n, "waist", (s * 4.75, 12.4, .1), 4.4, 3, 2.5, "saia_l", .02 * s, .16, .2 * s, False, "z")
    m.osso("gola", (0, 24, 0), b); m.tubo("gola", [(5.3 * cos(t), 24.1 + .55 * sen(t * 2 + 1), 3.75 * sen(t) + .1) for t in np.linspace(0, 2 * PI, 19)], 1.12, "cachecol", 8, (1, 3), True, .8); m.tubo("gola", [(4.9 * cos(t), 25.0 + .4 * sen(t * 2), 3.6 * sen(t) + .35) for t in np.linspace(0, 2 * PI, 19)], .85, "cachecol", 8, (1, 3), True, .8)
    for s, n in ((-1, "d"), (1, "e")): fita(m, "cauda" + n, "gola", (s * 2.1, 24.2, 3.9), 2.5, 6, 3.1, "cachecol", .3, .35, .22, True)
    for i, x in enumerate((-3.2, -1.1, 1.1, 3.2)): m.osso(f"brasa{i}", (x, 13.2, 3), "waist"); m.tubo(f"brasa{i}", [(x, 13.2, 3), (x * 1.05, 10.5, 3.8), (x * 1.1, 7.6, 4.2), (x * 1.05, 5.2, 4.9)], [.14, .12, .09, .02], "fio", 4)
    return m

# ------------------------------------------------------------ lâminas
def fio_lamina(h, w, energia, sd=0):
    """aço com linha de têmpera ondulada; u = comprimento, v = do gume (0) à espinha (1)"""
    u, v = uvg(h, w); n = ruido(h, w, sd, 5); a = mistura((206, 216, 224), (70, 82, 94), v * 1.15); on = .34 + .07 * np.sin(u * 40) + .05 * np.sin(u * 93 + 1) + (n - .5) * .14
    a[v < on] = a[v < on] * .35 + np.array((236, 242, 246)) * .65; a[np.abs(v - on) < .045] = (255, 255, 255); a += ((ruido(h, 6, sd + 2, 5) if False else n) - .5)[..., None] * 26; a[(v > .7) & (v < .78)] *= .55; al = np.full((h, w), 255.); g = v < .07; a[g] = CORES[energia][1]; al[g] = LUZ
    return rgba(a, al)
def trama(h, w, cor, fundo, sd):
    y, x = np.mgrid[0:h, 0:w].astype(float); p = h / 3; d = np.minimum(np.abs(((x + y) % p) - p / 2), np.abs(((x - y) % p) - p / 2)) / p; n = ruido(h, w, sd); return rgba(mistura(np.array(cor, float) * 1.05, fundo, (d > .27) * 1.) * (.82 + n * .36)[..., None])
def atlas_armas(energia):
    a = Atlas(256); E1, E2 = CORES[energia]; a.poe("aco", fio_lamina(64, 256, energia, 50)); a.poe("trama", trama(48, 96, (30, 74, 92), (222, 214, 196), 51)); a.poe("cobre", metal(32, 64, COBRE, 52)); a.poe("guarda", filigrana(64, 64, AMBAR, (92, 50, 30), 53)); a.poe("ferro", metal(32, 64, (92, 102, 112), 54)); a.poe("luz", brilho(16, 48, E1, E2)); a.poe("pano", tecido(48, 40, COBRE, 55, None, 6)); a.poe("nucleo", brilho(32, 32, E1, E2)); a.poe("vidro", cristal(48, 48, E1, E2, 56, 60)); a.poe("faisca", brilho(8, 64, E2, (255, 255, 255))); return a
MAO = lambda d: (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), (("rightArm", (-5, 22, 0), "body") if d else ("leftArm", (5, 22, 0), "body")), (("rightItem", (-6, 15, 1), "rightArm") if d else ("leftItem", (6, 15, 1), "leftArm")))
def lamina_curva(m, osso, c, y0, comp, larg, esp, curva, cel="aco", n=16, ponta=.12):
    """gume virado para -z; a curva joga a ponta para trás"""
    x0, _, z0 = c
    def sec(t):
        k = 1 if t < 1 - ponta else max(0, (1 - t) / ponta) ** .62; ce = z0 + curva * t * t; esq = ce - larg * (1 - .16 * t) * k * .62; esp_ = ce + larg * .38 * (1 - .16 * t); return y0 + comp * t, esq + (0 if k == 1 else (1 - k) * larg * .4), esp_
    T_ = list(np.linspace(0, 1 - ponta, n)) + [1 - ponta * q for q in (.7, .4, .18, 0)]
    for s in (-1, 1):
        G = []
        for t in T_: y, a, b = sec(t); G.append([[x0, y, a], [x0 + s * esp * .8, y, a + (b - a) * .42], [x0 + s * esp, y, a + (b - a) * .72], [x0 + s * esp * .15, y, b]])
        m.grade(osso, G, cel, fora=(x0, y0 + comp / 2, z0 + curva * .3), facetas=False)
def espada(m, o, c, cabo, comp, larg, esp, curva, guarda, fitas=None):
    """c = centro da empunhadura; a lâmina sobe em +y"""
    x, y, z = c; b, t = y - cabo / 2, y + cabo / 2; m.torno(o, [(.52, b + .1), (.6, b + cabo * .25), (.54, y), (.6, t - cabo * .2), (.56, t)], "trama", (x, 0, z), "y", 10, (1, 2), (.78, 1.1)); m.torno(o, [(.01, b - .55), (.5, b - .5), (.72, b - .1), (.66, b + .3)], "cobre", (x, 0, z), "y", 10, amassa=(.8, 1.12))
    m.torno(o, [(.01, t - .02), (guarda, t + .02), (guarda * 1.06, t + .2), (guarda, t + .38), (.01, t + .42)], "guarda", (x, 0, z), "y", 8, facetas=True, amassa=(.72, 1.15), fase=PI / 8); m.torno(o, [(.3, t + .4), (.44, t + .5), (.4, t + 1.25), (.2, t + 1.3)], "cobre", (x, 0, z), "y", 8, amassa=(.6, 1.35)); lamina_curva(m, o, (x, 0, z), t + .8, comp, larg, esp, curva)
def modelos_armas(a):
    r = {}
    m = Modelo("njsz.katana", a, (5, 5, 1)); [m.osso(*q) for q in MAO(1)]; m.osso("pose", (-6, 13, 0), "rightItem"); m.osso("espada", (-6, 13, 0), "pose"); espada(m, "espada", (-6, 13, 0), 5.6, 21, 1.55, .3, 2.6, 1.75)
    for k in range(2):     # fitas do pomo
        ant = "espada"; y = 9.8
        for i in range(3): n = f"laco{k}{i}"; m.osso(n, (-6 + (k - .5) * .5, y, .3), ant); m.grade(n, [[[-6 + (k - .5) * .5 + d * .32, y - q * 1.9, .3 + (k - .5) * .3] for q in (0, .5, 1)] for d in (-1, 1)], "pano"); ant = n; y -= 1.9
    r["katana"] = m
    m = Modelo("njsz.presas", a, (4, 4, 1)); [m.osso(*q) for q in MAO(1)]; [m.osso(*q) for q in MAO(0)[3:]]
    for d, s in (("d", -1), ("e", 1)): m.osso("pose" + d, (s * 6, 13, 0), "rightItem" if s < 0 else "leftItem"); o = m.osso("presa" + d, (s * 6, 13, 0), "pose" + d); espada(m, o, (s * 6, 13, 0), 4.0, 8.6, 1.5, .26, -1.5, 1.05); m.torno(o, [(.62, -.16), (.8, 0), (.62, .16), (.46, 0), (.62, -.16)], "ferro", (s * 6, 9.9, 0), "x", 12)
    r["presas"] = m
    m = Modelo("njsz.agulhas", a); [m.osso(*q) for q in MAO(1)]; m.osso("pose", (-6, 13, 0), "rightItem")
    for i in range(3): o = m.osso(f"ag{i}", (-6, 12, 0), "pose", (0, 0, (i - 1) * 17)); agulha(m, o, (-6, 12, 0))
    r["agulhas"] = m
    m = Modelo("njsz.orbe", a); [m.osso(*q) for q in MAO(1)]; m.osso("pose", (-6, 13, 0), "rightItem"); c = (-6, 13, 0); m.osso("orbe", c, "pose"); m.esfera("orbe", 1.25, "nucleo", c, 14, 9)
    for k in range(3): m.osso(f"anel{k}", c, "pose", ((0, 0, 0), (62, 0, 30), (-62, 0, -30))[k]); m.tubo(f"anel{k}", [(c[0] + 2.35 * cos(t), c[1], c[2] + 2.35 * sen(t)) for t in np.linspace(0, 2 * PI, 25)], .1, "luz", 5, fecha=True)
    m.osso("casca", c, "pose"); [m.cristal("casca", (c[0] + 1.75 * cos(t), c[1] - .8, c[2] + 1.75 * sen(t)), (c[0] + 1.95 * cos(t), c[1] + 1.1, c[2] + 1.95 * sen(t)), .34, "cobre", 4, .5) for t in np.linspace(0, 2 * PI, 6)[:5]]
    r["orbe"] = m; return r
def agulha(m, o, c, k=1.):
    x, y, z = c; m.cristal(o, (x, y + .6 * k, z), (x, y + 6.4 * k, z), .5 * k, "ferro", 4, .32); m.torno(o, [(.2 * k, y - 2 * k), (.27 * k, y - .6 * k), (.24 * k, y + .9 * k)], "trama", (x, 0, z), "y", 6); m.torno(o, [(.42 * k, -.12), (.58 * k, 0), (.42 * k, .12), (.3 * k, 0), (.42 * k, -.12)], "cobre", (x, y - 2.5 * k, z), "z", 10)

# ------------------------------------------------------------ peças de efeito (uma textura por cor)
def atlas_fx(cor):
    a = Atlas(256); E1, E2 = CORES[cor]; u, v = uvg(64, 256); n = ruido(64, 256, 60, 5); risc = np.asarray(Image.fromarray((ruido(64, 5, 61, 5) * 255).astype("uint8")).resize((256, 64)), float) / 255
    k = np.clip(1.25 - v * 1.1, 0, 1) * np.sin(np.clip(u, 0, 1) * PI) ** .45; al = np.where(k + (risc - .5) * 1.1 > .42, LUZ, 0); a.poe("corte", rgba(mistura(E1, E2, (1 - v) ** 1.6 * 1.25), al))     # rastro com cerdas de pincel
    u, v = uvg(48, 48); n = ruido(48, 48, 62, 5); a.poe("nucleo", rgba(mistura(E2, (255, 255, 255), n), LUZ)); a.poe("veu", rgba(mistura(E1, E2, n * .8), np.where(n > .52, LUZ, 0))); a.poe("solido", rgba(mistura(np.array(E1) * .75, E2, (n - .3) * 1.1), 60)); a.poe("chama", rgba(mistura(E2, E1, v * -1 + 1), np.where(n + v * .75 > .72, LUZ, 0))); a.poe("cristal", cristal(48, 48, E1, E2, 63, 40))
    a.poe("ferro", metal(32, 48, (92, 102, 112), 64)); a.poe("cobre", metal(32, 48, COBRE, 65)); a.poe("trama", trama(32, 48, (30, 74, 92), (222, 214, 196), 66)); a.poe("fio", brilho(16, 48, E1, E2)); a.poe("terra", madeira(48, 64, (104, 74, 50), 67)); a.poe("silhueta", rgba(mistura(np.array(E1) * .5, E1, ruido(48, 48, 68)), 40)); a.poe("escuro", rgba(np.zeros((32, 32, 3)) + (8, 6, 16), 120)); u, v = uvg(48, 64); a.poe("agua", rgba(mistura(E1, E2, np.clip(np.sin(v * 22 + np.sin(u * 9) * 1.6) - .25, 0, 1) + (v < .16)), 70)); return a
def modelos_fx(a):
    r = {}; C = (0, 8, 0)
    def novo(n, cx=(4, 4, 1)): m = Modelo("njsz.fx_" + n, a, cx); m.osso("raiz"); m.osso("eixo", C, "raiz"); m.osso("gira", C, "eixo"); r[n] = m; return m
    # corte: meia-lua larga em duas camadas, plano horizontal (o script inclina)
    m = novo("corte", (12, 12, 1))
    for cam, (R1, R2, y, ce) in enumerate(((22, 13, 0, "corte"), (21, 16.5, .5, "corte"), (21, 16.5, -.5, "corte"))): m.grade("gira", [[[R * sen(t), 8 + y + (R - 17) * .05, -R * cos(t) + 8] for R in (R1, (R1 + R2) / 2, R2 * (1 - .12 * cos(t * 1.2)))] for t in np.linspace(-1.45, 1.45, 19)], ce)
    m = novo("punho")
    for i in range(4): m.esfera("gira", 1.5, "nucleo", (-3 + i * 2, 9.1, -4.4), 8, 5, estica=(.75, 1.15, 1.2)); m.esfera("gira", 1.3, "solido", (-3 + i * 2, 6.6, -3.7), 8, 5, estica=(.78, 1.1, 1.1))
    casca(m, "gira", [(5.0, 0, -1, 3.3, 2.6), (6, 0, -1, 4.0, 3.3), (9.8, 0, -1, 4.2, 3.3), (10.8, 0, -1, 3.4, 2.6)], "solido", 5, 14); tampa(m, "gira", (10.8, 0, -1, 3.4, 2.6), "solido", 5, 14); m.esfera("gira", 1.5, "nucleo", (3.9, 7.6, -3), 8, 5, estica=(.8, .9, 1.7)); m.torno("gira", [(3.1, 2), (3.7, 5), (4.6, 9), (2.6, 15), (.05, 23)], "veu", (0, 8, 0), "z", 14); m.torno("gira", [(2.4, 2), (2.7, 6), (1.6, 12), (.05, 18)], "nucleo", (0, 8, 0), "z", 10)
    m = novo("esfera"); m.esfera("gira", 5, "nucleo", C, 16, 10); m.osso("veu", C, "eixo"); m.esfera("veu", 6.6, "veu", C, 18, 11); m.osso("veu2", C, "eixo"); m.esfera("veu2", 7.9, "veu", C, 18, 11, (2, 1))
    m = novo("eclipse", (6, 6, 1)); m.esfera("gira", 6.4, "escuro", C, 20, 12); m.osso("veu", C, "eixo", (18, 0, 12)); m.torno("veu", [(8, 0), (10, .35), (13.5, 0), (10, -.35), (8, 0)], "corte", C, "y", 28); m.osso("veu2", C, "eixo", (-14, 0, -8)); m.torno("veu2", [(7.2, 0), (8, .6), (9, 0), (8, -.6), (7.2, 0)], "nucleo", C, "y", 28)
    m = novo("onda", (14, 4, 1)); m.torno("gira", [(13, 0), (14.6, 3.6), (16, .4), (13, 0)], "veu", (0, .4, 0), "y", 32, (4, 1)); m.torno("gira", [(10, .1), (13.4, .5)], "corte", (0, .4, 0), "y", 32)
    m = novo("chama", (3, 6, 1)); [m.osso(f"l{k}", (0, 0, 0), "raiz") for k in range(3)]; [m.torno(f"l{k}", [(q * .9, h * 1.15) for q, h in ((2.2 - k * .6, 0), (3.9 - k, 4), (3.2 - k * .9, 9), (1.7 - k * .5, 15), (.05, 24 - k * 5))], ("chama", "chama", "nucleo")[k], (0, 0, 0), "y", 12, (2, 1), onda=lambda t, q, k=k: sen(t * 3 + k * 2) * q * .22) for k in range(3)]
    m = novo("raiz", (4, 6, 1))
    for k in range(5): t = 2 * PI * k / 5; m.tubo("raiz", [(5.5 * cos(t) * f, h, 5.5 * sen(t) * f) for f, h in ((1.35, -3), (1.4, 5), (1.15, 12), (.55, 19), (.12, 27))], [1.6, 1.35, 1.0, .6, .05], "terra", 7, (2, 1)); m.tubo("raiz", [(5.9 * cos(t + .22) * f, h, 5.9 * sen(t + .22) * f) for f, h in ((1.4, -2), (1.42, 5), (1.15, 12), (.55, 18))], [.25, .22, .18, .03], "fio", 4)
    m = novo("mare", (10, 6, 1)); m.grade("gira", [[[x, 0 + h * (1 - (x / 46) ** 2), z] for h, z in ((0, 14), (11, 9), (24, 3), (33, -5), (34, -12), (28, -17), (24, -15), (26, -9), (17, -2), (0, -4))] for x in np.linspace(-40, 40, 13)], "agua", rep=(3, 1))
    m = novo("cristal"); m.cristal("gira", (0, 8, 9), (0, 8, -12), 2.5, "cristal", 6, .55); [m.cristal("gira", (2.4 * cos(t), 8 + 2.4 * sen(t), 7), (3.4 * cos(t), 8 + 3.4 * sen(t), -2), .8, "cristal", 5, .5) for t in (0, 2.1, 4.2)]
    m = novo("raio", (6, 40, 14)); g = np.random.default_rng(5)
    for q in range(3):
        x = z = 0; P = [(0, 0, 0)]
        for i in range(1, 15): x += g.uniform(-9, 9) - x * .25; z += g.uniform(-9, 9) - z * .25; P.append((x, i * 32, z))
        m.tubo("gira", P, [2.0 - q * .5] * 14 + [.4], "nucleo" if q == 0 else "fio", 5, facetas=True)
    m = novo("agulha"); m.osso("ponta", C, "gira", (90, 0, 0)); agulha(m, "ponta", (0, 7, 0), 1.7); m.torno("gira", [(.8, 0), (.5, 8), (.03, 17)], "veu", (0, 8, 3), "z", 8)
    m = novo("flecha"); m.tubo("gira", [(0, 8, -8), (0, 8, 7)], .35, "terra", 5); m.cristal("gira", (0, 8, -7), (0, 8, -11), 1.0, "ferro", 4, .3); [m.placa("gira", [(0, 8, 4), (0, 8, 8), (1.8 * cos(t), 8 + 1.8 * sen(t), 9), (1.8 * cos(t), 8 + 1.8 * sen(t), 5)], "fio") for t in (.5, 2.6, 4.7)]
    m = novo("corrente", (3, 3, 1))       # um elo de 1 bloco, esticado pela propriedade comp
    for i in range(4): z = -2 - i * 4; m.torno("gira", [(.45, -.4), (.8, 0), (.45, .4), (.1, 0), (.45, -.4)], "ferro", (0, 8, z), "xy"[i % 2], 8) if False else m.tubo("gira", [(1.1 * cos(t) * (i % 2 == 0), 8 + 1.1 * cos(t) * (i % 2), z + 2.4 * sen(t)) for t in np.linspace(0, 2 * PI, 11)], .38, "ferro", 5, fecha=True)
    m = novo("sombra", (3, 4, 1))         # silhueta de luz que fica para trás no desvio
    caixa(m, "raiz", (0, 28, 0), (8.6, 8.6, 8.6), "silhueta"); caixa(m, "raiz", (0, 18, 0), (8.6, 12, 4.6), "silhueta"); [caixa(m, "raiz", (s * 6.1, 18, 0), (4, 12, 4.2), "silhueta") for s in (-1, 1)]; [caixa(m, "raiz", (s * 2.1, 6, s * 1.6), (4.1, 12, 4.2), "silhueta") for s in (-1, 1)]; [m.placa("raiz", [(s * 2, 25, 4), (s * 4.5, 24, 4), (s * 6, 15, 13), (s * 3, 16, 13)], "veu") for s in (-1, 1)]; [m.placa("raiz", [(s * 1, 29, -4.5), (s * 3.2, 29.7, -4.5), (s * 3.2, 28.9, -4.5), (s * 1, 28, -4.5)], "nucleo") for s in (-1, 1)]
    m = novo("marca", (4, 1, 0)); m.torno("raiz", [(12, .3), (13, .3)], "nucleo", (0, 0, 0), "y", 32); m.torno("raiz", [(14, .3), (14.5, .3)], "fio", (0, 0, 0), "y", 32); [m.placa("raiz", [(13 * cos(t), .3, 13 * sen(t)), (13 * cos(t + .5), .3, 13 * sen(t + .5)), (4 * cos(t + 1.5), .3, 4 * sen(t + 1.5)), (3 * cos(t + 1.2), .3, 3 * sen(t + 1.2))], "fio") for t in np.linspace(0, 2 * PI, 7)[:6]]
    return r
def gera():
    q = 0
    for n, e, t in (("traje", "brasa", None), ("traje_sopro", "jade", None), ("traje_furia", "furia", (120, 18, 14))): a = atlas_traje(e, t); a.salva("njsz/" + n); 
    m = traje(a, "njsz.traje"); q += m.salva("njsz_traje.geo")
    a = atlas_armas("brasa"); a.salva("njsz/armas")
    for n, m in modelos_armas(a).items(): q += m.salva(f"njsz_{n}.geo")
    for c in CORES: a = atlas_fx(c); a.salva("njsz/fx_" + c)
    for n, m in modelos_fx(a).items(): q += m.salva(f"njsz_fx_{n}.geo")
    return q
if __name__ == "__main__": print("faces:", gera())
