"""Oficina do Besouro-Serra: textura por peça (com chanfro), modelos de cubos e a serra que gira."""
import json, math, os, shutil
import numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
BP, RP = RAIZ + "/Motosserra_NJ_BP", RAIZ + "/Motosserra_NJ_RP"
N = "njserra"; VERSAO = [1, 0, 0]; SAIDA = RAIZ + "/arquivos/Besouro-Serra-NJ-v1.0.0.mcaddon"
def grava(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
R = np.random.default_rng(77); ESC = 4; BRILHA = 24   # alfa baixo = brilha no escuro
def ruido(h, w, f=1): a = R.random((math.ceil(h / f), math.ceil(w / f))); return np.kron(a, np.ones((f, f)))[:h, :w]
def mescla(a, b, t): t = np.clip(t, 0, 1)[..., None]; return np.array(a, float) * (1 - t) + np.array(b, float) * t
def grad(h, w): return np.repeat(np.linspace(0, 1, h)[:, None], w, 1)
def esmalte(a, b, c):   # casco polido: degradê, reflexo em faixa e poeira fina
    def f(h, w):
        im = mescla(b, a, grad(h, w) * .9 + ruido(h, w) * .14); x = np.linspace(0, 1, w)[None]; y = np.linspace(0, 1, h)[:, None]
        g = np.exp(-((x * .55 + y - .34) / .10) ** 2) * .55; return im * (1 - g[..., None]) + np.array(c, float) * g[..., None]
    return f
def metal(a, b, risco=.3):
    def f(h, w): return mescla(a, b, ruido(h, w) * .25 + np.repeat(R.random((h, 1)), w, 1) * risco + .35 * (1 - grad(h, w)))
    return f
def luz(a, b):
    def f(h, w): y = abs(np.linspace(-1, 1, h))[:, None]; x = abs(np.linspace(-1, 1, w))[None]; return mescla(b, a, np.maximum(x, y) ** 1.6 * .9 + ruido(h, w) * .1)
    f.brilha = True; return f
def pelo(a, b):
    def f(h, w): return mescla(a, b, np.repeat(R.random((1, w)), h, 0) * .5 + ruido(h, w) * .35 + .25 * (1 - grad(h, w)))
    return f
def trinca(base, cor):
    def f(h, w):
        im = np.dstack([base(h, w), np.full((h, w), 255.)])
        for _ in range(max(1, h * w // 70)):
            x, y = R.integers(w), R.integers(h)
            for _ in range(R.integers(3, 5 + h // 2)):
                im[y % h, x % w] = [*cor, BRILHA]; y += 1; x += R.integers(-1, 2)
        return im
    return f
def teia(cor):   # asa fina: nervuras com vão
    def f(h, w):
        im = np.zeros((h, w, 4)); y, x = np.mgrid[:h, :w]; v = ((x * 2 + y) % 11 < 1.2) | ((y - x // 2) % 9 < 1.2) | (x < 1) | (y < 1) | (x > w - 2) | (y > h - 2)
        im[v] = [*cor, BRILHA]; p = ~v & ((x + y) % 2 == 0); im[p] = [*(np.array(cor) * .62), 90]; return im
    f.cru = True; return f
MAT = {
 "casco": esmalte((8, 54, 62), (24, 124, 130), (176, 240, 232)), "casco2": esmalte((6, 36, 44), (16, 82, 92), (120, 200, 200)),
 "noite": trinca(esmalte((10, 16, 22), (30, 46, 56), (110, 140, 150)), (255, 92, 40)), "noite2": esmalte((8, 12, 16), (26, 36, 44), (90, 120, 130)),
 "cobre": metal((134, 66, 28), (232, 146, 84)), "grafite": metal((24, 26, 30), (58, 62, 68)), "junta": metal((16, 18, 20), (36, 40, 44)), "aco": metal((120, 128, 136), (214, 222, 228), .45),
 "barra": metal((88, 96, 104), (176, 186, 194), .5), "dente": metal((196, 204, 210), (252, 254, 255), .2), "elo": metal((20, 20, 24), (62, 62, 70)),
 "ambar": luz((255, 150, 24), (255, 240, 160)), "seiva": luz((206, 22, 16), (255, 120, 60)), "asa": teia((255, 196, 96)), "asa2": teia((255, 96, 48)), "preto": metal((8, 8, 10), (22, 22, 26)),
 "fogo": luz((240, 74, 10), (255, 216, 90)), "brasa": trinca(metal((60, 18, 10), (120, 40, 18)), (255, 170, 50)), "olhofogo": luz((255, 240, 180), (255, 255, 255)),
 "pelo": pelo((62, 34, 22), (124, 74, 44)), "pelo2": pelo((88, 52, 32), (158, 104, 66)), "garra": metal((206, 190, 160), (244, 234, 210), .2), "boca": metal((90, 14, 20), (150, 34, 40)),
 "mata": pelo((28, 70, 30), (74, 140, 52)), "folha": pelo((52, 120, 40), (136, 196, 72)), "pele": metal((120, 76, 50), (158, 104, 70), .1), "madeira": pelo((72, 46, 28), (132, 90, 54)),
 "escama": esmalte((18, 92, 120), (60, 190, 196), (220, 255, 250)), "agua": luz((28, 130, 190), (170, 244, 255)), "cabelo": pelo((16, 40, 50), (36, 86, 96)), "perola": metal((206, 226, 226), (250, 255, 255), .1),
 "ouro": metal((196, 130, 20), (255, 222, 110), .3), "ouroluz": luz((255, 176, 30), (255, 250, 200)), "vento": teia((206, 226, 206)), "gorro": pelo((150, 18, 20), (214, 44, 36)),
 "ferrugem": metal((96, 44, 24), (170, 88, 48)), "ferro": metal((70, 74, 80), (138, 144, 150)), "amarelo": metal((190, 140, 16), (246, 200, 50), .2), "louva": esmalte((70, 104, 24), (150, 186, 60), (236, 250, 190)), "roxo": esmalte((52, 24, 62), (112, 62, 130), (220, 180, 240)),
}
CHATO = {"ambar", "seiva", "fogo", "olhofogo", "agua", "ouroluz", "pelo", "pelo2", "mata", "folha", "cabelo", "gorro", "pele"}
class Atlas:
    """guarda cada retalho uma vez; modelos que usam a mesma medida dividem a textura"""
    def __init__(s, nome, L=512, A=512): s.nome, s.L, s.A, s.p, s.x, s.y, s.alt = nome, L, A, {}, 0, 0, 0; s.im = np.zeros((A, L, 4))
    def pega(s, mat, w, h, v=0):
        w, h = max(1, min(128, w)), max(1, min(128, h)); k = (mat, w, h, v)
        if k not in s.p:
            if s.x + w > s.L: s.x = 0; s.y += s.alt; s.alt = 0
            assert s.y + h <= s.A, f"atlas {s.nome} cheio"
            f = MAT[mat]; im = f(h, w)
            if im.shape[2] == 3: im = np.dstack([im, np.full((h, w), float(BRILHA if getattr(f, "brilha", 0) else 255))])
            if not getattr(f, "cru", 0) and mat not in CHATO and min(w, h) > 3:   # chanfro: quina de cima clara, de baixo escura
                op = im[..., 3] > 200
                for sl, k2 in (((slice(0, 1), slice(None)), 1.45), ((slice(None), slice(0, 1)), 1.2), ((slice(-1, None), slice(None)), .5), ((slice(None), slice(-1, None)), .66)): im[sl][..., :3] = np.where(op[sl][..., None], im[sl][..., :3] * k2 + (14 if k2 > 1 else 0), im[sl][..., :3])
            s.im[s.y:s.y + h, s.x:s.x + w] = im.clip(0, 255); s.p[k] = (s.x, s.y); s.x += w; s.alt = max(s.alt, h)
        return {"uv": list(s.p[k]), "uv_size": [w, h]}
    def salva(s): p = f"{RP}/textures/{N}/{s.nome}.png"; os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray(s.im.astype("uint8")).save(p, optimize=True)
def arr(v): return [round(float(x), 3) for x in v]
class Modelo:
    JOG = (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("leftArm", (5, 22, 0), "body"), ("rightLeg", (-1.9, 12, 0), "root"), ("leftLeg", (1.9, 12, 0), "root"))
    def __init__(s, nome, atlas, jogador=False, caixa=(4, 4, 1.5)):
        s.nome, s.at, s.caixa, s.o, s.esc = nome, atlas, caixa, {}, ESC; s.serras = {}; s.discos = {}
        if jogador: [s.osso(*b) for b in s.JOG]
        else: s.osso("root", (0, 0, 0))
    def osso(s, n, piv, pai=None, rot=None):
        s.o[n] = {"name": n, "pivot": arr(piv), "cubes": []}
        if pai: s.o[n]["parent"] = pai
        if rot and any(rot): s.o[n]["rotation"] = arr(rot)
        return n
    def cubo(s, osso, mat, c, t, rot=None, piv=None, inf=0):
        w, h, d = t; e = s.esc; q = lambda a: max(1, round(a * e)); f = {}
        for k, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)): f[k] = s.at.pega(mat, q(a), q(b))
        u = {"origin": arr([c[i] - t[i] / 2 for i in range(3)]), "size": arr(t), "uv": f}
        if inf: u["inflate"] = inf
        if rot and any(rot): u["rotation"] = arr(rot); u["pivot"] = arr(piv or c)
        s.o[osso]["cubes"].append(u)
    def viga(s, osso, mat, a, b, g, g2=None, folga=.3):
        """cubo esticado de a até b; g = grossura"""
        d = [b[i] - a[i] for i in range(3)]; c = math.sqrt(sum(x * x for x in d)) or .01; h = math.degrees(math.atan2(math.hypot(d[0], d[2]), d[1])); y = math.degrees(math.atan2(d[0], d[2]))
        m = [(a[i] + b[i]) / 2 for i in range(3)]; s.cubo(osso, mat, m, (g, c + g * folga, g2 or g), (-h, y, 0))
    def curva(s, osso, mat, pts, g0, g1):
        for i in range(len(pts) - 1): t = i / max(1, len(pts) - 2); g = g0 + (g1 - g0) * t; s.viga(osso, mat, pts[i], pts[i + 1], round(g, 2))
    def serra(s, nome, pai, piv, rot, n=6, P=2., k=3, esp=.8, corpo="barra", motor=True):
        """barra ao longo de +Y a partir de piv, gume em -Z. A corrente anda: fileiras deslizam um passo e recomeçam, a ponta gira."""
        r = P * k / math.pi; x, y, z = piv; L = n * P; s.osso(nome, piv, pai, rot); s.serras[nome] = (P, k)
        s.cubo(nome, corpo, (x, y + L / 2, z), (esp, L, r * 1.75)); s.cubo(nome, corpo, (x, y + L + r * .3, z), (esp, r * 1.1, r * 1.25)); s.cubo(nome, "grafite", (x, y + L * .5, z), (esp + .12, L * .62, r * .35)); s.cubo(nome, "cobre", (x, y + L, z), (esp + .25, r * .6, r * .6), (45, 0, 0))
        if motor: s.cubo(nome, "cobre", (x, y + .2, z), (esp + 1.1, P * 1.5, r * 2.5)); s.cubo(nome, "grafite", (x, y + .2, z), (esp + 1.5, P * .8, r * 1.5)); s.cubo(nome, "ambar", (x, y + P * .75, z), (esp + 1.2, .35, r * 1.3))
        def elo(o, yy, zz, ang=0):
            pv = (x, y + L, z); lado = -1 if zz < 0 or o.endswith("n") else 1
            s.cubo(o, "elo", (x, yy, z + zz), (esp * .8, P * .96, .55), (ang, 0, 0) if ang else None, pv)
            s.cubo(o, "dente", (x, yy + P * .12 * -lado, z + zz + lado * .55), (esp * .95, P * .46, .8), (ang, 0, 0) if ang else None, pv)
        a, b, c = nome + "_f", nome + "_t", nome + "_n"; s.osso(a, piv, nome); s.osso(b, piv, nome); s.osso(c, (x, y + L, z), nome)
        for i in range(n): elo(a, y + (i - .5) * P, -r); elo(b, y + (i + .5) * P, r)
        for j in range(k): elo(c, y + L, -r, -(j + .0) * 180 / k)
    def disco(s, nome, pai, piv, r, mat="barra", n=10, eixo="x", esp=.5):
        """serra circular que gira no eixo pedido"""
        s.osso(nome, piv, pai); s.discos[nome] = eixo; x, y, z = piv
        for i in range(4):
            a = i * 45; s.cubo(nome, mat, piv, (esp, r * 2, r * .83) if eixo == "x" else (r * .83, r * 2, esp) if eixo == "z" else (r * 2, esp, r * .83), (a, 0, 0) if eixo == "x" else (0, 0, a) if eixo == "z" else (0, a, 0))
        for i in range(n):
            a = i * 360 / n; q = (.34 * r, .22 * r)
            if eixo == "x": s.cubo(nome, "dente", (x, y + r + .15, z), (esp * 1.2, q[1] + .5, q[0]), (a, 0, 0), piv)
            elif eixo == "z": s.cubo(nome, "dente", (x, y + r + .15, z), (q[0], q[1] + .5, esp * 1.2), (0, 0, a), piv)
            else: s.cubo(nome, "dente", (x, y, z + r + .15), (q[0], esp * 1.2, q[1] + .5), (0, a, 0), piv)
        s.cubo(nome, "cobre", piv, tuple(esp + .5 if e == eixo else r * .62 for e in "xyz"))
    def salva(s):
        b = [{k: v for k, v in o.items() if k != "cubes" or v} for o in s.o.values()]
        grava(f"{RP}/models/entity/{N}_{s.nome}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{N}.{s.nome}", "texture_width": s.at.L, "texture_height": s.at.A, "visible_bounds_width": s.caixa[0], "visible_bounds_height": s.caixa[1], "visible_bounds_offset": [0, s.caixa[2], 0]}, "bones": b}]})
        return sum(len(o["cubes"]) for o in s.o.values())
    def giro(s, vel):
        """ossos da corrente e dos discos para uma animação; vel = passos por segundo"""
        t = f"math.mod(q.life_time*{vel},1)"; B = {}
        for n, (P, k) in s.serras.items(): B[n + "_f"] = {"position": [0, f"{t}*{P}", 0]}; B[n + "_t"] = {"position": [0, f"-{t}*{P}", 0]}; B[n + "_n"] = {"rotation": [f"-{t}*{180 / k:.3f}", 0, 0]}
        for n, e in s.discos.items(): g = f"-math.mod(q.life_time*{vel * 47},360)"; B[n] = {"rotation": [g if e == c else 0 for c in "xyz"]}
        return B
ESP = lambda p, s: (p[0] * s, p[1], p[2])   # espelha no x
