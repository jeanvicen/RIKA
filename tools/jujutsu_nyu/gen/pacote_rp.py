"""Resource pack: partículas, névoas, controladores, entidades, equipáveis, fontes, blocos, textos e manifesto."""
import json, math, os, uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from base import RP, VERSAO, salvar, salvar_img, cor, fractal
from dados import *

NS = uuid.UUID('5b7de2b0-1d5c-4e2f-9a77-6a796e797501')
uid = lambda n: str(uuid.uuid5(NS, 'jujutsu-nyu/' + n))


# ------------------------------------------------------------------ partículas
def sprites():
    S = 64; A = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0)); nomes = {}
    Y, X = np.mgrid[0:S, 0:S]; u = (X + .5) / S * 2 - 1; v = (Y + .5) / S * 2 - 1; r = np.hypot(u, v); rng = np.random.default_rng(3)

    def por(nome, a, rgb=None):
        i = len(nomes); nomes[nome] = (i % 4 * S, i // 4 * S); a = np.clip(a, 0, 1) * 255
        im = np.dstack([np.full((S, S, 3), 255.) if rgb is None else rgb, a]).astype('uint8'); A.paste(Image.fromarray(im, 'RGBA'), nomes[nome])
    por('brilho', np.exp(-(r / .38) ** 2) * (r < 1))
    por('estrela', np.exp(-np.abs(u) * 14) * np.exp(-np.abs(v) * 2.6) + np.exp(-np.abs(v) * 14) * np.exp(-np.abs(u) * 2.6) + np.exp(-(r / .16) ** 2))
    por('anel', np.exp(-((r - .8) / .07) ** 2) + .35 * np.exp(-((r - .66) / .12) ** 2))
    por('risco', np.exp(-(v * (1 + 8 * u ** 4) / .06) ** 2) * (1 - u ** 2) ** .6)
    # pétala com entalhe
    pr = np.hypot(u / .62, (v + .05) / .88); pet = ((pr < 1) & ~((np.abs(u) < (-v - .62) * .55) & (v < -.55))).astype(float)
    tom = np.clip(1 - .28 * (v * .5 + .5) - .12 * np.exp(-(u / .08) ** 2), 0, 1); por('petala', pet, np.dstack([255 * np.ones_like(tom), 255 * tom, 255 * (tom * .5 + .5)]))
    n = fractal(S, S, 18, rng); por('fumaca', np.clip((1 - r) * 1.5, 0, 1) * (n * 1.5) * .75)
    lg = np.where(v > .4, np.sqrt(np.clip(.25 - (v - .4) ** 2, 0, 1)), .5 * np.clip((v + .95) / 1.35, 0, 1) ** 1.3); gr = np.abs(u) / np.maximum(lg, 1e-3); por('gota', (gr < 1).astype(float), np.dstack([np.full((S, S), 255.), 90 + 110 * np.exp(-((u + .18) ** 2 + (v - .1) ** 2) / .02), 90 + 110 * np.exp(-((u + .18) ** 2 + (v - .1) ** 2) / .02)]))
    raio = np.zeros((S, S)); x = 0.
    pts = [(0, -1)]
    for k in range(1, 9): pts.append((rng.uniform(-.35, .35) if k < 8 else 0, -1 + k * .25))
    for k in range(8):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]; m = (v >= y0) & (v <= y1); xc = x0 + (x1 - x0) * (v - y0) / (y1 - y0); raio = np.maximum(raio, m * np.exp(-((u - xc) / .07) ** 2) + m * .3 * np.exp(-((u - xc) / .22) ** 2))
    por('raio', raio)
    por('chama', np.clip(1.25 - np.hypot(u / (.62 - .34 * -np.minimum(v, 0)), (v - .2) / .85) + .5 * (n - .5), 0, 1) * 1.4)
    por('floco', sum(np.exp(-((u * math.sin(a) - v * math.cos(a)) / .05) ** 2) * (r < .9) for a in (0, 1.047, 2.094)) * (1 - r * .5) + sum(np.exp(-((u - .55 * math.cos(a)) ** 2 + (v - .55 * math.sin(a)) ** 2) / .006) for a in np.arange(6) * 1.047))
    por('folha', ((np.abs(u) < .36 * (1 - v ** 2) ** .8) & (np.abs(v) < .95)).astype(float), np.dstack([255 - 60 * np.exp(-(u / .05) ** 2)] * 3))
    por('pena', ((np.abs(u - .15 * v) < .26 * (1 - v ** 2) ** .5) & ((np.sin(v * 26 + u * 20) > -.75) | (np.abs(u - .15 * v) < .05))).astype(float), np.dstack([235 + 20 * np.exp(-((u - .15 * v) / .05) ** 2)] * 3))
    # selo de Nyu: flor de cinco pontas dentro de círculo quebrado
    ang = np.arctan2(v, u); por('selo', np.exp(-((r - .86) / .035) ** 2) * (np.sin(ang * 5) > -.8) + np.exp(-((r - .74) / .02) ** 2) + np.exp(-((r - (.34 + .24 * np.abs(np.cos(ang * 2.5)))) / .035) ** 2) + np.exp(-(r / .1) ** 2) + .8 * np.exp(-((np.abs(np.sin(ang * 5)) * r) / .02) ** 2) * (r > .62) * (r < .84))
    por('poeira', np.clip((1 - r) * 2, 0, 1) * np.clip(n * 1.6 - .2, 0, 1))
    por('nota', ((np.hypot((u + .25) / .3, (v - .5) / .22) < 1) | ((np.abs(u - .02) < .05) & (v > -.75) & (v < .5)) | ((u > 0) & (u < .5) & (np.abs(v + .6 - u * .7) < .12))).astype(float))
    por('cubo', ((np.abs(u) < .7) & (np.abs(v) < .7)).astype(float) * (.75 + .25 * (np.maximum(np.abs(u), np.abs(v)) > .52)))
    salvar_img('textures/nyu/particulas', A); return nomes, S * 4, S


def particula(nome, sprite, mat, vida, tam, cores, *, forma, qtd=None, taxa=None, dur=None, vel=0, acel=None, arrasto=0, giro=None, face='rotate_xyz', colisao=False, alfa=None, luz=False, tamy=None):
    NM, W, S = SPR; x, y = NM[sprite]
    c = {}
    if qtd is not None: c['minecraft:emitter_rate_instant'] = {'num_particles': qtd}; c['minecraft:emitter_lifetime_once'] = {'active_time': dur or .1}
    else: c['minecraft:emitter_rate_steady'] = {'spawn_rate': taxa, 'max_particles': 120}; c['minecraft:emitter_lifetime_once'] = {'active_time': dur}
    c.update(forma); c['minecraft:particle_lifetime_expression'] = {'max_lifetime': vida}; c['minecraft:particle_initial_speed'] = vel
    d = {}
    if acel: d['linear_acceleration'] = acel
    if arrasto: d['linear_drag_coefficient'] = arrasto
    if giro: c['minecraft:particle_initial_spin'] = {'rotation': 'math.random(0,360)', 'rotation_rate': giro}
    if d or vel: c['minecraft:particle_motion_dynamic'] = d
    if colisao: c['minecraft:particle_motion_collision'] = {'collision_drag': 10, 'coefficient_of_restitution': .05, 'collision_radius': .05}
    ap = {'size': [tam, tamy or tam], 'facing_camera_mode': face, 'uv': {'texture_width': W, 'texture_height': W, 'uv': [x, y], 'uv_size': [S, S]}}
    if face.startswith('direction') or face == 'lookat_direction': ap['direction'] = {'mode': 'derive_from_velocity', 'min_speed_threshold': .01}
    c['minecraft:particle_appearance_billboard'] = ap
    c['minecraft:particle_appearance_tinting'] = {'color': [*cores, alfa or '1-math.pow(v.particle_age/v.particle_lifetime,2)']}
    if luz: c['minecraft:particle_appearance_lighting'] = {}
    salvar(f'{RP}/particles/{nome}.json', {'format_version': '1.10.0', 'particle_effect': {'description': {'identifier': 'nyu:' + nome, 'basic_render_parameters': {'material': mat, 'texture': 'textures/nyu/particulas'}}, 'components': c}})


def particulas():
    global SPR; SPR = sprites()
    cv = ['v.cor.r ?? 1', 'v.cor.g ?? 1', 'v.cor.b ?? 1']
    cc = [f'math.lerp(1, {x}, math.min(1, 0.35+(v.particle_age/v.particle_lifetime)*1.2))' for x in cv]
    N = lambda d: f'v.n ?? {d}'; R = lambda d: f'v.raio ?? {d}'; T = lambda d, a=.5: f'(v.tam ?? {d})*({1-a}+v.particle_random_1*{2*a})'; V = lambda d: f'(v.vel ?? {d})*(0.5+v.particle_random_2)'
    esf = lambda d, sup=False: {'minecraft:emitter_shape_sphere': {'radius': R(d), 'surface_only': sup, 'direction': 'outwards'}}
    disco = lambda d, sup=False, dr='outwards': {'minecraft:emitter_shape_disc': {'radius': R(d), 'plane_normal': 'y', 'surface_only': sup, 'direction': dr}}
    dirf = {'minecraft:emitter_shape_sphere': {'radius': R(.15), 'direction': ['(v.dir.x ?? 0)+math.random(-0.25,0.25)', '(v.dir.y ?? 0.4)+math.random(-0.25,0.25)', '(v.dir.z ?? 0)+math.random(-0.25,0.25)']}}
    caixa = lambda r, a: {'minecraft:emitter_shape_box': {'offset': [0, a, 0], 'half_dimensions': [r, a, r], 'direction': [0, -1, 0]}}
    P = particula; AD, BL, AL = 'particles_add', 'particles_blend', 'particles_alpha'
    P('brilho', 'brilho', AD, 'math.random(0.25,0.7)', T(.12), cc, forma=esf(.3), qtd=N(10), vel=V(1.5), arrasto=2)
    P('faisca', 'risco', AD, 'math.random(0.2,0.55)', T(.16), cc, forma=esf(.1), qtd=N(12), vel=V(6), acel=[0, -9, 0], arrasto=1.5, face='direction_x', tamy='0.03')
    P('estrela', 'estrela', AD, 'math.random(0.5,1.2)', T(.2), cc, forma=esf(1), qtd=N(8), vel=V(.4), alfa='math.sin(v.particle_age/v.particle_lifetime*180)')
    P('jato', 'brilho', AD, 'math.random(0.25,0.6)', T(.14), cc, forma=dirf, qtd=N(8), vel=V(7), arrasto=2)
    P('clarao', 'brilho', AD, '0.28', f'(v.tam ?? 1.5)*(0.4+v.particle_age*4)', cc, forma={'minecraft:emitter_shape_point': {}}, qtd=1, alfa='1-v.particle_age/v.particle_lifetime')
    P('anel', 'anel', AD, 'v.vida ?? 0.5', '(v.tam ?? 3)*(0.15+math.sin(v.particle_age/v.particle_lifetime*90))', cv, forma={'minecraft:emitter_shape_point': {}}, qtd=1, face='emitter_transform_xz')
    P('anel_ar', 'anel', AD, 'v.vida ?? 0.4', '(v.tam ?? 2)*(0.15+math.sin(v.particle_age/v.particle_lifetime*90))', cv, forma={'minecraft:emitter_shape_point': {}}, qtd=1)
    P('selo', 'selo', AD, 'v.vida ?? 1.2', '(v.tam ?? 3)*math.min(1,v.particle_age*5)', cv, forma={'minecraft:emitter_shape_point': {}}, qtd=1, face='emitter_transform_xz', giro='70', alfa='math.min(1,(1-v.particle_age/v.particle_lifetime)*2.5)')
    P('petala', 'petala', AL, 'math.random(1.2,2.6)', T(.11, .3), ['1', '1', '1'], forma=esf(.6), qtd=N(12), vel=V(1.8), acel=['math.sin(v.particle_age*160+v.particle_random_3*360)*1.6', -1.1, 'math.cos(v.particle_age*140+v.particle_random_4*360)*1.6'], arrasto=1.1, giro='math.random(-160,160)', alfa='1')
    P('petala_jato', 'petala', AL, 'math.random(0.5,1.2)', T(.12, .3), ['1', '1', '1'], forma=dirf, qtd=N(10), vel=V(9), arrasto=1.8, giro='math.random(-300,300)', alfa='1')
    P('petala_orbita', 'petala', AL, 'math.random(0.7,1.1)', T(.12, .3), ['1', '1', '1'], forma={'minecraft:emitter_shape_custom': {'offset': ['math.cos(v.emitter_random_1*360+v.particle_random_1*360)*(v.raio ?? 1.1)', 'math.random(0.2,1.9)', 'math.sin(v.emitter_random_1*360+v.particle_random_1*360)*(v.raio ?? 1.1)'], 'direction': ['-math.sin(v.emitter_random_1*360+v.particle_random_1*360)', '0.1', 'math.cos(v.emitter_random_1*360+v.particle_random_1*360)']}}, qtd=N(4), vel=2.4, acel=['-math.cos(v.emitter_random_1*360+v.particle_random_1*360)*4', 0, '-math.sin(v.emitter_random_1*360+v.particle_random_1*360)*4'], giro='math.random(-200,200)', alfa='1')
    P('chuva_petala', 'petala', AL, 'math.random(4,7)', T(.13, .3), ['1', '1', '1'], forma=caixa(R(14), 5), taxa=14, dur=2, vel=.6, acel=['math.sin(v.particle_age*60+v.particle_random_3*360)*0.7+0.25', -.3, 'math.cos(v.particle_age*70+v.particle_random_4*360)*0.7'], arrasto=.6, giro='math.random(-110,110)', alfa='math.min(1,v.particle_age*2)')
    P('fumaca', 'fumaca', BL, 'math.random(0.6,1.5)', '(v.tam ?? 0.6)*(0.5+v.particle_age*0.9)', cv, forma=esf(.4), qtd=N(8), vel=V(.9), acel=[0, .7, 0], arrasto=1.4, giro='math.random(-40,40)', alfa='0.6*(1-v.particle_age/v.particle_lifetime)', luz=True)
    P('poeira', 'poeira', BL, 'math.random(0.7,1.4)', '(v.tam ?? 0.7)*(0.5+v.particle_age)', cv, forma=disco(.8), qtd=N(10), vel=V(3), acel=[0, .5, 0], arrasto=2.6, giro='math.random(-40,40)', alfa='0.65*(1-v.particle_age/v.particle_lifetime)', luz=True)
    P('entulho', 'cubo', AL, 'math.random(0.6,1.3)', T(.13), cv, forma=esf(.5), qtd=N(12), vel=V(6), acel=[0, -14, 0], giro='math.random(-400,400)', colisao=True, alfa='1', luz=True)
    P('sangue', 'gota', AL, 'math.random(0.5,1.1)', T(.07), ['0.62', '0.03', '0.05'], forma=dirf, qtd=N(14), vel=V(4), acel=[0, -12, 0], face='direction_y', colisao=True, alfa='1', tamy=T(.11))
    P('sangue_pinga', 'gota', AL, '0.8', '0.045', ['0.55', '0.02', '0.04'], forma=esf(.12), qtd=N(2), acel=[0, -9, 0], colisao=True, alfa='1', tamy='0.075')
    P('sangue_nevoa', 'fumaca', BL, 'math.random(0.3,0.8)', '(v.tam ?? 0.5)*(0.6+v.particle_age)', ['0.5', '0.01', '0.03'], forma=esf(.3), qtd=N(6), vel=V(1.5), arrasto=2, alfa='0.7*(1-v.particle_age/v.particle_lifetime)')
    P('regenera', 'brilho', AD, 'math.random(0.4,0.9)', T(.06), ['1', '0.25', '0.4'], forma=esf(.35, True), qtd=N(5), vel=-.5, acel=[0, .5, 0])
    P('raio', 'raio', AD, 'math.random(0.08,0.2)', T(.5), cc, forma=esf(.7), qtd=N(4), giro='0', alfa='1', tamy=T(.9))
    P('chama', 'chama', AD, 'math.random(0.35,0.9)', '(v.tam ?? 0.28)*(1-v.particle_age/v.particle_lifetime*0.8)', cc, forma=esf(.3), qtd=N(8), vel=V(.6), acel=[0, 4, 0], arrasto=1)
    P('floco', 'floco', AD, 'math.random(0.7,1.6)', T(.09), cv, forma=esf(.6), qtd=N(8), vel=V(1), acel=[0, -.9, 0], arrasto=1, giro='math.random(-120,120)')
    P('folha', 'folha', AL, 'math.random(0.9,2)', T(.12), cv, forma=esf(.6), qtd=N(8), vel=V(1.6), acel=['math.sin(v.particle_age*200)*1.4', -1.4, 0], arrasto=1, giro='math.random(-200,200)', alfa='1', luz=True)
    P('pena', 'pena', AL, 'math.random(1,2.2)', T(.13), cv, forma=esf(.7), qtd=N(6), vel=V(1), acel=['math.sin(v.particle_age*150)*1.2', -.8, 0], arrasto=1.4, giro='math.random(-90,90)', alfa='1')
    P('nota', 'nota', AD, 'math.random(0.7,1.3)', T(.15), cv, forma=esf(.6), qtd=N(5), vel=V(1), acel=[0, 1.4, 0], arrasto=.8)
    P('tinta', 'gota', BL, 'math.random(0.5,1.2)', T(.1), ['0.05', '0.05', '0.1'], forma=dirf, qtd=N(10), vel=V(5), acel=[0, -7, 0], face='direction_y', colisao=True, alfa='0.95', tamy=T(.17))
    P('aura', 'chama', AD, 'math.random(0.5,1)', '(v.tam ?? 0.3)*(1-v.particle_age/v.particle_lifetime*0.7)', cc, forma=disco(.55), qtd=N(5), vel=.1, acel=[0, 5, 0], arrasto=1, alfa='0.55*(1-v.particle_age/v.particle_lifetime)')
    P('vento', 'anel', AD, '0.45', '(v.tam ?? 1)*(0.4+v.particle_age*2.4)', cv, forma={'minecraft:emitter_shape_custom': {'direction': ['v.dir.x ?? 0', 'v.dir.y ?? 0', 'v.dir.z ?? 1']}}, qtd=1, vel='v.vel ?? 14', face='direction_z', alfa='0.6*(1-v.particle_age/v.particle_lifetime)')
    P('suga', 'brilho', AD, '0.7', T(.11), cv, forma=esf(4, True), qtd=N(16), vel='-(v.raio ?? 4)*1.35', alfa='v.particle_age/v.particle_lifetime')
    P('ambiente', 'brilho', AD, 'math.random(3,6)', T(.07), cv, forma={'minecraft:emitter_shape_box': {'offset': [0, 4, 0], 'half_dimensions': [R(14), 4, R(14)], 'direction': 'outwards'}}, taxa=10, dur=2, vel=.15, acel=['math.sin(v.particle_age*50+v.particle_random_3*360)*0.2', .08, 0], alfa='math.sin(v.particle_age/v.particle_lifetime*180)*(0.5+0.5*math.sin(v.particle_age*300+v.particle_random_2*360))')
    P('corte_ar', 'risco', AD, '0.22', '(v.tam ?? 1.6)*(0.6+v.particle_age*3)', cc, forma={'minecraft:emitter_shape_point': {}}, qtd=1, giro='0', tamy='(v.tam ?? 1.6)*0.09', alfa='1-v.particle_age/v.particle_lifetime')


# ------------------------------------------------------------------ controladores de renderização
def rcs():
    base = lambda **k: {'geometry': 'geometry.default', 'materials': [{'*': 'material.default'}], 'textures': ['texture.default'], **k}
    r = {'controller.render.nyu.padrao': base(), 'controller.render.nyu.brilhante': base(ignore_lighting=True),
         'controller.render.nyu.fx': base(ignore_lighting=True, overlay_color={'r': "query.property('nyu:r')", 'g': "query.property('nyu:g')", 'b': "query.property('nyu:b')", 'a': .72}),
         'controller.render.nyu.ceu': {'arrays': {'textures': {'array.ceus': [f'texture.{n}' for n in CEUS]}}, 'geometry': 'geometry.default', 'materials': [{'*': 'material.default'}], 'textures': ["array.ceus[math.max(0,query.property('nyu:tipo')-1)]"], 'ignore_lighting': True, 'part_visibility': [{'*': "query.property('nyu:tipo') > 0"}]},
         'controller.render.nyu.migu': {'geometry': 'geometry.default', 'materials': [{'*': 'material.default'}, {'aura*': 'material.aura'}, {'cd*': 'material.aura'}, {'garra*': 'material.aura'}], 'textures': ['texture.default']}}
    salvar(f'{RP}/render_controllers/nyu.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': r})


# ------------------------------------------------------------------ entidades cliente
def entidade(ident, geo=None, tex=None, anims=None, animar=None, mat='entity_emissive_alpha', rc='padrao', escala=None, ovo=None, texturas=None, pre=None, extra=None):
    d = {'identifier': 'nyu:' + ident, 'materials': {'default': mat}, 'textures': texturas or {'default': f'textures/nyu/{tex or ident}'}, 'geometry': {'default': f'geometry.nyu.{geo or ident}'}, 'render_controllers': ['controller.render.nyu.' + rc]}
    if anims: d['animations'] = {k: 'animation.nyu.' + v for k, v in anims.items()}
    s = {}
    if animar: s['animate'] = animar
    if escala: s['scale'] = str(escala)
    if pre: s['pre_animation'] = pre
    if s: d['scripts'] = s
    if ovo: d['spawn_egg'] = {'base_color': ovo[0], 'overlay_color': ovo[1]}
    if extra: d.update(extra)
    salvar(f'{RP}/entity/{ident}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': d}})


def entidades():
    for n, (_, _, a, b) in MALDICOES.items():
        if n == 'carrilhao':
            entidade(n, 'colosso', 'colosso', {'parado': 'colosso.parado', 'andar': 'colosso.andar'}, [{'parado': 'query.modified_move_speed < 0.05'}, {'andar': 'query.modified_move_speed >= 0.05'}], ovo=(a, b), escala=1.15)
        else:
            entidade(n, anims={'vida': n + '.vida'}, animar=['vida'], ovo=(a, b), escala={'afogado': 1.2, 'rainha': 1.25, 'garganta': 1.15}.get(n))
    entidade('colosso', anims={'parado': 'colosso.parado', 'andar': 'colosso.andar'}, animar=[{'parado': 'query.modified_move_speed < 0.05'}, {'andar': 'query.modified_move_speed >= 0.05'}], escala=1.5)
    entidade('raposa', anims={'caudas': 'raposa.caudas', 'parada': 'raposa.parada', 'andar': 'raposa.andar', 'correr': 'raposa.correr', 'pulo': 'raposa.pulo'},
             animar=['caudas', {'parada': 'query.is_on_ground && query.modified_move_speed < 0.05'}, {'andar': 'query.is_on_ground && query.modified_move_speed >= 0.05 && query.ground_speed < 9'}, {'correr': 'query.is_on_ground && query.modified_move_speed >= 0.05 && query.ground_speed >= 9'}, {'pulo': '!query.is_on_ground'}], escala=2.4)
    entidade('lobo', anims={'vida': 'lobo.vida'}, animar=['vida'])
    entidade('clone', anims={'andar': 'j.andar'}, animar=[{'andar': 'query.modified_move_speed > 0.05'}])
    for n, a, e in (('arvore', 'arvore.vento', 2.6), ('santuario', 'santuario.vida', 2.4), ('coracao', 'coracao.bater', None), ('trono', 'trono.vida', 1.35), ('cadeira', 'cadeira.rodar', None), ('membro', 'membro.cair', None),
                    ('armila', 'armila.vida', 3), ('tear', 'tear.vida', 2.4), ('mascarao', 'mascarao.vida', 2.2), ('sinao', 'sinao.vida', 2.2), ('livro', 'livro.vida', 2.2), ('forja', 'forja.vida', 2.4), ('bambu', 'bambu.vida', 1.3), ('lanternas', 'lanternas.vida', 1.6), ('lotus', 'lotus.vida', 2.4)):
        entidade(n, anims={'vida': a}, animar=['vida'], escala=e)
    for n in ('fx_corte', 'fx_esfera', 'fx_onda', 'fx_pilar'):
        entidade(n, anims={'vida': n + '.vida'}, animar=['vida'], mat='entity_alphablend', rc='fx', escala="query.property('nyu:escala')")
    entidade('ceu', anims={'girar': 'ceu.girar'}, animar=['girar'], mat='entity_alphatest', rc='ceu', texturas={n: f'textures/nyu/ceu_{n}' for n in CEUS} | {'default': 'textures/nyu/ceu_espelho'})


# ------------------------------------------------------------------ equipáveis
def equip(ident, geo, tex, anims=None, animar=None, rc='padrao', mats=None, pai=None):
    d = {'identifier': 'nyu:' + ident, 'materials': mats or {'default': 'entity_emissive_alpha', 'enchanted': 'entity_emissive_alpha'}, 'textures': {'default': f'textures/nyu/{tex}', 'enchanted': 'textures/misc/enchanted_item_glint'},
         'geometry': {'default': f'geometry.nyu.{geo}'}, 'render_controllers': ['controller.render.nyu.' + rc]}
    if anims: d['animations'] = {k: 'animation.nyu.' + v for k, v in anims.items()}
    s = {}
    if animar: s['animate'] = animar
    if pai: s['parent_setup'] = pai
    if s: d['scripts'] = s
    salvar(f'{RP}/attachables/{ident}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': d}})


def equipaveis():
    pt = [{'primeira': 'context.is_first_person == 1.0'}, {'terceira': 'context.is_first_person == 0.0'}]
    for a in ARMAS: equip(a, a, a, {'primeira': 'arma.primeira', 'terceira': 'arma.terceira'}, pt)
    for c in CLAS: equip('orbe_' + c, 'orbe_' + c, 'orbe_' + c, {'primeira': 'orbe.primeira', 'terceira': 'orbe.terceira'}, pt)
    for i in range(5): equip(f'migu_{i}', f'migu_{i}', 'migu', {'vida': 'migu.vida'}, ['vida'], 'migu', {'default': 'entity_emissive_alpha', 'enchanted': 'entity_emissive_alpha', 'aura': 'entity_alphablend'})
    esconde = {'peito': 'variable.chest_layer_visible = 0.0;', 'calca': 'variable.leg_layer_visible = 0.0;', 'bota': 'variable.boot_layer_visible = 0.0;'}
    for r in ROUPAS:
        for p in PECAS:
            equip(f'{r}_{p}', f'{r}_{p}', f'{r}_{p}', {'vento': f'roupa.{r}_peito'} if p == 'peito' else None, ['vento'] if p == 'peito' else None, pai=esconde[p])


# ------------------------------------------------------------------ boneco do HUD (fonte)
def fonte():
    """768 glifos: 4 membros x 4 estados (inteiro/ferido/cortado/regenerando) x 3 saúdes de cabeça e tronco."""
    EST = [(236, 240, 246), (240, 60, 60), None, (255, 150, 200)]; TR = [(236, 240, 246), (255, 176, 70), (240, 50, 50)]
    esc = lambda c, k: tuple(int(x * k) for x in c)
    for s in range(3):
        folha = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
        for i in range(256):
            g = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(g); t = TR[s]
            def parte(x0, y0, x1, y1, c):
                d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=(14, 10, 20, 255)) if c else None
                if c: d.rectangle((x0, y0, x1, y1), fill=(*c, 255)); d.line((x1, y0, x1, y1), fill=(*esc(c, .72), 255))
            # visto de costas: direita do jogador = direita da tela
            pos = {'bd': (11, 6, 12, 10), 'be': (3, 6, 4, 10), 'pd': (8, 12, 9, 15), 'pe': (6, 12, 7, 15)}
            parte(6, 6, 9, 10, t); parte(6, 1, 9, 4, t)
            for k, (nome, (x0, y0, x1, y1)) in enumerate(pos.items()):
                e = (i >> (2 * k)) & 3
                if e == 2:  # cortado: só um toco vermelho
                    if nome[0] == 'b': d.point((x0 if nome == 'bd' else x1, y0), fill=(200, 20, 30, 255)); d.point((x0 if nome == 'bd' else x1, y0 + 1), fill=(120, 8, 16, 255))
                    else: d.line((x0, y0, x1, y0), fill=(200, 20, 30, 255))
                elif e == 3:  # regenerando: metade crescendo
                    parte(x0, y0, x1, y0 + (y1 - y0) // 2, EST[3])
                else: parte(x0, y0, x1, y1, EST[e])
            if s == 2: d.point((7, 7), fill=(60, 0, 0, 255)); d.point((8, 8), fill=(60, 0, 0, 255))
            folha.paste(g.resize((32, 32), Image.NEAREST), (i % 16 * 32, i // 16 * 32))
        folha.save(_p(f'font/glyph_F{s}.png'), optimize=True)


def _p(rel):
    c = os.path.join(RP, rel); os.makedirs(os.path.dirname(c), exist_ok=True); return c


# ------------------------------------------------------------------ blocos
def blocos():
    S = 64; rng = np.random.default_rng(11); Y, X = np.mgrid[0:S, 0:S]
    borda = np.minimum(np.minimum(X, S - 1 - X), np.minimum(Y, S - 1 - Y))
    vidro = np.zeros((S, S, 4)); vidro[..., :3] = 255; vidro[..., 3] = 26; n = fractal(S, S, 32, rng, wrap=True); vidro[..., 3] += 10 * n
    salvar_img('textures/nyu/bloco/espelho', vidro)
    def tint(nome, c, a, brilha=0): t = np.zeros((S, S, 4)); t[..., :3] = cor(c) + 26 * (n[..., None] - .5); t[..., 3] = a + brilha * n; salvar_img('textures/nyu/bloco/' + nome, t)
    tint('piso_claro', 'ffeef6', 70, 24); tint('piso_escuro', '120c1e', 120, 30); tint('piso_rubro', '5a0713', 110, 40); tint('piso_quente', 'ff8a3a', 60, 30); tint('piso_agua', '4a86b0', 80, 30)
    g = np.zeros((S, S, 4)); f = rng.random((S, S)); gc = fractal(S, S, 16, rng, wrap=True)[..., None]; g[..., :3] = cor('e58bb0') * (1 - gc) + cor('f9c9dc') * gc; g[..., :3] *= (.88 + .2 * f)[..., None]; g[..., 3] = 255
    for _ in range(46):
        y, x = rng.integers(0, S, 2)
        for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1)): g[(y + dy) % S, (x + dx) % S, :3] = cor('fff2f7' if rng.random() < .6 else 'ff6fa5')
    salvar_img('textures/nyu/bloco/relva_sakura', g)
    c = np.zeros((S, S, 4)); m = fractal(S, S, 14, rng, wrap=True); veia = np.exp(-((m - .5) / .03) ** 2)[..., None]; c[..., :3] = (cor('5b1626') * (1 - m[..., None]) + cor('a83a4d') * m[..., None]) * (1 - veia) + cor('ff5a78') * veia; c[..., 3] = 255
    salvar_img('textures/nyu/bloco/carne', c)
    for nome, a, b in (('pedra_oca', '241d33', '4b3f63'), ('osso_velho', 'cdbf9e', 'efe6cd'), ('telha_noite', '1c2740', '3e5a86')):
        t = np.zeros((S, S, 4)); m = fractal(S, S, 16, rng, wrap=True)[..., None]; t[..., :3] = cor(a) * (1 - m) + cor(b) * m; lin = ((Y % 16 == 0) | (((X + (Y // 16 % 2) * 16) % 32) == 0)); t[lin, :3] *= .62; t[..., 3] = 255; salvar_img('textures/nyu/bloco/' + nome, t)
    BL = ['espelho', 'piso_claro', 'piso_escuro', 'piso_rubro', 'piso_quente', 'piso_agua', 'relva_sakura', 'carne', 'pedra_oca', 'osso_velho', 'telha_noite']
    salvar(f'{RP}/textures/terrain_texture.json', {'resource_pack_name': 'nyu', 'texture_name': 'atlas.terrain', 'padding': 8, 'num_mip_levels': 4, 'texture_data': {'nyu_' + b: {'textures': 'textures/nyu/bloco/' + b} for b in BL}})
    salvar(f'{RP}/blocks.json', {'format_version': '1.21.40', **{'nyu:' + b: {'sound': 'glass' if b[:4] in ('espe', 'piso') else ('grass' if 'relva' in b else 'slime' if b == 'carne' else 'stone')} for b in BL}})


def nevoas():
    for n, c in NEVOA.items():
        salvar(f'{RP}/fogs/{n}.json', {'format_version': '1.16.100', 'minecraft:fog_settings': {'description': {'identifier': 'nyu:nevoa_' + n}, 'distance': {k: {'fog_start': 60, 'fog_end': 200, 'fog_color': '#' + c, 'render_distance_type': 'fixed'} for k in ('air', 'weather')}}})


def hud_json():
    salvar(f'{RP}/ui/hud_screen.json', {'namespace': 'hud', 'nyu_corpo': {'type': 'label', 'anchor_from': 'bottom_middle', 'anchor_to': 'bottom_middle', 'offset': [-104, -23], 'layer': 40, 'font_scale_factor': 1.6, 'color': 'white', 'text': '#nyu_txt',
        'bindings': [{'binding_name': '#hud_title_text_string'}, {'binding_type': 'view', 'source_property_name': "(#hud_title_text_string - 'nyu:')", 'target_property_name': '#nyu_txt'}, {'binding_type': 'view', 'source_property_name': "(not ((#hud_title_text_string - 'nyu:') = #hud_title_text_string))", 'target_property_name': '#visible'}]},
        'root_panel': {'modifications': [{'array_name': 'controls', 'operation': 'insert_back', 'value': [{'nyu_corpo@hud.nyu_corpo': {}}]}]}})


def nomes_itens():
    n = {'orbe_' + k: ('Orbe Negra do Rei' if k == 'demo' else f'Orbe · {v}') for k, v in CLAS.items()}
    n |= {k: v[0] for k, v in ARMAS.items()} | {k: v[0] for k, v in COMIDAS.items()} | MISC
    n |= {f'{r}_{p}': f'{PECAS[p][0]} {ROUPAS[r]}' for r in ROUPAS for p in PECAS} | {f'migu_{i}': 'Nyu, a Maldição Viva' for i in range(5)}
    return n


def itens_tex():
    salvar(f'{RP}/textures/item_texture.json', {'resource_pack_name': 'nyu', 'texture_name': 'atlas.items', 'texture_data': {'nyu_' + k: {'textures': f'textures/nyu/item/{"migu" if k.startswith("migu_") else k}'} for k in nomes_itens()}})


BLOCOS = {'espelho': 'Piso-Espelho', 'piso_claro': 'Piso de Névoa Rosa', 'piso_escuro': 'Piso da Noite', 'piso_rubro': 'Piso Carmesim', 'piso_quente': 'Piso de Brasa', 'piso_agua': 'Piso d’Água', 'relva_sakura': 'Relva de Sakura', 'carne': 'Carne Viva', 'pedra_oca': 'Pedra Oca', 'osso_velho': 'Osso Antigo', 'telha_noite': 'Telha da Noite'}


def textos():
    L = ['pack.name=Jujutsu Nyu', 'pack.description=O universo do Rei Nyu · créditos @0neajx']
    L += [f'item.nyu:{k}={v}' for k, v in nomes_itens().items()]
    for d in ({k: v[0] for k, v in MALDICOES.items()}, CENARIO, ALIADOS):
        for k, v in d.items(): L += [f'entity.nyu:{k}.name={v}', f'item.spawn_egg.entity.nyu:{k}.name=Invocar {v}']
    L += [f'tile.nyu:{k}.name={v}' for k, v in BLOCOS.items()]
    L += ['action.hint.exit.nyu:raposa=Agache para voltar à forma normal', 'action.hint.exit.nyu:colosso=Agache para voltar à forma normal', 'action.hint.exit.nyu:cadeira=Agache para sair', 'action.hint.exit.nyu:trono=Agache para levantar']
    for l in ('pt_BR', 'en_US', 'pt_PT'): open(_p(f'texts/{l}.lang'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    salvar(f'{RP}/texts/languages.json', ['en_US', 'pt_BR', 'pt_PT'])


def manifesto():
    salvar(f'{RP}/manifest.json', {'format_version': 2, 'header': {'name': 'pack.name', 'description': 'pack.description', 'uuid': uid('rp'), 'version': VERSAO, 'min_engine_version': [1, 26, 51]}, 'modules': [{'type': 'resources', 'uuid': uid('rp-mod'), 'version': VERSAO}], 'metadata': {'authors': ['@0neajx'], 'product_type': 'addon'}, 'dependencies': [{'uuid': uid('bp'), 'version': VERSAO}]})


def tudo():
    particulas(); rcs(); entidades(); equipaveis(); fonte(); blocos(); nevoas(); hud_json(); itens_tex(); textos(); manifesto()


if __name__ == '__main__':
    tudo()
