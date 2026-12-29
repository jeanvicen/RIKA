"""Ícones 2D dos itens: fotografa os modelos 3D no visualizador e desenha à mão os que não têm modelo."""
import math, os, subprocess, tempfile, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from base import RP
from dados import *

AQUI = os.path.dirname(os.path.abspath(__file__)); VER = os.path.join(AQUI, '..', 'preview', 'ver.js')


def guardar(nome, im, contorno=True):
    im = im.convert('RGBA'); bb = im.getbbox(); im = im.crop(bb); L = max(im.size); q = Image.new('RGBA', (L, L), (0, 0, 0, 0)); q.paste(im, ((L - im.width) // 2, (L - im.height) // 2))
    q = q.resize((60, 60), Image.LANCZOS); a = np.asarray(q).copy(); a[..., 3] = np.where(a[..., 3] > 90, 255, 0); q = Image.fromarray(a); s = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); s.paste(q, (2, 2))
    if contorno:
        m = s.split()[3].filter(ImageFilter.MaxFilter(3)); f = Image.new('RGBA', (64, 64), (22, 12, 28, 255)); f.putalpha(m); f.alpha_composite(s); s = f
    c = f'{RP}/textures/nyu/item/{nome}.png'; os.makedirs(os.path.dirname(c), exist_ok=True); s.save(c, optimize=True)


def fotos(lista, **o):
    """lista de (nome, especificação); tira em lotes de 12"""
    for i in range(0, len(lista), 12):
        lote = lista[i:i + 12]; arq = tempfile.mktemp('.png'); W = 256; n = len(lote); op = {'w': W, 'h': W, 'cols': n, 'alfa': 1, 'yaw': 24, 'pitch': 12, 'zoom': 1.05, **o}
        subprocess.run(['node', VER, arq] + [s for _, s in lote] + [f'--{k}={v}' for k, v in op.items()], check=True, stdout=subprocess.DEVNULL)
        im = Image.open(arq).convert('RGBA')
        for k, (nome, _) in enumerate(lote): guardar(nome, im.crop((k * W, 0, (k + 1) * W, W)))
        os.remove(arq)


def tela(): im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)


def desenhados():
    im, d = tela()  # pergaminho
    d.polygon([(52, 44), (204, 44), (204, 212), (52, 212)], fill='#f4e4c4'); d.polygon([(52, 44), (90, 44), (90, 212), (52, 212)], fill='#fff3da')
    for y in (28, 204): d.rounded_rectangle((36, y, 220, y + 28), 14, fill='#b63a6d'); d.rounded_rectangle((36, y, 220, y + 10), 8, fill='#e58bb0'); d.ellipse((24, y + 2, 48, y + 26), fill='#ffd27a'); d.ellipse((208, y + 2, 232, y + 26), fill='#c98f3a')
    for k in range(5):
        a = k * 1.2566 - 1.57; x, y = 128 + 30 * math.cos(a), 128 + 30 * math.sin(a); d.ellipse((x - 20, y - 20, x + 20, y + 20), fill='#e0527f')
    d.ellipse((116, 116, 140, 140), fill='#ffe9a8'); guardar('pergaminho', im)
    im, d = tela()  # faixa
    d.ellipse((34, 60, 190, 216), fill='#d9d2c4'); d.ellipse((44, 66, 180, 200), fill='#f7f3ea'); d.ellipse((82, 104, 142, 164), fill='#b9b0a0'); d.ellipse((92, 114, 132, 154), fill='#6d6257')
    for r in (60, 48, 40): d.ellipse((112 - r, 133 - r, 112 + r, 133 + r), outline='#d6cebe', width=4)
    d.polygon([(150, 66), (232, 40), (240, 84), (176, 104)], fill='#f7f3ea'); d.polygon([(232, 40), (240, 84), (222, 78), (228, 62), (214, 56)], fill='#d9d2c4'); d.line((196, 58, 204, 92), fill='#d0304a', width=12); d.line((180, 78, 220, 70), fill='#d0304a', width=12); guardar('faixa', im)
    im, d = tela()  # frasco de sangue
    d.rounded_rectangle((104, 24, 152, 60), 8, fill='#7d5a4c'); d.rectangle((108, 54, 148, 96), fill='#e7d3e0'); d.ellipse((48, 82, 208, 236), fill='#f3dfea'); d.pieslice((60, 94, 196, 226), 0, 180, fill='#8e0f24'); d.ellipse((60, 146, 196, 176), fill='#d9294a'); d.ellipse((78, 108, 104, 146), fill='#ffffff'); d.line((104, 72, 152, 72), fill='#ff6fa5', width=14)
    for x, y in ((112, 196), (146, 206), (136, 186)): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='#ff5a78')
    guardar('frasco_sangue', im)
    im, d = tela()  # brasa ancestral
    p = [(128, 18), (190, 78), (212, 150), (168, 226), (96, 238), (44, 176), (56, 92)]; d.polygon(p, fill='#2a1420'); d.polygon([(128, 18), (190, 78), (150, 110), (100, 84)], fill='#4b2536'); d.polygon([(56, 92), (100, 84), (92, 160), (44, 176)], fill='#38192a')
    for a, b, c in (((104, 50), (124, 118), (84, 182)), ((124, 118), (182, 138), (160, 208)), ((150, 70), (144, 100), (196, 120))): d.line((a, b, c), fill='#ff4a1f', width=15, joint='curve'); d.line((a, b, c), fill='#ffd27a', width=6, joint='curve')
    d.ellipse((108, 102, 144, 138), fill='#ffb04a'); d.ellipse((117, 111, 135, 129), fill='#fff3c8'); guardar('brasa_ancestral', im)
    im, d = tela()  # ovo de larva
    d.ellipse((58, 28, 198, 230), fill='#c98f9c'); d.ellipse((66, 34, 178, 206), fill='#eac3c4'); d.arc((88, 80, 176, 190), 30, 320, fill='#8e3348', width=20); d.arc((94, 86, 170, 184), 30, 320, fill='#d8b58c', width=9); d.ellipse((148, 96, 172, 120), fill='#3a0d1a'); d.line((80, 70, 100, 50), fill='#fff', width=12)
    for q in ((70, 200, 120, 240), (150, 190, 190, 226)): d.arc(q, 180, 330, fill='#8e3348', width=6)
    guardar('ovo_larva', im)
    im, d = tela()  # núcleo
    for r, c in ((104, '#1a1022'), (86, '#4c2a6b'), (62, '#8f4fd0'), (38, '#e58bff'), (18, '#ffffff')): d.regular_polygon((128, 128, r), 8, fill=c)
    d.arc((14, 90, 242, 166), 0, 200, fill='#ff6fa5', width=8); guardar('nucleo', im)
    im, d = tela()  # pétala eterna
    d.polygon([(128, 236), (52, 150), (56, 70), (100, 26), (128, 62), (156, 26), (200, 70), (204, 150)], fill='#ff8fb8'); d.polygon([(128, 236), (52, 150), (56, 70), (100, 26), (128, 62)], fill='#ffc2d8'); d.line((128, 74, 128, 220), fill='#fff', width=8); d.line((128, 130, 170, 96), fill='#ffe3ee', width=5); d.line((128, 130, 86, 96), fill='#fff', width=5); guardar('petala_eterna', im)
    im, d = tela()  # mochi
    d.ellipse((30, 150, 226, 226), fill='#4f7d4a'); d.ellipse((36, 66, 220, 214), fill='#f49ab9'); d.ellipse((48, 70, 196, 180), fill='#ffc7da'); d.ellipse((74, 84, 116, 112), fill='#fff')
    for k in range(5): a = k * 1.2566 - 1.57; x, y = 150 + 17 * math.cos(a), 128 + 17 * math.sin(a); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill='#e0527f')
    d.ellipse((143, 121, 157, 135), fill='#ffe9a8'); guardar('mochi_sakura', im)
    im, d = tela()  # onigiri
    d.polygon([(128, 24), (232, 206), (206, 230), (50, 230), (24, 206)], fill='#e3e6ee'); d.polygon([(128, 34), (206, 180), (60, 210), (38, 200)], fill='#ffffff'); d.rectangle((92, 156, 164, 230), fill='#1f3b34'); d.ellipse((108, 96, 148, 136), fill='#6fe3ff'); d.ellipse((118, 104, 134, 120), fill='#fff'); guardar('onigiri_energia', im)
    im, d = tela()  # lámen
    d.pieslice((22, 26, 234, 238), 0, 180, fill='#1f2236'); d.pieslice((22, 26, 150, 238), 90, 180, fill='#34395a'); d.ellipse((22, 100, 234, 164), fill='#d9294a'); d.ellipse((34, 106, 222, 156), fill='#ff6a3a')
    for k in range(5): d.arc((56 + k * 22, 108, 112 + k * 22, 150), 180, 360, fill='#ffe3a0', width=8)
    d.ellipse((150, 104, 196, 138), fill='#fff'); d.ellipse((162, 111, 184, 130), fill='#ffb04a'); d.line((180, 20, 96, 124), fill='#8a4c10', width=9); d.line((206, 28, 112, 128), fill='#8a4c10', width=9); guardar('lamen_vermelho', im)
    im, d = tela()  # chá
    d.rounded_rectangle((50, 88, 206, 228), 34, fill='#5f9a8c'); d.rounded_rectangle((50, 88, 110, 228), 30, fill='#8fc7b6'); d.ellipse((50, 70, 206, 122), fill='#3d6d60'); d.ellipse((60, 76, 196, 116), fill='#ffd0e2'); d.polygon([(110, 96), (126, 84), (150, 96), (126, 108)], fill='#e0527f')
    for x in (100, 150): d.arc((x - 16, 14, x + 16, 66), 90, 290, fill='#ffffff', width=8)
    guardar('cha_petala', im)
    im, d = tela()  # espetinho
    d.line((40, 226, 222, 30), fill='#d8b06a', width=12)
    for k, c in enumerate(('#8e3348', '#5b2a6e', '#b5522c')): x, y = 82 + k * 42, 180 - k * 45; d.ellipse((x - 36, y - 34, x + 36, y + 34), fill=c); d.ellipse((x - 28, y - 28, x + 4, y - 2), fill='#ff9a6a'); d.ellipse((x + 4, y - 6, x + 18, y + 8), fill='#fff3c8'); d.ellipse((x + 9, y - 1, x + 14, y + 5), fill='#2a0d18')
    guardar('espetinho', im)


def roupas_mao():
    CO = {'lua': ('#1f2a4d', '#33447a', '#e9efff'), 'sakura': ('#7a1f4a', '#a83a68', '#ffd9a0'), 'andarilho': ('#4f4a38', '#6d6650', '#d98f4a'), 'rubro': ('#1c1a20', '#33303a', '#d0304a')}
    for r, (a, b, c) in CO.items():
        im, d = tela(); d.polygon([(70, 40), (186, 40), (236, 226), (140, 232), (128, 130), (116, 232), (20, 226)], fill=a)
        for x0, x1 in ((82, 48), (104, 88), (152, 168), (174, 208)): d.polygon([(x0, 60), (x0 + 12, 60), (x1 + 16, 228), (x1 - 6, 228)], fill=b)
        d.rectangle((66, 28, 190, 62), fill=c); d.polygon([(118, 50), (138, 50), (150, 116), (128, 104), (108, 116)], fill=c); d.rectangle((66, 52, 190, 62), fill=b); guardar(f'{r}_calca', im)
        im, d = tela()
        for dx, dy in ((0, 0), (92, 26)):
            d.rounded_rectangle((28 + dx, 34 + dy, 116 + dx, 214 + dy), 42, fill='#5a3a26'); d.rounded_rectangle((28 + dx, 26 + dy, 116 + dx, 202 + dy), 42, fill='#d9b67c'); d.rounded_rectangle((40 + dx, 38 + dy, 78 + dx, 190 + dy), 20, fill='#ecd3a2')
            d.line((72 + dx, 66 + dy, 38 + dx, 128 + dy), fill=c, width=18); d.line((72 + dx, 66 + dy, 106 + dx, 128 + dy), fill=a, width=18); d.ellipse((60 + dx, 54 + dy, 84 + dx, 78 + dy), fill=b)
        guardar(f'{r}_bota', im)


def tudo():
    roupas_mao()
    fotos([(a, f'{a}::arma.x' if False else a) for a in ARMAS], yaw=58, pitch=4, roll=44, zoom=1.0)
    fotos([('orbe_' + c, 'orbe_' + c) for c in CLAS], yaw=20, pitch=20)
    fotos([(f'{r}_{p}', f'{r}_{p}') for r in ROUPAS for p in ('peito',)], yaw=-28, pitch=8)
    fotos([('migu', 'migu#0'), ('coracao_vivo', 'coracao'), ('cadeira_rodas', 'cadeira')], yaw=-30, pitch=10)
    desenhados()
    from pacote_rp import nomes_itens
    # emblema do pacote
    c = Image.open(f'{RP}/textures/nyu/ceu_sakura.png').convert('RGB').crop((150, 40, 406, 296)).resize((256, 256)); n = Image.open(f'{RP}/textures/nyu/item/migu.png').resize((200, 200), Image.NEAREST); c.paste(n, (28, 28), n); c.save(f'{RP}/pack_icon.png')


if __name__ == '__main__':
    tudo()
