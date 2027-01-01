"""Gera tudo do Besouro-Serra. Uso: python3 pacote.py  →  node icones.js  →  python3 pacote.py fecha"""
import sys, zipfile
from base import *
if sys.argv[1:] == ["fecha"]:
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for b in (BP, RP):
            for pasta, _, aq in sorted(os.walk(b)):
                for a in sorted(aq): p = os.path.join(pasta, a); i = zipfile.ZipInfo(os.path.relpath(p, RAIZ), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(p, "rb").read())
    print(os.path.relpath(SAIDA, RAIZ), os.path.getsize(SAIDA)); sys.exit()
from heroi import HEROI, A
import anima, criaturas as K, sons
for d in (RP + "/entity", RP + "/attachables", RP + "/particles", RP + "/models", BP + "/items", BP + "/entities", BP + "/recipes", BP + "/spawn_rules", BP + "/loot_tables"): shutil.rmtree(d, ignore_errors=True)
[m.salva() for m in [*HEROI.values(), *K.C.values()]]; A.salva(); K.B.salva(); anima.modelo(HEROI); anima.salva(); sons.salva()
I = lambda n: f"{N}:{n}"; AN = lambda n: f"animation.{N}.{n}"; TX = f"textures/{N}/"
# ---------------------------------------------------------------- manifestos
U = lambda n: f"b350a25e-77aa-4c1d-8e0b-5e44a70000{n:02d}"; MIN = [1, 26, 51]
desc = "Vista o motor, puxe a corda e vire um besouro blindado com serras que giram de verdade. Mod original, com pactos do folclore brasileiro. Por @0neajx"
def manifesto(raiz, u, mods, dep): grava(raiz + "/manifest.json", {"format_version": 2, "header": {"name": "Besouro-Serra NJ", "description": desc, "uuid": U(u), "version": VERSAO, "min_engine_version": MIN}, "modules": mods, "dependencies": dep, "metadata": {"authors": ["@0neajx"], "product_type": "addon"}})
manifesto(BP, 1, [{"type": "data", "uuid": U(2), "version": VERSAO}, {"type": "script", "language": "javascript", "uuid": U(3), "entry": "scripts/main.js", "version": VERSAO}], [{"uuid": U(4), "version": VERSAO}, {"module_name": "@minecraft/server", "version": "2.10.0"}, {"module_name": "@minecraft/server-ui", "version": "2.2.0"}])
manifesto(RP, 4, [{"type": "resources", "uuid": U(5), "version": VERSAO}], [{"uuid": U(1), "version": VERSAO}])
# ---------------------------------------------------------------- itens
ICONE = {}
def item(n, nome, icone, comp, menu=None): ICONE[f"{N}_{icone}"] = {"textures": f"{TX}itens/{icone}"}; grava(f"{BP}/items/{N}_{n}.json", {"format_version": "1.21.120", "minecraft:item": {"description": {"identifier": I(n), "menu_category": {"category": menu} if menu else {"category": "none"}}, "components": {"minecraft:icon": f"{N}_{icone}", "minecraft:display_name": {"value": nome}, "minecraft:max_stack_size": 1, "minecraft:fire_resistant": {"value": True}, **comp}}})
peito = lambda p: {"minecraft:wearable": {"slot": "slot.armor.chest", "protection": p}}
item("motor", "§3Motor do Ronco", "motor", {**peito(3), "minecraft:rarity": "epic"}, "equipment"); item("orbe", "§6Orbe Motosserra", "orbe", {"minecraft:rarity": "epic", "minecraft:hand_equipped": False}); item("orbe_serra", "§6Orbe Motosserra", "orbe", {"minecraft:rarity": "epic", "minecraft:hand_equipped": False})
NF = {1: ("Mandíbula", 8), 2: ("Patins", 9), 3: ("Carapaça Completa", 12), 4: ("Colosso da Seiva", 16)}
for f, (nm, pr) in NF.items(): item(f"f{f}", f"§6Besouro-Serra: {nm}", "motor", peito(pr)); item(f"f{f}f", f"§6Besouro-Serra: {nm}", "motor", peito(pr))
grava(f"{BP}/recipes/{N}_motor.json", {"format_version": "1.21.0", "minecraft:recipe_shaped": {"description": {"identifier": I("motor")}, "tags": ["crafting_table"], "pattern": ["crc", "fpf", "cmc"], "key": {"c": {"item": "minecraft:copper_ingot"}, "r": {"item": "minecraft:redstone"}, "f": {"item": "minecraft:iron_ingot"}, "p": {"item": "minecraft:piston"}, "m": {"item": "minecraft:honeycomb"}}, "unlock": [{"item": "minecraft:copper_ingot"}], "result": {"item": I("motor")}}})
RC = f"controller.render.{N}"
def acopla(n, geo, anims, animate, setup="v.chest_layer_visible=0.0;"): grava(f"{RP}/attachables/{N}_{n}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": I(n), "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": TX + "heroi", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{N}.{geo}"}, "animations": {k: AN(v) for k, v in anims.items()}, "scripts": {"animate": animate, **({"parent_setup": setup} if setup else {})}, "render_controllers": [RC]}}})
PRI, TER = "c.is_first_person", "!c.is_first_person"
acopla("motor", "motor", {"a": "motor", "some": "some"}, ["a", {"some": PRI}])
for f in NF:
    for x in ("", "f"): acopla(f"f{f}{x}", f"forma{f}", {"a": f"m{f}{x}", "some": "some"}, [{"a": TER}, {"some": PRI}])
acopla("orbe", "orbe", {"a": "orbe", "p": "orbe1", "t": "orbe3"}, ["a", {"p": PRI}, {"t": TER}], None); acopla("orbe_serra", "braco1p", {"a": "braco1p", "some": "some"}, [{"a": PRI}, {"some": TER}], None)
grava(f"{RP}/render_controllers/{N}.render_controllers.json", {"format_version": "1.10.0", "render_controllers": {RC: {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]},
    RC + ".cena": {"arrays": {"geometries": {"Array.g": [f"Geometry.g{f}" for f in NF]}}, "geometry": f"Array.g[q.property('{N}:forma')-1]", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
# ---------------------------------------------------------------- entidades: parte visual
def cliente(n, anims, animate, tex="bichos", geo=None, rc=RC, **x): grava(f"{RP}/entity/{N}_{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": I(n), "materials": {"default": "entity_emissive_alpha"}, "textures": {"default": TX + tex}, "geometry": geo or {"default": f"geometry.{N}.{n}"}, "animations": {k: (AN(v) if not v.startswith("controller") else v) for k, v in anims.items()}, "scripts": {"animate": animate, **x.pop("scripts", {})}, "render_controllers": [rc], **x}}})
VIS = ["boitata", "mapinguari", "curupira", "iara", "maedoouro", "saci", "elo", "corte"]
ES = {"boitata": 1, "mapinguari": 1.15, "curupira": 1.2, "iara": 1.25, "maedoouro": 1.3, "saci": 1.1}
for v in VIS: cliente(v, {"a": v}, ["a"], scripts={"scale": str(ES.get(v, 1))})
cliente("ponta", {"a": "ponta"}, ["a"])
cliente("cena", {"a": "cena", "g": "giro_cena"}, ["a", "g"], "heroi", {f"g{f}": f"geometry.{N}.forma{f}" for f in NF}, RC + ".cena", scripts={"scale": "0.9375"})
ovo = lambda a, b: {"spawn_egg": {"base_color": a, "overlay_color": b}}
cliente("ronco", {"a": "ronco"}, ["a"], scripts={"scale": "1.1"}); cliente("cupim", {"a": "cupim"}, ["a"], scripts={"scale": "1.15"}, **ovo("#a0542c", "#8a9098")); cliente("vespa", {"a": "vespa"}, ["a"], scripts={"scale": "1.1"}, **ovo("#70407f", "#f6c832"))
for b, c in (("tesoura", ovo("#96ba3c", "#70407f")), ("estaca", ovo("#aa5830", "#f6c832"))):
    cliente(b, {"b": b + "_base", "p": b + "_0", "x": b + "_1", "y": b + "_2", "m": b + "_morre", "c": f"controller.animation.{N}.{b}"}, ["b", "c"], scripts={"scale": "1.1"}, **c)
P = f"q.property('{N}:ato')"
grava(f"{RP}/animation_controllers/{N}.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.{N}.{b}": {"initial_state": "p", "states": {"p": {"animations": ["p"], "transitions": [{"m": "!q.is_alive"}, {"x": f"{P}==1"}, {"y": f"{P}==2"}], "blend_transition": .15}, "x": {"animations": ["x"], "transitions": [{"m": "!q.is_alive"}, {"p": f"{P}==0"}], "blend_transition": .18}, "y": {"animations": ["y"], "transitions": [{"m": "!q.is_alive"}, {"p": f"{P}==0"}], "blend_transition": .18}, "m": {"animations": ["m"]}}} for b in ("tesoura", "estaca")}})
d = json.load(open(f"{RP}/animations/{N}.animation.json")); g = {}; [g.update(HEROI[f].giro(8.3)) for f in NF]
for k in list(g): # o crescimento das serras é por escala; o giro entra por cima sem brigar
    if k.startswith("s") and k[-2:] not in ("_f", "_t", "_n"): g.pop(k)
d["animations"][AN("giro_cena")] = {"loop": True, "bones": g}; grava(f"{RP}/animations/{N}.animation.json", d)
# ---------------------------------------------------------------- entidades: comportamento
def ent(n, comp, props=None, grupos=None, eventos=None, ovo=False, anim=None): grava(f"{BP}/entities/{N}_{n}.json", {"format_version": "1.21.60", "minecraft:entity": {"description": {"identifier": I(n), "is_spawnable": ovo, "is_summonable": True, **({"properties": props} if props else {})}, **({"component_groups": grupos} if grupos else {}), "components": comp, **({"events": eventos} if eventos else {})}})
num = lambda a, b, d=0: {"type": "float", "range": [float(a), float(b)], "default": float(d), "client_sync": True}; inte = lambda a, b, d=0: {"type": "int", "range": [a, b], "default": d, "client_sync": True}
PV = {"ponta": {I("inclina"): num(-180, 180)}, "cena": {I("forma"): inte(1, 4, 1)}, "elo": {I("inclina"): num(-180, 180)}, "corte": {I("inclina"): num(-180, 180), I("tam"): num(0, 4, 1)}}
for v in VIS + ["ponta", "cena"]:
    ent(v, {"minecraft:type_family": {"family": ["njserra_visual", "inanimate"]}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:timer": {"looping": False, "time": 9, "time_down_event": {"event": I("some")}}}, PV.get(v), {I("fim"): {"minecraft:instant_despawn": {}}}, {I("some"): {"add": {"component_groups": [I("fim")]}}})
def bicho(fam, vida, vel, caixa, dano, **x): return {"minecraft:type_family": {"family": fam}, "minecraft:health": {"value": vida, "max": vida}, "minecraft:movement": {"value": vel}, "minecraft:collision_box": {"width": caixa[0], "height": caixa[1]}, "minecraft:attack": {"damage": dano}, "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:nameable": {}, **x}
chao = {"minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True}, "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:can_climb": {}, "minecraft:behavior.float": {"priority": 0}}
olha = {"minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 8}, "minecraft:behavior.random_look_around": {"priority": 9}}
caca = lambda r=24: {"minecraft:behavior.hurt_by_target": {"priority": 1}, "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "within_radius": r, "entity_types": [{"filters": {"any_of": [{"test": "is_family", "subject": "other", "value": "player"}]}, "max_dist": r}]}}
mono = lambda xp: {"minecraft:experience_reward": {"on_death": f"q.last_hit_by_player ? {xp} : 0"}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}}
ent("ronco", {**bicho(["ronco", "njserra_amigo"], 20, .32, (.7, .6), 0), **chao, **olha, "minecraft:tameable": {"probability": 0.0, "tame_items": ["minecraft:honeycomb"]}, "minecraft:is_tamed": {}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:persistent": {}, "minecraft:behavior.follow_owner": {"priority": 3, "speed_multiplier": 1.25, "start_distance": 6, "stop_distance": 2.5}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": .7}})
dr = {"minecraft:despawn": {"despawn_from_distance": {}}}
ent("cupim", {**bicho(["monster", "njserra_praga", "mob"], 18, .27, (1, .7), 3), **chao, **olha, **caca(), **mono(5), **dr, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.15, "track_target": True}, "minecraft:behavior.random_stroll": {"priority": 7}, "minecraft:loot": {"table": f"loot_tables/{N}/praga.json"}}, ovo=True)
ent("vespa", {**bicho(["monster", "njserra_praga", "mob"], 14, .28, (.8, .8), 4), **olha, **caca(28), **mono(7), **dr, "minecraft:physics": {"has_gravity": False}, "minecraft:flying_speed": {"value": .3}, "minecraft:can_fly": {}, "minecraft:navigation.hover": {"can_path_over_water": True, "can_path_from_air": True, "avoid_damage_blocks": True}, "minecraft:movement.hover": {}, "minecraft:jump.static": {}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.4, "track_target": True}, "minecraft:behavior.random_hover": {"priority": 6, "xz_dist": 8, "y_dist": 4, "hover_height": [1, 4]}, "minecraft:loot": {"table": f"loot_tables/{N}/praga.json"}}, ovo=True)
for b, nome, vd, vl, cx, am in (("tesoura", "Dona Tesoura", 220, .31, (1.6, 3.2), 24), ("estaca", "Bate-Estaca", 320, .22, (2.2, 3.6), 24)):
    ent(b, {**bicho(["monster", "njserra_chefe", "mob"], vd, vl, cx, 2), **chao, **olha, **caca(40), **mono(60), "minecraft:persistent": {}, "minecraft:boss": {"should_darken_sky": False, "hud_range": 40, "name": nome}, "minecraft:knockback_resistance": {"value": .92}, "minecraft:variable_max_auto_step": {"base_value": 1.1}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True, "cooldown_time": 4}, "minecraft:behavior.random_stroll": {"priority": 7}, "minecraft:loot": {"table": f"loot_tables/{N}/chefe.json"}}, {I("ato"): inte(0, 2)}, ovo=True)
cai = lambda n, a, b, w=1: {"type": "item", "name": n, "weight": w, "functions": [{"function": "set_count", "count": {"min": a, "max": b}}]}
grava(f"{BP}/loot_tables/{N}/praga.json", {"pools": [{"rolls": 1, "entries": [cai("minecraft:iron_nugget", 1, 4, 3), cai("minecraft:copper_ingot", 1, 2, 2), cai("minecraft:redstone", 1, 2)]}]}); grava(f"{BP}/loot_tables/{N}/chefe.json", {"pools": [{"rolls": 1, "entries": [cai("minecraft:diamond", 3, 6)]}, {"rolls": 1, "entries": [cai("minecraft:iron_ingot", 8, 16)]}, {"rolls": 1, "entries": [cai("minecraft:golden_apple", 1, 2)]}]})
for n, w, h in (("cupim", 45, (2, 4)), ("vespa", 16, (1, 1))): grava(f"{BP}/spawn_rules/{N}_{n}.json", {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": I(n), "population_control": "monster"}, "conditions": [{"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": True}, "minecraft:difficulty_filter": {"min": "easy", "max": "hard"}, "minecraft:weight": {"default": w}, "minecraft:herd": {"min_size": h[0], "max_size": h[1]}, "minecraft:density_limit": {"surface": 4}, "minecraft:biome_filter": {"test": "has_biome_tag", "operator": "==", "value": "monster"}}]}})
# ---------------------------------------------------------------- partículas
S = 32; y, x = np.mgrid[:S, :S]; r = np.hypot(x - 15.5, y - 15.5) / 15.5; E = {}
def chapa(n, a, c=255): im = np.zeros((S, S, 4)); im[..., :3] = c if np.isscalar(c) else c[..., None]; im[..., 3] = a.clip(0, 1) * 255; p = f"{RP}/textures/{N}/p_{n}.png"; Image.fromarray(im.astype("uint8")).save(p, optimize=True)
chapa("luz", (1 - r).clip(0) ** 1.6); chapa("risco", ((1 - abs(x - 15.5) / 3.2).clip(0) * (1 - abs(y - 15.5) / 15.5).clip(0)) ** .8); chapa("anel", np.exp(-((r - .82) / .09) ** 2)); u, v = x // 4, y // 4; chapa("gota", (np.hypot(u - 3.5, v - 3.5) < 3.3) * 1., 150 + 105 * (np.hypot(u - 2.4, v - 2.4) < 1.7)); chapa("fumo", (np.hypot(u - 3.5, v - 3.5) < 3.6) * (.5 + .4 * ((u * 3 + v * 5) % 4 < 2)), 190 + 50 * ((u + v) % 2))
def part(n, tex, mat, qtd, vida, tam, vel, ac=(0, 0, 0), arr=0, forma=None, ori="rotate_xyz", cor="v.r", a="1-v.particle_age/v.particle_lifetime", giro=0, colide=False, lit=False):
    c = {"minecraft:emitter_rate_instant": {"num_particles": qtd}, "minecraft:emitter_lifetime_once": {"active_time": .05}, **(forma or {"minecraft:emitter_shape_sphere": {"radius": "v.raio", "direction": "outwards"}}), "minecraft:particle_lifetime_expression": {"max_lifetime": vida}, "minecraft:particle_initial_speed": vel, "minecraft:particle_motion_dynamic": {"linear_acceleration": list(ac), "linear_drag_coefficient": arr},
         "minecraft:particle_appearance_billboard": {"size": tam, "facing_camera_mode": ori, "uv": {"texture_width": S, "texture_height": S, "uv": [0, 0], "uv_size": [S, S]}}, "minecraft:particle_appearance_tinting": {"color": ["v.r", "v.g", "v.b", a]}}
    if giro: c["minecraft:particle_initial_spin"] = {"rotation": "math.random(0,360)", "rotation_rate": f"math.random(-{giro},{giro})"}
    if colide: c["minecraft:particle_motion_collision"] = {"collision_drag": 6, "coefficient_of_restitution": .25, "collision_radius": .05}
    if lit: c["minecraft:particle_appearance_lighting"] = {}
    grava(f"{RP}/particles/{N}_{n}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": I(n), "basic_render_parameters": {"material": mat, "texture": TX + "p_" + tex}}, "components": c}})
V = "(1-v.particle_age/v.particle_lifetime)"
part("fagulha", "risco", "particles_add", "v.n", "math.random(.2,.55)", [f".035*{V}+.008", f".2*{V}+.03"], "math.random(4,11)", (0, -16, 0), .6, ori="direction_y", a=V)
part("gota", "gota", "particles_alpha", "v.n", "math.random(.5,1.1)", [f".09*{V}+.03"] * 2, "math.random(2,6)", (0, -15, 0), .8, a="1", colide=True)
part("fumo", "fumo", "particles_blend", "v.n", "math.random(.6,1.4)", ["(.12+v.particle_age*.35)"] * 2, "math.random(.4,1.4)", (0, 1.6, 0), 1.2, a=f"{V}*.6", giro=50, lit=True)
part("brilho", "luz", "particles_add", "v.n", "math.random(.35,.9)", [f".16*{V}"] * 2, "math.random(.6,2.4)", (0, 1.2, 0), 1, a=V)
part("clarao", "luz", "particles_add", 1, .22, [f"v.raio*(1.5-{V}*.5)"] * 2, 0, forma={"minecraft:emitter_shape_point": {}}, a=V)
part("onda", "anel", "particles_add", 1, .5, [f"v.raio*(1-{V}*{V})"] * 2, 0, forma={"minecraft:emitter_shape_point": {"offset": [0, .08, 0]}}, ori="emitter_transform_xz", a=V)
part("lasca", "fumo", "particles_alpha", "v.n", "math.random(.5,1)", [".07"] * 2, "math.random(3,8)", (0, -18, 0), .5, a="1", giro=300, colide=True, lit=True)
# ---------------------------------------------------------------- registro de ícones
ICO = ["motor", "orbe", "g_investida", "g_giro", "g_aereo", "g_pesado", "g_corrente", "g_bebe", "g_finaliza", "p_boitata", "p_mapinguari", "p_curupira", "p_iara", "p_maedoouro", "p_saci", "b_ronco", "b_tesoura", "b_estaca", "f1", "f2", "f3", "f4"]
grava(RP + "/textures/item_texture.json", {"resource_pack_name": "besouroserra", "texture_name": "atlas.items", "texture_data": ICONE})
nomes = {"ronco": "Ronco", "cupim": "Cupim de Ferro", "vespa": "Vespa-Broca", "tesoura": "Dona Tesoura", "estaca": "Bate-Estaca"}
lang = "".join(f"entity.{I(k)}.name={v}\nitem.spawn_egg.entity.{I(k)}.name=Gerar {v}\n" for k, v in nomes.items()); os.makedirs(RP + "/texts", exist_ok=True); [open(f"{RP}/texts/{l}.lang", "w", encoding="utf-8").write(lang) for l in ("pt_BR", "en_US")]; grava(RP + "/texts/languages.json", ["en_US", "pt_BR"])
print("ok", len(anima.AN), "animações")
