"""Confere se tudo que o pacote cita existe. Uso: python3 valida.py [pasta com BP e RP]   (VANILLA = bedrock-samples, para conferir ossos do jogo)"""
import glob, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BP, RP = R + "/Monarca_NJ_BP", R + "/Monarca_NJ_RP"; E = []; V = os.environ.get("VANILLA")
def ler(p):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception as x: E.append(f"JSON ruim {p}: {x}"); return {}
J = lambda r, s: {p: ler(p) for p in glob.glob(f"{r}/{s}/**/*.json", recursive=True)}
img = lambda t: os.path.exists(f"{RP}/{t}.png") or t.startswith("textures/misc/")
geo, anim, ctrl, rc, usadas = {}, {}, {}, set(), set(); velha = []
for d in J(RP, "models").values():
    for g in d["minecraft:geometry"]:
        i = g["description"]["identifier"]; b = {x["name"]: x for x in g["bones"]}; geo[i] = set(b)
        if len(b) != len(g["bones"]): E.append(f"{i}: osso repetido")
        for n, x in b.items():
            if x.get("parent") and x["parent"] not in b: E.append(f"{i}: {n} com pai inexistente")
            m = x.get("poly_mesh")
            if m and max(v[0] for p in m["polys"] for v in p) >= len(m["positions"]): E.append(f"{i}: malha quebrada em {n}")
if V:
    for p in glob.glob(V + "/resource_pack/models/**/*.json", recursive=True):
        try: d = json.loads(re.sub(r"^\s*//.*$", "", open(p, encoding="utf-8-sig").read(), flags=re.M))
        except Exception: continue
        for g in d.get("minecraft:geometry", []): geo.setdefault(g["description"]["identifier"], {b["name"] for b in g.get("bones", [])})
        for k, g in d.items():
            if k.startswith("geometry."): velha.append((k, {b["name"] for b in g.get("bones", [])}))
    for _ in range(3):      # geometria antiga pode herdar ossos de outra ("filha:mãe")
        for k, b in velha: a, *m = k.split(":"); geo[a] = geo.get(a, set()) | b | (geo.get(m[0], set()) if m else set())
for d in J(RP, "animations").values():
    for k, a in d["animations"].items(): anim[k] = set(a.get("bones", {}))
for d in J(RP, "animation_controllers").values(): ctrl.update(d["animation_controllers"])
for d in J(RP, "render_controllers").values(): rc |= set(d["render_controllers"])
part = {d["particle_effect"]["description"]["identifier"]: d for d in J(RP, "particles").values()}
ents = {d["minecraft:entity"]["description"]["identifier"]: d["minecraft:entity"] for d in J(BP, "entities").values()}; itens = {d["minecraft:item"]["description"]["identifier"]: d["minecraft:item"] for d in J(BP, "items").values()}
def cliente(d, tipo):
    q = d["minecraft:" + tipo]["description"]; i = q["identifier"]; oss = None
    for g in q["geometry"].values():
        if g in geo: oss = geo[g]
        elif V or "monarca" in g: E.append(f"{i}: geometria {g} não existe")
    for t in q["textures"].values():
        if not img(t): E.append(f"{i}: textura {t} não existe")
        usadas.add(t)
    for k, a in q["animations"].items():
        if a not in anim and a not in ctrl: E.append(f"{i}: animação {a} não existe")
        elif a in anim and oss is not None and anim[a] - oss: E.append(f"{i}: {a} mexe em osso inexistente {sorted(anim[a] - oss)[:4]}")
        for s in ctrl.get(a, {}).get("states", {}).values():
            E.extend(f"{i}: {a} pede {x}" for x in s.get("animations", []) if (x if isinstance(x, str) else list(x)[0]) not in q["animations"]); E.extend(f"{i}: {a} pede efeito {x['effect']}" for x in s.get("particle_effects", []) if x["effect"] not in q.get("particle_effects", {}))
    E.extend(f"{i}: animate cita {s}" for s in q["scripts"]["animate"] if (s if isinstance(s, str) else list(s)[0]) not in q["animations"]); E.extend(f"{i}: partícula {x}" for x in q.get("particle_effects", {}).values() if x not in part); E.extend(f"{i}: desenho {r}" for r in q["render_controllers"] if r not in rc); return i
ce = {cliente(d, "client_entity") for d in J(RP, "entity").values()}; at = {cliente(d, "attachable") for d in J(RP, "attachables").values()}
E += [f"entidade sem par: {x}" for x in set(ents) ^ ce] + [f"acoplável sem item: {x}" for x in at - set(itens)]
IT = ler(RP + "/textures/item_texture.json")["texture_data"]; E += [f"ícone {k}" for k, v in IT.items() if not img(v["textures"])] + [f"item {i} sem ícone" for i, d in itens.items() if d["components"]["minecraft:icon"] not in IT]; usadas |= {v["textures"] for v in IT.values()}
for i, d in part.items():
    t = d["particle_effect"]["description"]["basic_render_parameters"]["texture"]; usadas.add(t); E += [] if img(t) else [f"partícula {i} sem textura"]
for i, e in ents.items():
    g = e.get("component_groups", {})
    for n, ev in e.get("events", {}).items(): E += [f"{i}: {n} cita grupo {x}" for a in ("add", "remove") for x in ev.get(a, {}).get("component_groups", []) if x not in g]
    q = e["components"].get("minecraft:equipment"); E += [f"{i}: tabela {q['table']}"] if q and not os.path.exists(f"{BP}/{q['table']}") else []; s = e["components"].get("minecraft:shooter"); E += [f"{i}: tiro {s['def']}"] if s and s["def"].startswith("monarca:") and s["def"] not in ents else []
js = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob(BP + "/scripts/*.js")}; T = "\n".join(js.values())
E += [f"script: partícula {n}" for n in set(re.findall(r'\bpart\([^"`]*?"(\w+)"', T)) if "monarca:" + n not in part] + [f"script: peça {n}" for n in set(re.findall(r'"(fx_\w+)"', T)) if "monarca:" + n not in ents] + [f"script: gesto {n}" for n in set(re.findall(r'gesto\([^"]*?"(\w+)"', T)) if "animation.monarca.dono." + n not in anim]
SD = ler(RP + "/sounds/sound_definitions.json")["sound_definitions"]; E += [f"script: som {n}" for n in set(re.findall(r'\bsom(?:De)?\([^"]*?"(\w+)"', T)) if "monarca." + n not in SD] + [f"som {k} sem arquivo" for k, v in SD.items() if not os.path.exists(f"{RP}/{v['sounds'][0]['name']}.ogg")]
E += [f"script: ícone {n}" for n in set(re.findall(r'\bI\("(\w+)"\)', T)) | set(re.findall(r'monarca/menu/(\w+)"', T)) if not img("textures/monarca/menu/" + n)]
D = set(re.findall(r'^  (\w+): \[', js["dados.js"], re.M)); E += [f"dados: {m} sem entidade" for m in D if "monarca:" + m not in ents] + [f"{m} sem rosto" for m in D if not img("textures/monarca/rosto/" + m)] + [f"{m}: animação {a}" for m in D for a in ("vida", "nasce", "some", "golpe_a", "golpe_b", "ruge") if f"animation.monarca.{m}.{a}" not in anim]
for n, t in js.items():
    for nomes, de in re.findall(r'import \{([^}]*)\} from "\./(\w+\.js)"', t):
        for x in nomes.split(","):
            if de not in js or not re.search(rf'export (?:async )?(?:const|function|let)[^;\n]*\b{x.strip()}\b', js[de]): E.append(f"{n}: importa {x.strip()} de {de}")
E += [f"textura sobrando {os.path.relpath(p, RP)}" for p in glob.glob(RP + "/textures/monarca/**/*.png", recursive=True) if "/menu/" not in p and "/rosto/" not in p and os.path.relpath(p, RP)[:-4] not in usadas]
m, r = ler(BP + "/manifest.json"), ler(RP + "/manifest.json"); ids = [x["uuid"] for y in (m, r) for x in [y["header"], *y["modules"]]]; E += ["uuid repetido"] if len(set(ids)) < len(ids) else []; E += ["BP não aponta para o RP"] if m["dependencies"][0]["uuid"] != r["header"]["uuid"] else []
E += ["player.json no pacote!"] if glob.glob(R + "/Monarca_NJ_*/**/player*.json", recursive=True) else []; E += ["pack_icon faltando"] if not all(os.path.exists(x + "/pack_icon.png") for x in (BP, RP)) else []
print("\n".join(E) or "tudo certo"); print(f"{len(ents)} entidades, {len(anim)} animações, {len(part)} partículas, {len(SD)} sons, {len(geo)} geometrias"); sys.exit(bool(E))
