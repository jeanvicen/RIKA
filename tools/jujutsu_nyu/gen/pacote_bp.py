"""Behavior pack: itens, blocos, entidades, spawn, receitas e manifesto (os scripts moram em ../scripts)."""
import os, shutil
from base import BP, RP, VERSAO, salvar
from dados import *
from pacote_rp import nomes_itens, uid, BLOCOS

F = '1.21.90'


def item(ident, cat='items', grupo=None, cria=True, comp=None):
    c = {'minecraft:icon': 'nyu_' + ident, 'minecraft:display_name': {'value': f'item.nyu:{ident}'}, **(comp or {})}
    d = {'identifier': 'nyu:' + ident, 'menu_category': {'category': cat if cria else 'none', **({'group': grupo} if grupo else {})}}
    salvar(f'{BP}/items/{ident}.json', {'format_version': F, 'minecraft:item': {'description': d, 'components': c}})


def itens():
    um = {'minecraft:max_stack_size': 1}
    for c in CLAS:
        item('orbe_' + c, cria=False, comp={**um, 'minecraft:hand_equipped': False, 'minecraft:interact_button': 'Usar poder', 'minecraft:rarity': 'epic', 'minecraft:can_destroy_in_creative': False})
    for a, (_, dano) in ARMAS.items():
        item(a, 'equipment', comp={**um, 'minecraft:hand_equipped': True, 'minecraft:damage': dano, 'minecraft:interact_button': 'Usar técnica', 'minecraft:rarity': 'rare', 'minecraft:enchantable': {'slot': 'sword', 'value': 14}, 'minecraft:can_destroy_in_creative': False})
    for r in ROUPAS:
        for p, (_, slot, prot) in PECAS.items():
            item(f'{r}_{p}', 'equipment', comp={**um, 'minecraft:wearable': {'slot': 'slot.armor.' + slot, 'protection': prot}, 'minecraft:enchantable': {'slot': {'chest': 'armor_torso', 'legs': 'armor_legs', 'feet': 'armor_feet'}[slot], 'value': 14}})
    for i in range(5):
        item(f'migu_{i}', 'equipment', cria=i == 0, comp={**um, 'minecraft:wearable': {'slot': 'slot.armor.head', 'protection': 8}, 'minecraft:rarity': 'epic', 'minecraft:fire_resistant': {'value': True}})
    for c, (_, f, s) in COMIDAS.items():
        item(c, comp={'minecraft:max_stack_size': 32, 'minecraft:food': {'nutrition': f, 'saturation_modifier': s, 'can_always_eat': True}, 'minecraft:use_modifiers': {'use_duration': 1.4, 'movement_modifier': .4}, 'minecraft:use_animation': 'drink' if c == 'cha_petala' else 'eat'})
    item('pergaminho', comp={**um, 'minecraft:interact_button': 'Abrir', 'minecraft:rarity': 'rare'})
    item('faixa', comp={'minecraft:max_stack_size': 32})
    item('frasco_sangue', comp={'minecraft:max_stack_size': 16, 'minecraft:interact_button': 'Beber', 'minecraft:rarity': 'epic'})
    item('brasa_ancestral', comp={'minecraft:max_stack_size': 20, 'minecraft:interact_button': 'Engolir', 'minecraft:rarity': 'epic', 'minecraft:fire_resistant': {'value': True}})
    item('ovo_larva', comp={'minecraft:max_stack_size': 16, 'minecraft:interact_button': 'Arremessar'})
    item('coracao_vivo', comp={**um, 'minecraft:interact_button': 'Plantar', 'minecraft:rarity': 'epic'})
    item('cadeira_rodas', comp={**um, 'minecraft:interact_button': 'Colocar'})
    item('nucleo', comp={'minecraft:max_stack_size': 64, 'minecraft:interact_button': 'Absorver'})
    item('petala_eterna', comp={'minecraft:max_stack_size': 64})


def blocos():
    piso = lambda b: b in ('espelho',) or b.startswith('piso_')
    for b in BLOCOS:
        g = piso(b); mi = {'texture': 'nyu_' + b, 'render_method': 'blend' if g else 'opaque', 'ambient_occlusion': not g, 'face_dimming': not g}
        c = {'minecraft:display_name': f'tile.nyu:{b}.name', 'minecraft:geometry': 'geometry.nyu.piso' if g else 'minecraft:geometry.full_block', 'minecraft:material_instances': {'*': mi}, 'minecraft:light_dampening': 0 if g else 15}
        if g: c |= {'minecraft:light_emission': 13, 'minecraft:destructible_by_mining': False, 'minecraft:destructible_by_explosion': False, 'minecraft:friction': .4, 'minecraft:map_color': '#ffffff'}
        else: c |= {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1.2 if b not in ('relva_sakura', 'carne') else .6}, 'minecraft:light_emission': 13 if b == 'relva_sakura' else 4 if b == 'carne' else 0}
        salvar(f'{BP}/blocks/{b}.json', {'format_version': F, 'minecraft:block': {'description': {'identifier': 'nyu:' + b, 'menu_category': {'category': 'construction'}}, 'components': c}})
    salvar(f'{RP}/models/blocks/piso.geo.json', {'format_version': '1.21.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.nyu.piso', 'texture_width': 64, 'texture_height': 64, 'visible_bounds_width': 2, 'visible_bounds_height': 2, 'visible_bounds_offset': [0, .5, 0]},
        'bones': [{'name': 'piso', 'pivot': [0, 0, 0], 'cubes': [{'origin': [-8, 0, -8], 'size': [16, 16, 16], 'uv': {'up': {'uv': [0, 0], 'uv_size': [64, 64]}}}]}]}]})


def ent(ident, comp, props=None, grupos=None, eventos=None, spawn=False, dono=True):
    d = {'identifier': 'nyu:' + ident, 'is_spawnable': spawn, 'is_summonable': True, 'is_experimental': False} if False else {'identifier': 'nyu:' + ident, 'is_spawnable': spawn, 'is_summonable': True}
    if props: d['properties'] = props
    e = {'description': d, 'components': comp}
    if grupos: e['component_groups'] = grupos
    if eventos: e['events'] = eventos
    salvar(f'{BP}/entities/{ident}.json', {'format_version': '1.21.60', 'minecraft:entity': e})


SEMDANO = {'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]}, 'minecraft:knockback_resistance': {'value': 1, 'max': 1}, 'minecraft:fire_immune': {}, 'minecraft:health': {'value': 100, 'max': 100}}
IMOVEL = {**SEMDANO, 'minecraft:physics': {'has_gravity': False, 'has_collision': False}, 'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False}, 'minecraft:persistent': {}}


def maldicao(n, vida, dano, vel, caixa, *, alcance=1.6, voa=False, agua=False, passo=.6, empurra=.0, raio=28):
    cl = MALDICOES.get(n, ALIADOS.get(n)); classe = MALDICOES[n][1] if n in MALDICOES else 'X'
    fam = ['nyu_criatura'] + (['monster', 'mob', 'nyu_maldicao', 'nyu_' + n] if n in MALDICOES else ['mob', 'nyu_' + n])
    c = {'minecraft:type_family': {'family': fam}, 'minecraft:health': {'value': vida, 'max': vida}, 'minecraft:attack': {'damage': dano}, 'minecraft:movement': {'value': vel}, 'minecraft:collision_box': {'width': caixa[0], 'height': caixa[1]},
         'minecraft:knockback_resistance': {'value': empurra}, 'minecraft:physics': {}, 'minecraft:pushable': {'is_pushable': empurra < .6, 'is_pushable_by_piston': True}, 'minecraft:follow_range': {'value': raio + 8, 'max': raio + 8}, 'minecraft:variable_max_auto_step': {'base_value': passo + .5, 'jump_prevented_value': passo},
         'minecraft:tameable': {'probability': 1.0, 'tame_items': []}, 'minecraft:nameable': {}, 'minecraft:breathable': {'total_supply': 15, 'suffocate_time': 0, 'breathes_water': True, 'breathes_air': True}, 'minecraft:conditional_bandwidth_optimization': {},
         'minecraft:behavior.follow_owner': {'priority': 4, 'speed_multiplier': 1.3, 'start_distance': 8, 'stop_distance': 3}, 'minecraft:behavior.random_look_around': {'priority': 9}, 'minecraft:behavior.look_at_player': {'priority': 8, 'look_distance': 12},
         'minecraft:behavior.melee_box_attack': {'priority': 2, 'speed_multiplier': 1.35, 'track_target': True, 'horizontal_reach': alcance}, 'minecraft:behavior.owner_hurt_target': {'priority': 1}, 'minecraft:behavior.owner_hurt_by_target': {'priority': 1}}
    c.pop('minecraft:variable_max_auto_step') if passo < .7 else None
    if empurra >= .8: c['minecraft:damage_sensor'] = {'triggers': [{'cause': 'fall', 'deals_damage': 'no'}, {'cause': 'suffocation', 'deals_damage': 'no'}]}
    if classe in 'SZ': c['minecraft:boss'] = {'hud_range': 48, 'name': cl[0], 'should_darken_sky': classe == 'Z'}
    if voa:
        c |= {'minecraft:can_fly': {}, 'minecraft:flying_speed': {'value': vel * .6}, 'minecraft:movement.fly': {'max_turn': 30, 'start_speed': .1, 'speed_when_turning': .2} if False else {}, 'minecraft:navigation.fly': {'can_path_over_water': True, 'can_path_from_air': True}, 'minecraft:behavior.random_fly': {'priority': 7, 'xz_dist': 8, 'y_dist': 1, 'y_offset': 0, 'speed_multiplier': 1.0, 'can_land_on_trees': False}, 'minecraft:physics': {'has_gravity': False}}
    elif agua:
        c |= {'minecraft:movement.generic': {}, 'minecraft:underwater_movement': {'value': vel * .5}, 'minecraft:navigation.generic': {'is_amphibious': True, 'can_path_over_water': False, 'can_swim': True, 'can_walk': True, 'can_sink': False, 'avoid_sun': False}, 'minecraft:behavior.random_swim': {'priority': 6, 'xz_dist': 16, 'y_dist': 4, 'interval': 0}, 'minecraft:behavior.random_stroll': {'priority': 7}}
    else:
        c |= {'minecraft:movement.basic': {}, 'minecraft:jump.static': {}, 'minecraft:navigation.walk': {'can_path_over_water': True, 'avoid_damage_blocks': True, 'can_open_doors': True}, 'minecraft:behavior.float': {'priority': 0}, 'minecraft:behavior.random_stroll': {'priority': 7, 'speed_multiplier': .8}}
    livre = {'all_of': [{'test': 'is_family', 'subject': 'other', 'value': 'player'}, {'test': 'has_tag', 'subject': 'other', 'operator': 'not', 'value': 'nyu_rei'}, {'test': 'has_tag', 'subject': 'other', 'operator': 'not', 'value': 'nyu_servo'}]}
    vil = {'any_of': [{'test': 'is_family', 'subject': 'other', 'value': v} for v in ('villager', 'irongolem')]}
    alvo = lambda tipos: {'minecraft:behavior.nearest_attackable_target': {'priority': 3, 'must_see': True, 'must_see_forget_duration': 10, 'reselect_targets': True, 'entity_types': tipos}}
    hostil = alvo([{'filters': livre, 'max_dist': raio}, {'filters': vil, 'max_dist': raio * .6}]) | {'minecraft:behavior.hurt_by_target': {'priority': 1}} | ({'minecraft:despawn': {'despawn_from_distance': {'min_distance': 44, 'max_distance': 96}}} if classe in 'CBA' else {'minecraft:persistent': {}})
    aliado = alvo([{'filters': {'all_of': [{'test': 'is_family', 'subject': 'other', 'value': 'monster'}, {'test': 'has_tag', 'subject': 'other', 'operator': 'not', 'value': 'nyu_aliado'}]}, 'max_dist': 20}]) | {'minecraft:persistent': {}}
    guarda = {k: v for k, v in hostil.items() if k != 'minecraft:despawn'} | {'minecraft:persistent': {}}
    ent(n, c, grupos={'nyu:g_hostil': hostil, 'nyu:g_aliado': aliado, 'nyu:g_guarda': guarda}, spawn=n in MALDICOES, eventos={'minecraft:entity_spawned': {'add': {'component_groups': ['nyu:g_hostil' if n in MALDICOES else 'nyu:g_aliado']}}, 'nyu:aliado': {'remove': {'component_groups': ['nyu:g_hostil', 'nyu:g_guarda']}, 'add': {'component_groups': ['nyu:g_aliado']}}, 'nyu:guarda': {'remove': {'component_groups': ['nyu:g_hostil']}, 'add': {'component_groups': ['nyu:g_guarda']}}})


def montaria(n, vida, vel, caixa, assento, passo, salto=None, cam=None, dano=True, forca=0):
    s = {'position': assento, 'lock_rider_rotation': 181}
    if cam: s |= {'third_person_camera_radius': cam, 'camera_relax_distance_smoothing': 2.0}
    c = {'minecraft:type_family': {'family': ['nyu_criatura', 'nyu_montaria', 'inanimate' if not dano else 'mob']}, 'minecraft:health': {'value': vida, 'max': vida}, 'minecraft:movement': {'value': vel}, 'minecraft:collision_box': {'width': caixa[0], 'height': caixa[1]}, 'minecraft:physics': {}, 'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': True},
         'minecraft:knockback_resistance': {'value': 1, 'max': 1}, 'minecraft:rideable': {'seat_count': 1, 'family_types': ['player'], 'interact_text': 'Sentar', 'seats': [s]}, 'minecraft:input_ground_controlled': {}, 'minecraft:movement.basic': {}, 'minecraft:jump.static': {}, 'minecraft:navigation.walk': {}, 'minecraft:variable_max_auto_step': {'base_value': passo, 'controlled_value': passo, 'jump_prevented_value': passo}, 'minecraft:persistent': {}, 'minecraft:fire_immune': {}, 'minecraft:breathable': {'total_supply': 15, 'suffocate_time': 0, 'breathes_water': True, 'breathes_air': True}, 'minecraft:follow_range': {'value': 1, 'max': 1}}
    if salto: c |= {'minecraft:horse.jump_strength': {'value': salto}, 'minecraft:can_power_jump': {}}
    c['minecraft:damage_sensor'] = {'triggers': [{'cause': 'fall', 'deals_damage': 'no'}, {'cause': 'suffocation', 'deals_damage': 'no'}, {'cause': 'drowning', 'deals_damage': 'no'}] if dano else SEMDANO['minecraft:damage_sensor']['triggers']}
    ent(n, c)


def entidades():
    maldicao('pinguelo', 30, 4, .28, (.7, 1.2)); maldicao('larva', 14, 2, .24, (.6, .4)); maldicao('fiapo', 80, 7, .36, (1.4, 1.3), passo=1, alcance=1.8)
    maldicao('carpideira', 200, 9, .26, (.9, 2.7), voa=False, empurra=.4, raio=36); maldicao('garganta', 240, 13, .33, (1.9, 2.2), empurra=.5, passo=1, alcance=2.4, raio=36)
    maldicao('carrilhao', 700, 20, .24, (2.6, 5.2), empurra=1, passo=1.6, alcance=3.4, raio=44); maldicao('afogado', 600, 17, .3, (2.4, 3), agua=True, empurra=.9, passo=1, alcance=3.2, raio=44)
    maldicao('rainha', 2200, 26, .3, (2, 6.6), empurra=1, passo=1.6, alcance=4, raio=56); maldicao('lobo', 70, 8, .38, (.9, 1.3), passo=1)
    montaria('raposa', 600, .42, (3.4, 6), [0, 4.2, -1], 2.1, 1.5, 14); montaria('colosso', 500, .28, (3, 6.6), [0, 4.4, 0], 1.6, 1.0, 12)
    montaria('cadeira', 20, .17, (1, 1.2), [0, .31, 0], 1.05, None, None, dano=False)
    ent('clone', {**SEMDANO, 'minecraft:type_family': {'family': ['nyu_criatura', 'nyu_clone']}, 'minecraft:collision_box': {'width': .6, 'height': 1.9}, 'minecraft:physics': {}, 'minecraft:movement': {'value': .3}, 'minecraft:movement.basic': {}, 'minecraft:navigation.walk': {}, 'minecraft:jump.static': {}, 'minecraft:behavior.random_stroll': {'priority': 5, 'interval': 20}, 'minecraft:nameable': {'always_show': True}})
    cen = {'arvore': (2.4, 12), 'santuario': (.1, .1), 'coracao': (1.4, 1.9), 'membro': (.3, .3), 'armila': (.1, .1), 'tear': (.1, .1), 'mascarao': (.1, .1), 'sinao': (.1, .1), 'livro': (.1, .1), 'forja': (.1, .1), 'bambu': (.1, .1), 'lanternas': (.1, .1), 'lotus': (.1, .1)}
    for n, (w, h) in cen.items():
        c = {**IMOVEL, 'minecraft:type_family': {'family': ['nyu_cenario', 'inanimate']}, 'minecraft:collision_box': {'width': w, 'height': h}}
        if n == 'coracao': c = {'minecraft:type_family': {'family': ['nyu_criatura', 'nyu_coracao', 'mob']}, 'minecraft:collision_box': {'width': w, 'height': h}, 'minecraft:health': {'value': 300, 'max': 300}, 'minecraft:knockback_resistance': {'value': 1, 'max': 1}, 'minecraft:physics': {}, 'minecraft:persistent': {}, 'minecraft:fire_immune': {}, 'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False}}
        if n == 'membro': c['minecraft:physics'] = {}
        ent(n, c)
    ent('trono', {**IMOVEL, 'minecraft:type_family': {'family': ['nyu_cenario', 'inanimate']}, 'minecraft:collision_box': {'width': 3, 'height': 3}, 'minecraft:rideable': {'seat_count': 1, 'family_types': ['player'], 'interact_text': 'Sentar no Trono', 'seats': [{'position': [0, 1.7, .1], 'lock_rider_rotation': 90}]}})
    f = lambda a, b, d: {'type': 'float', 'range': [a, b], 'default': d, 'client_sync': True}
    for n in ('fx_corte', 'fx_esfera', 'fx_onda', 'fx_pilar'):
        ent(n, {**IMOVEL, 'minecraft:type_family': {'family': ['nyu_fx', 'inanimate']}, 'minecraft:collision_box': {'width': .1, 'height': .1}, 'minecraft:transient': {}}, props={'nyu:r': f(0., 1., 1.), 'nyu:g': f(0., 1., 1.), 'nyu:b': f(0., 1., 1.), 'nyu:escala': f(.05, 12., 1.)})
        import json; p = f'{BP}/entities/{n}.json'; d = json.load(open(p)); d['minecraft:entity']['components'].pop('minecraft:persistent'); salvar(p, d)
    ent('ceu', {**IMOVEL, 'minecraft:type_family': {'family': ['nyu_fx', 'inanimate']}, 'minecraft:collision_box': {'width': .1, 'height': .1}}, props={'nyu:tipo': {'type': 'int', 'range': [0, 13], 'default': 0, 'client_sync': True}})


def spawn():
    def regra(n, peso, cond, lim=3, bando=(1, 2)):
        salvar(f'{BP}/spawn_rules/{n}.json', {'format_version': '1.8.0', 'minecraft:spawn_rules': {'description': {'identifier': 'nyu:' + n, 'population_control': 'monster'}, 'conditions': [{**cond, 'minecraft:weight': {'default': peso}, 'minecraft:herd': {'min_size': bando[0], 'max_size': bando[1]}, 'minecraft:density_limit': {'surface': lim, 'underground': lim}, 'minecraft:difficulty_filter': {'min': 'easy', 'max': 'hard'}}]}})
    terra = {'minecraft:spawns_on_surface': {}, 'minecraft:spawns_underground': {}, 'minecraft:brightness_filter': {'min': 0, 'max': 7, 'adjust_for_weather': True}, 'minecraft:biome_filter': {'test': 'has_biome_tag', 'operator': '==', 'value': 'overworld'}}
    regra('pinguelo', 40, terra, 4, (1, 3)); regra('larva', 18, terra, 4, (2, 4)); regra('fiapo', 22, terra, 2, (1, 2)); regra('carpideira', 7, terra, 1, (1, 1)); regra('garganta', 7, terra, 1, (1, 1))
    regra('afogado', 2, {'minecraft:spawns_underwater': {}, 'minecraft:spawns_on_surface': {}, 'minecraft:brightness_filter': {'min': 0, 'max': 12, 'adjust_for_weather': False}, 'minecraft:biome_filter': {'test': 'has_biome_tag', 'operator': '==', 'value': 'ocean'}}, 1, (1, 1))


def receitas():
    def r(n, padrao, chave, saida, q=1):
        salvar(f'{BP}/recipes/{n}.json', {'format_version': '1.20.10', 'minecraft:recipe_shaped': {'description': {'identifier': 'nyu:' + n}, 'tags': ['crafting_table'], 'pattern': padrao, 'key': {k: ({'tag': v[1:]} if v[0] == '#' else {'item': v}) for k, v in chave.items()}, 'unlock': {'context': 'AlwaysUnlocked'}, 'result': {'item': 'nyu:' + saida, 'count': q}}})
    m = lambda x: 'minecraft:' + x; N = 'nyu:nucleo'; P = 'nyu:petala_eterna'
    r('faixa', ['LLL', ' P '], {'L': '#minecraft:wool', 'P': m('paper')}, 'faixa', 6); r('cadeira', ['F F', 'FLF', 'O O'], {'F': m('iron_ingot'), 'L': '#minecraft:wool', 'O': m('leather')}, 'cadeira_rodas')
    r('petala', ['FFF', 'FNF', 'FFF'], {'F': m('cherry_leaves'), 'N': N}, 'petala_eterna', 4)
    r('mochi', ['PA', 'TT'], {'P': m('pink_petals'), 'A': m('sugar'), 'T': m('wheat')}, 'mochi_sakura', 3); r('onigiri', [' T ', 'TNT', ' K '], {'T': m('wheat'), 'N': N, 'K': m('dried_kelp')}, 'onigiri_energia', 3); r('lamen', ['BTO', ' V '], {'B': m('beetroot'), 'T': m('wheat'), 'O': m('egg'), 'V': m('bowl')}, 'lamen_vermelho'); r('cha', ['P', 'B'], {'P': m('pink_petals'), 'B': m('glass_bottle')}, 'cha_petala'); r('espetinho', ['  C', ' N ', 'G  '], {'C': m('beef'), 'N': N, 'G': m('stick')}, 'espetinho', 2)
    esp = {'katana_florada': P, 'katana_eclipse': m('gold_ingot'), 'katana_mare': m('prismarine_shard'), 'katana_brasa': m('blaze_rod'), 'katana_geada': m('packed_ice'), 'katana_trovoada': m('copper_ingot')}
    for k, v in esp.items(): r(k, ['  D', ' E ', 'N  '], {'D': m('diamond'), 'E': v, 'N': N}, k)
    r('odachi', [' BB', ' DB', 'N  '], {'B': m('bone_block'), 'D': m('diamond'), 'N': N}, 'odachi_ossada'); r('foice', ['DDD', '  N', '  G'], {'D': m('diamond'), 'N': N, 'G': m('stick')}, 'foice_lua'); r('lanca', ['  D', ' S ', 'N  '], {'D': m('diamond'), 'S': m('bell'), 'N': N}, 'lanca_sino'); r('adaga', ['A', 'D', 'N'], {'A': m('amethyst_shard'), 'D': m('diamond'), 'N': N}, 'adaga_furaveu')
    L = {'lua': m('blue_wool'), 'sakura': m('pink_wool'), 'andarilho': m('green_wool'), 'rubro': m('red_wool')}
    for k, l in L.items(): r(k + '_peito', ['L L', 'LNL', 'LLL'], {'L': l, 'N': N}, k + '_peito'); r(k + '_calca', ['LLL', 'LNL', 'L L'], {'L': l, 'N': N}, k + '_calca'); r(k + '_bota', ['L L', 'GNG'], {'L': l, 'G': m('stick'), 'N': N}, k + '_bota')


def manifesto():
    salvar(f'{BP}/manifest.json', {'format_version': 2, 'header': {'name': 'pack.name', 'description': 'pack.description', 'uuid': uid('bp'), 'version': VERSAO, 'min_engine_version': [1, 26, 51]}, 'modules': [{'type': 'data', 'uuid': uid('bp-mod'), 'version': VERSAO}, {'type': 'script', 'language': 'javascript', 'uuid': uid('bp-js'), 'entry': 'scripts/main.js', 'version': VERSAO}],
        'metadata': {'authors': ['@0neajx'], 'product_type': 'addon'}, 'dependencies': [{'uuid': uid('rp'), 'version': VERSAO}, {'module_name': '@minecraft/server', 'version': '2.10.0'}, {'module_name': '@minecraft/server-ui', 'version': '2.2.0'}]})
    for l in ('pt_BR', 'en_US', 'pt_PT'):
        os.makedirs(f'{BP}/texts', exist_ok=True); open(f'{BP}/texts/{l}.lang', 'w', encoding='utf-8').write('pack.name=Jujutsu Nyu\npack.description=O universo do Rei Nyu · créditos @0neajx\n')
    salvar(f'{BP}/texts/languages.json', ['en_US', 'pt_BR', 'pt_PT']); shutil.copy(f'{RP}/pack_icon.png', f'{BP}/pack_icon.png')


def tudo():
    for d in ('items', 'blocks', 'entities', 'spawn_rules', 'recipes'): shutil.rmtree(f'{BP}/{d}', ignore_errors=True)
    itens(); blocos(); entidades(); spawn(); receitas(); manifesto()


if __name__ == '__main__':
    tudo()
