"""Formas de bicho: o modelo e a textura sao os do proprio Minecraft, presos no jogador.
base/ guarda as formas que ja rodam no Demon Blood Race (mesmo autor); o resto sai do pacote de amostras da Mojang."""
import json, re, glob, os, copy, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
AMOSTRAS = os.environ.get('BEDROCK_SAMPLES', '/home/user/mojang/bedrock-samples') + '/resource_pack/'
def ler(f):
    s = open(f, encoding='utf-8-sig').read(); s = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or '', s, flags=re.S); return json.loads(re.sub(r',(\s*[}\]])', r'\1', s))
_G, _A = {}, {}
def _carrega():
    if _G: return
    for f in glob.glob(AMOSTRAS + 'models/**/*.json', recursive=True):
        j = ler(f)
        if 'minecraft:geometry' in j:
            for x in j['minecraft:geometry']: d = x['description']; _G[d['identifier']] = dict(bones=x.get('bones', []), tw=d.get('texture_width', 64), th=d.get('texture_height', 64), pai=None)
        else:
            for k, x in j.items():
                if k.startswith('geometry'): n, _, p = k.partition(':'); _G[n] = dict(bones=x.get('bones', []), tw=x.get('texturewidth'), th=x.get('textureheight'), pai=p or None)
    for f in glob.glob(AMOSTRAS + 'animations/*.json'): _A.update(ler(f).get('animations', {}))
def geometria(gid, nome, tira=()):
    _carrega(); g = _G[gid]; ossos = {}; tw = th = None; fila = []
    while g: fila.append(g); tw = tw or g['tw']; th = th or g['th']; g = _G.get(g['pai']) if g['pai'] else None
    for g in reversed(fila):
        for b in g['bones']: a = ossos.setdefault(b['name'].lower(), {}); a.update(copy.deepcopy(b))
    out = [{"name": "root", "pivot": [0, 0, 0]}, {"name": "f_raiz", "parent": "root", "pivot": [0, 0, 0]}]
    for n, b in ossos.items():
        if n in tira: continue
        q = {"name": 'f_' + n, "parent": 'f_' + b['parent'].lower() if b.get('parent') and b['parent'].lower() in ossos else 'f_raiz', "pivot": b.get('pivot', [0, 0, 0])}
        r = b.get('rotation') or b.get('bind_pose_rotation')
        if r and any(r): q['rotation'] = r
        if b.get('mirror'): q['mirror'] = True
        if b.get('inflate'): q['inflate'] = b['inflate']
        if b.get('cubes') and not b.get('neverRender'): q['cubes'] = [{k: v for k, v in c.items() if k in ('origin', 'size', 'uv', 'inflate', 'mirror', 'rotation', 'pivot')} for c in b['cubes']]
        out.append(q)
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.njsakura.forma_{nome}", "texture_width": tw or 64, "texture_height": th or 64, "visible_bounds_width": 12, "visible_bounds_height": 8, "visible_bounds_offset": [0, 2, 0]}, "bones": out}]}
def animacao(aid):
    """copia uma animacao do jogo trocando o nome dos ossos"""
    _carrega(); a = copy.deepcopy(_A[aid]); a['bones'] = {'f_' + k.lower(): v for k, v in a.get('bones', {}).items()}; [a.pop(k, None) for k in ('sound_effects', 'particle_effects', 'timeline')]; s = json.dumps(a)
    s = re.sub(r"query\.property\([^)]*\)", "0", s, flags=re.I).replace(' - this', ''); return json.loads(s)
E = 'textures/entity/'
# extra: geometria do jogo, textura, animacao base, escala, e o que mais precisar
EXTRA = {
 'donkey': dict(g='geometry.horse.v3', t='horse2/donkey', a='quad', e=.87, tira=('earl', 'earr', 'saddle', 'saddlemouthl', 'saddlemouthr', 'saddlemouthline', 'saddlemouthliner', 'headsaddle', 'bagl', 'bagr')),
 'mule': dict(g='geometry.horse.v3', t='horse2/mule', a='quad', e=.92, tira=('earl', 'earr', 'saddle', 'saddlemouthl', 'saddlemouthr', 'saddlemouthline', 'saddlemouthliner', 'headsaddle', 'bagl', 'bagr')),
 'skeleton_horse': dict(de='horse', t='horse2/horse_skeleton'), 'zombie_horse': dict(de='horse', t='horse2/horse_zombie'),
 'trader_llama': dict(de='llama', t='llama/llama_creamy', sobre='llama/decor/trader_llama_decor'), 'ocelot': dict(de='cat', t='cat/ocelot'),
 'drowned': dict(g='geometry.zombie.drowned.v1.16', t='zombie/drowned', a='zumbi'), 'zombie_villager_v2': dict(g='geometry.zombie.villager_v2', t='zombie_villager2/zombie-villager', a='zumbi'),
 'stray': dict(de='skeleton', t='skeleton/stray', sobre='skeleton/stray_overlay', gs='geometry.stray.armor.v1.8'), 'bogged': dict(g='geometry.skeleton.bogged', t='skeleton/bogged', a='humano', sobre='skeleton/bogged_clothes', gs='geometry.bogged.armor'), 'parched': dict(g='geometry.parched', t='parched/parched', a='humano'),
 'endermite': dict(g='geometry.endermite', t='endermite', va=['animation.endermite.move']), 'pillager': dict(g='geometry.pillager', t='pillager', a='besta'), 'wandering_trader': dict(de='villager_v2', t='wandering_trader'),
 'creaking': dict(g='geometry.creaking', t='creaking/creaking', a='olha', va=[('animation.creaking.walk', 'q.modified_move_speed > 0.01')]), 'happy_ghast': dict(g='geometry.happy_ghast', t='happy_ghast/happy_ghast', a='paira', va=['animation.happy_ghast.move'], e=4.0),
 'tadpole': dict(g='geometry.tadpole', t='tadpole/tadpole', va=['animation.tadpole.swim']), 'tropicalfish': dict(g='geometry.tropicalfish_a', t='textures/njsakura/forma/peixe_tropical', a='agua', cor=True), 'nautilus': dict(g='geometry.nautilus', t='nautilus/nautilus', va=['animation.nautilus.breathe', ('animation.nautilus.swim', 'q.modified_move_speed > 0.01')]),
 'zombie_nautilus': dict(g='geometry.nautilus', t='nautilus/zombie_nautilus', va=['animation.nautilus.breathe', ('animation.nautilus.swim', 'q.modified_move_speed > 0.01')]),
 'camel_husk': dict(g='geometry.camel_husk', t='camel_husk/camel_husk', a='quad'), 'copper_golem': dict(g='geometry.copper_golem', t='copper_golem/copper_golem', a='olha', va=[('animation.copper_golem.walk', 'q.modified_move_speed > 0.01')]), 'zombie_pigman': dict(de='piglin', t='piglin/zombie_piglin', a='zumbi'), 'sulfur_cube': dict(g='geometry.sulfur_cube', t='sulfur_cube/sulfur_cube_inner', a='gosma'),
}
VELHAS = dict(allay='allay/allay voa', armadillo='armadillo quad', axolotl='axolotl/axolotl_lucy quad', bat='bat_v2 voa', bee='bee/bee voa', blaze='blaze blaze', breeze='breeze/breeze voa', camel='camel/camel quad', cat='cat/tuxedo quad', cave_spider='spider/cave_spider aranha', chicken='chicken/chicken quad', cod='fish/cod agua', cow='cow/cow_v2 quad', creeper='creeper/creeper quad', dolphin='dolphin agua', elder_guardian='guardian_elder agua', ender_dragon='dragon/dragon dragao', enderman='enderman/enderman ender', evocation_illager='illager/evoker humano', fox='fox/fox quad', frog='frog/temperate_frog quad', ghast='ghast/ghast voa', glow_squid='glow_squid/glow_squid agua', goat='goat/goat quad', guardian='guardian agua', hoglin='hoglin/hoglin quad', horse='horse2/horse_brown quad', husk='zombie/husk zumbi', iron_golem='iron_golem golem', llama='llama/llama_creamy quad', magma_cube='slime/magmacube_v2 gosma', mooshroom='cow/mooshroom_v2 quad', panda='panda/panda quad', parrot='parrot/parrot_red_blue voa', phantom='phantom voa', pig='pig/pig_v3 quad', piglin='piglin/piglin humano', piglin_brute='piglin/piglin_brute humano', polar_bear='polar_bear quad', pufferfish='fish/pufferfish agua', rabbit='rabbit/brown quad', ravager='illager/ravager quad', salmon='fish/salmon agua', sheep='textures/njsakura/forma/ovelha quad', shulker='shulker/shulker_undyed gosma', silverfish='silverfish traca', skeleton='skeleton/skeleton humano', slime='slime/slime gosma', sniffer='sniffer/sniffer quad', snow_golem='snow_golem humano', spider='spider/spider aranha', squid='squid agua', strider='strider/strider strider', turtle='sea_turtle quad', vex='vex/vex voa', villager_v2='villager2/villager humano', vindicator='vindicator humano', warden='warden/warden humano', witch='witch humano', wither='wither_boss/wither voa', wither_skeleton='skeleton/wither_skeleton humano', wolf='wolf/wolf quad', zoglin='zoglin/zoglin quad', zombie='zombie/zombie zumbi')
BRILHA = {'spider', 'cave_spider', 'enderman', 'ender_dragon', 'phantom', 'blaze', 'magma_cube', 'glow_squid', 'endermite'}   # olhos que acendem no escuro
def textura(t):
    for e in ('.png', '.tga'):
        if os.path.exists(AMOSTRAS + E + t + e): return True
def tudo():
    """-> ({arquivo: json do pacote de recursos}, lista de nomes)"""
    out = {}; bruto = ler(f'{AQUI}/base/formas_base.json')['animations']; B = {k.replace('animation.demon.forma.', ''): v for k, v in bruto.items() if '.forma.' in k}; an = {}
    P = 'animation.njsakura.forma.'; hum = B['humano']['bones']; s = json.dumps
    z = copy.deepcopy(B['humano']); soco = "math.sin((1-(1-math.clamp(v.attack_time,0,1))*(1-math.clamp(v.attack_time,0,1)))*180)*32"
    z['bones']['f_rightarm'] = {"rotation": [f"-90-math.sin(q.life_time*76.8)*2.9-{soco}", "-5.7", "math.cos(q.life_time*103.1)*2.9+2.9"]}; z['bones']['f_leftarm'] = {"rotation": [f"-90+math.sin(q.life_time*76.8)*2.9-{soco}", "5.7", "-math.cos(q.life_time*103.1)*2.9-2.9"]}
    b = copy.deepcopy(B['humano']); b['bones']['f_rightarm'] = {"rotation": ["-90+q.target_x_rotation", "-17+q.target_y_rotation", 0]}; b['bones']['f_leftarm'] = {"rotation": ["-86+q.target_x_rotation", "34+q.target_y_rotation", 0]}   # besta apontada
    g = copy.deepcopy(B['humano']); T = "(math.abs(math.mod(q.modified_distance_moved,13)-6.5)-3.25)*math.min(q.modified_move_speed*2,1)"; G = "math.sin(math.clamp(v.attack_time,0,1)*180)*118"
    g['bones'].update({'f_arm0': {"rotation": [f"-{G}+({T})*11", 0, 0]}, 'f_arm1': {"rotation": [f"-{G}-({T})*11", 0, 0]}, 'f_leg0': {"rotation": [f"({T})*-14", 0, 0]}, 'f_leg1': {"rotation": [f"({T})*14", 0, 0]}})
    en = copy.deepcopy(B['humano']); [en['bones'][k]['rotation'].__setitem__(0, f"math.clamp({en['bones'][k]['rotation'][0]},-22.9,22.9)") for k in ('f_rightarm', 'f_leftarm', 'f_rightleg', 'f_leftleg')]
    B.update(ender=en, zumbi=z, besta=b, golem=g, olha={"loop": True, "bones": {"f_head": {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}}}, paira={"loop": True, "bones": {"f_raiz": {"position": [0, "math.sin(q.life_time*60)*1.5", 0]}}})
    for k, v in B.items():
        if k != 'surgir': an[P + k] = v
    def forma(n, geo, tex, anims, escala=None, sobre=None, geo2=None):
        assert '/njsakura/' in tex or textura(tex), (n, tex)
        if sobre: assert '/njsakura/' in sobre or textura(sobre), (n, sobre)
        out[f'models/entity/formas/{n}.geo.json'] = geo; A = {"p": P + 'primeira'}; ani = []
        for i, a in enumerate(anims):
            a, cond = a if isinstance(a, tuple) else (a, None); A[f'a{i}'] = a; ani.append({f'a{i}': cond} if cond else f'a{i}')
        if P + 'e_' + n in an: A['e'] = P + 'e_' + n; ani.append('e')
        elif escala: an[P + 'e_' + n] = {"loop": True, "bones": {"f_raiz": {"scale": escala}}}; A['e'] = P + 'e_' + n; ani.append('e')
        m = 'entity_emissive_alpha' if n in BRILHA else 'entity_alphablend' if n == 'slime' else 'entity_alphatest'; tx = {"default": tex if '/njsakura/' in tex else E + tex, "enchanted": "textures/misc/enchanted_item_glint"}; ge = {"default": f"geometry.njsakura.forma_{n}"}; rc = ["controller.render.njsakura.simples"]
        if sobre: tx['sobre'] = sobre if '/njsakura/' in sobre else E + sobre; rc.append("controller.render.njsakura.sobre"); ge['sobre'] = ge['default']
        if geo2: out[f'models/entity/formas/{n}_sobre.geo.json'] = geo2; ge['sobre'] = f"geometry.njsakura.forma_{n}_sobre"
        sc = {"parent_setup": "v.chest_layer_visible=0.0;v.helmet_layer_visible=0.0;v.leg_layer_visible=0.0;v.boot_layer_visible=0.0;", "animate": ani + [{"p": "c.is_first_person"}]}
        if n == 'ender_dragon': sc.update(initialize=["v.ar=0.0;"], pre_animation=["v.ar=math.lerp(v.ar,q.is_on_ground?0.0:1.0,math.min(1.0,q.delta_time*5));"])
        out[f'attachables/formas/{n}.json'] = {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"njsakura:forma_{n}", "materials": {"default": m, "enchanted": "entity_alphatest_glint"}, "textures": tx, "geometry": ge, "animations": A, "scripts": sc, "render_controllers": rc}}}
    def velha(n, novo=None):
        g = ler(f"{AQUI}/base/formas/{ {'glow_squid': 'squid', 'piglin_brute': 'piglin', 'zoglin': 'hoglin'}.get(n, n)}.geo.json"); g['minecraft:geometry'][0]['description']['identifier'] = f'geometry.njsakura.forma_{novo or n}'; return g
    for n, v in VELHAS.items():
        t, a = v.split(); geo = velha(n); L = [P + a]; k = {}
        if n == 'armadillo': o = geo['minecraft:geometry'][0]; o['bones'] = [b for b in o['bones'] if b['name'] != 'f_body_rolled_up']
        if n == 'enderman':
            for q in geo['minecraft:geometry'][0]['bones']:
                if q['name'] == 'f_head': q['pivot'] = [0, 38, 0]; q['cubes'][0]['origin'] = [-4, 38, -4]
        if n == 'snow_golem':   # a abobora da cabeca vai por cima, como no jogo
            b2 = copy.deepcopy(geo); d2 = b2['minecraft:geometry'][0]; d2['description'].update(identifier=f'geometry.njsakura.forma_{n}_sobre', texture_width=48, texture_height=16); lados = {f: {"uv": [16, 0], "uv_size": [16, 16]} for f in ('south', 'east', 'west')}; lados.update(north={"uv": [0, 0], "uv_size": [16, 16]}, up={"uv": [32, 0], "uv_size": [16, 16]}, down={"uv": [32, 0], "uv_size": [16, 16]})
            for q in d2['bones']:
                q.pop('cubes', None)
                if q['name'] == 'f_head': q['cubes'] = [{"origin": [-5, 17.2, -5], "size": [10, 10, 10], "uv": lados}]
            k = dict(sobre='textures/njsakura/forma/abobora', geo2=b2)
        if n == 'breeze':
            v3 = [geometria('geometry.breeze_wind_' + q, n + '_sobre') for q in ('bottom', 'mid', 'top')]; junto = {}
            for g3 in v3:
                for q in g3['minecraft:geometry'][0]['bones']:
                    if q['name'] not in junto or (q.get('cubes') and not junto[q['name']].get('cubes')): junto[q['name']] = q
            v3[0]['minecraft:geometry'][0]['bones'] = list(junto.values()); k = dict(sobre='breeze/breeze_wind', geo2=v3[0])
        forma(n, geo, t, L, **k)
    for n, d in EXTRA.items():
        geo = velha(d['de'], n) if 'de' in d else geometria(d['g'], n, d.get('tira', ())); base = d.get('a') or (VELHAS[d['de']].split()[1] if 'de' in d else None); L = [P + base] if base else []
        for a in d.get('va', []):
            a, c = a if isinstance(a, tuple) else (a, None); k = P + 'v_' + a.replace('animation.', ''); an[k] = animacao(a); L.append((k, c) if c else k)
        if 'de' in d and P + 'e_' + d['de'] in an: an[P + 'e_' + n] = an[P + 'e_' + d['de']]
        forma(n, geo, d['t'], L, d.get('e'), d.get('sobre'), geometria(d['gs'], n + '_sobre') if 'gs' in d else None)
    out['animations/formas.animation.json'] = {"format_version": "1.8.0", "animations": an}
    return out, list(VELHAS) + list(EXTRA)
def texturas():
    """texturas do jogo que precisam de um acerto (transparencia que so o material original entende, cor pintada na hora)"""
    from PIL import Image; import numpy as np
    A = lambda t: np.array(Image.open(next(AMOSTRAS + 'textures/' + t + e for e in ('.png', '.tga') if os.path.exists(AMOSTRAS + 'textures/' + t + e))).convert('RGBA')).astype(float)
    o = A('entity/sheep/sheep'); o[..., 3] = np.where(o[..., 3] > 0, 255, 0); la = np.zeros(o.shape[:2], bool)
    a, b = A('entity/fish/tropical_a'), A('entity/fish/tropical_a_pattern_1'); a[..., :3] *= np.array([249, 128, 29]) / 255; m = b[..., 3:] > 10; a = np.where(m, np.concatenate([b[..., :3], np.full(b.shape[:2] + (1,), 255.)], -1), a)
    q = np.concatenate([A('blocks/pumpkin_face_off'), A('blocks/pumpkin_side'), A('blocks/pumpkin_top')], 1)
    return {n: Image.fromarray(x.clip(0, 255).astype('uint8'), 'RGBA') for n, x in (('ovelha', o), ('peixe_tropical', a), ('abobora', q))}
if __name__ == '__main__': o, n = tudo(); print(len(n), len(json.dumps(o)) // 1024, 'KB')
