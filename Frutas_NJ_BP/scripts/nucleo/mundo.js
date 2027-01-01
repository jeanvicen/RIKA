// Onde a fruta aparece: árvore raríssima, baú escondido e pesca. Tudo por script: vale em mundo já criado e não toca nas loot tables do jogo.
import { world, system, BlockPermutation, ItemStack } from "@minecraft/server";
import { NS, J, roda, tenta, agora, cada, jogadores, r, ri, um, entrega, conta, depois, soma, chaoV } from "./base.js";
import { part, som } from "./fx.js";
import { FRUTAS } from "../dados/golpes.js";
export const IDS = Object.keys(FRUTAS), sorteia = () => new ItemStack(NS + "fruta_" + um(IDS), 1);
const REG = 256, PERTO = 52, CH_ARV = 0.16, CH_BAU = 0.24; let sem;
const semente = () => { if (sem === undefined) { sem = world.getDynamicProperty(NS + "semente"); if (sem === undefined) { sem = ri(1, 2 ** 30); world.setDynamicProperty(NS + "semente", sem); } } return sem; };
/** acaso fixo por região: o mesmo mundo dá sempre o mesmo lugar */
const acaso = (x, z, k) => { let h = semente() ^ Math.imul(x, 374761393) ^ Math.imul(z, 668265263) ^ Math.imul(k, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); h = Math.imul(h ^ h >>> 16, 2246822519); return ((h ^ h >>> 15) >>> 0) / 4294967296; };
const feitas = new Map(), chave = (x, z) => NS + `r${x >> 4}_${z >> 4}`;
const lista = (x, z) => { const k = chave(x, z); let s = feitas.get(k); if (!s) feitas.set(k, s = new Set(JSON.parse(world.getDynamicProperty(k) ?? "[]"))); return s; };
const marca = (x, z, tipo) => { const s = lista(x, z); s.add((x & 15) * 32 + (z & 15) * 2 + tipo); world.setDynamicProperty(chave(x, z), JSON.stringify([...s])); };
const TERRA = /grass_block|^minecraft:dirt$|podzol|coarse_dirt|mycelium|moss_block|rooted_dirt|^minecraft:mud$/, AREIA = /^minecraft:(red_)?sand$/;
/** chão natural a céu aberto, ignorando folhagem e neve fina; null se houver construção ou água */
function solo(d, x, z) { let b = d.getTopmostBlock({ x, z }); for (let i = 0; i < 32 && b; i++) { if (b.isLiquid) return null; if (TERRA.test(b.typeId) || AREIA.test(b.typeId)) return b; if (!/leaves|log$|snow_layer|short_grass|tall_grass|fern|flower|dandelion|poppy|bush|vine|azalea|mushroom|sapling|bamboo|cactus|kelp|air$|tulip|daisy|orchid|allium|cornflower|lily|lilac|peony|petals|litter/.test(b.typeId)) return null; b = b.below(); } return null; }
const poe = (d, p, t, s) => tenta(() => { const b = d.getBlock(p); if (b && (b.isAir || /leaves|grass|fern|flower|snow_layer|vine|bush/.test(b.typeId) && !/grass_block/.test(b.typeId))) { b.setPermutation(BlockPermutation.resolve(t, s)); return true; } return false; }, false);
/** planta a árvore com uma fruta pendurada ao alcance da mão */
export function arvore(d, x, z, f = um(IDS)) {
  const s = solo(d, x, z); if (!s) return null; const y = s.y + 1, h = ri(5, 6); for (let k = 0; k < h; k++) if (k < 3 && tenta(() => !d.getBlock({ x, y: y + k, z }).isAir && !/leaves|grass|fern|snow|flower|bush|vine/.test(d.getBlock({ x, y: y + k, z }).typeId), true)) return null;
  const lado = um([[1, 0], [-1, 0], [0, 1], [0, -1]]); for (let k = 0; k < h; k++) tenta(() => d.getBlock({ x, y: y + k, z }).setPermutation(BlockPermutation.resolve("minecraft:jungle_log", { pillar_axis: "y" }))); const F = "minecraft:azalea_leaves_flowered", P = { persistent_bit: true };
  for (let dy = -2; dy <= 2; dy++) for (let dx = -3; dx <= 3; dx++) for (let dz = -3; dz <= 3; dz++) { const q = Math.hypot(dx, dy * 1.5, dz); if (q < 3.1 - r(0.6) && (dx || dz || dy > 0)) poe(d, { x: x + dx, y: y + h + dy, z: z + dz }, F, P); }
  // galho baixo de onde a fruta pende
  const g = { x: x + lado[0], y: y + 3, z: z + lado[1] }; tenta(() => d.getBlock(g).setPermutation(BlockPermutation.resolve("minecraft:jungle_log", { pillar_axis: lado[0] ? "x" : "z" }))); const pe = { x: x + lado[0] * 1, y: y + 2, z: z + lado[1] * 1 }; tenta(() => d.getBlock(pe).setType(NS + "pe_" + f)); tenta(() => d.getBlock({ x, y: s.y, z }).setType("minecraft:moss_block")); return { pos: pe, fruta: f };
}
export function recheia(c, tesouro = false) { const vaga = [...Array(c.size).keys()].sort(() => r() - 0.5), bota = (i) => c.setItem(vaga.pop(), i); for (let k = 0; k < (tesouro ? 5 : 3); k++) bota(new ItemStack(NS + "berry", ri(8, tesouro ? 48 : 20))); if (tesouro || r() < 0.3) bota(new ItemStack(NS + "saco_berries", ri(1, tesouro ? 3 : 1))); if (r() < (tesouro ? 0.5 : 0.35)) bota(sorteia()); if (r() < 0.4) bota(new ItemStack(NS + "kairoseki", ri(1, 4))); if (!tesouro && r() < 0.5) bota(new ItemStack(NS + "mapa_tesouro", 1)); if (r() < (tesouro ? 0.3 : 0.08)) bota(new ItemStack(NS + um(["wado", "shusui", "sabre", "sabre", "enma"]), 1)); bota(new ItemStack("minecraft:" + um(["gold_ingot", "emerald", "diamond", "compass"]), ri(1, 4))); bota(new ItemStack("minecraft:" + um(["cooked_beef", "bread", "rope", "iron_ingot"]).replace("rope", "string"), ri(2, 7))); }
/** baú enterrado raso, com um arbusto fora do comum em cima */
export function bau(d, x, z, tesouro = false) { const s = solo(d, x, z); if (!s) return null; const p = { x, y: s.y - (tesouro ? 2 : 1), z }; return roda("baú", () => { const b = d.getBlock(p); if (!b || b.typeId.includes("bedrock")) return null; b.setType("minecraft:chest"); recheia(b.getComponent("minecraft:inventory").container, tesouro); if (!tesouro) { const c = d.getBlock({ x, y: s.y + 1, z }); if (c?.isAir) c.setType("minecraft:flowering_azalea"); } return p; }, null); }
cada(40, "lugares secretos", () => {
  for (const p of jogadores()) {
    if (!p.dimension.id.includes("overworld")) continue; const { x: px, z: pz } = p.location, d = p.dimension;
    for (let rx = Math.floor((px - PERTO) / REG); rx <= Math.floor((px + PERTO) / REG); rx++) for (let rz = Math.floor((pz - PERTO) / REG); rz <= Math.floor((pz + PERTO) / REG); rz++) for (const t of [0, 1]) {
      if (acaso(rx, rz, t) > (t ? CH_BAU : CH_ARV)) continue; const x = rx * REG + 20 + Math.floor(acaso(rx, rz, 10 + t) * (REG - 40)), z = rz * REG + 20 + Math.floor(acaso(rx, rz, 20 + t) * (REG - 40)); if (Math.hypot(x - px, z - pz) > PERTO || Math.hypot(x - px, z - pz) < 14 || lista(rx, rz).has((rx & 15) * 32 + (rz & 15) * 2 + t) || !tenta(() => d.isChunkLoaded({ x, y: 64, z }), false)) continue;
      let ok = null; for (let k = 0; k < 7 && !ok; k++) ok = t ? bau(d, x + (k ? ri(-9, 9) : 0), z + (k ? ri(-9, 9) : 0)) : arvore(d, x + (k ? ri(-9, 9) : 0), z + (k ? ri(-9, 9) : 0)); marca(rx, rz, t);
    }
  }
});
// colher com um toque
export function colhe(d, pos, p, t) { const q = d.getBlock(pos); if (q?.typeId !== t) return; q.setType("minecraft:air"); entrega(p, new ItemStack(t.replace("pe_", "fruta_"), 1)); const c = { x: pos.x + 0.5, y: pos.y + 0.5, z: pos.z + 0.5 }, F = FRUTAS[t.slice((NS + "pe_").length)]; part(d, "faisca", c, F.corNome, 14, 0.4); som(d, "random.pop", c, 0.8, 0.8); conta(p, `Você colheu a §e${F.nome}§r. Segure para comer. Uma só, pra vida toda.`); }
world.beforeEvents.playerInteractWithBlock.subscribe((e) => { const t = e.block.typeId; if (!t.startsWith(NS + "pe_")) return; e.cancel = true; const { block: b, player: p } = e, pos = { ...b.location }, d = b.dimension; system.run(() => roda("colher", () => colhe(d, pos, p, t))); });
// pesca: o peixe sai junto do anzol; chance mínima de vir uma fruta também
const CH_PESCA = 1 / 150; let anzol = -9999; export const pesca = { forca: false };
world.afterEvents.entitySpawn.subscribe(({ entity: e }) => {
  if (!e?.isValid) return; if (e.typeId === "minecraft:fishing_hook") { anzol = agora(); return; } if (e.typeId !== "minecraft:item" || agora() - anzol > 2400 || !pesca.forca && r() > CH_PESCA * 1.0) return;
  tenta(() => { if (!e.dimension.getEntities({ type: "minecraft:fishing_hook", location: e.location, maxDistance: 3 }).length) return; pesca.forca = false; const q = e.dimension.spawnItem(sorteia(), e.location), v = e.getVelocity(); q.clearVelocity(); q.applyImpulse(v); part(e.dimension, "sobe", e.location, "ouro", 14, 0.6); som(e.dimension, "nivel", e.location, 0.8); });
});
