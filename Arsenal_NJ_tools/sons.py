"""Sons 100% sintetizados (numpy) → OGG Vorbis via ffmpeg. Cada arma tem a sua receita: tipo + tom."""
from base import *
import numpy as np, subprocess, wave, tempfile, armas
SR = 32000; TAU = 2 * np.pi
t_ = lambda d: np.arange(int(SR * d)) / SR
env = lambda t, a, k: np.minimum(t / max(a, 1e-4), 1) * np.exp(-t * k)
R = np.random.default_rng(7)
def rui(n): return R.uniform(-1, 1, n)
def filtro(x, lo=0, hi=None, ordem=2):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * ordem))
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * ordem))
    return np.fft.irfft(F * g, len(x))
def var(f, forma="sen"):
    p = np.cumsum(f) / SR
    return np.sin(TAU * p) if forma == "sen" else 2 * (p % 1) - 1 if forma == "serra" else np.sign(np.sin(TAU * p)) if forma == "quad" else 2 * abs(2 * (p % 1) - 1) - 1
def reverb(x, d=.6, m=.3, hi=3500):
    n = int(SR * d); ir = filtro(rui(n), 120, hi) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N); y[:len(x)] += x * (1 - m) / max(m, .01); return y * m
def soma(*xs):
    n = max(len(x) + a for x, a in xs); y = np.zeros(n)
    for x, a in xs: y[a:a + len(x)] += x
    return y
def explosao(d=2.2, tom=1., corpo=1.):
    t = t_(d); sub = var((95 * np.exp(-t * 7) + 32) * tom) * env(t, .002, 3.2) * corpo; est = filtro(rui(len(t)), 700, 7000) * env(t, .001, 26); ron = filtro(rui(len(t)), 40, 900 * tom) * env(t, .006, 2.8) * 2.4; cr = filtro(rui(len(t)) * (R.random(len(t)) > .995) * 6, 400, 5000) * np.exp(-t * 2.2)
    return np.tanh((sub * 1.3 + est * .9 + ron + cr * .5) * 1.8)
def arma(tipo, k):
    if tipo == "tiro": t = t_(.2); return np.tanh(3 * (filtro(rui(len(t)), 500 * k, 6500 * k) * env(t, .0006, 38) + var(170 * k * np.exp(-t * 22) + 55) * env(t, .001, 24) + .3 * var(2300 * k + 0 * t) * env(np.maximum(t - .035, 0), .001, 110) * (t > .035)))
    if tipo == "canhao": return reverb(explosao(.9, k, 1.2), .7, .28)
    if tipo == "foguete": t = t_(1.2); return np.tanh(filtro(rui(len(t)), 180 * k, 2600 * k) * env(t, .05, 2.6) * 2.4 + var((260 + 500 * t) * k, "serra") * env(t, .03, 5) * .22 + np.pad(explosao(.35, k) * .7, (0, len(t) - int(SR * .35))))
    if tipo == "laser": t = t_(.38); f = (1900 * np.exp(-t * 9) + 240) * k; return np.tanh((var(f, "serra") * .5 + var(f * 1.507) * .6 + var(f * .5, "tri") * .5) * env(t, .002, 9) * 1.6)
    if tipo == "plasma": t = t_(.75); f = (130 + 620 * np.exp(-t * 11)) * k; return reverb(np.tanh((var(f + 40 * np.sin(TAU * 34 * t)) + .5 * var(f * 2.01, "tri") + filtro(rui(len(t)), 200, 1600) * .8) * env(t, .012, 5.5) * 1.8), .5, .3)
    if tipo == "rail": t = t_(.95); c = var((180 + 3600 * np.clip(t / .2, 0, 1) ** 2) * k) * (t < .2) * t * 2.4; s = np.maximum(t - .2, 0); return np.tanh(c + (filtro(rui(len(t)), 900, 9000) * env(s, .001, 16) * 2 + var(3100 * k * np.exp(-s * 13) + 90) * env(s, .001, 7)) * (t > .2) * 1.5)
    if tipo == "orbital": t = t_(1.7); s = np.maximum(t - .45, 0); return reverb(np.tanh(var((300 + 1700 * np.clip(t / .45, 0, 1)) * k) * (t < .45) * t + (t > .45) * (filtro(rui(len(t)), 60, 1900) * 2 + var((70 + 260 * np.exp(-s * 5)) * k, "serra") * .8) * env(s, .004, 2.7) * 1.7), .8, .35)
    if tipo == "fogo": t = t_(.55); return filtro(rui(len(t)) * (1 + .6 * np.sin(TAU * 17 * t)), 110 * k, 2100 * k) * np.sin(np.pi * t / .55) ** .6 * 1.6
    if tipo == "gelo": t = t_(.8); return reverb(sum(var(np.full_like(t, f * k)) * env(np.maximum(t - i * .035, 0), .001, 9) * (t > i * .035) for i, f in enumerate((1760, 2217, 2794, 3520, 4434))) * .35 + filtro(rui(len(t)), 3000, 12000) * env(t, .02, 8) * .7, .6, .4)
    if tipo == "eletrico": t = t_(.65); am = (filtro(rui(len(t)), 0, 60) * 9).clip(-1, 1); return np.tanh((var(np.full_like(t, 118 * k), "serra") * abs(am) * 1.6 + filtro(rui(len(t)) * (R.random(len(t)) > .93), 1400, 11000) * 2.4) * env(t, .002, 4.5) * 1.6)
    if tipo == "sonico": t = t_(.95); return reverb(np.tanh(var((520 * np.exp(-t * 5.5) + 46) * k) * (1 + .5 * np.sin(TAU * 23 * t)) * env(t, .006, 3.8) * 2.3), .6, .3)
    if tipo == "vazio": t = t_(1.4); return reverb(np.tanh((var((52 + 190 * t ** 2) * k) + .6 * var((78 + 283 * t ** 2) * k, "tri") + filtro(rui(len(t)), 50, 500) * 1.4) * np.sin(np.pi * np.clip(t / 1.4, 0, 1)) ** .7 * 1.7), .9, .45)
    if tipo == "cristal": t = t_(1.); return reverb(sum(var(np.full_like(t, f * k)) * env(np.maximum(t - i * .05, 0), .001, 5.5) * (t > i * .05) for i, f in enumerate((1046, 1318, 1568, 2093, 2637))) * .4, .9, .45)
    if tipo == "arco": t = t_(.6); return var(np.full_like(t, 196 * k) + 26 * np.exp(-t * 28), "tri") * env(t, .001, 8) + filtro(rui(len(t)), 900, 7000) * env(np.maximum(t - .02, 0), .01, 15) * .8 + var(1568 * k + 0 * t) * env(t, .001, 7) * .3
    if tipo == "disco": t = t_(.6); return np.tanh((var(np.full_like(t, 760 * k) + 70 * np.sin(TAU * 41 * t), "serra") * .6 + filtro(rui(len(t)), 2500, 11000) * .7) * (1 + .7 * np.sin(TAU * 41 * t)) * env(t, .02, 5.2))
    if tipo == "trovao": t = t_(1.9); return np.tanh(filtro(rui(len(t)), 1100, 10000) * env(t, .0006, 15) * 2.4 + filtro(rui(len(t)), 30, 380) * env(t, .02, 2) * (1 + .7 * filtro(rui(len(t)), 0, 9) * 40).clip(.2, 2) * 3)
    if tipo == "vento": t = t_(1.); return filtro(rui(len(t)), 260 * k, 1500 * k) * np.sin(np.pi * t) ** 1.4 * 2.2 + filtro(rui(len(t)), 1400, 2100) * np.sin(np.pi * t) ** 3 * 1.6
    if tipo == "rugido": t = t_(1.2); return reverb(np.tanh((var((92 + 46 * np.sin(np.pi * t / 1.2) + 13 * np.sin(TAU * 29 * t)) * k, "serra") + filtro(rui(len(t)), 90, 1100) * 1.3) * np.sin(np.pi * t / 1.2) ** .5 * 1.9), .6, .3, 2200)
    t = t_(1.5); return reverb(sum(var(f * k * (1 + .006 * np.sin(TAU * (4.6 + i * .3) * t)), "serra") for i, f in enumerate((220 + 0 * t, 261.6 + 0 * t, 329.6 + 0 * t, 440 + 0 * t))) * np.sin(np.pi * t / 1.5) ** .6 * .22, .9, .5, 1500)
def efeitos():
    s = {}; ac = lambda fs, d, p, k=4, f="sen": sum(var(np.full(int(SR * d), q * 1.), f) * env(np.maximum(t_(d) - i * p, 0), .004, k) * (t_(d) > i * p) for i, q in enumerate(fs))
    t = t_(1.3); s["travesseiro_surge"] = reverb(ac((523, 659, 784, 1047, 1319), 1.3, .07) * .4 + filtro(rui(len(t)), 500, 3000) * np.sin(np.pi * t / 1.3) ** 2 * .5, .9, .4)
    s["travesseiro_some"] = reverb(ac((1319, 1047, 784, 523), .9, .06, 6) * .4, .7, .4); t = t_(1.1); s["travesseiro_decola"] = reverb(filtro(rui(len(t)), 180, 1900) * np.sin(np.pi * t / 1.1) ** .8 * 1.5 + var(180 + 520 * t) * np.sin(np.pi * t / 1.1) * .35 + ac((784, 1175, 1568), 1.1, .12, 5) * .25, .8, .3)
    t = t_(2.4); j = np.sin(np.pi * t / 2.4) ** .6; s["travesseiro_vento"] = (filtro(rui(len(t)), 160, 850) * (1 + .5 * np.sin(TAU * .8 * t)) + filtro(rui(len(t)), 1200, 2000) * .35 * (1 + np.sin(TAU * 1.3 * t))) * j * 1.6; s["travesseiro_mimo"] = reverb(ac((880, 1109, 1319, 1760), 1.6, .22, 3) * .22, 1.1, .5)
    s["menu_abre"] = reverb(ac((440, 660, 880, 1320), .5, .035, 11, "tri") * .5 + np.pad(arma("vento", 2)[:int(SR * .3)], (0, int(SR * .5) - int(SR * .3))) * .25, .4, .25); s["trava"] = ac((1320, 1980), .16, .05, 30, "quad") * .3
    t = t_(1.2); s["invoca"] = reverb(np.tanh(var(120 + 900 * (t / 1.2) ** 2, "serra") * np.minimum(t * 3, 1) * np.exp(-np.maximum(t - .5, 0) * 9) * .5 + ac((294, 440, 587, 880), 1.2, .09, 5, "tri") * .5 + soma((np.zeros(len(t)), 0), (filtro(rui(int(SR * .5)), 900, 8000) * env(t_(.5), .001, 14), int(SR * .5)))[:len(t)]), .9, .35); s["dispensa"] = s["invoca"][::-1][:int(SR * 1.3)] * np.linspace(1, 0, int(SR * 1.3))
    for i, (d, k) in enumerate(((2.4, 1), (2.7, .82), (2.2, 1.18))): s[f"explosao{i + 1}"] = reverb(explosao(d, k, 1.5), 1.6, .32, 2200)
    t = t_(1.6); f = 1900 * np.exp(-t * .75); s["missil_cai"] = (var(f) * .5 + var(f * 1.01) * .3 + filtro(rui(len(t)), 300, 2600) * .7) * (t / 1.6) ** 1.3; t = t_(5.5); s["alarme"] = reverb(np.tanh(var(430 + 170 * np.sin(TAU * .36 * t - 1.57), "serra") * .5 + var(215 + 85 * np.sin(TAU * .36 * t - 1.57), "quad") * .3) * np.minimum(t * 2, 1) * np.clip((5.5 - t) / 1.2, 0, 1) * .8, 1.4, .4, 1800); t = t_(5); s["bombardeio"] = np.tanh(filtro(rui(len(t)), 25, 260) * (1.2 + filtro(rui(len(t)), 0, 7) * 60).clip(.25, 2.4) * np.sin(np.pi * t / 5) ** .5 * 4)
    t = t_(4.2); u = np.clip(t / 2.6, 0, 1); q = np.maximum(t - 2.6, 0); s["dominio_abre"] = reverb(np.tanh((var(40 + 240 * u ** 3, "serra") * .45 + var(60 + 480 * u ** 3) * .5 + filtro(rui(len(t)), 100, 4000) * u ** 3) * u * (t < 2.6) + (t >= 2.6) * (var(34 + 90 * np.exp(-q * 5)) * env(q, .002, 1.6) * 2.2 + filtro(rui(len(t)), 40, 1600) * env(q, .002, 3) * 2) + sum(var(f + 0 * t, "serra") for f in (73.4, 110, 146.8, 220)) * .1 * np.clip((t - 2.5) * 4, 0, 1) * np.clip((4.2 - t) / 1.2, 0, 1)), 2, .4, 2600)
    t = t_(3); s["dominio_fecha"] = reverb(np.tanh((var(300 * np.exp(-t * 1.1) + 30, "serra") * .4 + filtro(rui(len(t)), 100, 3000) * .8) * (t / 1.8).clip(0, 1) ** 2 * (t < 1.8) + (t >= 1.8) * sum(var(f + 0 * t) * env(np.maximum(t - 1.8, 0), .001, 4) for f in (1760, 2349, 2960, 3951)) * .35 + (t >= 1.8) * filtro(rui(len(t)), 2500, 12000) * env(np.maximum(t - 1.8, 0), .001, 7)), 1.8, .4)
    t = t_(6); jj = np.sin(np.pi * t / 6) ** .4; s["dominio_ambiente"] = (sum(var(f * (1 + .002 * np.sin(TAU * .3 * t + i)), "tri") for i, f in enumerate((36.7 + 0 * t, 55 + 0 * t, 73.4 + 0 * t))) * .3 + filtro(rui(len(t)), 60, 420) * .5 + var(587 + 4 * np.sin(TAU * .4 * t)) * .03 * (1 + np.sin(TAU * .5 * t))) * jj
    x = [(arma(k, q)[:int(SR * .5)] * .5, int(R.uniform(0, 1.15) * SR)) for k, q in [("tiro", R.uniform(.7, 1.6)) for _ in range(46)] + [("laser", R.uniform(.6, 1.6)) for _ in range(26)] + [("canhao", R.uniform(.6, 1.2)) for _ in range(9)]]; s["mil_tiros"] = reverb(np.tanh(soma(*x) * .7), 1.4, .35)
    s["carrega"] = reverb(np.tanh(soma(*[(arma("rail", 1.6)[int(SR * .2):int(SR * .3)] * .35, int(i * .012 * SR)) for i in range(40)])), .6, .3); s["veste"] = filtro(rui(int(SR * .7)), 300, 4200) * abs(np.sin(TAU * 2.1 * t_(.7))) * env(t_(.7), .02, 3) + ac((660, 990), .7, .1, 7) * .3
    return s
def salva(n, x, tmp):
    x = np.asarray(x, float); x = x - x.mean(); x = x / (abs(x).max() + 1e-9) * .89; k = min(len(x) // 4, int(SR * .03)); x[-k:] *= np.linspace(1, 0, k); w = f"{tmp}/{n}.wav"
    with wave.open(w, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
    o = RP + f"/sounds/{NS}/{n}.ogg"; os.makedirs(os.path.dirname(o), exist_ok=True); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", o], check=True); return abs(x).max()
def tudo():
    D = {}
    def de(ev, fs, mx=48, cat="neutral", vol=1.): D[f"{NS}.{ev}"] = {"category": cat, "min_distance": 6., "max_distance": float(mx), "sounds": [{"name": f"sounds/{NS}/{f}", "volume": vol, "load_on_low_memory": True} for f in fs]}
    with tempfile.TemporaryDirectory() as tmp:
        for i, a in enumerate(armas.L): salva(f"arma_{i:02d}", arma(*a[12]), tmp); de(f"arma_{i:02d}", [f"arma_{i:02d}"], 64)
        E = efeitos()
        for n, x in E.items(): salva(n, x, tmp)
    de("explosao", ["explosao1", "explosao2", "explosao3"], 96)
    for n in E:
        if not n.startswith("explosao"): de(n, [n], 96 if n in ("alarme", "bombardeio", "mil_tiros", "dominio_abre", "dominio_fecha") else 32)
    grava(RP + "/sounds/sound_definitions.json", {"format_version": "1.14.0", "sound_definitions": D})
