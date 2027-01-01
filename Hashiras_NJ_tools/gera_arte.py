"""Junta todos os desenhos: trajes, efeitos, pedaços e urso. devolve a lista de modelos soltos novos."""
import sys; from arte import *; import gera_trajes as T, efeitos as F, trajes, extras
def gera(bp, rp):
    at = Atlas(); geos = T.gera(rp, at); a = lambda n: f"animation.{NS}.{n}"
    g = trajes.traje_anjo(at); g.nome = "roupa_angelico_asas"; trajes.guardada(g, "anjo", True); F.asas_no_corpo(g); geos.append(g); gravar(rp, f"animations/{NS}_{g.nome}.animation.json", anim(a(g.nome), g.anim))
    T.attach(rp, g.nome, 0, anims={"p": a("some"), "sembainha": a("some_bainha")}, animar=[{"p": "c.is_first_person"}, {"sembainha": f"q.equipped_item_any_tag('slot.weapon.mainhand','{NS}:lamina')"}], setup="v.chest_layer_visible=0.0;")
    F.particulas(rp); vis = []
    for g in F.magias(at) + F.pedacos(at): geos.append(g); gravar(rp, f"animations/{NS}_{g.nome}.animation.json", anim(a(g.nome), g.anim)); gravar(rp, f"entity/{NS}_{g.nome}.entity.json", F.ENT(g.nome, T.TX, g.nome, [a(g.nome)] + ([a("mira")] if g.mira else []))); vis.append(g.nome)
    base = np.asarray(Image.open(f"{rp}/textures/{NS}/atlas.png").convert("RGBA"))
    for k, l in F.CLONES.items():
        Image.fromarray(np.clip(F.rampa(base, F.RAMPA[k]), 0, 255).astype(np.uint8)).save(f"{rp}/textures/{NS}/atlas_{k}.png", optimize=True)
        for n in l: o = json.load(open(f"{rp}/entity/{NS}_{n}.entity.json")); d = o["minecraft:client_entity"]["description"]; m = f"{n}_{k}"; d["identifier"] = f"{NS}:{m}"; d["textures"] = {q: f"textures/{NS}/atlas_{k}" for q in d["textures"]}; gravar(rp, f"entity/{NS}_{m}.entity.json", o); vis.append(m)
    vis += extras.liga(rp, at, T.attach, geos)
    g = F.atadura(at); geos.append(g); gravar(rp, f"animations/{NS}_bandagem.animation.json", anim(a("bandagem"), {})); T.attach(rp, "bandagem", 0, anims={"olho": a("bandagem_olho")}, animar=[{"olho": "c.is_first_person"}]); gravar(rp, f"animations/{NS}_bandagem_olho.animation.json", anim(a("bandagem_olho"), {"rightItem": {"rotation": [20, 30, -40], "position": [2, 2, -2]}}))
    at2 = Atlas(1024); ur = [F.urso(at2, c) for c in F.PELOS]; gravar(rp, f"animations/{NS}_urso.animation.json", anim(a("urso"), {**F.anims_urso(), **ur[0].anim})); T.fecha(rp, at2, ur, "ursos")
    h = T.fecha(rp, at, geos); vis += extras.de_sangue(rp); print("atlas", at.L, h, at.topo, "| ursos", at2.H, "| modelos soltos", len(vis)); return vis
if __name__ == "__main__": gera(*[f"{sys.argv[1]}/Hashiras_NJ_{x}" for x in ("BP", "RP")])
