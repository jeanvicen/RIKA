"""Monta o addon inteiro: base do Sakura + arte + gestos + dados + remendos + itens + receitas + ícones -> .mcaddon
uso: python3 monta.py <pasta de trabalho> [--zip]"""
import sys, os, re, json, glob, shutil, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import base as B, gera_arte, gestos, poderes; from arte import gravar, NS
CAT = {"anjo": ["pena", "lanca_luz", "espada_luz", "leao_luz", "asas", "escudo_luz", "portao", "sino", "selo_anjo", "sol"], "veu": ["fita", "agulha", "cortina", "chicote", "leque_veu", "danca", "casulo_veu", "mascara", "dragao_veu", "flor"], "oni": ["lanca_oni", "garra", "olho"]}
TXT = {"anjo": ("Hashira Angélico", "§e", "A luz obedece"), "veu": ("Hashira do Véu", "§5", "O pano corta"), "oni": ("Raça Oni", "§4", "O sangue é arma")}
def troca(p, pares):
    s = open(p, encoding="utf-8").read()
    for a, b in pares: assert a in s, (os.path.basename(p), a[:80]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
def constante(s, nome, f):
    m = re.search(r"^export const %s = (.*?);$" % nome, s, re.M); v = json.loads(m[1]); v = f(v) or v; return s[: m.start(1)] + json.dumps(v, ensure_ascii=False) + s[m.end(1):]

def dados(bp, rp, vis):
    t = poderes.todos(); l = [(x["gesto"], x["i"], x["fam"], {"anjo": "an", "veu": "ve"}[k]) for k, v in t.items() for x in v]; dur, hit = gestos.gera(rp, l); t["oni"] = poderes.le_oni(); L = {}
    for k, ps in t.items():
        cats = list(dict.fromkeys(x["cat"] for x in ps)); sup = len(cats) - 1
        L[k] = dict(nome=TXT[k][0], txt=TXT[k][1], frase=TXT[k][2], cats=[dict(nome=c, n=sum(x["cat"] == c for x in ps), icone=f"q_{k}{i}") for i, c in enumerate(cats)],
            poderes=[{**{a: x[a] for a in ("id", "cat", "nome", "desc", "cd", "passos", "gesto", "i")}, "hit": x.get("hit") or hit[x["gesto"]], "icone": f"p_{x['id']}", **({"final": 1} if (x["cat"] == "Supremas" or x["id"] == "on11") else {})} for x in ps])
    golpes = {k: [dur[k], hit[k]] for k in dur if re.match(r"(an|ve)_[a-z]+1?$", k) and k in hit}
    open(f"{bp}/scripts/dados_classes.js", "w", encoding="utf-8").write("// gerado por monta.py: os poderes de cada linhagem e o tempo de cada golpe\n" + f"export const LINHAGENS = {json.dumps(L, ensure_ascii=False)};\nexport const GOLPES = {json.dumps(golpes)};\n")
    c = f"{bp}/scripts/dados.js"; s = open(c, encoding="utf-8").read(); s = constante(s, "VISUAIS", lambda v: v + [x for x in vis if x not in v]); s = constante(s, "GESTOS", lambda g: {**g, **dur}); open(c, "w", encoding="utf-8").write(s)
    m = open(f"{bp}/entities/{NS}_selo.json").read()
    for n in vis:
        f = f"{bp}/entities/{NS}_{n}.json"
        if not os.path.exists(f): open(f, "w").write(m.replace(f'"{NS}:selo"', f'"{NS}:{n}"'))
    u = json.load(open(f"{bp}/entities/{NS}_tigre.json")); d = u["minecraft:entity"]["description"]; d["identifier"] = f"{NS}:urso"; d["properties"][f"{NS}:cor"] = {"type": "int", "range": [0, 3], "default": 0, "client_sync": True}; c = u["minecraft:entity"]["components"]
    c["minecraft:health"] = {"value": 220, "max": 220}; c["minecraft:attack"] = {"damage": 24}; c["minecraft:collision_box"] = {"width": 1.5, "height": 1.7}; c["minecraft:knockback_resistance"] = {"value": 1}; c["minecraft:rideable"]["seats"][0]["position"] = [0, 1.45, 0.1]; gravar(bp, f"entities/{NS}_urso.json", u)
    o = json.load(open(f"{bp}/entities/{NS}_oni.json")); o["minecraft:entity"]["description"]["properties"].update({f"{NS}:c_{k}": {"type": "float", "range": [0.0, 1.0], "default": 1.0, "client_sync": True} for k in ("bd", "be", "pd", "pe", "cab")}); gravar(bp, f"entities/{NS}_oni.json", o); return L

def remendos(bp):
    s = f"{bp}/scripts/"
    for f in glob.glob(f"{AQUI}/scripts/*.js"): shutil.copy(f, s)
    troca(s + "passos.js", [("function semBalanco(p, quer)", "export function semBalanco(p, quer)"), ("    const s = est(p); const id = mao(p)?.typeId, lam", "    const s = est(p); if (s.classe) continue; const id = mao(p)?.typeId, lam"), ("§f✧ Instinto", "§f✧ Concentração Absoluta")])
    troca(s + "hashira.js", [("const solido = (d, v)", "export const solido = (d, v)"), ("function parede(p, c) {", "export function parede(p, c) {"), ("Modo Instinto", "Concentração Absoluta"), ("O instinto adormeceu", "A concentração se desfez")])
    troca(s + "menu.js", [("Modo Instinto", "Concentração Absoluta")])
    troca(s + "voo.js", [("export const deixaVoar = (p) => desperto(p) &&", 'export const deixaVoar = (p) => (est(p).classe === "anjo" && temAsas(p) && !est(p).pose) || desperto(p) &&')])
    troca(s + "servos.js", [("export function invocar(p, tipo, n = 1) {", "export function invocar(p, tipo, n = 1, ao) {"), ('e.setDynamicProperty(N + "dono", p.id); if (p.isValid)', 'e.setDynamicProperty(N + "dono", p.id); if (ao) tentar(() => ao(e, i), "jeito do servo"); if (p.isValid)')])
    troca(s + "onis.js", [('nome: "Fraco B"', 'nome: "Oni Comum"'), ('nome: "Fraco A"', 'nome: "Oni Forte"'), ('nome: "Ancestral"', 'nome: "Oni Ancestral"'), ('nome: "Chefe"', 'nome: "Oni Superior"'), ('nome: "Rei dos Onis"', 'nome: "Oni Especial"'),
        ("const semOni = ", "export const semOni = "), ("function cacar(e) { ", 'export function cacar(e) { if (e.hasTag("njs_joelhos")) return; '), ("function sossegar(e) {", "export function sossegar(e) {"), ('e.hasTag("njs_rendido")) return; const m = membroDe(e), c =', 'e.hasTag("njs_rendido") || e.hasTag("njs_joelhos")) return; const m = membroDe(e), c =')])
    troca(s + "chapeu.js", [('setTitle("§dSamurai Sakura", { subtitle: "§fMil Pétalas"', 'setTitle("§dHashira da Sakura", { subtitle: "§fInsetos, feras e mil pétalas"'), ("darOrbe(p); p.sendMessage(", "darOrbe(p); vestirMestre(p); p.sendMessage("), ("Os poderes ficam mesmo sem o chapéu.", "O chapéu solta kunais sozinho em quem chega perto. Para desviar de tudo, ligue a §fConcentração Absoluta§7 no painel.")])
    troca(s + "onis.js", [('|| e.hasTag("njs_rendido")) return; const c', '|| e.hasTag("njs_rendido") || e.hasTag("njs_joelhos")) return; const c')])   # de joelhos não esquiva: é a hora da cabeça
    troca(s + "volta.js", [("Samurai Sakura: desfaz", "Hashiras: desfaz")]); troca(s + "nucleo.js", [("[SamuraiSakura]", "[Hashiras]"), ("Samurai Sakura: Mil Pétalas - núcleo", "Hashiras: Três Lâminas - núcleo")])
    troca(s + "maldicao.js", [('"clarao_sakura"', '"clarao_rosa"')])   # essa partícula nunca existiu na base
    c = open(s + "chapeu.js", encoding="utf-8").read(); i = c.index("import "); open(s + "chapeu.js", "w", encoding="utf-8").write(c[:i] + 'import { vestirMestre } from "./mestre.js";\n' + c[i:])
    troca(s + "main.js", [("// Samurai Sakura: Mil Pétalas - criado por @0neajx", "// Hashiras: Três Lâminas - criado por @0neajx"), ('import "./samurai.js";', 'import "./samurai.js";\n' + "\n".join(f'import "./{m}.js";' for m in ("forja", "classes", "cortes", "niveis", "sangue", "duelo", "mestre"))),
        ('"§d✿ Samurai Sakura ✿§7 Faça o §fchapéu de palha§7 §7e vista. A receita é longa: Palha Celestial, Coração da Cerejeira e Fio do Vazio."', '"§f✦ Hashiras: Três Lâminas ✦§r\\n§d✿ Chapéu de Palha§7 (na cabeça): insetos, feras e sakura.\\n§e✧ Manto Angélico§7 (no peito): cem poderes de luz.\\n§5≈ Manto do Véu§7 (no peito): cem poderes de pano.\\n§4Sangue de Oni§7: cai dos Onis da noite. Eles só morrem sem a cabeça."')])

ITEM = lambda i, c, cat="equipment": {"format_version": "1.21.120", "minecraft:item": {"description": {"identifier": f"{NS}:{i}", "menu_category": {"category": cat}}, "components": c}}
def itens(bp):
    def grava(i, nome, ic=None, cat="equipment", raro="epic", pilha=1, **k): gravar(bp, f"items/{NS}_{i}.json", ITEM(i, {"minecraft:icon": f"{NS}_{ic or i}", "minecraft:display_name": {"value": nome}, "minecraft:max_stack_size": pilha, "minecraft:rarity": raro, **{"minecraft:" + a: b for a, b in k.items()}}, cat))
    for k, cor, n in (("angelico", "§e", "Angélico"), ("veu", "§5", "do Véu")):
        for p, nome, slot, pr in (("roupa", "Manto", "chest", 9), ("hakama", "Hakama", "legs", 7), ("tabi", "Tabi", "feet", 4)): grava(f"{p}_{k}", f"{cor}{nome} {n}", wearable={"slot": f"slot.armor.{slot}", "protection": pr})
    grava("roupa_angelico_asas", "§eManto Angélico com Asas", "roupa_angelico", "none", wearable={"slot": "slot.armor.chest", "protection": 9})
    for i, nome, d, b in (("katana_angelico", "§eKatana Angélica", 20, "Técnica do estilo"), ("katana_veu", "§5Pano Cortante", 18, "Técnica do estilo")): grava(i, nome, cat="none", hand_equipped=True, damage=d, can_destroy_in_creative=False, enchantable={"slot": "sword", "value": 20}, use_modifiers={"use_duration": 30, "movement_modifier": 1.0}, interact_button=b, tags={"tags": ["minecraft:is_sword", f"{NS}:lamina"]})
    for k, nome in (("anjo", "§eEsfera Angélica"), ("veu", "§5Esfera do Véu"), ("oni", "§4Pérola de Sangue")): grava("orbe_" + k, nome, cat="none", cooldown={"category": f"{NS}_gesto", "duration": .9}, allow_off_hand=True, can_destroy_in_creative=False, use_modifiers={"use_duration": 30, "movement_modifier": 1.0}, interact_button="Usar poder")
    grava("bandagem", "§fBandagem", raro="common", pilha=16, allow_off_hand=True)
    grava("sangue_oni", "§4Sangue de Oni", pilha=16, food={"nutrition": 0, "saturation_modifier": 0, "can_always_eat": True}, use_animation="drink", use_modifiers={"use_duration": 1.6, "movement_modifier": .4})
    grava("chifres", "§4Chifres de Oni", raro="rare", wearable={"slot": "slot.armor.head", "protection": 2})
    for k, n in (("bd", "Braço Direito"), ("be", "Braço Esquerdo"), ("pd", "Perna Direita"), ("pe", "Perna Esquerda")): grava("toco_" + k, f"§4Corte: {n}", "toco", "none", "common", allow_off_hand=True); grava("faixa_" + k, f"§fCurativo: {n}", "faixa", "none", "common", allow_off_hand=True)
    for c, n in enumerate(("Comum", "Forte", "Ancestral", "Superior", "Especial")): grava(f"selo_oni_{c}", f"{('§a', '§e', '§6', '§c', '§4')[c]}Selo de Oni {n}", raro=("common", "uncommon", "rare", "epic", "epic")[c], pilha=16)
    R = lambda i, tipo, corpo: gravar(bp, f"recipes/{NS}_{i}.json", {"format_version": "1.20.10", f"minecraft:recipe_{tipo}": {"description": {"identifier": f"{NS}:{i}"}, "tags": ["crafting_table"], **corpo}}); m = lambda x: {"item": "minecraft:" + x}
    # bandagem: cabe no inventário, sem mesa, e qualquer madeira serve
    R("bandagem", "shapeless", dict(ingredients=[{"tag": "minecraft:planks", "count": 3}], unlock=[{"context": "AlwaysUnlocked"}][0], result={"item": f"{NS}:bandagem", "count": 2})); R("bandagem_tora", "shapeless", dict(ingredients=[{"tag": "minecraft:logs"}], unlock={"context": "AlwaysUnlocked"}, result={"item": f"{NS}:bandagem", "count": 2}))
    for k, a, b in (("angelico", "feather", "gold_ingot"), ("veu", "string", "amethyst_shard")):
        for p, arm, pat in (("roupa", "diamond_chestplate", ["ABA", "BXB", "ABA"]), ("hakama", "diamond_leggings", ["ABA", "AXA", "B B"]), ("tabi", "diamond_boots", ["A A", "BXB"])): R(f"{p}_{k}", "shaped", dict(pattern=pat, key={"A": m(a), "B": m(b), "X": m(arm)}, unlock=[m(arm)], result={"item": f"{NS}:{p}_{k}", "count": 1}))
    for c, x in enumerate(("redstone", "iron_ingot", "gold_ingot", "diamond", "netherite_ingot")): R(f"selo_oni_{c}", "shapeless", dict(ingredients=[m("paper") if c == 0 else {"item": f"{NS}:selo_oni_{c - 1}"}, m("rotten_flesh"), m(x)], unlock=[m("rotten_flesh")], result={"item": f"{NS}:selo_oni_{c}", "count": 1}))

def icones(rp):
    d = f"{rp}/textures/{NS}/icones"; f = f"{rp}/textures/item_texture.json"; t = json.load(open(f)); nomes = []
    for p in sorted(glob.glob(f"{AQUI}/icones/*.png")): n = os.path.basename(p)[:-4]; shutil.copy(p, d); nomes.append(n)
    for n in nomes:
        if not re.match(r"[pq]_", n): t["texture_data"][f"{NS}_{n}"] = {"textures": f"textures/{NS}/icones/{n}"}
    gravar(rp, "textures/item_texture.json", t); l = sorted({os.path.relpath(p, rp)[:-4].replace(os.sep, "/") for p in glob.glob(f"{rp}/textures/**/*.png", recursive=True)}); gravar(rp, "textures/textures_list.json", l); return len(nomes)
def textos(bp, rp):
    for p in (bp, rp):
        for f in glob.glob(p + "/texts/*.lang"):
            s = open(f, encoding="utf-8").read(); s = re.sub(r"^pack\.name=.*$", "pack.name=" + B.NOME, s, flags=re.M); s = re.sub(r"^pack\.description=.*$", "pack.description=" + B.DESC, s, flags=re.M)
            if p == rp: s = s.rstrip("\n") + f"\nentity.{NS}:urso.name=Urso\n"
            open(f, "w", encoding="utf-8").write(s)
def monta(saida):
    bp, rp, _ = B.base(saida); vis = gera_arte.gera(bp, rp); L = dados(bp, rp, vis); remendos(bp); itens(bp); n = icones(rp); textos(bp, rp)
    print("visuais", len(vis), "| poderes", {k: len(v["poderes"]) for k, v in L.items()}, "| ícones", n); return bp, rp
def fecha(saida):
    alvo = os.path.join(B.REPO, "arquivos", f"Hashiras_NJ_v{'.'.join(map(str, B.VERSAO))}.mcaddon")
    with zipfile.ZipFile(alvo, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for r, _, fs in sorted(os.walk(saida)):
            for f in sorted(fs): p = os.path.join(r, f); i = zipfile.ZipInfo(os.path.relpath(p, saida), (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(p, "rb").read())
    print(alvo, round(os.path.getsize(alvo) / 1e6, 1), "MB")
if __name__ == "__main__":
    s = os.path.abspath(sys.argv[1]); monta(s)
    if "--zip" in sys.argv: fecha(s)
