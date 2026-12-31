"""A fauna propria do mod: insetos de enxame (nenhum e do Minecraft), cobras que se enrolam nele, a cobra solta com fisica, e os bichos grandes."""
import math, random
from geo import *
import insetos, fisica
from insetos import _asa
L = 'q.life_time'; M = 'q.modified_distance_moved'
S_ = lambda vel, f=0: f"math.sin({L}*{r3(vel)}+{r3(f)})"
# ---------- insetos pequenos. cada um: f(g, an, pre, pai, c, k, vel, fase) ----------
def _patas(g, an, pre, o, P, k, zs, t, abre=2.6, alto=1.2, vel=900, fase=0, esp=.16):
    """pernas em dois gomos, com o passo alternado dos insetos"""
    for i, z in enumerate(zs):
        for s in (-1, 1):
            n = f"{pre}p{i}{'e' if s > 0 else 'd'}"; p = g.osso(n, o, P(s * .4, 0, z)); j = P(s * abre * .55, alto * .6, z + (i - (len(zs) - 1) / 2) * .5); g.haste(p, P(s * .4, 0, z), j, esp * k, t); g.haste(p, j, P(s * abre, -alto, z + (i - (len(zs) - 1) / 2) * 1.1), esp * .75 * k, t)
            f = fase + (180 if (i + (s > 0)) % 2 else 0); an[p] = {"rotation": [0, f"{S_(vel, f)}*17", f"{s}*math.max(0,math.cos({L}*{vel}+{r3(f)}))*15"]}
def _corpo(g, o, P, k, partes, n=7):
    for a, b, r0, r1, t, h0, h1 in partes: g.cano(o, P(0, h0, a), P(0, h1, b), r0 * k, r1 * k, t, n)
def libelula(g, an, pre, pai, c, k, vel=3000, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-2.4, -1.2, .7, .75, 'lib_corpo', .1, 0), (-1.2, .4, .75, .5, 'lib_corpo', 0, 0)))
    for s in (-1, 1): g.centro(o, P(s * .5, .35, -2.5), (.8 * k,) * 3, 'luz_mar_lib', rot=(20, 0, s * 20))
    r = o
    for i in range(3): r2 = g.osso(f'{pre}r{i}', r, P(0, 0, .4 + i * 2.1)); g.cano(r2, P(0, 0, .4 + i * 2.1), P(0, 0, 2.6 + i * 2.1), (.36 - i * .05) * k, (.32 - i * .05) * k, 'lib_corpo', 6, v0=i % 2 * .5, v1=i % 2 * .5 + .5); an[r2] = {"rotation": [f"{S_(150, fase - i * 40)}*7", f"{S_(110, fase - i * 45)}*6", 0]}; r = r2
    for s in (-1, 1):
        for j, zz in enumerate((-1.4, -.2)): a = g.osso(f"{pre}a{j}{'e' if s > 0 else 'd'}", o, P(s * .4, .6, zz)); _asa(g, a, P(s * .4, .6, zz), s, 6.4 * k, 1.7 * k, 'asa_libelula'); an[a] = {"rotation": [0, f"{s}*{-14 + j * 26}", f"{s}*(6+{S_(vel, fase + j * 120)}*34)"]}
    an[o] = {"rotation": [f"{S_(190, fase)}*7", 0, f"{S_(130, fase)}*10"]}; return o
def gafanhoto(g, an, pre, pai, c, k, vel=700, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-2.2, -.9, .7, .85, 'gaf_corpo', .3, .2), (-.9, 1.4, .85, .7, 'gaf_corpo', .2, .1), (1.4, 3.6, .7, .2, 'gaf_corpo', .1, .4))); g.fecha(o, P(0, .3, -2.2), (0, -.2, -1), .7 * k, 'gaf_corpo', 7)
    for s in (-1, 1):
        g.centro(o, P(s * .6, .7, -2.4), (.4 * k, .7 * k, .6 * k), 'casco_escuro'); g.haste(o, P(s * .3, 1, -2.7), P(s * 1.2, 2.8, -4.6), .1 * k, 'casco_escuro'); g.cubo(o, P(s * .45 - .3, .55, -.6), (.6 * k, .3 * k, 4.6 * k), 'gaf_asa', rot=(4, s * 4, 0))
        q = g.osso(f"{pre}c{'e' if s > 0 else 'd'}", o, P(s * .8, 0, .8)); g.haste(q, P(s * .8, 0, .8), P(s * 1.5, 2.6, 3), .5 * k, 'gaf_corpo'); g.haste(q, P(s * 1.5, 2.6, 3), P(s * 1.7, -1.2, 4.2), .2 * k, 'gaf_corpo'); an[q] = {"rotation": [f"math.max(0,{S_(300, fase)})*-34", 0, 0]}
    _patas(g, an, pre, o, P, k, (-1.4, -.2), 'gaf_corpo', 1.9, 1.1, vel, fase); an[o] = {"position": [0, f"math.max(0,{S_(300, fase)})*{r3(5 * k)}", 0], "rotation": [f"-8*math.max(0,{S_(300, fase + 30)})", 0, 0]}; return o
def formiga(g, an, pre, pai, c, k, vel=1100, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-2.6, -1.3, .7, .8, 'for_corpo', .2, .1), (-1.1, .3, .55, .5, 'for_corpo', .1, .1), (.5, 1.6, .4, 1.1, 'for_corpo', .2, .4), (1.6, 3, 1.1, .3, 'for_corpo', .4, .3)))
    for s in (-1, 1): m = g.osso(f"{pre}m{'e' if s > 0 else 'd'}", o, P(s * .4, 0, -2.6)); g.haste(m, P(s * .4, 0, -2.6), P(s * .15, -.1, -3.9), .28 * k, 'dente'); an[m] = {"rotation": [0, f"{s}*{S_(420, fase)}*16", 0]}; g.haste(o, P(s * .3, .7, -2.4), P(s * 1.4, 1.5, -3.9), .1 * k, 'for_corpo'); g.centro(o, P(s * .6, .5, -2.2), (.25 * k,) * 3, 'luz_rubra')
    _patas(g, an, pre, o, P, k, (-.8, -.3, .2), 'for_corpo', 2.4, 1.1, vel, fase); an[o] = {"position": [0, f"math.abs({S_(vel, fase)})*{r3(.2 * k)}", 0], "rotation": [0, f"{S_(230, fase)}*9", 0]}; return o
def escorpiao(g, an, pre, pai, c, k, vel=800, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-1.8, 0, .9, 1.1, 'esc_casco', 0, 0), (0, 2, 1.1, .6, 'esc_casco', 0, 0)), 8); r = o; q = (0, 0, 1.9)
    for i, (dy, dz) in enumerate(((.7, 1.2), (1.3, .8), (1.5, 0), (1.2, -.9))): b = (0, q[1] + dy, q[2] + dz); r2 = g.osso(f'{pre}t{i}', r, P(*q)); g.cano(r2, P(*q), P(*b), (.5 - i * .06) * k, (.44 - i * .06) * k, 'esc_casco', 6); an[r2] = {"rotation": [f"{S_(120, fase - i * 35)}*{5 + i * 2}", f"{S_(80, fase - i * 30)}*5", 0]}; r, q = r2, b
    g.centro(r, P(*q), (.8 * k,) * 3, 'esc_casco'); g.haste(r, P(*q), P(0, q[1] - .5, q[2] - 1.5), .24 * k, 'luz_acido')
    for s in (-1, 1): b = g.osso(f"{pre}g{'e' if s > 0 else 'd'}", o, P(s * .7, 0, -1.4)); g.haste(b, P(s * .7, 0, -1.4), P(s * 1.9, .2, -2.6), .3 * k, 'esc_casco'); g.centro(b, P(s * 1.9, .2, -3.3), (.9 * k, .7 * k, 1.5 * k), 'esc_casco'); [g.haste(b, P(s * (1.9 + w), .2, -3.9), P(s * (1.9 + w * .5), .2, -5.1), .24 * k, 'esc_casco') for w in (-.35, .35)]; an[b] = {"rotation": [0, f"{s}*{S_(160, fase + s * 40)}*14", 0]}
    _patas(g, an, pre, o, P, k, (-1.1, -.4, .3, 1), 'esc_casco', 2.6, .8, vel, fase); return o
def aranha(g, an, pre, pai, c, k, vel=900, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-1.6, .2, .7, .8, 'ara_pelo', 0, 0), (.4, 1.8, .5, 1.5, 'ara_pelo', .2, .6), (1.8, 3.6, 1.5, .4, 'ara_pelo', .6, .3)), 8); g.fecha(o, P(0, 0, -1.6), (0, 0, -1), .7 * k, 'ara_pelo', 8); g.centro(o, P(0, 2.02, 1.9), (1.1 * k, .05, 1.5 * k), 'luz_rubra', rot=(0, 45, 0))
    for s in (-1, 1): [g.centro(o, P(s * w, h, -2.1), (.26 * k,) * 3, 'luz_rubra') for w, h in ((.2, .3), (.5, .4), (.32, .62))]; g.haste(o, P(s * .3, -.2, -2), P(s * .25, -1.1, -2.5), .2 * k, 'dente')
    _patas(g, an, pre, o, P, k, (-1.1, -.5, .1, .7), 'ara_pelo', 3.4, 1.4, vel, fase, .2); an[o] = {"rotation": [0, f"{S_(170, fase)}*7", 0]}; return o
def joaninha(g, an, pre, pai, c, k, vel=2400, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-1.6, -.8, .5, .8, 'casco_escuro', 0, 0), (-.8, 1.4, .8, .7, 'casco_escuro', 0, 0)))
    for s in (-1, 1):
        e = g.osso(f"{pre}e{'e' if s > 0 else 'd'}", o, P(0, .7, -.9)); g.cano(e, P(s * .5, .45, -.9), P(s * .55, .5, .5), .5 * k, .95 * k, 'joa_casco', 8); g.cano(e, P(s * .55, .5, .5), P(s * .3, .2, 2), .95 * k, .2 * k, 'joa_casco', 8); an[e] = {"rotation": [f"-20+{S_(180, fase)}*6", f"{s}*(34+{S_(180, fase)}*10)", f"{s}*14"]}
        a = g.osso(f"{pre}a{'e' if s > 0 else 'd'}", o, P(s * .3, .6, -.3)); _asa(g, a, P(s * .3, .6, .2), s, 4 * k, 2 * k, 'asa_vespa'); an[a] = {"rotation": [0, f"{s}*-14", f"{s}*(12+{S_(vel, fase)}*40)"]}; g.centro(o, P(s * .4, .3, -1.7), (.25 * k,) * 3, 'luz_branca')
    an[o] = {"rotation": [f"-12+{S_(150, fase)}*8", 0, f"{S_(120, fase)}*12"]}; return o
def caveira(g, an, pre, pai, c, k, vel=700, fase=0, **_):
    """mariposa-caveira: a do corpo listrado com o cranio nas costas"""
    o = insetos.borboleta(g, an, pre, pai, c, k, vel, fase); X = g.canos; x, y, z = c
    g.centro(o, (x, y + .62 * k, z - .3 * k), (1.1 * k, .05, 1.2 * k), 'cranio'); return o
def centopeia(g, an, pre, pai, c, k, vel=900, fase=0, **_):
    x, y, z = c; r = pai; P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); n = 7
    for i in range(n):
        o = g.osso(f'{pre}s{i}', r, P(0, 0, -3 + i * 1.3)); g.cano(o, P(0, 0, -3 + i * 1.3), P(0, 0, -1.8 + i * 1.3), (.75 - (i in (0, n - 1)) * .2) * k, (.7 - (i == n - 1) * .3) * k, 'cen_casco', 7, ey=.7); an[o] = {"rotation": [0, f"{S_(260, fase - i * 52)}*{9 if i else 4}", 0]}; r = o
        for s in (-1, 1): p = g.osso(f"{pre}l{i}{'e' if s > 0 else 'd'}", o, P(s * .5, 0, -2.4 + i * 1.3)); g.haste(p, P(s * .5, 0, -2.4 + i * 1.3), P(s * 1.9, -.7, -2 + i * 1.3), .16 * k, 'esc_casco'); an[p] = {"rotation": [0, f"{S_(vel, fase - i * 60)}*{s * 22}", 0]}
    o = f'{pre}s0'; [g.haste(o, P(s * .3, .1, -3), P(s * 1.7, .8, -5), .12 * k, 'esc_casco') for s in (-1, 1)]; [g.haste(o, P(s * .4, -.1, -2.9), P(s * .15, -.2, -3.9), .22 * k, 'dente') for s in (-1, 1)]; return o
def vagalume(g, an, pre, pai, c, k, vel=2200, fase=0, **_):
    x, y, z = c; o = g.osso(pre + 'c', pai, c); P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); _corpo(g, o, P, k, ((-1.8, -.2, .45, .6, 'casco_escuro', 0, 0), (-.2, 1, .6, .6, 'casco_escuro', 0, -.1))); b = g.osso(pre + 'b', o, P(0, -.1, 1)); g.cano(b, P(0, -.1, 1), P(0, -.3, 2.8), .62 * k, .25 * k, 'luz_vaga', 8); g.centro(b, P(0, -.2, 1.9), (2.4 * k, 2.4 * k, .02), 'halo_vaga'); an[b] = {"scale": f"0.75+math.max(0,{S_(140, fase)})*0.75"}
    for s in (-1, 1): a = g.osso(f"{pre}a{'e' if s > 0 else 'd'}", o, P(s * .2, .5, -.6)); _asa(g, a, P(s * .2, .5, 0), s, 3.6 * k, 1.8 * k, 'asa_vespa'); an[a] = {"rotation": [0, f"{s}*-16", f"{s}*(14+{S_(vel, fase)}*42)"]}; g.haste(o, P(s * .2, .2, -1.8), P(s * .8, .9, -2.9), .1 * k, 'casco_escuro')
    an[o] = {"rotation": [f"-10+{S_(110, fase)}*8", 0, f"{S_(90, fase)}*10"]}; return o
#          modelo      no chao  quantos  tamanho  espalha
BANDOS = dict(libelula=(libelula, 0, 3, 1., 11), gafanhoto=(gafanhoto, 1, 4, 1., 9), formiga=(formiga, 1, 6, .95, 9), escorpiao=(escorpiao, 1, 2, 1.25, 8), aranha=(aranha, 1, 3, 1.2, 9), joaninha=(joaninha, 0, 5, 1.05, 10), mariposa=(caveira, 0, 3, 1.05, 11), centopeia=(centopeia, 1, 2, 1.2, 8), vagalume=(vagalume, 0, 5, 1., 11))
def bando(nome, pos):
    """alguns do mesmo tipo voando ou andando juntos: cada um com o seu jeito, numa peca so"""
    f, chao, n, k, esp = BANDOS[nome]; g = Geo('bando_' + nome, pos, 4, 4, .5); an = {}; g.osso('raiz'); R = random.Random(nome); g.troca = {'asa_roxa': 'asa_caveira', 'asa_roxa2': 'asa_caveira2'} if nome == 'mariposa' else {}
    for i in range(n):
        a = i * 137.5; r = esp * math.sqrt((i + .4) / n) * (.9 if n > 1 else 0); x, z = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r; y = 1.4 * k if chao else R.uniform(-5, 7); fa = i * 77
        o = g.osso(f'n{i}', 'raiz', (x, y, z)); an[o] = {"position": [f"{S_(R.uniform(60, 120), fa)}*{2.4 if chao else 4}", 0 if chao else f"{S_(R.uniform(90, 170), fa * 2)}*4", f"{S_(R.uniform(50, 110), fa + 90)}*{2.4 if chao else 4}"], "rotation": [0, f"{S_(R.uniform(60, 120), fa + 90)}*{16 if chao else 22}", 0]}
        f(g, an, f'i{i}', o, (x, y, z), k * R.uniform(.85, 1.2), fase=fa)
    return g, an
# ---------- cobras ----------
CORES = dict(coral=('cob_coral', 'cob_ventre'), jade=('cob_jade', 'cob_ventre'), noite=('cob_noite', 'cob_ventre2'))
NC, PASSO_C = 9, 4.2
def _raio(u, r): return r * (.62 + .5 * math.sin(math.pi * min(1, u * 1.15 + .12)) if u < .8 else (.95 - (u - .8) * 4.4))
def _cabeca_cobra(g, an, o, c, k, cor, fase=0, dirz=-1, ataque=None):
    """cabeca em cunha com mandibula, presas e lingua bifida; olha para -z"""
    x, y, z = c; P = lambda a, b, d: (x + a * k, y + b * k, z + d * k); t, v = CORES[cor]; g.cano(o, P(0, 0, .4), P(0, .2, -1.8), .95 * k, 1.25 * k, t, 8, ey=.72, barriga=v); g.cano(o, P(0, .2, -1.8), P(0, .05, -4), 1.25 * k, .6 * k, t, 8, ey=.62); g.fecha(o, P(0, .05, -4), (0, 0, -1), .58 * k, t, 8)
    m = g.osso(o + '_mand', o, P(0, -.35, -1)); g.cano(m, P(0, -.45, -1), P(0, -.5, -3.9), .8 * k, .42 * k, v, 7, ey=.4); b = ataque or f"math.max(0,{S_(47, fase)}-0.86)*7"; an[m] = {"rotation": [f"({b})*38+2", 0, 0]}
    for s in (-1, 1): g.centro(o, P(s * 1.02, .55, -2.3), (.35 * k, .5 * k, .7 * k), 'luz_vaga'); g.haste(o, P(s * .4, -.2, -3.6), P(s * .4, -1.1, -3.7), .16 * k, 'dente')
    l = g.osso(o + '_ling', o, P(0, -.25, -4)); g.centro(l, P(0, -.25, -4.9), (.18 * k, .06, 1.9 * k), 'luz_rubra'); [g.haste(l, P(0, -.25, -5.8), P(s * .5, -.1, -6.7), .1 * k, 'luz_rubra') for s in (-1, 1)]; an[l] = {"scale": [1, 1, f"math.max(0.05,{S_(330, fase)}*{S_(61, fase)})"], "rotation": [f"{S_(900, fase)}*16", 0, 0]}
def cobra(pos, cor):
    """a cobra solta: o corpo segue por onde a cabeca passou, com o S de quem rasteja"""
    g = Geo('cobra_' + cor, pos, 7, 4, .6); an = {}; g.osso('raiz'); t, v = CORES[cor]; h = 1.5; pai = g.osso('cab', 'raiz', (0, h, 0)); _cabeca_cobra(g, an, pai, (0, h, 0), 1.15, cor, ataque=f"q.property('njsakura:modo')==1?0.9:math.max(0,{S_(47)}-0.86)*5"); Wv = 300
    # modo 1: o bote; a cabeca levanta e o pescoco faz o S
    B = "(q.property('njsakura:modo')==1?1:0)"; an[pai] = {"rotation": [f"{S_(80)}*4", f"{S_(Wv, 60)}*9", 0], "position": [f"{S_(Wv)}*0.7", f"0.6+{S_(70)}*0.5+{B}*6", 0]}
    for i in range(NC):
        z = i * PASSO_C; o = g.osso(f's{i + 1}', pai if i else 'raiz', (0, h, z)); r0, r1 = _raio(i / NC, 1.5), max(.12, _raio((i + 1) / NC, 1.5)); g.cano(o, (0, h, z - .3), (0, h, z + PASSO_C), r0, r1, t, 9, ey=.86, barriga=v, v0=0, v1=1); amp = 11 + i * 2.4
        an[o] = {"rotation": [f"-v.ci{i + 1}" + (f"-{B}*{(34, -22, -14)[i]}" if i < 3 else ''), f"v.cg{i + 1}+{S_(Wv, -i * 58)}*{r3(amp if i else 6)}", f"{S_(Wv, -i * 58)}*4"]}; pai = o; an[o].update({} if i else {"position": an['cab']["position"]})
        for q in range(2): g.centro(o, (0, h + r0 * .84, z + 1 + q * 2), (.5, .3, 1.1), 'cob_crista')
    return g, an
PRE_COBRA = fisica.corda(NC, PASSO_C / 16)
def cobras_corpo(pos, quais=('coral', 'jade', 'noite'), ombro=0):
    """as cobras enroladas nele: uma na cintura e no peito, uma em cada braco. As ondas correm pelo corpo delas e as cabecas olham em volta"""
    g = Geo('cobras', pos, 5, 5, 1.2); an = {}; g.osso('root'); g.osso('waist', 'root', (0, 12, 0)); g.osso('body', 'waist', (0, 24, 0)); g.osso('rightArm', 'body', (-5, 22, 0)); g.osso('leftArm', 'body', (5, 22, 0))
    def espiral(nome, raiz, f, n, r, cor, fase, cab):
        """f(u) -> ponto; cada gomo e um osso filho do anterior, e respira um pouco depois dele"""
        t, v = CORES[cor]; pai = raiz; p = [f(i / n) for i in range(n + 1)]
        for i in range(n):
            o = g.osso(f'{nome}{i}', raiz, p[i]); r0, r1 = max(.16, _raio(1 - i / n, r)), _raio(1 - (i + 1) / n, r); g.cano(o, p[i], p[i + 1], r0, r1, t, 8, barriga=None); g.cano(o, p[i + 1], [p[i + 1][q] + (p[i + 1][q] - p[i][q]) * .12 for q in range(3)], r1, r1, t, 8); c = [p[i][0] - f(-1)[0], 0, p[i][2] - f(-1)[2]]; m = math.hypot(c[0], c[2]) or 1
            an[o] = {"position": [f"{S_(140, fase - i * 34)}*{r3(-c[0] / m * .55)}", f"{S_(110, fase - i * 34)}*0.5", f"{S_(140, fase - i * 34)}*{r3(c[2] / m * .55)}"], "scale": f"1+{S_(140, fase - i * 34)}*0.07"}
        # pescoco livre em tres gomos e a cabeca
        q, pai = p[-1], raiz
        for i, (d, e) in enumerate(cab[:-1]): b = tuple(q[w] + d[w] for w in range(3)); o = g.osso(f'{nome}n{i}', pai, q); g.cano(o, q, b, r * .72, r * .68, t, 8, barriga=None); an[o] = {"rotation": [f"{S_(74, fase - i * 40)}*{9 + i * 3}+v.cb_a*{e}", f"{S_(53, fase - i * 36)}*{14 + i * 4}", f"{S_(61, fase - i * 30)}*8"]}; pai, q = o, b
        h = g.osso(nome + 'h', pai, q, cab[-1]); _cabeca_cobra(g, an, h, q, r * .82, cor, fase, ataque=f"math.max(v.cb_a*0.8,math.max(0,{S_(47, fase)}-0.8)*4)"); an[h] = {"rotation": [f"{S_(66, fase)}*10-v.cb_a*14", f"{S_(43, fase)}*24", 0]}
    if 'coral' in quais:
        def tronco(u):
            if u < 0: return (0, 0, 0)
            a = u * math.tau * 2.35 + .6; y = 11.4 + u * 12.4; return (math.cos(a) * 5.7, y, math.sin(a) * 4.1)
        espiral('ct', 'body', tronco, 30, 1.25, 'coral', 0, [((1.2, 2.4, 1.8), -20), ((.4, 2.6, -1.4), 16), ((-.6, 1.4, -2.4), 20), (0, 14, 0)])
    for s, cor, l in ((-1, 'jade', 'rightArm'), (1, 'noite', 'leftArm')):
        if cor not in quais: continue
        def braco(u, s=s):
            if u < 0: return (s * 6, 0, 0)
            a = s * (u * math.tau * 2.6) + 1.2; return (s * 6 + math.cos(a) * 3.1, 23.4 - u * 10.4, math.sin(a) * 3.1)
        espiral('cb' + l[0], l, braco, 26, .95, cor, 70 * s, [((s * .6, -1.2, -1.8), -24), ((s * .4, .4, -2.2), 20), ((0, 1, -1.8), 18), (8, 0, 0)])
    return g, an
import cauda2
PRE_CORPO = [x for x in cauda2.PRE] + ["v.cb_a=v.nj_s;"]
# ---------- os grandes ----------
def lagarto(pos):
    """dragao-de-komodo imperial: corpo baixo que ondula, papo, crista e rabo comprido"""
    g = Geo('lagarto', pos, 9, 4, 1); an = {}; K = "math.sin(math.clamp(v.attack_time,0,1)*180)"; W = f"{M}*52"; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 9, 0)); an['corpo'] = {"position": [0, f"{S_(60)}*0.4", 0], "rotation": [f"{S_(60)}*1.2", f"math.sin({W})*7", f"math.sin({W}+90)*3"]}
    for a, b, r0, r1 in ((-9, -3, 5, 6.4), (-3, 5, 6.4, 6.2), (5, 11, 6.2, 4)): g.cano('corpo', (0, 9, a), (0, 9, b), r0, r1, 'lag_pele', 12, ey=.78, barriga='lag_ventre')
    [g.centro('corpo', (0, 13.8 - abs(i - 4) * .22, -8 + i * 2.2), (.5, 3 - abs(i - 4) * .3, 2), 'lag_crista', rot=(24, 0, 0)) for i in range(9)]; p = g.osso('pesc', 'corpo', (0, 10, -8)); g.cano(p, (0, 10, -8), (0, 12.6, -14), 4.6, 3.6, 'lag_pele', 11, barriga='lag_ventre'); an[p] = {"rotation": [f"{S_(52)}*4-{K}*24", f"math.sin({W}-60)*-6+{S_(33)}*8", 0]}
    h = g.osso('cabeca', p, (0, 12.8, -14)); g.cano(h, (0, 12.8, -13.4), (0, 13, -18), 3.7, 3.4, 'lag_pele', 10, ey=.74); g.cano(h, (0, 13, -18), (0, 12.2, -24), 3.4, 1.9, 'lag_pele', 10, ey=.6); g.fecha(h, (0, 12.2, -24), (0, 0, -1), 1.8, 'lag_pele', 10); m = g.osso('mand', h, (0, 11.4, -15.4)); g.cano(m, (0, 11.2, -15), (0, 10.9, -23.4), 2.8, 1.5, 'lag_ventre', 9, ey=.4); an[h] = {"rotation": [f"{S_(45)}*4+q.target_x_rotation*0.5", f"{S_(29)}*9+q.target_y_rotation*0.4", f"{S_(37)}*4"]}; an[m] = {"rotation": [f"math.max(0,{S_(38)}-0.5)*14+{K}*34", 0, 0]}
    for s in (-1, 1): g.centro(h, (s * 2.9, 14.4, -17.4), (.9, 1.6, 2), 'luz_vaga'); g.centro(h, (s * 2.6, 15.6, -17.2), (1.6, .8, 3), 'lag_crista', rot=(0, 0, s * -20)); [g.haste(h, (s * (2.6 - i * .22), 11.8, -18 - i * 1.2), (s * (2.6 - i * .22), 10.7, -18 - i * 1.2), .36, 'dente') for i in range(5)]
    l = g.osso('lingua', m, (0, 11.6, -22)); g.centro(l, (0, 11.6, -25.6), (.7, .1, 7), 'luz_rubra'); [g.haste(l, (0, 11.6, -29), (s * 1.3, 11.8, -32), .3, 'luz_rubra') for s in (-1, 1)]; an[l] = {"scale": [1, 1, f"math.max(0.05,{S_(280)}*{S_(47)}*1.2)"], "rotation": [f"{S_(620)}*9", 0, 0]}
    pai, z = 'corpo', 11
    for i in range(8): o = g.osso(f'rabo{i}', pai, (0, 9 - i * .5, z)); q = 5.4 - i * .3; g.cano(o, (0, 9 - i * .5, z - .4), (0, 8.5 - i * .5, z + q), 4 - i * .48, max(.2, 3.5 - i * .48), 'lag_pele', 10, ey=.86, barriga='lag_ventre'); g.centro(o, (0, 9 - i * .5 + 3.6 - i * .42, z + 2), (.4, 1.8 - i * .14, 2.4), 'lag_crista', rot=(24, 0, 0)); an[o] = {"rotation": [f"{S_(48, -i * 24)}*2-v.ci{i + 1}*0.6", f"v.cg{i + 1}*0.8+{S_(52, -i * 30)}*{4 + i}+math.sin({W}-{90 + i * 34})*7", 0]}; pai = o; z += q
    for i, (s, zz) in enumerate(((-1, -6), (1, -6), (-1, 7), (1, 7))):
        f = 0 if i in (0, 3) else 180; a = g.osso(f'pata{i}', 'corpo', (s * 5, 8.6, zz)); b = g.osso(f'mao{i}', a, (s * 10, 7, zz + 1)); g.cano(a, (s * 4, 8.8, zz), (s * 10, 7, zz + 1), 2.4, 1.9, 'lag_pele', 9); g.cano(b, (s * 10, 7.4, zz + 1), (s * 10.6, 1.2, zz - .6), 1.8, 1.4, 'lag_pele', 9); g.centro(b, (s * 10.8, .7, zz - 2), (3.4, 1.2, 4), 'lag_pele'); [g.haste(b, (s * (10.8 + w), .8, zz - 3.6), (s * (10.8 + w * 1.5), .2, zz - 5.6), .5, 'casco_escuro') for w in (-1.2, 0, 1.2)]
        an[a] = {"rotation": [0, f"math.sin({W}+{f})*{s * 26}", f"{s}*math.max(0,math.cos({W}+{f}))*20*math.min(q.modified_move_speed*3,1)"]}; an[b] = {"rotation": [f"math.sin({W}+{f})*10", 0, f"{s}*math.max(0,math.cos({W}+{f}))*-16*math.min(q.modified_move_speed*3,1)"]}
    return g, an
PRE_LAGARTO = fisica.corda(8, 5 / 16)
def _grande(n, pos, f, k, y, larg, alt, vel, **x):
    g = Geo(n, pos, larg, alt, 1); an = {}; g.osso('raiz'); f(g, an, 'x', 'raiz', (0, y, 0), k, vel=vel); return g, an
def _andando(an, K=None):
    """no bicho grande as patas seguem o chao de verdade, nao o relogio"""
    for o, d in an.items():
        if o[1:2] == 'p' and 'rotation' in d: d['rotation'] = [str(v).replace(f"{L}*60", f"{M}*70") if isinstance(v, str) else v for v in d['rotation']]
    return an
def escorpiao_imperial(pos):
    g, an = _grande('escorpiao_imperial', pos, escorpiao, 6.4, 6, 7, 5, 60); _andando(an); K = "math.sin(math.clamp(v.attack_time,0,1)*180)"
    for i in range(4): an[f'xt{i}']['rotation'][0] += f"-{K}*{(6, 18, 26, 30)[i]}"
    for l, s in (('e', 1), ('d', -1)): an['xg' + l]['rotation'][1] += f"-{s}*{K}*24"
    for i in range(5): g.centro('xc', (0, 13 - abs(i - 1.5) * .7, -9 + i * 4.6), (9 - abs(i - 1.5) * 1.6, 1.4, 3.6), 'esc_casco', rot=(-8, 0, 0))
    return g, an
def aranha_imperial(pos):
    g, an = _grande('aranha_imperial', pos, aranha, 6, 9, 8, 5, 60); _andando(an); an['xc'] = {"position": [0, f"{S_(70)}*0.6", 0], "rotation": [f"{S_(70)}*1.5-math.sin(math.clamp(v.attack_time,0,1)*180)*24", f"{S_(41)}*3", 0]}; [g.haste('xc', (s * 2, 16, 12), (s * 6, 21, 16), .9, 'casco_escuro') for s in (-1, 1)]; return g, an
def libelula_imperial(pos):
    g, an = _grande('libelula_imperial', pos, libelula, 5.4, 12, 10, 4, 1500); an['xc'] = {"position": [0, f"{S_(120)}*1.4", 0], "rotation": ["math.clamp(q.vertical_speed*-3,-24,24)+math.min(q.modified_move_speed,1)*8", 0, "math.clamp(q.yaw_speed*-0.2,-22,22)"]}; [g.haste('xc', (s * 1.6, 9, -8 + i * 3), (s * 5, 4.6, -7 + i * 3.4), .7, 'lib_corpo') for s in (-1, 1) for i in range(3)]; return g, an
NN, PASSO_N = 9, 6.4
def naja(pos):
    """a naja imperial: o tronco sobe do chao, o capuz abre e o rabo segue com fisica"""
    g = Geo('naja', pos, 7, 5, 1.4); an = {}; K = "math.sin(math.clamp(v.attack_time,0,1)*180)"; g.osso('raiz'); t, v = 'cob_jade', 'cob_ventre'; pai = g.osso('base', 'raiz', (0, 2.6, 0)); p = [(0, 2.6, 0), (0, 5.4, -3.6), (0, 11, -5), (0, 17.4, -4.4), (0, 23, -3)]
    for i in range(4): o = g.osso(f'torre{i}', pai, p[i]); g.cano(o, p[i], p[i + 1], 2.7 - i * .1, 2.6 - i * .1, t, 11, barriga=v); an[o] = {"rotation": [f"{S_(58, -i * 40)}*{3 + i}+{K}*{(6, 14, 16, 12)[i]}", f"{S_(44, -i * 46)}*{5 + i * 1.6}", f"{S_(51, -i * 44)}*{5 + i}"]}; pai = o
    c = g.osso('capuz', pai, (0, 20, -4))
    for s in (-1, 1):
        q = [(s * 1.6, 25.4, -3.4), (s * 6.8, 23.4, -3), (s * 7.6, 19, -3.2), (s * 4.6, 14, -4), (s * 1.2, 12, -4.6)]; ce = g.osso(f"cap{'e' if s > 0 else 'd'}", c, (0, 20, -4)); [g.haste(ce, q[i], q[i + 1], 1.3, t) for i in range(4)]; [g.centro(ce, (s * 3.6, 20, -3.9 + d), (7, 11, .3), 'capuz', rot=(0, s * (8 if d else -8), s * -6)) for d in (0, .5)]; an[ce] = {"rotation": [0, f"{s}*({S_(58)}*7-8*{K})", 0], "scale": [f"0.94+{S_(58)}*0.08+{K}*0.16", 1, 1]}
    h = g.osso('cabeca', pai, (0, 23.4, -3)); _cabeca_cobra(g, an, h, (0, 24.4, -3), 2.3, 'jade', ataque=f"math.max({K},math.max(0,{S_(41)}-0.84)*5)"); an[h] = {"rotation": [f"{S_(58, -170)}*5+q.target_x_rotation*0.6-{K}*20", f"{S_(37)}*10+q.target_y_rotation*0.6", 0]}; pai = 'base'
    for i in range(NN): z = i * PASSO_N; o = g.osso(f's{i + 1}', pai, (0, 2.6, z)); g.cano(o, (0, 2.6, z - .6), (0, 2.6, z + PASSO_N), _raio(.3 + i / NN * .7, 2.5) if i else 2.6, max(.2, _raio(.3 + (i + 1) / NN * .7, 2.5)), t, 10, ey=.86, barriga=v); an[o] = {"rotation": [f"-v.ci{i + 1}", f"v.cg{i + 1}+{S_(90, -i * 50)}*{9 + i * 2}+math.sin({M}*60-{i * 56})*12", 0]}; pai = o
    return g, an
PRE_NAJA = fisica.corda(NN, PASSO_N / 16)
def texturas(P, U):
    """ladrilhos da fauna, na segunda folha. U: ferramentas de pintura da arte4"""
    import numpy as np
    from PIL import Image, ImageDraw
    from arte import T, rgb, mistura, base
    esc, mar, luz, pel, ner = U['escama'], U['marmore'], U['luz'], U['pelagem'], U['rachado']
    def desenho(f, Z=6):
        im = Image.new('RGBA', (T * Z, T * Z), (0, 0, 0, 0)); f(ImageDraw.Draw(im), Z); a = np.array(im.convert('RGBa').resize((T, T), Image.BOX).convert('RGBA')); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); return Image.fromarray(a)
    def asa_l(d, Z):
        p = [(0, 14), (8, 8), (24, 6), (31, 10), (30, 18), (22, 22), (8, 20)]; d.polygon([(x * Z, y * Z) for x, y in p], fill='#c9f1ff', outline='#2a5a7a'); [d.line([(0, 15 * Z), (x * Z, y * Z)], fill='#4a90b8', width=Z // 2) for x, y in ((24, 7), (30, 13), (23, 21), (10, 19))]; [d.line([(x * Z, 8 * Z), ((x - 1) * Z, 20 * Z)], fill='#7ec4e0', width=max(1, Z // 3)) for x in range(6, 30, 4)]; d.rectangle([24 * Z, 7 * Z, 27 * Z, 9 * Z], fill='#1c3c5a')
    P('asa_libelula', desenho(asa_l))
    def asa_c(baixo):
        def f(d, Z):
            p = [(0, 6), (10, 1), (24, 7), (25, 16), (17, 28), (6, 20)] if baixo else [(0, 22), (6, 11), (18, 2), (31, 2), (29, 13), (20, 23), (6, 28)]; d.polygon([(x * Z, y * Z) for x, y in p], fill='#c88a28' if baixo else '#5a3a1c', outline='#120a06'); R = random.Random(5 + baixo)
            for _ in range(16): a, b, q = R.uniform(3, 26), R.uniform(4, 24), R.uniform(1, 3); d.ellipse([(a - q) * Z, (b - q * .5) * Z, (a + q) * Z, (b + q * .5) * Z], fill=R.choice(('#2a160a', '#8a5a28', '#d8b070', '#1a0e08')))
            d.line([(x * Z, y * Z) for x, y in p + p[:1]], fill='#120a06', width=Z)
        return f
    P('asa_caveira', desenho(asa_c(False))); P('asa_caveira2', desenho(asa_c(True)))
    def cranio(d, Z): d.ellipse([5 * Z, 2 * Z, 27 * Z, 22 * Z], fill='#f0e2b8'); d.rectangle([10 * Z, 18 * Z, 22 * Z, 29 * Z], fill='#f0e2b8'); [d.ellipse([a * Z, 9 * Z, (a + 7) * Z, 17 * Z], fill='#140c08') for a in (7, 18)]; d.polygon([(16 * Z, 16 * Z), (14 * Z, 20 * Z), (18 * Z, 20 * Z)], fill='#140c08'); [d.line([(x * Z, 23 * Z), (x * Z, 29 * Z)], fill='#140c08', width=Z) for x in (13, 16, 19)]
    P('cranio', desenho(cranio))
    P('lib_corpo', mar('#1c8aa0', '#7afff0', 921)); P('luz_mar_lib', luz('#2ae0c0', '#f0fff8', 150)); P('gaf_corpo', mar('#7aa83a', '#3a5a1c', 922)); P('gaf_asa', pel('#a8c060', '#5a6a2c', 923)); P('for_corpo', mar('#5a1c14', '#c8583a', 924)); P('esc_casco', mar('#241c34', '#6a5a90', 925)); P('ara_pelo', pel('#2a2028', '#0c080c', 926))
    def pintas(d, Z): d.rectangle([0, 0, T * Z, T * Z], fill='#d81c24'); d.rectangle([0, 0, T * Z, 3 * Z], fill='#ff6a5a'); [d.ellipse([(x - q) * Z, (y - q) * Z, (x + q) * Z, (y + q) * Z], fill='#160a0c') for x, y, q in ((8, 9, 3.4), (22, 12, 3), (13, 22, 3.6), (27, 25, 2.6), (3, 27, 2.4))]
    P('joa_casco', desenho(pintas)); P('cen_casco', mar('#8a1c1c', '#ff7a3a', 927)); P('luz_vaga', luz('#d8ff3a', '#fffff0', 60)); 
    def halo(d, Z): [d.ellipse([(16 - q) * Z, (16 - q) * Z, (16 + q) * Z, (16 + q) * Z], fill=c) for q, c in ((9, '#c8f03a'), (6, '#ecff8a'), (3, '#ffffff'))]
    P('halo_vaga', desenho(halo))
    def aneis(im, faixas):
        a = np.array(im).astype(int); y = 0
        for h, c in faixas: a[y:y + h, :, :3] = np.clip(a[y:y + h, :, :3] * .35 + np.array(rgb(c)) * .65 + 10, 0, 255); y += h
        return Image.fromarray(a.astype('uint8'))
    P('cob_coral', aneis(esc('#b01c1c', '#ff5a3a', '#3a0606', 931), ((12, '#d8242a'), (3, '#ffd23a'), (6, '#140c10'), (3, '#ffd23a'), (8, '#d8242a')))); P('cob_jade', esc('#1c7a4a', '#6affa8', '#06281a', 932, '#d8ffb0')); P('cob_noite', esc('#2c1c5a', '#8a5aff', '#0c0620', 933, '#e0b0ff')); P('cob_ventre', mar('#f0e2b0', '#b89a5a', 934)); P('cob_ventre2', mar('#b8a0e0', '#5a3a90', 935)); P('cob_crista', mar('#ffe08a', '#c8782a', 936))
    P('lag_pele', esc('#4a5a34', '#9ab05a', '#1c2412', 941, '#d8e08a')); P('lag_ventre', mar('#d8c890', '#8a7a4a', 942)); P('lag_crista', mar('#c85a2a', '#ffb05a', 943))
    def capuz(d, Z):
        d.ellipse([0, 0, T * Z, T * Z], fill='#1c7a4a'); d.ellipse([3 * Z, 3 * Z, 29 * Z, 29 * Z], fill='#38b070'); [d.arc([(16 - q) * Z, (14 - q) * Z, (16 + q) * Z, (14 + q) * Z], 20, 160, fill='#ffe08a', width=2 * Z) for q in (6, 11)]; [d.ellipse([(x - 3) * Z, 8 * Z, (x + 3) * Z, 14 * Z], fill='#ffe08a') for x in (9, 23)]; [d.ellipse([(x - 1.6) * Z, 9.4 * Z, (x + 1.6) * Z, 12.6 * Z], fill='#0c1c12') for x in (9, 23)]
    P('capuz', desenho(capuz))
INTEIROS_ = {'asa_libelula', 'asa_caveira', 'asa_caveira2', 'cranio', 'halo_vaga', 'capuz'}
def visuais(pos): return {**{'bando_' + n: bando(n, pos) for n in BANDOS}}
def corpos(pos):
    """uma peca por jeito: quais cobras ainda estao nele"""
    out = {}
    for m in range(1, 8): q = [c for i, c in enumerate(CORES) if m >> i & 1]; g, a = cobras_corpo(pos, q); g.nome = f'cobras_{m}'; out[m] = (g, a)
    return out
