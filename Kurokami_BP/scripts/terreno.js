import { world, system, BlockTypes, BlockVolume, ListBlockVolume } from '@minecraft/server';
import { cfgMundo } from './config.js';
import { avisar } from './util.js';
import { emprestimo } from './emprestimo.js';

const AR = ['minecraft:air', 'minecraft:water', 'minecraft:flowing_water', 'minecraft:lava', 'minecraft:flowing_lava', 'minecraft:bubble_column', 'minecraft:light_block', 'minecraft:structure_void', 'minecraft:barrier'];
/** Só o que o mundo gera em campo aberto. Qualquer outra coisa conta como construção e protege a vizinhança. */
const PADROES = [
  /^(stone|granite|diorite|andesite|deepslate|tuff|calcite|dripstone_block|pointed_dripstone|gravel|clay|bedrock|cobbled_deepslate|smooth_basalt|basalt|blackstone|magma|netherrack|soul_sand|soul_soil|end_stone|obsidian|snow|snow_layer|powder_snow|ice|packed_ice|blue_ice|dirt|coarse_dirt|dirt_with_roots|grass_block|podzol|mycelium|mud|muddy_mangrove_roots|mangrove_roots|moss_block|moss_carpet|pale_moss_block|pale_moss_carpet|pale_hanging_moss|sand|red_sand|sandstone|red_sandstone|hardened_clay|farmland|sculk|sculk_vein|crimson_nylium|warped_nylium|nether_wart_block|warped_wart_block|shroomlight|amethyst_block|budding_amethyst|amethyst_cluster|glowstone|resin_clump)$/,
  /_ore$/, /_(leaves|sapling|roots|vines|fungus|bush|sprouts|bud|propagule)$/, /^(azalea|flowering_azalea|.*_leaves_flowered)$/,
  /^(oak|spruce|birch|jungle|acacia|dark_oak|mangrove|cherry|pale_oak)_log$/, /^(crimson|warped)_stem$/,
  /^(white|orange|yellow|red|brown|light_gray)_terracotta$/, /^infested_/, /(mushroom|mushroom_block|mushroom_stem)$/, /(coral|coral_block|coral_fan|coral_wall_fan)$/,
  /^(short_grass|tall_grass|tallgrass|fern|large_fern|short_dry_grass|tall_dry_grass|deadbush|seagrass|kelp|vine|waterlily|cactus|cactus_flower|reeds|bamboo|bamboo_sapling|sweet_berry_bush|cocoa|dandelion|golden_dandelion|poppy|blue_orchid|allium|azure_bluet|.*_tulip|oxeye_daisy|cornflower|lily_of_the_valley|sunflower|lilac|rose_bush|peony|double_plant|torchflower|pitcher_plant|pink_petals|wildflowers|leaf_litter|firefly_bush|spore_blossom|glow_lichen|big_dripleaf|small_dripleaf_block|cave_vines.*|weeping_vines|twisting_vines|sea_pickle|bee_nest|wither_rose|open_eyeblossom|closed_eyeblossom|web|creaking_heart|glow_frame)$/,
];
const FORTE = new Set(['minecraft:bedrock', 'minecraft:end_portal', 'minecraft:end_portal_frame', 'minecraft:end_gateway', 'minecraft:portal', 'minecraft:barrier', 'minecraft:command_block', 'minecraft:chain_command_block', 'minecraft:repeating_command_block', 'minecraft:structure_block', 'minecraft:jigsaw', 'minecraft:mob_spawner', 'minecraft:trial_spawner', 'minecraft:vault', 'minecraft:reinforced_deepslate']);
const GUARDA = /(chest|barrel|shulker_box|furnace|smoker|hopper|dispenser|dropper|crafter|brewing_stand|bookshelf|lectern|jukebox|bed$|beacon|_shelf$|decorated_pot|campfire|enchanting_table|anvil|item_frame|frame$)/;

let NAT = /** @type {string[]} */ ([]), CORTAVEL = /** @type {string[]} */ ([]);
export function ehNatural(id) { return naturais() && natSet.has(id); }
let natSet = new Set();
function naturais() {
  if (!NAT.length) {
    const ids = BlockTypes.getAll().map(b => b.id);
    CORTAVEL = ids.filter(i => i.startsWith('minecraft:') && !FORTE.has(i) && PADROES.some(r => r.test(i.slice(10))));
    NAT = [...CORTAVEL, ...ids.filter(i => AR.includes(i) || i === 'minecraft:bedrock')];
    natSet = new Set(NAT);
  }
  return NAT;
}
export const ehAr = id => id === 'minecraft:air' || id === 'minecraft:light_block';

// ---------------------------------------------------------------- zonas protegidas à mão
const CHAVE = 'kurokami:zonas';
/** @type {{n:string,d:string,x:number,y:number,z:number,r:number}[]|undefined} */
let zs;
export function zonas() { if (!zs) { try { zs = JSON.parse(String(world.getDynamicProperty(CHAVE) ?? '[]')); } catch { zs = []; } } return /** @type {any[]} */ (zs); }
export function salvarZonas(l) { zs = l; world.setDynamicProperty(CHAVE, JSON.stringify(l)); }
function naZona(d, x, y, z, m = 0) { return zonas().some(k => k.d === d && Math.abs(k.x - x) <= k.r + m && Math.abs(k.z - z) <= k.r + m && Math.abs(k.y - y) <= k.r + m); }

// ---------------------------------------------------------------- desfazer
/** @type {{dim:any, itens:any[], t:number}|undefined} */
let ultima;
const MAX_MEMO = 40000;
export function temDesfazer() { return ultima?.itens.length ?? 0; }
export function desfazer(aviso) {
  const u = ultima; ultima = undefined;
  if (!u) return false;
  system.runJob((function* () {
    let n = 0;
    for (let i = u.itens.length - 1; i >= 0; i--) {
      const [l, perm] = u.itens[i];
      try { const b = u.dim.getBlock(l); if (b && (b.isAir || b.isLiquid)) { b.setPermutation(perm); n++; } } catch (e) { avisar(e); }
      if (i % 24 === 0) yield;
    }
    aviso?.(n);
  })());
  return true;
}

const C = 8;
/**
 * Escava a região [min,max] onde dentro(x,y,z) for verdade, célula a célula (8³), respeitando o modo do mundo.
 * Roda em runJob: o próprio jogo divide o trabalho entre os ticks.
 */
export function escavar(dim, min, max, dentro, { origem, fim, novo = true, volta = 0, juntoDe = undefined } = /** @type {any} */ ({})) {
  let modo = cfgMundo().terreno;
  if (modo === 'protegido') { fim?.(0); return undefined; }
  naturais();
  // volta > 0: os blocos são emprestados e o próprio jogo devolve (sempre só natureza)
  const emp = juntoDe ?? (volta ? emprestimo(dim, volta) : undefined);
  if (emp) modo = 'natural';
  else {
    // túnel + explosão do mesmo golpe contam como uma destruição só
    const t = system.currentTick;
    if (novo && ultima && ultima.dim.id === dim.id && t - ultima.t < 80) ultima.t = t;
    else if (novo || !ultima || ultima.dim.id !== dim.id) ultima = { dim, itens: [], t };
  }
  const reg = emp ?? /** @type {any} */ (ultima), H = dim.heightRange, TETO = emp ? 5000 : MAX_MEMO;
  const y0 = Math.max(min.y, H.min), y1 = Math.min(max.y, H.max - 1);
  const cel = [];
  for (let x = Math.floor(min.x / C); x <= Math.floor(max.x / C); x++) for (let z = Math.floor(min.z / C); z <= Math.floor(max.z / C); z++) for (let y = Math.floor(y0 / C); y <= Math.floor(y1 / C); y++) cel.push([x * C, y * C, z * C]);
  if (origem) cel.sort((a, b) => Math.hypot(a[0] + 4 - origem.x, a[2] + 4 - origem.z) - Math.hypot(b[0] + 4 - origem.x, b[2] + 4 - origem.z));
  const M = 3;
  system.runJob((function* () {
    let n = 0;
    for (const [cx, cy, cz] of cel) {
      yield;
      try {
        if (naZona(dim.id, cx + 4, cy + 4, cz + 4, 4)) continue;
        const a = { x: Math.max(cx, min.x), y: Math.max(cy, y0), z: Math.max(cz, min.z) }, b = { x: Math.min(cx + C - 1, max.x), y: Math.min(cy + C - 1, y1), z: Math.min(cz + C - 1, max.z) };
        if (a.x > b.x || a.y > b.y || a.z > b.z) continue;
        let vol;
        if (modo === 'natural') {
          const g = new BlockVolume({ x: a.x - M, y: Math.max(a.y - M, H.min), z: a.z - M }, { x: b.x + M, y: Math.min(b.y + M, H.max - 1), z: b.z + M });
          if (dim.containsBlock(g, { excludeTypes: NAT }, true)) continue;
          vol = dim.getBlocks(new BlockVolume(a, b), { includeTypes: CORTAVEL }, true);
        } else vol = dim.getBlocks(new BlockVolume(a, b), { excludeTypes: [...AR, ...FORTE] }, true);
        const lista = [];
        for (const l of vol.getBlockLocationIterator()) {
          if (!dentro(l.x, l.y, l.z)) continue;
          const k = { x: l.x, y: l.y, z: l.z };
          const bl = dim.getBlock(k);
          if (!bl || (modo === 'total' && GUARDA.test(bl.typeId))) continue;
          if (reg.itens.length < TETO) reg.itens.push([k, bl.permutation]); else if (emp) continue;
          lista.push(k);
        }
        if (lista.length) { yield; dim.fillBlocks(new ListBlockVolume(lista), 'minecraft:air', { ignoreChunkBoundErrors: true }); n += lista.length; }
      } catch (e) { avisar(e); }
    }
    emp?.gravar(); fim?.(n);
  })());
  return emp;
}
export function cratera(dim, c, r, opt = {}) {
  const f = { x: Math.floor(c.x), y: Math.floor(c.y), z: Math.floor(c.z) }, R = Math.ceil(r);
  return escavar(dim, { x: f.x - R, y: f.y - R, z: f.z - R }, { x: f.x + R, y: f.y + R, z: f.z + R }, (x, y, z) => (x - c.x) ** 2 + ((y - c.y) * 1.25) ** 2 + (z - c.z) ** 2 <= r * r * (.82 + Math.random() * .25), { origem: c, ...opt });
}
/** Dá para mexer neste ponto? Só natureza, sem construção por perto e fora das zonas. */
export function mexivel(dim, l) {
  if (cfgMundo().terreno === 'protegido') return false;
  naturais();
  if (naZona(dim.id, l.x, l.y, l.z)) return false;
  const H = dim.heightRange;
  return !dim.containsBlock(new BlockVolume({ x: l.x - 2, y: Math.max(H.min, l.y - 2), z: l.z - 2 }, { x: l.x + 2, y: Math.min(H.max - 1, l.y + 2), z: l.z + 2 }), { excludeTypes: NAT }, true);
}
/** Tema visual dos blocos que os poderes levantam: 0 campo, 1 areia, 2 nether, 3 end, 4 neve, 5 profundezas. */
export function tema(dim, l) {
  if (dim.id === 'minecraft:nether') return 2;
  if (dim.id === 'minecraft:the_end') return 3;
  try {
    const b = dim.getBlockBelow({ x: l.x, y: l.y + .5, z: l.z }, { maxDistance: 16 }), t = b?.typeId ?? '';
    if (/sand|terracotta|hardened_clay/.test(t)) return 1;
    if (/snow|ice/.test(t)) return 4;
    if (/deepslate|tuff/.test(t)) return 5;
  } catch (e) { avisar(e); }
  return 0;
}
