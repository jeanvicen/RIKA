"""Asas da Cerejeira: braco com cotovelo e punho, tres camadas de petalas por cima e penas curvas com a ponta acesa.
Um relogio proprio bate as asas (a batida acelera sem pular quadro) e cinco poses se misturam: em pe, correndo, pairando, planando e mergulhando.
Convencao dos giros (a mesma do corpo): na asa de lado s, -s levanta (z), -s leva para tras (y) e -s abre o leque das penas (z)."""
import math, random
import numpy as np
from PIL import Image
from geo import *
from criaturas import petalas_soltas
COMP = (12., 15., 11.); RAIZ = (1.9, 22.2, 7.2)
POSES = ('pe', 'corre', 'paira', 'plana', 'mergulho')
#           levanta (z) por parte   para tras (y)        giro do braco (x)  fecha o leque  penas para tras (x)
ALVO = dict(pe=((66, -88, 26), (58, -4, 0), (0, 0, 0), (.42, .30, .20), (34, 16, 10)),
            corre=((84, -54, 6), (44, 10, 4), (0, 0, 0), (.4, .34, .3), (62, 40, 28)),
            paira=((50, -26, -14), (34, -6, -6), (0, 0, 0), (1, 1, 1), (34, 12, 4)),
            plana=((48, -34, -8), (30, 0, 2), (0, 0, 0), (1, 1.04, 1.1), (34, 8, 2)),
            mergulho=((52, -58, 4), (56, 8, 6), (0, 0, 0), (.5, .3, .2), (46, 22, 12)))
#           batida: z e y de cada parte, torcao das penas
BATE = dict(pe=((2, 2.2, 2), (1, 1, 1), 3), corre=((4, 5, 4), (2, 2, 2), 5), paira=((19, 27, 24), (8, 7, 5), 15), plana=((4, 6, 7), (2, 2, 2), 6), mergulho=((2, 2, 2.4), (1.4, 1, 1), 4))
def desfaz(q, k):
    """asa fechada: a pena desconta o giro do braco e continua caindo para baixo"""
    return sum(ALVO[q][0][:k + 1]) * FECHA[q]
FECHA = dict(pe=1, corre=.45, paira=0, plana=0, mergulho=.3)
W = {k: 'v.as_' + c for k, c in zip(POSES, 'pcfgm')}
INI = ["v.as_a=0;", "v.as_v=0;", "v.as_d=0;", "v.as_u=0;", "v.as_k=0;", "v.as_t=0;", "v.as_p=1;", "v.as_c=0;", "v.as_f=0;", "v.as_g=0;", "v.as_m=0;"]
_s = lambda v, alvo, r: f"v.as_{v}=v.as_{v}+({alvo}-v.as_{v})*math.min(1,q.delta_time*{r});"
PRE = [_s('a', "(q.is_on_ground?0:1)", 7), _s('v', "math.clamp(q.modified_move_speed*1.3-0.25,0,1)", 5), _s('d', "math.clamp(-q.vertical_speed/7-0.9,0,1)", 5), _s('u', "math.clamp(q.vertical_speed/5,0,1)", 5),
       "v.as_k=v.as_a*(1-v.as_v*0.72)*(1-v.as_d);", "v.as_t=math.mod(v.as_t+q.delta_time*(62+v.as_v*70+v.as_k*(250+v.as_u*190)),360);",
       "v.as_p=(1-v.as_a)*(1-v.as_v);", "v.as_c=(1-v.as_a)*v.as_v;", "v.as_f=v.as_a*(1-v.as_v)*(1-v.as_d);", "v.as_g=v.as_a*v.as_v*(1-v.as_d);", "v.as_m=v.as_a*v.as_d;"]
def soma(vals, k=1.):
    """a mistura das cinco poses, escrita curta"""
    t = [f"{W[p]}*{r3(v * k)}" for p, v in zip(POSES, vals) if abs(v * k) > .004]; return '(' + '+'.join(t).replace('+-', '-').replace('*1+', '+') + ')' if t else '0'
def onda(vals, atraso, k=1., b=0.):
    if abs(vals[0] * k) > .004: vals, extra = (0, *vals[1:]), f"{W['pe']}*{r3(vals[0] * k)}*math.sin(q.life_time*68+{r3(atraso)})"   # em pe respira no relogio do jogo, sem depender da fisica
    else: extra = ''
    s = f"(math.sin(v.as_t+{r3(atraso)})" + (f"+math.sin(v.as_t*2+{r3(atraso + 50)})*{b}" if b else '') + ')'; m = soma(vals, k); return '+'.join(x for x in ('' if m == '0' else f"{m}*{s}", extra) if x) or '0'
def pena(g, o, x, y, z, comp, larg, t, s, curva=.12, fundo=.05, n=4):
    """pena curva pendurada em (x,y,z): a ponta foge para fora e para tras. Duas faces, desenho de 64 pixels"""
    X, Y = g.pos[t]; H = 64 if t in GRANDES else 32; Q, U = g.canos.setdefault(o, ([], [])); P = lambda u: (x + s * comp * curva * u * u, y - comp * u, z + comp * fundo * u * u)
    for i in range(n):
        u, v = i / n, (i + 1) / n; a, b = P(u), P(v); w = larg / 2; q = [(a[0] - w, a[1], a[2]), (a[0] + w, a[1], a[2]), (b[0] + w, b[1], b[2]), (b[0] - w, b[1], b[2])]; e, d = (X + .5, X + H - .5) if s > 0 else (X + H - .5, X + .5); c0, c1 = Y + .5 + u * (H - 1), Y + .5 + v * (H - 1); uv = [(e, c0), (d, c0), (d, c1), (e, c1)]
        Q.append(q); U.append(uv); Q.append(q[::-1]); U.append(uv[::-1])
def gigantes(pos):
    g = Geo('asas_gigantes', pos, 22, 14, 2); an = {}; g.osso('body', None, (0, 24, 0))
    # o broche que segura as duas: flor de ouro nas costas, por cima da roupa
    b = g.osso('as_broche', 'body', (0, 22, 5)); g.cano(b, (0, 21.6, 3), (0, 22.2, 7.4), 1.7, 1.2, 'ouro', 10); g.fecha(b, (0, 22.2, 7.4), (0, 0, 1), 1.2, 'ouro', 10); g.centro(b, (0, 22.2, 8.9), (5.6, 5.6, 0), 'flor'); an[b] = {"rotation": [0, 0, "math.sin(v.as_t)*4"]}
    for s, l in ((1, 'e'), (-1, 'd')):
        x, y, z = s * RAIZ[0], RAIZ[1], RAIZ[2]; pai = 'body'
        for k, comp in enumerate(COMP):
            o = g.osso(f'g{k}_{l}', pai, (x, y, z)); r0, r1 = ((1.5, 1.25), (1.25, .95), (.95, .35))[k]; X = lambda d: x + s * d
            g.cano(o, (X(-.3), y, z), (X(comp + .3), y, z), r0, r1, 'asa_pelo', 8); g.fecha(o, (X(comp), y, z), (s, 0, 0), r1, 'asa_pelo', 8)
            if k: g.cano(o, (X(-.7), y, z), (X(.7), y, z), r0 + .35, r0 + .35, 'ouro', 8); g.centro(o, (X(0), y + .2, z - r0 - .5), (3.4, 3.4, 0), 'flor'); g.centro(o, (X(0), y + .2, z + r0 + .5), (3.4, 3.4, 0), 'flor')
            # tres fileiras de petalas cobrem o braco pelos dois lados
            for f in range(3):
                n = (6, 7, 5)[k]; c = (4.6 + f * 2.3) * (.7 if k == 0 else 1)
                for i in range(n):
                    px = X((i + (.5 if f % 2 else .15)) * comp / n * (.62 if k == 0 else 1) + (comp * .38 if k == 0 else 0))
                    for zz in (-1, 1): pena(g, o, px, y + 1.5 - f * 1.7, z + zz * (r1 + .5 - f * .13) , c, 3.5, 'asa_cobre' if f < 2 else 'asa_media', s, .1, 0, 1)
            n = (5, 8, 10)[k]
            for i in range(n):
                u = (i + .5) / n; px = X(comp * ((.3 + u * .7, u, .12 + u * .88)[k])); c = (9.5 + i * 2.4, 23.5 + i * 1.15, 34 - abs(i - 4.4) * 1.5)[k]; w = (5.2, 5.4, 5.2)[k]; ab = (2 + i * 2, 11 + i * 2.1, 26 + i * 7.4)[k]; zz = z + .15 + (i % 3) * .24
                p = g.osso(f'p{k}{i}_{l}', o, (px, y, zz)); pena(g, p, px, y + .4, zz, c, w, 'asa_remige' if k == 2 else 'asa_longa', s, .1 + .05 * k, .05)
                if k == 2 or i % 2: pena(g, p, px, y + .4, zz - .3, c * .56, w * .94, 'asa_media', s, .1, .03, 2)
                at = -60 - k * 32 - i * 6; dobra = [ALVO[q][3][k] for q in POSES]; cai = [ALVO[q][4][k] for q in POSES]; tor = [BATE[q][2] * (.45 + .2 * k + .04 * i) for q in POSES]
                an[p] = {"rotation": [f"{soma(cai)}+{onda(tor, at)}", 0, f"{soma([vale * -s * ab + s * desfaz(q, k) for q, vale in zip(POSES, dobra)])}+{onda(tor, at + 40, -s * .16)}"]}
            at = 62 - k * 46; Z = [ALVO[q][0][k] for q in POSES]; Y_ = [ALVO[q][1][k] for q in POSES]; bz = [BATE[q][0][k] for q in POSES]; by = [BATE[q][1][k] for q in POSES]
            an[o] = {"rotation": [onda(bz, at - 90, .16), f"{soma(Y_, -s)}+{onda(by, at + 90, -s)}", f"{soma(Z, -s)}+{onda(bz, at, -s, .16)}"]}
            x, pai = X(comp), o
    petalas_soltas(g, an, 'body', (0, 22, 13), 21, 7, 'petala', 2.2, 40, 9)
    return g, an
ABRIR = {f'g{k}_{l}': {"scale": {"0.0": [.04 if k == 0 else 1] * 3, "0.30": [.6 if k == 0 else 1] * 3, "0.55": [1.14 if k == 0 else 1] * 3, "0.80": [1] * 3}} for k in range(1) for l in 'ed'}
def texturas(P, G, A4):
    """G: desenho de 64 pixels; P: de 32"""
    from arte2 import degrade, pelagem
    from arte import rgb
    def pluma64(paradas, seed, al, talo, assim=.62, redonda=.75, entalhe=0.):
        """pena assimetrica: barba larga de um lado, estreita do outro, riscos, falhas e o fio de luz na beirada"""
        K, S = 4, 256; a = np.zeros((S, S, 4)); r = random.Random(seed); cortes = [(r.uniform(.3, .93), r.choice((-1, 1)), r.uniform(.1, .26)) for _ in range(9)]
        for j in range(S):
            v = j / S; w = (min(1, v * 6 + .3)) ** .6 * (1 if v < redonda else max(0, 1 - ((v - redonda) / (1 - redonda)) ** 2.4) ** .8) * (.74 + .26 * min(1, v * 1.7))
            for i in range(S):
                u = i / S - (1 - assim); lado = assim if u > 0 else 1 - assim; m = lado * w
                if entalhe and v > .86 and abs(i / S - .5) < (v - .86) * entalhe: continue
                for cv, d, f in cortes:
                    if u * d > 0 and abs(v - cv - abs(u) * .42) < .009: m = min(m, lado * w * (1 - f * 2.2))
                if abs(u) > m: continue
                k = abs(u) / max(m, .01); c = np.array(degrade(paradas, min(1, v + abs(u) * .16)), float); c = c * (1 + .05 * math.sin((v * 60 + abs(u) * 44) * 1.7)) * (1.04 if u > 0 else .94); c = c * (1 - .1 * k) if k < .86 else c * .72 + 255 * .28
                if abs(u) < .022 * (1.3 - v): c = np.array(rgb(talo), float)
                a[j, i] = (*np.clip(c, 0, 255), 255)
        im = Image.fromarray(a.astype('uint8')).convert('RGBa').resize((64, 64), Image.LANCZOS).convert('RGBA'); b = np.array(im); ok = b[..., 3] > 120; v = np.linspace(0, 1, 64)[:, None]; b[..., 3] = np.where(ok, 255 - (255 - al) * np.clip((v - .35) / .6, 0, 1), 0); return Image.fromarray(b.astype('uint8'))
    G('asa_remige', pluma64([(0, '#ffffff'), (.32, '#fff0f6'), (.6, '#ffb3d2'), (.82, '#f0559a'), (1, '#c4237c')], 41, 96, '#fff6d8'))
    G('asa_longa', pluma64([(0, '#ffffff'), (.45, '#ffeaf3'), (.8, '#ffb9d6'), (1, '#f684b4')], 42, 150, '#fff6d8', .56, .7))
    G('asa_media', pluma64([(0, '#ffffff'), (.6, '#fff2f7'), (1, '#ffc6dd')], 43, 215, '#fffdf2', .52, .55))
    G('asa_cobre', pluma64([(0, '#ffffff'), (.55, '#ffeef5'), (.85, '#ffc3da'), (1, '#ff9dc4')], 44, 235, '#ffe9b8', .5, .3, 1.3))
    P('asa_pelo', pelagem('#ffffff', '#ffe3ee', 45)); P('petala_luz', A4['luz']('#ff8fc4', '#fff4fb', 60)); INTEIROS.add('petala_luz')
