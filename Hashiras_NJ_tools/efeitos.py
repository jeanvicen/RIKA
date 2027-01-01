"""Tudo que brilha, voa, pinga e cai: partículas, magias do Anjo e do Véu, sangue, pedaços e o urso."""
from arte import *; from trajes import LEAO, PLEAO, DOURO
import trajes, glob, copy, colorsys
TOM = dict(anjo=(1, .93, .66), veu=(.84, .7, 1), veu2=(1, .66, .7), sangue=(.5, .02, .03))
RAMPA = dict(anjo=["8a6a2c", "d9ad52", "ffe6a0", "fff8e2", "ffffff"], veu=["3c2266", "7446a8", "b98be6", "e6cdfb", "ffffff"], oni=["0e0208", "3c040c", "8d0b18", "d41f2a", "ff7a5c"])
def rampa(im, cores):
    a = im.astype(float); l = (a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11) / 255; p = np.linspace(0, 1, len(cores)); cs = np.array([cor(c)[:3] for c in cores]); o = a.copy()
    for i in range(3): o[..., i] = np.interp(np.clip(l * 1.08, 0, 1), p, cs[:, i])
    return o
CLONES = dict(anjo=["corte", "risco", "onda", "coluna_luz", "cupula_petalas", "orbita", "fenda", "tornado", "flor_escudo", "mao_gigante"], veu=["corte", "risco", "onda", "casulo", "parede", "flor_gigante", "mao_gigante", "cupula_petalas", "orbita", "fenda", "foice_voa", "tornado", "tentaculo"], oni=["selo", "onda", "tentaculo", "tornado", "mao_gigante", "fenda", "flor_gigante", "foice_voa", "cupula_petalas"])
ENT = lambda n, tex, geo, an: {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"{NS}:{n}", "materials": {"default": "entity_emissive_alpha"}, "textures": {"default": tex}, "geometry": {"default": f"geometry.{NS}.{geo}"}, "animations": {f"a{i}": x for i, x in enumerate(an)}, "scripts": {"animate": [f"a{i}" for i in range(len(an))], "scale": f"q.property('{NS}:some')?0.001:q.property('{NS}:escala')"}, "render_controllers": [f"controller.render.{NS}.simples"]}}}

# ---------- partículas ----------
def sprites():
    """8 casas de 32: pena, retalho, gota, estrela, respingo, farpa, fumaça, anel"""
    im = np.zeros((64, 256, 4)); y, x = np.mgrid[0:32, 0:32] / 31 * 2 - 1
    def casa(i, m, c): im[:32, i * 32:i * 32 + 32] = np.concatenate([np.ones((32, 32, 3)) * 255 * np.clip(c, 0, 1)[..., None], (np.clip(m, 0, 1) * 255)[..., None]], -1)
    u = (x + y) * .707; v = (x - y) * .707; w = .34 * np.sqrt(np.clip(1 - (u / .95) ** 2, 0, 1)) * (1 - .35 * u); casa(0, np.where((abs(v) < w) & ((np.sin(u * 34 + abs(v) * 20) > -.82) | (abs(v) < w * .6)), 1, 0), np.where(abs(v) < .05, .78, 1 - abs(v) * .5))
    f = .28 * np.sin(u * 4); casa(1, np.where((abs(v - f) < .26) & (abs(u) < .9), .95, 0), .78 + .22 * np.cos((v - f) * 9))
    r = np.hypot(x, y); g = np.hypot(x, np.where(y < 0, y * .62, y * 1.1) - .1); casa(2, (g < .55) * 1., 1 - .45 * (g > .35) + .0 * x); casa(3, np.clip(1.15 - 2.4 * np.abs(x * y) ** .5 - r * .55, 0, 1) ** 1.2, np.ones_like(x))
    n = ruido(32, 32, "resp", 5); casa(4, ((r + (n - .5) * .9) < .55) * 1., .7 + .3 * n); casa(5, (abs(v) < .1 * (1 - abs(u))) * 1. * (abs(u) < .97), np.ones_like(x)); casa(6, np.clip(1 - r, 0, 1) * (.4 + .6 * n), np.ones_like(x)); casa(7, np.clip(1 - abs(r - .75) * 9, 0, 1), np.ones_like(x)); return np.clip(im, 0, 255).astype(np.uint8)
def particulas(rp):
    Image.fromarray(sprites()).save(f"{rp}/textures/{NS}/p_hashiras.png"); tx = f"textures/{NS}/p_hashiras"; feitas = []
    for k, c, casa in (("anjo", TOM["anjo"], 0), ("veu", TOM["veu"], 1)):
        for b in ("rio", "esfera", "muralha", "subida", "fagulha", "clarao", "sopro"):
            o = json.load(open(f"{rp}/particles/{NS}_{b}_neve.json")); e = o["particle_effect"]; e["description"]["identifier"] = f"{NS}:{b}_{k}"; q = e["components"]; q["minecraft:particle_appearance_tinting"]["color"] = [*c, 1]
            if b in ("rio", "esfera", "muralha", "subida"):
                e["description"]["basic_render_parameters"] = {"material": "particles_blend", "texture": tx}; bb = q["minecraft:particle_appearance_billboard"]; bb["uv"] = {"texture_width": 256, "texture_height": 64, "uv": [casa * 32, 0], "uv_size": [32, 32]}; bb["size"] = [f"1.25*({z})" for z in bb["size"]]
                if k == "veu": q["minecraft:particle_appearance_tinting"]["color"] = ["0.98-v.particle_random_4*0.42", "0.62+v.particle_random_4*0.16", "0.78+v.particle_random_4*0.22", 1]
                else: q["minecraft:particle_appearance_tinting"]["color"] = [1, "0.9+v.particle_random_4*0.1", "0.66+v.particle_random_4*0.34", 1]
            gravar(rp, f"particles/{NS}_{b}_{k}.json", o); feitas.append(f"{b}_{k}")
    def part(nome, comp, mat="particles_alpha"): gravar(rp, f"particles/{NS}_{nome}.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"{NS}:{nome}", "basic_render_parameters": {"material": mat, "texture": tx}}, "components": comp}}); feitas.append(nome)
    uv = lambda i: {"texture_width": 256, "texture_height": 64, "uv": [i * 32, 0], "uv_size": [32, 32]}; once = {"minecraft:emitter_lifetime_once": {"active_time": .1}}; VER = {"color": ["0.34+v.particle_random_4*0.3", 0.01, 0.02, 1]}
    cai = lambda vel, g=-15: {"minecraft:particle_initial_speed": vel, "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, g, 0], "linear_drag_coefficient": .5}, "minecraft:particle_motion_collision": {"collision_radius": .03, "coefficient_of_restitution": 0, "collision_drag": 50}}
    part("sangue", {**once, "minecraft:emitter_rate_instant": {"num_particles": 26}, "minecraft:emitter_shape_sphere": {"radius": .15, "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.9,2.6)"}, "minecraft:particle_appearance_billboard": {"size": ["0.03+v.particle_random_1*0.06", "0.04+v.particle_random_1*0.08"], "facing_camera_mode": "lookat_xyz", "uv": uv(2)}, **cai("math.random(1.5,6)"), "minecraft:particle_appearance_tinting": VER, "minecraft:particle_appearance_lighting": {}})
    part("sangue_jorro", {**once, "minecraft:emitter_rate_instant": {"num_particles": 46}, "minecraft:emitter_shape_point": {"direction": ["math.random(-0.35,0.35)+v.dx", "math.random(0.4,1)+v.dy", "math.random(-0.35,0.35)+v.dz"]}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.8,2.4)"}, "minecraft:particle_appearance_billboard": {"size": ["0.035+v.particle_random_1*0.07", "0.05+v.particle_random_1*0.1"], "facing_camera_mode": "lookat_xyz", "uv": uv(2)}, **cai("math.random(2,8)"), "minecraft:particle_appearance_tinting": VER, "minecraft:particle_appearance_lighting": {}})
    part("sangue_pinga", {**once, "minecraft:emitter_rate_instant": {"num_particles": 4}, "minecraft:emitter_shape_sphere": {"radius": .16, "direction": [0, -1, 0]}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1,2.4)"}, "minecraft:particle_appearance_billboard": {"size": ["0.03+v.particle_random_1*0.03", "0.05+v.particle_random_1*0.04"], "facing_camera_mode": "lookat_y", "uv": uv(2)}, **cai("math.random(0.1,0.6)"), "minecraft:particle_appearance_tinting": VER, "minecraft:particle_appearance_lighting": {}})
    part("sangue_mancha", {**once, "minecraft:emitter_rate_instant": {"num_particles": 5}, "minecraft:emitter_shape_disc": {"radius": .55, "direction": "outwards", "plane_normal": "y"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(7,13)"}, "minecraft:particle_initial_speed": 0, "minecraft:particle_appearance_billboard": {"size": ["(0.16+v.particle_random_1*0.34)*math.min(1,v.particle_age*5)*math.clamp((v.particle_lifetime-v.particle_age)*0.5,0,1)"] * 2, "facing_camera_mode": "emitter_transform_xz", "uv": uv(4)}, "minecraft:particle_appearance_tinting": {"color": ["0.24+v.particle_random_4*0.16", 0, 0.01, 1]}, "minecraft:particle_appearance_lighting": {}})
    part("cinza_oni", {**once, "minecraft:emitter_rate_instant": {"num_particles": 44}, "minecraft:emitter_shape_box": {"half_dimensions": [.4, .9, .4], "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1,3)"}, "minecraft:particle_initial_speed": "math.random(0.1,0.8)", "minecraft:particle_motion_dynamic": {"linear_acceleration": ["math.sin(v.particle_age*200+v.particle_random_1*360)*0.8", "0.5+v.particle_random_2*1.1", 0]}, "minecraft:particle_appearance_billboard": {"size": ["(0.05+v.particle_random_1*0.1)*(1-v.particle_age/v.particle_lifetime)"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv(5)}, "minecraft:particle_appearance_tinting": {"color": {"interpolant": "v.particle_age/v.particle_lifetime", "gradient": {"0.0": "#FFFF7A2A", "0.35": "#FF5A1E1E", "1.0": "#FF1A1618"}}}})
    part("regenera", {**once, "minecraft:emitter_rate_instant": {"num_particles": 30}, "minecraft:emitter_shape_sphere": {"radius": .9, "direction": "inwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.3,0.6)"}, "minecraft:particle_initial_speed": 1.6, "minecraft:particle_motion_dynamic": {}, "minecraft:particle_appearance_billboard": {"size": ["(0.04+v.particle_random_1*0.07)"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv(5)}, "minecraft:particle_appearance_tinting": {"color": ["0.8+v.particle_random_2*0.2", "v.particle_random_3*0.16", "v.particle_random_3*0.2", 1]}})
    part("penas", {**once, "minecraft:emitter_rate_instant": {"num_particles": 12}, "minecraft:emitter_shape_sphere": {"radius": .7, "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.4,3)"}, "minecraft:particle_initial_speed": "math.random(0.4,2.2)", "minecraft:particle_initial_spin": {"rotation": "math.random(0,360)", "rotation_rate": "math.random(-120,120)"}, "minecraft:particle_motion_dynamic": {"linear_acceleration": ["math.sin(v.particle_age*220+v.particle_random_1*360)*2", -1.1, "math.cos(v.particle_age*180+v.particle_random_2*360)*2"], "linear_drag_coefficient": 1.4}, "minecraft:particle_appearance_billboard": {"size": ["0.1+v.particle_random_1*0.1"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv(0)}, "minecraft:particle_appearance_tinting": {"color": [1, .97, "0.84+v.particle_random_3*0.16", 1]}})
    part("retalhos", {**once, "minecraft:emitter_rate_instant": {"num_particles": 12}, "minecraft:emitter_shape_sphere": {"radius": .7, "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(1.2,2.6)"}, "minecraft:particle_initial_speed": "math.random(0.4,2.6)", "minecraft:particle_initial_spin": {"rotation": "math.random(0,360)", "rotation_rate": "math.random(-220,220)"}, "minecraft:particle_motion_dynamic": {"linear_acceleration": ["math.sin(v.particle_age*260+v.particle_random_1*360)*3", -.8, "math.cos(v.particle_age*210+v.particle_random_2*360)*3"], "linear_drag_coefficient": 1.5}, "minecraft:particle_appearance_billboard": {"size": ["0.1+v.particle_random_1*0.12"] * 2, "facing_camera_mode": "rotate_xyz", "uv": uv(1)}, "minecraft:particle_appearance_tinting": {"color": ["0.98-v.particle_random_4*0.42", "0.62+v.particle_random_4*0.16", "0.78+v.particle_random_4*0.22", 1]}})
    part("estrelas_anjo", {**once, "minecraft:emitter_rate_instant": {"num_particles": 16}, "minecraft:emitter_shape_sphere": {"radius": 1, "direction": "outwards"}, "minecraft:particle_lifetime_expression": {"max_lifetime": "math.random(0.4,1.1)"}, "minecraft:particle_initial_speed": "math.random(0.2,2)", "minecraft:particle_motion_dynamic": {"linear_drag_coefficient": 2}, "minecraft:particle_appearance_billboard": {"size": ["(0.12+v.particle_random_1*0.24)*math.sin(v.particle_age/v.particle_lifetime*180)"] * 2, "facing_camera_mode": "lookat_xyz", "uv": uv(3)}, "minecraft:particle_appearance_tinting": {"color": [1, .92, .6, 1]}}, "particles_add")
    return feitas

# ---------- modelos de luz e de pano ----------
LUZ = lambda im, a=70: brilho(im, a)
def nova(at, nome, mira=False): g = Geo(at, nome, (16, 16, 2)); g.osso("raiz", None, (0, 12, 0) if mira else (0, 0, 0)); g.mira = mira; return g
def plano(g, osso, c, t, im, eixo="up", rot=None, piv=None):
    """folha fina de dois lados"""
    x, y, z = c; w, h = t
    if eixo == "up": g.cubo(osso, (x - w / 2, y, z - h / 2), (w, .02, h), {"up": im, "down": im}, rot=rot, piv=piv)
    elif eixo == "norte": g.cubo(osso, (x - w / 2, y, z), (w, h, .02), {"north": im, "south": im[:, ::-1]}, rot=rot, piv=piv)
    else: g.cubo(osso, (x, y, z - w / 2), (.02, h, w), {"east": im, "west": im[:, ::-1]}, rot=rot, piv=piv)
def circulo(n, k):
    """selo no chão: anéis, runas e a marca de cada um"""
    im = np.zeros((n, n, 4)); y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; r = np.hypot(x, y) / (n / 2); a = np.arctan2(y, x); A, B, C = (("ffe9a8", "fff8de", "e0b050") if k == "anjo" else ("d9b3ff", "ffe3f2", "9a62d6")); p = lambda m, c: im.__setitem__(m, cor(c, 60))
    for q, e, c in ((.97, .018, A), (.9, .012, C), (.7, .014, A), (.4, .016, B)): p(abs(r - q) < e, c)
    f = 12 if k == "anjo" else 8; p((abs(r - .8) < .055) & (np.sin(a * f * 3) * np.cos(a * f * 5 + 1) > .25), B)
    if k == "anjo":
        for s in range(2):
            for j in range(3):
                t = s * math.pi / 3 * 1 + j * 2 * math.pi / 3 - math.pi / 2; d = x / (n / 2) * math.cos(t) + y / (n / 2) * math.sin(t); p((abs(d - .345) < .013) & (r < .7), A if s else B)
        p((r < .3) & (abs(np.sin(a * 4)) > r * 2.6), B)
    else:
        for j in range(8): t = j * math.pi / 4; cx, cy = .36 * math.cos(t), .36 * math.sin(t); d = np.hypot(x / (n / 2) - cx, y / (n / 2) - cy); p(abs(d - .33) < .012, A if j % 2 else B)
        p((r < .24) & (np.cos(a * 5) > r * 4 - .3), "ffd0e6")
    return im
def asa(w=40, h=56):
    """uma asa de pé, com três fileiras de penas e contorno dourado"""
    im = np.zeros((h, w, 4)); 
    for cam, (n, comp, lg, c) in enumerate(((9, 44, 3.4, "f2f0e6"), (8, 30, 3.2, "fbf8ee"), (7, 17, 3, "ffffff"))):
        for i in range(n):
            u = i / (n - 1); x0, y0 = 2 + u * (w - 12), 10 - 8 * math.sin(u * 2.2) + cam * 1.5; ang = 1.5 - u * .95; L_ = comp * (.55 + .45 * math.sin(.5 + u * 1.9))
            for s in np.arange(0, L_, .4):
                q = s / L_; l = lg * math.sqrt(max(0, 1 - max(0, q - .55) ** 2 / .2)); cx, cy = x0 + math.cos(ang + q * .25) * s, y0 + math.sin(ang + q * .25) * s
                for d in np.arange(-l / 2, l / 2 + .1, .5):
                    X, Y = int(cx + d), int(cy)
                    if 0 <= X < w and 0 <= Y < h: k = .8 if abs(d) > l / 2 - .5 else 1 - .1 * q; im[Y, X] = cor("e6c67a", 120) if q > .93 else cor(c, 150) * np.array([k, k, k * .98, 1])
    for x in range(w): y = int(9 - 8 * math.sin(min(1, x / (w - 10)) * 2.2)); im[max(0, y):y + 3, x] = cor("ffe9b0", 90) if x < w - 6 else im[max(0, y):y + 3, x]
    return im
def asas_no_corpo(g):
    im = asa()
    for l in (-1, 1):
        o = g.osso(f"asa{l}", "body", (l * 1.5, 20, 4.2), (0, l * -24, 0)); p = im if l > 0 else im[:, ::-1]; a = f"(1+math.sin(q.life_time*150))*9+math.clamp(q.vertical_speed*3,-8,20)+(q.is_on_ground?0:math.sin(q.life_time*420)*16)"; g.anim[o] = {"rotation": [0, f"{l}*({a})", f"{l}*(math.sin(q.life_time*150)*4)"]}
        for j, (esc, dz, tom) in enumerate(((1, 0, 1), (.72, .5, .96))): w, h = 20 * esc, 28 * esc; x = l * (1.5 + w / 2); pano_ = p * np.array([tom, tom, tom, 1]); g.cubo(o, (x - w / 2, 27 - h + 4 * esc - j * 1, 4.2 + dz), (w, h, .02), {"north": pano_[:, ::-1], "south": pano_[:, ::-1]} if False else {"south": p[:, ::-1] * np.array([tom, tom, tom, 1]), "north": p})
    h = g.osso("halo", "head", (0, 34.6, 0)); g.anim[h] = {"rotation": [f"6+math.sin(q.life_time*90)*3", "q.life_time*60", 0], "position": [0, "math.sin(q.life_time*110)*0.4", 0]}
    for i in range(12): a = i * 30; g.cubo(h, (-1.25, 34.2, -5.2), (2.5, .8, .7), lambda f, w, hh: LUZ(metal(w, hh, "ffe9a6", seed="halo"), 90), rot=(0, a, 0), piv=(0, 34.6, 0))
def magias(at):
    G = []; cr = "math.clamp(q.life_time*6,0.001,1)"
    for k in ("anjo", "veu"):
        g = nova(at, "selo_" + k); g.osso("gira", "raiz", (0, 0, 0)); g.osso("gira2", "raiz", (0, .6, 0)); im = circulo(112, k); plano(g, "gira", (0, .3, 0), (32, 32), im); m = im.copy(); yy, xx = np.mgrid[0:112, 0:112] - 55.5; m[np.hypot(xx, yy) / 56 > .74] = 0; plano(g, "gira2", (0, 1.1, 0), (32, 32), m); g.anim = {"gira": {"rotation": [0, "q.life_time*40", 0], "scale": cr}, "gira2": {"rotation": [0, "q.life_time*-90", 0], "scale": f"{cr}*(1+math.sin(q.life_time*160)*0.04)", "position": [0, "math.sin(q.life_time*120)*0.6", 0]}}; G.append(g)
    OU_ = lambda f, w, h: LUZ(metal(w, h, "f1cf7a", seed="ouro"), 130); BR_ = lambda f, w, h: LUZ(metal(w, h, "fffbee", seed="luz"), 60)
    # pena: projétil (a ponta olha para -z)
    g = nova(at, "pena", True); im = np.zeros((32, 12, 4))
    for y in range(32): l = 5.4 * math.sin(min(1, (y + 2) / 30) * 2.6) ** .8; 
    for y in range(32):
        l = 5.4 * max(0, math.sin((y + 1) / 33 * 2.75)) ** .7
        for x in range(12):
            d = abs(x - 5.5)
            if d <= l and not (y % 7 == 5 and d > l - 1.5): im[y, x] = cor("ffe7a8" if d < 1 else "fffdf4" if d < l - 1 else "e9dcb8", 90)
    for e in ("up", "lado"): plano(g, "raiz", (0, 12, 0) if e == "up" else (0, 9, 0), (6, 16) if e == "up" else (16, 6), im if e == "up" else np.rot90(im), e)
    G.append(g)
    g = nova(at, "lanca_luz", True); g.osso("gira", "raiz", (0, 12, 0)); g.anim = {"gira": {"rotation": [0, 0, "q.life_time*900"]}}; g.cubo("gira", (-.6, 11.4, -14), (1.2, 1.2, 40), BR_); g.cubo("gira", (-1.1, 10.9, -15), (2.2, 2.2, 2.4), OU_)
    for a in (0, 90): g.cubo("gira", (-2.4, 11.7, -28), (4.8, .6, 13), lambda f, w, h: BR_(f, w, h), rot=(0, 0, a), piv=(0, 12, 0)); g.cubo("gira", (-1.3, 11.7, -34), (2.6, .6, 6), BR_, rot=(0, 0, a), piv=(0, 12, 0)); g.cubo("gira", (-4, 11.6, -15), (8, .8, 2), OU_, rot=(0, 0, a), piv=(0, 12, 0))
    G.append(g)
    # espada gigante do céu, ponta para baixo
    g = nova(at, "espada_luz"); g.osso("cai", "raiz", (0, 0, 0)); g.anim = {"cai": {"position": [0, "math.max(0,1-q.life_time*4.2)*190-10", 0]}, "anel": {"rotation": [0, "q.life_time*200", 0]}}
    def fio(f, w, h): im = metal(w, h, "fdf9ec", d=1, seed="esp"); im[..., 3] = 70; W = im.shape[1]; (f in ("north", "south")) and im.__setitem__((slice(None), slice(W // 2 - 1, W // 2 + 1)), cor("ecc468", 120)); return im
    g.cubo("cai", (-6, 14, -1.2), (12, 84, 2.4), fio); g.cubo("cai", (-4.2, 5, -1.2), (8.4, 9, 2.4), fio); g.cubo("cai", (-2.2, -2, -1.2), (4.4, 7, 2.4), fio); O1 = lambda f, w, h: LUZ(metal(w, h, "f1cf7a", d=1, seed="ouro"), 130)
    g.cubo("cai", (-17, 98, -2.4), (34, 5, 4.8), O1); g.cubo("cai", (-20, 100, -1.8), (4, 8, 3.6), O1); g.cubo("cai", (16, 100, -1.8), (4, 8, 3.6), O1); g.cubo("cai", (-1.9, 103, -1.9), (3.8, 20, 3.8), lambda f, w, h: pano(w, h, "3a342c", "cabo", .5, .2, d=1)); g.cubo("cai", (-3.6, 122, -3.6), (7.2, 7.2, 7.2), O1, rot=(45, 0, 0)); g.osso("anel", "cai", (0, 70, 0))
    for i in range(10): g.cubo("anel", (-3.4, 69, -12), (6.8, 1.6, .8), O1, rot=(0, i * 36, 0), piv=(0, 70, 0))
    G.append(g)
    # cabeça de leão feita de luz (o brasão da capa), um rugido que avança
    g = nova(at, "leao_luz", True); im = desenho(LEAO, {**PLEAO, "K": "c9953a", "D": "e6bb5c", "G": "fff0b8", "g": "f0cf82", "S": "fffdf2", "s": "f6e9c4"}); im[..., 3] *= 110 / 255; g.osso("face", "raiz", (0, 12, 0)); g.anim = {"face": {"scale": f"{cr}*(1+math.sin(q.life_time*900)*0.03)"}}
    for i, (z, s) in enumerate(((0, 1), (3, .94), (6, .84), (10, .7))): w, h = 32 * s, 40 * s; plano(g, "face", (0, 12 - h / 2, -4 + z), (w, h), im, "norte")
    G.append(g)
    g = nova(at, "escudo_luz"); im = np.zeros((44, 32, 4)); yy, xx = np.mgrid[0:44, 0:32]; lg = np.where(yy < 24, 15.5, 15.5 * np.sqrt(np.clip(1 - ((yy - 24) / 20) ** 2, 0, 1))); d = lg - abs(xx - 15.5); im[d > 0] = cor("fff6d6", 40); im[(d > 0) & (d < 3)] = cor("e9bd5c", 120); im[(yy < 3) & (d > 0)] = cor("e9bd5c", 120); im[(abs(xx - 15.5) < 1.6) & (d > 3)] = cor("ffdf92", 80); im[(abs(yy - 17) < 1.6) & (d > 3)] = cor("ffdf92", 80); cola(im, desenho(LEAO, {**PLEAO, "K": "b98a36"})[::2, ::2] * np.array([1, 1, 1, .5]), 9, 9); g.osso("gira", "raiz", (0, 0, 0)); g.anim = {"gira": {"rotation": [0, "q.life_time*130", 0], "scale": cr}}
    for i in range(4): plano(g, "gira", (0, 6, -20), (16, 22), im, "norte", rot=(0, i * 90, 0), piv=(0, 12, 0))
    G.append(g)
    # portão do céu: batentes, duas folhas que abrem e a luz lá dentro
    g = nova(at, "portao"); g.anim = {"raiz": {"position": [0, "math.max(0,1-q.life_time*3)*-90", 0]}}; M1 = lambda f, w, h: metal(w, h, "f4efdf", d=1, seed="port")
    for x in (-34, 26): g.cubo("raiz", (x, 0, -4), (8, 76, 8), M1); g.cubo("raiz", (x - 2, 0, -6), (12, 6, 12), O1); g.cubo("raiz", (x - 2, 72, -6), (12, 6, 12), O1)
    for i, (w, y) in enumerate(((72, 78), (52, 84), (28, 90))): g.cubo("raiz", (-w / 2, y, -5), (w, 6, 10), M1 if i % 2 == 0 else O1)
    lz = grade(52, 72, ["ffffff", "fff3c8", "ffe08a"], d=1); lz[..., 3] = 30; plano(g, "raiz", (0, 0, 1), (52, 72), lz, "norte")
    for l in (-1, 1):
        o = g.osso(f"folha{l}", "raiz", (26 * l, 0, -2)); g.anim[o] = {"rotation": [0, f"{-l}*math.clamp((q.life_time-0.35)*190,0,105)", 0]}
        def folha(f, w, h): im = metal(w, h, "fbf7ea", d=1, seed="folha"); H, W = im.shape[:2]; (W > 8) and [im.__setitem__((slice(y, y + 2), slice(3, W - 3)), cor(DOURO)) for y in (6, 22, 38, 54, 66)] and [im.__setitem__((slice(6, 68), slice(x, x + 2)), cor(DOURO)) for x in (3, W - 5)]; return im
        g.cubo(o, (0 if l < 0 else 0, 0, -3) if False else ((-26, 0, -3) if l < 0 else (0, 0, -3)), (26, 72, 2), folha)
    G.append(g)
    g = nova(at, "sino"); g.osso("bal", "raiz", (0, 44, 0)); g.anim = {"bal": {"rotation": ["math.sin(q.life_time*420)*26*math.exp(-q.life_time*0.5)", 0, 0]}, "raiz": {"scale": cr}}
    for w, y, h in ((30, 2, 4), (26, 6, 8), (22, 14, 12), (17, 26, 9), (10, 35, 4)): g.cubo("bal", (-w / 2, y, -w / 2), (w, h, w), lambda f, ww, hh: LUZ(metal(ww, hh, "ecc264" if y != 14 else "fff0c0", d=1, seed="sino"), 150))
    g.cubo("bal", (-3, -4, -3), (6, 8, 6), BR_); g.cubo("bal", (-2, 39, -2), (4, 7, 4), O1); G.append(g)
    g = nova(at, "trombeta", True); [g.cubo("raiz", (-r, 12 - r, z), (2 * r, 2 * r, p), OU_) for r, z, p in ((.8, 2, 24), (1.4, -4, 6), (2.4, -8, 4), (3.8, -11, 3), (5.4, -13, 2))]; G.append(g)
    # ---- véu ----
    def tira(w, h, k=0, a=100): W, H = max(2, round(w * 3)), max(2, round(h * 3)); im = lisa(W, H, "ead9ff"); x = np.arange(W)[None]; y = np.arange(H)[:, None]; im = tons(im, np.broadcast_to(1 + .1 * np.sin(x / 1.3 + y / 5 + k) - .1 * (ruido(H, W, f"ti{k}", 4) > .6), (H, W))); im[:, :1] = cor("ffffff"); im[:, -1:] = cor("b184e8"); im[..., 3] = a; return im
    def serpentina(g, n, comp, larg, pai="raiz", nome="s", vel=520, amp=14, vert=False, k0=0):
        ant = pai
        for i in range(n):
            o = g.osso(f"{nome}{i}", ant, (0, 12, i * comp - n * comp * .2)); ant = o; w = larg * (math.sin((i + 1) / (n + .6) * math.pi) * .75 + .3); im = tira(w, comp, i + k0); im[..., :3] = im[..., :3] * (1 - .35 * i / n) + cor("f7a5c0")[:3] * .35 * i / n; plano(g, o, (0, 12, i * comp - n * comp * .2 + comp / 2), (w, comp + .3), im, "up"); g.anim[o] = {"rotation": [f"math.sin(q.life_time*{vel}-{i * 55})*{amp}", f"math.sin(q.life_time*{vel * .7:.0f}-{i * 47})*{amp * .6:.1f}", f"math.sin(q.life_time*{vel * .5:.0f}-{i * 30})*{amp * .8:.1f}"]}
    g = nova(at, "fita", True); serpentina(g, 7, 5, 6); G.append(g)
    g = nova(at, "agulha", True); g.cubo("raiz", (-.4, 11.6, -12), (.8, .8, 20), BR_); g.cubo("raiz", (-.9, 11.5, 6), (1.8, 1, 4), lambda f, w, h: LUZ(metal(w, h, "caa4f2", seed="ag"), 120)); serpentina(g, 4, 5, 2.4, nome="l", vel=800); [g.b[f"l{i}"].update(pivot=[0, 12, 9 + i * 5]) for i in range(4)]; [c["origin"].__setitem__(2, 9 + i * 5) for i in range(4) for c in g.b[f"l{i}"]["cubes"]]; G.append(g)
    g = nova(at, "dragao_veu", True); serpentina(g, 16, 7, 15, vel=300, amp=13); z = -16 * 7 * .2; h = g.osso("cara", "s0", (0, 12, z)); PV = lambda f, w, h_: LUZ(metal(w, h_, "f7f1ff", seed="masc"), 170); RX = lambda f, w, h_: LUZ(metal(w, h_, "8a58c4", seed="rx"), 130)
    g.cubo(h, (-5, 8, z - 9), (10, 8, 10), PV); g.cubo(h, (-3.6, 7.4, z - 17), (7.2, 5, 8.4), PV); g.cubo(h, (-3, 5.6, z - 15), (6, 1.6, 12), RX); [g.cubo(h, (s * 3.4 - 1, 12.6, z - 9.3), (2, 1.6, .6), lambda f, w, h_: lisa(8, 6, cor("ff5f9a", 20))) for s in (-1, 1)]; [g.cubo(h, (s * 3.6 - .8, 15, z - 4), (1.6, 1.6, 13), lambda f, w, h_: LUZ(metal(w, h_, "e8b56b", seed="ch"), 150), rot=(-28, s * 18, 0), piv=(s * 3.6, 15, z - 4)) for s in (-1, 1)]
    for s in (-1, 1):
        for j in range(3): o = g.osso(f"big{s}{j}", h if j == 0 else f"big{s}{j - 1}", (s * 3.4, 9, z - 16 + j * 7)); plano(g, o, (s * 3.4, 9, z - 12.5 + j * 7), (1.4, 7), tira(1.4, 7, j), "up"); g.anim[o] = {"rotation": [f"math.sin(q.life_time*300-{j * 60})*14", f"{s * (26 if j == 0 else 8)}+math.sin(q.life_time*240-{j * 50})*12", 0]}
    G.append(g)
    # cortina: desce do alto presa num varão
    g = nova(at, "cortina"); g.cubo("raiz", (-32, 62, -.8), (64, 1.6, 1.6), OU_); im = trajes.capa_veu(150, 150); im[..., 3] = 200
    for c in range(8):
        ant = "raiz"; x = -28 + c * 8
        for l in range(6):
            o = g.osso(f"c{c}_{l}", ant, (x, 62 - l * 10.2, 0)); ant = o; a = fatia(im, c, 8)[l * 25:(l + 1) * 25]; g.cubo(o, (x - 4.2, 62 - (l + 1) * 10.2 - .2, -.2 + c % 2 * .1), (8.4, 10.5, .3), {"north": a, "south": a[:, ::-1] * np.array([.85, .85, .9, 1])}); g.anim[o] = {"rotation": [f"math.sin(q.life_time*130-{l * 40 + c * 34})*{3 + l * 1.3:.1f}", 0, f"math.sin(q.life_time*90-{l * 30 + c * 50})*2"], **({"scale": [1, cr, 1]} if l == 0 else {})}
    G.append(g)
    g = nova(at, "leque_veu", True); im = tira(8, 26, 1, 150); im[-9:, :, :3] = im[-9:, :, :3] * .4 + cor("f58fb4")[:3] * .6; im[-2:] = cor("e8b56b", 200); im[:, :2] = cor("7a4cb4", 200)
    for i in range(11): o = g.osso(f"v{i}", "raiz", (0, 12, 4)); plano(g, o, (0, 12 + i * .06, -9), (7.6, 26), im[::-1], "up", piv=(0, 12, 4), rot=(0, 0, 0)); g.anim[o] = {"rotation": [f"math.sin(q.life_time*200+{i * 40})*3", f"({i}-5)*15*{cr}", 0]}
    G.append(g)
    g = nova(at, "estandarte"); g.cubo("raiz", (-1, 0, -1), (2, 74, 2), lambda f, w, h: metal(w, h, "3a3540", d=1, seed="haste")); g.cubo("raiz", (-15, 68, -1), (30, 2, 2), OU_); g.cubo("raiz", (-1.6, 74, -1.6), (3.2, 6, 3.2), OU_); im = trajes.capa_veu(56, 110); cola(im, np.where(circulo(40, "veu") > 0, circulo(40, "veu"), 0), 8, 22); im[..., 3] = np.where(im[..., 3] < 255, 90, 255)
    ant = "raiz"
    for l in range(7): o = g.osso(f"e{l}", ant, (0, 68 - l * 7, -1.4)); ant = o; a = im[round(l * 110 / 7):round((l + 1) * 110 / 7)]; g.cubo(o, (-14, 68 - (l + 1) * 7 - .2, -1.6), (28, 7.3, .3), {"north": a, "south": a[:, ::-1]}); g.anim[o] = {"rotation": [f"math.sin(q.life_time*150-{l * 45})*{2 + l:.0f}", 0, 0]}
    g.anim["raiz"] = {"position": [0, "math.max(0,1-q.life_time*5)*70", 0]}; G.append(g)
    g = nova(at, "mascara"); g.osso("m", "raiz", (0, 12, 0)); g.anim = {"m": {"scale": cr, "rotation": ["math.sin(q.life_time*100)*6", "math.sin(q.life_time*70)*14", 0], "position": [0, "math.sin(q.life_time*120)*2", 0]}}
    def rosto(f, w, h):
        im = metal(w, h, "fbf7ff", seed="rosto"); im[..., 3] = 200
        if f == "north": W = im.shape[1]; [ret(im, a, 7, a + 3.4, 8.4, "3a1f5c") for a in (2, w - 5.4)]; ret(im, w / 2 - 1.2, 13, w / 2 + 1.2, 14, "e0557f"); [ret(im, a, 8.4, a + .6, 13.5, "c77df0") for a in (3.4, w - 4)]; ret(im, w / 2 - .5, 1.5, w / 2 + .5, 5, "e8b56b")
        return im
    g.cubo("m", (-7, 3, -3), (14, 18, 3), rosto); [g.cubo("m", (s * 5 - 1, 20, -2), (2, 9, 2), OU_, rot=(0, 0, -s * 22)) for s in (-1, 1)]; G.append(g)
    return G

# ---------- corpo: pedaços, tocos, faixas ----------
PELE, CARNE, OSSO_ = "d9a98c", "8c1218", "efe6d2"
def carne(f, w, h): im = tons(lisa(w * D, h * D, CARNE), .7 + .6 * ruido(max(1, round(h * D)), max(1, round(w * D)), "carne", 3)); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((yy - (H - 1) / 2) / H, (xx - (W - 1) / 2) / W); im[r < .17] = cor(OSSO_); im[(r >= .17) & (r < .23)] = cor("5e0a10"); im[r > .44] = cor("6e0d14"); return im
def membro(manga="26262c"):
    def p(f, w, h):
        im = pano(w, h, manga, "mb" + manga + f, .5, .15)
        if f == "down": return pano(w, h, PELE, "pl", .5, .08)
        if f == "up": return carne(f, w, h)
        ret(im, 0, h * .62, w, h, PELE); ret(im, 0, h * .6, w, h * .64, "00000a"); r = rng("sg", f); [ret(im, x, 0, x + .5, r.random() * 2.5 + .6, "7c0f15") for x in np.arange(0, w, .5)]; return im
    return p
def pedacos(at):
    G = []
    for n, t in (("braco_voa", (4, 8, 4)), ("perna_voa", (4, 8, 4)), ("cabeca_voa", (8, 8, 8))):
        g = nova(at, n); g.osso("gira", "raiz", (0, t[1] / 2, 0)); gy = "math.min(q.life_time,0.75)"; g.anim = {"gira": {"rotation": [f"{gy}*620", f"{gy}*240", f"90*math.min(1,q.life_time*1.4)"]}, "raiz": {"scale": "math.clamp((7-q.life_time)*2,0.001,1)"}}
        def cab(f, w, h):
            im = pano(w, h, "b9a6a0", "cab", .4, .1)
            if f == "down": return carne(f, w, h)
            if f != "north": im[:-10 if f != "up" else None] = pano(w, h, "1d1a22", "cabelo" + f, .7, .3)[:-10 if f != "up" else None]; return im
            ret(im, 0, 0, w, 2, "1d1a22"); [ret(im, a, 3.5, a + 2, 4.7, "f3e9e2") for a in (1, 5)]; [ret(im, a, 3.5, a + .8, 4.7, "c3121c") for a in (1.9, 5.3)]; ret(im, 2.5, 6.2, 5.5, 7, "4b0d12"); [ret(im, a, 6.2, a + .4, 6.8, "ffffff") for a in (2.8, 4.9)]; return im
        g.cubo("gira", (-t[0] / 2, 0, -t[2] / 2), t, cab if n[0] == "c" else membro("26262c" if n[0] == "b" else "34323c")); G.append(g)
    return G
def faixa(f, w, h):
    im = pano(w, h, "ece4d2", "faixa" + f, .6, .08); H, W = im.shape[:2]
    for y in range(H):
        for x in range(W):
            k = (y * 2 + (x if f in ("north", "west") else -x)) % 11
            if k == 0: im[y, x, :3] *= .74
            elif k == 1: im[y, x, :3] *= .9
    r = rng("fx", f); n = ruido(H, W, "mancha" + f, 7); m = (n > .66) & (np.arange(H)[:, None] > H * .35); im[m] = im[m] * .45 + cor("a5232a") * .55; return im
def atadura(at):
    """a bandagem na mão: um rolinho de pano"""
    g = Geo(at, "bandagem").esqueleto(); g.osso("rightItem", "rightArm", (-6, 15, 1)); g.cubo("rightItem", (-7.6, 10.2, -3.4), (3.2, 2.8, 2.8), faixa); g.cubo("rightItem", (-7.6, 10.2, -3.4), (3.2, 2.8, 2.8), faixa, rot=(45, 0, 0)); g.cubo("rightItem", (-7.3, 5.8, -3.4), (2.6, 5, .25), faixa); return g

# ---------- urso ----------
def pelo(c1, c2, clara=None):
    def p(f, w, h):
        W, H = max(1, round(w * 2)), max(1, round(h * 2)); a, b = cor(c1)[:3], cor(c2)[:3]; r = rng("pelo", f, round(w, 1), round(h, 1), c1); k = ruido(H, W, f + c1, 3) * .5 + np.repeat(r.random((H // 3 + 1, W)), 3, 0)[:H] * .5; y = np.arange(H)[:, None] / max(1, H)
        k = np.clip(k * .8 + .3 - y * .35 * (f not in ("up", "down")) + .14 * (f == "up") - .2 * (f == "down"), 0, 1)[..., None]; im = np.zeros((H, W, 4)); im[..., 3] = 255; im[..., :3] = a * (1 - k) + b * k; im[..., :3] *= (1 - .1 * (np.repeat(r.random((H // 2 + 1, W, 1)), 2, 0)[:H] > .8)); return im
    return p
PELOS = dict(pardo=("402716", "8f6038", "c79c68"), negro=("0e0d10", "3a3740", "9a7a56"), polar=("d3d0c4", "fdfcf7", "ffffff"), sakura=("8c4a66", "f2b4cb", "fff0f5"))
def urso(at, cor_):
    a, b, c = PELOS[cor_]; g = Geo(at, "urso_" + cor_, (6, 5, 1.5)); F, M = pelo(a, b), pelo(b, c); G2 = lambda f, w, h: metal(w, h, "2b2622", d=2, seed="garra"); E = lambda f, w, h: lisa(2, 2, "0b0a0c")
    g.osso("raiz"); g.osso("corpo", "raiz", (0, 20, 0)); g.osso("traseiro", "corpo", (0, 22, 10)); g.osso("peito", "corpo", (0, 22, -6)); g.osso("pescoco", "peito", (0, 25, -15), (12, 0, 0)); g.osso("cabeca", "pescoco", (0, 27, -21)); g.osso("boca", "cabeca", (0, 23.5, -27)); g.osso("rabo", "traseiro", (0, 27, 21))
    g.cubo("corpo", (-9.5, 12.5, -7), (19, 17, 18), F); g.cubo("corpo", (-8, 11.2, -6), (16, 3, 16), F); g.cubo("traseiro", (-10, 12, 6), (20, 17, 14), F); g.cubo("traseiro", (-8.5, 14, 19), (17, 13, 3.2), F); g.cubo("traseiro", (-7.5, 28, 7), (15, 2, 11), F)
    g.cubo("peito", (-10.2, 11.5, -16), (20.4, 19, 13), F); g.cubo("peito", (-7.5, 29.5, -15), (15, 4, 11), F); g.cubo("peito", (-5, 33, -13), (10, 1.6, 7), F); g.cubo("peito", (-8, 13, -18), (16, 14, 3), F)
    g.cubo("pescoco", (-6.4, 18.5, -22), (12.8, 12.5, 8), F, rot=(14, 0, 0)); g.cubo("pescoco", (-5.5, 16.5, -21), (11, 4, 7), F)
    g.cubo("cabeca", (-6.5, 21, -30), (13, 12, 10), F); g.cubo("cabeca", (-5.6, 31.6, -28.5), (11.2, 1.8, 7), F); g.cubo("cabeca", (-7.2, 21, -27), (14.4, 7, 6), F); g.cubo("cabeca", (-3.5, 23.6, -37), (7, 5, 8), M); g.cubo("cabeca", (-2.7, 27.6, -35.5), (5.4, 2, 6.5), M, rot=(8, 0, 0)); g.cubo("cabeca", (-1.8, 27, -37.9), (3.6, 2.4, 1.6), E)
    for s in (-1, 1):
        g.cubo("cabeca", (s * 3.9 - .8, 28.1, -30.5), (1.6, 1.5, .7), E); g.cubo("cabeca", (s * 3.9 - .2, 28.9, -30.65), (.5, .5, .3), "ffffff"); g.cubo("cabeca", (s * 3.9 - 1.3, 29.4, -30.9), (2.6, .8, 1.2), F); o = g.osso(f"orelha{s}", "cabeca", (s * 5.4, 32.5, -23.5)); g.cubo(o, (s * 5.6 - 1.9, 31.6, -24.6), (3.8, 3.9, 1.8), {"north": M, "*": F}); g.anim[o] = {"rotation": [0, 0, f"math.sin(q.life_time*{70 + s * 9})>0.985?{s * 16}:0"]}
        g.cubo("cabeca", (s * 2.5 - .3, 22, -36.4), (.6, 1.8, .6), "f4ecd6")
    g.cubo("boca", (-3, 21.8, -36), (6, 1.9, 8.4), M); g.cubo("boca", (-2.2, 23.6, -35), (4.4, .3, 7), "b5484f"); [g.cubo("boca", (s * 2.1 - .25, 23.5, -35.4), (.5, 1.2, .5), "f4ecd6") for s in (-1, 1)]; g.cubo("rabo", (-2, 25, 21), (4, 4, 3), F)
    for n, x, z, frente in (("pfd", -6.6, -11, 1), ("pfe", 6.6, -11, 1), ("ptd", -6.4, 14, 0), ("pte", 6.4, 14, 0)):
        g.osso(n, "peito" if frente else "traseiro", (x, 17, z)); g.cubo(n, (x - 4, 7, z - 4.2), (8, 13 if frente else 12, 8.6 if frente else 10), F); g.osso(n + "2", n, (x, 8.5, z)); g.cubo(n + "2", (x - 3.5, 1, z - 3.6), (7, 8, 7), F); g.cubo(n + "2", (x - 4, 0, z - 6.4), (8, 3.4, 10), F); [g.cubo(n + "2", (x - 3.2 + i * 1.6, 0, z - 8.6), (.8, 1, 2.6), G2, rot=(14, 0, 0)) for i in range(5)]
    return g
def anims_urso():
    D_ = "q.modified_distance_moved*46"; V = "math.clamp(q.modified_move_speed*2.4,0,1)"; A = "math.sin(variable.attack_time*180)"; S = lambda f, k: f"math.sin({D_}+{f})*{k}*{V}"; pes = {}
    for n, f in (("pfd", 0), ("ptd", 70), ("pfe", 180), ("pte", 250)): pes[n] = {"rotation": [S(f, 34), 0, 0]}; pes[n + "2"] = {"rotation": [f"math.max(0,math.cos({D_}+{f}))*-38*{V}", 0, 0]}
    at1 = "(q.property('njkatana:modo')==1?1:0)"
    return {"raiz": {"position": [0, f"math.abs(math.sin({D_}))*1.1*{V}", 0]}, "corpo": {"rotation": [f"math.sin({D_}*2)*1.6*{V}-{A}*30", 0, f"math.sin({D_})*3*{V}"], "scale": ["1+math.sin(q.life_time*95)*0.012"] * 3}, "peito": {"rotation": [0, f"math.sin({D_})*-4*{V}", 0]}, "traseiro": {"rotation": [f"{A}*26", f"math.sin({D_}+40)*5*{V}", 0]}, "pescoco": {"rotation": [f"math.sin(q.life_time*60)*2.4+math.sin({D_}*2)*3*{V}+{A}*16", "q.target_y_rotation*0.35", 0]}, "cabeca": {"rotation": ["q.target_x_rotation*0.6", "q.target_y_rotation*0.45", "math.sin(q.life_time*40)*2"]}, "boca": {"rotation": [f"4+math.sin(q.life_time*95)*3+{A}*34+{at1}*30", 0, 0]}, "rabo": {"rotation": ["math.sin(q.life_time*130)*8", "math.sin(q.life_time*170)*14", 0]}, **{k: ({"rotation": [f"{v['rotation'][0]}-{A}*{70 if k == 'pfd' else 54}", 0, f"{A}*{-18 if k == 'pfd' else 18}"]} if k in ("pfd", "pfe") else v) for k, v in pes.items()}}
