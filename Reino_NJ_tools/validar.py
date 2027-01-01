"""Validação estática: schemas oficiais (bedrock-samples) + todas as referências cruzadas. Uso: python3 validar.py <pasta bedrock-samples>"""
import json, os, re, sys, glob
from urllib.parse import unquote
from PIL import Image
import jsonschema
from referencing import Registry, Resource
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BP, RP = R + "/Reino_NJ_BP", R + "/Reino_NJ_RP"; AM = sys.argv[1]; SC = AM + "/metadata/json_schemas"; E = []; J = lambda f: json.load(open(f, encoding="utf-8")); er = lambda *a: E.append(" ".join(map(str, a)))
for f in glob.glob(BP + "/**/*.json", recursive=True) + glob.glob(RP + "/**/*.json", recursive=True): J(f)
ex = lambda p: os.path.exists(f"{RP}/{p}.png") or os.path.exists(f"{RP}/{p}.ogg")
def esquema(arq, dado, nome):
    def acha(uri): return Resource.from_contents({**J(SC + unquote(uri.replace("http://x", ""))), "$id": uri}, default_specification=__import__("referencing.jsonschema", fromlist=["x"]).DRAFT7)
    v = jsonschema.Draft7Validator({"$ref": "http://x/" + arq}, registry=Registry(retrieve=acha))
    for e in list(v.iter_errors(dado))[:4]: er("SCHEMA", nome, "/".join(map(str, e.absolute_path)), e.message[:170])
def procura(pasta, chave):
    return [os.path.relpath(f, SC) for f in glob.glob(f"{SC}/{pasta}/*.json") if chave in os.path.basename(f)]
comp = {x: J(f"{SC}/server/entity/1.26.30/Entity component definitions.json").get("properties", {}) for x in [0]}[0]; compi = J(f"{SC}/server/item/1.26.50/Item Components.json")["properties"]
for f in glob.glob(BP + "/entities/*.json"):
    e = J(f)["minecraft:entity"]; tudo = [e["components"]] + list(e.get("component_groups", {}).values())
    for c in tudo:
        for k, v in c.items():
            if k not in comp: er("componente desconhecido", k, f)
            arq = f"{SC}/server/entity/1.26.30/{k.replace(':', '_')}.json"
            if os.path.exists(arq): esquema(os.path.relpath(arq, SC), v, k)
for f in glob.glob(BP + "/items/*.json"):
    for k, v in J(f)["minecraft:item"]["components"].items():
        if k not in compi: er("componente de item", k, f)
        else: esquema(os.path.normpath("server/item/1.26.50/" + unquote(compi[k]["$ref"])), v, os.path.basename(f) + k)
m1, m2 = J(BP + "/manifest.json"), J(RP + "/manifest.json"); us = [m["header"]["uuid"] for m in (m1, m2)] + [x["uuid"] for m in (m1, m2) for x in m["modules"]]
if len(set(us)) != 5 or not all(re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", u) for u in us): er("uuid", us)
if m1["dependencies"][0]["uuid"] != m2["header"]["uuid"]: er("BP não aponta pro RP")
outros = "".join(open(f, encoding="utf-8", errors="ignore").read() for f in glob.glob(R + "/*/manifest.json") if "Reino_NJ" not in f)
[er("uuid repetido em outro mod", u) for u in us if u in outros]
# geometria: pais existem, nomes únicos, UV dentro da textura
G = {}
for f in glob.glob(RP + "/models/**/*.json", recursive=True):
    for g in J(f)["minecraft:geometry"]:
        d = g["description"]; ns = [b["name"] for b in g["bones"]]; G[d["identifier"]] = set(ns)
        if len(ns) != len(set(ns)): er("osso repetido", f)
        [er("pai", b["parent"], f) for b in g["bones"] if b.get("parent") and b["parent"] not in ns]
        for b in g["bones"]:
            for c in b.get("cubes", []):
                if isinstance(c.get("uv"), dict):
                    for u in c["uv"].values():
                        for i, lim in ((0, d["texture_width"]), (1, d["texture_height"])):
                            a, z = u["uv"][i], u["uv"][i] + u["uv_size"][i]
                            if min(a, z) < -.01 or max(a, z) > lim + .01: er("uv fora", f, b["name"], u); break
A = {k: v for f in glob.glob(RP + "/animations/*.json") for k, v in J(f)["animations"].items()}; C = {k: v for f in glob.glob(RP + "/render_controllers/*.json") for k, v in J(f)["render_controllers"].items()}; props = {J(f)["minecraft:entity"]["description"]["identifier"]: set(J(f)["minecraft:entity"]["description"].get("properties", {})) for f in glob.glob(BP + "/entities/*.json")}
Q = J(AM + "/metadata/molang_modules/mojang-molang-queries.json"); Q = {x["name"].replace("query.", "") for x in (Q.get("queries") or Q.get("data_items") or Q.get("molang_queries") or [])} if isinstance(Q, dict) else {x["name"] for x in Q}
def molang(t, onde):
    for s in ([t] if isinstance(t, str) else re.findall(r'"((?:[^"\\]|\\.)*)"', json.dumps(t))):
        if not re.search(r"math\.|q\.|v\.|query\.|variable\.", s): continue
        if s.count("(") != s.count(")") or "--" in s or "+-" in s and False: er("molang", onde, s[:120])
        for q in re.findall(r"\b(?:q|query)\.(\w+)", s):
            if Q and q not in Q: er("query desconhecida", q, onde)
for f in glob.glob(RP + "/entity/*.json") + glob.glob(RP + "/attachables/*.json"):
    j = J(f); d = (j.get("minecraft:client_entity") or j["minecraft:attachable"])["description"]; ide = d["identifier"]; molang(d, f)
    [er("textura", t, f) for t in d["textures"].values() if not ex(t) and not os.path.exists(f"{AM}/resource_pack/{t}.png") and "enchanted" not in t]; [er("geo", g, f) for g in d["geometry"].values() if g not in G]
    for k, a in d.get("animations", {}).items():
        if a not in A: er("anim", a, f); continue
        ossos = set().union(*[G[g] for g in d["geometry"].values() if g in G]); [er("osso da animação não existe", b, a) for b in A[a].get("bones", {}) if b not in (set().union(*[v for n, v in G.items() if "roupa" in n]) if a.endswith(".pano") else ossos) and not re.match(r"[gp]\d", b)]
    for c in d["render_controllers"]:
        c = c if isinstance(c, str) else list(c)[0]
        if c not in C and c != "controller.render.item_default": er("rc", c, f)
    if ide in props: [er("propriedade", p, f) for p in re.findall(r"property\('([^']+)'\)", json.dumps([d] + [A.get(a) for a in d.get("animations", {}).values()] + [C.get(c) for c in d["render_controllers"] if isinstance(c, str)])) if p not in props[ide]]
    elif f.find("/entity/") > 0: er("entidade sem BP", ide)
for k, a in A.items(): molang(a, k)
for f in glob.glob(RP + "/particles/*.json"):
    p = J(f)["particle_effect"]; t = p["description"]["basic_render_parameters"]["texture"]; molang(p, f); ex(t) or er("tex partícula", t)
    for c, v in p["components"].items():
        arq = f"{SC}/client/particles/1.21.10/{c.replace('minecraft:', '')}.json"
        if not os.path.exists(arq): er("componente de partícula", c, f)
        else: esquema(os.path.relpath(arq, SC), v, os.path.basename(f) + " " + c)
for k, v in J(RP + "/sounds/sound_definitions.json")["sound_definitions"].items(): [er("som", s["name"]) for s in v["sounds"] if not ex(s["name"])]
IT = J(RP + "/textures/item_texture.json")["texture_data"]; [er("ícone", t) for t in IT.values() if not ex(t["textures"])]
for f in glob.glob(BP + "/items/*.json"):
    i = J(f)["minecraft:item"]; i["components"]["minecraft:icon"] in IT or er("ícone do item", f)
for f in glob.glob(RP + "/ui/*.json"):
    s = open(f, encoding="utf-8").read(); [er("textura UI", t) for t in re.findall(r'"texture":\s*"([^"]+)"', s) if not ex(t)]
for f in glob.glob(RP + "/textures/**/*.png", recursive=True): Image.open(f).verify()
tam = lambda p: sum(os.path.getsize(x) for x in glob.glob(p + "/**/*", recursive=True) if os.path.isfile(x)) / 1e6
print(f"{len(G)} modelos, {len(A)} animações, {len(glob.glob(RP + '/particles/*'))} partículas, BP {tam(BP):.1f} MB, RP {tam(RP):.1f} MB"); print("\n".join(E[:40]) if E else "VÁLIDO: nenhuma referência quebrada"); sys.exit(bool(E))
