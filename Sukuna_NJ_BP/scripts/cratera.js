// A cratera do Fuga: uma bola de até 100 blocos de largura e altura aberta em fatias, algumas por tick.
// Usa o preenchimento nativo do jogo (fillBlocks), que é o que deixa abrir tanto bloco sem travar.
import { BlockVolume, BlockTypes } from '@minecraft/server';
const CORES = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple', 'blue', 'brown', 'green', 'red', 'black'];
const POUPA = ['air', 'bedrock', 'barrier', 'command_block', 'chain_command_block', 'repeating_command_block', 'structure_block', 'jigsaw', 'end_portal', 'end_portal_frame', 'end_gateway', 'portal', 'reinforced_deepslate',
  'mob_spawner', 'trial_spawner', 'vault', 'border_block', 'allow', 'deny', 'chest', 'trapped_chest', 'ender_chest', 'barrel', 'hopper', 'undyed_shulker_box', ...CORES.map((c) => `${c}_shulker_box`)];
let safe;
const filter = () => (safe ??= POUPA.map((n) => `minecraft:${n}`).filter((id) => { try { return !!BlockTypes.get(id); } catch { return false; } }));
const fill = (dim, a, b, id) => { try { dim.fillBlocks(new BlockVolume(a, b), id, { blockFilter: { excludeTypes: filter() }, ignoreChunkBoundErrors: true }); } catch { } };
const VOLUME = 6000;  // blocos varridos por tick

export function cratera(dim, c, R, FX, ignite, solid) {
  let lo = -64, hi = 320;
  try { lo = dim.heightRange.min; hi = dim.heightRange.max; } catch { }
  const rows = [];
  for (let dy = -R; dy < R; dy += 2) for (let dz = -R; dz < R; dz += 2) {
    const q = R * R - (dy + 1) ** 2 - (dz + 1) ** 2, y0 = Math.max(lo, c.y + dy), y1 = Math.min(hi - 1, c.y + dy + 1);
    if (q <= 0 || y1 < y0) continue;
    const h = Math.max(1, Math.round(Math.sqrt(q) * (0.95 + Math.random() * 0.06)));
    rows.push({ a: { x: c.x - h, y: y0, z: c.z + dz }, b: { x: c.x + h, y: y1, z: c.z + dz + 1 }, v: (2 * h + 1) * 2 * (y1 - y0 + 1), d: (dy + 1) ** 2 + (dz + 1) ** 2 });
  }
  rows.sort((x, y) => x.d - y.d);
  let k = 0, ember = 0;
  const embers = Math.min(100, Math.round(R * 2));
  FX.push({ tick() {
    for (let v = 0; k < rows.length && v < VOLUME; k++) { fill(dim, rows[k].a, rows[k].b, 'minecraft:air'); v += rows[k].v; }
    if (k < rows.length) return true;
    for (let j = 0; j < 4 && ember < embers; j++, ember++) {  // o fundo vira brasa: manchas de magma com fogo que não apaga
      const w = Math.random() * 6.283, r = R * Math.sqrt(Math.random()) * 0.93, x = Math.round(c.x + Math.cos(w) * r), z = Math.round(c.z + Math.sin(w) * r);
      let y = c.y - Math.floor(Math.sqrt(R * R - r * r)) + 4;
      for (let n = 0; n < 10 && !solid(dim, { x, y, z }); n++) y--;
      if (!solid(dim, { x, y, z })) continue;
      const s = ember % 3 === 0 ? 2 : 1;
      fill(dim, { x: x - s, y, z: z - s }, { x: x + s, y, z: z + s }, 'minecraft:magma_block');
      for (const [i, m] of [[0, 0], [1, 0], [0, -1]]) ignite(dim, { x: x + i, y, z: z + m }, 2, 2);
    }
    if (ember < embers) return true;
    for (let j = 0; j < 28; j++) { const w = j * 0.2244; ignite(dim, { x: c.x + Math.cos(w) * (R + 3), y: c.y, z: c.z + Math.sin(w) * (R + 3) }, 8, 10); }  // a borda queima
    return false;
  } });
}
