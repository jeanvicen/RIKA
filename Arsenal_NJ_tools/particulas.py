"""Partículas próprias (cor vem do script em variable.cor) e névoa do domínio."""
from base import *
import numpy as np, arte
from PIL import Image, ImageDraw, ImageFilter
CELS = "brilho estrela fumaca anel faisca caco neve runa raio bolha nuvem pena redemoinho risco lua losango".split()
def atlas():
    A = np.zeros((256, 256, 4)); y, x = np.mgrid[0:64, 0:64] / 31.5 - 1; r = np.hypot(x, y); t = np.arctan2(y, x); n = arte.ruido(64, 3, 5); C = lambda v: np.clip(v, 0, 1)
    def des(f, blur=1.2):
        im = Image.new("L", (256, 256), 0); f(ImageDraw.Draw(im)); k = im.resize((64, 64), Image.LANCZOS); return C(np.asarray(k, float) / 255 + np.asarray(k.filter(ImageFilter.GaussianBlur(blur * 2)), float) / 255 * .6)
    m = {"brilho": C(1 - r) ** 1.7, "estrela": C(np.exp(-abs(x) * 14) * C(1 - abs(y)) + np.exp(-abs(y) * 14) * C(1 - abs(x)) + np.exp(-r * r * 22)), "fumaca": C((1 - r) * 1.7 - (n - .35) * 1.5) , "anel": np.exp(-((r - .82) / .07) ** 2) + .35 * C(r / .82) ** 3 * (r < .82),
         "faisca": C(1 - abs(x) * 7) * C(1 - abs(y)) ** .6, "redemoinho": C(np.sin(t * 3 + r * 11) * 1.4) * C(1 - r) * C(r * 4), "risco": C(1 - abs(y) * 16) * C(1 - abs(x)) ** .7, "nuvem": C((1.05 - r) * 1.4 - (n - .4) * .9),
         "caco": des(lambda d: d.polygon([(128, 20), (190, 110), (150, 236), (76, 170), (60, 80)], fill=255), .4), "neve": des(lambda d: [d.line([(128 - 110 * math.cos(a), 128 - 110 * math.sin(a)), (128 + 110 * math.cos(a), 128 + 110 * math.sin(a))], fill=255, width=13) for a in (0, 1.047, 2.094)]),
         "runa": des(lambda d: (d.ellipse([20, 20, 236, 236], outline=255, width=9), d.polygon([(128, 34), (210, 176), (46, 176)], outline=255, width=9), d.line([(128, 60), (128, 200)], fill=255, width=9))), "raio": des(lambda d: d.line([(140, 0), (96, 70), (158, 96), (88, 166), (150, 184), (110, 256)], fill=255, width=15), 2),
         "bolha": C(np.exp(-((r - .7) / .09) ** 2) + .25 * (r < .7) + np.exp(-((x + .28) ** 2 + (y + .3) ** 2) * 60)), "pena": des(lambda d: (d.polygon([(128, 12), (178, 90), (150, 210), (128, 244), (106, 210), (78, 90)], fill=230), d.line([(128, 20), (128, 250)], fill=90, width=6)), .5),
         "lua": des(lambda d: (d.ellipse([30, 30, 226, 226], fill=255), d.ellipse([86, 14, 256, 184], fill=0))), "losango": des(lambda d: d.polygon([(128, 10), (196, 128), (128, 246), (60, 128)], fill=255))}
    for i, k in enumerate(CELS): yy, xx = divmod(i, 4); A[yy * 64:yy * 64 + 64, xx * 64:xx * 64 + 64] = np.dstack([np.full((64, 64, 3), 255.), C(m[k]) * 255])
    return Image.fromarray(A.astype("uint8"), "RGBA")
def bola_fogo():
    """flipbook 4x4 de explosão: núcleo branco → laranja → brasa → fumaça"""
    N = 96; A = np.zeros((N * 4, N * 4, 4)); y, x = np.mgrid[0:N, 0:N] / (N / 2 - .5) - 1; r = np.hypot(x, y); a = np.asarray(Image.fromarray((arte.ruido(128, 5, 5) * 255).astype("uint8")), float) / 255; b = np.asarray(Image.fromarray((arte.ruido(128, 8, 5) * 255).astype("uint8")), float) / 255
    for f in range(16):
        q = f / 15; R = .34 + .58 * q ** .45; n = a[f * 2:f * 2 + N, 8:8 + N] * .6 + b[8:8 + N, 30 - f:30 - f + N] * .4; d = np.clip((R - r) / .3 + (n - .5) * (1.6 + q), 0, 1); calor = np.clip((R - r) / R * 1.5 + (n - .45) * 1.7 + .55 - q * 1.75, 0, 1)
        c = np.dstack([np.clip(45 + 400 * calor, 0, 255), np.clip(38 + 470 * (calor - .28), 34, 255), np.clip(36 + 620 * (calor - .62), 34, 255)]); yy, xx = divmod(f, 4)
        A[yy * N:yy * N + N, xx * N:xx * N + N] = np.dstack([c, 255 * np.clip(d * 1.5, 0, 1) * (1 - np.clip((q - .55) / .45, 0, 1) ** 1.3) * (r < .97)])
    return Image.fromarray(A.astype("uint8"), "RGBA")
COR = ["variable.cor.r", "variable.cor.g", "variable.cor.b"]
def part(n, cel, vida, tam, qtd=1, forma=None, vel=0, drag=0, grav=None, mat="add", cor=None, alfa="1-variable.particle_age/variable.particle_lifetime", face="rotate_xyz", giro=None, colide=False, tex="particulas", flip=None, dur=None, taxa=None, tamvar=None, dir_=None):
    cor = list(cor or COR); c = {}
    c["minecraft:emitter_rate_instant" if not taxa else "minecraft:emitter_rate_steady"] = {"num_particles": qtd} if not taxa else {"spawn_rate": taxa, "max_particles": 120}
    c["minecraft:emitter_lifetime_once"] = {"active_time": dur or .05}
    f = dict(forma or {"minecraft:emitter_shape_point": {}}); k = list(f)[0]; f[k] = {**f[k], **({"direction": dir_} if dir_ else {})}; c.update(f)
    c["minecraft:particle_lifetime_expression"] = {"max_lifetime": vida}; c["minecraft:particle_initial_speed"] = vel
    dy = {}
    if grav: dy["linear_acceleration"] = grav
    if drag: dy["linear_drag_coefficient"] = drag
    if dy or vel: c["minecraft:particle_motion_dynamic"] = dy
    if giro: c["minecraft:particle_initial_spin"] = {"rotation": "math.random(0,360)", "rotation_rate": giro}
    if colide: c["minecraft:particle_motion_collision"] = {"collision_drag": 5, "coefficient_of_restitution": .35, "collision_radius": .06}
    tm = tam if isinstance(tam, list) else [tam, tam]
    if flip: fr = "math.floor(math.min(15,16*variable.particle_age/variable.particle_lifetime))"; uv = {"texture_width": 384, "texture_height": 384, "uv": [f"math.mod({fr},4)*96", f"math.floor({fr}/4)*96"], "uv_size": [96, 96]}
    else: i = CELS.index(cel); uv = {"texture_width": 256, "texture_height": 256, "uv": [i % 4 * 64, i // 4 * 64], "uv_size": [64, 64]}
    bb = {"size": tm, "facing_camera_mode": face, "uv": uv}
    if face.startswith("direction") or face == "lookat_direction": bb["direction"] = {"mode": "derive_from_velocity", "min_speed_threshold": .01}
    c["minecraft:particle_appearance_billboard"] = bb; c["minecraft:particle_appearance_tinting"] = {"color": cor + [alfa]}
    grava(RP + f"/particles/{NS}_{n}.particle.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"{NS}:{n}", "basic_render_parameters": {"material": {"add": "particles_add", "blend": "particles_blend", "alpha": "particles_alpha"}[mat], "texture": f"textures/particle/{NS}/{tex}"}}, "components": c}})
def esfera(R, sup=False, d=None): return {"minecraft:emitter_shape_sphere": {"radius": R, "surface_only": sup, **({"direction": d} if d else {"direction": "outwards"})}}
def disco(R, sup=True): return {"minecraft:emitter_shape_disc": {"radius": R, "plane_normal": [0, 1, 0], "surface_only": sup, "direction": "outwards"}}
I, V = "variable.particle_age", "variable.particle_lifetime"; Q = f"({I}/{V})"; TAM = "variable.tam"
def tudo():
    img(RP + f"/textures/particle/{NS}/particulas.png", atlas()); img(RP + f"/textures/particle/{NS}/fogo.png", bola_fogo()); B = [1, 1, 1]
    # impactos
    part("clarao", "brilho", .16, f"{TAM}*(0.7+0.9*{Q})", alfa=f"1.1-{Q}")
    part("estrela", "estrela", .22, f"{TAM}*(1.2-{Q})", giro=90)
    part("faiscas", "faisca", "math.random(0.3,0.75)", ["0.05*variable.tam", f"0.32*variable.tam*(1-{Q}*0.6)"], 16, esfera(.15), "math.random(5,13)*variable.tam", 1.6, [0, -14, 0], face="direction_y", colide=True)
    part("fogo", None, "math.random(0.5,0.85)", f"{TAM}*math.random(0.5,0.75)*(0.75+0.5*{Q})", 7, esfera(f"{TAM}*0.42"), f"{TAM}*0.9", 2.2, [0, 1.4, 0], "blend", B, "1", tex="fogo", flip=True, giro="math.random(-25,25)")
    part("fumaca", "fumaca", "math.random(1.4,2.6)", f"{TAM}*(0.35+0.75*{Q})", 8, esfera(f"{TAM}*0.4"), f"{TAM}*0.7", 1.3, [0, 1.1, 0], "blend", ["0.2+variable.particle_random_3*0.1"] * 3, f"0.62*(1-{Q})*math.min(1,{I}*7)", giro="math.random(-30,30)")
    part("onda", "anel", .55, f"{TAM}*(0.25+1.6*math.pow({Q},0.6))", alfa=f"(1-{Q})*0.95", face="emitter_transform_xz")
    part("anel", "anel", .35, f"{TAM}*(0.2+1.1*math.pow({Q},0.6))", alfa=f"1-{Q}")
    part("poeira", "nuvem", "math.random(0.7,1.3)", f"{TAM}*(0.12+0.26*{Q})", 18, disco(f"{TAM}*0.4"), f"{TAM}*2.6", 3, [0, .6, 0], "blend", [.62, .56, .48], f"0.55*(1-{Q})", giro="math.random(-40,40)")
    part("brasas", "brilho", "math.random(0.9,2.2)", f"0.07*variable.tam*(1-{Q}*0.7)", 18, esfera(f"{TAM}*0.4"), f"{TAM}*math.random(1.2,3.2)", 1, [0, -3.2, 0], cor=[1, "0.65-0.4*" + Q, "0.2-0.2*" + Q], colide=True)
    part("destrocos", "caco", "math.random(0.8,1.5)", "math.random(0.07,0.2)*variable.tam", 12, esfera(.3), f"math.random(5,10)*math.sqrt({TAM})", .3, [0, -17, 0], "alpha", [.2, .19, .21], "1", giro="math.random(-600,600)", colide=True)
    part("cogumelo", None, "math.random(0.9,1.4)", f"{TAM}*(0.5+0.35*{Q})", 5, {"minecraft:emitter_shape_box": {"half_dimensions": [.3, .3, .3], "direction": [0, 1, 0]}}, f"{TAM}*math.random(1.4,2.6)", 1.7, None, "blend", B, "1", tex="fogo", flip=True, giro="math.random(-30,30)")
    part("energia", "redemoinho", .4, f"{TAM}*(1.1-0.8*{Q})", giro=700); part("cristais", "caco", "math.random(0.5,1)", "math.random(0.08,0.18)*variable.tam", 14, esfera(.2), "math.random(4,8)*variable.tam", 1, [0, -11, 0], giro="math.random(-500,500)", colide=True)
    part("neve", "neve", "math.random(0.8,1.6)", "math.random(0.09,0.18)*variable.tam", 14, esfera(f"{TAM}*0.4"), "variable.tam*1.4", 1.6, [0, -1.6, 0], giro="math.random(-120,120)")
    part("raio", "raio", "math.random(0.08,0.24)", [f"{TAM}*0.35", f"{TAM}*0.8"], 6, esfera(f"{TAM}*0.45"), 0, alfa="math.mod(math.floor(variable.particle_age*50),2)", giro=0)
    part("bolhas", "bolha", "math.random(0.7,1.5)", "math.random(0.1,0.26)*variable.tam", 14, esfera(f"{TAM}*0.45"), "variable.tam", 1.4, [0, 1.6, 0], mat="blend")
    part("implosao", "faisca", .38, ["0.05*variable.tam", "0.4*variable.tam"], 22, esfera(f"{TAM}*0.95", True, "inwards"), f"{TAM}*2.4", 0, face="direction_y", alfa=f"math.min(1,{Q}*3)")
    part("buraco", "brilho", .55, f"{TAM}*0.75*math.sin({Q}*180)", mat="blend", cor=[0, 0, 0], alfa="1"); part("runas", "runa", "math.random(0.6,1.2)", f"0.22*variable.tam*math.sin({Q}*180)", 7, esfera(f"{TAM}*0.7", True), "0.5", 0, [0, 1.2, 0], giro="math.random(-60,60)")
    part("coluna", "faisca", .6, [f"{TAM}*0.3*(1-{Q})", 16], face="rotate_y", alfa=f"1-{Q}")
    # armas flutuando / feixe
    part("aura", "brilho", "math.random(0.6,1.3)", f"math.random(0.03,0.075)*(1-{Q}*0.5)", 9, {"minecraft:emitter_shape_disc": {"radius": 2.9, "plane_normal": [0, 1, 0], "surface_only": True, "direction": [0, 1, 0]}}, "math.random(0.2,0.9)", 0, [0, .5, 0], alfa=f"math.sin({Q}*180)")
    part("mira", "losango", .16, f"{TAM}", alfa=".85")
    # travesseiro
    part("magia", "estrela", "math.random(0.8,1.7)", f"math.random(0.07,0.17)*math.sin({Q}*180)", 3, {"minecraft:emitter_shape_box": {"half_dimensions": [1, .35, 1], "direction": "outwards"}}, .25, .5, [0, -.35, 0], giro="math.random(-90,90)")
    part("nuvenzinha", "nuvem", "math.random(0.7,1.3)", f"0.18+0.3*{Q}", 2, {"minecraft:emitter_shape_box": {"half_dimensions": [.7, .1, .8], "direction": [0, -1, 0]}}, .5, 1, None, "blend", [.94, .97, 1], f"0.5*(1-{Q})", giro="math.random(-20,20)")
    part("vento", "risco", "math.random(0.35,0.6)", ["math.random(0.7,1.5)", .05], 4, {"minecraft:emitter_shape_box": {"half_dimensions": [1.7, 1.2, 1.7], "direction": ["variable.dir.x", "variable.dir.y", "variable.dir.z"]}}, 9, .4, cor=[.8, .94, 1], alfa=f"0.55*math.sin({Q}*180)", face="direction_x")
    part("lua", "lua", 1.1, f"0.4*math.sin({Q}*180)", 1, None, .6, 0, [0, .4, 0], cor=[1, .88, .5])
    # domínio
    part("cinza", "brilho", "math.random(3,6)", "math.random(0.03,0.09)", 26, {"minecraft:emitter_shape_box": {"half_dimensions": [18, 7, 18], "direction": [0, 1, 0]}}, "math.random(0.2,0.8)", 0, [0, .1, 0], alfa=f"math.sin({Q}*180)")
    part("ruptura", "risco", "math.random(0.4,0.9)", ["math.random(1,3.5)", .07], 34, esfera(1.5), "math.random(12,26)", .5, face="direction_x")
    part("rajada", "faisca", "math.random(0.12,0.3)", [.07, "math.random(0.5,1.3)"], 26, esfera(1.1), "math.random(6,18)", .4, [0, -7, 0], face="direction_y")
    part("pluma", "pena", "math.random(1.4,2.6)", "math.random(0.1,0.2)", 5, esfera(.8), .8, 1, [0, -1, 0], giro="math.random(-120,120)", mat="blend")
    grava(RP + "/fogs/dominio.json", {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": f"{NS}:dominio"}, "distance": {"air": {"fog_start": 110, "fog_end": 220, "fog_color": "#0A0720", "render_distance_type": "fixed"}}}})
