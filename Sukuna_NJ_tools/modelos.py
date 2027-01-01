"""Modelos 3D: marcas, energia na mão, lâmina voadora, flecha de fogo, Trono de Ossos e o céu do domínio."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from base import *
import marcas
PV = {'waist': [0, 12, 0], 'body': [0, 24, 0], 'head': [0, 24, 0], 'rightArm': [-5, 22, 0], 'leftArm': [5, 22, 0], 'rightLeg': [-1.9, 12, 0], 'leftLeg': [1.9, 12, 0]}
PAI = {'body': 'waist', 'head': 'body', 'rightArm': 'body', 'leftArm': 'body', 'rightLeg': 'waist', 'leftLeg': 'waist'}
def esqueleto():
    """Corpo da Forma Verdadeira antes dos detalhes: seis membros, quatro olhos, boca na barriga e a lança."""
    cx = marcas.caixas(); B = []
    for n, p in PV.items():
        b = {'name': n, 'pivot': list(p), 'cubes': [{**cx[n], 'inflate': .6 if n == 'head' else .54}] if n in cx else []}
        if n in PAI: b['parent'] = PAI[n]
        B.append(b)
    def face(u, h0, h): return {'east': {'uv': [u, 68 + h0], 'uv_size': [4, h]}, 'north': {'uv': [u + 4, 68 + h0], 'uv_size': [4, h]}, 'west': {'uv': [u + 8, 68 + h0], 'uv_size': [4, h]}, 'south': {'uv': [u + 12, 68 + h0], 'uv_size': [4, h]}, 'up': {'uv': [u + 4, 64], 'uv_size': [4, 4]}, 'down': {'uv': [u + 8, 64], 'uv_size': [4, 4]}}
    B += [{'name': 'eyes2', 'parent': 'head', 'pivot': [0, 24, 0], 'cubes': []}, {'name': 'mouth', 'parent': 'body', 'pivot': [0, 16, 0], 'cubes': [{'origin': [-2.6, 13.6, -2.68], 'size': [5.2, 3.2, .06], 'uv': {'north': {'uv': [41, 83], 'uv_size': [10, 12]}}}]}]
    for s, x, u in (('R', -6, 0), ('L', 2, 16)):
        c = x + 2; B += [{'name': 'arm' + s + '2', 'parent': 'body', 'pivot': [c, 19, 1], 'cubes': [{'origin': [x, 13.6, -1], 'size': [4, 6.4, 4], 'uv': face(u, 0, 6)}]}, {'name': 'fore' + s + '2', 'parent': 'arm' + s + '2', 'pivot': [c, 14.6, 1], 'cubes': [{'origin': [x, 7.8, -1], 'size': [4, 6.8, 4], 'uv': face(u, 5.2, 6.8), 'inflate': -.05}]}]
    B += [{'name': 'spear', 'parent': 'foreR2', 'pivot': [-4, 9, 0], 'cubes': []}]
    for n, y, v in (('lipU', 15.2, 82), ('lipD', 13.4, 86.5)): B.append({'name': n, 'parent': 'mouth', 'pivot': [0, 15.2, -2.7], 'cubes': [{'origin': [-2.9, y, -2.82], 'size': [5.8, 1.8, .16], 'uv': {'north': {'uv': [10, v], 'uv_size': [15, 4.5]}}}]})
    return B
def geo(n, bones, tw, th, caixa=(5, 4, 1.5)): grava(f'{RP}/models/entity/{n}.geo.json', {'format_version': '1.16.0', 'minecraft:geometry': [{'description': {'identifier': f'geometry.{NS}.{n}', 'texture_width': tw, 'texture_height': th, 'visible_bounds_width': caixa[0], 'visible_bounds_height': caixa[1], 'visible_bounds_offset': [0, caixa[2], 0]}, 'bones': bones}]}, True)
def cub(uv, c, t, rot=None, piv=None, faces=('north', 'south', 'east', 'west', 'up', 'down')):
    o = {'origin': [round(c[k] - t[k] / 2, 3) for k in range(3)], 'size': [round(x, 3) for x in t], 'uv': {f: {'uv': [uv[0] + .5, uv[1] + .5], 'uv_size': [uv[2] - 1, uv[3] - 1]} for f in faces}}
    if rot: o['rotation'] = [round(x, 2) for x in rot]; o['pivot'] = [round(x, 3) for x in (piv or c)]
    return o
def gira(c, a, r): return (c[0] + math.sin(math.radians(a)) * r, c[1] + math.cos(math.radians(a)) * r, c[2])
CORES = {'desmantelar': (232, 236, 244), 'fatiar': (255, 58, 64), 'trono': (214, 24, 60), 'teia': (240, 70, 120), 'flecha': (255, 142, 32), 'corte': (176, 112, 255), 'eclipse': (255, 36, 44), 'chute': (255, 104, 56), 'trovao': (76, 178, 255), 'sangue': (70, 226, 160)}
def energia(icones):
    """O que aparece na mão: o emblema do poder flutuando, com lâminas girando. A flecha puxa um arco de fogo."""
    for k, cor in CORES.items():
        A = np.zeros((160, 128, 4), 'uint8'); A[:128] = np.asarray(icones[k].resize((128, 128), Image.LANCZOS)); A[:128, :, 3] = np.where(A[:128, :, 3] > 110, 60, 0)   # alfa baixo = aceso neste material
        for x in range(128): t = abs(x / 64 - 1); A[128:, x] = (*[int(255 * (1 - t) + c * t) for c in cor], 12)
        A[144:, :, :3] = (np.array(cor) * .45).astype('uint8'); img(f'{RP}/textures/{NS}/mao/{k}.png', Image.fromarray(A, 'RGBA'))
    C = (0, 31.5, 0); luz = (40, 128, 48, 16); esc = (0, 144, 128, 16); aro = []; aro2 = []
    for i in range(8): a = i * 45; aro += [cub(luz, gira(C, a, 6.4), (.5, 3.2, .5), (0, 0, -a - 62), None), cub(esc, gira(C, a + 20, 6.0), (.35, 2.2, .35), (0, 0, -a - 80), None)]
    for i in range(6): a = i * 60; aro2.append(cub(luz, (C[0], C[1] + math.cos(math.radians(a)) * 5.2, C[2] + math.sin(math.radians(a)) * 5.2), (.3, 1.7, .3), (a + 90, 0, 0)))
    arco = []
    for s in (-1, 1):
        for i in range(7): t = (i + .5) / 7; arco.append(cub(luz, (0, 24 + s * t * 13, -7 + t * t * 7), (.9 - t * .5, 2.3, 1.2 - t * .6), (s * t * 48, 0, 0)))
        arco.append(cub(esc, (0, 24 + s * 6.4, 1), (.2, 13.4, .2), (s * -9, 0, 0)))
    arco += [cub(luz, (0, 24, -3), (.7, .7, 18)), cub(esc, (0, 24, -12.5), (1.8, 1.8, 2.4), (0, 0, 45)), cub(luz, (0, 24, -14.4), (.9, .9, 2.2), (0, 0, 45))]
    geo('mao', [{'name': 'mao', 'pivot': [0, 24, 0], 'binding': 'q.item_slot_to_bone_name(c.item_slot)'}, {'name': 'emblema', 'parent': 'mao', 'pivot': list(C), 'cubes': [cub((0, 0, 128, 128), C, (6.4, 6.4, 6.4))]}, {'name': 'aro', 'parent': 'mao', 'pivot': list(C), 'cubes': aro}, {'name': 'aro2', 'parent': 'mao', 'pivot': list(C), 'cubes': aro2}, {'name': 'arco', 'parent': 'mao', 'pivot': [0, 24, 0], 'cubes': arco}], 128, 160)
    grava(f'{RP}/animations/mao.animation.json', {'format_version': '1.8.0', 'animations': {
        f'animation.{NS}.mao': {'loop': True, 'bones': {'emblema': {'position': [0, 'math.sin(q.life_time*130)*0.5', 0], 'rotation': ['q.life_time*38', 'q.life_time*64', 0], 'scale': '(1+math.sin(q.life_time*260)*0.05+v.c*0.25)*(v.a?0:1)'}, 'aro': {'rotation': [0, 0, 'q.life_time*70+v.g'], 'scale': '(1+v.c*0.35)*(v.a?0:1)'}, 'aro2': {'rotation': ['q.life_time*-110-v.g', 'q.life_time*40', 0], 'scale': '(1+v.c*0.2)*(v.a?0:1)'}, 'arco': {'scale': 'v.a*(0.2+v.c)*1.1', 'rotation': [0, 0, 'math.sin(q.life_time*900)*v.c*1.5']}}},
        f'animation.{NS}.mao_terceira': {'loop': True, 'bones': {'mao': {'position': [0, -3, -1.5], 'rotation': [72, 0, 0], 'scale': .74}}},
        f'animation.{NS}.mao_primeira': {'loop': True, 'bones': {'mao': {'position': [4.03, -1.53, 2.5], 'rotation': [83.1, 44.3, -87], 'scale': .62}}}}})
def rotulos(): return lambda n: f"q.property('{NS}:{n}')"
def lamina():
    """Meia-lua de três camadas: miolo branco, fio aceso e sombra. 6 blocos de ponta a ponta no tamanho 1."""
    for n, a, b in (('lamina', (255, 250, 246), (230, 26, 40)), ('vazio', (250, 236, 255), (120, 40, 230))):
        A = np.zeros((16, 64, 4), 'uint8')
        for x in range(64): t = x / 63; A[:, x, :3] = [int(a[k] * (1 - t) + b[k] * t) for k in range(3)]; A[:, x, 3] = 10
        A[12:, :, :3] = (16, 2, 10); img(f'{RP}/textures/{NS}/{n}.png', Image.fromarray(A, 'RGBA'))
    C = []; N = 26
    for i in range(N):
        t = (i + .5) / N * 2 - 1; x = t * 48; z = -(1 - t * t) * 20; ang = math.degrees(math.atan(2 * t * 20 / 48)); L = 96 / N * math.sqrt(1 + (2 * t * 20 / 48) ** 2) + .5; w = (1 - abs(t) ** 1.8)
        C += [cub((0, 0, 8, 12), (x, 0, z), (L, .35 + w * .5, .8 + w * 3.2), (0, -ang, 0)), cub((26, 0, 10, 12), (x, 0, z + 1.4 + w * 2.2), (L, .2 + w * 1.0, 1 + w * 4.2), (0, -ang, 0)), cub((50, 0, 12, 12), (x, 0, z + 3.5 + w * 5), (L, .15 + w * .5, .8 + w * 5), (0, -ang, 0)), cub((0, 12, 64, 4), (x, 0, z + 5 + w * 8), (L, .1 + w * .3, .5 + w * 3), (0, -ang, 0))]
    geo('lamina', [{'name': 'raiz', 'pivot': [0, 0, 0]}, {'name': 'inclina', 'parent': 'raiz', 'pivot': [0, 0, 0]}, {'name': 'rola', 'parent': 'inclina', 'pivot': [0, 0, 0], 'cubes': C}], 64, 16, (40, 40, 0))
def flecha():
    A = np.zeros((32, 64, 4), 'uint8'); rs = np.random.default_rng(3)
    for x in range(64): t = x / 63; A[:16, x, :3] = [255, int(244 - 190 * t), int(190 * (1 - t) ** 2)]; A[:16, x, 3] = 10
    f = np.asarray(Image.fromarray((rs.random((16, 64)) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)), float); A[16:, :, 0] = 255; A[16:, :, 1] = np.clip(f * 1.5 - 70, 20, 235); A[16:, :, 2] = 20; A[16:, :, 3] = np.where(f > 118, 10, 0); img(f'{RP}/textures/{NS}/flecha.png', Image.fromarray(A, 'RGBA'))
    hast = [cub((0, 0, 20, 16), (0, 0, 10), (2, 2, 44)), cub((24, 0, 16, 16), (0, 0, 12), (3.2, 3.2, 38), (0, 0, 45))]
    for k, (z, w) in enumerate(((-13, 9), (-17, 7), (-21, 4.6), (-25, 2.4))): hast += [cub((k * 5, 0, 12, 16), (0, 0, z), (w, w * .34, 4.6)), cub((k * 5, 0, 12, 16), (0, 0, z), (w * .34, w, 4.6))]
    chama = []
    for i in range(6):
        a = i * 60
        for k in range(4): r = 3 + k * 2.6; chama.append(cub((i * 9, 16, 16, 16), (math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, -4 + k * 11), (.1, 7 - k * .6, 15), (0, 0, -a)))
    geo('flecha', [{'name': 'raiz', 'pivot': [0, 0, 0]}, {'name': 'inclina', 'parent': 'raiz', 'pivot': [0, 0, 0]}, {'name': 'haste', 'parent': 'inclina', 'pivot': [0, 0, 0], 'cubes': hast}, {'name': 'chama', 'parent': 'inclina', 'pivot': [0, 0, 0], 'cubes': chama}], 64, 32, (20, 20, 0))
    q = rotulos(); voo = {'raiz': {'rotation': [0, f"{q('giro')}-q.body_y_rotation", 0], 'scale': q('tam')}, 'inclina': {'rotation': [q('queda'), 0, 0]}}
    grava(f'{RP}/animations/voo.animation.json', {'format_version': '1.8.0', 'animations': {f'animation.{NS}.lamina': {'loop': True, 'bones': {**voo, 'rola': {'rotation': [0, 0, f"-{q('rolo')}"], 'scale': ['math.min(1,0.35+q.life_time*6)', 1, 'math.min(1,0.5+q.life_time*4)']}}}, f'animation.{NS}.flecha': {'loop': True, 'bones': {**voo, 'haste': {'rotation': [0, 0, 'q.life_time*520']}, 'chama': {'rotation': [0, 0, 'q.life_time*-760'], 'scale': ['1+math.sin(q.life_time*1900)*0.16', '1+math.cos(q.life_time*2100)*0.16', '1+math.sin(q.life_time*1400)*0.12']}}}}})
MAT = {n: (1024 + (k % 4) * 128, 512 + (k // 4) * 128) for k, n in enumerate(('laca', 'pedra', 'osso', 'brasa', 'preto', 'caveira', 'olho'))}
def m(n, c, t, rot=None, piv=None):
    u, v = MAT[n]; f = {}
    for k, (w, h) in (('north', (t[0], t[1])), ('south', (t[0], t[1])), ('east', (t[2], t[1])), ('west', (t[2], t[1])), ('up', (t[0], t[2])), ('down', (t[0], t[2]))): f[k] = {'uv': [u + 1, v + 1], 'uv_size': [126, 126] if n == 'caveira' else [min(126, max(4, w)), min(126, max(4, h))]}
    o = {'origin': [round(c[k] - t[k] / 2, 2) for k in range(3)], 'size': [round(x, 2) for x in t], 'uv': f}
    if rot: o['rotation'] = [round(x, 2) for x in rot]; o['pivot'] = [round(x, 2) for x in (piv or c)]
    return o
def trono():
    """O trono: escadaria de ossos, costelas em arco, braços de caveira e um crânio de quatro olhos por cima. Frente em -Z."""
    rs = np.random.default_rng(21); B = [{'name': 'raiz', 'pivot': [0, 0, 0]}]; osso = lambda n, c, **k: B.append({'name': n, 'parent': 'raiz', 'pivot': [0, 0, 0], 'cubes': c, **k})
    piso = []   # chão rachado em anéis, com brasa nas frestas
    for r in range(0, 11):
        N = max(1, r * 6)
        for k in range(N): a = k / N * 360 + r * 7; d = r * 62; x, z = math.sin(math.radians(a)) * d, math.cos(math.radians(a)) * d - 176; piso.append(m(('preto', 'pedra', 'preto')[(k + r) % 3], (x, .55 + rs.uniform(0, .5), z), (58, 1, 58), (0, a + rs.uniform(-6, 6), 0)))
    piso.append(m('brasa', (0, .2, -176), (900, .3, 900))); osso('piso', piso)
    esc = []
    for k in range(6): esc.append(m('pedra' if k % 2 else 'preto', (0, 4 + k * 8, k * 7), (190 - k * 20, 8, 150 - k * 16))); esc.append(m('osso', (0, 8 + k * 8, k * 7 - (150 - k * 16) / 2), (186 - k * 20, 2.4, 3)))
    for k in range(34): a = rs.uniform(0, 360); d = rs.uniform(92, 118); t = rs.uniform(9, 14); esc.append(m('caveira', (math.sin(math.radians(a)) * d, t / 2 + rs.uniform(0, 7), math.cos(math.radians(a)) * d * .85), (t, t, t), (rs.uniform(-25, 25), rs.uniform(-60, 60), rs.uniform(-25, 25))))
    osso('escada', esc); y = 48; cad = [m('laca', (0, y + 10, 40), (52, 20, 40)), m('preto', (0, y + 21, 38), (56, 4, 44)), m('laca', (0, y + 62, 62), (48, 84, 9), (-6, 0, 0)), m('osso', (0, y + 60, 56), (8, 78, 6), (-6, 0, 0))]
    for s in (-1, 1):
        cad += [m('osso', (s * 31, y + 34, 34), (9, 6, 46)), m('osso', (s * 31, y + 16, 15), (7, 34, 7)), m('caveira', (s * 31, y + 39, 8), (14, 14, 14)), m('laca', (s * 27, y + 66, 62), (7, 92, 12), (-6, 0, 0))]
        for k in range(5): cad.append(m('osso', (s * 13, y + 36 + k * 13, 55 + k * 1.2), (20, 4, 4.5), (-6, 0, s * (20 - k * 9))))
        for k in range(7):   # costelas gigantes abrindo como asas
            pts = [(s * (18 + math.sin(math.radians(22 + k * 17 + j * 8)) * (40 + j * 21)), y + 30 + math.cos(math.radians(22 + k * 17 + j * 8)) * (40 + j * 21) * .9) for j in range(7)]
            for j in range(6): (x0, y0), (x1, y1) = pts[j], pts[j + 1]; cad.append(m('osso', ((x0 + x1) / 2, (y0 + y1) / 2, 70 + j * 2 - k * 1.5), (9 - j * 1.1, math.hypot(x1 - x0, y1 - y0) + 4, 9 - j * 1.1), (0, 0, math.degrees(math.atan2(x1 - x0, y1 - y0)))))
    osso('cadeira', cad); cr = []; cy = y + 142   # o crânio de quatro olhos
    cr += [m('osso', (0, cy, 64), (58, 46, 46)), m('osso', (0, cy + 24, 66), (48, 10, 40)), m('osso', (0, cy - 20, 44), (40, 14, 16))]
    for s in (-1, 1):
        for yy, zz, w, h in ((6, 40, 16, 12), (-8, 40, 11, 7)): cr += [m('preto', (s * 14, cy + yy, zz), (w, h, 4), (0, 0, s * 9)), m('olho', (s * 14, cy + yy, zz - 1.2), (w * .5, h * .55, 3), (0, 0, s * 9))]
        for k in range(6): cr.append(m('osso', (s * (30 + k * 9 - k * k * .5), cy + 20 + k * 11, 66), (13 - k * 1.9, 15, 13 - k * 1.9), (0, 0, s * (42 - k * 9))))   # chifres
        cr.append(m('osso', (s * 27, cy - 2, 42), (7, 26, 8)))
    cr.append(m('preto', (0, cy - 3, 40), (5, 7, 4)))
    for k in range(7): cr.append(m('osso', ((k - 3) * 5.4, cy - 29, 38), (4, 8, 4)))
    osso('cranio', cr, ); B[-1]['pivot'] = [0, cy, 64]
    mand = [m('osso', (0, cy - 46, 48), (36, 8, 22))] + [m('osso', ((k - 3) * 4.8, cy - 40, 38), (3.4, 6, 3.4)) for k in range(7)]; osso('mandibula', mand); B[-1]['pivot'] = [0, cy - 30, 70]
    for i, s in enumerate((-1, 1)):
        P = []
        for k in range(4): x, z = s * (120 + k * 26), -40 - k * 90; P += [m('pedra', (x, 8, z), (26, 16, 26)), m('preto', (x, 46, z), (10, 62, 10), (0, 45, 0)), m('osso', (x, 46, z), (13, 4, 13)), m('caveira', (x, 82, z), (20, 20, 20), (0, s * 25, 0)), m('brasa', (x, 97, z), (11, 12, 11), (0, 45, 0)), m('brasa', (x, 106, z), (6, 10, 6))]
        osso(f'tochas{i}', P)
    geo('trono', B, 1536, 1024, (120, 60, 8)); q = rotulos(); ez = lambda a, d: f'(1-math.pow(1-math.clamp((q.life_time-{a})/{d},0,1),3))'; desce = lambda h, a, d: [f'(q.life_time<{a + d}&&q.life_time>{a})?math.sin(q.life_time*2600)*0.6:0', f'-{h}*(1-{ez(a, d)})-{h}*v.f', 0]
    grava(f'{RP}/animations/dominio.animation.json', {'format_version': '1.8.0', 'animations': {f'animation.{NS}.trono': {'loop': True, 'bones': {'raiz': {'rotation': [0, f"{q('giro')}-q.body_y_rotation", 0]}, 'piso': {'scale': [f'(0.02+0.98*{ez(0, .9)})*(1-v.f)+0.01', 1, f'(0.02+0.98*{ez(0, .9)})*(1-v.f)+0.01']}, 'escada': {'position': desce(70, .15, 1.1)}, 'cadeira': {'position': desce(260, .5, 1.3)}, 'cranio': {'position': desce(330, 1.0, 1.2), 'rotation': ['math.sin(q.life_time*38)*2.5', 'math.sin(q.life_time*23)*5', 0]}, 'mandibula': {'position': desce(330, 1.0, 1.2), 'rotation': ['math.max(0,math.sin(q.life_time*120))*16', 'math.sin(q.life_time*23)*5', 0]}, 'tochas0': {'position': desce(130, .9, .8)}, 'tochas1': {'position': desce(130, 1.05, .8)}}}, f'animation.{NS}.ceu': fonte('ceu_anim')}})
def ceu():
    g = fonte('ceu'); g['description']['identifier'] = f'geometry.{NS}.ceu'; grava(f'{RP}/models/entity/ceu.geo.json', {'format_version': '1.12.0', 'minecraft:geometry': [g]}, True); c = Image.open(f'{AQUI}/fontes/ceu.png').convert('RGBA'); u, v = MAT['olho']; o = np.zeros((128, 128, 4), 'uint8'); o[:] = (255, 40, 26, 10); o[44:84, 44:84] = (255, 220, 150, 10); c.paste(Image.fromarray(o, 'RGBA'), (u, v)); img(f'{RP}/textures/{NS}/ceu.png', c)
def marca():
    A = np.zeros((512, 512, 4)); marcas.pinta(A, 8, (20, 6, 10)); img(f'{RP}/textures/{NS}/marcas.png', Image.fromarray(A.astype('uint8'), 'RGBA')); cx = marcas.caixas()
    geo('marcas', [{'name': n, 'pivot': p, **({'parent': PAI[n]} if n in PAI else {}), **({'cubes': [cx[n]]} if n in cx else {})} for n, p in PV.items()], 64, 64)
