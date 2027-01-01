"""Sons 100% sintetizados (numpy) → OGG. O motor é um dois-tempos: trem de explosões + ressonância do escape."""
from base import *
import subprocess, tempfile, wave
SR = 32000; TAU = 2 * np.pi; G = np.random.default_rng(5); t_ = lambda d: np.arange(int(SR * d)) / SR; rui = lambda n: G.uniform(-1, 1, n)
env = lambda t, a, k: np.minimum(np.maximum(t, 0) / a, 1) * np.exp(-np.maximum(t, 0) * k)
def filtro(x, lo=0, hi=None, o=2):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * o))
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * o))
    return np.fft.irfft(F * g, len(x))
def reverb(x, d=.7, m=.3, hi=3500):
    n = int(SR * d); ir = filtro(rui(n), 120, hi) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N_ = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N_) * np.fft.rfft(ir, N_), N_); y[:len(x)] += x / max(m, .01) * 1.; return y * m
def soma(*p): n = max(int(a * SR) + len(x) for x, a in p); y = np.zeros(n); [y.__setitem__(slice(int(a * SR), int(a * SR) + len(x)), y[int(a * SR):int(a * SR) + len(x)] + x) for x, a in p]; return y
def osc(f, forma="sen"): p = np.cumsum(f) / SR; return np.sin(TAU * p) if forma == "sen" else 2 * (p % 1) - 1
def motor(rpm, carga=.5, falha=0):
    """rpm: explosões por segundo, ponto a ponto"""
    n = len(rpm); fase = np.cumsum(rpm) / SR; frac = fase % 1; k = np.floor(fase).astype(int); amp = 1 - .3 * G.random(k.max() + 2); amp *= G.random(k.max() + 2) >= falha; a = amp[k]
    pulso = np.exp(-frac * 7) * np.sin(TAU * frac * 2.3) * a; x = filtro(pulso * 1.6 + rui(n) * np.exp(-frac * 9) * a * (.5 + carga * .5), 45, 5200)
    esc = sum(filtro(x, f * .86, f * 1.16, 3) * g for f, g in ((130, 1.2), (310, 1.5), (720, 1.1), (1500, .9), (2900, .5 + carga * .5))); cor = filtro(rui(n), 2400, 8800) * (.5 + .5 * np.sin(TAU * fase * 3)) * carga * .3
    return np.tanh((x * .9 + esc * 1.3 + cor) * (1.4 + carga))
def laco(x, f=.12): n = int(SR * f); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * w ** .5 + x[-n:] * (1 - w) ** .5; return y
def corte(d=.42, tom=1): t = t_(d); r = (70 + 110 * np.exp(-((t - .1) / .1) ** 2)) * tom; return motor(r, 1) * np.sin(np.pi * np.minimum(t / d, 1)) ** .5 * .8 + filtro(rui(len(t)), 1500 * tom, 9000) * np.exp(-((t - .09) / .05) ** 2) * .9
def pancada(d=1.3, f=70): t = t_(d); return np.tanh((osc(f * np.exp(-t * 5) + 32) * env(t, .002, 4) * 1.6 + filtro(rui(len(t)), 60, 1400) * env(t, .002, 7) * 1.6 + filtro(rui(len(t)), 900, 7000) * env(t, .001, 24)) * 1.6)
def metalico(f=900, d=.9, k=6): t = t_(d); return sum(np.sin(TAU * f * r * t) * env(t, .001, k * (1 + i * .4)) / (1 + i * .5) for i, r in enumerate((1, 1.51, 2.32, 3.17, 4.43)))
def corda(d=.42): t = t_(d); return filtro(rui(len(t)) * (1 + .9 * np.sign(np.sin(TAU * (38 + 90 * t / d) * t))), 500, 6500) * np.sin(np.pi * t / d) ** .7 * .9
def bicho(d, f0, f1, asp=1, vib=27): t = t_(d); u = t / d; f = f0 + (f1 - f0) * np.sin(np.pi * u) + f0 * .1 * np.sin(TAU * vib * t); x = osc(f, "s") + filtro(rui(len(t)), 90, 1600) * asp; return np.tanh(filtro(x, 60, 2600) * np.sin(np.pi * u) ** .6 * 2.2)
S = {}
t = t_(2.12); S["lenta"] = laco(motor(31 + 1.6 * np.sin(TAU * .5 * t) + .8 * np.sin(TAU * 3.5 * t), .15)) * .7
t = t_(1.62); S["cheia"] = laco(motor(118 + 5 * np.sin(TAU * 6 * t), 1)) * .8
t = t_(.95); S["acelera"] = motor(34 + 100 * np.clip(t / .25, 0, 1) ** 1.4 * np.exp(-np.maximum(t - .45, 0) * 3), .9) * np.minimum(1, (0.95 - t) * 6)
t = t_(.85); S["engasga"] = soma((corda(), 0), (motor(26 - 14 * t / .85, .2, .45) * np.exp(-t * 1.8), .24)); t = t_(2.2); S["pega"] = reverb(soma((corda(.5), 0), (motor(24 + 128 * np.clip((t - .1) / .5, 0, 1) ** 2 - 40 * np.clip((t - 1.2) / .8, 0, 1), 1, .05) * np.minimum(1, (2.2 - t) * 2), .3)), .9, .5)
t = t_(1.7); S["desliga"] = motor(70 * np.exp(-t * 1.5) + 7, .2, .18) * np.clip((1.7 - t) * 1.5, 0, 1)
for i, q in enumerate((1, .88, 1.14)): S[f"corte{i + 1}"] = corte(.42, q)
S["pesado"] = reverb(soma((corte(.5, .7), 0), (pancada(1.2, 84), .06), (metalico(420, .8) * .25, .06)), .9, .4); S["rasga"] = soma(*[(corte(.2, .9 + G.random() * .4) * .8, i * .085) for i in range(6)])
S["placa"] = reverb(soma((metalico(560, .5, 11) * .5, 0), (pancada(.4, 120) * .8, 0)), .4, .5); S["corrente"] = soma(*[(metalico(1500 + G.random() * 1900, .16, 32) * (.3 + .3 * G.random()), i * .034) for i in range(17)]); S["crava"] = reverb(soma((metalico(760, .6, 9) * .6, 0), (pancada(.5, 130), 0)), .5, .5)
t = t_(1.1); S["bebe"] = sum(osc(150 + 240 * ((t * 5) % 1) ** 2) * np.exp(-((t * 5) % 1) * 5) for _ in (0,)) * np.minimum(1, (1.1 - t) * 5) + filtro(rui(len(t)), 300, 1300) * (np.sin(TAU * 5 * t) > 0) * .22
t = t_(.5); S["seiva"] = soma((osc(330 + 500 * t) * env(t, .01, 9), 0), (osc(520 + 700 * t) * env(t, .01, 9), .09)) * .6; S["menu"] = soma((metalico(1200, .25, 22) * .4, 0), (metalico(1700, .3, 20) * .4, .06)); S["nega"] = motor(np.full(int(SR * .3), 22.), .1, .3) * .7
t = t_(1.5); S["coracao"] = soma((pancada(.35, 62), 0), (pancada(.3, 52) * .7, .24), (pancada(.35, 62), .8), (pancada(.3, 52) * .7, 1.04)); S["impacto"] = reverb(pancada(1.5, 76), 1.2, .45)
t = t_(4.1); S["boitata"] = reverb((filtro(rui(len(t)), 90, 1500) * (1 + .5 * np.sin(TAU * 9 * t)) * 1.3 + bicho(4.1, 70, 130, .5, 19) * .5) * np.sin(np.pi * t / 4.1) ** .5, .9, .45); S["mapinguari"] = reverb(soma((bicho(1.1, 62, 120, 1.3, 23), 0), (pancada(1.5, 60) * 1.4, 1.22)), 1.3, .45)
t = t_(1.5); f = 1500 + 900 * np.sin(np.pi * np.clip(t / .5, 0, 1)) + 500 * np.sin(TAU * 1.9 * t); S["curupira"] = reverb((osc(f) + filtro(rui(len(t)), 1500, 4200) * .25) * np.sin(np.pi * t / 1.5) ** .4 * .6, 1.2, .4)
t = t_(4.4); voz = lambda f, a, d: (lambda q: (osc(f * (1 + .012 * np.sin(TAU * 5.2 * q))) + .4 * osc(2 * f * np.ones_like(q)) + .18 * osc(3 * f * np.ones_like(q))) * np.sin(np.pi * q / d) ** .6)(t_(d)); S["iara"] = reverb(soma(*[(voz(f, 0, .9) * .32, i * .55) for i, f in enumerate((311, 392, 370, 466, 415, 311))], (filtro(rui(len(t)), 200, 900) * np.sin(np.pi * t / 4.4) * .5, 0)), 1.8, .5)
t = t_(1.4); S["ouro"] = reverb(soma((osc(1700 * np.exp(-t * 1.1)) * .3 + filtro(rui(len(t)), 300, 2800) * (t / 1.4) ** 1.5, 0), (pancada(1.4, 74) * 1.5, 1.32), (metalico(1100, 1.2, 4) * .35, 1.32)), 1.1, .45); t = t_(1.8); S["saci"] = filtro(rui(len(t)), 250, 1700) * (1 + .6 * np.sin(TAU * 8 * t)) * np.sin(np.pi * t / 1.8) * 1.4 + .25 * osc(900 + 500 * np.sin(TAU * 2.3 * t)) * np.sin(np.pi * t / 1.8)
t = t_(.6); S["ronco_fala"] = motor(48 + 60 * np.sin(np.pi * t / .6), .3) * np.sin(np.pi * t / .6) * .6 + .3 * osc(620 + 420 * np.sin(np.pi * t / .6 * 2)) * np.sin(np.pi * t / .6); S["cupim_voz"] = soma(*[(metalico(700 + 200 * G.random(), .07, 50) * .7, i * .05) for i in range(7)]); t = t_(1.2); S["vespa_voz"] = (osc(190 + 24 * np.sin(TAU * 7 * t), "s") * .5 + osc(1400 + 60 * np.sin(TAU * 31 * t)) * .15) * np.sin(np.pi * t / 1.2) ** .5
S["tesoura_voz"] = reverb(soma((bicho(.9, 240, 420, .7, 41) * .7, 0), (metalico(2100, .4, 14) * .5, .5), (metalico(2400, .4, 14) * .5, .66)), .7, .45); S["tesoura_corta"] = soma((filtro(rui(int(SR * .25)), 2500, 11000) * np.linspace(0, 1, int(SR * .25)) ** 2, 0), (metalico(1900, .5, 10) * .8, .24)); S["estaca_voz"] = reverb(soma((motor(16 + 30 * np.sin(np.pi * t_(1.5) / 1.5), .8), 0), (bicho(1.4, 48, 80, 1, 15) * .9, .05)), .9, .5)
def salva():
    d = f"{RP}/sounds/{N}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); D = {}; viv = {"lenta", "cheia"}; longe = {"pega", "impacto", "mapinguari", "boitata", "ouro", "iara", "pesado", "estaca_voz", "tesoura_voz"}
    for k, x in S.items():
        x = np.nan_to_num(x); x = x / (abs(x).max() + 1e-9) * .89
        if k not in viv: n = int(SR * .012); x[-n:] *= np.linspace(1, 0, n)
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            w = wave.open(f.name, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close(); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", f"{d}/{k}.ogg"], check=True)
        g = "corte" if k[:-1] == "corte" else k; D.setdefault(f"{N}.{g}", {"category": "hostile" if "_" in k and k != "ronco_fala" else "player", "min_distance": 6, "max_distance": 48 if k in longe else 24, "sounds": []})["sounds"].append({"name": f"sounds/{N}/{k}", "volume": .55 if k == "lenta" else .9, "load_on_low_memory": True})
    grava(f"{RP}/sounds/sound_definitions.json", {"format_version": "1.20.20", "sound_definitions": D}); return D
if __name__ == "__main__": print(len(salva()), "sons"); print(subprocess.run(["du", "-sh", RP + "/sounds"], capture_output=True, text=True).stdout)
