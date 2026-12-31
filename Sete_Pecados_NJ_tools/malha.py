"""Motor de arte do 7 Pecados NJ: malhas lisas (poly_mesh) por osso + texturas pintadas em células de um atlas.
Coordenadas de arquivo do Bedrock: x+ = esquerda do personagem, y+ = cima, z- = frente. 16 unidades = 1 bloco."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP = RAIZ + "/Sete_Pecados_NJ_BP", RAIZ + "/Sete_Pecados_NJ_RP"
NS = "nj7p"
sen, cos, PI = math.sin, math.cos, math.pi

def grava(p, o, compacto=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, **({"separators": (",", ":")} if compacto else {"indent": 2})); f.write("\n")

# ---------------------------------------------------------------- texturas
def ruido(h, w, sd=0, oit=4):
    g = np.random.default_rng(sd); s = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oit):
        n = 3 * 2 ** o; a = (g.random((n, n)) * 255).astype("uint8")
        s += np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), float) / 255 * amp; tot += amp; amp *= .55
    return s / tot
def uvg(h, w): y, x = np.mgrid[0:h, 0:w].astype(float); return x / max(1, w - 1), y / max(1, h - 1)
def mistura(a, b, k): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * np.clip(k, 0, 1)[..., None]
def rgba(c, al=255): c = np.clip(c, 0, 255); return np.dstack([c, np.broadcast_to(np.asarray(al, float), c.shape[:2])]).astype("uint8")
LUZ = 14   # alfa que o material emissivo lê como "brilha no escuro"; 255 = normal; 0 = furo

def metal(h, w, cor, sd=0, borda=True):
    u, v = uvg(h, w); n = ruido(h, w, sd); risco = ruido(h, 4, sd + 5, 5); risco = np.asarray(Image.fromarray((risco * 255).astype("uint8")).resize((w, h)), float) / 255
    k = .78 + .34 * np.sin(v * PI) ** 2 + (n - .5) * .16 + (risco - .5) * .16; a = np.array(cor, float) * k[..., None]
    a += 95 * np.exp(-((v - .32) / .07) ** 2)[..., None] + 30 * np.exp(-((v - .72) / .05) ** 2)[..., None]
    if borda: b = max(1, h // 20); a[:b] *= .55; a[-b:] *= .5
    return rgba(a)
def filigrana(h, w, cor, fundo, sd=0):
    im = Image.fromarray(metal(h, w, fundo, sd)).convert("RGBA"); S = 4; m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m)
    for i in range(-1, 5):
        for s in (1, -1):
            cx = (i + .5) * w * S / 4; pts = [(cx + s * t * 9 * cos(t * 1.5) * w / 64 * S / 3, h * S / 2 + s * t * 9 * sen(t * 1.5) * h / 64 * S / 3) for t in np.linspace(.2, 4.6, 60)]
            d.line(pts, fill=255, width=max(2, int(S * h / 30)))
    d.rectangle([0, h * S * .05, w * S, h * S * .1], fill=255); d.rectangle([0, h * S * .9, w * S, h * S * .95], fill=255)
    m = m.resize((w, h), Image.LANCZOS); som = Image.new("RGBA", (w, h), (0, 0, 0, 255)); im.paste(som, (1, 1), m.point(lambda q: int(q * .5))); im.paste(Image.fromarray(metal(h, w, cor, sd + 1, False)).convert("RGBA"), (0, 0), m); im.putalpha(255); return np.asarray(im)
def pano(h, w, cor, sd=0, fio=6, escuro=.55):
    u, v = uvg(h, w); y, x = np.mgrid[0:h, 0:w]; n = ruido(h, w, sd); dob = np.sin(u * 13 + n * 5 + v * 2)
    k = .92 + dob * .1 + (n - .5) * .22 + (((x + y) % 2) * 2 - 1) * .025; k *= 1 - (1 - escuro) * np.clip(np.abs(v - .5) * 2 - .55, 0, 1); return rgba(np.array(cor, float) * k[..., None])
def trico(h, w, cor, luz, sd=0, col=8):
    """ponto de tricô em V, para o cachecol"""
    y, x = np.mgrid[0:h, 0:w].astype(float); p = w / col; cx = (x % p) / p - .5; yy = (y + np.abs(cx) * p * 1.1) % (p * .8) / (p * .8)
    k = .58 + .55 * np.sin(yy * PI) * np.cos(cx * PI * .86) + (ruido(h, w, sd) - .5) * .22; k[np.abs(cx) < .5 / p + .01] *= .72; return rgba(mistura(np.array(cor) * .45, luz, k))
def brilho(h, w, cor, centro=(255, 255, 255), al=LUZ, eixo="v"):
    u, v = uvg(h, w); t = np.abs((v if eixo == "v" else u) - .5) * 2; return rgba(mistura(centro, cor, t ** .8), al)
def gema(h, w, cor, al=70):
    u, v = uvg(h, w); f = np.abs(((u * 3 + v * 2) % 1) - .5) + np.abs(((u * 2 - v * 3) % 1) - .5); a = mistura(np.array(cor) * .4, cor, f * 1.2); a += 170 * np.exp(-(np.hypot(u - .3, v - .28) / .16) ** 2)[..., None]; return rgba(a, al)
def cristal(h, w, cor, claro, sd=0, al=90):
    u, v = uvg(h, w); n = ruido(h, w, sd, 5); a = mistura(np.array(cor) * .7, claro, (1 - v) * .55 + (n - .5) * .9 + .12); ln = np.abs(((u * 2.3 + v * .8 + n * .5) % 1) - .5) < .035; a[ln] = np.array(claro) * .5 + 127; return rgba(a, al)
def cosmos(h, w, a1, a2, a3, sd=0, estrelas=.014, al=60):
    n, m = ruido(h, w, sd, 5), ruido(h, w, sd + 9, 5); u, v = uvg(h, w); n[:, -w // 8:] = n[:, -w // 8:] * (1 - np.linspace(0, 1, w // 8)) + n[:, :1] * np.linspace(0, 1, w // 8)
    a = np.ones((h, w, 3)) * np.array(a1, float); a = mistura(a, a2, (n - .42) * 3.2); a = mistura(a, a3, (m - .5) * 3.4); al = np.full((h, w), float(al)); g = np.random.default_rng(sd).random((h, w)); a[g < estrelas] = (255, 246, 226); al[g < estrelas] = LUZ
    return rgba(a, al)
def madeira(h, w, cor, sd=0): u, v = uvg(h, w); n = ruido(h, w, sd, 5); f = np.sin((v * 9 + n * 3) * PI); return rgba(np.array(cor, float) * (.85 + f * .13 + (n - .5) * .35)[..., None])
def osso_tex(h, w, cor, sd=0): n = ruido(h, w, sd, 6); u, v = uvg(h, w); f = np.abs(((n * 4) % 1) - .5) < .05; a = np.array(cor, float) * (.86 + (n - .5) * .55)[..., None]; a[f] *= .62; return rgba(a)

def runas(R, cor, claro, modo=0, dentes=12):
    """círculo mágico: anéis, runas e polígono estrelado, tudo luminoso; fora do traço é furo"""
    S = 4; T = R * S; m = Image.new("L", (T, T), 0); d = ImageDraw.Draw(m); c = T / 2; g = np.random.default_rng(40 + modo)
    def anel(r, l): d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=max(1, int(l)))
    def pol(n, passo, r, l, f=0):
        P = [(c + r * sen(2 * PI * (i * passo) / n + f), c - r * cos(2 * PI * (i * passo) / n + f)) for i in range(n + 1)]; d.line(P, fill=255, width=int(l))
    e = T / 200; anel(c * .97, 3 * e); anel(c * .92, 1.4 * e); anel(c * .74, 2 * e)
    for i in range(24):   # runas
        t = 2 * PI * i / 24; r = c * .83; h, w = c * .062, c * .036; X, Y = c + r * sen(t), c - r * cos(t); Q = lambda a, b: (X + a * cos(t) - b * sen(t), Y + a * sen(t) + b * cos(t))
        for _ in range(3): d.line([Q((g.integers(0, 3) - 1) * w, (g.integers(0, 3) - 1) * h), Q((g.integers(0, 3) - 1) * w, (g.integers(0, 3) - 1) * h)], fill=255, width=int(2 * e))
        d.line([Q(0, -h), Q(0, h)], fill=255, width=int(2 * e))
    if modo == 0: pol(6, 2, c * .74, 2 * e); pol(6, 2, c * .74, 2 * e, PI / 6 * 2); anel(c * .43, 2.4 * e); pol(8, 3, c * .41, 1.6 * e); anel(c * .14, 3 * e)
    elif modo == 1:    # relógio
        for i in range(60): t = 2 * PI * i / 60; a, b = c * (.62 if i % 5 == 0 else .68), c * .74; d.line([(c + a * sen(t), c - a * cos(t)), (c + b * sen(t), c - b * cos(t))], fill=255, width=int((4 if i % 5 == 0 else 1.6) * e))
        anel(c * .55, 1.6 * e); pol(12, 5, c * .54, 1.2 * e); anel(c * .1, 4 * e)
    elif modo == 2:    # folhas / flor
        for i in range(8):
            t = 2 * PI * i / 8; P = [(c + r_ * c * sen(t + a), c - r_ * c * cos(t + a)) for r_, a in [(.1, 0), (.35, .26), (.55, .2), (.73, 0), (.55, -.2), (.35, -.26), (.1, 0)]]; d.line(P, fill=255, width=int(2.4 * e)); d.line([P[0], P[3]], fill=255, width=int(1.4 * e))
        anel(c * .13, 3 * e)
    elif modo == 3:    # maldição: olho e correntes
        pol(5, 2, c * .74, 2.6 * e); d.polygon([(c - c * .34, c), (c, c - c * .2), (c + c * .34, c), (c, c + c * .2)], outline=255, width=int(3 * e)); d.ellipse([c - c * .11, c - c * .16, c + c * .11, c + c * .16], fill=255)
    elif modo == 4:    # trísceles das deusas
        for k in range(3):
            f = 2 * PI * k / 3; P = [(c + r * c * sen(f + a), c - r * c * cos(f + a)) for r, a in [(.02 + .6 * t, 2.6 * t * t) for t in np.linspace(0, 1, 40)]]; P += [(P[-1][0] + (c * .14 * (1 - q)) * cos(f + 2.6 + 5.2 * q) - c * .14 * cos(f + 2.6), P[-1][1] + (c * .14 * (1 - q)) * sen(f + 2.6 + 5.2 * q) - c * .14 * sen(f + 2.6)) for q in np.linspace(0, .85, 24)]; d.line(P, fill=255, width=int(8 * e), joint="curve")
        anel(c * .1, 5 * e); anel(c * .69, 1.4 * e)
    elif modo == 5:    # sol: raios retos e ondulados
        d.ellipse([c - c * .26, c - c * .26, c + c * .26, c + c * .26], outline=255, width=int(5 * e)); anel(c * .17, 1.6 * e)
        for i in range(16):
            f = 2 * PI * i / 16; r1 = .72 if i % 2 == 0 else .56; w = .075; d.polygon([(c + .3 * c * sen(f - w), c - .3 * c * cos(f - w)), (c + r1 * c * sen(f), c - r1 * c * cos(f)), (c + .3 * c * sen(f + w), c - .3 * c * cos(f + w))], fill=255 if i % 2 == 0 else 0, outline=255)
    elif modo == 6:    # terra: hexágonos encaixados
        for r in (.74, .56, .38, .2): pol(6, 1, c * r, 3 * e, PI / 6 * (int(r * 100) % 4 > 1))
        for i in range(6): f = 2 * PI * i / 6; d.line([(c + .2 * c * sen(f), c - .2 * c * cos(f)), (c + .74 * c * sen(f), c - .74 * c * cos(f))], fill=255, width=int(2.4 * e))
    m = m.resize((R, R), Image.LANCZOS); h = np.asarray(m.filter(ImageFilter.GaussianBlur(R / 90)), float) / 255; k = np.asarray(m, float) / 255
    a = mistura(cor, claro, k * 1.1); al = np.where(k > .28, LUZ, 0); al = np.where((k <= .28) & (h > .2), 40, al); return rgba(a, al)

class Atlas:
    def __init__(s, n=512): s.n, s.A, s.x, s.y, s.h, s.c = n, np.zeros((n, n, 4), "uint8"), 0, 0, 0, {}
    def poe(s, nome, a):
        h, w = a.shape[:2]
        if s.x + w > s.n: s.x, s.y, s.h = 0, s.y + s.h, 0
        assert s.y + h <= s.n, "atlas cheio: " + nome
        s.A[s.y:s.y + h, s.x:s.x + w] = a; s.c[nome] = (s.x, s.y, w, h); s.x += w; s.h = max(s.h, h)
    def uv(s, nome, u, v): x, y, w, h = s.c[nome]; m = .02; return [round((x + .5 + (w - 1) * u) / s.n, 5), round(1 - (y + .5 + (h - 1) * v) / s.n, 5)]
    def salva(s, nome): p = f"{RP}/textures/{nome}.png"; os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray(s.A).save(p, optimize=True)

# ---------------------------------------------------------------- malhas
class Modelo:
    def __init__(s, ident, atlas, caixa=(4, 4, 1)): s.id, s.a, s.caixa, s.o = ident, atlas, caixa, {}; s.q = 0
    def osso(s, nome, piv=(0, 0, 0), pai=None, rot=None, **k): s.o[nome] = dict(name=nome, pivot=list(piv), **({"parent": pai} if pai else {}), **({"rotation": list(rot)} if rot else {}), **k); return nome
    def grade(s, osso, pts, cel, fora=None, facetas=False, rep=(1, 1), troca=False):
        """pts[i][j] = ponto; i corre no u da célula e j no v. fora = centro de onde a normal aponta para longe (ou 'eixo:x|y|z')."""
        P = np.array(pts, float); nu, nv = P.shape[0] - 1, P.shape[1] - 1; b = s.o[osso].setdefault("poly_mesh", {"normalized_uvs": True, "positions": [], "normals": [], "uvs": [], "polys": []})
        du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
        if np.allclose(P[0], P[-1], atol=1e-6) and nu > 2: du[0] = du[-1] = (P[1] - P[-2]) / 2
        if np.allclose(P[:, 0], P[:, -1], atol=1e-6) and nv > 2: dv[:, 0] = dv[:, -1] = (P[:, 1] - P[:, -2]) / 2
        N = np.cross(du, dv)
        for j, viz in ((0, 1), (nv, nv - 1)):      # pontas que viram um ponto só
            ruim = np.linalg.norm(N[:, j], axis=1) < 1e-9; N[ruim, j] = N[ruim, viz]
        def vira(n, c):
            if fora is None: return n
            if isinstance(fora, str): e = "xyz".index(fora[-1]); k = c.copy(); k[e] = 0; o = c - 0; o = k
            else: o = c - np.array(fora, float)
            return n if np.dot(n, o) >= 0 else -n
        un = lambda n: n / (np.linalg.norm(n) or 1); r3 = lambda v: [round(float(x), 3) for x in v]; R = lambda f: f - math.floor(f) if f % 1 else (1. if f else 0.)
        bp, bn, bu, bf = b["positions"], b["normals"], b["uvs"], b["polys"]; ip = {}; 
        def pos(i, j):
            if (i, j) not in ip: ip[i, j] = len(bp); bp.append(r3(P[i, j]))
            return ip[i, j]
        for i in range(nu):
            for j in range(nv):
                ks = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; c = P[i:i + 2, j:j + 2].reshape(-1, 3).mean(0); f = []
                if facetas: n = un(vira(np.cross(P[i + 1, j + 1] - P[i, j], P[i, j + 1] - P[i + 1, j]), c)); bn.append(r3(n))
                u0, u1, v0, v1 = i / nu * rep[0], (i + 1) / nu * rep[0], j / nv * rep[1], (j + 1) / nv * rep[1]; ku, kv = math.floor(u0 + 1e-6), math.floor(v0 + 1e-6); U = {i: u0 - ku, i + 1: min(1, u1 - ku)}; V = {j: v0 - kv, j + 1: min(1, v1 - kv)}
                for a, d in ks:
                    if not facetas: bn.append(r3(un(vira(N[a, d], P[a, d]))))
                    bu.append(s.a.uv(cel, *( (V[d], U[a]) if troca else (U[a], V[d])))); f.append([pos(a, d), len(bn) - 1, len(bu) - 1])
                bf.append(f); s.q += 1
    # formas prontas -------------------------------------------------------
    def torno(s, osso, perfil, cel, c=(0, 0, 0), eixo="y", seg=16, rep=(1, 1), amassa=(1, 1), facetas=False, fase=0, onda=None):
        """gira o perfil [(raio, altura)] em volta do eixo"""
        G = []
        for i in range(seg + 1):
            t = 2 * PI * (i % seg) / seg + fase; L = []
            for r, h in perfil:
                k = onda(t, r) if onda else 0; a, b = r * cos(t) * amassa[0], r * sen(t) * amassa[1]; p = {"y": (a, h + k, b), "z": (a, b, h), "x": (h, a, b)}[eixo]; L.append([p[q] + c[q] for q in range(3)])
            G.append(L)
        ce = [c[0], c[1], c[2]]; md = sum(h for _, h in perfil) / len(perfil); ce["xyz".index(eixo)] += md
        if facetas or True: s.grade(osso, G, cel, fora=None if False else ("eixo:" + eixo if tuple(c) == (0, 0, 0) and False else ce), rep=rep, facetas=facetas)
    def esfera(s, osso, r, cel, c=(0, 0, 0), seg=18, an=10, rep=(1, 1), estica=(1, 1, 1)):
        G = [[[c[0] + estica[0] * r * sen(PI * j / an) * cos(2 * PI * (i % seg) / seg), c[1] + estica[1] * r * cos(PI * j / an), c[2] + estica[2] * r * sen(PI * j / an) * sen(2 * PI * (i % seg) / seg)] for j in range(an + 1)] for i in range(seg + 1)]; s.grade(osso, G, cel, fora=c, rep=rep)
    def tubo(s, osso, cam, raios, cel, seg=8, rep=(1, 1), fecha=False, chato=1, facetas=False, sobe=(0, 1, 0)):
        """tubo ao longo de um caminho; raios = número ou lista; chato = achata a seção na direção 'sobe'"""
        C = np.array(cam, float); n = len(C); R = [raios] * n if np.isscalar(raios) else raios; T = np.gradient(C, axis=0)
        if fecha: T[0] = T[-1] = C[1] - C[-2]
        F = []
        for i in range(n):
            t = T[i] / (np.linalg.norm(T[i]) or 1); up = np.array(sobe, float); up -= t * np.dot(up, t)
            if np.linalg.norm(up) < 1e-3: up = np.array([1, 0, 0.]) - t * t[0]
            up /= np.linalg.norm(up); F.append((up, np.cross(t, up)))
        G = [[C[i] + R[i] * (F[i][0] * sen(2 * PI * (j % seg) / seg) * chato + F[i][1] * cos(2 * PI * (j % seg) / seg)) for j in range(seg + 1)] for i in range(n)]
        # normal para fora: compara com o centro da seção
        P = np.array(G); b0 = len(s.o[osso].get("poly_mesh", {}).get("normals", [])); s.grade(osso, G, cel, rep=rep, facetas=facetas); N = s.o[osso]["poly_mesh"]["normals"]; k = b0
        for i in range(n - 1):
            for j in range(seg):
                for a, d in ([(i, j)] if facetas else [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                    if np.dot(N[k], P[a, d] - C[a]) < 0: N[k] = [-x for x in N[k]]
                    k += 1
    def lamina(s, osso, sec, cel, c=(0, 0, 0), sulco=.0):
        """lâmina de seção em losango ao longo de z: sec = [(z, meia largura em x, meia espessura em y)]"""
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            G = [[[c[0] + sx * w * k, c[1] + sy * (e * (1 - k) + (sulco * e * .5 if k == .5 else 0)), c[2] + z] for k in (0, .5, 1)] for z, w, e in sec]; s.grade(osso, G, cel, fora=(c[0], c[1], c[2] + sum(q[0] for q in sec) / len(sec)), facetas=True)
    def cristal(s, osso, base, topo, r, cel, lados=6, cint=.62):
        A, B = np.array(base, float), np.array(topo, float); s.tubo(osso, [A, A + (B - A) * .02, A + (B - A) * cint, B], [.01, r * .8, r, .01], cel, seg=lados, facetas=True)
    def placa(s, osso, cantos, cel): a, b, c, d = cantos; s.grade(osso, [[a, d], [b, c]], cel, facetas=True)
    def quad(s, osso, P, cel, uv=(0, 0, 1, 1)):
        """face chata: P = [sup-esq, sup-dir, inf-dir, inf-esq] vistos de fora; uv em fração da célula"""
        b = s.o[osso].setdefault("poly_mesh", {"normalized_uvs": True, "positions": [], "normals": [], "uvs": [], "polys": []}); A = np.array(P, float); n = np.cross(A[1] - A[0], A[3] - A[0]); n = n / (np.linalg.norm(n) or 1); b["normals"].append([round(float(x), 3) for x in n]); f = []; u0, v0, u1, v1 = uv
        for q, (u, v) in zip(A, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): b["positions"].append([round(float(x), 3) for x in q]); b["uvs"].append(s.a.uv(cel, u, v)); f.append([len(b["positions"]) - 1, len(b["normals"]) - 1, len(b["uvs"]) - 1])
        b["polys"].append(f); s.q += 1
    def caixa_(s, osso, o, t, faces, inf=0):
        """caixa com uma célula por face: faces = {n,s,e,w,u,d: célula ou (célula, uv)}; n = frente (z-), e = x-, w = x+"""
        X0, Y0, Z0 = [o[i] - inf for i in range(3)]; X1, Y1, Z1 = [o[i] + t[i] + inf for i in range(3)]
        Q = dict(n=[(X0, Y1, Z0), (X1, Y1, Z0), (X1, Y0, Z0), (X0, Y0, Z0)], s=[(X1, Y1, Z1), (X0, Y1, Z1), (X0, Y0, Z1), (X1, Y0, Z1)], e=[(X0, Y1, Z1), (X0, Y1, Z0), (X0, Y0, Z0), (X0, Y0, Z1)], w=[(X1, Y1, Z0), (X1, Y1, Z1), (X1, Y0, Z1), (X1, Y0, Z0)], u=[(X0, Y1, Z1), (X1, Y1, Z1), (X1, Y1, Z0), (X0, Y1, Z0)], d=[(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X0, Y0, Z1)]); C = np.array([(X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2])
        for k, c in faces.items():
            if not c: continue
            c, uv = c if isinstance(c, tuple) else (c, (0, 0, 1, 1)); s.quad(osso, Q[k], c, uv); N = s.o[osso]["poly_mesh"]["normals"]
            if np.dot(N[-1], np.mean(np.array(Q[k], float), 0) - C) < 0: N[-1] = [-x for x in N[-1]]
    def rocha(s, osso, r, cel, c=(0, 0, 0), sd=0, seg=8, an=5, estica=(1, 1, 1), bruto=.34):
        """pedregulho facetado"""
        g = np.random.default_rng(sd); K = 1 - bruto / 2 + bruto * g.random((seg, an + 1)); G = [[[c[0] + estica[0] * r * (K[i % seg][j] if 0 < j < an else 1) * sen(PI * j / an) * cos(2 * PI * (i % seg) / seg + j), c[1] + estica[1] * r * (K[i % seg][j] if 0 < j < an else .9) * cos(PI * j / an), c[2] + estica[2] * r * (K[i % seg][j] if 0 < j < an else 1) * sen(PI * j / an) * sen(2 * PI * (i % seg) / seg + j)] for j in range(an + 1)] for i in range(seg + 1)]; s.grade(osso, G, cel, fora=c, facetas=True)
    def json(s): return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry." + s.id, "texture_width": s.a.n, "texture_height": s.a.n, "visible_bounds_width": s.caixa[0], "visible_bounds_height": s.caixa[1], "visible_bounds_offset": [0, s.caixa[2], 0]}, "bones": list(s.o.values())}]}
    def salva(s, arq=None): grava(f"{RP}/models/entity/{arq or s.id.replace('.', '_') + '.geo'}.json", s.json(), True); return s.q
