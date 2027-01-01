"""Sons sintetizados do zero (numpy), sem nenhuma gravação. Cada golpe mistura camadas com a semente do próprio nome: nenhum sai igual ao outro."""
import subprocess, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
from base import *
from dados import FRUTAS, EXTRAS
SR = 24000; TAU = 2 * np.pi
T = lambda d: np.arange(int(SR * d)) / SR
env = lambda t, a, k: np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) * k)
osc = lambda f, t: np.sin(TAU * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
serra = lambda f, t: 2 * ((np.cumsum(np.broadcast_to(f, t.shape)) / SR) % 1) - 1
def filtra(x, a=0, b=1e9, o=4): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt((1 + (f / b) ** o) * (1 + (a / f) ** o)), len(x))
class Camadas:
    def __init__(s, r): s.r = r; s.v = lambda a, b: r.uniform(a, b)
    def ru(s, t): return s.r.uniform(-1, 1, len(t))
    def sinos(s, d, f, n=5, k=4.): t = T(d); return sum(osc(f * q, t) * np.exp(-t * (k + i * 2.2)) / (i + 1.3) for i, q in enumerate((1, 1.51, 2.76, 4.07, 5.4)[:n]))
    def estalos(s, d, n, a, b): y = np.zeros(int(SR * d)); [y.__setitem__(slice(i, i + len(q)), y[i:i + len(q)] + q[:len(y[i:i + len(q)])]) for i, q in ((int(s.v(0, d * .75) * SR), filtra(s.ru(T(.07)), a, b) * env(T(.07), .001, s.v(40, 90)) * s.v(.6, 2)) for _ in range(n))]; return y
    # ---- camadas
    def boom(s): t = T(1.7); f = s.v(.8, 1.25); return np.tanh(osc((125 * np.exp(-t * 7) + 30) * f, t) * env(t, .003, 2.6) * 2 + filtra(s.ru(t), 30, 800 * f) * env(t, .006, 3.2) * 3.4 + filtra(s.ru(t), 800, 7000) * env(t, .001, 20))
    def grave(s): t = T(1.3); f = s.v(38, 62); return np.tanh(osc(f * (1 + .35 * np.exp(-t * 5)), t) * env(t, .04, 2.4) * 1.5 + filtra(s.ru(t), 20, 220) * env(t, .05, 2.6) * 2.4)
    def impacto(s): t = T(.4); return np.tanh((osc(s.v(150, 200) * np.exp(-t * 22) + 48, t) * env(t, .001, 12) * 1.8 + filtra(s.ru(t), 300, 3400) * env(t, .001, 36)) * 1.7)
    def fogo(s): t = T(1.1); m = 1 + .7 * filtra(s.ru(t), 0, s.v(14, 26)) * 8; return filtra(s.ru(t) * m, 90, s.v(1100, 1900)) * np.clip(t / .05, 0, 1) * np.exp(-t * 2.6) * 2.6 + s.estalos(1.1, 14, 900, 5000) * .35
    def vapor(s): t = T(.9); return filtra(s.ru(t), s.v(2400, 3600), 10000) * env(t, .03, 3.6) * 1.5
    def vento(s): t = T(1.); c = s.v(500, 1100) * (1 + .7 * np.sin(np.pi * t)); n = s.ru(t); return (filtra(n, 250, 900) + filtra(n, 900, 2600) * np.sin(np.pi * t) ** 2) * np.sin(np.pi * np.clip(t / 1., 0, 1)) ** 1.4 * 2.2 + 0 * c
    def gelo(s): t = T(.9); return s.estalos(.9, 22, 2200, 10000) * .9 + sum(osc(f, t) * np.exp(-t * s.v(5, 10)) for f in s.r.uniform(2100, 5200, 5)) * .22 + filtra(s.ru(t), 3000, 9000) * env(t, .1, 5) * .5
    def cristal(s): return s.sinos(.9, s.v(1500, 2600), 5, 5) * .8 + s.estalos(.9, 9, 3000, 11000) * .5
    def vidro(s): t = T(.9); return filtra(s.ru(t), 2500, 11000) * env(t, .001, 14) * 1.6 + s.estalos(.9, 26, 2500, 11000) * .8 + s.sinos(.9, s.v(900, 1500), 4, 9) * .5
    def raio(s): t = T(.95); p = (filtra(s.ru(t), 0, 60) * 14).clip(0, 1); return np.tanh(filtra(s.ru(t) * p, 1400, 11000) * env(t, .001, 4.2) * 3.4 + filtra(s.ru(t), 40, 420) * env(t, .01, 4) * 2 + serra(s.v(70, 110), t) * env(t, .004, 7) * .5)
    def laser(s): t = T(.5); a = s.v(2200, 3400); return (osc(a * np.exp(-t * 9) + 240, t) + .4 * serra(a * .5 * np.exp(-t * 9) + 120, t)) * env(t, .002, 8)
    def luz(s): t = T(1.1); f = s.v(520, 760); return sum(osc(f * q * (1 + .004 * np.sin(TAU * 6 * t)), t) / (i + 1.5) for i, q in enumerate((1, 1.5, 2, 3))) * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** .8 * np.exp(-t * 1.8)
    def sino(s): return s.sinos(1.2, s.v(620, 980), 5, 3.4)
    def metal(s): return s.sinos(.8, s.v(1100, 1900), 5, 7) + filtra(s.ru(T(.8)), 2500, 11000) * env(T(.8), .001, 50)
    def corte(s): t = T(.45); q = s.v(.8, 1.3); return filtra(s.ru(t), 900 * q, 9000) * np.exp(-((t - .05) / .04) ** 2) * 2.4 + filtra(s.ru(t), 2600 * q, 11500) * env(t, .004, 17) * .7
    def lanca(s): t = T(.4); return filtra(s.ru(t), 500, 4200) * np.exp(-((t - .1) / .06) ** 2) * 2.2
    def agua(s): t = T(1.2); return filtra(s.ru(t) * (1 + .6 * np.sin(TAU * s.v(5, 9) * t)), 120, 1500) * np.sin(np.pi * np.clip(t / 1.2, 0, 1)) * 2.4 + s.estalos(1.2, 16, 500, 2200) * .4
    def areia(s): t = T(1.1); return filtra(s.ru(t) * (1 + .5 * filtra(s.ru(t), 0, 18) * 8), s.v(1300, 2000), 7000) * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** .7 * 1.5
    def pedra(s): return s.estalos(1., 20, 90, 1500) * 2.2 + filtra(s.ru(T(1.)), 40, 320) * env(T(1.), .03, 4) * 2
    def magma(s): t = T(1.2); return filtra(s.ru(t), 50, 520) * env(t, .05, 2.4) * 3 + sum(osc(s.v(90, 190) * (1 + 1.4 * np.clip(t - a, 0, .12) * 8), t) * (t > a) * np.exp(-np.maximum(t - a, 0) * 26) for a in s.r.uniform(0, .9, 7)) * .9
    def rugido(s):
        t = T(1.5); f = s.v(58, 84) * (1 + .5 * np.sin(np.pi * t / 1.5)); g = serra(f * (1 + .03 * np.sin(TAU * 29 * t)), t) + .6 * serra(f * .5, t) + .5 * s.ru(t)
        return np.tanh(sum(filtra(g, c - w, c + w, 6) * a for c, w, a in ((420, 160, 1), (900, 220, .7), (2300, 400, .3))) * np.sin(np.pi * np.clip(t / 1.5, 0, 1)) ** .6 * 3)
    def borracha(s): t = T(.55); f = s.v(150, 240); return osc(f * (1 + 1.5 * t) + 34 * np.sin(TAU * 21 * t) * np.exp(-t * 4), t) * env(t, .004, 6) * 1.1 + filtra(s.ru(t), 800, 3200) * np.exp(-((t - .09) / .05) ** 2) * .8
    def batida(s): t = T(.5); f = s.v(54, 74); b = osc(f * np.exp(-t * 8) + 34, t) * env(t, .003, 11); y = np.zeros(int(SR * .8)); y[:len(b)] += b * 1.7; i = int(.2 * SR); y[i:i + len(b)] += b[:len(y) - i] * 1.1; return np.tanh(y * 1.5)
    def riso(s):
        y = np.zeros(int(SR * 1.5))
        for k in range(6): t = T(.14); f = np.linspace(310 - k * 9, 235 - k * 8, len(t)); g = serra(f, t) + .2 * s.ru(t); q = sum(filtra(g, c - w, c + w, 6) * a for c, w, a in ((720, 150, 1), (1200, 170, .7), (2600, 300, .2))) * np.sin(np.pi * t / .14) ** .7; i = int(k * .2 * SR); y[i:i + len(q)] += q * (1 - k * .08)
        return np.tanh(y * 2)
    def suga(s): t = T(1.2); u = t / 1.2; return filtra(s.ru(t), 60, 700) * u ** 2 * np.exp(-np.maximum(t - 1.1, 0) * 60) * 3.4 + osc(260 - 190 * u, t) * u * .6 * np.exp(-np.maximum(t - 1.1, 0) * 60)
    def sala(s): t = T(1.1); f = s.v(210, 290); return (osc(f * (1 + .5 * t), t) + .6 * osc(f * 1.5 * (1 + .5 * t) + 3, t) + .3 * osc(f * 3.01, t)) * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** .7 * .9 + filtra(s.ru(t), 1500, 6000) * np.sin(np.pi * t / 1.1) ** 3 * .4
    def flor(s):
        y = np.zeros(int(SR * 1.1)); b = s.v(520, 660)
        for k, q in enumerate((1, 1.26, 1.5, 1.89, 2)): t = T(.5); i = int(k * .06 * SR); y[i:i + len(t)] += (osc(b * q, t) + .3 * osc(b * q * 2, t)) * env(t, .003, 8) * .6
        return y + filtra(s.ru(T(1.1)), 1800, 6000) * env(T(1.1), .08, 5) * .5
    def ave(s): t = T(.9); f = s.v(900, 1300); return (osc(f * (1 + .6 * np.sin(np.pi * t / .9) + .05 * np.sin(TAU * 34 * t)), t) + .4 * serra(f * (1 + .6 * np.sin(np.pi * t / .9)), t)) * np.sin(np.pi * np.clip(t / .9, 0, 1)) ** .8 * .7
    def estalo(s): t = T(.14); return filtra(s.ru(t), 700, 6000) * env(t, .0008, 42) * 2 + osc(s.v(700, 1100) * np.exp(-t * 20), t) * env(t, .001, 34)
    def moeda(s): return np.concatenate([s.sinos(.09, 1900, 3, 9), s.sinos(.6, 2540, 4, 7)])
    def papel(s): return s.estalos(.6, 30, 1800, 8000) * 1.2
    def madeira(s): t = T(.5); return sum(osc(f, t) * env(t, .002, 17) for f in (s.v(150, 190), s.v(260, 330), s.v(410, 500))) + filtra(s.ru(t), 300, 2400) * env(t, .002, 26) * 1.3
def sala_(x, r, d=.6, m=.22): n = int(SR * d); ir = filtra(r.uniform(-1, 1, n), 120, 3400) * np.exp(-np.arange(n) / SR * 5 / d); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N) * m; y[:len(x)] += x; return y
def monta(nome, receita):
    r = acaso(nome); c = Camadas(r); ps = []
    for q in receita.split():
        q, _, a = q.partition("@"); n, _, v = q.partition("*"); x = getattr(c, n)(); x = x / (abs(x).max() + 1e-9); ps.append((x * float(v or 1), int(float(a or 0) * SR)))
    y = np.zeros(max(i + len(x) for x, i in ps))
    for x, i in ps: y[i:i + len(x)] += x
    y = sala_(y, r); y = np.tanh(y / (abs(y).max() + 1e-9) * 1.5); k = np.nonzero(abs(y) > .012)[0]; y = y[:k[-1] + 200] if len(k) else y; f = min(900, len(y)); y[-f:] *= np.linspace(1, 0, f); return y / abs(y).max() * .9
def salva(p, x):
    w = tempfile.mktemp(".wav")
    with wave.open(w, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "1", p], check=True); os.remove(w)
def receitas():
    R = {f"{f}_{g['id']}": g["som"] for f, d in FRUTAS.items() for g in d["golpes"]}; R |= {k: e["som"] for k, e in EXTRAS.items()}
    R |= {"atravessa": "vento*.7 sino*.2", "nega": "metal*.6 grave*.4", "nivel": "flor sino@.25", "abre": "papel*.6 sino*.4@.05", "cai": "pedra*.7 impacto*.5", "tambor": "batida batida@.5", "mar": "agua suga*.4"}; return R
def gera():
    D = {}; R = receitas(); os.makedirs(f"{RP}/sounds/{NS}", exist_ok=True)
    def um(n): salva(f"{RP}/sounds/{NS}/{n}.ogg", monta(n, R[n])); return n
    with ThreadPoolExecutor(4) as ex: list(ex.map(um, R))
    for n, r in R.items(): g = "boom" in r or "grave" in r; D[f"{NS}.{n}"] = {"category": "player", "min_distance": 16. if g else 8., "max_distance": 96. if g else 40., "sounds": [{"name": f"sounds/{NS}/{n}", "volume": 1.0, "load_on_low_memory": True}]}
    grava(f"{RP}/sounds/sound_definitions.json", {"format_version": "1.14.0", "sound_definitions": D}); return len(D)
if __name__ == "__main__": print(gera(), "sons")
