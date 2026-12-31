"""Sons do Suzaki, todos sintetizados (numpy) e gravados em OGG pelo ffmpeg. Uso: python3 sons.py"""
import json, os, subprocess, tempfile, wave
import numpy as np
RP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Suzaki_NJ_RP"); SR = 32000; TAU = 2 * np.pi; R = np.random.default_rng(11)
T = lambda d: np.arange(int(SR * d)) / SR
env = lambda t, a, k: np.minimum(np.maximum(t, 0) / max(a, 1e-4), 1) * np.exp(-np.maximum(t, 0) * k) * (t >= 0)
rui = lambda t: R.uniform(-1, 1, len(t))
arco = lambda t, d, p=1.0: np.sin(np.pi * np.clip(t / d, 0, 1)) ** p
def fil(x, lo=0, hi=None, o=2):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * o))
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * o))
    return np.fft.irfft(F * g, len(x))
def osc(f, t, forma="sen"):
    p = np.cumsum(np.broadcast_to(np.asarray(f, float), t.shape)) / SR
    return np.sin(TAU * p) if forma == "sen" else 2 * (p % 1) - 1 if forma == "serra" else 2 * abs(2 * (p % 1) - 1) - 1
def sala(x, d=.6, m=.25, hi=4000):
    n = int(SR * d); ir = fil(R.uniform(-1, 1, n), 120, hi) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N) * m; y[:len(x)] += x * (1 - m); return y
# parciais inarmônicas: é isso que faz soar como lâmina e não como sino
def aco(t, f, k=6, q=(1, 1.51, 2.32, 2.93, 4.11, 5.4)): return sum(osc(f * r * (1 + .0015 * i), t) * env(t, .001, k * (1 + i * .35)) / (1 + i * .5) for i, r in enumerate(q))
# ar cortado: o centro do ruído sobe e desce com a velocidade da lâmina
def vento(t, d, f0, f1, p=1.6):
    x = rui(t); g = arco(t, d, 1); n = 6; s = np.zeros_like(t)
    for i in range(n): c = f0 + (f1 - f0) * i / (n - 1); s += fil(x, c * .8, c * 1.25) * np.exp(-((g - i / (n - 1)) * 3.2) ** 2)
    return s * arco(t, d, p) * 3
def estouro(d, k, corpo=1.3):
    t = T(d); return np.tanh(1.9 * (osc((95 * np.exp(-t * 7) + 32) * k, t) * env(t, .002, 3.2 / k) * corpo + fil(rui(t), 700, 7000) * env(t, .001, 24) + fil(rui(t), 40, 900 * k) * env(t, .006, 2.7) * 2.4 + fil(rui(t) * (R.random(len(t)) > .995) * 6, 400, 5000) * np.exp(-t * 2.2) * .5))
notas = lambda t, fs, passo, k, forma="sen": sum(osc(f, t, forma) * env(t - i * passo, .004, k) for i, f in enumerate(fs))
def baque(t, f=70, k=16): return osc(f + f * 2.4 * np.exp(-t * 38), t) * env(t, .001, k) * 1.6 + fil(rui(t), 200, 2600) * env(t, .001, 42)
def receitas():
    s = {}
    for i, k in enumerate((1, 1.12, .9)):
        t = T(.36); s[f"corte{i + 1}"] = sala(vento(t, .26, 700 * k, 5200 * k) + aco(t, 1900 * k, 14) * .1, .35, .18)
        t = T(.24); s[f"faca{i + 1}"] = vento(t, .17, 1500 * k, 7600 * k) + aco(t, 3100 * k, 22) * .08
        t = T(.42); s[f"acerta{i + 1}"] = sala(np.tanh(1.7 * (baque(t, 78 * k, 20) + fil(rui(t), 900, 6500) * env(t, .001, 26) * 1.3 + aco(t, 1500 * k, 15) * .16)), .3, .15)
        t = T(.3); s[f"punho{i + 1}"] = np.tanh(1.6 * (vento(t, .2, 240 * k, 1500 * k) + baque(t, 64 * k, 18) * .7))
        t = T(.34); s[f"esquiva{i + 1}"] = vento(t, .3, 300 * k, 2300 * k, 1.2) + fil(rui(t), 2500, 7000) * arco(t, .3, 3) * .3
    t = T(.9); s["corte_forte"] = sala(np.tanh(1.5 * (vento(t, .34, 260, 6200) * 1.5 + osc(180 * np.exp(-t * 6) + 40, t) * env(t, .01, 6) + aco(t - .0, 1300, 6) * .16)), .9, .3)
    t = T(.95); s["saca"] = sala(fil(rui(t), 2600, 9000) * arco(t, .3, .8) * (t < .3) * .6 + aco(t, 2350, 4.5) * np.minimum(t * 9, 1) * .32, .8, .3)
    t = T(.95); s["apara"] = sala(np.tanh(1.6 * (aco(t, 2050, 5) * .5 + aco(t, 2790, 7) * .3 + fil(rui(t), 2500, 12000) * env(t, .0005, 40) * 1.6)), .9, .3)
    t = T(.36); s["apanha"] = np.tanh(1.7 * (fil(rui(t), 500, 4200) * env(t, .0008, 34) * 1.6 + osc(210, t, "tri") * env(t, .001, 24) + vento(t, .12, 800, 3000) * .5))
    t = T(.26); s["lanca"] = vento(t, .2, 1300, 6400, 1) + aco(t, 3900, 18) * .1
    t = T(.28); s["crava"] = np.tanh(1.8 * (osc(150 + 300 * np.exp(-t * 60), t) * env(t, .0008, 32) + fil(rui(t), 700, 5200) * env(t, .0006, 48) + aco(t, 2700, 24) * .14))
    t = T(.7); s["impacto"] = sala(np.tanh(1.8 * (baque(t, 54, 9) * 1.2 + fil(rui(t), 60, 1500) * env(t, .002, 11) * 1.6)), .6, .22)
    t = T(1.7); s["chama"] = np.tanh(1.5 * (fil(rui(t), 90, 1500) * (1 + .5 * fil(rui(t), 0, 14) * 30).clip(.3, 2) + fil(rui(t) * (R.random(len(t)) > .988) * 5, 900, 8000) * .7) * arco(t, 1.7, .45) * 1.7)
    t = T(1); s["sombra"] = sala(vento(t, .45, 180, 1500, 1) * 1.1 + osc(120 - 70 * t, t, "tri") * arco(t, .7, 1.2) * .5, .9, .4, 1900)
    t = T(1.4); s["sopro"] = sala(notas(t, (294, 440, 587, 880), .07, 3.2) * .3 + fil(rui(t), 400, 2400) * arco(t, 1.2, 1.7) * .9, 1.2, .45)
    t = T(2.2); s["desperta"] = sala(notas(t, (147, 220, 294, 440, 587, 880), .1, 1.9, "tri") * .34 + fil(rui(t), 200, 3200) * arco(t, 1, 2) + baque(t - .0, 48, 4) * .5, 1.6, .42)
    t = T(1.5); s["veste"] = sala(fil(rui(t), 400, 4200) * abs(np.sin(TAU * 2.3 * t)) * env(t, .02, 3.4) + aco(t - .45, 1750, 5) * .24 + notas(t, (220, 330, 440), .12, 3, "tri") * .22, 1, .32)
    t = T(2.2); s["furia"] = sala(np.tanh(2.2 * (osc((74 + 40 * arco(t, 1.7)) + 9 * np.sin(TAU * 27 * t), t, "serra") * .7 + fil(rui(t), 60, 1000) * 1.7 + baque(t, 46, 5) * .8) * np.minimum(t * 25, 1) * np.exp(-t * 1.25)), 1.2, .32, 2400)
    t = T(.5); s["fumaca"] = np.concatenate([np.tanh(1.6 * (baque(t, 80, 20) + fil(rui(t), 200, 2600) * env(t, .004, 7) * 1.5)), fil(rui(T(.9)), 700, 3400) * np.exp(-T(.9) * 4) * .28])
    t = T(.8); s["corrente"] = sala(sum(aco(t - i * .045, 1500 + R.uniform(-420, 900), 26) * R.uniform(.4, 1) for i in range(13)) * .5 + vento(t, .5, 500, 2000) * .5, .4, .2)
    t = T(1.8); s["raiz"] = np.tanh(2 * (fil(rui(t), 28, 260) * arco(t, 1.7, .6) * 2.2 + fil(rui(t) * (R.random(len(t)) > .992) * 7, 180, 2300) * arco(t, 1.6, .5) * 1.3))
    t = T(2.6); s["agua"] = np.tanh(1.5 * (fil(rui(t), 80, 700) * 1.6 + fil(rui(t), 900, 6500) * .55 * (1 + .4 * np.sin(TAU * 1.7 * t))) * arco(t, 2.6, .8) * 1.5)
    t = T(1.1); s["vidro"] = sala(notas(t, (1568, 2093, 2637, 3520, 4186), .035, 7) * .26 + fil(rui(t), 4500, 13000) * env(t, .001, 14) * .6, .9, .38)
    t = T(2.4); s["trovao"] = np.tanh(fil(rui(t), 1000, 10000) * env(t, .0006, 14) * 2.6 + fil(rui(t), 28, 360) * env(t, .02, 1.7) * (1 + fil(rui(t), 0, 9) * 28).clip(.25, 2) * 3.2)
    t = T(2.6); s["peso"] = sala(np.tanh(1.7 * (osc(34 + 26 * t, t, "serra") * .5 + osc(51 + 39 * t, t) + fil(rui(t), 40, 380) * 1.2) * np.clip(t * 1.4, 0, 1) * np.clip((2.6 - t) * 5, 0, 1)), 1.1, .32, 1500)
    t = T(3.3); s["eclipse"] = sala(np.tanh(1.6 * (osc(38 + 60 * (t / 2.4) ** 3, t, "serra") * .5 + sum(osc(f, t, "tri") for f in (73.4, 77.8, 110)) * .28 + fil(rui(t), 60, 1800) * (t / 2.6) ** 2 * 1.3) * np.clip(t * .7, 0, 1) * np.clip((3.3 - t) * 2, 0, 1)), 1.8, .42, 2200)
    s["explosao"] = sala(estouro(2, 1), 1.1, .26, 2600); s["explosao_grande"] = sala(estouro(3.6, .72, 1.8), 2.4, .36, 1900)
    t = T(.34); s["salto"] = vento(t, .28, 260, 1500, 1) + osc(190 + 420 * t, t) * arco(t, .26, 1.6) * .25
    t = T(.13); s["passo"] = fil(rui(t), 180, 1600) * env(t, .001, 34) + osc(110, t) * env(t, .001, 40) * .5
    t = T(.5); s["menu"] = sala(notas(t, (587, 880, 1175), .05, 11, "tri") * .5, .5, .3)
    return s
def main():
    D, fora = {}, RP + "/sounds/njsz"; os.makedirs(fora, exist_ok=True); L = receitas()
    with tempfile.TemporaryDirectory() as tmp:
        for n, x in L.items():
            assert np.isfinite(x).all(), n
            x = x - x.mean(); x = x / abs(x).max() * .89; k = min(len(x) // 4, int(SR * .03)); x[-k:] *= np.linspace(1, 0, k); w = f"{tmp}/{n}.wav"
            with wave.open(w, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", f"{fora}/{n}.ogg"], check=True)
            ev = n.rstrip("123"); alto = ev in ("explosao", "explosao_grande", "trovao", "eclipse", "furia"); D.setdefault("njsz." + ev, {"category": "player", "min_distance": 6.0, "max_distance": 96.0 if alto else 32.0, "sounds": []})["sounds"].append({"name": "sounds/njsz/" + n, "load_on_low_memory": True})
    json.dump({"format_version": "1.14.0", "sound_definitions": D}, open(RP + "/sounds/sound_definitions.json", "w"), indent=2); print(len(D), "sons,", len(L), "arquivos")
if __name__ == "__main__": main()
