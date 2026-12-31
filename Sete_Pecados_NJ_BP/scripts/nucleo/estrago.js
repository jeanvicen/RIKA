// Estrago: o cenário quebra de verdade, mas em fila e com teto por tick, para a explosão mais feia não travar o celular.
import { world, system, ItemStack } from "@minecraft/server";
import { N, tentar, cada, agora } from "./base.js";
import { peca, part, COR } from "./efeitos.js";

const POR_TICK = 220, FILA_MAX = 24000, MEMORIA = 16000;
// nada disto quebra: o que é do mundo, o que guarda item de alguém e o que é do próprio mod
const DURO = /bedrock|barrier|command_block|structure_|jigsaw|end_portal|portal|end_gateway|border_block|allow|deny|chest|shulker_box|barrel|furnace|smoker|hopper|dropper|dispenser|crafter|brewing|spawner|vault|beacon|bed$|sign|frame|lectern|bookshelf|jukebox|campfire|decorated_pot|respawn_anchor|enchanting|anvil|reinforced|obsidian|light_block|conduit|lodestone|shelf|copper_golem/;
const cacheDuro = new Map();
export const duro = (id) => { let v = cacheDuro.get(id); if (v === undefined) { v = !id.startsWith("minecraft:") || DURO.test(id); cacheDuro.set(id, v); } return v; };

export const ligado = () => tentar(() => world.getDynamicProperty(N + "sem_estrago") !== true && world.gameRules.mobGriefing !== false, true);
export const defineEstrago = (v) => world.setDynamicProperty(N + "sem_estrago", v ? undefined : true);

const fila = []; let pendentes = 0;
const memoria = [];                                     // o que foi quebrado, para a Elizabeth poder curar a terra
const mexe = (dim, x, y, z, novo) => tentar(() => {
  const b = dim.getBlock({ x, y, z }); if (!b || b.isAir || b.isLiquid || duro(b.typeId)) return false;
  memoria.push([dim.id, x, y, z, b.permutation, agora()]); if (memoria.length > MEMORIA) memoria.splice(0, 2000);
  b.setType(novo); return true;
}, false);
cada(1, () => {
  let n = POR_TICK;
  while (n > 0 && fila.length) {
    const f = fila[0]; if (f.i >= f.l.length) { fila.shift(); continue; }
    const [x, y, z, novo] = f.l[f.i++]; pendentes--; n -= mexe(f.dim, x, y, z, novo) ? 1 : 0.25;
  }
});
const chiado = (x, y, z) => { const s = Math.sin(x * 12.99 + y * 78.23 + z * 37.72) * 43758.55; return s - Math.floor(s); };

/** abre um buraco. o = { achata (1 = esfera), borda: [blocos queimados], chance da borda, poupa: jogador que não perde o chão } */
export function cratera(dim, c, raio, o = {}) {
  if (!ligado() || pendentes > FILA_MAX) return 0;
  const R = Math.min(raio, 14), a = o.achata ?? 0.75, l = [], cx = Math.floor(c.x), cy = Math.floor(c.y), cz = Math.floor(c.z), pe = o.poupa?.location, { min, max } = tentar(() => dim.heightRange, { min: -64, max: 320 });
  const ry = Math.ceil(R * a), k = Math.ceil(R) + 1;
  for (let x = -k; x <= k; x++) for (let z = -k; z <= k; z++) for (let y = ry; y >= -ry - 1; y--) {
    const Y = cy + y; if (Y < min || Y >= max) continue;
    const d = Math.hypot(x, y / a, z) + (chiado(cx + x, Y, cz + z) - 0.5) * Math.min(1.6, R * 0.28);
    if (pe && Y < pe.y && Y > pe.y - 4 && Math.hypot(cx + x + 0.5 - pe.x, cz + z + 0.5 - pe.z) < 1.8) continue;
    if (d <= R) l.push([d, cx + x, Y, cz + z, "minecraft:air"]);
    else if (o.borda && d <= R + 1.1 && y < R * 0.4 && chiado(z, x, y) < (o.chance ?? 0.4)) l.push([d, cx + x, Y, cz + z, o.borda[Math.floor(chiado(x, z, y) * o.borda.length)]]);
  }
  l.sort((p, q) => p[0] - q[0]);                        // abre do centro para fora: dá para ver a onda andando
  fila.push({ dim, i: 0, l: l.map((v) => v.slice(1)) }); pendentes += l.length; return l.length;
}
/** limpa uma caixa (corpo do gigante passando) */
export function caixa(dim, a, b, filtro) {
  if (!ligado()) return; const l = [];
  for (let y = Math.floor(b.y); y >= Math.floor(a.y); y--) for (let x = Math.floor(a.x); x <= Math.floor(b.x); x++) for (let z = Math.floor(a.z); z <= Math.floor(b.z); z++) { if (filtro) { const q = tentar(() => dim.getBlock({ x, y, z })); if (!q || q.isAir || !filtro(q.typeId)) continue; } l.push([x, y, z, "minecraft:air"]); }
  if (l.length) { fila.push({ dim, i: 0, l }); pendentes += l.length; } return l.length;
}
/** mineração de gigante: quebra um bloco grandão e entrega o que caiu, já empilhado. Aqui o portão do estrago não vale: é o jogador minerando */
export function minera(p, centro, raio, ferramenta) {
  const dim = p.dimension, cx = Math.floor(centro.x), cy = Math.floor(centro.y), cz = Math.floor(centro.z), r = Math.ceil(raio), caiu = new Map(); let n = 0;
  const cria = !["Creative"].includes(String(tentar(() => p.getGameMode(), "")));
  for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) for (let z = -r; z <= r; z++) {
    if (Math.hypot(x, y, z) > raio + 0.3) continue;
    tentar(() => {
      const b = dim.getBlock({ x: cx + x, y: cy + y, z: cz + z }); if (!b || b.isAir || b.isLiquid || duro(b.typeId)) return;
      if (cria) for (const i of tentar(() => world.getLootTableManager().generateLootFromBlock(b, ferramenta), []) ?? []) caiu.set(i.typeId, (caiu.get(i.typeId) ?? 0) + i.amount);
      memoria.push([dim.id, cx + x, cy + y, cz + z, b.permutation, agora()]); b.setType("minecraft:air"); n++;
    });
  }
  for (const [id, q] of caiu) for (let k = q; k > 0; k -= 64) tentar(() => dim.spawnItem(new ItemStack(id, Math.min(64, k)), { x: cx + 0.5, y: cy + 0.8, z: cz + 0.5 }));
  return n;
}
/** devolve o terreno quebrado por perto (só onde ainda está vazio). Devolve quantos blocos vão voltar */
export function cura(dim, c, raio, limite = 5000) {
  const l = []; for (let i = memoria.length - 1; i >= 0 && l.length < limite; i--) { const m = memoria[i]; if (m[0] === dim.id && Math.hypot(m[1] - c.x, m[2] - c.y, m[3] - c.z) <= raio) { l.push(m); memoria.splice(i, 1); } }
  l.sort((a, b) => a[2] - b[2] || a[5] - b[5]); let i = 0; const visto = new Set();
  if (l.length) { const h = system.runInterval(() => { for (let n = 0; n < 160 && i < l.length; n++, i++) { const [, x, y, z, perm] = l[i], k = x + "," + y + "," + z; tentar(() => { const b = dim.getBlock({ x, y, z }); if (!b || (visto.has(k) ? false : !(b.isAir || /magma|blackstone|cobble|dirt|basalt|netherrack|coarse|gravel|fire/.test(b.typeId)))) return; if (!visto.has(k)) { b.setPermutation(perm); visto.add(k); } if (n % 20 === 0) part(dim, "sobe", { x: x + 0.5, y: y + 0.6, z: z + 0.5 }, "luz", 3, 0.6); }); } if (i >= l.length) system.clearRun(h); }, 1); }
  return l.length;
}
/** pedaços voando: uma peça só, com 24 blocos dentro, cada um na sua parábola */
export const destrocos = (dim, l, escala = 1, cor = "terra") => peca(dim, "destrocos", l, { escala, vida: 1.7, cor: (COR[cor] ?? COR.terra)[0], yaw: Math.random() * 360 });
