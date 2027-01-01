"""Ícones: cada poder é o próprio personagem no instante da batida, com a arma do poder do lado.
uso: THREE_DIR=<pasta com node_modules de three e molangjs> python3 gera_icones.py <pasta montada> [filtro]"""
import sys, os, json, re, subprocess, glob
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np; from PIL import Image
from arte import cor, NS
W = os.path.abspath(sys.argv[1]); RP = "Hashiras_NJ_RP/"; TMP = W + "/../icones_tmp"; os.makedirs(TMP, exist_ok=True)
VISOR = os.path.join(AQUI, "..", "Sete_Pecados_NJ_tools", "visor.js")
V0 = {"v.cx": 4, "v.cz": 0, "v.cv": 0, "v.ve": 0, "v.vg": .2, "variable.cx": 4, "variable.cz": 0, "variable.cv": 0, "variable.ve": 0, "variable.vg": .25, "q.life_time": .9}
IDX = {k: f[len(W) + 1:] for f in glob.glob(f"{W}/{RP}animations/*.json") for k in json.load(open(f))["animations"]}
A = lambda n: [IDX["animation.%s.%s" % (NS, n)], "animation.%s.%s" % (NS, n), 1]
def it(nome, anims=(), q=None, t=.9, tex="hashiras", **k):
    a = [A(nome)] if f"animation.{NS}.{nome}" in IDX else []; return dict(geo=f"{RP}models/entity/{NS}_{nome}.geo.json", tex=f"{RP}textures/{NS}/{tex}.png", anims=a + list(anims), t=t, q={**V0, **(q or {})}, emis=1, **k)
def corpo():
    """um boneco simples para os ícones: cabeça, tronco, braços e pernas com pele e cabelo de cada linhagem"""
    B = [("waist", None, (0, 12, 0), None), ("body", "waist", (0, 24, 0), ((-4, 12, -2), (8, 12, 4), (16, 16))), ("head", "body", (0, 24, 0), ((-4, 24, -4), (8, 8, 8), (0, 0))), ("rightArm", "body", (-5, 22, 0), ((-8, 12, -2), (4, 12, 4), (40, 16))), ("leftArm", "body", (5, 22, 0), ((4, 12, -2), (4, 12, 4), (32, 48))), ("rightLeg", None, (-1.9, 12, 0), ((-3.9, 0, -2), (4, 12, 4), (0, 16))), ("leftLeg", None, (1.9, 12, 0), ((-.1, 0, -2), (4, 12, 4), (16, 48)))]
    bones = [{"name": "root", "pivot": [0, 0, 0]}] + [{"name": n, "parent": p or "root", "pivot": list(v), **({"cubes": [{"origin": list(c[0]), "size": list(c[1]), "uv": list(c[2])}]} if c else {})} for n, p, v, c in B]
    json.dump({"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.corpo", "texture_width": 64, "texture_height": 64}, "bones": bones}]}, open(W + "/corpo.geo.json", "w"))
    for k, (pele, cab, olho) in dict(anjo=("f0cdb2", "f3e3b4", "d79a2c"), veu=("e9c6b6", "3a2450", "9a5bd0"), oni=("c9a9a2", "efe8e6", "d01822")).items():
        im = np.zeros((64, 64, 4), np.uint8); im[:] = cor(pele)[:4]; im[..., 3] = 255; c = np.array(cor(cab)[:3]); im[0:8, 0:32, :3] = c; im[8:16, 0:8, :3] = c; im[8:16, 16:32, :3] = c; im[8:10, 8:16, :3] = c; im[10:12, 8:9, :3] = c; im[10:13, 15:16, :3] = c; im[10:11, 11:13, :3] = c
        for x in (9, 10, 13, 14): im[12:14, x, :3] = (255, 255, 255)
        for x in (10, 13): im[12:14, x, :3] = cor(olho)[:3]
        im[14:15, 11:13, :3] = np.array(cor(pele)[:3]) * .7; r = np.random.default_rng(3).normal(1, .03, (64, 64, 1)); im[..., :3] = np.clip(im[..., :3] * r, 0, 255); Image.fromarray(im).save(f"{W}/corpo_{k}.png")
corpo(); gente = lambda k, a, t: dict(geo="corpo.geo.json", tex=f"corpo_{k}.png", anims=a, t=t, q={})
def veste(k, j, t, esp=True, q=None):
    a = [A("j." + j)] if j else []; n = {"anjo": "angelico", "veu": "veu"}.get(k)
    if k == "oni": return [gente(k, a, t), it("chifres", a, t=t)] + [it(p + "_carmesim", a, t=t, tex="atlas") for p in ("roupa", "hakama", "tabi")]
    l = [gente(k, a, t)] + [it(p + n, a + ([A("some_bainha")] if esp and p == "roupa_" else []), q=q, t=t) for p in ("roupa_", "hakama_", "tabi_")]
    return l + ([it("katana_" + n, a + [A("pose.espada3")], q=q, t=t)] if esp else [])
# arma do poder: nome do modelo -> (escala, posição, giro); na frente ou atrás do corpo
LADO = dict(pena=(1.5, (-1.0, .2, -.6)), lanca_luz=(.9, (-1.1, .2, -.2)), espada_luz=(.28, (-1.15, 0, .5)), leao_luz=(.9, (-1.1, 0, -.5)), escudo_luz=(.85, (0, .1, 0)), portao=(.45, (0, 0, 1.3)), sino=(.75, (-1.1, .3, .2)), trombeta=(1.2, (-1.1, .3, 0)), selo_anjo=(1.1, (0, .02, 0)), selo_veu=(1.1, (0, .02, 0)), selo_oni=(1.1, (0, .02, 0)),
    fita=(1, (-1.1, .2, -.2)), agulha=(1.2, (-1.1, .3, -.2)), cortina=(.55, (0, 0, .9)), leque_veu=(1.1, (-1.0, .3, .3)), casulo_veu=(.6, (-1.25, 0, 0)), mascara=(.95, (-.95, .5, -.3)), dragao_veu=(.34, (-1.1, .6, -.4)), estandarte=(.45, (-1.2, 0, .5)), lanca_oni=(.9, (-1.1, .2, -.2)), fita_oni=(1, (-1.1, .2, -.2)), agulha_oni=(1.2, (-1.1, .3, -.2)))
BASE = lambda m: m.replace("_oni", {"lanca_oni": "_luz"}.get(m, "")) if m in ("lanca_oni", "fita_oni", "agulha_oni") else m
def arma(m, t=.9, esc=None, pos=None, yaw=None):
    if m not in LADO: return None
    e, p = LADO[m]; n = {"selo_oni": "selo", "casulo_veu": "casulo"}.get(m, BASE(m)); tex = "hashiras_oni" if BASE(m) != m else "atlas_oni" if m == "selo_oni" else "atlas_veu" if m == "casulo_veu" else "hashiras"
    return it(n, t=t, tex=tex, escala=esc or e, pos=list(pos or p), yaw=35 if yaw is None else yaw)
C = []
def cena(nome, itens, cam, olha, fov=34): C.append(dict(itens=[x for x in itens if x], cam=list(cam), olha=list(olha), fov=fov, w=256, h=256, fundo=None, arq=f"{TMP}/{nome}.png"))
def poderes():
    s = open(W + "/Hashiras_NJ_BP/scripts/dados_classes.js").read(); L = json.loads(re.search(r"LINHAGENS = (.*?);\n", s)[1]); CAMS = [(1.6, 1.7, -4.3), (-1.5, 1.5, -4.4), (2.9, 1.9, -3.4), (-2.7, 2.1, -3.6), (.5, 2.7, -4.2)]
    PAD = dict(anjo=["pena", "lanca_luz", "espada_luz", "leao_luz", None, "escudo_luz", "portao", "sino", "selo_anjo", "selo_anjo"], veu=["fita", "agulha", "cortina", None, "leque_veu", "fita", "casulo_veu", "mascara", "dragao_veu", "selo_veu"], oni=["lanca_oni", None, "selo_oni"])
    for k, v in L.items():
        cats = [c["nome"] for c in v["cats"]]
        for x in v["poderes"]:
            i = x["i"]; cat = cats.index(x["cat"]); ms = [o.get("m") or o.get("v") for _, _, o in x["passos"]]; m = next((q for q in ms if q in LADO), None) or PAD[k][cat]; c = CAMS[(i * 3 + cat) % 5]; est = any(s[1] in ("chicote", "corte", "investida", "feixe") for s in x["passos"]); q = {"v.ve": 1, "variable.ve": 1} if est else {}
            g = veste(k, x["gesto"], x["hit"] / 20 + .03, esp=k != "oni" and (est or i % 2 == 0), q=q); a = arma(m, t=.4 + (i % 7) * .31, yaw=(35 if c[0] > 0 else -35) + i % 3 * 12)
            if a and m in ("mascara", "selo_anjo", "selo_veu", "selo_oni", "escudo_luz", "portao", "cortina"): a["yaw"] = 0
            elif a and c[0] < 0: a["pos"][0] *= -1
            cena("p_" + x["id"], g + [a] + ([it("roupa_angelico_asas", [A("j." + x["gesto"])], t=x["hit"] / 20 + .03)] if k == "anjo" and cat == 4 else []), c, (0, .95, 0), 36 + (4 if est else 0))
        for i in range(len(cats)):
            m = PAD[k][i]
            if m: P = dict(espada_luz=((4, 4.5, -11), (0, 3.9, 0), 46), portao=((3, 3, -10), (0, 2.6, 0), 38), cortina=((2, 2.5, -8), (0, 2, 0), 36), dragao_veu=((5.5, 2.4, -4.5), (0, .9, .6), 40), sino=((2, 2, -5), (0, 1.4, 0), 36), selo_anjo=((0, 3.2, -1.6), (0, 0, 0), 36), selo_veu=((0, 3.2, -1.6), (0, 0, 0), 36), selo_oni=((0, 3.2, -1.6), (0, 0, 0), 36), escudo_luz=((1.5, 2, -4), (0, .9, 0), 36), casulo_veu=((1.5, 2, -4.4), (0, 1, 0), 38), leao_luz=((1.5, 1.3, -3.6), (0, .8, 0), 32), lanca_luz=((2.6, 1.9, -1.6), (0, .75, 0), 36), lanca_oni=((2.6, 1.9, -1.6), (0, .75, 0), 36), fita=((2.5, 2, -2), (0, .75, .6), 32), agulha=((1.6, 1.5, -1), (0, .75, .3), 34), leque_veu=((1.3, 2.9, -2), (0, .75, -.4), 34), mascara=((.8, 1.2, -2.2), (0, .8, 0), 32)).get(m, ((1.4, 1.6, -1.2), (0, .75, 0), 34)); cena(f"q_{k}{i}", [arma(m, esc=1, pos=(0, 0, 0), yaw=0)], *P)
            elif k == "anjo": cena("q_anjo4", [it("roupa_angelico_asas")], (1.5, 2, 4.4), (0, 1.15, 0), 38)
            elif k == "veu": cena("q_veu3", veste("veu", "ve_gira", .3, q={"v.ve": 1, "variable.ve": 1}), (2.4, 2, -5), (0, 1, 0), 42)
            else: cena("q_oni1", veste("oni", None, 0), (.9, 1.9, -2.6), (0, 1.5, 0), 36)
def coisas():
    F = (1.5, 1.7, -3.6)
    for n in ("angelico", "veu"): cena("roupa_" + n, [it("roupa_" + n, [A("some_bainha")])], F, (0, 1.1, 0), 30); cena("hakama_" + n, [it("hakama_" + n)], (1.2, 1.1, -2.6), (0, .45, 0), 28); cena("tabi_" + n, [it("tabi_" + n)], (1, .9, -1.9), (0, .12, 0), 24)
    cena("katana_angelico", [it("katana_angelico", [A("some_bainha")])], (3, 1.5, -1.6), (.37, 1.52, 0), 44); cena("katana_veu", [it("katana_veu", [A("some_bainha")])], (9, 3.4, -4), (.37, 2.9, 0), 36)
    for k in ("anjo", "veu", "oni"): cena("orbe_" + k, [it("orbe_" + k)], (.62, 1.06, -1.3), (.37, .83, 0), 30)
    cena("sangue_oni", [it("sangue_oni")], (.6, 1.0, -.9), (.37, .84, 0), 28); cena("chifres", [it("chifres")], (.7, 2.4, -2), (0, 2.05, 0), 32); cena("kunai", [it("kunai")], (1.1, 1.5, -.9), (0, .75, 0), 36); cena("bandagem", [it("bandagem")], (1, 1.2, -1.2), (.37, .82, 0), 28)
    cena("toco", [it("toco_be")], (-.9, 1.5, -1.3), (-.37, 1.33, 0), 24); cena("faixa", [it("faixa_be")], (-1, 1.5, -1.7), (-.3, 1.25, 0), 30)
    for i, c in enumerate(("pardo", "negro", "polar", "sakura")): cena("urso_" + c, [it("urso_" + c, [A("urso")], q={"q.modified_move_speed": .2}, t=1, tex="ursos")], (3.1, 1.9, -3.9), (.05, .95, -.6), 46)
    for c in range(5): cena(f"selo_oni_{c}", [it("selo", tex="atlas_oni", yaw=c * 20), *([it("chifres", escala=.5 + c * .16, pos=[0, -.95 - c * .28, 0])] if c else [])], (0, 2.6 - c * .1, -1.7), (0, .1 + c * .05, 0), 38)
poderes(); coisas(); f = sys.argv[2] if len(sys.argv) > 2 else ""; C = [c for c in C if re.search(f, os.path.basename(c["arq"]))]
json.dump(dict(raiz=W, cenas=C), open(TMP + "/c.json", "w")); r = subprocess.run(["node", VISOR, TMP + "/c.json"], env=os.environ, capture_output=True, text=True); print((r.stdout + r.stderr)[:1500])
def fecha(im):
    """corta a sobra, põe contorno escuro fino e reduz para 64"""
    b = im.getbbox(); im = im.crop(b) if b else im; l = max(im.size); q = Image.new("RGBA", (l, l)); q.paste(im, ((l - im.width) // 2, (l - im.height) // 2)); q = q.resize((62, 62), Image.BOX); o = np.zeros((64, 64, 4), np.float64); o[1:63, 1:63] = np.asarray(q); a = np.where(o[..., 3] > 110, 255, 0); viz = np.zeros_like(a)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): viz |= np.roll(a, (dy, dx), (0, 1))
    o[..., 3] = a; b = (a == 0) & (viz > 0); o[b] = (24, 14, 26, 255); return Image.fromarray(o.astype(np.uint8))
os.makedirs(AQUI + "/icones", exist_ok=True)
for c in C: n = os.path.basename(c["arq"]); fecha(Image.open(c["arq"]).convert("RGBA")).quantize(64, method=2, dither=0).convert("RGBA").save(f"{AQUI}/icones/{n}", optimize=True)
print(len(C), "ícones")
