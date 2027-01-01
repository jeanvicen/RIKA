"""Confere se tudo que o pacote cita existe e se ninguém ficou sobrando. Uso: python3 valida.py [pasta com BP e RP]"""
import json, glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BP, RP, N = R + "/Motosserra_NJ_BP", R + "/Motosserra_NJ_RP", "njserra"; E = []
def ler(p):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception as x: E.append(f"JSON ruim {p}: {x}"); return {}
J = lambda raiz, sub: {p: ler(p) for p in glob.glob(f"{raiz}/{sub}/**/*.json", recursive=True)}
img = lambda t: os.path.exists(f"{RP}/{t}.png") or t.startswith("textures/misc/enchanted"); geo, anim, ctrl, rc = {}, {}, {}, {}
for p, d in J(RP, "models").items():
    for g in d["minecraft:geometry"]:
        i = g["description"]["identifier"]; b = [x["name"] for x in g["bones"]]; geo[i] = set(b); L, A = g["description"]["texture_width"], g["description"]["texture_height"]
        if len(b) != len(set(b)): E.append(f"{i}: osso repetido")
        for x in g["bones"]:
            if x.get("parent") and x["parent"] not in b: E.append(f"{i}: {x['name']} com pai inexistente")
            for c in x.get("cubes", []):
                for f in (c["uv"].values() if isinstance(c.get("uv"), dict) else []):
                    u, v = f["uv"]; w, h = f["uv_size"]
                    if min(u, u + w) < -.01 or max(u, u + w) > L + .01 or min(v, v + h) < -.01 or max(v, v + h) > A + .01: E.append(f"{i}: UV fora da textura em {x['name']}"); break
for d in J(RP, "animations").values(): anim.update({k: set(a.get("bones", {})) for k, a in d["animations"].items()})
for d in J(RP, "animation_controllers").values(): ctrl.update(d["animation_controllers"])
for d in J(RP, "render_controllers").values(): rc.update(d["render_controllers"])
parts = {d["particle_effect"]["description"]["identifier"]: d["particle_effect"] for d in J(RP, "particles").values()}; itens = {d["minecraft:item"]["description"]["identifier"]: d["minecraft:item"] for d in J(BP, "items").values()}; ents = {d["minecraft:entity"]["description"]["identifier"]: d["minecraft:entity"] for d in J(BP, "entities").values()}
JOG = {"root", "waist", "body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg"}; usadas = set()
def cliente(d, tipo):
    q = d[f"minecraft:{tipo}"]["description"]; i = q["identifier"]; oss = set()
    for g in q["geometry"].values(): E.append(f"{i}: geometria {g} não existe") if g not in geo else oss.update(geo[g])
    E.extend(f"{i}: textura {t} não existe" for t in q["textures"].values() if not img(t)); A = q.get("animations", {})
    for k, a in A.items():
        usadas.add(a)
        if a not in anim and a not in ctrl: E.append(f"{i}: animação {a} não existe")
        elif a in anim and anim[a] - oss and not a.endswith(("cena",)): E.append(f"{i}: {a} mexe em osso que não existe {sorted(anim[a] - oss)[:5]}")
        if a in ctrl:
            for s in ctrl[a]["states"].values(): E.extend(f"{a}: {x} não declarada em {i}" for x in s.get("animations", []) if x not in A)
    E.extend(f"{i}: animate cita {s}" for s in q["scripts"].get("animate", []) if (s if isinstance(s, str) else list(s)[0]) not in A); E.extend(f"{i}: controle de render {r}" for r in q["render_controllers"] if r not in rc); return i
ce = {cliente(d, "client_entity") for d in J(RP, "entity").values()}; at = {cliente(d, "attachable") for d in J(RP, "attachables").values()}
E += [f"entidade sem par: {e}" for e in set(ents) ^ ce] + [f"acoplável sem item: {a}" for a in at - set(itens)]
IT = ler(RP + "/textures/item_texture.json")["texture_data"]; E += [f"ícone {k} sem imagem" for k, v in IT.items() if not img(v["textures"])] + [f"item {i} sem ícone" for i, d in itens.items() if d["components"]["minecraft:icon"] not in IT] + [f"partícula {i} sem textura" for i, d in parts.items() if not img(d["description"]["basic_render_parameters"]["texture"])]
SD = ler(RP + "/sounds/sound_definitions.json")["sound_definitions"]; E += [f"som {k}: falta {s['name']}" for k, v in SD.items() for s in v["sounds"] if not os.path.exists(f"{RP}/{s['name']}.ogg")]
JS = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob(BP + "/scripts/*.js")}; T = "\n".join(JS.values())
pede = lambda rx: set(re.findall(rx, T)); existe = lambda tipo, nomes, tem: E.extend(f"script usa {tipo} {n} que não existe" for n in nomes if n not in tem)
existe("som", pede(r'som\([^;]*?, "(\w+)"') | {"tesoura_voz", "estaca_voz"}, {k[len(N) + 1:] for k in SD}); existe("partícula", pede(r'\bP\((?:D|dim|[\w.]+\.dimension), "(\w+)"'), {k[len(N) + 1:] for k in parts}); existe("visual", pede(r'visual\([^"]*?"(\w+)"'), {k[len(N) + 1:] for k in ents})
golpes = set(re.findall(r'^  (\w+): \{ nome:', JS["golpes.js"], re.M)); existe("animação", pede(r'anima\(p, "(\w+)"') | golpes | {f"combo{i}" for i in range(1, 5)} | set("parado anda corre patina andac pula plana pousa nada gancho".split()), {k.split(".")[-1] for k in anim})
icones = {os.path.basename(x)[:-4] for x in glob.glob(f"{RP}/textures/{N}/itens/*.png")}; existe("ícone", {"g_" + g for g in golpes} | {"p_" + g for g in re.findall(r'^  (\w+): \{ nome:', JS["pactos.js"], re.M)} | {"b_ronco", "b_tesoura", "b_estaca", "f1", "f2", "f3", "f4", "motor", "orbe"}, icones)
ex = {k: set(re.findall(r"export (?:const|let|function|async function) (\w+)", v)) | {n for l in re.findall(r"^export const (.+)$", v, re.M) for n in re.findall(r", (\w+) = ", l)} for k, v in JS.items()}
for k, v in JS.items():
    for nomes, arq in re.findall(r'import \{([^}]+)\} from "\./([\w.]+)"', v): E.extend(f"{k}: {n.strip()} não sai de {arq}" for n in nomes.split(",") if n.strip().split(" as ")[0] not in ex[arq])
for raiz in (BP, RP):
    m = ler(raiz + "/manifest.json"); E += ["versão mínima"] if m["header"]["min_engine_version"] != [1, 26, 51] else []; E += ["tem -beta"] if "beta" in json.dumps(m) else []
E += ["player.json no pacote"] if glob.glob(R + "/Motosserra_NJ_*/**/player*.json", recursive=True) else []
print("\n".join(E) or f"tudo certo: {len(geo)} modelos, {len(anim)} animações, {len(parts)} partículas, {len(SD)} sons, {len(itens)} itens, {len(ents)} entidades"); sys.exit(bool(E))
