"""KUROKAMI - monta Kurokami_RP, os JSON do Kurokami_BP e o .mcaddon.   uso: python3 montar.py [saida.mcaddon]"""
import json, os, shutil, sys, zipfile
sys.dont_write_bytecode = True
import texturas, modelos, particulas, sons

NS = 'kurokami'
VER = [2, 0, 0]
MOTOR = [1, 26, 30]
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP = os.path.join(RAIZ, 'Kurokami_BP'), os.path.join(RAIZ, 'Kurokami_RP')
U = dict(bp='6f0b1c52-3a0e-4f0a-9c55-7d1e6b8a2f41', bpd='b1d7a3c8-52f4-4c1b-8a69-0e4f9d2c7b36', bps='e27c94d5-8b16-4d3e-a7f2-51c08be6943a',
         rp='4a93e0f7-c6d1-47b8-b2e5-9f1c3d7a6085', rpd='d85b2e61-097f-4e9c-91d4-3ac6f07b1e52')

# id: (nome pt, nome en)
PODERES = dict(purple=('Roxo Vazio', 'Hollow Purple'), shrine=('Santuário Carmesim', 'Crimson Shrine'), fuga=('Fuga', 'Fuga'), ice=('Domínio de Gelo', 'Ice Domain'), path=('Caminho Espacial', 'Spatial Path'),
               supernova=('Supernova', 'Supernova'), singularity=('Singularidade', 'Singularity'), atomic=('Eu Sou Atômico', 'I Am Atomic'), gate=('Portão Silencioso', 'Silent Gate'),
               swords=('Chuva de Espadas', 'Sword Rain'), drill=('Broca de Terra', 'Earth Drill'), cannon=('Canhão de Pedra', 'Stone Cannon'), dominion=('Domínio dos Blocos', 'Block Dominion'))


def grava(cam, obj):
    os.makedirs(os.path.dirname(cam), exist_ok=True)
    with open(cam, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write('\n')


def manifestos():
    desc = 'A katana Kurokami com 13 poderes: Roxo Vazio, Santuário Carmesim, Domínio de Gelo, Fuga, Supernova e mais.\n§7Criado por 0neajx. Poderes inspirados no God Caster, de TheDemonTuan'
    grava(f'{BP}/manifest.json', {'format_version': 2, 'metadata': {'authors': ['0neajx']},
          'header': {'name': 'Kurokami: Deus do Vazio (BP)', 'description': desc, 'uuid': U['bp'], 'version': VER, 'min_engine_version': MOTOR},
          'modules': [{'type': 'data', 'uuid': U['bpd'], 'version': VER}, {'type': 'script', 'language': 'javascript', 'entry': 'scripts/main.js', 'uuid': U['bps'], 'version': VER}],
          'dependencies': [{'uuid': U['rp'], 'version': VER}, {'module_name': '@minecraft/server', 'version': '2.8.0'}, {'module_name': '@minecraft/server-ui', 'version': '2.1.0'}]})
    grava(f'{RP}/manifest.json', {'format_version': 2, 'metadata': {'authors': ['0neajx']},
          'header': {'name': 'Kurokami: Deus do Vazio (RP)', 'description': desc, 'uuid': U['rp'], 'version': VER, 'min_engine_version': MOTOR},
          'modules': [{'type': 'resources', 'uuid': U['rpd'], 'version': VER}], 'dependencies': [{'uuid': U['bp'], 'version': VER}]})


def entidades(nomes):
    fl = lambda a, b, d: {'type': 'float', 'range': [float(a), float(b)], 'default': float(d), 'client_sync': True}
    vfx = {f'{NS}:escala': fl(0, 64, 0), f'{NS}:yaw': fl(-180, 180, 0), f'{NS}:pitch': fl(-90, 90, 0), f'{NS}:roll': fl(-180, 180, 0), f'{NS}:dur': fl(0, 100000, 2),
           f'{NS}:cor': {'type': 'int', 'range': [0, 8], 'default': 0, 'client_sync': True}, f'{NS}:dist': fl(0, 256, 0), f'{NS}:var': {'type': 'int', 'range': [0, 15], 'default': 0, 'client_sync': True}, f'{NS}:fechar': {'type': 'bool', 'default': False, 'client_sync': True}}
    for n in nomes:
        grava(f'{BP}/entities/{n}.json', {'format_version': '1.21.90', 'minecraft:entity': {
            'description': {'identifier': f'{NS}:{n}', 'is_spawnable': False, 'is_summonable': True, 'properties': vfx},
            'components': {
                'minecraft:type_family': {'family': [f'{NS}_vfx', 'inanimate']},
                'minecraft:collision_box': {'width': .1, 'height': .1}, 'minecraft:health': {'value': 1, 'max': 1},
                'minecraft:physics': {'has_gravity': False, 'has_collision': False}, 'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False},
                'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]}, 'minecraft:fire_immune': {},
                'minecraft:knockback_resistance': {'value': 1.0}}}})


def itens():
    ic = {f'{NS}_katana': {'textures': f'textures/items/{NS}/katana'}}
    base = lambda i, comp, cat='equipment': {'format_version': '1.21.90', 'minecraft:item': {'description': {'identifier': f'{NS}:{i}', 'menu_category': {'category': cat}}, 'components': {
        'minecraft:icon': f'{NS}_{i}', 'minecraft:display_name': {'value': f'item.{NS}:{i}.name'}, 'minecraft:max_stack_size': 1, **comp}}}
    grava(f'{BP}/items/katana.json', base('katana', {
        'minecraft:hand_equipped': True, 'minecraft:damage': 35, 'minecraft:rarity': 'epic', 'minecraft:can_destroy_in_creative': False,
        'minecraft:enchantable': {'slot': 'sword', 'value': 22}, 'minecraft:tags': {'tags': ['minecraft:is_sword']},
        'minecraft:use_modifiers': {'use_duration': 3600.0, 'movement_modifier': .6}, 'minecraft:use_animation': 'none'}))
    # selos: seguram e soltam igual a katana, para os gestos valerem no botao tambem
    for k in [*PODERES, 'menu']:
        ic[f'{NS}_selo_{k}'] = {'textures': f'textures/items/{NS}/selo_{k}'}
        grava(f'{BP}/items/selo_{k}.json', base(f'selo_{k}', {'minecraft:rarity': 'rare', 'minecraft:can_destroy_in_creative': False,
              'minecraft:use_modifiers': {'use_duration': .1 if k == 'menu' else 3600.0, 'movement_modifier': 1.0 if k == 'menu' else .6}, 'minecraft:use_animation': 'none'}, 'none'))
    grava(f'{RP}/textures/item_texture.json', {'resource_pack_name': NS, 'texture_name': 'atlas.items', 'texture_data': ic})
    grava(f'{BP}/recipes/katana.json', {'format_version': '1.21.90', 'minecraft:recipe_shaped': {'description': {'identifier': f'{NS}:katana'}, 'tags': ['crafting_table'],
          'pattern': [' E ', 'CNC', ' S '], 'key': {'E': {'item': 'minecraft:ender_eye'}, 'C': {'item': 'minecraft:crying_obsidian'}, 'N': {'item': 'minecraft:nether_star'}, 'S': {'item': 'minecraft:netherite_sword'}},
          'unlock': [{'item': 'minecraft:nether_star'}], 'result': {'item': f'{NS}:katana', 'count': 1}}})


def neblinas():
    for n, (a, b, cor) in dict(gelo=(20, 58, '#7FC4E8'), horizonte=(26, 64, '#020716'), santuario=(24, 74, '#2A0308'), atomico=(34, 84, '#0A0216'), estrela=(44, 96, '#3A0A28')).items():
        d = {'fog_start': float(a), 'fog_end': float(b), 'fog_color': cor, 'render_distance_type': 'fixed'}
        grava(f'{RP}/fogs/fog_{n}.json', {'format_version': '1.16.100', 'minecraft:fog_settings': {'description': {'identifier': f'{NS}:fog_{n}'}, 'distance': {'air': d, 'weather': d}}})


def textos(nomes):
    for lang, i in (('pt_BR', 0), ('en_US', 1)):
        L = [f'item.{NS}:katana.name=' + ('Kurokami: A Katana que Corta as Dimensões', 'Kurokami: The Dimension-Cutting Katana')[i]]
        L += [f'item.{NS}:selo_{k}.name=' + ('Selo: ', 'Seal: ')[i] + v[i] for k, v in {**PODERES, 'menu': ('Menu dos Poderes', 'Power Menu')}.items()]
        L += [f'entity.{NS}:{n}.name=Kurokami' for n in nomes]
        os.makedirs(f'{RP}/texts', exist_ok=True)
        with open(f'{RP}/texts/{lang}.lang', 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
    grava(f'{RP}/texts/languages.json', ['pt_BR', 'en_US'])


def pacote(saida):
    with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for pasta in (BP, RP):
            for r, ds, fs in os.walk(pasta):
                ds.sort()
                for f in sorted(fs):
                    c = os.path.join(r, f); i = zipfile.ZipInfo(os.path.relpath(c, RAIZ).replace(os.sep, '/'), (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
                    z.writestr(i, open(c, 'rb').read())


if __name__ == '__main__':
    shutil.rmtree(RP, ignore_errors=True)
    for d in ('entities', 'items', 'recipes'):
        shutil.rmtree(f'{BP}/{d}', ignore_errors=True)
    texturas.gerar(RP); nomes = modelos.gerar(RP); particulas.gerar(RP); sons.gerar(RP)
    manifestos(); entidades(nomes); itens(); neblinas(); textos(nomes)
    shutil.copy(f'{RP}/pack_icon.png', f'{BP}/pack_icon.png')
    saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'Kurokami-v%d.%d.%d.mcaddon' % tuple(VER))
    pacote(saida); print(saida, os.path.getsize(saida) // 1024, 'KB')
