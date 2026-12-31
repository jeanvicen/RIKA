"""Texturas do v1.6: serpente e oni da furia, deuses e monstros novos, os Tensen, a Maldicao Florida, o fogo do Vazio e as roupas novas."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from arte import T, rgb, mistura, base, ruido
from arte2 import pluma, pelagem, mecha, escama, marmore, lava, luz, tinge, rosto_deus
def tigre(claro, risco, seed):
    im = pelagem(claro, '#cfd8e6', seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y in range(2, T, 8):
        for s in (-1, 1):
            x0 = 16 + s * r.randint(14, 17); x1 = 16 + s * r.randint(1, 6); y1 = y + r.randint(1, 4); d.polygon([(x0, y - 1), (x0, y + 3), (x1, y1)], fill=risco)
    return im
def folhao(c0, c1, c2, seed, veia='#fff4d8', al=255):
    """uma petala ou folha inteira: larga, com veias, borda ondulada e ponta"""
    K = 4; S = T * K; a = np.zeros((S, S, 4)); r = random.Random(seed); f = r.random() * 6
    for y in range(S):
        v = y / S; w = .5 * math.sin(min(1, v * 1.02 + .13) * math.pi) ** .62 * (1 + .045 * math.sin(v * 38 + f)) if v < .985 else 0
        for x in range(S):
            u = x / S - .5
            if abs(u) > w: continue
            c = np.array(mistura(rgb(c0), rgb(c1), min(1, v * 1.5)) if v < .66 else mistura(rgb(c1), rgb(c2), (v - .66) / .34), float); k = abs(u) / max(w, .01)
            if abs(u) < .012: c = np.array(rgb(veia), float)
            elif abs(((v * 9 + k * 2.4) % 1) - .5) < .05: c = c * .8 + np.array(rgb(veia)) * .2
            if k > .9: c = c * 1.1 + 14
            a[y, x] = (*np.clip(c * (.93 + .1 * k), 0, 255), al)
    im = Image.fromarray(a.astype('uint8')).resize((T, T), Image.BOX); a = np.array(im); m = a[..., 3] > 110; a[..., :3] = np.where(m[..., None], np.clip(a[..., :3] * 1., 0, 255), 0); a[..., 3] = np.where(m, al, 0); return Image.fromarray(a)
def dentes(gengiva, cor):
    """fileira de presas; o resto e vazio"""
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im); d.rectangle([0, 0, T, 7], fill=gengiva); r = random.Random(4)
    for i in range(6): x = i * 5.4 + .5; h = r.randint(17, 31); d.polygon([(x, 5), (x + 5, 5), (x + 2.6, h)], fill=cor); d.line([(x + 1.4, 6), (x + 2.4, h - 5)], fill='#ffffff')
    return im
def teia():
    im = Image.new('RGBA', (T, T)); d = ImageDraw.Draw(im)
    for k in range(5): d.line([(16, 0), (k * 8, 31)], fill=(236, 236, 250, 235))
    for y in (7, 14, 21, 28): d.line([(16 + (k * 8 - 16) * y / 31, y - (2 if k % 2 else 0)) for k in range(5)], fill=(236, 236, 250, 220))
    return im
def rosto(pele, olho, tinta, tipo, seed):
    """rosto inteiro para a cara curva: 'dama', 'fera' ou 'vazio'"""
    im = base(pele, 3, seed); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        X = lambda v: 16 + s * v
        if tipo == 'dama': d.polygon([(X(3), 14), (X(7), 11), (X(11), 13), (X(7), 16)], fill='#12080e'); d.ellipse([X(7) - 1.5, 11.5, X(7) + 1.5, 15], fill=olho); d.line([(X(11), 13), (X(14), 10)], fill=tinta); d.line([(X(4), 7), (X(9), 6)], fill=tinta)
        if tipo == 'fera': d.polygon([(X(2), 16), (X(13), 8), (X(13), 14), (X(7), 18)], fill='#12060c'); d.polygon([(X(4), 15), (X(11), 11), (X(8), 16)], fill=olho); d.line([(X(12), 17), (X(9), 27)], fill=tinta, width=2); d.line([(X(2), 11), (X(13), 4)], fill=tinta, width=2)
        if tipo == 'vazio': d.ellipse([X(7) - 4, 10, X(7) + 4, 18], fill='#0b0508'); d.ellipse([X(7) - 1.4, 13, X(7) + 1.4, 16], fill=olho); d.line([(X(7), 18), (X(7), 29)], fill=tinta)
    if tipo == 'dama': d.line([(14, 24), (18, 24)], fill=tinta, width=2); d.line([(16, 16), (16, 20)], fill=mistura(rgb(pele), (120, 80, 80), .25)); d.ellipse([14.5, 4, 17.5, 7], fill=tinta)
    return im
def telas(A):
    P = A.por; tira = lambda n: A.im.crop((*A.pos[n], A.pos[n][0] + T, A.pos[n][1] + T))
    P('esc_noite', escama('#1d1230', '#3b2560', '#0b0616', 601, '#e04a9a')); P('esc_dorso', escama('#5a1040', '#c02a78', '#1c0416', 602, '#ffb0dc')); P('ventre_rubro', tinge(tira('ventre'), '#6a1030', '#e88a9a'))
    P('pele_oni', lava('#1c1730', '#ff3a56', 611)); P('pele_oni2', marmore('#2b2447', '#0e0a1c', 612)); P('juba_branca', mecha('#f6f2ff', '#a7a0c8', 613, 245))
    P('pena_rubra', pluma([(0, '#7a0c12'), (.4, '#d8261c'), (.75, '#ff7a22'), (1, '#ffe07a')], 621, 200, '#ffd27a')); P('pena_ouro', pluma([(0, '#c2621a'), (.5, '#ffb43a'), (1, '#fff6c4')], 622, 190, '#fff0c0')); P('penugem_rubra', pelagem('#e23a22', '#8e1014', 623))
    P('tigre', tigre('#fbfcff', '#1a2138', 631)); P('juba_tigre', mecha('#ffffff', '#8fc4ff', 632, 235))
    P('fogo_alma', mecha('#f0ffd8', '#1fe0a0', 641, 60)); P('luz_alma', luz('#1fe8a4', '#f2fff0')); P('caveira', marmore('#efe6d0', '#8f7a58', 642))
    P('quitina', marmore('#17121c', '#7a1024', 651)); P('quitina_rubra', escama('#5a0c1c', '#a81c30', '#1a0408', 652)); P('teia', teia()); P('rosto_dama', rosto('#f4ece8', '#ff2a48', '#8e0f24', 'dama', 653))
    P('carne_viva', lava('#3a0f1c', '#c8324a', 661)); P('gengiva', dentes('#8e1c34', '#f3e6c8'))
    P('petala_peonia', folhao('#7a0f1c', '#d6283a', '#ffc9a0', 671)); P('folha_jade', folhao('#0c4030', '#1f8f62', '#b8f0a0', 672, '#e6ffc8')); P('petala_metal', folhao('#4a5468', '#aab6cc', '#ffffff', 673, '#ffffff')); P('petala_sol', folhao('#d2601a', '#ffb23a', '#fff4c0', 674)); P('petala_noite', folhao('#1a1038', '#5a34c0', '#d8c4ff', 675, '#f4ecff', 235))
    P('pele_tensen', marmore('#efe9e2', '#c9b896', 676)); P('rosto_tensen', rosto_deus('#efe9e2', '#ffcf4a', '#3a2a30', 'sereno', 677)); P('raiz_viva', marmore('#3d4a2c', '#8fae5a', 678))
    P('casca_flor2', lava('#2a1622', '#ff6fb0', 681)); P('mecha_sakura', mecha('#ffe3ee', '#f2609a', 682, 235)); P('mascara_flor', rosto('#fff6f4', '#ff3f86', '#c81e58', 'fera', 683)); P('petala_grande', folhao('#c23a72', '#f58ab4', '#fff2f7', 684, '#ffffff'))

def trocas(A):
    """a folha esta cheia: os ladrilhos novos moram nas casas que ficaram sem uso"""
    from PIL import ImageFilter
    def tecido(cor, seed, trama=.05, fio=None):
        im = base(cor, 5, seed); a = np.array(im).astype(float); yy, xx = np.mgrid[0:T, 0:T]; a[..., :3] *= (1 + trama * (((xx + yy) % 2) - .5) * 2)[..., None]; im = Image.fromarray(a.clip(0, 255).astype('uint8'))
        return im
    def chamas(fundo, seed):
        im = tecido(fundo, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
        for cor, h0 in (('#8e2410', 25), ('#e0561a', 19), ('#ffb23a', 12), ('#fff0b0', 6)):
            for x in range(-2, 34, 5): h = h0 + r.randint(-4, 3); d.polygon([(x, 32), (x + 6, 32), (x + 3 + r.randint(-2, 2), 32 - h)], fill=cor)
        return im
    def nuvens(fundo, seed, barra=False):
        im = tecido(fundo, seed, .02); d = ImageDraw.Draw(im); r = random.Random(seed)
        for _ in range(3): x, y = r.randint(3, 24), r.randint(4, 26); [d.arc([x + k * 3, y - (k % 2) * 2, x + k * 3 + 6, y + 5 - (k % 2) * 2], 180, 360, fill='#7fc4a4') for k in range(3)]; d.line([(x, y + 3), (x + 12, y + 3)], fill='#d8b45a')
        if barra: d.rectangle([0, 24, 31, 31], fill='#2f8f6c'); d.line([(0, 23), (31, 23)], fill='#f0cf76'); [d.arc([x, 24, x + 8, 32], 180, 360, fill='#c8f0d8') for x in range(0, 32, 8)]
        return im
    def luas(barra):
        im = tecido('#20233c', 712, .04); d = ImageDraw.Draw(im); r = random.Random(3); [d.point((r.randint(0, 31), r.randint(0, 31)), fill='#aeb6e6') for _ in range(9)]
        if barra:
            d.rectangle([0, 23, 31, 24], fill='#c9cfee'); [(d.ellipse([x, 25, x + 5, 30], fill='#e6eaff'), d.ellipse([x + 2, 24, x + 6, 29], fill='#20233c')) for x in range(1, 32, 8)]
        return im
    def listras():
        im = tecido('#8a4a2a', 713, .08); d = ImageDraw.Draw(im)
        for y, c, w in ((3, '#d9a45a', 2), (8, '#3a2620', 1), (12, '#c96a3a', 3), (18, '#e8c98a', 1), (22, '#5a2c1e', 2), (27, '#d9a45a', 1)): d.rectangle([0, y, 31, y + w - 1], fill=c)
        [d.polygon([(x, 14), (x + 3, 11), (x + 6, 14), (x + 3, 17)], fill='#f0d8a0') for x in range(0, 32, 8)]; return im
    def rede():
        im = base('#1a1c22', 4, 714); d = ImageDraw.Draw(im); [(d.line([(x, 0), (x + 32, 32)], fill='#4d525e'), d.line([(x + 32, 0), (x, 32)], fill='#4d525e')) for x in range(-32, 32, 5)]; return im
    def corda():
        im = base('#cdb488', 8, 715); d = ImageDraw.Draw(im); [(d.line([(x, 0), (x + 10, 31)], fill='#8f7446', width=2), d.line([(x + 3, 0), (x + 13, 31)], fill='#efdcb2')) for x in range(-12, 34, 7)]; return im
    def faixa():
        im = base('#e8e0d0', 6, 716); d = ImageDraw.Draw(im); [d.line([(0, y), (31, y + 2)], fill='#b9ae98') for y in range(1, 32, 5)]; return im
    def seda():
        a = np.zeros((T, T, 4)); 
        for y in range(T):
            for x in range(T): u = .5 + .5 * math.sin(x * .39 + math.sin(y * .2) * 1.4); a[y, x] = (*[int(p + (q - p) * u) for p, q in zip(rgb('#8fe0c0'), rgb('#ffe9b0'))], 235)
        im = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(im); d.line([(1, 0), (1, 31)], fill='#fff6d8'); d.line([(30, 0), (30, 31)], fill='#fff6d8'); return im
    N = [('lamina_noite', 'pano_cinza', tecido('#2b2f3a', 701, .09)), ('lamina_carmesim', 'couro_ninja', marmore('#2a201d', '#4a3a32', 702)), ('punho_preto', 'pano_vazio', tecido('#15141a', 703, .08)), ('avental', 'barra_fogo', chamas('#15141a', 704)), ('couro', 'pano_nuvem', nuvens('#f4f1e6', 705)), ('cabelo_castanho', 'barra_nuvem', nuvens('#f4f1e6', 705, True)), ('cabelo_branco', 'pano_lunar', luas(False)), ('rosto_h', 'barra_lunar', luas(True)), ('rosto_m', 'pano_linho', tecido('#cbb78f', 706, .1)), ('rosto_v', 'pano_poncho', listras()), ('rosto_c', 'pano_rubro', tecido('#7c1420', 707, .05)), ('corda', 'malha_ninja', rede()), ('verde_vivo', 'obi_corda', corda()), ('branco', 'atadura', faixa()), ('pluma_noite', 'fita_celeste', seda()),
         ('crina_ouro', 'luz_brasa', luz('#ff7a1a', '#fff2c0')), ('pelo_lunar2', 'luz_tao', luz('#8ff06a', '#fff8c8')), ('fogo_azul', 'fogo_vazio', mecha('#fff6c8', '#ff6a14', 708, 60)), ('pelo_treva', 'rocha_quente', lava('#2c2320', '#ff7a1c', 709))]
    for v, n, im in N: A.troca(v, n, im)
