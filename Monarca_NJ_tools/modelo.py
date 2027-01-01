"""Oficina de modelos: ossos, cubos, tintas e mapa de pintura montado sozinho (uma face de cubo por pedaço de textura)."""
from base import *
from PIL import ImageDraw

def _borda(a, cor, f=.7, fundo=.45):
    h, w = a.shape[:2]
    if h < 4 or w < 4: return a
    c = np.array(cor, float); a[0, :, :3] = a[0, :, :3] * (1 - f) + c * f; a[:, 0, :3] = a[:, 0, :3] * (1 - f * .6) + c * f * .6; a[-1, :, :3] *= fundo; a[:, -1, :3] *= fundo + .15; return a
def _base(h, w, sd, baixo, alto, face, grao=.9):
    n = ruido(h, w, sd, 4); y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); k = {"up": 1.3, "down": .45}.get(face, 1.)
    t = np.clip((1 - y) * .55 + (n - .5) * grao + .18, 0, 1)[..., None] if face not in ("up", "down") else np.clip(n * 1.1, 0, 1)[..., None]
    return np.dstack([(np.array(baixo, float) + (np.array(alto, float) - np.array(baixo, float)) * t) * k, np.full((h, w), 255.)])
def _veia(a, sd, cor, q=.5):
    h, w = a.shape[:2]
    if h < 7 or w < 7: return a
    r = np.abs(ruido(h, w, sd + 7, 3, 2) - .5); m = ruido(h, w, sd + 11, 2, 2) > 1 - q * .5; f = (r < .012) & m; g = (r < .04) & m & ~f; c = np.array(cor, float)
    a[g, :3] = a[g, :3] * .5 + c * .3; a[f, :3] = c; a[f, 3] = LUZ + 24; return a
class Tinta:
    """cada tinta devolve os pixels de uma face: (altura, largura, rgba)"""
    def __init__(s, luz=(176, 92, 255), miolo=(246, 226, 255), baixo=(9, 6, 17), alto=(47, 33, 80), borda=(98, 62, 168)): s.luz, s.miolo, s.baixo, s.alto, s.borda = luz, miolo, baixo, alto, borda
    def pele(s, h, w, sd, f): return _veia(_borda(_base(h, w, sd, s.baixo, s.alto, f), s.borda, .55), sd, s.luz, .5)
    def liso(s, h, w, sd, f): return _borda(_base(h, w, sd, s.baixo, s.alto, f, .6), s.borda, .3)
    def placa(s, h, w, sd, f):
        """chapa de armadura: chanfro claro, friso gravado e rebites"""
        a = _base(h, w, sd, [x * 1.1 for x in s.baixo], [x * 1.45 for x in s.alto], f, .35); _borda(a, [min(255, x * 1.35) for x in s.borda], .85, .3)
        if h > 11 and w > 11:
            k = max(2, min(h, w) // 7); a[k, k:-k, :3] *= .35; a[-k - 1, k:-k, :3] *= .35; a[k:-k, k, :3] *= .35; a[k:-k, -k - 1, :3] *= .35; a[k + 1, k + 1:-k - 1, :3] += 26
            for y in (k // 2, h - 1 - k // 2):
                for x in (k // 2, w - 1 - k // 2): a[y, x, :3] = [min(255, q * 1.7) for q in s.borda]
        return a
    def gravada(s, h, w, sd, f):
        """chapa com runa acesa no meio"""
        a = s.placa(h, w, sd, f)
        if h > 9 and w > 7 and f in ("north", "south"):
            g = np.random.default_rng(sd); cx, cy = w / 2, h / 2; y, x = np.mgrid[0:h, 0:w] + .5; r = min(h, w) * .3; d = np.abs(np.hypot((x - cx), (y - cy) * .8) - r); m = d < .6
            for _ in range(3): an = g.integers(0, 4) * PI / 4; m |= (np.abs((x - cx) * sen(an) - (y - cy) * cos(an)) < .55) & (np.hypot(x - cx, y - cy) < r)
            a[m, :3] = s.luz; a[m, 3] = LUZ + 10
        return a
    def luzes(s, h, w, sd, f):
        n = ruido(h, w, sd, 3)[..., None]; a = np.array(s.luz, float) * (.62 + n * .5) + (np.array(s.miolo, float) - np.array(s.luz, float)) * np.clip(n * 2 - 1, 0, 1); return np.dstack([a, np.full((h, w), float(LUZ))])
    def brasa(s, h, w, sd, f):
        """carvão rachado com luz por dentro"""
        a = _base(h, w, sd, s.baixo, s.alto, f); r = np.abs(ruido(h, w, sd + 5, 3, 3) - .5); g = r < .11; q = r < .045; a[g, :3] = np.array(s.luz) * .55; a[g, 3] = 90; a[q, :3] = s.luz; a[q, 3] = LUZ; return a
    def cristal(s, h, w, sd, f):
        y, x = np.mgrid[0:h, 0:w] / max(h, w); t = np.clip(1 - np.linspace(0, 1, h)[:, None] * np.ones((1, w)) + (np.floor((x * 3 + y * 2) * 2) % 2) * .18 - .1, 0, 1)[..., None]
        a = np.array(s.baixo, float) * 1.6 + (np.array(s.luz, float) - np.array(s.baixo, float) * 1.6) * t ** 2.2; a += np.clip(t - .86, 0, 1) * 5 * (np.array(s.miolo, float) - a); return np.dstack([a, 255 - t[..., 0] * (255 - LUZ)])
    def lamina(s, h, w, sd, f):
        """aço de sombra com o fio aceso"""
        a = _base(h, w, sd, s.baixo, s.alto, f, .3)
        if w >= 3: e = max(1, w // 7); a[:, :e, :3] = s.miolo; a[:, :e, 3] = LUZ; a[:, e:e * 2, :3] = s.luz; a[:, e:e * 2, 3] = LUZ + 10; a[:, -e:, :3] = s.luz; a[:, -e:, 3] = LUZ + 10; c = w // 2; a[:, c:c + 1, :3] *= .4
        else: a[..., :3] = s.luz; a[..., 3] = LUZ
        return a
    def manto(s, h, w, sd, f, rasgo=.0):
        """pano com dobras; 'rasgado' abre a barra"""
        x = np.linspace(0, 1, w)[None, :] * np.ones((h, 1)); d = np.sin(x * w * .55 + ruido(h, w, sd, 2, 2) * 7); a = _base(h, w, sd, s.baixo, s.alto, f, .4); a[..., :3] *= (1 + d * .38)[..., None]; a[0:1, :, :3] += 16
        if rasgo and f in ("north", "south", "east", "west"):
            g = np.random.default_rng(sd // 4); pts = g.random(max(3, w // 4 + 2)); c = np.interp(np.arange(w), np.linspace(0, w - 1, len(pts)), pts) * rasgo * h; y = np.arange(h)[:, None] * np.ones((1, w)); lim = h - c[None, :]
            b = (y > lim - 2.2) & (y <= lim); a[b, :3] = s.luz; a[b, 3] = LUZ + 20; a[y > lim] = 0
        return a
    def rasgado(s, h, w, sd, f): return s.manto(h, w, sd, f, .55)
    def asa(s, h, w, sd, f):
        """membrana com nervuras acesas e barra roída"""
        a = _base(h, w, sd, [x * .8 for x in s.baixo], [x * .9 for x in s.alto], "north", .7); y, x = np.mgrid[0:h, 0:w]; X, Y = x / w, y / h
        for k in (.18, .42, .66, .9): m = np.abs(X - k * (1 - (1 - Y) * .55) - .02) < .8 / max(8, w) + .006; a[m, :3] = np.array(s.luz) * .8; a[m, 3] = LUZ + 30
        r = .12 * np.abs(np.sin(X * PI * 4.2)) + ruido(h, w, sd + 2, 3) * .08; lim = 1 - r; b = (Y > lim - .035) & (Y <= lim); a[b, :3] = s.luz; a[b, 3] = LUZ; a[Y > lim] = 0
        fu = ruido(h, w, sd + 9, 3, 4) > .74; a[fu & (Y > .35)] = 0; return a
    def veu(s, h, w, sd, f):
        """asa de inseto: malha fina de luz com furos"""
        y, x = np.mgrid[0:h, 0:w]; g = ((x + y // 2) % 5 == 0) | ((x * 2 - y) % 11 == 0) | (x < 1) | (y < 1) | (x >= w - 1) | (y >= h - 1); a = np.zeros((h, w, 4)); a[g, :3] = s.luz; a[g, 3] = LUZ
        m = (~g) & ((x + y) % 2 == 0); a[m, :3] = np.array(s.luz) * .35; a[m, 3] = 60; e = (((x / w - .5) / .5) ** 2 + ((y / h - .5) / .5) ** 2) > 1.02; a[e] = 0; return a
    def orbe(s, h, w, sd, f):
        """globo preto com galáxia roxa presa dentro"""
        y, x = np.mgrid[0:h, 0:w]; u, v = x / w * 2 * PI, y / h * PI; X, Y, Z = np.sin(v) * np.sin(u), np.cos(v), np.sin(v) * np.cos(u); n = np.zeros((h, w)); g = np.random.default_rng(sd)
        for _ in range(26): d = g.normal(size=3); d /= np.linalg.norm(d); n += np.sin((X * d[0] + Y * d[1] + Z * d[2]) * g.uniform(3, 11) + g.uniform(0, 6)) * g.uniform(.3, 1)
        n /= 5; esp = np.sin(np.arctan2(X, Z) * 2 + Y * 5 + n * 1.6); k = np.clip(esp * .55 + n * .5, 0, 1)[..., None]; a = np.array((6, 3, 14.)) + (np.array(s.luz, float) * .85 - 6) * k ** 1.7; q = k[..., 0] > .78; a[q] = s.luz; al = 255 - np.clip(k[..., 0] * 1.5, 0, 1) * (255 - LUZ); e = g.random((h, w)) > .992; a[e] = s.miolo; al[e] = LUZ; c = k[..., 0] > .93; a[c] = s.miolo; return np.dstack([a, al])
    def casca(s, h, w, sd, f):
        """fiapos de névoa soltos em volta"""
        r = np.abs(ruido(h, w, sd, 3, 3) - .5); a = np.zeros((h, w, 4)); m = (r < .05) & (ruido(h, w, sd + 4, 2, 2) > .46); a[m, :3] = np.array(s.luz) * .7; a[m, 3] = LUZ; b = (r < .016) & m; a[b, :3] = s.miolo; a[:, -1] = a[:, 0]; return a
    def cupula(s, h, w, sd, f):
        """céu de eclipse: treliça de losangos, runas e barra acesa; o resto é furo"""
        y, x = np.mgrid[0:h, 0:w]; a = np.zeros((h, w, 4)); p = w / 24; d1 = np.abs(((x + y * 1.0) / p) % 1 - .5); d2 = np.abs(((x - y * 1.0) / p) % 1 - .5); e = .5 - .75 / p; m = (d1 > e) | (d2 > e); a[m, :3] = np.array(s.luz) * .75; a[m, 3] = LUZ
        g = np.random.default_rng(sd)
        for i in range(24):
            for j in range(int(h / p)):
                if g.random() > .72:
                    cx, cy = int((i + .5) * p), int((j + .5) * p); r = int(p * .22)
                    for _ in range(4):
                        x0, y0 = g.integers(-r, r + 1, 2); x1, y1 = g.integers(-r, r + 1, 2)
                        for t in np.linspace(0, 1, 2 * r + 2): yy, xx = int(cy + y0 + (y1 - y0) * t), int(cx + x0 + (x1 - x0) * t) % w; a[min(h - 1, max(0, yy))][xx] = (*s.miolo, LUZ)
        for k in (.55, .8, .97): b = np.abs(y / h - k) < .008; a[b, :3] = s.miolo; a[b, 3] = LUZ
        a[y < h * .03] = (*s.luz, LUZ); return a
    def circulo(s, h, w, sd, f):
        """círculo de invocação: anéis, lua minguante, estrela de sete pontas e runas"""
        S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = w * S / 2; L = (*[int(v) for v in s.luz], LUZ); M = (*[int(v) for v in s.miolo], LUZ); P = lambda r, a: (R + r * R * cos(a), R + r * R * sen(a)); e = max(2, w * S // 130)
        an = lambda r, c=L, g=1: d.ellipse([R - r * R, R - r * R, R + r * R, R + r * R], outline=c, width=int(e * g))
        an(.985, L, 2); an(.93, M, .8); an(.76, L, 1.3); an(.5, L); an(.3, M, 1.2); pts = [P(.76, 2 * PI * i * 3 / 7 - PI / 2) for i in range(8)]; d.line(pts, fill=L, width=int(e * 1.3))
        for i in range(7): x, y = P(.76, 2 * PI * i / 7 - PI / 2); q = R * .055; d.ellipse([x - q, y - q, x + q, y + q], fill=(14, 6, 30, 255), outline=M, width=e)
        g = np.random.default_rng(sd)
        for i in range(28):
            a = 2 * PI * (i + .5) / 28; o = [P(.79 + g.random() * .11, a + (g.random() - .5) * .13) for _ in range(4)]; d.line(o, fill=M if i % 4 == 0 else L, width=max(2, int(e * .8)))
        d.ellipse([R * .74, R * .74, R * 1.26, R * 1.26], fill=L); d.ellipse([R * .84, R * .7, R * 1.3, R * 1.16], fill=(0, 0, 0, 0)); [d.line([P(.52, 2 * PI * i / 24), P(.57 + .05 * (i % 2), 2 * PI * i / 24)], fill=L, width=e) for i in range(24)]
        a = np.asarray(im.resize((w, h), Image.LANCZOS), float).copy(); m = a[..., 3] > 4; a[~m] = 0; a[m, 3] = LUZ; return a
    def poca(s, h, w, sd, f):
        """poço de sombra: borda roída e acesa, fundo preto"""
        y, x = np.mgrid[0:h, 0:w] + .5; X, Y = x / w * 2 - 1, y / h * 2 - 1; r = np.hypot(X, Y); n = ruido(h, w, sd, 4); lim = .74 + (n - .5) * .55; a = np.zeros((h, w, 4)); m = r < lim; a[m] = (5, 2, 12, 255); b = m & (r > lim - .07); a[b, :3] = s.luz; a[b, 3] = LUZ; c = m & (r > lim - .022); a[c, :3] = s.miolo
        v = (np.abs(ruido(h, w, sd + 3, 3) - .5) < .02) & (r < lim - .1); a[v, :3] = np.array(s.luz) * .7; a[v, 3] = LUZ; return a
    def feixe(s, h, w, sd, f):
        """colunas de luz subindo, comidas nas pontas"""
        g = np.random.default_rng(sd); a = np.zeros((h, w, 4)); 
        for _ in range(w // 2):
            x = int(g.normal(w / 2, w / 6)); 
            if 0 <= x < w: y0 = int(g.random() * h * .6); a[y0:h, x, :3] = s.miolo if g.random() > .7 else s.luz; a[y0:h, x, 3] = LUZ
        return a
    def furo(s, h, w, sd, f): return np.zeros((h, w, 4))

def olho(a, cx, cy, w, h, lado=1, luz=(190, 110, 255), miolo=(250, 232, 255), halo=(112, 30, 220)):
    """fenda de luz inclinada, com miolo branco e halo"""
    H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W] + .5; X = (x / W - cx) / (w / 2); Y = (y / H - cy) / (h / 2); Y = Y + X * .45 * lado; d = X ** 2 + Y ** 2
    if w * W < 3.5 or h * H < 2.5: d = np.maximum(np.abs((x / W - cx) * W) / max(1, w * W / 2), np.abs((y / H - cy) * H) / max(1, h * H / 2)) ** 2
    q = np.clip(1.9 - d, 0, 1)[..., None] * .75; a[..., :3] = a[..., :3] * (1 - q) + np.array(halo, float) * q; f = d < 1; a[f, :3] = luz; a[f, 3] = LUZ; c = d < .34; a[c, :3] = miolo; a[c, 3] = LUZ
class Modelo:
    def __init__(s, nome, tinta=None): s.id = f"geometry.{NS}.{nome}"; s.nome = nome; s.t = tinta or Tinta(); s.o = {}; s.c = []; s.b = []
    def osso(s, n, pai=None, piv=(0, 0, 0), rot=None): s.o[n] = dict(name=n, pivot=list(piv), **({"parent": pai} if pai else {}), **({"rotation": list(rot)} if rot else {}), cubes=[]); return n
    def cubo(s, osso, o, t, tinta="pele", rot=None, piv=None, olhos=None, infl=0, faces=None, luz=None):
        """o = canto menor, t = tamanho; faces = {face: outra tinta}; olhos = [(face, cx, cy, larg, alt, lado)]"""
        s.c.append(dict(osso=osso, o=list(o), t=list(t), tinta=tinta, rot=rot, piv=piv, olhos=olhos or [], infl=infl, faces=faces or {})); return s
    def centro(s, osso, c, t, tinta="pele", rot=None, **k): return s.cubo(osso, [c[i] - t[i] / 2 for i in range(3)], t, tinta, rot, list(c) if rot else None, **k)
    def par(s, osso, o, t, tinta="pele", rot=None, piv=None, troca=("R", "L"), **k):
        """o cubo e o seu espelho (o lado direito é o x negativo)"""
        s.cubo(osso, o, t, tinta, rot, piv, **k); o2 = [-(o[0] + t[0]), o[1], o[2]]; r2 = [rot[0], -rot[1], -rot[2]] if rot else None; p2 = [-piv[0], piv[1], piv[2]] if piv else None
        n2 = osso[:-1] + troca[1] if troca[0] and osso.endswith(troca[0]) else osso; s.cubo(n2, o2, t, tinta, r2, p2, **k); return s
    def arco(s, osso, c, r, a0, a1, n, esp, fundo=1, tinta="placa", plano="xy"):
        """segmentos em círculo; esp(t) dá a grossura de 0 a 1"""
        for i in range(n):
            a = a0 + (a1 - a0) * (i + .5) / n; e = esp((i + .5) / n) if callable(esp) else esp; L = 2 * r * math.tan(math.radians((a1 - a0) / n / 2)) * 1.06; x, y = r * cos(math.radians(a)), r * sen(math.radians(a))
            if plano == "xy": s.centro(osso, [c[0] + x, c[1] + y, c[2]], [e, L, fundo], tinta, [0, 0, -a])
            else: s.centro(osso, [c[0] + x, c[1], c[2] + y], [e, fundo, L], tinta, [0, -a, 0])
        return s
    def bola(s, osso, c, r, tinta="orbe", nu=16, nv=10, ate=1., escala=(1, 1, 1)):
        """esfera lisa (malha); ate=.5 faz meia esfera"""
        s.b.append(dict(osso=osso, c=c, r=r, tinta=tinta, nu=nu, nv=nv, ate=ate, e=escala)); return s
    def forja(s, lado=256, kmax=8):
        """monta o atlas na maior resolução que couber e pinta: devolve (imagem, geometria)"""
        itens = []
        for i, c in enumerate(s.c):
            x, y, z = [max(.0, q) for q in c["t"]]
            for f, (w, h) in dict(north=(x, y), south=(x, y), east=(z, y), west=(z, y), up=(x, z), down=(x, z)).items():
                if w > .01 and h > .01 and c["faces"].get(f) != "nada": itens.append((i, f, w, h))
        for i, b in enumerate(s.b): itens.append((("m", i), "m", b.get("w", b["r"] * PI), b.get("h", b["r"] * PI * b["ate"] * .6)))
        K = kmax
        while True:
            pos = {}; x = y = alt = 0; ok = True
            for i, f, w, h in sorted(itens, key=lambda q: (-q[3], -q[2])):
                W, H = max(1, round(w * K)), max(1, round(h * K))
                if W > lado: ok = False; break
                if x + W > lado: x = 0; y += alt + 1; alt = 0
                pos[i, f] = (x, y, W, H); x += W + 1; alt = max(alt, H)
                if y + alt > lado: ok = False; break
            if ok: break
            K *= .94
        T = np.zeros((lado, lado, 4))
        for (i, f), (x, y, w, h) in pos.items():
            if f == "m": T[y:y + h, x:x + w] = getattr(s.t, s.b[i[1]]["tinta"])(h, w, semente(f"{s.nome}{i}"), f); continue
            c = s.c[i]; tn = c["faces"].get(f, c["tinta"]); sd = semente(f"{s.nome}{i}{f}"); a = getattr(s.t, tn)(h, w, sd, f)
            for q in c["olhos"]:
                if q[0] == f: olho(a, *q[1:], luz=s.t.luz, miolo=s.t.miolo, halo=[v * .6 for v in s.t.luz])
            T[y:y + h, x:x + w] = a
        bs = [dict(b, cubes=[]) for b in s.o.values()]; ix = {b["name"]: b for b in bs}; R = lambda v: [round(float(q), 3) for q in v]
        for i, c in enumerate(s.c):
            uv = {f: {"uv": [pos[i, f][0], pos[i, f][1]], "uv_size": [pos[i, f][2], pos[i, f][3]]} for f in ("north", "south", "east", "west", "up", "down") if (i, f) in pos}
            ix[c["osso"]]["cubes"].append({"origin": R(c["o"]), "size": R(c["t"]), **({"rotation": R(c["rot"]), "pivot": R(c["piv"] or [c["o"][j] + c["t"][j] / 2 for j in range(3)])} if c["rot"] else {}), **({"inflate": c["infl"]} if c["infl"] else {}), "uv": uv})
        for i, q in enumerate(s.b):
            x, y, w, h = pos[("m", i), "m"]; m = ix[q["osso"]].setdefault("poly_mesh", {"normalized_uvs": True, "positions": [], "normals": [], "uvs": [], "polys": []}); k0 = len(m["positions"]); nu, nv = q["nu"], q["nv"]
            for j in range(nv + 1):
                fi = PI * q["ate"] * j / nv
                for a in range(nu + 1):
                    th = 2 * PI * a / nu; n = [sen(fi) * sen(th), cos(fi), -sen(fi) * cos(th)]; m["positions"].append([round(q["c"][d] + n[d] * q["r"] * q["e"][d], 3) for d in range(3)]); m["normals"].append([round(v, 3) for v in n]); m["uvs"].append([round((x + .5 + (w - 1) * a / nu) / lado, 5), round(1 - (y + .5 + (h - 1) * j / nv) / lado, 5)])
            L = nu + 1
            for j in range(nv):
                for a in range(nu): z = [k0 + j * L + a, k0 + j * L + a + 1, k0 + (j + 1) * L + a + 1, k0 + (j + 1) * L + a]; m["polys"].append([[v, v, v] for v in z])
        for b in bs:
            if not b["cubes"]: del b["cubes"]
        return Image.fromarray(np.clip(T, 0, 255).astype("uint8")), dict(id=s.id, tw=lado, th=lado, bones=bs, velho=False, propria=True, K=K)
def json_geo(g):
    """geometria pronta para o pacote"""
    m = [0, 0]
    for b in g["bones"]:
        for p in b.get("poly_mesh", {}).get("positions", []): m[0] = max(m[0], abs(p[0]), abs(p[2])); m[1] = max(m[1], p[1])
        for c in b.get("cubes", []): m[0] = max(m[0], *(abs(c["origin"][i] + d * c["size"][i]) for i in (0, 2) for d in (0, 1))); m[1] = max(m[1], c["origin"][1] + c["size"][1])
    return {"description": {"identifier": g["id"], "texture_width": g["tw"], "texture_height": g["th"], "visible_bounds_width": round(m[0] / 8 + 2), "visible_bounds_height": round(m[1] / 16 + 3, 1), "visible_bounds_offset": [0, round(m[1] / 32, 1), 0]}, "bones": g["bones"]}
