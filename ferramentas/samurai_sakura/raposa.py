"""A raposa de nove e dez caudas: corpo, pescoco, focinho e patas continuos (sem caixote), juba de fiapos e chamas no dorso."""
import math
from geo import *
import cauda2
from cauda2 import leque
from criaturas import passo, SOCO, OLHA, AND
L = 'q.life_time'
RUGE = "math.clamp(math.sin(q.life_time*42)*3-1.1,0,1)"
def loft(g, o, R, n=12, barriga=None, tampa=(1, 1)):
    """aneis (y, z, rx, ry, ladrilho[, x]) seguidos no plano do meio do corpo; cada anel fica de frente para o caminho"""
    Q, U = g.canos.setdefault(o, ([], [])); C = [((r[5] if len(r) > 5 else 0), r[0], r[1]) for r in R]; P = []
    for i, r in enumerate(R):
        a, b = C[max(0, i - 1)], C[min(len(R) - 1, i + 1)]; dy, dz = b[1] - a[1], b[2] - a[2]; m = math.hypot(dy, dz) or 1; uy, uz = -dz / m, dy / m
        P.append([(C[i][0] + math.cos((k + .5) * math.tau / n) * r[2], C[i][1] + uy * math.sin((k + .5) * math.tau / n) * r[3], C[i][2] + uz * math.sin((k + .5) * math.tau / n) * r[3]) for k in range(n)])
    f = lambda i: abs(((i * 4 / n) % 2) - 1)
    def poe(q, uv, meio):
        c = [sum(p[i] for p in q) / 4 for i in range(3)]; e, h = [q[2][i] - q[0][i] for i in range(3)], [q[3][i] - q[1][i] for i in range(3)]; nn = cruz(e, h)
        if sum(nn[i] * (c[i] - meio[i]) for i in range(3)) < 0: q, uv = q[::-1], uv[::-1]
        Q.append(q); U.append(uv)
    for i in range(len(R) - 1):
        meio = [(C[i][k] + C[i + 1][k]) / 2 for k in range(3)]
        for k in range(n):
            q = [P[i][k], P[i][(k + 1) % n], P[i + 1][(k + 1) % n], P[i + 1][k]]; y = sum(p[1] for p in q) / 4; t = barriga if barriga and y < meio[1] - .5 * min(R[i][3], R[i + 1][3]) else R[i][4]; X, Y = g.pos[g.troca.get(t, t)]
            v0, v1 = (Y + .5, Y + 31.5) if i % 2 else (Y + 31.5, Y + .5); poe(q, [(X + .5 + f(k) * 31, v0), (X + .5 + f(k + 1) * 31, v0), (X + .5 + f(k + 1) * 31, v1), (X + .5 + f(k) * 31, v1)], meio)
    for lado, i, viz in ((0, 0, 1), (1, -1, -2)):
        if not tampa[lado]: continue
        X, Y = g.pos[g.troca.get(R[i][4], R[i][4])]
        for k in range(0, n, 1): poe([C[i], P[i][k], P[i][(k + 1) % n], P[i][(k + 1) % n]], [(X + 16, Y + 16), (X + 6, Y + 6), (X + 26, Y + 6), (X + 26, Y + 6)], C[viz])
def fiapos(g, o, c, r, comp, n, t, abre=-16, larg=None, de=0, ate=360, ry=None):
    """coroa de fiapos de pelo em volta de c, apontando para tras"""
    for j in range(n):
        a = de + (ate - de) * j / (n if ate - de == 360 else max(1, n - 1)); w = larg or r * 1.3; rr = r if ry is None else math.hypot(r * math.sin(math.radians(a)), ry * math.cos(math.radians(a)))
        g.cubo(o, (c[0] - w / 2, c[1] + rr * .93, c[2]), (w, 0, comp), t, rot=(abre, 0, a), piv=c)
def corpo(g, an, cor, n, segs, comp, larg, olho, chama, luz, vel):
    """cor: familia do pelo (rabo_<cor>0 escuro a 3 claro)"""
    t0, t1, t2, t3 = [f'rabo_{cor}{i}' for i in range(4)]; m, mp = f'mecha_{cor}', f'mechap_{cor}'; meia, corpo_, peito = (t0, t1, t2) if cor == 'c' else (t3, t0, t1); y = 27
    g.osso('corpo', 'f_raiz', (0, y, -4)); an['corpo'] = {"position": [0, f"math.abs({passo(3.4, 0, 20)})+math.sin({L}*70)*.6", 0], "rotation": [f"{passo(6, 60, 20)}-{RUGE}*6", 0, f"math.sin({L}*35)*1.4"]}
    loft(g, 'corpo', [(y + 4, -21, 4.6, 5.4, corpo_), (y + 1.6, -17.5, 7.6, 9, corpo_), (y + .4, -12, 9.2, 11.2, corpo_), (y + 1, -5, 8.4, 9.6, corpo_), (y + 2, 2, 7, 7.8, corpo_), (y + 2.4, 7, 6.8, 7.4, corpo_)], 14, peito)
    g.osso('anca', 'corpo', (0, y + 2, 3)); an['anca'] = {"rotation": [f"math.sin({L}*70+60)*2+{passo(8, 200, 20)}", f"math.sin({L}*35+40)*4", 0]}
    loft(g, 'anca', [(y + 2, 0, 6.9, 7.7, corpo_), (y + 2.4, 5, 7, 7.6, corpo_), (y + 2.2, 11, 7.8, 8.6, corpo_), (y + 2.4, 17, 6.6, 7.4, corpo_), (y + 3, 21.5, 3, 3.6, corpo_)], 14, peito)
    for z, r, ry, q in ((-15, 8.6, 10, 11), (-9, 9, 10.6, 9)): fiapos(g, 'corpo', (0, y + .8, z), r, 8, q, m, -13, 6, -150, 150, ry)
    fiapos(g, 'anca', (0, y + 2.4, 9), 7.6, 8, 8, m, -12, 6, -120, 120, 8.2)
    for i in range(9):      # chama viva que corre pelo dorso
        z = -17 + i * 4.2; pai = 'corpo' if z < 2 else 'anca'; o = g.osso(f'dorso{i}', pai, (0, y + 9.4 - abs(i - 2) * .35, z)); h = 9.5 - abs(i - 3) * .8; yy = y + 9 - abs(i - 2) * .35
        for s in (-1, 0, 1): g.cubo(o, (s * 1.4 - 3.4, yy - .8, z), (6.8, 0, h * (1.25 if s == 0 else 1)), m if s else mp, rot=(-46 + abs(s) * 14, 0, s * 34), piv=(0, yy - .8, z))
        g.cubo(o, (-3, yy, z + 2), (6, h * 1.1, 0), chama, rot=(-34, 0, 180), piv=(0, yy + h * .5, z + 3))
        an[o] = {"rotation": [f"math.sin({L}*230+{i * 60})*9-{RUGE}*20", 0, f"math.sin({L}*170+{i * 48})*8"], "scale": [1, 1, f"1+math.sin({L}*310+{i * 80})*.2+{RUGE}*.35"]}
    for i, (s, tras) in enumerate(((-1, 0), (1, 0), (-1, 1), (1, 1))):
        f = (0, 180, 200, 20)[i]; x = s * 6; a, b, p = f'perna{i}', f'pe{i}', f'pata{i}'
        if tras:
            g.osso(a, 'anca', (x, y + 3, 13)); g.osso(b, a, (x, 15, 10.5)); q = g.osso(f'jarrete{i}', b, (x, 8.4, 18)); g.osso(p, q, (x, 3, 16.4)); zp = 15.6
            loft(g, a, [(y + 6, 13.5, 3, 5.6, corpo_, x * .92), (y + 1, 13.2, 4.2, 7, corpo_, x), (y - 6, 11.6, 3.9, 5.4, corpo_, x), (14.4, 10.4, 2.7, 3.2, corpo_, x)], 10); loft(g, b, [(16.4, 10, 2.8, 3.1, corpo_, x), (12.4, 13.6, 2.3, 2.6, meia, x), (8, 18, 1.8, 2, meia, x)], 10); loft(g, q, [(9, 18.2, 1.8, 2, meia, x), (5.6, 17.2, 1.7, 1.8, meia, x), (2.4, 16.4, 2, 2, meia, x)], 10); fiapos(g, a, (x, y - 3, 13), 4, 6.5, 5, m, -10, 5, -90, 90)
            an[q] = {"rotation": [f"-math.max(0,{passo(26, f + 90, 20)})", 0, 0]}
        else:
            g.osso(a, 'corpo', (x, y + 1, -12)); g.osso(b, a, (x, 14.6, -11.4)); g.osso(p, b, (x, 3, -12)); zp = -13
            loft(g, a, [(y + 5, -12, 2.8, 4.6, corpo_, x * .94), (y, -12, 4, 5.4, corpo_, x), (y - 7, -11.6, 3.2, 3.8, corpo_, x), (13.4, -11.4, 2.5, 2.7, corpo_, x)], 10); loft(g, b, [(15.6, -11.4, 2.6, 2.8, corpo_, x), (11, -11.8, 2.1, 2.3, meia, x), (6, -12, 1.8, 1.9, meia, x), (2.4, -12, 2, 2.1, meia, x)], 10); g.cubo(b, (x - 2, 10, -9.4), (4, 0, 6), m, rot=(24, 0, 0), piv=(x, 13, -10))
        loft(g, p, [(2.2, zp + 3, 1.6, 1.6, meia, x), (2, zp, 2.7, 2, meia, x), (1.7, zp - 3.4, 3, 1.7, meia, x), (1.3, zp - 5.6, 2, 1.1, meia, x)], 10)
        for k in (-1, 0, 1): g.cano(p, (x + k * 1.6, 1.2, zp - 5), (x + k * 1.8, .3, zp - 8 - (k == 0) * .6), .62, .08, 'dente', 5)
        an[a] = {"rotation": [f"{passo(42, f, 20)}" + ('' if tras else f"-{SOCO}*64"), 0, s * -2]}; an[b] = {"rotation": [f"math.max(0,{passo(36, f + 90, 20)})" + ('' if tras else f"-{SOCO}*16"), 0, 0]}; an[p] = {"rotation": [f"-math.max(0,{passo(22, f + 90, 20)})", 0, 0]}
    # pescoco e juba
    cy, cz = y + 19, -23; g.osso('pescoco', 'corpo', (0, y + 5, -14)); an['pescoco'] = {"rotation": [f"-{RUGE}*20+math.sin({L}*66+40)*3", f"math.sin({L}*33)*4", 0]}
    loft(g, 'pescoco', [(y + 2.4, -12.5, 7.4, 8.4, corpo_), (y + 8, -17, 6.8, 7.4, corpo_), (y + 13.4, -20.4, 5.6, 6, corpo_), (cy + .4, -22.4, 4.6, 4.8, corpo_)], 12, peito)
    for k, (yy, z, r, q, comp_) in enumerate(((y + 3, -15, 8, 13, 11), (y + 7.6, -17.6, 7.6, 12, 11), (y + 12, -20, 6.6, 11, 10))):
        o = g.osso(f'juba{k}', 'pescoco', (0, yy, z)); fiapos(g, o, (0, yy, z), r, comp_, q, m if k % 2 else mp, -20, 6.4); an[o] = {"rotation": [f"math.sin({L}*120+{k * 60})*3-{RUGE}*7", f"math.sin({L}*90+{k * 50})*3", 0], "scale": f"1+math.sin({L}*140-{k * 70})*.03+{RUGE}*.12"}
    for k in range(4): o = g.osso(f'peitilho{k}', 'pescoco', (0, y + 9 - k * 3, -23 + k * 1.6)); g.cubo(o, (-4.4 + k * .3, y + 9 - k * 3 - 9, -23.4 + k * 1.6), (8.8 - k * .6, 9, 0), mp if k % 2 else m, rot=(-8 + k * 5, 0, 0), piv=(0, y + 9 - k * 3, -23 + k * 1.6)); an[o] = {"rotation": [f"math.sin({L}*110-{k * 40})*5-{AND}*12", 0, f"math.sin({L}*80+{k * 70})*4"]}
    # cabeca
    g.osso('olha', 'pescoco', (0, cy, cz + 2)); an['olha'] = OLHA; c = g.osso('cabeca', 'olha', (0, cy, cz + 2)); an[c] = {"rotation": [f"-{RUGE}*26", f"math.sin({L}*400)*{RUGE}*2.4", f"math.sin({L}*31)*3"]}
    loft(g, c, [(cy, cz + 5.5, 3, 3.6, corpo_), (cy + .8, cz + 2.6, 6, 5.7, corpo_), (cy + 1, cz - 1.6, 6.9, 6.1, corpo_), (cy + .5, cz - 5.4, 5.7, 5, corpo_), (cy - .6, cz - 8.6, 3.6, 3.3, corpo_), (cy - 1.3, cz - 13, 2.5, 2.2, corpo_), (cy - 1.6, cz - 17, 1.9, 1.6, corpo_), (cy - 1.6, cz - 18.8, 1.1, 1, corpo_)], 12, peito)
    g.centro(c, (0, cy - .7, cz - 18.8), (2, 1.5, 1.4), 'carvao'); g.cubo(c, (-2, cy - 3.3, cz - 17), (4, .2, 11), 'boca')
    b = g.osso('boca', c, (0, cy - 3, cz - 5)); loft(g, b, [(cy - 3.6, cz - 4, 3.2, 1.6, peito), (cy - 4, cz - 9, 2.5, 1.2, peito), (cy - 4, cz - 14, 1.8, 1, peito), (cy - 3.8, cz - 17.2, .9, .6, peito)], 10); g.cubo(b, (-1.7, cy - 3, cz - 15.6), (3.4, .2, 11), 'boca'); g.cubo(b, (-1.1, cy - 2.9, cz - 14.6), (2.2, .5, 9), 'vermelho'); an[b] = {"rotation": [f"3+math.sin({L}*64)*2+{RUGE}*42+{SOCO}*(1-{RUGE})*38", 0, 0]}; g.cubo(b, (-2, cy - 9.6, cz - 9), (4, 6, 0), mp, rot=(-24, 0, 0), piv=(0, cy - 4.4, cz - 9))
    o = g.osso('brasa_boca', c, (0, cy - 3, cz - 11)); g.centro(o, (0, cy - 3, cz - 11), (3, 3, 5), luz); an[o] = {"scale": f"0.01+{RUGE}*1.2+math.max(0,{SOCO})*.8"}
    for s in (-1, 1):
        for k, (z, h) in enumerate(((-16.4, 2.6), (-13.6, 1.3), (-11.4, 1.5), (-9.2, 1.2))): w = 1.5 + k * .35; g.cano(c, (s * w, cy - 2.6, cz + z), (s * w * .96, cy - 2.7 - h, cz + z - .2), .52 if k == 0 else .4, .05, 'dente', 5); g.cano(b, (s * (w - .2), cy - 3.4, cz + z + .9), (s * (w - .2), cy - 2.8 + h * .55, cz + z + .8), .42 if k == 0 else .34, .05, 'dente', 5)
        r = (0, s * -38, s * 24); P = (s * 4.3, cy + 1.9, cz - 6.2); g.centro(c, P, (5, 2.4, .5), 'carvao', rot=r); g.centro(c, (P[0] + s * .25, P[1], P[2] - .4), (3.7, 1.3, .4), olho, rot=r); g.centro(c, (P[0] + s * .2, P[1], P[2] - .65), (.6, 1.5, .3), 'carvao', rot=r); g.centro(c, (s * 3.4, cy + 4, cz - 6.8), (1.2, 3.4, .3), luz, rot=(-20, s * -26, s * 34))
        for k in range(4): q = g.osso(f'bochecha{s + 1}{k}', c, (s * 5.6, cy - 1.5, cz - 2)); g.cubo(q, (s * 5.6 - 2.4, cy - 1.5, cz - 2.4), (4.8, 0, 8 - k * .8), m if k % 2 else mp, rot=(s * 0 - 4, s * 34, s * (-112 + k * 24)), piv=(s * 5.6, cy - 1.5, cz - 2)); an[q] = {"rotation": [f"math.sin({L}*130+{k * 60})*5", f"math.sin({L}*100+{k * 40})*5-{AND}*{s * 10}", 0]}
        for k in range(3): g.haste(c, (s * 1.9, cy - 1.6 + k * .5, cz - 14.6 + k), (s * 7.4, cy - 2.6 + k * 1.7, cz - 11 + k * 1.4), .14, 'carvao')
        e = g.osso(f'orelha{s + 1}', c, (s * 4.2, cy + 5, cz)); T = f"math.clamp(math.sin({L}*{83 + 14 * s}+{s * 50})*5-3.6,0,1)"
        loft(g, e, [(cy + 4, cz + .2, 3.4, 1.9, corpo_, s * 4.1), (cy + 8, cz + .4, 2.9, 1.5, corpo_, s * 5), (cy + 13, cz + 1.2, 1.7, .9, corpo_, s * 6.3), (cy + 17.5, cz + 2.4, .2, .2, meia, s * 7.4)], 8)
        g.malha(e, [[(s * 4.1 - 2.3, cy + 5.4, cz - 1.75), (s * 4.1 + 2.3, cy + 5.4, cz - 1.75), (s * 6.1 + .6, cy + 13, cz + .15), (s * 6.1 - .6, cy + 13, cz + .15)][::-1]], 'pelo_escuro' if cor == 'c' else 'pano_azul'); g.cubo(e, (s * 4.3 - 2, cy + 4.6, cz - 1.95), (4, 5, 0), mp, rot=(0, 0, 180 - s * 12), piv=(s * 4.3, cy + 7, cz - 1.95))
        an[e] = {"rotation": [f"math.sin({L}*96+{s * 50})*8+{T}*math.sin({L}*1300)*14-{RUGE}*34-{AND}*16", f"{s}*(math.sin({L}*70+{s * 60})*20+{T}*22)", f"{-s}*(math.sin({L}*120+{s * 30})*8+{RUGE}*12)"]}
    g.osso('roda', 'anca', (0, y + 4.4, 18.6)); an['roda'] = {"rotation": [0, 0, "v.nj_h*360"]}
    for i, (a, sobe) in enumerate(leque(n)): cauda2.cauda(g, an, f'rabo{i}', 'roda', (0, y + 4.4, 18.6), (sobe, a, 0), segs, comp, larg, i, cor, vel, 1 if a >= 0 else -1)
