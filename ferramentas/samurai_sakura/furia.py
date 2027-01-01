"""Furia: do instinto (nivel 1) ate a raposa gigante de dez caudas (nivel 10)."""
import math
from geo import *
from vestes import onda, petalas_soltas, VEL
from criaturas import passo, tufo, deus, SOCO, OLHA
# estados das caudas, calculados uma vez por quadro (pre_animation do attachable)
#  g guarda (agachado ou apanhando)  c corrida  a ar  s golpe  p pavao (leque aberto)  h helice  o olhada (uma cauda de cada vez)
PRE = ["v.nj_t=math.mod(q.life_time,24);", "v.nj_g=math.clamp(q.is_sneaking+q.hurt_time*0.3,0,1);", "v.nj_c=math.min(q.modified_move_speed*1.15,1)*(1-v.nj_g);", "v.nj_a=q.is_on_ground?0:1;", "v.nj_s=math.sin(math.clamp(v.attack_time ?? 0,0,1)*180);", "v.nj_l=(1-v.nj_g)*(1-v.nj_c);",
       "v.nj_p=v.nj_l*math.clamp(math.sin(math.clamp(v.nj_t-5,0,4)*45)*1.7,0,1);", "v.nj_h=(v.nj_t>13&&v.nj_t<15.4)?(0.5-math.cos((v.nj_t-13)*75)*0.5):0;", "v.nj_e=v.nj_l*math.clamp(math.sin(math.clamp(v.nj_t-18,0,5)*36)*1.7,0,1);"]
G, C, A_, S_, P_, H, E = ['v.nj_' + k for k in 'gcasphe']
def cauda(g, an, nome, pai, base, giro, segs, comp, larg, n, tiles, amp=1., vel=55, lado=0):
    """cauda comprida e viva: cada pedaco atrasado em relacao ao anterior. Descansando ela abre em leque, gira em helice e faz coracao;
    correndo ela voa esticada para tras; no ar abre como paraquedas; no golpe passa por cima do ombro; na guarda se enrola no corpo"""
    x, y, z = base; ant = g.osso(nome, pai, base, giro); ab = giro[1]
    an[nome] = {"rotation": [f"-{C}*{r3(giro[0] * .62)}+{A_}*(1-{C}*0.5)*16+{P_}*12+{S_}*26-{G}*{r3(giro[0] * .7)}+math.sin(q.life_time*{vel * .7:.0f}+{n * 53})*{5 * amp:.1f}", f"-{C}*{r3(ab * .66)}+{P_}*{r3(ab * .1)}+math.sin(q.life_time*31)*{r3(ab * .12)}+math.sin(q.life_time*{vel * .5:.0f}+{n * 71})*{7 * amp:.1f}", 0]}
    for k in range(segs):
        o = g.osso(f'{nome}_{k}', ant, (x, y, z), ((8 if k == 0 else -7 if k < segs * .55 else 5), 0, 0)); u = (k + .5) / segs; w = larg * (.5 + 1.1 * math.sin(min(1, u * 1.15) * math.pi * .82)) * (1 if k < segs - 1 else .6)
        g.cubo(o, (x - w / 2, y - w / 2, z - .5), (w, w, comp + .9), tiles[min(len(tiles) - 1, int(u * len(tiles)))])
        if k % 2 and larg > 2.4: g.cubo(o, (x - w * .3, y + w * .32, z), (w * .6, w * .5, comp * .8), tiles[-1], rot=(-22, 0, 0))
        f1, f2 = -k * 40 + n * 47, -k * 40 + n * 61; ponta = 1 + .5 * u
        rx = f"(math.sin(q.life_time*{vel}+{f1})*{r3(8 * amp * ponta)}+math.sin(q.life_time*{vel * 2.3:.0f}+{n * 83 - k * 55})*{r3(3 * amp)})*(1-{P_}*0.6-{G}*0.7)+{C}*math.sin(q.life_time*420+{n * 40 - k * 52})*{r3(5 * amp * ponta)}+{S_}*{r3(17 + 5 * u)}+{P_}*{r3(-3 if k < segs * .5 else 15)}+{E}*{r3(-9 if k < segs * .4 else 21)}-{G}*{3 if k else 22}"
        ry = f"(math.sin(q.life_time*{vel * .8:.0f}+{f2})*{r3(12 * amp * ponta)}+math.sin(q.life_time*{vel * 1.7:.0f}+{n * 37 - k * 62})*{r3(4 * amp)})*(1-{P_}*0.6-{C}*0.5-{G}*0.7)+{E}*{r3(lado * (15 if k < segs * .4 else -24))}+{G}*{r3(lado * 27 if k else lado * 8)}"
        an[o] = {"rotation": [rx, ry, f"{H}*{lado * 14}"]}; z += comp; ant = o
    return ant
def leque(n):
    """angulos das caudas (giro, subida): um leque de verdade em volta do quadril, com vao entre uma e outra"""
    if n == 1: return [(0, 34)]
    A, sai = min(104, 24 + n * 9), math.radians(60); r = []
    for i in range(n):
        o = math.radians(-A + 2 * A * i / (n - 1)); q = sai - (i % 2) * .16; x, y, z = math.sin(q) * math.sin(o), math.sin(q) * math.cos(o), math.cos(q); r.append((math.degrees(math.atan2(x, z)), math.degrees(math.asin(y))))
    return r
def manto(pos, n):
    """niveis 1 a 9: so as caudas, as orelhas e petalas soltas. O rosto e a roupa do jogador ficam como sao"""
    g = Geo(f'furia_{n}', pos, 12, 9, 1.8); an = {}; corpo_jogador(g); g.o = [b for b in g.o if b['name'] in ('body', 'head')]; T = ['petalas_escuras', 'petalas', 'petalas', 'petalas_claras'] if n < 7 else ['vermelho', 'petalas_escuras', 'petalas', 'petalas_claras']
    g.osso('roda', 'body', (0, 13, 2)); an['roda'] = {"rotation": [0, 0, f"{H}*360"]}
    for i, (a, sobe) in enumerate(leque(n)): cauda(g, an, f'rabo{i}', 'roda', (0, 13, 2), (sobe, a, 0), 8, 3.7 + n * .3, 2.1 + n * .06, i, T if i % 2 else [T[0], T[0], T[1], T[3]], 1.15, 74, 1 if a >= 0 else -1)
    for s in (-1, 1):
        o = g.osso(f'orelha{s + 1}', 'head', (s * 2.7, 31.6, .4)); ES = f"math.clamp(math.sin(q.life_time*{97 + 14 * s}+{s * 50})*5-3.6,0,1)"; an[o] = {"rotation": [f"math.sin(q.life_time*110+{s * 40})*13-{VEL}*24+{ES}*math.sin(q.life_time*1500)*13-q.is_sneaking*34", f"{s}*(math.sin(q.life_time*83+{s * 70})*26+{ES}*24)", f"{-s}*(5+math.sin(q.life_time*140+{s * 30})*14+q.is_sneaking*20)"]}; r = (-6, 0, s * -14); p = (s * 2.7, 31.6, .4)
        g.cubo(o, (s * 2.7 - 1.4, 31.4, -.2), (2.8, 2.2, 1.2), 'petalas', rot=r, piv=p); g.cubo(o, (s * 2.7 - 1, 33.5, -.1), (2, 1.6, 1), 'petalas', rot=r, piv=p); g.cubo(o, (s * 2.7 - .5, 35, 0), (1, 1.2, .8), 'petalas_escuras', rot=r, piv=p); g.cubo(o, (s * 2.7 - .8, 31.8, -.35), (1.6, 2.4, .2), 'pano_rosa', rot=r, piv=p)
    return g, an
RUGE = "math.clamp(math.sin(q.life_time*42)*3-1.1,0,1)"   # de tempos em tempos ela para, ergue a cabeca e grita
def _furia(g, an):
    y = 27; t, t2, cl = 'petalas', 'petalas_escuras', 'petalas_claras'; g.osso('corpo', 'f_raiz', (0, y, 0)); an['corpo'] = {"position": [0, f"math.abs({passo(3, 0, 20)})+math.sin(q.life_time*70)*.5", 0], "rotation": [f"{passo(5, 60, 20)}-{RUGE}*5", 0, 0]}
    g.centro('corpo', (0, y + 1, -9), (19, 20, 17), t); g.centro('corpo', (0, y, 5), (16, 16, 16), t); g.centro('corpo', (0, y + .6, 14), (17, 17, 10), t); g.centro('corpo', (0, y - 8, -4), (12, 4, 26), cl); tufo(g, 'corpo', (0, y + 7, -13), 11, 14, 2, (t, t2, cl)); tufo(g, 'corpo', (0, y - 4, -17), 7, 8, 9, (cl, 'petalas_brancas'))
    for k in range(9): o = g.osso(f'espinha{k}', 'corpo', (0, y + 9, -14 + k * 3.8)); g.cubo(o, (-1.6, y + 8, -14 + k * 3.8), (3.2, 7 - k * .35, 3), t2 if k % 2 else cl, rot=(38, 0, (k % 3 - 1) * 14)); an[o] = {"rotation": [f"math.sin(q.life_time*160+{k * 60})*7-{RUGE}*22", 0, 0]}
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = sx * 7.4, -12 if sz < 0 else 13; a = g.osso(f'perna{i}', 'corpo', (x, y, z)); b = g.osso(f'pe{i}', a, (x, 12, z + (1.5 if sz > 0 else 0))); p = g.osso(f'pata{i}', b, (x, 3, z)); f = (0, 180, 200, 20)[i]
        g.cubo(a, (x - 4, 11, z - 4.6), (8, 19, 9.4), t); g.cubo(b, (x - 2.8, 2, z - 2.8), (5.6, 11.4, 5.8), t2); g.cubo(p, (x - 3.8, 0, z - 6.4), (7.6, 4, 10), t2); [g.cubo(p, (x - 3.4 + k * 2.4, 0, z - 9.4 - (k == 1) * 1), (1.6, 2, 4), 'dente') for k in range(3)]; tufo(g, a, (x, y - 3, z), 5, 4, i + 3, (t, cl))
        an[a] = {"rotation": [f"{passo(40, f, 20)}" + (f"-{SOCO}*62" if i < 2 else ''), 0, sx * -2]}; an[b] = {"rotation": [f"math.max(0,{passo(38, f + 90, 20)})" + (f"-{SOCO}*18" if i < 2 else ''), 0, 0]}; an[p] = {"rotation": [f"-math.max(0,{passo(20, f + 90, 20)})", 0, 0]}
    g.osso('pescoco', 'corpo', (0, y + 6, -15), (34, 0, 0)); an['pescoco'] = {"rotation": [f"-{RUGE}*20", 0, 0]}; g.cubo('pescoco', (-6.6, y + 1, -21), (13.2, 17, 12), t); tufo(g, 'pescoco', (0, y + 10, -13), 9, 12, 6, (t, t2, cl)); cy, cz = y + 18, -17
    g.osso('olha', 'pescoco', (0, cy, cz), (-34, 0, 0)); an['olha'] = OLHA; c = g.osso('cabeca', 'olha', (0, cy, cz)); an[c] = {"rotation": [f"-{RUGE}*24", f"math.sin(q.life_time*400)*{RUGE}*2.4", 0]}
    g.cubo(c, (-8, cy - 5, cz - 11), (16, 13, 14), t); g.cubo(c, (-4.4, cy - 3.4, cz - 22), (8.8, 6, 12), t); g.cubo(c, (-3.4, cy + 2.2, cz - 20), (6.8, 2, 10), t2); g.centro(c, (0, cy + 1.6, cz - 22.2), (3.4, 2.4, 1.2), 'carvao'); g.cubo(c, (-4, cy - 3.8, cz - 21.4), (8, .6, 13), 'boca')
    m = g.osso('boca', c, (0, cy - 3, cz - 8)); g.cubo(m, (-3.9, cy - 6.6, cz - 20.6), (7.8, 2.8, 14), t2); g.cubo(m, (-3.4, cy - 4, cz - 20), (6.8, .5, 13), 'boca'); g.cubo(m, (-1.8, cy - 3.8, cz - 19), (3.6, .8, 11), 'pano_rosa'); an[m] = {"rotation": [f"6+math.sin(q.life_time*64)*3+{RUGE}*40+{SOCO}*(1-{RUGE})*38", 0, 0]}
    for s in (-1, 1):
        [g.cubo(c, (s * 3.4 - .7, cy - 6.4 + (k > 0) * 1.4, cz - 21.2 + k * 2.8), (1.4, 3.6 - (k > 0) * 1.4, 1.4), 'dente') for k in range(4)]; [g.cubo(m, (s * 3 - .6, cy - 4.2, cz - 20 + k * 2.8), (1.2, 3 - (k > 0) * 1.2, 1.2), 'dente') for k in range(4)]
        g.centro(c, (s * 5, cy + 3.4, cz - 11.2), (4.4, 2.6, .8), 'olho', rot=(0, 0, s * -20)); g.centro(c, (s * 5, cy + 5.4, cz - 11.3), (6, 1.2, 1.2), t2, rot=(0, 0, s * -22)); g.cubo(c, (s * 7 - 1, cy - 3, cz - 8), (2, 7, 9), cl, rot=(0, s * 24, 0)); [g.cubo(c, (s * 4.4 - .1, cy - 1.6 + k * 1.6, cz - 19), (.2, .3, 7), 'carvao', rot=(0, s * 30, 0)) for k in range(3)]
        o = g.osso(f'orelha{s + 1}', c, (s * 6, cy + 7, cz - 4)); g.cubo(o, (s * 6 - 3, cy + 6, cz - 5), (6, 9, 2.4), t, rot=(-10, 0, s * -14), piv=(s * 6, cy + 7, cz - 4), f={'north': 'pano_rosa'}); g.cubo(o, (s * 7.4 - 1.8, cy + 14, cz - 4.8), (3.6, 7, 2), t2, rot=(-10, 0, s * -14), piv=(s * 6, cy + 7, cz - 4)); an[o] = {"rotation": [f"math.sin(q.life_time*96+{s * 50})*10-{RUGE}*36-{VEL}*18", f"{s}*math.sin(q.life_time*70+{s * 60})*24", f"{-s}*math.sin(q.life_time*120+{s * 30})*9"]}
    g.centro(c, (0, cy + 6, cz - 11.4), (4.6, 4.6, .3), 'flor')
    g.osso('roda', 'corpo', (0, y + 4, 16)); an['roda'] = {"rotation": [0, 0, f"{H}*360"]}
    for i, (a, sobe) in enumerate(leque(10)): cauda(g, an, f'rabo{i}', 'roda', (0, y + 4, 16), (sobe, a, 0), 11, 10.4, 5.7, i, [t2, t, t, t, cl, cl, 'petalas_brancas'] if i % 2 else [t2, t2, t2, t, t, cl, 'petalas_brancas'], .95, 46, 1 if a >= 0 else -1)
    petalas_soltas(g, an, 'corpo', (0, y + 6, 0), 40, 14, tam=4, vel=40, alt=20)
def raposa(pos): g, an = deus('furia', pos, _furia, 40, 30, 10); g.nome = 'deus_furia'; return g, an
ESCALA = 3.6

def enroladas(pos):
    """as caudas enroladas no corpo dele, segurando o golpe"""
    g = Geo('caudas_guarda', pos, 6, 6, 1.2); an = {}; g.osso('raiz'); T = ['petalas_escuras', 'petalas', 'petalas', 'petalas_claras']
    for i in range(4):
        d = 1 if i % 2 else -1; o = g.osso(f'volta{i}', 'raiz', (0, 6 + i * 7, 0)); an[o] = {"rotation": [f"math.sin(q.life_time*160+{i * 80})*4", f"{d}*math.min(q.life_time*900,150)+{d}*q.life_time*22+{i * 90}", f"math.sin(q.life_time*130+{i * 70})*4"], "scale": "math.min(1,0.4+q.life_time*4)"}
        for k in range(15): a = d * k * 24; w = 4.6 * (.45 + math.sin(min(1, (k + 1) / 13) * math.pi * .86)); q = g.osso(f'v{i}_{k}', o, (0, 6 + i * 7, 0), (0, a, 0)); g.cubo(q, (-2.6, 4 + i * 7 + k * .34, -11.5 - w / 2 + (i % 2)), (5.4, w, w * .8), T[min(3, k // 4)]); an[q] = {"position": [0, f"math.sin(q.life_time*210-{k * 38}+{i * 60})*{.5 + k * .09:.2f}", 0], "scale": [f"1+math.sin(q.life_time*150-{k * 30})*0.05", f"1+math.sin(q.life_time*210-{k * 38})*0.07", f"1+math.sin(q.life_time*150-{k * 30})*0.05"]}
    return g, an
def golpe(pos, cor='b', nome='cauda_golpe'):
    """uma cauda que se estica ate o alvo (cresce no eixo z com njsakura:tam)"""
    from cauda2 import perfil
    g = Geo(nome, pos, 40, 40, 0); an = {}; g.osso('raiz'); g.osso('mira', 'raiz', (0, 0, 0)); an['mira'] = {"rotation": ["-q.property('njsakura:inclina')", 0, 0], "scale": [1, 1, "q.property('njsakura:tam')*math.min(1,q.life_time*7)"]}; N = 12
    for k in range(N):
        u, v = k / N, (k + 1) / N; z0, z1 = -16 * u, -16 * v; o = g.osso(f'c{k}', 'mira', (0, 0, 0)); q = (u * 4) % 1; g.cano(o, (0, 0, z0), (0, 0, z1 - .12), 2.5 * perfil(u), 2.5 * perfil(v), f'rabo_{cor}{min(3, int(u * 4))}', 10, v0=q, v1=min(1, q + 4 / N))
        an[o] = {"position": [f"math.sin(q.life_time*420-{k * 34})*{2.6 * math.sin(u * math.pi):.2f}", f"math.cos(q.life_time*360-{k * 30})*{2 * math.sin(u * math.pi):.2f}", 0]}
    return g, an
def nascer(n, segs, desde=0):
    """as caudas brotam uma por uma, passam do tamanho e assentam"""
    B = {}
    for i in range(n): t = .08 * abs(i - (n - 1) / 2); B[f'rabo{i}'] = {"scale": {"0.0": [.01, .01, .01], f"{t + .01:.2f}": [.01, .01, .01], f"{t + .3:.2f}": [1.25, 1.25, 1.4], f"{t + .46:.2f}": [.92, .92, .9], f"{t + .62:.2f}": [1, 1, 1]}}
    for o in ('orelha0', 'orelha2'): B[o] = {"scale": {"0.0": [.01, .01, .01], "0.2": [1.5, 1.7, 1.5], "0.4": [1, 1, 1]}}
    return {"loop": "hold_on_last_frame", "animation_length": 1.2, "bones": B}
