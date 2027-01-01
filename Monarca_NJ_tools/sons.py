"""Sons sintetizados do zero (numpy), sem nenhuma gravação."""
import subprocess, tempfile, wave
from base import *
SR = 32000; TAU = 2 * np.pi; RG = np.random.default_rng(77)
t_ = lambda d: np.arange(int(SR * d)) / SR
env = lambda t, a, k: np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) * k); sino = lambda t, d: np.sin(np.pi * np.clip(t / d, 0, 1))
rui = lambda t: RG.uniform(-1, 1, len(t)); osc = lambda f, t: np.sin(TAU * np.cumsum(np.broadcast_to(f, t.shape)) / SR); serra = lambda f, t: 2 * ((np.cumsum(np.broadcast_to(f, t.shape)) / SR) % 1) - 1
def filtra(x, a=0, b=1e9, o=4): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt((1 + (f / b) ** o) * (1 + (a / f) ** o)), len(x))
def sala(x, d=.9, m=.3, b=3000):
    n = int(SR * d); ir = filtra(RG.uniform(-1, 1, n), 100, b) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N) * m; y[:len(x)] += x; return y
def junta(d, *p):
    y = np.zeros(int(SR * d))
    for x, a in p: i = int(a * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n]
    return y
def sub(d, f0, f1, k): t = t_(d); return osc(f1 + (f0 - f1) * np.exp(-t * k), t) * env(t, .004, 2.6)
def sopro(d, a, b, k=3.): t = t_(d); return filtra(rui(t), a, b) * sino(t, d) ** k
def coro(d, notas, forma=(480, 900, 2400)):
    """coral sem letra: várias serras levemente fora de afinação passando por formantes"""
    t = t_(d); y = np.zeros_like(t)
    for f in notas:
        for q in range(4): y += serra(f * (1 + .004 * (q - 1.5)) * (1 + .005 * np.sin(TAU * (4.3 + q * .4) * t + q)), t)
    return sum(filtra(y, c * .82, c * 1.18, 6) * g for c, g in zip(forma, (1, .7, .2)))
def vidro(d, f): t = t_(d); return sum(osc(f * k, t) * np.exp(-t * (4 + i * 2.4)) / (i + 1.3) for i, k in enumerate((1, 2.01, 2.74, 4.1, 5.6)))
def todos():
    s = {}; t = t_(2.6); s["levante"] = sala(np.tanh(junta(3, (coro(2.6, (55, 82.4, 110, 130.8)) * sino(t, 2.6) ** .7 * .5, 0), (sopro(1.3, 120, 2200, 1.5) * 1.6, 0), (sub(1.6, 190, 30, 6) * 1.7, 1.0), (filtra(rui(t_(.9)), 60, 1400) * env(t_(.9), .004, 5) * 2, 1.0), (vidro(1.4, 740) * .25, 1.05)) * 1.3), 1.7, .4)
    s["emerge"] = sala(np.tanh(junta(1.3, (sopro(.7, 90, 900, 1.2) * 2.2, 0), (sub(.7, 120, 42, 9) * 1.2, .35), (sopro(.5, 900, 6000, 2) * .7, .3))), .7, .25); s["afunda"] = sala(np.tanh(junta(1.1, (sopro(.8, 80, 1100, 1.1) * 2, 0), (sub(.8, 60, 160, 3) * .8, 0))), .7, .25)
    t = t_(5.2); s["exercito"] = sala(np.tanh(junta(6, (coro(5.2, (41.2, 61.7, 82.4, 98, 123.5)) * np.clip(t / 2.2, 0, 1) * np.clip((5.2 - t) / 1.4, 0, 1) * .62, 0), *[(sub(1.1, 150, 34, 8) * 1.5, x) for x in (.0, .75, 1.5, 2.1, 2.6, 3.0, 3.3)], (filtra(rui(t), 40, 320) * np.clip(t / 3, 0, 1) * np.clip((5.2 - t), 0, 1) * 2, 0), (vidro(2, 587) * .3, 3.3)) * 1.2), 2.2, .4)
    s["recolhe"] = sala(np.tanh(junta(1.7, (sopro(1.1, 200, 4200, 1) * 1.5, 0), (coro(1.1, (110, 164.8)) * sino(t_(1.1), 1.1) * .5, 0), (sub(.7, 70, 210, 4) * .9, .2), (sub(.5, 130, 40, 12) * 1.6, 1.05))), 1, .35)
    s["orbe"] = sala(junta(.9, (vidro(.8, 523) * .5, 0), (vidro(.7, 784) * .4, .08), (sopro(.6, 300, 2600, 1.5) * .7, 0)), .9, .35); s["sistema"] = sala(junta(.6, (vidro(.4, 1046) * .5, 0), (vidro(.4, 1568) * .45, .07)), .5, .25)
    s["nivel"] = sala(np.tanh(junta(1.9, *[(vidro(1.1, f) * .6, i * .09) for i, f in enumerate((392, 523, 659, 784, 1046))], (coro(1.6, (130.8, 196, 261.6)) * sino(t_(1.6), 1.6) * .45, .1))), 1.3, .35)
    t = t_(3.6); s["dominio"] = sala(np.tanh(junta(4.2, (sub(2.4, 220, 26, 3) * 1.9, .25), (filtra(rui(t), 30, 900) * env(t, .3, 1.4) * 2.6, 0), (coro(3.4, (36.7, 55, 77.8, 110)) * sino(t_(3.4), 3.4) ** .6 * .6, .2), (vidro(2.6, 311) * .5, .3)) * 1.25), 2.4, .45, 2400)
    s["agarra"] = sala(np.tanh(junta(1.2, (sub(.9, 48, 150, 3) * 1.3, 0), (sopro(.9, 150, 1600, 1) * 1.5, 0), (coro(.9, (73.4, 110)) * sino(t_(.9), .9) * .35, 0))), .8, .3); s["arremessa"] = sala(np.tanh(junta(1.2, (sopro(.35, 500, 7000, 1) * 2.4, 0), (sub(.8, 260, 36, 10) * 1.9, .06), (filtra(rui(t_(.5)), 100, 2200) * env(t_(.5), .002, 9) * 1.8, .06))), .9, .3)
    s["arrancada"] = sala(np.tanh(junta(.7, (sopro(.34, 700, 9000, 1.4) * 2.2, 0), (sub(.4, 210, 60, 14), 0))), .4, .2); s["adaga"] = sala(junta(.45, (sopro(.16, 1800, 11000, 2) * 2, 0), (vidro(.35, 1870) * .35, .02)), .3, .2); s["adaga_fim"] = sala(np.tanh(junta(.5, (filtra(rui(t_(.2)), 400, 6000) * env(t_(.2), .001, 32) * 2.2, 0), (vidro(.4, 1240) * .5, 0))), .3, .2)
    t = t_(1.9); s["sede"] = sala(np.tanh(junta(2.4, *[(sub(.34, 100, 46, 12) * 1.9, x) for x in (0, .24, .9, 1.14)], (filtra(rui(t), 1500, 7000) * sino(t, 1.9) ** 2 * .6, 0), (coro(1.9, (58.3, 61.7, 87.3)) * sino(t, 1.9) * .55, 0))), 1.1, .35)
    s["furtivo"] = sala(junta(1.2, (sopro(1, 400, 3600, 1.3) * 1.3, 0), (osc(330 - 190 * t_(1), t_(1)) * sino(t_(1), 1) * .25, 0)), 1, .4); s["troca"] = sala(np.tanh(junta(.9, (sopro(.26, 900, 9000, 1) * 1.6, 0), (sub(.5, 50, 260, 7) * .8, 0), (sub(.5, 300, 50, 13) * 1.7, .26), (vidro(.5, 932) * .4, .27))), .7, .3)
    t = t_(1.7); g = serra(74 + 40 * sino(t, 1.7) + 6 * np.sin(TAU * 31 * t), t) + .9 * rui(t) + .8 * serra(37 + 20 * sino(t, 1.7), t); s["rugido"] = sala(np.tanh((filtra(g, 250, 620, 6) * 1.6 + filtra(g, 900, 1350, 6) + filtra(rui(t), 50, 400)) * sino(t, 1.7) ** .5 * 1.8), 1.3, .35)
    s["golpe"] = sala(np.tanh(junta(.45, (sub(.35, 190, 52, 18) * 1.7, 0), (filtra(rui(t_(.25)), 250, 4200) * env(t_(.25), .001, 24) * 1.8, 0))), .3, .18); s["magia"] = sala(np.tanh(junta(.8, (osc(210 + 500 * t_(.5), t_(.5)) * env(t_(.5), .01, 7) * .6, 0), (sopro(.5, 500, 5000, 1.4) * 1.1, 0), (vidro(.5, 660) * .35, 0))), .6, .3)
    return s
LONGE = {"levante", "exercito", "dominio", "rugido"}
def gera():
    D = {}
    for n, x in todos().items():
        x = x - x.mean(); x = x / (abs(x).max() + 1e-9) * .9; x[-500:] *= np.linspace(1, 0, 500); p = f"{RP}/sounds/{NS}/{n}.ogg"; os.makedirs(os.path.dirname(p), exist_ok=True); w = tempfile.mktemp(".wav")
        with wave.open(w, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "3", p], check=True); os.remove(w); D[f"{NS}.{n}"] = {"category": "player", "min_distance": 20. if n in LONGE else 7., "max_distance": 110. if n in LONGE else 40., "sounds": [{"name": f"sounds/{NS}/{n}", "volume": 1.}]}
    grava(f"{RP}/sounds/sound_definitions.json", {"format_version": "1.14.0", "sound_definitions": D}); return len(D)
if __name__ == "__main__": print(gera(), "sons")
