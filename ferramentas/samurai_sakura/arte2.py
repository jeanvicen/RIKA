"""Texturas novas do v1.2: penas de verdade, pelagem com degrade, peles e metais dos deuses, a serpente."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from arte import T, rgb, mistura, base, ruido, petala
def degrade(paradas, u):
    """paradas: [(posicao, cor)]"""
    for (a, c), (b, d) in zip(paradas, paradas[1:]):
        if u <= b: k = (u - a) / (b - a or 1); return mistura(rgb(c), rgb(d), max(0, min(1, k)))
    return rgb(paradas[-1][1])
def pluma(paradas, seed, brilho=255, talo='#fffafc'):
    """uma pena inteira: talo claro, barbas na diagonal, borda recortada e ponta redonda"""
    K = 4; S = T * K; a = np.zeros((S, S, 4)); r = random.Random(seed); cortes = [(r.uniform(.3, .92), r.choice((-1, 1)), r.uniform(.12, .3)) for _ in range(7)]
    for y in range(S):
        v = y / S; w = .5 * (min(1, v * 7 + .25)) ** .6 * (1 if v < .72 else max(0, 1 - ((v - .72) / .28) ** 2.2)) * (.7 + .3 * min(1, v * 1.8))
        for x in range(S):
            u = x / S - .5; m = w
            for cv, lado, fundo in cortes:
                if u * lado > 0 and abs(v - cv - abs(u) * .5) < .012: m = min(m, w * (1 - fundo * 2))
            if abs(u) > m: continue
            c = np.array(degrade(paradas, v + abs(u) * .12), float); risco = math.sin((v * 46 + abs(u) * 34) * 1.7); c = c * (1 + .055 * risco) * (1.05 if u > 0 else .95)
            if abs(u) > m * .82: c = c * .9 + 25
            if abs(u) < .035 * (1.3 - v): c = np.array(rgb(talo), float)
            a[y, x] = (*np.clip(c, 0, 255), 255)
    im = Image.fromarray(a.astype('uint8')).resize((T, T), Image.BOX); a = np.array(im); al = a[..., 3] > 120; a[..., :3] = np.where(al[..., None], (a[..., :3] / np.maximum(a[..., 3:4] / 255, .01)).clip(0, 255), 0)
    v = np.linspace(0, 1, T)[:, None]; a[..., 3] = np.where(al, 255 - (255 - brilho) * np.clip((v - .45) / .55, 0, 1), 0); return Image.fromarray(a.astype('uint8'))
def pelagem(c0, c1, seed, brilho=255, fios=130):
    """pelo macio que vai de uma cor a outra de cima para baixo, com fios compridos"""
    a = np.zeros((T, T, 4)); n = ruido(T, T, 9, seed, 3)
    for y in range(T): a[y, :, :3] = mistura(rgb(c0), rgb(c1), y / (T - 1))
    a[..., :3] *= (.9 + .2 * n)[..., None]; a[..., 3] = brilho; im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(fios): x, y = r.randint(0, T - 1), r.randint(-4, T - 1); c = mistura(rgb(c0), rgb(c1), max(0, y) / (T - 1)); k = r.choice((.84, .92, 1.12, 1.2)); d.line([(x, y), (x + r.choice((-1, 0, 0, 1)), y + r.randint(3, 8))], fill=(*[int(min(255, v * k)) for v in c], brilho))
    return im
def mecha(c0, c1, seed, brilho=255):
    """fiapos de pelo soltos, com vazio entre eles, para quebrar a silhueta"""
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for x in range(0, T, 2):
        h = r.randint(12, 31); dx = r.uniform(-3, 3)
        for k in range(h): u = k / T; w = 1 if k > h * .55 else 2; xx = x + dx * u * u; d.rectangle([xx, k, xx + w, k], fill=(*mistura(rgb(c0), rgb(c1), k / h), brilho))
    return im
def escama(cor, luz, borda, seed, fio=None):
    im = base(cor, 5, seed); d = ImageDraw.Draw(im)
    for y in range(-4, 38, 6):
        for x in range(-4, 40, 8):
            o = 4 if (y // 6) % 2 else 0; d.pieslice([x - 4 + o, y - 6, x + 4 + o, y + 5], 0, 180, fill=luz, outline=borda); d.pieslice([x - 2 + o, y - 5, x + 2 + o, y + 2], 0, 180, fill=mistura(rgb(luz), (255, 255, 255), .28))
            if fio: d.point((x + o, y + 4), fill=fio)
    return im
def marmore(cor, veio, seed):
    n = ruido(T, T, 12, seed, 4, True); m = ruido(T, T, 18, seed + 3, 3, True); a = np.zeros((T, T, 4)); a[..., :3] = np.array(rgb(cor)) * (.93 + .12 * n)[..., None]; v = abs(m - .5) < .022; a[v, :3] = rgb(veio); a[..., 3] = 255; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def lava(crosta, brasa, seed):
    n = ruido(T, T, 11, seed, 4, True); a = np.zeros((T, T, 4)); k = np.clip(1 - abs(n - .5) / .07, 0, 1)[..., None]; a[..., :3] = np.array(rgb(crosta)) * (.75 + .5 * n)[..., None] * (1 - k) + np.array(rgb(brasa)) * k; a[..., 3] = 255 - k[..., 0] * 190; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def luz(cor, meio_, al=60): a = np.array(base(cor, 10, 60)); a[..., 3] = al; a[:, 12:20, :3] = rgb(meio_); return Image.fromarray(a)
def tinge(im, escuro, claro, al=None):
    a = np.array(im).astype(float); l = a[..., :3].mean(-1, keepdims=True); m = a[..., 3:] > 0; lo, hi = (l[m].min(), l[m].max()) if m.any() else (0, 1); k = ((l - lo) / max(1, hi - lo)).clip(0, 1); a[..., :3] = np.array(rgb(escuro)) + (np.array(rgb(claro)) - np.array(rgb(escuro))) * k
    if al: a[..., 3] = np.where(a[..., 3] > 0, al, 0)
    return Image.fromarray(a.clip(0, 255).astype('uint8'))
def rosto_deus(pele, olho, risco, tipo, seed):
    im = base(pele, 3, seed); d = ImageDraw.Draw(im); L = ImageDraw.ImageDraw.line
    if tipo == 'sereno': [L(d, [(16 + s * 12, 15), (16 + s * 8, 17), (16 + s * 4, 15)], fill=risco, width=2) for s in (-1, 1)]; [L(d, [(16 + s * 13, 10), (16 + s * 4, 9)], fill=risco) for s in (-1, 1)]; d.ellipse([14, 5, 17, 9], fill=olho); L(d, [(13, 25), (18, 25)], fill='#b05a50', width=2); L(d, [(16, 16), (16, 21)], fill=mistura(rgb(pele), (90, 60, 40), .25))
    else:
        for s in (-1, 1): d.polygon([(16 + s * 3, 15), (16 + s * 12, 10), (16 + s * 12, 16)], fill=olho); L(d, [(16 + s * 2, 12), (16 + s * 14, 5)], fill=risco, width=3); L(d, [(16 + s * 10, 18), (16 + s * 6, 24)], fill=risco)
        d.rectangle([6, 22, 25, 29], fill=risco); [d.polygon([(7 + i * 4, 22), (10 + i * 4, 22), (8.5 + i * 4, 26 if i not in (0, 4) else 29)], fill='#fff3dc') for i in range(5)]; [d.polygon([(8 + i * 4, 29), (11 + i * 4, 29), (9.5 + i * 4, 26)], fill='#fff3dc') for i in range(4)]
    return im
def junta(A):
    P = A.por; tira = lambda n: A.im.crop((*A.pos[n], A.pos[n][0] + T, A.pos[n][1] + T))
    # asas: branco de cisne que vira cerejeira na ponta
    P('pluma', pluma([(0, '#ffffff'), (.45, '#fff1f6'), (.75, '#ffb9d3'), (1, '#e8558f')], 1, 150)); P('pluma_curta', pluma([(0, '#ffffff'), (.6, '#ffeaf2'), (1, '#ffc3d9')], 2)); P('pluma_meia', pluma([(0, '#fff6fa'), (.5, '#ffdce8'), (1, '#f58bb4')], 3, 190)); P('pluma_noite', pluma([(0, '#2a2032'), (.55, '#4a2140'), (.8, '#b8316d'), (1, '#ff7fb0')], 4, 90, '#5a4660'))
    # caudas da furia: tres idades (branca, rosa, brasa), quatro pedacos do quadril ate a ponta
    for k, cs in dict(a=('#f4dbe4', '#fff4f8', '#ffd3e2', '#ff8fb8', '#ff5c98'), b=('#6d1236', '#c22a5e', '#ee5a8e', '#ffb0cb', '#fff3f7'), c=('#23060f', '#7a0f24', '#d42a2c', '#ff7a3c', '#ffe7a8'), l=('#dfe8ff', '#ffffff', '#d4e2ff', '#7fb0ff', '#3f6cff')).items():
        for i in range(4): P(f'rabo_{k}{i}', pelagem(cs[i], cs[i + 1], 200 + i + ord(k), (255, 255, 235, 130)[i]))
        P(f'mecha_{k}', mecha(cs[2], cs[3], 210 + ord(k), 220)); P(f'mechap_{k}', mecha(cs[3], cs[4], 214 + ord(k), 120))
    # deuses
    P('marmore', marmore('#f4efe6', '#d9b15a', 221)); P('mascara_ouro', rosto_deus('#f4efe6', '#5fc8ff', '#5a4630', 'sereno', 222)); P('petala_ouro', tinge(tira('petala'), '#c98a1e', '#fff0b8')); P('flor_ouro', tinge(tira('flor'), '#d9982a', '#fff6d0')); P('luz_ouro', luz('#ffc94a', '#fff8dc')); P('folha_ouro', base('#f0c865', 9, 223)); P('olho_azul', luz('#37b6ff', '#d8f6ff', 70)); P('cabelo_noite', pelagem('#141a3a', '#3a4a8a', 224)); P('aro_ouro', tinge(tira('aro'), '#e8a83a', '#fff2c0', 70)); P('aro_azul', tinge(tira('aro'), '#2f8fe0', '#d8f6ff', 60)); P('aro_fogo', tinge(tira('aro'), '#e03a12', '#ffd27a', 60)); P('aro_roxo', tinge(tira('aro'), '#5a2fd0', '#dcc8ff', 60))
    P('pele_rubra', marmore('#a11d20', '#ff8a3a', 231)); P('mascara_furia', rosto_deus('#a11d20', '#ffe35a', '#1c0508', 'bravo', 232)); P('brasa', lava('#2a1013', '#ff7a20', 233)); P('fogo_a', mecha('#fff0a0', '#ff5a1a', 234, 60)); P('fogo_b', pelagem('#ffb03a', '#e0260c', 235, 70)); P('luz_fogo', luz('#ff6a1c', '#ffe9a8')); P('petala_fogo', tinge(tira('petala'), '#d0340c', '#ffc050', 90)); P('flor_fogo', tinge(tira('flor'), '#c02a0a', '#ffd070', 90))
    P('escama_jade', escama('#0f5a5a', '#2aa79a', '#07363d', 241, '#ffe08a')); P('ventre_ouro', tinge(tira('ventre'), '#a8792a', '#ffe9b0')); P('crina_mar', pelagem('#e9fffb', '#3ad0c8', 242, 190)); P('crina_ouro', pelagem('#fff2c0', '#e0a030', 243)); P('escama_mar', escama('#0b2f45', '#17657a', '#061c2b', 244)); P('petala_mar', tinge(tira('petala'), '#1f9aa8', '#dffff8', 130)); P('flor_mar', tinge(tira('flor'), '#1f9aa8', '#eafffb', 150)); P('aro_jade', tinge(tira('aro'), '#18b08a', '#d8fff0', 60))
    P('pelo_lunar', pelagem('#ffffff', '#cfdcff', 251)); P('pelo_lunar2', pelagem('#dfe8ff', '#8fb0ff', 252)); P('fogo_azul', pelagem('#8fd8ff', '#3a5cff', 253, 70)); P('fogo_azul2', mecha('#e8fbff', '#4a86ff', 254, 60)); P('petala_azul', tinge(tira('petala'), '#3a6cf0', '#e0f4ff', 90)); P('flor_azul', tinge(tira('flor'), '#3a6cf0', '#eaf8ff', 100))
    P('laca_trovao', tinge(tira('laca'), '#0d0b14', '#a48cff')); P('folha_rubra', tinge(tira('petala'), '#7a0f12', '#ff6a3a')); P('folhagem_rubra', tinge(tira('petalas'), '#5a0d10', '#f0562e')); P('flor_roxa', tinge(tira('flor'), '#5a2fd0', '#efe4ff', 100)); P('mascara_trovao', rosto_deus('#1c1826', '#b48cff', '#07050c', 'bravo', 255)); P('pele_noite', marmore('#262033', '#8a6cff', 256))
    # a serpente gigante: perola e sakura em cima, ouro embaixo
    P('escama_serpente', escama('#f0e4ee', '#fff8fc', '#d58fb0', 261, '#f0b43c')); P('escama_dorso', escama('#7a1a48', '#d8447f', '#3d0a24', 262, '#ffd27a')); P('ventre_perola', tinge(tira('ventre'), '#e8c088', '#fff8e8')); P('crina_serpente', pelagem('#ffd9e8', '#ff5c98', 263, 170)); P('olho_serpente', luz('#ffc21a', '#2a0a10', 60))
    P('osso', marmore('#e9dcc4', '#b89a6a', 271)); P('aco_azul', tinge(tira('aco'), '#7f8fb8', '#f4f8ff')); P('fio_guardia', tinge(tira('lamina_sakura'), '#8c96c0', '#ffffff'))
    P('pelo_treva', pelagem('#150a14', '#5e1640', 281)); P('carne_treva', lava('#1a0c18', '#ff4f98', 282)); P('mecha_treva', mecha('#1e0c1a', '#c22a6a', 283)); P('osso_velho', marmore('#e8dccb', '#8a5a6a', 284))
