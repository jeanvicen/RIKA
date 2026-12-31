"""Ferramentas de roupa: tecido em volta do corpo, gola, saia, capa, ombreira, cano e punho."""
from malha import *
from modelos_king import corpo
from modelos_cabecas import membros, anel, MOVE, V
S = 10
class Tela:
    def __init__(s, w, h, cor=None): s.w, s.h = w, h; s.im = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0) if cor is None else (*cor, 255)); s.d = ImageDraw.Draw(s.im)
    def _(s, p): return [int(x * S) for x in p]
    def r(s, x0, y0, x1, y1, c): s.d.rectangle([int(x0 * S), int(y0 * S), int(x1 * S) - 1, int(y1 * S) - 1], fill=(*c, 255) if c else (0, 0, 0, 0)); return s
    def p(s, pts, c, b=None): s.d.polygon([(x * S, y * S) for x, y in pts], fill=(*c, 255) if c else (0, 0, 0, 0)); b and s.l(pts + [pts[0]], b); return s
    def l(s, pts, c, w=.18): s.d.line([(x * S, y * S) for x, y in pts], fill=(*c, 255), width=max(1, int(w * S)), joint="curve"); return s
    def o(s, x, y, r, c, b=None): s.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(*c, 255) if c else None, outline=(*b, 255) if b else None, width=2); return s
    def costura(s, x0, y0, x1, y1, c): n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2.4); [s.l([(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n), (x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (i + .5) / n)], c, .1) for i in range(n)]; return s
    def arr(s, sd=0, couro=False):
        a = np.asarray(s.im, float).copy(); h, w = a.shape[:2]; u, v = uvg(h, w); y, x = np.mgrid[0:h, 0:w]; n = ruido(h, w, sd, 5); dob = np.sin(u * 7 + n * 6 + v * 3) * .5 + .5; k = .9 + (n - .5) * .22 + (dob - .5) * .13 + (0 if couro else (((x + y) % 2) * 2 - 1) * .018); k *= 1 - .3 * np.clip(np.abs(u - .5) * 2 - .72, 0, 1) - .22 * np.clip(v - .82, 0, 1) * 3
        if couro: k += .16 * np.exp(-((u - .32) / .16) ** 2)
        a[..., :3] = np.clip(a[..., :3] * k[..., None], 0, 255); return a.astype("uint8")
def clar(c, k): return tuple(int(min(255, max(0, x * k))) for x in c)
def traje(ident, cel, extra=None, couro=(), move=None):
    """cel: frente, costas, lado (corpo) · braco/braco_f · perna/perna_f (telas). extra(m) põe o volume"""
    a = Atlas(512); [a.poe(k, t.arr(i * 7 + len(ident), k in couro) if isinstance(t, Tela) else t) for i, (k, t) in enumerate(cel.items())]; a.poe("ouro", metal(40, 60, (240, 192, 84), 3)) if "ouro" not in cel else None; a.poe("prata", metal(40, 60, (206, 212, 224), 4)); a.salva("nj7p/roupa_" + ident); m = Modelo("nj7p.roupa_" + ident, a, (5, 5, 1.5)); corpo(m); membros(m)
    top = cel.get("topo") is not None; m.caixa_("body", (-4, 12, -2), (8, 12, 4), dict(n="frente", s="costas", e="lado", w="lado", u="topo" if top else None), .3)
    for o, x, fora in (("rightArm", -8, "e"), ("leftArm", 4, "w")): f = dict.fromkeys("nsew", "braco"); f[fora] = "braco_f" if "braco_f" in cel else "braco"; m.caixa_(o, (x, 12, -2), (4, 12, 4), f, .28)
    for o, x, fora in (("rightLeg", -3.9, "e"), ("leftLeg", -.1, "w")): f = dict.fromkeys("nsew", "perna"); f[fora] = "perna_f" if "perna_f" in cel else "perna"; m.caixa_(o, (x, 0, -2), (4, 12, 4), f, .26 if o == "rightLeg" else .24)
    if extra: extra(m)
    return m.salva()
def tubo_corpo(m, y, cel, w=.5, inf=.45, o="body", c=(0, 0), rx=4, rz=2, inc=0):
    sg = lambda x, p: math.copysign(abs(x) ** p, x); m.tubo(o, [[c[0] + (rx + inf) * sg(cos(t), .4), y + inc * cos(t), c[1] + (rz + inf) * sg(sen(t), .4)] for t in np.linspace(0, 2 * PI, 33)], w, cel, 6, (5, 1), True)
def gola(m, cel, h=2, ab=.7, r=3.5, y=23.6, aberta=1.1):
    T = np.linspace(-PI / 2 + aberta / 2, 3 * PI / 2 - aberta / 2, 22); m.grade("body", [[[(r + k * ab) * cos(t) * 1.12, y + h * k, (r + k * ab) * sen(t) * .86] for k in (0, .5, 1)] for t in T], cel, rep=(3, 1)); m.tubo("body", [[(r + ab) * cos(t) * 1.12, y + h, (r + ab) * sen(t) * .86] for t in T], .22, cel, 5)
def saia(m, cel, y0, y1, r0, r1, borda=None, n=30, preg=.35):
    on = lambda t, r: 0; m.torno("waist", [(r0, y0), (r0 + (r1 - r0) * .55, (y0 + y1) / 2 + .4), (r1, y1)], cel, (0, 0, 0), "y", n, (4, 1), (1, .72)); borda and m.tubo("waist", [[r1 * cos(t), y1, r1 * .72 * sen(t)] for t in np.linspace(0, 2 * PI, n + 1)], .24, borda, 5, (6, 1), True)
def capa(m, cel, y0, y1, l0, l1, n=4, borda=None, z=2.7, forca=3):
    for k in range(n):
        ya, yb = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n; b = f"capa{k}"; m.osso(b, (0, ya, z + k * .3), f"capa{k-1}" if k else "body"); f = lambda u, v: [(l0 + (l1 - l0) * (k + v) / n) * u, ya + (yb - ya) * v, z + (k + v) * .35 + .5 * (k + v) / n * sen(u * 10)]; m.grade(b, [[f(u, v) for v in (0, .5, 1)] for u in np.linspace(-1, 1, 17)], f"{cel}{k}" if f"{cel}{k}" in m.a.c else cel); MOVE.setdefault(m.id, []).append((b, forca if k else forca * 1.4, k)); borda and k == n - 1 and m.tubo(b, [f(u, 1) for u in np.linspace(-1, 1, 17)], .3, borda, 5)
def ombreira(m, cel, y=24, r=3, borda="ouro"):
    for o, x in (("rightArm", -6.4), ("leftArm", 6.4)): m.torno(o, [(r, y - 3.4), (r * 1.06, y - 2), (r * .8, y + .2), (.05, y + 1.1)], cel, (x, 0, 0), "y", 14, (2, 1), (1, 1.02)); anel(m, o, (x, y - 3.3, 0), r, .28, borda, n=18)
def cano(m, cel, y0, y1, r=2.7, borda=None):
    for o, x in (("rightLeg", -1.95), ("leftLeg", 1.95)): m.torno(o, [(r * .98, y0), (r, (y0 + y1) / 2), (r * 1.08, y1)], cel, (x, 0, 0), "y", 14, (2, 1), (1, 1.04)); borda and anel(m, o, (x, y1, 0), r * 1.08, .26, borda, n=18)
def punho_(m, cel, y0, y1, r=2.75, borda=None):
    for o, x in (("rightArm", -6), ("leftArm", 6)): m.torno(o, [(r * .94, y0), (r, (y0 + y1) / 2), (r * 1.06, y1)], cel, (x, 0, 0), "y", 14, (2, 1), (1, 1.04)); borda and anel(m, o, (x, y1, 0), r * 1.06, .22, borda, n=18)
def laco(m, cel, y, z, t=1.6, o="body"):
    for s in (1, -1): m.tubo(o, [[0, y, z], [s * t * .7, y + t * .5, z - .2], [s * t * 1.4, y + t * .3, z], [s * t * 1.2, y - t * .4, z], [0, y, z]], [.15, .5, .55, .45, .15], cel, 6, chato=.6, sobe=(0, 0, 1)); m.tubo(o, [[0, y, z], [s * t * .5, y - t, z - .1], [s * t * .7, y - t * 1.9, z]], [.3, .5, .3], cel, 5, chato=.4, sobe=(0, 0, 1))
    m.esfera(o, .55, cel, (0, y, z - .2), 8, 6)
def botao(m, L, cel="ouro", r=.36): [m.esfera("body", r, cel, (x, y, -2.45), 8, 5, estica=(1, 1, .5)) for x, y in L]
B, PT, OURO = (244, 242, 236), (34, 32, 40), (230, 180, 74)

def par(cor, sombra=None): return clar(cor, .72) if sombra is None else sombra
