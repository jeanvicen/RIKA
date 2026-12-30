"""O corpo do bloco vivo: um cubo que anda com ele usando as texturas do proprio jogo, uma por face (lado, topo, fundo)."""
import json, os, re
AMOSTRAS = os.environ.get('BEDROCK_SAMPLES', '/home/user/mojang/bedrock-samples') + '/resource_pack/'
SIM = re.compile(r'(_planks|_log|_wood|_stem|_hyphae|_leaves|_ore|_wool|_concrete|_concrete_powder|_terracotta|_block|_stained_glass|bricks|_shelf|_nylium|_froglight|_copper|_bricks|stone|_glass)$|^(dirt|grass|stone|sand|red_sand|gravel|clay|glass|tnt|bookshelf|pumpkin|carved_pumpkin|lit_pumpkin|obsidian|crying_obsidian|netherrack|glowstone|ice|packed_ice|blue_ice|snow|sponge|wet_sponge|mycelium|podzol|dirt_with_roots|coarse_dirt|mud|packed_mud|bedrock|andesite|diorite|granite|polished_\w+|deepslate|cobbled_deepslate|tuff|calcite|basalt|blackstone|gilded_blackstone|ancient_debris|soul_sand|soul_soil|end_stone|purpur_block|prismarine|dark_prismarine|sealantern|sea_lantern|hardened_clay|crafting_table|furnace|blast_furnace|smoker|cartography_table|fletching_table|smithing_table|loom|noteblock|jukebox|melon_block|magma|shroomlight|target|lodestone|barrel|beehive|bee_nest|sculk|honeycomb_block|hay_block|dried_kelp_block|redstone_lamp|resin_block)$')
NAO = re.compile(r'(melon|pumpkin)_stem|(?<!book)shelf$|^stained_glass$|^brown_mushroom|stairs|slab|fence|_wall$|wall_|button|door|plate|torch|sign|banner|pane|carpet|chain|bars|rail|candle|coral_fan|_fan|head$|skull|command|structure|barrier|border|light_block|piston|portal|moving|bulb$|grate$|grindstone|stonecutter|lightning|cocoa|pointed|mushroom_stem$|chest|lantern_|golem|shulker|spawner|vault|chemistry|element|invisible|unknown|info_update|reserved|hard_|underwater|reinforced|frosted|glow_stick|colored|slime$|honey_block|slime|redstone_block_|_double|azalea$|bamboo_block$|lit_(?!pumpkin|redstone_lamp)|dripstone$|rod$|bush$|sprouts|bed$|bell|roots$|root$|vine|cactus|cauldron|scaffold|moss_carpet|wire|repeater|comparator|daylight|hopper|dropper_|crop|flower|tulip|cake|egg|sapling|fire$|water|lava|air$|big_drip|small_drip|leaf_|petals|campfire|composter|enchanting|brewing|anvil|conduit|beacon|lectern|decorated|heavy_core|amethyst_(bud|cluster)|nether_wart$')
def _ler(f):
    s = open(AMOSTRAS + f, encoding='utf-8-sig').read(); s = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or '', s, flags=re.S); return json.loads(re.sub(r',(\s*[}\]])', r'\1', s))
def tudo():
    """-> (texturas em ordem, {bloco: [lado, topo, fundo]})"""
    B, T = _ler('blocks.json'), _ler('textures/terrain_texture.json')['texture_data']; tex, mapa = [], {}
    def cam(k, folha=False):
        x = T.get(k, {}).get('textures')
        if isinstance(x, list): x = x[-1] if folha else x[0]
        if isinstance(x, dict): x = x.get('path')
        if not x or not any(os.path.exists(AMOSTRAS + x + e) for e in ('.png', '.tga')): return None
        if x not in tex: tex.append(x)
        return tex.index(x)
    for n, d in B.items():
        if not isinstance(d, dict) or not SIM.search(n) or NAO.search(n): continue
        t = d.get('carried_textures') if n == 'grass' or 'leaves' in n else None; t = t or d.get('textures')
        if not t: continue
        if isinstance(t, str): t = dict(side=t, up=t, down=t)
        f = 'leaves' in n; l = [cam(t.get('side') or t.get('south') or t.get('north'), f), cam(t.get('up'), f), cam(t.get('down'), f)]
        if None in l: continue
        mapa['grass_block' if n == 'grass' else n] = l
    return tex, mapa
def _face(nome, faces):
    uv = {f: {"uv": [0, 0], "uv_size": [16, 16]} for f in faces}
    if 'up' in uv: uv['up'] = {"uv": [16, 16], "uv_size": [-16, -16]}
    if 'down' in uv: uv['down'] = {"uv": [16, 16], "uv_size": [-16, -16]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.njsakura.bloco_{nome}", "texture_width": 16, "texture_height": 16, "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, .5, 0]}, "bones": [{"name": "raiz", "pivot": [0, 0, 0]}, {"name": "cubo", "parent": "raiz", "pivot": [0, 8, 0], "cubes": [{"origin": [-8, 0, -8], "size": [16, 16, 16], "uv": uv}]}]}]}
GEO = dict(lado=_face('lado', ('north', 'south', 'east', 'west')), topo=_face('topo', ('up',)), fundo=_face('fundo', ('down',)))
# anda aos pulinhos, amassa um pouco ao cair e balanca: um bloco com vida
_p = "math.min(1,q.modified_move_speed*3)"
VIVO = {"raiz": {"position": [0, f"math.abs(math.sin(q.life_time*560))*3.2*{_p}", 0], "scale": [f"1+math.abs(math.cos(q.life_time*560))*0.05*{_p}", f"1-math.abs(math.cos(q.life_time*560))*0.09*{_p}", f"1+math.abs(math.cos(q.life_time*560))*0.05*{_p}"]}, "cubo": {"rotation": [f"math.sin(q.life_time*560)*5*{_p}", 0, f"math.sin(q.life_time*280)*4*{_p}"]}}
# o bau anda com o modelo e as texturas do bau do jogo: caixa, tampa e fecho
BAUS = {'chest': 'normal', 'trapped_chest': 'trapped', 'ender_chest': 'ender'}
GEO_BAU = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.njsakura.bau_vivo", "texture_width": 64, "texture_height": 64, "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, .5, 0]}, "bones": [
    {"name": "raiz", "pivot": [0, 0, 0]}, {"name": "cubo", "parent": "raiz", "pivot": [0, 7, 0], "cubes": [{"origin": [-7, 0, -7], "size": [14, 10, 14], "uv": [0, 19]}]},
    {"name": "tampa", "parent": "cubo", "pivot": [0, 9, 7], "cubes": [{"origin": [-7, 9, -7], "size": [14, 5, 14], "uv": [0, 0]}, {"origin": [-1, 7, -8], "size": [2, 4, 1], "uv": [0, 0]}]}]}]}
VIVO_BAU = {**VIVO, "tampa": {"rotation": [f"-math.abs(math.sin(q.life_time*560))*16*{_p}", 0, 0]}}
if __name__ == '__main__':
    t, m = tudo(); print(len(t), len(m)); print(' '.join(m))
