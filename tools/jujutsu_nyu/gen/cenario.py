"""Cenários dos domínios, objetos do mundo e o céu esférico."""
import math
import numpy as np
from base import Modelo, anim, q, cor, fractal, salvar, salvar_img, RP
from criaturas import FLOR, ROSA, ROSA2
from itens3d import anel, esfera


def arvore():
    """Cerejeira ancestral (entidade). 1 unidade = 1/16 bloco; escala 2.2 no jogo"""
    m = Modelo('arvore', dens=.9, larg=512, limites=(60, 60, 20)); c = ('madeira', '7d5a4c', '2c1a1c'); c2 = ('madeira', '8f6857', '3a2224'); rng = np.random.default_rng(12)
    m.osso('root'); m.osso('tronco', 'root'); x = z = 0; y = 0
    for i, r in enumerate((26, 21, 18, 16, 15, 14, 13)):
        for ro in (0, 45): m.caixa('tronco', (x, y + 9, z), (r * 1.55, 20, r * 1.55), c, rot=(0, ro + i * 9, math.sin(i) * 7), chave=f't{i}')
        y += 16; x += math.sin(i * 1.1) * 4; z += math.cos(i * .9) * 3
    for k in range(9):  # raízes
        a = k * 40 + 9; r = math.radians(a)
        for j, (d, h, w) in enumerate(((22, 9, 10), (36, 4.5, 7.5), (50, 1.4, 5))): m.caixa('tronco', (math.sin(r + j * .12) * d, h, math.cos(r + j * .12) * d), (w, w * .9, 19), c2, rot=(26 - j * 7, a + j * 7, 0), chave=f'rz{j}')
    copas = []
    def galho(px, py, pz, az, el, comp, esp, niv):
        n = 3; ln = comp / n
        for i in range(n):
            ra, re = math.radians(az), math.radians(el); dx, dy, dz = math.sin(ra) * math.cos(re), math.sin(re), math.cos(ra) * math.cos(re)
            m.caixa('tronco', (px + dx * ln / 2, py + dy * ln / 2, pz + dz * ln / 2), (esp, esp, ln * 1.18), c, rot=(-el, az, 0), chave=f'g{niv}{i}'); px += dx * ln; py += dy * ln; pz += dz * ln; el += rng.uniform(-9, 9) - (2 if niv else -3); az += rng.uniform(-13, 13); esp *= .84
        if niv >= 1: copas.append((px, py, pz, 58 - niv * 9))
        if niv < 2:
            for k in range(3 if niv == 0 else 2): galho(px, py, pz, az + (k - .5 * (2 if niv == 0 else 1)) * 46 + rng.uniform(-9, 9), el + rng.uniform(-14, 12), comp * .68, esp * .8, niv + 1)
    for k in range(6): galho(x, y - (k % 3) * 16, z, k * 60 + 14, 30 + (k % 2) * 16, 62, 9.5, 0)
    copas.append((x, y + 62, z, 84)); copas += [(x + math.sin(k * 1.047) * 62, y + 34 + (k % 2) * 16, z + math.cos(k * 1.047) * 62, 70) for k in range(6)]; galho(x, y - 4, z, 40, 78, 54, 10, 1)
    for g in range(4): m.osso(f'copa{g}', 'root', (x, y, z))
    for i, (cx, cy, cz, t) in enumerate(copas):
        o = f'copa{i%4}'; rx, ry = rng.uniform(-18, 18), rng.uniform(0, 90)
        for r in ((rx, ry, 0), (rx, ry + 60, 0), (rx, ry + 120, 0), (84 + rx, ry, 0), (52, ry + 30, 0), (-52, ry + 30, 0)): m.caixa(o, (cx, cy + 5, cz), (t, t * .82, .01), ('florada', 'ffc6dd', 'ef7fab') if i % 3 else ('florada', 'ffe0ec', 'f49abf'), rot=r, faces=('north', 'south'), chave=f'cp{i%3}{int(t)}')
    for i in range(26):  # cachos pendentes
        cx, cy, cz, t = copas[i % len(copas)]; m.caixa(f'copa{i%4}', (cx + rng.uniform(-20, 20), cy - 24, cz + rng.uniform(-20, 20)), (9, 34, .01), ('florada', 'ffd3e4', 'ee86b0'), rot=(0, rng.uniform(0, 180), 0), faces=('north', 'south'), chave='cacho')
    n = m.gravar(); anim('cenario', 'arvore.vento', {f'copa{g}': {'rotation': [f'math.sin(query.life_time*34+{g*80})*1.3', f'math.sin(query.life_time*22+{g*60})*1.1', f'math.cos(query.life_time*28+{g*70})*1.2']} for g in range(4)}); return n


def santuario():
    """Santuário Invertido: pagode octogonal pendurado do céu, de cabeça para baixo"""
    m = Modelo('santuario', dens=1, larg=512, limites=(30, 34, -6)); p = ('madeira', '2c2233', '0d0812'); v = ('madeira', 'a8263f', '4a0a1c'); ou = ('metal', 'ffd98a', '8a5a1c'); lz = ('brilho', 'ffe3b8', 'ff5a4a'); pa = ('pano', 'f4e6d8', 'b58f86')
    m.osso('root'); m.osso('s', 'root', (0, 0, 0)); y = 0
    for i, r in enumerate((62, 52, 42, 33, 25)):
        for ro in (0, 45): m.caixa('s', (0, y - 4, 0), (r * 2, 5, r * .83), p, rot=(0, ro, 0), chave=f'b{i}'); m.caixa('s', (0, y - 4, 0), (r * .83, 5, r * 2), p, rot=(0, ro, 0), chave=f'c{i}'); m.caixa('s', (0, y - 17, 0), (r * 1.3, 22, r * .54), pa, rot=(0, ro, 0), chave=f'p{i}'); m.caixa('s', (0, y - 17, 0), (r * .54, 22, r * 1.3), pa, rot=(0, ro, 0), chave=f'q{i}')
        for k in range(8):
            a = k * 45 + 22.5; ra = math.radians(a); m.caixa('s', (math.sin(ra) * r * .74, y - 17, math.cos(ra) * r * .74), (4, 24, 4), v, rot=(0, a, 0), chave='col')
            for j in range(3): m.caixa('s', (math.sin(ra) * r * (1.06 + j * .12), y - 5 - j * j * 1.9, math.cos(ra) * r * (1.06 + j * .12)), (6 - j, 3.4, 11), ou if j == 2 else v, rot=(18 + j * 13, a, 0), chave=f'be{j}')
            o = f'l{i}_{k}'; lx, lz_ = math.sin(ra) * r * 1.3, math.cos(ra) * r * 1.3; m.osso(o, 's', (lx, y - 10, lz_)); m.caixa(o, (lx, y - 4, lz_), (.8, 13, .8), p, chave='fio'); m.caixa(o, (lx, y + 6, lz_), (5, 8, 5), lz, chave='lt'); m.caixa(o, (lx, y + 6, lz_), (5, 8, 5), lz, rot=(0, 45, 0), chave='lt'); m.caixa(o, (lx, y + 11, lz_), (6.4, 1.4, 6.4), p, chave='tp')
        anel(m, 's', (0, y - 28, 0), r * .72, 16, 2.4, 2, ou, chave=f'ar{i}'); y -= 30
    for i in range(5): m.caixa('s', (0, y - 5 - i * 9, 0), (9 - i * 1.7, 10, 9 - i * 1.7), ou, rot=(0, i * 20, 0))
    m.osso('halo', 's', (0, y - 20, 0)); anel(m, 'halo', (0, y - 20, 0), 34, 24, 2.4, 2.4, lz, chave='ha', pula=(3, 9, 15, 21))
    n = m.gravar(); an = {f'l{i}_{k}': {'rotation': [f'math.sin(query.life_time*50+{i*40+k*45})*7', 0, f'math.cos(query.life_time*44+{i*40+k*45})*7']} for i in range(5) for k in range(8)}; an['s'] = {'rotation': [0, 'query.life_time*1.5', 0]}; an['halo'] = {'rotation': [0, '-query.life_time*20', 0]}; anim('cenario', 'santuario.vida', an); return n


def coracao():
    m = Modelo('coracao', dens=2, larg=256, limites=(4, 4, 1.2)); c = ('carne', 'd8274a', '4f0618'); c2 = ('carne', 'f0607c', '7d0f2a'); v = ('carne', '7a3fa0', '2c1048'); gl = ('brilho', 'ffc0cc', 'ff1f4a')
    m.osso('root'); m.osso('cor', 'root', (0, 14, 0)); 
    for w, h, d, x, y in ((13, 11, 11, -1, 14), (10, 14, 9, -1.4, 13), (9, 8, 12, 0, 16), (7, 7, 7, -.6, 7), (4.4, 5, 4.4, .4, 3.4)): m.caixa('cor', (x, y, 0), (w, h, d), c); m.caixa('cor', (x, y, 0), (w * .82, h * .95, d * .82), c, rot=(0, 45, 0))
    m.caixa('cor', (4.4, 17.6, -1), (8, 8, 8), c2); m.caixa('cor', (4.4, 17.6, -1), (6.4, 9, 6.4), c2, rot=(0, 45, 0))
    for (x, y, r, k) in ((-2, 21, 0, 3), (2.4, 22, -28, 3.6), (-5, 20, 34, 2.6)):
        for j in range(3): m.caixa('cor', (x - math.sin(math.radians(r)) * j * 3.4, y + j * 3.2, 0), (k, 4.4, k), v if k < 3.2 else c2, rot=(0, 0, r + j * r * .4), chave=f'v{k}{j}')
    for i in range(6): m.caixa('cor', (-4.6 + i * 1.8, 16 - i * 1.7, -5.9 + (i % 2) * .5), (.8, 4.4, .8), gl, rot=(0, 0, 42 + (i % 2) * 26), chave='ve')
    for i in range(6):
        a = i * 60; r = math.radians(a); m.osso(f'rz{i}', 'root', (0, 3, 0)); m.caixa(f'rz{i}', (math.sin(r) * 7, 1.4, math.cos(r) * 7), (2, 2, 11), c, rot=(14, a, 0), chave='rz'); m.caixa(f'rz{i}', (math.sin(r) * 14, .5, math.cos(r) * 14), (1.3, 1.2, 7), v, rot=(4, a + 16, 0), chave='rz2')
    n = m.gravar(); b = 'math.pow(math.max(0,math.sin(query.life_time*380)),6)*0.13+math.pow(math.max(0,math.sin(query.life_time*380-70)),8)*0.08'
    anim('cenario', 'coracao.bater', {'cor': {'scale': [f'1+{b}', f'1-({b})*0.4', f'1+{b}']}, **{f'rz{i}': {'scale': [1, 1, f'1+math.sin(query.life_time*95+{i*60})*0.09']} for i in range(6)}}); return n


def trono():
    m = Modelo('trono', dens=1.6, larg=512, limites=(9, 10, 4)); c = ('madeira', '4a3036', '170b10'); cl = ('madeira', '8f6857', '3a2224'); ou = ('metal', 'ffdf98', '94611f'); al = ('pano', 'c23a72', '5a1233'); gl = ('brilho', 'ffd3e6', 'ff3f86'); pe = ('pedra', 'e8dbe2', '8f7a88')
    m.osso('root')
    for i, r in enumerate((44, 36, 28)):
        for ro in (0, 45): m.caixa('root', (0, 2 + i * 4, 2), (r * 1.52, 4, r * 1.52), pe, rot=(0, ro, 0), chave=f'd{i}')
        anel(m, 'root', (0, 4 + i * 4, 2), r * .92, 16, .8, 1, ou, chave=f'o{i}')
    m.caixa('root', (0, 19, 4), (22, 5, 20), c); m.caixa('root', (0, 22.4, 3), (18, 2.4, 17), al); m.caixa('root', (0, 15, 4), (16, 6, 14), cl)
    for s in (-1, 1):
        for z in (-5, 12): m.caixa('root', (s * 10, 16, z), (4, 9, 4), c, rot=(0, 0, s * -8), chave='pe')
        m.caixa('root', (s * 12, 30, 3), (4, 3, 21), c); m.caixa('root', (s * 12, 26, -4), (2.6, 8, 2.6), cl); m.caixa('root', (s * 12, 31.6, -8), (4.8, 4.8, 4.8), ou); m.caixa('root', (s * 12, 32, -10.6), (2, 2, 1), gl, rot=(0, 0, 45))
    m.caixa('root', (0, 38, 13), (18, 32, 3.4), c, rot=(-5, 0, 0)); m.caixa('root', (0, 38, 11), (13, 27, 1.4), al, rot=(-5, 0, 0)); 
    for y in (28, 34, 40, 46):
        for x in (-4, 0, 4): m.caixa('root', (x + (y % 4 / 2), y, 10 + (y - 38) * .09), (1.2, 1.2, .8), ou, rot=(0, 0, 45), chave='bt')
    for k in range(10):  # leque de dez caudas esculpidas
        f = (k - 4.5) / 4.5; x, y = f * 7, 46
        for j in range(6): 
            an = f * (30 + j * 11); r = math.radians(an); t = (4, 5, 5.6, 5.4, 4.4, 2.6)[j]; m.caixa('root', (x + math.sin(r) * 4, y + math.cos(r) * 4, 16 + j * .5 + (k % 2) * 1.4), (t, 9, 2.4), (cl if j < 3 else ('madeira', 'd98aa8', '7a3352') if j < 5 else ('brilho', 'ffe3ee', 'ff8fc0')), rot=(0, 0, an), chave=f'c{j}'); x += math.sin(r) * 7.6; y += math.cos(r) * 7.6
    m.caixa('root', (0, 57, 13), (8, 8, 3), ou, rot=(0, 0, 45)); m.osso('gema', 'root', (0, 57, 11)); m.caixa('gema', (0, 57, 11), (4.4, 4.4, 2), gl, rot=(0, 0, 45))
    for s in (-1, 1):
        x, y = s * 15, 6
        for j in range(8): a = s * (math.sin(j * .9) * 24 + 4); m.caixa('root', (x, y + 5, 15), (4.4 - j * .3, 11, 4.4 - j * .3), cl, rot=(0, 0, -a), chave=f'ga{j}'); x += math.sin(math.radians(a)) * 9; y += 8.6; (m.caixa('root', (x + s * 3, y + 3, 15), (17, 17, .01), FLOR, rot=(0, j * 40, 0), faces=('north', 'south'), chave='fl'), m.caixa('root', (x + s * 3, y + 3, 15), (17, 17, .01), FLOR, rot=(0, j * 40 + 90, 0), faces=('north', 'south'), chave='fl')) if j > 2 else None
    n = m.gravar(); anim('cenario', 'trono.vida', {'gema': {'scale': ['1+math.sin(query.life_time*120)*0.16'] * 3}}); return n


def cadeira():
    m = Modelo('cadeira', dens=3, larg=256, limites=(2.5, 3, 1)); f = ('metal', 'cfd8e6', '59657a'); b = ('pano', '3b2a5a', '191026'); p = ('liso', '2a2a30', '101014'); ma = ('madeira', 'a5744a', '4f3018')
    m.osso('root'); m.caixa('root', (0, 9, 0), (12, 1.6, 11), b); m.caixa('root', (0, 16.6, 5.6), (12, 14, 1.4), b, rot=(-6, 0, 0)); m.caixa('root', (0, 3, -8.6), (9, .8, 4), f)
    for s in (-1, 1):
        m.caixa('root', (s * 6.4, 14.4, 0), (1.6, 1.2, 10), ma); m.caixa('root', (s * 6.4, 11.4, -4), (.8, 5, .8), f); m.caixa('root', (s * 5, 5, -6.8), (.8, 7, .8), f, rot=(30, 0, 0)); m.caixa('root', (s * 5.6, 24, 7.6), (1, 1, 4), p); m.caixa('root', (s * 5.6, 20, 6.2), (.9, 8, .9), f, rot=(-6, 0, 0))
        o = 'rodaE' if s > 0 else 'rodaD'; m.osso(o, 'root', (s * 7.6, 6.6, 2)); anel(m, o, (s * 7.6, 6.6, 2), 6, 16, 1.2, 1.2, p, eixo='x', chave='pn'); anel(m, o, (s * 8.6, 6.6, 2), 5, 14, .5, .5, f, eixo='x', chave='ar'); m.caixa(o, (s * 7.6, 6.6, 2), (1.8, 1.6, 1.6), ma)
        for k in range(4): m.caixa(o, (s * 7.6, 6.6, 2), (.3, 11.4, .3), f, rot=(k * 45, 0, 0), chave='ra')
        o = 'rodinhaE' if s > 0 else 'rodinhaD'; m.osso(o, 'root', (s * 5, 1.7, -5)); anel(m, o, (s * 5, 1.7, -5), 1.2, 8, 1, .9, p, eixo='x', chave='rn')
    n = m.gravar(); g = 'query.modified_distance_moved*150'; anim('cenario', 'cadeira.rodar', {'rodaE': {'rotation': [g, 0, 0]}, 'rodaD': {'rotation': [g, 0, 0]}, 'rodinhaE': {'rotation': [f'{g}*4', 0, 0]}, 'rodinhaD': {'rotation': [f'{g}*4', 0, 0]}}); return n


def membro():
    m = Modelo('membro', dens=4, larg=64, limites=(2, 2, .4)); pl = ('liso', 'd9a07a', '9c6a4a'); pn = ('pano', '3a4560', '1a2032'); ca = ('carne', 'd0203a', '5a0614'); m.osso('root'); m.osso('m', 'root', (0, 2, 0)); m.cubo('m', (-2, 0, -6), (4, 4, 8), pl); m.cubo('m', (-2, 0, 1), (4, 4, 5), pn, infl=.2); m.caixa('m', (0, 2, 6.3), (3.4, 3.4, .8), ca); m.caixa('m', (0, 2, 7), (1.3, 1.3, 1.4), ('osso', 'fff6e2', 'c9b089')); 
    for k in range(3): m.caixa('m', (-1.2 + k * 1.2, 1.4, -6.6), (.9, 1.2, 1.6), pl, chave='dd')
    n = m.gravar(); anim('cenario', 'membro.cair', {'m': q(r={0: [0, 0, 0], .25: [140, 40, 60], .5: [290, 70, 110], .7: [360, 90, 180]}, p={0: [0, 10, 0], .25: [0, 14, 0], .5: [0, 5, 0], .6: [0, 0, 0], .7: [0, 1.4, 0], .8: [0, 0, 0]})}, loop='hold_on_last_frame', dur=.8); return n


# ------------------------------------------------------------------ marcos dos domínios dos clãs
def marcos():
    r = {}
    def f(m): r[m.nome] = m.gravar()
    # Observatório: esfera armilar
    m = Modelo('armila', dens=1, larg=256, limites=(16, 16, 6)); ou = ('metal', 'ffdf98', '8a5a1c'); az = ('liso', '1d2a6b', '080b24', {'runas': 'bcd4ff'}); m.osso('root')
    for i in range(4): anel(m, 'root', (0, 3 + i * 5, 0), 26 - i * 6, 14, 5, 5, ou, chave=f'b{i}')
    m.osso('nuc', 'root', (0, 84, 0)); esfera(m, 'nuc', (0, 84, 0), 13, az, 'n')
    for k, (R, rx, rz) in enumerate(((30, 20, 0), (40, 70, 20), (50, -40, 50), (60, 10, 80))):
        o = f'an{k}'; m.osso(o, 'root', (0, 84, 0), (rx, 0, rz)); anel(m, o, (0, 84, 0), R, 24, 3, 2, ou, chave=f'a{k}'); a = k * 1.7; esfera(m, o, (math.sin(a) * R, 84, math.cos(a) * R), 5 - k * .5, ('brilho', 'fffbe0', ('8fb8ff', 'ffb0d8', 'ffd24a', '9affe0')[k]), f'pl{k}')
    m.caixa('root', (0, 36, 0), (6, 60, 6), ou); f(m); anim('cenario', 'armila.vida', {**{f'an{k}': {'rotation': [0, f'query.life_time*{(14,-20,26,-10)[k]}', 0]} for k in range(4)}, 'nuc': {'rotation': [0, 'query.life_time*9', 0]}})
    # Tear das Mil Lâminas: roda de fiar colossal
    m = Modelo('tear', dens=1, larg=512, limites=(20, 22, 8)); md = ('madeira', '6b2a2a', '1f0709'); lm = ('lamina', 'fff4f0', 'b8465a'); fi = ('brilho', 'ff8a96', 'ff1f3d'); m.osso('root')
    for s in (-1, 1):
        for i in range(6): m.caixa('root', (s * (62 - i * 1.5), 14 + i * 26, 0), (12 - i, 28, 12 - i), md, rot=(0, 0, s * 3), chave=f'p{i}')
        for i in range(4): m.caixa('root', (s * (66 + i * 8), 158 + i * 9, 0), (9 - i * 1.6, 19, 7 - i), md, rot=(0, 0, -s * (48 - i * 8)), chave=f'ch{i}')
    m.caixa('root', (0, 152, 0), (142, 10, 12), md); m.caixa('root', (0, 8, 0), (142, 9, 14), md); m.osso('roda', 'root', (0, 82, 0)); anel(m, 'roda', (0, 82, 0), 52, 24, 8, 6, md, eixo='z', chave='rd'); anel(m, 'roda', (0, 82, 0), 20, 14, 9, 5, ('metal', 'ffd98a', '7a4212'), eixo='z', chave='rm')
    for k in range(12): a = math.radians(k * 30); m.caixa('roda', (math.sin(a) * 60, 82 + math.cos(a) * 60, 0), (6, 24, 2), lm, rot=(0, 0, k * 30 + 24), chave='lm'); m.caixa('roda', (math.sin(a) * 35, 82 + math.cos(a) * 35, 0), (2, 32, 2), md, rot=(0, 0, k * 30), chave='ra')
    m.osso('fios', 'root', (0, 82, 0))
    for k in range(22): m.caixa('fios', (-58 + k * 5.5, 80, -8 + (k % 3) * 8), (.7, 140, .7), fi, chave='fi')
    m.osso('olho', 'root', (0, 82, 0)); esfera(m, 'olho', (0, 82, 0), 9, ('brilho', 'ffe0c0', 'ff3d4d'), 'ol'); f(m); anim('cenario', 'tear.vida', {'roda': {'rotation': [0, 0, 'query.life_time*70']}, 'fios': {'scale': ['1+math.sin(query.life_time*700)*0.006', 1, 1]}, 'olho': {'scale': ['1+math.sin(query.life_time*150)*0.12'] * 3}})
    # Teatro das Máscaras
    m = Modelo('mascarao', dens=1, larg=512, limites=(18, 18, 6)); po = ('osso', 'fdf3e4', 'a88f9c'); rx = ('pano', '7a3fa8', '2a0f42', {'faixa': 'ffd98a', 'fh': .04}); ou = ('metal', 'ffdf98', '8a5a1c'); gl = ('brilho', 'f3c9ff', 'c04bff'); m.osso('root'); m.osso('mk', 'root', (0, 84, 0))
    for i, (w, h, z) in enumerate(((62, 60, 0), (52, 76, 0), (46, 52, -4), (30, 66, -5))): m.caixa('mk', (0, 84 - i, z), (w, h, 8), po, chave=f'f{i}')
    for s in (-1, 1): 
        for j in range(4): m.caixa('mk', (s * (8 + j * 5), 92 + math.sin(j * 1.05) * 4, -9.4), (6, 5 - j * .7, 2), ('liso', '120818', '000000'), rot=(0, 0, s * (24 - j * 17)), chave=f'e{j}'); m.caixa('mk', (s * (4 + j * 5), 64 + j * j * 1.1, -9.4), (6, 3.6, 2), ('liso', '7a1028', '2a0410'), rot=(0, 0, s * (6 + j * 11)), chave=f'b{j}')
        m.caixa('mk', (s * 15, 92, -9), (4, 4, 2.4), gl, rot=(0, 0, 45)); m.caixa('mk', (s * 22, 76, -8), (7, 7, 1.4), ('liso', 'ff9cc2', 'e0609a'), rot=(0, 0, 45))
        for j in range(5): m.caixa('mk', (s * (24 + j * 7), 120 + j * 9 - (j > 2) * 5, 0), (10 - j * 1.5, 16, 7 - j), ou, rot=(0, 0, -s * (36 + j * 9)), chave=f'c{j}')
        for j in range(7): m.osso(f'ct{s}{j}', 'root', (s * (62 + j * 9), 150, 6 - j * 6)); m.caixa(f'ct{s}{j}', (s * (62 + j * 9), 76, 6 - j * 6), (11, 150, 5), rx, chave=f'ct{j%2}')
    m.caixa('root', (0, 156, 4), (260, 14, 8), rx); f(m); anim('cenario', 'mascarao.vida', {'mk': {'position': [0, 'math.sin(query.life_time*40)*3', 0], 'rotation': ['math.sin(query.life_time*30)*3', 'math.sin(query.life_time*24)*6', 0]}, **{f'ct{s}{j}': {'rotation': [f'math.sin(query.life_time*50+{j*35})*2', 0, f'math.sin(query.life_time*44+{j*35})*1.4']} for s in (-1, 1) for j in range(7)}})
    # Catedral dos Sinos: sino monumental
    m = Modelo('sinao', dens=1, larg=512, limites=(16, 18, 6)); br = ('metal', 'd8a24a', '4c2a10', {'runas': '7ff5e0'}); gl = ('brilho', 'd6fff6', '2fd3b8'); pe = ('pedra', '3f6a66', '122424'); m.osso('root')
    for k in range(8):
        a = math.radians(k * 45); x, z = math.sin(a) * 86, math.cos(a) * 86
        for j in range(6): m.caixa('root', (x * (1 - j * .012 * j), 14 + j * 27, z * (1 - j * .012 * j)), (13 - j, 28, 13 - j), pe, rot=(0, k * 45, 0), chave=f'c{j}')
    anel(m, 'root', (0, 172, 0), 60, 16, 9, 9, pe, chave='ar'); m.osso('sino', 'root', (0, 166, 0))
    for r_, y, h in ((14, 158, 12), (24, 146, 14), (31, 130, 20), (36, 108, 26), (42, 88, 16), (50, 76, 9)):
        for ro in (0, 22.5, 45, 67.5): m.caixa('sino', (0, y, 0), (r_ * 1.84, h, r_ * .78), br, rot=(0, ro, 0), chave=f's{y}'); m.caixa('sino', (0, y, 0), (r_ * .78, h, r_ * 1.84), br, rot=(0, ro, 0), chave=f'x{y}')
    m.osso('bad', 'sino', (0, 150, 0)); m.caixa('bad', (0, 100, 0), (4, 80, 4), br); esfera(m, 'bad', (0, 60, 0), 10, gl, 'bd'); f(m); anim('cenario', 'sinao.vida', {'sino': {'rotation': [0, 0, 'math.sin(query.life_time*70)*11']}, 'bad': {'rotation': [0, 0, 'math.sin(query.life_time*70-60)*-20']}})
    # Biblioteca Submersa: livro aberto com páginas voando
    m = Modelo('livro', dens=1, larg=512, limites=(16, 14, 5)); ca = ('pano', '1d2430', '07090d', {'faixa': 'cfd6e2', 'fh': .05}); pg = ('pano', 'fbf7ea', 'c4bba0', {'runas': '14181f'}); pg2 = ('liso', 'fbf7ea', 'd8cfb4'); m.osso('root'); m.osso('lv', 'root', (0, 60, 0), (-24, 0, 0))
    for s in (-1, 1):
        m.osso(f'cp{s}', 'lv', (0, 60, 0), (0, 0, s * 10)); m.caixa(f'cp{s}', (s * 36, 58, 0), (72, 4, 92), ca)
        for j in range(4): m.osso(f'pg{s}{j}', f'cp{s}', (0, 61 + j * 2, 0), (0, 0, s * j * 5)); m.caixa(f'pg{s}{j}', (s * 32, 61.6 + j * 2, 0), (64, 1.6, 84), pg if j == 3 else pg2, chave=f'p{j==3}{s}', dens=.7)
    for k in range(12): a = math.radians(k * 30); o = f'vo{k}'; m.osso(o, 'root', (0, 60, 0)); m.caixa(o, (math.sin(a) * 70, 80 + (k % 4) * 16, math.cos(a) * 70), (14, 18, .6), ('pano', 'fbf7ea', 'c4bba0', {'runas': '14181f'}), rot=(k * 20, k * 47, k * 13), chave='vo')
    f(m); anim('cenario', 'livro.vida', {'lv': {'position': [0, 'math.sin(query.life_time*40)*4', 0]}, **{f'vo{k}': {'rotation': [0, f'query.life_time*{10+k%4*4}', 0], 'position': [0, f'math.sin(query.life_time*50+{k*40})*8', 0]} for k in range(12)}, **{f'pg{s}{j}': {'rotation': [0, 0, f'math.sin(query.life_time*60+{j*40})*{s*3}']} for s in (-1, 1) for j in range(4)}})
    # Forja do Sol
    m = Modelo('forja', dens=1, larg=512, limites=(16, 16, 6)); fe = ('pedra', '4a3a38', '120a0a', {'runas': 'ff8a2a'}); gl = ('brilho', 'fff4b0', 'ff7a1a'); m.osso('root')
    m.caixa('root', (0, 10, 0), (54, 20, 34), fe); m.caixa('root', (0, 28, 0), (30, 18, 20), fe); m.caixa('root', (0, 44, 0), (76, 16, 32), fe)
    for j in range(4): m.caixa('root', (-44 - j * 10, 46 - j * 1.6, 0), (12, 11 - j * 2.4, 24 - j * 6), fe, chave=f'bi{j}')
    m.osso('sol', 'root', (0, 112, 0)); esfera(m, 'sol', (0, 112, 0), 26, gl, 'so')
    for k in range(12): a = math.radians(k * 30); m.caixa('sol', (math.sin(a) * 42, 112 + math.cos(a) * 42, 0), (7, 18 + (k % 2) * 9, 3), gl, rot=(0, 0, k * 30), chave=f'r{k%2}')
    m.osso('mar', 'root', (40, 100, 0), (0, 0, -30)); m.caixa('mar', (40, 66, 0), (6, 74, 6), ('madeira', '6b3a20', '26120a')); m.caixa('mar', (40, 106, 0), (44, 24, 24), fe); f(m); anim('cenario', 'forja.vida', {'sol': {'rotation': [0, 0, 'query.life_time*16'], 'scale': ['1+math.sin(query.life_time*90)*0.05'] * 3}, 'mar': {'rotation': [0, 0, 'math.sin(query.life_time*80)*22']}})
    # Bosque da Lua (errante)
    m = Modelo('bambu', dens=1, larg=256, limites=(20, 22, 8)); ba = ('madeira', '6fae6a', '244a2c'); lu = ('brilho', 'fffff2', 'cfe6ff'); rng = np.random.default_rng(4); m.osso('root')
    for k in range(26):
        a = rng.uniform(0, 6.28); d = rng.uniform(70, 150); x, z = math.sin(a) * d, math.cos(a) * d; o = f'bb{k}'; m.osso(o, 'root', (x, 0, z), (rng.uniform(-6, 6), 0, rng.uniform(-6, 6)))
        for j in range(6): m.caixa(o, (x, 15 + j * 30, z), (5 - j * .4, 29, 5 - j * .4), ba, chave=f'b{j}'); m.caixa(o, (x, 30 + j * 30, z), (6 - j * .4, 1.6, 6 - j * .4), ('madeira', 'a8d08a', '3f6b3a'), chave=f'n{j}')
        for j in range(3): m.caixa(o, (x, 120 + j * 26, z), (38, 26, .01), ('florada', '8fd07a', '3f8a4a'), rot=(16, rng.uniform(0, 180), 0), faces=('north', 'south'), chave='fo')
    m.osso('lua', 'root', (0, 210, 150)); esfera(m, 'lua', (0, 210, 150), 40, lu, 'l'); f(m); anim('cenario', 'bambu.vida', {f'bb{k}': {'rotation': [f'math.sin(query.life_time*30+{k*25})*2', 0, f'math.cos(query.life_time*26+{k*31})*2']} for k in range(26)})
    # Festival das Lanternas
    m = Modelo('lanternas', dens=1, larg=256, limites=(22, 20, 8)); rng = np.random.default_rng(8); m.osso('root')
    for k in range(34):
        a = rng.uniform(0, 6.28); d = rng.uniform(50, 160); x, z, y = math.sin(a) * d, math.cos(a) * d, rng.uniform(40, 220); o = f'ln{k}'; t = rng.uniform(9, 18); c = ('ffe9b0', 'ffcf9a', 'ffd0c0')[k % 3]; m.osso(o, 'root', (x, y, z))
        for ro in (0, 45): m.caixa(o, (x, y, z), (t, t * 1.2, t), ('brilho', c, 'ff7a2a'), rot=(0, ro, 0), chave=f'l{k%3}', dens=.8)
        m.caixa(o, (x, y + t * .66, z), (t * .8, 1.6, t * .8), ('madeira', '6b1f1a', '26080a'), chave='t'); m.caixa(o, (x, y - t * .66, z), (t * .8, 1.6, t * .8), ('madeira', '6b1f1a', '26080a'), chave='t'); m.caixa(o, (x, y - t * 1.1, z), (1, t * .7, 1), ('pano', 'ffcf6b', 'a8571a'), chave='fr')
    f(m); anim('cenario', 'lanternas.vida', {f'ln{k}': {'position': [f'math.sin(query.life_time*18+{k*40})*10', f'math.sin(query.life_time*26+{k*57})*9', 0], 'rotation': [0, f'math.sin(query.life_time*30+{k*33})*30', f'math.sin(query.life_time*60+{k*20})*6']} for k in range(34)})
    # Lótus do Céu Espelho
    m = Modelo('lotus', dens=1, larg=256, limites=(14, 8, 3)); br = ('liso', 'ffffff', 'cfe0ff'); gl = ('brilho', 'ffffff', 'dff0ff'); m.osso('root')
    for c, (n_, R, inc, L) in enumerate(((12, 40, 66, 44), (10, 28, 44, 42), (8, 16, 24, 38), (6, 7, 9, 32))):
        for k in range(n_): a = (k + c * .5) / n_ * 360; r_ = math.radians(a); o = f'p{c}_{k}'; m.osso(o, 'root', (0, 4, 0)); m.caixa(o, (math.sin(r_) * R, 10 + c * 6, math.cos(r_) * R), (16 - c * 2, L, 1.6), br, rot=(-inc, a, 0), chave=f'p{c}'); m.caixa(o, (math.sin(r_) * R, 10 + c * 6, math.cos(r_) * R), (1.4, L * .9, 2), gl, rot=(-inc, a, 0), chave=f'g{c}')
    esfera(m, 'root', (0, 34, 0), 6, gl, 'n'); f(m); anim('cenario', 'lotus.vida', {f'p{c}_{k}': {'scale': [f'1+math.sin(query.life_time*40+{c*50})*0.05'] * 3} for c, n_ in enumerate((12, 10, 8, 6)) for k in range(n_)})
    return r


# ------------------------------------------------------------------ efeitos em forma de entidade
def efeitos():
    """crescente de corte, esfera de energia, anel de choque e pilar"""
    def crescente(w, h, rng):
        Y, X = np.mgrid[0:h, 0:w]; x = (X + .5) / w * 2 - 1; y = 1 - (Y + .5) / h; R = np.hypot(x, y * 1.0); Ri = np.hypot(x, (y + .34) * .96); f = np.clip((1 - R) * 9, 0, 1) * np.clip((Ri - .93) * 7, 0, 1) * np.clip((1 - np.abs(x)) * 5, 0, 1); n = fractal(h, w, 14, rng); borda = np.clip((R - .86) * 9, 0, 1)
        im = np.zeros((h, w, 4)); im[..., :3] = 200 + 55 * borda[..., None]; im[..., 3] = 255 * np.clip(f * (.55 + .7 * borda) * (.7 + .6 * n), 0, 1); return im
    m = Modelo('fx_corte', dens=2, larg=128, limites=(8, 6, 1)); m.osso('root'); m.osso('c', 'root', (0, 16, 0)); m.caixa('c', (0, 16, -16), (60, .01, 30), ('img', 'ffffff', None, {'f': crescente}), faces=('up', 'down')); m.gravar()
    anim('efeitos', 'fx_corte.vida', {'c': q(s={0: [.35, 1, .35], .12: [1.05, 1, 1.05], .45: [1.25, 1, 1.25]}, p={0: [0, 0, 8], .45: [0, 0, -14]}, r={0: [0, 42, 0], .16: [0, -10, 0], .45: [0, -22, 0]})}, loop='hold_on_last_frame', dur=.45)
    def casca(w, h, rng):
        n = fractal(h, w, 8, rng); im = np.zeros((h, w, 4)); im[..., :3] = (190 + 65 * n)[..., None]; im[..., 3] = 60 + 150 * np.clip(np.abs(n - .5) * 4, 0, 1); return im
    def nucleo(w, h, rng): im = np.full((h, w, 4), 255.); im[..., 3] = 235; return im
    m = Modelo('fx_esfera', dens=2, larg=256, limites=(6, 6, 1)); m.osso('root'); m.osso('nuc', 'root', (0, 8, 0)); esfera(m, 'nuc', (0, 8, 0), 4, ('img', 'ffffff', None, {'f': nucleo}), 'n'); m.osso('cas', 'root', (0, 8, 0)); esfera(m, 'cas', (0, 8, 0), 7, ('img', 'ffffff', None, {'f': casca}), 'c'); m.osso('an', 'root', (0, 8, 0), (24, 0, 20)); anel(m, 'an', (0, 8, 0), 11, 16, .8, .6, ('img', 'ffffff', None, {'f': nucleo}), chave='a', pula=(3, 4, 11, 12)); m.osso('an2', 'root', (0, 8, 0), (80, 0, -20)); anel(m, 'an2', (0, 8, 0), 13, 16, .6, .5, ('img', 'ffffff', None, {'f': nucleo}), chave='a', pula=(1, 7, 8, 13)); m.gravar()
    anim('efeitos', 'fx_esfera.vida', {'nuc': {'scale': ['1+math.sin(query.life_time*600)*0.1'] * 3}, 'cas': {'rotation': ['query.life_time*170', 'query.life_time*240', 0]}, 'an': {'rotation': [0, 'query.life_time*420', 0]}, 'an2': {'rotation': [0, '-query.life_time*360', 0]}})
    def onda(w, h, rng):
        Y, X = np.mgrid[0:h, 0:w]; R = np.hypot((X + .5) / w * 2 - 1, (Y + .5) / h * 2 - 1); n = fractal(h, w, 10, rng); im = np.full((h, w, 4), 255.); im[..., 3] = 235 * np.clip(1 - np.abs(R - .86) * 7, 0, 1) * (.5 + n * .7) + 90 * np.clip(1 - np.abs(R - .6) * 5, 0, 1) * n; return im
    m = Modelo('fx_onda', dens=1, larg=256, limites=(20, 4, 1)); m.osso('root'); m.osso('o', 'root', (0, 2, 0)); m.caixa('o', (0, 2, 0), (128, .01, 128), ('img', 'ffffff', None, {'f': onda}), faces=('up', 'down')); m.gravar(); anim('efeitos', 'fx_onda.vida', {'o': q(s={0: [.05, 1, .05], .3: [.9, 1, .9], .7: [1.5, 1, 1.5]})}, loop='hold_on_last_frame', dur=.7)
    def pil(w, h, rng):
        Y, X = np.mgrid[0:h, 0:w]; u = np.abs((X + .5) / w - .5) * 2; v = (Y + .5) / h; im = np.full((h, w, 4), 255.); n = fractal(h, w, 6, rng); im[..., 3] = 230 * np.clip(1.05 - u, 0, 1) ** 1.2 * (.5 + .8 * n) * np.clip(v * 3, 0, 1); return im
    m = Modelo('fx_pilar', dens=1, larg=128, limites=(6, 24, 10)); m.osso('root'); m.osso('p', 'root')
    for ro in (0, 60, 120): m.caixa('p', (0, 144, 0), (34, 288, .01), ('img', 'ffffff', None, {'f': pil}), rot=(0, ro, 0), faces=('north', 'south'), chave='p')
    m.gravar(); anim('efeitos', 'fx_pilar.vida', {'p': {**q(s={0: [.1, .02, .1], .15: [1.3, 1, 1.3], .7: [1, 1, 1], 1.1: [.02, 1, .02]}), 'rotation': [0, 'query.life_time*200', 0]}}, loop='hold_on_last_frame', dur=1.1)


# ------------------------------------------------------------------ céu
CEUS = ['espelho', 'sakura', 'invertido', 'carmesim', 'reino', 'astral', 'tear', 'mascara', 'carrilhao', 'tinta', 'forja', 'errante', 'lanterna']


def _ceu_img(nome, W=1024, H=512):
    rng = np.random.default_rng(abs(hash_(nome))); M = H // 2; Y, X = np.mgrid[0:M, 0:W]; alt = 1 - (Y + .5) / M  # 0 horizonte, 1 zênite
    def grad(*ps):
        im = np.zeros((M, W, 3)); xs = [p[0] for p in ps]
        for c in range(3): im[..., c] = np.interp(alt, xs, [cor(p[1])[c] for p in ps])
        return im
    # coordenadas na esfera para nuvens sem emenda e sem estirar no topo
    lon = X / W * 2 * np.pi; el = alt * np.pi / 2; sx, sy = np.cos(el) * np.cos(lon), np.cos(el) * np.sin(lon)
    def nuv(esc, sem, faixa=1.0, aberto=.5):
        g = np.random.default_rng(sem).random((7, 128, 128)); t = np.zeros((M, W)); amp = 1; s = 0
        d = 1 / (np.sin(el) * .9 + .22)
        for o in range(6):
            f = esc * 2 ** o; u = (sx * d * f + 40) % 127; v = (sy * d * f * faixa + 40) % 127; ui, vi = u.astype(int), v.astype(int); fu, fv = u - ui, v - vi; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv); G = g[o]
            t += amp * ((G[vi, ui] * (1 - fu) + G[vi, (ui + 1) % 128] * fu) * (1 - fv) + (G[(vi + 1) % 128, ui] * (1 - fu) + G[(vi + 1) % 128, (ui + 1) % 128] * fu) * fv); s += amp; amp *= .54
        return np.clip((t / s - aberto) / (1 - aberto) * 2.1, 0, 1)
    def poe(im, a, c): return im * (1 - a[..., None]) + (cor(c) if isinstance(c, str) else c) * a[..., None]
    def astro(im, lo, al, raio, c, halo, hc):
        dl = (lon - lo + np.pi) % (2 * np.pi) - np.pi; d = np.hypot(dl * np.cos(al), el - al); im = im + (cor(hc) * np.exp(-(d / halo) ** 1.4)[..., None]) * .75; return poe(im, np.clip((raio - d) * 90, 0, 1), c), d
    def estrelas(im, n, cores=('ffffff', 'bcd4ff', 'ffe6b8')):
        for _ in range(n):
            y = int(M * (1 - np.arcsin(rng.random()) / (np.pi / 2))); x = rng.integers(0, W); b = rng.random() ** 3; c = cor(cores[rng.integers(0, len(cores))]); y = min(M - 1, y); im[y, x] = np.maximum(im[y, x], c * (.4 + .6 * b))
            if b > .72:
                for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): yy = min(M - 1, max(0, y + dy)); im[yy, (x + dx) % W] = np.maximum(im[yy, (x + dx) % W], c * .55)
        return im
    if nome == 'espelho':
        im = grad((0, 'ffffff'), (.1, 'fbfdff'), (.35, 'dcebff'), (1, 'a9cdfb')); im, _ = astro(im, 1.2, .62, .07, 'ffffff', .5, '6a7488'); a, b = nuv(1.5, 1, 1, .42), nuv(2.6, 2, 1, .5); im = poe(im, a * .95, 'ffffff'); im = poe(im, np.clip(b - a * .4, 0, 1) * .35, 'c3d6f7'); im = poe(im, np.clip(nuv(1.5, 1, 1, .62) * .5, 0, 1), 'fff3f8')
    elif nome == 'sakura':
        im = grad((0, 'ffe9ef'), (.14, 'ffc9da'), (.4, 'f39fc4'), (.72, '9a78cf'), (1, '574a9c')); im, _ = astro(im, 0.0, .5, .13, 'fffaf0', .55, 'ff9a86'); im = poe(im, nuv(1.3, 5, 2.2, .46) * .9, 'fff0f3'); im = poe(im, nuv(2.4, 6, 2.5, .56) * .5, 'ff9fbd'); e = estrelas(np.zeros_like(im), 900); im = np.maximum(im, e * np.clip((alt - .45) * 2, 0, 1)[..., None])
    elif nome == 'invertido':
        im = grad((0, 'ffb98a'), (.1, 'e0524f'), (.32, '6b1b3f'), (.7, '1f0d2b'), (1, '08040f')); im, d = astro(im, 2.2, .7, .2, '08040f', .6, 'ff5a3a'); im = poe(im, np.exp(-((d - .205) / .014) ** 2), 'ffe3b0'); im = poe(im, nuv(1.2, 9, 1.5, .5) * .75, '2a0f26'); im = poe(im, nuv(2.2, 10, 1.5, .6) * .5, 'ff7a4a')
    elif nome == 'carmesim':
        im = grad((0, 'ff5a5f'), (.15, 'b3142e'), (.5, '4a0616'), (1, '14020a')); v = np.abs(nuv(1.6, 12, 1, .0) - 1.0); im = poe(im, np.exp(-(v / .09) ** 2) * .55, 'ff6a78'); im = poe(im, nuv(1.4, 13, 1, .5) * .6, '7a0a20'); im, _ = astro(im, 4, .85, .1, 'ffd0c8', .4, 'ff2a3a')
    elif nome == 'reino':
        im = grad((0, 'fff2dc'), (.12, 'ffcfae'), (.3, 'f79abf'), (.55, '7a63d0'), (.8, '2c2a78'), (1, '10123f')); im, d = astro(im, 1.57, .55, .17, 'fff6e6', .5, 'ff9a6a'); im = poe(im, np.exp(-((d - .27) / .008) ** 2) * .8, 'ffe9c0'); im, _ = astro(im, 4.4, .95, .06, 'dff0ff', .25, '6a7acf'); fx = np.exp(-((np.sin(lon * 1 + 1) * .3 + .62 - alt) / .09) ** 2); im = poe(im, fx * nuv(2.6, 15, 1, .2) * .7, 'ffd6f2'); im = poe(im, nuv(1.2, 16, 2, .5) * .85, 'fff1ee'); e = estrelas(np.zeros_like(im), 1900); im = np.maximum(im, e * np.clip((alt - .3) * 2, 0, 1)[..., None])
    elif nome == 'astral':
        im = grad((0, '6f8fe0'), (.1, '3a4fae'), (.4, '161c5a'), (1, '05061c')); fx = np.exp(-((np.sin(lon + .6) * .42 + .5 - alt) / .16) ** 2); im = poe(im, fx * nuv(1.8, 18, 1, .25) * .85, 'b58cff'); im = poe(im, fx * nuv(3, 19, 1, .4) * .7, '7fe0ff'); im = estrelas(im, 3600); im, d = astro(im, 5, .6, .11, 'ffe2a8', .3, 'ff9a5a'); im = poe(im, np.exp(-((d - .19) / .01) ** 2) * .7, 'ffd98a')
    elif nome == 'tear':
        im = grad((0, 'ffe0b0'), (.08, 'ff8a5a'), (.25, 'b81f38'), (.6, '3f0818'), (1, '100208')); f = np.abs(np.sin(lon * 24 + np.sin(alt * 5) * .8)); im = poe(im, np.clip((f - .985) * 60, 0, 1) * .55, 'ff9a86'); im = poe(im, nuv(1.4, 21, 3, .5) * .6, '5a0a1c'); im, _ = astro(im, 3.1, .5, .12, 'fff0c8', .5, 'ff5a3a')
    elif nome == 'mascara':
        im = grad((0, 'ffd0f0'), (.12, 'c070e0'), (.4, '5a2a90'), (1, '12062a')); im = poe(im, nuv(1.4, 23, 1.6, .48) * .7, 'e8b0ff'); im = estrelas(im, 900, ('ffffff', 'ffd98a')); im, _ = astro(im, 2.6, .75, .1, 'fff4d0', .4, 'e070ff')
    elif nome == 'carrilhao':
        im = grad((0, 'fff3cf'), (.14, 'f0c884'), (.4, '6fae9a'), (.75, '1f5a60'), (1, '0a2430')); im = poe(im, nuv(1.4, 25, 1.4, .47) * .8, 'fff0cc'); im, d = astro(im, .8, .6, .1, 'fffbe8', .5, 'ffb04a'); im = poe(im, (np.clip(np.sin(d * 60), .9, 1) - .9) * 6 * np.exp(-d * 1.2), 'fff0c0')
    elif nome == 'tinta':
        im = grad((0, 'fbfaf5'), (.2, 'e6e6e4'), (.6, 'aab2bd'), (1, '4f5a6b')); im = poe(im, nuv(1.1, 27, 1.2, .5) * .8, '20262f'); im = poe(im, nuv(2.4, 28, 1.2, .62) * .6, '0c0f14'); im, _ = astro(im, 1.9, .6, .13, 'd8402f', .2, '3a1a14')
    elif nome == 'forja':
        im = grad((0, 'fff6b8'), (.08, 'ffc04a'), (.25, 'ff6a1a'), (.6, '7a1c0a'), (1, '1f0806')); im = poe(im, nuv(1.3, 31, 1.3, .48) * .8, '3a120c'); im = poe(im, nuv(2.5, 32, 1.3, .62) * .8, 'ffb03a'); im, _ = astro(im, 0, 1.0, .22, 'fffbe0', .7, 'ff8a1a')
    elif nome == 'errante':
        im = grad((0, 'cfeee6'), (.12, '7fb8b8'), (.4, '2c5a72'), (1, '081428')); im = estrelas(im, 1500); im = poe(im, nuv(1.2, 34, 2.4, .5) * .65, 'd6f0f0'); im, _ = astro(im, 1.57, .55, .15, 'fffff4', .5, '8fc4e0')
    else:
        im = grad((0, 'ffd9a0'), (.1, 'ff9a5a'), (.3, '9a3f6a'), (.65, '2a1a52'), (1, '0a0820')); im = estrelas(im, 1500, ('fff0c8', 'ffffff'))
        for _ in range(150):
            y, x = int(M * (1 - rng.random() ** 1.6 * .8)) - 6, rng.integers(5, W - 6); t = rng.integers(1, 4); y = min(max(y, 4), M - 6); im[y - t:y + t + 1, x - t:x + t] = cor('ffc86a') * (.8 + .2 * rng.random()); im[y + t, x - t:x + t] = cor('ff7a2a')
        im = poe(im, nuv(1.3, 36, 2, .52) * .5, 'ffb88a')
    im = np.clip(im, 0, 255); chao = im[::-1] * .93 + cor({'espelho': 'ffffff', 'tinta': '2a303a'}.get(nome, '1a1030')) * .07  # reflexo perfeito embaixo
    out = np.zeros((H, W, 4)); out[:M, :, :3] = im; out[M:, :, :3] = chao; out[..., 3] = 255; return out


def hash_(s): return sum(ord(c) * 31 ** i for i, c in enumerate(s)) % 100003


def ceu(R=760, NL=40, NA=20):
    ossos = [{'name': 'root', 'pivot': [0, 0, 0]}, {'name': 'esf', 'parent': 'root', 'pivot': [0, 0, 0], 'cubes': []}]; cubos = ossos[1]['cubes']; W, H = 1024, 512
    for a in range(NA):
        e0, e1 = (a / NA - .5) * math.pi, ((a + 1) / NA - .5) * math.pi; em = (e0 + e1) / 2; y0, y1 = math.sin(e0) * R, math.sin(e1) * R; r0, r1 = math.cos(e0) * R, math.cos(e1) * R; larg = 2 * max(r0, r1) * math.tan(math.pi / NL); alt = math.hypot(y1 - y0, r1 - r0); rc = (r0 + r1) / 2; yc = (y0 + y1) / 2; nl = NL
        for k in range(nl):
            az = k * 360 / nl; ra = math.radians(az); u0 = W * ((k + .5) / nl) % W; cx, cz = math.sin(ra) * rc, math.cos(ra) * rc; ex = 1.012
            cubos.append({'origin': [round(cx - larg * ex / 2, 2), round(yc - alt * ex / 2, 2), round(cz, 2)], 'size': [round(larg * ex, 2), round(alt * ex, 2), 0], 'pivot': [round(cx, 2), round(yc, 2), round(cz, 2)], 'rotation': [round(math.degrees(em), 3), round(az, 3), 0],
                          'uv': {'north': {'uv': [round(u0, 3), round(H * (.5 - e1 / math.pi), 3)], 'uv_size': [round(W / nl, 3), round(H / NA, 3)]}}})
    salvar(f'{RP}/models/entity/ceu.geo.json', {'format_version': '1.16.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.nyu.ceu', 'texture_width': W, 'texture_height': H, 'visible_bounds_width': 200, 'visible_bounds_height': 200, 'visible_bounds_offset': [0, 0, 0]}, 'bones': ossos}]})
    for c in CEUS: salvar_img(f'textures/nyu/ceu_{c}', _ceu_img(c))
    anim('cenario', 'ceu.girar', {'esf': {'rotation': [0, 'query.life_time*0.35', 0]}}); return len(cubos)


if __name__ == '__main__':
    from base import gravar_anims
    print([f() for f in (arvore, santuario, coracao, trono, cadeira, membro, marcos, ceu)]); efeitos(); gravar_anims()
