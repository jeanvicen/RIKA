"""Peças de efeito que todos os Pecados dividem: pedra, impacto, rachadura, pilar, cortes, flecha, sol, chamas, clone e cúpula. Todas leem os atlas magia_<cor>."""
from malha import *
from modelos_merlin import disco, atlas_magia
V = lambda *a: np.array(a, float)

def base(nome, A, caixa, y=0): m = Modelo("nj7p." + nome, A, caixa); m.osso("root"); m.osso("pose", (0, y, 0), "root"); return m
def destrocos(A):
    m = base("destrocos", A, (14, 12, 3)); g = np.random.default_rng(3)
    for i in range(22): m.osso(f"d{i}", (0, 0, 0), "pose"); m.rocha(f"d{i}", 1.1 + g.random() ** 2 * 3.4, ("cristal", "nebula", "luz", "casca")[i % 4], sd=i, seg=6, an=4)
    return m.salva()
def rocha(A): m = base("rocha", A, (3, 3, .5), 8); m.rocha("pose", 8, "cristal", (0, 8, 0), 5, 11, 7, bruto=.3); [m.rocha("pose", 2.6, "nebula", (7 * cos(i * 1.3), 8 + 5 * sen(i * 2.1), 7 * sen(i * 1.3)), 20 + i, 6, 4) for i in range(5)]; return m.salva()
def espinhos(A):
    m = base("espinhos", A, (7, 8, 2)); g = np.random.default_rng(12)
    for k, (n, r, h, w) in enumerate(((1, 0, 74, 7), (5, 8, 48, 5), (7, 15, 27, 3.6), (9, 21, 12, 2.8))):
        m.osso(f"anel{k}", (0, 0, 0), "pose")
        for i in range(n): t = 2 * PI * i / n + k * .7; b = V(r * cos(t), -3, r * sen(t)); a = h * (.75 + .5 * g.random()); q = V(cos(t) * a * .32 * (k > 0), a, sen(t) * a * .32 * (k > 0) - a * .12); m.cristal(f"anel{k}", b, b + q, w, "cristal" if (i + k) % 2 else "casca", 5, .35); m.cristal(f"anel{k}", b + q * .1, b + q * .55 + V(w, 0, w), w * .45, "nebula", 4, .3)
    for i in range(10): t = i * .63; m.rocha("anel3", 2 + g.random() * 2, "nebula", (24 * cos(t), .5, 24 * sen(t)), i, 6, 4)
    return m.salva()
def punho(A):
    m = base("punho", A, (5, 6, 2)); q = "pose"; m.tubo(q, [[0, -6, 5], [0, 6, 4], [0, 14, 2], [0, 20, 0]], [9, 7, 6.6, 8], "cristal", 9, (2, 1), facetas=True); m.rocha(q, 11, "cristal", (0, 26, -1), 7, 10, 6, (1, .86, .8), .16)
    for i in range(4): x = -7.2 + i * 4.8; m.tubo(q, [[x, 32, -4], [x, 32.5, -9], [x, 28, -12.5], [x, 22.5, -12], [x, 20.5, -8]], [2.5, 2.7, 2.7, 2.5, 2], "casca" if i % 2 else "cristal", 7, facetas=True)
    m.tubo(q, [[9.5, 26, -2], [10, 22, -8], [5, 20.5, -14], [-1, 21, -15]], [2.6, 2.9, 2.6, 1.8], "nebula", 7, facetas=True); g = np.random.default_rng(1)
    for i in range(12): t = i * .52; m.rocha(q, 2 + g.random() * 2.4, "nebula", (12 * cos(t), .5, 5 + 9 * sen(t)), i, 6, 4)
    return m.salva()
def muro(A):
    m = base("muro", A, (4, 5, 1.5)); g = np.random.default_rng(6)
    for i in range(6): x = -17 + i * 6.8; h = 34 + g.random() * 16; m.tubo("pose", [[x, -4, g.random() * 3], [x + g.random() * 2 - 1, h * .6, g.random() * 3], [x, h, 0]], [4.8, 5, 3 + g.random() * 1.6], ("cristal", "casca", "nebula")[i % 3], 6, facetas=True); m.rocha("pose", 3.4, "nebula", (x, 1, -5), i, 6, 4)
    return m.salva()
def impacto(A):
    m = base("impacto", A, (12, 8, 2)); m.osso("saia", (0, 0, 0), "pose"); m.torno("saia", [(40, 0), (50, 3), (60, 14), (64, 24)], "fluxo", (0, 0, 0), "y", 28, (3, 1)); m.osso("domo", (0, 0, 0), "pose"); m.torno("domo", [(44, 0), (42, 14), (33, 28), (18, 38), (.1, 42)], "casca", (0, 0, 0), "y", 24, (3, 2)); m.osso("lancas", (0, 0, 0), "pose"); g = np.random.default_rng(2)
    for i in range(18): t = 2 * PI * i / 18; h = .15 + .8 * g.random(); q = V(cos(t), h, sen(t)); m.cristal("lancas", q * 12, q * (44 + 26 * g.random()), 1.7, "nucleo" if i % 3 else "luz", 4, .2)
    m.osso("aro", (0, 0, 0), "pose"); m.tubo("aro", [[56 * cos(t), 2, 56 * sen(t)] for t in np.linspace(0, 2 * PI, 41)], 1.5, "luz", 6, (6, 1), True, 1.4); return m.salva()
def rachadura(A): m = base("rachadura", A, (12, 2, 0)); m.R = 24; disco(m, "pose", 0, 24, .4, "c", 36); return m.salva()
def racha_tex(R, cor, claro, sd=7):
    S = 3; T = R * S; m = Image.new("L", (T, T), 0); b = Image.new("L", (T, T), 0); d, e = ImageDraw.Draw(m), ImageDraw.Draw(b); g = np.random.default_rng(sd); c = T / 2
    def ramo(x, y, a, w, n):
        for _ in range(n):
            a += (g.random() - .5) * .95; l = T * .035 * (.6 + g.random()); X, Y = x + cos(a) * l, y + sen(a) * l
            if math.hypot(X - c, Y - c) > c * .96: return
            d.line([x, y, X, Y], fill=255, width=max(2, int(w))); e.line([x, y, X, Y], fill=255, width=max(4, int(w * 2.6))); e.ellipse([X - w, Y - w, X + w, Y + w], fill=255); x, y, w = X, Y, w * .92
            if g.random() < .3 and w > 3: ramo(x, y, a + (1 if g.random() < .5 else -1) * (.5 + g.random() * .6), w * .62, n // 2)
    for i in range(11): ramo(c, c, 2 * PI * i / 11 + g.random() * .4, T * .021, 17)
    d.ellipse([c - T * .03, c - T * .03, c + T * .03, c + T * .03], fill=255); k = np.asarray(m.resize((R, R), Image.LANCZOS), float) / 255; q = np.asarray(b.resize((R, R), Image.LANCZOS), float) / 255; y, x = np.mgrid[0:R, 0:R]; r = np.hypot(x - R / 2, y - R / 2) / (R / 2)
    a = mistura(claro, cor, r * 1.25); a = np.where(k[..., None] > .4, a, np.array(cor) * .16); return rgba(a, np.where(k > .4, LUZ, np.where(q > .4, 255, 0)))
def pilar(A):
    m = base("pilar", A, (6, 24, 10)); H = 330; m.osso("fora", (0, 0, 0), "pose"); m.torno("fora", [(13, 0), (9.5, 14), (9, 60), (9, H)], "fluxo", (0, 0, 0), "y", 18, (2, 9)); m.osso("dentro", (0, 0, 0), "pose"); m.torno("dentro", [(8, 0), (5.6, 16), (5, H)], "nucleo", (0, 0, 0), "y", 12); m.osso("fitas", (0, 0, 0), "pose")
    for k in range(3): m.tubo("fitas", [[13 * cos(k * 2.094 + t * 14), t * H * .75, 13 * sen(k * 2.094 + t * 14)] for t in np.linspace(0, 1, 70)], [1.2 * sen(PI * j / 69) + .05 for j in range(70)], "luz", 4)
    m.osso("pe", (0, 0, 0), "pose"); m.torno("pe", [(14, 0), (20, 4), (28, 13)], "fluxo", (0, 0, 0), "y", 22, (2, 1)); m.tubo("pe", [[22 * cos(t), 1, 22 * sen(t)] for t in np.linspace(0, 2 * PI, 33)], 1.1, "luz", 6, fecha=True); return m.salva()
def lua(m, osso, R, larg, abre, cel, y=0, z=0, gr=.5, n=22):
    """lâmina em meia-lua no plano xz, de costas para a origem, ponta fina"""
    for s in (1, -1):
        G = []
        for i in range(n): t = -abre + 2 * abre * i / (n - 1); w = larg * max(.0, cos(t / abre * PI / 2)) ** .8 + .02; f = lambda r: [r * sen(t), y, z - r * cos(t) + R * .55]; a, b, c = f(R), f(R - w * .45), f(R - w); b[1] += s * gr * w / larg; G.append([a, b, c])
        m.grade(osso, G, cel, facetas=False, fora=(0, y - s * 30, z), rep=(2, 1))
def corte(A):
    m = base("corte", A, (5, 5, .5), 8); m.osso("lua", (0, 8, 0), "pose"); lua(m, "lua", 17, 6.4, 1.32, "luz", 8, 0, .9); lua(m, "lua", 17.4, 3, 1.26, "nucleo", 8, -.2, 1.25); m.osso("eco", (0, 8, 0), "pose"); lua(m, "eco", 15.5, 3.4, 1.15, "fluxo", 8, 4.5, .3); lua(m, "eco", 14.5, 2.2, .95, "fluxo", 8, 8.5, .2); g = np.random.default_rng(4)
    for i in range(9): t = -1.1 + i * .275; b = V(17 * sen(t), 8, -17 * cos(t) + 9.3); m.cristal("eco", b, b + V(sen(t) * 2, (g.random() - .5) * 4, 7 + g.random() * 6), .5, "nucleo", 4, .2)
    return m.salva()
def garras(A):
    m = base("garras", A, (4, 4, 1), 12); m.osso("lua", (0, 12, 0), "pose")
    for k, (r, w) in enumerate(((11, 2.4), (13, 3.2), (12, 2.8), (9.5, 2))): m.osso(f"g{k}", (0, 12, 0), "lua", ((k - 1.5) * 13, 0, 0)); lua(m, f"g{k}", r, w, 1.35, "luz", 12 + (k - 1.5) * 1.6, 0, .6); lua(m, f"g{k}", r + .3, w * .45, 1.25, "nucleo", 12 + (k - 1.5) * 1.6, -.1, .85)
    return m.salva()
def flecha(A):
    m = base("flecha", A, (3, 2, .5), 8); O = (0, 8, 0); q = "pose"; m.torno(q, [(.5, 12), (.62, 0), (.5, -10)], "nucleo", O, "z", 8); m.lamina(q, [(-8, 2.6, .5), (-9.5, 2, .7), (-20, .02, .02)], "nucleo", O); m.lamina(q, [(-9, .6, 1.8), (-18, .02, .02)], "luz", O); m.osso("fitas", O, q)
    for k in range(3): a = k * 2.094; m.grade(q, [[[cos(a) * r, 8 + sen(a) * r, z + (r > 1) * 2.4] for r in (.4, 3.2)] for z in (6, 9, 12.5)], "luz"); m.tubo("fitas", [[1.9 * (1 - j / 26) * cos(j * .55 + a), 8 + 1.9 * (1 - j / 26) * sen(j * .55 + a), -7 + j] for j in range(26)], [.28 * sen(PI * j / 25) + .02 for j in range(26)], "luz", 4)
    return m.salva()
def sol(A):
    m = base("sol", A, (8, 8, 0)); m.osso("nuc", (0, 0, 0), "pose"); m.esfera("nuc", 14, "nucleo", seg=24, an=14); m.osso("pele", (0, 0, 0), "pose"); m.esfera("pele", 16, "fluxo", seg=22, an=12, rep=(2, 2)); m.osso("casca", (0, 0, 0), "pose"); m.esfera("casca", 18, "fluxo", seg=20, an=10, rep=(1, 1)); m.osso("arcos", (0, 0, 0), "pose"); g = np.random.default_rng(8)
    for i in range(12):   # protuberâncias
        h = 1 - 2 * (i + .5) / 12; r = math.sqrt(1 - h * h); a = i * 2.4; n = V(r * cos(a), h, r * sen(a)); t = np.cross(n, [.3, 1, .2]); t /= np.linalg.norm(t); s = 4 + 4 * g.random(); m.tubo("arcos", [n * (15 + s * 1.7 * sen(PI * k)) + t * s * cos(PI * k) for k in np.linspace(0, 1, 13)], [.5 + 1.1 * sen(PI * k) for k in np.linspace(0, 1, 13)], "luz", 6)
    m.osso("raios", (0, 0, 0), "pose")
    for i in range(26): h = 1 - 2 * (i + .5) / 26; r = math.sqrt(1 - h * h); a = i * 2.4; n = V(r * cos(a), h, r * sen(a)); m.cristal("raios", n * 15, n * (22 + 9 * g.random()), 1.5, "luz", 4, .15)
    return m.salva()
def chamas(A):
    m = base("chamas", A, (4, 5, 1.5)); g = np.random.default_rng(10)
    for i in range(9):
        a = i * 2.4; r = 0 if i == 0 else 4 + 5 * g.random(); h = 40 if i == 0 else 18 + 16 * g.random(); w = 5 if i == 0 else 2.6 + 1.6 * g.random(); b = f"f{i}"; m.osso(b, (r * cos(a), 0, r * sen(a)), "pose"); C = [[r * cos(a) + 2.6 * sen(k * 5 + i) * k, h * k - 1, r * sen(a) + 2.6 * cos(k * 5 + i) * k] for k in np.linspace(0, 1, 11)]; P = lambda s: [s * w * (.55 + 1.2 * k - 1.72 * k * k) + .03 for k in np.linspace(0, 1, 11)]
        m.tubo(b, C, P(1), "luz", 7); m.tubo(b, [[x, y * .74 + .2, z - w * .5] for x, y, z in C], P(.55), "nucleo", 6)
    return m.salva()
def clone(A):
    m = base("clone", A, (3, 3, 1)); C = lambda o, a, b, i=0, c="nebula": m.caixa_(o, a, b, dict.fromkeys("nsewud", c), i); m.osso("corpo", (0, 24, 0), "pose"); C("corpo", (-4, 12, -2), (8, 12, 4)); m.osso("cabeca", (0, 24, 0), "corpo"); C("cabeca", (-4, 24, -4), (8, 8, 8)); m.osso("bd", (-5, 22, 0), "corpo", (-62, 0, 0)); C("bd", (-8, 12, -2), (4, 12, 4)); m.osso("be", (5, 22, 0), "corpo", (14, 0, -8)); C("be", (4, 12, -2), (4, 12, 4)); m.osso("pd", (-1.9, 12, 0), "pose", (-14, 0, 0)); C("pd", (-3.9, 0, -2), (4, 12, 4)); m.osso("pe_", (1.9, 12, 0), "pose", (16, 0, 0)); C("pe_", (-.1, 0, -2), (4, 12, 4))
    for s in (1, -1): m.esfera("cabeca", .8, "nucleo", (s * 2, 27.6, -4.1), 8, 6, estica=(1.3, .7, .5))
    g = np.random.default_rng(3)
    for i in range(16): t = i * .4; b = V(3.6 * cos(t), 31.4 + (i % 2) * .4, 3.6 * sen(t)); m.cristal("cabeca", b, b + V(cos(t) * 3, 2.4 + g.random() * 2.4, sen(t) * 3 + .8), 1.3, "luz", 4, .25)
    m.tubo("bd", [[-6, 12.4, -3], [-6, 12.4, 3]], .7, "ouro", 6); m.lamina("bd", [(-3, 1.4, .4), (-18, 1.2, .35), (-24, .02, .02)], "nucleo", (-6, 12.4, 0)); return m.salva()
def cupula(A):
    m = base("cupula", A, (12, 8, 2)); R = 82; m.osso("casca", (0, 0, 0), "pose"); m.torno("casca", [(R * cos(a), R * sen(a)) for a in np.linspace(0, PI / 2 - .001, 9)], "trama", (0, 0, 0), "y", 28, (4, 2)); m.osso("costelas", (0, 0, 0), "pose")
    for k in range(6): t = k * PI / 3; m.tubo("costelas", [[R * cos(a) * cos(t), R * sen(a), R * cos(a) * sen(t)] for a in np.linspace(0, PI / 2, 15)], [.9 - .05 * j for j in range(15)], "luz", 5)
    m.tubo("costelas", [[R * cos(t), .8, R * sen(t)] for t in np.linspace(0, 2 * PI, 49)], 1.4, "ouro", 6, (8, 1), True); m.osso("anel", (0, 60, 0), "pose"); m.tubo("anel", [[60 * cos(t), 58, 60 * sen(t)] for t in np.linspace(0, 2 * PI, 41)], .9, "luz", 5, fecha=True); return m.salva()

def trapos(A):   # tiras de roupa que estouram e caem
    m = base("trapos", A, (8, 7, 2)); g = np.random.default_rng(21)
    for i in range(18):
        b = f"d{i}"; a = i * 2.4; c = V(4 * cos(a), 14 + 10 * g.random(), 3 * sen(a)); m.osso(b, tuple(c), "pose"); w, h = 1 + g.random() * 1.6, 2.4 + g.random() * 3; m.grade(b, [[c + V(w * (u - .5) * (1 - .5 * v), h * (.5 - v), .5 * sen(v * 5 + i)) for v in np.linspace(0, 1, 5)] for u in (0, .5, 1)], ("casca", "nebula")[i % 2])
    return m.salva()
def membros(A):  # ossos que saltam e voltam para o corpo
    m = base("membros", A, (6, 6, 1.5))
    for i in range(9): b = f"d{i}"; c = V(0, 14 + (i % 3) * 4, 0); m.osso(b, tuple(c), "pose"); m.tubo(b, [c + V(0, -3, 0), c + V(0, -2.2, 0), c + V(0, 2.2, 0), c + V(0, 3, 0)], [1.1, .6, .6, 1.1], "luz", 7); [m.esfera(b, .85, "luz", tuple(c + V(s * .7, y, 0)), 7, 5) for s in (1, -1) for y in (-3, 3)]
    return m.salva()
PECAS = (trapos, membros, destrocos, rocha, espinhos, punho, muro, impacto, pilar, corte, garras, flecha, sol, chamas, clone, cupula)
RACHAS = (((178, 60, 255), (250, 220, 255)), ((255, 90, 10), (255, 236, 140)), ((70, 50, 36), (120, 92, 66)), ((92, 14, 150), (206, 120, 255)), ((255, 206, 110), (255, 252, 230)), ((255, 60, 160), (255, 220, 240)), ((200, 10, 40), (255, 150, 150)))
def gera():
    A = atlas_magia("sangue"); q = {f.__name__: f(A) for f in PECAS}
    for i, (c, l) in enumerate(RACHAS): C = Atlas(256); C.poe("c", racha_tex(256, c, l, 7 + i)); C.salva(f"nj7p/rachadura{i}")
    q["rachadura"] = rachadura(C); return q
if __name__ == "__main__": print(gera())
