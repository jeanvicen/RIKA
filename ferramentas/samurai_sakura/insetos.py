"""Os insetos: borboletas roxas (uma, bando e a imperial, que da para montar), vespas, besouro e louva-a-deus gigantes."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from geo import *
L = 'q.life_time'; M = 'q.modified_distance_moved'
TILES = {'asa_roxa', 'asa_roxa2', 'asa_vespa'}
def telas(A):
    """asas pintadas em 4x e reduzidas: raiz no canto de cima, a esquerda; a ponta vai para a direita"""
    T, Z = 32, 8
    def asa(pts, nervos, manchas, c0, c1, borda):
        im = Image.new('RGBA', (T * Z, T * Z), (0, 0, 0, 0)); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(x * Z, y * Z) for x, y in pts], fill=255); m = np.array(m) > 0; yy, xx = np.mgrid[0:T * Z, 0:T * Z] / Z; r = np.clip(np.hypot(xx, yy - pts[0][1]) / 30, 0, 1)[..., None]
        a = np.zeros((T * Z, T * Z, 4), 'uint8'); a[..., :3] = np.array(c0) * (1 - r) + np.array(c1) * r; a[..., 3] = m * 255; im = Image.fromarray(a); d = ImageDraw.Draw(im); d.line([(x * Z, y * Z) for x, y in pts + pts[:1]], fill=borda, width=int(2.6 * Z))
        for n in nervos: d.line([(pts[0][0] * Z, pts[0][1] * Z), (n[0] * Z, n[1] * Z)], fill=borda, width=int(.7 * Z))
        for x, y, q, c in manchas: d.ellipse([(x - q) * Z, (y - q) * Z, (x + q) * Z, (y + q) * Z], fill=c)
        b = np.array(im); b[..., 3] *= m; im = Image.fromarray(b).resize((T, T), Image.BOX); b = np.array(im); b[..., 3] = np.where(b[..., 3] > 110, 255, 0); return Image.fromarray(b)
    A.por('asa_roxa', asa([(0, 22), (4, 12), (14, 3), (25, 0), (31, 3), (30, 11), (25, 19), (16, 26), (6, 28)], [(26, 3), (28, 10), (22, 19), (12, 26)], [(25, 5, 1.7, '#ffe9ff'), (27, 10, 1.4, '#ffd0ff'), (23, 15, 1.3, '#ffe9ff'), (15, 11, 3, '#ff9df6'), (15, 11, 1.4, '#ffffff')], (246, 178, 255), (122, 40, 214), '#2a0d4a'))
    A.por('asa_roxa2', asa([(0, 6), (8, 1), (18, 1), (25, 7), (24, 15), (18, 20), (17, 30), (12, 22), (4, 17)], [(22, 6), (22, 14), (15, 24), (7, 17)], [(19, 8, 2.4, '#ff9df6'), (19, 8, 1.1, '#ffffff'), (15, 16, 1.4, '#ffe9ff')], (255, 196, 250), (150, 52, 226), '#2a0d4a'))
    A.por('asa_vespa', asa([(0, 18), (12, 8), (26, 7), (31, 13), (24, 20), (10, 23)], [(28, 11), (24, 18), (14, 21)], [], (232, 244, 255), (176, 206, 240), '#6f86a8'))
    def liso(c, brilho, seed, faixas=None):
        R = np.random.default_rng(seed); yy, xx = np.mgrid[0:T, 0:T]; k = np.exp(-((xx - 11) / 6.) ** 2)[..., None]; a = np.array(c) * (1 - k * .6) + np.array(brilho) * k * .6 + R.normal(0, 4, (T, T, 1))
        if faixas: a = np.where(((yy // 8) % 2 == 1)[..., None], np.array(faixas) + R.normal(0, 4, (T, T, 1)), a)
        return Image.fromarray(np.dstack([a.clip(0, 255), np.full((T, T), 255)]).astype('uint8'), 'RGBA')
    R = np.random.default_rng(41); L_ = Image.new('RGB', (T * 4, T * 4), '#f4ecd0'); d = ImageDraw.Draw(L_)
    for _ in range(26):
        x, y, q = R.integers(0, 128), R.integers(0, 128), R.integers(4, 20); [(d.ellipse([x + i - q, y + j - q, x + i + q, y + j + q], fill='#d9cfae', outline='#fffbe8', width=2)) for i in (-128, 0, 128) for j in (-128, 0, 128)]
    A.por('face_lua', L_.resize((T, T), Image.BOX).convert('RGBA')); yy, xx = np.mgrid[0:T, 0:T]; k = (np.abs(((xx + yy) % 16) - 8) / 8)[..., None]; g_ = np.array((150, 205, 240)) * (1 - k) + np.array((244, 253, 255)) * k; A.por('gelo', Image.fromarray(np.dstack([g_, np.full((T, T), 235)]).astype('uint8'), 'RGBA'))
    A.por('casco_roxo', liso((58, 22, 92), (206, 130, 255), 1)); A.por('casco_escuro', liso((24, 14, 38), (110, 78, 150), 2)); A.por('listra_vespa', liso((250, 190, 40), (255, 244, 170), 3, (34, 22, 30))); A.por('casco_verde', liso((70, 150, 74), (206, 255, 170), 4)); A.por('casco_claro', liso((150, 208, 112), (240, 255, 200), 5)); A.por('veludo', liso((44, 26, 64), (124, 86, 160), 6))
def _asa(g, o, c, lado, larg, comp, tile, dz=0., dy=0.):
    """folha deitada: raiz no corpo, ponta para fora"""
    x, y, z = c; X, Y = g.pos[g.troca.get(tile, tile)]; q = [(x, y + dy, z + dz - comp / 2), (x + lado * larg, y + dy, z + dz - comp / 2), (x + lado * larg, y + dy, z + dz + comp / 2), (x, y + dy, z + dz + comp / 2)]; uv = [(X + .3, Y + .3), (X + 31.7, Y + .3), (X + 31.7, Y + 31.7), (X + .3, Y + 31.7)]; Q, U = g.canos.setdefault(o, ([], [])); Q += [q, q[::-1]]; U += [uv, uv[::-1]]
def borboleta(g, an, pre, pai, c, k, vel=1000, fase=0, brilho=True, fina=8):
    """corpo peludo, antenas e quatro asas que batem com atraso entre a de cima e a de baixo"""
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda dx, dy, dz: (x + dx * k, y + dy * k, z + dz * k); S = f"math.sin({L}*{vel}+{fase})"; S2 = f"math.sin({L}*{vel}+{fase - 40})"
    for a, b, r0, r1, t in ((-2.2, -.9, .42, .6, 'veludo'), (-.9, .7, .6, .5, 'veludo'), (.7, 3.4, .42, .12, 'casco_roxo')): g.cano(o, P(0, 0, a), P(0, -.1 if b > 1 else 0, b), r0 * k, r1 * k, t, fina)
    g.fecha(o, P(0, 0, -2.2), (0, 0, -1), .42 * k, 'veludo', fina)
    for s in (-1, 1):
        g.haste(o, P(s * .2, .2, -2.5), P(s * 1.1, 1.5, -4.2), .12 * k, 'casco_escuro'); g.centro(o, P(s * 1.15, 1.55, -4.3), (.3 * k,) * 3, 'luz_borboleta'); g.centro(o, P(s * .36, .1, -2.5), (.24 * k, .3 * k, .3 * k), 'luz_borboleta')
        a = g.osso(f"{pre}a{'e' if s > 0 else 'd'}", o, P(s * .3, .3, -.6)); b = g.osso(f"{pre}b{'e' if s > 0 else 'd'}", o, P(s * .3, .2, .4)); _asa(g, a, P(s * .3, .3, -1.9), s, 5.4 * k, 5.2 * k, 'asa_roxa'); _asa(g, b, P(s * .3, .2, 1.7), s, 4.4 * k, 4.6 * k, 'asa_roxa2'); an[a] = {"rotation": [f"{S}*6", 0, f"{s}*(16+{S}*56)"]}; an[b] = {"rotation": [f"{S2}*-5", 0, f"{s}*(10+{S2}*50)"]}
    an[o] = {"position": [0, f"{S}*{r3(-.5 * k)}", 0], "rotation": [f"-10+math.sin({L}*130+{fase})*9", 0, f"math.sin({L}*90+{fase})*10"]}; return o
def voando(g, an, n, r0, r1, h0, h1, tam, seed, tipo=None):
    """bando em volta do centro: cada um na sua orbita, subindo e descendo, sempre olhando para onde vai"""
    R = random.Random(seed)
    for i in range(n):
        r, h, lado = R.uniform(r0, r1), R.uniform(h0, h1), R.choice((-1, 1)); v = lado * R.uniform(50, 92); o = g.osso(f'v{i}', 'raiz', (0, 0, 0)); an[o] = {"rotation": [0, f"{L}*{v:.0f}+{i * 137}", 0], "position": [f"math.sin({L}*{R.uniform(40, 80):.0f}+{i * 50})*3", f"math.sin({L}*{R.uniform(70, 130):.0f}+{i * 47})*{r3(h1 * .14)}", 0]}
        c = g.osso(f'w{i}', o, (0, h, -r), (0, -90 if v > 0 else 90, 0)); (tipo or borboleta)(g, an, f'b{i}', c, (0, h, -r), tam * R.uniform(.7, 1.25), vel=int(R.uniform(800, 1250)), fase=i * 71, fina=5)
def vespa(g, an, pre, pai, c, k, vel=2600, fase=0, brilho=True, fina=6):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda dx, dy, dz: (x + dx * k, y + dy * k, z + dz * k)
    for a, b, r0, r1, t, h0, h1 in ((-2, -.6, .5, .75, 'veludo', 0, 0), (-.6, .4, .75, .25, 'veludo', 0, 0), (.4, 1.6, .25, .85, 'listra_vespa', 0, -.2), (1.6, 3.6, .85, .3, 'listra_vespa', -.2, -.9), (3.6, 4.6, .16, .02, 'casco_escuro', -.9, -1.5)): g.cano(o, P(0, h0, a), P(0, h1, b), r0 * k, r1 * k, t, fina)
    g.fecha(o, P(0, 0, -2), (0, -.2, -1), .5 * k, 'listra_vespa', fina)
    for s in (-1, 1): g.centro(o, P(s * .45, .15, -2.2), (.3 * k, .5 * k, .5 * k), 'luz_rubra'); g.haste(o, P(s * .2, .4, -2.4), P(s * .7, 1, -3.4), .1 * k, 'casco_escuro'); a = g.osso(f"{pre}a{'e' if s > 0 else 'd'}", o, P(s * .4, .7, -.4)); _asa(g, a, P(s * .4, .7, .2), s, 4.6 * k, 2.4 * k, 'asa_vespa'); an[a] = {"rotation": [0, f"{s}*-20", f"{s}*(14+math.sin({L}*{vel}+{fase})*44)"]}
    an[o] = {"rotation": [f"-8+math.sin({L}*170+{fase})*8", 0, f"math.sin({L}*140+{fase})*12"]}; return o
def tudo(pos):
    F = {}
    def novo(n, l=6, a=6, o=1): g = Geo(n, pos, l, a, o); g.osso('raiz'); an = {}; F[n] = (g, an); return g, an
    g, an = novo('borboleta', 3, 3); borboleta(g, an, 'x', 'raiz', (0, 4, 0), 1.25)
    g, an = novo('vespa', 3, 3); vespa(g, an, 'x', 'raiz', (0, 4, 0), 1.1)
    g, an = novo('enxame_roxo', 9, 7, 1.4); voando(g, an, 16, 14, 34, 4, 40, 1.1, 5)
    g, an = novo('enxame_vespas', 9, 7, 1.4); voando(g, an, 14, 12, 34, 6, 40, 1., 9, vespa)
    g, an = novo('borboletas_roxas', 16, 10, 3); voando(g, an, 13, 26, 90, 8, 80, 2.2, 21)
    # a rosacea de asas atras dele: a suprema das borboletas
    g, an = novo('asas_imperiais', 14, 12, 3); c = (0, 24, 6)
    for i, (t, larg, comp, base, abre) in enumerate((('asa_roxa', 62, 54, 24, 1), ('asa_roxa2', 46, 48, -26, .8))):
        for s in (-1, 1): o = g.osso(f'g{i}{s + 1}', 'raiz', c, (-74, 0, 0)); _asa(g, o, (c[0], c[1], c[2] + (-14 if i == 0 else 20)), s, larg, comp, t); an[o] = {"rotation": [0, 0, f"{s}*({base * .4}+math.sin({L}*190-{i * 40})*22*{abre})"], "scale": f"math.min(1,{L}*3+0.01)"}
    # lua inteira com crateras e dois aros; modo 1 e a lua apagada, miolo do buraco negro
    g, an = novo('lua_cheia', 12, 12, 0); g.osso('gira', 'raiz', (0, 0, 0)); an['gira'] = {"rotation": [f"{L}*7", f"{L}*16", 0]}
    for nome, tile, cond in (('clara', 'face_lua', "q.property('njsakura:modo')==0"), ('escura', 'casco_escuro', "q.property('njsakura:modo')==1")):
        o = g.osso(nome, 'gira', (0, 0, 0)); an[o] = {"scale": f"{cond}?math.min(1,{L}*1.4+0.02):0"}; n = 10
        for i in range(n): a, b = -math.pi / 2 + math.pi * i / n, -math.pi / 2 + math.pi * (i + 1) / n; g.cano(o, (0, math.sin(a) * 62, 0), (0, math.sin(b) * 62, 0), max(.4, math.cos(a) * 62), max(.4, math.cos(b) * 62), tile, 18, v0=i % 2 * .5, v1=i % 2 * .5 + .5)
    for i in range(2): o = g.osso(f'aro{i}', 'raiz', (0, 0, 0), (24 - i * 60, 0, 20)); g.centro(o, (0, 0, 0), (176 + i * 30, .02, 176 + i * 30), 'aro_ouro'); an[o] = {"rotation": [0, f"{L}*{60 - i * 130}", 0]}
    # lotus de gelo: brota do chao em tres coroas
    g, an = novo('lotus_gelo', 6, 5); R = random.Random(3)
    for c, (n, r, h, ang) in enumerate(((5, 2, 26, 8), (7, 5, 20, 26), (9, 8, 13, 46))):
        for i in range(n):
            o = g.osso(f'c{c}{i}', 'raiz', (0, 0, 0), (0, i * 360 / n + c * 19, 0)); p = g.osso(f'p{c}{i}', o, (0, 0, -r), (-ang, 0, 0)); k = h * R.uniform(.75, 1.15); g.cano(p, (0, -1, -r), (0, k * .55, -r), 1.5, 2.2, 'gelo', 5); g.cano(p, (0, k * .55, -r), (0, k, -r), 2.2, .1, 'gelo', 5); an[p] = {"scale": f"math.clamp(({L}-{c * .06 + i * .01:.2f})*9,0.01,1)*(1+0.18*math.max(0,math.cos({L}*620))*(1-math.min(1,{L}*2)))"}
    # reflexo dele: samurai de luz com chapeu e katana, quatro golpes diferentes (modo)
    g, an = novo('vulto', 4, 4); V = lambda *v: '+'.join(f"(q.property('njsakura:modo')=={i}?{x}:0)" for i, x in enumerate(v)); B = f"math.sin({L}*300)"; g.osso('corpo', 'raiz', (0, 12, 0)); g.cano('corpo', (0, 12, 0), (0, 18, 0), 3.4, 3.2, 'luz_branca', 9, ey=.62); g.cano('corpo', (0, 18, 0), (0, 24, 0), 3.2, 4.4, 'petalas_claras', 9, ey=.56); an['corpo'] = {"rotation": [f"12+{B}*3", f"{V(-30, 34, 0, 60)}+{B}*8", 0]}
    h = g.osso('cabeca', 'corpo', (0, 24, 0)); g.cano(h, (0, 24, 0), (0, 31, 0), 2.6, 3.2, 'luz_branca', 9); g.cano(h, (0, 30, 0), (0, 34, 0), 8.6, .6, 'petalas_claras', 14)
    for s_, m in ((-1, 'd'), (1, 'e')):
        a = g.osso('braco_' + m, 'corpo', (s_ * 5, 23, 0)); g.cano(a, (s_ * 5, 23.4, 0), (s_ * 5.6, 12, 0), 1.7, 2.3, 'petalas_claras', 8); an[a] = {"rotation": [f"{V(-120, -70, -160, -40) if s_ < 0 else V(-60, -100, -150, 20)}+{B}*30", 0, f"{s_ * -14}+{B}*{s_ * 12}"]}; p = g.osso('perna_' + m, 'raiz', (s_ * 2, 12, 0)); g.cano(p, (s_ * 2, 12.4, 0), (s_ * 2.4, 0, 0), 2.2, 2.9, 'luz_branca', 8); an[p] = {"rotation": [f"{s_}*(26+{B}*14)", 0, s_ * 4]}
    k = g.osso('arma', 'braco_d', (-5.6, 12, 0), (78, 0, 0)); [g.cano(k, (-5.6, 12 + i * 5 - 3, -i * i * .16), (-5.6, 17 + i * 5 - 3, -(i + 1) ** 2 * .16), .7 if i else .9, .7 - (i == 5) * .6, 'luz_rosa' if i else 'ouro', 5, ex=.35) for i in range(6)]
    return F
# ---------- os gigantes ----------
def _perna(g, an, i, pai, raiz, fora, frente, comp, esp, t, vel=62):
    """perna de inseto em tres pedacos; os trios alternam o passo"""
    s = 1 if raiz[0] > 0 else -1; j = (raiz[0] + s * fora * .45, raiz[1] + comp * .34, raiz[2] + frente * .4); k = (raiz[0] + s * fora, comp * .04 + .6, raiz[2] + frente); a = g.osso(f'perna{i}', pai, raiz); b = g.osso(f'canela{i}', a, j)
    g.cano(a, raiz, j, esp * .7, esp * .55, t, 7); g.cano(b, j, k, esp * .55, esp * .2, t, 7); g.haste(b, k, (k[0] + s * 1.2, .1, k[2] - 1.4), esp * .3, 'casco_escuro'); f = 0 if i in (0, 3, 4) else 180
    an[a] = {"rotation": [0, f"math.sin({M}*{vel}+{f})*{s * 17}", f"{s}*math.max(0,math.cos({M}*{vel}+{f}))*14*math.min(q.modified_move_speed*3,1)"]}; an[b] = {"rotation": [0, 0, f"math.sin({L}*60+{i * 50})*1.5"]}
def besouro(pos):
    """besouro-rinoceronte colossal: carapaca brilhante, chifre em forquilha, asas por baixo"""
    g = Geo('besouro', pos, 7, 4, 1); an = {}; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 11, 0)); an['corpo'] = {"position": [0, f"math.sin({L}*70)*.3+math.abs(math.sin({M}*62))*.7", 0], "rotation": [f"math.sin({L}*70)*1.2", 0, f"math.sin({M}*62)*1.6"]}
    for a, b, r0, r1 in ((-7, -3, 6.2, 8), (-3, 4, 8, 8.6), (4, 11, 8.6, 6), (11, 15, 6, 1.6)): g.cano('corpo', (0, 11, a), (0, 11 - (b > 11) * 1.4, b), r0, r1, 'casco_escuro', 12, ey=.62, barriga='veludo')
    for s, n in ((-1, 'd'), (1, 'e')):   # elitros: abrem um tico quando ele corre
        e = g.osso('elitro_' + n, 'corpo', (s * 2, 15, -4)); [g.cano(e, (s * 3.8, 13.4 + h0, a), (s * 3.8 * k1, 13.4 + h1, b), r0, r1, 'casco_roxo', 10, ey=.74) for a, b, r0, r1, h0, h1, k1 in ((-5, 2, 4.4, 5.4, 0, .6, 1), (2, 9, 5.4, 4.2, .6, 0, .94), (9, 14, 4.2, 1, 0, -2, .6))]; an[e] = {"rotation": [f"-math.min(q.modified_move_speed,1)*7-math.abs(math.sin({L}*40))*1.2", f"{s}*math.min(q.modified_move_speed,1)*9", 0]}
    t = g.osso('torax', 'corpo', (0, 11.4, -6)); [g.cano(t, (0, 11.4, a), (0, 11.4, b), r0, r1, 'casco_roxo', 12, ey=.66) for a, b, r0, r1 in ((-6, -9, 8, 7.2), (-9, -12, 7.2, 4.4))]; h = g.osso('cabeca', t, (0, 10.6, -12)); g.cano(h, (0, 10.6, -11.4), (0, 9.8, -15), 4.2, 2.8, 'casco_escuro', 9, ey=.7); g.fecha(h, (0, 9.8, -15), (0, -.2, -1), 2.6, 'casco_escuro', 9)
    ant = (0, 11, -14.6)
    for q, r0, r1 in (((0, 14, -18.6), 1.7, 1.3), ((0, 18.6, -21.6), 1.3, 1.1), ((0, 23, -22.4), 1.1, .9)): g.cano(h, ant, q, r0, r1, 'casco_roxo', 8); ant = q
    for s in (-1, 1): g.cano(h, ant, (s * 3.4, 26.4, -21), .8, .3, 'casco_roxo', 7); g.centro(h, (s * 2.9, 10.6, -14), (1.2, 1.4, 1.4), 'luz_borboleta'); g.haste(h, (s * 1.6, 9, -15.4), (s * 4, 7.6, -18), .5, 'casco_escuro'); g.cano(t, (s * 3.4, 15, -10), (s * 4.6, 18.6, -13), 1, .2, 'casco_roxo', 7)
    an[h] = {"rotation": [f"math.sin({L}*50)*4-math.sin(math.clamp(v.attack_time,0,1)*180)*42", f"math.sin({L}*37)*5", 0]}; an[t] = {"rotation": [f"math.sin({L}*50-30)*2-math.sin(math.clamp(v.attack_time,0,1)*180)*8", 0, 0]}
    [_perna(g, an, i, 'corpo', (s * 6, 9, z), 8, f, 13, 1.6, 'casco_escuro') for i, (s, z, f) in enumerate(((-1, -7, -5), (1, -7, -5), (-1, 0, 0), (1, 0, 0), (-1, 7, 6), (1, 7, 6)))]; return g, an
def louva(pos):
    """louva-a-deus gigante: torax comprido, foices dobradas que estalam no ataque"""
    g = Geo('louva', pos, 7, 6, 1.6); an = {}; K = "math.sin(math.clamp(v.attack_time,0,1)*180)"; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 15, 2)); an['corpo'] = {"position": [0, f"math.sin({L}*66)*.5", 0], "rotation": [f"math.sin({L}*66)*1.5", 0, f"math.sin({L}*41)*2"]}
    [g.cano('corpo', (0, y0, a), (0, y1, b), r0, r1, 'casco_claro', 10, ex=.86, barriga='casco_verde') for a, b, r0, r1, y0, y1 in ((0, 6, 2.2, 4, 16, 15.4), (6, 13, 4, 3.4, 15.4, 14), (13, 19, 3.4, .8, 14, 14.6))]
    for s, n in ((-1, 'd'), (1, 'e')): e = g.osso('asa_' + n, 'corpo', (s * 1.6, 18, 1)); [g.cano(e, (s * 1.7, 18.4, a), (s * 1.7, 18.4 - (b > 10) * 1.2, b), r0, r1, 'casco_verde', 8, ey=.32) for a, b, r0, r1 in ((0, 8, 1.8, 2.5), (8, 20, 2.5, .6))]; an[e] = {"rotation": [f"-{K}*14", f"{s}*({K}*26+math.sin({L}*50)*1.5)", 0]}
    t = g.osso('torax', 'corpo', (0, 16, 1)); [g.cano(t, a, b, r0, r1, 'casco_verde', 9) for a, b, r0, r1 in (((0, 16, 1), (0, 21, -4), 2, 1.5), ((0, 21, -4), (0, 27, -8), 1.5, 1.9))]; an[t] = {"rotation": [f"math.sin({L}*58)*3+{K}*20", f"math.sin({L}*33)*5", 0]}
    h = g.osso('cabeca', t, (0, 27.5, -8.4)); g.cano(h, (0, 29, -8.6), (0, 26, -11.4), 2.9, .7, 'casco_verde', 9, ex=1.25); g.fecha(h, (0, 29, -8.6), (0, 1, .5), 2.6, 'casco_verde', 9); an[h] = {"rotation": [f"math.sin({L}*47)*7", f"math.sin({L}*29)*22", f"math.sin({L}*38)*10"]}
    for s in (-1, 1): g.centro(h, (s * 3, 29.4, -9.4), (1.8, 2.6, 2.2), 'luz_jade', rot=(0, 0, s * -24)); g.haste(h, (s * 1, 31, -9.6), (s * 3.6, 37, -14), .24, 'casco_escuro')
    for s, n in ((-1, 'd'), (1, 'e')):   # as foices
        a = g.osso('braco_' + n, t, (s * 1.7, 24.6, -7)); b = g.osso('foice_' + n, a, (s * 3.6, 18, -14)); c = g.osso('gume_' + n, b, (s * 3.8, 28, -18.4)); g.cano(a, (s * 1.7, 24.6, -7), (s * 3.6, 18, -14), .9, 1, 'casco_verde', 7); g.cano(b, (s * 3.6, 18, -14), (s * 3.8, 28, -18.4), 1, 1.5, 'casco_claro', 7, ex=.6); [g.haste(b, (s * 3.7, 19.4 + i * 1.7, -14.8 - i * .74), (s * 3.7, 19.6 + i * 1.7, -13.2 - i * .74), .34, 'dente') for i in range(5)]
        ant = (s * 3.8, 28, -18.4)
        for q, r0, r1 in (((s * 3.8, 24, -21), 1, .8), ((s * 3.8, 19, -21.6), .8, .5), ((s * 3.8, 15.4, -20), .5, .06)): g.cano(c, ant, q, r0, r1, 'casco_verde', 7, ex=.5); ant = q
        f = 0 if s < 0 else 60; an[a] = {"rotation": [f"math.sin({L}*52+{f})*5-{K}*46", f"{s}*{K}*-12", 0]}; an[b] = {"rotation": [f"math.sin({L}*52+{f - 40})*4-{K}*34", 0, 0]}; an[c] = {"rotation": [f"math.sin({L}*52+{f - 70})*6-{K}*76", 0, 0]}
    [_perna(g, an, i, 'corpo', (s * 2, 15, z), 9, f, 17, 1, 'casco_verde', 54) for i, (s, z, f) in enumerate(((-1, 1, -5), (1, 1, -5), (-1, 5, 7), (1, 5, 7)))]; return g, an
def imperial(pos):
    """a Borboleta Imperial: asas de cinco blocos que dobram no meio, po de luz e rabos compridos"""
    g = Geo('borboleta_imperial', pos, 13, 7, 1); an = {}; g.osso('raiz'); S = f"math.sin({L}*250)"; S2 = f"math.sin({L}*250-50)"; g.osso('corpo', 'raiz', (0, 12, 0)); an['corpo'] = {"position": [0, f"{S}*-2.4", 0], "rotation": [f"math.clamp(q.vertical_speed*-3,-24,24)+{S}*2", 0, "math.clamp(q.yaw_speed*-0.2,-20,20)"]}
    [g.cano('corpo', (0, y0, a), (0, y1, b), r0, r1, t, 12) for a, b, r0, r1, t, y0, y1 in ((-9, -4, 2.6, 4, 'veludo', 12.6, 12.4), (-4, 3, 4, 3.4, 'veludo', 12.4, 12), (3, 10, 3, 2.6, 'casco_roxo', 12, 11.4), (10, 18, 2.6, .5, 'casco_roxo', 11.4, 10))]
    h = g.osso('cabeca', 'corpo', (0, 13, -9)); g.fecha(h, (0, 13, -9), (0, 0, -1), 3, 'veludo', 12); an[h] = {"rotation": [f"math.sin({L}*40)*5", f"math.sin({L}*31)*8", 0]}
    for s in (-1, 1):
        g.centro(h, (s * 2.1, 13.4, -10.8), (1.6, 2.2, 2.2), 'luz_borboleta'); ant = (s * 1, 15.4, -10.6)
        for q in ((s * 3, 20, -14), (s * 5.4, 23, -18.6), (s * 6.4, 23.4, -20.6)): g.cano(h, ant, q, .3, .24, 'casco_escuro', 6); ant = q
        g.centro(h, ant, (1.3,) * 3, 'luz_borboleta')
        n = 'e' if s > 0 else 'd'; a = g.osso('asa_' + n, 'corpo', (s * 2, 14, -3)); _asa(g, a, (s * 2, 14, -10), s, 46, 40, 'asa_roxa'); b = g.osso('asab_' + n, 'corpo', (s * 2, 13.6, 3)); _asa(g, b, (s * 2, 13.6, 13), s, 36, 36, 'asa_roxa2'); an[a] = {"rotation": [f"{S2}*8", f"{s}*{S2}*4", f"{s}*(14+{S}*40)"]}; an[b] = {"rotation": [f"{S}*-8", 0, f"{s}*(8+{S2}*34)"]}
        for i in range(3): ant_ = (s * 3, 10, -6 + i * 4); p = g.osso(f'pata{i}{n}', 'corpo', ant_); g.cano(p, ant_, (s * 6, 6.6, -5 + i * 4.6), .5, .2, 'casco_escuro', 6); an[p] = {"rotation": [f"math.sin({L}*90+{i * 60})*9", 0, 0]}
    return g, an
