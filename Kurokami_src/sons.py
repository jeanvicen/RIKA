"""KUROKAMI - trilha sonora sintetizada do zero (numpy -> ogg mono)."""
import json, os, subprocess
import numpy as np

SR = 32000
NS = 'kurokami'
r = np.random.default_rng(77)


def t(d): return np.arange(int(d * SR)) / SR
def ruido(d): return r.uniform(-1, 1, int(d * SR))


def filtro(x, lo, hi, var=None):
    """Passa-banda por FFT em blocos; lo/hi podem ser vetores (varredura)."""
    n = 1024; h = n // 4; w = np.hanning(n)
    x = np.concatenate([np.zeros(n), x, np.zeros(n)])
    out = np.zeros(len(x)); q = (len(x) - n) // h
    f = np.fft.rfftfreq(n, 1 / SR)
    lo = np.interp(np.linspace(0, 1, q), np.linspace(0, 1, np.size(lo)), np.atleast_1d(lo)); hi = np.interp(np.linspace(0, 1, q), np.linspace(0, 1, np.size(hi)), np.atleast_1d(hi))
    for i in range(q):
        X = np.fft.rfft(x[i * h:i * h + n] * w)
        g = 1 / (1 + (np.maximum(lo[i], 1) / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi[i]) ** 6)
        out[i * h:i * h + n] += np.fft.irfft(X * g) * w
    return out[n:-n] / 1.5


def tom(d, fs, forma='sin'):
    x = t(d); f = np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, np.size(fs)), np.atleast_1d(fs))
    p = np.cumsum(f) / SR
    return np.sin(2 * np.pi * p) if forma == 'sin' else 2 * (p % 1) - 1


def env(d, pts):
    x = np.linspace(0, d, int(d * SR)); return np.interp(x, [p[0] for p in pts], [p[1] for p in pts])


def dec(d, k): return np.exp(-t(d) * k)


def rev(x, d=1.6, mix=.35, k=3.2):
    ir = r.normal(0, 1, int(d * SR)) * dec(d, k); ir = filtro(ir, 150, 5200); ir /= np.sqrt((ir ** 2).sum())
    n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    z = np.zeros(n); z[:len(x)] = x
    return z * (1 - mix) + y * mix


def soma(*ps):
    n = max(int(a * SR) + len(x) for a, x in ps); y = np.zeros(n)
    for a, x in ps: y[int(a * SR):int(a * SR) + len(x)] += x
    return y


def caber(x, d):
    n = int(d * SR); return np.pad(x, (0, max(0, n - len(x))))[:n]


def sat(x, g=1.5): return np.tanh(x * g)


def metal(d, base, k=7):
    return sum(np.sin(2 * np.pi * base * m * t(d) + r.uniform(0, 6)) * dec(d, k * (1 + i * .5)) / (i + 1.3) for i, m in enumerate((1, 1.48, 2.03, 2.76, 3.61, 5.13)))


def boom(d, f0=70, f1=26, k=2.6): return tom(d, [f0, f1, f1 * .8]) * dec(d, k) + filtro(ruido(d), 20, [900, 160, 70]) * dec(d, k * 1.3) * 1.6


def coro(d, notas):
    x = np.zeros(int(d * SR))
    for n in notas:
        for dt in (-.006, 0, .007): x += tom(d, n * (1 + dt), 'saw')
    return filtro(x, 160, 1500) * .22


def sons():
    S = {}
    for i, (a, b) in enumerate(((900, 5200), (700, 4300), (1200, 6800))):
        d = .34
        S[f'corte{i + 1}'] = rev(filtro(ruido(d), [a, b, a * .6], [a * 3, b * 1.8, a * 2]) * env(d, [(0, 0), (.06, 1), (d, 0)]) * 2.2 + metal(d, 1500 + i * 260, 12) * .22, .7, .2, 7)
    S['carga'] = filtro(ruido(1.7), [200, 2400], [600, 6400]) * env(1.7, [(0, 0), (1.5, .7), (1.7, 0)]) + tom(1.7, [70, 330], 'saw') * env(1.7, [(0, 0), (1.5, .28), (1.7, 0)]) + tom(1.7, [220, 1320]) * env(1.7, [(0, 0), (1.5, .25), (1.7, 0)])
    S['nivel'] = rev(metal(.5, 880, 8) * .7, .8, .3, 6)
    S['fenda'] = rev(sat(soma((0, filtro(ruido(.9), [3000, 500], [9000, 1800]) * env(.9, [(0, 0), (.03, 1), (.9, 0)]) * (.6 + .4 * np.sign(tom(.9, [38, 90])))), (.02, boom(1.8, 90, 28, 2)), (0, metal(1.2, 420, 4) * .4)), 1.6), 2.2, .4, 2)
    S['explosao'] = rev(sat(soma((0, boom(2.4, 96, 24, 1.9) * 1.5), (0, filtro(ruido(.35), 800, 9000) * dec(.35, 14)), (.05, metal(1.5, 240, 3) * .35)), 1.8), 2.6, .35, 1.8)
    S['raio'] = rev(sat(filtro(ruido(1), [5000, 300], [12000, 900]) * dec(1, 5) * (1 + .8 * np.sign(filtro(ruido(1), 10, 70))) + boom(1, 80, 30, 4), 2), 2.4, .4, 2)
    riser = lambda d, f: filtro(ruido(d), [100, 3800], [400, 9500]) * env(d, [(0, 0), (d * .96, 1), (d, 0)]) + tom(d, [f, f * 8]) * env(d, [(0, 0), (d * .96, .35), (d, 0)])
    # roxo vazio: atracao (fita ao contrario), repulsao (estalo) e fusao
    S['azul'] = rev(filtro(ruido(1.1), [2600, 160], [7000, 700]) * env(1.1, [(0, 0), (.8, 1), (1.05, .2), (1.1, 0)]) + tom(1.1, [520, 74]) * env(1.1, [(0, 0), (.2, .7), (1.1, 0)]), 1.4, .35, 3)
    S['vermelho'] = rev(sat(soma((0, tom(.22, [90, 1500]) * env(.22, [(0, 0), (.2, .8), (.22, 0)])), (.2, boom(1.3, 150, 40, 3.6) * 1.4), (.2, filtro(ruido(.5), 900, 8000) * dec(.5, 11))), 1.7), 1.6, .3, 3)
    S['roxo'] = rev(sat(soma((0, riser(.9, 70) * .8), (.9, boom(2.6, 74, 20, 1.6) * 1.7), (.9, coro(2.2, (55, 82.5, 110)) * dec(2.2, 1.4) * 2.2), (.9, metal(1.8, 146, 2) * .5)), 1.7), 2.8, .4, 1.6)
    # gelo
    S['gelo'] = rev(soma(*[(r.uniform(0, .3), metal(.6, r.uniform(1500, 3900), 8) * r.uniform(.2, .5)) for _ in range(12)], (0, filtro(ruido(.5), 2500, 11000) * dec(.5, 8) * .8)), 1.4, .35, 3.4)
    S['quebra'] = rev(sat(soma(*[(r.uniform(0, .4) ** 1.4, metal(.35, r.uniform(1200, 4600), 13) * r.uniform(.2, .6)) for _ in range(26)], (0, filtro(ruido(.4), 1800, 9000) * dec(.4, 12))), 1.3), 1.2, .25, 4)
    # fogo
    chamas = lambda d: filtro(ruido(d), 90, 900) * (.7 + .5 * filtro(ruido(d), 3, 16) * 6)
    S['arco'] = sat(chamas(1.9) * env(1.9, [(0, 0), (.3, .8), (1.7, 1), (1.9, 0)]) + tom(1.9, [58, 190], 'saw') * env(1.9, [(0, 0), (1.7, .22), (1.9, 0)]) + np.sign(tom(1.9, [16, 44])) * filtro(ruido(1.9), 900, 3600) * env(1.9, [(0, 0), (1.6, .18), (1.9, 0)]), 1.3)
    S['fogo'] = rev(sat(soma((0, filtro(ruido(1.1), [260, 1800, 300], [1400, 7000, 1200]) * env(1.1, [(0, 0), (.06, 1), (1.1, 0)]) * 1.6), (0, boom(1, 130, 40, 4)), (0, chamas(1.6) * dec(1.6, 1.8))), 1.6), 1.8, .3, 2.6)
    # atomico: pulso que cresce, silencio e fim do mundo
    S['atomico'] = sat(soma(*[(i * .5, boom(.5, 60 + i * 5, 34, 7) * (.5 + i * .07)) for i in range(8)], (0, coro(4.4, (41.2, 61.7, 82.4)) * env(4.4, [(0, 0), (3.6, 1.6), (4.4, 0)])), (0, tom(4.4, [180, 1500]) * env(4.4, [(0, 0), (4.1, .22), (4.4, 0)]))), 1.3)
    S['cataclismo'] = rev(sat(soma((0, tom(.5, [2400, 2350]) * env(.5, [(0, 0), (.02, .35), (.5, 0)])), (.5, boom(4.6, 84, 18, .9) * 2), (.6, filtro(ruido(3.6), [3000, 200], [9000, 700]) * dec(3.6, 1.4)), (.75, coro(4, (51.9, 77.8, 103.8)) * dec(4, .9) * 2)), 1.8), 3, .4, 1.4)
    S['estrela'] = rev(coro(2.4, (261.6, 329.6, 392, 523.2)) * env(2.4, [(0, 0), (1.8, .7), (2.4, 0)]) + tom(2.4, [300, 1800]) * env(2.4, [(0, 0), (2.1, .3), (2.4, 0)]) + filtro(ruido(2.4), [500, 5000], [2000, 12000]) * env(2.4, [(0, 0), (2.2, .4), (2.4, 0)]), 1.6, .35, 3)
    S['portao'] = rev(sat(soma((0, tom(1.4, [52, 70, 58], 'saw') * .22 * env(1.4, [(0, 0), (.2, 1), (1.4, 0)])), (0, filtro(ruido(1.4), 50, 360) * env(1.4, [(0, 0), (.3, .7), (1.4, 0)])), (.9, coro(3.4, (261.6, 392, 523.2, 659.3, 784)) * env(3.4, [(0, 0), (.7, 1.1), (3.4, 0)])), (.9, metal(2.6, 523, 1.8) * .3)), 1.2), 3, .45, 1.6)
    S['luz'] = rev(sat(tom(.7, [2100, 240]) * dec(.7, 5) * .7 + filtro(ruido(.7), [6000, 700], [13000, 2400]) * dec(.7, 7) + boom(.7, 140, 50, 7) * .7, 1.4), 1.3, .3, 3.6)
    S['lamina'] = rev(sat(soma((0, filtro(ruido(.3), [6000, 900], [11000, 2500]) * env(.3, [(0, 0), (.27, .8), (.3, 0)])), (.28, boom(1.1, 120, 34, 4) * 1.4), (.28, metal(1, 610, 5) * .7)), 1.6), 1.4, .3, 3.4)
    S['espada'] = rev(metal(1.1, 740, 4) * .6 + filtro(ruido(1.1), [2500, 8000], [6000, 14000]) * env(1.1, [(0, 0), (.12, .5), (1.1, 0)]), 1.1, .3, 4)
    # gravidade e terra
    S['gravidade'] = sat(tom(3, [34, 52], 'saw') * .3 * env(3, [(0, 0), (.4, 1), (3, 0)]) + filtro(ruido(3), 40, 260) * env(3, [(0, 0), (.6, 1), (3, 0)]) * 1.3 + caber(soma(*[(r.uniform(.1, 2.5), boom(.3, r.uniform(100, 180), 50, 14) * .6) for _ in range(14)]), 3), 1.4)
    S['rocha'] = rev(sat(soma(*[(r.uniform(0, .5) ** 1.3, boom(.4, r.uniform(110, 220), 50, 10) * r.uniform(.4, 1)) for _ in range(12)], (0, filtro(ruido(.7), 120, 1800) * dec(.7, 6))), 1.6), 1.1, .25, 4)
    S['broca'] = sat(tom(2.2, [46, 120, 96], 'saw') * .3 * (.6 + .4 * np.sign(tom(2.2, [18, 46, 40]))) * env(2.2, [(0, 0), (.2, 1), (2, 1), (2.2, 0)]) + filtro(ruido(2.2), [100, 500], [900, 3200]) * (.6 + .4 * tom(2.2, [20, 52])) * env(2.2, [(0, 0), (.2, 1), (2, .9), (2.2, 0)]), 1.6)
    S['asas'] = rev(filtro(ruido(.6), [140, 700, 160], [700, 2600, 600]) * env(.6, [(0, 0), (.2, 1), (.6, 0)]) + boom(.6, 90, 50, 9) * .4, .6, .2, 6)
    S['caminho'] = rev(soma((0, coro(1.8, (196, 293.7, 392)) * env(1.8, [(0, 0), (.5, .9), (1.8, 0)])), (0, tom(1.4, [160, 1200]) * env(1.4, [(0, 0), (1.2, .4), (1.4, 0)])), *[(.1 * i, metal(.6, 520 * 1.122 ** (i * 2), 7) * .3) for i in range(8)]), 1.8, .4, 2.6)
    # dominios
    S['dominio_abre'] = rev(sat(soma((0, riser(1.2, 55)), (0, coro(3.4, (65.4, 98, 130.8, 155.6)) * env(3.4, [(0, 0), (1.2, 1), (3.4, 0)]) * 1.5), (1.2, boom(2.6, 80, 22, 1.4) * 1.8), (1.2, metal(2.4, 196, 1.6) * .6)), 1.5), 2.6, .4, 1.7)
    d = 9
    lp = coro(d, (65.4, 98, 116.5)) * (.75 + .25 * tom(d, 1 / 3)) + filtro(ruido(d), 60, 320) * .8 + sum(np.pad(metal(1.6, f, 3) * .1, (int(a * SR), int(d * SR) - int(a * SR) - int(1.6 * SR))) for a, f in ((1, 620), (3.4, 830), (6.1, 554)))
    c = int(.8 * SR); lp[:c] = lp[:c] * np.linspace(0, 1, c) + lp[-c:] * np.linspace(1, 0, c); S['dominio_loop'] = lp[:-c]
    vidro = soma(*[(r.uniform(0, .9) ** 1.6, metal(.5, r.uniform(1400, 4200), 9) * r.uniform(.15, .5)) for _ in range(34)])
    S['dominio_fim'] = rev(sat(soma((0, vidro), (0, boom(1.6, 80, 30, 2.6)), (0, filtro(ruido(.7), 2500, 9000) * dec(.7, 7))), 1.3), 2.2, .35, 2.2)
    S['menu'] = rev(metal(.22, 660, 14) * .5 + metal(.22, 990, 16) * .3, .5, .25, 8)
    return S


# nome -> (volume, alcance em blocos)
ALC = {'corte': (.9, 32), 'explosao': (1, 96), 'fenda': (1, 96), 'raio': (1, 96), 'vermelho': (1, 64), 'roxo': (1, 128), 'fogo': (1, 80), 'atomico': (1, 128), 'cataclismo': (1, 200), 'estrela': (.9, 80), 'portao': (1, 128), 'luz': (.8, 64), 'lamina': (1, 64), 'dominio_abre': (1, 96), 'dominio_fim': (1, 96), 'rocha': (1, 64), 'broca': (1, 64)}


def gerar(rp):
    p = f'{rp}/sounds/{NS}'; os.makedirs(p, exist_ok=True); dfs = {}
    for n, x in sons().items():
        x = np.asarray(x, float); x = x - x.mean()
        if n != 'dominio_loop':
            f = min(len(x), int(.02 * SR)); x[-f:] *= np.linspace(1, 0, f)
            lim = np.nonzero(np.abs(x) > .002 * np.abs(x).max())[0][-1] + 1; x = x[:lim]
        x = x / np.abs(x).max() * .89
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '3', f'{p}/{n}.ogg'], input=(x * 32767).astype('<i2').tobytes(), check=True)
        k = 'corte' if n.startswith('corte') else n
        vol, dist = ALC.get(k, (.9, 40))
        d = dfs.setdefault(f'{NS}.{k}', {'category': 'player', 'min_distance': round(dist / 6, 1), 'max_distance': float(dist), 'sounds': []})
        d['sounds'].append({'name': f'sounds/{NS}/{n}', 'volume': vol, **({'stream': True} if len(x) > SR * 6 else {'load_on_low_memory': True})})
    with open(f'{rp}/sounds/sound_definitions.json', 'w') as f:
        json.dump({'format_version': '1.20.20', 'sound_definitions': dfs}, f, indent=1)
    return list(dfs)
