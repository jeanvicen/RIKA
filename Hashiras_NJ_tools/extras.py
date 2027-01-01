"""Curativos no corpo, tocos do Oni, kunai, orbes, chifres e o que liga tudo isso ao jogo."""
from arte import *; import efeitos as F
from efeitos import carne, faixa, nova, plano, LUZ, rampa, RAMPA
PELE = "d9a98c"
def pele_(f, w, h):
    im = pano(w, h, PELE, "pl" + f, .5, .08); r = rng("sgt", f); W = im.shape[1]
    if f in ("up", "down"): return carne(f, w, h) if f == "down" else im
    for x in range(W): q = int((.25 + r.random() * .5) * im.shape[0]); im[-q:, x] = cor("7c0f15" if r.random() < .6 else "9c1a20")
    return im
def tocos(at):
    """preso no tronco e no quadril: aparece certo mesmo com o membro encolhido"""
    G = []
    for lado, x, braco in (("bd", -8, 1), ("be", 4, 1), ("pd", -3.9, 0), ("pe", -.1, 0)):
        o = "body" if braco else "root"; s = -1 if x < 0 and braco else 1 if braco else (-1 if lado == "pd" else 1); alto, y = (4.2, 19.6) if braco else (4.6, 7.2); cx = x + 2
        for tipo in ("toco", "faixa"):
            g = Geo(at, f"{tipo}_{lado}").esqueleto()
            if tipo == "toco":
                g.cubo(o, (x + .1, y, -1.9), (3.8, alto, 3.8), pele_, .06); g.cubo(o, (x + .5, y - .7, -1.5), (3, .9, 3), lambda f, w, h: carne(f, w, h) if f in ("up", "down") else tons(lisa(w * D, h * D, "8a1018"), .7 + .5 * ruido(round(h * D), round(w * D), "b" + f, 2))); g.cubo(o, (cx - .5, y - 1.3, -.5), (1, 1.2, 1), "efe6d2"); r = rng("gt", lado)
                for i, q in enumerate((1.9, 3, 1.3, 2.2)): n = g.osso(f"gota{i}", o, (x + .6 + r.random() * 2.8, y, -1.4 + r.random() * 2.8)); p = g.b[n]["pivot"]; g.cubo(n, (p[0] - .22, y - q, p[2] - .22), (.45, q, .45), "8f141b"); g.anim[n] = {"scale": [1, f"1+math.sin(q.life_time*{150 + i * 37}+{i * 80})*0.35", 1]}
            else:
                g.cubo(o, (x, y - .5, -2), (4, alto + .7, 4), faixa, .3); g.cubo(o, (x - .4, y + .6, -2.4), (4.8, 1.3, 4.8), faixa, rot=(4, 0, 9 * s)); g.cubo(o, (x - .35, y + 2.3, -2.35), (4.7, 1.2, 4.7), faixa, rot=(-5, 0, -7 * s))
                if braco: [g.cubo(o, (-.9, 11.6, z), (1.9, 14.6, .35), faixa, rot=(0, 0, s * 33), piv=(0, 18.5, z)) for z in (-2.62, 2.3)]; g.cubo(o, (x + (.4 if s < 0 else -.4), 23.9, -1.2), (4, .5, 2.4), faixa)
                else: g.cubo(o, (-4.3, 11.1, -2.5), (8.6, 1.3, 5), faixa)
                fr = -2.9; n = g.osso("no", o, (cx, y + 2.2, fr)); g.cubo(n, (cx - .8, y + 1.5, fr - .5), (1.6, 1.4, .9), faixa)
                for t in (-1, 1): q = g.osso(f"ponta{t}", n, (cx, y + 2.1, fr), (0, 0, t * 20)); g.cubo(q, (cx - .5, y - 2.9, fr - .1), (1, 5, .22), faixa); g.anim[q] = {"rotation": [f"v.cx*-0.3-4+math.sin(q.life_time*120+{t * 50})*5", 0, f"math.sin(q.life_time*90+{t * 70})*6"]}
            G.append(g)
    return G
def kunai(at):
    g = nova(at, "kunai", True); g.osso("gira", "raiz", (0, 12, 0)); g.anim = {"gira": {"rotation": [0, 0, "q.life_time*1100"]}}
    def lam(f, w, h):
        im = np.zeros((48, 18, 4))
        for y in range(48):
            l = 8.5 * (y / 30 if y < 30 else max(.2, 1 - (y - 30) / 18 * .85))
            for x in range(18):
                d = abs(x - 8.5)
                if d <= l: im[y, x] = cor("f6e3ee" if d > l - 1.3 else "4a4a55" if d < .8 else "8d909e" if x < 9 else "6b6e7c")
        return im
    for a in (0, 90): plano(g, "gira", (0, 12, -4.2), (3.6, 9.6), lam(0, 0, 0), "up", rot=(0, 0, a), piv=(0, 12, 0))
    g.cubo("gira", (-.55, 11.45, .6), (1.1, 1.1, 5), lambda f, w, h: pano(w, h, "e889ad", "cabo", 1.2, .25)); g.cubo("gira", (-.75, 11.25, .2), (1.5, 1.5, .7), lambda f, w, h: metal(w, h, "e6bb5c")); [g.cubo("gira", (-1.2, 11.7, 6.6), (2.4, .6, .6), lambda f, w, h: metal(w, h, "8d909e"), rot=(0, a, 0), piv=(0, 12, 6.9)) for a in (0, 45, 90, 135)]
    t = g.osso("fita", "gira", (0, 12, 7.4)); g.cubo(t, (-.5, 11.9, 7.4), (1, .2, 6), lambda f, w, h: pano(w, h, "ffc4d8", "fitak", .5, .1)); g.anim[t] = {"rotation": ["math.sin(q.life_time*900)*14", "math.cos(q.life_time*700)*14", 0]}; return g
def _mao(at, nome):
    g = Geo(at, nome).esqueleto(); g.osso("rightItem", "rightArm", (-6, 15, 1)); g.osso("pose", "rightItem", (-6, 13, 0)); g.osso("item", "pose", (-6, 13, 0)); return g
def globo(tipo, W=64, H=32):
    """o desenho de cada bola: sol com raios, pérola de seda, sangue com olho"""
    y, x = np.mgrid[0:H, 0:W]; u = x / W; v = y / H; n = ruido(H, W, "gl" + tipo, 8); im = np.zeros((H, W, 4)); im[..., 3] = 110
    def mix(k, cs): p = np.linspace(0, 1, len(cs)); c = np.array([cor(q)[:3] for q in cs]); [im.__setitem__((Ellipsis, i), np.interp(np.clip(k, 0, 1), p, c[:, i])) for i in range(3)]
    if tipo == "anjo":
        mix(.45 + .35 * np.cos(u * 8 * 2 * math.pi) * np.sin(v * math.pi) + .3 * (n - .5) + .25 * np.cos(v * math.pi) ** 2, ["c99236", "f0c566", "fff0bd", "ffffff"]); m = abs(v - .5) < .05; im[m, :3] = cor("fff9e2")[:3]; im[m, 3] = 30
    elif tipo == "veu": mix(.5 + .5 * np.sin((u * 3 + v * 1.2 + .25 * np.sin(v * 9 + u * 6.283)) * 2 * math.pi), ["6d3fa8", "b583e6", "f0dcff", "f6a9c4", "b583e6"])
    else:
        mix(np.clip(n * 1.3 - .15, 0, 1), ["2c0207", "7c0712", "c4121f", "8d0913"]); veia = abs(np.sin(u * 6.283 * 4 + n * 9) * np.sin(v * 7 + n * 6)) < .09; im[veia, :3] = cor("ff4a4a")[:3]; im[veia, 3] = 50
        du = np.minimum(abs(u), 1 - u) * 2 * 1.9; dv = (v - .5) * 1.9; r = np.hypot(du * 1.0, dv); im[r < .46] = cor("ffc832", 40); im[(r < .46) & (r > .36)] = cor("d9731a", 60); im[(du < .09) & (abs(dv) < .34)] = cor("0a0304")
    return im
def orbes(at):
    G = []; C = (-6, 13, 0)
    g = _mao(at, "orbe_anjo"); b = g.osso("bola", "item", C); bola(g, b, C, 2.5, globo("anjo")); h = g.osso("aro", "item", C); h2 = g.osso("aro2", "item", C)
    for i in range(16): a = i * 22.5; g.cubo(h, (-6.9, 12.7, -4), (1.8, .6, .6), lambda f, w, h_: LUZ(metal(w, h_, "f1c766", seed="aro"), 130), rot=(0, a, 0), piv=C); i % 2 or g.cubo(h2, (-6.5, 12.8, -4.8), (1.2, .4, .4), lambda f, w, h_: LUZ(metal(w, h_, "fff4cf", seed="aro2"), 70), rot=(0, a, 0), piv=C)
    im = F.asa()
    for s in (-1, 1): w = g.osso(f"asa{s}", "item", (-6 + s * 1.8, 13.5, .6), (0, s * -18, 0)); x = -6 + s * 5; g.cubo(w, (x - 3.4, 10.4, .8), (6.8, 8, .02), {"north": im if s > 0 else im[:, ::-1], "south": im[:, ::-1] if s > 0 else im}); g.anim[w] = {"rotation": [0, f"{-s}*(18+math.sin(q.life_time*260)*18)", 0]}
    g.anim.update({"bola": {"position": [0, "math.sin(q.life_time*110)*0.35", 0], "rotation": [0, "q.life_time*40", 0]}, "aro": {"rotation": [18, "q.life_time*70", "math.sin(q.life_time*60)*10"]}, "aro2": {"rotation": [-60, "q.life_time*-90", 20]}}); G.append(g)
    g = _mao(at, "orbe_veu"); b = g.osso("bola", "item", C); bola(g, b, C, 2.5, globo("veu"))
    for i in range(3):
        o = g.osso(f"v{i}", "item", C, (0, i * 120, 0)); pai = o
        for k in range(5): a = k * 30; n = g.osso(f"v{i}_{k}", pai, (-6, 13 - k * .25, 0)); g.cubo(n, (-7.3, 12 - k * .3, -3.9 - k * .12), (2.3, 1.9 - k * .2, .12), lambda f, w, h, k=k, i=i: LUZ(pano(w, h, ("f6eefc", "c79bea", "f0a8be")[i], f"vv{k}", .5, .2), 200), rot=(0, a, 10), piv=(-6, 13, 0)); 
        g.anim[o] = {"rotation": ["math.sin(q.life_time*80+%d)*16" % (i * 90), f"q.life_time*{(64, -52, 78)[i]}", f"math.cos(q.life_time*70+{i * 60})*18"]}
    g.anim["bola"] = {"position": [0, "math.sin(q.life_time*100)*0.35", 0], "rotation": [0, "q.life_time*-36", 0]}; G.append(g)
    g = _mao(at, "orbe_oni"); b = g.osso("bola", "item", C); bola(g, b, C, 2.5, globo("oni"))
    for s in (-1, 1): g.cubo(b, (-6 + s * 1.3 - .4, 14.6, -.4), (.8, 1.9, .8), "1d1214", rot=(0, 0, -s * 24)); g.cubo(b, (-6 + s * 1.9 - .25, 16.1, -.25), (.5, 1.2, .5), "d8c8b8", rot=(0, 0, -s * 8))
    o = g.osso("gotas", "item", C); [g.cubo(o, (-6.3, 12.7 + (i % 3 - 1) * .9, -3.9), (.6, .9, .6), lambda f, w, h: LUZ(lisa(w * D, h * D, "b40c18"), 140), rot=(0, i * 60, 0), piv=C) for i in range(6)]; g.anim = {"bola": {"scale": ["1+math.pow(math.abs(math.sin(q.life_time*140)),6)*0.14"] * 3}, "gotas": {"rotation": [14, "q.life_time*110", 0]}}; G.append(g); return G
def chifres(at):
    g = Geo(at, "chifres").esqueleto(); c = lambda k: (lambda f, w, h: tons(pano(w, h, ("2a1a1c", "7a2b2c", "e0cdb6")[k], "ch" + f, .8, .2), np.ones((round(h * D), round(w * D)))))
    for s in (-1, 1):
        x = s * 2.3; pai = "head"; y = 30.6
        for k, (t, h, rz, rx) in enumerate(((1.9, 2.4, 34, -20), (1.5, 2.3, -6, -8), (1.1, 2.2, -16, 14), (.65, 1.9, -12, 12))):
            n = g.osso(f"ch{s}_{k}", pai, (x, y, -2.6), (rx, 0, s * rz)); g.cubo(n, (x - t / 2, y - .25, -2.6 - t / 2), (t, h + .35, t), c(min(2, k))); pai = n; y += h
        for i in range(3): g.cubo("head", (s * 4.06 - .06, 25 + i * 1.1, -3.4 + i * .5), (.1, .35, 2.4 - i * .5), "7c0f15")
    return g
def oni_tocos(at):
    """tampas de carne nos lugares de corte do Oni; cada uma só aparece quando o pedaço falta"""
    g = Geo(at, "oni_tocos", (4, 4, 1.5)); g.osso("root"); g.osso("waist", "root", (0, 12, 0)); g.osso("rightLeg", "root", (-1.9, 12, 0)); g.osso("leftLeg", "root", (1.9, 12, 0)); g.osso("body", "waist", (0, 12, 0)); g.osso("rightArm", "body", (-5, 22, 0)); g.osso("leftArm", "body", (5, 22, 0))
    for n, pai, x, y, w, z in (("t_bd", "rightArm", -8, 17.5, 4, -2), ("t_be", "leftArm", 4, 17.5, 4, -2), ("t_pd", "rightLeg", -3.9, 5.5, 4, -2), ("t_pe", "leftLeg", -.1, 5.5, 4, -2)):
        g.osso(n, pai, (x + 2, y, 0)); g.cubo(n, (x + .1, y, z + .1), (3.8, .9, 3.8), lambda f, w, h: carne(f, w, h) if f in ("up", "down") else lisa(w * D, h * D, "7c0f15")); g.cubo(n, (x + 1.5, y - .8, -.5), (1, 1, 1), "efe6d2")
        for i in range(3): g.cubo(n, (x + .6 + i * 1.1, y - 1.2 - i % 2, z + .4 + i), (.45, 1.6 + i % 2, .45), "8f141b")
    g.osso("t_cab", "body", (0, 24, 0)); g.cubo("t_cab", (-2, 23.7, -2), (4, 1, 4), lambda f, w, h: carne(f, w, h) if f in ("up", "down") else lisa(w * D, h * D, "7c0f15")); g.cubo("t_cab", (-.6, 24.4, -.3), (1.2, .9, 1.2), "efe6d2"); return g
def florzinha(n=22, miolo="ffe08a", c=("ffffff", "ffb7d2", "f07fae")):
    im = np.zeros((n, n, 4)); m = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            dx, dy = (x - m) / m, (y - m) / m; r = math.hypot(dx, dy); a = math.atan2(dy, dx); lim = .62 + .36 * abs(math.cos(2.5 * a)) ** .7 - (.12 if abs(math.cos(2.5 * a)) > .985 else 0)
            if r <= lim: im[y, x] = cor(miolo if r < .2 else c[2] if r > lim - .13 or r < .3 else c[1] if r > .55 else c[0], 110)
    return im
def katana_flor(at):
    """flores vivas que sobem em espiral na lâmina do dono do chapéu"""
    g = _mao(at, "katana_flor"); im = florzinha(); pet = florzinha(12)[:7]
    for i in range(9):
        y = 18.5 + i * 2.6; z = ((y - 15.6) / 27) ** 2 * 6; t = 1.9 - i * .08; o = g.osso(f"volta{i}", "item", (-6, y, z)); f = g.osso(f"flor{i}", o, (-6, y, z - 1.7))
        plano(g, f, (-6, y, z - 1.7), (t, t) if i % 3 else (t * 1.35, t * 1.35), im if i % 4 != 3 else pet, "north", rot=(20, 0, i * 40), piv=(-6, y, z - 1.7))
        g.anim[o] = {"rotation": [0, f"q.life_time*{70 + i * 4}+{i * 77}", 0], "position": [0, f"math.sin(q.life_time*90+{i * 60})*0.5", 0]}; g.anim[f] = {"rotation": [0, 0, f"q.life_time*{-60 if i % 2 else 50}"], "scale": [f"0.85+math.sin(q.life_time*120+{i * 50})*0.18"] * 3}
    return g
def frasco(at):
    """vidro com sangue de Oni: selo de papel, rolha e o sangue que bate"""
    g = _mao(at, "sangue_oni"); o = "item"; v = lambda f, w, h: LUZ(tons(grade(w, h, ["ff4a4a", "b90d1a", "5c0310"]), .8 + .4 * ruido(round(h * D), round(w * D), "fr" + f, 3)), 120)
    for a in (0, 45): g.cubo(o, (-7.7, 10.6, -1.7), (3.4, 3.6, 3.4), v, rot=(0, a, 0), piv=(-6, 12, 0)); g.cubo(o, (-7.85, 10.3, -1.85), (3.7, .4, 3.7), lambda f, w, h: metal(w, h, "b9a06a"), rot=(0, a, 0), piv=(-6, 12, 0)); g.cubo(o, (-7, 14.2, -1), (2, 1.2, 2), lambda f, w, h: metal(w, h, "c9dde6"), rot=(0, a, 0), piv=(-6, 12, 0))
    g.cubo(o, (-7.1, 15.2, -1.1), (2.2, .5, 2.2), lambda f, w, h: metal(w, h, "b9a06a")); g.cubo(o, (-6.7, 15.6, -.7), (1.4, 1, 1.4), lambda f, w, h: pano(w, h, "8a5c34", "rolha", .6, .2)); g.cubo(o, (-7, 11, -2.5), (2, 2.8, .08), lambda f, w, h: kanji(pano(w, h, "f0e2c0", "papel", .5, .1)))
    for s in (-1, 1): g.cubo(o, (-6 + s * 1.2 - .25, 13.9, -.25), (.5, 1.9, .5), "1d1214", rot=(0, 0, -s * 30))
    return g
def kanji(im):
    H, W = im.shape[:2]; c = cor("a01420"); im[int(H * .15):int(H * .85), W // 2 - 1:W // 2 + 1] = c; im[int(H * .3):int(H * .3) + 2, int(W * .15):int(W * .85)] = c; im[int(H * .6):int(H * .6) + 2, int(W * .25):int(W * .75)] = c; return im
def liga(rp, at, attach, geos):
    """escreve modelos, animações, attachables e liga o Oni ao corte; devolve os modelos soltos novos"""
    a = lambda n: f"animation.{NS}.{n}"; grava = lambda g: (geos.append(g), gravar(rp, f"animations/{NS}_{g.nome}.animation.json", anim(a(g.nome), g.anim)))
    for g in tocos(at): grava(g); attach(rp, g.nome, 0, anims={"p": a("some")}, animar=[{"p": "c.is_first_person"}])
    k = kunai(at); grava(k); gravar(rp, f"entity/{NS}_kunai.entity.json", F.ENT("kunai", f"textures/{NS}/hashiras", "kunai", [a("kunai"), a("mira")]))
    for g in orbes(at): grava(g); attach(rp, g.nome, 0, anims={"mao": a("pose.orbe3"), "olho": a("pose.orbe1"), "sumiu": a("some_mao")}, animar=[{"mao": "!c.is_first_person"}, {"olho": "c.is_first_person"}, {"sumiu": f"!c.is_first_person && q.equipped_item_any_tag('slot.armor.chest','{NS}:forma')"}])
    g = frasco(at); grava(g); attach(rp, "sangue_oni", 0, anims={"mao": a("pose.orbe3"), "olho": a("pose.orbe1")}, animar=[{"mao": "!c.is_first_person"}, {"olho": "c.is_first_person"}])
    g = katana_flor(at); grava(g); f = f"{rp}/render_controllers/{NS}.render_controllers.json"; o = json.load(open(f)); o["render_controllers"][f"controller.render.{NS}.flor"] = {"geometry": "Geometry.flor", "materials": [{"*": "Material.default"}], "textures": ["Texture.flor"]}; gravar(rp, f"render_controllers/{NS}.render_controllers.json", o)
    o = json.load(open(f"{rp}/attachables/{NS}_espada_sakura_nua.json")); d = o["minecraft:attachable"]["description"]; d["geometry"]["flor"] = f"geometry.{NS}.katana_flor"; d["textures"]["flor"] = f"textures/{NS}/hashiras"; d["animations"]["flor"] = a("katana_flor"); d["scripts"]["animate"].insert(0, "flor"); d["render_controllers"].append(f"controller.render.{NS}.flor"); gravar(rp, f"attachables/{NS}_espada_sakura_nua.json", o)
    g = chifres(at); grava(g); attach(rp, "chifres", 0, anims={"p": a("some")}, animar=[{"p": "c.is_first_person"}]); t = oni_tocos(at); geos.append(t)
    for n, o in (("bd", "rightArm"), ("be", "leftArm"), ("pd", "rightLeg"), ("pe", "leftLeg")): gravar(rp, f"animations/{NS}_j_sem_{n}.animation.json", anim(a("j.sem_" + n), {o: {"scale": 0}}, True, 3600))
    P = lambda k: f"q.property('{NS}:c_{k}')"; gravar(rp, f"animations/{NS}_oni_corte.animation.json", anim(a("oni_corte"), {o: {"scale": P(k)} for o, k in (("rightFore", "bd"), ("leftFore", "be"), ("rightShin", "pd"), ("leftShin", "pe"), ("head", "cab"))}))
    f = f"{rp}/entity/{NS}_oni.entity.json"; o = json.load(open(f)); d = o["minecraft:client_entity"]["description"]; d["textures"]["tocos"] = f"textures/{NS}/hashiras"; d["geometry"]["tocos"] = f"geometry.{NS}.oni_tocos"; d["animations"]["corte"] = a("oni_corte"); "corte" in d["scripts"]["animate"] or d["scripts"]["animate"].append("corte")
    r = f"controller.render.{NS}.oni_tocos"; d["render_controllers"] = [x for x in d["render_controllers"] if r not in (x if isinstance(x, dict) else {})] + [{r: "||".join(f"{P(k)}<0.9" for k in ("bd", "be", "pd", "pe", "cab")).replace("||", " || ")}]; gravar(rp, f"entity/{NS}_oni.entity.json", o)
    f = f"{rp}/render_controllers/{NS}.render_controllers.json"; o = json.load(open(f)); o["render_controllers"][r] = {"geometry": "Geometry.tocos", "materials": [{"*": "Material.default"}], "textures": ["Texture.tocos"], "part_visibility": [{"*": True}, *[{f"t_{k}": f"{P(k)}<0.9"} for k in ("bd", "be", "pd", "pe", "cab")]]}; gravar(rp, f"render_controllers/{NS}.render_controllers.json", o)
    f = f"{rp}/entity/{NS}_tigre.entity.json"; o = json.load(open(f)); d = o["minecraft:client_entity"]["description"]; d["identifier"] = f"{NS}:urso"; d["textures"] = {"default": f"textures/{NS}/ursos"}; C = list(F.PELOS); d["geometry"] = {c: f"geometry.{NS}.urso_{c}" for c in C}; d["animations"]["a0"] = a("urso"); d["render_controllers"] = [f"controller.render.{NS}.urso"]; gravar(rp, f"entity/{NS}_urso.entity.json", o)
    f = f"{rp}/render_controllers/{NS}.render_controllers.json"; o = json.load(open(f)); o["render_controllers"][f"controller.render.{NS}.urso"] = {"arrays": {"geometries": {"Array.g": [f"Geometry.{c}" for c in C]}}, "geometry": f"Array.g[q.property('{NS}:cor')]", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}; gravar(rp, f"render_controllers/{NS}.render_controllers.json", o)
    return ["kunai"]

SANGUE = {"lanca_luz": "lanca_oni", "fita": "fita_oni", "agulha": "agulha_oni"}
def de_sangue(rp):
    """as armas de luz e de pano, pintadas de sangue para a raça Oni"""
    f = f"{rp}/textures/{NS}/hashiras"; Image.fromarray(np.clip(rampa(np.asarray(Image.open(f + ".png").convert("RGBA")), ["0e0208", "3c040c", "7d0a15", "b31320", "ec4a40"]), 0, 255).astype(np.uint8)).save(f + "_oni.png", optimize=True); v = []
    for n, m in SANGUE.items(): o = json.load(open(f"{rp}/entity/{NS}_{n}.entity.json")); d = o["minecraft:client_entity"]["description"]; d["identifier"] = f"{NS}:{m}"; d["textures"] = {q: f"textures/{NS}/hashiras_oni" for q in d["textures"]}; gravar(rp, f"entity/{NS}_{m}.entity.json", o); v.append(m)
    return v
