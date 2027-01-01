"""Texturas por código e a classe de modelo em cubos. Alfa baixo = brilha no escuro (material entity_emissive_alpha)."""
import math
from PIL import Image
from base import *
from dados import CORES
LADO, Z = 256, 32; BR = 18   # atlas de 8x8 zonas; BR = alfa de coisa que brilha
def ruido(r, w, h, f=1): a = r.random((math.ceil(h / f), math.ceil(w / f))); return np.kron(a, np.ones((f, f)))[:h, :w]
def mancha(r, w, h, a, b, alfa=255, grao=(.45, .35, .2)):
    n = np.clip((ruido(r, w, h) * grao[0] + ruido(r, w, h, 2) * grao[1] + ruido(r, w, h, 4) * grao[2] - .5) * 1.25 + .5, 0, 1)[..., None]
    return np.dstack([np.array(a) * (1 - n) + np.array(b) * n, np.full((h, w), float(alfa))])
def veios(r, im, n, cor, alfa=BR, passo=(-1, 0, 0, 1)):
    h, w = im.shape[:2]
    for _ in range(n):
        x, y = int(r.integers(w)), int(r.integers(h))
        for _ in range(int(r.integers(h // 4, h))): im[y % h, x % w] = [*cor, alfa]; y += 1; x += int(r.choice(passo))
    return im
H = rgb
ZONAS = {   # nome: (cor a, cor b, alfa, enfeite)
 "palha": ("#c99a3a", "#f0cc6a", 255, "trama"), "faixa": ("#9c1420", "#d42a34", 255, ""), "pano_azul": ("#1d3a78", "#2f5aa8", 255, ""), "pano_branco": ("#d4d8de", "#f8f9fb", 255, ""), "pano_preto": ("#15151c", "#2c2c38", 255, ""), "ouro": ("#c8901e", "#ffe07a", 255, ""), "aco": ("#8d99a8", "#dfe8f0", 255, "fio"), "negro": ("#0c0c14", "#34344a", 255, "fio"),
 "couro": ("#4a2c18", "#7a4e2c", 255, ""), "madeira": ("#5e3a1c", "#956234", 255, "tabua"), "madeira_clara": ("#96683a", "#c79a60", 255, "tabua"), "pele": ("#d09a72", "#eebd95", 255, ""), "osso": ("#cfc6ae", "#f6f0de", 255, ""), "roxo": ("#3a1f5e", "#6c3aa0", 255, ""), "verde": ("#1f5a34", "#3c9058", 255, ""), "vermelho": ("#7c1018", "#b8202a", 255, ""),
 "escama": ("#1c56a8", "#3f92dc", 255, "escama"), "barriga": ("#c9b98a", "#efe4bc", 255, "faixas"), "crina": ("#101a3a", "#2b3f78", 255, "fio"), "chifre": ("#b89a58", "#f0dca0", 255, "faixas"), "olho": ("#ffd23a", "#fff2a0", BR, ""), "haki": ("#09060e", "#2a1420", 255, "brilho_haki"), "cabelo_branco": ("#dfe4ee", "#ffffff", 120, "fio"), "nuvem": ("#eef2fa", "#ffffff", 60, ""),
 "pele_demonio": ("#3a2038", "#5c3458", 255, ""), "petala": ("#d85a9c", "#ffb0d8", 60, ""), "pano_rosa": ("#8a2f6c", "#c05a98", 255, ""), "carvao": ("#14100e", "#332824", 255, "veio_fogo"), "rocha": ("#1c1310", "#40291f", 255, "veio_magma"), "gelo": ("#7cc8ee", "#e8faff", 90, "racha_gelo"), "nevoa": ("#0c0616", "#331a58", 200, "veio_treva"), "areia": ("#b98e4c", "#ecd092", 255, "onda"),
 "fogo": ("#ff5a10", "#ffd84a", BR, ""), "fogo2": ("#c22c08", "#ff7a1c", BR, ""), "raio": ("#ffe14a", "#fffce0", BR, ""), "raio2": ("#3a7be0", "#a8d4ff", BR, ""), "luz": ("#ffe98a", "#ffffff", BR, ""), "treva": ("#3a1470", "#8a3ce0", 60, ""), "tremor": ("#bcd8f4", "#ffffff", BR, "racha_branca"), "sala": ("#2c8cff", "#a0e4ff", BR, ""), "magma": ("#e03a08", "#ffb03a", BR, ""), "sangue": ("#a80c1c", "#ff4050", 90, ""), "verde_luz": ("#3cdc6c", "#c8ffd8", BR, ""),
 "tambor": ("#7a2c1c", "#a8442c", 255, "tabua"), "couro_tambor": ("#e6d8b0", "#fff6dc", 255, ""), "jaleco": ("#e8e0b8", "#fbf6dc", 255, "pinta"), "vela": ("#e4dcc4", "#fffaf0", 255, "pano"), "corda": ("#8a6a3c", "#c0a068", 255, "trama"), "ferro": ("#33363e", "#5a606c", 255, ""), "kairoseki": ("#5a7a70", "#a0c8b8", 200, "racha_gelo"), "barba": ("#2c1a12", "#54341f", 255, "fio"), "coral": ("#d0543c", "#ff9a78", 255, ""), "cinza": ("#4c5058", "#7c828c", 255, ""), "marinho": ("#14284e", "#24447c", 255, ""), "bandana": ("#a01c28", "#d83c40", 255, "pinta_branca"), "listra": ("#e8e8ee", "#ffffff", 255, "listra"), "pele2": ("#8a5a3c", "#b07c58", 255, ""), "pele3": ("#5c7c88", "#8cb0b8", 255, "escama"), "preto": ("#050508", "#0e0e14", 255, ""), "caveira": ("#0d0d13", "#1a1a24", 255, "caveira"), "agua": ("#1c5cb0", "#58b8ec", 120, "onda"), "cubo_sala": ("#4cc0ff", "#c8f4ff", 60, "racha_gelo"), "folha": ("#2c6a34", "#58a850", 255, ""),
}
assert len(ZONAS) <= 64, len(ZONAS)
ONDE = {n: ((i % 8) * Z, (i // 8) * Z, Z, Z) for i, n in enumerate(ZONAS)}
CAVEIRA = ["......y.......", "....y.y.y.....", "....yyyyy..o..", "...########.o.", "..##########..", "..#rrrr##..#..", "..#rrrr##..#..", "..###rr..###..", "...########...", "....#.#.#.....", "....#.#.#..yy.", "oooooooooooyy.", "......rr...yy.", ".....r..r....."]
def zona(n):
    a, b, al, en = ZONAS[n]; r = acaso("zona" + n); im = mancha(r, Z, Z, H(a), H(b), al); Y, X = np.mgrid[0:Z, 0:Z]; esc = lambda m, k: im.__setitem__((m, slice(0, 3)), im[m][:, :3] * k)
    if en == "trama": esc((X // 2 + Y // 2) % 2 == 0, .84); esc(Y % 8 == 0, .7)
    if en == "fio": [esc(X == q, r.uniform(.72, 1.12)) for q in range(Z)]
    if en == "tabua": esc(Y % 8 == 7, .6); esc((X + (Y // 8) * 11) % 24 == 0, .66)
    if en == "escama": esc(((X + (Y // 4 % 2) * 4) % 8 - 3.5) ** 2 / 14 + ((Y % 4) - 0) ** 2 / 9 > 1, .68); esc(Y % 4 == 0, 1.12)
    if en == "faixas": esc(Y % 5 == 0, .72)
    if en == "brilho_haki": veios(r, im, 7, H("#a01c50"), 40); veios(r, im, 4, H("#6a3cff"), 40)
    if en == "veio_fogo": veios(r, im, 12, H("#ff7a1c"))
    if en == "veio_magma": veios(r, im, 16, H("#ff5a10")); veios(r, im, 6, H("#ffc04a"))
    if en == "veio_treva": veios(r, im, 8, H("#8a3ce0"), 50)
    if en == "racha_gelo": veios(r, im, 6, H("#ffffff"), 60)
    if en == "racha_branca": veios(r, im, 7, H("#6f9cc8"), 90)
    if en == "onda": esc((Y + (np.sin(X / 5) * 2).astype(int)) % 6 == 0, .82)
    if en == "pinta": [im.__setitem__((slice(y, y + 3), slice(x, x + 3), slice(0, 3)), H("#3a2a20")) for x, y in r.integers(0, 29, (10, 2))]
    if en == "pinta_branca": [im.__setitem__((slice(y, y + 2), slice(x, x + 2), slice(0, 3)), H("#f6ecec")) for x, y in r.integers(0, 30, (14, 2))]
    if en == "listra": im[(Y // 4) % 2 == 0, :3] = np.array(H("#2a4a90")) * (.9 + .1 * ruido(r, Z, Z)[(Y // 4) % 2 == 0])[:, None]
    if en == "caveira":   # bandeira original: caveira de coroa e tapa-olho em cima de uma adaga
        for l, t in enumerate(CAVEIRA): [im.__setitem__((slice(2 + l * 2, 4 + l * 2), slice(2 + c * 2, 4 + c * 2), slice(0, 3)), H({"#": "#f2eee0", "o": "#b8b0a0", "r": "#c8202c", "y": "#f0cc6a"}[q])) for c, q in enumerate(t) if q != "."]
    if en == "pano": esc(X % 16 == 0, .86); esc(Y % 16 == 15, .9)
    return im
def atlas():
    at = np.zeros((LADO, LADO, 4))
    for n, (x, y, w, h) in ONDE.items(): at[y:y + h, x:x + w] = zona(n)
    salva_img(at, f"{RP}/textures/{NS}/atlas.png")
def salva_img(a, p): os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(p, optimize=True)
# ---- textura das peças 3D: 128x64. esquerda: corpo | miolo claro ; direita: véu furado (parece translúcido sem custar transparência)
FXC = {"borracha": ("#c8324a", "#ffb0a0", "#ffe6d8", 255), "fogo": ("#d83a08", "#ff9a24", "#fff0a0", BR), "gelo": ("#58b4e8", "#c4f0ff", "#ffffff", 70), "raio": ("#e8a818", "#ffe860", "#ffffff", BR), "luz": ("#ffd84a", "#fff6b8", "#ffffff", BR), "treva": ("#07030e", "#2a1050", "#9a4cff", 120), "tremor": ("#9cc4ec", "#e8f6ff", "#ffffff", BR), "sala": ("#1470e8", "#60c0ff", "#d8f8ff", BR), "magma": ("#3a140c", "#e8480c", "#ffd050", BR), "dragao": ("#1450b0", "#3ca0f0", "#c0f4ff", BR), "petala": ("#d04890", "#ff9cd0", "#ffe8f4", 60), "areia": ("#a87c3c", "#e4c484", "#fff0c8", 255), "haki": ("#08040c", "#3c0c24", "#ff3c6c", 90), "nuvem": ("#cdd8ec", "#f8fbff", "#ffffff", 60), "agua": ("#1c5cb0", "#4cb0e8", "#d8f6ff", 130), "sangue": ("#780c18", "#d8202c", "#ffa0a0", 90), "ouro": ("#b87818", "#ffd058", "#fff8d0", 40), "pedra": ("#4c4640", "#8a8278", "#c0b8ac", 255)}
FXZ = {"corpo": (0, 0, 32, 64), "miolo": (32, 0, 32, 64), "veu": (64, 0, 64, 64)}
def textura_fx(c):
    a, b, m, al = FXC[c]; r = acaso("fx" + c); t = np.zeros((64, 128, 4)); t[:, :32] = mancha(r, 32, 64, H(a), H(b), al, (.3, .3, .4)); veios(r, t[:, :32], 9, H(m), min(al, 60) if al < 255 else 255)
    t[:, 32:64] = mancha(r, 32, 64, H(b), H(m), min(al, BR) if al < 255 else 255); v = mancha(r, 64, 64, H(b), H(m), min(al, 40) if al < 255 else 255); Y, X = np.mgrid[0:64, 0:64]; n = ruido(r, 64, 64, 8) * .5 + ruido(r, 64, 64, 4) * .5
    v[(n < .6) & ~((X % 16 == 0) | (Y % 16 == 0))] = 0; t[:, 64:] = v; salva_img(t, f"{RP}/textures/{NS}/fx/{c}.png")
class Modelo:
    """Cubos com UV por face tirada de uma zona. corpo=True já traz os ossos do jogador, com os mesmos pivôs."""
    def __init__(s, nome, caixa=(5, 5, 1), corpo=False, fx=False, esc=None):
        s.nome, s.caixa, s.fx, s.ossos = nome, caixa, fx, {}; s.r = acaso("modelo" + nome); s.esc = esc or 2; s.Z = FXZ if fx else ONDE; s.osso("root")
        if corpo:
            for n, p, pai in (("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("leftArm", (5, 22, 0), "body"), ("rightLeg", (-1.9, 12, 0), "root"), ("leftLeg", (1.9, 12, 0), "root")): s.osso(n, p, pai)
    def osso(s, n, p=(0, 0, 0), pai=None, rot=None): s.ossos[n] = {"name": n, **({"parent": pai or "root"} if n != "root" else {}), "pivot": [round(v, 3) for v in p], **({"rotation": [round(v, 2) for v in rot]} if rot else {}), "cubes": []}; return n
    def cubo(s, osso, zona, c, t, rot=None, piv=None, infla=0):
        X, Y, W, Hh = s.Z[zona]; uv = {}; w, h, d = t
        for f, a, b in (("north", w, h), ("south", w, h), ("east", d, h), ("west", d, h), ("up", w, d), ("down", w, d)):
            u, v = min(W, max(1, round(a * s.esc))), min(Hh, max(1, round(b * s.esc))); uv[f] = {"uv": [X + int(s.r.integers(0, W - u + 1)), Y + int(s.r.integers(0, Hh - v + 1))], "uv_size": [u, v]}
        q = {"origin": [round(c[i] - t[i] / 2, 3) for i in range(3)], "size": [round(v, 3) for v in t], "uv": uv}
        if infla: q["inflate"] = infla
        if rot and any(rot): q["rotation"] = [round(v, 2) for v in rot]; q["pivot"] = [round(v, 3) for v in (piv or c)]
        s.ossos[osso]["cubes"].append(q); return s
    def barra(s, osso, zona, a, b, g, g2=None, sobra=.3):
        """barra reta do ponto a ao b com grossura g (ou g x g2)"""
        dx, dy, dz = (b[i] - a[i] for i in range(3)); n = math.sqrt(dx * dx + dy * dy + dz * dz) or .01; c = [(a[i] + b[i]) / 2 for i in range(3)]
        # eixo y do cubo vira a direção: primeiro rx, depois ry (ordem do jogo: z, y, x)
        rx = math.degrees(math.atan2(math.hypot(dx, dz), dy)); ry = math.degrees(math.atan2(dx, dz)); m = f"_b{len(s.ossos)}"
        if abs(dx) < 1e-6 and abs(dz) < 1e-6: return s.cubo(osso, zona, c, (g, n + sobra, g2 or g))
        if abs(dx) < 1e-6: return s.cubo(osso, zona, c, (g, n + sobra, g2 or g), (-math.degrees(math.atan2(dz, dy)), 0, 0))
        if abs(dz) < 1e-6: return s.cubo(osso, zona, c, (g, n + sobra, g2 or g), (0, 0, math.degrees(math.atan2(dx, dy))))
        s.osso(m, c, osso, (0, ry, 0)); return s.cubo(m, zona, c, (g, n + sobra, g2 or g), (-rx, 0, 0))
    def curva(s, osso, zona, pts, g0, g1=None, ponta=None):
        g1 = g0 if g1 is None else g1; n = len(pts) - 1
        for i in range(n): s.barra(osso, ponta if ponta and i == n - 1 else zona, pts[i], pts[i + 1], round(g0 + (g1 - g0) * i / max(1, n - 1), 2))
        return s
    def monta(s):
        b = [{k: v for k, v in o.items() if k != "cubes" or v} for o in s.ossos.values()]; L = getattr(s, "tam", (128, 64) if s.fx else (LADO, LADO))
        return {"description": {"identifier": f"geometry.{NS}.{s.nome}", "texture_width": L[0], "texture_height": L[1], "visible_bounds_width": s.caixa[0], "visible_bounds_height": s.caixa[1], "visible_bounds_offset": [0, s.caixa[2], 0]}, "bones": b}
    def salva(s): grava(f"{RP}/models/entity/{s.nome}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [s.monta()]}); return s
    def n(s): return sum(len(o["cubes"]) for o in s.ossos.values())
