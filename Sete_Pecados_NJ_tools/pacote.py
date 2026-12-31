"""Gera tudo que não é script no 7 Pecados NJ. Rode: python3 pacote.py   (os ícones saem depois, com node icones.js)
Pecado novo? Crie modelos_<nome>.py, some uma entrada em CABECA / EFEITOS / ITENS e rode de novo."""
import copy
from malha import *
import modelos_king, modelos_merlin, modelos_poder, modelos_cabecas, modelos_armas, modelos_trajes
N, V = NS + ":", [3, 0, 0]
FP = "(1-variable.is_first_person)"

# ---------------------------------------------------------------- animações
ANIM = {}
def anim(nome, ossos, dur=None, loop=True): ANIM[f"animation.nj7p.{nome}"] = {"loop": loop, **({"animation_length": dur} if dur else {}), "bones": ossos}
def salva_anims(): grava(f"{RP}/animations/nj7p.animation.json", {"format_version": "1.8.0", "animations": ANIM})
S = lambda f, a, d=0: f"math.sin(q.life_time*{f}+{d})*{a}"
anim("some", {"root": {"scale": 0}}); anim("nada", {"root": {"position": [0, 0, 0]}}, .1, False)
anim("lanca_mao3", {"pose": {"rotation": [58, 0, 0]}}); anim("lanca_mao1", {"pose": {"rotation": [67.44, 32.89, -118.15], "scale": .62}})
anim("orbe_mao3", {"pose": {"rotation": [20, -90, 0], "position": [0, -3.6, -2], "scale": .6}}); anim("orbe_mao1", {"pose": {"rotation": [33.61, 9.15, -116.55], "position": [2, -4.5, -1], "scale": .42}})
aldan_vivo = {"orb": {"rotation": [0, "q.life_time*24", 0], "scale": f"1+{S(120, .03)}"}, "casca": {"rotation": [S(30, 8), "-q.life_time*36", 0]}, "arco0": {"rotation": [0, "q.life_time*80", 0]}, "arco1": {"rotation": [0, "-q.life_time*110", 0]}, "arco2": {"rotation": [0, "q.life_time*150", 0]}, "estrela": {"rotation": [0, "q.life_time*40", 0], "scale": f"1+{S(160, .08)}"}}
anim("aldan_mao", aldan_vivo)
e = copy.deepcopy(aldan_vivo); e["root"] = {"position": [S(50, .5), S(85, 1.4), S(64, .5, 40)], "scale": "math.clamp(q.life_time*3,0.001,1)*(1+variable.f*0.16)"}
for k, v in (("arco0", "variable.g"), ("arco1", "-variable.g*1.4"), ("arco2", "variable.g*1.9")): e[k] = {"rotation": [0, v, 0], "scale": "1+variable.f*0.35"}
anim("aldan", e)
# cachecol e chapéu
pontas = {}
for k, c in ((0, 4), (1, 3)):
    for j in range(c): pontas[f"ponta{k}{j}"] = {"rotation": [f"{5 if j == 0 else 1}+{S(110, 2 + j, -40 * j + 70 * k)}+math.min(q.modified_move_speed,1.2)*{26 if j == 0 else 9}+(q.is_on_ground?0:{12 if j == 0 else 7})", 0, S(75, 2 + j, 60 * k - 35 * j)]}
anim("cachecol", pontas)
anim("chapeu", {"pingente": {"rotation": [f"{S(130, 9)}-math.min(q.modified_move_speed,1.2)*30", 0, S(95, 10, 30)]}, "chapeu": {"rotation": [f"{S(60, .8)}", 0, f"{S(45, .7)}"]}})
anim("infinity", {"halo": {"rotation": [0, 0, "q.life_time*28"], "scale": f"math.clamp(q.life_time*2.5,0.001,1)*(1+{S(90, .025)})"}, "infinito": {"scale": f"1+{S(150, .07)}", "rotation": [0, S(60, 14), 0]}, **{f"manto{k}": {"rotation": [f"{4 if k == 0 else 1}+{S(85, 2.2 + k, -50 * k)}+math.min(q.modified_move_speed,1.2)*{24 if k == 0 else 8}+(q.is_on_ground?0:{16 if k == 0 else 8})", S(50, 2, 40 * k), 0]} for k in range(3)}})
# asas: quatro voos diferentes, ponta atrasada em relação à raiz (é o que dá peso)
def asas(nome, tras, amp, f, z, amp2, atraso=60):
    o = {}
    for l, s in (("e", 1), ("d", -1)):
        for p in (0, 1):
            d = -35 * p; o[f"asa{p}_{l}"] = {"rotation": [S(f, amp * .12, d - 90), f"{-s * tras}+{-s}*({S(f, amp * (1 - .2 * p), d)})", f"{s * z * (1 if p == 0 else -.6)}+{s}*({S(f, amp2, d + 90)})"]}; o[f"asa{p}_{l}p"] = {"rotation": [0, f"{-s}*({S(f, amp * .5, d - atraso)}+{tras * .15:.2f})", 0]}
    anim(nome, o)
asas("asas_chao", 34, 7, 85, -8, 2); asas("asas_paira", -4, 30, 640, 3, 5); asas("asas_plana", 22, 11, 420, 5, 3); asas("asas_mergulho", 52, 3, 900, -14, 1.5)
anim("asas_abrem", {f"asa{p}_{l}": {"scale": [f"math.clamp((q.life_time-{.08 * p})*2.2,0.001,1)"] * 3} for p in (0, 1) for l in "ed"})
grava(f"{RP}/animation_controllers/nj7p.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {"controller.animation.nj7p.asas": {"initial_state": "chao", "states": {
    "chao": {"animations": ["w_chao"], "transitions": [{"mergulho": "!q.is_on_ground && q.vertical_speed<-9"}, {"plana": "!q.is_on_ground && math.min(q.modified_move_speed,1)>0.55"}, {"paira": "!q.is_on_ground"}], "blend_transition": .35},
    "paira": {"animations": ["w_paira"], "transitions": [{"chao": "q.is_on_ground"}, {"mergulho": "q.vertical_speed<-9"}, {"plana": "math.min(q.modified_move_speed,1)>0.55"}], "blend_transition": .35},
    "plana": {"animations": ["w_plana"], "transitions": [{"chao": "q.is_on_ground"}, {"mergulho": "q.vertical_speed<-9"}, {"paira": "math.min(q.modified_move_speed,1)<0.35"}], "blend_transition": .35},
    "mergulho": {"animations": ["w_mergulho"], "transitions": [{"chao": "q.is_on_ground"}, {"paira": "q.vertical_speed>-6"}], "blend_transition": .3}}}}})

# gestos do corpo do jogador (somem em 1ª pessoa para não atrapalhar a mira)
def f1(v): return v if v == 0 else f"({v})*{FP}"
def cintura(b):
    """o osso do tronco gira pelo pescoço: desloca o corpo para a dobra acontecer na cintura e o quadril não descolar das pernas"""
    r = b.get("rotation")
    if not r or "position" in b: return b
    def p(v):
        if isinstance(v[0], str): return [0, f"-12+12*math.cos({v[0]})", f"-12*math.sin({v[0]})"]
        return [0, round(-12 + 12 * cos(math.radians(v[0])), 2), round(-12 * sen(math.radians(v[0])), 2)]
    return {**b, "position": {k: p(v) for k, v in r.items()} if isinstance(r, dict) else p(r)}
def gesto(nome, dur, ossos, loop=False):
    o = {}; ossos = {b: cintura(c) if b == "body" else c for b, c in ossos.items()}
    for b, c in ossos.items(): o[b] = {k: ({f"{t:.2f}": [f1(x) for x in v] for t, v in q.items()} if isinstance(q, dict) else [f1(x) for x in q]) for k, q in c.items()}
    anim("p." + nome, o, dur, loop)
Z = [0, 0, 0]
gesto("conjura", .7, {"rightArm": {"rotation": {0: Z, .12: [-128, 18, 0], .24: [-84, -12, 0], .5: [-88, -8, 0], .7: Z}}, "leftArm": {"rotation": {0: Z, .15: [24, 0, -22], .5: [18, 0, -16], .7: Z}}, "body": {"rotation": {0: Z, .14: [0, 16, 0], .26: [4, -14, 0], .7: Z}}})
gesto("ergue", 1.0, {"rightArm": {"rotation": {0: Z, .25: [-150, 0, -26], .75: [-156, 0, -22], 1.0: Z}}, "leftArm": {"rotation": {0: Z, .25: [-150, 0, 26], .75: [-156, 0, 22], 1.0: Z}}, "head": {"rotation": {0: Z, .3: [-14, 0, 0], .75: [-14, 0, 0], 1.0: Z}}, "root": {"position": {0: Z, .3: [0, 1.6, 0], .75: [0, 2, 0], 1.0: Z}}})
gesto("canaliza", 2.0, {"rightArm": {"rotation": ["-30+math.sin(q.life_time*160)*5", 0, "62+math.sin(q.life_time*120)*4"]}, "leftArm": {"rotation": ["-30+math.sin(q.life_time*160+60)*5", 0, "-62-math.sin(q.life_time*120)*4"]}, "root": {"position": [0, "2.4+math.sin(q.life_time*110)*0.9", 0]}, "rightLeg": {"rotation": ["6+math.sin(q.life_time*110)*4", 0, 3]}, "leftLeg": {"rotation": ["14-math.sin(q.life_time*110)*4", 0, -3]}, "head": {"rotation": [-6, 0, 0]}}, True)
gesto("esquiva_d", .5, {"root": {"rotation": {0: Z, .1: [0, 0, 30], .3: [0, 0, 20], .5: Z}, "position": {0: Z, .1: [0, -1.4, 0], .5: Z}}, "body": {"rotation": {0: Z, .1: [10, 28, 0], .5: Z}}, "rightArm": {"rotation": {0: Z, .1: [-30, 0, 46], .5: Z}}, "leftArm": {"rotation": {0: Z, .1: [-20, 0, -60], .5: Z}}, "leftLeg": {"rotation": {0: Z, .1: [-28, 0, -10], .5: Z}}})
gesto("esquiva_e", .5, {"root": {"rotation": {0: Z, .1: [0, 0, -30], .3: [0, 0, -20], .5: Z}, "position": {0: Z, .1: [0, -1.4, 0], .5: Z}}, "body": {"rotation": {0: Z, .1: [10, -28, 0], .5: Z}}, "leftArm": {"rotation": {0: Z, .1: [-30, 0, -46], .5: Z}}, "rightArm": {"rotation": {0: Z, .1: [-20, 0, 60], .5: Z}}, "rightLeg": {"rotation": {0: Z, .1: [-28, 0, 10], .5: Z}}})
gesto("danca", .55, {"root": {"rotation": {0: Z, .28: [18, 180, 0], .54: [0, 360, 0], .55: Z}}, "rightArm": {"rotation": {0: Z, .15: [-40, 0, 84], .4: [-50, 0, 78], .55: Z}}, "leftArm": {"rotation": {0: Z, .15: [-40, 0, -84], .4: [-50, 0, -78], .55: Z}}, "leftLeg": {"rotation": {0: Z, .2: [-32, 0, 0], .55: Z}}})
gesto("desperta", 1.6, {"root": {"position": {0: Z, .5: [0, -2, 0], .9: [0, 5, 0], 1.3: [0, 4, 0], 1.6: Z}}, "body": {"rotation": {0: Z, .45: [30, 0, 0], .85: [-16, 0, 0], 1.3: [-12, 0, 0], 1.6: Z}}, "head": {"rotation": {0: Z, .45: [24, 0, 0], .85: [-22, 0, 0], 1.3: [-18, 0, 0], 1.6: Z}}, "rightArm": {"rotation": {0: Z, .45: [-58, 0, -34], .85: [-10, 0, 88], 1.3: [-6, 0, 80], 1.6: Z}}, "leftArm": {"rotation": {0: Z, .45: [-58, 0, 34], .85: [-10, 0, -88], 1.3: [-6, 0, -80], 1.6: Z}}, "rightLeg": {"rotation": {0: Z, .85: [16, 0, 4], 1.6: Z}}, "leftLeg": {"rotation": {0: Z, .85: [-10, 0, -4], 1.6: Z}}})
# voo: um laço só, que mistura pairar e avançar pela velocidade real do corpo
vm = "math.clamp(q.modified_move_speed*1.2-0.25,0,1)"
gesto("voo", 4.0, {"root": {"rotation": [f"{vm}*52", 0, 0], "position": [0, f"{vm}*5+math.sin(q.life_time*110)*0.6", f"{vm}*9"]}, "head": {"rotation": [f"-{vm}*40", 0, 0]}, "rightArm": {"rotation": [f"-6+{vm}*34+math.sin(q.life_time*110)*4", 0, f"14-{vm}*4+math.sin(q.life_time*90)*3"]}, "leftArm": {"rotation": [f"-6+{vm}*34-math.sin(q.life_time*110)*4", 0, f"-14+{vm}*4-math.sin(q.life_time*90)*3"]}, "rightLeg": {"rotation": [f"8+{vm}*6+math.sin(q.life_time*140)*5", 0, 2]}, "leftLeg": {"rotation": [f"18-{vm}*6-math.sin(q.life_time*140)*5", 0, -2]}}, True)

# ---------------------------------------------------------------- entidades de efeito
VIDA = "math.clamp(q.life_time*{0},0.001,1)*math.clamp((q.property('nj7p:vida')-q.life_time)*{1},0.001,1)"
CORES = list(modelos_merlin.CORES)
def pop(a=5, b=4): return VIDA.format(a, b)
P_ = "q.property('nj7p:inclina')"
EFEITOS = {   # nome: (geometria, texturas, ossos da animação)
    "circulo": ("circulo", [f"circulo{i}" for i in range(10)], {"root": {"scale": pop(4, 4)}, "pose": {"rotation": [P_, 0, 0]}, "fora": {"rotation": [0, "q.life_time*46", 0]}, "dentro": {"rotation": [0, "-q.life_time*70", 0], "scale": f"1+{S(200, .03)}"}}),
    "selo": ("selo", [f"circulo{i}" for i in range(10)], {"root": {"scale": pop(6, 4), "rotation": [0, "q.life_time*40", 0], "position": [0, S(120, 1), 0]}, "fora": {"rotation": [0, "q.life_time*90", 0]}, "dentro": {"rotation": [0, "-q.life_time*60", 0]}}),
    "cubo": ("cubo", ["magia_" + c for c in CORES], {"root": {"scale": pop(4, 5)}, "casca": {"scale": f"0.985+{S(140, .012)}"}, "quinas": {"scale": f"1+{S(140, .012, 90)}"}}),
    "caixao": ("caixao", ["magia_" + c for c in CORES], {"root": {"scale": pop(6, 5)}, "gelo": {"scale": [1, "math.clamp(q.life_time*2.4,0.001,1)", 1]}, "aro0": {"rotation": [S(40, 6), "q.life_time*50", 0]}, "aro1": {"rotation": [0, "-q.life_time*32", S(36, 8)]}, "aro2": {"rotation": [S(44, 7, 50), "q.life_time*66", 0]}}),
    "esfera": ("esfera", ["magia_" + c for c in CORES], {"root": {"scale": pop(7, 8)}, "orb": {"rotation": [0, "q.life_time*160", 0], "scale": f"1+{S(700, .06)}"}, "casca": {"rotation": ["q.life_time*90", "-q.life_time*210", 0]}, **{f"arco{i}": {"rotation": [0, f"q.life_time*{420 + i * 90}", 0]} for i in range(3)}}),
    "agulha": ("agulha", ["magia_" + c for c in CORES], {"root": {"scale": pop(9, 9)}, "pose": {"rotation": [P_, 0, 0]}, "corpo": {"rotation": [0, 0, "q.life_time*1100"]}}),
    "raio": ("raio", ["magia_" + c for c in CORES], {"pose": {"rotation": [P_, 0, 0]}, "feixe": {"scale": [f"{pop(8, 5)}*(1+{S(1500, .07)})", f"{pop(8, 5)}*(1+{S(1500, .07, 90)})", "q.property('nj7p:comp')*math.clamp(q.life_time*7,0.001,1)"]}, "fluxo": {"rotation": [0, 0, "q.life_time*520"]}, "espiral": {"rotation": [0, 0, "-q.life_time*760"]}, "boca": {"scale": f"{pop(6, 5)}*(1+{S(900, .06)})", "rotation": [0, 0, "q.life_time*200"]}}),
    "gelo": ("gelo", ["magia_" + c for c in CORES], {"root": {"scale": f"math.clamp((q.property('nj7p:vida')-q.life_time)*4,0.001,1)"}, **{f"anel{k}": {"scale": ["math.clamp((q.life_time-%.2f)*6,0.001,1)" % (.1 * k), "temp.t=math.clamp((q.life_time-%.2f)*4,0.001,1); return temp.t*(1+math.sin(temp.t*180)*0.25);" % (.1 * k), "math.clamp((q.life_time-%.2f)*6,0.001,1)" % (.1 * k)]} for k in range(4)}}),
    "tornado": ("tornado", ["magia_" + c for c in CORES], {"root": {"scale": pop(2.5, 2)}, **{f"volta{i}": {"rotation": [S(150, 4, i * 50), f"-q.life_time*{620 - i * 38}", S(130, 4, i * 60)], "position": [S(100, i * .7, i * 34), 0, S(100, i * .7, i * 34 + 90)]} for i in range(8)}}),
    "dragao": ("dragao", ["magia_" + c for c in CORES], {"root": {"scale": pop(6, 6)}, "pose": {"rotation": [P_, 0, S(260, 8)]}, "queixo": {"rotation": [S(420, 10), 0, 0]}, "cabeca": {"rotation": [S(380, 5), S(300, 7), 0]}, **{f"seg{i}": {"rotation": [S(380, 9, -45 * i), S(300, 11, -48 * i), 0]} for i in range(9)}}),
}
g_ = np.random.default_rng(14); T_ = ["magia_" + c for c in CORES]
sobe = lambda k, h, v=5: f"-{h}*math.pow(1-math.clamp((q.life_time-{k})*{v},0,1),2)"
cai = lambda i, r, vy: {"position": [f"{16 * r * cos(i * 2.4):.1f}*math.min(q.life_time,{vy / 9:.2f})", f"math.max(0,q.life_time*{16 * vy:.0f}-math.pow(q.life_time,2)*144)", f"{16 * r * sen(i * 2.4):.1f}*math.min(q.life_time,{vy / 9:.2f})"], "rotation": [f"math.min(q.life_time,{vy / 9:.2f})*{int(g_.integers(200, 620))}", f"math.min(q.life_time,{vy / 9:.2f})*{int(g_.integers(-420, 420))}", 0]}
abre = "(1-math.pow(1-math.clamp(q.life_time*{0},0,1),3))"; fecha = "math.clamp((q.property('nj7p:vida')-q.life_time)*{0},0.001,1)"; ROLA = "(q.property('nj7p:comp')-1)*90"
EFEITOS.update({
    "destrocos": ("destrocos", T_, {"root": {"scale": fecha.format(3)}, **{f"d{i}": cai(i, 1.2 + 3 * g_.random(), 4.5 + 5 * g_.random()) for i in range(22)}}),
"trapos": ("trapos", T_, {"root": {"scale": fecha.format(2)}, **{f"d{i}": cai(i, 1 + 2.4 * g_.random(), 3 + 3 * g_.random()) for i in range(18)}}),
    "membros": ("membros", T_, {"root": {"scale": fecha.format(6)}, **{f"d{i}": {"position": [f"{24 * cos(i * .7):.1f}*math.sin(math.clamp(q.life_time*86,0,180))", f"{10 + 8 * (i % 3)}*math.sin(math.clamp(q.life_time*172,0,360))", f"{24 * sen(i * .7):.1f}*math.sin(math.clamp(q.life_time*86,0,180))"], "rotation": [f"math.sin(math.clamp(q.life_time*86,0,180))*{300 + i * 40}", f"math.sin(math.clamp(q.life_time*86,0,180))*{200 + i * 30}", 0]} for i in range(9)}}),
    "rocha": ("rocha", T_, {"root": {"scale": pop(5, 8)}, "pose": {"rotation": ["q.life_time*150", "q.life_time*70", 0]}}),
    "espinhos": ("espinhos", T_, {"root": {"scale": fecha.format(4)}, **{f"anel{k}": {"position": [0, sobe(.05 * k, 60, 7), 0], "scale": [1, "math.clamp((q.life_time-%.2f)*7,0.001,1)" % (.05 * k), 1]} for k in range(4)}}),
    "punho": ("punho", T_, {"root": {"scale": fecha.format(5)}, "pose": {"position": [0, sobe(0, 46, 4), 0]}}), "muro": ("muro", T_, {"root": {"scale": fecha.format(6)}, "pose": {"position": [0, sobe(0, 54, 3), 0], "rotation": [S(900, .6), 0, 0]}}),
    "impacto": ("impacto", T_, {"root": {"scale": [abre.format(3.2), f"{abre.format(3.2)}*{fecha.format(3)}", abre.format(3.2)]}, "domo": {"scale": fecha.format(4), "rotation": [0, "q.life_time*60", 0]}, "saia": {"rotation": [0, "-q.life_time*190", 0], "scale": [1, f"0.3+1.2*{abre.format(4)}", 1]}, "lancas": {"scale": f"0.4+0.8*{abre.format(4)}", "rotation": [0, "q.life_time*30", 0]}, "aro": {"scale": [f"0.5+0.7*{abre.format(2.4)}", 1, f"0.5+0.7*{abre.format(2.4)}"]}}),
    "rachadura": ("rachadura", [f"rachadura{i}" for i in range(7)], {"root": {"scale": [f"{abre.format(5)}*{fecha.format(1.6)}", 1, f"{abre.format(5)}*{fecha.format(1.6)}"]}}),
    "pilar": ("pilar", T_, {"root": {"scale": [pop(7, 4), "math.clamp(q.life_time*6,0.001,1)", pop(7, 4)]}, "fora": {"rotation": [0, "q.life_time*260", 0], "scale": [f"1+{S(900, .06)}", 1, f"1+{S(900, .06, 90)}"]}, "fitas": {"rotation": [0, "-q.life_time*420", 0]}, "pe": {"rotation": [0, "-q.life_time*300", 0], "scale": f"1+{S(700, .1)}"}}),
    "corte": ("corte", T_, {"root": {"scale": pop(10, 9)}, "pose": {"rotation": [P_, 0, 0]}, "lua": {"rotation": [0, 0, ROLA]}, "eco": {"rotation": [0, 0, ROLA], "scale": [1, 1, f"1+{S(1300, .16)}"]}}),
    "garras": ("garras", T_, {"root": {"scale": fecha.format(8)}, "pose": {"rotation": [P_, "60-110*math.clamp(q.life_time*7,0,1)", 0]}, "lua": {"rotation": [0, 0, ROLA], "scale": ["math.clamp(0.3+q.life_time*7,0,1)", 1, "math.clamp(0.4+q.life_time*7,0,1.15)"]}}),
    "flecha": ("flecha", T_, {"root": {"scale": pop(9, 9)}, "pose": {"rotation": [P_, 0, 0]}, "fitas": {"rotation": [0, 0, "q.life_time*700"]}}),
    "sol": ("sol", T_, {"root": {"scale": pop(1.2, 7)}, "nuc": {"scale": f"1+{S(500, .03)}"}, "pele": {"rotation": ["q.life_time*22", "q.life_time*50", 0]}, "casca": {"rotation": ["-q.life_time*30", "-q.life_time*80", 0], "scale": f"1+{S(320, .04)}"}, "arcos": {"rotation": [S(30, 20), "q.life_time*34", 0], "scale": f"1+{S(260, .07)}"}, "raios": {"rotation": ["q.life_time*24", "-q.life_time*28", 0], "scale": f"1+{S(420, .13)}"}}),
    "chamas": ("chamas", T_, {"root": {"scale": pop(5, 4)}, **{f"f{i}": {"scale": [f"1+{S(610 + i * 37, .12, i * 50)}", f"1+{S(720 + i * 41, .26, i * 70)}", 1], "rotation": [S(430, 7, i * 60), f"q.life_time*{40 if i % 2 else -40}", S(390, 7, i * 80)]} for i in range(9)}}),
    "clone": ("clone", T_, {"root": {"scale": pop(4, 4)}, "corpo": {"rotation": [f"8+{S(200, 3)}", S(450, 14), 0]}, "bd": {"rotation": [f"-30+{S(450, 62)}", S(450, 26, 40), 0]}, "be": {"rotation": [S(450, 24, 90), 0, 0]}, "pd": {"rotation": [S(450, 26), 0, 0]}, "pe_": {"rotation": [S(450, -26), 0, 0]}}),
    "cupula": ("cupula", T_, {"root": {"scale": pop(2.2, 3)}, "casca": {"rotation": [0, "q.life_time*9", 0]}, "costelas": {"rotation": [0, "-q.life_time*14", 0]}, "anel": {"position": [0, S(70, 8), 0], "rotation": [0, "q.life_time*60", 0]}}),
})
def propriedades(): return {"nj7p:cor": {"type": "int", "range": [0, 15], "default": 0, "client_sync": True}, "nj7p:inclina": {"type": "float", "range": [-180.0, 180.0], "default": 0.0, "client_sync": True}, "nj7p:escala": {"type": "float", "range": [.05, 16.0], "default": 1.0, "client_sync": True}, "nj7p:vida": {"type": "float", "range": [0.0, 100000.0], "default": 3.0, "client_sync": True}, "nj7p:comp": {"type": "float", "range": [0.0, 64.0], "default": 1.0, "client_sync": True}}
def entidade_bp(nome, props, extra=None): grava(f"{BP}/entities/nj7p_{nome}.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": N + nome, "is_spawnable": False, "is_summonable": True, "properties": props}, "components": {"minecraft:type_family": {"family": ["nj7p_visual", "inanimate"]}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:collision_box": {"width": .05, "height": .05}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:knockback_resistance": {"value": 1}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:fire_immune": {}, "minecraft:persistent": {}, **(extra or {})}, "events": {}}})
def cliente(ident, arq, desc): grava(f"{RP}/entity/{arq}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": ident, **desc}}})
RC = {"controller.render.nj7p.simples": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}
for n, (g, tx, os_) in EFEITOS.items():
    anim("fx." + n, os_); entidade_bp(n, propriedades()); q = len(tx)
    RC[f"controller.render.nj7p.cor{q}"] = {"arrays": {"textures": {"Array.cores": [f"Texture.t{i}" for i in range(q)]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.cores[q.property('nj7p:cor')]"]}
    cliente(N + n, "nj7p_" + n, {"materials": {"default": "entity_emissive_alpha"}, "textures": {"default": f"textures/nj7p/{tx[0]}", **{f"t{i}": f"textures/nj7p/{t}" for i, t in enumerate(tx)}}, "geometry": {"default": f"geometry.nj7p.{g}"}, "animations": {"a": f"animation.nj7p.fx.{n}"}, "scripts": {"animate": ["a"], "scale": "q.property('nj7p:escala')"}, "render_controllers": [f"controller.render.nj7p.cor{q}"]})
entidade_bp("aldan", {"nj7p:fervor": {"type": "bool", "default": False, "client_sync": True}, "nj7p:some": {"type": "bool", "default": False, "client_sync": True}})
cliente(N + "aldan", "nj7p_aldan", {"materials": {"default": "entity_emissive_alpha"}, "textures": {"default": "textures/nj7p/aldan"}, "geometry": {"default": "geometry.nj7p.aldan"}, "animations": {"a": "animation.nj7p.aldan"}, "scripts": {"initialize": ["variable.f=0;variable.g=0;"], "pre_animation": ["variable.f=variable.f+((q.property('nj7p:fervor')?1:0)-variable.f)*math.min(1,q.delta_time*7);variable.g=variable.g+(80+variable.f*760)*q.delta_time;"], "animate": ["a"], "scale": "q.property('nj7p:some')?0.001:0.95"}, "render_controllers": ["controller.render.nj7p.simples"]})
# assento do travesseiro voador
grava(f"{RP}/render_controllers/nj7p.render_controllers.json", {"format_version": "1.8.0", "render_controllers": RC})

# ---------------------------------------------------------------- Chastiefol: as formas antigas vestem os modelos novos
def reveste(arq, tex=("king", "king_evo"), mat="entity_emissive_alpha"):
    p = f"{RP}/entity/{arq}.entity.json"; d = json.load(open(p)); q = d["minecraft:client_entity"]["description"]; q["materials"] = {"default": mat}; q["textures"] = {"default": "textures/nj7p/" + tex[0], **({"evolved": "textures/nj7p/" + tex[1]} if "evolved" in q["textures"] else {})}; grava(p, d); return p, d, q
for a in ("spear_guardian", "spear_dagger", "fossil_spear", "luminosity_orb", "pillow", "flor_tempo"): reveste(a)
p = f"{RP}/entity/trono_assento.entity.json"; d = json.load(open(p)); d["minecraft:client_entity"]["description"].update(textures={"default": "textures/nj7p/king"}, materials={"default": "entity_emissive_alpha"}); grava(p, d)
def soma(arq, nome, alvo): p = f"{RP}/entity/{arq}.entity.json"; d = json.load(open(p)); q = d["minecraft:client_entity"]["description"]; q["animations"][nome] = alvo; q["scripts"]["animate"] = [x for x in q["scripts"]["animate"] if x != nome] + [nome]; grava(p, d)
anim("lanca_fitas", {**{f"fita{k}{j}": {"rotation": [S(170, 7 + 3 * j, -50 * j + 80 * k), S(130, 9 + 3 * j, -55 * j), 0]} for k in (0, 1) for j in range(4)}, "pomo": {"scale": f"1+{S(200, .04)}"}}); soma("spear_guardian", "fitas", "animation.nj7p.lanca_fitas")
anim("fossil_nucleo", {"nucleo": {"rotation": [0, 0, "q.life_time*160"], "scale": f"1+{S(220, .1)}"}}); soma("fossil_spear", "nucleo", "animation.nj7p.fossil_nucleo")
anim("orbe_aro", {"ring2": {"rotation": [S(50, 20), "-q.life_time*110", "q.life_time*70"]}}); soma("luminosity_orb", "aro2", "animation.nj7p.orbe_aro")
flor = {"root": {"scale": ["temp.t=math.min(1,q.life_time*0.9)-1; return 1+2.70158*math.pow(temp.t,3)+1.70158*math.pow(temp.t,2);"] * 3}, "haste": {"rotation": [S(40, 1), 0, S(33, 1)]}, "cabeca": {"rotation": [f"6+{S(40, 3)}", S(30, 5), 0], "scale": f"1+{S(90, .02)}"}, "ponteiro_min": {"rotation": [0, 0, "q.life_time*90"]}, "ponteiro_hora": {"rotation": [0, 0, "q.life_time*18"]}, "folha_dir": {"rotation": [0, 0, S(60, 5)]}, "folha_esq": {"rotation": [0, 0, S(60, 5, 90)]}}
for c in (0, 1):
    for i in range(14): flor[f"petala_{c}_{i}"] = {"rotation": [S(80, 3, i * 26 + c * 90), 0, 0], "scale": f"math.clamp((q.life_time-{.35 + i * .045 + c * .12:.2f})*3,0.001,1)"}
grava(f"{RP}/animations/flor_tempo.animation.json", {"format_version": "1.8.0", "animations": {"animation.njking.flor_tempo.idle": {"loop": True, "bones": flor}}})
# travesseiro: ganha assento e voo guiado (a forma dela em repouso continua igual)
p = f"{BP}/entities/pillow.json"; d = json.load(open(p)); q = d["minecraft:entity"]; q["component_groups"]["nj7p:montado"] = {"minecraft:input_air_controlled": {"strafe_speed_modifier": .8, "backwards_movement_modifier": .6}, "minecraft:flying_speed": {"value": .3}, "minecraft:movement": {"value": .3}}
q["components"]["minecraft:rideable"] = {"seat_count": 1, "family_types": ["player"], "interact_text": "Voar no travesseiro", "seats": [{"position": [0, .62, 0], "min_rider_count": 0, "max_rider_count": 1}]}; q["components"].update({"minecraft:can_fly": {}, "minecraft:movement": {"value": .3}, "minecraft:movement.fly": {}, "minecraft:navigation.fly": {"can_path_over_water": True, "can_path_from_air": True}, "minecraft:jump.static": {}})
q["events"]["njking:ride_on"] = {"add": {"component_groups": ["nj7p:montado"]}}; q["events"]["njking:ride_off"] = {"remove": {"component_groups": ["nj7p:montado"]}}; grava(p, d)
anim("travesseiro_deita", {"cushion": {"rotation": ["q.has_rider?90:0", 0, 0]}}); soma("pillow", "deita", "animation.nj7p.travesseiro_deita")

# o jogo recusa propriedade "float" com número inteiro no padrão (o raio do girassol caía nisso)
for p in __import__("glob").glob(f"{BP}/entities/*.json"):
    d = json.load(open(p)); m = 0
    for v in d["minecraft:entity"]["description"].get("properties", {}).values():
        if v["type"] == "float": v["default"] = float(v["default"]) if not isinstance(v["default"], str) else v["default"]; v["range"] = [float(x) for x in v["range"]]; m = 1
    if m: grava(p, d)

# lança na mão: a mesma malha, girada para apontar para cima e presa na cadeia de ossos do braço
def na_mao(arq, ident, k):
    g = json.load(open(f"{RP}/models/entity/{arq}.geo.json")); q = g["minecraft:geometry"][0]; q["description"]["identifier"] = "geometry." + ident; t = lambda v: [round(v[0] * k - 6, 3), round(-v[2] * k + 13, 3), round((v[1] - 8) * k, 3)]
    base = [dict(name="root", pivot=[0, 0, 0]), dict(name="waist", pivot=[0, 12, 0], parent="root"), dict(name="body", pivot=[0, 24, 0], parent="waist"), dict(name="rightArm", pivot=[-5, 22, 0], parent="body"), dict(name="rightItem", pivot=[-6, 15, 1], parent="rightArm"), dict(name="pose", pivot=[-6, 13, 0], parent="rightItem")]
    for b in q["bones"]:
        b["pivot"] = t(b["pivot"]); b.setdefault("parent", "pose"); b.pop("locators", None); m = b.get("poly_mesh")
        if m: m["positions"] = [t(v) for v in m["positions"]]; m["normals"] = [[v[0], -v[2] + 0, v[1]] for v in m["normals"]]
    q["bones"] = base + q["bones"]; grava(f"{RP}/models/entity/{ident.replace('.', '_')}.geo.json", g, True)

# ---------------------------------------------------------------- itens, receitas e acopláveis
def item(ident, icone, nome, raro="epic", **c): grava(f"{BP}/items/{ident.replace(':', '_')}.json", {"format_version": "1.21.120", "minecraft:item": {"description": {"identifier": ident, "menu_category": {"category": "equipment"} if raro == "epic" else {"category": "none"}}, "components": {"minecraft:icon": icone, "minecraft:display_name": {"value": nome}, "minecraft:max_stack_size": 1, "minecraft:rarity": raro, "minecraft:can_destroy_in_creative": False, **c}}})
vest = lambda pr: {"minecraft:wearable": {"slot": "slot.armor.head", "protection": pr}}
USO = lambda t: {"minecraft:allow_off_hand": False, "minecraft:interact_button": t, "minecraft:use_modifiers": {"use_duration": 0.05, "movement_modifier": 1.0}}
item(N + "cachecol", "nj7p_cachecol", "§aCachecol do King", **vest(3)); item(N + "cachecol_asas", "nj7p_cachecol_asas", "§aCachecol do King §7(Asas Nascentes)", "rare", **vest(4)); item(N + "cachecol_rei", "nj7p_cachecol_rei", "§6Cachecol do King §e(Rei das Fadas)", "rare", **vest(6))
item(N + "chapeu", "nj7p_chapeu", "§5Chapéu da Merlin", **vest(3)); item(N + "chapeu_infinity", "nj7p_chapeu_infinity", "§dChapéu da Merlin §5(Infinity)", "rare", **vest(6)); item(N + "aldan", "nj7p_aldan", "§dMorning Star Aldan", "rare", **{"minecraft:interact_button": "Conjurar"})
def receita(nome, padrao, chave, abre): grava(f"{BP}/recipes/nj7p_{nome}.json", {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": N + nome}, "tags": ["crafting_table"], "pattern": padrao, "key": {k: {"item": "minecraft:" + v} for k, v in chave.items()}, "unlock": [{"item": "minecraft:" + abre}], "result": {"item": N + nome, "count": 1}}})
receita("cachecol", ["WWW", "WEW", "W W"], {"W": "green_wool", "E": "emerald"}, "green_wool"); receita("chapeu", [" W ", " A ", "WWW"], {"W": "purple_wool", "A": "amethyst_shard"}, "purple_wool")
def acoplavel(ident, geo, tex, anims, animate, cabeca=True, arq=None): grava(f"{RP}/attachables/{arq or ident.replace(':', '_')}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": ident, "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": "textures/nj7p/" + tex, "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": "geometry." + geo}, "animations": anims, "scripts": {"animate": animate, **({"parent_setup": "v.helmet_layer_visible=0.0;"} if cabeca else {})}, "render_controllers": ["controller.render.nj7p.simples"]}}})
A = "animation.nj7p."; some = {"some": A + "some"}; fim = [{"some": "c.is_first_person"}]
acoplavel(N + "cachecol", "nj7p.cachecol", "cachecol", {"a": A + "cachecol", **some}, ["a"] + fim)
wa = {"a": A + "cachecol", "w": "controller.animation.nj7p.asas", "abre": A + "asas_abrem", **{"w_" + k: A + "asas_" + k for k in ("chao", "paira", "plana", "mergulho")}, **some}
for t in ("cachecol_asas", "cachecol_rei"): acoplavel(N + t, "nj7p." + t, t, wa, ["a", "w", "abre"] + fim)
acoplavel(N + "chapeu", "nj7p.chapeu", "chapeu", {"a": A + "chapeu", **some}, ["a"] + fim); acoplavel(N + "chapeu_infinity", "nj7p.chapeu_infinity", "chapeu_infinity", {"a": A + "chapeu", "b": A + "infinity", **some}, ["a", "b"] + fim)
MAO = lambda x: ["a", {"m3": "!c.is_first_person"}, {"m1": "c.is_first_person"}]
acoplavel(N + "aldan", "nj7p.aldan_mao", "aldan", {"a": A + "aldan_mao", "m3": A + "orbe_mao3", "m1": A + "orbe_mao1"}, MAO(0), False); acoplavel("njking:lanca_do_rei", "nj7p.lanca_mao", "king", {"a": A + "lanca_fitas", "m3": A + "lanca_mao3", "m1": A + "lanca_mao1"}, MAO(0), False)

# ---------------------------------------------------------------- os outros seis Pecados (herois_dados.py)
import herois_dados
herois_dados.monta(globals())

# ---------------------------------------------------------------- partículas
def folha_particulas():
    Q = 64; T = Image.new("RGBA", (Q * 16, Q), (255, 255, 255, 0)); y, x = np.mgrid[0:Q, 0:Q].astype(float); x = (x - 31.5) / 32; y = (y - 31.5) / 32; r = np.hypot(x, y); W = np.ones((Q, Q, 3)) * 255.; C = []
    C.append(rgba(W, np.clip(1 - r, 0, 1) ** 1.8 * 255)); est = np.clip(.06 / (np.abs(x * y) * 14 + .05) - .1, 0, 1) * np.clip(1 - r, 0, 1) ** 1.1; C.append(rgba(W, np.clip(est * 1.4 + np.clip(1 - r * 3.4, 0, 1), 0, 1) * 255))
    k = np.clip(1 - np.abs(x - .25 * y * y) / (.42 * np.clip(1 - y * y, 0, 1) ** .8 + 1e-3), 0, 1); C.append(rgba(W * (.72 + .28 * (np.abs(x - .25 * y * y) > .035))[..., None], np.where(k > .04, 255, 0) * (np.abs(y) < .92)))
    C.append(rgba(W, np.exp(-((r - .82) / .055) ** 2) * 255 + np.exp(-((r - .74) / .13) ** 2) * 70))
    S_ = 4; im = Image.new("L", (Q * S_, Q * S_), 0); d = ImageDraw.Draw(im); P = lambda a, b: (int(Q * S_ * (.5 + a * .5)), int(Q * S_ * (.5 + b * .5))); [d.line([P(*p), P(*q_)], fill=255, width=18) for p, q_ in (((0, -.8), (0, .8)), ((0, -.8), (.45, -.35)), ((.45, -.35), (-.45, .3)), ((-.45, .3), (0, .8)), ((-.4, -.5), (0, -.2)))]; C.append(rgba(W, np.asarray(im.resize((Q, Q), Image.LANCZOS), float)))
    n = ruido(Q, Q, 77, 5); C.append(rgba(W * (.7 + n * .4)[..., None], np.clip((1 - r) * 2.2 - (1 - n) * .9, 0, 1) * 235)); f = np.abs(x) + np.abs(y) * .42; C.append(rgba(W * np.where(x > 0, .72, 1.)[..., None], np.where(f < .4, 235, 0)))
    im = Image.new("L", (Q * S_, Q * S_), 0); d = ImageDraw.Draw(im); L = [P(.88 * cos(t) / (1 + sen(t) ** 2), .95 * sen(t) * cos(t) / (1 + sen(t) ** 2)) for t in np.linspace(0, 2 * PI, 90)]; d.line(L, fill=255, width=24, joint="curve"); C.append(rgba(W, np.asarray(im.resize((Q, Q), Image.LANCZOS), float)))
    k = np.clip((y + 1) / 2, 0, 1); w = .62 * np.sin(k ** .8 * PI) ** .8 * (.35 + .65 * k) + 1e-3; q_ = np.clip(1 - np.abs(x - .16 * np.sin(y * 5)) / w, 0, 1); C.append(rgba(W * (.62 + .38 * np.clip(q_ * 1.6, 0, 1))[..., None], np.where(q_ > .02, 90 + 165 * np.clip(q_ * 2, 0, 1), 0) * (np.abs(y) < .94)))
    k = np.clip(1 - np.abs(x - .2 * y * y + .1) / (.3 * np.clip(1 - y * y, 0, 1) ** .6 + 1e-3), 0, 1); C.append(rgba(W * (.8 + .2 * (np.abs(((y * 7 + np.abs(x) * 6) % 1) - .5) > .16) * (np.abs(x - .2 * y * y + .1) > .025))[..., None], np.where(k > .05, 250, 0) * (np.abs(y) < .94)))
    k = np.hypot(x / np.clip(.16 + .4 * np.clip((y + .8) / 1.3, 0, 1), .05, 1), np.where(y > .2, (y - .2) / .56, 0)); C.append(rgba(W * (.7 + .3 * (np.hypot(x + .16, y - .2) < .15))[..., None], np.where((k < 1) & (y > -.82), 255, 0)))
    for i, c in enumerate(C): T.paste(Image.fromarray(c), (i * Q, 0))
    T.save(f"{RP}/textures/nj7p/particulas.png", optimize=True)
SP = dict(brilho=0, faisca=1, folha=2, anel=3, runa=4, fumaca=5, caco=6, infinito=7, chama=8, pena=9, gota=10)
def part(nome, sprite, tam, vida, forma, vel="0", ac=(0, 0, 0), arrasto=0, qtd="variable.n", alfa="1-v.particle_age/v.particle_lifetime", gira=None, modo="rotate_xyz", clareia=.45):
    i = SP[sprite]; sx = f"(1-(1-variable.{{0}})*math.min(1,v.particle_age/v.particle_lifetime+{1 - clareia:.2f}))"
    c = {"minecraft:emitter_lifetime_once": {"active_time": .1}, "minecraft:emitter_rate_instant": {"num_particles": qtd}, **forma, "minecraft:particle_lifetime_expression": {"max_lifetime": vida}, "minecraft:particle_appearance_billboard": {"size": [tam, tam], "facing_camera_mode": modo, "uv": {"texture_width": 1024, "texture_height": 64, "uv": [i * 64, 0], "uv_size": [64, 64]}}, "minecraft:particle_initial_speed": vel, "minecraft:particle_motion_dynamic": {"linear_acceleration": list(ac), "linear_drag_coefficient": arrasto}, "minecraft:particle_appearance_tinting": {"color": [sx.format("r"), sx.format("g"), sx.format("b"), alfa]}}
    if gira: c["minecraft:particle_initial_spin"] = {"rotation": "math.random(0,360)", "rotation_rate": gira}
    grava(f"{RP}/particles/nj7p_{nome}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": N + nome, "basic_render_parameters": {"material": "particles_alpha", "texture": "textures/nj7p/particulas"}}, "components": c}})
esf = lambda r, d="outwards", sup=False: {"minecraft:emitter_shape_sphere": {"offset": [0, 0, 0], "radius": r, "surface_only": sup, "direction": d}}
disco_ = lambda r, d, borda=False: {"minecraft:emitter_shape_disc": {"offset": [0, 0, 0], "radius": r, "plane_normal": [0, 1, 0], "surface_only": borda, "direction": d}}
R_ = "variable.raio"
part("explode", "faisca", "(0.16+v.particle_random_1*0.22)*(1-v.particle_age/v.particle_lifetime*0.7)", "0.35+v.particle_random_2*0.55", esf(.2), f"{R_}*(1.2+v.particle_random_3*2.6)", arrasto=2.6, gira="math.random(-240,240)")
part("sobe", "brilho", "0.07+v.particle_random_1*0.11", "0.9+v.particle_random_2*0.9", disco_(R_, [0, 1, 0]), "0.7+v.particle_random_3*1.6", ac=("math.sin(v.particle_age*300+v.particle_random_1*360)*1.4", .4, "math.cos(v.particle_age*300+v.particle_random_1*360)*1.4"))
part("suga", "faisca", "0.1+v.particle_random_1*0.14", "0.55", esf(R_, "inwards", True), f"{R_}*1.7", gira="180", alfa="math.min(1,v.particle_age*5)")
part("anel", "anel", f"{R_}*math.min(1,0.12+v.particle_age/v.particle_lifetime*1.0)", "0.5", {"minecraft:emitter_shape_point": {}}, qtd=1, modo="emitter_transform_xz"); part("onda", "anel", f"{R_}*(0.1+v.particle_age/v.particle_lifetime)", "0.4", {"minecraft:emitter_shape_point": {}}, qtd=1)
part("clarao", "brilho", f"{R_}*(1-math.pow(v.particle_age/v.particle_lifetime,2)*0.6)", "0.28", {"minecraft:emitter_shape_point": {}}, qtd=1, clareia=.8)
part("folha", "folha", "0.08+v.particle_random_1*0.08", "1.2+v.particle_random_2*1.2", esf(R_), "0.4+v.particle_random_3*1.2", ac=("math.sin(v.particle_age*220+v.particle_random_1*360)*2", -.7, "math.cos(v.particle_age*180+v.particle_random_2*360)*2"), arrasto=1.2, gira="math.random(-160,160)", clareia=.2)
part("rastro", "brilho", f"{R_}*(1-v.particle_age/v.particle_lifetime)", "0.45", esf(.08), "0.15", clareia=.75); part("runa", "runa", "0.12+v.particle_random_1*0.08", "1.0+v.particle_random_2*0.6", disco_(R_, [0, 1, 0], True), "0.6+v.particle_random_3*0.9", alfa="math.sin(v.particle_age/v.particle_lifetime*180)")
part("fumaca", "fumaca", "0.25+v.particle_random_1*0.35+v.particle_age*0.5", "0.8+v.particle_random_2*0.9", esf(R_), "0.3+v.particle_random_3*0.7", ac=(0, .5, 0), arrasto=1.4, alfa="(1-v.particle_age/v.particle_lifetime)*0.75", gira="math.random(-50,50)", clareia=.05)
part("caco", "caco", "0.07+v.particle_random_1*0.1", "0.5+v.particle_random_2*0.6", esf(.3), f"{R_}*(1.5+v.particle_random_3*2.4)", ac=(0, -7, 0), arrasto=.6, gira="math.random(-400,400)"); part("infinito", "infinito", "0.16+v.particle_random_1*0.12", "1.0", esf(R_), "0.3", ac=(0, .8, 0), alfa="math.sin(v.particle_age/v.particle_lifetime*180)")

part("chama", "chama", "(0.18+v.particle_random_1*0.3)*(1-math.pow(v.particle_age/v.particle_lifetime,2)*0.8)", "0.45+v.particle_random_2*0.6", disco_(R_, [0, 1, 0]), "0.8+v.particle_random_3*1.8", ac=("math.sin(v.particle_age*500+v.particle_random_1*360)*1.6", 1.6, 0), arrasto=.8, alfa="math.min(1,(1-v.particle_age/v.particle_lifetime)*2)", clareia=.6)
part("pena", "pena", "0.1+v.particle_random_1*0.12", "1.8+v.particle_random_2*1.6", esf(R_), "0.4+v.particle_random_3*1.0", ac=("math.sin(v.particle_age*160+v.particle_random_1*360)*1.6", -.9, "math.cos(v.particle_age*140+v.particle_random_2*360)*1.6"), arrasto=1.6, gira="math.random(-90,90)", clareia=.7)
part("gota", "gota", "0.05+v.particle_random_1*0.07", "0.5+v.particle_random_2*0.6", esf(.3), f"{R_}*(1.4+v.particle_random_3*2)", ac=(0, -9, 0), arrasto=.3, alfa="1", clareia=.15)
part("vapor", "fumaca", "0.14+v.particle_random_1*0.2+v.particle_age*0.45", "0.7+v.particle_random_2*0.7", esf(R_), "0.2+v.particle_random_3*0.4", ac=(0, 1.8, 0), arrasto=1, alfa="(1-v.particle_age/v.particle_lifetime)*0.6", gira="math.random(-60,60)", clareia=.5)

# ---------------------------------------------------------------- textos, manifestos e registro de texturas
def textos():
    ent = dict(aldan="Morning Star Aldan", **{n: "Poder" for n in EFEITOS})
    for l in ("pt_BR", "en_US"):
        p = f"{RP}/texts/{l}.lang"; L = [x for x in open(p, encoding="utf-8").read().splitlines() if "nj7p:" not in x and x.strip() and not x.startswith("pack.")]; L += [f"entity.nj7p:{k}.name={v}" for k, v in ent.items()]; open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
def registros():
    p = f"{RP}/textures/item_texture.json"; d = json.load(open(p)); d["resource_pack_name"] = "nj7p"
    d["texture_data"] = {k: v for k, v in d["texture_data"].items() if not k.startswith("nj7p_")}   # refaz a lista: nada velho fica
    for n in ("cachecol", "cachecol_asas", "cachecol_rei", "chapeu", "chapeu_infinity", "aldan", *herois_dados.ICONES): d["texture_data"]["nj7p_" + n] = {"textures": "textures/nj7p/itens/" + n}
    d["texture_data"]["njking_lanca"] = {"textures": "textures/nj7p/itens/lanca"}; d["texture_data"]["njking_dominio"] = {"textures": "textures/nj7p/itens/dominio"}; grava(p, d)
    for r, s in ((BP, "BP"), (RP, "RP")):
        p = r + "/manifest.json"; d = json.load(open(p)); d["header"].update(name=f"7 Pecados NJ ({s})", description="7 Pecados NJ — King, Merlin e seis heróis originais, por 0neajx. King e Merlin inspirados em Nanatsu no Taizai; Chastiefol baseada na de Embermora Studio.", version=V)
        for m in d["modules"]: m["version"] = V
        for q in d.get("dependencies", []):
            if "uuid" in q: q["version"] = V
        grava(p, d)
if __name__ == "__main__":
    print(modelos_king.gera()); print(modelos_merlin.gera()); na_mao("spear_guardian", "nj7p.lanca_mao", .55); folha_particulas(); salva_anims(); textos(); registros()
