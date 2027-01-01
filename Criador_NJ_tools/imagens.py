"""Junta as fotos do imagens.js com o céu e o brilho, e grava ícones, pack_icon e arte do site."""
import os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
T = sys.argv[1]; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X = f"{RAIZ}/Criador_NJ_RP/textures/criador"; R = np.random.default_rng(15); os.makedirs(X + "/poderes", exist_ok=True); os.makedirs(X + "/itens", exist_ok=True)
def nuvem(w, h, n): a = np.zeros((h, w)); [a.__iadd__(np.asarray(Image.fromarray((R.random((2 ** k + 1, 2 ** k * 2 + 1)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255 / 2 ** (k - 1)) for k in range(1, 7)]; return (a - a.min()) / (a.max() - a.min())
def ceu(w, h, estrelas=.0011):
    n, m = nuvem(w, h, 1), nuvem(w, h, 2); y = np.linspace(0, 1, h)[:, None]; c = np.zeros((h, w, 3)) + np.array((7, 5, 22)); c += (np.clip(n - .42, 0, 1) * 1.5)[..., None] * np.array((92, 38, 168)); c += (np.clip(m - .5, 0, 1) * 1.5)[..., None] * np.array((20, 70, 150)); c += (np.clip(1 - abs(y - .8) * 2.6, 0, 1) ** 2 * (.5 + n * .5))[..., None] * np.array((150, 92, 24))
    e = Image.new("RGB", (w, h)); d = ImageDraw.Draw(e)
    for _ in range(int(w * h * estrelas)): a, b, s = R.integers(w), R.integers(h), int(R.choice([1, 1, 2, 2, 4]) * max(1, w / 1400)); f = R.uniform(.3, 1); d.rectangle((a, b, a + s, b + s), fill=tuple(int(v * f) for v in ((255, 255, 255), (255, 226, 160), (170, 210, 255))[R.integers(3)]))
    return c + np.asarray(e, float)
def junta(nome, fundo, forca=.55):
    i = Image.open(f"{T}/{nome}.png").convert("RGB"); a = np.asarray(Image.open(f"{T}/{nome}_a.png").convert("RGBA"), float)[..., 3:] / 255; f = np.asarray(i, float); luz = Image.fromarray(np.clip((f - 130) * 1.9, 0, 255).astype("uint8")); g = sum(np.asarray(luz.filter(ImageFilter.GaussianBlur(i.width * k)), float) for k in (.006, .02, .05)) / 1.7
    return Image.fromarray(np.clip(f + fundo * (1 - a) + g * forca, 0, 255).astype("uint8"))
for n in "criacao realidade tempo espaco energia apagar gravidade onisciencia teleporte materia vida morte barreira ilusao julgamento cenario".split(): junta("i_" + n, ceu(384, 384, .0006) * .8, .35).resize((64, 64), Image.LANCZOS).save(f"{X}/poderes/{n}.png")
c = Image.fromarray(ceu(64, 64, 0).clip(0, 255).astype("uint8")); d = ImageDraw.Draw(c); d.rectangle((10, 24, 42, 48), fill=(232, 178, 62)); d.rectangle((13, 27, 39, 45), fill=(34, 24, 70)); d.polygon([(44, 32), (55, 25), (55, 47), (44, 40)], fill=(232, 178, 62)); [d.ellipse((x, 11, x + 14, 25), fill=(255, 240, 190), outline=(176, 118, 28), width=2) for x in (11, 27)]; d.rectangle((17, 31, 23, 37), fill=(255, 90, 60)); c.save(f"{X}/poderes/camera.png")
i = Image.open(f"{T}/item_a.png").convert("RGBA"); i = i.crop(i.getbbox()); k = max(i.size); q = Image.new("RGBA", (k, k)); q.paste(i, ((k - i.width) // 2, (k - i.height) // 2)); q.resize((64, 64), Image.LANCZOS).save(f"{X}/itens/nucleo.png")
q = junta("quadro", ceu(1400, 1400)); q.resize((256, 256), Image.LANCZOS).save(f"{RAIZ}/Criador_NJ_RP/pack_icon.png"); shutil.copy(f"{RAIZ}/Criador_NJ_RP/pack_icon.png", f"{RAIZ}/Criador_NJ_BP/pack_icon.png"); q.resize((512, 512), Image.LANCZOS).save(f"{RAIZ}/images/mods/criador-q.webp", quality=86, method=6)
junta("arte", ceu(2400, 1142)).resize((1200, 571), Image.LANCZOS).save(f"{RAIZ}/images/mods/criador.webp", quality=86, method=6)
