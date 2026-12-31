"""Armas sagradas na mão: Gideon, Herritt, Courechouse, Cabo do Dragão, Luz da Deusa, Rhitta e a taça da Fonte da Juventude.
Tudo é modelado em pé (y para cima) com o punho na origem; P() leva para o lugar da mão."""
from malha import *
from modelos_king import corpo
from modelos_cabecas import cabo_dragao, anel, MOVE, V
from modelos_merlin import trama
O = V(-6, 13, 0)
def nova(ident, a, caixa=(5, 6, 1)):
    a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, caixa); corpo(m); m.osso("rightArm", (-5, 22, 0), "body"); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); return m
P = lambda x, y, z=0: list(O + V(x, y, z))
def fundo(**x): a = Atlas(256); a.poe("ouro", metal(48, 64, (242, 194, 84), 3)); a.poe("couro", pano(40, 48, (112, 66, 40), 7)); [a.poe(k, v) for k, v in x.items()]; return a
def gideon():
    a = fundo(ferro=metal(64, 96, (128, 120, 124), 5), pedra=osso_tex(64, 64, (150, 118, 92), 6), fili=filigrana(48, 128, (250, 206, 110), (96, 52, 34), 8), luz=brilho(32, 32, (255, 140, 30), (255, 240, 180))); m = nova("gideon", a, (7, 8, 1.5)); q = "pose"
    m.tubo(q, [P(0, y) for y in (-9, 0, 12, 24)], [.95, 1, 1.05, 1.15], "couro", 8, (4, 1)); [m.tubo(q, [P(0, y), P(0, y + 1.6)], [1.4, 1.4], "ouro", 8) for y in (-10, -4, 5, 14, 22)]; m.esfera(q, 1.8, "ouro", tuple(P(0, -11)), 10, 7)
    # cabeça: cilindro deitado em x com aros, faces com runa e cravos
    c = P(0, 29); m.torno(q, [(5.6, -8.5), (6.3, -7.6), (6.3, 7.6), (5.6, 8.5)], "ferro", tuple(c), "x", 14, (2, 1), facetas=True)
    for s in (1, -1): m.torno(q, [(6.7, s * 5.2), (7.1, s * 5.8), (7.1, s * 8.4), (6.4, s * 9.2), (4, s * 9.5), (.05, s * 9.5)], "fili", tuple(c), "x", 14, (3, 1)); m.torno(q, [(3.4, s * 9.4), (3.2, s * 10.4), (.05, s * 11)], "luz", tuple(c), "x", 10)
    m.torno(q, [(6.5, -2), (7.3, -1.2), (7.3, 1.2), (6.5, 2)], "ouro", tuple(c), "x", 14, (3, 1)); [m.cristal(q, V(*c) + V(x, 6 * cos(t), 6 * sen(t)), V(*c) + V(x, 9 * cos(t), 9 * sen(t)), 1, "ouro", 4, .3) for x in (-7, 7) for t in np.linspace(0, 2 * PI, 7)[:-1]]; m.esfera(q, 2, "luz", tuple(P(0, 36.6)), 10, 7); m.torno(q, [(2.6, 35), (2.8, 36), (1.6, 37.2)], "ouro", tuple(P(0, 0)), "y", 10); return m.salva()
def herritt():
    a = fundo(rosa=brilho(48, 48, (255, 60, 170), (255, 232, 246)), branco=metal(48, 64, (232, 224, 240), 6), gema=gema(32, 32, (255, 60, 170))); m = nova("herritt", a, (5, 5, 1)); q = "pose"
    for dz, k in ((-1.3, 1), (1.3, .86)):   # dois arcos paralelos
        for s in (1, -1): T = np.linspace(0, 1, 13); m.tubo(q, [P(-1 - 7 * sen(t * 1.7) * k + 9 * t ** 3 * k, s * (1.2 + 17 * t * k), dz) for t in T], [.95 * (1 - t) + .22 for t in T], "branco", 7, (2, 1)); m.tubo(q, [P(-1.9 - 7 * sen(t * 1.7) * k + 9 * t ** 3 * k, s * (1.2 + 16 * t * k), dz) for t in T], [.36 * (1 - t) + .08 for t in T], "rosa", 5); m.cristal(q, P(1.2 * k, s * 18 * k, dz), P(4.4 * k, s * 21 * k, dz), .7, "rosa", 5, .4)
        m.tubo(q, [P(1.3 * k, 18 * k, dz), P(.4, 0, dz), P(1.3 * k, -18 * k, dz)], .1, "rosa", 4)
    m.tubo(q, [P(-.4, -3), P(-.8, 0), P(-.4, 3)], [1, 1.1, 1], "couro", 8); [m.tubo(q, [P(-.5, y - .5), P(-.5, y + .5)], [1.7, 1.7], "ouro", 8) for y in (-3.4, 3.4)]; m.osso("flutua", tuple(P(-3.6, 0)), q); m.cristal("flutua", P(-3.6, -2.4), P(-3.6, 2.4), 1.1, "gema", 6, .5); anel(m, "flutua", P(-3.6, 0), 2.2, .16, "ouro", "y", 18); MOVE.setdefault(m.id, []).append(("flutua", "gira", 120)); return m.salva()
def courechouse():
    a = fundo(verm=metal(48, 96, (196, 34, 44), 5), aco=metal(48, 64, (206, 212, 222), 6), luz=brilho(32, 32, (255, 50, 60), (255, 220, 200))); m = nova("courechouse", a, (6, 7, 1)); pai = "pose"; pt = V(0, -5, 0); g = 0
    for j in range(4):   # quatro seções ligadas por corrente
        n = f"secao{j}"; m.osso(n, tuple(O + pt), pai); d = V(sen(g), cos(g), 0); L = 9.5; A, B = O + pt, O + pt + d * L; m.tubo(n, [A, A + d * .8, B - d * .8, B], [.75, 1.05, 1.05, .75], "verm", 8, (4, 1)); [m.tubo(n, [A + d * y, A + d * (y + 1.1)], [1.35, 1.35], "ouro", 8) for y in (.4, 4.2, 8)]
        if j == 3: m.cristal(n, B, B + d * 4.6, 1.15, "aco", 5, .35)
        if j == 0: m.esfera(n, 1.2, "ouro", tuple(A), 8, 6)
        if j < 3: [anel(m, n, tuple(B + d * (.5 + k * .75)), .55, .16, "aco", "z" if k % 2 else "x", 10) for k in range(3)]; MOVE.setdefault(m.id, []).append((n, 3, j)) if j else None
        pt = pt + d * (L + 2.2); g += .42 if j < 2 else .5; pai = n
    return m.salva()
def cabo():
    a = fundo(verde=osso_tex(48, 48, (52, 118, 70), 4), olho=brilho(16, 16, (255, 60, 40), (255, 230, 160)), osso=osso_tex(32, 32, (226, 216, 190), 8), aco=metal(64, 96, (92, 96, 112), 9), fio=brilho(32, 48, (150, 70, 240), (244, 216, 255)), runa=filigrana(48, 128, (190, 110, 255), (34, 26, 52), 10)); m = nova("cabo_dragao", a, (5, 7, 1)); q = "pose"; f = lambda x, y, z: P(x * 1.25, 2.6 - y * 1.25, z * 1.25); cabo_dragao(m, q, f, 1.35)
    b = O + V(0, 3, 0)   # lâmina larga; o fio brilha
    for (sec, cel) in (([(0, 1.7), (4, 1.95), (18, 1.75), (25, 1.5), (30.5, .03)], "aco"), ([(1, .8), (18, .72), (27, .05)], "runa")):
        for sx in (1, -1):
            for sz in (1, -1): m.grade(q, [[b + V(sx * w * k, y, sz * ((.62 if cel == "aco" else .7) * (1 - k * (1 if cel == "aco" else .25)))) for k in (0, .6, 1)] for y, w in sec], cel, fora=tuple(b + V(0, 14, 0)), facetas=True)
    for sx in (1, -1): m.tubo(q, [b + V(sx * w, y, 0) for y, w in ((1, 1.75), (4, 1.97), (18, 1.77), (25, 1.52), (30.4, .1))], [.05, .2, .2, .16, .04], "fio", 5)
    return m.salva()
def luz_deusa():
    a = fundo(luz=brilho(48, 48, (255, 206, 110), (255, 255, 244)), casca=trama(64, 96, (255, 226, 150), 4), branco=metal(32, 48, (244, 242, 250), 6), pena=rgba(mistura((226, 232, 250), (255, 255, 255), ruido(48, 48, 3) * 1.2), 120)); m = nova("luz_deusa", a, (3, 4, 1)); c = P(0, 6); m.osso("orb", tuple(c), "pose"); m.esfera("orb", 2.7, "luz", tuple(c), 18, 10); m.osso("casca", tuple(c), "pose"); m.esfera("casca", 3.4, "casca", tuple(c), 16, 8, (2, 1)); from modelos_cabecas import pena
    for k in range(3):
        n = f"arco{k}"; m.osso(n + "p", tuple(c), "pose", (k * 60, 0, k * 60 + 20)); m.osso(n, tuple(c), n + "p"); anel(m, n, c, 4.6 + k * .7, .2, "ouro", "y", 32); [m.cristal(n, V(*c) + V(cos(t), 0, sen(t)) * (4.3 + k * .7), V(*c) + V(cos(t), 0, sen(t)) * (6 + k * .7), .4, "luz", 4, .4) for t in (0, 2.094, 4.189)]; MOVE.setdefault(m.id, []).append((n, "gira", 70 + k * 40))
    for s in (1, -1): [pena(m, "pose", V(*c) + V(s * 2.4, -2.2 - i * .6, .3), V(*c) + V(s * (8.4 - i * 1.1), 2.6 - i * 2.4, 1.2), .95, "pena") for i in range(4)]
    m.torno("pose", [(.05, 0), (1.3, .7), (.8, 1.8), (1.9, 3)], "ouro", tuple(P(0, .6)), "y", 10); return m.salva()
def rhitta():
    a = fundo(aco=metal(64, 128, (220, 206, 176), 5), fili=filigrana(64, 160, (255, 220, 120), (150, 50, 24), 8), sol=brilho(48, 48, (255, 120, 10), (255, 246, 170)), rubro=metal(48, 64, (150, 40, 30), 9)); m = nova("rhitta", a, (7, 8, 1.5)); q = "pose"
    m.tubo(q, [P(0, y) for y in (-10, 0, 14, 25)], [.9, .95, 1, 1.15], "rubro", 8, (5, 1)); [m.tubo(q, [P(0, y), P(0, y + 1.3)], [1.4, 1.4], "ouro", 8) for y in (-11, -5, 3, 11, 19)]; m.cristal(q, P(0, -11), P(0, -15), 1.1, "ouro", 5, .4); c = V(*P(0, 27))
    for s, R, ab in ((-1, 15, 1.12), (1, 9.5, .8)):   # meia-lua grande de um lado, menor do outro
        for sz in (1, -1):
            for r0, r1, cel, e0, e1 in ((.3, .74, "fili", 1.15, .95), (.74, 1, "aco", .95, .02)): m.grade(q, [[c + V(s * R * r * cos(t), R * r * sen(t) * (1.12 if r > .8 else 1), sz * e) for r, e in ((r0 + (.25 * abs(t / ab) ** 2 if r0 < .5 else 0), e0), (r1, e1))] for t in np.linspace(-ab, ab, 17)], cel, fora=tuple(c + V(s * R * .5, 0, -sz * 30)), rep=(3, 1))
        m.tubo(q, [c + V(s * R * cos(t), R * 1.12 * sen(t), 0) for t in np.linspace(-ab, ab, 21)], .24, "sol", 5)
    m.esfera(q, 3, "sol", tuple(c), 16, 10); anel(m, q, c, 3.7, .55, "ouro", "z", 24); [m.cristal(q, c + V(cos(t), sen(t), 0) * 3.6, c + V(cos(t), sen(t), 0) * 6.4, .75, "ouro", 4, .3) for t in np.linspace(PI / 2, 5 * PI / 2, 9)[:-1]]; m.cristal(q, c + V(0, 5, 0), c + V(0, 13, 0), 1.3, "aco", 4, .3); return m.salva()
def taca():
    a = fundo(fili=filigrana(64, 160, (255, 224, 130), (120, 74, 20), 8), agua=rgba(mistura((90, 220, 255), (240, 255, 255), ruido(48, 48, 3) * 1.4), LUZ), verde=gema(32, 32, (70, 220, 120))); m = nova("taca", a, (3, 3, 1)); c = tuple(P(0, 0)); q = "pose"; m.torno(q, [(.05, -4.2), (2.6, -4), (2.4, -3.4), (.8, -2.6), (.6, -.6), (1.1, 0), (.7, .8)], "ouro", c, "y", 18); m.torno(q, [(.7, .8), (2.6, 1.9), (3.2, 3.8), (3.3, 6.4)], "fili", c, "y", 20, (3, 1)); m.torno(q, [(3.3, 6.4), (3.6, 6.7), (3.1, 6.9), (3, 5.6)], "ouro", c, "y", 20); m.osso("agua", tuple(P(0, 6.1)), q); m.torno("agua", [(3.05, 6.1), (1.5, 6.25), (.02, 6.35)], "agua", c, "y", 18)
    for s in (1, -1): m.tubo(q, [P(s * 3, 5.4), P(s * 5.2, 5.6), P(s * 5.4, 3), P(s * 2.6, 2)], [.34, .42, .4, .24], "ouro", 6)
    [m.esfera(q, .55, "verde", tuple(P(3.25 * cos(t), 4.2, 3.25 * sen(t))), 8, 6) for t in np.linspace(0, 2 * PI, 7)[:-1]]; return m.salva()
def gera(): return {f.__name__: f() for f in (gideon, herritt, courechouse, cabo, luz_deusa, rhitta, taca)}
if __name__ == "__main__": print(gera())
