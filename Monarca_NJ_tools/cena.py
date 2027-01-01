"""Coroa, orbe, adaga e as peças de efeito (círculo, fenda, mãos, cúpula, pilar, projéteis) + gestos do jogador."""
from modelo import *
from generais import R, kf, suave, s_, T
V = Tinta()
def cadeia(m, mao=False):
    m.osso("root"); m.osso("waist", "root", (0, 12, 0)); m.osso("body", "waist", (0, 24, 0)); m.osso("head", "body", (0, 24, 0))
    if mao: m.osso("rightArm", "body", (-5, 22, 0)); m.osso("rightItem", "rightArm", (-6, 15, 1)); m.osso("pose", "rightItem", (-6, 13, 0))
def coroa():
    """coroa do eclipse: aro largo, sete pontas desiguais, lua na testa e cacos girando por cima"""
    m = Modelo("coroa", V); cadeia(m); m.osso("coroa", "head", (0, 31, 0))
    m.cubo("coroa", (-4.7, 29.6, -4.7), (9.4, 2.2, .8), "placa"); m.cubo("coroa", (-4.7, 29.6, 3.9), (9.4, 2.2, .8), "placa"); m.par("coroa", (-4.7, 29.6, -4), (.8, 2.2, 8), "placa"); m.cubo("coroa", (-4.9, 29.3, -4.9), (9.8, .5, 9.8), "luzes", faces={"up": "furo", "down": "furo"})
    for x, h, z in ((-4.5, 3, -4.6), (-2.7, 4.4, -4.8), (1.7, 4.4, -4.8), (3.5, 3, -4.6), (-4.5, 3.4, 3.7), (-.5, 4, 3.8), (3.5, 3.4, 3.7)): m.cubo("coroa", (x, 31.6, z), (1, h, .9), "cristal", [-8 if z < 0 else 8, 0, -x * 2.2], [x + .5, 31.6, z + .4])
    for s in (-1, 1): [m.cubo("coroa", (s * 4.4 - .45, 31.6, z), (.9, h, 1), "cristal", [0, 0, s * 9], [s * 4.4, 31.6, z]) for z, h in ((-2.2, 2.6), (1, 3.6))]
    m.arco("coroa", (0, 33.8, -5.2), 2.1, -215, 35, 9, lambda t: .35 + .9 * sen(PI * t), .7, "luzes"); m.centro("coroa", (0, 33.8, -5.3), (1.3, 1.3, .8), "luzes", [0, 0, 45]); m.cubo("coroa", (-.5, 29.2, -5.3), (1, 3, .8), "cristal")
    m.osso("cacos", "coroa", (0, 38, 0)); [m.centro("cacos", (6.2 * cos(math.radians(a)), 37.4 + (i % 2) * 1.2, 6.2 * sen(math.radians(a))), (.7, 2 - (i % 2) * .6, .7), "cristal", [18, a, 24]) for i, a in enumerate(range(0, 360, 60))]; return m.forja(128, 8)
def orbe_mao():
    m = Modelo("orbe", V); cadeia(m, True); c = (-6, 13, 0); m.osso("globo", "pose", c); m.bola("globo", c, 4, "orbe", 20, 12); m.osso("casca", "pose", c); m.bola("casca", c, 4.7, "casca", 14, 9)
    for i, (r, e) in enumerate(((6.1, .45), (5.5, .3))): m.osso(f"aro{i}", "pose", c, (24 if i else -32, 0, 40 if i else -18)); m.arco(f"aro{i}", c, r, 10, 330 - i * 60, 14, lambda t, e=e: e * (.4 + sen(PI * t)), e, "luzes", "xz")
    return m.forja(128, 8)
def adaga(nome="adaga_mao", mao=True):
    m = Modelo(nome, V)
    if mao: cadeia(m, True); o, x, y = "pose", -6, 13
    else: m.osso("root"); m.osso("pose", "root"); o, x, y = "pose", 0, 0
    m.cubo(o, (x - .5, y - .5, -1), (1, 1, 5), "manto"); m.cubo(o, (x - .7, y - .7, 3.8), (1.4, 1.4, 1.2), "cristal"); m.cubo(o, (x - .5, y - 2.4, -2), (1, 4.8, 1.1), "placa"); m.cubo(o, (x - .4, y + 1.8, -3), (.8, 1, 1.6), "cristal"); m.cubo(o, (x - .2, y - 1.1, -9), (.4, 2.2, 7.2), "brasa", faces={"up": "luzes", "down": "luzes"}); m.cubo(o, (x - .2, y - .75, -12.4), (.4, 1.5, 3.6), "luzes", [12, 0, 0], [x, y, -9]); return m.forja(64, 6)
def fx_circulo():
    m = Modelo("fx_circulo", V); m.osso("root"); m.osso("a", "root", (0, .5, 0)); m.cubo("a", (-16, .5, -16), (32, 0, 32), "circulo"); return m.forja(256, 8)
def fx_fenda():
    """a boca por onde a sombra sai: poço, dentes de cristal e brasas em pé"""
    m = Modelo("fx_fenda", V); m.osso("root"); m.osso("poca", "root", (0, .3, 0)); m.cubo("poca", (-16, .3, -16), (32, 0, 32), "poca"); g = np.random.default_rng(4)
    for i in range(12): a = i * 30 + g.uniform(-8, 8); r = g.uniform(10, 13); x, z = r * cos(math.radians(a)), r * sen(math.radians(a)); h = g.uniform(5, 12); n = f"dente{i}"; m.osso(n, "root", (x, 0, z), (0, a, 0)); m.cubo(n, (x - .9, -1, z - .9), (1.8, h, 1.8), "cristal", [0, 0, -float(g.uniform(14, 34))], [x, 0, z])
    return m.forja(128, 4)
def fx_maos():
    """mãos de sombra que saem do chão e fecham em volta do corpo"""
    m = Modelo("fx_maos", V); m.osso("root")
    for i in range(6):
        a = i * 60 + 15; r = 11; x, z = r * cos(math.radians(a)), r * sen(math.radians(a)); m.osso(f"mao{i}", "root", (x, 0, z), (0, a + 90, 0)); m.cubo(f"mao{i}", (x - 1.3, -2, z - 1.1), (2.6, 9, 2.2), "pele"); m.osso(f"palma{i}", f"mao{i}", (x, 7, z)); m.cubo(f"palma{i}", (x - 1.9, 7, z - 1), (3.8, 3.6, 2), "brasa"); m.osso(f"dedos{i}", f"palma{i}", (x, 10.4, z)); [m.cubo(f"dedos{i}", (x - 1.9 + j * 1.05, 10.4, z - .6), (.8, 3.6 - abs(j - 1.4) * .6, 1), "pele") for j in range(4)]
    return m.forja(128, 5)
def fx_cupula(): m = Modelo("fx_cupula", V); m.osso("root"); m.osso("a", "root"); m.bola("a", (0, 0, 0), 16, "cupula", 32, 12, .5); return m.forja(512, 9)
def fx_pilar(): m = Modelo("fx_pilar", V); m.osso("root"); m.osso("a", "root"); m.cubo("a", (-8, 0, 0), (16, 64, 0), "feixe"); m.cubo("a", (0, 0, -8), (0, 64, 16), "feixe"); return m.forja(128, 2)
def fx_orbe():
    m = Modelo("fx_orbe", V); m.osso("root"); m.osso("globo", "root", (0, 4, 0)); m.bola("globo", (0, 4, 0), 2.6, "orbe", 12, 8); m.osso("aro0", "root", (0, 4, 0)); m.arco("aro0", (0, 4, 0), 4.2, 0, 300, 10, lambda t: .2 + .7 * t, .4, "luzes"); return m.forja(64, 6)
def fx_lua():
    """a lua negra que se abre no céu do exército completo"""
    m = Modelo("fx_lua", V); m.osso("root"); m.osso("a", "root"); m.bola("a", (0, 0, 0), 12, "orbe", 24, 14); m.osso("halo", "root"); m.arco("halo", (0, 0, 0), 17, 0, 360, 28, lambda t: 1 + .9 * abs(sen(t * PI * 7)), .6, "luzes"); m.osso("halo2", "root"); m.arco("halo2", (0, 0, 0), 23, 20, 330, 24, .7, .6, "cristal"); return m.forja(256, 6)
PECAS = {"coroa": coroa, "orbe": orbe_mao, "adaga_mao": adaga, "fx_adaga": lambda: adaga("fx_adaga", False), "fx_circulo": fx_circulo, "fx_fenda": fx_fenda, "fx_maos": fx_maos, "fx_cupula": fx_cupula, "fx_pilar": fx_pilar, "fx_orbe": fx_orbe, "fx_lua": fx_lua}
A = lambda n: f"animation.{NS}.{n}"
def anims():
    o = {}; E = f"(math.clamp({T}*2.4,0.001,1)*(1-math.clamp(({T}-q.property('monarca:vida')+0.45)*2.4,0,0.999)))"      # cresce ao nascer e some no fim da vida
    o[A("coroa")] = {"loop": True, "bones": {"cacos": R([0, f"{T}*55", 0], [0, s_(90, .5), 0]), "coroa": R(None, None, f"math.clamp({T}*2.5,0.001,1)")}}; o[A("some")] = {"loop": True, "bones": {"root": {"scale": 0}}}
    o[A("orbe")] = {"loop": True, "bones": {"globo": R([0, f"{T}*26", 0], None, f"1+{s_(110, .035)}"), "casca": R([s_(30, 10), f"-{T}*48", 0], None, f"1+{s_(110, .05, 60)}"), "aro0": R([0, f"{T}*90", 0]), "aro1": R([0, f"-{T}*130", 0])}}
    o[A("orbe_m3")] = {"loop": True, "bones": {"pose": R([0, 0, 0], [0, -3, -3.4], .62)}}; o[A("orbe_m1")] = {"loop": True, "bones": {"pose": R([33.61, 9.15, -116.55], [2, -4.5, -1], .46)}}
    o[A("adaga_m3")] = {"loop": True, "bones": {"pose": R([20, 0, 0], [0, -2, -1])}}; o[A("adaga_m1")] = {"loop": True, "bones": {"pose": R([67.44, 32.89, -118.15], [0, 0, 0], .8)}}
    o[A("fx_circulo")] = {"loop": True, "bones": {"a": R([0, f"{T}*70", 0], None, [E, 1, E])}}
    o[A("fx_fenda")] = {"loop": True, "bones": {"poca": R([0, f"{T}*-34", 0], None, [E, 1, E]), **{f"dente{i}": R([0, 0, s_(70, 5, i * 50)], [0, f"(1-{E})*-14", 0]) for i in range(12)}}}
    o[A("fx_maos")] = {"loop": True, "bones": {**{f"mao{i}": R([f"8-{E}*24+{s_(140, 6, i * 61)}", 0, s_(95, 7, i * 47)], [0, f"(1-math.clamp(({T}-{i * .09:.2f})*3,0,1)*{E})*-18", 0]) for i in range(6)}, **{f"palma{i}": R([f"-10+{s_(170, 12, i * 53)}", 0, 0]) for i in range(6)}, **{f"dedos{i}": R([f"-28+{s_(210, 30, i * 71)}", 0, 0]) for i in range(6)}}}
    o[A("fx_cupula")] = {"loop": True, "bones": {"a": R([0, f"{T}*5", 0], None, f"{E}*(1+{s_(60, .008)})")}}; o[A("fx_pilar")] = {"loop": True, "bones": {"a": R([0, f"{T}*120", 0], None, [f"{E}*(1+{s_(300, .2)})", f"math.clamp({T}*3,0.001,1)", f"{E}"])}}
    o[A("fx_orbe")] = {"loop": True, "bones": {"globo": R([f"{T}*200", f"{T}*260", 0], None, f"1+{s_(700, .1)}"), "aro0": R([f"{T}*340", 0, f"{T}*520"])}}; o[A("fx_adaga")] = {"loop": True, "bones": {"pose": R([f"{T}*0", 0, f"{T}*900"])}}
    o[A("fx_lua")] = {"loop": True, "bones": {"root": R(None, None, E), "a": R([s_(20, 8), f"{T}*12", 0]), "halo": R([0, 0, f"{T}*30"]), "halo2": R([s_(40, 14), s_(33, 16), f"-{T}*20"])}}
    # gestos do dono: some em 1ª pessoa para não tampar a mira
    F = "(1-v.is_first_person)"
    def g(n, d, **b): o[A("dono." + n)] = {"animation_length": d, "bones": {k: {"rotation": {t: [f"({x})*{F}" if x else 0 for x in v] for t, v in kf(c).items()}} for k, c in b.items()}}
    g("ergue", 1.6, rightArm="0 0 0 0|.3 -40 0 30|.7 -96 -18 0|1.2 -152 0 -14|1.6 0 0 0", head="0 0 0 0|.4 14 0 0|1.2 -14 0 0|1.6 0 0 0", leftArm="0 0 0 0|.5 16 0 -16|1.2 20 0 -20|1.6 0 0 0")
    g("exercito", 2.6, rightArm="0 0 0 0|.5 30 0 50|1 -170 0 30|2.1 -170 0 34|2.6 0 0 0", leftArm="0 0 0 0|.5 30 0 -50|1 -170 0 -30|2.1 -170 0 -34|2.6 0 0 0", head="0 0 0 0|1 -22 0 0|2.1 -18 0 0|2.6 0 0 0")
    g("aponta", .7, rightArm="0 0 0 0|.15 -110 20 0|.28 -88 -8 0|.5 -88 -8 0|.7 0 0 0"); g("puxa", 1.4, rightArm="0 0 0 0|.3 -90 0 0|.8 -140 0 0|1.1 -60 -20 0|1.4 0 0 0"); g("recolhe", 1.0, rightArm="0 0 0 0|.3 -90 30 40|.6 -60 -50 0|1 0 0 0", leftArm="0 0 0 0|.3 -90 -30 -40|.6 -60 50 0|1 0 0 0")
    g("lanca", .4, rightArm="0 0 0 0|.1 -150 0 20|.2 -50 -14 0|.4 0 0 0"); g("lanca2", .4, leftArm="0 0 0 0|.1 -150 0 -20|.2 -50 14 0|.4 0 0 0"); g("grito", 1.1, rightArm="0 0 0 0|.2 -30 0 -10|.4 20 0 60|.8 18 0 56|1.1 0 0 0", leftArm="0 0 0 0|.2 -30 0 10|.4 20 0 -60|.8 18 0 -56|1.1 0 0 0", head="0 0 0 0|.2 20 0 0|.4 -26 0 0|.8 -24 0 0|1.1 0 0 0")
    return o
