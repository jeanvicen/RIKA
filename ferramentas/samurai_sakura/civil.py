"""Construcoes da civilizacao: escola, biblioteca, casa de cha, banho, sede dos Hashiras, e o que os Onis erguem para eles."""
import math, random
from estruturas import *
from estruturas import LUZ, PAPEL, TAB, TELHA, FOLHA, PET, PETC
def escola():
    o = Obra(31, 20, 25); base(o, 1, 1, 29, 23); o.c(2, 1, 2, 28, 1, 22, laje('spruce')); sala(o, 4, 1, 4, 26, 18, 5, 's', larg=1); telhado(o, 4, 7, 4, 26, 18, luz=True)
    o.c(11, 2, 5, 19, 4, 5, 'green_terracotta'); o.c(12, 2, 5, 18, 2, 5, tora('x')); o.p(15, 2, 7, 'lectern'); o.c(13, 2, 8, 17, 2, 8, 'red_carpet')   # lousa e mestre
    for x in (8, 12, 18, 22):
        for z in (10, 13, 16): o.p(x, 2, z - 1, laje('cherry', True)); o.p(x, 2, z, 'pink_carpet')   # mesa baixa e almofada
    o.c(5, 2, 7, 5, 4, 11, 'bookshelf'); o.c(25, 2, 7, 25, 4, 11, 'bookshelf'); [o.p(x, 6, z, lamp(True)) for x in (9, 15, 21) for z in (8, 14)]
    o.c(15, 8, 11, 15, 12, 11, None); [o.c(x, 12, z, x, 15, z, tora('y')) for x in (13, 17) for z in (9, 13)]; telhado(o, 13, 16, 9, 17, 13, beiral=1); o.p(15, 15, 11, 'bell' if False else 'gold_block'); o.c(13, 12, 9, 17, 12, 13, TAB)   # sineta
    [lampiao(o, x, 1, 22, 2) for x in (10, 20)]; return o
def biblioteca():
    o = Obra(25, 26, 21); base(o, 1, 1, 23, 19, 0, 1); sala(o, 3, 0, 3, 21, 17, 6, 's', larg=1, madeira='dark_oak_log'); telhado(o, 3, 7, 3, 21, 17, passos=3, luz=True); sala(o, 7, 9, 7, 17, 13, 5, '', larg=1); telhado(o, 7, 15, 7, 17, 13, luz=True)
    [o.c(x, 1, 5, x, 4, 13, 'bookshelf') for x in (6, 9, 15, 18)]; [o.c(x, 1, z, x, 4, z, None) for x in (6, 9, 15, 18) for z in (9,)]; o.p(12, 1, 6, 'enchanting_table'); [o.p(x, 1, z, 'bookshelf') for x, z in ((11, 5), (13, 5), (11, 4), (13, 4))]; o.p(12, 1, 12, 'lectern'); [o.p(x, 6, z, lamp(True)) for x in (12,) for z in (8, 14)]; [o.p(x, 5, z, 'pearlescent_froglight') for x in (4, 20) for z in (4, 16)]; return o
def casa_cha():
    o = Obra(21, 13, 19); base(o, 1, 1, 19, 17); [o.c(x, 1, z, x, 4, z, tora('y')) for x in (3, 10, 17) for z in (3, 15)]; [o.c(x, 1, 9, x, 4, 9, tora('y')) for x in (3, 17)]; o.c(3, 0, 3, 17, 0, 15, 'bamboo_planks'); o.c(3, 1, 3, 17, 3, 3, PAPEL); [o.p(x, 2, 3, LUZ) for x in (5, 8, 12, 15)]; telhado(o, 3, 5, 3, 17, 15, luz=True)
    for x in (6, 14):
        for z in (7, 12): o.p(x, 1, z, laje('cherry', True)); [o.p(x + a, 1, z + b, 'pink_carpet') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    o.p(10, 1, 5, ('campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); o.p(9, 1, 5, 'cauldron'); o.p(11, 1, 5, 'barrel' if False else 'bookshelf'); [o.p(10, 4, z, lamp(True)) for z in (8, 12)]; return o
def banho():
    o = Obra(25, 12, 25); R = random.Random(3); x, z = np.mgrid[0:25, 0:25]; a = np.arctan2(z - 12, x - 12); r = np.hypot(x - 12, z - 12); o.v[:, 0, :] = o.i('polished_andesite'); ag = r < 7.4 + 1.1 * np.sin(a * 3); bd_ = (r < 9 + 1.2 * np.sin(a * 3)) & ~ag; o.v[:, 0, :][bd_] = o.i('mossy_cobblestone'); o.v[:, 0, :][ag] = o.i('water')
    for X, Z in np.argwhere(bd_): R.random() < .4 and o.p(X, 1, Z, R.choice(['stone', 'mossy_cobblestone', 'andesite']))
    for k in range(25): [o.c(X, 1, Z, X, 3, Z, 'bamboo_planks' if k % 4 else tora('y')) for X, Z in ((k, 0), (0, k), (24, k))]; (o.c(k, 1, 24, k, 3, 24, 'bamboo_planks' if k % 4 else tora('y')) if not 10 <= k <= 14 else None)
    o.cola(arvore(10, 5), 0, 1, 0) if False else None; [lampiao(o, X, 1, Z, 2) for X, Z in ((3, 3), (21, 3), (3, 21), (21, 21))]; [o.p(X, 1, Z, 'pink_carpet') for X, Z in ((11, 22), (12, 22), (13, 22))]; return o
def taverna():
    """Casa do Saque de Cerejeira: balcao, barris, mesas e o palco do musico"""
    o = Obra(23, 18, 21); base(o, 1, 1, 21, 19); sala(o, 3, 0, 3, 19, 17, 5, 's', larg=2, piso='spruce_planks'); telhado(o, 3, 6, 3, 19, 17, luz=True); o.c(5, 1, 6, 12, 1, 6, 'spruce_planks'); [o.p(x, 1, 4, 'hay_block') for x in (5, 7)]; [o.c(x, 1, 4, x, 2, 4, ('barrel', {'facing_direction': 1, 'open_bit': False})) for x in (9, 11, 13)]; o.p(6, 2, 6, 'lantern'); o.c(15, 1, 4, 18, 1, 7, laje('cherry')); o.p(16, 2, 5, 'noteblock')
    for x in (6, 11, 16):
        for z in (10, 14): o.p(x, 1, z, laje('cherry', True)); [o.p(x + a, 1, z, 'red_carpet') for a in (1, -1)]
    [o.p(x, 5, z, lamp(True)) for x in (8, 14) for z in (9, 14)]; [lampiao(o, x, 0, 19, 2) for x in (7, 15)]; return o
def sede():
    """quartel dos Hashiras: patio de treino cercado, salao no fundo, bonecos de palha e pedras de forca"""
    o = Obra(47, 22, 45); base(o, 0, 0, 46, 44); o.c(6, 0, 20, 40, 0, 40, 'smooth_sandstone' if False else 'packed_mud'); o.c(20, 0, 27, 26, 0, 33, PET); o.p(23, 0, 30, LUZ)
    for k in range(47): [(o.c(k, 1, Z, k, 3, Z, PAPEL if k % 4 else tora('y')), o.p(k, 4, Z, laje(TELHA))) for Z in (0, 44) if not (Z == 44 and 20 <= k <= 26)]
    for k in range(45): [(o.c(X, 1, k, X, 3, k, PAPEL if k % 4 else tora('y')), o.p(X, 4, k, laje(TELHA))) for X in (0, 46)]
    [o.c(x, 1, 44, x, 7, 44, 'red_concrete') for x in (19, 27)]; o.c(17, 7, 43, 29, 7, 45, 'red_concrete'); o.c(16, 8, 43, 30, 8, 45, TELHA + 's'); sala(o, 7, 0, 4, 39, 16, 6, 's', larg=2, piso='bamboo_planks'); telhado(o, 7, 7, 4, 39, 16, passos=3, luz=True); sala(o, 14, 9, 7, 32, 13, 4, '', larg=1); telhado(o, 14, 14, 7, 32, 13, luz=True)
    o.c(21, 1, 5, 25, 4, 5, PETC); o.p(23, 3, 5, LUZ); [o.p(x, 6, z, lamp(True)) for x in (12, 18, 28, 34) for z in (8, 13)]; [o.p(x, 1, z, 'pink_carpet') for x in range(13, 34, 4) for z in (9, 12)]
    for x in (9, 13, 33, 37): [(o.p(x, 1, z, tora('y', 'stripped_cherry_log')), o.c(x, 2, z, x, 3, z, 'hay_block')) for z in (24, 36)]
    [(o.c(x, 1, 30, x + 1, 2, 31, 'stone'), o.p(x, 3, 30, 'stone')) for x in (8, 37)]; [lampiao(o, x, 1, z, 3) for x in (5, 41) for z in (19, 42)]; return o
# ---------- Onis ----------
NEG = 'polished_blackstone_brick'; ESCU = 'dark_oak_log'; ALMA = ('soul_lantern', {'hanging': True}); ALMAC = ('soul_lantern', {'hanging': False})
def osso(a='y'): return ('bone_block', {'pillar_axis': a, 'deprecated': 0})
def estacas(o, x0, z0, x1, z1, porta=()):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                if (x, z) in porta: continue
                h = 3 + (x * 7 + z * 5) % 3; o.c(x, 1, z, x, h, z, tora('y', ESCU)); o.p(x, h + 1, z, 'blackstone_wall' if (x + z) % 2 else 'dark_oak_fence')
def oni_casa():
    o = Obra(17, 16, 17); base(o, 1, 1, 15, 15, t=NEG + 's'); sala(o, 3, 0, 3, 13, 13, 4, 's', madeira=ESCU, piso='crimson_planks', parede='red_terracotta'); telhado(o, 3, 5, 3, 13, 13, NEG, forro='dark_oak_planks')
    [o.haste if False else o.c(x, 6 + k, 1 - 0 if s < 0 else 15, x, 6 + k, 1 if s < 0 else 15, osso()) for s in (-1, 1) for x in (7, 9) for k in range(3)]; [o.c(x, 1, z, x, 4, z, osso()) for x in (3, 13) for z in (14,)]; o.p(8, 4, 8, ALMA); o.c(4, 1, 4, 6, 1, 5, 'red_wool'); o.p(12, 1, 4, 'crafting_table'); o.p(4, 1, 12, 'bookshelf'); o.p(8, 1, 7, ('soul_campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})); return o
def oni_forja():
    o = Obra(19, 14, 17); base(o, 1, 1, 17, 15, t=NEG + 's'); [o.c(x, 1, z, x, 5, z, tora('y', ESCU)) for x in (2, 9, 16) for z in (2, 14)]; o.c(2, 1, 2, 16, 4, 2, 'blackstone'); telhado(o, 2, 6, 2, 16, 14, NEG, forro='dark_oak_planks'); o.c(3, 1, 3, 7, 1, 5, 'blackstone'); o.c(4, 1, 4, 6, 1, 4, 'lava'); o.c(3, 2, 3, 7, 4, 3, 'blackstone'); o.c(5, 5, 3, 5, 12, 3, 'blackstone'); o.p(10, 1, 7, ('anvil', {'minecraft:cardinal_direction': 'south'})); o.p(13, 1, 4, 'smithing_table'); o.p(14, 1, 4, 'iron_block'); o.p(14, 2, 4, 'iron_block'); o.p(15, 1, 4, 'coal_block'); o.p(13, 1, 10, 'crafting_table'); [o.p(x, 5, 8, ALMA) for x in (6, 12)]; return o
def oni_armazem():
    o = Obra(15, 15, 13); base(o, 1, 1, 13, 11, t=NEG + 's'); sala(o, 2, 0, 2, 12, 10, 4, 's', madeira=ESCU, piso='dark_oak_planks', parede='dark_oak_planks'); telhado(o, 2, 5, 2, 12, 10, NEG, forro='dark_oak_planks'); [o.p(x, 1, 3, ('chest', {'minecraft:cardinal_direction': 'south'})) for x in (5, 9)]; o.c(3, 1, 3, 3, 2, 6, 'bookshelf' if False else tora('x', ESCU)); o.c(11, 1, 3, 11, 2, 6, 'hay_block'); o.p(7, 4, 6, ALMA); return o
def oni_templo():
    """altar do deus do cla: escadaria, arco de presas, idolo de chifres e a pira que nunca apaga"""
    o = Obra(33, 30, 33); base(o, 1, 1, 31, 31, 0, 2, NEG + 's'); base(o, 4, 4, 28, 28, 2, 2, 'polished_blackstone'); o.c(5, 3, 5, 27, 3, 27, 'crimson_planks' if False else 'blackstone'); degraus(o, 13, 19, 3, 29, 4, NEG)
    for i in range(7):     # presas enormes dos dois lados
        for s in (-1, 1):
            for z in (9, 16, 23): h = i * 2; x = 16 + s * (11 - round((i / 6) ** 2 * 7)); o.c(x, 4 + h, z, x, 6 + h, z, osso()); i < 4 and o.c(x + s, 4 + h, z, x + s, 6 + h, z, osso())
    o.c(13, 4, 7, 19, 5, 11, 'polished_blackstone'); o.c(14, 6, 8, 18, 12, 10, 'crying_obsidian'); o.c(13, 10, 8, 19, 12, 10, 'obsidian'); o.c(15, 13, 8, 17, 15, 10, 'obsidian'); [o.p(x, 14, 11, 'redstone_lamp' if False else 'shroomlight') for x in (15, 17)]; o.c(16, 9, 11, 16, 9, 11, 'gold_block')
    for s in (-1, 1): [o.c(16 + s * (2 + k), 15 + k + (k > 1), 9, 16 + s * (2 + k), 16 + k + (k > 1) * 2, 9, osso()) for k in range(4)]
    o.c(14, 4, 15, 18, 4, 19, 'blackstone'); o.c(15, 4, 16, 17, 4, 18, 'netherrack'); [o.p(x, 5, z, 'soul_campfire' and ('soul_campfire', {'extinguished': False, 'minecraft:cardinal_direction': 'south'})) for x, z in ((15, 16), (17, 16), (16, 17), (15, 18), (17, 18))]
    [(o.c(x, 4, z, x, 6, z, NEG + '_wall'), o.p(x, 7, z, ALMAC)) for x in (8, 24) for z in (6, 26)]; o.c(15, 4, 21, 17, 4, 27, 'red_carpet'); return o
def oni_torre():
    o = Obra(11, 26, 11); base(o, 1, 1, 9, 9, 0, 1, NEG + 's'); [o.c(x, 1, z, x, 15, z, tora('y', ESCU)) for x in (2, 8) for z in (2, 8)]; [o.quadro(2, y, 2, 8, y, 8, tora('x', ESCU)) for y in (5, 10)]; o.c(1, 16, 1, 9, 16, 9, 'dark_oak_planks'); [o.p(x, 17, z, 'dark_oak_fence') for x in range(1, 10) for z in (1, 9)]; [o.p(x, 17, z, 'dark_oak_fence') for z in range(1, 10) for x in (1, 9)]; [o.c(x, 17, z, x, 20, z, tora('y', ESCU)) for x in (1, 9) for z in (1, 9)]; telhado(o, 1, 21, 1, 9, 9, NEG, beiral=1, forro='dark_oak_planks'); [o.p(5, y, 3, ('ladder', {'facing_direction': 3})) for y in range(1, 17)]; [o.p(5, y, 2, tora('y', ESCU)) for y in range(1, 17)]; o.p(5, 20, 5, ALMA); return o
def oni_portao():
    o = Obra(25, 14, 7); v = 'red_concrete'
    for x in (5, 19): o.c(x - 1, 0, 2, x + 1, 1, 4, 'polished_blackstone'); o.c(x, 2, 3, x, 9, 3, v); o.c(x, 2, 2, x, 2, 4, v)
    o.c(2, 8, 3, 22, 8, 3, v); o.c(1, 10, 2, 23, 10, 4, 'polished_blackstone'); o.c(0, 11, 2, 24, 11, 4, NEG + 's'); [o.c(12 + s * (11 + k // 2), 11 + k, 3, 12 + s * (11 + k // 2), 12 + k, 3, osso()) for s in (-1, 1) for k in range(2)]; [o.p(x, 7, 3, ALMA) for x in (8, 16)]
    for s in (-1, 1): o.c(12 + s * 2, 9, 2, 12 + s * 2, 9, 4, osso()); [o.p(x, 1 + y, 3, tora('y', ESCU)) for x in range(0, 4) for y in range(3 + x % 2)]; [o.p(x, 1 + y, 3, tora('y', ESCU)) for x in range(21, 25) for y in range(3 + x % 2)]
    return o
CIVIL = {'escola': ('Escola das Pétalas', 'casas', escola), 'biblioteca': ('Biblioteca', 'casas', biblioteca), 'casa_cha': ('Casa de Chá', 'casas', casa_cha), 'banho': ('Fonte Termal', 'casas', banho), 'taverna': ('Casa do Saquê de Cerejeira', 'casas', taverna), 'sede': ('Sede dos Hashiras', 'grandes', sede),
 'oni_casa': ('Casa de Oni', 'oni', oni_casa), 'oni_forja': ('Forja dos Onis', 'oni', oni_forja), 'oni_armazem': ('Armazém dos Onis', 'oni', oni_armazem), 'oni_templo': ('Altar do Primeiro Chifre', 'oni', oni_templo), 'oni_torre': ('Torre dos Onis', 'oni', oni_torre), 'oni_portao': ('Portão dos Onis', 'oni', oni_portao)}
