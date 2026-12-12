#!/usr/bin/env python3
"""Build RIKAR 0neajx — Minecraft Bedrock addon (BP + RP) for jeanvicen/RIKA.
Targets Bedrock 26.70 (Deep Freeze, released 2026-12-08, Google Play).
All JSON generated here; textures generated with PIL in build_textures.py.
"""
import json, uuid, os

ROOT = os.path.expanduser("~/workspace/rika-mod")
BP = os.path.join(ROOT, "RIKAR_BP")
RP = os.path.join(ROOT, "RIKAR_RP")

def w(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def U():
    return str(uuid.uuid4())

# ---- UUIDs (generated fresh, recorded) ----
UUIDS = {
    "bp_header": U(), "bp_module": U(),
    "rp_header": U(), "rp_module": U(),
}
with open(os.path.join(ROOT, "uuids.txt"), "w") as f:
    for k, v in UUIDS.items():
        f.write(f"{k}: {v}\n")

# ================= MANIFESTS =================
bp_manifest = {
    "format_version": 2,
    "header": {
        "name": "RIKAR 0neajx — Comportamento",
        "description": "RIKA, a maldicao de Yuta Okkotsu (Jujutsu Kaisen): katana amaldiçoada e a Rika invocável. Pacote de comportamento do addon RIKAR 0neajx v1.0.0. Feito para Minecraft Bedrock 26.70.",
        "uuid": UUIDS["bp_header"],
        "version": [1, 0, 0],
        "min_engine_version": [1, 26, 70]
    },
    "modules": [{"type": "data", "uuid": UUIDS["bp_module"], "version": [1, 0, 0]}],
    "dependencies": [{"uuid": UUIDS["rp_header"], "version": [1, 0, 0]}]
}
w(os.path.join(BP, "manifest.json"), bp_manifest)

rp_manifest = {
    "format_version": 2,
    "header": {
        "name": "RIKAR 0neajx — Recursos",
        "description": "Modelos 3D, texturas e animações da Rika e da katana. Pacote de recursos do addon RIKAR 0neajx v1.0.0. Feito para Minecraft Bedrock 26.70.",
        "uuid": UUIDS["rp_header"],
        "version": [1, 0, 0],
        "min_engine_version": [1, 26, 70]
    },
    "modules": [{"type": "resources", "uuid": UUIDS["rp_module"], "version": [1, 0, 0]}],
    "dependencies": [{"uuid": UUIDS["bp_header"], "version": [1, 0, 0]}]
}
w(os.path.join(RP, "manifest.json"), rp_manifest)

# ================= BP: KATANA ITEM =================
katana_item = {
    "format_version": "1.20.80",
    "minecraft:item": {
        "description": {"identifier": "rika:katana_rika", "menu_category": {"category": "equipment", "group": "itemGroup.name.sword"}},
        "components": {
            "minecraft:icon": {"texture": "rika_katana"},
            "minecraft:display_name": {"value": "Katana da Rika"},
            "minecraft:max_stack_size": 1,
            "minecraft:hand_equipped": True,
            "minecraft:allow_off_hand": True,
            "minecraft:damage": 100,
            "minecraft:durability": {"max_durability": 1561},
            "minecraft:enchantable": {"slot": "sword", "value": 15},
            "minecraft:should_despawn": False,
            "minecraft:creative_category": {"parent": "item", "group": "itemGroup.name.sword"}
        }
    }
}
w(os.path.join(BP, "items", "katana_rika.json"), katana_item)

# ================= BP: CABEÇA DA RIKA ITEM =================
cabeca_item = {
    "format_version": "1.20.80",
    "minecraft:item": {
        "description": {"identifier": "rika:cabeca_rika", "menu_category": {"category": "items", "group": "itemGroup.name.spawnEgg"}},
        "components": {
            "minecraft:icon": {"texture": "rika_cabeca"},
            "minecraft:display_name": {"value": "Cabeça da Rika"},
            "minecraft:max_stack_size": 1,
            "minecraft:hand_equipped": True,
            "minecraft:spawn_egg": {"entity": "rika:rika"},
            "minecraft:cooldown": {"category": "rika_cabeca", "duration": 20},
            "minecraft:should_despawn": False,
            "minecraft:creative_category": {"parent": "item", "group": "itemGroup.name.spawnEgg"}
        }
    }
}
w(os.path.join(BP, "items", "cabeca_rika.json"), cabeca_item)

# ================= BP: RECIPES (survival = very hard) =================
katana_recipe = {
    "format_version": "1.12.0",
    "minecraft:recipe_shaped": {
        "description": {"identifier": "rika:katana_rika"},
        "tags": ["crafting_table"],
        "pattern": ["NSN", "EKE", "NSN"],
        "key": {
            "N": {"item": "minecraft:netherite_ingot"},
            "S": {"item": "minecraft:nether_star"},
            "E": {"item": "minecraft:echo_shard"},
            "K": {"item": "minecraft:netherite_sword"}
        },
        "result": {"item": "rika:katana_rika", "count": 1}
    }
}
w(os.path.join(BP, "recipes", "katana_rika.json"), katana_recipe)

cabeca_recipe = {
    "format_version": "1.12.0",
    "minecraft:recipe_shaped": {
        "description": {"identifier": "rika:cabeca_rika"},
        "tags": ["crafting_table"],
        "pattern": ["DSD", "THT", "DSD"],
        "key": {
            "D": {"item": "minecraft:dragon_head"},
            "S": {"item": "minecraft:nether_star"},
            "T": {"item": "minecraft:totem_of_undying"},
            "H": {"item": "minecraft:wither_skeleton_skull"}
        },
        "result": {"item": "rika:cabeca_rika", "count": 1}
    }
}
w(os.path.join(BP, "recipes", "cabeca_rika.json"), cabeca_recipe)

# ================= BP: LOOT (Rika drops her head on death) =================
rika_loot = {
    "format_version": "1.14.0",
    "pools": [{
        "rolls": 1,
        "entries": [{"type": "item", "name": "rika:cabeca_rika", "weight": 1,
                     "functions": [{"function": "set_count", "count": 1}]}]
    }]
}
w(os.path.join(BP, "loot_tables", "entities", "rika.json"), rika_loot)

print("part 1 done: manifests, items, recipes, loot")
