"""Base das armas de mão e a taça. Tudo é modelado em pé (y para cima) com o punho na origem; P() leva para o lugar da mão."""
from malha import *
from modelos_king import corpo
from modelos_cabecas import anel, MOVE, V
from modelos_merlin import trama
O = V(-6, 13, 0)
def nova(ident, a, caixa=(5, 6, 1)):
    a.salva("nj7p/" + ident); m = Modelo("nj7p." + ident, a, caixa); corpo(m); m.osso("rightArm", (-5, 22, 0), "body"); m.osso("rightItem", (-6, 15, 1), "rightArm"); m.osso("pose", (-6, 13, 0), "rightItem"); return m
P = lambda x, y, z=0: list(O + V(x, y, z))
def fundo(**x): a = Atlas(256); a.poe("ouro", metal(48, 64, (242, 194, 84), 3)); a.poe("couro", pano(40, 48, (112, 66, 40), 7)); [a.poe(k, v) for k, v in x.items()]; return a
def taca():
    a = fundo(fili=filigrana(64, 160, (255, 224, 130), (120, 74, 20), 8), agua=rgba(mistura((90, 220, 255), (240, 255, 255), ruido(48, 48, 3) * 1.4), LUZ), verde=gema(32, 32, (70, 220, 120))); m = nova("taca", a, (3, 3, 1)); c = tuple(P(0, 0)); q = "pose"; m.torno(q, [(.05, -4.2), (2.6, -4), (2.4, -3.4), (.8, -2.6), (.6, -.6), (1.1, 0), (.7, .8)], "ouro", c, "y", 18); m.torno(q, [(.7, .8), (2.6, 1.9), (3.2, 3.8), (3.3, 6.4)], "fili", c, "y", 20, (3, 1)); m.torno(q, [(3.3, 6.4), (3.6, 6.7), (3.1, 6.9), (3, 5.6)], "ouro", c, "y", 20); m.osso("agua", tuple(P(0, 6.1)), q); m.torno("agua", [(3.05, 6.1), (1.5, 6.25), (.02, 6.35)], "agua", c, "y", 18)
    for s in (1, -1): m.tubo(q, [P(s * 3, 5.4), P(s * 5.2, 5.6), P(s * 5.4, 3), P(s * 2.6, 2)], [.34, .42, .4, .24], "ouro", 6)
    [m.esfera(q, .55, "verde", tuple(P(3.25 * cos(t), 4.2, 3.25 * sen(t))), 8, 6) for t in np.linspace(0, 2 * PI, 7)[:-1]]; return m.salva()
