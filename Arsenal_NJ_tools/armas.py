"""As 50 armas: modelo (cubos), estatísticas, projétil, efeitos e receita de som.
Coordenadas: x = lado, y = altura, f = FRENTE (o gerador converte p/ -Z do Bedrock). 16 = 1 bloco."""
import math

class M:
    def __init__(s): s.cubos = []; s.giro = (0, 0); s.pulso = (0, 0, 0); s.boca = (0, 0, 16)
    def c(s, m, x, y, f, w, h, l, rot=None, piv=None, o="r"):
        s.cubos.append(dict(m=m, c=(x, y, f), t=(w, h, l), rot=rot, piv=piv, o=o)); return s
    def tubo(s, m, x, y, f0, f1, r, o="r"):
        k = r * 1.7; f = (f0 + f1) / 2; L = f1 - f0
        s.c(m, x, y, f, k, k, L, o=o); s.c(m, x, y, f, k * .995, k * .995, L * .996, rot=(0, 0, 45), o=o); return s
    def aneis(s, m, x, y, fs, r, e=1.2, o="r"):
        for f in fs: s.tubo(m, x, y, f - e / 2, f + e / 2, r, o)
        return s
    def radial(s, m, n, x, y, r, f, w, h, l, a0=0, o="r"):
        for i in range(n): s.c(m, x, y + r, f, w, h, l, rot=(0, 0, a0 + i * 360 / n), piv=(x, y, f), o=o)
        return s
    def punho(s, m="preto", f=-7, y=-5): return s.c(m, 0, y, f, 2, 5, 2.6, rot=(18, 0, 0))
    def coronha(s, m, f=-15, h=5): return s.c(m, 0, -.6, f, 2.2, h, 7).c("preto", 0, -.8, f - 3.9, 2.6, h + 1, 1)
    def pente(s, m, f=1, h=8, w=2, l=3, inc=-8): return s.c(m, 0, -2 - h / 2, f, w, h, l, rot=(inc, 0, 0))
    def mira(s, m, g, y=4.6, f=-1, l=8): return s.tubo(m, 0, y, f - l / 2, f + l / 2, 1.3).c("b_" + g, 0, y, f + l / 2 + .1, 1.5, 1.5, .4).c(m, 0, y - 1.6, f, 1, 1.6, 3)
    def faixas(s, g, x, y, f, l, h=.6):
        for k in (-1, 1): s.c("b_" + g, k * x, y, f, .4, h, l)
        return s
    def nucleo(s, g, x, y, f, t=4):
        s.pulso = (x, y, f); s.c("b_" + g, x, y, f, t, t, t, o="p"); s.c("b_" + g, x, y, f, t * .96, t * .96, t * .96, rot=(45, 0, 45), o="p"); return s
    def bocaem(s, x, y, f): s.boca = (x, y, f); return s
    def eixo(s, x, y): s.giro = (x, y); return s

def m01(g):  # Minigun
    m = M().eixo(0, 0).c("aco", 0, 0, -7, 6, 6, 9).c("preto", 0, 4, -8, 2, 2, 8).c("perigo", 0, -4, -8, 5, 3, 6).c("ouro", 4.2, -1, -6, 2.6, 4, 5)
    m.radial("aco_claro", 6, 0, 0, 2, 7, 1.3, 1.3, 20, o="g").tubo("preto", 0, 0, 15, 17, 3, "g").tubo("aco", 0, 0, 5, 6.5, 3.1, "g").tubo("aco", 0, 0, -3, -1, 3.2, "g")
    return m.faixas(g, 3.1, 1.6, -7, 7).bocaem(0, 0, 17)
def m02(g):  # Lança-mísseis quádruplo
    m = M().c("militar", 0, 0, -1, 10, 10, 18).c("preto", 0, 0, 8.6, 9, 9, 1).c("aco", 0, -6.5, -3, 4, 3, 6)
    for x in (-2.4, 2.4):
        for y in (-2.4, 2.4): m.tubo("aco", x, y, 8, 10.4, 2).c("vermelho", x, y, 9.8, 1.8, 1.8, 2, rot=(0, 0, 45))
    return m.c("perigo", 0, 5.3, -4, 8, .6, 6).mira("preto", g, 7.4, 0, 6).faixas(g, 5.2, 0, -1, 14).bocaem(0, 0, 11)
def m03(g):  # Metralhadora pesada
    return M().c("aco", 0, 0, -5, 4, 5, 14).tubo("aco_claro", 0, .5, 2, 18, 1).aneis("preto", 0, .5, (5, 7.5, 10, 12.5), 1.8).tubo("preto", 0, .5, 17, 20, 1.6).c("militar", -4, -3, -3, 4, 6, 5).c("ouro", -2.4, 0, -3, 2, 1.4, 4).coronha("preto", -15).punho().c("grade", 0, 3, -5, 3, 1, 10).c("b_" + g, 0, 3.7, 0, .6, .6, 2).bocaem(0, .5, 20)
def m04(g):  # Canhão de plasma
    return M().c("ceramica", 0, 0, -7, 8, 7, 10).nucleo(g, 0, 0, 2, 5).c("ceramica", 0, 4, 3, 5, 1.4, 14).c("ceramica", 0, -4, 3, 5, 1.4, 14).c("ceramica", 4, 0, 3, 1.4, 4, 14).c("ceramica", -4, 0, 3, 1.4, 4, 14).tubo("aco", 0, 0, 9, 13, 3.6).tubo("b_" + g, 0, 0, 12.4, 13.3, 2.4).c("tech", 0, 5, -7, 4, 3, 7).faixas(g, 4.1, 0, -7, 8, 1.2).bocaem(0, 0, 14)
def m05(g):  # Canhão laser
    return M().c("preto", 0, 0, -6, 5, 5, 14).c("c_" + g, 0, 0, -6, 5.3, 3, 10).tubo("aco_claro", 0, 0, 1, 14, 1.3).c("c_" + g, 0, 2.6, 7, 2, 1.6, 16).c("c_" + g, 0, -2.6, 7, 2, 1.6, 16).c("b_" + g, 0, 0, 14.6, 1.8, 1.8, 1.6, rot=(0, 0, 45)).mira("aco", g, 5, -6, 7).coronha("preto", -15, 4).bocaem(0, 0, 16)
def m06(g):  # Bazuca
    return M().tubo("militar", 0, 0, -16, 14, 3).tubo("preto", 0, 0, 13, 16, 3.8).tubo("preto", 0, 0, -19, -15, 4).c("vermelho", 0, 0, 16.5, 2.4, 2.4, 3, rot=(0, 0, 45)).punho("madeira", -2, -5.5).punho("madeira", 5, -5).c("preto", -3.6, 3, 2, 1.4, 4, 4).c("b_" + g, -3.6, 4, 4.2, .8, 1.4, .4).aneis("aco", 0, 0, (-8, 0, 8), 3.4).bocaem(0, 0, 18)
def m07(g):  # Lançador de foguetes (casulo giratório)
    m = M().eixo(0, 0).tubo("aco", 0, 0, -12, -7, 4).c("preto", 0, 6, -6, 3, 3, 8)
    m.tubo("vermelho", 0, 0, -7, 8, 5.4, "g").radial("vazio", 6, 0, 0, 3.4, 8.3, 2.4, 2.4, .8, o="g").radial("laranja", 6, 0, 0, 3.4, 8.6, 1.4, 1.4, 1.6, o="g").tubo("vazio", 0, 0, 8, 8.7, 1.3, "g")
    return m.c("aco", 0, -6.4, -6, 4, 2, 9).faixas(g, 2.1, -6.4, -6, 8).bocaem(0, 0, 10)
def m08(g):  # Metralhadora futurista
    return M().c("ceramica", 0, 0, -5, 4, 5.4, 16).c("preto", 0, -1, 7, 3, 3, 10).c("c_" + g, 0, 2.2, 6, 3.4, 2, 14).tubo("aco_claro", 0, -.4, 11, 17, 1).c("b_" + g, 0, -.4, 17, 1.4, 1.4, .8).pente("azul", -1, 7).coronha("ceramica", -16).punho().c("tech", 0, 4.4, -4, 2, 2, 7).faixas(g, 2.1, 0, -5, 13).bocaem(0, -.4, 17.5)
def m09(g):  # Canhão de energia
    m = M().eixo(0, 0).tubo("azul", 0, 0, -13, -2, 4.4).nucleo(g, 0, 0, 3, 4).radial("aco_claro", 4, 0, 0, 4, 4, 1.6, 1.6, 14, 45).aneis("ouro", 0, 0, (-2, 10.6), 5)
    return m.aneis("c_" + g, 0, 0, (1, 3.6, 6.2), 3.6, 1, "g").tubo("azul", 0, 0, 10.6, 14, 3).c("b_" + g, 0, 0, 14, 3, 3, .5).c("azul", 0, 5.4, -7, 2, 3, 8).bocaem(0, 0, 15)
def m10(g):  # Arma orbital (satélite)
    m = M().eixo(0, 0).c("ouro", 0, 0, -4, 7, 7, 9).c("ceramica", 0, 0, -9.5, 5, 5, 3)
    for k in (-1, 1): m.c("aco", k * 5.5, 0, -4, 4, 1, 1).c("c_azul", k * 13, 0, -4, 11, .6, 8).c("prata", k * 13, 0, -4, 11.4, .4, 1)
    return m.tubo("aco", 0, 0, 0, 10, 2).radial("prata", 4, 0, 0, 4, 8, 5, .6, 4, o="g").nucleo(g, 0, 0, 11, 2.6).c("ceramica", 0, 5, -6, .5, 5, .5).c("b_vermelho", 0, 7.8, -6, 1, 1, 1).bocaem(0, 0, 13)
def m11(g):  # Railgun
    m = M().c("aco", 0, 0, -9, 5, 6, 9).c("tech", 0, 2, 5, 2.4, 1.6, 26).c("tech", 0, -2, 5, 2.4, 1.6, 26).c("b_" + g, 0, 0, 5, .8, 1.4, 24)
    for f in (-2, 3, 8, 13): m.c("preto", 0, 0, f, 4, 6.6, 1.6).c("c_" + g, 0, 0, f, 4.3, 3, 1)
    return m.coronha("preto", -16, 5).punho(f=-9).mira("preto", g, 5.4, -8, 7).bocaem(0, 0, 18)
def m12(g):  # Sniper quântico
    return M().c("carbono", 0, 0, -6, 2.8, 4, 14).tubo("aco", 0, .4, 1, 21, .8).c("preto", 0, .4, 21.5, 2.4, 2, 3.4).c("grade", 0, .4, 21.5, 2.6, 1, 2).tubo("preto", 0, 4.4, -11, 1, 1.5).tubo("aco", 0, 4.4, 1, 3, 2).c("b_" + g, 0, 4.4, 3.1, 2, 2, .3).pente("carbono", -2, 4, 2, 4, 0).coronha("carbono", -16, 4).punho(f=-9).c("aco", -1.8, -3.6, 9, .7, 7, .7, rot=(0, 0, -22)).c("aco", 1.8, -3.6, 9, .7, 7, .7, rot=(0, 0, 22)).faixas(g, 1.5, .8, -6, 11, .5).bocaem(0, .4, 23)
def m13(g):  # Escopeta dupla
    return M().tubo("aco", -1.4, .6, -3, 15, 1.4).tubo("aco", 1.4, .6, -3, 15, 1.4).c("ouro", 0, .6, 14, 5.6, 1, 1).c("madeira", 0, -1.4, 5, 3.6, 2, 9).c("bronze", 0, 0, -5, 4.4, 4.4, 5).c("madeira", 0, -1.8, -13, 2.6, 4.4, 12, rot=(-10, 0, 0)).c("aco", -1, 2.8, -6.6, .8, 1.6, 1.6).c("aco", 1, 2.8, -6.6, .8, 1.6, 1.6).c("b_" + g, 0, 2.3, 14, .6, .8, .8).bocaem(0, .6, 15.4)
def m14(g):  # Escopeta automática (tambor)
    m = M().eixo(0, -5).c("vermelho", 0, 0, -5, 4, 5, 13).c("aco", 0, .6, 7, 3.4, 3.4, 12).c("grade", 0, .6, 7, 3.7, 1.6, 9).tubo("preto", 0, .6, 13, 16, 2)
    return m.tubo("preto", 0, -5, -2.4, 2.4, 4, "g").radial("ouro", 8, 0, -5, 2.8, 2.5, 1, 1, .6, o="g").coronha("preto", -14).punho().c("preto", 0, 3.4, -4, 1.6, 1.6, 9).faixas(g, 2.1, 1, -5, 9).bocaem(0, .6, 16.4)
def m15(g):  # Lança-chamas
    return M().c("laranja", 0, 0, -5, 4, 4.6, 10).tubo("bronze", -3.4, -2, -11, 0, 2.2).tubo("vermelho", 3.4, -2, -11, 0, 2.2).tubo("aco", 0, .4, 0, 13, 1.2).aneis("cobre", 0, .4, (4, 6.5, 9), 1.9, .9).tubo("preto", 0, .4, 12.5, 16, 2.4).c("chama", 0, .4, 17, 1.6, 1.6, 2.4, rot=(0, 0, 45), o="p").c("cobre", 0, -2, 8, .8, .8, 14).punho().c("b_" + g, 0, 2.6, -5, 1.6, .7, 5).bocaem(0, .4, 17)
def m16(g):  # Criogênico
    m = M().c("ceramica", 0, 0, -7, 6, 6, 10).nucleo(g, 0, 4.6, -6, 3.4).tubo("gelo", 0, 0, -2, 12, 2.4).radial("gelo", 5, 0, 0, 3, 8, 1.2, 4.6, 2.2, o="r")
    m.pulso = (0, 4.6, -6)
    return m.c("gelo", 0, 0, 13.6, 2.4, 2.4, 6, rot=(0, 0, 45)).c("gelo", 2.6, 2, 11, 1, 1, 7, rot=(-12, 14, 45)).c("gelo", -2.6, 2, 11, 1, 1, 7, rot=(-12, -14, 45)).faixas(g, 3.1, 0, -7, 8, 1.4).punho().bocaem(0, 0, 17)
def m17(g):  # Tesla
    m = M().eixo(0, 0).c("cobre", 0, 0, -9, 6, 6, 7).c("preto", 0, 0, -13, 5, 5, 2).tubo("aco", 0, 0, -6, 10, 1.4)
    return m.aneis("cobre", 0, 0, (-4, -1.6, .8, 3.2, 5.6), 3.2, 1.1, "g").nucleo(g, 0, 0, 12.5, 4.4).radial("aco_claro", 3, 0, 0, 4, 9, .9, .9, 9).faixas(g, 3.1, 1.5, -9, 5).bocaem(0, 0, 15)
def m18(g):  # Gravitacional
    m = M().eixo(0, 0).c("roxo", 0, 0, -9, 7, 7, 8).c("preto", 0, 0, -3.5, 4, 4, 3).nucleo(g, 0, 0, 6, 4.4)
    for a in (0, 120, 240): m.c("roxo", 0, 5.4, 3, 2.6, 1.4, 14, rot=(0, 0, a), piv=(0, 0, 3)).c("preto", 0, 4.4, 10.4, 2, 2.6, 3, rot=(0, 0, a), piv=(0, 0, 10.4)).c("b_" + g, 0, 6.3, 3, .8, .4, 12, rot=(0, 0, a), piv=(0, 0, 3))
    return m.aneis("c_" + g, 0, 0, (-1.6,), 4.2, 1, "g").bocaem(0, 0, 11)
def m19(g):  # Sônico
    m = M().c("azul", 0, 0, -8, 6, 6, 9).tubo("preto", 0, 0, -4, 1, 2)
    for k, r in enumerate((2.6, 3.8, 5, 6.2)): m.tubo("aco_claro" if k % 2 else "azul", 0, 0, 1 + k * 3, 3.6 + k * 3, r)
    return m.tubo("vazio", 0, 0, 12, 12.8, 5.2).c("b_" + g, 0, 0, 12.6, 3.4, 3.4, 1, o="p").c("c_" + g, 0, 4, -8, 4, 2, 7).punho().bocaem(0, 0, 13.6)
def m20(g):  # Lança-granadas rotativo
    return M().eixo(0, 0).c("militar", 0, 4, -2, 2, 1.6, 18).tubo("militar", 0, 0, -4, 3, 4.6, "g").radial("vazio", 6, 0, 0, 2.8, 3.2, 1.9, 1.9, .6, o="g").radial("ouro", 6, 0, 0, 2.8, -4.2, 1.6, 1.6, .7, o="g").tubo("aco", 0, 2.4, 3, 13, 1.8).tubo("preto", 0, 2.4, 12, 14.6, 2.3).coronha("preto", -13).punho().punho("militar", 8, -1.4).mira("preto", g, 6.8, -2, 5).bocaem(0, 2.4, 15)
def m21(g):  # Morteiro
    return M().tubo("aco", 0, 0, -10, 12, 3.6).tubo("preto", 0, 0, 11, 14, 4.4).tubo("vazio", 0, 0, 14, 14.3, 3).c("militar", 0, 0, -12, 9, 9, 3).c("militar", 3.4, -5, 2, 1.4, 10, 1.4, rot=(0, 0, 22)).c("militar", -3.4, -5, 2, 1.4, 10, 1.4, rot=(0, 0, -22)).aneis("bronze", 0, 0, (-6, 6), 4.2).c("ouro", 4.6, 1, -3, 2, 2, 5).c("b_" + g, 4.6, 2.3, -3, 1, .6, 3).bocaem(0, 0, 15)
def m22(g):  # Íons
    m = M().eixo(0, 0).c("prata", 0, 0, -8, 5, 5, 11).tubo("vidro", 0, 0, -2, 11, 2.4).c("b_" + g, 0, 0, 4.5, 1.2, 1.2, 12, o="p"); m.pulso = (0, 0, 4.5)
    return m.radial("prata", 3, 0, 0, 3.6, 5, 1.4, 1.2, 15).aneis("c_" + g, 0, 0, (0, 4.5, 9), 3.3, 1, "g").tubo("prata", 0, 0, 11, 14.5, 3).c("b_" + g, 0, 0, 14.6, 2, 2, .5).c("prata", 0, 4, -9, 1.4, 4, 6, rot=(-20, 0, 0)).bocaem(0, 0, 15)
def m23(g):  # Antimatéria
    m = M().eixo(0, 0).c("preto", 0, 0, -9, 8, 8, 7).c("c_" + g, 0, 0, -9, 8.3, 4, 5).nucleo(g, 0, 0, 1, 4)
    for x, y in ((3.6, 3.6), (-3.6, 3.6), (3.6, -3.6), (-3.6, -3.6)): m.c("preto", x, y, 3, 2, 2, 18, rot=(0, 0, 45))
    return m.radial("ouro", 4, 0, 0, 3.6, 12.6, 3, 1, 1.4, 0, "g").tubo("preto", 0, 0, 9, 14, 2.6).tubo("b_" + g, 0, 0, 13.6, 14.4, 1.6).bocaem(0, 0, 15)
def m24(g):  # Solar
    m = M().eixo(0, 0).tubo("ouro", 0, 0, -12, -3, 3.6).nucleo(g, 0, 0, 1, 5.6).radial("ouro", 8, 0, 0, 6, 1, 1.2, 4, 1.2, o="g").aneis("ouro", 0, 0, (1,), 4.8, 1, "g")
    return m.tubo("ouro", 0, 0, 5, 12, 2.4).tubo("ceramica", 0, 0, 11.4, 14, 3.4).c("b_" + g, 0, 0, 14, 3, 3, .6).c("ceramica", 0, 0, -13, 4, 4, 2).bocaem(0, 0, 15)
def m25(g):  # Rifle de fótons
    return M().c("prata", 0, 0, -4, 3, 4.6, 15).c("prata", 0, 1, 9, 2.2, 2.2, 14).c("b_" + g, 0, -.8, 9, 1.4, 1.2, 14).c("prata", 0, -2.4, 9, 2.2, 1.2, 12).c("vidro", 0, 3.6, -4, 2, 2.6, 8).c("b_" + g, 0, 3.6, -4, 1, 1.4, 8.4).coronha("prata", -14, 5).punho("azul").faixas(g, 1.6, -1, -4, 12, .8).bocaem(0, 0, 17)
def m26(g):  # Gatling dupla
    m = M().eixo(0, 0).c("preto", 0, 0, -8, 12, 6, 8).c("vermelho", 0, 3.6, -8, 8, 1.6, 7)
    for k in (-1, 1): m.tubo("aco", k * 3.6, 0, -4, -1, 2.8).radial("aco_claro", 4, k * 3.6, 0, 1.5, 7, 1.2, 1.2, 17, 45).aneis("preto", k * 3.6, 0, (3, 9, 15), 2.6)
    return m.c("ouro", 0, -2, -3, 3, 3, 6).faixas(g, 6.1, 0, -8, 6, 1).c("b_" + g, 0, 0, -3.6, 1.6, 4, .6, o="g").bocaem(0, 0, 16)
def m27(g):  # Naval
    m = M().c("aco", 0, 0, -8, 14, 8, 11).c("aco", 0, 4.4, -9, 10, 2, 8).c("grade", 0, 0, -14, 10, 5, 1.4)
    for k in (-4, 0, 4): m.tubo("aco_claro", k, .4, -3, 14, 1.4).tubo("preto", k, .4, 13, 16.4, 1.9).tubo("aco", k, .4, -3, 1, 2.1)
    return m.c("vermelho", 0, -4.4, -8, 14.4, 1, 11.4).c("b_" + g, 0, 2.6, -2.3, 9, .7, .4).bocaem(0, .4, 17)
def m28(g):  # Obus de tanque
    return M().c("militar", 0, 0, -8, 11, 7, 12).c("militar", 0, 0, -1, 7, 5, 4).tubo("militar", 0, 0, 0, 17, 1.7).c("preto", 0, 0, 18, 4.6, 3.2, 4).c("vazio", 0, 0, 18, 4.9, 1.4, 1.4).tubo("aco", 0, 0, 7, 10, 2.3).c("aco", 2.6, 4.4, -9, 4, 2, 4).c("preto", -3, 5, -7, .8, 1, 9).c("perigo", 0, -3.8, -8, 11.4, .8, 12.4).faixas(g, 5.6, 1.6, -7, 5).bocaem(0, 0, 20.4)
def m29(g):  # Arpão elétrico
    return M().c("azul", 0, 0, -6, 4, 5, 12).tubo("aco", 0, .6, 0, 9, 1.8).tubo("prata", 0, .6, 0, 17, .7).c("prata", 0, .6, 18, 1.6, 1.6, 4, rot=(0, 0, 45)).c("prata", 1.6, .6, 16, 1, .8, 4, rot=(0, -28, 0)).c("prata", -1.6, .6, 16, 1, .8, 4, rot=(0, 28, 0)).c("b_" + g, 0, .6, 12, 1.7, 1.7, .9).c("b_" + g, 0, .6, 14, 1.7, 1.7, .9).tubo("cobre", 0, -3.4, -9, -4, 2).coronha("azul", -14).punho(f=-3).faixas(g, 2.1, 1, -6, 9).bocaem(0, .6, 20)
def m30(g):  # Besta de energia
    m = M().c("preto", 0, -1, -3, 2.6, 3, 20).c("ouro", 0, .8, 2, 1.4, .8, 18)
    for k in (-1, 1): m.c("ouro", k * 4.4, 0, 6.4, 8, 1.4, 1.8, rot=(0, k * 18, 0)).c("ouro", k * 10, 0, 3.4, 5, 1.2, 1.4, rot=(0, k * 48, 0)).c("b_" + g, k * 6, .1, -1.4, 13, .4, .4, rot=(0, k * -14, 0))
    return m.c("b_" + g, 0, 1.6, 5, .9, .9, 16).c("b_" + g, 0, 1.6, 14, 2, 2, 2.4, rot=(0, 0, 45), o="p").punho(f=-6, y=-4.6).coronha("preto", -15, 4).bocaem(0, 1.6, 15)
def m31(g):  # Lança-discos
    m = M().eixo(0, 0).c("preto", 0, -1.6, -5, 6, 2.6, 13).c("rosa", 0, 1.8, -6, 5, 1.6, 9)
    for k in (-1, 1): m.c("aco_claro", k * 4, 0, 5, 1.2, 3, 13).c("b_" + g, k * 3.3, 0, 5, .3, 1, 12)
    return m.c("prata", 0, 0, 4, 6, .7, 6).c("prata", 0, 0, 4, 6, .68, 6, rot=(0, 45, 0)).c("b_" + g, 0, 0, 4, 2.4, 1, 2.4, o="p").tubo("tech", 0, -4.6, -8, -2, 2.4).punho(f=-9, y=-5).bocaem(0, 0, 12)
def m32(g):  # Magma
    return M().c("rocha", 0, 0, -7, 8, 8, 10).c("rocha", 2, 2.6, -3, 6, 5, 6, rot=(10, 20, 15)).tubo("rocha", 0, 0, -2, 10, 3.2).c("b_" + g, 0, 0, 3, 5.6, 1, 11).c("b_" + g, 0, 0, 3, 1, 5.6, 11).c("b_" + g, 0, 0, -7, 8.3, 1, 8).tubo("rocha", 0, 0, 9, 14, 4.2).c("chama", 0, 0, 14, 4, 4, .8, o="p").c("rocha", 0, 5, 11, 2, 3, 2.4, rot=(0, 0, 10)).c("rocha", 0, -5, 11, 2, 3, 2.4, rot=(0, 0, -8)).bocaem(0, 0, 15)
def m33(g):  # Tóxico
    return M().c("preto", 0, 0, -6, 5, 5, 11).tubo("vidro", 0, 4.6, -10, 0, 2.4).tubo("b_" + g, 0, 4.6, -9, -1, 1.8).c("lima" if False else "b_" + g, 0, 0, -6, 5.3, 1.4, 7).tubo("aco", 0, 0, 0, 11, 1.8).c("escama", 0, -2.6, 5, 2, 1.6, 9).tubo("escama", 0, 0, 10, 14, 3).c("vazio", 0, 0, 14, 3.6, 3.6, .5).c("aco", 2.2, 3, -.5, 1, 4, 1).punho().c("perigo", 0, 0, -11.8, 5.4, 5.4, 1).bocaem(0, 0, 14.6)
def m34(g):  # Rifle de nêutrons
    m = M().eixo(0, 0).c("ceramica", 0, 0, -8, 4, 5, 11).c("carbono", 0, 0, 0, 3, 4, 5).tubo("ceramica", 0, 0, 2, 16, 1)
    return m.c("c_" + g, 0, 0, 5, 6, .8, 2, o="g").c("c_" + g, 0, 0, 5, .8, 6, 2, o="g").c("c_" + g, 0, 0, 11, 5, .8, 2, rot=(0, 0, 45), o="g").c("c_" + g, 0, 0, 11, .8, 5, 2, rot=(0, 0, 45), o="g").c("b_" + g, 0, 0, 16.4, 1.8, 1.8, 1).coronha("ceramica", -16, 5).punho().mira("carbono", g, 5, -7, 6).bocaem(0, 0, 17)
def m35(g):  # Vazio
    m = M().eixo(0, 0).c("vazio", 0, 0, -8, 7, 7, 9).c("c_" + g, 0, 0, -8, 7.3, 2, 9.3).c("vazio", 0, 0, 7, 6, 6, 6, rot=(45, 0, 45), o="p"); m.pulso = (0, 0, 7)
    for a in (45, 135, 225, 315): m.c("roxo", 0, 5.2, 4, 1.6, 1.6, 15, rot=(0, 0, a), piv=(0, 0, 4)).c("b_" + g, 0, 5.2, 12, 1.8, 1.8, 1.4, rot=(0, 0, a), piv=(0, 0, 12))
    return m.aneis("galaxia", 0, 0, (7,), 5, .8, "g").bocaem(0, 0, 13)
def m36(g):  # Blaster duplo
    m = M().c("tech", 0, 0, -8, 9, 4, 8)
    for k in (-1, 1): m.c("azul", k * 3.6, 0, 1, 3, 3.4, 12).tubo("aco_claro", k * 3.6, 0, 6, 15, .9).tubo("preto", k * 3.6, 0, 13.6, 16.4, 1.5).c("b_" + g, k * 3.6, 1.9, 1, 1, .5, 10)
    return m.c("ceramica", 0, 2.8, -8, 4, 2, 7).nucleo(g, 0, 0, -2.6, 2.4).punho(f=-9).bocaem(0, 0, 16.6)
def m37(g):  # Pistola titã
    return M().c("prata", 0, 1.6, 0, 4, 4, 19).c("preto", 0, -1.4, -1, 3.4, 2.2, 15).c("ouro", 0, 1.6, 0, 4.3, .8, 17).c("madeira", 0, -6, -6.4, 3, 9, 4, rot=(16, 0, 0)).c("vazio", 0, 1.4, 9.4, 1.8, 1.8, .6).c("preto", 0, 4, -8, 2.4, 1, 1.6).c("b_" + g, 0, 4, 8, .7, .9, 1).c("grade", 0, 1.6, -7, 4.2, 3, 3.6).c("preto", 0, -3.6, -.6, .8, .8, 4).bocaem(0, 1.4, 10)
def m38(g):  # Revólver colossal
    return M().eixo(0, .6).tubo("prata", 0, 1.6, 3, 17, 1.6).c("prata", 0, -.4, 9, 1.6, 2, 12).c("prata", 0, 3.6, 2, 2, 1, 18).tubo("aco", 0, .6, -4.4, 2.6, 3.6, "g").radial("vazio", 6, 0, .6, 2.2, 2.8, 1.5, 1.5, .5, o="g").radial("ouro", 6, 0, .6, 2.2, -4.6, 1.3, 1.3, .5, o="g").c("prata", 0, .4, -6.6, 3.4, 6, 3).c("madeira", 0, -5.6, -9, 3, 8, 3.6, rot=(24, 0, 0)).c("aco", 0, 4.4, -8, 1.2, 2.6, 1.6, rot=(-30, 0, 0)).c("b_" + g, 0, 4.4, 10.6, .6, .8, 1).bocaem(0, 1.6, 17.6)
def m39(g):  # SMG neon
    return M().c("preto", 0, 0, -2, 3.4, 4.4, 13).c("c_" + g, 0, 0, -2, 3.7, 2.6, 11).tubo("aco", 0, .4, 4, 12, 1).tubo("preto", 0, .4, 8, 15, 1.7).c("b_" + g, 0, .4, 12, 3, .5, 4).pente("c_" + g, 1, 9, 1.8, 2.6, -4).c("aco", 0, 1, -12, .8, .8, 8).c("aco", 0, -.8, -15.6, 1, 5, .8).punho().c("b_" + g, 0, 2.7, -2, 1, .6, 9).bocaem(0, .4, 15.4)
def m40(g):  # Fractal (cristais)
    m = M().c("aco", 0, 0, -9, 5, 5, 6).nucleo(g, 0, 0, -1, 4)
    for x, y, f, t, l in ((0, 0, 8, 3, 18), (2.4, 2.2, 5, 2, 12), (-2.4, 2.2, 5, 2, 12), (2.6, -2, 4, 1.8, 10), (-2.6, -2, 4, 1.8, 10), (0, 4, 2, 1.5, 8)): m.c("b_" + g if t == 3 else "gelo", x, y, f, t, t, l, rot=(y * 2.5, -x * 3, 45))
    return m.radial("ouro", 4, 0, 0, 3.4, -5, 1, 3, 3, 45).bocaem(0, 0, 17)
def m41(g):  # EMP
    m = M().eixo(0, 0).c("amarelo", 0, 0, -8, 7, 6, 10).c("preto", 0, 0, -2, 5, 5, 3).tubo("aco", 0, 0, 0, 7, 1.6).c("prata", 0, 0, 9, 9, 9, .8).c("prata", 0, 0, 9, 9, 9, .78, rot=(0, 0, 45)).tubo("c_" + g, 0, 0, 9.4, 10.2, 3.4, "g").c("prata", 0, 0, 12, .8, .8, 6)
    m.pulso = (0, 0, 15.4)
    return m.c("b_" + g, 0, 0, 15.4, 2, 2, 2, o="p").faixas(g, 3.6, 0, -8, 8, 1.4).punho().bocaem(0, 0, 16.6)
def m42(g):  # Lança-raios (forquilha)
    m = M().c("roxo", 0, 0, -8, 5, 5, 11).tubo("ouro", 0, 0, -3, 2, 3)
    for k in (-1, 1): m.c("ouro", k * 3, 0, 5, 1.4, 1.8, 8, rot=(0, k * -14, 0)).c("ouro", k * 3.6, 0, 12, 1.3, 1.6, 9, rot=(0, k * 5, 0)).c("b_" + g, k * 3.2, 0, 16.6, 1.6, 1.9, 1.4)
    m.pulso = (0, 0, 11)
    return m.c("b_" + g, 0, 0, 11, 6, .5, .5, rot=(0, 25, 0), o="p").c("b_" + g, 0, 0, 7.6, 5, .5, .5, rot=(0, -25, 0), o="p").c("b_" + g, 0, 0, 14.4, 6, .5, .5, rot=(0, -20, 0), o="p").faixas(g, 2.6, 0, -8, 9, 1).coronha("roxo", -16).bocaem(0, 0, 17)
def m43(g):  # Vento (turbina)
    m = M().eixo(0, 0).tubo("ceramica", 0, 0, -10, 3, 3.4).tubo("ceramica", 0, 0, 2, 12, 5.6).tubo("vazio", 0, 0, 11.7, 12.2, 5)
    return m.radial("aco_claro", 6, 0, 0, 2.6, 12.4, 1.6, 4.4, .6, o="g").tubo("azul", 0, 0, 12, 14.4, 1.4, "g").aneis("c_" + g, 0, 0, (3.2, 10.8), 6).c("ceramica", 0, 6.8, 1, 1, 4, 9).c("ceramica", 0, 0, -11.6, 4, 4, 3).c("b_" + g, 0, 0, -13.2, 3, 3, .5).bocaem(0, 0, 14)
def m44(g):  # Meteoro
    m = M().eixo(0, 0).c("bronze", 0, 0, -9, 8, 8, 8).c("rocha", 0, 0, 5, 6, 6, 6, rot=(35, 20, 45), o="p").c("b_" + g, 0, 0, 5, 5, 5, 5, rot=(10, 45, 20), o="p"); m.pulso = (0, 0, 5)
    for a in (0, 90, 180, 270): m.c("bronze", 0, 5.8, 3, 3, 1.4, 16, rot=(0, 0, a), piv=(0, 0, 3)).c("ouro", 0, 5, 11.4, 2, 1.4, 3, rot=(0, 0, a), piv=(0, 0, 11.4))
    return m.aneis("c_" + g, 0, 0, (-4,), 5, 1.2, "g").bocaem(0, 0, 13)
def m45(g):  # Drone artilheiro
    m = M().eixo(0, 6).c("ceramica", 0, 0, -3, 8, 4.4, 9).c("preto", 0, .4, 2, 6, 3, 2).c("b_" + g, 0, .8, 3.1, 4, 1, .4)
    for x in (-1, 1):
        for f in (-8, 3): m.c("preto", x * 6.4, 1.2, f, 5, .9, 1).c("aco", x * 9, 2, f, 1.4, 2, 1.4).c("b_" + g, x * 9, 3.1, f, 6.6, .3, .8, rot=(0, 35 * x, 0)).c("aco_claro", x * 9, 3, f, 6.6, .3, .8, rot=(0, -55 * x, 0))
    return m.tubo("aco", -2, -3, -4, 9, 1).tubo("aco", 2, -3, -4, 9, 1).c("preto", 0, -3, -4, 6, 2.4, 6).bocaem(0, -3, 9.4)
def m46(g):  # Dragão
    m = M().c("escama", 0, 0, -8, 6, 6, 12).c("escama", 0, 1.6, 4, 6.4, 5, 10).c("escama", 0, 2, 11, 4.6, 2.8, 7).c("escama", 0, -2.8, 9, 4, 1.4, 10, rot=(14, 0, 0)).c("chama", 0, -.4, 8, 2.6, 2, 6, o="p"); m.pulso = (0, -.4, 8)
    for k in (-1, 1): m.c("ouro", k * 2.6, 5.6, -.6, 1.2, 1.2, 8, rot=(-28, k * -12, 0)).c("b_" + g, k * 3.2, 2.8, 5.4, .5, 1.2, 2).c("ceramica", k * 1.8, .2, 13.6, .7, 1.8, .7).c("ceramica", k * 1.6, -1.4, 12.4, .6, 1.6, .6).c("ouro", k * 3.4, 0, -8, .8, 4, 8)
    for f in (-12, -8, -4): m.c("ouro", 0, 4, f, .8, 2.6, 2.4, rot=(-30, 0, 0))
    return m.bocaem(0, -.4, 14.6)
def m47(g):  # Olho do Juízo
    m = M().eixo(0, 0).c("ouro", 0, 0, 0, 8, 8, 8).c("ouro", 0, 0, 0, 7.9, 7.9, 7.9, rot=(0, 45, 0)).c("olho", 0, 0, 4.4, 6, 6, 1.4, o="p"); m.pulso = (0, 0, 4.4)
    m.aneis("ouro", 0, 0, (0,), 7.6, .9, "g").radial("b_" + g, 4, 0, 0, 7.4, 0, 1.4, 1.4, 1.6, o="g")
    for k in (-1, 1):
        for j in (0, 1, 2): m.c("ceramica", k * (8 + j * 2.4), 2 + j * 1.8, -3 - j, 6, 1.8, .6, rot=(0, k * 24, k * (18 + j * 16)))
    return m.c("ouro", 0, 0, 6, 2, 2, 1, rot=(0, 0, 45)).bocaem(0, 0, 7)
def m48(g):  # Estelar
    m = M().eixo(0, 0).tubo("galaxia", 0, 0, -12, 6, 3.4).aneis("prata", 0, 0, (-12, -4, 6), 4.2, 1.4).radial("prata", 5, 0, 0, 5.4, -9, 1, 5, 6).nucleo(g, 0, 0, 10, 3.6)
    return m.c("prata", 0, 0, 10, 9, .8, .8, o="g").c("prata", 0, 0, 10, .8, 9, .8, o="g").radial("prata", 3, 0, 0, 3.4, 9, 1, 1, 8, 60).bocaem(0, 0, 13)
def m49(g):  # Buraco negro
    m = M().eixo(0, 0).c("carbono", 0, 0, -9, 8, 8, 7).c("vazio", 0, 0, 5, 5.4, 5.4, 5.4, o="p").c("vazio", 0, 0, 5, 5.3, 5.3, 5.3, rot=(45, 45, 0), o="p"); m.pulso = (0, 0, 5)
    m.c("b_" + g, 0, 0, 5, 13, 13, .5, o="g").c("b_dourado", 0, 0, 5, 10.4, 10.4, .8, rot=(0, 0, 45), o="g").c("vazio", 0, 0, 5, 7, 7, .9, o="g")
    for a in (45, 135, 225, 315): m.c("carbono", 0, 7, 1, 1.6, 1.6, 15, rot=(0, 0, a), piv=(0, 0, 1))
    return m.faixas(g, 4.1, 0, -9, 5, 2).bocaem(0, 0, 10)
def m50(g):  # Juízo Final
    m = M().eixo(0, 0).c("ouro", 0, 0, -10, 9, 9, 9).c("vazio", 0, 0, -5, 7, 7, 2).nucleo(g, 0, 0, 0, 5).radial("ouro", 3, 0, 0, 5, 5, 2, 2, 20, 0).radial("c_" + g, 3, 0, 0, 3.6, 5, 1.4, 1.4, 18, 60, "g")
    m.aneis("ouro", 0, 0, (4, 9, 14), 4.4, 1)
    for k in (-1, 1): m.c("ouro", k * 8, 2.6, -11, 9, 1.6, 4, rot=(0, k * 26, k * 20)).c("b_" + g, k * 9, 4.6, -12, 8, .7, 3, rot=(0, k * 26, k * 30)).c("ouro", k * 7, -2, -11, 7, 1.2, 3, rot=(0, k * 26, k * -14))
    return m.tubo("b_" + g, 0, 0, 14.4, 15.2, 2.4).c("circulo", 0, 0, -15, 20, 20, .02, o="g").bocaem(0, 0, 16)

# nome, descrição, modelo, brilho, projétil, dano por rajada, cadência(ticks), rajada(toque), área, velocidade(b/s), impacto, efeito, som(tipo,tom)
L = [
 ("Minigun","6 canos girando, chuva de chumbo",m01,"laranja","bala",6,2,14,0,140,"bala",None,("tiro",1.35)),
 ("Lança-Mísseis","4 tubos teleguiados",m02,"vermelho","missil",38,22,1,4,42,"explosao",None,("foguete",1.0)),
 ("Metralhadora Pesada","Calibre .50 sem dó",m03,"amarelo","bala",11,4,8,0,150,"bala",None,("tiro",.75)),
 ("Canhão de Plasma","Bola de plasma que derrete tudo",m04,"ciano","plasma",30,14,2,3,55,"plasma",("fire",60),("plasma",1.0)),
 ("Canhão Laser","Feixe contínuo na velocidade da luz",m05,"vermelho","laser",9,3,10,0,400,"laser",("fire",40),("laser",1.0)),
 ("Bazuca","Clássica. Barulhenta. Resolve.",m06,"laranja","missil",45,28,1,5,38,"explosao",None,("foguete",.75)),
 ("Lançador de Foguetes","Casulo de 6 foguetes em sequência",m07,"laranja","missil",22,8,6,3,48,"explosao",None,("foguete",1.35)),
 ("Metralhadora Futurista","Munição de energia comprimida",m08,"ciano","bala",9,3,10,0,170,"energia",None,("laser",1.6)),
 ("Canhão de Energia","Pulso azul concentrado",m09,"azul","plasma",34,16,1,3,70,"energia",None,("plasma",.75)),
 ("Arma Orbital","Satélite que atira da órbita (quase)",m10,"dourado","laser",60,34,1,5,400,"solar",("fire",80),("orbital",.8)),
 ("Railgun","Projétil magnético a Mach 7",m11,"azul","laser",55,30,1,1,400,"eletrico",None,("rail",1.0)),
 ("Sniper Quântico","Um tiro, uma certeza",m12,"verde","bala",70,36,1,0,300,"energia",None,("canhao",1.7)),
 ("Escopeta Dupla","Dois canos, um argumento",m13,"laranja","bala",42,24,1,1,120,"bala",None,("canhao",1.35)),
 ("Escopeta Automática","Tambor cheio de más intenções",m14,"vermelho","bala",20,8,4,1,120,"bala",None,("canhao",1.55)),
 ("Lança-Chamas Infernal","Churrasco à distância",m15,"laranja","chama",7,2,16,2,30,"fogo",("fire",120),("fogo",1.0)),
 ("Canhão Criogênico","Zero absoluto na testa",m16,"gelo","plasma",24,14,2,3,60,"gelo",("slowness",100),("gelo",1.0)),
 ("Canhão Tesla","Arco elétrico em cadeia",m17,"ciano","laser",18,9,4,3,400,"eletrico",("slowness",30),("eletrico",1.0)),
 ("Canhão Gravitacional","Puxa todo mundo pro centro",m18,"roxo","plasma",26,20,1,6,45,"vazio",("puxar",1),("sonico",.6)),
 ("Canhão Sônico","Som tão alto que dói",m19,"branco","onda",28,16,2,4,90,"onda",("nausea",80),("sonico",1.0)),
 ("Lança-Granadas Rotativo","6 granadas de cortesia",m20,"verde","granada",24,10,6,4,36,"explosao",None,("canhao",1.1)),
 ("Morteiro Pesado","Artilharia de bolso",m21,"laranja","granada",55,34,1,6,30,"explosao",None,("canhao",.62)),
 ("Canhão de Íons","Partículas aceleradas",m22,"ciano","laser",32,18,1,2,400,"energia",None,("laser",.6)),
 ("Feixe de Antimatéria","Matéria? Não mais.",m23,"rosa","laser",48,26,1,3,400,"vazio",("wither",60),("rail",.65)),
 ("Canhão Solar","Um pedaço do Sol, em mãos",m24,"dourado","plasma",44,22,1,5,50,"solar",("fire",160),("plasma",.55)),
 ("Rifle de Fótons","Luz sólida",m25,"branco","bala",16,5,6,0,260,"laser",None,("laser",1.3)),
 ("Gatling Dupla","Porque uma só é pouco",m26,"vermelho","bala",10,2,16,0,150,"bala",None,("tiro",1.1)),
 ("Canhão Naval Triplo","Tirado de um encouraçado",m27,"laranja","granada",65,38,1,6,60,"explosao",None,("canhao",.5)),
 ("Obus de Tanque","120 mm de diplomacia",m28,"amarelo","granada",58,32,1,5,85,"explosao",None,("canhao",.8)),
 ("Arpão Elétrico","Fisga e frita",m29,"ciano","arpao",36,20,1,1,75,"eletrico",("puxar",1),("rail",1.5)),
 ("Besta de Energia","Medieval, só que sci-fi",m30,"dourado","arpao",30,15,2,0,130,"solar",None,("arco",1.0)),
 ("Lança-Discos","Serra voadora",m31,"rosa","disco",21,9,4,1,65,"bala",None,("disco",1.0)),
 ("Canhão de Magma","Vulcão portátil",m32,"laranja","plasma",33,18,2,4,38,"fogo",("fire",140),("fogo",.6)),
 ("Canhão Tóxico","Não respira perto",m33,"lima","plasma",18,12,3,4,42,"veneno",("poison",140),("gelo",.6)),
 ("Rifle de Nêutrons","Radiação de precisão",m34,"verde","laser",26,11,3,0,400,"energia",("weakness",100),("laser",.85)),
 ("Canhão do Vazio","Cospe um pedaço do End",m35,"roxo","plasma",40,22,1,4,45,"vazio",("wither",80),("vazio",1.0)),
 ("Blaster Duplo","Pew pew, dobrado",m36,"vermelho","bala",14,4,8,0,110,"laser",None,("laser",1.9)),
 ("Pistola Titã","A mão que segura é do tamanho do ego",m37,"laranja","bala",28,10,3,0,160,"bala",None,("canhao",1.9)),
 ("Revólver Colossal","Faroeste gigante",m38,"amarelo","bala",34,12,6,0,160,"bala",None,("canhao",1.45)),
 ("SMG Neon","Rápida e chamativa",m39,"rosa","bala",7,2,14,0,140,"energia",None,("tiro",1.7)),
 ("Canhão Fractal","Estilhaços de cristal vivo",m40,"ciano","arpao",29,13,3,2,95,"gelo",None,("cristal",1.0)),
 ("Canhão EMP","Desliga qualquer um",m41,"amarelo","onda",20,18,1,7,100,"eletrico",("slowness",120),("eletrico",.55)),
 ("Lança-Raios","Zeus aprovou",m42,"roxo","laser",46,24,1,3,400,"raio",("fire",40),("trovao",1.0)),
 ("Canhão de Vento","Manda pro espaço",m43,"gelo","onda",15,14,2,5,80,"onda",("empurrar",1),("vento",1.0)),
 ("Canhão Meteoro","Extinção em miniatura",m44,"laranja","meteoro",62,36,1,6,34,"explosao",("fire",120),("canhao",.42)),
 ("Drone Artilheiro","Enxame com mira própria",m45,"verde","bala",8,3,12,0,130,"bala",None,("tiro",2.0)),
 ("Canhão Dragão","Bafo ancestral",m46,"verde","chama",12,3,12,3,34,"veneno",("fire",120),("rugido",1.0)),
 ("Olho do Juízo","Ele te vê. Ele não gostou.",m47,"vermelho","laser",50,26,1,2,400,"laser",("wither",60),("coro",1.0)),
 ("Canhão Estelar","Nebulosa engarrafada",m48,"rosa","plasma",47,24,1,5,58,"estelar",None,("cristal",.55)),
 ("Canhão Buraco Negro","Nem a luz escapa",m49,"laranja","plasma",64,40,1,8,28,"vazio",("puxar",1),("vazio",.55)),
 ("Juízo Final","A última arma. Literalmente.",m50,"dourado","laser",90,44,1,8,400,"solar",("wither",100),("orbital",.5)),
]
assert len(L) == 50 and len({a[0] for a in L}) == 50
