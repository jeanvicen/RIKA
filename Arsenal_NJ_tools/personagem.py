"""Animações do jogador: deitado relaxando, deitado voando, selo do domínio, comando de ataque e invocação dos mísseis."""
from base import *
def s(v, a, f=0): return f"math.sin(q.life_time*{v}+{f})*{a}"
def tudo():
    A = {
     # de barriga pra cima: mãos atrás da cabeça, tornozelos cruzados e pé balançando
     "deitar": {"loop": True, "override_previous_animation": True, "bones": {
        "root": {"position": [0, f"2.2+{s(95, .35)}", -15], "rotation": [-90, 0, s(48, 1.2)]}, "waist": {"rotation": [f"16+{s(80, .8)}", 0, 0]}, "body": {"rotation": [0, 0, 0]},
        "head": {"rotation": [f"14+{s(60, 2)}", f"{s(37, 9)}", 0]}, "rightArm": {"position": [0, 0, 0], "rotation": [f"-196+{s(80, 1.5)}", 0, f"-38+{s(70, 1.5)}"]}, "leftArm": {"position": [0, 0, 0], "rotation": [f"-196+{s(80, 1.5)}", 0, f"38+{s(70, 1.5)}"]},
        "rightLeg": {"position": [0, 0, 0], "rotation": [f"-3+{s(80, .6)}", 0, 9]}, "leftLeg": {"position": [.6, 0, -1.5], "rotation": [f"-22+{s(120, 4)}", 0, -15]}, "cape": {"rotation": [0, 0, 0]}}},
     # de bruços, olhando pra frente e segurando a borda; pernas batendo de leve com o vento
     "voar": {"loop": True, "override_previous_animation": True, "bones": {
        "root": {"position": [0, f"2.4+{s(110, .4)}", 15], "rotation": [90, 0, s(75, 2.4)]}, "waist": {"rotation": [f"-15+{s(85, 1)}", 0, 0]}, "body": {"rotation": [0, 0, 0]}, "head": {"rotation": [f"-58+{s(60, 2)}", s(41, 5), 0]},
        "rightArm": {"position": [0, 0, 0], "rotation": [f"-152+{s(90, 2)}", 0, f"-24+{s(70, 2)}"]}, "leftArm": {"position": [0, 0, 0], "rotation": [f"-152+{s(90, 2, 60)}", 0, f"24+{s(70, 2)}"]},
        "rightLeg": {"position": [0, 0, 0], "rotation": [f"8+{s(230, 9)}", 0, 5]}, "leftLeg": {"position": [0, 0, 0], "rotation": [f"8-{s(230, 9)}", 0, -5]}, "cape": {"rotation": [f"14+{s(300, 6)}", 0, 0]}}},
     # selo de mãos: recolhe, junta, flutua e abre os braços
     "selo": {"animation_length": 3.2, "loop": "hold_on_last_frame", "override_previous_animation": True, "bones": {
        "root": {"position": {"0": [0, 0, 0], "0.8": [0, 0, 0], "1.7": [0, 5, 0], "2.2": [0, 4, 0], "3.2": [0, 0, 0]}, "rotation": {"0": [0, 0, 0]}}, "waist": {"rotation": {"0": [0, 0, 0], "0.5": [12, 0, 0], "1.7": [-10, 0, 0], "3.2": [0, 0, 0]}}, "body": {"rotation": {"0": [0, 0, 0]}},
        "head": {"rotation": {"0": [0, 0, 0], "0.5": [28, 0, 0], "1.5": [22, 0, 0], "1.8": [-14, 0, 0], "3.2": [0, 0, 0]}},
        "rightArm": {"rotation": {"0": [0, 0, 0], "0.4": [-60, -50, 0], "0.6": [-78, -42, 0], "1.5": [-84, -40, 0], "1.75": [-70, 40, 46], "2.6": [-40, 20, 72], "3.2": [0, 0, 6]}}, "leftArm": {"rotation": {"0": [0, 0, 0], "0.4": [-60, 50, 0], "0.6": [-78, 42, 0], "1.5": [-84, 40, 0], "1.75": [-70, -40, -46], "2.6": [-40, -20, -72], "3.2": [0, 0, -6]}},
        "rightLeg": {"rotation": {"0": [0, 0, 0], "1.7": [10, 0, 4], "3.2": [0, 0, 0]}}, "leftLeg": {"rotation": {"0": [0, 0, 0], "1.7": [-18, 0, -4], "3.2": [0, 0, 0]}}}},
     "comando": {"animation_length": .55, "override_previous_animation": True, "bones": {"rightArm": {"rotation": {"0": [-60, -20, 0], "0.1": ["-96+q.target_x_rotation", "q.target_y_rotation", 0], "0.35": ["-88+q.target_x_rotation", "q.target_y_rotation", 0], "0.55": [0, 0, 0]}}}},
     "chuva": {"animation_length": 1.5, "override_previous_animation": True, "bones": {"rightArm": {"rotation": {"0": [0, 0, 0], "0.35": [-178, 0, -8], "0.95": [-182, 0, -6], "1.12": [-38, -10, 0], "1.5": [0, 0, 0]}}, "leftArm": {"rotation": {"0": [0, 0, 0], "0.35": [22, 0, -28], "1.1": [30, 0, -34], "1.5": [0, 0, 0]}}, "head": {"rotation": {"0": [0, 0, 0], "0.35": [-42, 0, 0], "0.95": [-46, 0, 0], "1.15": [14, 0, 0], "1.5": [0, 0, 0]}}}}}
    grava(RP + f"/animations/{NS}_jogador.animation.json", {"format_version": "1.8.0", "animations": {f"animation.{NS}.{k}": v for k, v in A.items()}})
