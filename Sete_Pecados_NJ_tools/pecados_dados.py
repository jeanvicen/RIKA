"""Os seis Pecados da v3: gestos, jogador gigante, câmeras, itens, receitas e acopláveis. pacote.py chama monta(globals())."""
import os
from malha import *
import modelos_cabecas as cab, modelos_armas as arm, modelos_trajes as tra, modelos_poder as pod
HERE = os.path.dirname(os.path.abspath(__file__))
CABECAS = {"diane": ("§6Laços da Diane", 3), "diane_danca": ("§6Laços da Diane §7(Dança do Drole)", 5), "gowther": ("§dÓculos do Gowther", 3), "gowther_armadura": ("§dArmadura do Gowther", 8), "gowther_altruismo": ("§5Gowther §7(Altruísmo)", 5), "ban": ("§cCabelo do Ban Imortal", 3), "ban_osso": ("§cBan §7(osso)", 3), "ban_carne": ("§cBan §7(carne)", 3), "ban_ferido": ("§cBan §7(ferido)", 3), "ban_purgatorio": ("§4Ban do Purgatório", 6),
    "meliodas": ("§2Bainha do Dragão", 3), "meliodas_marca": ("§5Meliodas §7(Marca do Demônio)", 5), "meliodas_assalto": ("§5Meliodas §7(Modo Assalto)", 6), "meliodas_rei": ("§4Meliodas §7(Rei Demônio)", 8), "elizabeth": ("§eCabelo da Elizabeth", 3), "elizabeth_deusa": ("§eElizabeth §7(Deusa)", 6), "escanor": ("§6Juba do Leão", 3), "escanor_dia": ("§6Escanor §7(Sunshine)", 5), "escanor_unico": ("§6Escanor §e(O Único)", 9)}
ARMAS = {"gideon": "§6Martelo Gideon", "herritt": "§dArco Duplo Herritt", "courechouse": "§cCourechouse", "cabo_dragao": "§2Cabo do Dragão", "luz_deusa": "§eLuz da Deusa", "rhitta": "§6Machado Divino Rhitta"}
ROUPAS = dict(diane="Traje de Gigante", diane_taverna="Uniforme do Chapéu de Javali", gowther="Uniforme do Gowther", gowther_viajante="Manto de Viajante", ban="Couro Vermelho do Ban", ban_rei="Manto do Purgatório", meliodas="Colete do Chapéu de Javali", meliodas_demonio="Traje do Clã dos Demônios", elizabeth="Uniforme do Chapéu de Javali", elizabeth_deusa="Vestido da Deusa", escanor="Roupa de Taverneiro", escanor_unico="Armadura do Leão", king="Jaqueta do King", king_rei="Manto do Rei das Fadas", merlin="Casaco da Merlin", merlin_camelot="Vestido de Camelot")
RECEITAS = dict(diane=(["OBO", "B B", "O O"], dict(O="orange_wool", B="brown_wool"), "orange_wool"), gowther=(["PPP", "GNG"], dict(P="pink_wool", G="glass", N="gold_nugget"), "pink_wool"), taca=(["O O", "OAO", " O "], dict(O="gold_ingot", A="golden_apple"), "golden_apple"), meliodas=(["LGL", "LSL", " L "], dict(L="leather", G="gold_ingot", S="iron_sword"), "iron_sword"), elizabeth=(["WLW", "W W"], dict(W="white_wool", L="lapis_lazuli"), "lapis_lazuli"), escanor=(["OSO", "O O"], dict(O="orange_wool", S="sunflower"), "sunflower"))
ICONES = [*CABECAS, *ARMAS, "taca", *("roupa_" + r for r in ROUPAS)]

def gestos(gesto):
    Z = [0, 0, 0]; N_ = dict(D="rightArm", E="leftArm", C="body", H="head", PD="rightLeg", PE="leftLeg", R="root")
    def g(nome, dur, fica=False, **k):
        o = {}
        for b, q in k.items():
            pos = b == "Y"; c = {0: Z, **{t: list(v) for t, v in q.items()}}
            if not fica: c[dur] = Z
            o.setdefault("root" if pos else N_[b], {})["position" if pos else "rotation"] = dict(sorted(c.items()))
        gesto(nome, dur, o)
    g("cresce", 2.4, Y={.4: (0, -4, 0), .8: (0, -4, 0), 1.6: (0, 1, 0)}, C={.4: (38, 0, 0), .8: (40, 0, 0), 1.3: (-18, 0, 0), 2: (-12, 0, 0)}, H={.4: (28, 0, 0), .8: (30, 0, 0), 1.3: (-28, 0, 0), 2: (-16, 0, 0)}, D={.4: (-70, 0, -40), .8: (-74, 0, -42), 1.3: (-30, 0, 118), 2: (-20, 0, 96)}, E={.4: (-70, 0, 40), .8: (-74, 0, 42), 1.3: (-30, 0, -118), 2: (-20, 0, -96)}, PD={.4: (-34, 0, 0), .8: (-34, 0, 0), 1.3: (0, 0, 9), 2: (0, 0, 9)}, PE={.4: (24, 0, 0), .8: (24, 0, 0), 1.3: (0, 0, -9), 2: (0, 0, -9)})
    g("encolhe", 2.4, R={.5: (0, 90, 0), 1: (0, 240, 0), 1.6: (0, 350, 0), 1.8: (0, 360, 0), 2.38: (0, 360, 0)}, C={.4: (14, 0, 0), 1.8: (24, 0, 0)}, D={.4: (-60, 0, 80), 1.2: (-88, 0, -44), 1.9: (-88, 0, -44)}, E={.4: (-60, 0, -80), 1.2: (-88, 0, 44), 1.9: (-88, 0, 44)}, Y={1.2: (0, 3, 0), 1.9: (0, 0, 0)})
    gesto("senta", .6, {"root": {"position": {0: Z, .35: [0, -10, 1], .6: [0, -9.6, 1]}}, "rightLeg": {"rotation": {0: Z, .35: [-84, 14, 4], .6: [-84, 14, 4]}}, "leftLeg": {"rotation": {0: Z, .35: [-84, -14, -4], .6: [-84, -14, -4]}}, "body": {"rotation": {0: Z, .3: [22, 0, 0], .6: ["6+math.sin(q.life_time*90)*1.6", 0, 0]}}, "rightArm": {"rotation": {0: Z, .6: ["-22+math.sin(q.life_time*90)*2", 0, 10]}}, "leftArm": {"rotation": {0: Z, .6: ["-22+math.sin(q.life_time*90)*2", 0, -10]}}}, "hold_on_last_frame")
    g("levanta", .8, Y={.05: (0, -9, 0), .35: (0, -5, 0)}, C={.05: (8, 0, 0), .35: (40, 0, 0)}, D={.35: (-50, 0, -10)}, E={.35: (-20, 0, -14)}, PD={.05: (-80, 0, 0), .35: (-66, 0, 0)}, PE={.05: (-80, 0, 0), .35: (30, 0, 0)})
    g("soco_d", .5, C={.12: (0, 34, 0), .22: (8, -38, 0), .34: (6, -30, 0)}, D={.12: (30, 0, 30), .22: (-96, -10, 0), .34: (-92, -8, 0)}, E={.12: (-50, 0, -10), .22: (24, 0, -20)}, PE={.22: (-24, 0, 0)}, PD={.22: (22, 0, 0)})
    g("soco_e", .5, C={.12: (0, -34, 0), .22: (8, 38, 0), .34: (6, 30, 0)}, E={.12: (30, 0, -30), .22: (-96, 10, 0), .34: (-92, 8, 0)}, D={.12: (-50, 0, 10), .22: (24, 0, 20)}, PD={.22: (-24, 0, 0)}, PE={.22: (22, 0, 0)})
    g("soco_baixo", .7, C={.16: (-20, 0, 0), .28: (52, 0, 0), .46: (50, 0, 0)}, D={.16: (-176, 0, -10), .28: (-78, 0, -8), .46: (-74, 0, -8)}, E={.16: (-176, 0, 10), .28: (-78, 0, 8), .46: (-74, 0, 8)}, Y={.16: (0, 4, 0), .28: (0, -4, 0), .46: (0, -4, 0)}, PD={.28: (-40, 0, 0), .46: (-40, 0, 0)}, PE={.28: (30, 0, 0), .46: (30, 0, 0)})
    g("pisao", .9, PD={.3: (-96, 0, 6), .42: (-100, 0, 6), .5: (-6, 0, 8), .7: (-6, 0, 8)}, C={.3: (-14, 0, 0), .5: (20, 0, 0), .7: (16, 0, 0)}, D={.3: (-30, 0, 66), .5: (20, 0, 40)}, E={.3: (-30, 0, -66), .5: (20, 0, -40)}, Y={.42: (0, 3, 0), .5: (0, -1.5, 0)})
    g("danca_drole", 1.9, D={.3: (-150, 0, -30), .7: (-90, 0, 90), 1.1: (-150, 0, 40), 1.5: (-40, 0, 100)}, E={.3: (-40, 0, -100), .7: (-150, 0, -40), 1.1: (-90, 0, -90), 1.5: (-150, 0, 30)}, R={.5: (0, -40, 0), 1: (0, 180, 0), 1.6: (0, 360, 0), 1.88: (0, 360, 0)}, PD={.3: (-50, 0, 10), .7: Z, 1.1: (-30, 0, 14)}, PE={.7: (-50, 0, -10), 1.1: Z, 1.5: (-30, 0, -14)}, H={.3: (-10, 0, 14), .9: (-10, 0, -14), 1.5: (-10, 0, 10)})
    g("aperta", .95, D={.25: (-90, 70, 20), .55: (-90, 76, 20), .7: (-92, -26, 0), .85: (-92, -26, 0)}, E={.25: (-90, -70, -20), .55: (-90, -76, -20), .7: (-92, 26, 0), .85: (-92, 26, 0)}, C={.55: (-10, 0, 0), .7: (22, 0, 0)}, PD={.7: (-20, 0, 0)}, PE={.7: (18, 0, 0)})
    g("ergue_peso", 1.7, C={.3: (46, 0, 0), .6: (-14, 0, 0), 1.3: (-16, 0, 0)}, D={.3: (-60, 0, -10), .6: (-168, 0, -14), 1.3: (-172, 0, -14)}, E={.3: (-60, 0, 10), .6: (-168, 0, 14), 1.3: (-172, 0, 14)}, H={.6: (-34, 0, 0), 1.3: (-34, 0, 0)}, Y={.3: (0, -4, 0), .6: Z}, PD={.3: (-34, 0, 4), .6: (0, 0, 9), 1.3: (0, 0, 9)}, PE={.3: (24, 0, -4), .6: (0, 0, -9), 1.3: (0, 0, -9)})
    g("guarda", .9, D={.18: (-104, -46, 0), .65: (-104, -46, 0)}, E={.18: (-104, 46, 0), .65: (-104, 46, 0)}, C={.18: (12, 0, 0), .65: (12, 0, 0)}, PD={.18: (-12, 0, 8), .65: (-12, 0, 8)}, PE={.18: (10, 0, -8), .65: (10, 0, -8)}, Y={.18: (0, -1.2, 0), .65: (0, -1.2, 0)})
    gesto("agarra", .5, {"body": {"rotation": {0: Z, .12: [0, 22, 0], .26: [18, -28, 0], .5: [0, -14, 0]}}, "rightArm": {"rotation": {0: Z, .12: [10, 0, 30], .26: [-100, -6, 0], .5: ["-92+math.sin(q.life_time*160)*3", -4, "math.sin(q.life_time*130)*3"]}}, "leftArm": {"rotation": {0: Z, .26: [22, 0, -26], .5: [6, 0, -14]}}}, "hold_on_last_frame")
    g("arremessa", .75, C={.22: (-16, 42, 0), .36: (26, -40, 0), .5: (20, -34, 0)}, D={.22: (-196, 0, 30), .36: (-66, -14, 0), .5: (-40, -14, 0)}, E={.22: (-86, 0, 0), .36: (30, 0, -20)}, PE={.22: (-34, 0, 0), .36: (-22, 0, 0)}, PD={.36: (28, 0, 0)})
    g("arco", .75, E={.14: (-90, 0, 0), .52: (-90, 0, 0)}, D={.14: (-90, -34, 0), .32: (-88, 46, 14), .42: (-88, 46, 14), .48: (-70, 64, 34)}, C={.14: (0, 24, 0), .32: (0, 38, 0), .52: (0, 38, 0)}, H={.14: (0, -20, 0), .52: (0, -34, 0)}, PE={.3: (-14, 0, 0)}, PD={.3: (14, 0, 0)})
    g("arco_alto", 1.0, E={.2: (-150, 0, 0), .7: (-150, 0, 0)}, D={.2: (-146, -30, 0), .45: (-134, 40, 10), .6: (-134, 40, 10), .68: (-110, 60, 40)}, C={.2: (-14, 22, 0), .7: (-18, 32, 0)}, H={.2: (-34, -16, 0), .7: (-34, -26, 0)}, PD={.4: (18, 0, 0)}, PE={.4: (-18, 0, 0)})
    g("arco_rajada", 1.8, E={.14: (-90, 0, 0), 1.6: (-90, 0, 0)}, D={.14: (-88, 40, 10), **{round(.24 + i * .1, 2): ((-88, -10, 0) if i % 2 else (-88, 46, 14)) for i in range(14)}}, C={.14: (0, 34, 0), 1.6: (0, 34, 0)}, H={.14: (0, -30, 0), 1.6: (0, -30, 0)})
    g("marionete", 1.3, D={.2: (-120, 10, 10), .4: (-96, -6, 0), .6: (-126, 12, 12), .8: (-98, -6, 0), 1: (-122, 8, 10)}, E={.2: (-96, 6, 0), .4: (-124, -12, -12), .6: (-98, 6, 0), .8: (-126, -10, -12), 1: (-98, 4, 0)}, H={.3: (12, 14, 0), .9: (12, -14, 0)}, C={.3: (4, 8, 0), .9: (4, -8, 0)})
    g("estocada", .6, C={.14: (0, 40, 0), .24: (22, -36, 0), .42: (20, -32, 0)}, D={.14: (34, 0, 20), .24: (-104, -8, 0), .42: (-100, -8, 0)}, E={.24: (50, 0, -26)}, PE={.24: (-52, 0, 0), .42: (-48, 0, 0)}, PD={.24: (46, 0, 0), .42: (42, 0, 0)}, Y={.24: (0, -3, 0), .42: (0, -3, 0)})
    g("suga", 2.1, D={.3: (-80, 60, 40), 1.6: (-94, 10, 0), 1.8: (-60, -30, 0)}, E={.3: (-80, -60, -40), 1.6: (-94, -10, 0), 1.8: (-60, 30, 0)}, C={.3: (-18, 0, 0), 1.6: (-24, 0, 0), 1.8: (14, 0, 0)}, H={.3: (-20, 0, 0), 1.6: (-26, 0, 0), 1.8: (10, 0, 0)}, Y={1: (0, 3, 0), 1.6: (0, 4, 0)})
    g("giro_longo", 2.3, R={.3: (0, -30, 0), .8: (10, 330, 0), 1.3: (0, 690, 0), 1.8: (10, 1060, 0), 2.1: (0, 1080, 0), 2.28: (0, 1080, 0)}, D={.3: (-60, 0, 70), 1.8: (-80, 0, 84)}, E={.3: (-40, 0, -70), 1.8: (-60, 0, -84)}, PE={.6: (-30, 0, 0), 1.2: Z, 1.7: (-30, 0, 0)})
    g("bastao", 1.5, C={.16: (0, 46, 0), .32: (6, -46, 0), .58: (0, -52, 0), .72: (6, 46, 0), .98: (-16, 0, 0), 1.14: (34, 0, 0)}, D={.16: (-80, 50, 40), .32: (-90, -56, 0), .58: (-100, -66, 0), .72: (-80, 56, 30), .98: (-186, 0, 0), 1.14: (-50, 0, 0)}, E={.32: (20, 0, -40), .72: (20, 0, -20), .98: (-176, 0, 10), 1.14: (-50, 0, 10)}, PE={.32: (-22, 0, 0), .72: (16, 0, 0), 1.14: (-26, 0, 0)}, PD={.32: (20, 0, 0), .72: (-20, 0, 0), 1.14: (24, 0, 0)})
    g("barragem", 1.5, D={.1: (20, 0, 20), **{round(.18 + i * .11, 2): ((-96, -8, 0) if i % 2 == 0 else (-20, 30, 24)) for i in range(10)}, 1.3: (-104, -10, 0)}, E={.1: (-90, 0, 0), **{round(.18 + i * .11, 2): ((-96, 8, 0) if i % 2 else (-20, -30, -24)) for i in range(10)}, 1.3: (30, 0, -20)}, C={**{round(.18 + i * .11, 2): (12, -16 if i % 2 == 0 else 16, 0) for i in range(10)}, 1.3: (22, -36, 0)}, PE={.2: (-26, 0, 0), 1.3: (-34, 0, 0)}, PD={.2: (24, 0, 0), 1.3: (32, 0, 0)})
    g("palma", 1.0, C={.3: (0, 30, 0), .44: (0, 30, 0), .5: (12, -30, 0), .8: (12, -30, 0)}, D={.3: (-50, 30, 30), .44: (-50, 30, 30), .5: (-92, -6, 0), .8: (-92, -6, 0)}, E={.3: (-70, 0, 0), .5: (20, 0, -14)}, PE={.5: (-24, 0, 0), .8: (-24, 0, 0)}, PD={.5: (20, 0, 0), .8: (20, 0, 0)}, Y={.3: (0, -2, 0), .8: (0, -2, 0)})
    g("bebe", 1.5, D={.3: (-104, -40, 0), .6: (-126, -34, 0), 1.1: (-132, -32, 0)}, H={.3: (0, 0, 0), .6: (-28, 0, 0), 1.1: (-38, 0, 0)}, C={.6: (-10, 0, 0), 1.1: (-16, 0, 0)}, E={.6: (10, 0, -14), 1.1: (14, 0, -20)})
    tre = lambda a, k: {round(.3 + i * .14, 2): (a[0] + (k if i % 2 else -k), a[1], a[2] + (k if i % 3 else -k)) for i in range(11)}
    g("refaz", 2.4, R={.22: (-70, 0, 0), .3: (-84, 0, 0), 1.5: (-84, 0, 0), 1.95: (-30, 0, 0), 2.2: (4, 0, 0)}, Y={.22: (0, 2, 0), .3: (0, 1, 6), 1.5: (0, 1, 6), 1.95: (0, 0, 2)}, D=tre((-20, 0, 40), 9), E=tre((-20, 0, -40), 9), H=tre((-10, 0, 0), 8), PD=tre((0, 0, 8), 6), PE=tre((-16, 0, -8), 6))
    g("ri", 1.4, C={.2: (-16, 0, 0), .4: (-10, 0, 0), .6: (-18, 0, 0), .8: (-10, 0, 0), 1: (-16, 0, 0)}, H={.2: (-22, 0, 0), 1: (-22, 0, 0)}, D={.2: (0, 0, 44), 1: (0, 0, 40)}, E={.2: (0, 0, -44), 1: (0, 0, -40)})
    g("contra", 1.2, D={.12: (-86, -40, 20), .9: (-86, -40, 20)}, E={.12: (-60, 50, 0), .9: (-60, 50, 0)}, C={.12: (6, 30, 0), .9: (6, 30, 0)}, H={.12: (0, -26, 0), .9: (0, -26, 0)}, PD={.12: (18, 0, 6), .9: (18, 0, 6)}, PE={.12: (-20, 0, -4), .9: (-20, 0, -4)}, Y={.12: (0, -1.6, 0), .9: (0, -1.6, 0)})
    g("contra_solta", .5, C={.08: (4, 40, 0), .18: (14, -50, 0), .34: (12, -46, 0)}, D={.08: (-80, -60, 0), .18: (-92, 66, 30), .34: (-80, 74, 40)}, E={.18: (30, 0, -36)}, PE={.18: (-30, 0, 0)}, PD={.18: (28, 0, 0)})
    g("aguenta", 1.6, D={.2: (-60, 0, -36), 1.3: (-64, 0, -38)}, E={.2: (-60, 0, 36), 1.3: (-64, 0, 38)}, C={.2: (30, 0, 0), .6: (34, 0, 0), 1.3: (30, 0, 0)}, H={.2: (20, 0, 0), 1.3: (24, 0, 0)}, Y={.2: (0, -3, 0), 1.3: (0, -3, 0)}, PD={.2: (-30, 0, 6), 1.3: (-30, 0, 6)}, PE={.2: (18, 0, -6), 1.3: (18, 0, -6)})
    g("corte_h", .55, C={.12: (0, 50, 0), .24: (10, -50, 0), .4: (8, -46, 0)}, D={.12: (-90, 70, 30), .24: (-90, -60, 0), .4: (-80, -66, 0)}, E={.12: (-70, 20, 0), .24: (20, 0, -40)}, PE={.24: (-26, 0, 0)}, PD={.24: (24, 0, 0)})
    g("corte_v", .7, C={.2: (-22, 10, 0), .32: (38, -10, 0), .5: (36, -8, 0)}, D={.2: (-200, 0, 0), .32: (-44, 0, 0), .5: (-36, 0, 0)}, E={.2: (-196, 0, 20), .32: (-44, 0, 16), .5: (-36, 0, 14)}, PE={.32: (-34, 0, 0), .5: (-32, 0, 0)}, PD={.32: (30, 0, 0), .5: (28, 0, 0)}, Y={.2: (0, 3, 0), .32: (0, -2, 0)})
    g("mil_cortes", 1.8, D={**{round(.12 + i * .12, 2): ((-70, 60, 40) if i % 2 else (-110, -60, 0)) for i in range(12)}, 1.62: (30, 0, 30)}, C={**{round(.12 + i * .12, 2): (10, 36 if i % 2 else -36, 0) for i in range(12)}, 1.62: (14, -30, 0)}, E={.2: (20, 0, -40), 1.5: (20, 0, -40)}, PE={.2: (-30, 0, 0), 1.5: (-30, 0, 0)}, PD={.2: (28, 0, 0), 1.5: (28, 0, 0)})
    g("selo_mao", .9, D={.2: (-96, -44, 0), .6: (-100, -44, 0)}, E={.2: (-96, 44, 0), .6: (-100, 44, 0)}, H={.2: (18, 0, 0), .6: (18, 0, 0), .72: (-8, 0, 0)}, C={.2: (8, 0, 0), .72: (-10, 0, 0)})
    g("crava", 1.0, D={.24: (-186, 0, -8), .36: (-52, -14, 0), .8: (-52, -14, 0)}, E={.24: (-186, 0, 8), .36: (-52, 14, 0), .8: (-52, 14, 0)}, C={.24: (-18, 0, 0), .36: (44, 0, 0), .8: (42, 0, 0)}, Y={.24: (0, 5, 0), .36: (0, -5, 0), .8: (0, -5, 0)}, PD={.36: (40, 0, 0), .8: (40, 0, 0)}, PE={.36: (-64, 0, 0), .8: (-64, 0, 0)})
    g("saca", .6, D={.16: (-206, 0, 20), .26: (-200, 0, 26), .4: (-70, -20, 0)}, C={.16: (-6, 24, 0), .4: (10, -22, 0)}, H={.16: (0, -16, 0)}, PE={.4: (-16, 0, 0)}, PD={.4: (14, 0, 0)}); g("guarda_espada", .7, D={.2: (-150, 0, 10), .42: (-206, 0, 22), .54: (-196, 0, 20)}, C={.42: (4, 22, 0)}, H={.42: (8, -20, 0)})
    g("reza", 1.6, D={.3: (-86, -40, 0), .8: (-90, -40, 0), 1.1: (-120, 10, 50), 1.35: (-90, 20, 70)}, E={.3: (-86, 40, 0), .8: (-90, 40, 0), 1.1: (-120, -10, -50), 1.35: (-90, -20, -70)}, H={.3: (24, 0, 0), .8: (26, 0, 0), 1.1: (-22, 0, 0), 1.35: (-18, 0, 0)}, Y={.8: (0, 1, 0), 1.1: (0, 3.4, 0), 1.35: (0, 3, 0)}, PD={1.1: (10, 0, 2)}, PE={1.1: (16, 0, -2)})
    g("abre_fecha", 1.4, D={.25: (-86, 80, 20), .85: (-90, 84, 24), 1.05: (-94, -24, 0), 1.2: (-94, -24, 0)}, E={.25: (-86, -80, -20), .85: (-90, -84, -24), 1.05: (-94, 24, 0), 1.2: (-94, 24, 0)}, C={.25: (-10, 0, 0), .85: (-14, 0, 0), 1.05: (12, 0, 0)}, Y={.85: (0, 2, 0)})
    g("canhao", 2.6, D={.2: (-92, -16, 0), 2.3: (-92, -16, 0)}, E={.2: (-92, 16, 0), 2.3: (-92, 16, 0)}, C={.2: (-6, 0, 0), .4: (8, 0, 0), 2.3: (8, 0, 0)}, PE={.2: (-20, 0, 0), 2.3: (-20, 0, 0)}, PD={.2: (24, 0, 0), 2.3: (24, 0, 0)})
    g("machado", .95, C={.3: (-26, 30, 0), .42: (44, -16, 0), .7: (42, -14, 0)}, D={.3: (-208, 0, 16), .42: (-48, -8, 0), .7: (-44, -8, 0)}, E={.3: (-60, 0, -40), .42: (30, 0, -50), .7: (28, 0, -46)}, PE={.42: (-40, 0, 0), .7: (-38, 0, 0)}, PD={.42: (34, 0, 0), .7: (32, 0, 0)}, Y={.3: (0, 4, 0), .42: (0, -3, 0), .7: (0, -3, 0)})
    g("machado_gira", 1.4, R={.2: (0, 50, 0), .55: (0, -330, 0), .56: (0, 30, 0), .7: (0, 0, 0)}, D={.2: (-80, 60, 50), .55: (-86, 0, 70), .7: (-94, -8, 0), 1.2: (-94, -8, 0)}, C={.7: (22, -26, 0), 1.2: (20, -24, 0)}, E={.7: (30, 0, -30), 1.2: (30, 0, -30)}, PE={.7: (-34, 0, 0), 1.2: (-32, 0, 0)}, PD={.7: (30, 0, 0), 1.2: (30, 0, 0)})
    g("espada_divina", 1.2, D={.4: (-176, 0, -4), .6: (-180, 0, -4), .7: (-34, 0, 0), 1: (-30, 0, 0)}, C={.4: (-12, 10, 0), .6: (-14, 10, 0), .7: (40, -10, 0), 1: (38, -10, 0)}, E={.4: (0, 0, -16), .7: (24, 0, -30)}, H={.4: (-14, 0, 0), .7: (-10, 0, 0)}, PE={.7: (-36, 0, 0), 1: (-34, 0, 0)}, PD={.7: (32, 0, 0), 1: (30, 0, 0)})
    g("orgulho", 1.7, D={.35: (0, 0, 24), .8: (-20, -60, 30), 1.4: (-20, -60, 30)}, E={.35: (0, 0, -24), .8: (-20, 60, -30), 1.4: (-20, 60, -30)}, C={.35: (-8, 0, 0), .8: (-14, 0, 0), 1.4: (-14, 0, 0)}, H={.35: (12, 0, 0), .8: (-14, 0, 0), 1.4: (-14, 0, 0)}, PD={.8: (0, 0, 8), 1.4: (0, 0, 8)}, PE={.8: (0, 0, -8), 1.4: (0, 0, -8)})
    g("salto", .9, Y={.1: (0, -4, 0), .25: (0, 2, 0)}, PD={.1: (-50, 0, 0), .25: (30, 0, 0), .6: (-60, 0, 0)}, PE={.1: (40, 0, 0), .25: (10, 0, 0), .6: (-40, 0, 0)}, D={.1: (40, 0, 10), .25: (-170, 0, 10), .6: (-190, 0, 0)}, E={.1: (40, 0, -10), .25: (-170, 0, -10), .6: (-190, 0, 0)}, C={.1: (30, 0, 0), .25: (-10, 0, 0), .6: (-20, 0, 0)})

    # passada do gigante: tira o balanço padrão do jogador (variable.tcos0) e põe um passo pesado, com calcanhar, quadril e ombro.
    # ciclo = 2 passos; o tempo casa com RITMO em gigante.js (0,7 s andando, 0,45 s correndo)
    def passada(nome, ciclo, perna, braco, inclina, quadril, sobe):
        w = f"q.life_time*{360 / ciclo:.2f}"; s = lambda a, d=0: f"math.sin({w}+{d})*{a}"; dois = f"math.abs(math.cos({w}))"
        gesto(nome, ciclo * 40, {
            "root": {"position": [s(quadril * .25), f"{dois}*{sobe}-{sobe * .7:.2f}", 0], "rotation": [0, 0, s(quadril * .3)]},
            "body": {"rotation": [f"{inclina}+{dois}*{inclina * .3:.2f}", s(quadril), s(-quadril * .4)]},
            "head": {"rotation": [f"-{inclina * .8:.2f}", s(-quadril), s(quadril * .3)]},
            "rightArm": {"rotation": [f"variable.tcos0+{s(-braco, -14)}-{inclina * .5:.2f}", 0, f"9+{s(3, 40)}"]},
            "leftArm": {"rotation": [f"-variable.tcos0+{s(braco, -14)}-{inclina * .5:.2f}", 0, f"-9+{s(3, 40)}"]},
            "rightLeg": {"rotation": [f"-variable.tcos0*1.4+{s(perna)}-math.max(0,math.cos({w}))*{perna * .35:.1f}", 0, 3]},
            "leftLeg": {"rotation": [f"variable.tcos0*1.4+{s(-perna)}-math.max(0,-math.cos({w}))*{perna * .35:.1f}", 0, -3]}}, True)
    passada("gig_anda", 1.4, 30, 22, 5, 7, 1.6); passada("gig_corre", .9, 52, 58, 17, 12, 3.4)
    gesto("gig_parado", 200, {"root": {"position": [0, "math.sin(q.life_time*70)*0.25", 0]}, "body": {"rotation": ["1+math.sin(q.life_time*70)*1.6", 0, 0]}, "head": {"rotation": ["math.sin(q.life_time*70+40)*-1.4", "math.sin(q.life_time*23)*4", 0]}, "rightArm": {"rotation": ["variable.tcos0", 0, "8+math.sin(q.life_time*70)*2.4"]}, "leftArm": {"rotation": ["-variable.tcos0", 0, "-8-math.sin(q.life_time*70)*2.4"]}, "rightLeg": {"rotation": ["-variable.tcos0*1.4", 0, 4]}, "leftLeg": {"rotation": ["variable.tcos0*1.4", 0, -4]}}, True)
    # despertar: encolhe, treme de força, estoura de peito aberto e fica de punho fechado
    treme_ = {round(.36 + i * .06, 2): (46 + (3 if i % 2 else -3), (4 if i % 2 else -4), 0) for i in range(6)}
    g("rasga", 2.3, C={.3: (44, 0, 0), **treme_, .82: (-30, 0, 0), 1.3: (-26, 0, 0), 1.7: (6, 0, 0)}, H={.3: (30, 0, 0), .7: (32, 0, 0), .84: (-42, 0, 0), 1.3: (-38, 0, 0), 1.7: (-6, 0, 0)}, D={.3: (-96, -58, 0), .7: (-100, -62, 0), .84: (-24, 0, 104), 1.3: (-30, 0, 98), 1.7: (-34, 0, 26)}, E={.3: (-96, 58, 0), .7: (-100, 62, 0), .84: (-24, 0, -104), 1.3: (-30, 0, -98), 1.7: (-34, 0, -26)}, Y={.3: (0, -5, 0), .7: (0, -5.4, 0), .84: (0, 3, 0), 1.0: (0, 0, 0)}, PD={.3: (-38, 0, 6), .7: (-38, 0, 6), .84: (0, 0, 13), 1.7: (0, 0, 10)}, PE={.3: (26, 0, -6), .7: (26, 0, -6), .84: (0, 0, -13), 1.7: (0, 0, -10)})
    g("braco_volta", 1.7, D={.12: (30, 0, 30), .4: (-20, 0, 60), .7: (-26, 0, 66), 1.0: (-70, -10, 20), 1.15: (-74, 20, 20), 1.3: (-70, -20, 20)}, C={.12: (14, -26, 0), .5: (6, -10, 0), 1.0: (4, 12, 0)}, H={.12: (10, 20, 0), .6: (16, 34, 0), 1.3: (22, 26, 0)}, E={.12: (-30, 40, 0), .6: (-60, 50, 0), .9: (0, 0, -8)})

def movimento(anim, S):
    M = {}; [M.update(x.MOVE) for x in (cab, arm, tra)]; feitas = set()
    for ident, L in M.items():
        n = ident.replace("nj7p.", ""); o = {}
        for osso, f, d in L:
            if f == "gira": o[osso] = {"rotation": [0, f"q.life_time*{d}", 0]}
            elif f == "gira_z": o[osso] = {"rotation": [0, 0, f"q.life_time*{d}"]}
            elif f == "pulsa": o[osso] = {"scale": f"1+{S(110, .05)}", "rotation": [0, 0, S(28, 6)]}
            elif f >= 8: o[osso] = {"scale": [f"1+{S(330 + d * 17, .1, d * 60)}", f"1+{S(420 + d * 23, .24, d * 80)}", 1], "rotation": [S(240, 6, d * 50), 0, S(210, 6, d * 70)]}
            else: a = f * (1 if d == 0 else .4); o[osso] = {"rotation": [f"{S(105, f * .55, -38 * d)}+math.min(q.modified_move_speed,1.2)*{a * 4:.1f}+(q.is_on_ground?0:{a * 2:.1f})", 0, S(76, f * .45, 40 * len(o) - 35 * d)]}
        if n.startswith("meliodas") and "roupa" not in n: o["cabo"] = {"scale": "q.is_item_name_any('slot.weapon.mainhand','nj7p:cabo_dragao')?0.001:1"}
        anim("mv." + n, o); feitas.add(n)
    if "meliodas" not in feitas: anim("mv.meliodas", {"cabo": {"scale": "q.is_item_name_any('slot.weapon.mainhand','nj7p:cabo_dragao')?0.001:1"}}); feitas.add("meliodas")
    return feitas

def gigante(grava, BP):
    d = json.load(open(HERE + "/jogador_base.json")); q = d["minecraft:entity"]; T = range(36)
    for n in T: q["component_groups"][f"nj7p:tamanho_{n}"] = {"minecraft:scale": {"value": round(2.9 / 1.8, 4) if n == 2 else 1 + n * .25}}
    for n in T: q["events"][f"nj7p:tamanho_{n}"] = {"remove": {"component_groups": [f"nj7p:tamanho_{x}" for x in T if x != n]}, "add": {"component_groups": [f"nj7p:tamanho_{n}"]}}
    grava(f"{BP}/entities/nj7p_jogador.json", d)
    for n, r, h in (("colosso", 36, 9.2), ("gigante", 20, 4.6), ("medio", 12, 2.6)): grava(f"{BP}/cameras/presets/nj7p_{n}.json", {"format_version": "1.21.90", "minecraft:camera_preset": {"identifier": "nj7p:" + n, "inherit_from": "minecraft:follow_orbit", "radius": r, "entity_offset": [0.0, h, 0.0], "view_offset": [0.0, 0.0]}})

def monta(G):
    grava, item, receita, acoplavel, anim, S, BP, vest = (G[k] for k in ("grava", "item", "receita", "acoplavel", "anim", "S", "BP", "vest")); print(cab.gera(), arm.gera(), tra.gera(), pod.gera(), sep="\n"); gestos(G["gesto"]); mv = movimento(anim, S); gigante(grava, BP); A = "animation.nj7p."; some = {"some": A + "some"}; fim = [{"some": "c.is_first_person"}]
    bases = ("diane", "gowther", "meliodas", "elizabeth", "escanor")
    for n, (nome, pr) in CABECAS.items():
        item("nj7p:" + n, "nj7p_" + n, nome, "epic" if n in bases else "rare", **vest(pr)); an, li = {**some}, []
        if n in mv: an["a"] = A + "mv." + n; li.append("a")
        if n in ("elizabeth_deusa", "meliodas_assalto", "meliodas_rei"): an.update({"w": "controller.animation.nj7p.asas", "abre": A + "asas_abrem", **{"w_" + k: A + "asas_" + k for k in ("chao", "paira", "plana", "mergulho")}}); li += ["w", "abre"]
        acoplavel("nj7p:" + n, "nj7p." + n, n, an, li + fim)
    anim("arma_mao3", {"pose": {"rotation": [52, 0, 0]}}); anim("arma_mao1", {"pose": {"rotation": [67.44, 32.89, -118.15], "scale": .5}}); anim("arco_mao3", {"pose": {"rotation": [84, 0, 0]}}); anim("arco_mao1", {"pose": {"rotation": [40, 40, -100], "scale": .46}}); anim("taca_mao3", {"pose": {"rotation": [76, 0, 0], "position": [0, 0, -1]}}); anim("taca_mao1", {"pose": {"rotation": [50, 30, -116], "scale": .8}})
    for n, nome in {**ARMAS, "taca": "§eTaça da Fonte da Juventude"}.items():
        pose = "arco" if n == "herritt" else "orbe" if n == "luz_deusa" else "taca" if n == "taca" else "arma"; an, li = {"m3": A + pose + "_mao3", "m1": A + pose + "_mao1"}, [{"m3": "!c.is_first_person"}, {"m1": "c.is_first_person"}]
        if n in mv: an["a"] = A + "mv." + n; li.insert(0, "a")
        acoplavel("nj7p:" + n, "nj7p." + n, n, an, li, False)
        if n == "taca": item("nj7p:taca", "nj7p_taca", nome, "epic", **{"minecraft:food": {"nutrition": 6, "saturation_modifier": 1.0, "can_always_eat": True}, "minecraft:use_animation": "drink", "minecraft:use_modifiers": {"use_duration": 1.6, "movement_modifier": .4}, "minecraft:interact_button": "Beber"})
        else: item("nj7p:" + n, "nj7p_" + n, nome, "rare", **{"minecraft:interact_button": "Usar poder", "minecraft:damage": {"gideon": 10, "rhitta": 11, "cabo_dragao": 9, "courechouse": 8}.get(n, 3), "minecraft:hand_equipped": True})
    for r, nome in ROUPAS.items():
        n = "roupa_" + r; item("nj7p:" + n, "nj7p_" + n, "§f" + nome, "rare", **{"minecraft:wearable": {"slot": "slot.armor.chest", "protection": 6}}); an, li = {**some}, []
        if n in mv: an["a"] = A + "mv." + n; li.append("a")
        acoplavel("nj7p:" + n, "nj7p." + n, n, an, li + fim, False); p = f"{G['RP']}/attachables/nj7p_{n}.json"; d = json.load(open(p)); d["minecraft:attachable"]["description"]["scripts"]["parent_setup"] = "v.chest_layer_visible=0.0;"; grava(p, d)
    for n, (pad, ch, ab) in RECEITAS.items(): receita(n, pad, ch, ab)
