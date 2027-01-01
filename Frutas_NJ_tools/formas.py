"""Formas (vestidas no lugar do peitoral), roupas, espadas e orbes. Tudo usa o mesmo atlas; cada modelo leva a própria animação em m.an."""
from malha import *
from dados import FRUTAS
TAU = 2 * math.pi; L = "q.life_time"; FORMAS, ROUPAS, MAO = {}, {}, {}
def novo(nome, caixa=(4, 4, 1.5)): m = Modelo(nome, caixa, corpo=True); m.an = {}; return m
def solto(m, n, p, pai, an=None, rot=None): m.osso(n, p, pai, rot); m.an.update({n: an} if an else {}); return n
bal = lambda v, a, f=0, b=0: f"{b}+math.sin({L}*{v}+{f})*{a}"
PARTES = {"cabeca": ("head", (0, 28, 0), (8, 8, 8)), "tronco": ("body", (0, 18, 0), (8, 12, 4)), "bracoD": ("rightArm", (-6, 18, 0), (4, 12, 4)), "bracoE": ("leftArm", (6, 18, 0), (4, 12, 4)), "pernaD": ("rightLeg", (-1.9, 6, 0), (4, 12, 4)), "pernaE": ("leftLeg", (1.9, 6, 0), (4, 12, 4))}
def cobre(m, parte, zona, infla=.3, de=0., ate=1.):
    """casca por cima da skin; de/ate recorta a altura (0 = embaixo, 1 = em cima)"""
    o, c, t = PARTES[parte]; h = t[1]; a, b = c[1] - h / 2 + h * de, c[1] - h / 2 + h * ate; m.cubo(o, zona, (c[0], (a + b) / 2, c[2]), (t[0], b - a, t[2]), infla=infla); return m
def chamas(m, osso, zonas, pts, h=7, g=3, v=420, raio=0):
    for k, (x, y, z) in enumerate(pts):
        n = solto(m, f"{osso}_f{len(m.ossos)}", (x, y, z), osso, {"scale": [1, bal(v + k * 37, .22, k * 70, 1), 1], "rotation": [bal(v * .6, 7, k * 50), 0, bal(v * .5, 9, k * 90)]}); q = h * m.r.uniform(.75, 1.25)
        m.cubo(n, zonas[0], (x, y + q * .25, z), (g, q * .5, g), (0, 30 * k, 0)).cubo(n, zonas[1 % len(zonas)], (x, y + q * .6, z), (g * .7, q * .42, g * .7), (0, 30 * k + 45, 0)).cubo(n, zonas[-1], (x, y + q * .92, z), (g * .36, q * .36, g * .36), (0, 30 * k, 0))
def halo(m, zona, y, z, r, n=12, v=60, g=1, dentes=None, pai="body", esp=1.):
    b = solto(m, f"halo{len(m.ossos)}", (0, y, z), pai, {"rotation": [0, 0, f"{L}*{v}"]})
    for i in range(n): a = TAU * i / n; m.cubo(b, zona, (r * math.cos(a), y + r * math.sin(a), z), (g, TAU * r / n + .4, esp), (0, 0, -math.degrees(a)))
    for i in range(dentes or 0): a = TAU * i / dentes; m.cubo(b, zona, ((r + 2.4) * math.cos(a), y + (r + 2.4) * math.sin(a), z), (4.6, 1.1, esp), (0, 0, -math.degrees(a)))
    return b
def rabo(m, zona, pts, g0, g1, v=160, amp=9, crina=None):
    pai = "body"
    for i in range(len(pts) - 1):
        n = solto(m, f"rabo{i}", pts[i], pai, {"rotation": [bal(v * .7, amp * .3, -i * 40), bal(v, amp, -i * 45), 0]}); g = g0 + (g1 - g0) * i / (len(pts) - 1); m.barra(n, zona, pts[i], pts[i + 1], round(g, 2)); pai = n
        if crina: x, y, z = ((pts[i][k] + pts[i + 1][k]) / 2 for k in range(3)); m.cubo(n, crina, (x, y + g * .6, z), (1.2, g * .7, 3.4), (-24, 0, 0))
    return pai
def forma(n, caixa=(4, 4, 1.5)):
    def d(f): m = novo(n, caixa); f(m); FORMAS[n] = m; return f
    return d
# ---------------- Gomu
@forma("gomu_gear4", (5, 4, 1.5))
def _(m):
    cobre(m, "bracoD", "haki", 1.5, .0, .8); cobre(m, "bracoE", "haki", 1.5, 0, .8); m.cubo("rightArm", "haki", (-6.3, 11.6, 0), (7.6, 6, 7.6)).cubo("leftArm", "haki", (6.3, 11.6, 0), (7.6, 6, 7.6))
    m.cubo("body", "pele", (0, 20, -.3), (11.4, 7.6, 7)).cubo("body", "pele", (0, 15.5, 0), (9, 5, 5.6)).cubo("body", "haki", (0, 21.6, -3.9), (6, 1, .6)).cubo("body", "vermelho", (0, 12.8, 0), (10, 2.4, 6.4))
    for s in (1, -1):
        m.cubo("body", "haki", (s * 3.4, 22, -3.6), (3.6, .9, .8), (0, 0, s * 24)).cubo("body", "haki", (s * 3.8, 18.6, -3.6), (2.8, .9, .8), (0, 0, s * -20)); p = "rightLeg" if s < 0 else "leftLeg"; m.cubo(p, "haki", (s * 1.9, 3.4, 0), (5.2, 7.6, 5.2)).cubo(p, "haki", (s * 1.9, 9.6, 0), (4.6, 1, 4.6), (0, 0, 14)); o = "rightArm" if s < 0 else "leftArm"
        chamas(m, o, ["nuvem", "cabelo_branco"], [(s * 7, 23.5, 1)], 6, 2.4, 260)
    for k in range(7): x = -4.5 + 1.5 * k; m.cubo("head", "preto", (x, 33.4 + (k % 2), 1), (1.9, 4.4, 3), (-14, 0, x * 5))
@forma("gomu_gear5", (5, 5, 1.5))
def _(m):
    for k in range(13):   # cabelo que dança como fogo
        a = TAU * k / 13; x, z = 3.2 * math.cos(a), 3 * math.sin(a) + .6; h = 7 + (k % 3) * 2; n = solto(m, f"mecha{k}", (x, 31, z), "head", {"rotation": [bal(230, 9, k * 50), 0, bal(260, 11, k * 71)]}); m.cubo(n, "cabelo_branco", (x * 1.1, 31 + h * .24, z * 1.1), (3, h * .55, 3), (z * 5, 0, -x * 6)).cubo(n, "cabelo_branco", (x * 1.45, 31 + h * .66, z * 1.4), (2, h * .5, 2), (z * 8, 0, -x * 9)).cubo(n, "cabelo_branco", (x * 1.5, 31 + h * .98, z * 1.5), (1.1, h * .3, 1.1), (0, 0, x * 7))
    m.cubo("head", "cabelo_branco", (0, 31.4, .8), (8.9, 2.4, 8.6)); [m.cubo("head", "olho", (s * 2, 28, -4.15), (1.8, 1.8, .3)) for s in (1, -1)]
    cobre(m, "tronco", "pano_branco", .35, .15, 1.); m.cubo("body", "pele", (0, 19, -2.3), (2.6, 9, .5)); m.cubo("body", "roxo", (0, 13, 0), (9, 2.4, 5)); cobre(m, "pernaD", "pano_branco", .45, .42, 1.); cobre(m, "pernaE", "pano_branco", .45, .42, 1.)
    for s, p in ((-1, "rightLeg"), (1, "leftLeg")): m.cubo(p, "nuvem", (s * 1.9, 5, 0), (5.6, 2, 5.6), (0, 45, 0))
    b = solto(m, "echarpe", (0, 25, 0), "body", {"rotation": [bal(140, 4), f"{L}*40", bal(170, 4)]})   # anel de nuvem nos ombros
    for i in range(12): a = TAU * i / 12; m.cubo(b, "nuvem", (9.4 * math.cos(a), 25 + (i % 2) * .8, 9.4 * math.sin(a)), (3.4, 3.4, 5.4), (0, -math.degrees(a), 0))
    for s in (1, -1): r = solto(m, f"faixa{s}", (s * 2, 24, 5), "body", {"rotation": [bal(190, 12, s * 50, 24), 0, bal(160, 8, s * 30)]}); m.curva(r, "nuvem", [(s * 2, 24, 5), (s * 4, 20, 10), (s * 3, 14, 13), (s * 6, 9, 17)], 3, 1.4)
# ---------------- Logias e Paramecias: forma normal e forma desperta (a desperta cresce e ganha manto, coroa e anel)
def brasao(m, zona, zona2, v=50): halo(m, zona, 21, 7, 11, 14, v, 1.1, 7); halo(m, zona2, 21, 7.6, 7.4, 10, -v * 1.5, .8)
def manto(m, zona, fio, larg=10):
    n = solto(m, "manto", (0, 24, 2.4), "body", {"rotation": [f"8+math.clamp(q.modified_move_speed*34,0,46)+math.sin({L}*130)*3", 0, 0]})
    for k in range(5): x = -larg / 2 + larg / 5 * (k + .5); q = solto(m, f"manto{k}", (x, 14, 3.4), n, {"rotation": [bal(150, 6, k * 60, 4), 0, 0]}); m.cubo(n, zona, (x, 19, 3), (larg / 5 + .1, 10, .7)).cubo(q, zona, (x * 1.1, 8.6, 3.6), (larg / 5 + .5, 11, .6)).cubo(q, fio, (x * 1.1, 2.6 - (k % 2), 3.6), (larg / 5, 2, .5))
    m.cubo("body", fio, (0, 23.8, 0), (larg, 1.4, 6))
def coroa(m, zona, n=7, h=5, y=32, r=4.6):
    for k in range(n): a = TAU * k / n; x, z = r * math.cos(a), r * math.sin(a); m.cubo("head", zona, (x, y + h * .4, z), (1.6, h * (1 if k % 2 else .7), 1.6), (z * 3, 45, -x * 3))
def par(f):
    for d in (False, True): n = f.__name__ + ("_desperto" if d else "_corpo"); m = novo(n, (5, 5, 1.5)); f(m, d); FORMAS[n] = m
    return f
@par
def mera(m, d):
    for p in ("bracoD", "bracoE"): cobre(m, p, "fogo2", .35, 0, .62); cobre(m, p, "fogo", .6, 0, .22)
    for p in ("pernaD", "pernaE"): cobre(m, p, "fogo2", .35, 0, .5)
    chamas(m, "rightArm", ["fogo2", "fogo", "luz"], [(-6.5, 22.6, 0), (-7.6, 15, 1)], 9); chamas(m, "leftArm", ["fogo2", "fogo", "luz"], [(6.5, 22.6, 0), (7.6, 15, 1)], 9); chamas(m, "head", ["fogo2", "fogo", "luz"], [(-2.6, 31, 1), (2.6, 31, 1), (0, 31.6, -1.4), (0, 31, 3)], 9 if d else 6, 3.2); m.cubo("body", "fogo", (0, 18, -2.2), (1, 11, .6)).cubo("body", "fogo", (0, 21, -2.2), (7.6, 1, .6))
    if d: brasao(m, "fogo", "luz"); manto(m, "fogo2", "fogo"); [chamas(m, "body", ["fogo2", "fogo", "luz"], [(s * 5, 24, 4), (s * 9, 23, 5)], 13, 3.4) for s in (1, -1)]
@par
def hie(m, d):
    cobre(m, "bracoD", "gelo", .45); cobre(m, "pernaD", "gelo", .4, 0, .7); cobre(m, "bracoE", "gelo", .4, 0, .4); cobre(m, "pernaE", "gelo", .35, 0, .35); m.cubo("body", "gelo", (-2.2, 18.5, 0), (4.4, 11.5, 5), infla=.2)
    for s, o in ((-1, "rightArm"), (1, "leftArm")): [m.cubo(o, "gelo", (s * (6.4 + k), 23.4 + (2 - k) * 1.4, 0), (2.4 - k * .4, 6.5 - k, 2.4 - k * .4), (0, 20 * k, -s * (16 + 22 * k))) for k in range(3)]
    for k in range(4): m.cubo("body", "gelo", (0, 22.4 - 3 * k, 3.6), (1.9, 1.9, 6 - k), (-30, 0, 45))
    coroa(m, "gelo", 9 if d else 5, 7 if d else 4)
    if d: brasao(m, "gelo", "cubo_sala", 18); manto(m, "pano_azul", "gelo"); [m.curva("body", "gelo", [(s * 4, 23, 3), (s * 11, 28, 6), (s * 17, 26, 8), (s * 20, 18, 9)], 2.4, 1) for s in (1, -1)]; [m.cubo("body", "gelo", (s * (8 + 4 * k), 22 - k, 6.5 + k), (3, 11 - k, .8), (0, 0, s * 10)) for s in (1, -1) for k in range(3)]
@par
def goro(m, d):
    b = halo(m, "ferro", 24, 6, 11, 12, 0, 1.2); m.an[b] = {"rotation": [0, 0, bal(90, 4)]}
    for k in range(4 if not d else 6):   # tambores nas costas
        a = math.radians(28 + (124 / (3 if not d else 5)) * k); x, y = 11 * math.cos(a), 24 + 11 * math.sin(a); m.cubo(b, "tambor", (x, y, 6), (4.6, 4.6, 4)).cubo(b, "couro_tambor", (x, y, 3.8), (5, 5, .7)).cubo(b, "raio", (x, y, 3.3), (1.6, 1.6, .4), (0, 0, 45)).cubo(b, "ouro", (x, y, 8.1), (5, 5, .6))
    for p in ("bracoD", "bracoE", "pernaD", "pernaE"): cobre(m, p, "raio2", .3, 0, .55); cobre(m, p, "raio", .55, .2, .3)
    for s in (1, -1): m.curva("body", "raio", [(s * 1, 23, -2.4), (s * 3, 20, -2.5), (s * 1, 18, -2.5), (s * 3, 14, -2.4)], .9); m.curva("head", "raio", [(s * 4.4, 27, 0), (s * 6, 24, 0), (s * 5, 21.4, 0), (s * 6.4, 18, 0)], .9)
    m.cubo("head", "pano_branco", (0, 30.8, 0), (8.8, 2, 8.8)).cubo("head", "raio", (0, 31, -4.5), (2, 2, .5), (0, 0, 45))
    if d: brasao(m, "raio2", "raio", 90); manto(m, "pano_branco", "raio"); coroa(m, "raio", 7, 6)
@par
def pika(m, d):
    for p in ("bracoD", "bracoE"): cobre(m, p, "luz", .35, 0, .7)
    cobre(m, "pernaD", "luz", .35, 0, .75); cobre(m, "pernaE", "luz", .35, 0, .75); m.cubo("body", "luz", (0, 20, -2.3), (4.4, 4.4, .6), (0, 0, 45)).cubo("body", "luz", (0, 20, -2.4), (4.4, 4.4, .6)); halo(m, "luz", 35, 0, 4.6, 10, 80, .8, 5, "head", .8)
    for s in (1, -1):
        for k in range(3 if not d else 5): n = solto(m, f"asa{s}{k}", (s * 2, 21, 3), "body", {"rotation": [0, bal(120, 7, k * 30, s * -12), bal(140, 5, k * 40, s * (18 - 26 * k + (20 if d else 0)))]}); m.cubo(n, "luz", (s * 9, 21, 4), (12, 1.6, .7)).cubo(n, "luz", (s * 17, 21, 4), (6, 1, .5))
    if d: brasao(m, "luz", "ouro", 40); manto(m, "pano_branco", "luz")
@par
def yami(m, d):
    for p in ("bracoD", "bracoE"): cobre(m, p, "nevoa", .5)
    cobre(m, "tronco", "nevoa", .4, 0, .55); cobre(m, "pernaD", "nevoa", .4); cobre(m, "pernaE", "nevoa", .4); chamas(m, "body", ["nevoa", "nevoa", "treva"], [(-4, 23, 2), (4, 23, 2), (0, 22, 3.4), (-6, 20, 3), (6, 20, 3)], 11, 4, 200); chamas(m, "rightArm", ["nevoa", "treva"], [(-6, 23, 0)], 9, 3.6, 220); chamas(m, "leftArm", ["nevoa", "treva"], [(6, 23, 0)], 9, 3.6, 220)
    for s in (1, -1): r = solto(m, f"tent{s}", (s * 3, 20, 3), "body", {"rotation": [bal(110, 14, s * 60), bal(90, 16, s * 40), 0]}); m.curva(r, "nevoa", [(s * 3, 20, 3), (s * 8, 23, 9), (s * 13, 19, 12), (s * 15, 13, 9), (s * 13, 9, 5)], 3, 1, "treva")
    m.cubo("body", "treva", (0, 19, -2.5), (2.6, 2.6, .8), (0, 0, 45))
    if d: brasao(m, "treva", "nevoa", -70); manto(m, "preto", "treva", 12); coroa(m, "treva", 7, 6)
@par
def gura(m, d):
    for s, o in ((-1, "rightArm"), (1, "leftArm")):
        b = solto(m, f"bolha{s}", (s * 6, 11.5, 0), o, {"rotation": [f"{L}*90", f"{L}*{s * 130}", 0], "scale": bal(700, .05, s * 40, 1)}); [m.cubo(b, "tremor", (s * 6, 11.5, 0), (9, .5, .5), r) for r in ((0, 0, 0), (0, 90, 0), (0, 0, 90), (0, 45, 45), (45, 0, 45), (0, 45, -45), (45, 0, -45))]; [m.cubo(b, "tremor", (s * 6 + 4.6 * math.cos(a) * math.cos(e), 11.5 + 4.6 * math.sin(e), 4.6 * math.sin(a) * math.cos(e)), (1.8, 1.8, .5), (0, 90 - math.degrees(a), 0)) for a in (0, 1.57, 3.14, 4.71) for e in (.5, -.5)]; cobre(m, "bracoD" if s < 0 else "bracoE", "cinza", .3, .1, .45)
    m.curva("body", "tremor", [(-3, 23, -2.3), (-1, 20, -2.4), (-2, 18, -2.4), (1.5, 14, -2.3)], .8); m.curva("body", "tremor", [(-1, 20, -2.4), (2, 21, -2.4), (3.4, 23, -2.3)], .6)
    if d: brasao(m, "tremor", "cubo_sala", 24); manto(m, "pano_branco", "ouro", 12); [m.curva("body", "tremor", [(s * 6, 24, 6), (s * 12, 30, 7), (s * 15, 27, 7), (s * 21, 33, 8)], 1.2, .5) for s in (1, -1)]; [m.cubo(o, "ouro", (s * 6, 23.4, 0), (5.6, 1.6, 6)) for s, o in ((-1, "rightArm"), (1, "leftArm"))]
@par
def ope(m, d):
    cobre(m, "tronco", "jaleco", .45); m.cubo("body", "pano_preto", (0, 18, -2.6), (2.6, 11, .4)); cobre(m, "bracoD", "jaleco", .5, .35, 1); cobre(m, "bracoE", "jaleco", .5, .35, 1); n = solto(m, "aba", (0, 12.5, 0), "body", {"rotation": [f"math.clamp(q.modified_move_speed*16,0,20)", 0, 0]}); m.cubo(n, "jaleco", (0, 8, 2.4), (9, 9, .8)).cubo(n, "jaleco", (-4.3, 8, 0), (.8, 9, 4.8)).cubo(n, "jaleco", (4.3, 8, 0), (.8, 9, 4.8)).cubo("body", "ouro", (0, 23.9, 0), (9.4, .8, 5.2))
    m.cubo("head", "jaleco", (0, 32.2, 0), (9, 3.4, 9)).cubo("head", "jaleco", (0, 30.8, -5.4), (7, .8, 3)); b = solto(m, "sala", (0, 8, 0), "root", {"rotation": [0, f"{L}*50", 0]}); [m.cubo(b, "sala", (14 * math.cos(TAU * i / 14), 2, 14 * math.sin(TAU * i / 14)), (.5, .5, 6.4), (0, -360 * i / 14, 0)) for i in range(14)]
    if d: halo(m, "sala", 21, 7, 11, 14, 30, .9, 4); halo(m, "sala", 21, 7.4, 7, 10, -60, .6); [m.cubo(b, "sala", (14 * math.cos(a), 9, 14 * math.sin(a)), (.7, 14, .7)) for a in (0, TAU / 3, TAU * 2 / 3)]; manto(m, "pano_preto", "sala"); m.cubo("body", "sala", (0, 21, 7), (1.6, 9, .8)).cubo("body", "sala", (0, 21, 7), (9, 1.6, .8))
@par
def magu(m, d):
    cobre(m, "bracoD", "rocha", 1.1); m.cubo("rightArm", "rocha", (-6.6, 12, 0), (8, 7.6, 8)).cubo("rightArm", "magma", (-6.6, 8.6, 0), (6.4, 1, 6.4)); [m.cubo("rightArm", "magma", (-9 + 1.7 * k, 9.6, -4.2), (1, 3, .6)) for k in range(4)]; m.cubo("body", "rocha", (-2.4, 18.5, 0), (4.6, 11.4, 5.2), infla=.3); cobre(m, "pernaD", "rocha", .5, 0, .8); cobre(m, "pernaE", "rocha", .45, 0, .4); cobre(m, "bracoE", "rocha", .5, 0, .5)
    chamas(m, "rightArm", ["magma", "fogo"], [(-7, 23.6, 0), (-8.5, 21, 2)], 7, 3.2, 300); m.curva("body", "magma", [(-4, 22, -2.9), (-2, 19, -3), (-3, 16, -3), (0, 13, -2.8)], .9); m.cubo("body", "magma", (1, 23, 2.8), (2.4, 2.4, 3))
    if d:
        cobre(m, "bracoE", "rocha", 1.1); m.cubo("leftArm", "rocha", (6.6, 12, 0), (8, 7.6, 8)).cubo("leftArm", "magma", (6.6, 8.6, 0), (6.4, 1, 6.4)); manto(m, "rocha", "magma", 12); coroa(m, "magma", 7, 6); c = solto(m, "cratera", (0, 23, 5), "body", {"scale": bal(260, .05, 0, 1)}); m.cubo(c, "rocha", (0, 23, 6), (11, 6, 7)).cubo(c, "rocha", (0, 27, 6), (8, 4, 5)).cubo(c, "magma", (0, 29.2, 6), (5, 1.4, 3.6)); chamas(m, "cratera", ["magma", "fogo", "luz"], [(-1.6, 29, 6), (1.6, 29, 6), (0, 29, 7)], 11, 2.8)
@par
def suna(m, d):
    for k in range(5): r = 3 + k * .9; n = solto(m, f"funil{k}", (0, 1 + 2.6 * k, 0), "root", {"rotation": [0, f"{L}*{360 - 40 * k}", 0]}); [m.cubo(n, "areia", (r * math.cos(TAU * i / 5 + k), 1 + 2.6 * k, r * math.sin(TAU * i / 5 + k)), (1.4, 2.8, TAU * r / 5), (0, -math.degrees(TAU * i / 5 + k), 8)) for i in range(5)]
    cobre(m, "bracoD", "areia", .4, 0, .5); m.cubo("leftArm", "ouro", (6, 12, 0), (4.8, 3, 4.8)); m.curva("leftArm", "ouro", [(6, 11, 0), (6, 7, -.6), (6, 3.6, -3), (6, 3.4, -6.4), (6, 6, -8.4)], 2.2, 1); m.cubo("body", "couro", (0, 22.6, .4), (12, 4.4, 7)); [m.cubo("body", "couro", (s * 5.4, 19, .4), (2.4, 9, 6.6)) for s in (1, -1)]; m.cubo("body", "ouro", (0, 22.6, -3.3), (1.8, 1.8, .6), (0, 0, 45))
    if d: brasao(m, "areia", "ouro", 70); manto(m, "couro", "ouro", 13); [m.curva("body", "areia", [(s * 5, 22, 5), (s * 12, 28, 8), (s * 18, 24, 7), (s * 22, 28, 9)], 3.4, 1.2) for s in (1, -1)]; coroa(m, "ouro", 7, 5)
# ---------------- Hana
@forma("hana_demonio", (6, 5, 1.5))
def _(m):
    for s, o, p in ((-1, "rightArm", "bracoD"), (1, "leftArm", "bracoE")):
        m.curva("head", "chifre", [(s * 3, 31, -1), (s * 5.6, 34, -1), (s * 6, 38, 1), (s * 4, 41, 2)], 2, .8); cobre(m, p, "pele_demonio", .3, 0, .6); [m.cubo(o, "petala", (s * 6 + x, 11, -1.4), (.7, 2.4, .7)) for x in (-1.2, 0, 1.2)]
        w = solto(m, f"asa{s}", (s * 2, 21, 3), "body", {"rotation": [0, bal(150, 16, 0, s * -14), bal(150, 7, 40)]}); m.curva(w, "pele_demonio", [(s * 2, 21, 3), (s * 10, 30, 5), (s * 22, 33, 6)], 2.2, 1.4)
        for k in range(4): m.barra(w, "pele_demonio", (s * (10 + 4 * k), 30 + k, 5.2), (s * (8 + 6 * k), 15 + 2.5 * k, 6.5), 1); m.cubo(w, "petala" if k % 2 else "pano_rosa", (s * (7.4 + 4.6 * k), 23 + k * 1.6, 5.8), (5, 13 - k, .5), (0, 0, s * (4 + 8 * k)))
    m.cubo("body", "pano_rosa", (0, 18, 0), (8.8, 12, 4.8)).cubo("body", "petala", (0, 21, -2.6), (3, 3, .6), (0, 0, 45)); [m.cubo(f"{'right' if s < 0 else 'left'}Leg", "pano_rosa", (s * 2.2, 8, 0), (5, 9, 5.6)) for s in (1, -1)]; [m.cubo("head", "petala", (s * 1.9, 28, -4.2), (1.8, 1.1, .3)) for s in (1, -1)]; rabo(m, "pele_demonio", [(0, 13, 2), (0, 10, 7), (1, 8, 12), (0, 10, 17), (-1, 14, 20)], 2, 1); m.cubo("head", "crina", (0, 27, 3.6), (9, 11, 2.4)).cubo("head", "crina", (0, 32.3, .6), (8.8, 1.2, 8))
# ---------------- Uo Uo, Seiryu
def cabeca_dragao(m, osso, o, k=1., pele="escama", bar="barriga", olho="olho", crina="crina"):
    x, y, z = o; q = lambda a, b, d: (x + a * k, y + b * k, z + d * k); t = lambda *v: tuple(u * k for u in v); j = solto(m, "queixo", q(0, -1, 1), osso, {"rotation": [f"math.max(0,math.sin({L}*130))*9+6", 0, 0]})
    m.cubo(osso, pele, q(0, 1.8, 1), t(9, 7, 9)).cubo(osso, pele, q(0, 1.2, -7), t(6.4, 4.2, 9)).cubo(osso, pele, q(0, 3.8, -10), t(5, 2, 3)).cubo(osso, pele, q(0, 4, -4), t(4, 2, 7), (14, 0, 0)).cubo(j, bar, q(0, -2.4, -4.4), t(5.6, 2, 13))
    for s in (1, -1):
        m.cubo(osso, olho, q(s * 3.6, 3.4, -3.8), t(1.8, 1.5, 1.4), (0, 0, s * -20)).cubo(osso, pele, q(s * 3.8, 5, -3), t(2.6, 1.2, 4.6), (0, 0, s * -22)); m.curva(osso, "chifre", [q(s * 2.6, 5, 3), q(s * 4.6, 9, 6), q(s * 4, 13, 9), q(s * 7, 16, 12)], 1.9 * k, .7 * k); m.barra(osso, "chifre", q(s * 4.4, 10, 7), q(s * 8, 11, 7.4), 1.1 * k); m.curva(osso, "barriga", [q(s * 3, 1, -10.6), q(s * 8, 2.4, -9), q(s * 12, 0, -4), q(s * 14, 2, 3)], .8 * k, .4 * k)
        [m.cubo(osso, "osso", q(s * 2.8, -1.4, -4 - 2.4 * i), t(.8, 2, .8)) for i in range(4)]; [m.cubo(osso, crina, q(s * 4.6, 1 - 2 * i, 4 + i), t(1.6, 3.6, 7), (18 + 14 * i, s * 18, 0)) for i in range(3)]
    for i in range(5): m.cubo(osso, crina, q(0, 5.4 - i * .6, 1 + 2.4 * i), t(2.6, 4.4, 3.4), (-34, 0, 0))
@forma("uo_hibrida", (6, 5, 1.5))
def _(m):
    for p in ("bracoD", "bracoE"): cobre(m, p, "escama", 1.0)
    cobre(m, "pernaD", "escama", .8, 0, .8); cobre(m, "pernaE", "escama", .8, 0, .8); m.cubo("body", "escama", (0, 19, .2), (10.4, 10, 6.4)).cubo("body", "barriga", (0, 18.4, -3.1), (6, 9, .6)).cubo("body", "roxo", (0, 13, 0), (10.6, 2.6, 6.8))
    for s, o, p in ((-1, "rightArm", "rightLeg"), (1, "leftArm", "leftLeg")):
        m.curva("head", "chifre", [(s * 3, 31, -1), (s * 7, 34, 0), (s * 9, 39, 2), (s * 7.4, 43, 3)], 2.6, 1); m.cubo("head", "escama", (s * 4.3, 28, 0), (.9, 5, 6)).cubo("head", "olho", (s * 2, 28.2, -4.2), (1.9, 1, .3), (0, 0, s * -14)); m.curva("head", "barriga", [(s * 2, 26, -4.2), (s * 6, 26.4, -5), (s * 9, 23, -4)], .7, .4)
        [m.cubo(o, "osso", (s * 6 + x, 10.6, -1.8), (1, 3, 1.2), (24, 0, 0)) for x in (-1.9, 0, 1.9)]; [m.cubo(p, "osso", (s * 1.9 + x, .8, -3.4), (1, 1.4, 2.2)) for x in (-1.4, 0, 1.4)]; m.cubo(o, "chifre", (s * 8.4, 23, 0), (2, 5, 2), (0, 0, s * -30)).cubo(o, "crina", (s * 7.4, 18, 2.6), (1.4, 8, 2), (-10, 0, 0))
    m.cubo("head", "escama", (0, 25.6, -4.6), (4.4, 2.6, 2.4)).cubo("head", "crina", (0, 32.6, 1), (8.8, 2.4, 8.4)); [m.cubo("head", "crina", (0, 31 - 3 * k, 5.4 + .6 * k), (7 - k, 5, 3), (-20, 0, 0)) for k in range(4)]; rabo(m, "escama", [(0, 14, 3), (0, 10, 9), (0, 6, 15), (0, 5, 21), (0, 8, 27), (0, 13, 31)], 5, 1.6, crina="crina")
def serpente(nome, pele, bar, crina, olho, fogo=False):
    m = novo(nome, (16, 9, 3)); m.cubo("root", pele, (0, 20, 0), (.1, .1, .1)); pts = [(0, 20, -6), (0, 27, 4), (3, 31, 14), (0, 30, 26), (-5, 25, 38), (-4, 20, 52), (3, 18, 66), (6, 22, 80), (1, 28, 92), (-4, 32, 104), (-2, 32, 116), (1, 28, 127)]; pai = "root"; h = solto(m, "cranio", (0, 20, -6), "root", {"rotation": ["q.target_x_rotation*0.7", bal(70, 5), 0]}); cabeca_dragao(m, h, (0, 20, -12), 1.5, pele, bar, olho, crina)
    for k in range(len(pts) - 1):
        a, b = pts[k], pts[k + 1]; n = solto(m, f"s{k}", a, pai, {"rotation": [bal(90, 3.2, -k * 38), bal(110, 4.2, -k * 33), 0]}); pai = n; g = (8, 10, 11, 11, 10.4, 9.6, 8.6, 7.4, 6, 4.6, 3.2)[k]; m.barra(n, pele, a, b, g, g, 2.4); x, y, z = ((a[i] + b[i]) / 2 for i in range(3)); inc = -math.degrees(math.atan2(b[1] - a[1], b[2] - a[2])); m.cubo(n, bar, (x, y - g * .42, z), (g * .66, g * .3, 12), (inc, 0, 0)); [m.cubo(n, "fogo" if fogo else crina, (x, y + g * .66, z + e), (1.8, g * .6, 4.4), (-34 + inc, 0, 0)) for e in (-4, 2)]
        if k in (2, 6):
            for s in (1, -1): l = solto(m, f"pata{k}{s}", (x + s * g * .4, y - 2, z), n, {"rotation": [bal(100, 12, k * 40 + s * 60), 0, 0]}); m.curva(l, pele, [(x + s * g * .4, y - 2, z), (x + s * (g * .5 + 4), y - 7, z + 4), (x + s * (g * .5 + 5), y - 13, z - 1)], 4, 3); [m.cubo(l, "osso", (x + s * (g * .5 + 5) + e, y - 15, z - 3.4), (1, 1.6, 4), (20, e * 8, 0)) for e in (-1.6, 0, 1.6)]
        if fogo: chamas(m, n, ["fogo2", "fogo", "luz"], [(x + g * .5, y, z), (x - g * .5, y, z)], 9, 3)
    [m.barra(pai, crina, pts[-1], (pts[-1][0] + e, pts[-1][1] + 6 - abs(e), 142), 3) for e in (-6, 0, 6)]; return m
FORMAS["uo_completa"] = serpente("uo_completa", "escama", "barriga", "crina", "olho"); FORMAS["uo_daiko"] = serpente("uo_daiko", "rocha", "magma", "fogo", "luz", True)
# ---------------- roupas: peça do corpo = (slot)
def roupa(n, slot):
    def d(f): m = novo(n); f(m); m.slot = slot; ROUPAS[n] = m; return f
    return d
@roupa("chapeu_palha", "head")
def _(m):
    for k, (r, y) in enumerate(((15, 31.4), (13.4, 31.8))): [m.cubo("head", "palha", (0, y, 0), (r, .8, r * .72), (0, 45 * i, 0)) for i in range(4)]
    m.cubo("head", "faixa", (0, 32.9, 0), (9.4, 1.8, 9.4)).cubo("head", "palha", (0, 34.8, 0), (9, 3, 9)).cubo("head", "palha", (0, 36.6, 0), (7, 1.2, 7)); [m.cubo("head", "palha", (0, 34.4, 0), (9.8, 2.2, 6.4), (0, a, 0)) for a in (45, 135)]
@roupa("quepe_marinha", "head")
def _(m): m.cubo("head", "pano_branco", (0, 32.6, .3), (9.4, 2.6, 9.4)).cubo("head", "pano_branco", (0, 34.4, .3), (10.6, 1.6, 10.6)).cubo("head", "marinho", (0, 31.4, .3), (9.6, 1, 9.6)).cubo("head", "marinho", (0, 31, -5.6), (7.4, .6, 3), (16, 0, 0)).cubo("head", "ouro", (0, 33, -4.7), (2, 1.6, .5))
@roupa("bandana_pirata", "head")
def _(m): cobre(m, "cabeca", "bandana", .5, .62, 1.0); m.cubo("head", "bandana", (4.6, 29, 3), (1.4, 2.4, 2.4), (0, 0, 20)); n = solto(m, "ponta", (4.8, 29, 4), "head", {"rotation": [bal(160, 12, 0, 20), 0, bal(130, 8)]}); m.cubo(n, "bandana", (4.8, 26, 5), (1.8, 6, .6), (12, 0, 8)).cubo(n, "bandana", (4, 26.6, 5.4), (1.6, 5, .6), (22, 0, -10)); m.cubo("head", "ouro", (-4.5, 26, 0), (.6, 1.6, 1.6))
@roupa("casaco_capitao", "chest")
def _(m):
    m.cubo("body", "vermelho", (0, 23.4, .4), (13, 2.2, 7.4)); cobre(m, "tronco", "pano_branco", .25)
    for s, o in ((-1, "rightArm"), (1, "leftArm")):
        m.cubo(o, "ouro", (s * 6.4, 24, 0), (5.4, 1.4, 6)); [m.cubo(o, "ouro", (s * (4.6 + 1.1 * k), 22.6, -3), (.6, 2, .5)) for k in range(4)]; cobre(m, "bracoD" if s < 0 else "bracoE", "vermelho", .55, .1, 1.); m.cubo(o, "ouro", (s * 6, 13.6, 0), (5.3, 1.4, 5.3)); m.cubo("body", "vermelho", (s * 3.2, 17.6, -2.7), (2.6, 11.6, .9)).cubo("body", "ouro", (s * 1.9, 17.6, -3), (.5, 11.4, .5)); [m.cubo("body", "ouro", (s * 3, 21.4 - 3 * k, -3.3), (.9, .9, .4)) for k in range(4)]
    n = solto(m, "capa", (0, 23, 2.6), "body", {"rotation": [f"5+math.clamp(q.modified_move_speed*30,0,40)+math.sin({L}*120)*3", 0, 0]}); m.cubo(n, "vermelho", (0, 13, 3.2), (11, 20, .9)).cubo(n, "ouro", (0, 3.2, 3.2), (11.2, .9, 1.1)); [m.cubo(n, "vermelho", (s * 5.6, 13, 1.4), (.8, 20, 3.6)) for s in (1, -1)]
@roupa("casaco_marinha", "chest")
def _(m):
    cobre(m, "tronco", "pano_branco", .35); m.cubo("body", "marinho", (0, 23.2, 0), (9, 1.8, 5.2)).cubo("body", "marinho", (0, 20.4, -2.6), (2, 4.6, .5)).cubo("body", "marinho", (0, 22, 2.6), (8, 4, .5))
    for s, o, p in ((-1, "rightArm", "bracoD"), (1, "leftArm", "bracoE")): cobre(m, p, "pano_branco", .45, .2, 1.); m.cubo(o, "marinho", (s * 6, 14.8, 0), (5.1, 1, 5.1)).cubo(o, "ouro", (s * 6.3, 23.9, 0), (4.8, .9, 5.2))
    n = solto(m, "capa", (0, 23.6, 2.6), "body", {"rotation": [f"6+math.clamp(q.modified_move_speed*34,0,46)+math.sin({L}*130)*3", 0, 0]}); m.cubo(n, "pano_branco", (0, 13.4, 3.1), (13, 20, .7)).cubo(n, "marinho", (0, 4, 3.1), (13.1, 1, .9)).cubo(n, "marinho", (0, 16, 3.6), (1.2, 8, .3)).cubo(n, "marinho", (0, 17.6, 3.6), (5, 1.2, .3)).cubo(n, "marinho", (0, 12.4, 3.6), (7, 1.2, .3))
@roupa("camisa_pirata", "chest")
def _(m):
    cobre(m, "tronco", "listra", .3); m.cubo("body", "couro", (0, 13.4, 0), (9.2, 1.8, 5.2)).cubo("body", "ouro", (0, 13.4, -2.8), (2, 2, .5)).cubo("body", "couro", (0, 18.5, -2.5), (1.4, 13, .5), (0, 0, 38)).cubo("body", "couro", (0, 18.5, 2.5), (1.4, 13, .5), (0, 0, -38))
    for s, p in ((-1, "bracoD"), (1, "bracoE")): cobre(m, p, "listra", .45, .45, 1.); m.cubo("body", "pano_preto", (s * 3.3, 18.4, 0), (2.6, 11, 5))
@roupa("calca_marinha", "legs")
def _(m): [cobre(m, p, "marinho", .3, .12, 1.) for p in ("pernaD", "pernaE")]; m.cubo("body", "ouro", (0, 12.6, -2.4), (1.8, 1.4, .5)); cobre(m, "tronco", "pano_preto", .4, 0, .12)
@roupa("calca_pirata", "legs")
def _(m): [cobre(m, p, "couro", .32, .34, 1.) for p in ("pernaD", "pernaE")]; cobre(m, "tronco", "faixa", .42, 0, .16); m.cubo("body", "faixa", (-4.6, 9.6, 0), (.8, 6, 2.4), (0, 0, -6)); [m.cubo(o, "couro", (s * 1.9, 4.2, 0), (5, 1, 5)) for s, o in ((-1, "rightLeg"), (1, "leftLeg"))]
@roupa("botas_pirata", "feet")
def _(m):
    for s, o, p in ((-1, "rightLeg", "pernaD"), (1, "leftLeg", "pernaE")): cobre(m, p, "couro", .42, 0, .42); m.cubo(o, "couro", (s * 1.9, 5.4, 0), (5.6, 1.6, 5.6)).cubo(o, "couro", (s * 1.9, 1, -2.8), (4.6, 2, 2)).cubo(o, "ouro", (s * 1.9, 3, -2.6), (1.6, 1.2, .5))
@roupa("haki_bracos", "offhand")
def _(m): [cobre(m, p, "haki", .32, 0, .78) for p in ("bracoD", "bracoE")]; [m.cubo(o, "haki", (s * 6, 21.6, 0), (4.5, 1, 4.5), (0, 0, s * 12)) for s, o in ((-1, "rightArm"), (1, "leftArm"))]
# ---------------- coisas de mão
def mao(nome): m = Modelo(nome, (3, 4, 1)); m.an = {}; m.osso("rightArm", (-5, 22, 0)); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); MAO[nome] = m; return m
def katana(nome, lam, fio, cabo, guarda, n=10, g=1.5, curva=.34, cruz=False):
    m = mao(nome); P = lambda x, y, z: (-6 + x, 13 + y, z); [m.cubo("pose", cabo, P(0, -2.4 + 1.3 * k, 0), (1.3, 1.2, 1.7), (0, 0, 0)) for k in range(5)]; m.cubo("pose", "ouro", P(0, -3.4, 0), (1.5, .8, 1.9))
    if cruz: m.cubo("pose", guarda, P(0, 4.6, 0), (1.8, 1.8, 15)).cubo("pose", guarda, P(0, 4.6, 0), (2.4, 3, 3)); [m.cubo("pose", "ouro", P(0, 4.6, s * 7.6), (2.2, 2.4, 1)) for s in (1, -1)]
    else: m.cubo("pose", guarda, P(0, 4.5, 0), (3.2, .7, 4)).cubo("pose", "ouro", P(0, 5.1, 0), (1.6, .8, 2.2))
    for k in range(n): z = curva * (k * .55) ** 1.7 * .55; h = 2.7; y = 6.4 + h * k; w = g * (2.1 - .06 * k); m.cubo("pose", lam, P(0, y, z), (.7, h + .2, w), (-curva * k * 3.4, 0, 0)).cubo("pose", fio, P(0, y, z - w * .46), (.5, h + .2, w * .3), (-curva * k * 3.4, 0, 0))
    k = n; z = curva * (k * .55) ** 1.7 * .55; m.cubo("pose", lam, P(0, 6.2 + 2.7 * k, z + .1), (.6, 2, g * 1.1), (28, 0, 0)); return m
m = katana("sabre", "aco", "pano_branco", "couro", "ouro", 7, 1.7, .62); [m.barra("pose", "ouro", (-6, 13 + a, b), (-6, 13 + c_, d), .8) for a, b, c_, d in ((4.4, -2, 2, -4), (2, -4, -1.4, -3.4), (-1.4, -3.4, -3, -.6))]
katana("wado", "aco", "pano_branco", "pano_branco", "ouro"); katana("enma", "negro", "treva", "roxo", "ouro", 11); katana("shusui", "negro", "vermelho", "vermelho", "ferro", 10, 1.8); katana("yoru", "negro", "verde_luz", "pano_preto", "ouro", 15, 2.6, .16, True)
m = mao("algema"); [m.cubo("pose", "kairoseki", (-6 + 2.6 * math.cos(a) + e, 13.4, 2.6 * math.sin(a) - 1), (1, 1.6, 2.2), (0, -math.degrees(a), 0)) for e in (0, -7) for a in [TAU * i / 8 for i in range(8)]]; [m.cubo("pose", "ferro", (-8.6 - 1 * i, 13.4, -1), (1, .7 + .5 * (i % 2), .7)) for i in range(3)]
# orbe: bola de verdade na mão; a textura tem a cor e o desenho de cada fruta
def orbe():
    m = Modelo("orbe", (2, 2, 1)); m.an = {}; m.tam = (64, 32); m.Z = {"face": (0, 0, 32, 32), "lado": (32, 0, 32, 32)}; m.osso("rightArm", (-5, 22, 0)); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); solto(m, "bola", (-6, 15, 0), "pose", {"rotation": [0, f"{L}*50", 0], "position": [0, bal(120, .35), 0]}); m.esc = 4
    m.cubo("bola", "face", (-6, 15, 0), (8, 8, 8)); [m.cubo("bola", "lado", (-6, 15, 0), t) for t in ((9.4, 6, 6), (6, 9.4, 6), (6, 6, 9.4))]; solto(m, "anelo", (-6, 15, 0), "pose", {"rotation": [20, f"-{L}*120", 14]}); [m.cubo("anelo", "lado", (-6 + 7 * math.cos(a), 15, 7 * math.sin(a)), (.6, .6, 1.8), (0, -math.degrees(a), 0)) for a in [TAU * i / 8 for i in range(8)]]; MAO["orbe"] = m
    for c in m.ossos["bola"]["cubes"][1:]:   # o desenho aparece na frente da bola: as placas do meio mostram a mesma figura
        for f in ("north", "south", "east", "west"):
            if max(c["size"]) == 9.4 and (c["size"][2] == 9.4 and f in ("north", "south") or c["size"][0] == 9.4 and f in ("east", "west")): c["uv"][f] = {"uv": [4, 4], "uv_size": [24, 24]}
orbe()
def gera():
    A = {}; N = f"animation.{NS}"
    for n, m in {**FORMAS, **ROUPAS, **MAO}.items(): m.salva(); A.update({f"{N}.v.{n}": {"loop": True, "bones": m.an}} if m.an else {})
    A[f"{N}.some"] = {"loop": True, "bones": {"root": {"scale": 0}}}; A[f"{N}.bracos1"] = {"loop": True, "bones": {"body": {"scale": 1}, "head": {"scale": 0}}}
    A[f"{N}.espada3"] = {"loop": True, "bones": {"pose": {"rotation": [72, 0, 0]}}}; A[f"{N}.espada1"] = {"loop": True, "bones": {"pose": {"rotation": [57.44, 32.89, -92.15], "position": [-1.5, -5, 2], "scale": .56}}}
    A[f"{N}.orbe3"] = {"loop": True, "bones": {"pose": {"rotation": [20, 0, 0], "position": [0, -3.4, -2], "scale": .62}}}; A[f"{N}.orbe1"] = {"loop": True, "bones": {"pose": {"rotation": [33.61, 9.15, -116.55], "position": [2, -2.5, -1], "scale": .6}}}
    grava(f"{RP}/animations/formas.animation.json", {"format_version": "1.8.0", "animations": A})
if __name__ == "__main__": gera(); print({n: m.n() for n, m in {**FORMAS, **ROUPAS, **MAO}.items()})
