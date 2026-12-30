"""KUROKAMI - particulas (no maximo ~30 por emissor; tamanho/raio/duracao vem do script por molang)."""
import json, os

NS = 'kurokami'
T = f'textures/particle/{NS}/'
R = lambda n: f'variable.particle_random_{n}'
AGE = '(variable.particle_age / variable.particle_lifetime)'
SOME = f'(1.0 - {AGE})'
PONTO, ESTRELA, FUMO, QUAD, RISCO, CACO, ANEL, FLASH = [(i % 4 * 32, i // 4 * 32) for i in range(8)]
# a cor vem do script (variable.r/g/b); a particula nasce branca e vai para a cor
_c = lambda k, a: [f'math.lerp(1.0, variable.{c}, math.clamp({AGE} * {k}, 0.0, 1.0))' for c in 'rgb'] + [a]
LUZ = _c(3.0, SOME)
BRANCO = _c(1.4, SOME)
CHEIA = [f'variable.{c}' for c in 'rgb'] + ['1.0']
FUNDO = [f'variable.{c} * {0.16}' for c in 'rgb'] + [f'0.85 * {SOME}']
PO = [f'variable.{c}' for c in 'rgb'] + [f'0.75 * {SOME}']


def V(n):
    return f'variable.{n}'


def part(nome, n, vida, tam, uv=PONTO, mat='particles_add', cor=LUZ, forma=None, vel=0, acel=(0, 0, 0), arrasto=0, giro=None, face='lookat_xyz', atlas='atlas', dims=(128, 64), uvt=(32, 32), flip=None, direcao=None):
    c = {'minecraft:emitter_rate_instant': {'num_particles': n}, 'minecraft:emitter_lifetime_once': {'active_time': 0.1},
         **(forma or {'minecraft:emitter_shape_point': {}}),
         'minecraft:particle_lifetime_expression': {'max_lifetime': vida},
         'minecraft:particle_initial_speed': vel,
         'minecraft:particle_motion_dynamic': {'linear_acceleration': list(acel), 'linear_drag_coefficient': arrasto},
         'minecraft:particle_appearance_billboard': {'size': list(tam) if isinstance(tam, (list, tuple)) else [tam, tam], 'facing_camera_mode': face,
                                                     'uv': flip or {'texture_width': dims[0], 'texture_height': dims[1], 'uv': list(uv), 'uv_size': list(uvt)}},
         'minecraft:particle_appearance_tinting': {'color': cor}}
    if direcao:
        c['minecraft:particle_appearance_billboard']['direction'] = direcao
    if giro:
        c['minecraft:particle_initial_spin'] = {'rotation': giro[0], 'rotation_rate': giro[1]}
    return nome, {'format_version': '1.10.0', 'particle_effect': {'description': {'identifier': f'{NS}:{nome}', 'basic_render_parameters': {'material': mat, 'texture': T + atlas}}, 'components': c}}


def esf(r, dir='outwards', sup=False, off=(0, 0, 0)):
    return {'minecraft:emitter_shape_sphere': {'offset': list(off), 'radius': r, 'surface_only': sup, 'direction': dir}}


def caixa(x, y, z, dir='outwards', off=(0, 0, 0)):
    return {'minecraft:emitter_shape_box': {'offset': list(off), 'half_dimensions': [x, y, z], 'surface_only': False, 'direction': dir}}


def disco(r, dir='outwards', sup=False, off=(0, 0, 0)):
    return {'minecraft:emitter_shape_disc': {'offset': list(off), 'radius': r, 'plane_normal': 'y', 'surface_only': sup, 'direction': dir}}


CIMA = [f'({R(1)} - 0.5) * 0.4', 1, f'({R(2)} - 0.5) * 0.4']


def lista():
    uvm = lambda larg: {'texture_width': larg, 'texture_height': larg, 'uv': [0, 0], 'uv_size': [larg, larg]}
    return [
        part('aura', 3, f'0.9 + {R(1)} * 0.7', f'(0.05 + {R(2)} * 0.07) * {SOME}', ESTRELA, forma=caixa(.55, .9, .55, CIMA, (0, .9, 0)), vel=.35),
        part('aura_negra', 2, f'0.8 + {R(1)} * 0.6', f'(0.05 + {R(2)} * 0.08) * {SOME}', QUAD, 'particles_blend', FUNDO, caixa(.5, .8, .5, CIMA, (0, .9, 0)), .5, giro=(f'{R(3)} * 360.0', 120)),
        part('rastro', 4, f'0.45 + {R(1)} * 0.35', f'(0.06 + {R(2)} * 0.1) * {SOME}', PONTO, forma=caixa(.25, .05, .25, CIMA, (0, .1, 0)), vel=.9, acel=(0, .6, 0)),
        part('impacto', 14, f'0.25 + {R(1)} * 0.3', [f'0.05 * {SOME} * (1.0 + {V("tam")})', f'0.28 * {SOME} * (1.0 + {V("tam")})'], RISCO, cor=BRANCO, forma=esf(.1), vel=f'5.0 + {R(2)} * 7.0', arrasto=4, face='direction_y', direcao={'mode': 'derive_from_velocity', 'min_speed_threshold': .01}),
        part('estilhaco', 10, f'0.5 + {R(1)} * 0.5', f'(0.07 + {R(2)} * 0.1) * {SOME}', CACO, 'particles_alpha', CHEIA, esf(.3), f'2.0 + {R(3)} * 4.0', (0, -7, 0), 1, (f'{R(4)} * 360.0', 300)),
        part('corte', 1, .3, f'{V("tam")}', cor=BRANCO, giro=(f'{V("ang")}', 0), atlas='corte',
             flip={'texture_width': 384, 'texture_height': 64, 'flipbook': {'base_UV': [0, 0], 'size_UV': [64, 64], 'step_UV': [64, 0], 'frames_per_second': 20, 'max_frame': 6, 'stretch_to_lifetime': True, 'loop': False}}),
        part('desintegrar', 24, f'0.7 + {R(1)} * 0.9', f'(0.06 + {R(2)} * 0.09) * {SOME}', QUAD, 'particles_blend', [f'variable.{c} * (1.0 - {AGE} * 0.85)' for c in 'rgb'] + ['1.0'], caixa(V('larg'), V('alt'), V('larg'), CIMA, (0, V('alt'), 0)), f'0.8 + {R(3)} * 1.8', (0, 1.4, 0), 1.2, (f'{R(4)} * 360.0', 90)),
        part('anel', 1, V('vida'), f'{V("raio")} * (1.0 - math.pow({SOME}, 3.0))', face='emitter_transform_xz', atlas='anel', flip=uvm(128)),
        part('rachadura', 1, V('vida'), f'{V("tam")} * math.min(1.0, {AGE} * 14.0)', mat='particles_blend', cor=[f'variable.{c}' for c in 'rgb'] + [f'math.clamp({SOME} * 3.0, 0.0, 1.0)'], giro=(f'{R(1)} * 360.0', 0), face='emitter_transform_xz', atlas='rachadura', flip=uvm(128)),
        part('convergir', 12, .45, [f'0.05 * {AGE} + 0.03', f'0.22 * {SOME} + 0.05'], RISCO, forma=esf(V('raio'), 'inwards', True), vel=f'{V("raio")} * 2.1', face='direction_y', direcao={'mode': 'derive_from_velocity', 'min_speed_threshold': .01}),
        part('fumaca', 8, f'0.8 + {R(1)} * 0.9', f'({V("tam")}) * (0.35 + {AGE} * 0.65)', FUMO, 'particles_blend', FUNDO, esf(f'{V("tam")} * 0.5'), f'0.5 + {R(2)} * 1.4', (0, .5, 0), 1, (f'{R(3)} * 360.0', 25)),
        part('flash', 1, .22, f'{V("tam")} * (0.5 + {AGE})', FLASH, giro=(f'{R(1)} * 90.0', 0)),
        part('brasas', 18, f'2.2 + {R(1)} * 2.0', f'(0.05 + {R(2)} * 0.1) * math.sin({AGE} * 180.0)', ESTRELA, forma=caixa(V('raio'), 5, V('raio'), CIMA, (0, 4, 0)), vel=.35),
        part('vento', 14, f'0.35 + {R(1)} * 0.3', [f'0.035 * {SOME}', 1.1], RISCO, cor=BRANCO, forma=disco(V('raio'), [0, 1, 0]), vel=f'9.0 + {R(2)} * 10.0', face='direction_y', direcao={'mode': 'derive_from_velocity', 'min_speed_threshold': .01}),
        part('poeira', 10, f'0.7 + {R(1)} * 0.8', f'0.35 + {AGE} * 0.7', FUMO, 'particles_blend', PO, caixa(V('x'), .3, V('z'), CIMA), f'0.6 + {R(2)} * 1.2', arrasto=1, giro=(f'{R(3)} * 360.0', 30)),
        part('cascalho', 14, f'0.7 + {R(1)} * 0.7', f'(0.09 + {R(2)} * 0.14) * (0.4 + 0.6 * {SOME})', QUAD, 'particles_alpha', [f'variable.{c} * (0.7 + {R(3)} * 0.45)' for c in 'rgb'] + ['1.0'], esf(V('tam')), f'3.0 + {R(4)} * 6.0', (0, -14, 0), .6, (f'{R(1)} * 360.0', 260)),
        part('fagulha', 16, f'0.5 + {R(1)} * 0.8', f'(0.06 + {R(2)} * 0.13) * {SOME}', PONTO, forma=esf(V('tam')), vel=f'0.8 + {R(3)} * 2.4', acel=(0, 4.2, 0), arrasto=.8),
        part('flocos', 16, f'1.3 + {R(1)} * 1.2', f'0.06 + {R(2)} * 0.08', ESTRELA, forma=esf(V('tam')), vel=f'0.5 + {R(3)} * 1.4', acel=(0, -.9, 0), arrasto=1.4, giro=(f'{R(4)} * 360.0', 90)),
    ]


def gerar(rp):
    os.makedirs(f'{rp}/particles/{NS}', exist_ok=True)
    nomes = []
    for n, j in lista():
        with open(f'{rp}/particles/{NS}/{n}.particle.json', 'w') as f:
            json.dump(j, f, separators=(',', ':')); f.write('\n')
        nomes.append(n)
    return nomes
