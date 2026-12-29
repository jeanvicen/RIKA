"""Formação de 8 armas (50 modelos) e frota de 1.000 armas: geometria + animação Molang."""
from base import *
import arte, armas
CEL = arte.CEL
FL = {"ciano": "frio", "azul": "frio", "gelo": "frio", "branco": "branco", "roxo": "roxo", "rosa": "roxo", "verde": "verde", "lima": "verde", "vermelho": "vermelho"}
F8 = []
for i in range(8):
    a = math.radians(i * 45 + 22.5); R = (42, 52)[i % 2]
    F8.append((R * math.sin(a), (37, 53)[i % 2], R * math.cos(a)))
F50 = []
for i in range(50):
    el = math.radians(11 + 66 * (i + .5) / 50); az = math.radians(i * 137.508); R = 13 * 16
    F50.append((R * math.cos(el) * math.sin(az), R * math.sin(el), R * math.cos(el) * math.cos(az)))
ATRASO = [((i * 37) % 50) / 50 for i in range(50)]

def conv(cb, base, esc=1, **k):
    bx, by, bz = base; x, y, f = cb["c"]; w, h, l = cb["t"]
    piv = cb["piv"]; pv = (bx + piv[0] * esc, by + piv[1] * esc, bz - piv[2] * esc) if piv else None
    fc = ("north", "south") if l < .1 else FACES
    return cubo(CEL[cb["m"]], (bx + x * esc, by + y * esc, bz - f * esc), (w * esc, h * esc, l * esc), cb["rot"], pv, fc)

def projetil(tipo, g):
    b, m = "b_" + g, armas.M()
    if tipo == "laser": m.c(b, 0, 0, 8, .9, .9, 16).c("b_branco", 0, 0, 8, .4, .4, 16.1)
    elif tipo in ("missil",): m.tubo("prata", 0, 0, -4, 4, 1.1).c("vermelho", 0, 0, 5, 1.3, 1.3, 2.4, (0, 0, 45)).radial("vermelho", 4, 0, 0, 1.6, -3, .4, 2, 2).c("chama", 0, 0, -6.5, 1.6, 1.6, 5, (0, 0, 45))
    elif tipo == "granada": m.c("preto", 0, 0, 0, 2.6, 2.6, 2.6, (45, 30, 0)).c(b, 0, 0, 0, 2.7, .8, 2.7).c("chama", 0, 0, -3, 1, 1, 5)
    elif tipo == "meteoro": m.c("rocha", 0, 0, 0, 6, 6, 6, (35, 20, 45)).c(b, 0, 0, 0, 5.2, 5.2, 5.2, (10, 45, 20)).c("chama", 0, 0, -8, 4, 4, 12, (0, 0, 45))
    elif tipo == "plasma": m.c(b, 0, 0, 0, 3.4, 3.4, 3.4, (45, 0, 45)).c("b_branco", 0, 0, 0, 2.6, 2.6, 2.6).c(b, 0, 0, -5, 1.6, 1.6, 9, (0, 0, 45))
    elif tipo == "chama": m.c("chama", 0, 0, 0, 3.4, 3.4, 9, (0, 0, 45)).c("b_amarelo", 0, 0, 1, 1.8, 1.8, 7)
    elif tipo == "disco": m.c("prata", 0, 0, 0, 7, .5, 7).c("prata", 0, 0, 0, 7, .48, 7, (0, 45, 0)).c(b, 0, 0, 0, 3, .8, 3)
    elif tipo == "onda":
        for q, f in ((6, 0), (9, -4), (12, -8)):
            for a in range(4): m.c(b, 0, q / 2, f, q, .5, .5, (0, 0, a * 90), (0, 0, f))
    elif tipo == "arpao": m.c(b, 0, 0, 0, .7, .7, 15).c("prata", 0, 0, 8, 1.6, 1.6, 3, (0, 0, 45))
    else: m.c(b, 0, 0, 0, .7, .7, 10).c("b_branco", 0, 0, 2, .4, .4, 7)
    return m.cubos

def modelo_formacao(idx, n=8, pos=None, caixa=(12, 9, (0, 3, 0)), ident=None):
    a = armas.L[idx]; g = a[3]; m = a[2](g); pos = pos or F8
    os_ = [osso("raiz", (0, 0, 0))]
    for i in range(n):
        p = pos[i]; bx, by, bz = p
        os_.append(osso(f"a{i}", p, "raiz"))
        os_.append(osso(f"r{i}", p, f"a{i}", [conv(c, p) for c in m.cubos if c["o"] == "r"]))
        for o, pv in (("g", (m.giro[0], m.giro[1], 0)), ("p", m.pulso)):
            cs = [conv(c, p) for c in m.cubos if c["o"] == o]
            if cs: os_.append(osso(f"{o}{i}", (bx + pv[0], by + pv[1], bz - pv[2]), f"r{i}", cs))
        b = m.boca; pb = (bx + b[0], by + b[1], bz - b[2])
        os_.append(osso(f"t{i}", pb, f"a{i}", [conv(c, pb) for c in projetil(a[4], g)]))
        cf = CEL["flash_" + FL.get(g, "quente")]
        os_.append(osso(f"f{i}", pb, f"a{i}", [cubo(cf, (pb[0], pb[1], pb[2] - 1), (13, 13, 0), faces=("north", "south")), cubo(cf, (pb[0], pb[1], pb[2] - 5), (0, 8, 14), faces=("east", "west")), cubo(cf, (pb[0], pb[1], pb[2] - 5), (8, 0, 14), faces=("up", "down"))]))
        pc = (bx, by, bz + 15)
        os_.append(osso(f"c{i}", pc, f"a{i}", [cubo(CEL["circulo"], pc, (24, 24, 0), faces=("north", "south"))]))
    return geo(ident or f"geometry.{NS}.arma_{idx:02d}", os_, 512, 512, caixa)

def modelo_frota():
    os_ = [osso("raiz", (0, 0, 0))]; tot = 0
    for i in range(50):
        a = armas.L[i]; p = F50[i]; m = a[2](a[3]); vis = [c for c in m.cubos if c["m"] not in ("circulo",) and c["t"][2] > .3]
        vol = sorted(vis, key=lambda c: -(c["t"][0] * c["t"][1] * c["t"][2])); esc = []
        for c in vol:                                                  # descarta o gêmeo de 45° dos tubos
            if any(e["c"] == c["c"] and abs(e["t"][0] - c["t"][0]) < .2 for e in esc): continue
            esc.append(c)
            if len(esc) == 5: break
        if not any(c["m"].startswith(("b_", "c_")) for c in esc):
            br = [c for c in vol if c["m"].startswith(("b_", "c_"))]; esc[-1] = br[0] if br else esc[-1]
        tot += len(esc)
        os_.append(osso(f"a{i}", p, "raiz", [conv(c, p) for c in esc]))
        pb = (p[0], p[1], p[2] - 12); os_.append(osso(f"t{i}", pb, f"a{i}", [cubo(CEL["b_" + a[3]], pb, (1.1, 1.1, 22))]))
    print("cubos por camada da frota:", tot + 50, "| total nas 20 camadas:", (tot + 50) * 20)
    return geo(f"geometry.{NS}.frota", os_, 512, 512, (90, 60, (0, 20, 0)))

def eixos(p, bob="0"):
    n = lambda x: f"{r(x):+}"                                     # evita "--" no Molang
    dx, dz = f"(v.px{n(-p[0])})", f"(v.pz{n(p[2])})"; dy = f"(v.py{n(-p[1])}-{bob})" if bob != "0" else f"(v.py{n(-p[1])})"
    return dx, dy, dz

def anim_formacao():
    B = {"raiz": {"rotation": [0, "v.g-q.body_y_rotation", 0]}}
    for i, p in enumerate(F8):
        bob = f"math.sin(q.life_time*{70 + i * 7}+{i * 47})*{1.5 + (i % 3) * .3}"
        dx, dy, dz = eixos(p, f"({bob})"); s = f"(v.s-{i}*v.d)"; nn = f"(v.n-{r(.07 * i)})"
        rec = f"({s}>=0?math.clamp(1-{s}/0.22,0,1):0)"; D = f"(math.sqrt({dx}*{dx}+{dy}*{dy}+{dz}*{dz})-16)"
        B[f"a{i}"] = {"position": [f"math.sin(q.life_time*{41 + i * 5}+{i * 80})*0.9", bob, f"math.cos(q.life_time*{37 + i * 4}+{i * 60})*0.9"],
            "rotation": [f"-math.atan2({dy},math.sqrt({dx}*{dx}+{dz}*{dz}))+math.sin(q.life_time*{90 + i * 11}+{i * 33})*v.am",
                         f"-math.atan2({dx},{dz})+math.cos(q.life_time*{63 + i * 9}+{i * 71})*v.am", f"math.sin(q.life_time*{52 + i * 6}+{i * 29})*(3+v.am)"]}
        cresce = f"math.clamp(({nn}-0.2)/0.35,0,1)"
        B[f"r{i}"] = {"position": [0, 0, f"{rec}*3.4+(1-{cresce})*15"], "rotation": [f"{rec}*-5", 0, 0], "scale": f"{cresce}*(1-math.clamp(v.sa/0.4,0,1))"}
        B[f"g{i}"] = {"rotation": [0, 0, f"v.gi*{1 if i % 2 else -1}+{i * 40}"]}
        B[f"p{i}"] = {"scale": f"1+math.sin(q.life_time*{380 + i * 15}+{i * 50})*0.1+{rec}*0.45"}
        fase = f"({s}*v.vel*16/math.max(16,{D}))"
        B[f"t{i}"] = {"position": [0, 0, f"v.fx?0:-{D}*math.clamp({fase},0,1)"],
            "scale": [f"{s}<0?0:(v.fx?math.clamp(1-{s}/0.16,0,1)*2:({fase}<1?1:0))"] * 2 + [f"{s}<0?0:(v.fx?({s}<0.16?{D}/16:0):({fase}<1?1:0))"]}
        B[f"f{i}"] = {"rotation": [0, 0, f"{i * 45}+v.ts*900"], "scale": f"{s}>=0&&{s}<0.08?1.15-{s}*5:0"}
        B[f"c{i}"] = {"rotation": [0, 0, f"q.life_time*{160 if i % 2 else -160}"], "scale": f"math.clamp({nn}/0.2,0,1)*(1-math.clamp(({nn}-0.75)/0.25,0,1))+math.sin(math.clamp(v.sa/0.45,0,1)*180)"}
    return B

def anim_frota():
    mira, tiro = {"raiz": {"rotation": [0, "v.g-q.body_y_rotation", 0], "scale": "v.e"}}, {}
    for i, p in enumerate(F50):
        dx, dy, dz = eixos(p); s = f"(v.s-{r(ATRASO[i])})"
        mira[f"a{i}"] = {"position": [0, f"math.sin(q.life_time*{55 + i % 9 * 8}+{i * 67 % 360})*3", 0],
            "rotation": [f"-math.atan2({dy},math.sqrt({dx}*{dx}+{dz}*{dz}))+math.sin(q.life_time*{70 + i % 7 * 9}+{i * 40 % 360})*v.am", f"-math.atan2({dx},{dz})", f"math.sin(q.life_time*{45 + i % 11 * 6}+{i * 53 % 360})*(4+v.am)"],
            "scale": f"math.clamp((v.n-{r((i * 23 % 50) / 60)})/0.3,0,1)*(1-math.clamp((v.sa-{r((i * 17 % 50) / 90)})/0.35,0,1))*(1+({s}>=0&&{s}<0.15?0.22-{s}*1.4:0))"}
        D = f"math.sqrt({dx}*{dx}+{dy}*{dy}+{dz}*{dz})"
        tiro[f"t{i}"] = {"position": [0, 0, f"-{D}*math.clamp({s}/0.25,0,1)"], "scale": f"{s}>=0&&{s}<0.25?1:0"}
    return mira, tiro

COMUM = ["v.k=math.min(1,q.delta_time*14);", f"v.mx=v.mx+({P('mx')}-v.mx)*v.k;", f"v.my=v.my+({P('my')}-v.my)*v.k;", f"v.mz=v.mz+({P('mz')}-v.mz)*v.k;",
    f"v.ts=({P('disparo')}!=v.ud)?q.life_time:v.ts;", f"v.ud={P('disparo')};", "v.s=q.life_time-v.ts;",
    f"v.sa={P('saindo')}?v.sa+q.delta_time:0;", f"v.am=v.am+(({P('alvo')}?1.2:7)-v.am)*math.min(1,q.delta_time*5);"]
FIM = ["v.co=math.cos(v.g);", "v.si=math.sin(v.g);", "v.px=(v.mx*v.co+v.mz*v.si)*16/v.e;", "v.pz=(v.mz*v.co-v.mx*v.si)*16/v.e;", "v.py=v.my*16/v.e;"]
INI = ["v.mx=0;", "v.my=1;", "v.mz=20;", "v.ts=-100;", "v.ud=0;", "v.s=100;", "v.sa=0;", "v.am=7;", "v.g=0;", "v.e=1;", "v.gi=0;", "v.n=0;", "v.tn=0;", "v.ua=-1;", "v.d=0;", "v.vel=100;", "v.fx=0;", "v.co=1;", "v.si=0;", "v.px=0;", "v.py=16;", "v.pz=320;"]
PRE8 = COMUM + ["v.g=q.life_time*7;"] + FIM + [f"v.tn=({P('arma')}!=v.ua)?q.life_time:v.tn;", f"v.ua={P('arma')};", "v.n=q.life_time-v.tn;",
    f"v.d=math.min({P('ritmo')}/8,0.05);", f"v.vel={P('vel')};", f"v.fx={P('feixe')};", "v.gi=v.gi+q.delta_time*(70+1500*math.clamp(1-v.s/0.5,0,1));"]
PREF = COMUM + [f"v.e=0.74+{P('camada')}*0.062;", f"v.g={P('camada')}*137.5+q.life_time*(math.mod({P('camada')},2)<0.5?1.6:-1.6);"] + FIM + ["v.n=q.life_time;"]
def ent(ident, mats, tex, geos, anims, rc, ini=None, pre=None, animate=None, extra=None):
    d = {"identifier": ident, "materials": mats, "textures": tex, "geometry": geos, "animations": anims, "scripts": {}, "render_controllers": rc}
    if ini: d["scripts"]["initialize"] = ini
    if pre: d["scripts"]["pre_animation"] = pre
    d["scripts"]["animate"] = animate or list(anims); d.update(extra or {})
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": d}}
def controle(nome, g="Geometry.default", t="Texture.default", vis=None, arr=None):
    c = {"geometry": g, "materials": [{"*": "Material.default"}], "textures": [t]}
    if vis: c["part_visibility"] = [{"*": 1}] + vis
    if arr: c["arrays"] = arr
    return {f"controller.render.{NS}.{nome}": c}

def tudo():
    img(RP + f"/textures/entity/{NS}/armas.png", arte.atlas)
    for i in range(50): grava(RP + f"/models/entity/{NS}/arma_{i:02d}.geo.json", modelo_formacao(i), True)
    grava(RP + f"/models/entity/{NS}/frota.geo.json", modelo_frota(), True)
    mira, tiro = anim_frota()
    grava(RP + f"/animations/{NS}_armas.animation.json", {"format_version": "1.8.0", "animations": {
        f"animation.{NS}.formacao": {"loop": True, "bones": anim_formacao()}, f"animation.{NS}.frota": {"loop": True, "bones": mira}, f"animation.{NS}.frota_tiros": {"loop": True, "bones": tiro}}}, True)
    mat, tex = {"default": "entity_emissive_alpha"}, {"default": f"textures/entity/{NS}/armas"}
    grava(RP + f"/entity/{NS}_formacao.entity.json", ent(f"{NS}:formacao", mat, tex, {f"a{i:02d}": f"geometry.{NS}.arma_{i:02d}" for i in range(50)},
        {"formacao": f"animation.{NS}.formacao"}, [f"controller.render.{NS}.formacao"], INI, PRE8))
    grava(RP + f"/entity/{NS}_frota.entity.json", ent(f"{NS}:frota", mat, tex, {"default": f"geometry.{NS}.frota"},
        {"mira": f"animation.{NS}.frota", "tiros": f"animation.{NS}.frota_tiros"}, [f"controller.render.{NS}.frota"], INI, PREF, ["mira", {"tiros": "v.s<1.6"}]))
    rc = controle("formacao", f"Array.armas[{P('arma')}]", arr={"geometries": {"Array.armas": [f"Geometry.a{i:02d}" for i in range(50)]}})
    rc.update(controle("frota", vis=[{"t*": "v.s<1.6"}])); return rc
if __name__ == "__main__": tudo()
