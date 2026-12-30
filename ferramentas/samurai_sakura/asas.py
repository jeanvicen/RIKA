"""Asas gigantes: osso, penugem, penas medias e as nove penas grandes da ponta, cada uma com seu atraso.
A batida e um ciclo de verdade: desce rapido e aberta, sobe devagar e dobrada, e a onda corre do ombro ate a ultima pena."""
import math
from geo import *
L = 'q.life_time'
def ciclo(v, f, a, b=0., d=0.): return f"math.sin({L}*{v}+{r3(f)})*{r3(a)}" + (f"+math.sin({L}*{v * 2}+{r3(f + d)})*{r3(b)}" if b else '')
#         velocidade, abertura (z) por parte, varrida (y) por parte, batida z, batida y, torcao das penas
EST = dict(chao=(70, (26, -74, -34), (-34, -14, -6), (5, 6, 5), (6, 4, 4), 6),
           paira=(400, (-4, 2, 4), (-8, -4, -2), (38, 22, 24), (22, 9, 8), 20),
           plana=(110, (4, 6, 8), (-14, -6, -4), (7, 6, 9), (5, 4, 4), 7),
           mergulho=(900, (8, -34, -20), (-58, -16, -8), (2.4, 3, 3), (2, 2, 2), 9))
def gigantes(pos):
    g = Geo('asas_gigantes', pos, 18, 12, 1.8); g.osso('body', None, (0, 24, 0)); E = {k: {} for k in EST}
    for s, l in ((1, 'e'), (-1, 'd')):
        x, y, z = s * 1.8, 20.5, 2.8; pai = 'body'
        for k, (comp, sobe, esp) in enumerate(((13, 38, 1.7), (16, -14, 1.35), (13, -30, 1.))):
            b = g.osso(f'g{k}_{l}', pai, (x, y, z), (0, 0, s * sobe)); X = lambda d: x + s * d
            g.cano(b, (X(-.4), y, z), (X(comp + .4), y, z), esp, esp * .78, 'pelo_branco', 6); g.fecha(b, (X(comp), y, z), (s, 0, 0), esp * .8, 'pelo_branco', 6)
            for i in range((7, 8, 5)[k]):   # penugem que cobre o braco, dos dois lados
                px = X((i + .5) * comp / (7, 8, 5)[k]); c = 7.4 - k * .5 + (i % 2) * 1.2
                for zz in (-1.75, 1.9): g.cubo(b, (px - 2, y + 1.7 - c, z + zz + (i % 2) * .12), (4, c, 0), 'pluma_curta', rot=(0, 0, s * (10 + i * 2)), piv=(px, y + 1.4, z + zz))
            n = (5, 7, 9)[k]
            for i in range(n):
                u = (i + .5) / n; px = X(comp * (u if k < 2 else .25 + u * .75)); c = (17 + i * 1.3, 24 + i * 1., 33 - abs(i - 4) * 1.3)[k]; w = (5.4, 5.6, 5)[k]; ab = (4 + i * 2.2, 9 + i * 1.6, 10 + i * 9.4)[k]; zz = z + .5 + (i % 3) * .22
                p = g.osso(f'p{k}{i}_{l}', b, (px, y, zz), (0, 0, s * ab)); g.cubo(p, (px - w / 2, y - c, zz), (w, c + .8, 0), 'pluma' if k else 'pluma_meia', vira=s < 0)
                if k < 2 or i % 2 == 0: g.cubo(p, (px - w * .46, y - c * .62, zz - .35), (w * .92, c * .62 + .8, 0), 'pluma_meia', vira=s > 0)
                for est, (v, _, _, _, _, tor) in EST.items():
                    f = -62 - k * 30 - i * 7; E[est][p] = {"rotation": [f"{(4, -6, -16, -40)[list(EST).index(est)]}+{ciclo(v, f, tor * (.5 + .16 * k + .05 * i))}", 0, f"{s * ((-6 - i * (6.6 if k == 2 else 1.4)) if est in ('chao', 'mergulho') else 0)}+{s}*{ciclo(v, f + 30, tor * .22)}"]}
            for est, (v, za, ya, zb, yb, _) in EST.items():
                f = 60 - k * 44; E[est][b] = {"rotation": [f"{ciclo(v, f - 90, zb[k] * .18)}", f"{s * -ya[k]}-{s}*({ciclo(v, f - 70, yb[k])})", f"{s * za[k]}+{s}*({ciclo(v, f, zb[k], zb[k] * .16, 40)})"]}
            x, pai = X(comp), b
    return g, E
ABRIR = {f'g{k}_{l}': {"scale": {"0.0": [.05 if k == 0 else 1] * 3, "0.30": [.6 if k == 0 else 1] * 3, "0.55": [1.12 if k == 0 else 1] * 3, "0.80": [1] * 3}} for k in range(1) for l in 'ed'}
