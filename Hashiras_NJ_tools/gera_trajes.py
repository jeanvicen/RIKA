"""Escreve trajes, katanas e attachables dos dois Hashiras."""
from arte import *; from trajes import *
TX = f"textures/{NS}/hashiras"
def attach(rp, nome, tipo, fis=(), anims=None, animar=(), setup=None, tex=TX, geo=None):
    gravar(rp, f"attachables/{NS}_{nome}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{NS}:{nome}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": tex, "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{NS}.{geo or nome}"}, "animations": {"a0": f"animation.{NS}.{geo or nome}", **(anims or {})}, "scripts": {"initialize": FISICA_INI + ["v.ve=0;", "v.vg=0;"], "pre_animation": FISICA + list(fis), "animate": ["a0", *animar], **({"parent_setup": setup} if setup else {})}, "render_controllers": [f"controller.render.{NS}.simples"]}}})
def gera(rp, at):
    geos = []; a = lambda n: f"animation.{NS}.{n}"
    for q in ("anjo", "veu"):
        n = "angelico" if q == "anjo" else "veu"; t = (traje_anjo if q == "anjo" else traje_veu)(at); guardada(t, q, True); t.osso("bainha"); geos.append(t)
        geos += [perna(at, "hakama_" + n, "f2f4f7" if q == "anjo" else "f3f1f6", (.78, .81, .86) if q == "anjo" else (.76, .74, .83)), sandalia(at, "tabi_" + n, "xadrez" if q == "anjo" else "faixa"), espada(at, q)]
        attach(rp, "roupa_" + n, 0, anims={"p": a("some"), "sembainha": a("some_bainha")}, animar=[{"p": "c.is_first_person"}, {"sembainha": f"q.equipped_item_any_tag('slot.weapon.mainhand','{NS}:lamina')"}], setup="v.chest_layer_visible=0.0;")
        attach(rp, "hakama_" + n, 0, anims={"p": a("some")}, animar=[{"p": "c.is_first_person"}], setup="v.leg_layer_visible=0.0;"); attach(rp, "tabi_" + n, 0, anims={"p": a("some")}, animar=[{"p": "c.is_first_person"}], setup="v.boot_layer_visible=0.0;")
        attach(rp, "katana_" + n, 0, FIS_VEU if q == "veu" else (), {"mao": a("pose.espada3"), "olho": a("pose.espada1"), "semb": a("some_bainha"), "saca3": a("saca3"), "saca1": a("saca1"), "sumiu": a("some_mao")}, [{"mao": "!c.is_first_person"}, {"olho": "c.is_first_person"}, {"semb": "c.is_first_person"}, {"saca3": "!c.is_first_person"}, {"saca1": "c.is_first_person"}, {"sumiu": f"!c.is_first_person && q.equipped_item_any_tag('slot.armor.chest','{NS}:forma')"}])
    for g in geos: gravar(rp, f"animations/{NS}_{g.nome}.animation.json", anim(a(g.nome), g.anim))
    return geos
def fecha(rp, at, geos, arq="hashiras"):
    h = at.salvar(f"{rp}/textures/{NS}/{arq}.png")
    for g in geos: gravar(rp, f"models/entity/{NS}_{g.nome}.geo.json", g.json(at.L, h))
    return h
if __name__ == "__main__": import sys; at = Atlas(); print("altura do atlas", fecha(sys.argv[1], at, gera(sys.argv[1], at)), at.topo)
