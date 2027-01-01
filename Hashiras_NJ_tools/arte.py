"""Oficina: pinta a textura, guarda cada pedaço num atlas só e monta cubos, mantos que balançam e katanas."""
import json, math, os
import numpy as np
from PIL import Image
NS = "njkatana"; D = 4   # D = pixels por unidade do modelo
rng = lambda *s: np.random.default_rng(abs(hash(tuple(str(x) for x in s))) % (2**32)) if False else np.random.default_rng([sum(ord(c) * (i + 3) ** 2 for i, c in enumerate(str(x))) % 99991 for x in s] or [1])
cor = lambda h, a=255: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a], float) if isinstance(h, str) else np.array(list(h)[:3] + [h[3] if len(h) > 3 else a], float)

class Atlas:
    """prateleiras de altura parecida; pedaço igual é guardado uma vez só"""
    def __init__(s, lado=1024): s.L = lado; s.p = []; s.ja = {}; s.px = np.zeros((lado * 4, lado, 4), np.uint8); s.topo = 0
    def por(s, im):
        im = np.clip(np.rint(im), 0, 255).astype(np.uint8); h, w = im.shape[:2]; k = (h, w, im.tobytes())
        if k in s.ja: return s.ja[k]
        alvo = next((q for q in s.p if q[1] >= h and q[1] <= h * 1.35 + 2 and q[2] + w <= s.L), None)
        if not alvo: alvo = [s.topo, h, 0]; s.p.append(alvo); s.topo += h; assert s.topo <= s.px.shape[0], "atlas cheio"
        y, x = alvo[0], alvo[2]; s.px[y:y + h, x:x + w] = im; alvo[2] += w; s.ja[k] = (x, y, w, h); return s.ja[k]
    def altura(s): a = 64; 
    def salvar(s, arq):
        a = 256
        while a < s.topo: a *= 2
        s.H = a; os.makedirs(os.path.dirname(arq), exist_ok=True); Image.fromarray(s.px[:a]).save(arq, optimize=True); return a

# ---------- pintura ----------
def lisa(w, h, c): return np.tile(cor(c), (max(1, int(round(h))), max(1, int(round(w))), 1))
def ruido(h, w, seed=1, esc=4):
    r = rng("r", seed, esc).random((h // esc + 2, w // esc + 2)); im = Image.fromarray((r * 255).astype(np.uint8)).resize(((w // esc + 2) * esc, (h // esc + 2) * esc), Image.BICUBIC); return np.asarray(im, float)[:h, :w] / 255
def tons(im, k): im[..., :3] = np.clip(im[..., :3] * k[..., None], 0, 255); return im
def degrau(x, n=6): return np.round(x * n) / n
def pano(w, h, c, seed=1, dobra=0.5, forca=0.12, borda=True, d=D):
    """tecido com dobras verticais, trama fina e contorno: o jeito das folhas de referência"""
    W, H = max(1, round(w * d)), max(1, round(h * d)); im = lisa(W, H, c); x = np.arange(W) / d; y = np.arange(H)[:, None] / max(1, H); f = rng("p", seed).random(3) * 6.28
    k = 1 + forca * (0.6 * np.sin(x * 2 * math.pi * dobra + f[0]) + 0.4 * np.sin(x * 2 * math.pi * dobra * 2.3 + f[1]))[None, :] * (0.55 + 0.45 * y) + (ruido(H, W, seed, 5) - 0.5) * forca * 0.9 - y * forca * 0.5
    im = tons(im, degrau(np.broadcast_to(k, (H, W)), 22))
    if borda and W > 3 and H > 3: im[0, :, :3] *= 1.04; im[-1, :, :3] *= 0.8; im[:, 0, :3] *= 0.88; im[:, -1, :3] *= 0.88
    return np.clip(im, 0, 255)
def ret(im, x0, y0, x1, y1, c, d=D):
    a, b, e, f = (int(round(q * d)) for q in (x0, y0, x1, y1)); im[max(0, b):max(0, f), max(0, a):max(0, e)] = cor(c); return im
def px(im, x, y, c, w=1, h=1): im[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = cor(c); return im
def grade(w, h, cores, d=D):
    """degradê vertical em degraus"""
    W, H = round(w * d), round(h * d); pts = np.linspace(0, 1, len(cores)); cs = np.array([cor(c) for c in cores]); y = np.linspace(0, 1, H); im = np.stack([np.interp(y, pts, cs[:, i]) for i in range(4)], -1); return np.repeat(im[:, None], W, 1)
def metal(w, h, c, d=D, seed=1):
    W, H = max(1, round(w * d)), max(1, round(h * d)); im = lisa(W, H, c); x = np.linspace(0, 1, W)[None]; k = 0.86 + 0.34 * np.exp(-((x - 0.34) ** 2) / 0.02) + 0.12 * np.exp(-((x - 0.8) ** 2) / 0.01) + (ruido(H, W, seed, 3) - 0.5) * 0.1; im = tons(im, np.broadcast_to(degrau(k, 16), (H, W)))
    if H > 3: im[-1, :, :3] *= 0.72; im[0, :, :3] = np.minimum(255, im[0, :, :3] * 1.12)
    if W > 3: im[:, -1, :3] *= 0.78
    return im
def brilho(im, a): im[..., 3] = np.where(im[..., 3] > 0, a, 0); return im
def desenho(linhas, paleta, espelha=True):
    n = [l + l[::-1] if espelha else l for l in linhas]; im = np.zeros((len(n), len(n[0]), 4)); 
    for y, l in enumerate(n):
        for x, c in enumerate(l):
            if c in paleta: im[y, x] = cor(paleta[c])
    return im
def cola(base, im, x, y):
    h, w = im.shape[:2]; y0, x0 = max(0, y), max(0, x); y1, x1 = min(base.shape[0], y + h), min(base.shape[1], x + w)
    if y1 <= y0 or x1 <= x0: return base
    q = im[y0 - y:y1 - y, x0 - x:x1 - x]; m = q[..., 3] > 0; base[y0:y1, x0:x1][m] = q[m]; return base

# ---------- modelo ----------
FACES = ("north", "south", "east", "west", "up", "down")
def medida(f, s): return (s[0], s[1]) if f in ("north", "south") else (s[2], s[1]) if f in ("east", "west") else (s[0], s[2])
class Geo:
    def __init__(s, at, nome, caixa=(7, 6, 1.4)): s.at = at; s.nome = nome; s.b = {}; s.ordem = []; s.caixa = caixa; s.anim = {}
    def osso(s, n, pai=None, p=(0, 0, 0), r=None):
        if n not in s.b: o = {"name": n, "pivot": [round(float(x), 3) for x in p]}; (pai and o.update(parent=pai)); (r and o.update(rotation=[round(float(x), 3) for x in r])); s.b[n] = o; s.ordem.append(n)
        return n
    def esqueleto(s, membros="corpo"):
        s.osso("root"); s.osso("waist", "root", (0, 12, 0)); s.osso("body", "waist", (0, 24, 0)); s.osso("head", "body", (0, 24, 0)); s.osso("rightArm", "body", (-5, 22, 0)); s.osso("leftArm", "body", (5, 22, 0)); s.osso("rightLeg", "root", (-1.9, 12, 0)); s.osso("leftLeg", "root", (1.9, 12, 0)); return s
    def cubo(s, osso, o, t, pinta, inf=0, rot=None, piv=None, faces=FACES):
        """pinta: cor, imagem ou função(face, largura, altura) -> imagem (None esconde a face)"""
        uv = {}
        for f in faces:
            w, h = medida(f, t); im = pinta(f, w, h) if callable(pinta) else pinta.get(f, pinta.get("*")) if isinstance(pinta, dict) else pinta
            if callable(im): im = im(f, w, h)
            if im is None: continue
            if isinstance(im, (str, tuple)): im = lisa(max(1, w * D), max(1, h * D), im)
            x, y, W, H = s.at.por(im); uv[f] = {"uv": [x, y], "uv_size": [W, H]}
        c = {"origin": [round(float(q), 3) for q in o], "size": [round(float(q), 3) for q in t], "uv": uv}
        if inf: c["inflate"] = inf
        if rot: c["rotation"] = [round(float(q), 3) for q in rot]; c["pivot"] = [round(float(q), 3) for q in (piv or [o[i] + t[i] / 2 for i in range(3)])]
        s.b[osso].setdefault("cubes", []).append(c); return c
    def json(s, tw, th): return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{NS}.{s.nome}", "texture_width": tw, "texture_height": th, "visible_bounds_width": s.caixa[0], "visible_bounds_height": s.caixa[1], "visible_bounds_offset": [0, s.caixa[2], 0]}, "bones": [malha_final(s.b[n], tw, th) for n in s.ordem]}]}

def malha_final(o, tw, th):
    """a altura da folha só existe no fim: aí o desenho da bola vira coordenada de 0 a 1"""
    m = o.get("poly_mesh")
    return o if not m else {**o, "poly_mesh": {**m, "uvs": [[round(u / tw, 5), round(1 - v / th, 5)] for u, v in m["uvs"]]}}
def bola(g, osso, c, r, im, n=16, k=10):
    """esfera lisa de verdade (malha), com o desenho enrolado nela"""
    x, y, W, H = g.at.por(im); P, N, U, F = [], [], [], []
    for j in range(k + 1):
        for i in range(n + 1): a, b = i / n * 2 * math.pi, j / k * math.pi; d = (math.sin(b) * math.sin(a), math.cos(b), -math.sin(b) * math.cos(a)); N.append([round(q, 4) for q in d]); P.append([round(c[q] + d[q] * r, 3) for q in range(3)]); U.append([x + .5 + i / n * (W - 1), y + .5 + j / k * (H - 1)])
    for j in range(k):
        for i in range(n): a = j * (n + 1) + i; b = a + n + 1; F.append([[q, q, q] for q in (a, b, b + 1, a + 1)])
    g.b[osso]["poly_mesh"] = {"normalized_uvs": True, "positions": P, "normals": N, "uvs": U, "polys": F}
def fatia(im, c, n): w = im.shape[1]; a, b = round(w * c / n), round(w * (c + 1) / n); return im[:, a:b]
def manto(g, nome, pai, im, x, y, z, larg, alt, cols, lin, d, *, avesso=None, abre=0, inc=5, tras=1, mola=(1, 1), curva=0.0, esp=0.16, larg2=None, corta=None, fase=0):
    """um pano em colunas e gomos. cada gomo pende do de cima: a soma dos giros faz a onda. usa v.cx, v.cz e v.cv, a física do traje (ver FISICA)."""
    larg2 = larg2 or larg; h = alt / lin
    for c in range(cols):
        u = (c + .5) / cols - .5; cx = x + u * larg; wz = z - tras * curva * (2 * u) ** 2; col = fatia(im, c, cols) if tras > 0 else fatia(im, cols - 1 - c, cols); col = col if tras < 0 else fatia(im, cols - 1 - c, cols)[:, :]
        ant = pai; n = lin - (corta[c] if corta else 0)
        for l in range(n):
            py = y - l * h; w = (larg + (larg2 - larg) * (l + .5) / lin) / cols + 0.34; o = f"{nome}{c}_{l}"; g.osso(o, ant, (cx, py, wz), (inc * tras, 0, -u * abre * 2) if l == 0 else None); ant = o
            H = col.shape[0]; ped = col[round(H * l / lin):round(H * (l + 1) / lin)]; fora, dentro = ("south", "north") if tras > 0 else ("north", "south"); av = avesso(ped) if callable(avesso) else ped * np.array([.74, .74, .78, 1])
            lado = ped[:, :1] * np.array([.7, .7, .7, 1]); g.cubo(o, (cx - w / 2, py - h - .12, wz - esp / 2 + c % 2 * .03), (w, h + .12, esp), {fora: ped, dentro: av[:, ::-1], "east": lado, "west": lado, "up": None, "down": ped[-1:] * np.array([.6, .6, .6, 1])})
            k = (l + 1) / lin; A, B = mola; f = fase + c * 23; wl = (0.8 + 1.9 * k)
            g.anim[o] = {"rotation": [f"{round(tras * A * (0.34 + 0.66 * (l == 0)), 3)}*v.cx{'' if l else ''}+{round(tras * B * wl, 2)}*(1+v.cv*2.2)*math.sin(q.life_time*{95 + l * 3}-{l * 42 + f})", 0, f"{round(B * .5 * (1 + k), 2)}*v.cz*{round(.25 + .2 * (l == 0), 2)}+{round(B * wl * .55, 2)}*math.sin(q.life_time*71-{l * 38 + f})"]}
# física do pano: uma mola de verdade, quadro a quadro. cx levanta com a corrida e a queda, cz vai para o lado quando o corpo gira, cv é o vento
FISICA = ["v.cd=math.clamp(q.life_time-v.cw,0,0.08);", "v.cw=q.life_time;", "v.cm=math.clamp(q.modified_move_speed,0,1.4);", "v.ct=v.cm*(q.is_sprinting?34:20)+math.clamp(q.vertical_speed*-5.5,-6,74)+(q.is_sneaking?-16:0)+(q.is_swimming?30:0);", "v.cxv=v.cxv+((v.ct-v.cx)*46-v.cxv*8.5)*v.cd;", "v.cx=math.clamp(v.cx+v.cxv*v.cd,-22,92);", "v.cg=math.clamp(q.yaw_speed*0.35,-34,34);", "v.czv=v.czv+((v.cg-v.cz)*38-v.czv*6.5)*v.cd;", "v.cz=math.clamp(v.cz+v.czv*v.cd,-40,40);", "v.cv=v.cv+(v.cm-v.cv)*math.min(1,v.cd*5);"]
FISICA_INI = ["v.cw=0;", "v.cx=0;", "v.cxv=0;", "v.cz=0;", "v.czv=0;", "v.cv=0;"]

def gravar(pasta, rel, o):
    a = os.path.join(pasta, rel); os.makedirs(os.path.dirname(a), exist_ok=True); json.dump(o, open(a, "w"), ensure_ascii=False, separators=(",", ":"))
def anim(nome, ossos, loop=True, t=None): return {"format_version": "1.8.0", "animations": {nome: {"loop": loop, **({"animation_length": t} if t else {}), "bones": ossos}}}
