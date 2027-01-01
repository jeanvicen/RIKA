"""Entidades, item, manifestos e textos do pacote de comportamento."""
from base import *
V = "1.26.30"
fam = lambda s, v, **k: {"test": "is_family", "subject": s, "value": v, **k}
def zumbi():
    alvo = lambda filtro, alc: {"priority": 2, "reselect_targets": True, "must_see": False, "within_radius": 64, "scan_interval": 20, "entity_types": [{"filters": filtro, "max_dist": alc}]}
    corpo = {  # vida, dano, velocidade, tamanho, empurrão
        "soldado": (22, 3, .25, 1, 0), "corredor": (14, 2, .34, .94, 0), "bruto": (50, 7, .21, 1.22, .7), "engenheiro": (20, 3, .25, 1, 0), "gritador": (18, 2, .26, 1.04, 0)}
    grupos = {NS + ":" + p: {"minecraft:health": {"value": v, "max": v}, "minecraft:attack": {"damage": d}, "minecraft:movement": {"value": m}, "minecraft:scale": {"value": t}, "minecraft:knockback_resistance": {"value": k}} for p, (v, d, m, t, k) in corpo.items()}
    modos = {
        "calmo": {},
        "investigar": {"minecraft:behavior.nearest_attackable_target": alvo(fam("other", NS + "_rastro"), 64)},
        "cacar": {"minecraft:behavior.nearest_attackable_target": alvo({"all_of": [fam("other", "player"), {"test": "has_tag", "subject": "other", "value": "reino_visto"}]}, 64)},
        "fugir": {"minecraft:behavior.avoid_mob_type": {"priority": 1, "entity_types": [{"filters": fam("other", "player"), "max_dist": 28, "walk_speed_multiplier": 1.3, "sprint_speed_multiplier": 1.45}]}}}
    for m, g in modos.items():
        if g: grupos[f"{NS}:modo_{m}"] = g
    todos = [g for g in grupos if "modo_" in g]
    ev = {f"{NS}:{p}": {"add": {"component_groups": [f"{NS}:{p}"]}, "set_property": {f"{NS}:papel": i}} for i, p in enumerate(PAPEIS)}
    for m, g in modos.items():
        ev[f"{NS}:{m}"] = {"remove": {"component_groups": [x for x in todos if x != f"{NS}:modo_{m}"]}, **({"add": {"component_groups": [f"{NS}:modo_{m}"]}} if g else {})}
        if m in ("calmo", "fugir"): ev[f"{NS}:{m}"]["reset_target"] = {}
    ev["minecraft:entity_spawned"] = {"randomize": [{"weight": w, "trigger": f"{NS}:{p}"} for p, w in zip(PAPEIS, (40, 20, 12, 18, 10))]}
    grava(BP + "/entities/zumbi.json", {"format_version": V, "minecraft:entity": {
        "description": {"identifier": NS + ":zumbi", "is_spawnable": True, "is_summonable": True, "properties": {
            NS + ":papel": {"type": "int", "range": [0, 4], "default": 0, "client_sync": True},
            NS + ":acao": {"type": "int", "range": [0, 4], "default": 0, "client_sync": True}}},
        "component_groups": grupos,
        "components": {
            "minecraft:type_family": {"family": [NS, "zombie", "undead", "monster", "mob"]},
            "minecraft:collision_box": {"width": .6, "height": 1.9}, "minecraft:health": {"value": 22, "max": 22}, "minecraft:attack": {"damage": 3}, "minecraft:movement": {"value": .25},
            "minecraft:follow_range": {"value": 64, "max": 64},
            "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:can_climb": {}, "minecraft:physics": {}, "minecraft:pushable_by_entity": {}, "minecraft:pushable_by_block": {},
            "minecraft:navigation.walk": {"can_path_over_water": False, "can_walk": True, "can_pass_doors": True, "can_open_doors": True, "can_break_doors": True, "is_amphibious": True, "avoid_damage_blocks": True},
            "minecraft:annotation.break_door": {}, "minecraft:annotation.open_door": {},
            "minecraft:burns_in_daylight": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": True}, "minecraft:nameable": {},
            "minecraft:loot": {"table": "loot_tables/entities/zombie.json"}, "minecraft:experience_reward": {"on_death": "query.last_hit_by_player ? 6 : 0"},
            "minecraft:hurt_on_condition": {"damage_conditions": [{"filters": {"test": "in_lava", "subject": "self", "operator": "==", "value": True}, "cause": "lava", "damage_per_tick": 4}]},
            "minecraft:conditional_bandwidth_optimization": {},
            "minecraft:behavior.float": {"priority": 0},
            "minecraft:behavior.melee_attack": {"priority": 3, "track_target": True, "speed_multiplier": 1.15},
            "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": .8}, "minecraft:behavior.random_look_around": {"priority": 9}},
        "events": ev}})
def rastro():
    grava(BP + "/entities/rastro.json", {"format_version": V, "minecraft:entity": {"description": {"identifier": NS + ":rastro", "is_spawnable": False, "is_summonable": True}, "components": {
        "minecraft:type_family": {"family": [NS + "_rastro", "inanimate"]}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:health": {"value": 1, "max": 1},
        "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:physics": {"has_gravity": False, "has_collision": False},
        "minecraft:knockback_resistance": {"value": 1}, "minecraft:conditional_bandwidth_optimization": {}}}})
def item():
    grava(BP + "/items/olho.json", {"format_version": V, "minecraft:item": {"description": {"identifier": NS + ":olho", "menu_category": {"category": "items"}}, "components": {
        "minecraft:icon": NS + ".olho", "minecraft:display_name": {"value": f"item.{NS}:olho"}, "minecraft:max_stack_size": 1, "minecraft:glint": True, "minecraft:allow_off_hand": True}}})
def manifestos():
    u = lambda n: f"5e1a0d0e-{n:04x}-4e0a-9a7e-0e0a1f0b9a01"
    desc = "Protótipo do Reino da Noite: mobs que pensam como player de PvP. Criado por 0neajx."
    meta = {"authors": ["0neajx"], "product_type": "addon"}; cab = lambda n, i: {"name": n, "description": desc, "uuid": u(i), "version": VERSAO, "min_engine_version": [1, 26, 30]}
    grava(RP + "/manifest.json", {"format_version": 2, "header": cab("Reino da Noite (protótipo)", 1), "modules": [{"type": "resources", "uuid": u(2), "version": VERSAO}], "metadata": meta})
    grava(BP + "/manifest.json", {"format_version": 2, "header": cab("Reino da Noite (protótipo)", 3), "modules": [{"type": "data", "uuid": u(4), "version": VERSAO}, {"type": "script", "language": "javascript", "uuid": u(5), "entry": "scripts/main.js", "version": VERSAO}],
        "dependencies": [{"uuid": u(1), "version": VERSAO}, {"module_name": "@minecraft/server", "version": "2.8.0"}, {"module_name": "@minecraft/server-ui", "version": "2.1.0"}], "metadata": meta})
def textos():
    T = {"pt_BR": {f"entity.{NS}:zumbi.name": "Zumbi do Reino", f"entity.{NS}:rastro.name": "Rastro", f"item.{NS}:olho": "Olho do Reino", f"item.spawn_egg.entity.{NS}:zumbi.name": "Gerar Zumbi do Reino"},
         "en_US": {f"entity.{NS}:zumbi.name": "Kingdom Zombie", f"entity.{NS}:rastro.name": "Trail", f"item.{NS}:olho": "Eye of the Kingdom", f"item.spawn_egg.entity.{NS}:zumbi.name": "Spawn Kingdom Zombie"}}
    for P in (BP, RP):
        for l, t in T.items():
            os.makedirs(P + "/texts", exist_ok=True); open(f"{P}/texts/{l}.lang", "w", encoding="utf-8").write("\n".join(f"{k}={v}" for k, v in t.items()) + "\n")
        grava(P + "/texts/languages.json", ["pt_BR", "en_US"])
def tudo(): zumbi(); rastro(); item(); manifestos(); textos()
