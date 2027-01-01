// Estrago no cenário (liga/desliga) e blocos temporários (gelo, areia, magma) que voltam ao que eram.
import { world, BlockPermutation } from "@minecraft/server";
import { NS, roda, tenta, agora, cada, opcoes, chaoV, r } from "./base.js";
const DURO = /bedrock|barrier|command|structure|jigsaw|portal|end_gateway|obsidian|ancient_debris|reinforced|chest|shulker|barrel|furnace|smoker|hopper|dispenser|dropper|sign|bed$|beacon|enchant|anvil|brewing|lectern|jukebox|spawner|vault|frame|banner|skull|head$|conduit|lodestone|respawn|crafter|bookshelf|campfire|cauldron|composter|bell|beehive|bee_nest|flower_pot|decorated_pot|deny|allow|border|frutasnj:/;
const obras = []; export const filaEstrago = () => obras.length;
const permite = () => opcoes().estrago && tenta(() => world.gameRules.mobGriefing, true);
/** quebra em bola. achata < 1 deixa a cratera rasa */
export function buraco(dim, pos, raio, achata = 0.7, vira = null) {
  if (!permite()) return; const c = chaoV(pos), R = Math.ceil(raio), l = [];
  for (let y = R; y >= -R; y--) for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) { const d = Math.hypot(x, y / achata, z); if (d <= raio - r(0.7)) l.push([c.x + x, c.y + y, c.z + z, vira && d > raio - 1.9 ? vira : null]); }
  if (obras.length < 24) obras.push({ dim, l, i: 0 });
}
cada(1, "estrago", () => {
  let n = 160; while (n > 0 && obras.length) {
    const o = obras[0]; while (n-- > 0 && o.i < o.l.length) { const [x, y, z, vira] = o.l[o.i++]; tenta(() => { const b = o.dim.getBlock({ x, y, z }); if (!b || b.isAir || b.isLiquid || DURO.test(b.typeId)) return; if (vira && !b.isLiquid) { if (r() < 0.35) b.setType(vira); return; } b.setType("minecraft:air"); }); }
    if (o.i >= o.l.length) obras.shift();
  }
});
export const protegido = (b) => DURO.test(b.typeId);

// temporários: guardo o que havia antes, também no mundo, para devolver mesmo se ele fechar no meio
const CHAVE = NS + "temporarios", TETO = 380, tmp = new Map(); let mudou = false;
const k = (d, x, y, z) => `${d}|${x}|${y}|${z}`;
export const ehTemp = (b) => tmp.has(k(b.dimension.id, b.x, b.y, b.z));
/** serve: função (bloco) => pode trocar? */
export function temp(dim, pos, tipo, seg, serve) {
  const c = chaoV(pos), id = k(dim.id, c.x, c.y, c.z), ate = agora() + seg * 20, ja = tmp.get(id); if (ja) { ja.ate = Math.max(ja.ate, ate); return true; } if (tmp.size >= TETO) return false;
  return tenta(() => { const b = dim.getBlock(c); if (!b || protegido(b) || !serve(b)) return false; const s = b.permutation.getAllStates(); tmp.set(id, { ate, t: b.typeId, s }); b.setType(tipo); mudou = true; return true; }, false);
}
const devolve = (id, v) => tenta(() => { const [d, x, y, z] = id.split("|"), dim = world.getDimension(d), b = dim.getBlock({ x: +x, y: +y, z: +z }); if (!b) return false; b.setPermutation(BlockPermutation.resolve(v.t, v.s)); return true; }, false);
cada(5, "temporários", (t) => { let n = 60; for (const [id, v] of tmp) { if (v.ate > t) continue; if (n-- <= 0) break; if (devolve(id, v)) { tmp.delete(id); mudou = true; } else v.ate = t + 200; } });
cada(20, "guardar temporários", () => { if (!mudou) return; mudou = false; const l = [...tmp].map(([id, v]) => [id, v.t.replace("minecraft:", ""), Object.keys(v.s).length ? v.s : 0]), P = 120; for (let i = 0; i * P < TETO; i++) { const f = l.slice(i * P, i * P + P); world.setDynamicProperty(CHAVE + i, f.length ? JSON.stringify(f) : undefined); } });
world.afterEvents.worldLoad.subscribe(() => roda("temporários antigos", () => { for (let i = 0; i < 4; i++) for (const [id, t, s] of JSON.parse(world.getDynamicProperty(CHAVE + i) ?? "[]")) if (!tmp.has(id)) tmp.set(id, { ate: agora() + 40, t: t.includes(":") ? t : "minecraft:" + t, s: s || {} }); }));
world.beforeEvents.playerBreakBlock.subscribe((e) => { if (ehTemp(e.block)) e.cancel = true; });
/** acha o chão firme perto da altura dada */
export function chaoEm(dim, pos, cima = 5, baixo = 12) { return tenta(() => { const c = chaoV(pos); for (let y = c.y + cima; y >= c.y - baixo; y--) { const b = dim.getBlock({ x: c.x, y, z: c.z }); if (b && !b.isAir && b.isLiquidBlocking("Water")) return { x: pos.x, y: y + 1, z: pos.z }; } return null; }, null) ?? pos; }
