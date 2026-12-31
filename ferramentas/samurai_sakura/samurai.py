"""A Espada do Samurai: a marca do corte que fica parada no ar ate a lamina voltar para a bainha, e a arvore que tomba inteira."""
import math
from geo import *
L = 'q.life_time'
MADEIRAS = ['oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'crimson', 'warped']
COPAS = {'crimson': 'nether_wart_block', 'warped': 'warped_wart_block'}
TOCOS = 24
def espada(g, an, V):
    """aco claro com a linha da tempera, guarda de laca preta e ouro, cordao branco e um sino"""
    V.cabo(g, 15, 8.4, 'laca', 'ouro'); V.tsuba(g, an, 15.3, 2.5, 'laca', 'ouro'); V.saia_da_lamina(g, 'item', 15.6, 1.6)
    for i in range(7):
        for s in (-1, 1): g.centro('item', (-6 + s * .58, 13.8 - i * 1.06, .12), (.1, .3, 1.5), 'pano_neve', rot=(38 if i % 2 else -38, 0, 0))
    g.osso('fio0', 'item', (-6, 15.6, 0)); V.lamina(g, 'fio0', 30, 1.6, 'lamina', luz='luz_neve')
    for i in range(5):   # petalas de ouro gravadas perto da guarda
        (x, y, z), a = V.curva_da_lamina(30, V.SORI, .05 + i * .05, 15.6)
        for s in (-1, 1): g.centro('fio0', (x + s * .22, y, z + (.18 if i % 2 else -.1)), (.02, 1.1 - i * .12, 1.1 - i * .12), 'petala_ouro', rot=(math.degrees(a) + i * 40, 0, 0))
    for s in (-1, 1): V.fita(g, an, f'fita{s + 1}', 'item', (-6 + s * .22, 6.9, .8), .7, 5, 1.9, ['pano_neve', 'pano_neve', 'pano_neve', 'pano_neve_petala', 'espalhadas'], 8, 105, s * 50, 8, 18, 10, 7, .1)
    o = g.osso('sino', 'item', (-6, 6.6, .3)); g.centro(o, (-6, 5.4, .3), (1.3, 1.5, 1.3), 'ouro'); g.centro(o, (-6, 4.4, .3), (1.7, .4, 1.7), 'aro_ouro'); an[o] = {"rotation": [f"math.sin({L}*150)*9", 0, f"math.sin({L}*118)*12"]}
def fenda(pos, cor='luz_neve'):
    """um arco finissimo de luz: cresce de uma ponta a outra, respira parado e, no clique da bainha (modo 1), estoura de brilho"""
    g = Geo('fenda', pos, 12, 9, 1.5); g.osso('raiz'); g.osso('lua', 'raiz', (0, 12, 0)); an = {'lua': {"rotation": [0, 0, "(q.property('njsakura:tam')>1?(q.property('njsakura:tam')-32)*6:0)"]}}; n = 26; B, C = pos['luz_branca'], pos[cor]
    for k in range(n):
        a0, a1, am = (math.radians(-88 + (k + u) * 176 / n) for u in (0, 1.03, .5)); P = lambda a, d, h=0: (math.sin(a) * (36 - d), 12 + h, -math.cos(a) * (36 - d) + 20); f = lambda a: max(.02, math.cos(a)) ** .6
        b = g.osso(f'c{k}', 'lua', P(am, 0)); Q, U = [], []
        for d, w, (tx, ty), h in ((-.35, .7, B, 0), (-1.5, 3., C, -.04), (-1.5, 3., C, .04)): Q.append([P(a0, d * f(a0), h), P(a1, d * f(a1), h), P(a1, (d + w) * f(a1), h), P(a0, (d + w) * f(a0), h)]); U.append([(tx + 13, ty + 4), (tx + 19, ty + 4), (tx + 19, ty + 8), (tx + 13, ty + 8)])
        x, y = B; Q.append([P(a0, 0, -.35 * f(a0)), P(a1, 0, -.35 * f(a1)), P(a1, 0, .35 * f(a1)), P(a0, 0, .35 * f(a0))]); U.append([(x + 13, y + 4), (x + 19, y + 4), (x + 19, y + 8), (x + 13, y + 8)]); g.malha(b, Q, uvs=U)
        an[b] = {"scale": [1, f"q.property('njsakura:modo')>0.5?9:1", f"math.clamp(({L}-{k / n * .16:.3f})*26,0.001,1)*(q.property('njsakura:modo')>0.5?3.4:0.8+math.sin({L}*260-{k * 21})*0.24)"]}
    for k in range(7):   # brilhos que escorrem pela linha
        a = math.radians(-70 + k * 23); p = (math.sin(a) * 36, 12, -math.cos(a) * 36 + 20); o = g.osso(f'b{k}', 'lua', p); g.centro(o, p, (1.7, 1.7, .02), 'petala', rot=(50, k * 50, 0)); an[o] = {"position": [f"math.sin({L}*90+{k * 60})*1.6", f"-math.mod({L}*5+{k * 1.7:.1f},9)", 0], "rotation": [f"{L}*{120 + k * 20}", f"{L}*90", 0], "scale": f"math.clamp({L}*6-{k * .2:.1f},0.001,1)*(1-math.mod({L}*5+{k * 1.7:.1f},9)/9)"}
    return g, an
# ---------- a arvore que tomba: tronco e copa com as texturas do proprio jogo ----------
def _caixa(x, y, z, faces):
    uv = {f: {"uv": [0, 0], "uv_size": [16, 16]} for f in faces}
    if 'up' in uv: uv['up'] = {"uv": [16, 16], "uv_size": [-16, -16]}
    if 'down' in uv: uv['down'] = {"uv": [16, 16], "uv_size": [-16, -16]}
    return {"origin": [x * 16 - 8, y * 16, z * 16 - 8], "size": [16, 16, 16], "uv": uv}
LADOS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (-1, 0, 0), 'west': (1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
def geos():
    ossos = [{"name": "raiz", "pivot": [0, 0, 0]}, {"name": "tomba", "parent": "raiz", "pivot": [0, 0, 0]}]
    tronco = ossos + [{"name": f"t{i}", "parent": "tomba", "pivot": [0, i * 16, 0], "cubes": [_caixa(0, i, 0, ('north', 'south', 'east', 'west', 'up', 'down') if i in (0, TOCOS - 1) else ('north', 'south', 'east', 'west'))]} for i in range(TOCOS)]
    V = set()   # copa: disco largo embaixo, ombro redondo e um topo em cruz
    for y, r, corta in ((-3, 2, 5), (-2, 3, 10), (-1, 3, 10), (0, 2, 6), (1, 1, 1)):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if x * x + z * z <= corta: V.add((x, y, z))
    copa = ossos + [{"name": "copa", "parent": "tomba", "pivot": [0, 0, 0], "cubes": [_caixa(x, y, z, f) for x, y, z in sorted(V) if (f := [k for k, d in LADOS.items() if (x + d[0], y + d[1], z + d[2]) not in V])]}]
    G = lambda n, b: {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.njsakura.tomba_{n}", "texture_width": 16, "texture_height": 16, "visible_bounds_width": 40, "visible_bounds_height": 40, "visible_bounds_offset": [0, 6, 0]}, "bones": b}]}
    return dict(tronco=G('tronco', tronco), copa=G('copa', copa))
_t, _k = f"math.max(0,{L}-0.35)", f"math.clamp(({L}-0.35)/1.15,0,1)"
# primeiro escorrega no corte, depois tomba cada vez mais rapido, quica e afunda
TOMBA = {"tomba": {"position": [f"math.min({L}*9,2.4)", f"-math.min({L}*5,1.4)-math.max(0,{L}-2.5)*30", 0], "rotation": [f"88*{_k}*{_k}*{_k}-({L}>1.5&&{L}<2.2?math.abs(math.sin(({L}-1.5)*257))*7*(2.2-{L}):0)", 0, f"math.sin({_t}*220)*2.4*(1-{_k})"]},
         "copa": {"position": [0, "q.property('njsakura:tam')*16", 0], "rotation": [f"-math.sin({_t}*170)*5", 0, f"math.sin({L}*300)*2.2"], "scale": f"({L}>1.5?1+math.sin(math.min(({L}-1.5)*400,180))*0.12:1)"},
         **{f't{i}': {"scale": f"q.property('njsakura:tam')>{i}.4?1:0.001"} for i in range(1, TOCOS)}}
RECEITA = ([' A ', 'FAF', 'NCK'], dict(A='aco_petalas', F='fio_vazio', C='coracao_cerejeira', N='minecraft:netherite_sword', K='minecraft:nether_star'))
