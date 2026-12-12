#!/usr/bin/env python3
"""Build RIKAR 0neajx v2.0.0 — polished rebuild of the v1.0.1 addon.

Keeps every v1.0.1 fix (item_texture.json at textures/, no creative_category /
spawn_egg, entity_placer head, persistent Rika, entity format 1.20.60,
queue_command painel) and adds the v2 polish layer:

- Rika geometry: 14 -> 15 bones, 29 -> 54 cubes (chest core, shoulder spikes,
  upper/lower teeth, chin spike, horn tips, claw tips, tail3 + tip, coil ring),
  256x256 texture with per-face painting, second emissive glow layer.
- Katana: pommel, wrap bands, guard rim, hamon edge, saya cords; 64x64 texture.
- Animations: all 8 rewritten with catmullrom easing, secondary motion
  (horns/tail3/claws), staged 3.5s emerge, scream with shake; animation
  particle_effects + sound_effects via locators.
- Controller: blend_transition on every state, scream reachable via
  query.is_roaring (rage knockback roar).
- Custom particles: rika:cursed_flame + rika:cursed_burst (RP/particles/).
- Functions: layered vanilla sounds, custom particles, prettier painel.
- Manifests bumped to 2.0.0 (UUIDs kept). Builds RIKAR-0neajx-v2.0.0.mcaddon.

Research basis (Dec 2026): Microsoft Learn materials docs
(entity_emissive_alpha + second texture layer, enderman-eyes pattern),
bedrock.dev animation schemas (lerp_mode catmullrom, particle_effects /
sound_effects channels, blend_transition), Molang query.is_roaring docs,
vanilla particle list (obsidian_glow_dust_particle etc.).
"""
import json, os, random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/rika-mod")
BP = os.path.join(ROOT, "RIKAR_BP")
RP = os.path.join(ROOT, "RIKAR_RP")
random.seed(20261212)

def w(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def cube(origin, size, uv, inflate=0.0):
    c = {"origin": origin, "size": size, "uv": uv}
    if inflate:
        c["inflate"] = inflate
    return c

# ---------------------------------------------------------------- palette
PALE      = (232, 232, 240)
PALE_LT   = (246, 246, 252)
PALE_DK   = (198, 198, 214)
PALE_SH   = (168, 166, 190)
BONE      = (240, 236, 228)
DARK      = (26, 16, 38)
DARK2     = (44, 24, 66)
DARK3     = (62, 36, 90)
PURPLE    = (123, 47, 247)
PURPLE_BR = (178, 76, 255)
PURPLE_D  = (90, 30, 180)
PURPLE_GL = (168, 85, 255)
RED       = (200, 16, 20)
RED_BR    = (255, 70, 70)
RED_DK    = (140, 10, 14)
GOLD      = (212, 175, 55)
GOLD_DK   = (148, 112, 28)
SILVER    = (200, 210, 225)
SILVER_LT = (238, 242, 250)
BLUE      = (70, 130, 200)
WHITE     = (255, 255, 255)
BLACK     = (10, 8, 14)
IVORY     = (235, 228, 210)

# ---------------------------------------------------------------- UV helpers
def face_rects(uv, size):
    """Standard Bedrock box-UV face rects (x, y, w, h) for a cube.
    The 'front' face is the one v1.0.1 puts features on (its -Z side)."""
    x, y = uv
    w_, h_, d = size
    return {
        "top":    (x + d, y, w_, d),
        "bottom": (x + d + w_, y, w_, d),
        "west":   (x, y + d, d, h_),
        "front":  (x + d, y + d, w_, h_),
        "east":   (x + d + w_, y + d, d, h_),
        "back":   (x + 2 * d + w_, y + d, w_, h_),
    }

def fill(d, rect, color):
    x, y, w_, h_ = rect
    x0, y0 = int(round(x)), int(round(y))
    x1, y1 = int(round(x + w_)) - 1, int(round(y + h_)) - 1
    if x1 < x0 or y1 < y0:  # sub-pixel face (e.g. 0.5-wide hamon edge) — skip
        return
    d.rectangle([x0, y0, x1, y1], fill=color)

def vgrad(img, rect, top_color, bot_color):
    """Vertical gradient inside rect."""
    x, y, w_, h_ = rect
    for i in range(h_):
        t = i / max(1, h_ - 1)
        c = tuple(int(top_color[k] + (bot_color[k] - top_color[k]) * t) for k in range(3))
        img.paste(Image.new("RGB", (w_, 1), c), (x, y + i))

def hgrad(img, rect, left_color, right_color):
    x, y, w_, h_ = rect
    for i in range(w_):
        t = i / max(1, w_ - 1)
        c = tuple(int(left_color[k] + (right_color[k] - left_color[k]) * t) for k in range(3))
        img.paste(Image.new("RGB", (1, h_), c), (x + i, y))

def speckle(img, rect, color, n, rnd):
    x, y, w_, h_ = rect
    for _ in range(n):
        img.putpixel((rnd.randint(x, x + w_ - 1), rnd.randint(y, y + h_ - 1)), color)

# ================================================================ GEOMETRY
# Rika: 256x256 atlas. Cube list: (bone, origin, size, uv, inflate)
RIKA_CUBES = {
    "body": [
        ([-8, 24, -4], [16, 18, 8], [0, 0]),
        ([-8, 36, -5], [16, 2, 1], [52, 0]),
        ([-8, 32, -5], [16, 2, 1], [52, 4]),
        ([-8, 28, -5], [16, 2, 1], [52, 8]),
        ([-8, 24, -5], [16, 2, 1], [52, 12]),
        ([-11, 38, -3], [3, 6, 6], [0, 0]),   # placeholder replaced below
        ([8, 38, -3], [3, 6, 6], [0, 0]),
        ([-3, 30, -5], [6, 8, 1], [90, 0]),    # chest core (cursed crystal)
        ([-11, 42, -2], [2, 8, 2], [52, 16]),  # shoulder spike L
        ([9, 42, -2], [2, 8, 2], [72, 16]),    # shoulder spike R
    ],
    "head": [
        ([-7, 42, -6], [14, 10, 12], [0, 28]),
        ([-3, 45, -7], [6, 4, 1], [56, 28]),   # brow ridge
        ([-7, 50, -6], [14, 2, 12], [0, 52]),  # top plate
        ([-5, 44, 6], [10, 4, 2], [56, 36]),   # back mane
        ([-5, 39, -6], [2, 3, 2], [112, 0]),   # upper teeth x5
        ([-3, 39, -6], [2, 3, 2], [112, 6]),
        ([-1, 39, -6], [2, 3, 2], [112, 12]),
        ([1, 39, -6], [2, 3, 2], [112, 18]),
        ([3, 39, -6], [2, 3, 2], [112, 24]),
    ],
    "jaw": [
        ([-6, 36, -5], [12, 6, 10], [0, 68]),
        ([-5, 41, -4], [2, 2, 2], [56, 64]),   # lower fangs (v1 kept, UV moved: old spot hit the head plate)
        ([-1, 41, -4], [2, 2, 2], [56, 64]),
        ([3, 41, -4], [2, 2, 2], [56, 64]),
        ([-4, 41, -4], [2, 2, 2], [48, 68]),   # lower teeth x3 (new)
        ([0, 41, -4], [2, 2, 2], [48, 74]),
        ([4, 41, -4], [2, 2, 2], [48, 80]),
        ([-1, 34, -6], [2, 4, 2], [48, 86]),   # chin spike
    ],
    "horn_l1": [([-8, 50, -2], [3, 10, 3], [112, 32]),
                ([-8, 59, -2], [2, 5, 2], [144, 32])],
    "horn_l2": [([-5, 51, 0], [3, 8, 3], [128, 32]),
                ([-5, 58, 0], [2, 5, 2], [144, 40])],
    "horn_r1": [([5, 50, -2], [3, 10, 3], [112, 48]),
                ([5, 59, -2], [2, 5, 2], [144, 48])],
    "horn_r2": [([2, 51, 0], [3, 8, 3], [128, 48]),
                ([2, 58, 0], [2, 5, 2], [144, 56])],
    "arm_l": [([-14, 24, -3], [6, 16, 6], [0, 96])],
    "claw_l": [
        ([-15, 14, -3], [2, 10, 2], [56, 96]),
        ([-12, 14, -3], [2, 10, 2], [66, 96]),
        ([-9, 14, -3], [2, 10, 2], [76, 96]),
        ([-14.5, 10, -2.5], [1, 4, 1], [88, 96]),   # claw tips
        ([-11.5, 10, -2.5], [1, 4, 1], [96, 96]),
        ([-8.5, 10, -2.5], [1, 4, 1], [104, 96]),
    ],
    "arm_r": [([8, 24, -3], [6, 16, 6], [28, 96])],
    "claw_r": [
        ([7, 14, -3], [2, 10, 2], [56, 110]),
        ([10, 14, -3], [2, 10, 2], [66, 110]),
        ([13, 14, -3], [2, 10, 2], [76, 110]),
        ([7.5, 10, -2.5], [1, 4, 1], [88, 104]),
        ([10.5, 10, -2.5], [1, 4, 1], [96, 104]),
        ([13.5, 10, -2.5], [1, 4, 1], [104, 104]),
    ],
    "tail1": [([-6, 10, -4], [12, 14, 8], [0, 124])],
    "tail2": [([-5, 2, -3], [10, 10, 7], [44, 124])],
    "tail3": [([-4, 0, -3], [8, 6, 6], [82, 124]),   # NEW lower tail segment
              ([-1, 0, 3], [2, 4, 2], [114, 124])],  # tail tip spike
    "coil": [([-8, 0, -6], [16, 4, 12], [0, 150]),
             ([-9, 0, -7], [18, 2, 14], [0, 170])],  # NEW wider base ring
}
# v1 shoulder pads keep their original UV ([32,0] in 128-space -> same region
# reused at 256 scale is wrong); give them their own 256-space UVs.
RIKA_CUBES["body"][5] = ([-11, 38, -3], [3, 6, 6], [90, 12])
RIKA_CUBES["body"][6] = ([8, 38, -3], [3, 6, 6], [90, 26])

BONE_PIVOTS = {
    "body": [0, 24, 0], "head": [0, 42, 0], "jaw": [0, 42, 4],
    "horn_l1": [-6, 50, 0], "horn_l2": [-3, 51, 2],
    "horn_r1": [6, 50, 0], "horn_r2": [3, 51, 2],
    "arm_l": [-11, 38, 0], "claw_l": [-11, 24, 0],
    "arm_r": [11, 38, 0], "claw_r": [11, 24, 0],
    "tail1": [0, 24, 0], "tail2": [0, 12, 2], "tail3": [0, 4, 2],
    "coil": [0, 0, 0],
}
BONE_ORDER = ["body", "head", "jaw", "horn_l1", "horn_l2", "horn_r1", "horn_r2",
              "arm_l", "claw_l", "arm_r", "claw_r", "tail1", "tail2", "tail3", "coil"]
# Locators (bone-local coords, front is -Z like v1): mouth, eyes, chest, claw, ground
LOCATORS = {
    "head": {"mouth": [0, 2, -8], "eyes": [0, 6, -8]},
    "body": {"chest": [0, 12, -6]},
    "claw_r": {"claw": [0, -8, -2]},
    "coil": {"ground": [0, 2, 0]},
}

bones = []
for name in BONE_ORDER:
    b = {"name": name, "pivot": BONE_PIVOTS[name],
         "cubes": [cube(o, s, uv) for (o, s, uv) in RIKA_CUBES[name]]}
    if name in LOCATORS:
        b["locators"] = LOCATORS[name]
    bones.append(b)

rika_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika",
            "texture_width": 256, "texture_height": 256,
            "visible_bounds_width": 4, "visible_bounds_height": 4,
            "visible_bounds_offset": [0, 2, 0]
        },
        "bones": bones
    }]
}
w(os.path.join(RP, "models", "entity", "rika.geo.json"), rika_geo)
print("rika geo: %d bones, %d cubes" % (len(bones), sum(len(v) for v in RIKA_CUBES.values())))

# ================================================================ RIKA TEXTURE (256x256)
rnd = random.Random(20261212)
tex = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(tex)

def paint_cube(img, uv, size, face_colors):
    """Paint every face of a cube's template rect. face_colors: dict face->color
    or a single color; 'grad' key gives (top,bottom) vertical gradient for all faces."""
    fr = face_rects(uv, size)
    for face, rect in fr.items():
        c = face_colors.get(face, face_colors.get("*")) if isinstance(face_colors, dict) else face_colors
        if c is None:
            continue
        if isinstance(c, tuple) and len(c) == 2 and isinstance(c[0], tuple):
            vgrad(img, rect, c[0], c[1])
        else:
            fill(ImageDraw.Draw(img), rect, c)

# --- body main: pale with vertical shading, darker back ---
fr = face_rects([0, 0], [16, 18, 8])
vgrad(tex, fr["top"], PALE_LT, PALE)
vgrad(tex, fr["front"], PALE_LT, PALE_DK)
vgrad(tex, fr["back"], PALE, PALE_SH)
vgrad(tex, fr["west"], PALE, PALE_DK)
vgrad(tex, fr["east"], PALE, PALE_DK)
vgrad(tex, fr["bottom"], PALE_DK, PALE_SH)
# faint purple cursed veins on the chest front
fx, fy, fw, fh = fr["front"]
for vx in (fx + 3, fx + 11):
    d.line([vx, fy + 2, vx + 2, fy + fh - 3], fill=PURPLE_D, width=1)
speckle(tex, fr["front"], PALE_SH, 24, rnd)
# --- ribs: dark purple-grey strips ---
for uv in ([52, 0], [52, 4], [52, 8], [52, 12]):
    fr = face_rects(uv, [16, 2, 1])
    for rect in fr.values():
        fill(d, rect, (138, 128, 165))
    fill(d, fr["front"], (158, 148, 185))
    d.line([fr["front"][0], fr["front"][1], fr["front"][0] + fr["front"][2] - 1, fr["front"][1]], fill=(190, 182, 210), width=1)
# --- shoulder pads: pale dark ---
for uv in ([90, 12], [90, 26]):
    fr = face_rects(uv, [3, 6, 6])
    for rect in fr.values():
        fill(d, rect, PALE_DK)
    fill(d, fr["top"], PALE)
# --- shoulder spikes: dark with purple tip ---
for uv in ([52, 16], [52, 28]):
    fr = face_rects(uv, [2, 8, 2])
    for rect in fr.values():
        fill(d, rect, DARK)
    fill(d, fr["top"], PURPLE)
# --- chest core: bright cursed crystal ---
fr = face_rects([90, 0], [6, 8, 2])
for rect in fr.values():
    fill(d, rect, PURPLE)
fill(d, fr["front"], PURPLE_BR)
cx, cy, cw, ch = fr["front"]
d.rectangle([cx + 1, cy + 2, cx + cw - 2, cy + ch - 3], fill=PURPLE_GL)
d.rectangle([cx + 2, cy + 3, cx + cw - 3, cy + ch - 4], fill=(230, 200, 255))
# --- head: pale, shaded ---
fr = face_rects([0, 28], [14, 10, 12])
vgrad(tex, fr["top"], PALE_LT, PALE)
vgrad(tex, fr["front"], PALE_LT, PALE)
vgrad(tex, fr["back"], PALE, PALE_DK)
for f in ("west", "east", "bottom"):
    vgrad(tex, fr[f], PALE, PALE_DK)
# eyes on the front face: red, glowing look
fx, fy, fw, fh = fr["front"]
d.rectangle([fx + 2, fy + 3, fx + 5, fy + 6], fill=RED_DK)      # eye sockets
d.rectangle([fx + 8, fy + 3, fx + 11, fy + 6], fill=RED_DK)
d.rectangle([fx + 2, fy + 3, fx + 5, fy + 5], fill=RED)         # red eyes
d.rectangle([fx + 8, fy + 3, fx + 11, fy + 5], fill=RED)
d.rectangle([fx + 3, fy + 4, fx + 4, fy + 5], fill=RED_BR)      # hot pupils
d.rectangle([fx + 9, fy + 4, fx + 10, fy + 5], fill=RED_BR)
d.rectangle([fx + 1, fy + 2, fx + 12, fy + 2], fill=PALE_SH)    # brow shadow
d.rectangle([fx, fy + fh - 2, fx + fw - 1, fy + fh - 1], fill=DARK)  # mouth line
# --- brow ridge / top plate / mane ---
fr = face_rects([56, 28], [6, 4, 1])
for rect in fr.values():
    fill(d, rect, PALE_SH)
fr = face_rects([0, 52], [14, 2, 12])
for rect in fr.values():
    fill(d, rect, PALE_DK)
fill(d, fr["top"], PALE)
fr = face_rects([56, 36], [10, 4, 2])
for rect in fr.values():
    fill(d, rect, DARK)
for i in range(4):
    d.line([fr["front"][0] + 1 + i * 2, fr["front"][1], fr["front"][0] + 2 + i * 2, fr["front"][1] + fr["front"][3] - 1], fill=PURPLE_D, width=1)
# --- upper teeth: bone white ---
for uv in ([112, 0], [112, 6], [112, 12], [112, 18], [112, 24]):
    fr = face_rects(uv, [2, 3, 2])
    for rect in fr.values():
        fill(d, rect, BONE)
    fill(d, fr["bottom"], (200, 196, 188))
# --- jaw: pale, dark mouth cavity on the front ---
fr = face_rects([0, 68], [12, 6, 10])
vgrad(tex, fr["front"], PALE, PALE_DK)
vgrad(tex, fr["top"], PALE_LT, PALE)
for f in ("back", "west", "east", "bottom"):
    vgrad(tex, fr[f], PALE, PALE_DK)
fx, fy, fw, fh = fr["front"]
d.rectangle([fx + 1, fy + 1, fx + fw - 2, fy + fh - 1], fill=DARK)  # mouth cavity
# --- lower fangs + teeth: white ---
for uv in ([56, 64], [48, 68], [48, 74], [48, 80]):
    sz = [2, 2, 2]
    fr = face_rects(uv, sz)
    for rect in fr.values():
        fill(d, rect, WHITE)
# --- chin spike: dark ---
fr = face_rects([48, 86], [2, 4, 2])
for rect in fr.values():
    fill(d, rect, DARK)
fill(d, fr["bottom"], PURPLE_D)
# --- horns: dark gradient, purple tips painted on tip cubes ---
for uv in ([112, 32], [128, 32], [112, 48], [128, 48]):
    fr = face_rects(uv, [3, 10, 3])
    for rect in fr.values():
        fill(d, rect, DARK2)
    vgrad(tex, fr["front"], DARK3, DARK)
for uv in ([144, 32], [144, 40], [144, 48], [144, 56]):
    fr = face_rects(uv, [2, 5, 2])
    for rect in fr.values():
        fill(d, rect, PURPLE)
    fill(d, fr["top"], PURPLE_BR)
# --- arms: pale with shading ---
for uv in ([0, 96], [28, 96]):
    fr = face_rects(uv, [6, 16, 6])
    vgrad(tex, fr["front"], PALE_LT, PALE_DK)
    vgrad(tex, fr["back"], PALE, PALE_DK)
    for f in ("west", "east", "top", "bottom"):
        vgrad(tex, fr[f], PALE, PALE_DK)
    speckle(tex, fr["front"], PALE_SH, 10, rnd)
# --- claw fingers: bone-dark, tips dark purple ---
for uv in ([56, 96], [66, 96], [76, 96], [56, 110], [66, 110], [76, 110]):
    fr = face_rects(uv, [2, 10, 2])
    for rect in fr.values():
        fill(d, rect, PALE_SH)
    fill(d, fr["bottom"], DARK2)
for uv in ([88, 96], [96, 96], [104, 96], [88, 104], [96, 104], [104, 104]):
    fr = face_rects(uv, [1, 4, 1])
    for rect in fr.values():
        fill(d, rect, DARK)
    fill(d, fr["bottom"], PURPLE)
# --- tail segments: dark with purple veins ---
for uv, sz in (([0, 124], [12, 14, 8]), ([44, 124], [10, 10, 7]), ([82, 124], [8, 8, 6])):
    fr = face_rects(uv, sz)
    for rect in fr.values():
        fill(d, rect, DARK)
    for f in ("front", "back"):
        vgrad(tex, fr[f], DARK2, DARK)
        fx, fy, fw, fh = fr[f]
        for vx in range(fx + 2, fx + fw - 1, 4):
            d.line([vx, fy + 1, vx + 1, fy + fh - 2], fill=PURPLE_D, width=1)
    speckle(tex, fr["front"], DARK3, 14, rnd)
# tail tip spike
fr = face_rects([114, 124], [2, 6, 2])
for rect in fr.values():
    fill(d, rect, PURPLE_D)
fill(d, fr["bottom"], PURPLE_BR)
# --- coil + base ring: dark with purple ring lines ---
for uv, sz in (([0, 150], [16, 4, 12]), ([0, 170], [18, 2, 14])):
    fr = face_rects(uv, sz)
    for rect in fr.values():
        fill(d, rect, DARK)
    fill(d, fr["top"], DARK2)
    tx, ty, tw, th = fr["top"]
    d.rectangle([tx, ty, tx + tw - 1, ty], fill=PURPLE_D)
    d.rectangle([tx, ty + th - 1, tx + tw - 1, ty + th - 1], fill=PURPLE_D)
tex.convert("RGB").save(os.path.join(RP, "textures", "entity", "rika.png"))
print("rika.png 256x256 saved")

# --- glow layer: transparent except the parts that shine in the dark ---
glow = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
# chest core (same UV as main) — all faces glow, front brightest
fr = face_rects([90, 0], [6, 8, 2])
for rect in fr.values():
    fill(gd, rect, PURPLE_GL + (140,))
fill(gd, fr["front"], PURPLE_GL + (170,))
cx, cy, cw, ch = fr["front"]
gd.rectangle([cx + 1, cy + 2, cx + cw - 2, cy + ch - 3], fill=(230, 200, 255, 210))
# red eyes
fr = face_rects([0, 28], [14, 10, 12])
fx, fy, fw, fh = fr["front"]
gd.rectangle([fx + 2, fy + 3, fx + 5, fy + 5], fill=RED_BR + (200,))
gd.rectangle([fx + 8, fy + 3, fx + 11, fy + 5], fill=RED_BR + (200,))
# horn tips — all faces
for uv in ([144, 32], [144, 40], [144, 48], [144, 56]):
    fr = face_rects(uv, [2, 5, 2])
    for rect in fr.values():
        fill(gd, rect, PURPLE_GL + (120,))
# tail veins (front + back faces)
for uv, sz in (([0, 124], [12, 14, 8]), ([44, 124], [10, 10, 7]), ([82, 124], [8, 8, 6])):
    fr = face_rects(uv, sz)
    for face in ("front", "back"):
        fx, fy, fw, fh = fr[face]
        for vx in range(fx + 2, fx + fw - 1, 4):
            gd.line([vx, fy + 1, vx + 1, fy + fh - 2], fill=PURPLE_GL + (130,), width=1)
# claw tips
for uv in ([88, 96], [96, 96], [104, 96], [88, 104], [96, 104], [104, 104]):
    fr = face_rects(uv, [1, 4, 1])
    fill(gd, fr["bottom"], PURPLE_GL + (120,))
# base ring glow
fr = face_rects([0, 170], [18, 2, 14])
tx, ty, tw, th = fr["top"]
gd.rectangle([tx, ty, tx + tw - 1, ty], fill=PURPLE_GL + (110,))
gd.rectangle([tx, ty + th - 1, tx + tw - 1, ty + th - 1], fill=PURPLE_GL + (110,))
glow.save(os.path.join(RP, "textures", "entity", "rika_glow.png"))
print("rika_glow.png 256x256 RGBA saved")

# ================================================================ KATANA GEOMETRY (64x64 texture)
katana_geo = {
    "format_version": "1.21.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.rika.katana",
            "texture_width": 64, "texture_height": 64,
            "visible_bounds_width": 2, "visible_bounds_height": 3,
            "visible_bounds_offset": [0, 1.2, 0]
        },
        "bones": [
            {"name": "hilt", "pivot": [0, 0, 0], "cubes": [
                cube([-1, 0, -1], [2, 12, 2], [0, 0]),
                cube([-1, 0, -1], [2, 12, 2], [0, 0], inflate=0.2),
                cube([-1, -2, -1], [2, 2, 2], [40, 0]),          # pommel cap
                cube([-1, 3, -1], [2, 1, 2], [40, 6], inflate=0.15),   # wrap bands
                cube([-1, 8, -1], [2, 1, 2], [40, 10], inflate=0.15),
            ]},
            {"name": "guard", "pivot": [0, 12, 0], "cubes": [
                cube([-2, 12, -2], [4, 2, 4], [8, 0]),
                cube([-2, 13, -2], [4, 1, 4], [48, 0], inflate=0.2),   # gold rim
            ]},
            {"name": "blade", "pivot": [0, 14, 0], "cubes": [
                cube([-1, 14, -1], [2, 26, 2], [16, 0]),
                cube([-0.5, 40, -0.5], [1, 2, 1], [24, 0]),
                cube([0.9, 14, -1], [0.5, 26, 2], [48, 6]),       # hamon edge strip
            ]},
            {"name": "saya", "pivot": [3, 0, 0], "rotation": [0, 0, 12], "cubes": [
                cube([2, 0, -1], [2, 30, 2], [32, 0]),
                cube([2, 6, -1], [2, 2, 2], [54, 36], inflate=0.2),    # white cord bands
                cube([2, 20, -1], [2, 2, 2], [54, 42], inflate=0.2),
            ]}
        ]
    }]
}
w(os.path.join(RP, "models", "item", "katana_rika.geo.json"), katana_geo)

# --- katana 3D texture 64x64 (note: guard/blade template regions overlap at
# x16-24,y0-6 by design, as in v1 — the overlap paints gold, reads as guard) ---
k = Image.new("RGB", (64, 64), (0, 0, 0))
kd = ImageDraw.Draw(k)
# blade first (silver gradient + blue spine + white edge)
fr = face_rects([16, 0], [2, 26, 2])
for rect in fr.values():
    vgrad(k, rect, SILVER_LT, SILVER)
kd.rectangle([16, 0, 23, 27], fill=SILVER)
kd.rectangle([16, 0, 17, 27], fill=BLUE)          # spine
kd.rectangle([22, 0, 23, 27], fill=WHITE)         # cutting edge
# hilt: red with diagonal wrap shading
fr = face_rects([0, 0], [2, 12, 2])
for rect in fr.values():
    fill(kd, rect, RED)
for yy in range(0, 14, 3):
    kd.line([0, yy, 8, yy + 2], fill=RED_DK, width=1)
# guard: gold with darker border
fr = face_rects([8, 0], [4, 2, 4])
for rect in fr.values():
    fill(kd, rect, GOLD)
kd.rectangle([8, 0, 23, 0], fill=GOLD_DK)
kd.rectangle([8, 5, 23, 5], fill=GOLD_DK)
# tip
fr = face_rects([24, 0], [1, 2, 1])
for rect in fr.values():
    fill(kd, rect, WHITE)
# saya: black with purple sheen
fr = face_rects([32, 0], [2, 30, 2])
for rect in fr.values():
    fill(kd, rect, BLACK)
kd.rectangle([32, 0, 33, 31], fill=(58, 40, 90))
# pommel / wrap bands / rim / hamon / cords
for rect in face_rects([40, 0], [2, 2, 2]).values():
    fill(kd, rect, GOLD_DK)
for uv in ([40, 6], [40, 10]):
    for rect in face_rects(uv, [2, 1, 2]).values():
        fill(kd, rect, RED_DK)
for rect in face_rects([48, 0], [4, 1, 4]).values():
    fill(kd, rect, GOLD)
for rect in face_rects([48, 6], [0.5, 26, 2]).values():
    fill(kd, rect, WHITE)
for uv in ([54, 36], [54, 42]):
    for rect in face_rects(uv, [2, 2, 2]).values():
        fill(kd, rect, IVORY)
k.save(os.path.join(RP, "textures", "katana_rika.png"))
print("katana_rika.png 64x64 saved")

# ================================================================ ITEM ICONS (32x32)
# --- katana icon: diagonal blade, gold guard, red hilt ---
ic = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
idraw = ImageDraw.Draw(ic)
idraw.line([4, 28, 27, 5], fill=SILVER + (255,), width=4)
idraw.line([4, 28, 27, 5], fill=SILVER_LT + (255,), width=2)
idraw.line([5, 27, 26, 6], fill=BLUE + (255,), width=1)
idraw.line([25, 7, 28, 4], fill=WHITE + (255,), width=2)   # tip shine
idraw.rectangle([7, 21, 12, 26], fill=GOLD + (255,))        # guard
idraw.rectangle([7, 21, 12, 22], fill=GOLD_DK + (255,))
idraw.line([3, 29, 8, 24], fill=RED + (255,), width=5)      # hilt
idraw.line([3, 29, 8, 24], fill=RED_DK + (255,), width=2)
idraw.rectangle([2, 28, 4, 30], fill=GOLD_DK + (255,))       # pommel
ic.save(os.path.join(RP, "textures", "item", "katana_rika.png"))

# --- head icon: pale face, horns, red eyes, teeth ---
h = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
hd = ImageDraw.Draw(h)
hd.rectangle([6, 4, 25, 27], fill=PALE + (255,))
hd.rectangle([6, 4, 25, 9], fill=PALE_DK + (255,))          # hair/top
hd.rectangle([6, 0, 10, 5], fill=DARK + (255,))             # horn L
hd.rectangle([21, 0, 25, 5], fill=DARK + (255,))            # horn R
hd.rectangle([9, 0, 10, 2], fill=PURPLE + (255,))           # horn tips
hd.rectangle([21, 0, 22, 2], fill=PURPLE + (255,))
hd.rectangle([10, 12, 14, 15], fill=RED + (255,))           # red eyes
hd.rectangle([17, 12, 21, 15], fill=RED + (255,))
hd.rectangle([11, 13, 13, 14], fill=RED_BR + (255,))
hd.rectangle([18, 13, 20, 14], fill=RED_BR + (255,))
hd.rectangle([8, 20, 23, 27], fill=WHITE + (255,))          # teeth
for x in (10, 13, 16, 19, 22):
    hd.line([x, 20, x, 27], fill=PALE_SH + (255,))
hd.rectangle([8, 20, 23, 21], fill=DARK + (255,))           # mouth line
h.save(os.path.join(RP, "textures", "item", "cabeca_rika.png"))
print("item icons 32x32 saved")

# ================================================================ PACK ICONS (256x256)
FONT_BIG = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def pack_icon(dest):
    p = Image.new("RGB", (256, 256), (16, 6, 30))
    pd = ImageDraw.Draw(p)
    # vertical gradient background
    for yy in range(256):
        t = yy / 255
        c = (int(16 + 26 * t), int(6 + 10 * t), int(30 + 34 * t))
        pd.line([0, yy, 255, yy], fill=c)
    # purple glow dots + stars
    for _ in range(90):
        x, y = rnd.randint(0, 250), rnd.randint(0, 250)
        r = rnd.choice([1, 2, 2, 3])
        pd.ellipse([x, y, x + r, y + r], fill=PURPLE_D if rnd.random() < 0.7 else PURPLE)
    for _ in range(8):
        x, y = rnd.randint(10, 240), rnd.randint(10, 200)
        pd.line([x - 4, y, x + 4, y], fill=PURPLE_BR, width=1)
        pd.line([x, y - 4, x, y + 4], fill=PURPLE_BR, width=1)
    # glow halo behind the head
    pd.ellipse([48, 18, 208, 178], outline=PURPLE, width=3)
    # Rika head: pale angular face
    pd.polygon([(128, 22), (196, 78), (188, 168), (128, 208), (68, 168), (60, 78)], fill=PALE)
    pd.polygon([(128, 22), (196, 78), (188, 168), (128, 208), (68, 168), (60, 78)], outline=PALE_DK)
    # horns
    pd.polygon([(78, 62), (66, 8), (92, 52)], fill=DARK)
    pd.polygon([(178, 62), (190, 8), (164, 52)], fill=DARK)
    pd.polygon([(66, 8), (70, 26), (76, 30)], fill=PURPLE)
    pd.polygon([(190, 8), (186, 26), (180, 30)], fill=PURPLE)
    # jaw line + teeth
    pd.rectangle([96, 138, 160, 146], fill=DARK)
    pd.rectangle([94, 146, 162, 172], fill=WHITE)
    for x in (102, 116, 130, 144, 156):
        pd.line([x, 146, x, 172], fill=PALE_SH)
    # red eyes
    pd.ellipse([88, 96, 114, 114], fill=RED)
    pd.ellipse([142, 96, 168, 114], fill=RED)
    pd.ellipse([96, 101, 106, 110], fill=RED_BR)
    pd.ellipse([150, 101, 160, 110], fill=RED_BR)
    # chest core glow
    pd.ellipse([118, 196, 138, 214], fill=PURPLE_BR)
    # katana diagonal
    pd.line([18, 238, 228, 28], fill=SILVER, width=7)
    pd.line([18, 238, 228, 28], fill=SILVER_LT, width=3)
    pd.line([18, 238, 52, 204], fill=RED, width=9)
    pd.rectangle([46, 196, 64, 214], fill=GOLD)
    # title
    try:
        f_big = ImageFont.truetype(FONT_BIG, 30)
        f_small = ImageFont.truetype(FONT_BIG, 13)
    except Exception:
        f_big = ImageFont.load_default(); f_small = ImageFont.load_default()
    pd.text((128, 212), "RIKAR", font=f_big, fill=WHITE, anchor="ma",
            stroke_width=2, stroke_fill=PURPLE_D)
    pd.text((128, 243), "0neajx", font=f_small, fill=PURPLE_BR, anchor="ma")
    p.save(os.path.join(dest, "pack_icon.png"))

pack_icon(BP)
pack_icon(RP)
print("pack icons saved")

# ================================================================ ANIMATIONS
ALL_BONES = BONE_ORDER

def CM(v):
    """Catmull-Rom smoothed keyframe (Blockbench export form)."""
    return {"post": list(v), "lerp_mode": "catmullrom"}

def rise(bones, keyframes):
    """Position keyframes per bone: list of (time, y) shared by all bones."""
    out = {}
    for b in bones:
        out[b] = {"position": {str(t): [0, y, 0] for t, y in keyframes}}
    return out

A = {}

# ---- idle: 4s loop, breathing + slow look-around + tail wave ----
A["animation.rika.idle"] = {"loop": True, "animation_length": 4.0, "bones": {
    "body": {
        "rotation": {"0.0": [0, 0, 0], "1.0": CM([2, 0, 0]), "2.0": CM([0, 0, 0]),
                     "3.0": CM([-1, 0, 0]), "4.0": [0, 0, 0]},
        "position": {"0.0": [0, 0, 0], "1.0": CM([0, 0.6, 0]), "2.0": CM([0, 0, 0]),
                     "3.0": CM([0, 0.6, 0]), "4.0": [0, 0, 0]},
        "scale": {"0.0": [1, 1, 1], "2.0": CM([1.03, 1.02, 1.03]), "4.0": [1, 1, 1]},
    },
    "head": {"rotation": {"0.0": [0, -6, 0], "1.0": CM([1, 0, 0]), "2.0": CM([0, 6, 0]),
                          "3.0": CM([-1, 2, 0]), "4.0": [0, -6, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "1.0": CM([8, 0, 0]), "2.0": CM([0, 0, 0]),
                         "3.0": CM([8, 0, 0]), "4.0": [0, 0, 0]}},
    "horn_l1": {"rotation": {"0.0": [0, 0, 0], "2.0": CM([0, 0, 2]), "4.0": [0, 0, 0]}},
    "horn_r1": {"rotation": {"0.0": [0, 0, 0], "2.0": CM([0, 0, -2]), "4.0": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [4, 0, 6], "1.0": CM([-2, 0, 7]), "2.0": CM([4, 0, 6]),
                         "3.0": CM([-2, 0, 7]), "4.0": [4, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [-2, 0, -6], "1.0": CM([4, 0, -7]), "2.0": CM([-2, 0, -6]),
                         "3.0": CM([4, 0, -7]), "4.0": [-2, 0, -6]}},
    "claw_l": {"rotation": {"0.0": [0, 0, 0], "2.0": CM([-6, 0, 0]), "4.0": [0, 0, 0]}},
    "claw_r": {"rotation": {"0.0": [-6, 0, 0], "2.0": CM([0, 0, 0]), "4.0": [-6, 0, 0]}},
    "tail1": {"rotation": {"0.0": [0, -4, 0], "2.0": CM([0, 4, 0]), "4.0": [0, -4, 0]}},
    "tail2": {"rotation": {"0.0": [0, 8, 0], "1.0": CM([0, 0, 0]), "2.0": CM([0, -8, 0]),
                         "3.0": CM([0, 0, 0]), "4.0": [0, 8, 0]}},
    "tail3": {"rotation": {"0.0": [0, -10, 0], "2.0": CM([0, 10, 0]), "4.0": [0, -10, 0]}},
    "coil": {"scale": {"0.0": [1, 1, 1], "2.0": CM([1.04, 1, 1.04]), "4.0": [1, 1, 1]}},
}}

# ---- walk: 1.2s loop, arm swing + bob + tail counter-sway ----
A["animation.rika.walk"] = {"loop": True, "animation_length": 1.2, "bones": {
    "body": {
        "rotation": {"0.0": [5, 0, 0], "0.3": CM([2, 0, 2]), "0.6": CM([5, 0, 0]),
                     "0.9": CM([2, 0, -2]), "1.2": [5, 0, 0]},
        "position": {"0.0": [0, 0, 0], "0.3": CM([0, 1, 0]), "0.6": CM([0, 0, 0]),
                     "0.9": CM([0, 1, 0]), "1.2": [0, 0, 0]},
    },
    "head": {"rotation": {"0.0": [0, 0, 0], "0.6": CM([2, 0, 0]), "1.2": [0, 0, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.6": CM([4, 0, 0]), "1.2": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [-35, 0, 6], "0.6": CM([35, 0, 6]), "1.2": [-35, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [35, 0, -6], "0.6": CM([-35, 0, -6]), "1.2": [35, 0, -6]}},
    "claw_l": {"rotation": {"0.0": [0, 0, 0], "0.6": CM([-12, 0, 0]), "1.2": [0, 0, 0]}},
    "claw_r": {"rotation": {"0.0": [-12, 0, 0], "0.6": CM([0, 0, 0]), "1.2": [-12, 0, 0]}},
    "tail1": {"rotation": {"0.0": [0, -6, 0], "0.6": CM([0, 6, 0]), "1.2": [0, -6, 0]}},
    "tail2": {"rotation": {"0.0": [0, 10, 0], "0.6": CM([0, -10, 0]), "1.2": [0, 10, 0]}},
    "tail3": {"rotation": {"0.0": [0, -12, 0], "0.6": CM([0, 12, 0]), "1.2": [0, -12, 0]}},
}}

# ---- fly: 2s loop, leaned-forward glide + streamed tail ----
A["animation.rika.fly"] = {"loop": True, "animation_length": 2.0, "bones": {
    "body": {
        "rotation": {"0.0": [18, 0, 0], "0.5": CM([22, 0, 1]), "1.0": CM([18, 0, 0]),
                     "1.5": CM([22, 0, -1]), "2.0": [18, 0, 0]},
        "position": {"0.0": [0, 0, 0], "0.5": CM([0, 1, 0]), "1.0": CM([0, 0, 0]),
                     "1.5": CM([0, 1, 0]), "2.0": [0, 0, 0]},
    },
    "head": {"rotation": {"0.0": [-8, 0, 0], "1.0": CM([-6, 0, 0]), "2.0": [-8, 0, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "1.0": CM([6, 0, 0]), "2.0": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [-70, 0, 40], "1.0": CM([-60, 0, 42]), "2.0": [-70, 0, 40]}},
    "arm_r": {"rotation": {"0.0": [-70, 0, -40], "1.0": CM([-60, 0, -42]), "2.0": [-70, 0, -40]}},
    "claw_l": {"rotation": {"0.0": [-10, 0, 0], "1.0": CM([-4, 0, 0]), "2.0": [-10, 0, 0]}},
    "claw_r": {"rotation": {"0.0": [-10, 0, 0], "1.0": CM([-4, 0, 0]), "2.0": [-10, 0, 0]}},
    "tail1": {"rotation": {"0.0": [-14, 0, 0], "1.0": CM([-10, 0, 0]), "2.0": [-14, 0, 0]}},
    "tail2": {"rotation": {"0.0": [-20, 0, 0], "1.0": CM([-16, 0, 0]), "2.0": [-20, 0, 0]}},
    "tail3": {"rotation": {"0.0": [-26, 0, 0], "0.5": CM([-22, 0, 0]), "1.0": CM([-26, 0, 0]),
                         "1.5": CM([-22, 0, 0]), "2.0": [-26, 0, 0]}},
}}

# ---- attack: 0.7s, wind-up -> claw swipe -> recover, particles + whoosh ----
A["animation.rika.attack"] = {"animation_length": 0.7, "bones": {
    "body": {"rotation": {"0.0": [0, 0, 0], "0.15": [4, 10, 0], "0.3": [12, -14, 0], "0.7": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.15": [0, 8, 0], "0.3": [8, -6, 0], "0.7": [0, 0, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.3": [38, 0, 0], "0.7": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [4, 0, 6], "0.15": [-20, 0, 14], "0.3": [-50, 0, 24], "0.7": [4, 0, 6]}},
    "claw_l": {"rotation": {"0.0": [0, 0, 0], "0.3": [-25, 0, 0], "0.7": [0, 0, 0]}},
    "arm_r": {"rotation": {"0.0": [-30, 0, -6], "0.15": [10, 0, -10], "0.3": [-130, 0, -24], "0.7": [-30, 0, -6]}},
    "claw_r": {"rotation": {"0.0": [0, 0, 0], "0.15": [10, 0, 0], "0.3": [-55, 0, 0], "0.7": [0, 0, 0]}},
    "tail2": {"rotation": {"0.0": [0, 0, 0], "0.3": [0, 14, 0], "0.7": [0, 0, 0]}},
    "tail3": {"rotation": {"0.0": [0, 0, 0], "0.3": [0, 20, 0], "0.7": [0, 0, 0]}},
}, "particle_effects": {
    "0.3": [{"effect": "cursed_burst", "locator": "claw", "bind_to_actor": True}],
}, "sound_effects": {
    "0.15": [{"effect": "swing", "locator": "claw"}],
}}

# ---- scream: 2.4s, arms up, jaw wide, shake while holding, particles + sounds ----
A["animation.rika.scream"] = {"animation_length": 2.4, "bones": {
    "body": {"rotation": {"0.0": [0, 0, 0], "0.5": [-12, 0, 0], "0.8": [-12, 0, 2],
                         "1.1": [-12, 0, -2], "1.4": [-12, 0, 2], "1.7": [-12, 0, 0], "2.4": [0, 0, 0]},
             "position": {"0.0": [0, 0, 0], "0.5": [0, 1, 0], "1.7": [0, 1, 0], "2.4": [0, 0, 0]}},
    "head": {"rotation": {"0.0": [0, 0, 0], "0.5": [-25, 0, 0], "0.8": [-25, 2, 0],
                         "1.1": [-25, -2, 0], "1.4": [-25, 2, 0], "1.7": [-25, 0, 0], "2.4": [0, 0, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.5": [75, 0, 0], "1.7": [75, 0, 0], "2.4": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [4, 0, 6], "0.5": [-160, 0, 35], "0.8": [-160, 0, 38],
                          "1.1": [-160, 0, 32], "1.4": [-160, 0, 38], "1.7": [-160, 0, 35], "2.4": [4, 0, 6]}},
    "arm_r": {"rotation": {"0.0": [-2, 0, -6], "0.5": [-160, 0, -35], "0.8": [-160, 0, -38],
                          "1.1": [-160, 0, -32], "1.4": [-160, 0, -38], "1.7": [-160, 0, -35], "2.4": [-2, 0, -6]}},
    "claw_l": {"rotation": {"0.0": [0, 0, 0], "0.5": [-30, 0, 0], "1.7": [-30, 0, 0], "2.4": [0, 0, 0]}},
    "claw_r": {"rotation": {"0.0": [0, 0, 0], "0.5": [-30, 0, 0], "1.7": [-30, 0, 0], "2.4": [0, 0, 0]}},
    "horn_l1": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 0, 6], "1.7": [0, 0, 6], "2.4": [0, 0, 0]}},
    "horn_r1": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 0, -6], "1.7": [0, 0, -6], "2.4": [0, 0, 0]}},
    "tail2": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 18, 0], "1.7": [0, 18, 0], "2.4": [0, 0, 0]}},
    "tail3": {"rotation": {"0.0": [0, 0, 0], "0.5": [0, 26, 0], "1.7": [0, 26, 0], "2.4": [0, 0, 0]}},
}, "particle_effects": {
    "0.5": [{"effect": "cursed_burst", "locator": "mouth", "bind_to_actor": True},
            {"effect": "cursed_flame", "locator": "eyes", "bind_to_actor": True}],
}, "sound_effects": {
    "0.4": [{"effect": "scream", "locator": "mouth"}],
    "0.5": [{"effect": "roar", "locator": "mouth"}],
}}

# ---- emerge: 3.5s slow dramatic rise, staged (coil -> tail -> body), particles + sounds ----
emerge = rise(ALL_BONES, [(0.0, -52), (3.0, 0), (3.5, 0)])
emerge["coil"] = {"position": {"0.0": [0, -52, 0], "0.4": CM([0, -20, 0]), "1.2": [0, 0, 0]},
                  "scale": {"1.2": [1.3, 0.6, 1.3], "1.6": [1, 1, 1]}}
emerge["tail3"] = {"position": {"0.0": [0, -52, 0], "0.5": CM([0, -30, 0]), "1.8": [0, 0, 0]}}
emerge["tail2"] = {"position": {"0.0": [0, -52, 0], "0.6": CM([0, -26, 0]), "2.0": [0, 0, 0]}}
emerge["tail1"] = {"position": {"0.0": [0, -52, 0], "0.8": CM([0, -20, 0]), "2.2": [0, 0, 0]}}
for b in ("body", "head", "jaw", "horn_l1", "horn_l2", "horn_r1", "horn_r2",
          "arm_l", "claw_l", "arm_r", "claw_r"):
    emerge[b] = {"position": {"0.0": [0, -52, 0], "1.0": CM([0, -34, 0]),
                              "2.2": CM([0, -6, 0]), "3.0": [0, 0, 0], "3.5": [0, 0, 0]}}
emerge["body"]["rotation"] = {"0.0": [0, 0, 0], "2.2": CM([-6, 0, 0]), "3.0": [0, 0, 0], "3.5": [0, 0, 0]}
emerge["head"]["rotation"] = {"0.0": [0, 0, 0], "2.2": CM([-14, 0, 0]), "3.0": [0, 0, 0], "3.5": [0, 0, 0]}
emerge["jaw"]["rotation"] = {"0.0": [0, 0, 0], "1.8": CM([50, 0, 0]), "2.6": CM([20, 0, 0]), "3.5": [0, 0, 0]}
emerge["arm_l"]["rotation"] = {"0.0": [-160, 0, 20], "1.6": CM([-130, 0, 20]),
                               "2.4": CM([-60, 0, 12]), "3.0": [4, 0, 6], "3.5": [4, 0, 6]}
emerge["arm_r"]["rotation"] = {"0.0": [-160, 0, -20], "1.6": CM([-130, 0, -20]),
                               "2.4": CM([-60, 0, -12]), "3.0": [-2, 0, -6], "3.5": [-2, 0, -6]}
emerge["claw_l"]["rotation"] = {"0.0": [0, 0, 0], "2.4": CM([-20, 0, 0]), "3.5": [0, 0, 0]}
emerge["claw_r"]["rotation"] = {"0.0": [0, 0, 0], "2.4": CM([-20, 0, 0]), "3.5": [0, 0, 0]}
A["animation.rika.emerge"] = {"animation_length": 3.5, "bones": emerge,
    "particle_effects": {
        "0.0": [{"effect": "cursed_burst", "locator": "ground", "bind_to_actor": True}],
        "1.0": [{"effect": "cursed_flame", "locator": "chest", "bind_to_actor": True}],
    },
    "sound_effects": {
        "0.0": [{"effect": "summon", "locator": "ground"}],
        "2.6": [{"effect": "growl", "locator": "mouth"}],
    }}

# ---- coil: 2.5s loop, curled guard pose, slow breathing ----
A["animation.rika.coil"] = {"loop": True, "animation_length": 2.5, "bones": {
    "body": {"rotation": {"0.0": [12, 0, 0], "2.5": [12, 0, 0]},
             "position": {"0.0": [0, -8, 0], "2.5": [0, -8, 0]},
             "scale": {"0.0": [1, 1, 1], "1.25": CM([1.02, 1.03, 1.02]), "2.5": [1, 1, 1]}},
    "head": {"rotation": {"0.0": [10, -8, 0], "1.25": CM([10, 8, 0]), "2.5": [10, -8, 0]},
             "position": {"0.0": [0, -8, 0], "2.5": [0, -8, 0]}},
    "jaw": {"rotation": {"0.0": [0, 0, 0], "1.25": CM([5, 0, 0]), "2.5": [0, 0, 0]}},
    "arm_l": {"rotation": {"0.0": [-40, 0, 30], "2.5": [-40, 0, 30]}},
    "arm_r": {"rotation": {"0.0": [-40, 0, -30], "2.5": [-40, 0, -30]}},
    "tail2": {"rotation": {"0.0": [0, -6, 0], "1.25": CM([0, 6, 0]), "2.5": [0, -6, 0]}},
    "tail3": {"rotation": {"0.0": [0, -10, 0], "1.25": CM([0, 10, 0]), "2.5": [0, -10, 0]}},
}}

# ---- despawn: 2s sink back into the shadow, particles + sound ----
despawn = rise(ALL_BONES, [(0.0, 0), (1.2, -10), (2.0, -52)])
despawn["jaw"] = {"position": {"0.0": [0, 0, 0], "1.2": CM([0, -10, 0]), "2.0": [0, -52, 0]},
                  "rotation": {"0.0": [0, 0, 0], "0.6": CM([45, 0, 0]), "1.4": CM([10, 0, 0]), "2.0": [0, 0, 0]}}
despawn["arm_l"] = {"position": {"0.0": [0, 0, 0], "1.2": CM([0, -10, 0]), "2.0": [0, -52, 0]},
                    "rotation": {"0.0": [4, 0, 6], "0.6": CM([-60, 0, 20]), "2.0": [4, 0, 6]}}
despawn["arm_r"] = {"position": {"0.0": [0, 0, 0], "1.2": CM([0, -10, 0]), "2.0": [0, -52, 0]},
                    "rotation": {"0.0": [-2, 0, -6], "0.6": CM([-60, 0, -20]), "2.0": [-2, 0, -6]}}
A["animation.rika.despawn"] = {"animation_length": 2.0, "bones": despawn,
    "particle_effects": {
        "0.0": [{"effect": "cursed_flame", "locator": "chest", "bind_to_actor": True}],
    },
    "sound_effects": {
        "0.0": [{"effect": "vanish", "locator": "chest"}],
    }}

anims = {"format_version": "1.10.0", "animations": A}
w(os.path.join(RP, "animations", "rika.animation.json"), anims)
print("animations: %d" % len(A))

# ================================================================ CONTROLLER
def state(anims_list, transitions, blend):
    s = {"animations": anims_list, "blend_transition": blend}
    if transitions:
        s["transitions"] = [{k: v} for k, v in transitions]
    return s

controller = {
    "format_version": "1.10.0",
    "animation_controllers": {
        "controller.animation.rika": {
            "initial_state": "emerge",
            "states": {
                "emerge": state(["emerge"], [("query.all_animations_finished", "idle")], 0.5),
                "idle": state(["idle"], [
                    ("query.is_roaring", "scream"),
                    ("query.is_moving", "walk"),
                    ("query.is_attacking", "attack"),
                    ("!query.is_on_ground", "fly"),
                ], 0.3),
                "walk": state(["walk"], [
                    ("query.is_roaring", "scream"),
                    ("!query.is_moving", "idle"),
                    ("query.is_attacking", "attack"),
                    ("!query.is_on_ground", "fly"),
                ], 0.3),
                "fly": state(["fly"], [
                    ("query.is_roaring", "scream"),
                    ("query.is_on_ground && query.is_moving", "walk"),
                    ("query.is_on_ground && !query.is_moving", "idle"),
                    ("query.is_attacking", "attack"),
                ], 0.3),
                "attack": state(["attack"], [("query.all_animations_finished", "idle")], 0.15),
                "scream": state(["scream"], [("query.all_animations_finished", "idle")], 0.2),
                "coil": state(["coil"], [("query.is_moving", "walk")], 0.3),
            }
        }
    }
}
w(os.path.join(RP, "animation_controllers", "rika.controller.json"), controller)

# ================================================================ CLIENT ENTITY
client_entity = {
    "format_version": "1.10.0",
    "minecraft:client_entity": {
        "description": {
            "identifier": "rika:rika",
            "materials": {"default": "entity_alphatest", "glow": "entity_emissive_alpha"},
            "textures": {
                "default": "textures/entity/rika",
                "glow": "textures/entity/rika_glow"
            },
            "geometry": {"default": "geometry.rika"},
            "animations": {
                "idle": "animation.rika.idle",
                "walk": "animation.rika.walk",
                "fly": "animation.rika.fly",
                "attack": "animation.rika.attack",
                "scream": "animation.rika.scream",
                "emerge": "animation.rika.emerge",
                "coil": "animation.rika.coil",
                "despawn": "animation.rika.despawn"
            },
            "animation_controllers": [{"default": "controller.animation.rika"}],
            "render_controllers": ["controller.render.rika"],
            "particle_effects": {
                "cursed_flame": "rika:cursed_flame",
                "cursed_burst": "rika:cursed_burst"
            },
            "sound_effects": {
                "ambient": "mob.ghast.moan",
                "hurt": "mob.ghast.scream",
                "death": "mob.enderdragon.growl",
                "scream": "mob.ghast.scream",
                "roar": "mob.enderdragon.growl",
                "summon": "mob.wither.spawn",
                "swing": "mob.enderdragon.flap",
                "vanish": "mob.ghast.moan",
                "growl": "mob.enderdragon.growl"
            },
            "spawn_egg": {
                "texture": "rika_spawn_egg",
                "base_color": "#E8E8F0",
                "overlay_color": "#7B2FF7"
            }
        }
    }
}
w(os.path.join(RP, "entity", "rika.entity.json"), client_entity)

# ================================================================ RENDER CONTROLLER (2 layers: body + glow)
render = {
    "format_version": "1.10.0",
    "render_controllers": {
        "controller.render.rika": {
            "geometry": "Geometry.default",
            "materials": [
                {"*": "Material.default"},
                {"*": "Material.glow"}
            ],
            "textures": [
                "Texture.default",
                "Texture.glow"
            ]
        }
    }
}
w(os.path.join(RP, "render_controllers", "rika.render.json"), render)

# ================================================================ PARTICLES
os.makedirs(os.path.join(RP, "particles"), exist_ok=True)
# --- particle texture: soft lavender 4-point star / glowing mote (16x16) ---
pm = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
pd = ImageDraw.Draw(pm)
cx, cy = 8, 8
for r in range(7, 0, -1):
    a = int(255 * (1 - r / 8) ** 1.5)
    pd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(226, 200, 255, a))
pd.polygon([(8, 0), (9, 7), (16, 8), (9, 9), (8, 16), (7, 9), (0, 8), (7, 7)], fill=(240, 225, 255, 230))
pd.ellipse([6, 6, 10, 10], fill=(255, 255, 255, 255))
pm.save(os.path.join(RP, "textures", "particle", "cursed_mote.png"))

cursed_flame = {
    "format_version": "1.10.0",
    "particle_effect": {
        "description": {
            "identifier": "rika:cursed_flame",
            "basic_render_parameters": {
                "material": "particles_alpha",
                "texture": "textures/particle/cursed_mote"
            }
        },
        "components": {
            "minecraft:emitter_rate_steady": {"spawn_rate": 24, "max_num_particles": 120},
            "minecraft:emitter_lifetime_once": {"active_time": 1.5},
            "minecraft:emitter_shape_box": {
                "offset": [0, 0.5, 0],
                "half_dimensions": [0.8, 0.2, 0.8]
            },
            "minecraft:particle_lifetime_expression": {"max_lifetime": 1.2},
            "minecraft:particle_initial_speed": [
                "math.random(-0.3, 0.3)", "math.random(0.8, 1.6)", "math.random(-0.3, 0.3)"],
            "minecraft:particle_motion_dynamic": {
                "linear_drag_coefficient": 0.5,
                "linear_acceleration": [0, 0.3, 0]
            },
            "minecraft:particle_appearance_billboard": {
                "size": [0.15, 0.15],
                "facing_camera_mode": "rotate_xyz"
            },
            "minecraft:particle_appearance_tinting": {"color": [0.62, 0.25, 1.0, 1.0]}
        }
    }
}
w(os.path.join(RP, "particles", "cursed_flame.json"), cursed_flame)

cursed_burst = {
    "format_version": "1.10.0",
    "particle_effect": {
        "description": {
            "identifier": "rika:cursed_burst",
            "basic_render_parameters": {
                "material": "particles_alpha",
                "texture": "textures/particle/cursed_mote"
            }
        },
        "components": {
            "minecraft:emitter_rate_instant": {"num_particles": 48},
            "minecraft:emitter_lifetime_once": {"active_time": 0.2},
            "minecraft:emitter_shape_sphere": {
                "offset": [0, 0, 0],
                "radius": 0.4,
                "direction": ["math.random(-1, 1)", "math.random(-0.2, 1)", "math.random(-1, 1)"]
            },
            "minecraft:particle_lifetime_expression": {"max_lifetime": 0.9},
            "minecraft:particle_initial_speed": 3.5,
            "minecraft:particle_motion_dynamic": {"linear_drag_coefficient": 2},
            "minecraft:particle_appearance_billboard": {
                "size": [0.2, 0.2],
                "facing_camera_mode": "rotate_xyz"
            },
            "minecraft:particle_appearance_tinting": {"color": [0.72, 0.35, 1.0, 1.0]}
        }
    }
}
w(os.path.join(RP, "particles", "cursed_burst.json"), cursed_burst)
print("particles: rika:cursed_flame, rika:cursed_burst")

# ================================================================ RP ITEMS / ATTACHABLE
attachable = {
    "format_version": "1.10.0",
    "minecraft:attachable": {
        "description": {
            "identifier": "rika:katana_rika",
            "materials": {"default": "entity_alphatest"},
            "textures": {"default": "textures/katana_rika"},
            "geometry": {"default": "geometry.rika.katana"},
            "render_controllers": ["controller.render.item_default"]
        }
    }
}
w(os.path.join(RP, "attachables", "katana_rika.json"), attachable)

rp_katana_item = {
    "format_version": "1.10.0",
    "minecraft:item": {
        "description": {"identifier": "rika:katana_rika"},
        "components": {
            "minecraft:icon": "rika_katana",
            "minecraft:render_offsets": {
                "main_hand": {
                    "first_person": {"position": [0, 0.05, 0], "rotation": [0, -90, 0], "scale": [1.0, 1.0, 1.0]},
                    "third_person": {"position": [0, 0.1, 0], "rotation": [0, -90, 0], "scale": [0.9, 0.9, 0.9]}
                },
                "off_hand": {
                    "first_person": {"position": [0, 0.05, 0], "rotation": [0, 90, 0], "scale": [1.0, 1.0, 1.0]},
                    "third_person": {"position": [0, 0.1, 0], "rotation": [0, 90, 0], "scale": [0.9, 0.9, 0.9]}
                }
            }
        }
    }
}
w(os.path.join(RP, "items", "katana_rika.json"), rp_katana_item)

rp_cabeca_item = {
    "format_version": "1.10.0",
    "minecraft:item": {
        "description": {"identifier": "rika:cabeca_rika"},
        "components": {"minecraft:icon": "rika_cabeca"}
    }
}
w(os.path.join(RP, "items", "cabeca_rika.json"), rp_cabeca_item)

# item_texture.json stays at textures/item_texture.json (v1.0.1 fix — NEVER at RP root)
item_texture = {
    "resource_pack_name": "rika",
    "texture_name": "atlas.items",
    "texture_data": {
        "rika_katana": {"textures": "textures/item/katana_rika"},
        "rika_cabeca": {"textures": "textures/item/cabeca_rika"},
        "rika_spawn_egg": {"textures": "textures/item/cabeca_rika"}
    }
}
w(os.path.join(RP, "textures", "item_texture.json"), item_texture)
print("RP items + attachable + item_texture done")

# ================================================================ FUNCTIONS (v2)
F = os.path.join(BP, "functions", "rika")
def fn(name, text):
    with open(os.path.join(F, name), "w", encoding="utf-8") as f:
        f.write(text)

fn("dar_itens.mcfunction",
"""# RIKAR 0neajx v2.0.0 — dá a katana e a cabeça da Rika (Criativo / comandos)
give @s rika:katana_rika 1
give @s rika:cabeca_rika 1
playsound random.levelup @s ~ ~ ~ 1 1
tellraw @s {"rawtext":[{"text":"§5§lRIKAR 0neajx §r§f— Katana da Rika e Cabeça da Rika recebidas! Usa a cabeça no chão para invocar a Rika."}]}
""")

fn("invocar.mcfunction",
"""# RIKAR 0neajx v2.0.0 — invoca a Rika (ela surge do chão em energia amaldiçoada roxa)
summon rika:rika ~ ~1 ~
playsound mob.wither.spawn @a ~ ~ ~ 1 0.7
playsound mob.ghast.scream @a ~ ~ ~ 1 0.7
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
particle rika:cursed_burst ~ ~1 ~
particle rika:cursed_flame ~ ~1 ~
particle minecraft:obsidian_glow_dust_particle ~ ~1 ~
particle minecraft:enchanting_table_particle ~ ~1.5 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA DESPERTOU"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA §r§fdespertou! Usa a Katana da Rika nela para domá-la e ela te proteger."}]}
tellraw @a {"rawtext":[{"text":"§7Controle dela: /function rika/painel"}]}
""")

fn("despedir.mcfunction",
"""# RIKAR 0neajx v2.0.0 — despede a Rika (ela afunda na sombra e some)
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.6
playsound mob.ghast.moan @a ~ ~ ~ 1 0.9
particle rika:cursed_flame ~ ~1 ~
particle minecraft:obsidian_glow_dust_particle ~ ~1 ~
particle minecraft:portal_directional ~ ~1 ~
kill @e[type=rika:rika,c=1]
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou para a sombra..."}]}
""")

fn("curar.mcfunction",
"""# RIKAR 0neajx v2.0.0 — Rika cura o dono: +20 corações de absorção por 10 minutos
effect @s absorption 600 4 true
effect @s regeneration 30 2 true
playsound random.totem @s ~ ~ ~ 1 1
playsound mob.ghast.moan @s ~ ~ ~ 1 1
particle minecraft:heart_particle ~ ~1.5 ~
particle minecraft:totem_particle ~ ~1 ~
particle rika:cursed_flame ~ ~1 ~
tellraw @s {"rawtext":[{"text":"§c§lRIKA §r§fte abraçou e te deu §c20 corações extras §fpor 10 minutos!"}]}
""")

fn("furia.mcfunction",
"""# RIKAR 0neajx v2.0.0 — MODO FÚRIA: Rika fica gigante de raiva, dano 200, rugido que joga tudo longe
event entity @e[type=rika:rika,c=1] rika:rage
playsound mob.warden.roar @a ~ ~ ~ 1 0.8
playsound mob.ghast.scream @a ~ ~ ~ 1 0.5
playsound mob.wither.spawn @a ~ ~ ~ 1 0.7
execute at @e[type=rika:rika,c=1] run particle rika:cursed_burst ~ ~2 ~
execute at @e[type=rika:rika,c=1] run particle minecraft:knockback_roar_particle ~ ~2 ~
particle minecraft:sonic_explosion ~ ~2 ~
titleraw @a title {"rawtext":[{"text":"§4§lMODO FÚRIA!"}]}
tellraw @a {"rawtext":[{"text":"§4§lMODO FÚRIA! §r§fA Rika está furiosa — dano 200, rugido com empurrão. Ela NUNCA te machuca."}]}
""")

fn("gigante.mcfunction",
"""# RIKAR 0neajx v2.0.0 — MODO GIGANTE: Rika fica 2.5x maior, 4000 de vida, dano 150. Monta nela para voar/carregar.
event entity @e[type=rika:rika,c=1] rika:giant
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.8
playsound mob.wither.hurt @a ~ ~ ~ 1 0.9
execute at @e[type=rika:rika,c=1] run particle rika:cursed_burst ~ ~2 ~
execute at @e[type=rika:rika,c=1] run particle minecraft:dragon_breath_trail ~ ~3 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA GIGANTE!"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA GIGANTE! §r§fEla cresceu 2.5x. Interage com ela para montar e voar."}]}
""")

fn("normal.mcfunction",
"""# RIKAR 0neajx v2.0.0 — volta a Rika ao tamanho e humor normais
event entity @e[type=rika:rika,c=1] rika:normal
playsound mob.ghast.moan @s ~ ~ ~ 1 1
execute at @e[type=rika:rika,c=1] run particle minecraft:enchanting_table_particle ~ ~2 ~
tellraw @s {"rawtext":[{"text":"§5Rika §fvoltou ao normal."}]}
""")

fn("grito.mcfunction",
"""# RIKAR 0neajx v2.0.0 — Rika grita (o grito verdadeiro dela)
event entity @e[type=rika:rika,c=1] rika:scream
playsound mob.ghast.scream @a ~ ~ ~ 1 0.6
playsound mob.enderdragon.growl @a ~ ~ ~ 1 0.7
playsound mob.warden.roar @a ~ ~ ~ 1 0.9
execute at @e[type=rika:rika,c=1] run particle rika:cursed_burst ~ ~3 ~
execute at @e[type=rika:rika,c=1] run particle minecraft:sonic_explosion ~ ~3 ~
titleraw @a title {"rawtext":[{"text":"§5§lRIKA GRITOU!"}]}
tellraw @a {"rawtext":[{"text":"§5§lRIKA: §r§fNINGUÉM MEX E COM ELE!"}]}
""")

fn("painel.mcfunction",
"""# RIKAR 0neajx v2.0.0 — painel de controle da Rika (texto, via comandos)
titleraw @a actionbar {"rawtext":[{"text":"§5§l◆ RIKA ◆ §r§f— Painel de controle v2.0.0"}]}
tellraw @a {"rawtext":[{"text":"§5§l◆ ─────── PAINEL DA RIKA ─────── ◆"}]}
tellraw @a {"rawtext":[{"text":"§d★ INVOCAR & DESPEDIR"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Cabeça na mão + usar no chão = §5invoca a Rika"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Cabeça na mão + segurar na Rika = §5despede ela"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/despedir §7— Rika volta para a sombra"}]}
tellraw @a {"rawtext":[{"text":"§d★ PODERES"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/curar §7— +20 corações por 10 min"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/furia §7— Modo Fúria (dano 200)"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/gigante §7— Modo Gigante (2.5x)"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/grito §7— o grito da Rika"}]}
tellraw @a {"rawtext":[{"text":"§f  ● /function rika/normal §7— volta ao normal"}]}
tellraw @a {"rawtext":[{"text":"§d★ DOMAR & MONTAR"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Domar: usa a §5Katana da Rika §fnela"}]}
tellraw @a {"rawtext":[{"text":"§f  ● Domada, interage nela para §5montar e voar"}]}
tellraw @a {"rawtext":[{"text":"§5§l◆ ───────────────────────── ◆"}]}
""")
print("functions v2 done")

# ================================================================ MANIFESTS -> 2.0.0 (UUIDs kept)
for pack, desc in (
    (BP, "RIKA, a maldicao de Yuta Okkotsu (Jujutsu Kaisen): katana amaldiçoada e a Rika invocável. Pacote de comportamento do addon RIKAR 0neajx v2.0.0. Feito para Minecraft Bedrock 26.70."),
    (RP, "Modelos 3D, texturas e animações da Rika e da katana. Pacote de recursos do addon RIKAR 0neajx v2.0.0. Feito para Minecraft Bedrock 26.70."),
):
    p = os.path.join(pack, "manifest.json")
    m = json.load(open(p, encoding="utf-8"))
    m["header"]["version"] = [2, 0, 0]
    m["header"]["description"] = desc
    for mod in m["modules"]:
        mod["version"] = [2, 0, 0]
    for dep in m.get("dependencies", []):
        dep["version"] = [2, 0, 0]
    w(p, m)
print("manifests -> 2.0.0")

# ================================================================ README + CHANGELOG
README = """# RIKAR 0neajx — v2.0.0

A maldição **RIKA** (Jujutsu Kaisen) no Minecraft Bedrock: a **Katana da Rika** 3D
e a **Rika invocável** que te segue, te protege, voa com você e grita
"NINGUÉM MEX E COM ELE!".

Feito para **Minecraft Bedrock 26.70** (Deep Freeze). Não precisa de
"Holiday Creator Features". Cheats precisam estar ligados para usar as funções.

## O que vem no addon

- **Katana da Rika** — 3D (cabo vermelho com faixa, guarda dourada com aro,
  lâmina prateada com fio brilhante, saya preta com cordão branco). Dano **100**.
- **Cabeça da Rika** — usa no chão para invocar a Rika (recarga 20 s).
- **Rika** — vida **2000** (1000 corações), dano 60, imune a fogo, voa,
  te segue e protege você de monstros. Domar com a katana; domada, dá pra
  montar nela e voar.
- **Modo Gigante** (2.5x, 4000 de vida, dano 150) e **Modo Fúria**
  (dano 200 + rugido que empurra tudo).
- **Cura** — +20 corações de absorção por 10 minutos.
- **Visual v2.0.0** — modelo refeito com mais detalhe (núcleo roxo no peito,
  dentes em cima e embaixo, pontas de chifre e de garra, cauda em 3 partes,
  base enrolada), textura **256x256** com sombreamento, camada de **brilho**
  que acende no escuro (olhos vermelhos, núcleo e veias roxas), partículas
  de energia amaldiçoada roxa ao invocar/gritar/atacar, animações suaves
  com transições, e sons em camadas (ghast + ender dragon + wither + warden).

## Como usar

```
/function rika/dar_itens   — recebe a katana e a cabeça
/function rika/invocar     — invoca a Rika
/function rika/painel      — mostra todos os comandos na tela
/function rika/curar       — +20 corações por 10 min
/function rika/furia       — Modo Fúria (dano 200)
/function rika/gigante     — Modo Gigante (2.5x)
/function rika/grito       — o grito da Rika
/function rika/normal      — volta ao normal
/function rika/despedir    — Rika volta para a sombra
```

- **Invocar:** cabeça na mão + usar no chão.
- **Despedir:** cabeça na mão + pressionar e segurar na Rika.
- **Domar:** usa a Katana da Rika nela. Domada, interage nela para montar e voar.
- **Sobrevivência:** as receitas são MUITO difíceis de propósito
  (Netherite + Estrela do Nether + Totem + Cabeça de Dragão). No Criativo é só
  pegar com `/function rika/dar_itens`.

## Arquivos

- `RIKAR_BP/` — comportamento (entidade, itens, receitas, funções)
- `RIKAR_RP/` — recursos (modelos, texturas 256x256, animações,
  `particles/` com `rika:cursed_flame` e `rika:cursed_burst`)
- `build_v2.py` — gerador da v2.0.0 (geometria, texturas, animações, funções)
- `build_part1.py` … `build_part4.py` — geradores originais da v1.0.x (histórico)
- `validate.py` — validação estrutural (JSON, referências, texturas, partículas,
  sons, .mcaddon). Rodar com `python3 validate.py`.
- `RIKAR-0neajx-v1.0.1.mcaddon` — versão anterior, guardada.
- `RIKAR-0neajx-v2.0.0.mcaddon` — versão atual.

## Screenshots

> ⚠️ **Ainda não há screenshots dentro do jogo.** Nenhuma imagem desta seção
> foi capturada ainda — quando o Jean testar no celular, as fotos reais vão
> aqui. Nada aqui é imagem gerada ou fake.

- [ ] Rika invocada de dia
- [ ] Rika à noite (brilho roxo/vermelho no escuro)
- [ ] Katana na mão (1ª e 3ª pessoa)
- [ ] Modo Gigante e Modo Fúria
- [ ] Painel `/function rika/painel` na tela

## Limites honestos (Bedrock)

- A camada de brilho **não ilumina** os blocos ao redor — só a própria Rika
  brilha no escuro (como os olhos do enderman).
- O som do grito usa sons originais do Minecraft em camadas; não dá pra
  importar áudio customizado sem arquivos de som próprios.
- A animação de grito toca quando a Rika ruge no Modo Fúria
  (`query.is_roaring`); o comando `/function rika/grito` toca os sons e as
  partículas na hora.
- A animação de afundar (`despawn`) existe, mas a despedida usa
  `instant_despawn` — ela some na hora, com partículas roxas cobrindo a saída.
- Partículas e brilho precisam de teste no celular: se algo não aparecer,
  o jogo ignora silenciosamente (não quebra o addon).

## Changelog

Ver `CHANGELOG.md`.
"""
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write(README)

v2_entry = """# CHANGELOG — RIKAR 0neajx

## v2.0.0 — 2026-12-12
Rebuild visual completo ("polish pass") sobre a v1.0.1, sem regredir nenhum fix:
- **Modelo da Rika refeito**: 14 → 15 ossos, 29 → 55 cubos — núcleo de energia
  amaldiçoada no peito, espinhos nos ombros, dentes superiores e inferiores,
  presa no queixo, pontas de chifre e de garra, cauda em 3 segmentos com
  ponta, anel na base enrolada. Proporções e orientação iguais às da v1.0.1.
- **Textura 256x256** (era 128x128): pintura por face com sombreamento,
  veias roxas, olhos vermelhos com pupila quente, boca escura.
- **Camada de brilho (emissive)**: segunda textura `rika_glow.png` com
  material `entity_emissive_alpha` (padrão olhos-do-enderman) — núcleo,
  olhos, pontas de chifre/garra, veias da cauda e anel da base brilham no escuro.
- **Katana refeita**: pomo dourado, faixas no cabo, aro dourado na guarda,
  fio da lâmina (hamon), cordão branco na saya; textura 64x64; novos
  offsets de mão (1ª pessoa rotação -90°, escala 1.0).
- **Ícones 32x32** redesenhados (katana e cabeça) e **pack_icon novo**
  (rosto da Rika + katana + título).
- **Animações reescritas**: `catmullrom` (suavização) nos loops, movimento
  secundário (chifres, cauda em 3 partes, garras), `emerge` em 3.5 s com
  subida em estágios (base → cauda → corpo), grito com braços erguidos +
  tremor, ataque com preparação e recuo, `blend_transition` em todos os
  estados do controlador. Grito agora toca de verdade quando a Rika ruge
  no Modo Fúria (`query.is_roaring`).
- **Partículas customizadas**: `rika:cursed_flame` (brasas roxas subindo) e
  `rika:cursed_burst` (explosão roxa), ligadas às animações (invocar, grito,
  ataque, despedir) via locators e às funções via `/particle`.
- **Sons em camadas**: wither + ghast + ender dragon + warden nas funções;
  sons também nas animações (invocar, grito, ataque, despedir).
- **Painel refeito**: `/function rika/painel` com seções, símbolos ◆ ★ ● e cores.
- **Correção herdada da v1**: `minecraft:obsidian_glow_dust` não existe —
  o nome certo é `minecraft:obsidian_glow_dust_particle` (a v1.0.1 chamava
  o nome errado e a partícula simplesmente não aparecia).
- Manifestos em **2.0.0** (UUIDs mantidos). `.mcaddon` novo:
  `RIKAR-0neajx-v2.0.0.mcaddon` (o v1.0.1 continua guardado).

"""
old_changelog = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
# Old file starts with "# CHANGELOG — RIKAR 0neajx\n\n## v1.0.1 ..." — drop that
# header line, keep everything from "## v1.0.1" on.
idx = old_changelog.find("## v1.0.1")
rest = old_changelog[idx:] if idx != -1 else old_changelog
with open(os.path.join(ROOT, "CHANGELOG.md"), "w", encoding="utf-8") as f:
    f.write(v2_entry + rest)
print("README + CHANGELOG done")
print("build_v2 done")
