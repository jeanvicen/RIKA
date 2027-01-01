"""Os cinco generais, o soldado sombra e o dragão: modelos e animações feitos à mão. Desenhos originais."""
from modelo import *
VIO = Tinta(); CIANO = Tinta(luz=(64, 224, 214), miolo=(226, 255, 250), baixo=(7, 9, 18), alto=(38, 40, 82), borda=(84, 74, 168)); FERRO = Tinta(luz=(205, 92, 255), miolo=(255, 226, 250), baixo=(12, 9, 20), alto=(58, 46, 88), borda=(120, 92, 176)); ASTRO = Tinta(luz=(120, 132, 255), miolo=(232, 236, 255), baixo=(9, 7, 22), alto=(46, 34, 98), borda=(96, 78, 190)); VIDRO = Tinta(luz=(170, 96, 255), miolo=(250, 232, 255), baixo=(8, 5, 16), alto=(40, 27, 72), borda=(92, 56, 160))
LADO = ((-1, "R"), (1, "L"))

def humano(m, s, c, *, quadril, torso, ombro, cabeca, perna, braco, tinta="placa"):
    """esqueleto com joelho e cotovelo. perna=(larg, alt total, afastamento); braco=(larg, comp)"""
    lp, hp, dp = perna; lb, cb = braco
    m.osso("root"); m.osso("quadril", "root", (0, hp, 0)); m.osso("torso", "quadril", (0, hp + quadril, 0)); m.osso("head", "torso", (0, hp + quadril + torso, 0)); ot = hp + quadril + torso - lb * .5
    for k, n in LADO:
        m.osso("leg" + n, "quadril", (k * dp, hp, 0)); m.cubo("leg" + n, (k * dp - lp / 2, hp / 2, -lp / 2), (lp, hp / 2 + .8, lp), tinta); m.osso("canela" + n, "leg" + n, (k * dp, hp / 2, 0)); m.cubo("canela" + n, (k * dp - lp / 2 - .2, 0, -lp / 2 - .2), (lp + .4, hp / 2, lp + .4), tinta); m.cubo("canela" + n, (k * dp - lp / 2 - .1, 0, -lp / 2 - 1.6), (lp + .2, 1.7, 1.8), tinta)
        m.osso("arm" + n, "torso", (k * ombro, ot, 0)); m.cubo("arm" + n, (k * ombro - lb / 2, ot - cb / 2, -lb / 2), (lb, cb / 2 + lb * .35, lb), "liso"); m.osso("fore" + n, "arm" + n, (k * ombro, ot - cb / 2, 0)); m.cubo("fore" + n, (k * ombro - lb / 2 - .15, ot - cb, -lb / 2 - .15), (lb + .3, cb / 2, lb + .3), tinta); m.osso("mao" + n, "fore" + n, (k * ombro, ot - cb + .6, 0))
    return ot
def espada(m, osso, x, y, comp, larg, guarda=5):
    """espada apontada para a frente, saindo da mão"""
    m.cubo(osso, (x - .5, y - .5, -2.4), (1, 1, 6.4), "manto"); m.cubo(osso, (x - .7, y - .7, 3.6), (1.4, 1.4, 1.4), "cristal"); m.cubo(osso, (x - .8, y - guarda / 2, -3.4), (1.6, guarda, 1.3), "placa")
    m.cubo(osso, (x - .25, y - larg / 2, -3.4 - comp), (.5, larg, comp), "brasa", faces={"up": "luzes", "down": "luzes", "north": "luzes"}); m.cubo(osso, (x - .25, y - larg * .32, -3.4 - comp - larg * .8), (.5, larg * .64, larg * .9), "luzes", [45, 0, 0], [x, y, -3.4 - comp])

def vesper():
    """cavaleiro do eclipse: crista de lua, viseira em fenda, capa de estilhaços e anel quebrado girando nas costas"""
    m = Modelo("vesper", VIO); ot = humano(m, 1, 1, quadril=3, torso=11, ombro=6.6, cabeca=8, perna=(4.2, 17, 2.7), braco=(3.6, 15))
    m.cubo("quadril", (-4.4, 16, -2.6), (8.8, 4.4, 5.2), "placa"); m.par("quadril", (-6, 11, -2.2), (2, 7.5, 4.6), "placa", [0, 0, -12], [-5, 18, 0]); m.cubo("quadril", (-1.8, 10, -3.2), (3.6, 7.5, .8), "gravada")
    m.cubo("torso", (-5, 20, -2.8), (10, 5, 5.6), "placa"); m.cubo("torso", (-5.8, 24.6, -3.4), (11.6, 6.6, 6.8), "placa", faces={"north": "gravada"}); m.cubo("torso", (-2.4, 30.8, -2.4), (4.8, 1.2, 4.8), "liso")
    for i in range(3): m.par("armR", (-10 - i * 1.1, 27.6 + i * 1.7, -3 + i * .3), (5.4 - i * .4, 1.8, 6 - i * .6), "placa", [0, 0, 18 + i * 9], [-7, 29 + i, 0])
    m.cubo("head", (-3.8, 31.4, -3.8), (7.6, 8, 7.6), "placa", olhos=[("north", .5, .44, .82, .1, 0)], faces={"down": "liso"}); m.cubo("head", (-.6, 32, -4.5), (1.2, 4.2, 1), "placa"); m.par("head", (-4.5, 31.2, -3), (1, 5.4, 5), "placa", [0, 0, 8])
    m.arco("head", (0, 45.5, -1), 7, -165, -20, 9, lambda t: .6 + 2.2 * sen(PI * t), 1, "luzes"); m.arco("head", (0, 45.5, -.6), 6, -155, -25, 7, lambda t: .6 + 1.4 * sen(PI * t), 1.6, "placa")
    for cx in range(3):
        pai = "torso"
        for l in range(3):
            n = f"capa{cx}{l}"; y = 30.6 - l * 7.6; w = 4.6 + l * .7; x = (cx - 1) * (4 + l * .5); m.osso(n, pai, (x, y, 3.6 + l * .3), None if l else (8, 0, 0)); m.cubo(n, (x - w / 2, y - 8, 3.5 + l * .3 + (cx % 2) * .25), (w, 8.2, .35), "rasgado" if l == 2 else "manto"); pai = n
    m.osso("anel", "torso", (0, 29, 8)); m.arco("anel", (0, 29, 8), 12, 20, 158, 10, lambda t: 1 + 1.9 * sen(PI * t), 1.2, "placa"); m.arco("anel", (0, 29, 7.3), 11.2, 28, 150, 9, .5, .5, "luzes"); m.arco("anel", (0, 29, 8), 12, 200, 318, 8, lambda t: .7 + 1.5 * sen(PI * t), 1, "cristal")
    espada(m, "maoR", -6.6, ot - 14.6, 27, 4.4, 9); return m.forja(512, 7)
def quelix():
    """inseto-foice: louva-a-deus com carapaça de escaravelho, quatro patas e quatro asas de véu"""
    m = Modelo("quelix", CIANO); m.osso("root"); m.osso("quadril", "root", (0, 12, 2)); m.cubo("quadril", (-3, 10, -2), (6, 5, 7), "placa")
    m.osso("abd0", "quadril", (0, 12.5, 5)); m.cubo("abd0", (-3.8, 8.6, 4.4), (7.6, 7.4, 7), "placa"); m.osso("abd1", "abd0", (0, 12.5, 11)); m.cubo("abd1", (-3.2, 9, 11), (6.4, 6.2, 6), "placa"); m.cubo("abd1", (-2.4, 15, 11.6), (4.8, .8, 4.6), "brasa"); m.osso("abd2", "abd1", (0, 12.5, 16.6)); m.cubo("abd2", (-2, 10, 16.6), (4, 4.2, 5), "placa"); m.cubo("abd2", (-.5, 11.6, 21), (1, 1, 5), "cristal", [-18, 0, 0]); m.cubo("abd0", (-3, 15.8, 5), (6, .9, 5.6), "brasa")
    m.osso("torso", "quadril", (0, 14, -.6), (-16, 0, 0)); m.cubo("torso", (-2.6, 13, -3), (5.2, 10, 4.8), "placa"); m.cubo("torso", (-3.8, 20, -3.4), (7.6, 6.4, 6), "placa", faces={"north": "gravada"}); m.par("torso", (-5.4, 23, -2.4), (2.6, 2.6, 4.6), "placa", [0, 0, 28]); [m.cubo("torso", (-.4, 15 + i * 3.2, 1.6), (.8, 2.6, 2.6 - i * .4), "cristal", [-30, 0, 0]) for i in range(3)]
    m.osso("head", "torso", (0, 26.4, -1), (16, 0, 0)); m.cubo("head", (-3.6, 28.4, -4.4), (7.2, 2.8, 4.8), "placa"); m.cubo("head", (-2.6, 26.6, -4.8), (5.2, 2.4, 4), "placa"); m.cubo("head", (-1.4, 25, -5), (2.8, 2, 2.8), "liso"); m.par("head", (-5.4, 27.8, -4.2), (2.4, 3.8, 3.8), "luzes", [0, 0, 24], [-4, 29, -2]); m.par("head", (-1.7, 23.8, -5.4), (.8, 2.2, 1), "cristal", [0, 0, -14]); m.cubo("head", (-.5, 31, -4.6), (1, 1.4, 3), "luzes")
    for k, n in LADO:
        m.osso("antena" + n, "head", (k * 1.4, 31, -4), (-38, 0, k * 22)); m.cubo("antena" + n, (k * 1.4 - .2, 31, -4.2), (.4, 7, .4), "liso"); m.cubo("antena" + n, (k * 1.4 - .4, 37.6, -4.4), (.8, 1.6, .8), "luzes")
        x = k * 4.6; m.osso("arm" + n, "torso", (x, 23.6, -.6), (-52, 0, -k * 12)); m.cubo("arm" + n, (x - 1.2, 15, -1.8), (2.4, 9.4, 2.4), "placa"); m.osso("fore" + n, "arm" + n, (x, 15.2, -.6), (-84, 0, 0)); m.cubo("fore" + n, (x - 1.1, 5, -1.7), (2.2, 10.6, 2.2), "placa"); m.cubo("fore" + n, (x - .25, 5.6, -3), (.5, 9, 1.4), "luzes")
        m.osso("foice" + n, "fore" + n, (x, 5.4, -.6), (118, 0, 0)); [m.cubo("foice" + n, (x - .35, 5.4 - (j + 1) * 4.6, -2 + j * .9), (.7, 5, 3.4 - j * .8), "brasa", [j * 9, 0, 0], [x, 5.4, -.6], faces={"north": "luzes"}) for j in range(4)]
        for j, (z, a) in enumerate(((-.6, 34), (4, -38))):
            i = j * 2 + (k > 0); m.osso(f"pata{i}", "quadril", (k * 2.8, 12, z), (0, k * a, -k * 62)); m.cubo(f"pata{i}", (k * 2.8 - 1, 12, z - 1), (2, 10, 2), "placa"); m.osso(f"tarso{i}", f"pata{i}", (k * 2.8, 21.6, z), (0, 0, -k * 100)); m.cubo(f"tarso{i}", (k * 2.8 - .7, 21.6, z - .7), (1.4, 12, 1.4), "placa"); m.cubo(f"tarso{i}", (k * 2.8 - .4, 33, z - .4), (.8, 5, .8), "cristal")
        for j, (y, c, a) in enumerate(((23.4, 21, 20), (20.4, 15, -4))): m.osso(f"wing{j}{n}", "torso", (k * 1.4, y, 2), (16 + j * 10, -k * 28, 0)); m.cubo(f"wing{j}{n}", (1.4 if k > 0 else -1.4 - c, y - 5, 2 + j * .3), (c, 9 - j * 2, 0), "veu", [0, 0, k * a], [k * 1.4, y, 2])
    return m.forja(512, 7)
def bastiao():
    """fortaleza que anda: ombros de torre com ameias, portão aceso no peito e punhos de bloco"""
    m = Modelo("bastiao", FERRO); ot = humano(m, 1, 1, quadril=5, torso=19, ombro=15, cabeca=8, perna=(9, 19, 6.4), braco=(8, 27))
    m.cubo("quadril", (-9, 17, -6), (18, 8, 12), "placa"); m.cubo("quadril", (-4, 12, -7), (8, 9, 2), "gravada"); m.par("quadril", (-13, 13, -5.4), (4, 10, 11), "placa", [0, 0, -9])
    m.cubo("torso", (-11, 24, -7), (22, 9, 14), "placa"); m.cubo("torso", (-13, 32, -8), (26, 13, 16), "placa")
    m.cubo("torso", (-5, 27.5, -9.2), (10, 14, 2), "luzes", faces={"up": "placa", "down": "placa"}); [m.cubo("torso", (-5 + i * 2.25, 27.5, -9.9), (1, 14, .8), "placa") for i in range(5)]; [m.cubo("torso", (-5.4, 29.5 + i * 3.8, -10.2), (10.8, 1, .8), "placa") for i in range(3)]; m.arco("torso", (0, 41, -9), 5.8, 0, 180, 7, 2.2, 2.6, "placa")
    m.cubo("torso", (-7, 30, 8), (14, 14, 3), "placa"); [m.cubo("torso", (x, 40, 7.4), (2.4, 9 + (i % 2) * 3, 2.4), "brasa") for i, x in enumerate((-6, -1.2, 3.6))]
    for k, n in LADO:
        x = k * 15; m.cubo("arm" + n, (x - 6, 37, -6), (12, 12, 12), "placa", faces={"north": "gravada"}); m.cubo("arm" + n, (x - 6.8, 48, -6.8), (13.6, 2.4, 13.6), "placa")
        for a in (-5.2, 0, 5.2):
            for b in (-5.2, 0, 5.2):
                if a or b: m.cubo("arm" + n, (x + a - 1.5, 50.2, b - 1.5), (3, 2.8, 3), "placa")
        m.cubo("arm" + n, (x - 2, 50.2, -2), (4, 1.6, 4), "luzes"); m.cubo("fore" + n, (x - 5, 12.4, -5), (10, 11, 10), "placa"); m.cubo("fore" + n, (x - 5.4, 20, -5.4), (10.8, 1.2, 10.8), "luzes"); [m.cubo("fore" + n, (x - 4.6 + i * 3.2, 11.4, -6), (2.8, 5, 2.2), "placa") for i in range(3)]; m.cubo("canela" + n, (k * 6.4 - 5.4, 7.6, -5.6), (10.8, 2, 11), "placa")
    m.cubo("head", (-4.6, 43.6, -6), (9.2, 8.4, 9), "placa", olhos=[("north", .28, .42, .3, .12, 1), ("north", .72, .42, .3, .12, -1)]); m.cubo("head", (-5.2, 42.6, -6.8), (10.4, 3, 3), "placa"); [m.cubo("head", (-4.8 + i * 3.6, 51.8, -5.6), (2.4, 2.6, 2.4), "placa") for i in range(3)]; return m.forja(512, 5)
def ominar():
    """mago das órbitas: manto sem pernas, quatro mãos soltas, um olho só, astrolábio e tomos girando"""
    m = Modelo("ominar", ASTRO); m.osso("root"); m.osso("quadril", "root", (0, 18, 0)); m.cubo("quadril", (-4.6, 14, -3.4), (9.2, 8, 6.8), "manto")
    for i in range(8):
        a = i * 45; x, z = sen(math.radians(a)) * 3.4, -cos(math.radians(a)) * 2.6; m.osso(f"saia{i}", "quadril", (x, 16, z), (0, -a, 0)); m.cubo(f"saia{i}", (x - 2.1, 7, z - .4), (4.2, 9.6, .8), "manto"); m.osso(f"barra{i}", f"saia{i}", (x, 7.4, z)); m.cubo(f"barra{i}", (x - 1.9, -1.4, z - .3), (3.8, 9, .6), "rasgado")
    m.osso("torso", "quadril", (0, 22, 0)); m.cubo("torso", (-5.2, 21, -3.4), (10.4, 10, 6.8), "manto"); m.cubo("torso", (-1.6, 21, -3.9), (3.2, 10, .8), "gravada"); m.par("torso", (-8.4, 28, -4), (5.4, 3.4, 8), "placa", [0, 0, 16]); m.par("torso", (-9.4, 30.4, -2.6), (4, 1, 5.2), "luzes", [0, 0, 24])
    m.osso("head", "torso", (0, 31, 0)); m.cubo("head", (-4.4, 31.4, -4), (8.8, 9, 8.6), "manto", faces={"north": "furo", "down": "furo"}); m.cubo("head", (-3.6, 31.6, -2.4), (7.2, 8, 6), "liso", olhos=[("north", .5, .5, .26, .72, 0)]); m.cubo("head", (-3.4, 40, -3.4), (6.8, 3.4, 8), "manto"); m.cubo("head", (-2, 42.4, 0), (4, 3, 7), "manto", [24, 0, 0]); m.par("head", (-4.9, 31, -5), (1.2, 9.4, 2), "manto"); m.cubo("head", (-4.6, 39.6, -5), (9.2, 1.4, 2), "manto")
    m.osso("astro", "torso", (0, 38, 6)); m.arco("astro", (0, 38, 6), 14, 0, 360, 20, .8, .8, "luzes"); m.arco("astro", (0, 38, 6), 15.4, 0, 360, 10, lambda t: .9, 1, "placa"); [m.centro("astro", (14 * cos(math.radians(a)), 38 + 14 * sen(math.radians(a)), 6), (2.6, 2.6, 2.6), "cristal", [0, 0, 45]) for a in range(0, 360, 60)]
    m.osso("astrob", "torso", (0, 38, 6)); m.arco("astrob", (0, 38, 6), 9.6, 20, 340, 14, .7, .7, "cristal"); m.centro("astrob", (9.6, 38, 6), (2, 2, 2), "luzes", [0, 0, 45])
    for i, (x, y, z) in enumerate(((-12, 25, -5), (12, 25, -5), (-13, 15, -3), (13, 15, -3))):
        k = -1 if x < 0 else 1; n = f"mao{i}"; m.osso(n, "torso", (x, y, z)); m.cubo(n, (x - 1.6, y - 1.8, z - .8), (3.2, 3.4, 1.6), "placa"); m.cubo(n, (x - 1.9, y - 3.6, z - 1.1), (3.8, 2, 2.2), "gravada"); [m.cubo(n, (x - 1.5 + j * .8, y + 1.5, z - .5 - (j % 2) * .2), (.6, 2.6 - abs(j - 1.5) * .5, .8), "placa", [-18, 0, 0]) for j in range(4)]; m.cubo(n, (x - k * 1.7 - .4, y - .6, z - .5), (.8, 2.2, .8), "placa", [0, 0, k * 34])
    m.osso("orbita", "torso", (0, 27, 0))
    for i in range(3): a = math.radians(i * 120); x, z = 17 * cos(a), 17 * sen(a); m.osso(f"tomo{i}", "orbita", (x, 27, z), (12, math.degrees(a) + 90, 0)); m.cubo(f"tomo{i}", (x - 2.4, 24, z - .9), (4.8, 6, 1.8), "gravada", faces={"up": "luzes", "down": "luzes", "west": "luzes"})
    m.osso("foco", "torso", (0, 27, -12)); m.centro("foco", (0, 27, -12), (2.6, 2.6, 2.6), "luzes", [45, 0, 45]); m.arco("foco", (0, 27, -12), 3.4, 0, 360, 8, .4, .4, "cristal"); return m.forja(512, 7)
def vharun(nome="vharun", tinta=VIDRO):
    """dragão de montaria: juba de cristal, dois pares de asas, pescoço e cauda em segmentos"""
    m = Modelo(nome, tinta); m.osso("root"); m.osso("corpo", "root", (0, 22, 0)); m.cubo("corpo", (-7, 15, -14), (14, 13, 16), "placa"); m.cubo("corpo", (-6, 15.6, 1), (12, 11, 14), "pele"); m.cubo("corpo", (-5, 13.6, -12), (10, 2, 24), "brasa"); m.cubo("corpo", (-4, 27.4, -4), (8, 1.6, 9), "manto"); m.cubo("corpo", (-3.4, 28.4, 4), (6.8, 4, 1.6), "placa"); [m.cubo("corpo", (-.9, 27, -13 + i * 4.4 + (i > 1) * 10), (1.8, 5 - i * .5, 3), "cristal", [-28, 0, 0]) for i in range(5)]
    pai = "corpo"; y, z = 24, -13
    for i in range(4):
        n = f"neck{i}"; e = 7.4 - i * .7; m.osso(n, pai, (0, y, z), (-34 if i == 0 else 8 if i < 3 else 14, 0, 0)); m.cubo(n, (-e / 2, y - e / 2, z - 7), (e, e, 7.6), "placa"); [m.cubo(n, (k * e / 2 - .7, y + e / 2 - 1.2, z - 5), (1.4, 5.6 - i * .5, 1.8), "cristal", [-46, 0, k * 26]) for k in (-1, 0, 1)]; z -= 6.6; pai = n
    m.osso("head", pai, (0, y, z), (12, 0, 0)); m.cubo("head", (-4, y - 2, z - 7), (8, 6, 8), "placa", olhos=[("east", .5, .4, .42, .2, 1), ("west", .5, .4, .42, .2, -1), ("north", .12, .3, .2, .16, 1), ("north", .88, .3, .2, .16, -1)]); m.cubo("head", (-2.8, y - 1.6, z - 15), (5.6, 3.6, 8.4), "placa"); [m.cubo("head", (s * 2.3 - .4, y - 2.6, z - 14.4 + j * 2.6), (.8, 1.6, .8), "luzes") for s in (-1, 1) for j in range(3)]; m.par("head", (-4.4, y + 2.6, z - 2), (1.6, 1.6, 10), "cristal", [26, 14, 0], [-3.6, y + 3, z - 2]); m.par("head", (-5, y, z - 1), (1, 1.2, 7), "cristal", [6, 28, 0], [-4.4, y, z - 1]); m.cubo("head", (-.6, y + 3.4, z - 6), (1.2, 2.6, 6), "cristal", [18, 0, 0])
    m.osso("boca", "head", (0, y - 2, z - 1), (10, 0, 0)); m.cubo("boca", (-2.5, y - 3.8, z - 14), (5, 1.8, 13), "placa", faces={"up": "luzes"})
    pai = "corpo"; yy, zz = 23, 14
    for i in range(6): n = f"tail{i}"; e = 7.4 - i * 1.1; m.osso(n, pai, (0, yy, zz), (-10 if i == 0 else 4, 0, 0)); m.cubo(n, (-e / 2, yy - e / 2, zz - .4), (e, e, 8.4), "placa"); m.cubo(n, (-.6, yy + e / 2 - .4, zz + 1), (1.2, 3.4 - i * .3, 3.4), "cristal", [-26, 0, 0]); zz += 7.8; pai = n
    m.par(pai, (-7, yy - .3, zz - 2), (7, .6, 8), "cristal", [0, 22, 0], [0, yy, zz - 2], troca=("", ""))
    for k, n in LADO:
        for j, (z0, c1, c2, al, yb) in enumerate(((-8, 20, 26, 26, 26), (6, 12, 14, 15, 24))):
            x = k * 6; w = f"wing{j}{n}"; t = f"wingtip{j}{n}"; m.osso(w, "corpo", (x, yb, z0), (0, 0, 0)); m.cubo(w, (x if k > 0 else x - c1, yb - 1.1, z0 - 1.1), (c1, 2.2, 2.2), "placa"); m.cubo(w, (x if k > 0 else x - c1, yb - .1, z0 + .6), (c1, 0, al), "asa"); m.osso(t, w, (x + k * c1, yb, z0)); xt = x + k * c1; m.cubo(t, (xt if k > 0 else xt - c2, yb - .7, z0 - .7), (c2, 1.4, 1.4), "placa"); m.cubo(t, (xt if k > 0 else xt - c2, yb - .1, z0 + .4), (c2, 0, al * .92), "asa"); m.cubo(t, (xt - .6, yb - .5, z0 - 4.6), (1.2, 1.2, 4), "cristal", [18, 0, 0])
        for j, zq in enumerate((-9, 10)):
            x = k * 7; p = f"pata{j}{n}"; m.osso(p, "corpo", (x, 19, zq)); m.cubo(p, (x - 2.2, 9.4, zq - 2.6), (4.4, 11, 5.4), "placa"); m.osso(f"tarso{j}{n}", p, (x, 10, zq)); m.cubo(f"tarso{j}{n}", (x - 1.6, 1, zq - 1.6), (3.2, 9.4, 3.2), "placa"); m.cubo(f"tarso{j}{n}", (x - 2.4, 0, zq - 4.4), (4.8, 2, 6), "placa"); [m.cubo(f"tarso{j}{n}", (x - 2.3 + i * 1.7, 0, zq - 6.4), (1.1, 1.3, 2.4), "cristal") for i in range(3)]
    return m.forja(512, 6)
def soldado():
    """o soldado genérico: capuz-elmo, lança e escudo redondo"""
    m = Modelo("soldado", VIO); ot = humano(m, 1, 1, quadril=2, torso=10, ombro=5.6, cabeca=8, perna=(3.8, 12, 2.1), braco=(3.2, 11.6), tinta="pele")
    m.cubo("quadril", (-4, 11.4, -2.4), (8, 3, 4.8), "placa"); m.cubo("quadril", (-3.6, 6, -2.8), (7.2, 6, .5), "rasgado"); m.cubo("torso", (-4.2, 13.8, -2.4), (8.4, 10.2, 4.8), "pele"); m.cubo("torso", (-4.6, 18, -3), (9.2, 5.4, 6), "placa", faces={"north": "gravada"}); m.cubo("head", (-3.6, 24, -3.4), (7.2, 7, 7), "liso", olhos=OLHOS2); m.cubo("head", (-4.2, 24.2, -2.6), (8.4, 7.6, 7), "placa", faces={"north": "furo"}); m.cubo("head", (-4.4, 30.4, -4.2), (8.8, 1.8, 4), "placa"); m.cubo("head", (-.7, 31.4, -3.4), (1.4, 2.4, 7), "cristal"); m.par("armR", (-8.2, 21, -2.4), (4.8, 2.6, 4.8), "placa", [0, 0, 14])
    m.osso("capa0", "torso", (0, 23.6, 2.6), (6, 0, 0)); m.cubo("capa0", (-4, 14, 2.6), (8, 9.8, .4), "manto"); m.osso("capa1", "capa0", (0, 14.2, 2.8)); m.cubo("capa1", (-4.4, 5, 2.6), (8.8, 9.4, .4), "rasgado")
    y = ot - 11; m.cubo("maoR", (-6.1, y - .5, -20), (1, 1, 30), "placa"); m.cubo("maoR", (-5.9, y - 1.6, -27), (.6, 3.2, 7.4), "luzes"); m.cubo("maoR", (-6.3, y - 2.2, -20.8), (1.4, 4.4, 1.2), "placa"); m.arco("foreL", (8.2, y + 3.4, 0), 4.6, 0, 360, 10, 2, 1, "placa", "xy") if 0 else None
    for i, (a, b) in enumerate(((11, 7), (7, 11), (9.6, 9.6))): m.cubo("foreL", (7.5 + i * .12, y + 3.2 - a / 2, -b / 2), (1, a, b), "placa")
    m.cubo("foreL", (8.5, y + 1.7, -1.5), (.9, 3, 3), "luzes"); return m.forja(256, 6)
OLHOS2 = [("north", .28, .42, .26, .14, 1), ("north", .72, .42, .26, .14, -1)]

# ------------------------------------------------------------ animação feita à mão
T, D, MV = "q.life_time", "q.modified_distance_moved", "math.min(q.modified_move_speed,1)"
s_ = lambda v, a, f=0: f"math.sin({T}*{v}{f:+g})*{a}"
def kf(t):
    """'0 0 0 0|.3 -90 0 20' vira quadros-chave"""
    o = {}
    for p in t.split("|"): a = [float(x) for x in p.split()]; o[f"{a[0]:g}" if a[0] % 1 else f"{a[0]:.1f}"] = a[1:]
    return o
def suave(d, cat=True):
    """liga a curva suave em todos os quadros do meio"""
    for b in d.values():
        for c, v in list(b.items()):
            if isinstance(v, dict): b[c] = {k: {"post": x, "lerp_mode": "catmullrom"} if isinstance(x, list) else x for k, x in v.items()}
    return d
def pacote(nome, vida, **k):
    P = f"animation.{NS}.{nome}."; dur = dict(nasce=2.0, some=1.2, golpe_a=.5, golpe_b=.55, ruge=1.7, especial=1.4); o = {P + "vida": {"loop": True, "bones": vida}}
    for n, b in k.items(): o[P + n] = {"animation_length": dur[n], **({"loop": "hold_on_last_frame"} if n in ("nasce", "some") else {}), "bones": suave({x: {c: kf(v) for c, v in y.items()} for x, y in b.items()})}
    return o
def R(r=None, p=None, e=None): return {**({"rotation": r} if r else {}), **({"position": p} if p else {}), **({"scale": e} if e else {})}
def anda(passo=34, ap=38, joelho=46, braco=26, peso=1.4):
    """caminhada com joelho e cotovelo"""
    v = {}
    for k, n in LADO:
        f = 0 if k < 0 else 180
        v["leg" + n] = R([f"math.cos({D}*{passo}+{f})*{MV}*{ap}-2", 0, -k * -2]); v["canela" + n] = R([f"math.max(0,math.sin({D}*{passo}+{f}))*{MV}*{joelho}+4", 0, 0])
        v["arm" + n] = R([f"math.cos({D}*{passo}+{180 - f})*{MV}*{braco}+{s_(58, 2.4, 90 * (k > 0))}", 0, f"{-k * 9}+{s_(44, 1.8)}"]); v["fore" + n] = R([f"-16-{MV}*18", 0, 0])
    v["root"] = R(None, [0, f"math.abs(math.cos({D}*{passo}))*{MV}*{peso}", 0]); v["quadril"] = R([0, f"math.cos({D}*{passo})*{MV}*7", 0]); v["torso"] = R([f"{s_(58, 1.6)}+{MV}*7", f"-math.cos({D}*{passo})*{MV}*10", 0]); v["head"] = R([f"q.target_x_rotation-{MV}*5", "q.target_y_rotation", s_(37, 2)]); return v
def anim_vesper():
    v = anda(30, 36, 52, 20); v["maoR"] = R([f"30-{MV}*16+{s_(58, 2)}", 0, 0]); v["anel"] = R([0, 0, f"{T}*26"], [0, s_(70, .8), 0]); v["armR"]["rotation"][2] = f"12+{s_(44, 1.8)}"
    for c in range(3):
        for l in range(3): v[f"capa{c}{l}"] = R([f"{6 + l * 3}+{MV}*{26 - l * 6}+{s_(120, 4 + l * 3, -c * 50 - l * 55)}", 0, f"{(c - 1) * -3}+{s_(83, 2 + l, c * 40)}"])
    nasce = {"root": R("0 0 0 0|2 0 0 0", "0 0 -50 0|.5 0 -44 0|1.1 0 -7.5 0|1.5 0 -7.5 0|1.85 0 .6 0|2 0 0 0"), "legL": R("0 -88 0 0|1.5 -88 0 0|2 0 0 0"), "canelaL": R("0 84 0 0|1.5 84 0 0|2 0 0 0"), "legR": R("0 4 0 0|1.5 4 0 0|2 0 0 0"), "canelaR": R("0 88 0 0|1.5 88 0 0|2 0 0 0"), "torso": R("0 34 0 0|1.3 30 0 0|1.6 -12 0 0|2 0 0 0"), "head": R("0 34 0 0|1.3 36 0 0|1.6 -22 0 0|2 0 0 0"), "armR": R("0 -64 -24 0|1.4 -64 -24 0|1.7 -130 0 30|2 0 0 0"), "maoR": R("0 84 0 0|1.4 84 0 0|1.7 -40 0 0|2 0 0 0"), "anel": R("0 0 0 -260|1 0 0 -200|2 0 0 0", None, "0 0 0 0|1.1 0 0 0|1.6 1.35 1.35 1.35|2 1 1 1")}
    some = {"root": R("0 0 0 0|1.2 0 70 0", "0 0 0 0|.3 0 -6 0|1.2 0 -52 0"), "torso": R("0 0 0 0|.4 36 0 0|1.2 40 0 0"), "head": R("0 0 0 0|.4 30 0 0|1.2 34 0 0"), "legL": R("0 0 0 0|.35 -80 0 0|1.2 -80 0 0"), "canelaL": R("0 0 0 0|.35 80 0 0|1.2 80 0 0"), "anel": R("0 0 0 0|1.2 0 0 420", None, "0 1 1 1|.3 1.3 1.3 1.3|1 0 0 0")}
    a = {"root": R(None, "0 0 0 0|.14 0 0 3|.26 0 -1 -9|.5 0 0 0"), "torso": R("0 0 0 0|.14 -8 -38 0|.26 16 44 -8|.5 0 0 0"), "armR": R("0 0 0 0|.14 -150 -30 40|.26 -34 46 -20|.36 -20 54 -30|.5 0 0 0"), "foreR": R("0 0 0 0|.14 -46 0 0|.26 6 0 0|.5 0 0 0"), "maoR": R("0 0 0 0|.14 -90 0 0|.26 -52 0 0|.5 0 0 0"), "legL": R("0 0 0 0|.14 14 0 0|.26 -34 0 0|.5 0 0 0"), "anel": R("0 0 0 0|.26 0 0 120|.5 0 0 360")}
    b = {"root": R("0 0 0 0|.2 0 -140 0|.34 0 -330 0|.55 0 -360 0", "0 0 0 0|.18 0 5 0|.34 0 0 -6|.55 0 0 0"), "torso": R("0 0 0 0|.16 -14 0 10|.34 14 0 -6|.55 0 0 0"), "armR": R("0 0 0 0|.16 -84 -60 0|.34 -78 30 0|.55 0 0 0"), "maoR": R("0 0 0 0|.16 -60 0 0|.34 -60 0 0|.55 0 0 0"), "armL": R("0 0 0 0|.2 -40 0 -60|.55 0 0 0")}
    r = {"torso": R("0 0 0 0|.4 18 0 0|.65 -16 0 0|1.3 -14 0 0|1.7 0 0 0"), "head": R("0 0 0 0|.4 20 0 0|.65 -20 0 0|1.3 -18 0 0|1.7 0 0 0"), "armR": R("0 0 0 0|.4 -40 0 0|.65 -176 0 8|1.3 -176 0 8|1.7 0 0 0"), "maoR": R("0 0 0 0|.4 0 0 0|.65 24 0 0|1.3 24 0 0|1.7 0 0 0"), "armL": R("0 0 0 0|.65 14 0 -52|1.3 14 0 -52|1.7 0 0 0"), "anel": R("0 0 0 0|1.7 0 0 720", None, "0 1 1 1|.5 .8 .8 .8|.7 1.5 1.5 1.5|1.3 1.4 1.4 1.4|1.7 1 1 1")}
    return pacote("vesper", v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
def anim_quelix():
    v = {"root": R(None, [0, f"{s_(95, .7)}+math.abs(math.cos({D}*60))*{MV}", 0]), "torso": R([f"{s_(95, 3)}+{MV}*14", 0, s_(61, 2)]), "head": R(["q.target_x_rotation", "q.target_y_rotation", f"{s_(80, 5)}+(math.sin({T}*170)>0.94?22:0)"])}
    for i in range(3): v[f"abd{i}"] = R([f"{s_(150, 4 + i * 2, -i * 50)}", s_(74, 3 + i, i * 40), 0])
    for k, n in LADO:
        v["arm" + n] = R([f"{s_(88, 5, 90 * (k > 0))}-(q.has_target?14:0)", 0, s_(66, 3)]); v["fore" + n] = R([s_(88, 6, 40), 0, 0]); v["foice" + n] = R([s_(88, 8, 80 * k), 0, 0]); v["antena" + n] = R([s_(140, 8, 70 * k), 0, s_(97, 6)])
        for j in range(2): v[f"wing{j}{n}"] = R([0, f"{k}*(-24+math.sin({T}*{1100}+{j * 90})*{26}*({MV}>0.15?1:0.16))", f"{k}*({s_(70, 4, j * 60)})"])
    for i in range(4): f = (0, 180, 180, 0)[i]; k = -1 if i % 2 == 0 else 1; v[f"pata{i}"] = R([0, f"math.cos({D}*90+{f})*{MV}*24", f"{k}*math.max(0,math.sin({D}*90+{f}))*{MV}*24"]); v[f"tarso{i}"] = R([0, 0, f"{-k}*math.max(0,math.sin({D}*90+{f}))*{MV}*20"])
    nasce = {"root": R("0 -70 200 0|.8 -50 120 0|1.35 12 0 0|2 0 0 0", "0 0 -46 0|.6 0 -36 0|1.25 0 9 0|1.6 0 -1.4 0|2 0 0 0"), "armR": R("0 -60 0 0|.9 -96 0 20|1.3 60 0 -50|1.7 50 0 -44|2 0 0 0"), "armL": R("0 -60 0 0|.9 -96 0 -20|1.3 60 0 50|1.7 50 0 44|2 0 0 0"), "foiceR": R("0 -110 0 0|1 -110 0 0|1.35 40 0 0|2 0 0 0"), "foiceL": R("0 -110 0 0|1 -110 0 0|1.35 40 0 0|2 0 0 0"), "head": R("0 40 0 0|1.2 40 0 0|1.4 -30 0 24|1.65 -24 0 -24|2 0 0 0"), **{f"wing{j}{n}": R(f"0 0 {k * 60} 0|1.1 0 {k * 60} 0|1.35 0 {-k * 30} 0|2 0 0 0", None, "0 0 0 0|1.05 0 0 0|1.4 1.2 1.2 1.2|2 1 1 1") for k, n in LADO for j in range(2)}}
    some = {"root": R("0 0 0 0|1.2 -60 -260 0", "0 0 0 0|.25 0 4 0|1.2 0 -46 0"), "armR": R("0 0 0 0|1.2 -90 0 0"), "armL": R("0 0 0 0|1.2 -90 0 0")}
    def corte(n, k, t0=.14, t1=.24, fim=.5): return {"arm" + n: R(f"0 0 0 0|{t0} 62 0 {-k * 40}|{t1} -66 {k * 30} {k * 24}|{fim} 0 0 0"), "fore" + n: R(f"0 0 0 0|{t0} -20 0 0|{t1} 70 0 0|{fim} 0 0 0"), "foice" + n: R(f"0 0 0 0|{t0} 60 0 0|{t1} -60 0 0|{fim} 0 0 0")}
    a = {"root": R(None, "0 0 0 0|.12 0 2 4|.24 0 0 -12|.5 0 0 0"), "torso": R("0 0 0 0|.14 -18 20 0|.24 26 -24 0|.5 0 0 0"), **corte("R", -1)}
    b = {"root": R("0 0 0 0|.16 -18 0 0|.3 20 0 0|.55 0 0 0", "0 0 0 0|.16 0 8 2|.3 0 -1 -12|.55 0 0 0"), "torso": R("0 0 0 0|.16 -26 0 0|.3 30 0 0|.55 0 0 0"), **corte("R", -1, .16, .3, .55), **corte("L", 1, .18, .32, .55)}
    r = {"root": R("0 0 0 0|.6 -24 0 0|1.3 -20 0 0|1.7 0 0 0", "0 0 0 0|.6 0 5 0|1.3 0 5 0|1.7 0 0 0"), "head": R("0 0 0 0|.5 -24 0 0|.7 -24 0 18|.9 -24 0 -18|1.1 -24 0 18|1.3 -24 0 -10|1.7 0 0 0"), **{"arm" + n: R(f"0 0 0 0|.5 40 0 {-k * -66}|1.3 36 0 {-k * -60}|1.7 0 0 0") for k, n in LADO}, **{f"wing{j}{n}": R(f"0 0 0 0|.5 0 {-k * 36} {k * 26}|1.3 0 {-k * 30} {k * 24}|1.7 0 0 0", None, "0 1 1 1|.5 1.3 1.3 1.3|1.3 1.25 1.25 1.25|1.7 1 1 1") for k, n in LADO for j in range(2)}}
    return pacote("quelix", v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
def anim_bastiao():
    v = anda(15, 26, 30, 16, 2.6); v["root"]["rotation"] = [0, 0, f"math.cos({D}*15)*{MV}*4"]
    for k, n in LADO: v["arm" + n]["rotation"][2] = f"{-k * 5}+{s_(34, 1.2)}"
    nasce = {"root": R("0 0 0 0|1.3 0 0 0|1.5 3 0 2|1.7 -2 0 -1|2 0 0 0", "0 0 -72 0|.5 0 -56 0|.7 0 -56 0|1.15 0 -24 0|1.5 0 3 0|1.66 0 -2 0|2 0 0 0"), "armR": R("0 -176 0 0|.5 -176 0 0|.7 -120 0 30|1.2 -40 0 30|1.5 -30 0 40|2 0 0 0"), "armL": R("0 -176 0 0|.5 -176 0 0|.7 -120 0 -30|1.2 -40 0 -30|1.5 -30 0 -40|2 0 0 0"), "foreR": R("0 0 0 0|.7 -60 0 0|1.2 -10 0 0|2 0 0 0"), "foreL": R("0 0 0 0|.7 -60 0 0|1.2 -10 0 0|2 0 0 0"), "torso": R("0 20 0 0|1.1 26 0 0|1.5 -14 0 0|2 0 0 0"), "head": R("0 30 0 0|1.2 30 0 0|1.6 -14 0 0|2 0 0 0")}
    some = {"root": R("0 0 0 0|1.2 0 0 0", "0 0 0 0|.25 0 1 0|1.2 0 -72 0"), "armR": R("0 0 0 0|1.2 -170 0 0"), "armL": R("0 0 0 0|1.2 -170 0 0"), "torso": R("0 0 0 0|.5 20 0 0|1.2 24 0 0")}
    a = {"torso": R("0 0 0 0|.18 0 -34 0|.28 12 38 0|.5 0 0 0"), "armR": R("0 0 0 0|.18 44 0 30|.28 -92 20 0|.38 -86 20 0|.5 0 0 0"), "foreR": R("0 0 0 0|.18 -70 0 0|.28 0 0 0|.5 0 0 0"), "root": R(None, "0 0 0 0|.18 0 0 3|.28 0 -1 -8|.5 0 0 0")}
    b = {"root": R(None, "0 0 0 0|.2 0 7 0|.34 0 -3 -4|.55 0 0 0"), "torso": R("0 0 0 0|.2 -26 0 0|.34 34 0 0|.55 0 0 0"), "armR": R("0 0 0 0|.2 -186 0 -12|.34 -46 0 -14|.55 0 0 0"), "armL": R("0 0 0 0|.2 -186 0 12|.34 -46 0 14|.55 0 0 0")}
    r = {"torso": R("0 0 0 0|.3 10 0 0|.5 -20 0 0|1.3 -16 0 0|1.7 0 0 0"), "armR": R("0 0 0 0|.3 -60 40 0|.45 -60 62 0|.6 -60 30 0|.75 -60 62 0|.9 -60 30 0|1.05 -60 62 0|1.7 0 0 0"), "armL": R("0 0 0 0|.3 -60 -62 0|.45 -60 -30 0|.6 -60 -62 0|.75 -60 -30 0|.9 -60 -62 0|1.05 -60 -30 0|1.7 0 0 0"), "foreR": R("0 0 0 0|.3 -70 0 0|1.05 -70 0 0|1.7 0 0 0"), "foreL": R("0 0 0 0|.3 -70 0 0|1.05 -70 0 0|1.7 0 0 0"), "head": R("0 0 0 0|.5 -26 0 0|1.3 -22 0 0|1.7 0 0 0")}
    return pacote("bastiao", v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
def anim_ominar():
    v = {"root": R([f"{MV}*12", 0, s_(47, 2.5)], [0, f"5+{s_(74, 2.2)}", 0]), "torso": R([s_(74, 3, 40), s_(39, 5), 0]), "head": R(["q.target_x_rotation", "q.target_y_rotation", s_(52, 3)]), "astro": R([s_(41, 8), s_(33, 10), f"{T}*22"]), "astrob": R([f"{T}*37", f"{T}*51", f"-{T}*64"]), "orbita": R([s_(50, 7), f"{T}*46", 0], [0, s_(80, 1.5), 0]), "foco": R([f"{T}*120", f"{T}*90", 0], [0, s_(110, 1), 0], [f"0.75+{s_(210, .18)}+(q.has_target?0.7:0)"] * 3)}
    for i in range(4): k = -1 if i % 2 == 0 else 1; v[f"mao{i}"] = R([f"-20+{s_(72, 12, i * 80)}", f"{s_(55, 14, i * 60)}", f"{-k * 14}+{s_(66, 10, i * 45)}"], [s_(63, 1.6, i * 70), s_(91, 2.6, i * 90), s_(57, 1.8, i * 50)])
    for i in range(8): v[f"saia{i}"] = R([f"-7+{s_(105, 4, i * 45)}+{MV}*{14 if i in (3, 4, 5) else -8}", 0, 0]); v[f"barra{i}"] = R([f"-4+{s_(105, 9, i * 45 - 70)}", 0, 0])
    for i in range(3): v[f"tomo{i}"] = R([s_(88, 10, i * 90), s_(60, 16, i * 40), 0])
    nasce = {"root": R("0 0 720 0|1.3 0 120 0|2 0 0 0", "0 0 -56 0|.5 0 -46 0|1.4 0 8 0|2 0 0 0", "0 .3 1.4 .3|.8 .6 1.2 .6|1.5 1.06 1 1.06|2 1 1 1"), "head": R("0 60 0 0|1.1 60 0 0|1.5 -18 0 0|2 0 0 0"), **{f"mao{i}": R(None, f"0 {12 if i % 2 == 0 else -12} 0 4|1.1 {12 if i % 2 == 0 else -12} 0 4|1.5 {-5 if i % 2 == 0 else 5} 4 0|2 0 0 0", "0 0 0 0|.9 0 0 0|1.4 1.4 1.4 1.4|2 1 1 1") for i in range(4)}, **{n: R(None, None, "0 0 0 0|1.1 0 0 0|1.6 1.3 1.3 1.3|2 1 1 1") for n in ("astro", "astrob", "orbita", "foco")}}
    some = {"root": R("0 0 0 0|1.2 0 -720 0", "0 0 0 0|.3 0 5 0|1.2 0 -56 0", "0 1 1 1|1.2 .2 1.5 .2"), "astro": R(None, None, "0 1 1 1|.3 1.4 1.4 1.4|.9 0 0 0"), "orbita": R(None, None, "0 1 1 1|.8 0 0 0")}
    a = {"torso": R("0 0 0 0|.16 -12 0 0|.26 14 0 0|.5 0 0 0"), "mao0": R("0 0 0 0|.16 -60 0 0|.26 20 0 0|.5 0 0 0", "0 0 0 0|.16 8 6 2|.26 9 2 -10|.5 0 0 0"), "mao1": R("0 0 0 0|.16 -60 0 0|.26 20 0 0|.5 0 0 0", "0 0 0 0|.16 -8 6 2|.26 -9 2 -10|.5 0 0 0"), "foco": R(None, "0 0 0 0|.16 0 3 4|.26 0 0 -14|.5 0 0 0", "0 1 1 1|.16 2.4 2.4 2.4|.28 .1 .1 .1|.5 1 1 1"), "astro": R("0 0 0 0|.5 0 0 180")}
    b = {"root": R("0 0 0 0|.2 -14 0 0|.32 10 0 0|.55 0 0 0", "0 0 0 0|.2 0 4 0|.55 0 0 0"), **{f"mao{i}": R(None, f"0 0 0 0|.2 {(-6, 6, -6, 6)[i]} {(10, 10, 14, 14)[i]} 0|.32 {(6, -6, 6, -6)[i]} {(4, 4, 10, 10)[i]} -8|.55 0 0 0") for i in range(4)}, "foco": R(None, "0 0 0 0|.2 0 12 6|.32 0 4 -10|.55 0 0 0", "0 1 1 1|.2 3 3 3|.34 .1 .1 .1|.55 1 1 1")}
    r = {"root": R(None, "0 0 0 0|.5 0 9 0|1.3 0 9 0|1.7 0 0 0"), "head": R("0 0 0 0|.5 -24 0 0|1.3 -20 0 0|1.7 0 0 0"), **{f"mao{i}": R(None, f"0 0 0 0|.5 {(-8, 8, -8, 8)[i]} {(9, 9, -3, -3)[i]} 0|1.3 {(-8, 8, -8, 8)[i]} {(9, 9, -3, -3)[i]} 0|1.7 0 0 0", "0 1 1 1|.5 1.5 1.5 1.5|1.3 1.5 1.5 1.5|1.7 1 1 1") for i in range(4)}, "astro": R("0 0 0 0|1.7 0 0 540", None, "0 1 1 1|.5 1.6 1.6 1.6|1.3 1.5 1.5 1.5|1.7 1 1 1"), "orbita": R("0 0 0 0|1.7 0 720 0", None, "0 1 1 1|.5 1.4 1.4 1.4|1.7 1 1 1")}
    return pacote("ominar", v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
def anim_vharun(nome="vharun"):
    AR = "(q.is_on_ground?0:1)"; F = f"({AR}*math.sin({T}*200))"; v = {"root": R([f"{AR}*{MV}*10", 0, 0], [0, f"{AR}*(-math.sin({T}*200-60)*2.4+2)+(1-{AR})*math.abs(math.cos({D}*26))*{MV}*1.4", 0]), "corpo": R([f"{s_(48, 1.4)}-{F}*2.4", 0, f"{s_(39, 1.2)}"]), "head": R([f"q.target_x_rotation*0.5+{s_(61, 3)}", "q.target_y_rotation*0.5", s_(44, 3)]), "boca": R([f"6+{s_(61, 5)}+(q.has_target?10:0)", 0, 0])}
    for i in range(4): v[f"neck{i}"] = R([f"{s_(61, 2.4, -i * 40)}+{AR}*{9 if i == 0 else 1}", f"q.target_y_rotation*0.12+{s_(37, 3, -i * 35)}", 0])
    for i in range(6): v[f"tail{i}"] = R([f"{s_(70, 3, -i * 42)}+{F}*2", f"{s_(52, 7, -i * 46)}", 0])
    for k, n in LADO:
        v[f"wing0{n}"] = R([0, f"{-k}*(1-{AR})*58", f"{-k}*({AR}*(8+math.sin({T}*200)*36)+(1-{AR})*(46+{s_(48, 3)}))"]); v[f"wingtip0{n}"] = R([0, f"{-k}*(1-{AR})*96", f"{-k}*({AR}*(math.sin({T}*200-70)*34-6)-(1-{AR})*18)"]); v[f"wing1{n}"] = R([0, f"{-k}*(1-{AR})*52", f"{-k}*({AR}*(4+math.sin({T}*200-95)*32)+(1-{AR})*24)"]); v[f"wingtip1{n}"] = R([0, f"{-k}*(1-{AR})*80", f"{-k}*{AR}*math.sin({T}*200-160)*28"])
        for j in range(2): f = 0 if (k < 0) ^ bool(j) else 180; v[f"pata{j}{n}"] = R([f"(1-{AR})*math.cos({D}*26+{f})*{MV}*34+{AR}*{40 if j else 28}", 0, 0]); v[f"tarso{j}{n}"] = R([f"(1-{AR})*math.max(0,math.sin({D}*26+{f}))*{MV}*40+{AR}*34", 0, 0])
    asas = lambda t: {f"{w}{j}{n}": R("|".join(f"{a} 0 {-k * b} {-k * c}" for a, b, c in t)) for k, n in LADO for j in range(2) for w in ("wing",)}
    nasce = {"root": R("0 -80 0 0|.8 -62 0 0|1.3 -16 0 0|2 0 0 0", "0 0 -70 10|.5 0 -54 8|1.2 0 12 0|1.6 0 2 0|2 0 0 0"), **asas([(0, 70, 30), (.9, 70, 30), (1.25, -10, 62), (1.5, 0, -30), (1.75, 0, 20), (2, 0, 0)]), "neck0": R("0 -20 0 0|1.1 -30 0 0|1.45 20 0 0|2 0 0 0"), "head": R("0 20 0 0|1.1 30 0 0|1.45 -30 0 0|2 0 0 0"), "boca": R("0 0 0 0|1.2 0 0 0|1.45 42 0 0|1.8 36 0 0|2 0 0 0")}
    some = {"root": R("0 0 0 0|.3 -12 0 0|1.2 76 0 0", "0 0 0 0|.3 0 8 0|1.2 0 -76 -14"), **asas([(0, 0, 0), (.3, 0, 40), (1.2, 80, 0)])}
    a = {"neck0": R("0 0 0 0|.14 -34 0 0|.26 26 0 0|.5 0 0 0"), "head": R("0 0 0 0|.14 -20 0 0|.26 10 0 0|.5 0 0 0"), "boca": R("0 0 0 0|.14 44 0 0|.28 -6 0 0|.5 0 0 0"), "root": R(None, "0 0 0 0|.14 0 1 4|.26 0 0 -10|.5 0 0 0")}
    b = {"root": R("0 0 0 0|.2 -30 0 0|.34 12 0 0|.55 0 0 0", "0 0 0 0|.2 0 7 2|.34 0 -1 -6|.55 0 0 0"), "pata0R": R("0 0 0 0|.2 -70 0 0|.34 20 0 0|.55 0 0 0"), "pata0L": R("0 0 0 0|.2 -50 0 0|.34 20 0 0|.55 0 0 0"), **asas([(0, 0, 0), (.2, 0, 40), (.34, 0, -30), (.55, 0, 0)])}
    r = {"root": R("0 0 0 0|.5 -18 0 0|1.3 -16 0 0|1.7 0 0 0", "0 0 0 0|.5 0 3 0|1.3 0 3 0|1.7 0 0 0"), "neck0": R("0 0 0 0|.35 -20 0 0|.6 -6 0 0|1.3 -4 0 0|1.7 0 0 0"), "head": R("0 0 0 0|.35 24 0 0|.6 -26 0 0|.8 -24 0 8|1 -26 0 -8|1.3 -22 0 0|1.7 0 0 0"), "boca": R("0 0 0 0|.5 46 0 0|1.3 42 0 0|1.7 0 0 0"), **asas([(0, 0, 0), (.5, -20, 44), (1.3, -16, 40), (1.7, 0, 0)])}
    return pacote(nome, v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
def anim_soldado():
    v = anda(38, 40, 48, 24, 1.3); v["maoR"] = R([f"(q.has_target?6:-70)+{MV}*12+{s_(58, 2)}", 0, 0]); v["capa0"] = R([f"{s_(110, 3)}+{MV}*28", 0, s_(70, 2)]); v["capa1"] = R([f"{s_(110, 7, -60)}+{MV}*12", 0, s_(70, 3, -40)]); v["armL"]["rotation"][0] += "-(q.has_target?38:0)"
    nasce = {"root": R("0 0 200 0|.8 0 150 0|1.4 0 -10 0|2 0 0 0", "0 0 -42 0|.5 0 -35 0|1.3 0 1.6 0|1.65 0 -.8 0|2 0 0 0"), "armR": R("0 -176 0 0|.9 -170 0 0|1.4 -50 0 20|2 0 0 0"), "armL": R("0 -60 0 -10|1.3 -60 0 -30|2 0 0 0"), "head": R("0 50 0 0|1.1 50 0 0|1.5 -24 0 0|2 0 0 0"), "torso": R("0 24 0 0|1.1 26 0 0|1.5 -10 0 0|2 0 0 0")}
    some = {"root": R("0 0 0 0|1.2 0 260 0", "0 0 0 0|.25 0 2 0|1.2 0 -42 0"), "armR": R("0 0 0 0|1.2 -176 0 0"), "head": R("0 0 0 0|.5 30 0 0|1.2 30 0 0")}
    a = {"root": R(None, "0 0 0 0|.14 0 0 3|.24 0 0 -8|.5 0 0 0"), "torso": R("0 0 0 0|.14 0 -32 0|.24 10 30 0|.5 0 0 0"), "armR": R("0 0 0 0|.14 30 0 0|.24 -84 0 0|.34 -80 0 0|.5 0 0 0"), "foreR": R("0 0 0 0|.14 -70 0 0|.24 0 0 0|.5 0 0 0"), "maoR": R("0 0 0 0|.14 -30 0 0|.24 4 0 0|.5 0 0 0")}
    b = {"root": R("0 0 0 0|.3 0 -300 0|.55 0 -360 0", "0 0 0 0|.16 0 3 0|.55 0 0 0"), "armR": R("0 0 0 0|.14 -80 -50 0|.34 -80 30 0|.55 0 0 0"), "maoR": R("0 0 0 0|.14 -60 0 0|.34 -60 0 0|.55 0 0 0")}
    r = {"armR": R("0 0 0 0|.4 -20 0 0|.6 -176 0 10|1.3 -176 0 10|1.7 0 0 0"), "maoR": R("0 0 0 0|.6 160 0 0|1.3 160 0 0|1.7 0 0 0"), "head": R("0 0 0 0|.6 -26 0 0|1.3 -22 0 0|1.7 0 0 0"), "torso": R("0 0 0 0|.4 12 0 0|.6 -12 0 0|1.3 -10 0 0|1.7 0 0 0")}
    return pacote("soldado", v, nasce=nasce, some=some, golpe_a=a, golpe_b=b, ruge=r)
GENERAIS = {"vesper": (vesper, anim_vesper), "quelix": (quelix, anim_quelix), "bastiao": (bastiao, anim_bastiao), "ominar": (ominar, anim_ominar), "vharun": (vharun, anim_vharun), "soldado": (soldado, anim_soldado), "ender_dragon": (lambda: vharun("ender_dragon", Tinta(luz=(220, 70, 255), miolo=(255, 224, 255), baixo=(6, 4, 10), alto=(30, 20, 46), borda=(120, 44, 150))), lambda: anim_vharun("ender_dragon"))}
