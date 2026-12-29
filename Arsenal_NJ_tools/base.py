import json, os, math, shutil
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP = RAIZ + "/Arsenal_NJ_BP", RAIZ + "/Arsenal_NJ_RP"
NS = "njarsenal"
def r(v): v = round(v, 3); return int(v) if v == int(v) else v
def limpa(o):
    if isinstance(o, float): return r(o)
    if isinstance(o, dict): return {k: limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [limpa(v) for v in o]
    return o
def grava(p, o, compacto=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(limpa(o), f, ensure_ascii=False, **({"separators": (",", ":")} if compacto else {"indent": 2})); f.write("\n")
def img(p, im): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
FACES = ("north", "south", "east", "west", "up", "down")
def cubo(cel, c, t, rot=None, piv=None, faces=FACES):
    """c = centro e t = tamanho já em coordenadas de arquivo do Bedrock"""
    x, y, w, h = cel
    o = {"origin": [c[k] - t[k] / 2 for k in range(3)], "size": list(t), "uv": {f: {"uv": [x, y], "uv_size": [w, h]} for f in faces}}
    if rot and any(rot): o["rotation"] = list(rot); o["pivot"] = list(piv or c)
    return o
def osso(n, piv, pai=None, cubos=None, **k):
    b = {"name": n, "pivot": list(piv)}
    if pai: b["parent"] = pai
    b.update(k)
    if cubos: b["cubes"] = cubos
    return b
def geo(ident, ossos, tw, th, caixa=(4, 4, (0, 1, 0))):
    return {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": ident, "texture_width": tw, "texture_height": th,
            "visible_bounds_width": caixa[0], "visible_bounds_height": caixa[1], "visible_bounds_offset": list(caixa[2])}, "bones": ossos}]}
def P(n): return f"q.property('{NS}:{n}')"
