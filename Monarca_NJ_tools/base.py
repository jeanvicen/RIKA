"""Base das ferramentas do Monarca das Sombras NJ: caminhos, gravação, leitura dos dados do jogo e tintas."""
import json, math, os, re, zlib
import numpy as np
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP = RAIZ + "/Monarca_NJ_BP", RAIZ + "/Monarca_NJ_RP"
NS = "monarca"; VERSAO = [1, 0, 0]
# pasta do github.com/Mojang/bedrock-samples: só para ler medidas e mapa de UV. Nada dela vai dentro do pacote.
VANILLA = os.environ.get("VANILLA", os.path.expanduser("~/bedrock-samples-main"))
sen, cos, PI = math.sin, math.cos, math.pi

def grava(p, o, compacto=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, **({"separators": (",", ":")} if compacto else {"indent": 1})); f.write("\n")
def salva_png(p, a, cores=None):
    os.makedirs(os.path.dirname(p), exist_ok=True); im = a if isinstance(a, Image.Image) else Image.fromarray(a); im.save(p, optimize=True)

def ler(p):
    """JSON do jogo: aceita comentário e vírgula sobrando"""
    t = open(p, encoding="utf-8-sig").read(); s = []; i = 0; dentro = False
    while i < len(t):
        c = t[i]
        if dentro:
            s.append(c)
            if c == "\\": i += 1; s.append(t[i])
            elif c == '"': dentro = False
        elif c == '"': dentro = True; s.append(c)
        elif t[i:i + 2] == "//":
            while i < len(t) and t[i] != "\n": i += 1
            continue
        elif t[i:i + 2] == "/*": i = t.index("*/", i) + 2; continue
        else: s.append(c)
        i += 1
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", "".join(s)))

semente = lambda s: zlib.crc32(str(s).encode()) & 0xffffffff
def ruido(h, w, sd=0, oit=4, base=3):
    g = np.random.default_rng(sd); s = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oit):
        n = base * 2 ** o; a = (g.random((n, n)) * 255).astype("uint8")
        s += np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), float) / 255 * amp; tot += amp; amp *= .55
    return s / tot
LUZ = 14          # alfa que o material emissivo lê como "brilha no escuro"; 255 = normal; 0 = furo
ROXO, VIOLETA, CLARO = (138, 43, 255), (176, 92, 255), (240, 214, 255)
