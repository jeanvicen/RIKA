#!/usr/bin/env python3
"""Part 4 — textures (PIL), README, CHANGELOG, .mcaddon zip, validation."""
import os, random
from PIL import Image, ImageDraw

ROOT = os.path.expanduser("~/workspace/rika-mod")
RP = os.path.join(ROOT, "RIKAR_RP")
BP = os.path.join(ROOT, "RIKAR_BP")
random.seed(7)

PALE = (232, 232, 240)
PALE_DARK = (200, 200, 214)
DARK = (26, 16, 38)
DARK2 = (44, 24, 66)
PURPLE = (123, 47, 247)
PURPLE_D = (90, 30, 180)
RED = (200, 16, 20)
GOLD = (212, 175, 55)
SILVER = (200, 210, 225)
BLUE = (70, 130, 200)
BLACK = (10, 8, 14)

# ---- Rika entity texture 128x128 ----
img = Image.new("RGB", (128, 128), PALE)
d = ImageDraw.Draw(img)
# upper body: pale with rib shading
for y in range(0, 64):
    for x in range(0, 128, 4):
        img.putpixel((x, y), PALE_DARK if (x + y) % 16 < 2 else PALE)
# rib lines (body UV area y 28-34)
for y in (28, 30, 32):
    d.rectangle([0, y, 64, y + 1], fill=(120, 120, 140))
# dark lower body (tail/coil UV y 80+)
d.rectangle([0, 80, 128, 128], fill=DARK)
for i in range(200):
    x, y = random.randint(0, 127), random.randint(80, 127)
    img.putpixel((x, y), DARK2 if random.random() < 0.5 else PURPLE_D)
# purple cursed-energy streaks
for i in range(12):
    x = random.randint(0, 120); y = random.randint(84, 120)
    d.line([x, y, x + 4, y + 8], fill=PURPLE, width=2)
# red eye patch (head UV x 40-46, y 40-44)
d.rectangle([40, 40, 46, 44], fill=RED)
d.rectangle([42, 41, 44, 43], fill=(255, 80, 80))
# jaw teeth area
d.rectangle([0, 64, 48, 80], fill=PALE)
for x in range(2, 48, 6):
    d.rectangle([x, 64, x + 3, 72], fill=(255, 255, 255))
img.save(os.path.join(RP, "textures", "entity", "rika.png"))

# ---- Katana geometry texture 64x32 ----
k = Image.new("RGB", (64, 32), (0, 0, 0))
kd = ImageDraw.Draw(k)
kd.rectangle([0, 0, 8, 32], fill=RED)          # hilt (uv 0,0)
for y in range(0, 32, 4):
    kd.rectangle([0, y, 8, y + 1], fill=(120, 10, 16))
kd.rectangle([8, 0, 16, 32], fill=GOLD)        # guard (uv 8,0)
kd.rectangle([16, 0, 32, 32], fill=SILVER)     # blade (uv 16,0)
kd.rectangle([16, 0, 18, 32], fill=BLUE)
kd.rectangle([24, 0, 26, 32], fill=(255, 255, 255))
kd.rectangle([32, 0, 64, 32], fill=BLACK)      # saya (uv 32,0)
kd.rectangle([32, 0, 34, 32], fill=(60, 50, 80))
k.save(os.path.join(RP, "textures", "katana_rika.png"))

# ---- Katana item icon 16x16 ----
ic = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
idraw = ImageDraw.Draw(ic)
idraw.line([2, 14, 13, 3], fill=SILVER + (255,), width=2)
idraw.line([2, 14, 13, 3], fill=BLUE + (255,), width=1)
idraw.rectangle([4, 11, 7, 14], fill=GOLD + (255,))   # guard
idraw.line([2, 14, 5, 11], fill=RED + (255,), width=3)  # hilt
ic.save(os.path.join(RP, "textures", "item", "katana_rika.png"))

# ---- Rika head item icon 16x16 ----
h = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
hd = ImageDraw.Draw(h)
hd.rectangle([3, 2, 12, 13], fill=PALE + (255,))
hd.rectangle([4, 3, 11, 5], fill=DARK + (255,))       # hair/top
hd.rectangle([5, 6, 6, 7], fill=RED + (255,))         # red eye
hd.rectangle([9, 6, 10, 7], fill=RED + (255,))
hd.rectangle([4, 10, 11, 13], fill=(255, 255, 255, 255))  # teeth
for x in (5, 7, 9):
    hd.line([x, 10, x, 13], fill=(150, 150, 170, 255))
hd.rectangle([3, 0, 5, 2], fill=DARK + (255,))        # horn
hd.rectangle([10, 0, 12, 2], fill=DARK + (255,))
h.save(os.path.join(RP, "textures", "item", "cabeca_rika.png"))

# ---- pack icons 256x256 ----
for dest in (BP, RP):
    p = Image.new("RGB", (256, 256), (24, 10, 40))
    pd = ImageDraw.Draw(p)
    for i in range(60):
        x, y = random.randint(0, 255), random.randint(0, 255)
        pd.ellipse([x, y, x + 3, y + 3], fill=PURPLE_D)
    # big pale Rika head shape
    pd.polygon([(128, 30), (200, 90), (190, 200), (128, 235), (66, 200), (56, 90)], fill=PALE)
    pd.rectangle([100, 110, 156, 120], fill=DARK)     # jaw line
    pd.rectangle([92, 130, 164, 150], fill=(255, 255, 255))  # teeth
    for x in (100, 118, 136, 154):
        pd.line([x, 130, x, 150], fill=(150, 150, 170))
    pd.ellipse([92, 82, 112, 98], fill=RED)           # red eye
    pd.ellipse([144, 82, 164, 98], fill=RED)
    # katana diagonal
    pd.line([30, 230, 220, 40], fill=SILVER, width=8)
    pd.line([30, 230, 60, 200], fill=RED, width=10)
    pd.rectangle([52, 192, 68, 208], fill=GOLD)
    pd.text((78, 238), "RIKAR 0neajx", fill=(255, 255, 255))
    p.save(os.path.join(dest, "pack_icon.png"))

print("part 4 done: textures + icons")
