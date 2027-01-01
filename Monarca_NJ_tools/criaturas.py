"""Modelos próprios: os bichos que o jogo só desenha com truque interno, os cinco generais e o soldado."""
from modelo import *
OLHOF = lambda w=.26, h=.2, y=.45: [("north", .25, y, w, h, 1), ("north", .75, y, w, h, -1)]

def quad(nome, corpo, perna, cabeca, focinho=None, orelha=None, rabo=None, peito=None, lado=128, juba=None, olhos=None):
    """bicho de quatro patas. corpo=(larg, alt, comp, altura do chão); perna=(gross, alt); cabeca=(larg, alt, comp, y, z)"""
    m = Modelo(nome); L, H, C, Y = corpo; g, hp = perna
    m.osso("root"); m.osso("body", "root", (0, Y + H / 2, 0)); m.cubo("body", (-L / 2, Y, -C / 2), (L, H, C), "pele")
    for i in range(3): m.cubo("body", (-.6, Y + H - .4, -C / 2 + C * (.15 + i * .28)), (1.2, 1.5 - i * .25, C * .17), "cristal", [-18, 0, 0])        # espinhas de sombra nas costas
    if peito: l, h, c = peito; m.cubo("body", (-l / 2, Y + H / 2 - h / 2 + .6, -C / 2 - c * .25), (l, h, c), "pele")
    cl, ca, cc, cy, cz = cabeca; m.osso("head", "body", (0, cy + ca / 2, cz)); m.cubo("head", (-cl / 2, cy, cz - cc), (cl, ca, cc), "pele", olhos=olhos or OLHOF())
    if focinho: l, h, c = focinho; m.cubo("head", (-l / 2, cy + .02, cz - cc - c), (l, h, c), "liso"); m.cubo("head", (-l / 2 + .2, cy - .35, cz - cc - c + .3), (l - .4, .5, c), "luzes", faces={"up": "nada"})
    if orelha: l, h = orelha; m.par("head", (-cl / 2, cy + ca - .2, cz - cc * .45), (l, h, 1), "pele", [0, 0, -10], [-cl / 2 + l / 2, cy + ca, cz - cc * .4])
    if juba: m.cubo("body", (-juba[0] / 2, Y + H / 2 - juba[1] / 2 + 1, -C / 2 - .5), (juba[0], juba[1], juba[2]), "rasgado", faces={"up": "pele", "north": "pele"})
    dx, dz = L / 2 - g / 2 - .1, C / 2 - g / 2 - .6
    for i, (x, z) in enumerate([(-dx, dz), (dx, dz), (-dx, -dz), (dx, -dz)]): m.osso(f"leg{i}", "body", (x, hp, z)); m.cubo(f"leg{i}", (x - g / 2, 0, z - g / 2), (g, hp + .6, g), "pele"); m.cubo(f"leg{i}", (x - g / 2 - .1, 0, z - g / 2 - .7), (g + .2, 1, 1), "cristal")
    if rabo:
        l, c, a = rabo; m.osso("tail", "body", (0, Y + H - 1, C / 2 - .3), (a, 0, 0)); m.cubo("tail", (-l / 2, Y + H - 1 - l / 2, C / 2 - .4), (l, l, c * .55), "pele"); m.osso("tail2", "tail", (0, Y + H - 1, C / 2 - .4 + c * .5), (12, 0, 0)); m.cubo("tail2", (-l * .38, Y + H - 1 - l * .38, C / 2 - .4 + c * .5), (l * .76, l * .76, c * .5), "brasa")
    return m.forja(lado, 4)
def lobo(): return quad("wolf", (6.4, 6.5, 13, 7), (2.2, 7.5), (6.4, 6, 5, 9.5, -5.6), (3, 2.8, 3.6), (2.2, 3.2), (2.6, 10, 38), (8, 7.8, 6), juba=(8.6, 9.4, 3), olhos=OLHOF(.3, .17, .42))
def gato(): return quad("cat", (4, 4.4, 12, 5), (1.7, 5.4), (5, 4.2, 4.6, 7.6, -5.4), (2.6, 1.7, 1.2), (1.5, 1.8), (1.2, 11, -38), olhos=OLHOF(.26, .3))
def jaguatirica(): return quad("ocelot", (4.2, 4.6, 13, 6.2), (1.8, 6.6), (5, 4.4, 4.8, 9, -5.8), (2.8, 1.8, 1.6), (1.4, 1.5), (1.3, 13, 24), olhos=OLHOF(.3, .2))
def raposa(): return quad("fox", (5.6, 5.2, 10.5, 4.6), (1.9, 5), (7, 5.2, 5, 6, -4.8), (3, 2, 2.8), (2.2, 3), (4, 11, 14), olhos=OLHOF(.2, .2))
def urso(): return quad("polar_bear", (13, 12, 20, 9), (5, 9.6), (8.4, 8, 7, 13, -10), (5, 4, 3.2), (2.2, 2), (3, 3, 30), (14.5, 13.5, 9), 256, olhos=OLHOF(.2, .13, .36))
def panda(): return quad("panda", (17, 13, 22, 7.4), (6, 8), (13, 10, 9, 10, -10.5), (7, 4.6, 2), (4, 3.4), (4, 3, 30), None, 256, olhos=OLHOF(.24, .2, .4))
def ovelha():
    return quad("sheep", (9, 8.6, 14, 8.6), (3.4, 9), (6, 6, 6.6, 14, -6), None, (1.2, 1.6), (2.4, 2.6, -20), (11, 10.6, 12), 128, olhos=OLHOF(.3, .18, .42))
def tartaruga():
    m = Modelo("turtle"); m.osso("root"); m.osso("body", "root", (0, 4, 0)); m.cubo("body", (-8.5, 2, -9), (17, 3, 19), "liso"); m.cubo("body", (-9.5, 4, -10), (19, 3.4, 21), "placa")
    m.cubo("body", (-7, 7, -7.5), (14, 2.4, 16), "gravada", faces={"up": "brasa"}); [m.cubo("body", (-1, 9, -5 + i * 4.6), (2, 2.6 - i * .4, 3), "cristal", [-20, 0, 0]) for i in range(3)]
    m.osso("head", "body", (0, 4, -9.6)); m.cubo("head", (-3, 1.8, -15.5), (6, 5, 6.4), "pele", olhos=OLHOF(.26, .2)); m.cubo("head", (-2, 1.4, -16.6), (4, 1.8, 1.4), "cristal")
    for i, (x, z, a) in enumerate([(-7, 9, -28), (7, 9, 28), (-8, -6, 24), (8, -6, -24)]): s = -1 if x < 0 else 1; l = 7 if i < 2 else 12; m.osso(f"leg{i}", "body", (x, 3, z), (0, a, -s * -12)); m.cubo(f"leg{i}", (x if s > 0 else x - l, 2.2, z - 2.4), (l, 1.4, 5), "pele"); m.cubo(f"leg{i}", (x + l - 1 if s > 0 else x - l, 2, z - 2.6), (1, 1.8, 5.2), "luzes")
    return m.forja(256, 4)
def guardiao(nome="guardian"):
    m = Modelo(nome); m.osso("head", None, (0, 8, 0)); m.cubo("head", (-6, 2, -8), (12, 12, 15), "pele"); m.cubo("head", (-7.4, 3, -6), (14.8, 10, 11), "pele"); m.cubo("head", (-5, 1, -6), (10, 14, 11), "pele")
    m.cubo("head", (-3.4, 4.6, -8.7), (6.8, 6.8, 1), "placa", olhos=[("north", .5, .5, .66, .66, 0)]); k = 0
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 1):
                if abs(x) + abs(y) == 0 and z < 0 or abs(x) + abs(y) + 1 > 2 and z < 0 or (x == 0 and y == 0): continue
                n = f"spikepart{k}"; k += 1; px, py, pz = x * 5.4, 8 + y * 5.4, z * 4.5 - .5; rx, rz = (-z * 32 if y >= 0 else z * 32), (-x * 52 if y > 0 else -x * 90 if y == 0 else -x * 128) ; rz = 180 if (y < 0 and x == 0) else rz
                m.osso(n, "head", (px, py, pz), (rx, 0, -rz)); m.cubo(n, (px - 1, py, pz - 1), (2, 7, 2), "cristal")
    m.osso("tailpart0", "head", (0, 8, 6.5)); m.cubo("tailpart0", (-2, 6, 6.5), (4, 4, 7), "pele"); m.osso("tailpart1", "tailpart0", (0, 8, 13)); m.cubo("tailpart1", (-1.4, 6.6, 13), (2.8, 2.8, 6), "pele"); m.osso("tailpart2", "tailpart1", (0, 8, 18.5)); m.cubo("tailpart2", (-.9, 7.1, 18.5), (1.8, 1.8, 5), "pele"); m.cubo("tailpart2", (-.3, 3.5, 20), (.6, 9, 7), "cristal")
    return m.forja(256, 4)
def cubao(nome, tinta="pele", enxofre=False):
    m = Modelo(nome, Tinta(baixo=(14, 7, 30), alto=(66, 38, 120))); m.osso("cube", None, (0, 0, 0)); m.cubo("cube", (-4, 0, -4), (8, 8, 8), tinta, olhos=[("north", .24, .36, .26, .16, 1), ("north", .76, .36, .26, .16, -1), ("north", .5, .68, .44, .09, 0)]); m.cubo("cube", (-3, 7.6, -3), (6, 1, 6), "brasa")
    for i, (x, z, h) in enumerate([(-2.6, 1, 2.6), (1.4, -2, 1.8), (.4, 2.2, 3.4)]): m.cubo("cube", (x, 8, z), (1.1, h, 1.1), "cristal", [8 * (i - 1), 0, 14 * (1 - i)])
    return m.forja(128, 6)
def morcego():
    m = Modelo("bat"); m.osso("root"); m.osso("body", "root", (0, 8, 0)); m.cubo("body", (-2, 4, -1.6), (4, 7, 3.4), "pele"); m.osso("head", "body", (0, 11, 0)); m.cubo("head", (-2.6, 10.6, -2.6), (5.2, 4.6, 4.6), "pele", olhos=OLHOF(.3, .24)); m.par("head", (-3.4, 14.4, -.6), (2.6, 4.4, .6), "pele", [0, 0, -16], [-2, 14.6, 0])
    for s, n in ((-1, "R"), (1, "L")): m.osso("wing" + n, "body", (s * 2, 10, 0)); m.cubo("wing" + n, (2 if s > 0 else -11, 2.4, .1), (9, 8.6, 0), "asa"); m.osso("wingtip" + n, "wing" + n, (s * 11, 10, 0)); m.cubo("wingtip" + n, (11 if s > 0 else -19, 3.4, .1), (8, 7.4, 0), "asa")
    m.osso("foot", "body", (0, 4, 0)); m.par("foot", (-1.6, 2, -.4), (1, 2.2, 1), "cristal"); return m.forja(128, 5)
def allay():
    m = Modelo("allay"); m.osso("root"); m.osso("body", "root", (0, 7, 0)); m.cubo("body", (-1.6, 3.6, -1), (3.2, 4.4, 2), "manto"); m.cubo("body", (-2, .6, -1.3), (4, 3.6, 2.6), "rasgado", faces={"up": "liso", "down": "furo"}); m.osso("head", "body", (0, 8, 0)); m.cubo("head", (-2.6, 8, -2.6), (5.2, 5, 5.2), "pele", olhos=OLHOF(.26, .22, .5))
    m.arco("head", (0, 14.6, 0), 2.6, 0, 360, 8, .5, .5, "luzes", "xz")
    for s, n in ((-1, "R"), (1, "L")): m.osso("arm" + n, "body", (s * 1.8, 7.4, 0)); m.cubo("arm" + n, (1.6 if s > 0 else -2.8, 3.4, -.7), (1.2, 4.2, 1.4), "pele"); m.osso("wing" + n, "body", (s * .7, 7, 1)); m.cubo("wing" + n, (s * .7, 1.6, 1) if s > 0 else (-.7, 1.6, 1), (0, 8, 7), "veu")
    return m.forja(128, 6)
def abelha():
    m = Modelo("bee"); m.osso("root"); m.osso("body", "root", (0, 5.5, 0)); m.cubo("body", (-3.5, 2, -5), (7, 7, 10), "pele", olhos=OLHOF(.3, .3, .42)); [m.cubo("body", (-3.7, 1.8, z), (7.4, 7.4, 1.6), "brasa") for z in (-1.4, 2)]; m.cubo("body", (-.4, 5, 5), (.8, .8, 2.6), "cristal"); m.par("body", (-2, 8, -7.4), (.7, .7, 3.4), "cristal", [24, 0, 0], [-1.6, 8, -5])
    for s, n in ((-1, "R"), (1, "L")): m.osso("wing" + n, "body", (s * 1.5, 9, -2)); m.cubo("wing" + n, (1.5 if s > 0 else -10.5, 9.1, -3), (9, 0, 6), "veu")
    for i, z in enumerate((-2.6, 0, 2.6)): m.osso(f"leg{i}", "body", (0, 2, z)); m.par(f"leg{i}", (-2, 0, z), (.8, 2.2, .8), "cristal")
    return m.forja(128, 5)
PROPRIOS = {"wolf": lobo, "cat": gato, "ocelot": jaguatirica, "fox": raposa, "polar_bear": urso, "panda": panda, "sheep": ovelha, "turtle": tartaruga, "guardian": guardiao, "elder_guardian": lambda: guardiao("elder_guardian"), "slime": lambda: cubao("slime"), "magma_cube": lambda: cubao("magma_cube", "brasa"), "sulfur_cube": lambda: cubao("sulfur_cube", "placa"), "bat": morcego, "allay": allay, "bee": abelha}
def nautilo(nome="nautilus"):
    m = Modelo(nome); m.osso("root"); m.osso("body", "root", (0, 8, 0)); m.cubo("body", (-5, 2, -7), (10, 9, 9), "pele", olhos=OLHOF(.34, .3, .36)); m.cubo("body", (-3, 1.4, -8), (6, 2.4, 2), "liso")
    for i in range(9): a = math.radians(-40 + i * 38); r = 8.4 - i * .62; e = 7.6 - i * .62; m.centro("body", (0, 9 + sen(a) * r * .8, 5 + cos(a) * r * .8), (e * 1.5, e, e), "placa" if i % 2 else "brasa", [math.degrees(a), 0, 0])
    for i in range(6): x = -4 + i * 1.6; m.osso(f"tentacle{i}", "body", (x, 3, -6.6)); m.cubo(f"tentacle{i}", (x - .5, -4.6 + abs(i - 2.5) * .6, -7.2), (1, 8, 1), "brasa")
    return m.forja(256, 4)
def baiacu():
    m = Modelo("pufferfish"); m.osso("root"); m.osso("body", "root", (0, 5, 0)); m.cubo("body", (-4.5, 0, -4.5), (9, 9, 9), "pele", olhos=OLHOF(.28, .26, .36)); m.cubo("body", (-1.6, 2, -5.3), (3.2, 1.8, 1), "liso")
    for i, (x, y, z) in enumerate([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if abs(a) + abs(b) + abs(c) == 2 and not (c < 0 and b == 0)]): m.osso(f"spikepart{i}", "body", (x * 4.2, 4.5 + y * 4.2, z * 4.2), (z * 90 if y == 0 else -z * 45 if y > 0 else 180 + z * 45, 0, (x * 90 if z == 0 and y == 0 else x * 45 if y >= 0 else 180 - x * 45) if x else 0)); m.cubo(f"spikepart{i}", (x * 4.2 - .5, 4.5 + y * 4.2, z * 4.2 - .5), (1, 3.4, 1), "cristal")
    m.osso("tail", "body", (0, 5, 4.4)); m.cubo("tail", (-.4, 2.4, 4.4), (.8, 5, 4), "asa"); m.osso("finR", "body", (-4.5, 5, 0)); m.cubo("finR", (-7.5, 4, -1.5), (3, 3, .4), "liso"); m.osso("finL", "body", (4.5, 5, 0)); m.cubo("finL", (4.5, 4, -1.5), (3, 3, .4), "liso"); return m.forja(128, 5)
def neve():
    m = Modelo("snow_golem"); m.osso("root"); m.osso("piece2", "root"); m.cubo("piece2", (-6, 0, -6), (12, 11, 12), "pele"); m.osso("piece1", "piece2", (0, 11, 0)); m.cubo("piece1", (-5, 11, -5), (10, 9, 10), "pele"); [m.cubo("piece1", (-.7, y, -5.5), (1.4, 1.4, .8), "luzes") for y in (12.5, 15, 17.5)]
    m.osso("head", "piece1", (0, 20, 0)); m.cubo("head", (-4, 20, -4), (8, 7.5, 8), "pele", olhos=OLHOF(.26, .2) + [("north", .5, .76, .5, .12, 0)]); [m.cubo("head", (-3 + i * 1.5, 27.3, -2.6 + (i % 2) * 2.6), (1.2, 2 + (i * 7 % 3) * 1.1, 1.2), "cristal", [0, 0, 12 - i * 6]) for i in range(5)]
    for s, n in ((-1, "R"), (1, "L")): m.osso("arm" + n, "piece1", (s * 4.6, 18, 0), (0, 0, s * 42)); m.cubo("arm" + n, (4.6 if s > 0 else -15.6, 17.2, -.8), (11, 1.6, 1.6), "brasa"); m.cubo("arm" + n, (14 if s > 0 else -16, 17.6, -2.4), (2, .8, 4.8), "cristal")
    return m.forja(256, 4)
PROPRIOS.update(nautilus=nautilo, zombie_nautilus=lambda: nautilo("zombie_nautilus"), pufferfish=baiacu, snow_golem=neve)
