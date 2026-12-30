"""Construtor de modelos do Bedrock: ossos, cubos com ladrilho por face e malhas redondas."""
import math
T, S = 32, 512
INTEIROS = {'flor', 'petala', 'olho', 'mascara', 'mascara_oni', 'aro', 'pena', 'ouro', 'chama', 'cristal', 'xadrez', 'luz_rosa', 'olho_deus', 'boca', 'rosto_h', 'rosto_m', 'rosto_v', 'rosto_c', 'joia'}
class Geo:
    def __init__(s, nome, pos, larg=6, alt=6, off=1.5, troca=None):
        s.nome, s.pos, s.troca = nome, pos, troca or {}
        s.d = {"identifier": f"geometry.njsakura.{nome}", "texture_width": S, "texture_height": S, "visible_bounds_width": larg, "visible_bounds_height": alt, "visible_bounds_offset": [0, off, 0]}
        s.o, s.idx, s.vez = [], {}, 7
    def osso(s, n, pai=None, piv=(0, 0, 0), rot=None):
        b = {"name": n, "pivot": [r3(v) for v in piv]}
        if pai: b["parent"] = pai
        if rot and any(rot): b["rotation"] = [r3(v) for v in rot]
        s.o.append(b); s.idx[n] = b; return n
    def _uv(s, t, w, h, vira=False):
        t = s.troca.get(t, t); x, y = s.pos[t]; W, H = max(1, min(T, round(w * 2))), max(1, min(T, round(h * 2)))
        if t in INTEIROS: W, H = T, T
        elif t.startswith(('lamina', 'punho', 'laca', 'obi')): W = T
        elif t.startswith('barra') or t == 'chama': y += T - H          # o desenho fica na ponta de baixo
        elif t.startswith(('petalas', 'pano', 'casca', 'pelo', 'penugem', 'espalhadas', 'folha', 'escama', 'gola')): s.vez = (s.vez * 73 + 41) % 1009; x += s.vez % (T - W + 1); y += (s.vez // 7) % (T - H + 1)
        return {"uv": [x + W, y], "uv_size": [-W, H]} if vira else {"uv": [x, y], "uv_size": [W, H]}
    def cubo(s, o, org, tam, t, rot=None, piv=None, inf=0, f=None, vira=False):
        """f: ladrilho so de uma face ({'north': 'x', 'south': None}); None apaga a face"""
        w, h, d = tam; f = f or {}; uv = {}
        for face, (a, b) in {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h), "up": (w, d), "down": (w, d)}.items():
            if a == 0 or b == 0 or min(a, b) <= .05 < max(a, b): continue   # a quina de uma folha fina so desenharia riscos soltos
            q = f.get(face, t)
            if q: uv[face] = s._uv(q, a, b, vira)
        c = {"origin": [r3(v) for v in org], "size": [r3(v) for v in tam], "uv": uv}
        if inf: c["inflate"] = r3(inf)
        if rot and any(rot): c["rotation"] = [r3(v) for v in rot]; c["pivot"] = [r3(v) for v in (piv or [org[i] + tam[i] / 2 for i in range(3)])]
        s.idx[o].setdefault("cubes", []).append(c); return c
    def haste(s, o, a, b, esp, t, **k):
        """barra que comeca em a e termina em b"""
        d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)) or .01
        return s.cubo(o, (a[0] - esp / 2, a[1] - esp * .15, a[2] - esp / 2), (esp, L + esp * .3, esp), t, rot=(-math.degrees(math.asin(d[2] / L)), 0, math.degrees(math.atan2(d[0], d[1]))), piv=a, **k)
    def centro(s, o, c, tam, t, **k): return s.cubo(o, [c[i] - tam[i] / 2 for i in range(3)], tam, t, **k)
    def malha(s, o, quads, t=None, uvs=None):
        """quads: lista de [(x,y,z)*4]; uv vem do ladrilho inteiro, ou de uvs em pixels (y para baixo)"""
        P, N, U, L = [], [], [], []
        for i, q in enumerate(quads):
            q = [q[k] for k in (0, 1, 2, 3)] if len(q) == 4 else [q[0], q[1], q[2], q[2]]
            a, b, c = q[0], q[1], q[2]; n = cruz([b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]); m = math.sqrt(sum(v * v for v in n)) or 1; N.append([r3(v / m) for v in n])
            if uvs: uv = uvs[i]
            else: x, y = s.pos[s.troca.get(t, t)]; uv = [(x + .5, y + 31.5), (x + 31.5, y + 31.5), (x + 31.5, y + .5), (x + .5, y + .5)]
            if len(uv) == 3: uv = list(uv) + [uv[2]]
            F = []
            for k in range(4): P.append([r3(v) for v in q[k]]); U.append([r5(uv[k][0] / s.d["texture_width"]), r5(1 - uv[k][1] / s.d["texture_height"])]); F.append([len(P) - 1, len(N) - 1, len(U) - 1])
            L.append(F)
        s.idx[o]["poly_mesh"] = {"normalized_uvs": True, "positions": P, "normals": N, "uvs": U, "polys": L}
    def json(s): return {"format_version": "1.12.0", "minecraft:geometry": [{"description": s.d, "bones": s.o}]}
def r3(v): v = round(float(v), 3); return int(v) if v == int(v) else v
def r5(v): return round(float(v), 5)
def cruz(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def corpo_jogador(g):
    """os ossos do jogador, para a peca seguir as animacoes dele"""
    g.osso("body", None, (0, 24, 0)); g.osso("head", None, (0, 24, 0)); g.osso("rightArm", None, (-5, 22, 0)); g.osso("leftArm", None, (5, 22, 0)); g.osso("rightLeg", None, (-1.9, 12, 0)); g.osso("leftLeg", None, (1.9, 12, 0))
ESPINHA = dict(waist=('root', (0, 12, 0)), body=('waist', (0, 24, 0)), head=('body', (0, 24, 0)), rightArm=('body', (-5, 22, 0)), leftArm=('body', (5, 22, 0)), rightLeg=('root', (-1.9, 12, 0)), leftLeg=('root', (1.9, 12, 0)))
def espinha(g):
    """prende a peca na mesma coluna de ossos do jogador: sem isso a manga e o chapeu ficam para tras quando o corpo gira"""
    novos = []
    def garante(n):
        if n in g.idx: return
        pai, piv = ESPINHA.get(n, (None, (0, 0, 0)))
        if pai: garante(pai)
        b = {"name": n, "pivot": list(piv)}
        if pai: b["parent"] = pai
        g.idx[n] = b; novos.append(b)
    g.idx = {b['name']: b for b in g.o}
    for b in list(g.o):
        if b['name'] in ESPINHA and 'parent' not in b: garante(ESPINHA[b['name']][0]); b['parent'] = ESPINHA[b['name']][0]
    # o pai sempre vem antes do filho
    todos, fora, feitos = novos + g.o, [], set()
    while todos:
        resto = []
        for b in todos: (fora.append(b), feitos.add(b['name'])) if b.get('parent') is None or b['parent'] in feitos else resto.append(b)
        if len(resto) == len(todos): raise ValueError(f"{g.nome}: osso sem pai {[b['name'] for b in resto][:4]}")
        todos = resto
    g.o = fora; return g
def de_mao(g):
    g.osso("root"); g.osso("waist", "root", (0, 12, 0)); g.osso("body", "waist", (0, 24, 0)); g.osso("rightArm", "body", (-5, 22, 0)); g.osso("rightItem", "rightArm", (-6, 15, 1)); g.osso("pose", "rightItem", (-6, 13, 0)); return g.osso("item", "pose", (-6, 13, 0))
