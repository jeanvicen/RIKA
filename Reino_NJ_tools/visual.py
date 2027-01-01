"""Modelo, texturas, animações e sons. Tudo desenhado por código, nada copiado do jogo. Por 0neajx."""
from base import *
import numpy as np, random, subprocess, tempfile, wave
from PIL import Image, ImageDraw
TAM = 128
# osso: (pai, pivô, [(nome, origem, tamanho, inflar)])
OSSOS = {
    "waist": (None, (0, 12, 0), []),
    "body": ("waist", (0, 24, 0), [("tronco", (-4, 12, -2), (8, 12, 4), 0), ("trapo", (-4, 8, -2.3), (8, 4, 1), 0), ("trapo2", (-3, 9, 1.4), (6, 3, 1), 0), ("osso", (-1, 20, 2), (2, 2, 1), 0), ("osso", (-1, 17, 2), (2, 2, 1), 0), ("osso", (-1, 14, 2), (2, 2, 1), 0)]),
    "head": ("body", (0, 24, 0), [("cranio", (-4, 26, -4), (8, 6, 8), 0), ("cabelo", (-3, 31.6, -2), (5, 1, 6), 0), ("cabelo", (2, 29, 2), (2, 3, 2), .2)]),
    "mandibula": ("head", (0, 26, 2), [("queixo", (-3, 24, -3.6), (6, 2, 6), 0)]),
    "rightArm": ("body", (-5, 22, 0), [("braco", (-8, 17, -2), (4, 7, 4), 0), ("antebraco", (-7.5, 12, -1.5), (3, 5, 3), 0), ("garra", (-7.5, 10.5, -1.5), (1, 2, 1), 0), ("garra", (-5.5, 10.5, -1.5), (1, 2, 1), 0)]),
    "rightItem": ("rightArm", (-6, 15, 1), []),
    "leftArm": ("body", (5, 22, 0), [("braco", (4, 17, -2), (4, 7, 4), 0), ("osso", (5, 14, -1), (2, 3, 2), 0), ("antebraco", (4.5, 11, -1.5), (3, 4, 3), 0), ("garra", (4.5, 9.5, -1.5), (1, 2, 1), 0), ("garra", (6.5, 9.5, -1.5), (1, 2, 1), 0)]),
    "leftItem": ("leftArm", (6, 15, 1), []),
    "rightLeg": ("waist", (-1.9, 12, 0), [("calca", (-3.9, 6, -2), (4, 6, 4), 0), ("osso", (-2.9, 3, -1), (2, 3, 2), 0), ("pe", (-3.9, 0, -2.5), (4, 3, 5), 0)]),
    "leftLeg": ("waist", (1.9, 12, 0), [("calca", (-.1, 4, -2), (4, 8, 4), 0), ("pe", (-.1, 0, -2.5), (4, 4, 5), 0)]),
    "x_corredor": ("head", (0, 24, 0), [("capuz", (-4, 29, -4.2), (8, 4, 9), .35), ("capuz", (-3.5, 23.6, -2), (7, 2, 5), .5)]),
    "x_bruto": ("body", (0, 24, 0), [("pedra", (-9, 21, -3), (5, 4, 6), .2), ("pedra", (4, 21, -3), (5, 4, 6), .2), ("osso", (-8, 25, -1), (1, 3, 1), 0), ("osso", (7, 25, -1), (1, 3, 1), 0), ("corrente", (-5, 14, -3), (10, 2, 1), 0)]),
    "x_engenheiro": ("body", (0, 24, 0), [("mochila", (-3, 14, 2), (6, 7, 4), 0), ("pedra", (-2, 21, 2.5), (4, 2, 3), 0), ("corda", (-4.2, 15, -2.3), (1, 9, 1), 0), ("lampiao", (3, 11, -3), (2, 3, 2), 0)]),
    "x_gritador": ("body", (0, 24, 0), [("bolsa", (-2.5, 20, -4.5), (5, 4, 3), .3), ("osso", (-4.6, 25, 1), (1, 6, 1), 0), ("osso", (3.6, 25, 1), (1, 6, 1), 0)]),
}
def empacota():
    cubos = [(b, i, c) for b, (_, _, l) in OSSOS.items() for i, c in enumerate(l)]; onde = {}; x = y = alt = 0
    for b, i, (_, _, (w, h, d), _) in sorted(cubos, key=lambda c: -(c[2][2][1] + c[2][2][2])):
        L, A = 2 * (w + d), h + d
        if x + L > TAM: x, y, alt = 0, y + alt, 0
        onde[b, i] = (x, y); x += L; alt = max(alt, A)
    assert y + alt <= TAM, y + alt
    return onde
UV = empacota()
def modelo():
    grava(RP + "/models/entity/zumbi.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [
        {"description": {"identifier": f"geometry.{NS}.zumbi", "texture_width": TAM, "texture_height": TAM, "visible_bounds_width": 3, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1.25, 0]},
         "bones": [{"name": b, **({"parent": p} if p else {}), "pivot": list(v), **({"cubes": [{"origin": list(o), "size": list(t), "uv": list(UV[b, i]), **({"inflate": f} if f else {})} for i, (_, o, t, f) in enumerate(l)]} if l else {})} for b, (p, v, l) in OSSOS.items()]},
        {"description": {"identifier": f"geometry.{NS}.vazio", "texture_width": 16, "texture_height": 16, "visible_bounds_width": .1, "visible_bounds_height": .1, "visible_bounds_offset": [0, 0, 0]}, "bones": [{"name": "vazio", "pivot": [0, 0, 0]}]}]})
PELES = {"soldado": ((86, 104, 78), (62, 50, 66), (255, 70, 40)), "corredor": ((120, 116, 96), (96, 34, 34), (255, 170, 40)), "bruto": ((70, 84, 92), (48, 42, 40), (255, 40, 40)), "engenheiro": ((96, 108, 74), (92, 70, 40), (120, 230, 255)), "gritador": ((134, 124, 138), (40, 38, 58), (210, 110, 255))}
def textura(papel):
    pele, pano, brilho = PELES[papel]; R = random.Random(papel); N = np.random.default_rng(len(papel) * 7 + 1); a = np.zeros((TAM, TAM, 4), np.uint8)
    cores = {"tronco": pele, "cranio": pele, "queixo": pele, "braco": pele, "antebraco": pele, "garra": (52, 44, 40), "osso": (206, 198, 170), "trapo": pano, "trapo2": pano, "calca": pano, "pe": (54, 44, 40), "cabelo": (34, 30, 30), "capuz": pano, "pedra": (98, 98, 104), "corrente": (120, 122, 130), "mochila": (104, 76, 44), "corda": (150, 124, 78), "lampiao": (70, 62, 50), "bolsa": (150, 84, 110)}
    def pt(x, y, c, al=255): a[int(y), int(x)] = (*[max(0, min(255, int(q))) for q in c], al)
    mist = lambda c, d, k: tuple(c[i] * (1 - k) + d[i] * k for i in range(3))
    for (b, i), (u, v) in UV.items():
        nome, _, (w, h, d), _ = OSSOS[b][2][i]; cor = cores[nome]
        faces = {"cima": (u + d, v, w, d, 1.16), "baixo": (u + d + w, v, w, d, .5), "dir": (u, v + d, d, h, .82), "frente": (u + d, v + d, w, h, 1), "esq": (u + d + w, v + d, d, h, .82), "tras": (u + 2 * d + w, v + d, w, h, .7)}
        for f, (fx, fy, fw, fh, luz) in faces.items():
            mancha = N.random((3, 3))
            for y in range(fh):
                for x in range(fw):
                    k = luz * (1.08 - .32 * y / max(1, fh)) * (1 + (N.random() - .5) * .2); c = cor
                    if nome in ("tronco", "cranio", "braco", "antebraco") and mancha[min(2, y * 3 // fh), min(2, x * 3 // fw)] > .72: c = mist(cor, (112, 40, 36), .55)
                    if x in (0, fw - 1) or y == fh - 1: k *= .8
                    pt(fx + x, fy + y, [q * k for q in c])
            if nome in ("trapo", "trapo2"):                                  # barra rasgada
                for x in range(fw):
                    for y in range(fh - R.randint(0, 2), fh): a[fy + y, fx + x] = 0
            if nome == "calca":
                for _ in range(3): pt(fx + R.randrange(fw), fy + R.randrange(fh), mist(pele, (0, 0, 0), .2))
        fx, fy, fw, fh, _ = faces["frente"]
        if nome == "tronco":
            for y in range(2, 9):                                             # buraco no peito com costelas
                for x in range(4, 8): pt(fx + x, fy + y, (206, 196, 166) if y % 2 == 0 and x > 4 else (46, 12, 14))
            pt(fx + 4, fy + 4, brilho, 12)                                    # brasa no coração
            for y in range(0, 12):                                            # camisa no outro lado
                for x in range(0, 4 - (y > 8)): pt(fx + x, fy + y, [q * (1.05 - .03 * y) * (1 + (N.random() - .5) * .18) for q in pano])
        if nome == "cranio":
            for ox in (1, 5):
                for y in (2, 3):
                    for x in (0, 1): pt(fx + ox + x, fy + y, (20, 10, 12))
            pt(fx + 2, fy + 3, brilho, 12); pt(fx + 5, fy + 3, brilho, 12); pt(fx + 5, fy + 2, mist(brilho, (30, 10, 10), .3), 12)
            pt(fx + 3, fy + 4, (30, 14, 14)); pt(fx + 4, fy + 4, (30, 14, 14))
            for x in range(1, 7): pt(fx + x, fy + 5, (214, 204, 172) if x % 2 else (40, 14, 14))
        if nome == "queixo":
            for x in range(6): pt(fx + x, fy, (214, 204, 172) if x % 2 == 0 else (60, 18, 18))
        if nome == "lampiao":
            for g in ("frente", "dir", "esq", "tras"):
                gx, gy, gw, _, _ = faces[g]
                for x in range(gw): pt(gx + x, gy + 1, (255, 214, 120), 12)
        if nome == "bolsa":
            for x in range(1, fw - 1): pt(fx + x, fy + 1, brilho, 12)
    return Image.fromarray(a)
def olho():
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
    d.ellipse((2, 7, 29, 24), (24, 14, 20)); d.ellipse((4, 9, 27, 22), (196, 188, 168)); d.ellipse((9, 8, 22, 23), (110, 16, 24)); d.ellipse((11, 10, 20, 21), (232, 60, 40)); d.rectangle((15, 9, 16, 22), (16, 6, 8)); d.point([(12, 12), (13, 12)], (255, 230, 200))
    for x0, y0, x1, y1 in ((8, 7, 6, 2), (15, 6, 15, 0), (23, 7, 25, 2)): d.line((x0, y0, x1, y1), (222, 176, 70), 2)     # coroa
    for p in ((5, 14), (6, 17), (25, 13), (24, 18)): d.point(p, (150, 30, 30))
    return im
def capa():
    im = Image.new("RGB", (256, 256)); p = im.load(); R = random.Random(5)
    for y in range(256):
        for x in range(256): k = y / 255; p[x, y] = (int(18 + 46 * k), int(6 + 8 * k), int(26 + 6 * k))
    d = ImageDraw.Draw(im); d.ellipse((66, 34, 190, 158), (170, 24, 28)); d.ellipse((72, 40, 184, 152), (206, 40, 36))
    for _ in range(14): x, y, r = R.randint(84, 168), R.randint(54, 136), R.randint(3, 9); d.ellipse((x - r, y - r, x + r, y + r), (176, 28, 30))
    for x in range(0, 256, 8): h = R.choice((18, 26, 34)) + (40 if 88 < x < 168 and x % 24 == 0 else 0); d.rectangle((x, 236 - h, x + 7, 255), (10, 6, 14))
    im = im.convert("RGBA"); o = olho().resize((128, 128), Image.NEAREST); im.alpha_composite(o, (64, 66)); return im
def animacoes():
    P = f"q.property('{NS}:acao')"; A = f"animation.{NS}."; C = "math.cos(q.modified_distance_moved*38.17)"; F = "math.min(1,q.modified_move_speed)"; G = "(variable.attack_time??0)"
    an = {
        "olhar": {"head": {"rotation": ["q.target_x_rotation", "q.target_y_rotation", 0]}},
        "parado": {"body": {"rotation": ["6+math.sin(q.life_time*90)*1.2", 0, "math.sin(q.life_time*45)*1.5"]}, "head": {"rotation": [-4, 0, "9+math.sin(q.life_time*40)*5"]}, "mandibula": {"rotation": ["10+math.sin(q.life_time*130)*5", 0, 0]}, "rightArm": {"rotation": ["math.sin(q.life_time*90)*3-6", 0, 5]}, "leftArm": {"rotation": ["math.cos(q.life_time*80)*4", 0, -7]}},
        # manco: a perna direita arrasta, o corpo cai pro lado dela
        "andar": {"waist": {"position": [0, f"-math.abs({C})*0.8*{F}", 0], "rotation": [0, 0, f"{C}*6*{F}"]}, "body": {"rotation": [f"10*{F}", f"{C}*7*{F}", 0]}, "leftLeg": {"rotation": [f"{C}*52*{F}", 0, 0]}, "rightLeg": {"rotation": [f"-{C}*26*{F}+8*{F}", 0, f"5*{F}"]}, "leftArm": {"rotation": [f"-{C}*30*{F}", 0, 0]}, "rightArm": {"rotation": [f"{C}*18*{F}", 0, 0]}},
        "atacar": {"body": {"rotation": [f"math.sin({G}*180)*14", f"math.sin({G}*360)*16", 0]}, "rightArm": {"rotation": [f"-math.sin({G}*180)*105", f"math.sin({G}*180)*-18", 0]}, "leftArm": {"rotation": [f"-math.sin({G}*180)*60", 0, 0]}, "mandibula": {"rotation": [f"math.sin({G}*180)*25", 0, 0]}},
        "minerar": {"rightArm": {"rotation": ["-62+math.sin(q.life_time*720)*46", 0, 0]}, "body": {"rotation": ["8+math.sin(q.life_time*720)*6", 0, 0]}},
        "construir": {"rightArm": {"rotation": [-58, 0, 0]}, "leftArm": {"rotation": [-46, 0, 0]}, "body": {"rotation": [24, 0, 0]}, "head": {"rotation": [18, 0, 0]}},
        "farejar": {"head": {"rotation": ["14+math.sin(q.life_time*240)*7", "math.sin(q.life_time*70)*34", 0]}, "body": {"rotation": [13, "math.sin(q.life_time*70)*8", 0]}},
        "gritar": {"head": {"rotation": ["-38+math.sin(q.life_time*1400)*3", 0, 0]}, "mandibula": {"rotation": [42, 0, 0], "position": [0, -1, 0]}, "body": {"rotation": [-16, 0, 0]}, "rightArm": {"rotation": [32, 0, 46]}, "leftArm": {"rotation": [32, 0, -46]}}}
    grava(RP + "/animations/zumbi.animation.json", {"format_version": "1.8.0", "animations": {A + k: {"loop": True, "bones": v} for k, v in an.items()}})
    vis = [{"*": True}] + [{f"x_{p}": f"q.property('{NS}:papel')=={i}"} for i, p in enumerate(PAPEIS) if i]
    grava(RP + "/render_controllers/zumbi.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {
        f"controller.render.{NS}.zumbi": {"arrays": {"textures": {"Array.peles": [f"Texture.{p}" for p in PAPEIS]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": [f"Array.peles[q.property('{NS}:papel')]"], "part_visibility": vis},
        f"controller.render.{NS}.vazio": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})
    grava(RP + "/entity/zumbi.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": NS + ":zumbi", "materials": {"default": "entity_emissive_alpha"},
        "textures": {p: f"textures/entity/reino/zumbi_{p}" for p in PAPEIS}, "geometry": {"default": f"geometry.{NS}.zumbi"}, "animations": {k: A + k for k in an},
        "scripts": {"animate": ["parado", "andar", "olhar", "atacar", {"minerar": P + "==1"}, {"construir": P + "==2"}, {"farejar": P + "==3"}, {"gritar": P + "==4"}]},
        "render_controllers": [f"controller.render.{NS}.zumbi"], "enable_attachables": True, "spawn_egg": {"base_color": "#2a1c30", "overlay_color": "#d8402c"}}}})
    grava(RP + "/entity/rastro.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": NS + ":rastro", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/reino/vazio"}, "geometry": {"default": f"geometry.{NS}.vazio"}, "render_controllers": [f"controller.render.{NS}.vazio"]}}})
SR = 32000
def sons():
    R = np.random.default_rng(3); t_ = lambda d: np.arange(int(SR * d)) / SR; rui = lambda n: R.uniform(-1, 1, n)
    def filtro(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt(1 + (f / hi) ** 4) / np.sqrt(1 + (lo / f) ** 4), len(x))
    def voz(t, f0, forma, aspero):    # pregas vocais (serra com tremor) passando por três ressonâncias da garganta
        f = f0 * (1 + .03 * np.sin(2 * np.pi * 27 * t) + .05 * filtro(rui(len(t)), 1, 14) * 20); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; s += aspero * rui(len(t)) * (1 + np.sin(2 * np.pi * 31 * t)) * .5
        return sum(filtro(s, c * .8, c * 1.2) * g for c, g in forma)
    S = {}
    t = t_(1.5); S["gemido1"] = voz(t, 74 + 20 * np.sin(np.pi * t / 1.5), ((420, 1), (900, .7), (2100, .25)), .5) * np.sin(np.pi * t / 1.5) ** .7
    t = t_(1.1); S["gemido2"] = voz(t, 92 - 30 * t / 1.1, ((350, 1), (1100, .5), (2400, .3)), .8) * np.sin(np.pi * t / 1.1) ** .5
    t = t_(1.7); S["grito"] = np.tanh(3 * voz(t, 330 + 420 * np.minimum(t * 4, 1) - 130 * t, ((900, 1), (1900, .9), (3300, .6)), 1.1)) * np.minimum(t * 14, 1) * np.exp(-np.maximum(t - .9, 0) * 4)
    t = t_(.4); S["dor"] = voz(t, 150 - 110 * t, ((520, 1), (1300, .7), (2600, .3)), 1) * np.exp(-t * 7)
    t = t_(1.9); S["morte"] = voz(t, 120 * np.exp(-t * .8) + 20, ((380, 1), (860, .7), (1900, .3)), .9) * np.exp(-t * 1.6)
    t = t_(.16); S["picareta"] = filtro(rui(len(t)), 900, 5200) * np.exp(-t * 48) * 2 + np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 60) * .5
    os.makedirs(RP + "/sounds/reino", exist_ok=True)
    for n, x in S.items():
        x = np.pad(x, (0, 400)); x = (x / abs(x).max() * .85 * 32767).astype("<i2")
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            w = wave.open(f.name, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "3", f"{RP}/sounds/reino/{n}.ogg"], check=True)
    sd = lambda *n, d=24, v=1: {"category": "hostile", "max_distance": d, "sounds": [{"name": "sounds/reino/" + x, "volume": v} for x in n]}
    grava(RP + "/sounds/sound_definitions.json", {"format_version": "1.14.0", "sound_definitions": {NS + ":gemido": sd("gemido1", "gemido2", v=.8), NS + ":grito": sd("grito", d=64), NS + ":dor": sd("dor"), NS + ":morte": sd("morte"), NS + ":picareta": sd("picareta", d=20)}})
    grava(RP + "/sounds.json", {"entity_sounds": {"entities": {NS + ":zumbi": {"volume": 1, "pitch": [.85, 1.1], "events": {"ambient": NS + ":gemido", "hurt": NS + ":dor", "death": NS + ":morte", "step": {"sound": "mob.zombie.step", "volume": .15, "pitch": 1}}}}}})
def tudo():
    modelo(); animacoes(); sons(); D = RP + "/textures/"; os.makedirs(D + "entity/reino", exist_ok=True); os.makedirs(D + "items", exist_ok=True)
    for p in PAPEIS: textura(p).save(f"{D}entity/reino/zumbi_{p}.png")
    Image.new("RGBA", (16, 16)).save(D + "entity/reino/vazio.png"); olho().save(D + "items/reino_olho.png")
    grava(D + "item_texture.json", {"resource_pack_name": "reino", "texture_name": "atlas.items", "texture_data": {NS + ".olho": {"textures": "textures/items/reino_olho"}}})
    c = capa()
    for P in (BP, RP): c.save(P + "/pack_icon.png")
