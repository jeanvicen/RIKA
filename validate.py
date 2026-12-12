#!/usr/bin/env python3
"""Validate RIKAR 0neajx: JSON parse, UUIDs, cross-references, zip .mcaddon."""
import json, os, sys, zipfile
from PIL import Image

ROOT = os.path.expanduser("~/workspace/rika-mod")
BP = os.path.join(ROOT, "RIKAR_BP")
RP = os.path.join(ROOT, "RIKAR_RP")
passes, fails = [], []

def check(name, ok, detail=""):
    (passes if ok else fails).append(f"{name} {detail}".strip())

# 1. JSON parses
json_files = []
for base in (BP, RP):
    for dp, _, fns in os.walk(base):
        for fn in fns:
            if fn.endswith(".json"):
                json_files.append(os.path.join(dp, fn))
bad = []
data = {}
for p in json_files:
    try:
        with open(p, encoding="utf-8") as f:
            data[p] = json.load(f)
    except Exception as e:
        bad.append(f"{p}: {e}")
check("JSON parse", not bad, f"({len(json_files)} files, {len(bad)} bad)" + (f" {bad}" if bad else ""))

# 2. UUIDs unique + present
uuids = []
for p in (os.path.join(BP, "manifest.json"), os.path.join(RP, "manifest.json")):
    m = data[p]
    uuids.append(m["header"]["uuid"])
    for mod in m["modules"]:
        uuids.append(mod["uuid"])
    # dependency uuid must match the other pack's header uuid
check("UUIDs unique", len(uuids) == len(set(uuids)) and all(uuids), f"({len(uuids)} uuids)")
bp_m, rp_m = data[os.path.join(BP, "manifest.json")], data[os.path.join(RP, "manifest.json")]
check("BP depends on RP uuid", bp_m["dependencies"][0]["uuid"] == rp_m["header"]["uuid"])
check("RP depends on BP uuid", rp_m["dependencies"][0]["uuid"] == bp_m["header"]["uuid"])
check("manifest format_version=2", bp_m["format_version"] == 2 and rp_m["format_version"] == 2)
check("min_engine_version 1.26.70", bp_m["header"]["min_engine_version"] == [1, 26, 70] and rp_m["header"]["min_engine_version"] == [1, 26, 70])

# 3. Identifiers consistent
ent = data[os.path.join(BP, "entities", "rika.json")]["minecraft:entity"]
check("entity id rika:rika", ent["description"]["identifier"] == "rika:rika")
check("entity health 2000", ent["components"]["minecraft:health"] == {"value": 2000, "max": 2000})
check("entity attack 60", ent["components"]["minecraft:attack_damage"] == {"value": 60})
kat = data[os.path.join(BP, "items", "katana_rika.json")]["minecraft:item"]
check("katana damage 100", kat["components"]["minecraft:damage"] == 100)
check("katana hand_equipped", kat["components"]["minecraft:hand_equipped"] is True)
cab = data[os.path.join(BP, "items", "cabeca_rika.json")]["minecraft:item"]
check("head entity_placer rika:rika", cab["components"]["minecraft:entity_placer"]["entity"].startswith("rika:rika"))
check("head cooldown 20s", cab["components"]["minecraft:cooldown"]["duration"] == 20)
# tame item exists
check("tame item is katana", "rika:katana_rika" in ent["components"]["minecraft:tameable"]["tame_items"])
# events reference existing groups
groups = set(ent["component_groups"].keys())
ev_ok = True
for ev, body in ent["events"].items():
    for act in ("add", "remove"):
        for g in body.get(act, {}).get("component_groups", []):
            if g not in groups:
                ev_ok = False
check("events reference existing groups", ev_ok, f"groups={sorted(groups)}")
# loot table references head item
loot = data[os.path.join(BP, "loot_tables", "entities", "rika.json")]
check("loot drops head", loot["pools"][0]["entries"][0]["name"] == "rika:cabeca_rika")

# 4. Geometry / animations / controller cross-refs
geo = data[os.path.join(RP, "models", "entity", "rika.geo.json")]["minecraft:geometry"][0]
geo_bones = {b["name"] for b in geo["bones"]}
check("rika geometry bones", len(geo_bones) == 14, f"({len(geo_bones)} bones)")
check("geometry texture 128x128", geo["description"]["texture_width"] == 128 and geo["description"]["texture_height"] == 128)
kgeo = data[os.path.join(RP, "models", "item", "katana_rika.geo.json")]["minecraft:geometry"][0]
kbones = {b["name"] for b in kgeo["bones"]}
check("katana geometry bones hilt/guard/blade/saya", kbones == {"hilt", "guard", "blade", "saya"})
# katana dims: hilt 12, guard 4x4, blade 28
hilt = kgeo["bones"][0]["cubes"][0]
blade = kgeo["bones"][2]["cubes"][0]
guard = kgeo["bones"][1]["cubes"][0]
check("katana hilt 12 long", hilt["size"] == [2, 12, 2])
check("katana guard 4x4", guard["size"] == [4, 2, 4])
check("katana blade 28 long", blade["size"] == [2, 26, 2] or blade["size"][1] == 26, "(26 + 2 tip = 28)")
anims = data[os.path.join(RP, "animations", "rika.animation.json")]["animations"]
anim_bones = set()
for a in anims.values():
    anim_bones |= set(a.get("bones", {}).keys())
check("animations reference only existing bones", anim_bones <= geo_bones, f"(extra={anim_bones - geo_bones})")
check("8 animations", len(anims) == 8, f"({sorted(anims)})")
ctrl = data[os.path.join(RP, "animation_controllers", "rika.controller.json")]["animation_controllers"]["controller.animation.rika"]
ctrl_anims = set()
for s in ctrl["states"].values():
    ctrl_anims |= set(s.get("animations", []))
check("controller refs existing animations",
      all(f"animation.rika.{s}" in anims for s in ctrl_anims), f"({sorted(ctrl_anims)})")
ce = data[os.path.join(RP, "entity", "rika.entity.json")]["minecraft:client_entity"]["description"]
check("client entity geometry", ce["geometry"]["default"] == "geometry.rika")
check("client entity texture", ce["textures"]["default"] == "textures/entity/rika")
check("client entity controller", ce["animation_controllers"][0]["default"] == "controller.animation.rika")
att = data[os.path.join(RP, "attachables", "katana_rika.json")]["minecraft:attachable"]["description"]
check("attachable id matches item", att["identifier"] == "rika:katana_rika")
check("attachable geometry", att["geometry"]["default"] == "geometry.rika.katana")
# v1.0.1: item_texture.json MUST be at textures/item_texture.json, not RP root
check("item_texture at textures/item_texture.json", os.path.isfile(os.path.join(RP, "textures", "item_texture.json")))
check("no stale item_texture.json at RP root", not os.path.exists(os.path.join(RP, "item_texture.json")))
it = data[os.path.join(RP, "textures", "item_texture.json")]["texture_data"]
check("item_texture has katana+head", "rika_katana" in it and "rika_cabeca" in it)
# every texture referenced in item_texture.json must exist as a PNG
tex_missing = [v["textures"] + ".png" for v in it.values()
               if not os.path.isfile(os.path.join(RP, v["textures"] + ".png"))]
check("item_texture paths exist", not tex_missing, f"(missing={tex_missing})")
# BP items: no invalid 1.16.100-era components; head uses entity_placer
for item_file in ("katana_rika.json", "cabeca_rika.json"):
    comps = data[os.path.join(BP, "items", item_file)]["minecraft:item"]["components"]
    check(f"{item_file} no creative_category", "minecraft:creative_category" not in comps)
    check(f"{item_file} no spawn_egg component", "minecraft:spawn_egg" not in comps)
    check(f"{item_file} icon is string shortname", isinstance(comps.get("minecraft:icon"), str))
cab_comps = data[os.path.join(BP, "items", "cabeca_rika.json")]["minecraft:item"]["components"]
check("head uses entity_placer rika:rika<on_summon>",
      cab_comps.get("minecraft:entity_placer", {}).get("entity") == "rika:rika<rika:on_summon>")
# every geometry id referenced by attachable / client entity must exist in a .geo.json
geo_ids = set()
for dp, _, fns in os.walk(os.path.join(RP, "models")):
    for fn in fns:
        if fn.endswith(".geo.json"):
            g = data[os.path.join(dp, fn)]
            geo_ids |= {x["description"]["identifier"] for x in g["minecraft:geometry"]}
check("attachable geometry id exists", att["geometry"]["default"] in geo_ids, f"({geo_ids})")
check("client entity geometry id exists", ce["geometry"]["default"] in geo_ids)
# attachable texture file must exist
check("attachable texture exists", os.path.isfile(os.path.join(RP, att["textures"]["default"] + ".png")))
# RP item files exist for both items and reference registered icon shortnames
for item_file in ("katana_rika.json", "cabeca_rika.json"):
    rp_item = data[os.path.join(RP, "items", item_file)]["minecraft:item"]
    check(f"RP item {item_file} icon registered", rp_item["components"]["minecraft:icon"] in it)
# languages.json declares the .lang files present
langs = data[os.path.join(RP, "texts", "languages.json")]
check("languages.json lists en_US+pt_BR", set(langs) >= {"en_US", "pt_BR"})
check("lang files exist", all(os.path.isfile(os.path.join(RP, "texts", l + ".lang")) for l in langs))
# entity v1.0.1: persistent, on_summon/dismiss events, instant_despawn group
check("entity format 1.20.60", data[os.path.join(BP, "entities", "rika.json")].get("format_version") == "1.20.60")
check("entity persistent", "minecraft:persistent" in ent["components"])
check("on_summon queues painel function",
      ent["events"].get("rika:on_summon", {}).get("queue_command", {}).get("command") == "/function rika/painel")
check("dismiss event adds instant_despawn group",
      "rika:dismissing" in ent["events"].get("rika:dismiss", {}).get("add", {}).get("component_groups", []))
check("dismissing group has instant_despawn",
      "minecraft:instant_despawn" in ent["component_groups"].get("rika:dismissing", {}))
check("interact dismiss event present",
      any(i.get("on_interact", {}).get("event") == "rika:dismiss"
          for i in ent["components"]["minecraft:interact"]["interactions"]))
check("painel function exists", os.path.isfile(os.path.join(BP, "functions", "rika", "painel.mcfunction")))
# manifests bumped to 1.0.1
check("manifests version 1.0.1", bp_m["header"]["version"] == [1, 0, 1] and rp_m["header"]["version"] == [1, 0, 1])

# 5. Textures exist + valid PNG, icons exist
tex_ok = True
for p in ["textures/entity/rika.png", "textures/item/katana_rika.png",
          "textures/item/cabeca_rika.png", "textures/katana_rika.png"]:
    fp = os.path.join(RP, p)
    try:
        im = Image.open(fp); im.verify()
    except Exception as e:
        tex_ok = False; print("  bad texture", fp, e)
check("textures valid PNG", tex_ok)
for p in [os.path.join(BP, "pack_icon.png"), os.path.join(RP, "pack_icon.png")]:
    im = Image.open(p)
    check(f"pack_icon 256x256 {os.path.basename(os.path.dirname(p))}", im.size == (256, 256))

# 6. Functions reference real identifiers/sounds
import re
func_dir = os.path.join(BP, "functions", "rika")
funcs = sorted(os.listdir(func_dir))
check("9 functions", len(funcs) == 9, f"({funcs})")
sounds_used = set()
for fn in funcs:
    txt = open(os.path.join(func_dir, fn), encoding="utf-8").read()
    sounds_used |= set(re.findall(r"playsound (\S+)", txt))
    check(f"function {fn} mentions rika:", "rika:" in txt or "RIKA" in txt)
VANILLA_SOUNDS = {"mob.ghast.scream", "mob.enderdragon.growl", "mob.ghast.moan", "mob.wither.spawn"}
check("only vanilla sounds in functions", sounds_used <= VANILLA_SOUNDS, f"({sorted(sounds_used)})")

# 7. Recipes reference real items
for rp_file in ("katana_rika.json", "cabeca_rika.json"):
    r = data[os.path.join(BP, "recipes", rp_file)]
    key = r["minecraft:recipe_shaped"]
    check(f"recipe {rp_file} result", key["result"]["item"].startswith("rika:"))

# 8. Build .mcaddon
mcaddon = os.path.join(ROOT, "RIKAR-0neajx-v1.0.1.mcaddon")
with zipfile.ZipFile(mcaddon, "w", zipfile.ZIP_DEFLATED) as z:
    for pack in ("RIKAR_BP", "RIKAR_RP"):
        for dp, _, fns in os.walk(os.path.join(ROOT, pack)):
            for fn in sorted(fns):
                fp = os.path.join(dp, fn)
                z.write(fp, os.path.relpath(fp, ROOT))
with zipfile.ZipFile(mcaddon) as z:
    names = z.namelist()
    badzip = z.testzip()
check("mcaddon zip valid", badzip is None, f"({len(names)} entries, {os.path.getsize(mcaddon)} bytes)")
check("mcaddon has BP+RP at root", any(n.startswith("RIKAR_BP/") for n in names) and any(n.startswith("RIKAR_RP/") for n in names))

print(f"\nPASS: {len(passes)}")
for p in passes:
    print("  PASS", p)
print(f"FAIL: {len(fails)}")
for f in fails:
    print("  FAIL", f)
sys.exit(1 if fails else 0)
