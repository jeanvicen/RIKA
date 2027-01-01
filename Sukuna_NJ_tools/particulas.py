"""Texturas de efeito e partículas, tudo calculado aqui."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from base import *
def campo(n): g = (np.arange(n) + .5) / n * 2 - 1; return np.meshgrid(g, g)
def ruido(n, s, b): r = np.random.default_rng(s).random((n, n)); q = np.fft.fft2(r); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; q *= np.exp(-((f / b) ** 2)); v = np.real(np.fft.ifft2(q)); return (v - v.min()) / (v.max() - v.min())
def tex(n, a, cor=None):
    a = np.clip(a, 0, 1); h, w = a.shape; im = np.zeros((h, w, 4)); im[..., :3] = 255 if cor is None else cor; im[..., 3] = a * 255; img(f'{RP}/textures/{NS}/vfx/{n}.png', Image.fromarray(im.astype('uint8'), 'RGBA'))
def texturas():
    x, y = campo(128); d = np.hypot(x, y); a = np.arctan2(y, x)
    tex('luz', np.clip(1 - d, 0, 1) ** 2 * 1.1); tex('estouro', np.clip(1 - d, 0, 1) ** 1.6 * (.35 + .65 * np.abs(np.cos(a * 4 + np.sin(a * 3))) ** 6) + np.clip(1 - d * 2.6, 0, 1))
    tex('caco', (np.abs(x) + np.abs(y) * 2.2 < .8) * (.75 + .25 * x))
    x2, y2 = campo(256); d2 = np.hypot(x2, y2); a2 = np.arctan2(y2, x2); r = ruido(256, 4, 9)
    tex('aro', np.exp(-((d2 - .84) / .045) ** 2) + np.clip((d2 - .35) / .5, 0, 1) ** 3 * (d2 < .84) * .55 * (.5 + r))
    # meia-lua: duas curvas, pontas finas
    X = np.linspace(-1, 1, 256)[None]; Y = np.linspace(-1, 1, 64)[:, None]; c = .42 * X ** 2 - .25; w = .30 * (1 - np.abs(X) ** 1.6) + 1e-3; u = (Y - c) / w; lam = np.exp(-(u / .22) ** 2) + np.where((u > 0) & (u < 1), (1 - u) * .55, 0); lam = np.broadcast_to(lam, (64, 256)) * np.clip((1 - np.abs(X)) * 9, 0, 1)
    al = np.clip(lam, 0, 1); im = np.zeros((64, 256, 4)); im[..., 0] = 255; im[..., 1] = im[..., 2] = np.clip(70 + 200 * np.exp(-(u / .25) ** 2), 0, 255); im[..., 3] = al * 255; img(f'{RP}/textures/{NS}/vfx/lamina.png', Image.fromarray(im.astype('uint8'), 'RGBA'))
    tex('risco', np.broadcast_to(np.exp(-(Y / (.16 * (1 - np.abs(X) ** 2) + .005)) ** 2), (64, 256)) * np.clip((1 - np.abs(X)) * 4, 0, 1))
    # rasgo no espaço: miolo preto, borda acesa e dentada
    j = np.interp(X[0], np.linspace(-1, 1, 40), np.random.default_rng(8).uniform(-.12, .12, 40))[None]; t = np.abs(Y - j) / (.36 * (1 - np.abs(X) ** 1.5) + .004); im = np.zeros((64, 256, 4)); bo = np.exp(-((t - .8) / .28) ** 2); im[..., 0] = 200 * bo + 10; im[..., 1] = 120 * bo; im[..., 2] = 255 * bo + 14; im[..., 3] = np.clip(np.where(t < .8, 1, bo), 0, 1) * 255 * np.clip((1 - np.abs(X)) * 8, 0, 1); img(f'{RP}/textures/{NS}/vfx/rasgo.png', Image.fromarray(im.astype('uint8'), 'RGBA'))
    # raios: 4 desenhos lado a lado
    im = Image.new('L', (1024, 1024)); dr = ImageDraw.Draw(im); rs = np.random.default_rng(5)
    for q in range(4):
        cx = 128 + q * 256; p = [(cx, 0)]
        for k in range(1, 15): p.append((cx + rs.uniform(-62, 62) * math.sin(k / 15 * math.pi), k * 1024 / 14))
        dr.line(p, fill=255, width=16, joint='curve')
        for k in (3, 6, 9, 11): s = rs.choice((-1, 1)); dr.line([p[k], (p[k][0] + s * 46, p[k][1] + 56), (p[k][0] + s * 60, p[k][1] + 130)], fill=230, width=8)
    b = np.asarray(im, float) / 255; g = np.asarray(im.filter(ImageFilter.GaussianBlur(16)), float) / 255; q = np.clip(b + g * 1.5, 0, 1); q = np.asarray(Image.fromarray((q * 255).astype('uint8')).resize((512, 512), Image.LANCZOS), float) / 255; tex('raio', q)
    im = np.zeros((512, 512, 4)); b2 = np.asarray(im_ := Image.fromarray((b * 255).astype('uint8')).resize((512, 512), Image.LANCZOS), float) / 255; im[..., 0] = np.clip(230 * (q - b2) * 2.2 + 10, 0, 255); im[..., 3] = q * 255; img(f'{RP}/textures/{NS}/vfx/raio_negro.png', Image.fromarray(im.astype('uint8'), 'RGBA'))
    # chama e fumaça: 16 quadros
    F = np.zeros((512, 512, 4)); S = np.zeros((512, 512, 4)); n1, n2 = ruido(256, 11, 10), ruido(256, 12, 22)
    for k in range(16):
        t = k / 15; yy, xx = (k // 4) * 128, (k % 4) * 128; s1 = np.roll(n1, -k * 11, 0)[:128, :128]; s2 = np.roll(n2, -k * 17, 0)[:128, :128]; h = (1 - y) / 2
        v = np.clip(1.25 - np.abs(x + (s1 - .5) * .7 * h) / (.62 * (1 - h * .72)) - h * .55 - t * .75 + (s1 * .8 + s2 * .5 - .62) * 1.5, 0, 1) * np.clip((1 + y * -1 + .98) * 1.2, 0, 1) * np.clip((1 - np.abs(x)) * 5, 0, 1) * np.clip((1 - y) * 6, 0, 1)
        F[yy:yy + 128, xx:xx + 128] = np.dstack([np.full_like(v, 255), np.clip(40 + 250 * v, 0, 250), np.clip(-120 + 330 * v, 0, 220), np.clip(v * 1.9, 0, 1) * 255])
        v = np.clip(1.05 - d * (1.05 - t * .1) - t * .5 + (s1 + s2 * .6 - .8) * 1.1, 0, 1) * np.clip((1 - d) * 4, 0, 1); S[yy:yy + 128, xx:xx + 128] = np.dstack([np.full_like(v, 110 + 90 * 1) * (.55 + .45 * s1)] * 3 + [np.clip(v * 1.3, 0, 1) * 235])
    for n, q in (('chama', F), ('fumaca', S)): img(f'{RP}/textures/{NS}/vfx/{n}.png', Image.fromarray(np.clip(q, 0, 255).astype('uint8'), 'RGBA'))
    # rachadura no chão
    im = Image.new('L', (512, 512)); dr = ImageDraw.Draw(im); rs = np.random.default_rng(31)
    def ramo(px, py, ang, L, w):
        while L > 0 and w > .8:
            s = rs.uniform(16, 34); qx, qy = px + math.cos(ang) * s, py + math.sin(ang) * s; dr.line([(px, py), (qx, qy)], fill=255, width=max(1, int(w))); px, py = qx, qy; ang += rs.uniform(-.5, .5); L -= s; w *= .88
            if rs.random() < .34: ramo(px, py, ang + rs.choice((-1, 1)) * rs.uniform(.5, 1), L * .6, w * .7)
    for k in range(9): ramo(256, 256, k * .698 + rs.uniform(-.2, .2), 250, 11)
    b = np.asarray(im.resize((256, 256), Image.LANCZOS), float) / 255; g = np.asarray(im.filter(ImageFilter.GaussianBlur(9)).resize((256, 256)), float) / 255; fd = np.clip((1 - d2) * 3, 0, 1); q = np.zeros((256, 256, 4)); q[..., 0] = np.clip(255 * g * 2.6 * (1 - b * .2), 0, 255); q[..., 1] = np.clip(90 * g * 2 * b, 0, 255); q[..., 2] = 12; q[..., 3] = np.clip(b + g * 1.1, 0, 1) * 255 * fd; img(f'{RP}/textures/{NS}/vfx/racha.png', Image.fromarray(q.astype('uint8'), 'RGBA'))
    # eclipse: disco negro com coroa
    co = np.exp(-np.clip(d2 - .5, 0, 1) * 7) * (.55 + .45 * np.abs(np.sin(a2 * 9 + np.sin(a2 * 5) * 2))) * np.clip((1 - d2) * 4, 0, 1); q = np.zeros((256, 256, 4)); fo = co * np.clip((d2 - .49) * 40, 0, 1); q[..., 0] = 255 * fo; q[..., 1] = 190 * fo * np.exp(-((d2 - .52) / .03) ** 2) + 30 * fo; q[..., 2] = 50 * fo; q[..., 3] = np.where(d2 < .5, 1, co) * 255; img(f'{RP}/textures/{NS}/vfx/eclipse.png', Image.fromarray(np.clip(q, 0, 255).astype('uint8'), 'RGBA'))
V = 'variable.'; T = f'({V}particle_age/{V}particle_lifetime)'; r1, r2, r3, r4 = (f'{V}particle_random_{i}' for i in range(1, 5)); Z, R = V + 'size', V + 'radius'; SAI = f'math.min(1,(1-{T})*3)'; PULSO = f'math.sin({T}*180)'; ABRE = f'(1-math.pow(1-{T},3))'
DIM = {'lamina': (256, 64), 'risco': (256, 64), 'rasgo': (256, 64), 'aro': (256, 256), 'selo': (256, 256), 'racha': (256, 256), 'eclipse': (256, 256), 'raio': (512, 512), 'raio_negro': (512, 512), 'chama': (512, 512), 'fumaca': (512, 512)}
ponto = lambda d=(0, 1, 0): {'minecraft:emitter_shape_point': {'direction': list(d)}}
disco = lambda r=R, d=(0, 1, 0): {'minecraft:emitter_shape_disc': {'plane_normal': 'y', 'radius': r, 'direction': d if isinstance(d, str) else list(d)}}
bola = lambda r=R, d='outwards', casca=False: {'minecraft:emitter_shape_sphere': {'radius': r, 'surface_only': casca, 'direction': d}}
def part(n, t, soma, num, dura, tam, cor, forma, vel=0, acel=(0, 0, 0), freio=0, gira=0, rot=0, cam='lookat_xyz', quadros=False, faixa=False, colide=False):
    w, h = DIM.get(t, (128, 128)); uv = {'texture_width': w, 'texture_height': h, 'uv': [0, 0], 'uv_size': [w, h]}
    if quadros: uv['uv'] = [f'math.mod(math.floor({T}*15.9),4)*128', f'math.floor(math.floor({T}*15.9)/4)*128']; uv['uv_size'] = [128, 128]
    if faixa: uv['uv'] = [f'math.floor({r4}*3.99)*128', 0]; uv['uv_size'] = [128, 512]
    c = {'minecraft:emitter_rate_instant': {'num_particles': num}, 'minecraft:emitter_lifetime_once': {'active_time': .05}, 'minecraft:particle_lifetime_expression': {'max_lifetime': dura}, 'minecraft:particle_initial_speed': vel, 'minecraft:particle_initial_spin': {'rotation': rot, 'rotation_rate': gira}, 'minecraft:particle_motion_dynamic': {'linear_acceleration': list(acel), 'linear_drag_coefficient': freio},
         'minecraft:particle_appearance_billboard': {'size': list(tam), 'facing_camera_mode': cam, 'uv': uv}, 'minecraft:particle_appearance_tinting': {'color': list(cor)}, **forma}
    if colide: c['minecraft:particle_motion_collision'] = {'collision_drag': 4, 'coefficient_of_restitution': .25, 'collision_radius': .1}
    grava(f'{RP}/particles/{n}.particle.json', {'format_version': '1.10.0', 'particle_effect': {'description': {'identifier': f'{NS}:{n}', 'basic_render_parameters': {'material': 'particles_add' if soma else 'particles_blend', 'texture': f'textures/{NS}/vfx/{t}'}}, 'components': c}})
def particulas():
    RGB = (V + 'r', V + 'g', V + 'b'); plano = 'emitter_transform_xz'; ql = lambda k: (k, k)
    corte = lambda k=1, h=.25: (f'{Z}*{k}*(0.45+0.55*{ABRE})', f'{Z}*{h}*(1-{T}*0.7)')
    part('lamina', 'lamina', 0, 1, .3, corte(), (1, 1, 1, SAI), ponto(), rot=V + 'roll'); part('lamina_rubra', 'lamina', 1, 1, .42, corte(1, .34), (1, .1, .12, f'(1-{T})*0.9'), ponto(), rot=V + 'roll')
    part('rasgo', 'rasgo', 0, 1, f'0.5+{r1}*0.25', (f'{Z}*(0.5+0.5*{ABRE})', f'{Z}*0.16*(1-{T})'), (1, 1, 1, SAI), ponto(), rot=V + 'roll')
    part('rastro', 'risco', 1, 2, .3, (f'0.7+{r1}*0.6', f'0.05*(1-{T})'), (1, .12, .14, f'(1-{T})*0.7'), bola(.5), rot=f'-12+{r2}*24'); part('arco', 'lamina', 1, 1, .2, corte(1, .3), (1, .16, .14, f'1-{T}'), ponto(), rot=V + 'roll')
    part('fagulha', 'risco', 1, 12, f'0.25+{r1}*0.35', (f'(0.18+{r2}*0.3)*{Z}', f'0.03*{Z}*(1-{T})'), (1, f'0.3+{r3}*0.6', .2, f'1-{T}'), bola(.15), vel=f'4+{r4}*8', acel=(0, -12, 0), freio=1.5, rot=f'{r1}*360')
    part('impacto', 'estouro', 1, 1, .24, ql(f'{Z}*(0.3+0.9*{ABRE})'), (1, .38, .26, f'1-{T}'), ponto(), rot=f'{r1}*360'); part('clarao', 'luz', 1, 1, .4, ql(f'{R}*(0.4+1.1*{ABRE})'), (1, f'0.35+{V}g*0.65', f'0.3+{V}b*0.7', f'math.pow(1-{T},1.5)'), ponto())
    for n, cor in (('onda', (1, .16, .14)), ('onda_fogo', (1, .55, .12)), ('onda_azul', (.35, .75, 1)), ('onda_verde', (.3, 1, .6))): part(n, 'aro', 1, 1, .5, ql(f'{R}*{ABRE}'), (*cor, f'(1-{T})*0.95'), ponto(), cam=plano)
    for n, cor, w in (('coluna', (1, .1, .12), 1.5), ('coluna_fina', (1, .12, .1), .4)): part(n, 'luz', 1, 2, f'0.9+{r1}*0.5', (f'{w}*(1-{T}*0.7)', f'10*math.min(1,{T}*6)'), (*cor, f'{PULSO}*0.8'), ponto(), cam='rotate_y')
    part('coluna_fogo', 'luz', 1, 3, f'1.4+{r1}', (f'{Z}*1.6*(1-{T}*0.6)', f'14*math.min(1,{T}*5)'), (1, f'0.35+{r2}*0.35', .08, f'{PULSO}*0.75'), ponto(), cam='rotate_y'); part('luz', 'luz', 1, 1, 1.3, (f'0.35+0.5*{PULSO}', f'9*math.min(1,{T}*3)'), (1, .12, .08, f'{PULSO}*0.55'), ponto(), cam='rotate_y')
    part('cura', 'luz', 1, 16, f'0.7+{r1}*0.7', ql(f'0.06+{r2}*0.08'), (.3, 1, f'0.5+{r3}*0.3', SAI), disco(), vel=f'1+{r4}*1.6', acel=(0, 1, 0)); part('suga', 'luz', 1, 30, f'0.3+{r1}*0.25', (ql(f'0.05+{r2}*0.11')), (*RGB, f'math.min(1,{T}*3)'), bola(d='inwards', casca=True), vel=f'{R}*2.6')
    part('gota', 'luz', 0, 20, f'1.2+{r1}*1.2', (f'0.03+{r2}*0.05', f'0.06+{r2}*0.1'), (.6, 0, .03, SAI), disco(), vel=f'0.5+{r3}*1.6', acel=(0, .9, 0)); part('cinza', 'luz', 0, 26, f'5+{r1}*3', ql(f'0.03+{r2}*0.05'), (f'0.25+{r3}*0.75', f'{r3}*0.22', f'{r3}*0.05', f'math.min(1,{PULSO}*3)'), disco(d=(0, -1, 0)), vel=f'0.8+{r4}*0.8', acel=(f'math.sin({V}particle_age*90+{r1}*360)*0.9', 0, f'math.cos({V}particle_age*70+{r2}*360)*0.9'), freio=.4)
    fum = lambda n, num, d, t, cor, f, **k: part(n, 'fumaca', 0, num, d, ql(t), cor, f, quadros=True, rot=f'{r1}*360', gira=f'-14+{r2}*28', **k)
    fum('nevoa', 7, f'3+{r1}*1.5', f'2+{T}*2+{r2}', (.45, .03, .06, f'{PULSO}*0.4'), disco(d=(1, 0, .4)), vel=f'0.3+{r3}*0.5'); fum('fumaca', 8, f'1.2+{r1}*1', f'{Z}*(0.5+{T}*0.9)', (.42, .36, .36, f'0.8*{SAI}'), bola(), vel=f'1+{r3}*1.5', acel=(0, 1.2, 0), freio=1)
    fum('cogumelo', 6, f'3.4+{r1}*1.6', f'{Z}*(0.6+{T}*0.7)', (f'math.max(0.22,1-{T}*1.5)', f'math.max(0.14,0.55-{T}*1.1)', f'math.max(0.13,0.16-{T}*0.1)', f'0.95*{SAI}'), bola(), vel=f'0.8+{r3}*1.6', acel=(0, 1.3, 0), freio=.5); fum('bola', 9, f'0.7+{r1}*0.6', f'{Z}*(0.35+0.75*{ABRE})', (1, f'0.75-{T}*0.5', f'0.35-{T}*0.3', SAI), bola(f'{Z}*0.25'), vel=f'{Z}*0.7', freio=3)
    fum('nuvem', 12, f'1.6+{r1}*0.8', f'2.2+{r2}*1.6', (.16, .18, .3, f'0.85*{PULSO}'), disco(), vel=.3)
    part('chama', 'chama', 1, 7, f'0.45+{r1}*0.5', ql(f'{Z}*(0.7+{r2}*0.6)'), (1, 1, 1, SAI), bola(f'{Z}*0.5'), vel=f'{V}power*(0.3+{r3}*0.5)', acel=(0, 4, 0), freio=1.4, quadros=True); part('brasa', 'luz', 1, 9, f'0.7+{r1}*0.9', ql(f'0.03+{r2}*0.05'), (1, f'0.35+{r3}*0.4', .08, SAI), bola(), vel=f'0.6+{r4}*1.6', acel=(0, 1.8, 0), freio=.6)
    for n, tt, s in (('raio', 'raio', 1), ('raio_negro', 'raio_negro', 0)): part(n, tt, s, 2, f'0.12+{r1}*0.14', (f'{Z}*0.3', f'{Z}*{1.1 if s else 1.0}'), ((.6, .85, 1) if s else (1, 1, 1)) + (f'1-{T}*0.6',), ponto(), rot=f'{r2}*360', faixa=True)
    part('raio_ceu', 'raio', 1, 2, f'0.22+{r1}*0.16', (f'{Z}*1.5', 6.5), (.7, .9, 1, f'(math.mod({V}particle_age,0.08)>0.03?1:0.45)*(1-{T}*0.5)'), ponto(), cam='rotate_y', faixa=True)
    part('furia', 'luz', 1, 5, f'0.6+{r1}*0.5', (f'0.05+{r2}*0.09', f'0.16+{r2}*0.3'), (.95, .02, .05, f'(1-{T})*0.8'), disco(.55), vel=f'1.2+{r3}*1.4', acel=(0, 1.5, 0))
    part('pedra', 'caco', 0, 26, f'1+{r1}*1.2', ql(f'0.12+{r2}*0.3'), (f'0.2+{r3}*0.18', f'0.17+{r3}*0.14', f'0.17+{r3}*0.14', SAI), disco(d='outwards'), vel=f'{V}power*(0.2+{r4}*0.5)', acel=(0, f'-16+(1-{T})*{V}power*2.2', 0), rot=f'{r1}*360', gira=f'-500+{r2}*1000', colide=True)
    part('pedrinha', 'caco', 0, 10, f'0.5+{r1}*0.5', ql(f'0.05+{r2}*0.09'), (.3, .26, .25, SAI), disco(), vel=f'2+{r3}*4', acel=(0, -13, 0), rot=f'{r1}*360', gira=f'-400+{r2}*800', colide=True); part('sangue', 'luz', 0, 18, f'0.5+{r1}*0.5', ql(f'0.05+{r2}*0.08'), (.55, 0, .03, SAI), bola(.3), vel=f'2+{r3}*4.5', acel=(0, -12, 0), freio=.6, colide=True)
    part('racha', 'racha', 0, 1, 2.6, ql(f'{Z}*math.min(1,0.15+{V}particle_age*5)'), (1, f'1-{T}*0.6', f'1-{T}', SAI), ponto(), cam=plano, rot=f'{r1}*360'); part('eclipse', 'eclipse', 0, 1, .5, ql(f'{Z}*({T}<0.35?1.35-{T}*1.6:0.79+({T}-0.35)*1.7)'), (1, 1, 1, SAI), ponto(), gira=90)
    part('selo', 'selo', 1, 1, 1.5, ql(f'{Z}*math.min(1,0.4+{V}particle_age*4)'), (*RGB, SAI), ponto(), cam=plano, gira=120)
