"""Confere se tudo que o pacote cita existe: geometria, ossos, texturas, animações, partículas, itens, receitas, propriedades e importações."""
import json, glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else ".";   # python3 valida.py [pasta com BP e RP]
BP, RP = R + "/Hashiras_NJ_BP", R + "/Hashiras_NJ_RP"; E = []
def ler(p):
    try: return json.loads(re.sub(r"^\s*//.*$", "", open(p, encoding="utf-8-sig").read(), flags=re.M))
    except Exception as x: E.append(f"JSON ruim {p}: {x}"); return {}
J = lambda raiz, sub: {p: ler(p) for p in glob.glob(f"{raiz}/{sub}/**/*.json", recursive=True)}
img = lambda t: any(os.path.exists(f"{RP}/{t}.{x}") for x in ("png", "tga")) or t.startswith("textures/misc/enchanted")
geo, anim, ctrl, rc = {}, {}, set(), set()
for p, d in J(RP, "models").items():
    for g in d.get("minecraft:geometry", []):
        i = g["description"]["identifier"]; b = {x["name"]: x for x in g.get("bones", [])}
        if i in geo: E.append(f"geometria repetida {i}")
        geo[i] = set(b)
        for n, x in b.items():
            if x.get("parent") and x["parent"] not in b: E.append(f"{i}: osso {n} com pai inexistente {x['parent']}")
        if len(b) != len(g.get("bones", [])): E.append(f"{i}: osso repetido")
for d in J(RP, "animations").values():
    for k, a in d.get("animations", {}).items(): anim[k] = set(a.get("bones", {}))
for d in J(RP, "animation_controllers").values(): ctrl |= set(d.get("animation_controllers", {}))
for d in J(RP, "render_controllers").values(): rc |= set(d.get("render_controllers", {}))
parts = {d["particle_effect"]["description"]["identifier"]: d for d in J(RP, "particles").values() if d}
itens = {d["minecraft:item"]["description"]["identifier"]: d["minecraft:item"] for d in J(BP, "items").values() if d}; ents = {d["minecraft:entity"]["description"]["identifier"]: d["minecraft:entity"] for d in J(BP, "entities").values() if d}
JOG = {"root", "waist", "body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg"}
def cliente(p, d, tipo):
    q = d.get(f"minecraft:{tipo}", {}).get("description", {}); i = q.get("identifier"); oss = set()
    for g in q.get("geometry", {}).values():
        if g not in geo: E.append(f"{i}: geometria {g} não existe")
        else: oss |= geo[g]
    for t in q.get("textures", {}).values():
        if not img(t): E.append(f"{i}: textura {t} não existe")
    A = q.get("animations", {})
    for k, a in A.items():
        if a not in anim and a not in ctrl: E.append(f"{i}: animação {a} não existe")
        elif a in anim and anim[a] - oss: E.append(f"{i}: {a} mexe em osso que não existe: {sorted(anim[a] - oss)[:5]}")
    for s in q.get("scripts", {}).get("animate", []):
        k = s if isinstance(s, str) else list(s)[0]
        if k not in A: E.append(f"{i}: animate cita {k} sem declarar")
    for r in q.get("render_controllers", []):
        r = r if isinstance(r, str) else list(r)[0]
        if r not in rc and r != "controller.render.armor": E.append(f"{i}: render controller {r} não existe")
    return i
SOBRA = ("trono_",)   # entidades antigas que nenhum script usa
ce = {cliente(p, d, "client_entity") for p, d in J(RP, "entity").items() if not any(s in p for s in SOBRA)}; at = {cliente(p, d, "attachable") for p, d in J(RP, "attachables").items()}
E += [f"entidade {e} sem visual" for e in set(ents) - ce if e != "minecraft:player" and not any(s in e for s in SOBRA)] + [f"visual {e} sem entidade" for e in ce - set(ents) if e] + [f"acoplável {a} sem item" for a in at - set(itens) if a]
IT = ler(RP + "/textures/item_texture.json").get("texture_data", {})
for k, v in IT.items():
    if isinstance(v["textures"], str) and not img(v["textures"]): E.append(f"item_texture {k}: {v['textures']} não existe")
for i, d in itens.items():
    ic = d["components"].get("minecraft:icon"); ic = ic if isinstance(ic, str) else (ic or {}).get("textures", {}).get("default") or (ic or {}).get("texture")
    if ic not in IT: E.append(f"item {i}: ícone {ic} não registrado")
for i, d in parts.items():
    if not img(d["particle_effect"]["description"]["basic_render_parameters"]["texture"]) and "nj" in d["particle_effect"]["description"]["basic_render_parameters"]["texture"]: E.append(f"partícula {i} sem textura")
js = {p: open(p, encoding="utf-8").read() for p in glob.glob(BP + "/scripts/**/*.js", recursive=True)}; tudo = "\n".join(js.values())
CONST = lambda a, n: json.loads(re.search(r"export const %s = (.*?);\n" % n, open(f"{BP}/scripts/{a}.js", encoding="utf-8").read() + "\n")[1])
GE, VI, LI, GO = CONST("dados", "GESTOS"), CONST("dados", "VISUAIS"), CONST("dados_classes", "LINHAGENS"), CONST("dados_classes", "GOLPES")
for n in set(re.findall(r'\bfx\([^,"\n]+(?:\([^)]*\))?, "(\w+)"', tudo)) | {a + t for a in ("fagulha_", "sopro_", "clarao_") for t in ("anjo", "veu", "carmesim")} | {a + t for a in ("esfera", "muralha", "subida", "rio") for t in ("_anjo", "_veu", "_carmesim")}:
    if "njkatana:" + n not in parts: E.append(f"script usa partícula {n} que não existe")
for n in set(re.findall(r'\bacao\([\w.]+, "(\w+)"', tudo)) | set(GE) | set(GO):
    if "animation.njkatana.j." + n not in anim: E.append(f"gesto {n} sem animação")
    if n not in GE: E.append(f"gesto {n} fora de GESTOS")
for n in set(re.findall(r'\blaco\([\w.]+, "(\w+)"', tudo)):
    for m in (n, n + "_sai"):
        if "animation.njkatana.j." + m not in anim: E.append(f"laço {m} não existe")
for n in VI:
    if "njkatana:" + n not in ents: E.append(f"visual {n} sem entidade")
for n in set(re.findall(r'\bvisual\([^"\n]{1,60}, "(\w+)"', tudo)):
    if n not in VI: E.append(f"visual {n} fora de VISUAIS")
for k, L in LI.items():
    for x in L["poderes"]:
        if x["gesto"] not in GE: E.append(f"{x['id']}: gesto {x['gesto']}")
        for _, _, o in x["passos"]:
            for c in ("m", "v"):
                if c in o and o[c] not in VI: E.append(f"{x['id']}: visual {o[c]}")
    for c in [x["icone"] for x in L["poderes"]] + [x["icone"] for x in L["cats"]]:
        if not img("textures/njkatana/icones/" + c): E.append(f"ícone {c}")
for n in set(re.findall(r'\bitem\("([a-z_0-9]+)"', tudo)):
    if "njkatana:" + n not in itens: E.append(f"script usa item {n}")
for p, t in js.items():
    for lst, mod in re.findall(r'import \{([^}]*)\} from "\./([^"]+)"', t):
        q = js.get(f"{BP}/scripts/{mod}", ""); ex = set(re.findall(r"export (?:async )?(?:const|function|let|class) (\w+)", q)) | {w for l in re.findall(r"export const (.*)", q) for w in re.findall(r"(?:^|, )(\w+) = ", l)} | {w.split(" as ")[-1].strip() for l in re.findall(r"export \{([^}]*)\}", q) for w in l.split(",")}
        for w in lst.split(","):
            if w.strip() and w.split(" as ")[0].strip() not in ex: E.append(f"{os.path.basename(p)}: {mod} não exporta {w.strip()}")
    for m in re.findall(r'from "(\.[^"]+)"|import "(\.[^"]+)"', t):
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), m[0] or m[1]))): E.append(f"{p}: importa {m} que não existe")
for r in (BP, RP):
    if not os.path.exists(r + "/pack_icon.png"): E.append("falta pack_icon em " + r)
PARCIAL = re.compile(r"animation\.njkatana\.(some\w*|oni_corte|gente|saca\d|mao1|flor\w*|katana_flor|pose\.\w+|forma\.\w+) mexe")   # animação de esconder serve para vários modelos
VANILLA = re.compile(r"textura textures/(?!njkatana)|geometria geometry\.(?!njkatana)|animação (animation|controller\.animation)\.(?!njkatana)|render controller controller\.render\.(?!njkatana)")   # o jogo já traz
E = [x for x in E if not VANILLA.search(x) and not PARCIAL.search(x) and not re.search(r"(partícula|visual|item) \w+_( |$)", x)]
print("\n".join(E) or f"tudo certo: {len(geo)} geometrias, {len(anim)} animações, {len(parts)} partículas, {len(ents)} entidades, {len(itens)} itens"); sys.exit(bool(E))
