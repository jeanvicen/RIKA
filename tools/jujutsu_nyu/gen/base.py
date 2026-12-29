"""Base do gerador do Jujutsu Nyu: caminhos, pintura procedural, atlas e modelos Bedrock."""
import json, math, os
import numpy as np
from PIL import Image

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BP = os.path.join(RAIZ, 'JujutsuNyu_BP')
RP = os.path.join(RAIZ, 'JujutsuNyu_RP')
VERSAO = [1, 0, 0]


def salvar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, separators=(',', ':'))


def salvar_img(rel, arr):
    c = os.path.join(RP, rel + '.png')
    os.makedirs(os.path.dirname(c), exist_ok=True)
    im = arr if isinstance(arr, Image.Image) else Image.fromarray(np.clip(arr, 0, 255).astype('uint8'), 'RGBA')
    im.save(c, optimize=True)


def cor(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# ------------------------------------------------------------------ ruído
def ruido(h, w, esc, rng, wrap=False):
    gh, gw = max(2, int(h / esc) + 2), max(2, int(w / esc) + 2)
    g = rng.random((gh, gw))
    if wrap:
        g[:, -1] = g[:, 0]
    y = np.linspace(0, gh - 1.001, h); x = np.linspace(0, gw - 1.001, w)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[yi][:, xi]; b = g[yi][:, xi + 1]; c = g[yi + 1][:, xi]; d = g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fractal(h, w, esc, rng, oit=4, wrap=False):
    t = np.zeros((h, w)); amp = 1; s = 0
    for _ in range(oit):
        t += amp * ruido(h, w, max(1, esc), rng, wrap); s += amp; amp *= .5; esc /= 2
    return t / s


FACE_LUZ = {'up': 1.1, 'north': 1.0, 'south': .95, 'east': .92, 'west': .92, 'down': .74}
BRILHO = 14  # alfa baixo = pixel que emite luz no material entity_emissive_alpha


def pintar(mat, w, h, face, rng):
    """mat = (estilo, cor1, cor2, extra). Devolve RGBA float."""
    est, c1 = mat[0], cor(mat[1])
    c2 = cor(mat[2]) if len(mat) > 2 and mat[2] else c1 * .6
    ex = mat[3] if len(mat) > 3 else {}
    Y, X = np.mgrid[0:h, 0:w]
    v = (Y + .5) / h; u = (X + .5) / w
    n = fractal(h, w, max(2, min(w, h) / 2), rng)
    fino = rng.random((h, w))
    a = np.full((h, w), 255.)
    mix = None
    if est == 'liso':
        mix = .15 + .35 * v + .2 * (n - .5)
    elif est == 'pelo':
        fio = ruido(h, w * 1, 1.2, rng) if h < 4 else np.repeat(ruido(max(2, h // 4), w, 1, rng), 4, 0)
        fio = np.resize(fio, (h, w)) if fio.shape != (h, w) else fio
        mix = .1 + .4 * v + .45 * (fio - .5) + .25 * (n - .5)
    elif est == 'madeira':
        veio = np.sin((u * w * 1.1 + 3 * n) * 1.7) * .5 + .5
        mix = .15 + .45 * veio * n + .3 * fino * .5 + .2 * v
    elif est == 'pano':
        dobra = np.sin(u * w * .75 + 2 * n) * .5 + .5
        mix = .05 + .35 * dobra * v + .25 * v + .1 * (fino - .5)
    elif est == 'metal':
        br = np.exp(-((u - .3 - .15 * v) ** 2) / .02)
        mix = .55 - .55 * br + .25 * v + .12 * (fino - .5)
    elif est == 'osso':
        racha = (np.abs(n - .5) < .025)
        mix = .1 + .35 * v + .3 * (n - .5) + .5 * racha
    elif est == 'pedra':
        mix = .2 + .6 * n + .25 * (fino - .5) + .15 * v
    elif est == 'carne':
        veia = np.abs(n - .5) < .04
        mix = .2 + .5 * n + .35 * veia + .2 * v
    elif est == 'escama':
        s = 4
        cx = (X + (Y // s % 2) * s / 2) % s - s / 2 + .5; cy = Y % s
        mix = .15 + .6 * ((cx ** 2 + (cy - s) ** 2 * .6) < 5) * (.4 + .2 * cy / s) + .25 * v
    elif est == 'lamina':  # u = 0 fio, 1 dorso
        ham = .34 + .07 * np.sin(v * h * .55) + .05 * (n - .5)
        fio_ = u < ham
        mix = np.where(fio_, .02 + .1 * fino, .75 + .15 * (n - .5))
        mix = np.where(np.abs(u - ham) < .5 / max(w, 1), .3, mix)
        if ex.get('flip'):
            mix = mix[:, ::-1]
    elif est == 'brilho':
        mix = .1 + .8 * n * v + .1 * fino
        a[:] = BRILHO
    elif est == 'florada':  # nuvem de flores com recorte
        rgb = np.zeros((h, w, 3)); a[:] = 0
        tons = [c1, c1 * .92 + 255 * .08, c1 * .55 + c2 * .45, np.minimum(255, c1 * .5 + 140), c2]
        qtd = int(w * h / 5.5)
        for i in range(qtd):
            ang = rng.random() * 6.283; r = (rng.random() ** .6) * .5
            px, py = (.5 + math.cos(ang) * r) * w, (.5 + math.sin(ang) * r) * h
            t = tons[rng.integers(0, 5) if i > qtd * .35 else 4]
            for k in range(5):
                q = k * 1.2566 + ang
                x_, y_ = int(px + math.cos(q) * 1.15), int(py + math.sin(q) * 1.15)
                if 0 <= x_ < w and 0 <= y_ < h:
                    rgb[y_, x_] = t * (.86 + .2 * rng.random()); a[y_, x_] = 255
            x_, y_ = int(px), int(py)
            if 0 <= x_ < w and 0 <= y_ < h and i > qtd * .6:
                rgb[y_, x_] = [255, 232, 170]; a[y_, x_] = 255
        return np.dstack([rgb, a])
    elif est == 'chama':  # língua de fogo com recorte suave
        borda = np.abs(u - .5) * 2 + .45 * (n - .5)
        forma = np.clip(1.05 - v * 0 - borda - (1 - v) ** 1.6 * .8, 0, 1)
        rgb = c1 * (1 - forma[..., None]) + (c2) * forma[..., None]
        rgb = rgb + 90 * np.clip(forma - .6, 0, 1)[..., None]
        a = np.clip(forma * 2.2, 0, 1) * ex.get('a', 210)
        return np.dstack([rgb, a])
    elif est == 'img':
        im = ex['f'](w, h, rng)
        return im
    else:
        raise ValueError(est)
    mix = np.clip(mix, 0, 1)[..., None]
    rgb = c1 * (1 - mix) + c2 * mix
    if est != 'brilho':
        rgb = rgb * FACE_LUZ.get(face, 1)
        if w > 3 and h > 3 and est not in ('lamina',):
            brd = np.ones((h, w)); brd[0] *= 1.12; brd[-1] *= .8; brd[:, 0] *= .9; brd[:, -1] *= .9
            rgb = rgb * brd[..., None]
        if 'faixa' in ex:  # barrado colorido embaixo
            f = int(max(1, h * ex.get('fh', .15))); rgb[-f:] = cor(ex['faixa']) * (.85 + .3 * fino[-f:, :, None])
        if 'topo' in ex:
            f = int(max(1, h * ex.get('th', .12))); rgb[:f] = cor(ex['topo'])
        if 'gola' in ex and face == 'north':
            m = np.abs(u - .5) < (.16 * (1 - v * .9)); rgb[m] = cor(ex['gola'])
        if 'petalas' in ex:
            for _ in range(int(w * h * ex['petalas'])):
                y, x = rng.integers(0, h), rng.integers(0, w)
                for dy, dx in ((0, 0), (0, 1), (1, 0)):
                    if y + dy < h and x + dx < w:
                        rgb[y + dy, x + dx] = cor(ex.get('pc', 'ffb7d5')) * (.85 + .15 * rng.random())
        if 'runas' in ex:
            for _ in range(max(1, int(w * h * .012))):
                y, x = rng.integers(0, max(1, h - 3)), rng.integers(0, max(1, w - 2))
                for _k in range(4):
                    yy, xx = min(h - 1, y + rng.integers(0, 4)), min(w - 1, x + rng.integers(0, 3))
                    rgb[yy, xx] = cor(ex['runas']); a[yy, xx] = BRILHO
        if 'cinza' in ex:
            pass
    return np.dstack([rgb, a])


class Atlas:
    def __init__(self, larg, semente=7):
        self.w = larg; self.x = self.y = self.linha = 0
        self.buf = np.zeros((64, larg, 4)); self.rng = np.random.default_rng(semente); self.cache = {}

    def bloco(self, mat, w, h, face, chave=None):
        w, h = max(1, int(math.ceil(w))), max(1, int(math.ceil(h)))
        k = (chave, w, h, face if mat[0] not in ('florada', 'chama', 'brilho') else '') if chave else None
        if k and k in self.cache:
            return self.cache[k]
        if self.x + w > self.w:
            self.x = 0; self.y += self.linha; self.linha = 0
        while self.y + h > self.buf.shape[0]:
            self.buf = np.vstack([self.buf, np.zeros_like(self.buf)])
        img = pintar(mat, w, h, face, self.rng)
        self.buf[self.y:self.y + h, self.x:self.x + w] = img
        r = (self.x, self.y, w, h)
        self.x += w; self.linha = max(self.linha, h)
        if k:
            self.cache[k] = r
        return r

    def final(self):
        h = self.y + self.linha; p = 16
        while p < h: p *= 2
        out = np.zeros((p, self.w, 4)); out[:h] = self.buf[:h]
        return out


class Modelo:
    """Modelo Bedrock montado por código. Frente = norte (-Z)."""

    def __init__(self, nome, dens=2, larg=256, semente=7, limites=(4, 4, 2)):
        self.nome, self.dens, self.lim = nome, dens, limites
        self.ossos = {}; self.at = Atlas(larg, semente)

    def osso(self, nome, pai=None, piv=(0, 0, 0), rot=None, **kw):
        o = {'name': nome, 'pivot': [round(x, 3) for x in piv]}
        if pai: o['parent'] = pai
        if rot and any(rot): o['rotation'] = [round(x, 3) for x in rot]
        o.update(kw); self.ossos[nome] = o
        return nome

    def cubo(self, osso, orig, tam, mat, piv=None, rot=None, infl=None, faces=None, chave=None, dens=None):
        d = dens or self.dens
        sx, sy, sz = tam
        dims = {'north': (sx, sy), 'south': (sx, sy), 'east': (sz, sy), 'west': (sz, sy), 'up': (sx, sz), 'down': (sx, sz)}
        uv = {}
        for f, (a, b) in dims.items():
            if faces and f not in faces: continue
            if a <= 0 or b <= 0: continue
            m = mat[f] if isinstance(mat, dict) and f in mat else (mat['*'] if isinstance(mat, dict) else mat)
            if m is None: continue
            if m[0] == 'lamina' and f in ('west', 'south'):
                m = (m[0], m[1], m[2], {**(m[3] if len(m) > 3 else {}), 'flip': True})
            x, y, w, h = self.at.bloco(m, a * d, b * d, f, chave)
            uv[f] = {'uv': [x, y], 'uv_size': [w, h]}
        c = {'origin': [round(v, 3) for v in orig], 'size': [round(v, 3) for v in tam], 'uv': uv}
        if infl: c['inflate'] = infl
        if rot and any(rot):
            c['rotation'] = [round(x, 3) for x in rot]
            c['pivot'] = [round(x, 3) for x in (piv or [orig[i] + tam[i] / 2 for i in range(3)])]
        self.ossos[osso].setdefault('cubes', []).append(c)

    def caixa(self, osso, centro, tam, mat, **kw):
        """cubo dado pelo centro"""
        self.cubo(osso, [centro[i] - tam[i] / 2 for i in range(3)], tam, mat, **kw)

    def geo(self, ident=None, alt=None):
        return {'description': {'identifier': 'geometry.nyu.' + (ident or self.nome), 'texture_width': self.at.w,
                                'texture_height': alt, 'visible_bounds_width': self.lim[0],
                                'visible_bounds_height': self.lim[1], 'visible_bounds_offset': [0, self.lim[2], 0]},
                'bones': list(self.ossos.values())}

    def gravar(self, pasta='entity', tex=None):
        img = self.at.final()
        salvar(f'{RP}/models/{pasta}/{self.nome}.geo.json',
               {'format_version': '1.16.0', 'minecraft:geometry': [self.geo(alt=img.shape[0])]})
        salvar_img(f'textures/nyu/{tex or self.nome}', img)
        return sum(len(o.get('cubes', [])) for o in self.ossos.values())


ANIMS = {}


def anim(arquivo, nome, ossos, loop=True, dur=None, over=False, **kw):
    a = {'loop': loop, 'bones': ossos}
    if dur: a['animation_length'] = dur
    if over: a['override_previous_animation'] = True
    a.update(kw)
    ANIMS.setdefault(arquivo, {})[f'animation.nyu.{nome}'] = a


def gravar_anims():
    for arq, d in ANIMS.items():
        salvar(f'{RP}/animations/{arq}.animation.json', {'format_version': '1.10.0', 'animations': d})


def q(**k):
    """quadros-chave suaves: q(r={0:[..],.2:[..]}, p={...}, s={...})"""
    nomes = {'r': 'rotation', 'p': 'position', 's': 'scale'}
    out = {}
    for a, v in k.items():
        if isinstance(v, dict):
            out[nomes[a]] = {f'{float(t)}': ({'post': x, 'lerp_mode': 'catmullrom'} if len(v) > 2 else x) for t, x in v.items()}
        else:
            out[nomes[a]] = v
    return out
