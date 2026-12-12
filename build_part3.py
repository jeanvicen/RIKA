#!/usr/bin/env python3
"""Part 3 — Resource pack: geometry, animations, controller, client entity, attachable."""
import json, os
ROOT = os.path.expanduser("~/workspace/rika-mod")
RP = os.path.join(ROOT, "RIKAR_RP")

def w(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def cube(origin, size, uv, inflate=0.0):
    c = {"origin": origin, "size": size, "uv": uv}
    if inflate:
        c["inflate"] = inflate
    return c

# ================= RIKA GEOMETRY (Blockbench units, 16 = 1 bloco) =================
# Altura total ~52 unidades = 3,25 blocos. Baseado nas 6 fotos de referência:
# frente/esquerda/trás/direita/topo/baixo — corpo pálido com costelas, cabeça enorme
# com mandíbula, chifres, garras longas, parte de baixo escura em cauda.
rika_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika",
            "texture_width": 128, "texture_height": 128,
            "visible_bounds_width": 4, "visible_bounds_height": 4,
            "visible_bounds_offset": [0, 2, 0]
        },
        "bones": [
            {"name": "body", "pivot": [0, 24, 0], "cubes": [
                cube([-8, 24, -4], [16, 18, 8], [0, 0]),
                cube([-8, 36, -5], [16, 2, 1], [0, 28]),
                cube([-8, 32, -5], [16, 2, 1], [0, 30]),
                cube([-8, 28, -5], [16, 2, 1], [0, 32]),
                cube([-11, 38, -3], [3, 6, 6], [32, 0]),
                cube([8, 38, -3], [3, 6, 6], [32, 0])
            ]},
            {"name": "head", "pivot": [0, 42, 0], "cubes": [
                cube([-7, 42, -6], [14, 10, 12], [0, 40]),
                cube([-3, 45, -7], [6, 4, 1], [40, 40]),
                cube([-7, 50, -6], [14, 2, 12], [0, 56]),
                cube([-5, 44, 6], [10, 4, 2], [20, 56])
            ]},
            {"name": "jaw", "pivot": [0, 42, 4], "cubes": [
                cube([-6, 36, -5], [12, 6, 10], [0, 64]),
                cube([-5, 41, -4], [2, 2, 2], [24, 64]),
                cube([-1, 41, -4], [2, 2, 2], [24, 64]),
                cube([3, 41, -4], [2, 2, 2], [24, 64])
            ]},
            {"name": "horn_l1", "pivot": [-6, 50, 0], "cubes": [cube([-8, 50, -2], [3, 10, 3], [48, 0])]},
            {"name": "horn_l2", "pivot": [-3, 51, 2], "cubes": [cube([-5, 51, 0], [3, 8, 3], [48, 0])]},
            {"name": "horn_r1", "pivot": [6, 50, 0], "cubes": [cube([5, 50, -2], [3, 10, 3], [48, 0])]},
            {"name": "horn_r2", "pivot": [3, 51, 2], "cubes": [cube([2, 51, 0], [3, 8, 3], [48, 0])]},
            {"name": "arm_l", "pivot": [-11, 38, 0], "cubes": [cube([-14, 24, -3], [6, 16, 6], [56, 40])]},
            {"name": "claw_l", "pivot": [-11, 24, 0], "cubes": [
                cube([-15, 14, -3], [2, 10, 2], [72, 40]),
                cube([-12, 14, -3], [2, 10, 2], [72, 40]),
                cube([-9, 14, -3], [2, 10, 2], [72, 40])
            ]},
            {"name": "arm_r", "pivot": [11, 38, 0], "cubes": [cube([8, 24, -3], [6, 16, 6], [56, 40])]},
            {"name": "claw_r", "pivot": [11, 24, 0], "cubes": [
                cube([7, 14, -3], [2, 10, 2], [72, 40]),
                cube([10, 14, -3], [2, 10, 2], [72, 40]),
                cube([13, 14, -3], [2, 10, 2], [72, 40])
            ]},
            {"name": "tail1", "pivot": [0, 24, 0], "cubes": [cube([-6, 10, -4], [12, 14, 8], [0, 80])]},
            {"name": "tail2", "pivot": [0, 12, 2], "cubes": [cube([-5, 2, -3], [10, 10, 7], [24, 80])]},
            {"name": "coil", "pivot": [0, 0, 0], "cubes": [cube([-8, 0, -6], [16, 4, 12], [48, 80])]}
        ]
    }]
}
w(os.path.join(RP, "models", "entity", "rika.geo.json"), rika_geo)

# ================= KATANA GEOMETRY (42 unidades: cabo 12, guarda 4x4, lâmina 28) =================
katana_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika.katana",
            "texture_width": 64, "texture_height": 32,
            "visible_bounds_width": 2, "visible_bounds_height": 3,
            "visible_bounds_offset": [0, 1.2, 0]
        },
        "bones": [
            {"name": "hilt", "pivot": [0, 0, 0], "cubes": [
                cube([-1, 0, -1], [2, 12, 2], [0, 0]),
                cube([-1, 0, -1], [2, 12, 2], [0, 0], inflate=0.2)
            ]},
            {"name": "guard", "pivot": [0, 12, 0], "cubes": [
                cube([-2, 12, -2], [4, 2, 4], [8, 0])
            ]},
            {"name": "blade", "pivot": [0, 14, 0], "cubes": [
                cube([-1, 14, -1], [2, 26, 2], [16, 0]),
                cube([-0.5, 40, -0.5], [1, 2, 1], [24, 0])
            ]},
            {"name": "saya", "pivot": [3, 0, 0], "rotation": [0, 0, 12], "cubes": [
                cube([2, 0, -1], [2, 30, 2], [32, 0])
            ]}
        ]
    }]
}
w(os.path.join(RP, "models", "item", "katana_rika.geo.json"), katana_geo)

# ================= ATTACHABLE (katana 3D na mão) =================
attachable = {
    "format_version": "1.10.0",
    "minecraft:attachable": {
        "description": {
            "identifier": "rika:katana_rika",
            "materials": {"default": "entity_alphatest"},
            "textures": {"default": "textures/katana_rika"},
            "geometry": {"default": "geometry.rika.katana"},
            "render_controllers": ["controller.render.item_default"]
        }
    }
}
w(os.path.join(RP, "attachables", "katana_rika.json"), attachable)

# ================= RP ITEM (render offsets na mão) =================
rp_katana_item = {
    "format_version": "1.10.0",
    "minecraft:item": {
        "description": {"identifier": "rika:katana_rika"},
        "components": {
            "minecraft:icon": "rika_katana",
            "minecraft:render_offsets": {
                "main_hand": {
                    "first_person": {"position": [0, 0, 0], "rotation": [0, -60, 0], "scale": [0.9, 0.9, 0.9]},
                    "third_person": {"position": [0, 0.1, 0], "rotation": [0, -90, 0], "scale": [0.8, 0.8, 0.8]}
                },
                "off_hand": {
                    "first_person": {"position": [0, 0, 0], "rotation": [0, 60, 0], "scale": [0.9, 0.9, 0.9]},
                    "third_person": {"position": [0, 0.1, 0], "rotation": [0, 90, 0], "scale": [0.8, 0.8, 0.8]}
                }
            }
        }
    }
}
w(os.path.join(RP, "items", "katana_rika.json"), rp_katana_item)

rp_cabeca_item = {
    "format_version": "1.10.0",
    "minecraft:item": {
        "description": {"identifier": "rika:cabeca_rika"},
        "components": {"minecraft:icon": "rika_cabeca"}
    }
}
w(os.path.join(RP, "items", "cabeca_rika.json"), rp_cabeca_item)

# ================= ANIMATIONS =================
ALL_BONES = ["body", "head", "jaw", "horn_l1", "horn_l2", "horn_r1", "horn_r2",
             "arm_l", "claw_l", "arm_r", "claw_r", "tail1", "tail2", "coil"]

def rise(bones, start, end, length):
    """Position keyframes: whole body rises from start to end (emerge/despawn)."""
    out = {}
    for b in bones:
        out[b] = {"position": {"0.0": [0, start, 0], str(length): [0, end, 0]}}
    return out

anims = {"format_version": "1.10.0", "animations": {}}
A = anims["animations"]

A["animation.rika.idle"] = {"loop": True, "animation_length": 3.0, "bones": {
    "body": {"rotation": {"0.0": [0, 0, 0], "1.5": [2, 0, 0], "3.0": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, -4, 0], "1.5": [0, 4, 0], "3.0": [0, -4, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "1.5": [6, 0, 0], "3.0": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [4, 0, 6], "1.5": [-2, 0, 6], "3.0": [4, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [-2, 0, -6], "1.5": [4, 0, -6], "3.0": [-2, 0, -6]}},
    "tail2": {"rotation": {"0.0": [0, -6, 0], "1.5": [0, 6, 0], "3.0": [0, -6, 0]}}
}}
A["animation.rika.walk"] = {"loop": True, "animation_length": 1.0, "bones": {
    "body": {"rotation": {"0.0": [4, 0, 0], "0.5": [0, 0, 0], "1.0": [4, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [-30, 0, 6], "0.5": [30, 0, 6], "1.0": [-30, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [30, 0, -6], "0.5": [-30, 0, -6], "1.0": [30, 0, -6]}},
    "claw_l": {"rotation": {"0.0": [0, 0, 0], "0.5": [-10, 0, 0], "1.0": [0, 0, 0]}},
    "claw_r": {"rotation": {"0.0": [-10, 0, 0], "0.5": [0, 0, 0], "1.0": [-10, 0, 0]}},
    "tail2": {"rotation": {"0.0": [0, -10, 0], "0.5": [0, 10, 0], "1.0": [0, -10, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.5": [2, 0, 0], "1.0": [0, 0, 0]}}
}}
A["animation.rika.fly"] = {"loop": True, "animation_length": 2.0, "bones": {
    "body": {"rotation": {"0.0": [18, 0, 0], "1.0": [22, 0, 0], "2.0": [18, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [-70, 0, 40], "1.0": [-60, 0, 40], "2.0": [-70, 0, 40]}},
    "arm_r": {"rotation": {"0.0": [-70, 0, -40], "1.0": [-60, 0, -40], "2.0": [-70, 0, -40]}},
    "tail1": {"rotation": {"0.0": [-14, 0, 0], "1.0": [-10, 0, 0], "2.0": [-14, 0, 0]}},
    "tail2": {"rotation": {"0.0": [-20, 0, 0], "1.0": [-16, 0, 0], "2.0": [-20, 0, 0]}},
    "head": {"rotation": {"0.0": [-8, 0, 0], "2.0": [-8, 0, 0]}}
}}
A["animation.rika.attack"] = {"animation_length": 0.6, "bones": {
    "arm_r": {"rotation": {"0.0": [-30, 0, -6], "0.2": [-120, 0, -20], "0.6": [-30, 0, -6]}},
    "claw_r": {"rotation": {"0.0": [0, 0, 0], "0.2": [-40, 0, 0], "0.6": [0, 0, 0]}},
    "body": {"rotation": {"0.0": [0, 0, 0], "0.2": [10, -12, 0], "0.6": [0, 0, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.2": [35, 0, 0], "0.6": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.2": [8, 0, 0], "0.6": [0, 0, 0]}}
}}
A["animation.rika.scream"] = {"animation_length": 2.0, "bones": {
    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.4": [65, 0, 0], "1.2": [65, 0, 0], "2.0": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.4": [-18, 0, 0], "1.2": [-18, 0, 0], "2.0": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [4, 0, 6], "0.4": [-90, 0, 30], "1.2": [-90, 0, 30], "2.0": [4, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [-2, 0, -6], "0.4": [-90, 0, -30], "1.2": [-90, 0, -30], "2.0": [-2, 0, -6]}},
    "body": {"rotation": {"0.0": [0, 0, 0], "0.4": [-8, 0, 0], "1.2": [-8, 0, 0], "2.0": [0, 0, 0]}}
}}
emerge_bones = rise(ALL_BONES, -52, 0, 2.5)
emerge_bones["arm_l"]["rotation"] = {"0.0": [-160, 0, 20], "1.5": [-120, 0, 20], "2.5": [4, 0, 6]}
emerge_bones["arm_r"]["rotation"] = {"0.0": [-160, 0, -20], "1.5": [-120, 0, -20], "2.5": [-2, 0, -6]}
emerge_bones["jaw"]["rotation"] = {"0.0": [0, 0, 0], "1.0": [50, 0, 0], "2.5": [0, 0, 0]}
A["animation.rika.emerge"] = {"animation_length": 2.5, "bones": emerge_bones}
A["animation.rika.coil"] = {"loop": True, "animation_length": 2.0, "bones": {
    "body": {"rotation": {"0.0": [12, 0, 0], "2.0": [12, 0, 0]}, "position": {"0.0": [0, -8, 0], "2.0": [0, -8, 0]}},
    "head": {"rotation": {"0.0": [10, 0, 0], "2.0": [10, 0, 0]}, "position": {"0.0": [0, -8, 0], "2.0": [0, -8, 0]}},
    "arm_l": {"rotation": {"0.0": [-40, 0, 30], "2.0": [-40, 0, 30]}},
    "arm_r": {"rotation": {"0.0": [-40, 0, -30], "2.0": [-40, 0, -30]}},
    "tail2": {"rotation": {"0.0": [0, 0, 0], "2.0": [0, 0, 0]}}
}}
despawn_bones = rise(ALL_BONES, 0, -52, 2.0)
A["animation.rika.despawn"] = {"animation_length": 2.0, "bones": despawn_bones}
w(os.path.join(RP, "animations", "rika.animation.json"), anims)

# ================= ANIMATION CONTROLLER =================
controller = {
    "format_version": "1.10.0",
    "animation_controllers": {
        "controller.animation.rika": {
            "initial_state": "emerge",
            "states": {
                "emerge": {
                    "animations": ["emerge"],
                    "transitions": [{"query.all_animations_finished": "idle"}]
                },
                "idle": {
                    "animations": ["idle"],
                    "transitions": [
                        {"query.is_moving": "walk"},
                        {"query.is_attacking": "attack"},
                        {"!query.is_on_ground": "fly"}
                    ]
                },
                "walk": {
                    "animations": ["walk"],
                    "transitions": [
                        {"!query.is_moving": "idle"},
                        {"query.is_attacking": "attack"},
                        {"!query.is_on_ground": "fly"}
                    ]
                },
                "fly": {
                    "animations": ["fly"],
                    "transitions": [
                        {"query.is_on_ground && query.is_moving": "walk"},
                        {"query.is_on_ground && !query.is_moving": "idle"},
                        {"query.is_attacking": "attack"}
                    ]
                },
                "attack": {
                    "animations": ["attack"],
                    "transitions": [{"query.all_animations_finished": "idle"}]
                },
                "scream": {
                    "animations": ["scream"],
                    "transitions": [{"query.all_animations_finished": "idle"}]
                },
                "coil": {
                    "animations": ["coil"],
                    "transitions": [{"query.is_moving": "walk"}]
                }
            }
        }
    }
}
w(os.path.join(RP, "animation_controllers", "rika.controller.json"), controller)

# ================= CLIENT ENTITY =================
client_entity = {
    "format_version": "1.10.0",
    "minecraft:client_entity": {
        "description": {
            "identifier": "rika:rika",
            "materials": {"default": "entity_alphatest"},
            "textures": {"default": "textures/entity/rika"},
            "geometry": {"default": "geometry.rika"},
            "animations": {
                "idle": "animation.rika.idle",
                "walk": "animation.rika.walk",
                "fly": "animation.rika.fly",
                "attack": "animation.rika.attack",
                "scream": "animation.rika.scream",
                "emerge": "animation.rika.emerge",
                "coil": "animation.rika.coil",
                "despawn": "animation.rika.despawn"
            },
            "animation_controllers": [{"default": "controller.animation.rika"}],
            "render_controllers": ["controller.render.rika"],
            "spawn_egg": {"texture": "rika_spawn_egg", "base_color": "#E8E8F0", "overlay_color": "#7B2FF7"},
            "sound_effects": {
                "ambient": "mob.ghast.moan",
                "hurt": "mob.ghast.scream",
                "death": "mob.enderdragon.growl"
            }
        }
    }
}
w(os.path.join(RP, "entity", "rika.entity.json"), client_entity)

# ================= RENDER CONTROLLER =================
render = {
    "format_version": "1.10.0",
    "render_controllers": {
        "controller.render.rika": {
            "geometry": "Geometry.default",
            "materials": [{"*": "Material.default"}],
            "textures": ["Texture.default"]
        }
    }
}
w(os.path.join(RP, "render_controllers", "rika.render.json"), render)

# ================= ITEM TEXTURE MAP + LANG =================
item_texture = {
    "resource_pack_name": "rika",
    "texture_name": "atlas.items",
    "texture_data": {
        "rika_katana": {"textures": "textures/item/katana_rika"},
        "rika_cabeca": {"textures": "textures/item/cabeca_rika"},
        "rika_spawn_egg": {"textures": "textures/item/cabeca_rika"}
    }
}
w(os.path.join(RP, "textures", "item_texture.json"), item_texture)  # v1.0.1 fix: NEVER at RP root

with open(os.path.join(RP, "texts", "en_US.lang"), "w", encoding="utf-8") as f:
    f.write("item.rika.katana_rika.name=Katana da Rika\n")
    f.write("item.rika.cabeca_rika.name=Cabeça da Rika\n")
    f.write("entity.rika.rika.name=Rika\n")
with open(os.path.join(RP, "texts", "pt_BR.lang"), "w", encoding="utf-8") as f:
    f.write("item.rika.katana_rika.name=Katana da Rika\n")
    f.write("item.rika.cabeca_rika.name=Cabeça da Rika\n")
    f.write("entity.rika.rika.name=Rika\n")

print("part 3 done: geometry, animations, controller, client entity, attachable, textures map")
