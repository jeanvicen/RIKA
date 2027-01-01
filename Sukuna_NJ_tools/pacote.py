"""Itens, entidades, roupas, tela da roda, comandos e manifestos."""
import uuid, math, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from base import *
import marcas
NOMES = {'desmantelar': ('f', 'Desmantelar'), 'fatiar': ('c', 'Fatiar'), 'chute': ('6', 'Chute do Abismo'), 'eclipse': ('4', 'Soco do Eclipse'), 'teia': ('d', 'Teia da Ruína'), 'sangue': ('a', 'Sangue Renascido'), 'flecha': ('6', 'Flecha Infernal'), 'trovao': ('b', 'Ira do Trovão'), 'trono': ('4', 'Trono de Ossos'), 'corte': ('5', 'Corte do Fim')}
SEGURA = {'desmantelar': (.6, 'spear'), 'teia': (.25, 'block'), 'flecha': (.35, 'bow'), 'trovao': (.4, 'spear'), 'trono': (.1, 'block'), 'corte': (.25, 'block')}
def item(n, nome, icone, cat='none', **c): grava(f'{BP}/items/{n}.json', {'format_version': '1.20.80', 'minecraft:item': {'description': {'identifier': f'{NS}:{n}', 'menu_category': {'category': cat}}, 'components': {'minecraft:icon': icone, 'minecraft:display_name': {'value': nome}, 'minecraft:max_stack_size': 1, **{f'minecraft:{k}': v for k, v in c.items()}}}})
def usar(mov, anim, dura=3600): return {'food': {'can_always_eat': True, 'nutrition': 0, 'saturation_modifier': 0}, 'use_modifiers': {'use_duration': dura, 'movement_modifier': mov}, 'use_animation': anim}
def desenho(n, f):
    im = Image.new('RGBA', (128, 128)); f(ImageDraw.Draw(im)); b = im.getchannel('A').filter(ImageFilter.MaxFilter(7)); k = Image.new('RGBA', (128, 128), (14, 4, 8, 255)); k.putalpha(b); k.alpha_composite(im); img(f'{RP}/textures/{NS}/itens/{n}.png', k.resize((32, 32), Image.LANCZOS))
def d_dedo(d):  # dedo mumificado: três falanges finas, garra negra e faixas com selos vermelhos
    eixo = [(30, 108, 15), (40, 88, 13), (52, 66, 14), (66, 50, 12), (82, 36, 12), (94, 28, 10)]; pele, som = (132, 84, 104), (88, 48, 70)
    for c, k in ((som, 0), (pele, -3)):
        for (x0, y0, r0), (x1, y1, r1) in zip(eixo, eixo[1:]):
            for t in range(13): u = t / 12; x, y, r = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u + k; d.ellipse((x - r + k, y - r + k, x + r + k, y + r + k), fill=c)
    d.polygon([(84, 30), (96, 18), (124, 6), (106, 36), (94, 42)], fill=(24, 8, 16)); d.polygon([(90, 26), (98, 20), (114, 12), (100, 27)], fill=(150, 30, 52))
    for a, b in ((50, 64), (78, 38)): d.line([(a - 9, b - 9), (a + 10, b + 9)], fill=(60, 28, 46), width=5)
    for k, (x, y) in enumerate(((29, 110), (34, 99), (40, 88), (62, 53))): d.line([(x - 16, y - 9), (x + 16, y + 8)], fill=(232, 222, 198) if k % 2 == 0 else (206, 192, 164), width=10)
    for x, y in ((36, 97), (62, 53)): d.polygon([(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)], fill=(206, 20, 40))
    d.line([(18, 112), (10, 122)], fill=(232, 222, 198), width=6)
def d_lanca(d):
    d.line([(16, 112), (82, 46)], fill=(44, 18, 26), width=9); d.line([(18, 108), (80, 46)], fill=(120, 30, 44), width=3); d.polygon([(74, 54), (86, 28), (116, 10), (100, 42)], fill=(236, 226, 204)); d.polygon([(70, 44), (62, 22), (76, 30), (82, 40)], fill=(220, 206, 180)); d.polygon([(84, 58), (106, 66), (98, 52), (88, 46)], fill=(220, 206, 180)); d.ellipse((68, 42, 90, 62), fill=(226, 178, 70)); d.ellipse((74, 47, 85, 57), fill=(200, 20, 36))
def d_forma(d):
    d.ellipse((34, 34, 94, 100), fill=(196, 140, 112))
    for s in (-1, 1):
        for y, w in ((58, 11), (74, 8)): d.polygon([(64 + s * 6, y + 3), (64 + s * (8 + w * 1.4), y - 5), (64 + s * (8 + w * 1.6), y + 2), (64 + s * 12, y + 7)], fill=(250, 236, 224)); d.ellipse((64 + s * 15 - 3, y - 3, 64 + s * 15 + 3, y + 4), fill=(220, 10, 24))
        for k in range(2): d.line([(64 + s * 28, 84 + k * 14), (64 + s * 52, 66 + k * 24), (64 + s * 56, 40 + k * 44)], fill=(170, 112, 90), width=10)
    d.polygon([(34, 44), (26, 22), (42, 32), (48, 10), (60, 28), (72, 8), (80, 30), (100, 20), (94, 46), (64, 36)], fill=(206, 110, 118)); d.arc((48, 74, 80, 94), 20, 160, fill=(60, 8, 14), width=5)
def itens():
    T = {f'{NS}_poder_{k}': {'textures': f'textures/{NS}/itens/poder_{k}'} for k in NOMES}
    for k, (c, n) in NOMES.items(): item(f'poder_{k}', f'§{c}§l{n}', f'{NS}_poder_{k}', 'equipment', **(usar(*SEGURA[k]) if k in SEGURA else {'cooldown': {'category': f'{NS}:{k}', 'duration': .4}}))
    for n, f in (('dedo', d_dedo), ('lanca', d_lanca), ('forma', d_forma)): desenho(n, f); T[f'{NS}_{n}'] = {'textures': f'textures/{NS}/itens/{n}'}
    item('dedo', '§4§lDedo do Sukuna', f'{NS}_dedo', 'equipment', **{**usar(.5, 'eat', 1.2), 'max_stack_size': 20, 'glint': True}); item('forma', '§4§lForma Verdadeira', f'{NS}_forma', 'equipment', cooldown={'category': f'{NS}:forma', 'duration': 5}); item('lanca', '§6§lLança Rasga-Céu', f'{NS}_lanca', 'equipment', hand_equipped=True, damage=26, cooldown={'category': f'{NS}:lanca', 'duration': .7})
    grava(f'{RP}/textures/item_texture.json', {'resource_pack_name': NS, 'texture_name': 'atlas.items', 'texture_data': T})
    grava(f'{BP}/recipes/dedo.json', {'format_version': '1.20.10', 'minecraft:recipe_shaped': {'description': {'identifier': f'{NS}:dedo'}, 'tags': ['crafting_table'], 'pattern': [' R ', 'OCO', ' B '], 'key': {'R': {'item': 'minecraft:redstone'}, 'O': {'item': 'minecraft:gold_ingot'}, 'C': {'item': 'minecraft:rotten_flesh'}, 'B': {'item': 'minecraft:bone'}}, 'unlock': [{'item': 'minecraft:rotten_flesh'}], 'result': {'item': f'{NS}:dedo', 'count': 1}}})
def vestivel(n, d): grava(f'{RP}/attachables/{n}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {'identifier': f'{NS}:{n}', **d}}})
def roupas():
    lig = fonte('forma_ligacoes'); rc = [f'controller.render.{NS}.padrao']
    for t, nome, tx in (('marcas', '§4Marcas do Rei', 'marcas'), ('forma', '§4Forma Verdadeira', 'forma'), ('yuji', '§cUniforme do Yuji', 'yuji'), ('yujim', '§cUniforme do Yuji', 'yuji')):
        for s in ('chest', 'head', 'legs', 'feet'):
            item(f'{t}_{s}', nome, f'{NS}_dedo', wearable={'slot': f'slot.armor.{s}', 'protection': 0}); d = {'materials': {'default': 'entity_alphatest'}, 'textures': {'default': f'textures/{NS}/{tx}'}, 'geometry': {'default': f'geometry.{NS}.{t}'}, 'render_controllers': rc}
            if t == 'forma': d.update(lig)
            elif t != 'marcas': d.update(animations={'pano': f'animation.{NS}.yuji_pano'}, scripts={'animate': ['pano']})
            vestivel(f'{t}_{s}', d)
    for k in NOMES: vestivel(f'poder_{k}', {'materials': {'default': 'entity_emissive_alpha', 'enchanted': 'entity_emissive_alpha'}, 'textures': {'default': f'textures/{NS}/mao/{k}'}, 'geometry': {'default': f'geometry.{NS}.mao'}, 'animations': {'vida': f'animation.{NS}.mao', 'p1': f'animation.{NS}.mao_primeira', 'p3': f'animation.{NS}.mao_terceira'},
        'scripts': {'initialize': ['v.c=0;', 'v.g=0;', 'v.a=0;'], 'pre_animation': ['v.c=math.clamp(v.c+(q.is_using_item?q.delta_time*1.2:-q.delta_time*4),0,1);', 'v.g=v.g+v.c*q.delta_time*620;', f"v.a={'v.c>0.02?1:0' if k == 'flecha' else '0'};"], 'animate': ['vida', {'p1': 'c.is_first_person'}, {'p3': '!c.is_first_person'}]}, 'render_controllers': rc})
    grava(f'{RP}/render_controllers/padrao.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': {f'controller.render.{NS}.padrao': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default']}, f'controller.render.{NS}.aceso': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default'], 'ignore_lighting': True},
        f'controller.render.{NS}.lamina': {'arrays': {'textures': {'Array.cor': ['Texture.default', 'Texture.vazio']}}, 'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': [f"Array.cor[q.property('{NS}:vazio')]"], 'ignore_lighting': True}}})
def entidades():
    num = lambda a, b, v: {'type': 'float', 'range': [a, b], 'default': v, 'client_sync': True}; b = {'type': 'bool', 'default': False, 'client_sync': True}; gi, qu = num(-360., 360., 0.), num(-90., 90., 0.)
    P = {'lamina': {'giro': gi, 'queda': qu, 'rolo': num(-180., 180., 0.), 'tam': num(.1, 12., 1.), 'vazio': b}, 'flecha': {'giro': gi, 'queda': qu, 'tam': num(.1, 6., 1.)}, 'trono': {'giro': gi, 'fim': b}, 'ceu': {'fim': b}}
    for n, p in P.items():
        grava(f'{BP}/entities/{n}.json', {'format_version': '1.21.20', 'minecraft:entity': {'description': {'identifier': f'{NS}:{n}', 'is_spawnable': False, 'is_summonable': True, 'is_experimental': False, 'properties': {f'{NS}:{k}': v for k, v in p.items()}}, 'components': {'minecraft:collision_box': {'width': .1, 'height': .1}, 'minecraft:health': {'value': 1, 'max': 1}, 'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': False}]}, 'minecraft:physics': {'has_gravity': False, 'has_collision': False}, 'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False}, 'minecraft:knockback_resistance': {'value': 1.}, 'minecraft:fire_immune': True, 'minecraft:type_family': {'family': [NS, 'inanimate']}, 'minecraft:persistent': {}}}})
        tx = {'default': f'textures/{NS}/' + {'trono': 'ceu'}.get(n, n)}; sc = {'animate': ['a']}
        if n == 'lamina': tx['vazio'] = f'textures/{NS}/vazio'
        if 'fim' in p: sc.update(initialize=['v.f=0;'], pre_animation=[f"v.f=q.property('{NS}:fim')?math.min(1,v.f+q.delta_time*1.1):0;"])
        grava(f'{RP}/entity/{n}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': {'identifier': f'{NS}:{n}', 'materials': {'default': 'entity_emissive_alpha'}, 'textures': tx, 'geometry': {'default': f'geometry.{NS}.{n}'}, 'animations': {'a': f'animation.{NS}.{n}'}, 'scripts': sc, 'render_controllers': [f"controller.render.{NS}.{'lamina' if n == 'lamina' else 'padrao' if n == 'trono' else 'aceso'}"]}}})
    ar = lambda a, z, c: {'fog_start': a, 'fog_end': z, 'fog_color': c, 'render_distance_type': 'fixed'}; grava(f'{RP}/fogs/trono.json', {'format_version': '1.16.100', 'minecraft:fog_settings': {'description': {'identifier': f'{NS}:trono'}, 'distance': {'air': ar(28., 180., '#4E0A10'), 'weather': ar(8., 70., '#3B0408'), 'water': ar(0., 30., '#5A000C')}}})
def animacoes():
    a = fonte('corpo'); cab = 'q.target_x_rotation'; f1 = lambda e: f'v.is_first_person?0:({e})'
    a['fim'] = {'animation_length': .05, 'bones': {'body': {'rotation': [0, 0, 0]}}}
    # puxando o arco de fogo: braço esquerdo firme na mira, direito recua tremendo
    tr = 'math.sin(q.life_time*1400)'; a['segura_flecha'] = {'loop': True, 'bones': {k: {'rotation': [f1(x) for x in v]} for k, v in {'leftArm': (f'-90+{cab}', f'-22+{tr}*0.8', 0), 'rightArm': (f'-88+{cab}+{tr}', f'34-math.min(1,q.life_time*1.5)*58+{tr}', '-6'), 'body': ('3', '-26*math.min(1,q.life_time*3)', 0), 'head': (0, '22*math.min(1,q.life_time*3)', 0), 'rightLeg': ('16', '18', '6'), 'leftLeg': ('-18', 0, '-5')}.items()}}
    grava(f'{RP}/animations/corpo.animation.json', {'format_version': '1.8.0', 'animations': {f'animation.{NS}.{k}': v for k, v in a.items()}}, True); grava(f'{RP}/animations/forma.animation.json', {'format_version': '1.8.0', 'animations': {f'animation.{NS}.{k}': v for k, v in fonte('forma').items()}})
    D = {k: v['animation_length'] for k, v in a.items() if 0 < v.get('animation_length', 0) < 100 and not k.startswith('anda_')}; open(f'{BP}/scripts/duracoes.js', 'w').write('// gerado por Sukuna_NJ_tools: segundos de cada animação\nexport const DURACAO = ' + json.dumps(D) + ';\n')
def tela():
    vis = lambda e: {'binding_type': 'view', 'source_property_name': e, 'target_property_name': '#visible'}; col = {'binding_type': 'collection_details', 'binding_collection_name': 'form_buttons'}; M = '§s§u§k'
    lig = lambda a, b: {'binding_name': a, 'binding_name_override': b, 'binding_type': 'collection', 'binding_collection_name': 'form_buttons'}
    U = {'namespace': 'njsukuna_roda',
         'icone': {'type': 'image', 'layer': 3, 'bindings': [lig('#form_button_texture', '#texture'), lig('#form_button_texture_file_system', '#texture_file_system')]},
         'parado': {'type': 'panel', 'size': ['100%', '100%'], 'controls': [{'i@njsukuna_roda.icone': {'size': [36, 36]}}]},
         'aceso': {'type': 'panel', 'size': ['100%', '100%'], 'controls': [{'brilho': {'type': 'image', 'texture': f'textures/{NS}/roda/brilho', 'size': [58, 58], 'layer': 2}}, {'i@njsukuna_roda.icone': {'size': [44, 44]}}, {'dica': {'type': 'custom', 'renderer': 'hover_text_renderer', 'allow_clipping': False, 'layer': 30, 'bindings': [lig('#form_button_text', '#hover_text'), col]}}]},
         'botao@common.button': {'size': [44, 44], '$pressed_button_name': 'button.form_button_click', 'default_control': 'default', 'hover_control': 'hover', 'pressed_control': 'pressed', 'bindings': [col], 'controls': [{'default@njsukuna_roda.parado': {}}, {'hover@njsukuna_roda.aceso': {}}, {'pressed@njsukuna_roda.aceso': {}}]},
         'vaga': {'type': 'panel', 'size': [0, 0], 'controls': [{f'p{k}@njsukuna_roda.botao': {'offset': [round(84 * math.sin(k * math.pi / 5)), round(-84 * math.cos(k * math.pi / 5))], 'bindings': [col, vis(f'(#collection_index = {k})')]}} for k in range(10)]},
         'tela': {'type': 'panel', 'size': [256, 256], 'layer': 2, 'bindings': [{'binding_name': '#title_text'}, vis(f"(not ((#title_text - '{M}') = #title_text))")], 'controls': [
             {'fundo': {'type': 'image', 'texture': f'textures/{NS}/roda/fundo', 'size': [244, 244], 'layer': 1}}, {'nome': {'type': 'label', 'text': '§4§lSUKUNA', 'shadow': True, 'layer': 3, 'offset': [0, -16], 'font_scale_factor': 1.1}}, {'corpo': {'type': 'label', 'text': '#form_text', 'text_alignment': 'center', 'shadow': True, 'layer': 3, 'size': [84, 'default'], 'offset': [0, 8], 'bindings': [{'binding_name': '#form_text'}]}},
             {'poderes': {'type': 'grid', 'size': [0, 0], 'layer': 2, 'grid_dimensions': [10, 1], 'grid_item_template': 'njsukuna_roda.vaga', 'collection_name': 'form_buttons'}}, {'fecha@common.close_button': {'anchor_from': 'top_right', 'anchor_to': 'top_right', 'layer': 5}}]}}
    grava(f'{RP}/ui/njsukuna_roda.json', U); grava(f'{RP}/ui/_ui_defs.json', {'ui_defs': ['ui/njsukuna_roda.json']})
    grava(f'{RP}/ui/server_form.json', {'namespace': 'server_form', 'long_form': {'modifications': [{'array_name': 'bindings', 'operation': 'insert_back', 'value': [{'binding_name': '#title_text'}, vis(f"((#title_text - '{M}') = #title_text)")]}]},
        'main_screen_content': {'modifications': [{'array_name': 'controls', 'operation': 'insert_back', 'value': [{'njsukuna_roda_fabrica': {'type': 'panel', 'factory': {'name': 'server_form_factory', 'control_ids': {'long_form': '@njsukuna_roda.tela'}}}}]}]}})
    n = 128; g = np.linspace(-1, 1, n); x, y = np.meshgrid(g, g); d = np.hypot(x, y); a = np.zeros((n, n, 4), 'uint8'); a[..., :3] = (255, 70, 60); a[..., 3] = np.clip(np.exp(-((d - .72) / .16) ** 2) + np.clip(.8 - d, 0, 1) * .5, 0, 1) * 220 * (d < 1); img(f'{RP}/textures/{NS}/roda/brilho.png', Image.fromarray(a, 'RGBA'))
def resto():
    for c, t in {'menu': 'menu', 'guia': 'guia', 'roda': 'roda', 'kit': 'kit', 'dedos': 'dedos 20', 'reset': 'reset', 'controle': 'controle', 'roupa': 'roupa', 'terreno': 'terreno', 'itens': 'itens', 'leve': 'leve'}.items(): os.makedirs(f'{BP}/functions/sukuna', exist_ok=True); open(f'{BP}/functions/sukuna/{c}.mcfunction', 'w').write(f'scriptevent {NS}:{t}\n')
    for l in ('pt_BR', 'en_US'): os.makedirs(f'{RP}/texts', exist_ok=True); open(f'{RP}/texts/{l}.lang', 'w', encoding='utf-8').write(''.join(f'entity.{NS}:{k}.name={v}\n' for k, v in (('lamina', 'Lâmina'), ('flecha', 'Flecha Infernal'), ('trono', 'Trono de Ossos'), ('ceu', 'Céu do Trono'))))
    grava(f'{RP}/texts/languages.json', ['pt_BR', 'en_US']); u = lambda n: str(uuid.uuid5(uuid.NAMESPACE_URL, f'https://jeanvicen.github.io/RIKA/sukuna-nj/{n}')); desc = '§fCriado por §d@0neajx§f: 20 dedos, 10 poderes, Sentença, Trono de Ossos e a forma de quatro braços.\n§7Instagram: @0neajx'
    cab = lambda n: {'name': 'Sukuna NJ: 20 Dedos', 'description': desc, 'uuid': u(n), 'version': VERSAO, 'min_engine_version': [1, 21, 70]}; meta = {'authors': ['0neajx'], 'url': 'https://www.instagram.com/0neajx/'}; dep = lambda n: {'uuid': u(n), 'version': VERSAO}
    grava(f'{BP}/manifest.json', {'format_version': 2, 'header': cab('bp'), 'modules': [{'type': 'data', 'uuid': u('bp-dados'), 'version': VERSAO}, {'type': 'script', 'language': 'javascript', 'uuid': u('bp-script'), 'version': VERSAO, 'entry': 'scripts/main.js'}], 'dependencies': [{'module_name': '@minecraft/server', 'version': '1.18.0'}, {'module_name': '@minecraft/server-ui', 'version': '1.3.0'}, dep('rp')], 'metadata': meta})
    grava(f'{RP}/manifest.json', {'format_version': 2, 'header': cab('rp'), 'modules': [{'type': 'resources', 'uuid': u('rp-dados'), 'version': VERSAO}], 'dependencies': [dep('bp')], 'metadata': meta})
