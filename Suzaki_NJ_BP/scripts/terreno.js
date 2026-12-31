// Destruição do terreno: cava aos poucos, sem apagar baús, portais nem blocos que o jogo protege.
import { system } from "@minecraft/server";
import { tentar, opcao } from "./base.js";
import { part } from "./efeitos.js";

const SAGRADO = /bedrock|barrier|obsidian|portal|command|structure|jigsaw|chest|shulker|barrel|spawner|vault|reinforced|beacon|furnace|smoker|hopper|dropper|dispenser|bed$|sign|frame|light_block|allow|deny/;
function* cava(dim, lista) {
  let n = 0; for (const l of lista) { tentar(() => { const b = dim.getBlock(l); if (!b || b.isAir || b.isLiquid || SAGRADO.test(b.typeId)) return; b.setType("minecraft:air"); if (++n % 24 === 0) part(dim, "pedra", { x: l.x + 0.5, y: l.y + 0.5, z: l.z + 0.5 }, "terra", 6, 1.2); }); if (n % 40 === 39) yield; else if (Math.random() < 0.02) yield; }
}
/** cratera arredondada e irregular */
export function cratera(p, dim, c, raio) {
  if (!opcao(p, "destroi")) return; const L = [], r = Math.min(9, raio), x0 = Math.floor(c.x), y0 = Math.floor(c.y), z0 = Math.floor(c.z);
  for (let y = Math.ceil(r); y >= -Math.ceil(r * 0.7); y--) for (let x = -Math.ceil(r); x <= r; x++) for (let z = -Math.ceil(r); z <= r; z++) if (Math.hypot(x, y < 0 ? y * 1.45 : y, z) <= r - Math.random() * 0.9) L.push({ x: x0 + x, y: y0 + y, z: z0 + z });
  L.sort((a, b) => Math.hypot(a.x - x0, a.y - y0, a.z - z0) - Math.hypot(b.x - x0, b.y - y0, b.z - z0)); system.runJob(cava(dim, L));
}
/** talho reto: fatia do terreno por onde o corte passou */
export function talho(p, dim, c, dir, largura) { if (!opcao(p, "destroi")) return; const L = [], n = Math.hypot(dir.x, dir.z) || 1, x = -dir.z / n, z = dir.x / n, vistos = new Set(); for (let k = -largura; k <= largura; k += 0.5) for (const f of [0, 0.7, 1.4]) { const l = { x: Math.floor(c.x + x * k + dir.x * f), y: Math.floor(c.y), z: Math.floor(c.z + z * k + dir.z * f) }, q = l.x + "," + l.z; if (!vistos.has(q)) { vistos.add(q); L.push(l); } } system.runJob(cava(dim, L)); }
