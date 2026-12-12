#!/usr/bin/env python3
"""Part 2 — Rika entity (BP) + .mcfunction files."""
import json, os
ROOT = os.path.expanduser("~/workspace/rika-mod")
BP = os.path.join(ROOT, "RIKAR_BP")

def w(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

# ================= BP: RIKA ENTITY =================
# Health 2000 = 1000 hearts. Attack 60 (rage 200, giant 150).
# Tame with the katana (Yuta's bond). Rideable when tamed.
rika = {
    "format_version": "1.19.30",
    "minecraft:entity": {
        "description": {
            "identifier": "rika:rika",
            "is_spawnable": True,
            "is_summonable": True,
            "is_experimental": False
        },
        "component_groups": {
            "rika:tamed": {
                "minecraft:is_tamed": {},
                "minecraft:behavior.follow_owner": {
                    "priority": 2, "speed_multiplier": 1.2,
                    "start_distance": 8, "stop_distance": 3
                },
                "minecraft:behavior.owner_hurt_by_target": {"priority": 1},
                "minecraft:behavior.owner_hurt_target": {"priority": 2},
                "minecraft:rideable": {
                    "seat_count": 1,
                    "family_types": ["player"],
                    "interact_text": "Montar na Rika",
                    "seats": [{
                        "position": [0, 3.4, 0],
                        "lock_rider_rotation": 0,
                        "min_rider_count": 1,
                        "max_rider_count": 1
                    }]
                }
            },
            "rika:giant": {
                "minecraft:scale": {"value": 2.5},
                "minecraft:health": {"value": 4000, "max": 4000},
                "minecraft:attack_damage": {"value": 150},
                "minecraft:movement": {"value": 0.4}
            },
            "rika:rage": {
                "minecraft:scale": {"value": 1.6},
                "minecraft:attack_damage": {"value": 200},
                "minecraft:movement": {"value": 0.5},
                "minecraft:area_attack": {"damage_range": 5, "damage_per_tick": 20, "cause": "entity_attack"},
                "minecraft:behavior.knockback_roar": {
                    "priority": 2, "duration": 2,
                    "knockback_strength": 3, "knockback_range": 6,
                    "knockback_vertical_strength": 1,
                    "knockback_horizontal_strength": 2,
                    "attack_damage": 10, "cooldown_time": 5
                }
            },
            "rika:screaming": {
                "minecraft:attack_damage": {"value": 100},
                "minecraft:timer": {
                    "time": [5, 5], "looping": False,
                    "time_down_event": {"event": "rika:calm", "target": "self"}
                }
            }
        },
        "components": {
            "minecraft:type_family": {"family": ["rika", "monster"]},
            "minecraft:health": {"value": 2000, "max": 2000},
            "minecraft:attack_damage": {"value": 60},
            "minecraft:attack": {"damage": 60},
            "minecraft:knockback_resistance": {"value": 1.0},
            "minecraft:movement": {"value": 0.35},
            "minecraft:collision_box": {"width": 1.6, "height": 3.5},
            "minecraft:scale": {"value": 1.0},
            "minecraft:fire_immune": True,
            "minecraft:breathable": {"breathes_water": False, "suffocates": False},
            "minecraft:loot": {"table": "loot_tables/entities/rika.json"},
            "minecraft:nameable": {},
            "minecraft:tameable": {
                "probability": 1.0,
                "tame_items": ["rika:katana_rika"],
                "tame_event": {"event": "rika:on_tame", "target": "self"}
            },
            "minecraft:interact": {
                "interactions": [{
                    "on_interact": {"filters": {"test": "is_family", "subject": "other", "value": "player"}},
                    "use_item": False,
                    "play_sounds": "mob.ghast.scream",
                    "interact_text": "Rika"
                }]
            },
            "minecraft:behavior.nearest_attackable_target": {
                "priority": 1, "within_radius": 32,
                "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "monster"}, "max_dist": 32}]
            },
            "minecraft:behavior.hurt_by_target": {"priority": 1},
            "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.4, "track_target": True},
            "minecraft:behavior.float_wander": {
                "priority": 5, "xz_dist": 10, "y_dist": 5, "y_offset": 0, "random_reselect": True
            },
            "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.6},
            "minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 8}
        },
        "events": {
            "minecraft:entity_spawned": {"add": {"component_groups": []}},
            "rika:on_tame": {"add": {"component_groups": ["rika:tamed"]}},
            "rika:giant": {"add": {"component_groups": ["rika:giant"]}},
            "rika:rage": {"add": {"component_groups": ["rika:rage"]}},
            "rika:scream": {"add": {"component_groups": ["rika:screaming"]}},
            "rika:calm": {"remove": {"component_groups": ["rika:rage", "rika:screaming"]}},
            "rika:normal": {"remove": {"component_groups": ["rika:giant", "rika:rage", "rika:screaming"]}}
        }
    }
}
w(os.path.join(BP, "entities", "rika.json"), rika)

# ================= FUNCTIONS =================
F = os.path.join(BP, "functions", "rika")
def fn(name, text):
    with open(os.path.join(F, name), "w", encoding="utf-8") as f:
        f.write(text)

fn("dar_itens.mcfunction",
"""# RIKAR 0neajx — dá a katana e a cabeça da Rika (Criativo / comandos)
give @s rika:katana_rika 1
give @s rika:cabeca_rika 1
tellraw @s {"rawtext":[{"text":"§5§lRIKAR 0neajx §r§f— Katana da Rika e Cabeça da Rika recebidas! Usa a cabeça para invocar a Rika."}]}
""")

fn("invocar.mcfunction",
"""# RIKAR 0neajx — invoca a Rika (ela surge do chão)
summon rika:rika ~ ~1 ~
playsound mob.ghast.scream @a ~ ~ ~ 1 0.7
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
particle minecraft:explosion_particle ~ ~1 ~
particle minecraft:portal_directional ~ ~1 ~
tellraw @a {"rawtext":[{"text":"§5§lRIKA §r§fdespertou! Usa a Katana da Rika nela para domá-la e ela te proteger."}]}
""")

fn("despedir.mcfunction",
"""# RIKAR 0neajx — despede a Rika (ela afunda na sombra e some)
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.6
particle minecraft:portal_directional ~ ~1 ~
particle minecraft:obsidian_glow_dust ~ ~1 ~
kill @e[type=rika:rika,c=1]
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou para a sombra..."}]}
""")

fn("curar.mcfunction",
"""# RIKAR 0neajx — Rika cura o dono: +20 corações de absorção por 10 minutos
effect @s absorption 600 4 true
effect @s regeneration 30 2 true
playsound mob.ghast.moan @s ~ ~ ~ 1 1
tellraw @s {"rawtext":[{"text":"§c§lRIKA §r§fte abraçou e te deu §c20 corações extras §fpor 10 minutos!"}]}
""")

fn("furia.mcfunction",
"""# RIKAR 0neajx — MODO FÚRIA: Rika fica gigante de raiva, dano 200, rugido que joga tudo longe
event entity @e[type=rika:rika,c=1] rika:rage
playsound mob.ghast.scream @a ~ ~ ~ 1 0.5
playsound mob.wither.spawn @a ~ ~ ~ 1 0.7
tellraw @a {"rawtext":[{"text":"§4§lMODO FÚRIA! §r§fA Rika está furiosa — dano 200, rugido com empurrão. Ela NUNCA te machuca."}]}
""")

fn("gigante.mcfunction",
"""# RIKAR 0neajx — MODO GIGANTE: Rika fica 2.5x maior, 4000 de vida, dano 150. Monta nela para voar/carregar.
event entity @e[type=rika:rika,c=1] rika:giant
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
tellraw @a {"rawtext":[{"text":"§5§lRIKA GIGANTE! §r§fEla cresceu 2.5x. Interage com ela para montar e voar."}]}
""")

fn("normal.mcfunction",
"""# RIKAR 0neajx — volta a Rika ao tamanho e humor normais
event entity @e[type=rika:rika,c=1] rika:normal
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou ao normal."}]}
""")

fn("grito.mcfunction",
"""# RIKAR 0neajx — Rika grita (o grito verdadeiro dela)
event entity @e[type=rika:rika,c=1] rika:scream
playsound mob.ghast.scream @a ~ ~ ~ 1 0.6
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.7
tellraw @a {"rawtext":[{"text":"§5§lRIKA: §r§fNINGUÉM MEX E COM ELE!"}]}
""")

print("part 2 done: entity + functions")
