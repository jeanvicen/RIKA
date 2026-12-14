#!/usr/bin/env python3
"""RIKAR 0neajx v3 — makes the pack actually visible and playable on Bedrock 26.51+."""
import json, os, shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
BP = os.path.join(ROOT, "RIKAR_BP")
RP = os.path.join(ROOT, "RIKAR_RP")

def wjson(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def face_rects(uv, size):
    u, v = uv
    w, h, d = size
    return {
        "up": (u + d, v, w, d),
        "down": (u + d + w, v, w, d),
        "west": (u, v + d, d, h),
        "north": (u + d, v + d, w, h),
        "east": (u + d + w, v + d, d, h),
        "south": (u + d + w + d, v + d, w, h),
    }

def fill(img, rect, color):
    x, y, w, h = rect
    if w <= 0 or h <= 0:
        return
    dr = ImageDraw.Draw(img)
    dr.rectangle([x, y, x + w - 1, y + h - 1], fill=color)

def shade(c, m):
    return tuple(max(0, min(255, int(v * m))) for v in c)

# ---------------------------------------------------------------- manifests
bp_manifest = {
    "format_version": 2,
    "header": {
        "name": "RIKAR 0neajx — Comportamento",
        "description": "Rika e a katana. v3.0.0 para Minecraft Bedrock 26.51 ou mais novo (Play Store v26.70). Ative ESTE pacote e o de recursos no mesmo mundo. Sem Beta APIs. Itens só no Criativo.",
        "uuid": "e6780feb-ceba-40cf-9c14-86ae6d2369fa",
        "version": [3, 0, 0],
        "min_engine_version": [1, 26, 51],
    },
    "modules": [
        {"type": "data", "uuid": "ea43a728-c294-47db-a609-392b717dd0b0", "version": [3, 0, 0]},
        {
            "type": "script",
            "language": "javascript",
            "uuid": "586ef01a-ec66-4146-a28d-bc8d72880fc1",
            "version": [3, 0, 0],
            "entry": "scripts/main.js",
        },
    ],
    "dependencies": [
        {"uuid": "a5b3f009-2d8d-4d3a-897e-766b51e947b4", "version": [3, 0, 0]},
        {"module_name": "@minecraft/server", "version": "2.10.0"},
        {"module_name": "@minecraft/server-ui", "version": "2.2.0"},
    ],
}
rp_manifest = {
    "format_version": 2,
    "header": {
        "name": "RIKAR 0neajx — Recursos",
        "description": "Modelo, texturas e animações da Rika, da katana 3D e do orbe. v3.0.0. Ative junto com o pacote de comportamento.",
        "uuid": "a5b3f009-2d8d-4d3a-897e-766b51e947b4",
        "version": [3, 0, 0],
        "min_engine_version": [1, 26, 51],
    },
    "modules": [
        {"type": "resources", "uuid": "d4f42dec-c071-421d-897b-9b12a92760b2", "version": [3, 0, 0]}
    ],
    "dependencies": [
        {"uuid": "e6780feb-ceba-40cf-9c14-86ae6d2369fa", "version": [3, 0, 0]}
    ],
}
wjson(os.path.join(BP, "manifest.json"), bp_manifest)
wjson(os.path.join(RP, "manifest.json"), rp_manifest)
print("manifests 3.0.0 clean")

# ---------------------------------------------------------------- entity: she can actually move, and she is not a self-targeting monster
ent_path = os.path.join(BP, "entities", "rika.json")
ent = json.load(open(ent_path, encoding="utf-8"))
body = ent["minecraft:entity"]
body["description"]["is_spawnable"] = True
body["description"]["is_summonable"] = True
comps = body["components"]
comps["minecraft:type_family"] = {"family": ["rika", "mob"]}
comps["minecraft:health"] = {"value": 2400, "max": 2400}
comps["minecraft:attack"] = {"damage": 30}
comps["minecraft:physics"] = {}
comps["minecraft:movement"] = {"value": 0.32}
comps["minecraft:movement.basic"] = {}
comps["minecraft:navigation.walk"] = {
    "avoid_water": False,
    "can_path_over_water": True,
    "can_pass_doors": True,
    "can_open_doors": True,
    "can_jump": True,
    "can_break_doors": True,
}
comps["minecraft:jump.static"] = {"jump_power": 0.42}
comps["minecraft:follow_range"] = {"value": 64, "max": 64}
comps["minecraft:behavior.float"] = {"priority": 0}
comps["minecraft:variant"] = {"value": 0}
comps["minecraft:pushable"] = {"is_pushable": False, "is_pushable_by_piston": False}
comps["minecraft:scale"] = {"value": 1.35}
comps.pop("minecraft:behavior.float_wander", None)
comps.pop("minecraft:loot", None)
melee = comps.get("minecraft:behavior.melee_attack")
if isinstance(melee, dict):
    melee["reach_multiplier"] = 2.4
    melee["speed_multiplier"] = 1.35
    melee["track_target"] = True
nat = comps.get("minecraft:behavior.nearest_attackable_target")
if isinstance(nat, dict):
    nat["within_radius"] = 28
    nat["must_see"] = False
    nat["entity_types"] = [{
        "filters": {"test": "is_family", "subject": "other", "value": "monster"},
        "max_dist": 28,
    }]
groups = body["component_groups"]
groups["rika:giant"] = {
    "minecraft:scale": {"value": 5},
    "minecraft:collision_box": {"width": 0.45, "height": 0.75},
    "minecraft:health": {"value": 4000, "max": 4000},
    "minecraft:attack": {"damage": 80},
    "minecraft:movement": {"value": 0.26},
}
groups["rika:rage"] = {
    "minecraft:scale": {"value": 1.7},
    "minecraft:attack": {"damage": 60},
    "minecraft:movement": {"value": 0.48},
}
groups["rika:mark_scream"] = {"minecraft:variant": {"value": 3}}
groups["rika:mark_eat"] = {"minecraft:variant": {"value": 2}}
events = body["events"]
events["rika:anim_scream"] = {"add": {"component_groups": ["rika:mark_scream"]}}
events["rika:anim_eat"] = {"add": {"component_groups": ["rika:mark_eat"]}}
events["rika:anim_clear"] = {"remove": {"component_groups": ["rika:mark_scream", "rika:mark_eat"]}}
events["rika:normal"] = {"remove": {"component_groups": ["rika:giant", "rika:rage", "rika:screaming", "rika:mark_scream", "rika:mark_eat"]}}
wjson(ent_path, ent)
print("entity navigation + scale + variant")

# visible bounds so the client does not cull her
geo_path = os.path.join(RP, "models", "entity", "rika.geo.json")
geo = json.load(open(geo_path, encoding="utf-8"))
desc = geo["minecraft:geometry"][0]["description"]
desc["visible_bounds_width"] = 8
desc["visible_bounds_height"] = 8
desc["visible_bounds_offset"] = [0, 3, 0]
wjson(geo_path, geo)

# animation controller: scream / bite from the script
ac_path = os.path.join(RP, "animation_controllers", "rika.controller.json")
ac = json.load(open(ac_path, encoding="utf-8"))
states = ac["animation_controllers"]["controller.animation.rika"]["states"]
for name, st in states.items():
    trans = st.get("transitions", [])
    trans = [t for t in trans if "scream" not in t and "attack" not in t]
    if name not in ("scream", "attack"):
        trans.insert(0, {"attack": "query.variant == 2"})
        trans.insert(0, {"scream": "query.variant == 3"})
    st["transitions"] = trans
states["scream"]["transitions"] = [{"idle": "query.variant != 3"}]
states["attack"]["transitions"] = [
    {"scream": "query.variant == 3"},
    {"idle": "query.variant != 2"},
]
wjson(ac_path, ac)
print("controller variant hooks")

# ---------------------------------------------------------------- katana: thicker 3D blade, guard, wrap, saya that slides away
def cube(origin, size, uv):
    return {"origin": [round(v, 3) for v in origin], "size": [round(v, 3) for v in size], "uv": uv}

katana_bones = {
    "katana": {"parent": None, "pivot": [0, 0, 0], "cubes": []},
    "saya": {"parent": "katana", "pivot": [0, 8, 0], "cubes": [
        cube([-1.1, 1, -0.9], [2.2, 26, 1.8], [32, 0]),
        cube([-0.4, 8, -1.15], [0.8, 3, 0.4], [48, 0]),
    ]},
    "hilt": {"parent": "katana", "pivot": [0, 0, 0], "cubes": [
        cube([-0.9, -11, -0.9], [1.8, 11, 1.8], [0, 0]),
        cube([-1.15, -13.2, -1.15], [2.3, 2.2, 2.3], [16, 0]),
        cube([-1.05, -9.2, -1.05], [2.1, 0.7, 2.1], [16, 8]),
        cube([-1.05, -6.4, -1.05], [2.1, 0.7, 2.1], [16, 8]),
        cube([-1.05, -3.6, -1.05], [2.1, 0.7, 2.1], [16, 8]),
    ]},
    "guard": {"parent": "katana", "pivot": [0, 0, 0], "cubes": [
        cube([-3.4, -0.3, -0.7], [6.8, 1.5, 1.4], [0, 32]),
        cube([-0.9, -1.6, -0.7], [1.8, 4.2, 1.4], [20, 32]),
        cube([-2.2, -0.1, -1.05], [4.4, 2.2, 0.45], [32, 32]),
        cube([-0.55, 1.5, -0.55], [1.1, 1.2, 1.1], [44, 32]),
    ]},
    "blade": {"parent": "katana", "pivot": [0, 2, 0], "cubes": [
        cube([-0.45, 2, -0.35], [0.9, 24, 0.7], [0, 40]),
        cube([-0.22, 2, -0.62], [0.44, 23, 0.28], [8, 40]),
        cube([-0.28, 24.5, -0.28], [0.55, 3.2, 0.5], [12, 40]),
        cube([0.15, 8, -0.2], [0.35, 12, 0.4], [16, 40]),
    ]},
    "energy": {"parent": "blade", "pivot": [0, 14, 0], "cubes": [
        cube([-0.15, 6, -0.9], [0.3, 14, 0.25], [24, 40]),
    ]},
}
kbones = []
for name, data in katana_bones.items():
    b = {"name": name, "pivot": data["pivot"], "cubes": data["cubes"]}
    if name == "katana":
        b["binding"] = "q.item_slot_to_bone_name(context.item_slot)"
    else:
        b["parent"] = data["parent"]
    kbones.append(b)
katana_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika.katana",
            "texture_width": 64,
            "texture_height": 64,
            "visible_bounds_width": 3,
            "visible_bounds_height": 4,
            "visible_bounds_offset": [0, 1, 0],
        },
        "bones": kbones,
    }],
}
wjson(os.path.join(RP, "models", "item", "katana_rika.geo.json"), katana_geo)

ktex = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
# paint every cube by a color guess from uv row
PAL = {
    (0, 0): ((140, 28, 36), (90, 16, 22)),       # hilt red
    (16, 0): ((212, 168, 64), (140, 100, 30)),   # pommel gold
    (16, 8): ((230, 190, 70), (160, 120, 36)),   # wrap diamonds
    (0, 32): ((230, 186, 62), (150, 110, 28)),   # guard
    (20, 32): ((212, 168, 64), (120, 86, 24)),
    (32, 32): ((255, 214, 90), (170, 120, 30)),
    (44, 32): ((240, 200, 80), (150, 110, 30)),
    (0, 40): ((196, 206, 214), (120, 132, 146)),  # blade
    (8, 40): ((236, 244, 255), (180, 196, 214)),  # edge
    (12, 40): ((210, 220, 230), (140, 150, 164)),
    (16, 40): ((170, 184, 198), (110, 124, 140)),
    (24, 40): ((70, 40, 180), (20, 180, 210)),    # cursed energy
    (32, 0): ((18, 16, 22), (8, 8, 12)),          # saya
    (48, 0): ((236, 236, 240), (180, 180, 190)),  # sageo
}
for bone in kbones:
    for c in bone["cubes"]:
        uv = tuple(c["uv"])
        light, dark = PAL.get(uv, ((180, 180, 180), (90, 90, 90)))
        size = [max(1, int(round(x))) for x in c["size"]]
        rects = face_rects([int(uv[0]), int(uv[1])], size)
        for face, rect in rects.items():
            col = light if face in ("north", "up", "east") else dark
            fill(ktex, rect, col + (255,))
ktex.save(os.path.join(RP, "textures", "katana_rika.png"))

# inventory icon: side view of the katana, 32px
icon = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
d = ImageDraw.Draw(icon)
d.line([(4, 26), (26, 6)], fill=(210, 220, 230, 255), width=2)
d.line([(6, 24), (24, 8)], fill=(40, 220, 230, 180), width=1)
d.rectangle([3, 24, 8, 29], fill=(176, 32, 40, 255))
d.rectangle([2, 22, 9, 24], fill=(220, 180, 60, 255))
d.rectangle([1, 27, 6, 31], fill=(20, 16, 22, 255))
icon.save(os.path.join(RP, "textures", "item", "katana_rika.png"))
print("katana 3d rebuilt")

# hold + draw animations
an_path = os.path.join(RP, "animations", "katana.animation.json")
an = {
    "format_version": "1.10.0",
    "animations": {
        "animation.rika.katana.hold_first_person": {
            "loop": True,
            "bones": {"katana": {"rotation": [20, 8, -18], "position": [1.2, 12, 1.5], "scale": 0.72}},
        },
        "animation.rika.katana.hold_third_person": {
            "loop": True,
            "bones": {"katana": {"rotation": [-8, -6, 8], "position": [0.4, 15, -3], "scale": 0.62}},
        },
        "animation.rika.katana.draw": {
            "loop": "hold_on_last_frame",
            "animation_length": 0.85,
            "bones": {
                "blade": {
                    "position": {"0.0": [0, -20, 0], "0.45": [0, -2, 0], "0.7": [0, 0, 0], "0.85": [0, 0, 0]}
                },
                "energy": {
                    "scale": {"0.0": [0, 0, 0], "0.4": [0.2, 0.2, 0.2], "0.85": [1, 1, 1]}
                },
                "saya": {
                    "position": {"0.0": [0, 0, 0], "0.55": [0, 0, 0], "0.85": [5, -3, 2]},
                    "rotation": {"0.0": [0, 0, 0], "0.85": [25, 30, 15]},
                    "scale": {"0.0": [1, 1, 1], "0.6": [1, 1, 1], "0.85": [0, 0, 0]},
                },
            },
        },
        "animation.rika.katana.energy": {
            "loop": True,
            "animation_length": 0.8,
            "bones": {
                "energy": {"scale": {"0.0": [1, 1, 1], "0.4": [1.8, 1.05, 2.2], "0.8": [1, 1, 1]}}
            },
        },
    },
}
wjson(an_path, an)
attach = {
    "format_version": "1.10.0",
    "minecraft:attachable": {
        "description": {
            "identifier": "rika:katana_rika",
            "materials": {"default": "entity_alphatest", "enchanted": "entity_alphatest_glint"},
            "textures": {"default": "textures/katana_rika"},
            "geometry": {"default": "geometry.rika.katana"},
            "animations": {
                "hold_first_person": "animation.rika.katana.hold_first_person",
                "hold_third_person": "animation.rika.katana.hold_third_person",
                "draw": "animation.rika.katana.draw",
                "energy": "animation.rika.katana.energy",
            },
            "scripts": {
                "animate": [
                    {"hold_first_person": "context.is_first_person == 1.0"},
                    {"hold_third_person": "context.is_first_person == 0.0"},
                    "draw",
                    "energy",
                ]
            },
            "render_controllers": ["controller.render.item_default"],
        }
    },
}
wjson(os.path.join(RP, "attachables", "katana_rika.json"), attach)

# ---------------------------------------------------------------- orb: voxel ball with her face
orb_cubes = []
R = 6
for y in range(-R, R + 1):
    rad = int(round((R * R - y * y) ** 0.5))
    rad = max(rad, 1)
    # equator carries the face on the north side via per-face uv
    if y in (-1, 0, 1):
        orb_cubes.append({
            "origin": [-rad, y, -rad],
            "size": [rad * 2, 1, rad * 2],
            "uv": {
                "north": {"uv": [0, 16], "uv_size": [16, 16]},
                "south": {"uv": [0, 0], "uv_size": [8, 8]},
                "east": {"uv": [8, 0], "uv_size": [8, 8]},
                "west": {"uv": [8, 0], "uv_size": [8, 8]},
                "up": {"uv": [0, 8], "uv_size": [8, 8]},
                "down": {"uv": [0, 8], "uv_size": [8, 8]},
            },
        })
    else:
        orb_cubes.append({
            "origin": [-rad, y, -rad],
            "size": [rad * 2, 1, rad * 2],
            "uv": [0, 0],
        })
orb_geo = {
    "format_version": "1.16.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika.orb",
            "texture_width": 32,
            "texture_height": 32,
            "visible_bounds_width": 2,
            "visible_bounds_height": 2,
            "visible_bounds_offset": [0, 0.5, 0],
        },
        "bones": [{
            "name": "orb",
            "binding": "q.item_slot_to_bone_name(context.item_slot)",
            "pivot": [0, 0, 0],
            "cubes": orb_cubes,
        }],
    }],
}
wjson(os.path.join(RP, "models", "entity", "orb.geo.json"), orb_geo)

orb = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
od = ImageDraw.Draw(orb)
od.rectangle([0, 0, 15, 15], fill=(214, 210, 220, 255))
od.rectangle([0, 8, 7, 15], fill=(186, 176, 200, 255))
# purple cracks
od.line([(2, 2), (6, 7), (3, 12)], fill=(90, 40, 160, 255), width=1)
# face 16x16 at (0,16)
od.rectangle([0, 16, 15, 31], fill=(232, 228, 236, 255))
od.rectangle([3, 18, 6, 21], fill=(20, 12, 18, 255))
od.rectangle([10, 18, 13, 21], fill=(20, 12, 18, 255))
od.rectangle([11, 19, 12, 20], fill=(220, 32, 36, 255))  # one red eye, awakened
# mouth stripes
for yy in (23, 25, 27, 29):
    od.rectangle([4, yy, 12, yy], fill=(18, 14, 20, 255))
od.rectangle([5, 24, 11, 24], fill=(236, 232, 228, 255))
od.rectangle([5, 26, 11, 26], fill=(236, 232, 228, 255))
od.rectangle([5, 28, 11, 28], fill=(236, 232, 228, 255))
orb.save(os.path.join(RP, "textures", "entity", "orb.png"))

# round icon
face = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
fd = ImageDraw.Draw(face)
fd.ellipse([1, 1, 30, 30], fill=(228, 224, 232, 255))
fd.ellipse([3, 3, 28, 28], outline=(90, 40, 170, 255))
fd.rectangle([8, 8, 12, 12], fill=(16, 10, 16, 255))
fd.rectangle([19, 8, 23, 12], fill=(16, 10, 16, 255))
fd.rectangle([20, 9, 22, 11], fill=(220, 30, 40, 255))
for yy in (16, 19, 22):
    fd.rectangle([10, yy, 22, yy + 1], fill=(20, 14, 18, 255))
    fd.rectangle([11, yy + 1, 21, yy + 2], fill=(240, 236, 232, 255))
face.save(os.path.join(RP, "textures", "item", "cabeca_rika.png"))

orb_anim = {
    "format_version": "1.10.0",
    "animations": {
        "animation.rika.orb.first": {
            "loop": True,
            "animation_length": 4,
            "bones": {
                "orb": {
                    "rotation": {"0.0": [12, 0, 0], "2.0": [12, 180, 0], "4.0": [12, 360, 0]},
                    "position": [0, 10, 3],
                    "scale": 0.7,
                }
            },
        },
        "animation.rika.orb.third": {
            "loop": True,
            "animation_length": 4,
            "bones": {
                "orb": {
                    "rotation": {"0.0": [0, 0, 0], "2.0": [0, 180, 0], "4.0": [0, 360, 0]},
                    "position": [0, 14, -1],
                    "scale": 0.55,
                }
            },
        },
    },
}
wjson(os.path.join(RP, "animations", "orb.animation.json"), orb_anim)
orb_att = {
    "format_version": "1.10.0",
    "minecraft:attachable": {
        "description": {
            "identifier": "rika:cabeca_rika",
            "materials": {"default": "entity_alphatest"},
            "textures": {"default": "textures/entity/orb"},
            "geometry": {"default": "geometry.rika.orb"},
            "animations": {
                "first": "animation.rika.orb.first",
                "third": "animation.rika.orb.third",
            },
            "scripts": {
                "animate": [
                    {"first": "context.is_first_person == 1.0"},
                    {"third": "context.is_first_person == 0.0"},
                ]
            },
            "render_controllers": ["controller.render.item_default"],
        }
    },
}
wjson(os.path.join(RP, "attachables", "cabeca_rika.json"), orb_att)
print("orb ready")

# ---------------------------------------------------------------- items
wjson(os.path.join(BP, "items", "katana_rika.json"), {
    "format_version": "1.21.40",
    "minecraft:item": {
        "description": {
            "identifier": "rika:katana_rika",
            "menu_category": {"category": "equipment", "group": "itemGroup.name.sword"},
        },
        "components": {
            "minecraft:icon": "rika_katana",
            "minecraft:display_name": {"value": "Katana da Rika"},
            "minecraft:max_stack_size": 1,
            "minecraft:hand_equipped": True,
            "minecraft:damage": 100,
            "minecraft:durability": {"max_durability": 2031},
            "minecraft:enchantable": {"slot": "sword", "value": 15},
            "minecraft:should_despawn": False,
            "minecraft:custom_components": ["rika:katana"],
        },
    },
})
wjson(os.path.join(BP, "items", "cabeca_rika.json"), {
    "format_version": "1.21.40",
    "minecraft:item": {
        "description": {
            "identifier": "rika:cabeca_rika",
            "menu_category": {"category": "equipment"},
        },
        "components": {
            "minecraft:icon": "rika_cabeca",
            "minecraft:display_name": {"value": "Orbe da Rika"},
            "minecraft:max_stack_size": 1,
            "minecraft:hand_equipped": True,
            "minecraft:should_despawn": False,
            "minecraft:use_modifiers": {"use_duration": 0.2, "movement_modifier": 1},
            "minecraft:custom_components": ["rika:panel"],
        },
    },
})

# creative only — keep the old recipes, just not inside the behavior pack
legado = os.path.join(ROOT, "legado", "receitas-sobrevivencia")
os.makedirs(legado, exist_ok=True)
rec = os.path.join(BP, "recipes")
if os.path.isdir(rec):
    for name in os.listdir(rec):
        shutil.move(os.path.join(rec, name), os.path.join(legado, name))
    os.rmdir(rec)
print("recipes moved out of the pack")

wjson(os.path.join(BP, "loot_tables", "entities", "rika.json"), {
    "format_version": "1.14.0",
    "pools": [],
})

# language
for lang in ("pt_BR.lang", "en_US.lang"):
    open(os.path.join(RP, "texts", lang), "w", encoding="utf-8").write(
        "item.rika.katana_rika.name=Katana da Rika\n"
        "item.rika.cabeca_rika.name=Orbe da Rika\n"
        "entity.rika.rika.name=Rika\n"
    )

# curar uses real extra hearts
open(os.path.join(BP, "functions", "rika", "curar.mcfunction"), "w", encoding="utf-8").write(
    "effect @s health_boost 600 9 true\n"
    "effect @s regeneration 15 2 true\n"
    "playsound random.totem @s ~ ~ ~ 1 1\n"
    "tellraw @s {\"rawtext\":[{\"text\":\"§cRika te deu §l20 corações extras §r§cpor 10 minutos.\"}]}\n"
)
open(os.path.join(BP, "functions", "rika", "dar_itens.mcfunction"), "w", encoding="utf-8").write(
    "give @s rika:katana_rika 1\n"
    "give @s rika:cabeca_rika 1\n"
    "tellraw @s {\"rawtext\":[{\"text\":\"§5Orbe da Rika §fe §5Katana da Rika§f. Segura a orbe e usa o botão de interagir.\"}]}\n"
)
print("items + texts")
print("build_v3 done")
