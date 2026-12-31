"""Ferramentas de cabeça e corpo: cabelo, mechas, penas, segunda pele e as fases da regeneração.
MOVE[ident] = [(osso, força, atraso)] diz o que balança."""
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
def pele_corpo(m, cel, inf=.12, partes="cabdepf", rosto=True):
    """segunda pele no corpo todo (osso, músculo, cortes)"""
    membros(m); f = dict.fromkeys("nsewud", cel); m.caixa_("head", (-4, 24, -4), (8, 8, 8), {**f, "n": cel + "_rosto" if rosto else cel}, inf); m.caixa_("body", (-4, 12, -2), (8, 12, 4), {**f, "n": cel + "_peito", "s": cel + "_peito"}, inf)
    for o, x in (("rightArm", -8), ("leftArm", 4)): m.caixa_(o, (x, 12, -2), (4, 12, 4), dict.fromkeys("nsewud", cel + "_braco"), inf)
    for o, x in (("rightLeg", -3.9), ("leftLeg", -.1)): m.caixa_(o, (x, 0, -2), (4, 12, 4), dict.fromkeys("nsewud", cel + "_braco"), inf)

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
