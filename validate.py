#!/usr/bin/env python3
"""Validate RIKAR 0neajx: JSON parse, UUIDs, cross-references, zip .mcaddon."""
import json, os, sys, zipfile
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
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
check("head has NO entity_placer (panel is the script, not a spawn egg)",
      "minecraft:entity_placer" not in cab["components"])
check("head has NO cooldown (panel opens unlimited times)",
      "minecraft:cooldown" not in cab["components"])
check("head is hand_equipped + never consumed (no use component)",
      cab["components"].get("minecraft:hand_equipped") is True)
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
check("rika geometry bones", len(geo_bones) == 15, f"({len(geo_bones)} bones)")
check("geometry texture 256x256", geo["description"]["texture_width"] == 256 and geo["description"]["texture_height"] == 256)
n_cubes = sum(len(b.get("cubes", [])) for b in geo["bones"])
check("rika geometry cubes v2.1 detail pass", n_cubes == 93, f"({n_cubes} cubes)")
# new v2 detail cubes present
all_cubes = [(b["name"], tuple(c["origin"]), tuple(c["size"])) for b in geo["bones"] for c in b.get("cubes", [])]
check("chest core cube", ("body", (-3, 30, -5), (6, 8, 1)) in all_cubes)
check("upper teeth x5 (by UV)",
      sum(1 for b in geo["bones"] if b["name"] == "head" for c in b.get("cubes", [])
          if tuple(c["uv"]) in [(112, 0), (112, 6), (112, 12), (112, 18), (112, 24)]) == 5)
check("tail3 bone + tip", "tail3" in geo_bones and
      any(n == "tail3" and s == (8, 6, 6) for n, o, s in all_cubes))
check("coil ring cube", any(n == "coil" and s == (18, 2, 14) for n, o, s in all_cubes))
# locators exist
geo_locators = {loc for b in geo["bones"] for loc in b.get("locators", {})}
check("locators mouth/eyes/chest/claw/ground", geo_locators == {"mouth", "eyes", "chest", "claw", "ground"}, f"({sorted(geo_locators)})")
# UV template rects: no two cubes share texture pixels, all inside 256x256
def template_rect(uv, size):
    w_, h_, d = size
    return (uv[0], uv[1], 2 * w_ + 2 * d, d + h_)
def overlaps(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
rects = []
for b in geo["bones"]:
    for c in b.get("cubes", []):
        rects.append((b["name"], tuple(c["uv"]), tuple(c["size"]), template_rect(c["uv"], c["size"])))
uv_bad = [r for _, _, _, r in rects if r[0] + r[2] > 256 or r[1] + r[3] > 256 or r[0] < 0 or r[1] < 0]
check("rika UV rects inside 256x256", not uv_bad, f"(bad={uv_bad})")
uv_over = []
for i in range(len(rects)):
    for j in range(i + 1, len(rects)):
        # identical (uv, size) on identical cubes = intentional texture reuse (teeth/fangs)
        if rects[i][1] == rects[j][1] and rects[i][2] == rects[j][2]:
            continue
        if overlaps(rects[i][3], rects[j][3]):
            uv_over.append((rects[i][0], rects[j][0]))
check("rika UV rects no overlap", not uv_over, f"(overlaps={uv_over})")
kgeo = data[os.path.join(RP, "models", "item", "katana_rika.geo.json")]["minecraft:geometry"][0]
kbones = {b["name"] for b in kgeo["bones"]}
check("katana geometry root katana + children hilt/guard/blade, NO saya",
      kbones == {"katana", "hilt", "guard", "blade"})
root = [b for b in kgeo["bones"] if b["name"] == "katana"][0]
check("katana root bone has item_slot binding",
      root.get("binding") == "q.item_slot_to_bone_name(context.item_slot)")
check("katana children parented to root",
      all(b.get("parent") == "katana" for b in kgeo["bones"] if b["name"] != "katana"))
check("katana texture 64x64", kgeo["description"]["texture_width"] == 64 and kgeo["description"]["texture_height"] == 64)
# katana dims: grip 12 (10 + 2 pommel), guard 5x5, blade 28 (24 + 3 tip + guard)
all_k = [(b["name"], tuple(c["origin"]), tuple(c["size"])) for b in kgeo["bones"] for c in b.get("cubes", [])]
check("katana grip 10 + pommel 2", ("hilt", (-1, -10, -1), (2, 10, 2)) in all_k
      and ("hilt", (-1, -12, -1), (2, 2, 2)) in all_k)
check("katana guard 5x5 + rim", ("guard", (-2.5, 0, -2.5), (5, 1, 5)) in all_k
      and ("guard", (-2, 1, -2), (4, 1, 4)) in all_k)
check("katana blade 24 + tip 3", ("blade", (-1, 1, -1), (2, 24, 2)) in all_k
      and ("blade", (-0.5, 25, -0.5), (1, 3, 1)) in all_k)
check("katana grip centered on origin (min y -12, max y 28)",
      min(o[1] for _, o, _ in all_k) == -12 and max(o[1] + s[1] for _, o, s in all_k) == 28)
k_cubes = [(b["name"], tuple(c["size"])) for b in kgeo["bones"] for c in b["cubes"]]
check("katana wrap bands x2", sum(1 for n, s in k_cubes if n == "hilt" and s == (2, 1, 2)) == 2)
check("katana hamon strip", ("blade", (1, 24, 2)) in k_cubes)
# hold animations (wiki Method 2) exist and are wired in the attachable
kat_anim = data[os.path.join(RP, "animations", "katana.animation.json")]["animations"]
check("katana hold animations exist",
      set(kat_anim) == {"animation.rika.katana.hold_first_person",
                        "animation.rika.katana.hold_third_person"})
check("katana hold animations loop + target katana bone",
      all(a.get("loop") is True and "katana" in a.get("bones", {})
          for a in kat_anim.values()))
anims = data[os.path.join(RP, "animations", "rika.animation.json")]["animations"]
anim_bones = set()
for a in anims.values():
    anim_bones |= set(a.get("bones", {}).keys())
check("animations reference only existing bones", anim_bones <= geo_bones, f"(extra={anim_bones - geo_bones})")
check("8 animations", len(anims) == 8, f"({sorted(anims)})")
check("emerge is 3.5s staged", anims["animation.rika.emerge"]["animation_length"] == 3.5)
check("scream is 2.4s", anims["animation.rika.scream"]["animation_length"] == 2.4)
# lerp_mode only linear/catmullrom, and catmullrom actually used in loops
lerp_bad = []
n_catmull = 0
def walk_kf(obj):
    global n_catmull
    if isinstance(obj, dict):
        if "lerp_mode" in obj:
            if obj["lerp_mode"] not in ("linear", "catmullrom"):
                lerp_bad.append(obj["lerp_mode"])
            if obj["lerp_mode"] == "catmullrom":
                n_catmull += 1
        for v in obj.values():
            walk_kf(v)
    elif isinstance(obj, list):
        for v in obj:
            walk_kf(v)
for a in anims.values():
    walk_kf(a.get("bones", {}))
check("lerp_mode values valid", not lerp_bad, f"(bad={lerp_bad})")
check("catmullrom used (smoothing)", n_catmull >= 20, f"({n_catmull} catmullrom keyframes)")
# animation particle/sound effects: shortnames declared in client entity, locators exist
ce_full = data[os.path.join(RP, "entity", "rika.entity.json")]["minecraft:client_entity"]["description"]
ce_particles = set(ce_full.get("particle_effects", {}))
ce_sounds = set(ce_full.get("sound_effects", {}))
fx_bad = []
for name, a in anims.items():
    for t, effs in a.get("particle_effects", {}).items():
        for e in effs:
            if e["effect"] not in ce_particles:
                fx_bad.append((name, "particle", e["effect"]))
            if "locator" in e and e["locator"] not in geo_locators:
                fx_bad.append((name, "locator", e["locator"]))
    for t, effs in a.get("sound_effects", {}).items():
        for e in effs:
            if e["effect"] not in ce_sounds:
                fx_bad.append((name, "sound", e["effect"]))
            if "locator" in e and e["locator"] not in geo_locators:
                fx_bad.append((name, "locator", e["locator"]))
check("anim fx shortnames + locators valid", not fx_bad, f"(bad={fx_bad})")
ctrl = data[os.path.join(RP, "animation_controllers", "rika.controller.json")]["animation_controllers"]["controller.animation.rika"]
ctrl_anims = set()
for s in ctrl["states"].values():
    ctrl_anims |= set(s.get("animations", []))
check("controller refs existing animations",
      all(f"animation.rika.{s}" in anims for s in ctrl_anims), f"({sorted(ctrl_anims)})")
check("controller blend_transition on all states",
      all(isinstance(s.get("blend_transition"), (int, float)) and s["blend_transition"] > 0
          for s in ctrl["states"].values()),
      f"({ {k: v.get('blend_transition') for k, v in ctrl['states'].items()} })")
scream_trans = [t for s in ctrl["states"].values() for t in s.get("transitions", [])]
check("scream reachable via query.is_roaring",
      any("query.is_roaring" in t and t["query.is_roaring"] == "scream" for t in scream_trans))
ce = data[os.path.join(RP, "entity", "rika.entity.json")]["minecraft:client_entity"]["description"]
check("client entity geometry", ce["geometry"]["default"] == "geometry.rika")
check("client entity texture", ce["textures"]["default"] == "textures/entity/rika")
check("client entity controller", ce["animation_controllers"][0]["default"] == "controller.animation.rika")
check("client entity glow material", ce["materials"].get("glow") == "entity_emissive_alpha")
check("client entity glow texture", ce["textures"].get("glow") == "textures/entity/rika_glow")
check("client entity particle shortnames",
      set(ce.get("particle_effects", {})) == {"cursed_flame", "cursed_burst"})
check("client entity sound shortnames include scream/roar/summon/swing/vanish/growl",
      {"scream", "roar", "summon", "swing", "vanish", "growl"} <= set(ce.get("sound_effects", {})))
# render controller: 2 layers (body + glow), same geometry
rc = data[os.path.join(RP, "render_controllers", "rika.render.json")]["render_controllers"]["controller.render.rika"]
check("render controller 2 materials", len(rc["materials"]) == 2
      and rc["materials"][0] == {"*": "Material.default"} and rc["materials"][1] == {"*": "Material.glow"})
check("render controller 2 textures", rc["textures"] == ["Texture.default", "Texture.glow"])
# custom particles: parse, identifiers, textures, emitter components
part_dir = os.path.join(RP, "particles")
part_files = sorted(f for f in os.listdir(part_dir) if f.endswith(".json"))
check("2 particle files", part_files == ["cursed_burst.json", "cursed_flame.json"], f"({part_files})")
part_ids = {}
for pf in part_files:
    pj = data[os.path.join(part_dir, pf)]["particle_effect"]
    pid = pj["description"]["identifier"]
    part_ids[pid] = pj
    texp = pj["description"]["basic_render_parameters"]["texture"]
    check(f"particle {pid} texture exists", os.path.isfile(os.path.join(RP, texp + ".png")))
    check(f"particle {pid} material particles_alpha",
          pj["description"]["basic_render_parameters"]["material"] == "particles_alpha")
    comps = pj["components"]
    check(f"particle {pid} has emitter+appearance",
          any(k.startswith("minecraft:emitter_rate") for k in comps)
          and "minecraft:particle_appearance_billboard" in comps
          and "minecraft:particle_lifetime_expression" in comps)
check("particle ids are rika:cursed_*", set(part_ids) == {"rika:cursed_flame", "rika:cursed_burst"})
# glow texture: RGBA, mostly transparent, with opaque-ish glow pixels
glow_im = Image.open(os.path.join(RP, "textures", "entity", "rika_glow.png"))
check("glow texture RGBA 256x256", glow_im.mode == "RGBA" and glow_im.size == (256, 256))
alpha = glow_im.getchannel("A")
hist = alpha.histogram()
transparent = sum(hist[:10])
glowing = sum(hist[100:])
check("glow texture has transparent bg + glow pixels", transparent > 40000 and glowing > 500,
      f"(transparent~{transparent}, glowing~{glowing})")
att = data[os.path.join(RP, "attachables", "katana_rika.json")]["minecraft:attachable"]["description"]
check("attachable id matches item", att["identifier"] == "rika:katana_rika")
check("attachable geometry", att["geometry"]["default"] == "geometry.rika.katana")
check("attachable hold animations wired",
      att.get("animations", {}).get("hold_first_person") == "animation.rika.katana.hold_first_person"
      and att.get("animations", {}).get("hold_third_person") == "animation.rika.katana.hold_third_person")
check("attachable scripts.animate by is_first_person",
      any(a.get("hold_first_person") == "context.is_first_person == 1.0" for a in att.get("scripts", {}).get("animate", []))
      and any(a.get("hold_third_person") == "context.is_first_person == 0.0" for a in att.get("scripts", {}).get("animate", [])))
check("attachable has enchanted material", att.get("materials", {}).get("enchanted") == "entity_alphatest_glint")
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
check("head is NOT a spawn egg (v2.1 panel remote)",
      "minecraft:entity_placer" not in cab_comps and "minecraft:cooldown" not in cab_comps)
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
check("on_summon is a short tellraw (panel is the script form)",
      "RIKA" in ent["events"].get("rika:on_summon", {}).get("queue_command", {}).get("command", "")
      and "painel" in ent["events"].get("rika:on_summon", {}).get("queue_command", {}).get("command", ""))
check("dismiss event adds instant_despawn group",
      "rika:dismissing" in ent["events"].get("rika:dismiss", {}).get("add", {}).get("component_groups", []))
check("dismissing group has instant_despawn",
      "minecraft:instant_despawn" in ent["component_groups"].get("rika:dismissing", {}))
check("interact dismiss event present",
      any(i.get("on_interact", {}).get("event") == "rika:dismiss"
          for i in ent["components"]["minecraft:interact"]["interactions"]))
# v2.1: stay/follow/ungiant/unrage events + stay group (panel toggles)
check("stay group exists (movement 0)",
      ent["component_groups"].get("rika:stay", {}).get("minecraft:movement") == {"value": 0})
check("stay/follow/ungiant/unrage events exist",
      all(e in ent["events"] for e in ("rika:stay", "rika:follow", "rika:ungiant", "rika:unrage")))
check("ungiant removes giant only, unrage removes rage only",
      ent["events"]["rika:ungiant"].get("remove", {}).get("component_groups") == ["rika:giant"]
      and ent["events"]["rika:unrage"].get("remove", {}).get("component_groups") == ["rika:rage"])
check("painel function exists", os.path.isfile(os.path.join(BP, "functions", "rika", "painel.mcfunction")))
# v2.1 SCRIPT PANEL
script_js = open(os.path.join(BP, "scripts", "main.js"), encoding="utf-8").read()
check("script main.js exists", os.path.isfile(os.path.join(BP, "scripts", "main.js")))
check("script imports server-ui ActionFormData",
      "@minecraft/server-ui" in script_js and "ActionFormData" in script_js)
check("script opens panel on head itemUse",
      "itemUse" in script_js and "rika:cabeca_rika" in script_js)
check("script has all 9 panel actions",
      all(x in script_js for x in ("function rika/invocar", "function rika/despedir",
                                    "function rika/seguir", "function rika/ficar",
                                    "function rika/voar", "function rika/gigante",
                                    "function rika/furia", "function rika/curar",
                                    "function rika/grito")))
check("script summon cooldown 20s only (panel unlimited)",
      "20000" in script_js and "SUMMON_COOLDOWN_MS" in script_js)
check("script reopens panel after action", "runTimeout" in script_js and "openPanel" in script_js)
bp_mods = {m.get("type"): m for m in bp_m["modules"]}
check("BP manifest has script module with entry scripts/main.js",
      bp_mods.get("script", {}).get("entry") == "scripts/main.js"
      and bp_mods.get("script", {}).get("language") == "javascript")
bp_deps = {(d.get("module_name"), d.get("version")) for d in bp_m.get("dependencies", [])
           if "module_name" in d}
check("BP manifest deps @minecraft/server 2.10.0 + server-ui 2.2.0 (stable)",
      ("@minecraft/server", "2.10.0") in bp_deps
      and ("@minecraft/server-ui", "2.2.0") in bp_deps)
check("script module UUID is a uuid", len(bp_mods.get("script", {}).get("uuid", "")) == 36)
# manifests bumped to 2.1.0
check("manifests version 2.1.1", bp_m["header"]["version"] == [2, 1, 1] and rp_m["header"]["version"] == [2, 1, 1])
check("manifests mention v2.1.1", "v2.1.1" in bp_m["header"]["description"] and "v2.1.1" in rp_m["header"]["description"])
# UUIDs kept from v1.0.1
check("UUIDs kept from v1.0.1",
      bp_m["header"]["uuid"] == "e6780feb-ceba-40cf-9c14-86ae6d2369fa"
      and rp_m["header"]["uuid"] == "a5b3f009-2d8d-4d3a-897e-766b51e947b4")

# 5. Textures exist + valid PNG, icons exist
tex_ok = True
for p in ["textures/entity/rika.png", "textures/entity/rika_glow.png",
          "textures/item/katana_rika.png", "textures/item/cabeca_rika.png",
          "textures/katana_rika.png", "textures/particle/cursed_mote.png"]:
    fp = os.path.join(RP, p)
    try:
        im = Image.open(fp); im.verify()
    except Exception as e:
        tex_ok = False; print("  bad texture", fp, e)
check("textures valid PNG", tex_ok)
check("rika texture 256x256", Image.open(os.path.join(RP, "textures", "entity", "rika.png")).size == (256, 256))
check("katana 3D texture 64x64", Image.open(os.path.join(RP, "textures", "katana_rika.png")).size == (64, 64))
check("item icons 32x32",
      Image.open(os.path.join(RP, "textures", "item", "katana_rika.png")).size == (32, 32)
      and Image.open(os.path.join(RP, "textures", "item", "cabeca_rika.png")).size == (32, 32))
# katana RP item render offsets (v2.1: neutral — hold animations pose it)
rp_kat = data[os.path.join(RP, "items", "katana_rika.json")]["minecraft:item"]["components"]["minecraft:render_offsets"]["main_hand"]
check("katana render offsets neutral", rp_kat["first_person"]["rotation"] == [0, 0, 0]
      and rp_kat["first_person"]["scale"] == [1.0, 1.0, 1.0])
for p in [os.path.join(BP, "pack_icon.png"), os.path.join(RP, "pack_icon.png")]:
    im = Image.open(p)
    check(f"pack_icon 256x256 {os.path.basename(os.path.dirname(p))}", im.size == (256, 256))

# 6. Functions reference real identifiers/sounds/particles
import re
func_dir = os.path.join(BP, "functions", "rika")
funcs = sorted(os.listdir(func_dir))
check("12 functions", len(funcs) == 12, f"({funcs})")
sounds_used = set()
particles_used = set()
for fn in funcs:
    txt = open(os.path.join(func_dir, fn), encoding="utf-8").read()
    sounds_used |= set(re.findall(r"playsound (\S+)", txt))
    particles_used |= set(re.findall(r"particle (\S+)", txt))
    check(f"function {fn} mentions rika:", "rika:" in txt or "RIKA" in txt)
VANILLA_SOUNDS = {"mob.ghast.scream", "mob.enderdragon.growl", "mob.ghast.moan",
                  "mob.wither.spawn", "mob.wither.hurt", "mob.enderdragon.flap",
                  "mob.warden.roar", "random.totem", "random.levelup"}
check("only vanilla sounds in functions", sounds_used <= VANILLA_SOUNDS, f"({sorted(sounds_used)})")
VANILLA_PARTICLES = {"minecraft:explosion_particle", "minecraft:portal_directional",
                     "minecraft:obsidian_glow_dust_particle", "minecraft:enchanting_table_particle",
                     "minecraft:dragon_breath_trail", "minecraft:heart_particle",
                     "minecraft:totem_particle", "minecraft:sculk_soul_particle",
                     "minecraft:knockback_roar_particle", "minecraft:sonic_explosion"}
check("only known particles in functions",
      particles_used <= (VANILLA_PARTICLES | set(part_ids)), f"({sorted(particles_used)})")
check("custom particles used in functions", {"rika:cursed_flame", "rika:cursed_burst"} <= particles_used)
check("no invalid obsidian_glow_dust (missing _particle)",
      not any("minecraft:obsidian_glow_dust " in open(os.path.join(func_dir, fn), encoding="utf-8").read()
              or "minecraft:obsidian_glow_dust\n" in open(os.path.join(func_dir, fn), encoding="utf-8").read()
              for fn in funcs))
check("painel has sections + symbols + v2.1.1",
      "★" in open(os.path.join(func_dir, "painel.mcfunction"), encoding="utf-8").read()
      and "◆" in open(os.path.join(func_dir, "painel.mcfunction"), encoding="utf-8").read()
      and "v2.1.1" in open(os.path.join(func_dir, "painel.mcfunction"), encoding="utf-8").read())
check("new functions seguir/ficar/voar exist",
      all(os.path.isfile(os.path.join(func_dir, f)) for f in
          ("seguir.mcfunction", "ficar.mcfunction", "voar.mcfunction")))
check("voar uses ride command",
      "ride @s start_riding @e[type=rika:rika,r=64,c=1]" in open(os.path.join(func_dir, "voar.mcfunction"), encoding="utf-8").read())
check("seguir/ficar fire stay/follow events",
      "rika:follow" in open(os.path.join(func_dir, "seguir.mcfunction"), encoding="utf-8").read()
      and "rika:stay" in open(os.path.join(func_dir, "ficar.mcfunction"), encoding="utf-8").read())

# 7. Recipes reference real items
for rp_file in ("katana_rika.json", "cabeca_rika.json"):
    r = data[os.path.join(BP, "recipes", rp_file)]
    key = r["minecraft:recipe_shaped"]
    check(f"recipe {rp_file} result", key["result"]["item"].startswith("rika:"))

# 8. Build .mcaddon (v2.1.1)
mcaddon = os.path.join(ROOT, "RIKAR-0neajx-v2.1.1.mcaddon")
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
check("mcaddon has particles", any(n.startswith("RIKAR_RP/particles/") for n in names))
check("mcaddon has glow texture", "RIKAR_RP/textures/entity/rika_glow.png" in names)
check("mcaddon has no item_texture at RP root", "RIKAR_RP/item_texture.json" not in names)
check("mcaddon has scripts/main.js", "RIKAR_BP/scripts/main.js" in names)
check("mcaddon has katana hold animations", "RIKAR_RP/animations/katana.animation.json" in names)
check("mcaddon has seguir/ficar/voar functions",
      all(f"RIKAR_BP/functions/rika/{f}" in names for f in ("seguir.mcfunction", "ficar.mcfunction", "voar.mcfunction")))
check("no stale v1.0.1/v2.0.0 mcaddon in folder",
      not os.path.exists(os.path.join(ROOT, "RIKAR-0neajx-v1.0.1.mcaddon"))
      and not os.path.exists(os.path.join(ROOT, "RIKAR-0neajx-v2.0.0.mcaddon")))

print(f"\nPASS: {len(passes)}")
for p in passes:
    print("  PASS", p)
print(f"FAIL: {len(fails)}")
for f in fails:
    print("  FAIL", f)
sys.exit(1 if fails else 0)
