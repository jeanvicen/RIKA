"""Boneco de prova (só para as imagens; não entra no mod): gera modelo e pele simples na pasta pedida."""
import json, sys
from PIL import Image, ImageDraw
def pele(arq, cabelo, camisa, calca, olho, tom=(232, 190, 160)):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda b, c: d.rectangle(b, fill=(*c, 255)); R([0, 0, 31, 15], tom); R([8, 0, 15, 7], cabelo); R([0, 8, 7, 14], cabelo); R([16, 8, 23, 14], cabelo); R([24, 8, 31, 15], cabelo); R([8, 8, 15, 9], cabelo); R([8, 10, 8, 11], cabelo); R([15, 10, 15, 11], cabelo); R([11, 10, 11, 10], cabelo)
    R([9, 11, 10, 12], (255, 255, 255)); R([13, 11, 14, 12], (255, 255, 255)); R([10, 11, 10, 12], olho); R([13, 11, 13, 12], olho); R([11, 14, 12, 14], tuple(int(q * .75) for q in tom))
    R([16, 16, 39, 31], camisa); R([20, 26, 27, 27], tuple(int(q * .6) for q in camisa)); R([40, 16, 55, 31], camisa); R([40, 26, 55, 31], tom); R([0, 16, 15, 31], calca); R([0, 28, 15, 31], tuple(int(q * .5) for q in calca)); im.save(arq)
def b(n, p, pai=None, o=None, s=None, uv=None, m=False): return dict(name=n, pivot=p, **({"parent": pai} if pai else {}), **({"cubes": [dict(origin=o, size=s, uv=uv, **({"mirror": True} if m else {}))]} if o else {}))
if __name__ == "__main__":
    P = sys.argv[1]; pele(P + "/king.png", (214, 142, 62), (236, 190, 70), (52, 96, 60), (120, 74, 30)); pele(P + "/merlin.png", (34, 26, 48), (92, 48, 140), (40, 26, 66), (214, 170, 40), (240, 206, 182))
    json.dump({"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.boneco", "texture_width": 64, "texture_height": 64}, "bones": [b("root", [0, 0, 0]), b("waist", [0, 12, 0], "root"), b("body", [0, 24, 0], "waist", [-4, 12, -2], [8, 12, 4], [16, 16]), b("head", [0, 24, 0], "body", [-4, 24, -4], [8, 8, 8], [0, 0]), b("rightArm", [-5, 22, 0], "body", [-8, 12, -2], [4, 12, 4], [40, 16]), b("leftArm", [5, 22, 0], "body", [4, 12, -2], [4, 12, 4], [40, 16], True), b("rightLeg", [-1.9, 12, 0], "root", [-3.9, 0, -2], [4, 12, 4], [0, 16]), b("leftLeg", [1.9, 12, 0], "root", [-.1, 0, -2], [4, 12, 4], [0, 16], True)]}]}, open(P + "/boneco.geo.json", "w"))
