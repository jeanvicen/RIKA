"""Domínio (céu em cubemap com buraco negro, chão ritual, monólitos, anéis), esfera de abertura, míssil e a katana."""
from base import *
import numpy as np, arte, armas
from PIL import Image, ImageDraw, ImageFilter
from modelos_armas import ent, controle, conv
CEL = arte.CEL

# ---------------------------------------------------------------- céu
def _ondas(d, s, n=26, f0=2.0, dob=1.0):
    r = np.random.default_rng(s); v = np.zeros(d.shape[:-1])
    for i in range(n):
        k = r.normal(size=3); k /= np.linalg.norm(k); f = f0 * 2 ** (i / n * 3.2) * dob
        v += np.sin(d @ k * f + r.uniform(0, 6.28)) / (f / f0) ** .75
    return v / 3.2
def ceu():
    N = 512; g = (np.arange(N) + .5) / N; V, U = np.meshgrid(g, g, indexing="ij"); a, b, o = 2 * U - 1, 1 - 2 * V, np.ones((N, N))
    # posição (em espaço bb: x invertido) de cada texel visto por DENTRO do cubo
    F = [("sul", np.dstack([-a, b, o])), ("norte", np.dstack([a, b, -o])), ("oeste", np.dstack([-o, b, -a])), ("leste", np.dstack([o, b, a])),
         ("topo", np.dstack([-a, o, -b])), ("fundo", np.dstack([-a, -o, b]))]
    S = np.zeros((N * 2, N * 3, 4), "uint8")
    r = np.random.default_rng(3); est = r.normal(size=(170, 3)); est[:, 1] = abs(est[:, 1]); est /= np.linalg.norm(est, axis=1)[:, None]; tam = r.pareto(2.2, 170) * .0016 + .0022
    cores = np.array([[190, 215, 255], [255, 235, 205], [255, 190, 235], [170, 240, 255]], float)[r.integers(0, 4, 170)]
    torres = np.repeat(r.random(180) ** 2.2, 1); gigantes = r.random(180) > .93
    for i, (_, P0) in enumerate(F):
        d = P0 / np.linalg.norm(P0, axis=2, keepdims=True); baixo = d[..., 1] < 0; e = d.copy(); e[..., 1] = abs(e[..., 1])
        w = np.dstack([_ondas(e, 11), _ondas(e, 12), _ondas(e, 13)]); q = e + w * .22
        n1 = 1 - abs(_ondas(q, 21, f0=2.6)); n2 = 1 - abs(_ondas(q, 22, f0=3.1)); n3 = _ondas(q, 23, f0=5)
        y = e[..., 1:2]; c = np.array([5, 6, 20.]) + np.array([58, 22, 104.]) * np.exp(-y * 5) + np.array([10, 60, 92.]) * np.exp(-y * 14)
        c = c + np.array([205, 40, 190.]) * (np.clip(n1 - .35, 0, 1) ** 2.6 * 1.7)[..., None] + np.array([30, 150, 255.]) * (np.clip(n2 - .4, 0, 1) ** 3 * 1.9)[..., None]
        c = c * (.72 + .5 * np.clip(n3, -1, 1))[..., None].clip(.3, 1.3)
        c += (np.random.default_rng(50 + i).random((N, N)) > .9975)[..., None] * 190.
        for s, t, k in zip(est, tam, cores):
            ang = np.arccos(np.clip(e @ s, -1, 1)); c += k * (np.exp(-(ang / t) ** 2) * 1.3 + np.exp(-ang / (t * 3)) * .28)[..., None]
        bh = np.array([0, .36, -1.]); bh /= np.linalg.norm(bh); tx = np.array([1., 0, 0]); tx = tx * .96 + np.array([0, .28, 0]); tx -= bh * (tx @ bh); tx /= np.linalg.norm(tx); ty = np.cross(tx, bh); ty *= np.sign(ty[1])
        fr = e @ bh; A = np.where(fr > .1, e @ tx / np.maximum(fr, .1), 9); B = np.where(fr > .1, e @ ty / np.maximum(fr, .1), 9); R = np.hypot(A, B)
        c = c + np.array([255, 150, 70.]) * (np.exp(-np.abs(R - .2) * 7) * .55)[..., None]
        arco = np.exp(-((R - .245) / .032) ** 2) * (.55 + .45 * np.clip(B / .2, -1, 1)) + np.exp(-((R - .19) / .008) ** 2) * 1.5
        c = np.where((R < .185)[..., None], 2., c) + np.array([255, 196, 120.]) * arco[..., None] * 1.15
        E = np.hypot(A, B / .13); faixa = np.clip((E - .2) / .05, 0, 1) * np.clip((.78 - E) / .5, 0, 1); listra = .72 + .28 * np.sin(E * 95 + 3 * np.sin(E * 31))
        dop = 1 - .45 * np.clip(A / .6, -1, 1); vis = np.where((B > 0) & (R < .185), 0, 1)
        c = c * (1 - .75 * faixa * vis)[..., None] + (np.array([255, 170, 80.]) + np.array([0, 60, 130.]) * np.clip((.42 - E) / .2, 0, 1)[..., None]) * (faixa * listra * dop * 1.35 * vis)[..., None]
        az = (np.degrees(np.arctan2(e[..., 0], e[..., 2])) % 360) / 2; k = az.astype(int); fr2 = az - k; el = np.degrees(np.arcsin(e[..., 1]))
        h = 1.5 + torres[k] * 9 + gigantes[k] * 9 * (1 - abs(fr2 - .5) * 1.6); s = el < h; borda = s & ((h - el < .28) | (fr2 < .04) | (fr2 > .96))
        jan = s & (((el * 2.6) % 1) > .55) & (((az * 9) % 1) > .5) & (np.random.default_rng(8).random((180 * 9 + 9, 120))[(az * 9).astype(int), np.clip((el * 2.6).astype(int), 0, 119)] > .72)
        c = np.where(s[..., None], np.array([7, 7, 18.]), c); c = np.where(borda[..., None], np.array([46, 70, 150.]), c)
        c = np.where(jan[..., None], np.where((k % 3 == 0)[..., None], np.array([255, 170, 70.]), np.array([70, 220, 255.])), c)
        c = np.where(baixo[..., None], c * .42 + np.array([4, 6, 16.]), c)
        S[(i // 3) * N:(i // 3 + 1) * N, (i % 3) * N:(i % 3 + 1) * N] = np.dstack([np.clip(c, 0, 255), np.full((N, N), 10)]).astype("uint8")
    return Image.fromarray(S, "RGBA")
def geo_ceu():
    H, e = 44 * 16, 1
    L = [("sul", "north", (0, 0, H), (2 * H, 2 * H, e)), ("norte", "south", (0, 0, -H), (2 * H, 2 * H, e)), ("oeste", "east", (H, 0, 0), (e, 2 * H, 2 * H)),
         ("leste", "west", (-H, 0, 0), (e, 2 * H, 2 * H)), ("topo", "down", (0, H, 0), (2 * H, e, 2 * H)), ("fundo", "up", (0, -H, 0), (2 * H, e, 2 * H))]
    return geo(f"geometry.{NS}.ceu", [osso("ceu", (0, 0, 0), None, [cubo(((i % 3) * 512 + .5, (i // 3) * 512 + .5, 511, 511), c, t, faces=(f,)) for i, (_, f, c, t) in enumerate(L)])], 1536, 1024, (180, 180, (0, 0, 0)))

CH = {}
def tex_chao():
    A = np.zeros((1024, 1024, 4), "uint8"); A[:768, :768] = arte.circulo_magico(768, (90, 205, 255), 5).astype("uint8"); at = np.asarray(arte.atlas)
    CH["circ"] = (0, 0, 768, 768); A[768:1024, :256] = arte.circulo_magico(256, (255, 190, 70), 9).astype("uint8"); CH["circ2"] = (0, 768, 256, 256)
    for i, n in enumerate(("preto", "tech", "c_ciano", "c_roxo", "c_dourado", "b_ciano", "b_roxo", "b_dourado", "galaxia", "ouro", "carbono", "vidro", "vazio")):
        x, y, w, h = CEL[n]; A[i * 64:i * 64 + 64, 768:832] = at[y:y + h, x:x + w]; CH[n] = (768, i * 64, 64, 64)
    return Image.fromarray(A, "RGBA")
def geo_chao():
    B = [osso("disco", (0, 1, 0), None, [cubo(CH["circ"], (0, 1, 0), (52 * 16, 0, 52 * 16), faces=("up",))]), osso("disco2", (0, 3, 0), None, [cubo(CH["circ2"], (0, 3, 0), (13 * 16, 0, 13 * 16), faces=("up",))]),
         osso("teto", (0, 40 * 16, 0), None, [cubo(CH["circ2"], (0, 40 * 16, 0), (40 * 16, 0, 40 * 16), faces=("up", "down"))])]
    for i in range(12):
        a = math.radians(i * 30 + 15); R = 29 * 16; x, z = R * math.sin(a), R * math.cos(a); h = (170, 250, 130)[i % 3]; g = ("ciano", "roxo", "dourado")[i % 3]
        B.append(osso(f"m{i}", (x, h / 2, z), None, [cubo(CH["preto"], (x, h / 2, z), (44, h, 26)), cubo(CH["c_" + g], (x, h / 2, z), (30, h * .86, 27)), cubo(CH["c_" + g], (x, h / 2, z), (45, h * .7, 14)),
            cubo(CH["ouro"], (x, h + 3, z), (50, 6, 32)), cubo(CH["b_" + g], (x, h + 14, z), (12, 12, 12), (45, 0, 45)), cubo(CH["b_" + g], (x, h + 320, z), (2.4, 600, 2.4))], rotation=[0, -math.degrees(a) , 0]))
    for j, (R, h, n, g) in enumerate(((31 * 16, 60, 20, "ciano"), (35 * 16, 330, 22, "roxo"), (26 * 16, 470, 18, "dourado"))):
        cs = []
        for i in range(n):
            a = i * 360 / n; L = 2 * math.pi * R / n * .62
            cs += [cubo(CH["tech"], (0, h, R), (L, 14, 8), (0, a, 0), (0, h, 0)), cubo(CH["c_" + g], (0, h, R), (L * .9, 9, 9.4), (0, a, 0), (0, h, 0))]
        B.append(osso(f"anel{j}", (0, h, 0), None, cs))
    r = np.random.default_rng(4)
    for i in range(16):
        a, R, h, t = r.uniform(0, 6.28), r.uniform(20, 36) * 16, r.uniform(60, 420), r.uniform(8, 24); p = (R * math.sin(a), h, R * math.cos(a))
        B.append(osso(f"d{i}", p, None, [cubo(CH["carbono" if i % 2 else "vidro"], p, (t, t * 1.5, t), (r.uniform(0, 90), r.uniform(0, 90), 0)), cubo(CH["c_ciano"], p, (t * .8, t * .5, t * 1.1), (r.uniform(0, 90), 40, 0))]))
    return geo(f"geometry.{NS}.chao", B, 1024, 1024, (180, 180, (0, 0, 0)))
def anim_chao():
    s = "math.clamp(q.life_time/1.4,0,1)"; sub = lambda a: f"math.sin(math.clamp((q.life_time-{a})/1.1,0,1)*90)"; f = f"(1-math.clamp(v.sa/0.8,0,1))"
    B = {"disco": {"rotation": [0, "q.life_time*3", 0], "scale": f"math.sin({s}*90)*{f}"}, "disco2": {"rotation": [0, "-q.life_time*14", 0], "scale": f"math.sin({s}*90)*{f}"}, "teto": {"rotation": [0, "q.life_time*9", 0], "scale": f"{sub(.8)}*{f}"}}
    for i in range(12): B[f"m{i}"] = {"position": [0, f"-300*(1-{sub(.3 + i * .07)})+math.sin(q.life_time*40+{i * 60})*5-300*(1-{f})", 0]}
    for j in range(3): B[f"anel{j}"] = {"rotation": [f"math.sin(q.life_time*{11 + j * 3})*{(5, 16, 11)[j]}", f"q.life_time*{(9, -13, 21)[j]}", f"math.cos(q.life_time*{13 - j * 2})*{(5, 14, 11)[j]}"], "scale": f"{sub(.5 + j * .25)}*{f}"}
    for i in range(16): B[f"d{i}"] = {"rotation": [f"q.life_time*{9 + i}", f"q.life_time*{17 - i * 2}", 0], "position": [0, f"math.sin(q.life_time*{20 + i * 3}+{i * 50})*14", 0], "scale": f"{sub(.6)}*{f}"}
    return {"loop": True, "bones": B}

# ---------------------------------------------------------------- esfera de abertura / implosão
def geo_semente():
    B = [osso("raiz", (0, 0, 0))]
    for i, rt in enumerate(((0, 0, 0), (45, 0, 0), (0, 45, 0), (0, 0, 45), (35, 45, 0), (0, 35, 45))):
        B.append(osso(f"k{i}", (0, 0, 0), "raiz", [cubo(CH["galaxia" if i % 2 else "vazio"], (0, 0, 0), (22, 22, 22), rt)]))
    for i in range(4):
        B.append(osso(f"o{i}", (0, 0, 0), "raiz", [cubo(CH["circ" if i % 2 else "circ2"], (0, 0, 0), (54 + i * 7, 0, 54 + i * 7), faces=("up", "down"))], rotation=[(0, 70, 35, -50)[i], i * 45, 0]))
    return geo(f"geometry.{NS}.semente", B, 1024, 1024, (90, 90, (0, 0, 0)))
def anim_semente():
    e = f"({P('modo')}?(24*math.pow(1-math.clamp(q.life_time/1.1,0,1),2)+0.05):(0.35+0.25*math.sin(q.life_time*700)*math.clamp(1-q.life_time,0,1)+math.pow(math.clamp((q.life_time-0.7)/0.9,0,1),3)*26))"
    B = {"raiz": {"rotation": [0, "q.life_time*200", 0], "scale": e}}
    for i in range(6): B[f"k{i}"] = {"rotation": [f"q.life_time*{60 + i * 23}", f"q.life_time*{(-1) ** i * (90 + i * 17)}", 0]}
    for i in range(4): B[f"o{i}"] = {"rotation": [f"q.life_time*{40 + i * 31}", f"q.life_time*{160 - i * 50}", 0]}
    return {"loop": True, "bones": B}

# ---------------------------------------------------------------- míssil da chuva
def geo_missil():
    m = armas.M().tubo("prata", 0, 0, -14, 10, 4).tubo("vermelho", 0, 0, 10, 15, 3.3).tubo("preto", 0, 0, 15, 18, 1.9).c("vermelho", 0, 0, 19, 1.5, 1.5, 3, (0, 0, 45)).aneis("perigo", 0, 0, (4,), 4.3, 2)
    m.aneis("preto", 0, 0, (-6, -14), 4.4, 1.6).radial("vermelho", 4, 0, 0, 5.6, -11, .7, 6, 8, 45).radial("aco", 4, 0, 0, 4.8, 6, .6, 3.4, 4, 45).c("c_laranja", 0, 0, -2, 7.1, 3, 6)
    B = [osso("alvo", (0, 0, 0), None, [cubo(CEL["circulo"], (0, 1.5, 0), (110, 0, 110), faces=("up", "down"))]), osso("queda", (0, 0, 0)), osso("dir", (0, 0, 0), "queda"), osso("corpo", (0, 0, 0), "dir", [conv(c, (0, 0, 0)) for c in m.cubos])]
    fogo = armas.M().c("chama", 0, 0, -22, 6, 6, 14, (0, 0, 45)).c("chama", 0, 0, -26, 4, 4, 22).c("b_amarelo", 0, 0, -19, 3.4, 3.4, 8)
    B.append(osso("fogo", (0, 0, 15), "corpo", [conv(c, (0, 0, 0)) for c in fogo.cubos])); B.append(osso("rastro", (0, 0, 20), "corpo", [conv(c, (0, 0, 0)) for c in armas.M().c("b_laranja", 0, 0, -70, 1.6, 1.6, 100).cubos]))
    return geo(f"geometry.{NS}.missil", B, 512, 512, (60, 60, (0, 22, 0)))
def anim_missil():
    t = f"math.clamp(q.life_time/{P('queda')},0,1)"; f = f"(1-math.pow({t},1.35))"
    return {"loop": True, "bones": {"alvo": {"rotation": [0, "q.life_time*220", 0], "scale": f"(1-{t})*1.1+0.12*math.sin(q.life_time*900)"},
        "queda": {"position": [f"{f}*170", f"{f}*700", 0], "scale": f"{t}<1?1.5:0"},
        "dir": {"rotation": [f"{math.degrees(math.atan2(700, 170)):.2f}", 90, 0]}, "corpo": {"rotation": [0, 0, "q.life_time*500"]},          # nariz (-Z) apontado para a trajetória
        "fogo": {"scale": ["1+math.sin(q.life_time*2600)*0.15"] * 2 + ["1.1+math.sin(q.life_time*3100)*0.3"]}, "rastro": {"scale": [f"1.2-0.5*{t}"] * 2 + [1]}}}

# ---------------------------------------------------------------- katana do Arsenal
TR = {}
def tex_katana():
    A = np.zeros((256, 256, 4)); y, x = np.mgrid[0:64, 0:64] / 63.
    def poe(n, i, a): A[i // 4 * 64:i // 4 * 64 + 64, i % 4 * 64:i % 4 * 64 + 64] = np.asarray(a, float); TR[n] = (i % 4 * 64, i // 4 * 64, 64, 64)
    def aco(c1, c2, s, alfa):                                        # aço polido: veios ao longo da lâmina e um reflexo atravessado
        v = arte.ruido(64, s, 5); k = np.clip(.5 + (v - .5) * .9 + .35 * np.exp(-((x + y * .35 - .6) / .09) ** 2), 0, 1)[..., None]
        return np.dstack([np.array(c1, float) * (1 - k) + np.array(c2, float) * k, np.full((64, 64), float(alfa))])
    poe("dorso", 0, aco((38, 14, 66), (92, 44, 150), 1, 235)); poe("aco", 1, aco((104, 48, 178), (190, 128, 246), 2, 210)); poe("fio", 2, aco((214, 170, 255), (255, 244, 255), 3, 60))
    d = np.abs(np.mod(x * 4 + y * 4, 1) - .5) + np.abs(np.mod(x * 4 - y * 4, 1) - .5); t = (d > .5)[..., None]        # trançado do cabo: losangos claros
    poe("cabo", 3, np.dstack([np.where(t, (44, 20, 72), (196, 150, 236)) * (.8 + .3 * arte.ruido(64, 5, 4))[..., None], np.full((64, 64), 240.)]))
    poe("ouro", 4, arte.cel_metal("ouro", 3)); poe("luz", 5, arte.cel_brilho((190, 110, 255), 3)); poe("selo", 6, arte.circulo_magico(64, (190, 120, 255), 3)); poe("vento", 7, arte.cel_brilho((200, 150, 255), 4))
    poe("corda", 8, aco((88, 24, 120), (168, 70, 205), 6, 230))
    return Image.fromarray(np.clip(A, 0, 255).astype("uint8"), "RGBA")
def lamina(n=16, comp=36., larg=3.4, esp=.9, sori=3.4):
    """Segmentos (posição no comprimento, desvio da curva, largura, tamanho, ângulo) do habaki até a ponta."""
    L = []
    for i in range(n):
        t = (i + .5) / n; w = larg * (1 - .22 * t) * (1 if i < n - 2 else (.78, .42)[i - n + 2]); L.append((t * comp, sori * t * t, w, comp / n, math.degrees(math.atan(2 * sori * t / comp)), esp * (1 - .25 * t)))
    return L
def geo_katana():
    """Na mão: cabo no pivô (0, 24, 0), lâmina pra cima, fio pra -Z."""
    C = [cubo(TR["cabo"], (0, 21.6, 0), (1.7, 13.6, 2.3)), cubo(TR["ouro"], (0, 14.4, 0), (2.1, 1.3, 2.7)), cubo(TR["ouro"], (0, 28.2, 0), (2, .8, 2.6)), cubo(TR["ouro"], (0, 21.6, 0), (1.9, 2.6, .8)),
         cubo(TR["ouro"], (0, 29.2, 0), (5.4, .8, 6.2)), cubo(TR["dorso"], (0, 29.2, 0), (4.4, 1, 7.4)), cubo(TR["ouro"], (0, 30.6, 0), (1.3, 2, 3.2))]
    for y, dz, w, h, a, e in lamina():
        p, r_ = (0, 30.6 + y, dz), (-a, 0, 0)
        C += [cubo(TR["dorso"], (0, p[1], dz + w * .36), (e * 1.15, h + .25, w * .28), r_, p), cubo(TR["aco"], (0, p[1], dz - w * .06), (e, h + .25, w * .58), r_, p), cubo(TR["fio"], (0, p[1], dz - w * .43), (e * .45, h + .25, w * .2), r_, p)]
    B = [{**osso("katana", (0, 24, 0), None, C), "binding": "q.item_slot_to_bone_name(c.item_slot)"}]
    for i in range(2):
        pai = "katana"
        for k in range(3): p = (0, 14 - k * 3, 0); B.append(osso(f"cordao{i}{k}", p, pai, [cubo(TR["ouro" if k == 2 else "corda"], (0, p[1] - 1.5, 0), (.5, 3.1, .5))])); pai = f"cordao{i}{k}"
    return geo(f"geometry.{NS}.katana", B, 256, 256, (6, 6, (0, 2, 0)))
def geo_katana_voadora():
    """Gigante e deitada: ponta = -Z, topo da lâmina a 8 px do chão, onde a pessoa deita."""
    C = [cubo(TR["cabo"], (0, 6.6, 34), (5, 4, 25)), cubo(TR["ouro"], (0, 6.6, 47), (6, 5, 2.4)), cubo(TR["ouro"], (0, 6.6, 34), (2, 4.5, 6)), cubo(TR["ouro"], (0, 6.6, 20.4), (17, 7, 2)), cubo(TR["dorso"], (0, 6.6, 20.4), (20, 5, 2.4)), cubo(TR["ouro"], (0, 6.6, 17.6), (10.6, 3.4, 4))]
    for z, dx, w, h, a, e in lamina(18, 74., 13., 2.6, 7.):
        p, r_ = (dx, 6.7, 16 - z), (0, -a, 0)
        C += [cubo(TR["dorso"], (dx + w * .36, 6.7, p[2]), (w * .28, e * 1.12, h + .8), r_, p), cubo(TR["aco"], (dx - w * .06, 6.7, p[2]), (w * .58, e, h + .8), r_, p), cubo(TR["fio"], (dx - w * .43, 6.7, p[2]), (w * .2, e * .45, h + .8), r_, p)]
    B = [osso("raiz", (0, 4, 0)), osso("espada", (0, 4, 0), "raiz", C)]
    for i, s in enumerate((1, -1)):
        pai = "espada"
        for k in range(5):
            p = (s * 1.6, 6.6, 48 + k * 6); B.append(osso(f"fita{i}{k}", p, pai, [cubo(TR["ouro" if k == 4 else "corda"], (p[0], p[1], p[2] + 3), (2.6 - k * .2, .6, 6.2))])); pai = f"fita{i}{k}"
    B.append(osso("selo", (0, -3, 0), "raiz", [cubo(TR["selo"], (0, -3, 0), (46, 0, 46), faces=("up", "down"))]))
    for i in range(6):
        a = math.radians(i * 60); p = (20 * math.sin(a), 5, 24 * math.cos(a)); B.append(osso(f"e{i}", p, "raiz", [cubo(TR["luz"], p, (1.8, 1.8, 1.8), (45, 0, 45)), cubo(TR["luz"], p, (.6, 4.4, .6)), cubo(TR["luz"], p, (4.4, .6, .6))]))
    for i in range(6):
        p = (((i % 3) - 1) * 17, 3 + (i // 3) * 9, 0); B.append(osso(f"v{i}", p, "raiz", [cubo(TR["vento"], p, (.5, .5, 18))]))
    return geo(f"geometry.{NS}.katana_voadora", B, 256, 256, (8, 6, (0, 1, 0)))
def anim_katana_mao(pos, rot, esc):
    B = {"katana": {"position": pos, "rotation": rot, "scale": esc}}
    for i in range(2):
        for k in range(3): B[f"cordao{i}{k}"] = {"rotation": [f"math.sin(q.life_time*150-{k * 50}+{i * 70})*{8 + k * 4}", 0, f"{(1, -1)[i] * (16 if k == 0 else 4)}+math.cos(q.life_time*110-{k * 40}+{i * 50})*{5 + k * 3}"]}
    return {"loop": True, "bones": B}
def anim_katana_voadora():
    # v.at: 0 = em pé do lado, ponta pra baixo e girando devagar; 1 = deitada, com a pessoa em cima
    B = {"raiz": {"position": [0, "math.sin(q.life_time*95)*1.1+(1-v.at)*12", 0], "rotation": ["-90*(1-v.at)+v.inc", 0, "v.rol+math.cos(q.life_time*58)*2*v.at"], "scale": "0.4+0.6*v.at"},
         "espada": {"rotation": [0, 0, "(1-v.at)*math.sin(q.life_time*45)*40"]}, "selo": {"rotation": [0, "q.life_time*50", 0], "scale": "v.at*(0.9+math.sin(q.life_time*160)*0.08)"}}
    for i in range(2):
        for k in range(5): B[f"fita{i}{k}"] = {"rotation": [f"math.sin(q.life_time*(150+v.vel*260)-{k * 55}+{i * 40})*{6 + k * 3}", f"math.cos(q.life_time*90-{k * 50}+{i * 120})*{4 + k * 2}+{(8, -8)[i] if k == 0 else 0}", 0]}
    for i in range(6):
        B[f"e{i}"] = {"position": [f"math.sin(q.life_time*60+{i * 60})*6", f"math.sin(q.life_time*{85 + i * 8}+{i * 77})*7", f"math.cos(q.life_time*60+{i * 60})*6"], "rotation": [0, "q.life_time*120", 0], "scale": f"0.6+math.sin(q.life_time*{230 + i * 20}+{i * 60})*0.5"}
        B[f"v{i}"] = {"position": [f"math.sin({i * 73})*4", f"math.cos({i * 51})*3", f"-26+math.mod(q.life_time*{(95 + i * 13)}+{i * 17},60)"], "scale": ["v.vel"] * 2 + ["v.vel*1.4"]}
    return {"loop": True, "bones": B}

def tudo():
    T, E, G = RP + f"/textures/entity/{NS}/", RP + "/entity/", RP + f"/models/entity/{NS}/"
    img(T + "ceu.png", ceu()); img(T + "chao.png", tex_chao()); img(T + "katana.png", tex_katana())
    for n, g in (("ceu", geo_ceu), ("chao", geo_chao), ("semente", geo_semente), ("missil", geo_missil), ("katana", geo_katana), ("katana_voadora", geo_katana_voadora)): grava(G + n + ".geo.json", g(), True)
    A = {"chao": anim_chao(), "ceu": {"loop": True, "bones": {"ceu": {"rotation": [0, "math.sin(q.life_time*2)*2", 0], "scale": f"1-0.97*math.pow(math.clamp(v.sa/0.9,0,1),2)"}}}, "semente": anim_semente(), "missil": anim_missil(), "katana_voadora": anim_katana_voadora(), "katana_terceira": anim_katana_mao([0, -3, -1.5], [72, 0, 0], .74), "katana_primeira": anim_katana_mao([4.03, -1.53, 2.5], [83.1, 44.3, -87], .8)}
    grava(RP + f"/animations/{NS}_cenario.animation.json", {"format_version": "1.8.0", "animations": {f"animation.{NS}.{k}": v for k, v in A.items()}}, True)
    mat = {"default": "entity_emissive_alpha"}; tx = lambda n: f"textures/entity/{NS}/{n}"; a = lambda *n: {k: f"animation.{NS}.{k}" for k in n}; rc = lambda *n: [f"controller.render.{NS}.{k}" for k in n]
    sai = ["v.sa=0;"], [f"v.sa={P('saindo')}?v.sa+q.delta_time:0;"]
    grava(E + f"{NS}_cenario.entity.json", ent(f"{NS}:cenario", mat, {"ceu": tx("ceu"), "chao": tx("chao")}, {"ceu": f"geometry.{NS}.ceu", "chao": f"geometry.{NS}.chao"}, a("ceu", "chao"), rc("ceu", "chao"), *sai))
    grava(E + f"{NS}_semente.entity.json", ent(f"{NS}:semente", mat, {"default": tx("chao")}, {"default": f"geometry.{NS}.semente"}, a("semente"), rc("padrao")))
    grava(E + f"{NS}_missil.entity.json", ent(f"{NS}:missil", mat, {"default": tx("armas")}, {"default": f"geometry.{NS}.missil"}, a("missil"), rc("padrao")))
    grava(E + f"{NS}_katana.entity.json", ent(f"{NS}:katana", mat, {"default": tx("katana")}, {"default": f"geometry.{NS}.katana_voadora"}, a("katana_voadora"), rc("padrao"),
        ["v.at=0;", "v.vel=0;", "v.inc=0;", "v.rol=0;", "v.yo=0;"], ["v.k=math.min(1,q.delta_time*5);", f"v.at=v.at+(({P('ativo')}?1:0)-v.at)*v.k;", "v.vel=v.vel+(math.clamp(q.ground_speed/9,0,1)-v.vel)*v.k;",
        "v.inc=v.inc+(math.clamp(q.vertical_speed*-3+v.vel*6,-24,24)*v.at-v.inc)*v.k;", "v.dy=math.min_angle(q.body_y_rotation-v.yo);", "v.yo=q.body_y_rotation;", "v.rol=v.rol+(math.clamp(v.dy*3.5,-24,24)*v.at-v.rol)*v.k;"]))
    out = {}
    for n in ("ceu", "chao"): out.update(controle(n, "Geometry." + n, "Texture." + n))
    out.update(controle("padrao")); return out
