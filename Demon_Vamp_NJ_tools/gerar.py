"""Gera itens, receita, modelos, texturas, partículas e manifests do Demon Vamp. Os scripts do BP são escritos à mão.
Uso: python3 gerar.py   |   depois node icones.js   |   depois python3 gerar.py pacote"""
import json, math, os, random, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); BP, RP = RAIZ + "/Demon_Vamp_NJ_BP", RAIZ + "/Demon_Vamp_NJ_RP"
VERSAO = [1, 0, 0]; N = "demonvamp"; SAIDA = RAIZ + "/arquivos/Demon-Vamp-NJ-v1.0.0.mcaddon"
def grava(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")

# ---------------------------------------------------------------- pacote final
if sys.argv[1:] == ["pacote"]:
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base in (BP, RP):
            for pasta, _, arqs in sorted(os.walk(base)):
                for a in sorted(arqs):
                    p = os.path.join(pasta, a); i = zipfile.ZipInfo(os.path.relpath(p, RAIZ), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(p, "rb").read())
    print(SAIDA, os.path.getsize(SAIDA)); sys.exit()

# ---------------------------------------------------------------- textura: um atlas só. Alfa baixo = brilha no escuro
L = 256; rnd = np.random.default_rng(66); random.seed(66); BRILHA = 20
def ruido(w, h, f=1): a = rnd.random((math.ceil(h / f), math.ceil(w / f))); return np.kron(a, np.ones((f, f)))[:h, :w]
def pedra(w, h, a, b): n = (ruido(w, h) * .45 + ruido(w, h, 2) * .35 + ruido(w, h, 4) * .2)[..., None]; return np.dstack([np.array(a) * (1 - n) + np.array(b) * n, np.full((h, w), 255.)])
def racha(im, qtd, forte=(255, 96, 48), fraco=(176, 18, 12)):
    """rachaduras de brasa descendo a peça"""
    h, w = im.shape[:2]
    for _ in range(qtd):
        x, y = random.randrange(w), random.randrange(h)
        for _ in range(random.randint(h // 5, h // 2)):
            for dx, c in ((-1, fraco), (1, fraco), (0, forte)):
                X = (x + dx) % w
                if dx == 0 or (random.random() < .5 and im[y % h, X, 3] == 255): im[y % h, X] = [*c, BRILHA if dx == 0 else BRILHA * 3]
            y += 1; x = (x + random.choice((-1, 0, 0, 1))) % w
    return im
def brasa(w, h): n = (ruido(w, h, 2) * .6 + ruido(w, h) * .4)[..., None]; return np.dstack([np.array((190, 12, 10)) * (1 - n) + np.array((255, 120, 60)) * n, np.full((h, w), float(BRILHA))])
atlas = np.zeros((L, L, 4)); ZONA = {}
def poe(nome, x, y, im): h, w = im.shape[:2]; atlas[y:y + h, x:x + w] = im; ZONA[nome] = (x, y, w, h)
poe("galho", 0, 0, pedra(32, 128, (50, 30, 26), (92, 58, 46)))
poe("galhoracha", 32, 0, racha(pedra(32, 128, (44, 26, 24), (80, 48, 40)), 2))
poe("lamina1", 64, 0, racha(pedra(32, 128, (40, 30, 34), (78, 62, 66)), 5))
poe("lamina2", 96, 0, racha(pedra(32, 128, (26, 18, 22), (62, 46, 52)), 11))
poe("lamina3", 128, 0, racha(pedra(32, 128, (18, 12, 16), (52, 36, 42)), 19))
poe("fio", 160, 0, pedra(16, 128, (96, 84, 90), (168, 154, 160)))
poe("brasa", 176, 0, brasa(32, 64)); poe("couro", 208, 0, pedra(32, 64, (34, 14, 16), (74, 26, 26)))
poe("chifre", 176, 64, pedra(32, 64, (22, 16, 18), (64, 50, 50))); poe("osso", 208, 64, pedra(32, 64, (70, 52, 50), (120, 96, 90)))
poe("placa", 0, 128, racha(pedra(128, 64, (24, 15, 19), (58, 42, 48)), 14)); poe("lisa", 128, 128, pedra(96, 64, (30, 20, 24), (54, 38, 44)))
g = brasa(32, 32); g[..., :3] = np.clip(g[..., :3] * 1.1 + 10, 0, 255); poe("gema", 0, 192, g)
os.makedirs(RP + f"/textures/{N}", exist_ok=True); Image.fromarray(atlas.clip(0, 255).astype("uint8")).save(RP + f"/textures/{N}/atlas.png")

# ---------------------------------------------------------------- modelos de cubos
ESC = 4   # pixels de textura por unidade do modelo
def faces(zona, w, h, d, v0):
    X, Y, W, H = ZONA[zona]; r = {}
    for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)):
        u, v = min(W, max(1, round(a * ESC))), min(H, max(1, round(b * ESC)))
        x = random.randint(0, W - u); y = (int(v0 * ESC) % max(1, H - v + 1)) if b == h and f not in ("up", "down") else random.randint(0, H - v)
        r[f] = {"uv": [X + x, Y + y], "uv_size": [u, v]}
    return r
class Modelo:
    def __init__(s, nome, caixa=(5, 5, 1)):
        s.nome, s.caixa, s.ossos = nome, caixa, {}
        for n, p, pai in (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("leftArm", (5, 22, 0), "body"), ("rightLeg", (-1.9, 12, 0), "root"), ("leftLeg", (1.9, 12, 0), "root")): s.osso(n, p, pai)
    def osso(s, n, pivo, pai=None, rot=None): s.ossos[n] = {"name": n, **({"parent": pai} if pai else {}), "pivot": list(pivo), **({"rotation": list(rot)} if rot else {}), "cubes": []}
    def cubo(s, osso, zona, centro, tam, rot=None, pivo=None, inflate=0):
        o = [round(c - t / 2, 3) for c, t in zip(centro, tam)]; c = {"origin": o, "size": list(tam), "uv": faces(zona, *tam, max(0, 60 - centro[1]))}
        if inflate: c["inflate"] = inflate
        if rot: c["rotation"] = list(rot); c["pivot"] = [round(v, 3) for v in (pivo or centro)]
        s.ossos[osso]["cubes"].append(c)
    def salva(s):
        b = [{k: v for k, v in o.items() if k != "cubes" or v} for o in s.ossos.values()]
        grava(f"{RP}/models/entity/{N}_{s.nome}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{N}.{s.nome}", "texture_width": L, "texture_height": L, "visible_bounds_width": s.caixa[0], "visible_bounds_height": s.caixa[1], "visible_bounds_offset": [0, s.caixa[2], 0]}, "bones": b}]})

def mao(nome):   # mesma base das espadas que já funcionam: punho em (-6, 13, 0), lâmina pra cima, fio virado pra z
    m = Modelo(nome); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); return m
def chifre(m, osso, zona, base, passos, grosso):
    """chifre curvo: lista de (direção, comprimento), no plano yz ou xy"""
    p = list(base)
    for k, ((dx, dy, dz), c) in enumerate(passos):
        t = grosso * (1 - k / (len(passos) + .6)); n = math.sqrt(dx * dx + dy * dy + dz * dz); dx, dy, dz = dx / n, dy / n, dz / n; q = [p[0] + dx * c / 2, p[1] + dy * c / 2, p[2] + dz * c / 2]
        rot = [0, 0, math.degrees(math.atan2(dx, dy))] if dx else [math.degrees(math.atan2(-dz, dy)), 0, 0]
        m.cubo(osso, zona, q, (round(t, 2), round(c + t * .35, 2), round(t, 2)), rot if any(rot) else None); p = [p[0] + dx * c, p[1] + dy * c, p[2] + dz * c]

def espada(est):
    m = mao(f"espada{est}"); q = "pose"; P = lambda x, y, z: (-6 + x, 13 + y, z)
    if est == 1:   # quase um galho: fina, torta, com uma brasinha só
        m.cubo(q, "couro", P(0, -1.5, 0), (1.3, 6, 1.3)); m.cubo(q, "galho", P(0, 1.9, 0), (1.5, .9, 3.4))
        z = 0
        for k, (h, w, dz) in enumerate([(4.5, 1.7, 0), (4.5, 1.6, .35), (4, 1.4, .1), (3.5, 1.2, -.3), (2.5, .8, -.1)]): y = 2.3 + sum([4.5, 4.5, 4, 3.5, 2.5][:k]) + h / 2; m.cubo(q, "galhoracha" if k in (1, 2) else "galho", P(0, y, dz), (.8, h, w))
        m.cubo(q, "galho", P(0, 9.6, -1.3), (.6, 2.6, .6), (-40, 0, 0)); m.cubo(q, "galho", P(0, 14, 1.2), (.5, 2, .5), (38, 0, 0)); m.cubo(q, "brasa", P(0, 3.4, 0), (1, .7, .7)); return m.salva()
    i = est - 2; lam = ["lamina1", "lamina2", "lamina3"][i]; alt = [21, 25, 29][i]; larg = [3, 3.9, 4.8][i]; esp = [.9, 1.1, 1.4][i]
    # punho e pomo
    for k in range(4): m.cubo(q, "couro" if k % 2 else "chifre", P(0, -4.6 + k * 1.7, 0), (1.35 + .15 * (k % 2), 1.7, 1.35 + .15 * (k % 2)))
    m.cubo(q, "chifre", P(0, -6.1, 0), (1.9, 1.5, 1.9)); m.cubo(q, "brasa", P(0, -6.1, 0), (2.1, .6, .9))
    if i: m.cubo(q, "chifre", P(0, -7.3, 0), (1, 1.4, 1))
    # guarda: caveira com olhos de brasa e chifres
    m.cubo(q, "osso" if i else "chifre", P(0, 2.9, 0), (2 + .3 * i, 2.4, 2.8 + .3 * i)); m.cubo(q, "chifre", P(0, 2.2, 0), (1.5, 1.2, 5 + i))
    for s in (1, -1):
        for lado in (1, -1): m.cubo(q, "brasa", P(lado * (1 + .15 * i), 3.1, s * .75), (.25, .6, .7))
        if i == 0: chifre(m, q, "chifre", P(0, 2.2, s * 2.3), [((0, .4, s), 1.6), ((0, 1.2, s * .6), 1.4)], 1.1)
        else: chifre(m, q, "chifre", P(0, 2, s * 2.4), [((0, -.25, s), 1.8), ((0, .35, s), 1.9), ((0, 1, s * .8), 2), ((0, 1, s * .15), 1.9), ((0, 1, -s * .45), 1.5)][: 4 + (i > 1)], 1.5 + .25 * i)
        if i > 1: m.cubo(q, "chifre", P(0, 4.3, s * 1.9), (.8, 1.8, .8), (s * 30, 0, 0)); m.cubo(q, "osso", P(0, 1.4, s * 1.1), (.9, 1.6, .5))
    # lâmina em pedaços, serrilhada, miolo de brasa saindo dos lados
    n = [6, 7, 8][i]; h = alt / n
    for k in range(n):
        y = 4 + h * (k + .5); f = 1 - .06 * k if k < n - 1 else .55; d = (.18 if k % 2 else -.18) * (i + 1) * .7; w = larg * f
        m.cubo(q, lam, P(0, y, d), (esp, round(h + .05, 3), round(w, 3))); m.cubo(q, "fio", P(0, y, d - w / 2 - .2), (esp * .45, round(h * .94, 3), .55))
        if i: m.cubo(q, "brasa", P(0, y, d), (esp + .14, round(h * .7, 3), round(.35 + .2 * (k % 3), 3)), (14 if k % 2 else -14, 0, 0))
        if k < n - 1: m.cubo(q, lam, P(0, y + h * .25, d + w / 2 + .2), (esp * .7, round(h * .55, 3), round(.9 + .3 * i, 2)), (35, 0, 0))
    m.cubo(q, lam, P(0, 4 + alt + .1, 0), (esp * .9, larg * .5, larg * .5), (45, 0, 0)); m.cubo(q, "fio", P(0, 4 + alt + .5, -.1), (esp * .5, larg * .4, larg * .4), (45, 0, 0))
    if i > 1:   # brasa escorrendo
        for z, y, c in ((2, 6, 2.4), (-1.6, 3.6, 1.8), (.8, 12, 1.5)): m.cubo(q, "brasa", P(0, y - c / 2, z + .4), (.5, c, .5))
    m.salva()
for e in (1, 2, 3, 4): espada(e)

m = mao("cristal"); q = "pose"; C = lambda x, y, z: (-6 + x, 13 + y, z)
m.osso("gira", C(0, 2, 0), q)
for y, l, h in ((2, 3, 2.6), (4, 2.2, 1.8), (5.4, 1.2, 1.5), (.1, 2.2, 1.6), (-1.2, 1.2, 1.4)): m.cubo("gira", "gema", C(0, y, 0), (l, h, l), (0, 45, 0))
for s in (1, -1): chifre(m, "gira", "chifre", C(0, -1.6, s * 1), [((0, .2, s), 1.3), ((0, 1, s * .7), 1.8), ((0, 1, 0), 1.8), ((0, 1, -s * .6), 1.4)], 1)
m.cubo("gira", "chifre", C(0, -2, 0), (1.8, 1, 2.4))
m.salva()

def peca(nome, f): m = Modelo(nome, (4, 4, 1.2)); f(m); m.salva()
def elmo(m):
    m.cubo("head", "placa", (0, 28, 0), (8, 8, 8), inflate=.75); m.cubo("head", "chifre", (0, 30.6, -4.9), (8.6, 1.4, .8)); m.cubo("head", "chifre", (0, 29, -5), (1.2, 4, .7))
    for s in (1, -1):
        m.cubo("head", "brasa", (s * 2.1, 28.4, -4.8), (2.2, .8, .4), (0, 0, s * -12)); m.cubo("head", "osso", (s * 2.6, 25, -4.8), (1, 2.2, .6)); m.cubo("head", "osso", (s * 1, 25.2, -4.8), (.8, 1.6, .6))
        chifre(m, "head", "chifre", (s * 4, 30.5, 0), [((s, .15, 0), 2.6), ((s * .9, .8, 0), 2.6), ((s * .3, 1, 0), 2.6), ((-s * .35, 1, 0), 2.4)], 2.2)
def peito(m):
    m.cubo("body", "placa", (0, 18, 0), (8, 12, 4), inflate=.85); m.cubo("body", "brasa", (0, 20, -3), (1.6, 1.6, .5), (0, 0, 45)); m.cubo("body", "chifre", (0, 18, 3), (1.4, 10, .8))
    for s in (1, -1):
        a = "leftArm" if s > 0 else "rightArm"
        for k in range(3): m.cubo("body", "osso", (s * 2.2, 20.5 - k * 2.2, -2.95), (3 - .4 * k, .7, .5), (0, 0, s * 14))
        m.cubo(a, "placa", (s * 6, 18, 0), (4, 12, 4), inflate=.6); m.cubo(a, "chifre", (s * 6.6, 24, 0), (5.6, 2.4, 5.6)); m.cubo(a, "brasa", (s * 6.4, 22.6, 0), (5.3, .4, 5.3)); chifre(m, a, "chifre", (s * 7.6, 25, 0), [((s * .8, 1, 0), 2), ((s * .2, 1, 0), 1.8)], 1.5); m.cubo(a, "lamina3", (s * 8.9, 15.5, 0), (.7, 4, 1.6), (0, 0, s * 8))
def calca(m):
    m.cubo("body", "couro", (0, 12.6, 0), (8, 1.6, 4), inflate=.95); m.cubo("body", "brasa", (0, 12.6, -3.1), (1.4, 1.2, .3))
    for s in (1, -1): o = "leftLeg" if s > 0 else "rightLeg"; m.cubo(o, "placa", (s * 1.9, 8, 0), (4, 8, 4), inflate=.45); m.cubo(o, "chifre", (s * 2, 6.6, -2.7), (3, 2.4, .9)); m.cubo(o, "brasa", (s * 2, 6.6, -3.2), (.8, .8, .2)); m.cubo(o, "lisa", (s * 4.3, 10, 0), (.7, 4.4, 3.6), (0, 0, s * 8))
def bota(m):
    for s in (1, -1): o = "leftLeg" if s > 0 else "rightLeg"; m.cubo(o, "placa", (s * 1.9, 2.6, 0), (4, 5, 4), inflate=.7); m.cubo(o, "chifre", (s * 1.9, 1, -3.1), (4, 1.8, 1.8)); m.cubo(o, "brasa", (s * 1.9, 5.3, 0), (5.5, .5, 5.5)); [m.cubo(o, "osso", (s * 1.9 + k * 1.3, .6, -4.2), (.7, .8, 1.1)) for k in (-1, 0, 1)]
for n, f in (("elmo", elmo), ("peito", peito), ("calca", calca), ("bota", bota)): peca(n, f)

# ---------------------------------------------------------------- animações e acopláveis
grava(f"{RP}/animations/{N}.animation.json", {"format_version": "1.8.0", "animations": {
    f"animation.{N}.espada3": {"loop": True, "bones": {"pose": {"rotation": [72, 0, 0]}}}, f"animation.{N}.espada1": {"loop": True, "bones": {"pose": {"rotation": [57.44, 32.89, -92.15], "position": [-1.5, -5, 2], "scale": .56}}},
    f"animation.{N}.cristal3": {"loop": True, "bones": {"pose": {"rotation": [20, 0, 0], "position": [0, -2, -1], "scale": .9}}}, f"animation.{N}.cristal1": {"loop": True, "bones": {"pose": {"rotation": [33.61, 9.15, -116.55], "position": [2, -2.5, -1], "scale": .7}}},
    f"animation.{N}.gira": {"loop": True, "bones": {"gira": {"rotation": [0, "q.life_time*70", 0], "scale": "1+math.sin(q.life_time*160)*0.05"}}}, f"animation.{N}.some": {"loop": True, "bones": {"root": {"scale": 0}}}}})
grava(f"{RP}/render_controllers/{N}.render_controllers.json", {"format_version": "1.10.0", "render_controllers": {f"controller.render.{N}": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
def acopla(item, geo, anims, animate, setup=None):
    grava(f"{RP}/attachables/{N}_{item}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{N}:{item}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": f"textures/{N}/atlas", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{N}.{geo}"}, "animations": {k: f"animation.{N}.{v}" for k, v in anims.items()}, "scripts": {"animate": animate, **({"parent_setup": setup} if setup else {})}, "render_controllers": [f"controller.render.{N}"]}}})
TERC, PRIM = "!c.is_first_person", "c.is_first_person"

# ---------------------------------------------------------------- itens
def item(ident, icone, nome, comp, cat=None): grava(f"{BP}/items/{N}_{ident}.json", {"format_version": "1.21.120", "minecraft:item": {"description": {"identifier": f"{N}:{ident}", "menu_category": {"category": cat or "none"}}, "components": {"minecraft:icon": f"{N}_{icone}", "minecraft:display_name": {"value": nome}, "minecraft:max_stack_size": 1, **comp}}})
for d in range(1, 31):   # um item por dano: a espada troca sozinha de um pro outro. Sem durabilidade = inquebrável
    est = 1 if d <= 7 else 2 if d <= 15 else 3 if d <= 29 else 4; i = "espada" if d == 1 else f"espada_{d}"
    item(i, f"espada{est}", ["§7Demon Vamp", "§cDemon Vamp", "§4Demon Vamp", "§4§lDemon Vamp"][est - 1], {"minecraft:hand_equipped": True, "minecraft:damage": d, "minecraft:can_destroy_in_creative": False, "minecraft:rarity": ["common", "uncommon", "rare", "epic"][est - 1], "minecraft:enchantable": {"slot": "sword", "value": 15}, "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Usar poder", "minecraft:fire_resistant": {"value": True}, "minecraft:tags": {"tags": ["minecraft:is_sword", f"{N}:espada"]}}, "equipment" if d == 1 else None)
    acopla(i, f"espada{est}", {"m3": "espada3", "m1": "espada1"}, [{"m3": TERC}, {"m1": PRIM}])
item("cristal", "cristal", "§4Cristal Demon", {"minecraft:rarity": "epic", "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Forma Demon", "minecraft:fire_resistant": {"value": True}}, "equipment")
acopla("cristal", "cristal", {"g": "gira", "m3": "cristal3", "m1": "cristal1"}, ["g", {"m3": TERC}, {"m1": PRIM}])
for i, nome, slot, prot, camada in (("elmo", "Elmo Demoníaco", "head", 4, "helmet"), ("peito", "Peitoral Demoníaco", "chest", 9, "chest"), ("calca", "Calça Demoníaca", "legs", 7, "leg"), ("bota", "Botas Demoníacas", "feet", 4, "boot")):
    item(i, i, "§4" + nome, {"minecraft:rarity": "epic", "minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": prot}, "minecraft:enchantable": {"slot": f"armor_{ {'head': 'head', 'chest': 'torso', 'legs': 'legs', 'feet': 'feet'}[slot]}", "value": 15}, "minecraft:fire_resistant": {"value": True}}, "equipment")
    acopla(i, i, {"some": "some"}, [{"some": PRIM}], f"v.{camada}_layer_visible=0.0;")
# receita barata de propósito: ela nasce fraca
grava(f"{BP}/recipes/{N}_espada.json", {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": f"{N}:espada"}, "tags": ["crafting_table"], "pattern": [" O ", "ROR", " G "], "key": {"O": {"item": "minecraft:bone"}, "R": {"item": "minecraft:redstone"}, "G": {"item": "minecraft:stick"}}, "unlock": [{"item": "minecraft:bone"}], "result": {"item": f"{N}:espada", "count": 1}}})
ICONES = ["espada1", "espada2", "espada3", "espada4", "cristal", "elmo", "peito", "calca", "bota"]
grava(f"{RP}/textures/item_texture.json", {"resource_pack_name": N, "texture_name": "atlas.items", "texture_data": {f"{N}_{i}": {"textures": f"textures/{N}/itens/{i}"} for i in ICONES}})

# ---------------------------------------------------------------- partículas próprias (bolinha macia que brilha)
y, x = np.mgrid[0:16, 0:16] - 7.5; a = np.clip(1 - np.hypot(x, y) / 7.5, 0, 1) ** 1.3; Image.fromarray(np.dstack([np.full((16, 16, 3), 255), a * 255]).astype("uint8")).save(f"{RP}/textures/{N}/luz.png")
def particula(nome, qtd, vida, tam, cor, fim, vel, acel, raio): grava(f"{RP}/particles/{N}_{nome}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"{N}:{nome}", "basic_render_parameters": {"material": "particles_add", "texture": f"textures/{N}/luz"}}, "components": {"minecraft:emitter_rate_instant": {"num_particles": qtd}, "minecraft:emitter_lifetime_once": {"active_time": .05}, "minecraft:emitter_shape_sphere": {"radius": raio, "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": vida}, "minecraft:particle_initial_speed": vel, "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, acel, 0], "linear_drag_coefficient": 1.5}, "minecraft:particle_appearance_billboard": {"size": [f"{tam}*(1-v.particle_age/v.particle_lifetime)"] * 2, "facing_camera_mode": "lookat_xyz", "uv": {"texture_width": 16, "texture_height": 16, "uv": [0, 0], "uv_size": [16, 16]}}, "minecraft:particle_appearance_tinting": {"color": {"interpolant": "v.particle_age/v.particle_lifetime", "gradient": {"0.0": cor, "1.0": fim}}}}}})
particula("alma", 3, .55, .13, "#FFFF5A3C", "#FF6A0808", .25, .6, .12); particula("sangue", 4, .7, .16, "#FFFF3020", "#FF3A0404", .5, 1.4, .25)
particula("presa", 14, .6, .22, "#FFFF6A48", "#FF500606", 1.2, 5, .35); particula("raio", 2, .25, .12, "#FFFF7A50", "#FFB01010", .05, 0, .03); particula("veneno", 5, 1, .2, "#FF9A3BD0", "#FF2A7A20", .5, .7, .4)

# ---------------------------------------------------------------- manifests, textos e capa
U = {k: f"de3a0a3b-66d1-4b0e-9c52-7a31f0b9{i:04d}" for i, k in enumerate(("rp", "rpm", "bp", "bpm", "bps"), 1)}; NOME = "Demon Vamp"
desc = "A espada que começa fraca e cresce devorando almas. Cada mob que você mata vira um poder dela. Por @0neajx"; meta = {"authors": ["@0neajx"], "product_type": "addon"}
cab = lambda u, n: {"name": n, "description": desc, "uuid": u, "version": VERSAO, "min_engine_version": [1, 26, 30]}
grava(f"{RP}/manifest.json", {"format_version": 2, "header": cab(U["rp"], NOME), "modules": [{"type": "resources", "uuid": U["rpm"], "version": VERSAO}], "metadata": meta})
grava(f"{BP}/manifest.json", {"format_version": 2, "header": cab(U["bp"], NOME), "modules": [{"type": "data", "uuid": U["bpm"], "version": VERSAO}, {"type": "script", "language": "javascript", "uuid": U["bps"], "entry": "scripts/main.js", "version": VERSAO}], "dependencies": [{"uuid": U["rp"], "version": VERSAO}, {"module_name": "@minecraft/server", "version": "2.8.0"}, {"module_name": "@minecraft/server-ui", "version": "2.1.0"}], "metadata": meta})
capa = Image.open(RAIZ + "/images/demon-vamp.jpg").convert("RGB").resize((256, 256), Image.LANCZOS)
for b in (BP, RP): capa.save(b + "/pack_icon.png")
print("gerado")
