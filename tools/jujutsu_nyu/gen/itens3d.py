"""Armas, orbes, roupas e a maldição de pescoço (attachables)."""
import math
from base import Modelo, anim, q, salvar, RP
from criaturas import FLOR, ROSA, ROSA2


def anel(m, o, c, raio, n, larg, esp, mat, eixo='y', ini=0, arco=360, chave=None, pula=()):
    """anel facetado: a base de tudo que é redondo no mod"""
    seg = 2 * raio * math.tan(math.radians(arco / n / 2)) * 1.04
    for k in range(n):
        if k in pula: continue
        a = ini + arco * k / n + (arco / n / 2 if arco < 360 else 0); r = math.radians(a)
        if eixo == 'y': m.caixa(o, (c[0] + math.sin(r) * raio, c[1], c[2] + math.cos(r) * raio), (seg, larg, esp), mat, rot=(0, a, 0), chave=chave)
        elif eixo == 'z': m.caixa(o, (c[0] + math.sin(r) * raio, c[1] + math.cos(r) * raio, c[2]), (seg, esp, larg), mat, rot=(0, 0, a), chave=chave)
        else: m.caixa(o, (c[0], c[1] + math.cos(r) * raio, c[2] + math.sin(r) * raio), (larg, esp, seg), mat, rot=(-a, 0, 0), chave=chave)


def esfera(m, o, c, r, mat, chave=None):
    for w, h in ((1.5, 1.5), (1.86, .95), (.95, 1.86)):
        for rot in (0, 45): m.caixa(o, c, (r * w, r * h, r * w), mat, rot=(0, rot, 0), chave=chave)


# ------------------------------------------------------------------ armas: cabo y -12..0, lâmina para cima
def _cabo(m, c1, c2, metal, comp=12, esp=1.7):
    m.osso('arma'); m.osso('cabo', 'arma')
    for r in (0, 45): m.caixa('cabo', (0, -comp / 2, 0), (esp, comp, esp * .86), ('pano', c1, c2), rot=(0, r, 0), chave='cabo')
    for i in range(int(comp / 2)):  # losangos do trançado
        m.caixa('cabo', (0, -1.4 - i * 2, 0), (1.1, 1.1, esp * 1.25), ('liso', c2, c1), rot=(0, 0, 45), chave='lz')
    m.caixa('cabo', (0, -comp - .5, 0), (esp * 1.25, 1.3, esp * 1.15), metal)


def _lamina(m, mat, comp=30, larg=2.1, curva=1.05, n=9, glow=None, ponta=True):
    ant = 'arma'; h = comp / n
    for i in range(n):
        o = f'l{i}'; m.osso(o, ant, (0, 1 + i * h, .3), (curva if i else 0, 0, 0)); w = larg * (1 - .035 * i)
        m.cubo(o, (-.32, 1 + i * h, -w / 2), (.64, h + .18, w), mat, chave=f'lam{i%3}')
        if glow: m.cubo(o, (-.4, 1 + i * h, -w / 2 - .12), (.8, h + .18, .32), glow, chave='fio')
        ant = o
    if ponta:
        y = 1 + comp; o = 'lponta'; m.osso(o, ant, (0, y, .3), (curva, 0, 0))
        for k in range(4): w = larg * .72 * (1 - k * .24); m.cubo(o, (-.3, y + k * .8, larg * .36 - w - k * .02), (.6, .95, w), mat, chave=f'pt{k}')


ARMAS = {}


def armas():
    res = {}
    def fim(m, tam=1.0): res[m.nome] = m.gravar('arma'); ARMAS[m.nome] = tam
    novo = lambda n: Modelo(n, dens=4, larg=128, limites=(3, 5, 1.5))
    # Katana Florada: guarda de cinco pétalas e ramo vivo na lâmina
    m = novo('katana_florada'); _cabo(m, 'fff0f6', 'd45a8c', ('metal', 'ffd9a0', '9c5f2c')); m.osso('guarda', 'arma')
    for k in range(5): a = math.radians(k * 72); m.caixa('guarda', (math.sin(a) * 1.9, .4, math.cos(a) * 1.9), (2.5, .8, 2.8), ('liso', 'ffb3d1', 'd94f8a'), rot=(0, k * 72, 0), chave='pet')
    m.caixa('guarda', (0, .5, 0), (1.8, 1.1, 1.8), ('metal', 'ffe2a8', 'b9772f')); _lamina(m, ('lamina', 'ffffff', 'f08fb8'), glow=('brilho', 'ffc4de', 'ff5fa2'))
    for i in (0, 2, 4): m.caixa(f'l{i}', (.6, 3 + i * 3.4, .6), (.5, 3.8, .5), ('madeira', '6b4a3f', '2b1a18'), rot=(14, 0, 0)); m.caixa(f'l{i}', (.95, 4.4 + i * 3.4, .7), (2.6, 2.6, .01), FLOR, rot=(0, 90, 0), faces=('north', 'south'), chave='fl')
    m.osso('fita', 'arma', (0, -12.6, 0)); m.caixa('fita', (0, -16, 0), (1.3, 6.4, .2), ('pano', 'ff9cc2', 'b63a6d')); m.osso('fita2', 'fita', (0, -19, 0)); m.caixa('fita2', (0, -21.6, 0), (1, 5.4, .2), ('pano', 'ffd0e2', 'd45a8c')); fim(m)
    # Katana Eclipse: disco negro com coroa solar
    m = novo('katana_eclipse'); _cabo(m, '1c1626', 'e8a33d', ('metal', 'ffd27a', '7d4a12')); m.osso('guarda', 'arma'); anel(m, 'guarda', (0, .4, 0), 2.7, 10, .7, 1, ('metal', 'ffce6b', '8a4c10'), chave='g'); m.caixa('guarda', (0, .4, 0), (3.8, .6, 3.8), ('liso', '110d18', '000000')); m.osso('coroa', 'guarda', (0, .4, 0))
    for k in range(8): a = math.radians(k * 45 + 22); m.caixa('coroa', (math.sin(a) * 4, .4, math.cos(a) * 4), (.7, .5, 1.7), ('brilho', 'fff0a8', 'ff8a1f'), rot=(0, k * 45 + 22, 0), chave='r')
    _lamina(m, ('lamina', '3b3350', '0c0912'), glow=('brilho', 'ffe08a', 'ff7a1a')); fim(m)
    # Katana Maré
    m = novo('katana_mare'); _cabo(m, '12304a', '6fe3ff', ('metal', 'cfeef5', '3d6d80')); m.osso('guarda', 'arma')
    for k in range(6): a = math.radians(k * 60); m.caixa('guarda', (math.sin(a) * 2, .5 + (k % 2) * .5, math.cos(a) * 2), (2.4, .7, 2.2), ('metal', '9be8f2', '1f5f7a'), rot=(18, k * 60, 0), chave='onda')
    _lamina(m, ('lamina', 'e6ffff', '2f9fc4'), curva=1.5, glow=('brilho', 'c9fbff', '25c8f0'))
    for i in (1, 3, 5): esfera(m, f'l{i}', (0, 3 + i * 3.3, 1.5), .45, ('brilho', 'eaffff', '63e2ff'), 'bolha')
    fim(m)
    # Katana Brasa
    m = novo('katana_brasa'); _cabo(m, '3a1410', 'ff7a2a', ('metal', '7a6a66', '241a18')); m.osso('guarda', 'arma'); m.caixa('guarda', (0, .4, 0), (5, .9, 3), ('metal', '5a4a46', '1c1211')); m.caixa('guarda', (0, .4, 0), (3, .9, 5), ('metal', '5a4a46', '1c1211'))
    for i in range(9):
        pass
    _lamina(m, ('pedra', '4a3230', '120807', {'runas': 'ff8a2a'}), larg=2.7, curva=.6, glow=('brilho', 'fff0a0', 'ff4a12'))
    for i in range(1, 8, 2): m.caixa(f'l{i}', (0, 2.4 + i * 3.4, 1.7), (.5, 2, 1.3), ('brilho', 'ffc04a', 'ff3a0a'), rot=(-32, 0, 0), chave='lb')
    fim(m)
    # Katana Geada
    m = novo('katana_geada'); _cabo(m, 'dff3ff', '5f8fd0', ('metal', 'ffffff', '7ea2c9')); m.osso('guarda', 'arma')
    for k in range(6): a = math.radians(k * 60); m.caixa('guarda', (math.sin(a) * 2.2, .4, math.cos(a) * 2.2), (.8, .8, 3.6), ('liso', 'f3fbff', '8fc4f0'), rot=(0, k * 60, 0), chave='fl'); m.caixa('guarda', (math.sin(a) * 3.2, .4, math.cos(a) * 3.2), (2.2, .6, .7), ('liso', 'f3fbff', '8fc4f0'), rot=(0, k * 60, 0), chave='fl2')
    _lamina(m, ('lamina', 'ffffff', 'a6d4f7'), curva=.5, glow=('brilho', 'f0fcff', '8fd8ff'))
    for i in range(0, 8): m.caixa(f'l{i}', ((-1) ** i * .4, 3 + i * 3.35, .9), (.7, 2.6, .8), ('liso', 'f5fcff', '9accf2'), rot=(-24, 0, (-1) ** i * -26), chave='cr')
    fim(m)
    # Katana Trovoada: lâmina em zigue-zague
    m = novo('katana_trovoada'); _cabo(m, '2a2350', 'ffe45c', ('metal', 'ffe98a', '8f6b14')); m.osso('guarda', 'arma'); anel(m, 'guarda', (0, .4, 0), 2.2, 8, .8, 1.2, ('metal', '8f86d8', '2a2350'), chave='g')
    for i in range(8): m.caixa('arma', (0, 3.4 + i * 3.7, (.75 if i % 2 else -.75)), (.7, 4.6, 1.9), ('lamina', 'fffbe0', '7f73e0'), rot=(16 if i % 2 else -16, 0, 0), chave='zz'); m.caixa('arma', (0, 3.4 + i * 3.7, (.75 if i % 2 else -.75) - .9), (.85, 4.5, .35), ('brilho', 'ffffc0', 'ffd820'), rot=(16 if i % 2 else -16, 0, 0), chave='zg')
    m.caixa('arma', (0, 33.2, 0), (.5, 3, 1), ('brilho', 'ffffc0', 'ffd820')); fim(m)
    # Odachi Ossada
    m = novo('odachi_ossada'); _cabo(m, '4a2b20', 'cdb58c', ('osso', 'efe4c9', '8f7a55'), comp=16, esp=2); m.osso('guarda', 'arma'); m.caixa('guarda', (0, .8, 0), (3, 3, 3.4), ('osso', 'f4ead2', '8f7a55'))
    for s in (-1, 1):
        for i in range(3): m.caixa('guarda', (0, .6 + i * 1.1, s * (2.4 + i * 1.3)), (1.6 - i * .35, 1.5, 2), ('osso', 'f4ead2', '8f7a55'), rot=(-s * 34, 0, 0), chave='ch')
    m.osso('l', 'arma')
    for i in range(10):
        m.caixa('l', (0, 4 + i * 4, .4), (1.7, 3.4, 2.6 - i * .1), ('osso', 'fbf3df', 'a18a62'), chave=f'v{i%2}'); m.caixa('l', (0, 4.2 + i * 4, -1.6), (.6, 4.2, 2.6), ('lamina', 'fffdf2', 'c9b68c'), rot=(8, 0, 0), chave='dn'); m.caixa('l', (0, 5.4 + i * 4, 2.3), (.7, 2.2, 1.6), ('osso', 'f4ead2', '8f7a55'), rot=(-36, 0, 0), chave='es')
    for i in (1, 4, 7): m.caixa('l', (0, 4 + i * 4, .4), (1.9, .8, 1), ('brilho', 'ff8f6a', 'c8241a'), chave='nu')
    m.caixa('l', (0, 45, -.4), (.9, 4, 1.8), ('osso', 'fbf3df', 'a18a62'), rot=(12, 0, 0)); fim(m, 1.0)
    # Foice da Lua Partida
    m = novo('foice_lua'); m.osso('arma'); m.osso('cabo', 'arma')
    for i in range(9): m.caixa('cabo', (0, -14 + i * 4.6, math.sin(i * .5) * .5), (1.3, 5, 1.3), ('madeira', '3a3560', '15122a'), chave=f'c{i%2}')
    m.osso('lua', 'arma', (0, 26, 0))
    for k in range(9):
        a = -20 + k * 19; r = math.radians(a); w = 3.8 * math.sin(math.pi * (k + 1.2) / 10.4) + .5; m.caixa('lua', (0, 20 + math.cos(r) * 9, -math.sin(r) * 9 + 1), (.8, w, 3.6), ('metal', 'fdfbff', '8f8ad0'), rot=(-a, 0, 0), chave=f'lu{k}'); m.caixa('lua', (0, 20 + math.cos(r) * (9 - w / 2), -math.sin(r) * (9 - w / 2) + 1), (.95, .35, 3.4), ('brilho', 'fffbe0', 'b8a8ff'), rot=(-a, 0, 0), chave='lf')
    m.osso('estrela', 'arma', (0, 20, -2)); 
    for r in (0, 45): m.caixa('estrela', (0, 20, -2), (1, 2.6, 2.6), ('brilho', 'fff6b8', 'ffc83d'), rot=(r, 0, 0), chave='st')
    fim(m)
    # Lança do Sino
    m = novo('lanca_sino'); m.osso('arma'); m.osso('cabo', 'arma'); m.caixa('cabo', (0, 2, 0), (1.3, 38, 1.3), ('madeira', '274a4a', '0e1f20')); m.caixa('cabo', (0, 2, 0), (1.3, 38, 1.3), ('madeira', '274a4a', '0e1f20'), rot=(0, 45, 0))
    for y in (-16, -6, 6, 16): anel(m, 'cabo', (0, y, 0), 1, 8, 1, .5, ('metal', 'ffd27a', '7d4a12'), chave='an')
    m.osso('sino', 'arma', (0, 23, 0))
    for r, y, h in ((1.4, 24.4, 1.4), (2, 23, 1.6), (2.4, 21.4, 1.8), (3, 20.2, .8)):
        for ro in (0, 45): m.caixa('sino', (0, y, 0), (r * 1.5, h, r * 1.5), ('metal', 'f0b95a', '7a4a18'), rot=(0, ro, 0), chave=f's{y}')
    m.caixa('sino', (0, 19.2, 0), (1, 1.6, 1), ('brilho', 'c9fff4', '2fd3b8'))
    for i in range(5): m.caixa('arma', (0, 27 + i * 2.2, 0), (.8, 2.6, 3.4 - i * .7), ('lamina', 'f3fffc', '6fb8ad'), chave=f'p{i}')
    fim(m)
    # Adaga Fura-Véu
    m = novo('adaga_furaveu'); _cabo(m, '1b1f2e', '8f9bbd', ('metal', 'dfe6ff', '4c5678'), comp=8, esp=1.5); m.osso('guarda', 'arma'); m.caixa('guarda', (0, .5, 0), (1.2, 1, 5.4), ('metal', 'dfe6ff', '4c5678')); m.caixa('guarda', (0, .5, 0), (1.6, 1.6, 1.6), ('brilho', 'e8f0ff', '7f6bff'), rot=(45, 0, 0))
    for s in (-1, 1): m.caixa('arma', (0, 7, s * .95), (.5, 12, .7), ('lamina', 'ffffff', '8fa0d8'), rot=(-s * 1.5, 0, 0), chave='du')
    for i in range(4): m.caixa('arma', (0, 3 + i * 2.7, 0), (.4, 1.6, .7), ('brilho', 'f4f0ff', '8a6bff'), rot=(45, 0, 0), chave='vz')
    m.caixa('arma', (0, 14, 0), (.45, 2.6, 1.5), ('lamina', 'ffffff', '8fa0d8')); m.caixa('arma', (0, 15.8, 0), (.4, 1.8, .7), ('lamina', 'ffffff', '8fa0d8')); fim(m)
    # animações de empunhadura (mesma referência usada na katana que já roda no celular do dono do mod)
    osc = 'math.sin(query.life_time*110)'
    anim('armas', 'arma.primeira', {'arma': {'position': [0, 14.5, 2.4], 'rotation': [15, 0, -25], 'scale': .72}, 'coroa': {'rotation': [0, 'query.life_time*90', 0]}, 'fita': {'rotation': [f'{osc}*14', 0, f'{osc}*8']}, 'fita2': {'rotation': [f'{osc}*18', 0, 0]}, 'estrela': {'rotation': ['query.life_time*80', 0, 0]}, 'sino': {'rotation': [f'{osc}*7', 0, 0]}})
    anim('armas', 'arma.terceira', {'arma': {'position': [0, 19, -4], 'rotation': [-20, -10, 0], 'scale': .74}, 'coroa': {'rotation': [0, 'query.life_time*90', 0]}, 'fita': {'rotation': [f'{osc}*14+query.modified_move_speed*24', 0, f'{osc}*8']}, 'fita2': {'rotation': [f'{osc}*18', 0, 0]}, 'estrela': {'rotation': ['query.life_time*80', 0, 0]}, 'sino': {'rotation': [f'{osc}*7', 0, 0]}})
    return res


CLAS = {  # cores dos orbes por clã
    'demo': ('1a0b14', 'ff5f9f', 'ffb7d5'), 'astral': ('131a48', '8fb8ff', 'fff3b8'), 'tear': ('4a0b14', 'ff3d4d', 'ffd98a'), 'mascara': ('3a1f4f', 'd98aff', 'fff1da'),
    'carrilhao': ('5c3514', '6ff5e0', 'ffd27a'), 'tinta': ('101418', 'e9eef5', '6f8fff'), 'forja': ('4a1608', 'ff8a2a', 'fff0a0'), 'errante': ('22303a', 'a6f0c8', 'f4fff0'), 'lanterna': ('6b1f1a', 'ffb03d', 'fff1cf'), 'livre': ('3c4048', 'c9d4e2', 'ffffff')}


def orbes():
    for nome, (a, b, c) in CLAS.items():
        m = Modelo(f'orbe_{nome}', dens=3, larg=64, limites=(2, 2, 1)); m.osso('arma'); m.osso('orbe', 'arma', (0, 0, 0)); esfera(m, 'orbe', (0, 0, 0), 2.7, ('liso', a, '000000', {'runas': b}), 'n')
        m.osso('aro1', 'orbe', (0, 0, 0), (20, 0, 14)); anel(m, 'aro1', (0, 0, 0), 4.1, 12, .5, .5, ('brilho', c, b), chave='a1', pula=(3, 9)); m.osso('aro2', 'orbe', (0, 0, 0), (70, 30, 0)); anel(m, 'aro2', (0, 0, 0), 4.9, 12, .35, .35, ('brilho', b, b), chave='a2', pula=(0, 4, 8))
        for k in range(3): a_ = math.radians(k * 120); m.caixa('aro1', (math.sin(a_) * 4.1, 0, math.cos(a_) * 4.1), (1, 1, 1), ('brilho', 'ffffff', c), rot=(45, 0, 45), chave='pt')
        m.gravar('arma')
    g = {'aro1': {'rotation': [0, 'query.life_time*110', 0]}, 'aro2': {'rotation': [0, '-query.life_time*150', 0]}}
    anim('armas', 'orbe.primeira', {'arma': {'position': [2, 20, 0], 'rotation': [0, 0, 0], 'scale': .8}, 'orbe': {'position': [0, 'math.sin(query.life_time*120)*0.6', 0], 'rotation': [0, 'query.life_time*30', 0]}, **g})
    anim('armas', 'orbe.terceira', {'arma': {'position': [-1, 13, -3.4], 'scale': .85}, 'orbe': {'position': [0, 'math.sin(query.life_time*120)*0.6', 0], 'rotation': [0, 'query.life_time*30', 0]}, **g})


# ------------------------------------------------------------------ vestíveis
PIV = {'body': (0, 24, 0), 'head': (0, 24, 0), 'rightArm': (-5, 22, 0), 'leftArm': (5, 22, 0), 'rightLeg': (-1.9, 12, 0), 'leftLeg': (1.9, 12, 0)}


def _hum(nome, **k):
    m = Modelo(nome, **k); m.osso('root'); m.osso('waist', 'root', (0, 12, 0)); m.osso('body', 'waist', PIV['body']); m.osso('head', 'body', PIV['head'])
    for b in ('rightArm', 'leftArm'): m.osso(b, 'body', PIV[b])
    for b in ('rightLeg', 'leftLeg'): m.osso(b, 'root', PIV[b])
    return m


def migu():
    """Nyu, a maldição-serpente de casca que mora no pescoço do Migu, + aura por fases"""
    m = _hum('migu', dens=3, larg=512, limites=(5, 5, 1.5)); ca = ('madeira', '6a4238', '2a1518', {'petalas': .015, 'pc': 'ff9cc2'}); ba = ('pelo', 'f6c9da', 'a85c7c'); gl = ('brilho', 'ffd3e6', 'ff3f86')
    m.osso('nyu', 'body', (0, 24.6, 0)); n = 16
    for k in range(n):  # uma volta e meia no pescoço
        a = 200 - k * 34; r = math.radians(a); R = 5.3 + .25 * math.sin(k); y = 23.6 + k * .16; t = 2.5 - abs(k - 8) * .08; x, z = math.sin(r) * R, math.cos(r) * (R - 1)
        m.caixa('nyu', (x, y, z), (3.5, t, t), ca, rot=(0, a, 6), chave=f'n{k%3}'); m.caixa('nyu', (x, y - t * .3, z), (3.4, t * .6, t * 1.05), ba, rot=(0, a, 6), chave='nb')
        if k % 3 == 1: m.caixa('nyu', (x * 1.05, y + t * .7, z * 1.05), (.7, 1.3, .7), gl, rot=(20, a, 20), chave='nbr')
    m.osso('nyuCab', 'nyu', (4.6, 26.4, -3.4), (0, -14, 0)); m.caixa('nyuCab', (4.6, 27.2, -5), (3.8, 3.2, 4.4), ca); m.caixa('nyuCab', (4.6, 26.9, -5.2), (4.3, 2, 3.4), ca); m.caixa('nyuCab', (4.6, 26.6, -8), (2.4, 1.6, 2.2), ca)
    m.osso('nyuFlor', 'nyuCab', (4.6, 27.8, -7)); 
    for k in range(5): a = math.radians(k * 72); m.caixa('nyuFlor', (4.6 + math.sin(a) * 1.15, 28 + math.cos(a) * 1.15, -7.4), (1.2, 1.5, .3), ('liso', 'ffc9de', 'e0609a'), rot=(0, 0, k * 72), chave='pf')
    m.caixa('nyuFlor', (4.6, 28, -7.65), (1.1, 1.1, .4), ('brilho', 'fff6c4', 'ff3f86'), rot=(0, 0, 45)); m.osso('nyuBoca', 'nyuCab', (4.6, 25.9, -5)); m.caixa('nyuBoca', (4.6, 25.5, -6.6), (2.1, .7, 4.2), ba)
    for s in (-1, 1): m.caixa('nyuCab', (4.6 + s * 1.5, 29.6, -4), (.6, 2.4, .6), ('osso', 'fff1dc', '8f5a4a'), rot=(-28, 0, -s * 24), chave='nc')
    m.osso('nyuRabo', 'nyu', (-4.4, 24, 3), (24, 0, -12))
    for i in range(3): m.osso(f'nyuR{i}', 'nyuRabo' if i == 0 else f'nyuR{i-1}', (-4.4, 24 - i * 4, 3.4)); m.caixa(f'nyuR{i}', (-4.4, 22 - i * 4, 3.4), (1.9 - i * .45, 4.4, 1.9 - i * .45), ca, chave=f'nr{i}')
    m.caixa('nyuR2', (-4.4, 11.4, 3.4), (3.4, 3.4, .01), FLOR, faces=('north', 'south'), chave='nf')
    base = set(m.ossos)
    # aura: véus de chama + cauda(s)
    ch = ('chama', 'ff1f3d', 'ff9ad0', {'a': 150}); ch2 = ('chama', 'e01038', 'ffc0a0', {'a': 205}); grupos = {1: set(), 2: set(), 3: set(), 4: set()}
    m.osso('auraV', 'body', (0, 12, 0))
    for k in range(8): a = k * 45; r = math.radians(a); o = f'auraV{k}'; m.osso(o, 'auraV', (0, 2, 0)); m.caixa(o, (math.sin(r) * 7.4, 15, math.cos(r) * 6), (7.5, 30, .01), ch, rot=(0, a, 0), faces=('north', 'south'), chave='av', dens=2); grupos[1].add(o)
    grupos[1].add('auraV')
    for k in range(10):
        f = 0 if k == 0 else ((k + 1) // 2) * (1 if k % 2 else -1) / 5; g = 2 if k == 0 else 3 if k < 4 else 4; ant = 'body'; x, y, z = f * 2, 13, 2
        for i in range(6):
            o = f'cd{k}_{i}'; L = 6.2; m.osso(o, ant, (x, y, z), ((22 + (1 - abs(f)) * 26, f * 74, 0) if i == 0 else ((10 if i < 4 else -20), f * 6, 0))); t = (4.4, 7, 9.4, 10.4, 9.4, 7.4)[i]
            # chama orientada: v=0 na ponta => usamos planos ao longo de z
            m.cubo(o, (x - t / 2, y, z), (t, .01, L + 1), ('img', 'ff1f3d', None, {'f': _tufo(i)}), faces=('up', 'down'), chave=f'cu{i}', dens=2.4); m.cubo(o, (x, y - t / 2, z), (.01, t, L + 1), ('img', 'ff1f3d', None, {'f': _tufo(i, True)}), faces=('east', 'west'), chave=f'cl{i}', dens=2.4)
            m.cubo(o, (x - (.13, .12, .1, .08, .05, .025)[i] * t, y - (.13, .12, .1, .08, .05, .025)[i] * t, z), ((.26, .24, .2, .16, .1, .05)[i] * t,) * 2 + (L + .4,), ('chama_n', 'ff5a6a') if False else ('img', 'ff1f3d', None, {'f': _nucleo}), chave=f'cn{i}', dens=1.5); grupos[g].add(o); z += L; ant = o
    m.osso('auraCab', 'head', (0, 24, 0)); grupos[3].add('auraCab')
    for s in (-1, 1): m.caixa('auraCab', (s * 3, 36, 0), (4, 7, .01), ch2, rot=(0, 0, -s * 14), faces=('north', 'south'), chave='or'); m.caixa('auraCab', (s * 3, 36, 0), (.01, 7, 4), ch2, rot=(0, 0, -s * 14), faces=('east', 'west'), chave='or2')
    for b, s in (('rightArm', -1), ('leftArm', 1)):
        o = 'garra' + b; m.osso(o, b, (s * 6, 12, 0)); grupos[4].add(o)
        for k in (-1, 0, 1): m.caixa(o, (s * 6 + k * 1.5, 9.4, -1), (1.8, 5.4, .01), ch2, rot=(18, 0, 180 + k * 10), faces=('north', 'south'), chave='ga')
    total = m.gravar('vestivel'); todos = list(m.ossos.values()); img_h = None
    import json
    g0 = json.load(open(f'{RP}/models/vestivel/migu.geo.json'))['minecraft:geometry'][0]; gs = []
    for fase in range(5):
        ok = set(base)
        for j in range(1, fase + 1): ok |= grupos[j]
        gs.append({'description': {**g0['description'], 'identifier': f'geometry.nyu.migu_{fase}'}, 'bones': [b for b in g0['bones'] if b['name'] in ok]})
    salvar(f'{RP}/models/vestivel/migu.geo.json', {'format_version': '1.16.0', 'minecraft:geometry': gs})
    an = {'nyu': {'position': [0, 'math.sin(query.life_time*70)*0.14', 0]}, 'nyuCab': {'rotation': ['math.sin(query.life_time*70)*6', 'math.sin(query.life_time*38)*16', 'math.sin(query.life_time*51)*6']}, 'nyuBoca': {'rotation': ['math.max(0,math.sin(query.life_time*46)-0.75)*110', 0, 0]}, 'nyuFlor': {'scale': ['1+math.sin(query.life_time*100)*0.09'] * 3}, 'auraV': {'rotation': [0, 'query.life_time*40', 0]}}
    for i in range(3): an[f'nyuR{i}'] = {'rotation': [f'math.sin(query.life_time*90-{i*50})*9+query.modified_move_speed*16', 0, f'math.cos(query.life_time*70-{i*50})*8']}
    for k in range(8): an[f'auraV{k}'] = {'scale': [1, f'0.9+math.sin(query.life_time*330+{k*97})*0.16', 1]}
    for k in range(10):
        for i in range(6): an[f'cd{k}_{i}'] = {'rotation': [f'math.sin(query.life_time*170+{k*53-i*46})*{4+i*2.2:.1f}+query.modified_move_speed*{5 if i==0 else 0}', f'math.cos(query.life_time*130+{k*71-i*44})*{4+i*2.4:.1f}', 0], 'scale': [f'1+math.sin(query.life_time*400+{k*31-i*60})*0.05', f'1+math.cos(query.life_time*380+{k*31-i*60})*0.05', 1]}
    anim('vestiveis', 'migu.vida', an); return total


def _tufo(i, lado=False):
    """labareda horizontal com bordas esfiapadas"""
    import numpy as np
    from base import fractal, cor
    def f(w, h, rng):
        W, H = (h, w) if lado else (w, h)
        Y, X = np.mgrid[0:H, 0:W]; u = np.abs((X + .5) / W - .5) * 2; v = (Y + .5) / H; n = np.repeat(np.repeat(fractal(1, W, 3, rng), H, 0) * .55 + fractal(H, W, max(3, W / 3), rng) * .45, 1, 0); lim = .5 + 1.1 * (n - .42)
        if i == 5: lim = lim * (1 - v) ** .6
        f_ = np.clip((lim - u) * 4, 0, 1); g = np.clip(1 - u * 1.4, 0, 1)[..., None]; rgb = cor('ff1838') * (1 - g) + cor('ffb0c8') * g; im = np.dstack([rgb, f_ * (70 + 120 * (1 - u)) ]); return im.transpose(1, 0, 2) if lado else im
    return f


def _nucleo(w, h, rng):
    import numpy as np
    n = rng.random((h, w)); im = np.zeros((h, w, 4)); im[..., 0] = 255; im[..., 1] = 110 + 90 * n; im[..., 2] = 150 + 60 * n; im[..., 3] = 120; return im


ROUPAS = {}


def _tira(m, pre, pai, piv, larg, comps, esp, mats, rot=(4, 0, 0)):
    x, y, z = piv; ant = pai
    for i, c in enumerate(comps):
        o = f'{pre}{i}'; m.osso(o, ant, (x, y, z), rot if i == 0 else None); m.cubo(o, (x - larg / 2 - i * .25, y - c - .2, z - esp / 2), (larg + i * .5, c + .2, esp), mats[min(i, len(mats) - 1)]); y -= c; ant = o


def roupas():
    out = {}
    def an_roupa(nome, tiras):
        a = {}
        for pre, n, fase, lado in tiras:
            for i in range(n): a[f'{pre}{i}'] = {'rotation': [f'math.sin(query.life_time*{88+fase%7*4}+{fase-i*48})*{2.2+i*1.7:.1f}+math.clamp(query.modified_move_speed,0,1.4)*{(24 if i==0 else 7)*lado}', f'math.sin(query.life_time*55+{fase})*{1.2+i}', f'math.cos(query.life_time*63+{fase-i*40})*{1.4+i*1.1:.1f}']}
        anim('vestiveis', f'roupa.{nome}', a)
    # ---- Uniforme Lua Nova
    a = ('pano', '232a4d', '0d1024'); d = ('pano', '2f3a6b', '141a36', {'faixa': 'dfe6ff', 'fh': .07}); pr = ('metal', 'ffffff', '8a93b8'); cp = ('pano', 'eef1ff', '9aa3cf', {'faixa': '5f6fd0', 'fh': .1})
    m = _hum('lua_peito', dens=4, larg=256, limites=(3, 3, 1.4)); m.cubo('body', (-4, 12, -2), (8, 12, 4), a, infl=.45); m.caixa('body', (0, 24.6, .2), (6.4, 2.6, 5.6), a); m.caixa('body', (0, 25.7, .2), (6.6, .5, 5.8), pr); m.caixa('body', (0, 12.6, 0), (9.2, 1.2, 5.2), ('pano', 'dfe6ff', '7f88b5'))
    anel(m, 'body', (-1.6, 19.6, -2.75), 1.3, 8, .3, .5, pr, eixo='z', chave='lu', pula=(1, 2)); 
    for y in (22, 17, 14.6): m.caixa('body', (1.4, y, -2.7), (.9, .9, .4), pr, rot=(0, 0, 45), chave='bt')
    for s in (-1, 1): m.osso(f'cap{s}', 'body', (s * 4, 24.4, 0), (0, 0, s * 10)); m.caixa(f'cap{s}', (s * 6, 22.6, 0), (5.6, 4.6, 6.2), cp)
    _tira(m, 'capT', 'body', (0, 24.4, 2.9), 9.4, (5, 4), .5, [cp]); 
    for s in (-1, 1): _tira(m, f'ab{"E" if s>0 else "D"}', 'body', (s * 2.4, 12.4, 2.5), 4.6, (5, 4.5), .5, [d]); _tira(m, f'fr{"E" if s>0 else "D"}', 'body', (s * 3.1, 12.4, -2.4), 2.6, (4.4, 3.6), .5, [d], (-3, 0, 0))
    for b, s in (('rightArm', -1), ('leftArm', 1)): m.cubo(b, (-8 if s < 0 else 4, 12, -2), (4, 12, 4), a, infl=.4); m.caixa(b, (s * 6, 13.6, 0), (5.2, 1.4, 5.2), pr)
    out['lua_peito'] = m.gravar('vestivel'); an_roupa('lua_peito', [('capT', 2, 0, 1), ('abE', 2, 30, 1), ('abD', 2, 70, 1), ('frE', 2, 10, -.5), ('frD', 2, 50, -.5)])
    # ---- Kimono da Sakura
    k = ('pano', 'fff5f8', 'e6b4c6', {'petalas': .035, 'pc': 'f28db3'}); kb = ('pano', 'ffeaf2', 'd98aaa', {'petalas': .05, 'pc': 'e0568c', 'faixa': 'c23a72', 'fh': .14}); ob = ('pano', 'c23a72', '641535', {'topo': 'ffd98a', 'th': .12, 'faixa': 'ffd98a', 'fh': .12}); go = ('pano', '7a1f45', '3a0a20')
    m = _hum('sakura_peito', dens=4, larg=256, limites=(3.5, 3, 1.4)); m.cubo('body', (-4, 12, -2), (8, 12, 4), k, infl=.5)
    for s in (-1, 1): m.caixa('body', (s * 1.8, 21, -2.65), (1.5, 8, .5), go, rot=(0, 0, s * 25)); m.caixa('body', (s * 3.2, 24.3, .4), (1.4, 1.6, 5.4), go, rot=(0, 0, s * 20))
    m.caixa('body', (0, 15.4, 0), (9.6, 4.6, 5.6), ob); m.caixa('body', (0, 15.4, -2.9), (9.8, .7, .4), ('metal', 'ffe2a0', 'b9772f')); m.osso('laco', 'body', (0, 16, 3.2))
    for s in (-1, 1): m.caixa('laco', (s * 3.6, 17.4, 4), (6.4, 4.4, 1.6), ob, rot=(0, -s * 14, s * 16)); m.caixa('laco', (s * 2.6, 12.4, 3.9), (2.8, 8, .7), ob, rot=(0, 0, s * 13))
    m.caixa('laco', (0, 16.4, 4.4), (2.4, 2.6, 1.8), ('metal', 'ffe2a0', 'b9772f')); _tira(m, 'cau', 'body', (0, 12.6, 2.6), 10, (4.6, 4, 3.6), .5, [k, k, kb], (7, 0, 0))
    for s, L in ((1, 'E'), (-1, 'D')): _tira(m, 'pn' + L, 'body', (s * 2.7, 12.6, -2.6), 4.8, (4.6, 4), .5, [k, kb], (-3, 0, 0))
    for b, s in (('rightArm', -1), ('leftArm', 1)):
        m.cubo(b, (-8 if s < 0 else 4, 15, -2), (4, 9, 4), k, infl=.5); o = 'mg' + ('E' if s > 0 else 'D'); m.osso(o, b, (s * 6, 17, 0)); m.caixa(o, (s * 6, 14.4, .8), (5.4, 5.4, 8), kb); m.osso(o + '0', o, (s * 6, 12, 3)); m.caixa(o + '0', (s * 6, 9.6, 3.4), (5, 5.4, 3.4), kb)
    out['sakura_peito'] = m.gravar('vestivel'); an_roupa('sakura_peito', [('cau', 3, 0, 1), ('pnE', 2, 40, -.6), ('pnD', 2, 90, -.6), ('mgE', 1, 20, .5), ('mgD', 1, 120, .5)])
    # ---- Manto do Andarilho
    v = ('pano', '5f7d5a', '26392a', {'faixa': 'e8c779', 'fh': .1}); lin = ('pano', 'e9dfc6', '94835c'); co = ('madeira', '7c4f2e', '3a2212'); ca = ('pano', 'e2563f', '7c1f1a')
    m = _hum('andarilho_peito', dens=4, larg=256, limites=(3, 3, 1.4)); m.cubo('body', (-4, 12, -2), (8, 12, 4), lin, infl=.3); m.caixa('body', (0, 18, -2.5), (1.4, 13, .5), co, rot=(0, 0, 40)); m.caixa('body', (0, 12.9, 0), (9, 1.6, 5), co); m.caixa('body', (0, 12.9, -2.7), (1.8, 1.8, .4), ('metal', 'ffd98a', '8a5a1c'))
    for y, w, z in ((25, 7.6, 6.2), (24, 9, 7)): m.caixa('body', (0, y, 0), (w, 1.7, z), ca); m.caixa('body', (0, y, 0), (w * .8, 1.6, z * 1.16), ca, rot=(0, 45, 0))
    m.osso('pon', 'body', (0, 23.6, 0)); m.caixa('pon', (0, 21, -3), (11.4, 6.4, .6), v, rot=(-7, 0, 0)); m.caixa('pon', (4.8, 21, 0), (4.2, 6.6, 6), v, rot=(0, 0, 12)); _tira(m, 'mant', 'body', (0, 24, 3), 10.4, (6, 6, 5), .6, [('pano', '5f7d5a', '26392a'), ('pano', '56734f', '26392a'), v], (6, 0, 0)); _tira(m, 'cach', 'body', (-2.6, 25, 3.4), 2.4, (5, 5, 4), .4, [ca], (30, 14, 0)); _tira(m, 'cacz', 'body', (-1, 25, 3.6), 1.8, (4, 4.6), .4, [ca], (40, -8, 0))
    for b, s in (('rightArm', -1), ('leftArm', 1)):
        m.cubo(b, (-8 if s < 0 else 4, 12, -2), (4, 12, 4), lin, infl=.28)
        for y in (13.4, 15.2, 17): m.caixa(b, (s * 6, y, 0), (4.9, .8, 4.9), co, chave='tr')
    out['andarilho_peito'] = m.gravar('vestivel'); an_roupa('andarilho_peito', [('mant', 3, 0, 1), ('cach', 3, 60, 1.6), ('cacz', 2, 130, 1.8)])
    # ---- Haori Rubro
    h = ('pano', 'b01f2e', '4a0710', {'petalas': .012, 'pc': 'ffcf6b', 'faixa': 'ffcf6b', 'fh': .08}); hh = ('pano', 'b01f2e', '4a0710'); pt = ('pano', '1d191f', '070608'); ou = ('metal', 'ffdf8f', '94611f')
    m = _hum('rubro_peito', dens=4, larg=256, limites=(3, 3, 1.4)); m.cubo('body', (-4, 12, -2), (8, 12, 4), pt, infl=.28); m.caixa('body', (0, 13.4, 0), (9.2, 2.2, 5.2), ('pano', 'ffcf6b', '94611f'))
    for s in (-1, 1): m.caixa('body', (s * 3.3, 18, -2.8), (2.8, 13, .6), hh, rot=(0, 0, s * 3)); m.caixa('body', (s * 1.9, 18.4, -3), (.7, 12, .5), ou, rot=(0, 0, s * 5)); m.caixa('body', (s * 4.6, 18, 0), (.7, 12.6, 5.6), hh)
    m.caixa('body', (0, 18, 2.8), (9.8, 12.8, .7), hh); anel(m, 'body', (0, 19, 3.3), 2.7, 12, .3, .6, ou, eixo='z', chave='br'); m.caixa('body', (0, 19, 3.35), (2.2, 2.2, .3), ('brilho', 'fff0b0', 'ff7a2a'), rot=(0, 0, 45)); m.caixa('body', (0, 25, .8), (7.4, 2.4, 6), hh, rot=(-8, 0, 0)); _tira(m, 'hb', 'body', (0, 12, 2.9), 10, (5, 5), .6, [hh, h], (5, 0, 0))
    for s, L in ((1, 'E'), (-1, 'D')): _tira(m, 'hf' + L, 'body', (s * 3.6, 12, -2.6), 3, (5, 4), .5, [hh, h], (-3, 0, 0))
    for b, s in (('rightArm', -1), ('leftArm', 1)): m.cubo(b, (-8 if s < 0 else 4, 12, -2), (4, 12, 4), pt, infl=.25); m.caixa(b, (s * 6.1, 20, 0), (5.2, 8.6, 5.4), hh); o = 'hm' + ('E' if s > 0 else 'D'); m.osso(o, b, (s * 6, 17, 0)); m.caixa(o, (s * 6.2, 14.4, .9), (5.8, 5, 8), h)
    out['rubro_peito'] = m.gravar('vestivel'); an_roupa('rubro_peito', [('hb', 2, 0, 1), ('hfE', 2, 40, -.6), ('hfD', 2, 90, -.6)])
    # ---- calças e botas
    for nome, cal, det, bota, sola in (('lua', a, pr, ('pano', '171b33', '080a15'), pr), ('sakura', ('pano', '7a1f45', '3a0a20', {'faixa': 'ffd98a', 'fh': .06}), ('pano', 'ffb3d1', 'c23a72'), ('pano', 'fff5f8', 'd9a9bb'), ('madeira', '8f3a4a', '3f1420')), ('andarilho', ('pano', '6b5a45', '2f2619'), co, ('madeira', '6b4327', '2b190d'), co), ('rubro', pt, ('pano', 'b01f2e', '4a0710'), ('pano', '2a2024', '0c080a'), ou)):
        m = _hum(f'{nome}_calca', dens=4, larg=128, limites=(2, 3, 1)); m.cubo('body', (-4, 12, -2), (8, 2, 4), cal, infl=.35)
        for b, s in (('rightLeg', -1), ('leftLeg', 1)):
            m.cubo(b, (-3.9 if s < 0 else -.1, 3, -2), (4, 9, 4), cal, infl=.3); m.caixa(b, (s * 1.9, 5.4, 0), (5.3 if nome in ('sakura', 'rubro') else 4.8, 5, 5.4 if nome in ('sakura', 'rubro') else 4.8), cal); m.caixa(b, (s * 1.9, 3.2, 0), (5, .9, 5), det)
        out[f'{nome}_calca'] = m.gravar('vestivel')
        m = _hum(f'{nome}_bota', dens=4, larg=128, limites=(2, 2, .6))
        for b, s in (('rightLeg', -1), ('leftLeg', 1)): m.cubo(b, (-3.9 if s < 0 else -.1, 0, -2), (4, 4, 4), bota, infl=.42); m.caixa(b, (s * 1.9, 1, -2.8), (4.6, 2, 1.8), bota); m.caixa(b, (s * 1.9, -.1, -.4), (4.9, .8, 6.2), sola); m.caixa(b, (s * 1.9, 4.2, 0), (5.3, .9, 5.3), det)
        out[f'{nome}_bota'] = m.gravar('vestivel')
    return out


if __name__ == '__main__':
    from base import gravar_anims
    print(armas()); orbes(); print('migu', migu()); print(roupas()); gravar_anims()
