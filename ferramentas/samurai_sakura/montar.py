"""Monta o Samurai Sakura: python3 montar.py [pasta de saida]. Gera as duas pastas do mod e o .mcaddon."""
import json, os, re, shutil, sys, zipfile
from geo import Geo, espinha
import molang
import samurai, espaco, armas, luta as golpes, kagune, kakuja, asas as penas, cauda2, deuses2, monstros2, gente, arte, bainhas, vestes, criaturas, povo, furia, guarda, formas, estruturas, animacoes, blocos_arte, blocos_vivos, fisica, insetos, corpos, linhagens, maldicao2, jigoku, arte4, colossos, furias2, efeitos_furia, fauna
VERSAO = [1, 7, 0]; NOME = 'Samurai Sakura: Mil Pétalas'; N = 'njsakura:'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else AQUI + '/../..')
BP, RP = RAIZ + '/Samurai_Sakura_NJ_BP', RAIZ + '/Samurai_Sakura_NJ_RP'
UUID = dict(rp='4d6f1c1e-7a35-4c0b-9a5e-5a6b72a10001', rpm='4d6f1c1e-7a35-4c0b-9a5e-5a6b72a10002', bp='4d6f1c1e-7a35-4c0b-9a5e-5a6b72a10003', bpd='4d6f1c1e-7a35-4c0b-9a5e-5a6b72a10004', bps='4d6f1c1e-7a35-4c0b-9a5e-5a6b72a10005')
def limpa(o):
    """a conta nunca leva dois sinais seguidos: o jogo le '--' errado"""
    if isinstance(o, str) and ('--' in o or '+-' in o): o = re.sub(r'\+\s*-', '-', re.sub(r'--', '+', o)) if 'q.' in o or 'v.' in o or 'math.' in o else o
    if isinstance(o, str) and re.search(r'\b(q|v|math)\.\w', o): return molang.zeros(o)      # '(--1*x)' virava '(+1*x)', que o jogo recusa junto com o arquivo inteiro: foi o que endureceu a Kagune
    if isinstance(o, dict): return {k: limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [limpa(v) for v in o]
    return o
def grava(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f: json.dump(limpa(d), f, ensure_ascii=False, separators=(',', ':'))
def imagem(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
for d in (BP, RP): shutil.rmtree(d, ignore_errors=True) if d == RP else [shutil.rmtree(f'{BP}/{x}', ignore_errors=True) for x in ('items', 'entities', 'blocks', 'features', 'feature_rules', 'recipes', 'loot_tables', 'structures', 'texts')]
A = arte.atlas(); pos = A.pos; A2 = arte4.tudo(A); pos2 = A2.pos; TEX = 'textures/njsakura/'
imagem(RP + '/' + TEX + 'atlas.png', A.im); imagem(RP + '/' + TEX + 'chapeu.png', arte.chapeu()); ceu = arte.ceu(); imagem(RP + '/' + TEX + 'ceu.png', ceu.convert('RGBA')); folha, neve = arte.particulas(); imagem(RP + '/' + TEX + 'p_petalas.png', folha); imagem(RP + '/' + TEX + 'p_nevoa.png', neve)
ICONES = AQUI + '/base/icones'; os.makedirs(RP + '/' + TEX + 'icones', exist_ok=True); [shutil.copy(f'{ICONES}/{f}', RP + '/' + TEX + 'icones/' + f) for f in os.listdir(ICONES)]
imagem(RP + '/' + TEX + 'icones/cristal_sakura.png', blocos_arte.cristal_item()); imagem(RP + '/' + TEX + 'icones/petala.png', blocos_arte.petala_item())
icp = blocos_arte.pacote(ceu, ICONES); imagem(RP + '/pack_icon.png', icp); imagem(BP + '/pack_icon.png', icp)
ANIM, LANG, ITEX = {}, {}, {}
def anim(n, ossos, loop=True, **k): ANIM['animation.njsakura.' + n] = {"loop": loop, **k, "bones": ossos}
VESTE = re.compile(r'(roupa_|hakama_|tabi_|chapeu(_|$)|so_asas$|asas_gigantes$|cristal_(?!sakura)|avatar$|furia_[so]?\d|furia_[a-z]{5,}$|kagune_\w+_\d|cobras_\d)')
def tem(n): return bool(ANIM.get('animation.njsakura.' + n, {'bones': 1})['bones'])   # animacao sem osso nenhum derruba o arquivo inteiro no jogo
def geo(g):
    if VESTE.match(g.nome): espinha(g)
    grava(f'{RP}/models/entity/{g.nome}.geo.json', g.json()); return f'geometry.njsakura.{g.nome}'
MAT, GLI = 'entity_emissive_alpha', {"enchanted": "entity_alphatest_glint"}
# ---------- itens ----------
def item(n, tela, icone, comp, cat='equipment', tags=None, escondido=False, versao='1.21.120'):
    ITEX['njsakura_' + icone] = {"textures": TEX + 'icones/' + icone}
    c = {"minecraft:icon": 'njsakura_' + icone, "minecraft:display_name": {"value": tela}, "minecraft:max_stack_size": 1, **comp}
    if tags: c["minecraft:tags"] = {"tags": tags}
    grava(f'{BP}/items/{n}.json', {"format_version": versao, "minecraft:item": {"description": {"identifier": N + n, "menu_category": {"category": "none" if escondido else cat}}, "components": c}})
FORMA = "q.equipped_item_any_tag('slot.armor.chest','njsakura:forma')"
SEMPERNA = FORMA + " || q.equipped_item_any_tag('slot.armor.head','njsakura:semperna')"      # com corpo de serpente, calca e sapato somem
def attach(n, geos, anims, esconde=None, setup='', pre=None, primeira=True, extra=None, ini=None):
    """geos: [(geometria, textura)]"""
    nomes = ['default', 'sobre']; G = {nomes[i]: g for i, (g, _) in enumerate(geos)}; T = {nomes[i]: t for i, (_, t) in enumerate(geos)}; T['enchanted'] = 'textures/misc/enchanted_item_glint'
    An = {f'a{i}': 'animation.njsakura.' + a for i, a in enumerate(a for a in anims if tem(a))}; L = list(An)
    if primeira: An['p'] = 'animation.njsakura.some'; L.append({'p': 'c.is_first_person' + (f' || {esconde}' if esconde else '')})
    if extra: An.update({k: 'animation.njsakura.' + a for k, (a, _) in extra.items()}); L += [{k: q} for k, (_, q) in extra.items()]
    S = {"animate": L}
    if setup: S["parent_setup"] = setup
    if pre: S["pre_animation"] = pre
    if ini: S["initialize"] = ini
    grava(f'{RP}/attachables/{n}.json', {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": N + n, "materials": {"default": MAT, **GLI}, "textures": T, "geometry": G, "animations": An, "scripts": S, "render_controllers": ["controller.render.njsakura.simples"] + (["controller.render.njsakura.sobre"] if len(geos) > 1 else [])}}})
anim('some', {b: {"scale": 0} for b in ('root', 'body', 'head', 'rightArm', 'leftArm', 'rightLeg', 'leftLeg')})
AT, AT2, CH = TEX + 'atlas', TEX + 'atlas_furias', TEX + 'chapeu'
CAMADAS = {'head': 'v.helmet_layer_visible=0.0;', 'chest': 'v.chest_layer_visible=0.0;', 'legs': 'v.leg_layer_visible=0.0;', 'feet': 'v.boot_layer_visible=0.0;'}; TODAS = ''.join(CAMADAS.values())
def vestir(slot, prot=0, **k): return {"minecraft:wearable": {"slot": f'slot.armor.{slot}', "protection": prot, **k}}
# chapeu
for n, costas, tela in (('chapeu', False, 'Chapéu do Samurai Sakura'), ('chapeu_costas', True, 'Chapéu do Samurai Sakura (nas costas)')):
    g, a = vestes.chapeu(pos, costas); g.nome = n; e, ae = vestes.chapeu_enfeites(pos, costas); e.nome = n + '_enfeite'; anim(n, a); anim(n + '_enfeite', ae)
    item(n, '§d' + tela, 'chapeu', {**vestir('head', 4), "minecraft:rarity": "epic", "minecraft:fire_resistant": {"value": True}}, escondido=costas); attach(n, [(geo(g), CH), (geo(e), AT)], [n, n + '_enfeite'], FORMA, CAMADAS['head'])
# roupas
ga, an_asas = penas.gigantes(pos2); GA = geo(ga); anim('asas', an_asas); ANIM['animation.njsakura.asas_abrem'] = {"loop": "hold_on_last_frame", "animation_length": .8, "bones": penas.ABRIR}
def com_asas(n, geos, anims, setup, extra=None): attach(n, geos + [(GA, AT2)], anims + ['asas', 'asas_abrem'], None, setup, penas.PRE, extra=extra, ini=penas.INI)
def costas_livres(g):
    """a capa guarda-se enquanto as asas estao abertas: as duas moram no mesmo lugar"""
    b = {o['name']: o.get('parent') for o in g.o}; l = ('capa', 'pn2_', 'pn3_', 'mi0_', 'mi1_', 'vm', 'asab', 'halo'); return [o for o in b if o.startswith(l) and not str(b[o]).startswith(l)]
SEM_B = {'sembainha': ('some_bainha', "q.equipped_item_any_tag('slot.weapon.mainhand','njsakura:lamina')")}
for c, e in vestes.ESTILOS.items():
    g, a = vestes.roupa(pos, c); G = geo(g); anim('roupa_' + c, a)
    for s, asa in (('', False), ('_asas', True)): item(f'roupa_{c}{s}', f"§d{e['nome']}{' com Asas' if asa else ''}", 'roupa_' + c, {**vestir('chest', 9), "minecraft:rarity": "rare"}, escondido=asa); attach(f'roupa_{c}', [(G, AT)], ['roupa_' + c], None, CAMADAS['chest'], extra=SEM_B)
    if (cp := costas_livres(g)): anim('semcapa_' + c, {o: {"scale": 0} for o in cp})
    com_asas(f'roupa_{c}_asas', [(G, AT)], ['roupa_' + c], CAMADAS['chest'], {**SEM_B, **({'semcapa': ('semcapa_' + c, '1')} if cp else {})})
    for p, slot, prot, tela in (('hakama', 'legs', 7, 'Hakama'), ('tabi', 'feet', 4, 'Tabi')): g, a = getattr(vestes, p)(pos, c); anim(f'{p}_{c}', a); item(f'{p}_{c}', f"§d{tela}: {e['nome']}", f'{p}_{c}', {**vestir(slot, prot), "minecraft:rarity": "rare"}); attach(f'{p}_{c}', [(geo(g), AT)], [f'{p}_{c}'], SEMPERNA, CAMADAS[slot])
item('asas', '§dAsas de Pétalas', 'asas', vestir('chest', 3), escondido=True); com_asas('asas', [], [], '')
for p, slot, prot, tela in (('elmo', 'head', 5, 'Kabuto'), ('peito', 'chest', 11, 'Peitoral'), ('calca', 'legs', 8, 'Saiote'), ('bota', 'feet', 5, 'Suneate')):
    g, a = vestes.armadura(pos, p); anim('cristal_' + p, a); item('cristal_' + p, f'§d{tela} de Cristal Sakura', 'cristal_' + p, {**vestir(slot, prot), "minecraft:durability": {"max_durability": 1400}, "minecraft:enchantable": {"slot": f"armor_{dict(head='head', chest='torso', legs='legs', feet='feet')[slot]}", "value": 18}, "minecraft:repairable": {"repair_items": [{"items": [N + 'cristal_sakura'], "repair_amount": 400}]}}); attach('cristal_' + p, [(geo(g), AT)], ['cristal_' + p], None if slot == 'chest' else SEMPERNA if slot in ('legs', 'feet') else FORMA, CAMADAS[slot])
# espadas e bola de cristal
anim('some_mao', {"pose": {"scale": 0}}); anim('some_bainha', {"bainha": {"scale": 0}}); anim('pose.espada3', {"pose": {"rotation": [72, 0, 0]}}); anim('pose.espada1', {"pose": {"rotation": [67.44, 32.89, -118.15], "scale": .62}}); anim('pose.orbe3', {"pose": {"rotation": [20, -90, 0], "position": [0, -3.6, -2], "scale": .95}}); anim('pose.orbe1', {"pose": {"rotation": [33.61, 9.15, -116.55], "position": [2, -4.5, -1], "scale": .62}})
ESPADAS = dict(espada_sakura=('Katana Sakura', 18), espada_viva=('Lâmina Viva', 45), espada_samurai=('Espada do Samurai', 24))
# cada lamina sao dois itens: o normal, que fica na bainha, e o "_nua", na mao. O script troca um pelo outro ao sacar e guardar
ANIM['animation.njsakura.saca3'] = {"loop": "hold_on_last_frame", "animation_length": .2, "bones": {"pose": {"scale": {"0.0": [.001] * 3, "0.11": [.001] * 3, "0.12": [1, 1, 1]}}, "g_item": {"scale": {"0.0": [1, 1, 1], "0.11": [1, 1, 1], "0.12": [.001] * 3}}}}
ANIM['animation.njsakura.saca1'] = {"loop": "hold_on_last_frame", "animation_length": .62, "bones": {"pose": {"position": {"0.0": [9, -15, 5], "0.12": [6, -7, 3], "0.24": [-7, 2, -4], "0.36": [-4, 1, -2], "0.62": [0, 0, 0]}, "rotation": {"0.0": [-70, 0, 60], "0.12": [-50, 0, 40], "0.24": [38, 0, -46], "0.36": [22, 0, -24], "0.62": [0, 0, 0]}}}}
anim('mao1', {"pose": {"position": [-1.5, -5, 2], "rotation": [-10, 0, 26], "scale": .9}})
for n, (g, a) in vestes.espadas(pos).items():
    if n == 'orbe':
        anim(n, a); item(n, '§dCristal da Noite Florida', 'orbe', {"minecraft:cooldown": {"category": "njsakura_gesto", "duration": deuses2.DUR}, "minecraft:rarity": "epic", "minecraft:allow_off_hand": True, "minecraft:can_destroy_in_creative": False, "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Usar poder"}); attach(n, [(geo(g), AT)], [n], None, '', None, False, {'mao': ('pose.orbe3', '!c.is_first_person'), 'olho': ('pose.orbe1', 'c.is_first_person'), 'sumiu': ('some_mao', f'!c.is_first_person && {FORMA}')}); continue
    viva = n == 'espada_viva'; g2, a2 = vestes.espadas(pos)[n]
    for nua in ((True,) if viva else (True, False)):
        G_, A_ = bainhas.vestir_bainha(g, a, n) if nua else bainhas.guardada(g2, a2, n); k = n if viva or not nua else n + '_nua'; G_.nome = k; anim(k, A_)
        item(k, '§d' + ESPADAS[n][0], n, {"minecraft:hand_equipped": True, "minecraft:damage": ESPADAS[n][1], "minecraft:can_destroy_in_creative": False, "minecraft:rarity": "epic", "minecraft:enchantable": {"slot": "sword", "value": 20}, "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Técnica do iai" if n == 'espada_samurai' else "Técnica da respiração"}, escondido=viva or nua, tags=['minecraft:is_sword', 'njsakura:lamina'] + (['njsakura:nua'] if nua else []))
        ex = {'mao': ('pose.espada3', '!c.is_first_person'), 'olho': ('pose.espada1', 'c.is_first_person'), 'sumiu': ('some_mao', f'!c.is_first_person && {FORMA}'), 'semb': ('some_bainha', f'c.is_first_person || {FORMA}')}
        if nua: ex.update(saca3=('saca3', '!c.is_first_person'), saca1=('saca1', 'c.is_first_person'))
        else: ex.update(guarda=('some_mao', '!c.is_first_person'), baixa=('mao1', 'c.is_first_person'))
        attach(k, [(geo(G_), AT)], [k], None, '', None, False, ex)
# as cinco armas novas
anim('some_corpo', {"bainha": {"scale": 0}, "bainha2": {"scale": 0}})
for n, (tela, dano) in armas.NOMES.items():
    g, a = armas.mao(n, pos2); anim(n, a); poe = {'martelo_colosso': ([66, 0, 0], [0, 0, 0]), 'foice_lua': ([58, 0, 0], [0, 0, 0]), 'cajado_estrelas': ([62, 0, 0], [0, 0, 0])}.get(n, ([72, 0, 0], [0, 0, 0])); tam1 = {'martelo_colosso': .4, 'foice_lua': .42, 'cajado_estrelas': .4}.get(n, .62)
    anim(f'pose.{n}3', {"pose": {"rotation": poe[0]}}); anim(f'pose.{n}1', {"pose": {"rotation": [67.44, 32.89, -118.15], "scale": tam1}})
    item(n, '§d' + tela, n, {"minecraft:hand_equipped": True, "minecraft:damage": dano, "minecraft:can_destroy_in_creative": False, "minecraft:rarity": "epic", "minecraft:enchantable": {"slot": "sword", "value": 20}, "minecraft:fire_resistant": {"value": True}, "minecraft:use_modifiers": {"use_duration": 30, "movement_modifier": 1.0}, "minecraft:interact_button": "Poder da arma"}, tags=['minecraft:is_sword', 'njsakura:arma'])
    attach(n, [(geo(g), AT2)], [n], None, '', armas.PRE, False, {'mao': (f'pose.{n}3', '!c.is_first_person'), 'olho': (f'pose.{n}1', 'c.is_first_person'), 'sumiu': ('some_mao', f'!c.is_first_person && {FORMA}'), **({'semb': ('some_corpo', f'c.is_first_person || {FORMA}')} if n in ('lamina_inversa', 'adagas_gemeas') else {})})
for f in os.listdir(BP + '/items'):   # tira campos vazios
    d = json.load(open(f'{BP}/items/{f}', encoding='utf8')); c = d['minecraft:item']['components']; [c.pop(k) for k in list(c) if c[k] is None]; grava(f'{BP}/items/{f}', d)
item('cristal_sakura', 'Cristal de Sakura', 'cristal_sakura', {"minecraft:max_stack_size": 64, "minecraft:glint": True, "minecraft:rarity": "rare"}, 'items'); item('petala', 'Pétala Encantada', 'petala', {"minecraft:max_stack_size": 64}, 'items', escondido=True)
# transformacoes
ESCONDE = dict(protection=10, hides_player_location=True)
arq, FORMAS = formas.tudo()
for p, d in arq.items(): grava(f'{RP}/{p}', d)
for n, im in formas.texturas().items(): imagem(f'{RP}/{TEX}forma/{n}.png', im)
# protecao 0 nas formas de bicho: peca com protecao conta como armadura e faz os monstros enxergarem quem esta invisivel
def forma(n, tela, slot='chest', tags=('njsakura:forma',)): item(n, tela, 'petala', {"minecraft:wearable": {"slot": f'slot.armor.{slot}', **ESCONDE, "protection": 0 if n.startswith('forma_') else 10}}, tags=list(tags), escondido=True)
for n in FORMAS: forma('forma_' + n, 'Forma')
g, a = criaturas.enxame_corpo(pos); anim('forma_enxame', a); G = geo(g); forma('forma_enxame', 'Enxame'); attach('forma_enxame', [(G, AT)], ['forma_enxame'], None, TODAS)
anim('sumido', {"root": {"scale": 0}}); forma('forma_sumido', 'Sumido'); attach('forma_sumido', [(G, AT)], ['sumido'], None, TODAS)
CAMDEUS = {}
for k, (_, _, esc) in criaturas.DEUSES.items():
    g, a = deuses2.deus(k, pos); anim('deus_' + k, a); anim('escala_' + k, {"root": {"scale": deuses2.cresce(esc)}}); forma('deus_' + k, '§d' + deuses2.NOMES[k]); attach('deus_' + k, [(geo(g), AT)], ['deus_' + k, 'escala_' + k], None, TODAS, deuses2.PRE, ini=deuses2.INI)
g, a = deuses2.fogueira(pos); anim('deus_furia', a); anim('escala_furia', {"root": {"scale": deuses2.cresce(furia.ESCALA)}}); forma('deus_furia', '§cRaposa da Fúria'); attach('deus_furia', [(geo(g), AT)], ['deus_furia', 'escala_furia'], None, TODAS, deuses2.PRE, ini=deuses2.INI)
for i in range(1, 10):
    g, a = cauda2.manto(pos, i); anim(f'furia_{i}', a); ANIM[f'animation.njsakura.furia_nasce_{i}'] = furia.nascer(i, 8); forma(f'furia_{i}', f'§cFúria {i}', 'head', ('njsakura:furia',)); attach(f'furia_{i}', [(geo(g), AT)], [f'furia_{i}', f'furia_nasce_{i}'], FORMA, CAMADAS['head'], cauda2.PRE)
for k, (tela, _, esc, _) in corpos.CORPOS.items():
    g, a = corpos.corpo(k, pos); anim('deus_' + k, a); anim('escala_' + k, {"root": {"scale": deuses2.cresce(esc)}}); forma('deus_' + k, '§d' + tela); attach('deus_' + k, [(geo(g), AT)], ['deus_' + k, 'escala_' + k], None, TODAS, deuses2.PRE, ini=deuses2.INI)
for k, (tela, _, esc, _) in colossos.COLOSSOS.items():
    g, a = colossos.colosso(k, pos2); anim('deus_' + k, a); anim('escala_' + k, {"root": {"scale": deuses2.cresce(esc)}}); forma('deus_' + k, '§c' + tela); attach('deus_' + k, [(geo(g), AT2)], ['deus_' + k, 'escala_' + k], None, TODAS, deuses2.PRE, ini=deuses2.INI)
g, a = corpos.serpente_furia(pos); g.nome = 'deus_serpe'; anim('deus_serpe', a); anim('escala_serpe', {"root": {"scale": deuses2.cresce(corpos.SERPE[1])}}); forma('deus_serpe', '§5' + corpos.SERPE[0]); attach('deus_serpe', [(geo(g), AT)], ['deus_serpe', 'escala_serpe'], None, TODAS, deuses2.PRE + corpos.corda_giro(monstros2.NOS), ini=deuses2.INI + corpos.corda_ini(monstros2.NOS))
for k, (g, a) in linhagens.tudo(pos).items():
    n = 'furia_' + k; anim(n, a); ANIM[f'animation.njsakura.{n}_nasce'] = linhagens.nascer(g); forma(n, f"§{'5Serpente' if k[0] == 's' else 'cOni'} {k[1]}", 'head', ('njsakura:furia',) + (('njsakura:semperna',) if k[0] == 's' and int(k[1]) > 3 else ())); attach(n, [(geo(g), AT)], [n, n + '_nasce'], FORMA, CAMADAS['head'], linhagens.PRE_S if k[0] == 's' else cauda2.PRE, ini=corpos.corda_ini(linhagens.NOS) if k[0] == 's' else None)
for k, tela in furias2.NOMES.items():      # um modelo so para os nove niveis; quem muda e a variavel do item
    g, a = furias2.peca(k, pos2); G = geo(g); anim('furia_' + k, a)
    for i in range(1, 10): forma(f'furia_{k}{i}', f'§c{tela} {i}', 'head', ('njsakura:furia',)); attach(f'furia_{k}{i}', [(G, AT2)], ['furia_' + k], FORMA, CAMADAS['head'], furias2.pre(i), ini=furias2.INI)
g, a = kakuja.dragao(pos); anim('deus_kagune', a); anim('escala_kagune', {"root": {"scale": deuses2.cresce(3.4)}}); forma('deus_kagune', '§4O Dragão'); attach('deus_kagune', [(geo(g), AT)], ['deus_kagune', 'escala_kagune'], None, TODAS, kakuja.PRE, ini=deuses2.INI)
KAG = kagune.tudo(pos)
for (t, i), (g, a) in KAG.items():
    n = g.nome; anim(n, a); ANIM[f'animation.njsakura.{n}_nasce'] = kagune.nascer(g, i); forma(n, f'§4Kagune {t.capitalize()} {i}', 'head', ('njsakura:furia',)); attach(n, [(geo(g), AT)], [n, n + '_nasce'], FORMA, CAMADAS['head'], kagune.PRE + g.conta, ini=kagune.INI)
# as cobras enroladas nele; com chapeu, o chapeu continua aparecendo
for m, (g, a) in fauna.corpos(pos2).items():
    n = f'cobras_{m}'; anim(n, a); G = geo(g)
    for suf, com in (('', False), ('_chapeu', True)): forma(n + suf, '§aCobras Guardiãs', 'head', ('njsakura:cobras',)); attach(n + suf, [(G, AT2)] + ([('geometry.njsakura.chapeu', CH)] if com else []), [n] + (['chapeu'] if com else []), FORMA, CAMADAS['head'], fauna.PRE_CORPO)
g, a = criaturas.avatar(pos); anim('avatar', a); forma('avatar', '§dAvatar da Cerejeira'); attach('avatar', [(geo(g), AT)], ['avatar'], None, TODAS)
# ---------- entidades ----------
def cliente(n, geos, anims, pre=None, escala='1', rc=None, mat=MAT, extra=None, tex=AT):
    d = {"identifier": N + n, "materials": {"default": mat}, "textures": {"default": tex}, "geometry": geos if isinstance(geos, dict) else {"default": geos}, "animations": {f'a{i}': 'animation.njsakura.' + a for i, a in enumerate(anims)}, "scripts": {"animate": [f'a{i}' for i in range(len(anims))], "scale": escala}, "render_controllers": rc or ["controller.render.njsakura.simples"]}
    if isinstance(tex, dict): d['textures'] = tex
    if pre: d['scripts']['pre_animation'] = pre
    if extra: d['animations'].update({k: 'animation.njsakura.' + v for k, v in extra.items()})
    grava(f'{RP}/entity/{n}.entity.json', {"format_version": "1.10.0", "minecraft:client_entity": {"description": d}})
B = lambda padrao=False: {"type": "bool", "default": padrao, "client_sync": True}
I = lambda a, b, p=0: {"type": "int", "range": [a, b], "default": p, "client_sync": True}
F = lambda a, b, p=0.0: {"type": "float", "range": [float(a), float(b)], "default": float(p), "client_sync": True}
def entidade(n, comp, props=None, grupos=None, eventos=None, versao='1.26.30', invocavel=True):
    e = {"description": {"identifier": N + n, "is_spawnable": False, "is_summonable": invocavel}, "components": comp}
    if props: e['description']['properties'] = {N + k: v for k, v in props.items()}
    if grupos: e['component_groups'] = {N + k: v for k, v in grupos.items()}
    if eventos: e['events'] = {(k if ':' in k else N + k): v for k, v in eventos.items()}
    grava(f'{BP}/entities/{n}.json', {"format_version": versao, "minecraft:entity": e})
PARADO = {"minecraft:health": {"value": 1, "max": 1}, "minecraft:collision_box": {"width": .05, "height": .05}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:fire_immune": {}, "minecraft:persistent": {}}
PV = dict(some=B(), modo=I(0, 9), inclina=F(-90, 90), tam=F(0, 64, 1), escala=F(.05, 16, 1))
VISUAIS = []
def visual(n, ga, extras=(), nome=None, tex=AT, pre=None):
    g, a = ga; nome = nome or n; g.nome = nome; anim(nome, a); G = geo(g); VISUAIS.append(nome)
    entidade(nome, {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, PV); cliente(nome, G, [nome, *extras], pre, escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", tex=tex)
anim('mira', {"raiz": {"rotation": ["-q.property('njsakura:inclina')", 0, 0]}})
MIRA = {*kakuja.MIRA, *('corte' + c for c in criaturas.CORES), *('risco' + c for c in criaturas.CORES), 'petala_lamina', 'flor_escudo', 'meteoro', 'mao_gigante', 'borboleta', 'vespa', 'mao_gigante_ouro', 'meteoro_fogo', 'meteoro_azul'}
EF = criaturas.efeitos(pos); EF.update(guarda.tudo(pos)); EF.update(insetos.tudo(pos)); EF.update(kakuja.visuais(pos)); EF.update(jigoku.tudo(pos)); EF['caudas_guarda'] = furia.enroladas(pos); EF['cauda_golpe'] = furia.golpe(pos); EF['cauda_fogo'] = furia.golpe(pos, 'c', 'cauda_fogo'); EF['cauda_lua'] = furia.golpe(pos, 'l', 'cauda_lua'); EF.update(criaturas.coloridos(pos))
for n, ga in EF.items(): visual(n, ga, ('mira',) if n in MIRA else ())
for n, ga in efeitos_furia.tudo(pos2).items(): visual(n, ga, ('mira',) if n in efeitos_furia.MIRA else (), tex=AT2)
visual('fenda', samurai.fenda(pos), ('mira',))
visual('espada_guardia', monstros2.guardia(pos), ('mira',))
# insetos de enxame e a cobra solta
for n, ga in fauna.visuais(pos2).items(): visual(n, ga, tex=AT2)
for c in fauna.CORES: visual('cobra_' + c, fauna.cobra(pos2, c), tex=AT2, pre=fauna.PRE_COBRA)
for n, ga in armas.visuais(pos2).items(): visual(n, ga, ('mira',) if n in armas.MIRA else (), tex=AT2)
# o bloco vivo: tres modelos (lado, topo, fundo), cada um com a sua textura do jogo
TBL, BLOCOS = blocos_vivos.tudo(); anim('bloco_vivo', blocos_vivos.VIVO); VISUAIS.append('bloco_vivo'); [grava(f'{RP}/models/entity/bloco_{k}.geo.json', v) for k, v in blocos_vivos.GEO.items()]
entidade('bloco_vivo', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, {**PV, **{k: I(0, len(TBL) - 1) for k in blocos_vivos.GEO}})
cliente('bloco_vivo', {k: f'geometry.njsakura.bloco_{k}' for k in blocos_vivos.GEO}, ['bloco_vivo'], escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", rc=[f'controller.render.njsakura.bloco_{k}' for k in blocos_vivos.GEO], mat='entity_alphatest', tex={f't{i}': t for i, t in enumerate(TBL)})
_mad = [(BLOCOS[f'{m}_stem' if m in samurai.COPAS else f'{m}_log'][0], BLOCOS[samurai.COPAS.get(m, f'{m}_leaves')][0]) for m in samurai.MADEIRAS]; _g = samurai.geos(); anim('tomba', samurai.TOMBA); VISUAIS.append('arvore_cai'); [grava(f'{RP}/models/entity/tomba_{k}.geo.json', v) for k, v in _g.items()]
entidade('arvore_cai', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, {**PV, 'madeira': I(0, len(_mad) - 1)})
cliente('arvore_cai', {k: f'geometry.njsakura.tomba_{k}' for k in _g}, ['tomba'], escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", rc=[f'controller.render.njsakura.tomba_{k}' for k in _g], mat='entity_alphatest', tex={f'{k}{i}': TBL[p[j]] for i, p in enumerate(_mad) for j, k in enumerate(_g)})
anim('bau_vivo', blocos_vivos.VIVO_BAU); VISUAIS.append('bau_vivo'); grava(f'{RP}/models/entity/bau_vivo.geo.json', blocos_vivos.GEO_BAU)
entidade('bau_vivo', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, {**PV, 'modelo': I(0, len(blocos_vivos.BAUS) - 1)})
cliente('bau_vivo', 'geometry.njsakura.bau_vivo', ['bau_vivo'], escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", rc=['controller.render.njsakura.bau_vivo'], mat='entity_alphatest', tex={f't{i}': f'textures/entity/chest/{t}' for i, t in enumerate(blocos_vivos.BAUS.values())})
# a ficha do jogador e a do proprio jogo, com uma troca: em outro corpo ele deixa de contar como "jogador" para os monstros
JOGADOR = blocos_vivos._ler('../behavior_pack/entities/player.json'); _e = JOGADOR['minecraft:entity']; _fam = _e['components'].get('minecraft:type_family') or {"family": ["player"]}
_e.setdefault('component_groups', {}).update({N + 'gente': {"minecraft:type_family": _fam}, N + 'disfarce': {"minecraft:type_family": {"family": ["njsakura_disfarce"]}}})
_e.setdefault('events', {}).update({N + 'gente': {"remove": {"component_groups": [N + 'disfarce']}, "add": {"component_groups": [N + 'gente']}}, N + 'disfarce': {"remove": {"component_groups": [N + 'gente']}, "add": {"component_groups": [N + 'disfarce']}}})
_e['description'].setdefault('properties', {}).update({k: {"type": "float", "range": list(v), "default": 0.0, "client_sync": True} for k, v in kagune.PROPS.items()})      # para onde cada fio da kagune estica
grava(f'{BP}/entities/player.json', JOGADOR)
# a maldicao: parada + golpes por cima
g, a = maldicao2.modelo(pos2); anim('maldicao', a); G = geo(g); GM = maldicao2.golpes(); [ANIM.__setitem__('animation.njsakura.maldicao.' + k, v) for k, v in GM.items()]; VISUAIS.append('maldicao')
entidade('maldicao', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, PV); cliente('maldicao', G, ['maldicao'], maldicao2.PRE, tex=AT2, escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')")
# o espaco: o mesmo cubo do ceu com outra pintura, e os astros girando dentro
imagem(RP + '/' + TEX + 'ceu_espaco.png', espaco.ceu()); imagem(RP + '/' + TEX + 'espaco.png', espaco.folha())
for n, ga in espaco.tudo().items(): visual(n, ga, tex=TEX + 'espaco')
# ceu do jardim
c = json.load(open(AQUI + '/base/ceu.geo.json')); c['minecraft:geometry'][0]['description']['identifier'] = 'geometry.njsakura.ceu'; grava(RP + '/models/entity/ceu.geo.json', c); VISUAIS.append('ceu')
anim('ceu_gira', {"ceu": {"rotation": [0, "q.life_time*0.25", 0]}}); entidade('ceu', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, PV); cliente('ceu', 'geometry.njsakura.ceu', ['ceu_gira'], escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", rc=["controller.render.njsakura.ceu"], tex=TEX + 'ceu')
entidade('ceu_espaco', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, PV); VISUAIS.append('ceu_espaco'); cliente('ceu_espaco', 'geometry.njsakura.ceu', ['ceu_gira'], escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')", rc=["controller.render.njsakura.ceu"], tex=TEX + 'ceu_espaco')
# tiros iguais aos do jogo: os originais nao podem nascer por script, entao vai uma copia fiel de cada um
for n, (be, ce) in json.load(open(AQUI + '/base/tiros.json')).items():
    be['description'].update(identifier=N + n, is_summonable=True); ce['identifier'] = N + n; cs = be['components']
    [cs.pop('minecraft:' + k, None) for k in ('pushable_by_entity', 'pushable_by_block', 'dimension_bound')]; q = cs['minecraft:projectile']; q.pop('isolated_physics', None); q.get('on_hit', {}).get('impact_damage', {}).pop('apply_knockback_to_blocking_targets', None)
    if n == 'thrown_trident':   # o do jogo e desenhado pelo motor; a copia precisa dizer como
        ce['textures'].pop('loyalty_rope', None); ce.update(materials={"default": "entity_alphatest"}, geometry={"default": "geometry.njsakura.tridente"}, render_controllers=["controller.render.default"], animations={"voo": "animation.njsakura.tridente.voo"}, scripts={"animate": ["voo"]})
        gt = json.load(open(os.environ.get('BEDROCK_SAMPLES', '/home/user/mojang/bedrock-samples') + '/resource_pack/models/entity/trident.geo.json')); gt['minecraft:geometry'][0]['description']['identifier'] = 'geometry.njsakura.tridente'; [b.pop('binding', None) for b in gt['minecraft:geometry'][0]['bones']]; grava(RP + '/models/entity/tridente.geo.json', gt)
        grava(f'{RP}/animations/tridente.animation.json', {"format_version": "1.8.0", "animations": {"animation.njsakura.tridente.voo": {"loop": True, "bones": {"pole": {"position": [0, -24, 0], "rotation": ["90 - q.target_x_rotation", "-q.target_y_rotation", 0]}}}}})
    grava(f'{BP}/entities/{n}.json', {"format_version": "1.26.30", "minecraft:entity": be}); grava(f'{RP}/entity/{n}.entity.json', {"format_version": "1.10.0", "minecraft:client_entity": {"description": ce}})
entidade('presas', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO})
grava(f'{RP}/entity/presas.entity.json', {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": N + "presas", "materials": {"default": "fang"}, "textures": {"default": "textures/entity/illager/fangs"}, "geometry": {"default": "geometry.evocation_fang"}, "scripts": {"pre_animation": ["v.animation_progress = math.min(1.0, q.life_time / 1.1);", "v.bite_amount = (1 - math.pow(math.clamp(v.animation_progress * 2.0, 0, 1.0), 3.0)) * 0.35 * 180;", "v.y_offset = (v.animation_progress + math.sin(v.animation_progress * 2.7 * 80.0)) * 0.6 * 12.0;"], "animate": ["bite"], "scale": "v.animation_progress > 0.9 ? (1.0 - v.animation_progress) / 0.1 : 1.0"}, "animations": {"bite": "animation.evocation_fang.bite"}, "render_controllers": ["controller.render.evocation_fang"]}}})
VISUAIS.append('presas')
# servos
ALIADO = {"minecraft:persistent": {}, "minecraft:tameable": {"probability": 1.0}, "minecraft:fire_immune": {}, "minecraft:behavior.float": {"priority": 0}, "minecraft:damage_sensor": {"triggers": [{"cause": "fall", "deals_damage": "no"}, {"on_damage": {"filters": {"any_of": [{"test": "is_family", "subject": "other", "value": "player"}, {"test": "is_family", "subject": "other", "value": "njsakura_aliado"}]}}, "deals_damage": "no"}]}}
def luta(dano, vel=1.3, alcance=1.6, dist=20): return {"minecraft:attack": {"damage": dano}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": vel, "track_target": True, "reach_multiplier": alcance}, "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}, "minecraft:behavior.hurt_by_target": {"priority": 3, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "monster"}}]}, "minecraft:behavior.nearest_attackable_target": {"priority": 4, "must_see": True, "reselect_targets": True, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "monster"}, "max_dist": dist}]}, "minecraft:follow_range": {"value": dist + 8, "max": dist + 8}}
CHAO = {"minecraft:physics": {}, "minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "can_sink": False, "avoid_damage_blocks": True}, "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 0.5625}}
def servo(n, tela, ga, vida, dano, caixa, vel, assento=None, voa=False, escala=1., pre=None, tex=AT):
    g, a = ga; g.nome = n; anim(n, a); G = geo(g); LANG[f'entity.{N}{n}.name'] = tela
    comp = {"minecraft:type_family": {"family": ["njsakura_aliado", "njsakura_servo", "mob"]}, "minecraft:health": {"value": vida, "max": vida}, "minecraft:collision_box": {"width": caixa[0], "height": caixa[1]}, "minecraft:knockback_resistance": {"value": .8}, **ALIADO, **luta(dano, alcance=max(1.5, caixa[0] * 1.3), dist=30 if voa else 20)}
    segue = {"minecraft:behavior.follow_owner": {"priority": 5, "speed_multiplier": 1.2, "start_distance": 12, "stop_distance": 5 if not voa else 8, "can_teleport": True}}
    if voa:
        comp.update({"minecraft:physics": {"has_gravity": False}, "minecraft:can_fly": {}, "minecraft:jump.static": {}})
        solto = {"minecraft:movement": {"value": vel}, "minecraft:flying_speed": {"value": .18}, "minecraft:movement.fly": {}, "minecraft:navigation.fly": {"can_path_over_water": True, "can_path_from_air": True, "can_sink": False}, "minecraft:behavior.random_fly": {"priority": 8, "xz_dist": 12, "y_dist": 4, "speed_multiplier": .9, "can_land_on_trees": False}, **segue}
        monta = {"minecraft:movement": {"value": .06}, "minecraft:flying_speed": {"value": .06}, "minecraft:movement.hover": {}, "minecraft:free_camera_controlled": {"strafe_speed_modifier": .8, "backwards_movement_modifier": .5}, "minecraft:vertical_movement_action": {"vertical_velocity": .7}, "minecraft:behavior.player_ride_tamed": {"priority": 0}, "minecraft:body_rotation_always_follows_head": {}}
    else:
        comp.update(CHAO); solto = {"minecraft:movement": {"value": vel}, "minecraft:behavior.random_stroll": {"priority": 8, "speed_multiplier": .6}, **segue}
        monta = {"minecraft:movement": {"value": vel * 1.15}, "minecraft:input_ground_controlled": {}, "minecraft:behavior.player_ride_tamed": {"priority": 0}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": {"value": 1.0}}
    grupos = dict(solto=solto, parado={"minecraft:movement": {"value": 0}}, montado=monta); troca = lambda e: {"remove": {"component_groups": [N + k for k in grupos if k != e]}, "add": {"component_groups": [N + e]}}
    ev = {"minecraft:entity_spawned": {"add": {"component_groups": [N + 'solto']}}, "seguir": troca('solto'), "ficar": troca('parado'), "montou": troca('montado')}
    if assento: comp["minecraft:rideable"] = {"seat_count": len(assento), "family_types": ["player"], "interact_text": "Montar", "pull_in_entities": False, "crouching_skip_interact": True, "on_rider_enter_event": N + 'montou', "on_rider_exit_event": N + 'seguir', "seats": [{"position": list(p), "third_person_camera_radius": 9.0 if voa else 5.0, "camera_relax_distance_smoothing": 5.0, "min_rider_count": i, "max_rider_count": len(assento)} for i, p in enumerate(assento)]}
    entidade(n, comp, dict(modo=I(0, 9), escala=F(.05, 16, escala)), grupos, ev); cliente(n, G, [n, 'nasce_servo'], pre, escala="q.property('njsakura:escala')", tex=tex)
anim('nasce_servo', {"raiz": {"scale": {"0.0": [.01, .01, .01], "0.7": [.01, .01, .01], "1.05": [1.15, 1.2, 1.15], "1.25": [.96, .95, .96], "1.4": [1, 1, 1]}, "rotation": {"0.0": [0, -540, 0], "0.7": [0, -360, 0], "1.3": [0, 0, 0]}}}, 'hold_on_last_frame', animation_length=1.4)
Q = criaturas.quadrupede
servo('golem', 'Golem Cerejeira', criaturas.golem(pos), 260, 30, (2.2, 3.6), .24)
servo('lobo', 'Lobo de Pétalas', Q(pos, 'lobo', (7, 7, 15), 9, (5, -35), (6.4, 6, 6), ('pelo', 'pelo_branco', 'petalas_claras'), (4, 2.6, 4), orelha=(3.4, 2)), 60, 10, (1, 1.3), .36, [(0, 1.05, -.1)])
servo('tigre', 'Tigre de Pétalas', Q(pos, 'tigre', (9, 9, 20), 9, (4, -50), (8, 7.4, 7), ('petalas', 'petalas_claras', 'petalas_brancas'), (6, 1.8, 4), pata=3.6, orelha=(2.2, 2.4), focinho=(3, 4)), 100, 18, (1.3, 1.5), .36, [(0, 1.15, -.1)])
servo('cervo', 'Cervo Sagrado', Q(pos, 'cervo', (7, 8, 15), 14, (11, -22), (5, 5.4, 7), ('pelo', 'pelo_branco', 'casca'), (2, 2.4, 2.4), pata=2.2, chifre=.8, orelha=(3, 1.6), focinho=(3.4, 2.8)), 70, 10, (1.1, 1.8), .38, [(0, 1.4, 0)])
servo('cavalo', 'Cavalo de Pétalas', Q(pos, 'cavalo', (10, 10, 22), 13, (14, -32), (6, 6.4, 10), ('petalas_brancas', 'petalas_claras', 'casca_flor'), (5, 3, 5), pata=3.2, crina=7, orelha=(2.6, 1.6), focinho=(5, 4.4)), 90, 12, (1.4, 1.7), .4, [(0, 1.45, .1)])
servo('fenix', 'Fênix Sakura', criaturas.fenix(pos), 120, 16, (1.8, 1.8), .34, [(0, 1.3, 0)], True, 1.4); servo('dragao', 'Dragão de Pétalas', criaturas.dragao(pos), 420, 34, (3, 2.8), .4, [(0, 2.5, -1.2), (0, 2.4, .8)], True, 1.6)
servo('serpente', 'Serpente Imperial da Sakura', monstros2.serpente(pos), 600, 30, (3, 3.2), .34, [(0, 3.4, -1.6)], escala=2.2, pre=fisica.corda(monstros2.NOS, 2 * monstros2.PASSO / 16)); [ANIM.__setitem__('animation.njsakura.serpente.' + k, v) for k, v in monstros2.golpes_serpente().items()]
servo('kagune_centopeia', 'Centopeia Kakuja', kakuja.centopeia(pos), 420, 36, (2.4, 2.2), .36, [(0, 1.45, .3)], escala=1.5, pre=kakuja.VIVO + fisica.corda(kakuja.NOS - 1, kakuja.PASSO / 16)); servo('kagune_coruja', 'Coruja de Um Olho', kakuja.coruja(pos), 380, 52, (1.8, 3.4), .32, escala=1.35, pre=kakuja.VIVO); servo('besouro', 'Besouro Imperial', insetos.besouro(pos), 320, 32, (2, 1.9), .3, [(0, 1.5, 0)], escala=1.4); servo('louva', 'Louva-a-Deus Ceifador', insetos.louva(pos), 160, 40, (1.6, 2.8), .36, escala=1.5); servo('borboleta_imperial', 'Borboleta Imperial', insetos.imperial(pos), 180, 18, (2, 1.6), .36, [(0, 1.35, 0)], True, 1.2)
servo('lagarto', 'Lagarto Imperial', fauna.lagarto(pos2), 300, 30, (2, 1.5), .34, [(0, 1.05, 0)], escala=1.5, pre=fauna.PRE_LAGARTO, tex=AT2); servo('escorpiao_imperial', 'Escorpião Imperial', fauna.escorpiao_imperial(pos2), 240, 34, (2, 1.5), .32, [(0, .95, 0)], escala=1.2, tex=AT2); servo('aranha_imperial', 'Aranha Imperial', fauna.aranha_imperial(pos2), 200, 28, (2, 1.5), .38, [(0, 1.05, 0)], escala=1.2, tex=AT2); servo('naja', 'Naja Imperial', fauna.naja(pos2), 180, 26, (1.1, 2.2), .36, escala=1.3, pre=fauna.PRE_NAJA, tex=AT2); servo('libelula_imperial', 'Libélula Imperial', fauna.libelula_imperial(pos2), 150, 20, (1.8, 1.3), .42, [(0, 1.05, 0)], True, 1.3, tex=AT2)
# chapeu que voa: ele deita em cima
(g, a), (e, ae) = vestes.chapeu_voador(pos); anim('chapeu_voador', a); anim('chapeu_voador_enfeite', {k: v for k, v in ae.items() if k != 'raiz'}); anim('chapeu_cresce', {"raiz": {"scale": {"0.0": [.3, .3, .3], "0.35": [.42, .3, .42], "0.7": [1.18, .8, 1.18], "0.9": [.92, 1.12, .92], "1.1": [1.03, .97, 1.03], "1.3": [1, 1, 1]}, "rotation": {"0.0": [180, 0, 0], "0.35": [180, 360, 0], "0.7": [0, 900, 0], "1.1": [0, 1080, 0]}}}, 'hold_on_last_frame', animation_length=1.3); LANG[f'entity.{N}chapeu_voador.name'] = 'Chapéu Voador'
MONTA_AR = {"minecraft:movement": {"value": .05}, "minecraft:flying_speed": {"value": .05}, "minecraft:movement.hover": {}, "minecraft:free_camera_controlled": {"strafe_speed_modifier": .9, "backwards_movement_modifier": .6}, "minecraft:vertical_movement_action": {"vertical_velocity": .5}, "minecraft:behavior.player_ride_tamed": {"priority": 0}, "minecraft:body_rotation_always_follows_head": {}}
entidade('chapeu_voador', {"minecraft:type_family": {"family": ["njsakura_aliado", "inanimate"]}, "minecraft:health": {"value": 200, "max": 200}, "minecraft:collision_box": {"width": 1.9, "height": .45}, "minecraft:physics": {"has_gravity": False}, "minecraft:can_fly": {}, "minecraft:jump.static": {}, "minecraft:persistent": {}, "minecraft:fire_immune": {}, "minecraft:is_tamed": {}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, **MONTA_AR,
    "minecraft:rideable": {"seat_count": 1, "family_types": ["player"], "interact_text": "Deitar no chapéu", "pull_in_entities": False, "seats": [{"position": [0, .3, 0], "third_person_camera_radius": 5.5, "camera_relax_distance_smoothing": 5.0}]}}, PV)
cliente('chapeu_voador', {"default": geo(g), "sobre": geo(e)}, ['chapeu_voador', 'chapeu_voador_enfeite', 'chapeu_cresce'], rc=["controller.render.njsakura.simples", "controller.render.njsakura.sobre"], tex={"default": CH, "sobre": AT}, escala="q.property('njsakura:escala')")
(g, a), (e, ae) = vestes.chapeu_guarda(pos); anim('chapeu_guarda', a); anim('chapeu_guarda_enfeite', {k: v for k, v in ae.items() if k not in a}); VISUAIS.append('chapeu_guarda')
entidade('chapeu_guarda', {"minecraft:type_family": {"family": ["njsakura_visual", "inanimate"]}, **PARADO}, PV); cliente('chapeu_guarda', {"default": geo(g), "sobre": geo(e)}, ['chapeu_guarda', 'chapeu_guarda_enfeite'], rc=["controller.render.njsakura.simples", "controller.render.njsakura.sobre"], tex={"default": CH, "sobre": AT}, escala="q.property('njsakura:some')?0.001:q.property('njsakura:escala')")
# gente da vila: corpo de jogador, skin propria
os.makedirs(f'{RP}/textures/njsakura/gente', exist_ok=True); NG = len(gente.TODOS)
for i in range(NG): gente.skin(i).save(f'{RP}/textures/njsakura/gente/g{i}.png'); grava(f'{RP}/models/entity/gente_{i}.geo.json', gente.modelo(i))
anim('gente', gente.anims()); [ANIM.__setitem__('animation.njsakura.povo.' + k, v) for k, v in gente.golpes().items()]; GARMA = geo(gente.arma(pos))
anim('povo_reverencia', {"waist": {"rotation": {"0": [0, 0, 0], "0.35": [34, 0, 0], "1.2": [36, 0, 0], "1.6": [0, 0, 0]}}, "head": {"rotation": {"0": [0, 0, 0], "0.4": [18, 0, 0], "1.2": [18, 0, 0], "1.6": [0, 0, 0]}}}, loop=False, animation_length=1.6)
LANG[f'entity.{N}aldeao.name'] = 'Morador da Vila Sakura'
gen = {"minecraft:movement": {"value": .28}, "minecraft:navigation.walk": {"can_path_over_water": True, "can_open_doors": True, "can_pass_doors": True, "avoid_damage_blocks": True}, "minecraft:behavior.open_door": {"priority": 6, "close_door_after": True}}
grupos = {"trabalho": {"minecraft:movement": {"value": 0}}, "guerra": {**gen, **luta(12, 1.25, 1.7, 26), "minecraft:behavior.random_stroll": {"priority": 8, "speed_multiplier": .7}}, "segue": {**gen, **luta(12, 1.25, 1.7, 22), "minecraft:behavior.follow_owner": {"priority": 5, "speed_multiplier": 1.25, "start_distance": 7, "stop_distance": 3, "can_teleport": True}}, "crianca": {**gen, "minecraft:scale": {"value": .62}, "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": 1.3, "interval": 40}}, "aluno": {"minecraft:movement": {"value": 0}, "minecraft:scale": {"value": .62}}, "jovem": {"minecraft:movement": {"value": 0}, "minecraft:scale": {"value": .82}},
    "hashira": {**gen, **luta(22, 1.7, 2, 32), "minecraft:movement": {"value": .36}, "minecraft:health": {"value": 320, "max": 320}, "minecraft:knockback_resistance": {"value": .7}, "minecraft:behavior.random_stroll": {"priority": 8, "speed_multiplier": .6, "interval": 200}}, "hashira_segue": {**gen, **luta(22, 1.7, 2, 32), "minecraft:movement": {"value": .36}, "minecraft:health": {"value": 320, "max": 320}, "minecraft:knockback_resistance": {"value": .7}, "minecraft:behavior.follow_owner": {"priority": 5, "speed_multiplier": 1.4, "start_distance": 7, "stop_distance": 3, "can_teleport": True}}, "hashira_treino": {"minecraft:movement": {"value": 0}, "minecraft:health": {"value": 320, "max": 320}}}
troca = lambda e: {"remove": {"component_groups": [N + k for k in grupos if k != e]}, "add": {"component_groups": [N + e]}}
entidade('aldeao', {"minecraft:type_family": {"family": ["njsakura_aliado", "njsakura_povo", "mob"]}, "minecraft:health": {"value": 80, "max": 80}, "minecraft:collision_box": {"width": .6, "height": 1.85}, **{k: v for k, v in CHAO.items() if 'navigation' not in k}, **{k: v for k, v in ALIADO.items()}, "minecraft:nameable": {"always_show": False, "allow_name_tag_renaming": False}, "minecraft:behavior.look_at_player": {"priority": 9, "look_distance": 7}, "minecraft:breathable": {"breathes_water": True, "breathes_air": True}, "minecraft:interact": {"interactions": [{"interact_text": "Conversar", "on_interact": {"filters": {"test": "is_family", "subject": "other", "value": "player"}, "event": N + 'nada', "target": "self"}}]}},
    dict(oficio=I(0, len(povo.OFICIOS) - 1), mulher=B(), andando=B(), acao=I(0, 19), porte=I(0, 5), pele=I(0, NG - 1), arma=I(0, 2)), grupos, {"minecraft:entity_spawned": {"add": {"component_groups": [N + 'trabalho']}}, "nada": {}, "trabalhar": troca('trabalho'), "guardar": troca('guerra'), "acompanhar": troca('segue'), "brincar": troca('crianca'), "estudar": troca('aluno'), "crescer": troca('jovem'), "hashira": troca('hashira'), "hashira_segue": troca('hashira_segue'), "hashira_treino": troca('hashira_treino')})
cliente('aldeao', {**{f'g{i}': f'geometry.njsakura.gente_{i}' for i in range(NG)}, 'arma': GARMA}, ['gente'], pre=gente.PRE, tex={**{f'g{i}': TEX + f'gente/g{i}' for i in range(NG)}, 'arma': AT}, rc=["controller.render.njsakura.povo", {"controller.render.njsakura.povo_arma": "q.property('njsakura:arma')==1"}])
d = json.load(open(RP + '/entity/aldeao.entity.json')); D = d['minecraft:client_entity']['description']; D['scripts']['initialize'] = gente.INI; D['enable_attachables'] = True
grava(RP + '/entity/aldeao.entity.json', d)
# ---------- Onis: o mesmo corpo de gente, com chifre, garra, clava e armadura que eles mesmos forjam ----------
LANG[f'entity.{N}oni.name'] = 'Oni'; GKAN, GCOU = geo(gente.kanabo(pos)), geo(gente.couraca(pos)); ON = list(gente.ONIS); CLASSES = [(70, 7, .27, .6, 1.85), (110, 12, .3, .65, 2), (240, 20, .34, .8, 2.3), (620, 32, .38, 1.1, 2.9), (1200, 46, .42, 1.5, 3.9)]   # vida, dano, velocidade, caixa
_mau = lambda q: {"any_of": [{"test": "is_family", "subject": "other", "value": k} for k in q]}
grupos = {f'classe{i}': {"minecraft:health": {"value": v, "max": v}, "minecraft:collision_box": {"width": w, "height": h}, "minecraft:knockback_resistance": {"value": (.1, .25, .6, .9, 1)[i]}} for i, (v, dn, _, w, h) in enumerate(CLASSES)}
grupos.update({"mau": {"minecraft:type_family": {"family": ["njsakura_oni", "monster", "mob"]}}, "bom": {"minecraft:type_family": {"family": ["njsakura_oni", "njsakura_aliado", "mob"]}, "minecraft:damage_sensor": ALIADO["minecraft:damage_sensor"]}, "vida": {"minecraft:movement": {"value": 0}}})
for i, (_, dn, vel, _, _) in enumerate(CLASSES):
    alcance = (1.5, 1.6, 1.8, 2, 2.2)[i]; corre = {**gen, "minecraft:movement": {"value": vel}}
    # o dano vem junto com a caçada: ligado depois, em outro grupo, o golpe corpo a corpo nem sai do lugar
    grupos[f'caca{i}'] = {**corre, "minecraft:attack": {"damage": dn}, "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.25, "track_target": True, "reach_multiplier": alcance}, "minecraft:behavior.hurt_by_target": {"priority": 1, "entity_types": [{"filters": {"test": "is_family", "subject": "other", "operator": "not", "value": "njsakura_oni"}}]}, "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "entity_types": [{"filters": _mau(["player", "njsakura_povo", "njsakura_servo"]), "max_dist": 34}]}, "minecraft:follow_range": {"value": 48, "max": 48}, "minecraft:behavior.random_stroll": {"priority": 8, "speed_multiplier": .8}}
    grupos[f'aliado{i}'] = {**corre, **luta(dn, 1.25, alcance, 26), "minecraft:behavior.follow_owner": {"priority": 5, "speed_multiplier": 1.25, "start_distance": 8, "stop_distance": 4, "can_teleport": True}}
_jeitos = ['vida'] + [f'{k}{i}' for k in ('caca', 'aliado') for i in range(5)]; _so = lambda l, e: {"remove": {"component_groups": [N + k for k in l if k != e]}, "add": {"component_groups": [N + e]}}
entidade('oni', {"minecraft:health": {"value": 70, "max": 70}, "minecraft:collision_box": {"width": .6, "height": 1.85}, **{k: v for k, v in CHAO.items() if 'navigation' not in k}, "minecraft:persistent": {}, "minecraft:tameable": {"probability": 1.0}, "minecraft:behavior.float": {"priority": 0}, "minecraft:breathable": {"breathes_water": True, "breathes_air": True}, "minecraft:fire_immune": {}, "minecraft:nameable": {"always_show": False, "allow_name_tag_renaming": False}, "minecraft:behavior.look_at_player": {"priority": 9, "look_distance": 9}, "minecraft:interact": {"interactions": [{"interact_text": "Falar", "on_interact": {"filters": {"test": "is_family", "subject": "other", "value": "player"}, "event": N + 'nada', "target": "self"}}]}},
    dict(classe=I(0, 4), mulher=B(), andando=B(), acao=I(0, 19), porte=I(0, 5), pele=I(0, len(ON) - 1), arma=I(0, 2), couraca=B(), escala=F(.05, 4, 1)), grupos, {"minecraft:entity_spawned": {"add": {"component_groups": [N + 'vida', N + 'mau']}}, "nada": {}, "viver": _so(_jeitos, 'vida'), "ser_mau": _so(['mau', 'bom'], 'mau'), "ser_bom": _so(['mau', 'bom'], 'bom'), **{f'classe{i}': _so([f'classe{k}' for k in range(5)], f'classe{i}') for i in range(5)}, **{k: _so(_jeitos, k) for k in _jeitos[1:]}})
cliente('oni', {**{f'g{i}': f'geometry.njsakura.gente_{gente.NO + i}' for i in range(len(ON))}, 'arma': GARMA, 'kanabo': GKAN, 'couraca': GCOU}, ['gente'], pre=gente.PRE, escala="q.property('njsakura:escala')", tex={**{f'g{i}': TEX + f'gente/g{gente.NO + i}' for i in range(len(ON))}, 'arma': AT}, rc=["controller.render.njsakura.oni", {"controller.render.njsakura.povo_arma": "q.property('njsakura:arma')==1"}, {"controller.render.njsakura.oni_kanabo": "q.property('njsakura:arma')==2"}, {"controller.render.njsakura.oni_couraca": "q.property('njsakura:couraca')"}])
d = json.load(open(RP + '/entity/oni.entity.json')); D = d['minecraft:client_entity']['description']; D['scripts']['initialize'] = gente.INI; D['enable_attachables'] = True
grava(RP + '/entity/oni.entity.json', d)
grava(RP + '/render_controllers/njsakura.render_controllers.json', {"format_version": "1.10.0", "render_controllers": {
    "controller.render.njsakura.simples": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}, "controller.render.njsakura.sobre": {"geometry": "Geometry.sobre", "materials": [{"*": "Material.default"}], "textures": ["Texture.sobre"]}, "controller.render.njsakura.ceu": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], "ignore_lighting": True},
    "controller.render.njsakura.povo": {"arrays": {"geometries": {"Array.g": [f'Geometry.g{i}' for i in range(NG)]}, "textures": {"Array.t": [f'Texture.g{i}' for i in range(NG)]}}, "geometry": "Array.g[q.property('njsakura:pele')]", "materials": [{"*": "Material.default"}], "textures": ["Array.t[q.property('njsakura:pele')]"]},
    **{f'controller.render.njsakura.tomba_{k}': {"arrays": {"textures": {"Array.t": [f'Texture.{k}{i}' for i in range(len(_mad))]}}, "geometry": f'Geometry.{k}', "materials": [{"*": "Material.default"}], "textures": ["Array.t[q.property('njsakura:madeira')]"]} for k in _g},
    'controller.render.njsakura.bau_vivo': {"arrays": {"textures": {"Array.t": [f'Texture.t{i}' for i in range(len(blocos_vivos.BAUS))]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.t[q.property('njsakura:modelo')]"]},
    **{f'controller.render.njsakura.bloco_{k}': {"arrays": {"textures": {"Array.t": [f'Texture.t{i}' for i in range(len(TBL))]}}, "geometry": f'Geometry.{k}', "materials": [{"*": "Material.default"}], "textures": [f"Array.t[q.property('njsakura:{k}')]"]} for k in blocos_vivos.GEO},
    "controller.render.njsakura.oni": {"arrays": {"geometries": {"Array.g": [f'Geometry.g{i}' for i in range(len(ON))]}, "textures": {"Array.t": [f'Texture.g{i}' for i in range(len(ON))]}}, "geometry": "Array.g[q.property('njsakura:pele')]", "materials": [{"*": "Material.default"}], "textures": ["Array.t[q.property('njsakura:pele')]"]},
    **{f'controller.render.njsakura.oni_{k}': {"geometry": "Geometry." + k, "materials": [{"*": "Material.default"}], "textures": ["Texture.arma"]} for k in ('kanabo', 'couraca')},
    "controller.render.njsakura.povo_arma": {"geometry": "Geometry.arma", "materials": [{"*": "Material.default"}], "textures": ["Texture.arma"]}}})
# ---------- animacoes do jogador ----------
ANIM.update(animacoes.tudo())
import fiscal
for f in os.listdir(RP + '/animations'):   # as das transformacoes ja estao gravadas: entram na mesma separacao
    p = f'{RP}/animations/{f}'; ANIM.update(json.load(open(p, encoding='utf8'))['animations']); os.remove(p)
porarq = {}
import glob
usa = lambda pasta, chave: {a for p in glob.glob(f'{RP}/{pasta}/**/*.json', recursive=True) for a in json.load(open(p, encoding='utf8'))[chave]['description'].get('animations', {}).values()}
VESTIDAS, SOLTAS = usa('attachables', 'minecraft:attachable'), usa('entity', 'minecraft:client_entity')
for a in VESTIDAS:   # peca vestida nao enxerga a variavel do jogador; ela e publica e se le assim, como faz a lanca do proprio jogo
    if a in ANIM and 'attack_time' in json.dumps(ANIM[a]): assert a not in SOLTAS, a; ANIM[a] = json.loads(re.sub(r'(?<!->)\bv(ariable)?\.attack_time', 'c.owning_entity->v.attack_time', json.dumps(ANIM[a])))
# as contas com a letra que o jogo aceita, e cada peca vestida em camadas: a onda pura nunca depende das reacoes nem da fisica
for a in ANIM: ANIM[a]['bones'] = limpa(ANIM[a]['bones'])
PARTIDAS = {}
for p in glob.glob(f'{RP}/attachables/**/*.json', recursive=True):
    J = json.load(open(p, encoding='utf8')); D = J['minecraft:attachable']['description']; s = D.get('scripts', {}); pre = s.get('pre_animation')
    if not pre or not D['identifier'].startswith(N): continue
    s['pre_animation'] = pre = limpa(pre); an = []
    for x in s['animate']:
        an.append(x); a = D['animations'].get(x if isinstance(x, str) else '')
        if a is None or a not in ANIM or 'v.' not in json.dumps(ANIM[a]['bones']) or a in SOLTAS: continue
        if a not in PARTIDAS: PARTIDAS[a] = molang.camadas(ANIM[a]['bones'], pre, s.get('initialize', ()))
        for q, c in (('r', PARTIDAS[a][1]), ('f', PARTIDAS[a][2])):
            if c: D['animations'][x + q] = f'{a}_{q}'; an.append(x + q)
        if not PARTIDAS[a][0]: an.remove(x); del D['animations'][x]
    s['animate'] = an; json.dump(J, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
for a, C in PARTIDAS.items():
    b = ANIM.pop(a)
    for q, c in (('', C[0]), ('_r', C[1]), ('_f', C[2])):
        if c: ANIM[a + q] = {**b, "bones": c}
for p in glob.glob(f'{RP}/entity/*.json'):
    J = json.load(open(p, encoding='utf8')); s = J['minecraft:client_entity']['description'].get('scripts', {}); s.update(limpa({k: s[k] for k in ('pre_animation', 'initialize') if k in s})); json.dump(J, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
for k, v in ANIM.items():
    if v['bones']: porarq.setdefault(fiscal.arquivo(k), {})[k] = v
for k, v in porarq.items(): grava(f'{RP}/animations/{k}.animation.json', {"format_version": "1.8.0", "animations": v})
# ---------- particulas ----------
def particula(n, taxa, forma, vida, tam, mov, quad=(0, 0), tex='p_petalas', cor=None, mat='particles_alpha', emissor=None, quadros=True, luz=False):
    u = [32 * quad[0], 0] if tex == 'p_petalas' else [0, 0]; T = [256, 64] if tex == 'p_petalas' else [64, 64]; S = [32, 32] if tex == 'p_petalas' else [64, 64]
    uv = {"texture_width": T[0], "texture_height": T[1], "flipbook": {"base_UV": [0, 0], "size_UV": S, "step_UV": [32, 0], "frames_per_second": 9, "max_frame": 4, "stretch_to_lifetime": False, "loop": True}} if quadros else {"texture_width": T[0], "texture_height": T[1], "uv": u, "uv_size": S}
    c = {"minecraft:emitter_lifetime_once": {"active_time": emissor or .1}, **taxa, **forma, "minecraft:particle_lifetime_expression": {"max_lifetime": vida}, "minecraft:particle_appearance_billboard": {"size": [tam, tam], "facing_camera_mode": "rotate_xyz", "uv": uv}, **mov}
    if cor: c["minecraft:particle_appearance_tinting"] = {"color": cor}
    if luz: c["minecraft:particle_appearance_lighting"] = {}
    grava(f'{RP}/particles/{n}.json', {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": N + n, "basic_render_parameters": {"material": mat, "texture": TEX + tex}}, "components": c}})
inst = lambda n: {"minecraft:emitter_rate_instant": {"num_particles": n}}; ponto = lambda v='[0,0,0]': {"minecraft:emitter_shape_point": {}}
esf = lambda r, d='outwards', sup=False: {"minecraft:emitter_shape_sphere": {"radius": r, "direction": d, "surface_only": sup}}; caixa = lambda x, y, z: {"minecraft:emitter_shape_box": {"half_dimensions": [x, y, z], "direction": ["math.random(-1,1)", "math.random(-0.4,0.6)", "math.random(-1,1)"]}}
dis = lambda x, y, z: {"minecraft:emitter_shape_disc": {"radius": x, "plane_normal": "y", "surface_only": True, "direction": "outwards"}}
din = lambda v, ac=(0, -1.2, 0), dr=1.2, gira=True: {"minecraft:particle_initial_speed": v, "minecraft:particle_motion_dynamic": {"linear_acceleration": list(ac), "linear_drag_coefficient": dr}, **({"minecraft:particle_initial_spin": {"rotation": "math.random(0,360)", "rotation_rate": "math.random(-160,160)"}} if gira else {})}
cai = {"minecraft:particle_motion_parametric": {"relative_position": ["math.sin(v.particle_age*50+v.particle_random_2*360)*1.4+v.particle_age*0.6", "-v.particle_age*(0.75+v.particle_random_3*0.6)", "math.cos(v.particle_age*44+v.particle_random_1*360)*1.4"], "rotation": "v.particle_random_4*360+v.particle_age*70"}}
z = lambda a, b: f"({a}+v.particle_random_1*{b})"
particula('petala', inst(1), esf(.3), 'math.random(1.2,2.4)', z(.06, .07), din('math.random(0.2,0.9)')); particula('petalas', inst(8), esf(.7), 'math.random(1.2,2.6)', z(.07, .08), din('math.random(0.6,2.4)'))
particula('estouro', inst(46), esf(.5), 'math.random(1.2,3)', z(.08, .1), din('math.random(4,11)', (0, -2.4, 0), 2.2)); particula('explosao', inst(120), esf(1.4), 'math.random(1.6,3.6)', z(.1, .14), din('math.random(8,22)', (0, -2, 0), 2))
particula('chuva', inst(26), caixa(16, 8, 16), 'math.random(5,8)', z(.06, .07), cai); particula('chuva_farta', inst(70), caixa(30, 14, 30), 'math.random(7,11)', z(.08, .1), cai)
particula('rastro', inst(3), esf(.35), 'math.random(0.7,1.5)', z(.05, .06), din('math.random(0.1,0.5)', (0, -.5, 0))); particula('onda', inst(64), dis(1, 0, 0), 'math.random(0.7,1.3)', z(.09, .09), din('math.random(13,17)', (0, .6, 0), 2.4))
particula('redemoinho', inst(40), {"minecraft:emitter_shape_point": {}}, '1.5', z(.07, .08), {"minecraft:particle_motion_parametric": {"relative_position": ["math.cos(v.particle_age*520+v.particle_random_1*360)*(1.7-v.particle_age*0.95)", "v.particle_random_2*2.4+v.particle_age*0.5", "math.sin(v.particle_age*520+v.particle_random_1*360)*(1.7-v.particle_age*0.95)"], "rotation": "v.particle_age*400"}})
particula('redemoinho_grande', inst(120), {"minecraft:emitter_shape_point": {}}, '2.4', z(.12, .14), {"minecraft:particle_motion_parametric": {"relative_position": ["math.cos(v.particle_age*360+v.particle_random_1*360)*(6-v.particle_age*2)", "v.particle_random_2*9+v.particle_age", "math.sin(v.particle_age*360+v.particle_random_1*360)*(6-v.particle_age*2)"], "rotation": "v.particle_age*400"}})
particula('junta', inst(30), esf(3.4, 'inwards', True), '0.55', z(.07, .07), din('6', (0, 0, 0), 0)); particula('flor', inst(3), esf(.5), 'math.random(1.4,2.4)', z(.12, .1), din('math.random(0.3,1)', (0, -.7, 0)), (4, 0), quadros=False)
particula('brilho', inst(3), esf(.5), 'math.random(0.5,1)', "(0.12+v.particle_random_1*0.12)*math.sin(v.particle_age/v.particle_lifetime*180)", din('math.random(0.05,0.3)', (0, .3, 0), 1, False), (6, 0), quadros=False, cor=[1, .82, .92, 1], mat='particles_add')
particula('luz', inst(1), ponto(), '0.5', "0.9*(1-v.particle_age/v.particle_lifetime)", din('0', (0, 0, 0), 0, False), (5, 0), quadros=False, cor=[1, .5, .74, 1], mat='particles_add'); particula('anel', inst(1), ponto(), '0.55', "0.3+v.particle_age*7", din('0', (0, 0, 0), 0, False), (7, 0), quadros=False, cor=[1, .7, .85, "1-v.particle_age/v.particle_lifetime"])
particula('nevoa', inst(5), caixa(3, 1, 3), 'math.random(4,7)', "1.6+v.particle_random_1*1.8+v.particle_age*0.3", {"minecraft:particle_initial_speed": "math.random(0.1,0.35)", "minecraft:particle_motion_dynamic": {"linear_acceleration": [.05, .02, 0]}}, tex='p_nevoa', quadros=False, cor=[1, .93, .96, "math.sin(v.particle_age/v.particle_lifetime*180)*0.55"], mat='particles_blend'); particula('nevoa_densa', inst(16), caixa(9, 2.4, 9), 'math.random(5,9)', "2.6+v.particle_random_1*2.6", {"minecraft:particle_initial_speed": "math.random(0.1,0.4)", "minecraft:particle_motion_dynamic": {"linear_acceleration": [.06, .02, .03]}}, tex='p_nevoa', quadros=False, cor=[1, .92, .96, "math.sin(v.particle_age/v.particle_lifetime*180)*0.7"], mat='particles_blend')
particula('furia', inst(5), esf(.6), 'math.random(0.5,1.1)', z(.07, .08), din('math.random(0.4,1.4)', (0, 3.4, 0), 1.2), cor=[1, .42, .55, 1]); particula('corrida', inst(6), caixa(.4, .1, .4), 'math.random(0.6,1.3)', z(.07, .07), din('math.random(0.8,2.2)', (0, 1, 0), 1.8))
# a aura: cada petala tem a sua orbita, nasce com a velocidade dele e segue sozinha. Quem move e o jogo, quadro a quadro
ang = "(v.particle_random_1*360+v.particle_age*v.giro*(0.7+v.particle_random_2*0.6))"; rr = "(v.raio*(0.62+v.particle_random_3*0.76)+math.sin(v.particle_age*150+v.particle_random_2*360)*0.2)"
particula('aura', inst("v.qtd"), ponto(), 'math.random(1.1,1.9)', "(0.075+v.particle_random_1*0.075)*math.min(1,math.sin(v.particle_age/v.particle_lifetime*180)*1.8)", {"minecraft:particle_motion_parametric": {"relative_position": [f"math.cos({ang})*{rr}+v.vx*v.particle_age", "v.particle_random_4*v.alto+math.sin(v.particle_age*130+v.particle_random_1*360)*0.24+v.vy*v.particle_age", f"math.sin({ang})*{rr}+v.vz*v.particle_age"], "rotation": "v.particle_random_4*360+math.sin(v.particle_age*170+v.particle_random_2*360)*110"}})
particula('po_borboleta', inst(3), esf(.2), 'math.random(0.5,1.1)', "(0.06+v.particle_random_1*0.09)*math.sin(v.particle_age/v.particle_lifetime*180)", din('math.random(0.1,0.5)', (0, -.7, 0), 1.4, False), (6, 0), quadros=False, cor=[.9, .5, 1, 1], mat='particles_add'); particula('vagalume', inst("v.qtd"), ponto(), 'math.random(2,4)', "(0.07+v.particle_random_1*0.08)*(0.35+math.abs(math.sin(v.particle_age*220+v.particle_random_2*360)))*math.min(1,(v.particle_lifetime-v.particle_age)*3)", {"minecraft:particle_motion_parametric": {"relative_position": ["math.cos(v.particle_random_1*360+v.particle_age*30)*v.raio*v.particle_random_3+math.sin(v.particle_age*90)*0.4", "v.particle_random_2*3+math.sin(v.particle_age*80+v.particle_random_4*360)*0.5", "math.sin(v.particle_random_1*360+v.particle_age*30)*v.raio*v.particle_random_3"]}}, (6, 0), quadros=False, cor=[1, .95, .45, 1], mat='particles_add')
_p = 'v.particle_random_1'; _a, _b, _c = ('(v.particle_random_%d-0.5)*2' % i for i in (2, 3, 4)); _lado = '(v.particle_random_4>0.5?1:-1)'   # em que pedaco do corpo cada ponto nasce: tronco, bracos, pernas, nuca
_lx = f"({_p}<0.34?{_a}*0.27:({_p}<0.6?{_lado}*0.38+{_a}*0.12:({_p}<0.9?{_lado}*0.13+{_a}*0.12:{_a}*0.27)))"; _ly = f"({_p}<0.34?1.1+{_b}*0.38:({_p}<0.6?1.05+{_b}*0.42:({_p}<0.9?0.4+{_b}*0.4:1.72+{_b}*0.24)))"; _lz = f"({_p}<0.9?{_c}*0.17:-0.12-math.abs({_c})*0.17)"
particula('corpo_luz', inst('v.qtd'), ponto(), 'v.tempo*(0.6+v.particle_random_2*0.6)', "v.tam*(0.6+v.particle_random_3*0.8)*math.sin(v.particle_age/v.particle_lifetime*180)", {"minecraft:particle_motion_parametric": {"relative_position": [f"-{_lx}*math.cos(v.giro)-{_lz}*math.sin(v.giro)+v.vx*v.particle_age", f"{_ly}+(v.sobe+v.vy)*v.particle_age", f"-{_lx}*math.sin(v.giro)+{_lz}*math.cos(v.giro)+v.vz*v.particle_age"]}}, (6, 0), quadros=False, cor=['v.r', 'v.g', 'v.b', 1], mat='particles_add')
particula('esteira', inst(5), esf(.55), 'math.random(0.9,2)', "(0.08+v.particle_random_1*0.08)*math.sin(v.particle_age/v.particle_lifetime*180)", din('math.random(0.3,1.3)', (0, -.5, 0), 1.4))
for n, cor in dict(rosa=[1, .55, .78, 1], **criaturas.TINTAS).items():
    particula('fagulha_' + n, inst(12), esf(.35), 'math.random(0.25,0.65)', "(0.1+v.particle_random_1*0.12)*(1-v.particle_age/v.particle_lifetime)", din('math.random(3,9)', (0, -3, 0), 3.4, False), (6, 0), quadros=False, cor=cor, mat='particles_add')
    particula('sopro_' + n, inst(34), ponto(), '0.9', "(0.12+v.particle_random_1*0.14)*math.sin(v.particle_age/v.particle_lifetime*180)", {"minecraft:particle_motion_parametric": {"relative_position": ["math.cos(v.particle_age*640+v.particle_random_1*360)*(0.5+v.particle_age*2.2)", "v.particle_random_2*1.9+v.particle_age*0.7", "math.sin(v.particle_age*640+v.particle_random_1*360)*(0.5+v.particle_age*2.2)"]}}, (6, 0), quadros=False, cor=cor, mat='particles_add')
    particula('clarao_' + n, inst(1), ponto(), '0.28', "1.5*(1-v.particle_age/v.particle_lifetime)", din('0', (0, 0, 0), 0, False), (5, 0), quadros=False, cor=cor, mat='particles_add')
# as que o script comanda: rio de petalas (de um ponto a outro), esfera, muralha em anel, subida do chao e corte de luz
def comando(n, vida, tam, pos_, giro="v.particle_random_4*360+v.particle_age*300", **k):
    if n != 'luzes':
        for c_, cor in criaturas.TINTAS.items(): particula(f'{n}_{c_}', inst("v.qtd"), ponto(), vida, f"1.5*{tam}", {"minecraft:particle_motion_parametric": {"relative_position": pos_}}, quad=(6, 0), quadros=False, cor=cor, mat='particles_add')
    particula(n, inst("v.qtd"), ponto(), vida, tam, {"minecraft:particle_motion_parametric": {"relative_position": pos_, "rotation": giro}}, **k)
u_ = "math.min(1,v.particle_age/v.particle_lifetime)"; some_ = f"math.min(1,math.sin({u_}*180)*2.2)"; r1, r2, r3 = (f"v.particle_random_{i}" for i in (1, 2, 3)); fase = f"({r1}*360+{u_}*v.giro)"
comando('rio', "v.tempo*(0.75+v.particle_random_1*0.5)", f"(0.09+{r2}*0.1)*{some_}", [f"v.dx*{u_}+math.sin({fase})*v.abre*(0.3+{r3})*math.sin({u_}*180)", f"v.dy*{u_}+math.cos({fase})*v.abre*(0.3+{r3})*math.sin({u_}*180)", f"v.dz*{u_}+math.sin({fase}+90)*v.abre*(0.3+{r2})*math.sin({u_}*180)"])
esp = f"(v.r0+(v.r1-v.r0)*{u_})"; al = f"math.asin({r2}*1.96-0.98)"
comando('esfera', "v.tempo*(0.85+v.particle_random_3*0.3)", f"(0.1+{r3}*0.1)*{some_}", [f"math.cos({al})*math.cos({fase})*{esp}", f"({r2}*1.96-0.98)*{esp}", f"math.cos({al})*math.sin({fase})*{esp}"])
comando('muralha', "v.tempo*(0.8+v.particle_random_3*0.4)", f"(0.12+{r3}*0.14)*{some_}", [f"math.cos({fase})*(v.r0+{r3}*0.7)", f"{r2}*v.alto+math.sin({u_}*360+{r1}*360)*0.3", f"math.sin({fase})*(v.r0+{r3}*0.7)"])
comando('subida', "v.tempo*(0.7+v.particle_random_3*0.6)", f"(0.08+{r3}*0.1)*{some_}", [f"math.cos({fase})*v.r0*math.sqrt({r2})", f"{u_}*v.alto*(0.6+{r3}*0.8)", f"math.sin({fase})*v.r0*math.sqrt({r2})"])
comando('luzes', "v.tempo*(0.7+v.particle_random_3*0.6)", f"(0.07+{r3}*0.1)*{some_}", [f"math.cos({fase})*v.r0*math.sqrt({r2})", f"{u_}*v.alto*(0.6+{r3}*0.8)", f"math.sin({fase})*v.r0*math.sqrt({r2})"], giro="0", quad=(6, 0), quadros=False, cor=[1, .8, .9, 1], mat='particles_add')
# ---------- neblinas ----------
def nevoa(n, a, b, cor): grava(f'{RP}/fogs/{n}.json', {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": N + n}, "distance": {m: {"fog_start": a if m != 'water' else 0, "fog_end": b if m != 'water' else 50, "fog_color": cor, "render_distance_type": "fixed"} for m in ('air', 'weather', 'water')}}})
nevoa('jardim', 150, 520, '#fbdfea'); nevoa('espaco', 300, 900, '#07040f'); nevoa('silencio', 6, 60, '#0b0d18'); nevoa('veu', 2, 26, '#f6e6ee'); nevoa('furia', 26, 120, '#a8325c')
# ---------- blocos ----------
TERR, FLIP, SOM = {}, [], {"format_version": "1.21.40"}
def tb(n, im, quadros=1):
    imagem(f'{RP}/{TEX}blocos/{n}.png', im); TERR['njsakura_' + n] = {"textures": TEX + 'blocos/' + n}
    if quadros > 1: FLIP.append({"flipbook_texture": TEX + 'blocos/' + n, "atlas_tile": 'njsakura_' + n, "ticks_per_frame": 4, "blend_frames": True})
def ladr(t): x, y = pos[t]; return A.im.crop((x, y, x + 32, y + 32))
from PIL import Image
def opaco(im): im = im.convert('RGBA'); im.putalpha(255); return im
tb('petalas', opaco(ladr('petalas'))); tb('petalas_claras', opaco(ladr('petalas_claras'))); topo, lado, terra = blocos_arte.grama(); tb('grama_topo', topo); tb('grama_lado', lado); tb('grama_baixo', terra); tb('cristal', blocos_arte.cristal(), 16); tb('minerio', blocos_arte.minerio('stone.png', 1), 16); tb('minerio_fundo', blocos_arte.minerio('deepslate/deepslate.png', 2), 16)
def bloco(n, tela, tex, som, seg, luz=0, cor='#f4a0c4', loot=None, ferramenta=None, cat='nature', expl=6):
    m = {"*": {"texture": 'njsakura_' + tex, "render_method": "opaque"}} if isinstance(tex, str) else {k: {"texture": 'njsakura_' + v, "render_method": "opaque"} for k, v in tex.items()}
    c = {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": m, "minecraft:destructible_by_mining": {"seconds_to_destroy": seg, **({"item_specific_speeds": [{"item": {"tags": "q.any_tag('minecraft:is_pickaxe')"}, "destroy_speed": seg / 5}]} if ferramenta else {})}, "minecraft:destructible_by_explosion": {"explosion_resistance": expl}, "minecraft:map_color": cor}
    if luz: c["minecraft:light_emission"] = luz
    if loot: c["minecraft:loot"] = loot
    grava(f'{BP}/blocks/{n}.json', {"format_version": "1.21.120", "minecraft:block": {"description": {"identifier": N + n, "menu_category": {"category": cat}}, "components": c}}); SOM[N + n] = {"sound": som}; LANG[f'tile.{N}{n}.name'] = tela
bloco('petalas', 'Bloco de Pétalas', 'petalas', 'cherry_leaves', .4); bloco('petalas_claras', 'Bloco de Pétalas Claras', 'petalas_claras', 'cherry_leaves', .4, cor='#ffd6e6'); bloco('grama_florida', 'Grama Florida', {'up': 'grama_topo', 'down': 'grama_baixo', '*': 'grama_lado'}, 'grass', .6, cor='#8cc070'); bloco('cristal', 'Bloco de Cristal Sakura', 'cristal', 'amethyst_block', 2.5, 12, '#ff9ac4')
# petalas no chao: as do jogo original enfileiram uma atualizacao cada e travam tudo aos milhares; estas sao paradas
for q, (n, tela) in enumerate(((9, 'Poucas Pétalas'), (20, 'Pétalas no Chão'), (40, 'Tapete de Pétalas')), 1):
    tb(f'petals_chao_{q}', blocos_arte.tapete(q * 7, n)); tb(f'petals_alto_{q}', blocos_arte.tapete(q * 7 + 1, n // 3)); m = lambda t: {"texture": t, "render_method": "alpha_test_single_sided", "ambient_occlusion": False, "face_dimming": False}
    grava(f'{BP}/blocks/petals_chao_{q}.json', {"format_version": "1.21.120", "minecraft:block": {"description": {"identifier": f'{N}petals_chao_{q}', "menu_category": {"category": "nature"}}, "components": {"minecraft:geometry": "geometry.njsakura.petals_chao", "minecraft:material_instances": {"*": m(f'njsakura_petals_chao_{q}'), "alto": m(f'njsakura_petals_alto_{q}')}, "minecraft:collision_box": False, "minecraft:selection_box": {"origin": [-8, 0, -8], "size": [16, 1, 16]}, "minecraft:light_dampening": 0, "minecraft:destructible_by_mining": {"seconds_to_destroy": 0}, "minecraft:destructible_by_explosion": {"explosion_resistance": 0}, "minecraft:map_color": "#f4a0c4"}}}); SOM[f'{N}petals_chao_{q}'] = {"sound": "pink_petals"}; LANG[f'tile.{N}petals_chao_{q}.name'] = tela
def plano_(y, x0, x1, inst): return {"origin": [x0, y, -8], "size": [x1 - x0, 0, 16], "uv": {f: {"uv": [0, 0], "uv_size": [16, 16], "material_instance": inst} for f in ('up', 'down')}}
grava(RP + '/models/blocks/petals_chao.geo.json', {"format_version": "1.21.0", "minecraft:geometry": [{"description": {"identifier": "geometry.njsakura.petals_chao", "texture_width": 16, "texture_height": 16, "visible_bounds_width": 2, "visible_bounds_height": 1, "visible_bounds_offset": [0, .25, 0]}, "bones": [{"name": "chao", "pivot": [0, 0, 0], "cubes": [plano_(.15, -8, 8, '*'), {**plano_(1.1, -8, 8, 'alto'), "pivot": [0, 1.1, 0], "rotation": [3, 0, -4]}]}]}]})
bloco('minerio', 'Minério de Sakura', 'minerio', 'stone', 6, 9, loot='loot_tables/njsakura/minerio.json', ferramenta=True); bloco('minerio_fundo', 'Minério de Sakura Profundo', 'minerio_fundo', 'deepslate', 8, 9, loot='loot_tables/njsakura/minerio.json', ferramenta=True)
grava(BP + '/loot_tables/njsakura/minerio.json', {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": N + 'cristal_sakura', "functions": [{"function": "set_count", "count": {"min": 2, "max": 4}}]}]}]})
for n, troca_, lo, hi, it in (('minerio', ['minecraft:stone', 'minecraft:andesite', 'minecraft:granite', 'minecraft:diorite'], 0, 90, 7), ('minerio_fundo', ['minecraft:deepslate', 'minecraft:tuff'], -60, 4, 8)):
    grava(f'{BP}/features/{n}_feature.json', {"format_version": "1.17.0", "minecraft:ore_feature": {"description": {"identifier": f'{N}{n}_feature'}, "count": 6, "replace_rules": [{"places_block": N + n, "may_replace": troca_}]}})
    grava(f'{BP}/feature_rules/{n}_rule.json', {"format_version": "1.13.0", "minecraft:feature_rules": {"description": {"identifier": f'{N}{n}_rule', "places_feature": f'{N}{n}_feature'}, "conditions": {"placement_pass": "underground_pass", "minecraft:biome_filter": [{"test": "has_biome_tag", "operator": "==", "value": "overworld"}]}, "distribution": {"iterations": it, "coordinate_eval_order": "zyx", "x": {"distribution": "uniform", "extent": [0, 15]}, "y": {"distribution": "uniform", "extent": [lo, hi]}, "z": {"distribution": "uniform", "extent": [0, 15]}}}})
# ---------- receitas ----------
def receita(n, pad, chave, sai=None, q=1):
    ing = {k: {"item": v if ':' in v else N + v} for k, v in chave.items()}; grava(f'{BP}/recipes/{n}.json', {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": N + n}, "tags": ["crafting_table"], "pattern": pad, "key": ing, "unlock": [next(iter(ing.values()))], "result": {"item": N + (sai or n), "count": q}}})
M = 'minecraft:'; X = 'cristal_sakura'
# o chapeu e a katana sao obra de fim de jogo: estrela do Nether, ferrite, sopro do dragao, coracao do mar e estilhacos de eco
for k, tela in (('palha_celestial', 'Palha Celestial'), ('coracao_cerejeira', 'Coração da Cerejeira'), ('aco_petalas', 'Aço das Mil Pétalas'), ('fio_vazio', 'Fio do Vazio')): item(k, '§d' + tela, k, {"minecraft:max_stack_size": 16, "minecraft:rarity": "epic", "minecraft:glint": k != 'palha_celestial', "minecraft:fire_resistant": {"value": True}})
receita('palha_celestial', ['HHH', 'HGH', 'HHH'], {'H': M + 'hay_block', 'G': M + 'golden_apple'})
receita('coracao_cerejeira', ['XLX', 'LNL', 'XLX'], {'X': X, 'L': M + 'cherry_log', 'N': M + 'nether_star'})
receita('aco_petalas', ['NDN', 'DXD', 'NDN'], {'N': M + 'netherite_ingot', 'D': M + 'diamond_block', 'X': X})
receita('fio_vazio', ['EBE', 'BCB', 'EBE'], {'E': M + 'echo_shard', 'B': M + 'dragon_breath', 'C': M + 'heart_of_the_sea'})
receita('chapeu', ['PPP', 'PCP', 'FPF'], {'P': 'palha_celestial', 'C': 'coracao_cerejeira', 'F': 'fio_vazio'}); receita('orbe', [' X ', 'XOX', ' X '], {'X': X, 'O': M + 'obsidian'})
receita('espada_sakura', [' A ', 'FAF', ' C '], {'A': 'aco_petalas', 'F': 'fio_vazio', 'C': 'coracao_cerejeira'})
receita('espada_samurai', *samurai.RECEITA)
for n, (pad, ch) in armas.RECEITAS.items(): receita(n, pad, ch)
receita('cristal_elmo', ['XXX', 'X X'], {'X': X}); receita('cristal_peito', ['X X', 'XXX', 'XXX'], {'X': X}); receita('cristal_calca', ['XXX', 'X X', 'X X'], {'X': X}); receita('cristal_bota', ['X X', 'X X'], {'X': X})
CORES = dict(noite='black', primavera='white', carmesim='red', jade='green', violeta='purple', imperador='yellow', kitsune='light_gray', aurora='blue', shinobi='gray', vazio='orange', celeste='lime', encapuzado='light_blue', andarilho='brown', sobretudo='magenta')
for c, w in CORES.items(): L = f'{M}{w}_wool'; receita('roupa_' + c, ['L L', 'LXL', 'LLL'], {'L': L, 'X': X}); receita('hakama_' + c, ['LXL', 'L L', 'L L'], {'L': L, 'X': X}); receita('tabi_' + c, ['L L', 'X X'], {'L': L, 'X': X})
# os seis trajes vivos levam um ingrediente raro cada um
for c, (w, e) in dict(sensei=('white', 'golden_apple'), corvo=('black', 'feather'), borboleta=('purple', 'amethyst_shard'), dragao=('green', 'dragon_breath'), ronin=('blue', 'wheat'), espectro=('light_gray', 'ghast_tear')).items(): L = f'{M}{w}_wool'; ch = {'L': L, 'X': X, 'E': M + e}; receita('roupa_' + c, ['LEL', 'LXL', 'LLL'], ch); receita('hakama_' + c, ['LXL', 'LEL', 'L L'], ch); receita('tabi_' + c, ['LEL', 'X X'], ch)
receita('cristal', ['XXX', 'XXX', 'XXX'], {'X': X})
# ---------- estruturas ----------
CAT = {}
import civil; estruturas.CATALOGO.update(civil.CIVIL)
for k, (tela, grupo, f) in estruturas.CATALOGO.items():
    o = f(); w, h, d = o.v.shape; T = []
    for arqv, dx, dz, dados in estruturas.partes(o, k): p = f'{BP}/structures/njsakura/{arqv}.mcstructure'; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(dados); T.append([arqv, dx, dz])
    CAT[k] = dict(nome=tela, grupo=grupo, tam=[w, h, d], partes=T, **({'pend': True} if any(p[0] == 'minecraft:lantern' and dict(p[1]).get('hanging') and (o.v == q).any() for q, p in enumerate(o.pal)) else {}))
o, info = estruturas.dominio(); T = []
for arqv, dx, dz, dados in estruturas.partes(o, 'dominio', 32): open(f'{BP}/structures/njsakura/{arqv}.mcstructure', 'wb').write(dados); T.append([arqv, dx, dz])
V = []
for arqv, i, j, dados in estruturas.vastidao(): open(f'{BP}/structures/njsakura/{arqv}.mcstructure', 'wb').write(dados); V.append([i, j])
DOM = dict(partes=T, corte=32, vastidao=V, marcos=estruturas.MARCOS, **info)
# ---------- dados para os scripts ----------
def js(n, d): return f'export const {n} = {json.dumps(d, ensure_ascii=False)};\n'
os.makedirs(BP + '/scripts', exist_ok=True)
assert A2.n <= 256, 'a folha das furias encheu'; imagem(RP + '/' + AT2 + '.png', A2.im)
open(BP + '/scripts/dados.js', 'w', encoding='utf8').write('// gerado por ferramentas/samurai_sakura/montar.py\n' + js('OBRAS', CAT) + js('SONS', json.load(open(AQUI + '/base/sons.json'))) + js('DOMINIO', DOM) + js('VISUAIS', VISUAIS) + js('MADEIRAS', samurai.MADEIRAS) + js('CORPOS', {**{k: [v[0], v[3]] for k, v in corpos.CORPOS.items()}, **{k: [v[0], 'furia'] for k, v in colossos.COLOSSOS.items()}}) + js('BLOCOS', BLOCOS) + js('ESTILOS', {k: v['nome'] for k, v in vestes.ESTILOS.items()}) + js('PELES', gente.GRUPO) + js('HASHIRAS', {k: gente.NH + i for i, k in enumerate(gente.HASHIRAS)}) + js('OFICIOS', [[x[0], x[1]] for x in povo.OFICIOS]) + js('FORMAS', FORMAS) + js('GESTOS', {k.split('.j.')[1]: v['animation_length'] for k, v in animacoes.tudo().items() if v['loop'] is False and not k.endswith('_sai')}) + js('RESPIRA', golpes.NOMES) + js('LUTA', golpes.dados()) + js('ARMAS', armas.dados()) + js('NA_BAINHA', golpes.NA_BAINHA) + js('DEUSES', {k: [v[0], v[2]] for k, v in criaturas.DEUSES.items()}) + js('ESPADAS', {k: v[0] for k, v in ESPADAS.items()}))
if os.path.isdir(AQUI + '/scripts'): [shutil.copy(f'{AQUI}/scripts/{f}', f'{BP}/scripts/{f}') for f in os.listdir(AQUI + '/scripts') if f.endswith('.js')]
# ---------- fechamento ----------
grava(RP + '/ui/server_form.json', json.load(open(AQUI + '/base/painel.json')))   # a lista de botoes original: outro mod que mexa na do jogo nao esvazia o nosso painel
grava(RP + '/textures/item_texture.json', {"resource_pack_name": "njsakura", "texture_name": "atlas.items", "texture_data": ITEX}); grava(RP + '/textures/terrain_texture.json', {"resource_pack_name": "njsakura", "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4, "texture_data": TERR}); grava(RP + '/textures/flipbook_textures.json', FLIP); grava(RP + '/blocks.json', SOM)
DESC = 'Vista o chapéu de palha e vire o Samurai Sakura: pétalas, espadas, treze fúrias, vilas vivas, clãs de Onis e o Jardim Infinito. Por @0neajx'
for d, x in ((BP, DESC), (RP, DESC)):
    os.makedirs(d + '/texts', exist_ok=True); json.dump(["pt_BR", "en_US"], open(d + '/texts/languages.json', 'w'))
    for l in ('pt_BR', 'en_US'): open(f'{d}/texts/{l}.lang', 'w', encoding='utf8').write('\n'.join([f'pack.name={NOME}', f'pack.description={x}'] + ([f'{k}={v}' for k, v in LANG.items()] if d == RP else [])) + '\n')
META = {"authors": ["@0neajx"], "generated_with": {"nj_mods": ["1.0.0"]}, "product_type": "addon"}
cab = lambda u: {"name": NOME, "description": DESC, "uuid": u, "version": VERSAO, "min_engine_version": [1, 26, 30]}
grava(RP + '/manifest.json', {"format_version": 2, "header": cab(UUID['rp']), "modules": [{"type": "resources", "uuid": UUID['rpm'], "version": VERSAO}], "metadata": META})
grava(BP + '/manifest.json', {"format_version": 2, "header": cab(UUID['bp']), "modules": [{"type": "data", "uuid": UUID['bpd'], "version": VERSAO}, {"type": "script", "language": "javascript", "uuid": UUID['bps'], "entry": "scripts/main.js", "version": VERSAO}], "dependencies": [{"uuid": UUID['rp'], "version": VERSAO}, {"module_name": "@minecraft/server", "version": "2.8.0"}, {"module_name": "@minecraft/server-ui", "version": "2.1.0"}], "metadata": META})
grava(RP + '/textures/textures_list.json', sorted(os.path.relpath(os.path.join(r, f), RP)[:-4] for r, _, fs in os.walk(RP + '/textures') for f in fs if f.endswith('.png')))
# uma criatura que usa animacao feita para a mao do jogador le variaveis que so o jogador tem: nela comecam em zero
for f in os.listdir(RP + '/entity'):
    p_ = f'{RP}/entity/{f}'; d_ = json.load(open(p_, encoding='utf8')); sc = d_['minecraft:client_entity']['description']; usa = set(re.findall(r'v\.nj_\w+', ' '.join(json.dumps(ANIM.get(a) or ANIM.get(a.replace('animation.njsakura.', '')) or '') for a in sc.get('animations', {}).values()))); feito = set(re.findall(r'(v\.nj_\w+)\s*=', json.dumps(sc['scripts'])))
    if usa - feito: sc['scripts']['initialize'] = sc['scripts'].get('initialize', []) + [f'{v}=0;' for v in sorted(usa - feito)]; grava(p_, d_)
fiscal.renomear(BP, RP); fiscal.ordenar(RP); fiscal.conferir(BP, RP)
saida = f"{RAIZ}/Samurai_Sakura_NJ_v{'.'.join(map(str, VERSAO))}.mcaddon"
with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z_:
    for d in (BP, RP):
        for r, _, fs in os.walk(d):
            for f in sorted(fs): p = os.path.join(r, f); z_.write(p, os.path.relpath(p, RAIZ))
print('ok', len(ITEX), 'icones', len(ANIM), 'animacoes', len(VISUAIS), 'visuais', round(os.path.getsize(saida) / 1e6, 2), 'MB')
