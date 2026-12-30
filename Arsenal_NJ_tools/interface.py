"""Menu circular (JSON UI), ícones e texturas de item. Só toca no server_form quando o título leva a marca secreta; os formulários dos outros mods ficam iguais."""
from base import *
import arte, armas, roupas
from PIL import Image, ImageDraw, ImageFilter, ImageChops
AQUI = os.path.dirname(os.path.abspath(__file__)); UI = f"textures/ui/{NS}/"
MARCA, MARCA2 = "§n§j§r", "§n§j§w"
ANEIS = ((10, 40), (16, 66), (24, 93)); LADO = [("chuva", -146, -38, 46), ("dominio", 146, -38, 46), ("roupas", -146, 28, 34), ("dispensar", 146, 28, 34), ("ajustes", -146, 78, 28)]
def recorta(p, n, folga=.06):
    im = Image.open(f"{AQUI}/icones/{p}.png").convert("RGBA"); b = im.getbbox(); im = im.crop(b); m = int(max(im.size) * (1 + 2 * folga)); q = Image.new("RGBA", (m, m)); q.alpha_composite(im, ((m - im.width) // 2, (m - im.height) // 2)); return q.resize((n, n), Image.LANCZOS)
def disco(n, cor, claro=False, aro=.05):
    S = n * 4; im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im); e = S * .03; base = (26, 24, 54, 235) if not claro else (58, 50, 110, 250)
    for i in range(24): k = i / 24; q = e + k * S * .47; d.ellipse([q, q, S - q, S - q], fill=tuple(int(base[j] + (cor[j] * (.34 if claro else .2) - base[j] * .2) * k) for j in range(3)) + (base[3],))
    d.ellipse([e, e, S - e, S - e], outline=tuple(cor) + (255,) if claro else tuple(int(c * .8) for c in cor) + (255,), width=int(S * (aro * 1.7 if claro else aro))); d.arc([e * 2.6, e * 2.6, S - e * 2.6, S - e * 2.6], 200, 320, fill=(255, 255, 255, 120), width=int(S * .02)); return im.resize((n, n), Image.LANCZOS)
def simbolo(nome, n, cor):
    S = n * 4; im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im); c = S / 2; B = (255, 255, 255, 255); C = tuple(cor) + (255,)
    if nome == "dominio":
        d.ellipse([S * .3, S * .3, S * .7, S * .7], fill=(4, 2, 10, 255), outline=C, width=int(S * .035)); d.arc([S * .08, S * .38, S * .92, S * .62], 0, 360, fill=(255, 190, 90, 255), width=int(S * .045)); d.pieslice([S * .3, S * .3, S * .7, S * .7], 180, 360, fill=(4, 2, 10, 255))
        for k in range(8): a = k * math.pi / 4; d.line([(c + S * .38 * math.cos(a), c + S * .38 * math.sin(a)), (c + S * .46 * math.cos(a), c + S * .46 * math.sin(a))], fill=C, width=int(S * .03))
    elif nome == "dispensar": [d.line([(S * .3, S * y), (S * .7, S * (1 - y))], fill=C, width=int(S * .1)) for y in (.3, .7)]
    elif nome == "ajustes":
        for k in range(8): a = k * math.pi / 4; d.line([(c, c), (c + S * .32 * math.cos(a), c + S * .32 * math.sin(a))], fill=C, width=int(S * .11))
        d.ellipse([S * .27, S * .27, S * .73, S * .73], fill=C); d.ellipse([S * .4, S * .4, S * .6, S * .6], fill=(24, 22, 50, 255))
    elif nome == "tirar": d.polygon([(S * .3, S * .26), (S * .42, S * .3), (S * .58, S * .3), (S * .7, S * .26), (S * .86, S * .42), (S * .74, S * .52), (S * .7, S * .48), (S * .7, S * .76), (S * .3, S * .76), (S * .3, S * .48), (S * .26, S * .52), (S * .14, S * .42)], outline=C, width=int(S * .045)); d.line([(S * .2, S * .84), (S * .8, S * .2)], fill=(255, 80, 80, 255), width=int(S * .06))
    return im.resize((n, n), Image.LANCZOS)
def botoes():
    B = []
    for i, a in enumerate(armas.L): B.append((f"a{i:02d}", arte.BRILHOS[a[3]], recorta(f"arma_{i:02d}", 52), 72))
    for r in roupas.ROUPAS: B.append((f"r_{r[0]}", r[6], recorta(f"roupa_{r[0]}", 88), 112))
    B += [("chuva", (255, 120, 50), recorta("missil", 92), 128), ("dominio", (180, 90, 255), simbolo("dominio", 104, (180, 90, 255)), 128), ("roupas", (255, 210, 90), recorta("roupa_dourada", 84), 112), ("dispensar", (255, 80, 90), simbolo("dispensar", 80, (255, 100, 100)), 112), ("ajustes", (110, 210, 255), simbolo("ajustes", 80, (150, 220, 255)), 112), ("tirar", (255, 110, 110), simbolo("tirar", 76, (230, 236, 255)), 112)]
    for n, cor, ic, T in B:
        for suf, cl in (("", False), ("_h", True)): d = disco(T, cor, cl); s = ic if not cl else ic.resize((int(ic.width * 1.1),) * 2, Image.LANCZOS); d.alpha_composite(s, ((T - s.width) // 2, (T - s.height) // 2)); img(f"{RP}/{UI}{n}{suf}.png", d)
def fundo():
    S = 1024; im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im); c = S / 2; esc = S / 232; G = lambda r, f, w, o=None: d.ellipse([c - r * esc, c - r * esc, c + r * esc, c + r * esc], outline=o, width=w, fill=f)
    G(114, (90, 70, 220, 60), 1); G(110, (10, 9, 28, 225), 5, (120, 210, 255, 255)); G(106, None, 2, (255, 200, 90, 200))
    for r in (53, 79.5): G(r, None, 2, (110, 100, 210, 150))
    for k in range(72): a = math.radians(k * 5); r0 = 106; r1 = 102 if k % 6 else 98.5; d.line([(c + r0 * esc * math.cos(a), c + r0 * esc * math.sin(a)), (c + r1 * esc * math.cos(a), c + r1 * esc * math.sin(a))], fill=(120, 210, 255, 170), width=3)
    for k in range(6): a = math.radians(k * 60 + 30); d.line([(c + 28 * esc * math.cos(a), c + 28 * esc * math.sin(a)), (c + 105 * esc * math.cos(a), c + 105 * esc * math.sin(a))], fill=(90, 80, 190, 70), width=3)
    G(27, (20, 16, 48, 255), 5, (255, 200, 90, 255)); G(24, None, 2, (120, 210, 255, 200)); b = im.filter(ImageFilter.GaussianBlur(9)); b.alpha_composite(im); img(f"{RP}/{UI}roda.png", b.resize((512, 512), Image.LANCZOS))
    f = Image.new("RGBA", (128, 32)); ImageDraw.Draw(f).rounded_rectangle([1, 1, 126, 30], 14, fill=(10, 9, 28, 225), outline=(120, 210, 255, 230), width=2); img(f"{RP}/{UI}faixa.png", f); grava(f"{RP}/{UI}faixa.json", {"nineslice_size": 15, "base_size": [128, 32]})
H = 244.                                                       # altura do desenho em "pixels"; na tela vira % da altura, então cabe em qualquer escala de GUI
pc = lambda v, base=H: f"{r(v / base * 100)}%"
def botao(i, tex, x, y, t, nome=None):
    im = lambda s, k: {"type": "image", "texture": f"{UI}{tex}{s}", "size": [k, k], "layer": 2}; TX = {"text": "#form_button_text", "bindings": [{"binding_name": "#form_button_text", "binding_type": "collection", "binding_collection_name": "form_buttons"}]}
    dic = {"dica": {"type": "image", "texture": UI + "faixa", "size": ["100%c + 14px", 16], "offset": [pc(-x, t), pc(-y, t)], "layer": 30, "controls": [{"t": {"type": "label", "layer": 31, "color": [1, .86, .45], "shadow": True, **TX}}]}}
    b = {f"b{i}@common.button": {"$pressed_button_name": "button.form_button_click", "size": [pc(t), pc(t)], "offset": [pc(x), pc(y)], "layer": 5, "collection_index": i, "sound_name": f"{NS}.trava", "bindings": [{"binding_type": "collection_details", "binding_collection_name": "form_buttons"}],
         "controls": [{"default": im("", "100%")}, {"hover": {**im("_h", "118%"), "layer": 8, "controls": [dic]}}, {"pressed": {**im("_h", "96%"), "layer": 8, "controls": [dic]}}]}}
    return [b] + ([{f"n{i}": {"type": "label", "text": nome, "color": [.85, .92, 1], "shadow": True, "layer": 6, "offset": [pc(x), pc(y + t / 2 + 6)], "font_scale_factor": .8}}] if nome else [])
def ve(m, sim=True):
    e = "(not ((#title_text - '%s') = #title_text))" % m if sim else "(((#title_text - '%s') = #title_text) and ((#title_text - '%s') = #title_text))" % (MARCA, MARCA2)
    return [{"binding_name": "#title_text"}, {"binding_type": "view", "source_property_name": e, "target_property_name": "#visible"}]
def roda(m, bots, titulo):
    corpo = [{f"fundo@{NS}_ui.disco": {}}, {"botoes": {"type": "collection_panel", "collection_name": "form_buttons", "size": ["100%", "100%"], "layer": 4, "controls": bots}},
             {"titulo": {"type": "image", "texture": UI + "faixa", "size": ["100%c + 18px", 17], "offset": [0, pc(-112)], "layer": 12, "controls": [{"t": {"type": "label", "text": titulo, "layer": 13, "color": [.55, .9, 1], "shadow": True}}]}},
             {"ativo": {"type": "image", "texture": UI + "faixa", "size": ["100%c + 14px", 16], "offset": [0, pc(112)], "layer": 12, "controls": [{"t": {"type": "label", "text": "#form_text", "layer": 13, "color": [1, .86, .45], "shadow": True}}]}},
             {"fechar@common.close_button": {"$close_button_offset": [pc(146), pc(78)], "anchor_from": "center", "anchor_to": "center", "layer": 20}}]
    return {"type": "panel", "size": ["100%y", "100%"], "anchor_from": "center", "anchor_to": "center", "layer": 3, "controls": corpo, "bindings": ve(m)}
def tela():
    b, i = [], 0; POS = []
    for n, r_ in ANEIS:
        for k in range(n): a = math.radians(-90 + k * 360 / n); x, y = round(r_ * math.cos(a), 1), round(r_ * math.sin(a), 1); b += botao(i, f"a{i:02d}", x, y, 21); POS.append((f"a{i:02d}", x, y, 21)); i += 1
    for (n, x, y, t), nome in zip(LADO, ("Chuva de Mísseis", "Domínio", "Roupas", "Dispensar", "Ajustes")): b += botao(i, n, x, y, t, nome); POS.append((n, x, y, t)); i += 1
    w, P2 = [], []
    for k, r_ in enumerate(roupas.ROUPAS): a = math.radians(-90 + k * 36); x, y = round(76 * math.cos(a), 1), round(76 * math.sin(a), 1); w += botao(k, f"r_{r_[0]}", x, y, 40); P2.append((f"r_{r_[0]}", x, y, 40))
    w += botao(10, "tirar", -146, 0, 38, "Tirar roupa"); D = pc(232)
    grava(RP + f"/ui/{NS}_ui.json", {"namespace": NS + "_ui", "disco": {"type": "image", "texture": UI + "roda", "size": [D, D], "layer": 1, "anims": [f"@{NS}_ui.abre"]}, "abre": {"anim_type": "size", "easing": "out_back", "from": ["55%", "55%"], "to": [D, D], "duration": .32},
        "roda": roda(MARCA, b, "ARSENAL INFINITO"), "guarda_roupa": roda(MARCA2, w, "ROUPAS LENDÁRIAS"), "normal": {"type": "panel", "size": ["100%", "100%"], "bindings": ve("", False), "controls": [{"form@server_form.long_form": {}}]},
        "raiz": {"type": "panel", "size": ["100%", "100%"], "controls": [{f"normal@{NS}_ui.normal": {}}, {f"roda@{NS}_ui.roda": {}}, {f"guarda@{NS}_ui.guarda_roupa": {}}]}})
    grava(RP + "/ui/_ui_defs.json", {"ui_defs": [f"ui/{NS}_ui.json"]})
    grava(RP + "/ui/server_form.json", {"namespace": "server_form", "main_screen_content": {"type": "panel", "size": ["100%", "100%"], "controls": [{"server_form_factory": {"type": "factory", "control_ids": {"long_form": f"@{NS}_ui.raiz", "custom_form": "@server_form.custom_form"}}}]}})
    return POS, P2
def item(n, im): img(f"{RP}/textures/items/{NS}/{n}.png", im)
def icone_katana():
    im = Image.open(os.path.dirname(os.path.abspath(__file__)) + "/icones/katana.png").convert("RGBA").rotate(-45, Image.BICUBIC, expand=True); im = im.crop(im.getbbox()); l = max(im.size)
    q = Image.new("RGBA", (l, l)); q.alpha_composite(im, ((l - im.width) // 2, (l - im.height) // 2)); return q.resize((64, 64), Image.LANCZOS)
def cristal():
    """Pérola facetada com uma lua dentro, em pixel art de 32 ampliada."""
    n = 32; im = Image.new("RGBA", (n, n)); px = im.load(); c = 15.5
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c; R_ = math.hypot(dx, dy); a = math.atan2(dy, dx)
            if R_ > 13.4 - .9 * abs(math.sin(a * 4)): continue
            faceta = int((a + math.pi) / (math.pi / 4)); luz = .5 - .5 * (dx + dy) / 19 + (.07 if faceta % 2 else -.05)
            cor = [95 + 130 * luz, 35 + 130 * luz, 165 + 90 * luz]
            if R_ > 11.6: cor = [v * .42 for v in cor]
            elif math.hypot(dx, dy) < 6.6 and math.hypot(dx - 3, dy + 2) > 5.4: cor = [255, 232, 150]
            elif R_ < 7.4: cor = [v * .72 for v in cor]
            if (x, y) in ((9, 8), (10, 8), (9, 9), (8, 10), (11, 7)): cor = [255, 255, 255]
            px[x, y] = tuple(int(max(0, min(255, v))) for v in cor) + (255,)
    item("cristal", im.resize((64, 64), Image.NEAREST))
def itens():
    for r in roupas.ROUPAS: item("roupa_" + r[0], recorta("roupa_" + r[0], 64, .01))
    item("katana", icone_katana()); g = disco(64, (255, 200, 90), True, .07); s = arte.circulo_magico(128, (120, 220, 255), 2, False); q = Image.fromarray(s.astype("uint8"), "RGBA").resize((50, 50), Image.LANCZOS); g.alpha_composite(q, (7, 7)); d = ImageDraw.Draw(g)
    d.ellipse([22, 22, 42, 42], outline=(255, 80, 80), width=2); [d.line(l, fill=(255, 80, 80), width=2) for l in ([32, 15, 32, 26], [32, 38, 32, 49], [15, 32, 26, 32], [38, 32, 49, 32])]; d.ellipse([30, 30, 34, 34], fill=(255, 240, 200)); item("gatilho", g)
    cristal(); nomes = ["katana", "gatilho", "cristal"] + ["roupa_" + r[0] for r in roupas.ROUPAS]
    grava(RP + "/textures/item_texture.json", {"resource_pack_name": NS, "texture_name": "atlas.items", "texture_data": {f"{NS}_{n}": {"textures": f"textures/items/{NS}/{n}"} for n in nomes}})
def previa(pos, f):
    K = 4; im = Image.new("RGBA", (330 * K, 240 * K), (70, 110, 70, 255)); im.alpha_composite(Image.open(f"{RP}/{UI}roda.png").resize((232 * K, 232 * K)), (49 * K, 4 * K))
    for n, x, y, t in pos: b = Image.open(f"{RP}/{UI}{n}.png").resize((t * K, t * K), Image.LANCZOS); im.alpha_composite(b, (int((165 + x - t / 2) * K), int((120 + y - t / 2) * K)))
    im.save(f)
def tudo():
    botoes(); fundo(); p, q = tela(); itens()
    if os.environ.get("PREVIA"): previa(p, os.environ["PREVIA"] + "/roda.png"); previa(q, os.environ["PREVIA"] + "/guarda.png")
