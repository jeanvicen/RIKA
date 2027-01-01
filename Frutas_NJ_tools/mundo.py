"""Gente, navio, bandeira, frutas (bloco, item e orbe) e os ícones."""
from formas import *
from PIL import ImageDraw, ImageFilter
GENTE, COISAS = {}, {}
def gente(n, pele, torso, mangas, calca, bota, caixa=(3, 4, 1.5), esc=1.):
    def d(f):
        m = novo(n, caixa); cobre(m, "cabeca", pele, 0); cobre(m, "tronco", torso, 0)
        for p in ("bracoD", "bracoE"): cobre(m, p, mangas, 0, .4, 1.); cobre(m, p, pele, 0, 0, .4)
        for p in ("pernaD", "pernaE"): cobre(m, p, calca, 0, .35, 1.); cobre(m, p, bota, .25, 0, .36)
        [m.cubo("head", "pano_branco", (s * 2, 28.3, -4.05), (1.8, 1, .2)) for s in (1, -1)]; [m.cubo("head", "preto", (s * 1.7, 28.3, -4.15), (.9, 1, .2)) for s in (1, -1)]; [m.cubo("head", "barba", (s * 2, 29.5, -4.1), (2.2, .6, .3), (0, 0, s * 10)) for s in (1, -1)]; m.cubo("head", pele, (0, 27.2, -4.5), (1.4, 1.8, 1.2)); f(m); m.esc2 = esc; GENTE[n] = m; return f
    return d
def na_mao(m, n, lado="rightArm"):   # cola a lâmina do modelo de mão no braço do boneco
    o = m.osso("arma", (-6, 13, 0), lado, (72, 0, 0))
    for c in MAO[n].ossos["pose"]["cubes"]: m.ossos[o]["cubes"].append(c)
@gente("marujo", "pele2", "listra", "listra", "couro", "barba")
def _(m): cobre(m, "cabeca", "bandana", .4, .66, 1.); m.cubo("head", "bandana", (4.6, 29.6, 2), (1.2, 2, 2)); m.cubo("body", "faixa", (0, 13, 0), (8.6, 2, 4.6)).cubo("head", "barba", (0, 25, -4), (4, 1.4, .8)); na_mao(m, "sabre")
@gente("artilheiro", "pele", "couro", "pele", "pano_azul", "barba")
def _(m): m.cubo("head", "barba", (0, 24.4, -3.6), (8.2, 4, 2)).cubo("head", "preto", (-2, 28.3, -4.3), (2.6, 2, .4)).cubo("head", "couro", (0, 32, 0), (9, 1.6, 9)).cubo("rightArm", "ferro", (-6, 10.4, -3.4), (3.6, 3.6, 10)).cubo("rightArm", "ouro", (-6, 10.4, -8.4), (4.4, 4.4, 1.4)).cubo("body", "ferro", (0, 18, 3.4), (4, 4, 4), (0, 45, 0))
@gente("rubra", "pele", "vermelho", "vermelho", "pano_preto", "couro", esc=1.25)
def _(m):   # Capitã Rubra: duas lâminas e um chapelão
    m.cubo("head", "pano_preto", (0, 32, 0), (15, 1, 11)).cubo("head", "pano_preto", (0, 34, 0), (9, 3.4, 9)).cubo("head", "ouro", (0, 32.9, 0), (9.3, .9, 9.3)); [m.cubo("head", "pano_preto", (s * 7, 33.2, 0), (1, 3, 11), (0, 0, s * -18)) for s in (1, -1)]; m.cubo("head", "caveira", (0, 34.2, -4.7), (3.4, 3.4, .3))
    for k in range(5): n = solto(m, f"cab{k}", (-3.2 + 1.6 * k, 28, 4), "head", {"rotation": [bal(130, 6, k * 50, 10), 0, 0]}); m.cubo(n, "vermelho", (-3.2 + 1.6 * k, 23, 4.8), (1.9, 12, 1.6))
    m.cubo("head", "vermelho", (-4.3, 27.4, -1), (1, 8, 5)).cubo("head", "vermelho", (4.3, 27.4, -1), (1, 8, 5)).cubo("body", "ouro", (0, 13.4, 0), (9, 1.8, 5)).cubo("body", "pano_branco", (0, 20, -2.1), (3, 7, .5)); n = solto(m, "capa", (0, 23, 2.6), "body", {"rotation": [f"8+math.clamp(q.modified_move_speed*30,0,40)+math.sin({L}*120)*3", 0, 0]}); m.cubo(n, "vermelho", (0, 12, 3), (11, 22, .8)).cubo(n, "ouro", (0, 1.2, 3), (11.1, .9, 1)); na_mao(m, "sabre"); o = m.osso("arma2", (6, 13, 0), "leftArm", (72, 0, 0)); [m.ossos[o]["cubes"].append({**c, "origin": [round(c["origin"][0] + 12, 3), *c["origin"][1:]], **({"pivot": [c["pivot"][0] + 12, *c["pivot"][1:]]} if "pivot" in c else {})}) for c in MAO["sabre"].ossos["pose"]["cubes"]]
@gente("ferrugem", "pele2", "ferro", "ferro", "cinza", "ferro", esc=1.55)
def _(m):   # Barão Ferrugem: armadura velha, caldeira nas costas e uma âncora
    m.cubo("body", "ferro", (0, 19, 0), (12, 9, 7)).cubo("body", "cinza", (0, 19, -3.7), (7, 6, .8)).cubo("body", "barba", (0, 21, 5), (8, 8, 5)); [m.cubo("body", "ferro", (s * 2.6, 27, 6), (2.4, 7, 2.4)) for s in (1, -1)]; chamas(m, "body", ["fogo2", "fogo", "luz"], [(2.6, 30, 6), (-2.6, 30, 6)], 5, 2)
    [m.cubo(o, "cinza", (s * 7, 23, 0), (7, 4, 7), (0, 0, s * -12)) for s, o in ((-1, "rightArm"), (1, "leftArm"))]; cobre(m, "cabeca", "ferro", .5, .5, 1.); m.cubo("head", "olho", (0, 28.3, -4.7), (6, .9, .3)).cubo("head", "barba", (0, 23.6, -3.4), (7, 6, 2.4)); [m.cubo("head", "chifre", (s * 5.4, 32, 0), (1.8, 5, 1.8), (0, 0, s * -24)) for s in (1, -1)]
    a = m.osso("arma", (-6, 13, 0), "rightArm", (72, 0, 0)); m.cubo(a, "cinza", (-6, 20, 0), (2, 24, 2)).cubo(a, "ferro", (-6, 30, 0), (2, 2, 9)); [m.barra(a, "ferro", (-6, 33, 0), (-6, 29, s * 7), 2.4) for s in (1, -1)]; [m.barra(a, "ferro", (-6, 29, s * 7), (-6, 25, s * 8), 2) for s in (1, -1)]
@gente("abissal", "pele3", "marinho", "pele3", "marinho", "pele3", esc=1.4)
def _(m):   # Dom Abissal: homem-peixe de recife
    [m.cubo("head", "coral", (0, 33 + k * .6, -1 + 2.4 * k), (1, 5 - k * .4, 2.6), (-20, 0, 0)) for k in range(3)]; [m.cubo("head", "coral", (s * 5, 28, 1), (1, 6, 4), (0, s * 26, 0)) for s in (1, -1)]; [m.cubo("head", "osso", (x, 25.4, -4.2), (.7, 1.3, .5)) for x in (-2.4, -1.2, 0, 1.2, 2.4)]; m.cubo("body", "barriga", (0, 18, -2.2), (5, 11, .5)).cubo("body", "ouro", (0, 23.6, 0), (9, 1.2, 5)).cubo("body", "coral", (0, 19, 4), (1.2, 10, 5), (14, 0, 0))
    [m.cubo(o, "coral", (s * 8.3, 17, 1), (1, 7, 5), (0, 0, s * -10)) for s, o in ((-1, "rightArm"), (1, "leftArm"))]; rabo(m, "pele3", [(0, 13, 2), (0, 9, 7), (0, 6, 12), (0, 7, 17)], 4, 2, crina="coral"); m.cubo("rabo2", "coral", (0, 7, 19), (1, 10, 4))
    a = m.osso("arma", (-6, 13, 0), "rightArm", (72, 0, 0)); m.cubo(a, "ouro", (-6, 18, 0), (1.6, 34, 1.6)).cubo(a, "ouro", (-6, 34, 0), (1.8, 1.8, 9)); [m.cubo(a, "ouro", (-6, 38.4, z), (1.4, 8, 1.4)) for z in (-3.8, 0, 3.8)]
@gente("copia", "petala", "petala", "petala", "petala", "petala")
def _(m): m.cubo("head", "pano_rosa", (0, 31.6, .4), (9, 2, 9)).cubo("head", "pano_rosa", (0, 27, 4.4), (8.6, 10, 1.4)).cubo("body", "pano_rosa", (0, 13, 0), (9, 2, 5)); [m.cubo("body", "petala", (4 * math.cos(a), 24, 4 * math.sin(a)), (3, .8, 3), (20, 0, 0)) for a in [TAU * i / 6 for i in range(6)]]
# navio: proa em -z. 7 blocos de comprimento, 2 mastros, vela que enche andando
m = Modelo("navio", (12, 12, 4)); m.an = {}; B = "casco"; solto(m, B, (0, 8, 0), "root", {"rotation": [bal(60, 2), 0, bal(47, 2.6)]}); COISAS["navio"] = m
for k, (z, w, y) in enumerate(((-64, 6, 20), (-56, 16, 14), (-44, 26, 9), (-28, 32, 7), (-10, 34, 6), (8, 34, 6), (26, 33, 7), (42, 30, 10))):
    m.cubo(B, "madeira", (0, (y + 20) / 2, z), (w, 20 - y + 4, 18.4)).cubo(B, "madeira_clara", (0, 22.4, z), (w - 1, 1.2, 18))
    for s in (1, -1): m.cubo(B, "madeira", (s * (w / 2 - .6), 27, z), (1.8, 8, 18.4)).cubo(B, "ouro" if k % 2 == 0 else "vermelho", (s * (w / 2 + .4), 21, z), (.8, 2, 18.2)); k in (3, 4, 5) and m.cubo(B, "ferro", (s * (w / 2 + 3), 26.6, z), (9, 3, 3)).cubo(B, "preto", (s * (w / 2 + 7.6), 26.6, z), (.6, 2, 2)).cubo(B, "gelo" if 0 else "barba", (s * (w / 2 - 3), 24, z), (5, 2.4, 5))
m.cubo(B, "madeira", (0, 29, 44), (30, 14, 14)).cubo(B, "madeira_clara", (0, 36.4, 44), (31, 1, 15)).cubo(B, "ouro", (0, 30, 51.4), (22, 1.4, 1)); [m.cubo(B, "olho", (x, 27, 51.3), (4, 4, .6)) for x in (-8, 0, 8)]; [m.cubo(B, "madeira", (s * 14.6, 40, 44), (1.4, 6, 14)) for s in (1, -1)]
m.curva(B, "madeira", [(0, 26, -68), (0, 34, -78), (0, 42, -86)], 4, 2.6); cb = m.osso("figura", (0, 42, -86), B); m.cubo(cb, "ouro", (0, 45, -90), (9, 9, 10)).cubo(cb, "ouro", (0, 43, -97), (6, 5, 5)); [m.cubo(cb, "olho", (s * 4.4, 47, -93), (.8, 2, 2)) for s in (1, -1)]; [m.curva(cb, "osso", [(s * 3, 49, -88), (s * 7, 54, -86), (s * 9, 58, -89)], 2, .9) for s in (1, -1)]; [m.cubo(cb, "vermelho", (0, 46 - k * 3, -84 + k), (11 - k, 4, 3), (-20, 0, 0)) for k in range(3)]   # carranca: carneiro-dragão
r = solto(m, "leme", (0, 41, 38), B, {"rotation": [0, 0, bal(70, 20)]}); [m.cubo(r, "couro", (0, 41, 37.6), (11, 1.1, 1.1), (0, 0, 45 * i)) for i in range(4)]; m.cubo(r, "ouro", (0, 41, 37.4), (2.4, 2.4, 1.6)); m.cubo(B, "madeira", (0, 38, 39.4), (2.4, 5, 2.4))
for i, (z, h, w) in enumerate(((-26, 104, 44), (20, 86, 34))):
    m.cubo(B, "madeira", (0, 22 + h / 2, z), (3.4, h, 3.4)).cubo(B, "madeira", (0, h - 2, z - 1), (w, 2.2, 2.2)).cubo(B, "madeira", (0, h - 40, z - 1), (w * .9, 1.8, 1.8)); v = solto(m, f"vela{i}", (0, h - 3, z - 2), B, {"rotation": [f"-math.clamp(q.modified_move_speed*40,0,14)+math.sin({L}*90+{i * 60})*2", 0, 0]})
    for a in range(6):
        for c in range(4): d = math.sin(math.pi * (c + .5) / 4) * 6 * math.sin(math.pi * (a + .7) / 6.6); m.cubo(v, "vela", (-w * .42 + w * .21 * (c + .5) * 1.0, h - 6.6 - 6 * a, z - 2.4 - d), (w * .215, 6.3, .9), (0, 0, 0))
    i == 0 and m.cubo(v, "caveira", (0, h - 20, z - 9.4), (14, 14, .6)); m.cubo(B, "madeira_clara", (0, h + 6, z), (9, 1, 9)); [m.cubo(B, "madeira", (x, h + 9, zz), (abs(zz - z) and 9 or 1, 5, abs(x) and 9 or 1)) for x, zz in ((4.4, z), (-4.4, z))]; f = solto(m, f"band{i}", (0, h + 20, z), B, {"rotation": [0, bal(200, 14), 0]}); m.cubo(f, "caveira", (0, h + 16, z + 8), (.6, 10, 14)); [m.barra(B, "corda", (s * w * .4, h - 4, z), (s * 15, 30, z + 10), .7) for s in (1, -1)]
# bandeira: o pano é cortado em 8 tiras e cada tira mostra um pedaço da caveira
m = Modelo("bandeira", (3, 5, 2)); m.an = {}; COISAS["bandeira"] = m; m.cubo("root", "madeira", (0, 24, 0), (2, 48, 2)).cubo("root", "ouro", (0, 48.8, 0), (3, 3, 3), (0, 45, 0)).cubo("root", "cinza", (0, 1, 0), (7, 2, 7)); pai = "root"; X, Y, _, _ = ONDE["caveira"]
for k in range(8):
    n = solto(m, f"t{k}", (1 + 3.2 * k, 37, 0), pai, {"rotation": [0, bal(200, 11, -k * 48), 0]}); m.cubo(n, "caveira", (2.6 + 3.2 * k, 37, 0), (3.25, 20, .5)); u = m.ossos[n]["cubes"][-1]["uv"]; u["north"] = {"uv": [X + 32 - 4 * k, Y], "uv_size": [-4, 32]}; u["south"] = {"uv": [X + 4 * k, Y], "uv_size": [4, 32]}; pai = n
# X do tesouro
m = Modelo("xis", (3, 1, 0)); m.an = {}; COISAS["xis"] = m; [m.cubo("root", "sangue", (0, .3, 0), (30, .5, 5), (0, a, 0)) for a in (45, -45)]
# bala de canhão e kanabo visual
m = Modelo("bala", (1, 1, 0)); m.an = {}; COISAS["bala"] = m; [m.cubo("root", "ferro", (0, 4, 0), t) for t in ((6, 6, 6), (7.4, 4, 4), (4, 7.4, 4), (4, 4, 7.4))]
# ---------------- a fruta: perfil de camadas por formato, textura de redemoinho por fruta
PERFIL = {"melao": [5, 6.6, 7, 6.6, 5], "chama": [4.4, 6, 5.6, 4, 2.4, 1.2], "pera": [5.6, 6.6, 6, 4.2, 3.2], "abacaxi": [5, 5.8, 5.8, 5.6, 5, 4], "estrela": [3, 6.8, 7.4, 4.4, 2.4], "uvas": [2.4, 4.4, 6, 6.8, 5.4], "maca": [5.4, 6.8, 7, 6, 4], "coracao": [2, 4.4, 6.4, 7, 5], "abacate": [5.4, 6.4, 6, 4.8, 3.4, 2.2], "escama": [4.4, 6.4, 6.8, 5.8, 3.8, 1.8], "flor": [4, 6, 6.4, 6, 7.2], "cacto": [5, 6, 6.2, 6.2, 5.2, 3.6]}
def fruta_modelo(forma):
    """modelo de bloco, pendurado no topo"""
    P = PERFIL[forma]; h = 10 / len(P); q = []; uv = lambda w, hh: {f: {"uv": [round((k * 11) % (32 - w)), 0 if f in ("up", "down") else round(32 - 32 * (i + 1) / len(P))], "uv_size": [round(w), round(w) if f in ("up", "down") else round(32 / len(P))]} for k, f in enumerate(("north", "south", "east", "west", "up", "down"))}
    for i, r in enumerate(P):
        for a, b in ((r * 2, r * 1.5), (r * 1.5, r * 2)): a, b = a * .82, b * .82; q.append({"origin": [round(-a / 2, 2), round(1 + h * i, 2), round(-b / 2, 2)], "size": [round(a, 2), round(h + .01, 2), round(b, 2)], "uv": uv(max(a, b), h)})
    cabo = lambda o, s, rot=None: q.append({"origin": o, "size": s, **({"rotation": rot, "pivot": [0, 12, 0]} if rot else {}), "uv": {f: {"uv": [33, 1], "uv_size": [6, 6]} for f in ("north", "south", "east", "west", "up", "down")}})
    cabo([-.7, 11, -.7], [1.4, 5, 1.4]); cabo([0, 12.4, -1.2], [4.6, .6, 2.4], [0, 20, 24]); cabo([-4.6, 12.6, -1], [4.6, .6, 2], [0, 30, -20])
    if forma in ("estrela", "flor"): [q.append({"origin": [-1.6, 4, -7.4], "size": [3.2, 3.2, 4], "rotation": [0, 72 * k, 0], "pivot": [0, 5, 0], "uv": {f: {"uv": [4, 10], "uv_size": [8, 8]} for f in ("north", "south", "east", "west", "up", "down")}}) for k in range(5)]
    if forma == "abacaxi": [cabo([-1, 11, -1], [2, 4.4, .7], [30, 60 * k, 0]) for k in range(6)]
    if forma == "chama": [q.append({"origin": [x, 7, z], "size": [2, 5, 2], "uv": {f: {"uv": [14, 2], "uv_size": [6, 12]} for f in ("north", "south", "east", "west", "up", "down")}}) for x, z in ((-4, -1), (2, 1), (-1, -4))]
    return {"description": {"identifier": f"geometry.{NS}.fruta_{forma}", "texture_width": 64, "texture_height": 32, "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, .5, 0]}, "bones": [{"name": "fruta", "pivot": [0, 0, 0], "cubes": q}]}
def redemoinho(w, h, cor, giro, seed, n=3):
    """textura com caracóis, a marca de toda Akuma no Mi"""
    r = acaso("giro" + seed); Y, X = np.mgrid[0:h, 0:w].astype(float); im = mancha(r, w, h, tuple(v * .9 for v in H(cor)), tuple(min(255, v * 1.08 + 8) for v in H(cor)), 255); pts = [(w * (.5 if k == 0 else r.uniform(.1, .9)), h * (.42 if k == 0 else r.uniform(.1, .95)), (.34 if k == 0 else r.uniform(.14, .24)) * min(w, h)) for k in range(n)]
    for x, y, R in pts:
        d = np.hypot(X + .5 - x, Y + .5 - y); a = np.arctan2(Y + .5 - y, X + .5 - x); m = (np.mod(d / R * 2.1 - a / TAU, 1) < .42) & (d < R * 1.1); im[m, :3] = np.array(H(giro)) * (.9 + .2 * r.random(m.sum()))[:, None]
    return im
def textura_fruta(i, f):
    t = np.zeros((32, 64, 4)); t[:, :32] = redemoinho(32, 32, f["cor"], f["giro"], i, 6); t[:, 32:] = mancha(acaso("cabo" + i), 32, 32, tuple(v * .75 for v in H(f["cabo"])), H(f["cabo"])); salva_img(t, f"{RP}/textures/{NS}/bloco/fruta_{i}.png")
# ---------------- ícones: desenhados grandes em vetor e reduzidos
K = 8
class Tela:
    def __init__(s, lado=32): s.n = lado; s.im = Image.new("RGBA", (lado * K, lado * K), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, pts): return [(x * K, y * K) for x, y in pts]
    def pol(s, pts, c): s.d.polygon(s.P(pts), fill=c); return s
    def lin(s, pts, c, w=2): s.d.line(s.P(pts), fill=c, width=int(w * K), joint="curve"); [s.bola(x, y, w / 2, c) for x, y in pts]; return s
    def bola(s, x, y, r, c, ry=None): ry = ry or r; s.d.ellipse([(x - r) * K, (y - ry) * K, (x + r) * K, (y + ry) * K], fill=c); return s
    def aro(s, x, y, r, c, w=2): s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=c, width=int(w * K)); return s
    def cx(s, a, b, c_, d, c): s.d.rectangle([a * K, b * K, c_ * K, d * K], fill=c); return s
    def fecha(s, contorno="#14101c", luz=True):
        im = s.im.resize((s.n, s.n), Image.BOX); a = np.array(im).astype(float); m = a[..., 3] > 110; a[~m] = 0; a[m, 3] = 255
        if luz: Y, X = np.mgrid[0:s.n, 0:s.n]; a[..., :3] = np.clip(a[..., :3] * (1.16 - .34 * ((X + Y) / (2 * s.n)))[..., None], 0, 255)
        if contorno: g = np.pad(m, 1); b = (g[:-2, 1:-1] | g[2:, 1:-1] | g[1:-1, :-2] | g[1:-1, 2:]) & ~m; a[b] = [*H(contorno), 255]
        return a
def espiral(t, x, y, R, c, w=2, v=2.2, gira=0): return t.lin([(x + R * k / 40 * math.cos(v * TAU * k / 40 + gira), y + R * k / 40 * math.sin(v * TAU * k / 40 + gira)) for k in range(41)], c, w)
def estrela(t, x, y, R, r, n, c, g=-90): return t.pol([(x + (R if k % 2 == 0 else r) * math.cos(math.radians(g + 180 * k / n)), y + (R if k % 2 == 0 else r) * math.sin(math.radians(g + 180 * k / n))) for k in range(2 * n)], c)
def raio(t, x, y, s, c): return t.pol([(x + 2 * s, y - 9 * s), (x - 5 * s, y + 1 * s), (x - .5 * s, y + 1 * s), (x - 2.5 * s, y + 9 * s), (x + 5.5 * s, y - 2 * s), (x + 1 * s, y - 2 * s), (x + 5 * s, y - 9 * s)], c)
def chama(t, x, y, s, c, c2=None): t.pol([(x, y - 10 * s), (x + 3 * s, y - 5 * s), (x + 5 * s, y - 7 * s), (x + 7 * s, y + 1 * s), (x + 5 * s, y + 6 * s), (x, y + 8 * s), (x - 5 * s, y + 6 * s), (x - 7 * s, y + 1 * s), (x - 5 * s, y - 3 * s), (x - 3 * s, y - 2 * s)], c); return t.pol([(x, y - 3 * s), (x + 3 * s, y + 2 * s), (x + 2.5 * s, y + 6 * s), (x - 2.5 * s, y + 6 * s), (x - 3 * s, y + 2 * s)], c2) if c2 else t
def icone_golpe(t, n, a, b, x=16, y=16):
    """a = cor, b = cor clara"""
    S = lambda *p: [(x - 16 + u, y - 16 + v) for u, v in p]; r = math.radians
    if n == "punho": t.pol(S((6, 12), (20, 9), (24, 12), (25, 21), (20, 25), (8, 24)), a); [t.pol(S((7 + 4.3 * k, 8 + .2 * k), (10.8 + 4.3 * k, 7.6 + .2 * k), (11.2 + 4.3 * k, 15), (7.4 + 4.3 * k, 15.4)), b) for k in range(4)]; t.pol(S((6, 17), (15, 17), (16, 21), (8, 21.5)), b)
    elif n in ("palma", "mao"): t.pol(S((9, 15), (23, 15), (22, 25), (18, 28), (12, 28)), a); [t.lin(S((10.5 + 3.7 * k, 16), (9.5 + 4.3 * k, 6 + abs(k - 1.5) * 1.6)), b, 3) for k in range(4)]; t.lin(S((22, 21), (27, 15)), b, 3)
    elif n == "chama": chama(t, x, y + 1, 1.25, a, b)
    elif n == "escudo": t.pol(S((16, 4), (27, 8), (26, 18), (16, 29), (6, 18), (5, 8)), a).pol(S((16, 8), (23, 10.5), (22.4, 17), (16, 24), (9.6, 17), (9, 10.5)), b)
    elif n == "bota": t.pol(S((11, 4), (19, 4), (19, 17), (27, 21), (27, 26), (11, 26)), a).pol(S((11, 4), (19, 4), (19, 8), (11, 8)), b).cx(x - 6, y + 9, x + 12, y + 11.6, b); [t.lin(S((3, 11 + 5 * k), (8, 11 + 5 * k)), b, 1.4) for k in range(3)]
    elif n == "vapor": [t.lin(S(*[(9 + 7 * k + 2.4 * math.sin(j * .9), 27 - 2.6 * j) for j in range(9)]), (b if k % 2 else a), 2.8) for k in range(3)]
    elif n == "coroa": t.pol(S((4, 24), (4, 9), (10, 16), (16, 5), (22, 16), (28, 9), (28, 24)), a).cx(x - 12, y + 6, x + 12, y + 10, b); [t.bola(x + u, y + v, 1.8, b) for u, v in ((-12, -7), (0, -11), (12, -7))]
    elif n == "raio": raio(t, x, y, 1.35, a); raio(t, x + .4, y, .8, b)
    elif n == "mira": t.aro(x, y, 10, a, 2.4).aro(x, y, 5, b, 1.6).bola(x, y, 1.8, b); [t.lin(S(p, q), a, 2) for p, q in (((16, 2), (16, 8)), ((16, 24), (16, 30)), ((2, 16), (8, 16)), ((24, 16), (30, 16)))]
    elif n == "brilho": [estrela(t, x + u, y + v, R, R * .3, 4, c_) for u, v, R, c_ in ((-4, -3, 9, a), (7, 6, 7, b), (7, -8, 5, a), (-7, 9, 4, b))]
    elif n == "cruz": t.pol(S((12, 3), (20, 3), (20, 12), (29, 12), (29, 20), (20, 20), (20, 29), (12, 29), (12, 20), (3, 20), (3, 12), (12, 12)), a).cx(x - 1.6, y - 9, x + 1.6, y + 9, b).cx(x - 9, y - 1.6, x + 9, y + 1.6, b)
    elif n == "pilar": t.pol(S((10, 28), (11, 3), (21, 3), (22, 28)), a).cx(x - 2, y - 13, x + 2, y + 12, b).bola(x, y + 12, 11, a, 3).bola(x, y + 12, 6, b, 1.6)
    elif n == "sol": estrela(t, x, y, 14, 9, 10, a).bola(x, y, 7.6, b)
    elif n == "asa": [t.lin(S((5, 24 - 2 * k), (14 + 2 * k, 17 - 3 * k), (27 - k, 6 + 5 * k)), (b if k % 2 else a), 3.6) for k in range(4)]
    elif n == "espada": t.pol(S((26, 3), (29, 6), (13, 22), (10, 19)), b).lin(S((7, 16), (16, 25)), a, 2.8).lin(S((11.5, 20.5), (5, 27)), a, 3)
    elif n == "lanca": t.lin(S((5, 27), (20, 12)), a, 2.4).pol(S((29, 3), (25, 15), (17, 7)), b)
    elif n == "floco": [t.lin([(x, y), (x + 12 * math.cos(r(60 * k)), y + 12 * math.sin(r(60 * k)))], a, 2.2).lin([(x + 11 * math.cos(r(60 * k + 20)), y + 11 * math.sin(r(60 * k + 20))), (x + 6 * math.cos(r(60 * k)), y + 6 * math.sin(r(60 * k))), (x + 11 * math.cos(r(60 * k - 20)), y + 11 * math.sin(r(60 * k - 20)))], b, 1.4) for k in range(6)]
    elif n == "ave": t.pol(S((16, 12), (29, 5), (25, 16), (18, 19), (20, 28), (16, 24), (12, 28), (14, 19), (7, 16), (3, 5)), a).bola(x, y - 6, 3, b).pol(S((16, 6), (17, 2), (19, 8)), b)
    elif n == "onda": t.pol(S((2, 28), (4, 15), (12, 6), (22, 5), (27, 11), (22, 15), (19, 11), (14, 14), (15, 21), (29, 24), (30, 28)), a).lin(S((5, 24), (9, 13), (17, 8)), b, 1.8)
    elif n == "fera": t.pol(S((4, 8), (9, 4), (12, 9), (20, 9), (28, 16), (27, 19), (18, 19), (26, 23), (20, 27), (9, 25), (4, 17)), a).pol(S((14, 12), (18, 13), (14, 15)), b); [t.pol(S((19 + 3 * k, 19), (21 + 3 * k, 19), (20 + 3 * k, 22)), b) for k in range(3)]
    elif n == "chuva": [t.lin(S((8 + 6 * k + 3, 4 + 3 * (k % 2)), (5 + 6 * k, 17 + 3 * (k % 2))), (a if k % 2 else b), 2.4) for k in range(4)]; t.bola(x, y + 10, 11, a, 3)
    elif n == "esfera": t.bola(x, y, 12, a).bola(x - 3, y - 3, 5, b).aro(x, y, 13.5, b, 1.2)
    elif n == "estrela": estrela(t, x, y, 14, 6, 5, a); estrela(t, x, y + .4, 7, 3, 5, b)
    elif n == "espelho": t.pol(S((16, 3), (27, 12), (22, 27), (10, 27), (5, 12)), a).pol(S((16, 7), (23, 13), (16, 15), (9, 13)), b).pol(S((15, 18), (19, 24), (12, 24)), b)
    elif n == "espiral": espiral(t, x, y, 13, a, 3.4); espiral(t, x, y, 12, b, 1.3)
    elif n == "buraco": t.bola(x, y + 1, 13, a, 11); espiral(t, x, y + 1, 11, b, 1.8, 2); t.bola(x, y + 1, 4, "#050208")
    elif n == "rachadura": [t.lin([(x, y), (x + 6 * math.cos(r(q)), y + 6 * math.sin(r(q))), (x + 9 * math.cos(r(q + 24)), y + 9 * math.sin(r(q + 24))), (x + 14 * math.cos(r(q + 6)), y + 14 * math.sin(r(q + 6)))], (a if k % 2 else b), 2.3) for k, q in enumerate((10, 75, 140, 200, 262, 322))]
    elif n == "cupula": t.d.pieslice([(x - 13) * K, (y - 8) * K, (x + 13) * K, (y + 18) * K], 180, 360, fill=a); t.d.arc([(x - 6) * K, (y - 8) * K, (x + 6) * K, (y + 18) * K], 180, 360, fill=b, width=12); t.lin(S((3, 21.5), (29, 21.5)), b, 2)
    elif n == "coracao": t.bola(x - 5.4, y - 4, 6.4, a).bola(x + 5.4, y - 4, 6.4, a).pol(S((5, 15), (27, 15), (16, 29)), a).bola(x - 5.6, y - 5, 2.6, b)
    elif n == "seta": t.pol(S((16, 3), (27, 14), (20, 14), (20, 22), (12, 22), (12, 14), (5, 14)), a).cx(x - 8, y + 8.5, x + 8, y + 11.5, b)
    elif n == "agulha": t.pol(S((29, 3), (18, 17), (15, 14)), b).lin(S((16, 16), (6, 26)), a, 4).lin(S((10, 15), (17, 22)), a, 2.4)
    elif n == "troca": t.lin(S((6, 11), (22, 11)), a, 3).pol(S((21, 5), (29, 11), (21, 17)), a).lin(S((26, 21), (10, 21)), b, 3).pol(S((11, 15), (3, 21), (11, 27)), b)
    elif n == "gota": t.pol(S((16, 3), (25, 17), (23, 25), (16, 29), (9, 25), (7, 17)), a).pol(S((16, 13), (20, 20), (16, 25), (12, 20)), b)
    elif n == "meteoro": t.pol(S((30, 2), (19, 24), (8, 13)), b).bola(x - 4, y + 4, 8.4, a).bola(x - 6, y + 2, 2, b).bola(x - 2, y + 6, 2.4, b)
    elif n == "dragao": t.pol(S((3, 14), (11, 9), (14, 2), (18, 9), (24, 4), (23, 12), (29, 20), (22, 28), (17, 21), (4, 20)), a).bola(x - 1, y - 2, 1.9, b).lin(S((5, 17.4), (14, 17.4)), b, 1.3).lin(S((6, 15), (2, 9), (5, 5)), b, 1.2)
    elif n == "sopro": t.pol(S((2, 16), (11, 10), (30, 4), (26, 16), (30, 28), (11, 22)), a).pol(S((7, 16), (15, 13), (25, 10), (22, 16), (25, 22), (15, 19)), b)
    elif n == "corte": t.pol(S((4, 27), (9, 11), (21, 4), (29, 4), (20, 11), (13, 20)), a).pol(S((9, 21), (13, 13), (22, 7), (16, 13)), b)
    elif n == "tornado": [t.bola(x + (k % 2) * 2 - 1, y - 11 + 5.2 * k, 13 - 2.5 * k, (a if k % 2 == 0 else b), 2.9) for k in range(5)]
    elif n == "porrete": t.lin(S((6, 26), (13, 19)), b, 3.4).lin(S((14, 18), (25, 7)), a, 9); [t.bola(x - 16 + u, y - 16 + v, 1.2, b) for u, v in ((15, 15), (20, 16), (18, 10), (24, 10), (22, 5))]
    elif n == "nuvem": [t.bola(x - 16 + u, y - 16 + v, q, a) for u, v, q in ((9, 19, 6.4), (16, 14, 8), (23, 18, 6.6), (16, 21, 6))]; t.bola(x - 2, y - 4, 3.4, b)
    elif n == "pe": t.pol(S((11, 3), (20, 3), (20, 18), (28, 23), (28, 28), (9, 28)), a); [t.bola(x + 2 + 3 * k, y + 11.6, 1.5, b) for k in range(4)]
    elif n == "flor": [t.bola(x + 8 * math.cos(r(60 * k)), y + 8 * math.sin(r(60 * k)), 5.4, a) for k in range(6)]; t.bola(x, y, 5, b)
    elif n == "rede": [t.lin(S((16 + 13 * math.cos(r(45 * k)), 16 + 13 * math.sin(r(45 * k))), (16, 16)), a, 1.6) for k in range(8)]; [t.aro(x, y, q, b, 1.6) for q in (5, 9, 13)]
    elif n == "olho": t.pol(S((2, 16), (9, 9), (16, 7), (23, 9), (30, 16), (23, 23), (16, 25), (9, 23)), b).bola(x, y, 6.4, a).bola(x, y, 2.6, "#0a0610")
    elif n == "lua": t.pol([(x + 13 * math.cos(r(q)), y + 13 * math.sin(r(q))) for q in range(40, 321, 14)] + [(x + 4 + 9 * math.cos(r(q)), y + 9 * math.sin(r(q))) for q in range(310, 49, -14)], a)
    elif n == "espinhos": [t.pol(S((3 + 6 * k, 28), (6.5 + 6 * k, 5 + 5 * (k % 2)), (10 + 6 * k, 28)), (a if k % 2 else b)) for k in range(4)]
    elif n == "caveira": t.bola(x, y - 3, 10.5, b).cx(x - 6, y + 4, x + 6, y + 11, b); [t.bola(x + 4.4 * s, y - 2, 2.9, "#120c1a") for s in (1, -1)]; t.pol(S((16, 16.4), (18, 20), (14, 20)), "#120c1a"); [t.cx(x - 3.6 + 3.2 * k, y + 7, x - 2.6 + 3.2 * k, y + 11, "#120c1a") for k in range(3)]
    elif n == "moeda": t.bola(x, y, 12, a).aro(x, y, 9.6, b, 1.4).lin(S((13, 9), (13, 23)), b, 2).lin(S((13, 10), (18, 10), (19, 13), (17, 16), (13, 16)), b, 2).lin(S((17, 16), (20, 19), (18, 22), (13, 22)), b, 2)
    elif n == "mapa": t.pol(S((4, 7), (12, 4), (20, 8), (28, 5), (28, 25), (20, 28), (12, 24), (4, 27)), "#e0c48a").lin(S((7, 21), (11, 17), (16, 18), (19, 14)), "#8a5a2c", 1.3).lin(S((20, 9), (25, 14)), "#c8202c", 2).lin(S((25, 9), (20, 14)), "#c8202c", 2)
    elif n == "bau": t.cx(x - 12, y - 2, x + 12, y + 11, "#8a5428").pol(S((4, 14), (6, 7), (26, 7), (28, 14)), "#a86a34").cx(x - 12, y - 3, x + 12, y - .8, a).cx(x - 2, y - 4, x + 2, y + 2, b)
    elif n == "algema": t.aro(x - 6, y + 2, 7, a, 3).aro(x + 6, y - 2, 7, b, 3)
    elif n == "navio": t.pol(S((3, 19), (29, 19), (24, 27), (8, 27)), "#8a5428").cx(x - 1, y - 13, x + 1, y + 4, "#5e3a1c").pol(S((17.5, 4), (27, 16), (17.5, 16)), b).pol(S((14, 6), (14, 16), (6, 16)), a)
    elif n == "canhao": t.lin(S((8, 20), (25, 10)), a, 7.6).bola(x - 5, y + 7, 5.4, "#6e4422").bola(x - 5, y + 7, 2, b)
    else: raise KeyError(n)
    return t
ICONES = sorted({g["icone"] for f in FRUTAS.values() for g in f["golpes"]} | {"moeda", "mapa", "bau", "algema", "navio", "canhao", "caveira", "olho", "coroa", "punho"})
GLIFO = {"espiral": "espiral", "chama": "chama", "floco": "floco", "raio": "raio", "estrela": "estrela", "rachadura": "rachadura", "cruz": "cruz", "gota": "gota", "dragao": "dragao", "flor": "flor", "tornado": "tornado"}
def claro(c, k=.5): return "#%02x%02x%02x" % tuple(round(v + (255 - v) * k) for v in H(c))
def escuro(c, k=.6): return "#%02x%02x%02x" % tuple(round(v * k) for v in H(c))
def lum(c): r, g, b = H(c); return .3 * r + .59 * g + .11 * b
def icone_fruta(i, f):
    P = PERFIL[f["forma"]]; n = len(P); esq = [(16 - r * 1.5, 28 - 19 * (k + .5) / n) for k, r in enumerate(P)]; dir_ = [(32 - x, y) for x, y in esq][::-1]; c = [(16 - P[0], 29), *esq, (16 - P[-1] * .6, 8.4), (16 + P[-1] * .6, 8.4), *dir_, (16 + P[0], 29)]; t = Tela().pol(c, "#ffffff"); a = t.fecha(None, False); m = a[..., 3] > 0; tx = redemoinho(32, 32, f["cor"], f["giro"], i + "ic", 1); Y, X = np.mgrid[0:32, 0:32]
    gg = Tela(); [espiral(gg, x, y, R, "#ffffff", 1.25, 1.7, g) for x, y, R, g in ((16, 19.5, 6, 0), (10.4, 24, 3.4, 2), (22, 24, 3.4, 1), (12, 13.4, 2.6, 3), (20.6, 13.6, 2.6, 4))]; e = gg.fecha(None, False)[..., 3] > 0
    o = np.zeros((32, 32, 4)); luz = np.clip(1.22 - .5 * ((X - 9) ** 2 + (Y - 12) ** 2) ** .5 / 20, .55, 1.25); o[m] = np.dstack([np.array(H(f["cor"]))[None, None] * luz[..., None], np.full((32, 32), 255.)])[m]; q = m & e; o[q] = np.dstack([np.array(H(f["giro"]))[None, None] * luz[..., None], np.full((32, 32), 255.)])[q]
    cb = Tela().lin([(16, 9), (17, 5), (20, 2.6)], f["cabo"], 2).pol([(17, 6), (24, 3.4), (27, 7), (21, 8.6)], claro(f["cabo"], .15)).pol([(15.4, 7), (9, 3.6), (6, 7), (11, 9)], f["cabo"]); z = cb.fecha(None); w = z[..., 3] > 0; o[w] = z[w]; g = o[..., 3] > 0; p = np.pad(g, 1); b = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~g; o[b] = [*H(escuro(f["giro"], .45)), 255]; return o
def orbe_img(i, f, n=32):
    c, g = f["cor"], f["giro"]; Y, X = np.mgrid[0:n, 0:n] + .5; d = np.hypot(X - n / 2, Y - n / 2) / (n / 2); l = np.clip(1.35 - np.hypot(X - n * .34, Y - n * .3) / n * 1.15, .45, 1.35); o = np.dstack([np.clip(np.array(H(c))[None, None] * l[..., None], 0, 255), np.where(d < .9, 255., 0)]); o[(d < .9) & (d > .76), :3] = H(g); o[(d >= .9) & (d < .99)] = [*H(claro(c, .6)), 255]
    t = Tela(); em = ("#ffffff" if lum(c) < 150 else escuro(g, .55)); icone_golpe(t, f["glifo"], em, (claro(c, .55) if lum(c) < 150 else g)); z = Image.fromarray(t.fecha(None, False).astype("uint8")).resize((20, 20), Image.BOX); z = np.array(z).astype(float); w = z[..., 3] > 120; o[6:26, 6:26][w] = [0, 0, 0, 255]; o[6:26, 6:26][w, :3] = z[w, :3]; o[(np.hypot(X - 10, Y - 8.5) < 2.2)] = [255, 255, 255, 255]; return o
def textura_orbe(i, f):
    t = np.zeros((32, 64, 4)); q = mancha(acaso("orbe" + i), 32, 32, tuple(v * .8 for v in H(f["cor"])), H(claro(f["cor"], .25)), 90); o = orbe_img(i, f); w = o[..., 3] > 0; q[w] = o[w]; q[..., 3] = 90; t[:, :32] = q; t[:, 32:] = mancha(acaso("orbe2" + i), 32, 32, H(f["giro"]), H(f["cor"]), 70); salva_img(t, f"{RP}/textures/{NS}/orbe/{i}.png")
def item(n, a): salva_img(a, f"{RP}/textures/{NS}/item/{n}.png")
def espada_ic(lam, fio, cabo, guarda, grossa=2.6, cruz=False, curva=3):
    t = Tela(); pts = [(9 + 1.95 * k, 22.4 - 2. * k - curva * math.sin(math.pi * k / 10) * .25) for k in range(11)]; t.lin(pts, lam, grossa).lin([(x + .7, y + .7) for x, y in pts], fio, .9).lin([(9, 22.5), (4, 27.5)], cabo, 2.6); t.lin([(5.4, 17.6), (13.6, 26)] if cruz else [(7, 20.2), (11.4, 24.8)], guarda, 2.2); return t.bola(3.6, 28, 1.5, guarda).fecha()
def icones():
    for i, f in FRUTAS.items(): textura_fruta(i, f); textura_orbe(i, f); item("fruta_" + i, icone_fruta(i, f)); item("orbe_" + i, orbe_img(i, f))
    for i, f in FRUTAS.items():
        for n in {g["icone"] for g in f["golpes"]}: c = f["cor"]; t = icone_golpe(Tela(), n, c if lum(c) > 60 else claro(c, .25), claro(c, .62)); salva_img(t.fecha(), f"{RP}/textures/{NS}/ui/{i}_{n}.png")
    for n, (a, b) in {"punho": ("#2a1420", "#c83c6c"), "olho": ("#c82c50", "#ffe8ee"), "coroa": ("#a01438", "#ff7090"), "caveira": ("#888", "#f2eee0"), "moeda": ("#e0a428", "#fff0a8"), "mapa": ("#c8202c", "#fff"), "bau": ("#e0a428", "#fff0a8"), "navio": ("#d8d0b8", "#fffaf0"), "escudo": ("#3a6ab8", "#a8ccff"), "bota": ("#7a4e2c", "#d8a868"), "espada": ("#8a5a2c", "#dfe8f0"), "flor": ("#4c9a3a", "#ffe07a"), "troca": ("#6a7080", "#c8d0e0"), "estrela": ("#e0a428", "#fff0a8")}.items(): salva_img(icone_golpe(Tela(), n, *(H2(c) for c in (a, b))).fecha(), f"{RP}/textures/{NS}/ui/g_{n}.png")
    # cadeado (golpe ainda preso) e engrenagem
    salva_img(Tela().aro(16, 12, 6.4, "#9098a8", 3).cx(7, 14, 25, 28, "#5a6070").bola(16, 20, 2.4, "#1a1c24").cx(15, 20, 17, 25, "#1a1c24").fecha(), f"{RP}/textures/{NS}/ui/g_cadeado.png"); salva_img(estrela(Tela(), 16, 16, 14, 10, 8, "#8a92a4").bola(16, 16, 8, "#c8d0e0").bola(16, 16, 3.6, "#3a4050").fecha(), f"{RP}/textures/{NS}/ui/g_config.png")
    item("sabre", espada_ic("#aeb9c8", "#eef4fa", "#6a3c1c", "#e0a428", 3, curva=7)); item("wado", espada_ic("#b8c4d2", "#ffffff", "#f4f6fa", "#e0a428")); item("enma", espada_ic("#1c1428", "#9a4cff", "#6c3aa0", "#e0a428")); item("shusui", espada_ic("#181820", "#d03038", "#9c1420", "#4a4e58", 3)); item("yoru", espada_ic("#12121a", "#6cf09c", "#15151c", "#e0a428", 4, True, 0))
    item("chapeu_palha", Tela().bola(16, 21, 14, "#e0b44c", 5).bola(16, 15, 8.4, "#eec860", 8).cx(7.6, 16, 24.4, 19.6, "#c8202c").fecha()); item("quepe_marinha", Tela().bola(16, 12, 12, "#f4f6fa", 6).cx(6, 15, 26, 20, "#1d3a78").pol([(5, 20), (27, 20), (23, 25), (9, 25)], "#14284e").bola(16, 13, 2.4, "#e0a428").fecha()); item("bandana_pirata", Tela().pol([(5, 18), (8, 8), (16, 5), (24, 8), (27, 18)], "#c8303a").pol([(25, 16), (30, 26), (26, 27), (23, 18)], "#a01c28").bola(11, 12, 1.4, "#fff").bola(18, 10, 1.4, "#fff").bola(21, 15, 1.4, "#fff").fecha())
    cam = lambda c, d, e, f2: Tela().pol([(8, 5), (13, 7), (19, 7), (24, 5), (30, 12), (26, 17), (24, 15), (24, 28), (8, 28), (8, 15), (6, 17), (2, 12)], c).pol([(13, 7), (19, 7), (18, 28), (14, 28)], d).lin([(12, 8), (11.5, 27)], e, 1.3).lin([(20, 8), (20.5, 27)], e, 1.3).cx(8, 21, 24, 23.4, f2); item("casaco_capitao", cam("#b8202a", "#f4f6fa", "#e0a428", "#e0a428").fecha()); item("casaco_marinha", cam("#f4f6fa", "#dfe4ec", "#1d3a78", "#1d3a78").fecha()); item("camisa_pirata", cam("#e8e8ee", "#2c2c38", "#2a4a90", "#7a4e2c").fecha())
    cal = lambda c, d: Tela().pol([(8, 4), (24, 4), (26, 28), (18, 28), (16, 13), (14, 28), (6, 28)], c).cx(8, 4, 24, 7.6, d).fecha(); item("calca_marinha", cal("#24447c", "#15151c")); item("calca_pirata", cal("#6e4828", "#c8303a")); item("botas_pirata", Tela().pol([(4, 8), (12, 8), (12, 20), (15, 23), (15, 27), (4, 27)], "#6e4422").pol([(17, 8), (25, 8), (25, 20), (29, 23), (29, 27), (17, 27)], "#7e5230").cx(4, 8, 12, 11, "#a06c3c").cx(17, 8, 25, 11, "#a06c3c").fecha()); item("haki_bracos", icone_golpe(Tela(), "punho", "#1a0c16", "#a01c50").fecha())
    g = lambda n, a, b: icone_golpe(Tela(), n, a, b).fecha(); item("berry", g("moeda", "#e0a428", "#fff0a8")); item("mapa_tesouro", g("mapa", "#fff", "#fff")); item("navio", g("navio", "#d8d0b8", "#fffaf0")); item("algema", g("algema", "#6c9a88", "#a8d4c4")); item("kairoseki", Tela().pol([(6, 20), (11, 8), (20, 5), (27, 13), (25, 24), (15, 28)], "#7cae9c").pol([(11, 8), (20, 5), (18, 14)], "#c4ead8").pol([(18, 14), (27, 13), (25, 24)], "#5a8676").fecha())
    def saco(): t = Tela().bola(16, 20, 10, "#a87a44", 9).pol([(12, 12), (20, 12), (23, 5), (9, 5)], "#c09258").cx(10.6, 10.6, 21.4, 13, "#6a4420"); return icone_golpe(t, "moeda", "#e0a428", "#fff0a8", 16, 16) and t
    t = Tela().bola(16, 20, 10.4, "#a87a44", 9).pol([(12, 12), (20, 12), (23, 5), (9, 5)], "#c09258").cx(10.6, 10.6, 21.4, 13, "#6a4420").bola(16, 20.6, 4.6, "#e0a428").bola(16, 20.6, 2, "#fff0a8"); item("saco_berries", t.fecha())
    t = Tela().cx(5, 2, 27, 30, "#e4cc94").cx(8, 9, 24, 21, "#8a6a42").lin([(8, 5.6), (24, 5.6)], "#3a2412", 2).lin([(9, 25), (23, 25)], "#3a2412", 1.6).bola(16, 13.6, 3, "#e8c49c").pol([(10, 21), (12, 17), (20, 17), (22, 21)], "#b8202a"); item("cartaz", t.fecha()); item("diario", Tela().cx(6, 3, 26, 29, "#6a2c1c").cx(6, 3, 9, 29, "#3e180e").cx(11, 6, 24, 26, "#8a3c26").bola(17.5, 13, 4, "#f2eee0").cx(15.5, 15, 19.5, 18.6, "#f2eee0").bola(16, 12.6, 1, "#120c1a").bola(19, 12.6, 1, "#120c1a").lin([(12, 21), (23, 21)], "#e0a428", 1.4).fecha()); item("bandeira", Tela().cx(5, 2, 7.4, 30, "#7a4e2c").pol([(7.4, 3), (29, 5), (26, 12), (29, 20), (7.4, 19)], "#101018").bola(17, 10, 4, "#f2eee0").cx(15, 12, 19, 16, "#f2eee0").bola(15.5, 10, 1.1, "#101018").bola(18.5, 10, 1.1, "#101018").fecha())
    item("bala", Tela().bola(16, 17, 11, "#3c4048").bola(12, 13, 3, "#8a90a0").fecha())
def H2(c): return "#" + "".join(x * 2 for x in c[1:]) if len(c) == 4 else c
def bloco_kairoseki():
    r = acaso("kairo"); t = mancha(r, 16, 16, H("#5a8676"), H("#a0d0c0")); veios(r, t, 4, H("#d8fff0"), 255); t[[0, 15], :, :3] *= .7; t[:, [0, 15], :3] *= .7; salva_img(t, f"{RP}/textures/{NS}/bloco/kairoseki.png")
def gera_mundo():
    for m in list(GENTE.values()) + list(COISAS.values()): m.salva()
    for fo in PERFIL: grava(f"{RP}/models/blocks/fruta_{fo}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [fruta_modelo(fo)]})
    N = f"animation.{NS}"; A = {f"{N}.v.{n}": {"loop": True, "bones": m.an} for n, m in {**GENTE, **COISAS}.items() if m.an}
    for n, m in GENTE.items(): A[f"{N}.v.{n}"] = {"loop": True, "bones": {**m.an, "head": {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}, **{o: {"rotation": [f"math.cos(q.modified_distance_moved*38.17+{k})*{a}*math.min(1,q.modified_move_speed*3)" + (f"-math.sin(v.attack_time*180)*110" if o == "rightArm" else ""), 0, 0]} for o, k, a in (("rightArm", 180, 40), ("leftArm", 0, 40), ("rightLeg", 0, 55), ("leftLeg", 180, 55))}}}
    grava(f"{RP}/animations/mundo.animation.json", {"format_version": "1.8.0", "animations": A}); icones(); bloco_kairoseki()
if __name__ == "__main__": gera_mundo(); print({n: m.n() for n, m in {**GENTE, **COISAS}.items()})
