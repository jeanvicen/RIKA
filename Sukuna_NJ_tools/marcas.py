"""As marcas do Rei, desenho próprio: o selo de três cortes nas costas, garras no rosto e correntes nos braços."""
from PIL import Image, ImageDraw
import numpy as np
Q = 4
def _tinta(A, K, x, y, w, h, des, cor):
    im = Image.new('L', (int(w * K * Q), int(h * K * Q))); d = ImageDraw.Draw(im); u = K * Q; des(lambda *p: d.polygon([(a * u, b * u) for a, b in p], fill=255), lambda a, b, r, e: d.ellipse([(a - r) * u, (b - r) * u, (a + r) * u, (b + r) * u], outline=255, width=max(1, int(e * u))))
    m = np.asarray(im.resize((int(w * K), int(h * K)), Image.LANCZOS), float) / 255 > .45; s = A[int(y * K):int((y + h) * K), int(x * K):int((x + w) * K)]; s[m] = (*cor, 255)
def rosto(p, c):
    for s in (-1, 1):
        f = lambda *q: p(*[(4 + s * x, y) for x, y in q])
        f((.35, .2), (1.0, .2), (.45, 2.9)); f((1.5, .3), (2.9, .9), (3.1, 1.25), (1.6, .8)); f((2.2, 1.6), (4, 1.3), (4, 1.75), (2.4, 2.0))
        f((1.9, 5.1), (4, 4.7), (4, 5.15), (2.2, 5.45)); f((1.4, 5.9), (4, 6.1), (4, 6.5), (1.7, 6.2)); f((.9, 7.0), (2.6, 7.4), (2.3, 7.75), (.8, 7.4))
    p((3.8, 7.0), (4.2, 7.0), (4.0, 8))
def lado(p, c): p((0, 1.3), (5.5, 2.1), (5.2, 2.5), (0, 1.75)); p((0, 4.7), (6, 3.9), (5.6, 4.4), (0, 5.15)); p((0, 6.1), (4, 6.6), (3.6, 7.0), (0, 6.5))
def peito(p, c):
    for s in (-1, 1):
        f = lambda *q: p(*[(4 + s * x, y) for x, y in q])
        f((.5, .6), (3.6, 0), (4, 0), (4, .5), (.6, 1.2)); f((.9, 3.6), (4, 2.4), (4, 3.0), (1.2, 4.1)); f((.3, 5.0), (1.5, 6.4), (.3, 8.0), (.9, 6.4)); f((1.9, 7.2), (4, 6.6), (4, 7.1), (2.0, 7.7)); f((1.6, 9.0), (4, 8.9), (4, 9.4), (1.8, 9.4)); c(4 + s * 2.3, 2.1, .85, .28)
    p((3.8, .4), (4.2, .4), (4.05, 4.6), (3.95, 4.6)); p((3.6, 10), (4, 8.6), (4.4, 10), (4, 11.6))
def costas(p, c):
    c(4, 4.6, 3.1, .34); c(4, 4.6, 2.55, .14)
    for dx in (-1.3, 0, 1.3): p((5.0 + dx, 1.7 + abs(dx) * .3), (4.35 + dx, 4.7), (3.0 + dx, 7.5 - abs(dx) * .3), (3.75 + dx, 4.5))
    for k in range(3): p((2.2, 9.2 + k), (4, 8.7 + k), (5.8, 9.2 + k), (4, 9.15 + k))
def membro(p, c):  # a volta inteira do braço ou da perna (16 x 12)
    for y in (1.5, 2.6): p((0, y), (16, y), (16, y + .55), (0, y + .55))
    for k in range(8): x = k * 2; p((x, 4.4), (x + 1, 5.6), (x + 2, 4.4), (x + 2, 5.0), (x + 1, 6.2), (x, 5.0))
    p((0, 8.6), (16, 8.6), (16, 9.5), (0, 9.5))
    for k in range(4): x = k * 4; p((x + 1.4, 9.5), (x + 2.6, 9.5), (x + 2, 11.6))
def braco(A, K, u, v, cor): _tinta(A, K, u, v + 4, 16, 12, membro, cor)
def pinta(A, K, cor, pernas=True):
    for n, (x, y, w, h) in {'r': (8, 8, 8, 8), 'd': (0, 8, 8, 8), 'e': (16, 8, 8, 8), 'p': (20, 20, 8, 12), 'c': (32, 20, 8, 12)}.items(): _tinta(A, K, x, y, w, h, {'r': rosto, 'd': lambda p, c: lado(lambda *q: p(*[(8 - a, b) for a, b in q]), c), 'e': lado, 'p': peito, 'c': costas}[n], cor)
    for u, v in [(40, 16), (32, 48)] + ([(0, 16), (16, 48)] if pernas else []): braco(A, K, u, v, cor)
def caixas():
    b = lambda o, s, uv, i: {'origin': o, 'size': s, 'uv': uv, 'inflate': i}
    return {'head': b([-4, 24, -4], [8, 8, 8], [0, 0], .54), 'body': b([-4, 12, -2], [8, 12, 4], [16, 16], .29), 'rightArm': b([-8, 12, -2], [4, 12, 4], [40, 16], .29), 'leftArm': b([4, 12, -2], [4, 12, 4], [32, 48], .29), 'rightLeg': b([-3.9, 0, -2], [4, 12, 4], [0, 16], .29), 'leftLeg': b([-.1, 0, -2], [4, 12, 4], [16, 48], .28)}
