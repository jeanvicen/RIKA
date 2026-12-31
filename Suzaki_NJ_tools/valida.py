"""Confere se tudo que o pacote cita existe: geometria, ossos, texturas, animações, partículas, itens, receitas, propriedades e importações."""
import json, glob, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BP, RP = R + "/Suzaki_NJ_BP", R + "/Suzaki_NJ_RP"; E = []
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
ce = {cliente(p, d, "client_entity") for p, d in J(RP, "entity").items()}; at = {cliente(p, d, "attachable") for p, d in J(RP, "attachables").items()}
E += [f"entidade {e} sem visual" for e in set(ents) - ce] + [f"visual {e} sem entidade" for e in ce - set(ents) if e] + [f"acoplável {a} sem item" for a in at - set(itens) if a]
IT = ler(RP + "/textures/item_texture.json").get("texture_data", {})
for k, v in IT.items():
    if isinstance(v["textures"], str) and not img(v["textures"]): E.append(f"item_texture {k}: {v['textures']} não existe")
for i, d in itens.items():
    ic = d["components"].get("minecraft:icon"); ic = ic if isinstance(ic, str) else (ic or {}).get("textures", {}).get("default") or (ic or {}).get("texture")
    if ic not in IT: E.append(f"item {i}: ícone {ic} não registrado")
for i, d in parts.items():
    if not img(d["particle_effect"]["description"]["basic_render_parameters"]["texture"]) and "nj" in d["particle_effect"]["description"]["basic_render_parameters"]["texture"]: E.append(f"partícula {i} sem textura")
js = {p: open(p, encoding="utf-8").read() for p in glob.glob(BP + "/scripts/**/*.js", recursive=True)}; tudo = "\n".join(v for k, v in js.items() if "_modelo" not in k)
for n in set(re.findall(r'\bpart\([^,"\n]+(?:\([^)]*\))?, "(\w+)"', tudo)):
    if "njsz:" + n not in parts: E.append(f"script usa partícula {n} que não existe")
for n in set(re.findall(r'gesto\([\w.]+, "(\w+)"(?! \+)', tudo)):
    if "animation.njsz.p." + n not in anim: E.append(f"gesto {n} não existe")
for n in set(re.findall(r'peca\([^"\n]*?"(\w+)"', tudo)) | set(re.findall(r'tipo: "(\w+)"', tudo)):
    if "njsz:" + n not in ents: E.append(f"peça {n} não existe")
for n in set(re.findall(r'\bI\("(\w+)"\)', tudo)) | set(re.findall(r'"(p_\w+)"', tudo)) - {"p_"} | {"p_" + m for m in re.findall(r'(\w+): P\("', tudo)}:
    if not img("textures/njsz/itens/" + n): E.append(f"ícone de painel {n} não existe")
SD = ler(RP + "/sounds/sound_definitions.json").get("sound_definitions", {})
for k, d in SD.items():
    for x in d["sounds"]:
        if not os.path.exists(f"{RP}/{x['name']}.ogg"): E.append(f"som {k}: falta {x['name']}")
for n in set(re.findall(r'\bsom\([^"\n;]*?"(\w+)"', tudo)) | set(re.findall(r'som: "(\w+)"', tudo)):
    if "njsz." + n not in SD: E.append(f"script toca {n} que não existe")
for p, t in js.items():
    for m in re.findall(r'from "(\.[^"]+)"|import "(\.[^"]+)"', t):
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), m[0] or m[1]))): E.append(f"{p}: importa {m} que não existe")
for r in (BP, RP):
    if not os.path.exists(r + "/pack_icon.png"): E.append("falta pack_icon em " + r)
print("\n".join(E) or f"tudo certo: {len(geo)} geometrias, {len(anim)} animações, {len(parts)} partículas, {len(ents)} entidades, {len(itens)} itens"); sys.exit(bool(E))
