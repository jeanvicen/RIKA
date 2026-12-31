"""Bainhas de verdade: onde cada uma fica no corpo e a conta que faz a lamina deslizar no eixo dela ao sacar."""
import json, math
import numpy as np
from geo import r3
# lugar: boca da bainha no corpo e giro do osso; y0: altura da peca onde a lamina comeca
LUGAR = dict(cintura=((5.3, 14.6, -4.2), (-116, 6, 0)), costas=((-5.2, 27.2, 4.9), (0, 90, 148)))
#            lugar      y0    comp larg laca            detalhe
BAINHA = dict(espada_sakura=('cintura', 15.6, 28, 1.7, 'laca', 'petalas_claras'), espada_viva=('cintura', 15.6, 28, 2.4, 'casca_flor', 'petalas'), espada_samurai=('cintura', 15.6, 30, 1.6, 'laca', 'petala_ouro'))
def _tubo(g, o, x, y, z, comp, larg, laca, det):
    """a bainha faz a mesma curva da lamina, oval e lisa, com aneis de metal, o cordao e flores pintadas"""
    from vestes import SORI, curva_da_lamina as cv; n = 14; P = lambda u: cv(comp * 1.03, SORI, u, y, z, x)[0]; r = larg / 2 + .42; k = dict(ex=.56, ey=1.)
    for i in range(n): u, v = i / n, (i + 1) / n; g.cano(o, P(u), P(v), r * (1 - .1 * u), r * (1 - .1 * v), laca, 10, v0=(i % 4) / 4, v1=(i % 4 + 1) / 4, **k)
    for u, v, q, t in ((-.004, .035, .16, 'ouro'), (.045, .053, .1, 'ouro'), (.1, .16, .1, det), (.165, .173, .16, 'ouro'), (.087, .095, .16, 'ouro'), (.5, .508, .12, 'ouro'), (.52, .528, .12, 'ouro'), (.94, 1., .14, 'ouro')): g.cano(o, P(max(0, u)), P(v), r + q, (r + q) * .99, t, 10, **k)
    a, b = P(.98), P(1.); g.fecha(o, b, [b[i] - a[i] for i in range(3)], r * .72, 'ouro', 10)
    for i, u in enumerate((.26, .34, .42, .62, .72, .82)): (_, qy, qz), ang = cv(comp * 1.03, SORI, u, y, z, x); [g.centro(o, (x + s * r * .59, qy, qz + (.3 if i % 2 else -.3)), (.02, 1.5 - u * .5, 1.5 - u * .5), 'flor' if i % 2 else 'petala', rot=(i * 40, 0, 0)) for s in (-1, 1)]
def por_bainha(g, n):
    lugar, _, comp, larg, laca, det = BAINHA[n]; (x, y, z), rot = LUGAR[lugar]; g.osso('bainha', 'body', (x, y, z), rot); _tubo(g, 'bainha', x, y, z, comp, larg, laca, det); [g.cubo('bainha', (x + s * .8 - .1, y + .4, z - .5), (.2, 3.6, 1), det, rot=(s * 9, 0, 0)) for s in (-1, 1)]
def R(e):
    a, b, c = (-math.radians(e[0]), -math.radians(e[1]), math.radians(e[2])); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
def euler(M): b = math.asin(max(-1, min(1, -M[2, 0]))); return np.array([-math.degrees(math.atan2(M[2, 1], M[2, 2])), -math.degrees(b), math.degrees(math.atan2(M[1, 0], M[0, 0]))])
OMBRO, PULSO, PEGA, POSE = np.array([5., 22, 0]), np.array([6., 15, 1]), np.array([6., 13, 0]), R((72, 0, 0))
def _alvo(lugar, y0, s): P, e = LUGAR[lugar]; Rs = R(e); return Rs, np.array([-P[0], P[1], P[2]]) + Rs @ (PEGA - np.array([6, y0, 0]) - np.array([0, s, 0]))
def braco(lugar, y0, s, giro=0):
    """para onde o braco aponta para a mao chegar no cabo"""
    d = _alvo(lugar, y0, s)[1] - OMBRO; d = d / np.linalg.norm(d); best = None
    for passo, raio in ((12, 180), (3, 14), (.7, 4)):
        c = best[1] if best else (0, 0); r = np.arange(-raio, raio + .01, passo)
        for a in r:
            for z in r:
                q = (c[0] + a, giro, c[1] + z)
                if abs(q[2]) > 100: continue
                v = R(q) @ np.array([1., -9.5, 0]); k = np.linalg.norm(v / np.linalg.norm(v) - d) + abs(q[2]) * 4e-5 + max(0, q[0]) * 1e-4
                if best is None or k < best[0]: best = (k, (q[0], q[2]))
    return np.array([best[1][0], giro, best[1][1]])
def na_bainha(lugar, y0, s, a):
    """giro e lugar do punho para a lamina ficar no eixo da bainha, puxada s para fora, com o braco em a"""
    Rs, G = _alvo(lugar, y0, s); Ra = R(a); Rw = Ra.T @ Rs @ POSE.T; q = Ra.T @ (G - OMBRO) - (PULSO - OMBRO) - Rw @ (PEGA - PULSO); return euler(Rw), np.array([-q[0], q[1], q[2]])
def perto(e, ant):
    """o mesmo giro escrito do jeito mais proximo do quadro de antes"""
    op = [np.array(e), np.array([e[0] + 180, 180 - e[1], e[2] + 180])]; op = [o + 360 * np.round((ant - o) / 360) for o in op]; return min(op, key=lambda o: np.abs(o - ant).sum())
def saque(lugar, y0, sai, corte, ts=(.16, .38, .5)):
    """quadros do braco e do punho: pega no cabo, puxa pela bainha e solta no corte. -> {osso: [(t, valor)]}"""
    t0, t1, t2 = ts; a0, a1 = braco(lugar, y0, 0), braco(lugar, y0, sai); a1 = perto(a1, a0); A, W, Q = [], [], []; w = np.zeros(3)
    for i in range(round(t1 / .02) + 1):
        t = i * .02
        if t <= t0: k = t / t0; k = k * k * (3 - 2 * k); a, s = a0 * k, 0
        else: k = ((t - t0) / (t1 - t0)) ** 1.7; a, s = a0 + (a1 - a0) * k, sai * k
        w_, q = na_bainha(lugar, y0, s, a); w = perto(w_, w); A.append((t, tuple(a))); W.append((t, tuple(w))); Q.append((t, tuple(q)))
    fim = 360 * np.round(w / 360); A.append((t2, tuple(perto(np.array(corte), a1)))); W.append((t2, tuple(fim))); Q.append((t2, (0, 0, 0))); return {'rightArm': A, 'rightItem': W, 'rightItem@': Q}
def _copia(g, an, n, pai, sai='item'):
    """leva o cabo (sem a lamina) da mao para a boca da bainha"""
    (x, y, z), y0 = LUGAR[BAINHA[n][0]][0], BAINHA[n][1]; d = (x + 6, y - y0, z); leva = lambda p: [r3(p[i] + d[i]) for i in range(3)]; dentro, novos = {sai}, []
    for b in list(g.o):
        if b['name'] != sai and b.get('parent') not in dentro: continue
        if b['name'].startswith(('fio', 'pv')): continue
        dentro.add(b['name']); c = json.loads(json.dumps(b)); c['name'] = 'g_' + b['name']; c['parent'] = pai if b['name'] == sai else 'g_' + b['parent']; c['pivot'] = leva(b['pivot']); c.pop('rotation', None) if b['name'] == sai else None; cs = []
        for q in c.get('cubes', []):
            if q['origin'][1] + q['size'][1] * .5 > y0 + 1.1: continue
            q['origin'] = leva(q['origin']); cs.append(q)
            if 'pivot' in q: q['pivot'] = leva(q['pivot'])
        if 'cubes' in c: c['cubes'] = cs
        novos.append(c)
        if b['name'] in g.canos: Q, U = g.canos[b['name']]; bons = [i for i, q in enumerate(Q) if sum(p[1] for p in q) / 4 < y0 + 1.1]; g.canos[c['name']] = ([[tuple(leva(p)) for p in Q[i]] for i in bons], [U[i] for i in bons])
        if b['name'] in an: an[c['name']] = an[b['name']]
    for c in novos: g.o.append(c); g.idx[c['name']] = c
def vestir_bainha(g, an, n):
    """na mao: lamina, mais a bainha vazia no corpo e um cabo que so aparece no comecinho do saque"""
    por_bainha(g, n); _copia(g, an, n, 'bainha'); return g, an
def guardada(g, an, n):
    """na bainha: a espada inteira no corpo; em primeira pessoa ela aparece embainhada na mao"""
    por_bainha(g, n); _copia(g, an, n, 'bainha'); fora = {'item'}
    for b in list(g.o):
        if b['name'].startswith(('fio', 'pv')): g.o.remove(b); g.canos.pop(b['name'], None); an.pop(b['name'], None)
        elif b['name'] == 'item' or b.get('parent') in fora: fora.add(b['name']); y0 = BAINHA[n][1]; b['cubes'] = [q for q in b.get('cubes', []) if q['origin'][1] + q['size'][1] * .5 <= y0 + 1.1]
    _, y0, comp, larg, laca, det = BAINHA[n]; g.osso('m_bainha0', 'item', (-6, y0, 0)); _tubo(g, 'm_bainha0', -6, y0, 0, comp, larg, laca, det); return g, an
if __name__ == '__main__':
    for l, y0, s in (('cintura', 15.6, 15), ('costas', 15.6, 17), ('costas', 31, 12)):
        for k in (0, s): a = braco(l, y0, k); w, q = na_bainha(l, y0, k, a); print(l, k, a.round(), w.round(), q.round(1))
