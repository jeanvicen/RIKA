"""Behavior pack: entidades, itens, manifestos, textos, capa e dados das armas para o script."""
from base import *
import armas, arte, roupas
from PIL import Image, ImageDraw
VER = [1, 1, 0]; MIN = [1, 26, 51]
U = dict(bh="83e23a3b-6c30-46dc-92d6-ddee2d4ce8b4", bd="e6b6ab61-2a50-43a7-a9e2-a7f6edab3bd4", bs="5ed3c6ec-1ff7-42ce-bdd2-1cbaaf0f6d31", rh="0b5a9f39-77b5-4a62-8f49-44e5b2b2c3b9", rr="f19d6d52-9a0b-43cf-8d5a-b8b2ae5f2cf7")
b = lambda: {"type": "bool", "default": False, "client_sync": True}
i_ = lambda a, z, d=0: {"type": "int", "range": [a, z], "default": d, "client_sync": True}
f_ = lambda a, z, d=0.: {"type": "float", "range": [float(a), float(z)], "default": float(d), "client_sync": True}
def entidade(n, props, extra=None, grupos=None, eventos=None, caixa=(.1, .1), acerto=False):
    c = {"minecraft:type_family": {"family": [NS, "inanimate"]}, "minecraft:collision_box": {"width": caixa[0], "height": caixa[1]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:fire_immune": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_air": True, "breathes_lava": True, "breathes_solids": True},
         "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:knockback_resistance": {"value": 1.0}}
    if not acerto: c["minecraft:custom_hit_test"] = {"hitboxes": [{"width": 0.0, "height": 0.0, "pivot": [0, -200, 0]}]}      # ninguém "mira" sem querer nas armas
    c.update(extra or {})
    e = {"description": {"identifier": f"{NS}:{n}", "is_spawnable": False, "is_summonable": True, "properties": {f"{NS}:{k}": v for k, v in props.items()}}, "components": c}
    if grupos: e["component_groups"] = grupos; e["events"] = eventos
    grava(BP + f"/entities/{n}.json", {"format_version": "1.26.30", "minecraft:entity": e})
def entidades():
    M = 96; mira = lambda: dict(mx=f_(-M, M), my=f_(-M, M, 1), mz=f_(-M, M, 20), alvo=b(), saindo=b(), disparo=i_(0, 1000000))
    entidade("formacao", {"arma": i_(0, 49), **mira(), "feixe": b(), "ritmo": f_(0, 20, 1), "vel": f_(1, 400, 100)})
    entidade("frota", {"camada": i_(0, 19), **mira()}); entidade("cenario", {"saindo": b()}); entidade("semente", {"modo": b()}); entidade("missil", {"queda": f_(.2, 6, 1.5)})
    entidade("katana", {"ativo": b()}, {"minecraft:is_tamed": {}, "minecraft:can_fly": {}, "minecraft:jump.static": {}, "minecraft:movement": {"value": .05}, "minecraft:flying_speed": {"value": .16}, "minecraft:movement.hover": {},
        "minecraft:navigation.hover": {"can_path_over_water": True, "can_path_from_air": True}, "minecraft:body_rotation_always_follows_head": {}, "minecraft:follow_range": {"value": 16, "max": 16}}, {
        f"{NS}:montado": {"minecraft:physics": {"has_gravity": False, "has_collision": True}, "minecraft:collision_box": {"width": 1.3, "height": .6}, "minecraft:rideable": {"seat_count": 1, "family_types": ["player"], "dismount_mode": "on_top_center", "seats": [{"min_rider_count": 0, "max_rider_count": 1, "position": [0., .85, 0.], "third_person_camera_radius": 6., "camera_relax_distance_smoothing": 6.}]},
            "minecraft:free_camera_controlled": {"strafe_speed_modifier": 1., "backwards_movement_modifier": .7}, "minecraft:vertical_movement_action": {"vertical_velocity": .5}, "minecraft:behavior.player_ride_tamed": {"priority": 1}},
        f"{NS}:solto": {"minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:collision_box": {"width": .1, "height": .1}}},
        {f"{NS}:montar": {"remove": {"component_groups": [f"{NS}:solto"]}, "add": {"component_groups": [f"{NS}:montado"]}}, f"{NS}:soltar": {"remove": {"component_groups": [f"{NS}:montado"]}, "add": {"component_groups": [f"{NS}:solto"]}}})
def itens():
    def it(n, nome, comp, cat="equipment"):
        grava(BP + f"/items/{n}.json", {"format_version": "1.26.50", "minecraft:item": {"description": {"identifier": f"{NS}:{n}", "menu_category": {"category": cat}}, "components": {"minecraft:display_name": {"value": nome}, "minecraft:max_stack_size": 1, **comp}}})
    it("katana", "§d§lKatana do Arsenal§r", {"minecraft:icon": f"{NS}_katana", "minecraft:allow_off_hand": True, "minecraft:hand_equipped": True, "minecraft:damage": 15, "minecraft:rarity": "epic", "minecraft:interact_button": "§lPODERES", "minecraft:can_destroy_in_creative": False, "minecraft:enchantable": {"slot": "sword", "value": 22}, "minecraft:tags": {"tags": ["minecraft:is_sword"]}})
    it("cristal", "§b§lCristal de Controle§r", {"minecraft:icon": f"{NS}_cristal", "minecraft:glint": True, "minecraft:hand_equipped": False, "minecraft:interact_button": "§lCRISTAL", "minecraft:can_destroy_in_creative": False}, "none")
    it("gatilho", "§6§lGatilho do Arsenal§r", {"minecraft:icon": f"{NS}_gatilho", "minecraft:hand_equipped": False, "minecraft:interact_button": "§lDISPARAR", "minecraft:use_modifiers": {"use_duration": 3600., "movement_modifier": 1.}, "minecraft:can_destroy_in_creative": False}, "none")
    for r in roupas.ROUPAS: it("roupa_" + r[0], "§e§l" + r[1] + "§r", {"minecraft:icon": f"{NS}_roupa_{r[0]}", "minecraft:wearable": {"slot": "slot.armor.chest", "protection": 8}, "minecraft:rarity": "epic"})
    grava(RP + f"/attachables/{NS}_katana.attachable.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{NS}:katana", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": f"textures/entity/{NS}/katana"}, "geometry": {"default": f"geometry.{NS}.katana"},
        "animations": {"primeira": f"animation.{NS}.katana_primeira", "terceira": f"animation.{NS}.katana_terceira"}, "scripts": {"animate": [{"primeira": "c.is_first_person"}, {"terceira": "!c.is_first_person"}]}, "render_controllers": [f"controller.render.{NS}.padrao"]}}})
def manifestos():
    cab = lambda s, u, d: {"name": f"Arsenal Infinito NJ ({s})", "description": d, "uuid": u, "version": VER, "min_engine_version": MIN}; meta = {"authors": ["0neajx"]}
    d = "§650 armas flutuantes, chuva de mísseis, katana voadora, 10 roupas e a Expansão de Domínio: Arsenal Infinito§r\n§7Criado por 0neajx"
    grava(BP + "/manifest.json", {"format_version": 2, "header": cab("BP", U["bh"], d), "modules": [{"type": "data", "uuid": U["bd"], "version": VER}, {"type": "script", "language": "javascript", "uuid": U["bs"], "version": VER, "entry": "scripts/main.js"}],
        "dependencies": [{"uuid": U["rh"], "version": VER}, {"module_name": "@minecraft/server", "version": "2.10.0"}, {"module_name": "@minecraft/server-ui", "version": "2.2.0"}], "metadata": meta})
    grava(RP + "/manifest.json", {"format_version": 2, "header": cab("RP", U["rh"], d), "modules": [{"type": "resources", "uuid": U["rr"], "version": VER}], "metadata": meta})
def textos():
    for P_ in (BP, RP):
        for l in ("pt_BR", "en_US"):
            os.makedirs(P_ + "/texts", exist_ok=True); L = ["pack.name=Arsenal Infinito NJ", "pack.description=Criado por 0neajx"]
            if P_ == RP: L += [f"item.{NS}:katana=Katana do Arsenal", f"item.{NS}:gatilho=Gatilho do Arsenal", f"item.{NS}:cristal=Cristal de Controle"] + [f"item.{NS}:roupa_{r[0]}={r[1]}" for r in roupas.ROUPAS] + [f"entity.{NS}:{e}.name={n}" for e, n in (("formacao", "Arsenal"), ("frota", "Arsenal Infinito"), ("missil", "Chuva de Mísseis"), ("katana", "Katana do Arsenal"), ("cenario", "Domínio"), ("semente", "Domínio"))]
            open(P_ + f"/texts/{l}.lang", "w", encoding="utf-8").write("\n".join(L) + "\n")
        grava(P_ + "/texts/languages.json", ["pt_BR", "en_US"])
def capa():
    im = Image.open(os.path.dirname(os.path.abspath(__file__)) + "/icones/capa.png").convert("RGBA").resize((256, 256), Image.LANCZOS); d = ImageDraw.Draw(im)
    for k in range(5): d.rounded_rectangle([k, k, 255 - k, 255 - k], 14, outline=((255, 200, 90, 255), (255, 200, 90, 255), (120, 80, 30, 255), (20, 16, 40, 255), (120, 210, 255, 160))[k])
    for P_ in (BP, RP): img(P_ + "/pack_icon.png", im)
def dados():
    L = [dict(nome=a[0], desc=a[1], cor=[r(c / 255) for c in arte.BRILHOS[a[3]]], proj=a[4], dano=a[5], cad=a[6], rajada=a[7], area=a[8], vel=a[9], impacto=a[10], efeito=list(a[11]) if a[11] else None) for a in armas.L]
    os.makedirs(BP + "/scripts", exist_ok=True); open(BP + "/scripts/armas.js", "w", encoding="utf-8").write("// Gerado por Arsenal_NJ_tools/pacote.py — mexa em armas.py e gere de novo.\n// dano = por tiro; cad = ticks entre tiros; rajada = tiros por toque; area = raio da explosão; vel = blocos por segundo\nexport const ARMAS = [\n" + "".join("  " + json.dumps(x, ensure_ascii=False) + ",\n" for x in L) + "];\nexport const ROUPAS = " + json.dumps([[f"{NS}:roupa_{q[0]}", q[1]] for q in roupas.ROUPAS], ensure_ascii=False) + ";\n")
def tudo(): entidades(); itens(); manifestos(); textos(); capa(); dados()
