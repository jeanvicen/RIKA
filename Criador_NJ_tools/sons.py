"""Sons do Criador da Existência, todos sintetizados com numpy e gravados em OGG pelo ffmpeg."""
import json, os, subprocess, tempfile, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RP = os.path.dirname(AQUI) + "/Criador_NJ_RP"; SR = 32000; TAU = 2 * np.pi; R = np.random.default_rng(15)
t_ = lambda d: np.arange(int(SR * d)) / SR; env = lambda t, a, k: np.minimum(t / max(a, 1e-4), 1) * np.exp(-t * k); rui = lambda t: R.uniform(-1, 1, len(t)); sino = lambda t, d, p=.6: np.sin(np.pi * np.clip(t / d, 0, 1)) ** p
def filtro(x, lo=0, hi=None):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** 4)
    if lo: g /= np.sqrt(1 + (lo / f) ** 4)
    return np.fft.irfft(F * g, len(x))
def osc(f, t, forma="sen"): p = np.cumsum(np.broadcast_to(f, t.shape)) / SR; return np.sin(TAU * p) if forma == "sen" else 2 * (p % 1) - 1 if forma == "serra" else 2 * abs(2 * (p % 1) - 1) - 1
def reverb(x, d=1., m=.35, hi=3500): n = int(SR * d); k = np.arange(n) / SR; ir = filtro(R.uniform(-1, 1, n), 120, hi) * np.exp(-k * 5 / d); ir /= np.sqrt((ir ** 2).sum()); M = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, M) * np.fft.rfft(ir, M), M) * m; y[:len(x)] += x * (1 - m); return y
def sinos(fs, d, passo, k=4): t = t_(d); return sum(osc(f, t) * env(np.maximum(t - i * passo, 0), .003, k) * (t > i * passo) + .4 * osc(f * 2.76, t) * env(np.maximum(t - i * passo, 0), .002, k * 2) * (t > i * passo) for i, f in enumerate(fs))
def coral(notas, d, vib=5):   # vozes: serra com formantes de "ah"
    t = t_(d); x = sum(osc(f * (1 + dv) * (1 + .006 * np.sin(TAU * (vib + dv * 90) * t + f)), t, "serra") for f in notas for dv in (-.005, 0, .006)); F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = sum(a * np.exp(-((f - c) / w) ** 2) for c, w, a in ((730, 130, 1), (1090, 150, .6), (2440, 250, .25), (200, 160, .5))); return np.fft.irfft(F * g, len(x)) / len(notas)
def bomba(d, tom=1.): t = t_(d); return np.tanh((osc((110 * np.exp(-t * 6) + 28) * tom, t) * env(t, .002, 2.6) * 1.6 + filtro(rui(t), 500, 7000) * env(t, .001, 22) + filtro(rui(t), 30, 700) * env(t, .005, 2.2) * 2.6) * 1.8)
S = {}
t = t_(1.5); S["voz"] = reverb(np.tanh(coral((73.4, 110, 146.8), 1.5) * sino(t, 1.5, .5) * 2.4 + osc(36.7, t) * env(t, .02, 2.5) * .8), 1.6, .45)
S["impacto"] = reverb(bomba(2.6), 1.8, .35, 2200); t = t_(1.9); S["tempo"] = reverb(osc(900 * np.exp(-t * 1.5) + 90, t, "tri") * sino(t, 1.9) * .5 + sinos((523, 784, 1047), 1.9, .18, 3) * .35, 1.2, .4)
t = t_(1.8); S["para"] = reverb(np.tanh(sum((t > k) * env(np.maximum(t - k, 0), .001, 40) * osc(1900, t) for k in np.cumsum(np.geomspace(.05, .34, 9))) * .7 + osc(700 * np.exp(-t * 3) + 40, t) * env(t, .01, 1.6) * .8 + (t > 1.25) * osc(55, t) * env(np.maximum(t - 1.25, 0), .002, 5) * 1.5), 1.6, .4)
t = t_(.12); S["tique"] = filtro(rui(t), 1800, 7000) * env(t, .0005, 70) + osc(2300, t) * env(t, .0005, 60) * .6; x = S["impacto"][:int(SR * 1.6)]; t = t_(2); S["volta"] = reverb(np.tanh((sinos((1568, 1175, 784, 587), 2, .25, 3)[::-1] * .5 + filtro(rui(t), 300, 2600) * (t / 2) ** 2 * .9 + osc(120 + 500 * (t / 2) ** 2, t, "tri") * .3 * (t / 2))), 1, .35)
t = t_(1.3); S["energia"] = reverb(np.tanh((osc(1500 * np.exp(-t * 4) + 120, t, "serra") * .5 + osc(760 * np.exp(-t * 3) + 60, t) + filtro(rui(t), 300, 5000) * .8) * env(t, .004, 2.8) * 1.9), 1, .35); t = t_(3.2); u = t / 3.2; S["carrega"] = reverb(np.tanh((osc(50 + 520 * u ** 2.5, t, "serra") * .4 + osc(75 + 780 * u ** 2.5, t) * .5 + filtro(rui(t), 200, 5000) * u ** 2 * .7) * u * (1 + .4 * np.sin(TAU * (6 + 20 * u) * t)) * 1.6), .8, .3)
t = t_(1.2); S["apaga"] = reverb(filtro(rui(t), 400, 9000) * (t / 1.2) ** 2.4 * (t < 1.1) * 1.3 + osc(600 * np.exp(-t * 3), t) * (t / 1.2) * .5, .5, .25); t = t_(2.6); S["gravidade"] = reverb(np.tanh((osc(46 + 8 * np.sin(TAU * 3 * t), t, "serra") * .5 + osc(31, t) * 1.2 + filtro(rui(t), 25, 200) * 2) * sino(t, 2.6, .5) * 1.6), 1, .3, 1200)
t = t_(6.5); S["vazio"] = np.tanh((osc(40 + 6 * np.sin(TAU * .7 * t), t, "serra") * .35 + osc(62 + 30 * (t / 6.5) ** 2, t) * .7 + filtro(rui(t), 60, 900) * (1 + .5 * np.sin(TAU * 2.2 * t)) * 1.1) * sino(t, 6.5, .4) * 1.4)
t = t_(1.4); S["quebra"] = reverb(filtro(rui(t) * (R.random(len(t)) > .97) * 5, 1200, 12000) * env(t, .001, 3.5) + sinos((2093, 2960, 3520, 4186, 2489), 1.4, .04, 7) * .35 + np.pad(bomba(.5, 1.6) * .6, (0, len(t) - int(SR * .5))), .9, .35); S["barreira"] = reverb(sinos((392, 587, 784, 1175), 1.6, .07, 2.6) * .4 + osc(98, t_(1.6), "tri") * sino(t_(1.6), 1.6) * .5, 1.2, .4); t = t_(.5); S["escudo"] = reverb(osc(880 * np.exp(-t * 2), t, "tri") * env(t, .001, 9) + osc(1320, t) * env(t, .001, 12) * .5 + filtro(rui(t), 1000, 6000) * env(t, .001, 40) * .6, .4, .3)
acorde = [(73.4, 146.8, 220, 293.7), (87.3, 174.6, 220, 349.2), (98, 196, 246.9, 392), (110, 220, 277.2, 440, 554.4)]; v = []
for i, n in enumerate(acorde): d = 1.9 if i < 3 else 2.6; t = t_(d); v.append(coral(n, d) * np.minimum(t / .25, 1) * np.minimum((d - t) / .3, 1) * (.7 + .15 * i))
c = np.concatenate(v); t = np.arange(len(c)) / SR; S["coro"] = reverb(np.tanh(c * 2.2 + osc(36.7, t) * .25 * sino(t, t[-1]) + sinos((587, 880, 1175, 1760), t[-1] + .1, 1.9, 1.2)[:len(c)] * .16), 2.4, .5, 4200)
t = t_(1.6); S["raio"] = reverb(np.tanh(filtro(rui(t), 1300, 11000) * env(t, .0006, 13) * 2.6 + filtro(rui(t), 30, 420) * env(t, .015, 2.6) * 2.8 + osc(2400 * np.exp(-t * 30) + 60, t, "serra") * env(t, .001, 10) * .6), 1.2, .3); S["cria"] = reverb(sinos((294, 440, 587, 880, 1175, 1760), 2, .09, 2.4) * .32 + coral((293.7, 440, 587.3), 2) * sino(t_(2), 2) * .9, 1.4, .45)
t = t_(1.3); S["portal"] = reverb(np.tanh(osc(180 + 160 * np.sin(TAU * 2.2 * t), t) * sino(t, 1.3) + filtro(rui(t), 250, 2200) * sino(t, 1.3, 1.5) * 1.1 + osc(90, t, "tri") * sino(t, 1.3) * .6), 1, .45); t = t_(.6); S["salto"] = reverb(osc(260 + 1900 * (t / .6) ** 2, t) * env(t, .01, 4) * .6 + filtro(rui(t), 1200, 8000) * env(t, .005, 9) * .9, .7, .4)
t = t_(1.9); S["olho"] = reverb(coral((196, 293.7, 440), 1.9, 3.5) * sino(t, 1.9) * 1.4 + osc(1760 + 30 * np.sin(TAU * 6 * t), t) * sino(t, 1.9, 2) * .18, 1.5, .5); t = t_(2.6); S["leviata"] = reverb(np.tanh((osc((68 + 60 * np.sin(np.pi * t / 2.6) + 7 * np.sin(TAU * 19 * t)), t, "serra") * .8 + osc(210 + 190 * np.sin(np.pi * t / 2.6) ** 2, t) * .5 + filtro(rui(t), 80, 1200) * .8) * sino(t, 2.6, .5) * 1.8), 2, .45, 2600)
t = t_(1.6); S["morte"] = reverb(np.tanh(coral((98, 103.8, 146.8), 1.6, 7) * sino(t, 1.6) * 1.8 + osc(240 * np.exp(-t * 1.6), t, "tri") * env(t, .01, 2) * .6), 1.4, .5, 1800); S["devolve"] = reverb(sinos((440, 554, 659, 880, 1109, 1319), 2.2, .12, 2) * .3 + coral((220, 277.2, 329.6, 440), 2.2) * sino(t_(2.2), 2.2) * 1.1, 1.6, .5); t = t_(2); S["ilusao"] = reverb((sinos((622, 740, 932, 1109), 2, .2, 2)[::-1] + sinos((622, 740, 932, 1109), 2, .2, 2)) * .25 + coral((155.6, 185, 233), 2, 2) * sino(t, 2) * .9, 1.8, .55)
os.makedirs(RP + "/sounds/criador", exist_ok=True); D = {}
LONGE = {"impacto": 120, "coro": 120, "raio": 96, "vazio": 64, "leviata": 80, "voz": 64}
for n, x in S.items():
    x = x / (abs(x).max() + 1e-9) * .92; x[-400:] *= np.linspace(1, 0, 400); w = tempfile.mktemp(".wav")
    with wave.open(w, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", f"{RP}/sounds/criador/{n}.ogg"], check=True); os.remove(w)
    D[f"criador.{n}"] = {"category": "player", "min_distance": 8, "max_distance": LONGE.get(n, 48), "sounds": [{"name": f"sounds/criador/{n}", "volume": 1, "load_on_low_memory": True}]}
json.dump({"format_version": "1.14.0", "sound_definitions": D}, open(RP + "/sounds/sound_definitions.json", "w"), indent=1); print(len(D), "sons")
