"""Sons sintetizados do zero (numpy), sem nenhuma gravação."""
import numpy as np, subprocess, tempfile, wave, os
from base import *
SR = 32000; TAU = 2 * np.pi; RG = np.random.default_rng(13)
t_ = lambda d: np.arange(int(SR * d)) / SR
env = lambda t, a, k: np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) * k)
rui = lambda t: RG.uniform(-1, 1, len(t)); osc = lambda f, t: np.sin(TAU * np.cumsum(np.broadcast_to(f, t.shape)) / SR); serra = lambda f, t: 2 * ((np.cumsum(np.broadcast_to(f, t.shape)) / SR) % 1) - 1
def filtra(x, a=0, b=1e9, o=4): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt((1 + (f / b) ** o) * (1 + (a / f) ** o)), len(x))
def sala(x, d=.8, m=.3, b=3200): n = int(SR * d); ir = filtra(RG.uniform(-1, 1, n), 100, b) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N) * m; y[:len(x)] += x; return y
def junta(d, *p):
    y = np.zeros(int(SR * d))
    for x, a in p: i = int(a * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n]
    return y
def aco(d, f, brilho=1.): t = t_(d); return sum(osc(f * k, t) * np.exp(-t * (5 + i * 3)) / (i + 1.4) for i, k in enumerate((1, 1.51, 2.76, 4.07, 5.4))) * brilho
def corte(f=1., d=.5): t = t_(d); ar = filtra(rui(t), 900 * f, 9000); return ar * np.exp(-((t - .05) / .035) ** 2) * 2.4 + filtra(rui(t), 2600 * f, 12000) * env(t, .004, 16) * .8 + aco(d, 1900 * f, .35) * env(t, .004, 7)
def estrondo(d=2.6, f=1., peso=1.): t = t_(d); return np.tanh((osc((120 * np.exp(-t * 6) + 27) * f, t) * env(t, .003, 1.9) * 1.7 * peso + filtra(rui(t), 30, 700 * f) * env(t, .008, 2.2) * 3 + filtra(rui(t), 700, 7500) * env(t, .001, 18) * 1.1 + filtra(rui(t) * (RG.random(len(t)) > .985), 300, 5000) * env(t, .05, 1.6) * 3) * 1.5)
def voz(d, f0, vogal, aspero=.25):
    """Garganta (serra com tremor) passando por três formantes: uma voz grave que não é de ninguém."""
    t = t_(d); g = serra(f0 * (1 + .012 * np.sin(TAU * 27 * t) + .02 * filtra(rui(t), 0, 12) * 6), t) + .7 * serra(np.asarray(f0) * .5, t) + aspero * rui(t); y = np.zeros_like(t)
    for (c, w, a) in vogal: y += filtra(g, c - w, c + w, 6) * a
    return y
A = ((680, 130, 1), (1080, 150, .7), (2450, 260, .25)); O = ((430, 90, 1), (760, 110, .6), (2300, 220, .12)); U = ((310, 70, 1), (640, 90, .4), (2100, 200, .08))
def todos():
    s = {}; s['corte_a'] = sala(corte(1), .35, .2); s['corte_b'] = sala(corte(1.35, .42), .3, .2); s['corte_c'] = sala(junta(.8, (corte(1.1), 0), (corte(.9), .07), (corte(1.5), .13), (aco(.6, 1500, .5), .05)), .5, .25)
    t = t_(.9); s['corte_fim'] = sala(np.tanh(junta(2.4, (corte(.5, 1.2) * 2, .0), (osc(900 * np.exp(-t * 5) + 40, t) * env(t, .002, 3) * 1.5, .02), (estrondo(1.8, .8) * .8, .3), (aco(1.6, 620, .7), .03))), 1.6, .4)
    t = t_(.5); s['soco'] = np.tanh((osc(170 * np.exp(-t * 22) + 48, t) * env(t, .001, 11) * 1.8 + filtra(rui(t), 300, 3200) * env(t, .001, 34)) * 1.7); s['chute'] = sala(np.tanh(junta(1, (s['soco'] * 1.5, 0), (filtra(rui(t_(.4)), 200, 1600) * env(t_(.4), .05, 9), .0), (estrondo(.9, 1.5) * .5, .02))), .4, .2)
    t = t_(1.3); s['eclipse'] = sala(np.tanh(junta(1.8, (osc(60 + 500 * t_(.16) / .16, t_(.16)) * t_(.16) * 5, 0), (estrondo(1.4, 1.15, 1.4), .15), (filtra(rui(t) * (filtra(rui(t), 0, 45) * 12).clip(0, 1), 1500, 11000) * env(t, .01, 4) * 2.6, .16))), .9, .3)
    s['teia'] = sala(np.tanh(junta(2.4, (estrondo(1.6, .8), 0), *[(filtra(rui(t_(.12)), 500, 5000) * env(t_(.12), .001, 30) * RG.uniform(1, 2.4), x) for x in np.cumsum(RG.uniform(.02, .09, 24))])), .8, .25)
    t = t_(1.9); s['trovao'] = sala(np.tanh(filtra(rui(t), 1200, 12000) * env(t, .0008, 13) * 2.8 + filtra(rui(t), 30, 420) * env(t, .02, 1.9) * (1 + .8 * np.sin(TAU * 7 * t + 3 * np.sin(TAU * 2.3 * t))) * 3.2), 1.2, .3)
    t = t_(1.5); s['flecha_carga'] = sala(filtra(rui(t) * (1 + .6 * np.sin(TAU * 21 * t)), 120, 400 + 0) * (t / 1.5) * 3 + filtra(rui(t), 500, 2600) * (t / 1.5) ** 2 * 1.3 + osc(70 + 130 * t, t) * (t / 1.5) * .6, .6, .25); t = t_(1.2); s['flecha_solta'] = sala(np.tanh((osc(210 * np.exp(-t * 9) + 60, t) * env(t, .001, 5) + filtra(rui(t), 250, 4200) * env(t, .02, 3.4) * 2 + aco(1.2, 330, .4) * env(t, .001, 6)) * 1.4), .8, .25)
    s['explosao'] = sala(estrondo(2.2, 1.1), 1, .25); s['explosao_funda'] = sala(estrondo(4, .62, 1.6), 2, .35, 1500)
    t = t_(.7); s['carga'] = filtra(rui(t), 600, 4000) * (t / .7) ** 2 * .8 * np.exp(-np.maximum(t - .6, 0) * 40) + osc(110 + 210 * t, t) * (t / .7) * .5 * np.exp(-np.maximum(t - .6, 0) * 40); t = t_(.5); s['nivel'] = sala(aco(.5, 520, .9) + osc(110, t) * env(t, .002, 9), .5, .3)
    t = t_(1.4); s['sangue'] = sala(sum(osc(f, t) * env(np.maximum(t - i * .09, 0), .02, 3) * (t > i * .09) for i, f in enumerate((196, 294, 392, 587))) * .4 + filtra(rui(t), 300, 1300) * np.sin(np.pi * t / 1.4) ** 2 * .8, 1, .4); t = t_(1.1); s['selo'] = sala(sum(osc(f, t) * np.exp(-t * 4) for f in (155, 233, 311, 466)) * .4 + aco(1.1, 930, .3), 1, .4)
    t = t_(.55); b = lambda f: osc(f * np.exp(-t * 9) + 34, t) * env(t, .004, 12); s['batida'] = np.tanh(junta(.9, (b(70) * 1.6, 0), (b(58) * 1.1, .24)) * 1.6); t = t_(.6); s['lanca'] = sala(filtra(rui(t), 350, 3800) * np.exp(-((t - .12) / .09) ** 2) * 2.4 + aco(.6, 1150, .5) * env(t, .05, 6), .4, .25); t = t_(.35); s['esquiva'] = filtra(rui(t), 700, 6000) * np.exp(-((t - .08) / .05) ** 2) * 2
    t = t_(.9); s['roda'] = sala(filtra(rui(t_(.35)), 800, 5000) * np.sin(np.pi * t_(.35) / .35) ** 2 * .8, .3, .2) + 0; s['roda'] = junta(.8, (s['roda'], 0), (aco(.6, 740, .5), .1))
    # voz
    r = [(voz(.17 - .006 * i, np.linspace(122 - i * 7, 88 - i * 5, int(SR * (.17 - .006 * i))), A) * np.sin(np.pi * np.linspace(0, 1, int(SR * (.17 - .006 * i)))) ** .7 * (1 - .05 * i), .0 + i * .205) for i in range(8)]; s['risada'] = sala(np.tanh(junta(2.1, *r) * 3.2), 1.3, .4); t = t_(.8); s['sussurro'] = sala(filtra(rui(t), 1900, 7500) * (np.exp(-((t - .1) / .06) ** 2) + np.exp(-((t - .34) / .1) ** 2) * .8) * 1.3 + voz(.8, 74, U, .8) * np.sin(np.pi * t / .8) * 1.2, .9, .4)
    t = t_(2.4); f = np.where(t < .8, 82., np.where(t < 1.5, 92., 73.)); q = sum(voz(2.4, f * k, v, .3) * a for k, v, a in ((1, O, 1), (1.5, U, .6), (2.01, O, .35), (.5, A, .6))); s['canto'] = sala(np.tanh(q * np.clip(t * 5, 0, 1) * np.clip((2.4 - t) * 2, 0, 1) * 2), 2, .5); t = t_(1.9); s['rugido'] = sala(np.tanh((voz(1.9, 62 + 34 * np.sin(np.pi * t / 1.9), A, 1.) * 2.4 + filtra(rui(t), 60, 500) * 1.2) * np.sin(np.pi * t / 1.9) ** .5 * 1.8), 1.3, .35)
    t = t_(4.2); s['trono_abre'] = sala(np.tanh(junta(5, (estrondo(3.4, .7, 1.4), 0), (filtra(rui(t), 35, 260) * np.sin(np.pi * t / 4.2) * 3.4, .2), *[(estrondo(.8, 1.6) * .5, x) for x in (.7, 1.15, 1.6, 2.1)], (s['canto'] * .6, .9))), 2, .35, 2200); t = t_(4.6); s['trono_fundo'] = sum(osc(f * (1 + .004 * np.sin(TAU * .4 * t + f)), t) for f in (36.7, 55, 58.3, 73.4)) * np.sin(np.pi * t / 4.6) ** .5 * .35 + filtra(rui(t), 60, 380) * np.sin(np.pi * t / 4.6) * .9
    t = t_(2.6); s['trono_fecha'] = sala(np.tanh(osc(150 * np.exp(-t * 1.3) + 24, t) * env(t, .05, 1) * 1.3 + filtra(rui(t), 60, 1500) * env(t, .3, 1.5) * 1.8), 1.4, .35); return s
LONGE = {'explosao_funda', 'explosao', 'corte_fim', 'trono_abre', 'trovao', 'flecha_solta', 'trono_fecha'}
def gera():
    D = {}
    for n, x in todos().items():
        x = x - x.mean(); x = x / (abs(x).max() + 1e-9) * .92; x[-400:] *= np.linspace(1, 0, 400); p = f'{RP}/sounds/{NS}/{n}.ogg'; os.makedirs(os.path.dirname(p), exist_ok=True); w = tempfile.mktemp('.wav')
        with wave.open(w, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-map_metadata', '-1', '-fflags', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', p], check=True); os.remove(w); D[f'{NS}.{n}'] = {'category': 'player', 'min_distance': 24. if n in LONGE else 8., 'max_distance': 160. if n in LONGE else 48., 'sounds': [{'name': f'sounds/{NS}/{n}', 'volume': 1.}]}
    grava(f'{RP}/sounds/sound_definitions.json', {'format_version': '1.14.0', 'sound_definitions': D})
