"""Peças 3D dos golpes. Uma geometria serve para todas as frutas; a textura muda pela propriedade "cor".
Escala 1 = 1 bloco de raio (áreas) ou 1 bloco de comprimento (projéteis). Frente do modelo = -z."""
from malha import *
c, s_ = math.cos, math.sin; V = "q.property('frutasnj:vida')"; L = "q.life_time"
NASCE = lambda k=4: f"(1-math.pow(1-math.clamp({L}*{k},0,1),3))"
SOME = lambda k=4: f"math.clamp(({V}-{L})*{k},0.001,1)"
INC = ["q.property('frutasnj:inclina')", 0, 0]
PECAS, ANIM = {}, {}
def fx(nome, anim, caixa=(6, 6, 1)):
    def d(f): m = Modelo(nome, caixa, fx=True, esc=1.5); f(m); PECAS[nome] = m; ANIM[nome] = anim; return f
    return d
aro = lambda r, n, k=0: [(r * c(TAU * (i + k) / n), r * s_(TAU * (i + k) / n), 360 * (i + k) / n) for i in range(n)]
TAU = 2 * math.pi

@fx("esfera", {"root": {"scale": f"{NASCE(5)}*{SOME(6)}", "rotation": INC}, "gira": {"rotation": [f"{L}*130", f"{L}*210", 0]}, "casca": {"rotation": [0, f"-{L}*150", f"{L}*90"], "scale": f"1+math.sin({L}*700)*0.05"}})
def _(m):
    m.osso("gira"); m.osso("casca")
    for t, r in (((10, 10, 10), None), ((10, 10, 10), (45, 0, 0)), ((10, 10, 10), (0, 45, 0)), ((10, 10, 10), (0, 0, 45))): m.cubo("gira", "miolo", (0, 0, 0), t, r)
    for t, r in (((15, 15, 15), None), ((14, 14, 14), (45, 45, 0))): m.cubo("casca", "veu", (0, 0, 0), t, r)
    for x, y, a in aro(11, 4): m.cubo("casca", "corpo", (x, 0, y), (1.6, 1.6, 5), (0, -a, 25))
@fx("anel", {"root": {"scale": [f"0.15+0.95*{NASCE(2.4)}", f"{SOME(3)}", f"0.15+0.95*{NASCE(2.4)}"], "rotation": INC}, "b": {"rotation": [0, f"{L}*60", 0]}}, (3, 1, 0))
def _(m):
    m.osso("b")
    for x, y, a in aro(16, 16): m.cubo("root", "miolo", (x, .8, y), (1.2, 1.6, 7), (0, -a, 0))
    for x, y, a in aro(13.6, 12, .5): m.cubo("b", "veu", (x, 1.8, y), (.6, 3.6, 7.6), (0, -a, 14))
@fx("pilar", {"root": {"scale": [f"{SOME(5)}", f"{NASCE(5)}", f"{SOME(5)}"]}, "a": {"rotation": [0, f"{L}*260", 0]}, "b": {"rotation": [0, f"-{L}*190", 0], "scale": [f"1+math.sin({L}*800)*0.07", 1, f"1+math.sin({L}*800)*0.07"]}}, (4, 9, 4))
def _(m):
    m.osso("a"); m.osso("b"); m.cubo("root", "miolo", (0, 60, 0), (8, 120, 8), (0, 45, 0)).cubo("root", "miolo", (0, 58, 0), (8, 116, 8))
    for k in range(4): m.cubo("b", "veu", (0, 15 + 30 * k, 0), (18 - k, 30, 18 - k), (0, 22 * k, 0))
    for x, y, a in aro(12, 5): [m.cubo("a", "corpo", (x * (1.15 - .1 * k), 12 + 26 * k, y * (1.15 - .1 * k)), (3.4, 20 - 2 * k, 3.4), (12, -a, 0)) for k in range(4)]
@fx("espinhos", {"root": {"scale": [f"{NASCE(7)}", f"{NASCE(6)}*{SOME(4)}", f"{NASCE(7)}"]}}, (4, 4, 1))
def _(m):
    r = m.r
    for k, (x, y, a) in enumerate([(0, 0, 0)] + aro(7, 5) + aro(13, 7, .4)):
        h = 30 if k == 0 else 20 if k < 6 else 12; h *= r.uniform(.85, 1.2); t = 5 if k == 0 else 4 if k < 6 else 3; i = 0 if k == 0 else 16 if k < 6 else 32; b = m.osso(f"e{k}", (x, 0, y), None, (0, -a, 0)); q = m.osso(f"f{k}", (x, 0, y), b, (0, 0, i))
        m.cubo(q, "corpo", (x, h * .25, y), (t, h * .5 + 2, t), (0, 20, 0)).cubo(q, "corpo", (x, h * .62, y), (t * .68, h * .4, t * .68), (0, 50, 0)).cubo(q, "miolo", (x, h * .92, y), (t * .36, h * .32, t * .36), (0, 30, 0))
@fx("rachadura", {"root": {"scale": [f"{NASCE(6)}", f"{SOME(2)}", f"{NASCE(6)}"]}}, (4, 1, 0))
def _(m):
    for k in range(7):
        a = TAU * k / 7 + m.r.uniform(-.25, .25); p = [0, 0]; g = 2.6
        for j in range(4):
            n = m.r.uniform(4, 7); q = [p[0] + c(a) * n, p[1] + s_(a) * n]; m.barra("root", "miolo" if j % 2 == 0 else "corpo", (p[0], .35 + .02 * k, p[1]), (q[0], .35 + .02 * k, q[1]), round(g, 2), .7); 
            if j in (1, 2): b = a + m.r.choice([-.9, .9]); m.barra("root", "corpo", (q[0], .3, q[1]), (q[0] + c(b) * 4, .3, q[1] + s_(b) * 4), round(g * .6, 2), .6)
            p = q; a += m.r.uniform(-.6, .6); g *= .74
@fx("tornado", {"root": {"scale": [f"{SOME(3)}*(0.3+0.7*{NASCE(2)})", f"{NASCE(2)}", f"{SOME(3)}*(0.3+0.7*{NASCE(2)})"]}, **{f"n{k}": {"rotation": [0, f"{L}*{620 - k * 55}", 0], "position": [f"math.sin({L}*200+{k * 40})*{.5 + k * .35:.2f}", 0, f"math.cos({L}*170+{k * 40})*{.5 + k * .35:.2f}"]} for k in range(7)}}, (6, 7, 3))
def _(m):
    for k in range(7):
        r = 3.5 + k * 2.3 + k * k * .12; n = m.osso(f"n{k}", (0, 8 + k * 13, 0)); q = 6 + (k > 2) + (k > 4)
        for j, (x, y, a) in enumerate(aro(r, q, k * .3)): m.cubo(n, ("corpo", "miolo", "corpo")[j % 3], (x, 8 + k * 13 + (j % 2) * 3, y), (1.8 + k * .2, 9, TAU * r / q * .8), (0, -a, 12))
        m.cubo(n, "veu", (0, 8 + k * 13, 0), (r * 1.25, 14, r * 1.25), (0, 20 * k, 0))
@fx("cupula", {"root": {"scale": f"{NASCE(2.5)}*{SOME(4)}"}, "a": {"rotation": [0, f"{L}*14", 0]}, "b": {"rotation": [0, f"-{L}*22", 0]}}, (3, 2, 1))
def _(m):
    m.osso("a"); m.osso("b"); P = [(c(t), s_(t)) for t in [math.pi / 2 * i / 5 for i in range(6)]]
    for k in range(8):
        b = m.osso(f"m{k}", (0, 0, 0), "a", (0, 45 * k, 0))
        for i in range(5): m.barra(b, "miolo", (0, P[i][1] * 16, P[i][0] * 16), (0, P[i + 1][1] * 16, P[i + 1][0] * 16), .22, .22, .1)
    for i in (0, 2, 3): [m.cubo("b", "miolo", (x, P[i][1] * 16, y), (.2, .2, TAU * P[i][0] * 16 / 14 + .1), (0, -a, 0)) for x, y, a in aro(P[i][0] * 16, 14)]
@fx("corte", {"root": {"scale": [f"{NASCE(9)}", f"{SOME(6)}", f"{NASCE(9)}"], "rotation": INC}}, (4, 2, 0))
def _(m):
    for k in range(-6, 7):   # meia-lua de frente pro -z
        a = k * 12.5; R = 15; g = 5.6 * (1 - (abs(k) / 7.2) ** 1.8) + .5; x, z = R * s_(math.radians(a)), 11 - R * c(math.radians(a))
        m.cubo("root", "corpo", (x, 0, z + g * .2), (3.9, 1.1, g), (0, -a, 0)).cubo("root", "miolo", (x * 1.03, 0, z - g * .3), (3.8, .6, max(.6, g * .4)), (0, -a, 0))
@fx("punho", {"root": {"scale": f"{NASCE(8)}*{SOME(8)}", "rotation": INC}, "rastro": {"scale": [1, 1, f"0.7+math.sin({L}*900)*0.25"]}}, (3, 3, 0))
def _(m):
    m.cubo("root", "corpo", (0, 0, -1), (12, 11, 9)).cubo("root", "corpo", (0, 0, 7), (8, 8, 9)).cubo("root", "miolo", (0, 0, 11), (9.6, 9.6, 2))
    for i in range(4): m.cubo("root", "corpo", (-4.5 + 3 * i, 2.4, -6.4), (2.7, 5.6, 4)).cubo("root", "corpo", (-4.5 + 3 * i, -2.2, -6), (2.7, 4, 3.4)).cubo("root", "miolo", (-4.5 + 3 * i, 5.3, -5), (2.2, .7, 2.4))
    m.cubo("root", "corpo", (-3.6, -3.4, -7.6), (8, 2.8, 2.8), (0, 0, 14)); m.osso("rastro", (0, 0, 12)); [m.cubo("rastro", "veu", (0, 0, 18 + 7 * k), (11 - 3 * k, 11 - 3 * k, 8), (0, 0, 20 * k)) for k in range(3)]
@fx("braco", {"root": {"rotation": INC}, "tubo": {"scale": [1, 1, "math.max(0.05,q.property('frutasnj:comp'))"]}, "mao": {"position": [0, 0, "-16*q.property('frutasnj:comp')"]}}, (30, 30, 0))
def _(m):   # braço de borracha: o tubo estica e o punho fica na ponta
    m.osso("tubo"); m.osso("mao"); m.cubo("tubo", "corpo", (0, 0, -8), (4, 4, 16)); m.cubo("mao", "corpo", (0, 0, -2), (8, 8, 7)).cubo("mao", "miolo", (0, 0, 2), (5.4, 5.4, 2)); [m.cubo("mao", "corpo", (-3 + 2 * i, 0, -6), (1.8, 6.4, 2.4)) for i in range(4)]
@fx("mao", {"root": {"scale": f"{NASCE(5)}*{SOME(6)}", "rotation": INC}, **{f"d{i}": {"rotation": [f"-8-math.clamp(({L}-0.5)*160,0,46)", 0, 0]} for i in range(4)}}, (4, 5, 1))
def _(m):   # mão aberta, dedos pra cima; fecha depois de meio segundo
    m.cubo("root", "corpo", (0, 2, 0), (7, 8, 6)).cubo("root", "corpo", (0, 11, 0), (15, 12, 5)).cubo("root", "miolo", (0, 11, -2.7), (11, 8, .8))
    for i in range(4): h = [8, 10, 9.4, 7][i]; x = -5.7 + 3.8 * i; d = m.osso(f"d{i}", (x, 17, 0)); m.cubo(d, "corpo", (x, 17 + h * .28, 0), (3.3, h * .6, 3.6)).cubo(d, "corpo", (x, 17 + h * .78, -.9), (2.9, h * .5, 3.1), (-14, 0, 0)).cubo(d, "miolo", (x, 17 + h * .97, .5), (2, 1.8, .9), (-14, 0, 0))
    m.cubo("root", "corpo", (-9.6, 9, -1), (3.6, 7, 3.6), (0, 0, -38)).cubo("root", "corpo", (-12, 13.2, -1.6), (3, 5, 3), (0, 0, -16))
@fx("bracos", {"root": {"scale": [1, f"{NASCE(6)}*{SOME(5)}", 1]}, **{f"b{k}": {"rotation": [f"math.sin({L}*{380 + k * 31}+{k * 60})*16", 0, f"math.cos({L}*{330 + k * 27}+{k * 45})*16"]} for k in range(9)}}, (4, 3, 1))
def _(m):   # canteiro de braços
    for k, (x, y, a) in enumerate([(0, 0, 0)] + aro(8, 3) + aro(14, 5, .5)):
        b = m.osso(f"b{k}", (x, 0, y)); h = 17 - (k > 3) * 3; m.cubo(b, "corpo", (x, h * .3, y), (3, h * .62, 3)).cubo(b, "corpo", (x, h * .76, y), (2.7, h * .4, 2.7), (10, a, 0)).cubo(b, "corpo", (x, h + 1, y), (4.2, 3.4, 2), (10, a, 0)); [m.cubo(b, "corpo", (x + (i - 1.5) * 1.1, h + 4, y), (.9, 3, 1.1), (10, 0, (i - 1.5) * -9)) for i in range(4)]; m.cubo(b, "miolo", (x, .6, y), (6, 1.2, 6), (0, 45, 0))
@fx("feixe", {"root": {"rotation": INC, "scale": [f"{SOME(8)}", f"{SOME(8)}", "math.max(0.05,q.property('frutasnj:comp'))"]}, "a": {"rotation": [0, 0, f"{L}*420"]}, "b": {"rotation": [0, 0, f"-{L}*300"], "scale": [f"1+math.sin({L}*1400)*0.12", f"1+math.sin({L}*1400)*0.12", 1]}}, (60, 60, 0))
def _(m):   # 1 bloco de comprimento, estica pelo "comp"
    m.osso("a"); m.osso("b"); m.cubo("root", "miolo", (0, 0, -8), (4, 4, 16)).cubo("root", "miolo", (0, 0, -8), (4, 4, 16), (0, 0, 45)); m.cubo("b", "veu", (0, 0, -8), (8, 8, 16)); [m.cubo("a", "corpo", (x, y, -8), (1.4, 1.4, 16)) for x, y, _ in aro(5.4, 4)]
def cabeca_fera(m, pai, o, k=1., dentes="miolo"):
    x, y, z = o; q = lambda a, b, d: (x + a * k, y + b * k, z + d * k); t = lambda *v: tuple(u * k for u in v); j = m.osso("queixo", q(0, -1, 2), pai)
    m.cubo(pai, "corpo", q(0, 2, 0), t(11, 9, 11)).cubo(pai, "corpo", q(0, 1.6, -9), t(7.6, 5.4, 9)).cubo(pai, "corpo", q(0, 4.4, -7.4), t(6, 2, 7), (10, 0, 0)).cubo(j, "corpo", q(0, -3.4, -6), t(6.8, 2.6, 14))
    for s in (1, -1):
        m.cubo(pai, "miolo", q(s * 4.2, 4.2, -5.2), t(2.4, 1.8, 1.4), (0, 0, s * -18)).cubo(pai, "corpo", q(s * 4.4, 8.4, 2), t(3, 7, 3), (-28, 0, s * 20)); [m.cubo(pai, dentes, q(s * 3, -1.5, -6 - 2.6 * i), t(1, 2.4, 1)) for i in range(3)]; [m.cubo(j, dentes, q(s * 2.7, -1.6, -4.6 - 2.6 * i), t(1, 2, 1)) for i in range(3)]
@fx("fera", {"root": {"scale": f"{NASCE(6)}*{SOME(6)}", "rotation": INC}, "queixo": {"rotation": [f"18+math.sin({L}*900)*20", 0, 0]}, "juba": {"scale": [1, 1, f"0.9+math.sin({L}*700)*0.18"]}}, (4, 4, 0))
def _(m):
    cabeca_fera(m, "root", (0, 0, 0)); m.osso("juba", (0, 0, 5)); r = m.r
    for k in range(11): x, y, a = aro(5.2, 11)[k]; n = r.uniform(12, 22); m.barra("juba", "miolo" if k % 3 == 0 else "corpo", (x, y + 2, 4), (x * 1.7, y * 1.5 + 2, 4 + n), 3.2)
    m.cubo("juba", "veu", (0, 2, 13), (10, 10, 16), (0, 0, 20))
@fx("ave", {"root": {"scale": f"{NASCE(6)}*{SOME(6)}", "rotation": INC}, "aD": {"rotation": [0, 0, f"math.sin({L}*640)*34"]}, "aE": {"rotation": [0, 0, f"-math.sin({L}*640)*34"]}}, (6, 4, 0))
def _(m):
    m.cubo("root", "corpo", (0, 0, 1), (6, 6, 14)).cubo("root", "corpo", (0, 4, -8), (4.4, 4.4, 8), (28, 0, 0)).cubo("root", "corpo", (0, 7, -12), (5, 5, 5)).cubo("root", "miolo", (0, 6.6, -16.6), (1.8, 1.8, 6), (-8, 0, 0)).cubo("root", "miolo", (0, 11, -10), (1, 5, 3), (-24, 0, 0))
    for s in (1, -1):
        m.cubo("root", "miolo", (s * 2.5, 7.8, -13), (.6, 1.2, 1.4)); w = m.osso("aE" if s > 0 else "aD", (s * 3, 2, 0)); m.barra(w, "corpo", (s * 3, 2, -2), (s * 14, 6, 0), 2.6); m.barra(w, "corpo", (s * 14, 6, 0), (s * 25, 3, 5), 2)
        for k in range(7): x = s * (5 + 3.1 * k); m.cubo(w, "miolo" if k % 2 else "corpo", (x, 4.2 - abs(k - 3) * .4, 6 + k * .6), (2.9, .7, 13 - abs(k - 3) * 1.1), (0, s * (4 + 3 * k), 0))
    for k in (-1, 0, 1): m.curva("root", "miolo", [(k * 1.6, 0, 7), (k * 3, 1, 16), (k * 5, -1, 25), (k * 6.4, 2, 33)], 2.4, .8)
@fx("onda", {"root": {"scale": [f"{NASCE(4)}", f"{NASCE(3)}*{SOME(3)}", 1]}, "crista": {"rotation": [f"math.sin({L}*300)*5-4", 0, 0]}}, (6, 5, 1))
def _(m):   # parede de água: 3 blocos de largura em escala 1
    m.osso("crista", (0, 24, 2)); r = m.r
    for k in range(9):
        x = -24 + 6 * k; h = r.uniform(-2, 3); m.cubo("root", "corpo", (x, 9 + h / 2, 5), (6.1, 18 + h, 8), (-10, 0, 0)).cubo("root", "miolo", (x, 9 + h, .6), (1.6, 15, 1), (-10, 0, 0)); m.cubo("crista", "corpo", (x, 22 + h, 1), (6.1, 9, 7), (-34, 0, 0)).cubo("crista", "corpo", (x, 27.5 + h, -5), (6.1, 7, 5), (-76, 0, 0)).cubo("crista", "miolo", (x, 28 + h, -9.5), (6.1, 3.4, 4.4), (-20 + 9 * (k % 3), 0, 0))
@fx("meteoro", {"root": {"scale": f"{NASCE(6)}*{SOME(8)}", "rotation": INC}, "pedra": {"rotation": [f"{L}*200", f"{L}*120", 0]}, "fogo": {"scale": [1, 1, f"0.85+math.sin({L}*900)*0.2"]}}, (4, 4, 0))
def _(m):
    m.osso("pedra"); m.osso("fogo", (0, 0, 2)); [m.cubo("pedra", "corpo", (0, 0, 0), (12, 12, 12), a) for a in (None, (45, 20, 0), (10, 45, 30))]; [m.cubo("pedra", "miolo", tuple(5.6 * v for v in d), (4, 4, 4), (30, 30, 0)) for d in ((1, 0, .5), (-1, .4, 0), (0, 1, -.4), (.3, -1, .2), (0, .2, 1))]
    for k in range(8): x, y, a = aro(5, 8)[k]; n = 16 + (k % 3) * 6; m.barra("fogo", "miolo", (x, y, 2), (x * .5, y * .5, n), 3); 
    m.cubo("fogo", "veu", (0, 0, 14), (13, 13, 22), (0, 0, 30))
@fx("lanca", {"root": {"scale": f"{NASCE(9)}*{SOME(9)}", "rotation": INC}, "gira": {"rotation": [0, 0, f"{L}*500"]}}, (4, 2, 0))
def _(m):
    m.osso("gira"); m.cubo("root", "corpo", (0, 0, 6), (2, 2, 22)).cubo("root", "corpo", (0, 0, -7), (4, 4, 5), (0, 0, 45)).cubo("root", "miolo", (0, 0, -12), (2.6, 2.6, 7), (0, 0, 45)).cubo("root", "miolo", (0, 0, -16.5), (1.2, 1.2, 4), (0, 0, 45)); [m.cubo("gira", "miolo", (x, y, -2), (1, 1, 9), (0, 0, 0)) for x, y, _ in aro(3.6, 3)]; m.cubo("gira", "veu", (0, 0, 13), (4, 4, 16))
@fx("bloco", {"root": {"scale": f"{NASCE(8)}*{SOME(6)}"}, "b": {"rotation": [f"{L}*140", f"{L}*100", 0]}}, (3, 3, 0))
def _(m): m.osso("b"); m.cubo("b", "corpo", (0, 0, 0), (13, 13, 13)).cubo("b", "miolo", (0, 0, 0), (9, 14, 9)).cubo("b", "miolo", (0, 0, 0), (14, 6, 6)).cubo("b", "corpo", (4, 5, 3), (9, 8, 8), (20, 30, 0))
@fx("destrocos", {f"p{k}": {"position": [f"{round(c(k * 1.37) * (10 + k % 4 * 6), 1)}*{L}*1.3", f"math.max(-12,{26 + k % 5 * 9}*{L}-{34 + k % 3 * 5}*{L}*{L})", f"{round(s_(k * 1.37) * (10 + k % 4 * 6), 1)}*{L}*1.3"], "rotation": [f"{L}*{200 + k * 37}", f"{L}*{150 + k * 23}", 0], "scale": SOME(3)} for k in range(14)}, (6, 6, 2))
def _(m):
    for k in range(14): t = float(m.r.uniform(2.4, 5.6)); x, z = c(k * 2.1) * 4, s_(k * 2.1) * 4; m.osso(f"p{k}", (x, 3, z)); m.cubo(f"p{k}", "corpo", (x, 3, z), (t, t, t * .9), (20 * k, 30 * k, 0))
@fx("nuvem", {"root": {"scale": [f"{NASCE(4)}*{SOME(4)}", f"{NASCE(4)}*{SOME(4)}*(1+math.sin({L}*200)*0.06)", f"{NASCE(4)}*{SOME(4)}"]}}, (4, 3, 0))
def _(m):
    for (x, y, z), t in (((0, 0, 0), 13), ((9, -1, 2), 10), ((-9, -1, -1), 10.5), ((4, 4, -4), 9), ((-4, 3.6, 4), 9.4), ((15, -2, -1), 7), ((-15, -2, 2), 7)): m.cubo("root", "miolo" if t < 10 else "corpo", (x, y, z), (t, t * .72, t), (0, 18 * (t % 3), 0))
@fx("vortice", {"root": {"scale": [f"{NASCE(2.5)}*{SOME(3)}", 1, f"{NASCE(2.5)}*{SOME(3)}"]}, "a": {"rotation": [0, f"{L}*170", 0]}, "b": {"rotation": [0, f"{L}*300", 0]}}, (3, 1, 0))
def _(m):
    m.osso("a"); m.osso("b"); [m.cubo("root", "corpo", (0, .25 + .03 * k, 0), (11, .5, 11), (0, 30 * k, 0)) for k in range(3)]; [m.cubo("root", "corpo", (x, .2, y), (1.6, .4, 8), (0, -a, 0)) for x, y, a in aro(14.6, 12)]
    for k in range(5):
        p = [((3 + j * 2.5) * c(k * TAU / 5 + j * .42), .7 + .05 * k, (3 + j * 2.5) * s_(k * TAU / 5 + j * .42)) for j in range(6)]; m.curva("a", "miolo", p, 1.7, .6)
    for x, y, a in aro(5, 4): m.cubo("b", "miolo", (x, 1, y), (.9, .9, 5), (0, -a, 0))
@fx("trovao", {"root": {"scale": [f"{SOME(9)}*(0.7+0.5*math.abs(math.sin({L}*2200)))", 1, f"{SOME(9)}*(0.7+0.5*math.abs(math.sin({L}*2200)))"]}}, (6, 14, 6))
def _(m):   # raio de 14 blocos de altura, com galhos
    p = [(0, 0, 0)]; r = m.r
    for k in range(9): p.append((float(r.uniform(-15, 15)), (k + 1) * 25, float(r.uniform(-15, 15))))
    m.curva("root", "miolo", p, 4.2, 5.4)
    for k in (2, 4, 6, 7): x, y, z = p[k]; a = r.uniform(0, TAU); q = (x + c(a) * 20, y - 14, z + s_(a) * 20); m.curva("root", "corpo", [(x, y, z), q, (q[0] + c(a + .7) * 13, q[1] - 15, q[2] + s_(a + .7) * 13)], 2.6, 1.4)
N_DRG = 12
@fx("dragao", {"root": {"scale": f"{NASCE(4)}*{SOME(4)}", "rotation": INC}, "queixo": {"rotation": [f"16+math.sin({L}*500)*14", 0, 0]}, **{f"s{k}": {"position": [f"math.sin({L}*330-{k * 42})*{min(9, 1.5 + k * .9):.1f}", f"math.cos({L}*280-{k * 36})*{min(7, 1 + k * .7):.1f}", 0]} for k in range(N_DRG)}}, (9, 5, 0))
def _(m):   # dragão oriental voando: 8 blocos de corpo
    cabeca_fera(m, "root", (0, 0, 0), 1.1)
    for s in (1, -1): m.curva("root", "miolo", [(s * 3, 7, 2), (s * 6, 12, 7), (s * 5, 17, 12), (s * 8, 20, 17)], 2, .8); m.curva("root", "miolo", [(s * 4, 0, -13), (s * 11, 2, -10), (s * 16, 0, -2), (s * 18, 3, 7)], 1, .5)
    for k in range(N_DRG):
        b = m.osso(f"s{k}", (0, 0, 8 + 10 * k)); t = 9.4 * (1 - k / (N_DRG + 2)) + 1.2; z = 11 + 10 * k; m.cubo(b, "corpo", (0, 1, z), (t, t, 11)).cubo(b, "miolo", (0, 1 + t * .62, z), (1.6, t * .55, 7), (-18, 0, 0))
        if k in (2, 7): [m.curva(b, "corpo", [(s * t * .4, 0, z), (s * (t * .4 + 5), -5, z + 2), (s * (t * .4 + 6), -10, z - 3)], 2.6, 1.6) for s in (1, -1)]
    [m.barra(f"s{N_DRG - 1}", "miolo", (0, 1, 8 + 10 * N_DRG), (x, y, 24 + 10 * N_DRG), 2.4) for x, y in ((0, 9), (6, 4), (-6, 4), (0, -4))]
@fx("perna", {"root": {"scale": f"{NASCE(6)}*{SOME(6)}", "rotation": INC}}, (4, 8, 3))
def _(m): m.cubo("root", "corpo", (0, 3, -4), (11, 6, 20)).cubo("root", "corpo", (0, 14, 2), (9, 18, 9)).cubo("root", "corpo", (0, 42, 2), (12, 40, 12)).cubo("root", "miolo", (0, 64, 2), (15, 5, 15), (0, 45, 0)); [m.cubo("root", "corpo", (-4.4 + 2.2 * i, 2.4, -15), (2, 4.4, 3.4)) for i in range(5)]; [m.cubo("root", "miolo", (x, 24 + 9 * i, y + 2), (3, 7, 3)) for i in range(4) for x, y, _ in aro(6.4, 3, i * .3)]
@fx("rosa", {"root": {"scale": f"{NASCE(5)}*{SOME(5)}", "rotation": INC}, "a": {"rotation": [0, f"{L}*50", 0]}, "b": {"rotation": [0, f"-{L}*70", 0]}}, (4, 2, 0))
def _(m):
    m.osso("a"); m.osso("b"); m.cubo("root", "miolo", (0, 3, 0), (6, 5, 6), (0, 45, 0))
    for o, n, r, i, h in (("a", 8, 11, 18, 1.4), ("b", 6, 6.4, 42, 3)):
        for k in range(n): b = m.osso(f"{o}{k}", (0, h, 0), o, (0, 360 / n * k, 0)); m.cubo(b, "corpo" if k % 2 else "miolo", (0, h, r), (6.4, .9, 9), (-i, 0, 0), (0, h, 2))
SOLIDAS = {"bloco", "destrocos"}
def gera():
    A = {}
    for n, m in PECAS.items():
        if n == "braco": ANIM[n]["root"]["scale"] = f"{SOME(10)}"
        m.salva(); A[f"animation.{NS}.fx.{n}"] = {"loop": True, "bones": ANIM[n]}; falta = set(ANIM[n]) - set(m.ossos); assert not falta, (n, falta)
    grava(f"{RP}/animations/pecas.animation.json", {"format_version": "1.8.0", "animations": A}); return list(PECAS)
if __name__ == "__main__": gera(); print({n: m.n() for n, m in PECAS.items()})
