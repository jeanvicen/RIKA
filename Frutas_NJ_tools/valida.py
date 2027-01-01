"""Confere o mod inteiro: JSON, referências entre os pacotes, imports, e se todo golpe tem função, ícone, som, animação e texto."""
import json, re, struct, sys
from pathlib import Path
import dados as D
R = Path(__file__).resolve().parent.parent; BP, RP, NS = R/"Frutas_NJ_BP", R/"Frutas_NJ_RP", "frutasnj"
erros, n = [], 0
def quer(ok, msg):
    global n; n += 1
    if not ok: erros.append(msg)
J = {}
for p in [*BP.rglob("*.json"), *RP.rglob("*.json")]:
    try: J[p] = json.loads(p.read_text("utf-8"))
    except Exception as e: quer(False, f"JSON {p}: {e}")
def pega(raiz, chave):
    return {k: v for p, j in J.items() if raiz in p.parents for k, v in (j.get(chave) or {}).items() if k != "format_version"}
tem = lambda t: any((RP/(t + x)).exists() for x in (".png", ".tga", ".texture_set.json"))
geos = {g["description"]["identifier"]: {b["name"] for b in g["bones"]} for p, j in J.items() if RP/"models" in p.parents for g in j.get("minecraft:geometry", [])}
anims = {**pega(RP/"animations", "animations")}; ctrl = pega(RP/"render_controllers", "render_controllers"); actrl = pega(RP/"animation_controllers", "animation_controllers")
parts = {j["particle_effect"]["description"]["identifier"]: j for p, j in J.items() if "particle_effect" in j}
sons = J[RP/"sounds/sound_definitions.json"]; sons = sons.get("sound_definitions", sons)
itens = {j["minecraft:item"]["description"]["identifier"]: j["minecraft:item"] for p, j in J.items() if "minecraft:item" in j}
blocos = {j["minecraft:block"]["description"]["identifier"]: j["minecraft:block"] for p, j in J.items() if "minecraft:block" in j}
ents = {j["minecraft:entity"]["description"]["identifier"]: j["minecraft:entity"] for p, j in J.items() if "minecraft:entity" in j}
cli = {j["minecraft:client_entity"]["description"]["identifier"]: j["minecraft:client_entity"]["description"] for p, j in J.items() if "minecraft:client_entity" in j}
atta = {j["minecraft:attachable"]["description"]["identifier"]: j["minecraft:attachable"]["description"] for p, j in J.items() if "minecraft:attachable" in j}
icones = J[RP/"textures/item_texture.json"]["texture_data"]; terra = J[RP/"textures/terrain_texture.json"]["texture_data"]
VAN = ("controller.render.", "animation.humanoid", "animation.player", "controller.animation.")
for i, d in {**cli, **atta}.items():
    for g in d.get("geometry", {}).values(): quer(g in geos or g.startswith("geometry.humanoid"), f"{i}: modelo {g}")
    for t in d.get("textures", {}).values(): quer(tem(t) or t.startswith("textures/misc/"), f"{i}: textura {t}")
    for a in d.get("animations", {}).values(): quer(a in anims or a in actrl or a.startswith(VAN), f"{i}: animação {a}")
    for c in d.get("render_controllers", []):
        c = c if isinstance(c, str) else next(iter(c)); quer(c in ctrl or c.startswith("controller.render."), f"{i}: render {c}")
for a, v in anims.items(): quer(bool(v.get("bones")) or "animation_length" in v, f"animação vazia {a}")
for i in ents: quer(i in cli, f"entidade sem visual {i}")
for i, v in itens.items():
    c = v["components"]; ic = c.get("minecraft:icon"); ic = ic.get("textures", {}).get("default") if isinstance(ic, dict) and "textures" in ic else ic.get("texture") if isinstance(ic, dict) else ic
    quer(ic in icones, f"ícone {i}: {ic}")
    if "minecraft:wearable" in c: quer(i in atta, f"roupa sem modelo {i}")
for k, v in icones.items():
    t = v["textures"]; quer(tem(t if isinstance(t, str) else t[0]), f"item_texture {k}")
for k, v in terra.items():
    t = v["textures"]; quer(tem(t if isinstance(t, str) else t[0]), f"terrain_texture {k}")
for i, v in blocos.items():
    g = v["components"].get("minecraft:geometry"); g = g.get("identifier") if isinstance(g, dict) else g
    if g: quer(g in geos or g.startswith("minecraft:geometry."), f"bloco {i}: {g}")
    for m in v["components"].get("minecraft:material_instances", {}).values(): quer(m.get("texture") in terra, f"bloco {i}: textura {m.get('texture')}")
    l = v["components"].get("minecraft:loot"); quer(not l or (BP/l).exists(), f"bloco {i}: loot {l}")
for s, v in sons.items():
    for x in v["sounds"]: x = x if isinstance(x, str) else x["name"]; quer(any((RP/(x + e)).exists() for e in (".ogg", ".wav", ".fsb")), f"som {s}: {x}")
# scripts
js = {p: p.read_text("utf-8") for p in (BP/"scripts").rglob("*.js")}
for p, t in js.items():
    for nomes, de in re.findall(r'import\s+(?:([\w\s{},*]+?)\s+from\s+)?"([^"]+)"', t):
        if de.startswith("@"): continue
        q = (p.parent/de).resolve(); quer(q in js, f"{p.name}: import {de}")
        for nm in re.findall(r"\{([^}]*)\}", nomes): 
            for x in nm.split(","):
                x = x.strip().split(" as ")[0]
                if x and q in js: quer(re.search(rf"export[^;\n]*\b{x}\b", js[q]), f"{p.name}: {x} não existe em {q.name}")
    quer("Math.random() < 0 " not in t and "debugger" not in t, f"{p.name}: resto de teste")
tudo = "\n".join(js.values())
for x in set(re.findall(r'(?:c\.)?peca\((?:[\w.]+, )?"(\w+)"', tudo)): quer(f"{NS}:fx_{x}" in ents, f"peça {x}")
for x in set(re.findall(r'(?:c\.)?part\((?:[\w.]+, )?"(\w+)"', tudo)): quer(f"{NS}:{x}" in parts, f"partícula {x}")
for x in set(re.findall(r'(?:c\.)?som\((?:[\w.]+, )?"([\w.]+)"', tudo)): quer(x in sons or f"{NS}.{x}" in sons or "." in x and not x.startswith(NS), f"som {x}")
for x in set(re.findall(r'NS \+ "([a-z]\w+)"', tudo)):
    if re.search(rf'(ItemStack|typeId === |typeId !== |solta|spawnEntity)\(?[^;\n]{{0,40}}NS \+ "{x}"', tudo) and not x.endswith("_"): quer(f"{NS}:{x}" in {**itens, **blocos, **ents}, f"id {x}")
# cada golpe completo
fr = {f: js[BP/f"scripts/frutas/{f}.js"] for f in D.FRUTAS}
for f, F in D.FRUTAS.items():
    abas = {g["aba"] for g in F["golpes"]}; quer(abas == {"ataque", "defesa", "movimento", "transformacao", "despertar"}, f"{f}: abas {abas}")
    for k in (f"fruta_{f}", f"orbe_{f}"): quer(f"{NS}:{k}" in itens, k)
    quer(f"{NS}:pe_{f}" in blocos, f"bloco pe_{f}")
    for g in F["golpes"]:
        k = f"{f}_{g['id']}"; quer(re.search(rf"\b{g['id']}\s*(\(p, c\)|:)", fr[f]), f"{k}: sem função"); quer(f"{NS}.{k}" in sons, f"{k}: sem som"); quer(any(a.endswith("." + k) for a in anims), f"{k}: sem animação"); quer(len(g["desc"]) > 15, f"{k}: sem texto")
ids = [x["uuid"] for p in (BP, RP) for x in (J[p/"manifest.json"]["header"], *J[p/"manifest.json"]["modules"])]; quer(len(ids) == len(set(ids)), "UUID repetido")
m = J[BP/"manifest.json"]; quer(m["header"]["min_engine_version"] == [1, 26, 51], "min_engine"); quer(all("beta" not in str(d.get("version")) for d in m["dependencies"]), "API beta")
quer(not list(BP.rglob("player.json")) and not (RP/"entity/player.entity.json").exists(), "player.json presente"); quer(not [p for p in BP.rglob("loot_tables/**/*.json") if NS not in str(p)], "loot do jogo")
for p in RP.rglob("*.png"): w, h = struct.unpack(">II", p.read_bytes()[16:24]); quer(max(w, h) <= 1024, f"textura grande {p.name} {w}x{h}")
print(f"{n} conferências, {len(erros)} erros"); [print(" -", e) for e in erros[:60]]; sys.exit(bool(erros))
