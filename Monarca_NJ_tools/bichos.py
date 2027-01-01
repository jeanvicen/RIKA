"""As sombras dos mobs do jogo: mapa de pintura, pele original, poses, animações, entidades e inteligência."""
import glob
from base import *
from modelo import Modelo, olho, json_geo
from criaturas import PROPRIOS

# id: (nome, classe, patente/porte, {opções}) — vida, dano, velocidade e caixa saem do comportamento do próprio jogo
# classe: corpo, arco, magia, estouro, sonico | jeito: chao, voa (voa e paira)
B = {
 "zombie": ("Zumbi", "corpo"), "husk": ("Zumbi-múmia", "corpo"), "drowned": ("Afogado", "corpo"), "zombie_villager_v2": ("Aldeão Zumbi", "corpo"), "zombie_pigman": ("Piglin Zumbi", "corpo"), "frostbite": ("Zumbi Gélido", "corpo"),
 "skeleton": ("Esqueleto", "arco"), "stray": ("Esqueleto Errante", "arco"), "bogged": ("Esqueleto do Pântano", "arco"), "parched": ("Esqueleto Ressecado", "arco"), "wither_skeleton": ("Esqueleto Wither", "corpo"),
 "wolf": ("Lobo", "corpo"), "spider": ("Aranha", "corpo"), "cave_spider": ("Aranha das Cavernas", "corpo"), "iron_golem": ("Golem de Ferro", "corpo"), "enderman": ("Enderman", "corpo"), "ravager": ("Devastador", "corpo"), "warden": ("Warden", "sonico"),
 "creeper": ("Creeper", "estouro"), "slime": ("Slime", "corpo"), "magma_cube": ("Cubo de Magma", "corpo"), "sulfur_cube": ("Cubo de Enxofre", "corpo"), "silverfish": ("Traça", "corpo"), "endermite": ("Endermite", "corpo"), "creaking": ("Rangente", "corpo"),
 "blaze": ("Blaze", "magia", "voa"), "ghast": ("Ghast", "magia", "voa"), "happy_ghast": ("Ghast Feliz", "magia", "voa"), "breeze": ("Breeze", "magia"), "phantom": ("Phantom", "corpo", "voa"), "vex": ("Vex", "corpo", "voa"), "shulker": ("Shulker", "magia"),
 "guardian": ("Guardião", "magia", "voa"), "elder_guardian": ("Guardião Ancião", "magia", "voa"), "wither": ("Wither", "magia", "voa"), "ender_dragon": ("Dragão do Fim", "magia", "voa"),
 "evocation_illager": ("Evocador", "magia"), "vindicator": ("Vingador", "corpo"), "pillager": ("Saqueador", "magia"), "witch": ("Bruxa", "magia"), "piglin": ("Piglin", "corpo"), "piglin_brute": ("Piglin Bárbaro", "corpo"), "hoglin": ("Hoglin", "corpo"), "zoglin": ("Zoglin", "corpo"),
 "villager_v2": ("Aldeão", "corpo"), "wandering_trader": ("Vendedor Ambulante", "corpo"), "copper_golem": ("Golem de Cobre", "corpo"), "snow_golem": ("Golem de Neve", "magia"),
 "cow": ("Vaca", "corpo"), "mooshroom": ("Coguvaca", "corpo"), "pig": ("Porco", "corpo"), "sheep": ("Ovelha", "corpo"), "chicken": ("Galinha", "corpo"), "rabbit": ("Coelho", "corpo"), "goat": ("Cabra", "corpo"), "fox": ("Raposa", "corpo"), "cat": ("Gato", "corpo"), "ocelot": ("Jaguatirica", "corpo"),
 "panda": ("Panda", "corpo"), "polar_bear": ("Urso Polar", "corpo"), "horse": ("Cavalo", "corpo"), "donkey": ("Burro", "corpo"), "mule": ("Mula", "corpo"), "skeleton_horse": ("Cavalo Esqueleto", "corpo"), "zombie_horse": ("Cavalo Zumbi", "corpo"), "llama": ("Lhama", "magia"), "trader_llama": ("Lhama do Vendedor", "magia"),
 "camel": ("Camelo", "corpo"), "camel_husk": ("Camelo Múmia", "corpo"), "sniffer": ("Farejador", "corpo"), "armadillo": ("Tatu", "corpo"), "turtle": ("Tartaruga", "corpo"), "frog": ("Sapo", "corpo"), "strider": ("Lavagante", "corpo"),
 "bat": ("Morcego", "corpo", "voa"), "parrot": ("Papagaio", "corpo", "voa"), "bee": ("Abelha", "corpo", "voa"), "allay": ("Allay", "corpo", "voa"),
 "squid": ("Lula", "corpo", "voa"), "glow_squid": ("Lula Brilhante", "corpo", "voa"), "dolphin": ("Golfinho", "corpo", "voa"), "axolotl": ("Axolote", "corpo"), "cod": ("Bacalhau", "corpo", "voa"), "salmon": ("Salmão", "corpo", "voa"), "pufferfish": ("Baiacu", "corpo", "voa"), "tropicalfish": ("Peixe Tropical", "corpo", "voa"), "tadpole": ("Girino", "corpo", "voa"),
 "nautilus": ("Náutilo", "corpo", "voa"), "zombie_nautilus": ("Náutilo Zumbi", "corpo", "voa"),
}
GEO = {"bogged": "geometry.skeleton.bogged", "stray": "geometry.skeleton.v1.8", "zombie": "geometry.zombie.v1.8", "pufferfish": "geometry.pufferfish.large.v1.8", "witch": "geometry.villager.witch.v1.8", "frostbite": "geometry.frostbite", "parched": "geometry.parched"}
ESCALA = {"bat": .9, "cave_spider": .7, "elder_guardian": 2.35, "donkey": .87, "mule": .92, "evocation_illager": .94, "vindicator": .94, "villager_v2": .94, "wandering_trader": .94, "witch": .94, "polar_bear": 1.2, "rabbit": 1.3, "nautilus": .9, "zombie_nautilus": .9, "ghast": 1.6, "happy_ghast": .8, "slime": 1.9, "magma_cube": 1.9, "sulfur_cube": 1.5, "wither": 1.6, "tadpole": 1.6, "phantom": 1.3, "silverfish": 1.4, "endermite": 1.4}
VIDA = {"ender_dragon": 220, "wither": 260, "warden": 400, "slime": 16, "magma_cube": 16, "sulfur_cube": 16}
DANO = {"warden": 22, "ravager": 12, "iron_golem": 13, "ender_dragon": 14, "wither": 12, "elder_guardian": 9, "enderman": 8, "wither_skeleton": 8, "polar_bear": 7, "piglin_brute": 10, "vindicator": 11, "ghast": 9, "creeper": 9, "hoglin": 7, "zoglin": 7, "panda": 6, "sniffer": 7, "creaking": 7, "camel": 6, "camel_husk": 6, "happy_ghast": 6, "horse": 5, "skeleton_horse": 5, "zombie_horse": 5, "evocation_illager": 8, "blaze": 6, "witch": 6, "shulker": 6, "breeze": 6, "phantom": 6, "wolf": 5, "spider": 4, "goat": 4}
ESCONDE = {"horse": r"Mule|Reins|Bridle|Bit|Bag|Saddle", "donkey": r"^Ear|Reins|Bridle|Bit|Bag|Saddle", "mule": r"^Ear|Reins|Bridle|Bit|Bag|Saddle", "skeleton_horse": r"Mule|Reins|Bridle|Bit|Bag|Saddle", "zombie_horse": r"Mule|Reins|Bridle|Bit|Bag|Saddle",
 "camel": "saddle|bridle|reins", "camel_husk": "saddle|bridle|reins", "llama": "chest", "trader_llama": "chest", "turtle": "eggbelly", "armadillo": "rolled_up", "frog": "croaking|tongue", "fox": "head_sleeping", "breeze": "tornado", "enderman": "^hat$"}
SOBRA = r"^hat$|jacket|sleeve|pants|helmet|brim"      # segunda pele: fica de fora (tamparia o rosto)
SEMSOBRA = {"witch"}
# olhos: [(centro x, centro y, largura, altura)] em fração da face; "lados" pinta nas laterais da cabeça
PADRAO = [(.27, .52, .26, .17), (.73, .52, .26, .17)]
OLHOS = {"enderman": [(.2, .6, .36, .13), (.8, .6, .36, .13)], "creeper": [(.25, .4, .25, .25), (.75, .4, .25, .25)], "ghast": [(.26, .42, .3, .12), (.74, .42, .3, .12)], "happy_ghast": [(.24, .5, .22, .16), (.76, .5, .22, .16)], "spider": [(.28, .5, .2, .2), (.72, .5, .2, .2), (.1, .3, .12, .12), (.9, .3, .12, .12), (.42, .25, .1, .1), (.58, .25, .1, .1)], "cave_spider": [(.28, .5, .2, .2), (.72, .5, .2, .2), (.1, .3, .12, .12), (.9, .3, .12, .12), (.42, .25, .1, .1), (.58, .25, .1, .1)],
 "phantom": [(.2, .5, .3, .5), (.8, .5, .3, .5)], "warden": [(.2, .42, .2, .07), (.8, .42, .2, .07)], "ravager": [(.14, .3, .18, .1), (.86, .3, .18, .1)], "iron_golem": [(.25, .45, .25, .12), (.75, .45, .25, .12)], "guardian": [], "elder_guardian": [], "strider": [(.2, .45, .16, .13), (.8, .45, .16, .13)], "silverfish": [(.25, .4, .3, .4), (.75, .4, .3, .4)], "endermite": [(.25, .4, .3, .4), (.75, .4, .3, .4)], "tadpole": [(.15, .4, .28, .4), (.85, .4, .28, .4)], "nautilus": [(.2, .5, .25, .3), (.8, .5, .25, .3)], "zombie_nautilus": [(.2, .5, .25, .3), (.8, .5, .25, .3)], "shulker": [(.27, .55, .22, .13), (.73, .55, .22, .13)], "llama": [(.13, .2, .2, .09), (.87, .2, .2, .09)], "trader_llama": [(.13, .2, .2, .09), (.87, .2, .2, .09)]}
LADOS = {"horse", "donkey", "mule", "skeleton_horse", "zombie_horse", "chicken", "rabbit", "goat", "cod", "salmon", "tropicalfish", "pufferfish", "dolphin", "turtle", "parrot", "camel", "camel_husk", "sniffer", "armadillo", "frog", "axolotl", "bat", "tadpole", "llama", "trader_llama", "fox", "bee", "squid", "glow_squid"} - {"llama", "trader_llama"}
QUAL = {"camel": 1, "camel_husk": 1}      # qual cubo do osso da cabeça leva os olhos
CABECA = {"shulker": "lid", "ghast": "body", "happy_ghast": "body", "slime": "cube", "magma_cube": "insideCube", "sulfur_cube": "sulfur_cube", "strider": "body", "squid": "body", "glow_squid": "body", "bee": "body", "tadpole": "body", "silverfish": "bodyPart_0", "endermite": "section_0", "tropicalfish": "body", "pufferfish": "body", "nautilus": "body", "zombie_nautilus": "body", "wither": "head"}

_G = {}
def geos():
    if _G: return _G
    for p in glob.glob(VANILLA + "/resource_pack/models/**/*.json", recursive=True):
        d = ler(p)
        for g in d.get("minecraft:geometry", []): q = g["description"]; _G[q["identifier"]] = dict(tw=q.get("texture_width"), th=q.get("texture_height"), pai=None, bones=g.get("bones", []), velho=False)
        for k, v in d.items():
            if k.startswith("geometry.") and isinstance(v, dict): i, _, pai = k.partition(":"); _G[i] = dict(tw=v.get("texturewidth"), th=v.get("textureheight"), pai=pai or None, bones=v.get("bones", []), velho=True)
    return _G
def geo(i):
    """geometria do jogo já com a herança resolvida"""
    g = geos()[i]; b = {}; tw, th = g["tw"], g["th"]
    if g["pai"]: p = geo(g["pai"]); b = {x["name"]: dict(x) for x in p["bones"]}; tw, th = tw or p["tw"], th or p["th"]
    for x in g["bones"]: b[x["name"]] = {**b.get(x["name"], {}), **x}
    return dict(id=i, tw=int(tw or 64), th=int(th or 64), bones=list(b.values()), velho=g["velho"])
def cliente(i):
    m = [ler(p)["minecraft:client_entity"]["description"] for p in glob.glob(VANILLA + "/resource_pack/entity/*.json")]
    m = [d for d in m if d["identifier"] == "minecraft:" + i]; return max(m, key=lambda d: tuple(int(x) for x in d.get("min_engine_version", "0").split(".")))
_id = {}
def geo_de(m):
    if m not in _id: _id[m] = GEO.get(m) or next(iter(cliente(m)["geometry"].values()))
    return geo(_id[m])

def faces(c):
    """(nome da face, u, v, largura, altura) em unidades de textura"""
    sx, sy, sz = [math.floor(abs(x) + 1e-6) for x in c["size"]]; uv = c.get("uv", [0, 0])
    if isinstance(uv, dict):
        for f, q in uv.items():
            if "uv" in q: w, h = q.get("uv_size", [1, 1]); u, v = q["uv"]; yield f, min(u, u + w), min(v, v + h), abs(w), abs(h)
        return
    u, v = uv
    yield from (("up", u + sz, v, sx, sz), ("down", u + sz + sx, v, sx, sz), ("east", u, v + sz, sz, sy), ("north", u + sz, v + sz, sx, sy), ("west", u + sz + sx, v + sz, sz, sy), ("south", u + 2 * sz + sx, v + sz, sx, sy))

def pele(h, w, sd, face="north", claro=1., veia=.5):
    """couro de sombra: quase preto, luz violeta na borda de cima e veias acesas"""
    n = ruido(h, w, sd, 4); fio = ruido(h, max(2, w // 2), sd + 3, 5); fio = np.asarray(Image.fromarray((fio * 255).astype("uint8")).resize((w, h)), float) / 255
    y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); k = {"up": 1.35, "down": .45}.get(face, 1.) * claro
    t = np.clip((1 - y) * .55 + (n - .5) * .9 + .18, 0, 1)[..., None] if face not in ("up", "down") else np.clip(n * 1.1, 0, 1)[..., None]
    a = (np.array((9, 6, 17.)) + (np.array((47, 33, 80.)) - np.array((9, 6, 17.))) * t) * k; a *= (.82 + fio * .36)[..., None]; al = np.full((h, w), 255.)
    if h > 5 and w > 5:
        a[0] = a[0] * .4 + np.array((92, 58, 158.)) * .6 * k; a[1:2] = a[1:2] * .75 + np.array((70, 44, 120.)) * .25 * k; a[:, 0] *= 1.25; a[-1] *= .5; a[:, -1] *= .6
        if veia:
            r = np.abs(ruido(h, w, sd + 7, 3, 2) - .5); m = ruido(h, w, sd + 11, 2, 2) > 1 - veia * .46; q = (r < .012) & m; halo = (r < .035) & m & ~q
            a[halo] = a[halo] * .5 + np.array((96, 34, 190.)) * .5; a[q] = (164, 84, 255); al[q] = LUZ + 26
    return np.dstack([np.clip(a, 0, 255), al])
def e_cabeca(m, n):
    c = CABECA.get(m)
    return (n.lower().startswith(c.lower()) if m == "wither" else n == c) if c else n.lower() == "head"
def some_osso(m, n): return bool((m not in SEMSOBRA and re.search(SOBRA, n, re.I)) or (m in ESCONDE and re.search(ESCONDE[m], n, re.I)))
def pinta(m):
    if m in PROPRIOS: return PROPRIOS[m]()
    g = geo_de(m); K = max(2, 256 // max(g["tw"], g["th"])); W, H = g["tw"] * K, g["th"] * K; T = np.zeros((H, W, 4)); sd = semente(m)
    F = []; cand = []
    for b in g["bones"]:
        if some_osso(m, b["name"]) : continue
        for c in b.get("cubes", []):
            vol = float(np.prod([abs(x) + .01 for x in c["size"]])); F.append((b["name"], c, vol))
            if e_cabeca(m, b["name"]) and m != "wither": cand.append((id(c), vol))
    topo = max([v for _, v in cand], default=0); certos = {cand[QUAL[m]][0]} if m in QUAL else {i for i, v in cand if v > topo * .96}
    for n, c, vol in sorted(F, key=lambda q: -q[2]):
        cab = e_cabeca(m, n) and (m == "wither" or id(c) in certos); fino = re.search("wing|fin|tail|leg|arm|tentac|spike|ear|horn|rod|upperBodyParts", n, re.I)
        for f, u, v, w, h in faces(c):
            x0, y0, x1, y1 = int(u * K), int(v * K), int(math.ceil((u + w) * K)), int(math.ceil((v + h) * K)); x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
            if x1 <= x0 or y1 <= y0: continue
            a = pele(y1 - y0, x1 - x0, sd + semente(f"{u},{v},{f}") % 9973, f, 1.15 if cab else 1., .35 if cab else .8 if fino else .6)
            if cab and f == "north" and m not in LADOS:
                for cx, cy, ow, oh in OLHOS.get(m, PADRAO): olho(a, cx, cy, ow, oh, 1 if cx < .5 else -1)
            if cab and m in LADOS and f in ("east", "west"):
                cx = .72 if f == "east" else .28
                if m in ("squid", "glow_squid"): cx = .5
                olho(a, cx, .4, min(2.2, .5 * w) / w, min(1.7, .34 * h) / h, 1 if f == "west" else -1)
            if n == "eyes" and f == "north": olho(a, .28, .5, .3, .6); olho(a, .72, .5, .3, .6, -1)
            elif re.search(r"_eye$", n) and f in ("north", "east", "west"): olho(a, .5, .5, .6, .6, 0)
            if m == "frog" and min(c["size"]) == 0: a[:] = 0
            if m == "ghast" and cab and f == "north": olho(a, .5, .74, .34, .1, 0)
            if m == "creeper" and cab and f == "north": a[int(a.shape[0] * .58):int(a.shape[0] * .9), int(a.shape[1] * .38):int(a.shape[1] * .62)] = (150, 70, 255, LUZ)
            if m == "blaze" and n.startswith("upper"): a[..., :3] = a[..., :3] * .5 + np.array((120, 46, 220)) * .5; a[..., 3] = LUZ + 40
            if m == "warden" and n == "body" and f == "north": olho(a, .5, .45, .3, .34, 0)
            T[y0:y1, x0:x1] = a
    return Image.fromarray(np.clip(T, 0, 255).astype("uint8")), g

# ------------------------------------------------------------ animação: cada osso ganha papel pelo nome e pela posição
def papel(m, n):
    l = n.lower()
    if some_osso(m, n): return None
    if re.search(r"leg.*tip|foot", l): return "ponta"
    if re.search(r"leg|feet", l): return "perna"
    if re.search(r"arm(?!o)", l) and "item" not in l: return "braco"
    if "wing" in l: return "pontaasa" if "tip" in l else "asa"
    if l in ("head", "head1", "head2", "head3", "neck") and not (l == "neck" and m in ("ravager",)): return "cabeca"
    if re.search(r"tentacle", l): return "tentaculo"
    if re.search(r"tail|fin$|fin_|dorsal", l): return "cauda"
    if re.search(r"ear|tendril|gill|horn|bristle|feather|hump|hat\d", l): return "orelha"
    return None
def ladoo(b, n):
    l = n.lower(); x = b.get("pivot", [0, 0, 0])[0]
    if "right" in l or re.search(r"[_a-z]r$|BR|FR", n) and "L" not in n[-2:]: return -1
    if "left" in l: return 1
    return 1 if x > 0.01 else -1 if x < -0.01 else 1
S = lambda q, f=0: f"math.sin({q}{f:+g})" if f else f"math.sin({q})"
L = "q.life_time"
POSE = {"spider": {f"leg{i}": [0, y, z] for i, (y, z) in enumerate([(45, -45), (-45, 45), (22.5, -33.3), (-22.5, 33.3), (-22.5, -33.3), (22.5, 33.3), (-45, -45), (45, 45)])}}
POSE["cave_spider"] = POSE["spider"]

def alturas(g):
    ys = [0]; 
    for b in g["bones"]:
        for c in b.get("cubes", []): ys.append(c["origin"][1] + c["size"][1])
    return max(ys)
def anima(m, g, prefixo=None, jeito="chao", classe="corpo", extra=None):
    """devolve as animações de uma sombra: vida, nasce, some, golpe_a, golpe_b, ruge"""
    P = prefixo or f"animation.{NS}.{m}"; O = {b["name"]: b for b in g["bones"]}; raizes = [n for n, b in O.items() if not b.get("parent") or b["parent"] not in O]
    alto = max(14, alturas(g)); pap = {n: papel(m, n) for n in O}; vida = {}; nasce = {}; some = {}; ga = {}; gb = {}; rg = {}; uma = len(raizes) == 1
    def soma(d, n, c, v):
        q = d.setdefault(n, {}).setdefault(c, [0, 0, 0])
        for i in range(3):
            if v[i] in (0, "0"): continue
            q[i] = v[i] if q[i] == 0 else f"{q[i]}+({v[i]})"
    MV = "math.min(q.modified_move_speed,1)"; D = "q.modified_distance_moved"; pequeno = alto < 15; passo = 62 if pequeno else 38 if alto < 45 else 24
    humano = any(k == "braco" for k in pap.values()); pernas = [n for n in O if pap[n] == "perna"]; cont = {}
    for n, b in O.items():
        p = pap[n]; s = ladoo(b, n); i = cont[p] = cont.get(p, -1) + 1; dg = int(re.sub(r"\D", "", n) or i)
        if p == "perna":
            frente = "front" in n.lower() or re.search(r"F[LR]$", n); tr = "hind" in n.lower() or "back" in n.lower() or re.search(r"B[LR]$", n); mid = "mid" in n.lower()
            if frente or tr or mid: fase = 180 * ((s < 0) ^ bool(frente) ^ False)
            elif len(pernas) >= 8: fase = (dg // 2) * 90 + (dg % 2) * 180
            elif len(pernas) == 4: fase = 0 if dg in (0, 3) else 180
            else: fase = 0 if s < 0 else 180
            if m in POSE: soma(vida, n, "rotation", POSE[m].get(n, [0, 0, 0])); soma(vida, n, "rotation", [0, f"math.cos({D}*76+{fase})*{MV}*26", f"math.abs(math.sin({D}*76+{fase}))*{MV}*{22 * (-1 if dg % 2 else 1)}"])
            else: soma(vida, n, "rotation", [f"math.cos({D}*{passo}+{fase})*{MV}*{56 if alto < 45 else 42}" + ("" if jeito == "chao" else f"+20+{S(L + '*110', dg * 50)}*9"), 0, 0])
            soma(nasce, n, "rotation", [0, 0, 0]) if 0 else None
        elif p == "braco":
            if classe == "arco": soma(vida, n, "rotation", [f"(q.has_target?-92+q.target_x_rotation:-8+math.cos({D}*38+{0 if s > 0 else 180})*{MV}*40)", f"(q.has_target?{-6 if s < 0 else 34}+q.target_y_rotation:0)", f"{S(L + '*70', dg * 90)}*3"])
            else: soma(vida, n, "rotation", [f"-14+math.cos({D}*{passo}+{0 if s > 0 else 180})*{MV}*46+{S(L + '*66', 90 if s > 0 else 0)}*5-(q.has_target?26:0)", 0, f"{-s * 7}+{S(L + '*52', dg * 70)}*{-3 * s}"])
        elif p == "cabeca":
            if not ("neck" in n.lower()) : soma(vida, n, "rotation", ["q.target_x_rotation", "q.target_y_rotation", f"{S(L + '*37', dg * 120)}*3+(math.sin({L}*211+q.property('monarca:eco')*40)>0.985?14:0)"])
        elif p == "asa":
            rapido = m in ("bee", "allay", "vex", "parrot", "bat"); f = 1500 if m == "bee" else 620 if rapido else 190; am = 38 if rapido else 30
            if m in ("vex", "allay", "bee"): soma(vida, n, "rotation", [0, f"{s}*(18+{S(L + f'*{f}')}*{am})", 0])
            elif jeito == "voa": soma(vida, n, "rotation", [0, 0, f"{-s}*({S(L + f'*{f}')}*{am})"] if m != "bat" else [0, f"{s}*{S(L + f'*{f}')}*{am}", 0])
            else: soma(vida, n, "rotation", [0, 0, f"{-s}*({MV}*18*math.abs({S(L + '*900')}))"])
        elif p == "pontaasa": soma(vida, n, "rotation", [0, 0, f"{-s}*({S(L + '*190', -60)}*26)"] if m != "bat" else [0, f"{s}*{S(L + '*620', -50)}*34", 0])
        elif p == "tentaculo": soma(vida, n, "rotation", [f"14+{S(L + '*95', dg * 47)}*16", 0, f"{S(L + '*70', dg * 61)}*6"])
        elif p == "cauda":
            peixe = jeito == "voa"; soma(vida, n, "rotation", [f"{S(L + '*80', i * 40)}*5" if m not in ("wolf",) else "28", f"{S(L + ('*420' if peixe else '*130'), -i * 45)}*{20 if peixe else 11}", 0] if re.search("tail", n, re.I) else [0, 0, f"{s}*(8+{S(L + '*300')}*12)"])
        elif p == "orelha": soma(vida, n, "rotation", [f"{S(L + '*75', dg * 53)}*4", 0, f"{s}*{S(L + '*97', dg * 31)}*5"])
        if n.startswith("spikepart"): vida.setdefault(n, {})["scale"] = [1, f"1+{S(L + '*140', dg * 30)}*0.25", 1]
        if m == "blaze" and n.startswith("upperBodyParts"):
            r, h, v = (9, -2, 180) if dg < 4 else (7, 2 + 0, 110) if dg < 8 else (5, 11, -90); h = {0: 2, 1: 10, 2: 18}[dg // 4]; a0 = (dg % 4) * 90
            soma(vida, n, "position", [f"math.cos({L}*{v}+{a0})*{r}", f"{h - 4}+{S(L + '*160', dg * 75)}*1.4", f"math.sin({L}*{v}+{a0})*{r}"])
        # nascer: o corpo sai do chão puxando o próprio peso; braços primeiro, cabeça por último
        if p == "braco": nasce[n] = {"rotation": {"0.0": [-178, 0, -s * 14], "0.5": [-168, 0, -s * 22], "1.05": [-98, 0, -s * 44], "1.5": [22, 0, -s * 30], "2.0": [0, 0, 0]}}; ga[n] = {"rotation": {"0.0": [0, 0, 0], "0.12": [-128, 0, -s * 34], "0.24": [-36, -s * 26, s * 12], "0.5": [0, 0, 0]}} if s < 0 else {"rotation": {"0.0": [0, 0, 0], "0.14": [34, 0, -s * 18], "0.5": [0, 0, 0]}}; gb[n] = {"rotation": {"0.0": [0, 0, 0], "0.16": [-168, 0, -s * 10], "0.28": [-28, 0, s * 8], "0.55": [0, 0, 0]}}; rg[n] = {"rotation": {"0.0": [0, 0, 0], "0.35": [-30, 0, s * 20], "0.6": [26, 0, -s * 78], "1.3": [18, 0, -s * 70], "1.7": [0, 0, 0]}}; some[n] = {"rotation": {"0.0": [0, 0, 0], "0.45": [-172, 0, -s * 8], "1.2": [-178, 0, 0]}}
        elif p == "cabeca": nasce[n] = {"rotation": {"0.0": [52, 0, 0], "0.9": [48, 0, 16], "1.35": [-34, 0, -10], "1.7": [6, 0, 0], "2.0": [0, 0, 0]}}; ga[n] = {"rotation": {"0.0": [0, 0, 0], "0.12": [-26, 0, 0], "0.24": [24, 0, 0], "0.5": [0, 0, 0]}}; gb[n] = {"rotation": {"0.0": [0, 0, 0], "0.14": [10, 28, 0], "0.28": [0, -28, 0], "0.55": [0, 0, 0]}}; rg[n] = {"rotation": {"0.0": [0, 0, 0], "0.35": [28, 0, 0], "0.6": [-42, 0, 0], "0.8": [-38, 0, 5], "1.0": [-42, 0, -5], "1.3": [-36, 0, 0], "1.7": [0, 0, 0]}}
        elif p in ("asa", "pontaasa"): nasce[n] = {"rotation": {"0.0": [0, 0, -s * 76], "1.0": [0, 0, -s * 70], "1.4": [0, 0, s * 34], "2.0": [0, 0, 0]}}; rg[n] = {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 0, s * 42], "1.3": [0, 0, s * 34], "1.7": [0, 0, 0]}}
        elif p == "perna" and not humano and m not in POSE and ("front" in n.lower() or dg in (0, 1) or re.search(r"F[LR]$", n)) and len(pernas) >= 4: nasce[n] = {"rotation": {"0.0": [-96, 0, 0], "0.9": [-88, 0, 0], "1.35": [-30, 0, 0], "1.8": [0, 0, 0]}}; gb[n] = {"rotation": {"0.0": [0, 0, 0], "0.18": [-62, 0, 0], "0.3": [14, 0, 0], "0.55": [0, 0, 0]}}; rg[n] = {"rotation": {"0.0": [0, 0, 0], "0.6": [-24, 0, 0], "1.3": [-20, 0, 0], "1.7": [0, 0, 0]}}
    fundo = -(alto + 6)
    for r in raizes:
        # vida: pairar, respirar e inclinar para quem está caçando
        if jeito == "voa": soma(vida, r, "position", [0, f"{S(L + '*95', 0)}*2.2", 0])
        elif m in ("slime", "magma_cube", "sulfur_cube"): vida.setdefault(r, {})["scale"] = [f"1+{S(L + '*190')}*0.05", f"1-{S(L + '*190')}*0.07-(q.is_on_ground?0:-0.18)", f"1+{S(L + '*190')}*0.05"]
        else: soma(vida, r, "position", [0, f"math.abs(math.cos({D}*{passo}))*{MV}*{1.6 if not pequeno else .9}", 0])
        if uma and jeito == "voa": soma(vida, r, "rotation", [f"{MV}*14", 0, f"{S(L + '*61')}*3"])
        nasce[r] = {**nasce.get(r, {}), "position": {"0.0": [0, fundo, 0], "0.45": [0, fundo * .86, 0], "0.7": [0, fundo * .8, 0], "1.35": [0, 1.6, 0], "1.6": [0, -.7, 0], "1.85": [0, 0, 0]}}
        some[r] = {"position": {"0.0": [0, 0, 0], "0.25": [0, 2.2, 0], "1.2": [0, fundo, 0]}, "scale": {"0.0": [1, 1, 1], "0.25": [1.06, .94, 1.06], "1.2": [.62, 1.25, .62]}}
        rg[r] = {**rg.get(r, {}), "scale": {"0.0": [1, 1, 1], "0.35": [1.06, .9, 1.06], "0.6": [1.1, 1.14, 1.1], "1.3": [1.07, 1.1, 1.07], "1.7": [1, 1, 1]}}
        ga[r] = {**ga.get(r, {}), "position": {"0.0": [0, 0, 0], "0.12": [0, 1, 3], "0.24": [0, .5, -7], "0.5": [0, 0, 0]}}
        gb[r] = {**gb.get(r, {}), "position": {"0.0": [0, 0, 0], "0.16": [0, 4, 2], "0.28": [0, -1, -6], "0.55": [0, 0, 0]}}
        if uma:
            nasce[r]["rotation"] = {"0.0": [0, 210, 0], "0.7": [0, 168, 0], "1.35": [-7, -12, 0], "1.7": [3, 4, 0], "2.0": [0, 0, 0]}; some[r]["rotation"] = {"0.0": [0, 0, 0], "0.3": [0, -14, 0], "1.2": [0, 250, 0]}
            if not humano: ga[r]["rotation"] = {"0.0": [0, 0, 0], "0.12": [-16, 0, 0], "0.24": [15, 0, 0], "0.5": [0, 0, 0]}
            else: ga[r]["rotation"] = {"0.0": [0, 0, 0], "0.12": [-5, 20, 0], "0.24": [9, -22, 0], "0.5": [0, 0, 0]}
            gb[r]["rotation"] = {"0.0": [0, 0, 0], "0.16": [-20, 0, 0], "0.28": [20, 0, 0], "0.55": [0, 0, 0]}
    if extra: extra(vida, nasce, some, ga, gb, rg, soma)
    zera = lambda o: {k: v for k, v in o.items() if v}
    aura = {"0.0": {"effect": "aura"}}
    return {P + ".vida": {"loop": True, "bones": zera(vida)}, P + ".nasce": {"loop": "hold_on_last_frame", "animation_length": 2.0, "bones": zera(nasce)}, P + ".some": {"loop": "hold_on_last_frame", "animation_length": 1.2, "bones": zera(some)},
            P + ".golpe_a": {"animation_length": .5, "bones": zera(ga)}, P + ".golpe_b": {"animation_length": .55, "bones": zera(gb)}, P + ".ruge": {"animation_length": 1.7, "bones": zera(rg)}}
