"""Animações do jogador (tocadas pelo script) e da cena de transformação. Pose = ângulos por parte; o quadril fica preso no lugar."""
from base import *
NOME = {"corpo": "body", "cab": "head", "bd": "rightArm", "be": "leftArm", "pd": "rightLeg", "pe": "leftLeg", "ad": "foreR", "ae": "foreL", "jd": "shinR", "je": "shinL", "md": "mandR", "me": "mandL", "ed": "elitroR", "ee": "elitroL", "zd": "asaR", "ze": "asaL"}
EXTRA = {"foreR", "foreL", "shinR", "shinL", "mandR", "mandL", "elitroR", "elitroL", "asaR", "asaL"}
AN = {}
def rot(r):   # mesma conta do jogo: x e y com sinal trocado no espaço espelhado
    a, b, c = math.radians(-r[0]), math.radians(-r[1]), math.radians(r[2]); cx, sx, cy, sy, cz, sz = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def quadril(r): d = np.array([0, -12, 0]) - rot(r) @ np.array([0, -12, 0]); return [-d[0], d[1], d[2]]
fp = lambda v: v if v == 0 else f"v.is_first_person?0:({v})"
def chave(nome, dur, quadros, fica=False, extra=None):
    """quadros: {tempo: {parte: (x,y,z), raiz: posição, gira: rotação da raiz}}. Parte que não aparece num quadro mantém a pose anterior."""
    partes = []; [partes.append(p) for q in quadros.values() for p in q if p not in partes]; ult = {p: (0, 0, 0) for p in partes}; B = {}
    for t, q in sorted(quadros.items()):
        ult.update(q); k = f"{t:.3f}"
        for p in partes:
            v = ult[p]; rig = p in q and len(q[p]) == 4; v = v[:3]; m = lambda v: {"post": [fp(round(float(x), 2)) for x in v], "lerp_mode": "linear" if rig else "catmullrom"}
            if p == "raiz": B.setdefault("root", {}).setdefault("position", {})[k] = m(v)
            elif p == "gira": B.setdefault("root", {}).setdefault("rotation", {})[k] = m(v)
            else:
                B.setdefault(NOME[p], {}).setdefault("rotation", {})[k] = m(v)
                if p == "corpo": B["body"].setdefault("position", {})[k] = m(quadril(v))
    for o, c in (extra or {}).items(): B.setdefault(o, {}).update(c)
    AN[nome] = {"loop": "hold_on_last_frame" if fica else False, "animation_length": dur, "bones": B}
Z = {"corpo": (0, 0, 0), "cab": (0, 0, 0), "bd": (0, 0, 0), "be": (0, 0, 0), "pd": (0, 0, 0), "pe": (0, 0, 0), "raiz": (0, 0, 0)}
GUARDA = dict(Z, corpo=(10, 0, 0), cab=(-8, 0, 0), bd=(-18, 0, 14), be=(-18, 0, -14), pd=(-10, 0, 5), pe=(8, 0, -5), raiz=(0, -.5, 0))

# ------------------------------------------------ locomoção: anula o balanço padrão (tcos0) e põe o nosso
W = "q.modified_distance_moved*38.17"; IN = "math.min(1,q.anim_time*5)"; s_ = lambda a, k=1, f=0: f"math.sin({W}*{k}+{f})*{a}"; T0 = "variable.tcos0"
def ciclo(nome, lean, cab, bd, be, pd, pe, raiz, twist=0, roll=0, tira=True):
    cx, cz = 12 * math.cos(math.radians(lean)) - 12, -12 * math.sin(math.radians(lean)); k = 1 if tira else 0; f = lambda e: f"v.is_first_person?0:(({e})*{IN})"
    v = lambda r, comp=None: [f"v.is_first_person?0:(({r[0]})*{IN}{comp if comp and k else ''})", f(r[1]), f(r[2])]
    AN[nome] = {"loop": True, "animation_length": 1000, "bones": {
        "root": {"position": [f(x) for x in raiz]}, "body": {"rotation": [f(lean), f(twist), f(roll)], "position": [0, f(round(cx, 3)), f(round(cz, 3))]}, "head": {"rotation": [f(x) for x in cab]},
        "rightArm": {"rotation": v(bd, f"+{T0}")}, "leftArm": {"rotation": v(be, f"-{T0}")}, "rightLeg": {"rotation": v(pd, f"-{T0}*1.4")}, "leftLeg": {"rotation": v(pe, f"+{T0}*1.4")}}}
L = lambda a, k, f=0: f"math.sin(q.life_time*{k}+{f})*{a}"
ciclo("parado", 7, (f"-6+{L(1.4, 95, 40)}", L(5, 27), L(1.5, 41)), (f"-9+{L(2.5, 95)}", 0, f"13+{L(2, 95, 50)}"), (f"-9+{L(2.5, 95, 20)}", 0, f"-13-{L(2, 95, 50)}"), ("-9", "6", "5"), ("7", "-6", "-5"), ("0", f"-.5+{L(.22, 95)}", "0"), L(1.5, 47))
# passo: quadril e ombro em sentidos opostos, peso descendo a cada pisada
ciclo("anda", 9, (f"-7+{s_(1.6, 2)}", s_(4), 0), (f"-6-{s_(26)}", 0, f"11+{s_(3, 2)}"), (f"-6+{s_(26)}", 0, f"-11-{s_(3, 2)}"), (f"{s_(33)}-4", 0, "3"), (f"-{s_(33)}-4", 0, "-3"), (s_(.35), f"math.abs(math.cos({W}))*.9-.8", 0), f"-{s_(7)}", s_(2))
# corrida de ataque: tronco baixo, braços para trás com as serras abertas
ciclo("corre", 27, (f"-25+{s_(2.5, 2)}", s_(5), 0), (f"48-{s_(16)}", "-8", f"24+{s_(5, 2)}"), (f"48+{s_(16)}", "8", f"-24-{s_(5, 2)}"), (f"{s_(56)}-10", 0, "2"), (f"-{s_(56)}-10", 0, "-2"), (0, f"math.abs(math.cos({W}))*2.2-1.9", 0), f"-{s_(11)}", s_(4))
# patins: empurrada lateral longa, corpo pendula de um lado para o outro
P5 = "q.life_time*230"; q5 = lambda a, f=0: f"math.sin({P5}+{f})*{a}"
ciclo("patina", 31, (f"-27+{q5(2, 90)}", q5(-7), q5(-8)), (f"28-{q5(38)}", "0", f"26+{q5(10)}"), (f"28+{q5(38)}", "0", f"-26+{q5(10)}"), (f"-14+math.max(0,{q5(1)})*44", "10", f"5+math.max(0,{q5(1)})*26"), (f"-14+math.max(0,-{q5(1)})*44", "-10", f"-5-math.max(0,-{q5(1)})*26"), (q5(-1.8), f"-2.4+math.abs({q5(1)})*.9", 0), q5(16), q5(11))
ciclo("andac", 14, (f"-12+{s_(3, 2)}", s_(5), 0), (f"-4-{s_(20)}", 0, f"20+{s_(5, 2)}"), (f"-4+{s_(20)}", 0, f"-20-{s_(5, 2)}"), (f"{s_(38)}-6", 0, "6"), (f"-{s_(38)}-6", 0, "-6"), (s_(1.1), f"math.abs(math.cos({W}))*1.6-1.7", 0), f"-{s_(13)}", s_(6))
V = "math.clamp(.5-q.vertical_speed*.055,0,1)"; mx = lambda a, b: f"({a}+({b}-({a}))*{V})"
ciclo("pula", 8, (mx(-14, 16), 0, 0), (mx(-150, -62), 0, mx(12, 48)), (mx(-128, -62), 0, mx(-16, -48)), (mx(-58, -24), 0, "4"), (mx(22, 8), 0, "-4"), ("0", "0", "0"))
ciclo("plana", 62, (f"-52+{L(2, 120)}", 0, L(3, 60)), (f"38+{L(4, 190)}", 0, f"46+{L(4, 150)}"), (f"38+{L(4, 190, 40)}", 0, f"-46-{L(4, 150)}"), (f"58+{L(6, 170)}", 0, "5"), (f"58+{L(6, 170, 120)}", 0, "-5"), (0, L(.8, 120), 0), L(4, 70), L(5, 60))
AN["nada"] = {"loop": False, "animation_length": .05, "bones": {"body": {"rotation": [0, 0, 0]}}}
chave("pousa", .42, {0: dict(Z, raiz=(0, -1, 0)), .07: dict(corpo=(34, 0, 0), cab=(-20, 0, 0), bd=(-44, 0, 34), be=(18, 0, -40), pd=(-52, 0, 8), pe=(28, 0, -8), raiz=(0, -4.6, 0)), .2: dict(corpo=(28, 0, 0), raiz=(0, -3.8, 0)), .42: Z})

# ------------------------------------------------ combo de quatro cortes
chave("combo1", .5, {0: GUARDA, .09: dict(corpo=(4, 40, 4), cab=(-4, -30, 0), bd=(-148, 30, 34), be=(-30, 0, -20), pd=(14, 0, 6), pe=(-18, 0, -5)), .19: dict(corpo=(24, -46, -8), cab=(-14, 34, 0), bd=(-48, -58, -12), be=(34, 0, -34), pd=(-32, 0, 5), pe=(22, 0, -5), raiz=(0, -1.6, -2)), .29: dict(corpo=(26, -54, -9), bd=(-18, -62, -20), raiz=(0, -1.7, -2)), .5: Z})
chave("combo2", .5, {0: GUARDA, .09: dict(corpo=(6, -42, -4), cab=(-6, 30, 0), be=(-40, -60, 24), bd=(20, 0, 26), pe=(14, 0, -6), pd=(-20, 0, 5)), .19: dict(corpo=(16, 52, 10), cab=(-10, -38, 0), be=(-96, 46, -58), bd=(38, 0, 30), pe=(-34, 0, -5), pd=(24, 0, 5), raiz=(0, -1.2, -2)), .3: dict(corpo=(14, 60, 11), be=(-88, 62, -74), raiz=(0, -1.2, -2)), .5: Z})
chave("combo3", .56, {0: GUARDA, .12: dict(corpo=(30, 0, 0), cab=(-12, 0, 0), bd=(30, 0, 30), be=(30, 0, -30), pd=(-46, 0, 6), pe=(-30, 0, -6), raiz=(0, -3.6, 1)), .23: dict(corpo=(-22, 0, 0), cab=(-24, 0, 0), bd=(-172, -16, -14), be=(-172, 16, 14), pd=(12, 0, 5), pe=(-36, 0, -5), raiz=(0, 2.4, -2)), .34: dict(corpo=(-26, 0, 0), bd=(-190, -10, -20), be=(-190, 10, 20), raiz=(0, 2.2, -2)), .56: Z})
chave("combo4", .74, {0: GUARDA, .16: dict(corpo=(-20, 0, 0), cab=(-6, 0, 0), bd=(-176, 20, 40), be=(-176, -20, -40), pd=(18, 0, 6), pe=(-28, 0, -6), raiz=(0, 1.6, 1.5)), .27: dict(corpo=(48, 0, 0), cab=(-38, 0, 0), bd=(-44, -46, -6), be=(-44, 46, 6), pd=(-54, 0, 7), pe=(34, 0, -7), raiz=(0, -4.4, -4)), .42: dict(corpo=(51, 0, 0), bd=(-30, -58, -14), be=(-30, 58, 14), raiz=(0, -4.7, -4)), .74: Z})
# ------------------------------------------------ golpes do orbe
chave("investida", .95, {0: GUARDA, .16: dict(corpo=(38, 0, 0), cab=(-26, 0, 0), bd=(56, 0, 34), be=(56, 0, -34), pd=(-58, 0, 5), pe=(24, 0, -5), raiz=(0, -4, 3)), .27: dict(corpo=(66, 0, 0), cab=(-58, 0, 0), bd=(-164, -12, -10), be=(-164, 12, 10), pd=(48, 0, 4), pe=(62, 0, -4), raiz=(0, -1.6, -4)), .68: dict(corpo=(68, 0, 8), bd=(-160, -14, -12), be=(-160, 14, 12), pd=(54, 0, 4), pe=(58, 0, -4), raiz=(0, -1.4, -4)), .95: Z})
chave("giro", 1.1, {0: dict(GUARDA, gira=(0, 0, 0)), .18: dict(corpo=(18, 34, 0), cab=(-10, -20, 0), bd=(-30, 40, 30), be=(-60, -30, 30), pd=(-26, 0, 9), pe=(20, 0, -9), raiz=(0, -2.6, 0), gira=(0, 34, 0)), .3: dict(corpo=(14, -14, 0), cab=(-10, 0, 0), bd=(-10, 0, 94), be=(-10, 0, -94), raiz=(0, -2.2, 0), gira=(0, -70, 0, 1)), .86: dict(bd=(-6, 0, 98), be=(-6, 0, -98), raiz=(0, -2.2, 0), gira=(0, -1000, 0, 1)), 1.1: dict(Z, gira=(0, -1080, 0))})
chave("aereo", 1.3, {0: GUARDA, .14: dict(corpo=(26, 0, 0), bd=(34, 0, 20), be=(34, 0, -20), pd=(-60, 0, 5), pe=(-40, 0, -5), raiz=(0, -4, 0), gira=(0, 0, 0)), .34: dict(corpo=(-24, 0, 0), cab=(-16, 0, 0), bd=(-182, -8, 16), be=(-182, 8, -16), pd=(-30, 0, 5), pe=(36, 0, -5), raiz=(0, 0, 0), gira=(0, 0, 0)), .62: dict(corpo=(20, 0, 0), bd=(-168, -14, -6), be=(-168, 14, 6), pd=(40, 0, 4), pe=(54, 0, -4), gira=(0, 0, 0)), .8: dict(corpo=(52, 0, 0), cab=(-40, 0, 0), bd=(-50, -32, -4), be=(-50, 32, 4), pd=(-62, 0, 9), pe=(38, 0, -9), raiz=(0, -5.4, -2), gira=(0, 0, 0)), 1.: dict(corpo=(54, 0, 0), raiz=(0, -5.6, -2)), 1.3: Z})
chave("pesado", 1.25, {0: GUARDA, .3: dict(corpo=(-16, 30, 0), cab=(0, -24, 0), bd=(-186, 24, 20), be=(-166, 30, 44), pd=(26, 0, 7), pe=(-30, 0, -7), raiz=(0, -1, 3)), .56: dict(corpo=(-20, 34, 0), bd=(-194, 24, 22), be=(-174, 30, 46), raiz=(0, -.6, 3.4)), .66: dict(corpo=(50, -26, 0), cab=(-36, 20, 0), bd=(-46, -24, -8), be=(-54, 8, 34), pd=(-62, 0, 6), pe=(40, 0, -6), raiz=(0, -5, -5)), .74: dict(corpo=(46, -28, 0), bd=(-54, -24, -8), be=(-60, 8, 34)), .82: dict(corpo=(52, -28, 0), bd=(-44, -24, -8), be=(-50, 8, 34)), .92: dict(corpo=(50, -28, 0), raiz=(0, -5, -5)), 1.25: Z})
chave("corrente", .85, {0: GUARDA, .14: dict(corpo=(0, 46, 0), cab=(0, -40, 0), bd=(30, 30, 64), be=(-40, 0, -14), pd=(16, 0, 5), pe=(-18, 0, -5), raiz=(0, -.8, 1)), .26: dict(corpo=(16, -34, 0), cab=(-8, 30, 0), bd=(-96, -16, 0), be=(30, 0, -28), pd=(-30, 0, 5), pe=(24, 0, -5), raiz=(0, -1.6, -3)), .46: dict(bd=(-92, -14, 0), corpo=(14, -32, 0)), .6: dict(corpo=(-14, 34, 0), cab=(0, -28, 0), bd=(-58, 20, 26), be=(-50, -10, -10), raiz=(0, -1.4, 2)), .85: Z})
chave("gancho", 1.1, {0: GUARDA, .12: dict(corpo=(-6, 30, 0), bd=(20, 20, 40)), .22: dict(corpo=(6, -20, 0), cab=(-30, 14, 0), bd=(-156, -6, 4), be=(20, 0, -24), pd=(20, 0, 4), pe=(-34, 0, -4)), .8: dict(corpo=(20, -18, 12), cab=(-26, 14, 0), bd=(-166, -4, 2), be=(34, 0, -40), pd=(44, 0, 6), pe=(18, 0, -6)), 1.1: Z})
chave("bebe", 1.5, {0: GUARDA, .18: dict(corpo=(-12, 0, 0), cab=(-22, 0, 0), bd=(-84, 30, 30), be=(-84, -30, -30), raiz=(0, 0, 1.5)), .32: dict(corpo=(44, 0, 0), cab=(6, 0, 0), bd=(-98, -32, 0), be=(-98, 32, 0), pd=(-40, 0, 6), pe=(28, 0, -6), raiz=(0, -2.6, -4)), .55: dict(cab=(20, 8, 0), corpo=(46, 4, 0)), .8: dict(cab=(4, -9, 0), corpo=(42, -4, 0)), 1.05: dict(cab=(20, 6, 0), corpo=(46, 2, 0)), 1.24: dict(corpo=(-18, 0, 0), cab=(-34, 0, 0), bd=(-20, 0, 60), be=(-20, 0, -60), raiz=(0, 0, 0)), 1.5: Z})
chave("finaliza", 2.2, {0: dict(GUARDA, gira=(0, 0, 0)), .25: dict(corpo=(20, 0, 0), cab=(-10, 0, 0), bd=(-30, 30, 70), be=(-30, -30, -70), pd=(-30, 0, 9), pe=(24, 0, -9), raiz=(0, -2.5, 2)), .4: dict(corpo=(26, 0, 0), bd=(-84, -40, 0), be=(-84, 40, 0), raiz=(0, -2.5, -4), gira=(0, 0, 0)), .62: dict(corpo=(30, 0, 0), bd=(-88, -46, 0), be=(-88, 46, 0)), .7: dict(corpo=(26, 0, 4), bd=(-80, -40, 0)), .78: dict(corpo=(31, 0, -4), bd=(-88, -46, 0)), .86: dict(corpo=(26, 0, 4)), .94: dict(corpo=(31, 0, -4)), 1.12: dict(corpo=(-6, 0, 0), cab=(-30, 0, 0), bd=(-150, 0, 40), be=(-150, 0, -40), raiz=(0, 2, -4)), 1.3: dict(corpo=(8, 0, 0), cab=(6, 0, 0), bd=(10, 0, 84), be=(10, 0, -84), pd=(-26, 0, 9), pe=(26, 0, -9), raiz=(0, -1.6, -4), gira=(0, 0, 0)), 1.85: dict(corpo=(10, 0, 0), cab=(16, 0, 0), bd=(16, 0, 78), be=(16, 0, -78)), 2.2: dict(Z, gira=(0, 0, 0))})
chave("pacto", 2.1, {0: GUARDA, .3: dict(corpo=(-8, 0, 0), cab=(-26, 0, 0), bd=(-170, 0, 10), be=(-10, 0, -24), pd=(6, 0, 4), pe=(-10, 0, -4)), .55: dict(bd=(-178, 0, 8), corpo=(-12, 0, 0)), .72: dict(corpo=(62, 0, 0), cab=(-36, 0, 0), bd=(-72, -10, 0), be=(24, 0, -40), pd=(-82, 0, 6), pe=(44, 0, -4), raiz=(0, -6.4, -1)), 1.5: dict(corpo=(60, 0, 0), cab=(-40, 0, 0), raiz=(0, -6.2, -1)), 2.1: Z})
chave("desliga", 2.0, {0: GUARDA, .3: dict(corpo=(-14, 0, 0), cab=(-30, 0, 0), bd=(-20, 0, 60), be=(-20, 0, -60), raiz=(0, 0, 0)), .7: dict(corpo=(36, 0, 6), cab=(26, 0, 0), bd=(-34, 0, 6), be=(-34, 0, -6), pd=(-40, 0, 5), pe=(20, 0, -5), raiz=(0, -3.4, 0)), 1.1: dict(corpo=(42, 0, -3), cab=(30, 6, 0), raiz=(0, -3.9, 0)), 1.5: dict(corpo=(30, 0, 0), cab=(18, 0, 0), raiz=(0, -2.6, 0)), 2.: Z})
chave("revive", 2.2, {0: dict(Z), .25: dict(corpo=(50, 0, 10), cab=(40, 0, 0), bd=(-10, 0, 20), be=(-10, 0, -20), pd=(-86, 0, 6), pe=(4, 0, -4), raiz=(0, -7, 0)), .9: dict(corpo=(54, 0, 6), cab=(44, 0, 0), raiz=(0, -7.3, 0)), 1.05: dict(corpo=(40, 20, 0), bd=(-62, -52, 0)), 1.2: dict(corpo=(20, -30, 0), cab=(0, 0, 0), bd=(20, 30, 60), raiz=(0, -5, 0)), 1.45: dict(corpo=(-26, 0, 0), cab=(-36, 0, 0), bd=(-40, 0, 92), be=(-40, 0, -92), pd=(-12, 0, 12), pe=(10, 0, -12), raiz=(0, 0, 0)), 1.85: dict(corpo=(-24, 0, 0), cab=(-32, 4, 0)), 2.2: Z})
# ------------------------------------------------ partida: mão na cordinha, dois engasgos e o puxão que pega (a mão direita cruza até o lado esquerdo do peito)
mao, pux = dict(corpo=(12, 22, 0), cab=(20, -14, 0), bd=(-50, -56, 0), be=(-20, 0, -12), pd=(-8, 0, 6), pe=(6, 0, -6), raiz=(0, -.6, 0)), dict(corpo=(2, -24, 0), cab=(6, 14, 0), bd=(-34, 20, 66), be=(-34, 10, -6), raiz=(0, -1, 0))
chave("partida", 2.5, {0: Z, .38: mao, .55: dict(mao, corpo=(14, 24, 0)), .68: pux, .86: dict(pux, corpo=(4, -22, 0)), 1.1: mao, 1.2: mao, 1.32: dict(pux, corpo=(-2, -30, 0)), 1.48: pux, 1.74: dict(mao, corpo=(24, 28, 0), cab=(26, -18, 0), raiz=(0, -2, 0)), 1.9: dict(mao, corpo=(26, 30, 0), raiz=(0, -2.2, 0)), 2.03: dict(corpo=(-12, -44, -6), cab=(-14, 30, 0), bd=(-30, 40, 104), be=(-60, 20, 10), pd=(-26, 0, 8), pe=(20, 0, -8), raiz=(0, -1.2, 1)), 2.5: dict(corpo=(-8, -38, -4), cab=(-10, 24, 0), bd=(-24, 36, 98), be=(-50, 16, 4), pd=(-22, 0, 8), pe=(18, 0, -8), raiz=(0, -1, 1))}, fica=True)
# ------------------------------------------------ surge: a armadura rasga para fora, peça por peça. O jogador e a peça de cena tocam a MESMA animação
tre = {round(.25 + i * .09, 2): dict(corpo=(46 + (i % 2) * 5, (i % 3 - 1) * 5, (i % 2) * 8 - 4), cab=(24 + (i % 2) * 8, (i % 3 - 1) * 8, 0), raiz=((i % 2) * .5 - .25, -5.4 + (i % 2) * .4, 0)) for i in range(1, 13)}
qs = {0: dict(corpo=(-8, -38, -4), cab=(-10, 24, 0), bd=(-24, 36, 98), be=(-50, 16, 4), pd=(-22, 0, 8), pe=(18, 0, -8), raiz=(0, -1, 1), ad=(-20, 0, 0), ae=(-20, 0, 0), jd=(10, 0, 0), je=(10, 0, 0), md=(0, -30, 0), me=(0, 30, 0), ed=(0, 0, 0), ee=(0, 0, 0)),
      .25: dict(corpo=(48, 0, 0), cab=(26, 0, 0), bd=(-58, -44, 6), be=(-58, 44, -6), pd=(-54, 0, 8), pe=(-34, 0, -8), raiz=(0, -5.2, 0), jd=(52, 0, 0), je=(44, 0, 0), ad=(-60, 0, 0), ae=(-60, 0, 0)), **tre,
      1.5: dict(corpo=(52, 0, 0), cab=(34, 0, 0), bd=(-50, -50, 0), be=(-50, 50, 0), raiz=(0, -6, 0), md=(20, 30, 0), me=(20, -30, 0), ed=(0, 0, 0), ee=(0, 0, 0)),
      1.72: dict(corpo=(-30, 0, 0), cab=(-38, 0, 0), bd=(-34, 0, 96), be=(-34, 0, -96), pd=(-16, 0, 14), pe=(12, 0, -14), raiz=(0, 1, 0), jd=(10, 0, 0), je=(8, 0, 0), ad=(-16, 0, 0), ae=(-16, 0, 0), md=(-10, -24, 0), me=(-10, 24, 0), ed=(46, -40, 0), ee=(46, 40, 0)),
      2.: dict(corpo=(-27, 0, 3), cab=(-34, 5, 0), bd=(-30, 0, 90), be=(-36, 0, -94)), 2.3: dict(corpo=(-31, 0, -3), cab=(-38, -5, 0), bd=(-36, 0, 95), be=(-30, 0, -90)), 2.6: dict(corpo=(-27, 0, 2), cab=(-34, 4, 0), ed=(42, -36, 0), ee=(42, 36, 0)),
      2.95: dict(corpo=(24, 26, 0), cab=(-16, -22, 0), bd=(-64, -24, 6), be=(20, 0, -48), pd=(-46, 0, 8), pe=(30, 0, -10), raiz=(0, -3.4, 0), jd=(44, 0, 0), je=(12, 0, 0), ad=(-58, 0, 0), ae=(-20, 0, 0), md=(8, 14, 0), me=(8, -14, 0), ed=(8, -8, 0), ee=(8, 8, 0)),
      3.5: dict(corpo=(22, 24, 0), cab=(-16, -20, 0), raiz=(0, -3.3, 0), md=(0, 0, 0), me=(0, 0, 0)), 3.9: dict(Z, jd=(0, 0, 0), je=(0, 0, 0), ad=(-22, 0, 0), ae=(-22, 0, 0), ed=(0, 0, 0), ee=(0, 0, 0))}
def brota(t, d=.14, passa=1.25): return {"scale": {"0.0": [0, 0, 0], f"{t:.3f}": [0, 0, 0], f"{t + d * .6:.3f}": [passa] * 3, f"{t + d:.3f}": [1, 1, 1]}}
def cresce(t, d=.3): return {"scale": {"0.0": [0, 0, 0], f"{t:.3f}": [.4, 0, .4], f"{t + d * .7:.3f}": [1.1, 1.18, 1.1], f"{t + d:.3f}": [1, 1, 1]}}
ex = {"body": brota(.34), "rightArm": brota(.62), "leftArm": brota(.74), "foreR": brota(.86), "foreL": brota(.95), "rightLeg": brota(1.02), "leftLeg": brota(1.1), "head": brota(1.3, .2), "sbR": cresce(1.58), "sbL": cresce(1.62), "smR": cresce(1.72, .36), "smL": cresce(1.76, .36), "pdR": brota(1.8), "pdL": brota(1.8), "asaR": cresce(1.85, .4), "asaL": cresce(1.85, .4), **{f"membro{a}{b}": cresce(1.9 + b * .12, .4) for a in "RL" for b in (0, 1)}}
chave("surge", 3.9, qs, fica=True)
CENA = json.loads(json.dumps(AN["surge"])); [CENA["bones"].setdefault(o, {}).update(c) for o, c in ex.items()]
for p in ("foreR", "foreL", "shinR", "shinL", "mandR", "mandL", "elitroR", "elitroL", "asaR", "asaL"): AN["surge"]["bones"].pop(p, None)
# a peça de cena é entidade, não tem primeira pessoa
CENA = json.loads(json.dumps(CENA).replace("v.is_first_person?0:", "")); AN["cena"] = CENA

# ------------------------------------------------ animações do próprio modelo (marcha lenta / acelerado), por forma
def modelo(HEROI):
    for f in (1, 2, 3, 4):
        m = HEROI[f]; mv = "math.clamp(q.modified_move_speed*1.6,0,1)"; jo = lambda s: f"8+math.max(0,{s}math.cos({W}))*{mv}*72+{mv}*6"; ar = lambda s, a=7: f"-{24}-{mv}*26+math.sin({W})*{s}{a}*{mv}"
        base = {"foreR": {"rotation": [ar(""), 0, 0]}, "foreL": {"rotation": [ar("-"), 0, 0]}, "shinR": {"rotation": [jo("-"), 0, 0]}, "shinL": {"rotation": [jo(""), 0, 0]}}
        esc = {"root": {"scale": {1: 1, 2: 1, 3: 1.14, 4: 1.8}[f]}} if f > 2 else {}
        memb = lambda a, v: {f"membro{l}{j}": {"rotation": [L(a, v, j * 90 + (40 if l == "L" else 0)), L(a * 1.2, v * .8, j * 70), L(a, v * 1.1, j * 130)]} for l in "RL" for j in (0, 1)} if f == 4 else {}
        asa = lambda a, v: {"asaR": {"rotation": [0, f"{L(a, v)}+20", 0]}, "asaL": {"rotation": [0, f"-{L(a, v)}-20", 0]}} if f > 2 else {}
        AN[f"m{f}"] = {"loop": True, "bones": {**base, **esc, "mandR": {"rotation": [L(1.5, 95), L(3, 95), 0]}, "mandL": {"rotation": [L(1.5, 95), f"-{L(3, 95)}", 0]}, "elitroR": {"rotation": [f"2+{mv}*12", f"-{mv}*10", 0]}, "elitroL": {"rotation": [f"2+{mv}*12", f"{mv}*10", 0]}, **asa(4, 95), **memb(5, 80), **m.giro(2.6)}}
        for k in ("asaR", "asaL"):
            if k in AN[f"m{f}"]["bones"]: AN[f"m{f}"]["bones"][k]["scale"] = f"math.clamp(.0+{mv}*1.2+(q.is_on_ground?0:1),.02,1)"
        AN[f"m{f}f"] = {"loop": True, "bones": {**base, **esc, "foreR": {"rotation": ["-10+" + L(1.2, 2600), 0, 0]}, "foreL": {"rotation": ["-10+" + L(1.2, 2600, 90), 0, 0]}, "mandR": {"rotation": [-6, f"-20+{L(18, 900)}", 0]}, "mandL": {"rotation": [-6, f"20-{L(18, 900)}", 0]}, "elitroR": {"rotation": [40, -36, L(3, 1500)]}, "elitroL": {"rotation": [40, 36, L(3, 1500, 90)]}, **asa(26, 2400), **memb(20, 420), **m.giro(8.3)}}
    AN["motor"] = {"loop": True, "bones": {"tambor": {"rotation": [0, 0, L(4, 300)]}, "corda": {"rotation": [L(4, 120), 0, L(3, 90)]}}}
    AN["some"] = {"loop": True, "bones": {"root": {"scale": 0}}}
    o = HEROI["orbe"]; AN["orbe"] = {"loop": True, "bones": {"nucleo": {"rotation": [0, "q.life_time*60", 0], "scale": "1+math.sin(q.life_time*240)*.08"}, "casca": {"rotation": ["math.sin(q.life_time*50)*10", "-q.life_time*40", 0]}, **o.giro(3)}}
    AN["orbe3"] = {"loop": True, "bones": {"pose": {"rotation": [20, 0, 0], "position": [0, -3.4, -2], "scale": .62}}}; AN["orbe1"] = {"loop": True, "bones": {"pose": {"rotation": [33.6, 9.2, -116.5], "position": [2, -4.5, -1], "scale": .5}}}
    AN["braco1p"] = {"loop": True, "bones": {"pose": {"rotation": ["62+math.sin(q.life_time*1900)*.5", 28, -98], "position": [-1, -5 , 1], "scale": .62}, **HEROI["braco1p"].giro(4)}}
def salva(): grava(f"{RP}/animations/{N}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.{N}.{k}": v for k, v in AN.items()}})
if __name__ == "__main__":
    from heroi import HEROI, A; [m.salva() for m in HEROI.values()]; A.salva(); modelo(HEROI); salva(); print(len(AN), "animações")
