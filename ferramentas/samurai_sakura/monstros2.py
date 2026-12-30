"""A Maldicao viva, a Espada Guardia fina e a Serpente Imperial."""
import math
import criaturas as C
from vestes import fita
from geo import *
from deuses2 import mais, onda, forte
L = 'q.life_time'
def tentaculo(g, an, nome, pai, base, giro, segs, comp, larg, cor, fase, vel=84, ax=11, ay=13, fina=.18, extra=None):
    """tubo peludo que ondula da base a ponta"""
    ant = pai; x, y, z = base
    for k in range(segs):
        o = g.osso(f'{nome}{k}', ant, (x, y, z), giro if k == 0 else (0, 0, 0)); u, v = k / segs, (k + 1) / segs; R = lambda t: larg * .5 * (1 - (1 - fina) * t ** 1.5); i = min(3, int(u * 4)); q = (u * 4) % 1
        g.cano(o, (x, y, z), (x, y, z + comp * 1.06), R(u), R(v), f'rabo_{cor}{i}', 8, v0=q, v1=min(1, q + 4 / segs))
        if k == segs - 1: g.fecha(o, (x, y, z + comp), (0, 0, 1), R(1), f'rabo_{cor}3', 8)
        for j in range(3): r = (R(u) + R(v)) / 2; g.cubo(o, (x - r * .8, y + r * .85, z), (r * 1.6, 0, comp * 1.3), f'mecha_{cor}' if u < .6 else f'mechap_{cor}', rot=(-14, 0, j * 120 + (k % 2) * 60), piv=(x, y, z))
        a = 1 + u * .8; an[o] = {"rotation": [onda(vel, fase - k * 40, r3(ax * a)) + (f"+{extra}*{r3(8 + 10 * u)}" if extra else ''), onda(r3(vel * .73), fase * 1.7 - k * 36, r3(ay * a)), 0]}; z += comp; ant = o
TROCA_M = {'petalas': 'pelo_treva', 'petalas_escuras': 'carne_treva', 'petalas_claras': 'carne_treva', 'dente': 'osso_velho', 'flor': 'flor', 'mecha_b': 'mecha_treva', 'pano_rosa': 'pano_vinho', 'olho': 'luz_ouro', 'casca_flor': 'osso', 'casca_clara': 'osso'}
def petala_giro(g, an, i): o = g.osso(f'gira{i}', 'nuvem', (0, 4 + i * 3, 2)); [g.centro(o, (math.cos(k * 1.571) * (9 + i * 2.4), 4 + i * 3, 2 + math.sin(k * 1.571) * (9 + i * 2.4)), (4, .02, 4), 'petala', rot=(24, k * 70, 16)) for k in range(4)]; an[o] = {'rotation': [0, f'q.life_time*{90 + i * 22}', 0]}
def maldicao_viva(pos):
    P0 = C.maldicao.__globals__['Geo']     # mesmo esqueleto (os golpes dependem dele), pele nova
    C.Geo = lambda n, p, *a: P0(n, p, *a[:3], TROCA_M)
    try: g, an = C.maldicao(pos)
    finally: C.Geo = P0
    g.idx['nuvem']['cubes'] = []; [g.cano('raiz', (0, -4 + i * 4.4, 2 + math.sin(i * .9) * 2), (0, .6 + i * 4.4, 2 + math.sin(i * .9 + .9) * 2), 1.5 + i * 2.1, 3.6 + i * 2.1, 'pelo_treva', 9) for i in range(5)]; [petala_giro(g, an, i) for i in range(6)]
    forte(an, 1.7, fora=('solta', 'gira')); t = 'tronco'
    mais(an, 'raiz', (onda(31, 0, 3), onda(23, 40, 6), onda(27, 90, 3)), (onda(40, 0, 2.6), onda(80, 0, 2), 0)); mais(an, t, (onda(80, 20, 3), onda(33, 0, 9), onda(47, 0, 4))); mais(an, 'cabeca', (onda(80, -50, 5), onda(39, 60, 14), onda(29, 0, 7))); mais(an, 'mandibula', (f"math.max(0,math.sin({L}*61))*12+math.clamp(math.sin({L}*19)*5-3.6,0,1)*28", 0, 0))
    for j in (0, 1):
        for s, n in ((-1, 'd'), (1, 'e')):
            f = j * 80 + (0 if s < 0 else 130); mais(an, f'braco_{n}{j}', (onda(41, f, 17), onda(33, f + 50, 13), f"{s}*{onda(37, f, 9)}")); mais(an, f'ante_{n}{j}', (onda(41, f - 60, 20), 0, onda(52, f, 9))); mais(an, f'mao_{n}{j}', (onda(63, f, 14), onda(47, f, 12), 0))
            for i in range(4): an[f'dedo_{n}{j}{i}'] = {"rotation": [f"{onda(97, f - i * 38, 17)}-6", 0, 0]}
    for i in range(9):    # cabeleira de tentaculos nas costas: cada um com seu tempo
        a = -76 + i * 19; tentaculo(g, an, f'ten{i}_', t, (a * .13, 34 - abs(a) * .1, 8), (22 - abs(a) * .1 + (i % 2) * 26, a, 0), 7, 8.4, 7.4 - (i % 2) * 1.4, 'b', i * 73, 78 + i * 5)
    for i in range(10):   # barra de fiapos onde ela sai do chao
        a = i * 36; o = g.osso(f'saia{i}', 'raiz', (0, 9, 2), (0, a, 0)); g.cubo(o, (-6, -6, -13), (12, 17, 0), 'mecha_b', rot=(24, 0, 0), piv=(0, 11, -13)); an[o] = {"rotation": [onda(70, i * 50, 7), 0, onda(55, i * 40, 5)]}
    for s in (-1, 1): [g.cubo('cabeca', (s * 5 - 3.4 + k * .4, 50 - k * 1.2, -20.9 - k * .1), (6.8 - k * .8, .9, .2), 'luz_fogo' if k else 'luz_ouro', rot=(0, 0, s * -16)) for k in range(2)]
    return g, an
def guardia(pos):
    """uma katana fina de verdade: lamina curva, tsuba de flor, fitas compridas e tres petalas girando"""
    g = Geo('espada_guardia', pos, 5, 5, 1); an = {}; g.osso('raiz', None, (0, 16, 0)); g.osso('mira', 'raiz', (0, 16, 0)); g.osso('giro', 'mira', (0, 16, 0)); g.osso('item', 'giro', (0, 16, 0), (90, 0, 0)); I = 'item'
    for k in range(7): g.cano(I, (0, 2.4 + k * 1.2, 0), (0, 3.6 + k * 1.2, 0), .72 if k % 2 else .62, .62 if k % 2 else .72, 'punho', 8, ex=.8); 
    g.cano(I, (0, 1.4, 0), (0, 2.5, 0), .5, .8, 'ouro', 8); g.fecha(I, (0, 1.5, 0), (0, -1, 0), .55, 'ouro', 8); g.cano(I, (0, 10.8, 0), (0, 11.6, 0), .8, .86, 'ouro', 8)
    for i in range(5): g.cubo(I, (-1.5, 11.5, -4.1), (3, .34, 4), 'ouro', f={'up': 'petala_ouro', 'down': 'petala_ouro'}, rot=(-10, i * 72, 0), piv=(0, 11.7, 0))
    g.centro(I, (0, 11.8, 0), (1.9, .7, 1.9), 'ouro', rot=(0, 45, 0)); y, z, ang, ant = 12, 0., 0., I
    # a lamina e uma malha so: costas lisas, corpo e fio aceso, com a curva da katana e a ponta em bico
    n = 14; H = 31; curva = lambda t: t * t * 3.6; larg = lambda t: 2.5 * (1 - t * .3); P_ = lambda x, t, k: (x, 12 + H * t, curva(t) + larg(t) * (.5 - k)); quads = []; uvs = []
    def faixa(xa, ka, xb, kb, t, u0, u1):
        px, py = g.pos[t]
        for i in range(n):
            a, b = i / n, (i + 1) / n; q = [P_(xa, a, ka), P_(xb, a, kb), P_(xb, b, kb), P_(xa, b, ka)]; v = [(px + .5 + u0 * 31, py + .5 + a * 31), (px + .5 + u1 * 31, py + .5 + a * 31), (px + .5 + u1 * 31, py + .5 + b * 31), (px + .5 + u0 * 31, py + .5 + b * 31)]
            if (xa + xb) < 0: q.reverse(); v.reverse()
            quads.append(q); uvs.append(v)
    for s in (-1, 1): faixa(s * .2, 0, s * .26, .3, 'aco', 0, .4); faixa(s * .26, .3, s * .16, .72, 'aco_azul', 0, 1); faixa(s * .16, .72, s * .02, 1, 'fio_guardia', .2, .5)
    faixa(.2, 0, -.2, 0, 'aco', 0, .3); tz = P_(0, 1, 0); bico = (0, 12 + H + 3.4, curva(1) + 1.5); px, py = g.pos['fio_guardia']
    for s in (-1, 1): q = [P_(s * .2, 1, 0), P_(s * .02, 1, 1), bico, bico]; q = q if s > 0 else [q[1], q[0], bico, bico]; quads.append(q); uvs.append([(px + 2, py + 2), (px + 28, py + 2), (px + 16, py + 28), (px + 16, py + 28)])
    g.malha(g.osso('lamina', I, (0, 12, 0)), quads, uvs=uvs)
    for s in (-1, 1): fita(g, an, f'fita{s + 1}', I, (s * .3, 2.2, 0), .8, 6, 2.6, ['pano_rosa', 'pano_rosa', 'pano_rosa_petala' if 'pano_rosa_petala' in g.pos else 'pano_rosa', 'penugem', 'penugem', 'penugem'], 16, 170, s * 60, 8, 34, 12, 9, .06)
    for i in range(3): o = g.osso(f'pt{i}', I, (0, 24, 0), (0, i * 120, 0)); g.centro(o, (0, 18 + i * 6, -3.6), (1.7, .02, 1.7), 'petala', rot=(30, 0, 20)); an[o] = {"rotation": [0, f"{L}*{190 + i * 40}", 0], "position": [0, onda(120, i * 90, 3), 0]}
    # solta ela respira e balanca; atacando gira em broca; defendendo vira de lado e roda como escudo
    M = "q.property('njsakura:modo')"; an['giro'] = {"rotation": [f"({M}==0)*({onda(95, 0, 7)})+({M}==3)*{L}*1400", f"({M}==0)*({onda(61, 0, 12)})", f"({M}==1)*{L}*900+({M}==2)*{L}*1500+({M}==0)*({onda(73, 30, 10)})"], "position": [0, f"({M}==0)*({onda(110, 0, 1.6)})", 0]}
    return g, an
NS = 26; PASSO = 11.5; NOS = 10   # nos da corda: cada um dobra dois gomos
def _raio(k): return (6.4, 6.0, 6.6, 7.6, 8.4, 9.0, 9.4, 9.6)[k] if k < 8 else 9.6 * (1 - ((k - 7) / (NS - 7)) ** 1.7) + .7
def serpente(pos):
    """a Serpente Imperial: cabeca de dragao, pescoco em pe, vinte e seis pedacos que ondulam no chao e cauda de petalas"""
    g = Geo('serpente', pos, 44, 22, 5); an = {}; g.osso('raiz'); g.osso('corpo', 'raiz', (0, 10, 0)); an['corpo'] = {"position": [0, f"{onda(60, 0, .8)}-v.cbate*0.5", 0], "rotation": ["v.cbate*0.5", 0, "v.cvira*-0.12"]}
    V = "(0.45+math.min(q.modified_move_speed*1.6,1)*0.55)"; T = f"({L}*70+q.modified_distance_moved*16)"
    g.cano('corpo', (0, 10, -7), (0, 10, 7), 9.0, 9.4, 'escama_serpente', 12, ey=.94, barriga='ventre_perola'); g.fecha('corpo', (0, 10, 7), (0, 0, 1), 9.2, 'escama_serpente', 12); g.fecha('corpo', (0, 10, -7), (0, 0, -1), 8.8, 'escama_serpente', 12)     # junta que tapa a dobra do pescoco
    # tronco: do meio para tras rasteja; o pescoco sobe para a frente
    ant = 'corpo'; z = 0.
    for k in range(7, NS):
        i = k - 7; r0, r1 = _raio(k), _raio(k + 1); o = g.osso(f's{k}', ant, (0, 10, z)); g.cano(o, (0, 10 - (9.6 - r0) * .9, z), (0, 10 - (9.6 - r1) * .9, z + PASSO * 1.1), r0, r1, 'escama_serpente', 12, ey=.92, barriga='ventre_perola')
        for q_ in range(2): zz = z + 1 + q_ * 5.4; h = max(1.4, r0 * .62); g.cubo(o, (-.5, 10 - (9.6 - r0) * .9 + r0 * .84, zz), (1, h, 4.6), 'escama_dorso', rot=(-26, 0, 0), piv=(0, 10, zz)); 
        g.cubo(o, (-r0 * .36, 10 - (9.6 - r0) * .9 + r0 * .9, z), (r0 * .72, .5, PASSO), 'escama_dorso')
        if i % 3 == 1: [g.cubo(o, (s * r0 * .9 - (0 if s > 0 else 3.6), 10, z + 2), (3.6, .02, 6), 'petala', rot=(0, s * -20, s * 24), piv=(s * r0 * .9, 10, z + 2)) for s in (-1, 1)]
        u = i / (NS - 8); no = i // 2 + 1; par = 2 if i < NS - 8 else 1; an[o] = {"rotation": [f"v.ci{no}/{par}+math.sin({T}-{i * 41})*{r3(1 + u * 1.4)}", f"v.cg{no}/{par}+math.sin({T}-{i * 41})*{r3(9 + 7 * u)}*{V}+math.sin({L}*17-{i * 9})*{r3(3 + u * 3)}", f"-v.cg{no}*{r3(.3 * (1 - u))}"]}; z += PASSO; ant = o
    for i in range(7): a = i * 360 / 7; q_ = g.osso(f'leque{i}', ant, (0, 1.6, z), (0, 0, a)); g.cubo(q_, (-3, 1.6, z), (6, .02, 13), 'pluma', rot=(-34, 0, 0), piv=(0, 1.6, z)); an[q_] = {"rotation": [onda(90, i * 51, 8), 0, 0]}
    # pescoco: sete pedacos que sobem em S; o rotulo n0..n6
    ant = 'corpo'; y, z = 10., 0.; SUBIDA = (38, 24, 12, 0, -14, -26, -26)
    for k in range(7):
        r0, r1 = _raio(7 - k), _raio(max(0, 6 - k)); o = g.osso(f'n{k}', ant, (0, 10, z), (-SUBIDA[k], 0, 0)); g.cano(o, (0, 10, z + .8), (0, 10, z - PASSO * 1.02), r0, r1, 'escama_serpente', 12, ey=.94, barriga='ventre_perola'); g.cubo(o, (-r0 * .36, 10 + r0 * .84, z - PASSO), (r0 * .72, .6, PASSO), 'escama_dorso')
        for q_ in range(2): zz = z - 9 + q_ * 5.4; m = g.osso(f'crina{k}{q_}', o, (0, 10 + r0 * .8, zz)); g.cubo(m, (-3.2, 10 + r0 * .7, zz), (6.4, 0, 10), 'mecha_a', rot=(-40, 0, 0), piv=(0, 10 + r0 * .7, zz)); g.cubo(m, (0, 10 + r0 * .5, zz), (0, 8, 9), 'crina_serpente', rot=(-30, 0, 0), piv=(0, 10 + r0 * .7, zz)); an[m] = {"rotation": [f"{onda(140, -k * 50 - q_ * 25, 9)}", onda(100, -k * 40, 7), 0]}
        if k in (2, 3, 4): [g.cubo(o, (s * r0 * .8 - (0 if s > 0 else 9), 9, z - 10), (9, .02, 11), 'pluma_meia', rot=(0, 0, s * 18), piv=(s * r0 * .8, 10, z)) for s in (-1, 1)]     # capuz
        an[o] = {"rotation": [f"{onda(52, -k * 36, r3(2.6 + k * .5))}+v.cbate*{r3((-1.1, -.8, -.4, .3, .8, 1.1, 1.1)[k])}", f"{onda(38, -k * 34, r3(3.4 + k * .8))}+q.target_y_rotation*{r3(.09)}+v.cvira*{r3(.16 if k < 5 else -.1)}+math.sin({T}+{k * 41})*{r3(4 - k * .5)}*{V}", f"{onda(44, -k * 30, 2)}-v.cvira*0.08"]}; z -= PASSO; ant = o
    c = g.osso('cabeca', ant, (0, 10, z + 1), (-8, 0, 0)); Z = z
    g.cubo(c, (-6.4, 8, Z - 11), (12.8, 9, 13), 'escama_serpente'); g.cubo(c, (-5, 9, Z - 21), (10, 5.4, 11), 'escama_serpente'); g.cubo(c, (-5.6, 14, Z - 14), (11.2, 3.6, 6), 'escama_dorso', rot=(12, 0, 0), piv=(0, 14, Z - 14)); g.cubo(c, (-4, 13.4, Z - 20), (8, 1.4, 12), 'escama_dorso'); g.cubo(c, (-3.6, 10.6, Z - 22), (7.2, 3.6, 1.4), 'escama_dorso'); g.cubo(c, (-4.6, 8.4, Z - 20), (9.2, .8, 20), 'boca')
    m = g.osso('boca', c, (0, 8.6, Z - 1), (9, 0, 0)); g.cubo(m, (-5.2, 4.4, Z - 19.6), (10.4, 3.2, 20), 'ventre_perola'); g.cubo(m, (-4.6, 7.4, Z - 19), (9.2, .6, 19), 'boca'); an[m] = {"rotation": [f"math.max(0,{onda(47, 0, 5)})+math.clamp(math.sin({L}*22)*5-3.8,0,1)*30", 0, 0]}
    li = g.osso('lingua', m, (0, 8.2, Z - 14)); g.cubo(li, (-.7, 8, Z - 27), (1.4, .5, 14), 'vermelho'); [g.cubo(li, (s * .8 - .4, 8, Z - 31), (.8, .4, 5), 'vermelho', rot=(0, s * 16, 0)) for s in (-1, 1)]; an[li] = {"rotation": [onda(420, 0, 9), onda(230, 0, 7), 0], "position": [0, 0, f"-math.max(0,math.sin({L}*130))*5+4"]}
    for s in (-1, 1):
        g.centro(c, (s * 6.3, 13.4, Z - 8), (.8, 3, 4), 'luz_ouro'); g.centro(c, (s * 6.7, 13.4, Z - 8.2), (.4, 3, 1), 'olho_serpente'); g.cubo(c, (s * 6 - 1, 15, Z - 11), (2, 1.2, 7), 'escama_dorso', rot=(0, 0, s * -14)); g.cano(c, (s * 3.6, 8.8, Z - 18), (s * 3.8, 3.6, Z - 18.8), 1, .15, 'dente', 6); [g.cano(c, (s * 4.4, 8.8, Z - 13 + i * 3), (s * 4.5, 6.6, Z - 13.2 + i * 3), .6, .1, 'dente', 5) for i in range(3)]; g.cano(m, (s * 3.8, 7, Z - 17), (s * 3.9, 10.6, Z - 17.6), .7, .1, 'dente', 6)
        # chifres, bigodes e barbatanas
        g.cano(c, (s * 3.8, 16, Z - 2), (s * 6, 21, Z + 6), 1.5, 1.1, 'ouro', 7); g.cano(c, (s * 6, 21, Z + 6), (s * 6.6, 23, Z + 15), 1.1, .2, 'ouro', 7); g.cano(c, (s * 5.6, 20, Z + 4), (s * 9, 23.6, Z + 7), .8, .15, 'ouro', 6)
        for i in range(3): f = g.osso(f'barba{s + 1}{i}', c, (s * 6, 12 - i * 2, Z)); g.cubo(f, (s * 6 - (0 if s > 0 else 11 - i * 2), 10 - i * 2, Z), (11 - i * 2, 0.02, 7), 'pluma_meia', rot=(0, s * -34, s * (22 - i * 22)), piv=(s * 6, 12 - i * 2, Z)); an[f] = {"rotation": [0, f"{s}*{onda(120, i * 40, 10)}", f"{s}*{onda(90, i * 60, 8)}"]}
        ant2 = c; x2, z2 = s * 4.6, Z - 20
        for i in range(6): b = g.osso(f'bigode{s + 1}{i}', ant2, (x2, 11, z2), (0, s * (-58 if i == 0 else -16), 0)); g.cano(b, (x2, 11, z2), (x2, 11, z2 - 5.2), .55 - i * .08, .47 - i * .08, 'petalas_claras', 5); an[b] = {"rotation": [onda(110, -i * 46, 11), onda(90, -i * 46 + s * 50, 14), 0]}; z2 -= 5; ant2 = b
    g.centro(c, (0, 17.6, Z - 9), (3.4, 1.6, 3.4), 'gema_luz', rot=(0, 45, 0)); tuf = [g.cubo(c, (-5 + i * 2.2, 15, Z - 2 + (i % 2)), (3, .02, 13), 'mecha_a', rot=(-16 - (i % 2) * 14, (i - 2) * 9, 0), piv=(0, 16, Z)) for i in range(5)]
    an[c] = {"rotation": [f"q.target_x_rotation*0.5+{onda(52, 40, 5)}", f"q.target_y_rotation*0.4+{onda(38, 60, 7)}", onda(44, 0, 5)]}
    for i in range(8): o = g.osso(f'voa{i}', 'raiz', (0, 20, 0), (0, i * 45, 0)); g.centro(o, (0, 14 + (i % 4) * 14, -34 - (i % 3) * 12), (4, .02, 4), 'petala', rot=(30, 20, 0)); an[o] = {"rotation": [0, f"{L}*{34 + i * 5}", 0], "position": [0, onda(70, i * 60, 8), 0]}
    return g, an
def golpes_serpente():
    A = lambda dur, ossos, fim=False: {"loop": "hold_on_last_frame" if fim else False, "animation_length": dur, "bones": ossos}; R = lambda *ps: {"rotation": {f"{t:.2f}": v for t, v in ps}}; Z = [0, 0, 0]; esp = {}
    for k in range(7): esp[f'n{k}'] = R((0, Z), (.35, [(-14, -12, -8, 4, 10, 12, 10)[k], 0, 0]), (.55, [(26, 18, 10, -2, -8, -12, -12)[k], 0, 0]), (.75, [(24, 16, 9, -2, -8, -12, -10)[k], 0, 0]), (1.2, Z))
    rug = {f'n{k}': R((0, Z), (.4, [(-10, -8, -4, 2, 6, 6, 4)[k], 0, 0]), (.7, [-6, 6, 0]), (.95, [-6, -6, 0]), (1.2, [-6, 6, 0]), (1.45, [-6, -6, 0]), (1.9, Z)) for k in range(7)}
    enr = {f's{k}': R((0, Z), (.7, [0, 34, 0]), (2.6, [0, 36, 0]), (3.2, Z)) for k in range(7, NS)}
    cau = {f's{k}': R((0, Z), (.35, [0, -(4 + (k - 7) * .7), 0]), (.65, [0, 9 + (k - 7) * 1.1, 0]), (1.2, Z)) for k in range(7, NS)}
    return {'bote': A(1.2, {**esp, 'boca': R((0, Z), (.3, [40, 0, 0]), (.52, [44, 0, 0]), (.6, [-8, 0, 0]), (1.2, Z)), 'cabeca': R((0, Z), (.35, [-18, 0, 0]), (.55, [8, 0, 0]), (1.2, Z))}), 'rugir': A(1.9, {**rug, 'boca': R((0, Z), (.4, [42, 0, 0]), (1.5, [38, 0, 0]), (1.9, Z))}), 'enrolar': A(3.2, {**enr, 'boca': R((0, Z), (.7, [20, 0, 0]), (3.2, Z))}), 'cauda': A(1.2, cau),
            'surgir': A(1.6, {'raiz': {"position": {"0.0": [0, -110, 0], "0.70": [0, 14, 0], "1.00": [0, -3, 0], "1.30": [0, 0, 0]}, "rotation": {"0.0": [-46, 0, 0], "0.70": [-10, 0, 0], "1.10": [0, 0, 0]}}, 'boca': R((0, [30, 0, 0]), (.8, [44, 0, 0]), (1.6, Z))}), 'sumir': A(1.2, {'raiz': {"position": {"0.0": [0, 0, 0], "0.30": [0, 10, 0], "1.20": [0, -120, 0]}}}, True)}
