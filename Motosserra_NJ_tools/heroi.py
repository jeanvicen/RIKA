"""O Besouro-Serra: quatro formas no mesmo esqueleto do jogador, com cotovelo e joelho."""
from base import *
A = Atlas("heroi", 512, 1024)
def pecas(m, f):
    c, c2, br = ("noite", "noite2", "seiva") if f == 4 else ("casco", "casco2", "ambar"); g = {1: 0, 2: .1, 3: .5, 4: .7}[f]
    # ---- cabeça: elmo de besouro, baixo e largo, com olhos facetados do lado
    m.cubo("head", "junta", (0, 28, 0), (8, 8, 8), inf=.55); m.cubo("head", c, (0, 30.4, .2), (9.6, 5, 9.6)); m.cubo("head", c2, (0, 33.2, .8), (7, 1.4, 7.6)); m.cubo("head", "cobre", (0, 33.4, .4), (1.2, 2, 9))
    m.cubo("head", c, (0, 28.6, -5), (6.4, 2.2, 1.6), (18, 0, 0)); m.cubo("head", "cobre", (0, 25.6, -4.9), (4.6, 2.6, 1.4)); m.cubo("head", "grafite", (0, 24.6, -5.3), (3, 1.4, 1))
    for i in (-1, 0, 1): m.cubo("head", "preto", (i * 1.3, 25.7, -5.7), (.5, 1.9, .3))
    for s in (1, -1):
        m.cubo("head", "preto", (s * 3.9, 28.1, -3.9), (2.9, 2.9, 3)); m.cubo("head", br, (s * 4.15, 28.2, -4.2), (2.7, 2.1, 2.9), (0, 0, s * -14)); m.cubo("head", c, (s * 3.6, 30.1, -4.8), (4, 1, 1.8), (14, 0, s * 16))
        m.cubo("head", c2, (s * 5.2, 27, 1), (1.2, 5, 5)); m.curva("head", "cobre", [(s * 2.2, 33, -3.4), (s * 4.4, 36, -5.4), (s * 5.4, 37.2, -8.2)], .6, .45); m.cubo("head", br, (s * 5.5, 37.3, -8.7), (.9, .9, .9))
        # mandíbula: braço de cobre curvo que segura a motosserra, abre e fecha
        mb = "mand" + ("L" if s > 0 else "R"); p = (s * 4.2, 31.6, -3.2); m.osso(mb, p, "head"); m.curva(mb, c, [p, (s * 7.4, 33.2, -4.6), (s * 8.6, 35.4, -5.8)], 3, 2.5); m.cubo(mb, "cobre", p, (3, 3, 3), (45, 0, 0))
        m.serra("sm" + ("L" if s > 0 else "R"), mb, (s * 8.6, 35.2, -5.8), (42, 0, s * -14), {1: 5, 2: 5, 3: 6, 4: 7}[f], 2, 2 + (f > 2), .8)
    # ---- tronco
    m.cubo("body", "junta", (0, 18, 0), (8, 12, 4), inf=.5); m.cubo("body", c, (0, 21, -1.4), (9.6, 6, 3.8)); m.cubo("body", c2, (0, 20.9, -3.5), (1.4, 5.4, .8)); m.cubo("body", "cobre", (0, 24.2, 0), (8.6, 1.2, 6))
    for i in range(3): m.cubo("body", c2 if i % 2 else c, (0, 16.7 - i * 1.75, -1.5 + i * .1), (7.8 - i * .5, 1.5, 3.2))
    m.cubo("body", "cobre", (0, 12.4, 0), (9, 1.5, 5.2)); m.cubo("body", br, (0, 12.4, -2.7), (2, 1, .5))
    for s in (1, -1):
        m.cubo("body", "cobre", (s * 3, 20.8, -3.4), (2.8, 2.8, .8), (0, 0, 45)); m.cubo("body", br, (s * 3, 20.8, -3.75), (1.5, 1.5, .5), (0, 0, 45)); m.cubo("body", c, (s * 3.6, 11, -1.9), (2.6, 3.6, 1.2), (-8, 0, s * 10)); m.cubo("body", "cobre", (s * 4.6, 17, 1), (.8, 7, .8))
    # motor nas costas, com tambor da corda e escapamentos
    m.cubo("body", "grafite", (0, 18.4, 3.6), (6.4, 7.6, 3.4)); [m.cubo("body", "aco", (0, 15.6 + i * 1.2, 5.2), (5.4, .5, .8)) for i in range(5)]; m.disco("tambor", "body", (0, 20.6, 5.9), 1.5, "cobre", 6, "z", .5)
    for s in (1, -1):
        m.curva("body", "cobre", [(s * 2.6, 15, 4.6), (s * 4.6, 14, 6), (s * 5.2, 16.2, 7.4)], 1.5, 1.3); m.cubo("body", "preto", (s * 5.25, 17, 7.7), (1, .6, 1))
        # élitro (asa dura) e asa fina
        L = "L" if s > 0 else "R"; e = "elitro" + L; p = (s * 1.2, 23.8, 3.6); k = 1 + g * .45; m.osso(e, p, "body")
        m.cubo(e, c, (s * 2.7, 23.8 - 4.2 * k, 6.6), (5, 8.4 * k, 1.2), (4, s * 12, s * 3)); m.cubo(e, c2, (s * 2.5, 23.8 - 10 * k, 6.1), (3.8, 4.4 * k, 1), (-8, s * 12, s * 2)); m.cubo(e, "cobre", (s * .45, 23.8 - 5 * k, 7.1), (.7, 10 * k, .9)); [m.cubo(e, br, (s * 3.3, 21 - i * 2.9 * k, 7.25), (1.2, .7, .5), (0, s * 12, 0)) for i in range(3)]
        if f >= 3:
            a = "asa" + L; m.osso(a, (s * 1.2, 22.6, 5), "body"); wl = 15 if f == 3 else 17
            m.cubo(a, "asa2" if f == 4 else "asa", (s * (1.2 + wl / 2), 20.4, 5.3), (wl, 8, .1), (0, 0, s * 8), (s * 1.2, 22.6, 5)); m.cubo(a, "asa2" if f == 4 else "asa", (s * (1 + wl * .36), 14.6, 5.5), (wl * .7, 6, .1), (0, 0, s * -14), (s * 1.2, 18, 5))
    # ---- braços
    for s in (1, -1):
        L, a = ("L", "leftArm") if s > 0 else ("R", "rightArm"); fo = "fore" + L; x = s * 6
        m.cubo(a, "junta", (x, 20.4, 0), (4, 7.2, 4), inf=.3); m.cubo(a, c, (s * 6.7, 22.8, 0), (6.4 + g, 4 + g, 6.4 + g), (0, 0, s * -10)); m.cubo(a, "cobre", (s * 7, 20.9, 0), (5.6, .8, 6.2), (0, 0, s * -10)); m.cubo(a, c2, (s * 7.4, 25.2 + g, 0), (3.6, 1.4, 4.4), (0, 0, s * -16))
        if f >= 3: m.curva(a, "cobre", [(s * 8, 25, 0), (s * 10.4, 27.4, .6), (s * 11, 30, 1.4)], 1.5, .8)
        m.osso(fo, (x, 17.4, 0), a); m.cubo(fo, "junta", (x, 14.4, 0), (4, 5.2, 4), inf=.3); m.cubo(fo, c, (s * 6.4, 14.9, 0), (4.8 + g, 4.6, 5.2 + g)); m.cubo(fo, "cobre", (x, 17.5, .4), (4.8, 1.3, 4.9)); m.cubo(fo, "grafite", (x, 11.5, 0), (3.9, 2.2, 4.1)); [m.cubo(fo, "aco", (x + i * 1.3, 11, -2.2), (.9, 1.4, .6)) for i in (-1, 0, 1)]
        # a barra sai do antebraço, para baixo e para a frente da mão
        m.serra("sb" + L, fo, (s * 8.9, 16.6, -.4), (180 - 24, 0, 0), {1: 6, 2: 6, 3: 7, 4: 8}[f], 2, 2 + (f > 2), .9)
    # ---- pernas
    for s in (1, -1):
        L, l = ("L", "leftLeg") if s > 0 else ("R", "rightLeg"); sh = "shin" + L; x = s * 1.9 + s * .15
        m.cubo(l, "junta", (x, 9.2, 0), (3.9, 6, 4), inf=.22); m.cubo(l, c, (x + s * .5, 9.6, -.4), (4.2 + g * .5, 4.8, 4.6 + g)); m.cubo(l, c2, (x + s * 1.7, 11, .2), (1.6, 3.4, 4.6), (0, 0, s * 8))
        m.osso(sh, (x, 6, 0), l); m.cubo(sh, "junta", (x, 3.2, 0), (3.9, 6, 4), inf=.2); m.cubo(sh, "cobre", (x, 6.1, -2), (3.4, 2.4, 1.6), (0, 0, 45)); m.cubo(sh, c, (x, 3.6, -.5), (4.4 + g * .5, 4.2, 4.5 + g)); m.cubo(sh, "grafite", (x, .8, -.6), (4.3, 1.6, 5.6)); m.cubo(sh, "cobre", (x, .6, -3.6), (3.4, 1.1, 1.2)); m.cubo(sh, br, (x, 3.8, -3 - g * .5), (.7, 2.6, .4))
        if f >= 2: m.disco("pd" + L, sh, (x + s * 2.95, 2.7, .3), 2.5 + g, "barra", 10, "x", .5); m.curva(sh, "cobre", [(x + s * 2.6, 5.4, 2.6), (x + s * 3, 7.6, 3.4), (x + s * 3.1, 9.6, 3.2)], 1.1, .6)
    if f == 4:   # quatro membros de inseto com serra, saindo das costas
        for s in (1, -1):
            for j, (y, h, zz) in enumerate(((22, 29, -2), (17, 17, -4))):
                q = f"membro{'L' if s > 0 else 'R'}{j}"; p = (s * 3, y, 4.6); m.osso(q, p, "body"); k = (s * 12, h + 2, 5); w = (s * 15.5, h - 1, zz); m.viga(q, "noite2", p, k, 1.9); m.viga(q, "noite", k, w, 1.6); m.cubo(q, "cobre", k, (2.4, 2.4, 2.4), (45, 0, 45)); m.serra("sx" + q[6:], q, w, (78 if j == 0 else 92, 0, s * -10), 5, 2, 2, .7)
HEROI = {}
for f in (1, 2, 3, 4): m = Modelo(f"forma{f}", A, True, (7, 6, 2)); pecas(m, f); HEROI[f] = m
# ---- motor no peito de quem ainda é gente: dá para ver a skin em volta
m = Modelo("motor", A, True); b = "body"
m.cubo(b, "grafite", (0, 18.8, -3.1), (5.4, 5, 2)); m.cubo(b, "casco", (0, 20.3, -3.7), (6.2, 2.6, 1.8)); m.cubo(b, "cobre", (0, 16.2, -3.3), (4.4, .9, 2)); m.disco("tambor", b, (0, 18.2, -4.4), 1.2, "cobre", 6, "z", .5); [m.cubo(b, "ambar", (s * 2.2, 20.4, -4.6), (1, .9, .4)) for s in (1, -1)]
m.cubo(b, "junta", (0, 18.6, 0), (8.6, 1.2, 4.9)); [m.cubo(b, "junta", (s * 3, 21.4, 0), (1.3, 5.6, 4.9)) for s in (1, -1)]; [m.curva(b, "cobre", [(s * 2.4, 16.6, -3.6), (s * 3.9, 15.6, -3.9), (s * 4.4, 17.2, -4)], .9, .7) for s in (1, -1)]
m.osso("corda", (3.1, 18.6, -3.8), b); m.cubo("corda", "elo", (3.6, 17.4, -4), (.3, 2, .3)); m.cubo("corda", "seiva", (3.6, 16.2, -4), (1.9, .8, .9)); HEROI["motor"] = m
# ---- orbe: motor em miniatura dentro de um aro de serra
m = Modelo("orbe", A, True, (3, 3, 1)); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); o = (-6, 15, 0); m.osso("nucleo", o, "pose")
for r in ((0, 0, 0), (45, 0, 0), (0, 45, 0), (0, 0, 45)): m.cubo("nucleo", "ambar", o, (2.7, 2.7, 2.7), r)
m.osso("casca", o, "pose"); [m.cubo("casca", "casco", (o[0] + i, o[1] + j, o[2] + k), (1.7, 1.7, 1.7), (0, 45, 0)) for i in (-1.5, 1.5) for j in (-1.5, 1.5) for k in (-1.5, 1.5)]
m.disco("aro", "pose", o, 3.5, "barra", 12, "x", .35); m.o["aro"]["cubes"] = [c for c in m.o["aro"]["cubes"] if c["size"][1] < 3]; [m.cubo("aro", "barra", (o[0], o[1] + 3.1, o[2]), (.5, .9, 1.9), (i * 30, 0, 0), o) for i in range(12)]; HEROI["orbe"] = m
# ---- braço de serra em primeira pessoa (o orbe muda de modelo quando você está transformado)
m = Modelo("braco1p", A, True, (4, 4, 1)); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem")
m.cubo("pose", "casco", (-6, 11, 0), (5, 7, 5)); m.cubo("pose", "cobre", (-6, 14.4, 0), (5.4, 1, 5.4)); m.cubo("pose", "grafite", (-6, 15.6, 0), (4, 2, 4.2)); m.serra("s1p", "pose", (-6, 15, -1.2), (0, 0, 0), 8, 2, 3, .9); HEROI["braco1p"] = m
if __name__ == "__main__":
    for k, m in HEROI.items(): print(k, m.salva())
    A.salva(); print("atlas y", A.y + A.alt)
