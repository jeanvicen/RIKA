"""Furia: do instinto (nivel 1) ate a raposa gigante de dez caudas (nivel 10). Pelo macio, tubo redondo e onda que corre da base a ponta."""
import math
from geo import *
from vestes import onda, petalas_soltas, VEL
import furia as velha
from furia import leque, enroladas, golpe, nascer, ESCALA, OLHA, passo, tufo
# a peca vestida nao enxerga as variaveis do jogador: o golpe vem de c.owning_entity
PRE = ["v.nj_at=c.owning_entity->v.attack_time;", "v.nj_s=math.sin(math.clamp(v.nj_at,0,1)*180);", "v.nj_t=math.mod(q.life_time,20);", "v.nj_g=q.is_sneaking?1:0;", "v.nj_c=math.clamp(q.modified_move_speed*1.15,0,1)*(1-v.nj_g);", "v.nj_a=q.is_on_ground?0:1;", "v.nj_l=(1-v.nj_g)*(1-v.nj_c);", "v.nj_p=v.nj_l*math.clamp(math.sin(math.clamp(v.nj_t-5,0,4)*45)*1.7,0,1);", "v.nj_h=math.clamp(v.nj_t-13,0,2.4);", "v.nj_h=0.5-math.cos(v.nj_h*150)*0.5;"]
G, C, A_, S_, P_, H = ['v.nj_' + k for k in 'gcasph']
RAIO = (.5, .86, 1.12, 1.26, 1.24, 1.04, .7, .24)
def perfil(u): i = min(6.999, max(0, u * 7)); k = int(i); return RAIO[k] + (RAIO[k + 1] - RAIO[k]) * (i - k)
def cauda(g, an, nome, pai, base, giro, segs, comp, larg, n, cor, vel=118, lado=0, amp=1., brancas=False):
    x, y, z = base; ant = g.osso(nome, pai, base, giro); ab = giro[1]
    an[nome] = {"rotation": [f"math.sin(q.life_time*{r3(vel * .6)}+{n * 53})*{r3(9 * amp)}-{C}*{r3(giro[0] * .62)}+{A_}*(1-{C})*18+{P_}*14+{S_}*34-{G}*{r3(giro[0] * .7)}", f"math.sin(q.life_time*{r3(vel * .43)}+{n * 71})*{r3(13 * amp)}-{C}*{r3(ab * .66)}-{S_}*{r3(ab * .8)}", 0]}
    for k in range(segs):
        o = g.osso(f'{nome}_{k}', ant, (x, y, z), ((7 if k == 0 else -6 if k < segs * .55 else 6), 0, 0)); u, v = k / segs, (k + 1) / segs; r0, r1 = larg * .5 * perfil(u), larg * .5 * perfil(v); i = min(3, int(u * 4)); t = f'rabo_{cor}{i}'; q = (u * 4) % 1
        g.cano(o, (x, y, z - r0 * .3), (x, y, z + comp + r1 * .12), r0, r1, t, 8, v0=q, v1=min(1, q + 4 / segs))
        if k == segs - 1: g.fecha(o, (x, y, z + comp), (0, 0, 1), r1, t, 8)
        m = f'mecha_{cor}' if i < 2 else f'mechap_{cor}'       # fiapos dos quatro lados, apontando para tras
        for j in range(4 if larg > 4.6 else 3): r = (r0 + r1) * .5; g.cubo(o, (x - r * .75, y + r * .9, z), (r * 1.5, 0, comp * 1.3), m, rot=(-13, 0, j * (90 if larg > 4.6 else 120) + (k % 2) * 45), piv=(x, y, z))
        f1, f2, p = -k * 44 + n * 47, -k * 44 + n * 61, 1 + .7 * u
        rx = f"math.sin(q.life_time*{vel}+{f1})*{r3(10 * amp * p)}*(1-{P_}*0.6-{G}*0.7)+{C}*math.sin(q.life_time*460+{n * 40 - k * 52})*{r3(6 * p)}+{S_}*{r3(16 + 9 * u)}+{P_}*{r3(-4 if u < .5 else 16)}-{G}*{3 if k else 20}"
        ry = f"math.sin(q.life_time*{r3(vel * .77)}+{f2})*{r3(15 * amp * p)}*(1-{P_}*0.6-{C}*0.5-{G}*0.7)+{G}*{r3(lado * 27 if k else lado * 8)}"
        an[o] = {"rotation": [rx, ry, f"{H}*{lado * 16}"]}; z += comp; ant = o
    return ant
def orelhas(g, an, cor, k=1.):
    """so as orelhas: nascem do cabelo, com pelo por dentro, e nao param quietas"""
    for s in (-1, 1):
        p = (s * 2.5, 31.4, .2); o = g.osso(f'orelha{s + 1}', 'head', p); TQ = f"math.clamp(math.sin(q.life_time*{97 + 14 * s}+{s * 50})*5-3.6,0,1)"; t0, t1 = f'rabo_{cor}1', f'rabo_{cor}3'
        an[o] = {"rotation": [f"math.sin(q.life_time*120+{s * 40})*12-{VEL}*26+{TQ}*math.sin(q.life_time*1400)*16-q.is_sneaking*34", f"{s}*(math.sin(q.life_time*88+{s * 70})*24+{TQ}*26)", f"{-s}*(4+math.sin(q.life_time*150+{s * 30})*12+q.is_sneaking*20)"]}
        for i, (w, h, e) in enumerate(((3.4, 1.5, 1.5), (2.9, 1.4, 1.3), (2.2, 1.3, 1.1), (1.4, 1.2, .9), (.7, 1., .7))): yy = 31.2 + sum((1.5, 1.4, 1.3, 1.2)[:i]); g.cubo(o, (s * (2.5 + i * .28) - w * k / 2, yy, .2 - e / 2), (w * k, h + .1, e), t0 if i < 3 else t1); (g.cubo(o, (s * (2.5 + i * .28) - w * .3, yy, .2 - e / 2 - .06), (w * .6, h + .1, .05), 'pano_rosa') if i < 4 else None)
        g.cubo(o, (s * 2.5 - 1.3, 31, -.75), (2.6, 3.2, 0), f'mecha_{cor}', rot=(6, 0, 180), piv=(s * 2.5, 32.4, -.75))
def cor(n): return 'a' if n < 4 else 'b' if n < 7 else 'c'
def manto(pos, n):
    g = Geo(f'furia_{n}', pos, 14, 10, 1.8); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'head')]; c = cor(n); g.osso('roda', 'body', (0, 13, 2.2)); an['roda'] = {"rotation": [0, 0, f"{H}*360"]}
    for i, (a, sobe) in enumerate(leque(n)): cauda(g, an, f'rabo{i}', 'roda', (0, 13, 2.2), (sobe, a, 0), 8, 4.2 + n * .22, 3.6 + n * .06, i, c, 118 + n * 4, 1 if a >= 0 else -1)
    orelhas(g, an, c)
    if n >= 4: petalas_soltas(g, an, 'body', (0, 14, 0), 11 + n * .5, 4 + n, 'petala_fogo' if c == 'c' else 'petala', 1.8, 120, 8)
    return g, an
def raposa(pos):
    """nivel 10: a raposa de brasa. Usa o corpo antigo com pelo novo e dez caudas redondas"""
    from criaturas import deus
    def f(g, an):
        velho = velha.cauda; velha.cauda = lambda g, an, nome, pai, base, giro, segs, comp, larg, n, tiles, amp=1., vel=55, lado=0: cauda(g, an, nome, pai, base, giro, 9, 13, 10.5, n, 'c', 74, lado)
        try: velha._furia(g, an)
        finally: velha.cauda = velho
    g, an = deus('furia', pos, f, 40, 30, 10, TROCA); g.nome = 'deus_furia'; return g, an
TROCA = {'petalas': 'rabo_c1', 'petalas_escuras': 'rabo_c0', 'petalas_claras': 'rabo_c2', 'petalas_brancas': 'rabo_c3', 'petala': 'petala_fogo', 'flor': 'flor_fogo', 'olho': 'luz_fogo'}
