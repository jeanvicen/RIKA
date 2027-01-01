"""Gera itens, entidades, modelos, texturas, animações, partículas e manifests do Criador da Existência. Os scripts do BP são escritos à mão.
Uso: python3 gerar.py | python3 sons.py | node imagens.js (precisa de THREE_DIR) | python3 gerar.py pacote"""
import json, math, os, random, sys, zipfile
import numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); BP, RP = RAIZ + "/Criador_NJ_BP", RAIZ + "/Criador_NJ_RP"
VERSAO = [1, 0, 0]; N = "criador"; SAIDA = RAIZ + "/arquivos/Criador-da-Existencia-NJ-v1.0.0.mcaddon"
def grava(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n" if "/models/" in p else json.dumps(d, ensure_ascii=False, indent=1) + "\n")

if sys.argv[1:] == ["pacote"]:
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base in (BP, RP):
            for pasta, _, arqs in sorted(os.walk(base)):
                for a in sorted(arqs): p = os.path.join(pasta, a); i = zipfile.ZipInfo(os.path.relpath(p, RAIZ), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(p, "rb").read())
    print(SAIDA, os.path.getsize(SAIDA)); sys.exit()

rnd = np.random.default_rng(15); random.seed(15); TAU = math.pi * 2
TX = f"textures/{N}"; os.makedirs(f"{RP}/{TX}", exist_ok=True)
def img(nome, a): Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f"{RP}/{TX}/{nome}.png")
def mapa(v, *cores):   # v de 0 a 1 em degraus de cor
    v = np.clip(v, 0, 1); c = np.array(cores, float); k = v * (len(c) - 1); i = np.minimum(k.astype(int), len(c) - 2); return c[i] + (c[i + 1] - c[i]) * (k - i)[..., None]
GR = rnd.random((32, 32, 32))
def ruido3(x, y, z, f):   # ruído suave sem emenda na esfera
    x, y, z = x * f + 40, y * f + 40, z * f + 40; X, Y, Z = (np.floor(q).astype(int) for q in (x, y, z)); s = lambda t: t * t * (3 - 2 * t); a, b, c = s(x - X), s(y - Y), s(z - Z); g = lambda i, j, k: GR[(X + i) % 32, (Y + j) % 32, (Z + k) % 32]
    l = lambda p, q, t: p + (q - p) * t; return l(l(l(g(0, 0, 0), g(1, 0, 0), a), l(g(0, 1, 0), g(1, 1, 0), a), b), l(l(g(0, 0, 1), g(1, 0, 1), a), l(g(0, 1, 1), g(1, 1, 1), a), b), c)
def esf(w, h): v, u = np.mgrid[0:h, 0:w]; la = (v + .5) / h * math.pi; lo = (u + .5) / w * TAU; return np.sin(la) * np.cos(lo), np.cos(la), np.sin(la) * np.sin(lo)
def fbm(x, y, z, f, o=4): return sum(ruido3(x, y, z, f * 2 ** i) / 2 ** i for i in range(o)) / sum(1 / 2 ** i for i in range(o))

# ---------------------------------------------------------------- malhas
class Malha:
    def __init__(s): s.p, s.n, s.u, s.f = [], [], [], []
    def q(s, pts, uvs, nor, dois=False):
        b = len(s.p); s.p += pts; s.u += uvs; s.n += nor if len(nor) == len(pts) else [nor[0]] * len(pts); k = [b + i for i in range(len(pts))]; s.f.append([[i, i, i] for i in k])
        if dois: s.f.append([[i, i, i] for i in k[::-1]])
    def json(s): r = lambda l, c=3: [[round(float(v), c) for v in x] for x in l]; return {"normalized_uvs": True, "positions": r(s.p), "normals": r(s.n), "uvs": r(s.u, 4), "polys": s.f}
def gira(perfil, n=24, dois=True, rep=1, eixo="y"):
    """superfície de revolução. perfil: lista de (raio, altura, v)"""
    m = Malha(); P = lambda r, y, a: (r * math.cos(a), y, r * math.sin(a)) if eixo == "y" else (r * math.cos(a), r * math.sin(a), y)
    for (r0, y0, v0), (r1, y1, v1) in zip(perfil, perfil[1:]):
        for i in range(n):
            a, b = i / n * TAU, (i + 1) / n * TAU; u0, u1 = i / n * rep, (i + 1) / n * rep; c = (a + b) / 2; dr, dy = r1 - r0, y1 - y0; L = math.hypot(dr, dy) or 1; nr, ny = -dy / L, dr / L; no = P(nr, ny, c); no = tuple(-v for v in no)
            m.q([P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [no], dois)
    return m
def esfera(r, la=12, lo=20, dois=False, corte=1): return gira([(r * math.sin(i / la * math.pi * corte), r * math.cos(i / la * math.pi * corte), 1 - i / la) for i in range(la + 1)], lo, dois)
anel = lambda r0, r1, n=32, rep=1, eixo="y", y=0: gira([(r0, y, 0), (r1, y, 1)], n, True, rep, eixo)
def osso(nome, pai=None, malha=None, pivo=(0, 0, 0), rot=None): return {"name": nome, **({"parent": pai} if pai else {}), "pivot": list(pivo), **({"rotation": list(rot)} if rot else {}), **({"poly_mesh": malha.json()} if malha else {})}
def geo(nome, ossos, caixa=(4, 4, 0), tw=64, th=64): grava(f"{RP}/models/entity/{N}_{nome}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{N}.{nome}", "texture_width": tw, "texture_height": th, "visible_bounds_width": caixa[0], "visible_bounds_height": caixa[1], "visible_bounds_offset": [0, caixa[2], 0]}, "bones": ossos}]})

# ---------------------------------------------------------------- entidades: uma lista de camadas (geometria, material, texturas por cor, movimento da textura)
MAT = {"normal": "entity_alphatest", "solido": "entity_alphatest", "brilho": "charged_creeper", "fantasma": "warden_bioluminescent_layer", "atlas": "entity_emissive_alpha"}
PROPS = lambda cores: {f"{N}:tam": {"type": "float", "range": [0.0, 64.0], "default": 1.0, "client_sync": True}, f"{N}:cor": {"type": "int", "range": [0, max(1, cores - 1)], "default": 0, "client_sync": True}, f"{N}:fim": {"type": "bool", "default": False, "client_sync": True}}
P = lambda n: f"q.property('{N}:{n}')"; ANIM = {}; RC = {}
def servidor(nome, cores, comp=None, grupos=None, eventos=None, desc=None):
    base = {"minecraft:type_family": {"family": [N, "inanimate"]}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:fire_immune": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_air": True, "breathes_lava": True, "breathes_solids": True}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:custom_hit_test": {"hitboxes": [{"width": 0, "height": 0, "pivot": [0, -50, 0]}]}, "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 200, "max_dropped_ticks": 0, "use_motion_prediction_hints": False}}}
    grava(f"{BP}/entities/{nome}.json", {"format_version": "1.26.30", "minecraft:entity": {"description": {"identifier": f"{N}:{nome}", "is_spawnable": False, "is_summonable": True, "properties": PROPS(cores), **(desc or {})}, **({"component_groups": grupos} if grupos else {}), "components": comp if comp is not None else base, **({"events": eventos} if eventos else {})}})
def cliente(nome, camadas, anim, pre=(), cores=1, nascer=.35):
    mats, tex, geos, rcs = {}, {}, {}, []
    for i, (g, m, t, *uv) in enumerate(camadas):
        uv = uv[0] if uv else None; mats[m] = MAT[m]; geos[f"g{i}"] = f"geometry.{N}.{g}"; ts = t if isinstance(t, list) else [t] * 1
        for k, x in enumerate(ts): tex[f"t{i}_{k}"] = f"{TX}/{x}"
        rc = {"geometry": f"Geometry.g{i}", "materials": [{"*": f"Material.{m}"}], "textures": [f"Texture.t{i}_0"]}
        if len(ts) > 1: rc["arrays"] = {"textures": {"Array.cor": [f"Texture.t{i}_{k}" for k in range(len(ts))]}}; rc["textures"] = [f"Array.cor[{P('cor')}]"]
        if m in ("solido", "brilho", "fantasma"): rc["ignore_lighting"] = True
        if m == "brilho": rc["overlay_color"] = {"r": 1., "g": 1., "b": 1., "a": 1.}; rc["uv_anim"] = {"offset": uv or [0., 0.], "scale": [1., 1.]}
        if m == "fantasma": rc["color"] = {"r": 1., "g": 1., "b": 1., "a": "v.alfa"}
        RC[f"controller.render.{N}.{nome}_{i}"] = rc; rcs.append(f"controller.render.{N}.{nome}_{i}")
    ANIM[f"animation.{N}.{nome}"] = {"loop": True, "bones": anim}
    grava(f"{RP}/entity/{nome}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"{N}:{nome}", "materials": mats, "textures": tex, "geometry": geos, "animations": {"vive": f"animation.{N}.{nome}"}, "scripts": {"initialize": ["v.sai=0.0;", "v.alfa=1.0;", "v.p=0.0;"], "pre_animation": ["v.t=q.life_time;", f"v.sai={P('fim')}?math.min(1.0,v.sai+q.delta_time*1.5):0.0;", f"v.e={P('tam')}*(1.0-math.pow(1.0-math.clamp(v.t/{nascer},0.0,1.0),3.0))*(1.0-v.sai);", *pre], "animate": ["vive"]}, "render_controllers": rcs}}})
def efeito(nome, camadas, anim, pre=(), cores=1, nascer=.35): cliente(nome, camadas, anim, pre, cores, nascer); servidor(nome, cores)

# ---- planetas: seis mundos, com atmosfera que brilha
U = 16
x, y, z = esf(96, 48); n1, n2 = fbm(x, y, z, 2.1), fbm(x, y, z, 5)
terra = np.where((n1 > .52)[..., None], mapa((n1 - .52) * 4 + n2 * .3, (60, 140, 52), (112, 176, 66), (150, 128, 84)), mapa(n1 * 1.7, (14, 38, 120), (26, 88, 190), (64, 160, 226))); terra = np.where((abs(y) > .86 - n2 * .15)[..., None], (236, 246, 255), terra); terra = np.where((fbm(x, y * 2, z, 4) > .6)[..., None], terra * .25 + 190, terra)
fogo = mapa(np.clip((fbm(x, y, z, 3.4) - .32) * 2.6, 0, 1), (255, 226, 120), (255, 120, 24), (150, 26, 12), (48, 14, 14), (30, 10, 12)); gelo = mapa(np.clip((n2 - .3) * 2.3, 0, 1), (255, 255, 255), (176, 226, 255), (92, 164, 236), (44, 88, 180))
gas = mapa((np.sin(y * 17 + n1 * 5) * .5 + .5) * .8 + n2 * .2, (255, 236, 176), (240, 190, 96), (206, 128, 56), (255, 214, 140)); crist = mapa(np.clip((n2 - .28) * 2.2, 0, 1), (255, 200, 255), (206, 110, 255), (110, 44, 206), (48, 18, 110)); lua = mapa(np.clip((n2 - .25) * 2, 0, 1), (90, 88, 104), (150, 148, 160), (214, 212, 216))
for _ in range(26):   # crateras da lua
    c = rnd.normal(size=3); c /= np.linalg.norm(c); D = np.arccos(np.clip(x * c[0] + y * c[1] + z * c[2], -1, 1)); r = rnd.uniform(.08, .24); lua = np.where((D < r)[..., None], lua * .74, np.where((D < r * 1.25)[..., None], lua * 1.12, lua))
for i, a in enumerate((terra, fogo, gelo, gas, crist, lua)): img(f"planeta_{i}", a)
h = np.linspace(0, 1, 32)[::-1][:, None] * np.ones((32, 8))
for i, c in enumerate(((70, 150, 255), (255, 90, 20), (150, 220, 255), (255, 190, 90), (210, 110, 255), (120, 120, 150))): img(f"ar_{i}", (h ** 2.2)[..., None] * np.array(c))
v, u = np.mgrid[0:32, 0:64]; faixa = np.sin(v / 32 * math.pi)[..., None] * (.55 + .45 * rnd.random((32, 1, 1))) * (.9 + .1 * rnd.random((32, 64, 1)))
for i, c in enumerate(((0, 0, 0), (0, 0, 0), (150, 210, 255), (255, 210, 130), (230, 130, 255), (0, 0, 0))): img(f"aneis_{i}", faixa * np.array(c))
geo("planeta", [osso("root"), osso("gira", "root", esfera(U, 14, 24))], (8, 8, 0)); geo("planeta_ar", [osso("root"), osso("halo", "root", anel(U * 1.0, U * 1.28, 28, eixo="z"))], (8, 8, 0)); geo("planeta_anel", [osso("root"), osso("inclina", "root", anel(U * 1.35, U * 2.05, 36), rot=(18, 0, 14))], (8, 8, 0))
OLHA = {"rotation": ["-q.camera_rotation(0)", "q.camera_rotation(1)-q.body_y_rotation", 0]}   # halo sempre virado pra câmera
efeito("planeta", [("planeta", "normal", [f"planeta_{i}" for i in range(6)]), ("planeta_anel", "brilho", [f"aneis_{i}" for i in range(6)])], {"root": {"scale": "v.e"}, "gira": {"rotation": [0, "v.t*22", 12]}}, cores=6, nascer=1.4)

# ---- estrela
sol = mapa(np.clip((fbm(x, y, z, 4) - .25) * 2.2, 0, 1), (255, 255, 235), (255, 232, 130), (255, 176, 40), (240, 104, 16)); img("sol", sol)
coroa = lambda c, ex=1.6: (h ** ex * (.6 + .4 * rnd.random((1, 8))))[..., None] * np.array(c)
img("coroa", coroa((255, 170, 60))); raios = np.zeros((32, 64)); [raios.__setitem__((slice(None), k), np.linspace(0, 1, 32)[::-1] ** 1.5 * rnd.uniform(.2, 1)) for k in range(64) if k % 4 < 2]; img("raios", raios[..., None][::-1] * np.array((255, 196, 96)))
geo("estrela", [osso("root"), osso("gira", "root", esfera(U, 12, 20))], (10, 10, 0)); geo("estrela_luz", [osso("root"), osso("casca", "root", esfera(U * 1.18, 10, 18, True)), osso("casca2", "root", esfera(U * 1.42, 8, 14, True))], (10, 10, 0)); geo("estrela_raio", [osso("root")] + [osso(f"r{k}", "root", anel(U * 1.1, U * 2.3, 32), rot=r) for k, r in enumerate(((0, 0, 0), (90, 0, 0), (0, 0, 90)))], (10, 10, 0))
casca = mapa(np.clip((fbm(x, y, z, 6) - .4) * 2, 0, 1), (0, 0, 0), (70, 30, 4), (150, 76, 14)); img("casca_sol", casca)
efeito("estrela", [("estrela", "solido", "sol"), ("estrela_luz", "brilho", "casca_sol", ["v.t*0.05", 0.]), ("estrela_raio", "brilho", "raios")], {"root": {"scale": "v.e*(1.0+math.sin(v.t*140)*0.03)"}, "gira": {"rotation": [0, "v.t*14", 0]}, "casca2": {"rotation": [0, "-v.t*30", "v.t*11"]}, "r0": {"rotation": [0, "v.t*20", 0]}, "r1": {"rotation": [0, "-v.t*16", 0]}, "r2": {"rotation": ["v.t*18", 0, 0]}}, nascer=1)

# ---- onda de energia: parede de luz que corre pelo chão
CORES3 = [((255, 250, 220), (255, 190, 60), (150, 70, 10)), ((240, 250, 255), (90, 180, 255), (20, 50, 160)), ((255, 235, 255), (196, 90, 255), (60, 14, 130))]
for i, (a, b, c) in enumerate(CORES3):
    fl = np.clip(h[:, :1] ** 1.1 * 1.25 - rnd.random((1, 64)) * .55 * (1 - h[:, :1]) - .12, 0, 1)[::1]; img(f"onda_{i}", mapa(fl, (0, 0, 0), c, b, a)[::-1]); img(f"rastro_{i}", mapa(np.linspace(0, 1, 32)[::-1][:, None] ** 2 * (.5 + .5 * rnd.random((32, 64))), (0, 0, 0), c, b))
geo("onda", [osso("root"), osso("parede", "root", gira([(U, 0, 0), (U, U, 1)], 48, True, 4))], (130, 20, 2)); geo("onda_chao", [osso("root"), osso("chao", "root", anel(U * .55, U, 48, 4, y=1))], (130, 20, 2))
efeito("onda", [("onda", "brilho", [f"onda_{i}" for i in range(3)], ["v.t*0.6", 0.]), ("onda_chao", "brilho", [f"rastro_{i}" for i in range(3)])], {"root": {"scale": ["v.r", "v.h", "v.r"]}}, ["v.p=math.clamp(v.t/2.2,0.0,1.0);", f"v.r={P('tam')}*(1.0-math.pow(1.0-v.p,2.4))*1.02;", f"v.h=math.max(0.001,math.min(5.0,0.6+{P('tam')}*0.16)*(1.0-v.p)*(1.0-v.sai));"], 3)

# ---- explosão cósmica: miolo, duas cascas que racham o espaço e um disco
for i, (a, b, c) in enumerate(CORES3):
    k = np.clip((fbm(x, y, z, 5) - .35) * 2.6, 0, 1); img(f"miolo_{i}", mapa(k, a, a, b)); g = np.dstack([mapa(k, c, b, a), np.where(k > .28, 215, 70)]); img(f"casca_{i}", g); veia = np.abs(fbm(x, y, z, 3) - .5); img(f"veia_{i}", mapa(np.clip(1 - veia * 16, 0, 1), (0, 0, 0), c, a))
geo("explosao", [osso("root"), osso("miolo", "root", esfera(U, 10, 16))], (70, 70, 0)); geo("explosao_casca", [osso("root"), osso("c1", "root", esfera(U, 12, 20, True)), osso("c2", "root", esfera(U, 10, 16, True))], (70, 70, 0)); geo("explosao_veia", [osso("root"), osso("c3", "root", esfera(U, 12, 20, True))], (70, 70, 0)); geo("explosao_disco", [osso("root"), osso("d1", "root", anel(U * .7, U * 1.5, 40, 4), rot=(12, 0, 8))], (70, 70, 0))
efeito("explosao", [("explosao", "solido", [f"miolo_{i}" for i in range(3)]), ("explosao_casca", "fantasma", [f"casca_{i}" for i in range(3)]), ("explosao_veia", "brilho", [f"veia_{i}" for i in range(3)], ["v.t*0.3", 0.]), ("explosao_disco", "brilho", [f"rastro_{i}" for i in range(3)], ["v.t*0.2", 0.])], {"root": {"scale": P("tam")}, "miolo": {"scale": "math.max(0.001,math.sin(math.clamp(v.t/0.55,0.0,1.0)*180)*0.55)"}, "c1": {"scale": "0.05+1.0*v.q", "rotation": ["v.t*40", "v.t*90", 0]}, "c2": {"scale": "0.05+0.72*v.q", "rotation": [0, "-v.t*120", "v.t*50"]}, "c3": {"scale": "math.max(0.001,(0.1+1.2*v.q)*(1.0-v.p*v.p))", "rotation": [0, "v.t*60", 0]}, "d1": {"scale": ["math.max(0.001,1.5*v.q*(1.0-v.p*v.p*v.p))", 1, "math.max(0.001,1.5*v.q*(1.0-v.p*v.p*v.p))"]}}, ["v.p=math.clamp(v.t/1.3,0.0,1.0);", "v.q=1.0-math.pow(1.0-v.p,3.0);", "v.alfa=math.clamp(1.0-v.p*1.1,0.0,1.0);"], 3)

# ---- orbe de energia
geo("orbe", [osso("root"), osso("miolo", "root", esfera(U * .62, 10, 16))], (12, 12, 0)); geo("orbe_luz", [osso("root"), osso("c1", "root", esfera(U, 12, 18, True))], (12, 12, 0)); geo("orbe_anel", [osso("root"), osso("a1", "root", anel(U * 1.1, U * 1.5, 32, 4), rot=(24, 0, 0)), osso("a2", "root", anel(U * 1.15, U * 1.4, 32, 4), rot=(0, 0, 70)), osso("a3", "root", anel(U * 1.3, U * 1.45, 32, 4), rot=(80, 0, 30))], (12, 12, 0))
efeito("orbe", [("orbe", "solido", [f"miolo_{i}" for i in range(3)]), ("orbe_luz", "brilho", [f"veia_{i}" for i in range(3)], ["v.t*0.8", 0.]), ("orbe_anel", "brilho", [f"rastro_{i}" for i in range(3)], ["v.t*0.3", 0.])], {"root": {"scale": "v.e*(1.0+math.sin(v.t*700)*0.05)"}, "miolo": {"rotation": ["v.t*200", "v.t*310", 0]}, "a1": {"rotation": [0, "v.t*260", 0]}, "a2": {"rotation": ["v.t*300", 0, 0]}, "a3": {"rotation": [0, "-v.t*220", 0]}}, cores=3, nascer=.5)

# ---- buraco negro
img("preto", np.zeros((8, 8, 3))); v, u = np.mgrid[0:64, 0:128]; dk = np.clip(1 - v / 64, 0, 1) ** 1.3 * (.35 + .65 * (np.sin(u / 128 * TAU * 3 + v * .16) * .5 + .5)) * (.75 + .25 * rnd.random((64, 128))); img("disco", mapa(dk[::-1], (0, 0, 0), (90, 20, 120), (255, 120, 40), (255, 240, 200))[::-1])
geo("buraco", [osso("root"), osso("bola", "root", esfera(U * .62, 12, 20))], (20, 20, 0)); geo("buraco_luz", [osso("root"), osso("disco", "root", gira([(U * .78, 0, 1), (U * 2.3, 0, 0)], 40, True), rot=(16, 0, 8)), osso("lente", "root", gira([(U * .64, 0, 1), (U * .9, 0, 0)], 40, True, 1, "z")), osso("lente2", "root", gira([(U * .64, 0, 1), (U * .9, 0, 0)], 40, True, 1, "z"), rot=(0, 90, 0))], (20, 20, 0))
efeito("buraco", [("buraco", "solido", "preto"), ("buraco_luz", "brilho", "disco", ["v.t*0.35", 0.])], {"root": {"scale": "v.e*(1.0+math.sin(v.t*300)*0.03)"}, "disco": {"rotation": [0, "v.t*160", 0]}, "lente": {"rotation": [0, "v.t*40", 0]}, "lente2": {"rotation": [0, "v.t*40", 0]}}, nascer=.9)

# ---- galáxia em espiral
L = 128; yy, xx = np.mgrid[0:L, 0:L] - L / 2 + .5; rr = np.hypot(xx, yy) / (L / 2); an = np.arctan2(yy, xx)
for i, (a, b, c) in enumerate((((255, 246, 220), (200, 120, 255), (40, 30, 130)), ((240, 250, 255), (90, 200, 255), (20, 60, 120)))):
    br = (np.cos(an * 2 - np.log(rr + .06) * 5.2) * .5 + .5) ** 2; g = np.clip(br * (1 - rr) * 1.15 + np.exp(-(rr * 6) ** 2) * 1.2 + (rnd.random((L, L)) > .985) * (1 - rr) * .9, 0, 1) * (rr < 1) * (.8 + .2 * rnd.random((L, L))); img(f"galaxia_{i}", mapa(g, (0, 0, 0), c, b, a))
m = Malha()
for k, yk in enumerate((0, 1.2, -1.2)): s = U * (1 - .14 * k); m.q([(-s, yk, -s), (s, yk, -s), (s, yk, s), (-s, yk, s)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 0)], True)
geo("galaxia", [osso("root"), osso("inclina", "root", rot=(18, 0, 10)), osso("gira", "inclina", m)], (40, 20, 0))
efeito("galaxia", [("galaxia", "brilho", ["galaxia_0", "galaxia_1"])], {"root": {"scale": "v.e"}, "gira": {"rotation": [0, "v.t*26", 0]}}, cores=2, nascer=1.6)

# ---- barreira: cúpula de hexágonos que vai rachando
W, H = 192, 96; v, u = np.mgrid[0:H, 0:W]; s = 12.; qx = u / s; qy = v / (s * .866); lin = np.floor(qy); qx2 = qx + (lin % 2) * .5; fx, fy = qx2 % 1 - .5, qy % 1 - .5; hx = np.maximum(abs(fx), abs(fx) * .5 + abs(fy) * .75) ; bordo = np.clip((hx - .4) * 11, 0, 1)
for i in range(4):
    cor = [(255, 214, 110), (255, 176, 70), (255, 120, 50), (255, 60, 40)][i]; base = bordo * .75 + .1 + (rnd.random((H, W)) > .992) * .5; a = base[..., None] * np.array(cor)
    for _ in range(i * 9):
        cx, cy, d = rnd.uniform(0, W), rnd.uniform(H * .2, H), rnd.uniform(0, TAU)
        for _ in range(26): a[int(cy) % H, int(cx) % W] = (255, 255, 240); d += rnd.normal() * .5; cx += math.cos(d); cy += math.sin(d)
    img(f"barreira_{i}", a * .62)
geo("barreira", [osso("root"), osso("cupula", "root", esfera(U, 14, 28, True, .56))], (16, 16, 3)); efeito("barreira", [("barreira", "brilho", [f"barreira_{i}" for i in range(4)], ["v.t*0.01", 0.])], {"root": {"scale": "v.e*(1.0+math.sin(v.t*160)*0.006)"}}, cores=4, nascer=.5)

# ---- aura que cresce até cobrir tudo
au = np.clip(h[:, :1] * 1.3 - rnd.random((1, 64)) * .8 * (1 - h[:, :1]) - .1, 0, 1); img("aura", mapa(au, (0, 0, 0), (90, 46, 6), (230, 150, 40), (255, 244, 200))[::-1] * .42)
geo("aura", [osso("root"), osso("a", "root", gira([(U, 0, 0), (U * 1.15, U * 1.6, .55), (U * .7, U * 3, 1)], 32, True, 3)), osso("b", "root", gira([(U * .6, 0, 0), (U * .75, U * 2.4, .6), (U * .3, U * 4.4, 1)], 24, True, 2))], (70, 60, 10))
efeito("aura", [("aura", "brilho", "aura", ["v.t*0.12", 0.])], {"root": {"scale": [f"v.e*(0.35+v.t*v.t*0.16)", "v.e*(0.5+v.t*0.3)", f"v.e*(0.35+v.t*v.t*0.16)"]}, "a": {"rotation": [0, "v.t*50", 0]}, "b": {"rotation": [0, "-v.t*80", 0]}})

# ---- pressão da gravidade: anéis descendo
geo("pressao", [osso("root")] + [osso(f"p{k}", "root", anel(U * .2, U, 40, 4)) for k in range(4)], (30, 30, 6)); geo("pressao_borda", [osso("root"), osso("borda", "root", gira([(U, 0, 0), (U, U * .5, 1)], 40, True, 4))], (30, 30, 6))
efeito("pressao", [("pressao", "brilho", "rastro_2", ["v.t*0.1", 0.]), ("pressao_borda", "brilho", "onda_2", ["v.t*0.2", 0.])], {"root": {"scale": ["v.e", "math.max(0.001,1.0-v.sai)", "v.e"]}, **{f"p{k}": {"position": [0, f"(1.0-math.mod(v.t*1.4+{k * .25},1.0))*170+1", 0], "scale": [f"0.5+0.5*math.mod(v.t*1.4+{k * .25},1.0)", 1, f"0.5+0.5*math.mod(v.t*1.4+{k * .25},1.0)"]} for k in range(4)}, "borda": {"scale": [1, 4, 1]}}, nascer=.6)

# ---------------------------------------------------------------- atlas das peças de cubo. Alfa baixo = brilha no escuro
A = 256; atlas = np.zeros((A, A, 4)); ZONA = {}; BRI = 20
def grao(w, h, f=1): a = rnd.random((math.ceil(h / f), math.ceil(w / f))); return np.kron(a, np.ones((f, f)))[:h, :w]
def mat(w, h, *cores, brilho=False, forte=.5): k = grao(w, h) * forte + grao(w, h, 2) * (1 - forte); return np.dstack([mapa(k, *cores), np.full((h, w), BRI if brilho else 255.)])
def poe(nome, X, Y, im): h, w = im.shape[:2]; atlas[Y:Y + h, X:X + w] = im; ZONA[nome] = (X, Y, w, h)
def cosmos(w, h):
    im = mat(w, h, (16, 10, 44), (40, 20, 92), (70, 36, 140)); est = rnd.random((h, w)) > .965; im[est] = (255, 240, 255, BRI); est = rnd.random((h, w)) > .985; im[est] = (120, 220, 255, BRI); return im
poe("ouro", 0, 0, mat(64, 64, (176, 118, 28), (232, 178, 62), (255, 224, 128))); poe("marfim", 64, 0, mat(64, 64, (206, 198, 190), (236, 230, 220), (255, 252, 244))); poe("cosmos", 128, 0, cosmos(128, 64))
poe("luz", 0, 64, mat(64, 64, (255, 226, 130), (255, 248, 206), (255, 255, 250), brilho=True)); poe("azul", 64, 64, mat(64, 64, (70, 160, 255), (130, 214, 255), (220, 250, 255), brilho=True)); poe("roxo", 128, 64, mat(64, 64, (140, 50, 240), (200, 110, 255), (246, 210, 255), brilho=True)); poe("noite", 192, 64, mat(64, 64, (10, 8, 26), (22, 16, 48), (34, 24, 70)))
for i, pal in enumerate((((30, 90, 200), (70, 170, 90)), ((220, 70, 20), (255, 190, 60)), ((220, 190, 130), (180, 110, 60)))): poe(f"mundo{i}", i * 32, 128, mat(32, 32, *pal, forte=.3))
poe("brilhoverm", 96, 128, mat(32, 32, (255, 70, 40), (255, 150, 90), brilho=True))
Image.fromarray(atlas.clip(0, 255).astype("uint8")).save(f"{RP}/{TX}/atlas.png")
def faces(zona, w, h, d, esc):
    X, Y, W, Hh = ZONA[zona]; r = {}
    for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)): uu, vv = min(W, max(1, round(a * esc))), min(Hh, max(1, round(b * esc))); r[f] = {"uv": [X + random.randint(0, W - uu), Y + random.randint(0, Hh - vv)], "uv_size": [uu, vv]}
    return r
class Modelo:
    def __init__(s, nome, caixa, esc=2): s.nome, s.caixa, s.esc, s.o = nome, caixa, esc, {}; s.osso("root")
    def osso(s, n, pivo=(0, 0, 0), pai=None, rot=None): s.o[n] = {"name": n, **({"parent": pai or "root"} if n != "root" else {}), "pivot": list(pivo), **({"rotation": list(rot)} if rot else {}), "cubes": []}; return n
    def c(s, osso, zona, centro, tam, rot=None, pivo=None, inflate=0):
        k = {"origin": [round(c - t / 2, 3) for c, t in zip(centro, tam)], "size": [round(t, 3) for t in tam], "uv": faces(zona, *tam, s.esc)}
        if inflate: k["inflate"] = inflate
        if rot: k["rotation"] = [round(v, 2) for v in rot]; k["pivot"] = [round(v, 3) for v in (pivo or centro)]
        s.o[osso]["cubes"].append(k)
    def salva(s): geo(s.nome, [{k: v for k, v in o.items() if k != "cubes" or v} for o in s.o.values()], s.caixa, A, A)
def vara(m, osso, zona, a, b, g, g2=None):   # segmento no plano xy
    dx, dy = b[0] - a[0], b[1] - a[1]; m.c(osso, zona, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2]), (g, math.hypot(dx, dy) + g * .5, g2 or g), (0, 0, math.degrees(math.atan2(dx, dy))))

# ---- relógio cósmico (raio 1 bloco, de frente pra -z)
m = Modelo("relogio", (10, 10, 0)); m.osso("aro"); m.osso("fundo"); m.osso("hora", (0, 0, -1.6)); m.osso("minuto", (0, 0, -2.2)); m.osso("engrena"); m.osso("engrena2", (10, -11, 1.5))
for i in range(24): a = i / 24 * TAU; m.c("aro", "ouro", (math.cos(a) * 15.5, math.sin(a) * 15.5, 0), (2.2, 4.4, 2.6), (0, 0, -math.degrees(a))); m.c("aro", "ouro", (math.cos(a) * 17.2, math.sin(a) * 17.2, 0), (1.4, 1.6, 1.4), (0, 0, -math.degrees(a))) if i % 2 == 0 else None
for i in range(12): a = i / 12 * TAU; m.c("fundo", "luz", (math.cos(a) * 12.4, math.sin(a) * 12.4, -.9), (2.6 if i % 3 == 0 else 1.5, 1, .6), (0, 0, -math.degrees(a)))
for k in range(-13, 14, 2): w = math.sqrt(max(0, 14.2 ** 2 - k * k)) * 2; m.c("fundo", "cosmos", (0, k, .3), (w, 2, 1))
m.c("hora", "ouro", (0, 3.4, -1.6), (1.5, 8, .5)); m.c("hora", "ouro", (0, 7.6, -1.6), (2.4, 2.4, .5), (0, 0, 45)); m.c("minuto", "marfim", (0, 5, -2.2), (1, 12, .5)); m.c("minuto", "luz", (0, 11.4, -2.2), (1.6, 1.6, .5), (0, 0, 45)); m.c("minuto", "luz", (0, 0, -2.5), (2.4, 2.4, .8), (0, 0, 45))
for e, cx, cy, r in (("engrena", 0, 0, 5), ("engrena2", 10, -11, 4)): [m.c(e, "ouro", (cx + math.cos(i / 8 * TAU) * r, cy + math.sin(i / 8 * TAU) * r, 2), (2.4, 2, 1), (0, 0, -math.degrees(i / 8 * TAU))) for i in range(8)]
m.salva()
giro = f"({P('cor')}==0?(v.t<1.1?v.t*(1.1-v.t*0.5)*900:445.5):({P('cor')}==1?v.t*900:({P('cor')}==2?v.t*14:-v.t*700)))"
geo("relogio_luz", [osso("root"), osso("r", "root", anel(U * 1.15, U * 1.7, 40, 4, "z", 2))], (10, 10, 0))
efeito("relogio", [("relogio", "atlas", "atlas"), ("relogio_luz", "brilho", ["rastro_1", "rastro_0", "rastro_1", "rastro_2"], ["v.t*0.1", 0.])], {"root": {"scale": "v.e"}, "minuto": {"rotation": [0, 0, giro]}, "hora": {"rotation": [0, 0, f"{giro}/12+40"]}, "engrena": {"rotation": [0, 0, f"-{giro}*0.4"]}, "engrena2": {"rotation": [0, 0, f"{giro}*0.5"]}}, cores=4, nascer=.5)

# ---- raio dourado: 40 blocos do céu até o chão
def zig(seed, n, alt, larg): random.seed(seed); p = [(0, 0)]; [p.append((random.uniform(-larg, larg) * (.4 + i / n), alt * i / n)) for i in range(1, n + 1)]; return p
m = Modelo("raio", (20, 90, 20), 1)
for k in range(3):
    o = m.osso(f"z{k}", rot=(0, k * 60, 0)); p = zig(5 + k, 14, 640, 26)
    for a, b in zip(p, p[1:]): vara(m, o, "luz", (*a, 0), (*b, 0), 4.5 - k * 1.2)
    for j in (3, 6, 9): a = p[j]; b = (a[0] + random.choice((-1, 1)) * 60, a[1] - 40); vara(m, o, "luz", (*a, 0), (*b, 0), 1.8); vara(m, o, "luz", (*b, 0), (b[0] * 1.35, b[1] - 50, 0), 1)
random.seed(15); m.salva(); feixe = np.sin((np.arange(32) + .5) / 32 * math.pi)[:, None] * np.ones((32, 8))
for i, c in enumerate(((255, 190, 70), (190, 210, 255))): img(f"brilhoraio_{i}", (feixe * .55)[..., None] * np.array(c))
m2 = Malha()
for a in (0, 60, 120): c, s_ = math.cos(math.radians(a)) * 34, math.sin(math.radians(a)) * 34; m2.q([(-c, 0, -s_), (c, 0, s_), (c, 640, s_), (-c, 640, -s_)], [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 1, 0)], True)
geo("raio_luz", [osso("root"), osso("luz", "root", m2)], (20, 90, 20))
efeito("raio", [("raio", "atlas", "atlas"), ("raio_luz", "brilho", ["brilhoraio_0", "brilhoraio_1"])], {"root": {"scale": ["v.f", P("tam"), "v.f"]}, "z1": {"rotation": [0, "math.floor(v.t*16)*70", 0]}, "z2": {"rotation": [0, "-math.floor(v.t*20)*50", 0]}, "z0": {"rotation": [0, "math.floor(v.t*12)*90", 0]}}, [f"v.f=math.max(0.001,{P('tam')}*(1.0-math.clamp((v.t-0.25)/0.45,0.0,1.0))*(0.75+0.25*math.sin(v.t*3600)));"], 2)

# ---- fenda no céu: rasgo que mostra outra dimensão (12 blocos pra cada lado)
def rasgo(seed, l, a): random.seed(seed); t = [i / 12 * 2 - 1 for i in range(13)]; f = lambda x: a * (1 - x * x) ** .7; return [(x * l, random.uniform(-.35, .35) * a + math.sin(x * 4) * a * .3, f(x) * random.uniform(.55, 1)) for x in t]
def fita(p, k, z, m, rep=1):
    for (x0, y0, h0), (x1, y1, h1) in zip(p, p[1:]): u0, u1 = (x0 / (U * 24) + .5) * rep, (x1 / (U * 24) + .5) * rep; m.q([(x0, y0 - h0 * k, z), (x1, y1 - h1 * k, z), (x1, y1 + h1 * k, z), (x0, y0 + h0 * k, z)], [(u0, .5 - h0 * k / 180), (u1, .5 - h1 * k / 180), (u1, .5 + h1 * k / 180), (u0, .5 + h0 * k / 180)], [(0, 0, -1)], True)
r1 = rasgo(8, U * 12, 46); dentro, luz_ = Malha(), Malha(); fita(r1, 1, 0, dentro); fita(r1, 1.22, 1.5, luz_); fita(r1, 1.6, 3, luz_)
for s_, ang, l, cx, zd in ((3, 62, 88, -40, -.5), (4, -55, 100, 52, -1), (6, 78, 60, 96, -1.5), (7, -70, 66, -100, -2)):
    q = rasgo(s_, l, 13); R = math.radians(ang); rota = lambda p: [(cx + x * math.cos(R) - yk * math.sin(R), x * math.sin(R) + yk * math.cos(R), h) for x, yk, h in p]; w = rota(q)
    for alvo, k, zc in ((dentro, 1, zd), (luz_, 1.5, 1.5 - zd)):
        for (x0, y0, h0), (x1, y1, h1) in zip(w, w[1:]): nx, ny = -math.sin(R), math.cos(R); alvo.q([(x0 - nx * h0 * k, y0 - ny * h0 * k, zc), (x1 - nx * h1 * k, y1 - ny * h1 * k, zc), (x1 + nx * h1 * k, y1 + ny * h1 * k, zc), (x0 + nx * h0 * k, y0 + ny * h0 * k, zc)], [(x0 / 384 + .5, .2), (x1 / 384 + .5, .2), (x1 / 384 + .5, .8), (x0 / 384 + .5, .8)], [(0, 0, -1)], True)
random.seed(15)
v, u = np.mgrid[0:96, 0:192]; X3, Y3 = u / 96., v / 96.; Z3 = X3 * 0
for i, pal in enumerate((((8, 4, 30), (60, 24, 140), (230, 120, 255), (255, 240, 220)), ((4, 14, 40), (16, 80, 150), (90, 220, 255), (255, 255, 255)), ((26, 4, 14), (140, 20, 40), (255, 130, 50), (255, 244, 200)))):
    k = np.clip((fbm(X3, Y3, Z3 + i * 3, 3.2, 5) - .34) * 2.5, 0, 1) ** 1.4; t = mapa(k, *pal); es = rnd.random((96, 192)) > .985; t[es] = 255; img(f"fenda_{i}", t); img(f"fendaluz_{i}", np.ones((8, 8, 3)) * np.array(pal[2]) * .42)
geo("fenda", [osso("root"), osso("abre", "root", dentro)], (60, 40, 0)); geo("fenda_luz", [osso("root"), osso("abre", "root", luz_)], (60, 40, 0))
efeito("fenda", [("fenda", "solido", [f"fenda_{i}" for i in range(3)]), ("fenda_luz", "brilho", [f"fendaluz_{i}" for i in range(3)])], {"root": {"scale": P("tam")}, "abre": {"scale": ["math.max(0.001,math.clamp(v.t/0.35,0.0,1.0)*(1.0-v.sai))", "math.max(0.001,(0.12+0.88*(1.0-math.pow(1.0-math.clamp((v.t-0.3)/1.1,0.0,1.0),3.0)))*(1.0-v.sai)*(1.0+math.sin(v.t*200)*0.03))", 1]}}, cores=3)

# ---- portal
W = 64; yy, xx = np.mgrid[0:W, 0:W] - W / 2 + .5; rr = np.hypot(xx, yy) / (W / 2); an = np.arctan2(yy, xx); sw = np.cos(an * 3 + rr * 11) * .5 + .5
for i, pal in enumerate((((10, 4, 30), (110, 30, 220), (230, 150, 255)), ((4, 14, 34), (24, 110, 220), (170, 240, 255)))): img(f"portal_{i}", np.dstack([mapa(np.clip(sw * .7 + grao(W, W, 2) * .3 - (rr < .2) * .2, 0, 1), *pal), np.where(rr < 1, 255, 0)]))
m = Malha(); s = U * 1.05; m.q([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 0, -1)], True)
geo("portal_meio", [osso("root"), osso("vira", "root", m, (0, 0, 0))], (6, 6, 1)); q = Modelo("portal", (6, 6, 1)); q.osso("aro")
for i in range(16): a = i / 16 * TAU; q.c("aro", "ouro" if i % 2 else "marfim", (math.cos(a) * 17.5, math.sin(a) * 17.5, 0), (3, 7, 4), (0, 0, -math.degrees(a))); q.c("aro", "luz", (math.cos(a) * 20, math.sin(a) * 20, 0), (1.6, 1.6, 1.6), (0, 0, 45 - math.degrees(a))) if i % 4 == 0 else None
q.salva(); efeito("portal", [("portal_meio", "solido", ["portal_0", "portal_1"]), ("portal", "atlas", "atlas")], {"root": {"scale": "v.e", "position": [0, 20, 0]}, "vira": {"rotation": [0, 0, "v.t*130"]}, "aro": {"rotation": [0, 0, "-v.t*24"]}}, cores=2, nascer=.6)

# ---- olho que tudo vê
q = Modelo("olho", (12, 8, 0)); q.osso("iris"); q.osso("palpebra")
for k in range(-15, 16, 2): h_ = 9.5 * (1 - (k / 16.5) ** 2); q.c("root", "marfim", (k, 0, 0), (2, h_ * 2, 4)); q.c("root", "ouro", (k, h_ + .6, 0), (2.1, 1.6, 5)); q.c("root", "ouro", (k, -h_ - .6, 0), (2.1, 1.6, 5))
for r, zn, zz in ((7, "ouro", -2.3), (5.6, "azul", -2.7), (2.8, "noite", -3.1)): [q.c("iris", zn, (0, k + .5, zz), (math.sqrt(max(.1, r * r - k * k)) * 2, 1, 1)) for k in range(-int(r), int(r))]
q.c("iris", "luz", (1.6, 1.8, -3.9), (1.4, 1.4, .5)); [vara(q, "root", "luz", (math.cos(a) * 20, math.sin(a) * 13, 0), (math.cos(a) * 27, math.sin(a) * 19, 0), 1.2) for a in [i / 14 * TAU for i in range(14)]]; q.salva()
efeito("olho", [("olho", "atlas", "atlas")], {"root": {"scale": ["v.e", "math.max(0.001,v.e*math.clamp(v.t*2.0-0.3,0.05,1.0))", "v.e"]}, "iris": {"position": ["math.sin(v.t*110)*3", "math.sin(v.t*70)*1", 0]}}, nascer=.4)

# ---- eco: silhueta sua feita de estrela
def corpo(m, zona, inf=0):
    for n_, pv in (("body", (0, 24, 0)), ("head", (0, 24, 0)), ("rightArm", (-5, 22, 0)), ("leftArm", (5, 22, 0)), ("rightLeg", (-1.9, 12, 0)), ("leftLeg", (1.9, 12, 0))): m.osso(n_, pv)
    m.c("body", zona, (0, 18, 0), (8, 12, 4), inflate=inf); m.c("head", zona, (0, 28, 0), (8, 8, 8), inflate=inf)
    for s in (1, -1): a, l = ("leftArm", "leftLeg") if s > 0 else ("rightArm", "rightLeg"); m.c(a, zona, (s * 6, 18, 0), (4, 12, 4), inflate=inf); m.c(l, zona, (s * 1.9, 6, 0), (3.8, 12, 4), inflate=inf)
q = Modelo("eco", (3, 3, 1)); corpo(q, "cosmos")
for s in (1, -1): q.c("head", "luz", (s * 2, 28, -4.1), (2, 1, .4)); q.c("body", "luz", (s * 2, 18, -2.1), (.6, 8, .3), (0, 0, s * 12))
q.salva(); ANDA = {"rightArm": {"rotation": ["math.sin(v.t*260)*18-20", 0, 4]}, "leftArm": {"rotation": ["-math.sin(v.t*260)*18-20", 0, -4]}, "head": {"rotation": ["math.sin(v.t*120)*6", "math.sin(v.t*80)*25", 0]}}
cliente("eco", [("eco", "atlas", "atlas")], {"root": {"scale": "v.e"}, **ANDA})
servidor("eco", 1, {"minecraft:type_family": {"family": [N, "player", "eco"]}, "minecraft:collision_box": {"width": .6, "height": 1.8}, "minecraft:health": {"value": 30, "max": 30}, "minecraft:physics": {}, "minecraft:pushable_by_entity": {}, "minecraft:pushable_by_block": {}, "minecraft:movement": {"value": .2}, "minecraft:nameable": {}, "minecraft:loot": {"table": "loot_tables/empty.json"}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}})

# ---- Guardião Estelar: golem de marfim e ouro com miolo de estrela
q = Modelo("guardiao", (5, 5, 1.6)); q.osso("body", (0, 20, 0)); q.osso("head", (0, 38, -1), "body"); q.osso("rightArm", (-10, 34, 0), "body"); q.osso("leftArm", (10, 34, 0), "body"); q.osso("rightLeg", (-4.5, 16, 0)); q.osso("leftLeg", (4.5, 16, 0)); q.osso("halo", (0, 46, 3), "head"); q.osso("nucleo", (0, 29, -5), "body")
q.c("body", "marfim", (0, 31, 0), (16, 11, 9)); q.c("body", "cosmos", (0, 21.5, 0), (10, 9, 7)); q.c("body", "ouro", (0, 25.4, 0), (17, 1.6, 10)); q.c("body", "ouro", (0, 36.6, 0), (12, 1.6, 9.6)); q.c("nucleo", "luz", (0, 30, -4.8), (4.4, 4.4, 2), (0, 0, 45)); q.c("nucleo", "ouro", (0, 30, -4.3), (6.6, 6.6, 1.2), (0, 0, 45)); q.c("head", "marfim", (0, 41.5, -1), (7, 7, 7)); q.c("head", "noite", (0, 41.4, -4.6), (5.6, 3, .6)); q.c("head", "ouro", (0, 45.3, -1), (7.8, 1.4, 7.8)); q.c("head", "ouro", (0, 43.8, -4.8), (1.2, 4, .8))
for s in (1, -1):
    q.c("head", "luz", (s * 1.6, 41.4, -5), (1.6, .9, .4)); a, l = ("leftArm", "leftLeg") if s > 0 else ("rightArm", "rightLeg"); q.c(a, "ouro", (s * 11.5, 35, 0), (7, 5, 8)); q.c(a, "luz", (s * 11.5, 38, 0), (2.4, 2.4, 2.4), (45, 0, 45)); q.c(a, "cosmos", (s * 11.5, 28, 0), (4.6, 10, 5)); q.c(a, "marfim", (s * 11.5, 18.5, 0), (6.4, 10, 7)); q.c(a, "luz", (s * 11.5, 22.5, 0), (6.8, .8, 7.4)); q.c(a, "ouro", (s * 11.5, 12.6, 0), (5.6, 3, 6)); q.c(l, "cosmos", (s * 4.5, 12, 0), (5, 8, 5.4)); q.c(l, "marfim", (s * 4.5, 5, 0), (6.4, 7, 7)); q.c(l, "ouro", (s * 4.5, 1, -.8), (7, 2, 8.6)); q.c("body", "marfim", (s * 5, 33, 5.6), (2, 14, 1.4), (0, 0, s * -28)); q.c("body", "luz", (s * 9, 38, 5.6), (1.6, 10, 1), (0, 0, s * -28))
for i in range(12): a = i / 12 * TAU; q.c("halo", "luz", (math.cos(a) * 8, 46 + math.sin(a) * 8, 4), (1.2, 4.4, 1), (0, 0, -math.degrees(a)))
q.salva(); pas = "math.cos(q.modified_distance_moved*38)*math.min(1.0,q.modified_move_speed*2.0)"
cliente("guardiao", [("guardiao", "atlas", "atlas")], {"root": {"scale": "v.e"}, "rightLeg": {"rotation": [f"{pas}*38", 0, 0]}, "leftLeg": {"rotation": [f"-{pas}*38", 0, 0]}, "rightArm": {"rotation": [f"-{pas}*26-v.attack_time*0.0-math.sin(v.golpe*180)*110", 0, 3]}, "leftArm": {"rotation": [f"{pas}*26-math.sin(v.golpe*180)*110", 0, -3]}, "halo": {"rotation": [0, 0, "v.t*30"]}, "nucleo": {"scale": "1.0+math.sin(v.t*180)*0.08"}, "head": {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}, "body": {"position": [0, "math.sin(v.t*90)*0.4", 0]}}, ["v.golpe=v.attack_time;"])
ANIM[f"animation.{N}.guardiao"]["bones"]["rightArm"]["rotation"][0] = f"-{pas}*26-math.sin(v.golpe*180)*110"
filtro = {"test": "is_family", "subject": "other", "value": "monster"}
servidor("guardiao", 1, {"minecraft:type_family": {"family": [N, "guardiao", "mob"]}, "minecraft:collision_box": {"width": 1.3, "height": 2.9}, "minecraft:health": {"value": 120, "max": 120}, "minecraft:attack": {"damage": 16}, "minecraft:movement": {"value": .32}, "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True}, "minecraft:physics": {}, "minecraft:pushable_by_block": {}, "minecraft:knockback_resistance": {"value": .9}, "minecraft:fire_immune": {}, "minecraft:persistent": {}, "minecraft:nameable": {}, "minecraft:follow_range": {"value": 32, "max": 32}, "minecraft:variable_max_auto_step": {"base_value": 1.1, "controlled_value": 1.1, "jump_prevented_value": 1.1}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:loot": {"table": "loot_tables/empty.json"},
    "minecraft:tameable": {"probability": 1, "tame_items": ["minecraft:nether_star"], "tame_event": {"event": f"{N}:domado", "target": "self"}}, "minecraft:behavior.hurt_by_target": {"priority": 2, "entity_types": [{"filters": filtro, "max_dist": 32}]}, "minecraft:behavior.nearest_attackable_target": {"priority": 3, "must_see": True, "reselect_targets": True, "within_radius": 20, "entity_types": [{"filters": filtro, "max_dist": 20}]}, "minecraft:behavior.melee_attack": {"priority": 4, "speed_multiplier": 1.3, "track_target": True, "reach_multiplier": 1.6}, "minecraft:behavior.random_stroll": {"priority": 8, "speed_multiplier": .7}, "minecraft:behavior.look_at_player": {"priority": 9, "look_distance": 8}, "minecraft:behavior.random_look_around": {"priority": 10}},
    {f"{N}:manso": {"minecraft:is_tamed": {}, "minecraft:behavior.follow_owner": {"priority": 6, "speed_multiplier": 1.2, "start_distance": 10, "stop_distance": 3}, "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}}}, {f"{N}:domado": {"add": {"component_groups": [f"{N}:manso"]}}})

# ---- Leviatã Cósmico: dragão-serpente de nebulosa, cabeça pra -z
q = Modelo("leviata", (16, 10, 0), 1); q.osso("cabeca", (0, 0, -40)); q.c("cabeca", "cosmos", (0, 0, -52), (18, 14, 24)); q.c("cabeca", "marfim", (0, 7.6, -50), (12, 2, 26)); q.c("cabeca", "ouro", (0, 9, -44), (3, 4, 20)); q.osso("queixo", (0, -5, -44), "cabeca"); q.c("queixo", "cosmos", (0, -9, -56), (14, 4, 22)); q.c("cabeca", "cosmos", (0, -1, -68), (13, 9, 10))
for s in (1, -1):
    q.c("cabeca", "luz", (s * 9.1, 3, -57), (1, 3.4, 5), (0, 0, s * 10)); q.c("cabeca", "ouro", (s * 9, 6, -56), (2, 1.6, 9)); [q.c("cabeca", "marfim", (s * 5.4, -6, -71 + k * 4), (1.4, 4, 1.4)) for k in range(4)]; [q.c("cabeca", "ouro", (s * (8 + k * 3.5), 10 + k * 3.4, -38 + k * 6), (3.4 - k * .6, 3.4 - k * .6, 9), (-28, s * 24, 0)) for k in range(4)]; q.c("cabeca", "roxo", (s * 11, -4, -66), (1, 1, 22), (0, s * 28, 0))
pai = "root"; SEG = 9
for i in range(SEG):
    zc, g = -34 + i * 15, 17 - abs(i - 2) * .6 - max(0, i - 3) * 1.5; n_ = q.osso(f"s{i}", (0, 0, zc - 7), pai); pai = n_; q.c(n_, "cosmos", (0, 0, zc), (g, g * .85, 16)); q.c(n_, "marfim", (0, -g * .43, zc), (g * .6, 1.6, 15)); q.c(n_, "roxo", (0, 0, zc), (g + .6, 1.2, 10)); q.c(n_, "ouro", (0, g * .43 + 2.4, zc + 2), (1.8, 6, 7), (-24, 0, 0))
    if i in (1, 5):
        t = 1 if i == 1 else .6
        for s in (1, -1):
            w = q.osso(f"asa{i}{'e' if s > 0 else 'd'}", (s * g * .5, 2, zc), n_)
            for k in range(7):
                l_, cx, cz = (26 - abs(k - 2) * 3) * t, s * (g * .5 + (k * 8 + 2) * t), zc + k * 3.4 * t; q.c(w, "roxo" if k % 2 else "cosmos", (cx, 2, cz), (8.1 * t, 1, l_)); q.c(w, "ouro", (cx, 2.2, cz - l_ / 2), (8.3 * t, 2, 2.4 * t)); q.c(w, "ouro", (cx - s * 4 * t, 2.1, cz + 2 * t), (1 * t, 1.5, l_ + 3 * t))
q.osso("cauda", (0, 0, -34 + SEG * 15 - 7), pai); zc = -34 + SEG * 15; q.c("cauda", "luz", (0, 0, zc + 6), (3, 3, 22)); [q.c("cauda", "roxo", (s * 7, 0, zc + 10), (1.4, 2, 24), (0, s * 32, 0)) for s in (1, -1)]; q.salva()
cliente("leviata", [("leviata", "atlas", "atlas")], {"root": {"scale": "v.e"}, "cabeca": {"rotation": ["math.sin(v.t*90)*6", "math.sin(v.t*110)*8", 0]}, "queixo": {"rotation": ["12+math.sin(v.t*140)*10", 0, 0]}, **{f"s{i}": {"rotation": [f"math.sin(v.t*100-{i * 40})*5", f"math.sin(v.t*120-{i * 42})*9", 0]} for i in range(SEG)}, "cauda": {"rotation": [0, f"math.sin(v.t*120-{SEG * 42})*20", 0]}, **{f"asa{i}{l}": {"rotation": [0, 0, f"{s}*(math.sin(v.t*200)*26+6)"]} for i in (1, 5) for l, s in (("e", "1.0"), ("d", "-1.0"))}}, nascer=1.4)
servidor("leviata", 1, {"minecraft:type_family": {"family": [N, "leviata"]}, "minecraft:collision_box": {"width": 2, "height": 1.6}, "minecraft:health": {"value": 200, "max": 200}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:fire_immune": {}, "minecraft:nameable": {}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:loot": {"table": "loot_tables/empty.json"}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_solids": True}, "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 200, "max_dropped_ticks": 0, "use_motion_prediction_hints": False}}})

# ---------------------------------------------------------------- o Núcleo na mão, com os olhos de estrela, a auréola e os planetas em volta do corpo
q = Modelo("nucleo", (6, 6, 1.5), 3); q.o = {}
def so(n, pv, pai=None): q.o[n] = {"name": n, **({"parent": pai} if pai else {}), "pivot": list(pv), "cubes": []}
for n_, pv, pai in (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("rightItem", (-6, 15, 1), "rightArm"), ("pose", (-6, 13, 0), "rightItem"), ("esfera", (-6, 17, 0), "pose"), ("anel1", (-6, 17, 0), "pose"), ("anel2", (-6, 17, 0), "pose"), ("olho_e", (2, 27.6, -4.4), "head"), ("olho_d", (-2, 27.6, -4.4), "head"), ("aureola", (0, 30, 6), "head"), ("orbita", (0, 20, 0), "body")): so(n_, pv, pai)
C = lambda x_, y_, z_: (-6 + x_, 17 + y_, z_)
for t, zn in (((3.6, 3.6, 3.6), "luz"), ((4.3, 1.8, 1.8), "azul"), ((1.8, 4.3, 1.8), "azul"), ((1.8, 1.8, 4.3), "azul"), ((3.9, .7, 3.9), "ouro")): q.c("esfera", zn, C(0, 0, 0), t)
for o_, r, zn, n_ in (("anel1", 4.6, "ouro", 14), ("anel2", 5.8, "azul", 16)):
    for i in range(n_): a = i / n_ * TAU; q.c(o_, zn, C(math.cos(a) * r, 0, math.sin(a) * r), (.7, .7, 1.9 if o_ == "anel1" else 1.3), (0, -math.degrees(a), 0))
q.c("anel2", "mundo0", C(5.8, 0, 0), (1.6, 1.6, 1.6)); q.c("anel2", "mundo1", C(-4.1, 0, 4.1), (1.2, 1.2, 1.2))
for s, o_ in ((1, "olho_e"), (-1, "olho_d")): cx, cy, cz = s * 2, 27.6, -4.4; q.c(o_, "luz", (cx, cy, cz), (2, 1.1, .5)); q.c(o_, "luz", (cx, cy, cz - .1), (2.8, .35, .3)); q.c(o_, "luz", (cx, cy, cz - .1), (.35, 4.4, .3)); q.c(o_, "azul", (cx, cy, cz + .1), (1.3, 1.3, .3), (0, 0, 45)); [q.c(o_, "luz", (cx, cy, cz), (2.4, .25, .2), (0, 0, g_)) for g_ in (45, -45)]
for i in range(20): a = i / 20 * TAU; q.c("aureola", "ouro" if i % 2 else "luz", (math.cos(a) * 9, 30 + math.sin(a) * 9, 6), (1, 3, .8), (0, 0, -math.degrees(a))); q.c("aureola", "luz", (math.cos(a) * (11.6 if i % 5 else 13), 30 + math.sin(a) * (11.6 if i % 5 else 13), 6), (3.4 if i % 5 else 6.4, .6, .5), (0, 0, -math.degrees(a)))
for i, (r, yk) in enumerate(((17, 2), (17, -1), (17, 4))): a = i / 3 * TAU; t = (3.4, 2.8, 4)[i]; cx, cz = math.cos(a) * r, math.sin(a) * r; q.c("orbita", f"mundo{i}", (cx, 18 + yk, cz), (t, t, t), (20, 30, 12)); q.c("orbita", ("azul", "brilhoverm", "luz")[i], (cx, 18 + yk, cz), (t * 1.9, .3, t * 1.9), (18, 30, 14))
q.salva()
TERC, PRIM = "!c.is_first_person", "c.is_first_person"; ZERO = {"scale": 0}
ANIM |= {f"animation.{N}.nucleo": {"loop": True, "bones": {"esfera": {"rotation": ["q.life_time*50", "q.life_time*80", 0], "scale": "1.0+math.sin(q.life_time*200)*0.06"}, "anel1": {"rotation": ["24+math.sin(q.life_time*40)*20", "q.life_time*140", 20]}, "anel2": {"rotation": ["-30", "-q.life_time*100", "math.sin(q.life_time*30)*30"]}, "aureola": {"rotation": [0, 0, "q.life_time*14"], "scale": "1.0+math.sin(q.life_time*90)*0.03"}, "orbita": {"rotation": [0, "q.life_time*46", 0], "position": [0, "math.sin(q.life_time*60)*1.2", 0]}, **{o_: {"scale": "0.92+math.sin(q.life_time*260)*0.14+(q.is_using_item?0.6:0.0)"} for o_ in ("olho_e", "olho_d")}}},
    f"animation.{N}.nucleo3": {"loop": True, "bones": {"pose": {"position": [0, -4, -3], "scale": 1.05}}}, f"animation.{N}.nucleo1": {"loop": True, "bones": {"pose": {"rotation": [33.61, 9.15, -116.55], "position": [2, -1, -1], "scale": .62}, **{b: ZERO for b in ("olho_e", "olho_d", "aureola", "orbita")}}}}
grava(f"{RP}/attachables/nucleo.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{N}:nucleo", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": f"{TX}/atlas", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{N}.nucleo"}, "animations": {"g": f"animation.{N}.nucleo", "m3": f"animation.{N}.nucleo3", "m1": f"animation.{N}.nucleo1"}, "scripts": {"animate": ["g", {"m3": TERC}, {"m1": PRIM}]}, "render_controllers": [f"controller.render.{N}.nucleo"]}}})
RC[f"controller.render.{N}.nucleo"] = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}
grava(f"{RP}/animations/{N}.animation.json", {"format_version": "1.8.0", "animations": ANIM}); grava(f"{RP}/render_controllers/{N}.render_controllers.json", {"format_version": "1.10.0", "render_controllers": RC})
grava(f"{BP}/items/nucleo.json", {"format_version": "1.21.120", "minecraft:item": {"description": {"identifier": f"{N}:nucleo", "menu_category": {"category": "equipment"}}, "components": {"minecraft:icon": f"{N}_nucleo", "minecraft:display_name": {"value": "§6Núcleo da Criação"}, "minecraft:max_stack_size": 1, "minecraft:rarity": "epic", "minecraft:glint": False, "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Usar poder", "minecraft:fire_resistant": {"value": True}, "minecraft:can_destroy_in_creative": False}}})
grava(f"{RP}/textures/item_texture.json", {"resource_pack_name": N, "texture_name": "atlas.items", "texture_data": {f"{N}_nucleo": {"textures": f"{TX}/itens/nucleo"}}})
grava(f"{BP}/recipes/nucleo.json", {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": f"{N}:nucleo"}, "tags": ["crafting_table"], "pattern": ["ODO", "DED", "ODO"], "key": {"O": {"item": "minecraft:ender_eye"}, "D": {"item": "minecraft:diamond_block"}, "E": {"item": "minecraft:nether_star"}}, "unlock": [{"item": "minecraft:nether_star"}], "result": {"item": f"{N}:nucleo", "count": 1}}})

# ---------------------------------------------------------------- partículas
yy, xx = np.mgrid[0:16, 0:16] - 7.5; rr = np.hypot(xx, yy) / 7.5; B = lambda a: np.dstack([np.full((16, 16, 3), 255.), np.clip(a, 0, 1) * 255])
img("p_luz", B(np.clip(1 - rr, 0, 1) ** 1.3)); img("p_estrela", B(np.clip(1 - np.sqrt(abs(xx) / 7.5) - np.sqrt(abs(yy) / 7.5) + .15, 0, 1) * 2.2)); img("p_caco", B(((abs(xx * .6 + yy) < 5) & (abs(xx) < 3.5)) * 1.)); img("p_anel", B(np.clip(1 - abs(rr - .72) * 6, 0, 1))); img("p_quadro", B((np.maximum(abs(xx), abs(yy)) < 5) * 1.)); rl = np.clip(1 - abs(rr - .8) * 7, 0, 1) + ((abs(xx) < 1) & (yy < 1) & (yy > -5)) + ((abs(yy) < 1) & (xx > -1) & (xx < 4)); img("p_relogio", B(rl))
ID = "v.particle_age/v.particle_lifetime"
def part(nome, tx, qtd, vida, tam, cores, vel=0, acel=0, raio=0, dir_="outwards", some=True, casca=False, mat_="particles_add", giro=0, arrasto=1.5):
    k = len(cores) - 1; c = {"minecraft:emitter_rate_instant": {"num_particles": qtd}, "minecraft:emitter_lifetime_once": {"active_time": .05}, **({"minecraft:emitter_shape_sphere": {"radius": raio, "direction": dir_, "surface_only": casca}} if raio else {"minecraft:emitter_shape_point": {"direction": [0, 1, 0]}}), "minecraft:particle_lifetime_expression": {"max_lifetime": vida}, "minecraft:particle_initial_speed": vel, "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, acel, 0], "linear_drag_coefficient": arrasto}, "minecraft:particle_appearance_billboard": {"size": [f"{tam}*(1-{ID})" if some else tam] * 2, "facing_camera_mode": "lookat_xyz", "uv": {"texture_width": 16, "texture_height": 16, "uv": [0, 0], "uv_size": [16, 16]}}, "minecraft:particle_appearance_tinting": {"color": {"interpolant": ID, "gradient": {f"{i / max(1, k):.2f}": x_ for i, x_ in enumerate(cores)}} if k else {"interpolant": ID, "gradient": {"0.0": cores[0], "1.0": cores[0]}}}}
    if giro: c["minecraft:particle_initial_spin"] = {"rotation": "math.random(0,360)", "rotation_rate": giro}
    grava(f"{RP}/particles/{nome}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"{N}:{nome}", "basic_render_parameters": {"material": mat_, "texture": f"{TX}/p_{tx}"}}, "components": c}})
R = "(v.raio??0.5)"
part("faisca", "estrela", "math.min(70,(v.qtd??12))", "math.random(0.5,1.1)", "math.random(0.12,0.34)", ["#FFFFFFFF", "#FFFFD060", "#FFB05010"], f"math.random(1.5,5)*(0.6+{R}*0.35)", -2.5, R, giro=160); part("rastro", "luz", 4, .45, "(0.16+" + R + "*0.1)", ["#FFFFF6D0", "#FFC070FF"], .4, 0, R)
part("feixe", "luz", 2, .4, .42, ["#FFFFFFFF", "#FFFFD060", "#FFB04010"], .3, 0, .12); part("suga", "estrela", 14, .7, .22, ["#00C080FF", "#FFE0A0FF", "#FFFFFFFF"], f"{R}*1.4", 0, R, "inwards", casca=True, arrasto=0, some=False, giro=200)
part("apaga", "quadro", 18, "math.random(0.5,1.2)", "math.random(0.06,0.18)", ["#FF18101F", "#FF402060", "#00000000"], 1.1, 2.2, R, mat_="particles_blend"); part("peso", "luz", 5, .35, .16, ["#FFD090FF", "#FF5010A0"], 0, -30, .5, arrasto=0); part("relogio", "relogio", 1, 1.4, .45, ["#FFB0E0FF", "#0060A0FF"], .25, 0, .05, some=False)
part("areia", "quadro", 5, .9, .09, ["#FFFFE0A0", "#FFD0A0FF"], .6, 2.5, .6, giro=90); part("caco", "caco", 26, "math.random(0.5,1.1)", "math.random(0.1,0.3)", ["#FFFFF0C0", "#FFFFB040", "#FF602000"], 2.4, -7, R, casca=True, giro=300); part("rasgo", "anel", 8, .6, .5, ["#FFFFFFFF", "#FFB060FF", "#FF200860"], 1, .6, R, giro=120)
part("alma", "luz", 2, .9, .2, ["#FFE0FFFF", "#FF60D0D0", "#FF104050"], .2, .9, .15); part("brilho", "estrela", 3, 1.1, .16, ["#FFFFFFFF", "#FFFFD880", "#FFB07010"], .25, .5, .9, giro=60)
for n_, c in (("gente", "#FF40C0FF"), ("mau", "#FFFF4030"), ("bom", "#FF60FF80"), ("minerio1", "#FF60F0FF"), ("minerio2", "#FFFFB030"), ("minerio3", "#FF30FF60")): part(f"vejo_{n_}", "anel" if "min" not in n_ else "quadro", 1, .24, .055 if "min" not in n_ else .03, [c], some=False)

# ---------------------------------------------------------------- neblinas, sons, manifests
for n_, cor, a, b in (("divina", "#F4C878", 30, 120), ("ruptura", "#2A0E4A", 14, 90), ("genesis", "#0A0624", 90, 240)): grava(f"{RP}/fogs/{n_}.json", {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": f"{N}:{n_}"}, "distance": {"air": {"fog_start": a, "fog_end": b, "fog_color": cor, "render_distance_type": "fixed"}}}})
UID = {k: f"c71ad0e1-15d0-4e57-9c0a-7a31f0c15{i:03d}" for i, k in enumerate(("rp", "rpm", "bp", "bpm", "bps"), 1)}; NOME = "Criador da Existência"
desc = "Um Núcleo com os quinze poderes do Criador. Poder de Deus, vida de gente: você ainda pode morrer. Por @0neajx"; meta = {"authors": ["@0neajx"], "product_type": "addon"}; cab = lambda u_: {"name": NOME, "description": desc, "uuid": u_, "version": VERSAO, "min_engine_version": [1, 26, 30]}
grava(f"{RP}/manifest.json", {"format_version": 2, "header": cab(UID["rp"]), "modules": [{"type": "resources", "uuid": UID["rpm"], "version": VERSAO}], "metadata": meta})
grava(f"{BP}/manifest.json", {"format_version": 2, "header": cab(UID["bp"]), "modules": [{"type": "data", "uuid": UID["bpm"], "version": VERSAO}, {"type": "script", "language": "javascript", "uuid": UID["bps"], "entry": "scripts/main.js", "version": VERSAO}], "dependencies": [{"uuid": UID["rp"], "version": VERSAO}, {"module_name": "@minecraft/server", "version": "2.8.0"}, {"module_name": "@minecraft/server-ui", "version": "2.1.0"}], "metadata": meta})
NOMES = {"guardiao": "Guardião Estelar", "leviata": "Leviatã Cósmico", "eco": "Eco"}
for b in (BP, RP): os.makedirs(b + "/texts", exist_ok=True); [open(f"{b}/texts/{l}.lang", "w", encoding="utf-8").write("".join(f"entity.{N}:{k}.name={v}\n" for k, v in NOMES.items())) for l in ("pt_BR", "en_US")]; grava(b + "/texts/languages.json", ["pt_BR", "en_US"])
print("gerado")
