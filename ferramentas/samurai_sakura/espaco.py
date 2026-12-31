"""O espaco: ceu com via lactea e nebulosas, planetas, buraco negro, galaxias girando, estrelas cadentes, e o portal estelar."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from geo import *
from arte import rgb
L = 'q.life_time'; W = 1024
def _ruido(seed):
    P = np.random.default_rng(seed).random((32, 32, 32))
    def n3(p, e):
        q = p * e + 7.7; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): out = out + (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2]) * P[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
        return out
    def fb(p, e, o=5):
        s = t = 0.; a = 1.
        for k in range(o): s = s + a * n3(p, e * 2 ** k); t += a; a *= .52
        return s / t
    return fb
C = lambda h: np.array(rgb(h), float)
def rampa(v, paradas):
    v = np.clip(v, 0, 1); out = np.zeros(v.shape + (3,))
    for (a, ca), (b, cb) in zip(paradas, paradas[1:]): m = (v >= a) & (v <= b); k = ((v - a) / max(1e-6, b - a))[..., None]; out = np.where(m[..., None], C(ca) + (C(cb) - C(ca)) * k, out)
    return out
def ceu():
    """as seis faces do cubo do ceu, na mesma ordem do jardim"""
    F = 512; I = Image.new('RGBA', (F * 3, F * 2)); fb = _ruido(71); g = (np.arange(F) + .5) / F * 2 - 1; u, v = np.meshgrid(g, -g); um = np.ones_like(u)
    faces = {(0, 0): (u, v, -um), (2, 0): (-u, v, um), (1, 0): (-um, v, -u), (0, 1): (um, v, u), (1, 1): (u, um, v), (2, 1): (u, -um, -v)}; R = np.random.default_rng(5)
    eixo = np.array([.35, .8, .48]); eixo /= np.linalg.norm(eixo); centro = np.array([.5, -.05, -.86]); centro -= eixo * (centro @ eixo); centro /= np.linalg.norm(centro)
    nuv = [((-.7, .45, -.55), '#ff4fa8', '#ffb0d8', .62), ((.1, .75, .65), '#6a4bff', '#b8a8ff', .6), ((.85, .2, .45), '#1fb6c8', '#a8fff0', .55), ((-.3, -.5, .8), '#ff7a3a', '#ffd9a0', .5), ((-.9, -.2, .3), '#3a6bff', '#a8d0ff', .5)]
    # estrelas grandes: as mesmas em todas as faces porque moram na esfera
    E = R.normal(size=(420, 3)); E /= np.linalg.norm(E, axis=1)[:, None]; mag = R.random(420) ** 3; tom = R.integers(0, 4, 420); TOM = [C('#ffffff'), C('#a8c8ff'), C('#ffd8a0'), C('#ffb0c8')]
    for (fx, fy), f in faces.items():
        p = np.stack(f, -1); p = p / np.linalg.norm(p, axis=-1, keepdims=True); base = fb(p, 1.6, 4)
        c = C('#05030f') + (C('#140a30') - C('#05030f')) * base[..., None]
        h = p @ eixo; torto = h + (fb(p + 4, 2.2, 4) - .5) * .34; faixa = np.exp(-(torto / .17) ** 2); perto_ = np.clip((p @ centro) * .5 + .5, 0, 1); po = np.clip((fb(p * np.array([1, 1.4, 1]) + 9, 3.4, 5) - .46) / .16, 0, 1)
        via = rampa(np.clip(faixa * (.45 + .75 * perto_ ** 3), 0, 1), [(0, '#05030f'), (.3, '#33206a'), (.6, '#9a6ac0'), (.85, '#ffd0b0'), (1, '#fff6e0')]); c = c + via * (faixa * (1 - po * .82))[..., None] * .92
        for d, c0, c1, r in nuv:
            d = np.array(d); d = d / np.linalg.norm(d); q = p @ d; k = np.clip((q - (1 - r * .55)) / (r * .55), 0, 1); n = fb(p + d * 3, 3.1, 6); m = np.clip((n - .43) / .22, 0, 1) * k ** 1.1; cor = C(c0) + (C(c1) - C(c0)) * np.clip((n - .55) / .2, 0, 1)[..., None]; c = c + cor * (m * .72)[..., None]
        mi = R.random((F, F)); lim = .0035 + .012 * faixa; s = (mi < lim); c = c + (s * R.random((F, F)) ** 1.6 * 235)[..., None] * np.array([1, .97, 1.02])
        for e, m, t in zip(E, mag, tom):
            q = p @ e; k = 1 - q; r = 5e-6 + m * 2.4e-5; b = np.clip(1 - k / r, 0, 1); halo = np.exp(-k / (r * 6)) * .35 * m; c = c + TOM[t] * (b + halo)[..., None]
        I.paste(Image.fromarray(np.dstack([c.clip(0, 255), np.full((F, F), 26)]).astype('uint8'), 'RGBA'), (fx * F, fy * F))
    return I
# ---------- a folha dos planetas ----------
PLAN = dict(gigante=(0, 0, 512, 256), azul=(512, 0, 512, 256), lava=(0, 256, 512, 256), gelo=(512, 256, 512, 256)); GAL = dict(espiral=(0, 512, 448, 448), disco=(448, 512, 448, 448))
AMOS = {n: (896 + (i % 4) * 32, 512 + (i // 4) * 32) for i, n in enumerate('ouro cosmos luz branco preto rocha rocha2 anel_a anel_b azul rosa roxo'.split())}
def folha():
    I = Image.new('RGBA', (W, W), (0, 0, 0, 0)); lon, lat = np.meshgrid((np.arange(512) + .5) / 512 * math.tau, (np.arange(256) + .5) / 256 * math.pi); p = np.stack([np.sin(lat) * np.cos(lon), np.cos(lat), np.sin(lat) * np.sin(lon)], -1)
    def por(c, n, a=60): x, y, w, h = PLAN[n]; I.paste(Image.fromarray(np.dstack([c.clip(0, 255), np.full(c.shape[:2], a)]).astype('uint8'), 'RGBA'), (x, y))
    fb = _ruido(11); t = fb(p, 2.4, 5) - .5; f = p[..., 1] * 7 + t * 1.5; bandas = .5 + .5 * np.sin(f * 2.1 + np.sin(f * .7) * 1.6); c = rampa(bandas, [(0, '#7a3a4c'), (.3, '#c87a62'), (.55, '#f0c89a'), (.8, '#ffe9cc'), (1, '#d89a78')]); olho = np.exp(-(((lon - 3.4) / .34) ** 2 + ((lat - 1.95) / .16) ** 2)); c = c + (C('#c8402c') - c) * (olho * .9)[..., None]; por(c, 'gigante')
    fb = _ruido(12); n = fb(p, 2.1, 6); terra = np.clip((n - .52) / .03, 0, 1); c = rampa(np.clip((n - .2) / .32, 0, 1), [(0, '#062a6a'), (.7, '#1668c8'), (1, '#4ad0e0')]); s = rampa(np.clip((n - .52) / .2, 0, 1), [(0, '#e6d79a'), (.16, '#3f9a4a'), (.6, '#1f6a3a'), (1, '#d8d8d0')]); c = c + (s - c) * terra[..., None]; polo = np.clip((np.abs(p[..., 1]) - .82 + (n - .5) * .3) / .06, 0, 1); c = c + (255 - c) * polo[..., None]; nv = np.clip((fb(p * np.array([1, 2, 1]) + 5, 3.4, 5) - .52) / .14, 0, 1); c = c + (255 - c) * (nv * .85)[..., None]; por(c, 'azul')
    fb = _ruido(13); n = fb(p, 3.2, 6); ra = np.clip(1 - np.abs(fb(p + 2, 3.4, 4) - .5) / .035, 0, 1); c = rampa(n, [(0, '#120606'), (.5, '#3a1612'), (1, '#6a3024')]); c = c + (C('#ffb030') - c) * (ra ** .8)[..., None]; c = c + C('#ff4a10') * (np.clip(1 - np.abs(fb(p + 2, 3.4, 4) - .5) / .1, 0, 1) * .5)[..., None]; por(c, 'lava')
    fb = _ruido(14); n = fb(p, 2.6, 6); c = rampa(n, [(0, '#3a2a8a'), (.4, '#7a5ad8'), (.6, '#b8a8ff'), (.8, '#e8f4ff'), (1, '#ffffff')]); rac = np.clip(1 - np.abs(fb(p + 6, 4.2, 4) - .5) / .02, 0, 1); c = c + (C('#5ae8ff') - c) * (rac * .8)[..., None]; por(c, 'gelo')
    # galaxia espiral e o disco do buraco negro (fundo vazado)
    yy, xx = np.mgrid[0:448, 0:448]; X, Y = (xx - 223.5) / 224, (yy - 223.5) / 224; r = np.hypot(X, Y); a = np.arctan2(Y, X); fb = _ruido(15); q = np.stack([X, Y, X * 0], -1); n = fb(q + 3, 7, 4)
    braco = (.5 + .5 * np.cos(2 * a - 9 * np.log(r + .06) + (n - .5) * 2.4)) ** 2.2; d = braco * np.exp(-r * 2.1) * 1.9 + np.exp(-(r / .13) ** 2) * 1.6; d = d * np.clip((1 - r) / .25, 0, 1); c = rampa(np.clip(d, 0, 1), [(0, '#1a0c4a'), (.25, '#4a3ad8'), (.5, '#d86ad8'), (.75, '#ffd0c0'), (1, '#fffbe8')]); ponto = np.random.default_rng(3).random((448, 448)); al = np.where((d * (.55 + n) > .16) | ((ponto < .03 * np.clip(1.1 - r, 0, 1)) & (r < 1)), 40, 0); I.paste(Image.fromarray(np.dstack([c.clip(0, 255), al]).astype('uint8'), 'RGBA'), GAL['espiral'][:2])
    f = .5 + .5 * np.sin(r * 62 + (fb(np.stack([np.cos(a) * r, np.sin(a) * r, r * 0], -1), 5, 4) - .5) * 9 + a); k = np.clip((r - .3) / .7, 0, 1); c = rampa(1 - k, [(0, '#5a1430'), (.35, '#e0502a'), (.7, '#ffc060'), (1, '#fffdf0')]) * (.62 + .38 * f)[..., None]; al = np.where((r > .3) & (r < .98) & ((f > .34) | (r < .6)) & (f + (1 - k) > .5), 40, 0); I.paste(Image.fromarray(np.dstack([c.clip(0, 255), al]).astype('uint8'), 'RGBA'), GAL['disco'][:2])
    R = random.Random(9)
    for n, (x, y) in AMOS.items():
        c0, c1, al = dict(ouro=('#ffd870', '#a86a14', 120), cosmos=('#2a1460', '#0a0420', 90), luz=('#ffffff', '#ffe9a0', 24), branco=('#ffffff', '#dfe8ff', 24), preto=('#000000', '#000000', 40), rocha=('#6a6078', '#2e2838', 200), rocha2=('#8a7a6a', '#40342e', 200), anel_a=('#f0d8b0', '#a07850', 70), anel_b=('#c89a78', '#5a3a30', 70), azul=('#5ae8ff', '#c8fbff', 30), rosa=('#ff7ad0', '#ffd0f0', 30), roxo=('#9a5aff', '#d8c0ff', 30))[n]
        for i in range(32):
            for j in range(32): m = R.random() ** 1.5 if 'rocha' in n or n == 'cosmos' else abs(((j / 32 * 2 + i / 60) % 1) - .5) * 2; I.putpixel((x + i, y + j), tuple(int(v) for v in C(c0) + (C(c1) - C(c0)) * m) + (al,))
        if n == 'cosmos': [I.putpixel((x + R.randrange(32), y + R.randrange(32)), (255, 240, 220, 24)) for _ in range(22)]
    return I
def _geo(nome, larg, off=0): g = Geo(nome, AMOS, larg, larg, off); g.d['texture_width'] = g.d['texture_height'] = W; g.osso('raiz'); return g
def esfera(g, o, c, r, ret, nl=24, nt=12):
    x, y, w, h = ret; Q, U = g.canos.setdefault(o, ([], [])); P = lambda i, j: (c[0] + math.sin(j / nt * math.pi) * math.cos(i / nl * math.tau) * r, c[1] + math.cos(j / nt * math.pi) * r, c[2] + math.sin(j / nt * math.pi) * math.sin(i / nl * math.tau) * r); V = lambda i, j: (x + .5 + i / nl * (w - 1), y + .5 + j / nt * (h - 1))
    for i in range(nl):
        for j in range(nt): Q.append([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]); U.append([V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)])
def prato(g, o, c, m, ret, deitado=False):
    """quadrado com desenho vazado, visto dos dois lados"""
    x, y, w, h = ret; K = ((-1, -1), (1, -1), (1, 1), (-1, 1)); q = [(c[0] + a * m, c[1], c[2] + b * m) if deitado else (c[0] + a * m, c[1] + b * m, c[2]) for a, b in K]; uv = [(x + .5 + (a + 1) / 2 * (w - 1), y + .5 + (1 - b) / 2 * (h - 1)) for a, b in K]; Q, U = g.canos.setdefault(o, ([], [])); Q += [q, q[::-1]]; U += [uv, uv[::-1]]
def coroa(g, o, c, r0, r1, t, n=40):
    x, y = AMOS[t]; Q, U = g.canos.setdefault(o, ([], [])); P = lambda a, r: (c[0] + math.cos(a) * r, c[1], c[2] + math.sin(a) * r)
    for i in range(n): a, b = i / n * math.tau, (i + 1) / n * math.tau; q = [P(a, r0), P(b, r0), P(b, r1), P(a, r1)]; uv = [(x + 1, y + 1), (x + 31, y + 1), (x + 31, y + 31), (x + 1, y + 31)]; Q += [q, q[::-1]]; U += [uv, uv[::-1]]
def astros():
    """tudo que gira la longe; anda junto com quem esta no espaco"""
    g = _geo('espaco_astros', 300); an = {}; lugar = lambda n, sobe, giro: g.osso(n, 'raiz', (0, 0, 0), (sobe, giro, 0))
    o = lugar('gig', -24, 34); z = -760; b = g.osso('gig2', o, (0, 0, z), (18, 0, 26)); q = g.osso('gig3', b, (0, 0, z)); esfera(g, q, (0, 0, z), 150, PLAN['gigante'], 32, 18); an[q] = {"rotation": [0, f"{L}*3", 0]}; q = g.osso('gig4', b, (0, 0, z)); [coroa(g, q, (0, 0, z), a, c, t) for a, c, t in ((185, 214, 'anel_a'), (220, 252, 'anel_b'), (258, 282, 'anel_a'))]; an[q] = {"rotation": [0, f"{L}*-5", 0]}
    o = lugar('azu', -9, -62); z = -800; q = g.osso('azu2', o, (0, 0, z), (0, 0, 20)); r = g.osso('azu3', q, (0, 0, z)); esfera(g, r, (0, 0, z), 92, PLAN['azul'], 28, 16); an[r] = {"rotation": [0, f"{L}*5", 0]}; m = g.osso('lua', q, (0, 0, z)); esfera(g, m, (165, 0, z), 20, PLAN['gelo'], 14, 8); an[m] = {"rotation": [0, f"{L}*14", 0]}
    o = lugar('lav', 14, 172); z = -820; q = g.osso('lav2', o, (0, 0, z)); esfera(g, q, (0, 0, z), 84, PLAN['lava'], 24, 14); an[q] = {"rotation": [8, f"{L}*-6", 0]}
    o = lugar('gel', -38, -140); z = -800; q = g.osso('gel2', o, (0, 0, z)); esfera(g, q, (0, 0, z), 108, PLAN['gelo'], 26, 14); an[q] = {"rotation": [-12, f"{L}*4", 0]}
    # buraco negro: esfera sem luz, disco girando rapido e o anel de luz em volta
    o = lugar('bur', -12, 104); z = -800; esfera(g, o, (0, 0, z), 58, (*AMOS['preto'], 31, 31), 20, 12); b = g.osso('dis0', o, (0, 0, z), (-16, 0, 14)); q = g.osso('dis', b, (0, 0, z)); prato(g, q, (0, 0, z), 230, GAL['disco'], True); an[q] = {"rotation": [0, f"{L}*26", 0]}; h = g.osso('halo', o, (0, 0, z + 1)); an[h] = {"rotation": [0, 0, f"{L}*-34"], "scale": f"1+math.sin({L}*60)*0.03"}; prato(g, h, (0, 0, z + 30), 176, GAL['disco'])
    for i, (s, a, m, v) in enumerate(((-46, 78, 170, 3), (-6, -14, 120, -4), (22, -104, 150, 3), (-62, -50, 100, 5), (30, 40, 110, -3))): o = lugar(f'gal{i}', s, a); q0 = g.osso(f'gal{i}i', o, (0, 0, -900), (28 * (1 if i % 2 else -1), 22, 0)); q = g.osso(f'gal{i}g', q0, (0, 0, -900)); prato(g, q, (0, 0, -900), m, GAL['espiral']); an[q] = {"rotation": [0, 0, f"{L}*{v}"]}
    R = random.Random(4)
    for k in range(4):      # cinturao de asteroides
        q = g.osso(f'cin{k}', 'raiz', (0, 0, 0), (7 + k * 2, 0, 5 - k * 3)); an[q] = {"rotation": [0, f"{L}*{(1.6, 1.1, 2.1, .8)[k]}", 0]}
        for i in range(22): a = R.random() * math.tau; d = 560 + R.random() * 160; s = 3 + R.random() ** 2 * 15; g.centro(q, (math.cos(a) * d, R.uniform(-34, 34), math.sin(a) * d), (s, s * R.uniform(.6, 1), s * R.uniform(.7, 1.2)), R.choice(('rocha', 'rocha2')), rot=(R.random() * 90, R.random() * 90, 0))
    for i in range(9):      # estrelas cadentes: cada uma risca o ceu de tempos em tempos
        o = lugar(f'cad{i}', R.uniform(-70, 10), i * 40 + R.uniform(-12, 12)); q0 = g.osso(f'cad{i}i', o, (0, 0, -860), (0, 0, R.uniform(-50, 50))); q = g.osso(f'cad{i}q', q0, (0, 0, -860)); p = 7 + i * 1.3; t = f"math.mod({L}+{r3(i * 2.7)},{r3(p)})"; g.cubo(q, (-70, -1.2, -860), (70, 2.4, 2.4), ('branco', 'azul', 'rosa')[i % 3]); g.centro(q, (0, 0, -859), (7, 7, 7), 'luz', rot=(45, 45, 0)); an[q] = {"position": [f"{t}*620-300", 0, 0], "scale": f"{t}<1?math.sin({t}*180):0"}
    return g, an
def portal():
    """porta de estrelas: moldura de ouro e cosmos, tres galaxias girando dentro e pedras em volta"""
    g = _geo('portal_estelar', 10, 2); an = {}; ab = f"math.min(1,{L}*1.6)"; an['raiz'] = {"scale": [f"math.max(0.001,{ab}+math.sin({ab}*180)*0.2)", f"math.max(0.001,{ab}+math.sin({ab}*180)*0.2)", 1]}; c = (0, 25, 0); n = 28; P = lambda i, k=0: (math.cos(i / n * math.tau) * (17 + k), 25 + math.sin(i / n * math.tau) * (24 + k), 0)
    for i in range(n): g.cano('raiz', P(i), P(i + 1), 1.7, 1.7, 'cosmos', 7); g.cano('raiz', P(i, 2), P(i + 1, 2), .6, .6, 'ouro', 5); g.cano('raiz', P(i, -1.7), P(i + 1, -1.7), .45, .45, 'luz', 5)
    for i in range(0, n, 4): a = i / n * 360; g.centro('raiz', P(i, 3), (3.4, 3.4, 3.4), 'ouro', rot=(0, 0, a + 45)); g.centro('raiz', P(i, 3), (1.8, 1.8, 4.6), ('azul', 'rosa', 'roxo')[i // 4 % 3], rot=(0, 0, a + 45))
    for k, (r, v, zz, t) in enumerate(((1, 60, 0, 'espiral'), (.92, -90, -.7, 'disco'), (.72, 150, -1.4, 'espiral'))): e = g.osso(f'ova{k}', 'raiz', c); an[e] = {"scale": [.72 * r, r, 1]}; q = g.osso(f'gira{k}', e, c); prato(g, q, (0, 25, zz), 24, GAL[t]); an[q] = {"rotation": [0, 0, f"{L}*{v}"]}
    f = g.osso('fundo', 'raiz', c); Q, U = g.canos.setdefault(f, ([], [])); x, y = AMOS['cosmos']
    for i in range(n): a, b = P(i, -2), P(i + 1, -2); [(Q.append([q[0], q[1], q[2], q[2]]), U.append([(x + 16, y + 16), (x + 2, y + 30), (x + 30, y + 30), (x + 30, y + 30)])) for q in (((0, 25, .6), (a[0], a[1], .6), (b[0], b[1], .6)), ((0, 25, .5), (b[0], b[1], .5), (a[0], a[1], .5)))]
    for i in range(10): o = g.osso(f'ped{i}', 'raiz', c); a = i * 36; g.centro(o, (math.cos(math.radians(a)) * 24, 25 + math.sin(math.radians(a)) * 31, (i % 3 - 1) * 5), (1.4 + i % 3,) * 3, ('rocha', 'luz', 'rocha2')[i % 3], rot=(a, a * 2, 0)); an[o] = {"rotation": [0, 0, f"{L}*{12 if i % 2 else -9}"], "position": [0, f"math.sin({L}*{70 + i * 9}+{a})*1.6", f"math.cos({L}*{50 + i * 7})*2"]}
    return g, an
def buraco():
    g = _geo('buraco_negro', 26, 0); an = {'raiz': {"scale": f"math.max(0.001,math.min(1,{L}*1.4))"}}; esfera(g, 'raiz', (0, 0, 0), 12, (*AMOS['preto'], 31, 31), 20, 12); b = g.osso('d0', 'raiz', (0, 0, 0), (14, 0, 10)); q = g.osso('d', b, (0, 0, 0)); prato(g, q, (0, 0, 0), 46, GAL['disco'], True); an[q] = {"rotation": [0, f"{L}*220", 0]}; q = g.osso('h', 'raiz', (0, 0, 0)); prato(g, q, (0, 0, 0), 27, GAL['disco']); an[q] = {"rotation": [0, 0, f"{L}*-160"]}
    q = g.osso('p', 'raiz', (0, 0, 0)); an[q] = {"rotation": [0, f"{L}*300", 0]}; [g.centro(q, (math.cos(i) * (26 + i % 5 * 5), (i % 3 - 1) * 4, math.sin(i) * (26 + i % 5 * 5)), (2 + i % 3,) * 3, 'rocha', rot=(i * 30, i * 50, 0)) for i in range(14)]; return g, an
def planeta_cai():
    """o planeta que ele derruba"""
    g = _geo('planeta_cai', 40, 0); an = {'raiz': {"scale": f"math.max(0.001,math.min(1,{L}*1.6))"}}; q = g.osso('b', 'raiz', (0, 0, 0)); esfera(g, q, (0, 0, 0), 60, PLAN['lava'], 28, 16); an[q] = {"rotation": [f"{L}*30", f"{L}*70", 0]}; r = g.osso('r', 'raiz', (0, 0, 0), (16, 0, 20)); coroa(g, r, (0, 0, 0), 76, 92, 'anel_b'); coroa(g, r, (0, 0, 0), 96, 104, 'anel_a'); an[r] = {"rotation": [0, f"{L}*-90", 0]}; return g, an
def lua():
    g = _geo('lua_ceifa', 40, 0); an = {'raiz': {"scale": f"math.max(0.001,math.min(1,{L}*1.2))"}}; q = g.osso('b', 'raiz', (0, 0, 0)); esfera(g, q, (0, 0, 0), 60, PLAN['gelo'], 28, 16); an[q] = {"rotation": [0, f"{L}*12", 0]}; r = g.osso('r', 'raiz', (0, 0, 0), (76, 0, 0)); coroa(g, r, (0, 0, 0), 66, 70, 'azul'); coroa(g, r, (0, 0, 0), 76, 77.5, 'branco'); an[r] = {"rotation": [0, f"{L}*40", 0]}; return g, an
def estrela():
    g = _geo('estrela', 5, 2); an = {}; q = g.osso('b', 'raiz', (0, 0, 0)); an[q] = {"rotation": [f"{L}*300", f"{L}*420", 0], "scale": f"1+math.sin({L}*900)*0.12"}; [g.centro(q, (0, 0, 0), s, t, rot=r) for s, t, r in (((2.2, 2.2, 2.2), 'luz', (45, 45, 0)), ((5.4, 1.2, 1.2), 'branco', (0, 0, 0)), ((1.2, 5.4, 1.2), 'branco', (0, 0, 0)), ((1.2, 1.2, 5.4), 'branco', (0, 0, 0)), ((13, .45, .45), 'branco', (0, 0, 0)), ((.45, 13, .45), 'azul', (0, 0, 0)), ((.45, .45, 13), 'branco', (0, 0, 0)), ((7, .4, .4), 'rosa', (0, 45, 45)), ((7, .4, .4), 'azul', (0, -45, 45)))]; return g, an
def tudo(): return dict(estrela=estrela(), lua_ceifa=lua(), espaco_astros=astros(), portal_estelar=portal(), buraco_negro=buraco(), planeta_cai=planeta_cai())
